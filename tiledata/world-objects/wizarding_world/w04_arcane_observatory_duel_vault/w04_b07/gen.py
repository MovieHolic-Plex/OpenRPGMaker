#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b07.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b07
Title: 마법 생물 사육장·부엉이 탑·신비한 알·우리·먹이통 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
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
                self.px_if_empty(x, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w04-cre-nst (3x2 = 48x32, Class B)
# Warm stone-and-straw magical creature nest cradling two speckled glowing crimson dragon eggs.
# ---------------------------------------------------------------------------
def make_cre_nst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stn = R["stone"]
    st = R["straw"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]

    # Outer fitted cobble hearth ring (3/4 oval basin x=5..42, y=13..28)
    c.ellipse(23.5, 22.0, 18.5, 6.2, stn[2])
    c.ellipse(23.5, 20.5, 18.0, 5.8, stn[3])
    # Individual rounded hearth boulders around front & sides
    stones = [
        (8, 21, 3.5, 2.5), (14, 24, 4.0, 2.5), (23, 25, 4.5, 2.5),
        (32, 24, 4.0, 2.5), (39, 21, 3.5, 2.5), (10, 17, 3.5, 2.0), (37, 17, 3.5, 2.0),
    ]
    for sx, sy, rx, ry in stones:
        c.ellipse(sx, sy, rx, ry, stn[3])
        c.ellipse(sx - 0.8, sy - 0.6, rx - 1.2, ry - 0.8, stn[5])

    # Glowing charcoal & golden straw nest bowl inside stone ring
    c.ellipse(23.5, 19.0, 14.0, 4.5, mp[1])
    c.ellipse(23.5, 18.5, 12.8, 3.8, st[2])
    for wx in range(12, 36, 3):
        c.line(wx, 18, wx + 2, 20, st[4])
        c.px(wx + 1, 21, og[4])  # Warm ember glow peeking through straw

    # Helper to draw a speckled crimson-and-gold dragon egg
    def draw_dragon_egg(cx: int, cy: int, rx: float, ry: float) -> None:
        c.ellipse(cx, cy, rx, ry, mp[2])
        c.ellipse(cx - 0.8, cy - 0.8, rx - 0.8, ry - 0.8, rd[2])
        c.ellipse(cx - 1.4, cy - 1.5, rx - 2.0, ry - 2.0, rd[3])
        # Tapered upper egg crown
        c.ellipse(cx - 0.3, cy - ry + 2.2, rx * 0.62, 2.2, rd[3])
        c.px(cx - 1, int(cy - ry + 1), rd[4])

    # Two dragon eggs nestled side-by-side (left taller, right slightly tilted forward)
    draw_dragon_egg(19, 14, 4.8, 6.2)
    draw_dragon_egg(29, 15, 4.5, 5.8)

    # Overlapping front straw wisps cradling bottom of eggs
    for sx in (15, 18, 21, 24, 27, 31):
        c.line(sx, 20, sx + 2, 18, st[4])
        c.px(sx + 1, 19, st[5])

    c.shadow_ellipse(24.5, 27.5, 19.0, 3.0, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing molten flame speckles & veins on dragon eggs + hearth embers
    for gx, gy, col in (
        (17, 11, yl[5]), (18, 12, og[5]), (20, 14, og[4]), (16, 15, yl[4]), (19, 16, og[5]),
        (27, 12, yl[5]), (28, 13, og[5]), (30, 15, og[4]), (27, 16, yl[4]),
        (23, 20, og[5]), (16, 20, og[4]), (31, 20, og[4]),
    ):
        c.px_if_opaque(gx, gy, col)
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-cre-owl (3x3 = 48x48, Class B)
# Tall multi-level carved timber owlery roost tree occupied by snowy and tawny messenger owls.
# ---------------------------------------------------------------------------
def make_cre_owl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stn = R["stone"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]

    # Carved octagonal stone & crossed-timber roost base (x=11..36, y=38..44)
    c.poly([(14, 38), (33, 38), (36, 41), (11, 41)], stn[4])
    c.rect(11, 42, 36, 44, stn[2])
    c.hline(14, 33, 38, stn[5])
    # Tiny fallen white & tan feathers on base
    c.hline(15, 17, 40, wh[5])
    c.hline(30, 32, 40, cd[5])

    # Central carved oak roost trunk column (x=22..25, y=7..39)
    c.rect(22, 7, 25, 39, wd[3])
    c.vline(22, 7, 39, cd[4])
    c.vline(25, 7, 39, dw[2])
    # Top gabled mini-birdhouse cap on central post (x=19..28, y=3..8)
    c.poly([(23.5, 3), (29, 7), (18, 7)], wd[4])
    c.hline(19, 28, 7, cd[5])

    # Three staggered horizontal perch branches + diagonal wooden braces
    # 1) Upper-left perch (x=8..21, y=16..17)
    c.rect(8, 16, 21, 17, wd[4])
    c.hline(8, 21, 16, cd[5])
    c.line(16, 18, 21, 22, wd[2])
    # 2) Mid-right perch (x=26..39, y=23..24)
    c.rect(26, 23, 39, 24, wd[4])
    c.hline(26, 39, 23, cd[5])
    c.line(31, 25, 26, 29, wd[2])
    # 3) Lower-left perch with brass water/treat cup (x=10..21, y=30..31)
    c.rect(10, 30, 21, 31, wd[4])
    c.hline(10, 21, 30, cd[5])
    c.rect(11, 28, 14, 29, yl[3])  # Brass feed cup

    # Snowy White Messenger Owl perched on upper-left branch (cx=14, y=8..16)
    c.ellipse(14.0, 12.5, 3.2, 3.8, wh[4])
    c.ellipse(13.5, 12.0, 2.5, 3.0, wh[6])
    c.ellipse(14.0, 9.2, 2.6, 2.2, wh[5])  # Head
    c.px(13, 9, yl[4])  # Left amber eye
    c.px(15, 9, yl[4])  # Right amber eye
    c.px(14, 10, dw[1])  # Tiny dark beak
    c.px(12, 12, stn[3])  # Flecked wing feather
    c.px(16, 13, stn[3])
    # Tied parchment letter with crimson wax seal held at feet!
    c.rect(15, 15, 18, 16, cr[5])
    c.px(16, 15, rd[3])

    # Tawny Brown Barn Owl perched on mid-right branch (cx=33, y=15..23)
    c.ellipse(33.0, 19.5, 3.2, 3.8, cd[3])
    c.ellipse(32.5, 19.5, 2.2, 2.8, cr[4])  # Pale heart breast
    c.ellipse(33.0, 16.2, 2.6, 2.2, cd[4])
    c.px(31, 15, cd[5])  # Ear tufts
    c.px(35, 15, cd[3])
    c.px(32, 16, yl[5])
    c.px(34, 16, yl[5])
    c.px(33, 17, yl[3])

    # Small sleeping grey scops owlet on lower-left perch (cx=17, y=25..29)
    c.ellipse(17.0, 27.5, 2.2, 2.5, stn[4])
    c.ellipse(17.0, 25.8, 1.8, 1.5, stn[5])
    c.px(17, 26, yl[4])

    c.shadow_under(11, 37, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline bright owl eye gleams
    c.px_if_opaque(13, 9, yl[5])
    c.px_if_opaque(32, 16, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-cre-cag (2x3 = 32x48, Class B)
# Ornate domed gilded-brass magical menagerie cage housing glowing tiny blue pixies.
# ---------------------------------------------------------------------------
def make_cre_cag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    nv = R["navy"]
    gls = R["glass"]
    wh = R["white"]

    # Turned walnut pedestal base & column (x=8..23, y=31..44)
    c.poly([(10, 40), (21, 40), (23, 43), (8, 43)], wd[3])
    c.hline(10, 21, 40, cd[4])
    c.hline(8, 23, 44, dw[1])
    c.rect(14, 31, 17, 40, wd[3])
    c.vline(14, 31, 40, cd[5])
    c.hline(13, 18, 35, yl[3])  # Brass collar ring on stem

    # Gilded brass cage tray pan (x=6..25, y=27..31)
    c.poly([(8, 27), (23, 27), (25, 30), (6, 30)], yl[3])
    c.hline(6, 25, 30, yl[4])
    c.hline(7, 24, 31, og[2])

    # Dark starry cage interior backdrop so glowing pixies & golden bars pop crisply
    c.ellipse(15.5, 15.0, 8.5, 7.5, nv[0])
    c.rect(7, 15, 24, 27, nv[0])

    # Three glowing tiny azure Cornish Pixies darting inside cage!
    pixies = [(12, 14), (19, 18), (14, 23)]
    for px0, py0 in pixies:
        # Translucent-feel bright ice-blue fairy wings
        c.px(px0 - 2, py0 - 1, gls[5])
        c.px(px0 + 2, py0 - 1, gls[5])
        c.px(px0 - 1, py0 - 1, wh[5])
        c.px(px0 + 1, py0 - 1, wh[5])
        # Electric blue pixie body
        c.vline(px0, py0, py0 + 1, gls[4])

    # Domed gilded-brass cage bars & filigree bands (y=6..27)
    c.ellipse_ring(15.5, 15.0, 9.0, 8.5, yl[3], 56)
    for bx in (7, 10, 13, 18, 21, 24):
        y_arch = 15 - int(round(math.sqrt(max(0.0, 1.0 - ((bx - 15.5) / 9.2) ** 2)) * 8.0))
        c.vline(bx, max(7, y_arch), 27, yl[3] if bx <= 16 else og[3])
    # Mid horizontal filigree brass hoop
    c.hline(6, 25, 17, yl[4])
    c.hline(7, 24, 27, yl[4])
    # Top brass hanging ring finial (y=2..6)
    c.ellipse_ring(15.5, 4.5, 2.0, 2.0, yl[4], 20)

    c.shadow_under(8, 24, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan pixie cores & golden dome glints
    for px0, py0 in pixies:
        c.px_if_opaque(px0, py0, gls[6])
        c.px_if_opaque(px0 - 1, py0 - 1, wh[6])
    c.px_if_opaque(10, 9, wh[6])
    c.px_if_opaque(11, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-cre-tgh (3x2 = 48x32, Class B)
# Heavy carved stone magical-beast paddock trough brimming with fresh hay and golden fruit.
# ---------------------------------------------------------------------------
def make_cre_tgh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stn = R["stone"]
    flg = R["flagstone"]
    st = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gn = R["green"]
    stl = R["steel"]

    # 3/4 Carved stone trough rim top plane (x=4..43, y=10..18)
    c.poly([(7, 10), (40, 10), (43, 18), (4, 18)], stn[5])
    c.hline(7, 40, 10, stn[6])
    # Recessed trough interior cavity filled with golden hay/straw (x=8..39, y=11..16)
    c.poly([(9, 11), (38, 11), (40, 16), (7, 16)], st[2])
    for hx in range(9, 39, 2):
        c.line(hx, 15, hx + 1, 11, st[4] if hx % 4 == 1 else st[3])
        if hx % 6 == 3:
            c.px(hx, 10, st[5])  # Hay wisps poking over back rim

    # Gleaming Golden Apples & Ruby Paddock Berries nestled on the hay!
    apples = [(13, 13, yl), (18, 14, og), (25, 12, yl), (31, 14, yl), (36, 13, rd)]
    for ax, ay, ar in apples:
        c.ellipse(ax, ay, 2.2, 1.9, ar[3])
        c.px(ax - 1, ay - 1, ar[5])
        c.px(ax, ay - 2, gn[4])  # Tiny green leaf

    # Front stone rim lip + chiselled masonry front face & block feet (y=18..28)
    c.hline(4, 43, 18, stn[6])
    c.rect(5, 19, 42, 26, stn[3])
    c.hline(5, 42, 26, stn[1])
    # Recessed carved rune panel & moss touches on front stone wall
    c.rect(12, 21, 35, 24, flg[2])
    c.frame(12, 21, 35, 24, stn[4])
    for rx in (16, 23, 30):
        c.vline(rx, 22, 23, R["teal"][4])
    # Heavy corner stone block feet + iron tether ring on left
    c.rect(5, 26, 11, 28, stn[2])
    c.rect(36, 26, 42, 28, stn[2])
    c.ellipse_ring(8.0, 22.5, 1.8, 1.8, stl[4], 16)
    c.px(6, 25, R["moss"][3])
    c.px(40, 25, R["moss"][2])

    c.shadow_under(5, 43, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Golden apple & ward-rune glints
    c.px_if_opaque(12, 12, R["white"][6])
    c.px_if_opaque(24, 11, R["white"][6])
    c.px_if_opaque(23, 22, R["glass"][6])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-cre-trk (2x2 = 32x32, Class B)
# Weathered brass-buckled leather magizoologist expedition trunk cracked slightly with warm glow.
# ---------------------------------------------------------------------------
def make_cre_trk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]

    # Slightly propped-open 3/4 leather trunk lid (top plane y=6..13, lid front rim y=14..15)
    c.poly([(6, 6), (25, 6), (28, 13), (3, 13)], wd[4])
    c.hline(6, 25, 6, cd[5])
    c.rect(3, 13, 28, 14, wd[3])
    # Twin leather straps & brass corner caps across lid top
    for sx in (8, 22):
        c.line(sx + 1, 6, sx, 14, dw[2])
    for cx0, cy0 in ((6, 6), (24, 6), (3, 13), (27, 13)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, yl[3])
    # Weathered travel stickers on lid top (teal & crimson diamond patches)
    c.rect(12, 8, 14, 9, tl[4])
    c.rect(17, 10, 19, 11, rd[4])

    # Magical glowing habitat gap between cracked lid & trunk body (y=15..16)!
    c.rect(4, 15, 27, 16, og[3])
    c.hline(7, 24, 15, yl[4])
    # Tiny leafy vine & curious golden eye peeking from inside trunk seam
    c.px(10, 16, R["green"][4])
    c.px(11, 15, R["green"][5])

    # Lower trunk front & 3/4 side/front body (y=17..27)
    c.rect(3, 17, 28, 27, wd[3])
    c.hline(3, 28, 17, cd[4])
    c.hline(3, 28, 27, dw[1])
    # Brass corner reinforcements & twin buckled straps
    for bx in (3, 27):
        c.rect(bx, 25, bx + 1, 27, yl[3])
    for sx in (8, 22):
        c.vline(sx, 17, 27, dw[2])
        c.rect(sx - 1, 20, sx + 1, 22, yl[3])
    # Center ornate magizoologist brass clasp dial
    c.rect(14, 18, 17, 22, yl[4])
    c.px(15, 20, tl[4])

    c.shadow_under(3, 29, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline radiant warm sanctuary light spilling from the cracked seam!
    for gx in range(9, 23, 2):
        c.px_if_opaque(gx, 15, R["white"][6] if gx in (13, 15, 17) else yl[5])
    c.px_if_opaque(15, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-cre-fnc (3x2 = 48x32, Class B)
# Sturdy timber magical paddock fence anchored by rune-carved boundary stone posts.
# ---------------------------------------------------------------------------
def make_cre_fnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stn = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    gls = R["glass"]

    # Twin heavy horizontal rough-hewn timber rails spanning between the 3 stone posts
    for ry in (13, 21):
        c.rect(8, ry, 39, ry + 3, wd[3])
        c.hline(8, 39, ry, cd[5])
        c.hline(8, 39, ry + 3, dw[2])
        # Bark grain & iron strap collars where timber meets stone
        for ix in (10, 20, 27, 37):
            c.vline(ix, ry, ry + 3, stl[2])

    # Three rune-carved boundary stone obelisk posts (left x=4..9, center x=21..26, right x=38..43)
    for px0 in (4, 21, 38):
        # 3/4 Bevelled pyramid stone cap (y=6..9)
        c.poly([(px0 + 1, 6), (px0 + 4, 6), (px0 + 5, 9), (px0, 9)], stn[5])
        c.hline(px0 + 1, px0 + 4, 6, stn[6])
        # Tapered stone pillar body (y=10..27) + wider plinth base (y=26..28)
        c.rect(px0, 10, px0 + 5, 26, stn[3])
        c.vline(px0, 10, 26, stn[5])
        c.vline(px0 + 5, 10, 26, stn[1])
        c.rect(px0 - 1, 26, px0 + 6, 28, stn[2])
        c.hline(px0 - 1, px0 + 6, 26, stn[4])
        # Moss touch at base
        c.px(px0 + 1, 27, R["moss"][3])
        # Carved ward rune channel in center of stone post (y=14..19)
        c.vline(px0 + 2, 14, 19, gls[4])
        c.px(px0 + 3, 15, gls[4])
        c.px(px0 + 3, 18, gls[4])

    c.shadow_under(3, 44, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan ward runes on each boundary stone post
    for px0 in (4, 21, 38):
        c.px_if_opaque(px0 + 2, 15, gls[6])
        c.px_if_opaque(px0 + 2, 17, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-cre-bth (2x3 = 32x48, Class B)
# Gilded carved wooden phoenix perch stand accented with glowing amber-red feathers and ash bowl.
# ---------------------------------------------------------------------------
def make_cre_bth() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    stn = R["stone"]
    wh = R["white"]

    # Gilded mahogany circular plinth & shallow brass ash-catching bowl at bottom (y=34..44)
    c.poly([(9, 40), (22, 40), (24, 43), (7, 43)], wd[3])
    c.hline(7, 24, 43, yl[3])
    # Brass ash basin (cx=15.5, cy=37) holding soft silver-grey rebirth ash & warm ember
    c.ellipse(15.5, 38.0, 6.8, 2.6, og[3])
    c.ellipse(15.5, 37.2, 6.2, 2.2, yl[4])
    c.ellipse(15.5, 37.0, 4.8, 1.5, stn[4])
    c.hline(14, 17, 37, stn[5])

    # Slender gilded carved column rising from ash bowl (x=15..16, y=13..36)
    c.vline(15, 13, 36, yl[4])
    c.vline(16, 13, 36, og[3])
    for ky in (19, 27, 33):
        c.hline(14, 17, ky, yl[3])
        c.px(14, ky, wh[5])  # Pearl accent

    # Ornate winged golden sun-arch T-perch bar (x=5..26, y=9..13)
    c.line(8, 15, 14, 12, yl[3])
    c.line(23, 15, 17, 12, og[3])
    c.hline(5, 26, 11, yl[4])
    c.hline(6, 25, 12, cd[4])
    c.px(4, 10, yl[5])
    c.px(27, 10, yl[4])
    # Sunburst medallion & pearl drops at perch crown (y=6..10)
    c.ellipse(15.5, 8.5, 2.5, 2.5, yl[4])
    c.px(8, 14, wh[6])
    c.px(23, 14, wh[5])

    # Radiant trailing Phoenix Tail Feathers draped over right & center-left of perch (y=11..28)!
    # Long glowing crimson-amber-gold plumage cascades
    feather_strands = [
        (18, 12, 21, 26, rd[3], og[4]),
        (20, 12, 23, 24, og[4], yl[4]),
        (19, 12, 19, 27, rd[4], yl[5]),
        (11, 13, 10, 19, og[4], yl[4]),
    ]
    for x0, y0, x1, y1, c_base, c_tip in feather_strands:
        c.line(x0, y0, x1, y1, c_base)
        c.px(x1, y1, c_tip)
        c.px((x0 + x1) // 2, (y0 + y1) // 2, og[5])

    c.shadow_under(7, 25, 44, 45, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing phoenix feather tips, sunburst & ash-bowl ember!
    c.px_if_opaque(15, 8, wh[6])
    c.px_if_opaque(19, 26, yl[5])
    c.px_if_opaque(21, 25, og[5])
    c.px_if_opaque(22, 21, yl[5])
    c.px_if_opaque(16, 37, og[5])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-cre-crt (3x2 = 48x32, Class B)
# Wooden creature-keeper garden cart carrying meat buckets, grooming brushes, and healing vials.
# ---------------------------------------------------------------------------
def make_cre_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    rd = R["red"]
    cr = R["cream"]
    gn = R["green"]
    gls = R["glass"]
    yl = R["yellow"]

    # Rear wheel rim peeking behind cart bed
    c.ellipse_ring(22.0, 19.0, 4.5, 4.0, wd[2], 28)

    # Cargo inside cart bed (drawn before front slat rail):
    # 1) Galvanized steel meat bucket on left brimming with beast steaks & marrow bone (x=7..15, y=6..15)
    c.poly([(8, 8), (14, 8), (15, 15), (7, 15)], stl[4])
    c.vline(8, 8, 15, stl[5])
    c.ellipse(11.0, 8.0, 3.5, 1.6, rd[3])
    c.px(10, 7, rd[4])
    c.line(12, 8, 14, 5, cr[5])  # White marrow bone sticking out!
    c.px(15, 5, cr[6])

    # 2) Heavy wooden grooming brush & coiled leather lead in middle (x=17..24, y=9..15)
    c.rect(17, 10, 23, 12, cd[5])
    c.rect(17, 13, 23, 15, R["straw"][4])  # Stiff golden bristles
    c.ellipse_ring(21.0, 9.0, 2.2, 1.5, wd[2], 16)

    # 3) Partitioned wooden crate of glowing emerald & cyan healing potion vials on right (x=25..34, y=7..15)
    c.rect(25, 10, 34, 15, wd[4])
    c.hline(25, 34, 10, cd[5])
    for vx, vr in ((27, gn), (30, gls), (32, rd)):
        c.rect(vx, 7, vx + 1, 10, vr[4])
        c.px(vx, 6, cr[4])  # Cork stopper

    # 3/4 Slatted oak cart bed & twin push handles extending right (x=5..44, y=14..21)
    c.poly([(5, 16), (35, 16), (37, 13), (7, 13)], wd[4])
    c.rect(5, 17, 36, 20, wd[3])
    c.hline(5, 36, 15, cd[5])  # Side rail top bar
    for px0 in range(7, 36, 5):
        c.vline(px0, 15, 19, cd[4])
    # Push handles on right
    c.line(36, 15, 43, 14, wd[3])
    c.line(35, 18, 44, 17, cd[5])
    # Left wooden prop leg (x=8..10, y=21..28)
    c.rect(8, 21, 10, 28, wd[3])
    c.vline(8, 21, 28, cd[4])

    # Foreground iron-rimmed spoked wooden wheel (cx=20, cy=23, r=5.2)
    c.ellipse(20.0, 23.0, 5.2, 5.2, stl[2])
    c.ellipse(20.0, 23.0, 4.0, 4.0, wd[4])
    c.ellipse(20.0, 23.0, 2.6, 2.6, dw[1])
    c.hline(16, 24, 23, cd[4])
    c.vline(20, 19, 27, cd[4])
    c.rect(19, 22, 21, 24, yl[3])

    c.shadow_under(7, 36, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Glowing healing potion glints
    c.px_if_opaque(27, 8, gn[5])
    c.px_if_opaque(30, 8, gls[6])
    c.px_if_opaque(20, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-cre-sgn (2x2 = 32x32, Class B)
# Weathered timber paddock signpost painted with a fiery dragon silhouette warning icon.
# ---------------------------------------------------------------------------
def make_cre_sgn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    stn = R["stone"]

    # Twin rough stone & moss anchor mounds + heavy timber posts (y=6..28)
    for px0 in (7, 22):
        c.ellipse(px0 + 1.0, 27.0, 3.2, 1.8, stn[3])
        c.px(px0, 26, R["moss"][3])
        c.rect(px0, 7, px0 + 2, 27, wd[3])
        c.vline(px0, 7, 27, cd[4])

    # Angled dark-shingle rain hood above warning board (x=4..27, y=4..7)
    c.poly([(6, 4), (25, 4), (28, 7), (3, 7)], dw[3])
    c.hline(6, 25, 4, cd[4])
    c.hline(3, 28, 7, dw[1])

    # Framed parchment/cedar warning signboard (x=5..26, y=8..21)
    c.rect(5, 8, 26, 21, wd[3])
    c.rect(7, 10, 24, 19, cr[4])
    c.hline(7, 24, 10, cr[5])
    # Red-and-gold diagonal hazard chevron strip along bottom of board (y=19)
    for hx in range(7, 25):
        c.px(hx, 19, rd[3] if (hx // 2) % 2 == 0 else yl[4])

    # Fiery crimson Dragon Silhouette + bright flame breath painted on board!
    # Dragon body, arched wing & horned head facing right
    c.poly([(9, 17), (13, 13), (15, 17)], rd[2])  # Body/neck
    c.poly([(8, 12), (14, 11), (12, 15)], rd[3])  # Jagged bat-wing
    c.rect(14, 12, 16, 13, rd[2])  # Snout
    c.px(13, 11, rd[3])  # Horn
    c.px(8, 17, rd[2])   # Spiked tail
    # Jet of bright orange-gold dragon fire shooting right (x=17..22, y=12..15)
    c.line(17, 13, 22, 12, og[4])
    c.line(17, 13, 22, 15, og[4])
    c.hline(18, 21, 13, yl[4])

    c.shadow_under(5, 27, 28, 29, stn[1])
    c.outline_silhouette(ink)

    # Vivid fire-breath highlight on sign
    c.px_if_opaque(19, 13, yl[5])
    c.px_if_opaque(21, 13, og[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-cre-fpt (3x2 = 48x32, Class B, decal=True)
# Flat muddy paddock ground impression of giant taloned griffin tracks and silver sparkles.
# ---------------------------------------------------------------------------
def make_cre_fpt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    # Flat walkable floor decal: ZERO vertical walls, ZERO drop shadow, ZERO dark ink outline!
    sol = R["soil"]
    ert = R["earth"]
    cw = R["coolwhite"]
    gls = R["glass"]
    wh = R["white"]

    def draw_griffin_track(cx: int, cy: int) -> None:
        # Soft damp earth mud patch (low-contrast natural border, zero ink)
        c.ellipse(cx, cy + 1, 8.5, 5.8, ert[1])
        c.ellipse(cx, cy + 1, 7.2, 4.8, ert[0])
        # Sunlit bottom-right mud ridge pushed up by giant paw/talons
        c.ellipse(cx + 0.8, cy + 1.6, 5.5, 3.6, ert[3])
        # Deep recessed 3-taloned griffin pad + rear spur pointing upper-right
        c.ellipse(cx - 1, cy + 2, 2.8, 2.0, sol[1])
        # Three forward talon grooves + sharp claw tips
        talons = [
            (cx - 1, cy + 1, cx - 5, cy - 3),  # Left talon
            (cx, cy, cx + 1, cy - 4),          # Center talon
            (cx + 1, cy + 1, cx + 6, cy - 2),  # Right talon
        ]
        for x0, y0, x1, y1 in talons:
            c.line(x0, y0, x1, y1, sol[1])
            c.line(x0 + 1, y0, x1 + 1, y1, sol[2])
            c.px(x1, y1, sol[0])  # Deepest talon tip
        # Rear hallux talon depression
        c.line(cx - 1, cy + 3, cx - 2, cy + 5, sol[1])

    # Two staggered giant tracks walking diagonally across paddock
    draw_griffin_track(14, 19)
    draw_griffin_track(33, 11)

    # Trailing magical silver-cyan unicorn/beast sparkles drifting around tracks
    sparkles = [
        (22, 16, True), (26, 14, False), (8, 13, False),
        (39, 17, True), (19, 24, False), (28, 7, False),
    ]
    for sx, sy, cross in sparkles:
        if cross:
            c.hline(sx - 1, sx + 1, sy, gls[5])
            c.vline(sx, sy - 1, sy + 1, cw[4])
            c.px(sx, sy, wh[6])
        else:
            c.px(sx, sy, gls[6])
            c.px(sx + 1, sy, cw[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-cre-nst", 3, 2, "Class B", make_cre_nst),
    ("wz-w04-cre-owl", 3, 3, "Class B", make_cre_owl),
    ("wz-w04-cre-cag", 2, 3, "Class B", make_cre_cag),
    ("wz-w04-cre-tgh", 3, 2, "Class B", make_cre_tgh),
    ("wz-w04-cre-trk", 2, 2, "Class B", make_cre_trk),
    ("wz-w04-cre-fnc", 3, 2, "Class B", make_cre_fnc),
    ("wz-w04-cre-bth", 2, 3, "Class B", make_cre_bth),
    ("wz-w04-cre-crt", 3, 2, "Class B", make_cre_crt),
    ("wz-w04-cre-sgn", 2, 2, "Class B", make_cre_sgn),
    ("wz-w04-cre-fpt", 3, 2, "Class B", make_cre_fpt),
]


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
    cell_w, cell_h = 320, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Wizarding World - Batch w04_b07 Magical Creatures, Owlery & Paddock (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("w04_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
