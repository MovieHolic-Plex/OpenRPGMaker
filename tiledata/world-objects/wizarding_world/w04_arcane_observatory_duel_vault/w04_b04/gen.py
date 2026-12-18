#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b04.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b04
Title: 기숙사 휴게실 벽난로·체스탁자·안락소파·초상화 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left lighting)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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
# 1. wz-w04-com-fpl (4x3 = 64x48, formClass C)
# Grand carved stone wizard common-room hearth blazing vivid magical emerald travel flames.
# ---------------------------------------------------------------------------
def make_com_fpl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    grn = R["green"]
    tea = R["teal"]
    fol = R["foliage"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Upper Stone Chimney Breast & Carved Heraldic Overmantel (x=10..53, y=3..14)
    c.poly([(12, 3), (51, 3), (53, 7), (10, 7)], stn[4])
    c.hline(12, 51, 3, stn[5])
    c.rect(10, 7, 53, 14, stn[3])
    c.vline(10, 7, 14, stn[5])
    c.vline(53, 7, 14, stn[2])
    # Crimson & gold common-room shield crest centered on chimney breast
    c.rect(28, 6, 35, 11, red[2])
    c.frame(28, 6, 35, 11, yel[4])
    c.px(31, 8, yel[5])

    # Mantelpiece props: Brass candlesticks left/right + emerald Floo-powder pot on left
    c.rect(15, 10, 18, 13, tea[3])
    c.hline(15, 18, 10, yel[4])
    for cx_c in (12, 50):
        c.vline(cx_c, 9, 13, yel[4])
        c.vline(cx_c, 7, 8, R["cream"][5])

    # Wide 3/4 Carved Oak Mantelpiece Shelf (x=5..58, y=13..18)
    c.poly([(7, 13), (56, 13), (58, 17), (5, 17)], wod[4])
    c.hline(7, 56, 13, ced[5])
    c.hline(5, 58, 17, ced[5])
    c.hline(6, 57, 18, dkw[1])

    # Carved Limestone Fireplace Surround & Fluted Pilasters (x=6..57, y=19..40)
    c.rect(6, 19, 57, 40, stn[3])
    for px0 in (6, 49):
        c.rect(px0, 19, px0 + 8, 40, con[3] if px0 > 30 else con[4])
        c.vline(px0, 19, 40, stn[5])
        c.vline(px0 + 4, 21, 38, stn[2])
    # Stone masonry block joints across lintel
    for jx in (18, 27, 36, 45):
        c.vline(jx, 19, 23, stn[2])
    c.hline(15, 48, 23, stn[2])

    # Deep Soot-Darkened Gothic Arched Firebox Opening (x=17..46, y=24..40)
    c.rect(17, 25, 46, 40, kur[0])
    c.hline(19, 44, 24, kur[0])
    # Brick courses faintly visible on firebox backwall
    for by in (27, 30, 33):
        c.hline(19, 44, by, kur[1])
    # Charred hearth logs & iron andirons at bottom of firebox (y=36..40)
    c.rect(22, 37, 41, 39, dkw[1])
    c.vline(20, 35, 40, kur[3])
    c.vline(43, 35, 40, kur[3])
    c.px(20, 35, yel[4])
    c.px(43, 35, yel[4])

    # Raised 3/4 Flagstone Hearth Fender Step (x=4..59, y=40..44)
    c.poly([(6, 40), (57, 40), (59, 43), (4, 43)], stn[4])
    c.hline(4, 59, 43, stn[5])
    c.hline(4, 59, 44, stn[2])
    # Subtle emerald glow reflection on hearth stone in front of fire
    c.hline(23, 40, 41, tea[2])

    c.shadow_under(4, 59, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline vivid blazing Emerald Floo Travel Flames & mantle candle glints!
    c.px_if_opaque(12, 6, yel[5])
    c.px_if_opaque(50, 6, yel[5])
    # Roaring multi-tongue emerald-and-teal magical fire inside firebox (x=21..42, y=26..38)
    c.poly([(22, 38), (24, 30), (28, 34), (31, 26), (35, 32), (38, 28), (41, 38)], grn[2])
    c.poly([(24, 38), (26, 32), (31, 28), (35, 33), (38, 30), (39, 38)], grn[3])
    c.poly([(27, 38), (31, 30), (35, 38)], grn[4])
    floo_sparks = [
        (31, 26, grn[5]), (31, 29, wht[6]), (31, 31, grn[5]), (30, 33, wht[6]),
        (25, 31, tea[5]), (26, 34, grn[5]), (37, 29, tea[5]), (36, 33, grn[5]),
        (29, 36, wht[6]), (32, 36, grn[5]), (34, 35, tea[5]),
        (27, 27, tea[5]), (35, 27, grn[5]), (31, 41, tea[4]),
    ]
    for fx, fy, fcol in floo_sparks:
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-com-sof (3x2 = 48x32, formClass B)
# Plush tufted crimson-velvet common room Chesterfield sofa with gold tassel cushions.
# ---------------------------------------------------------------------------
def make_com_sof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    wod = R["wood"]
    yel = R["yellow"]
    ora = R["orange"]

    # Thick Rolled Tufted Crimson Chesterfield Backrest (x=6..41, y=5..16)
    c.rect(7, 5, 40, 16, red[2])
    c.hline(8, 39, 5, red[3])
    c.hline(7, 40, 6, red[3])
    # Deep diamond tufting buttons across backrest
    for bx in range(11, 38, 5):
        c.px(bx, 9, mapl[0])
        c.px(bx - 1, 8, red[4])
        c.px(bx + 2, 12, mapl[0])

    # Three Plush 3/4 Crimson Seat Cushions (x=9..38, y=15..21)
    for sx0 in (9, 19, 29):
        c.rect(sx0, 15, sx0 + 8, 20, red[2])
        c.hline(sx0, sx0 + 8, 15, red[3])
        c.hline(sx0, sx0 + 8, 20, mapl[1])
        c.vline(sx0 + 8, 15, 20, mapl[0])

    # Two Gold-Tasseled Velvet Throw Pillows nestled in sofa corners
    c.poly([(10, 11), (15, 12), (14, 17), (9, 16)], yel[3])
    c.line(10, 11, 14, 12, yel[4])
    c.poly([(37, 11), (32, 12), (33, 17), (38, 16)], ora[3])
    c.line(33, 12, 37, 11, yel[4])

    # Rolled Scroll Armrests on Left (x=3..9) & Right (x=38..44) with Brass Nailheads
    for ax0, is_left in ((3, True), (38, False)):
        c.rect(ax0, 11, ax0 + 6, 23, red[2] if is_left else mapl[2])
        c.ellipse(ax0 + 3, 13, 3.2, 2.8, red[3] if is_left else red[2])
        c.ellipse_ring(ax0 + 3, 14, 2.2, 2.0, yel[4], 16)

    # Lower Tufted Front Apron, Gold Fringe Skirt & Walnut Bun Feet (y=21..28)
    c.rect(5, 21, 42, 25, mapl[2])
    c.hline(5, 42, 25, yel[3])
    for tx in range(6, 42, 3):
        c.px(tx, 26, ora[3])
    for fx in (6, 22, 39):
        c.rect(fx, 26, fx + 2, 28, wod[2])

    c.shadow_under(5, 42, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gold pillow tassels & velvet highlights
    c.px_if_opaque(12, 13, yel[5])
    c.px_if_opaque(35, 13, yel[5])
    c.px_if_opaque(6, 12, aka[5])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-com-chs (2x2 = 32x32, formClass B)
# Carved walnut wizard chess table topped with marble checkered board and sculpted stone pieces.
# ---------------------------------------------------------------------------
def make_com_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]
    kur = R["kuro"]
    red = R["red"]
    yel = R["yellow"]

    # Turned walnut central pedestal & 4 scrolled tripod legs (y=17..29)
    c.rect(14, 17, 17, 25, wod[3])
    c.vline(14, 17, 25, ced[4])
    c.hline(14, 17, 21, yel[3])
    c.line(14, 24, 8, 28, ced[4])
    c.line(14, 25, 9, 28, wod[3])
    c.line(17, 24, 23, 28, wod[2])
    c.line(17, 25, 22, 28, dkw[2])

    # 3/4 Carved Walnut Chess Table Top & Apron (x=4..27, y=7..17)
    c.poly([(6, 7), (25, 7), (27, 15), (4, 15)], wod[4])
    c.hline(6, 25, 7, ced[5])
    c.rect(4, 15, 27, 17, wod[3])
    c.hline(4, 27, 15, ced[4])
    c.px(15, 16, yel[4])

    # Inlaid 6x4 Checkered White-and-Slate Marble Chessboard (x=8..23, y=8..14)
    for ry in range(3):
        for cx_i in range(6):
            sq_col = wht[5] if (ry + cx_i) % 2 == 0 else kur[2]
            x0 = 8 + cx_i * 2 + (1 if cx_i >= 3 else 0)
            y0 = 8 + ry * 2
            c.rect(x0, y0, x0 + 1, y0 + 1, sq_col)

    # Sculpted Miniature Stone Wizard Chessmen standing in 3/4 battle formation!
    # Ivory side (left): tall King, Knight, Pawn
    c.vline(10, 5, 9, wht[6])
    c.px(10, 5, yel[4])
    c.vline(12, 7, 11, wht[5])
    c.px(14, 10, R["cream"][5])
    # Dark-iron / Crimson side (right): King, Rook, advancing Knight
    c.vline(21, 5, 9, red[3])
    c.px(21, 5, yel[4])
    c.vline(19, 8, 12, kur[3])
    c.vline(17, 7, 10, red[4])

    c.shadow_ellipse(16, 29, 8.5, 1.6, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline magical movement spark under advancing wizard chess knight!
    c.px_if_opaque(17, 10, R["glass"][6])
    c.px_if_opaque(10, 5, yel[5])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-com-chr (2x2 = 32x32, formClass B)
# High-backed dark-leather wizard wingback reading armchair beside a small footstool.
# ---------------------------------------------------------------------------
def make_com_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cha = R["cha"]
    mapl = R["maple"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    red = R["red"]

    # High-backed Oxblood/Brown Leather Wingback Armchair positioned left-center (x=4..21, y=3..27)
    # High tufted backrest & side ear-wings
    c.rect(6, 4, 18, 17, cha[3])
    c.hline(7, 17, 3, cha[5])
    # Flared wingback ears on left (x=4..6) and right (x=18..20)
    c.poly([(4, 6), (6, 4), (6, 14), (4, 12)], cha[5])
    c.poly([(18, 4), (20, 6), (20, 12), (18, 14)], cha[2])
    # Tufting buttons on leather back
    for bx, by in ((9, 7), (15, 7), (12, 10), (9, 13), (15, 13)):
        c.px(bx, by, cha[1])

    # Rolled leather armrests & cozy seat cushion with draped crimson-gold tartan throw
    c.rect(5, 14, 20, 22, cha[3])
    c.rect(4, 13, 7, 21, cha[4])
    c.rect(18, 13, 21, 21, cha[2])
    c.rect(8, 15, 17, 19, cha[4])
    # Draped house scarf/blanket corner over left arm
    c.rect(6, 16, 9, 21, red[2])
    c.hline(6, 9, 19, yel[4])
    # Brass nailheads & short carved walnut cabriole legs
    for ny in (15, 18, 21):
        c.px(5, ny, yel[4])
        c.px(19, ny, yel[3])
    c.rect(5, 23, 7, 26, wod[3])
    c.rect(18, 23, 20, 26, wod[2])

    # Matching Miniature Tufted Leather Footstool tucked at front-right (x=19..28, y=21..28)
    c.poly([(20, 21), (27, 21), (28, 24), (19, 24)], cha[4])
    c.hline(20, 27, 21, cha[5])
    c.px(23, 22, cha[2])
    c.rect(19, 25, 28, 26, wod[3])
    c.px(20, 27, wod[2])
    c.px(27, 27, wod[2])

    c.shadow_under(5, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline leather sheen & brass tack glint
    c.px_if_opaque(8, 4, cha[6])
    c.px_if_opaque(7, 19, yel[5])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-com-tbl (3x2 = 48x32, formClass B)
# Round oak dormitory study table cluttered with parchment essays, quills, and pumpkin-juice goblets.
# ---------------------------------------------------------------------------
def make_com_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    wht = R["white"]

    # Heavy turned oak trestle pedestal & 4 splayed feet beneath round tabletop (y=17..28)
    c.rect(20, 19, 27, 25, dkw[2])
    c.rect(11, 18, 13, 27, wod[3])
    c.vline(11, 18, 27, ced[4])
    c.rect(34, 18, 36, 27, dkw[2])
    c.hline(12, 35, 24, wod[3])

    # 3/4 Oval Carved Oak Study Tabletop (cx=23.5, cy=13, rx=19.5, ry=7.5)
    c.ellipse(23.5, 14.8, 19.5, 7.2, wod[2])  # Thick front rim bevel
    c.ellipse(23.5, 13.0, 19.5, 7.2, flw[3])
    c.ellipse(23.0, 12.5, 17.5, 6.0, ced[4])
    # Horizontal oak plank grain seams across round tabletop
    for py in (10, 13, 16):
        c.hline(8, 39, py, wod[3])

    # Cluttered Student Homework Props on Tabletop:
    # 1) Open crimson-bound spellbook on left (x=9..17, y=10..15)
    c.rect(9, 11, 17, 15, red[2])
    c.rect(10, 11, 16, 14, cre[5])
    c.vline(13, 11, 14, wod[2])

    # 2) Curling parchment essay scroll & inkwell with white feather quill in center (x=19..29, y=7..16)
    c.poly([(19, 10), (27, 10), (28, 16), (20, 16)], cre[5])
    c.hline(21, 26, 12, dkw[2])
    c.hline(21, 25, 14, dkw[2])
    c.rect(28, 10, 30, 12, R["kuro"][2])
    c.line(29, 10, 32, 6, wht[6])

    # 3) Two Brass Goblets brimming with bright orange Pumpkin Juice on right (x=33..39, y=9..15)
    for gx, gy in ((33, 11), (37, 9)):
        c.rect(gx, gy, gx + 2, gy + 2, yel[4])
        c.px(gx + 1, gy, ora[4])  # Pumpkin juice fill!
        c.px(gx + 1, gy + 3, ora[3])
        c.hline(gx, gx + 2, gy + 4, yel[3])

    c.shadow_ellipse(23.5, 28.5, 15.0, 2.0, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline pumpkin juice & brass goblet glints
    c.px_if_opaque(34, 11, ora[5])
    c.px_if_opaque(38, 9, ora[5])
    c.px_if_opaque(33, 12, yel[5])
    c.px_if_opaque(31, 7, wht[6])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-com-prt (2x3 = 32x48, formClass B, hang=true)
# Ornate gilded frame wall portrait of a bearded robed wizard holding a glowing lantern.
# ---------------------------------------------------------------------------
def make_com_prt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wod = R["wood"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    red = R["red"]
    mapl = R["maple"]
    kin = R["kinari"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Ornate Baroque Gilded Gold Portrait Frame with arched crown scroll (x=4..27, y=3..44) — hang=true
    c.rect(12, 2, 19, 4, yel[4])  # Top carved crest cartouche
    c.rect(4, 4, 27, 43, ora[3])
    c.frame(4, 4, 27, 43, yel[4])
    c.hline(4, 27, 4, yel[5])
    c.vline(4, 4, 43, yel[4])
    c.frame(6, 6, 25, 41, wod[2])

    # Deep midnight-indigo oil canvas interior (x=7..24, y=7..40)
    c.rect(7, 7, 24, 40, nav[0])
    c.rect(7, 7, 16, 22, nav[1])

    # Painted Moving Headmaster Wizard Figure inside Portrait:
    # Crimson & gold-trimmed wizard robes (y=24..40)
    c.poly([(9, 40), (12, 24), (19, 24), (22, 40)], mapl[2])
    c.poly([(10, 40), (12, 24), (15, 24), (15, 40)], red[2])
    c.vline(15, 25, 40, yel[4])

    # Face & Long Flowing Silver Beard (x=13..18, y=15..29)
    c.rect(13, 16, 17, 20, kin[3])
    c.px(14, 18, nav[0])  # Twinkling eye
    c.px(16, 18, nav[0])
    c.poly([(13, 20), (18, 20), (16, 30), (14, 29)], cwh[4])
    c.vline(14, 20, 28, wht[5])

    # Pointed Indigo-and-Gold Wizard Hat (y=8..16)
    c.hline(11, 19, 15, nav[2])
    c.hline(12, 18, 14, yel[4])
    c.poly([(12, 14), (18, 14), (16, 8)], nav[2])

    # Raised wizard hand holding a gleaming miniature brass lantern on right (x=19..23, y=21..28)
    c.px(20, 22, kin[3])
    c.rect(20, 23, 22, 27, ora[3])
    c.rect(20, 24, 22, 26, yel[4])

    c.outline_silhouette(ink)

    # Post-outline glowing lantern light in portrait & gold frame glints
    c.px_if_opaque(21, 25, wht[6])
    c.px_if_opaque(21, 24, yel[5])
    c.px_if_opaque(15, 3, wht[6])
    c.px_if_opaque(5, 5, yel[5])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-com-trp (3x3 = 48x48, formClass B)
# Grand brass-framed wizard house-points display holding four giant hourglasses of ruby, emerald, gold, and sapphire.
# ---------------------------------------------------------------------------
def make_com_trp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    grn = R["green"]
    tea = R["teal"]
    blu = R["blue"]

    # Stepped gothic dark-oak & gilded-brass cabinet base (x=3..44, y=38..44)
    c.rect(3, 41, 44, 44, wod[2])
    c.hline(3, 44, 41, ced[4])
    c.rect(5, 37, 42, 40, dkw[2])
    c.hline(5, 42, 37, yel[4])

    # 3/4 Gothic Pinnacled Top Canopy & Brass Spires (x=4..43, y=4..11)
    c.poly([(6, 5), (41, 5), (43, 9), (4, 9)], wod[4])
    c.hline(6, 41, 5, ced[5])
    c.rect(4, 9, 43, 11, ora[3])
    c.hline(4, 43, 9, yel[4])
    for sx in (6, 15, 24, 33, 41):
        c.vline(sx, 2, 5, yel[4])

    # Dark velvet niche backing & 5 brass gothic colonnette dividers (y=12..36)
    c.rect(5, 12, 42, 36, dkw[0])
    for dx in (5, 14, 23, 32, 41):
        c.vline(dx, 12, 36, yel[4] if dx < 28 else ora[3])
        c.vline(dx + 1 if dx < 41 else dx, 12, 36, wod[3])

    # Four Giant Crystal House-Point Hourglasses: Ruby, Emerald, Gold, Sapphire
    houses = [
        (7, red[3], red[5], 28),      # Ruby house
        (16, grn[3], tea[5], 27),     # Emerald house (leading slightly!)
        (25, ora[4], yel[5], 30),     # Gold/Topaz house
        (34, blu[3], gls[6], 29),     # Sapphire house
    ]
    for hx0, gem_mid, gem_hi, level_y in houses:
        # Brass top & bottom endcaps
        c.hline(hx0, hx0 + 5, 13, yel[4])
        c.hline(hx0, hx0 + 5, 35, yel[4])
        # Upper glass bulb (y=14..23 tapering to waist at y=24)
        c.poly([(hx0, 14), (hx0 + 5, 14), (hx0 + 3, 23), (hx0 + 2, 23)], gls[2])
        # Remaining upper gem reserve
        c.rect(hx0 + 1, 19, hx0 + 4, 22, gem_mid)
        c.vline(hx0 + 1, 15, 21, cwh[4])
        # Narrow brass waist collar (y=24)
        c.hline(hx0 + 2, hx0 + 3, 24, yel[4])
        # Lower glass bulb (y=25..34) filled from level_y..34 with house gems!
        c.poly([(hx0 + 2, 25), (hx0 + 3, 25), (hx0 + 5, 34), (hx0, 34)], gls[2])
        for gy in range(level_y, 35):
            span = 1 if gy < 28 else 2
            c.hline(hx0 + 2 - span + 1, hx0 + 3 + span - 1, gy, gem_mid)
        c.vline(hx0 + 1, 28, 33, cwh[4])

    c.shadow_under(3, 44, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline trickling house jewels & dazzling gem highlights
    for hx0, _gem_mid, gem_hi, level_y in houses:
        c.px_if_opaque(hx0 + 2, 26, gem_hi)
        c.px_if_opaque(hx0 + 2, level_y, wht[6])
        c.px_if_opaque(hx0 + 3, level_y + 1, gem_hi)
        c.px_if_opaque(hx0 + 2, 20, gem_hi)
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-com-bnt (2x2 = 32x32, formClass B, hang=true)
# Framed burgundy-felt dormitory noticeboard pinned with curling parchment announcements.
# ---------------------------------------------------------------------------
def make_com_bnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mapl = R["maple"]
    cre = R["cream"]
    wht = R["white"]
    yel = R["yellow"]
    red = R["red"]

    # Carved dark-oak wall noticeboard frame (x=3..28, y=4..27) — hang=true
    c.rect(3, 4, 28, 27, wod[3])
    c.hline(3, 28, 4, ced[5])
    c.vline(3, 4, 27, ced[4])
    c.hline(3, 28, 27, dkw[1])
    c.vline(28, 4, 27, dkw[1])
    # Brass corner studs
    for cx_b, cy_b in ((4, 5), (27, 5), (4, 26), (27, 26)):
        c.px(cx_b, cy_b, yel[4])

    # Deep burgundy felt interior board (x=5..26, y=6..25)
    c.rect(5, 6, 26, 25, mapl[1])

    # Overlapping pinned parchment notices & house announcements
    notices = [
        (7, 8, 13, 14, cre[5], red[4]),
        (16, 7, 23, 13, wht[5], yel[4]),
        (9, 16, 16, 23, cre[4], R["glass"][5]),
        (18, 15, 24, 22, cre[5], red[4]),
    ]
    for x0, y0, x1, y1, p_col, pin_col in notices:
        c.rect(x0, y0, x1, y1, p_col)
        c.px(x1, y1, cre[2])  # Curled bottom-right parchment corner
        for ty in range(y0 + 2, y1, 2):
            c.hline(x0 + 1, x1 - 1, ty, dkw[2])
        c.px((x0 + x1) // 2, y0, pin_col)

    c.outline_silhouette(ink)
    c.px_if_opaque(19, 7, yel[5])
    c.px_if_opaque(12, 16, R["glass"][6])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-com-owl (2x3 = 32x48, formClass B)
# Carved wooden owlery perch stand holding a snowy owl clutching a wax-sealed parchment letter.
# ---------------------------------------------------------------------------
def make_com_owl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    cre = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]

    # 3/4 Round walnut tray base catching a fallen white feather (cx=16, cy=42)
    c.ellipse(16, 42.5, 8.5, 2.8, dkw[2])
    c.ellipse(16, 41.5, 7.5, 2.2, wod[3])
    c.hline(11, 13, 42, wht[5])  # Fallen white owl feather on tray

    # Turned vertical walnut perch pole & T-bar roost + tiny brass water cup (y=19..41)
    c.vline(15, 19, 41, ced[4])
    c.vline(16, 19, 41, wod[2])
    c.rect(7, 18, 24, 20, wod[4])
    c.hline(7, 24, 18, ced[5])
    # Brass seed/water cup mounted on right end of perch bar
    c.rect(22, 16, 24, 18, yel[4])
    c.px(23, 16, R["glass"][5])

    # Perched Snowy Messenger Owl (x=11..20, y=5..22)
    # Tail feathers hanging slightly below T-bar
    c.rect(14, 20, 17, 23, cwh[3])
    # Plump snowy-white feathered chest & folded speckled wings (y=10..18)
    c.ellipse(15.5, 14.5, 4.5, 4.8, cwh[4])
    c.ellipse(15.0, 14.0, 3.6, 4.0, wht[5])
    # Subtle dark-stone wing barring speckles
    for sx, sy in ((12, 13), (18, 13), (13, 15), (18, 15), (17, 17)):
        c.px(sx, sy, stn[2])
    # Round snowy owl head, dark beak, and golden eyes (y=5..10)
    c.ellipse(15.5, 8.0, 3.5, 3.0, wht[5])
    c.px(14, 8, ora[4])
    c.px(17, 8, ora[4])
    c.px(15, 9, dkw[1])  # Tiny curved beak
    # Talons gripping perch
    c.px(14, 18, ora[3])
    c.px(17, 18, ora[3])

    # Wax-Sealed Parchment Letter held below talons / beak on front-left (x=9..15, y=17..22)
    c.poly([(9, 18), (14, 17), (15, 21), (10, 22)], cre[5])
    c.px(12, 19, red[3])  # Crimson hogwarts-style wax seal!

    c.shadow_ellipse(16, 44.5, 9.0, 1.8, stn[1])
    c.outline_silhouette(ink)

    # Post-outline bright amber owl eyes & snowy plumage highlight
    c.px_if_opaque(14, 8, yel[5])
    c.px_if_opaque(17, 8, yel[5])
    c.px_if_opaque(14, 6, wht[6])
    c.px_if_opaque(12, 19, red[4])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-com-rug (4x3 = 64x48, formClass C, decal=true)
# Flat woven deep-crimson and gold-bordered wizard common-room floor carpet.
# ---------------------------------------------------------------------------
def make_com_rug() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cre = R["cream"]

    cx, cy = 31.5, 23.5
    # Outer woven gold fringe tassels radiating flat around oval carpet perimeter
    for i in range(72):
        ang = 2.0 * math.pi * i / 72.0
        fx = int(round(cx + 29.0 * math.cos(ang)))
        fy = int(round(cy + 19.8 * math.sin(ang)))
        c.px(fx, fy, yel[3] if i % 2 == 0 else strw[3])

    # Flat 3/4 Elliptical Woven Deep-Crimson & Gold-Bordered Common-Room Carpet
    c.ellipse(cx, cy, 27.8, 18.8, mapl[0])
    c.ellipse(cx, cy, 26.8, 18.0, mapl[2])
    c.ellipse(cx, cy, 24.5, 16.4, ora[3])
    c.ellipse(cx, cy, 23.2, 15.4, yel[4])
    c.ellipse(cx, cy, 21.5, 14.2, mapl[1])
    c.ellipse(cx, cy, 20.2, 13.2, red[2])

    # Subtle woven wool pile dither across inner crimson field
    for y in range(10, 38):
        for x in range(11, 53):
            dx = (x - cx) / 19.5
            dy = (y - cy) / 12.6
            if dx * dx + dy * dy <= 1.0:
                if (x + y) % 4 == 0:
                    c.px(x, y, mapl[2])
                elif (x * 3 + y) % 7 == 0:
                    c.px(x, y, aka[3])

    # Eight golden stars woven around the inner crimson ring
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        sx = int(round(cx + 15.5 * math.cos(ang)))
        sy = int(round(cy + 10.0 * math.sin(ang)))
        c.px(sx, sy, yel[4])
        c.px(sx - 1, sy, ora[3])
        c.px(sx + 1, sy, ora[3])

    # Central Woven Heraldic Lion/Star Shield Medallion (cx=31.5, cy=23.5)
    c.ellipse(cx, cy, 9.2, 6.2, yel[3])
    c.ellipse(cx, cy, 7.8, 5.2, mapl[1])
    # Stylized rampant golden lion silhouette & house star in center
    c.poly([(28, 26), (29, 21), (32, 20), (35, 22), (34, 26)], yel[4])
    c.px(32, 20, yel[5])
    c.px(33, 21, cre[5])
    c.px(27, 22, ora[3])  # Curved lion tail

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-com-fpl", 4, 3, "formClass C", make_com_fpl),
    ("wz-w04-com-sof", 3, 2, "formClass B", make_com_sof),
    ("wz-w04-com-chs", 2, 2, "formClass B", make_com_chs),
    ("wz-w04-com-chr", 2, 2, "formClass B", make_com_chr),
    ("wz-w04-com-tbl", 3, 2, "formClass B", make_com_tbl),
    ("wz-w04-com-prt", 2, 3, "formClass B (hang)", make_com_prt),
    ("wz-w04-com-trp", 3, 3, "formClass B", make_com_trp),
    ("wz-w04-com-bnt", 2, 2, "formClass B (hang)", make_com_bnt),
    ("wz-w04-com-owl", 2, 3, "formClass B", make_com_owl),
    ("wz-w04-com-rug", 4, 3, "formClass C (decal)", make_com_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Arcane Observatory, Duel & Vault - Batch w04_b04 Dormitory Common Room (4x QA | fable-city.json)",
        fill=(242, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(31, 28, 46, 255),
            outline=(70, 69, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 42, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 52, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 76, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 76, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 38, 64, 255), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 234, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(173, 179, 186, 255))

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
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("w04_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
