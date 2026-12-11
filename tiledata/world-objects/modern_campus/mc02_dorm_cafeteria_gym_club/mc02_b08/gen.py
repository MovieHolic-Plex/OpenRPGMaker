#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b08.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b08
Title: 강당·소극장 무대 조명·커튼·음향부스·객석 (10)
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
# 1. mc-w02-aud-cur (4x3 = 64x48, Class C, hang=True)
# Heavy pleated crimson velvet auditorium stage drape wing with gold tassel tieback.
# ---------------------------------------------------------------------------
def make_aud_cur() -> Canvas:
    c = Canvas(4, 3)  # 64x48, stage proscenium drape (hang=True, NO floor shadow)
    mp = R["maple"]
    rd = R["red"]
    yl = R["yellow"]
    ch = R["cha"]
    dw = R["darkwood"]

    # Gilded mahogany proscenium pelmet header bar (x=2..61, y=2..5)
    c.rect(2, 2, 61, 5, dw[2])
    c.hline(2, 61, 2, ch[6])
    c.hline(2, 61, 4, yl[4])
    for gx in range(5, 60, 4):
        c.px(gx, 3, yl[5])

    # Left & Right Gathered Crimson Velvet Stage Wings (tiebacks at y=27)
    # Left wing: wide at top (x=3..29), gathered inward to x=3..17 at y=27, flaring to x=3..21 at y=44
    for y in range(6, 45):
        if y <= 27:
            t = (y - 6) / 21.0
            rx_edge = int(round(29 - 12 * (t ** 0.85)))
        else:
            t = (y - 27) / 17.0
            rx_edge = int(round(17 + 4 * math.sin(t * math.pi * 0.7)))
        span = max(1, rx_edge - 3)
        for x in range(3, rx_edge + 1):
            fold = ((x - 3) * 5.0 / span)
            phase = math.sin(fold * math.pi * 2.0)
            col = rd[3] if phase > 0.45 else (rd[2] if phase > -0.15 else (mp[2] if phase > -0.65 else mp[1]))
            c.px(x, y, col)
        # Gold bottom bullion fringe along y=43..44
        if y == 43:
            c.hline(3, rx_edge, y, yl[4])
        elif y == 44:
            for fx in range(3, rx_edge + 1, 2):
                c.px(fx, y, ch[6])

    # Right wing: mirror symmetry (x=34..60 at top -> x=46..60 at tieback -> x=42..60 at bottom)
    for y in range(6, 45):
        if y <= 27:
            t = (y - 6) / 21.0
            lx_edge = int(round(34 + 12 * (t ** 0.85)))
        else:
            t = (y - 27) / 17.0
            lx_edge = int(round(46 - 4 * math.sin(t * math.pi * 0.7)))
        span = max(1, 60 - lx_edge)
        for x in range(lx_edge, 61):
            fold = ((x - lx_edge) * 5.0 / span)
            phase = math.sin(fold * math.pi * 2.0)
            col = rd[2] if phase > 0.45 else (mp[3] if phase > -0.15 else (mp[2] if phase > -0.65 else mp[0]))
            c.px(x, y, col)
        if y == 43:
            c.hline(lx_edge, 60, y, yl[3])
        elif y == 44:
            for fx in range(lx_edge, 61, 2):
                c.px(fx, y, ch[5])

    # Scalloped Upper Velvet Valance Swags across full proscenium arch (x=3..60, y=5..15)
    swags = [(3, 21), (22, 41), (42, 60)]
    for sx0, sx1 in swags:
        mid = (sx0 + sx1) / 2.0
        half = (sx1 - sx0) / 2.0
        for x in range(sx0, sx1 + 1):
            dx = (x - mid) / max(1.0, half)
            bot_y = int(round(14 - 4.0 * (dx * dx)))
            for y in range(5, bot_y + 1):
                shade = rd[3] if ((x + y) % 5 in (0, 1) and y < bot_y - 1) else (mp[2] if x > mid else rd[2])
                if y == bot_y - 1:
                    shade = mp[1]
                c.px(x, y, shade)
            c.px(x, bot_y + 1, yl[4])
            if x % 2 == 0:
                c.px(x, bot_y + 2, ch[6])

    # Braided Gold Rope Tiebacks & Hanging Gold Tassels at y=26..34
    # Left tieback (x=3..18)
    c.line(3, 25, 18, 27, yl[4])
    c.line(3, 26, 18, 28, ch[6])
    c.px(18, 27, yl[5])
    c.vline(17, 29, 33, yl[4])
    c.vline(18, 29, 34, yl[5])
    # Right tieback (x=45..60)
    c.line(60, 25, 45, 27, yl[4])
    c.line(60, 26, 45, 28, ch[5])
    c.px(45, 27, yl[5])
    c.vline(45, 29, 34, yl[4])
    c.vline(46, 29, 33, ch[6])

    c.outline_silhouette(mp[0], 1, 1, 62, 46)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-aud-row (4x2 = 64x32, Class B)
# Row of four plush crimson theater auditorium seats with oak armrests and aisle lights.
# ---------------------------------------------------------------------------
def make_aud_row() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    mp = R["maple"]
    rd = R["red"]
    wd = R["wood"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    ku = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Four Plush Crimson Theater Seats (bays: 6..16, 20..30, 34..44, 48..58)
    seat_bays = [(6, 16), (20, 30), (34, 44), (48, 58)]
    for bx0, bx1 in seat_bays:
        mid = (bx0 + bx1) // 2
        # Curved oak top crest rail of backrest (y=5..6) with brass seat-number badge
        c.hline(bx0 + 1, bx1 - 1, 5, fw[3])
        c.hline(bx0, bx1, 6, wd[3])
        c.px(mid, 6, yl[4])

        # Tufted crimson velvet backrest (y=7..16)
        c.rect(bx0, 7, bx1, 16, mp[2])
        c.rect(bx0 + 1, 8, bx1 - 1, 15, rd[2])
        c.hline(bx0 + 1, bx1 - 2, 8, rd[3])  # top-left velvet sheen
        c.vline(bx0 + 1, 8, 14, rd[3])
        c.px(mid - 2, 11, mp[1])
        c.px(mid + 2, 11, mp[1])

        # 3/4 Horizontal Plush Seat Cushion Plane (y=17..22 -> 6px deep!)
        c.rect(bx0, 17, bx1, 21, mp[2])
        c.rect(bx0 + 1, 17, bx1 - 1, 20, rd[2])
        c.hline(bx0 + 1, bx1 - 2, 17, rd[3])
        # Front cushion bullnose & dark under-seat steel beam (y=22..24)
        c.hline(bx0, bx1, 22, mp[1])
        c.hline(bx0, bx1, 23, ku[2])

    # Five Varnished Oak Armrests & Cast-Iron Floor Stanchions (x=3..5, 17..19, 31..33, 45..47, 59..61)
    arms_x = [3, 17, 31, 45, 59]
    for ax in arms_x:
        # Cast-iron side standard & floor foot
        c.rect(ax, 16, ax + 2, 27, ku[2])
        c.vline(ax + 1, 17, 26, ku[3])
        c.hline(ax, ax + 2, 28, ku[3])
        # 3/4 Oak armrest cap on top (y=14..16)
        c.rect(ax, 14, ax + 2, 16, wd[3])
        c.hline(ax, ax + 2, 14, fw[4])

    c.outline_silhouette(dw[0], 2, 4, 62, 29)
    c.shadow_under(4, 61, 28, 30, sh)

    # Warm amber LED aisle step-lights on outer left & right end-standards AFTER outline
    for lx in (4, 60):
        c.px(lx, 23, yl[5])
        c.px(lx, 24, og[4])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-aud-trs (4x2 = 64x32, Class B, hang=True)
# Overhead aluminum stage lighting truss bar rigged with four warm-and-cyan LED spotlights.
# ---------------------------------------------------------------------------
def make_aud_trs() -> Canvas:
    c = Canvas(4, 2)  # 64x32, overhead truss (hang=True, NO floor shadow)
    st = R["steel"]
    ku = R["kuro"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Twin steel suspension rigging chains dropping from ceiling (x=10, x=53, y=1..5)
    for rx in (10, 53):
        c.vline(rx, 1, 5, st[4])
        c.px(rx, 2, st[6])
        c.px(rx, 4, st[6])

    # 3/4 Box-Section Brushed Aluminum Truss Beam (x=3..60, y=5..12)
    # Rear top chord (y=5), front top chord (y=7), bottom chord (y=12)
    c.rect(3, 5, 60, 12, ku[1])  # dark hollow interior for crisp 3/4 depth
    c.hline(3, 60, 5, st[5])
    c.hline(3, 60, 7, wh[5])
    c.hline(3, 60, 8, st[4])
    c.hline(3, 60, 12, st[4])
    c.vline(3, 5, 12, st[5])
    c.vline(60, 5, 12, st[3])
    # Top 3/4 cross-ties & front zig-zag diagonal aluminum web struts
    for tx in range(5, 58, 6):
        c.line(tx, 7, tx + 2, 5, st[4])
        c.line(tx, 8, tx + 3, 12, st[5])
        c.line(tx + 3, 12, tx + 6, 8, st[3])
    # Coiled black DMX power cable secured along truss
    for cx_c in range(8, 56, 8):
        c.hline(cx_c, cx_c + 2, 6, ku[2])

    # Four Rigged Black Stage Spotlights with Barn-Doors (x=11, 24, 39, 52, y=13..25)
    spots = [
        (11, "warm"),
        (24, "cyan"),
        (39, "warm"),
        (52, "cyan"),
    ]
    for sx, _mode in spots:
        # C-clamp & U-yoke bracket under truss
        c.vline(sx, 12, 15, st[4])
        c.hline(sx - 3, sx + 3, 15, ku[3])
        c.vline(sx - 3, 15, 20, ku[3])
        c.vline(sx + 3, 15, 20, ku[2])
        # Matte-black PAR can barrel & flared 4-leaf barn doors (y=16..25)
        c.rect(sx - 2, 16, sx + 2, 23, ku[2])
        c.vline(sx - 2, 16, 22, ku[4])
        # Barn-door wings framing lens at bottom-front
        c.line(sx - 2, 22, sx - 4, 25, ku[2])
        c.line(sx + 2, 22, sx + 4, 25, ku[1])
        c.hline(sx - 2, sx + 2, 24, ku[1])

    c.outline_silhouette(ku[0], 1, 0, 62, 27)

    # Glowing warm-amber and cool-cyan LED spotlight lenses drawn AFTER outline
    for sx, mode in spots:
        if mode == "warm":
            c.hline(sx - 2, sx + 2, 23, og[4])
            c.hline(sx - 1, sx + 1, 24, yl[5])
            c.px(sx, 23, wh[6])
        else:
            c.hline(sx - 2, sx + 2, 23, tl[4])
            c.hline(sx - 1, sx + 1, 24, gl[6])
            c.px(sx, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-aud-lct (2x2 = 32x32, Class B)
# Formal mahogany auditorium lectern embossed with a gold campus crest and twin microphones.
# ---------------------------------------------------------------------------
def make_aud_lct() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    ku = R["kuro"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Slanted 3/4 Mahogany Reading Desk Top (x=6..25, y=7..13)
    c.rect(6, 7, 25, 13, wd[3])
    c.hline(6, 25, 7, fw[4])
    c.vline(6, 7, 13, fw[3])
    c.hline(6, 25, 13, fw[3])  # raised book-stop lip
    c.hline(6, 25, 14, dw[0])  # under-desk eave shadow

    # White speech manuscript sheets open on lectern top (x=10..21, y=8..11)
    c.rect(10, 8, 15, 11, wh[6])
    c.rect(16, 8, 21, 11, wh[5])
    c.hline(11, 14, 9, st[4])
    c.hline(17, 20, 10, st[4])

    # Twin slender black gooseneck microphones curving up from left & right corners (y=3..8)
    c.vline(8, 5, 8, ku[2])
    c.line(8, 5, 11, 3, ku[3])
    c.px(12, 3, st[5])  # left mic capsule
    c.vline(23, 5, 8, ku[2])
    c.line(23, 5, 20, 3, ku[3])
    c.px(19, 3, st[5])  # right mic capsule

    # Formal Paneled Mahogany Podium Column (x=8..23, y=15..26)
    c.rect(8, 15, 23, 26, dw[2])
    c.vline(8, 15, 25, wd[3])
    c.vline(9, 15, 25, wd[2])
    c.rect(10, 16, 21, 25, dw[1])
    c.frame(10, 16, 21, 25, wd[2])

    # Embossed Gold Campus Shield Crest & Laurel Wreath on Front Panel (x=13..18, y=18..23)
    c.rect(14, 18, 17, 21, yl[4])
    c.hline(14, 17, 18, yl[5])
    c.hline(15, 16, 22, yl[4])
    c.px(15, 19, wd[2])
    c.px(13, 20, ch[6])  # left laurel branch
    c.px(13, 22, ch[6])
    c.px(18, 20, ch[5])  # right laurel branch
    c.px(18, 22, ch[5])

    # Stepped Mahogany Plinth Base (x=6..25, y=26..29)
    c.rect(7, 26, 24, 27, wd[3])
    c.rect(6, 28, 25, 29, dw[2])
    c.hline(6, 25, 28, fw[3])

    c.outline_silhouette(dw[0], 4, 1, 27, 30)
    c.shadow_under(7, 26, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-aud-spk (2x3 = 32x48, Class B)
# Tall matte-black dual-woofer auditorium PA concert loudspeaker cabinet on steel stand.
# ---------------------------------------------------------------------------
def make_aud_spk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy splayed black steel tripod speaker stand (y=30..45)
    # Center telescoping steel column & red safety pin collar
    c.rect(15, 30, 16, 42, st[3])
    c.vline(15, 30, 41, st[5])
    c.hline(14, 17, 35, ku[2])
    c.px(18, 35, rd[4])  # red height-lock safety pin
    # Three tripod legs (front-left, front-right, back-center)
    c.line(15, 36, 6, 44, ku[3])
    c.line(15, 37, 6, 45, ku[2])
    c.line(16, 36, 25, 44, ku[2])
    c.line(16, 37, 25, 45, ku[1])
    c.vline(15, 41, 44, ku[1])  # rear leg
    c.hline(10, 21, 41, ku[2])  # leg spreader struts

    # Tall Matte-Black Dual-Woofer PA Cabinet (x=7..24, y=3..30)
    # 3/4 Top Enclosure Face (y=3..7 -> 5px deep trapezoidal top!)
    c.poly([(9, 3), (22, 3), (24, 7), (7, 7)], ku[3])
    c.hline(9, 22, 3, ku[5])
    c.rect(13, 4, 18, 5, ku[1])  # top recessed pocket handle

    # Main Front Enclosure Body (x=7..24, y=7..30)
    c.rect(7, 7, 24, 30, ku[2])
    c.vline(7, 7, 30, ku[4])
    c.vline(24, 7, 30, ku[1])
    c.hline(7, 24, 30, ku[1])

    # Recessed Perforated Metal Grille (x=9..22, y=9..28)
    c.rect(9, 9, 22, 28, ku[1])
    # Subtle horn flare tweeter at top (y=10..12)
    c.rect(11, 10, 20, 12, ku[2])
    c.hline(13, 18, 11, st[4])
    # Twin 12-inch concert woofers visible behind mesh grille (cy=17 and cy=24)
    for cy_w in (17.0, 24.0):
        c.ellipse_ring(15.5, cy_w, 4.2, 3.0, ku[3], steps=24)
        c.rect(15, int(cy_w), 16, int(cy_w), st[4])  # silver voice-coil dust cap

    # White metallic PA brand badge at bottom center
    c.hline(15, 16, 29, wh[5])

    c.outline_silhouette(ku[0], 4, 1, 27, 46)
    c.shadow_under(6, 10, 45, 46, sh)
    c.shadow_under(14, 18, 44, 45, sh)
    c.shadow_under(22, 27, 45, 46, sh)

    # Tiny glowing green active-power LED at bottom-right of speaker AFTER outline
    c.px(21, 28, gr[5])
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-aud-ctl (3x2 = 48x32, Class B)
# Auditorium tech-booth lighting and sound control desk covered in glowing multicolor cue buttons.
# ---------------------------------------------------------------------------
def make_aud_ctl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    nv = R["navy"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    pk = R["pink"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Enclosed tech-booth console pedestal & side cheeks (x=3..44, y=11..28)
    c.rect(4, 20, 43, 28, ku[1])
    # Ventilated rack panels under desk (19-inch rackmount power amps)
    for rx0, rx1 in ((7, 21), (26, 40)):
        c.rect(rx0, 22, rx1, 27, ku[2])
        c.hline(rx0 + 1, rx1 - 1, 23, ku[0])
        c.hline(rx0 + 1, rx1 - 1, 25, ku[0])

    # Angled 3/4 Mixer & DMX Control Surface (x=3..44, y=10..20)
    c.rect(3, 10, 44, 19, ku[2])
    c.hline(3, 44, 10, ku[4])
    c.vline(3, 10, 28, ku[3])
    c.vline(44, 10, 28, ku[1])
    # Padded black leather armrest bolster along front edge (y=19..20)
    c.rect(3, 19, 44, 20, ku[3])
    c.hline(4, 43, 19, ku[4])

    # Motorized silver channel fader bank on left half (x=6..23, y=12..18)
    for fx in range(7, 23, 2):
        c.vline(fx, 13, 17, ku[0])
        cap_y = 14 + ((fx * 3) % 3)
        c.px(fx, cap_y, wh[5])

    # Master DMX lighting cue pad matrix & jog wheel on right half (x=25..41, y=12..18)
    c.rect(25, 12, 34, 17, ku[1])
    c.ellipse(38.5, 15.5, 2.2, 1.8, st[4])  # DMX encoder jog wheel
    c.px(38, 15, st[6])

    # Twin Low-Profile Angled Tech Monitors along back rail (x=7..22 and x=25..40, y=4..10)
    for mx0, mx1 in ((7, 22), (25, 40)):
        c.rect(mx0, 4, mx1, 10, ku[1])
        c.hline(mx0, mx1, 4, ku[4])
        c.rect(mx0 + 1, 5, mx1 - 1, 9, nv[0])

    c.outline_silhouette(ku[0], 1, 2, 46, 29)
    c.shadow_under(4, 45, 28, 29, sh)

    # Glowing multicolor cue buttons, DAW waveform & DMX stage plots AFTER outline
    # Left monitor: live green/yellow audio RTA spectrum bars
    for sx, h_bar, scol in ((9, 2, gr[4]), (11, 3, gr[5]), (13, 3, yl[4]), (15, 2, gr[4]), (17, 3, tl[5]), (19, 1, rd[4])):
        c.vline(sx, 9 - h_bar, 8, scol)
    # Right monitor: cyan/magenta DMX spotlight cue timeline
    c.hline(27, 34, 6, tl[5])
    c.hline(29, 38, 8, pk[4])
    c.px(36, 6, yl[5])
    # Glowing multicolor cue matrix buttons on desk surface
    cue_leds = [
        (26, 13, tl[5]), (28, 13, tl[4]), (30, 13, pk[4]), (32, 13, yl[5]),
        (26, 15, gr[5]), (28, 15, yl[4]), (30, 15, rd[4]), (32, 15, tl[5]),
        (26, 17, wh[6]), (28, 17, pk[4]), (30, 17, gr[4]), (32, 17, og_c := R["orange"][4]),
    ]
    for lx, ly, lcol in cue_leds:
        c.px(lx, ly, lcol)
    # Rack power LEDs
    c.px(8, 24, gr[5])
    c.px(27, 24, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-aud-mon (2x1 = 32x16, Class A)
# Angled matte-black floor wedge stage monitor speaker with perforated metal grille.
# ---------------------------------------------------------------------------
def make_aud_mon() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    ku = R["kuro"]
    st = R["steel"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Angled 3/4 wedge cabinet chassis (x=4..27, y=3..13)
    # Slanted top perforated grille face (tilted toward performer in 3/4)
    c.poly([(6, 3), (25, 3), (27, 10), (4, 10)], ku[2])
    c.hline(6, 25, 3, ku[4])

    # Perforated steel mesh face (x=7..24, y=4..9) revealing coaxial woofer cone
    c.poly([(7, 4), (24, 4), (25, 9), (6, 9)], ku[1])
    c.ellipse(15.5, 6.8, 4.8, 2.2, ku[2])
    c.ellipse_ring(15.5, 6.8, 4.5, 2.0, ku[3], steps=20)
    c.hline(15, 16, 7, st[5])  # silver center horn dome

    # Left & right protective side cheeks + steel corner bumpers
    c.poly([(4, 10), (6, 3), (7, 4), (6, 12), (4, 12)], ku[3])
    c.poly([(25, 3), (27, 10), (27, 12), (25, 12), (24, 4)], ku[2])
    c.px(6, 3, st[5])
    c.px(25, 3, st[4])
    c.px(4, 10, st[5])
    c.px(27, 10, st[4])

    # Low front baffle lip resting on stage floor (y=10..12)
    c.rect(5, 10, 26, 12, ku[2])
    c.hline(5, 26, 10, ku[4])
    c.px(15, 11, wh[5])  # white pro-audio logo badge

    c.outline_silhouette(ku[0], 2, 1, 29, 14)
    c.shadow_under(5, 28, 13, 14, sh)
    c.px(23, 11, gr[5])  # active monitor LED after outline
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-aud-flw (2x3 = 32x48, Class B)
# Long-barrel theatrical follow-spot stage cannon lamp mounted on heavy swivel tripod.
# ---------------------------------------------------------------------------
def make_aud_flw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    cw = R["coolwhite"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy Swivel Steel Tripod Stand (y=24..45)
    c.rect(15, 21, 16, 39, st[4])
    c.vline(15, 21, 38, st[6])
    c.hline(13, 18, 28, ku[2])  # panning lock collar
    # Splayed tripod legs with rubber feet
    c.line(15, 29, 6, 44, ku[3])
    c.line(15, 30, 7, 44, ku[2])
    c.rect(5, 43, 7, 44, ku[1])
    c.line(16, 29, 25, 44, ku[2])
    c.line(16, 30, 24, 44, ku[1])
    c.rect(24, 43, 26, 44, ku[1])
    c.vline(16, 34, 42, ku[1])  # rear leg
    c.hline(10, 21, 37, st[3])  # mid leg brace

    # U-Yoke Gimbal Fork holding cannon barrel (x=13..18, y=16..21)
    c.hline(13, 18, 20, ku[3])
    c.vline(13, 15, 20, ku[3])
    c.vline(18, 15, 20, ku[2])

    # Long-Barrel Theatrical Follow-Spot Cannon angled slightly down-right (x=4..28, y=7..19)
    # Rear lamphouse & operator pan-handle (x=4..13, y=7..14)
    c.hline(3, 5, 10, ku[3])  # rear operator aim handle
    c.vline(3, 9, 11, rd[3])  # insulated red grip
    c.poly([(5, 8), (14, 9), (14, 15), (5, 14)], ku[2])
    c.line(5, 8, 14, 9, ku[4])
    # Top cooling gill louvers
    for lx in (7, 9, 11):
        c.vline(lx, 10, 12, ku[0])

    # Forward condenser barrel & 6-color gel boomerang levers (x=14..26, y=10..18)
    c.poly([(14, 10), (26, 12), (26, 18), (14, 15)], ku[3])
    c.line(14, 10, 26, 12, st[4])
    # Color-gel boomerang tabs on top of barrel!
    c.px(17, 9, rd[4])
    c.px(19, 9, bl[4])
    c.px(21, 10, yl[4])

    # Front lens snoot ring at x=25..28, y=12..18
    c.rect(25, 12, 27, 18, ku[1])

    c.outline_silhouette(ku[0], 1, 6, 29, 46)
    c.shadow_under(5, 9, 44, 45, sh)
    c.shadow_under(15, 18, 42, 43, sh)
    c.shadow_under(24, 28, 44, 45, sh)

    # Brilliant warm/cool xenon condenser lens glow at front muzzle AFTER outline
    c.vline(27, 13, 17, yl[5])
    c.vline(26, 14, 16, wh[6])
    c.px(28, 15, cw[5])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-aud-prp (2x2 = 32x32, Class B)
# Reinforced black-and-aluminum wheeled backstage road flight case with chrome latches.
# ---------------------------------------------------------------------------
def make_aud_prp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Four Heavy Blue-Polyurethane Tour Caster Wheels at bottom (y=25..28)
    for wx in (7, 24):
        c.rect(wx - 1, 25, wx + 1, 26, st[4])
        c.rect(wx - 1, 27, wx + 1, 28, bl[3])
        c.px(wx - 1, 27, bl[4])
    # Recessed rear wheels
    c.rect(10, 25, 11, 26, bl[2])
    c.rect(20, 25, 21, 26, bl[2])

    # 3/4 Top Lid Plane of ATA Flight Case (x=4..27, y=5..12 -> 8px deep!)
    c.rect(4, 5, 27, 12, ku[2])
    c.rect(6, 6, 25, 11, ku[1])
    # Extruded brushed-aluminum perimeter edging around top plane
    c.frame(4, 5, 27, 12, st[5])
    c.hline(5, 26, 5, st[6])

    # Front Case Elevation (x=4..27, y=13..24)
    c.rect(4, 13, 27, 24, ku[1])
    # Aluminum vertical corner extrusions & bottom frame
    c.vline(4, 13, 24, st[5])
    c.vline(27, 13, 24, st[4])
    c.hline(4, 27, 24, st[4])
    # Split hinged lid tongue-and-groove aluminum seam at y=15
    c.hline(4, 27, 15, st[5])

    # Gleaming spherical chrome ball-corners at all 6 visible corners
    for cx_b, cy_b in ((4, 5), (26, 5), (4, 12), (26, 12), (4, 23), (26, 23)):
        c.rect(cx_b, cy_b, cx_b + 1, cy_b + 1, st[6])
        c.px(cx_b, cy_b, wh[6])

    # Twin recessed chrome butterfly twist-latches spanning lid seam (x=9..11, x=20..22, y=14..18)
    for lx in (9, 20):
        c.rect(lx, 14, lx + 2, 18, st[3])
        c.frame(lx, 14, lx + 2, 18, st[5])
        c.px(lx + 1, 16, wh[6])

    # Stenciled backstage yellow/white cargo Tour ID label (x=13..18, y=19..21)
    c.rect(13, 19, 18, 21, yl[4])
    c.hline(14, 17, 20, ku[1])
    c.px(6, 19, st[4])   # left recessed handle edge
    c.px(25, 19, st[3])  # right recessed handle edge

    c.outline_silhouette(ku[0], 2, 3, 29, 29)
    c.shadow_under(5, 28, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-aud-flr (3x2 = 48x32, Class B, decal=True)
# Flat deep-crimson auditorium aisle carpet runner bordered with subtle glowing gold trim.
# ---------------------------------------------------------------------------
def make_aud_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32, flat walkable floor decal (NO cast shadow, low-contrast pile)
    mp = R["maple"]
    rd = R["red"]
    ak = R["aka"]
    ch = R["cha"]
    yl = R["yellow"]
    dw = R["darkwood"]

    # Outer dark brass/extrusion aisle carpet safety strips (x=1..46, y=4..27)
    c.rect(1, 4, 46, 27, dw[1])
    c.hline(1, 46, 5, ch[4])
    c.hline(1, 46, 26, ch[3])

    # Embedded warm LED aisle guide dots inside top & bottom edge tracks
    for lx in range(4, 45, 7):
        c.px(lx, 5, yl[5])
        c.px(lx + 1, 5, ch[6])
        c.px(lx, 26, yl[5])
        c.px(lx + 1, 26, ch[6])

    # Deep crimson velvet carpet runner field (x=1..46, y=6..25)
    c.rect(1, 6, 46, 25, mp[1])
    c.rect(1, 8, 46, 23, mp[2])

    # Subtle antique-gold woven border trim lines at y=7 and y=24
    for x in range(1, 47):
        c.px(x, 7, ch[5] if (x % 3 != 0) else mp[2])
        c.px(x, 24, ch[4] if (x % 3 != 0) else mp[1])

    # Low-contrast woven theater carpet pile texture so characters read cleanly on top
    for y in range(9, 23):
        for x in range(1, 47):
            if (x + y) % 5 == 0:
                c.px(x, y, rd[1])
            elif (x - y) % 7 == 0 and 11 <= y <= 20:
                c.px(x, y, ak[2])

    # Subtle center gold diamond aisle motif every 16px
    for cx_d in (8, 24, 40):
        c.px(cx_d, 15, ch[5])
        c.px(cx_d - 1, 16, ch[4])
        c.px(cx_d + 1, 16, ch[4])
        c.px(cx_d, 17, ch[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-aud-cur", 4, 3, "Class C (hang)", make_aud_cur),
    ("mc-w02-aud-row", 4, 2, "Class B", make_aud_row),
    ("mc-w02-aud-trs", 4, 2, "Class B (hang)", make_aud_trs),
    ("mc-w02-aud-lct", 2, 2, "Class B", make_aud_lct),
    ("mc-w02-aud-spk", 2, 3, "Class B", make_aud_spk),
    ("mc-w02-aud-ctl", 3, 2, "Class B", make_aud_ctl),
    ("mc-w02-aud-mon", 2, 1, "Class A", make_aud_mon),
    ("mc-w02-aud-flw", 2, 3, "Class B", make_aud_flw),
    ("mc-w02-aud-prp", 2, 2, "Class B", make_aud_prp),
    ("mc-w02-aud-flr", 3, 2, "Class B (decal)", make_aud_flr),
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
    cell_w, cell_h = 360, 390
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b08 Auditorium & Stage (4x QA | fable-city.json)",
        fill=(235, 238, 245, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 31, 42, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 272
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 59, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 42, 56, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 176, 198, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
