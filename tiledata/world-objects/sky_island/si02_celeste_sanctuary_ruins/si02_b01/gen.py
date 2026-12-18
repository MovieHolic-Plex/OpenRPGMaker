#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b01.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b01
Title: 백대리석 신전 기둥·아치·조각 난간·신전 계단 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

INK_DARK = R["ink"][0]
INK_MID = R["ink"][1]
INK_SOFT = R["ink"][2]
SHADOW_COL = R["stone"][1]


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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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

    def sparkle(self, cx: int, cy: int, core: RGBA, ray: RGBA) -> None:
        """Draw crisp 4-point celestial sparkle AFTER outlining."""
        self.px(cx, cy, core)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.px(cx + dx, cy + dy, ray)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Architectural Material Helpers (White Marble, Gilded Trim, Fluted Shafts)
# ---------------------------------------------------------------------------

def draw_marble_block_34(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    gold_trim: bool = False,
    chamfer: int = 0,
) -> None:
    """Draw a 3/4 white-marble architectural block with top horizontal plane + front elevation."""
    W = R["white"]
    CW = R["coolwhite"]
    G = R["orange"]
    Y = R["yellow"]
    y_split = min(y1 - 1, y0 + top_h)

    # Top plane (sunlit from top-left)
    if chamfer > 0:
        c.chamfer_rect(x0, y0, x1, y_split, chamfer, W[5])
        if x1 - x0 >= 4 and y_split - y0 >= 2:
            c.chamfer_rect(x0 + 1, y0 + 1, x1 - 1, y_split - 1, max(0, chamfer - 1), W[6])
    else:
        c.rect(x0, y0, x1, y_split, W[5])
        c.hline(x0, x1 - 1, y0, W[6])
        if y_split > y0 + 1:
            c.rect(x0 + 1, y0 + 1, x1 - 2, y_split - 1, W[6])
        c.hline(x0, x1, y_split, W[4])

    # Front elevation (left-to-right cylindrical/planar falloff)
    width = max(1, x1 - x0)
    for y in range(y_split + 1, y1 + 1):
        for x in range(x0 + (1 if chamfer > 0 and y == y1 else 0), x1 + 1 - (1 if chamfer > 0 and y == y1 else 0)):
            t = (x - x0) / width
            if t < 0.22:
                col = W[5]
            elif t < 0.62:
                col = W[4]
            elif t < 0.84:
                col = CW[3]
            else:
                col = CW[2]
            c.px(x, y, col)
    # Crisp edge bevel between top plane and front face
    c.hline(x0 + (1 if chamfer else 0), x1 - (1 if chamfer else 0), y_split, W[6])
    c.hline(x0 + (1 if chamfer else 0), x1 - (1 if chamfer else 0), y1, CW[1])

    if gold_trim and y1 - y_split >= 2:
        c.hline(x0 + 1, x1 - 1, y_split + 1, G[4])
        c.px(x0 + 1, y_split + 1, Y[5])
        c.px(x1 - 1, y_split + 1, G[2])


def draw_fluted_shaft(c: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    """Draw a cylindrical fluted white-marble column shaft lit from top-left."""
    W = R["white"]
    CW = R["coolwhite"]
    width = x1 - x0 + 1
    for y in range(y0, y1 + 1):
        for i in range(width):
            x = x0 + i
            t = i / max(1, width - 1)
            # Cylindrical base shade
            if i == 0:
                col = W[3]
            elif i == 1:
                col = W[6]
            elif i == width - 1:
                col = CW[0]
            elif i == width - 2:
                col = CW[1]
            else:
                # Vertical fluting every 3px
                flute = (i - 2) % 3 == 1
                if flute and y0 + 2 <= y <= y1 - 2:
                    col = CW[3] if t < 0.55 else CW[1]
                else:
                    if t < 0.35:
                        col = W[6]
                    elif t < 0.68:
                        col = W[5]
                    else:
                        col = W[3]
            c.px(x, y, col)
    # Flute rounded caps top and bottom
    c.hline(x0 + 1, x1 - 1, y0, CW[2])
    c.hline(x0 + 1, x1 - 1, y1, CW[2])


# ---------------------------------------------------------------------------
# 10 Sanctuary Pieces for Batch si02_b01
# ---------------------------------------------------------------------------

def make_tmp_col() -> Canvas:
    """si-w02-tmp-col (2x5 = 32x80): Tall fluted white-marble Corinthian temple pillar with gilded wing motifs."""
    c = Canvas(2, 5)
    W, CW, G, Y, B = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"]

    # Stepped Attic marble base (3/4 top ledges + risers)
    draw_marble_block_34(c, 4, 68, 27, 76, top_h=3, gold_trim=True, chamfer=1)
    draw_marble_block_34(c, 6, 63, 25, 69, top_h=2, gold_trim=False, chamfer=1)
    # Torus golden molding at shaft foot
    c.hline(7, 24, 62, G[3])
    c.hline(8, 23, 61, Y[4])
    c.px(9, 61, Y[5])

    # Tall fluted marble shaft
    draw_fluted_shaft(c, 8, 23, 21, 60)

    # Mid-shaft gilded wing collar inlay (y=38..45)
    c.rect(7, 39, 24, 44, G[3])
    c.hline(7, 24, 39, Y[4])
    c.hline(7, 24, 44, G[1])
    # Swept gilded wing feathers left & right from central azure star gem
    for dy, span in ((-2, 6), (-1, 8), (0, 9), (1, 7)):
        c.hline(15 - span, 14, 41 + dy, Y[5] if dy <= 0 else G[4])
        c.hline(17, 16 + span, 41 + dy, G[4] if dy <= 0 else G[2])
    c.rect(15, 40, 16, 43, B[4])
    c.px(15, 40, R["glass"][6])

    # Corinthian capital with gilded acanthus leaves & winged volutes (y=10..20)
    c.rect(7, 13, 24, 20, W[4])
    c.rect(5, 11, 26, 15, G[3])
    # Corner gilded volute scrolls
    for vx, col_hi, col_lo in ((5, Y[5], G[4]), (25, G[4], G[2])):
        c.rect(vx - 1, 11, vx + 1, 14, col_hi)
        c.px(vx, 12, G[1])
        c.px(vx, 15, col_lo)
    # Acanthus leaf crown & golden wing motif across capital bell
    for lx in (9, 13, 18, 22):
        c.vline(lx, 15, 19, G[4] if lx < 16 else G[3])
        c.px(lx, 14, Y[5])
    c.rect(14, 13, 17, 17, Y[4])
    c.rect(15, 14, 16, 16, B[4])
    c.px(15, 14, R["glass"][6])

    # Top abacus slab (clear 3/4 horizontal top face y=3..10)
    draw_marble_block_34(c, 4, 3, 27, 10, top_h=4, gold_trim=True, chamfer=1)
    # Recessed sun-tile inlay on top plane
    c.rect(8, 4, 23, 6, W[4])
    c.hline(10, 21, 5, Y[4])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 78)
    c.shadow_ellipse(15.5, 77.5, 12.5, 2.0, SHADOW_COL)
    c.sparkle(6, 12, W[6], Y[5])
    c.sparkle(15, 41, R["glass"][6], R["teal"][5])
    return c


def make_tmp_arc() -> Canvas:
    """si-w02-tmp-arc (4x4 = 64x64): Monumental white-marble temple portal archway with golden sunburst keystone."""
    c = Canvas(4, 4)
    W, CW, G, Y, B = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"]

    # Twin pier stepped bases (left x=4..20, right x=43..59)
    draw_marble_block_34(c, 4, 53, 20, 60, top_h=3, gold_trim=True, chamfer=1)
    draw_marble_block_34(c, 43, 53, 59, 60, top_h=3, gold_trim=True, chamfer=1)

    # Solid upper arch wall & piers (y=12..53)
    c.rect(6, 17, 57, 52, W[4])
    # Fluted outer pilasters on left and right piers
    draw_fluted_shaft(c, 7, 16, 19, 52)
    draw_fluted_shaft(c, 47, 56, 19, 52)

    # Carve open semicircular portal walkthrough (cx=31.5, arch spring y=35, floor y=63)
    cx, cy_arch = 31.5, 35.0
    rx_open, ry_open = 11.5, 13.5
    # First draw outer gilded & molded archivolt ring around the opening
    c.ellipse(cx, cy_arch, rx_open + 4.0, ry_open + 4.0, G[3])
    c.ellipse(cx, cy_arch, rx_open + 3.0, ry_open + 3.0, Y[4])
    c.ellipse(cx, cy_arch, rx_open + 2.0, ry_open + 2.0, W[5])
    c.rect(18, 35, 45, 53, W[5])
    c.vline(18, 35, 52, G[4])
    c.vline(45, 35, 52, G[2])

    # Clear portal opening to transparent!
    for y in range(21, 64):
        for x in range(19, 45):
            if y >= 35:
                if 20 <= x <= 43:
                    c.px(x, y, None)
            else:
                dx = (x - cx) / rx_open
                dy = (y - cy_arch) / ry_open
                if dx * dx + dy * dy <= 1.0:
                    c.px(x, y, None)

    # Add 3/4 inner depth jamb along left side of portal opening (x=20..22)
    for y in range(24, 53):
        for x in range(20, 24):
            if c.get_alpha(x, y) == 0 and c.get_alpha(x - 1, y) == 255:
                c.px(x, y, CW[2])
                if x + 1 <= 24 and c.get_alpha(x + 1, y) == 0:
                    c.px(x + 1, y, CW[1])
                break

    # Spandrel carved feather reliefs (left & right upper corners of arch)
    for sx, d in ((19, 1), (44, -1)):
        c.line(sx, 21, sx + d * 4, 21, Y[4])
        c.line(sx, 23, sx + d * 3, 23, G[4])

    # Grand entablature cornice & sunlit top slab (y=3..17)
    draw_marble_block_34(c, 3, 3, 60, 17, top_h=5, gold_trim=True, chamfer=1)
    # Azure & gold inlaid frieze band on top slab & entablature
    c.hline(7, 56, 5, B[4])
    c.hline(7, 56, 6, R["glass"][5])
    for tx in range(8, 56, 6):
        c.rect(tx, 11, tx + 2, 15, CW[3])
        c.vline(tx + 1, 11, 15, G[4])

    # Radiant golden sunburst keystone crowning the arch (cx=31.5, cy=18)
    ks_pts = [(28, 12), (35, 12), (34, 22), (29, 22)]
    c.poly(ks_pts, G[3])
    c.poly([(29, 13), (34, 13), (33, 21), (30, 21)], Y[4])
    # Sunburst rays
    for rx_off, ry_off in ((-5, -1), (5, -1), (-4, -4), (4, -4), (0, -6), (-4, 2), (4, 2)):
        c.line(31, 16, 31 + rx_off, 16 + ry_off, Y[5])
    c.ellipse(31.5, 16.5, 2.6, 2.6, G[5])
    c.rect(31, 16, 32, 17, R["glass"][6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 62)
    c.shadow_ellipse(12.0, 61.5, 9.0, 1.8, SHADOW_COL)
    c.shadow_ellipse(51.0, 61.5, 9.0, 1.8, SHADOW_COL)
    c.sparkle(31, 10, W[6], Y[5])
    c.sparkle(25, 16, Y[5], G[4])
    c.sparkle(38, 16, Y[5], G[4])
    return c


def make_tmp_str() -> Canvas:
    """si-w02-tmp-str (4x2 = 64x32, decal=true): Broad white-marble sanctuary steps accented with gold inlay strips."""
    c = Canvas(4, 2)
    W, CW, G, Y, B, ST = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["stone"]

    # Ground-flush 4-step broad temple staircase ascending bottom-to-top (y=30 -> y=2)
    # 4 treads between side cheek-blocks (x=9..54)
    steps = [
        (2, 7, 9),    # Top landing step: tread y=2..6, riser y=7..8
        (9, 14, 16),  # Step 3: tread y=9..13, riser y=14..15
        (16, 21, 23), # Step 2: tread y=16..20, riser y=21..22
        (23, 28, 30), # Bottom step: tread y=23..27, riser y=28..29
    ]
    for idx, (yt0, yr0, yr1) in enumerate(steps):
        # Sunlit horizontal marble tread
        c.rect(9, yt0, 54, yr0 - 1, W[6] if idx < 2 else W[5])
        c.hline(9, 54, yt0, W[6])
        # Subtle diagonal marble veining kept strictly inside tread (x=11..52)
        vx = 14 + idx * 6
        c.line(vx, yt0 + 1, vx + 3, yr0 - 2, CW[4])
        c.line(vx + 14, yt0 + 1, vx + 17, yr0 - 2, CW[4])
        # Gleaming gold inlay strip just behind step nosing
        c.hline(10, 53, yr0 - 2, G[4])
        c.hline(12, 38, yr0 - 2, Y[5])
        c.px(11, yr0 - 2, W[6])
        # Nosing highlight
        c.hline(9, 54, yr0 - 1, W[6])
        # Vertical riser shaded
        c.rect(9, yr0, 54, yr1 - 1, CW[2])
        c.hline(9, 54, yr1 - 1, ST[2])

    # Flanking stepped low marble cheek-walls / stringers (left x=2..8, right x=55..61)
    for sx0, sx1, is_left in ((2, 8, True), (55, 61, False)):
        # Top plane sloping/stepping down in 2 tiers
        draw_marble_block_34(c, sx0, 1, sx1, 16, top_h=10, gold_trim=True)
        draw_marble_block_34(c, sx0, 15, sx1, 30, top_h=10, gold_trim=True)
        # Gilded wing-scroll & azure gem finial on bottom newel block
        cx_s = (sx0 + sx1) // 2
        c.rect(sx0 + 1, 17, sx1 - 1, 22, G[4] if is_left else G[3])
        c.rect(cx_s - 1, 18, cx_s + 1, 20, B[4])
        c.px(cx_s - 1, 18, R["glass"][6])
        c.rect(sx0 + 1, 3, sx1 - 1, 7, Y[4] if is_left else G[4])

    # Clean decal outline (no floating drop shadow for decal=true!)
    c.outline_silhouette(INK_MID, 0, 0, 63, 31)
    return c


def make_tmp_rln() -> Canvas:
    """si-w02-tmp-rln (4x2 = 64x32): Ornate white-marble parapet carved with relief feathers & azure crystal finials."""
    c = Canvas(4, 2)
    W, CW, G, Y, B, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["glass"]

    # Continuous bottom plinth rail (y=24..29) with visible 3/4 top ledge
    draw_marble_block_34(c, 3, 24, 60, 29, top_h=2, gold_trim=False, chamfer=1)

    # Carved relief feather parapet panels between posts (left bay x=11..27, right bay x=36..52)
    for bx0, bx1 in ((11, 27), (36, 52)):
        # Recessed relief background
        c.rect(bx0, 14, bx1, 24, CW[2])
        c.hline(bx0, bx1, 14, CW[1])
        # Overlapping sculpted white-and-gold relief wings/feathers fanning outward from center
        mid = (bx0 + bx1) // 2
        for off in (-6, -3, 0, 3, 6):
            fx = mid + off
            c.vline(fx, 16, 22, W[5] if off <= 0 else W[4])
            c.px(fx, 15, Y[4] if abs(off) <= 3 else W[6])
            c.px(fx + (1 if off >= 0 else -1), 22, CW[3])
        c.rect(mid - 1, 17, mid + 1, 20, G[4])
        c.px(mid, 18, Y[5])

    # Top handrail slab spanning bays (y=10..14) with 3/4 sunlit top face
    draw_marble_block_34(c, 10, 10, 28, 14, top_h=2, gold_trim=True)
    draw_marble_block_34(c, 35, 10, 53, 14, top_h=2, gold_trim=True)

    # Three square marble newel posts (left x=3..10, center x=28..35, right x=53..60)
    for px0, px1 in ((3, 10), (28, 35), (53, 60)):
        draw_marble_block_34(c, px0, 9, px1, 29, top_h=3, gold_trim=True)
        # Carved vertical golden panel on post front
        c.rect(px0 + 2, 15, px1 - 2, 25, CW[3])
        c.vline(px0 + 3, 16, 24, Y[4])
        c.vline(px1 - 3, 16, 24, G[3])

        # Gilded chalice cup + faceted azure crystal finial (y=2..9)
        mcx = (px0 + px1) // 2
        c.hline(mcx - 2, mcx + 3, 9, G[3])
        c.hline(mcx - 1, mcx + 2, 8, Y[4])
        # Diamond azure crystal
        pts = [(mcx + 0.5, 2.0), (mcx + 3.2, 5.5), (mcx + 0.5, 8.2), (mcx - 2.2, 5.5)]
        c.poly(pts, B[4])
        c.vline(mcx, 3, 7, GL[5])
        c.px(mcx, 3, W[6])
        c.px(mcx + 2, 6, B[2])

    c.outline_silhouette(INK_DARK, 1, 0, 62, 31)
    c.shadow_ellipse(31.5, 30.2, 28.0, 1.2, SHADOW_COL)
    for mcx in (6, 31, 56):
        c.px(mcx, 3, W[6])
    return c


def make_tmp_dor() -> Canvas:
    """si-w02-tmp-dor (4x4 = 64x64): Towering cream-marble & gold-inlaid temple double doors glowing along the seam."""
    c = Canvas(4, 4)
    W, CR, KN, G, Y, B, TL, GL = (
        R["white"], R["cream"], R["kinari"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]
    )

    # Stepped marble threshold base (y=55..61) with 3/4 top landing
    draw_marble_block_34(c, 4, 55, 59, 61, top_h=3, gold_trim=False, chamfer=1)

    # Massive white-marble outer portal frame & jamb columns (x=6..57, y=10..55)
    c.rect(6, 11, 57, 55, W[4])
    draw_fluted_shaft(c, 7, 14, 15, 54)
    draw_fluted_shaft(c, 49, 56, 15, 54)
    # Inner gilded door casing
    c.rect(15, 13, 48, 55, G[3])
    c.frame(15, 13, 48, 55, Y[4])

    # Twin cream-marble door leaves (left x=17..30, right x=33..46, y=15..54)
    for lx0, lx1, is_left in ((17, 30, True), (33, 46, False)):
        c.rect(lx0, 15, lx1, 54, CR[5] if is_left else CR[4])
        c.vline(lx0, 15, 54, CR[6] if is_left else CR[5])
        c.vline(lx1, 15, 54, KN[2])
        # Upper & lower inlaid golden coffer panels
        for py0, py1 in ((18, 32), (37, 51)):
            c.frame(lx0 + 2, py0, lx1 - 2, py1, G[4])
            c.rect(lx0 + 3, py0 + 1, lx1 - 3, py1 - 1, CR[4] if is_left else KN[3])
            c.hline(lx0 + 2, lx1 - 2, py0, Y[5])
        # Upper panel azure & gold celestial medallion
        mcx = (lx0 + lx1) // 2
        c.ellipse(mcx + 0.5, 25.0, 3.6, 3.6, G[4])
        c.ellipse(mcx + 0.5, 25.0, 2.2, 2.2, B[3])
        c.px(mcx, 24, GL[6])
        # Lower panel vertical gold sunburst bar
        c.vline(mcx, 39, 49, Y[4])
        c.hline(mcx - 2, mcx + 2, 44, G[4])
        # Ornate golden ring pull near center seam
        hx = lx1 - 3 if is_left else lx0 + 3
        c.rect(hx - 1, 33, hx + 1, 35, Y[5])
        c.px(hx, 34, G[2])

    # Upper cornice lintel slab (3/4 top plane y=3..12)
    draw_marble_block_34(c, 4, 3, 59, 12, top_h=4, gold_trim=True, chamfer=1)
    # Winged golden crest over lintel center
    for span, yy, col in ((11, 10, Y[4]), (8, 11, Y[5]), (5, 12, G[4])):
        c.hline(31 - span, 32 + span, yy, col)
    c.ellipse(31.5, 10.5, 3.0, 2.5, G[5])
    c.rect(31, 10, 32, 11, GL[6])

    # Radiant cyan-white aether light glowing softly along the central door seam (x=31..32)
    for y in range(15, 56):
        c.px(30, y, TL[4] if y % 3 != 0 else GL[5])
        c.px(31, y, GL[6])
        c.px(32, y, W[6])
        c.px(33, y, TL[4] if y % 3 != 1 else GL[5])
    # Soft light spill onto marble threshold top plane (y=55..57)
    c.hline(28, 35, 55, GL[5])
    c.hline(30, 33, 56, GL[6])
    c.hline(31, 32, 57, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 62, 62)
    c.shadow_ellipse(31.5, 62.0, 27.0, 1.5, SHADOW_COL)
    c.sparkle(31, 28, W[6], TL[5])
    c.sparkle(32, 46, W[6], GL[6])
    return c


def make_tmp_brz() -> Canvas:
    """si-w02-tmp-brz (2x3 = 32x48): Tripod gilded-brass sanctuary brazier atop marble pedestal burning golden-white flame."""
    c = Canvas(2, 3)
    W, CW, G, Y, CH = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["cha"]

    # Stepped white-marble pedestal (y=30..45) with visible 3/4 top shelf
    draw_marble_block_34(c, 5, 40, 26, 45, top_h=2, gold_trim=False, chamfer=1)
    draw_marble_block_34(c, 7, 30, 24, 40, top_h=3, gold_trim=True, chamfer=1)
    draw_fluted_shaft(c, 9, 22, 34, 39)

    # Three curved gilded-brass tripod legs gripping the marble pedestal top (y=24..32)
    # Left leg, center-front claw leg, right leg
    c.line(8, 23, 7, 31, G[4])
    c.line(9, 23, 8, 31, Y[5])
    c.px(7, 31, Y[4])

    c.line(23, 23, 24, 31, G[2])
    c.line(22, 23, 23, 31, G[3])
    c.px(24, 31, G[3])

    c.rect(15, 25, 16, 32, G[4])
    c.vline(15, 25, 32, Y[5])

    # Gilded-brass brazier bowl (y=17..26) with 3/4 elliptical open rim
    c.ellipse(15.5, 21.5, 9.5, 4.8, G[3])
    c.ellipse(15.5, 21.0, 8.5, 4.0, G[4])
    # Winged bronze relief handles on left & right of bowl
    c.poly([(4, 18), (8, 19), (7, 23), (5, 21)], Y[5])
    c.poly([(27, 18), (23, 19), (24, 23), (26, 21)], G[3])
    # Elliptical bowl rim top plane (y=16..21)
    c.ellipse(15.5, 18.5, 9.5, 3.0, Y[4])
    c.ellipse(15.5, 18.5, 7.8, 2.0, CH[2])
    # Glowing golden coal bed inside bowl
    c.ellipse(15.5, 18.8, 6.5, 1.6, G[4])
    c.hline(11, 20, 19, G[5])

    # Pure golden-white sacred flame billowing upward (y=3..18)
    # Outer warm golden tongue
    flame_outer = [(15.5, 3.0), (21.5, 11.0), (21.0, 17.5), (10.0, 17.5), (9.5, 11.0)]
    c.poly(flame_outer, G[4])
    c.poly([(11.5, 7.0), (14.0, 13.0), (9.0, 16.0), (8.5, 11.5)], G[5])
    c.poly([(19.5, 8.0), (22.5, 13.0), (21.5, 16.5), (17.5, 14.0)], G[4])
    # Mid champagne-gold flame
    c.poly([(15.5, 5.0), (19.5, 12.0), (19.0, 18.0), (12.0, 18.0), (11.5, 12.0)], Y[5])
    # Pure luminous white sacred core
    c.poly([(15.5, 8.0), (17.8, 13.5), (17.2, 18.0), (13.8, 18.0), (13.2, 13.5)], W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.2, 11.5, 1.4, SHADOW_COL)
    # Floating sacred embers & sparkles drawn AFTER outline
    c.sparkle(11, 5, W[6], Y[5])
    c.px(20, 5, Y[5])
    c.px(15, 2, W[6])
    return c


def make_tmp_pil() -> Canvas:
    """si-w02-tmp-pil (2x3 = 32x48): Medium fluted white-marble plinth column encircled by glowing cyan aether band."""
    c = Canvas(2, 3)
    W, CW, G, Y, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["teal"], R["glass"]

    # Stepped marble base (y=36..44) with 3/4 top shelf
    draw_marble_block_34(c, 5, 39, 26, 44, top_h=2, gold_trim=False, chamfer=1)
    draw_marble_block_34(c, 7, 36, 24, 40, top_h=2, gold_trim=True, chamfer=1)

    # Fluted marble shaft (y=13..35)
    draw_fluted_shaft(c, 8, 23, 13, 35)

    # Encircled glowing cyan aether band with golden bezels (y=21..27)
    c.hline(7, 24, 21, G[4])
    c.px(8, 21, Y[5])
    c.hline(7, 24, 27, G[2])
    c.rect(7, 22, 24, 26, TL[3])
    c.rect(8, 23, 23, 25, TL[4])
    c.hline(9, 21, 24, GL[6])
    # Celestial rune notches glowing pure white along band
    for rx in (10, 14, 18, 21):
        c.vline(rx, 23, 25, W[6] if rx <= 18 else TL[5])

    # Molded capital & generous 3/4 top plinth plane (y=4..13)
    c.rect(7, 11, 24, 12, CW[3])
    draw_marble_block_34(c, 5, 4, 26, 11, top_h=4, gold_trim=True, chamfer=1)
    # Subtle inlaid cyan-and-gold crest on the flat top plane
    c.rect(10, 5, 21, 7, W[4])
    c.hline(12, 19, 6, TL[4])
    c.px(15, 6, GL[6])
    c.px(16, 6, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 45.5, 11.5, 1.5, SHADOW_COL)
    c.sparkle(6, 24, W[6], TL[5])
    c.sparkle(25, 23, GL[6], TL[4])
    return c


def make_tmp_wll() -> Canvas:
    """si-w02-tmp-wll (3x3 = 48x48, hang=true): Carved white-marble wall bas-relief of twin winged sun & crescent moon."""
    c = Canvas(3, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # 3/4 wall-mounted marble plaque: narrow sunlit upper thickness ledge (y=4..7) + front relief slab (y=8..43)
    draw_marble_block_34(c, 4, 4, 43, 43, top_h=3, gold_trim=True, chamfer=1)

    # Ornate outer molded marble & gold frame (x=6..41, y=9..41)
    c.frame(6, 9, 41, 41, G[4])
    c.hline(6, 41, 9, Y[5])
    c.frame(7, 10, 40, 40, W[5])
    # Corner gilded star rosettes
    for cx_r, cy_r in ((8, 11), (39, 11), (8, 39), (39, 39)):
        c.rect(cx_r - 1, cy_r - 1, cx_r + 1, cy_r + 1, G[4])
        c.px(cx_r, cy_r, Y[5])

    # Deep carved lapis-slate bas-relief recess (x=9..38, y=12..38)
    c.rect(9, 12, 38, 38, R["tile"][2])
    # Inner bevel shadow along top and left of recessed panel
    c.hline(9, 38, 12, R["tile"][1])
    c.vline(9, 12, 38, R["tile"][1])
    c.hline(9, 38, 38, W[5])
    c.vline(38, 12, 38, W[4])

    # Diagonal golden celestial meridian dividing day & night halves
    c.line(13, 35, 34, 15, G[3])
    c.px(24, 25, Y[5])

    # Upper-left relief: Radiant Winged Sun (cx=18, cy=21)
    # Sweeping carved white-marble wings flanking solar disc
    for dy, span in ((-2, 7), (-1, 6), (0, 5), (1, 3)):
        c.hline(18 - span, 14, 21 + dy, W[6] if dy <= -1 else W[4])
        c.hline(22, 18 + span, 21 + dy, W[5] if dy <= -1 else CW[3])
    # Sun rays & golden solar disc
    for dx, dy in ((0, -5), (-4, -4), (4, -4), (0, 5), (-3, 4)):
        c.line(18, 21, 18 + dx, 21 + dy, Y[4])
    c.ellipse(18.0, 21.0, 3.3, 3.3, G[4])
    c.ellipse(18.0, 21.0, 2.2, 2.2, Y[5])
    c.px(17, 20, W[6])

    # Lower-right relief: Winged Crescent Moon (cx=30, cy=29)
    # Delicate silver-marble feather wing extending right & down
    for dy, span in ((-1, 6), (0, 5), (1, 4), (2, 2)):
        c.hline(32, 31 + span, 29 + dy, W[5] if dy <= 0 else CW[3])
        c.hline(29 - span + 2, 27, 29 + dy, CW[4] if dy <= 0 else CW[2])
    # Crescent moon carved in luminous cyan-tinted white marble
    c.ellipse(30.0, 29.0, 4.2, 4.2, GL[6])
    c.ellipse(30.0, 29.0, 3.2, 3.2, W[6])
    # Cut inner crescent bite back to recessed relief field
    c.ellipse(28.2, 28.2, 3.0, 3.0, R["tile"][2])
    # Tiny inlaid stars in recessed sky field
    for sx, sy, col in ((28, 16, Y[5]), (14, 30, GL[6]), (23, 16, W[6]), (22, 34, TL[5])):
        c.px(sx, sy, col)

    # Clean wall-hanging outline (NO ground shadow because hang=true!)
    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    return c


def make_tmp_ped() -> Canvas:
    """si-w02-tmp-ped (2x2 = 32x32): Octagonal white-marble sanctuary display pedestal cushioned with azure velvet."""
    c = Canvas(2, 2)
    W, CW, G, Y, B, NV = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["navy"]

    # Stepped octagonal base (y=24..28)
    c.chamfer_rect(5, 24, 26, 28, 3, CW[2])
    c.chamfer_rect(5, 24, 26, 26, 3, W[5])
    c.hline(8, 23, 24, G[4])

    # Faceted octagonal pedestal body (y=13..24): 3 visible front facets
    # Left angled facet (x=7..10): bright sunlit
    c.rect(7, 13, 10, 24, W[5])
    c.vline(7, 14, 23, W[6])
    # Center front facet (x=11..20): mid marble with carved golden star relief
    c.rect(11, 13, 20, 24, W[4])
    c.frame(12, 15, 19, 22, CW[3])
    c.hline(14, 17, 18, G[4])
    c.vline(15, 16, 20, Y[5])
    c.vline(16, 17, 20, G[4])
    # Right angled facet (x=21..24): cool shadow
    c.rect(21, 13, 24, 24, CW[2])
    c.vline(24, 14, 23, CW[1])

    # Broad octagonal 3/4 top table slab (y=7..14) with golden rim
    c.chamfer_rect(5, 7, 26, 14, 3, G[3])
    c.chamfer_rect(6, 7, 25, 12, 3, W[6])
    c.hline(8, 23, 13, Y[4])

    # Plump tufted azure velvet cushion resting on top plane (x=8..23, y=4..11)
    c.chamfer_rect(8, 4, 23, 11, 2, B[3])
    c.chamfer_rect(9, 4, 21, 9, 2, B[4])
    c.chamfer_rect(10, 5, 18, 8, 1, B[5])
    # Cushion center button tuft & subtle velvet creases
    c.px(15, 7, NV[2])
    c.px(16, 7, Y[5])
    c.line(10, 5, 14, 7, B[2])
    c.line(21, 5, 17, 7, B[2])
    # Golden braided piping & four corner tassels
    c.hline(10, 21, 11, G[4])
    for tx, ty in ((7, 9), (24, 9), (9, 12), (22, 12)):
        c.px(tx, ty, Y[5])
        c.px(tx, ty + 1, G[4])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.5, 11.5, 1.3, SHADOW_COL)
    return c


def make_tmp_can() -> Canvas:
    """si-w02-tmp-can (4x4 = 64x64): Open four-column white-marble temple pavilion topped with azure-and-gold domed roof."""
    c = Canvas(4, 4)
    W, CW, G, Y, B, GL, TL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["glass"], R["teal"]

    # 1. Raised octagonal white-marble pavilion floor platform (y=43..60) with full 3/4 top mosaic floor!
    c.chamfer_rect(5, 43, 58, 60, 5, CW[2])      # Front riser & angled lower skirt
    c.chamfer_rect(5, 43, 58, 55, 5, W[5])       # Sunlit horizontal marble floor plane
    c.chamfer_rect(7, 44, 56, 54, 4, W[6])
    # Front central mini-step protruding at y=55..61 (x=23..40)
    draw_marble_block_34(c, 23, 54, 40, 61, top_h=3, gold_trim=True)
    # Golden & cyan compass-star mosaic inlaid on the open pavilion floor (cx=31.5, cy=49.5)
    c.ellipse(31.5, 49.5, 10.0, 3.5, G[4])
    c.ellipse(31.5, 49.5, 8.2, 2.6, W[5])
    c.hline(24, 39, 49, Y[4])
    c.vline(31, 47, 52, Y[4])
    c.vline(32, 47, 52, G[4])
    c.rect(30, 48, 33, 50, TL[4])
    c.rect(31, 49, 32, 49, GL[6])

    # 2. Rear pair of marble columns (slightly recessed & cooler for clear 3D depth: x=15..19, x=44..48, y=25..47)
    for rx0, rx1 in ((15, 19), (44, 48)):
        c.rect(rx0 - 1, 45, rx1 + 1, 47, CW[3])
        for y in range(26, 45):
            c.px(rx0, y, W[4])
            c.px(rx0 + 1, y, CW[3])
            c.px(rx0 + 2, y, CW[2])
            c.px(rx0 + 3, y, CW[3])
            c.px(rx1, y, CW[1])
        c.hline(rx0 - 1, rx1 + 1, 26, G[3])

    # 3. Foreground pair of fluted white-marble & gold columns (x=8..14, x=49..55, y=26..56)
    for fx0, fx1 in ((8, 14), (49, 55)):
        draw_marble_block_34(c, fx0 - 1, 52, fx1 + 1, 56, top_h=2, gold_trim=True)
        draw_fluted_shaft(c, fx0, fx1, 29, 51)
        # Gilded mid-band & Corinthian capital
        c.hline(fx0, fx1, 39, G[4])
        c.px(fx0 + 1, 39, Y[5])
        c.rect(fx0 - 1, 26, fx1 + 1, 28, G[4])
        c.hline(fx0 - 1, fx1 + 1, 26, Y[5])

    # 4. Molded marble & gold octagonal dome ring cornice (y=21..26)
    draw_marble_block_34(c, 5, 21, 58, 26, top_h=2, gold_trim=True, chamfer=2)
    for dent_x in range(9, 55, 4):
        c.rect(dent_x, 24, dent_x + 1, 25, CW[2])

    # 5. Azure-and-gold ribbed celestial dome roof (y=5..21)
    cx_d, cy_d = 31.5, 21.0
    rx_d, ry_d = 24.5, 15.0
    for y in range(6, 22):
        dy = (y - cy_d) / ry_d
        span = rx_d * math.sqrt(max(0.0, 1.0 - dy * dy))
        xa = int(round(cx_d - span))
        xb = int(round(cx_d + span))
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            if t < 0.22:
                col = B[5]
            elif t < 0.52:
                col = B[4]
            elif t < 0.78:
                col = B[3]
            else:
                col = B[2]
            # Upper-left sunlit specular arc on azure dome
            if t < 0.36 and y <= 14:
                col = GL[5] if t > 0.14 else B[5]
            c.px(x, y, col)

    # Radiating golden dome ribs from apex (31.5, 6) down to cornice (y=21)
    for rib_x, col_rib in ((9, Y[4]), (18, Y[5]), (31, Y[5]), (32, G[4]), (45, G[4]), (54, G[3])):
        steps = 16
        for i in range(steps + 1):
            u = i / steps
            # Curved meridian rib
            ry = int(round(6 + u * 15))
            rx = int(round(31.5 + (rib_x - 31.5) * math.sin(u * math.pi * 0.5)))
            c.px(rx, ry, col_rib)

    # Golden crown cap & radiant spire finial at dome apex (y=1..7)
    c.hline(27, 36, 7, G[4])
    c.hline(28, 35, 6, Y[5])
    c.vline(31, 2, 6, Y[5])
    c.vline(32, 3, 6, G[4])
    c.rect(30, 3, 33, 4, GL[6])
    c.px(31, 1, W[6])

    c.outline_silhouette(INK_DARK, 1, 0, 62, 62)
    c.shadow_ellipse(31.5, 61.8, 27.0, 1.6, SHADOW_COL)
    c.sparkle(21, 11, W[6], GL[6])
    c.sparkle(31, 3, W[6], Y[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-tmp-col", 2, 5, "A", make_tmp_col),
    ("si-w02-tmp-arc", 4, 4, "A", make_tmp_arc),
    ("si-w02-tmp-str", 4, 2, "B", make_tmp_str),
    ("si-w02-tmp-rln", 4, 2, "B", make_tmp_rln),
    ("si-w02-tmp-dor", 4, 4, "A", make_tmp_dor),
    ("si-w02-tmp-brz", 2, 3, "A", make_tmp_brz),
    ("si-w02-tmp-pil", 2, 3, "A", make_tmp_pil),
    ("si-w02-tmp-wll", 3, 3, "A", make_tmp_wll),
    ("si-w02-tmp-ped", 2, 2, "B", make_tmp_ped),
    ("si-w02-tmp-can", 4, 4, "A", make_tmp_can),
]


# ---------------------------------------------------------------------------
# Strict Validation & 4x QA Preview Sheet
# ---------------------------------------------------------------------------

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


def build_preview_4x(batch_title: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        batch_title,
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(62, 82, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 122, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(104, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 216, 255))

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

    verify_against_catalog("si02_b01", generated)
    build_preview_4x(
        "SI02 Celeste Sanctuary Ruins - Batch si02_b01 Marble Pillars, Arch, Parapet & Steps (4x QA | sky-island.json)",
        generated,
    )
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
