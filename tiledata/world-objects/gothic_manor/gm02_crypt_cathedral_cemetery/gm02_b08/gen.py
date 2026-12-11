#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b08.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b08
Title: 저주받은 성채 무기고·은검·십자가 방패·성수병·사냥꾼 장비 (10)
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

BATCH_NAME = "gm02_b08"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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
# 1. gm-w02-arm-swd (3x3 = 48x48, Class A)
# Carved ebony gothic weapon rack holding gleaming silver longswords and ornate halberds.
# ---------------------------------------------------------------------------
def make_arm_swd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    ib = R["ibushi"]
    stl = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    ink = R["ink"]

    # 3/4 Base ebony pedestal tray (x=4..43, y=33..43)
    # 6px deep parallel 3/4 crimson-velvet lined top deck (y=33..38)
    c.chamfer_rect(4, 33, 43, 38, 1, dw[3])
    c.rect(7, 34, 40, 37, rd[1])
    c.hline(8, 39, 34, rd[2])
    c.hline(4, 43, 38, dw[4])  # front top lip
    # Front carved ebony base elevation (y=39..43)
    c.rect(4, 39, 43, 43, dw[1])
    c.rect(5, 40, 42, 42, dw[2])
    for gx in (13, 24, 34):
        c.vline(gx, 40, 42, dw[0])
    # Silver corner mounts
    for cx in (5, 42):
        c.px(cx, 38, ib[6])
        c.px(cx, 42, ib[5])

    # Carved gothic side uprights (x=5..8 and x=39..42, y=10..38) + top notched rail (y=12..16)
    for ux in (5, 39):
        c.rect(ux, 11, ux + 3, 38, dw[2])
        c.vline(ux, 11, 38, dw[4])
        c.vline(ux + 3, 11, 38, dw[0])
        # Pointed gothic spire finial
        c.hline(ux + 1, ux + 2, 9, dw[4])
        c.hline(ux, ux + 3, 10, dw[3])
        c.px(ux + 1, 8, ib[6])

    # 3/4 Top crossbar weapon rail (x=8..39, y=12..16: 3px top bevel + 2px front bar)
    c.rect(8, 12, 39, 14, dw[4])
    c.hline(8, 39, 12, wd[5])
    c.rect(8, 15, 39, 16, dw[1])

    # Left & right ornate gothic silver halberds (x=11 and x=36, y=3..37)
    for hx, flip in ((11, 1), (36, -1)):
        # Ash polearm shaft
        c.vline(hx, 8, 37, wd[4])
        c.vline(hx + 1, 8, 37, dw[2])
        # Tall silver spear spike
        c.vline(hx, 3, 7, wh[6])
        c.vline(hx + 1, 4, 7, ib[5])
        # Crescent silver axe blade + fluke spike
        c.poly([(hx, 7), (hx + 4 * flip, 5), (hx + 4 * flip, 11), (hx, 10)], ib[6])
        c.vline(hx + 4 * flip, 6, 10, wh[6])
        c.hline(hx - 2 * flip, hx, 8, ib[5])
        # Crimson silk tassel below blade
        c.px(hx + flip, 11, rd[3])
        c.px(hx + flip, 12, rd[4])

    # Three gleaming silver longswords in center slots (x=17, 23, 30)
    for sx, top_y in ((17, 8), (23, 6), (30, 8)):
        # Gilded/silver wheel pommel
        c.rect(sx, top_y, sx + 1, top_y + 1, ch[6])
        c.px(sx, top_y, wh[6])
        # Crimson leather grip
        c.rect(sx, top_y + 2, sx + 1, top_y + 5, rd[2])
        # Wide gothic silver crossguard
        c.hline(sx - 3, sx + 4, top_y + 6, ib[6])
        c.px(sx - 3, top_y + 5, wh[6])
        c.px(sx + 4, top_y + 5, ib[5])
        # Mirror-polished silver blade with fuller down into velvet deck
        c.vline(sx, top_y + 7, 36, wh[6])
        c.vline(sx + 1, top_y + 7, 36, stl[5])
        c.px(sx, 37, ib[6])

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 45, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-arm-shd (3x2 = 48x32, Class B)
# Iron-and-oak stand displaying three dark-steel gothic kite shields inlaid with silver crosses.
# ---------------------------------------------------------------------------
def make_arm_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    ku = R["kuro"]
    kw = R["kawara"]
    ib = R["ibushi"]
    wh = R["white"]
    rd = R["red"]
    ink = R["ink"]

    # Back iron-and-oak support rail (x=5..42, y=8..11)
    c.rect(5, 8, 42, 9, wd[4])
    c.rect(5, 10, 42, 11, dw[2])
    c.vline(6, 8, 22, dw[2])
    c.vline(41, 8, 22, dw[2])

    # 3/4 Oak-and-iron display base deck (x=3..44, y=20..27 -> 5px 3/4 top deck y=20..24)
    c.chamfer_rect(3, 20, 44, 24, 1, wd[3])
    c.hline(4, 43, 20, wd[5])
    c.hline(3, 44, 24, wd[4])
    c.rect(3, 25, 44, 27, ku[2])
    for rx in (7, 18, 29, 40):
        c.px(rx, 26, ib[6])

    # Three gothic heater/kite shields leaning in 3/4 view (left x=7..16, center x=19..28, right x=31..40)
    shields = [
        (7, 16, kw[2], kw[3], False),
        (19, 28, rd[1], rd[2], True),   # Center paladin shield crimson & dark-steel quartered
        (31, 40, kw[2], kw[3], False),
    ]
    for sx0, sx1, body_dark, body_light, is_crimson in shields:
        mx = (sx0 + sx1) // 2
        # Heater shield top & straight upper sides (y=5..15) + tapered gothic point (y=16..23)
        c.rect(sx0, 5, sx1, 15, body_dark)
        c.rect(sx0 + 1, 6, mx, 15, body_light)
        for y in range(16, 24):
            ins = (y - 15) // 2 + 1
            if sx0 + ins <= sx1 - ins:
                c.hline(sx0 + ins, sx1 - ins, y, body_dark)
                c.hline(sx0 + ins, min(mx, sx1 - ins), y, body_light)
        if is_crimson:
            # Dark-steel lower-left & upper-right quarters
            c.rect(mx + 1, 6, sx1 - 1, 11, ku[2])
            c.rect(sx0 + 2, 13, mx - 1, 18, ku[2])

        # Silver shield border rim (3/4 top rim thickness!)
        c.hline(sx0, sx1, 5, wh[5])
        c.vline(sx0, 5, 15, ib[6])
        c.vline(sx1, 5, 15, ib[4])
        c.line(sx0, 15, mx, 23, ib[5])
        c.line(sx1, 15, mx + 1, 23, ib[3])

        # Bold inlaid gleaming silver Latin cross on each shield
        c.vline(mx, 7, 20, wh[6])
        c.vline(mx + 1, 7, 20, ib[5])
        c.hline(sx0 + 2, sx1 - 2, 11, wh[6])
        c.hline(sx0 + 2, sx1 - 2, 12, ib[5])

    c.outline_silhouette(ku[0])
    c.shadow_under(5, 45, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-arm-hly (2x2 = 32x32, Class B)
# Open velvet-lined walnut hunter chest packed with glowing cyan holy-water vials and crosses.
# ---------------------------------------------------------------------------
def make_arm_hly() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    ib = R["ibushi"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Open hinged walnut lid standing at back (x=4..27, y=3..13)
    c.chamfer_rect(4, 3, 27, 13, 1, wd[3])
    c.hline(5, 26, 3, wd[5])
    # Brass lid straps
    c.vline(8, 3, 13, ch[5])
    c.vline(23, 3, 13, ch[5])
    # Plush crimson velvet inside open lid (x=6..25, y=5..12)
    c.rect(6, 5, 25, 12, mp[1])
    c.rect(7, 5, 24, 11, rd[2])
    # Gleaming silver crucifix pinned inside lid
    c.vline(15, 6, 11, wh[6])
    c.vline(16, 6, 11, ib[5])
    c.hline(13, 18, 8, wh[6])

    # Lower chest body: 3/4 velvet-lined tray top plane (x=4..27, y=13..20 -> 8px deep!)
    c.rect(4, 13, 27, 20, wd[4])
    c.rect(6, 14, 25, 19, rd[1])
    # Padded compartment dividers
    c.vline(13, 14, 19, wd[3])
    c.vline(18, 14, 19, wd[3])
    # Silver cross resting in center velvet slot (x=15..16, y=14..19)
    c.vline(15, 14, 19, wh[6])
    c.hline(14, 17, 16, ib[6])

    # Front walnut chest elevation + brass lock plate (x=4..27, y=20..27)
    c.hline(4, 27, 20, wd[5])  # crisp front rim
    c.rect(4, 21, 27, 27, wd[2])
    c.hline(4, 27, 27, dw[1])
    c.vline(8, 20, 27, ch[5])
    c.vline(23, 20, 27, ch[4])
    # Ornate brass lock escutcheon
    c.rect(14, 21, 17, 24, ch[6])
    c.px(15, 22, dw[0])

    # Four crystal holy-water vials standing in left & right compartments (x=7, 10, 20, 23)
    vial_xs = (7, 10, 20, 23)
    for vx in vial_xs:
        c.rect(vx, 12, vx + 1, 13, ch[6])  # gold/cork stopper
        c.rect(vx, 14, vx + 1, 18, tl[3])

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 29, 29, 30, ink[0])

    # Re-paint luminous glowing cyan holy-water vials AFTER outline_silhouette
    for vx in vial_xs:
        c.px(vx, 14, wh[6])
        c.px(vx + 1, 14, gl[6])
        c.px(vx, 15, gl[6])
        c.px(vx + 1, 15, tl[5])
        c.px(vx, 16, tl[5])
        c.px(vx + 1, 16, tl[4])
        c.px(vx, 17, gl[5])
        c.px(vx + 1, 17, tl[3])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-arm-xbo (3x2 = 48x32, Class B)
# Dark-wood armory stand cradling a heavy brass-geared gothic repeating crossbow and bolts.
# ---------------------------------------------------------------------------
def make_arm_xbo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    stl = R["steel"]
    ku = R["kuro"]
    ch = R["cha"]
    ib = R["ibushi"]
    wh = R["white"]
    rd = R["red"]
    cr = R["cream"]
    ink = R["ink"]

    # 3/4 Armory workbench table (x=4..43, y=14..28)
    # Back legs (higher, darker)
    c.rect(7, 20, 8, 25, dw[1])
    c.rect(39, 20, 40, 25, dw[1])
    # 7px deep parallel 3/4 tabletop (y=14..20)
    c.chamfer_rect(4, 14, 43, 20, 1, wd[3])
    c.hline(5, 42, 14, wd[5])
    c.hline(8, 39, 17, wd[2])  # plank seam
    c.hline(4, 43, 20, wd[4])
    # Front apron & front legs (down to y=28)
    c.rect(4, 21, 43, 22, dw[2])
    c.rect(5, 22, 7, 28, wd[2])
    c.vline(5, 22, 28, wd[4])
    c.rect(40, 22, 42, 28, wd[2])
    c.vline(40, 22, 28, wd[4])
    # Lower stretcher bar
    c.hline(8, 39, 25, dw[2])

    # Heavy gothic repeating crossbow cradled on stand (x=7..33, y=4..18)
    # Curved tempered-steel bow prod spanning in 3/4 (upper wing y=4..10, lower wing y=12..18)
    c.poly([(8, 10), (14, 4), (16, 5), (11, 11)], stl[4])
    c.line(8, 10, 14, 4, wh[5])
    c.poly([(8, 11), (11, 11), (17, 17), (14, 18)], stl[5])
    c.line(8, 12, 14, 18, wh[6])
    # Taut bowstring from upper tip (15, 5) & lower tip (16, 17) back to latch (25, 11)
    c.line(15, 5, 25, 10, cr[4])
    c.line(16, 17, 25, 12, cr[5])

    # Carved dark-walnut crossbow stock + top repeating bolt magazine box (x=10..33, y=8..15)
    c.rect(10, 10, 32, 13, dw[3])
    c.hline(10, 31, 10, wd[4])
    # Repeating magazine box mounted above stock (x=17..27, y=7..10 -> 3/4 top lid y=7..8)
    c.rect(17, 7, 27, 8, wd[5])
    c.rect(17, 9, 27, 11, dw[2])
    # Brass gearwheel & cocking lever on side of magazine (x=21..25, y=9..13)
    c.ellipse(23.0, 11.0, 2.2, 2.2, ch[5])
    c.px(22, 10, ch[7])
    c.line(23, 11, 28, 7, ch[6])
    # Loaded silver bolt tip gleaming at front stirrup (x=6..9, y=10..11)
    c.hline(6, 9, 10, wh[6])
    c.px(7, 11, ib[5])

    # Quiver box of silver-tipped bolts standing at right of table (x=35..40, y=9..18)
    c.rect(35, 13, 40, 18, dw[2])
    c.hline(35, 40, 13, ch[5])
    for bx, by in ((36, 9), (38, 8), (39, 10)):
        c.vline(bx, by, 12, wh[6])     # gleaming silver tips pointing up/visible
        c.px(bx, by + 2, rd[3])        # crimson fletching

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 44, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-arm-stk (2x2 = 32x32, Class B)
# Iron-bound crate filled with sharpened ash vampire stakes, mallets, and silver chains.
# ---------------------------------------------------------------------------
def make_arm_stk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ku = R["kuro"]
    stl = R["steel"]
    ib = R["ibushi"]
    wh = R["white"]
    ink = R["ink"]

    # 3/4 Open crate rim & dark interior (x=4..26, y=11..18 -> 8px deep 3/4 open top!)
    c.rect(4, 11, 26, 18, wd[4])
    c.rect(6, 12, 24, 17, dw[0])

    # Bundle of sharpened pale-ash vampire stakes jutting upward out of crate (y=4..17)
    stakes = [
        (8, 6, 16),
        (11, 4, 17),
        (14, 7, 17),
        (17, 5, 16),
        (20, 8, 16),
    ]
    for sx, ty, by in stakes:
        c.vline(sx, ty + 2, by, fw[4])
        c.vline(sx + 1, ty + 2, by, cd[3])
        # Sharpened pale conical wood point
        c.px(sx, ty, cd[6])
        c.px(sx, ty + 1, fw[5])
        c.px(sx + 1, ty + 1, cd[4])

    # Heavy oak-and-iron stake mallet resting on right corner of crate (x=18..27, y=9..16)
    c.line(18, 16, 23, 11, wd[4])  # handle
    c.rect(21, 9, 26, 13, wd[3])   # mallet head
    c.hline(21, 26, 9, fw[4])      # 3/4 mallet head top
    c.vline(21, 9, 13, stl[4])     # iron striking bands
    c.vline(26, 9, 13, ku[3])

    # Crate front planked elevation & riveted iron corner straps (x=4..26, y=18..27)
    c.hline(4, 26, 18, wd[5])
    c.rect(4, 19, 26, 27, wd[2])
    c.hline(5, 25, 22, dw[1])
    c.hline(5, 25, 25, dw[1])
    # Iron corner straps & rivets
    for ix in (4, 5, 25, 26):
        c.vline(ix, 11, 27, ku[2])
    for ry in (19, 23, 26):
        c.px(5, ry, ib[6])
        c.px(25, ry, ib[5])

    # Gleaming silver chain draped over front-left rim of crate (x=7..14, y=17..25)
    chain_pts = [(8, 17), (8, 19), (9, 21), (10, 23), (12, 24), (13, 22), (14, 19), (14, 17)]
    for idx, (cx, cy) in enumerate(chain_pts):
        c.px(cx, cy, wh[6] if idx % 2 == 0 else ib[6])
        c.px(cx + 1, cy, ib[4])

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 28, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-arm-whp (2x3 = 32x48, Class A)
# Gothic wall-frame pedestal displaying a coiled gleaming silver chain-whip.
# ---------------------------------------------------------------------------
def make_arm_whp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    dw = R["darkwood"]
    rd = R["red"]
    mp = R["maple"]
    ib = R["ibushi"]
    wh = R["white"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Tall pointed gothic ebony-and-stone reliquary display backing (x=6..25, y=4..30)
    for y in range(4, 30):
        if y < 13:
            hw = 2 + int((y - 4) * 7.5 / 9.0)
        else:
            hw = 9
        c.hline(15 - hw, 16 + hw, y, dw[2])
        c.px(15 - hw, y, st[4])
        c.px(16 + hw, y, st[2])
    # Silver cross finial at top apex
    c.vline(15, 2, 5, wh[6])
    c.hline(14, 17, 3, ib[6])

    # Deep crimson velvet display board inside frame (x=9..22, y=10..28)
    c.rect(9, 10, 22, 28, mp[1])
    c.rect(10, 11, 21, 27, rd[2])

    # Projecting 3/4 stone-and-ebony display pedestal base (x=4..27, y=28..43)
    # 6px deep horizontal 3/4 shelf top plane (y=28..33)
    c.chamfer_rect(4, 28, 27, 33, 1, st[4])
    c.hline(5, 26, 28, st[5])
    c.rect(7, 29, 24, 32, rd[1])  # velvet pad on shelf
    c.hline(4, 27, 33, st[5])
    # Carved gothic pedestal front (y=34..43)
    c.rect(5, 34, 26, 40, st[2])
    c.vline(6, 34, 40, st[4])
    c.rect(9, 36, 22, 39, dw[2])
    c.chamfer_rect(4, 41, 27, 43, 1, st[3])

    # Coiled gleaming silver Vampire-Killer chain-whip mounted on velvet & shelf
    # Consecrated handle with cross pommel on left (x=10..12, y=15..23)
    c.rect(10, 16, 11, 21, ch[5])
    c.px(10, 14, wh[6])
    c.hline(9, 12, 15, ib[6])
    # Three concentric gleaming silver chain loops (cx=15.5, cy=20.5)
    c.ellipse_ring(15.5, 20.5, 4.8, 5.5, ib[5], steps=36)
    c.ellipse_ring(15.5, 20.5, 3.3, 4.0, wh[6], steps=28)
    # Chain tail & spiked silver morning-star tip resting forward on 3/4 shelf (x=13..18, y=27..31)
    c.line(12, 25, 15, 30, ib[6])
    c.rect(15, 29, 17, 31, wh[6])
    c.px(14, 30, ib[6])
    c.px(18, 30, ib[6])
    c.px(16, 28, wh[6])

    # Small holy-water blessing bowl on right of shelf (x=21..24, y=28..31)
    c.rect(21, 29, 24, 31, ib[5])

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 29, 45, 46, ink[0])

    # Holy-water cyan shimmer inside blessing bowl (painted after outline)
    c.hline(22, 23, 29, gl[6])
    c.px(22, 30, tl[4])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-arm-can (3x2 = 48x32, Class B)
# Heavy dark-iron gothic fortress cannon mounted on riveted oak carriage beside silver cannonballs.
# ---------------------------------------------------------------------------
def make_arm_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    ku = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    ib = R["ibushi"]
    wh = R["white"]
    ink = R["ink"]

    # Back carriage wheels (higher y=18..23, darker for 3/4 depth)
    c.ellipse(15.0, 20.5, 3.0, 2.8, ku[2])
    c.ellipse(30.0, 20.5, 3.0, 2.8, ku[2])

    # Stepped riveted dark-oak fortress gun carriage (x=11..37, y=14..24)
    # 3/4 carriage cheeks top plane & stepped cheeks
    c.poly([(11, 15), (27, 15), (36, 21), (36, 24), (11, 24)], wd[2])
    c.hline(12, 27, 15, wd[4])
    c.line(27, 15, 36, 21, wd[4])
    c.hline(12, 35, 23, dw[1])
    # Rivets & iron trunnion strap
    c.rect(19, 13, 22, 16, ch[5])
    for rx in (14, 24, 32):
        c.px(rx, 19, ib[6])

    # Massive dark-iron gothic cannon barrel pointing left-slightly-up (x=4..36, y=6..16)
    for x in range(5, 35):
        t = (x - 5) / 29.0
        cy = 9.5 + t * 2.5
        rad = 3.2 + t * 1.1
        y0 = int(round(cy - rad))
        y1 = int(round(cy + rad))
        c.vline(x, y0, y1, ku[2])
        # Broad 3/4 cylindrical top highlight band
        c.px(x, y0, stl[3])
        c.px(x, y0 + 1, stl[5])
        c.px(x, y0 + 2, stl[4])
        c.px(x, y1, ku[1])

    # Flared muzzle astragal & dark bore mouth on left (x=3..6, y=5..13)
    c.rect(4, 5, 6, 13, ku[3])
    c.vline(5, 6, 12, stl[5])
    c.vline(3, 6, 12, ku[1])
    c.rect(3, 8, 4, 10, ink[0])  # cannon bore

    # Ornate bronze reinforcement bands & cascabel knob at breech (x=35..38)
    for bx in (12, 21, 30):
        by0 = int(round(9.5 + ((bx - 5) / 29.0) * 2.5 - 3.6))
        c.vline(bx, by0, by0 + 7, ch[5])
        c.px(bx, by0 + 1, ch[7])
    c.ellipse(36.5, 12.5, 2.0, 2.0, ku[3])
    c.px(36, 11, stl[5])

    # Front iron-rimmed wooden carriage wheels (y=20..27)
    for wx in (14.5, 29.5):
        c.ellipse(wx, 23.5, 3.6, 3.6, ku[3])
        c.ellipse(wx, 23.5, 2.5, 2.5, wd[3])
        c.px(int(wx), 23, ch[6])  # brass hub

    # Pyramid of gleaming polished silver cannonballs at right (x=37..44, y=20..27)
    balls = [(38.5, 25.5), (42.5, 25.5), (40.5, 25.0), (40.5, 22.0)]
    for bx, by in balls:
        c.ellipse(bx, by, 2.0, 2.0, ib[5])
        c.px(int(bx) - 1, int(by) - 1, wh[6])
        c.px(int(bx), int(by) - 1, ib[7])

    c.outline_silhouette(ku[0])
    c.shadow_under(10, 45, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-arm-bnr (2x4 = 32x64, Class A)
# Tall iron pike pole flying a tattered black-and-crimson gothic knight order banner.
# ---------------------------------------------------------------------------
def make_arm_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    ku = R["kuro"]
    stl = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    ib = R["ibushi"]
    wh = R["white"]
    ch = R["cha"]
    ink = R["ink"]

    # 3/4 Octagonal carved stone & iron standard base (x=7..24, y=52..59)
    c.chamfer_rect(7, 52, 24, 55, 2, st[4])
    c.hline(9, 22, 52, st[5])
    c.rect(7, 56, 24, 59, st[2])
    c.vline(8, 56, 59, st[3])
    c.vline(23, 56, 59, st[1])
    c.rect(13, 49, 18, 52, ku[3])  # iron socket collar

    # Tall forged-iron pike shaft (x=15..16, y=3..50) + gleaming silver spear-cross finial
    c.vline(15, 7, 50, stl[4])
    c.vline(16, 7, 50, ku[2])
    # Silver winged cross finial at apex (y=2..8)
    c.vline(15, 2, 8, wh[6])
    c.vline(16, 3, 8, ib[5])
    c.hline(12, 19, 5, wh[6])
    c.hline(13, 18, 6, ib[5])

    # Horizontal iron banner crossbar with brass end-finials (x=5..26, y=11..12)
    c.hline(5, 26, 11, stl[4])
    c.hline(5, 26, 12, ku[2])
    c.rect(4, 10, 5, 12, ch[6])
    c.rect(26, 10, 27, 12, ch[5])

    # Hanging black-and-crimson gothic knight-order banner (x=7..24, y=13..47)
    c.rect(7, 13, 24, 42, ku[1])
    # Crimson inner field (x=9..22, y=15..41)
    c.rect(9, 15, 22, 41, mp[2])
    c.rect(9, 15, 15, 40, rd[2])
    # Silver border piping
    c.vline(8, 14, 42, ib[5])
    c.vline(23, 14, 42, ib[4])
    c.hline(8, 23, 14, ib[6])

    # Grand gleaming silver gothic trefoil cross emblem in center (x=11..20, y=19..33)
    c.rect(15, 19, 16, 33, wh[6])
    c.rect(11, 24, 20, 25, wh[6])
    # Trefoil cross tips
    for tx, ty in ((15, 18), (15, 34), (10, 24), (21, 24)):
        c.px(tx, ty, ib[6])
        c.px(tx + 1, ty, ib[5])

    # Tattered battle-worn swallowtail bottom hem (y=42..47)
    # Left tail (x=7..12) and right tail (x=19..24) with ragged tears
    c.poly([(7, 42), (13, 42), (9, 47), (7, 46)], ku[1])
    c.poly([(9, 42), (12, 42), (9, 45)], rd[2])
    c.poly([(18, 42), (24, 42), (24, 47), (21, 46)], ku[1])
    c.poly([(19, 42), (22, 42), (22, 45)], mp[1])

    c.outline_silhouette(ku[0])
    c.shadow_under(9, 26, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-arm-man (2x3 = 32x48, Class A)
# Wooden valet stand dressed in dark leather gothic hunter trenchcoat, tricorn hat, and bandolier.
# ---------------------------------------------------------------------------
def make_arm_man() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    ku = R["kuro"]
    ap = R["asphalt"]
    rd = R["red"]
    ch = R["cha"]
    ib = R["ibushi"]
    wh = R["white"]
    ink = R["ink"]

    # Turned dark-walnut valet cross-base & lower post (y=36..44)
    c.line(15, 39, 9, 42, dw[2])   # back-left foot
    c.line(16, 39, 22, 42, dw[2])  # back-right foot
    c.line(15, 40, 8, 44, wd[4])   # front-left foot
    c.line(16, 40, 23, 44, wd[3])  # front-right foot
    c.rect(14, 35, 17, 43, wd[3])
    c.vline(15, 35, 43, wd[4])
    c.hline(14, 17, 40, ch[6])     # brass base ring

    # Long dark-leather gothic hunter trenchcoat (x=7..24, y=12..36)
    # Flared coat skirts (y=23..36)
    c.poly([(10, 23), (21, 23), (24, 36), (7, 36)], ku[1])
    c.poly([(10, 23), (15, 23), (14, 36), (8, 36)], ap[2])
    c.vline(15, 24, 36, ku[0])     # center coat split
    c.vline(16, 24, 36, ku[2])

    # Layered 3/4 shoulder capelet & sleeves (x=6..25, y=12..23)
    c.chamfer_rect(7, 12, 24, 22, 2, ku[2])
    # 3/4 top shoulder plane highlight
    c.hline(9, 22, 12, ap[4])
    c.hline(8, 23, 13, ap[3])
    # High upturned crimson-lined gothic collar (x=12..19, y=11..15)
    c.rect(12, 11, 19, 14, rd[2])
    c.vline(15, 12, 16, rd[3])
    # Coat sleeves left & right
    c.rect(6, 14, 8, 27, ap[2])
    c.vline(6, 15, 26, ap[3])
    c.rect(23, 14, 25, 27, ku[1])
    c.hline(6, 8, 26, rd[2])       # crimson cuff trim
    c.hline(23, 25, 26, rd[1])

    # Diagonal brown-leather bandolier with gleaming silver stake/bullet loops + waist belt
    c.line(10, 13, 20, 23, ch[4])
    c.line(11, 13, 21, 23, ch[5])
    for sx, sy in ((12, 15), (14, 17), (16, 19), (18, 21)):
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, ib[5])
    # Waist belt & silver buckle (y=23..24)
    c.rect(10, 23, 21, 24, ch[3])
    c.rect(14, 23, 17, 24, ib[6])
    c.px(15, 23, wh[6])

    # Wide-brimmed dark leather gothic tricorn hunter hat (x=6..25, y=3..10)
    # Hat crown (x=11..20, y=3..7)
    c.chamfer_rect(11, 3, 20, 7, 1, ku[2])
    c.hline(12, 19, 3, ap[4])
    # Crimson ribbon hatband + silver buckle
    c.hline(11, 20, 7, rd[2])
    c.px(15, 7, wh[6])
    # Upturned 3-cornered tricorn brim (x=6..25, y=7..10)
    c.poly([(6, 8), (15, 6), (25, 8), (22, 10), (9, 10)], ku[1])
    c.line(6, 8, 15, 6, ap[4])
    c.line(15, 6, 25, 8, ap[3])
    c.hline(9, 22, 10, ku[2])

    c.outline_silhouette(ku[0])
    c.shadow_under(9, 25, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-arm-grl (3x2 = 48x32, Class B)
# Oak armory table strewn with braided garlic, silver pistol, silver bullets, and prayer book.
# ---------------------------------------------------------------------------
def make_arm_grl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    ch = R["cha"]
    ib = R["ibushi"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Back oak table legs (higher y=20..25, darker)
    c.rect(8, 20, 9, 25, dw[1])
    c.rect(38, 20, 39, 25, dw[1])

    # Broad 10px-deep 3/4 rectangular oak tabletop (x=4..43, y=9..18)
    c.chamfer_rect(4, 9, 43, 18, 1, wd[3])
    c.hline(5, 42, 9, fw[4])
    c.hline(5, 42, 12, wd[2])  # horizontal oak plank seam
    c.hline(5, 42, 15, wd[2])
    c.hline(4, 43, 18, fw[4])  # crisp front edge

    # Front carved apron with two hunter drawers & sturdy front legs (y=19..28)
    c.rect(4, 19, 43, 22, dw[2])
    c.rect(10, 20, 21, 21, wd[2])
    c.px(15, 20, ch[6])
    c.rect(26, 20, 37, 21, wd[2])
    c.px(31, 20, ch[6])
    for lx in (5, 40):
        c.rect(lx, 22, lx + 2, 28, wd[2])
        c.vline(lx, 22, 28, wd[4])
        c.vline(lx + 2, 22, 28, dw[1])

    # 1) Braided string of plump ivory garlic bulbs on left & dangling over front edge (x=7..14, y=9..25)
    c.line(12, 10, 9, 23, ch[5])  # braided twine
    garlic_bulbs = [(11, 11), (13, 13), (9, 14), (11, 16), (8, 18), (10, 20), (8, 22), (9, 24)]
    for gx, gy in garlic_bulbs:
        c.rect(gx, gy, gx + 2, gy + 1, cr[4])
        c.px(gx, gy, wh[6])
        c.px(gx + 1, gy, cr[6])

    # 2) Silver-barreled flintlock hunter pistol + 3 standing silver bullets in center (x=17..30)
    # Walnut pistol grip & stock
    c.line(17, 15, 19, 13, ch[5])
    c.px(17, 16, ch[6])  # brass buttcap
    # Gleaming silver barrel
    c.hline(19, 26, 13, wh[6])
    c.hline(19, 26, 14, ib[5])
    c.px(20, 12, ib[6])  # flintlock hammer
    # Three upright silver bullets (x=27, 29, 30)
    for bx, by in ((27, 14), (29, 13), (30, 15)):
        c.px(bx, by, wh[6])
        c.px(bx, by + 1, ib[5])

    # 3) Tiny holy-water phial near back center (x=21..22, y=8..10)
    c.rect(21, 9, 22, 10, tl[4])
    c.px(21, 8, ch[6])

    # 4) Crimson-bound gothic prayer book with gilded pages & silver cross on right (x=33..41, y=10..16)
    c.poly([(33, 11), (40, 10), (41, 15), (34, 16)], rd[2])
    c.hline(34, 41, 16, ch[7])  # gilded page block edge
    c.vline(33, 11, 16, mp[1])  # spine
    # Tiny silver cross on cover
    c.vline(37, 11, 14, wh[6])
    c.hline(36, 38, 12, ib[6])

    c.outline_silhouette(dw[0])
    c.shadow_under(6, 44, 29, 30, ink[0])

    # Bright cyan glint on holy-water phial AFTER outline
    c.px(21, 9, wh[6])
    c.px(22, 9, gl[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-arm-swd", 3, 3, "A", make_arm_swd),
    ("gm-w02-arm-shd", 3, 2, "B", make_arm_shd),
    ("gm-w02-arm-hly", 2, 2, "B", make_arm_hly),
    ("gm-w02-arm-xbo", 3, 2, "B", make_arm_xbo),
    ("gm-w02-arm-stk", 2, 2, "B", make_arm_stk),
    ("gm-w02-arm-whp", 2, 3, "A", make_arm_whp),
    ("gm-w02-arm-can", 3, 2, "B", make_arm_can),
    ("gm-w02-arm-bnr", 2, 4, "A", make_arm_bnr),
    ("gm-w02-arm-man", 2, 3, "A", make_arm_man),
    ("gm-w02-arm-grl", 3, 2, "B", make_arm_grl),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"GM02 Gothic Manor Crypt & Cemetery - Batch {BATCH_NAME} Vampire-Hunter Armory (4x QA | gothic-manor.json)",
        fill=(224, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 46, 255),
            outline=(64, 76, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 330
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 59, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(104, 118, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 198, 255))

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
