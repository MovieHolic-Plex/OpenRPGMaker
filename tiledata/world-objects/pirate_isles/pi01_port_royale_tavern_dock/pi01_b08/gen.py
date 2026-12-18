#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b08.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b08
Title: 총독 관저·해군 요새 집무실·기치·감옥·현상수배판 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on pi-w01-gov-crl)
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
# 1. pi-w01-gov-dsk (4x2 = 64x32, formClass B)
# Regal walnut colonial governor desk with emerald leather inlay, wax-sealed charters, and brass candelabrum.
# ---------------------------------------------------------------------------
def make_gov_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    fl = R["foliage"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    rd = R["red"]

    # 3/4 Regal Walnut Desk Top (y=6..16) with gold-trimmed emerald leather blotter inlay
    c.poly([(7, 6), (56, 6), (59, 16), (4, 16)], fw[3])
    c.hline(7, 56, 6, fw[4])
    c.hline(4, 59, 16, yl[3])  # Gilded brass desk edge molding
    # Emerald-green tooled leather inlay panel
    c.poly([(11, 8), (52, 8), (54, 14), (9, 14)], fl[2])
    c.hline(11, 52, 8, yl[3])
    c.hline(9, 54, 14, yl[2])
    c.poly([(12, 9), (51, 9), (52, 13), (11, 13)], fl[3])

    # Recessed center knee-hole modesty panel with gold colonial seal (x=21..42, y=17..26)
    c.rect(21, 17, 42, 26, dw[2])
    c.frame(24, 19, 39, 24, yl[2])
    c.rect(30, 20, 33, 23, yl[3])

    # Left & Right Carved Walnut Pedestal Cabinets (x=5..20 and x=43..58, y=17..28)
    for px0 in (5, 43):
        c.rect(px0, 17, px0 + 15, 28, wd[3])
        c.vline(px0, 17, 28, fw[3])
        c.hline(px0, px0 + 15, 17, dw[2])
        c.hline(px0 - 1, px0 + 16, 28, fw[2])
        # Two stacked drawer fronts with gilded brass bail pulls
        for dy in (19, 24):
            c.rect(px0 + 2, dy, px0 + 13, dy + 2, dw[3])
            c.hline(px0 + 2, px0 + 13, dy, fw[3])
            c.hline(px0 + 6, px0 + 9, dy + 1, yl[4])

    # Left Desktop Prop: 3-Branch Brass Candelabrum with tall white candles (x=10..16, y=2..12)
    c.ellipse(13, 12, 2.5, 1.0, yl[3])
    c.vline(13, 6, 11, yl[4])
    c.hline(10, 16, 7, yl[4])
    for cx_c in (10, 13, 16):
        c.vline(cx_c, 4, 6, cr[6])
        c.px(cx_c, 3, og[4])

    # Center Desktop Prop: Open Royal Charter Parchment with trailing crimson wax seal (x=23..38, y=9..14)
    c.poly([(24, 9), (37, 9), (38, 13), (23, 13)], cr[5])
    c.hline(25, 35, 10, wd[3])
    c.hline(25, 33, 12, wd[3])
    # Red wax seal + hanging ribbon over front edge
    c.rect(34, 12, 35, 13, rd[3])
    c.vline(34, 14, 17, rd[4])

    # Right Desktop Props: White feather quill in brass inkwell + bound naval ledger books (x=41..53)
    c.rect(41, 11, 42, 12, yl[4])
    c.line(42, 10, 45, 5, cr[6])
    c.line(43, 9, 45, 6, cr[5])
    # Stacked red & navy leather ledgers
    c.rect(46, 10, 53, 12, R["navy"][2])
    c.hline(46, 53, 10, R["navy"][4])
    c.rect(47, 8, 52, 9, rd[3])
    c.hline(47, 52, 11, cr[5])

    c.shadow_under(4, 21, 29, 29, R["stone"][1])
    c.shadow_under(42, 59, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing candle flames & gilded brass glints
    for cx_c in (10, 13, 16):
        c.px(cx_c, 2, yl[5])
        c.px_if_opaque(cx_c, 3, R["white"][6])
    c.px_if_opaque(31, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-gov-bnt (3x3 = 48x48, formClass B)
# Roofed timber port noticeboard pinned thick with curling pirate WANTED bounty posters and reward tags.
# ---------------------------------------------------------------------------
def make_gov_bnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]

    # Twin heavy timber posts + stone foot collars (x=5..8 and x=39..42, y=10..43)
    for px0 in (5, 39):
        c.rect(px0 - 1, 40, px0 + 4, 43, R["stone"][2])
        c.hline(px0 - 1, px0 + 4, 40, R["stone"][4])
        c.rect(px0, 10, px0 + 3, 39, wd[3])
        c.vline(px0, 10, 39, cd[4])
        c.vline(px0 + 3, 10, 39, dw[2])

    # Recessed plank backing board framed in oak (x=8..39, y=11..34)
    c.rect(8, 11, 39, 34, dw[2])
    for py in range(14, 34, 4):
        c.hline(9, 38, py, dw[1])
    c.frame(8, 11, 39, 34, fw[3])
    c.hline(8, 39, 34, cd[4])

    # Pitched 3/4 cedar-shingle gable/eave roof hood over noticeboard (y=3..11)
    c.poly([(6, 3), (41, 3), (45, 10), (2, 10)], fw[3])
    for sy in (5, 8):
        c.hline(4, 43, sy, wd[2])
    for sx in range(6, 42, 5):
        c.vline(sx, 4, 9, wd[3])
    c.hline(6, 41, 3, cd[5])
    c.hline(2, 45, 10, dw[2])

    # Six overlapping curling WANTED bounty posters pinned across board
    # 1) Large central King's Bounty poster with tricorn pirate mugshot & red seal (x=18..28, y=13..26)
    c.rect(18, 13, 28, 26, cr[5])
    c.hline(19, 27, 14, rd[3])  # Bold WANTED header
    c.rect(20, 16, 26, 21, kn[2])  # Mugshot frame
    c.hline(21, 25, 17, dw[1])  # Pirate tricorn hat
    c.rect(22, 18, 24, 20, cd[4])  # Pirate face
    c.px(22, 19, dw[0])  # Eyepatch
    c.hline(20, 26, 23, wd[3])  # Reward text
    c.px(27, 25, rd[3])  # Wax seal
    c.px(28, 26, dw[2])  # Curled bottom-right corner

    # 2) Top-left yellowed bounty poster pinned by iron dagger/nail (x=10..16, y=13..22)
    c.rect(10, 13, 16, 22, yl[4])
    c.rect(11, 15, 15, 18, wd[3])
    c.px(13, 13, st[5])
    c.hline(11, 15, 20, dw[2])

    # 3) Bottom-left curling white handbill (x=11..17, y=24..32)
    c.rect(11, 24, 17, 32, cr[6])
    c.hline(12, 16, 25, dw[3])
    c.rect(12, 27, 16, 29, kn[3])
    c.px(17, 32, dw[2])

    # 4) Top-right skull warrant poster (x=30..37, y=13..23)
    c.rect(30, 13, 37, 23, kn[4])
    c.rect(32, 16, 35, 19, dw[1])
    c.rect(33, 17, 34, 18, cr[6])  # Tiny skull emblem
    c.px(36, 22, rd[3])

    # 5) Bottom-right reward notice & hanging wooden bounty tag plaque below board
    c.rect(29, 25, 36, 32, cr[4])
    c.hline(30, 35, 27, rd[2])
    c.hline(30, 34, 30, wd[3])

    # Hanging gold-lettered reward plaque swinging under lower beam (x=17..30, y=36..40)
    c.vline(19, 35, 36, st[3])
    c.vline(28, 35, 36, st[3])
    c.rect(17, 37, 30, 40, wd[4])
    c.hline(19, 28, 38, yl[4])

    c.shadow_under(4, 10, 44, 45, R["stone"][1])
    c.shadow_under(38, 44, 44, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-gov-cge (2x3 = 32x48, formClass B)
# Grim suspended wrought-iron gibbet cage hanging from a timber beam frame with rusted padlock.
# ---------------------------------------------------------------------------
def make_gov_cge() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    br = R["brick"]
    yl = R["yellow"]
    cr = R["cream"]

    # Heavy weathered gallows upright post & stone base block on left (x=3..9, y=3..44)
    c.rect(3, 40, 11, 44, R["stone"][2])
    c.hline(3, 11, 40, R["stone"][4])
    c.rect(5, 3, 8, 39, wd[3])
    c.vline(5, 3, 39, cd[4])
    c.vline(8, 3, 39, dw[2])

    # Projecting top gallows arm + diagonal timber knee brace (x=5..24, y=4..13)
    c.rect(5, 4, 24, 6, wd[4])
    c.hline(5, 24, 4, cd[5])
    c.line(8, 12, 14, 6, wd[3])
    c.line(8, 13, 15, 6, dw[2])
    # Iron strap collar & hanging chain at x=19 (y=4..13)
    c.vline(19, 4, 6, st[3])
    for cy_ch in range(7, 13):
        c.px(19, cy_ch, st[4] if (cy_ch % 2 == 0) else kr[2])

    # Suspended Wrought-Iron Gibbet Cage (x=13..25, y=13..37)
    # Dark interior hollow + bleached bone/rag remnant at bottom of cage
    c.ellipse(19, 15, 5.5, 2.5, kr[1])
    c.rect(14, 15, 24, 34, kr[1])
    c.hline(16, 21, 33, cr[4])
    c.px(18, 32, cr[5])

    # Conical iron strap crown & vertical cage bars
    c.line(19, 12, 13, 16, st[3])
    c.line(19, 12, 25, 16, st[2])
    c.vline(19, 12, 36, st[4])
    for bx in (13, 16, 22, 25):
        col_b = st[3] if bx < 19 else kr[3]
        c.vline(bx, 16, 34, col_b)

    # Three riveted horizontal iron hoops + bottom basket cross
    for hy in (16, 23, 30, 34):
        c.hline(13, 25, hy, kr[3])
        c.hline(14, 20, hy, st[4])
        c.px(16, hy, st[5])
        c.px(22, hy, st[3])
    c.hline(15, 23, 36, kr[3])

    # Heavy rusted bronze-iron padlock hanging from front middle clasp (x=19..21, y=24..27)
    c.px(20, 24, st[4])
    c.rect(19, 25, 21, 27, br[4])
    c.px(20, 25, yl[4])

    c.shadow_under(3, 12, 45, 45, R["stone"][1])
    c.shadow_under(15, 23, 44, 45, R["stone"][1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-gov-stk (3x2 = 48x32, formClass B)
# Weathered oak colonial harbor pillory stocks with hinged iron clasp and carved neck-and-wrist holes.
# ---------------------------------------------------------------------------
def make_gov_stk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    yl = R["yellow"]

    # 3/4 Raised timber pillory platform base on harbor cobbles (x=4..43, y=22..28)
    c.poly([(7, 22), (40, 22), (43, 25), (4, 25)], cd[4])
    c.hline(7, 40, 22, cd[5])
    c.rect(4, 26, 43, 28, wd[3])
    c.hline(4, 43, 26, dw[2])

    # Twin upright oak posts with chamfered finials (x=8..11 and x=36..39, y=4..25)
    for px0 in (8, 36):
        c.rect(px0, 5, px0 + 3, 25, wd[3])
        c.vline(px0, 5, 25, cd[5])
        c.vline(px0 + 1, 5, 25, fw[4])
        c.hline(px0 + 1, px0 + 2, 4, cd[5])

    # Two thick horizontal split-oak clamping stock boards (upper y=8..13, lower y=14..19)
    c.rect(11, 8, 36, 13, fw[3])
    c.hline(11, 36, 8, cd[5])
    c.rect(11, 14, 36, 19, fw[3])
    c.hline(11, 36, 19, wd[2])
    # Horizontal split-board clamp seam across y=13..14
    c.hline(11, 36, 13, dw[2])
    c.hline(11, 36, 14, cd[4])

    # Carved 2-person neck & wrist holes along the clamping seam (left x=18, right x=29)
    for cx_p in (18, 29):
        # Central neck cutout
        c.rect(cx_p - 1, 12, cx_p + 1, 15, dw[0])
        c.hline(cx_p - 1, cx_p + 1, 16, cd[5])
        # Flanking left & right wrist cutouts
        c.rect(cx_p - 4, 13, cx_p - 3, 14, dw[0])
        c.px(cx_p - 4, 15, cd[5])
        c.rect(cx_p + 3, 13, cx_p + 4, 14, dw[0])
        c.px(cx_p + 3, 15, cd[5])

    # Forged iron hinge strap on left post & locked iron hasp + padlock on right post
    c.rect(7, 12, 10, 15, st[3])
    c.px(8, 13, st[5])
    c.rect(37, 12, 40, 15, st[3])
    c.rect(39, 16, 41, 18, st[2])
    c.px(40, 17, yl[4])

    c.shadow_under(4, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-gov-flg (2x4 = 32x64, formClass C)
# Tall white-painted naval fortress flagpole flying a royal-blue and gold maritime ensign banner.
# ---------------------------------------------------------------------------
def make_gov_flg() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    cw = R["coolwhite"]
    wh = R["white"]
    sn = R["stone"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Stepped carved limestone & brass naval fortress pedestal (x=3..12, y=49..60)
    c.rect(3, 56, 12, 60, sn[3])
    c.hline(3, 12, 56, sn[5])
    c.rect(4, 51, 11, 55, sn[4])
    c.hline(4, 11, 51, sn[6])
    c.hline(5, 10, 50, yl[4])  # Brass mast collar

    # Tall crisp white-painted naval flagpole mast (x=6..8, y=4..49) + golden orb finial
    c.rect(6, 4, 8, 49, cw[4])
    c.vline(6, 4, 49, wh[6])
    c.vline(8, 4, 49, cw[2])
    c.rect(6, 2, 8, 3, yl[4])
    c.px(7, 1, yl[5])
    # Brass halyard cleat & taut golden halyard cord
    c.px(9, 44, yl[4])
    c.vline(9, 25, 44, yl[3])

    # Rippling Royal-Blue & Gold Colonial Naval Ensign Banner (x=9..29, y=5..24)
    for x in range(9, 30):
        wave = int(round(1.2 * math.sin((x - 9) * 0.36)))
        y_top = 5 + wave
        y_bot = 23 + wave
        fold = (x - 9) % 7
        for y in range(y_top, y_bot + 1):
            # Gold fringe border along top, bottom & fly edge
            if y in (y_top, y_bot) or x == 29:
                col = yl[4] if fold < 4 else og[3]
            else:
                if fold in (1, 2):
                    col = bl[3]
                elif fold in (4, 5):
                    col = nv[2]
                else:
                    col = nv[3]
            c.px(x, y, col)

    # Upper-left Admiralty Canton (white & crimson cross, x=10..16, y=6..12)
    c.rect(10, 6, 16, 12, wh[5])
    c.hline(10, 16, 9, rd[3])
    c.vline(13, 6, 12, rd[3])

    # Golden Crowned Naval Anchor Emblem on right fly field (x=20..25, y=10..19)
    c.hline(21, 24, 10, yl[5])  # Crown top
    c.vline(22, 12, 18, yl[4])  # Anchor shank
    c.hline(21, 23, 13, yl[4])  # Anchor stock
    c.hline(20, 24, 18, yl[4])  # Anchor crown arms
    c.px(20, 17, yl[5])
    c.px(24, 17, yl[5])

    c.shadow_under(3, 13, 61, 61, sn[1])
    c.outline_silhouette(R["ink"][0])
    c.px_if_opaque(7, 2, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-gov-cel (3x3 = 48x48, formClass B)
# Heavy riveted iron colonial fortress prison cell bars with barred archway door and hanging keys.
# ---------------------------------------------------------------------------
def make_gov_cel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    pv = R["pavement"]
    kr = R["kuro"]
    st = R["steel"]
    rw = R["straw"]
    yl = R["yellow"]

    # Dark dungeon cell interior floor & stone back wall visible behind iron bars (x=8..39, y=7..40)
    c.rect(8, 7, 39, 31, pv[0])
    c.rect(8, 32, 39, 40, pv[1])
    # Heap of golden prisoner bedding straw & wall shackle inside cell
    c.ellipse(15, 36, 5, 2.2, rw[3])
    c.hline(12, 18, 35, rw[4])
    c.px(14, 34, rw[5])
    c.vline(33, 16, 22, st[2])
    c.ellipse_ring(33, 23, 1.5, 1.5, st[3], 12)

    # Colonial limestone ashlar side piers, top lintel & threshold sill
    c.rect(3, 4, 8, 43, sn[3])
    c.rect(39, 4, 44, 43, sn[3])
    c.rect(3, 3, 44, 8, sn[4])
    c.hline(3, 44, 3, sn[5])
    c.rect(3, 40, 44, 43, sn[3])
    c.hline(3, 44, 40, sn[5])
    # Stone ashlar block mortar lines on left/right piers
    for my in range(11, 39, 6):
        c.hline(3, 8, my, sn[1])
        c.hline(39, 44, my, sn[1])
        c.vline(4, my - 5, my - 1, sn[5])
    # Stone spandrel corners framing arched cell opening
    c.poly([(8, 8), (15, 8), (8, 14)], sn[2])
    c.poly([(39, 8), (32, 8), (39, 14)], sn[2])

    # Riveted wrought-iron vertical prison bars (x=10..37, spaced every 3-4px)
    for bx in (10, 14, 18, 21, 24, 27, 30, 34, 37):
        c.vline(bx, 8, 39, kr[3])
        if bx in (10, 18, 24, 30, 37):
            c.vline(bx, 9, 39, st[4])

    # Heavy horizontal iron flat-bars & central cell gate arch frame + lockbox
    for hy in (13, 25, 36):
        c.hline(9, 38, hy, kr[2])
        c.hline(9, 38, hy - 1, st[3])
        for bx in (10, 14, 18, 24, 30, 34, 37):
            c.px(bx, hy - 1, st[5])  # Rivet studs

    # Central cell door frame posts (x=17, x=31) + heavy iron lockbox at x=28..31, y=23..27
    c.vline(17, 9, 39, st[4])
    c.vline(31, 9, 39, kr[2])
    c.rect(28, 23, 31, 27, kr[3])
    c.px(29, 25, kr[0])  # Keyhole

    # Iron key-ring with two gleaming brass jailer keys hanging on right stone pier (x=41..43, y=20..27)
    c.px(42, 20, st[4])
    c.ellipse_ring(42, 22, 1.5, 1.5, yl[3], 14)
    c.vline(41, 24, 27, yl[4])
    c.px(40, 27, yl[4])
    c.vline(43, 24, 26, yl[3])

    c.shadow_under(3, 44, 44, 45, sn[1])
    c.outline_silhouette(kr[0])
    c.px_if_opaque(41, 24, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-gov-saf (2x2 = 32x32, formClass B)
# Heavy dark-iron naval payroll strongbox studded with brass rivets and triple keyholes.
# ---------------------------------------------------------------------------
def make_gov_saf() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]

    # 3/4 Heavy Armada Dark-Iron Strongbox Lid (y=6..14)
    c.poly([(6, 6), (25, 6), (27, 14), (4, 14)], kr[3])
    c.hline(6, 25, 6, st[4])
    # Criss-cross riveted steel reinforcement straps across top lid
    for sx in (10, 15, 21):
        c.line(sx, 6, sx - 1 if sx < 15 else (sx + 1 if sx > 15 else sx), 14, st[4])
    c.hline(5, 26, 10, st[4])
    c.hline(4, 27, 14, yl[4])  # Brass lid rim band

    # Front Armored Strongbox Face (x=4..27, y=15..26) + squat iron feet
    c.rect(4, 15, 27, 26, kr[2])
    c.frame(4, 15, 27, 26, st[3])
    c.rect(5, 27, 8, 28, kr[1])
    c.rect(23, 27, 26, 28, kr[1])

    # Forged iron drop-handles on left & right sides
    c.rect(3, 18, 3, 22, st[3])
    c.rect(28, 18, 28, 22, kr[3])

    # Brass corner plates & studded perimeter brass rivets
    for bx, by in ((5, 16), (26, 16), (5, 25), (26, 25), (9, 16), (22, 16), (9, 25), (22, 25)):
        c.px(bx, by, yl[4])

    # Ornate central gilded-brass escutcheon plate with triple naval payroll keyholes (x=10..21, y=18..23)
    c.rect(10, 18, 21, 23, og[3])
    c.frame(10, 18, 21, 23, yl[4])
    for kx in (12, 15, 19):
        c.vline(kx, 20, 21, kr[0])

    c.shadow_under(4, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(kr[0])
    c.px_if_opaque(11, 18, R["white"][6])
    c.px_if_opaque(5, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-gov-clk (2x3 = 32x48, formClass B)
# Tall ornate colonial mahogany grandfather clock with brass pendulum visible behind glass.
# ---------------------------------------------------------------------------
def make_gov_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    gl = R["glass"]

    # Molded mahogany plinth base (x=8..23, y=37..44)
    c.rect(8, 37, 23, 44, wd[3])
    c.hline(8, 23, 37, fw[4])
    c.frame(10, 39, 21, 42, dw[2])
    c.rect(9, 44, 11, 45, dw[2])
    c.rect(20, 44, 22, 45, dw[2])

    # Tall mahogany waist case with leaded-glass pendulum window (x=10..21, y=19..36)
    c.rect(10, 19, 21, 36, wd[3])
    c.vline(10, 19, 36, fw[4])
    c.vline(21, 19, 36, dw[2])
    # Dark glass pendulum window (x=12..19, y=21..34)
    c.rect(12, 21, 19, 34, gl[0])
    c.frame(12, 21, 19, 34, fw[3])
    # Brass drive weights & swinging golden pendulum bob inside glass
    c.vline(14, 22, 27, og[3])
    c.vline(18, 22, 29, og[3])
    c.vline(16, 22, 30, yl[4])
    c.ellipse(16, 31, 2.0, 2.0, yl[4])
    c.vline(13, 23, 27, gl[3])  # Glass reflection streak

    # Ornate colonial swan-neck pediment clock hood (x=8..23, y=3..18)
    c.rect(9, 6, 22, 18, wd[3])
    c.vline(9, 6, 18, fw[4])
    c.hline(8, 23, 6, fw[4])
    c.hline(8, 23, 18, fw[4])
    # Swan-neck arch crest & three brass spire finials (y=2..5)
    c.rect(10, 4, 13, 5, fw[3])
    c.rect(18, 4, 21, 5, fw[3])
    for fx in (9, 15, 22):
        c.vline(fx, 2, 4, yl[4])

    # Circular ivory-and-brass clock dial face + hands at 10:10 (cx=15.5, cy=12, r=4.2)
    c.ellipse(15.5, 12, 4.3, 4.3, yl[3])
    c.ellipse(15.5, 12, 3.3, 3.3, cr[5])
    c.line(15, 12, 14, 10, dw[0])
    c.line(16, 12, 18, 10, dw[0])

    c.shadow_under(8, 23, 45, 46, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(16, 31, R["white"][6])
    c.px_if_opaque(15, 2, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-gov-arm (1x3 = 16x48, formClass A)
# Wooden uniform stand displaying a navy-and-gold colonial officer coat, tricorn hat, and dress rapier.
# ---------------------------------------------------------------------------
def make_gov_arm() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    cw = R["coolwhite"]
    st = R["steel"]

    # Turned wooden cross-foot uniform stand base (x=3..12, y=33..44)
    c.rect(7, 32, 8, 42, wd[3])
    c.vline(7, 32, 42, fw[4])
    c.hline(3, 12, 43, fw[3])
    c.hline(4, 11, 42, fw[4])

    # Royal-Navy & Gold Colonial Officer Tailcoat (x=2..13, y=15..33)
    c.rect(3, 16, 12, 27, nv[2])
    c.rect(4, 27, 6, 32, nv[2])   # Left coat tail
    c.rect(9, 27, 11, 32, nv[1])  # Right coat tail
    # Sunlit left sleeve & shaded right sleeve
    c.rect(2, 17, 3, 25, bl[2])
    c.rect(12, 17, 13, 25, nv[1])
    c.hline(2, 3, 24, yl[4])      # Gold sleeve cuffs
    c.hline(12, 13, 24, yl[3])

    # Crisp white waistcoat V-lapels, crimson sash belt & double row of brass buttons
    c.poly([(6, 16), (9, 16), (8, 23), (7, 23)], cw[5])
    c.hline(4, 11, 25, rd[3])
    c.px(7, 25, yl[5])  # Gold belt buckle
    for by in (18, 20, 22):
        c.px(5, by, yl[4])
        c.px(10, by, yl[4])

    # Fringed Gold Bullion Epaulettes on both shoulders (y=15..17)
    c.rect(2, 15, 4, 16, yl[4])
    c.rect(11, 15, 13, 16, yl[4])

    # Wooden neck finial & Cocked Navy-and-Gold Tricorn Hat with white feather plume (y=4..14)
    c.rect(7, 13, 8, 15, fw[3])
    c.poly([(3, 10), (7, 6), (8, 6), (12, 10), (11, 11), (4, 11)], nv[2])
    c.hline(4, 11, 10, yl[4])  # Gold braid cockade rim
    c.px(5, 8, cw[5])          # White ostrich plume
    c.px(4, 7, R["white"][6])

    # Dress Rapier with golden swept-hilt basket hung at officer's right side (x=12..13, y=24..40)
    c.rect(12, 25, 13, 26, yl[4])
    c.vline(12, 27, 39, st[5])

    c.shadow_under(3, 12, 44, 45, R["stone"][1])
    c.outline_silhouette(R["ink"][0])
    c.px_if_opaque(3, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-gov-crl (3x3 = 48x48, formClass B, decal=true)
# Flat inlaid stone-and-bronze colonial plaza compass medallion set flush in cobblestones.
# ---------------------------------------------------------------------------
def make_gov_crl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    tl = R["teal"]
    rt = R["rooftile"]
    yl = R["yellow"]
    og = R["orange"]

    # Flat pavement inlay decal (decal=true): ZERO cast drop shadow, ZERO 3D vertical wall extrusion.
    cx, cy = 23.5, 23.5

    # Outer flush cobblestone & carved limestone curb medallion ring (r <= 20.5)
    for y in range(2, 46):
        for x in range(2, 46):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r <= 20.5:
                ang = math.atan2(dy, dx)
                sector = int(round((ang + math.pi) / (math.pi / 8.0))) % 16
                if r >= 19.3:
                    # Soft stone mortar bedding seam around perimeter
                    col = pv[1]
                elif r >= 16.2:
                    # Radial carved limestone & slate cobble voussoir ring
                    spoke_gap = abs(((ang + math.pi) % (math.pi / 8.0)) - (math.pi / 16.0))
                    if spoke_gap > 0.16:
                        col = pv[2]
                    elif sector % 2 == 0:
                        col = cr[4] if (dx + dy < 0) else cr[3]
                    else:
                        col = sn[4] if (dx + dy < 0) else sn[3]
                elif r >= 14.5:
                    # Patinated bronze outer bezel ring
                    col = rt[4] if (dx + dy < 0) else rt[2]
                elif r >= 5.0:
                    # Recessed dark slate & verdigris-teal inlay field
                    if abs(r - 10.5) < 0.7:
                        col = yl[2]
                    else:
                        col = tl[1] if ((x + y) % 3 == 0) else pv[1]
                else:
                    col = rt[3]
                c.px(x, y, col)

    # Secondary 4 Diagonal Bronze/Turquoise Star Points (NE, SE, SW, NW, length=12)
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        tip_x = cx + sx * 10.5
        tip_y = cy + sy * 10.5
        p_left = (cx + sy * 2.5, cy - sx * 2.5)
        p_right = (cx - sy * 2.5, cy + sx * 2.5)
        c.poly([(cx, cy), (tip_x, tip_y), p_left], tl[4])
        c.poly([(cx, cy), (tip_x, tip_y), p_right], tl[2])

    # Primary 4 Cardinal Burnished-Bronze & Ivory Compass Rose Points (N, E, S, W, length=15.5)
    # North blade
    c.poly([(23.5, 7.5), (23.5, 23.5), (19.5, 23.5)], yl[4])
    c.poly([(23.5, 7.5), (27.5, 23.5), (23.5, 23.5)], og[3])
    # South blade
    c.poly([(23.5, 39.5), (19.5, 23.5), (23.5, 23.5)], yl[3])
    c.poly([(23.5, 39.5), (23.5, 23.5), (27.5, 23.5)], rt[2])
    # West blade
    c.poly([(7.5, 23.5), (23.5, 19.5), (23.5, 23.5)], yl[4])
    c.poly([(7.5, 23.5), (23.5, 23.5), (23.5, 27.5)], og[3])
    # East blade
    c.poly([(39.5, 23.5), (23.5, 19.5), (23.5, 23.5)], yl[3])
    c.poly([(39.5, 23.5), (23.5, 23.5), (23.5, 27.5)], rt[2])

    # Crisp central bronze-and-ivory governor sun/compass hub disc
    c.ellipse(cx, cy, 4.0, 4.0, rt[2])
    c.ellipse(cx, cy, 3.0, 3.0, yl[4])
    c.ellipse(cx, cy, 1.5, 1.5, cr[5])
    # North cardinal ivory pip at top ring
    c.rect(23, 5, 24, 6, cr[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-gov-dsk", 4, 2, "formClass B", make_gov_dsk),
    ("pi-w01-gov-bnt", 3, 3, "formClass B", make_gov_bnt),
    ("pi-w01-gov-cge", 2, 3, "formClass B", make_gov_cge),
    ("pi-w01-gov-stk", 3, 2, "formClass B", make_gov_stk),
    ("pi-w01-gov-flg", 2, 4, "formClass C", make_gov_flg),
    ("pi-w01-gov-cel", 3, 3, "formClass B", make_gov_cel),
    ("pi-w01-gov-saf", 2, 2, "formClass B", make_gov_saf),
    ("pi-w01-gov-clk", 2, 3, "formClass B", make_gov_clk),
    ("pi-w01-gov-arm", 1, 3, "formClass A", make_gov_arm),
    ("pi-w01-gov-crl", 3, 3, "formClass B (decal)", make_gov_crl),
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
    cols, rows = 5, 2
    cell_w, cell_h = 336, 432
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (19, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b08 Colonial Governor & Naval Fortress (4x QA | pirate-isles.json)",
        fill=(238, 232, 218, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 37, 50, 255),
            outline=(68, 82, 102, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 65, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 118, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 48, 62, 255), outline=(112, 128, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 180, 196, 255))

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

    verify_against_catalog("pi01_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
