#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b01.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b01
Title: 고딕 대성당 제단·장미창 성단·파이프 오르간·고해소 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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


def draw_pointed_arch(c: Canvas, cx: int, y_top: int, y_bot: int, half_w: int, fill_col: RGBA, rim_col: RGBA | None = None) -> None:
    arch_h = max(3, (y_bot - y_top) // 2)
    for y in range(y_top, y_bot + 1):
        if y < y_top + arch_h:
            t = (y - y_top) / max(1, arch_h)
            hw = int(round(half_w * math.sin(t * math.pi * 0.5)))
        else:
            hw = half_w
        c.hline(cx - hw, cx + hw, y, fill_col)
        if rim_col is not None:
            c.px(cx - hw, y, rim_col)
            c.px(cx + hw, y, rim_col)
    if rim_col is not None:
        c.px(cx, y_top, rim_col)


def draw_candle_flame(c: Canvas, x: int, y_tip: int, tall: bool = True) -> None:
    """Warm flickering taper flame drawn AFTER outline_silhouette."""
    org = R["orange"]
    wht = R["white"]
    c.px(x, y_tip, org[4])
    c.px(x, y_tip + 1, org[5])
    if tall:
        c.px(x, y_tip + 2, wht[6])
        c.px(x - 1, y_tip + 1, org[3])
        c.px(x + 1, y_tip + 1, org[4])
    else:
        c.px(x, y_tip + 1, wht[6])
        c.px(x, y_tip, org[5])


# ---------------------------------------------------------------------------
# 1. gm-w02-cth-alt (4x3 = 64x48, Class A)
# Monumental carved grey-stone cathedral high altar draped in crimson cloth with silver cross and candles.
# ---------------------------------------------------------------------------
def make_cth_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    cw = R["coolwhite"]
    sl = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Stepped predella base plinth (3/4 top + front riser)
    c.rect(3, 39, 60, 44, st[1])
    c.rect(4, 37, 59, 39, st[3])
    c.hline(4, 59, 37, st[5])
    c.hline(3, 60, 44, st[0])

    # Main carved altar block (front elevation y=25..38)
    c.rect(6, 24, 57, 37, st[2])
    c.vline(6, 24, 37, st[4])
    c.vline(7, 24, 37, st[3])
    c.vline(57, 24, 37, st[0])
    # Carved gothic trefoil niches on left & right stone flanks
    for nx in (12, 19, 44, 51):
        draw_pointed_arch(c, nx, 27, 35, 2, st[0], st[1])
        c.vline(nx - 2, 29, 35, st[3])
        c.px(nx, 28, st[4])
    # Stone pillar colonnettes
    for px in (9, 16, 23, 40, 47, 54):
        c.vline(px, 26, 36, st[4])

    # Thick overhanging mensa stone slab (top plane y=14..23, lip y=24..25)
    c.rect(4, 15, 59, 23, st[4])
    c.rect(5, 16, 58, 22, st[5])
    c.hline(4, 59, 15, st[6])
    c.vline(4, 15, 23, st[6])
    c.hline(4, 59, 23, st[3])
    c.hline(4, 59, 24, st[2])
    c.hline(4, 59, 25, st[0])
    # Subtle ashlar slab joints on mensa top
    for jx in (16, 47):
        c.vline(jx, 16, 22, st[4])

    # White linen altar fair-cloth runner across mensa top
    c.rect(8, 16, 55, 22, cw[4])
    c.hline(8, 55, 16, cw[5])
    c.hline(8, 55, 22, cw[3])
    # Linen overhang flaps at left & right ends
    c.rect(7, 17, 8, 28, cw[3])
    c.rect(55, 17, 56, 28, cw[2])

    # Plush crimson velvet antependium / frontal draped across center top & front
    c.rect(24, 15, 39, 23, rd[2])
    c.rect(25, 16, 38, 22, rd[3])
    c.hline(25, 38, 16, rd[4])
    # Front hanging crimson velvet drape (y=24..40)
    c.rect(24, 24, 39, 39, mp[2])
    for fx, col in ((25, mp[3]), (27, rd[2]), (29, mp[1]), (31, rd[2]), (34, mp[3]), (37, mp[1])):
        c.vline(fx, 25, 38, col)
    # Gold brocade border & embroidered cross on crimson frontal
    c.frame(24, 24, 39, 39, ch[5])
    c.hline(24, 39, 40, ch[6])
    for tx in range(25, 39, 2):
        c.px(tx, 41, ch[4])
    # Embroidered gold cross on frontal
    c.vline(31, 27, 36, ch[6])
    c.vline(32, 27, 36, ch[7])
    c.hline(28, 35, 30, ch[7])
    c.px(31, 30, wh[6])

    # Elevated stone gradine (retable shelf) at rear of mensa
    c.rect(10, 12, 53, 16, st[3])
    c.hline(10, 53, 12, st[5])
    c.hline(10, 53, 16, st[1])

    # Monumental Silver Crucifix in center (x=31..32, y=2..17)
    c.rect(28, 15, 35, 17, sl[3])
    c.hline(29, 34, 14, sl[5])
    c.vline(31, 2, 14, wh[5])
    c.vline(32, 2, 14, sl[4])
    c.hline(27, 36, 6, wh[5])
    c.hline(27, 36, 7, sl[4])
    # Trefoil tips & ruby jewel center on cross
    for tx, ty in ((31, 1), (26, 6), (37, 6)):
        c.px(tx, ty, wh[6])
    c.rect(31, 6, 32, 7, rd[3])
    c.px(31, 6, rd[5])

    # Four gilded candlesticks with white wax tapers (2 left, 2 right)
    candle_xs = (13, 19, 44, 50)
    for cx_pos in candle_xs:
        c.hline(cx_pos - 1, cx_pos + 1, 14, ch[4])
        c.px(cx_pos, 13, ch[6])
        c.px(cx_pos, 12, ch[5])
        c.vline(cx_pos, 8, 11, cw[5])
        c.px(cx_pos - 1, 11, ch[6])

    # Open illuminated missal book on brass stand (left-center) & silver chalice (right-center)
    c.rect(21, 18, 25, 21, rd[2])
    c.rect(22, 18, 24, 20, wh[5])
    c.px(23, 19, rd[3])
    # Silver chalice
    c.hline(39, 41, 21, sl[4])
    c.px(40, 20, sl[5])
    c.hline(39, 41, 18, wh[6])
    c.hline(39, 41, 19, sl[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 59, 45, 46, R["ink"][1])

    # Candle flames drawn AFTER outlining
    for cx_pos in candle_xs:
        draw_candle_flame(c, cx_pos, 5, tall=True)

    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-cth-org (5x5 = 80x80, Class A)
# Towering carved dark-oak cathedral pipe organ gleaming with ranks of silver and brass pipes.
# ---------------------------------------------------------------------------
def make_cth_org() -> Canvas:
    c = Canvas(5, 5)  # 80x80
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sl = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    rd = R["red"]
    ink = R["kuro"][0]

    # Monumental dark-oak plinth & lower panelled impost base (y=52..76)
    c.rect(4, 68, 75, 75, dw[2])
    c.hline(4, 75, 68, wd[4])
    c.rect(6, 50, 73, 68, dw[3])
    c.vline(6, 50, 74, wd[3])
    c.vline(73, 50, 74, dw[1])

    # Gothic recessed linenfold oak panels on left & right base wings
    for px0 in (9, 16, 58, 65):
        c.rect(px0, 53, px0 + 5, 66, dw[1])
        c.frame(px0, 53, px0 + 5, 66, wd[3])
        c.vline(px0 + 2, 55, 65, dw[3])
        c.px(px0 + 2, 54, wd[4])

    # 3/4 Top ledge of mid-case impost shelf (visible horizontal depth plane!)
    c.rect(4, 45, 75, 50, wd[3])
    c.hline(4, 75, 45, fw[3])
    c.hline(5, 74, 46, wd[4])
    c.hline(4, 75, 50, dw[1])

    # Upper dark-oak Gothic pipe case structure:
    # Central Great Tower (x=28..51, y=4..45), Left Tower (x=5..20, y=10..45), Right Tower (x=59..74, y=10..45)
    # Connecting pipe flats: Left Flat (x=20..28, y=18..45), Right Flat (x=51..59, y=18..45)
    c.rect(20, 18, 59, 45, dw[2])
    c.rect(5, 11, 20, 45, dw[2])
    c.rect(59, 11, 74, 45, dw[2])
    c.rect(28, 6, 51, 45, dw[2])

    # 3/4 visible top roof planes on connecting flats & side towers
    c.rect(20, 16, 28, 19, wd[4])
    c.hline(20, 28, 16, fw[4])
    c.rect(51, 16, 59, 19, wd[3])
    c.hline(51, 59, 16, fw[3])

    c.rect(4, 9, 21, 12, wd[4])
    c.hline(4, 21, 9, fw[4])
    c.rect(58, 9, 75, 12, wd[3])
    c.hline(58, 75, 9, fw[3])

    # Pointed gothic gables & spires crowning the 3 towers
    c.poly([(27, 8), (39.5, 1), (52, 8)], dw[3])
    c.line(27, 8, 39, 1, fw[4])
    c.line(40, 1, 52, 8, wd[2])
    c.vline(39, 1, 3, ch[7])
    c.vline(40, 1, 3, ch[5])

    # Side tower triangular pediments & brass finials
    c.poly([(5, 10), (12.5, 4), (20, 10)], dw[3])
    c.line(5, 10, 12, 4, fw[4])
    c.vline(12, 2, 5, ch[7])

    c.poly([(59, 10), (66.5, 4), (74, 10)], dw[3])
    c.line(59, 10, 66, 4, fw[3])
    c.vline(67, 2, 5, ch[6])

    # Helper to draw gleaming vertical organ pipes with dark conical mouths
    def draw_pipe_rank(x0: int, x1: int, y_top_edge: int, y_bot: int, mouth_y_base: int, brass: bool = False) -> None:
        c.rect(x0, y_top_edge, x1, y_bot, dw[0])
        span = max(1, x1 - x0)
        cx_mid = (x0 + x1) / 2.0
        idx = 0
        for px in range(x0, x1 + 1, 2):
            dist = abs(px + 0.5 - cx_mid) / max(1.0, span / 2.0)
            p_top = y_top_edge + int(round(dist * 5))
            m_y = mouth_y_base - int(round((1.0 - dist) * 3))
            if brass:
                hi, mid = ch[7], ch[5]
            else:
                hi = wh[6] if idx % 2 == 0 else sl[6]
                mid = sl[4] if idx % 2 == 0 else sl[3]
            c.vline(px, p_top, y_bot, hi)
            if px + 1 <= x1:
                c.vline(px + 1, p_top, y_bot, mid)
            # Dark pipe mouth & conical foot shadow
            c.px(px, m_y, dw[0])
            if px + 1 <= x1:
                c.px(px + 1, m_y, dw[0])
            c.px(px, p_top, dw[1])
            idx += 1
        # Carved gilded gothic tracery pipe-shade across top of bay
        c.hline(x0, x1, y_top_edge, ch[5])
        for tx in range(x0 + 1, x1, 3):
            c.px(tx, y_top_edge + 1, ch[6])
            c.px(tx, y_top_edge + 2, wd[4])

    # Left Tower Silver Pipes
    draw_pipe_rank(7, 18, 13, 44, 38, brass=False)
    # Right Tower Silver Pipes
    draw_pipe_rank(61, 72, 13, 44, 38, brass=False)
    # Left & Right Connecting Flats (gilded brass trompette pipes!)
    draw_pipe_rank(21, 27, 20, 44, 39, brass=True)
    draw_pipe_rank(52, 58, 20, 44, 39, brass=True)
    # Central Great Tower Monumental Silver Principal Pipes
    draw_pipe_rank(30, 49, 9, 44, 36, brass=False)

    # Vertical carved oak mullions framing the 5 bays
    for mx in (5, 19, 20, 28, 29, 50, 51, 59, 60, 74):
        c.vline(mx, 11 if (mx < 25 or mx > 54) else 8, 45, wd[3] if mx % 2 == 1 else dw[1])

    # Projecting 3/4 Organ Console & Triple-Manual Keydesk in front center (x=23..56, y=50..77)
    c.rect(23, 50, 56, 74, dw[2])
    c.rect(23, 49, 56, 52, wd[4])  # Console top hood plane
    c.hline(23, 56, 49, fw[4])
    # Crimson silk music rack & ivory sheet music
    c.rect(32, 51, 47, 56, rd[2])
    c.rect(34, 52, 45, 55, wh[5])
    c.hline(35, 44, 53, sl[3])
    c.hline(35, 43, 54, sl[3])
    # Brass draw-stop jambs flanking manuals
    for sy in (55, 57, 59, 61):
        for sx in (26, 29, 50, 53):
            c.px(sx, sy, wh[6])
            c.px(sx, sy + 1, ch[5])
    # Three stepped ivory-and-ebony keyboard manuals (3/4 horizontal depth!)
    for ky in (57, 60, 63):
        c.hline(31, 48, ky, wh[6])
        c.hline(31, 48, ky + 1, cw_col := R["coolwhite"][4])
        for bx in range(32, 48, 2):
            if bx % 6 != 0:
                c.px(bx, ky, dw[0])
    # Radial concave wooden pedalboard at floor level (x=27..52, y=71..76)
    c.rect(26, 70, 53, 76, dw[1])
    for px in range(28, 52, 2):
        c.vline(px, 71, 75, ch[6] if px % 4 == 0 else wd[4])
    # Carved organ bench pulled slightly back-front (3/4 top seat plane!)
    c.rect(29, 73, 50, 76, wd[4])
    c.hline(29, 50, 73, fw[4])
    c.vline(30, 75, 78, dw[2])
    c.vline(49, 75, 78, dw[1])

    c.outline_silhouette(ink)
    c.shadow_under(5, 74, 77, 78, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-cth-cnf (3x4 = 48x64, Class A)
# Dark carved-oak gothic confessional booth with crimson privacy curtain and latticed grille.
# ---------------------------------------------------------------------------
def make_cth_cnf() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Stepped oak floor plinth (3/4 ledge + riser)
    c.rect(3, 55, 44, 60, dw[2])
    c.hline(3, 44, 55, wd[4])
    c.hline(4, 43, 56, wd[3])

    # Main 3-bay oak booth body (x=4..43, y=17..55)
    c.rect(4, 17, 43, 55, dw[2])
    c.vline(4, 17, 55, wd[4])
    c.vline(5, 17, 55, wd[3])
    c.vline(43, 17, 55, dw[0])

    # 3/4 Top roof plane of side compartments + central gable spire
    c.rect(3, 12, 44, 17, wd[3])
    c.hline(3, 44, 12, fw[4])
    c.hline(4, 43, 13, wd[4])
    c.hline(3, 44, 17, dw[0])
    # Side roof finials
    for fx in (5, 42):
        c.vline(fx, 8, 12, wd[4])
        c.px(fx, 7, ch[6])

    # Central pointed gothic gable & brass cross finial (x=15..32, y=2..17)
    c.poly([(15, 17), (23.5, 5), (32, 17)], dw[3])
    c.line(15, 17, 23, 5, fw[4])
    c.line(24, 5, 32, 17, wd[2])
    # Carved trefoil rose medallion inside central gable
    c.ellipse(23.5, 12.5, 2.5, 2.5, dw[1])
    c.px(23, 12, ch[6])
    c.px(24, 12, ch[5])
    # Gable cross finial
    c.vline(23, 1, 5, ch[7])
    c.vline(24, 2, 5, ch[5])
    c.hline(21, 26, 3, ch[7])

    # Vertical gothic pilasters separating the 3 bays (x=16, x=31)
    for px in (16, 31):
        c.vline(px, 17, 55, wd[4])
        c.vline(px + 1, 17, 55, dw[1])

    # Central Priest Bay: pointed arch opening with brass curtain rod & crimson velvet curtain
    draw_pointed_arch(c, 24, 20, 54, 6, dw[0], wd[4])
    c.hline(18, 30, 25, ch[6])  # Brass curtain rod & rings
    for rx in range(19, 30, 2):
        c.px(rx, 25, ch[7])
    # Rich pleated crimson privacy curtain (y=26..51, dark gap below showing floor)
    c.rect(19, 26, 29, 51, mp[2])
    for fx, col in ((19, rd[3]), (20, rd[2]), (21, mp[1]), (23, rd[3]), (24, mp[3]), (25, mp[1]), (27, rd[2]), (29, mp[0])):
        c.vline(fx, 26, 51, col)
    c.hline(19, 29, 51, ch[5])  # Gold hem trim

    # Left & Right Penitent Bays: pointed-arch brass diamond lattice grilles + lower carved panels
    for bx in (10, 37):
        draw_pointed_arch(c, bx, 22, 37, 4, dw[0], wd[3])
        # Brass lattice grille bars inside window
        for gy in range(25, 37, 2):
            c.hline(bx - 3, bx + 3, gy, ch[5])
        for gx in (bx - 2, bx, bx + 2):
            c.vline(gx, 24, 36, ch[6])
        # Window sill ledge
        c.hline(bx - 4, bx + 4, 38, fw[3])
        # Lower carved oak panel
        c.rect(bx - 4, 41, bx + 4, 52, dw[1])
        c.frame(bx - 4, 41, bx + 4, 52, wd[3])
        c.vline(bx, 43, 50, wd[3])
        c.hline(bx - 2, bx + 2, 46, wd[3])

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 61, 62, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-cth-ros (4x5 = 64x80, Class A)
# Grand pointed-arch cathedral rose-window backdrop radiating deep ruby and sapphire light.
# ---------------------------------------------------------------------------
def make_cth_ros() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    st = R["stone"]
    fl = R["flagstone"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    org = R["orange"]
    wh = R["white"]
    ink = R["kuro"][0]

    # Massive stone sanctuary wall & flanked stepped gothic buttresses
    c.rect(4, 68, 59, 76, st[1])
    c.hline(4, 59, 68, st[4])

    # Main pointed gothic stone arch wall (cx=31.5, y=3..68, half_w=24)
    draw_pointed_arch(c, 31, 3, 68, 24, st[2], st[5])
    draw_pointed_arch(c, 32, 3, 68, 24, st[2], st[4])
    # Inner chamfered arch moulding
    draw_pointed_arch(c, 31, 7, 67, 20, st[1], st[3])

    # Left & Right stepped Gothic buttress piers (3/4 top weathered caps!)
    for bx0, side in ((4, -1), (53, 1)):
        c.rect(bx0, 22, bx0 + 6, 75, st[2])
        c.vline(bx0, 22, 75, st[4] if side < 0 else st[3])
        c.vline(bx0 + 6, 22, 75, st[1] if side < 0 else st[0])
        # Buttress 3/4 sloped coping caps at y=20..23 and y=44..47
        c.rect(bx0 - 1, 19, bx0 + 7, 22, st[5])
        c.hline(bx0 - 1, 19 + 0 if False else bx0 + 7, 19, st[6])
        c.rect(bx0 - 1, 44, bx0 + 7, 46, st[4])
        c.hline(bx0 - 1, bx0 + 7, 44, st[5])
        # Pinnacle spire atop each buttress
        c.poly([(bx0 + 1, 19), (bx0 + 3, 9), (bx0 + 5, 19)], st[4])
        c.px(bx0 + 3, 8, st[6])

    # Crown cross finial atop main stone gable
    c.vline(31, 1, 4, st[6])
    c.vline(32, 1, 4, st[4])
    c.hline(29, 34, 2, st[6])

    # Grand Circular Rose Window (cx=31.5, cy=28.5, radius=16)
    rcx, rcy = 31.5, 28.5
    c.ellipse(rcx, rcy, 16.5, 16.5, fl[0])
    # Glowing stained glass radial sectors (alternating ruby, sapphire, cyan, gold)
    for y in range(13, 45):
        for x in range(15, 49):
            dx = x - rcx
            dy = y - rcy
            dist = math.hypot(dx, dy)
            if dist <= 15.2:
                ang = (math.atan2(dy, dx) + math.pi) / (2.0 * math.pi)
                sector = int(ang * 12) % 12
                if dist < 3.5:
                    col = org[5] if dist < 1.8 else rd[4]
                elif dist < 8.5:
                    col = rd[3] if sector % 2 == 0 else bl[3]
                    if dist > 7.3:
                        col = fl[0]  # Inner stone ring
                else:
                    if sector % 3 == 0:
                        col = rd[4] if dist < 12.5 else mp[2]
                    elif sector % 3 == 1:
                        col = bl[4] if dist < 12.5 else nv[2]
                    else:
                        col = gl[5] if dist < 12.5 else rd[2]
                c.px(x, y, col)

    # Dark stone wheel spokes & outer quatrefoil tracery ring
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        x1 = int(round(rcx + 3.5 * math.cos(ang)))
        y1 = int(round(rcy + 3.5 * math.sin(ang)))
        x2 = int(round(rcx + 15.0 * math.cos(ang)))
        y2 = int(round(rcy + 15.0 * math.sin(ang)))
        c.line(x1, y1, x2, y2, fl[1])
    c.ellipse_ring(rcx, rcy, 16.0, 16.0, st[4], steps=120)
    c.ellipse_ring(rcx, rcy, 15.0, 15.0, fl[0], steps=120)
    c.px(31, 28, wh[6])
    c.px(32, 28, org[5])

    # Three pointed Gothic Lancet Windows below the Rose Window (y=47..66)
    lancets = ((19, bl, gl), (31, rd, org), (44, bl, gl))
    for lx, pal_a, pal_b in lancets:
        draw_pointed_arch(c, lx, 47, 66, 4, fl[0], st[4])
        for ly in range(49, 66):
            hw = 3 if ly >= 53 else max(1, (ly - 48))
            for xx in range(lx - hw + 1, lx + hw):
                diamond = ((xx + ly) % 4 == 0)
                if diamond:
                    c.px(xx, ly, pal_b[5])
                else:
                    c.px(xx, ly, pal_a[4] if ly < 57 else pal_a[2])
            # Lead came muntin bars
            if ly in (54, 59, 63):
                c.hline(lx - hw + 1, lx + hw - 1, ly, fl[0])
        c.vline(lx, 49, 65, fl[0])

    # 3/4 Carved stone chancel sill shelf catching colored stained-glass reflections!
    c.rect(11, 67, 52, 70, st[4])
    c.hline(11, 52, 67, st[5])
    # Ruby & sapphire light pools on horizontal stone sill
    c.hline(16, 22, 68, bl[4])
    c.hline(28, 35, 68, rd[4])
    c.hline(41, 47, 68, bl[4])

    c.outline_silhouette(ink)
    c.shadow_under(4, 59, 77, 78, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-cth-scr (4x3 = 64x48, Class A)
# Ornate wrought-iron and stone gothic choir rood screen topped with pointed finials.
# ---------------------------------------------------------------------------
def make_cth_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ink = kr[0]

    # Left & Right carved limestone dwarf-wall parapets (central gateway open x=26..37)
    for wx0, wx1 in ((3, 25), (38, 60)):
        # 3/4 stone coping top plane (y=30..33)
        c.rect(wx0, 30, wx1, 33, st[4])
        c.hline(wx0, wx1, 30, st[6])
        c.hline(wx0, wx1, 33, st[2])
        # Front stone elevation with recessed quatrefoils (y=34..43)
        c.rect(wx0 + 1, 34, wx1 - 1, 43, st[2])
        c.hline(wx0, wx1, 43, st[1])
        c.hline(wx0, wx1, 44, st[0])
        for qx in range(wx0 + 4, wx1 - 3, 6):
            c.rect(qx - 1, 36, qx + 2, 40, st[0])
            c.px(qx, 36, st[4])
            c.px(qx + 1, 40, st[3])

    # Central stone threshold step (3/4 floor slab between gateway piers)
    c.rect(25, 40, 38, 44, st[3])
    c.hline(25, 38, 40, st[5])

    # Stone end piers & central gate piers
    for px0 in (2, 23, 38, 59):
        c.rect(px0, 12, px0 + 2, 44, st[3])
        c.vline(px0, 12, 44, st[5])
        c.vline(px0 + 2, 12, 44, st[1])
        c.rect(px0 - 1, 10, px0 + 3, 12, st[5])
        c.px(px0 + 1, 8, st[6])
        c.px(px0 + 1, 9, st[4])

    # Wrought-iron gothic screen bars & pointed tracery arches
    # Top iron cornice beam (y=13..15)
    c.rect(4, 13, 59, 15, kr[2])
    c.hline(4, 59, 13, sl[5])
    # Pointed wrought-iron spear finials along top beam
    for fx in range(6, 59, 4):
        c.vline(fx, 9, 12, kr[3])
        c.px(fx, 8, sl[6])
        c.px(fx - 1, 10, kr[2])
        c.px(fx + 1, 10, kr[2])

    # Left & Right iron grille bays (y=16..29)
    for bx in range(7, 23, 3):
        c.vline(bx, 16, 29, kr[2])
        c.vline(bx, 17, 24, sl[4])
    for bx in range(42, 58, 3):
        c.vline(bx, 16, 29, kr[2])
        c.vline(bx, 17, 24, sl[4])
    # Gothic iron arches under cornice
    for ax in (9, 15, 20, 44, 50, 55):
        c.px(ax - 1, 17, sl[4])
        c.px(ax + 1, 17, sl[4])
        c.px(ax, 16, sl[5])

    # Central double wrought-iron choir gates (x=26..37, y=15..40)
    c.hline(26, 37, 26, kr[3])
    c.hline(26, 37, 38, kr[2])
    for gx in (27, 29, 31, 32, 34, 36):
        c.vline(gx, 16, 39, kr[2])
        if gx in (29, 34):
            c.vline(gx, 18, 34, sl[4])
    # Brass lock plate in center of double gates
    c.rect(30, 26, 33, 29, ch[5])
    c.px(31, 27, ch[7])

    # Elevated gilded Rood Cross crowning center of screen (x=31..32, y=2..13)
    c.vline(31, 2, 13, ch[7])
    c.vline(32, 2, 13, ch[5])
    c.hline(28, 35, 5, ch[7])
    c.px(31, 5, R["white"][6])

    c.outline_silhouette(ink)
    c.shadow_under(3, 60, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-cth-thn (2x4 = 32x64, Class A)
# High-spired carved mahogany bishop's cathedra throne padded in deep crimson silk.
# ---------------------------------------------------------------------------
def make_cth_thn() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Stepped mahogany & stone dais platform (3/4 top + front step)
    c.rect(4, 54, 27, 59, dw[2])
    c.rect(5, 51, 26, 54, wd[3])
    c.hline(5, 26, 51, fw[4])
    # Crimson carpet runner over dais step
    c.rect(10, 51, 21, 59, mp[2])
    c.hline(10, 21, 51, rd[3])
    c.vline(10, 51, 59, ch[5])
    c.vline(21, 51, 59, ch[5])

    # Tall carved mahogany Gothic backrest & canopy frame (x=6..25, y=14..51)
    c.rect(6, 15, 25, 51, dw[2])
    # Soaring pointed Gothic spire canopy (y=2..16)
    c.poly([(6, 16), (15.5, 3), (25, 16)], dw[3])
    c.line(6, 16, 15, 3, fw[4])
    c.line(16, 3, 25, 16, wd[2])
    # Side crocketed pinnacles
    for px in (6, 25):
        c.vline(px, 8, 51, wd[4] if px == 6 else dw[1])
        c.px(px, 7, ch[7])
    # Spire cross finial & carved gothic canopy tracery
    c.vline(15, 1, 4, ch[7])
    c.hline(14, 17, 2, ch[6])
    c.ellipse(15.5, 11.5, 2.5, 2.5, dw[1])
    c.px(15, 11, ch[6])

    # Deep crimson silk tufted backrest cushion (x=9..22, y=19..40)
    c.rect(9, 19, 22, 40, mp[2])
    c.frame(9, 19, 22, 40, ch[5])
    for ty in (24, 29, 34):
        for tx in (12, 16, 19):
            c.px(tx, ty, mp[0])
            c.px(tx - 1, ty - 1, rd[4])
    # Embroidered gold Bishop's Mitre / Cross crest near top of backrest
    c.vline(15, 21, 26, ch[7])
    c.hline(13, 17, 23, ch[7])

    # 3/4 Plush crimson seat cushion (visible horizontal top plane y=39..44 + front lip y=45..46)
    c.rect(8, 39, 23, 44, rd[3])
    c.hline(8, 23, 39, rd[4])
    c.hline(8, 23, 45, mp[1])
    c.hline(8, 23, 46, ch[5])

    # Carved mahogany 3/4 armrests (left x=6..9, right x=22..25, y=35..51)
    for ax0, hi in ((6, True), (22, False)):
        c.rect(ax0, 35, ax0 + 3, 38, fw[4] if hi else wd[4])  # Top arm plane
        c.rect(ax0, 39, ax0 + 3, 51, wd[3] if hi else dw[2])  # Front arm post
        c.px(ax0 + 1, 37, ch[6])  # Gilded scroll knuckle

    # Recessed dark-oak throne skirt under seat
    c.rect(10, 47, 21, 51, dw[1])
    c.hline(11, 20, 48, wd[3])

    c.outline_silhouette(ink)
    c.shadow_under(5, 26, 60, 61, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-cth-rlq (2x3 = 32x48, Class A)
# Pointed gothic limestone tabernacle housing a glowing gilded bone reliquary casket.
# ---------------------------------------------------------------------------
def make_cth_rlq() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cw = R["cream"]
    ch = R["cha"]
    org = R["orange"]
    rd = R["red"]
    ink = R["kuro"][0]

    # Stepped octagonal limestone pedestal base (y=31..43)
    c.rect(6, 40, 25, 43, st[2])
    c.hline(6, 25, 40, st[5])
    c.rect(9, 32, 22, 40, st[3])
    c.vline(9, 32, 40, st[5])
    c.vline(22, 32, 40, st[1])
    # Moulded 3/4 stone shelf capital supporting the tabernacle (y=28..32)
    c.rect(5, 28, 26, 31, st[4])
    c.hline(5, 26, 28, st[6])
    c.hline(5, 26, 31, st[1])

    # Gothic Limestone Tabernacle Shrine housing (x=6..25, y=11..28)
    c.rect(6, 12, 25, 28, st[3])
    c.vline(6, 12, 28, st[5])
    c.vline(7, 12, 28, st[4])
    c.vline(25, 12, 28, st[1])

    # 3/4 Sloped Gothic gable roof & crocketed spire (y=2..13)
    c.poly([(5, 13), (15.5, 3), (26, 13)], st[4])
    c.line(5, 13, 15, 3, st[6])
    c.line(16, 3, 26, 13, st[2])
    # Crockets along gable slopes & gilded spire cross
    for cy_pos, dx in ((6, 4), (9, 7)):
        c.px(15 - dx, cy_pos, st[6])
        c.px(16 + dx, cy_pos, st[3])
    c.vline(15, 1, 3, ch[7])
    c.hline(14, 16, 2, ch[6])

    # Deep pointed-arch sanctuary niche (x=9..22, y=14..27)
    draw_pointed_arch(c, 15, 13, 27, 6, st[0], st[5])
    draw_pointed_arch(c, 16, 13, 27, 6, st[0], st[2])

    # Glowing Gilded Reliquary Casket & sacred bleached bone/skull relic inside niche
    c.rect(11, 21, 20, 27, ch[5])
    c.rect(11, 19, 20, 21, ch[7])  # 3/4 lid top plane of golden casket
    c.hline(12, 19, 23, rd[3])  # Ruby cabochon inlay band
    c.px(13, 23, rd[5])
    c.px(18, 23, rd[5])
    # Sacred ivory skull/bone relic resting under crystal dome
    c.rect(14, 16, 17, 19, cw[5])
    c.px(14, 18, st[0])
    c.px(17, 18, st[0])
    c.px(15, 16, R["white"][6])

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 44, 45, R["ink"][1])

    # Warm golden halo glints inside tabernacle AFTER outline
    c.px(12, 16, org[5])
    c.px(19, 16, org[4])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-cth-bpt (2x2 = 32x32, Class B)
# Carved octagonal gothic stone baptismal font brimming with shimmering silver holy water.
# ---------------------------------------------------------------------------
def make_cth_bpt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    gl = R["glass"]
    wh = R["white"]
    ink = R["kuro"][0]

    # Stepped octagonal plinth base (y=24..28)
    c.chamfer_rect(6, 24, 25, 28, 2, st[2])
    c.hline(8, 23, 24, st[4])

    # Fluted stone stem (y=19..24)
    c.rect(10, 19, 21, 24, st[3])
    c.vline(11, 19, 24, st[5])
    c.vline(15, 19, 24, st[4])
    c.vline(20, 19, 24, st[1])

    # Front elevation of octagonal carved basin bowl (y=12..20)
    # Three visible octagonal facets: left (x=5..10), center (x=11..20), right (x=21..26)
    c.chamfer_rect(5, 11, 26, 19, 3, st[3])
    c.rect(6, 13, 10, 18, st[4])   # Top-left lit facet
    c.rect(11, 14, 20, 19, st[3])  # Center front facet
    c.rect(21, 13, 25, 18, st[1])  # Right shaded facet
    # Carved gothic quatrefoils on facets
    c.rect(14, 15, 17, 18, st[1])
    c.px(15, 15, st[5])
    c.px(8, 15, st[2])
    c.px(23, 15, st[0])

    # Wide 3/4 Octagonal Stone Rim Top Plane (x=4..27, y=3..14)
    c.chamfer_rect(4, 3, 27, 14, 4, st[5])
    c.hline(8, 23, 3, st[6])
    c.hline(8, 23, 14, st[2])

    # Deep octagonal basin interior & brimming shimmering silver-cyan Holy Water
    c.chamfer_rect(7, 5, 24, 12, 3, st[1])
    c.chamfer_rect(7, 6, 24, 12, 3, gl[4])
    c.chamfer_rect(9, 7, 22, 11, 2, gl[5])
    # Shimmering silver water ripples & reflected cross gleam
    c.hline(11, 19, 8, gl[6])
    c.hline(13, 17, 9, wh[6])
    c.vline(15, 7, 11, wh[6])
    c.px(10, 10, gl[6])
    c.px(21, 7, gl[3])

    c.outline_silhouette(ink)
    c.shadow_under(7, 24, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-cth-inc (2x3 = 32x48, Class A)
# Tall wrought-iron sanctuary stand suspending a smoking silver thurible censer.
# ---------------------------------------------------------------------------
def make_cth_inc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    org = R["orange"]
    ink = kr[0]

    # Wrought-iron tripod legs at base (3/4 spread footprint y=38..44)
    c.line(11, 36, 5, 43, kr[2])
    c.line(11, 37, 6, 43, sl[4])
    c.line(11, 36, 17, 44, kr[2])
    c.line(11, 36, 15, 40, kr[3])
    c.px(5, 44, kr[3])
    c.px(17, 44, kr[3])

    # Tall forged-iron vertical shaft (x=10..11, y=5..38) with gothic collars
    c.vline(10, 5, 38, sl[4])
    c.vline(11, 5, 38, kr[2])
    for ky in (14, 25, 35):
        c.hline(9, 12, ky, sl[5])
    c.px(10, 3, sl[6])
    c.px(10, 4, kr[3])

    # Ornate scrolled wrought-iron crane arm extending right (x=11..22, y=5..12)
    c.hline(11, 21, 6, sl[5])
    c.hline(11, 22, 7, kr[2])
    c.line(12, 12, 18, 7, kr[3])
    c.px(14, 9, sl[4])
    c.px(22, 8, sl[5])  # Hook tip

    # Three fine silver suspension chains (from hook x=21,y=9 down to censer x=17..25,y=25)
    c.vline(21, 9, 15, sl[5])
    c.px(21, 12, wh[6])
    c.line(21, 15, 18, 25, sl[4])
    c.line(21, 15, 21, 24, wh[5])
    c.line(21, 15, 24, 25, sl[3])

    # Pierced Gothic Silver Thurible Censer (cx=21, y=23..35)
    # Conical pierced lid (y=23..27)
    c.poly([(17, 27), (21, 22), (25, 27)], sl[4])
    c.line(17, 27, 21, 22, wh[5])
    # Bowl body & foot (y=28..35)
    c.chamfer_rect(16, 28, 26, 33, 2, sl[4])
    c.hline(16, 26, 28, wh[6])
    c.vline(17, 29, 32, wh[5])
    c.hline(19, 23, 34, sl[3])
    c.hline(18, 24, 35, sl[5])

    c.outline_silhouette(ink)
    c.shadow_under(5, 24, 45, 46, R["ink"][1])

    # Glowing ember slots & curling pale incense smoke wisps AFTER outlining!
    for ex in (19, 21, 23):
        c.px(ex, 27, org[5] if ex == 21 else org[3])
    smoke_pts = [
        (24, 22, cw[5]), (25, 20, cw[4]), (24, 18, cw[5]),
        (23, 16, cw[3]), (25, 14, cw[4]), (26, 12, cw[2]),
        (25, 10, cw[3]), (27, 8, cw[2]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-cth-bnr (2x4 = 32x64, Class A, hang=True)
# Long crimson-and-silver cathedral pillar banner bearing a gothic trefoil cross.
# ---------------------------------------------------------------------------
def make_cth_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    ink = kr[0]

    # Wall/pillar mounting iron bracket & horizontal crossbar with spear finials (hang=True, top-anchored)
    c.rect(14, 2, 17, 5, kr[3])
    c.px(15, 2, sl[5])
    c.hline(4, 27, 5, sl[5])
    c.hline(4, 27, 6, kr[2])
    # Spear/fleur finials on crossbar ends
    for fx in (3, 28):
        c.px(fx, 5, wh[6])
        c.px(fx, 6, sl[4])
    c.px(2, 5, sl[5])
    c.px(29, 5, sl[5])

    # Silver suspension loops connecting rod to banner top
    for lx in (8, 12, 16, 19, 23):
        c.vline(lx, 6, 8, wh[5])

    # Long crimson velvet banner cloth (x=6..25, y=8..58) with 3-point swallowtail bottom
    for y in range(8, 59):
        for x in range(6, 26):
            # Swallowtail cut below y=50: three pointed pendants at x=8, x=15..16, x=23
            if y > 50:
                dy = y - 50
                d_left = abs(x - 8)
                d_mid = min(abs(x - 15), abs(x - 16))
                d_right = abs(x - 23)
                min_d = min(d_left, d_mid, d_right)
                if dy > (8 - min_d * 2):
                    continue
            # Vertical cylindrical fold shading across velvet fabric
            if x in (6, 25) or y == 8:
                col = sl[5]  # Outer antique silver trim
            elif x in (7, 24):
                col = sl[3]
            elif x < 11:
                col = rd[3] if x < 9 else rd[2]
            elif x < 15:
                col = mp[2] if x == 12 else rd[2]
            elif x < 20:
                col = rd[3] if x in (16, 17) else mp[2]
            else:
                col = mp[1] if x > 21 else mp[2]
            c.px(x, y, col)

    # Inner silver brocade border line
    c.vline(8, 10, 49, sl[5])
    c.vline(23, 10, 49, sl[4])
    c.hline(8, 23, 10, sl[5])

    # Large Gothic Silver-and-Gold Trefoil Cross emblazoned in center (cx=15..16, y=16..42)
    c.rect(15, 16, 16, 41, wh[5])
    c.vline(16, 16, 41, sl[4])
    c.rect(10, 24, 21, 25, wh[5])
    c.hline(10, 21, 25, sl[4])
    # Trefoil buds at the 4 cross extremities
    # Top bud
    c.hline(14, 17, 15, wh[6])
    c.hline(15, 16, 14, wh[6])
    # Bottom bud
    c.hline(14, 17, 42, sl[5])
    c.hline(15, 16, 43, wh[5])
    # Left & Right buds
    c.vline(9, 23, 26, wh[6])
    c.px(8, 24, wh[6])
    c.vline(22, 23, 26, sl[5])
    c.px(23, 24, sl[5])
    # Gold diamond halo & ruby heart at intersection of cross
    c.frame(14, 23, 17, 26, ch[7])
    c.rect(15, 24, 16, 25, rd[4])
    c.px(15, 24, rd[5])

    # Silver fringe & tassels at the 3 pendant tips (no ground shadow because hang=True!)
    for tx, ty in ((8, 58), (15, 59), (16, 59), (23, 58)):
        c.px(tx, ty, wh[6])
        c.px(tx, ty + 1, sl[4])

    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-cth-alt", 4, 3, "A", make_cth_alt),
    ("gm-w02-cth-org", 5, 5, "A", make_cth_org),
    ("gm-w02-cth-cnf", 3, 4, "A", make_cth_cnf),
    ("gm-w02-cth-ros", 4, 5, "A", make_cth_ros),
    ("gm-w02-cth-scr", 4, 3, "A", make_cth_scr),
    ("gm-w02-cth-thn", 2, 4, "A", make_cth_thn),
    ("gm-w02-cth-rlq", 2, 3, "A", make_cth_rlq),
    ("gm-w02-cth-bpt", 2, 2, "B", make_cth_bpt),
    ("gm-w02-cth-inc", 2, 3, "A", make_cth_inc),
    ("gm-w02-cth-bnr", 2, 4, "A (hang)", make_cth_bnr),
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
    cell_w, cell_h = 368, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM02 Gothic Manor - Batch gm02_b01 Cathedral Altar, Rose Window & Pipe Organ (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 45, 255),
            outline=(68, 78, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 116, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 44, 58, 255), outline=(110, 122, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(234, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(168, 180, 200, 255))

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

    verify_against_catalog("gm02_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
