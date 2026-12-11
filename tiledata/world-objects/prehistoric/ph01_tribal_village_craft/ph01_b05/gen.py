#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b05.

Slug: ph01_tribal_village_craft / Batch: ph01_b05
Title: 부족 광장 토템·북·의식용 화로·수호석 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, col)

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
# 1. ph-w01-tot-big (2x4 = 32x64, Class A)
# Tall carved cedar totem pole stacked with bear, eagle, and sun spirit faces.
# ---------------------------------------------------------------------------
def make_tot_big() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    rd = R["red"]
    og = R["orange"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]

    # Stone-cobble ring base plinth (y=52..60)
    c.chamfer_rect(6, 53, 25, 60, 2, st[1])
    c.chamfer_rect(7, 53, 24, 58, 2, st[3])
    c.hline(9, 22, 53, st[5])
    for sx in (11, 16, 20):
        c.vline(sx, 54, 59, st[1])

    # Main carved red-cedar trunk column (x=10..21, y=8..54)
    for y in range(8, 55):
        for x in range(10, 22):
            nx = (x - 15.5) / 6.0
            if nx < -0.45:
                col = wd[3]
            elif nx < 0.15:
                col = cd[4]
            elif nx < 0.55:
                col = wd[3]
            else:
                col = wd[1]
            c.px(x, y, col)

    # --- Tier 1 (Bottom, y=38..53): Cave-Bear Spirit ---
    # Bear ears
    c.rect(9, 38, 11, 40, wd[3])
    c.rect(20, 38, 22, 40, wd[2])
    c.hline(10, 21, 38, dw[1])  # tier divider groove
    # Carved brow & glaring white/ochre eyes
    c.hline(11, 20, 41, cd[5])
    c.rect(11, 42, 13, 43, cr[6])
    c.px(12, 42, dw[0])
    c.rect(18, 42, 20, 43, cr[5])
    c.px(19, 42, dw[0])
    # Snout & roaring red mouth with ivory fangs
    c.rect(13, 43, 18, 45, cd[5])
    c.rect(14, 44, 17, 44, dw[1])
    c.rect(11, 46, 20, 49, rd[2])
    for fx in (12, 15, 19):
        c.px(fx, 46, cr[6])
        c.px(fx, 49, cr[5])
    # Bear paws clasping totem belly (y=50..53)
    c.rect(10, 50, 13, 52, cd[4])
    c.rect(18, 50, 21, 52, cd[3])

    # --- Tier 2 (Middle, y=22..37): Thunder-Eagle Spirit with Outstretched Carved Wings! ---
    c.hline(10, 21, 22, dw[1])
    # Outstretched stepped carved cedar wings painted teal, red-ochre & chalk (x=2..29, y=23..33)
    # Left wing
    c.poly([(2, 23), (10, 24), (10, 33), (5, 31), (3, 27)], wd[2])
    c.poly([(3, 24), (9, 25), (9, 31), (5, 30)], tl[3])
    c.hline(3, 9, 24, rd[4])
    c.hline(4, 9, 27, cr[5])
    c.hline(5, 9, 29, tl[5])
    # Right wing
    c.poly([(21, 24), (29, 23), (28, 27), (26, 31), (21, 33)], wd[1])
    c.poly([(22, 25), (28, 24), (26, 30), (22, 31)], tl[2])
    c.hline(22, 28, 24, rd[3])
    c.hline(22, 27, 27, cr[4])
    c.hline(22, 26, 29, tl[4])
    # Eagle eyes & projecting hooked golden beak
    c.rect(11, 24, 13, 26, cr[6])
    c.px(12, 25, dw[0])
    c.rect(18, 24, 20, 26, cr[5])
    c.px(19, 25, dw[0])
    c.poly([(14, 26), (17, 26), (18, 30), (15, 33), (13, 30)], yl[4])
    c.vline(15, 26, 32, yl[5])
    # Painted breast feathers
    for fy in (34, 36):
        c.hline(12, 19, fy, tl[4])
        c.hline(13, 18, fy + 1, cr[5])

    # --- Tier 3 (Top, y=4..21): Radiant Sun-Spirit Crown ---
    # Wooden sun-ray crest spikes fanning around top head
    rays = [(15, 2), (11, 3), (19, 3), (7, 7), (24, 7), (6, 12), (25, 12)]
    for rx, ry in rays:
        c.thick_line(15, 11, rx, ry, 1, rd[3])
        c.px(rx, ry, og[5])
    # Circular carved sun disc face (cx=15.5, cy=12.5)
    c.ellipse(15.5, 12.5, 6.0, 5.5, rd[3])
    c.ellipse(15.5, 12.5, 4.8, 4.4, og[4])
    c.ellipse(15.2, 12.2, 3.6, 3.2, cr[5])
    # Sun-spirit eyes & ceremonial chant mouth
    c.px(13, 11, dw[0])
    c.px(17, 11, dw[0])
    c.rect(14, 14, 16, 15, rd[2])
    c.hline(11, 20, 19, rd[4])
    c.hline(12, 19, 20, cr[5])

    c.outline_silhouette(dw[0], 1, 1, 30, 61)
    c.shadow_under(6, 25, 61, 62, dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-tot-drm (3x2 = 48x32, Class B)
# Wide hollowed-trunk war drum stretched with painted rawhide and twin bone beaters.
# ---------------------------------------------------------------------------
def make_tot_drm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    rd = R["red"]
    ak = R["aka"]

    # Four carved cedar cradle feet holding massive war drum off the ground (y=23..28)
    for fx in (10, 34):
        c.rect(fx, 23, fx + 3, 28, wd[1])
        c.vline(fx + 1, 23, 27, cd[4])

    # Squat wide hollowed-trunk barrel body (cx=23.5, x=9..38, y=11..26)
    for y in range(12, 27):
        t = (y - 12) / 14.0
        bulge = math.sin(t * math.pi) * 1.8
        hw = int(round(13.5 + bulge))
        for x in range(24 - hw, 24 + hw):
            nx = (x - 23.5) / max(hw, 1)
            if nx < -0.5:
                col = wd[3]
            elif nx < 0.05:
                col = cd[4]
            elif nx < 0.55:
                col = wd[2]
            else:
                col = wd[1]
            c.px(x, y, col)

    # Zigzag rawhide tension thongs laced vertically around barrel perimeter!
    for gx in range(11, 36, 4):
        c.line(gx, 13, gx + 2, 24, cr[4] if gx < 28 else cr[2])
        c.line(gx + 2, 24, gx + 4, 13, ak[5] if gx < 28 else ak[3])
    # Lower rawhide tension hoop
    c.hline(11, 36, 24, ak[4])

    # Broad 3/4 stretched rawhide drumhead on top (cx=23.5, cy=11.5, rx=14.2, ry=6.0)
    c.ellipse(23.5, 12.2, 14.4, 6.2, ch[3])
    c.ellipse(23.5, 11.4, 13.8, 5.6, cr[4])
    c.ellipse(23.2, 11.2, 12.2, 4.8, cr[5])
    # Painted crimson-ochre tribal sun emblem & rays on drumhead!
    c.ellipse(23.5, 11.2, 6.5, 2.6, rd[3])
    c.ellipse(23.5, 11.2, 4.2, 1.6, cr[5])
    c.ellipse(23.5, 11.2, 2.0, 0.9, rd[4])
    for rx, ry in ((14, 11), (33, 11), (23, 7), (23, 15), (17, 8), (30, 14)):
        c.px(rx, ry, rd[3])

    # Grommet stitch dots around rawhide rim
    for i in range(16):
        ang = 2.0 * math.pi * i / 16
        gx = int(round(23.5 + 13.2 * math.cos(ang)))
        gy = int(round(12.0 + 5.4 * math.sin(ang)))
        c.px(gx, gy, dw[2])

    # Twin mammoth-bone drum beaters with fur-wrapped heads resting across right rim!
    c.line(26, 9, 39, 5, cr[6])
    c.ellipse(26.0, 9.0, 2.0, 1.5, ch[5])
    c.line(28, 12, 41, 9, cr[5])
    c.ellipse(28.0, 12.0, 2.0, 1.5, rd[4])

    c.outline_silhouette(dw[0], 6, 3, 43, 29)
    c.shadow_under(9, 38, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-tot-brz (2x3 = 32x48, Class A)
# Pillar of stacked basalt boulders cradling a bright ceremonial wood fire.
# ---------------------------------------------------------------------------
def make_tot_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    ap = R["asphalt"]
    st = R["stone"]
    wd = R["wood"]
    rd = R["red"]
    og = R["orange"]
    rt = R["rooftile"]

    # Stacked dark polygonal basalt boulder pillar (y=21..44)
    courses = [
        (15.5, 41.5, 9.5, 3.2),
        (15.5, 37.0, 8.2, 3.0),
        (15.5, 32.5, 7.2, 2.8),
        (15.5, 28.0, 6.8, 2.6),
        (15.5, 23.5, 8.5, 3.0),  # flared upper brazier corbel
    ]
    for idx, (cx, cy, rx, ry) in enumerate(courses):
        c.ellipse(cx, cy + 0.8, rx, ry, ap[0])
        c.ellipse(cx, cy, rx - 0.4, ry - 0.3, ap[2] if idx % 2 == 0 else st[1])
        # Individual stacked boulder joints & top-left facets
        c.ellipse(cx - rx * 0.35, cy - 0.3, rx * 0.42, ry * 0.65, ap[4])
        c.ellipse(cx + rx * 0.30, cy + 0.2, rx * 0.40, ry * 0.60, ap[1])
        c.px(int(cx - rx * 0.5), int(cy - 1), st[4])
        # Red-ochre ritual stripe painted on middle basalt course
        if idx == 2:
            c.hline(12, 19, int(cy), rd[3])

    # Wide basalt fire-bowl rim at top of pillar (cx=15.5, cy=19.5)
    c.ellipse(15.5, 20.2, 9.8, 3.8, ap[1])
    c.ellipse(15.5, 19.2, 9.5, 3.4, ap[3])
    c.hline(8, 21, 17, st[4])
    # Hollow glowing hearth bowl interior + crossed ceremonial logs
    c.ellipse(15.5, 19.2, 7.4, 2.4, dw[0])
    c.line(10, 19, 21, 17, wd[2])
    c.line(11, 17, 20, 20, wd[3])

    # Base flame silhouette (so outline wraps pillar cleanly, while bright core & sparks go AFTER!)
    c.poly([(11, 19), (13, 10), (15, 6), (18, 11), (20, 19)], rd[2])

    c.outline_silhouette(ap[0], 3, 4, 28, 45)
    c.shadow_under(6, 25, 44, 46, dw[0])

    # Roaring ceremonial wood fire, bright core & rising sparks drawn AFTER outlining!
    c.ellipse(15.5, 19.0, 5.8, 1.8, rd[3])
    # Outer crimson-orange flame tongues
    c.poly([(10, 18), (12, 11), (14, 15), (15, 5), (17, 13), (19, 9), (21, 18)], rd[4])
    # Mid bright orange flame
    c.poly([(12, 18), (13, 13), (15, 7), (17, 14), (18, 11), (19, 18)], og[4])
    # Inner golden-white sacred fire core
    c.poly([(13, 18), (15, 10), (17, 18)], og[5])
    c.vline(15, 12, 18, rt[6])
    c.px(16, 15, rt[6])
    # Warm firelight rim reflections on basalt bowl lip & floating sparks
    c.hline(11, 20, 21, rd[4])
    for sx, sy, col in ((13, 4, og[5]), (17, 3, og[4]), (11, 7, rd[4]), (20, 6, og[5]), (15, 2, rt[6])):
        c.px(sx, sy, col)
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-tot-arc (4x3 = 64x48, Class A)
# Twin curved mammoth ribs lashed overhead with red feathers and hanging bone charms.
# ---------------------------------------------------------------------------
def make_tot_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    st = R["stone"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    tl = R["teal"]
    ak = R["aka"]

    # Left & right stacked boulder cairn sockets anchoring giant mammoth ribs (y=33..43)
    for cx_base in (10.0, 53.0):
        c.ellipse(cx_base, 40.5, 6.2, 3.2, st[1])
        c.ellipse(cx_base, 39.5, 5.6, 2.8, st[3])
        for ox, oy in ((-2.5, 0.5), (2.2, 0.8), (0.0, -1.8)):
            c.ellipse(cx_base + ox, 38.5 + oy, 2.6, 1.8, st[4] if ox <= 0 else st[2])
            c.px(int(cx_base + ox - 1), int(38 + oy), st[5])

    # Sweeping twin bleached mammoth ribs arching overhead & crossing at apex (cx=31.5, y=6)
    left_rib = [(10, 37), (8, 28), (10, 19), (16, 12), (24, 7), (35, 5)]
    right_rib = [(53, 37), (55, 28), (53, 19), (47, 12), (39, 7), (28, 5)]

    for side, pts in ((-1, left_rib), (1, right_rib)):
        for i in range(len(pts) - 1):
            r = 2 if i < 3 else 1
            c.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, cr[2])
        for i in range(len(pts) - 1):
            r = 1 if i < 4 else 1
            c.thick_line(pts[i][0], pts[i][1] - 1, pts[i + 1][0], pts[i + 1][1] - 1, r, cr[5])
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1] - 1, pts[i + 1][0], pts[i + 1][1] - 1, cr[6])

    # Heavy red-ochre rawhide lashing binding crossed rib tips at overhead crown (x=28..35, y=4..8)
    c.rect(28, 5, 35, 8, rd[2])
    c.hline(29, 34, 5, rd[4])
    c.hline(29, 34, 7, ak[5])
    # Secondary rib bindings on upper shoulders
    for bx, by in ((16, 12), (47, 12), (10, 26), (53, 26)):
        c.rect(bx - 1, by - 1, bx + 1, by + 1, rd[3])
        c.px(bx, by - 1, rd[5])

    # Splaying crimson ceremonial eagle/macaw feathers crowning the arch & shoulders!
    feathers = [
        (31, 5, 31, 1), (29, 5, 26, 2), (34, 5, 37, 2),
        (15, 12, 11, 9), (15, 13, 10, 13),
        (48, 12, 52, 9), (48, 13, 53, 13),
    ]
    for x0, y0, x1, y1 in feathers:
        c.line(x0, y0, x1, y1, rd[4])
        c.px(x1, y1, og[4])

    # Hanging carved bone & turquoise shell charms under arch (leaving wide walkable center!)
    charms = [(19, 10, 18), (24, 8, 15), (31, 9, 15), (39, 8, 15), (44, 10, 18)]
    for cx, y_top, y_bot in charms:
        c.vline(cx, y_top, y_bot - 2, ak[4])
        c.px(cx, y_bot - 2, tl[4])        # turquoise shell bead
        c.vline(cx, y_bot - 1, y_bot, cr[6])  # carved bone fang charm
        c.px(cx + 1, y_bot, yl[4])

    c.outline_silhouette(dw[0], 2, 0, 61, 45)
    c.shadow_under(4, 17, 43, 45, dw[0])
    c.shadow_under(46, 59, 43, 45, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-tot-stn (2x3 = 32x48, Class A)
# Standing granite obelisk painted with spiral red-ochre and white-chalk clan glyphs.
# ---------------------------------------------------------------------------
def make_tot_stn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]
    rd = R["red"]
    cr = R["cream"]

    # Base socket of wedging cobbles & mossy turf patches (y=36..44)
    c.ellipse(15.5, 40.5, 10.5, 3.8, ms[1])
    c.ellipse(15.5, 39.8, 9.5, 3.0, ms[3])

    # Standing tapered granite menhir / obelisk (y=4..41)
    # 3/4 Top bevel facet (y=4..9), sunlit left cheek (x=8..11), broad front face (x=11..21), shaded right edge (x=21..23)
    c.poly([(11, 4), (19, 4), (23, 9), (24, 40), (8, 40), (8, 8)], st[1])
    # Top 3/4 beveled crown facet
    c.poly([(11, 4), (19, 4), (21, 8), (11, 9), (9, 7)], st[5])
    c.hline(12, 18, 5, st[6])
    # Left sunlit vertical granite facet
    c.poly([(9, 8), (11, 9), (11, 39), (8, 39)], st[4])
    c.vline(9, 9, 38, st[5])
    # Broad front granite face
    c.rect(12, 9, 20, 39, fl[3])
    # Natural chiseled granite texture flecks
    for gx, gy, col in ((13, 12, st[4]), (19, 15, fl[2]), (12, 26, st[4]), (19, 31, fl[2]), (14, 35, st[2])):
        c.px(gx, gy, col)

    # Painted Red-Ochre Spiral Clan Glyph in center of front slab (cx=16, cy=21)
    spiral_pts = [
        (16, 21), (17, 21), (17, 22), (15, 22), (14, 21), (14, 19),
        (16, 18), (18, 18), (19, 20), (19, 23), (17, 24), (14, 24), (13, 22),
    ]
    for i in range(len(spiral_pts) - 1):
        c.line(spiral_pts[i][0], spiral_pts[i][1], spiral_pts[i + 1][0], spiral_pts[i + 1][1], rd[3])
    c.px(16, 21, rd[5])
    c.px(15, 19, rd[4])

    # White-chalk star/sun glyph above spiral (y=11..15)
    c.vline(16, 11, 15, cr[6])
    c.hline(14, 18, 13, cr[6])
    c.px(15, 12, cr[5])
    c.px(17, 14, cr[5])

    # White-chalk & ochre tribal hunter/wave chevrons below spiral (y=28..34)
    for x in range(13, 20):
        vy = 29 + (x % 2)
        c.px(x, vy, cr[6])
        c.px(x, vy + 3, rd[4])

    # Front wedging boulders & green moss tufts hugging obelisk base
    for sx, sy, rx, ry in ((9, 40, 2.8, 2.0), (14, 41, 3.0, 2.0), (20, 41, 2.8, 2.0), (23, 39, 2.2, 1.6)):
        c.ellipse(sx, sy, rx, ry, st[2])
        c.px(int(sx - 1), int(sy - 1), st[4])
    c.hline(11, 13, 39, ms[4])
    c.hline(18, 20, 38, ms[4])

    c.outline_silhouette(st[0], 3, 2, 28, 44)
    c.shadow_under(6, 26, 43, 45, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-tot-bnr (2x3 = 32x48, Class A)
# Tall lashed pole flying a fringed tiger-stripe hide banner crowned with a skull.
# ---------------------------------------------------------------------------
def make_tot_bnr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    ch = R["cha"]
    fw = R["floorwood"]
    cr = R["cream"]
    rd = R["red"]

    # Stone cairn base anchoring banner pole (y=38..44)
    c.ellipse(15.5, 41.5, 7.5, 3.0, st[1])
    for sx, sy in ((11, 41), (15, 42), (20, 41), (15, 39)):
        c.ellipse(sx, sy, 2.5, 1.8, st[3])
        c.px(sx - 1, sy - 1, st[5])

    # Tall central cedar standard pole (x=15..16, y=8..40)
    c.vline(15, 8, 40, cd[5])
    c.vline(16, 8, 40, wd[2])

    # Horizontal bone-tipped banner crossbar (x=6..25, y=12..13)
    c.hline(6, 25, 12, cd[5])
    c.hline(6, 25, 13, wd[3])
    c.px(5, 12, cr[6])
    c.px(26, 12, cr[5])

    # Fringed sabertooth-tiger hide banner hanging from crossbar (x=8..23, y=13..35)
    c.poly([(8, 13), (23, 13), (22, 31), (19, 33), (15, 30), (12, 33), (9, 31)], ch[3])
    c.poly([(9, 14), (22, 14), (21, 30), (19, 32), (15, 29), (12, 32), (10, 30)], ch[5])
    c.vline(9, 14, 29, ch[6])
    # Bold dark sabertooth-tiger stripes & red-ochre clan border band
    c.hline(9, 22, 15, rd[3])
    for sy in (18, 22, 26):
        c.line(10, sy, 14, sy + 1, dw[1])
        c.line(21, sy, 17, sy + 1, dw[1])
        c.px(15, sy - 1, fw[5])
    # Swaying rawhide & red-feather fringe tassels along bottom hem (y=32..36)
    for fx in range(9, 23, 2):
        c.vline(fx, 31, 35, ch[4] if (fx % 4 == 1) else rd[4])

    # Horned predator/bison skull crowning top of standard pole (cx=15.5, y=3..11)
    # Sweeping horns left & right
    c.line(12, 6, 7, 3, cr[4])
    c.px(7, 2, cr[6])
    c.line(19, 6, 24, 3, cr[3])
    c.px(24, 2, cr[5])
    # Bleached skull cranium & snout + twin sabertooth fangs!
    c.ellipse(15.5, 6.5, 3.6, 2.8, cr[5])
    c.rect(14, 8, 17, 10, cr[4])
    c.hline(13, 17, 5, cr[6])
    c.px(14, 7, dw[0])  # left eye socket
    c.px(17, 7, dw[0])  # right eye socket
    c.vline(13, 9, 11, cr[6])  # left saber fang
    c.vline(18, 9, 11, cr[5])  # right saber fang
    # Red-ochre lashing below skull
    c.rect(14, 11, 17, 13, rd[4])

    c.outline_silhouette(dw[0], 3, 1, 28, 45)
    c.shadow_under(7, 24, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-tot-chm (2x3 = 32x48, Class A)
# Forked branch stand hung with hollow bird-bone chimes and painted river shells.
# ---------------------------------------------------------------------------
def make_tot_chm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["stone"]
    ms = R["moss"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    ak = R["aka"]

    # Mossy river-stone base (y=38..44)
    c.ellipse(15.0, 41.5, 8.0, 3.0, st[1])
    c.ellipse(14.5, 40.8, 6.8, 2.4, st[3])
    c.hline(10, 14, 40, ms[4])
    c.hline(17, 20, 41, st[5])

    # Gnarled curving driftwood trunk dividing into wide forked upper branches (y=6..40)
    c.thick_line(14, 40, 13, 22, 1, wd[2])
    c.line(13, 40, 12, 22, cd[5])
    # Left sweeping branch (x=13,y=22 -> x=5,y=10)
    c.thick_line(13, 22, 5, 10, 1, wd[2])
    c.line(12, 21, 5, 9, cd[5])
    # Right tall sweeping branch + horizontal side twig (x=13,y=22 -> x=25,y=7)
    c.thick_line(13, 22, 20, 11, 1, wd[2])
    c.thick_line(20, 11, 26, 8, 1, wd[2])
    c.line(13, 21, 20, 10, cd[5])
    c.line(20, 10, 26, 7, cd[5])
    # Crossed horizontal bone-spacer bar tied across fork (x=7..24, y=13)
    c.hline(7, 24, 13, cd[4])
    c.px(8, 13, rd[4])
    c.px(21, 13, rd[4])

    # Six suspended hollow bird-bone chimes & painted river-shell strands!
    # Format: (x, y_cord_top, bone_y0, bone_y1, shell_y, shell_col)
    strands = [
        (7, 13, 17, 24, 26, tl[4]),
        (10, 14, 19, 28, 30, rd[4]),
        (16, 14, 17, 25, 27, tl[5]),
        (19, 14, 20, 30, 32, rd[4]),
        (22, 12, 16, 26, 28, tl[4]),
        (25, 9, 14, 22, 24, rd[5]),
    ]
    for sx, y_top, by0, by1, sy, scol in strands:
        c.vline(sx, y_top, by0 - 1, ak[4])  # fine sinew suspension cord
        # Hollow bleached bird-bone tube chime
        c.vline(sx, by0, by1, cr[6])
        c.px(sx, by0, cr[4])
        c.px(sx, by1, cr[3])
        # Painted / iridescent river-shell clapper dangling below bone tube
        c.px(sx, sy - 1, ak[4])
        c.rect(sx - 1, sy, sx, sy + 1, scol)
        c.px(sx - 1, sy, cr[6])

    c.outline_silhouette(dw[0], 3, 5, 28, 45)
    c.shadow_under(6, 24, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-tot-cir (4x2 = 64x32, Class B)
# Curved bench of smooth flat boulders arranged around a small ochre offering bowl.
# ---------------------------------------------------------------------------
def make_tot_cir() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    rt = R["rooftile"]
    rd = R["red"]
    cr = R["cream"]
    sl = R["soil"]

    # Tamped ceremonial earth crescent bed underneath boulders
    c.ellipse(31.5, 19.5, 27.5, 9.5, sl[1])
    c.ellipse(31.5, 21.5, 16.0, 5.5, sl[2])

    # Five smooth flat-topped elder seating boulders arranged in a 3/4 semicircular arc!
    # (cx, cy, rx, ry) from left wing -> back crown -> right wing
    boulders = [
        (23.5, 10.5, 6.2, 3.6),   # back-left elder seat
        (39.5, 10.5, 6.2, 3.6),   # back-right elder seat
        (31.5, 9.2, 6.6, 3.6),    # center-back chief shaman seat
        (12.0, 16.5, 6.5, 4.0),   # front-left wing seat
        (51.0, 16.5, 6.5, 4.0),   # front-right wing seat
    ]
    for idx, (bx, by, rx, ry) in enumerate(boulders):
        # Front vertical stone mass (3/4 thickness 4px)
        c.ellipse(bx, by + 3.2, rx, ry, st[1])
        c.ellipse(bx, by + 2.2, rx, ry, fl[2])
        # Smooth flat-polished 3/4 seating top plane
        c.ellipse(bx, by, rx - 0.3, ry - 0.5, st[4])
        c.ellipse(bx - 0.5, by - 0.4, rx - 1.5, ry - 1.2, st[5])
        c.hline(int(bx - rx * 0.5), int(bx + rx * 0.4), int(by - ry + 1), st[6])
        # Subtle red-ochre spiral dot painted on front face of center boulder
        if idx == 2:
            c.px(31, 12, rd[4])
            c.px(32, 12, cr[5])

    # Central ritual stone ring & ochre terracotta offering bowl in foreground court (cx=31.5, cy=22.0)
    c.ellipse(31.5, 22.8, 6.5, 3.0, fl[2])
    c.ellipse(31.5, 22.2, 5.2, 2.3, rt[2])
    c.ellipse(31.5, 21.4, 4.6, 2.0, rt[4])
    # Sacred crimson-ochre pigment & bone offerings inside bowl
    c.ellipse(31.5, 21.2, 3.2, 1.3, rd[3])
    c.hline(30, 32, 21, rd[5])
    # Small bleached bone wand resting beside offering bowl
    c.line(23, 24, 27, 25, cr[6])
    c.px(38, 24, cr[5])

    c.outline_silhouette(st[0], 3, 4, 60, 28)
    c.shadow_under(5, 58, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-tot-msk (3x2 = 48x32, Class B)
# Wooden crossbar displaying three painted bark and horn shaman masks.
# ---------------------------------------------------------------------------
def make_tot_msk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    md = R["midori"]
    sw = R["straw"]
    yl = R["yellow"]

    # Twin wooden display uprights + base feet + horizontal crossbar (x=4..43, y=5..28)
    for px0 in (5, 40):
        c.rect(px0 - 1, 25, px0 + 3, 27, wd[2])
        c.rect(px0, 6, px0 + 2, 26, wd[1])
        c.vline(px0 + 1, 6, 25, cd[5])
    c.rect(4, 9, 43, 11, wd[2])
    c.hline(4, 43, 9, cd[5])

    # --- Mask 1 (Left, cx=13, y=7..23): Horned Dark-Bark Beast Mask ---
    # Curved white horns sprouting from mask temples
    c.line(9, 9, 7, 5, cr[5])
    c.px(7, 4, cr[6])
    c.line(17, 9, 19, 5, cr[4])
    c.px(19, 4, cr[5])
    # Oval dark bark shield face
    c.ellipse(13.0, 15.0, 4.2, 5.5, dw[2])
    c.ellipse(13.0, 14.8, 3.4, 4.6, wd[3])
    # White chalk war-paint eye slits & bared fangs
    c.hline(10, 12, 13, cr[6])
    c.hline(14, 16, 13, cr[6])
    c.px(11, 14, dw[0])
    c.px(15, 14, dw[0])
    c.hline(11, 15, 18, rd[3])
    c.px(11, 17, cr[6])
    c.px(15, 17, cr[6])
    # Raffia/straw beard fringe hanging below chin
    for fx in range(10, 17, 2):
        c.vline(fx, 20, 23, sw[4])

    # --- Mask 2 (Center, cx=24, y=5..24): Crimson-Ochre & Feather Sun Shaman Mask ---
    # Tall red & golden feather plume crown
    for fx, fy, col in ((24, 3, rd[4]), (22, 4, yl[4]), (26, 4, yl[4]), (23, 5, rd[5]), (25, 5, rd[4])):
        c.vline(fx, fy, 8, col)
    c.ellipse(24.0, 15.0, 4.5, 5.8, rd[2])
    c.ellipse(24.0, 14.8, 3.6, 4.8, rd[4])
    # Turquoise shell third-eye + chalk concentric eye rings
    c.px(24, 11, tl[5])
    c.rect(21, 13, 22, 14, cr[6])
    c.px(22, 14, dw[0])
    c.rect(26, 13, 27, 14, cr[6])
    c.px(26, 14, dw[0])
    c.hline(22, 26, 18, cr[6])
    c.hline(23, 25, 19, dw[0])

    # --- Mask 3 (Right, cx=35, y=8..23): Emerald-Moss & Bone Forest-Spirit Mask ---
    # Antler prong ears
    c.line(32, 9, 31, 6, cr[5])
    c.line(38, 9, 39, 6, cr[5])
    c.ellipse(35.0, 15.0, 4.2, 5.4, md[2])
    c.ellipse(35.0, 14.8, 3.4, 4.5, md[4])
    # Bleached skull-like upper bridge & hollow eyes
    c.hline(32, 38, 13, cr[5])
    c.vline(35, 12, 17, cr[6])
    c.px(33, 14, dw[0])
    c.px(37, 14, dw[0])
    c.hline(33, 37, 18, yl[4])
    # Red ear tassels
    c.vline(30, 15, 18, rd[4])
    c.vline(40, 15, 18, rd[3])

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(4, 44, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-tot-tph (3x3 = 48x48, Class A)
# Stone cairn topped with sweeping megaloceros antlers bound in red leather strips.
# ---------------------------------------------------------------------------
def make_tot_tph() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    ms = R["moss"]

    # Stepped dry-stone trophy cairn mound (cx=23.5, y=22..43)
    cairn_stones = [
        # Bottom wide ring
        (12, 41, 4.0, 2.5), (18, 42, 4.2, 2.6), (24, 42, 4.5, 2.6), (30, 42, 4.2, 2.6), (35, 41, 3.8, 2.5),
        # Second course
        (14, 37, 3.8, 2.4), (20, 38, 4.0, 2.5), (27, 38, 4.0, 2.5), (33, 37, 3.8, 2.4),
        # Third course
        (16, 33, 3.6, 2.3), (23, 34, 4.2, 2.5), (30, 33, 3.6, 2.3),
        # Fourth course
        (18, 29, 3.5, 2.2), (24, 29, 3.8, 2.3), (29, 29, 3.5, 2.2),
        # Capstone altar block
        (23.5, 25.0, 5.8, 2.8),
    ]
    for idx, (sx, sy, rx, ry) in enumerate(cairn_stones):
        c.ellipse(sx, sy + 0.8, rx, ry, st[1])
        c.ellipse(sx, sy, rx - 0.3, ry - 0.3, st[3] if (idx % 2 == 0) else fl[3])
        c.ellipse(sx - 0.7, sy - 0.5, rx * 0.55, ry * 0.55, st[5])
    # Moss patches & painted red-ochre hunter hand-mark on front cairn boulder
    c.hline(13, 16, 39, ms[3])
    c.hline(31, 34, 39, ms[4])
    c.rect(22, 33, 24, 34, rd[4])

    # Giant Megaloceros (Irish elk) bleached skull resting on capstone (cx=23.5, y=17..25)
    c.poly([(20, 17), (27, 17), (26, 22), (24, 26), (23, 26), (21, 22)], cr[3])
    c.poly([(21, 17), (26, 17), (25, 22), (23, 25), (22, 22)], cr[5])
    c.vline(23, 17, 24, cr[6])
    c.px(21, 20, dw[0])  # left eye orbit
    c.px(26, 20, dw[0])  # right eye orbit
    # Red-ochre clan stripe across skull forehead
    c.hline(21, 26, 18, rd[4])

    # Sweeping palmate Megaloceros antlers spanning wide left (x=3..20) & right (x=27..44)!
    # Left palmate antler paddle & upward tines
    c.poly([(20, 18), (13, 15), (6, 10), (4, 13), (9, 18), (15, 19)], cr[3])
    c.poly([(19, 17), (13, 14), (7, 10), (6, 12), (10, 17), (15, 18)], cr[5])
    for tx0, ty0, tx1, ty1 in ((6, 11, 3, 6), (9, 12, 8, 5), (13, 14, 12, 7), (16, 16, 16, 10)):
        c.line(tx0, ty0, tx1, ty1, cr[6])
        c.px(tx1, ty1 + 1, yl[4])

    # Right palmate antler paddle & upward tines
    c.poly([(27, 18), (34, 15), (41, 10), (43, 13), (38, 18), (32, 19)], cr[2])
    c.poly([(28, 17), (34, 14), (40, 10), (41, 12), (37, 17), (32, 18)], cr[4])
    for tx0, ty0, tx1, ty1 in ((41, 11, 44, 6), (38, 12, 39, 5), (34, 14, 35, 7), (31, 16, 31, 10)):
        c.line(tx0, ty0, tx1, ty1, cr[5])
        c.px(tx1, ty1, cr[6])

    # Fluttering crimson leather victory ribbons tied to both antler beams!
    for rx, y_knot, y_end in ((11, 17, 26), (14, 18, 24), (33, 18, 24), (36, 17, 26)):
        c.rect(rx, y_knot - 1, rx + 1, y_knot, rd[5])
        c.vline(rx, y_knot + 1, y_end, rd[4])
        c.px(rx + 1, y_end - 1, rd[3])

    c.outline_silhouette(dw[0], 1, 3, 46, 45)
    c.shadow_under(8, 39, 44, 46, dw[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-tot-big", 2, 4, "Class A", make_tot_big),
    ("ph-w01-tot-drm", 3, 2, "Class B", make_tot_drm),
    ("ph-w01-tot-brz", 2, 3, "Class A", make_tot_brz),
    ("ph-w01-tot-arc", 4, 3, "Class A", make_tot_arc),
    ("ph-w01-tot-stn", 2, 3, "Class A", make_tot_stn),
    ("ph-w01-tot-bnr", 2, 3, "Class A", make_tot_bnr),
    ("ph-w01-tot-chm", 2, 3, "Class A", make_tot_chm),
    ("ph-w01-tot-cir", 4, 2, "Class B", make_tot_cir),
    ("ph-w01-tot-msk", 3, 2, "Class B", make_tot_msk),
    ("ph-w01-tot-tph", 3, 3, "Class A", make_tot_tph),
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
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 24, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Prehistoric Tribal Village - Batch ph01_b05 Plaza Totems, Drums, Braziers & Monoliths (4x QA | prehistoric.json)",
        fill=(240, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 36, 255),
            outline=(78, 66, 74, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 62, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 70, 82, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 70, 82, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 98, 104, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 48, 255), outline=(118, 102, 108, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(182, 166, 160, 255))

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

    verify_against_catalog("ph01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
