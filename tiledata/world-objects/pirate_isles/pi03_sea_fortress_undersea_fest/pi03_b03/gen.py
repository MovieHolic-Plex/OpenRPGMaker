#!/usr/bin/env python3
"""1-Pass pixel-art generator for Pirate Isles PI03 batch pi03_b03.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b03
Title: 해적 항구 축제·가면무도회·럼주연회·해적 공연무대 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm festive top-left lighting)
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


def draw_oak_barrel(c: Canvas, cx: int, y_top: int, y_bot: int, rx: int) -> None:
    """Draw a 3/4 oak rum barrel with iron hoops."""
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    stl = R["steel"]
    cy = (y_top + y_bot) // 2
    ry = (y_bot - y_top) * 0.48
    c.ellipse(cx, cy + 1, rx, ry, dw[2])
    c.ellipse(cx, cy, rx, ry, wd[3])
    c.ellipse(cx - 1, cy, max(1.5, rx - 1.5), max(2.0, ry - 0.5), wd[4])
    for vx in range(cx - rx + 2, cx + rx - 1, 2):
        c.vline(vx, y_top + 3, y_bot - 2, dw[2] if vx > cx else wd[2])
    c.hline(cx - rx + 1, cx + rx - 1, y_top + 4, stl[3])
    c.hline(cx - rx + 1, cx + rx - 1, y_bot - 3, stl[2])
    c.ellipse(cx, y_top + 2, rx - 1, 2.0, cd[4])
    c.ellipse(cx, y_top + 2, max(1.0, rx - 2), 1.2, cd[5])


# ---------------------------------------------------------------------------
# 1. pi-w03-fst-stg (5x3 = 80x48, formClass C)
# Timber pirate harbor festival performance stage strung with glowing warm lanterns, barrels, and crimson drapes.
# ---------------------------------------------------------------------------
def make_fst_stg() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    cr = R["cream"]
    sw = R["straw"]
    st = R["stone"]
    wh = R["white"]

    # Rear Stage Backdrop Timber Frame & Dark Curtain Recess (x=9..70, y=5..26)
    c.rect(11, 7, 68, 25, dw[1])
    # Top ship-spar crossbeam (x=7..72, y=5..7)
    c.rect(7, 5, 72, 7, wd[4])
    c.hline(7, 72, 5, cd[5])
    # Left & right ship-mast stage pillars (x=9..11 and x=68..70, y=4..32)
    for px0 in (9, 68):
        c.rect(px0, 3, px0 + 2, 32, wd[4])
        c.vline(px0, 3, 32, cd[5])
        c.hline(px0, px0 + 2, 3, yl[4])

    # Crimson Velvet Stage Curtains gathered with gold tie-backs on left & right
    c.poly([(12, 7), (26, 7), (20, 17), (23, 25), (12, 25)], rd[3])
    c.vline(14, 7, 25, rd[4])
    c.vline(18, 7, 25, rd[2])
    c.hline(12, 20, 17, yl[4])
    c.poly([(67, 7), (53, 7), (59, 17), (56, 25), (67, 25)], rd[2])
    c.vline(64, 7, 25, rd[3])
    c.vline(60, 7, 25, rd[1])
    c.hline(59, 67, 17, yl[4])

    # Central Jolly Roger Pirate Festival Banner (x=31..48, y=8..22)
    c.rect(31, 8, 48, 21, kr[1])
    c.frame(31, 8, 48, 21, yl[3])
    # Grinning white skull & crossed golden cutlasses on Jolly Roger banner
    c.line(34, 19, 45, 11, yl[4])
    c.line(45, 19, 34, 11, yl[4])
    c.rect(38, 11, 41, 15, cr[6])
    c.hline(37, 42, 12, cr[6])
    c.px(38, 13, kr[0])
    c.px(41, 13, kr[0])
    c.hline(38, 41, 16, cr[4])

    # 3/4 Elevated Planked Timber Performance Stage Deck (top plane y=24..34, front facade y=35..43)
    c.poly([(8, 24), (71, 24), (75, 34), (4, 34)], fw[3])
    c.hline(8, 71, 24, cd[5])
    # Perspective deck plank seams
    for py in (26, 29, 32):
        c.hline(7, 72, py, fw[2])
    for px0 in range(14, 68, 9):
        c.line(px0, 24, px0 + (px0 - 40) // 6, 34, fw[4])
    c.hline(4, 75, 34, cd[5])

    # Front Stage Skirt with Festive Crimson-and-Gold Scalloped Bunting Swags (x=4..75, y=35..43)
    c.rect(5, 35, 74, 43, wd[2])
    c.hline(5, 74, 43, dw[1])
    for sx0 in (7, 19, 50, 62):
        c.poly([(sx0, 35), (sx0 + 10, 35), (sx0 + 7, 40), (sx0 + 3, 40)], rd[3])
        c.hline(sx0 + 2, sx0 + 8, 40, yl[4])
        c.px(sx0 + 5, 41, yl[4])

    # Central Wooden Stage Steps jutting forward (x=33..46, y=35..44)
    c.rect(33, 35, 46, 37, cd[4])
    c.hline(33, 46, 35, cd[5])
    c.rect(32, 38, 47, 40, fw[3])
    c.hline(32, 47, 38, cd[5])
    c.rect(31, 41, 48, 44, wd[3])
    c.hline(31, 48, 41, cd[4])

    # Flanking Oak Rum Barrels & Stage Footlights at Left & Right Stage Wings
    draw_oak_barrel(c, 10, 23, 35, 4)
    draw_oak_barrel(c, 16, 25, 35, 3)
    draw_oak_barrel(c, 69, 23, 35, 4)
    # Small brass footlight shells along front deck lip
    lantern_spots: list[tuple[int, int]] = []
    for fx in (23, 31, 48, 56):
        c.rect(fx - 1, 33, fx + 1, 34, yl[3])
        lantern_spots.append((fx, 33))

    # Overhead Festooned Rope Garland with 6 Warm Hanging Festival Lanterns (y=7..14)
    for x in range(11, 69):
        t = (x - 11) / 57.0
        sag = int(round(7 + 3.5 * math.sin(t * math.pi * 2.0) ** 2))
        c.px(x, sag, sw[4])
    for lx in (17, 25, 33, 46, 54, 62):
        c.rect(lx - 1, 10, lx + 1, 13, og[3])
        c.hline(lx - 1, lx + 1, 9, dw[2])
        lantern_spots.append((lx, 11))

    c.shadow_under(5, 74, 44, 45, st[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE WARM GLOWING LANTERN & FOOTLIGHT HIGHLIGHTS (STRICT RULE 3)
    for lx, ly in lantern_spots:
        c.px(lx, ly, wh[6])
        c.px_if_opaque(lx - 1, ly, yl[5])
        c.px_if_opaque(lx + 1, ly, og[5])
        if ly < 20:
            c.px_if_opaque(lx, ly + 1, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-fst-arc (4x3 = 64x48, formClass C)
# Crossed-oar harbor festival archway festooned with colorful nautical pennants and glowing paper lanterns.
# ---------------------------------------------------------------------------
def make_fst_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    sw = R["straw"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]

    # Weighted Rum-Barrel & Coiled-Rope Anchor Bases on Left (x=6..15) & Right (x=48..57), y=31..44
    draw_oak_barrel(c, 10, 31, 44, 5)
    draw_oak_barrel(c, 53, 31, 44, 5)
    # Coiled hemp rope collars at barrel tops
    c.ellipse(10, 32, 3.5, 1.5, sw[4])
    c.ellipse(53, 32, 3.5, 1.5, sw[4])

    # Twin Tall Ship-Timber Arch Pillars (left x=9..11, right x=52..54, y=10..33)
    for px0 in (9, 52):
        c.rect(px0, 10, px0 + 2, 33, wd[4])
        c.vline(px0, 10, 33, cd[5])
        c.vline(px0 + 2, 10, 33, dw[2])

    # GIANT CROSSED WOODEN SHIP OARS forming the festive harbor arch crown (x=5..58, y=4..18)
    # Left-to-right oar (blade at top-right x=48..58, y=4..9; shaft down to left post x=7, y=17)
    c.line(7, 17, 48, 7, cd[4])
    c.line(7, 18, 48, 8, wd[3])
    c.poly([(47, 6), (57, 4), (58, 8), (48, 9)], cd[5])
    c.vline(53, 5, 8, rd[3])
    c.vline(55, 5, 8, rd[4])

    # Right-to-left oar (blade at top-left x=5..15, y=4..9; shaft down to right post x=56, y=17)
    c.line(56, 17, 15, 7, cd[5])
    c.line(56, 18, 15, 8, wd[3])
    c.poly([(16, 6), (6, 4), (5, 8), (15, 9)], cd[5])
    c.vline(9, 5, 8, rd[4])
    c.vline(11, 5, 8, rd[3])

    # Central Ship's Helm Wheel Medallion at the Oar Crossing Apex (cx=31.5, cy=11, r=5)
    c.ellipse(31.5, 11, 4.8, 4.8, wd[3])
    c.ellipse(31.5, 11, 3.5, 3.5, cd[5])
    c.ellipse(31.5, 11, 2.0, 2.0, yl[4])
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        hx = int(round(31.5 + 5.8 * math.cos(ang)))
        hy = int(round(11.0 + 5.8 * math.sin(ang)))
        c.px(hx, hy, cd[5])

    # Sagging Festoon Rope Garland + Colorful Nautical Pennants (x=11..52, y=13..22)
    pennant_ramps = [rd, yl, tl, cr, bl, og]
    p_idx = 0
    for x in range(12, 52):
        t = (x - 12) / 39.0
        ry = int(round(14 + 5.0 * math.sin(t * math.pi)))
        c.px(x, ry, sw[4])
        if (x - 13) % 5 == 0 and x <= 48:
            pr = pennant_ramps[p_idx % len(pennant_ramps)]
            p_idx += 1
            c.poly([(x, ry + 1), (x + 3, ry + 1), (x + 1, ry + 5)], pr[4])
            c.px(x + 2, ry + 2, pr[3])

    # Five Glowing Paper Festival Lanterns hanging below the archway & posts (leave y=24..44 clear!)
    lanterns = [
        (7, 22, rd),
        (17, 19, og),
        (31, 21, yl),
        (46, 19, og),
        (56, 22, rd),
    ]
    for lx, ly, lr in lanterns:
        c.vline(lx, ly - 3, ly - 2, sw[3])
        c.ellipse(lx, ly, 2.2, 2.5, lr[3])
        c.hline(lx - 1, lx + 1, ly - 2, dw[2])
        c.hline(lx - 1, lx + 1, ly + 2, yl[4])

    c.shadow_under(5, 16, 44, 45, st[0])
    c.shadow_under(47, 58, 44, 45, st[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE WARM GLOWING PAPER LANTERN CORES (STRICT RULE 3)
    for lx, ly, _lr in lanterns:
        c.px(lx, ly, wh[6])
        c.px(lx - 1, ly, yl[5])
        c.px(lx + 1, ly, og[5])
        c.px(lx, ly - 1, yl[5])
    c.px_if_opaque(31, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-fst-tbl (4x2 = 64x32, formClass B)
# Long celebratory wooden pirate banquet table piled with roasted pig, tropical fruits, and foaming tankards.
# ---------------------------------------------------------------------------
def make_fst_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    gn = R["green"]
    fl = R["foliage"]
    cw = R["coolwhite"]
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]

    # 3/4 Long Planked Pirate Banquet Table (top plane y=12..20, front apron & legs y=21..28)
    c.poly([(6, 12), (57, 12), (60, 20), (3, 20)], fw[3])
    c.hline(6, 57, 12, cd[5])
    c.hline(5, 58, 16, fw[2])
    c.hline(3, 60, 20, cd[4])
    # Table front apron & sturdy X-braced trestle legs
    c.rect(4, 21, 59, 23, wd[3])
    c.hline(4, 59, 21, dw[2])
    for lx in (7, 29, 53):
        c.rect(lx, 24, lx + 3, 28, wd[3])
        c.vline(lx, 24, 28, cd[4])

    # Festive Crimson & Gold Table Runner draped across table center & front lip (x=21..42, y=12..26)
    c.poly([(22, 12), (41, 12), (42, 20), (21, 20)], rd[3])
    c.rect(21, 20, 42, 25, rd[2])
    c.vline(22, 12, 25, yl[4])
    c.vline(41, 12, 25, yl[3])
    c.hline(21, 42, 25, yl[4])

    # CENTERPIECE: Silver Platter with Glazed Whole Roasted Banquet Pig (x=23..40, y=6..18)
    c.ellipse(31.5, 16, 8.5, 2.8, cw[4])
    c.ellipse(31.5, 15.5, 7.2, 2.0, fl[4])  # bed of green parsley/herbs
    # Plump glazed golden-brown roast pig body
    c.ellipse(32, 12.5, 5.8, 3.6, rt[3])
    c.ellipse(31.5, 11.8, 4.5, 2.6, og[3])
    c.ellipse(31, 11.0, 3.0, 1.6, og[4])
    # Pig head & bright red apple in mouth on left (x=24..28, y=10..15)
    c.ellipse(26.5, 13, 2.4, 2.2, rt[4])
    c.px(26, 10, rt[5])  # ear
    c.rect(24, 13, 25, 14, rd[4])  # red apple!
    c.px(24, 13, rd[5])
    # Crisp curly tail & tucked hind hock on right
    c.px(38, 12, og[4])
    c.px(39, 11, yl[4])

    # LEFT SPREAD: Tropical Fruit Platter (Pineapple, Bananas, Pomegranates) + Green Rum Bottle (x=7..20, y=6..18)
    # Dark green glass rum bottle at back-left (x=8..11, y=6..15)
    c.rect(8, 10, 11, 15, fl[2])
    c.vline(8, 10, 15, fl[4])
    c.rect(9, 7, 10, 9, fl[3])
    c.px(9, 6, cd[4])  # cork
    c.rect(9, 12, 10, 13, cr[5])  # rum label
    # Wooden bowl overflowing with pineapple, golden bananas, and ruby fruit (x=12..20, y=10..18)
    c.ellipse(16, 16.5, 4.5, 2.2, wd[3])
    c.ellipse(15, 14, 2.5, 2.2, og[4])  # pineapple body
    c.px(14, 14, yl[5])
    # Spiky green pineapple crown
    c.px(14, 11, gn[4])
    c.px(15, 10, gn[5])
    c.px(16, 11, gn[3])
    # Curved yellow bananas & red mango
    c.hline(16, 19, 15, yl[4])
    c.px(17, 14, yl[5])
    c.rect(12, 15, 13, 16, rd[4])

    # RIGHT SPREAD: Trio of Foaming Ale Tankards, Golden Goblet & Roast Drumstick (x=43..57, y=8..19)
    for tx, ty in ((45, 11), (50, 9), (54, 12)):
        # Oak & brass tankard body
        c.rect(tx, ty + 2, tx + 2, ty + 6, wd[4])
        c.hline(tx, tx + 2, ty + 4, yl[4])
        c.px(tx + 3, ty + 3, wd[2])  # handle
        # Billowing white ale foam head!
        c.hline(tx, tx + 2, ty + 1, wh[6])
        c.px(tx + 1, ty, wh[6])
        c.px(tx, ty + 2, cr[5])
    # Golden captain's goblet at x=44, y=15..18
    c.rect(43, 15, 44, 16, yl[4])
    c.vline(43, 17, 18, yl[5])

    c.shadow_under(5, 58, 29, 29, st[0])
    c.outline_silhouette(ink)

    # Post-outline roast glaze & ale foam highlights
    c.px_if_opaque(30, 11, yl[5])
    c.px_if_opaque(43, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-fst-bar (4x3 = 64x48, formClass C)
# Thatched palm-leaf beach tiki bar stall stocked with glowing cocktail coconuts, rum bottles, and tiki masks.
# ---------------------------------------------------------------------------
def make_fst_bar() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    sw = R["straw"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    gl = R["glass"]
    gn = R["green"]
    fl = R["foliage"]
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]

    # Shaded Tiki Bar Interior & Bottle Shelf (x=9..54, y=15..26)
    c.rect(9, 15, 54, 26, dw[1])
    c.hline(10, 53, 21, cd[3])
    # Colorful tropical rum & liqueur bottles lining the back shelf
    bottles = [
        (13, og), (18, tl), (23, rd), (28, gn), (35, yl), (40, gl), (45, pk), (49, og),
    ]
    for bx, br in bottles:
        c.rect(bx, 17, bx + 2, 20, br[3])
        c.vline(bx, 17, 20, br[4])
        c.px(bx + 1, 16, br[5] if len(br) > 5 else br[4])

    # 3/4 Bamboo-Slatted Tiki Bar Counter (top plane y=24..31, bamboo reed front y=32..43)
    c.poly([(7, 24), (56, 24), (58, 31), (5, 31)], cd[4])
    c.hline(7, 56, 24, cd[5])
    c.hline(5, 58, 31, ch[6])
    # Vertical bamboo reed front panels
    c.rect(6, 32, 57, 43, sw[2])
    for bx in range(7, 57, 2):
        col_reed = ch[5] if (bx // 2) % 2 == 0 else sw[4]
        c.vline(bx, 33, 42, col_reed)
        if bx % 4 == 1:
            c.px(bx, 37, wd[2])  # bamboo node joint
    # Horizontal lashed bamboo trim rails across front counter
    c.hline(6, 57, 32, wd[3])
    c.hline(6, 57, 37, ch[4])
    c.hline(6, 57, 43, wd[2])

    # Cocktail Coconuts with Tiny Paper Umbrellas & Tapped Rum Keg on 3/4 Bar Top!
    for cx_c, umb_r in ((16, pk), (25, tl), (34, yl)):
        # Dark coconut shell + white coconut rim
        c.ellipse(cx_c, 28.5, 2.4, 1.8, dw[3])
        c.hline(cx_c - 1, cx_c + 1, 27, cr[6])
        # Tiny cocktail umbrella & straw
        c.px(cx_c + 1, 26, gn[5])
        c.hline(cx_c - 2, cx_c, 25, umb_r[4])
        c.px(cx_c - 1, 24, umb_r[5])
    # Horizontal tapped rum cask on right end of bar counter (x=42..51, y=23..29)
    c.rect(43, 24, 50, 29, wd[4])
    c.hline(43, 50, 24, cd[5])
    c.vline(45, 24, 29, R["steel"][3])
    c.vline(48, 24, 29, R["steel"][3])
    c.px(42, 27, yl[4])  # brass tap spigot

    # Bamboo Corner Posts & Carved Polynesian/Pirate Tiki Masks on Left (x=5..10) & Right (x=53..58)
    for mx, is_left in ((7, True), (55, False)):
        c.rect(mx, 14, mx + 2, 43, ch[5] if is_left else ch[4])
        # Carved wooden Tiki Mask mounted mid-post (y=19..28)
        c.rect(mx - 2, 19, mx + 3, 27, wd[3])
        c.vline(mx - 2, 19, 27, cd[4])
        # Feathered tiki headdress crown (y=17..19)
        c.px(mx - 2, 18, rd[4])
        c.px(mx, 17, tl[4])
        c.px(mx + 2, 18, yl[4])
        # Grinning tiki teeth
        c.hline(mx - 1, mx + 2, 25, cr[5])

    # SHAGGY LAYERED PALM-LEAF & GOLDEN THATCH TIKI ROOF (x=3..60, y=3..16)
    # 3 tiered overlapping shaggy straw/palm roof courses with jagged palm-frond eaves
    for y in range(4, 15):
        t = (y - 4) / 10.0
        xl = int(round(9 - 6 * t))
        xr = int(round(54 + 6 * t))
        for x in range(xl, xr + 1):
            streak = (x * 5 + y * 3) % 7
            if y <= 5:
                col = ch[6] if x < 34 else sw[4]
            elif y in (8, 11):
                col = sw[2]  # tier overlap shadow crease!
            elif streak in (0, 1):
                col = yl[4] if x < 38 else sw[4]
            elif streak in (2, 3, 4):
                col = sw[3] if x > 42 else ch[6]
            else:
                col = ch[4]
            c.px(x, y, col)
    # Bamboo ridge pole & fresh green palm leaf fronds splayed at ridge corners
    c.hline(9, 54, 3, ch[7])
    c.line(9, 4, 5, 7, gn[4])
    c.line(11, 4, 6, 9, fl[4])
    c.line(54, 4, 58, 7, gn[3])
    c.line(52, 4, 57, 9, fl[3])
    # Shaggy serrated palm-thatch fringe hanging at y=15..16
    for x in range(3, 61):
        drop = 2 if (x % 3 != 0) else 1
        for dy in range(1, drop + 1):
            c.px(x, 14 + dy, sw[4] if (x % 2 == 0 and dy == 1) else ch[4])

    # Warm tiki string-light bulbs under front thatch eave (y=16..17)
    bulb_xs = [15, 22, 29, 36, 43, 49]
    for bx in bulb_xs:
        c.rect(bx, 16, bx + 1, 17, og[4])

    c.shadow_under(5, 58, 44, 45, st[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOWING TIKI STRING LIGHTS & TIKI MASK EYES (STRICT RULE 3)
    for bx in bulb_xs:
        c.px(bx, 16, wh[6])
        c.px(bx + 1, 17, yl[5])
    # Glowing turquoise & amber tiki mask eyes
    c.px(6, 22, gl[6])
    c.px(9, 22, gl[6])
    c.px(54, 22, og[5])
    c.px(57, 22, og[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-fst-whe (2x3 = 32x48, formClass B)
# Colorful painted wooden harbor carnival fortune wheel on tripod stand with gold-and-skull wedges.
# ---------------------------------------------------------------------------
def make_fst_whe() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    nv = R["navy"]
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]

    # Heavy Splayed Timber A-Frame Stand & Weighted Base Crossbar (x=5..26, y=28..44)
    c.rect(5, 42, 26, 44, wd[3])
    c.hline(5, 26, 42, cd[5])
    # Left, right, and rear tripod legs rising to wheel axle (cx=15.5, cy=18.5)
    c.line(7, 42, 14, 20, cd[5])
    c.line(8, 42, 15, 20, wd[4])
    c.line(9, 42, 15, 22, wd[3])
    c.line(24, 42, 17, 20, wd[3])
    c.line(23, 42, 16, 20, dw[3])
    c.vline(15, 30, 41, dw[2])  # rear center strut
    c.hline(9, 22, 36, wd[4])
    c.hline(9, 22, 37, dw[2])
    # Tall rear pointer post rising behind wheel to top clicker arch (x=15..16, y=3..7)
    c.rect(14, 3, 17, 6, wd[4])
    c.hline(14, 17, 3, yl[4])

    # PAINTED CARNIVAL FORTUNE WHEEL (cx=15.5, cy=18.5, r=11.5 -> x=4..27, y=7..30)
    cx, cy = 15.5, 18.5
    wedge_ramps = [rd, yl, tl, cr, nv, og, rd, tl]
    for y in range(7, 31):
        for x in range(4, 28):
            dx = x - cx
            dy = y - cy
            r = math.sqrt(dx * dx + dy * dy)
            if r > 11.6:
                continue
            if r > 9.6:
                # Mahogany & gilded wooden outer wheel rim
                col = cd[5] if (dx + dy < 0) else (wd[3] if dx < 4 else dw[2])
            else:
                ang = math.atan2(dy, dx) + math.pi  # 0..2pi
                w_idx = int(ang / (2.0 * math.pi) * 8.0) % 8
                wr = wedge_ramps[w_idx]
                # Spoke divider lines between wedges
                spoke_mod = abs((ang / (2.0 * math.pi) * 8.0) - round(ang / (2.0 * math.pi) * 8.0))
                if spoke_mod < 0.045 and r > 2.5:
                    col = cd[4]
                else:
                    col = wr[4] if (dx + dy < 1) else wr[3]
            c.px(x, y, col)

    # Skull & gold-prize icons painted inside alternating wedges
    c.rect(15, 10, 16, 11, cr[6])  # top wedge skull pip
    c.rect(21, 18, 22, 19, yl[5])  # right wedge gold pip
    c.rect(9, 18, 10, 19, yl[5])   # left wedge gold pip
    c.rect(15, 25, 16, 26, cr[5])  # bottom wedge skull pip

    # 12 Brass Clicker Pegs studded around outer wheel rim
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        px0 = int(round(cx + 11.0 * math.cos(ang)))
        py0 = int(round(cy + 11.0 * math.sin(ang)))
        c.px(px0, py0, yl[5] if py0 < 19 else yl[3])

    # Central Gilded Brass Wheel Hub & Red Leather Clicker Flap at Top (y=5..8)
    c.ellipse(cx, cy, 2.6, 2.6, yl[3])
    c.ellipse(cx - 0.3, cy - 0.3, 1.5, 1.5, yl[5])
    # Top pointer clapper pointing down at winning top wedge
    c.poly([(14, 5), (17, 5), (15.5, 9)], rd[4])
    c.hline(14, 17, 5, yl[5])

    c.shadow_under(5, 26, 45, 45, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 18, wh[6])
    c.px_if_opaque(15, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-fst-fwr (2x2 = 32x32, formClass B)
# Wooden harbor celebration fireworks rack loaded with crimson-and-gold paper skyrocket tubes.
# ---------------------------------------------------------------------------
def make_fst_fwr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    nv = R["navy"]
    cr = R["cream"]
    sw = R["straw"]
    stl = R["steel"]
    st = R["stone"]
    wh = R["white"]

    # SKYROCKETS fanning upward (drawn BEFORE front crate rail so guide sticks seat inside rack!)
    # Each rocket: (x_base, x_tip, y_tip, body_ramp, stripe_ramp)
    rockets = [
        (8, 6, 6, rd, yl),
        (12, 11, 4, nv, yl),
        (16, 16, 3, rd, cr),
        (20, 21, 4, tl, yl),
        (24, 26, 6, og, rd),
    ]
    for xb, xt, yt, br, sr in rockets:
        # Bamboo guide stick plunging down into wooden launch crate
        c.line(xb, 20, xt, yt + 3, sw[4])
        # Paper skyrocket body cylinder (length ~7px, width 3px)
        dx_s = 0 if xt == xb else (1 if xt > xb else -1)
        for step in range(3, 9):
            rx = xt - (dx_s if step > 6 else 0)
            ry = yt + step
            stripe = (step % 2 == 0)
            c.px(rx - 1, ry, sr[4] if stripe else br[4])
            c.px(rx, ry, sr[3] if stripe else br[3])
            c.px(rx + 1, ry, br[2])
        # Pointed conical rocket nose-cone at (xt, yt..yt+2)
        c.px(xt, yt, yl[5])
        c.hline(xt - 1, xt + 1, yt + 1, rd[4] if br != rd else yl[4])
        c.hline(xt - 2, xt + 2, yt + 2, rd[3] if br != rd else yl[3])

    # 3/4 Slotted Timber Fireworks Launch Crate & A-Brace (x=5..26, y=16..28)
    # Crate interior top grid (dark slots holding rockets)
    c.poly([(7, 16), (24, 16), (26, 20), (5, 20)], dw[1])
    c.hline(7, 24, 16, cd[5])
    for gx in (10, 14, 18, 22):
        c.vline(gx, 16, 20, cd[4])
    c.hline(6, 25, 18, cd[4])
    c.hline(5, 26, 20, cd[5])

    # Crate front wooden facade with crimson danger band & golden starburst emblem (y=21..28)
    c.rect(5, 21, 26, 28, wd[3])
    c.rect(6, 23, 25, 26, rd[3])
    # Iron corner reinforcement brackets
    for ix in (5, 25):
        c.vline(ix, 21, 28, stl[3])
        c.px(ix, 21, stl[5])
        c.px(ix, 27, stl[4])
    # Golden starburst stencil on front red band
    c.hline(14, 17, 24, yl[4])
    c.vline(15, 23, 25, yl[5])
    c.px(16, 25, og[4])

    # Braided master fuse trailing out of front-right corner slot with active spark!
    c.line(23, 19, 28, 22, sw[4])
    c.px(28, 23, og[4])

    c.shadow_under(5, 26, 29, 29, st[0])
    c.outline_silhouette(ink)

    # Post-outline live fuse spark & golden rocket tip glints
    c.px(28, 23, wh[6])
    c.px_if_opaque(27, 22, og[5])
    c.px_if_opaque(16, 3, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-fst-msk (3x2 = 48x32, formClass B)
# Festive draped table showcasing gilded carnival feathered masks, plumed tricorn hats, and silk sashes.
# ---------------------------------------------------------------------------
def make_fst_msk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    nv = R["navy"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]

    # 3/4 Draped Velvet Merchant Showcase Table (top plane y=14..20, royal navy & crimson front swags y=21..28)
    c.poly([(6, 14), (41, 14), (44, 20), (3, 20)], nv[3])
    c.hline(6, 41, 14, nv[4])
    c.hline(3, 44, 20, yl[4])
    # Front velvet skirt + wooden legs peeking at corners
    c.rect(4, 21, 43, 27, nv[2])
    c.rect(5, 26, 7, 28, wd[3])
    c.rect(40, 26, 42, 28, wd[3])
    # Scalloped crimson silk swags & gold fringe along table front
    for sx0 in (6, 19, 31):
        c.poly([(sx0, 21), (sx0 + 10, 21), (sx0 + 7, 25), (sx0 + 3, 25)], rd[3])
        c.hline(sx0 + 2, sx0 + 8, 25, yl[4])
        c.px(sx0 + 5, 26, yl[5])

    # Flowing Emerald/Teal & Gold Silk Sash cascading over front-right table corner (x=35..43, y=15..27)
    c.poly([(36, 15), (41, 15), (43, 26), (38, 26)], tl[3])
    c.line(37, 15, 39, 26, tl[4])
    c.hline(38, 43, 26, yl[4])

    # LEFT ITEM (x=7..16, y=5..18): Gilded Feathered Masquerade Mask on Wooden T-Stand
    c.vline(11, 13, 18, cd[4])
    c.hline(9, 13, 18, cd[5])
    # Fanning teal & pink carnival plume feathers rising above mask (y=5..11)
    c.poly([(8, 11), (7, 6), (10, 9)], tl[4])
    c.poly([(11, 10), (11, 4), (13, 9)], pk[4])
    c.poly([(13, 11), (15, 6), (14, 11)], yl[4])
    # Gilded butterfly domino mask face (x=8..14, y=10..14)
    c.rect(8, 11, 14, 13, yl[4])
    c.hline(9, 13, 10, yl[5])
    c.px(9, 12, ink)   # left eye hole
    c.px(13, 12, ink)  # right eye hole

    # CENTER HERO ITEM (x=18..30, y=5..18): Plumed Captain's Tricorn Hat on Velvet Cushion
    # Crimson velvet display cushion
    c.ellipse(24, 17, 5.5, 2.0, rd[3])
    c.hline(20, 28, 16, rd[4])
    # Sweeping scarlet & gold ostrich plume curving over tricorn crown (x=23..31, y=4..10)
    c.poly([(22, 9), (26, 4), (31, 6), (28, 10)], rd[4])
    c.hline(25, 29, 5, rd[5])
    # Black-cocked Tricorn Hat with crisp Gold Lace Brim & Cockade (x=18..30, y=8..15)
    c.poly([(18, 13), (24, 8), (30, 13), (27, 15), (21, 15)], kr[1])
    c.line(18, 13, 24, 8, yl[4])
    c.line(24, 8, 30, 13, yl[4])
    c.hline(20, 28, 14, yl[5])
    c.px(22, 11, yl[5])  # gold cockade button

    # RIGHT ITEM (x=32..41, y=7..17): White & Crimson Harlequin Beaked Carnival Mask on Stand
    c.vline(36, 13, 17, cd[4])
    c.hline(34, 38, 17, cd[5])
    # Plume & white-gold beaked Venetian mask
    c.line(37, 9, 40, 5, og[4])
    c.line(38, 9, 41, 6, rd[4])
    c.ellipse(36, 11.5, 3.2, 2.4, cr[6])
    c.px(35, 11, ink)
    c.px(38, 11, ink)
    c.hline(33, 35, 12, yl[4])  # gilded beak tip pointing left

    c.shadow_under(4, 43, 28, 29, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(11, 11, wh[6])
    c.px_if_opaque(22, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-fst-keg (3x2 = 48x32, formClass B)
# Timber A-frame spit roasting a golden-brown festival luau pig over glowing crimson charcoal pit.
# ---------------------------------------------------------------------------
def make_fst_keg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    st = R["stone"]
    fg = R["flagstone"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    stl = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    wh = R["white"]

    # 3/4 Cobblestone Beach Fire Trench & Glowing Charcoal Bed (x=8..39, y=20..28)
    c.ellipse(23.5, 24, 15.5, 4.2, fg[2])
    c.ellipse(23.5, 23.5, 13.0, 3.0, kr[1])
    # Glowing crimson-orange charcoal ember bed inside stone ring
    c.ellipse(23.5, 23.8, 11.2, 2.2, rd[2])
    c.ellipse(23.5, 23.8, 8.8, 1.6, og[3])
    # Individual rounded cobble stones ringing the front & back lip of the fire pit
    for sx in range(10, 38, 4):
        c.ellipse(sx, 21, 2.0, 1.3, st[3])
    for sx in range(9, 39, 4):
        c.ellipse(sx, 26.5, 2.3, 1.5, st[4] if sx < 26 else st[2])
        c.px(sx - 1, 26, fg[5])

    # Horizontal Iron Spit Rod spanning from left A-frame to right hand-crank (x=6..44, y=13)
    c.hline(7, 43, 13, stl[4])
    c.hline(7, 43, 14, kr[2])
    # Iron hand-crank handle on right end (x=42..45, y=13..18)
    c.vline(43, 13, 17, stl[4])
    c.hline(43, 45, 17, cd[4])

    # WHOLE GOLDEN-BROWN LUAU ROASTING PIG ON THE SPIT (x=14..33, y=8..18)
    # Main glazed pork torso
    c.ellipse(24, 13, 7.8, 4.2, rt[3])
    c.ellipse(23.5, 12.2, 6.4, 3.2, og[3])
    c.ellipse(23, 11.4, 4.5, 2.0, og[4])
    # Crispy diagonal score marks across glazed roast skin
    for gx in (19, 23, 27):
        c.line(gx, 10, gx + 2, 15, rt[2])
        c.px(gx - 1, 11, yl[4])
    # Pig head, upright ear & snout on left (x=13..18, y=10..15)
    c.ellipse(16, 13, 2.8, 2.4, rt[4])
    c.hline(13, 14, 13, og[4])  # snout
    c.px(16, 10, og[4])         # ear
    # Tied trotters tucked neatly under spit rod
    c.rect(18, 16, 20, 17, rt[2])
    c.rect(28, 16, 30, 17, rt[2])
    # Curly tail on right
    c.px(32, 11, og[4])
    c.px(33, 10, yl[4])

    # Left (x=4..11) & Right (x=36..43) Crossed Timber A-Frame Spit Posts (y=8..27)
    for cx_p in (7, 40):
        # Rear leg of A-frame
        c.line(cx_p, 9, cx_p + 3, 26, wd[2])
        c.line(cx_p + 1, 9, cx_p + 4, 26, dw[2])
        # Front sunlit leg of A-frame
        c.line(cx_p + 1, 9, cx_p - 3, 27, cd[5])
        c.line(cx_p + 2, 9, cx_p - 2, 27, wd[4])
        # Iron Y-yoke & rope lashing at apex (y=11..14)
        c.rect(cx_p, 12, cx_p + 1, 14, R["straw"][4])

    c.shadow_under(4, 43, 28, 29, st[0])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOWING CRIMSON/AMBER CHARCOAL EMBERS & ROAST GLAZE GLINTS (STRICT RULE 3)
    for ex, ey, ecol in (
        (16, 24, og[5]), (19, 23, yl[5]), (22, 24, wh[6]),
        (24, 23, og[5]), (27, 24, yl[5]), (30, 23, og[5]), (21, 23, rd[4]),
    ):
        c.px(ex, ey, ecol)
    c.px_if_opaque(22, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-fst-mus (2x2 = 32x32, formClass B)
# Wooden sea-shanty musician crate resting a concertina accordion, wooden fiddle, and rum jug.
# ---------------------------------------------------------------------------
def make_fst_mus() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    ch = R["cha"]
    cr = R["cream"]
    st = R["stone"]
    wh = R["white"]

    # 3/4 Slatted Wooden Sea-Shanty Cargo Crate Seat (x=5..26, top y=14..19, front y=20..28)
    c.poly([(7, 14), (24, 14), (26, 19), (5, 19)], fw[4])
    c.hline(7, 24, 14, cd[5])
    c.hline(5, 26, 19, cd[5])
    c.rect(5, 20, 26, 28, wd[3])
    c.frame(5, 20, 26, 28, cd[4])
    # Diagonal wooden crate brace & horizontal plank seam
    c.hline(6, 25, 24, dw[2])
    c.line(6, 27, 24, 21, cd[4])

    # BACK-RIGHT: Glazed Two-Tone Stoneware Rum Jug on Crate Corner (x=21..27, y=8..17)
    c.ellipse(24, 14, 3.0, 3.2, cr[4])
    c.rect(22, 14, 26, 17, ch[3])  # dipped brown stoneware lower glaze
    c.vline(22, 11, 14, cr[5])
    c.rect(23, 9, 25, 10, cr[4])
    c.px(24, 8, cd[5])  # cork stopper
    c.px(26, 11, cr[3])  # jug finger loop handle

    # LEFT ON CRATE: Hexagonal Crimson-Bellows Sea-Shanty Concertina Accordion (x=6..15, y=8..18)
    # Pleated crimson & cream bellows curving slightly on tabletop
    for bx in range(8, 14):
        is_pleat = (bx % 2 == 0)
        c.vline(bx, 10, 16, cr[5] if is_pleat else rd[3])
        c.px(bx, 10, cr[6] if is_pleat else rd[4])
    # Left & right polished mahogany hexagonal end-boxes with brass buttons
    c.rect(6, 10, 8, 17, dw[3])
    c.vline(6, 10, 17, cd[4])
    c.px(7, 12, yl[4])
    c.px(7, 15, yl[4])
    c.rect(13, 11, 15, 17, dw[2])
    c.px(14, 13, yl[5])
    c.px(14, 15, yl[4])

    # CENTER-RIGHT: Varnished Wooden Sailor's Fiddle (Violin) & Horsehair Bow (x=15..23, y=4..20)
    # Fiddle neck & scroll pegbox rising at upper-right angle (x=19..22, y=4..10)
    c.line(18, 11, 21, 5, dw[2])
    c.px(21, 4, rt[4])
    c.px(22, 5, yl[4])
    # Figure-8 warm amber-varnished violin body (upper bout + lower bout)
    c.ellipse(18.5, 12.5, 2.6, 2.2, rt[4])
    c.ellipse(17.5, 16.0, 3.3, 2.6, rt[3])
    c.ellipse(17.2, 15.6, 2.3, 1.8, og[4])
    # Dark ebony tailpiece, bridge & tiny f-holes
    c.line(17, 17, 19, 11, dw[1])
    c.px(18, 14, cr[5])  # maple bridge
    c.px(16, 14, dw[2])
    c.px(19, 15, dw[2])
    # Slender wooden fiddle bow resting diagonally across crate front-right (x=14..25, y=17..22)
    c.line(14, 18, 25, 21, cd[5])
    c.line(14, 19, 25, 22, cr[5])

    # FRONT-LEFT: Sailor's Hand Drum / Tambourine leaning against crate corner (x=4..11, y=20..28)
    c.ellipse(7.5, 24.5, 3.6, 3.6, ch[5])
    c.ellipse(7.5, 24.5, 2.5, 2.5, cr[4])
    c.px(6, 23, cr[5])
    # Brass tambourine jingles on wooden hoop
    c.px(4, 24, yl[5])
    c.px(7, 21, yl[5])
    c.px(11, 25, yl[4])

    c.shadow_under(4, 27, 29, 29, st[0])
    c.outline_silhouette(ink)

    c.px_if_opaque(17, 15, yl[5])
    c.px_if_opaque(23, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-fst-pet (3x2 = 48x32, formClass B, decal=True)
# Flat festive scatter of crimson hibiscus petals, gold streamers, and confetti on harbor cobbles.
# STRICT RULE 3: decal=True -> flat walkable floor scatter, NO outline_silhouette(ink) or drop-shadow box!
# ---------------------------------------------------------------------------
def make_fst_pet() -> Canvas:
    c = Canvas(3, 2)  # 48x32, flat walkable floor scatter (decal=True)
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    gn = R["green"]
    ch = R["cha"]

    def draw_hibiscus(cx: int, cy: int, bright_pink: bool = False) -> None:
        """Draw a crisp 5-petal tropical hibiscus blossom lying flat on the ground."""
        pr = pk if bright_pink else rd
        # Subtle 1px petal contact edge underneath (from own dark red/pink ramp, never black)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (-1, 2), (2, 2)):
            c.rect(cx + dx, cy + dy, cx + dx + 1, cy + dy + 1, pr[2])
        # Sunlit top-left & mid petals
        c.rect(cx - 2, cy - 1, cx - 1, cy, pr[4])
        c.rect(cx, cy - 2, cx + 1, cy - 1, pr[5] if not bright_pink else pr[4])
        c.rect(cx + 1, cy, cx + 2, cy + 1, pr[3])
        c.rect(cx - 1, cy + 1, cx, cy + 2, pr[3])
        # Golden hibiscus stamen center + tiny tropical green calyx leaf
        c.px(cx, cy, yl[5])
        c.px(cx + 1, cy - 1, og[4])
        c.px(cx - 2, cy + 1, gn[3])

    def draw_petal_clump(x: int, y: int, ramp: list[RGBA]) -> None:
        """Draw a 3x2 curved fallen flower petal cluster (never 1px pepper noise)."""
        c.hline(x, x + 2, y + 1, ramp[2])
        c.hline(x, x + 1, y, ramp[4])
        c.px(x + 2, y, ramp[3])

    # Curling Golden & Turquoise Silk Carnival Ribbon Streamers winding diagonally across floor!
    # Streamer 1: Golden ribbon curl (x=6..21, y=7..15)
    ribbon_gold = [
        (6, 11), (7, 10), (8, 9), (9, 9), (10, 10), (11, 12), (12, 13),
        (13, 14), (14, 14), (15, 13), (16, 11), (17, 10), (18, 10), (19, 11), (20, 12),
    ]
    for idx, (rx, ry) in enumerate(ribbon_gold):
        twist = (idx // 3) % 2 == 0
        c.px(rx, ry, yl[5] if twist else og[4])
        c.px(rx, ry + 1, ch[5] if twist else yl[3])

    # Streamer 2: Lagoon-turquoise ribbon curl (x=25..41, y=15..24)
    ribbon_teal = [
        (25, 20), (26, 18), (27, 17), (28, 17), (29, 18), (30, 20), (31, 22),
        (32, 23), (33, 23), (34, 21), (35, 19), (36, 18), (37, 18), (38, 19), (39, 21), (40, 22),
    ]
    for idx, (rx, ry) in enumerate(ribbon_teal):
        twist = (idx // 3) % 2 == 0
        c.px(rx, ry, tl[5] if twist else tl[3])
        c.px(rx, ry + 1, tl[2])

    # Streamer 3: Short crimson silk curl at upper-right (x=31..39, y=6..11)
    for idx, (rx, ry) in enumerate([(31, 9), (32, 8), (33, 7), (34, 7), (35, 8), (36, 10), (37, 10), (38, 9)]):
        c.px(rx, ry, rd[4] if idx % 2 == 0 else pk[4])
        c.px(rx, ry + 1, rd[2])

    # Whole Fallen Tropical Hibiscus Flowers (4 blossoms anchored along festive arc)
    draw_hibiscus(13, 20, bright_pink=False)
    draw_hibiscus(23, 11, bright_pink=True)
    draw_hibiscus(34, 14, bright_pink=False)
    draw_hibiscus(21, 23, bright_pink=True)

    # Scattered Crimson, Pink & Gold Fallen Petal Clumps
    petal_spots = [
        (7, 18, rd), (17, 7, pk), (28, 8, rd), (40, 12, pk),
        (9, 24, pk), (17, 25, rd), (28, 25, rd), (41, 18, rd), (25, 16, pk),
    ]
    for px0, py0, pr in petal_spots:
        draw_petal_clump(px0, py0, pr)

    # Crisp 2x2 Gold-Foil, Cream & Royal-Blue Confetti Squares
    confetti = [
        (11, 6, yl[5], yl[3]),
        (19, 16, yl[5], og[4]),
        (29, 12, cr[6], cr[4]),
        (37, 25, yl[5], yl[3]),
        (15, 12, bl[4], bl[3]),
        (31, 19, yl[4], ch[5]),
        (6, 14, cr[5], cr[3]),
        (42, 9, yl[5], og[4]),
    ]
    for cx0, cy0, c_hi, c_lo in confetti:
        c.px(cx0, cy0, c_hi)
        c.px(cx0 + 1, cy0, c_lo)
        c.px(cx0, cy0 + 1, c_lo)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-fst-stg", 5, 3, "Class C", make_fst_stg),
    ("pi-w03-fst-arc", 4, 3, "Class C", make_fst_arc),
    ("pi-w03-fst-tbl", 4, 2, "Class B", make_fst_tbl),
    ("pi-w03-fst-bar", 4, 3, "Class C", make_fst_bar),
    ("pi-w03-fst-whe", 2, 3, "Class B", make_fst_whe),
    ("pi-w03-fst-fwr", 2, 2, "Class B", make_fst_fwr),
    ("pi-w03-fst-msk", 3, 2, "Class B", make_fst_msk),
    ("pi-w03-fst-keg", 3, 2, "Class B", make_fst_keg),
    ("pi-w03-fst-mus", 2, 2, "Class B", make_fst_mus),
    ("pi-w03-fst-pet", 3, 2, "Class B (decal)", make_fst_pet),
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
    cell_w, cell_h = 360, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 18, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b03 Pirate Harbor Festival & Masquerade (4x QA | pirate-isles.json)",
        fill=(246, 238, 224, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 28, 40, 255),
            outline=(92, 72, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 40, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 50, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 70, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 70, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(124, 102, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 36, 50, 255), outline=(130, 108, 124, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 238, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(192, 172, 178, 255))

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
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi03_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
