#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Rural Objects — J01 (j01_inaka_farm), Batch j01_b01
(허수아비 案山子 & 조류·유해조수 퇴치 바리에이션 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_grass_clod(c: Canvas, cx: int, by: int, half_w: int = 5, with_flower: str | None = None) -> None:
    """Grounded 3/4 mossy paddy-ridge grass clod + opaque bottom-right cast shadow."""
    sh = P["foliage"][0]
    s0, s1, s2 = P["soil"][0], P["soil"][2], P["soil"][3]
    f1, f2, f3, f4, f5 = P["foliage"][1], P["foliage"][2], P["foliage"][3], P["foliage"][4], P["foliage"][5]
    m2, m3 = P["moss"][2], P["moss"][3]

    c.hline(cx - half_w + 1, cx + half_w + 1, by, sh)
    c.hline(cx - half_w + 2, cx + half_w, by + 1, sh)

    c.hline(cx - half_w + 1, cx + half_w - 1, by, s1)
    c.set(cx - half_w, by, s0)
    c.set(cx + half_w, by, sh)
    c.set(cx - 1, by, s2)

    c.hline(cx - half_w + 1, cx + half_w - 1, by - 1, f2)
    c.hline(cx - half_w + 2, cx + half_w - 2, by - 2, f3)
    for dx, dy, col in [
        (-half_w + 1, -2, f3),
        (-half_w + 2, -3, f4),
        (-2, -3, f5),
        (-1, -2, f4),
        (0, -3, m3),
        (2, -3, f4),
        (half_w - 2, -2, m2),
        (half_w - 1, -1, f1),
    ]:
        c.set(cx + dx, by + dy, col)

    if with_flower == "yellow":
        c.set(cx - half_w + 2, by - 3, P["yellow"][4])
    elif with_flower == "higanbana":
        c.set(cx + half_w - 2, by - 3, P["red"][3])
        c.set(cx + half_w - 1, by - 4, P["red"][4])
        c.set(cx + half_w - 3, by - 4, P["red"][4])
        c.set(cx + half_w - 2, by - 2, P["foliage"][2])


# ==============================================================================
# 1. jp-j01-scarecrow-classic (16x32, 1x2, Form-Class C)
# Classic Japanese rural kakashi: conical sugegasa hat, he-no-he-no-mo-he-ji
# white cloth face, indigo yukata, straw sash, bamboo cross arms.
# ==============================================================================
def gen_scarecrow_classic() -> None:
    c = Canvas(16, 32)
    st = P["straw"]
    wh = P["white"]
    nv = P["navy"]
    ink = P["ink"]
    ms = P["moss"]

    draw_grass_clod(c, 7, 29, half_w=5)
    for y in range(11, 29):
        c.set(7, y, st[4] if y % 4 != 0 else ms[3])
        c.set(8, y, st[2] if y % 4 != 0 else ms[1])
    c.vline(6, 23, 28, st[0])
    c.vline(9, 23, 28, st[0])
    c.hline(9, 13, 30, P["foliage"][0])

    # Horizontal bamboo cross-arm (y=13..14) with golden straw cuffs
    c.hline(1, 14, 13, ms[4])
    c.hline(1, 14, 14, ms[2])
    c.set(0, 13, st[5])
    c.set(0, 14, st[3])
    c.set(1, 15, st[3])
    c.set(15, 13, st[4])
    c.set(15, 14, st[2])
    c.set(14, 15, st[3])

    # Indigo yukata sleeves
    c.rect(2, 13, 4, 17, nv[3])
    c.vline(2, 13, 17, nv[1])
    c.vline(3, 13, 16, nv[4])
    c.hline(2, 4, 18, nv[0])
    c.set(1, 12, st[5])
    c.set(1, 15, st[4])

    c.rect(11, 13, 13, 17, nv[2])
    c.vline(13, 13, 17, nv[0])
    c.vline(11, 13, 16, nv[3])
    c.hline(11, 13, 18, nv[0])
    c.set(14, 12, st[4])
    c.set(14, 15, st[3])

    # Main kimono body (x=4..11, y=13..23)
    c.rect(5, 13, 10, 23, nv[2])
    c.vline(4, 13, 23, nv[0])
    c.vline(11, 13, 23, nv[0])
    c.rect(5, 13, 7, 22, nv[3])
    c.set(5, 15, nv[4])
    c.set(6, 17, nv[5])
    c.set(9, 16, nv[4])
    c.set(6, 21, nv[5])
    c.set(9, 22, nv[3])

    # White under-collar & overlapping yukata lapel
    c.set(6, 13, wh[5])
    c.set(9, 13, wh[3])
    c.set(7, 14, wh[6])
    c.set(8, 15, nv[4])
    c.set(7, 16, nv[1])
    c.set(8, 17, nv[1])

    # Braided golden straw obi sash (y=18..19)
    c.hline(5, 10, 18, st[4])
    c.hline(5, 10, 19, st[2])
    c.set(6, 18, st[5])
    c.set(8, 19, st[4])
    c.set(9, 20, st[3])
    c.set(8, 20, st[1])

    # Tattered yukata hem + straw skirt fringe (y=23..24)
    c.hline(5, 10, 23, nv[0])
    c.set(6, 23, nv[2])
    c.set(9, 23, nv[1])
    for sx, col in [(5, st[3]), (6, st[5]), (8, st[3]), (9, st[4]), (10, st[2])]:
        c.set(sx, 24, col)

    # Rounded stuffed white cloth sack head (x=5..10, y=8..12) with authentic he-no-he-no-mo-he-ji!
    c.rect(5, 8, 10, 11, wh[5])
    c.vline(5, 8, 10, wh[6])
    c.vline(10, 8, 11, wh[3])
    c.vline(4, 9, 10, wh[1])
    c.vline(11, 9, 10, ink[2])
    c.set(5, 11, wh[3])
    c.set(10, 11, wh[2])
    # Brow shadow under sugegasa hat
    c.hline(5, 10, 7, wh[2])
    # Tied cloth neck knot at y=12
    c.hline(6, 9, 12, st[2])
    c.set(7, 12, st[4])
    # Crisp he-no-he-no-mo-he-ji charcoal ink strokes
    c.set(6, 9, ink[0])   # left arched eye
    c.set(9, 9, ink[0])   # right arched eye
    c.set(8, 10, ink[1])  # slender center nose stroke ('mo')
    c.set(7, 11, ink[0])  # cheerful 'he' smile
    c.set(8, 11, ink[0])

    # Conical woven sugegasa sedge hat (3/4 top view showing upper slopes & oval rim, y=1..7)
    hat_rows = [
        (1, 7, 8,  [st[0], st[4]]),
        (2, 6, 9,  [st[0], st[5], st[4], st[0]]),
        (3, 5, 10, [st[0], st[5], st[4], st[3], st[2], st[0]]),
        (4, 3, 12, [st[0], st[5], st[5], st[4], st[4], st[3], st[3], st[2], st[1], st[0]]),
        (5, 2, 13, [st[0], st[4], st[5], st[4], st[5], st[3], st[4], st[2], st[3], st[1], st[1], st[0]]),
        (6, 1, 14, [st[0], st[3], st[4], st[4], st[3], st[4], st[3], st[2], st[2], st[2], st[1], st[1], st[0], st[0]]),
    ]
    for y, x0, x1, cols in hat_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            c.set(x, y, cols[i])
    c.hline(2, 13, 7, st[0])
    c.hline(4, 9, 7, st[1])
    c.set(5, 7, st[2])
    c.set(6, 7, st[2])

    c.save("jp-j01-scarecrow-classic")


# ==============================================================================
# 2. jp-j01-scarecrow-raincoat (16x32, 1x2, Form-Class C)
# Bright-yellow farm rain slicker & crimson cap scarecrow on bamboo pole,
# reflective safety band, dangling blue rubber farm gloves.
# ==============================================================================
def gen_scarecrow_raincoat() -> None:
    c = Canvas(16, 32)
    yl = P["yellow"]
    rd = P["red"]
    orng = P["orange"]
    cw = P["coolwhite"]
    bl = P["blue"]
    cr = P["cream"]
    cd = P["cedar"]

    draw_grass_clod(c, 8, 29, half_w=6, with_flower="yellow")

    for y in range(22, 29):
        c.set(6, y, cd[0])
        c.set(7, y, cd[5] if y % 3 else cd[3])
        c.set(8, y, cd[3] if y % 3 else cd[2])
        c.set(9, y, cd[0])
    c.set(9, 25, rd[3])
    c.set(10, 26, rd[4])

    # Dangling blue rubber farm gloves at sleeve ends
    c.rect(1, 14, 2, 17, bl[4])
    c.set(1, 14, bl[5])
    c.set(0, 15, bl[2])
    c.set(3, 16, bl[1])
    c.set(1, 18, bl[1])
    c.set(2, 18, bl[1])

    c.rect(13, 14, 14, 17, bl[3])
    c.set(13, 14, bl[4])
    c.set(15, 15, bl[1])
    c.set(13, 18, bl[0])
    c.set(14, 18, bl[0])

    # Outstretched yellow raincoat sleeves
    c.rect(2, 11, 5, 13, yl[4])
    c.hline(2, 5, 10, yl[0])
    c.set(3, 11, yl[5])
    c.set(4, 11, yl[5])
    c.hline(2, 4, 14, yl[1])

    c.rect(10, 11, 13, 13, yl[3])
    c.hline(10, 13, 10, yl[0])
    c.hline(11, 13, 14, yl[0])
    c.set(13, 12, yl[2])

    # Main A-line flared slicker body (y=10..23)
    for y in range(10, 24):
        flare = 1 if y >= 17 else 0
        x0, x1 = 4 - flare, 11 + flare
        c.set(x0, y, yl[0])
        c.set(x1, y, orng[0])
        for x in range(x0 + 1, x1):
            if x < 7:
                col = yl[5] if (x == x0 + 1 and y < 18) else yl[4]
            elif x == 7:
                col = yl[4]
            elif x == 8:
                col = yl[1]
            else:
                col = yl[3] if x < x1 - 1 else yl[2]
            c.set(x, y, col)

    # Reflective safety tape bands across chest & lower hem
    c.hline(5, 10, 15, cw[4])
    c.set(6, 15, cw[5])
    c.set(8, 15, yl[1])
    c.hline(4, 11, 21, cw[4])
    c.set(5, 21, cw[5])
    c.set(6, 21, cw[5])
    c.set(8, 21, yl[1])
    c.set(11, 21, cw[2])

    for by in (12, 17, 20):
        c.set(8, by, P["steel"][5])

    c.hline(3, 12, 23, yl[0])
    c.set(7, 23, orng[0])
    c.set(8, 23, orng[0])

    # Open raincoat hood collar
    c.set(5, 10, yl[5])
    c.set(6, 10, yl[3])
    c.set(7, 10, P["kuro"][1])
    c.set(8, 10, P["kuro"][1])
    c.set(9, 10, yl[2])
    c.set(10, 10, yl[3])

    # Rounded stuffed towel/plastic ball head (x=6..9, y=6..9)
    c.rect(6, 6, 9, 9, cr[5])
    c.vline(5, 7, 8, cr[1])
    c.vline(10, 7, 8, cr[1])
    c.set(6, 7, cr[6])
    c.set(9, 9, cr[3])
    # Symmetrical drawn marker eyes & red triangle nose dot
    c.set(6, 8, P["ink"][0])
    c.set(9, 8, P["ink"][0])
    c.set(7, 9, rd[3])
    c.set(8, 9, rd[3])

    # Bright crimson farm work cap (3/4 rounded crown + projecting curved visor bill, y=2..6)
    c.hline(6, 9, 2, rd[0])
    c.hline(5, 10, 3, rd[4])
    c.set(5, 3, rd[0])
    c.set(10, 3, rd[0])
    c.set(6, 3, rd[5])
    c.set(7, 3, rd[5])

    c.hline(5, 10, 4, rd[3])
    c.set(5, 4, rd[0])
    c.set(6, 4, rd[4])
    c.set(7, 4, P["white"][6])  # crisp white co-op emblem on front of crown
    c.set(10, 4, rd[1])

    # Curved cap visor projecting forward-right (y=5..6)
    c.hline(5, 11, 5, rd[2])
    c.set(5, 5, rd[0])
    c.set(6, 5, rd[4])
    c.set(7, 5, rd[4])
    c.set(8, 5, rd[3])
    c.set(11, 5, rd[0])
    c.hline(7, 11, 6, rd[0])
    c.set(8, 6, rd[2])
    c.set(9, 6, rd[2])

    c.save("jp-j01-scarecrow-raincoat")


# ==============================================================================
# 3. jp-j01-scarecrow-sailor (16x32, 1x2, Form-Class C)
# Uncanny Japanese countryside folklore scarecrow wearing faded navy sailor
# school uniform, red tie/scarf, and tilted floppy straw hat.
# ==============================================================================
def gen_scarecrow_sailor() -> None:
    c = Canvas(16, 32)
    nv = P["navy"]
    kw = P["kawara"]
    wh = P["white"]
    rd = P["red"]
    st = P["straw"]
    kn = P["kinari"]
    dw = P["darkwood"]
    kr = P["kuro"]

    draw_grass_clod(c, 7, 29, half_w=5, with_flower="higanbana")

    for y in range(23, 29):
        c.set(6, y, dw[0])
        c.set(7, y, dw[4])
        c.set(8, y, dw[2])
        c.set(9, y, dw[0])

    # Crooked asymmetrical stick arms
    c.line(0, 11, 4, 12, dw[4])
    c.line(0, 12, 4, 13, dw[1])
    c.set(1, 10, st[3])
    c.line(11, 13, 15, 15, dw[3])
    c.line(11, 14, 15, 16, dw[1])
    c.set(14, 16, st[2])

    # Pleated dark faded navy sailor skirt (y=18..24)
    for y in range(18, 24):
        shift = 1 if y >= 21 else 0
        x0, x1 = 4, 11 + shift
        c.set(x0, y, nv[0])
        c.set(x1, y, nv[0])
        for x in range(x0 + 1, x1):
            if (x + shift) % 2 == 1:
                c.set(x, y, kw[3] if x < 8 else nv[2])
            else:
                c.set(x, y, nv[1])
    c.hline(4, 12, 24, nv[0])
    c.set(6, 24, kw[2])
    c.set(9, 24, nv[1])

    # Sailor blouse sleeves & torso
    c.rect(2, 11, 4, 14, kw[3])
    c.hline(2, 4, 10, nv[0])
    c.hline(2, 4, 15, nv[0])
    c.set(2, 13, wh[4])

    c.rect(11, 12, 13, 16, nv[2])
    c.vline(13, 12, 16, nv[0])
    c.set(12, 15, wh[3])
    c.hline(11, 13, 17, nv[0])

    c.rect(5, 11, 10, 17, nv[2])
    c.vline(4, 11, 17, nv[0])
    c.vline(11, 11, 17, nv[0])
    c.rect(5, 12, 7, 17, kw[3])
    c.hline(5, 10, 17, nv[1])

    # White V-shaped sailor collar + navy stripe + red neckerchief tie
    c.set(5, 11, wh[6])
    c.set(6, 11, wh[5])
    c.set(6, 12, wh[6])
    c.set(5, 12, nv[3])
    c.set(10, 11, wh[4])
    c.set(9, 11, wh[4])
    c.set(9, 12, wh[5])
    c.set(10, 12, nv[2])
    c.set(7, 13, wh[5])
    c.set(8, 13, wh[4])

    c.set(7, 14, rd[4])
    c.set(8, 14, rd[3])
    c.set(8, 15, rd[4])
    c.set(9, 15, rd[2])
    c.set(9, 16, rd[3])

    # Pale cloth face half-shaded under tilted hat + dark hair wisps
    c.rect(6, 7, 9, 10, kn[4])
    c.set(6, 8, kn[5])
    c.set(6, 9, kn[5])
    c.set(9, 9, kn[2])
    c.vline(5, 6, 11, kr[0])
    c.vline(10, 8, 11, kr[0])
    c.set(6, 7, kr[1])
    c.set(7, 7, kr[1])
    c.set(7, 9, P["ink"][0])
    c.set(9, 8, kr[1])

    # Tilted floppy straw hat (smooth continuous tilted brim from left y=4 to right y=8)
    c.hline(6, 9, 2, st[0])
    c.hline(5, 10, 3, st[4])
    c.set(5, 3, st[0])
    c.set(6, 3, st[5])
    c.set(10, 3, st[0])
    c.hline(2, 10, 4, st[4])
    c.set(2, 4, st[0])
    c.set(3, 4, st[5])
    c.set(4, 4, st[5])
    c.set(10, 4, st[1])
    # Dark ribbon around crown
    c.hline(5, 9, 5, nv[0])
    c.set(5, 4, nv[1])
    c.set(10, 6, nv[0])
    # Left-to-right sweeping floppy brim
    c.set(1, 5, st[0])
    c.set(2, 5, st[4])
    c.set(3, 5, st[4])
    c.set(4, 5, st[3])
    c.set(2, 6, st[0])
    c.set(3, 6, st[0])
    c.set(4, 6, st[2])
    c.set(5, 6, st[3])
    c.set(6, 6, st[3])
    c.set(7, 6, st[3])
    c.set(8, 6, st[2])
    c.set(9, 6, st[2])
    c.set(11, 6, st[3])
    c.set(12, 6, st[0])
    c.hline(8, 13, 7, st[2])
    c.set(8, 7, st[1])
    c.set(12, 7, st[3])
    c.set(13, 7, st[4])
    c.set(14, 7, st[0])
    c.hline(10, 14, 8, st[0])
    c.set(11, 8, st[1])
    c.set(12, 8, st[2])

    c.save("jp-j01-scarecrow-sailor")


# ==============================================================================
# 4. jp-j01-scarecrow-broken (32x32, 2x2, Form-Class C)
# Toppled weathered straw scarecrow tilted sideways into muddy paddy weeds
# with scattered golden straw and a glossy dark crow perched on its tilted arm!
# ==============================================================================
def gen_scarecrow_broken() -> None:
    c = Canvas(32, 32)
    st = P["straw"]
    sl = P["soil"]
    fl = P["foliage"]
    ms = P["moss"]
    ch = P["cha"]
    kw = P["kawara"]
    cr = P["cream"]
    kr = P["kuro"]
    nv = P["navy"]

    # 1. Muddy paddy ridge mound & grounded shadow (y=23..30, x=2..29)
    c.ellipse_fill(16, 27.6, 13.5, 2.9, sl[0])
    c.ellipse_fill(15, 26.8, 12.0, 2.4, sl[2])
    c.ellipse_fill(13, 26.3, 8.5, 1.7, sl[3])
    c.hline(7, 11, 27, sl[4])
    c.hline(17, 23, 28, sl[1])
    c.hline(10, 27, 29, kr[0])

    # Scattered golden straw stalks across mud
    for x0, y0, x1, y1, col in [
        (4, 27, 8, 28, st[4]),
        (6, 29, 10, 28, st[3]),
        (18, 28, 23, 29, st[4]),
        (22, 27, 26, 26, st[5]),
        (13, 29, 16, 29, st[3]),
    ]:
        c.line(x0, y0, x1, y1, col)

    # Background paddy weeds
    for wx, wh_h in [(4, 6), (6, 8), (8, 5), (25, 6), (27, 7), (29, 4)]:
        for dy in range(wh_h):
            c.set(wx, 26 - dy, fl[4] if dy > wh_h // 2 else fl[2])
            if dy == wh_h - 1:
                c.set(wx + (1 if wx > 16 else -1), 26 - dy, ms[4])

    # 2. Diagonal bamboo main pole from mud (8, 26) leaning up-right to (21, 13)
    c.line(7, 26, 20, 13, st[0])
    c.line(8, 26, 21, 13, st[4])
    c.line(9, 26, 22, 13, st[2])
    c.line(10, 26, 22, 14, st[0])

    # Diagonal bamboo cross-arm from upper-left (6, 9) under crow's feet down-right to (23, 24)
    c.line(6, 9, 23, 24, ms[4])
    c.line(6, 10, 22, 24, ms[2])
    c.line(7, 11, 22, 25, ms[0])
    # Straw bursts at both cross-arm ends
    c.set(5, 9, st[5])
    c.set(5, 10, st[4])
    c.set(6, 11, st[3])
    c.set(23, 25, st[5])
    c.set(24, 24, st[4])
    c.set(24, 25, st[3])

    # 3. Organic draped tattered kimono sleeves & torso following the 42-deg tilt!
    # Upper-left sleeve draped along cross-arm (x=9..14, y=11..16)
    for dx in range(0, 6):
        ax, ay = 9 + dx, 11 + dx // 2
        c.vline(ax, ay, ay + 3, ch[4] if dx < 4 else ch[3])
        c.set(ax, ay - 1, ch[0])
        c.set(ax, ay + 4, ch[0])
        if dx in (1, 2):
            c.set(ax, ay, ch[5])

    # Main tilted kimono body & lower-right sleeve (centered around 15.5, 18.5)
    for y in range(13, 25):
        for x in range(10, 22):
            u = (x - 15.5) * 0.707 - (y - 18.5) * 0.707
            v = (x - 15.5) * 0.707 + (y - 18.5) * 0.707
            if -4.3 <= u <= 4.3 and -3.6 <= v <= 4.0:
                if abs(u) > 3.5 or v < -2.8 or v > 3.2:
                    c.set(x, y, ch[0])
                elif u < -0.4:
                    c.set(x, y, ch[5] if (x + y) % 3 else ch[4])
                else:
                    c.set(x, y, ch[3] if v < 1.3 else ch[2])

    # Stitched faded-indigo cloth patch + frayed straw waist rope
    c.rect(14, 17, 17, 19, kw[3])
    c.set(14, 17, kw[4])
    c.set(17, 19, nv[1])
    c.line(12, 18, 17, 23, st[4])
    c.line(12, 19, 16, 23, st[2])
    # Golden straw stuffing spilling from torn bottom kimono hem
    for sx, sy, col in [(10, 23, st[5]), (11, 24, st[4]), (12, 25, st[3]), (9, 24, st[4])]:
        c.set(sx, sy, col)

    # 4. Drooping sideways stuffed cloth head at (18..23, 10..15)
    c.ellipse_fill(20.5, 12.8, 2.7, 2.5, cr[4])
    c.set(19, 11, cr[5])
    c.set(20, 11, cr[6])
    c.set(19, 12, P["ink"][0])
    c.set(21, 14, P["ink"][0])
    c.set(20, 13, P["ink"][1])
    c.line(17, 14, 19, 16, st[3])  # neck straw tie

    # 5. Torn conical sugegasa hat slipped sideways over top-right of head (x=22..29, y=8..17)
    hat_pixels = [
        (26, 8, st[0]), (27, 8, st[0]),
        (24, 9, st[0]), (25, 9, st[5]), (26, 9, st[4]), (27, 9, st[3]), (28, 9, st[0]),
        (22, 10, st[0]), (23, 10, st[5]), (24, 10, st[5]), (25, 10, st[4]), (26, 10, st[3]), (27, 10, st[2]), (28, 10, st[0]),
        (22, 11, st[4]), (23, 11, st[4]), (24, 11, st[3]), (25, 11, st[4]), (26, 11, st[2]), (27, 11, st[1]), (28, 11, st[0]),
        (23, 12, st[3]), (24, 12, st[4]), (25, 12, st[3]), (26, 12, st[2]), (27, 12, st[1]), (28, 12, st[0]),
        (23, 13, st[2]), (24, 13, st[3]), (25, 13, st[2]), (26, 13, st[1]), (27, 13, st[0]),
        (23, 14, st[1]), (24, 14, st[2]), (25, 14, st[2]), (26, 14, st[1]), (27, 14, st[0]),
        (22, 15, st[0]), (23, 15, st[3]), (24, 15, st[2]), (25, 15, st[1]), (26, 15, st[0]),
        (22, 16, st[0]), (23, 16, st[2]), (24, 16, st[1]), (25, 16, st[0]),
        (23, 17, st[0]), (24, 17, st[0]),
    ]
    for hx, hy, hcol in hat_pixels:
        c.set(hx, hy, hcol)
    c.set(29, 10, st[4])
    c.set(26, 16, st[3])

    # 6. Glossy dark Crow perched proudly on the raised upper-left arm (x=3..15, y=2..10)!
    c.line(4, 8, 7, 7, kr[1])
    c.line(4, 9, 7, 8, kr[0])
    c.set(3, 9, kr[0])
    c.rect(7, 5, 11, 8, kr[1])
    c.hline(8, 11, 4, kr[2])
    c.set(8, 5, nv[2])
    c.set(9, 5, nv[1])
    c.set(9, 6, nv[1])
    c.set(7, 6, kr[2])
    c.hline(7, 11, 8, kr[0])
    # Talons gripping the bamboo cross-arm at (7,9) and (9,10)
    c.set(7, 9, kr[3])
    c.set(9, 9, kr[3])
    c.set(9, 10, kr[3])
    # Crow head + glinting eye + sharp beak
    c.rect(10, 2, 12, 4, kr[1])
    c.set(10, 2, kr[3])
    c.set(11, 2, kr[2])
    c.set(13, 3, kr[1])
    c.set(13, 4, kr[0])
    c.set(11, 3, P["white"][6])
    c.set(14, 3, kr[4])
    c.set(15, 3, kr[3])
    c.set(14, 4, kr[2])

    # 7. Foreground paddy grass tufts
    for gx, gh in [(7, 4), (15, 4), (16, 5), (20, 4), (21, 6)]:
        for dy in range(gh):
            c.set(gx, 28 - dy, fl[5] if dy == gh - 1 else fl[3])

    c.save("jp-j01-scarecrow-broken")


# ==============================================================================
# 5. jp-j01-scarecrow-pair (32x32, 2x2, Form-Class C)
# Cheerful Japanese village scarecrow-contest couple in indigo & vermilion
# happi festival coats with sedge/flower hats standing side by side!
# ==============================================================================
def gen_scarecrow_pair() -> None:
    c = Canvas(32, 32)
    st = P["straw"]
    nv = P["navy"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    pk = P["pink"]
    yl = P["yellow"]
    ms = P["moss"]
    ink = P["ink"]

    c.hline(4, 29, 30, P["foliage"][0])
    draw_grass_clod(c, 10, 29, half_w=6, with_flower="yellow")
    draw_grass_clod(c, 22, 29, half_w=6)

    for px_x in (8, 22):
        for y in range(22, 29):
            c.set(px_x - 1, y, st[0])
            c.set(px_x, y, st[4] if y % 3 else ms[4])
            c.set(px_x + 1, y, st[2] if y % 3 else ms[2])
            c.set(px_x + 2, y, st[0])

    # ---------------- LEFT: Husband Scarecrow in Indigo Happi ----------------
    c.hline(1, 15, 13, ms[4])
    c.hline(1, 15, 14, ms[2])
    c.set(1, 12, st[5])
    c.set(1, 15, st[3])

    c.rect(2, 13, 4, 17, nv[3])
    c.vline(2, 13, 17, nv[0])
    c.hline(2, 4, 17, nv[0])
    c.rect(13, 13, 15, 16, nv[2])
    c.hline(13, 15, 17, nv[0])

    c.rect(5, 12, 12, 22, nv[2])
    c.vline(4, 12, 22, nv[0])
    c.vline(13, 12, 22, nv[0])
    c.rect(5, 12, 8, 21, nv[3])
    c.set(6, 14, nv[4])
    c.set(6, 15, nv[4])

    # White & crimson Happi festival lapels + obi + hem checks
    c.vline(7, 12, 17, wh[5])
    c.vline(10, 12, 17, wh[4])
    c.set(8, 13, rd[3])
    c.set(9, 13, rd[2])
    c.hline(5, 12, 18, wh[5])
    c.set(6, 18, rd[3])
    c.set(8, 18, rd[4])
    c.set(10, 18, rd[3])
    c.set(12, 18, rd[2])
    for hx in range(5, 13, 2):
        c.set(hx, 21, wh[5])
    c.hline(4, 13, 22, nv[0])
    for sx in (6, 8, 10, 11):
        c.set(sx, 23, st[4] if sx % 2 == 0 else st[3])

    # Neatly proportioned rounded cloth head (x=6..11, tapered corners)
    c.rect(6, 8, 11, 11, cr[5])
    c.vline(6, 8, 10, cr[6])
    c.vline(11, 8, 11, cr[3])
    c.vline(5, 9, 10, cr[1])
    c.vline(12, 9, 10, cr[1])
    c.set(7, 9, ink[0])
    c.set(10, 9, ink[0])
    c.set(6, 10, rd[4])
    c.set(11, 10, rd[4])
    c.hline(8, 9, 10, ink[0])
    c.hline(7, 10, 11, cr[4])

    # Conical sugegasa hat with festive red/white hachimaki headband
    groom_hat = [
        (2, 8, 9,  [st[0], st[4]]),
        (3, 7, 10, [st[0], st[5], st[4], st[0]]),
        (4, 5, 12, [st[0], st[5], st[5], st[4], st[3], st[2], st[2], st[0]]),
        (5, 3, 14, [st[0], st[4], st[5], st[4], st[4], st[3], st[3], st[2], st[2], st[1], st[1], st[0]]),
        (6, 2, 15, [st[0], st[3], st[4], st[3], st[3], st[2], st[2], st[2], st[1], st[1], st[1], st[1], st[0], st[0]]),
    ]
    for y, x0, x1, cols in groom_hat:
        for i, x in enumerate(range(x0, x1 + 1)):
            c.set(x, y, cols[i])
    for hx, col in [(6, wh[6]), (7, rd[4]), (8, wh[6]), (9, rd[4]), (10, wh[5]), (11, rd[3])]:
        c.set(hx, 7, col)

    # ---------------- RIGHT: Wife Scarecrow in Vermilion Happi ----------------
    c.hline(16, 30, 14, ms[4])
    c.hline(16, 30, 15, ms[2])
    c.set(30, 13, st[4])
    c.set(30, 16, st[2])
    # Joined hands / golden festival bell & crimson ribbon knot in center
    c.set(15, 13, yl[5])
    c.set(16, 13, yl[4])
    c.set(15, 15, rd[4])
    c.set(16, 16, rd[3])
    c.set(15, 16, wh[5])

    c.rect(16, 14, 18, 17, rd[4])
    c.hline(16, 18, 18, rd[0])
    c.rect(27, 14, 29, 18, rd[2])
    c.vline(29, 14, 18, rd[0])
    c.hline(27, 29, 18, rd[0])

    c.rect(19, 13, 26, 23, rd[3])
    c.vline(18, 13, 23, rd[0])
    c.vline(27, 13, 23, rd[0])
    c.rect(19, 13, 22, 22, rd[4])
    c.set(20, 15, rd[5])
    c.set(20, 16, rd[5])

    c.vline(21, 13, 18, nv[1])
    c.vline(24, 13, 18, nv[0])
    c.set(21, 14, wh[5])
    c.set(24, 14, wh[4])
    c.set(22, 14, yl[4])
    c.set(23, 14, yl[3])
    c.hline(19, 26, 19, yl[4])
    c.set(20, 19, yl[5])
    c.set(22, 19, yl[5])
    c.set(25, 19, yl[2])
    for hx in range(19, 27):
        c.set(hx, 22, wh[5] if hx % 2 == 1 else yl[4])
    c.hline(18, 27, 23, rd[0])
    for sx in (20, 21, 24, 25):
        c.set(sx, 24, st[4] if sx % 2 == 0 else st[3])

    # Neatly proportioned smiling cloth head (x=20..25)
    c.rect(20, 9, 25, 12, kn[4])
    c.vline(20, 9, 11, kn[5])
    c.vline(25, 9, 12, kn[2])
    c.vline(19, 10, 11, kn[1])
    c.vline(26, 10, 11, kn[1])
    c.hline(20, 25, 8, kn[2])
    c.set(21, 10, ink[0])
    c.set(24, 10, ink[0])
    c.set(20, 11, pk[4])
    c.set(25, 11, pk[3])
    c.hline(22, 23, 11, rd[3])

    # Flower-adorned Hanagasa straw hat (y=3..7, x=17..28)
    bride_hat = [
        (4, 21, 24, [st[0], st[5], st[4], st[0]]),
        (5, 19, 26, [st[0], st[5], st[5], st[4], st[4], st[3], st[2], st[0]]),
        (6, 18, 27, [st[0], st[4], st[5], st[4], st[3], st[3], st[2], st[2], st[1], st[0]]),
        (7, 17, 28, [st[0], st[3], st[4], st[3], st[2], st[2], st[2], st[1], st[1], st[1], st[0], st[0]]),
    ]
    for y, x0, x1, cols in bride_hat:
        for i, x in enumerate(range(x0, x1 + 1)):
            c.set(x, y, cols[i])
    c.set(22, 3, rd[4])
    c.set(23, 3, pk[4])
    c.set(20, 5, pk[4])
    c.set(21, 5, yl[5])
    c.set(25, 5, rd[4])
    c.set(20, 12, rd[3])
    c.set(25, 12, rd[3])

    c.save("jp-j01-scarecrow-pair")


# ==============================================================================
# 6. jp-j01-bird-cd-line (48x16, 3x1, Form-Class C)
# Three slender bamboo field stakes strung with glinting silver/cyan holographic
# optical CD discs and fluttering crimson reflective bird-scare tape.
# ==============================================================================
def gen_bird_cd_line() -> None:
    c = Canvas(48, 16)
    ms = P["moss"]
    st = P["straw"]
    fl = P["foliage"]
    sl = P["soil"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["steel"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]

    stake_xs = [4, 24, 43]

    def wire_y(x: int) -> int:
        if x <= 24:
            t = (x - 4) / 20.0
            return int(round(2.0 + 2.2 * (4 * t * (1 - t))))
        else:
            t = (x - 24) / 19.0
            return int(round(2.0 + 2.2 * (4 * t * (1 - t))))

    # Twisting shiny crimson & silver reflective bird-scare tape strung across stakes
    for x in range(4, 44):
        wy = wire_y(x)
        phase = x % 5
        if phase in (0, 1):
            c.set(x, wy, rd[4] if phase == 0 else rd[3])
        elif phase == 2:
            c.set(x, wy, pk[5])
        else:
            c.set(x, wy, cw[5] if phase == 3 else cw[3])

    # Fluttering crimson reflective ribbon tails cleanly spaced away from CDs & stakes!
    for rx, ry0, length, dir_x in [
        (8, 3, 7, -1),
        (20, 3, 6, 1),
        (28, 3, 7, -1),
        (39, 3, 6, 1),
    ]:
        for i in range(length):
            sx = rx + (dir_x if i in (2, 3, 5) else 0)
            col = pk[5] if i == 2 else (rd[4] if i % 2 == 0 else rd[2])
            c.set(sx, ry0 + i, col)

    # Three slender bamboo stakes + grounded grass tufts
    for sx in stake_xs:
        c.hline(sx - 2, sx + 3, 14, fl[0])
        c.hline(sx - 2, sx + 2, 14, sl[2])
        c.set(sx - 3, 14, sl[0])
        c.hline(sx - 2, sx + 2, 13, fl[2])
        c.set(sx - 2, 12, fl[4])
        c.set(sx + 2, 12, fl[3])
        c.set(sx - 1, 13, fl[4])

        for y in range(1, 14):
            is_node = y in (4, 9)
            c.set(sx - 1, y, ms[0])
            c.set(sx, y, st[5] if is_node else ms[4])
            c.set(sx + 1, y, ms[2] if is_node else ms[3])
        c.set(sx, 0, st[4])
        c.set(sx + 1, 0, ms[1])
        c.set(sx, 2, rd[4])
        c.set(sx + 1, 2, rd[2])

    # Two centered full-face glinting holographic CDs (x=14 and x=34) with razor-sharp separation!
    def draw_cd(cx: int, cy: int) -> None:
        wy = wire_y(cx)
        c.vline(cx, wy + 1, cy - 4, cw[4])
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if d2 > 11:
                    continue
                if dx == 0 and dy == 0:
                    c.set(cx, cy, tl[0])  # crisp center hole
                    continue
                if d2 >= 8:
                    col = cw[4] if (dx + dy < 0) else tl[1]
                else:
                    diag = dx - dy
                    if diag in (-1, 0):
                        col = wh[6] if dx < 0 else gl[6]
                    elif diag in (1, 2):
                        col = gl[5] if dy < 0 else gl[4]
                    elif diag == -2:
                        col = pk[4] if dy < 0 else yl[4]
                    else:
                        col = cw[4]
                c.set(cx + dx, cy + dy, col)
        # Ground shadow fleck under hanging CD
        c.hline(cx - 1, cx + 2, 14, fl[0])

    draw_cd(14, 9)
    draw_cd(34, 9)

    c.save("jp-j01-bird-cd-line")


# ==============================================================================
# 7. jp-j01-bird-balloon-eye (32x32, 2x2, Form-Class C)
# Iconic Japanese bright-yellow predatory-eye inflatable bird-repellent balloon
# tethered to a tall bamboo pole with fluttering red tail ribbons.
# ==============================================================================
def gen_bird_balloon_eye() -> None:
    c = Canvas(32, 32)
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    ms = P["moss"]
    st = P["straw"]
    fl = P["foliage"]
    kr = P["kuro"]
    ink = P["ink"]

    draw_grass_clod(c, 6, 29, half_w=4)
    # Floating balloon's grounded shadow ellipse directly below balloon
    c.hline(17, 25, 29, fl[0])
    c.hline(16, 26, 30, fl[0])
    c.hline(18, 24, 28, fl[1])

    # Tall curved green-gold bamboo pole
    for y in range(7, 29):
        is_node = y in (11, 17, 23)
        c.set(4, y, ms[0])
        c.set(5, y, st[5] if is_node else ms[4])
        c.set(6, y, ms[2] if is_node else ms[3])
        c.set(7, y, ms[0])

    arch_pts = [
        (6, 6), (6, 5), (7, 4), (8, 3), (9, 2), (10, 2), (11, 1), (12, 1),
        (13, 1), (14, 1), (15, 1), (16, 2), (17, 2), (18, 3), (19, 3),
    ]
    for ax, ay in arch_pts:
        c.set(ax, ay, ms[4] if ay <= 2 else ms[3])
        c.set(ax, ay + 1, ms[1])
        if ay > 1:
            c.set(ax, ay - 1, ms[0])
    c.set(20, 3, st[4])

    # Tether cord & vinyl inflation tab
    c.vline(19, 4, 6, cw[3])
    c.set(19, 7, orng[3])
    c.set(18, 7, orng[1])
    c.set(20, 7, orng[1])

    # 3/4 Spherical bright-yellow vinyl balloon centered at (19, 14)
    cx, cy, rad = 19.0, 14.0, 6.8
    for y in range(7, 22):
        for x in range(12, 27):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= rad:
                if dist >= rad - 0.95:
                    c.set(x, y, yl[0] if (dx + dy < 2) else orng[0])
                else:
                    light_d = math.hypot(dx + 2.4, dy + 2.6)
                    if light_d < 2.2:
                        c.set(x, y, yl[5])
                    elif light_d < 5.5:
                        c.set(x, y, yl[4])
                    elif light_d < 8.2:
                        c.set(x, y, yl[3])
                    else:
                        c.set(x, y, orng[3] if dist < rad - 1.6 else yl[1])

    c.set(15, 10, wh[6])
    c.set(16, 10, wh[6])
    c.set(15, 11, wh[5])

    # Predatory bullseye eye motif on front + foreshortened side eye hints!
    ex, ey = 20, 14
    c.line(17, 11, 19, 12, kr[0])
    c.line(23, 11, 21, 12, kr[0])

    for y in range(ey - 3, ey + 4):
        for x in range(ex - 3, ex + 4):
            d2 = (x - ex) ** 2 + (y - ey) ** 2
            if 6 <= d2 <= 12:
                c.set(x, y, rd[3] if (y <= ey) else rd[2])
            elif 2 <= d2 < 6:
                c.set(x, y, wh[6] if x <= ex else yl[5])
            elif d2 < 2:
                c.set(x, y, ink[0])
    c.set(ex - 1, ey - 1, wh[6])
    # Foreshortened side eye spots on far left & right curvature
    c.set(13, 14, rd[3])
    c.set(13, 15, ink[0])
    c.set(25, 14, rd[2])

    # Fluttering crimson & silver Mylar tail ribbons
    c.set(19, 21, orng[2])
    for rx, ry, col in [(18, 22, rd[4]), (17, 23, rd[3]), (16, 24, P["pink"][5]), (17, 25, rd[4]), (16, 26, rd[2])]:
        c.set(rx, ry, col)
    for rx, ry, col in [(19, 22, cw[5]), (19, 23, wh[6]), (20, 24, P["glass"][5]), (19, 25, cw[4]), (20, 26, cw[3]), (20, 27, cw[5])]:
        c.set(rx, ry, col)
    for rx, ry, col in [(20, 22, rd[3]), (21, 23, rd[4]), (22, 24, rd[3]), (21, 25, rd[2]), (22, 26, rd[4])]:
        c.set(rx, ry, col)

    c.save("jp-j01-bird-balloon-eye")


# ==============================================================================
# 8. jp-j01-crow-net-frame (48x32, 3x2, Form-Class C)
# Emerald agricultural bird-protection mesh net draped neatly over arched white
# PVC garden hoops above lush leafy rows in 3/4 perspective.
# ==============================================================================
def gen_crow_net_frame() -> None:
    c = Canvas(48, 32)
    sl = P["soil"]
    ea = P["earth"]
    fl = P["foliage"]
    lw = P["lawn"]
    gr = P["green"]
    tl = P["teal"]
    md = P["midori"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["stone"]
    yl = P["yellow"]

    # 1. Raised 3/4 dark agricultural soil furrow bed (x=3..44, y=15..29) + ground shadow
    c.hline(5, 45, 30, sl[0])
    c.hline(4, 45, 29, sl[0])
    for y in range(15, 29):
        inset = 2 if y < 18 else (1 if y < 22 else 0)
        for x in range(3 + inset, 45 - inset):
            if y == 15 or x == 3 + inset or x == 44 - inset:
                c.set(x, y, sl[1])
            elif y < 21:
                c.set(x, y, sl[2] if (x + y) % 3 else ea[1])
            else:
                c.set(x, y, sl[3] if (x * 3 + y) % 4 == 0 else sl[2])

    # Shaded interior tunnel backdrop (y=6..15) so the upper emerald mesh reads as an enclosed 3D tunnel!
    for y in range(6, 16):
        shrink = max(0, int((11 - y) * 0.5))
        for x in range(6 + shrink, 42 - shrink):
            if (x + y) % 2 == 1:
                c.set(x, y, md[1] if y < 11 else fl[1])

    # 2. Two lush rows of cabbages / leafy farm greens inside the tunnel
    def draw_cabbage(cx: int, cy: int, bright: bool) -> None:
        c.ellipse_fill(cx, cy, 3.3, 2.3, fl[2] if bright else fl[1])
        c.ellipse_fill(cx - 0.4, cy - 0.4, 2.3, 1.6, fl[4] if bright else fl[3])
        c.set(cx - 1, cy - 1, fl[6] if bright else fl[5])
        c.set(cx, cy - 1, lw[5] if bright else fl[4])
        c.set(cx + 1, cy, fl[3] if bright else fl[2])
        c.set(cx - 2, cy, fl[5] if bright else fl[3])

    for cx in (9, 16, 24, 31, 38):
        draw_cabbage(cx, 17, bright=False)
    for cx in (10, 17, 25, 32, 39):
        draw_cabbage(cx, 23, bright=True)

    hoop_xs = [6, 18, 30, 41]

    def hoop_arch_points(hx: int) -> list[tuple[int, int, str]]:
        pts: list[tuple[int, int, str]] = []
        for t_i in range(0, 15):
            t = t_i / 14.0
            ang = math.pi * (1.0 - 0.5 * t)
            x = int(round(hx + 2.0 * math.cos(ang)))
            y = int(round(16 - 12.0 * math.sin(ang)))
            pts.append((x, y, "back"))
        for t_i in range(0, 24):
            t = t_i / 23.0
            ang = math.pi * (0.5 - 0.5 * t)
            x = int(round(hx + 2.0 * math.cos(ang)))
            y = int(round(27 - 23.0 * math.sin(ang)))
            pts.append((x, y, "front"))
        return pts

    # 3. Sleek 1px back halves of white PVC garden hoops
    for hx in hoop_xs:
        for px_x, px_y, side in hoop_arch_points(hx):
            if side == "back":
                c.set(px_x, px_y, cw[3])

    # 4. Crisp Emerald Bird-Protection Mesh Net draped across arched roof & front wall!
    for y in range(4, 28):
        shrink = max(0, int((10 - y) * 0.45)) if y < 10 else 0
        x_left = 5 + shrink
        x_right = 43 - shrink

        for x in range(x_left, x_right + 1):
            # Clean emerald net edge trim at top crest, bottom skirt, and left/right end arches
            if y == 4 and 6 <= x <= 41:
                c.set(x, y, tl[4] if x % 2 == 0 else gr[3])
                continue
            if y == 27 and 6 <= x <= 43:
                c.set(x, y, gr[2] if x % 2 == 0 else gr[1])
                continue
            if x in (x_left, x_right):
                c.set(x, y, gr[2])
                continue

            if y <= 13:
                # Upper 3/4 arched tunnel roof: cohesive diagonal diamond mesh weave
                if (x + y) % 2 == 0:
                    c.set(x, y, tl[4] if (y <= 8 and (x - y) % 4 == 0) else gr[3])
            else:
                # Front curved face: airy 3px diagonal lattice so lush cabbages shine clearly inside!
                if (x + y) % 3 == 0:
                    c.set(x, y, gr[3] if y < 20 else gr[2])

    # 5. Sleek 1px front halves of white PVC hoops + subtle emerald net tint over hoops + yellow clips!
    for hx in hoop_xs:
        seen: set[tuple[int, int]] = set()
        for px_x, px_y, side in hoop_arch_points(hx):
            if side == "front" and (px_x, px_y) not in seen:
                seen.add((px_x, px_y))
                # Slight emerald net mesh crossing over the white PVC tube every 3rd row!
                if px_y > 6 and px_y % 4 == 0:
                    c.set(px_x, px_y, tl[5])
                else:
                    c.set(px_x, px_y, wh[6] if px_y < 14 else cw[4])
                # 1px subtle dark tube edge on right
                if c.get(px_x + 1, px_y) == CLEAR:
                    c.set(px_x + 1, px_y, md[1])
        # Yellow snap clips holding net onto PVC hoops
        c.set(hx + 1, 9, yl[4])
        c.set(hx + 2, 19, yl[4])

    # 6. Grey anchor stones / sandbags weighting the bottom net hem onto the soil
    for wx in (12, 24, 36):
        c.rect(wx - 1, 27, wx + 1, 28, st[4])
        c.set(wx - 1, 27, st[5])
        c.set(wx + 1, 28, st[1])
        c.set(wx + 2, 28, sl[0])

    c.save("jp-j01-crow-net-frame")


# ==============================================================================
# 9. jp-j01-boar-electric-fence (48x32, 3x2, Form-Class C)
# Mountain-edge rural wild-boar electric wire deterrent fence on slim posts
# with solar energizer box, vivid yellow warning placard, and wild weeds.
# ==============================================================================
def gen_boar_electric_fence() -> None:
    c = Canvas(48, 32)
    bl = P["blue"]
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["steel"]
    gl = P["glass"]
    fl = P["foliage"]
    ms = P["moss"]
    sl = P["soil"]
    st = P["stone"]
    kr = P["kuro"]

    # 1. Mountain-edge grassy/rocky earth ridge along bottom (x=2..45, y=24..29)
    c.hline(4, 46, 29, fl[0])
    for x in range(3, 45):
        c.set(x, 28, sl[1] if x % 3 else sl[0])
        c.set(x, 27, sl[2] if x % 2 else ms[1])
        c.set(x, 26, fl[2] if (x % 4 != 0) else ms[2])
        if x % 3 == 0:
            c.set(x, 25, fl[3])
        if x % 5 == 1:
            c.set(x, 24, fl[4])
            c.set(x + 1, 25, ms[3])

    for rx, ry in [(9, 27), (28, 28), (39, 27)]:
        c.rect(rx, ry - 1, rx + 2, ry, st[3])
        c.set(rx, ry - 1, st[5])
        c.set(rx + 2, ry, st[1])

    post_xs = [5, 17, 32, 43]
    wire_ys = [9, 15, 21]

    # 2. Clean 45-deg 3/4 rear anchor guy-stakes behind end posts
    c.line(10, 24, 6, 12, tl[3])
    c.set(10, 25, kr[0])
    c.line(39, 24, 42, 12, tl[3])
    c.set(39, 25, kr[0])

    # 3. Three taut horizontal high-visibility orange/white poly-wire electric strands
    for wy in wire_ys:
        for x in range(5, 44):
            phase = (x + wy) % 4
            if phase == 0:
                col = orng[4]
            elif phase == 1:
                col = wh[6]
            elif phase == 2:
                col = orng[3]
            else:
                col = cw[3]
            c.set(x, wy, col)

    # 4. Four slim blue FRP fiberglass electric-fence posts + yellow insulator clips
    for px_x in post_xs:
        for y in range(5, 28):
            c.set(px_x - 1, y, bl[0])
            c.set(px_x, y, bl[4])
            c.set(px_x + 1, y, bl[2])
        c.set(px_x - 1, 4, bl[1])
        c.set(px_x, 4, wh[6])
        c.set(px_x + 1, 4, cw[4])
        for wy in wire_ys:
            c.set(px_x, wy, yl[5])
            c.set(px_x + 1, wy, yl[3])
            c.set(px_x + 2, wy, kr[1])
        c.hline(px_x + 1, px_x + 4, 28, kr[0])

    # 5. Compact 3/4 Solar Pulse-Energizer Control Box on Post #2 (x=14..20, y=4..12)
    c.rect(14, 4, 20, 7, tl[1])
    c.rect(15, 5, 19, 6, gl[3])
    c.set(15, 5, gl[5])
    c.set(16, 5, gl[6])
    c.set(17, 6, gl[5])
    c.set(18, 5, bl[2])
    c.rect(14, 8, 20, 12, tl[3])
    c.vline(14, 8, 12, tl[1])
    c.vline(20, 8, 12, tl[0])
    c.hline(14, 20, 12, tl[0])
    c.set(16, 9, rd[4])
    c.set(18, 9, yl[4])
    c.hline(15, 19, 11, tl[2])
    c.set(20, 13, rd[3])
    c.set(20, 14, rd[4])

    # 6. Vivid Yellow Warning Placard ("電気さく 危険") hanging from top wire (x=21..30, y=10..16)
    c.set(23, 9, tl[4])
    c.set(28, 9, tl[4])
    c.rect(21, 10, 30, 16, yl[4])
    c.hline(21, 30, 10, yl[0])
    c.hline(21, 30, 16, yl[0])
    c.vline(21, 10, 16, yl[0])
    c.vline(30, 10, 16, orng[0])
    c.hline(22, 29, 11, yl[5])
    # Bold crimson lightning bolt on right + dark boar/text mark on left
    c.set(28, 11, rd[4])
    c.set(27, 12, rd[4])
    c.set(28, 12, rd[3])
    c.set(28, 13, rd[4])
    c.set(27, 14, rd[4])
    c.set(26, 15, rd[3])
    # Mini dark wild-boar / warning bars silhouette on left side of yellow placard!
    c.rect(23, 13, 25, 14, kr[0])
    c.set(22, 14, kr[1])  # snout
    c.set(24, 12, kr[0])  # ear/back
    c.set(23, 15, kr[0])
    c.set(25, 15, kr[0])

    # 7. Wild weeds at base
    for wx, wh_h in [(11, 5), (12, 7), (25, 5), (36, 6), (37, 4)]:
        for dy in range(wh_h):
            c.set(wx, 27 - dy, fl[4] if dy >= wh_h - 2 else fl[2])

    c.save("jp-j01-boar-electric-fence")


# ==============================================================================
# 10. jp-j01-pinwheel-stakes (32x16, 2x1, Form-Class C)
# Two bright pinwheel-spinner mole-deterrent stakes (red/white & blue/yellow)
# planted along a mossy grassy field ridge.
# ==============================================================================
def gen_pinwheel_stakes() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    cd = P["cedar"]
    fl = P["foliage"]
    ms = P["moss"]
    st = P["stone"]

    draw_grass_clod(c, 8, 14, half_w=5)
    draw_grass_clod(c, 23, 14, half_w=5)
    c.set(15, 14, ms[2])
    c.set(16, 14, st[3])
    c.set(16, 13, st[4])
    c.set(17, 14, fl[0])

    # Stake #1 (x=8, y=7..13) — Festive Red & White Pinwheel (+ curved 4-vane windmill swirl!)
    for y in range(7, 14):
        c.set(7, y, cd[1])
        c.set(8, y, cd[5])
        c.set(9, y, cd[2])

    cx1, cy1 = 8, 5
    # Top Red Vane (curving up and curling left at tip, cleanly separated from right vane!)
    for px_x, px_y, col in [
        (8, 4, rd[3]), (8, 3, rd[4]), (8, 2, rd[5]), (8, 1, rd[4]),
        (7, 1, rd[5]), (6, 1, rd[4]), (6, 2, rd[3]), (7, 2, rd[5]), (7, 3, rd[4]),
        (7, 0, rd[0]), (8, 0, rd[0]), (5, 1, rd[0]),
    ]:
        c.set(px_x, px_y, col)
    # Bottom Red Vane (curving down and curling right at tip)
    for px_x, px_y, col in [
        (8, 6, rd[3]), (8, 7, rd[4]), (8, 8, rd[4]), (8, 9, rd[3]),
        (9, 9, rd[4]), (10, 9, rd[3]), (10, 8, rd[2]), (9, 8, rd[4]), (9, 7, rd[3]),
        (8, 10, rd[0]), (9, 10, rd[0]), (11, 9, rd[0]),
    ]:
        c.set(px_x, px_y, col)
    # Left White Vane (curving left and curling down at tip)
    for px_x, px_y, col in [
        (7, 5, wh[5]), (6, 5, wh[6]), (5, 5, wh[6]), (4, 5, wh[5]),
        (4, 6, wh[6]), (4, 7, cw[4]), (5, 7, cw[3]), (5, 6, wh[5]), (6, 6, cw[4]),
        (3, 5, cw[1]), (3, 6, cw[1]), (4, 8, cw[1]),
    ]:
        c.set(px_x, px_y, col)
    # Right White Vane (curving right and curling up at tip)
    for px_x, px_y, col in [
        (9, 5, wh[5]), (10, 5, wh[6]), (11, 5, wh[5]), (12, 5, wh[4]),
        (12, 4, wh[6]), (12, 3, cw[4]), (11, 3, cw[3]), (11, 4, wh[6]), (10, 4, cw[4]),
        (13, 4, cw[1]), (13, 5, cw[1]), (12, 2, cw[1]),
    ]:
        c.set(px_x, px_y, col)
    # Bright yellow center hub bead
    c.set(cx1, cy1, yl[5])

    # Stake #2 (x=23, y=8..13) — Sky Blue & Sunny Yellow Pinwheel (X-diagonal rotation swirl!)
    for y in range(8, 14):
        c.set(22, y, cd[1])
        c.set(23, y, cd[5])
        c.set(24, y, cd[2])

    cx2, cy2 = 23, 6
    # Upper-left diagonal blade (Sky Blue)
    for px_x, px_y, col in [
        (22, 5, bl[4]), (21, 4, bl[5]), (20, 3, gl[5]), (19, 2, gl[6]), (18, 3, bl[4]),
        (21, 5, bl[4]), (20, 4, bl[5]), (19, 4, bl[3]), (21, 3, bl[2]), (20, 2, bl[1]), (18, 2, bl[1]),
    ]:
        c.set(px_x, px_y, col)
    # Lower-right diagonal blade (Sky Blue)
    for px_x, px_y, col in [
        (24, 7, bl[4]), (25, 8, bl[4]), (26, 9, bl[5]), (27, 10, bl[3]), (28, 9, bl[2]),
        (25, 7, bl[3]), (26, 8, bl[4]), (27, 8, bl[2]), (25, 9, bl[2]), (26, 10, bl[0]), (27, 11, bl[0]),
    ]:
        c.set(px_x, px_y, col)
    # Upper-right diagonal blade (Sunny Yellow)
    for px_x, px_y, col in [
        (24, 5, yl[4]), (25, 4, yl[5]), (26, 3, yl[5]), (27, 2, yl[4]), (26, 1, yl[3]),
        (24, 4, yl[5]), (25, 3, yl[5]), (25, 2, yl[4]), (26, 4, yl[2]), (27, 3, yl[1]), (27, 1, yl[0]),
    ]:
        c.set(px_x, px_y, col)
    # Lower-left diagonal blade (Sunny Yellow)
    for px_x, px_y, col in [
        (22, 7, yl[4]), (21, 8, yl[4]), (20, 9, yl[5]), (19, 10, yl[4]), (20, 11, yl[2]),
        (22, 8, yl[3]), (21, 9, yl[4]), (21, 10, yl[3]), (20, 8, yl[2]), (19, 9, yl[1]), (19, 11, yl[0]),
    ]:
        c.set(px_x, px_y, col)
    # Crimson center hub bead
    c.set(cx2, cy2, rd[4])

    c.save("jp-j01-pinwheel-stakes")


# ==============================================================================
# Labeled 4x Nearest-Neighbor QA Contact Sheet Generator
# ==============================================================================
ITEMS = [
    ("jp-j01-scarecrow-classic", 1, 2),
    ("jp-j01-scarecrow-raincoat", 1, 2),
    ("jp-j01-scarecrow-sailor", 1, 2),
    ("jp-j01-scarecrow-broken", 2, 2),
    ("jp-j01-scarecrow-pair", 2, 2),
    ("jp-j01-bird-cd-line", 3, 1),
    ("jp-j01-bird-balloon-eye", 2, 2),
    ("jp-j01-crow-net-frame", 3, 2),
    ("jp-j01-boar-electric-fence", 3, 2),
    ("jp-j01-pinwheel-stakes", 2, 1),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 240
    cell_h = 200
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J01 (j01_inaka_farm) / Batch j01_b01 - 4x Nearest-Neighbor QA Contact Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4], fill=(44, 50, 60, 255), outline=(74, 84, 98, 255))

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 22 + (136 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 96, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 86, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(90, 120, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(90, 120, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        sheet.paste(stage.resize(sprite.size, Image.Resampling.NEAREST), (x0 + cell_w - sprite.width - 12, y0 + 10))
        sheet.alpha_composite(sprite, (x0 + cell_w - sprite.width - 12, y0 + 10))

        short_label = name.replace("jp-j01-", "")
        draw.text((x0 + 10, y0 + cell_h - 34), f"{idx+1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text((x0 + 10, y0 + cell_h - 19), f"{tw}x{th} ({tw*16}x{th*16}px) | Class C", fill=(168, 184, 196, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_scarecrow_classic()
    gen_scarecrow_raincoat()
    gen_scarecrow_sailor()
    gen_scarecrow_broken()
    gen_scarecrow_pair()
    gen_bird_cd_line()
    gen_bird_balloon_eye()
    gen_crow_net_frame()
    gen_boar_electric_fence()
    gen_pinwheel_stakes()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
