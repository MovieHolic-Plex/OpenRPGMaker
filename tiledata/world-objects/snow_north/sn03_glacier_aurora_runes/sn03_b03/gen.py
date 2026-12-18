#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b03.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b03
Title: 서리 거인 석상·바이킹 전사 기념비·빙결 왕좌 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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
# 1. sn-w03-stt-gnt (4x5 = 64x80, Class A)
# Colossal snow-draped frost-giant statue leaning on a massive ice-crusted battleaxe.
# ---------------------------------------------------------------------------
def make_stt_gnt() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Monumental two-tier granite pedestal (x=6..57, y=56..76)
    c.chamfer_rect(6, 65, 57, 76, 3, st[1])
    c.chamfer_rect(7, 63, 56, 72, 3, st[3])
    c.hline(10, 53, 63, st[5])
    c.chamfer_rect(10, 56, 53, 65, 2, st[2])
    c.chamfer_rect(11, 55, 52, 61, 2, st[4])
    c.hline(13, 50, 55, wh[5])
    c.rect(18, 66, 45, 71, kr[2])

    # Stone cape & broad back mass (x=13..45, y=17..56)
    c.poly([(16, 17), (43, 17), (46, 56), (13, 56)], st[1])

    # Massive armored legs & greaves planted on dais (y=40..57)
    # Left leg (lit)
    c.rect(17, 40, 25, 57, st[3])
    c.rect(17, 40, 20, 57, st[5])
    c.chamfer_rect(16, 52, 26, 57, 1, st[4])
    # Right leg (in shade behind axe)
    c.rect(31, 40, 39, 57, st[2])
    c.rect(31, 40, 33, 57, st[4])
    c.chamfer_rect(30, 52, 40, 57, 1, st[3])

    # Muscular torso, rune belt & armored kilt (x=18..40, y=22..43)
    c.chamfer_rect(18, 22, 40, 41, 2, st[3])
    c.rect(18, 22, 24, 36, st[4])
    # Heavy carved belt & central buckle (y=35..39)
    c.rect(17, 35, 41, 39, kr[2])
    c.frame(26, 34, 32, 40, cn[4])
    # Tassets / kilt plates
    for kx in (19, 25, 33):
        c.rect(kx, 40, kx + 4, 46, st[2])
        c.vline(kx, 40, 45, st[4])

    # Colossal fur-mantled shoulders & arms leaning toward battleaxe pommel (y=15..33)
    c.chamfer_rect(11, 16, 46, 26, 3, cn[3])
    c.chamfer_rect(12, 15, 25, 24, 2, cn[5])
    # Left arm curving across to rest hand on axe shaft/pommel
    c.poly([(12, 22), (18, 22), (24, 30), (39, 29), (39, 34), (21, 34)], st[4])
    # Right arm vertical down to axe pommel
    c.rect(39, 21, 46, 33, st[2])
    # Interlocked stone gauntlets at axe pommel (x=37..45, y=27..34)
    c.chamfer_rect(37, 27, 45, 34, 1, cn[4])
    c.hline(38, 44, 27, wh[5])

    # Horned frost-giant head & long braided stone beard (x=21..37, y=5..32)
    # Curved Viking/giant horns
    c.poly([(22, 11), (15, 6), (13, 3), (17, 4), (23, 8)], cn[5])
    c.poly([(36, 11), (43, 6), (45, 3), (41, 4), (35, 8)], st[3])
    # Conical ridge helmet
    c.chamfer_rect(22, 6, 36, 15, 3, st[4])
    c.vline(29, 5, 15, cn[5])
    c.hline(21, 37, 13, st[2])
    # Deep brow shadow & nasal guard
    c.rect(23, 14, 35, 17, kr[1])
    c.vline(29, 13, 18, cn[4])
    # Braided forked stone beard cascading down chest (y=17..32)
    c.poly([(23, 17), (35, 17), (33, 32), (30, 29), (28, 29), (25, 32)], cn[4])
    for by in range(19, 30, 3):
        c.hline(25, 33, by, st[2])
        c.hline(25, 28, by + 1, cn[5])

    # Massive ice-crusted double-bitted battleaxe planted on right (x=33..56, y=26..58)
    # Stone/iron shaft
    c.rect(40, 26, 43, 58, kr[3])
    c.vline(40, 26, 58, st[4])
    # Sweeping crescent axe blade (facing right & left) encrusted with glacier ice
    c.poly([(43, 37), (53, 33), (56, 42), (55, 51), (51, 56), (43, 51)], gl[4])
    c.poly([(43, 38), (52, 34), (54, 42), (43, 45)], gl[6])
    c.poly([(40, 39), (34, 36), (33, 44), (35, 50), (40, 48)], st[4])
    # Jagged frost spikes on axe blade
    c.poly([(53, 33), (57, 30), (55, 37)], gl[6])

    # Heavy snowdrifts on shoulders, helm, plinth & feet
    c.chamfer_rect(12, 15, 23, 18, 1, wh[6])
    c.hline(24, 32, 6, wh[6])
    c.ellipse(14, 73, 7, 2.5, wh[5])
    c.ellipse(49, 74, 7, 2.2, wh[4])
    c.hline(10, 19, 73, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Glowing cyan frost-giant eyes, belt rune, dais script & axe ice speculars AFTER outlining
    c.px(26, 15, fl[6])
    c.px(27, 15, wh[6])
    c.px(31, 15, fl[6])
    c.px(32, 15, wh[6])
    # Belt buckle rune
    c.rect(28, 36, 30, 38, fl[5])
    c.px(29, 37, wh[6])
    # Axe ice edge gleam
    c.line(52, 34, 55, 42, wh[6])
    c.line(55, 42, 51, 55, gl[6])
    # Plinth rune dashes
    for rx in range(21, 43, 4):
        c.vline(rx, 67, 70, fl[5])
        c.px(rx, 68, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-stt-val (3x5 = 48x80, Class A)
# Graceful frosted granite statue of a winged Nordic Valkyrie holding upright spear and shield.
# ---------------------------------------------------------------------------
def make_stt_val() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    fl = R["foliage"]

    # Tall stepped granite monument pedestal (x=8..39, y=55..76)
    c.chamfer_rect(7, 67, 40, 76, 2, st[1])
    c.chamfer_rect(8, 65, 39, 73, 2, cn[3])
    c.rect(11, 56, 36, 66, cn[2])
    c.rect(11, 56, 15, 66, cn[4])
    c.chamfer_rect(9, 53, 38, 57, 1, cn[4])
    c.hline(10, 37, 53, wh[5])
    c.rect(16, 59, 31, 65, kr[2])

    # Grand swept-up sculpted stone Valkyrie wings (left x=3..18, right x=29..44, y=7..40)
    # Left wing (brightly lit from top-left)
    c.poly([(18, 22), (11, 10), (4, 7), (3, 17), (6, 28), (12, 36), (18, 33)], cn[4])
    c.poly([(17, 20), (11, 10), (4, 7), (5, 14), (13, 22)], cn[6])
    for wy in (15, 20, 25, 30):
        c.line(5, wy, 16, wy + 4, st[2])
    # Right wing (shaded granite)
    c.poly([(29, 22), (36, 10), (43, 7), (44, 17), (41, 28), (35, 36), (29, 33)], cn[2])
    c.poly([(30, 20), (36, 10), (43, 7), (41, 13)], cn[4])
    for wy in (15, 20, 25, 30):
        c.line(42, wy, 31, wy + 4, st[1])

    # Flowing sculpted stone gown, cuirass & winged helm (x=16..31, y=9..54)
    # Draped pleated stone skirt (y=34..54)
    c.poly([(18, 34), (29, 34), (32, 54), (15, 54)], cn[3])
    c.poly([(18, 34), (23, 34), (22, 54), (15, 54)], cn[5])
    for fx in (19, 23, 27):
        c.vline(fx, 36, 53, st[2])
    # Armored Valkyrie torso & shoulders (y=20..35)
    c.chamfer_rect(17, 20, 30, 34, 2, cn[4])
    c.rect(20, 22, 27, 31, cn[5])
    # Head & winged helm (x=19..28, y=9..20)
    c.chamfer_rect(20, 10, 27, 19, 2, cn[4])
    c.poly([(20, 13), (16, 9), (17, 14)], wh[6])
    c.poly([(27, 13), (31, 9), (30, 14)], cn[5])
    c.rect(21, 14, 26, 18, cn[3])

    # Round Nordic bossed stone shield on her right/viewer-left (x=10..22, y=26..39)
    c.ellipse(16, 32.5, 6.2, 6.5, st[2])
    c.ellipse(15.5, 32, 5.2, 5.5, cn[4])
    c.ellipse(15.5, 32, 2.0, 2.0, cn[6])

    # Tall upright frost-tipped Valkyrie spear on viewer-right (x=33..36, y=3..54)
    c.rect(34, 12, 35, 54, kr[3])
    c.vline(34, 12, 54, cn[4])
    # Faceted ice-crystal spearhead (y=3..13)
    c.poly([(34.5, 3), (37, 10), (34.5, 13), (32, 10)], gl[5])
    c.poly([(34.5, 3), (34.5, 13), (32, 10)], wh[6])
    # Stone hand grasping spear shaft
    c.rect(31, 27, 36, 30, cn[4])

    # Snow caps on upper wings, helm & pedestal base
    c.line(4, 7, 11, 10, wh[6])
    c.line(37, 9, 43, 7, wh[5])
    c.ellipse(12, 74, 5, 2, wh[5])
    c.ellipse(35, 74, 5, 2, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing spearhead crystal core, shield boss glint & pedestal rune AFTER outlining
    c.vline(34, 5, 10, wh[6])
    c.px(35, 8, fl[6])
    c.px(15, 32, fl[6])
    c.vline(23, 60, 64, fl[6])
    c.px(22, 61, fl[5])
    c.px(24, 61, fl[5])
    c.px(23, 62, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-stt-wlf (3x3 = 48x48, Class A)
# Angular carved Nordic stone wolf statue dusted with snow and glowing cyan eyes.
# ---------------------------------------------------------------------------
def make_stt_wlf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    fl = R["foliage"]

    # Stepped granite plinth in 3/4 view (x=5..42, y=33..45)
    c.chamfer_rect(5, 37, 42, 45, 2, st[1])
    c.chamfer_rect(6, 34, 41, 42, 2, st[3])
    c.chamfer_rect(7, 33, 40, 38, 2, st[4])
    c.hline(9, 38, 33, wh[5])

    # Angular sculpted Fenrir wolf in 3/4 stance facing front-left (y=6..36)
    # Bushy carved tail & muscular haunches on back-right (x=25..42, y=18..35)
    c.poly([(34, 21), (42, 25), (41, 31), (34, 29)], st[2])
    c.poly([(22, 18), (35, 19), (36, 35), (27, 35), (23, 28)], st[3])
    c.rect(30, 26, 35, 35, st[2])

    # Broad jagged ruff/mane & chest on front-left (x=11..28, y=12..36)
    c.poly([(13, 13), (26, 13), (28, 26), (14, 28), (11, 20)], st[4])
    c.poly([(13, 13), (21, 13), (20, 26), (12, 24)], cn[4])
    # Planted forelegs & clawed paws (x=12..24, y=25..36)
    c.rect(12, 25, 16, 36, cn[4])
    c.rect(19, 26, 23, 36, st[3])
    c.rect(11, 34, 16, 36, cn[5])
    c.rect(18, 34, 23, 36, st[4])
    # Broken Gleipnir iron fetter cuff on front-left leg
    c.rect(12, 29, 17, 31, kr[1])
    c.px(17, 31, kr[3])
    c.px(18, 32, kr[2])

    # Pointed wolf ears & snarling angular snout (x=6..23, y=5..21)
    c.poly([(15, 12), (17, 5), (20, 11)], cn[5])
    c.poly([(20, 12), (23, 6), (25, 12)], st[3])
    # Skull & upper snout projecting left-forward
    c.poly([(14, 10), (23, 11), (22, 19), (7, 17), (6, 14)], cn[4])
    c.poly([(14, 10), (21, 11), (14, 14), (7, 14)], cn[5])
    # Open snarling lower jaw & stone fangs
    c.poly([(9, 17), (19, 18), (18, 21), (8, 20)], st[2])
    c.px(9, 17, wh[6])
    c.px(12, 17, wh[6])

    # Snow dusting along wolf spine, ruff & plinth corners
    c.line(23, 17, 33, 18, wh[6])
    c.hline(24, 32, 19, wh[4])
    c.hline(14, 19, 10, wh[6])
    c.ellipse(11, 43, 5, 1.8, wh[5])
    c.ellipse(36, 43, 5, 1.8, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Fierce glowing cyan Fenrir eyes & plinth rune AFTER outlining
    c.px(13, 13, fl[6])
    c.px(14, 13, wh[6])
    c.px(17, 13, gl[6])
    c.hline(22, 27, 40, fl[5])
    c.px(24, 40, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-stt-thr (3x4 = 48x64, Class A)
# Regal high-backed throne sculpted from jagged translucent blue glacier crystal.
# ---------------------------------------------------------------------------
def make_stt_thr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Two-tier hexagonal crystal & frost-stone dais (x=4..43, y=48..60)
    c.chamfer_rect(4, 52, 43, 60, 3, bl[2])
    c.chamfer_rect(5, 50, 42, 57, 3, gl[4])
    c.hline(8, 39, 50, gl[6])
    c.chamfer_rect(8, 46, 39, 53, 2, bl[3])
    c.chamfer_rect(9, 45, 38, 50, 2, gl[5])

    # Soaring jagged crystal spire crown backrest (x=8..39, y=3..39)
    spires = [
        (10, 17, 14, 38, 3.0, gl[5], bl[3]),
        (16, 9, 18, 38, 3.4, gl[6], gl[4]),
        (23.5, 3, 23.5, 38, 4.4, cw[5], gl[4]),
        (31, 9, 29, 38, 3.4, gl[5], bl[3]),
        (37, 17, 33, 38, 3.0, gl[4], bl[2]),
    ]
    for tx, ty, bx, by, hw, c_l, c_r in spires:
        c.poly([(tx, ty), (bx, by), (bx - hw, by), (tx - hw * 0.7, ty + 6)], c_l)
        c.poly([(tx, ty), (tx + hw * 0.7, ty + 6), (bx + hw, by), (bx, by)], c_r)

    # Solid crystal backrest panel (x=13..34, y=16..38)
    c.chamfer_rect(13, 16, 34, 38, 2, gl[4])
    c.rect(14, 17, 23, 37, gl[5])
    c.rect(24, 17, 33, 37, bl[3])

    # 3/4 Crystalline throne seat plane & sculpted jagged armrests (y=31..49)
    # Seat top plane (y=35..40) + front seat apron (y=40..48)
    c.poly([(12, 35), (35, 35), (37, 40), (10, 40)], cw[5])
    c.rect(12, 40, 35, 48, gl[3])
    c.rect(12, 40, 23, 48, gl[4])
    # Left & Right crystal block armrests with forward crystal finials
    for ax0, lit in ((8, True), (34, False)):
        c.rect(ax0, 31, ax0 + 5, 48, gl[5] if lit else bl[3])
        c.poly([(ax0, 31), (ax0 + 5, 31), (ax0 + 2.5, 26)], wh[6] if lit else gl[5])
        c.hline(ax0, ax0 + 5, 32, wh[6] if lit else cw[5])

    # Snow accents at dais corners
    c.ellipse(9, 58, 5, 1.8, wh[5])
    c.ellipse(38, 58, 5, 1.8, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Specular crystal ridges & central aurora snowflake crest AFTER outlining
    c.vline(23, 5, 34, wh[6])
    c.vline(17, 11, 34, wh[6])
    c.vline(30, 11, 34, cw[5])
    c.hline(12, 35, 39, wh[6])
    # Radiant cyan-emerald snowflake sigil on backrest (cx=23, cy=25)
    c.hline(20, 26, 25, fl[6])
    c.vline(23, 22, 28, fl[6])
    c.px(21, 23, tl[5])
    c.px(25, 23, tl[5])
    c.px(21, 27, tl[5])
    c.px(25, 27, tl[5])
    c.px(23, 25, wh[6])
    # Glowing riser line on dais
    c.hline(15, 32, 54, fl[5])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-stt-kng (2x3 = 32x48, Class A)
# Weathered bearded king stone bust perched atop a rune-inscribed granite plinth.
# ---------------------------------------------------------------------------
def make_stt_kng() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    tl = R["teal"]
    fl = R["foliage"]

    # Tall rune-inscribed granite plinth (x=5..26, y=24..45)
    c.chamfer_rect(5, 39, 26, 45, 2, st[1])
    c.chamfer_rect(6, 37, 25, 43, 2, st[4])
    c.rect(8, 26, 23, 38, st[3])
    c.rect(8, 26, 11, 38, st[5])
    c.rect(20, 26, 23, 38, st[1])
    c.rect(12, 28, 19, 37, kr[2])
    # Molded 3/4 plinth cap (y=23..26)
    c.chamfer_rect(6, 23, 25, 26, 1, cn[4])
    c.hline(7, 24, 23, wh[5])

    # Sculpted bearded Nordic king bust (x=5..26, y=4..24)
    # Fur-mantled stone shoulders (y=17..23)
    c.chamfer_rect(5, 17, 26, 23, 2, st[3])
    c.chamfer_rect(6, 17, 16, 22, 2, cn[4])
    # Head, stern brow, cheekbones & nose (x=10..21, y=8..18)
    c.chamfer_rect(10, 8, 21, 18, 2, cn[3])
    c.rect(10, 9, 15, 16, cn[4])
    c.hline(11, 20, 11, st[2])
    c.rect(11, 12, 14, 13, kr[2])
    c.rect(17, 12, 20, 13, kr[2])
    c.vline(15, 11, 15, cn[5])
    # Thick braided forked stone beard overlapping plinth ledge (x=10..21, y=15..24)
    c.poly([(10, 15), (21, 15), (20, 24), (16, 21), (15, 21), (11, 24)], cn[4])
    c.vline(13, 17, 23, st[2])
    c.vline(18, 17, 23, st[2])
    # Northern spiked stone crown (x=9..22, y=4..9)
    c.rect(9, 7, 22, 9, st[4])
    for cx_p, cy_p in ((10, 5), (15, 3), (20, 5)):
        c.poly([(cx_p - 1, 7), (cx_p + 2, 7), (cx_p + 0.5, cy_p)], cn[5])

    # Snow cap on left shoulder, crown & base
    c.hline(6, 12, 17, wh[6])
    c.px(15, 4, wh[6])
    c.hline(8, 22, 44, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Glowing rune etched on plinth front AFTER outlining
    c.vline(15, 29, 36, fl[6])
    c.px(14, 30, tl[4])
    c.px(17, 30, fl[5])
    c.px(14, 33, tl[4])
    c.px(17, 32, fl[5])
    c.px(15, 32, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-stt-rav (3x2 = 48x32, Class B)
# Carved dark basalt perch displaying twin perched Nordic ravens dusted with frost.
# ---------------------------------------------------------------------------
def make_stt_rav() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["stone"]
    wh = R["white"]
    gl = R["glass"]
    fl = R["foliage"]

    # Carved dark fjord basalt perch block in 3/4 view (x=6..41, y=18..29)
    c.chamfer_rect(6, 22, 41, 29, 2, kr[1])
    c.chamfer_rect(7, 18, 40, 26, 2, kr[3])
    c.chamfer_rect(8, 18, 39, 21, 1, kr[5])
    c.hline(9, 38, 18, st[4])
    c.rect(12, 22, 35, 26, kr[2])
    c.ellipse(11, 28, 5, 1.5, wh[5])
    c.ellipse(36, 28, 5, 1.5, wh[4])

    # Huginn (Left dark basalt raven facing front-right, x=9..22, y=5..22)
    # Body & folded wing
    c.poly([(11, 11), (18, 10), (20, 18), (11, 19), (9, 15)], kr[3])
    c.poly([(10, 12), (15, 11), (15, 18), (10, 17)], kr[5])
    # Tail feathers overhanging front-left of perch
    c.poly([(9, 17), (13, 18), (11, 23), (8, 22)], kr[2])
    # Head & stout curved raven beak pointing right-forward
    c.ellipse(16, 8.5, 3.2, 2.8, kr[4])
    c.poly([(18, 7), (23, 9), (18, 10)], kr[5])
    # Talons gripping perch
    c.vline(14, 18, 20, st[4])
    c.vline(17, 18, 20, st[4])

    # Muninn (Right dark basalt raven facing front-left, x=25..38, y=5..22)
    c.poly([(29, 10), (36, 11), (38, 15), (36, 19), (27, 18)], kr[2])
    c.poly([(29, 10), (34, 11), (33, 17), (28, 17)], kr[4])
    # Tail feathers overhanging front-right
    c.poly([(34, 18), (38, 17), (39, 22), (36, 23)], kr[1])
    # Head & beak pointing left-forward
    c.ellipse(31, 8.5, 3.2, 2.8, kr[3])
    c.poly([(29, 7), (24, 9), (29, 10)], kr[5])
    c.vline(30, 18, 20, st[3])
    c.vline(33, 18, 20, st[3])

    # Frost dusting on raven crowns, wings & perch rail
    c.hline(14, 17, 6, wh[6])
    c.hline(30, 32, 6, wh[5])
    c.hline(20, 27, 18, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Keen pale-cyan eyes on both ravens & Odin rune on basalt perch AFTER outlining
    c.px(17, 8, gl[6])
    c.px(30, 8, gl[6])
    c.px(23, 23, fl[6])
    c.px(24, 23, wh[6])
    c.px(22, 24, fl[5])
    c.px(25, 24, fl[5])
    c.hline(15, 19, 24, kr[5])
    c.hline(28, 32, 24, kr[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-stt-br1 (3x3 = 48x48, Class A)
# Rearing carved polar-bear granite guardian statue encrusted with icicles.
# ---------------------------------------------------------------------------
def make_stt_br1() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cn = R["concrete"]
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    fl = R["foliage"]

    # Octagonal snow-rimmed granite pedestal (x=7..40, y=35..45)
    c.chamfer_rect(7, 38, 40, 45, 2, st[1])
    c.chamfer_rect(8, 35, 39, 42, 2, cn[3])
    c.hline(10, 37, 35, wh[5])

    # Rearing pale frost-granite polar bear guardian (x=10..37, y=4..37)
    # Massive hind legs & torso column (x=14..33, y=14..37)
    c.chamfer_rect(14, 14, 33, 36, 3, cn[3])
    c.chamfer_rect(15, 14, 25, 35, 2, cn[5])
    c.rect(15, 28, 21, 37, cn[4])
    c.rect(26, 28, 32, 37, cn[2])
    # Carved Nordic rune collar across bear's chest (y=16..19)
    c.rect(16, 16, 31, 18, kr[2])

    # Raised roaring bear head & rounded ears (x=17..30, y=4..16)
    c.ellipse(18, 6, 2.2, 2.2, cn[5])
    c.ellipse(29, 6, 2.2, 2.2, cn[3])
    c.chamfer_rect(17, 5, 30, 15, 2, cn[4])
    c.rect(18, 6, 24, 13, cn[6])
    # Projecting roaring snout & open fanged maw
    c.rect(20, 9, 27, 15, cn[5])
    c.rect(21, 12, 26, 14, kr[1])
    c.px(21, 12, wh[6])
    c.px(26, 12, wh[6])
    c.hline(22, 25, 9, kr[2])

    # Raised clawed forelimbs flanking chest (left x=9..16, right x=31..38, y=15..25)
    c.chamfer_rect(9, 15, 16, 23, 2, cn[5])
    c.chamfer_rect(31, 15, 38, 23, 2, cn[3])
    # Stone claws
    for cx_l in (10, 12, 14):
        c.vline(cx_l, 22, 24, wh[6])
    for cx_r in (33, 35, 37):
        c.vline(cx_r, 22, 24, cn[5])

    # Hanging translucent blue icicles from elbows & jaw + snowdrifts
    for ix, iy, ilen in ((10, 24, 4), (13, 24, 3), (22, 15, 3), (34, 24, 4), (37, 24, 3)):
        c.vline(ix, iy, iy + ilen, gl[5])
        c.px(ix, iy, wh[6])
    c.hline(19, 26, 5, wh[6])
    c.ellipse(12, 43, 5, 1.8, wh[5])
    c.ellipse(35, 43, 5, 1.8, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing cyan guardian eyes & collar rune gem AFTER outlining
    c.px(20, 8, fl[6])
    c.px(27, 8, fl[6])
    c.rect(23, 16, 24, 18, fl[6])
    c.px(23, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-stt-hd1 (3x2 = 48x32, Class B)
# Half-buried colossal bearded stone giant head tilted sideways in deep snowdrift.
# ---------------------------------------------------------------------------
def make_stt_hd1() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    fl = R["foliage"]
    gl = R["glass"]

    # Deep sculpted snowdrift mound cradling the fallen giant head (x=3..44, y=18..29)
    c.ellipse(24, 24, 20, 5.2, wh[3])
    c.ellipse(23, 23, 18, 4.5, wh[5])

    # Colossal tilted stone giant head (tilted ~30 deg: helm crown on left, beard buried on right)
    # Conical stone helmet dome on left (x=7..23, y=6..24)
    c.poly([(8, 15), (14, 7), (23, 7), (21, 24), (10, 23)], st[3])
    c.poly([(8, 15), (14, 7), (22, 7), (18, 15)], cn[5])
    # Intact upper curved horn (x=11..19, y=3..8)
    c.poly([(14, 7), (11, 4), (16, 3), (19, 7)], cn[6])
    # Helmet rim band & nasal bar running diagonally right
    c.poly([(19, 7), (23, 8), (20, 24), (17, 23)], st[4])
    c.line(20, 14, 28, 16, cn[5])
    c.line(20, 15, 28, 17, st[4])

    # Sculpted stone face, deep eye sockets & cheekbones (x=20..33, y=8..24)
    c.poly([(22, 8), (33, 10), (32, 24), (20, 24)], cn[3])
    c.poly([(22, 8), (31, 10), (29, 15), (21, 14)], cn[4])
    # Hollow tilted eye sockets
    c.rect(22, 11, 25, 13, kr[1])
    c.rect(21, 18, 24, 20, kr[1])

    # Braided stone beard extending right into snowdrift (x=29..41, y=11..25)
    c.poly([(30, 11), (40, 14), (41, 21), (31, 24)], st[3])
    for by in (14, 17, 20):
        c.line(31, by, 39, by + 1, st[1])
        c.line(31, by - 1, 38, by, cn[4])

    # Foreground overlapping snow bank burying lower cheek & beard
    c.ellipse(16, 26, 11, 3.0, wh[5])
    c.ellipse(32, 25.5, 11, 3.2, wh[4])
    c.hline(8, 25, 25, wh[6])
    c.hline(26, 39, 24, wh[6])
    c.hline(14, 22, 7, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Faintly glowing cyan rune light inside the upper hollow eye socket AFTER outlining
    c.px(23, 12, fl[6])
    c.px(24, 12, wh[6])
    c.px(22, 19, gl[4])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-stt-drg (3x4 = 48x64, Class A)
# Weathered carved Nordic ice-dragon pedestal statue crowned with frost spikes.
# ---------------------------------------------------------------------------
def make_stt_drg() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Tall carved granite dragon pillar pedestal (x=9..38, y=36..60)
    c.chamfer_rect(8, 52, 39, 60, 2, st[1])
    c.chamfer_rect(9, 50, 38, 57, 2, st[3])
    c.rect(12, 36, 35, 51, st[2])
    c.rect(12, 36, 16, 51, st[4])
    c.chamfer_rect(10, 34, 37, 38, 1, cn[4])
    c.hline(11, 36, 34, wh[5])
    # Recessed knotwork panel on pedestal
    c.rect(17, 40, 30, 49, kr[2])
    for kx in range(19, 29, 3):
        c.line(kx, 41, kx + 2, 48, st[4])
        c.line(kx + 2, 41, kx, 48, st[3])

    # Sinuous Viking dragonship-style carved stone dragon neck & roaring head (y=5..35)
    # Coiled armored neck sweeping up on right-center (x=18..37, y=14..35)
    c.poly([(16, 34), (34, 34), (37, 23), (33, 12), (23, 10), (21, 19), (24, 27)], st[3])
    c.poly([(23, 10), (31, 12), (33, 22), (26, 28), (18, 34), (16, 34), (22, 24)], cn[4])
    # Carved neck scale plates
    for sy in (18, 22, 26, 30):
        c.hline(23, 33, sy, st[1])
        c.hline(23, 28, sy - 1, cn[5])

    # Fierce roaring Nordic dragon head projecting forward-left (x=7..28, y=9..24)
    # Upper skull & snout
    c.poly([(26, 10), (26, 17), (9, 17), (7, 13), (15, 10)], cn[4])
    c.poly([(25, 10), (16, 10), (8, 13), (18, 13)], cn[6])
    # Lower fanged jaw
    c.poly([(10, 19), (24, 17), (25, 21), (11, 23)], st[3])
    c.px(10, 17, wh[6])
    c.px(13, 17, wh[6])
    c.px(11, 19, wh[5])

    # Jagged translucent frost-crystal spikes crowning dragon horns & spine (y=3..24)
    frost_crests = [
        (24, 9, 29, 3, 27, 10),
        (29, 11, 36, 6, 33, 13),
        (35, 16, 42, 13, 37, 20),
        (36, 23, 42, 22, 36, 27),
    ]
    for x1, y1, tx, ty, x2, y2 in frost_crests:
        c.poly([(x1, y1), (tx, ty), (x2, y2)], gl[5])
        c.line(x1, y1, tx, ty, wh[6])

    # Snowdrifts at base
    c.ellipse(13, 58, 5, 1.8, wh[5])
    c.ellipse(34, 58, 5, 1.8, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing cyan dragon eye, icy breath frost & crystal crest glints AFTER outlining
    c.px(18, 13, fl[6])
    c.px(19, 13, wh[6])
    c.px(14, 18, gl[6])
    c.px(16, 18, fl[5])
    c.px(28, 5, wh[6])
    c.px(35, 8, wh[6])
    c.px(23, 44, fl[6])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-stt-ped (2x2 = 32x32, Class B)
# Square snow-dusted granite monument plinth etched with knotwork bands.
# ---------------------------------------------------------------------------
def make_stt_ped() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    tl = R["teal"]
    fl = R["foliage"]

    # Stepped granite base plinth (x=3..28, y=22..29)
    c.chamfer_rect(3, 23, 28, 29, 2, st[1])
    c.chamfer_rect(4, 21, 27, 26, 2, st[3])

    # Main square monument body front elevation (x=5..26, y=13..24)
    c.rect(5, 13, 26, 24, st[2])
    c.rect(5, 13, 8, 24, st[4])
    c.rect(23, 13, 26, 24, st[1])
    # Recessed dark knotwork band across front elevation (x=7..24, y=16..22)
    c.rect(7, 16, 24, 22, kr[2])
    for kx in range(8, 23, 3):
        c.px(kx, 17, st[4])
        c.px(kx + 1, 18, st[5])
        c.px(kx + 2, 19, st[4])
        c.px(kx + 1, 20, st[3])
        c.px(kx, 21, st[4])

    # Clear 3/4 square top surface plane of empty pedestal (x=4..27, y=5..14)
    c.poly([(7, 5), (24, 5), (27, 13), (4, 13)], cn[4])
    c.hline(7, 24, 5, cn[6])
    c.hline(4, 27, 13, cn[5])
    c.hline(5, 26, 14, st[1])
    # Recessed statue mounting socket & dowel holes on top surface
    c.poly([(10, 7), (21, 7), (23, 11), (8, 11)], st[2])
    c.rect(12, 9, 13, 10, kr[1])
    c.rect(18, 9, 19, 10, kr[1])

    # Partial snow blanket draped over top-left corner & base
    c.poly([(7, 5), (16, 5), (14, 9), (5, 11)], wh[6])
    c.hline(6, 13, 9, wh[4])
    c.ellipse(9, 27.5, 5, 1.5, wh[5])
    c.ellipse(23, 27.5, 4.5, 1.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Faint glowing rune center on knotwork band AFTER outlining
    c.vline(15, 17, 21, fl[5])
    c.px(14, 18, tl[4])
    c.px(16, 18, tl[4])
    c.px(15, 19, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-stt-gnt", 4, 5, "Class A", make_stt_gnt),
    ("sn-w03-stt-val", 3, 5, "Class A", make_stt_val),
    ("sn-w03-stt-wlf", 3, 3, "Class A", make_stt_wlf),
    ("sn-w03-stt-thr", 3, 4, "Class A", make_stt_thr),
    ("sn-w03-stt-kng", 2, 3, "Class A", make_stt_kng),
    ("sn-w03-stt-rav", 3, 2, "Class B", make_stt_rav),
    ("sn-w03-stt-br1", 3, 3, "Class A", make_stt_br1),
    ("sn-w03-stt-hd1", 3, 2, "Class B", make_stt_hd1),
    ("sn-w03-stt-drg", 3, 4, "Class A", make_stt_drg),
    ("sn-w03-stt-ped", 2, 2, "Class B", make_stt_ped),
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
    cell_w, cell_h = 344, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN03 Glacier Aurora Runes - Batch sn03_b03 Frost-Giant Statues & Crystal Throne (4x QA | snow-north.json)",
        fill=(228, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 32, 48, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 46, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 58, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 84, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 84, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(92, 118, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 42, 60, 255), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 206, 255))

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

    verify_against_catalog("sn03_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
