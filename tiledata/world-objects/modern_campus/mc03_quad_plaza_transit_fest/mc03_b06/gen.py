#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b06.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b06
Title: 대학 축제·학원제 부스·가랜드·야외 무대·푸드트럭 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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


# ---------------------------------------------------------------------------
# 1. mc-w03-fst-tnt (4x3 = 64x48, Class C)
# White pop-up festival canopy tent strung with colorful pennants, folding counter, and club banner.
# ---------------------------------------------------------------------------
def make_fst_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    cr = R["cream"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Recessed rear telescopic aluminum poles & inner shadow backdrop (y=17..38)
    c.vline(9, 17, 38, st[3])
    c.vline(54, 17, 38, st[2])
    # Scissor-truss aluminum roof bars glimpsed under rear eave
    c.hline(9, 54, 19, st[2])

    # Hanging navy club banner suspended inside upper booth opening (x=17..46, y=19..25)
    c.rect(17, 19, 46, 25, nv[3])
    c.frame(17, 19, 46, 25, yl[4])
    # Crisp pixel festival club title blocks on banner
    for bx in (20, 25, 30, 35, 40):
        c.rect(bx, 21, bx + 3, 23, wh[6])
    c.px(21, 22, rd[4])
    c.px(41, 22, yl[5])

    # Folding serving counter table across front of booth (x=8..55, y=29..42)
    # 3/4 Table top surface (5px deep: y=29..33)
    c.rect(8, 29, 55, 33, cr[5])
    c.hline(8, 55, 29, wh[6])
    c.hline(8, 55, 33, cr[3])
    # Pleated sky-blue cloth table skirt (y=34..42)
    c.rect(8, 34, 55, 42, bl[3])
    c.hline(8, 55, 34, bl[5])
    for px_f in range(11, 54, 4):
        c.vline(px_f, 35, 42, bl[2])
        c.vline(px_f + 1, 35, 41, bl[4])
    c.hline(8, 55, 42, nv[2])

    # Club props on counter top: blue cashbox, flyer stack, lemonade pitcher & paper cups
    c.rect(12, 27, 17, 31, rd[3])      # metal cash box
    c.hline(12, 17, 27, rd[4])
    c.px(14, 29, st[6])
    c.rect(22, 29, 27, 31, wh[6])      # stack of club flyers
    c.hline(23, 26, 30, bl[4])
    c.rect(36, 26, 39, 31, gl_col := R["glass"][5])  # drink dispenser jar
    c.rect(36, 28, 39, 31, yl[4])
    c.hline(36, 39, 26, rd[4])
    for cx_cup in (43, 47, 50):
        c.rect(cx_cup, 29, cx_cup + 1, 31, wh[6])
        c.px(cx_cup, 28, pk[4])

    # Front left & right telescopic aluminum tent legs + sandbag weights (x=5..6, x=57..58)
    c.rect(5, 18, 6, 43, st[5])
    c.vline(5, 18, 43, wh[5])
    c.rect(57, 18, 58, 43, st[4])
    c.vline(58, 18, 43, st[2])
    # Black weighted sandbags strapped to leg bases
    c.rect(4, 40, 7, 43, kr[2])
    c.hline(4, 7, 40, kr[4])
    c.rect(56, 40, 59, 43, kr[2])
    c.hline(56, 59, 40, kr[4])

    # 3/4 Pyramidal White Pop-Up Canopy Roof (x=3..60, y=3..18 -> 15px visible 3/4 roof!)
    # Base rectangle at eave (y=14, x=3..60), receding back edge (y=9, x=8..55), apex at (31.5, 3)
    # Back-left lit slope
    c.poly([(8, 9), (31, 3), (3, 14)], wh[6])
    # Front main slope (broadly lit)
    c.poly([(3, 14), (31.5, 3), (60, 14)], wh[5])
    # Right shaded slope
    c.poly([(32, 3), (55, 9), (60, 14)], cw[3])
    # Crisp canopy hip seam ridges & top finial cap
    c.line(3, 14, 31, 3, wh[6])
    c.line(60, 14, 32, 3, cw[2])
    c.rect(30, 2, 33, 4, bl[4])
    c.hline(31, 32, 2, wh[6])

    # Canopy front valance skirt (y=14..18) with blue trim & scalloped bottom hem
    c.rect(3, 14, 60, 17, wh[4])
    c.hline(3, 60, 14, wh[6])
    c.hline(3, 60, 16, bl[4])
    for sx in range(4, 59, 4):
        c.hline(sx, sx + 2, 18, wh[5])

    # Colorful triangular pennant garland strung under front valance (y=18..22)
    pennant_cols = [rd[4], yl[4], tl[4], pk[4], bl[4], yl[5]]
    for idx, gx in enumerate(range(7, 56, 5)):
        pcol = pennant_cols[idx % len(pennant_cols)]
        c.hline(gx, gx + 3, 19, pcol)
        c.hline(gx + 1, gx + 2, 20, pcol)
        c.px(gx + 1, 21, pcol)

    c.outline_silhouette(cw[0], 2, 1, 61, 44)
    c.shadow_under(6, 59, 43, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-fst-trk (5x3 = 80x48, Class C)
# Festive red-and-cream campus festival food truck with raised serving awning, menu board, and warm string lights.
# ---------------------------------------------------------------------------
def make_fst_trk() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    dw = R["darkwood"]
    sh = R["asphalt"][0]

    # Undercarriage shadow chassis bar (x=8..72, y=38..40)
    c.rect(9, 38, 71, 40, kr[1])

    # Main 3/4 Step-Van Food Truck Body facing right (x=4..75, y=8..39):
    # 1) Visible 3/4 Cream Roof Plane (y=8..14, x=5..60 -> 7px deep 3/4 roof!)
    c.chamfer_rect(5, 8, 60, 14, 2, cr[5])
    c.hline(7, 58, 8, cr[6])
    # Stainless rooftop kitchen exhaust hood & AC condenser unit (x=18..31, y=5..11)
    c.rect(18, 5, 31, 8, st[5])
    c.hline(18, 31, 5, wh[6])
    c.rect(18, 9, 31, 11, st[3])
    for vx in range(20, 30, 3):
        c.vline(vx, 9, 10, kr[2])
    # Rooftop skylight vent hatch (x=42..49, y=9..12)
    c.rect(42, 9, 49, 12, gl[4])
    c.frame(42, 9, 49, 12, st[5])

    # 2) Upper Cream Van Body & Right Cab Nose (y=14..28)
    c.rect(4, 14, 61, 28, cr[4])
    c.hline(4, 61, 14, cr[6])
    c.vline(4, 14, 28, cr[5])
    # Sloped right driver cab roof & nose (x=60..75, y=11..39)
    c.poly([(58, 10), (67, 10), (73, 21), (75, 25), (75, 39), (58, 39)], cr[4])
    c.hline(58, 66, 10, cr[6])

    # 3) Lower Festive Cherry-Red Skirt Panel (y=29..38, x=4..75)
    c.rect(4, 29, 75, 38, rd[3])
    c.hline(4, 74, 28, st[6])   # gleaming chrome waist molding
    c.hline(4, 74, 29, rd[4])   # top-lit red highlight
    c.hline(4, 74, 32, cr[5])   # retro cream pinstripe
    c.hline(4, 74, 38, rd[1])   # lower rocker shadow

    # Cab side door seam, panoramic windshield & cab window (x=60..73, y=14..25)
    c.frame(59, 14, 69, 36, cr[2])
    c.poly([(61, 15), (68, 15), (72, 22), (61, 22)], gl[2])
    c.line(63, 22, 67, 15, gl[5])
    c.line(64, 22, 68, 15, wh[6])
    # Windshield pillar & front glass wrap
    c.poly([(69, 15), (71, 15), (74, 22), (72, 22)], gl[4])
    c.px(66, 26, st[5])          # cab door handle
    c.rect(70, 20, 71, 23, kr[2])  # side mirror

    # Front bumper, chrome grille, amber turn blinker & rear taillight
    c.rect(73, 35, 76, 38, st[5])
    c.vline(75, 28, 33, st[4])
    c.rect(73, 27, 75, 29, wh[6])   # headlight
    c.px(73, 31, og[4])             # turn blinker
    c.rect(3, 31, 4, 35, rd[4])     # rear brake light
    c.rect(3, 36, 5, 38, st[4])     # rear chrome bumper

    # Chalkboard Menu Sign mounted left of serving window (x=6..12, y=18..27)
    c.rect(6, 18, 12, 27, kr[1])
    c.frame(6, 18, 12, 27, R["cedar"][4])
    c.hline(8, 10, 20, yl[4])  # burger bun icon
    c.hline(8, 10, 21, rd[4])
    c.hline(8, 10, 24, tl[5])  # price lines
    c.hline(8, 11, 25, wh[5])

    # Wide Open Kitchen Serving Window (x=15..52, y=17..27)
    c.rect(15, 17, 52, 27, dw[1])
    # Warm stainless interior back-splash, hood & menu monitors
    c.rect(17, 18, 50, 21, st[3])
    c.hline(17, 50, 18, st[2])
    # Condiment squeeze bottles (ketchup red, mustard yellow) & taco/burger plates on counter
    c.vline(19, 23, 26, rd[4])
    c.vline(21, 23, 26, yl[4])
    for px_p in (27, 35, 43):
        c.hline(px_p, px_p + 4, 26, wh[6])
        c.hline(px_p + 1, px_p + 3, 25, og[4])
        c.px(px_p + 2, 24, R["green"][4])
    # Fold-out stainless steel customer serving shelf (x=13..54, y=27..29)
    c.rect(13, 27, 54, 28, st[6])
    c.hline(13, 54, 29, st[3])

    # Raised Red-and-Cream Striped Serving Awning angled above window (x=13..54, y=11..16)
    c.line(15, 20, 14, 16, st[4])  # gas strut left
    c.line(52, 20, 53, 16, st[4])  # gas strut right
    for ax in range(13, 55):
        stripe_red = ((ax - 13) // 3) % 2 == 0
        c.vline(ax, 11, 15, rd[3] if stripe_red else cr[6])
        c.px(ax, 11, rd[4] if stripe_red else wh[6])
        c.px(ax, 16, rd[2] if stripe_red else cr[4])

    # Front & Rear Wheel Arches + Heavy Rubber Tires with Chrome Hubcaps (cx=20, cx=64, cy=40)
    for wcx in (20, 64):
        c.ellipse(wcx, 39.5, 6.2, 5.2, kr[0])
        c.ellipse(wcx, 40.0, 5.2, 4.6, kr[2])
        c.ellipse(wcx, 40.0, 3.0, 2.6, st[4])
        c.ellipse(wcx - 0.4, 39.6, 1.6, 1.4, st[6])
        c.px(wcx, 40, kr[2])

    c.outline_silhouette(kr[0], 2, 4, 77, 45)
    c.shadow_under(6, 76, 43, 46, sh)

    # Warm glowing festival string bulbs along raised awning edge drawn AFTER outline_silhouette!
    for bx in range(15, 54, 5):
        c.px(bx, 17, yl[5])
        c.px(bx, 16, wh[6])
        c.px(bx + 1, 17, og[4])
    # Bright rooftop sign letter glow & headlight glint
    c.px(74, 28, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-fst-stg (5x3 = 80x48, Class C)
# Raised wooden outdoor campus festival stage decked with front speakers, mic stand, and colorful backdrop banner.
# ---------------------------------------------------------------------------
def make_fst_stg() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    st = R["steel"]
    kr = R["kuro"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    nv = R["navy"]
    bl = R["blue"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # Aluminum Box-Truss Stage Portal (left tower x=6..9, right tower x=70..73, top span y=3..6)
    c.rect(6, 3, 9, 28, st[3])
    c.vline(6, 3, 28, st[6])
    c.rect(70, 3, 73, 28, st[3])
    c.vline(70, 3, 28, st[5])
    c.rect(6, 3, 73, 6, st[4])
    c.hline(6, 73, 3, st[6])
    # Criss-cross truss diagonal webbing
    for tx in range(8, 70, 4):
        c.line(tx, 4, tx + 2, 6, kr[2])
        c.line(tx + 2, 4, tx + 4, 6, st[6])
    for ty in range(7, 26, 4):
        c.line(7, ty, 9, ty + 2, kr[2])
        c.line(71, ty, 73, ty + 2, kr[2])

    # Vibrant Campus Festival Backdrop Banner (x=11..68, y=8..23)
    c.rect(11, 8, 68, 23, nv[1])
    c.frame(11, 8, 68, 23, nv[3])
    # Dynamic diagonal synth/pop festival color ribbons & stars on banner
    c.poly([(13, 22), (26, 9), (32, 9), (19, 22)], pk[3])
    c.poly([(48, 22), (60, 9), (66, 9), (54, 22)], tl[3])
    # Central festival emblem & bold pixel headline "FEST"
    c.rect(28, 11, 51, 17, nv[2])
    c.frame(28, 11, 51, 17, yl[4])
    for lx in (31, 36, 41, 46):
        c.rect(lx, 13, lx + 3, 15, wh[6])
    c.px(21, 13, yl[5])
    c.px(58, 14, pk[5])

    # Raised 3/4 Wooden Stage Deck Platform (x=4..75, y=24..36 -> 13px deep 3/4 deck!)
    c.rect(4, 24, 75, 36, cd[4])
    c.hline(4, 75, 24, cd[6])
    # Horizontal timber deck plank seams
    for py in (27, 30, 33):
        c.hline(5, 74, py, fw[2])
        c.hline(5, 74, py + 1, cd[5])
    c.hline(4, 75, 36, fw[4])  # stage front bullnose lip

    # Black pleated stage apron skirt (y=37..43, x=4..75) + central 2-step wooden stairs
    c.rect(4, 37, 75, 43, kr[1])
    for sx in range(8, 73, 5):
        c.vline(sx, 38, 43, kr[2])
    # Central front stage stairs (x=35..44, y=37..44)
    c.rect(35, 37, 44, 40, cd[4])
    c.hline(35, 44, 37, cd[6])
    c.hline(35, 44, 40, wd[2])
    c.rect(34, 41, 45, 44, cd[5])
    c.hline(34, 45, 41, cd[6])
    c.hline(34, 45, 44, wd[1])

    # Band Gear on 3/4 Stage Deck:
    # 1) Drum kit center-back (x=34..45, y=19..28)
    c.ellipse(39.5, 25.0, 3.2, 3.0, rd[3])   # crimson bass drum shell
    c.ellipse(39.5, 25.5, 2.2, 2.2, wh[6])   # white drumhead
    c.ellipse(35.0, 24.0, 2.2, 1.2, st[5])   # snare
    c.ellipse(44.0, 24.5, 2.4, 1.4, rd[4])   # floor tom
    # Golden brass crash & ride cymbals on stands
    c.vline(33, 19, 26, st[5])
    c.hline(31, 35, 19, yl[4])
    c.px(32, 19, yl[5])
    c.vline(46, 19, 26, st[5])
    c.hline(44, 48, 19, yl[4])
    c.px(45, 19, yl[5])

    # 2) Electric guitar on A-stand left-center (x=22..26, y=21..30)
    c.vline(24, 21, 26, cd[5])
    c.ellipse(24.0, 28.0, 2.2, 2.4, tl[4])
    c.px(24, 28, wh[6])

    # 3) Lead singer chrome microphone stand center-front (x=39, y=23..33)
    c.ellipse(39.0, 33.0, 2.0, 1.0, kr[2])
    c.vline(39, 24, 32, st[6])
    c.px(39, 23, wh[6])
    c.px(40, 23, kr[3])

    # 4) Angled floor monitor wedges along front stage edge (x=26..31, x=48..53, y=33..35)
    for wx in (26, 48):
        c.rect(wx, 33, wx + 5, 35, kr[2])
        c.hline(wx, wx + 5, 33, kr[4])

    # 5) Twin Heavy PA Speaker Stacks left & right (x=7..15 and x=64..72, y=19..35)
    for spx in (7, 64):
        c.rect(spx, 19, spx + 8, 35, kr[1])
        c.hline(spx, spx + 8, 19, kr[4])  # 3/4 speaker cabinet top plane
        c.hline(spx, spx + 8, 20, kr[3])
        c.frame(spx, 21, spx + 8, 35, kr[3])
        c.hline(spx, spx + 8, 28, kr[4])  # upper/subwoofer split
        # Speaker woofer cones
        c.ellipse(spx + 4, 24.5, 2.3, 2.0, kr[2])
        c.px(spx + 4, 24, st[5])
        c.ellipse(spx + 4, 31.5, 2.5, 2.2, kr[2])
        c.px(spx + 4, 31, st[5])

    # Spotlight cans mounted under top truss bar (drawn before outline, lenses after)
    spot_xs = [(17, gl[6]), (29, pk[5]), (50, yl[5]), (62, gl[6])]
    for lx, _gcol in spot_xs:
        c.rect(lx, 6, lx + 2, 8, kr[2])

    c.outline_silhouette(kr[0], 2, 2, 77, 45)
    c.shadow_under(5, 76, 44, 46, sh)

    # Glowing stage spotlight lenses & power LEDs drawn AFTER outline_silhouette
    for lx, gcol in spot_xs:
        c.hline(lx, lx + 2, 8, gcol)
        c.px(lx + 1, 8, wh[6])
        c.px(lx + 1, 9, gcol)
    c.px(14, 22, rd[4])
    c.px(71, 22, rd[4])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-fst-gld (4x3 = 64x48, Class C)
# Festive campus walkway arch of twin wooden poles strung with glowing warm bulbs and pastel bunting flags.
# ---------------------------------------------------------------------------
def make_fst_gld() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sn = R["stone"]
    fl = R["foliage"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Weighted stone/timber planter bases anchoring left (x=3..12) and right (x=51..60) poles (y=35..44)
    for bx in (3, 51):
        # 3/4 planter rim & greenery tuft
        c.rect(bx, 35, bx + 9, 38, sn[5])
        c.hline(bx, bx + 9, 35, sn[6])
        # Lush little green foliage & blossoms around pole base
        c.rect(bx + 1, 34, bx + 8, 36, fl[3])
        c.px(bx + 2, 34, fl[5])
        c.px(bx + 7, 34, fl[5])
        c.px(bx + 3, 35, pk[4])
        c.px(bx + 6, 35, yl[4])
        # Planter front stone wall (y=38..43)
        c.rect(bx, 38, bx + 9, 43, sn[3])
        c.hline(bx, bx + 9, 38, sn[4])
        c.rect(bx + 6, 39, bx + 9, 43, sn[2])
        c.hline(bx, bx + 9, 43, sn[1])

    # Twin tall warm-timber poles (left x=6..8, right x=55..57, y=5..36)
    for px0 in (6, 55):
        c.rect(px0, 5, px0 + 2, 36, wd[4])
        c.vline(px0, 5, 36, cd[5])
        c.vline(px0 + 2, 5, 36, wd[2])
        # Brass finial cap atop pole
        c.hline(px0, px0 + 2, 4, yl[4])
        c.px(px0 + 1, 3, yl[5])
        # Festive red/gold ribbon spiral wrapped around pole
        for ry in (12, 18, 24, 30):
            c.hline(px0, px0 + 2, ry, rd[4])
            c.px(px0, ry + 1, yl[4])

    # Upper & Lower Catenary Cables spanning between x=8 and x=55
    bunting_palette = [pk[4], yl[4], tl[4], bl[4], cr[5], rd[4]]
    bulb_positions: list[tuple[int, int]] = []

    for x in range(9, 55):
        u = (x - 31.5) / 23.0  # -1..+1
        sag = int(round(5.0 * (1.0 - u * u)))
        y_top = 7 + sag        # 7 at poles -> 12 at center
        y_bot = 13 + int(round(6.0 * (1.0 - u * u)))  # 13 at poles -> 19 at center
        c.px(x, y_top, dw[3])
        c.px(x, y_bot, dw[2])

        # Pastel triangular bunting pennants hanging from upper cord
        if (x - 9) % 4 == 0 and x <= 51:
            bcol = bunting_palette[((x - 9) // 4) % len(bunting_palette)]
            c.hline(x, x + 2, y_top + 1, bcol)
            c.hline(x, x + 2, y_top + 2, bcol)
            c.px(x + 1, y_top + 3, bcol)

        # Bulb socket nibs along lower cord every 5px
        if (x - 11) % 5 == 0:
            c.px(x, y_bot + 1, dw[1])
            bulb_positions.append((x, y_bot + 2))

    # Festive central hanging wooden/ribbon welcome plaque (x=25..38, y=5..10)
    c.vline(27, 9, 11, dw[3])
    c.vline(36, 9, 11, dw[3])
    c.rect(25, 4, 38, 9, rd[3])
    c.frame(25, 4, 38, 9, yl[4])
    c.hline(27, 36, 6, cr[6])
    c.hline(29, 34, 7, yl[5])

    c.outline_silhouette(dw[0], 1, 2, 62, 45)
    c.shadow_under(4, 14, 44, 46, sh)
    c.shadow_under(52, 62, 44, 46, sh)

    # Warm glowing festival string bulbs drawn AFTER outline_silhouette so zero dark shell wraps the glow!
    for bx, by in bulb_positions:
        c.px(bx, by, wh[6])
        c.px(bx - 1, by, yl[5])
        c.px(bx + 1, by, og[4])
        c.px(bx, by + 1, yl[5])
    # Extra warm fairy bulbs spiraled on poles
    for px_b, py_b in ((7, 15), (8, 21), (7, 27), (56, 15), (55, 21), (56, 27)):
        c.px(px_b, py_b, wh[6])
        c.px(px_b, py_b + 1, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-fst-ctn (2x2 = 32x32, Class B)
# Wheeled vintage-style festival snack cart housing a glass popcorn popper and fluffy pink cotton candy.
# ---------------------------------------------------------------------------
def make_fst_ctn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    yl = R["yellow"]
    pk = R["pink"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Brass push-handle on left (x=2..5, y=15..18)
    c.hline(2, 5, 16, yl[4])
    c.hline(2, 5, 18, yl[3])
    c.vline(2, 16, 18, yl[5])

    # Vintage Cart Body (x=5..27, y=15..26):
    # 3/4 Stainless Steel Counter Top Plane (y=15..18)
    c.rect(5, 15, 27, 18, st[5])
    c.hline(5, 27, 15, wh[6])
    c.hline(5, 27, 18, st[3])
    # Red-and-Cream vertical carnival stripes on front cabinet (y=19..25)
    for cx_s in range(5, 28):
        is_red = ((cx_s - 5) // 2) % 2 == 0
        c.vline(cx_s, 19, 25, rd[3] if is_red else cr[5])
        c.px(cx_s, 19, rd[4] if is_red else cr[6])
    c.hline(5, 27, 25, yl[4])  # brass bottom trim

    # Right support leg & small rear caster + Large front-left vintage spoked brass wheel
    c.rect(23, 26, 25, 28, st[3])
    c.px(24, 28, kr[2])
    c.ellipse(10.5, 26.5, 3.6, 3.2, yl[3])
    c.ellipse_ring(10.5, 26.5, 3.2, 2.8, yl[5], steps=28)
    c.px(10, 26, wh[6])
    c.hline(8, 13, 26, yl[4])
    c.vline(10, 24, 29, yl[4])

    # LEFT COUNTER: Glass Popcorn Popper Machine (x=6..15, y=3..16)
    # Pitched red carnival roof cap with gold trim (y=3..6)
    c.poly([(6, 6), (8, 3), (13, 3), (15, 6)], rd[3])
    c.hline(8, 13, 3, rd[4])
    c.hline(6, 15, 6, yl[4])
    # Clear glass chamber (x=7..14, y=7..15)
    c.rect(7, 7, 14, 15, gl[3])
    c.vline(7, 7, 15, st[5])
    c.vline(14, 7, 15, st[4])
    # Hanging stainless popping kettle inside top
    c.rect(9, 8, 12, 10, st[5])
    c.hline(9, 12, 8, wh[6])
    # Fluffy golden-buttery popcorn pile inside bottom of glass box (y=12..15)
    c.rect(8, 13, 13, 15, yl[4])
    for px_p, py_p, pcol in ((8, 12, yl[5]), (10, 12, wh[6]), (12, 12, yl[5]), (9, 13, wh[6]), (11, 14, cr[6])):
        c.px(px_p, py_p, pcol)
    # Glass diagonal reflection
    c.line(8, 11, 10, 9, wh[6])

    # RIGHT COUNTER: Stainless Cotton-Candy Spinner Bowl + Fluffy Pink Clouds (x=17..28, y=5..17)
    c.ellipse(21.5, 15.0, 4.5, 2.0, st[4])
    c.ellipse(21.5, 14.5, 3.6, 1.3, pk[2])
    c.hline(18, 24, 16, st[6])

    # Three fluffy cotton-candy clouds mounted on paper cones (pink, pastel pink, sky-cyan)
    candies = [
        (19, 10, pk[3], pk[4], pk[5]),
        (23, 7, pk[4], pk[5], wh[6]),
        (26, 10, gl[4], gl[5], gl[6]),
    ]
    for ccx, ccy, c_sh, c_mid, c_hi in candies:
        c.vline(ccx, ccy + 2, ccy + 5, wh[6])  # white paper stick
        c.ellipse(ccx, ccy, 2.4, 2.8, c_mid)
        c.ellipse(ccx - 0.5, ccy - 0.5, 1.5, 1.8, c_hi)
        c.px(ccx + 1, ccy + 1, c_sh)

    c.outline_silhouette(kr[0], 1, 2, 29, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-fst-gam (3x2 = 48x32, Class B)
# Striped wooden campus festival booth lined with plush prizes, pegs, and colorful toss rings.
# ---------------------------------------------------------------------------
def make_fst_gam() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    gr = R["green"]
    yl = R["yellow"]
    pk = R["pink"]
    tl = R["teal"]
    gl = R["glass"]
    kn = R["kinari"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Back wooden prize display hutch & side uprights (x=4..43, y=2..15)
    c.rect(4, 2, 43, 15, wd[2])
    c.vline(4, 2, 22, cd[4])
    c.vline(43, 2, 22, wd[3])

    # Festive red-and-white striped top awning valance across hutch header (y=2..5)
    for ax in range(4, 44):
        is_r = ((ax - 4) // 3) % 2 == 0
        c.vline(ax, 2, 5, rd[3] if is_r else wh[5])
        c.px(ax, 2, rd[4] if is_r else wh[6])
    c.hline(5, 42, 6, wd[0])

    # Shelf plank at y=13 holding cute festival plush prizes (y=7..13)!
    c.hline(5, 42, 13, cd[5])
    # Prize 1: Cream teddy bear (x=8..13)
    c.ellipse(10.5, 10.5, 2.3, 2.2, kn[3])
    c.ellipse(10.5, 8.2, 1.8, 1.6, kn[4])
    c.px(9, 7, kn[4])
    c.px(12, 7, kn[4])
    c.px(10, 10, rd[4])  # tiny red bow
    # Prize 2: Pastel pink bunny plush (x=18..22)
    c.ellipse(20.0, 10.5, 2.0, 2.2, pk[4])
    c.vline(19, 6, 8, pk[5])
    c.vline(21, 6, 8, pk[4])
    # Prize 3: Sunny yellow duckling plush (x=26..30)
    c.ellipse(28.0, 10.5, 2.2, 2.0, yl[4])
    c.px(27, 9, yl[5])
    c.px(29, 10, R["orange"][4])
    # Prize 4: Mint-cyan whale/dino plush (x=34..39)
    c.ellipse(36.5, 10.5, 2.5, 2.0, tl[4])
    c.px(35, 9, tl[5])
    c.px(36, 11, wh[6])

    # Sloped 3/4 Emerald-Felt Ring-Toss Target Board (x=5..42, y=14..21)
    c.rect(5, 14, 42, 21, gr[2])
    c.hline(5, 42, 14, gr[1])
    c.frame(5, 14, 42, 21, cd[4])
    # 2 staggered rows of upright brass/wood target pegs + hooked colorful rings!
    pegs = [
        (10, 16, rd[4]),
        (18, 16, None),
        (26, 16, yl[5]),
        (34, 16, None),
        (14, 19, None),
        (22, 19, gl[5]),
        (30, 19, None),
        (38, 19, pk[4]),
    ]
    for px_g, py_g, ring_col in pegs:
        if ring_col is not None:
            c.hline(px_g - 1, px_g + 1, py_g + 1, ring_col)
        c.vline(px_g, py_g - 1, py_g + 1, cd[6])
        c.px(px_g, py_g - 1, wh[6])

    # Front 3/4 Wooden Player Counter Ledge (x=3..44, y=21..23)
    c.rect(3, 21, 44, 23, cd[5])
    c.hline(3, 44, 21, cd[6])
    # Stacks of colorful spare toss rings resting on counter ready for players
    for rx, rcol in ((8, rd[4]), (13, yl[5]), (35, gl[5]), (40, pk[4])):
        c.hline(rx, rx + 2, 22, rcol)
        c.px(rx + 1, 21, wh[6])

    # Striped wooden front booth apron (x=4..43, y=24..28)
    for ax in range(4, 44):
        is_r = ((ax - 4) // 3) % 2 == 0
        c.vline(ax, 24, 28, rd[2] if is_r else cr[4])
    c.hline(4, 43, 24, wd[1])
    c.hline(4, 43, 28, wd[2])

    c.outline_silhouette(wd[0], 2, 1, 45, 29)
    c.shadow_under(5, 45, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-fst-bal (1x3 = 16x48, Class A)
# Cheerful vertical cluster of glossy red, yellow, cyan, and pink helium festival balloons on weighted base.
# ---------------------------------------------------------------------------
def make_fst_bal() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    rd = R["red"]
    yl = R["yellow"]
    gl = R["glass"]
    pk = R["pink"]
    bl = R["blue"]
    gr = R["green"]
    wh = R["white"]
    cr = R["cream"]
    st = R["steel"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Weighted decorative festival foil/stone base at bottom (cx=7.5, cy=43.0)
    c.ellipse(7.5, 43.2, 4.6, 2.2, rd[2])
    c.ellipse(7.5, 42.5, 3.8, 1.7, rd[4])
    c.hline(6, 9, 41, yl[4])  # gold ribbon tie knot
    c.px(6, 42, wh[6])

    # Slender central anchor rod & taut white/gold curling balloon strings (y=20..41)
    c.vline(7, 26, 40, st[5])
    c.line(7, 36, 4, 22, wh[5])
    c.line(8, 36, 11, 23, cr[5])
    c.line(7, 31, 5, 15, cr[6])
    c.line(8, 31, 10, 14, wh[5])
    c.vline(8, 11, 28, wh[6])

    # Helper to draw a glossy oval helium balloon with knot & specular glint
    def balloon(cx: float, cy: float, ramp: list[RGBA], hi_idx: int = 4) -> None:
        c.ellipse(cx, cy, 3.2, 3.8, ramp[hi_idx - 1])
        c.ellipse(cx - 0.5, cy - 0.6, 2.1, 2.5, ramp[hi_idx])
        c.px(int(cx + 1), int(cy + 2), ramp[max(1, hi_idx - 2)])
        # Crisp glossy highlight top-left
        c.px(int(cx - 1), int(cy - 2), wh[6])
        c.px(int(cx - 1), int(cy - 1), wh[6])
        # Tiny tied rubber neck at bottom
        c.px(int(round(cx)), int(round(cy + 4)), ramp[hi_idx - 1])

    # Tiered bouquet of 6 cheerful balloons from back/lower to top/front
    balloon(4.5, 20.0, gr, 4)    # lower-left emerald balloon
    balloon(11.0, 21.0, bl, 4)   # lower-right royal blue balloon
    balloon(11.2, 13.5, yl, 5)   # mid-right sunny yellow balloon
    balloon(4.5, 12.5, gl, 5)    # mid-left sky-cyan balloon
    balloon(8.0, 16.5, pk, 4)    # center-front pastel pink balloon
    balloon(7.8, 6.5, rd, 4)     # crown cherry-red balloon

    c.outline_silhouette(kr[0], 0, 1, 15, 46)
    c.shadow_ellipse(8.2, 44.8, 4.8, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-fst-tbl (3x2 = 48x32, Class B)
# Wooden festival picnic table draped with red-and-white gingham cloth holding skewer plates and drinks.
# ---------------------------------------------------------------------------
def make_fst_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    pk = R["pink"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Recessed back wooden bench visible behind tabletop (x=7..40, y=7..9)
    c.rect(7, 7, 40, 9, wd[3])
    c.hline(7, 40, 7, cd[4])

    # Sturdy A-frame timber table legs & cross-brace under tabletop (y=17..28)
    for lx in (10, 35):
        c.line(lx + 1, 17, lx - 1, 28, wd[3])
        c.line(lx + 2, 17, lx, 28, wd[2])
        c.line(lx + 2, 17, lx + 4, 28, wd[2])
    c.hline(8, 39, 23, wd[2])

    # 3/4 Picnic Tabletop Plane (x=6..41, y=9..17 -> 9px deep top plane!)
    # Draped with cheerful Red-and-White Gingham Checkered Tablecloth
    for y in range(9, 18):
        for x in range(6, 42):
            gx = ((x - 6) // 2) % 2
            gy = ((y - 9) // 2) % 2
            if gx == 0 and gy == 0:
                col = wh[6]
            elif gx == 1 and gy == 1:
                col = rd[3]
            else:
                col = pk[4]
            c.px(x, y, col)
    # Front overhanging gingham cloth valance skirt (y=18..19)
    for x in range(6, 42):
        gx = ((x - 6) // 2) % 2
        c.px(x, 18, rd[3] if gx else pk[4])
        if x % 3 != 0:
            c.px(x, 19, rd[2] if gx else pk[3])

    # Festival Food & Drinks on Gingham Tabletop:
    # 1) Left plate of grilled yakitori/sausage skewers (x=10..17, y=11..15)
    c.ellipse(13.5, 13.0, 3.6, 1.8, wh[6])
    c.hline(11, 15, 12, fw[3])
    c.hline(11, 15, 14, rd[4])
    c.px(16, 12, cd[6])  # bamboo skewer tips
    c.px(16, 14, cd[6])
    # 2) Center paper tray of golden takoyaki / fries + sauce (x=21..27, y=10..14)
    c.rect(21, 11, 27, 14, wh[5])
    c.rect(22, 11, 26, 13, yl[4])
    c.px(23, 11, yl[5])
    c.px(25, 12, og[4])
    c.px(24, 12, gr[4])
    # 3) Right iced fruit ades & cups with straws (x=31..37, y=9..15)
    c.rect(31, 11, 33, 14, gl[5])
    c.hline(31, 33, 12, yl[4])
    c.px(32, 9, pk[4])   # straw
    c.px(32, 10, pk[4])
    c.rect(35, 12, 37, 15, gl[5])
    c.hline(35, 37, 13, pk[4])
    c.px(36, 10, yl[5])  # straw
    c.px(36, 11, yl[5])

    # Attached Front Wooden Bench Plank (3/4 top plane y=21..24, x=3..44)
    c.rect(3, 21, 44, 23, cd[5])
    c.hline(3, 44, 21, cd[6])
    c.hline(4, 43, 22, cd[4])  # plank gap groove
    c.hline(3, 44, 24, wd[2])  # bench front thickness
    # Front bench stub legs
    c.rect(9, 25, 10, 28, wd[3])
    c.rect(37, 25, 38, 28, wd[2])

    c.outline_silhouette(wd[0], 1, 5, 46, 29)
    c.shadow_under(5, 44, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-fst-pht (2x3 = 32x48, Class B)
# Pastel-pink festival photo-sticker booth with curtain entry, heart neon sign, and sample photo strip board.
# ---------------------------------------------------------------------------
def make_fst_pht() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    pk = R["pink"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    st = R["steel"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Main Pastel-Pink Photo-Sticker Booth Cabinet (x=4..27, y=4..44)
    # 1) Visible 3/4 Rooftop Slab (y=4..10, x=4..27 -> 7px deep 3/4 top!)
    c.chamfer_rect(4, 4, 27, 10, 1, pk[4])
    c.hline(5, 26, 4, pk[5])
    c.rect(6, 5, 25, 8, pk[3])
    # White rooftop ventilation box
    c.rect(9, 5, 16, 7, wh[5])
    c.hline(9, 16, 5, wh[6])

    # 2) Upper Marquee Fascia Band (y=10..16, x=4..27)
    c.rect(4, 10, 27, 16, pk[2])
    c.hline(4, 27, 10, wh[6])
    c.hline(4, 27, 16, pk[5])
    c.hline(4, 27, 17, pk[1])

    # 3) Front Booth Body (y=18..43, x=4..27)
    c.rect(4, 18, 27, 43, pk[3])
    c.vline(4, 10, 43, pk[4])
    c.vline(27, 10, 43, pk[2])

    # Left Exterior Wall: Sample 4-Cut Photo-Strip Display Board & Print Slot (x=6..13, y=19..41)
    c.rect(6, 19, 13, 31, wh[6])
    c.frame(6, 19, 13, 31, pk[2])
    # Two vertical 4-cut sample photo strips inside display frame
    for sx, cols_4 in ((8, (bl[4], pk[4], yl[4], bl[3])), (11, (pk[4], yl[4], bl[4], pk[3]))):
        for idx, py_s in enumerate((21, 23, 26, 28)):
            c.rect(sx, py_s, sx + 1, py_s + 1, cols_4[idx])
    # Card/coin terminal & dispensed photo pickup slot below board (y=33..38)
    c.rect(7, 33, 12, 38, st[4])
    c.hline(8, 11, 34, R["glass"][5])  # small touch screen
    c.hline(8, 11, 37, kr[1])          # photo dispense slot
    c.px(9, 37, wh[6])                 # fresh photo strip peeking out!

    # Right Entry Doorway with Cozy Interior Ring-Light & Pleated Privacy Curtain (x=15..25, y=19..43)
    c.rect(15, 19, 25, 43, kr[1])
    # Interior studio backdrop & glowing selfie mirror/ring-light glimpse on left of opening
    c.rect(15, 20, 18, 37, cw[3])
    c.rect(16, 23, 17, 27, wh[6])  # bright beauty light screen inside
    # Checkered booth floor threshold at bottom of doorway (y=40..43)
    for fx in range(15, 26):
        c.hline(fx, fx, 41, wh[5] if fx % 2 == 0 else pk[3])
        c.hline(fx, fx, 42, pk[3] if fx % 2 == 0 else wh[5])

    # Chrome curtain rod (y=19) & Navy-Velvet Pleated Privacy Curtain pulled right (x=18..25, y=20..39)
    c.hline(15, 25, 19, st[6])
    for cx_cur in range(18, 26):
        fold = (cx_cur - 18) % 2 == 0
        c.vline(cx_cur, 20, 39, nv[3] if fold else nv[1])
    c.hline(18, 25, 39, yl[4])  # gold curtain hem trim

    # Stainless kickplate plinth at bottom (y=43..44)
    c.hline(4, 27, 43, st[4])
    c.hline(5, 26, 44, st[2])

    c.outline_silhouette(kr[0], 2, 3, 29, 45)
    c.shadow_under(5, 28, 44, 46, sh)

    # Glowing Heart Neon Sign & Marquee Letter Lights drawn AFTER outline_silhouette!
    # Neon heart at x=7..11, y=11..15
    c.px(8, 11, pk[5])
    c.px(10, 11, pk[5])
    c.hline(7, 11, 12, wh[6])
    c.hline(7, 11, 13, pk[5])
    c.hline(8, 10, 14, wh[6])
    c.px(9, 15, rd[4])
    # Glowing neon lettering "4-CUT" on right of marquee (x=14..24, y=12..14)
    for nx in (14, 16, 19, 21, 24):
        c.vline(nx, 12, 14, wh[6])
        c.px(nx + 1, 13, pk[5])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-fst-cnf (3x2 = 48x32, Class B, decal=True)
# Flat joyful scatter of multicolored festival paper confetti and streamers on campus pavement.
# ---------------------------------------------------------------------------
def make_fst_cnf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = R["pink"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    og = R["orange"]

    # Flat curly paper festival streamers lying directly on ground (NO outline, NO drop shadow!)
    streamers = [
        # Pink wavy ribbon top-left
        [(5, 7), (6, 6), (7, 6), (8, 7), (9, 8), (10, 8), (11, 7)],
        # Sunny yellow ribbon center
        [(20, 15), (21, 14), (22, 14), (23, 15), (24, 16), (25, 16), (26, 15), (27, 14)],
        # Cyan ribbon top-right
        [(33, 8), (34, 9), (35, 9), (36, 8), (37, 7), (38, 7), (39, 8)],
        # Red-orange ribbon bottom-left
        [(10, 23), (11, 24), (12, 24), (13, 23), (14, 22), (15, 22)],
        # Mint-teal ribbon bottom-right
        [(31, 23), (32, 22), (33, 22), (34, 23), (35, 24), (36, 24), (37, 23)],
    ]
    streamer_cols = [
        (pk[5], pk[3]),
        (yl[5], yl[3]),
        (gl[6], gl[4]),
        (rd[4], og[4]),
        (tl[5], tl[3]),
    ]
    for pts, (chi, csh) in zip(streamers, streamer_cols):
        for idx, (sx, sy) in enumerate(pts):
            c.px(sx, sy, chi if idx % 2 == 0 else csh)

    # Multicolored 2px & 1px paper confetti rectangles, triangles, and foil glints
    confetti_2px = [
        (4, 13, yl[5], yl[4]),
        (14, 5, gl[5], bl[4]),
        (17, 11, rd[4], pk[4]),
        (24, 6, pk[5], pk[4]),
        (29, 11, yl[5], og[4]),
        (42, 12, pk[4], pk[5]),
        (7, 19, tl[5], tl[4]),
        (18, 21, bl[4], gl[5]),
        (23, 25, rd[4], rd[3]),
        (28, 19, wh[6], yl[5]),
        (40, 20, yl[5], yl[4]),
        (43, 25, gl[5], tl[4]),
        (15, 16, pk[5], wh[6]),
        (35, 15, rd[4], og[4]),
    ]
    for cx_p, cy_p, c1, c2 in confetti_2px:
        c.px(cx_p, cy_p, c1)
        c.px(cx_p + 1, cy_p, c2)
        if (cx_p + cy_p) % 2 == 0:
            c.px(cx_p, cy_p + 1, c2)

    # Fine 1px confetti dots for natural organic festival density with ample transparent breathing room
    dots = [
        (3, 5, pk[4]), (9, 11, wh[6]), (12, 14, yl[5]), (16, 7, tl[5]),
        (21, 9, og[4]), (26, 4, gl[5]), (31, 6, pk[5]), (38, 12, yl[4]),
        (44, 7, rd[4]), (6, 26, yl[5]), (13, 27, pk[4]), (19, 27, gl[6]),
        (26, 22, tl[5]), (30, 27, pk[5]), (39, 27, wh[6]), (45, 17, bl[4]),
        (22, 19, yl[5]), (11, 18, rd[4]), (33, 18, pk[4]), (27, 8, wh[6]),
    ]
    for dx, dy, dcol in dots:
        c.px(dx, dy, dcol)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-fst-tnt", 4, 3, "Class C", make_fst_tnt),
    ("mc-w03-fst-trk", 5, 3, "Class C", make_fst_trk),
    ("mc-w03-fst-stg", 5, 3, "Class C", make_fst_stg),
    ("mc-w03-fst-gld", 4, 3, "Class C", make_fst_gld),
    ("mc-w03-fst-ctn", 2, 2, "Class B", make_fst_ctn),
    ("mc-w03-fst-gam", 3, 2, "Class B", make_fst_gam),
    ("mc-w03-fst-bal", 1, 3, "Class A", make_fst_bal),
    ("mc-w03-fst-tbl", 3, 2, "Class B", make_fst_tbl),
    ("mc-w03-fst-pht", 2, 3, "Class B", make_fst_pht),
    ("mc-w03-fst-cnf", 3, 2, "Class B (decal)", make_fst_cnf),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b06 Campus Festival & Stage (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc03_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
