#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b08.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b08
Title: 마법 기차역 플랫폼·증기기관차 짐수레·시계·매표소 (10)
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
# 1. wz-w04-trn-crt (2x2 = 32x32, Class B)
# Brass-and-iron luggage trolley piled with leather school trunk, owl cage, and wrapped broomstick.
# ---------------------------------------------------------------------------
def make_trn_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    cr = R["cream"]

    # Brass upright push-handle arch on left of trolley (x=4..7, y=9..23)
    c.vline(4, 10, 23, yl[4])
    c.vline(6, 9, 22, yl[3])
    c.hline(4, 6, 9, yl[5])

    # Brass-cornered brown leather student trunk on trolley bed (x=8..26, y=14..22)
    c.poly([(10, 14), (25, 14), (26, 17), (8, 17)], cd[4])
    c.rect(8, 18, 26, 22, wd[3])
    c.hline(8, 26, 18, cd[5])
    for sx in (11, 22):
        c.vline(sx, 14, 22, dw[2])
        c.px(sx, 19, yl[4])
    # Crimson school crest sticker on trunk front
    c.rect(15, 19, 18, 21, rd[3])
    c.px(16, 20, yl[4])

    # Wrapped racing broomstick strapped diagonally across trunk top (x=7..28, y=12..16)
    c.line(7, 16, 21, 13, wd[4])
    c.poly([(21, 12), (27, 11), (28, 14), (21, 15)], cr[4])
    c.vline(23, 12, 14, rd[3])

    # Domed golden wire Owl Cage with Snowy Owl perched atop trunk (x=12..21, y=4..14)
    c.rect(13, 6, 20, 13, R["navy"][0])
    # Tiny snowy owl inside cage
    c.ellipse(16.5, 10.0, 2.0, 2.5, wh[5])
    c.px(16, 9, yl[4])
    c.px(17, 9, yl[4])
    # Brass cage bars & dome
    c.ellipse_ring(16.5, 7.5, 3.8, 3.2, yl[3], 24)
    for bx in (13, 15, 18, 20):
        c.vline(bx, 7, 13, yl[3])
    c.hline(12, 21, 13, yl[4])
    c.px(16, 3, yl[4])

    # Dark wrought-iron trolley flatbed & 2 caster wheels (y=23..28)
    c.rect(5, 23, 27, 24, stl[2])
    c.hline(5, 27, 23, stl[4])
    for wx in (9, 23):
        c.ellipse(wx, 26.5, 2.2, 2.2, stl[2])
        c.px(wx, 26, yl[4])

    c.shadow_under(6, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(16, 9, yl[5])
    c.px_if_opaque(4, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-trn-clk (2x3 = 32x48, Class B)
# Ornate black wrought-iron station archway pillar suspending a glowing round Roman-numeral clock.
# ---------------------------------------------------------------------------
def make_trn_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]

    # Granite plinth & fluted dark wrought-iron station pillar on left (x=4..10, y=4..44)
    c.rect(3, 39, 11, 44, stn[3])
    c.hline(3, 11, 39, stn[5])
    c.rect(5, 5, 9, 38, kur[2])
    c.vline(5, 5, 38, stl[4])
    c.vline(9, 5, 38, kur[0])
    # Brass collar bands & finial spear atop pillar
    for cy_b in (10, 22, 33):
        c.hline(4, 10, cy_b, yl[3])
    c.rect(6, 2, 8, 4, yl[4])

    # Ornate Victorian wrought-iron arch scroll bracket extending right (x=10..27, y=6..15)
    c.hline(10, 26, 7, kur[2])
    c.hline(10, 26, 8, stl[3])
    c.line(10, 16, 18, 9, kur[2])
    c.ellipse_ring(14.0, 12.0, 2.0, 2.0, stl[3], 18)
    c.ellipse_ring(22.0, 5.5, 1.8, 1.8, stl[3], 18)
    c.px(27, 7, yl[4])

    # Brass suspension chain & crown mount (cx=20, y=9..14)
    c.vline(20, 9, 13, yl[3])
    c.hline(18, 22, 13, yl[4])

    # Round Double-Sided Brass Victorian Station Clock (cx=20, cy=21, r=7.0)
    c.ellipse(20.0, 21.0, 7.0, 7.0, og[2])
    c.ellipse(19.7, 20.7, 6.4, 6.4, yl[3])
    c.ellipse(20.0, 21.0, 5.2, 5.2, cr[5])
    c.ellipse(19.5, 20.5, 4.2, 4.2, cr[6])
    # Dark Roman-numeral hour ticks around clock rim
    for hx, hy in ((20, 16), (24, 18), (25, 21), (24, 24), (20, 26), (16, 24), (15, 21), (16, 18)):
        c.px(hx, hy, kur[1])
    # Clock hands set to 11:00 (Express departure!)
    c.line(20, 21, 20, 17, kur[0])  # Minute hand at 12
    c.line(20, 21, 18, 18, kur[0])  # Hour hand at 11
    c.px(20, 21, rd_pin := R["red"][3])
    # Bottom brass acorn finial beneath clock
    c.vline(20, 28, 30, yl[3])

    c.shadow_under(3, 12, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing clock face & brass rim highlights
    c.px_if_opaque(16, 16, wh[6])
    c.px_if_opaque(18, 19, wh[6])
    c.px_if_opaque(7, 2, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-trn-tkt (3x3 = 48x48, Class B)
# Warm mahogany Victorian magic-station ticket kiosk with glowing window, schedule board, and bell.
# ---------------------------------------------------------------------------
def make_trn_tkt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mid = R["midori"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    kur = R["kuro"]

    # 3/4 Patinated-copper & brass hipped Victorian kiosk roof (x=4..43, y=3..13)
    c.poly([(12, 4), (35, 4), (44, 12), (3, 12)], mid[3])
    c.poly([(12, 4), (24, 4), (20, 12), (3, 12)], mid[4])
    c.hline(12, 35, 4, yl[4])  # Brass roof ridge crest
    c.hline(3, 44, 12, yl[3])  # Brass eave trim
    c.hline(4, 43, 13, dw[1])
    for rx in (12, 23, 34):
        c.px(rx, 2, yl[4])
        c.px(rx, 3, yl[3])

    # Main mahogany kiosk cabinet walls (x=6..41, y=14..43)
    c.rect(6, 14, 41, 43, wd[3])
    c.vline(6, 14, 43, cd[4])
    c.vline(41, 14, 43, dw[1])
    # Recessed carved mahogany wainscot panels below counter (y=32..41)
    for px0 in (9, 20, 31):
        c.rect(px0, 33, px0 + 7, 40, wd[4])
        c.frame(px0, 33, px0 + 7, 40, dw[2])
    c.rect(5, 42, 42, 44, dw[2])

    # Arched glowing ticket-teller window with brass teller bars (x=16..31, y=15..28)
    c.rect(16, 17, 31, 28, og[4])
    c.ellipse(23.5, 18.0, 7.5, 3.5, og[4])
    c.rect(18, 18, 29, 27, yl[4])
    # Ticket clerk silhouette hint & vertical brass security grille bars
    c.ellipse(23.5, 22.0, 2.5, 2.2, wd[2])
    c.rect(21, 24, 26, 27, dw[2])
    for gx in range(18, 30, 3):
        c.vline(gx, 16, 28, yl[3])
    c.hline(16, 31, 24, yl[3])  # Speaking/pass-through slot bar

    # Left post: Dark-slate Departure Schedule Board (x=8..14, y=17..26)
    c.rect(8, 17, 14, 26, kur[1])
    c.frame(8, 17, 14, 26, yl[3])
    for ly in (19, 21, 23):
        c.hline(10, 12, ly, cr[5])

    # Right post: Hanging brass station lantern (x=34..38, y=18..24)
    c.rect(35, 19, 37, 23, yl[4])
    c.hline(34, 38, 18, kur[2])

    # Protruding 3/4 marble & mahogany ticket counter shelf (x=13..34, y=28..31)
    c.poly([(14, 28), (33, 28), (35, 30), (12, 30)], cr[5])
    c.hline(12, 35, 31, cd[3])
    # Brass service bell & golden ticket stack on counter
    c.rect(16, 27, 17, 29, yl[4])
    c.rect(28, 28, 31, 29, yl[5])

    c.shadow_under(5, 43, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Warm glowing ticket window & lantern highlights
    c.px_if_opaque(20, 18, R["white"][6])
    c.px_if_opaque(36, 20, R["white"][6])
    c.px_if_opaque(16, 27, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-trn-lmp (2x4 = 32x64, Class C)
# Tall Victorian dark-iron railway platform lamp post topped with three glowing amber gas globes.
# ---------------------------------------------------------------------------
def make_trn_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    mid = R["midori"]
    kur = R["kuro"]
    stn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Stepped stone & dark-green Victorian cast-iron lamp pedestal (x=10..21, y=49..60)
    c.rect(10, 57, 21, 60, stn[3])
    c.hline(10, 21, 57, stn[5])
    c.poly([(12, 49), (19, 49), (20, 56), (11, 56)], mid[1])
    c.vline(12, 49, 56, mid[3])

    # Fluted dark-green iron lamp post shaft + brass ladder crossbar (x=14..17, y=16..48)
    c.rect(14, 16, 17, 48, mid[1])
    c.vline(14, 16, 48, mid[3])
    c.vline(17, 16, 48, kur[0])
    # Victorian ladder-rest crossbar at y=23
    c.hline(9, 22, 23, yl[3])
    c.px(9, 23, yl[4])
    c.px(22, 23, yl[4])

    # Curved wrought-iron candelabra scroll arms branching left & right (y=13..20)
    c.line(14, 19, 8, 15, mid[2])
    c.line(17, 19, 23, 15, mid[1])
    c.px(10, 19, mid[3])
    c.px(21, 19, mid[2])

    # Three glowing Victorian amber gas lamp globes (left cx=8, center cx=15.5, right cx=23)
    globes = [(8.0, 11.5, 3.4), (15.5, 7.5, 3.8), (23.0, 11.5, 3.4)]
    for gx, gy, gr in globes:
        # Brass cup & spire cap
        c.hline(int(gx - 2), int(gx + 2), int(gy + gr), yl[3])
        c.ellipse(gx, gy, gr, gr, og[3])
        c.ellipse(gx - 0.3, gy - 0.3, gr - 0.8, gr - 0.8, yl[4])
        c.ellipse(gx - 0.5, gy - 0.5, max(1.2, gr - 1.8), max(1.2, gr - 1.8), yl[5])
        c.hline(int(gx - 2), int(gx + 2), int(gy - gr), mid[2])
        c.px(int(gx), int(gy - gr - 1), yl[4])

    c.shadow_under(10, 22, 61, 62, stn[1])
    c.outline_silhouette(ink)

    # Post-outline bright gas-mantle cores inside all 3 globes
    for gx, gy in ((8, 11), (15, 7), (16, 7), (23, 11)):
        c.px_if_opaque(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-trn-bnc (3x2 = 48x32, Class B)
# Classic Victorian cast-iron and varnished oak train-platform passenger bench.
# ---------------------------------------------------------------------------
def make_trn_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    yl = R["yellow"]
    cr = R["cream"]

    # Cast-iron center & end leg frames (x=6, 23, 41)
    for lx in (6, 23, 41):
        c.rect(lx, 7, lx + 1, 28, kur[2])
        c.vline(lx, 7, 28, stl[3])

    # Varnished warm oak backrest slats (x=6..42, y=8..15)
    for sy in (8, 11, 14):
        c.rect(6, sy, 42, sy + 1, fw[3])
        c.hline(6, 42, sy, cd[5])
    # Ornate wrought-iron crest arch & golden railway medallion at top center (x=19..28, y=5..8)
    c.rect(19, 6, 28, 8, kur[2])
    c.ellipse(23.5, 7.0, 2.5, 1.8, yl[4])

    # 3/4 Curved varnished oak seat plane (x=5..43, y=16..21)
    c.poly([(6, 16), (42, 16), (44, 21), (4, 21)], fw[4])
    c.hline(6, 42, 16, cd[5])
    c.hline(5, 43, 18, wd[3])
    c.hline(4, 44, 21, cd[5])
    c.hline(4, 44, 22, wd[2])

    # Curved cast-iron armrests & front cabriole legs (left x=4..6, center x=23..24, right x=42..44)
    for ax in (4, 23, 42):
        c.rect(ax, 14, ax + 1, 28, kur[2])
        c.vline(ax, 14, 28, stl[4])
        c.px(ax, 14, yl[3])  # Brass armrest knob

    # Folded Daily Prophet parchment newspaper resting on right end of bench (x=31..38, y=16..20)
    c.poly([(32, 16), (38, 16), (39, 19), (31, 19)], cr[5])
    c.hline(33, 37, 17, kur[3])
    c.hline(32, 36, 18, kur[4])

    c.shadow_under(4, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(23, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-trn-sgn (2x2 = 32x32, Class B, hang=True)
# Hanging crimson-and-gold enameled iron railway platform number sign on ornate scroll bracket.
# ---------------------------------------------------------------------------
def make_trn_sgn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    # hang=True: Wall-mounted bracket sign, ZERO ground drop shadow!
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    cr = R["cream"]

    # Vertical wrought-iron wall mounting flange on left (x=3..5, y=4..26)
    c.rect(3, 4, 5, 26, kur[2])
    c.vline(3, 4, 26, stl[4])
    c.px(4, 6, yl[4])
    c.px(4, 24, yl[4])

    # Horizontal wrought-iron scroll arm & diagonal wall brace (x=6..28, y=6..13)
    c.hline(6, 27, 7, stl[3])
    c.hline(6, 27, 8, kur[1])
    c.line(6, 15, 15, 9, kur[2])
    c.ellipse_ring(11.0, 11.0, 1.8, 1.8, stl[3], 16)
    c.ellipse_ring(23.0, 5.2, 1.6, 1.6, stl[3], 16)
    c.px(28, 7, yl[4])

    # Twin brass suspension rings (x=12 and x=23, y=9..12)
    c.vline(12, 9, 12, yl[4])
    c.vline(23, 9, 12, yl[4])

    # Crimson-and-gold enameled iron platform sign plaque ("9 3/4", x=8..27, y=13..26)
    c.rect(8, 13, 27, 26, mp[1])
    c.rect(9, 14, 26, 25, rd[2])
    c.frame(8, 13, 27, 26, yl[3])
    c.hline(9, 26, 13, yl[4])

    # Crisp pixel "9" on left of plaque (x=11..15, y=16..23)
    c.frame(11, 16, 15, 19, cr[6])
    c.vline(15, 16, 23, cr[6])
    c.hline(11, 15, 23, cr[5])

    # Crisp golden "3/4" fraction motif on right of plaque (x=18..24, y=16..23)
    c.hline(18, 20, 16, yl[5])
    c.hline(19, 20, 17, yl[4])
    c.hline(18, 20, 18, yl[5])
    c.line(18, 23, 24, 17, cr[5])  # Diagonal fraction slash
    c.vline(22, 21, 22, yl[5])
    c.vline(24, 21, 24, yl[5])
    c.hline(22, 24, 22, yl[4])

    c.outline_silhouette(ink)

    c.px_if_opaque(12, 16, R["white"][6])
    c.px_if_opaque(28, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-trn-cnd (3x2 = 48x32, Class B)
# Ornate brass-railed sweets trolley heaped with colorful magic candy boxes, pumpkin pasties, and jars.
# ---------------------------------------------------------------------------
def make_trn_cnd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]
    pk = R["pink"]
    gn = R["green"]
    cr = R["cream"]

    # Curved brass push handle on left (x=4..8, y=9..18)
    c.line(4, 10, 8, 13, yl[4])
    c.vline(4, 10, 14, yl[5])

    # Lower mahogany trolley shelf stocked with striped bean boxes & candy jars (x=8..39, y=20..24)
    c.poly([(9, 20), (38, 20), (39, 23), (8, 23)], wd[3])
    c.hline(8, 39, 23, cd[4])
    # Striped Bertie Bott's boxes on lower shelf
    for bx, col_a in ((13, rd[3]), (18, gn[3]), (24, pk[3]), (30, bl[3])):
        c.rect(bx, 17, bx + 3, 21, col_a)
        c.vline(bx + 1, 17, 21, cr[5])

    # Four brass corner posts uniting upper & lower decks (x=8, 39)
    for px0 in (8, 38):
        c.vline(px0, 10, 24, yl[4])

    # Upper 3/4 mahogany & lace-lined sweets tray + brass gallery rail (x=7..40, y=11..16)
    c.poly([(9, 11), (38, 11), (40, 15), (7, 15)], cr[5])  # White doily liner
    c.rect(7, 15, 40, 16, wd[3])
    c.hline(7, 40, 10, yl[4])  # Brass gallery rail

    # Colorful magical sweets heaped on upper tray!
    # 1) Blue-and-gold pentagonal Chocolate Frog boxes on left (x=10..17, y=7..13)
    c.poly([(13, 6), (16, 8), (15, 12), (11, 12), (10, 8)], bl[3])
    c.frame(11, 8, 15, 11, yl[4])
    c.px(13, 9, yl[5])

    # 2) Golden-crust Pumpkin Pasties piled on plate in center (x=19..27, y=8..13)
    c.ellipse(23.0, 12.5, 4.2, 1.5, cr[6])
    for px0, py0 in ((21, 11), (24, 11), (22, 9)):
        c.ellipse(px0, py0, 2.0, 1.3, og[4])
        c.px(px0 - 1, py0, yl[4])

    # 3) Tall glass apothecary candy jars filled with pink, emerald & lemon sweets on right (x=29..38, y=5..13)
    for jx, candy_r in ((29, pk), (33, gn), (36, yl)):
        c.rect(jx, 7, jx + 2, 12, candy_r[4])
        c.vline(jx, 7, 12, candy_r[5])
        c.hline(jx, jx + 2, 6, R["glass"][5])
        c.px(jx + 1, 5, yl[4])  # Brass jar knob

    # Ornate spoked brass trolley wheels (cx=14 and cx=34, cy=25, r=4.2)
    for wx in (14, 34):
        c.ellipse(wx, 25.0, 4.2, 4.2, yl[3])
        c.ellipse(wx, 25.0, 2.8, 2.8, wd[2])
        c.hline(wx - 3, wx + 3, 25, yl[4])
        c.vline(wx, 22, 28, yl[4])

    c.shadow_under(8, 39, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(13, 9, R["white"][6])
    c.px_if_opaque(29, 8, R["white"][6])
    c.px_if_opaque(33, 8, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-trn-lug (3x2 = 48x32, Class B)
# Stack of brass-cornered student leather trunks, striped hatbox, and tied book bundle on platform.
# ---------------------------------------------------------------------------
def make_trn_lug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    cr = R["cream"]

    # Bottom heavy dark-leather steamer trunk (x=4..27, y=16..28)
    c.poly([(6, 16), (25, 16), (27, 20), (4, 20)], wd[3])
    c.rect(4, 21, 27, 28, dw[3])
    c.hline(4, 27, 21, wd[4])
    for sx in (8, 22):
        c.vline(sx, 16, 28, dw[1])
        c.px(sx, 24, yl[4])
    for bx in (4, 26):
        c.rect(bx, 21, bx + 1, 22, yl[3])
        c.rect(bx, 27, bx + 1, 28, yl[3])
    c.rect(14, 22, 16, 24, yl[4])  # Brass trunk lock
    c.rect(18, 23, 20, 25, tl[4])  # Teal travel sticker

    # Upper tan-cedar school trunk stacked at slight angle (x=6..24, y=7..17)
    c.poly([(8, 7), (22, 7), (24, 11), (6, 11)], cd[5])
    c.rect(6, 12, 24, 17, cd[3])
    c.hline(6, 24, 12, cd[4])
    for sx in (10, 20):
        c.vline(sx, 7, 17, wd[2])
    c.rect(14, 13, 16, 15, yl[4])
    c.rect(11, 9, 13, 10, rd[4])  # Crimson sticker on lid

    # Cylindrical crimson-and-cream striped Victorian hatbox beside trunks (x=28..37, y=14..27)
    for x in range(28, 38):
        col = rd[3] if ((x - 28) // 2) % 2 == 0 else cr[4]
        c.vline(x, 17, 26, col)
    c.ellipse(32.5, 26.5, 4.8, 1.6, rd[2])
    c.ellipse(32.5, 16.5, 5.0, 2.0, cr[5])
    c.hline(31, 34, 15, rd[4])  # Ribbon bow on hatbox lid

    # Tied stack of spellbooks on front-right (x=34..43, y=20..28)
    c.rect(34, 25, 43, 28, R["blue"][2])
    c.hline(35, 42, 26, cr[5])  # Book pages
    c.rect(35, 22, 42, 24, R["green"][2])
    c.hline(36, 41, 23, cr[5])
    c.poly([(36, 20), (41, 20), (42, 22), (35, 22)], rd[3])
    c.vline(38, 20, 28, cd[4])  # Leather book-strap belt
    c.px(38, 24, yl[4])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 13, yl[5])
    c.px_if_opaque(15, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-trn-bar (3x2 = 48x32, Class B)
# Red-brick railway platform column joined to decorative black wrought-iron barrier railing.
# ---------------------------------------------------------------------------
def make_trn_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    brk = R["brick"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    yl = R["yellow"]

    # Decorative black wrought-iron barrier railing spanning x=15..38, y=11..26
    c.hline(15, 38, 13, stl[3])
    c.hline(15, 38, 14, kur[1])
    c.hline(15, 38, 25, stl[3])
    c.hline(15, 38, 26, kur[1])
    # Vertical spearhead pickets & decorative iron rings
    for px0 in range(17, 38, 3):
        c.vline(px0, 11, 26, kur[2])
        c.px(px0, 10, yl[4])  # Gold spear tip
    # Central gilded railway wheel/crest medallion on iron grille (cx=26.5, cy=19.5)
    c.ellipse(26.5, 19.5, 3.2, 3.2, yl[3])
    c.ellipse(26.5, 19.5, 1.8, 1.8, brk[3])
    c.px(26, 19, yl[5])

    # Left sturdy 3/4 Red-Brick Victorian Platform Pillar (x=4..14, y=5..28)
    # Pale limestone coping cap (y=5..8)
    c.poly([(5, 5), (13, 5), (15, 8), (3, 8)], stn[5])
    c.hline(5, 13, 5, stn[6])
    c.hline(3, 15, 8, stn[3])
    # Red-brick shaft with mortar courses (y=9..25)
    c.rect(4, 9, 14, 25, brk[3])
    c.vline(4, 9, 25, brk[5])
    c.vline(14, 9, 25, brk[1])
    for by in range(11, 25, 3):
        c.hline(4, 14, by, stn[3])
        off = 3 if (by // 3) % 2 == 0 else 6
        c.vline(4 + off, by - 2, by, stn[3])
    # Stone plinth foot (y=26..28)
    c.rect(3, 26, 15, 28, stn[3])
    c.hline(3, 15, 26, stn[5])

    # Right wrought-iron & stone terminal post (x=39..43, y=10..28)
    c.rect(39, 25, 43, 28, stn[3])
    c.hline(39, 43, 25, stn[5])
    c.rect(40, 10, 42, 24, kur[2])
    c.vline(40, 10, 24, stl[4])
    c.rect(40, 8, 42, 9, yl[4])

    c.shadow_under(3, 44, 29, 30, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(26, 18, R["white"][6])
    c.px_if_opaque(40, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-trn-lin (4x1 = 64x16, Class A, decal=True)
# Flat painted crimson-and-gold warning safety strip along stone station platform edge.
# ---------------------------------------------------------------------------
def make_trn_lin() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    # Flat walkable platform edge decal: ZERO vertical walls, ZERO drop shadow, ZERO dark ink outline!
    lan = R["lane"]
    pav = R["pavement"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]

    # Low-contrast chiselled granite coping slab base (x=0..63, y=2..13)
    c.rect(0, 2, 63, 13, lan[3])
    c.hline(0, 63, 2, lan[5])
    c.hline(0, 63, 13, pav[2])
    # 16px granite block seams so multiple strips tile seamlessly
    for sx in (15, 31, 47, 63):
        c.vline(sx, 2, 13, pav[2])
        if sx + 1 < 64:
            c.vline(sx + 1, 2, 13, lan[4])

    # Inlaid crimson-and-gold safety warning strip (x=0..63, y=5..10)
    c.hline(0, 63, 5, yl[4])
    c.rect(0, 6, 63, 9, rd[2])
    c.hline(0, 63, 6, rd[3])
    c.hline(0, 63, 10, og[3])

    # Raised brass tactile studs & diagonal chevron accents inside crimson band
    for x in range(1, 64, 4):
        c.px(x, 7, yl[4])
        c.px(x + 1, 7, yl[3])
        c.px(x, 8, og[3])
        c.px(x + 2, 9, mp[1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-trn-crt", 2, 2, "Class B", make_trn_crt),
    ("wz-w04-trn-clk", 2, 3, "Class B", make_trn_clk),
    ("wz-w04-trn-tkt", 3, 3, "Class B", make_trn_tkt),
    ("wz-w04-trn-lmp", 2, 4, "Class C", make_trn_lmp),
    ("wz-w04-trn-bnc", 3, 2, "Class B", make_trn_bnc),
    ("wz-w04-trn-sgn", 2, 2, "Class B", make_trn_sgn),
    ("wz-w04-trn-cnd", 3, 2, "Class B", make_trn_cnd),
    ("wz-w04-trn-lug", 3, 2, "Class B", make_trn_lug),
    ("wz-w04-trn-bar", 3, 2, "Class B", make_trn_bar),
    ("wz-w04-trn-lin", 4, 1, "Class A", make_trn_lin),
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
    cell_w, cell_h = 328, 412
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Wizarding World - Batch w04_b08 Magic Train Station Platform (4x QA | fable-city.json)",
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
        stage_zone_h = 280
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

    verify_against_catalog("w04_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
