#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE04 batch de04_b04.

Slug: de04_oasis_nomad_dunes / Batch: de04_b04
Title: 사막 관개 물레방아·샤두프·우물·모래 돛단배·바람탑 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view with warm sunlit top-left lighting.
Draws bright water sparkles & brass glints AFTER outlining.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "de04_b04"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline(self, col: RGBA) -> None:
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                if (
                    (x > 0 and orig[y, x - 1])
                    or (x + 1 < self.w and orig[y, x + 1])
                    or (y > 0 and orig[y - 1, x])
                    or (y + 1 < self.h and orig[y + 1, x])
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.07 * math.sin(ang * 12.0) + 0.04 * math.cos(ang * 7.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.78 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


# ---------------------------------------------------------------------------
# 10 Desert Irrigation, Waterwheel, Windcatcher & Sand-Skiff Objects (de04_b04)
# ---------------------------------------------------------------------------
def make_eng_nor() -> Canvas:
    """de-w04-eng-nor (4x4 = 64x64): Tall spoked ancient cedar desert irrigation waterwheel (noria)."""
    c = Canvas(4, 4)
    ced = R["cedar"]
    wod = R["wood"]
    crm = R["cream"]
    sol = R["soil"]
    tel = R["teal"]
    gls = R["glass"]
    brick = R["brick"]
    stl = R["steel"]
    wht = R["white"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 32.0, 58.0, 26.0, 4.2)

    # Lower sandstone millrace irrigation channel brimming with turquoise water (y=48..58)
    c.rect(6, 47, 57, 57, ced[3])
    c.hline(6, 57, 47, crm[4])
    c.rect(8, 49, 55, 55, tel[2])
    c.rect(9, 50, 54, 54, tel[3])
    c.hline(6, 57, 56, ced[4])
    c.hline(6, 57, 57, sol[2])

    # Elevated left sandstone aqueduct chute catching lifted water (x=4..22, y=14..32)
    c.rect(5, 19, 13, 48, ced[3])  # stone support pier
    c.vline(5, 19, 48, crm[4])
    c.vline(13, 19, 48, sol[2])
    for my in range(23, 47, 5):
        c.hline(5, 13, my, sol[2])
    # Upper wooden/stone water flume trough (x=3..24, y=15..20)
    c.rect(3, 15, 24, 20, ced[4])
    c.hline(3, 24, 15, crm[5])
    c.rect(4, 16, 23, 18, tel[3])
    c.hline(3, 24, 20, wod[2])

    # Far-side cedar wheel rim & spokes (offset +4px right, -2px up for 3/4 thickness!)
    cx_b, cy_b = 38.0, 28.0
    rx_w, ry_w = 17.5, 21.0
    for i in range(12):
        ang = math.radians(i * 30.0)
        c.line(
            int(cx_b),
            int(cy_b),
            int(round(cx_b + math.cos(ang) * (rx_w - 1))),
            int(round(cy_b + math.sin(ang) * (ry_w - 1))),
            wod[2],
        )
    for y in range(int(cy_b - ry_w - 1), int(cy_b + ry_w + 2)):
        for x in range(int(cx_b - rx_w - 1), int(cx_b + rx_w + 2)):
            d = math.hypot((x - cx_b) / rx_w, (y - cy_b) / ry_w)
            if 0.84 <= d <= 1.0:
                c.px(x, y, wod[2])

    # Transverse paddles & lashed clay water-pots bridging back & front wheel rims
    cx_f, cy_f = 34.0, 30.0
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        xf = int(round(cx_f + math.cos(ang) * (rx_w - 1.2)))
        yf = int(round(cy_f + math.sin(ang) * (ry_w - 1.2)))
        xb = int(round(cx_b + math.cos(ang) * (rx_w - 1.2)))
        yb = int(round(cy_b + math.sin(ang) * (ry_w - 1.2)))
        c.line(xf, yf, xb, yb, wod[3])
        # Terracotta clay irrigation pot lashed around the rim
        px_m, py_m = (xf + xb) // 2, (yf + yb) // 2
        c.rect(px_m - 1, py_m - 1, px_m + 1, py_m + 1, brick[4] if px_m < 36 else brick[2])
        if py_m < 26 and px_m < 35:
            c.px(px_m, py_m - 1, tel[4])  # full pot brimming with turquoise water

    # Near-side spoked ancient cedar wheel (cx=34, cy=30)
    for i in range(12):
        ang = math.radians(i * 30.0)
        c.line(
            int(cx_f),
            int(cy_f),
            int(round(cx_f + math.cos(ang) * (rx_w - 1))),
            int(round(cy_f + math.sin(ang) * (ry_w - 1))),
            ced[4],
        )
    for y in range(int(cy_f - ry_w - 1), int(cy_f + ry_w + 2)):
        for x in range(int(cx_f - rx_w - 1), int(cx_f + rx_w + 2)):
            d = math.hypot((x - cx_f) / rx_w, (y - cy_f) / ry_w)
            if 0.83 <= d <= 1.0:
                col = ced[5] if (x - cx_f) + (y - cy_f) < 0 else ced[3]
                c.px(x, y, col)

    # Heavy iron-banded axle hub & foreground A-frame timber/stone bearing post (x=28..39, y=28..57)
    c.ellipse(cx_f, cy_f, 3.4, 3.4, stl[2])
    c.ellipse(cx_f, cy_f, 2.0, 2.0, ced[5])
    c.line(33, 31, 26, 56, ced[4])
    c.line(34, 31, 27, 56, wod[2])
    c.line(35, 31, 41, 56, ced[3])
    c.line(36, 31, 42, 56, wod[2])
    c.hline(29, 39, 43, ced[4])

    c.outline(ink[0])

    # Cascading turquoise water pouring from top clay pots into trough + channel sparkles (AFTER outline)
    for wy in range(13, 18):
        c.px(22, wy, tel[4] if wy % 2 == 0 else gls[6])
        c.px(23, wy + 1, tel[5])
    c.vline(19, 22, 29, gls[5])
    c.hline(12, 18, 52, gls[6])
    c.hline(36, 44, 53, tel[5])
    c.px(22, 17, wht[6])
    c.px(32, 51, wht[6])
    return c


def make_eng_shd() -> Canvas:
    """de-w04-eng-shd (3x4 = 48x64): Counterweighted desert shaduf beam lifting dripping leather bucket."""
    c = Canvas(3, 4)
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    crm = R["cream"]
    sol = R["soil"]
    stn = R["stone"]
    strw = R["straw"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 26.0, 57.5, 19.0, 4.0)

    # Left oasis irrigation ditch lined with warm sandstone blocks (x=3..22, y=47..58)
    c.polygon([(3, 48), (20, 47), (23, 58), (4, 58)], ced[3])
    c.hline(4, 19, 48, crm[4])
    c.polygon([(5, 50), (19, 49), (21, 56), (6, 56)], tel[2])
    c.polygon([(6, 51), (18, 50), (19, 55), (7, 55)], tel[3])

    # Sandstone plinth & twin mudbrick/timber vertical shaduf fulcrum pillars (x=25..36, y=22..56)
    c.rect(24, 51, 38, 56, ced[3])
    c.hline(24, 38, 51, crm[4])
    # Far pillar (x=33..35)
    c.rect(33, 22, 35, 51, ced[2])
    c.vline(33, 22, 51, ced[4])
    # Cross-axle beam bridging the twin forked tops (y=24..25)
    c.hline(26, 36, 24, wod[3])
    c.hline(26, 36, 25, wod[2])

    # Long counterweighted cedar lever boom tilted up-left from (43, 35) through pivot (30, 24) to tip (10, 9)
    c.line(43, 35, 10, 9, ced[5])
    c.line(43, 36, 10, 10, ced[3])
    c.line(42, 37, 11, 11, wod[2])

    # Heavy dried-mud & stone counterweight ball lashed onto lower-right boom butt (cx=40.5, cy=35.5)
    c.ellipse(40.5, 35.5, 4.4, 3.8, sol[2])
    c.ellipse(39.8, 34.8, 3.2, 2.6, stn[3])
    c.line(38, 33, 42, 38, strw[4])
    c.line(39, 32, 43, 37, strw[3])

    # Near pillar drawn in front of pivot for true 3/4 depth (x=26..29, y=23..52)
    c.rect(26, 23, 29, 52, ced[4])
    c.vline(26, 23, 52, crm[4])
    c.vline(29, 23, 52, sol[2])
    c.rect(26, 24, 30, 26, strw[4])  # rope lashing at fulcrum

    # Vertical dip-rope / slender pole hanging from boom tip (11, 10) down to leather bucket at y=36..44
    c.vline(11, 11, 36, strw[4])
    c.px(10, 10, strw[5])
    # Bulging stitched dark-leather shaduf bucket brimming with turquoise oasis water
    c.line(11, 35, 8, 38, strw[3])
    c.line(11, 35, 14, 38, strw[3])
    c.polygon([(8, 38), (14, 38), (13, 44), (9, 44)], cha[3])
    c.polygon([(8, 38), (11, 38), (11, 44), (9, 44)], cha[5])
    c.hline(9, 13, 38, tel[4])

    c.outline(ink[0])

    # Dripping turquoise water droplets & channel sparkles drawn AFTER outlining
    c.px(11, 46, tel[5])
    c.px(11, 48, gls[6])
    c.px(10, 52, wht[6])
    c.hline(12, 16, 53, tel[5])
    return c


def make_eng_wel() -> Canvas:
    """de-w04-eng-wel (3x3 = 48x48): Circular carved sandstone oasis well with tiled dome arch & windlass."""
    c = Canvas(3, 3)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    wod = R["wood"]
    strw = R["straw"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    yel = R["yellow"]
    org = R["orange"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 42.5, 18.5, 4.0)

    # Circular carved sandstone well cylinder base (cx=24, y=29..42)
    for y in range(32, 43):
        hw = 14 if y < 41 else 13
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            y_curve = 39 + int(round(3.0 * math.cos((dx / 14.0) * (math.pi * 0.5))))
            if y > y_curve:
                continue
            brick_seam = (y % 3 == 0) or ((x + (y // 3) * 3) % 6 == 0)
            if brick_seam:
                col = sol[2]
            elif dx < -4:
                col = crm[4]
            elif dx < 5:
                col = ced[4]
            else:
                col = ced[2]
            c.px(x, y, col)

    # 3/4 oval top stone curb & cool deep oasis well water inside
    c.ellipse(24.0, 32.0, 14.2, 4.6, crm[4])
    c.ellipse(24.0, 32.3, 13.4, 4.0, ced[5])
    c.ellipse(24.0, 32.5, 10.5, 2.8, sol[1])
    c.ellipse(24.0, 33.0, 9.5, 2.1, blu[2])
    c.ellipse(23.5, 33.2, 6.8, 1.4, tel[3])

    # Twin carved sandstone pillars supporting dome canopy (x=11..13 & x=35..37, y=17..33)
    for px0, lit_c, shd_c in [(11, crm[5], ced[3]), (35, ced[4], sol[2])]:
        c.rect(px0, 17, px0 + 2, 32, ced[4])
        c.vline(px0, 17, 32, lit_c)
        c.vline(px0 + 2, 17, 32, shd_c)

    # Wooden rope windlass drum, iron crank handle, and suspended bucket (y=22..31)
    c.hline(14, 34, 23, wod[3])
    c.hline(14, 34, 24, wod[2])
    # Coiled hemp rope drum in middle (x=20..27)
    c.rect(20, 22, 27, 25, strw[4])
    c.hline(20, 27, 25, strw[2])
    # Iron hand crank on right pillar (x=38..40)
    c.hline(38, 39, 23, R["steel"][3])
    c.vline(39, 23, 26, R["steel"][3])
    c.px(40, 26, wod[4])
    # Hanging rope & small wooden brass-banded water bucket above water
    c.vline(24, 26, 28, strw[4])
    c.rect(22, 28, 26, 31, ced[3])
    c.hline(22, 26, 29, yel[4])

    # Glazed turquoise-tile Persian/Oasis dome arch crowning the pillars (y=6..17)
    c.rect(9, 15, 39, 17, ced[4])
    c.hline(9, 39, 15, crm[5])
    for y in range(6, 15):
        t = (y - 6) / 8.0
        hw = int(round(2.5 + 11.5 * math.sin(t * math.pi * 0.55)))
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            tile_chk = (x + y) % 3 == 0
            if dx < -3:
                col = gls[5] if tile_chk else tel[4]
            elif dx < 4:
                col = tel[3] if not tile_chk else tel[4]
            else:
                col = tel[1] if not tile_chk else tel[2]
            c.px(x, y, col)
    # Brass dome finial spire (y=3..6)
    c.vline(24, 3, 5, yel[4])
    c.px(24, 4, org[4])

    c.outline(ink[0])
    # Specular dome tile & water glints AFTER outlining
    c.px(19, 9, gls[6])
    c.px(20, 8, gls[6])
    c.px(24, 3, crm[6])
    c.hline(22, 25, 33, tel[5])
    return c


def make_eng_skf() -> Canvas:
    """de-w04-eng-skf (5x4 = 80x64): Sleek curved cedar-and-brass desert sand-skiff with cream lateen sail."""
    c = Canvas(5, 4)
    ced = R["cedar"]
    wod = R["wood"]
    fwod = R["floorwood"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    strw = R["straw"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 41.0, 56.5, 31.0, 4.5)

    # Far-side sand-sled runner ski peeking behind hull (y=50..53)
    c.hline(17, 62, 51, stl[3])
    c.line(12, 48, 17, 51, stl[4])

    # Near-side curved iron-shod cedar sand-runner ski & brass outrigger struts (y=48..56)
    c.hline(16, 65, 54, ced[4])
    c.hline(15, 66, 55, stl[4])
    # Upturned curved ski tip at bow (x=9..16, y=49..55)
    c.line(9, 49, 15, 55, stl[5])
    c.line(10, 49, 16, 54, ced[5])
    for sx in (23, 41, 58):
        c.line(sx, 47, sx - 1, 54, yel[3])
        c.line(sx + 1, 47, sx, 54, org[2])

    # Sleek curved cedar-and-brass sand-skiff hull (x=10..71, y=34..48)
    # First: visible 3/4 planked inner deck & cockpit coaming (y=36..42)
    c.polygon([(14, 39), (36, 36), (68, 37), (65, 42), (18, 42)], fwod[4])
    for dx_plank in range(20, 64, 6):
        c.line(dx_plank, 37, dx_plank - 2, 42, fwod[2])
    # Crimson pilot seat bolster & brass helm tiller at stern (x=57..68)
    c.rect(56, 37, 62, 40, red[3])
    c.line(68, 32, 62, 38, yel[4])

    # Hull outer cedar strakes + gleaming brass rubbing strake
    for y in range(38, 49):
        t = (y - 38) / 10.0
        x_bow = int(round(11 + 8 * (t ** 1.3)))
        x_stn = int(round(70 - 6 * (t ** 1.2)))
        for x in range(x_bow, x_stn + 1):
            if y == 38:
                col = yel[4] if x < 50 else org[3]  # brass gunwale trim
            elif y == 39:
                col = crm[5]
            elif y <= 43:
                col = ced[4] if x < 46 else ced[3]
            elif y == 44:
                col = yel[3]  # lower brass band
            else:
                col = wod[3] if x < 44 else wod[2]
            c.px(x, y, col)

    # Dramatic curved scimitar-like cedar & brass bowsprit/prow (x=7..15, y=30..40)
    c.polygon([(7, 30), (10, 30), (16, 39), (12, 40)], ced[5])
    c.line(7, 30, 12, 40, yel[4])
    c.px(7, 29, yel[5])

    # Sturdy raked cedar mainmast (x=38..39, y=13..41) + rigging stays
    c.vline(38, 13, 41, ced[4])
    c.vline(39, 13, 41, wod[2])
    c.line(38, 16, 65, 37, strw[3])

    # Broad billowing cream & crimson-striped triangular lateen sail!
    # Diagonal lateen yardarm runs from low bow-tack (14, 31) high up-right to peak (66, 5)
    # Curved foot & leech billow outward with desert wind to (56, 32)
    p_tack = (14.0, 31.0)
    p_peak = (66.0, 5.0)
    # Scanfill curved billowing lateen sail interior
    for y in range(6, 34):
        for x in range(14, 67):
            # Above or on line from p_tack to p_peak? Yardarm upper bound:
            y_yard = 31.0 + (5.0 - 31.0) * ((x - 14.0) / 52.0)
            if y < y_yard - 0.3:
                continue
            # Curved billowing leech (right edge curving from (66, 5) through (61, 21) to clew (54, 32))
            t_v = (y - 5.0) / 27.0
            x_leech = 66.0 - 12.0 * (t_v ** 1.35) + 3.2 * math.sin(t_v * math.pi)
            if x > x_leech:
                continue
            # Curved arched foot (bottom edge arching from (14, 31) through (35, 28.5) to (54, 32))
            u_h = (x - 14.0) / 40.0
            y_foot = 31.0 + 1.0 * u_h - 3.2 * math.sin(min(1.0, max(0.0, u_h)) * math.pi)
            if y > y_foot:
                continue

            # Sunlit wind-belly shading + crimson desert nomad clan band + panel seams
            belly = math.sin(min(1.0, max(0.0, u_h)) * math.pi)
            is_stripe = 17 <= y <= 20
            seam = (x - y // 3) % 9 == 0
            if is_stripe:
                col = red[4] if (belly > 0.45 and x < 48) else (red[3] if x < 52 else red[2])
            elif seam:
                col = kin[3]
            elif belly > 0.55 and y < 25:
                col = crm[6]
            elif x < 48:
                col = crm[5]
            else:
                col = crm[3]
            c.px(x, y, col)

    # Golden sun/diamond clan emblem on upper cream sail + diagonal cedar lateen yardarm spar
    for dy in range(-2, 3):
        hw = 2 - abs(dy)
        c.hline(45 - hw, 45 + hw, 13 + dy, yel[4] if dy <= 0 else org[3])
    c.line(13, 31, 67, 5, ced[4])
    c.line(13, 32, 67, 6, wod[3])
    # Sheet ropes from clew & tack to hull
    c.line(54, 32, 62, 37, strw[4])
    c.line(14, 31, 13, 38, strw[4])

    c.outline(ink[0])
    # Gleaming brass prow & runner glints AFTER outlining
    c.px(8, 30, crm[6])
    c.px(11, 50, wht_col := R["white"][6])
    c.px(45, 12, wht_col)
    return c


def make_eng_fel() -> Canvas:
    """de-w04-eng-fel (5x3 = 80x48): Traditional wooden Nile felucca moored with furled cream sail & carpets."""
    c = Canvas(5, 3)
    ced = R["cedar"]
    wod = R["wood"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    strw = R["straw"]
    wht = R["white"]
    ink = R["ink"]

    # Oasis/Nile turquoise water mooring ripples beneath the hull (y=36..43)
    c.ellipse(42.0, 39.5, 31.0, 4.2, tel[1])
    c.ellipse(42.0, 39.0, 28.0, 3.2, tel[3])

    # Small wooden mooring bollard post on left bank (x=6..8, y=27..41)
    c.rect(6, 27, 8, 41, ced[3])
    c.vline(6, 27, 41, ced[5])
    c.hline(5, 9, 29, strw[4])  # coiled mooring hitch

    # Open 3/4 felucca interior deck carpeted with woven crimson, gold & teal rugs (x=16..68, y=27..34)
    c.polygon([(14, 30), (41, 27), (69, 29), (65, 34), (18, 34)], ced[5])
    c.polygon([(22, 29), (58, 29), (56, 33), (24, 33)], red[3])
    c.hline(25, 55, 30, yel[4])
    c.hline(28, 52, 31, tel[3])
    # Cushioned passenger bolsters at stern
    c.rect(56, 28, 62, 31, red[4])
    c.rect(50, 28, 54, 30, tel[4])

    # Graceful wooden felucca hull strakes (painted cream/teal upper sheer + warm cedar planking)
    for y in range(30, 40):
        t = (y - 30) / 9.0
        x_bow = int(round(12 + 7 * (t ** 1.3)))
        x_stn = int(round(70 - 5 * (t ** 1.2)))
        for x in range(x_bow, x_stn + 1):
            if y == 30:
                col = crm[5]
            elif y == 31:
                col = tel[3] if x < 52 else tel[2]
            elif y <= 35:
                col = ced[4] if x < 48 else ced[3]
            else:
                col = wod[3] if x < 46 else wod[2]
            c.px(x, y, col)

    # Upturned bow stempost (x=11..14, y=25..31) & curved stern rudder blade + tiller (x=69..74, y=26..39)
    c.polygon([(11, 25), (13, 25), (15, 31), (12, 31)], ced[5])
    c.polygon([(70, 30), (74, 32), (73, 39), (69, 38)], wod[3])
    c.line(72, 26, 65, 29, ced[4])
    # Slack mooring rope from bow to bollard post
    c.line(12, 28, 8, 30, strw[4])

    # Short sturdy forward-raked wooden felucca mast (x=34..35, y=10..32)
    c.vline(34, 10, 32, ced[4])
    c.vline(35, 10, 32, wod[2])

    # Long diagonal lateen yardarm ((14, 24) to (68, 5)) with neatly furled & tied cream canvas sail!
    steps = 56
    for s in range(steps + 1):
        t = s / steps
        px = int(round(14 + (68 - 14) * t))
        py = int(round(24 + (5 - 24) * t))
        # Wooden spar on top
        c.px(px, py, ced[4])
        c.px(px, py + 1, wod[2])
        # Furled roll of cream canvas hanging 2-3px under the spar, scalloped between rope gaskets
        tie = (s % 7 == 0)
        sag = 2 if not tie else 1
        for dy in range(2, 2 + sag + 1):
            col = strw[3] if tie else (crm[5] if dy == 2 else crm[3])
            c.px(px, py + dy, col)

    # Rigging halyards & stays
    c.line(34, 12, 16, 29, strw[3])
    c.line(35, 12, 56, 28, strw[3])

    c.outline(ink[0])
    # Waterline turquoise sparkles drawn AFTER outlining
    c.hline(19, 26, 40, tel[5])
    c.hline(48, 56, 40, gls[6])
    c.px(36, 41, wht[6])
    return c


def make_eng_wnd() -> Canvas:
    """de-w04-eng-wnd (3x5 = 48x80): Tall louvered warm-sandstone desert windcatcher tower (badgir)."""
    c = Canvas(3, 5)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    wod = R["wood"]
    rtil = R["rooftile"]
    tel = R["teal"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 73.5, 17.5, 4.2)

    # True 3/4 isometric-orthographic box tower:
    # Sunlit front-left face x=10..27, shaded right side face x=28..38, visible flat roof deck y=7..13!
    # 1. Flared lower sandstone plinth base (y=62..73)
    c.polygon([(8, 63), (27, 65), (27, 73), (8, 71)], ced[4])
    c.polygon([(28, 65), (40, 62), (40, 70), (28, 73)], ced[2])
    c.hline(8, 27, 63, crm[4])

    # 2. Main lower & mid adobe-sandstone tower shaft (y=17..64)
    for y in range(17, 65):
        # Slight upward architectural batter taper
        # Front-left sunlit face (x=10..27)
        for x in range(10, 28):
            seam = (y % 6 == 0) or ((x + (y // 6) * 4) % 8 == 0)
            col = ced[3] if seam else (crm[4] if x < 16 else ced[5])
            c.px(x, y, col)
        # Right shaded east face (x=28..38)
        for x in range(28, 39):
            y_skew = y - (x - 28) // 3
            seam = (y_skew % 6 == 0)
            col = sol[1] if seam else ced[2]
            c.px(x, y_skew, col)

    # Decorative glazed turquoise ceramic frieze band around mid-collar (y=43..45)
    for x in range(10, 28):
        c.px(x, 44, tel[4] if x % 2 == 0 else crm[5])
        c.px(x, 45, tel[2])
    for x in range(28, 39):
        ys = 44 - (x - 28) // 3
        c.px(x, ys, tel[2] if x % 2 == 0 else ced[3])
        c.px(x, ys + 1, tel[1])

    # Arched recessed maintenance alcove at base of front face (x=16..22, y=56..64)
    for y in range(57, 65):
        for x in range(16, 23):
            if y == 57 and (x == 16 or x == 22):
                continue
            c.px(x, y, sol[1] if x > 18 else ink[0])
    c.hline(17, 21, 56, crm[5])

    # 3. Deep vertical louvered wind-scoop vents in upper badgir head (y=20..41)
    # Three tall vertical wind-intake slots on sunlit front face (x=12..14, 17..19, 22..24)
    for vx in (12, 17, 22):
        c.rect(vx, 20, vx + 2, 40, ink[0])
        c.vline(vx + 2, 20, 40, sol[1])
        c.vline(vx - 1, 20, 40, crm[5])  # sunlit stone louver fin edge
        # Internal horizontal timber louver baffles
        for ly in (25, 30, 35):
            c.hline(vx, vx + 2, ly, ced[3])

    # Two tall vertical wind-intake slots on shaded right side face (x=30..31, 34..35)
    for vx, y_off in [(30, 0), (34, -1)]:
        c.rect(vx, 20 + y_off, vx + 1, 39 + y_off, ink[0])
        for ly in (25, 30, 35):
            c.hline(vx, vx + 1, ly + y_off, wod[2])

    # 4. Stepped carved sandstone cornice & visible 3/4 flat roof terrace cap (y=6..17)
    # Visible 3/4 top roof plane!
    c.polygon([(8, 12), (21, 6), (40, 9), (27, 15)], crm[4])
    c.polygon([(11, 12), (21, 8), (36, 10), (26, 14)], ced[4])
    # Front-left & right cornice fascia bands + crenelated corner merlons
    c.polygon([(8, 12), (27, 15), (27, 18), (8, 15)], rtil[5])
    c.polygon([(28, 15), (40, 9), (40, 12), (28, 18)], ced[2])
    c.hline(8, 27, 12, crm[5])

    # 5. Protruding desert cedar scaffold/tie timber beams jutting from shaft walls
    for bx, by in [(7, 23), (7, 48), (7, 58)]:
        c.hline(bx, bx + 3, by, wod[4])
        c.px(bx + 3, by + 1, sol[1])
    for bx, by in [(15, 24), (21, 24), (15, 49), (21, 49)]:
        c.rect(bx, by, bx + 1, by + 1, wod[3])
        c.px(bx + 1, by + 2, sol[1])
    for bx, by in [(39, 21), (39, 46), (39, 56)]:
        c.hline(bx, bx + 2, by, wod[2])

    c.outline(ink[0])
    return c


def make_eng_aqd() -> Canvas:
    """de-w04-eng-aqd (4x3 = 64x48): Weathered sandstone oasis irrigation aqueduct carrying turquoise stream."""
    c = Canvas(4, 3)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    fol = R["foliage"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 32.0, 41.5, 27.5, 3.8)

    # 1. Top 3/4 aqueduct water channel: back sandstone parapet + gleaming turquoise stream + front parapet
    # Back parapet top plane (y=10..12)
    c.rect(4, 10, 59, 12, crm[4])
    c.hline(4, 59, 12, ced[3])
    # Flowing open turquoise oasis water channel (y=13..16)
    c.rect(4, 13, 59, 16, tel[3])
    c.hline(4, 59, 13, tel[2])
    c.hline(4, 59, 15, tel[4])
    # Front sandstone parapet top rim & molded cornice (y=17..20)
    c.hline(4, 59, 17, crm[5])
    c.rect(4, 18, 59, 20, ced[4])
    c.hline(4, 59, 20, sol[2])

    # 2. Coursed weathered sandstone arcade face with 3 piers & twin arches (y=21..40)
    for y in range(21, 41):
        for x in range(5, 59):
            # Check if inside either semicircular arch cutout (centers x=21 and x=42, springline y=30, r=6)
            in_arch = False
            in_barrel = False
            for acx in (21.5, 42.5):
                dx = x - acx
                if abs(dx) <= 6.2:
                    if y >= 30:
                        in_arch = True
                        # 3px 3/4 inner stone pier thickness visible on left side of arch opening!
                        if dx < -3.2:
                            in_barrel = True
                    else:
                        if math.hypot(dx / 6.2, (y - 30.0) / 6.5) <= 1.0:
                            in_arch = True
                            if dx < -2.8 or (y < 26):
                                in_barrel = True
            if in_arch:
                if in_barrel:
                    c.px(x, y, sol[1] if y % 3 == 0 else ced[2])
                continue

            # Coursed sandstone ashlar blocks
            seam = (y % 4 == 0) or ((x + (y // 4) * 5) % 9 == 0)
            if seam:
                col = sol[2]
            elif x > 54:
                col = ced[2]  # 3/4 right end-face shading
            elif (x + y) % 7 == 0:
                col = crm[4]
            else:
                col = ced[4]
            c.px(x, y, col)

    # Stepped pier plinth feet & lush oasis moss tufts at pier bases (y=39..41)
    for px0, px1 in [(4, 15), (28, 36), (49, 59)]:
        c.rect(px0, 39, px1, 41, ced[3])
        c.hline(px0, px1, 39, crm[4])
    for mx, my in [(14, 40), (15, 39), (28, 40), (36, 40), (49, 40)]:
        c.px(mx, my, fol[4])
        c.px(mx, my + 1, fol[2])

    c.outline(ink[0])

    # Gleaming turquoise water current & sparkles along top flume (AFTER outlining)
    c.hline(10, 18, 14, gls[6])
    c.hline(28, 37, 15, tel[5])
    c.hline(45, 53, 14, gls[6])
    c.px(14, 14, wht[6])
    c.px(48, 14, wht[6])
    return c


def make_eng_cst() -> Canvas:
    """de-w04-eng-cst (3x2 = 48x32): Stepped circular sandstone qanat cistern opening with deep blue water."""
    c = Canvas(3, 2)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    gls = R["glass"]
    brick = R["brick"]
    wht = R["white"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 25.0, 19.5, 5.5)

    # Outer 3/4 circular sandstone masonry collar (front vertical wall + flat stone curb top)
    for dy_wall in (3, 2, 1):
        c.ellipse(24.0, 16.5 + dy_wall, 18.5, 8.8, sol[2] if dy_wall == 3 else ced[3])
    for y in range(6, 27):
        for x in range(5, 44):
            dx = (x - 24.0) / 18.5
            dy = (y - 16.5) / 8.8
            d = math.hypot(dx, dy)
            if d <= 1.0:
                ang = math.atan2(dy, dx)
                joint = int((ang + math.pi) / (math.pi / 6.0) * 10) % 10 == 0
                if joint and d > 0.72:
                    c.px(x, y, sol[2])
                elif dx + dy < -0.25:
                    c.px(x, y, crm[5])
                else:
                    c.px(x, y, ced[4])

    # Concentric stepped subterranean qanat rings descending to deep cool blue water!
    # Step 1 inner stone ring
    c.ellipse(24.0, 16.8, 13.8, 6.2, sol[1])
    c.ellipse(24.0, 18.0, 13.4, 5.6, ced[2])
    # Step 2 lower wet stone ledge
    c.ellipse(24.0, 18.2, 10.5, 4.4, ink[1])
    # Carved stone access steps descending on left side of shaft (x=12..17, y=15..19)
    c.rect(12, 15, 16, 16, ced[4])
    c.rect(14, 17, 17, 18, ced[3])

    # Deep cool subterranean sapphire-blue & turquoise qanat water at bottom of shaft
    c.ellipse(24.5, 19.0, 9.2, 3.4, nav[2])
    c.ellipse(24.5, 19.3, 7.6, 2.7, blu[3])
    c.ellipse(25.0, 19.5, 5.2, 1.8, tel[3])

    # Small terracotta water amphora resting on front-right rim (x=37..42, y=18..25)
    c.ellipse(39.5, 22.5, 2.5, 2.8, brick[4])
    c.ellipse(40.2, 22.8, 1.6, 2.0, brick[2])
    c.hline(38, 41, 19, brick[5])

    c.outline(ink[0])
    # Subterranean water shimmer drawn AFTER outlining
    c.hline(23, 27, 19, gls[5])
    c.px(25, 19, wht[6])
    return c


def make_eng_mil() -> Canvas:
    """de-w04-eng-mil (3x2 = 48x32): Heavy circular sandstone desert grain millstone with wooden turning boom."""
    c = Canvas(3, 2)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    stn = R["stone"]
    wod = R["wood"]
    yel = R["yellow"]
    strw = R["straw"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 22.0, 26.0, 17.5, 4.2)

    # Plump burlap grain sack leaning against left side of mill base (x=4..11, y=16..25)
    c.ellipse(7.5, 21.5, 3.6, 4.0, strw[3])
    c.ellipse(7.0, 20.8, 2.4, 2.8, strw[4])
    c.hline(6, 9, 17, ced[3])  # tied sack neck
    c.hline(6, 9, 16, yel[4])  # golden grain peeking

    # Circular coursed sandstone nether-millstone pedestal (cx=21, cy=19.5, rx=12.5, ry=5.8)
    for dy_w in range(5, 0, -1):
        for dx in range(-12, 13):
            x = 21 + dx
            y_rim = int(round(19.5 + dy_w + 5.4 * math.sqrt(max(0.0, 1.0 - (dx / 12.5) ** 2))))
            seam = (dy_w == 3) or ((x + dy_w * 3) % 6 == 0)
            col = sol[2] if seam else (ced[4] if dx < -2 else ced[2])
            c.hline(x, x, y_rim, col)
    c.ellipse(21.0, 19.5, 12.5, 5.6, crm[4])
    c.ellipse(21.0, 19.5, 10.8, 4.6, sol[2])
    # Golden milled flour collecting in the stone basin trough
    c.ellipse(21.0, 19.7, 9.8, 4.0, yel[4])
    c.ellipse(20.5, 19.5, 8.2, 3.2, crm[5])

    # Heavy upright carved stone edge-runner millwheel rolling on the bed (cx=20, cy=14, rx=3.2, ry=6.5)
    # 4px thick 3/4 stone cylinder!
    for off_x in range(4, -1, -1):
        col_side = stn[2] if off_x > 0 else stn[4]
        c.ellipse(18.0 + off_x, 14.5, 3.2, 6.2, col_side)
    c.ellipse(17.8, 13.8, 2.2, 4.5, stn[5])
    # Radial grinding grooves carved on stone wheel face
    for gy in (10, 13, 16, 19):
        c.hline(16, 19, gy, stn[2])

    # Central vertical wooden pivot post (x=21..22, y=7..19)
    c.rect(21, 7, 22, 19, wod[3])
    c.vline(21, 7, 19, ced[4])

    # Long weathered cedar turning boom pole piercing wheel hub & extending out right to x=44!
    c.line(13, 15, 44, 12, ced[5])
    c.line(13, 16, 44, 13, ced[3])
    c.line(14, 17, 43, 14, wod[2])
    # Rope lashing at central post & animal harness loop dangling at boom tip (x=42..44)
    c.rect(20, 13, 23, 16, strw[4])
    c.vline(42, 13, 17, strw[4])
    c.vline(44, 13, 17, strw[3])
    c.hline(42, 44, 18, strw[3])

    c.outline(ink[0])
    return c


def make_eng_brg() -> Canvas:
    """de-w04-eng-brg (4x2 = 64x32): Rustic lashed palm-log footbridge spanning an oasis irrigation ditch."""
    c = Canvas(4, 2)
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    crm = R["cream"]
    sol = R["soil"]
    fol = R["foliage"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    ink = R["ink"]

    # Oasis irrigation ditch slice flowing top-to-bottom underneath the bridge (x=20..43, y=3..29)
    for y in range(4, 29):
        skew = (28 - y) // 4
        x_l = 19 + skew
        x_r = 41 + skew
        # Sandy banks on either side of ditch
        c.hline(x_l - 3, x_l, y, ced[4])
        c.hline(x_r, x_r + 3, y, ced[3])
        c.px(x_l, y, sol[2])
        c.px(x_r, y, sol[1])
        # Sparkling turquoise irrigation stream
        for x in range(x_l + 1, x_r):
            d_mid = abs(x - (x_l + x_r) / 2.0) / ((x_r - x_l) / 2.0)
            c.px(x, y, tel[2] if d_mid > 0.65 else tel[3])

    # Stone/earth bridge abutments on left (x=5..15) and right (x=49..58) banks
    for ax0, ax1 in [(5, 14), (49, 58)]:
        c.ellipse((ax0 + ax1) / 2.0, 19.0, 5.5, 4.2, ced[3])
        c.hline(ax0 + 1, ax1 - 1, 16, crm[4])

    # Back rustic palm-stake & taut-rope handrail (y=5..14)
    for px in (11, 24, 39, 52):
        arch = int(round(2.2 * math.sin((px - 8) / 48.0 * math.pi)))
        c.vline(px, 6 - arch, 14 - arch, wod[3])
        c.vline(px + 1, 6 - arch, 14 - arch, wod[2])
    for x in range(11, 53):
        arch = int(round(2.2 * math.sin((x - 8) / 48.0 * math.pi)))
        c.px(x, 7 - arch, strw[4])

    # Arched transverse split palm-log deck planks & twin heavy palm-trunk stringers (x=8..55, y=12..22)
    for i in range(14):
        px = 9 + i * 3 + (i // 3)
        if px > 54:
            break
        arch = int(round(2.4 * math.sin((px - 8) / 48.0 * math.pi)))
        y_top = 13 - arch
        y_bot = 20 - arch
        # Each individual round palm log plank (3px wide in x, 8px deep in 3/4 y)
        c.vline(px, y_top, y_bot, ced[5])
        c.vline(px + 1, y_top, y_bot, ced[4])
        c.vline(px + 2, y_top, y_bot, wod[2])
        # Front cut log-end face showing 3/4 plank thickness (y_bot+1..y_bot+2)
        c.rect(px, y_bot + 1, px + 1, y_bot + 2, crm[4])
        c.vline(px + 2, y_bot + 1, y_bot + 2, ced[2])
        # Hemp rope lashing knots binding logs along back and front stringers
        c.hline(px, px + 1, y_top + 1, strw[4])
        c.hline(px, px + 1, y_bot - 1, strw[4])

    # Front rustic palm-stake & taut-rope handrail (y=11..23)
    for px in (10, 23, 40, 53):
        arch = int(round(2.4 * math.sin((px - 8) / 48.0 * math.pi)))
        c.vline(px, 12 - arch, 22 - arch, ced[4])
        c.vline(px + 1, 12 - arch, 22 - arch, wod[2])
        c.px(px, 12 - arch, crm[4])
    for x in range(10, 54):
        arch = int(round(2.4 * math.sin((x - 8) / 48.0 * math.pi)))
        c.px(x, 14 - arch, strw[5] if x < 36 else strw[4])

    # Tiny green oasis bank grass tufts beside bridge abutments
    for gx, gy in [(15, 23), (16, 22), (47, 10), (48, 9)]:
        c.px(gx, gy, fol[4])
        c.px(gx, gy - 1, fol[5])

    c.outline(ink[0])

    # Sparkling turquoise stream glints above & below the footbridge (AFTER outlining)
    c.hline(29, 34, 7, gls[6])
    c.hline(25, 31, 25, tel[5])
    c.px(28, 26, wht[6])
    c.px(32, 7, wht[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w04-eng-nor", 4, 4, "Class A", make_eng_nor),
    ("de-w04-eng-shd", 3, 4, "Class A", make_eng_shd),
    ("de-w04-eng-wel", 3, 3, "Class A", make_eng_wel),
    ("de-w04-eng-skf", 5, 4, "Class A", make_eng_skf),
    ("de-w04-eng-fel", 5, 3, "Class A", make_eng_fel),
    ("de-w04-eng-wnd", 3, 5, "Class A", make_eng_wnd),
    ("de-w04-eng-aqd", 4, 3, "Class A", make_eng_aqd),
    ("de-w04-eng-cst", 3, 2, "Class B", make_eng_cst),
    ("de-w04-eng-mil", 3, 2, "Class B", make_eng_mil),
    ("de-w04-eng-brg", 4, 2, "Class B", make_eng_brg),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE04 Oasis & Nomad Dunes - Batch de04_b04 Noria Waterwheel, Shaduf, Sand-Skiff, Felucca & Windcatcher (4x QA)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
