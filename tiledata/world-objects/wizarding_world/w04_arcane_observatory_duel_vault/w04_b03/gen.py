#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b03.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b03
Title: 마법 은행 금고·황금 저울·금화 수레·은행 창구 (10)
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
# 1. wz-w04-bnk-dsk (4x3 = 64x48, formClass C)
# Tall polished-marble and mahogany wizard bank teller desk with brass grille, ledger, and gold scales.
# ---------------------------------------------------------------------------
def make_bnk_dsk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]
    cwh = R["coolwhite"]
    grn = R["green"]
    tea = R["teal"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]

    # Rear dark mahogany teller workspace backdrop behind brass grille (x=7..56, y=8..21)
    c.rect(7, 8, 56, 21, dkw[1])

    # 3/4 Mahogany & Emerald-blotter High Counter Deck (y=19..28)
    c.poly([(6, 19), (57, 19), (60, 28), (3, 28)], wod[4])
    c.hline(6, 57, 19, ced[5])
    c.hline(3, 60, 28, ced[5])
    c.hline(4, 59, 29, dkw[1])
    # Two emerald leather desk blotters on counter deck
    c.poly([(11, 21), (27, 21), (28, 26), (10, 26)], tea[2])
    c.poly([(36, 21), (52, 21), (53, 26), (35, 26)], grn[2])

    # Props visible on counter deck:
    # Left window: Open heavy bank ledger + feather quill + coin stack
    c.rect(14, 22, 22, 25, cre[5])
    c.vline(18, 22, 25, wod[2])
    c.line(23, 24, 25, 20, wht[6])
    c.vline(11, 23, 25, yel[4])
    # Right window: Precision brass gold balance & stacked galleons
    c.vline(44, 17, 24, yel[4])
    c.hline(40, 48, 18, yel[4])
    c.px(40, 21, yel[3])
    c.px(48, 21, yel[3])
    c.rect(37, 23, 38, 25, yel[4])

    # Ornate Polished-Brass Teller Security Grille rising from counter mid-line (x=6..57, y=4..22)
    # Carved mahogany end & center pilasters (x=6..9, 30..33, 54..57)
    for px0 in (6, 30, 54):
        c.rect(px0, 5, px0 + 3, 23, wod[3])
        c.vline(px0, 5, 23, ced[4])
        c.hline(px0, px0 + 3, 4, yel[4])  # Brass finial cap
    # Upper arched brass cornice header
    c.rect(9, 5, 54, 7, ora[3])
    c.hline(9, 54, 5, yel[4])
    c.rect(26, 3, 37, 6, yel[4])  # Bank crest plaque at center top
    c.rect(28, 4, 35, 5, ora[3])

    # Vertical brass security bars with arched teller pass-through openings at bottom center of each bay
    for bay_x0 in (10, 34):
        for bx in range(bay_x0 + 1, bay_x0 + 19, 3):
            in_pass = (bay_x0 + 6 <= bx <= bay_x0 + 13)
            y_end = 15 if in_pass else 21
            c.vline(bx, 8, y_end, yel[4] if bx < 32 else yel[3])
        # Arched pass-through brass frame
        c.hline(bay_x0 + 5, bay_x0 + 14, 15, yel[4])
        c.vline(bay_x0 + 5, 15, 21, ora[3])
        c.vline(bay_x0 + 14, 15, 21, ora[3])
        c.hline(bay_x0, bay_x0 + 19, 11, ora[3])

    # Front Elevation: Veined White Marble Panels framed in Mahogany & Brass (x=4..59, y=30..44)
    c.rect(4, 30, 59, 44, wod[3])
    c.hline(4, 59, 43, dkw[2])
    c.hline(4, 59, 44, cwh[3])  # Marble floor kick-plinth
    for mx0 in (7, 24, 41):
        c.rect(mx0, 31, mx0 + 14, 41, wht[5])
        c.frame(mx0, 31, mx0 + 14, 41, ora[3])
        # Subtle diagonal cool-gray marble veining
        c.line(mx0 + 2, 39, mx0 + 8, 33, cwh[3])
        c.line(mx0 + 7, 40, mx0 + 12, 35, cwh[4])
        c.rect(mx0 + 6, 35, mx0 + 8, 37, yel[4])  # Brass emblem boss

    c.shadow_under(4, 59, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline polished brass & gold coin glints
    c.px_if_opaque(31, 4, wht[6])
    c.px_if_opaque(11, 23, yel[5])
    c.px_if_opaque(37, 23, yel[5])
    c.px_if_opaque(44, 17, wht[6])
    c.px_if_opaque(14, 36, yel[5])
    c.px_if_opaque(31, 36, yel[5])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-bnk-dor (3x3 = 48x48, formClass B)
# Massive circular riveted brass-and-iron subterranean wizard vault door with interlocking gears.
# ---------------------------------------------------------------------------
def make_bnk_dor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    wht = R["white"]

    # Heavy 3/4 subterranean dressed-stone & iron portal housing (x=4..43, y=3..44)
    c.poly([(7, 3), (40, 3), (43, 8), (4, 8)], stn[4])
    c.hline(7, 40, 3, stn[5])
    c.rect(4, 8, 43, 44, stn[2])
    c.vline(4, 8, 44, stn[4])
    c.vline(43, 8, 44, stn[1])
    # Stone floor threshold step
    c.rect(3, 41, 44, 44, stn[3])
    c.hline(3, 44, 41, stn[5])

    # Circular Riveted Iron Outer Vault Frame (cx=23.5, cy=24.5, r=16.5)
    cx, cy = 23.5, 24.5
    c.ellipse(cx, cy, 16.8, 16.8, kur[1])
    c.ellipse(cx, cy, 15.5, 15.5, stl[2])
    c.ellipse(cx, cy, 13.5, 13.5, kur[2])
    # Rivets around outer steel collar
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        rx = int(round(cx + 14.5 * math.cos(ang)))
        ry = int(round(cy + 14.5 * math.sin(ang)))
        c.px(rx, ry, stl[5] if ry < cy else kur[0])

    # Inner Vault Door Plate + 8 Heavy Radial Steel Locking Bolts
    c.ellipse(cx, cy, 11.8, 11.8, stl[3])
    c.ellipse_ring(cx, cy, 11.5, 11.5, yel[3], 48)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        x0 = int(round(cx + 10.0 * math.cos(ang)))
        y0 = int(round(cy + 10.0 * math.sin(ang)))
        x1 = int(round(cx + 15.0 * math.cos(ang)))
        y1 = int(round(cy + 15.0 * math.sin(ang)))
        c.line(x0, y0, x1, y1, stl[5] if y0 <= cy else stl[2])

    # Interlocking Brass Gears inside vault mechanism face
    # Upper-left gear (cx=19, cy=20, r=4) & lower-right gear (cx=27, cy=28, r=4.5)
    for gcx, gcy, gr, gcol in ((19, 20, 3.8, yel[4]), (27, 28, 4.2, ora[3]), (28, 19, 2.8, yel[3])):
        c.ellipse(gcx, gcy, gr, gr, gcol)
        c.ellipse(gcx, gcy, gr - 1.5, gr - 1.5, kur[2])
        for ti in range(8):
            tang = 2.0 * math.pi * ti / 8.0
            tx = int(round(gcx + (gr + 0.8) * math.cos(tang)))
            ty = int(round(gcy + (gr + 0.8) * math.sin(tang)))
            c.px(tx, ty, yel[4])

    # Central Tri-Spoke Brass Spin Wheel & Arcane Keyhole Seal
    c.ellipse_ring(cx, cy, 5.5, 5.5, yel[5], 32)
    c.ellipse(cx, cy, 2.4, 2.4, ora[3])
    c.vline(23, 23, 26, gls[4])

    c.shadow_under(3, 44, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing cyan keyhole rune & brass gear speculars
    c.px_if_opaque(23, 24, wht[6])
    c.px_if_opaque(24, 24, gls[6])
    c.px_if_opaque(23, 25, R["teal"][5])
    c.px_if_opaque(18, 18, yel[5])
    c.px_if_opaque(23, 19, wht[6])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-bnk-crt (3x2 = 48x32, formClass B)
# Riveted iron underground vault track cart loaded with gleaming gold galleon sacks and chests.
# ---------------------------------------------------------------------------
def make_bnk_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    tea = R["teal"]

    # Underground wooden sleepers & steel mine rail track beneath cart (x=2..45, y=25..29)
    for sx in range(5, 43, 7):
        c.rect(sx, 26, sx + 3, 28, wod[2])
    c.hline(2, 45, 25, stl[4])
    c.hline(2, 45, 27, stl[3])

    # Overflowing Treasure Cargo inside cart tub (y=5..15):
    # Mound of gleaming gold coins on left-center
    c.ellipse(17, 13, 8.0, 4.2, ora[3])
    c.ellipse(16, 12, 6.5, 3.4, yel[4])
    # Brass-bound treasure chest tilted on right (x=22..32, y=6..13)
    c.rect(22, 7, 32, 13, wod[3])
    c.hline(22, 32, 7, ced[4])
    c.frame(22, 7, 32, 13, yel[3])
    c.px(27, 10, tea[4])  # Emerald clasp
    # Plump tied galleon coin sack on back-left (x=10..17, y=6..12)
    c.ellipse(13.5, 10, 3.8, 3.2, cre[4])
    c.hline(12, 15, 7, red[3])
    c.hline(12, 15, 6, yel[4])
    # Ruby & sapphire gems glinting in gold mound
    c.px(19, 11, red[4])
    c.px(21, 12, R["glass"][5])

    # 3/4 Riveted Dark-Iron Mine Cart Tub (x=7..39, y=11..23)
    c.hline(7, 37, 12, stl[4])  # Rolled steel upper rim
    c.poly([(7, 13), (37, 13), (35, 22), (9, 22)], kur[2])
    c.poly([(7, 13), (21, 13), (20, 22), (9, 22)], stl[2])
    # Vertical riveted iron straps & brass corner plates
    for rx in (10, 18, 26, 34):
        c.vline(rx, 13, 22, stl[3])
        c.px(rx, 14, yel[4])
        c.px(rx, 20, stl[5])
    # Front mounted brass vault headlamp on right nose of cart (x=37..40, y=14..17)
    c.rect(37, 14, 39, 17, ora[3])
    c.vline(40, 15, 16, yel[5])
    # Rear iron push bar on left (x=4..7, y=13..15)
    c.hline(4, 7, 13, stl[4])
    c.vline(4, 13, 15, kur[2])

    # Flanged cast-iron rail wheels (cx=14 and cx=31, cy=24, r=3.2)
    for wcx in (14, 31):
        c.ellipse(wcx, 24, 3.2, 3.2, kur[1])
        c.ellipse_ring(wcx, 24, 2.5, 2.5, stl[4], 20)
        c.px(wcx, 24, yel[4])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gold galleon sparkles & headlamp beam core
    c.px_if_opaque(15, 10, R["white"][6])
    c.px_if_opaque(16, 11, yel[5])
    c.px_if_opaque(20, 10, yel[5])
    c.px_if_opaque(40, 15, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-bnk-pil (3x2 = 48x32, formClass B)
# Glittering vault hoard of stacked gold coins, emerald goblets, and ruby-set crowns.
# ---------------------------------------------------------------------------
def make_bnk_pil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]

    # Sweeping glittering gold coin mound base (x=4..43, y=10..27)
    c.ellipse(24, 23, 19.0, 5.2, ora[2])
    c.ellipse(23, 21, 17.0, 5.5, ora[3])
    c.poly([(8, 23), (18, 11), (26, 9), (37, 18), (40, 23)], ora[3])
    c.poly([(9, 22), (18, 11), (25, 9), (28, 21)], yel[3])
    c.poly([(13, 19), (19, 11), (24, 10), (24, 19)], yel[4])

    # Granular gold coin texture across mound
    for y in range(11, 27):
        for x in range(6, 42):
            if c.buf[y, x, 3] == 255:
                h_v = (x * 11 + y * 7) % 6
                if h_v == 0:
                    c.px(x, y, yel[4] if x < 27 else ora[3])
                elif h_v == 1:
                    c.px(x, y, ora[2])
                elif h_v == 2 and x < 25:
                    c.px(x, y, yel[5])

    # Cylindrical neatly stacked gold galleon & silver sickle columns in foreground
    coin_stacks = [
        (8, 20, 26, yel[4], ora[3]),
        (12, 18, 27, yel[4], ora[3]),
        (33, 19, 27, cwh[4], stl[3]),  # Silver sickle stack
        (37, 21, 26, yel[3], ora[2]),
    ]
    for sx, yt, yb, hi_c, sh_c in coin_stacks:
        c.rect(sx, yt, sx + 2, yb, sh_c)
        for cy_s in range(yt, yb + 1, 2):
            c.hline(sx, sx + 1, cy_s, hi_c)

    # Emerald-set Golden Goblet perched left-center (x=15..19, y=13..20)
    c.rect(16, 13, 18, 16, yel[4])
    c.vline(17, 17, 19, ora[3])
    c.hline(16, 18, 20, yel[4])
    c.px(17, 14, grn[4])

    # Tilted Ruby-and-Sapphire Royal Gold Crown near peak (x=22..29, y=6..12)
    c.rect(22, 9, 29, 12, ora[3])
    c.hline(22, 29, 10, yel[4])
    for px_t in (22, 25, 28):
        c.vline(px_t, 7, 9, yel[4])
    c.px(23, 11, red[4])
    c.px(26, 11, blu[4])
    c.px(28, 11, red[3])

    c.shadow_ellipse(24, 28, 19.0, 2.2, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline dazzling treasure & gem specular sparkles
    for gx, gy, gcol in (
        (25, 7, wht[6]),
        (23, 11, red[5]),
        (17, 14, tea[5]),
        (19, 12, wht[6]),
        (13, 18, yel[5]),
        (24, 17, wht[6]),
        (33, 19, wht[6]),
        (29, 22, yel[5]),
    ):
        c.px_if_opaque(gx, gy, gcol)
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-bnk-saf (2x3 = 32x48, formClass B)
# Tall dark-iron wizard safe-deposit cabinet glowing tiny cyan security runes on brass locks.
# ---------------------------------------------------------------------------
def make_bnk_saf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # 3/4 Top riveted dark-iron roof plate & heavy base plinth (x=5..26, y=4..45)
    c.poly([(7, 4), (24, 4), (26, 8), (5, 8)], stl[3])
    c.hline(7, 24, 4, stl[4])
    c.rect(5, 8, 26, 44, kur[1])
    c.vline(5, 8, 44, stl[3])
    c.vline(26, 8, 44, kur[0])
    c.hline(5, 26, 8, stl[4])
    c.rect(4, 42, 27, 45, kur[2])
    c.hline(4, 27, 42, stl[3])

    # 3x4 Grid of 12 Safe-Deposit Vault Lockers (cols x=7,13,19; rows y=10,18,26,34)
    col_xs = (7, 13, 19)
    row_ys = (10, 18, 26, 34)
    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx0 in enumerate(col_xs):
            # Box (1, 2) pulled slightly ajar 2px revealing gleaming gold ingots inside!
            if r_idx == 2 and c_idx == 1:
                c.rect(cx0, ry, cx0 + 4, ry + 6, kur[0])
                c.rect(cx0 + 1, ry + 1, cx0 + 3, ry + 3, yel[4])  # Gold bar inside
                c.rect(cx0 - 1, ry + 2, cx0 + 4, ry + 7, stl[3])
                c.frame(cx0 - 1, ry + 2, cx0 + 4, ry + 7, yel[3])
            else:
                c.rect(cx0, ry, cx0 + 4, ry + 6, kur[2])
                c.hline(cx0, cx0 + 4, ry, stl[3])
                c.vline(cx0, ry, ry + 6, stl[2])
                # Brass lock escutcheon plate
                c.px(cx0 + 3, ry + 3, ora[3])
                c.px(cx0 + 3, ry + 2, yel[4])

    c.shadow_under(4, 27, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing tiny cyan security ward runes on every locked box!
    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx0 in enumerate(col_xs):
            if r_idx == 2 and c_idx == 1:
                c.px_if_opaque(cx0 + 1, ry + 1, wht[6])
                c.px_if_opaque(cx0 + 2, ry + 4, yel[5])
            else:
                c.px_if_opaque(cx0 + 1, ry + 3, gls[6] if (r_idx + c_idx) % 2 == 0 else tea[5])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-bnk-scl (2x2 = 32x32, formClass B)
# Marble appraiser stand holding gleaming brass jewel scales, magnifying glass, and gold ingots.
# ---------------------------------------------------------------------------
def make_bnk_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wht = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    ced = R["cedar"]
    grn = R["green"]
    tea = R["teal"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    gls = R["glass"]

    # 3/4 White-marble & mahogany appraiser stand (top plane y=16..22, legs y=23..29)
    c.poly([(5, 16), (26, 16), (28, 22), (3, 22)], wht[5])
    c.hline(5, 26, 16, wht[6])
    c.poly([(7, 17), (24, 17), (25, 21), (6, 21)], tea[2])  # Emerald velvet appraisal mat
    c.rect(4, 23, 27, 25, wod[3])
    c.hline(4, 27, 23, ced[4])
    c.rect(5, 26, 7, 29, wod[3])
    c.rect(24, 26, 26, 29, wod[2])

    # Gleaming Brass Jewel Balance (cx=15, y=4..19)
    c.ellipse(15, 19, 3.0, 1.2, ora[3])
    c.vline(15, 4, 18, yel[4])
    c.hline(8, 22, 6, yel[4])
    c.px(15, 3, yel[5])
    # Left pan weighing a sparkling ruby & cyan diamond
    c.line(8, 7, 6, 12, ora[3])
    c.line(9, 7, 10, 12, ora[3])
    c.hline(6, 10, 13, yel[4])
    c.px(7, 12, red[4])
    c.px(9, 12, gls[5])
    # Right pan holding brass counterweight
    c.line(21, 7, 19, 12, ora[3])
    c.line(22, 7, 23, 12, ora[3])
    c.hline(19, 23, 13, yel[4])
    c.rect(20, 11, 21, 12, yel[3])

    # Stacked Gold Ingots on front-left of mat (x=7..11, y=19..21)
    c.rect(7, 19, 10, 20, yel[4])
    c.hline(7, 10, 21, ora[3])

    # Jeweler's Magnifying Loupe on front-right (x=19..24, y=18..21)
    c.ellipse(20.5, 19.5, 2.0, 1.4, gls[5])
    c.ellipse_ring(20.5, 19.5, 2.0, 1.4, yel[4], 16)
    c.line(22, 20, 24, 21, wod[4])

    c.shadow_under(4, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline jewel, loupe glass, and gold ingot glints
    c.px_if_opaque(15, 3, wht[6])
    c.px_if_opaque(7, 12, red[5])
    c.px_if_opaque(9, 12, wht[6])
    c.px_if_opaque(8, 19, yel[5])
    c.px_if_opaque(20, 19, wht[6])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-bnk-chd (2x4 = 32x64, formClass C)
# Tall polished-brass wizard bank floor candelabrum holding crystal globes filled with warm flame.
# ---------------------------------------------------------------------------
def make_bnk_chd() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    wht = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]

    # Stepped octagonal white-marble & brass floor plinth (x=8..23, y=50..60)
    c.ellipse(15.5, 58.5, 8.0, 2.5, cwh[3])
    c.ellipse(15.5, 57.0, 7.0, 2.2, wht[5])
    c.rect(12, 52, 19, 56, ora[3])
    c.rect(12, 52, 15, 56, yel[4])
    c.hline(11, 20, 52, yel[4])

    # Tall fluted polished-brass central column (x=14..17, y=14..51)
    c.vline(15, 14, 51, yel[4])
    c.vline(16, 14, 51, ora[3])
    for cy_knot in (24, 34, 44):
        c.ellipse(15.5, cy_knot, 2.5, 1.5, yel[4])

    # Sweeping Scrolled Brass Arms (2 lower-outer, 2 upper-mid, 1 apex)
    # Outer arms curving to x=6 and x=25 at y=22
    c.line(15, 29, 7, 24, yel[4])
    c.vline(6, 20, 24, yel[4])
    c.line(16, 29, 24, 24, ora[3])
    c.vline(25, 20, 24, ora[3])
    # Upper-mid arms curving to x=10 and x=21 at y=14
    c.line(15, 20, 10, 16, yel[4])
    c.line(16, 20, 21, 16, ora[3])

    # Five Crystal Lamp Globes mounted on brass sconce cups:
    # (6, 18), (25, 18), (10, 12), (21, 12), (15.5, 7)
    globes = [(6, 18), (25, 18), (10, 12), (21, 12), (15.5, 7)]
    for gx, gy in globes:
        ix = int(round(gx))
        c.hline(ix - 1, ix + 1, gy + 3, ora[3])
        c.ellipse(gx, gy, 2.6, 2.8, gls[5])
        c.ellipse(gx, gy + 0.3, 1.5, 1.6, ora[4])

    c.shadow_ellipse(15.5, 60.5, 8.5, 1.8, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline warm glowing candle flames inside every crystal globe!
    for gx, gy in globes:
        ix = int(round(gx))
        c.px_if_opaque(ix, gy, wht[6])
        c.px_if_opaque(ix, gy - 1, yel[5])
        c.px_if_opaque(ix - 1, gy - 1, gls[6])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-bnk-bnc (3x2 = 48x32, formClass B)
# Carved white-marble bank lobby bench topped with tufted emerald leather cushion.
# ---------------------------------------------------------------------------
def make_bnk_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wht = R["white"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    grn = R["green"]
    tea = R["teal"]
    yel = R["yellow"]
    ora = R["orange"]

    # Sculpted white-marble bench frame, carved bolster side arms & lion-paw legs (x=4..43, y=11..28)
    # Left & right scrolled marble bolster side rails
    c.rect(4, 12, 7, 23, wht[5])
    c.vline(4, 12, 23, wht[6])
    c.rect(40, 12, 43, 23, cwh[3])
    c.vline(40, 12, 23, wht[4])

    # Plush 3/4 Tufted Emerald Leather Seat Cushion (x=7..40, y=11..19)
    c.poly([(8, 11), (39, 11), (40, 18), (7, 18)], grn[2])
    c.hline(8, 39, 11, grn[3])
    c.hline(7, 40, 18, tea[1])
    # Diamond button tufting & brass tack piping
    for tx in range(11, 38, 5):
        c.px(tx, 14, tea[0])
        c.px(tx - 1, 13, grn[4])
        c.px(tx + 2, 16, tea[0])
    for bx in range(8, 40, 4):
        c.px(bx, 18, yel[4])

    # Carved White-Marble Front Apron Frieze with Gilded Key-Fret Inlay (x=5..42, y=19..23)
    c.rect(5, 19, 42, 23, wht[4])
    c.hline(5, 42, 19, wht[6])
    c.hline(5, 42, 23, cwh[2])
    for kx in range(8, 40, 4):
        c.rect(kx, 21, kx + 1, 21, yel[3])
        c.px(kx + 2, 21, ora[3])

    # Three sculpted fluted marble bench legs (left, center, right: y=24..28)
    for lx in (6, 22, 38):
        c.rect(lx, 24, lx + 3, 28, wht[4] if lx < 30 else cwh[3])
        c.vline(lx, 24, 28, wht[5])
        c.hline(lx, lx + 3, 28, yel[3])

    c.shadow_under(5, 42, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline leather sheen & gold trim glint
    c.px_if_opaque(10, 12, grn[4])
    c.px_if_opaque(16, 21, yel[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-bnk-key (2x2 = 32x32, formClass B, hang=true)
# Framed velvet-backed vault-keeper key board hung with rows of gleaming antique brass keys.
# ---------------------------------------------------------------------------
def make_bnk_key() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mapl = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]

    # Wall-mounted carved mahogany frame with brass corner plates (x=4..27, y=3..28) — hang=true
    c.rect(4, 3, 27, 28, wod[3])
    c.hline(4, 27, 3, ced[5])
    c.vline(4, 3, 28, ced[4])
    c.hline(4, 27, 28, dkw[1])
    c.vline(27, 3, 28, dkw[1])
    for cx0, cy0 in ((4, 3), (25, 3), (4, 26), (25, 26)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, yel[4])

    # Deep burgundy velvet backing board inside frame (x=6..25, y=5..26)
    c.rect(6, 5, 25, 26, mapl[0])
    c.frame(6, 5, 25, 26, ora[3])

    # Three horizontal brass hook rails + 12 hanging antique vault keys
    for r_idx, ry in enumerate((7, 14, 20)):
        c.hline(7, 24, ry, dkw[3])
        for k_idx, kx in enumerate((9, 13, 18, 22)):
            is_master = (r_idx == 1 and k_idx == 2)
            col_k = yel[4] if (k_idx + r_idx) % 2 == 0 else ora[4]
            # Key bow + shaft + bit teeth
            c.rect(kx - 1, ry + 1, kx, ry + 2, col_k)
            k_len = 5 if is_master else 4
            c.vline(kx, ry + 2, ry + k_len, col_k)
            c.px(kx - 1, ry + k_len, ora[3])

    c.outline_silhouette(ink)

    # Post-outline gleaming gold key bows & master-key cyan ward jewel
    c.px_if_opaque(9, 8, yel[5])
    c.px_if_opaque(13, 15, yel[5])
    c.px_if_opaque(18, 15, gls[6])
    c.px_if_opaque(22, 21, yel[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-bnk-mos (3x3 = 48x48, formClass B, decal=true)
# Flat inlaid white-marble and gold-leaf wizard bank floor medallion emblem.
# ---------------------------------------------------------------------------
def make_bnk_mos() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    tea = R["teal"]
    grn = R["green"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    kur = R["kuro"]

    # Flat inlaid square white-marble & emerald-bordered bank lobby mosaic (x=3..44, y=3..44)
    c.rect(3, 3, 44, 44, cwh[1])
    c.rect(4, 4, 43, 43, wht[5])
    # Subtle marble floor tile joints
    for g in (16, 31):
        c.hline(4, 43, g, cwh[3])
        c.vline(g, 4, 43, cwh[3])

    # Emerald-marble & gold-leaf outer geometric border frame (x=5..42, y=5..42)
    c.frame(5, 5, 42, 42, tea[1])
    c.frame(6, 6, 41, 41, yel[3])
    c.frame(8, 8, 39, 39, tea[2])
    for k in range(8, 40, 4):
        c.px(k, 7, yel[4])
        c.px(k + 2, 7, tea[1])
        c.px(k, 40, ora[3])
        c.px(k + 2, 40, tea[1])
        c.px(7, k, yel[4])
        c.px(40, k, ora[3])

    # Central Circular Dark-Slate & Gold-Leaf Medallion (cx=23.5, cy=23.5, r=13)
    cx, cy = 23.5, 23.5
    c.ellipse(cx, cy, 13.0, 13.0, ora[3])
    c.ellipse(cx, cy, 11.8, 11.8, kur[1])
    c.ellipse_ring(cx, cy, 11.2, 11.2, yel[4], 64)

    # Stylized Gold-Leaf Dragon Wings & Bank Balance Emblem inlaid flat in medallion
    # Outspread golden dragon wings left & right
    c.poly([(21, 23), (14, 17), (15, 25), (19, 26)], yel[3])
    c.line(15, 18, 21, 22, yel[4])
    c.poly([(26, 23), (33, 17), (32, 25), (28, 26)], ora[3])
    c.line(32, 18, 26, 22, yel[4])

    # Central golden balance pillar, crossbar & twin pans
    c.vline(23, 15, 31, yel[4])
    c.vline(24, 15, 31, ora[3])
    c.hline(17, 30, 17, yel[4])
    c.hline(16, 19, 22, yel[5])
    c.hline(28, 31, 22, yel[4])
    c.hline(20, 27, 31, yel[4])
    c.px(23, 15, yel[5])
    c.px(23, 23, grn[4])  # Center emerald mosaic tessera

    # Corner emerald & gold fleur inlays outside circle
    for cx0, cy0 in ((11, 11), (35, 11), (11, 35), (35, 35)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, grn[2])
        c.px(cx0, cy0, strw[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-bnk-dsk", 4, 3, "formClass C", make_bnk_dsk),
    ("wz-w04-bnk-dor", 3, 3, "formClass B", make_bnk_dor),
    ("wz-w04-bnk-crt", 3, 2, "formClass B", make_bnk_crt),
    ("wz-w04-bnk-pil", 3, 2, "formClass B", make_bnk_pil),
    ("wz-w04-bnk-saf", 2, 3, "formClass B", make_bnk_saf),
    ("wz-w04-bnk-scl", 2, 2, "formClass B", make_bnk_scl),
    ("wz-w04-bnk-chd", 2, 4, "formClass C", make_bnk_chd),
    ("wz-w04-bnk-bnc", 3, 2, "formClass B", make_bnk_bnc),
    ("wz-w04-bnk-key", 2, 2, "formClass B (hang)", make_bnk_key),
    ("wz-w04-bnk-mos", 3, 3, "formClass B (decal)", make_bnk_mos),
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
        "W04 Arcane Observatory, Duel & Vault - Batch w04_b03 Wizard Bank & Vault (4x QA | fable-city.json)",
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

    verify_against_catalog("w04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
