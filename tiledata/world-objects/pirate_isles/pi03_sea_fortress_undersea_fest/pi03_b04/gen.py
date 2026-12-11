#!/usr/bin/env python3
"""1-Pass pixel-art generator for Pirate Isles PI03 batch pi03_b04.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b04
Title: 해적 여관·선원 숙소·목욕탕·의무실 기물 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left indoor light)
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
# 1. pi-w03-inn-bed (2x3 = 32x48, formClass B)
# Cozy weathered-oak port inn bed dressed with navy-and-cream striped maritime quilt and plump pillow.
# ---------------------------------------------------------------------------
def make_inn_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["stone"]
    wh = R["white"]

    # Carved Weathered-Oak Arched Headboard & Brass-Capped Corner Posts (x=5..26, y=4..16)
    c.poly([(8, 6), (23, 6), (25, 9), (25, 16), (6, 16), (6, 9)], wd[3])
    c.hline(8, 23, 6, cd[5])
    c.hline(9, 22, 7, wd[4])
    # Headboard posts + brass ball finials
    for px0 in (5, 24):
        c.rect(px0, 6, px0 + 2, 18, wd[4] if px0 < 15 else wd[3])
        c.vline(px0, 6, 18, cd[5] if px0 < 15 else cd[4])
        c.rect(px0, 4, px0 + 2, 5, yl[4])
        c.px(px0, 4, yl[5])
    # Small carved golden anchor emblem centered on headboard (x=15..16, y=8..11)
    c.vline(15, 8, 11, yl[4])
    c.hline(14, 16, 10, yl[4])

    # Oak Side Bed Rails (x=5..26, y=15..38)
    c.rect(5, 15, 26, 38, wd[2])

    # Plump Cream Linen Pillow & Turned-Down White Top Sheet (x=7..24, y=12..20)
    c.rect(7, 17, 24, 20, cr[5])
    c.hline(7, 24, 20, cr[3])
    # Plump pillow
    c.ellipse(15.5, 15, 6.8, 2.8, cr[4])
    c.ellipse(15.0, 14.5, 5.6, 2.0, cr[6])
    c.hline(11, 19, 13, wh[6])

    # 3/4 Navy-and-Cream Striped Maritime Quilt Mattress Top & Draped Sides (x=6..25, y=21..36)
    for y in range(21, 36):
        is_navy = ((y - 21) // 3) % 2 == 0
        ramp = nv if is_navy else cr
        # Quilted sunlit left/center plane + slightly shaded right edge & side drop
        c.hline(7, 21, y, ramp[3] if is_navy else ramp[5])
        c.hline(22, 24, y, ramp[2] if is_navy else ramp[4])
        c.px(6, y, bl[4] if is_navy else cr[6])   # sunlit left mattress roll
        c.px(25, y, ramp[1] if is_navy else ramp[3])  # shaded right mattress drop
    # Subtle vertical quilt stitch lines
    for qx in (11, 16, 20):
        for qy in range(22, 34, 2):
            c.px(qx, qy, bl[3] if ((qy - 21) // 3) % 2 == 0 else cr[3])

    # Folded Crimson Sailor Throw Blanket draped across foot of bed (x=6..25, y=32..36)
    c.rect(6, 32, 25, 35, rd[3])
    c.hline(6, 25, 32, rd[4])
    c.hline(6, 25, 35, yl[4])

    # 3/4 Low Carved Oak Footboard & Front Bedpost Legs (x=5..26, y=35..44)
    c.rect(5, 36, 26, 41, wd[3])
    c.hline(5, 26, 35, cd[5])  # sunlit footboard top rail!
    c.rect(8, 37, 14, 40, wd[4])
    c.rect(17, 37, 23, 40, wd[4])
    # Front corner posts & brass caps
    for px0 in (5, 24):
        c.rect(px0, 34, px0 + 2, 44, wd[4] if px0 < 15 else wd[2])
        c.vline(px0, 34, 44, cd[5] if px0 < 15 else cd[3])
        c.hline(px0, px0 + 2, 33, yl[4])

    c.shadow_under(5, 26, 45, 45, st[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-inn-bnk (3x3 = 48x48, formClass B)
# Compact timber sailor bunk bed with built-in sea-chest drawers underneath and ladder.
# ---------------------------------------------------------------------------
def make_inn_bnk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    bk = R["brick"]
    yl = R["yellow"]
    st = R["stone"]
    wh = R["white"]

    # Rear Cabin Bunk Backboard & Shaded Lower Berth Niche (x=6..41, y=7..42)
    c.rect(6, 17, 41, 36, dw[1])

    # UPPER BUNK: 3/4 Mattress Plane (y=8..16) with Sea-Teal Sailor Blanket & Plump Pillow
    c.poly([(8, 8), (39, 8), (41, 15), (6, 15)], tl[3])
    c.hline(8, 39, 8, tl[4])
    c.poly([(8, 8), (18, 8), (17, 15), (6, 15)], cr[4])  # white sheet head end
    # Upper bunk plump cream pillow on left (x=8..14, y=8..13)
    c.ellipse(11.5, 10.5, 3.5, 2.2, cr[6])
    c.hline(9, 13, 9, wh[6])
    # Quilted blanket folds on upper bunk
    c.vline(24, 9, 14, tl[4])
    c.vline(31, 9, 14, tl[2])
    # Upper bunk oak deck rail & safety guardrail (y=13..19)
    c.rect(6, 15, 41, 18, wd[3])
    c.hline(6, 41, 15, cd[5])
    c.hline(8, 30, 12, cd[5])  # top safety bar on left/center (gap on right for ladder entry!)
    c.hline(8, 30, 13, wd[3])
    for sx in (13, 21, 29):
        c.vline(sx, 13, 15, wd[4])

    # LOWER BUNK: Recessed Cozy Berth (y=23..34) with Crimson/Rust Sailor Blanket & Pillow
    c.poly([(8, 24), (39, 24), (41, 31), (6, 31)], bk[3])
    c.poly([(8, 24), (17, 24), (16, 31), (6, 31)], cr[3])
    # Lower pillow in softer recessed lighting
    c.ellipse(11.5, 26.5, 3.2, 2.0, cr[5])
    c.vline(23, 25, 30, rd[3])
    c.vline(30, 25, 30, bk[2])
    # Lower bunk wooden side rail (y=31..34)
    c.rect(6, 31, 41, 34, wd[3])
    c.hline(6, 41, 31, cd[4])

    # BUILT-IN TWIN SEA-CHEST STORAGE DRAWERS UNDERNEATH (x=7..40, y=35..43)
    c.rect(7, 35, 40, 43, dw[2])
    for dx0, dx1 in ((8, 22), (24, 39)):
        c.rect(dx0, 36, dx1, 42, wd[3])
        c.frame(dx0, 36, dx1, 42, fw[3])
        # Brass recessed sea-chest campaign drawer pulls
        mx = (dx0 + dx1) // 2
        c.rect(mx - 2, 38, mx + 2, 40, yl[3])
        c.hline(mx - 1, mx + 1, 39, yl[5])

    # FOUR STURDY TIMBER BUNK POSTS (rear posts top caps + full front posts x=5..7 & x=40..42, y=4..44)
    for rx_p in (7, 38):
        c.rect(rx_p, 4, rx_p + 2, 8, wd[3])
        c.hline(rx_p, rx_p + 2, 4, cd[4])
    for fx_p, is_left in ((5, True), (40, False)):
        c.rect(fx_p, 6, fx_p + 2, 44, wd[4] if is_left else wd[3])
        c.vline(fx_p, 6, 44, cd[5] if is_left else cd[4])
        c.hline(fx_p, fx_p + 2, 6, yl[4])
        # Brass corner reinforcement brackets at bunk joints
        c.hline(fx_p, fx_p + 2, 16, yl[4])
        c.hline(fx_p, fx_p + 2, 32, yl[3])

    # FRONT-RIGHT WOODEN BUNK ACCESS LADDER (x=31..38, y=13..44)
    c.vline(31, 13, 44, cd[5])
    c.vline(32, 13, 44, wd[3])
    c.vline(37, 13, 44, cd[4])
    c.vline(38, 13, 44, wd[2])
    for ry in (17, 22, 27, 32, 37, 41):
        c.hline(32, 37, ry, cd[5])
        c.hline(32, 37, ry + 1, wd[2])

    c.shadow_under(5, 42, 45, 45, st[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-inn-tub (2x2 = 32x32, formClass B)
# Deep iron-hooped oak bathing tub steaming with warm turquoise bathwater, sponge, and folded towel.
# ---------------------------------------------------------------------------
def make_inn_tub() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    stl = R["steel"]
    kr = R["kuro"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["stone"]

    # Coopered Oak Bathing Tub Vertical Barrel Body (x=5..26, y=11..28)
    for y in range(12, 28):
        t = (y - 12) / 15.0
        # Slight coopered taper toward base
        inset = 1 if t > 0.72 else 0
        xl, xr = 5 + inset, 26 - inset
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            if rel < 0.25:
                col = cd[4]
            elif rel < 0.62:
                col = wd[4]
            elif rel < 0.84:
                col = wd[3]
            else:
                col = dw[2]
            # Vertical oak stave seam every 3px
            if (x - 5) % 3 == 0 and xl < x < xr:
                col = dw[2] if rel > 0.5 else wd[2]
            c.px(x, y, col)
    # Rounded bottom curve of oak tub at y=28
    c.hline(8, 23, 28, dw[2])
    c.hline(9, 19, 27, wd[3])

    # Two Riveted Wrought-Iron Cooperage Hoops (y=17..18 and y=23..24)
    for hy in (17, 23):
        ins = 1 if hy > 21 else 0
        c.hline(5 + ins, 26 - ins, hy, stl[3])
        c.hline(5 + ins, 26 - ins, hy + 1, kr[1])
        for rx in (8, 15, 22):
            c.px(rx, hy, stl[5])

    # Raised Wooden Carry Ear-Handles on Left (x=5..7) & Right (x=24..26) of Tub Rim (y=7..12)
    for ex, hi in ((5, cd[5]), (24, cd[4])):
        c.rect(ex, 8, ex + 2, 12, wd[4])
        c.hline(ex, ex + 2, 7, hi)
        c.px(ex + 1, 9, dw[1])  # finger hole

    # 3/4 Oval Oak Tub Rim & Steaming Warm Turquoise Bathwater (cx=15.5, cy=11.5, rx=10.5, ry=4.0)
    c.ellipse(15.5, 11.5, 10.5, 4.0, cd[5])
    c.ellipse(15.5, 11.8, 9.0, 3.0, tl[3])
    c.ellipse(15.0, 11.8, 7.2, 2.2, tl[4])
    c.ellipse(14.5, 11.5, 4.8, 1.4, gl[5])

    # Sudsy white bath foam & golden natural sea-sponge floating on water!
    c.rect(9, 11, 12, 12, wh[5])
    c.px(10, 10, wh[6])
    c.rect(17, 11, 19, 12, yl[4])  # golden sea sponge
    c.px(17, 11, yl[5])
    c.px(18, 12, og[3])

    # Folded Cream-and-Red Striped Bath Towel draped neatly over front-right oak rim (x=18..23, y=13..21)
    c.rect(18, 14, 23, 20, cr[5])
    c.vline(18, 14, 20, cr[6])
    c.vline(23, 14, 20, cr[3])
    c.hline(18, 23, 18, rd[3])
    c.hline(18, 23, 20, cr[4])

    # Curling Warm Steam Wisps rising above bathwater (x=11..20, y=2..8)
    c.line(12, 8, 11, 5, cw[4])
    c.line(11, 5, 13, 3, cw[5])
    c.line(17, 8, 18, 5, cw[4])
    c.line(18, 5, 16, 3, cw[5])

    c.shadow_under(6, 25, 29, 29, st[0])
    c.outline_silhouette(ink)

    # Post-outline bright steam & water shimmer glints
    c.px_if_opaque(12, 4, wh[6])
    c.px_if_opaque(17, 4, wh[6])
    c.px(13, 11, wh[6])
    c.px(10, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-inn-dsk (3x2 = 48x32, formClass B)
# Carved teak harbor inn check-in counter with brass desk bell, leather guest ledger, and room key rack.
# ---------------------------------------------------------------------------
def make_inn_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]

    # Upright Teak Room-Key Rack Board mounted at back-left of counter (x=6..19, y=4..14)
    c.rect(6, 4, 19, 14, dw[2])
    c.frame(6, 4, 19, 14, cd[4])
    c.hline(6, 19, 4, cd[5])
    # 4 Gleaming Brass Room Keys hanging on pegs inside rack
    for kx in (8, 11, 14, 17):
        c.px(kx, 6, cr[5])      # numbered bone room tag
        c.vline(kx, 7, 10, yl[4])
        c.px(kx + 1, 10, yl[5])  # key bit teeth

    # 3/4 Carved Teak Inn Check-In Counter (top plane y=13..18, paneled front y=19..28)
    c.poly([(6, 13), (41, 13), (44, 18), (3, 18)], fw[3])
    c.hline(6, 41, 13, cd[5])
    c.hline(3, 44, 18, cd[5])
    # Front carved teak facade
    c.rect(4, 19, 43, 28, wd[3])
    c.hline(4, 43, 19, dw[2])
    c.hline(4, 43, 28, yl[3])  # brass kickplate trim
    # Three recessed carved panels on front facade (center panel has golden anchor crest)
    for px0, px1 in ((6, 16), (18, 29), (31, 41)):
        c.rect(px0, 21, px1, 26, wd[4] if px0 < 30 else wd[2])
        c.frame(px0, 21, px1, 26, dw[2])
    c.vline(23, 22, 25, yl[4])
    c.hline(22, 24, 24, yl[4])

    # CENTER COUNTERTOP: Open Leather-Bound Guest Ledger & White Feather Quill (x=20..34, y=8..17)
    # Crimson leather ledger cover + open twin cream parchment pages
    c.poly([(21, 14), (30, 14), (31, 17), (20, 17)], rd[2])
    c.rect(21, 14, 25, 16, cr[6])
    c.rect(26, 14, 30, 16, cr[5])
    c.px(22, 15, dw[2])  # guest signature ink squiggle
    c.px(27, 15, dw[2])
    # Brass inkpot & tall white seagull-feather quill (x=32..35, y=8..16)
    c.rect(32, 14, 33, 16, yl[3])
    c.line(33, 13, 35, 8, wh[6])
    c.line(34, 12, 35, 9, cr[5])

    # RIGHT COUNTERTOP: Polished Brass Service Bell & Warm Inn Desk Lantern (x=36..42, y=7..17)
    # Brass desk bell at x=36..38, y=14..16
    c.hline(36, 38, 16, dw[2])
    c.rect(36, 14, 38, 15, yl[4])
    c.px(37, 13, yl[5])
    # Small brass & teal-glass oil lamp at right corner (x=39..42, y=8..15)
    c.rect(39, 13, 41, 15, yl[3])
    c.rect(39, 9, 41, 12, tl[3])
    c.hline(39, 41, 8, yl[4])

    c.shadow_under(4, 43, 29, 29, st[0])
    c.outline_silhouette(ink)

    # Post-outline glowing desk lamp & brass bell glints
    c.px(40, 10, wh[6])
    c.px(40, 11, og[5])
    c.px_if_opaque(37, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-inn-med (3x2 = 48x32, formClass B)
# Ship-surgeon medical workbench holding glass medicine bottles, rolled linen bandages, herbs, and wooden peg-leg.
# ---------------------------------------------------------------------------
def make_inn_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    gn = R["green"]
    fl = R["foliage"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    stl = R["steel"]
    st = R["stone"]

    # 3/4 Scrubbed-Oak Ship-Surgeon Workbench (top y=12..18, drawers y=19..22, open lower shelf & legs y=23..28)
    c.poly([(6, 12), (41, 12), (43, 18), (4, 18)], fw[4])
    c.hline(6, 41, 12, cd[5])
    c.hline(4, 43, 18, cd[5])
    # Front instrument drawer apron
    c.rect(5, 19, 42, 22, wd[3])
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 20, dx1, 21, wd[4])
        c.px((dx0 + dx1) // 2, 20, yl[4])
    # Lower wooden supply stretcher shelf (x=7..40, y=25..26) & 4 sturdy table legs
    c.rect(7, 25, 40, 26, wd[2])
    c.hline(7, 40, 25, cd[4])
    for lx in (5, 40):
        c.rect(lx, 19, lx + 2, 28, wd[4] if lx < 20 else wd[3])
        c.vline(lx, 19, 28, cd[5] if lx < 20 else cd[4])

    # Clean White Sterile Linen Cloth draped across center of workbench (x=17..32, y=12..21)
    c.poly([(18, 12), (31, 12), (32, 18), (17, 18)], cr[5])
    c.rect(17, 18, 32, 20, cr[4])
    c.hline(18, 31, 12, wh[6])
    c.px(21, 16, rd[3])  # tiny crimson iodine/tincture drop on cloth

    # LEFT ON BENCH: Colored Glass Medicine Bottles & Dried Healing Herb Bundle (x=7..16, y=6..16)
    bottles = [
        (7, 8, gn),   # emerald herbal tonic
        (11, 7, bl),  # cobalt laudanum bottle
        (14, 9, rd),  # ruby healing elixir
    ]
    for bx, by, br in bottles:
        c.rect(bx, by + 2, bx + 2, 15, br[3])
        c.vline(bx, by + 2, 15, br[5])
        c.px(bx + 1, by + 1, br[4])
        c.px(bx + 1, by, cd[4])     # cork stopper
        c.px(bx + 1, 13, cr[6])     # tiny white apothecary label
    # Bundle of green medicinal herbs drying on front-left corner
    c.line(8, 17, 13, 15, fl[4])
    c.line(9, 16, 14, 16, gn[4])
    c.px(11, 16, yl[4])  # twine tie

    # CENTER ON STERILE CLOTH: Rolled White Linen Bandages & Steel Surgical Saw/Scissors (x=18..31, y=10..17)
    # Standing bandage roll + horizontal bandage roll with trailing gauze strip
    c.rect(19, 11, 22, 15, cr[6])
    c.ellipse(20.5, 11, 1.6, 0.9, cr[4])
    c.px(20, 11, wh[6])
    c.rect(23, 13, 26, 15, cr[5])
    c.hline(23, 28, 16, wh[6])  # unrolled white bandage tail
    # Gleaming surgical steel bone-saw / forceps on right of cloth (x=28..31, y=13..16)
    c.line(28, 16, 31, 13, stl[5])
    c.px(28, 16, cd[4])  # wooden saw handle

    # RIGHT FOREGROUND: Turned-Oak Pirate Wooden Peg-Leg leaning against right end of workbench (x=34..42, y=7..28)
    # Padded dark-leather thigh socket cup & brass buckle strap at top (x=34..39, y=8..13)
    c.poly([(34, 9), (39, 8), (39, 13), (35, 13)], dw[3])
    c.hline(34, 39, 9, cd[4])
    c.hline(35, 39, 11, yl[4])  # brass strap buckle!
    c.px(37, 11, yl[5])
    # Turned baluster hardwood peg-leg shaft tapering down to brass/iron ferrule foot (y=13..28)
    c.poly([(35, 13), (39, 13), (38, 27), (36, 27)], cd[4])
    c.vline(36, 13, 27, cd[5])
    c.hline(35, 39, 17, wd[4])  # turned lathe ring bead
    c.hline(36, 38, 22, yl[4])  # brass reinforcement collar
    c.rect(36, 27, 38, 28, stl[3])  # iron non-slip foot ferrule

    c.shadow_under(5, 42, 29, 29, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(7, 10, wh[6])
    c.px_if_opaque(11, 9, wh[6])
    c.px_if_opaque(30, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-inn-cab (2x3 = 32x48, formClass B)
# Tall dark-wood coastal apothecary cabinet lined with colored glass remedy jars and mortar.
# ---------------------------------------------------------------------------
def make_inn_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    gl = R["glass"]
    tl = R["teal"]
    gn = R["green"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]

    # 3/4 Molded Crown Cornice & Visible Top Plane of Apothecary Cabinet (x=5..26, y=5..9)
    c.poly([(7, 5), (24, 5), (26, 8), (5, 8)], wd[4])
    c.hline(7, 24, 5, cd[5])
    c.hline(5, 26, 8, cd[4])
    c.hline(6, 25, 9, dw[1])

    # White Ceramic Mortar & Pestle + Amber Rum Remedy Bottle perched atop cabinet crown (y=2..6)
    c.poly([(9, 4), (13, 4), (12, 6), (10, 6)], cr[6])
    c.line(12, 4, 14, 2, cd[5])  # pestle
    c.rect(19, 3, 21, 6, og[4])
    c.px(20, 2, cd[4])

    # UPPER GLASS-DOOR HUTCH (x=6..25, y=10..29)
    c.rect(6, 10, 25, 29, dw[3])
    c.vline(6, 10, 29, wd[4])
    # Dark interior shelves behind twin glass panes (left pane x=8..14, right pane x=17..23)
    for px0, px1 in ((8, 14), (17, 23)):
        c.rect(px0, 11, px1, 27, dw[0])
        c.hline(px0, px1, 16, wd[3])
        c.hline(px0, px1, 22, wd[3])

    # Colored Glass Remedy, Antidote & Rum Jars on the 3 interior shelves!
    jar_rows = [
        # Top shelf (y=12..15)
        (9, 12, tl), (12, 12, rd), (18, 12, gn), (21, 12, og),
        # Middle shelf (y=18..21)
        (9, 18, og), (12, 18, gn), (18, 18, rd), (21, 18, tl),
        # Bottom shelf (y=24..27)
        (9, 24, gn), (12, 24, cr), (18, 24, yl), (21, 24, rd),
    ]
    for jx, jy, jr in jar_rows:
        c.rect(jx, jy, jx + 1, jy + 2, jr[4])
        c.px(jx, jy, jr[5] if len(jr) > 5 else jr[4])

    # Center wooden door stile, brass latches & diagonal pale glass reflections across panes
    c.rect(15, 10, 16, 29, dw[3])
    c.px(14, 20, yl[4])
    c.px(17, 20, yl[4])
    c.line(8, 14, 11, 11, gl[5])
    c.line(9, 25, 13, 21, gl[5])
    c.line(18, 15, 21, 12, gl[5])
    c.line(19, 26, 22, 23, gl[4])

    # LOWER APOTHECARY HERB DRAWER CHEST (x=5..26, y=30..44)
    c.hline(5, 26, 30, cd[5])  # projecting 3/4 waist counter lip
    c.rect(6, 31, 25, 42, dw[3])
    c.vline(6, 31, 42, wd[4])
    # 2x3 Grid of Apothecary Herb Drawers with White Label Cards & Brass Pulls
    for dy0 in (32, 36, 40):
        for dx0, dx1 in ((8, 14), (17, 23)):
            c.rect(dx0, dy0, dx1, dy0 + 2, wd[3])
            c.hline(dx0 + 2, dx0 + 4, dy0 + 1, cr[5])  # white label plate
            c.px(dx0 + 3, dy0 + 1, yl[4])              # brass knob
    # Bracket feet at base (y=43..44)
    c.rect(6, 43, 9, 44, dw[2])
    c.rect(22, 43, 25, 44, dw[2])

    c.shadow_under(6, 25, 45, 45, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 13, wh[6])
    c.px_if_opaque(19, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-inn-wdr (2x3 = 32x48, formClass B)
# Rustic oak harbor-inn wardrobe with half-open door showing red pirate coat and brass-buckled boots.
# ---------------------------------------------------------------------------
def make_inn_wdr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    yl = R["yellow"]
    kr = R["kuro"]
    cr = R["cream"]
    st = R["stone"]

    # 3/4 Molded Oak Wardrobe Crown & Top Plane (x=5..24, y=6..10)
    c.poly([(7, 6), (22, 6), (24, 9), (5, 9)], fw[4])
    c.hline(7, 22, 6, cd[5])
    c.hline(5, 24, 9, cd[5])
    c.hline(6, 23, 10, dw[2])

    # Pirate Tricorn Hat perched jauntily on top-left corner of wardrobe! (x=6..14, y=3..7)
    c.poly([(6, 6), (10, 3), (14, 6), (13, 7), (7, 7)], kr[1])
    c.line(6, 6, 10, 3, yl[4])
    c.line(10, 3, 14, 6, yl[4])
    c.px(13, 4, rd[4])  # red feather cockade

    # Main Wardrobe Carcass & Bracket Feet (x=6..23, y=11..44)
    c.rect(6, 11, 23, 41, wd[3])
    c.vline(6, 11, 41, cd[4])
    c.rect(6, 42, 9, 44, wd[2])
    c.rect(20, 42, 23, 44, dw[2])

    # LEFT DOOR (CLOSED): Carved Panel Oak Door with Brass Keyhole Escutcheon (x=7..14, y=12..39)
    c.rect(7, 12, 14, 39, wd[4])
    c.frame(8, 13, 13, 24, wd[2])
    c.frame(8, 27, 13, 38, wd[2])
    c.rect(13, 24, 13, 26, yl[4])  # brass door handle/keyplate

    # RIGHT HALF (OPEN CLOSET INTERIOR, x=15..22, y=12..39)
    c.rect(15, 12, 22, 39, dw[0])
    c.hline(15, 22, 14, cd[4])  # wooden hanging rod
    # Crimson Pirate Captain's Frock Coat hanging inside open wardrobe! (x=16..21, y=15..30)
    c.poly([(17, 15), (20, 15), (21, 29), (16, 29)], rd[3])
    c.vline(17, 15, 29, rd[4])
    c.vline(18, 16, 28, yl[4])  # gold button placket & lapels!
    c.hline(16, 21, 25, yl[4])  # gold cuff/belt braid
    c.px(18, 16, cr[5])         # white jabot collar peek
    # Pair of Dark Leather Sea-Boots with Brass Buckles on closet floor (x=16..21, y=34..39)
    c.rect(16, 34, 18, 39, dw[3])
    c.rect(19, 35, 21, 39, dw[2])
    c.px(17, 37, yl[5])  # gleaming brass boot buckle
    c.px(20, 37, yl[4])

    # HALF-OPEN RIGHT OAK DOOR swung forward at 3/4 angle on right edge (x=22..27, y=10..42)
    c.poly([(22, 11), (27, 13), (27, 42), (22, 39)], wd[3])
    c.line(22, 11, 27, 13, cd[5])
    c.vline(27, 13, 42, wd[2])
    c.vline(24, 15, 38, fw[3])
    c.px(26, 26, yl[4])  # outer brass knob on open door

    c.shadow_under(6, 27, 44, 45, st[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-inn-wsh (2x2 = 32x32, formClass B)
# Wooden washstand topped with glazed white-and-blue ceramic basin, pitcher, soap bar, and small mirror.
# ---------------------------------------------------------------------------
def make_inn_wsh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    gl = R["glass"]
    pk = R["pink"]
    yl = R["yellow"]
    st = R["stone"]

    # Small Arched Oak Vanity Mirror mounted on Washstand Splashback (x=9..22, y=3..13)
    c.poly([(11, 3), (20, 3), (22, 5), (22, 13), (9, 13), (9, 5)], wd[3])
    c.hline(11, 20, 3, cd[5])
    # Reflective sea-glass mirror surface + diagonal highlight sheen
    c.rect(11, 5, 20, 12, gl[4])
    c.line(11, 9, 15, 5, gl[6])
    c.line(12, 11, 18, 5, cw[5])

    # 3/4 Wooden Washstand Table, Drawer & Open Lower Shelf (x=5..26, y=13..28)
    c.poly([(7, 13), (24, 13), (26, 17), (5, 17)], fw[4])
    c.hline(7, 24, 13, cd[5])
    c.hline(5, 26, 17, cd[5])
    # Front drawer with brass knob (y=18..21)
    c.rect(6, 18, 25, 21, wd[3])
    c.rect(8, 19, 23, 20, wd[4])
    c.px(15, 19, yl[4])
    # Lower slatted shelf (y=25..26) & four turned legs (y=22..28)
    c.rect(7, 25, 24, 26, wd[2])
    c.hline(7, 24, 25, cd[4])
    for lx in (6, 24):
        c.rect(lx, 22, lx + 1, 28, wd[4] if lx < 15 else wd[3])

    # Clean White-and-Blue Linen Hand Towel hanging over left washstand rail (x=4..7, y=16..24)
    c.rect(4, 16, 7, 24, cr[5])
    c.vline(4, 16, 24, wh[6])
    c.hline(4, 7, 22, bl[3])
    c.hline(4, 7, 24, cr[4])

    # Glazed White-and-Cobalt Delftware Ceramic Washbasin & Water Pitcher on Top! (x=9..20, y=8..16)
    # Wide ceramic basin bowl
    c.ellipse(14.5, 15, 5.2, 2.0, wh[5])
    c.ellipse_ring(14.5, 15, 5.0, 1.8, bl[3], 24)
    c.ellipse(14.5, 14.5, 3.6, 1.2, gl[5])
    # Matching tall glazed ceramic pitcher standing in basin center (x=12..17, y=8..15)
    c.ellipse(14.5, 12.5, 2.4, 2.5, wh[6])
    c.hline(13, 16, 13, bl[3])  # cobalt floral belly band
    c.rect(13, 9, 15, 11, wh[5])
    c.hline(12, 15, 8, wh[6])   # poured spout lip pointing left
    c.vline(17, 9, 12, cw[4])   # curved ceramic handle on right

    # Pink Rosewater Soap Bar in tiny dish on right corner of washstand (x=21..24, y=15..16)
    c.hline(21, 24, 16, cw[4])
    c.hline(22, 23, 15, pk[4])

    c.shadow_under(5, 26, 29, 29, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(13, 6, wh[6])
    c.px_if_opaque(13, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-inn-chk (2x2 = 32x32, formClass B)
# Weathered rope-handled sailor sea chest decorated with brass corners and painted ship crest.
# ---------------------------------------------------------------------------
def make_inn_chk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    nv = R["navy"]
    cr = R["cream"]
    sw = R["straw"]
    st = R["stone"]
    wh = R["white"]

    # Classic Maritime Tumblehome (slightly wider at base so chest stays steady on rolling decks!)
    # 3/4 Flat Hinged Teak Lid (top plane y=9..15, x=6..25 -> x=5..26)
    c.poly([(7, 9), (24, 9), (26, 15), (5, 15)], fw[3])
    c.hline(7, 24, 9, cd[5])
    c.hline(6, 25, 12, fw[2])  # plank seam across lid
    c.hline(5, 26, 15, cd[5])
    # Brass strapping bands & L-corner brackets on 3/4 top lid
    for bx0, bx1 in ((7, 8), (23, 24)):
        c.line(bx0, 9, bx0 - 1, 15, yl[4])
    for cx0, cy0 in ((7, 9), (24, 9), (5, 15), (26, 15)):
        c.rect(cx0 - (1 if cx0 > 15 else 0), cy0, cx0 + (0 if cx0 > 15 else 1), cy0 + 1, yl[5])

    # Canted Teak Sea-Chest Front Body (y=16..27, flaring slightly from x=5..26 to x=4..27)
    c.poly([(5, 16), (26, 16), (27, 27), (4, 27)], wd[3])
    c.hline(5, 26, 16, dw[1])  # lid overhang shadow crease
    c.hline(4, 27, 27, dw[2])
    # Brass L-corners on front bottom corners
    c.rect(4, 25, 6, 27, yl[4])
    c.px(4, 27, yl[5])
    c.rect(25, 25, 27, 27, yl[3])
    c.px(27, 27, yl[4])

    # Knotted Braided Hemp Rope Becket Handles on Left (x=3..5) & Right (x=26..28), y=18..23
    c.vline(3, 19, 22, sw[4])
    c.px(4, 18, sw[5])
    c.px(4, 23, sw[3])
    c.vline(28, 19, 22, sw[3])
    c.px(27, 18, sw[4])
    c.px(27, 23, sw[2])

    # Ornate Brass Escutcheon Lockplate at Front-Center Lid Seam (x=14..17, y=15..18)
    c.rect(14, 15, 17, 18, yl[4])
    c.px(15, 16, dw[0])  # keyhole
    c.px(14, 15, yl[5])

    # Painted Maritime Ship/Anchor Crest Medallion on Sea-Chest Front Panel (x=11..20, y=19..25)
    c.ellipse(15.5, 22.5, 4.8, 3.0, nv[2])
    c.ellipse(15.5, 22.5, 3.8, 2.2, tl[3])
    # Tiny white-sailed clipper ship & gold hull painted inside medallion!
    c.hline(13, 18, 24, ch[5])   # tiny ship hull
    c.poly([(14, 23), (16, 20), (16, 23)], cr[6])  # main sail
    c.poly([(17, 23), (17, 21), (18, 23)], cr[5])  # jib sail

    c.shadow_under(4, 27, 28, 29, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(6, 15, wh[6])
    c.px_if_opaque(14, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-inn-rug (3x2 = 48x32, formClass B, decal=True)
# Flat braided natural hemp-and-teal oval seaside inn woven floor rug.
# STRICT RULE 3: decal=True -> flat walkable floor rug, NO harsh dark silhouette box or drop shadow!
# ---------------------------------------------------------------------------
def make_inn_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32, flat walkable braided floor rug (decal=True)
    sw = R["straw"]
    ea = R["earth"]
    ms = R["moss"]
    tl = R["teal"]
    ti = R["tile"]

    cx, cy = 23.5, 15.5
    rx_max, ry_max = 19.5, 11.2

    # Low-contrast concentric braided hemp & seagrass oval rug (gentle ΔL floor palette!)
    for y in range(4, 28):
        for x in range(4, 44):
            dx = (x - cx) / rx_max
            dy = (y - cy) / ry_max
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.0:
                continue

            # Subtle 2px braided herringbone rope texture along concentric rings
            braid = ((x + y) // 2) % 2 == 0
            sunlit = (dx + dy) < 0.15

            if r > 0.90:
                # Outer natural hemp binding cord (soft material edge, no harsh dark border)
                col = sw[3] if sunlit else sw[2]
            elif r > 0.74:
                # Braided seagrass muted-teal border band
                col = ms[4] if (braid and sunlit) else (ms[3] if braid else tl[2])
            elif r > 0.56:
                # Warm natural golden-hemp braided ring
                col = sw[4] if braid else ea[3]
            elif r > 0.40:
                # Nautical slate-blue & hemp accent stitch ring
                col = ti[4] if braid else sw[3]
            else:
                # Cozy central braided hemp & seagrass oval core
                col = sw[4] if (braid and sunlit) else (ea[4] if braid else ms[3])
            c.px(x, y, col)

    # Short knotted natural hemp fringe tufts at Left (x=2..4) & Right (x=43..45) ends of oval rug
    for fy in range(12, 20, 2):
        c.hline(2, 4, fy, sw[3])
        c.px(2, fy, sw[4])
        c.hline(43, 45, fy, sw[2])
        c.px(44, fy, sw[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-inn-bed", 2, 3, "Class B", make_inn_bed),
    ("pi-w03-inn-bnk", 3, 3, "Class B", make_inn_bnk),
    ("pi-w03-inn-tub", 2, 2, "Class B", make_inn_tub),
    ("pi-w03-inn-dsk", 3, 2, "Class B", make_inn_dsk),
    ("pi-w03-inn-med", 3, 2, "Class B", make_inn_med),
    ("pi-w03-inn-cab", 2, 3, "Class B", make_inn_cab),
    ("pi-w03-inn-wdr", 2, 3, "Class B", make_inn_wdr),
    ("pi-w03-inn-wsh", 2, 2, "Class B", make_inn_wsh),
    ("pi-w03-inn-chk", 2, 2, "Class B", make_inn_chk),
    ("pi-w03-inn-rug", 3, 2, "Class B (decal)", make_inn_rug),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (23, 19, 24, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b04 Harbor Inn, Sailor Quarters & Infirmary (4x QA | pirate-isles.json)",
        fill=(244, 238, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 36, 255),
            outline=(86, 74, 80, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 41, 50, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(59, 51, 61, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 71, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 71, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 110, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(44, 37, 46, 255), outline=(124, 108, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 238, 228, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 168, 255))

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
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi03_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
