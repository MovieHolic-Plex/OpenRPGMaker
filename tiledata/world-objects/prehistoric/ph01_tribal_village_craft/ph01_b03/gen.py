#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b03.

Slug: ph01_tribal_village_craft / Batch: ph01_b03
Title: 원시 화덕·훈제·돌솥·저장 구덩이·식량 건조 (10)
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
# 1. ph-w01-cok-pit (3x3 = 48x48, Class B)
# Circular river-cobble firepit glowing with warm orange embers and crossed charred logs.
# ---------------------------------------------------------------------------
def make_cok_pit() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    rt = R["rooftile"]
    sl = R["soil"]

    cx, cy = 23.5, 25.5
    # Scorched earth & outer grey ash bed
    c.ellipse(cx, cy + 1.0, 19.5, 13.5, sl[1])
    c.ellipse(cx, cy, 17.5, 11.8, cn[1])
    c.ellipse(cx, cy, 13.5, 8.8, kr[0])

    # Back half of river-cobble ring (drawn behind logs)
    n_stones = 14
    for i in range(n_stones):
        ang = 2.0 * math.pi * i / n_stones
        if math.sin(ang) < 0:
            sx = cx + 15.6 * math.cos(ang)
            sy = cy + 10.2 * math.sin(ang)
            c.ellipse(sx, sy + 0.8, 3.8, 2.8, st[1])
            c.ellipse(sx, sy, 3.6, 2.5, st[3])
            c.px(int(sx - 1), int(sy - 1), st[5])
            # Warm firelight reflection on inner face of rear cobbles
            c.px(int(sx), int(sy + 1), rt[4])

    # Ember bed base inside pit
    c.ellipse(cx, cy + 0.5, 10.2, 6.2, rd[1])
    c.ellipse(cx, cy + 0.5, 8.0, 4.8, rd[3])

    # Crossed charred oak logs & split firewood inside firepit
    c.thick_line(13, 21, 34, 29, 2, dw[1])
    c.thick_line(14, 20, 22, 23, 1, R["wood"][3])  # unburned outer log end
    c.thick_line(34, 20, 14, 30, 2, kr[1])
    c.thick_line(27, 23, 34, 20, 1, R["wood"][4])
    c.thick_line(23, 17, 24, 31, 1, kr[0])

    # Front half of river-cobble ring (drawn in front of ember bed)
    for i in range(n_stones):
        ang = 2.0 * math.pi * i / n_stones
        if math.sin(ang) >= 0:
            sx = cx + 15.6 * math.cos(ang)
            sy = cy + 10.2 * math.sin(ang)
            c.ellipse(sx, sy + 1.0, 4.0, 2.9, st[1])
            c.ellipse(sx, sy, 3.8, 2.6, st[3] if (i % 2 == 0) else R["flagstone"][3])
            c.hline(int(sx - 2), int(sx + 1), int(sy - 1), st[5])
            c.px(int(sx - 1), int(sy - 2), rt[4])  # inner rim fire glow

    c.outline_silhouette(dw[0], 2, 10, 45, 42)
    c.shadow_under(6, 41, 40, 42, dw[0])

    # Bright glowing hearth embers, flame tongues & sparks drawn AFTER outlining!
    c.ellipse(cx, cy - 0.5, 5.2, 3.0, og[3])
    c.ellipse(cx, cy - 1.0, 3.2, 2.0, og[5])
    # Flickering flame tongues rising between crossed logs
    c.poly([(21, 25), (23, 14), (26, 25)], og[4])
    c.poly([(22, 25), (23, 17), (25, 25)], og[5])
    c.vline(23, 19, 24, rt[6])
    c.poly([(18, 26), (19, 18), (21, 26)], rd[4])
    c.vline(19, 20, 25, og[4])
    c.poly([(26, 26), (28, 19), (29, 26)], og[3])
    c.px(27, 21, og[5])
    # Glowing ember cracks along charred logs & floating sparks
    for gx, gy, col in (
        (19, 24, og[4]), (21, 27, rd[4]), (25, 27, og[5]), (28, 25, rd[4]),
        (22, 11, og[5]), (25, 9, og[4]), (20, 8, rd[4]), (26, 13, rt[6]),
    ):
        c.px(gx, gy, col)
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-cok-smk (3x3 = 48x48, Class A)
# Tall tripod of bound poles suspending salted meat strips over smoldering green-twig smoke.
# ---------------------------------------------------------------------------
def make_cok_smk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    md = R["midori"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    cn = R["concrete"]
    og = R["orange"]
    ak = R["aka"]

    # Low stone-ring smolder pit at base (cx=23.5, cy=38.5)
    c.ellipse(23.5, 39.0, 12.0, 5.2, st[1])
    c.ellipse(23.5, 38.5, 10.0, 4.0, dw[1])
    for sx in (12, 16, 21, 26, 31, 35):
        c.ellipse(sx, 41.5 if 15 < sx < 32 else 38.5, 2.5, 1.8, st[3])
        c.px(sx - 1, 40 if 15 < sx < 32 else 37, st[5])
    # Smoldering green-twig bed inside pit
    for tx in range(16, 31, 3):
        c.line(tx, 39, tx + 3, 37, md[3])
        c.px(tx + 1, 38, md[5])

    # Rear tripod pole (center-back x=23..24 -> foot x=24, y=35)
    c.line(23, 5, 25, 35, wd[2])
    c.line(24, 5, 26, 35, wd[1])

    # Horizontal smoking crossbar lashed mid-way across tripod (x=12..35, y=17..18)
    c.hline(12, 35, 17, cd[5])
    c.hline(12, 35, 18, wd[3])

    # Five suspended salted/smoked meat strips hanging from crossbar (y=18..31)
    for idx, mx in enumerate((15, 19, 23, 27, 31)):
        bot_y = 29 + (idx % 2) * 2
        c.vline(mx, 16, 18, ak[5])  # sinew hook
        c.rect(mx - 1, 19, mx + 1, bot_y, mp[2])
        c.vline(mx - 1, 19, bot_y - 1, rd[3])
        c.vline(mx, 20, bot_y - 1, mp[4])
        # White salt & fat marbling streaks
        c.px(mx, 22, cr[5])
        c.px(mx - 1, 26, cr[4])

    # Front-left and front-right tall tripod poles meeting at lashed apex (cx=23, cy=7)
    c.thick_line(24, 5, 6, 42, 1, wd[2])
    c.line(23, 5, 5, 42, cd[5])
    c.thick_line(22, 5, 41, 42, 1, wd[2])
    c.line(23, 5, 42, 42, cd[4])

    # Rawhide apex binding & crossbar lashings
    c.rect(21, 6, 25, 9, ak[3])
    c.hline(22, 24, 7, ak[5])
    c.rect(14, 16, 16, 18, ak[4])
    c.rect(31, 16, 33, 18, ak[4])

    c.outline_silhouette(dw[0], 3, 3, 44, 45)
    c.shadow_under(5, 42, 44, 46, dw[0])

    # Smoldering embers + thin rising smoke wisps drawn AFTER outlining
    for ex, ey, col in ((20, 39, rd[3]), (23, 39, og[4]), (26, 38, og[3]), (22, 38, og[5])):
        c.px(ex, ey, col)
    for wx, wy in ((21, 34), (22, 32), (25, 33), (24, 31)):
        c.px(wx, wy, cn[5])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-cok-pot (2x2 = 32x32, Class B)
# Suspended rawhide boiling pouch on tripod stakes surrounded by glowing hearth stones.
# ---------------------------------------------------------------------------
def make_cok_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    gl = R["glass"]
    st = R["stone"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    # Four angled wooden stakes planted in ground (back stakes first)
    c.line(7, 7, 10, 25, wd[2])
    c.line(24, 7, 21, 25, wd[2])

    # Sagging stitched rawhide boiling pouch suspended in center (cx=15.5, y=10..23)
    c.ellipse(15.5, 17.5, 6.8, 5.5, ch[2])
    c.ellipse(15.2, 16.8, 6.0, 4.8, ch[4])
    c.ellipse(14.5, 16.5, 4.2, 3.2, ch[5])
    # Sinew vertical seam stitches on pouch belly
    for sy in range(15, 22, 2):
        c.px(16, sy, cr[5])
    # 3/4 Open pouch mouth & simmering hot water + submerged boiling stone
    c.ellipse(15.5, 12.2, 6.2, 2.5, ch[3])
    c.ellipse(15.5, 12.2, 5.0, 1.8, gl[3])
    c.hline(12, 18, 12, gl[5])
    c.px(14, 11, cr[6])  # steam bubble glint

    # Rawhide corner thongs tying pouch to stakes
    c.line(5, 8, 10, 12, ch[5])
    c.line(26, 8, 21, 12, ch[4])

    # Front left & right stakes
    c.thick_line(4, 7, 7, 27, 1, wd[2])
    c.line(4, 7, 7, 27, cd[5])
    c.thick_line(27, 7, 24, 27, 1, wd[2])
    c.line(26, 7, 23, 27, cd[4])

    # Heated hearth boiling cobbles clustered around base + wooden tongs
    for sx, sy in ((11, 25), (15, 26), (19, 25), (22, 23)):
        c.ellipse(sx, sy, 2.3, 1.6, st[2])
        c.px(sx - 1, sy - 1, st[4])
    # Wooden stone-lifting tongs resting at front-left
    c.line(8, 27, 14, 24, cd[5])

    c.outline_silhouette(dw[0], 2, 5, 29, 29)
    c.shadow_under(5, 26, 28, 30, dw[0])

    # Red-hot glowing core on heated boiling stones AFTER outlining
    for gx, gy, col in ((15, 26, og[4]), (14, 25, og[5]), (19, 25, rd[4]), (11, 25, rd[3])):
        c.px(gx, gy, col)
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-cok-trn (2x2 = 32x32, Class B)
# Deep hollowed basalt mortar with heavy cylindrical stone pestle and scattered acorns.
# ---------------------------------------------------------------------------
def make_cok_trn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    ap = R["asphalt"]
    kr = R["kuro"]
    st = R["stone"]
    yl = R["yellow"]
    fw = R["floorwood"]

    # Heavy dark basalt boulder mortar (cx=15.0, y=10..26)
    c.poly([(7, 14), (23, 14), (24, 22), (20, 26), (10, 26), (6, 22)], ap[0])
    c.poly([(8, 14), (22, 14), (23, 21), (19, 25), (11, 25), (7, 21)], ap[2])
    # Pecked basalt facets & left top-left highlight
    c.poly([(8, 14), (14, 15), (13, 24), (8, 21)], ap[3])
    c.vline(9, 15, 21, ap[4])

    # 3/4 Top rim of hollowed mortar (cx=15.0, cy=13.0)
    c.ellipse(15.0, 13.0, 8.2, 3.8, ap[4])
    c.ellipse(15.0, 13.0, 7.2, 3.2, ap[5])
    # Deep hollowed dark grinding bowl + golden crushed acorn meal inside
    c.ellipse(15.0, 13.2, 5.6, 2.4, kr[0])
    c.ellipse(14.8, 13.6, 4.4, 1.6, yl[3])
    c.hline(12, 17, 14, yl[5])

    # Heavy cylindrical grey-granite pestle leaning upright out of basin (top-right)
    c.thick_line(16, 13, 21, 4, 2, st[2])
    c.thick_line(15, 13, 20, 4, 1, st[4])
    c.line(15, 12, 20, 4, st[6])

    # Scattered whole acorns around mortar base (warm nut body + dark cupule cap)
    for ax, ay in ((5, 25), (8, 27), (22, 26), (25, 24), (24, 27)):
        c.px(ax, ay, fw[4])
        c.px(ax + 1, ay, fw[3])
        c.px(ax, ay - 1, dw[2])

    c.outline_silhouette(kr[0], 2, 2, 29, 29)
    c.shadow_under(5, 26, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-cok-dry (3x2 = 48x32, Class B)
# Horizontal birch rack hung with split sun-dried river fish and smoked jerky.
# ---------------------------------------------------------------------------
def make_cok_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["tile"]
    ak = R["aka"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]

    # Rear forked birch supports & rear jerky rail (y=5..25)
    for rx in (8, 38):
        c.rect(rx, 5, rx + 1, 24, cd[2])
    c.hline(7, 40, 6, cd[4])
    c.hline(7, 40, 7, wd[3])

    # Rear row: dark smoked venison jerky slabs (x=25..36, y=8..20)
    for jx in (26, 30, 34):
        c.rect(jx, 8, jx + 2, 19, mp[2])
        c.vline(jx, 8, 18, rd[3])
        c.px(jx + 1, 12, cr[4])

    # Front horizontal pale-birch drying pole (x=4..43, y=9..10)
    c.hline(4, 43, 9, cd[6])
    c.hline(4, 43, 10, cd[4])
    for bx in (11, 19, 28, 36):
        c.px(bx, 9, dw[2])

    # Front row left-center: 3 split sun-dried river fish (salmon/trout) hung tail-up!
    for fx in (11, 17, 23):
        # Tail loop lashed over pole
        c.px(fx, 8, ak[4])
        c.hline(fx - 1, fx + 1, 11, tl[4])
        # Split butterfly fish body: silver-blue skin edge + terracotta-salmon flesh + white spine ribs
        c.poly([(fx - 2, 12), (fx + 2, 12), (fx + 2, 21), (fx, 24), (fx - 2, 21)], tl[2])
        c.rect(fx - 1, 13, fx + 1, 21, ak[4])
        c.vline(fx, 13, 21, cr[5])  # central fishbone spine
        for ry in (15, 17, 19):
            c.px(fx - 1, ry, ak[6])
            c.px(fx + 1, ry, rd[3])
        c.vline(fx - 2, 13, 20, tl[5])  # silvery scale rim

    # Front row right: 2 thick braided jerky twists (x=29..36)
    for kx in (30, 35):
        c.vline(kx, 8, 10, ak[5])
        c.rect(kx - 1, 11, kx + 1, 23, mp[3])
        c.vline(kx - 1, 11, 22, rd[4])
        c.px(kx, 15, mp[5])
        c.px(kx, 19, mp[5])

    # Front forked pale-birch A-frame uprights on left & right ends
    for ux in (5, 41):
        c.rect(ux, 7, ux + 2, 27, cd[4])
        c.vline(ux, 7, 27, cd[6])
        c.vline(ux + 2, 8, 27, wd[3])
        # Birch lenticel ticks & forked notch top
        for ly in (13, 18, 23):
            c.px(ux + 1, ly, dw[1])
        c.px(ux - 1, 7, cd[5])
        c.px(ux + 3, 7, cd[3])
        c.rect(ux, 9, ux + 2, 10, ak[4])

    c.outline_silhouette(dw[0], 2, 3, 45, 29)
    c.shadow_under(4, 43, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-cok-cel (3x2 = 48x32, Class B)
# Stone-rimmed root cellar pit covered by a bark-and-turf hatch weighted with cobbles.
# ---------------------------------------------------------------------------
def make_cok_cel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sl = R["soil"]
    st = R["stone"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    md = R["midori"]
    fw = R["floorwood"]

    # Sunken earthen mound & stone-rimmed pit curb (x=3..44, y=7..27)
    c.ellipse(23.5, 18.0, 20.0, 9.5, sl[1])
    c.ellipse(23.5, 17.2, 18.2, 8.2, sl[2])

    # Ring of rough retaining cobbles forming the cellar pit rim
    rim_pts = [
        (7, 17), (10, 12), (16, 10), (23, 9), (30, 10), (36, 12), (40, 17),
        (38, 22), (32, 25), (24, 26), (15, 25), (9, 22),
    ]
    for rx, ry in rim_pts:
        c.ellipse(rx, ry, 3.2, 2.2, st[1])
        c.ellipse(rx - 0.4, ry - 0.4, 2.3, 1.5, st[3])
        c.px(rx - 1, ry - 1, st[5])

    # Dark cellar opening under slightly-ajar right side of hatch + stored tubers gleaming inside
    c.ellipse(24.0, 17.0, 12.5, 5.5, dw[0])
    for tx, ty in ((31, 16), (33, 18), (30, 19)):
        c.px(tx, ty, fw[4])
        c.px(tx + 1, ty, fw[3])

    # Heavy bark-and-split-plank insulated hatch lid shifted slightly left-up (x=10..33, y=9..23)
    c.chamfer_rect(10, 10, 32, 23, 2, wd[1])
    c.chamfer_rect(11, 10, 31, 21, 2, wd[3])
    # Horizontal bark planks & cross-battens
    for py in (13, 16, 19):
        c.hline(11, 31, py, wd[1])
        c.hline(11, 30, py - 1, cd[3])
    c.vline(15, 11, 21, cd[4])
    c.vline(27, 11, 21, cd[3])

    # Insulated green moss-and-turf sod blanket layered over central hatch planks
    c.poly([(13, 11), (26, 11), (28, 16), (24, 20), (14, 19), (12, 15)], ms[1])
    c.poly([(14, 12), (25, 12), (26, 16), (23, 19), (15, 18)], ms[3])
    for mx, my, col in ((16, 13, md[5]), (19, 14, ms[4]), (22, 13, md[4]), (17, 16, ms[4]), (21, 17, md[5])):
        c.px(mx, my, col)
        c.px(mx + 1, my, ms[3])

    # Two heavy grey weighting cobbles holding down the hatch corners
    for wx, wy in ((17, 16), (27, 18)):
        c.ellipse(wx, wy + 0.6, 2.8, 2.0, st[1])
        c.ellipse(wx, wy, 2.6, 1.8, st[4])
        c.px(wx - 1, wy - 1, st[6])

    c.outline_silhouette(dw[0], 2, 5, 45, 29)
    c.shadow_under(6, 41, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-cok-grn (2x2 = 32x32, Class B)
# Curved saddle quern stone with upper rubbing muller and mounded pale grain meal.
# ---------------------------------------------------------------------------
def make_cok_grn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    sw = R["straw"]
    st = R["stone"]
    fl = R["flagstone"]
    cr = R["cream"]
    yl = R["yellow"]

    # Woven straw flour-catcher mat underneath front of quern (x=4..28, y=16..28)
    c.chamfer_rect(4, 16, 27, 27, 2, sw[1])
    c.chamfer_rect(5, 17, 26, 26, 2, sw[3])
    for x in range(6, 26, 2):
        c.px(x, 25, sw[4])
        c.px(x + 1, 23, sw[2])

    # Concave granite saddle-quern lower block (sloping forward from y=7..23)
    # Front stone block elevation
    c.poly([(6, 15), (25, 15), (26, 20), (22, 23), (9, 23), (5, 20)], st[1])
    c.poly([(7, 16), (24, 16), (24, 20), (21, 22), (10, 22), (7, 20)], fl[2])
    # Curved concave 3/4 top grinding trough (y=7..18)
    c.poly([(8, 7), (23, 7), (25, 13), (24, 18), (7, 18), (6, 13)], st[3])
    c.poly([(9, 8), (22, 8), (23, 13), (22, 17), (9, 17), (8, 13)], st[4])
    c.hline(9, 22, 8, st[6])  # raised back lip of saddle quern

    # Streaked pale golden wild-grain meal along trough & mounded onto front straw mat
    c.ellipse(15.5, 15.0, 5.5, 2.5, yl[4])
    c.ellipse(15.5, 22.5, 5.8, 2.6, yl[3])
    c.ellipse(15.5, 22.0, 4.5, 2.0, cr[5])
    c.hline(14, 17, 19, cr[6])  # flour spill cascade down front lip
    c.hline(13, 18, 21, cr[6])

    # Oval two-handed granite rubbing muller stone resting across upper-middle trough (cx=15.5, cy=12.0)
    c.ellipse(15.5, 12.6, 6.2, 2.8, st[1])
    c.ellipse(15.5, 11.6, 6.0, 2.6, st[4])
    c.ellipse(15.0, 11.0, 4.4, 1.6, st[5])
    c.hline(12, 18, 10, st[6])

    c.outline_silhouette(dw[0], 2, 5, 29, 29)
    c.shadow_under(5, 26, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-cok-jar (2x2 = 32x32, Class B)
# Cluster of three broad-bellied terracotta water jars with woven grass stoppers.
# ---------------------------------------------------------------------------
def make_cok_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    rt = R["rooftile"]
    ak = R["aka"]
    br = R["brick"]
    sw = R["straw"]
    md = R["midori"]

    def draw_water_jar(cx: float, top_y: int, bot_y: int, rx: float, ramp: list[RGBA]) -> None:
        h = max(bot_y - top_y, 4)
        for y in range(top_y + 2, bot_y + 1):
            t = (y - (top_y + 2)) / max(h - 2, 1)
            # Narrow neck -> broad round belly -> tapered foot
            if t < 0.2:
                w = rx * (0.58 + t * 0.8)
            else:
                w = rx * math.sin(0.22 * math.pi + (t - 0.2) * 0.82 * math.pi)
            hw = max(2, int(round(w)))
            x0, x1 = int(round(cx - hw)), int(round(cx + hw))
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(hw, 1)
                if nx < -0.4:
                    col = ramp[4]
                elif nx < 0.08:
                    col = ramp[5]
                elif nx < 0.52:
                    col = ramp[3]
                else:
                    col = ramp[1]
                # Incised wavy water-clan band around widest belly
                if abs(t - 0.50) < 0.09 and ((x + y) % 2 == 0):
                    col = ramp[1] if nx < 0 else ramp[2]
                c.px(x, y, col)
        # Flared clay collar rim + vine neck cord + woven grass plug stopper
        nw = max(2, int(round(rx * 0.56)))
        icx = int(round(cx))
        c.hline(icx - nw, icx + nw, top_y + 2, ramp[5])
        c.hline(icx - nw, icx + nw, top_y + 3, md[3])  # vine tie cord
        # Woven grass tuft stopper sticking out top
        c.rect(icx - nw + 1, top_y, icx + nw - 1, top_y + 1, sw[4])
        c.px(icx - 1, top_y - 1, sw[5])
        c.px(icx + 1, top_y - 1, md[5])

    # Jar 1: Tall broad-bellied terracotta jar at back-left
    draw_water_jar(11.0, 5, 25, 6.2, rt)
    # Jar 2: Medium warm-ochre jar at back-right
    draw_water_jar(21.5, 8, 26, 5.4, ak)
    # Jar 3: Plump reddish-clay front jar overlapping between them
    draw_water_jar(15.5, 12, 28, 5.5, br)

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(5, 27, 29, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-cok-log (2x2 = 32x32, Class B)
# Thick scarred oak stump with a bound stone axe embedded beside split kindling.
# ---------------------------------------------------------------------------
def make_cok_log() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    fw = R["floorwood"]
    ak = R["aka"]

    # Broad scarred oak chopping stump (cx=14.0, y=12..27)
    c.poly([(5, 27), (8, 14), (21, 14), (24, 27), (19, 28), (10, 28)], wd[1])
    c.rect(8, 14, 21, 26, wd[2])
    for vx, col in ((9, wd[4]), (11, cd[3]), (13, wd[1]), (15, wd[3]), (18, wd[1]), (20, dw[2])):
        c.vline(vx, 15, 26, col)
    # 3/4 Cut wood top plane (cx=14.5, cy=13.5) with concentric rings & deep axe scars
    c.ellipse(14.5, 13.5, 6.8, 3.2, cd[4])
    c.ellipse(14.5, 13.5, 4.8, 2.2, cd[5])
    c.ellipse(14.5, 13.5, 2.2, 1.0, cd[6])
    c.line(10, 13, 13, 14, wd[2])

    # Bound polished granite stone axe embedded sharply into stump top!
    # Stone axe blade wedged into wood at (x=13..17, y=9..13)
    c.poly([(13, 13), (14, 9), (18, 9), (17, 13)], st[3])
    c.vline(14, 9, 12, st[5])
    # Wooden haft rising diagonally up-right (x=15,y=10 -> x=25,y=3)
    c.thick_line(15, 10, 25, 3, 1, fw[3])
    c.line(15, 9, 25, 2, fw[5])
    # Rawhide cross-lashing binding stone head to haft
    c.rect(15, 8, 18, 11, ak[4])
    c.px(16, 9, ak[6])

    # Pile of freshly split cedar kindling logs leaning at front-right & left base
    for y_off, x0, x1 in ((24, 19, 28), (26, 20, 29), (22, 20, 27)):
        c.hline(x0, x1, y_off, cd[5])
        c.hline(x0, x1, y_off + 1, wd[3])
        c.px(x0, y_off, cd[6])  # bright split wood end
    # Single split wedge lying at front-left
    c.line(4, 26, 9, 28, cd[5])
    c.line(4, 27, 9, 28, wd[3])

    c.outline_silhouette(dw[0], 2, 1, 30, 29)
    c.shadow_under(4, 29, 29, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-cok-ash (2x2 = 32x32, Class B)
# Low shell-midden pile of grey ash, charred twigs, and bleached clam shells.
# ---------------------------------------------------------------------------
def make_cok_ash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cn = R["concrete"]
    pv = R["pavement"]
    kr = R["kuro"]
    cr = R["cream"]
    cw = R["coolwhite"]

    # Low layered mound of cold grey hearth ash (x=3..28, y=12..27)
    c.ellipse(15.5, 22.0, 12.2, 5.8, pv[1])
    c.ellipse(15.5, 20.8, 11.0, 5.2, pv[2])
    c.ellipse(15.0, 18.8, 8.8, 4.6, cn[3])
    c.ellipse(14.5, 16.8, 6.2, 3.6, cn[4])
    c.ellipse(14.0, 15.2, 3.8, 2.2, cn[5])

    # Soft mottled ash clumps (2-3px clustered strokes, zero 1px hash pepper)
    for ax, ay, col in ((9, 20, cn[4]), (18, 19, pv[3]), (21, 22, cn[3]), (12, 23, pv[3]), (15, 15, cn[6])):
        c.hline(ax, ax + 2, ay, col)

    # Charred blackened firewood twig stubs poking out of the ash pile
    c.line(8, 19, 5, 16, kr[1])
    c.px(5, 16, kr[0])
    c.line(19, 17, 23, 14, kr[1])
    c.line(19, 18, 23, 15, kr[0])
    c.line(13, 24, 10, 26, kr[0])

    # Bleached white & pearlescent roasted clam / river-mussel shells across midden slope
    shells = [
        (11, 18, cr[6], cr[4]),
        (16, 17, cw[5], cw[3]),
        (14, 21, cr[6], cr[3]),
        (19, 21, cw[5], cw[2]),
        (23, 23, cr[5], cr[3]),
        (8, 23, cw[4], cw[2]),
        (17, 24, cr[6], cr[4]),
    ]
    for sx, sy, c_hi, c_lo in shells:
        # Fan-shaped bivalve shell (3x2 px crisp silhouette)
        c.hline(sx, sx + 2, sy, c_hi)
        c.hline(sx, sx + 2, sy + 1, c_lo)
        c.px(sx + 1, sy - 1, c_hi)

    c.outline_silhouette(pv[0], 2, 11, 29, 28)
    c.shadow_under(5, 27, 28, 29, dw[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-cok-pit", 3, 3, "Class B", make_cok_pit),
    ("ph-w01-cok-smk", 3, 3, "Class A", make_cok_smk),
    ("ph-w01-cok-pot", 2, 2, "Class B", make_cok_pot),
    ("ph-w01-cok-trn", 2, 2, "Class B", make_cok_trn),
    ("ph-w01-cok-dry", 3, 2, "Class B", make_cok_dry),
    ("ph-w01-cok-cel", 3, 2, "Class B", make_cok_cel),
    ("ph-w01-cok-grn", 2, 2, "Class B", make_cok_grn),
    ("ph-w01-cok-jar", 2, 2, "Class B", make_cok_jar),
    ("ph-w01-cok-log", 2, 2, "Class B", make_cok_log),
    ("ph-w01-cok-ash", 2, 2, "Class B", make_cok_ash),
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
    cell_w, cell_h = 320, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 24, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Prehistoric Tribal Village - Batch ph01_b03 Hearths, Smoking, Stone Pots & Food Drying (4x QA | prehistoric.json)",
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
        stage_zone_h = 260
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

    verify_against_catalog("ph01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
