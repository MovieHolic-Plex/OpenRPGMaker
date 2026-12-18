#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b07.

Slug: gm01_victorian_manor_salon / Batch: gm01_b07
Title: 고딕 주방·와인 저장고·은식기 찬장·구리 솥·포도주 통 (10)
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
# 1. gm-w01-kit-stv (4x3 = 64x48, Class A)
# Heavy riveted cast-iron manor kitchen range glowing red-orange with copper pots on top.
# ---------------------------------------------------------------------------
def make_kit_stv() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    ch = R["cha"]
    rd = R["red"]
    cr = R["cream"]

    # Heavy cast-iron flue chimney rising at back-center (x=27..36, y=2..14)
    c.rect(27, 4, 36, 14, kr[2])
    c.vline(28, 4, 13, kr[4])
    c.vline(29, 4, 13, kr[3])
    c.vline(35, 4, 13, kr[1])
    c.ellipse(31.5, 4.0, 4.5, 1.8, kr[3])  # ellipse pipe collar cap
    c.ellipse(31.5, 4.0, 3.0, 1.0, kr[0])
    c.hline(27, 36, 9, ch[5])  # brass damper band
    c.px(37, 9, ch[6])  # damper key

    # Raised iron warming splashback at rear of stove (x=5..58, y=10..13)
    c.rect(5, 10, 58, 13, kr[2])
    c.hline(5, 58, 10, st[4])

    # 8px deep 3/4 flat cast-iron cooking hob top plane (x=4..59, y=13..20)
    c.rect(4, 13, 59, 20, kr[2])
    c.hline(4, 59, 13, kr[4])
    c.hline(4, 59, 20, st[4])  # crisp front hob edge
    c.hline(4, 59, 21, kr[0])  # eave shadow

    # Circular iron burner rings on hob (glowing amber crack under kettle/pot)
    c.ellipse(15.0, 16.5, 5.5, 2.0, kr[1])
    c.ellipse_ring_pts = [(15, 15), (15, 18)]
    c.ellipse(47.0, 17.0, 5.0, 1.8, kr[3])

    # Large gleaming copper stockpot on left-center hob (x=10..22, y=8..18)
    c.rect(11, 11, 21, 17, og[3])
    c.vline(12, 11, 17, og[4])
    c.vline(13, 11, 17, ch[7])
    c.vline(20, 11, 17, og[1])
    c.ellipse(16.0, 17.0, 5.0, 1.6, og[3])
    c.ellipse(16.0, 11.0, 5.2, 1.8, og[4])  # copper lid ellipse
    c.ellipse(15.5, 10.8, 3.2, 1.0, ch[7])
    c.hline(15, 17, 9, ch[6])  # brass lid loop
    c.hline(9, 10, 13, kr[3])  # side pot handles
    c.hline(22, 23, 13, kr[3])

    # Medium copper saucepan with long iron handle on right hob (x=41..55, y=10..18)
    c.rect(42, 13, 50, 17, og[3])
    c.vline(43, 13, 17, og[5])
    c.vline(49, 13, 17, og[2])
    c.ellipse(46.0, 13.0, 4.2, 1.5, cr[4])  # simmering cream/broth inside open pan
    c.ellipse(46.0, 13.0, 4.2, 1.5, og[4])
    c.ellipse(46.0, 13.2, 3.0, 0.9, cr[5])
    c.line(50, 13, 56, 11, kr[3])  # angled long iron handle

    # Front elevation of riveted cast-iron range (x=5..58, y=22..43)
    c.rect(5, 22, 58, 43, kr[1])
    c.vline(5, 22, 43, kr[3])
    c.vline(58, 22, 43, kr[0])

    # Polished steel towel handrail mounted across front (y=22..23) with folded linen cloth
    c.hline(7, 56, 22, st[5])
    c.px(7, 22, ch[6])
    c.px(31, 22, ch[6])
    c.px(56, 22, ch[6])
    c.rect(34, 22, 39, 28, cr[5])  # hanging white kitchen towel
    c.vline(39, 22, 28, cr[3])
    c.hline(34, 39, 27, rd[3])  # red stripe on towel

    # Left firebox chamber with iron bars (x=8..21, y=25..39) — glowing coals added AFTER outline
    c.frame(8, 25, 21, 39, st[3])
    c.rect(9, 26, 20, 38, og[0])
    # Small ash drawer below firebox
    c.frame(8, 40, 21, 42, kr[3])
    c.hline(13, 16, 41, ch[5])

    # Center & right riveted double baking oven doors (x=24..40 and x=42..55, y=25..41)
    for ox0, ox1 in ((24, 39), (42, 55)):
        c.rect(ox0, 25, ox1, 41, kr[2])
        c.frame(ox0, 25, ox1, 41, st[3])
        c.frame(ox0 + 2, 27, ox1 - 2, 39, kr[1])
        # Steel corner rivets
        for rx in (ox0 + 1, ox1 - 1):
            for ry in (26, 40):
                c.px(rx, ry, st[5])
        # Brass latch handle & round temperature dial plaque
        c.rect(ox0 + 1, 32, ox0 + 2, 34, ch[6])
        cx_mid = (ox0 + ox1) // 2
        c.rect(cx_mid - 1, 31, cx_mid + 1, 33, cr[4])
        c.px(cx_mid, 32, ch[4])

    # Heavy cast-iron bracket feet (y=43..45)
    for fx in (5, 28, 54):
        c.rect(fx, 43, fx + 4, 45, kr[2])
        c.hline(fx, fx + 4, 43, st[3])

    c.outline_silhouette(kr[0], 3, 2, 60, 46)
    c.shadow_under(6, 59, 45, 46, kr[0])

    # Roaring amber-crimson firebox glow & iron grate bars drawn AFTER outlining
    c.rect(10, 28, 19, 37, rd[2])
    c.rect(11, 30, 18, 37, og[3])
    c.rect(12, 32, 17, 36, og[4])
    c.hline(13, 16, 34, og[5])
    c.px(13, 29, og[4])
    c.px(16, 28, og[5])
    # Vertical iron grate bars across glowing fire
    for gx in (11, 14, 17):
        c.vline(gx, 26, 38, kr[1])

    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-kit-tbl (4x2 = 64x32, Class B)
# Thick oak-and-marble scullery prep table with cleaver, garlic braids, and iron skillet.
# ---------------------------------------------------------------------------
def make_kit_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sn = R["stone"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    fl = R["foliage"]

    # Lower slatted oak pot shelf & 4 stout oak legs (x=5..58, y=19..29)
    c.rect(7, 24, 56, 26, dw[2])
    c.hline(7, 56, 24, wd[3])
    # Copper bowl & stone crock sitting on lower shelf
    c.rect(16, 21, 22, 24, og[3])
    c.hline(17, 21, 21, og[4])
    c.rect(40, 20, 45, 24, sn[3])

    # Thick oak front apron with 2 scullery drawers (x=4..59, y=16..20)
    c.rect(4, 16, 59, 20, wd[2])
    c.frame(10, 17, 28, 19, dw[1])
    c.hline(18, 20, 18, ch[6])
    c.frame(35, 17, 53, 19, dw[1])
    c.hline(43, 45, 18, ch[6])

    # Four heavy square oak legs (y=17..29)
    for lx in (5, 55):
        c.rect(lx, 17, lx + 3, 29, wd[2])
        c.vline(lx, 17, 28, wd[4])
        c.vline(lx + 3, 17, 28, dw[1])
    # Back legs peeking inside shelf
    c.rect(10, 20, 12, 27, dw[1])
    c.rect(51, 20, 53, 27, dw[1])

    # 10px deep 3/4 cool white-marble prep slab top (x=3..60, y=5..14) + 2px marble front edge (y=14..15)
    c.rect(3, 5, 60, 13, wh[4])
    c.hline(3, 60, 5, wh[6])
    # Subtle diagonal grey marble veins
    c.line(9, 6, 16, 12, sn[4])
    c.line(34, 6, 41, 11, sn[4])
    c.line(48, 7, 54, 12, sn[5])
    c.hline(3, 60, 14, wh[5])
    c.hline(3, 60, 15, sn[3])

    # Props on marble slab:
    # 1) Oak butcher cutting board (x=20..36, y=7..12) with marbled roast meat & heavy steel cleaver
    c.rect(20, 7, 36, 12, fw[3])
    c.hline(20, 36, 12, wd[2])
    # Raw crimson roast beef with fat marbling
    c.ellipse(25.5, 9.5, 3.8, 2.0, rd[2])
    c.ellipse(25.0, 9.0, 2.5, 1.2, rd[3])
    c.hline(24, 26, 9, cr[5])
    # Steel butcher cleaver embedded/resting on right of board
    c.rect(30, 8, 34, 10, st[5])
    c.hline(30, 34, 8, wh[6])
    c.hline(35, 37, 9, dw[2])  # wooden handle

    # 2) Cast-iron skillet on right (x=43..54, y=7..12) with herbs
    c.ellipse(47.5, 9.8, 4.5, 2.3, kr[1])
    c.ellipse(47.5, 9.8, 3.3, 1.5, kr[2])
    c.line(52, 9, 57, 7, kr[2])  # skillet handle
    c.px(47, 9, og[4])
    c.px(48, 10, fl[4])

    # 3) Spice jars, rosemary sprig & garlic bulbs on left + braided garlic hanging over left edge!
    c.rect(8, 6, 11, 10, ch[4])  # spice jar
    c.hline(8, 11, 6, og[4])
    c.line(13, 11, 17, 8, fl[3])  # herb sprig
    c.px(14, 10, fl[5])
    # Hanging garlic braid draping down front-left corner (x=6..9, y=11..22)
    for gy in range(11, 22, 2):
        c.rect(7, gy, 8, gy + 1, cr[5])
        c.px(6, gy + 1, cr[3])
    c.px(7, 10, ch[5])

    c.outline_silhouette(dw[0], 2, 4, 61, 30)
    c.shadow_under(5, 59, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-kit-cop (3x2 = 48x32, Class B, hang=true)
# Forged-iron wall rack hanging graduated gleaming copper saucepans and ladles.
# ---------------------------------------------------------------------------
def make_kit_cop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    ch = R["cha"]
    cr = R["cream"]

    # Forged black wrought-iron wall bar (x=4..43, y=4..7, 2px top edge for 3/4 depth)
    c.rect(4, 5, 43, 7, kr[2])
    c.hline(4, 43, 5, st[4])
    # Ornate gothic iron wall mounting brackets at ends
    for bx in (5, 41):
        c.rect(bx, 3, bx + 1, 9, kr[3])
        c.px(bx, 3, ch[6])  # brass wall bolt

    # Steel S-hooks along iron rail
    hook_xs = (12, 23, 32, 38, 42)
    for hx in hook_xs:
        c.vline(hx, 5, 9, st[5])

    # Three graduated gleaming copper saucepans hanging flat against wall:
    # Pan 1 (large, cx=12, cy=20, r=5.5), Pan 2 (medium, cx=23, cy=19, r=4.4), Pan 3 (small, cx=32, cy=17.5, r=3.4)
    pans = [
        (12, 21, 5.5),
        (23, 19, 4.4),
        (32, 18, 3.4),
    ]
    for hx, cy, rad in pans:
        # Forged iron handle riveted to pan top
        c.vline(hx, 8, int(cy - rad + 1), kr[2])
        c.vline(hx - 1, 9, int(cy - rad + 1), st[3])
        # Outer copper rim & gleaming domed copper base facing front
        c.ellipse(hx, cy, rad, rad, og[2])
        c.ellipse(hx - 0.4, cy - 0.4, rad - 0.8, rad - 0.8, og[3])
        c.ellipse(hx - 1.2, cy - 1.2, rad * 0.55, rad * 0.55, og[4])
        c.ellipse(hx - 1.8, cy - 1.8, max(1.0, rad * 0.28), max(1.0, rad * 0.28), ch[7])
        # Brass handle rivet plate
        c.hline(hx - 1, hx + 1, int(cy - rad + 1), ch[6])

    # Copper soup ladle (x=38) & slotted brass skimmer spoon (x=42)
    c.vline(38, 8, 21, st[4])
    c.ellipse(38.0, 23.0, 2.2, 2.0, og[3])
    c.px(37, 22, cr[5])  # tin-lined ladle bowl glint
    c.px(38, 23, og[5])

    c.vline(42, 8, 20, st[4])
    c.ellipse(42.0, 22.0, 2.0, 2.3, ch[6])
    c.px(42, 22, kr[1])  # skimmer perforations

    # Wall-hung outline only (NO floor ground shadow!)
    c.outline_silhouette(kr[0], 3, 2, 45, 29)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-kit-csk (4x3 = 64x48, Class A)
# Row of massive dark iron-banded vintage wine barrels resting on cellar stone cradles.
# ---------------------------------------------------------------------------
def make_kit_csk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    sn = R["stone"]
    ch = R["cha"]
    rd = R["red"]
    kn = R["kinari"]

    # Carved cellar slate stone cradle blocks along floor (x=4..59, y=35..44)
    c.rect(4, 37, 59, 44, sn[1])
    c.hline(4, 59, 37, sn[3])

    # Three massive horizontal oak wine barrels side-by-side (3/4 top stave cylinder + round front head)
    barrel_centers = (13, 31, 49)
    for idx, cx in enumerate(barrel_centers):
        # Stone cradle feet flanking each barrel
        c.rect(cx - 8, 36, cx - 5, 44, sn[2])
        c.hline(cx - 8, cx - 5, 36, sn[4])
        c.rect(cx + 5, 36, cx + 8, 44, sn[1])
        c.hline(cx + 5, cx + 8, 36, sn[3])

        # Rounded 3/4 top barrel stave body extending back (y=10..26, width rx=8)
        for y in range(10, 27):
            # Slight barrel bilge (wider in middle y=16..20)
            bilge = 8 if 13 <= y <= 22 else 7
            for dx in range(-bilge, bilge + 1):
                x = cx + dx
                if dx <= -5:
                    col = wd[3]
                elif dx <= -1:
                    col = fw[3] if y <= 16 else wd[4]
                elif dx <= 3:
                    col = wd[3]
                else:
                    col = dw[2]
                c.px(x, y, col)
            # Horizontal stave seam grooves
            if y in (12, 16, 20):
                c.px(cx - 4, y, dw[2])
                c.px(cx + 3, y, dw[1])

        # Back & mid dark-iron riveted hoop bands curving across the top plane (y=12..13 and y=18..19)
        for hy in (12, 18):
            bw = 7 if hy == 12 else 8
            c.hline(cx - bw, cx + bw, hy, kr[2])
            c.hline(cx - bw + 2, cx + 1, hy, st[3])  # top-left metallic highlight
            c.px(cx - 2, hy + 1, st[5])  # iron rivet

        # Circular front barrel head (cx, cy=29, rx=8, ry=8.5)
        c.ellipse(cx, 29.0, 8.0, 8.5, kr[2])  # front iron chime hoop
        c.ellipse(cx, 29.0, 7.0, 7.5, wd[3])  # wooden chime bevel
        c.ellipse(cx, 29.2, 5.6, 6.0, dw[2])  # recessed oak head face
        # Vertical plank lines on recessed circular head
        for hx_off in (-3, 0, 3):
            c.vline(cx + hx_off, 24, 34, dw[1])
        c.hline(cx - 4, cx + 4, 27, wd[2])  # crossbar reinforcement beam
        c.hline(cx - 4, cx + 4, 28, dw[3])

        # Vintage crimson-wax bung / cellar crest & gleaming brass tap spigot at bottom center
        c.px(cx, 26, rd[3])
        if idx == 1:
            # Chalk vintage mark '84' hint on center cask
            c.px(cx - 2, 25, kn[4])
            c.px(cx + 2, 25, kn[4])
        c.rect(cx - 1, 32, cx + 1, 34, ch[5])
        c.px(cx, 31, ch[7])  # T-handle tap
        c.px(cx, 35, rd[3])  # single ruby wine drop on tap tip!

    # Dusty cellar cobwebs stretched between barrel crevices (x=20..24, x=38..42, top-left corner)
    for wx in (22, 40):
        c.line(wx - 3, 13, wx + 3, 13, kn[3])
        c.line(wx - 2, 15, wx + 2, 15, sn[4])
        c.line(wx, 11, wx, 17, kn[2])
        c.px(wx - 1, 14, kn[4])

    c.outline_silhouette(dw[0], 3, 9, 60, 46)
    c.shadow_under(5, 59, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-kit-rck (3x3 = 48x48, Class A)
# Tall wooden cellar wine rack packed with dusty dark-green and crimson-sealed bottles.
# ---------------------------------------------------------------------------
def make_kit_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    fl = R["foliage"]
    gr = R["green"]
    rd = R["red"]
    mp = R["maple"]
    kn = R["kinari"]
    kr = R["kuro"]

    # 6px deep 3/4 dark-oak top shelf (x=5..42, y=4..9)
    c.rect(5, 4, 42, 9, wd[2])
    c.hline(5, 42, 4, wd[4])
    c.hline(6, 41, 5, wd[3])
    c.hline(5, 42, 9, fw[3])  # crisp front lip
    c.hline(5, 42, 10, dw[0])  # eave shadow

    # Resting horizontally on top shelf: a vintage emerald wine bottle & dusty parchment tag
    c.rect(11, 5, 20, 7, gr[2])
    c.hline(12, 19, 5, gr[4])
    c.rect(21, 6, 23, 7, rd[3])  # crimson wax neck
    c.rect(30, 6, 35, 7, kn[4])  # cellar ledger slip

    # Front elevation of tall wooden cellar wine rack (x=6..41, y=11..43)
    c.rect(6, 11, 41, 43, dw[1])
    c.vline(6, 11, 43, wd[3])
    c.vline(7, 11, 43, wd[2])
    c.vline(40, 11, 43, dw[2])
    c.vline(41, 11, 43, dw[0])

    # Lattice grid: 5 columns x 5 rows of wine cubbies (x=9..38, y=13..41)
    col_xs = (9, 15, 21, 27, 33)
    row_ys = (13, 19, 25, 31, 37)

    # Wooden shelf dividers
    for ry in row_ys:
        c.hline(8, 39, ry - 1, wd[2])
    c.hline(8, 39, 42, wd[2])
    for cx_div in (14, 20, 26, 32):
        c.vline(cx_div, 12, 42, wd[2])

    # Fill cubbies with horizontal dark-green / dark-amber bottles facing neck-forward with crimson wax seals
    empty_slots = {(0, 3), (2, 1), (4, 4)}
    for r_i, ry in enumerate(row_ys):
        for c_i, cx in enumerate(col_xs):
            c.rect(cx, ry, cx + 4, ry + 4, dw[0])  # deep cubby shadow
            if (r_i, c_i) in empty_slots:
                continue
            # Dark green glass shoulder rounding inside cubby
            b_col = gr[2] if (r_i + c_i) % 2 == 0 else fl[2]
            b_hi = gr[4] if (r_i + c_i) % 2 == 0 else fl[4]
            c.rect(cx + 1, ry + 1, cx + 3, ry + 3, b_col)
            c.px(cx + 1, ry + 1, b_hi)  # dusty shoulder glint
            # Protruding crimson or burgundy wax-sealed bottle neck in center
            seal = rd[3] if (r_i * 3 + c_i) % 2 == 0 else mp[3]
            c.px(cx + 2, ry + 2, seal)
            if (r_i + c_i) % 4 == 0:
                c.px(cx + 3, ry + 1, kn[3])  # cellar dust fleck

    # Dusty cobweb in top-right rack corner
    c.line(36, 11, 40, 15, kn[3])
    c.px(38, 12, kn[4])

    # Heavy oak plinth feet (y=43..45)
    c.rect(5, 43, 42, 44, wd[2])
    c.rect(5, 44, 9, 45, dw[2])
    c.rect(38, 44, 42, 45, dw[2])

    c.outline_silhouette(dw[0], 4, 3, 43, 46)
    c.shadow_under(6, 43, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-kit-shf (3x3 = 48x48, Class A)
# Dark-wood butler's pantry cupboard stacked with crisp white plates and pewter tankards.
# ---------------------------------------------------------------------------
def make_kit_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    wh = R["white"]
    bl = R["blue"]
    ib = R["ibushi"]
    st = R["steel"]
    ch = R["cha"]
    kr = R["kuro"]

    # Upper pantry hutch 5px deep 3/4 top cornice (x=6..41, y=3..7)
    c.rect(6, 3, 41, 7, fw[2])
    c.hline(6, 41, 3, fw[4])
    c.hline(6, 41, 7, fw[3])
    c.hline(6, 41, 8, dw[0])  # eave shadow

    # Upper open display shelves (x=7..40, y=9..25)
    c.rect(7, 9, 40, 25, dw[1])
    c.vline(7, 9, 25, wd[3])
    c.vline(8, 9, 25, wd[2])
    c.vline(39, 9, 25, wd[2])
    c.vline(40, 9, 25, dw[1])
    c.hline(9, 38, 17, wd[3])  # middle shelf plank
    c.hline(9, 38, 18, dw[0])

    # Top shelf (y=10..16): gleaming upright silver serving platters & porcelain soup tureen
    c.ellipse(14.0, 13.0, 3.5, 3.2, st[4])
    c.ellipse(13.8, 12.8, 2.2, 2.0, st[6])
    c.ellipse(23.5, 13.0, 3.8, 3.2, st[5])
    c.ellipse(23.2, 12.6, 2.3, 1.8, wh[6])
    # Porcelain tureen on right
    c.rect(31, 12, 36, 16, wh[5])
    c.hline(30, 37, 13, bl[3])
    c.hline(32, 35, 11, wh[6])

    # Lower open shelf (y=19..24): stacked crisp white plates & row of pewter tankards
    # Two plate stacks on left
    for px0 in (10, 18):
        for py in range(20, 25):
            c.hline(px0, px0 + 5, py, wh[6] if py % 2 == 0 else wh[3])
        c.hline(px0 + 1, px0 + 4, 20, bl[4])
    # Three pewter tankards on right
    for tx in (27, 31, 35):
        c.rect(tx, 20, tx + 2, 24, ib[4])
        c.vline(tx, 20, 24, ib[6])
        c.px(tx + 3, 21, ib[3])  # mug handle
        c.px(tx + 3, 23, ib[3])

    # Protruding lower sideboard counter (x=4..43, y=25..29) — 5px 3/4 top ledge!
    c.rect(4, 25, 43, 29, fw[2])
    c.hline(4, 43, 25, fw[4])
    c.hline(4, 43, 29, fw[3])
    c.hline(4, 43, 30, dw[0])
    # Silver tray & teapot resting on counter right
    c.hline(30, 39, 27, st[5])
    c.rect(33, 24, 36, 27, st[6])

    # Lower cupboard front elevation: 2 drawers + 2 paneled doors (x=5..42, y=31..44)
    c.rect(5, 31, 42, 43, wd[2])
    c.vline(5, 31, 43, wd[4])
    c.vline(42, 31, 43, dw[1])

    # Twin cutlery drawers (y=31..34)
    c.frame(7, 31, 22, 34, dw[1])
    c.hline(14, 15, 32, ch[6])
    c.frame(25, 31, 40, 34, dw[1])
    c.hline(32, 33, 32, ch[6])

    # Twin paneled cupboard doors (y=35..42)
    c.frame(7, 35, 22, 42, fw[3])
    c.rect(9, 37, 20, 40, dw[2])
    c.px(21, 38, ch[6])
    c.frame(25, 35, 40, 42, fw[3])
    c.rect(27, 37, 38, 40, dw[2])
    c.px(26, 38, ch[6])

    # Plinth & bracket feet (y=43..45)
    c.rect(4, 43, 43, 44, dw[2])
    c.rect(4, 44, 8, 45, dw[1])
    c.rect(39, 44, 43, 45, dw[1])

    c.outline_silhouette(dw[0], 3, 2, 44, 46)
    c.shadow_under(5, 44, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-kit-ice (2x3 = 32x48, Class A)
# Heavy oak manor icebox fitted with brass latch hinges and insulated double doors.
# ---------------------------------------------------------------------------
def make_kit_ice() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    st = R["steel"]
    gl = R["glass"]
    kr = R["kuro"]

    # 6px deep 3/4 insulated oak top lid (x=5..26, y=5..10)
    c.rect(5, 5, 26, 10, ch[4])
    c.hline(5, 26, 5, ch[6])
    c.hline(6, 25, 6, ch[5])
    # Brass corner reinforcement plates on top lid
    c.rect(5, 5, 7, 6, og[4])
    c.rect(24, 5, 26, 6, og[4])
    c.rect(5, 9, 7, 10, og[4])
    c.rect(24, 9, 26, 10, og[4])
    c.hline(5, 26, 10, ch[6])  # front overhang lip
    c.hline(5, 26, 11, dw[1])  # eave shadow

    # Heavy oak body front elevation (x=6..25, y=12..42)
    c.rect(6, 12, 25, 42, ch[3])
    c.vline(6, 12, 42, ch[5])
    c.vline(25, 12, 42, ch[1])

    # Upper full-width ice-block chamber door (x=8..23, y=13..23)
    c.frame(8, 13, 23, 23, dw[1])
    c.rect(9, 14, 22, 22, ch[4])
    c.frame(10, 15, 21, 21, ch[2])
    # Brass nameplate centered on upper door
    c.rect(14, 17, 17, 18, og[4])
    c.px(15, 17, ch[7])
    # Heavy brass strap hinges on left & compression latch on right
    c.hline(6, 10, 15, og[4])
    c.px(7, 15, ch[7])
    c.hline(6, 10, 21, og[4])
    c.px(7, 21, ch[7])
    c.rect(21, 17, 24, 19, og[4])
    c.px(22, 17, ch[7])

    # Lower twin insulated cold-storage doors (left x=8..15, right x=16..23, y=25..39)
    c.frame(8, 25, 15, 39, dw[1])
    c.rect(9, 26, 14, 38, ch[4])
    c.frame(10, 27, 13, 37, ch[2])

    c.frame(16, 25, 23, 39, dw[1])
    c.rect(17, 26, 22, 38, ch[3])
    c.frame(18, 27, 21, 37, ch[2])

    # Brass strap hinges on outer edges & twin central latches
    for hy in (27, 36):
        c.hline(6, 9, hy, og[4])
        c.hline(22, 25, hy, og[4])
    c.rect(13, 31, 14, 33, ch[7])
    c.rect(17, 31, 18, 33, og[4])

    # Bottom recessed drip-pan alcove with galvanized steel catch tray & ice melt glint (y=41..44)
    c.rect(8, 41, 23, 44, dw[0])
    c.rect(10, 42, 21, 44, st[4])
    c.hline(11, 20, 42, st[6])
    c.hline(12, 19, 43, gl[5])
    # Stout oak corner legs
    c.rect(5, 41, 8, 45, ch[2])
    c.rect(23, 41, 26, 45, ch[1])

    c.outline_silhouette(dw[0], 4, 4, 27, 46)
    c.shadow_under(6, 27, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-kit-snk (3x2 = 48x32, Class B)
# Deep carved slate scullery sink fitted with a hand-cranked brass water pump.
# ---------------------------------------------------------------------------
def make_kit_snk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pv = R["pavement"]
    sn = R["stone"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    ch = R["cha"]
    og = R["orange"]
    wd = R["wood"]
    dw = R["darkwood"]

    # Under-sink stone/brick piers & oak bucket space (y=21..29)
    c.rect(5, 22, 10, 29, pv[2])
    c.vline(5, 22, 28, pv[4])
    c.rect(37, 22, 42, 29, pv[1])
    c.vline(37, 22, 28, pv[3])
    # Wooden wash bucket & folded rag sitting underneath sink
    c.rect(21, 23, 27, 28, wd[3])
    c.hline(21, 27, 24, kr[3])  # iron bucket hoop
    c.hline(21, 27, 27, kr[3])
    c.ellipse(24.0, 23.0, 3.0, 1.0, gl[4])

    # Carved slate sink backsplash ledge (x=4..43, y=8..10)
    c.rect(4, 8, 43, 10, pv[3])
    c.hline(4, 43, 8, sn[5])

    # 9px deep 3/4 carved slate sink deck & deep basin (x=4..43, y=10..18)
    c.rect(4, 10, 43, 18, pv[3])
    # Deep recessed slate trough basin on left-center (x=7..31, y=11..16)
    c.rect(7, 11, 31, 16, pv[0])
    c.hline(7, 31, 11, kr[1])  # inner north wall of trough
    c.hline(7, 31, 12, pv[1])
    # Cool cyan scullery water in bottom of trough + submerged porcelain plate
    c.rect(8, 13, 30, 16, gl[3])
    c.hline(9, 22, 14, gl[5])
    c.ellipse(24.0, 14.8, 3.5, 1.2, wh[5])

    # Fluted slate drainboard on right (x=33..41, y=11..16) with overturned copper bowl
    for gx in range(34, 41, 2):
        c.vline(gx, 11, 16, pv[1])
        c.vline(gx + 1, 11, 16, pv[4])
    c.ellipse(37.0, 13.5, 2.8, 1.8, og[3])
    c.px(36, 13, ch[7])

    # Heavy carved slate front apron of trough sink (x=4..43, y=18..22)
    c.hline(4, 43, 18, sn[5])  # crisp 3/4 front lip
    c.rect(4, 19, 43, 22, pv[2])
    c.frame(7, 20, 40, 21, pv[1])

    # Hand-cranked brass gooseneck water pump mounted on back-left deck (x=10..18, y=2..11)
    c.rect(11, 5, 13, 10, ch[5])
    c.vline(11, 5, 10, ch[7])
    c.hline(10, 14, 10, og[4])  # mounting flange
    c.hline(11, 13, 4, og[4])   # pump cap
    # Curved brass spout extending right & downward over water basin (x=14..17, y=6..9)
    c.hline(14, 16, 6, ch[6])
    c.vline(16, 6, 8, og[4])
    c.px(16, 10, gl[6])  # falling water droplet!
    c.px(16, 12, gl[5])
    # Angled pump lever handle extending left (x=7..11, y=3..8)
    c.line(12, 4, 8, 8, ch[6])
    c.px(7, 9, dw[2])  # wooden grip knob

    c.outline_silhouette(kr[0], 3, 2, 44, 30)
    c.shadow_under(5, 43, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-kit-ham (3x3 = 48x48, Class A)
# Iron-framed pantry rack hung with cured hams, dried herbs, and braided onions.
# ---------------------------------------------------------------------------
def make_kit_ham() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    br = R["brick"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    ms = R["moss"]
    fl = R["foliage"]
    wd = R["wood"]
    dw = R["darkwood"]

    # Lower 3/4 slatted oak pantry drip/storage shelf (x=6..41, y=37..44)
    c.rect(6, 37, 41, 42, wd[2])
    for sy in (38, 40):
        c.hline(8, 39, sy, dw[1])
    c.hline(6, 41, 37, wd[4])
    c.rect(6, 42, 41, 43, dw[2])

    # Back wrought-iron posts (x=9, x=38, y=5..38)
    c.vline(9, 5, 38, kr[1])
    c.vline(38, 5, 38, kr[1])

    # Back row hanging items (slightly higher & darker for 3/4 depth):
    # Dried herb bundles & looped sausage chain
    for hx in (15, 24, 32):
        c.vline(hx, 6, 9, st[3])
    # Herb bundle 1
    c.poly([(14, 9), (16, 9), (18, 18), (12, 18)], ms[2])
    c.vline(15, 10, 17, fl[3])
    # Looped dark cured sausage links in center-back
    c.ellipse_pts = [(22, 11), (26, 11)]
    c.vline(22, 10, 21, mp[2])
    c.vline(26, 10, 21, mp[2])
    c.hline(23, 25, 22, mp[1])
    # Herb bundle 2
    c.poly([(31, 9), (33, 9), (35, 17), (29, 17)], ms[3])

    # Upper 6px deep 3/4 wrought-iron grid frame (x=5..42, y=4..10)
    c.frame(6, 4, 41, 9, kr[3])
    c.hline(6, 41, 4, st[4])  # back top bar
    c.hline(8, 39, 6, kr[2])  # middle iron rail
    c.rect(5, 9, 42, 10, kr[3])  # front iron crossbar
    c.hline(5, 42, 9, st[5])

    # Four front/corner vertical iron posts & brass acorn finials (x=6..7 and x=40..41, y=3..45)
    for px0 in (6, 40):
        c.rect(px0, 4, px0 + 1, 45, kr[2])
        c.vline(px0, 4, 44, st[4])
        c.rect(px0, 2, px0 + 1, 3, ch[6])  # brass finial

    # Front row gourmet cured provisions hanging from steel hooks along front rail (y=10..34):
    # 1) Plump smoked ham #1 (left, x=10..17, y=12..30)
    c.vline(13, 10, 13, st[5])
    c.vline(13, 13, 16, cr[5])  # pale bone hock shank
    c.ellipse(13.5, 23.0, 4.0, 6.2, br[2])
    c.ellipse(12.8, 22.2, 2.6, 4.5, br[4])
    c.ellipse(12.2, 21.0, 1.3, 2.2, og[3])  # warm smoked glaze
    c.hline(10, 17, 22, dw[1])  # butcher twine wrap
    c.hline(10, 17, 25, dw[1])

    # 2) Plump smoked ham #2 (center-left, x=19..26, y=13..32)
    c.vline(22, 10, 14, st[5])
    c.vline(22, 14, 17, cr[5])
    c.ellipse(22.5, 24.5, 4.2, 6.5, br[2])
    c.ellipse(21.8, 23.8, 2.8, 4.6, br[3])
    c.ellipse(21.2, 22.5, 1.4, 2.4, og[3])
    c.hline(19, 26, 24, dw[1])

    # 3) Crimson chorizo / salami links (center-right, x=28..32, y=11..31)
    c.vline(30, 10, 12, st[5])
    for sy in (14, 20, 26):
        c.ellipse(30.0, sy + 1.5, 1.8, 2.6, rd[2])
        c.px(29, sy + 1, rd[4])
        c.px(30, sy + 4, cr[4])  # twine knot

    # 4) Golden braided onions cluster (far-right, x=34..38, y=11..30)
    c.vline(36, 10, 13, ch[5])
    for oy in range(13, 29, 3):
        c.ellipse(35.0, oy, 1.5, 1.3, ch[6])
        c.px(34, oy, ch[7])
        c.ellipse(37.0, oy + 1, 1.5, 1.3, og[4])

    c.outline_silhouette(kr[0], 4, 1, 43, 46)
    c.shadow_under(6, 43, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-kit-crt (3x2 = 48x32, Class B)
# Cluster of manor cellar crates, flour sacks, and wax-sealed preserve crocks.
# ---------------------------------------------------------------------------
def make_kit_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    kn = R["kinari"]
    cr = R["cream"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    sw = R["straw"]
    kr = R["kuro"]

    # 1) Back-left slatted dark-oak cellar wine crate (x=4..23, y=5..25)
    # 6px deep 3/4 open top packed with straw & emerald crimson-sealed bottles (y=5..10)
    c.rect(4, 5, 23, 10, wd[3])
    c.rect(6, 6, 21, 9, sw[2])
    c.hline(7, 20, 7, sw[4])  # packing straw texture
    for bx in (8, 12, 16, 19):
        c.rect(bx, 6, bx + 2, 8, gr[2])
        c.px(bx + 1, 5, rd[3])  # crimson wax bottle cap peeking out
    c.hline(4, 23, 10, fw[4])  # crate front lip
    # Slatted front elevation of crate (y=11..25)
    c.rect(4, 11, 23, 25, wd[2])
    for py in (14, 18, 22):
        c.hline(6, 21, py, dw[0])  # gaps between wooden slats
    c.vline(4, 11, 25, wd[4])
    c.vline(5, 11, 25, wd[3])
    c.vline(22, 11, 25, dw[2])

    # 2) Back-right tall stoneware preserve jar with crimson wax cloth cover (x=31..41, y=7..24)
    c.rect(32, 10, 40, 23, cd[3])
    c.vline(33, 10, 23, cd[5])
    c.vline(39, 10, 23, cd[1])
    # Crimson wax-dipped cloth lid tied with twine (3/4 ellipse top)
    c.ellipse(36.0, 9.0, 4.5, 2.0, rd[2])
    c.ellipse(35.5, 8.5, 3.0, 1.2, rd[4])
    c.hline(32, 40, 11, ch[6])  # twine tie
    c.rect(34, 15, 38, 18, cr[5])  # paper preserve label
    c.hline(35, 37, 16, rd[2])

    # 3) Plump tied linen flour sack in front-center (x=15..28, y=11..28)
    c.ellipse(21.5, 21.5, 6.5, 6.2, kn[3])
    c.ellipse(20.5, 20.8, 4.8, 4.8, kn[4])
    c.ellipse(19.5, 19.8, 2.8, 3.0, cr[6])  # bright top-left linen bulge
    # Gathered tied sack neck & crimson cord at top (y=10..14)
    c.poly([(19, 11), (24, 11), (23, 15), (20, 15)], kn[4])
    c.px(20, 11, cr[6])
    c.px(22, 11, kn[5])
    c.hline(19, 23, 14, rd[3])  # crimson tie cord
    # Stenciled crimson manor crest stripe on flour sack
    c.hline(19, 23, 21, rd[2])
    c.px(21, 20, rd[2])

    # 4) Open burlap potato sack in front-right (x=28..38, y=16..28) & small honey crock (x=38..43, y=18..28)
    c.ellipse(33.0, 23.0, 5.0, 5.0, cd[2])
    c.ellipse(32.2, 23.0, 3.4, 3.6, cd[3])
    c.ellipse(33.0, 18.5, 4.5, 2.2, dw[2])  # open rolled burlap mouth
    # Golden-brown potatoes piled in open mouth
    for px_x, py_y in ((31, 18), (33, 17), (35, 18), (32, 19), (34, 19)):
        c.ellipse(px_x, py_y, 1.5, 1.1, ch[5])
        c.px(px_x, py_y, ch[7])

    # Small wax-sealed crock on far front-right (x=38..44, y=18..28)
    c.rect(39, 20, 43, 27, wd[3])
    c.vline(39, 20, 27, fw[4])
    c.ellipse(41.0, 19.5, 2.4, 1.2, og[4])  # amber beeswax seal cap

    c.outline_silhouette(dw[0], 3, 4, 45, 30)
    c.shadow_under(5, 44, 28, 30, kr[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-kit-stv", 4, 3, "Class A", make_kit_stv),
    ("gm-w01-kit-tbl", 4, 2, "Class B", make_kit_tbl),
    ("gm-w01-kit-cop", 3, 2, "Class B (hang)", make_kit_cop),
    ("gm-w01-kit-csk", 4, 3, "Class A", make_kit_csk),
    ("gm-w01-kit-rck", 3, 3, "Class A", make_kit_rck),
    ("gm-w01-kit-shf", 3, 3, "Class A", make_kit_shf),
    ("gm-w01-kit-ice", 2, 3, "Class A", make_kit_ice),
    ("gm-w01-kit-snk", 3, 2, "Class B", make_kit_snk),
    ("gm-w01-kit-ham", 3, 3, "Class A", make_kit_ham),
    ("gm-w01-kit-crt", 3, 2, "Class B", make_kit_crt),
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
    cell_w, cell_h = 328, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 16, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Gothic Manor Salon - Batch gm01_b07 Manor Kitchen & Wine Cellar (4x QA | gothic-manor.json)",
        fill=(232, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 25, 38, 255),
            outline=(70, 66, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 50, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 70, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 70, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 36, 52, 255), outline=(114, 108, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 168, 192, 255))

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

    verify_against_catalog("gm01_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
