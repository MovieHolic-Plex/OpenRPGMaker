#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b06.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b06
Title: 요괴의 숲·음양사 결계·주술 제단·고목 사당 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        if len(pts) < 3:
            return
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        x_min = max(0, int(math.floor(min(xs))))
        x_max = min(self.w - 1, int(math.ceil(max(xs))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            for x in range(x_min, x_max + 1):
                px_c = x + 0.5
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if ((yi > py) != (yj > py)) and (
                        px_c < (xj - xi) * (py - yi) / ((yj - yi) + 1e-9) + xi
                    ):
                        inside = not inside
                    j = i
                if inside:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Yokai / Onmyoji Motif Helpers
# ---------------------------------------------------------------------------
def draw_shide(c: Canvas, x: int, y: int, length: int = 5, flip: bool = False) -> None:
    """Crisp white zig-zag lightning paper streamer (shide)."""
    whi = R["white"]
    cwh = R["coolwhite"]
    s = -1 if flip else 1
    pts = [
        (x, y, whi[6]),
        (x + s, y + 1, whi[5]),
        (x, y + 2, whi[6]),
        (x - s, y + 2, cwh[4]),
        (x + s, y + 3, whi[6]),
        (x, y + 4, cwh[4]),
        (x + s, y + 5, whi[5]),
    ]
    for idx, (px_x, px_y, col) in enumerate(pts):
        if idx <= length + 1:
            c.px(px_x, px_y, col)


def draw_ofuda(c: Canvas, x: int, y: int, h: int = 5, glowing: bool = False) -> None:
    """Vertical paper sealing talisman (ofuda) with vermilion or cyan rune markings."""
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    for dy in range(h):
        base = cwh[5] if glowing else (whi[6] if dy < h - 1 else crm[4])
        side = gls[5] if glowing else crm[5]
        c.px(x, y + dy, base)
        c.px(x + 1, y + dy, side)
        if dy in (1, 3) and dy < h:
            rune = gls[4] if glowing else red[3]
            c.px(x + (dy % 2), y + dy, rune)


def draw_wisp(c: Canvas, cx: int, cy: int, size: int = 2, sway: int = 1) -> None:
    """Eerie floating blue-cyan kitsunebi / hitodama spirit flame with curling tail."""
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    # Outer dark-azure aura halo pixels (binary opaque, high contrast on dark woods/stone)
    if size >= 2:
        for dx, dy in ((-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            c.px(cx + dx, cy + dy, gls[3])
        c.px(cx - 1, cy, gls[5])
        c.px(cx + 1, cy, tel[4])
        c.px(cx, cy + 1, gls[5])
        c.px(cx, cy - 1, gls[6])
        c.px(cx, cy, cwh[5])
        # Flickering curved spirit tail rising upward
        c.px(cx + sway, cy - 2, gls[5])
        c.px(cx + sway, cy - 3, tel[4])
        c.px(cx, cy - 2, gls[6])
        c.px(cx + sway * 2, cy - 4, blu[4])
    else:
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            c.px(cx + dx, cy + dy, gls[4])
        c.px(cx, cy, cwh[5])
        c.px(cx, cy - 1, gls[6])
        c.px(cx + sway, cy - 2, tel[4])


def draw_moss_clump(c: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 0) -> None:
    """Irregular organic multi-tufted forest moss cushion (never a smooth oval)."""
    mos = R["moss"]
    fol = R["foliage"]
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 2, rx + 3):
            # Perturb radius with deterministic angular hash for irregular mossy edges
            ang = ((dx * 7 + dy * 13 + seed * 5) % 5) - 2
            norm = (dx * dx) / max(1.0, (rx + 0.4 * ang) ** 2) + (dy * dy) / max(
                1.0, (ry + 0.25 * (ang % 2)) ** 2
            )
            if norm <= 1.0:
                if dy < 0 and dx <= 0:
                    col = mos[4] if (dx + dy + seed) % 2 == 0 else mos[3]
                elif dy > 0 and dx >= 0:
                    col = fol[1] if (dx + dy) % 2 == 0 else mos[1]
                else:
                    col = mos[2] if (dx * 3 + dy + seed) % 3 != 0 else fol[2]
                c.px(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1. se-w03-yok-alt (4x3 = 64x48, Class A)
# 음양사 오망성(세이메이키쿄)·부적 결계 제단
# Dark cedar onmyoji ritual altar laid with white paper shikigami, five-pointed star, and bells.
# ---------------------------------------------------------------------------
def make_yok_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]
    stn = R["stone"]

    # Ground contact shadow & low ritual stone plinth beneath altar legs
    c.rect(5, 43, 58, 45, asp[0])
    c.hline(8, 55, 46, asp[1])

    # Four carved granite footblocks under the cedar altar legs
    for fx0 in (8, 17, 43, 52):
        c.rect(fx0, 41, fx0 + 4, 44, stn[0])
        c.hline(fx0, fx0 + 3, 41, stn[3])
        c.hline(fx0 + 1, fx0 + 3, 42, stn[2])

    # --- 1) Rear Legs, Lower Cross-Stretcher Shelf & Front Pillars (y=28..43) ---
    # Rear legs (slightly inset in 3/4 view)
    for lx in (17, 43):
        c.rect(lx + 1, 29, lx + 3, 41, dwd[0])
        c.vline(lx + 1, 30, 40, dwd[2])
    # Lower horizontal tie-beam / ritual scroll shelf between legs (x=11..52, y=37..39)
    c.rect(11, 37, 52, 39, dwd[0])
    c.hline(12, 51, 37, wod[3])
    c.hline(12, 51, 38, dwd[2])
    # Rolled scroll & wooden box stored on lower stretcher shelf (left & right of runner cloth)
    c.rect(13, 35, 18, 37, ced[2])
    c.hline(13, 17, 35, ced[4])
    c.px(15, 36, red[3])
    c.rect(45, 35, 50, 37, kur[1])
    c.hline(45, 49, 35, cha[6])

    # Front carved dark-cedar legs (x=9..12 and x=52..55, y=29..42)
    for lx in (9, 52):
        c.rect(lx, 29, lx + 3, 42, dwd[0])
        c.vline(lx, 29, 41, dwd[3] if lx == 9 else dwd[2])
        c.vline(lx + 1, 29, 41, wod[3] if lx == 9 else dwd[3])
        c.vline(lx + 2, 29, 41, dwd[1])
        # Bronze leg ferrule bands
        c.hline(lx, lx + 2, 32, cha[5])
        c.hline(lx, lx + 2, 40, cha[6] if lx == 9 else cha[4])

    # --- 2) 3/4 Dark Cedar Ritual Altar Tabletop & Front Apron (x=5..58, y=13..31) ---
    # Outer silhouette & top bevelled frame
    c.rect(6, 13, 57, 29, dwd[0])
    c.px(6, 13, None)
    c.px(57, 13, None)
    # Dark cedar plank surface (x=7..56, y=14..26) with top-left woodgrain highlights
    c.rect(7, 14, 56, 26, dwd[2])
    for py in range(14, 27):
        for px_i in range(7, 57):
            if py == 14:
                c.px(px_i, py, wod[4] if px_i < 44 else wod[3])
            elif py in (18, 22):
                c.px(px_i, py, dwd[1])  # horizontal cedar plank join seams
            elif (px_i + py * 3) % 9 == 0:
                c.px(px_i, py, wod[3] if px_i < 36 else dwd[3])
            elif (px_i * 2 - py) % 13 == 0:
                c.px(px_i, py, dwd[1])
    c.vline(7, 14, 26, wod[4])  # sunlit left rim
    c.vline(56, 14, 26, dwd[1])
    c.hline(7, 56, 26, wod[4])  # crisp front tabletop arris

    # Engraved antique bronze corner kanagu plates on tabletop corners
    for gx, gy in ((6, 14), (55, 14), (6, 25), (55, 25)):
        c.rect(gx, gy, gx + 2, gy + 1, cha[5])
        c.px(gx, gy, cha[7])

    # Front vertical apron fascia & overhang lip (y=27..31)
    c.hline(5, 58, 27, kur[3])
    c.hline(5, 58, 28, dwd[1])
    c.rect(8, 29, 55, 31, dwd[0])
    c.hline(9, 54, 30, dwd[2])

    # Braided red-and-straw cord strung under front lip with shide & sealing ofuda tags (left & right wings)
    for sx in range(12, 22):
        c.px(sx, 30, red[3] if sx % 2 == 0 else yel[4])
    for sx in range(42, 52):
        c.px(sx, 30, red[3] if sx % 2 == 0 else yel[4])
    draw_shide(c, 14, 31, length=4, flip=False)
    draw_ofuda(c, 18, 31, h=5, glowing=False)
    draw_ofuda(c, 44, 31, h=5, glowing=True)
    draw_shide(c, 49, 31, length=4, flip=True)

    # --- 3) Indigo-Silk Onmyoji Altar Runner Cloth & Front Pentagram Crest (x=21..42, y=13..41) ---
    # Top plane cloth section (x=21..42, y=13..26)
    c.rect(21, 13, 42, 26, nav[1])
    c.vline(21, 13, 26, cha[6])
    c.vline(42, 13, 26, cha[5])
    for ty in range(14, 26):
        c.px(22, ty, nav[3] if ty % 2 == 0 else blu[2])
        c.px(41, ty, nav[2])
    # Front hanging banner flap (uchishiki tare, x=21..42, y=27..41)
    c.rect(21, 27, 42, 39, nav[0])
    c.rect(22, 28, 41, 38, nav[1])
    c.hline(21, 42, 27, blu[3])  # cloth fold catchlight over table edge
    c.vline(21, 27, 39, cha[6])
    c.vline(42, 27, 39, cha[5])
    c.hline(22, 41, 39, cha[6])
    # Gold silk fringe tassels at y=40..41
    for tx in range(22, 42, 2):
        c.px(tx, 40, org[5] if tx < 32 else cha[6])
        c.px(tx, 41, cha[5])

    # Small glowing pale-blue Seimei pentagram embroidered on front hanging banner (cx=31.5, cy=33.5)
    c.ellipse(31.5, 33.5, 4.2, 3.8, blu[2])
    c.ellipse(31.5, 33.5, 3.0, 2.6, nav[1])
    star_front = [
        (31, 30), (32, 30), (29, 32), (34, 32), (30, 33), (33, 33),
        (31, 32), (32, 32), (30, 35), (33, 35), (29, 36), (34, 36),
        (31, 34), (32, 34),
    ]
    for sx, sy in star_front:
        c.px(sx, sy, gls[6] if (sx + sy) % 2 == 0 else tel[4])

    # --- 4) Central Glowing Seimei-Kikyo Pentagram Ritual Disc on Tabletop (cx=31.5, cy=20.0) ---
    # Lacquered octagonal ritual plate resting on runner cloth
    c.ellipse(31.5, 20.5, 8.2, 5.2, kur[0])
    c.ellipse(31.5, 20.0, 7.6, 4.7, kur[1])
    c.ellipse(31.5, 20.0, 6.8, 4.1, blu[1])
    c.ellipse(31.5, 20.0, 5.8, 3.4, kur[1])
    # Foreshortened 5-pointed star (Seimei Kikyo) drawn in glowing pale-cyan lines across disc
    verts_top = []
    for k in range(5):
        ang = -math.pi / 2 + k * (2 * math.pi / 5)
        vx = int(round(31.5 + 5.6 * math.cos(ang)))
        vy = int(round(20.0 + 3.3 * math.sin(ang)))
        verts_top.append((vx, vy))
    for k in range(5):
        x0, y0 = verts_top[k]
        x1, y1 = verts_top[(k + 2) % 5]
        c.line(x0, y0, x1, y1, gls[5])
    for vx, vy in verts_top:
        c.px(vx, vy, cwh[5])
    c.px(31, 20, cwh[5])
    c.px(32, 20, gls[6])

    # --- 5) Sacred Gohei Paper Wand Standing at Center-Rear of Altar (x=28..35, y=2..15) ---
    # Small black lacquer stand block
    c.rect(29, 13, 34, 15, kur[0])
    c.hline(30, 33, 13, kur[3])
    # Cedar wand shaft rising from stand
    c.vline(31, 4, 13, ced[4])
    c.vline(32, 4, 13, wod[3])
    c.px(31, 3, cha[7])
    c.px(32, 3, org[4])
    # Twin cascading white zig-zag gohei paper wings flanking the wand top
    left_gohei = [
        (30, 4, whi[6]), (29, 5, whi[6]), (30, 5, cwh[4]),
        (28, 6, whi[6]), (29, 6, whi[5]), (29, 7, whi[6]), (30, 7, cwh[4]),
        (27, 8, whi[6]), (28, 8, whi[5]), (28, 9, whi[6]), (29, 9, cwh[4]),
        (27, 10, whi[5]), (28, 11, cwh[4]),
    ]
    right_gohei = [
        (33, 4, whi[6]), (34, 5, whi[5]), (33, 5, cwh[4]),
        (35, 6, whi[6]), (34, 6, whi[5]), (34, 7, whi[5]), (33, 7, cwh[3]),
        (36, 8, whi[5]), (35, 8, cwh[4]), (35, 9, whi[5]), (34, 9, cwh[3]),
        (36, 10, cwh[4]), (35, 11, cwh[3]),
    ]
    for gx, gy, gc in left_gohei + right_gohei:
        c.px(gx, gy, gc)

    # --- 6) Left Tabletop Items: Twin White Paper Shikigami Dolls, Brush Inkstone & Candle ---
    # Spirit-flame brass candlestick at rear-left (x=10..13, y=6..18)
    c.rect(10, 16, 13, 18, cha[4])
    c.hline(10, 12, 16, cha[6])
    c.vline(11, 11, 15, whi[5])
    c.vline(12, 11, 15, crm[4])
    draw_wisp(c, 11, 9, size=1, sway=-1)

    # Two cut-paper humanoid shikigami dolls laid & poised on left cedar surface (x=13..22, y=17..25)
    # Shikigami 1 (standing/leaning human paper silhouette at x=14..18, y=16..23)
    shiki1 = [
        (16, 16, whi[6]), (16, 17, red[3]),  # head + vermilion command mark
        (14, 18, whi[6]), (15, 18, whi[6]), (16, 18, cwh[5]), (17, 18, whi[6]), (18, 18, cwh[4]),  # wide kimono sleeves
        (14, 19, cwh[4]), (15, 19, whi[6]), (16, 19, red[3]), (17, 19, whi[5]), (18, 19, cwh[3]),
        (15, 20, whi[6]), (16, 20, whi[5]), (17, 20, cwh[4]),
        (15, 21, whi[6]), (17, 21, whi[5]),  # twin paper legs
        (14, 22, cwh[4]), (17, 22, cwh[3]),
    ]
    # Shikigami 2 (flat white paper doll laid diagonally at x=17..21, y=21..25)
    shiki2 = [
        (19, 21, whi[6]),
        (18, 22, whi[6]), (19, 22, red[3]), (20, 22, whi[5]),
        (18, 23, cwh[4]), (19, 23, whi[6]), (20, 23, cwh[4]),
        (18, 24, whi[5]), (20, 24, cwh[4]),
    ]
    for sx, sy, sc in shiki1 + shiki2:
        c.px(sx, sy, sc)

    # Small stack of bound ofuda strips & inkstone (suzuri) at front-left (x=9..14, y=21..25)
    c.rect(9, 22, 12, 24, kur[1])
    c.px(10, 22, kur[4])
    c.px(11, 23, red[2])  # cinnabar vermilion ink pool

    # --- 7) Right Tabletop Items: Bronze Kagura-Suzu Ritual Bells, Sake Cup & Spirit Candle ---
    # Spirit-flame brass candlestick at rear-right (x=50..53, y=6..18)
    c.rect(50, 16, 53, 18, cha[4])
    c.hline(50, 52, 16, cha[6])
    c.vline(51, 11, 15, whi[5])
    c.vline(52, 11, 15, crm[4])
    draw_wisp(c, 51, 9, size=1, sway=1)

    # Ornate golden-bronze Kagura-Suzu (cluster of ritual shrine bells with red-white cord grip, x=43..50, y=17..25)
    # Cluster of round bronze bells at x=44..48, y=17..21
    bell_cluster = [
        (45, 17, yel[5]), (46, 17, org[5]), (47, 17, cha[6]),
        (44, 18, yel[5]), (45, 18, cha[7]), (46, 18, org[4]), (47, 18, cha[7]), (48, 18, cha[5]),
        (44, 19, org[4]), (45, 19, kur[0]), (46, 19, yel[5]), (47, 19, kur[0]), (48, 19, org[4]),
        (45, 20, cha[6]), (46, 20, org[5]), (47, 20, cha[5]),
    ]
    for bx, by, bc in bell_cluster:
        c.px(bx, by, bc)
    # Lacquered handle & trailing red/white silk ribbons (x=47..53, y=21..25)
    c.px(47, 21, red[3])
    c.px(48, 22, red[4])
    c.px(49, 23, cha[7])
    c.px(50, 24, whi[6])
    c.px(51, 24, red[3])
    c.px(52, 25, whi[5])
    c.px(49, 25, red[2])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-yok-tori (4x4 = 64x64, Class A)
# 이끼·안개 낀 낡은 주홍 도리이(금지 구역)
# Weathered moss-draped crimson forest torii gate strung with tattered rope and sealing charms.
# ---------------------------------------------------------------------------
def make_yok_tori() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    wod = R["wood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # --- 1) Ground Shadows, Mossy Kamebara Pedestals & Low Drifting Forest Mist (y=49..62) ---
    for px0 in (9, 43):
        c.ellipse(px0 + 5.5, 58.5, 7.5, 3.2, asp[0])
        # Cracked granite kamebara pedestal (x=px0+1..px0+10, y=51..59)
        c.rect(px0 + 1, 52, px0 + 10, 59, stn[0])
        c.rect(px0 + 2, 51, px0 + 9, 57, stn[2])
        c.hline(px0 + 2, px0 + 7, 51, stn[4])
        c.vline(px0 + 2, 51, 57, stn[3])
        c.px(px0 + 6, 55, stn[0])  # weather crack
        c.px(px0 + 7, 56, stn[0])
        # Velvet forest moss creeping over stone pedestals
        draw_moss_clump(c, px0 + 3, 57, 3, 2, seed=px0)
        draw_moss_clump(c, px0 + 9, 58, 2, 1, seed=px0 + 3)

    # Low eerie pale-blue forest mist wisps curling around base of both pillars (y=52..61)
    mist_bands = [
        (4, 15, 55, gls[4]), (6, 18, 56, gls[5]), (12, 25, 59, tel[3]), (14, 23, 60, gls[5]),
        (39, 52, 58, tel[3]), (41, 50, 59, gls[5]), (47, 59, 54, gls[4]), (49, 57, 55, cwh[4]),
    ]
    for mx0, mx1, my, mcol in mist_bands:
        for mx in range(mx0, mx1 + 1):
            if (mx + my) % 2 == 0 or mx in (mx0 + 2, mx1 - 2):
                c.px(mx, my, mcol)

    # --- 2) Twin Weathered Crimson Hashira Pillars with Peeling Lacquer & Creeping Ivy (y=11..53) ---
    for side_idx, hx0 in enumerate((12, 46)):
        for y in range(11, 53):
            # Cylindrical top-left lit crimson column shading across 6px width (hx0..hx0+5)
            cols_row = [red[2], red[4], red[3], mapl[3], mapl[2], mapl[0]]
            if side_idx == 1:
                cols_row = [red[1], red[3], mapl[3], mapl[2], mapl[1], dwd[0]]
            for dx in range(6):
                col = cols_row[dx]
                # Weathered peeling lacquer patches revealing aged dark cedar wood underneath
                if (27 <= y <= 31 and 2 <= dx <= 4 and side_idx == 0) or (
                    39 <= y <= 44 and 1 <= dx <= 3 and side_idx == 1
                ):
                    col = wod[3] if dx <= 2 else dwd[2]
                elif (y * 5 + dx * 3 + side_idx) % 19 == 0 and 1 <= dx <= 4:
                    col = aka[3]
                c.px(hx0 + dx, y, col)
            # Shadow directly under kasagi & nuki beams
            if y in (11, 12, 22, 23):
                c.hline(hx0, hx0 + 5, y, mapl[0])

        # Creeping forest ivy & moss clinging around pillar shafts
        for vy in range(44, 52):
            vx = hx0 + ((vy + side_idx * 2) % 4)
            c.px(vx, vy, mos[3] if vy % 2 == 0 else fol[2])
            c.px(vx + 1, vy, fol[1])
        for vy in range(14, 20):
            vx = hx0 + ((vy * 2 + side_idx) % 4) + 1
            c.px(vx, vy, mos[2])

        # Forbidden-zone white paper sealing ofuda pasted onto pillars
        draw_ofuda(c, hx0 + 2, 33, h=6, glowing=(side_idx == 0))
        draw_ofuda(c, hx0 + 1, 41, h=5, glowing=(side_idx == 1))

    # --- 3) Lower Tie-Beam (Nuki), Wedges & Sealed Center Gakuzuka Tablet (y=11..22) ---
    # Nuki crossbeam piercing both pillars with protruding tenon ends (x=6..57, y=18..21)
    c.rect(6, 18, 57, 21, mapl[0])
    c.hline(7, 56, 18, red[4])  # 3/4 top edge of nuki beam
    c.hline(7, 56, 19, red[2])
    c.hline(7, 56, 20, mapl[2])
    # Weathered wood patches & moss tufts on nuki top edge
    c.hline(22, 26, 18, mos[3])
    c.hline(38, 42, 18, wod[3])
    draw_moss_clump(c, 9, 18, 2, 1, seed=4)
    draw_moss_clump(c, 54, 18, 2, 1, seed=9)
    # Dark timber kusabi wedges flanking each pillar joint
    for wx in (11, 18, 45, 52):
        c.vline(wx, 17, 19, dwd[1])

    # Central strut & forbidden shrine plaque (x=28..35, y=10..20)
    c.rect(28, 10, 35, 20, kur[0])
    c.frame(28, 10, 35, 20, cha[4])
    c.rect(29, 11, 34, 19, kur[1])
    # Faded gold shrine inscription vertical stroke
    c.vline(31, 12, 17, cha[6])
    c.px(32, 14, cha[5])
    # X-crossed white paper sealing strips barring the shrine plaque!
    c.line(28, 11, 35, 19, whi[6])
    c.line(35, 11, 28, 19, cwh[4])
    c.px(31, 15, red[3])
    c.px(32, 15, red[3])

    # --- 4) Upward-Curving Moss-Blanketed Top Kasagi & Crimson Shimaki Lintel (x=1..62, y=3..11) ---
    for x in range(2, 62):
        # Gentle traditional sorimashi upward curve at wingtips
        norm = abs(x - 31.5) / 30.0
        yc = int(round(6.4 - 2.6 * (norm ** 2.1)))
        # Dark slate/charred kasagi cap with visible 3/4 top plane (yc..yc+3)
        c.px(x, yc, kur[0])
        c.px(x, yc + 1, ibu[4] if x < 42 else ibu[3])  # sunlit 3/4 top slope
        c.px(x, yc + 2, kur[3] if x < 42 else kur[2])
        c.px(x, yc + 3, kur[1])
        # Crimson shimaki under-lintel (yc+4..yc+5) inside x=5..58
        if 5 <= x <= 58:
            c.px(x, yc + 4, red[3] if x < 38 else red[2])
            c.px(x, yc + 5, mapl[1])
            if x in (19, 20, 42, 43):
                c.px(x, yc + 4, wod[3])  # chipped lacquer

    # Thick organic irregular moss cushions & hanging vine tendrils draped over kasagi roof
    for mcx, mcy, mrx, mry, sd in (
        (11, 5, 5, 2, 1),
        (23, 6, 4, 2, 2),
        (39, 6, 5, 2, 3),
        (51, 5, 4, 2, 5),
    ):
        draw_moss_clump(c, mcx, mcy, mrx, mry, seed=sd)
    # Hanging moss/ivy tendrils dripping below shimaki & nuki
    for vx, vy0, vlen in ((10, 8, 5), (22, 9, 4), (40, 9, 6), (52, 8, 4), (24, 21, 4)):
        for dy in range(vlen):
            c.px(vx + (dy % 2), vy0 + dy, mos[3] if dy < 2 else fol[2])

    # --- 5) Tattered Braided Shimenawa Rope & Glowing Sealing Charms Across Opening (y=22..33) ---
    for x in range(17, 47):
        # Sagging catenary curve between pillars, broken/frayed gap slightly off-center? Keep continuous heavy rope with frayed strands!
        t = (x - 31.5) / 14.5
        ry = int(round(27.0 - 3.6 * (t * t)))
        twist = (x // 2) % 2
        top_c = yel[4] if twist == 0 else cha[6]
        bot_c = yel[2] if twist == 0 else cha[4]
        c.px(x, ry, top_c)
        c.px(x, ry + 1, bot_c)
        if x in (25, 31, 32, 38):
            c.px(x, ry - 1, yel[3])  # thick central braid swell
            c.px(x, ry + 2, yel[1])
        # Tattered frayed straw strands hanging down
        if x in (22, 29, 35, 41):
            c.vline(x, ry + 2, ry + 4, yel[2])

    # Hanging shide paper zig-zags & glowing cyan/vermilion ofuda seals along the shimenawa
    draw_shide(c, 21, 26, length=4, flip=False)
    draw_ofuda(c, 26, 28, h=6, glowing=True)
    draw_shide(c, 31, 29, length=5, flip=True)
    draw_ofuda(c, 36, 28, h=6, glowing=False)
    draw_shide(c, 42, 26, length=4, flip=True)

    # Eerie floating blue yokai spirit wisps hovering through the forbidden gate
    draw_wisp(c, 24, 43, size=2, sway=-1)
    draw_wisp(c, 39, 36, size=1, sway=1)

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-yok-tree (4x4 = 64x64, Class B)
# 푸른 도깨비불 감도는 기괴한 고목(클러스터)
# Twisted ancient spirit tree with gnarled roots, layered dark foliage, and eerie blue wisps.
# STRICT RULE: Organic irregular clustered multi-lobed leaf puffs (NEVER smooth lollipop ovals).
# ---------------------------------------------------------------------------
def draw_organic_leaf_puff(
    c: Canvas,
    cx: int,
    cy: int,
    scale: int,
    seed: int,
    tone: int = 0,
    cyan_rim: bool = False,
) -> None:
    """Paint one irregular multi-lobed jagged pixel-art leaf cluster (no smooth ovals)."""
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]
    tel = R["teal"]
    ink = R["ink"]

    # Asymmetric multi-lobe offsets around (cx, cy) creating scalloped leaf-clump silhouettes
    sub_lobes = [
        (0, 0, scale, max(2, scale - 1)),
        (-scale + 1, 1, max(2, scale - 1), max(2, scale - 2)),
        (scale - 1, 1 + (seed % 2), max(2, scale - 1), max(2, scale - 2)),
        (-scale // 2, -max(2, scale - 2), max(2, scale - 1), max(2, scale - 2)),
        (scale // 2 + 1, -max(1, scale - 3), max(2, scale - 2), max(2, scale - 2)),
    ]

    pts_set: set[tuple[int, int]] = set()
    for li, (ox, oy, rx, ry) in enumerate(sub_lobes):
        lcx = cx + ox
        lcy = cy + oy
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                # Irregular jagged edge modulation using prime-hash perturbation
                jag = ((dx * 11 + dy * 7 + li * 5 + seed * 13) % 7) - 3
                lim = 1.0 + 0.11 * jag
                dist = (dx * dx) / max(1.0, float(rx * rx)) + (dy * dy) / max(1.0, float(ry * ry))
                if dist <= lim:
                    pts_set.add((lcx + dx, lcy + dy))

    # Add protruding individual leaf-sprig tips around upper/outer fringe & hanging leaf drips below
    sprigs = [
        (-scale - 1, 0), (-scale, -2), (-scale // 2, -scale),
        (1, -scale), (scale, -1), (scale + 1, 1),
        (-scale + 1, scale - 1), (0, scale - 1), (scale - 1, scale),
    ]
    for si, (sx, sy) in enumerate(sprigs):
        if (si + seed) % 2 == 0:
            pts_set.add((cx + sx, cy + sy))
            if si < 4:
                pts_set.add((cx + sx + (1 if sx < 0 else 0), cy + sy + 1))

    if not pts_set:
        return

    min_y = min(p[1] for p in pts_set)
    max_y = max(p[1] for p in pts_set)
    min_x = min(p[0] for p in pts_set)
    max_x = max(p[0] for p in pts_set)
    span_y = max(1, max_y - min_y)
    span_x = max(1, max_x - min_x)

    for px_x, px_y in pts_set:
        ny = (px_y - min_y) / span_y
        nx = (px_x - min_x) / span_x
        # Top-left lighting vector + internal leaf-clump texture ridges
        light = (1.0 - ny) * 0.62 + (1.0 - nx) * 0.38 + 0.14 * tone
        tex = ((px_x * 3 + px_y * 5 + seed) % 5) * 0.04 - 0.08
        lv = light + tex

        is_bottom_edge = (px_y, px_x) and ((px_x, px_y + 1) not in pts_set)
        is_right_edge = (px_x + 1, px_y) not in pts_set

        if is_bottom_edge and ny > 0.62:
            col = ink[0] if ny > 0.82 else fol[0]
        elif is_right_edge and nx > 0.72 and ny > 0.45:
            col = fol[0] if tone <= 0 else fol[1]
        elif lv > 0.80:
            col = tel[4] if cyan_rim else (fol[5] if (px_x + px_y) % 2 == 0 else mos[4])
        elif lv > 0.64:
            col = fol[4] if (px_x + seed) % 2 == 0 else mid[4]
        elif lv > 0.46:
            col = fol[3] if (px_x + px_y) % 3 != 0 else mid[3]
        elif lv > 0.28:
            col = fol[2] if (px_y + seed) % 2 == 0 else mid[1]
        else:
            col = fol[1] if (px_x + px_y) % 2 == 0 else fol[0]
        c.px(px_x, px_y, col)


def make_yok_tree() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ink = R["ink"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    red = R["red"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # --- 1) Ground Shadow, Mossy Forest Bed & Sprawling Gnarled Root Buttresses (y=46..62) ---
    c.ellipse(31.5, 56.5, 25.0, 5.5, asp[0])
    draw_moss_clump(c, 16, 56, 7, 3, seed=2)
    draw_moss_clump(c, 47, 56, 7, 3, seed=7)
    draw_moss_clump(c, 31, 59, 9, 2, seed=5)

    # Back-tier canopy shadow clusters behind upper boughs (deep forest depth)
    back_clusters = [
        (16, 17, 6, 1, -1), (30, 12, 7, 2, -1), (46, 17, 6, 3, -1),
        (11, 25, 5, 4, -1), (52, 24, 5, 5, -1), (25, 23, 6, 6, -1), (39, 23, 6, 7, -1),
    ]
    for bcx, bcy, bsc, bsd, btn in back_clusters:
        draw_organic_leaf_puff(c, bcx, bcy, scale=bsc, seed=bsd, tone=btn, cyan_rim=False)

    # --- 2) Twisted Ancient Trunk, Gnarled Limbs & Glowing Spirit Hollow (y=22..61) ---
    # Thick sinuous trunk silhouette tapering and twisting upward
    for y in range(25, 56):
        sway = int(round(1.8 * math.sin((y - 26) / 4.5)))
        half_w = int(round(5.5 + max(0, (y - 36)) * 0.42))
        x_left = 31 + sway - half_w
        x_right = 31 + sway + half_w
        for x in range(x_left, x_right + 1):
            rel = (x - x_left) / max(1, x_right - x_left)
            # Deep twisted bark furrows running diagonally down the trunk
            furrow = ((x * 2 + y) % 5 == 0)
            if x == x_left or x == x_right:
                col = dwd[0]
            elif furrow:
                col = dwd[1] if rel < 0.6 else dwd[0]
            elif rel < 0.28:
                col = ced[3] if (y % 3 != 0) else wod[4]
            elif rel < 0.58:
                col = wod[3] if (x + y) % 2 == 0 else dwd[3]
            elif rel < 0.82:
                col = dwd[2]
            else:
                col = dwd[1]
            c.px(x, y, col)

    # Claw-like gnarled root buttresses splaying out over mossy ground (y=49..61)
    root_paths = [
        [(24, 50), (19, 53), (13, 56), (8, 58)],
        [(26, 52), (22, 56), (18, 60)],
        [(31, 53), (30, 57), (28, 61)],
        [(35, 52), (38, 57), (41, 61)],
        [(38, 50), (44, 53), (50, 56), (55, 58)],
    ]
    for rpath in root_paths:
        for i in range(len(rpath) - 1):
            x0, y0 = rpath[i]
            x1, y1 = rpath[i + 1]
            c.line(x0, y0, x1, y1, wod[4] if x0 < 33 else wod[3])
            c.line(x0, y0 + 1, x1, y1 + 1, dwd[2])
            c.line(x0, y0 + 2, x1, y1 + 2, dwd[0])

    # Creeping moss veins on lower trunk & roots
    draw_moss_clump(c, 24, 51, 3, 2, seed=11)
    draw_moss_clump(c, 38, 53, 3, 2, seed=13)

    # Dark spirit hollow shrine cavity in lower trunk (x=28..35, y=42..52) with tiny hokora offering & cyan glow
    c.ellipse(31.5, 47.5, 3.6, 4.8, dwd[0])
    c.ellipse(31.5, 47.8, 2.6, 3.8, kur[0])
    # Tiny glowing spirit eyes / blue flame inside the ancient tree hollow!
    c.px(30, 47, gls[6])
    c.px(33, 47, gls[6])
    c.px(31, 49, tel[4])
    c.px(32, 49, gls[4])

    # Reaching crooked upper limbs branching visibly through canopy gaps (y=17..32)
    limbs = [
        ((28, 29), (19, 25), (11, 22)),
        ((29, 26), (23, 19), (17, 14)),
        ((32, 25), (32, 17), (31, 11)),
        ((34, 26), (41, 19), (47, 14)),
        ((35, 29), (45, 25), (53, 23)),
    ]
    for p0, p1, p2 in limbs:
        c.line(p0[0], p0[1], p1[0], p1[1], wod[3])
        c.line(p0[0], p0[1] + 1, p1[0], p1[1] + 1, dwd[1])
        c.line(p1[0], p1[1], p2[0], p2[1], wod[3])
        c.line(p1[0], p1[1] + 1, p2[0], p2[1] + 1, dwd[0])

    # --- 3) Sacred Shimenawa Rope & Ofuda Wrapping the Twisted Trunk Waist (y=36..41) ---
    for x in range(24, 39):
        ry = 37 + (1 if 28 <= x <= 34 else 0)
        twist = (x // 2) % 2
        c.px(x, ry, yel[4] if twist == 0 else cha[6])
        c.px(x, ry + 1, yel[2] if twist == 0 else cha[4])
    draw_shide(c, 26, 39, length=4, flip=False)
    draw_ofuda(c, 31, 39, h=4, glowing=True)
    draw_shide(c, 36, 39, length=4, flip=True)

    # --- 4) Layered Multi-Lobed Irregular Foliage Clusters (Mid & Crown Tiers, with Air/Branch Gaps!) ---
    mid_and_crown_puffs = [
        # Lower outer overhanging bough clusters (leaving central trunk & lower limbs exposed)
        (9, 23, 5, 10, 0, True),
        (17, 25, 5, 12, 0, False),
        (46, 25, 5, 14, 0, False),
        (54, 23, 5, 16, 0, True),
        # Mid-crown sculpted irregular clusters
        (14, 15, 6, 18, 1, True),
        (25, 17, 5, 20, 1, False),
        (38, 17, 5, 22, 0, False),
        (49, 15, 6, 24, 0, True),
        # Upper crown multi-lobed peaks (asymmetric silhouette)
        (22, 9, 6, 26, 2, False),
        (33, 7, 6, 28, 2, False),
        (42, 10, 5, 30, 1, False),
        (29, 13, 5, 32, 1, False),
    ]
    for pcx, pcy, psc, psd, ptn, pcyn in mid_and_crown_puffs:
        draw_organic_leaf_puff(c, pcx, pcy, scale=psc, seed=psd, tone=ptn, cyan_rim=pcyn)

    # Hanging ghostly moss/vine beards dangling from lower gnarled boughs
    for vx, vy0, vl in ((11, 28, 5), (18, 30, 4), (45, 30, 5), (53, 28, 4)):
        for dy in range(vl):
            c.px(vx, vy0 + dy, mos[2] if dy < 2 else fol[1])

    # --- 5) Five Eerie Blue Hitodama / Kitsunebi Spirit Wisps Orbiting the Ancient Tree ---
    draw_wisp(c, 9, 34, size=2, sway=-1)
    draw_wisp(c, 54, 33, size=2, sway=1)
    draw_wisp(c, 15, 9, size=1, sway=-1)
    draw_wisp(c, 51, 9, size=1, sway=1)
    draw_wisp(c, 21, 43, size=1, sway=-1)

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-yok-lnt (2x3 = 32x48, Class A)
# 푸른 혼불 타오르는 이끼 낀 석등롱 한 쌍
# Mossy forest stone lantern glowing with eerie pale-cyan spirit fire instead of amber flame.
# ---------------------------------------------------------------------------
def draw_spirit_lantern(
    c: Canvas,
    cx: int,
    y_base: int,
    tall: bool,
) -> None:
    """Carved mossy granite stone lantern glowing with pale-cyan spirit fire."""
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    mos = R["moss"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    if tall:
        # Tall foreground Kasuga/Ishidoro stone lantern (height ~38px)
        c.ellipse(cx + 0.5, y_base + 1.0, 7.5, 2.2, asp[0])
        # Kiso hexagonal pedestal base (y_base-5 .. y_base)
        c.rect(cx - 6, y_base - 4, cx + 6, y_base, stn[0])
        c.rect(cx - 5, y_base - 5, cx + 5, y_base - 1, stn[2])
        c.hline(cx - 5, cx + 3, y_base - 5, stn[4])
        draw_moss_clump(c, cx - 4, y_base - 1, 2, 1, seed=1)

        # Sao cylindrical stone pillar shaft (y_base-17 .. y_base-6)
        c.rect(cx - 2, y_base - 17, cx + 2, y_base - 6, stn[0])
        c.vline(cx - 1, y_base - 17, y_base - 6, stn[4])
        c.vline(cx, y_base - 17, y_base - 6, stn[3])
        c.vline(cx + 1, y_base - 17, y_base - 6, stn[1])
        # Nodal stone ring & sealing paper tag on pillar
        c.hline(cx - 3, cx + 3, y_base - 12, stn[3])
        draw_ofuda(c, cx - 1, y_base - 11, h=4, glowing=False)

        # Chudai carved lotus platform under firebox (y_base-20 .. y_base-18)
        c.rect(cx - 5, y_base - 20, cx + 5, y_base - 18, stn[0])
        c.hline(cx - 5, cx + 4, y_base - 20, tel[3])  # cyan spirit reflection on top ledge!
        c.hline(cx - 4, cx + 4, y_base - 19, stn[3])

        # Hibukuro firebox chamber glowing with pale-cyan spirit flame (y_base-27 .. y_base-21)
        c.rect(cx - 4, y_base - 27, cx + 4, y_base - 21, stn[0])
        c.vline(cx - 4, y_base - 27, y_base - 21, stn[3])
        c.vline(cx + 4, y_base - 27, y_base - 21, stn[1])
        c.vline(cx, y_base - 27, y_base - 21, stn[2])  # central stone mullion
        # Twin glowing cyan spirit-fire windows
        for wx0, wx1 in ((cx - 3, cx - 1), (cx + 1, cx + 3)):
            c.rect(wx0, y_base - 26, wx1, y_base - 22, gls[3])
            c.rect(wx0, y_base - 25, wx1, y_base - 22, tel[4])
            c.px((wx0 + wx1) // 2, y_base - 24, gls[6])
            c.px((wx0 + wx1) // 2, y_base - 23, cwh[5])

        # Kasa wide curved hexagonal pagoda stone roof (y_base-33 .. y_base-28)
        roof_rows = [
            (y_base - 28, 7, stn[1], stn[3]),
            (y_base - 29, 7, stn[2], stn[4]),
            (y_base - 30, 6, stn[2], stn[4]),
            (y_base - 31, 4, stn[3], stn[5]),
            (y_base - 32, 3, stn[3], stn[5]),
        ]
        for ry, rw, dark_c, lit_c in roof_rows:
            c.hline(cx - rw, cx + rw, ry, stn[0])
            if rw > 1:
                c.hline(cx - rw + 1, cx, ry, lit_c)
                c.hline(cx + 1, cx + rw - 1, ry, dark_c)
        # Upturned warabite corner eaves
        c.px(cx - 7, y_base - 29, stn[4])
        c.px(cx + 7, y_base - 29, stn[2])
        # Moss blanket over the stone roof slope
        draw_moss_clump(c, cx - 3, y_base - 30, 3, 1, seed=4)
        draw_moss_clump(c, cx + 4, y_base - 29, 2, 1, seed=8)

        # Hoju sacred lotus-bud finial (y_base-36 .. y_base-33)
        c.rect(cx - 1, y_base - 35, cx + 1, y_base - 33, stn[2])
        c.px(cx - 1, y_base - 35, stn[5])
        c.px(cx, y_base - 36, mos[3])
    else:
        # Smaller recessed companion stone lantern at right-rear (height ~23px)
        c.ellipse(cx + 0.5, y_base + 1.0, 5.2, 1.8, asp[0])
        # Squat pedestal & short shaft
        c.rect(cx - 4, y_base - 3, cx + 4, y_base, flg[0])
        c.hline(cx - 3, cx + 2, y_base - 3, flg[3])
        c.rect(cx - 2, y_base - 9, cx + 2, y_base - 4, flg[1])
        c.vline(cx - 1, y_base - 9, y_base - 4, flg[3])
        c.hline(cx - 4, cx + 4, y_base - 10, tel[3])

        # Firebox glowing with cyan spirit flame (y_base-15 .. y_base-11)
        c.rect(cx - 3, y_base - 15, cx + 3, y_base - 11, kur[1])
        c.rect(cx - 2, y_base - 14, cx + 2, y_base - 12, tel[4])
        c.px(cx, y_base - 13, cwh[5])
        c.px(cx - 1, y_base - 13, gls[6])

        # Broad mossy umbrella cap (y_base-19 .. y_base-16) + finial
        for ry, rw in ((y_base - 16, 5), (y_base - 17, 5), (y_base - 18, 3), (y_base - 19, 2)):
            c.hline(cx - rw, cx + rw, ry, flg[0])
            if rw >= 2:
                c.hline(cx - rw + 1, cx, ry, stn[3])
                c.hline(cx + 1, cx + rw - 1, ry, flg[2])
        draw_moss_clump(c, cx + 1, y_base - 17, 3, 1, seed=6)
        c.px(cx, y_base - 20, stn[4])


def make_yok_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]

    # Mossy forest stepping stone & fern tuft between the paired lanterns
    draw_moss_clump(c, 16, 40, 5, 2, seed=3)
    c.px(25, 41, fol[3])
    c.px(26, 40, mos[4])

    # Rear-right smaller mossy spirit lantern first (depth-sorted behind foreground lantern)
    draw_spirit_lantern(c, cx=23, y_base=38, tall=False)

    # Foreground-left tall mossy shrine spirit lantern
    draw_spirit_lantern(c, cx=11, y_base=44, tall=True)

    # Floating cyan spirit ember motes & small wisp escaping from the lantern pair
    draw_wisp(c, 22, 13, size=1, sway=1)
    c.px(4, 15, gls[6])
    c.px(18, 8, tel[4])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-yok-seal (3x3 = 48x48, Class A)
# 시메나와·부적 봉인된 거대 요괴 바위(셋쇼세키)
# Cracked dark volcanic boulder bound tightly in thick braided straw rope and glowing talismans.
# ---------------------------------------------------------------------------
def make_yok_seal() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    trm = R["tarmac"]
    mos = R["moss"]
    yel = R["yellow"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    red = R["red"]
    whi = R["white"]

    # Ground contact shadow & scorched dark volcanic scree bed (y=36..46)
    c.ellipse(23.5, 40.5, 20.0, 5.2, asp[0])
    for sx, sy, sr in ((7, 41, 2), (39, 41, 2), (13, 44, 2), (34, 43, 2)):
        c.ellipse(sx, sy, sr, 1.3, kur[1])
        c.px(sx - 1, sy, stn[2])
    draw_moss_clump(c, 9, 39, 3, 1, seed=2)
    draw_moss_clump(c, 38, 40, 3, 1, seed=5)

    # --- 1) Craggy Angular Volcanic Killing-Stone (Sessho-seki) Facets (x=6..41, y=6..42) ---
    # Base dark obsidian-basalt silhouette polygon
    boulder_outline = [
        (18, 6), (28, 5), (35, 10), (40, 19), (41, 31),
        (37, 39), (29, 42), (16, 42), (9, 38), (6, 28),
        (8, 17), (13, 10),
    ]
    c.poly(boulder_outline, kur[0])

    # Sculpted 3/4 angular volcanic planes (top-left lit, dark lower-right crags)
    # Sunlit upper-left crown & shoulder facet
    c.poly([(18, 7), (27, 6), (26, 15), (16, 19), (10, 16), (14, 10)], stn[2])
    c.poly([(18, 7), (25, 7), (22, 12), (14, 13)], stn[3])
    # Mid-left sunlit cliff face
    c.poly([(9, 17), (17, 19), (19, 31), (11, 36), (7, 28)], kur[3])
    c.poly([(9, 18), (14, 19), (14, 27), (8, 26)], stn[2])
    # Central front boulder plane
    c.poly([(18, 18), (31, 16), (33, 33), (27, 40), (16, 40), (18, 30)], kur[2])
    # Shadowed right volcanic crag facet
    c.poly([(28, 7), (34, 11), (39, 20), (39, 31), (35, 38), (30, 34), (30, 16)], kur[1])
    c.poly([(33, 19), (39, 21), (39, 31), (34, 36)], trm[0])

    # Crisp angular rock ridge highlights & pitted volcanic texture
    c.line(18, 7, 16, 19, stn[4])
    c.line(10, 16, 17, 19, stn[3])
    c.line(27, 6, 30, 16, kur[4])
    for px_x, px_y in ((13, 22), (15, 34), (21, 37), (35, 24), (36, 29), (25, 11)):
        c.px(px_x, px_y, kur[0])

    # --- 2) Menacing Glowing Yokai Fissure Cracking Open Through the Boulder Core ---
    # Deep glowing fracture running from (23, 8) -> (24, 22) -> (21, 36) with side branch to (31, 27)
    fissure_core = [
        (23, 9), (23, 10), (24, 11), (24, 12), (25, 13), (24, 14), (24, 15),
        (23, 16), (23, 17), (24, 18), (24, 19), (23, 20), (23, 21),
        (22, 25), (22, 26), (23, 27), (22, 28), (21, 29), (21, 30),
        (22, 31), (21, 32), (20, 33), (20, 34), (21, 35), (20, 36),
        # Side fracture branch
        (25, 19), (26, 20), (28, 21), (27, 27), (29, 28), (30, 29),
    ]
    for fx, fy in fissure_core:
        c.px(fx - 1, fy, tel[1])
        c.px(fx + 1, fy, gls[2])
    for idx, (fx, fy) in enumerate(fissure_core):
        c.px(fx, fy, cwh[5] if idx % 3 == 0 else (gls[6] if idx % 2 == 0 else tel[4]))

    # --- 3) Heavy Criss-Crossed Braided Shimenawa Binding Ropes & Central Knot ---
    # Diagonal binding rope from upper-left shoulder (10, 14) to lower-right flank (38, 32)
    for step in range(29):
        rx = 10 + step
        ry = int(round(14 + step * (18.0 / 28.0)))
        tw = (step // 2) % 2
        c.px(rx, ry, yel[4] if tw == 0 else cha[6])
        c.px(rx, ry + 1, cha[4] if tw == 0 else yel[2])

    # Thick horizontal main shimenawa belt wrapping tightly across (x=6..40, y=22..25)
    for x in range(7, 41):
        norm = (x - 23.5) / 17.0
        ry = int(round(24.2 - 1.8 * (norm * norm)))
        tw = (x // 2) % 2
        c.px(x, ry - 1, kur[0])
        c.px(x, ry, yel[5] if (tw == 0 and x < 30) else (yel[4] if tw == 0 else cha[6]))
        c.px(x, ry + 1, cha[5] if tw == 0 else yel[3])
        c.px(x, ry + 2, yel[1])

    # Massive sacred binding knot (agemaki-musubi) right over the central fissure (x=21..26, y=21..26)
    c.rect(21, 21, 26, 26, cha[4])
    c.rect(22, 22, 25, 25, yel[4])
    c.px(22, 22, yel[5])
    c.px(24, 23, cha[7])
    c.px(23, 24, red[3])  # red sealing cord core

    # --- 4) Plastering of Glowing & Vermilion Ofuda Sealing Talismans + Shide ---
    # Talismans pasted directly across the glowing cracks & dangling from the binding ropes
    draw_ofuda(c, 22, 12, h=5, glowing=True)
    draw_ofuda(c, 14, 25, h=6, glowing=False)
    draw_ofuda(c, 26, 26, h=6, glowing=True)
    draw_ofuda(c, 33, 24, h=5, glowing=False)
    draw_shide(c, 11, 25, length=4, flip=False)
    draw_shide(c, 20, 27, length=5, flip=False)
    draw_shide(c, 30, 26, length=4, flip=True)
    draw_shide(c, 37, 23, length=4, flip=True)

    # Diagonal paper seal slapped over upper-right crack
    for d in range(5):
        c.px(27 + d, 13 + (d // 2), whi[6] if d != 2 else red[3])
        c.px(27 + d, 14 + (d // 2), cwh[4])

    # Leaking eerie cyan yokai miasma wisps escaping near top & left of boulder
    draw_wisp(c, 25, 5, size=1, sway=1)
    draw_wisp(c, 39, 13, size=1, sway=1)

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-yok-stat (2x3 = 32x48, Class A)
# 이끼 뒤덮인 정체불명 여우·텐구 고대 석상
# Weathered forest stone spirit statue half-covered in ivy with gleaming amber eyes.
# ---------------------------------------------------------------------------
def make_yok_stat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    mos = R["moss"]
    fol = R["foliage"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 12.0, 2.8, asp[0])

    # --- 1) Tiered Weathered Mossy Stone Plinth (x=4..27, y=33..44) ---
    c.rect(4, 38, 27, 44, stn[0])
    c.rect(5, 37, 26, 43, flg[1])
    c.hline(5, 23, 37, stn[3])
    # Upper chamfered plinth slab (x=6..25, y=33..37)
    c.rect(6, 33, 25, 37, stn[0])
    c.rect(7, 33, 24, 36, stn[2])
    c.hline(7, 22, 33, stn[4])
    # Weather cracks & faded sealing ofuda stuck on plinth front
    c.vline(11, 39, 42, stn[0])
    draw_ofuda(c, 15, 38, h=5, glowing=False)
    draw_moss_clump(c, 7, 42, 3, 2, seed=2)
    draw_moss_clump(c, 23, 41, 4, 2, seed=7)

    # --- 2) Sweeping Kitsune Stone Tail Curving Up Behind Right Flank (x=21..27, y=18..33) ---
    tail_poly = [(20, 32), (25, 32), (27, 25), (26, 19), (23, 17), (21, 22)]
    c.poly(tail_poly, stn[0])
    c.poly([(21, 31), (24, 31), (26, 25), (25, 20), (23, 19), (22, 23)], flg[2])
    c.px(23, 18, stn[4])
    c.px(24, 19, stn[4])

    # --- 3) Seated Hybrid Kitsune-Tengu Spirit Body, Wing-Mantle & Tattered Red Bib (y=18..33) ---
    # Winged stone haori / feathered Tengu shoulders & seated haunches (x=7..23, y=18..33)
    c.poly([(10, 18), (21, 18), (23, 25), (22, 33), (8, 33), (7, 25)], stn[0])
    c.poly([(11, 19), (20, 19), (22, 25), (21, 32), (9, 32), (8, 25)], stn[2])
    # Top-left lit left wing-shoulder & forelegs
    c.vline(9, 21, 31, stn[4])
    c.vline(10, 21, 32, stn[3])
    c.vline(13, 25, 32, stn[3])  # left stone foreleg
    c.vline(14, 26, 32, stn[1])
    c.vline(17, 26, 32, stn[2])  # right stone foreleg
    c.vline(18, 25, 32, stn[0])
    # Stone claw paws & ancient sacred jewel/scroll held under left paw (x=11..14, y=31..33)
    c.rect(10, 31, 13, 32, stn[4])
    c.rect(17, 31, 20, 32, stn[2])
    c.ellipse(15.5, 30.5, 1.8, 1.5, stn[4])

    # Weathered tattered vermilion cloth shrine bib (maekake) draped over chest (x=11..19, y=19..26)
    c.poly([(10, 19), (20, 19), (18, 25), (15, 27), (12, 25)], mapl[0])
    c.poly([(11, 19), (19, 19), (17, 24), (15, 26), (13, 24)], red[2])
    c.hline(11, 16, 20, red[3])
    c.px(15, 25, stn[2])  # tattered notch in old cloth bib

    # --- 4) Enigmatic Kitsune-Tengu Sculpted Stone Head, Tokin Cap & Gleaming Amber Eyes (y=4..19) ---
    # Tall swept-back pointed fox ears (left x=8..11, right x=19..22, y=4..11)
    c.poly([(8, 4), (12, 9), (9, 11)], stn[0])
    c.line(9, 5, 10, 10, stn[4])
    c.px(10, 9, kur[1])
    c.poly([(22, 4), (21, 11), (18, 9)], stn[0])
    c.line(21, 5, 20, 10, stn[2])
    c.px(20, 9, kur[0])

    # Small hexagonal black-stone Tengu Tokin cap perched between the fox ears (x=14..17, y=6..9)
    c.rect(14, 6, 17, 9, kur[0])
    c.hline(14, 16, 6, kur[4])
    c.hline(14, 16, 7, kur[2])

    # Angular fox-tengu sculpted head & narrow projecting snout/beak ridge (x=9..21, y=9..18)
    c.poly([(10, 9), (20, 9), (22, 13), (18, 18), (12, 18), (8, 13)], stn[0])
    c.poly([(11, 10), (19, 10), (21, 13), (17, 17), (13, 17), (9, 13)], stn[2])
    # Sunlit top-left brow & central sharp Tengu/fox nose bridge
    c.hline(11, 17, 10, stn[4])
    c.vline(15, 11, 17, stn[4])
    c.vline(16, 12, 17, stn[1])
    c.px(15, 17, kur[1])  # carved snout tip

    # Fierce deeply-recessed eye sockets with GLEAMING SUPERNATURAL AMBER EYES!
    c.rect(11, 12, 13, 14, kur[0])
    c.rect(17, 12, 19, 14, kur[0])
    c.px(11, 13, org[5])
    c.px(12, 13, yel[5])
    c.px(12, 12, cha[7])
    c.px(18, 13, yel[5])
    c.px(19, 13, org[4])
    c.px(18, 12, org[5])

    # --- 5) Half-Draped Creeping Forest Ivy Vines & Velvet Moss Mantle ---
    # Thick moss cap over right ear/brow and creeping diagonally down right shoulder to plinth
    draw_moss_clump(c, 20, 10, 3, 2, seed=9)
    draw_moss_clump(c, 21, 21, 3, 3, seed=12)
    draw_moss_clump(c, 23, 33, 3, 2, seed=15)
    ivy_points = [
        (18, 11, mos[4]), (19, 12, fol[3]), (20, 15, mos[3]), (21, 16, fol[2]),
        (19, 17, mos[4]), (20, 18, fol[3]), (18, 22, mos[3]), (19, 23, fol[2]),
        (17, 25, mos[4]), (19, 27, fol[2]), (20, 29, mos[3]), (21, 30, fol[1]),
        (8, 33, mos[3]), (9, 35, fol[2]), (7, 36, mos[4]),
    ]
    for ix, iy, ic in ivy_points:
        c.px(ix, iy, ic)

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-yok-swd (2x3 = 32x48, Class A)
# 바위에 꽂힌 봉인의 고대 주술 카타나
# Mossy forest boulder pierced vertically by an ancient katana tied with white paper charms.
# ---------------------------------------------------------------------------
def make_yok_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow & forest ferns around boulder base (y=38..45)
    c.ellipse(15.5, 42.0, 12.8, 3.4, asp[0])
    # Small forest fern fronds peeking left and right of stone base
    for fx, fy, fc in (
        (4, 40, fol[3]), (3, 39, mos[4]), (5, 41, fol[2]),
        (27, 40, fol[2]), (28, 39, mos[3]), (26, 41, fol[1]),
    ):
        c.px(fx, fy, fc)

    # --- 1) Faceted Mossy Forest Granite Boulder (x=4..27, y=24..43) ---
    rock_poly = [
        (11, 24), (20, 24), (25, 28), (27, 35), (25, 42),
        (17, 43), (8, 43), (4, 38), (5, 30),
    ]
    c.poly(rock_poly, stn[0])
    # 3/4 Top rock table where katana pierces in (y=25..31)
    c.poly([(11, 25), (20, 25), (24, 29), (18, 32), (10, 31), (6, 29)], stn[3])
    c.poly([(11, 25), (17, 25), (15, 29), (8, 29)], stn[4])
    # Left lit front rock facet & right shadowed facet
    c.poly([(6, 30), (16, 32), (16, 42), (8, 42), (5, 37)], stn[2])
    c.poly([(17, 32), (24, 29), (26, 35), (24, 41), (17, 42)], flg[1])
    c.line(6, 29, 16, 32, stn[4])

    # Lush forest moss cushions clinging to the boulder shoulders & base
    draw_moss_clump(c, 8, 29, 3, 2, seed=4)
    draw_moss_clump(c, 22, 31, 3, 2, seed=9)
    draw_moss_clump(c, 12, 41, 4, 1, seed=6)

    # Braided straw shimenawa rope tied around boulder waist (y=34..36)
    for x in range(5, 27):
        ry = 35 + (1 if 11 <= x <= 20 else 0)
        tw = (x // 2) % 2
        c.px(x, ry, yel[4] if tw == 0 else cha[6])
        c.px(x, ry + 1, cha[4] if tw == 0 else yel[2])
    draw_shide(c, 9, 37, length=3, flip=False)
    draw_shide(c, 22, 37, length=3, flip=True)

    # Glowing spirit-seal fracture socket where blade pierces the stone crown (x=12..19, y=26..30)
    for sx, sy, sc in (
        (13, 27, tel[4]), (14, 28, gls[6]), (15, 28, cwh[5]), (16, 28, cwh[5]),
        (17, 28, gls[6]), (18, 27, tel[4]), (12, 28, gls[4]), (19, 29, tel[3]),
        (15, 29, gls[5]), (16, 30, tel[4]),
    ):
        c.px(sx, sy, sc)

    # --- 2) Vertically Piercing Ancient Ritual Katana (x=11..20, y=2..28) ---
    # Forged steel blade plunging vertically into the boulder socket (x=14..17, y=15..27)
    for y in range(15, 28):
        c.px(14, y, kur[0])
        c.px(15, y, cwh[5] if y % 3 != 0 else stl[6])  # razor-sharp lit edge & spirit-hamon sheen
        c.px(16, y, gls[5] if y % 2 == 0 else stl[4])  # mystic cyan temper shimmer along ridge
        c.px(17, y, kur[1])

    # Brass Habaki blade collar (y=14..15) & Ornate Antique Bronze Hexagram Tsuba Guard (x=11..20, y=12..13)
    c.rect(14, 14, 17, 15, cha[6])
    c.px(15, 14, yel[5])
    c.rect(11, 12, 20, 13, kur[0])
    c.hline(12, 19, 12, cha[7])
    c.hline(12, 18, 13, org[4])
    c.px(11, 12, yel[5])
    c.px(20, 13, cha[4])

    # Ancient Diamond-Braided Tsuka Hilt (x=14..17, y=2..11)
    for y in range(2, 12):
        c.px(14, y, kur[0])
        c.px(17, y, kur[0])
        if y == 2:
            # Golden Kashira pommel cap
            c.px(15, y, yel[5])
            c.px(16, y, cha[7])
        elif y == 11:
            # Golden Fuchi collar above tsuba
            c.px(15, y, cha[7])
            c.px(16, y, org[4])
        else:
            diam = (y % 2 == 0)
            c.px(15, y, whi[5] if diam else nav[3])
            c.px(16, y, nav[2] if diam else kur[2])
            if y == 6:
                c.px(15, y, org[5])  # golden menuki ornament under silk wrap

    # --- 3) Tied Crimson Cords, Fluttering White Paper Ofuda & Shide Charms ---
    # Red braided sageo/ritual knot tied around habaki/tsuba (y=13..15) trailing left & right
    c.px(13, 14, red[4])
    c.px(12, 15, red[3])
    c.px(18, 14, red[3])
    c.px(19, 15, red[2])

    # Left trailing paper charm & shide (x=8..12, y=15..23)
    draw_shide(c, 10, 15, length=5, flip=True)
    draw_ofuda(c, 11, 17, h=5, glowing=True)
    # Right trailing paper ofuda charms fluttering in forest breeze (x=19..23, y=15..23)
    draw_ofuda(c, 19, 16, h=6, glowing=False)
    draw_shide(c, 22, 15, length=4, flip=False)

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-yok-mir (2x2 = 32x32, Class A)
# 요괴 비추는 청동 신경(거울)·목재 받침
# Sacred polished circular bronze shrine mirror mounted on a carved dark cypress stand.
# ---------------------------------------------------------------------------
def make_yok_mir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow beneath cypress mirror stand (y=27..30)
    c.ellipse(15.5, 28.5, 11.5, 2.0, asp[0])

    # --- 1) Carved Dark Hinoki/Cypress Cradle Stand (Kagami-dai, x=5..26, y=15..29) ---
    # Stepped 3/4 footed base plinth (x=6..25, y=24..28)
    c.rect(6, 25, 25, 28, dwd[0])
    c.rect(7, 24, 24, 27, dwd[2])
    c.hline(7, 22, 24, wod[4])  # sunlit 3/4 top edge of cypress base
    c.hline(8, 23, 26, dwd[1])
    # Open arch cutout between carved bracket feet at y=28
    c.hline(11, 20, 28, asp[0])
    # Golden bronze corner & center fittings on base
    c.px(7, 27, cha[6])
    c.px(24, 27, cha[5])
    c.rect(15, 25, 16, 26, cha[7])

    # Upturned carved cloud-scroll cradle posts supporting the circular mirror (x=7..10, x=21..24, y=14..24)
    for side, px0 in (("L", 7), ("R", 22)):
        c.rect(px0, 15, px0 + 2, 24, dwd[0])
        c.vline(px0 + (0 if side == "L" else 1), 15, 23, wod[3] if side == "L" else dwd[2])
        c.px(px0 + (0 if side == "L" else 2), 14, cha[6])  # bronze finial tip

    # Hanging red silk cords & white shide paper streamers from outer cradle posts
    c.px(6, 16, red[3])
    draw_shide(c, 5, 17, length=4, flip=True)
    c.px(25, 16, red[3])
    draw_shide(c, 26, 17, length=4, flip=False)

    # --- 2) Circular Sacred Bronze Eight-Petal Mirror (Shinkyo, cx=15.5, cy=12.5, r=9.8) ---
    cx, cy = 15.5, 12.5
    for y in range(2, 24):
        for x in range(5, 27):
            dx = x - cx
            dy = (y - cy) * 1.03
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Subtle 8-lobed yatakagami sacred flower-rim scallop
            rim_r = 9.4 + 0.45 * math.cos(8 * ang)
            if r <= rim_r + 0.55:
                if r > rim_r - 0.35:
                    # Crisp dark outer bronze contour
                    c.px(x, y, dwd[0])
                elif r > 7.1:
                    # Ornate patinated antique bronze bezel with top-left gold sheen & verdigris accents
                    is_top_left = (dx + dy < -1.5)
                    is_stud = (int(round((ang + math.pi) / (math.pi / 4))) * (math.pi / 4)) and (
                        abs(((ang + math.pi) % (math.pi / 4)) - math.pi / 8) < 0.16 and 7.8 <= r <= 8.7
                    )
                    if is_stud:
                        col = yel[5] if is_top_left else cha[6]
                    elif is_top_left:
                        col = cha[7] if r < 8.2 else cha[5]
                    elif dx + dy > 4.0:
                        col = tel[1] if (x + y) % 3 == 0 else cha[3]
                    else:
                        col = tel[2] if (x * 3 + y) % 5 == 0 else cha[4]
                    c.px(x, y, col)
                elif r > 6.3:
                    # Inner raised bronze bezel ring
                    c.px(x, y, kur[0] if dx + dy < 0 else cha[6])
                else:
                    # Deep mystic reflective mirror glass/bronze face
                    diag = dx * 0.7 + dy * 0.9
                    if -4.5 <= diag <= -2.3:
                        col = gls[5]
                    elif -2.3 < diag <= -1.0:
                        col = cwh[5]  # crisp specular mirror reflection band
                    elif -1.0 < diag <= 1.2:
                        col = gls[3]
                    else:
                        col = gls[2] if (x + y) % 2 == 0 else gls[1]
                    c.px(x, y, col)

    # Eerie glowing kitsune-yokai spirit silhouette & eyes faintly reflected inside the mirror!
    yokai_reflection = [
        # Pointed fox-spirit ears & glowing cyan/gold eyes inside the mirror face
        (14, 9, tel[4]), (18, 9, tel[4]),
        (14, 10, gls[5]), (15, 10, tel[3]), (17, 10, tel[3]), (18, 10, gls[5]),
        (14, 11, tel[3]), (15, 11, yel[5]), (16, 11, tel[2]), (17, 11, yel[5]), (18, 11, tel[3]),
        (15, 12, tel[4]), (16, 12, gls[6]), (17, 12, tel[4]),
        (16, 13, cwh[5]),
    ]
    for rx, ry, rc in yokai_reflection:
        c.px(rx, ry, rc)

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-yok-braz (2x2 = 32x32, Class A)
# 에메랄드 영기 피어오르는 주술 청동 화로
# Ornate dark bronze brazier emitting swirling luminous pale-teal spiritual mist.
# ---------------------------------------------------------------------------
def make_yok_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow & octagonal carved dark stone plinth (x=5..26, y=25..30)
    c.ellipse(15.5, 29.0, 11.5, 2.2, asp[0])
    c.rect(7, 26, 24, 29, stn[0])
    c.rect(8, 25, 23, 28, stn[2])
    c.hline(8, 21, 25, stn[3])

    # --- 1) Ornate Patinated Dark-Bronze Tripod/Claw-Foot Cauldron Body (x=4..27, y=14..28) ---
    # Sculpted bronze beast-claw feet resting on stone plinth (left x=8..10, center-front x=15..16, right x=21..23)
    for lx, lit in ((8, True), (15, True), (22, False)):
        c.rect(lx, 24, lx + 1, 27, dwd[0])
        c.px(lx, 25, cha[5] if lit else cha[3])
        c.px(lx, 27, cha[6] if lit else cha[4])

    # Rounded dark verdigris-bronze cauldron belly (cx=15.5, cy=20.0, rx=9.6, ry=5.6)
    for y in range(15, 26):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.5
            dy = (y - 20.0) / 5.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.80:
                    col = dwd[0]
                elif dx < -0.35 and dy < 0.25:
                    col = cha[5] if (x + y) % 2 == 0 else tel[2]  # top-left patinated bronze gleam
                elif dx < 0.15:
                    col = tel[1] if (x * 2 + y) % 3 == 0 else cha[3]
                else:
                    col = tel[0] if (x + y) % 2 == 0 else dwd[1]
                c.px(x, y, col)

    # Engraved bronze fretwork band & ritual red-corded mini ofuda across cauldron belly (y=20..21)
    for x in range(8, 24):
        c.px(x, 20, red[3] if x % 3 == 0 else (cha[6] if x < 16 else cha[4]))
    draw_ofuda(c, 15, 21, h=4, glowing=False)

    # Twin lion-head bronze ring handles on left (x=4..6) and right (x=25..27, y=18..21)
    c.rect(4, 18, 6, 21, cha[6])
    c.px(5, 19, kur[0])
    c.px(4, 18, yel[5])
    c.rect(25, 18, 27, 21, cha[4])
    c.px(26, 19, kur[0])
    c.px(27, 18, cha[5])

    # --- 2) 3/4 Open Bronze Rim & Glowing Emerald-Jade Spirit Coals (cx=15.5, cy=15.5) ---
    c.ellipse(15.5, 15.5, 9.6, 3.8, dwd[0])
    c.ellipse(15.5, 15.5, 8.7, 3.1, cha[5])
    c.ellipse(15.5, 15.6, 7.6, 2.4, kur[0])  # dark ritual incense ash bed
    # Glowing emerald & pale-teal spirit embers inside ash bowl
    ember_pts = [
        (11, 15, fol[3]), (12, 15, fol[5]), (13, 16, tel[4]), (14, 15, fol[6]),
        (15, 15, cwh[5]), (16, 15, tel[5]), (17, 16, fol[5]), (18, 15, tel[4]),
        (19, 15, fol[4]), (14, 16, grn[4]), (16, 16, fol[6]), (12, 16, tel[3]),
    ]
    for ex, ey, ec in ember_pts:
        c.px(ex, ey, ec)
    # Front rim specular highlight catching emerald glow from above
    c.hline(10, 20, 18, tel[3])
    c.hline(12, 18, 18, cha[6])

    # --- 3) Swirling Luminous Pale-Teal & Emerald Spiritual Mist Rising Above Brazier (y=1..15) ---
    # Primary S-curved spiritual mist ribbon rising from center coals (y=2..14)
    for y in range(2, 15):
        t = (14 - y) / 12.0
        cx_m = int(round(15.5 + 3.2 * math.sin(t * math.pi * 1.65)))
        half_w = 2 if 4 <= y <= 12 else 1
        for dx in range(-half_w, half_w + 1):
            x = cx_m + dx
            if abs(dx) == half_w:
                col = tel[2] if dx > 0 else fol[4]
            elif dx == 0:
                col = tel[5] if y % 2 == 0 else fol[6]
            else:
                col = tel[4] if dx < 0 else fol[5]
            c.px(x, y, col)
        if y in (5, 9, 13):
            c.px(cx_m, y, cwh[5])

    # Secondary counter-swirling pale-teal mist tendril (y=4..14)
    second_tendril = [
        (12, 14, tel[3]), (11, 13, tel[4]), (10, 12, fol[5]), (10, 11, tel[5]),
        (11, 10, tel[4]), (12, 9, fol[4]), (19, 13, fol[4]), (20, 12, tel[4]),
        (21, 11, tel[5]), (21, 10, fol[5]), (20, 9, tel[3]), (19, 7, tel[4]),
        (18, 6, tel[5]), (17, 5, fol[5]), (14, 3, tel[4]), (15, 1, tel[5]),
    ]
    for mx, my, mc in second_tendril:
        c.px(mx, my, mc)

    # Floating luminous jade/cyan spirit sparks around the rising mist
    for sx, sy, sc in ((8, 9, tel[5]), (23, 8, fol[6]), (11, 5, gls[6]), (21, 4, tel[5])):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-yok-sig (3x3 = 48x48, Class C, decal: true)
# 바닥에 그려진 빛나는 음양사 오망성 진(바닥)
# Walkable dark flagstone etched with a crisp glowing pale-blue onmyoji five-star ward.
# ---------------------------------------------------------------------------
def make_yok_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    flg = R["flagstone"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    mos = R["moss"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]

    cx, cy = 23.5, 23.5

    # --- 1) Walkable Fitted Ancient Dark Flagstone Ritual Pavement Disc (Flush Class C Decal) ---
    for y in range(1, 47):
        for x in range(1, 47):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Subtle 12-stone bevelled octagonal/circular courtyard slab perimeter (no harsh bounding box!)
            max_r = 21.3 + 0.55 * math.cos(8 * ang) + 0.3 * math.sin(5 * ang)
            if r <= max_r:
                if r > max_r - 1.0:
                    # Flush sunken outer stone chamfer & tiny moss pockets
                    col = mos[1] if ((x * 5 + y * 3) % 7 == 0) else asp[0]
                elif r > max_r - 2.0:
                    # Top-left lit bevelled stone rim vs bottom-right recessed stone edge
                    col = flg[3] if (dx + dy < 0) else kur[1]
                else:
                    # Fitted dark flagstone blocks with subtle calm radial/grid mortar joints
                    is_seam = (
                        (abs(x - 24) == 0 and r > 18.2)
                        or (abs(y - 24) == 0 and r > 18.2)
                        or (y in (11, 36) and abs(dx) > 10)
                        or (x in (11, 36) and abs(dy) > 10)
                    )
                    if is_seam:
                        col = asp[0]
                    else:
                        n = (x * 7 + y * 11) % 13
                        if n == 0:
                            col = flg[2] if (dx + dy < 4) else flg[1]
                        elif n in (1, 2):
                            col = kur[2]
                        else:
                            col = flg[1] if (dx + dy < 6) else asp[1]
                c.px(x, y, col)

    # Small flat moss crevices tucked into a few outer flagstone joints
    for mx, my in ((8, 12), (9, 11), (38, 10), (39, 11), (10, 37), (11, 38), (37, 38), (36, 39)):
        c.px(mx, my, mos[2] if (mx + my) % 2 == 0 else mos[3])

    # --- 2) Etched Concentric Onmyoji Ritual Circles & Eight Trigram Rune Ticks ---
    # First pass: subtle azure glow aura inside carved stone grooves
    for y in range(3, 45):
        for x in range(3, 45):
            r = math.hypot(x - cx, y - cy)
            if 17.6 <= r <= 19.6 or 14.3 <= r <= 16.1:
                if c.get_alpha(x, y) == 255:
                    c.px(x, y, blu[1] if (r < 18.1 or r > 19.1) and (r < 14.8 or r > 15.6) else gls[3])

    # Crisp glowing pale-blue outer circle (r=18.6) & inner circle (r=15.2)
    for deg in range(360):
        rad = math.radians(deg)
        ox = int(round(cx + 18.6 * math.cos(rad)))
        oy = int(round(cy + 18.6 * math.sin(rad)))
        ix = int(round(cx + 15.2 * math.cos(rad)))
        iy = int(round(cy + 15.2 * math.sin(rad)))
        c.px(ox, oy, gls[5] if deg % 15 != 0 else cwh[5])
        c.px(ix, iy, gls[6] if deg % 12 != 0 else cwh[5])

    # Eight compass Bagua / Sanskrit rune ticks etched in the ring corridor (r=16.9)
    for k in range(8):
        ang = k * (math.pi / 4.0) + math.pi / 8.0
        rx = int(round(cx + 16.9 * math.cos(ang)))
        ry = int(round(cy + 16.9 * math.sin(ang)))
        c.px(rx, ry, tel[5])
        c.px(rx + (1 if math.cos(ang) >= 0 else -1), ry, gls[4])

    # --- 3) Luminous Etched Five-Pointed Seimei-Kikyo Pentagram Ward ---
    star_verts: list[tuple[int, int]] = []
    for k in range(5):
        ang = -math.pi / 2.0 + k * (2.0 * math.pi / 5.0)
        vx = int(round(cx + 14.8 * math.cos(ang)))
        vy = int(round(cy + 14.8 * math.sin(ang)))
        star_verts.append((vx, vy))

    # Pass A: Carved stone glow halo along all 5 star chords
    for k in range(5):
        x0, y0 = star_verts[k]
        x1, y1 = star_verts[(k + 2) % 5]
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, blu[2])

    # Pass B: Razor-crisp glowing pale-blue/ice-white star chords
    for k in range(5):
        x0, y0 = star_verts[k]
        x1, y1 = star_verts[(k + 2) % 5]
        c.line(x0, y0, x1, y1, gls[6])

    # Highlight star intersections & vertices with bright ice-white spirit nodes
    for vx, vy in star_verts:
        c.px(vx, vy, cwh[5])

    # Central etched Yin-Yang (Taijitu) spirit seal inside the inner pentagon (cx=23.5, cy=23.5)
    c.ellipse(cx, cy, 3.2, 3.2, gls[5])
    for y in range(21, 27):
        for x in range(21, 27):
            dx = x - cx
            dy = y - cy
            if dx * dx + dy * dy <= 6.2:
                # S-divided light/dark yin-yang halves
                is_yang = (dx > 0.3 * math.sin(dy))
                c.px(x, y, cwh[5] if is_yang else blu[1])
    c.px(23, 22, blu[1])  # yin dot in upper yang lobe
    c.px(24, 25, cwh[5])  # yang dot in lower yin lobe

    # --- 4) Five Flat Pasted White Paper Ofuda Ward Slips at the 5 Outer Star Points ---
    for k in range(5):
        ang = -math.pi / 2.0 + k * (2.0 * math.pi / 5.0)
        px_o = int(round(cx + 19.0 * math.cos(ang)))
        py_o = int(round(cy + 19.0 * math.sin(ang)))
        if abs(math.cos(ang)) < 0.4:
            # Top vertex vertical flat paper slip
            c.rect(px_o, py_o - 1, px_o + 1, py_o + 1, whi[6])
            c.px(px_o, py_o, red[3])
        else:
            c.rect(px_o - 1, py_o, px_o + 1, py_o + 1, whi[6])
            c.px(px_o, py_o, red[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-yok-alt", 4, 3, "Class A", make_yok_alt),
    ("se-w03-yok-tori", 4, 4, "Class A", make_yok_tori),
    ("se-w03-yok-tree", 4, 4, "Class B", make_yok_tree),
    ("se-w03-yok-lnt", 2, 3, "Class A", make_yok_lnt),
    ("se-w03-yok-seal", 3, 3, "Class A", make_yok_seal),
    ("se-w03-yok-stat", 2, 3, "Class A", make_yok_stat),
    ("se-w03-yok-swd", 2, 3, "Class A", make_yok_swd),
    ("se-w03-yok-mir", 2, 2, "Class A", make_yok_mir),
    ("se-w03-yok-braz", 2, 2, "Class A", make_yok_braz),
    ("se-w03-yok-sig", 3, 3, "Class C (decal)", make_yok_sig),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 352
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b06 Yokai Forest & Onmyoji Wards (4x QA + 1x | sengoku-edo.json)",
        fill=(232, 240, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 42, 255),
            outline=(64, 82, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 60, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(94, 116, 136, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(36, 44, 56, 255),
            outline=(92, 112, 132, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(238, 244, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 182, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
