#!/usr/bin/env python3
"""F77 — Authentic object-gen-v2 Gold Standard Pirate-Isles Indoor Furniture B.

Produces ONLY these 4 strict 3/4 top-down pixel-art sprites for `pirate-isles`
(completing +24 for `pirate-isles` -> 200 exact Floor-180 Gold Pack):
  1. pi-f18-in-captain-crimson-bunk.png       (4x3 = 64x48px, type: "furniture")
     Ornate Carved Teak-and-Gold Captain's Built-In Berth Bed with crimson velvet
     drapes, brass porthole, tricorn hat & sea-chest at foot.
  2. pi-f18-in-iron-brig-prison-cell.png      (4x3 = 64x48px, type: "furniture")
     Coral-Stone & Riveted Wrought-Iron Pirate Brig Jail Cage with heavy padlock
     door, hanging iron shackles, straw pallet & tin water mug.
  3. pi-f18-in-cutlass-flintlock-armory-rack.png (4x3 = 64x48px, type: "furniture")
     Ship's Gun-Room Teak Weapon Rack holding 4 curved boarding cutlasses,
     brass-mounted flintlock muskets, boarding pikes & powder horns.
  4. pi-f18-in-doubloon-hoard-pile.png        (4x3 = 64x48px, type: "furniture")
     Glittering Smuggler's Cave Treasure Hoard - open iron-banded chest,
     cascading mounds of gold doubloons, emerald/ruby goblets, pearl strands &
     golden crown.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/pirate-isles.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric/pictographic pixel detail).
  - Material-colored [0] ramp contours (`darkwood[0]`, `kuro[0]`, `cha[0]`,
    `red[0]`, `stone[0]`, `navy[0]`) — zero uniform black boxes.
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "pirate-isles" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around pirate-isles.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        if rgb == (0, 0, 0):
            raise ValueError("Pure black #000000 is forbidden!")
        return (rgb[0], rgb[1], rgb[2], 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 geometry helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_empty: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def poly_fill(self, pts: list[tuple[float, float]], color: RGBA, *, only_empty: bool = False) -> None:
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
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, color, only_empty=only_empty)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. pi-f18-in-captain-crimson-bunk.png (4x3 = 64x48px, furniture)
# ===========================================================================


def _draw_bunk_canopy_and_porthole_alcove(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw 3/4 carved teak canopy top plane, ship-hull alcove & brass porthole."""
    kuro = pal.ramp("kuro")
    dw = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    gls = pal.ramp("glass")
    crm = pal.ramp("cream")
    red = pal.ramp("red")

    # Grounded 2-step floor contact shadow beneath berth & foot sea-chest
    cv.rect(4, 41, 55, 44, kuro[1])
    cv.rect(6, 42, 53, 43, kuro[0])
    cv.rect(42, 43, 61, 46, kuro[1])
    cv.rect(44, 44, 59, 45, kuro[0])

    # 3/4 Top Plane of Built-In Teak Berth Canopy (x=5..53, y=3..10)
    cv.poly_fill([(7, 3), (51, 3), (53, 9), (5, 9)], cha[4])
    cv.hline(7, 51, 3, dw[0])
    cv.line(7, 3, 5, 9, dw[0])
    cv.line(51, 3, 53, 9, dw[0])
    # Recessed teak deck planks on canopy roof + sunlit bevel
    cv.rect(8, 4, 50, 8, cha[5])
    cv.hline(8, 50, 4, cha[6])
    cv.hline(7, 51, 6, cha[3])
    for px_seam in (17, 29, 41):
        cv.vline(px_seam, 4, 8, cha[3])
    # Rolled nautical sea-chart scroll & brass spyglass resting on top canopy shelf
    cv.rect(12, 4, 23, 6, crm[4])
    cv.hline(12, 23, 4, crm[6])
    cv.hline(12, 23, 6, crm[2])
    cv.px(11, 5, cha[2])
    cv.px(24, 5, crm[5])
    cv.vline(17, 4, 6, red[3])
    cv.px(17, 7, red[4])
    # Brass spyglass beside chart
    cv.hline(34, 43, 5, org[4])
    cv.hline(34, 38, 6, org[2])
    cv.px(35, 5, yel[5])
    cv.px(44, 5, gls[5])

    # Ornate Carved Gold-and-Teak Front Cornice Frieze (x=4..54, y=9..13)
    cv.rect(4, 9, 54, 13, cha[3])
    cv.box_outline(4, 9, 54, 13, dw[0])
    cv.hline(5, 53, 9, cha[6])
    cv.hline(5, 53, 10, org[4])
    for gx in range(8, 51, 4):
        cv.px(gx, 11, org[5])
        cv.px(gx + 1, 11, cha[1])
        cv.px(gx, 12, org[3])
    # Central gilded shell/helm medallion & corner brass finials
    cv.rect(26, 8, 32, 12, org[3])
    cv.rect(27, 9, 31, 11, org[5])
    cv.px(29, 9, yel[5])
    cv.px(29, 10, red[3])
    for fx in (5, 53):
        cv.vline(fx, 1, 3, org[4])
        cv.px(fx, 1, yel[5])
        cv.px(fx - 1 if fx > 30 else fx + 1, 2, org[3])

    # Recessed Dark Hull Cabin Back Wall (x=8..50, y=14..27)
    cv.rect(8, 14, 50, 27, dw[1])
    for hy in (16, 19, 22, 25):
        cv.hline(9, 49, hy, dw[0])
        cv.hline(9, 49, hy + 1, dw[2])
    # Curved ship-rib knee timbers inside alcove
    cv.vline(16, 14, 25, dw[3])
    cv.vline(42, 14, 25, dw[2])

    # Brass Riveted Porthole Looking Out to Lagoon Sea (cx=29, cy=19, r=5)
    cv.ellipse_fill(29, 19, 5.4, 5.2, dw[0])
    cv.ellipse_fill(29, 19, 4.6, 4.4, org[3])
    cv.ellipse_fill(29, 18.7, 4.2, 4.0, org[4])
    cv.ellipse_fill(29, 19, 3.1, 3.0, gls[1])
    # Sea horizon + lagoon turquoise wave + diagonal sunlit glass reflection
    cv.hline(27, 31, 19, gls[3])
    cv.hline(27, 31, 20, gls[4])
    cv.hline(28, 30, 21, gls[2])
    cv.line(27, 18, 29, 16, gls[6])
    cv.px(30, 17, gls[5])
    # 4 brass porthole bolts + top hinge & side dog-latch
    for bx, by in ((29, 15), (29, 23), (25, 19), (33, 19)):
        cv.px(bx, by, yel[5])
    cv.px(34, 19, org[5])

    # Warm Brass Gimbal Wall Lantern on Right Bulkhead (x=38..40, y=16..21)
    cv.px(39, 16, org[3])
    cv.rect(38, 17, 40, 20, org[4])
    cv.px(39, 18, yel[5])
    cv.px(39, 19, org[5])
    cv.hline(38, 40, 21, dw[0])


def _draw_bunk_bedding_drapes_and_chest(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw plush captain's bedding, tricorn hat, crimson velvet drapes & sea-chest."""
    dw = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    mpl = pal.ramp("maple")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    kin = pal.ramp("kinari")
    nav = pal.ramp("navy")
    wht = pal.ramp("white")
    kuro = pal.ramp("kuro")
    stl = pal.ramp("steel")

    # 3/4 Mattress Deck, Cream Sheet & Twin Gold-Piped Pillows (x=8..50, y=23..36)
    cv.rect(8, 24, 50, 35, crm[3])
    cv.rect(8, 24, 50, 31, crm[4])
    cv.hline(9, 49, 24, crm[6])
    cv.hline(14, 18, 35, dw[0])
    # Plump pillows at left headboard (x=10..20, y=23..30)
    cv.rect(10, 23, 18, 26, kin[5])
    cv.box_outline(10, 23, 18, 26, kin[1])
    cv.hline(11, 17, 24, wht[6])
    cv.px(18, 24, org[4])
    cv.rect(11, 26, 20, 30, crm[5])
    cv.box_outline(11, 26, 20, 30, crm[2])
    cv.hline(12, 19, 27, crm[6])
    cv.px(20, 28, org[4])

    # Lush Crimson Velvet Quilt Top Plane & Gold-Tasseled Overhang (x=20..50, y=24..36)
    cv.rect(21, 24, 50, 31, red[2])
    cv.hline(21, 49, 24, red[3])
    # Folded cream linen turn-down sheet collar at x=20..22
    cv.rect(20, 24, 22, 32, crm[5])
    cv.vline(20, 24, 32, crm[2])
    cv.vline(22, 24, 32, org[4])
    # Diamond gold-thread quilting across top crimson bedspread
    for qx in range(25, 48, 5):
        cv.px(qx, 26, red[3])
        cv.px(qx + 1, 27, org[4])
        cv.px(qx + 2, 28, red[1])
        cv.px(qx, 29, red[3])
    # Front vertical quilt skirt hanging over mattress rail (y=31..35)
    cv.rect(18, 31, 47, 35, red[1])
    cv.hline(18, 47, 31, red[3])
    cv.hline(18, 47, 35, red[0])
    for tx in range(19, 47, 3):
        cv.px(tx, 34, org[4])
        cv.px(tx, 35, yel[4])

    # Captain's Cocked Tricorn Hat + White Ostrich Plume on Bedspread (x=31..41, y=25..30)
    cv.poly_fill([(31, 29), (36, 25), (41, 29), (38, 30), (33, 30)], nav[1])
    cv.line(31, 29, 36, 25, org[4])
    cv.line(36, 25, 41, 29, org[5])
    cv.hline(32, 40, 30, nav[0])
    cv.rect(34, 27, 38, 29, nav[2])
    cv.px(35, 28, red[4])  # Crimson cockade
    cv.px(36, 28, yel[5])  # Gold cockade button
    # Sweeping white feather plume
    cv.line(37, 27, 41, 25, wht[6])
    cv.hline(38, 42, 26, crm[5])

    # Sweeping Tied-Back Crimson Velvet Drapes (Left x=5..15, Right x=43..52, y=14..37)
    # Left curtain gather
    cv.poly_fill([(6, 14), (16, 14), (13, 26), (15, 36), (6, 36)], red[2])
    cv.vline(8, 14, 35, red[3])
    cv.vline(9, 15, 25, red[4])
    cv.vline(11, 14, 35, mpl[1])
    cv.vline(13, 14, 25, red[0])
    cv.hline(7, 13, 26, org[4])  # Braided gold tie-back cord
    cv.hline(7, 13, 27, org[3])
    cv.vline(12, 28, 31, org[5])  # Hanging gold tassel
    cv.px(12, 31, yel[5])

    # Right curtain gather
    cv.poly_fill([(42, 14), (52, 14), (52, 34), (44, 34), (45, 26)], red[1])
    cv.vline(49, 14, 32, red[3])
    cv.vline(47, 14, 32, mpl[1])
    cv.vline(44, 14, 25, red[0])
    cv.hline(45, 51, 26, org[4])
    cv.hline(45, 51, 27, org[3])
    cv.vline(46, 28, 30, org[5])
    cv.px(46, 30, yel[5])

    # Turned Spiral Teak Corner Posts & Carved Bunk Apron (y=14..42)
    for px0 in (5, 51):
        cv.rect(px0, 14, px0 + 2, 42, cha[3])
        cv.vline(px0, 14, 42, dw[0])
        cv.vline(px0 + 2, 14, 42, dw[0])
        for ry in range(15, 41, 4):
            cv.px(px0 + 1, ry, cha[5])
            cv.px(px0 + 1, ry + 1, cha[6])
            cv.px(px0 + 1, ry + 2, cha[2])

    # Carved lower teak berth apron & recessed scrollwork panels (x=8..50, y=35..42)
    cv.rect(8, 36, 43, 42, cha[2])
    cv.hline(8, 43, 36, cha[5])
    cv.hline(8, 43, 42, dw[0])
    for ax in (10, 22, 33):
        cv.rect(ax, 37, ax + 8, 40, dw[2])
        cv.hline(ax + 1, ax + 7, 38, org[3])
        cv.px(ax + 4, 38, org[5])

    # Brass-Bound Teak Sea-Chest at Lower-Right Foot of Bunk (x=42..59, y=31..44)
    # 3/4 Top Lid Plane (y=31..36)
    cv.poly_fill([(44, 31), (58, 31), (59, 36), (42, 36)], cha[5])
    cv.hline(44, 58, 31, dw[0])
    cv.line(44, 31, 42, 36, dw[0])
    cv.line(58, 31, 59, 36, dw[0])
    cv.hline(44, 57, 32, cha[6])
    cv.hline(43, 58, 35, cha[7])
    # Iron/brass lid straps across top
    for sx in (46, 55):
        cv.vline(sx, 31, 36, kuro[2])
        cv.px(sx, 33, org[5])
    # Front Chest Face (x=42..59, y=36..44)
    cv.rect(42, 36, 59, 44, cha[3])
    cv.box_outline(42, 36, 59, 44, dw[0])
    cv.hline(43, 58, 37, cha[4])
    cv.hline(43, 58, 40, cha[2])
    for sx in (45, 56):
        cv.vline(sx, 36, 44, kuro[1])
        cv.px(sx, 38, stl[5])
        cv.px(sx, 42, stl[4])
    # Ornate brass shield lockplate & keyhole on chest front
    cv.rect(49, 36, 52, 40, org[4])
    cv.hline(49, 52, 36, yel[5])
    cv.px(50, 38, kuro[0])
    cv.px(51, 38, kuro[0])
    cv.px(58, 39, stl[4])


def build_captain_crimson_bunk(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_bunk_canopy_and_porthole_alcove(cv, pal)
    _draw_bunk_bedding_drapes_and_chest(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pi-f18-in-iron-brig-prison-cell.png (4x3 = 64x48px, furniture)
# ===========================================================================


def _draw_brig_masonry_and_interior_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw coral-stone brig enclosure, damp cell floor, shackles, straw pallet & mug."""
    kuro = pal.ramp("kuro")
    stn = pal.ramp("stone")
    crm = pal.ramp("cream")
    pav = pal.ramp("pavement")
    asp = pal.ramp("asphalt")
    moss = pal.ramp("moss")
    stl = pal.ramp("steel")
    strw = pal.ramp("straw")
    yel = pal.ramp("yellow")
    ear = pal.ramp("earth")
    gls = pal.ramp("glass")
    cha = pal.ramp("cha")

    # Grounded 2-step floor shadow under coral-stone piers & iron threshold
    cv.rect(4, 42, 59, 46, kuro[1])
    cv.rect(6, 43, 57, 45, kuro[0])

    # Rear Coral-Limestone Lintel & Side Pier Walls (x=5..58, y=3..43)
    cv.rect(5, 3, 58, 8, crm[3])
    cv.box_outline(5, 3, 58, 8, stn[0])
    cv.hline(6, 57, 4, crm[5])
    cv.hline(6, 57, 5, crm[4])
    for mx in range(13, 55, 9):
        cv.vline(mx, 3, 7, stn[2])

    # Interior Brig Back Wall (Coral-Stone Ashlar Courses + Sea-Moss Dampness, x=9..54, y=6..27)
    cv.rect(9, 6, 54, 13, asp[0])
    cv.rect(9, 10, 54, 13, pav[1])
    cv.rect(9, 13, 54, 27, pav[2])
    for wy in (16, 20, 24):
        cv.hline(9, 54, wy, pav[0])
        cv.hline(9, 54, wy + 1, pav[3])
    for row_i, wy in enumerate((13, 17, 21, 25)):
        offset = 5 if (row_i % 2) else 0
        for wx in range(12 + offset, 53, 10):
            cv.vline(wx, wy, min(27, wy + 2), pav[1])
    # Damp green sea-moss patches along lower brig masonry
    for mx, my in ((11, 24), (12, 25), (29, 25), (30, 26), (48, 24), (49, 25), (50, 26)):
        cv.px(mx, my, moss[2])
        cv.px(mx + 1, my, moss[1])

    # Dark Flagstone Cell Floor (x=9..54, y=28..41)
    cv.rect(9, 28, 54, 41, asp[1])
    cv.hline(9, 54, 28, asp[0])
    for fy in (32, 36):
        cv.hline(9, 54, fy, asp[0])
        cv.hline(10, 53, fy + 1, asp[2])
    for fx in (18, 28, 39, 48):
        cv.vline(fx, 29, 40, asp[0])

    # Hanging Wrought-Iron Wall Shackles & Chains on Rear Masonry (Left & Right sets)
    for ax in (18, 45):
        # Forged wall anchor plate & iron ring
        cv.rect(ax - 1, 14, ax + 2, 16, kuro[0])
        cv.px(ax, 15, stl[4])
        cv.px(ax + 1, 15, stl[3])
        # Twin hanging chains & open iron wrist manacles
        for dx, cy_end in ((-2, 22), (2, 23)):
            cx = ax + dx
            for cy in range(16, cy_end):
                cv.px(cx, cy, stl[4] if (cy % 2 == 0) else kuro[2])
            # Open curved wrist cuff
            cv.hline(cx - 1, cx + 1, cy_end, stl[5])
            cv.px(cx - 1, cy_end + 1, stl[3])
            cv.px(cx + 1, cy_end + 1, stl[4])
            cv.px(cx, cy_end + 2, kuro[0])

    # Prisoner's Rough Straw Pallet on Left Cell Floor (x=11..31, y=29..38)
    cv.poly_fill([(13, 29), (29, 29), (31, 37), (11, 38)], strw[2])
    cv.rect(13, 30, 29, 36, strw[3])
    # Tattered burlap sack blanket corner under straw
    cv.rect(12, 30, 18, 34, ear[2])
    cv.hline(13, 17, 30, ear[4])
    cv.px(15, 32, ear[1])
    # Criss-cross golden straw stalks & loose wisps
    for sx, sy in ((14, 34), (17, 31), (20, 33), (23, 30), (25, 34), (27, 32), (19, 36)):
        cv.hline(sx, sx + 3, sy, strw[4])
        cv.px(sx + 1, sy + 1, yel[4])
        cv.px(sx, sy + 1, strw[1])
    cv.px(10, 36, strw[4])
    cv.px(32, 35, yel[3])

    # Dented Tin Water Mug & Wooden Gruel Bowl on Right Floor (x=40..51, y=32..38)
    # Wooden bowl
    cv.ellipse_fill(43, 35, 3.0, 2.0, cha[2])
    cv.hline(41, 45, 34, cha[5])
    cv.hline(42, 44, 35, strw[3])
    # Tin water mug with handle & dark water glint
    cv.rect(47, 32, 50, 37, stl[3])
    cv.vline(47, 32, 37, kuro[0])
    cv.vline(48, 33, 36, stl[5])
    cv.hline(47, 50, 32, stl[6])
    cv.hline(48, 49, 33, gls[4])
    cv.hline(47, 50, 37, kuro[0])
    cv.px(51, 34, stl[4])
    cv.px(51, 35, stl[3])


def _draw_brig_roof_grid_bars_and_padlock(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw 3/4 overhead wrought-iron roof grid, corner coral piers, front bars & padlock."""
    kuro = pal.ramp("kuro")
    stl = pal.ramp("steel")
    crm = pal.ramp("cream")
    stn = pal.ramp("stone")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    moss = pal.ramp("moss")

    # Left & Right Coral-Limestone Structural Side Piers (3/4 stepped stone pillars)
    for px0 in (5, 54):
        cv.rect(px0, 6, px0 + 4, 42, crm[2])
        cv.box_outline(px0, 6, px0 + 4, 42, stn[0])
        cv.rect(px0 + 1, 6, px0 + 3, 12, crm[5])  # 3/4 sunlit top cap of pier
        for sy in range(13, 41, 6):
            cv.hline(px0 + 1, px0 + 3, sy, stn[2])
            cv.hline(px0 + 1, px0 + 3, sy + 1, crm[4])
            cv.px(px0 + 1, sy + 2, crm[5])
        # Stepped stone plinth foot at base (y=36..43)
        cv.rect(px0 - 1, 37, px0 + 5, 43, crm[3])
        cv.box_outline(px0 - 1, 37, px0 + 5, 43, stn[0])
        cv.hline(px0, px0 + 4, 38, crm[5])
        cv.px(px0 + 1, 41, moss[2])

    # 3/4 Top Plane Wrought-Iron Roof Grating (x=9..54, y=5..13)
    # Outer iron roof frame
    cv.rect(9, 5, 54, 6, kuro[2])
    cv.hline(9, 54, 5, stl[4])
    cv.rect(9, 12, 54, 14, kuro[1])
    cv.hline(9, 54, 12, stl[5])
    cv.hline(9, 54, 14, kuro[0])
    # Transverse mid roof strap (y=8..9)
    cv.hline(9, 54, 8, stl[3])
    cv.hline(9, 54, 9, kuro[0])
    # Fore-and-aft roof iron bars aligning with front vertical bars!
    bar_xs = (12, 17, 22, 26, 31, 35, 39, 44, 49, 52)
    for bx in bar_xs:
        cv.vline(bx, 5, 13, stl[4])
        cv.vline(bx + 1, 5, 13, kuro[0])
        cv.px(bx, 12, stl[6])  # Bright rivet on front roof cornice

    # Front Threshold Iron Rail & Middle Cross-Strap (leaving interior props clearly visible!)
    cv.rect(10, 40, 53, 42, kuro[1])
    cv.hline(10, 53, 40, stl[4])
    cv.hline(10, 53, 42, kuro[0])
    # Horizontal mid strap on left & right fixed panels + hinged door (x=25..40)
    cv.hline(10, 24, 26, stl[3])
    cv.hline(10, 24, 27, kuro[0])
    cv.hline(41, 53, 26, stl[3])
    cv.hline(41, 53, 27, kuro[0])
    # Central hinged cell door frame (x=25..40, y=14..42)
    cv.hline(25, 40, 15, stl[4])
    cv.hline(25, 40, 27, stl[4])
    cv.hline(25, 40, 28, kuro[0])
    cv.hline(25, 40, 39, stl[4])

    # Vertical Forged Iron Bars Across Front Face (y=14..41)
    for bx in bar_xs:
        cv.vline(bx, 14, 41, stl[4])
        cv.vline(bx + 1, 14, 41, kuro[0])
        # Sunlit top-left gleam & forged iron rivets at crossbars
        cv.vline(bx, 15, 24, stl[5])
        cv.px(bx, 26 if bx < 25 or bx > 40 else 27, stl[6])
        cv.px(bx, 40, stl[6])

    # Heavy Forged Door Hinges on Left Jamb (x=25..27)
    for hy in (18, 35):
        cv.rect(24, hy, 27, hy + 2, kuro[0])
        cv.hline(25, 26, hy + 1, stl[5])

    # Oversized Brass-and-Iron Pirate Brig Padlock & Hasp on Door Right (x=36..42, y=24..33)
    cv.rect(36, 25, 42, 28, kuro[1])  # Iron lock-plate box
    cv.box_outline(36, 25, 42, 28, kuro[0])
    # Curved steel padlock shackle
    cv.hline(38, 40, 25, stl[6])
    cv.px(37, 26, stl[5])
    cv.px(41, 26, stl[4])
    # Heavy brass padlock body (x=37..41, y=27..32)
    cv.rect(37, 27, 41, 32, org[4])
    cv.box_outline(37, 27, 41, 32, org[0])
    cv.hline(38, 40, 28, yel[5])
    cv.px(38, 29, org[5])
    # Dark keyhole slot
    cv.px(39, 29, kuro[0])
    cv.px(39, 30, kuro[0])


def build_iron_brig_prison_cell(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_brig_masonry_and_interior_props(cv, pal)
    _draw_brig_roof_grid_bars_and_padlock(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pi-f18-in-cutlass-flintlock-armory-rack.png (4x3 = 64x48px, furniture)
# ===========================================================================


def _draw_armory_teak_frame_and_top_munitions(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw 3/4 gun-room teak weapon rack frame, top cannonballs/rope & boarding pikes."""
    kuro = pal.ramp("kuro")
    dw = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    ced = pal.ramp("cedar")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    stl = pal.ramp("steel")
    cw = pal.ramp("coolwhite")
    strw = pal.ramp("straw")
    red = pal.ramp("red")

    # Grounded 2-step floor shadow under weapon rack & boarding pike butts
    cv.rect(5, 41, 59, 45, kuro[1])
    cv.rect(7, 42, 57, 44, kuro[0])

    # Main Teak Armory Cabinet Side Standards & Recessed Gun-Room Backing (x=7..52, y=6..43)
    cv.rect(9, 12, 50, 32, dw[1])
    for py in (16, 21, 26):
        cv.hline(9, 50, py, dw[0])
        cv.hline(9, 50, py + 1, dw[2])

    # 3/4 Top Shelf Plane (x=7..52, y=5..12)
    cv.poly_fill([(9, 5), (50, 5), (52, 11), (7, 11)], cha[5])
    cv.hline(9, 50, 5, dw[0])
    cv.line(9, 5, 7, 11, dw[0])
    cv.line(50, 5, 52, 11, dw[0])
    cv.hline(10, 49, 6, cha[6])
    cv.hline(8, 51, 10, cha[7])
    cv.rect(7, 11, 52, 13, cha[3])
    cv.hline(7, 52, 13, dw[0])
    # Brass corner reinforcements on top cornice
    for bx in (7, 50):
        cv.rect(bx, 10, bx + 2, 12, org[4])
        cv.px(bx + 1, 11, yel[5])

    # Top-Shelf Munitions: Wooden Shot-Garland of Cast-Iron Cannonballs + Coiled Rope + Flask
    cv.rect(11, 7, 22, 10, cha[2])
    cv.hline(11, 22, 10, dw[0])
    for cx_ball, cy_ball in ((13, 7), (16, 7), (19, 7), (15, 5), (18, 5)):
        cv.rect(cx_ball, cy_ball, cx_ball + 2, cy_ball + 2, kuro[2])
        cv.px(cx_ball, cy_ball, stl[5])
        cv.px(cx_ball + 2, cy_ball + 2, kuro[0])
    # Coiled hemp grapnel rope on center-top shelf (x=26..35, y=6..9)
    cv.ellipse_fill(30.5, 7.5, 4.5, 2.0, strw[2])
    cv.ellipse_fill(30.5, 7.3, 3.3, 1.3, strw[4])
    cv.hline(29, 32, 7, cha[3])
    # Brass priming flask on right top shelf (x=39..45, y=6..9)
    cv.rect(40, 6, 44, 9, org[4])
    cv.hline(41, 43, 6, yel[5])
    cv.px(39, 7, org[3])
    cv.px(45, 8, red[3])

    # Vertical Teak Side Posts, Center Divider & Sloped Lower Bench/Drawer Base
    for vx in (7, 50):
        cv.rect(vx, 12, vx + 2, 43, cha[3])
        cv.vline(vx, 12, 43, dw[0])
        cv.vline(vx + 2, 12, 43, dw[0])
        cv.vline(vx + 1, 13, 41, cha[5])
    # Center divider post between Cutlass Bay (left) and Flintlock Bay (right)
    cv.rect(31, 13, 32, 32, cha[3])
    cv.vline(31, 13, 32, cha[5])
    cv.vline(32, 13, 32, dw[0])

    # 3/4 Sloped Lower Armory Bench & Twin Brass-Pull Drawers (x=7..52, y=31..43)
    cv.poly_fill([(9, 31), (50, 31), (52, 35), (7, 35)], cha[4])
    cv.hline(9, 50, 31, dw[0])
    cv.hline(8, 51, 34, cha[6])
    cv.rect(7, 35, 52, 42, cha[2])
    cv.box_outline(7, 35, 52, 42, dw[0])
    for dx0, dx1 in ((10, 28), (31, 49)):
        cv.rect(dx0, 36, dx1, 40, cha[3])
        cv.box_outline(dx0, 36, dx1, 40, dw[1])
        cv.hline(dx0 + 1, dx1 - 1, 37, cha[5])
        mid_x = (dx0 + dx1) // 2
        cv.hline(mid_x - 1, mid_x + 1, 38, org[5])
        cv.px(mid_x, 39, dw[0])

    # Two Tall Naval Boarding Pikes Standing in Side Brass Rings on Right Flank (x=54..59, y=1..43)
    cv.hline(52, 59, 16, org[4])  # Brass side ring bracket
    cv.hline(52, 59, 36, org[3])
    for px_shaft, tip_y in ((55, 1), (58, 3)):
        # Ash-wood pole shaft
        cv.vline(px_shaft, tip_y + 6, 43, ced[4])
        cv.vline(px_shaft + 1, tip_y + 6, 43, dw[1])
        # Forged diamond steel spearhead + boarding hook + crimson tassel
        cv.vline(px_shaft, tip_y, tip_y + 5, stl[5])
        cv.px(px_shaft, tip_y, cw[5])
        cv.px(px_shaft - 1, tip_y + 3, stl[4])
        cv.px(px_shaft + 1, tip_y + 3, stl[3])
        cv.px(px_shaft + 1, tip_y + 4, kuro[0])
        # Crimson horsehair tassel beneath socket
        cv.px(px_shaft - 1, tip_y + 6, red[3])
        cv.px(px_shaft - 1, tip_y + 7, red[4])
        cv.px(px_shaft, tip_y + 6, org[5])


def _draw_cutlasses_flintlocks_and_powder_horns(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw 4 curved boarding cutlasses, 3 brass-mounted flintlocks & 2 ivory powder horns."""
    kuro = pal.ramp("kuro")
    dw = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    yel = pal.ramp("yellow")
    stl = pal.ramp("steel")
    cw = pal.ramp("coolwhite")
    crm = pal.ramp("cream")
    red = pal.ramp("red")

    # Notched wooden weapon rack cross-bars inside left & right bays
    cv.hline(10, 30, 17, cha[4])
    cv.hline(10, 30, 29, cha[4])
    cv.hline(33, 49, 18, cha[4])
    cv.hline(33, 49, 30, cha[4])

    # LEFT BAY: 4 Curved Pirate Boarding Cutlasses (x=12, 17, 22, 27, y=14..30)
    for cx in (12, 17, 22, 27):
        # Wire-wrapped dark grip + brass pommel cap (y=14..17)
        cv.px(cx, 14, yel[5])
        cv.vline(cx, 15, 17, dw[2])
        # Curved hemispherical brass basket hilt / knuckle-bow (x=cx..cx+2, y=15..18)
        cv.px(cx + 1, 15, org[5])
        cv.px(cx + 2, 16, org[4])
        cv.px(cx + 2, 17, org[3])
        cv.hline(cx - 1, cx + 2, 18, org[5])
        # Broad single-edged curved steel cutlass blade sweeping slightly left/forward (y=19..30)
        for dy in range(11):
            by = 19 + dy
            curve = 1 if dy >= 6 else 0
            bx = cx - curve
            cv.px(bx, by, cw[5] if dy in (2, 3, 7) else stl[6])
            cv.px(bx + 1, by, stl[4])
            cv.px(bx + 2, by, kuro[0])
        # Sharp clipped cutlass tip
        cv.px(cx - 1, 30, stl[5])

    # RIGHT BAY: 3 Brass-Mounted Sea-Service Flintlock Muskets / Blunderbuss (x=35, 40, 45)
    for idx, mx in enumerate((35, 40, 45)):
        # Octagonal steel barrel + brass barrel bands (y=14..24)
        cv.vline(mx, 14, 24, stl[5])
        cv.vline(mx + 1, 14, 24, kuro[1])
        if idx == 2:
            # Flared brass blunderbuss bell muzzle on 3rd gun!
            cv.hline(mx - 1, mx + 1, 14, org[5])
            cv.hline(mx - 1, mx + 1, 15, org[3])
        else:
            cv.px(mx, 14, cw[5])
        # Brass barrel bands
        for by_band in (17, 21):
            cv.px(mx, by_band, org[5])
            cv.px(mx + 1, by_band, org[3])
        # Flintlock swan-neck cock & steel frizzen pan (y=23..25)
        cv.px(mx + 2, 23, stl[6])
        cv.px(mx + 2, 24, org[4])
        # Polished walnut/teak flared buttstock + brass buttplate (y=25..31)
        cv.vline(mx, 25, 29, cha[4])
        cv.vline(mx + 1, 25, 30, cha[2])
        cv.rect(mx - 1, 28, mx + 1, 30, cha[5])
        cv.hline(mx - 1, mx + 1, 31, org[4])

    # LOWER RAIL: 2 Slung Curved Ivory Powder Horns & Stamped Naval Cartridge Box
    # Central black-leather naval cartridge pouch (x=26..33, y=32..37)
    cv.rect(26, 32, 33, 37, kuro[1])
    cv.box_outline(26, 32, 33, 37, kuro[0])
    cv.hline(27, 32, 33, stl[3])
    cv.px(29, 34, org[5])
    cv.px(30, 34, yel[5])
    cv.px(29, 35, org[4])

    # Left & Right Curved Ivory-and-Brass Powder Horns slung on crimson cords
    for hx, dir_x in ((13, 1), (46, -1)):
        # Crimson sling cord from bench lip
        cv.line(hx, 31, hx + 2 * dir_x, 34, red[3])
        cv.line(hx + 6 * dir_x, 31, hx + 5 * dir_x, 35, red[2])
        # Curved pale horn body
        cv.hline(hx + 1 * dir_x, hx + 5 * dir_x, 35, crm[5])
        cv.hline(hx + 2 * dir_x, hx + 6 * dir_x, 36, crm[4])
        cv.hline(hx + 3 * dir_x, hx + 5 * dir_x, 37, crm[2])
        cv.px(hx + 2 * dir_x, 35, crm[6])
        # Brass wide base plug & brass pouring nozzle tip
        cv.vline(hx + 6 * dir_x, 34, 36, org[4])
        cv.px(hx + 6 * dir_x, 34, yel[5])
        cv.px(hx, 34, org[5])
        cv.px(hx + 1 * dir_x, 34, dw[1])


def build_cutlass_flintlock_armory_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_armory_teak_frame_and_top_munitions(cv, pal)
    _draw_cutlasses_flintlocks_and_powder_horns(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pi-f18-in-doubloon-hoard-pile.png (4x3 = 64x48px, furniture)
# ===========================================================================


def _draw_cascading_gold_doubloon_mounds(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpt multi-lobed 3/4 gold doubloon mounds with clustered coin-stack texture."""
    kuro = pal.ramp("kuro")
    org = pal.ramp("orange")
    rt = pal.ramp("rooftile")
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    wht = pal.ramp("white")
    cha = pal.ramp("cha")
    stl = pal.ramp("steel")

    # Organic Multi-Lobe Grounded Shadow (never a rectangular box)
    cv.ellipse_fill(31.5, 36.0, 27.5, 9.0, kuro[1])
    cv.ellipse_fill(19.0, 38.5, 15.0, 6.5, kuro[0])
    cv.ellipse_fill(44.0, 38.0, 15.0, 6.5, kuro[0])
    cv.ellipse_fill(31.5, 41.0, 14.0, 4.5, kuro[0])

    # Sculpt 4 overlapping 3/4 gold doubloon dunes (deep bronze base -> rich gold mid -> sunlit crest)
    dunes = [
        (31.5, 29.0, 24.0, 9.5),   # Rear central hoard bed beneath chest
        (18.0, 34.8, 14.8, 7.4),   # Left cascading gold lobe
        (45.0, 34.5, 14.2, 7.4),   # Right cascading gold lobe
        (31.5, 37.5, 14.0, 6.2),   # Front-center spilled coin apron
    ]
    for cx, cy, rx, ry in dunes:
        cv.ellipse_fill(cx, cy + 0.8, rx + 0.6, ry + 0.5, org[0])
        cv.ellipse_fill(cx, cy, rx, ry, org[2])
        cv.ellipse_fill(cx - 0.5, cy - 0.7, rx * 0.88, ry * 0.84, org[3])
        cv.ellipse_fill(cx - 1.0, cy - 1.3, rx * 0.74, ry * 0.70, org[4])
        cv.ellipse_fill(cx - 1.6, cy - 1.9, rx * 0.54, ry * 0.50, org[5])
        cv.ellipse_fill(cx - 2.2, cy - 2.4, rx * 0.34, ry * 0.32, rt[6])

    # Organic Clustered Doubloon Coin-Rims & Sunlit Bullion Pockets (avoiding uniform brick grid)
    for cy in range(23, 43, 2):
        for cx in range(7, 57, 3):
            hval = (cx * 37 + cy * 19) % 17
            if hval > 7:
                continue
            cur = cv.get(cx, cy)
            if cur[3] == 0 or cur in (kuro[0], kuro[1], org[0]):
                continue
            if cy < 34 and hval in (0, 1, 2):
                cv.hline(cx, cx + 1, cy, yel[5] if hval == 0 else rt[6])
                if cv.get(cx, cy + 1)[3] != 0:
                    cv.hline(cx, cx + 1, cy + 1, org[3])
            elif hval in (3, 4, 5):
                cv.hline(cx, cx + 1, cy, org[5] if cy < 37 else org[4])
                if cv.get(cx, cy + 1)[3] != 0:
                    cv.px(cx + 1, cy + 1, org[2] if cy < 38 else cha[2])

    # Stacked Cylindrical Coin Columns & Scattered Loose Coins Around Perimeter
    for sx, sy, h_stack in ((8, 37, 4), (24, 41, 4), (38, 41, 3), (53, 36, 4)):
        for k in range(h_stack):
            yy = sy - k
            cv.hline(sx, sx + 2, yy, org[5] if k == h_stack - 1 else (org[3] if k % 2 else org[2]))
        cv.px(sx + 1, sy - h_stack + 1, yel[5])
    # Loose spilled gold doubloons & silver pieces-of-eight nestled cleanly on cave floor
    for lx, ly, is_silver in (
        (3, 37, False), (6, 41, True), (13, 43, False), (21, 44, False),
        (34, 44, True), (43, 43, False), (53, 42, True), (58, 38, False),
    ):
        cv.hline(lx, lx + 1, ly, stl[6] if is_silver else org[5])
        cv.hline(lx, lx + 1, ly + 1, kuro[0] if is_silver else org[1])

    # Crisp 4-point star sparkles on sunlit gold crests
    for gx, gy in ((16, 29), (28, 35), (46, 28), (50, 34)):
        cv.px(gx, gy, wht[6])
        cv.px(gx - 1, gy, yel[5])
        cv.px(gx + 1, gy, yel[5])
        cv.px(gx, gy - 1, crm[6])
        cv.px(gx, gy + 1, org[5])


def _draw_open_pirate_chest_crown_goblets_and_gems(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw open iron-banded treasure chest, golden crown, jeweled goblets, pearls & gems."""
    kuro = pal.ramp("kuro")
    dw = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    stl = pal.ramp("steel")
    org = pal.ramp("orange")
    rt = pal.ramp("rooftile")
    yel = pal.ramp("yellow")
    red = pal.ramp("red")
    fol = pal.ramp("foliage")
    blu = pal.ramp("blue")
    crm = pal.ramp("cream")
    wht = pal.ramp("white")

    # Open Iron-Banded Pirate Treasure Chest Sitting Atop Central Mound (x=19..44, y=4..28)
    # Thrown-back arched oak lid (x=20..43, y=4..13)
    cv.poly_fill([(22, 4), (41, 4), (44, 10), (43, 13), (20, 13), (19, 10)], dw[2])
    cv.hline(22, 41, 4, dw[0])
    cv.hline(22, 41, 5, cha[4])
    cv.hline(21, 42, 7, cha[3])
    # Crimson velvet inner lining visible inside raised lid (x=21..42, y=9..13)
    cv.rect(21, 9, 42, 13, red[1])
    cv.hline(21, 42, 9, red[3])
    # Forged iron lid straps & rivets
    for ix in (20, 27, 36, 42):
        cv.vline(ix, 5, 13, kuro[1])
        cv.px(ix, 6, stl[5])
        cv.px(ix, 10, stl[4])

    # Overflowing Chest Interior Cavity Packed with Gold & Faceted Gems (x=20..43, y=12..19)
    cv.rect(20, 13, 43, 19, org[3])
    cv.ellipse_fill(31.5, 15.5, 11.0, 3.2, org[5])
    cv.ellipse_fill(30.0, 15.0, 8.0, 2.2, rt[6])
    for jx, jy, col_hi, col_lo in (
        (23, 15, red[4], red[2]),     # Ruby inside chest
        (28, 14, fol[6], fol[3]),     # Emerald inside chest
        (34, 15, blu[5], blu[2]),     # Sapphire inside chest
        (39, 16, red[5], red[2]),     # Ruby spilling over right rim
        (31, 16, wht[6], yel[5]),     # Diamond sparkle
    ):
        cv.px(jx, jy, col_hi)
        cv.px(jx + 1, jy, col_lo)
        cv.px(jx, jy + 1, col_lo)

    # Chest Lower Teak Body, Iron Straps & Ornate Golden Lockplate (x=19..44, y=18..28)
    cv.rect(19, 18, 44, 28, cha[3])
    cv.box_outline(19, 18, 44, 28, dw[0])
    cv.hline(20, 43, 19, cha[5])
    cv.hline(20, 43, 23, dw[1])
    cv.hline(20, 43, 24, cha[4])
    for ix in (19, 26, 37, 43):
        cv.vline(ix, 18, 28, kuro[1])
        cv.vline(ix + (1 if ix < 43 else 0), 19, 27, stl[3])
        cv.px(ix, 20, stl[5])
        cv.px(ix, 26, stl[4])
    # Golden escutcheon shield lockplate in center of chest front (x=29..34, y=18..24)
    cv.rect(29, 18, 34, 23, org[4])
    cv.hline(29, 34, 18, yel[5])
    cv.px(30, 24, org[3])
    cv.px(33, 24, org[3])
    cv.hline(31, 32, 24, org[4])
    cv.px(31, 20, kuro[0])
    cv.px(32, 20, kuro[0])
    cv.px(31, 21, kuro[0])

    # Hero Relic 1: Jeweled Golden Royal Crown on Upper-Left Mound (x=9..18, y=19..27)
    cv.rect(10, 22, 17, 26, red[2])  # Crimson velvet crown cap
    cv.hline(9, 18, 26, crm[5])      # White ermine/pearl base band
    cv.hline(9, 18, 27, org[2])
    cv.rect(9, 23, 18, 25, org[4])
    # 5 golden crown points with pearl tips
    for px_pt, py_top in ((9, 20), (11, 19), (14, 18), (16, 19), (18, 20)):
        cv.vline(px_pt, py_top + 1, 23, org[5])
        cv.px(px_pt, py_top, wht[6] if px_pt == 14 else yel[5])
    # Crown jewels (emerald, central ruby, sapphire)
    cv.px(11, 24, fol[5])
    cv.px(14, 24, red[4])
    cv.px(16, 24, blu[4])

    # Hero Relic 2: Upright Jeweled Gold Chalice on Right Mound (x=47..53, y=18..28)
    cv.ellipse_fill(50, 19.5, 3.2, 1.5, org[5])
    cv.hline(48, 52, 19, red[2])  # Ruby wine inside goblet rim
    cv.poly_fill([(47, 20), (53, 20), (51, 24), (49, 24)], org[4])
    cv.vline(48, 20, 23, yel[5])
    cv.px(50, 22, fol[5])         # Emerald set in chalice cup
    cv.vline(50, 24, 26, org[3])  # Stem
    cv.px(50, 25, yel[5])
    cv.hline(48, 52, 27, org[5])  # Footed base
    cv.hline(48, 52, 28, org[1])

    # Hero Relic 3: Tipped Ruby-Set Gold Goblet Spilling Wine on Lower-Left Slope (x=10..18, y=32..39)
    cv.poly_fill([(10, 35), (15, 32), (17, 37), (12, 39)], dw[0])
    cv.poly_fill([(11, 35), (15, 33), (16, 37), (12, 38)], org[4])
    cv.line(11, 35, 15, 33, yel[5])
    cv.vline(11, 35, 37, red[2])
    cv.px(14, 35, red[4])
    cv.line(15, 36, 17, 37, org[3])
    cv.vline(18, 36, 39, org[5])
    cv.vline(19, 36, 39, dw[0])

    # Lustrous White Pearl Necklace Strands Draped Out of Chest & Across Front Mound
    pearl_pts_a = [(38, 17), (40, 19), (41, 21), (42, 24), (41, 27), (39, 29), (37, 30)]
    pearl_pts_b = [(22, 32), (24, 34), (27, 35), (30, 35), (33, 34), (35, 32)]
    for pts in (pearl_pts_a, pearl_pts_b):
        for i, (px_p, py_p) in enumerate(pts):
            cv.px(px_p, py_p, wht[6] if i % 2 == 0 else crm[5])
            cv.px(px_p, py_p + 1, crm[2])

    # Loose Faceted Emeralds, Rubies & Sapphires Sparkling Across the Hoard
    for gx, gy, hi, mid, lo in (
        (20, 31, fol[6], fol[4], fol[2]),
        (36, 31, red[5], red[3], red[1]),
        (29, 39, blu[5], blu[3], blu[1]),
        (44, 36, fol[6], fol[4], fol[2]),
        (49, 39, red[5], red[3], red[1]),
    ):
        cv.px(gx, gy, hi)
        cv.px(gx + 1, gy, mid)
        cv.px(gx, gy + 1, mid)
        cv.px(gx + 1, gy + 1, lo)


def build_doubloon_hoard_pile(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_cascading_gold_doubloon_mounds(cv, pal)
    _draw_open_pirate_chest_crown_goblets_and_gems(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging, Mechanical Palette/Alpha Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pi-f18-in-captain-crimson-bunk.png", (64, 48), build_captain_crimson_bunk),
    ("pi-f18-in-iron-brig-prison-cell.png", (64, 48), build_iron_brig_prison_cell),
    ("pi-f18-in-cutlass-flintlock-armory-rack.png", (64, 48), build_cutlass_flintlock_armory_rack),
    ("pi-f18-in-doubloon-hoard-pile.png", (64, 48), build_doubloon_hoard_pile),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f77_pirate_interiors_b_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F77 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F77 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F77 Pirate-Isles Final 4 Indoor Furniture Sprites B"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (pirate-isles.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
