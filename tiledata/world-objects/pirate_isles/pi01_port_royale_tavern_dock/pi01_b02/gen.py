#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b02.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b02
Title: 해적 선술집 바카운터·럼통·술탁자·다트보드·주점간판 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "pirate-isles.json"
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


# ---------------------------------------------------------------------------
# 1. pi-w01-tav-bar (4x2 = 64x32, formClass B)
# Scuffed dark-oak pirate tavern bar counter lined with pewter tankards, rum bottles, and glowing tallow candle.
# ---------------------------------------------------------------------------
def make_tav_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rt = R["rooftile"]
    ib = R["ibushi"]
    fl = R["foliage"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]

    # 3/4 Polished dark-oak bar counter top plane (x=4..59, y=8..15)
    c.poly([(6, 8), (57, 8), (59, 15), (4, 15)], ch[4])
    c.hline(6, 57, 8, ch[6])
    c.hline(5, 58, 11, ch[3])  # plank seam
    c.hline(4, 59, 15, ch[5])  # front bullnose lip
    # Scuff scars & wet tankard ring on bar top
    c.line(25, 12, 28, 13, dw[2])
    c.ellipse_ring(44, 13, 2, 1, ch[2], 12)

    # Front wainscoting paneled dark-oak bar facade (x=5..58, y=16..27)
    c.rect(5, 16, 58, 27, dw[2])
    c.hline(5, 58, 16, dw[1])
    for px0 in (8, 21, 34, 47):
        c.rect(px0, 18, px0 + 9, 24, wd[3])
        c.frame(px0, 18, px0 + 9, 24, dw[4])
        c.hline(px0 + 1, px0 + 8, 18, wd[4])
    # Corner timber pilasters with iron rivets
    for cx_p in (5, 18, 31, 44, 56):
        c.rect(cx_p, 16, cx_p + 2, 27, wd[2])
        c.px(cx_p + 1, 17, rt[4])
        c.px(cx_p + 1, 24, rt[4])

    # Gleaming brass foot-rail running along front base (x=7..56, y=26..27)
    c.hline(7, 56, 26, rt[5])
    c.hline(7, 56, 27, ch[4])
    for bx in (10, 25, 39, 53):
        c.px(bx, 25, rt[4])

    # Props atop 3/4 bar counter:
    # 1) Small tapped oak rum keg on left cradle (x=8..16, y=3..11)
    c.rect(9, 4, 15, 10, ch[4])
    c.hline(9, 15, 4, ch[6])
    c.vline(10, 4, 10, kr[2])
    c.vline(14, 4, 10, kr[2])
    c.ellipse(15, 7, 1.5, 3.0, cd[4])
    c.px(16, 8, rt[5])  # tiny brass spigot

    # 2) Pair of green & amber rum bottles (x=20..27, y=3..12)
    c.rect(20, 6, 23, 12, fl[3])
    c.vline(20, 6, 12, fl[5])
    c.rect(21, 3, 22, 5, fl[4])
    c.px(21, 2, cd[5])  # cork

    c.rect(25, 7, 27, 12, R["maple"][3])
    c.vline(25, 7, 12, og[3])
    c.px(26, 5, R["maple"][4])
    c.px(26, 4, cd[5])

    # 3) Three pewter ale tankards (two foaming upright, one empty, x=32..46)
    for mx, my, foam in ((32, 7, True), (38, 8, True), (45, 7, False)):
        c.rect(mx, my, mx + 3, my + 5, ib[4])
        c.vline(mx, my, my + 5, ib[6])
        c.vline(mx + 4, my + 1, my + 4, ib[3])  # mug handle
        if foam:
            c.hline(mx, mx + 3, my - 1, cr[6])
            c.px(mx + 1, my, cr[5])

    # 4) Dripping tallow wax candle in iron saucer on right (x=51..55, y=4..13)
    c.ellipse(53, 12.5, 2.5, 1.2, kr[3])
    c.rect(52, 7, 54, 12, cr[4])
    c.vline(52, 7, 12, cr[6])
    c.px(53, 5, og[4])
    c.px(53, 4, yl[5])

    c.shadow_under(5, 58, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing candle flame & brass speculars
    c.px_if_opaque(53, 4, R["white"][6])
    c.px_if_opaque(53, 5, yl[5])
    c.px_if_opaque(53, 6, og[5])
    c.px_if_opaque(21, 26, yl[5])
    c.px_if_opaque(41, 26, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-tav-keg (3x2 = 48x32, formClass B)
# Timber rack cradling three iron-hooped rum hogshead casks with brass spigots and drip mugs.
# ---------------------------------------------------------------------------
def make_tav_keg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    rt = R["rooftile"]
    yl = R["yellow"]
    ib = R["ibushi"]
    rd = R["red"]

    # Heavy notched oak cradle trestle rack & front drip tray plank (x=3..44, y=16..28)
    c.rect(3, 25, 44, 28, dw[2])
    c.hline(3, 44, 25, wd[4])
    c.rect(4, 16, 43, 24, wd[2])
    for lx in (5, 17, 30, 41):
        c.rect(lx, 16, lx + 2, 28, wd[3])
        c.vline(lx, 16, 28, cd[4])

    # Three horizontal iron-hooped rum hogshead casks in 3/4 view (centers x=11, 24, 37)
    for idx_b, cx in enumerate((11, 24, 37)):
        # Upper receding barrel body (y=4..13)
        for y in range(4, 14):
            hw = 5 if y > 5 else 4
            c.hline(cx - hw, cx + hw, y, ch[4])
            c.px(cx - hw, y, ch[5])
            c.px(cx - hw + 2, y, ch[6])
            c.px(cx, y, wd[3])
            c.px(cx + hw - 1, y, ch[3])
            c.px(cx + hw, y, dw[2])
        # Two riveted iron barrel hoops across upper belly
        for hy in (6, 10):
            c.hline(cx - 5, cx + 5, hy, kr[2])
            c.hline(cx - 4, cx - 1, hy, st[4])

        # Circular 3/4 front oak cask head (cx, cy=16, rx=5.2, ry=5.2)
        c.ellipse(cx, 16, 5.4, 5.2, kr[2])  # front chine iron hoop
        c.ellipse(cx, 16, 4.5, 4.3, wd[3])
        c.ellipse(cx, 16, 3.6, 3.5, cd[4])
        c.hline(cx - 3, cx + 3, 15, cd[3])
        # Red rum brand mark ('X' or crimson bung seal) on upper cask head
        c.px(cx - 1, 14, rd[3])
        c.px(cx, 14, rd[2])
        c.px(cx + 1, 14, rd[3])

        # Projecting T-shaped gleaming brass tap spigot at bottom of cask head (y=18..21)
        c.rect(cx - 1, 18, cx + 1, 20, rt[5])
        c.hline(cx - 1, cx + 1, 17, rt[6])
        c.px(cx, 21, rt[4])
        if idx_b == 1:
            c.px(cx, 22, R["orange"][4])  # amber rum droplet mid-drip!

    # Two pewter drip tankards resting on drip plank under left & right spigots
    for mx in (9, 36):
        c.rect(mx, 23, mx + 3, 27, ib[4])
        c.vline(mx, 23, 27, ib[6])
        c.hline(mx + 1, mx + 2, 23, ch[5])  # rum inside mug

    c.shadow_under(3, 44, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    for cx in (11, 24, 37):
        c.px_if_opaque(cx, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-tav-tbl (3x2 = 48x32, formClass B)
# Gouged oak tavern table cluttered with foaming ale mugs, dice cup, spilled gold coins, and a stuck dagger.
# ---------------------------------------------------------------------------
def make_tav_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ib = R["ibushi"]
    cr = R["cream"]
    rt = R["rooftile"]
    yl = R["yellow"]
    st = R["steel"]
    rd = R["red"]

    # Heavy pegged trestle legs & lower stretcher beam (y=19..28)
    c.rect(7, 20, 11, 28, wd[3])
    c.vline(7, 20, 28, cd[4])
    c.vline(11, 20, 28, dw[2])
    c.rect(36, 20, 40, 28, wd[3])
    c.vline(36, 20, 28, cd[4])
    c.vline(40, 20, 28, dw[2])
    c.rect(11, 24, 36, 26, wd[2])
    c.hline(11, 36, 24, wd[4])

    # 3/4 Thick planked oak tabletop (x=3..44, y=8..19)
    c.poly([(5, 8), (42, 8), (44, 17), (3, 17)], fw[4])
    c.hline(5, 42, 8, cd[5])
    # Horizontal plank seams & carved cutlass gouges
    c.hline(5, 42, 11, wd[3])
    c.hline(4, 43, 14, wd[3])
    c.line(15, 12, 18, 13, dw[2])  # deep knife gouge
    c.line(26, 9, 28, 10, dw[2])
    # Thick front tabletop edge & apron (y=18..20)
    c.rect(3, 18, 44, 20, wd[3])
    c.hline(3, 44, 18, fw[5])
    c.hline(3, 44, 20, dw[2])

    # Tabletop props:
    # 1) Two foaming pewter/oak ale mugs (front-left & back-right)
    for mx, my in ((9, 9), (36, 6)):
        c.rect(mx, my, mx + 3, my + 5, ib[4])
        c.vline(mx, my, my + 5, ib[6])
        c.vline(mx + 4, my + 1, my + 4, ib[3])
        c.hline(mx, mx + 3, my - 1, cr[6])
        c.px(mx, my, cr[5])  # froth drip

    # 2) Tipped leather dice cup + two ivory bone dice (x=18..25, y=10..15)
    c.rect(18, 10, 21, 13, rd[2])
    c.hline(18, 21, 10, rd[4])
    c.rect(23, 13, 24, 14, cr[6])
    c.px(23, 13, dw[1])
    c.rect(26, 12, 27, 13, cr[5])
    c.px(27, 13, dw[1])

    # 3) Spilled gleaming gold doubloons (x=24..31, y=14..16)
    for gx, gy in ((25, 15), (28, 15), (29, 14), (31, 16)):
        c.px(gx, gy, rt[5])
    c.px(28, 14, yl[5])

    # 4) Pirate steel dagger plunged upright into right tabletop (x=31..34, y=2..12)
    c.vline(32, 6, 12, st[5])
    c.vline(33, 6, 11, st[3])
    c.hline(31, 34, 5, rt[5])  # brass crossguard
    c.vline(32, 2, 4, dw[3])   # leather hilt
    c.px(32, 2, rt[6])         # brass pommel

    c.shadow_under(6, 12, 29, 29, R["stone"][1])
    c.shadow_under(35, 41, 29, 29, R["stone"][1])
    c.shadow_under(12, 35, 28, 28, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(32, 7, R["white"][6])
    c.px_if_opaque(28, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-tav-bnc (3x1 = 48x16, formClass A)
# Sturdy scarred dark-oak pirate tavern dining bench on pegged trestle legs.
# ---------------------------------------------------------------------------
def make_tav_bnc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["steel"]

    # Pegged trestle legs & stretcher rail underneath (y=8..13)
    c.rect(7, 8, 10, 13, wd[3])
    c.vline(7, 8, 13, cd[4])
    c.vline(10, 8, 13, dw[2])
    c.rect(37, 8, 40, 13, wd[3])
    c.vline(37, 8, 13, cd[4])
    c.vline(40, 8, 13, dw[2])
    # Pegged oak stretcher bar connecting legs
    c.hline(10, 37, 10, wd[4])
    c.hline(10, 37, 11, dw[2])
    c.px(8, 10, cd[5])   # tenon peg
    c.px(39, 10, cd[5])

    # 3/4 Scarred twin-plank dark-oak bench seat (x=3..44, y=2..8)
    c.poly([(5, 2), (42, 2), (44, 6), (3, 6)], fw[4])
    c.hline(5, 42, 2, cd[5])
    c.hline(4, 43, 4, wd[2])  # center plank gap
    # Front vertical edge of thick bench plank (y=7..8)
    c.hline(3, 44, 7, wd[4])
    c.hline(3, 44, 8, dw[2])
    # Iron nail rivets & battle scar notch on seat
    for nx in (8, 9, 38, 39):
        c.px(nx, 3, st[4])
        c.px(nx, 5, st[3])
    c.line(23, 3, 25, 5, dw[1])
    c.px(16, 6, dw[1])

    c.shadow_under(6, 41, 14, 14, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-tav-chd (3x2 = 48x32, formClass B, hang=True)
# Iron-chained wooden wagon-wheel tavern chandelier ringed with glowing beeswax candles.
# ---------------------------------------------------------------------------
def make_tav_chd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Ceiling iron mounting hook & shackle at top center (x=22..25, y=1..5) — hang=True (NO ground shadow)
    c.rect(22, 1, 25, 4, kr[2])
    c.hline(22, 25, 1, st[4])
    c.px(23, 3, rt[5])

    # Rear two wrought-iron suspension chains + rear candles (drawn behind wheel front)
    c.line(23, 4, 13, 14, st[2])
    c.line(24, 4, 34, 14, st[2])

    # Horizontal 3/4 iron-strapped oak wagon wheel (cx=23.5, cy=19, rx=18, ry=6)
    # Spokes radiating from central hub to wheel rim
    spoke_targets = [(7, 19), (13, 14), (23, 13), (34, 14), (40, 19), (14, 24), (24, 25), (33, 24)]
    for sx, sy in spoke_targets:
        c.line(23, 19, sx, sy, wd[3])
        c.line(24, 19, sx, sy, cd[4])

    # Wagon wheel outer iron tire & oak felloe rim
    c.ellipse_ring(23.5, 20.0, 18.0, 6.2, kr[2], 96)
    c.ellipse_ring(23.5, 19.0, 18.0, 6.2, wd[4], 96)
    c.ellipse_ring(23.5, 18.5, 17.0, 5.5, cd[4], 88)
    c.ellipse_ring(23.5, 20.5, 18.2, 6.3, st[3], 96)

    # Central iron-banded wooden wheel hub + pendant finial beneath
    c.ellipse(23.5, 19.0, 4.2, 2.2, dw[2])
    c.ellipse(23.5, 18.5, 3.4, 1.6, cd[5])
    c.rect(23, 21, 24, 23, rt[4])

    # Front two wrought-iron suspension chains (drawn from ceiling ring to front-side rim)
    c.line(22, 4, 9, 18, st[4])
    c.line(25, 4, 38, 18, st[3])

    # Seven glowing beeswax candles in iron drip cups around the 3/4 wheel perimeter
    candle_pts = [
        (15, 13, 3), (32, 13, 3),            # rear candles
        (6, 18, 4), (41, 18, 4),             # left & right flank candles
        (13, 23, 4), (24, 24, 4), (34, 23, 4),  # foreground candles
    ]
    flames: list[tuple[int, int]] = []
    for cx_c, cy_base, h_wax in candle_pts:
        c.hline(cx_c - 1, cx_c + 1, cy_base, kr[3])  # iron drip saucer
        c.rect(cx_c - 1, cy_base - h_wax, cx_c, cy_base - 1, cr[4])
        c.vline(cx_c - 1, cy_base - h_wax, cy_base - 1, cr[6])
        fy = cy_base - h_wax - 2
        c.px(cx_c - 1, fy + 1, og[4])
        c.px(cx_c, fy + 1, og[3])
        c.px(cx_c - 1, fy, yl[5])
        flames.append((cx_c - 1, fy))

    # NO ground shadow because hang=True!
    c.outline_silhouette(ink)

    # Post-outline bright beeswax flame cores
    for fx, fy in flames:
        c.px_if_opaque(fx, fy, R["white"][6])
        c.px_if_opaque(fx, fy + 1, yl[5])
        c.px_if_opaque(fx + 1, fy + 1, og[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-tav-drt (1x2 = 16x32, formClass A, hang=True)
# Wall-mounted circular cork tavern dartboard pierced with feathered darts and a throwing knife.
# ---------------------------------------------------------------------------
def make_tav_drt() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    ak = R["aka"]
    rd = R["red"]
    gn = R["green"]
    kr = R["kuro"]
    st = R["steel"]
    rt = R["rooftile"]
    tl = R["teal"]

    # Iron wall-hanging ring at top (x=7..8, y=2..3) — hang=True (NO ground shadow)
    c.rect(7, 2, 8, 3, st[4])

    # Arched dark-oak tavern backboard cabinet + lower chalk tally slate (x=2..13, y=4..27)
    c.rect(2, 5, 13, 27, dw[2])
    c.hline(4, 11, 4, wd[4])
    c.vline(2, 6, 26, wd[4])
    c.vline(13, 6, 26, dw[1])
    # Lower slate chalk scoreboard with white tally scratches
    c.rect(4, 22, 11, 25, kr[1])
    for tx in (5, 7, 9):
        c.px(tx, 23, cr[5])
        c.px(tx, 24, cr[4])

    # Circular cork & bristle tavern dartboard (cx=7.5, cy=13, r=5.2)
    c.ellipse(7.5, 13.0, 5.2, 5.2, kr[2])
    c.ellipse(7.5, 13.0, 4.4, 4.4, ak[5])
    # Alternating dark/cream sector wedges
    for y in range(9, 18):
        for x in range(3, 13):
            dx = x - 7.5
            dy = y - 13.0
            r2 = dx * dx + dy * dy
            if 2.0 <= r2 <= 18.0:
                ang_idx = int((math.atan2(dy, dx) + math.pi) / (math.pi / 4))
                if 8.5 <= r2 <= 12.5:
                    col = rd[3] if ang_idx % 2 == 0 else gn[3]
                else:
                    col = kr[2] if ang_idx % 2 == 0 else cr[4]
                c.px(x, y, col)
    # Green outer bull & bright crimson inner bullseye
    c.ellipse(7.5, 13.0, 1.4, 1.4, gn[3])
    c.px(7, 13, rd[4])
    c.px(8, 13, rd[3])

    # Feathered darts pierced into board (crimson flight upper-left, teal flight upper-right)
    c.line(6, 12, 3, 9, st[5])
    c.px(2, 8, rd[4])
    c.px(3, 8, rd[5])

    c.line(8, 11, 11, 8, st[5])
    c.px(11, 7, tl[4])
    c.px(12, 8, tl[5])

    # Heavy pirate throwing dagger stuck just below bullseye (x=8..13, y=14..18)
    c.line(8, 14, 11, 16, st[6])
    c.px(11, 15, rt[5])  # brass guard
    c.line(12, 17, 13, 18, wd[4])

    c.outline_silhouette(ink)
    c.px_if_opaque(9, 15, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-tav-sgn (2x2 = 32x32, formClass B, hang=True)
# Wrought-iron hanging tavern signboard painted with crossed cutlasses and a golden rum mug.
# ---------------------------------------------------------------------------
def make_tav_sgn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]
    rd = R["red"]

    # Vertical wrought-iron wall mounting plate on left (x=2..4, y=3..25) — hang=True (NO ground shadow)
    c.rect(2, 3, 4, 25, kr[2])
    c.vline(2, 3, 25, st[4])
    c.px(3, 5, st[5])
    c.px(3, 23, st[5])

    # Horizontal wrought-iron arm, diagonal brace & decorative scrollwork (x=5..29, y=3..11)
    c.hline(5, 28, 6, st[4])
    c.hline(5, 28, 7, kr[2])
    c.line(5, 14, 13, 7, kr[3])
    c.ellipse_ring(9, 10, 2, 2, st[3], 20)
    c.ellipse_ring(20, 4, 2, 1.5, st[3], 20)
    # Brass spearhead tip finial
    c.poly([(28, 5), (30, 6.5), (28, 8)], rt[5])

    # Twin iron hanging chains (x=11 and x=23, y=8..11)
    c.vline(11, 8, 11, st[4])
    c.vline(23, 8, 11, st[4])

    # Carved dark-oak tavern shield signboard (x=7..27, y=12..28)
    c.rect(8, 12, 26, 26, wd[3])
    c.hline(10, 24, 27, wd[3])
    c.hline(13, 21, 28, dw[2])
    c.rect(9, 13, 25, 25, dw[1])
    # Moulded cedar border & brass corner studs
    c.frame(8, 12, 26, 26, cd[4])
    for bx, by in ((8, 12), (26, 12), (8, 26), (26, 26)):
        c.px(bx, by, rt[5])

    # Emblem on signboard: Crossed silver pirate cutlasses + golden foaming rum tankard!
    c.line(11, 23, 23, 15, st[5])
    c.line(23, 23, 11, 15, st[5])
    c.px(11, 23, rt[5])  # brass cutlass guards
    c.px(23, 23, rt[5])
    # Golden rum mug in center (x=15..19, y=17..24)
    c.rect(15, 18, 19, 24, rt[5])
    c.vline(15, 18, 24, yl[4])
    c.vline(20, 19, 23, rt[4])  # mug handle
    c.hline(15, 19, 16, cr[6])  # rich white ale/rum froth
    c.hline(14, 19, 17, cr[5])
    c.px(14, 18, rd[3])  # tiny crimson banner accent

    c.outline_silhouette(ink)
    c.px_if_opaque(16, 19, yl[5])
    c.px_if_opaque(29, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-tav-pno (3x2 = 48x32, formClass B)
# Weathered mahogany tavern saloon upright piano with yellowed ivory keys, brass sconces, and rum glass.
# ---------------------------------------------------------------------------
def make_tav_pno() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    kr = R["kuro"]
    fl = R["foliage"]

    # 3/4 Upper mahogany cabinet top lid (x=6..41, y=5..9)
    c.poly([(8, 5), (39, 5), (41, 9), (6, 9)], ch[4])
    c.hline(8, 39, 5, ch[6])
    c.hline(6, 41, 9, ch[5])

    # Green rum bottle & amber tumbler glass perched atop right piano lid (x=33..39, y=2..7)
    c.rect(34, 4, 36, 7, fl[3])
    c.vline(34, 4, 7, fl[5])
    c.px(35, 2, fl[4])
    c.px(35, 3, cd_c := R["cedar"][5])
    c.rect(38, 5, 39, 7, og[4])
    c.px(38, 5, cr[5])

    # Upper front cabinet face with 3 recessed crimson-fabric soundboard panels (x=6..41, y=10..16)
    c.rect(6, 10, 41, 16, mp[2])
    for px0 in (9, 19, 30):
        pw = 8 if px0 != 19 else 9
        c.rect(px0, 11, px0 + pw, 15, rd[1])
        c.frame(px0, 11, px0 + pw, 15, ch[3])

    # Open cream sheet-music book resting on center music desk (x=19..28, y=8..14)
    c.rect(19, 9, 28, 14, cr[5])
    c.vline(23, 9, 14, cr[3])
    for ny in (10, 12):
        c.hline(20, 22, ny, dw[2])
        c.hline(25, 27, ny, dw[2])

    # Twin brass candle sconces flanking sheet music (x=13 and x=34, y=10..14)
    for sx in (13, 34):
        c.px(sx, 14, rt[5])
        c.rect(sx, 11, sx, 13, cr[5])
        c.px(sx, 10, yl[5])

    # Projecting 3/4 saloon keyboard manual bed (x=4..43, y=16..20)
    c.rect(4, 16, 43, 21, ch[3])
    # Cheek blocks at left & right ends of keyboard
    c.rect(4, 15, 6, 28, ch[4])
    c.vline(4, 15, 28, ch[5])
    c.rect(41, 15, 43, 28, mp[2])
    # Yellowed ivory white keys + ebony black sharps (x=7..40, y=17..19)
    for kx in range(7, 41):
        c.vline(kx, 17, 19, cr[5] if kx % 2 == 0 else yl[4])
        if kx % 7 not in (0, 3) and 8 <= kx <= 39 and kx % 2 == 1:
            c.vline(kx, 17, 18, kr[1])
    c.hline(7, 40, 20, ch[5])

    # Lower kneeboard cabinet, side legs & twin brass sustain pedals (y=21..28)
    c.rect(7, 21, 40, 27, dw[2])
    c.rect(10, 22, 37, 25, mp[1])
    c.rect(20, 26, 27, 28, ch[3])
    c.px(22, 27, rt[6])  # left brass pedal
    c.px(25, 27, rt[6])  # right brass pedal

    c.shadow_under(4, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline sconce candle flames & brass pedal gleams
    c.px_if_opaque(13, 10, R["white"][6])
    c.px_if_opaque(34, 10, R["white"][6])
    c.px_if_opaque(22, 27, yl[5])
    c.px_if_opaque(25, 27, yl[5])
    _ = cd_c
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-tav-fpl (3x3 = 48x48, formClass B)
# Smoky brick-and-stone pirate inn hearth crackling with amber embers and hanging iron stew kettle.
# ---------------------------------------------------------------------------
def make_tav_fpl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    br = R["brick"]
    st = R["stone"]
    pv = R["pavement"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    gl = R["glass"]

    # Upper stepped smoky red-brick chimney breast (x=13..34, y=3..18)
    c.poly([(14, 3), (33, 3), (35, 6), (12, 6)], st[4])  # stone chimney crown
    c.hline(14, 33, 3, st[5])
    c.rect(12, 7, 35, 18, br[3])
    # Staggered brick courses + smoky soot darkening toward bottom center
    for by in range(7, 18, 3):
        c.hline(12, 35, by, br[1])
        offset = 2 if (by // 3) % 2 == 0 else 0
        for bx in range(14 + offset, 34, 5):
            c.vline(bx, by, min(17, by + 2), br[1])
            c.px(bx - 1, by + 1, br[4])
    # Smoke patina above mantel
    c.rect(18, 14, 29, 17, pv[1])

    # Heavy weathered ship-timber oak mantelpiece shelf (x=5..42, y=18..22)
    c.poly([(7, 18), (40, 18), (42, 20), (5, 20)], cd[4])
    c.hline(7, 40, 18, cd[5])
    c.rect(5, 21, 42, 22, wd[3])
    # Mantel trinkets: ship-in-a-bottle on left + brass candlestick on right
    c.rect(9, 15, 14, 17, gl[4])
    c.px(11, 16, R["cream"][6])  # tiny sail inside bottle
    c.px(15, 16, cd[4])
    c.vline(37, 15, 17, rt[5])
    c.px(37, 14, yl[5])

    # Wide brick hearth body flanking arched stone firebox (x=6..41, y=23..40)
    c.rect(6, 23, 41, 40, br[3])
    for by in range(24, 40, 3):
        c.hline(6, 41, by, br[1])
    c.vline(6, 23, 40, br[4])
    c.vline(41, 23, 40, br[1])

    # Cut-stone voussoir arch framing dark soot-lined firebox (x=13..34, y=25..40)
    c.rect(12, 25, 35, 40, st[3])
    c.hline(13, 34, 24, st[4])
    c.rect(15, 26, 32, 40, kr[0])
    c.hline(16, 31, 25, kr[1])
    # Soot stain licking top of stone arch
    c.hline(20, 27, 24, pv[1])
    c.hline(21, 26, 23, pv[0])

    # Raised flagstone hearth apron slab at bottom (x=4..43, y=40..44)
    c.poly([(6, 40), (41, 40), (43, 42), (4, 42)], st[4])
    c.rect(4, 43, 43, 44, st[2])
    for sx in (13, 24, 34):
        c.vline(sx, 40, 44, st[1])

    # Split charred firewood logs, crackling amber-orange flames & hanging iron stew kettle!
    c.line(17, 39, 25, 37, dw[2])
    c.line(30, 39, 22, 37, dw[1])
    # Glowing ember bed & flames
    c.ellipse(23.5, 38.5, 5.5, 1.8, og[2])
    c.ellipse(23.5, 37.5, 4.2, 1.8, og[4])
    for fx, fh in ((20, 2), (22, 3), (24, 4), (26, 3), (28, 2)):
        c.vline(fx, 37 - fh, 37, og[4])
        c.px(fx, 38 - fh, yl[4])

    # Hanging black cast-iron round stew kettle on iron chain (x=20..27, y=26..34)
    c.vline(23, 26, 28, st[3])
    c.ellipse(23.5, 31.5, 3.6, 2.8, kr[2])
    c.ellipse(22.8, 31.0, 2.2, 1.6, kr[3])
    c.hline(21, 26, 29, st[4])  # kettle rim & bail handle
    c.hline(22, 25, 30, og[3])  # bubbling stew

    c.shadow_under(4, 43, 45, 45, st[1])
    c.outline_silhouette(ink)

    # Post-outline crackling hearth flame cores & mantel candle flame
    c.px_if_opaque(24, 35, R["white"][6])
    c.px_if_opaque(23, 36, yl[5])
    c.px_if_opaque(25, 36, yl[5])
    c.px_if_opaque(22, 37, og[5])
    c.px_if_opaque(26, 37, og[5])
    c.px_if_opaque(37, 14, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-tav-spl (2x2 = 32x32, formClass B, decal=True)
# Flat spilled amber rum puddle scattered with green glass shards and gleaming doubloons on floorboards.
# ---------------------------------------------------------------------------
def make_tav_spl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    fl = R["foliage"]
    gn = R["green"]
    cd = R["cedar"]
    cr = R["cream"]

    # Multi-lobed glossy amber spilled rum puddle (FLAT FLOOR DECAL — zero box outline/shadow)
    lobes = [
        (16.0, 16.0, 8.5, 6.2),
        (11.0, 13.5, 5.5, 4.2),
        (21.5, 18.5, 5.2, 3.8),
        (14.0, 20.5, 4.8, 3.2),
    ]
    for y in range(4, 28):
        for x in range(4, 29):
            d_min = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in lobes)
            if d_min <= 1.0:
                if d_min > 0.78:
                    col = ch[3]
                elif d_min > 0.42:
                    col = ch[4] if (x + y) % 5 != 0 else rt[4]
                else:
                    col = rt[5] if (x - y) < 2 else ch[5]
                c.px(x, y, col)

    # Satellite rum splash droplets
    for dx0, dy0 in ((6, 9), (7, 9), (26, 12), (25, 24), (9, 24)):
        c.px(dx0, dy0, ch[4])
    c.px(13, 12, yl[5])  # liquid sheen highlight
    c.px(14, 12, cr[6])
    c.px(19, 17, og[5])

    # Broken dark-green glass rum bottle neck with cork stopper (x=6..12, y=16..21)
    c.poly([(6, 19), (10, 16), (12, 19), (8, 21)], fl[2])
    c.line(7, 19, 10, 17, fl[4])
    c.px(6, 20, cd[4])   # cork stopper still in broken neck
    c.px(9, 17, gn[5])   # glass edge glint

    # Scattered jagged green glass shards
    shards = [
        [(14, 19), (16, 18), (15, 20)],
        [(11, 14), (12, 13), (12, 15)],
        [(20, 21), (22, 21), (21, 22)],
    ]
    for sh in shards:
        c.poly(sh, fl[3])
        c.px(sh[0][0], sh[0][1], gn[5])

    # Three gleaming scattered gold pirate doubloons
    for gx, gy in ((19, 12), (23, 17), (16, 22)):
        c.rect(gx, gy, gx + 1, gy + 1, rt[5])
        c.px(gx, gy, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-tav-bar", 4, 2, "Class B", make_tav_bar),
    ("pi-w01-tav-keg", 3, 2, "Class B", make_tav_keg),
    ("pi-w01-tav-tbl", 3, 2, "Class B", make_tav_tbl),
    ("pi-w01-tav-bnc", 3, 1, "Class A", make_tav_bnc),
    ("pi-w01-tav-chd", 3, 2, "Class B (hang)", make_tav_chd),
    ("pi-w01-tav-drt", 1, 2, "Class A (hang)", make_tav_drt),
    ("pi-w01-tav-sgn", 2, 2, "Class B (hang)", make_tav_sgn),
    ("pi-w01-tav-pno", 3, 2, "Class B", make_tav_pno),
    ("pi-w01-tav-fpl", 3, 3, "Class B", make_tav_fpl),
    ("pi-w01-tav-spl", 2, 2, "Class B (decal)", make_tav_spl),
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
    cell_w, cell_h = 320, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (13, 23, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b02 Pirate Tavern Bar, Kegs & Hearth (4x QA | pirate-isles.json)",
        fill=(235, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 244
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 62, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 86, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 86, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 60, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
