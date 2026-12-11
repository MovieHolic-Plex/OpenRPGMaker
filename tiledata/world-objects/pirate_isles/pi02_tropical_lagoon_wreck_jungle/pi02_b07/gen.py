#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b07.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b07
Title: 유령선·저주받은 해적 선실 유령타륜·청록등불·파이프오르간 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left lighting, hang/decal respected)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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


def draw_barnacles(c: Canvas, pts: list[tuple[int, int]]) -> None:
    cr = R["cream"]
    sn = R["stone"]
    for bx, by in pts:
        c.rect(bx, by, bx + 1, by + 1, cr[3])
        c.px(bx, by, cr[5])
        c.px(bx + 1, by + 1, sn[2])


# ---------------------------------------------------------------------------
# 1. pi-w02-ghs-org (4x4 = 64x64, Class C)
# Barnacle-encrusted gothic ghost-ship pipe organ with ivory keys, brass pipes, and eerie cyan spectral glow.
# ---------------------------------------------------------------------------
def make_ghs_org() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    cr = R["cream"]
    ms = R["moss"]
    wh = R["white"]

    # Upper gothic dark-oak casework & side pipe towers (x=7..56, y=5..36)
    c.rect(8, 12, 55, 37, dw[1])
    # Left & right gothic pointed tower gables + center soaring cathedral spire
    c.poly([(8, 12), (15, 6), (22, 12)], dw[3])
    c.poly([(41, 12), (48, 6), (55, 12)], dw[2])
    c.poly([(22, 12), (31.5, 3), (41, 12)], dw[3])
    # Wooden tower pilasters
    for px0 in (8, 21, 41, 54):
        c.rect(px0, 11, px0 + 1, 37, wd[3] if px0 < 40 else wd[2])

    # Graduated brass & verdigris organ pipes inside left, center, and right bays
    def draw_pipe(px_l: int, y_top: int, y_bot: int, tarnished: bool) -> None:
        c.vline(px_l, y_top, y_bot, tl[4] if tarnished else yl[4])
        c.vline(px_l + 1, y_top, y_bot, tl[2] if tarnished else og[3])
        c.px(px_l, y_bot - 2, kr[0])  # pipe mouth lip

    # Left tower pipes (x=11..19)
    for idx_p, (px0, yt) in enumerate(((11, 13), (14, 10), (17, 13))):
        draw_pipe(px0, yt, 34, idx_p == 2)
    # Right tower pipes (x=44..52)
    for idx_p, (px0, yt) in enumerate(((44, 13), (47, 10), (50, 13))):
        draw_pipe(px0, yt, 34, idx_p == 0)
    # Center grand cathedral pipe rank (x=24..39)
    center_pipes = [(24, 14), (27, 10), (30, 6), (33, 6), (36, 10), (39, 14)]
    for idx_p, (px0, yt) in enumerate(center_pipes):
        draw_pipe(px0, yt, 34, idx_p in (1, 4))

    # Gothic woodwork cross-rail & carved skull crest over center pipes (y=21..25)
    c.rect(9, 22, 54, 24, wd[2])
    c.hline(9, 54, 22, wd[4])
    c.ellipse(31.5, 23, 3, 2.5, cr[4])
    c.px(30, 23, ink)
    c.px(33, 23, ink)

    # 3/4 Projecting keyboard console shelf (y=36..45)
    c.poly([(10, 36), (53, 36), (56, 43), (7, 43)], dw[3])
    c.hline(10, 53, 36, wd[4])
    # Sheet music stand in center (x=28..35, y=31..36)
    c.rect(28, 31, 35, 35, cr[4])
    c.hline(29, 34, 32, kr[2])
    c.hline(29, 33, 34, kr[2])
    # Double manual ivory & ebony keyboards (x=16..47, y=38..42)
    for ky in (38, 41):
        c.rect(16, ky, 47, ky + 1, cr[5])
        for kx in range(17, 47, 2):
            c.px(kx, ky, kr[1])
    # Flanking spectral candle sconces on console cheeks (x=11, 52)
    for sx in (11, 52):
        c.rect(sx, 35, sx + 1, 38, og[3])
        c.vline(sx, 32, 34, cr[4])

    # Lower organ cabinet, carved panels & foot pedalboard (x=8..55, y=44..58)
    c.rect(8, 44, 55, 58, dw[2])
    c.hline(8, 55, 44, dw[4])
    for pan_x in (11, 43):
        c.rect(pan_x, 46, pan_x + 9, 55, dw[1])
        c.frame(pan_x, 46, pan_x + 9, 55, wd[2])
    # Recessed pedalboard alcove in center bottom (x=23..40, y=47..58)
    c.rect(23, 47, 40, 58, kr[0])
    for ped_x in range(25, 39, 2):
        c.vline(ped_x, 53, 57, yl[3] if ped_x % 4 == 1 else wd[3])

    # Encrusted pale sea barnacles & trailing kelp on damp timber
    draw_barnacles(c, [(8, 54), (10, 56), (13, 35), (51, 53), (53, 55), (43, 21)])
    c.vline(9, 24, 31, ms[2])
    c.vline(53, 24, 33, ms[3])

    # Spectral mist plumes rising above central & side pipe tops (inside silhouette)
    for mx, my in ((15, 8), (31, 4), (32, 3), (48, 8)):
        c.ellipse(mx, my, 2, 1.5, tl[3])

    c.shadow_under(8, 55, 59, 60, kr[0])
    c.outline_silhouette(ink)

    # Post-outline eerie cyan spectral glow: pipe mist, skull eyes, candle flames!
    c.px(30, 23, fl[6])
    c.px(33, 23, fl[6])
    for sx in (11, 52):
        c.px(sx, 30, fl[6])
        c.px(sx, 31, wh[6])
    for gx, gy, gcol in (
        (31, 4, wh[6]),
        (32, 3, fl[6]),
        (30, 5, tl[5]),
        (33, 5, gl[6]),
        (14, 9, fl[6]),
        (15, 8, gl[6]),
        (47, 9, fl[6]),
        (48, 8, gl[6]),
        (27, 32, tl[5]),
        (36, 32, tl[5]),
    ):
        c.px_if_opaque(gx, gy, gcol)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-ghs-thr (2x3 = 32x48, Class B)
# Sinister dark-timber ghost-captain throne overgrown with pale barnacles, coral horns, and glowing eyes.
# ---------------------------------------------------------------------------
def make_ghs_thr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    rd = R["red"]
    pk = R["pink"]
    cr = R["cream"]
    yl = R["yellow"]
    ms = R["moss"]
    fl = R["foliage"]
    gl = R["glass"]

    # Branching crimson-pink staghorn coral horns sprouting from upper backrest (y=4..14)
    c.line(9, 13, 5, 7, rd[3])
    c.line(6, 9, 4, 10, pk[3])
    c.line(7, 8, 7, 5, pk[4])
    c.line(22, 13, 26, 7, rd[2])
    c.line(25, 9, 27, 10, rd[3])
    c.line(24, 8, 24, 5, pk[3])

    # Tall ship-stern carved dark-timber backrest (x=8..23, y=7..31)
    c.poly([(8, 11), (15.5, 6), (23, 11), (22, 31), (9, 31)], dw[2])
    c.vline(8, 11, 31, wd[3])
    c.vline(23, 11, 31, dw[1])
    # Tattered crimson velvet padded inner back panel (x=11..20, y=14..28)
    c.rect(11, 14, 20, 28, rd[1])
    c.rect(11, 14, 16, 26, rd[2])
    for ty in (16, 21, 26):
        c.px(13, ty, yl[3])
        c.px(18, ty, yl[2])

    # Grinning carved skull crest at apex of throne (x=13..18, y=6..12)
    c.ellipse(15.5, 9, 3, 2.6, cr[4])
    c.rect(14, 11, 17, 12, cr[3])

    # 3/4 Throne seat cushion & heavy timber apron (x=7..24, y=28..35)
    c.poly([(9, 28), (22, 28), (24, 33), (7, 33)], rd[2])
    c.hline(9, 21, 29, rd[3])
    c.rect(7, 34, 24, 37, dw[2])
    c.hline(7, 24, 34, wd[3])

    # Sweeping dark-oak armrests & front carved claw legs (x=6..9 and x=22..25, y=24..43)
    c.rect(6, 25, 9, 34, wd[3])
    c.hline(6, 9, 25, wd[4])
    c.rect(22, 25, 25, 34, dw[2])
    c.hline(22, 25, 25, wd[3])
    # Front & rear legs
    c.rect(6, 37, 9, 43, wd[2])
    c.rect(22, 37, 25, 43, dw[1])
    c.hline(9, 22, 40, dw[1])  # stretcher bar

    # Barnacle clusters & trailing sea-kelp
    draw_barnacles(c, [(8, 18), (22, 21), (7, 39), (23, 35)])
    c.vline(23, 14, 20, ms[2])
    c.vline(8, 28, 33, ms[3])

    c.shadow_under(6, 25, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan skull eyes & ghostly aura flecks
    c.px(14, 9, fl[6])
    c.px(17, 9, fl[6])
    c.px_if_opaque(15, 7, gl[6])
    c.px_if_opaque(7, 5, pk[5])
    c.px_if_opaque(24, 5, pk[4])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-ghs-lnt (2x3 = 32x48, Class B)
# Rusted iron ghost-ship deck lamp post radiating vivid spectral turquoise ghostly flame.
# ---------------------------------------------------------------------------
def make_ghs_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    br = R["brick"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    ms = R["moss"]
    wh = R["white"]

    # Bolted octagonal iron deck plinth at base (x=7..18, y=38..44)
    c.poly([(9, 38), (16, 38), (18, 41), (18, 44), (7, 44), (7, 41)], kr[2])
    c.hline(9, 16, 38, st[3])
    c.rect(10, 35, 15, 38, kr[3])
    draw_barnacles(c, [(8, 41), (15, 42)])

    # Fluted corroded iron vertical lamp post (x=11..14, y=8..35)
    c.rect(11, 8, 14, 35, kr[2])
    c.vline(11, 8, 35, st[3])
    c.vline(12, 12, 33, tl[2])  # verdigris corrosion streak
    c.rect(11, 20, 14, 22, br[2])  # rust collar
    # Post spire finial
    c.rect(12, 5, 13, 7, st[4])
    c.px(12, 4, tl[4])

    # Curved wrought-iron gaff arm extending right (x=14..24, y=8..14)
    c.hline(14, 23, 9, st[3])
    c.hline(14, 23, 10, kr[2])
    c.line(14, 15, 20, 10, kr[3])  # diagonal iron scroll brace
    c.vline(22, 10, 13, st[3])
    # Hanging sea-kelp strand on arm
    c.vline(17, 10, 16, ms[2])

    # Hanging hexagonal ghost-ship iron lantern cage (x=18..26, y=14..27)
    c.poly([(18, 16), (26, 16), (24, 14), (20, 14)], kr[3])
    c.hline(18, 26, 16, st[4])
    # Glowing spectral turquoise glass chamber
    c.rect(19, 17, 25, 24, tl[3])
    c.rect(20, 18, 24, 23, fl[5])
    # Iron cage ribs & pointed drip bottom
    c.vline(19, 17, 24, kr[2])
    c.vline(25, 17, 24, kr[1])
    c.vline(22, 17, 24, kr[2])
    c.hline(19, 25, 25, kr[2])
    c.hline(21, 23, 26, st[3])
    c.px(22, 27, kr[2])

    # Floating spectral flame wisps around lantern (drawn before outline)
    c.rect(26, 12, 27, 13, tl[4])
    c.rect(16, 21, 17, 22, tl[4])

    c.shadow_under(7, 19, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline vivid spectral turquoise flame & floating ghost sparks!
    c.rect(21, 19, 23, 22, gl[6])
    c.px(21, 20, wh[6])
    c.px(23, 19, fl[6])
    c.px(20, 18, tl[5])
    c.px(24, 23, fl[5])
    c.px_if_opaque(26, 12, gl[6])
    c.px_if_opaque(16, 21, fl[6])
    c.px_if_opaque(12, 4, gl[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-ghs-can (3x2 = 48x32, Class B)
# Barnacle-armored blackened ghost galleon cannon venting glowing cyan ectoplasmic muzzle smoke.
# ---------------------------------------------------------------------------
def make_ghs_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    ms = R["moss"]
    wh = R["white"]

    # Stepped waterlogged dark-oak naval gun carriage (x=15..41, y=15..26)
    c.poly([(16, 16), (34, 16), (39, 20), (39, 25), (16, 25)], dw[2])
    c.poly([(16, 16), (31, 16), (31, 19), (16, 19)], wd[3])
    c.hline(16, 39, 25, dw[1])
    # Iron carriage bolts & rear ringbolt
    for bx in (19, 25, 31, 36):
        c.px(bx, 21, st[4])
    c.rect(40, 22, 41, 24, st[3])

    # Heavy blackened-iron & verdigris ghost cannon barrel angled slightly up-left (x=10..41, y=8..17)
    c.poly([(11, 9), (38, 11), (38, 17), (11, 16)], kr[2])
    c.line(11, 10, 38, 12, st[3])  # sunlit top barrel ridge
    c.line(12, 11, 37, 13, tl[2])  # verdigris patina band
    # Flared muzzle ring at left (x=9..11, y=8..17) & cascabel breach ball at right (x=39..42)
    c.rect(9, 8, 11, 17, kr[3])
    c.vline(9, 8, 17, st[4])
    c.ellipse(40.5, 14, 2, 2, kr[3])
    c.px(40, 13, st[4])
    # Reinforcing barrel astragal bands + trunnion cap
    c.vline(20, 9, 16, st[3])
    c.vline(30, 10, 17, st[3])
    c.rect(23, 14, 26, 17, st[2])

    # Four stout wooden naval truck wheels (front pair visible: cx=19, 34, cy=25)
    for wx in (19, 34):
        c.ellipse(wx, 25.5, 3.3, 3.3, dw[3])
        c.ellipse(wx, 25.5, 2.2, 2.2, wd[4])
        c.rect(wx - 1, 25, wx, 26, st[3])

    # Barnacle armor & trailing kelp across barrel and carriage
    draw_barnacles(c, [(22, 9), (27, 11), (33, 12), (26, 22)])
    c.vline(15, 16, 22, ms[3])
    c.vline(28, 15, 20, ms[2])

    # Curling ectoplasmic muzzle smoke plume venting left (x=3..9, y=6..18)
    c.ellipse(7, 12.5, 2.5, 3.2, tl[3])
    c.ellipse(5, 10, 2.5, 2.5, tl[4])
    c.ellipse(4, 7, 2.0, 1.8, gl[4])

    c.shadow_under(15, 40, 28, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan bore & ectoplasmic muzzle smoke!
    c.vline(9, 11, 14, wh[6])
    c.vline(8, 10, 15, fl[6])
    c.px_if_opaque(6, 11, gl[6])
    c.px_if_opaque(5, 9, fl[6])
    c.px_if_opaque(4, 7, wh[6])
    c.px_if_opaque(7, 14, tl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-ghs-tbl (4x2 = 64x32, Class B)
# Cobweb-draped cursed ship dining table set with tarnished silver goblets and spectral turquoise candles.
# ---------------------------------------------------------------------------
def make_ghs_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ib = R["ibushi"]
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    wh = R["white"]

    # Turned mahogany table legs (rear & front pairs, y=19..28)
    for lx in (11, 50):
        c.rect(lx, 19, lx + 2, 26, dw[1])
    for fx in (7, 54):
        c.rect(fx, 20, fx + 3, 28, dw[3])
        c.vline(fx, 20, 28, wd[4])
    # Stretcher rail between legs
    c.hline(10, 53, 25, dw[2])

    # Cobwebs spun across under-table corners (x=10..20 and x=44..53, y=20..26)
    c.line(10, 20, 17, 25, cw[2])
    c.line(10, 23, 14, 20, cw[3])
    c.line(53, 20, 46, 25, cw[2])
    c.line(53, 23, 49, 20, cw[3])

    # 3/4 Long captain's dining tabletop (y=11..20) & carved front apron (y=20..22)
    c.poly([(9, 11), (54, 11), (58, 19), (5, 19)], dw[3])
    c.hline(9, 54, 11, wd[4])
    for py in (14, 17):
        c.hline(7, 56, py, dw[2])  # plank seams
    c.rect(6, 20, 57, 21, dw[2])

    # Tattered ghostly slate-teal table runner draped down center & overhanging ends
    c.poly([(12, 13), (51, 13), (53, 17), (10, 17)], ib[2])
    c.hline(12, 51, 14, tl[2])
    c.poly([(5, 17), (9, 15), (8, 23), (5, 22)], ib[2])
    c.poly([(55, 15), (58, 17), (58, 23), (56, 22)], ib[1])

    # Center tarnished silver platter with bleached fish skeleton (x=26..37, y=13..17)
    c.ellipse(31.5, 15, 5.5, 2.2, st[3])
    c.ellipse(31.5, 15, 4.2, 1.5, st[1])
    c.hline(28, 34, 15, cr[5])  # fish spine
    for rx_rib in (29, 31, 33):
        c.vline(rx_rib, 14, 16, cr[4])
    c.px(35, 15, cr[5])  # fish tail

    # Tarnished silver plates, goblets & spilled bottle
    for px_pl in (14, 22, 41, 49):
        c.ellipse(px_pl, 17, 2.2, 1.0, st[4])
    for gx_gb in (19, 39, 46):
        c.vline(gx_gb, 12, 15, st[4])
        c.hline(gx_gb - 1, gx_gb + 1, 12, st[5])
        c.px(gx_gb, 13, tl[3])
    # Spilled dark sea-green wine bottle on left (x=10..13, y=13..15)
    c.rect(10, 13, 13, 14, fl[2])
    c.px(14, 14, fl[4])

    # Twin 3-branch silver candelabras burning spectral turquoise flames (cx=17 and cx=44)
    for cx_cd in (17, 44):
        c.hline(cx_cd - 1, cx_cd + 1, 14, st[4])
        c.vline(cx_cd, 8, 14, st[4])
        c.hline(cx_cd - 2, cx_cd + 2, 10, st[3])
        for candle_x in (cx_cd - 2, cx_cd, cx_cd + 2):
            c.vline(candle_x, 7, 9, cr[5])
            c.vline(candle_x, 5, 6, tl[4])

    c.shadow_under(7, 56, 28, 29, R["kuro"][0])
    c.outline_silhouette(ink)

    # Post-outline glowing spectral turquoise candle flames & silver glints!
    for cx_cd in (17, 44):
        for candle_x in (cx_cd - 2, cx_cd, cx_cd + 2):
            c.px(candle_x, 5, fl[6])
            c.px(candle_x, 6, wh[6] if candle_x == cx_cd else gl[6])
    c.px_if_opaque(29, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-ghs-flg (2x4 = 32x64, Class C)
# Splintered black-wood ghost mast flying a glowing-eyed ragged spectral pirate banner.
# ---------------------------------------------------------------------------
def make_ghs_flg() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kr = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    nv = R["navy"]
    st = R["steel"]
    cr = R["cream"]
    ms = R["moss"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]

    # Wrecked deck mast collar, iron chain & barnacles at base (x=5..15, y=53..60)
    c.ellipse(10, 57.5, 5.5, 2.5, dw[2])
    c.rect(7, 52, 13, 57, dw[3])
    c.hline(7, 13, 53, st[3])  # iron mast band
    draw_barnacles(c, [(6, 57), (12, 58)])

    # Tall splintered black-timber mast pole (x=8..12, y=4..54)
    c.rect(8, 7, 12, 54, kr[2])
    c.vline(8, 8, 54, dw[3])
    c.vline(9, 8, 54, kr[3])
    # Jagged snapped splinter spikes at mast top (y=3..7)
    c.vline(9, 3, 7, dw[4])
    c.vline(11, 5, 7, kr[3])
    # Horizontal yardarm cross-spar near top (x=4..28, y=11..13)
    c.rect(4, 11, 28, 12, dw[3])
    c.hline(4, 28, 11, wd[4])
    # Frayed rigging line & hanging seaweed
    c.line(8, 13, 5, 34, R["straw"][2])
    c.vline(5, 13, 19, ms[2])
    c.vline(26, 13, 18, ms[3])

    # Billowing ragged spectral pirate Jolly Roger banner hanging from yardarm (x=12..27, y=13..45)
    c.poly([(12, 13), (27, 13), (28, 28), (26, 43), (22, 38), (19, 45), (15, 39), (12, 43)], nv[0])
    c.poly([(13, 14), (25, 14), (26, 27), (19, 37), (13, 36)], nv[1])
    # Tattered hole punched through lower banner
    c.rect(22, 31, 23, 33, None)
    # Spectral teal edge tatters at bottom tips
    c.vline(19, 41, 45, tl[2])
    c.vline(26, 39, 43, tl[2])

    # Bleached Skull & Crossed Cutlasses emblem on banner (x=15..24, y=18..30)
    c.line(15, 29, 24, 20, cr[3])
    c.line(15, 20, 24, 29, cr[3])
    c.ellipse(19.5, 23, 3.2, 2.8, cr[5])
    c.rect(18, 25, 21, 26, cr[4])

    c.shadow_under(5, 16, 60, 61, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan skull eyes on banner & trailing ghost wisps!
    c.px(18, 23, fl[6])
    c.px(21, 23, fl[6])
    c.px_if_opaque(19, 44, fl[5])
    c.px_if_opaque(26, 42, gl[6])
    c.px_if_opaque(13, 42, tl[4])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-ghs-bel (2x3 = 32x48, Class B)
# Cracked verdigris-patina bronze ghost ship bell wrapped in seaweed and faint cyan mist.
# ---------------------------------------------------------------------------
def make_ghs_bel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    tl = R["teal"]
    yl = R["yellow"]
    ms = R["moss"]
    fl = R["foliage"]
    gl = R["glass"]

    # Stepped timber deck belfry base (x=4..27, y=38..44)
    c.poly([(6, 38), (25, 38), (27, 41), (27, 44), (4, 44), (4, 41)], dw[2])
    c.hline(6, 25, 38, wd[3])
    draw_barnacles(c, [(6, 42), (23, 41)])

    # Twin heavy dark-oak belfry posts & peaked roof crossbeam (x=5..26, y=5..38)
    c.rect(6, 9, 9, 38, dw[3])
    c.vline(6, 9, 38, wd[4])
    c.rect(22, 9, 25, 38, dw[2])
    c.vline(22, 9, 38, wd[3])
    # Peaked belfry header beam with iron corner plates
    c.poly([(4, 9), (15.5, 5), (27, 9), (27, 11), (4, 11)], dw[3])
    c.line(4, 9, 15, 5, wd[4])
    c.rect(6, 10, 9, 12, st[2])
    c.rect(22, 10, 25, 12, st[2])

    # Rusted iron shackle chain suspending bell (x=14..17, y=11..15)
    c.vline(15, 11, 15, st[3])
    c.vline(16, 11, 15, kr[2])

    # Large flared verdigris-bronze ship's bell (x=10..21, y=15..30)
    c.rect(13, 15, 18, 17, yl[2])  # bronze crown
    c.poly([(12, 17), (19, 17), (20, 26), (22, 29), (9, 29), (11, 26)], tl[2])
    # Sunlit left verdigris & tarnished brass sheen
    c.poly([(12, 17), (15, 17), (14, 29), (9, 29), (11, 26)], tl[3])
    c.vline(12, 18, 26, yl[3])
    c.hline(9, 22, 29, yl[3])  # bronze rim lip
    c.hline(10, 21, 30, kr[1])
    # Iron clapper ball & pull-chain dangling below mouth
    c.rect(15, 30, 16, 32, st[4])
    c.vline(15, 33, 36, st[2])

    # Jagged curse crack splitting up bell body (x=16..18, y=20..29)
    c.line(17, 29, 16, 25, ink)
    c.line(16, 25, 18, 21, ink)

    # Wrapping dark seaweed & drifting cyan mist curls around bell mouth
    c.line(7, 15, 13, 18, ms[2])
    c.vline(23, 13, 24, fl[2])
    c.ellipse(11, 33, 2, 1.2, tl[3])
    c.ellipse(20, 32, 2, 1.2, tl[3])

    c.shadow_under(5, 26, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline eerie cyan glow leaking from bell crack & mist wisps!
    c.px(16, 26, fl[6])
    c.px(17, 23, gl[6])
    c.px_if_opaque(11, 33, fl[5])
    c.px_if_opaque(20, 32, gl[6])
    c.px_if_opaque(13, 20, tl[4])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-ghs-mir (2x3 = 32x48, Class B, hang=true)
# Tarnished gold-framed ghost captain cabin mirror swirling with eerie luminous cyan spectral ripples.
# ---------------------------------------------------------------------------
def make_ghs_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48 (wall-mounted hang=true: NO ground drop shadow)
    ink = R["ink"][0]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    nv = R["navy"]
    cr = R["cream"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Baroque arched tarnished-gold mirror frame (x=5..26, y=4..42)
    c.ellipse(15.5, 13, 9.5, 8.0, og[2])
    c.rect(6, 13, 25, 40, og[2])
    # Sunlit left-top gilt molding + verdigris tarnish pockets
    c.ellipse(15.0, 12.5, 8.8, 7.2, yl[3])
    c.rect(7, 13, 24, 39, yl[3])
    c.vline(24, 13, 39, yl[1])
    c.hline(7, 24, 40, yl[1])
    for vx, vy in ((7, 22), (24, 17), (23, 34), (8, 38)):
        c.rect(vx, vy, vx + 1, vy + 1, tl[2])  # verdigris tarnish

    # Ornate skull-and-scroll crest crowning top of mirror (x=11..20, y=3..8)
    c.poly([(10, 7), (15.5, 3), (21, 7)], og[3])
    c.ellipse(15.5, 5.5, 2.2, 2.0, cr[4])
    # Bottom anchor/scroll apron bracket (x=11..20, y=40..43)
    c.poly([(11, 40), (20, 40), (17, 43), (14, 43)], og[2])
    c.hline(13, 18, 41, yl[4])

    # Deep haunted dark glass mirror surface (x=9..22, y=10..37)
    c.ellipse(15.5, 14, 6.2, 4.8, nv[0])
    c.rect(9, 14, 22, 37, nv[0])
    c.rect(10, 14, 21, 36, gl[1])

    # Swirling concentric spectral cyan vortex inside glass
    c.ellipse_ring(15.5, 23, 5.0, 8.0, gl[3], 48)
    c.ellipse_ring(15.5, 23, 3.3, 5.2, tl[3], 36)
    c.ellipse(15.5, 23, 1.8, 2.8, tl[4])

    # Faint cobweb across upper-right frame corner
    c.line(20, 9, 25, 14, cw[3])
    c.line(22, 8, 25, 11, cw[4])

    c.outline_silhouette(ink)

    # Post-outline luminous swirling cyan spectral ripples & skull crest eyes!
    c.px(14, 5, fl[6])
    c.px(17, 5, fl[6])
    c.vline(15, 21, 25, wh[6])
    c.vline(16, 22, 24, gl[6])
    for rx, ry, rcol in (
        (13, 18, fl[5]),
        (18, 19, gl[5]),
        (12, 24, gl[6]),
        (19, 23, fl[6]),
        (14, 29, tl[5]),
        (17, 28, gl[5]),
        (11, 13, gl[5]),
        (12, 12, wh[6]),
    ):
        c.px_if_opaque(rx, ry, rcol)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-ghs-hrg (2x2 = 32x32, Class B)
# Ornate dark-iron and bone nautical hourglass pouring glowing spectral turquoise sand.
# ---------------------------------------------------------------------------
def make_ghs_hrg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    cr = R["cream"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]

    # Bottom hexagonal dark-iron & brass base plate (x=7..24, y=25..28)
    c.poly([(9, 25), (22, 25), (24, 27), (22, 28), (9, 28), (7, 27)], kr[2])
    c.hline(9, 22, 25, st[4])
    c.hline(8, 23, 27, yl[2])

    # Upper & lower blown-glass bulbs (x=10..21, y=7..24)
    # Upper bulb
    c.poly([(10, 7), (21, 7), (20, 12), (17, 15), (14, 15), (11, 12)], gl[2])
    # Lower bulb
    c.poly([(14, 16), (17, 16), (20, 19), (21, 24), (10, 24), (11, 19)], gl[2])

    # Spectral turquoise sand remaining in upper bulb (y=11..14) + conical mound in lower bulb (y=21..24)
    c.poly([(12, 11), (19, 11), (17, 14), (14, 14)], tl[4])
    c.poly([(15, 20), (16, 20), (20, 24), (11, 24)], tl[4])
    # Brass central pinch collar (x=13..18, y=15..16)
    c.rect(13, 15, 18, 16, yl[3])

    # Carved bleached bone side pillars framing glass bulbs (x=8, 23, y=7..25)
    for bx in (8, 23):
        c.vline(bx, 7, 25, cr[4] if bx == 8 else cr[3])
        c.px(bx, 7, cr[5])
        c.px(bx, 16, yl[3])
        c.px(bx, 24, cr[5])

    # Top hexagonal dark-iron & brass crown plate + tiny skull finial (x=7..24, y=3..7)
    c.poly([(9, 5), (22, 5), (24, 6), (22, 7), (9, 7), (7, 6)], kr[3])
    c.hline(9, 22, 5, st[4])
    c.rect(14, 3, 17, 5, cr[4])
    c.px(14, 4, ink)
    c.px(17, 4, ink)

    c.shadow_under(7, 24, 29, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing spectral turquoise falling sand stream & glass speculars!
    c.vline(15, 17, 21, wh[6])
    c.vline(16, 17, 22, fl[6])
    c.hline(13, 18, 12, fl[6])
    c.hline(13, 18, 23, fl[6])
    c.px(15, 22, wh[6])
    c.vline(11, 8, 11, gl[6])
    c.vline(11, 20, 22, gl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-ghs-mst (3x2 = 48x32, Class B, decal=true)
# Flat glowing cyan spectral compass-sigil mist patch creeping across dark ship deck planks.
# ---------------------------------------------------------------------------
def make_ghs_mst() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat deck curse decal=true: NO vertical extrusion, NO hard box)
    dw = R["darkwood"]
    kr = R["kuro"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]

    # Creeping multi-lobed ectoplasmic mist patch over dark ship deck planks
    mist_lobes = [
        (24, 16, 17.5, 10.2),
        (13, 15, 8.5, 6.0),
        (35, 17, 8.5, 5.8),
        (23, 9, 9.0, 4.5),
        (25, 23, 9.5, 4.5),
    ]
    for cx, cy, rx, ry in mist_lobes:
        c.ellipse(cx, cy, rx, ry, kr[1])
    for cx, cy, rx, ry in mist_lobes:
        c.ellipse(cx, cy, max(1.5, rx - 1.5), max(1.2, ry - 1.2), gl[1])

    # Subtle weathered horizontal ship deck plank seams visible beneath translucent mist
    for py in (10, 16, 22):
        for px0 in range(7, 41):
            if c.get_alpha(px0, py) == 255:
                c.px(px0, py, dw[1])

    # Outer & inner spectral compass-rose curse rings (cx=24, cy=16)
    c.ellipse_ring(24, 16, 13.0, 7.8, tl[2], 64)
    c.ellipse_ring(24, 16, 9.5, 5.6, tl[3], 48)
    c.ellipse_ring(24, 16, 4.5, 2.8, fl[4], 32)

    # Diagonal NW/NE/SW/SE compass rays
    c.line(16, 11, 32, 21, tl[3])
    c.line(16, 21, 32, 11, tl[3])

    # Cardinal N/S/E/W glowing spectral compass daggers
    c.hline(9, 39, 16, fl[5])
    c.vline(24, 6, 26, fl[5])
    c.hline(13, 35, 15, tl[4])
    c.vline(23, 8, 24, tl[4])

    # Central blazing spectral eye/star & drifting outer mist motes
    c.rect(23, 15, 25, 17, gl[6])
    c.px(24, 16, wh[6])
    for mx, my, mcol in (
        (24, 6, wh[6]),
        (24, 26, wh[6]),
        (9, 16, gl[6]),
        (39, 16, gl[6]),
        (6, 13, tl[4]),
        (42, 19, tl[4]),
        (14, 24, fl[5]),
        (34, 9, fl[5]),
    ):
        c.px(mx, my, mcol)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-ghs-org", 4, 4, "Class C", make_ghs_org),
    ("pi-w02-ghs-thr", 2, 3, "Class B", make_ghs_thr),
    ("pi-w02-ghs-lnt", 2, 3, "Class B", make_ghs_lnt),
    ("pi-w02-ghs-can", 3, 2, "Class B", make_ghs_can),
    ("pi-w02-ghs-tbl", 4, 2, "Class B", make_ghs_tbl),
    ("pi-w02-ghs-flg", 2, 4, "Class C", make_ghs_flg),
    ("pi-w02-ghs-bel", 2, 3, "Class B", make_ghs_bel),
    ("pi-w02-ghs-mir", 2, 3, "Class B (hang)", make_ghs_mir),
    ("pi-w02-ghs-hrg", 2, 2, "Class B", make_ghs_hrg),
    ("pi-w02-ghs-mst", 3, 2, "Class B (decal)", make_ghs_mst),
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
    cell_w, cell_h = 336, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Pirate Isles Lagoon/Wreck/Jungle - Batch pi02_b07 Ghost Ship & Haunted Cabin (4x QA | pirate-isles.json)",
        fill=(235, 242, 250, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(65, 84, 106, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 88, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 88, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 120, 146, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(104, 130, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 204, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
