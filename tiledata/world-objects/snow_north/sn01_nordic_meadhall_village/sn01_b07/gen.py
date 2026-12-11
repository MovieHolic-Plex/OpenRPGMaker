#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN01 batch sn01_b07.

Slug: sn01_nordic_meadhall_village / Batch: sn01_b07
Title: 북방 목공·썰매 제작·통나무 켜기·눈삽 공구 (10)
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

BATCH_NAME = "sn01_b07"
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

    def snow_pillow(self, x0: int, x1: int, y_top: int, thickness: int = 3) -> None:
        wh = R["white"]
        cw = R["coolwhite"]
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            edge = 1 if (x == x0 or x == x1) else 0
            wave = 1 if ((x * 7 + y_top * 3) % 5 == 0) else 0
            yt = y_top + edge
            yb = y_top + thickness - 1 + wave - edge
            if yb < yt:
                yb = yt
            for y in range(yt, yb + 1):
                if y == yt:
                    self.px(x, y, wh[6] if x < (x0 + x1) // 2 + 4 else wh[5])
                elif y == yb:
                    self.px(x, y, cw[3])
                else:
                    self.px(x, y, wh[5] if (x + y) % 3 != 0 else wh[4])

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
# 1. sn-w01-crp-saw (4x2 = 64x32, Class B)
# Twin X-frame sawbucks holding a thick snow-flecked spruce trunk with two-man crosscut saw.
# ---------------------------------------------------------------------------
def make_crp_saw() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, yl, st = R["cha"], R["yellow"], R["steel"]

    # Back recessed X-frame legs of twin sawbucks (for true 3/4 depth)
    for bx in (15, 47):
        c.thick_line(bx - 4, 9, bx + 4, 25, 1, wd[1])
        c.thick_line(bx + 4, 9, bx - 4, 25, 1, wd[2])
    c.hline(14, 48, 21, wd[1])  # horizontal stretcher bar

    # Golden sawdust mound & scattered wood chips under saw kerf (x=26..38, y=24..28)
    c.ellipse(32.0, 26.5, 6.0, 2.2, ch[5])
    c.ellipse(32.0, 26.0, 4.2, 1.5, ch[7])
    for sx, sy in ((27, 27), (30, 25), (34, 26), (37, 27)):
        c.px(sx, sy, yl[5])

    # Thick felled dark-bark spruce trunk spanning across sawbucks (x=5..58, y=8..18)
    for y in range(8, 19):
        rel = (y - 8) / 10.0
        col = wd[4] if rel < 0.25 else (wd[3] if rel < 0.6 else (wd[2] if rel < 0.85 else dw[2]))
        c.hline(7, 58, y, col)
    # Rough spruce bark ridges & knots
    for y in range(9, 18, 2):
        for x in range(10, 57, 5):
            c.hline(x, min(57, x + 2), y, dw[3] if y > 13 else cd[3])
    # Fresh circular golden heartwood cut-face at left end (cx=6.5, cy=13, rx=2.5, ry=5.0)
    c.ellipse(6.5, 13.0, 2.6, 5.0, ch[5])
    c.ellipse(6.5, 13.0, 1.8, 3.6, ch[7])
    c.ellipse_ring(6.5, 13.0, 1.4, 2.6, ch[4], 24)
    c.px(6, 13, ch[3])  # pith center
    # Rounded dark bark butt-end at right (cx=58, cy=13)
    c.ellipse(58.0, 13.0, 1.8, 4.8, wd[2])

    # Bright V-notch kerf cut mid-trunk (x=31..33, y=8..14)
    c.rect(31, 8, 33, 14, ch[6])
    c.vline(32, 8, 14, ch[7])

    # Front X-frame sawbuck legs overlapping the trunk front (x=13, x=45)
    for fx in (13, 45):
        c.thick_line(fx - 4, 11, fx + 4, 27, 1, wd[2])
        c.line(fx - 4, 10, fx + 4, 26, cd[4])
        c.thick_line(fx + 4, 11, fx - 4, 27, 1, wd[3])
        c.line(fx + 4, 10, fx - 4, 26, cd[5])
        c.px(fx, 18, st[5])  # iron pivot bolt

    # Snow pillows resting along top of spruce trunk
    c.snow_pillow(15, 28, 7, 2)
    c.snow_pillow(37, 53, 7, 3)

    # Diagonal gleaming steel two-man crosscut saw seated in kerf (x=27..37, y=4..24)
    c.poly([(28, 6), (30, 5), (37, 21), (34, 23)], st[4])
    c.line(29, 5, 36, 21, st[6])  # polished spine highlight
    # Serrated saw teeth along bottom edge
    for i in range(8):
        tx = 28 + i
        ty = 7 + i * 2
        c.px(tx, ty, st[5] if i % 2 == 0 else st[2])
    # Turned wooden upright handles at top-left & bottom-right of saw
    c.rect(26, 3, 28, 7, ch[5])
    c.vline(26, 3, 7, ch[7])
    c.rect(36, 19, 38, 24, ch[5])
    c.vline(36, 19, 24, ch[7])

    c.outline_silhouette(dw[0], 2, 1, 61, 29)
    c.shadow_under(6, 58, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w01-crp-sld (4x2 = 64x32, Class B)
# Carpenter workbench cradling steam-bent birch sled runners, wooden clamps, and shavings.
# ---------------------------------------------------------------------------
def make_crp_sld() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    cr, ch, yl, st, rd = R["cream"], R["cha"], R["yellow"], R["steel"], R["red"]

    # Sturdy 3/4 carpenter workbench (straight vertical legs at x=6..8 & x=53..55)
    # Lower tool shelf (x=8..53, y=23..26)
    c.rect(8, 23, 53, 26, wd[1])
    c.hline(8, 53, 23, wd[3])
    # Bench legs
    for lx in (6, 53):
        c.rect(lx, 18, lx + 2, 28, wd[2])
        c.vline(lx + 1, 18, 27, cd[4])
    # Wide 3/4 heavy plank benchtop (x=4..57, y=12..19, 8px deep!) + front apron (y=20..21)
    c.rect(4, 12, 57, 19, fw[2])
    c.rect(5, 12, 56, 18, fw[4])
    c.hline(5, 56, 12, fw[5])
    c.hline(5, 56, 15, fw[3])  # plank joint seam
    c.rect(4, 20, 57, 21, wd[2])
    c.hline(4, 57, 20, wd[1])
    # Front wooden bench vise at left (x=10..15, y=19..23)
    c.rect(10, 19, 15, 23, cd[3])
    c.hline(9, 16, 21, st[4])

    # Pair of pale steam-bent birch sled runners clamped on benchtop (x=8..58)
    # Back runner (y=11..12, curling up at right x=50..57, y=4..11)
    c.hline(9, 50, 11, cr[3])
    c.hline(9, 50, 12, cd[4])
    back_curl = [(50, 11), (53, 10), (56, 7), (56, 4), (53, 4)]
    for i in range(len(back_curl) - 1):
        c.line(back_curl[i][0], back_curl[i][1], back_curl[i + 1][0], back_curl[i + 1][1], cr[4])

    # Front birch sled runner (y=15..16, curling gracefully up-right x=51..59, y=5..16)
    c.hline(8, 51, 15, cr[6])
    c.hline(8, 51, 16, cr[4])
    front_curl = [(51, 15), (55, 14), (58, 11), (58, 7), (55, 5), (53, 6)]
    for i in range(len(front_curl) - 1):
        c.thick_line(front_curl[i][0], front_curl[i][1], front_curl[i + 1][0], front_curl[i + 1][1], 1, cr[5])
    c.px(55, 5, R["white"][6])

    # Three iron-and-wood bending clamps holding runners on bench (x=17, 31, 45)
    for cx in (17, 31, 45):
        c.rect(cx, 9, cx + 2, 17, st[2])
        c.vline(cx, 9, 17, st[4])
        c.px(cx + 1, 8, ch[6])  # screw T-handle
        c.hline(cx - 1, cx + 3, 8, ch[5])

    # Wooden hand plane (x=22..27, y=13..15) & chisel with red handle (x=37..41)
    c.rect(22, 13, 26, 15, ch[5])
    c.px(24, 12, st[5])
    c.hline(37, 39, 13, rd[3])
    c.hline(40, 42, 13, st[5])

    # Curly golden wood shavings on bench & floor below
    for sx, sy in ((13, 17), (27, 17), (35, 17), (20, 27), (28, 27), (38, 26), (43, 27)):
        c.px(sx, sy, ch[7])
        c.px(sx + 1, sy, yl[5])

    # Touch of snow on left corner of outdoor bench
    c.snow_pillow(4, 10, 11, 2)

    c.outline_silhouette(dw[0], 2, 2, 61, 29)
    c.shadow_under(6, 56, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w01-crp-stk (3x2 = 48x32, Class B)
# Cross-stacked freshly milled spruce planks sheltered beneath a snow-laden timber lean-to.
# ---------------------------------------------------------------------------
def make_crp_stk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, gl, wh = R["cha"], R["glass"], R["white"]

    # Back lean-to posts & shadow cavity
    c.rect(6, 11, 41, 26, dw[1])

    # Cross-stacked freshly milled golden spruce planks (x=8..39, y=13..27)
    # Bottom timber skids
    for kx in (10, 23, 35):
        c.rect(kx, 26, kx + 2, 27, wd[2])
    # 4 tiers of golden milled boards separated by dark spacer stickers
    for tier_idx, py in enumerate((24, 21, 18, 15)):
        # Dark spacer stickers
        for sx in (11, 23, 35):
            c.px(sx, py + 1, dw[0])
        # Bright plank front edge & pale cut end-grain dots
        c.hline(8, 39, py, ch[6] if tier_idx % 2 == 0 else fw[5])
        c.hline(8, 39, py + 1, ch[4] if tier_idx % 2 == 0 else fw[3])
        for gx in (9, 16, 24, 31, 38):
            c.px(gx, py, ch[7])
            c.vline(gx + 2, py, py + 1, wd[2])  # board gap
    # Top visible 3/4 plank surface of upper stack (y=12..14)
    c.rect(8, 12, 39, 14, ch[6])
    c.hline(8, 39, 12, ch[7])

    # Straight vertical corner posts of lean-to shelter (x=5..6, x=41..42)
    for px0 in (5, 41):
        c.rect(px0, 10, px0 + 1, 28, wd[1])
        c.vline(px0 + 1, 10, 27, cd[4])

    # True 3/4 Sloped Timber Lean-to Roof (x=3..44, y=4..11, 8px deep!)
    c.rect(3, 4, 44, 11, wd[2])
    c.rect(4, 4, 43, 9, cd[3])
    for rx in range(7, 42, 5):
        c.vline(rx, 4, 10, wd[1])
    c.hline(3, 44, 11, wd[1])

    # Heavy winter snow blanket capping the lean-to roof + tiny icicles
    c.snow_pillow(3, 44, 2, 5)
    for ix, ilen in ((7, 2), (17, 3), (29, 2), (39, 3)):
        for dy in range(ilen):
            c.px(ix, 11 + dy, wh[6] if dy == 0 else gl[6 - min(dy, 2)])
    c.snow_pillow(4, 11, 26, 2)
    c.snow_pillow(36, 43, 26, 2)

    c.outline_silhouette(dw[0], 1, 1, 46, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w01-crp-shv (2x2 = 32x32, Class B)
# Outdoor rack holding broad wooden snow shovels, ice chisels, and birch brooms.
# ---------------------------------------------------------------------------
def make_crp_shv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, st, rd = R["cha"], R["steel"], R["red"]

    # Sturdy 3/4 timber tool rack frame (x=4..27, y=9..27)
    # Back notched crossbar (y=10..12)
    c.rect(5, 10, 26, 12, wd[2])
    c.hline(5, 26, 10, cd[4])
    # Side upright posts (straight vertical x=4..5, x=26..27)
    for px0 in (4, 26):
        c.rect(px0, 8, px0 + 1, 27, wd[1])
        c.vline(px0 + 1, 8, 26, cd[4])
    # Bottom 3/4 tray base catching snow (x=4..27, y=22..27)
    c.rect(4, 22, 27, 27, wd[2])
    c.rect(5, 22, 26, 24, fw[3])
    c.hline(4, 27, 25, wd[1])

    # Tool 1 (Left, x=7..12): Broad Nordic ash-wood snow shovel with steel edge
    c.hline(8, 10, 4, ch[6])  # T-grip handle
    c.vline(9, 5, 16, ch[5])
    c.vline(10, 5, 16, ch[3])
    # Broad scoop blade (x=7..12, y=16..24)
    c.rect(7, 16, 12, 24, fw[4])
    c.rect(8, 17, 11, 22, ch[6])
    c.hline(7, 12, 24, st[5])  # forged steel scraper lip
    c.hline(7, 12, 23, st[3])

    # Tool 2 (Center, x=15..18): Steel-tipped glacier ice chisel / spud bar
    c.hline(15, 17, 5, rd[3])  # red wool grip wrap
    c.vline(16, 6, 17, wd[3])
    c.vline(17, 6, 17, cd[4])
    # Gleaming flared steel ice chisel blade (y=18..24)
    c.poly([(15, 18), (18, 18), (18, 24), (15, 24)], st[4])
    c.vline(16, 18, 24, st[6])

    # Tool 3 (Right, x=20..25): Bound birch-twig snow broom
    c.vline(22, 4, 15, cd[5])
    c.vline(23, 4, 15, wd[3])
    # Flared dark birch-twig bundle bound with crimson twine
    c.poly([(21, 15), (24, 15), (25, 24), (20, 24)], ch[3])
    for bx in (21, 23, 24):
        c.vline(bx, 17, 24, ch[5] if bx != 23 else wd[2])
    c.hline(21, 24, 16, rd[4])
    c.hline(20, 25, 19, rd[3])

    # Crisp snow clumps on shovel blade & base tray corners
    c.snow_pillow(7, 11, 21, 2)
    c.snow_pillow(4, 9, 26, 2)
    c.snow_pillow(22, 27, 26, 2)

    c.outline_silhouette(dw[0], 2, 2, 29, 29)
    c.shadow_under(5, 27, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w01-crp-crv (3x2 = 48x32, Class B)
# Heavy timber bench holding a half-carved Norse dragon figurehead with mallets and gouges.
# ---------------------------------------------------------------------------
def make_crp_crv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, cr, st, rd, yl = R["cha"], R["cream"], R["steel"], R["red"], R["yellow"]

    # Heavy 3/4 carver's timber bench (x=4..43, top plane y=16..22, stout legs y=23..28)
    for lx in (6, 39):
        c.rect(lx, 22, lx + 2, 28, wd[1])
        c.vline(lx + 1, 22, 27, cd[3])
    c.hline(8, 39, 25, wd[2])  # peg rail
    c.rect(4, 16, 43, 22, fw[2])
    c.rect(5, 16, 42, 20, fw[4])
    c.hline(5, 42, 16, fw[5])
    c.hline(4, 43, 22, wd[1])

    # Half-carved Norse longship dragon figurehead resting across bench (x=8..40, y=3..18)
    # Left uncarved raw cedar timber block butt (x=8..17, y=11..18) showing chisel facets
    c.rect(8, 11, 17, 18, ch[4])
    c.rect(9, 11, 16, 15, ch[6])
    c.hline(9, 16, 11, ch[7])
    for fx in (11, 14):
        c.vline(fx, 12, 17, ch[3])

    # Sweeping S-curved carved dragon neck & scaled crest (x=16..31, y=5..18)
    neck_pts = [(16, 16), (20, 14), (23, 10), (26, 6), (30, 5)]
    for i in range(len(neck_pts) - 1):
        c.thick_line(neck_pts[i][0], neck_pts[i][1], neck_pts[i + 1][0], neck_pts[i + 1][1], 3, ch[4])
    for i in range(len(neck_pts) - 1):
        c.thick_line(neck_pts[i][0], neck_pts[i][1] - 1, neck_pts[i + 1][0], neck_pts[i + 1][1] - 1, 1, ch[6])
    # Carved dorsal spine spikes & Norse knotwork relief dots
    for sx, sy in ((19, 11), (22, 7), (25, 4), (28, 3)):
        c.px(sx, sy, ch[7])
        c.px(sx + 1, sy + 2, wd[2])

    # Snarling carved dragon head facing right (x=28..40, y=4..13)
    # Upper snout & horn scroll curling back
    c.poly([(27, 4), (32, 4), (39, 7), (39, 9), (30, 9)], ch[5])
    c.hline(30, 38, 6, ch[7])
    c.line(28, 4, 25, 2, ch[6])  # swept ear/horn curl
    # Lower jaw open in snarl
    c.poly([(30, 10), (38, 11), (37, 13), (29, 12)], ch[4])
    # Carved fangs & fierce glowing rune-painted eye
    for fx in (33, 36, 38):
        c.px(fx, 9, cr[6])
        c.px(fx - 1, 10, cr[5])
    c.px(32, 6, rd[4])  # red painted Norse eye

    # Carver's wooden mallet (x=19..24, y=17..20) & steel gouge chisels on bench
    c.rect(20, 17, 23, 19, wd[3])
    c.hline(20, 23, 17, cd[5])
    c.hline(17, 19, 18, ch[6])  # mallet handle
    # Two curved gouges on right benchtop
    c.hline(31, 34, 18, rd[3])
    c.hline(35, 38, 18, st[5])
    c.hline(33, 36, 20, ch[5])
    c.hline(37, 40, 20, st[6])

    # Scattered golden wood chips on ground
    for cx, cy in ((13, 27), (18, 28), (26, 27), (33, 28)):
        c.px(cx, cy, ch[7])
        c.px(cx + 1, cy, yl[4])

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w01-crp-bkt (2x2 = 32x32, Class B)
# Half-assembled oak stave barrel encircled by iron hoops and cooper's adze.
# ---------------------------------------------------------------------------
def make_crp_bkt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, st = R["cha"], R["steel"]

    # Snow-dusted flagstone work pad at base (x=4..27, y=23..27)
    c.chamfer_rect(4, 23, 27, 27, 1, R["flagstone"][2])
    c.chamfer_rect(5, 23, 26, 25, 1, R["flagstone"][4])

    # Half-assembled oak barrel centered left-of-center (cx=13, y=6..25)
    # Dark open interior cavity visible at 3/4 top (un-lidded, splayed staves!)
    c.ellipse(13.0, 9.5, 6.5, 3.0, dw[1])

    # Individual vertical oak staves around cylinder (some on right sticking higher & splayed!)
    stave_specs = [
        (7, 8, 24, ch[5]),
        (9, 9, 25, ch[6]),
        (11, 10, 25, ch[5]),
        (13, 10, 25, ch[4]),
        (15, 10, 25, ch[4]),
        (17, 7, 25, ch[5]),   # un-driven high stave!
        (19, 6, 24, ch[3]),   # splayed outer stave with 1px gap!
    ]
    for sx, sy0, sy1, scol in stave_specs:
        c.rect(sx, sy0, sx + 1, sy1, scol)
        c.vline(sx, sy0, sy1, wd[2] if sx > 14 else ch[7] if sx == 9 else scol)
        c.px(sx, sy0, ch[7])  # bright top end-grain of each stave
    # Back rim staves peeking behind cavity
    for bx in (8, 10, 12, 14, 16):
        c.rect(bx, 6, bx + 1, 8, ch[3])
        c.px(bx, 6, ch[6])

    # Lower & mid forged-iron truss hoops cinching the barrel waist
    for hy in (16, 22):
        c.hline(7, 20, hy, st[1])
        c.hline(7, 20, hy - 1, st[3])
        c.px(10, hy - 1, st[5])
        c.px(16, hy - 1, st[5])

    # Spare forged-iron hoop leaning diagonally against right side of barrel (x=19..26, y=13..25)
    c.ellipse_ring(22.5, 19.5, 3.5, 5.5, st[2], 40)
    c.ellipse_ring(22.2, 19.2, 3.5, 5.5, st[4], 36)

    # Curved steel cooper's adze resting at front-left base (x=4..9, y=21..26)
    c.line(5, 26, 9, 22, ch[6])  # short curved handle
    c.line(8, 21, 11, 23, st[5])  # curved adze blade
    c.px(11, 24, st[6])

    c.snow_pillow(4, 8, 25, 2)

    c.outline_silhouette(dw[0], 2, 4, 29, 28)
    c.shadow_under(5, 27, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w01-crp-tar (2x2 = 32x32, Class B)
# Iron pitch kettle simmering dark pine tar for waterproofing longship planks.
# ---------------------------------------------------------------------------
def make_crp_tar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st_rock, ku, st = R["stone"], R["kuro"], R["steel"]
    dw, wd, ch = R["darkwood"], R["wood"], R["cha"]
    og, yl, cw, wh = R["orange"], R["yellow"], R["coolwhite"], R["white"]

    # Stacked granite outdoor hearth ring (cx=15.5, y=19..27)
    c.ellipse(15.5, 23.5, 10.5, 4.2, st_rock[1])
    c.ellipse(15.5, 22.0, 10.5, 4.0, st_rock[3])
    for gx in (8, 12, 16, 20, 23):
        c.vline(gx, 22, 26, st_rock[1])
    c.ellipse(15.5, 22.0, 7.8, 2.5, R["red"][2])  # hot ember bed

    # Squat wide-bellied cast-iron pitch kettle (cx=15.5, y=9..22)
    c.ellipse(15.5, 16.5, 8.8, 5.8, ku[1])
    c.ellipse(15.0, 16.0, 7.8, 5.0, ku[2])
    c.ellipse(12.5, 15.0, 3.2, 2.5, ku[4])  # dull cast-iron belly sheen
    # Wrought-iron side lug rings
    for lx in (6, 24):
        c.rect(lx, 13, lx + 1, 16, st[3])
        c.px(lx, 13, st[5])

    # 3/4 Elliptical kettle rim & glossy simmering black-brown pine tar (cy=11, rx=8, ry=3.2)
    c.ellipse(15.5, 11.0, 8.2, 3.4, ku[3])
    c.ellipse(15.5, 11.0, 7.0, 2.5, dw[0])
    c.ellipse(15.5, 11.2, 5.8, 1.9, dw[1])
    # Glossy simmering tar bubbles & thick pitch drip down front lip!
    for bx, by in ((12, 11), (16, 10), (18, 12)):
        c.px(bx, by, wd[4])
        c.px(bx + 1, by, ch[5])
    c.vline(14, 14, 18, dw[0])  # thick pitch drip
    c.px(14, 15, wd[3])

    # Wooden tar-stirring paddle / brush dipping into cauldron (x=17..25, y=3..11)
    c.thick_line(17, 11, 24, 4, 1, ch[4])
    c.line(17, 10, 24, 3, ch[6])

    # Unmelted snow patches on outer cool stones
    c.snow_pillow(5, 9, 24, 2)
    c.snow_pillow(22, 26, 24, 2)

    c.outline_silhouette(ku[0], 3, 1, 28, 28)
    c.shadow_under(6, 25, 28, 29, R["ink"][0])

    # Bright glowing coals under kettle & pale resinous steam wisps drawn AFTER outlining!
    for ex, ecol in ((12, og[4]), (14, yl[5]), (16, og[5]), (18, yl[4]), (19, og[4])):
        c.px(ex, 23, ecol)
    for sx, sy in ((11, 7), (12, 5), (11, 3), (15, 6), (14, 4)):
        c.px(sx, sy, wh[6] if sy % 2 == 1 else cw[4])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w01-crp-log (4x2 = 64x32, Class B)
# Pyramid of freshly felled dark-bark spruce trunks capped with thick white snowdrifts.
# ---------------------------------------------------------------------------
def make_crp_log() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, fw = R["cha"], R["floorwood"]

    def draw_spruce_trunk(x_face: int, x_end: int, cy: int, ry: int) -> None:
        # Horizontal bark cylinder
        for y in range(cy - ry, cy + ry + 1):
            rel = (y - (cy - ry)) / max(1, 2 * ry)
            col = wd[4] if rel < 0.25 else (wd[3] if rel < 0.55 else (wd[2] if rel < 0.8 else dw[1]))
            c.hline(x_face, x_end, y, col)
            if (y + cy) % 2 == 0:
                for bx in range(x_face + 4, x_end - 2, 6):
                    c.hline(bx, min(x_end - 1, bx + 2), y, dw[2] if rel > 0.4 else cd[3])
        # Rounded right butt
        c.ellipse(x_end, cy, 2.0, ry, wd[2])
        # Bright golden-cream cut heartwood face on left
        c.ellipse(x_face, cy, 2.6, ry, wd[1])
        c.ellipse(x_face, cy, 2.0, max(1.5, ry - 0.8), ch[6])
        c.ellipse(x_face, cy, 1.2, max(1.0, ry - 1.8), fw[5])
        c.px(x_face, cy, ch[4])

    # Driven vertical retaining stakes at rear
    for sx in (11, 54):
        c.rect(sx, 10, sx + 1, 27, wd[2])

    # Bottom tier: 3 heavy trunks (back-to-front for crisp 3/4 overlap!)
    draw_spruce_trunk(12, 57, 20, 4)
    draw_spruce_trunk(9, 55, 22, 4)
    draw_spruce_trunk(7, 53, 24, 4)

    # Middle tier: 2 trunks
    draw_spruce_trunk(11, 54, 15, 4)
    draw_spruce_trunk(9, 52, 17, 4)

    # Snow tucked along middle shelf
    c.snow_pillow(16, 51, 13, 2)

    # Top tier: 1 crowning trunk
    draw_spruce_trunk(11, 51, 10, 4)

    # Front retaining stakes with snow tips
    for sx in (5, 55):
        c.rect(sx, 14, sx + 1, 28, wd[2])
        c.vline(sx, 14, 27, cd[4])

    # Thick winter snowdrifts blanketing top trunk & ground base
    c.snow_pillow(11, 51, 4, 4)
    c.snow_pillow(13, 27, 26, 2)
    c.snow_pillow(38, 53, 26, 2)

    c.outline_silhouette(dw[0], 2, 2, 61, 29)
    c.shadow_under(5, 58, 29, 30, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w01-crp-chp (2x2 = 32x32, Class B)
# Wide snowy chopping stump with splitting maul buried in wood beside stacked billets.
# ---------------------------------------------------------------------------
def make_crp_chp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    ch, fw, cr, st = R["cha"], R["floorwood"], R["cream"], R["steel"]

    # Wide rough-barked spruce chopping stump (cx=12, y=12..27)
    for y in range(13, 27):
        flare = 1 if y >= 24 else 0
        x0, x1 = 5 - flare, 19 + flare
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            col = wd[3] if rel < 0.35 else (wd[2] if rel < 0.75 else dw[2])
            if (x * 3 + y) % 4 == 0:
                col = dw[1] if rel > 0.5 else cd[3]
            c.px(x, y, col)

    # 3/4 Elliptical scarred golden heartwood top plane (cy=13, rx=7.2, ry=3.2)
    c.ellipse(12.0, 13.0, 7.2, 3.2, wd[2])
    c.ellipse(12.0, 13.0, 6.2, 2.5, ch[6])
    c.ellipse_ring(12.0, 13.0, 4.0, 1.5, ch[5], 28)
    # Deep split crack & scar marks on top
    c.line(10, 13, 15, 13, dw[1])

    # Crisp snow crescent clinging to back-left rim of stump
    c.snow_pillow(5, 11, 10, 3)

    # Heavy forged-iron splitting maul buried in stump top, ash handle angling up-right!
    # Iron bearded axe head (x=12..17, y=9..13)
    c.poly([(12, 13), (13, 9), (17, 10), (16, 13)], st[3])
    c.line(13, 9, 12, 13, st[5])  # gleaming bit edge
    c.px(16, 10, st[5])
    # Curved ash handle rising from (15, 10) to (25, 4)
    c.thick_line(15, 10, 25, 4, 1, ch[4])
    c.line(15, 9, 25, 3, ch[7])

    # Stack of freshly split pale birch & spruce firewood billets on right (x=19..27, y=18..27)
    billets = [
        (20, 24, 27, 26, cr[5], ch[6]),
        (19, 21, 26, 23, cr[6], ch[7]),
        (21, 19, 27, 21, cd[4], ch[6]),
    ]
    for bx0, by0, bx1, by1, bark_col, heart_col in billets:
        c.rect(bx0, by0, bx1, by1, bark_col)
        c.hline(bx0 + 1, bx1, by1, cr[3])
        # Split triangular heartwood end-face on left
        c.rect(bx0, by0, bx0 + 1, by1, heart_col)
    c.snow_pillow(21, 27, 18, 2)

    c.outline_silhouette(dw[0], 2, 1, 29, 28)
    c.shadow_under(4, 28, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w01-crp-box (2x2 = 32x32, Class B)
# Open pine toolbox displaying hand saws, wooden planes, iron nails, and rope coils.
# ---------------------------------------------------------------------------
def make_crp_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw, wd, cd, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    ch, st, sw, rd, yl = R["cha"], R["steel"], R["straw"], R["red"], R["yellow"]

    # Open 3/4 pine carpenter caddy (straight vertical sides x=4..27)
    # 3/4 open top compartment (y=10..17, 8px deep!)
    c.rect(4, 10, 27, 17, fw[3])
    c.rect(6, 11, 25, 16, dw[1])  # dark interior tray
    c.vline(17, 11, 16, fw[3])  # interior divider

    # Tools visibly nestled inside open compartment:
    # 1) Gleaming steel handsaw sticking slightly past left-center (x=7..19, y=9..13)
    c.poly([(9, 10), (19, 11), (19, 13), (9, 13)], st[4])
    c.hline(10, 19, 10, st[6])
    c.rect(6, 9, 9, 13, rd[3])  # carved red-lacquered saw grip
    c.px(7, 10, rd[5])

    # 2) Wooden smoothing plane in front-left slot (x=8..15, y=13..16)
    c.rect(8, 14, 15, 16, ch[6])
    c.px(11, 13, st[5])  # plane iron wedge

    # 3) Iron nails gleaming in right compartment (x=19..24, y=12..15)
    for nx, ny in ((19, 12), (21, 13), (23, 12), (20, 14), (22, 15)):
        c.px(nx, ny, st[5])
        c.px(nx + 1, ny, st[3])

    # Raised pine end-gables & central round carry handle bar (y=6..16)
    for gx in (4, 26):
        c.rect(gx, 7, gx + 1, 17, fw[4])
        c.px(gx, 7, ch[7])
    c.rect(5, 7, 26, 8, cd[5])
    c.hline(5, 26, 7, R["cream"][5])

    # Dovetailed pine front elevation (y=17..26) + brass corner brackets
    c.rect(4, 17, 27, 26, ch[4])
    c.rect(5, 18, 26, 25, ch[5])
    c.hline(4, 27, 17, ch[7])
    c.hline(5, 26, 21, ch[3])  # plank joint
    for bx in (4, 26):
        c.px(bx, 18, yl[4])
        c.px(bx, 25, yl[4])

    # Coiled braided hemp rope draped over right rim & front corner (x=21..27, y=15..23)
    c.ellipse_ring(24.0, 19.0, 2.5, 3.5, sw[4], 28)
    c.ellipse_ring(23.5, 18.8, 2.0, 3.0, ch[7], 24)

    # Light snow dusting on carry handle left side
    c.snow_pillow(4, 9, 6, 2)

    c.outline_silhouette(dw[0], 2, 4, 29, 28)
    c.shadow_under(5, 27, 28, 29, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# Registry, strict verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w01-crp-saw", 4, 2, "Class B", make_crp_saw),
    ("sn-w01-crp-sld", 4, 2, "Class B", make_crp_sld),
    ("sn-w01-crp-stk", 3, 2, "Class B", make_crp_stk),
    ("sn-w01-crp-shv", 2, 2, "Class B", make_crp_shv),
    ("sn-w01-crp-crv", 3, 2, "Class B", make_crp_crv),
    ("sn-w01-crp-bkt", 2, 2, "Class B", make_crp_bkt),
    ("sn-w01-crp-tar", 2, 2, "Class B", make_crp_tar),
    ("sn-w01-crp-log", 4, 2, "Class B", make_crp_log),
    ("sn-w01-crp-chp", 2, 2, "Class B", make_crp_chp),
    ("sn-w01-crp-box", 2, 2, "Class B", make_crp_box),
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
    cols, rows = 5, 2
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN01 Snow North Village - Batch sn01_b07 Nordic Carpentry, Sled Crafting & Snow Tools (4x QA | snow-north.json)",
        fill=(232, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(62, 80, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 86, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 86, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 118, 144, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(98, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 244, 254, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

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
