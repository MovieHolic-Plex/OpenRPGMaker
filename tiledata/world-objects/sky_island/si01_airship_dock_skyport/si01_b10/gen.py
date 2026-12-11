#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b10.

Slug: si01_airship_dock_skyport / Batch: si01_b10
Title: 하늘항구 대리석 가로등·벤치·난간·이정표·게시판 (10)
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


# ---------------------------------------------------------------------------
# 1. si-w01-str-lmp (2x4 = 32x64, Class A)
# Graceful curved brass streetlamp atop a fluted marble post holding a glowing crystal globe.
# ---------------------------------------------------------------------------
def make_str_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Stepped octagonal white-marble base plinth (y=50..60, x=6..18)
    c.chamfer_rect(6, 53, 18, 60, 2, wh[3])
    c.rect(7, 53, 17, 56, wh[5])
    c.hline(8, 16, 53, wh[6])
    c.rect(8, 46, 16, 52, wh[4])
    c.vline(9, 46, 52, wh[6])
    c.vline(14, 46, 52, cw[2])
    c.hline(8, 16, 46, yl[5])

    # Fluted white-marble lower column & slender brass upper pole (x=10..14, y=10..45)
    c.rect(10, 24, 14, 45, wh[4])
    c.vline(11, 24, 45, wh[6])
    c.vline(13, 24, 45, cw[2])
    c.hline(9, 15, 24, ch[5])  # brass capital collar
    c.hline(10, 14, 23, yl[5])
    # Brass upper shaft (x=11..13, y=7..22)
    c.rect(11, 7, 13, 22, ch[5])
    c.vline(11, 7, 22, yl[5])

    # Graceful swan-neck curved brass bracket arching over to right (x=12..24, y=3..14)
    c.hline(13, 22, 4, yl[5])
    c.hline(13, 23, 5, ch[5])
    c.line(12, 7, 15, 4, yl[5])
    c.line(21, 5, 24, 8, ch[5])
    # Scroll filigree curl inside arch
    c.line(13, 12, 18, 6, ch[5])
    c.px(16, 9, yl[4])

    # Suspended brass lantern cap & glowing cyan-crystal globe (center x=23.5, y=13.5)
    c.rect(22, 8, 25, 10, ch[5])
    c.hline(21, 26, 10, yl[5])
    c.ellipse(23.5, 14.0, 3.6, 3.8, gl[5])
    c.ellipse(23.5, 14.0, 2.5, 2.6, tl[4])
    c.px(23, 18, yl[5])  # bottom brass drop finial

    c.outline_silhouette(ink[0], 4, 2, 28, 61)
    # Radiant glowing crystal lantern globe core AFTER outline
    c.rect(23, 13, 24, 15, tl[5])
    c.px(23, 13, wh[6])
    c.shadow_under(6, 18, 61, 62, ink[2])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-str-bnc (3x2 = 48x32, Class B)
# Carved white-marble and cedar sky-plaza bench with winged scroll armrests.
# ---------------------------------------------------------------------------
def make_str_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]

    # Twin carved white-marble lion/wing bench supports left & right (x=6..10 and x=37..41, y=13..28)
    for sx0 in (6, 37):
        c.rect(sx0, 22, sx0 + 4, 28, wh[3])
        c.hline(sx0, sx0 + 4, 22, wh[6])

    # Slatted warm cedar backrest with white-marble top crest rail (y=6..17, x=7..40)
    c.chamfer_rect(7, 6, 40, 9, 1, wh[5])
    c.hline(8, 39, 6, wh[6])
    # Gold winged emblem at center of marble crest
    c.rect(21, 6, 26, 8, yl[5])
    c.px(23, 7, ch[5])
    # Cedar backrest slats (y=9..16)
    c.rect(8, 9, 39, 16, fw[3])
    for sy in (10, 12, 14):
        c.hline(9, 38, sy, cd[5])
    for vx in (15, 23, 32):
        c.vline(vx, 9, 16, fw[2])

    # Cedar bench seat planks (3/4 top plane y=16..22, x=7..40)
    c.rect(7, 16, 40, 21, fw[4])
    c.hline(8, 39, 17, cd[6])
    c.hline(8, 39, 19, cd[5])
    c.hline(7, 40, 21, fw[2])
    c.hline(8, 39, 22, yl[4])  # brass under-seat trim bar

    # Carved white-marble winged scroll armrests on left & right ends (x=5..10 and x=37..42, y=12..24)
    for ax0 in (5, 37):
        c.chamfer_rect(ax0, 12, ax0 + 5, 23, 1, wh[4])
        c.rect(ax0 + 1, 12, ax0 + 4, 17, wh[6])
        # Swept wing scroll & gold rosette on front face
        c.px(ax0 + 2, 15, cw[3])
        c.px(ax0 + 2, 19, yl[5])
        c.px(ax0 + 3, 19, ch[5])

    c.outline_silhouette(ink[0], 3, 4, 44, 29)
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-str-rln (4x2 = 64x32, Class B)
# Horizontal carved white-marble balustrade topped with polished brass handrail.
# ---------------------------------------------------------------------------
def make_str_rln() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Continuous white-marble curb plinth along bottom (3/4 top ledge y=23..28, x=2..61)
    c.rect(2, 23, 61, 28, wh[3])
    c.rect(2, 23, 61, 25, wh[5])
    c.hline(3, 60, 23, wh[6])

    # Turned classical white-marble balusters spaced cleanly with transparent sky gaps (y=12..23)
    baluster_xs = (11, 16, 21, 26, 36, 41, 46, 51)
    for bx in baluster_xs:
        c.rect(bx, 12, bx + 2, 23, wh[4])
        # Vase-belly swell in middle of baluster (y=16..20)
        c.rect(bx - 1, 16, bx + 3, 20, wh[4])
        c.vline(bx, 13, 22, wh[6])
        c.vline(bx + 2, 13, 22, cw[2])

    # Three square carved white-marble newel posts (left x=2..7, center x=29..34, right x=56..61; y=7..28)
    for nx0 in (2, 29, 56):
        c.rect(nx0, 9, nx0 + 5, 28, wh[4])
        c.rect(nx0, 8, nx0 + 5, 11, wh[6])  # top cap plane
        c.rect(nx0 + 1, 14, nx0 + 4, 23, cw[3])
        c.vline(nx0 + 1, 14, 23, wh[5])
        # Gilded brass orb finial & cyan gem accent atop each newel post
        c.rect(nx0 + 1, 5, nx0 + 4, 7, yl[5])
        c.px(nx0 + 2, 6, tl[4])

    # Polished brass handrail spanning continuously between newel posts (3/4 top bar y=9..12)
    for rx0, rx1 in ((8, 28), (35, 55)):
        c.rect(rx0, 9, rx1, 12, ch[5])
        c.hline(rx0, rx1, 9, yl[5])
        c.hline(rx0, rx1, 10, og[5])

    c.outline_silhouette(ink[0], 0, 3, 63, 29)
    for nx0 in (2, 29, 56):
        c.px(nx0 + 2, 6, tl[5])
    c.shadow_under(2, 61, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-str-plt (2x2 = 32x32, Class B)
# Fluted white-marble square planter brimming with azure sky-blossoms and trailing ivy.
# ---------------------------------------------------------------------------
def make_str_plt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    gn = R["green"]
    fl = R["foliage"]
    sl = R["soil"]

    # Fluted square white-marble planter box (3/4 rim y=13..18, front face y=18..28, x=5..26)
    c.chamfer_rect(5, 14, 26, 28, 1, wh[3])
    c.rect(5, 13, 26, 17, wh[6])  # top rim plane
    c.rect(7, 14, 24, 16, sl[2])  # rich soil inside rim
    # Front marble fluting & gold trim band
    c.hline(5, 26, 18, yl[4])
    for fx in range(8, 25, 4):
        c.vline(fx, 19, 26, wh[5])
        c.vline(fx + 1, 19, 26, cw[2])
    c.hline(5, 26, 27, wh[5])

    # Lush mound of sky-foliage & trailing green ivy cascading over front marble lip (y=5..24)
    c.ellipse(15.5, 11.5, 9.5, 5.5, gn[3])
    c.ellipse(14.5, 10.5, 8.0, 4.5, gn[4])
    c.ellipse(13.5, 9.0, 5.5, 3.2, fl[5])
    # Trailing ivy tendrils hanging down front of marble box
    for ix, ilen in ((9, 22), (13, 24), (20, 23), (23, 21)):
        c.vline(ix, 16, ilen, gn[3])
        c.px(ix, ilen - 1, fl[5])

    # Azure & cyan sky-blossoms + pale pink buds dotting foliage crown
    blossoms = [
        (10, 9, bl[5], wh[6]),
        (14, 7, bl[4], bl[5]),
        (18, 8, tl[5], wh[6]),
        (21, 11, bl[5], yl[5]),
        (12, 12, pk[4], pk[5]),
        (17, 12, bl[5], wh[6]),
    ]
    for bx, by, bc, hc in blossoms:
        c.rect(bx, by, bx + 1, by + 1, bc)
        c.px(bx, by, hc)

    c.outline_silhouette(ink[0], 3, 4, 28, 29)
    c.shadow_under(6, 25, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-str-sgn (2x3 = 32x48, Class A)
# Gilded multi-arrow skyport signpost pointing toward docks, sanctuary, and market.
# ---------------------------------------------------------------------------
def make_str_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Carved white-marble pedestal & gilded brass signpost column (x=13..18, y=5..44)
    c.chamfer_rect(9, 39, 22, 44, 1, wh[3])
    c.rect(10, 39, 21, 41, wh[5])
    c.hline(11, 20, 39, wh[6])
    c.rect(14, 7, 17, 39, ch[5])
    c.vline(14, 7, 39, yl[5])
    c.vline(15, 7, 39, og[5])
    # Winged compass finial atop post (y=3..7)
    c.rect(14, 4, 17, 6, yl[5])
    c.hline(12, 19, 5, wh[6])
    c.px(15, 3, tl[4])

    # Arrow 1 (top y=9..14): Azure-and-gold arrow pointing RIGHT ("DOCKS")
    c.poly([(11, 9), (25, 9), (28, 11), (25, 14), (11, 14)], yl[5])
    c.rect(12, 10, 24, 13, bl[3])
    c.hline(14, 22, 11, wh[6])  # crisp lettering line

    # Arrow 2 (middle y=17..22): White-and-gold arrow pointing LEFT ("SANCTUARY")
    c.poly([(20, 17), (6, 17), (3, 19), (6, 22), (20, 22)], yl[5])
    c.rect(7, 18, 19, 21, wh[5])
    c.hline(9, 17, 19, bl[4])

    # Arrow 3 (lower y=25..30): Royal navy-and-gold arrow pointing RIGHT ("MARKET")
    c.poly([(12, 25), (24, 25), (27, 27), (24, 30), (12, 30)], og[5])
    c.rect(13, 26, 23, 29, nv[3])
    c.hline(15, 21, 27, yl[5])

    c.outline_silhouette(ink[0], 1, 1, 30, 45)
    c.px(15, 3, tl[5])
    c.shadow_under(9, 22, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-str-brd (3x3 = 48x48, Class A)
# Blue-tiled roofed marble plaza bulletin board pinned with parchment sky-bounties.
# ---------------------------------------------------------------------------
def make_str_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]

    # Twin white-marble pillar bases & posts supporting board (x=7..11 and x=36..40, y=14..44)
    for px0 in (6, 36):
        c.rect(px0, 39, px0 + 5, 44, wh[3])
        c.hline(px0, px0 + 5, 39, wh[6])
        c.rect(px0 + 1, 14, px0 + 4, 39, wh[4])
        c.vline(px0 + 1, 14, 39, wh[6])
        c.hline(px0 + 1, px0 + 4, 35, yl[4])

    # Framed cedar & cork bulletin board cabinet (x=10..37, y=15..35)
    c.rect(10, 15, 37, 35, ch[5])
    c.rect(11, 16, 36, 34, fw[2])
    c.rect(12, 17, 35, 33, fw[3])
    c.hline(9, 38, 35, wh[5])  # marble lower sill ledge

    # Pinned parchment sky-bounty posters, route maps & wax seals
    notices = [
        (13, 18, 19, 25, yl[5], rd[3]),
        (21, 18, 27, 24, wh[6], bl[4]),
        (29, 19, 34, 26, yl[4], rd[4]),
        (14, 27, 22, 32, wh[5], tl[4]),
        (25, 26, 32, 32, yl[5], og[4]),
    ]
    for x0, y0, x1, y1, pap_c, seal_c in notices:
        c.rect(x0, y0, x1, y1, pap_c)
        c.hline(x0 + 1, x1 - 1, y0 + 2, cd[3])
        c.hline(x0 + 1, x1 - 2, y0 + 4, cd[3])
        c.px(x1 - 1, y1 - 1, seal_c)  # wax seal / pin

    # Pitched azure-blue tiled gable canopy roof over bulletin board (3/4 pitched roof y=4..16, x=4..43)
    for y in range(5, 15):
        inset = max(0, (14 - y) // 2)
        for x in range(4 + inset, 44 - inset):
            tile_mod = ((x + (y % 2) * 2) % 4 == 0)
            if y <= 7:
                col = bl[5]
            elif tile_mod:
                col = bl[2]
            else:
                col = bl[4] if x < 26 else bl[3]
            c.px(x, y, col)

    # White-marble & gold roof ridge + scalloped eaves trim
    c.hline(9, 38, 5, yl[5])
    c.rect(22, 3, 25, 5, og[5])
    c.hline(4, 43, 15, wh[6])
    for ex in range(5, 43, 4):
        c.px(ex, 16, yl[5])

    c.outline_silhouette(ink[0], 2, 1, 45, 45)
    c.shadow_under(6, 12, 45, 46, ink[2])
    c.shadow_under(35, 41, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-str-bol (1x2 = 16x32, Class A)
# Short fluted white-marble bollard crowned with a softly glowing cyan crystal cap.
# ---------------------------------------------------------------------------
def make_str_bol() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]

    # Square white-marble plinth foot (y=24..28, x=3..12)
    c.chamfer_rect(3, 24, 12, 28, 1, wh[3])
    c.rect(4, 24, 11, 26, wh[5])
    c.hline(4, 11, 24, wh[6])

    # Fluted white-marble bollard shaft (x=5..10, y=12..24)
    c.rect(5, 12, 10, 24, wh[4])
    c.vline(6, 13, 23, wh[6])
    c.vline(8, 13, 23, cw[2])
    c.vline(9, 13, 23, wh[5])

    # Brass collar ring & faceted glowing cyan crystal beacon cap (y=6..12, x=4..11)
    c.rect(4, 11, 11, 12, ch[5])
    c.hline(5, 10, 11, yl[5])
    # Faceted crystal dome (y=6..10, x=5..10)
    c.chamfer_rect(5, 6, 10, 10, 1, tl[3])
    c.rect(6, 7, 9, 10, tl[4])
    c.vline(6, 7, 9, gl[6])

    c.outline_silhouette(ink[0], 1, 4, 14, 29)
    # Softly glowing cyan crystal core AFTER outline
    c.rect(7, 7, 8, 9, tl[5])
    c.px(7, 7, wh[6])
    c.shadow_under(3, 12, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-str-urn (2x3 = 32x48, Class A)
# Classical white-marble plaza urn accented with gold leaf trim and sky-lilies.
# ---------------------------------------------------------------------------
def make_str_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    gn = R["green"]
    fl = R["foliage"]

    # Classical square white-marble pedestal block (y=32..44, x=8..23)
    c.chamfer_rect(7, 40, 24, 44, 1, wh[3])
    c.hline(8, 23, 40, wh[6])
    c.rect(9, 32, 22, 40, wh[4])
    c.rect(10, 34, 21, 38, cw[3])
    c.frame(10, 33, 21, 39, yl[4])
    c.hline(8, 23, 32, wh[6])

    # Classical chalice-shaped white-marble urn with gold leaf meander frieze & twin scroll handles (y=17..32)
    # Urn foot & stem (y=28..32)
    c.rect(13, 29, 18, 32, wh[4])
    c.hline(11, 20, 31, yl[5])
    # Rounded fluted urn belly (cx=15.5, cy=23.0, rx=7.5, ry=5.8)
    c.ellipse(15.5, 23.0, 7.5, 5.5, wh[4])
    c.ellipse(14.5, 22.5, 5.5, 4.5, wh[5])
    c.ellipse(13.2, 21.5, 3.0, 2.8, wh[6])
    # Gold leaf decorative belly band
    c.hline(9, 22, 22, yl[5])
    c.hline(9, 22, 23, og[4])
    # Twin gilded scroll handles on left & right (x=6..8 and x=23..25, y=19..25)
    for hx0 in (6, 23):
        c.vline(hx0 + 1, 19, 24, yl[5])
        c.px(hx0, 20, ch[5])
        c.px(hx0 + 2, 20, ch[5])
    # Flared marble urn lip (y=17..19, x=8..23)
    c.chamfer_rect(8, 17, 23, 19, 1, wh[6])

    # Bouquet of tall azure & white sky-lilies and trailing leaves bursting from urn top (y=4..17)
    c.ellipse(15.5, 14.0, 7.0, 3.8, gn[3])
    c.ellipse(14.5, 13.0, 5.5, 2.8, fl[5])
    # Tall lily stems & trumpet blooms
    lilies = [
        (11, 8, wh[6], yl[5]),
        (15, 5, bl[5], wh[6]),
        (19, 7, tl[5], yl[5]),
        (13, 11, pk[4], wh[6]),
        (18, 11, bl[4], bl[5]),
    ]
    for lx, ly, pet_c, cen_c in lilies:
        c.vline(lx + 1, ly + 2, 14, gn[4])
        c.rect(lx, ly, lx + 2, ly + 2, pet_c)
        c.px(lx + 1, ly + 1, cen_c)

    c.outline_silhouette(ink[0], 4, 3, 27, 45)
    c.shadow_under(7, 24, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-str-arc (4x4 = 64x64, Class A)
# Graceful white-marble plaza archway draped with pale pink-and-cyan sky-roses.
# ---------------------------------------------------------------------------
def make_str_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    tl = R["teal"]
    bl = R["blue"]
    gn = R["green"]
    fl = R["foliage"]

    # Twin stepped white-marble column pedestals left (x=5..17) & right (x=46..58) at y=52..60
    for bx0 in (5, 46):
        c.chamfer_rect(bx0, 53, bx0 + 12, 60, 1, wh[3])
        c.rect(bx0 + 1, 53, bx0 + 11, 56, wh[5])
        c.hline(bx0 + 2, bx0 + 10, 53, wh[6])
        # Fluted classical marble piers rising to y=22 (x=bx0+2..bx0+10)
        c.rect(bx0 + 2, 22, bx0 + 10, 53, wh[4])
        c.vline(bx0 + 3, 23, 52, wh[6])
        c.vline(bx0 + 5, 23, 52, cw[2])
        c.vline(bx0 + 7, 23, 52, wh[5])
        c.vline(bx0 + 9, 23, 52, cw[2])
        # Gold Corinthian capital & base collars
        c.rect(bx0 + 1, 21, bx0 + 11, 23, yl[5])
        c.hline(bx0 + 1, bx0 + 11, 23, ch[5])
        c.hline(bx0 + 2, bx0 + 10, 52, cw[3])

    # Classical semicircular white-marble arch span with open transparent walkthrough center!
    # Outer arch crown & entablature cornice (y=5..22, x=5..58), open inner arch radius rx=15.5, ry=13.5 centered at (31.5, 24.0)
    cx_a, cy_a = 31.5, 24.0
    for y in range(5, 24):
        for x in range(6, 58):
            # Entablature top entablature cornice + curved arch outer bound
            dx_in = (x - cx_a) / 14.5
            dy_in = (y - cy_a) / 12.5
            inside_void = (y >= 11) and (dx_in * dx_in + dy_in * dy_in < 1.0)
            if inside_void:
                continue
            # Outer arch profile
            if y < 9:
                # Stepped classical pediment / cornice lintel
                if 4 <= x <= 59:
                    c.px(x, y, wh[6] if y <= 6 else wh[4])
            else:
                c.px(x, y, wh[5] if x < 32 else wh[4])

    # Moulded cornice overhang & gold frieze along top of archway (y=4..9, x=4..59)
    c.rect(4, 4, 59, 6, wh[6])
    c.hline(5, 58, 7, cw[3])
    c.hline(6, 57, 8, yl[5])
    # Central gilded winged keystone emblem at apex of arch (x=29..34, y=9..13)
    c.rect(29, 9, 34, 13, yl[5])
    c.rect(30, 10, 33, 12, og[4])
    c.px(31, 10, tl[4])
    c.px(32, 10, tl[4])

    # Lush climbing green rose vines & pale pink + cyan sky-roses draping arch & columns
    vine_clusters = [
        (10, 18, 5.5, 3.5),
        (16, 11, 6.0, 3.2),
        (24, 7, 5.0, 2.5),
        (41, 8, 6.0, 2.8),
        (49, 13, 5.5, 3.5),
        (52, 22, 4.5, 4.5),
        (9, 28, 3.5, 5.0),
        (53, 33, 3.5, 5.0),
    ]
    for vcx, vcy, vrx, vry in vine_clusters:
        c.ellipse(vcx, vcy, vrx, vry, gn[3])
        c.ellipse(vcx - 0.5, vcy - 0.5, vrx - 1.0, vry - 0.8, fl[5])

    # Pale pink & glowing cyan sky-roses blooming across vines
    roses = [
        (9, 17, pk[4], pk[5]),
        (13, 13, tl[4], wh[6]),
        (18, 10, pk[4], pk[5]),
        (24, 7, pk[5], wh[6]),
        (40, 8, tl[4], tl[5]),
        (45, 10, pk[4], pk[5]),
        (51, 15, pk[3], pk[5]),
        (53, 23, tl[4], wh[6]),
        (9, 29, pk[4], pk[5]),
        (53, 34, pk[4], pk[5]),
    ]
    for rx, ry, rc, hc in roses:
        c.rect(rx, ry, rx + 1, ry + 1, rc)
        c.px(rx, ry, hc)

    c.outline_silhouette(ink[0], 2, 2, 61, 61)
    c.px(31, 10, tl[5])
    c.shadow_under(5, 17, 61, 62, ink[2])
    c.shadow_under(46, 58, 61, 62, ink[2])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-str-bin (1x2 = 16x32, Class A)
# Tidy fluted cream-and-brass skyport street receptacle.
# ---------------------------------------------------------------------------
def make_str_bin() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]

    # Brass base ring foot (y=26..28, x=3..12)
    c.rect(3, 26, 12, 28, ch[4])
    c.hline(4, 11, 26, yl[5])

    # Fluted cream-marble cylindrical receptacle body (x=3..12, y=13..26)
    c.rect(3, 13, 12, 25, cr[5])
    for fx in (4, 6, 8, 10):
        c.vline(fx, 14, 24, wh[6] if fx <= 6 else cr[3])
    # Mid brass hoop with sky-blue enamel emblem
    c.hline(3, 12, 19, ch[5])
    c.rect(7, 18, 8, 20, bl[4])

    # Domed brass hood with dark disposal chute slot in front (y=6..13, x=3..12)
    c.chamfer_rect(3, 7, 12, 13, 2, ch[5])
    c.hline(5, 10, 7, yl[5])
    c.hline(4, 11, 8, og[5])
    c.rect(7, 5, 8, 6, yl[5])  # top knob finial
    # Dark disposal aperture under brass visor (x=5..10, y=10..12)
    c.rect(5, 10, 10, 12, ink[1])
    c.hline(4, 11, 13, yl[4])

    c.outline_silhouette(ink[0], 1, 3, 14, 29)
    c.shadow_under(3, 12, 29, 30, ink[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-str-lmp", 2, 4, "A", make_str_lmp),
    ("si-w01-str-bnc", 3, 2, "B", make_str_bnc),
    ("si-w01-str-rln", 4, 2, "B", make_str_rln),
    ("si-w01-str-plt", 2, 2, "B", make_str_plt),
    ("si-w01-str-sgn", 2, 3, "A", make_str_sgn),
    ("si-w01-str-brd", 3, 3, "A", make_str_brd),
    ("si-w01-str-bol", 1, 2, "A", make_str_bol),
    ("si-w01-str-urn", 2, 3, "A", make_str_urn),
    ("si-w01-str-arc", 4, 4, "A", make_str_arc),
    ("si-w01-str-bin", 1, 2, "A", make_str_bin),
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
    cell_w, cell_h = 340, 416
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Airship Dock Skyport - Batch si01_b10 Marble Streetlamps, Benches & Arches (4x QA | sky-island.json)",
        fill=(236, 244, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 38, 54, 255),
            outline=(70, 90, 116, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 296
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 68, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 94, 118, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 94, 118, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(110, 134, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 66, 255), outline=(116, 140, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 212, 255))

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

    verify_against_catalog("si01_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
