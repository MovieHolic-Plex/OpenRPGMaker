#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI03 batch pi03_b07.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b07
Title: 범선 항해 소품·구명보트·부두 크레인·해적 현상금 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
            if x0 == x1 and x1 >= 0 and y0 == y1:
                break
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
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. pi-w03-shp-lng (4x2 = 64x32, formClass B)
# Full wooden ship longboat resting in heavy timber deck chocks with neatly stowed oars and mast.
# ---------------------------------------------------------------------------
def make_shp_lng() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    nv = R["navy"]
    rd = R["red"]
    sw = R["straw"]
    st = R["steel"]

    # Heavy notched hardwood deck chock cradles at bow-quarter & stern-quarter (y=23..28)
    for cx0 in (15, 43):
        c.rect(cx0, 24, cx0 + 6, 28, wd[2])
        c.hline(cx0, cx0 + 6, 28, dw[1])
        c.vline(cx0, 23, 28, cd[4])
        c.vline(cx0 + 6, 23, 28, wd[1])
        # Iron deck ring bolt
        c.px(cx0 + 3, 27, st[4])

    # 3/4 Ship's 6-Oar Longboat hull & open top cockpit (pointed bow at x=4, square transom at x=59)
    # Upper 3/4 open boat cockpit ellipse/polygon (y=6..16)
    for x in range(4, 60):
        if x < 16:
            t = (x - 4) / 12.0
            half_y = 0.5 + 4.8 * (t ** 0.75)
        elif x <= 48:
            half_y = 5.3
        else:
            t = (60 - x) / 12.0
            half_y = 2.6 + 2.7 * (t ** 0.8)
        y_top = int(round(11.5 - half_y))
        y_rim = int(round(11.5 + half_y))
        # Inner dark ribs & hull cavity
        for y in range(y_top + 1, y_rim):
            col_in = dw[2] if (x % 4 == 0) else dw[1]
            c.px(x, y, col_in)
        # Sunlit far gunwale & near gunwale rail
        c.px(x, y_top, cd[5])
        c.px(x, y_rim, cd[4])

        # Clinker lapstrake exterior hull plank strakes below near gunwale (y_rim+1 .. y_keel)
        hull_drop = int(round(3.0 + 4.5 * math.sin(min(1.0, max(0.0, (x - 3) / 57.0)) * math.pi)))
        y_keel = min(25, y_rim + hull_drop)
        for y in range(y_rim + 1, y_keel + 1):
            dy = y - y_rim
            if dy == 1:
                c.px(x, y, cr[5])  # Crisp cream painted sheer band
            elif dy == 2:
                c.px(x, y, nv[2])  # Royal navy trim stripe
            elif y == y_keel:
                c.px(x, y, dw[1])  # Keel shadow
            else:
                c.px(x, y, fw[4] if (dy % 2 == 1 and x < 44) else wd[3])

    # Four transverse rower thwarts (benches) across open boat interior
    for tx in (17, 26, 35, 44):
        c.vline(tx, 7, 15, cd[4])
        c.vline(tx + 1, 7, 15, wd[3])

    # Neatly stowed furled canvas boat-mast & 6 ash oars resting lengthwise inside boat (x=12..55, y=9..13)
    c.hline(11, 53, 10, cr[5])  # Furled white canvas sail wrapped around spar
    c.hline(10, 55, 11, cd[5])  # Ash mast & upper oars
    c.hline(13, 54, 12, fw[4])  # Lower oar shafts
    # Painted crimson oar-blade tips grouped toward stern (x=47..54)
    c.rect(48, 9, 53, 10, cd[4])
    c.rect(49, 12, 54, 13, cd[4])
    c.vline(52, 9, 13, rd[3])
    # Coiled bow painter rope in forepeak (x=8..11, y=10..12)
    c.rect(8, 10, 10, 12, sw[4])
    # Stern rudder post & iron pintles at right transom (x=59..60, y=10..21)
    c.vline(60, 10, 21, wd[3])
    c.px(59, 13, st[4])
    c.px(59, 18, st[4])

    # Heavy hemp hold-down lashings strapping boat down to the two deck chocks
    for lx in (18, 46):
        c.vline(lx, 16, 26, sw[4])
        c.vline(lx + 1, 17, 26, sw[2])

    c.shadow_under(10, 56, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(18, 18, cr[6])
    c.px_if_opaque(26, 11, cr[6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-shp-dav (3x3 = 48x48, formClass B)
# Pair of curved black wrought-iron ship deck boat davits rigged with rope blocks and tackle.
# ---------------------------------------------------------------------------
def make_shp_dav() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    sw = R["straw"]

    # Heavy bolted teak deck bulwark plinth at bottom (x=5..42, y=37..43)
    c.poly([(7, 37), (40, 37), (42, 40), (5, 40)], cd[4])
    c.hline(7, 40, 37, cd[5])
    c.rect(5, 40, 42, 43, wd[3])
    c.hline(5, 42, 43, R["darkwood"][1])

    # Horizontal wrought-iron tie-rod spreader bar linking the twin davits (x=12..31, y=17)
    c.hline(12, 31, 17, st[3])
    c.hline(12, 31, 18, kr[1])

    def draw_davit(x_base: int, y_drop_off: int) -> None:
        """Draw one swan-necked wrought-iron davit crane curving up and overhanging right."""
        # Bolted cast-iron deck socket flange & belaying cleat
        c.rect(x_base - 2, 34, x_base + 3, 39, kr[2])
        c.hline(x_base - 2, x_base + 3, 34, st[4])
        c.px(x_base - 1, 36, st[5])
        c.px(x_base + 2, 36, st[4])
        # Coiled hemp fall rope hung on side cleat (y=27..33)
        c.ellipse(x_base - 2, 30, 1.8, 3.0, sw[3])
        c.vline(x_base - 3, 28, 32, sw[4])

        # Vertical wrought-iron column (y=13..34)
        c.rect(x_base, 13, x_base + 2, 34, kr[2])
        c.vline(x_base, 13, 34, st[4])
        c.vline(x_base + 2, 13, 34, kr[0])

        # Graceful 3/4 gooseneck iron arch curving up to y=4+off and overhanging right by +10px
        arc_pts = [
            (x_base + 1, 13),
            (x_base + 2, 9),
            (x_base + 4, 6 + y_drop_off),
            (x_base + 7, 4 + y_drop_off),
            (x_base + 10, 5 + y_drop_off),
            (x_base + 11, 8 + y_drop_off),
        ]
        for i in range(len(arc_pts) - 1):
            ax0, ay0 = arc_pts[i]
            ax1, ay1 = arc_pts[i + 1]
            c.line(ax0, ay0 + 2, ax1, ay1 + 2, kr[0])
            c.line(ax0, ay0 + 1, ax1, ay1 + 1, kr[2])
            c.line(ax0, ay0, ax1, ay1, st[4])

        # Hanging double-sheave wooden tackle block, triple hemp falls & forged boat hook
        hx = x_base + 11
        hy_top = 9 + y_drop_off
        # Upper wooden pulley block
        c.rect(hx - 1, hy_top, hx + 1, hy_top + 3, ch[4])
        c.px(hx, hy_top + 1, yl[4])
        # Triple taut vertical hemp tackle ropes
        c.vline(hx - 1, hy_top + 4, hy_top + 18, sw[4])
        c.vline(hx, hy_top + 4, hy_top + 18, sw[2])
        c.vline(hx + 1, hy_top + 4, hy_top + 18, sw[3])
        # Lower wooden pulley block
        ly = hy_top + 19
        c.rect(hx - 1, ly, hx + 1, ly + 3, ch[4])
        c.px(hx, ly + 1, yl[4])
        # Heavy forged-iron boat suspension hook
        c.vline(hx, ly + 4, ly + 6, st[4])
        c.hline(hx - 1, hx + 1, ly + 7, st[3])
        c.px(hx + 2, ly + 6, st[5])

    # Left & Right matching davit pair (offset 1px vertically for crisp 3/4 depth)
    draw_davit(10, 0)
    draw_davit(28, 1)

    c.shadow_under(5, 42, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(21, 10, yl[5])
    c.px_if_opaque(39, 11, yl[5])
    c.px_if_opaque(17, 4, st[6])
    c.px_if_opaque(35, 5, st[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-shp-pum (2x2 = 32x32, formClass B)
# Sturdy vertical wooden ship bilge-water hand pump with iron lever handle and bronze spout.
# ---------------------------------------------------------------------------
def make_shp_pum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    wh = R["white"]

    # Bolted octagonal wooden & iron deck flange collar around pump base (x=9..21, y=25..29)
    c.ellipse(15.0, 27.0, 6.2, 2.2, wd[2])
    c.ellipse(15.0, 26.2, 5.5, 1.8, st[3])
    c.px(11, 26, st[5])
    c.px(19, 26, st[4])

    # Small oak scupper catch-bucket on left receiving bilge water splash (x=3..10, y=22..28)
    c.rect(4, 23, 9, 28, wd[3])
    c.vline(4, 23, 28, cd[4])
    c.hline(4, 9, 25, st[3])
    c.ellipse(6.5, 23.0, 2.8, 1.2, tl[4])

    # Sturdy vertical octagonal oak bilge-pump column (x=11..19, y=10..26)
    c.rect(11, 10, 19, 26, wd[3])
    c.vline(11, 10, 26, cd[4])
    c.vline(12, 10, 26, cd[4])
    c.vline(13, 10, 26, fw := R["floorwood"][4])
    c.vline(18, 10, 26, wd[2])
    c.vline(19, 10, 26, dw[1])
    # Three riveted wrought-iron pump barrel hoops
    for hy in (13, 19, 24):
        c.hline(11, 19, hy, st[4])
        c.hline(11, 19, hy + 1, kr[2])
    # 3/4 Open circular pump head rim showing dark wet bore & iron spear rod (y=9..11)
    c.ellipse(15.0, 10.0, 4.2, 1.8, cd[5])
    c.ellipse(15.0, 10.0, 2.8, 1.0, tl[2])

    # Left-projecting cast-bronze discharge spout & gushing turquoise bilge water stream (x=6..11, y=16..23)
    c.rect(7, 16, 11, 18, ch[5])
    c.hline(7, 11, 16, yl[4])
    c.vline(6, 17, 19, ch[4])
    # Bilge water arc splashing into left bucket
    c.vline(6, 19, 23, tl[4])
    c.vline(7, 20, 23, tl[5])
    c.px(5, 22, wh[6])

    # Forged-iron clevis fulcrum bracket & long curved pump-brake lever handle (x=14..28, y=4..11)
    c.vline(18, 6, 10, st[4])
    c.vline(19, 6, 10, kr[2])
    # Vertical iron plunger rod descending into pump bore at x=15
    c.vline(15, 5, 10, st[5])
    # Curved iron pump handle lever extending right to turned wooden grip
    c.line(13, 5, 21, 6, st[5])
    c.line(13, 6, 21, 7, kr[2])
    c.line(21, 6, 26, 9, st[4])
    c.line(21, 7, 26, 10, kr[2])
    c.rect(26, 9, 28, 11, cd[5])

    c.shadow_under(4, 21, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(8, 16, yl[5])
    c.px_if_opaque(6, 20, wh[6])
    c.px_if_opaque(15, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-shp-cap (3x2 = 48x32, formClass B)
# Horizontal iron-ratcheted oak ship anchor windlass barrel wrapped with heavy anchor chain.
# ---------------------------------------------------------------------------
def make_shp_cap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]

    # Heavy deck bedplate beams under windlass standards (x=3..44, y=25..28)
    c.rect(4, 26, 12, 28, wd[2])
    c.hline(4, 12, 26, cd[4])
    c.rect(35, 26, 43, 28, wd[2])
    c.hline(35, 43, 26, cd[4])
    c.rect(21, 25, 26, 28, wd[2])

    # Removable oak handspike levers inserted into windlass sockets jutting diagonally upward (y=3..14)
    c.line(16, 14, 13, 3, cd[5])
    c.line(17, 14, 14, 3, wd[3])
    c.line(31, 14, 34, 4, cd[5])
    c.line(32, 14, 35, 4, wd[3])

    # Horizontal octagonal oak windlass barrel spanning between bitt standards (x=9..38, y=13..22)
    c.rect(10, 13, 37, 22, fw[3])
    c.hline(10, 37, 13, cd[5])
    c.hline(10, 37, 14, fw[4])
    c.hline(10, 37, 15, fw[4])
    c.hline(10, 37, 18, wd[3])
    c.hline(10, 37, 21, wd[2])
    c.hline(10, 37, 22, dw[1])
    # Square handspike mortise holes visible on windlass facets
    for hx in (11, 35):
        c.rect(hx, 16, hx + 1, 17, dw[0])
        c.rect(hx, 20, hx + 1, 20, dw[0])

    # Left half of drum wrapped tightly in forged wrought-iron anchor chain turns (x=13..20, y=12..23)
    for cx_ch in range(13, 21, 2):
        c.vline(cx_ch, 12, 23, kr[2])
        c.vline(cx_ch + 1, 13, 22, st[4])
        c.px(cx_ch + 1, 14, st[5])
        c.px(cx_ch, 18, kr[0])
    # Heavy anchor chain paying out forward onto deck floor (x=14..18, y=23..29)
    for cy_link in range(23, 29, 2):
        c.rect(15, cy_link, 17, cy_link + 1, kr[2])
        c.px(16, cy_link, st[5])

    # Right half of drum wrapped in thick braided hemp anchor cable (x=27..33, y=12..23)
    for rx_rp in range(27, 34, 2):
        c.vline(rx_rp, 12, 23, sw[4])
        c.vline(rx_rp + 1, 13, 22, sw[2])
        c.px(rx_rp, 14, sw[5])

    # Center toothed cast-iron ratchet gear wheel & Vertical Pawl Bitts post (x=22..25, y=11..28)
    c.rect(22, 11, 25, 24, kr[2])
    for ty in range(11, 25, 2):
        c.hline(22, 25, ty, st[4])
    # Center iron pawl engaging ratchet teeth from strong vertical pawl-bitt
    c.rect(22, 20, 25, 28, wd[3])
    c.vline(23, 17, 23, st[5])

    # Massive stepped oak Carrick-Bitt side standards on left & right (x=5..10 and x=37..42, y=8..27)
    for bx in (5, 37):
        c.rect(bx, 10, bx + 4, 27, wd[3])
        c.rect(bx + 1, 8, bx + 3, 10, cd[4])
        c.vline(bx, 10, 27, cd[4])
        c.vline(bx + 4, 10, 27, dw[1])
        # Bolted iron cheek plate bearing the drum axle
        c.rect(bx + 1, 15, bx + 3, 20, st[3])
        c.px(bx + 2, 17, st[5])

    c.shadow_under(4, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(16, 25, st[6])
    c.px_if_opaque(23, 13, st[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-shp-flc (2x2 = 32x32, formClass B)
# Slender gleaming brass ship-rail swivel falconet gun mounted on forked iron stanchion post.
# ---------------------------------------------------------------------------
def make_shp_flc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    rd = R["red"]

    # Sturdy iron-hooped oak ship-rail stanchion mounting post at bottom-center (x=10..19, y=18..29)
    c.ellipse(14.5, 28.0, 5.5, 1.8, st[2])
    c.rect(11, 18, 18, 28, wd[3])
    c.vline(11, 18, 28, cd[4])
    c.vline(12, 18, 28, cd[3])
    c.vline(18, 18, 28, dw[1])
    c.hline(11, 18, 19, st[4])
    c.hline(11, 18, 24, st[3])

    # Stack of 3 cast-iron swivel shot balls beside pedestal base (x=20..24, y=26..28)
    for sx, sy in ((20, 28), (23, 28), (21, 26)):
        c.rect(sx, sy, sx + 1, sy + 1, kr[2])
        c.px(sx, sy, st[4])

    # Forged U-shaped wrought-iron swivel yoke fork pivoting in post socket (x=12..17, y=12..18)
    c.vline(14, 16, 18, st[4])
    c.vline(15, 16, 18, kr[2])
    c.line(12, 12, 14, 16, st[4])
    c.line(17, 12, 15, 16, kr[2])

    # Slender Polished Brass Falconet Barrel aimed 3/4 upper-left (muzzle at x=4,y=7 -> breech at x=21,y=14)
    for i in range(19):
        bx = 4 + i
        by = int(round(7.0 + i * 0.36))
        rad = 2 if i >= 12 else (2 if i <= 1 else 1)
        c.vline(bx, by - rad, by + rad, yl[4])
        c.px(bx, by - rad, yl[5])
        c.px(bx, by + rad, og[3])
        # Brass reinforce mouldings along barrel
        if i in (1, 7, 13, 18):
            c.vline(bx, by - rad - 1, by + rad + 1, ch[5])
            c.px(bx, by - rad - 1, yl[5])

    # Dark muzzle bore mouth at upper-left + cascabel button & wrought-iron aiming tiller handle at breech
    c.px(3, 7, yl[4])
    c.px(4, 7, kr[0])
    # Iron trunnion bolt locking barrel into swivel yoke
    c.rect(13, 11, 15, 12, st[5])
    # Brass cascabel & curving iron aiming monkey-tail handle (x=22..28, y=14..19)
    c.rect(22, 13, 23, 15, yl[4])
    c.line(23, 15, 27, 18, kr[2])
    c.line(23, 14, 27, 17, st[4])
    c.rect(27, 17, 28, 19, rd[3])  # Painted wooden grip ball

    c.shadow_under(9, 25, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming brass barrel glints
    c.px_if_opaque(6, 7, R["white"][6])
    c.px_if_opaque(11, 9, R["white"][6])
    c.px_if_opaque(17, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-shp-bkt (2x2 = 32x32, formClass B)
# Timber deck rack holding three crimson-painted leather fire buckets filled with sand and water.
# ---------------------------------------------------------------------------
def make_shp_bkt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    sw = R["straw"]
    wh = R["white"]

    # Sturdy 3/4 teak deck fire-station rack (x=3..28, y=6..28)
    # Lower slatted wooden drip tray & feet (y=24..28)
    c.poly([(5, 24), (26, 24), (28, 26), (3, 26)], cd[3])
    c.rect(3, 26, 28, 27, wd[3])
    c.rect(4, 27, 6, 29, wd[2])
    c.rect(25, 27, 27, 29, wd[2])
    # Side teak uprights & upper horizontal hook rail (y=6..26)
    c.rect(4, 6, 5, 26, wd[3])
    c.vline(4, 6, 26, cd[4])
    c.rect(26, 6, 27, 26, wd[2])
    c.rect(3, 6, 28, 8, wd[3])
    c.hline(3, 28, 6, cd[5])

    # Three hanging crimson-painted leather naval fire buckets (x=6..11, x=13..18, x=20..25)
    bucket_specs = [
        (6, False),   # Left: dry golden fire-sand
        (13, True),   # Center: cool ship firefighting water
        (20, False),  # Right: dry golden fire-sand
    ]
    for bx0, is_water in bucket_specs:
        cx_b = bx0 + 2.5
        # Forged iron rack hook & arched hemp rope bail handle
        c.px(int(cx_b), 8, st[5])
        c.vline(bx0 + 1, 9, 12, sw[4])
        c.vline(bx0 + 4, 9, 12, sw[3])
        # Tapered stitched crimson leather bucket body (y=13..23)
        for y in range(13, 24):
            inset = 1 if y >= 21 else 0
            for x in range(bx0 + inset, bx0 + 5 - inset + 1):
                col_b = rd[4] if x == bx0 + inset else (rd[3] if x <= bx0 + 3 else rd[1])
                c.px(x, y, col_b)
        # Painted golden royal crown/band stripe across leather belly (y=18)
        c.hline(bx0, bx0 + 5, 18, yl[4])
        c.px(bx0 + 5, 18, R["orange"][3])
        # 3/4 Oval bucket rim & sand/water fill at top (y=12..14)
        c.hline(bx0, bx0 + 5, 12, dw[2])
        if is_water:
            c.hline(bx0 + 1, bx0 + 4, 13, tl[4])
            c.px(bx0 + 2, 13, tl[5])
        else:
            c.hline(bx0 + 1, bx0 + 4, 13, yl[4])
            c.px(bx0 + 2, 12, yl[5])

    c.shadow_under(4, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 13, wh[6])
    c.px_if_opaque(7, 18, yl[5])
    c.px_if_opaque(14, 18, yl[5])
    c.px_if_opaque(21, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-shp-cag (2x2 = 32x32, formClass B)
# Slatted wooden shipboard livestock coop crate stocked with hay, water bowl, and bright hens.
# ---------------------------------------------------------------------------
def make_shp_cag() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    tl = R["teal"]
    gn = R["green"]

    # 3/4 Slatted cedar coop top roof plane (x=4..27, y=7..13)
    c.poly([(6, 7), (25, 7), (27, 13), (4, 13)], cd[4])
    for sy in (8, 10, 12):
        c.hline(6, 25, sy, wd[2])
    c.hline(6, 25, 7, cd[5])
    # Hinged wooden top feed-hatch door & brass latch in center of coop roof
    c.rect(12, 8, 18, 12, cd[5])
    c.frame(12, 8, 18, 12, wd[3])
    c.px(15, 11, yl[4])
    # Fresh island fruit ration (cluster of bananas & tropical orange) resting on right coop top
    c.hline(21, 24, 9, yl[5])
    c.hline(22, 25, 10, yl[4])
    c.px(21, 9, gn[4])
    c.rect(19, 10, 20, 11, og[4])

    # Dark interior coop cavity + golden hay bedding floor (x=5..26, y=14..26)
    c.rect(5, 14, 26, 26, dw[1])
    c.rect(5, 23, 26, 26, sw[3])
    for hx in range(6, 26, 3):
        c.px(hx, 23, yl[4])
        c.px(hx + 1, 24, yl[5])

    # Two plump lively hens clearly visible inside coop before front dowel bars are drawn:
    # 1) Plump snow-white laying hen on left facing right (x=7..13, y=16..23)
    c.ellipse(9.8, 20.5, 3.0, 2.2, wh[5])
    c.ellipse(11.5, 18.2, 1.6, 1.6, wh[6])
    c.hline(11, 12, 16, rd[4])  # Bright crimson comb
    c.px(13, 18, yl[5])         # Yellow beak
    c.px(12, 18, ink)           # Eye
    # 2) Plump warm russet-island hen on right facing left (x=18..24, y=16..23)
    c.ellipse(21.2, 20.5, 3.0, 2.2, og[3])
    c.ellipse(19.5, 18.2, 1.6, 1.6, og[4])
    c.hline(19, 20, 16, rd[4])  # Bright crimson comb
    c.px(18, 18, yl[5])         # Beak
    c.px(19, 18, ink)
    # Glazed turquoise ceramic water dish in front-center of coop floor (x=14..17, y=22..24)
    c.rect(14, 22, 17, 24, tl[3])
    c.hline(14, 17, 22, tl[5])

    # Coop outer corner posts, bottom skid frame & open-spaced vertical wooden cage bars (y=13..28)
    c.rect(4, 13, 5, 28, wd[3])
    c.vline(4, 13, 28, cd[4])
    c.rect(26, 13, 27, 28, wd[2])
    c.hline(4, 27, 13, cd[5])
    c.rect(4, 26, 27, 27, wd[3])
    c.hline(4, 27, 26, cd[4])
    # Spaced vertical dowel bars (every 4px so hens & combs remain crisp and unmistakable!)
    for bx in (9, 13, 18, 22):
        c.vline(bx, 14, 25, cd[4])
    # Wisps of golden straw poking out onto bottom rail
    c.px(8, 26, yl[4])
    c.px(20, 26, yl[4])

    c.shadow_under(4, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-shp-blg (3x2 = 48x32, formClass B)
# Tarpaulin-lashed mound of dry ship provisions and spice casks secured with crisscrossed deck ropes.
# ---------------------------------------------------------------------------
def make_shp_blg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    ms = R["moss"]
    tl = R["tile"]
    sw = R["straw"]
    st = R["steel"]
    rd = R["red"]

    # Heavy timber deck dunnage skid base with iron tie-down rings (x=4..43, y=25..28)
    c.rect(4, 26, 43, 28, wd[3])
    c.hline(4, 43, 26, cd[4])
    for kx in (6, 18, 29, 40):
        c.rect(kx, 27, kx + 2, 29, dw[1])

    # Provision crate corner (left) & oak spice cask end (right) peeking from beneath canvas skirt
    c.rect(6, 19, 13, 25, cd[3])
    c.vline(6, 19, 25, cd[4])
    c.hline(6, 13, 22, wd[2])
    c.ellipse(38.5, 22.0, 4.0, 3.5, wd[3])
    c.ellipse(38.5, 22.0, 2.8, 2.4, cd[4])
    c.vline(35, 19, 25, st[3])

    # Sculpted 3/4 Waterproof Oiled-Canvas Tarpaulin draped over stacked crates & barrels (x=5..42, y=5..25)
    # Main canvas silhouette (tall provision chest hump on left x=8..26, rounded cask hump on right x=25..41)
    c.poly([(10, 5), (26, 5), (38, 9), (42, 18), (41, 24), (29, 25), (14, 25), (5, 22), (7, 11)], ms[2])
    # Sunlit top-left 3/4 canvas planes
    c.poly([(10, 5), (25, 5), (27, 12), (8, 12)], ms[4])
    c.hline(11, 24, 5, ms[5])
    c.poly([(26, 7), (37, 9), (39, 15), (27, 14)], ms[3])
    # Shaded right & lower canvas folds + brass grommet eyelets along lower hem
    c.poly([(33, 14), (42, 18), (41, 24), (31, 25)], ms[1])
    c.line(18, 12, 15, 24, ms[1])
    c.line(27, 11, 29, 24, ms[1])
    c.line(26, 12, 28, 24, ms[3])

    # Crisscrossing taut hemp cargo-netting & deck lashing ropes biting over tarp ridges
    ropes = [
        ((11, 5), (14, 13), (12, 26)),
        ((21, 5), (24, 13), (22, 26)),
        ((32, 8), (35, 15), (33, 26)),
        ((7, 14), (24, 16), (41, 15)),
        ((6, 20), (24, 21), (41, 20)),
    ]
    for (x0, y0), (x1, y1), (x2, y2) in ropes:
        c.line(x0, y0, x1, y1, sw[4])
        c.line(x1, y1, x2, y2, sw[3])
    # Brass grommets & forged iron deck tie-down rings along bottom hem
    for gx in (12, 22, 33):
        c.px(gx, 24, R["yellow"][4])
        c.px(gx, 26, st[5])
    # Red wax-sealed shipping tag tied to center rope intersection + coiled rope tail on front skid
    c.rect(23, 17, 24, 19, rd[3])
    c.ellipse(9, 26, 2.2, 1.2, sw[4])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(14, 6, ms[5])
    c.px_if_opaque(23, 17, rd[4])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-shp-rng (1x2 = 16x32, formClass A, hang=True)
# Classic painted cream-and-crimson maritime canvas life-ring buoy knotted with grab ropes.
# ---------------------------------------------------------------------------
def make_shp_rng() -> Canvas:
    c = Canvas(1, 2)  # 16x32, hang: true (wall-mounted bulkhead prop, NO floor drop-shadow)
    ink = R["ink"][0]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    sw = R["straw"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]

    # Top teak bulkhead mounting cleat & forged iron hook (x=6..9, y=2..6)
    c.rect(6, 2, 9, 5, wd[3])
    c.hline(6, 9, 2, cd[4])
    c.vline(7, 3, 6, st[4])
    c.px(8, 3, st[5])

    # Lower wall peg & coiled hemp rescue heaving-line hank hanging beneath ring (x=4..11, y=20..28)
    c.ellipse(7.5, 24.5, 3.2, 4.0, sw[3])
    c.ellipse(7.5, 24.5, 2.0, 2.8, sw[4])
    c.rect(7, 23, 8, 26, wd[2])  # Hollow center of rope coil against dark wood mount

    # Classic Circular Canvas Life-Ring Buoy (cx=7.5, cy=13.5, r_outer=5.8, r_inner=2.3)
    cx_r, cy_r = 7.5, 13.5
    for y in range(7, 21):
        for x in range(1, 15):
            dx = x - cx_r
            dy = y - cy_r
            dist = math.hypot(dx, dy)
            if 2.3 <= dist <= 5.8:
                # 4 Crimson quarter bands at N, S, E, W; white/cream canvas on the 4 diagonal arcs
                is_red_band = (abs(dx) <= 1.6) or (abs(dy) <= 1.6)
                top_left_lit = (dx + dy) < -0.5
                bot_right_shd = (dx + dy) > 2.5
                if is_red_band:
                    col = rd[4] if top_left_lit else (rd[2] if bot_right_shd else rd[3])
                else:
                    col = wh[6] if top_left_lit else (cr[3] if bot_right_shd else cr[5])
                c.px(x, y, col)
            elif dist < 2.3:
                # Keep hollow torus center transparent!
                c.px(x, y, None)

    # Outer knotted hemp grab-line beckets looped around the 4 canvas quadrants
    for gx, gy in ((2, 9), (13, 9), (2, 18), (13, 18)):
        c.px(gx, gy, sw[4])

    c.outline_silhouette(ink)

    # Post-outline crisp canvas & iron hook glint
    c.px_if_opaque(4, 10, wh[6])
    c.px_if_opaque(7, 8, rd[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-shp-grd (3x2 = 48x32, formClass B, decal=True)
# Flat interlocking varnished-oak ship deck drainage duckboard floor grating.
# ---------------------------------------------------------------------------
def make_shp_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal: true (flat walkable ship hatch/deck grating, low-contrast wood, NO black ink halo!)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]

    # Chamfered outer varnished-oak perimeter frame (x=2..45, y=3..28)
    c.rect(3, 3, 44, 28, wd[2])
    c.rect(2, 4, 45, 27, wd[2])
    # Top & left sunlit varnished oak bevels; bottom & right subtle deck contact bevel
    c.hline(3, 44, 3, fw[4])
    c.hline(3, 44, 4, fw[3])
    c.vline(2, 4, 27, fw[3])
    c.vline(3, 4, 27, fw[2])
    c.hline(3, 44, 28, dw[2])
    c.vline(45, 4, 27, dw[2])

    # Four interlocking Naval Lattice Grating Quadrants inside frame:
    # Quadrants: Left (x=5..22), Right (x=25..42) x Top (y=6..14), Bottom (y=17..25)
    for qx0, qx1 in ((5, 22), (25, 42)):
        for qy0, qy1 in ((6, 14), (17, 25)):
            # Base dark bilge drainage cavity under grating slots
            c.rect(qx0, qy0, qx1, qy1, dw[1])
            # Interlocking horizontal oak ledges (2px wide every 3px)
            for gy in range(qy0, qy1 + 1):
                if (gy - qy0) % 3 != 1:
                    c.hline(qx0, qx1, gy, fw[3] if (gy - qy0) % 3 == 0 else fw[2])
            # Interlocking vertical oak battens (1px wide every 3px) + 1px inner slot bevel
            for gx in range(qx0, qx1 + 1):
                if (gx - qx0) % 3 == 0:
                    c.vline(gx, qy0, qy1, fw[3])
                elif (gx - qx0) % 3 == 1:
                    for gy in range(qy0, qy1 + 1):
                        if (gy - qy0) % 3 == 1:
                            # Tiny 3/4 inner oak thickness inside square drainage hole
                            c.px(gx, gy, wd[1])

    # Central cruciform oak muntin cross-stiles dividing the 4 quadrants
    c.rect(23, 4, 24, 27, fw[3])
    c.vline(23, 4, 27, fw[4])
    c.rect(3, 15, 44, 16, fw[3])
    c.hline(3, 44, 15, fw[4])

    # Flush-inlaid tarnished brass corner & center mortise plates (classic Admiralty ship grating detail)
    for bx, by in ((3, 4), (43, 4), (3, 26), (43, 26), (23, 15)):
        c.rect(bx, by, bx + 1, by + 1, ch[5])
        c.px(bx, by, yl[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-shp-lng", 4, 2, "Class B", make_shp_lng),
    ("pi-w03-shp-dav", 3, 3, "Class B", make_shp_dav),
    ("pi-w03-shp-pum", 2, 2, "Class B", make_shp_pum),
    ("pi-w03-shp-cap", 3, 2, "Class B", make_shp_cap),
    ("pi-w03-shp-flc", 2, 2, "Class B", make_shp_flc),
    ("pi-w03-shp-bkt", 2, 2, "Class B", make_shp_bkt),
    ("pi-w03-shp-cag", 2, 2, "Class B", make_shp_cag),
    ("pi-w03-shp-blg", 3, 2, "Class B", make_shp_blg),
    ("pi-w03-shp-rng", 1, 2, "Class A (hang)", make_shp_rng),
    ("pi-w03-shp-grd", 3, 2, "Class B (decal)", make_shp_grd),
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b07 Ship Longboat, Davits, Windlass, Falconet & Deck Gear (4x QA | pirate-isles.json)",
        fill=(235, 240, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(68, 86, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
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
        draw.rectangle(list(box4), outline=(104, 126, 150, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(108, 132, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 184, 204, 255))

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

    verify_against_catalog("pi03_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
