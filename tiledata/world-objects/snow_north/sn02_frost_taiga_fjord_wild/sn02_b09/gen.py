#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b09.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b09
Title: 눈 덮인 통나무 다리·산길 돌탑·눈사태 잔해·바위 쉼터 (10)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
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

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if self.buf[y, x, 3] == 0:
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


def draw_snow_pillow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    wh = R["white"]
    cw = R["coolwhite"]
    c.ellipse(cx, cy + 0.8, rx, ry, cw[3])
    c.ellipse(cx, cy, rx, ry * 0.88, wh[5])
    c.ellipse(cx - rx * 0.2, cy - ry * 0.2, rx * 0.65, ry * 0.6, wh[6])


# ---------------------------------------------------------------------------
# 1. sn-w02-trl-brg (5x2 = 80x32, Class B)
# Rustic lashed-spruce footbridge dusted with snow and flanked by rope handrails.
# ---------------------------------------------------------------------------
def make_trl_brg() -> Canvas:
    c = Canvas(5, 2)  # 80x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["stone"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Stone chasm-bank abutment sills at left (x=3..11) and right (x=68..76)
    for sx0 in (3, 68):
        c.chamfer_rect(sx0, 10, sx0 + 8, 27, 2, st[2])
        c.chamfer_rect(sx0 + 1, 10, sx0 + 7, 19, 1, st[4])
        c.hline(sx0 + 1, sx0 + 7, 20, st[1])

    # Back handrail posts (y=3..11) & taut back rope handrail
    back_posts = (9, 29, 50, 70)
    for bx in back_posts:
        c.rect(bx, 3, bx + 2, 11, dw[3])
        c.vline(bx, 3, 11, wd[4])
    for i in range(len(back_posts) - 1):
        xa, xb = back_posts[i] + 2, back_posts[i + 1]
        for x in range(xa, xb):
            t = (x - xa) / max(1, xb - xa - 1)
            ry = 5 + int(1.6 * math.sin(math.pi * t))
            c.px(x, ry, sw[3])

    # Longitudinal under-bridge spruce carrier stringer logs (x=6..73, y=20..25)
    for x in range(6, 74):
        arch = int(1.8 * math.sin(math.pi * (x - 6) / 67.0))
        sy = 22 - arch
        c.px(x, sy, fw[4])
        c.px(x, sy + 1, wd[3])
        c.px(x, sy + 2, dw[2])

    # Walkable 3/4 transverse round-spruce log deck (x=8..71, y=9..21, 12px deep deck!)
    for idx, lx in enumerate(range(8, 70, 4)):
        norm = (lx - 38.0) / 31.0
        arch = int(1.8 * (1.0 - norm * norm))
        y0, y1 = 10 - arch, 21 - arch
        body = cd[4] if idx % 2 == 0 else fw[3]
        hi = cd[5] if idx % 2 == 0 else fw[4]
        c.rect(lx, y0, lx + 2, y1, body)
        c.vline(lx, y0, y1, hi)
        c.vline(lx + 2, y0, y1, wd[2])
        if lx + 3 <= 71:
            c.vline(lx + 3, y0 + 1, y1, dw[1])
        # Round log end-grain circles visible along front edge (y1..y1+2)
        c.rect(lx, y1, lx + 2, y1 + 1, yl[3])
        c.px(lx + 1, y1, ch[5])
        # Hemp lashing knots binding deck logs to front & back stringers
        if idx % 2 == 0:
            c.hline(lx, lx + 2, y0 + 1, yl[4])
            c.hline(lx, lx + 2, y1 - 1, sw[5])

    # Snow drifts dusted along far & near deck margins
    draw_snow_pillow(c, 19, 9.5, 6.0, 1.7)
    draw_snow_pillow(c, 57, 9.5, 6.5, 1.7)
    c.hline(34, 44, 19, cw[4])
    c.hline(36, 42, 18, wh[5])

    # Front handrail posts (y=10..26) & sagging braided hemp guide rope
    front_posts = (7, 27, 52, 72)
    for fx in front_posts:
        c.rect(fx, 10, fx + 2, 26, wd[3])
        c.vline(fx, 10, 26, cd[5])
        c.vline(fx + 2, 10, 26, dw[2])
        # Hemp rope wrap around post head
        c.hline(fx, fx + 2, 13, yl[4])
        draw_snow_pillow(c, fx + 1.0, 9.5, 2.0, 1.2)
    for i in range(len(front_posts) - 1):
        xa, xb = front_posts[i] + 2, front_posts[i + 1]
        for x in range(xa, xb):
            t = (x - xa) / max(1, xb - xa - 1)
            ry = 13 + int(2.2 * math.sin(math.pi * t))
            c.px(x, ry, sw[5])
            c.px(x, ry + 1, ch[4])

    c.outline_silhouette(dw[0], 1, 1, 78, 29)
    c.shadow_ellipse(8, 28, 6.0, 1.5, ik[0])
    c.shadow_ellipse(71, 28, 6.0, 1.5, ik[0])

    # Sparkling icicles beneath carrier log AFTER outline
    for ix, ilen in ((22, 3), (39, 4), (58, 3)):
        c.vline(ix, 23, 23 + ilen, gl[5])
        c.px(ix, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w02-trl-shl (3x3 = 48x48, Class A)
# Sturdy snow-covered stone-and-log mountain wind shelter with tiny fire ring.
# ---------------------------------------------------------------------------
def make_trl_shl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["stone"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Cleared packed-stone & snow courtyard floor in front of lean-to (x=7..40, y=31..43)
    c.ellipse(24.0, 37.5, 17.5, 5.8, st[2])
    c.ellipse(24.0, 37.0, 15.0, 4.6, st[3])

    # Shelter interior back wall & shadowed recess (x=9..38, y=17..35)
    c.rect(9, 17, 38, 35, dw[1])
    # Horizontal notched log courses on interior back wall
    for ly in (20, 23, 26):
        c.hline(10, 37, ly, dw[3])
    # Interior split-log sitting bench along back wall (x=13..35, y=28..33)
    c.rect(13, 28, 35, 30, fw[4])
    c.hline(13, 35, 28, cd[5])
    c.rect(14, 31, 34, 33, dw[2])
    # Stacked dry firewood logs tucked in left shelter corner (x=10..15, y=30..35)
    for fx, fy in ((11, 33), (13, 33), (12, 31)):
        c.rect(fx, fy, fx + 1, fy + 1, yl[4])

    # Flanking dry-stone & notched-log windbreak side walls (left x=5..10, right x=37..42, y=16..37)
    for wx0, is_left in ((5, True), (37, False)):
        # Lower granite masonry half-wall (y=26..37)
        c.rect(wx0, 26, wx0 + 5, 37, st[3] if is_left else st[2])
        c.vline(wx0, 26, 37, st[4] if is_left else st[3])
        c.hline(wx0, wx0 + 5, 30, st[1])
        c.hline(wx0, wx0 + 5, 34, st[1])
        # Upper round-log crib courses & projecting log ends (y=16..26)
        c.rect(wx0, 16, wx0 + 5, 25, wd[3] if is_left else wd[2])
        for cy_log in (18, 21, 24):
            c.rect(wx0 + 1, cy_log, wx0 + 3, cy_log + 1, yl[3] if is_left else fw[4])
            c.px(wx0 + 2, cy_log, ch_col := R["cha"][5])

    # Heavy front roof eave beam (x=4..43, y=16..18)
    c.rect(4, 16, 43, 18, wd[3])
    c.hline(4, 43, 16, fw[4])
    c.hline(4, 43, 18, dw[1])

    # Class A 12px deep 3/4 snow-blanketed lean-to roof slope (x=4..43, y=5..16)
    c.poly([(8, 5), (39, 5), (43, 14), (43, 16), (4, 16), (4, 14)], cw[3])
    c.poly([(9, 5), (38, 5), (42, 13), (42, 15), (5, 15), (5, 13)], wh[5])
    draw_snow_pillow(c, 21.0, 9.5, 13.5, 3.8)
    draw_snow_pillow(c, 33.5, 10.5, 7.5, 3.0)

    # Stone campfire ring in front of shelter opening (cx=24, cy=38)
    c.ellipse(24.0, 38.5, 6.2, 3.2, st[1])
    for ang_deg in range(0, 360, 45):
        ang = math.radians(ang_deg)
        rx_s = int(round(24.0 + 5.2 * math.cos(ang)))
        ry_s = int(round(38.5 + 2.4 * math.sin(ang)))
        c.rect(rx_s - 1, ry_s - 1, rx_s + 1, ry_s, st[4] if ry_s < 39 else st[3])
    # Warm firelight wash on courtyard stones
    c.ellipse(24.0, 38.2, 3.8, 1.8, ak[4])
    # Crossed char sticks inside ring
    c.line(21, 39, 27, 37, dw[2])
    c.line(21, 37, 27, 39, dw[2])

    # Snow cushions flanking shelter base
    draw_snow_pillow(c, 9.0, 38.5, 4.5, 1.8)
    draw_snow_pillow(c, 39.0, 38.5, 4.5, 1.8)

    c.outline_silhouette(dw[0], 2, 3, 45, 45)
    c.shadow_ellipse(24, 44, 19.5, 2.2, ik[0])

    # Cozy flickering campfire flames & eave icicles AFTER outline
    c.poly([(22, 38), (23, 34), (24, 32), (26, 35), (26, 38)], rd[3])
    c.poly([(23, 38), (24, 33), (25, 35), (25, 38)], og[4])
    c.vline(24, 35, 38, yl[5])
    c.px(24, 37, wh[6])

    for ix, ilen in ((11, 3), (19, 4), (29, 3), (36, 4)):
        c.vline(ix, 18, 18 + ilen, gl[5])
        c.px(ix, 18, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w02-trl-sgn (2x3 = 32x48, Class A)
# Frost-crusted timber trail signpost with two snow-capped arrow boards and lantern hook.
# ---------------------------------------------------------------------------
def make_trl_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["stone"]
    mt = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Piled stone & snowdrift cairn bracing post base (x=6..25, y=35..44)
    c.ellipse(16.0, 41.0, 9.8, 3.4, cw[4])
    c.ellipse(15.5, 40.5, 8.5, 2.6, wh[5])
    for sx, sy, sr in ((11, 39, 2.5), (19, 39, 2.6), (15, 41, 2.4)):
        c.ellipse(sx, sy, sr, 1.8, st[3])
        c.px(sx - 1, sy - 1, st[5])

    # Stout square-hewn oak signpost shaft (x=14..17, y=6..40)
    c.rect(14, 6, 17, 40, wd[3])
    c.vline(14, 6, 40, cd[5])
    c.vline(15, 6, 40, fw[4])
    c.vline(17, 6, 40, dw[2])
    draw_snow_pillow(c, 15.5, 5.5, 3.0, 1.6)

    # Upper directional arrow board pointing LEFT (x=4..19, y=10..15)
    c.poly([(4, 13), (7, 10), (19, 10), (19, 15), (7, 15)], fw[4])
    c.hline(7, 19, 10, cd[6])
    c.hline(7, 19, 15, wd[2])
    # Carved Norse runes on upper board
    for rx in (9, 12, 15):
        c.vline(rx, 12, 14, dw[1])
        c.px(rx + 1, 12, dw[2])
    # Snow crust along upper board top
    c.hline(7, 18, 9, wh[5])
    c.hline(8, 14, 8, wh[6])

    # Lower directional arrow board pointing RIGHT (x=13..28, y=17..22)
    c.poly([(13, 17), (25, 17), (28, 19.5), (25, 22), (13, 22)], cd[4])
    c.hline(13, 25, 17, cd[6])
    c.hline(13, 25, 22, wd[2])
    for rx in (16, 19, 22):
        c.vline(rx, 19, 21, dw[1])
        c.px(rx + 1, 20, dw[2])
    c.hline(18, 25, 16, wh[5])
    c.hline(19, 23, 15, wh[6])

    # Forged iron scroll bracket arm on left (x=8..13, y=24..27) + hanging storm lantern
    c.hline(8, 13, 24, mt[4])
    c.line(9, 24, 13, 28, mt[2])
    c.px(8, 25, mt[5])
    # Iron lantern cap & cage body (x=6..10, y=26..33)
    c.poly([(6, 28), (8, 26), (10, 28)], mt[3])
    c.rect(7, 28, 9, 32, og[3])
    c.rect(6, 32, 10, 33, mt[2])

    c.outline_silhouette(dw[0], 2, 3, 30, 45)
    c.shadow_ellipse(16, 44, 10.5, 2.0, ik[0])

    # Warm glowing lantern core & icicle drip AFTER outline
    c.vline(8, 29, 31, yl[5])
    c.px(8, 30, wh[6])
    c.px(7, 30, og[5])
    c.vline(24, 23, 25, gl[5])
    c.px(24, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w02-trl-av1 (4x3 = 64x48, Class B)
# Chaotic mound of snapped spruce trunks, boulders, and tumbled packed snow blocks.
# ---------------------------------------------------------------------------
def make_trl_av1() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["stone"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Broad tumbled avalanche snowfield mound base (x=4..59, y=18..43)
    c.ellipse(31.5, 33.0, 27.0, 9.8, cw[3])
    c.ellipse(31.0, 31.0, 25.5, 9.2, cw[4])
    c.ellipse(29.5, 29.0, 22.5, 8.2, wh[5])

    # Crushed dark-green spruce bough tufts half-buried in debris
    for fx, fy in ((13, 26), (48, 28), (35, 18)):
        c.ellipse(fx, fy, 5.2, 3.0, fo[1])
        c.ellipse(fx - 1, fy - 0.6, 3.6, 2.0, fo[3])

    # Jagged tumbled fjord granite boulders embedded in slide (left-center & right)
    c.poly([(16, 22), (26, 19), (29, 28), (24, 33), (15, 30)], st[2])
    c.poly([(17, 22), (24, 20), (23, 28), (16, 28)], st[4])
    c.poly([(39, 25), (49, 23), (52, 33), (44, 36), (38, 32)], st[2])
    c.poly([(40, 25), (47, 24), (45, 31), (39, 30)], st[3])

    # Three snapped spruce trunks jutting at chaotic avalanche angles with splintered yellow heartwood!
    # Trunk 1: sweeping up-left from center (base (26,28) -> splintered break (10,10))
    c.thick_line(26, 28, 11, 11, 2.2, dw[3])
    c.thick_line(25, 27, 11, 10, 1.3, wd[3])
    # Jagged pale wood splinters at snapped tip
    c.poly([(9, 8), (13, 10), (11, 13), (8, 11)], yl[4])
    c.line(8, 7, 11, 11, yl[5])
    c.line(11, 7, 12, 10, ch[6])

    # Trunk 2: angled up-right across upper crest (base (27,25) -> snapped break (48,11))
    c.thick_line(27, 25, 47, 12, 2.2, dw[2])
    c.line(27, 23, 46, 10, wd[4])
    c.poly([(46, 10), (51, 9), (49, 14), (46, 13)], yl[4])
    c.line(48, 11, 52, 10, yl[5])

    # Trunk 3: broken short log protruding front-center (x=26..38, y=31..39)
    c.thick_line(27, 32, 36, 37, 2.1, dw[3])
    c.ellipse(36.5, 37.2, 2.2, 2.0, yl[4])
    c.px(36, 37, ch[5])

    # Tumbled angular 3/4 packed slab-snow blocks (faceted white top + coolwhite front faces!)
    snow_blocks = [
        (11, 29, 20, 38),
        (23, 21, 34, 30),
        (33, 28, 43, 36),
        (45, 30, 55, 39),
        (19, 33, 28, 40),
    ]
    for x0, y0, x1, y1 in snow_blocks:
        mid_y = (y0 + y1) // 2
        c.chamfer_rect(x0, y0, x1, y1, 1, cw[3])
        c.chamfer_rect(x0, y0, x1, mid_y + 1, 1, wh[5])
        c.hline(x0 + 1, x1 - 2, y0 + 1, wh[6])
        c.vline(x1, mid_y, y1 - 1, cw[2])

    c.outline_silhouette(dw[0], 2, 5, 61, 45)
    c.shadow_ellipse(32, 43, 27.5, 2.6, ik[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w02-trl-rop (3x2 = 48x32, Class B)
# Pair of red-flagged ice trail stakes linked by a taut frozen hemp guide rope.
# ---------------------------------------------------------------------------
def make_trl_rop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mt = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Ground snow mounds anchoring left & right trail stakes
    for sx in (8.0, 39.0):
        c.ellipse(sx, 25.5, 6.0, 2.6, cw[4])
        c.ellipse(sx - 0.5, 25.0, 4.8, 1.9, wh[5])

    # Subtle rope shadow trace across snow patches between stakes
    c.ellipse(23.5, 25.5, 8.5, 1.8, cw[4])
    c.hline(17, 30, 25, cw[2])

    # Pair of iron-shod timber ice-trail stakes (left x=7..9, right x=38..40, y=5..25)
    for px0 in (7, 38):
        c.rect(px0, 5, px0 + 2, 25, wd[3])
        c.vline(px0, 5, 25, cd[5])
        c.vline(px0 + 2, 5, 25, dw[2])
        # Iron ferrule collar near base & rope eye ring
        c.rect(px0, 22, px0 + 2, 24, mt[2])
        c.px(px0, 22, mt[4])
        c.rect(px0, 12, px0 + 2, 13, mt[3])
        draw_snow_pillow(c, px0 + 1.0, 4.8, 2.2, 1.2)

        # Fluttering crimson trail marker pennant streaming right (y=6..10)
        c.poly([(px0 + 3, 6), (px0 + 9, 8), (px0 + 3, 10)], rd[3])
        c.line(px0 + 3, 6, px0 + 8, 8, rd[4])
        c.px(px0 + 4, 7, rd[5])

    # Catenary frozen hemp guide rope linking stakes from (10,12) to (37,12)
    for x in range(10, 38):
        t = (x - 10) / 27.0
        ry = 12 + int(3.4 * math.sin(math.pi * t))
        c.px(x, ry, sw[5] if x % 2 == 0 else wh[5])
        c.px(x, ry + 1, ch[4])

    c.outline_silhouette(dw[0], 1, 2, 47, 29)
    c.shadow_ellipse(8, 28, 6.0, 1.5, ik[0])
    c.shadow_ellipse(39, 28, 6.0, 1.5, ik[0])

    # Sparkling rime icicles hanging off frozen rope AFTER outline
    for ix, ilen in ((17, 2), (24, 3), (31, 2)):
        t = (ix - 10) / 27.0
        ry = 14 + int(3.4 * math.sin(math.pi * t))
        c.vline(ix, ry, ry + ilen, gl[5])
        c.px(ix, ry, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w02-trl-stp (3x2 = 48x32, Class B, decal=True)
# Three frost-dusted granite mountain steps leading upward through snow.
# ---------------------------------------------------------------------------
def make_trl_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    st = R["stone"]
    pv = R["pavement"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Flanking soft snowbank curb cushions framing the cut steps (blends directly onto snow ground!)
    for sy_c, rx_c in ((9, 5.5), (16, 6.0), (23, 6.5)):
        c.ellipse(8.5, sy_c, rx_c, 4.5, cw[4])
        c.ellipse(8.0, sy_c - 0.5, rx_c * 0.8, 3.5, wh[5])
        c.ellipse(39.5, sy_c, rx_c, 4.5, cw[4])
        c.ellipse(39.0, sy_c - 0.5, rx_c * 0.8, 3.5, wh[5])

    # Three ascending 3/4 dressed granite steps (top step 3 -> middle step 2 -> bottom step 1)
    steps_spec = [
        (12, 35, 5, 9, 12),   # Step 3 (upper): tread y=5..9, riser y=10..12
        (11, 36, 12, 16, 19), # Step 2 (mid):   tread y=12..16, riser y=17..19
        (10, 37, 19, 23, 26), # Step 1 (lower): tread y=19..23, riser y=24..26
    ]
    for idx, (x0, x1, yt0, yt1, yr1) in enumerate(steps_spec):
        # 3/4 horizontal granite tread top plane (5px deep!)
        c.rect(x0, yt0, x1, yt1, st[4])
        c.hline(x0, x1, yt0, pv[2] if idx > 0 else cw[4])  # riser-foot crease shadow
        c.hline(x0 + 1, x1 - 1, yt0 + 1, st[5])
        c.hline(x0, x1, yt1, st[6])  # crisp sunlit front step nosing!
        # Vertical 3px granite riser front elevation
        c.rect(x0, yt1 + 1, x1, yr1, st[2])
        c.hline(x0, x1, yr1, st[1])
        # Ashlar stone block joints across tread & riser
        for jx in ((x0 + 8, x0 + 18) if idx % 2 == 0 else (x0 + 12, x0 + 21)):
            c.vline(jx, yt0 + 1, yt1, st[3])
            c.vline(jx, yt1 + 1, yr1, st[1])

        # Windblown frost & snow pockets tucked into step corners
        c.rect(x0, yt0 + 1, x0 + 3, yt1 - 1, cw[4])
        c.hline(x0, x0 + 2, yt0 + 1, wh[6])
        c.rect(x1 - 3, yt0 + 1, x1, yt1 - 1, cw[4])
        c.hline(x1 - 2, x1, yt0 + 1, wh[5])

    return c


# ---------------------------------------------------------------------------
# 7. sn-w02-trl-crn (2x3 = 32x48, Class A)
# Weathered alpine stone summit cairn topped with fluttering red and blue marker flags.
# ---------------------------------------------------------------------------
def make_trl_crn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    pv = R["pavement"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow apron around summit cairn base (x=5..26, y=39..44)
    c.ellipse(15.5, 41.8, 10.8, 3.0, cw[4])
    c.ellipse(15.0, 41.2, 9.5, 2.2, wh[5])

    # Tapered 6-tier stacked Nordic summit stone cairn (y=18..42)
    tiers = [
        (15.5, 39.5, 9.5, 3.2),
        (15.5, 35.5, 8.2, 2.9),
        (15.5, 31.5, 7.0, 2.6),
        (15.5, 27.8, 5.8, 2.4),
        (15.5, 24.2, 4.6, 2.1),
        (15.5, 21.0, 3.5, 1.8),
    ]
    for idx, (cx, cy, rx, ry) in enumerate(tiers):
        # Lower shadow underside of stone tier
        c.ellipse(cx, cy + 0.8, rx, ry, st[1])
        # Mid granite slab body (individual multi-stone joints on wider lower tiers)
        c.ellipse(cx, cy, rx, ry * 0.9, st[3] if idx % 2 == 0 else pv[3])
        # 3/4 lit top stone plane on top-left
        c.ellipse(cx - rx * 0.18, cy - 0.5, rx * 0.72, ry * 0.62, st[4])
        if rx >= 6.0:
            c.vline(int(cx - 2 + (idx % 2) * 3), int(cy - 1), int(cy + 2), st[1])
        # Snow pocket resting on left shoulder of tier
        c.hline(int(cx - rx * 0.75), int(cx - rx * 0.15), int(cy - ry * 0.55), wh[5])
        c.px(int(cx - rx * 0.55), int(cy - ry * 0.55) - 1, wh[6])

    # Weathered timber summit flag pole wedged into cairn crown (x=14..15, y=4..20)
    c.rect(14, 4, 15, 20, wd[3])
    c.vline(14, 4, 20, cd[5])
    c.px(14, 4, wh[6])

    # Upper fluttering crimson pennant flag (x=16..26, y=5..10)
    c.poly([(16, 5), (26, 7), (22, 8), (25, 10), (16, 10)], rd[3])
    c.line(16, 5, 25, 7, rd[4])
    c.hline(17, 21, 6, rd[5])

    # Lower fluttering cobalt-blue pennant flag (x=16..25, y=11..15)
    c.poly([(16, 11), (25, 13), (16, 15)], bl[3])
    c.line(16, 11, 24, 13, bl[4])
    c.hline(17, 20, 12, bl[5])

    c.outline_silhouette(st[0], 3, 2, 29, 46)
    c.shadow_ellipse(16, 44, 11.0, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w02-trl-bnc (3x2 = 48x32, Class B)
# Split-log trailside bench with snow drift tucked beneath the seat.
# ---------------------------------------------------------------------------
def make_trl_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Soft windblown snowdrift tucked beneath the bench seat (x=7..40, y=18..27)
    c.ellipse(24.0, 23.5, 16.5, 4.2, cw[3])
    c.ellipse(24.0, 23.0, 15.0, 3.4, cw[4])
    # Deep cool cast shadow directly under seat overhang (y=19..22)
    c.ellipse(24.0, 21.2, 13.5, 2.2, cw[2])
    # Sunlit front edge of tucked snowdrift peeking out
    c.hline(14, 33, 25, wh[5])
    c.hline(17, 29, 26, wh[6])

    # Two stout notched half-log support legs (left x=9..14, right x=33..38, y=16..26)
    for lx0 in (9, 33):
        c.rect(lx0, 16, lx0 + 5, 26, wd[2])
        c.vline(lx0, 16, 26, wd[4])
        c.vline(lx0 + 1, 16, 26, fw[3])
        c.vline(lx0 + 5, 16, 26, dw[1])
        # Cut log end-grain half-circle on front of leg block
        c.ellipse(lx0 + 2.5, 24.5, 2.2, 1.4, yl[3])
        c.px(lx0 + 2, 24, fw[4])

    # Thick split-spruce half-log bench seat (x=5..42, y=10..18)
    # 6px deep 3/4 planed pale heartwood seat top plane (y=10..15)
    c.chamfer_rect(5, 10, 42, 18, 1, wd[3])
    c.chamfer_rect(6, 10, 41, 15, 1, cd[5])
    c.hline(7, 40, 10, cd[6])
    # Subtle wood grain streaks along planed seat top
    c.hline(12, 26, 12, fw[4])
    c.hline(22, 37, 14, fw[4])
    c.hline(8, 39, 15, yl[4])
    # Rounded dark-bark front apron of split log (y=16..18)
    c.hline(5, 42, 16, wd[3])
    c.hline(5, 42, 17, dw[3])
    c.hline(6, 41, 18, dw[2])

    # Fresh snow pillow resting on left end of bench seat
    draw_snow_pillow(c, 11.5, 11.5, 5.2, 2.2)

    c.outline_silhouette(dw[0], 3, 7, 44, 29)
    c.shadow_ellipse(24, 28, 18.5, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w02-trl-mil (2x2 = 32x32, Class B)
# Rounded frost-rimmed granite milestone engraved with crisp Norse runes.
# ---------------------------------------------------------------------------
def make_trl_mil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    pv = R["pavement"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow-drifted granite plinth base (x=5..26, y=22..28)
    c.ellipse(16.0, 25.5, 10.5, 3.0, cw[4])
    c.chamfer_rect(7, 22, 24, 26, 1, st[2])
    c.hline(8, 23, 22, st[4])

    # Domical-topped Nordic granite milestone stele (x=9..22, y=5..24)
    c.ellipse(15.5, 9.5, 6.5, 4.2, st[4])
    c.rect(9, 10, 22, 24, st[3])
    # Left lit bevel & right shadow bevel for thick 3/4 stone depth
    c.vline(9, 10, 24, st[5])
    c.vline(10, 9, 24, st[4])
    c.vline(21, 10, 24, st[2])
    c.vline(22, 10, 24, pv[1])

    # Recessed arched runic panel on front face (x=11..20, y=10..23)
    c.ellipse(15.5, 11.5, 4.2, 2.4, pv[2])
    c.rect(11, 12, 20, 22, pv[2])
    # Crisp red-ochre & frost-rimmed Norse runes + distance notches inside panel!
    # Rune 1 ( Othala / diamond crown at top: y=10..13 )
    c.px(15, 10, rd[4])
    c.px(14, 11, rd[4])
    c.px(16, 11, rd[4])
    c.px(15, 12, rd[3])
    # Rune row ( Algiz + Raido + distance IIII: y=14..20 )
    c.vline(13, 14, 19, rd[4])
    c.px(12, 15, rd[5])
    c.px(14, 15, rd[4])
    c.vline(17, 14, 19, rd[4])
    c.px(18, 15, rd[4])
    c.px(18, 17, rd[3])
    # Frost highlight along incised rune edges
    c.px(13, 20, gl[6])
    c.px(17, 20, gl[6])

    # Puffy snow cap crowning the rounded stone top + snow drifts at plinth corners
    draw_snow_pillow(c, 15.0, 6.2, 5.8, 2.2)
    draw_snow_pillow(c, 9.0, 25.5, 3.8, 1.5)
    draw_snow_pillow(c, 22.5, 25.8, 3.4, 1.4)

    c.outline_silhouette(st[0], 3, 2, 28, 29)
    c.shadow_ellipse(16, 28, 11.0, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w02-trl-brz (2x2 = 32x32, Class B)
# Sheltered stone trailside warming stove venting glowing wood embers.
# ---------------------------------------------------------------------------
def make_trl_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    st = R["stone"]
    mt = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Stone hearth apron slab at base (x=5..26, y=22..28)
    c.chamfer_rect(5, 22, 26, 27, 2, st[2])
    c.hline(7, 24, 22, st[4])

    # Sheltered dry-stone trail stove body (x=6..25, y=8..25)
    c.chamfer_rect(6, 8, 25, 25, 2, st[3])
    # 6px deep 3/4 stone slab roof top plane (y=7..12)
    c.chamfer_rect(6, 7, 25, 12, 2, st[4])
    c.hline(8, 23, 7, st[5])
    c.hline(6, 25, 13, st[1])
    # Masonry block joints on side cheeks
    for my in (16, 20):
        c.hline(6, 10, my, st[1])
        c.hline(21, 25, my, st[1])

    # Short iron stovepipe chimney flue on upper-right roof (x=19..22, y=3..9)
    c.rect(19, 4, 22, 9, kr[2])
    c.vline(19, 4, 9, mt[4])
    c.hline(18, 23, 4, mt[3])

    # Snow cushion covering left two-thirds of stone roof (melted back around hot flue!)
    draw_snow_pillow(c, 12.0, 8.8, 5.8, 2.4)

    # Recessed arched firebox chamber on front elevation (x=10..21, y=14..24)
    c.poly([(10, 24), (10, 17), (13, 14), (18, 14), (21, 17), (21, 24)], ik[0])
    # Warm firelight glow on stone hearth lip below firebox
    c.hline(10, 21, 25, ak[5])
    c.hline(12, 19, 26, ak[4])
    # Bed of dark charwood & glowing red coals inside firebox
    c.rect(11, 21, 20, 24, rd[2])
    c.line(11, 23, 19, 20, dw[2])
    c.line(12, 20, 20, 23, dw[2])
    # Low iron grate bars across front of firebox (y=21..24)
    for gx in (12, 15, 19):
        c.vline(gx, 20, 24, kr[1])
    c.hline(10, 21, 21, mt[2])

    c.outline_silhouette(st[0], 3, 2, 28, 29)
    c.shadow_ellipse(16, 28, 11.5, 2.0, ik[0])

    # Bright glowing wood embers, little flame tongue & warm flue wisp AFTER outline
    c.rect(13, 22, 18, 23, rd[4])
    c.hline(14, 17, 22, og[4])
    c.poly([(14, 21), (15, 17), (17, 19), (17, 21)], og[4])
    c.vline(15, 18, 21, yl[5])
    c.px(15, 20, wh[6])
    c.px(18, 22, yl[5])
    # Tiny warm smoke puff above chimney
    c.px(21, 2, cw[4])
    c.px(22, 1, cw[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-trl-brg", 5, 2, "Class B", make_trl_brg),
    ("sn-w02-trl-shl", 3, 3, "Class A", make_trl_shl),
    ("sn-w02-trl-sgn", 2, 3, "Class A", make_trl_sgn),
    ("sn-w02-trl-av1", 4, 3, "Class B", make_trl_av1),
    ("sn-w02-trl-rop", 3, 2, "Class B", make_trl_rop),
    ("sn-w02-trl-stp", 3, 2, "Class B (decal)", make_trl_stp),
    ("sn-w02-trl-crn", 2, 3, "Class A", make_trl_crn),
    ("sn-w02-trl-bnc", 3, 2, "Class B", make_trl_bnc),
    ("sn-w02-trl-mil", 2, 2, "Class B", make_trl_mil),
    ("sn-w02-trl-brz", 2, 2, "Class B", make_trl_brz),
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
    cell_w, cell_h = 368, 456
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b09 Log Bridge, Trail Shelter, Cairns & Avalanche (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 50, 255),
            outline=(66, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 14
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 136, 166, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(112, 142, 174, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(231, 243, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 184, 206, 255))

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

    verify_against_catalog("sn02_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
