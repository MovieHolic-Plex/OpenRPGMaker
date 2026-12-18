#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b06.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b06
Title: 얼음 속 봉인 유물·빙결 무기·얼어붙은 괴수 뼈·보물상자 (10)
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

BATCH_NAME = "sn03_b06"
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
# 1. sn-w03-frz-swd (2x3 = 32x48, Class A)
# Translucent blue glacier block encasing an ornate glowing Norse greatsword upright inside.
# ---------------------------------------------------------------------------
def make_frz_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    og = R["orange"]
    ch = R["cha"]
    ink = R["ink"]

    # Snow & frost shard base
    c.ellipse(15.5, 42.0, 12.0, 3.8, cw[1])
    c.ellipse(15.5, 41.2, 10.5, 3.0, wh[4])
    # Side basal ice spikes
    c.poly([(4, 42), (7, 33), (10, 42)], gl[3])
    c.poly([(5, 41), (7, 34), (8, 41)], gl[5])
    c.poly([(21, 42), (25, 34), (27, 42)], gl[2])
    c.poly([(22, 41), (25, 35), (26, 41)], gl[4])

    # Main 3/4 hexagonal translucent glacier block
    # Left facet (top-left lit)
    c.poly([(7, 9), (11, 12), (11, 41), (7, 39)], gl[5])
    # Center front facet (clear deep cyan window)
    c.rect(12, 12, 19, 41, gl[3])
    c.rect(13, 13, 18, 40, gl[4])
    # Right facet (shaded deep glacier blue)
    c.poly([(20, 12), (24, 9), (24, 39), (20, 41)], gl[2])
    c.vline(23, 10, 38, bl[2])
    # Top 3/4 plane of glacier block
    c.poly([(11, 4), (20, 4), (24, 8), (20, 11), (11, 11), (7, 8)], gl[6])
    c.poly([(12, 5), (19, 5), (22, 8), (19, 10), (12, 10), (9, 8)], wh[5])
    c.hline(12, 18, 5, wh[6])

    # Encased Norse Greatsword inside the translucent ice!
    # Pommel
    c.rect(15, 9, 16, 10, og[4])
    c.px(15, 9, og[5])
    # Grip (dark leather tinted by ice)
    c.rect(15, 11, 16, 15, ch[3])
    c.px(15, 12, ch[5])
    c.px(15, 14, ch[5])
    # Winged Norse crossguard
    c.hline(11, 20, 16, og[4])
    c.hline(12, 19, 17, ch[5])
    c.px(11, 15, og[5])
    c.px(20, 15, og[3])
    c.rect(15, 16, 16, 17, og[5])
    # Broad blade (submerged steel + ice tint)
    c.rect(14, 18, 17, 34, st[4])
    c.vline(14, 18, 34, st[5])
    c.vline(17, 18, 34, bl[3])
    # Sword tip
    c.hline(15, 16, 35, st[4])
    c.hline(15, 16, 36, st[3])

    # Ice refraction streaks overlapping part of blade to show encasement
    c.line(8, 18, 18, 23, gl[6])
    c.line(13, 27, 23, 32, gl[5])
    c.line(8, 11, 11, 14, wh[6])
    # Facet ridges
    c.vline(11, 12, 40, gl[6])
    c.vline(20, 12, 40, gl[3])
    c.hline(11, 20, 11, wh[6])

    # Snow clumps at base
    c.ellipse(10.0, 41.5, 4.5, 2.0, wh[5])
    c.ellipse(21.0, 42.0, 4.0, 1.8, wh[4])
    c.hline(8, 13, 40, wh[6])

    c.outline_silhouette(ink[0])

    # Post-outline glowing aurora runes down blade fuller & crystal glints
    for ry in (20, 23, 26, 29, 32):
        c.px(15, ry, tl[5])
        c.px(16, ry + 1, fl[6])
    c.px(15, 16, fl[6])
    c.px(9, 7, wh[6])
    c.px(13, 20, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-frz-chs (2x2 = 32x32, Class B)
# Heavy frost-crusted iron-and-blue-gold Nordic treasure chest sealed with glowing clasp.
# ---------------------------------------------------------------------------
def make_frz_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    og = R["orange"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    ink = R["ink"]

    # Ground shadow & snow pad
    c.ellipse(16.0, 27.0, 13.0, 3.0, cw[0])
    c.ellipse(15.5, 26.5, 12.0, 2.4, wh[3])

    # Chest lower box (front elevation y=15..25)
    c.rect(5, 15, 26, 25, nv[2])
    c.rect(6, 16, 25, 24, bl[2])
    # Side bevel shading
    c.vline(25, 15, 25, nv[1])
    c.vline(26, 15, 25, nv[0])

    # Vaulted chest lid (3/4 top plane y=7..14)
    c.chamfer_rect(5, 7, 26, 14, 2, bl[3])
    c.hline(7, 24, 8, bl[4])
    c.hline(6, 25, 9, bl[4])
    c.hline(5, 26, 13, nv[2])
    c.hline(5, 26, 14, st[2])

    # Forged steel straps & corner brackets
    for sx in (6, 11, 20, 25):
        c.vline(sx, 8, 25, st[3])
        if sx in (6, 11):
            c.vline(sx, 8, 13, st[5])
    c.hline(5, 26, 15, st[4])
    c.hline(5, 26, 25, st[2])

    # Golden Nordic trim & rivets
    for rx in (8, 9, 22, 23):
        c.px(rx, 18, og[4])
        c.px(rx, 21, ch[6])
    for sx in (6, 11, 20, 25):
        c.px(sx, 10, og[4])
        c.px(sx, 23, og[3])

    # Central runic clasp plate
    c.rect(14, 13, 17, 20, og[3])
    c.frame(13, 13, 18, 20, ch[5])
    c.hline(14, 17, 13, og[5])

    # Snow cap on top-left of lid & hanging icicles
    c.poly([(5, 11), (7, 7), (16, 7), (18, 9), (13, 11), (8, 12)], wh[5])
    c.hline(8, 15, 7, wh[6])
    c.hline(6, 12, 9, wh[6])
    # Tiny icicles along front rim
    c.vline(8, 15, 18, gl[5])
    c.px(8, 15, wh[6])
    c.vline(10, 15, 17, cw[4])
    c.vline(23, 15, 17, gl[4])
    # Frost drift at bottom corners
    c.ellipse(7.0, 25.5, 3.0, 1.5, wh[5])
    c.ellipse(24.5, 25.5, 2.5, 1.2, wh[4])

    c.outline_silhouette(ink[0])

    # Glowing rune seal on clasp
    c.rect(15, 15, 16, 18, tl[5])
    c.px(15, 16, wh[6])
    c.px(16, 17, fl[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-frz-rib (4x3 = 64x48, Class A)
# Massive pale fossilized frost-wyrm ribcage bursting dramatically out of solid blue ice.
# ---------------------------------------------------------------------------
def make_frz_rib() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    ink = R["ink"]

    # Wide jagged glacier ice bed (3/4 slab y=25..43)
    c.poly([(4, 35), (12, 26), (50, 25), (60, 33), (56, 43), (8, 43)], gl[2])
    c.poly([(6, 34), (13, 27), (49, 26), (58, 32), (50, 37), (12, 38)], gl[4])
    c.poly([(12, 27), (47, 26), (52, 31), (16, 32)], gl[5])
    # Front cliff facets of glacier bed
    c.poly([(8, 36), (26, 38), (24, 43), (8, 42)], gl[3])
    c.poly([(26, 38), (45, 37), (44, 43), (24, 43)], bl[3])
    c.poly([(45, 37), (58, 33), (56, 42), (44, 43)], bl[2])

    # Snow drifts across top & base of ice shelf
    c.ellipse(14.0, 29.0, 7.0, 2.5, wh[5])
    c.ellipse(48.0, 29.0, 6.5, 2.2, wh[5])
    c.ellipse(20.0, 42.5, 9.0, 2.0, wh[4])
    c.ellipse(43.0, 42.5, 8.0, 2.0, cw[4])

    # Segmented wyrm spine running along the center of the glacier bed
    for vx in range(12, 51, 6):
        c.ellipse(vx + 2, 33.0, 3.2, 2.5, st[3])
        c.ellipse(vx + 2, 32.2, 2.6, 2.0, yl[3])
        c.px(vx + 1, 31, yl[5])

    # Back row of ribs (4 curved fossil arches paired behind each spine vertebra)
    back_ribs = [
        (16, 13, 13),
        (26, 23, 8),
        (37, 34, 7),
        (47, 44, 11),
    ]
    for bx, tip_x, top_y in back_ribs:
        for t_i in range(26):
            t = t_i / 25.0
            rx = (1 - t) ** 2 * bx + 2 * (1 - t) * t * (bx + 4) + (t ** 2) * tip_x
            ry = (1 - t) ** 2 * 30 + 2 * (1 - t) * t * (top_y + 4) + (t ** 2) * top_y
            rad = 1.6 - 0.7 * t
            c.ellipse(rx, ry, rad, rad, cr[2])
            c.px(int(rx), int(ry - 0.6), yl[4])

    # Translucent inner ice chunks inside ribcage
    c.poly([(19, 34), (25, 24), (31, 34)], gl[4])
    c.poly([(21, 34), (25, 25), (27, 34)], gl[6])
    c.poly([(33, 34), (38, 23), (43, 34)], gl[3])
    c.poly([(34, 34), (38, 24), (40, 34)], gl[5])

    # Front row of massive curved wyrm ribs bursting forward & curving inward!
    front_ribs = [
        (16, 10, 11),
        (26, 20, 6),
        (37, 32, 5),
        (47, 44, 9),
    ]
    for fx, bow_x, tip_y in front_ribs:
        for t_i in range(34):
            t = t_i / 33.0
            # Curve sweeps outward toward viewer/side then arches high to sharp tip
            cx = (1 - t) ** 2 * fx + 2 * (1 - t) * t * (bow_x - 3) + (t ** 2) * (bow_x + 3)
            cy = (1 - t) ** 2 * 36 + 2 * (1 - t) * t * 20 + (t ** 2) * tip_y
            rad = 2.1 - 1.1 * t
            c.ellipse(cx, cy, rad, rad, yl[3])
            c.ellipse(cx - 0.5, cy - 0.5, max(0.8, rad - 0.5), max(0.8, rad - 0.5), yl[5])
            if t < 0.22:
                # Submerged bone tint inside blue ice at base
                c.ellipse(cx, cy + 1, rad, 1.0, gl[5])
        # Hanging icicles from rib arch
        ic_x = int(bow_x)
        ic_y = tip_y + 4
        c.vline(ic_x, ic_y, ic_y + 5, gl[5])
        c.px(ic_x, ic_y, wh[6])

    # Crisp specular ice highlights on glacier shelf
    c.hline(14, 24, 37, wh[6])
    c.hline(30, 42, 37, gl[6])
    c.line(10, 38, 16, 41, gl[5])

    c.outline_silhouette(ink[0])

    # Crystal glints inside ribcage
    c.px(25, 26, wh[6])
    c.px(38, 25, tl[5])
    c.px(32, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-frz-skl (3x3 = 48x48, Class A)
# Horned ancient ice-beast skull encrusted with translucent blue frost crystals.
# ---------------------------------------------------------------------------
def make_frz_skl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    ink = R["ink"]

    # Glacier ice drift base (y=28..44)
    c.poly([(4, 38), (11, 29), (37, 28), (44, 37), (40, 44), (8, 44)], gl[2])
    c.poly([(7, 36), (13, 30), (35, 29), (41, 36), (36, 41), (11, 41)], gl[4])
    c.ellipse(13.0, 41.5, 7.0, 2.5, wh[5])
    c.ellipse(35.0, 41.5, 6.5, 2.2, cw[4])

    # Sweeping curved beast horns (left & right)
    # Left horn sweeping out and up
    for i in range(26):
        t = i / 25.0
        hx = 17 - 12 * math.sin(t * 1.35) + 3 * (t ** 2)
        hy = 18 - 11 * t
        rad = 2.6 - 1.7 * t
        c.ellipse(hx, hy, rad, rad, ch[4])
        c.ellipse(hx - 0.5, hy - 0.5, max(0.7, rad - 0.6), max(0.7, rad - 0.6), ch[6])
        if i % 4 == 0 and rad > 1.2:
            c.px(int(hx), int(hy + rad - 0.5), ch[2])
    # Right horn sweeping right and up
    for i in range(26):
        t = i / 25.0
        hx = 31 + 12 * math.sin(t * 1.35) - 3 * (t ** 2)
        hy = 18 - 11 * t
        rad = 2.6 - 1.7 * t
        c.ellipse(hx, hy, rad, rad, ch[3])
        c.ellipse(hx - 0.4, hy - 0.5, max(0.7, rad - 0.6), max(0.7, rad - 0.6), ch[5])

    # Bursting translucent blue frost crystals on upper-right cranium
    c.poly([(28, 15), (34, 6), (37, 16)], gl[4])
    c.poly([(29, 15), (34, 7), (35, 15)], gl[6])
    c.poly([(33, 19), (41, 13), (39, 22)], gl[3])
    c.poly([(34, 19), (40, 14), (37, 21)], gl[5])

    # Colossal beast cranium & snout (3/4 angle facing slightly front-left/front)
    # Cranium dome (top plane + upper forehead)
    c.ellipse(24.0, 19.0, 10.5, 7.5, cr[3])
    c.ellipse(23.5, 17.5, 9.0, 6.0, yl[4])
    c.ellipse(22.5, 15.5, 6.8, 4.0, yl[5])
    # Cheekbones / zygomatic arches
    c.ellipse(15.0, 25.0, 4.5, 3.5, cr[3])
    c.ellipse(33.0, 25.0, 4.5, 3.5, cr[1])
    # Snout bridge & upper jaw protruding forward-down
    c.poly([(17, 22), (31, 22), (29, 36), (19, 36)], cr[2])
    c.poly([(19, 21), (28, 21), (27, 35), (20, 35)], yl[4])
    c.vline(23, 16, 30, cr[4])  # Cranial suture ridge
    c.vline(24, 17, 30, st[3])

    # Cavernous eye sockets
    c.poly([(14, 21), (20, 22), (19, 27), (14, 26)], ink[0])
    c.poly([(28, 22), (34, 21), (34, 26), (29, 27)], ink[0])
    # Nasal cavity
    c.poly([(22, 30), (26, 30), (25, 34), (23, 34)], ink[0])

    # Jagged fangs / teeth half-submerged in glacier ice
    for tx in (18, 21, 26, 29):
        c.vline(tx, 35, 39, yl[5])
        c.vline(tx + 1, 35, 38, cr[2])
    # Ice overlapping lower jaw & fangs
    c.poly([(14, 38), (22, 36), (33, 37), (36, 42), (13, 42)], gl[4])
    c.hline(16, 31, 37, gl[6])

    # Snow cap on forehead & left horn base
    c.poly([(18, 13), (26, 12), (28, 15), (20, 16)], wh[5])
    c.hline(19, 25, 13, wh[6])

    c.outline_silhouette(ink[0])

    # Eerie residual frost glint inside eye sockets & crystal highlights
    c.px(17, 24, tl[5])
    c.px(18, 24, fl[6])
    c.px(31, 24, tl[5])
    c.px(34, 8, wh[6])
    c.px(39, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-frz-knt (2x3 = 32x48, Class A)
# Tall block of clear turquoise ice holding the silhouette of an ancient frozen warrior.
# ---------------------------------------------------------------------------
def make_frz_knt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    ink = R["ink"]

    # Frosted base drift
    c.ellipse(15.5, 43.0, 12.5, 3.5, cw[1])
    c.ellipse(15.5, 42.2, 11.0, 2.8, wh[4])

    # Tall clear turquoise glacier block (x=5..26, y=4..42)
    # Left facet
    c.poly([(5, 9), (9, 12), (9, 41), (5, 39)], tl[4])
    # Front clear turquoise core
    c.rect(10, 12, 21, 42, gl[4])
    c.rect(11, 13, 20, 41, tl[3])
    # Right shaded facet
    c.poly([(22, 12), (26, 9), (26, 39), (22, 41)], gl[2])
    # Top 3/4 crystal plane
    c.poly([(9, 4), (22, 4), (26, 8), (22, 11), (9, 11), (5, 8)], tl[5])
    c.poly([(10, 5), (21, 5), (24, 8), (21, 10), (10, 10), (7, 8)], wh[5])
    c.hline(10, 20, 5, wh[6])

    # Encased Ancient Viking Warrior inside the turquoise block (muted ice-submerged palette)
    # Horned Viking spectacle helm (y=12..18)
    c.ellipse(15.5, 15.5, 3.2, 3.0, st[2])
    c.hline(14, 17, 14, st[4])
    # Horns curving out
    c.line(12, 15, 10, 12, cw[3])
    c.line(19, 15, 21, 12, cw[2])
    # Dark eye slits
    c.px(14, 16, bl[0])
    c.px(17, 16, bl[0])
    # Fur mantle & pauldrons (y=18..22)
    c.chamfer_rect(10, 19, 21, 23, 1, st[1])
    c.hline(11, 20, 19, st[3])
    # Chainmail torso & belt (y=23..30)
    c.rect(12, 23, 19, 30, st[2])
    c.hline(12, 19, 28, ch[2])
    c.px(15, 28, ch[5])
    # Round shield strapped to warrior's left side (viewer right x=17..21, y=21..28)
    c.ellipse(19.0, 24.5, 2.5, 3.8, bl[1])
    c.ellipse(19.0, 24.5, 1.5, 2.5, st[3])
    # Upright battleaxe clasped in front
    c.vline(13, 17, 36, ch[3])
    c.poly([(10, 19), (13, 20), (13, 24), (10, 25)], st[4])
    # Armored legs / greaves (y=31..38)
    c.rect(13, 31, 14, 38, st[1])
    c.rect(17, 31, 18, 38, st[1])

    # Ice refraction streaks & surface facet edges OVER the warrior to sell depth
    c.line(7, 16, 17, 22, tl[5])
    c.line(12, 26, 22, 32, gl[6])
    c.line(10, 33, 16, 37, tl[4])
    c.vline(9, 12, 41, tl[5])
    c.vline(22, 12, 41, gl[3])
    c.hline(9, 22, 11, wh[6])

    # Basal snow & small ice shards
    c.poly([(4, 42), (6, 36), (9, 42)], gl[5])
    c.poly([(23, 42), (26, 35), (28, 42)], gl[3])
    c.ellipse(11.0, 42.5, 4.5, 1.8, wh[5])
    c.ellipse(20.5, 42.5, 4.0, 1.6, wh[4])

    c.outline_silhouette(ink[0])

    # Specular glints
    c.px(8, 7, wh[6])
    c.px(12, 19, wh[6])
    c.px(19, 30, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-frz-crn (2x2 = 32x32, Class B)
# Frosted granite pedestal displaying a golden-and-ice Nordic crown under crystal dome.
# ---------------------------------------------------------------------------
def make_frz_crn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    nv = R["navy"]
    og = R["orange"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Shadow & snow base
    c.ellipse(15.5, 28.0, 11.5, 2.6, cw[0])

    # Frosted granite pedestal (y=19..28)
    c.chamfer_rect(6, 24, 25, 28, 1, st[2])
    c.hline(7, 24, 24, st[4])
    c.rect(8, 19, 23, 24, st[3])
    c.vline(22, 19, 24, st[1])
    c.vline(23, 19, 24, st[1])
    # Top 3/4 rim of pedestal
    c.chamfer_rect(7, 17, 24, 20, 1, st[5])
    c.hline(8, 23, 17, st[6])
    # Carved rune ticks on pedestal front
    for rx in (10, 13, 16, 19):
        c.vline(rx, 21, 22, tl[4])

    # Crystal glass dome interior background (y=4..18)
    c.ellipse(15.5, 11.0, 7.8, 7.0, gl[3])
    c.rect(8, 11, 23, 18, gl[3])
    c.vline(9, 9, 17, gl[5])
    c.vline(22, 9, 17, gl[2])

    # Royal velvet cushion inside dome
    c.ellipse(15.5, 17.0, 6.2, 2.0, nv[2])
    c.hline(11, 20, 16, nv[3])

    # Golden-and-Ice Nordic Crown resting on cushion
    c.rect(11, 13, 20, 16, og[3])
    c.hline(11, 20, 14, og[4])
    c.hline(12, 19, 13, og[5])
    # Crown golden points & ice-crystal spires
    for px_x, h_top in ((11, 11), (13, 10), (15, 9), (16, 9), (18, 10), (20, 11)):
        c.vline(px_x, h_top, 13, og[4])
    # Glowing cyan ice-gems set into the crown
    c.vline(15, 8, 11, tl[5])
    c.vline(16, 8, 11, wh[6])
    c.px(12, 14, tl[5])
    c.px(19, 14, tl[5])

    # Crystal dome rim & specular glass reflection arc
    c.hline(7, 24, 18, gl[5])
    c.line(10, 7, 13, 5, wh[6])
    c.vline(10, 8, 13, wh[6])
    c.px(15, 4, gl[6])
    c.px(16, 4, gl[5])

    # Snow dust at pedestal base
    c.ellipse(8.0, 27.5, 3.0, 1.2, wh[5])
    c.ellipse(23.0, 27.5, 2.8, 1.2, wh[4])

    c.outline_silhouette(ink[0])

    # Extra crisp sparkle on dome & crown jewel
    c.px(11, 7, wh[6])
    c.px(15, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-frz-shd (2x2 = 32x32, Class B)
# Ornate steel-and-sapphire round shield embedded diagonally in a jagged ice mound.
# ---------------------------------------------------------------------------
def make_frz_shd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gl = R["glass"]
    bl = R["blue"]
    st = R["steel"]
    og = R["orange"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Jagged glacier mound base (back half)
    c.poly([(3, 25), (9, 17), (23, 16), (28, 24), (25, 28), (6, 28)], gl[2])
    c.poly([(5, 24), (10, 18), (22, 17), (26, 23), (22, 27), (8, 27)], gl[4])

    # Diagonally embedded ornate Viking round shield (3/4 tilted oval)
    cx, cy = 15.5, 14.0
    # Outer forged steel rim
    c.ellipse(cx, cy, 9.2, 8.8, st[3])
    c.ellipse(cx - 0.5, cy - 0.5, 8.8, 8.4, st[5])
    # Inner sapphire-and-silver quartered shield face
    c.ellipse(cx, cy, 7.2, 6.8, bl[2])
    # Quartered silver-white diagonal cross / sectors
    for y in range(7, 22):
        for x in range(8, 24):
            dx = (x - cx) / 7.0
            dy = (y - cy) / 6.6
            if dx * dx + dy * dy <= 1.0:
                if (x - cx) * (y - cy) < 0:
                    c.px(x, y, cw[4] if y < cy else cw[3])
                else:
                    c.px(x, y, bl[3] if y < cy else bl[2])
    # Steel cross ribs & rim rivets
    c.line(9, 14, 22, 14, st[4])
    c.line(15, 7, 16, 21, st[4])
    for ang_deg in range(0, 360, 45):
        ar = math.radians(ang_deg)
        rx = int(round(cx + 8.0 * math.cos(ar)))
        ry = int(round(cy + 7.6 * math.sin(ar)))
        c.px(rx, ry, og[4])

    # Central raised golden-steel boss with frost gem
    c.ellipse(cx, cy, 2.6, 2.5, og[3])
    c.ellipse(cx - 0.4, cy - 0.4, 2.0, 1.9, og[5])

    # Front jagged ice shards & snow gripping the embedded lower half of the shield!
    c.poly([(5, 26), (11, 19), (16, 23), (14, 28), (6, 28)], gl[5])
    c.poly([(14, 27), (19, 18), (25, 22), (24, 28)], gl[3])
    c.poly([(15, 26), (19, 19), (21, 26)], gl[6])
    c.ellipse(10.0, 26.8, 5.0, 2.0, wh[5])
    c.ellipse(21.5, 27.0, 4.5, 1.8, wh[4])
    c.hline(7, 13, 26, wh[6])
    # Rime frost on top-left rim of shield
    c.line(9, 8, 14, 5, wh[6])
    c.line(8, 10, 11, 7, wh[5])

    c.outline_silhouette(ink[0])

    # Glowing frost gem in shield boss
    c.px(15, 14, tl[5])
    c.px(15, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-frz-urn (2x2 = 32x32, Class B)
# Frost-rimmed patinated bronze Nordic funerary urn embossed with knotwork.
# ---------------------------------------------------------------------------
def make_frz_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    ms = R["moss"]
    og = R["orange"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ink = R["ink"]

    # Stone ring plinth & snow pad
    c.ellipse(15.5, 27.0, 9.0, 2.6, st[2])
    c.ellipse(15.5, 26.2, 8.0, 2.0, st[4])

    # Twin curved bronze handles on shoulders
    c.ellipse_ring(8.5, 14.5, 2.6, 3.4, ch[4], 36)
    c.ellipse_ring(9.0, 14.5, 2.2, 3.0, ch[6], 36)
    c.ellipse_ring(22.5, 14.5, 2.6, 3.4, ch[2], 36)
    c.ellipse_ring(22.0, 14.5, 2.2, 3.0, ch[4], 36)

    # Rounded funerary urn belly (y=11..25) with patinated bronze + verdigris shading
    for y in range(11, 26):
        t = (y - 11) / 14.0
        hw = int(round(4.5 + 4.5 * math.sin(t * math.pi * 0.88)))
        x_l = int(15.5 - hw)
        x_r = int(15.5 + hw)
        for x in range(x_l, x_r + 1):
            nx = (x - x_l) / max(1, x_r - x_l)
            if nx < 0.28:
                col = ms[4] if (x + y) % 3 == 0 else ch[6]
            elif nx < 0.62:
                col = ms[3] if (x * 2 + y) % 4 == 0 else ch[4]
            elif nx < 0.85:
                col = ms[2] if (x + y) % 3 == 0 else ch[3]
            else:
                col = ch[1]
            c.px(x, y, col)

    # Embossed golden Norse knotwork band around belly (y=16..19)
    c.hline(9, 22, 16, og[4])
    c.hline(9, 22, 19, ch[2])
    for kx in range(10, 22, 2):
        c.px(kx, 17, og[5])
        c.px(kx + 1, 18, og[4])
        c.px(kx, 18, ch[2])

    # Urn neck & 3/4 rim + conical finial lid (y=4..11)
    c.rect(12, 9, 19, 11, ch[3])
    c.ellipse(15.5, 8.5, 5.2, 1.8, ch[5])
    c.ellipse(15.5, 7.8, 4.4, 1.5, ms[4])
    # Conical lid & finial knob
    c.poly([(12, 8), (15, 5), (16, 5), (19, 8)], ch[5])
    c.rect(15, 4, 16, 5, og[5])

    # Rime frost on rim, left shoulder & base
    c.hline(10, 16, 8, wh[6])
    c.line(10, 12, 14, 11, wh[5])
    c.vline(10, 9, 11, gl[5])
    c.ellipse(10.5, 26.8, 3.2, 1.2, wh[5])
    c.ellipse(21.0, 27.0, 2.8, 1.1, cw[4])

    c.outline_silhouette(ink[0])
    c.px(15, 4, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-frz-gem (2x2 = 32x32, Class B)
# Radiant faceted cyan-blue frost-heart gem nested inside cracked dark glacier rock.
# ---------------------------------------------------------------------------
def make_frz_gem() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["stone"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Cracked dark fjord-basalt rock cradle (3/4 geode boulder y=10..28)
    c.poly([(3, 21), (7, 12), (24, 11), (28, 20), (25, 28), (6, 28)], kr[2])
    # Top-left lit rock facets
    c.poly([(4, 20), (8, 12), (14, 11), (11, 23), (5, 24)], kr[4])
    c.poly([(6, 15), (9, 12), (12, 13), (9, 18)], st[4])
    # Right shaded basalt facets
    c.poly([(20, 12), (26, 14), (27, 22), (21, 26)], kr[1])
    # Dark geode hollow cavity
    c.ellipse(15.5, 18.0, 7.2, 5.5, ink[1])

    # Snow caps on upper rock ledges
    c.poly([(6, 13), (9, 10), (13, 11), (10, 14)], wh[5])
    c.hline(8, 12, 11, wh[6])
    c.poly([(21, 11), (25, 12), (26, 14), (22, 14)], cw[4])

    # Radiant faceted Frost-Heart Gem rising from the hollow (x=10..21, y=5..23)
    # Outer heart/octagonal crystal silhouette
    c.poly([(15, 5), (17, 5), (21, 10), (21, 16), (16, 23), (15, 23), (10, 16), (10, 10)], bl[3])
    # Left bright cyan facet
    c.poly([(15, 6), (15, 21), (11, 15), (11, 10)], gl[5])
    # Right rich teal-sapphire facet
    c.poly([(16, 6), (20, 10), (20, 15), (16, 21)], tl[3])
    # Central table facet (radiant aurora cyan-emerald core!)
    c.poly([(15, 8), (17, 8), (19, 12), (18, 16), (16, 19), (14, 16), (13, 12)], tl[4])
    c.poly([(15, 9), (16, 9), (18, 12), (16, 17), (14, 12)], tl[5])
    c.rect(14, 10, 16, 13, fl[6])

    # Front cradle rock lip partially overlapping gem base
    c.poly([(7, 25), (12, 22), (19, 22), (24, 25), (22, 28), (9, 28)], kr[3])
    c.hline(11, 16, 22, st[4])
    c.ellipse(9.0, 27.2, 3.5, 1.3, wh[5])

    c.outline_silhouette(ink[0])

    # Post-outline dazzling crystal starlight & glowing fissures in the dark rock
    c.px(14, 10, wh[6])
    c.px(15, 10, wh[6])
    c.px(14, 11, wh[6])
    c.px(13, 8, wh[6])
    # Glowing cyan veins through cracked basalt
    c.line(8, 22, 11, 20, tl[4])
    c.px(10, 20, tl[5])
    c.line(21, 21, 24, 24, tl[4])
    c.px(21, 21, fl[6])
    c.px(15, 24, tl[5])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-frz-glt (3x2 = 48x32, Class B)
# Glinting hoard of frost-sealed gold coins, goblets, and armbands beneath clear ice.
# ---------------------------------------------------------------------------
def make_frz_glt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    ch = R["cha"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Wide translucent glacier ice slab (3/4 top plane y=7..19, front cliff y=19..27)
    c.poly([(4, 20), (10, 9), (38, 8), (44, 18), (40, 27), (8, 27)], gl[2])
    # Front vertical ice cliff
    c.poly([(8, 20), (25, 22), (24, 27), (8, 26)], gl[3])
    c.poly([(25, 22), (42, 19), (40, 27), (24, 27)], bl[3])
    # Top translucent ice table
    c.poly([(8, 19), (11, 10), (37, 9), (42, 18), (25, 21)], gl[4])
    c.poly([(11, 17), (13, 11), (35, 10), (38, 16), (25, 19)], gl[5])

    # Hoard of gold sealed inside & emerging through the ice!
    # Scattered submerged coin pile (muted amber/gold inside ice)
    for cx_p, cy_p in ((14, 17), (17, 18), (20, 19), (23, 17), (27, 19), (30, 18), (33, 16), (18, 23), (28, 24)):
        c.ellipse(cx_p, cy_p, 2.0, 1.2, ch[5])
        c.px(cx_p, cy_p, og[4])

    # Curved Viking Golden Drinking Horn #1 (left, partially jutting out of top ice!)
    for i in range(14):
        t = i / 13.0
        hx = 11 + 9 * t
        hy = 13 + 3 * math.sin(t * math.pi) - 5 * (1 - t) ** 2
        rad = 2.2 - 1.2 * t
        c.ellipse(hx, hy, rad, rad, og[3] if hy > 12 else og[4])
        c.px(int(hx), int(hy - 0.5), og[5])
    # Silver/gold mouth rim of horn #1
    c.ellipse(11.0, 8.5, 2.2, 1.5, yl[5])
    c.ellipse(11.0, 8.5, 1.3, 0.8, ch[2])

    # Upright Ornate Golden Goblet (center x=22..27, y=7..18)
    c.ellipse(24.5, 17.5, 2.5, 1.2, ch[5])
    c.vline(24, 13, 17, og[4])
    c.vline(25, 13, 17, ch[5])
    c.poly([(22, 8), (27, 8), (26, 13), (23, 13)], og[4])
    c.vline(23, 8, 12, og[5])
    c.ellipse(24.5, 8.0, 2.6, 1.1, yl[5])
    c.px(24, 10, tl[5])  # Sapphire set in goblet

    # Curved Drinking Horn #2 & Twisted Norse Gold Arm-ring (right x=29..39)
    c.ellipse_ring(33.5, 14.5, 3.2, 2.0, og[4], 32)
    c.ellipse_ring(33.5, 14.0, 3.2, 2.0, og[5], 32)
    for i in range(11):
        t = i / 10.0
        hx = 38 - 6 * t
        hy = 11 + 5 * t
        rad = 1.9 - 0.9 * t
        c.ellipse(hx, hy, rad, rad, og[4])
        c.px(int(hx), int(hy - 1), yl[5])

    # Translucent ice glare lines crossing OVER the submerged lower hoard!
    c.line(12, 16, 22, 20, gl[6])
    c.line(26, 17, 37, 14, gl[6])
    c.hline(9, 24, 20, wh[6])
    c.hline(25, 41, 19, gl[6])

    # Snow patches around edges
    c.ellipse(9.5, 26.5, 4.5, 1.6, wh[5])
    c.ellipse(37.5, 26.5, 5.0, 1.6, cw[4])
    c.poly([(6, 17), (9, 10), (12, 12), (8, 18)], wh[5])

    c.outline_silhouette(ink[0])

    # Bright treasure glints
    c.px(11, 7, wh[6])
    c.px(23, 9, wh[6])
    c.px(34, 12, wh[6])
    c.px(19, 17, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-frz-swd", 2, 3, "Class A", make_frz_swd),
    ("sn-w03-frz-chs", 2, 2, "Class B", make_frz_chs),
    ("sn-w03-frz-rib", 4, 3, "Class A", make_frz_rib),
    ("sn-w03-frz-skl", 3, 3, "Class A", make_frz_skl),
    ("sn-w03-frz-knt", 2, 3, "Class A", make_frz_knt),
    ("sn-w03-frz-crn", 2, 2, "Class B", make_frz_crn),
    ("sn-w03-frz-shd", 2, 2, "Class B", make_frz_shd),
    ("sn-w03-frz-urn", 2, 2, "Class B", make_frz_urn),
    ("sn-w03-frz-gem", 2, 2, "Class B", make_frz_gem),
    ("sn-w03-frz-glt", 3, 2, "Class B", make_frz_glt),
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
    cell_w, cell_h = 360, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"SN03 Glacier Aurora Runes - Batch {BATCH_NAME} Frozen Relics & Wyrm Bones (4x QA | snow-north.json)",
        fill=(230, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 33, 50, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 48, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 60, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 44, 64, 255), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 208, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
