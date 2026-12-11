#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b08.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b08
Title: 캠퍼스 시설 유지보수·조경·배송·기상관측 소품 (10)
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
# 1. mc-w03-fac-wth (2x3 = 32x48, Class B)
# Classic white louvered wooden Stevenson screen weather station topped with spinning cup anemometer.
# ---------------------------------------------------------------------------
def make_fac_wth() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    cn = R["concrete"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["tile"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Concrete anchor footings & recessed rear wooden legs (y=31..43)
    c.vline(9, 31, 41, cw[2])
    c.vline(22, 31, 41, cw[1])
    c.hline(8, 23, 37, cw[2])

    # Front white-painted wooden stand legs + cross-brace + small 2-step reading ladder (y=31..44)
    c.rect(6, 31, 7, 43, wh[5])
    c.vline(7, 31, 43, cw[3])
    c.rect(24, 31, 25, 43, wh[4])
    c.vline(25, 31, 43, cw[2])
    c.rect(5, 43, 8, 44, cn[4])
    c.rect(23, 43, 26, 44, cn[3])

    # Small wooden 2-step observer step-stool in front center (x=12..19, y=36..44)
    c.vline(12, 36, 44, cw[3])
    c.vline(19, 36, 44, cw[2])
    c.hline(12, 19, 37, wh[6])
    c.hline(12, 19, 38, cw[3])
    c.hline(11, 20, 41, wh[6])
    c.hline(11, 20, 42, cw[3])

    # Classic White Louvered Wooden Stevenson Screen Box (x=5..26, y=16..31)
    c.rect(5, 16, 26, 31, wh[5])
    c.vline(5, 16, 31, wh[6])
    c.vline(26, 16, 31, cw[2])
    c.hline(5, 26, 31, cw[3])
    # Twin louvered front doors (left x=7..15, right x=16..24, y=18..29)
    for dx0, dx1 in ((7, 14), (17, 24)):
        for ly in range(18, 30, 2):
            c.hline(dx0, dx1, ly, wh[6])
            c.hline(dx0, dx1, ly + 1, cw[2])
    # Center door stile & brass padlock latch
    c.vline(15, 17, 30, cw[3])
    c.vline(16, 17, 30, wh[5])
    c.rect(15, 23, 16, 24, yl[4])

    # Double-Insulated Sloped 3/4 White Stevenson Roof (x=4..27, y=11..16 -> 6px 3/4 roof!)
    c.poly([(4, 15), (6, 11), (25, 11), (27, 15)], wh[6])
    c.hline(6, 25, 11, wh[6])
    c.hline(5, 26, 13, cw[4])  # double-roof air gap vent line!
    c.hline(4, 27, 15, wh[5])
    c.hline(5, 26, 16, cw[1])  # crisp eave shadow

    # Small dark-blue solar telemetry panel & rain-gauge cylinder on right roof (x=21..25, y=8..12)
    c.rect(22, 8, 25, 11, tl[2])
    c.hline(22, 25, 8, tl[5])

    # Upper Stainless Instrument Mast: Spinning 3-Cup Anemometer & Wind Vane (x=9..21, y=2..11)
    c.vline(15, 2, 11, st[5])
    c.px(15, 2, wh[6])
    # 3-cup anemometer rotor at y=4
    c.hline(10, 20, 4, st[5])
    c.rect(9, 3, 10, 5, st[6])   # left cup (convex lit)
    c.rect(20, 3, 21, 5, kr[2])  # right cup (concave dark interior)
    c.px(15, 4, wh[6])           # center cup
    # Directional wind-vane arrow at y=7
    c.hline(11, 19, 7, st[4])
    c.px(11, 7, wh[6])           # arrow pointer left
    c.rect(18, 6, 20, 8, rd[4])  # red tail fin right

    c.outline_silhouette(cw[0], 2, 1, 29, 45)
    c.shadow_under(6, 27, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-fac-grh (3x2 = 48x32, Class B)
# Greenhouse cedar potting bench crowded with clay seedling pots, watering can, and labeled botanical trays.
# ---------------------------------------------------------------------------
def make_fac_grh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    br = R["brick"]
    fl = R["foliage"]
    sl = R["soil"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Recessed rear cedar legs + open lower slatted storage shelf (x=5..42, y=19..28)
    c.vline(7, 19, 27, wd[2])
    c.vline(40, 19, 27, wd[2])
    c.rect(5, 23, 42, 26, cd[3])
    c.hline(5, 42, 23, cd[4])
    # Burlap potting-soil sack & spare stacked terracotta pots on lower shelf
    c.rect(8, 20, 16, 25, cr[4])
    c.hline(9, 15, 20, cr[5])
    c.hline(10, 14, 22, sl[2])
    for px_pot in (29, 34):
        c.rect(px_pot, 21, px_pot + 3, 25, br[4])
        c.hline(px_pot, px_pot + 3, 21, br[5])

    # Back Glass-Roofed Cold-Frame / Greenhouse Upper Canopy Hutch (x=4..43, y=3..11)
    c.rect(4, 3, 43, 11, cd[4])
    c.hline(4, 43, 3, cd[6])
    # 3 sloped glass roof panes with diagonal sky reflections
    for gx0, gx1 in ((6, 17), (19, 28), (30, 41)):
        c.rect(gx0, 4, gx1, 9, gl[3])
        c.hline(gx0, gx1, 4, gl[2])
        c.hline(gx0, gx1, 9, gl[5])
        c.line(gx0 + 2, 9, gx0 + 6, 4, gl[6])
        c.line(gx0 + 3, 9, gx0 + 7, 4, wh[5])

    # Deep 3/4 Cedar Potting Workbench Top Plane (x=3..44, y=11..17 -> 7px deep 3/4 benchtop!)
    c.rect(3, 11, 44, 17, cd[5])
    c.hline(3, 44, 11, cd[6])
    c.hline(4, 43, 14, fw[3])
    c.hline(3, 44, 17, fw[4])
    c.hline(4, 43, 18, wd[2])  # front apron rail

    # Front square cedar legs (x=4..6, x=41..43, y=18..29)
    c.rect(4, 18, 6, 29, cd[4])
    c.vline(4, 18, 29, cd[5])
    c.rect(41, 18, 43, 29, cd[3])
    c.vline(41, 18, 29, cd[4])

    # Botanical Props on 3/4 Potting Benchtop:
    # 1) Left: Terracotta clay seedling pots + dark loam mound + hand trowel (x=6..15, y=8..16)
    c.ellipse(13.5, 15.0, 2.5, 1.2, sl[1])  # spilled dark potting soil
    for px_p, py_p in ((7, 11), (11, 12)):
        c.rect(px_p, py_p, px_p + 3, py_p + 3, br[4])
        c.hline(px_p, px_p + 3, py_p, br[6])
        c.hline(px_p + 1, px_p + 2, py_p + 1, sl[1])
        # Sprouting green leaves
        c.px(px_p + 1, py_p - 1, fl[5])
        c.px(px_p + 2, py_p - 2, fl[6])
        c.px(px_p + 2, py_p - 1, fl[4])

    # 2) Center: Black Nursery Botanical Seedling Tray with white ID tags (x=17..30, y=11..16)
    c.rect(17, 12, 30, 16, kr[2])
    c.frame(17, 12, 30, 16, kr[4])
    for sx in (19, 22, 25, 28):
        c.px(sx, 13, fl[5])
        c.px(sx, 15, fl[6])
        c.px(sx + 1, 14, fl[3])
    # Tiny white plastic botanical species label stakes sticking up
    c.vline(20, 10, 11, wh[6])
    c.vline(26, 10, 11, wh[6])

    # 3) Right: Vintage Mint-Teal Metal Watering Can with Brass Rose Spout (x=33..41, y=9..16)
    c.rect(35, 11, 39, 15, tl[4])
    c.vline(35, 11, 15, tl[5])
    c.hline(36, 38, 10, tl[3])  # top handle arch
    c.vline(40, 12, 14, tl[3])  # rear grip handle
    c.line(34, 14, 32, 11, tl[5])  # diagonal spout
    c.px(32, 11, yl[5])            # brass sprinkler rose

    c.outline_silhouette(wd[0], 1, 2, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-fac-dlv (2x2 = 32x32, Class B)
# Cute six-wheeled white-and-cyan autonomous campus delivery robot with flag mast and glowing sensor visor.
# ---------------------------------------------------------------------------
def make_fac_dlv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    kr = R["kuro"]
    st = R["steel"]
    cd = R["cedar"]
    og = R["orange"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Flexible fiberglass safety flag mast rising at back-left (x=7, y=2..14) + high-vis orange flag
    c.vline(7, 2, 14, kr[3])
    c.poly([(8, 2), (14, 4), (8, 6)], og[4])
    c.hline(8, 11, 3, og[5])
    c.px(13, 4, rd[4])

    # Rounded White-and-Cyan Autonomous Rover Body facing right-front (x=5..26, y=12..24)
    # 1) 3/4 Top Insulated Cargo Hatch Lid + Strapped Campus Parcel Box peeking on top rack (y=9..16)
    c.chamfer_rect(6, 12, 25, 16, 2, wh[6])
    c.frame(8, 13, 22, 15, cw[3])
    # Cardboard parcel box strapped cleanly in open/top cargo bay (x=10..18, y=9..13)
    c.rect(10, 9, 18, 13, cd[5])
    c.hline(10, 18, 9, cd[6])
    c.vline(18, 9, 13, cd[3])
    c.rect(12, 10, 14, 11, wh[6])  # white shipping barcode label
    c.vline(15, 9, 13, tl[4])      # cyan cargo strap

    # 2) Main Rounded White Lower Pod & Cyan Campus Stripe (y=16..24, x=5..26)
    c.chamfer_rect(5, 16, 26, 24, 1, wh[5])
    c.vline(5, 17, 23, wh[6])
    c.hline(6, 25, 21, tl[4])  # signature cyan campus stripe
    c.hline(6, 25, 22, cw[3])
    c.hline(6, 25, 23, cw[2])

    # 3) Sleek Wrap-Around Dark Sensor Visor Band on front-right face (x=15..26, y=16..19)
    c.rect(15, 16, 26, 19, kr[1])
    c.hline(15, 26, 16, kr[3])

    # 4) Six-Wheeled Rocker-Bogie Suspension & 3 Rugged Side Rubber Wheels (cx=8, 15, 22 at cy=26)
    c.hline(7, 23, 24, kr[3])  # bogie rocker arm bar
    for wcx in (8, 15, 22):
        c.ellipse(wcx, 26.0, 2.8, 2.6, kr[1])
        c.ellipse(wcx, 26.0, 2.2, 2.0, kr[2])
        c.px(wcx, 26, st[6])
        c.px(wcx - 1, 25, tl[4])

    c.outline_silhouette(kr[0], 3, 1, 28, 29)
    c.shadow_under(6, 27, 28, 30, sh)

    # Cute Glowing Cyan LED Eyes / LiDAR Visor & Mast Beacon drawn AFTER outline_silhouette!
    c.hline(18, 19, 17, wh[6])
    c.hline(18, 19, 18, gl[6])
    c.hline(23, 24, 17, wh[6])
    c.hline(23, 24, 18, gl[6])
    c.px(21, 18, tl[5])
    # Tiny glowing amber LED tip atop safety flag mast
    c.px(7, 1, wh[6])
    c.px(7, 2, og[5])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-fac-box (3x3 = 48x48, Class B)
# Outdoor weatherproof amber-and-slate automated parcel pickup locker bank with touch keypad.
# ---------------------------------------------------------------------------
def make_fac_box() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    tl_r = R["tile"]
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Overhanging Weatherproof 3/4 Dark-Slate Canopy Roof (x=3..44, y=4..10 -> 7px deep 3/4 roof!)
    c.chamfer_rect(3, 4, 44, 10, 1, tl_r[3])
    c.hline(4, 43, 4, tl_r[5])
    c.rect(5, 5, 42, 8, tl_r[2])
    # Brushed steel front drip fascia (y=10) + eave shadow under overhang (y=11)
    c.hline(3, 44, 10, st[5])
    c.hline(4, 43, 11, kr[1])

    # Main Slate-Steel Cabinet Frame & Plinth Base (x=4..43, y=12..44)
    c.rect(4, 12, 43, 43, kr[2])
    c.vline(4, 12, 43, tl_r[3])
    c.rect(4, 42, 43, 44, kr[1])
    c.hline(4, 43, 42, st[3])

    # Helper to draw an amber parcel locker compartment door
    def locker_door(x0: int, y0: int, x1: int, y1: int) -> None:
        c.rect(x0, y0, x1, y1, og[3])
        c.hline(x0, x1, y0, og[5])
        c.vline(x0, y0, y1, og[4])
        c.hline(x0, x1, y1, og[1])
        c.px(x1 - 1, (y0 + y1) // 2, st[6])  # electronic latch plate

    # Column 1 (x=6..13): 4 medium amber doors
    for dy0, dy1 in ((13, 19), (21, 27), (29, 34), (36, 41)):
        locker_door(6, dy0, 13, dy1)

    # Column 2 (x=15..22): 5 small/medium express parcel doors
    for dy0, dy1 in ((13, 17), (19, 23), (25, 29), (31, 35), (37, 41)):
        locker_door(15, dy0, 22, dy1)

    # Column 3 (x=24..31): Central Smart Pickup Kiosk Console + Top & Bottom Doors
    locker_door(24, 13, 31, 17)
    # Recessed dark kiosk terminal bay (y=19..32)
    c.rect(24, 19, 31, 32, tl_r[1])
    c.frame(24, 19, 31, 32, st[4])
    c.rect(25, 21, 30, 25, gl[4])   # touchscreen monitor
    c.rect(25, 27, 27, 30, st[5])   # PIN keypad
    c.rect(29, 27, 30, 29, kr[1])   # QR barcode scanner window
    locker_door(24, 34, 31, 41)

    # Column 4 (x=33..41): 3 large oversized parcel doors
    for dy0, dy1 in ((13, 21), (23, 31), (33, 41)):
        locker_door(33, dy0, 41, dy1)
    # Tiny white parcel box icon stenciled on upper-right large door
    c.rect(36, 16, 38, 18, wh[6])

    c.outline_silhouette(kr[0], 2, 3, 45, 45)
    c.shadow_under(5, 45, 44, 46, sh)

    # Glowing Touchscreen UI, Barcode Scanner Laser & Under-Eave LEDs drawn AFTER outline_silhouette!
    c.rect(26, 22, 29, 24, gl[6])
    c.px(26, 22, wh[6])
    c.px(29, 28, R["red"][4])  # red QR scanner laser dot
    # Green available-locker LED indicators & warm canopy downlights
    for lx in (10, 19, 28, 37):
        c.px(lx, 11, yl[5])
    c.px(12, 16, gr[5])
    c.px(21, 27, gr[5])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-fac-mow (2x2 = 32x32, Class B)
# Compact ride-on green campus groundskeeping lawn mower with yellow seat and rear grass bag.
# ---------------------------------------------------------------------------
def make_fac_mow() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gr = R["green"]
    fl = R["foliage"]
    yl = R["yellow"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear Twin Mesh Grass-Catcher Bagger Bins on back-left (x=2..9, y=11..22)
    c.rect(2, 13, 9, 22, kr[2])
    # Mesh weave texture on grass bagger
    for by in range(14, 22, 2):
        for bx in range(3, 9, 2):
            c.px(bx, by, kr[3])
            c.px(bx + 1, by + 1, fl[2])  # hint of green clippings inside mesh
    # 3/4 Hinged black plastic bagger top lid (y=11..13, x=2..9)
    c.rect(2, 11, 9, 13, kr[3])
    c.hline(3, 8, 11, kr[5])
    # Side grass-collection chute pipe from mower deck up to rear bag
    c.line(15, 24, 8, 19, kr[3])
    c.line(15, 25, 8, 20, kr[2])

    # Operator Footboard & Emerald-Green Rear Fender Chassis (x=9..21, y=17..23)
    c.rect(9, 17, 18, 22, gr[3])
    c.hline(9, 15, 17, gr[4])
    c.hline(14, 20, 21, kr[2])  # non-slip rubber foot deck

    # Contoured Bright Yellow High-Back Operator Seat (x=10..15, y=9..17)
    c.rect(10, 9, 12, 15, yl[4])
    c.vline(10, 9, 15, yl[5])
    c.rect(10, 14, 15, 16, yl[4])  # 3/4 seat cushion top
    c.hline(11, 14, 14, yl[5])

    # Angled Steering Column & Black Steering Wheel (x=17..20, y=9..16)
    c.line(18, 16, 17, 10, kr[3])
    c.hline(15, 19, 9, kr[2])
    c.px(16, 9, kr[4])

    # 3/4 Emerald-Green Engine Hood & Front Grille facing right (x=18..28, y=13..22)
    c.poly([(18, 13), (26, 13), (28, 15), (28, 22), (18, 22)], gr[3])
    c.hline(18, 26, 13, gr[5])  # 3/4 top hood sunlit plane
    c.hline(18, 27, 14, gr[4])
    c.hline(19, 27, 17, yl[4])  # signature yellow tractor hood stripe!
    c.rect(27, 16, 28, 21, kr[2])  # dark front intake grille
    c.rect(27, 15, 28, 16, wh[6])  # bright front headlight

    # Suspended Green Rotary Mower Deck slung between front & rear wheels (x=13..22, y=23..26)
    c.rect(13, 23, 22, 26, gr[2])
    c.hline(13, 22, 23, gr[4])
    c.rect(19, 24, 21, 25, yl[4])  # yellow safety chute guard

    # Large Rear Turf Tire (cx=10.5, cy=24.5, r=4.2) + Smaller Front Tire (cx=24.5, cy=25.5, r=3.0)
    # Both featuring crisp bright yellow tractor wheel rims!
    c.ellipse(10.5, 24.5, 4.2, 4.2, kr[1])
    c.ellipse(10.5, 24.5, 3.4, 3.4, kr[2])
    c.ellipse(10.5, 24.5, 2.0, 2.0, yl[4])
    c.px(10, 24, yl[5])

    c.ellipse(24.5, 25.5, 3.1, 3.1, kr[1])
    c.ellipse(24.5, 25.5, 2.4, 2.4, kr[2])
    c.ellipse(24.5, 25.5, 1.3, 1.3, yl[4])
    c.px(24, 25, yl[5])

    c.outline_silhouette(kr[0], 1, 8, 30, 29)
    c.shadow_under(5, 28, 28, 30, sh)
    c.px(28, 15, yl[5])  # warm headlight gleam
    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-fac-gen (3x2 = 48x32, Class B)
# Heavy steel olive-gray standby backup power generator cabinet with louver vents and exhaust stack.
# ---------------------------------------------------------------------------
def make_fac_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fg = R["flagstone"]
    ms = R["moss"]
    st = R["steel"]
    cn = R["concrete"]
    kr = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy concrete equipment foundation slab & black steel skid base (x=3..44, y=24..28)
    c.rect(3, 26, 44, 28, cn[3])
    c.hline(3, 44, 26, cn[5])
    c.rect(4, 24, 43, 26, kr[2])
    # Forklift skid slots in dark steel base
    c.rect(11, 25, 15, 26, kr[0])
    c.rect(32, 25, 36, 26, kr[0])

    # Sound-Attenuated Olive-Gray Steel Generator Enclosure (x=4..43, y=7..24)
    # 1) Visible 3/4 Flat Steel Roof Plane (y=7..12, x=4..43 -> 6px deep 3/4 roof!)
    c.rect(4, 7, 43, 12, fg[4])
    c.hline(4, 43, 7, fg[5])
    c.vline(4, 7, 12, fg[5])
    # Recessed roof radiator grille & lifting eye lugs
    c.rect(17, 8, 28, 10, fg[2])
    for gx in range(19, 28, 2):
        c.vline(gx, 8, 10, fg[1])
    c.px(6, 8, st[5])
    c.px(41, 8, st[4])
    # Coolant cap on right roof
    c.rect(34, 8, 36, 9, st[5])

    # 2) Silenced Vertical Galvanized Exhaust Muffler Stack & Rain Cap (x=10..13, y=2..10)
    c.ellipse(11.5, 9.5, 2.5, 1.2, kr[2])  # heat-shield collar on roof
    c.rect(10, 4, 13, 9, st[4])
    c.vline(10, 4, 9, st[6])
    c.vline(13, 4, 9, st[2])
    # Angled rain-flapper cap at top of exhaust pipe (y=2..3)
    c.hline(10, 14, 3, st[5])
    c.hline(11, 13, 2, wh[6])

    # 3) Front Olive-Gray Cabinet Elevation (y=12..24, x=4..43)
    c.rect(4, 13, 43, 24, ms[2])
    c.hline(4, 43, 12, fg[5])  # roof drip edge
    c.hline(4, 43, 13, fg[1])  # under-roof seam shadow
    c.vline(4, 13, 24, fg[4])
    c.vline(43, 13, 24, fg[1])

    # Left Intake Bay: Dark acoustic louver vents (x=6..16, y=15..22)
    c.rect(6, 15, 16, 22, fg[2])
    for ly in range(16, 22, 2):
        c.hline(7, 15, ly, fg[1])
        c.hline(7, 15, ly + 1, ms[3])

    # Center Double Service Doors with Black T-Latches & High-Voltage Hazard Decal (x=18..31, y=14..23)
    c.frame(18, 14, 24, 23, fg[2])
    c.frame(25, 14, 31, 23, fg[2])
    c.px(23, 19, kr[1])
    c.px(26, 19, kr[1])
    # Yellow high-voltage warning triangle on left door (x=20..22, y=16..18)
    c.px(21, 16, yl[5])
    c.hline(20, 22, 17, yl[4])

    # Right Control Panel Window & Emergency-Stop Mushroom Button (x=33..41, y=14..23)
    c.frame(33, 14, 41, 23, fg[2])
    c.rect(35, 15, 39, 18, kr[1])   # digital status screen bezel
    c.rect(36, 20, 37, 21, rd[4])   # red E-stop button
    c.px(36, 20, yl[4])

    c.outline_silhouette(kr[0], 1, 1, 46, 29)
    c.shadow_under(4, 45, 28, 30, sh)

    # Glowing green standby status telemetry LED inside control window (after outline)
    c.hline(36, 38, 16, gr[5])
    c.px(36, 16, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-fac-bar (3x2 = 48x32, Class B)
# Interlocking yellow plastic campus maintenance safety barrier fence with striped warning sign.
# ---------------------------------------------------------------------------
def make_fac_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    kr = R["kuro"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy black recycled-rubber 3/4 swivel base feet (y=26..29)
    for fx in (5, 21, 38):
        c.rect(fx, 26, fx + 4, 28, kr[2])
        c.hline(fx, fx + 4, 26, kr[4])
        c.hline(fx - 1, fx + 5, 28, kr[1])

    # Twin Interlocking Molded Yellow HDPE Safety Barrier Panels (left x=3..23, right x=24..44, y=8..25)
    for px0, px1 in ((3, 22), (25, 44)):
        # 3/4 Molded tubular top rail (y=8..10) & bottom rail (y=23..25)
        c.rect(px0, 8, px1, 10, yl[4])
        c.hline(px0 + 1, px1 - 1, 8, yl[5])
        c.rect(px0, 23, px1, 25, yl[3])
        c.hline(px0, px1, 23, yl[4])
        # Outer vertical end posts
        c.rect(px0, 8, px0 + 1, 26, yl[4])
        c.vline(px0, 9, 25, yl[5])
        c.rect(px1 - 1, 8, px1, 26, yl[3])
        # Vertical safety grille balusters (leaving crisp transparent gaps between bars!)
        for bx in range(px0 + 4, px1 - 2, 3):
            c.vline(bx, 14, 22, yl[4])
            c.vline(bx + 1, 14, 22, yl[3])

        # Bold Diagonal Yellow-and-Dark-Charcoal Reflective Hazard Chevron Band (y=11..13)
        for sx in range(px0 + 2, px1 - 1):
            for sy in range(11, 14):
                stripe = ((sx + sy) // 2) % 2 == 0
                c.px(sx, sy, yl[5] if stripe else kr[1])

    # Interlocking coupler hooks joining the two panels in center (x=23..24)
    c.hline(22, 25, 11, yl[4])
    c.hline(22, 25, 21, yl[3])

    # Central Clip-On Maintenance Warning Sign Plate (x=18..29, y=14..21)
    c.rect(18, 14, 29, 21, wh[6])
    c.frame(18, 14, 29, 21, rd[3])
    # Red/orange hazard exclamation triangle & dark text bars on sign
    c.px(21, 16, rd[4])
    c.hline(20, 22, 17, rd[4])
    c.hline(19, 23, 18, og[4])
    c.px(21, 17, wh[6])
    c.hline(24, 27, 16, kr[2])
    c.hline(24, 27, 18, kr[2])
    c.hline(20, 27, 19, kr[1])

    # Clip-on Amber Safety Beacon Lamp housing atop left post (x=5..7, y=5..7)
    c.rect(5, 6, 7, 7, kr[2])
    c.rect(5, 5, 7, 6, og[4])

    c.outline_silhouette(kr[0], 1, 3, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)

    # Glowing amber safety beacon flash drawn AFTER outline_silhouette
    c.px(6, 5, wh[6])
    c.px(5, 5, yl[5])
    c.px(7, 5, og[5])
    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-fac-lad (2x3 = 32x48, Class B)
# Tall brushed aluminum A-frame maintenance stepladder with tool tray and yellow caution label.
# ---------------------------------------------------------------------------
def make_fac_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["steel"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    kr = R["kuro"]
    sh = R["asphalt"][0]

    # Rear A-frame stabilizer legs splayed toward back-right (3/4 perspective depth: y=7..41)
    c.line(12, 7, 19, 41, st[3])
    c.line(18, 7, 26, 41, st[2])
    c.line(19, 7, 27, 41, st[3])
    # Rear horizontal cross-struts & X-brace
    c.hline(15, 22, 20, st[2])
    c.hline(18, 25, 33, st[2])
    c.line(16, 21, 25, 32, st[2])
    c.line(22, 21, 18, 32, st[2])
    # Rubber feet on rear legs
    c.rect(18, 41, 20, 42, kr[2])
    c.rect(26, 41, 28, 42, kr[2])

    # Locking Folding Metal Spreader Hinge Bars & Fold-Out Utility Paint/Tool Shelf (y=15..24)
    c.hline(10, 21, 24, st[4])
    c.px(16, 24, wh[6])  # hinge rivet
    # Fold-out right utility tray (x=15..22, y=14..16) holding a blue hardware/paint tin
    c.rect(15, 15, 22, 16, yl[4])
    c.hline(15, 22, 15, yl[5])
    c.rect(18, 12, 21, 15, bl[4])
    c.hline(18, 21, 12, st[6])

    # Front Climbing Brushed-Aluminum Channel Rails splayed forward-left (y=6..44)
    # Left front rail: (10, 6) -> (5, 44); Right front rail: (18, 6) -> (14, 44)
    for step_y in range(6, 45):
        t = (step_y - 6) / 38.0
        xl = int(round(10 - 5 * t))
        xr = int(round(18 - 4 * t))
        c.px(xl, step_y, wh[6])
        c.px(xl + 1, step_y, st[5])
        c.px(xr, step_y, st[6])
        c.px(xr + 1, step_y, st[4])
        # Yellow safety caution label sticker on upper-left rail (y=13..17)
        if 13 <= step_y <= 17:
            c.px(xl + 1, step_y, yl[4])

    # 6 Ribbed 3/4 Horizontal Aluminum Step Treads across front rails
    for sy in (11, 17, 23, 29, 35, 41):
        t = (sy - 6) / 38.0
        xl = int(round(10 - 5 * t))
        xr = int(round(18 - 4 * t))
        c.hline(xl, xr + 1, sy, wh[6])
        c.hline(xl, xr + 1, sy + 1, st[4])

    # Non-slip black rubber boot feet on front rails (y=43..45)
    c.rect(4, 43, 6, 45, kr[2])
    c.rect(13, 43, 15, 45, kr[2])

    # Molded Bright-Yellow 3/4 Top Tool-Tray Cap (x=9..19, y=4..7) + Screwdriver Handle protruding
    c.rect(9, 4, 19, 7, yl[4])
    c.hline(10, 18, 4, yl[5])
    c.hline(9, 19, 7, R["orange"][3])
    # Red-handled screwdriver slotted in top cap hole
    c.vline(13, 2, 4, rd[4])
    c.px(13, 2, wh[6])

    c.outline_silhouette(kr[0], 2, 1, 29, 46)
    c.shadow_under(5, 17, 45, 46, sh)
    c.shadow_under(19, 29, 42, 43, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-fac-hse (2x2 = 32x32, Class B)
# Rolling steel garden hose reel cart wound with coiled green watering hose and brass spray nozzle.
# ---------------------------------------------------------------------------
def make_fac_hse() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    gr = R["green"]
    fl = R["foliage"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear recessed rubber tire (cx=12, cy=24) & Tubular Steel Push-Handle Arch (x=9..21, y=3..13)
    c.ellipse(12.0, 24.0, 2.8, 2.8, kr[1])
    c.px(12, 24, st[4])
    c.vline(9, 4, 15, st[5])
    c.vline(21, 4, 15, st[4])
    c.hline(10, 20, 3, kr[2])   # dark foam top handlebar grip
    c.hline(10, 20, 4, kr[3])

    # Front U-shaped steel stabilizer foot on left (x=7..10, y=24..28)
    c.vline(8, 23, 28, st[5])
    c.hline(7, 10, 28, kr[2])

    # Left Circular Steel Drum Reel Flange (back/left side: cx=10, cy=17)
    c.ellipse(10.0, 17.0, 4.5, 6.2, st[4])
    c.ellipse_ring(10.0, 17.0, 4.5, 6.2, st[6], steps=36)

    # Thick Coiled Emerald-Green Watering Hose Drum (x=10..20, y=11..23 -> 5 distinct hose coils!)
    for hx in range(10, 21):
        is_groove = (hx - 10) % 2 == 1
        c.vline(hx, 11, 23, gr[3] if not is_groove else gr[1])
        c.vline(hx, 11, 14, gr[5] if not is_groove else gr[2])
        c.px(hx, 12, fl[6] if not is_groove else gr[3])

    # Right Circular Steel Drum Reel Flange + Winding Hand-Crank on right (cx=21, cy=17)
    c.ellipse(21.0, 17.0, 4.2, 6.0, st[3])
    c.ellipse_ring(21.0, 17.0, 4.2, 6.0, st[5], steps=36)
    c.px(21, 17, wh[6])
    # Winding crank arm & yellow spinner knob (x=22..27, y=16..19)
    c.hline(22, 25, 17, st[6])
    c.vline(25, 17, 19, st[5])
    c.rect(26, 18, 27, 19, yl[4])
    c.px(26, 18, yl[5])

    # Foreground Right Rugged Rubber Cart Wheel (cx=21.5, cy=25.5, r=3.4)
    c.ellipse(21.5, 25.5, 3.4, 3.4, kr[1])
    c.ellipse(21.5, 25.5, 2.5, 2.5, kr[2])
    c.ellipse(21.5, 25.5, 1.2, 1.2, st[5])
    c.px(21, 25, wh[6])

    # Trailing Green Hose End & Solid Brass Pistol Spray Nozzle on front-left ground (x=3..9, y=22..28)
    c.line(11, 22, 6, 25, gr[4])
    c.line(6, 25, 4, 27, gr[5])
    # Gleaming brass spray nozzle tip
    c.hline(3, 5, 27, yl[4])
    c.px(3, 27, yl[5])
    c.px(4, 28, ch[5])

    c.outline_silhouette(kr[0], 1, 2, 29, 30)
    c.shadow_under(4, 26, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-fac-mnh (1x1 = 16x16, Class A, decal=True)
# Flat round weathered cast-iron campus utility manhole cover embossed with geometric ring pattern.
# ---------------------------------------------------------------------------
def make_fac_mnh() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    ib = R["ibushi"]
    ch = R["cha"]

    # Flat flush street cast-iron manhole collar & lid (NO vertical height, NO cast drop shadow!)
    # Outer embedded iron collar ring (cx=7.5, cy=7.5, rx=6.3, ry=5.8)
    c.ellipse(7.5, 7.5, 6.4, 5.9, ib[1])
    c.ellipse(7.5, 7.5, 5.5, 5.0, ib[2])
    # Top-left flush bevel sheen on cast-iron rim
    for hx, hy in ((4, 3), (5, 2), (6, 2), (7, 2), (3, 4), (2, 5), (2, 6)):
        c.px(hx, hy, ib[4])

    # Concentric embossed waffle-tread geometric ring & cardinal spokes
    c.ellipse_ring(7.5, 7.5, 4.0, 3.6, ib[3], steps=32)
    for gx in range(4, 12, 2):
        for gy in range(4, 12, 2):
            dx = gx - 7.5
            dy = gy - 7.5
            if 3.5 <= (dx * dx + dy * dy) <= 18.0:
                c.px(gx, gy, ch[2] if (gx + gy) % 4 == 0 else ib[3])

    # Twin utility pry-bar keyholes on left & right edges
    c.px(3, 7, ib[0])
    c.px(12, 8, ib[0])

    # Central embossed weathered bronze-iron campus crest medallion (x=6..9, y=6..9)
    c.rect(6, 6, 9, 9, ch[2])
    c.hline(6, 8, 6, ch[4])
    c.px(7, 7, ib[4])
    c.px(8, 8, ib[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-fac-wth", 2, 3, "Class B", make_fac_wth),
    ("mc-w03-fac-grh", 3, 2, "Class B", make_fac_grh),
    ("mc-w03-fac-dlv", 2, 2, "Class B", make_fac_dlv),
    ("mc-w03-fac-box", 3, 3, "Class B", make_fac_box),
    ("mc-w03-fac-mow", 2, 2, "Class B", make_fac_mow),
    ("mc-w03-fac-gen", 3, 2, "Class B", make_fac_gen),
    ("mc-w03-fac-bar", 3, 2, "Class B", make_fac_bar),
    ("mc-w03-fac-lad", 2, 3, "Class B", make_fac_lad),
    ("mc-w03-fac-hse", 2, 2, "Class B", make_fac_hse),
    ("mc-w03-fac-mnh", 1, 1, "Class A (decal)", make_fac_mnh),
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
        "MC03 Modern Campus - Batch mc03_b08 Facilities, Delivery & Grounds (4x QA | fable-city.json)",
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

    verify_against_catalog("mc03_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
