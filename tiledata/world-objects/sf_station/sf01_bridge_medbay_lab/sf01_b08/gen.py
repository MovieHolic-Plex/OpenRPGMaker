#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b08.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b08
Title: 우주 식당·합성식량 배식대·바 라운지 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def chamfer_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ch: int,
        fill: tuple[int, int, int, int],
        edge: tuple[int, int, int, int] | None = None,
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, ch - dy)
            lx, rx = x0 + inset, x1 - inset
            if lx <= rx:
                self.hline(lx, rx, y, fill)
                if edge is not None:
                    if y == y0 or y == y1:
                        self.hline(lx, rx, y, edge)
                    else:
                        self.px(lx, y, edge)
                        self.px(rx, y, edge)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_mini_tray(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    food_cols: tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]] | None = None,
) -> None:
    """Draw a compact stainless compartmentalized mess-hall food tray in 3/4 view."""
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, stl[2])
    c.hline(x0, x0 + w - 1, y0, wht[5])
    c.vline(x0, y0, y0 + h - 1, cwh[4])
    c.hline(x0, x0 + w - 1, y0 + h - 1, stl[1])
    if w >= 6 and h >= 4:
        c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, stl[4])
        mid_x = x0 + (w // 2)
        c.vline(mid_x, y0 + 1, y0 + h - 2, cwh[5])
        if food_cols is not None:
            c1, c2, c3 = food_cols
            c.rect(x0 + 1, y0 + 1, max(x0 + 1, mid_x - 1), y0 + h - 2, c1)
            c.rect(min(x0 + w - 2, mid_x + 1), y0 + 1, x0 + w - 2, max(y0 + 1, y0 + (h // 2) - 1), c2)
            c.rect(min(x0 + w - 2, mid_x + 1), min(y0 + h - 2, y0 + (h // 2)), x0 + w - 2, y0 + h - 2, c3)


# ---------------------------------------------------------------------------
# 1. sf-w01-mes-repli (3x3 = 48x48, Class A)
# Sleek chrome wall food-synthesizer bay dispensing glowing hot meal trays.
# ---------------------------------------------------------------------------
def make_mes_repli() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    ora = R["orange"]
    aka = R["aka"]
    grn = R["green"]
    fol = R["foliage"]

    # Soft bottom-right ground contact shadow
    c.chamfer_box(5, 43, 46, 47, 2, asp[0])
    c.hline(6, 45, 47, asp[1])

    # Chamfered top 3/4 molecular synthesizer hood (y=2..14 -> 13px visible top plane, ~30%)
    for y in range(2, 15):
        t = (14 - y) // 3
        lx, rx = 3 + t, 44 - t
        c.hline(lx, rx, y, cwh[4] if y < 10 else cwh[5])
        c.px(lx, y, stl[1])
        c.px(rx, y, stl[1])
        if lx + 1 <= rx - 1:
            c.px(lx + 1, y, wht[6])
            c.px(rx - 1, y, cwh[2])
    c.hline(7, 40, 2, stl[1])
    c.hline(7, 40, 3, wht[5])

    # Twin circular molecular matter-feed pods on 3/4 roof deck
    for cx in (15, 32):
        c.ellipse(cx, 8, 5.2, 3.0, stl[2])
        c.ellipse(cx, 7.6, 4.2, 2.2, stl[5])
        c.ellipse(cx, 7.5, 2.5, 1.3, gls[4])
        c.px(cx - 1, 7, gls[6])
        c.px(cx, 7, wht[6])
    # Connecting plasma feed conduit across roof
    c.hline(20, 27, 8, stl[2])
    c.hline(20, 27, 7, gls[5])
    # Roof front bullnose highlight + overhang shadow
    c.hline(4, 43, 14, wht[6])
    c.hline(3, 44, 15, stl[1])

    # Main brushed-chrome upper synthesizer chassis (x=3..44, y=16..33)
    c.rect(3, 16, 44, 33, cwh[3])
    c.vline(3, 16, 33, stl[0])
    c.vline(44, 16, 33, stl[0])
    c.vline(4, 16, 33, wht[5])   # top-left sunlit chrome pilaster
    c.vline(43, 16, 33, stl[2])  # right shaded chrome bevel
    c.hline(4, 43, 16, cwh[4])

    # Left control interface column (x=5..14, y=17..32)
    c.rect(5, 17, 14, 32, stl[2])
    c.frame(5, 17, 14, 32, stl[1])
    # Backlit holographic recipe screen
    c.rect(6, 18, 13, 24, gls[0])
    c.hline(6, 13, 18, gls[2])
    c.hline(7, 11, 20, gls[6])
    c.hline(7, 12, 22, tel[4])
    c.rect(10, 20, 12, 21, ora[4])  # hot meal icon
    # 3 vertical protein/carb/flora nutrient level bars
    c.vline(7, 26, 29, gls[1])
    c.vline(7, 27, 29, ora[4])
    c.vline(9, 26, 29, gls[1])
    c.vline(9, 26, 29, tel[4])
    c.vline(11, 26, 29, gls[1])
    c.vline(11, 28, 29, grn[4])
    # Crew ration card slot & ready LED
    c.hline(7, 10, 31, kur[0])
    c.px(12, 31, grn[5])

    # Wide recessed molecular synthesis bay (x=16..42, y=17..33)
    c.frame(16, 17, 42, 33, stl[1])
    c.rect(17, 18, 41, 32, ink[0])
    # Back interior wall grid & cyan emitter matrix
    for gx in range(20, 40, 4):
        c.vline(gx, 19, 29, gls[1])
    c.hline(17, 41, 23, gls[1])
    # Overhead laser replicator emitter bar
    c.rect(18, 18, 40, 19, stl[4])
    for ex in (21, 27, 33, 38):
        c.px(ex, 19, gls[6])
        c.px(ex, 20, gls[5])
    # Shimmering cyan molecular synthesis beams converging on hot meal tray
    for bx, by0, by1, bc in [
        (21, 21, 25, gls[4]),
        (22, 23, 26, tel[4]),
        (27, 21, 26, gls[5]),
        (28, 22, 25, gls[6]),
        (33, 21, 26, tel[4]),
        (37, 21, 25, gls[4]),
    ]:
        c.vline(bx, by0, by1, bc)

    # Glowing synthesis platen + freshly materialized hot meal tray inside chamber
    c.hline(19, 39, 31, gls[5])
    c.hline(18, 40, 32, stl[4])
    draw_mini_tray(c, 21, 26, 14, 5, (aka[5], fol[5], ora[5]))
    # Savory steam wisps rising above synthesized meal
    c.px(24, 24, wht[5])
    c.px(25, 22, gls[6])
    c.px(31, 23, wht[5])

    # Jutting 3/4 stainless pickup counter shelf (x=2..45, y=33..37)
    c.chamfer_box(2, 33, 45, 36, 1, cwh[4], stl[1])
    c.hline(3, 44, 34, cwh[5])
    c.hline(3, 44, 35, wht[6])  # crisp front lip highlight
    c.hline(3, 44, 36, stl[2])
    c.hline(4, 43, 37, gls[5])  # glowing cyan under-counter strip!

    # Second dispensed tray + glowing nutrient cup waiting on right side of pickup ledge
    draw_mini_tray(c, 32, 31, 9, 4, (ora[4], grn[4], wht[5]))
    c.rect(28, 31, 30, 34, gls[5])
    c.hline(28, 30, 31, wht[6])

    # Lower storage cabinet & recessed toe-kick (x=4..43, y=38..45)
    c.rect(4, 38, 43, 43, stl[3])
    c.vline(4, 38, 44, stl[0])
    c.vline(43, 38, 44, stl[0])
    # Twin cabinet doors with recessed handles & louver vents
    c.frame(6, 38, 22, 43, stl[1])
    c.frame(25, 38, 41, 43, stl[1])
    c.hline(7, 21, 39, stl[4])
    c.hline(26, 40, 39, stl[4])
    c.vline(20, 40, 42, kur[1])
    c.vline(27, 40, 42, kur[1])
    for lx in range(9, 17, 2):
        c.hline(lx, lx + 1, 41, stl[1])
    for lx in range(31, 39, 2):
        c.hline(lx, lx + 1, 41, stl[1])

    # Recessed dark toe-kick with subtle cyan ambient LED
    c.rect(5, 44, 42, 45, kur[1])
    c.hline(12, 35, 44, gls[3])
    c.hline(5, 42, 45, kur[0])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-mes-table (3x2 = 48x32, Class A)
# Bolted stainless-steel mess-hall dining table with attached molded seats and meal trays.
# ---------------------------------------------------------------------------
def make_mes_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    ora = R["orange"]
    aka = R["aka"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Separate ground contact shadows under central bolted flange and 2 swing-out front seats
    c.ellipse(23.5, 28.5, 7.5, 2.2, asp[0])
    c.ellipse(10.5, 29.0, 6.2, 1.8, asp[0])
    c.ellipse(37.5, 29.0, 6.2, 1.8, asp[0])

    # 2 Rear attached molded crew seats peeking behind the tabletop (x=9..18 and x=29..38, y=1..6)
    for sx0 in (9, 29):
        sx1 = sx0 + 9
        c.chamfer_box(sx0, 1, sx1, 6, 2, nav[2], nav[0])
        c.hline(sx0 + 2, sx1 - 2, 2, gls[4])  # cyan polymer trim crest
        c.hline(sx0 + 1, sx1 - 1, 3, nav[4])
        c.hline(sx0 + 1, sx1 - 1, 4, blu[3])

    # Central bolted deck pedestal & heavy tubular swing-out seat arms (drawn before front seats)
    # Bolted octagonal deck flange (x=18..29, y=25..28)
    c.chamfer_box(18, 25, 29, 28, 2, stl[3], stl[0])
    c.hline(20, 27, 26, stl[4])
    for bx, by in [(20, 26), (27, 26), (19, 27), (28, 27)]:
        c.px(bx, by, wht[6])
    # Central support column (x=21..26, y=19..26)
    c.rect(21, 19, 26, 26, stl[2])
    c.vline(21, 19, 26, stl[0])
    c.vline(22, 20, 25, stl[5])
    c.vline(23, 20, 25, cwh[4])
    c.vline(26, 19, 26, stl[0])
    # Tubular cantilever swing-arms connecting central column to front-left & front-right seats
    c.rect(14, 23, 21, 24, stl[4])
    c.hline(14, 21, 25, stl[1])
    c.rect(26, 23, 33, 24, stl[3])
    c.hline(26, 33, 25, stl[1])

    # Chamfered octagonal stainless-steel mess tabletop (x=5..42, y=5..19 -> 13px top plane, ~41%)
    c.chamfer_box(5, 5, 42, 19, 3, cwh[4], stl[0])
    # Inner brushed metal top plane (y=6..17)
    for y in range(6, 18):
        dy = min(y - 5, 19 - y)
        ins = max(1, 4 - dy)
        c.hline(5 + ins, 42 - ins, y, cwh[4] if y < 14 else cwh[5])
    # Subtle diagonal brushed-steel specular sheen across tabletop
    for shx, shy in [(10, 7), (11, 7), (12, 8), (18, 7), (19, 8), (20, 9), (33, 7), (34, 8)]:
        c.px(shx, shy, wht[5])
    # 4 recessed corner hex bolts on tabletop
    for bx, by in [(9, 7), (38, 7), (8, 16), (39, 16)]:
        c.px(bx, by, stl[2])
        c.px(bx + 1, by, wht[6])

    # Tabletop front bullnose edge & underside shadow (y=17..19)
    c.hline(8, 39, 17, wht[6])
    c.hline(7, 40, 18, stl[3])
    c.hline(8, 39, 19, stl[0])

    # Center table condiment & napkin caddy (x=22..25, y=9..12)
    c.rect(22, 9, 25, 12, stl[2])
    c.rect(22, 9, 23, 11, wht[6])  # napkin stack
    c.px(24, 9, ora[4])            # spice shaker cap
    c.px(25, 10, tel[4])           # salt shaker cap

    # Compartmentalized metal meal trays + glowing tumblers on tabletop
    draw_mini_tray(c, 10, 6, 8, 4, (ora[4], grn[4], wht[5]))
    draw_mini_tray(c, 9, 11, 9, 5, (aka[4], tel[4], ora[5]))
    draw_mini_tray(c, 29, 10, 9, 5, (ora[5], grn[5], cwh[5]))
    # Glowing cyan beverage cups
    c.rect(19, 12, 20, 14, gls[5])
    c.px(19, 12, wht[6])
    c.rect(27, 7, 28, 9, tel[5])
    c.px(27, 7, wht[6])

    # 2 Front attached molded ergonomic seats (x=4..15 and x=32..43, y=19..28)
    for sx0 in (4, 32):
        sx1 = sx0 + 11
        # Molded steel under-shell (y=21..28)
        c.chamfer_box(sx0, 21, sx1, 28, 2, stl[3], stl[0])
        # Cushioned 3/4 top seat pan (y=19..25)
        c.chamfer_box(sx0, 19, sx1, 25, 2, nav[3], nav[0])
        c.hline(sx0 + 2, sx1 - 2, 20, nav[4])
        # Recessed cyan ergonomic seat pad
        c.rect(sx0 + 3, 21, sx1 - 3, 23, blu[3])
        c.hline(sx0 + 3, sx1 - 4, 21, gls[4])
        # Front molded lip highlight & steel base strut
        c.hline(sx0 + 2, sx1 - 2, 25, stl[5])
        c.hline(sx0 + 2, sx1 - 2, 26, nav[1])
        c.rect(sx0 + 4, 27, sx1 - 4, 28, kur[2])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-mes-bar (4x2 = 64x32, Class A)
# Curved glossy dark-metal star-lounge bar glowing with cyan under-lighting and cocktail glasses.
# ---------------------------------------------------------------------------
def make_mes_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    til = R["tile"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    ora = R["orange"]
    blu = R["blue"]
    asp = R["asphalt"]

    def bow_dy(x: int) -> int:
        """Smooth bow-front curve projecting +4px forward at center x=31.5."""
        nx = (x - 31.5) / 29.5
        return int(round(4.0 * max(0.0, 1.0 - nx * nx)))

    # Curved ground contact shadow + cyan floor bounce
    for x in range(3, 62):
        by = 25 + bow_dy(x)
        c.px(x, by + 1, asp[0])
        c.px(x, by + 2, asp[1])

    # Recessed inner bartender work-well along rear (x=8..55, y=3..9)
    c.chamfer_box(8, 3, 55, 10, 2, stl[2], kur[0])
    c.hline(10, 53, 4, stl[4])
    # Stainless ice well & speed-rail bottles inside bartender station
    c.rect(24, 5, 36, 8, stl[1])
    c.rect(25, 6, 35, 8, gls[5])  # crushed ice glint
    c.px(27, 6, wht[6])
    c.px(32, 7, wht[6])

    # Curved front facade & ribbed dark-titanium panels (x=2..61)
    for x in range(2, 62):
        dy = bow_dy(x)
        y_lip = 12 + dy
        y_bot = 25 + dy
        is_end = x in (2, 61)
        if is_end:
            c.vline(x, y_lip - 4, y_bot - 1, kur[0])
            continue

        # Dark-metal vertical body below overhanging bar top
        shade = kur[3] if x < 22 else (kur[2] if x < 46 else kur[1])
        if (x % 5) == 0:
            shade = kur[1]  # vertical fluted panel groove
        elif (x % 5) == 1 and x < 54:
            shade = til[2]  # subtle cool metallic rib sheen
        c.vline(x, y_lip + 1, y_bot, shade)

        # Vivid continuous cyan neon under-counter strip directly under bullnose!
        c.px(x, y_lip + 1, gls[6] if 6 <= x <= 57 else gls[4])
        c.px(x, y_lip + 2, tel[3] if (x % 5) != 0 else gls[3])
        c.px(x, y_lip + 3, til[1])

        # Lower chrome footrail + recessed cyan toe-kick glow
        c.px(x, y_bot - 2, stl[5] if x < 48 else stl[3])
        c.px(x, y_bot - 1, gls[4] if 7 <= x <= 56 else kur[1])
        c.px(x, y_bot, kur[0])

    # Footrail mounting brackets every 12px
    for bx in (10, 22, 31, 41, 53):
        by = 25 + bow_dy(bx)
        c.vline(bx, by - 3, by - 1, stl[2])
        c.px(bx, by - 2, wht[5])

    # Glossy curved 3/4 dark-sapphire & titanium bar countertop (8..9px deep across arc!)
    for x in range(3, 61):
        dy = bow_dy(x)
        y_front = 12 + dy
        # Left & right rounded wings wrap back toward y=3
        if x < 10:
            y_back = 3 + (10 - x) // 2
        elif x > 53:
            y_back = 3 + (x - 53) // 2
        else:
            y_back = 5 + (dy // 2)

        c.px(x, y_back, kur[0])
        for y in range(y_back + 1, y_front - 1):
            # Glossy dark sapphire surface with diagonal specular reflection bands
            diag = (x + y * 2) % 17
            col = til[3] if diag in (0, 1) else (til[2] if x < 44 else til[1])
            c.px(x, y, col)

        # Inlaid glowing cyan LED light-channel following the curved countertop!
        c.px(x, y_front - 3, gls[5] if 6 <= x <= 57 else gls[3])
        if 12 <= x <= 51 and (x % 3 != 0):
            c.px(x, y_front - 3, gls[6])

        # Chrome & polished dark-metal overhanging bullnose lip
        c.px(x, y_front - 1, cwh[4] if x < 48 else stl[4])
        c.px(x, y_front, stl[1])

    # Chrome futuristic draft-beverage tap tower on left wing (x=11..15, y=1..9)
    c.rect(12, 2, 14, 9, stl[4])
    c.vline(12, 2, 9, wht[6])
    c.vline(15, 3, 9, stl[1])
    c.hline(12, 16, 2, cwh[5])
    c.px(16, 4, ora[4])  # tap handle 1
    c.px(17, 5, tel[5])  # tap handle 2

    # Cocktail glasses, holo-coasters & chrome shaker arrayed on the curved bar top
    # 1) Glowing cyan martini glass (x=21..23, y=7..11)
    c.hline(21, 23, 11, gls[5])  # holo-coaster
    c.vline(22, 9, 10, wht[5])
    c.hline(21, 23, 8, tel[5])
    c.px(21, 8, wht[6])
    # 2) Neon pink starlight cocktail (x=29..31, y=9..12)
    c.hline(29, 31, 12, gls[4])
    c.rect(29, 9, 31, 11, pnk[4])
    c.px(29, 9, wht[6])
    c.px(31, 8, tel[5])  # garnish straw
    # 3) Amber synth-whiskey rocks glass (x=38..40, y=9..12)
    c.rect(38, 10, 40, 12, ora[4])
    c.hline(38, 40, 9, gls[6])
    # 4) Chrome cocktail shaker + emerald highball on right (x=46..52)
    c.rect(46, 5, 48, 10, stl[5])
    c.vline(46, 6, 10, wht[6])
    c.px(47, 4, cwh[5])
    c.rect(51, 7, 52, 11, tel[4])
    c.px(51, 7, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-mes-stool (1x2 = 16x32, Class A)
# Sleek single-pedestal chrome spaceship barstool with cushioned cyan seat.
# ---------------------------------------------------------------------------
def make_mes_stool() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow under round pedestal disc
    c.ellipse(8.2, 28.5, 5.2, 2.2, asp[0])

    # Flared weighted chrome disc base (x=3..12, y=25..29)
    c.ellipse(7.5, 27.2, 4.8, 2.2, stl[1])
    c.ellipse(7.5, 26.8, 4.2, 1.8, stl[4])
    c.hline(4, 7, 26, cwh[5])
    c.px(5, 26, wht[6])
    # Glowing cyan inlay ring on disc base
    c.hline(5, 10, 27, gls[5])
    c.hline(5, 10, 28, stl[3])

    # Circular chrome footrest hoop (x=4..11, y=20..23) — back arc drawn before central post
    c.hline(5, 10, 20, stl[2])
    c.px(4, 21, stl[4])
    c.px(4, 22, stl[3])
    c.px(11, 21, stl[3])
    c.px(11, 22, stl[2])

    # Telescoping central chrome pedestal column (x=6..9, y=15..26)
    c.vline(6, 16, 25, stl[1])
    c.vline(7, 15, 26, wht[6])
    c.vline(8, 15, 26, stl[4])
    c.vline(9, 16, 25, stl[1])
    # Pneumatic height-adjust collar
    c.hline(6, 9, 19, stl[2])
    c.px(7, 19, cwh[5])

    # Front sunlit arc of chrome footrest ring passing in front of column
    c.hline(5, 10, 23, stl[5])
    c.hline(6, 8, 23, wht[6])
    c.hline(6, 9, 24, stl[1])

    # Low curved chrome & navy lumbar backrest lip (x=4..11, y=4..8)
    c.chamfer_box(4, 4, 11, 9, 2, stl[4], stl[1])
    c.hline(6, 9, 4, wht[6])
    c.hline(5, 10, 5, cwh[5])
    c.hline(5, 10, 6, nav[2])

    # Round cushioned cyan 3/4 swivel seat (x=3..12, y=7..15 -> 8px cushion + pan)
    # Chrome under-seat swivel pan
    c.ellipse(7.5, 13.5, 4.6, 2.2, stl[1])
    c.hline(4, 11, 14, stl[4])
    c.hline(5, 8, 14, wht[5])
    # Plush cyan-teal round cushion top plane (y=7..13)
    c.ellipse(7.5, 10.5, 4.8, 3.3, gls[1])
    c.ellipse(7.5, 10.2, 4.0, 2.5, gls[4])
    c.ellipse(7.0, 9.6, 2.8, 1.6, tel[4])
    # Top-left cushion specular highlight
    c.hline(5, 8, 8, gls[6])
    c.px(6, 9, wht[6])
    c.px(7, 9, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-mes-coffee (2x3 = 32x48, Class A)
# Illuminated beverage kiosk offering nutrient shakes, hot coffee, and chilled cans.
# ---------------------------------------------------------------------------
def make_mes_coffee() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    ora = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_box(4, 43, 30, 47, 2, asp[0])
    c.hline(5, 29, 47, asp[1])

    # Chamfered 3/4 top housing + twin transparent ingredient hopper domes (y=2..13 -> 12px top plane)
    for y in range(3, 14):
        ins = max(0, (7 - y) // 2)
        lx, rx = 3 + ins, 28 - ins
        c.hline(lx, rx, y, cwh[4] if y < 11 else cwh[5])
        c.px(lx, y, stl[0])
        c.px(rx, y, stl[0])
        c.px(lx + 1, y, wht[5])
        c.px(rx - 1, y, stl[3])
    c.hline(5, 26, 3, stl[0])
    c.hline(5, 26, 4, wht[5])

    # Left roasted space-espresso bean hopper dome (x=6..13, y=2..9)
    c.chamfer_box(6, 2, 13, 9, 2, gls[3], stl[1])
    c.rect(7, 5, 12, 8, cha[3])
    c.px(8, 5, cha[5])
    c.px(10, 6, cha[2])
    c.px(7, 3, wht[6])
    c.px(8, 3, gls[6])

    # Right glowing cyan-mint nutrient shake hopper dome (x=18..25, y=2..9)
    c.chamfer_box(18, 2, 25, 9, 2, gls[3], stl[1])
    c.rect(19, 5, 24, 8, tel[3])
    c.hline(19, 23, 5, tel[5])
    c.px(19, 3, wht[6])
    c.px(20, 3, gls[6])

    # Roof front bullnose lip + eave shadow
    c.hline(4, 27, 13, wht[6])
    c.hline(3, 28, 14, stl[1])

    # Main kiosk chassis (x=3..28, y=15..44)
    c.rect(3, 15, 28, 44, cwh[3])
    c.vline(3, 15, 44, stl[0])
    c.vline(28, 15, 44, stl[0])
    c.vline(4, 15, 43, wht[5])
    c.vline(27, 15, 43, stl[2])

    # Illuminated marquee sign header (x=5..26, y=15..18)
    c.rect(5, 15, 26, 18, nav[0])
    c.hline(6, 13, 16, gls[6])   # glowing cyan brand text bar
    c.hline(6, 11, 17, tel[4])
    # Tiny glowing orange coffee cup pixel emblem in marquee
    c.rect(20, 16, 22, 17, ora[5])
    c.px(23, 16, ora[4])
    c.px(17, 16, pnk[4])

    # Left half: backlit chilled beverage can window (x=5..15, y=20..36)
    c.frame(5, 20, 15, 36, stl[1])
    c.rect(6, 21, 14, 35, gls[1])
    c.hline(6, 14, 21, gls[5])  # top cabinet LED bar
    # 3 shelves of colorful chilled space-drink cans
    can_rows = [
        (22, [tel[4], ora[4], pnk[4]]),
        (27, [blu[4], grn[4], cwh[5]]),
        (32, [ora[5], gls[5], red[3]]),
    ]
    for ry, cols in can_rows:
        c.hline(6, 14, ry + 3, stl[4])  # chrome shelf
        for ci, col in enumerate(cols):
            cx0 = 6 + ci * 3
            c.rect(cx0, ry, cx0 + 1, ry + 2, col)
            c.px(cx0, ry, wht[6])  # metallic pull-tab highlight
    # Diagonal glass reflection
    c.px(7, 23, gls[6])
    c.px(8, 24, gls[6])
    c.px(9, 25, gls[5])

    # Right half: touch selector + hot espresso dispensing alcove (x=17..26, y=20..36)
    c.rect(17, 20, 26, 24, gls[0])
    c.frame(17, 20, 26, 24, stl[1])
    c.hline(18, 21, 21, gls[6])
    c.px(24, 21, ora[4])
    c.px(19, 23, tel[4])
    c.px(22, 23, pnk[4])

    # Dark recessed coffee brewing alcove (x=17..26, y=26..36)
    c.frame(17, 26, 26, 36, stl[1])
    c.rect(18, 27, 25, 35, kur[0])
    # Dual chrome espresso brew head + glowing amber espresso pour + thermal cup
    c.rect(20, 27, 23, 28, stl[5])
    c.hline(20, 23, 27, wht[6])
    c.vline(21, 29, 30, ora[4])  # fresh espresso stream
    c.rect(20, 31, 23, 34, wht[5])
    c.hline(20, 23, 32, ora[4])  # insulated orange cup sleeve
    c.px(20, 31, wht[6])
    c.hline(18, 25, 35, stl[4])  # stainless drip grate

    # Lower chilled-can pickup flap & service vent (y=38..43)
    c.rect(5, 38, 15, 42, kur[1])
    c.frame(5, 38, 15, 42, stl[1])
    c.hline(7, 13, 39, stl[4])  # silver push-flap bar
    for vy in (39, 41):
        c.hline(18, 25, vy, stl[1])
        c.hline(18, 25, vy + 1, cwh[4])

    # Dark steel plinth & leveling feet (y=44..45)
    c.rect(4, 44, 27, 45, kur[1])
    c.hline(8, 23, 44, gls[4])
    c.rect(5, 45, 8, 46, kur[0])
    c.rect(23, 45, 26, 46, kur[0])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-mes-tray (2x2 = 32x32, Class A)
# Stainless mess-hall return station stacked with compartmentalized metal food trays.
# ---------------------------------------------------------------------------
def make_mes_tray() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    ink = R["ink"]
    kur = R["kuro"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_box(3, 28, 30, 31, 1, asp[0])

    # Left-to-center 3/4 conveyor counter top plane (x=2..22, y=6..16 -> 11px top plane)
    c.chamfer_box(2, 6, 22, 17, 1, stl[4], stl[0])
    c.hline(3, 21, 7, cwh[4])

    # Stack of 4 compartmentalized stainless meal trays on left bay (x=4..12, y=4..15)
    # Lower stacked tray rims showing vertical 3D stack height
    for sy in (14, 12, 10):
        c.rect(4, sy, 12, sy + 1, stl[1])
        c.hline(4, 12, sy, cwh[5])
    # Topmost visible compartmentalized tray (x=4..12, y=4..10)
    c.rect(4, 4, 12, 10, cwh[4])
    c.frame(4, 4, 12, 10, stl[1])
    c.hline(4, 12, 4, wht[6])
    c.vline(4, 4, 10, wht[5])
    # Stamped tray compartments
    c.rect(5, 5, 7, 9, stl[3])
    c.rect(9, 5, 11, 6, stl[3])
    c.rect(9, 8, 11, 9, stl[3])

    # Live stainless roller conveyor bed (x=13..22, y=8..15)
    c.rect(13, 8, 22, 15, kur[1])
    for rx in (14, 16, 18, 20):
        c.vline(rx, 8, 15, stl[4])
        c.px(rx, 8, wht[5])
        c.vline(rx + 1, 8, 15, stl[2])
    # Used tray sliding halfway into the right UV wash chute!
    draw_mini_tray(c, 15, 9, 7, 5, (ora[3], stl[3], stl[3]))

    # Taller enclosed UV auto-wash intake hood on right (x=20..29, y=2..17)
    # 3/4 angled hood roof (y=2..7)
    c.chamfer_box(20, 2, 29, 8, 1, cwh[4], stl[0])
    c.hline(21, 28, 3, wht[6])
    c.rect(23, 4, 26, 5, gls[5])  # top UV status lens
    c.px(24, 4, wht[6])
    # Dark wash-tunnel mouth facing left onto conveyor (x=20..22, y=8..15)
    c.rect(20, 8, 22, 15, ink[0])
    c.vline(21, 8, 15, gls[5])  # glowing cyan UV sanitizing light curtain!
    c.px(21, 10, wht[6])
    c.px(21, 13, tel[5])
    # Right hood front face (x=22..29, y=8..17)
    c.rect(22, 8, 29, 17, cwh[3])
    c.vline(22, 8, 17, wht[5])
    c.vline(29, 7, 17, stl[0])
    # Glowing cyan conveyor arrow badge on hood front
    c.hline(24, 27, 12, gls[5])
    c.px(25, 11, gls[6])
    c.px(25, 13, tel[4])

    # Counter bullnose lip & front stainless cabinet elevation (x=2..29, y=16..29)
    c.hline(3, 28, 16, wht[6])
    c.hline(2, 29, 17, stl[1])
    c.rect(2, 18, 29, 27, stl[3])
    c.vline(2, 17, 28, stl[0])
    c.vline(29, 17, 28, stl[0])
    c.vline(3, 18, 27, cwh[4])

    # Left waste-chute hatch + right louvered machine door
    c.frame(4, 19, 13, 26, stl[1])
    c.rect(5, 20, 12, 22, kur[1])  # recessed scrap chute flap
    c.hline(6, 11, 20, stl[4])
    c.frame(15, 19, 27, 26, stl[1])
    for ly in (21, 23, 25):
        c.hline(17, 25, ly, stl[1])
    c.px(25, 20, tel[5])

    # Dark rubberized kickbase (y=28..29)
    c.rect(3, 28, 28, 29, kur[1])
    c.hline(3, 28, 29, kur[0])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-mes-cooler (3x3 = 48x48, Class A)
# Backlit cyan glass bar display shelving stocked with futuristic glowing liquor bottles.
# ---------------------------------------------------------------------------
def make_mes_cooler() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    ora = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_box(4, 44, 46, 47, 2, asp[0])

    # Stepped architectural crown + 11px 3/4 top canopy (y=2..12)
    c.chamfer_box(9, 2, 38, 6, 2, kur[3], kur[0])
    c.hline(11, 36, 3, stl[5])
    c.chamfer_box(3, 5, 44, 12, 2, kur[2], kur[0])
    for y in range(6, 11):
        c.hline(5, 42, y, kur[3] if y < 9 else kur[4])
    # Recessed cyan transformer light-bar on 3/4 roof deck
    c.rect(11, 6, 36, 8, gls[3])
    c.hline(12, 35, 7, gls[6])
    # Front cornice chrome lip + shadow
    c.hline(4, 43, 11, stl[5])
    c.hline(3, 44, 12, kur[0])

    # Upper backlit cyan display cabinet (x=3..44, y=13..33)
    c.rect(3, 13, 44, 33, kur[1])
    c.vline(3, 13, 33, kur[0])
    c.vline(44, 13, 33, kur[0])
    # Vertical neon cyan edge strips inside dark-titanium side pilasters
    c.vline(4, 13, 33, kur[3])
    c.vline(5, 13, 33, gls[5])
    c.vline(42, 13, 33, gls[5])
    c.vline(43, 13, 33, kur[2])

    # Luminous frosted-cyan acrylic back wall gradient (x=6..41, y=13..33)
    for y in range(13, 34):
        for x in range(6, 42):
            dx = abs(x - 23.5) / 18.0
            col = gls[5] if dx < 0.45 else (gls[4] if dx < 0.78 else gls[3])
            if (y % 7) == 0:
                col = gls[6]
            if (x % 9) == 0 and col == gls[4]:
                col = blu[4]
            c.px(x, y, col)

    def bottle(bx: int, by_shelf: int, bw: int, bh: int, body: list[tuple[int, int, int, int]]) -> None:
        """Draw a distinct futuristic liquor bottle with neck, label & specular glint."""
        top_y = by_shelf - bh
        # Bottle body
        c.rect(bx, top_y + 2, bx + bw - 1, by_shelf - 1, body[3])
        if bw >= 3:
            c.vline(bx + bw - 1, top_y + 2, by_shelf - 1, body[1])
        c.vline(bx, top_y + 2, by_shelf - 1, body[-1])
        #Glowing label/core pixel
        c.px(bx + (bw // 2), by_shelf - 2, wht[6])
        # Bottle neck & stopper
        nx = bx + (bw // 2)
        c.px(nx, top_y + 1, body[4] if len(body) > 4 else body[-1])
        c.px(nx, top_y, wht[6])

    # 3 Illuminated tempered glass shelves (y=19, y=26, y=33) + exotic space bottles
    # Shelf 1 (y=19)
    c.hline(6, 41, 19, wht[6])
    c.hline(6, 41, 20, gls[2])
    bottle(8, 19, 3, 5, blu)
    bottle(13, 19, 4, 5, ora)
    bottle(19, 19, 3, 6, tel)
    bottle(24, 19, 3, 5, pnk)
    bottle(29, 19, 4, 5, red)
    bottle(35, 19, 2, 6, grn)
    bottle(38, 19, 3, 5, cha)

    # Shelf 2 (y=26)
    c.hline(6, 41, 26, wht[6])
    c.hline(6, 41, 27, gls[2])
    bottle(7, 26, 3, 5, pnk)
    bottle(12, 26, 3, 6, gls)
    bottle(17, 26, 4, 5, cha)
    bottle(23, 26, 3, 6, blu)
    bottle(28, 26, 3, 5, ora)
    bottle(33, 26, 3, 6, grn)
    bottle(38, 26, 3, 5, nav)

    # Shelf 3 (y=33)
    c.hline(6, 41, 33, wht[6])
    bottle(8, 33, 4, 5, tel)
    bottle(14, 33, 3, 5, red)
    bottle(19, 33, 3, 6, ora)
    bottle(24, 33, 4, 5, pnk)
    bottle(30, 33, 3, 5, blu)
    # Pyramid of crystal rocks glasses on bottom-right shelf
    for gx in (35, 38):
        c.rect(gx, 31, gx + 1, 32, cwh[5])
        c.px(gx, 31, wht[6])
    c.rect(36, 29, 37, 30, wht[6])

    # Jutting 3/4 lower refrigerated bar credenza (x=2..45, y=34..45)
    c.chamfer_box(2, 34, 45, 36, 1, stl[4], kur[0])
    c.hline(3, 44, 35, cwh[5])
    c.rect(3, 37, 44, 44, kur[2])
    c.vline(3, 37, 45, kur[0])
    c.vline(44, 37, 45, kur[0])
    # Twin frosted-glass wine/mixer chiller doors
    for dx0, dx1 in [(5, 22), (25, 42)]:
        c.frame(dx0, 37, dx1, 43, stl[3])
        c.rect(dx0 + 1, 38, dx1 - 1, 42, gls[1])
        # Chilled glowing bottles peeking behind frosted door
        for bx, bc in [(dx0 + 3, tel[4]), (dx0 + 7, ora[4]), (dx0 + 11, gls[5]), (dx0 + 14, pnk[4])]:
            c.vline(bx, 39, 42, bc)
            c.px(bx, 39, wht[5])
    # Center door handles
    c.vline(21, 39, 41, wht[6])
    c.vline(26, 39, 41, wht[6])

    # Dark base plinth with cyan under-glow
    c.hline(4, 43, 44, kur[1])
    c.hline(10, 37, 44, gls[4])
    c.hline(4, 43, 45, kur[0])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-mes-booth (3x2 = 48x32, Class A)
# Curved dark-navy padded spaceship lounge booth around a glowing round table.
# ---------------------------------------------------------------------------
def make_mes_booth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nav = R["navy"]
    blu = R["blue"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    cx, cy = 23.5, 16.0

    # Contact shadows under left/right curved booth wings and round table base
    c.ellipse(8.5, 28.0, 6.2, 2.2, asp[0])
    c.ellipse(38.5, 28.0, 6.2, 2.2, asp[0])
    c.ellipse(23.5, 29.0, 5.8, 1.8, asp[0])

    # Horseshoe (U-shaped) curved booth construction:
    # Polar/elliptical distance around (23.5, 16.0) for upper half + curved wing arms down to y=27
    for y in range(2, 28):
        for x in range(2, 46):
            # Leave front-center open below y=17 for the round pedestal table!
            if 14 <= x <= 33 and y >= 17:
                continue
            dx = (x - cx) / 21.5
            dy = (y - 15.0) / 13.0 if y <= 15 else (y - 15.0) / 16.5
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.03:
                continue

            # Outer brushed-titanium shell + cyan accent piping (0.88 < r <= 1.03)
            if r > 0.96:
                c.px(x, y, stl[1])
            elif r > 0.89:
                c.px(x, y, cwh[4] if (x + y) < 38 else stl[3])
            elif r > 0.84:
                # Sleek glowing cyan accent trim ring along curved top shell!
                c.px(x, y, gls[5] if y < 22 else stl[4])
            elif r > 0.66:
                # Plush dark-navy curved backrest bolster & vertical channel tufting
                tuft = (int(round(math.atan2(y - 15.0, x - cx) * 9.0))) % 3 == 0
                if y < 7 and r > 0.74:
                    col = nav[5] if x < 28 else nav[4]  # top-left sunlit bolster roll
                elif tuft:
                    col = nav[1]  # tufted seam crease
                else:
                    col = nav[4] if x < 24 else nav[3]
                c.px(x, y, col)
            elif r > 0.44:
                # Deep curved navy-blue cushioned seat bench inside the horseshoe
                if (x + y) % 7 == 0:
                    col = nav[2]
                else:
                    col = blu[3] if x < 26 else nav[3]
                c.px(x, y, col)

    # Clean front elevations of left wing (x=3..13, y=22..28) and right wing (x=34..44, y=22..28)
    for wx0, wx1 in [(3, 13), (34, 44)]:
        c.chamfer_box(wx0, 21, wx1, 27, 2, nav[2], nav[0])
        c.hline(wx0 + 2, wx1 - 2, 21, blu[4])   # front seat cushion roll highlight
        c.hline(wx0 + 1, wx1 - 1, 22, nav[3])
        c.hline(wx0 + 1, wx1 - 1, 25, stl[3])   # titanium base plinth
        c.hline(wx0 + 2, wx1 - 2, 26, gls[5])   # cyan under-seat lounge glow!
        c.hline(wx0 + 2, wx1 - 2, 27, kur[0])

    # Inner seat front edge along rear center (x=14..33, y=15..18) behind the table
    c.hline(14, 33, 15, nav[1])
    c.hline(14, 33, 16, kur[1])

    # Central glowing round VIP pedestal lounge table (cx=23.5, cy=19, y=14..29)
    # Chrome disc base & central post
    c.ellipse(23.5, 27.5, 4.8, 1.8, stl[1])
    c.ellipse(23.5, 27.2, 3.8, 1.3, stl[4])
    c.px(22, 27, wht[5])
    c.rect(22, 22, 25, 27, stl[3])
    c.vline(22, 22, 27, stl[1])
    c.vline(23, 22, 27, wht[6])
    c.vline(25, 22, 27, stl[1])

    # Round 3/4 holo-glass tabletop (cx=23.5, cy=18.5, rx=8.8, ry=4.6)
    c.ellipse(23.5, 19.0, 8.8, 4.6, stl[1])   # dark rim underside
    c.ellipse(23.5, 18.4, 8.5, 4.3, cwh[4])   # brushed chrome bezel
    c.ellipse(23.5, 18.2, 7.3, 3.5, gls[1])   # dark sapphire glass top
    # Glowing concentric cyan holo-ring projected in table center
    c.ellipse(23.5, 18.2, 5.2, 2.4, gls[5])
    c.ellipse(23.5, 18.2, 3.4, 1.4, gls[1])
    c.px(23, 18, gls[6])
    c.px(24, 18, wht[6])

    # Two tiny VIP lounge cocktails resting on table
    c.rect(19, 16, 20, 18, ora[4])
    c.px(19, 16, wht[6])
    c.rect(27, 17, 28, 19, tel[5])
    c.px(27, 17, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-mes-juke (2x3 = 32x48, Class A)
# Sleek standing audio synthesizer tower projecting floating neon equalizer bars.
# ---------------------------------------------------------------------------
def make_mes_juke() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    ora = R["orange"]
    blu = R["blue"]
    nav = R["navy"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.chamfer_box(5, 44, 29, 47, 2, asp[0])

    # Arched cathedral-dome 3/4 top housing (x=4..27, y=2..14 -> 12px arched top dome)
    for y in range(2, 15):
        if y < 10:
            dy = (10.0 - y) / 8.0
            half_w = int(round(11.5 * math.sqrt(max(0.05, 1.0 - dy * dy * 0.78))))
        else:
            half_w = 11
        lx = 15 - half_w
        rx = 16 + half_w
        # Top-left lit brushed chrome dome shading
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 2:
                col = kur[0]
            elif y < 8 and x < 18:
                col = wht[5] if x < 13 else cwh[5]
            elif y < 10:
                col = cwh[4] if x < 21 else stl[3]
            else:
                # Glowing neon arch crown ring (y=10..13)
                col = gls[6] if y == 11 else (pnk[4] if y == 12 else kur[2])
            c.px(x, y, col)

    # Main vertical jukebox body & neon side-tube pilasters (x=4..27, y=13..44)
    c.rect(4, 13, 27, 44, kur[2])
    c.vline(4, 11, 44, kur[0])
    c.vline(27, 11, 44, kur[0])

    # Glowing neon light-tubes running down left (x=5..6) & right (x=25..26) pilasters
    for y in range(13, 43):
        tube_hi = gls[6] if (y < 28) else pnk[4]
        tube_lo = gls[4] if (y < 28) else pnk[3]
        if y in (20, 28, 36):
            # Chrome tube clasp bands
            c.hline(5, 6, y, stl[4])
            c.hline(25, 26, y, stl[3])
        else:
            c.px(5, y, tube_hi)
            c.px(6, y, tube_lo)
            c.px(25, y, tube_lo)
            c.px(26, y, tube_hi)

    # Recessed holographic equalizer stage chamber (x=7..24, y=13..27)
    c.frame(7, 13, 24, 27, kur[0])
    c.rect(8, 14, 23, 26, ink[0])
    # Subtle star-grid lines on back glass
    for gy in (17, 21):
        c.hline(8, 23, gy, nav[1])
    # Circular holo-emitter disc on stage floor (y=25..26)
    c.ellipse(15.5, 25.5, 6.2, 1.2, gls[4])
    c.hline(11, 20, 25, gls[6])

    # Floating neon 3D equalizer spectrum bars + white-hot peak indicators!
    eq_bars = [
        (9, 9, 20, 24, blu[4]),
        (11, 12, 17, 24, gls[5]),
        (14, 15, 15, 24, pnk[4]),
        (17, 18, 14, 24, tel[5]),
        (20, 21, 18, 24, ora[4]),
        (23, 23, 21, 24, pnk[3]),
    ]
    for bx0, bx1, by0, by1, bcol in eq_bars:
        for by in range(by0 + 1, by1 + 1):
            if (by % 2) == 0:
                c.hline(bx0, bx1, by, bcol)
            else:
                c.hline(bx0, bx1, by, bcol)
        c.hline(bx0, bx1, by0, wht[6])  # floating peak hold pixel!

    # Jutting 3/4 angled track-selector control deck (x=3..28, y=28..32)
    c.chamfer_box(3, 28, 28, 32, 1, stl[4], kur[0])
    c.hline(4, 27, 29, cwh[5])
    # Track display, chrome rotary jog dial & illuminated buttons
    c.rect(6, 29, 12, 30, gls[1])
    c.hline(7, 11, 29, gls[6])
    c.rect(15, 29, 17, 30, wht[6])  # chrome jog wheel
    c.px(20, 29, tel[5])
    c.px(22, 29, ora[5])
    c.px(24, 29, pnk[4])
    c.hline(4, 27, 31, stl[5])
    c.hline(4, 27, 32, kur[1])

    # Lower acoustic subwoofer grille & glowing bass cone (x=8..23, y=33..43)
    c.rect(8, 33, 23, 43, kur[1])
    for gy in range(34, 43, 2):
        for gx in range(9 + (gy % 2), 23, 2):
            c.px(gx, gy, kur[0])
    # Circular chrome-ringed bass woofer
    c.ellipse(15.5, 38.0, 4.8, 4.5, stl[4])
    c.ellipse(15.5, 38.0, 3.6, 3.3, kur[0])
    c.ellipse(15.5, 38.0, 1.8, 1.6, gls[5])
    c.px(15, 37, wht[6])

    # Flared chrome stabilizer feet (y=44..45)
    c.rect(3, 44, 9, 45, stl[4])
    c.hline(4, 8, 44, cwh[5])
    c.rect(22, 44, 28, 45, stl[3])
    c.hline(3, 9, 45, kur[0])
    c.hline(22, 28, 45, kur[0])
    c.hline(10, 21, 44, gls[4])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-mes-spill-dc (2x1 = 32x16, Class C, decal=True)
# Walkable mess deck decal of spilled neon-blue nutrient drink and tipped cup.
# ---------------------------------------------------------------------------
def make_mes_spill_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Organic multi-lobed neon-blue puddle (x=9..27, y=2..14) + detached splash droplets
    lobes = [
        (13.5, 9.0, 5.2, 3.0),
        (19.5, 8.2, 6.2, 4.3),
        (24.2, 10.0, 4.0, 2.6),
        (17.0, 5.2, 3.8, 2.2),
        (15.5, 11.5, 3.6, 2.0),
    ]
    # 1) Outer wet surface-tension rim (dark sapphire/cyan — zero pure black!)
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx + 0.9, ry + 0.8, blu[1])
    # 2) Mid glowing blue-cyan nutrient drink body
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx, ry, blu[3])
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx - 0.2, ly - 0.2, rx * 0.76, ry * 0.76, gls[4])
    # 3) Bioluminescent cyan-mint core swirls
    c.ellipse(19.2, 8.0, 3.8, 2.3, gls[5])
    c.ellipse(13.8, 9.0, 2.6, 1.5, tel[4])
    c.ellipse(23.8, 10.0, 2.0, 1.2, gls[5])

    # Crisp specular liquid-meniscus glints along top-left puddle ridges
    for sx, sy, sc in [
        (15, 4, wht[6]), (16, 4, gls[6]), (17, 4, gls[6]),
        (19, 5, wht[6]), (20, 5, gls[6]), (21, 6, tel[5]),
        (12, 7, wht[6]), (13, 7, gls[6]),
        (23, 9, wht[6]),
    ]:
        c.px(sx, sy, sc)

    # Detached neon splash droplets around the spill
    c.rect(28, 5, 29, 6, blu[2])
    c.px(28, 5, gls[6])
    c.rect(29, 10, 30, 11, blu[3])
    c.px(29, 10, tel[5])
    c.px(12, 3, gls[5])
    c.px(25, 4, blu[3])

    # Tipped-over space beverage tumbler lying on its side on the left (x=2..10, y=5..11)
    c.hline(3, 10, 11, asp[0])  # subtle 1px floor contact shadow under cup
    # Metallic cup base cap on left (x=2..3, y=6..10)
    c.vline(2, 7, 9, stl[2])
    c.vline(3, 6, 10, stl[4])
    c.px(3, 6, wht[5])
    # White insulated polymer cup body lying horizontally (x=4..9, y=5..10)
    c.rect(4, 5, 9, 10, cwh[3])
    c.hline(4, 9, 5, wht[6])     # top-lit upper cylinder highlight
    c.hline(4, 9, 6, cwh[5])
    c.hline(4, 9, 10, cwh[1])    # shaded underside of cylinder
    # Orange/cyan ration-cup stripe band at x=6
    c.vline(6, 5, 10, ora[4])
    c.px(6, 5, ora[5])
    # Foreshortened oval open cup mouth at right (x=9..10, y=5..10) pouring neon liquid!
    c.vline(9, 5, 10, cwh[5])
    c.vline(10, 6, 9, blu[1])    # dark hollow cup interior
    c.hline(9, 11, 8, gls[5])    # bright neon stream spilling out of open mouth
    c.hline(10, 12, 9, tel[5])
    c.px(10, 8, wht[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-mes-repli", 3, 3, "Class A", make_mes_repli),
    ("sf-w01-mes-table", 3, 2, "Class A", make_mes_table),
    ("sf-w01-mes-bar", 4, 2, "Class A", make_mes_bar),
    ("sf-w01-mes-stool", 1, 2, "Class A", make_mes_stool),
    ("sf-w01-mes-coffee", 2, 3, "Class A", make_mes_coffee),
    ("sf-w01-mes-tray", 2, 2, "Class A", make_mes_tray),
    ("sf-w01-mes-cooler", 3, 3, "Class A", make_mes_cooler),
    ("sf-w01-mes-booth", 3, 2, "Class A", make_mes_booth),
    ("sf-w01-mes-juke", 2, 3, "Class A", make_mes_juke),
    ("sf-w01-mes-spill-dc", 2, 1, "Class C", make_mes_spill_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Space Station - Batch sf01_b08 Mess Hall, Food Synthesizer & Star Lounge Bar (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
