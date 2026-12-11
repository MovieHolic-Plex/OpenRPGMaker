#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM02 batch fm02_b01.

World: farm_valley
Wave: fm02_village_shops_craft / Batch: fm02_b01
Title: 시골 잡화점·씨앗 상점·계산대 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             warm top-left key light; Class C decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared warm oak wood plank & pixel helpers
# ---------------------------------------------------------------------------
def fill_wood_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cha",
    vertical: bool = False,
    light_bias: int = 0,
    seed: int = 1,
) -> None:
    """Fill a directional top-left-lit warm wood plank plane with subtle grain."""
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Directional gradient: warmer/lighter top-left, slightly deeper bottom-right
            fx = (x - x0) / max(1, (x1 - x0))
            fy = (y - y0) / max(1, (y1 - y0))
            idx = int(round((n - 2) - (0.7 * fx + 0.8 * fy) * 1.6)) + light_bias
            if vertical:
                if (x - x0) % 4 == 0:
                    idx -= 1
                elif ((y + x * 3 + seed) % 11) == 0:
                    idx += 1
            else:
                if (y - y0) % 3 == 0 and y != y0:
                    idx -= 1
                elif ((x + y * 5 + seed) % 13) == 0:
                    idx += 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def draw_seed_packet(
    c: Canvas,
    x: int,
    y: int,
    bg_hi: RGBA,
    bg_sh: RGBA,
    icon_main: RGBA,
    icon_sub: RGBA,
    kind: int,
) -> None:
    """Draw a 5x7 illustrated crop seed packet at (x..x+4, y..y+6)."""
    crm = R["cream"]
    wht = R["white"]
    dw = R["darkwood"]
    grn = R["green"]

    # Packet paper body (5x7)
    c.rect(x, y, x + 4, y + 6, crm[5])
    # Top sealed crimp header
    c.hline(x, x + 4, y, wht[6])
    c.px(x + 4, y, crm[4])
    # Illustrated colored crop panel inside packet
    c.rect(x + 1, y + 1, x + 3, y + 5, bg_hi)
    c.vline(x + 3, y + 2, y + 5, bg_sh)
    # Bottom right shaded paper edge
    c.vline(x + 4, y + 1, y + 6, crm[3])
    c.hline(x, x + 4, y + 6, dw[2])

    # Tiny distinct crop motif (3x3 centered around x+1..x+3, y+2..y+4)
    if kind == 0:  # round fruit (tomato / melon / blueberry)
        c.rect(x + 1, y + 3, x + 3, y + 4, icon_main)
        c.px(x + 2, y + 2, grn[4])
        c.px(x + 1, y + 3, icon_sub)
    elif kind == 1:  # tapered root (carrot / radish / turnip)
        c.hline(x + 1, x + 3, y + 2, grn[4])
        c.hline(x + 1, x + 3, y + 3, icon_main)
        c.px(x + 2, y + 4, icon_main)
        c.px(x + 1, y + 3, icon_sub)
    elif kind == 2:  # tall ear / stalk (corn / wheat / flower)
        c.vline(x + 2, y + 2, y + 4, icon_main)
        c.px(x + 1, y + 3, icon_sub)
        c.px(x + 3, y + 3, grn[3])
        c.px(x + 2, y + 2, icon_sub)
    else:  # leafy cluster / pod
        c.px(x + 1, y + 2, icon_main)
        c.px(x + 3, y + 2, icon_sub)
        c.hline(x + 1, x + 3, y + 3, icon_main)
        c.px(x + 2, y + 4, icon_sub)


# ---------------------------------------------------------------------------
# 1. fm-w02-shp-seed-rk.png — 48x48 (3x3, Class A)
# 씨앗 상점 3단 컬러 종자 봉투 선반
# ---------------------------------------------------------------------------
def make_shp_seed_rk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    crm = R["cream"]
    wht = R["white"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    pnk = R["pink"]
    rtl = R["rooftile"]
    tel = R["teal"]
    stl = R["steel"]

    # Ground contact shadow (shifted bottom-right)
    c.shadow_under(5, 45, 45, 46, dw[0])
    c.shadow_under(6, 46, 46, 47, wod[0])

    # Outer cabinet silhouette frame (x=3..44, y=2..45)
    # 3/4 Visible wooden crown top plane (y=2..8, 7px deep!)
    c.outline_rect(4, 2, 43, 8, dw[1])
    fill_wood_plane(c, 5, 3, 42, 7, tone="cha", light_bias=1, seed=3)
    c.hline(5, 42, 3, cha[7])  # top-left sunlit crown highlight
    c.hline(5, 42, 8, wod[1])  # front overhang shadow seam

    # Small seed jar & twine spool resting on top of the rack crown for extra 3/4 readability
    # Mini display basket on top-left (x=7..13, y=1..5)
    c.rect(7, 2, 13, 5, cha[4])
    c.outline_rect(7, 2, 13, 5, dw[1])
    c.hline(8, 12, 2, yel[4])
    c.px(9, 1, grn[4])
    c.px(11, 1, red[4])
    # Twine roll & shears on top-right (x=35..40, y=2..5)
    c.rect(36, 2, 39, 5, ced[5])
    c.outline_rect(35, 2, 40, 5, dw[1])
    c.hline(36, 39, 3, crm[5])

    # Signboard header fascia (y=9..14, x=3..44)
    c.rect(3, 9, 44, 14, cha[4])
    c.outline_rect(3, 9, 44, 14, dw[1])
    c.hline(4, 43, 10, cha[6])
    # Cream painted header plaque "SEEDS" (x=8..39, y=10..13)
    c.rect(8, 10, 39, 13, crm[6])
    c.hline(8, 39, 13, crm[4])
    c.vline(8, 10, 13, wod[2])
    c.vline(39, 10, 13, wod[2])
    # Cute green sprout emblems on left & right of header
    c.px(10, 12, fol[3])
    c.px(11, 11, grn[4])
    c.px(11, 12, fol[2])
    c.px(36, 11, grn[4])
    c.px(36, 12, fol[2])
    c.px(37, 12, fol[3])
    # Compact pixel lettering motif in center (x=15..32, y=11..12)
    for lx in (15, 16, 18, 19, 21, 22, 24, 25, 28, 29, 31):
        c.px(lx, 11, fol[1])
    for lx in (16, 18, 19, 21, 22, 24, 26, 28, 31, 32):
        c.px(lx, 12, fol[2])

    # Main stepped rack body & side cheeks (x=3..44, y=15..45)
    c.rect(3, 15, 44, 45, dw[1])
    # Left & right solid oak side cheeks (stepped forward slightly down the front)
    fill_wood_plane(c, 4, 15, 5, 44, tone="cha", vertical=True, light_bias=1)
    fill_wood_plane(c, 42, 15, 43, 44, tone="wood", vertical=True, light_bias=0)
    c.vline(3, 15, 45, dw[1])
    c.vline(6, 15, 40, dw[2])
    c.vline(41, 15, 40, dw[1])
    c.vline(44, 15, 45, dw[0])

    # Recessed dark back panel behind packets (x=7..40, y=15..39)
    c.rect(7, 15, 40, 39, dw[2])

    # 3 Stepped Display Tiers of Colorful Seed Packets (6 packets per row = 18 packets!)
    # Packet width = 5px, gap = 1px -> 6*5 + 5*1 = 35px -> x=6..40 (starts at 7, pitch 6 -> 7,13,19,25,31,37? 37+4=41, let's fit inside x=6..41!)
    c.vline(6, 15, 40, wod[2])
    c.vline(41, 15, 40, dw[1])

    row_specs = [
        # Tier 1 (top, y=15..21, front rail y=21..22)
        (
            15,
            [
                (crm[5], crm[3], red[4], pnk[4], 0),     # Tomato
                (yel[5], yel[3], org[4], org[5], 1),     # Carrot
                (crm[6], yel[3], yel[4], yel[5], 2),     # Sweet Corn
                (pnk[5], pnk[3], wht[6], pnk[3], 1),     # Turnip
                (grn[5], grn[3], grn[3], fol[5], 3),     # Green Pea
                (blu[5], blu[4], blu[3], tel[5], 0),     # Blueberry
            ],
        ),
        # Tier 2 (middle, y=23..29, front rail y=29..30)
        (
            23,
            [
                (yel[5], org[4], org[3], yel[4], 0),     # Pumpkin
                (pnk[5], red[4], red[3], grn[4], 0),     # Strawberry
                (crm[6], crm[4], yel[4], cha[3], 2),     # Sunflower
                (crm[5], rtl[4], rtl[2], pnk[4], 1),     # Eggplant
                (tel[5], tel[3], pnk[4], grn[4], 0),     # Melon
                (grn[5], yel[4], yel[4], grn[3], 0),     # Bell Pepper
            ],
        ),
        # Tier 3 (bottom, y=31..37, front rail y=37..39)
        (
            31,
            [
                (crm[6], crm[4], red[3], wht[6], 1),     # Radish
                (yel[5], cha[5], cha[4], yel[5], 2),     # Golden Wheat
                (ced[6], ced[4], cha[4], cha[6], 0),     # Potato
                (pnk[5], pnk[4], pnk[3], yel[5], 2),     # Wildflower
                (fol[6], fol[4], fol[3], grn[5], 3),     # Herb Kale
                (blu[5], blu[3], R["navy"][3], blu[5], 3),  # Pole Bean
            ],
        ),
    ]

    xs = [6, 12, 18, 24, 30, 36]
    for ry, packets in row_specs:
        for i, (bghi, bgsh, imain, isub, knd) in enumerate(packets):
            px0 = xs[i]
            draw_seed_packet(c, px0, ry, bghi, bgsh, imain, isub, knd)
            # Thin wire divider between pockets
            if i < 5:
                c.vline(px0 + 5, ry + 1, ry + 6, stl[3])

        # Stepped wooden retaining lip + wire guard across front of each tier
        rail_y = ry + 6
        c.hline(6, 41, rail_y - 1, stl[4])  # gleaming thin brass/steel packet wire
        c.hline(5, 42, rail_y, cha[6])      # sunlit top of wooden shelf lip
        c.hline(5, 42, rail_y + 1, cha[4])  # front face of shelf lip
        if rail_y + 2 <= 40:
            c.hline(6, 41, rail_y + 2, dw[1])

    # Lower oak storage drawer base plinth (y=40..44, x=4..43)
    fill_wood_plane(c, 5, 40, 42, 44, tone="wood", light_bias=1)
    c.hline(4, 43, 40, cha[5])
    # Two recessed seed-stock drawers
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.outline_rect(dx0, 41, dx1, 43, dw[1])
        c.hline(dx0 + 1, dx1 - 1, 42, cha[4])
        mid = (dx0 + dx1) // 2
        c.px(mid, 42, yel[5])
        c.px(mid + 1, 42, yel[3])

    # Sturdy corner bracket feet (y=45..46)
    c.hline(3, 44, 45, dw[1])
    c.rect(4, 45, 8, 46, dw[1])
    c.rect(39, 45, 43, 46, dw[0])
    c.hline(5, 7, 45, wod[3])
    c.hline(40, 42, 45, wod[2])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-shp-cnt.png — 48x32 (3x2, Class A)
# 잡화점 원목 계산대·황동 금전등록기
# ---------------------------------------------------------------------------
def make_shp_cnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    red = R["red"]
    grn = R["green"]
    pnk = R["pink"]
    org = R["orange"]
    rtl = R["rooftile"]
    ink = R["ink"]

    # Bottom-right ground contact shadow
    c.shadow_under(4, 46, 29, 30, dw[0])
    c.shadow_under(5, 45, 30, 30, wod[0])

    # --- Counter Base Elevation (x=3..44, y=17..29) ---
    c.rect(3, 17, 44, 29, dw[1])
    fill_wood_plane(c, 4, 18, 43, 27, tone="wood", light_bias=1, seed=5)
    # Cast shadow directly under overhanging countertop bullnose
    c.hline(4, 43, 18, dw[2])

    # 3 Wainscoting Recessed Front Panels
    for px0, px1 in ((6, 16), (19, 28), (31, 41)):
        c.outline_rect(px0, 20, px1, 26, dw[2])
        fill_wood_plane(c, px0 + 1, 21, px1 - 1, 25, tone="cha", vertical=True, light_bias=-1)
        # Top-left inner bevel shadow, bottom-right highlight catch
        c.hline(px0 + 1, px1 - 1, 21, wod[2])
        c.hline(px0 + 1, px1 - 1, 25, cha[5])
        c.vline(px1 - 1, 21, 25, cha[4])

    # Kickplate plinth & corner feet
    c.hline(3, 44, 28, dw[2])
    c.hline(3, 44, 29, dw[0])
    c.hline(4, 9, 28, wod[3])

    # --- Broad 3/4 Polished Oak Countertop Plane (x=2..45, y=8..17, 10px deep!) ---
    c.outline_rect(2, 8, 45, 17, dw[1])
    fill_wood_plane(c, 3, 9, 44, 15, tone="cha", light_bias=2, seed=2)
    # Crisp horizontal plank join lines & sunlit top-left bevel
    c.hline(3, 44, 9, cha[7])
    c.vline(3, 9, 15, cha[7])
    c.hline(3, 44, 12, flw[3])
    # Front bullnose edge (y=16..17)
    c.hline(3, 44, 16, cha[5])
    c.hline(3, 44, 17, wod[2])
    c.px(2, 8, (0, 0, 0, 0))
    c.px(45, 8, (0, 0, 0, 0))
    c.px(3, 8, dw[1])
    c.px(44, 8, dw[1])

    # --- Prop 1 (Left): Antique Ornate Brass Cash Register (x=5..17, y=2..14) ---
    # Countertop shadow cast to bottom-right of register
    c.rect(7, 13, 18, 15, wod[2])
    # Register stepped brass base drawer (x=5..16, y=10..14)
    c.outline_rect(5, 10, 16, 14, dw[1])
    c.rect(6, 11, 15, 13, yel[3])
    c.hline(6, 15, 11, yel[4])
    c.hline(7, 14, 13, cha[4])  # drawer seam
    c.px(10, 13, yel[5])        # brass drawer knob
    # Sloped upper brass turret & key housing (x=6..15, y=5..10)
    c.outline_rect(6, 5, 15, 10, dw[1])
    c.rect(7, 6, 14, 9, yel[4])
    c.vline(7, 6, 9, yel[5])
    c.vline(14, 6, 9, yel[2])
    # White key buttons arranged in neat rows
    for kx in (8, 10, 12):
        c.px(kx, 8, wht[6])
        c.px(kx + 1, 9, crm[5])
    # Top price display marquee window ("SALE" pop-up flags, x=7..14, y=2..5)
    c.outline_rect(7, 2, 14, 5, dw[1])
    c.rect(8, 3, 13, 4, crm[6])
    c.px(8, 3, wht[6])
    c.px(9, 4, ink[1])
    c.px(11, 4, ink[1])
    c.px(12, 3, yel[5])
    # Side hand crank on right (x=16..18, y=7..10)
    c.px(16, 8, yel[3])
    c.px(17, 8, yel[4])
    c.px(17, 7, cha[5])
    c.px(17, 6, dw[1])

    # --- Prop 2 (Center): Open Shop Ledger & Brass Inkwell (x=20..31, y=9..15) ---
    c.rect(21, 15, 31, 15, flw[2])
    c.outline_rect(20, 10, 30, 14, wod[1])
    # Open twin cream pages with red leather spine
    c.rect(21, 11, 24, 13, crm[6])
    c.rect(26, 11, 29, 13, crm[5])
    c.vline(25, 10, 14, rtl[2])  # leather spine
    # Tiny ruled ink lines
    c.hline(22, 24, 12, crm[2])
    c.hline(27, 28, 12, crm[2])
    # Inkwell & feather quill at (x=31..32, y=8..11)
    c.rect(31, 10, 32, 11, ink[1])
    c.px(31, 9, yel[4])
    c.px(32, 8, wht[6])
    c.px(33, 7, crm[5])

    # --- Prop 3 (Right): Glass Candy Jar & Wrapped Twine Parcel (x=34..43, y=4..14) ---
    # Countertop shadow
    c.hline(36, 43, 14, flw[2])
    # Glass apothecary jar (x=35..41, y=5..13)
    c.outline_rect(35, 6, 41, 13, gls[1])
    c.rect(36, 7, 40, 12, gls[4])
    # Colorful candies piled inside jar
    c.px(36, 12, red[4])
    c.px(37, 12, yel[4])
    c.px(38, 12, grn[4])
    c.px(39, 12, pnk[4])
    c.px(40, 12, org[4])
    c.px(36, 11, yel[5])
    c.px(37, 11, pnk[4])
    c.px(38, 11, red[4])
    c.px(39, 11, yel[4])
    c.px(40, 11, grn[3])
    c.px(37, 10, grn[4])
    c.px(38, 10, org[4])
    c.px(39, 10, red[3])
    # Crisp white glass specular shine on top-left of jar
    c.vline(36, 7, 10, wht[6])
    c.px(37, 7, gls[6])
    # Brass jar lid + knob (x=36..40, y=4..6)
    c.hline(36, 40, 6, yel[3])
    c.hline(36, 40, 5, yel[5])
    c.px(38, 4, yel[4])
    c.px(35, 6, (0, 0, 0, 0))
    c.px(41, 6, (0, 0, 0, 0))
    c.px(36, 6, dw[1])
    c.px(40, 6, dw[1])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-shp-barrel.png — 48x32 (3x2, Class A)
# 잡화점 곡물·콩 오픈 나무통 3종 (옥수수·백미·팥 + 스쿱)
# ---------------------------------------------------------------------------
def draw_single_grain_barrel(
    c: Canvas,
    cx: int,
    y_top: int,
    grain_cols: list[RGBA],
    scoop_right: bool,
    tag_accent: RGBA,
) -> None:
    """Draw one 14px-wide coopered 3/4 open grain barrel centered around cx..cx+13."""
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    stl = R["steel"]
    ibu = R["ibushi"]
    crm = R["cream"]

    x0 = cx
    x1 = cx + 13
    # Barrel silhouette: top ellipse y_top..y_top+8 (9px tall!), front stave belly y_top+8..28
    # Ground contact shadow
    c.shadow_under(x0 + 2, x1 + 1, 28, 29, dw[0])

    # Stave body with subtle curved barrel bulge (wider in middle y=15..22, tapered at top/bottom)
    for y in range(y_top + 5, 28):
        taper = 0
        if y <= y_top + 6 or y >= 26:
            taper = 1
        if y == 27:
            taper = 2
        lx = x0 + taper
        rx = x1 - taper
        for x in range(lx, rx + 1):
            rel = x - x0
            if x == lx or x == rx or y == 27:
                col = dw[1] if x == lx else dw[0]
            else:
                # Curved coopered oak staves lit from top-left
                if rel in (1, 2):
                    col = cha[5]
                elif rel in (3, 4, 5):
                    col = cha[6]
                elif rel in (6, 7, 8):
                    col = cha[4]
                elif rel in (9, 10):
                    col = cha[3]
                else:
                    col = wod[2]
                # Vertical stave seam grooves every 3px
                if rel in (4, 7, 10):
                    col = wod[2] if rel < 8 else wod[1]
            c.px(x, y, col)

    # Two curved riveted wrought-iron hoops following 3/4 barrel curvature
    for hy_base in (y_top + 11, y_top + 18):
        for x in range(x0, x1 + 1):
            rel = x - x0
            curve = 0 if rel in (0, 1, 12, 13) else (1 if rel in (2, 3, 10, 11) else 2)
            hy = hy_base + curve
            if c.get_a(x, hy) == 255:
                if x in (x0, x1) or c.get_a(x - 1, hy) == 0 or c.get_a(x + 1, hy) == 0:
                    c.px(x, hy, stl[1])
                else:
                    hcol = ibu[5] if rel <= 5 else (ibu[3] if rel <= 9 else stl[1])
                    c.px(x, hy, hcol)
                    if c.get_a(x, hy + 1) == 255:
                        c.px(x, hy + 1, stl[1])
        # Bright iron rivets
        c.px(x0 + 4, hy_base + 2, stl[6])
        c.px(x0 + 9, hy_base + 2, ibu[4])

    # Small parchment label tag pinned between the two hoops
    c.rect(x0 + 5, y_top + 14, x0 + 8, y_top + 17, crm[5])
    c.hline(x0 + 5, x0 + 8, y_top + 14, crm[6])
    c.hline(x0 + 6, x0 + 7, y_top + 16, tag_accent)

    # 3/4 Open Top Oak Rim Ellipse (y_top..y_top+8)
    rim_rows = [
        (0, 4, 9),
        (1, 2, 11),
        (2, 1, 12),
        (3, 0, 13),
        (4, 0, 13),
        (5, 0, 13),
        (6, 1, 12),
        (7, 2, 11),
        (8, 4, 9),
    ]
    for dy, rlx, rrx in rim_rows:
        yy = y_top + dy
        for rx in range(rlx, rrx + 1):
            xx = x0 + rx
            is_edge = (
                dy in (0, 8)
                or rx in (rlx, rrx)
                or (dy in (1, 7) and rx in (rlx + 1, rrx - 1))
            )
            if is_edge:
                if dy == 0 or (dy <= 3 and rx == rlx):
                    c.px(xx, yy, dw[1])
                elif dy == 8:
                    c.px(xx, yy, dw[1])
                else:
                    c.px(xx, yy, cha[6] if rx < 7 else cha[4])
            elif dy == 1 or (dy == 2 and rx <= rlx + 1):
                # Inner shaded oak rim back wall
                c.px(xx, yy, wod[2])
            elif dy == 7:
                # Sunlit front rim thickness
                c.px(xx, yy, cha[7] if rx <= 7 else cha[5])
            else:
                # Mounded bulk grain filling the open barrel mouth!
                # Add subtle mound highlight on top-left of heap
                dist_tl = (rx - 4) + (dy - 3)
                if dist_tl <= 1:
                    gcol = grain_cols[3]
                elif dist_tl <= 4:
                    gcol = grain_cols[2] if ((xx + yy) % 3 != 0) else grain_cols[3]
                elif dist_tl <= 7:
                    gcol = grain_cols[1] if ((xx * 3 + yy) % 3 != 0) else grain_cols[2]
                else:
                    gcol = grain_cols[0]
                c.px(xx, yy, gcol)

    # Mound peak rising 1px slightly in center-top of opening for lush volume
    for mx in range(x0 + 4, x0 + 10):
        c.px(mx, y_top + 2, grain_cols[3] if mx <= x0 + 6 else grain_cols[2])

    # Metal Grain Scoop nestled into the grain mound
    if scoop_right:
        # Scoop bowl inside grain, wooden handle sticking up-right
        c.rect(x0 + 7, y_top + 3, x0 + 9, y_top + 5, stl[4])
        c.px(x0 + 7, y_top + 3, stl[6])
        c.px(x0 + 9, y_top + 5, stl[2])
        c.px(x0 + 10, y_top + 2, cha[6])
        c.px(x0 + 11, y_top + 1, cha[5])
        c.px(x0 + 11, y_top + 2, dw[1])
    else:
        c.rect(x0 + 4, y_top + 3, x0 + 6, y_top + 5, stl[4])
        c.px(x0 + 4, y_top + 3, stl[6])
        c.px(x0 + 6, y_top + 5, stl[2])
        c.px(x0 + 3, y_top + 2, cha[6])
        c.px(x0 + 2, y_top + 1, cha[7])
        c.px(x0 + 2, y_top + 2, dw[1])


def make_shp_barrel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    brk = R["brick"]
    pnk = R["pink"]

    # Low timber shop pallet / floor plank connecting the 3 bulk barrels (x=1..46, y=26..29)
    c.shadow_under(3, 46, 29, 30, dw[0])
    c.outline_rect(1, 26, 46, 29, dw[1])
    fill_wood_plane(c, 2, 27, 45, 28, tone="floorwood", light_bias=0)
    c.hline(2, 45, 27, flw[4])
    c.hline(2, 45, 29, dw[0])

    # Barrel 1 (Left, x=2..15): Golden Corn
    draw_single_grain_barrel(
        c,
        cx=2,
        y_top=3,
        grain_cols=[org[3], yel[3], yel[4], yel[5]],
        scoop_right=False,
        tag_accent=org[3],
    )
    # Barrel 2 (Center, x=17..30, stepped 1px forward for lively 3/4 rhythm): Snowy White Rice
    draw_single_grain_barrel(
        c,
        cx=17,
        y_top=4,
        grain_cols=[crm[3], crm[5], wht[5], wht[6]],
        scoop_right=True,
        tag_accent=R["blue"][3],
    )
    # Barrel 3 (Right, x=32..45): Glossy Red Adzuki Beans
    draw_single_grain_barrel(
        c,
        cx=32,
        y_top=3,
        grain_cols=[red[1], brk[3], red[3], pnk[4]],
        scoop_right=True,
        tag_accent=red[3],
    )

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-shp-shelf.png — 48x48 (3x3, Class A)
# 잡화점 통조림·잼·생활용품 진열장
# ---------------------------------------------------------------------------
def make_shp_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    tel = R["teal"]
    pnk = R["pink"]
    stl = R["steel"]
    gls = R["glass"]
    strw = R["straw"]
    stn = R["stone"]

    # Ground contact shadow
    c.shadow_under(4, 46, 46, 47, dw[0])

    # --- Visible 3/4 Oak Cabinet Roof Plane (x=2..45, y=3..10, 8px deep!) ---
    c.outline_rect(2, 3, 45, 10, dw[1])
    fill_wood_plane(c, 3, 4, 44, 8, tone="cha", light_bias=1, seed=7)
    c.hline(3, 44, 4, cha[7])
    c.hline(3, 44, 9, cha[5])   # crown cornice front bevel
    c.hline(3, 44, 10, dw[1])

    # Extra country store overstock resting ON TOP of the 3/4 cabinet roof!
    # 1) Woven wicker storage hamper on top-left (x=6..15, y=1..7)
    c.outline_rect(6, 2, 15, 7, dw[1])
    c.rect(7, 3, 14, 6, strw[3])
    c.hline(7, 14, 3, strw[5])
    for wx in range(7, 15, 2):
        c.px(wx, 5, cha[4])
    # 2) Stoneware vinegar/molasses jug in top-center (x=20..25, y=1..7)
    c.outline_rect(20, 3, 25, 7, dw[1])
    c.rect(21, 4, 24, 6, ced[5])
    c.hline(21, 24, 6, wod[3])
    c.rect(22, 1, 23, 3, dw[1])
    c.px(22, 2, cha[6])
    # 3) Folded blue & red cloth bolts on top-right (x=31..41, y=2..7)
    c.outline_rect(31, 4, 41, 7, dw[1])
    c.rect(32, 5, 40, 6, blu[4])
    c.hline(32, 39, 5, blu[5])
    c.outline_rect(32, 2, 39, 4, dw[1])
    c.hline(33, 38, 3, red[4])

    # --- Main Shelving Cabinet Frame (x=3..44, y=11..46) ---
    c.rect(3, 11, 44, 46, dw[1])
    # Side stiles & center vertical mullion post (x=23..24)
    fill_wood_plane(c, 4, 11, 5, 44, tone="cha", vertical=True, light_bias=1)
    fill_wood_plane(c, 42, 11, 43, 44, tone="wood", vertical=True, light_bias=0)
    # Recessed dark wood back wall across bays
    c.rect(6, 11, 41, 43, dw[0])
    # Subtle vertical beadboard lines on dark back wall
    for bx in range(8, 41, 4):
        c.vline(bx, 11, 43, dw[1])
    # Center vertical support post (x=23..24)
    fill_wood_plane(c, 23, 11, 24, 43, tone="cha", vertical=True, light_bias=0)

    # Horizontal shelf planks: Shelf 1 at y=20..21, Shelf 2 at y=31..32, Bottom deck at y=43..45
    for sy in (20, 31):
        c.hline(6, 41, sy, cha[6])
        c.hline(6, 41, sy + 1, wod[2])

    # --- Shelf 1 (y=12..19): Jam Jars, Honey & Pickles ---
    # Left bay (x=7..22): 3 berry/apricot jam jars with gingham cloth bonnets
    jam_specs = [
        (7, red[3], red[4], wht[6]),
        (12, yel[3], yel[5], red[4]),
        (17, grn[3], grn[4], crm[6]),
    ]
    for jx, c_dark, c_lit, lid_c in jam_specs:
        c.rect(jx, 14, jx + 3, 19, c_dark)
        c.vline(jx + 1, 14, 18, c_lit)
        c.px(jx + 1, 15, wht[6])  # glass glint
        c.hline(jx, jx + 3, 13, lid_c)
        c.hline(jx + 1, jx + 2, 12, lid_c)
        c.rect(jx + 1, 16, jx + 2, 17, crm[5])  # tiny paper label

    # Right bay (x=26..40): Tall olive-oil glass bottles & honey pot
    for bx, bcol, b_hi in ((26, tel[3], tel[5]), (30, gls[3], gls[5])):
        c.rect(bx, 14, bx + 2, 19, bcol)
        c.vline(bx, 14, 18, b_hi)
        c.px(bx + 1, 12, cha[6])
        c.px(bx + 1, 13, gls[5])
    # Golden honey crock (x=35..40, y=14..19)
    c.outline_rect(35, 14, 40, 19, dw[1])
    c.rect(36, 15, 39, 18, yel[4])
    c.hline(36, 39, 15, yel[5])
    c.hline(36, 39, 13, cha[5])

    # --- Shelf 2 (y=23..30): Canned Tins, Biscuit Boxes & Tea Caddies ---
    # Left bay (x=7..22): Stacked cylindrical soup/tomato cans & blue biscuit tin
    for cx0, band_c in ((7, red[4]), (11, org[4])):
        c.rect(cx0, 25, cx0 + 2, 30, stl[4])
        c.vline(cx0, 25, 30, stl[6])
        c.hline(cx0, cx0 + 2, 27, band_c)
        c.hline(cx0, cx0 + 2, 28, crm[6])
        c.hline(cx0, cx0 + 2, 24, stl[5])
    # Lithographed blue tea/biscuit tin (x=15..21, y=24..30)
    c.outline_rect(15, 24, 21, 30, blu[1])
    c.rect(16, 25, 20, 29, blu[3])
    c.hline(16, 20, 24, yel[4])
    c.rect(17, 26, 19, 28, crm[6])
    c.px(18, 27, red[4])

    # Right bay (x=26..40): Yellow spice boxes & pink soap/sweet tins
    c.outline_rect(26, 24, 31, 30, dw[1])
    c.rect(27, 25, 30, 29, yel[4])
    c.hline(27, 30, 25, yel[5])
    c.hline(27, 30, 27, red[3])

    c.outline_rect(33, 25, 36, 30, red[1])
    c.rect(34, 26, 35, 29, pnk[4])
    c.hline(33, 36, 25, stl[5])

    c.rect(38, 24, 40, 30, grn[3])
    c.vline(38, 24, 30, grn[4])
    c.hline(38, 40, 24, yel[4])
    c.px(39, 27, crm[6])

    # --- Shelf 3 / Tall Lower Bay (y=33..42): Plump Flour Sacks & Household Goods ---
    # Left bay (x=7..22): Two plump tied white flour & grain sacks
    for sx, emblem_c in ((7, red[3]), (15, blu[3])):
        # Plump tied cloth sack (6px wide, y=35..42 + tied ears at y=33..34)
        c.rect(sx + 1, 35, sx + 5, 42, crm[5])
        c.vline(sx, 36, 41, crm[6])
        c.vline(sx + 6, 36, 41, kin[2])
        c.hline(sx + 1, sx + 5, 42, kin[2])
        # Tied sack neck & cord
        c.hline(sx + 2, sx + 4, 34, red[3])
        c.px(sx + 1, 33, crm[6])
        c.px(sx + 3, 33, crm[5])
        c.px(sx + 5, 33, kin[3])
        # Flour mill stamp on belly
        c.rect(sx + 2, 37, sx + 4, 39, emblem_c)
        c.px(sx + 3, 38, yel[5])

    # Right bay (x=26..40): Stoneware pickle crock + wooden soap crate
    # Stoneware crock (x=26..32, y=35..42)
    c.outline_rect(26, 35, 32, 42, stn[1])
    c.rect(27, 36, 31, 41, stn[4])
    c.vline(27, 36, 41, stn[5])
    c.hline(27, 31, 38, blu[3])
    c.hline(27, 31, 34, cha[5])
    # Wooden household crate with coiled rope/soap (x=34..40, y=36..42)
    c.outline_rect(34, 37, 40, 42, dw[1])
    c.rect(35, 38, 39, 41, cha[5])
    c.hline(35, 39, 39, dw[2])
    c.hline(35, 37, 36, strw[4])
    c.hline(38, 39, 36, pnk[4])

    # Base Plinth & Bracket Feet (y=43..46)
    c.hline(4, 43, 43, cha[6])
    c.hline(4, 43, 44, wod[3])
    c.hline(3, 44, 45, dw[1])
    c.rect(4, 45, 8, 46, dw[1])
    c.rect(39, 45, 43, 46, dw[0])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-shp-veggie.png — 48x32 (3x2, Class A)
# 상점 앞 경사 목재 야채 진열 박스 (토마토·호박·잎채소)
# ---------------------------------------------------------------------------
def make_shp_veggie() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    red = R["red"]
    pnk = R["pink"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]
    wht = R["white"]
    crm = R["cream"]
    stl = R["steel"]
    asp = R["asphalt"]
    strw = R["straw"]

    # Ground contact shadow
    c.shadow_under(4, 46, 29, 30, dw[0])

    # --- Lower Timber Stand & Under-Shelf (x=3..44, y=22..29) ---
    # Back shadowed under-space with slatted bottom rack
    c.rect(5, 22, 42, 26, dw[0])
    c.hline(6, 41, 26, wod[2])
    c.hline(6, 41, 27, dw[1])
    # Spare woven harvest basket & burlap potato sack tucked under the stand!
    c.outline_rect(9, 23, 18, 26, dw[1])
    c.rect(10, 24, 17, 25, strw[3])
    c.hline(10, 17, 24, strw[4])
    c.outline_rect(28, 23, 37, 26, dw[1])
    c.rect(29, 24, 36, 25, ced[4])

    # Sturdy 4 front/side oak legs (x=3..6, x=41..44, plus center leg x=22..25)
    for lx0, lx1 in ((3, 6), (22, 25), (41, 44)):
        c.outline_rect(lx0, 22, lx1, 29, dw[1])
        fill_wood_plane(c, lx0 + 1, 22, lx1 - 1, 28, tone="cha", vertical=True)

    # --- 3/4 Slanted Wooden Produce Crate Body (x=2..45, y=3..22) ---
    # High back rail (y=3..5, x=4..43) tilting forward down to front lip (y=17..22, x=2..45)
    c.outline_rect(4, 3, 43, 6, dw[1])
    fill_wood_plane(c, 5, 4, 42, 5, tone="cha", light_bias=1)
    c.hline(5, 42, 4, cha[7])

    # Sloped left & right cheek boards widening slightly from x=4..43 at top to x=2..45 at front
    for y in range(5, 18):
        shift = 0 if y < 9 else (1 if y < 13 else 2)
        lx = 4 - shift
        rx = 43 + shift
        c.px(lx, y, dw[1])
        c.px(lx + 1, y, cha[6])
        c.px(lx + 2, y, cha[4])
        c.px(rx - 2, y, cha[5])
        c.px(rx - 1, y, wod[3])
        c.px(rx, y, dw[0])

    # Dark crate bed interior + two wooden compartment dividers (x=16..17, x=30..31)
    c.rect(5, 6, 42, 17, dw[1])
    for dx in (16, 30):
        fill_wood_plane(c, dx, 5, dx + 1, 17, tone="cha", vertical=True, light_bias=1)

    # --- Compartment 1 (Left, x=5..15, y=6..17): Ripe Red Vine Tomatoes ---
    tomatoes = [
        (7, 8, 2), (11, 8, 2), (14, 9, 2),
        (6, 11, 2), (10, 11, 2), (13, 12, 2),
        (7, 14, 2), (11, 14, 2), (14, 15, 2),
    ]
    for tx, ty, r in tomatoes:
        c.ellipse(tx, ty, r + 0.3, r + 0.1, red[2])
        c.ellipse(tx - 0.3, ty - 0.3, r - 0.3, r - 0.4, red[4])
        c.px(tx - 1, ty - 1, pnk[4])  # glossy shine
        c.px(tx, ty - 1, grn[4])      # green tomato calyx stem

    # --- Compartment 2 (Center, x=18..29, y=6..17): Golden Squash & Mini Pumpkins ---
    squashes = [
        (20, 8, yel[4], yel[5], org[3]),
        (25, 8, org[3], org[4], org[2]),
        (28, 9, yel[3], yel[5], org[3]),
        (20, 12, org[4], yel[4], org[2]),
        (24, 12, yel[4], yel[5], org[3]),
        (28, 13, org[3], org[4], org[1]),
        (20, 15, yel[3], yel[5], cha[4]),
        (25, 15, org[3], org[5], org[2]),
    ]
    for sx, sy, c_mid, c_hi, c_rib in squashes:
        c.rect(sx - 2, sy - 1, sx + 1, sy + 1, c_mid)
        c.hline(sx - 1, sx, sy - 2, c_hi)
        c.px(sx - 1, sy - 1, c_hi)
        c.vline(sx, sy - 1, sy + 1, c_rib)
        c.px(sx, sy - 2, fol[2])  # dark green squash stem

    # --- Compartment 3 (Right, x=32..42, y=6..17): Crisp Farm Lettuce, Greens & Leeks ---
    greens = [
        (34, 8, fol[4], grn[5]), (38, 8, grn[3], grn[5]), (41, 9, fol[3], fol[5]),
        (34, 12, grn[3], grn[5]), (38, 12, fol[4], fol[6]), (41, 13, grn[3], grn[4]),
        (34, 15, fol[3], grn[4]), (38, 15, grn[4], grn[5]),
    ]
    for gx, gy, g_mid, g_hi in greens:
        c.ellipse(gx, gy, 2.3, 1.9, fol[2])
        c.rect(gx - 1, gy - 1, gx + 1, gy, g_mid)
        c.px(gx - 1, gy - 1, g_hi)
        c.px(gx, gy, g_hi)
    # Crisp white leek stalks peeking diagonally at top-right (x=39..42, y=5..8)
    c.line(39, 8, 41, 6, wht[6])
    c.line(40, 8, 42, 6, crm[5])
    c.px(42, 5, grn[4])
    c.px(41, 5, grn[5])

    # --- Front Crate Apron Plank & Mini Chalk Price Tags (x=2..45, y=17..22) ---
    c.outline_rect(2, 17, 45, 22, dw[1])
    fill_wood_plane(c, 3, 18, 44, 21, tone="cha", light_bias=1)
    c.hline(3, 44, 17, cha[7])  # sunlit front lip top edge
    # Iron corner straps
    for ix in (3, 44):
        c.vline(ix, 18, 21, stl[2])
        c.px(ix, 19, stl[5])
    # 3 mini slate chalk price plaques centered under each bin
    for tx0 in (8, 21, 35):
        c.rect(tx0, 19, tx0 + 5, 21, asp[1])
        c.px(tx0 + 1, 20, yel[5])
        c.px(tx0 + 3, 20, wht[6])
        c.px(tx0 + 4, 20, wht[5])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-shp-sign.png — 32x32 (2x2, Class A)
# 상점 앞 메뉴·시세 분필 입간판 (3/4 A-Frame Sandwich Board)
# ---------------------------------------------------------------------------
def make_shp_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    asp = R["asphalt"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    tel = R["teal"]
    stl = R["steel"]

    # Ground shadows under front legs AND rear A-frame legs (proving 3D A-frame depth!)
    c.shadow_under(6, 11, 28, 30, dw[0])
    c.shadow_under(20, 25, 28, 30, dw[0])
    c.shadow_under(23, 28, 25, 27, dw[0])
    c.shadow_under(10, 25, 26, 28, wod[0])

    # --- Rear A-Frame Board & Back Leg Peeking Out on Right/Back (3/4 depth) ---
    # Rear right leg slanting backward to (x=24..27, y=6..26)
    for y in range(6, 27):
        rx = 23 + ((y - 6) // 6)
        c.px(rx, y, wod[3])
        c.px(rx + 1, y, wod[2])
        c.px(rx + 2, y, dw[1])
    # Rear left leg foot peeking inside open arch (x=10..12, y=24..26)
    c.rect(10, 24, 11, 26, wod[2])
    c.vline(12, 24, 26, dw[1])
    # Side folding brass/steel spreader chain between front & rear right legs
    c.hline(23, 26, 19, stl[4])
    c.px(24, 20, stl[3])

    # --- Top 3/4 Hinge Ridge Cap (x=6..24, y=2..5) ---
    c.outline_rect(6, 2, 24, 5, dw[1])
    fill_wood_plane(c, 7, 3, 23, 4, tone="cha", light_bias=2)
    c.hline(7, 23, 3, cha[7])
    # Twin brass top hinges
    for hx in (9, 20):
        c.rect(hx, 3, hx + 1, 5, yel[4])
        c.px(hx, 3, yel[5])

    # --- Front Slanted Oak-Framed Chalkboard (x=5..24, y=5..24) ---
    c.outline_rect(5, 5, 24, 24, dw[1])
    # Oak wooden border (2px wide)
    fill_wood_plane(c, 6, 5, 23, 23, tone="cha", light_bias=1)
    c.vline(6, 6, 23, cha[7])
    c.hline(6, 23, 5, cha[6])
    c.vline(23, 6, 23, cha[4])
    c.hline(6, 23, 23, cha[5])  # chalk ledge tray at bottom!
    # Tiny white & pink chalk sticks resting on the bottom ledge
    c.hline(10, 12, 23, wht[6])
    c.hline(18, 19, 23, R["pink"][4])

    # Dark slate chalkboard panel (x=8..21, y=7..22)
    c.outline_rect(8, 7, 21, 22, ibu[0])
    for sy in range(8, 22):
        for sx in range(9, 21):
            col = asp[1] if ((sx + sy) % 5 != 0) else asp[2]
            c.px(sx, sy, col)

    # --- Colorful Chalk Farm Menu Drawings & Prices ---
    # Top yellow chalk header bar ("FRESH")
    c.hline(10, 19, 9, yel[5])
    c.px(11, 9, yel[4])
    c.px(14, 9, yel[4])
    c.px(17, 9, yel[4])
    c.hline(10, 19, 10, ibu[2])

    # Item 1 (y=12..13): Red Tomato icon + chalk price
    c.rect(10, 12, 11, 13, red[4])
    c.px(10, 11, grn[4])
    c.px(13, 13, ibu[4])
    c.hline(15, 19, 12, wht[6])
    c.px(16, 13, wht[5])
    c.px(19, 13, wht[5])

    # Item 2 (y=15..16): Orange Carrot / Corn icon + chalk price
    c.px(10, 15, grn[4])
    c.px(11, 15, org[4])
    c.px(11, 16, org[5])
    c.px(13, 16, ibu[4])
    c.hline(15, 18, 15, yel[5])
    c.px(19, 16, wht[6])

    # Item 3 (y=18..20): Fresh Milk / Turnip icon + chalk price
    c.px(10, 18, tel[5])
    c.rect(10, 19, 11, 20, wht[6])
    c.px(13, 20, ibu[4])
    c.hline(15, 19, 19, grn[5])
    c.px(17, 20, wht[5])

    # --- Sturdy Front Left & Right Oak Legs (y=24..29) ---
    for lx0, lx1 in ((5, 8), (21, 24)):
        c.outline_rect(lx0, 24, lx1, 29, dw[1])
        fill_wood_plane(c, lx0 + 1, 24, lx1 - 1, 28, tone="cha", vertical=True)

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-shp-basket.png — 32x32 (2x2, Class A)
# 잡화점 쇼핑용 고리버들 손바구니 랙 (Nested Wicker Baskets on Stand)
# ---------------------------------------------------------------------------
def make_shp_basket() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    strw = R["straw"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_under(5, 29, 28, 30, dw[0])

    # --- Low Slatted Oak Display Stand (x=3..28, y=22..29) ---
    c.outline_rect(3, 22, 28, 27, dw[1])
    fill_wood_plane(c, 4, 23, 27, 26, tone="wood", light_bias=1)
    c.hline(4, 27, 22, cha[6])
    # Cream painted "TAKE ONE" front tag plate on stand apron
    c.rect(11, 24, 20, 26, crm[6])
    c.hline(12, 19, 25, red[3])
    # 4 short stand feet
    c.rect(4, 27, 7, 29, dw[1])
    c.rect(24, 27, 27, 29, dw[0])
    c.hline(5, 6, 28, wod[3])
    c.hline(25, 26, 28, wod[2])

    # Corner wooden guide rods steadying the basket stack (x=4..5, x=26..27, y=12..22)
    for gx, hi in ((4, cha[6]), (26, wod[3])):
        c.vline(gx, 12, 22, dw[1])
        c.vline(gx + 1, 12, 22, hi)
        c.px(gx + 1, 11, cha[7])

    # --- Stack of 4 Nested Woven Wicker Shopping Baskets (x=6..25, y=6..22) ---
    # Lower body taper + woven cross-hatch basket belly (y=19..22)
    c.outline_rect(7, 19, 24, 22, dw[1])
    for y in range(19, 22):
        for x in range(8, 24):
            wcol = cha[5] if ((x + y) % 2 == 0) else strw[3]
            if x >= 20:
                wcol = cha[3] if ((x + y) % 2 == 0) else wod[3]
            c.px(x, y, wcol)

    # 3 Lower Nested Braided Basket Rims (stepping up at y=18..19, y=15..16, y=12..13)
    for ry in (18, 15, 12):
        # Shadow crease directly under upper basket rim
        c.hline(7, 24, ry + 1, wod[1])
        # Braided willow rim band
        c.hline(6, 25, ry, dw[1])
        for x in range(7, 25):
            bcol = strw[5] if (x % 2 == 0 and x < 18) else (cha[6] if x < 20 else cha[4])
            c.px(x, ry, bcol)
        # Woven wall strip between rims
        if ry > 12:
            for x in range(7, 25):
                c.px(x, ry - 1, cha[4] if (x % 2 == 0) else org[3])
            c.px(6, ry - 1, dw[1])
            c.px(25, ry - 1, dw[1])

    # --- Top Basket with Full 3/4 Open Woven Interior (x=5..26, y=6..12) ---
    rim_shape = [
        (6, 8, 23),
        (7, 6, 25),
        (8, 5, 26),
        (9, 5, 26),
        (10, 5, 26),
        (11, 6, 25),
        (12, 7, 24),
    ]
    for yy, lx, rx in rim_shape:
        for x in range(lx, rx + 1):
            is_outer = (
                yy in (6, 12)
                or x in (lx, rx)
                or (yy in (7, 11) and x in (lx + 1, rx - 1))
            )
            if is_outer:
                if yy == 6 or x == lx:
                    c.px(x, yy, dw[1])
                elif x == rx or yy == 12:
                    c.px(x, yy, dw[1])
                else:
                    c.px(x, yy, strw[5] if x < 17 else cha[5])
            elif yy == 7:
                # Braided back rim highlight + inner shadow
                c.px(x, yy, strw[4] if (x % 2 == 0) else cha[5])
            elif yy == 11:
                # Thick braided front rim catching warm top-left sun
                c.px(x, yy, strw[5] if (x % 2 == 0 and x < 19) else cha[6])
            else:
                # Deep 3/4 interior woven wicker bottom & shaded inner back wall!
                if yy == 8:
                    icol = wod[1] if (x % 2 == 0) else cha[2]
                else:
                    icol = cha[3] if ((x + yy) % 2 == 0) else wod[2]
                c.px(x, yy, icol)

    # Charming red-and-white gingham cloth liner corner & ribbon knot on front-left rim
    c.rect(8, 10, 11, 12, red[4])
    c.px(9, 10, wht[6])
    c.px(11, 11, wht[6])
    c.px(8, 12, red[2])
    c.px(10, 12, pnk_or_red := R["pink"][5])

    # --- Twin Arched Wicker Handles Rising Above Top Basket (y=2..9) ---
    # Rear handle (slightly higher/back, x=10..21, y=2..7)
    c.hline(13, 18, 2, dw[1])
    c.hline(13, 18, 3, cha[5])
    c.px(11, 3, dw[1])
    c.px(12, 3, cha[6])
    c.px(19, 3, cha[4])
    c.px(20, 3, dw[1])
    c.vline(10, 4, 7, dw[1])
    c.vline(11, 4, 7, cha[5])
    c.vline(20, 4, 7, cha[3])
    c.vline(21, 4, 7, dw[1])

    # Front handle (arching gracefully at y=4..9, x=9..22, wrapped grip in center)
    c.hline(13, 18, 4, strw[5])
    c.hline(13, 18, 5, cha[6])
    c.px(11, 5, strw[4])
    c.px(12, 5, strw[5])
    c.px(19, 5, cha[5])
    c.px(20, 5, cha[4])
    c.vline(9, 6, 9, dw[1])
    c.vline(10, 6, 9, strw[5])
    c.vline(21, 6, 9, cha[4])
    c.vline(22, 6, 9, dw[1])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-shp-icebox.png — 32x48 (2x3, Class A)
# 우유·버터 보관 목재 얼음 냉장고 (Oak & Brass Dairy Icebox)
# ---------------------------------------------------------------------------
def make_shp_icebox() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    blu = R["blue"]
    stl = R["steel"]

    # Ground contact shadow
    c.shadow_under(5, 29, 45, 47, dw[0])

    # --- Visible 3/4 Golden-Oak Top Lid Plane (x=3..28, y=3..11, 9px deep!) ---
    c.outline_rect(3, 3, 28, 11, dw[1])
    fill_wood_plane(c, 4, 4, 27, 9, tone="cha", light_bias=2, seed=4)
    c.hline(4, 27, 4, cha[7])
    c.vline(4, 4, 9, cha[7])
    c.hline(4, 27, 10, cha[5])  # overhanging molded cornice edge
    c.hline(4, 27, 11, dw[1])

    # Dairy props resting on top of the icebox roof (stoneware butter crock & glass milk bottle)
    # Stoneware crock (x=7..12, y=1..7)
    c.outline_rect(7, 2, 12, 7, dw[1])
    c.rect(8, 3, 11, 6, crm[5])
    c.vline(8, 3, 6, wht[6])
    c.hline(8, 11, 5, blu[3])
    c.hline(9, 10, 1, cha[6])
    # Wooden 2-bottle carrier crate on top-right (x=17..25, y=2..8)
    c.outline_rect(17, 4, 25, 8, dw[1])
    c.rect(18, 5, 24, 7, cha[5])
    # Twin glass milk bottles sticking up inside carrier
    for mx in (19, 22):
        c.rect(mx, 2, mx + 1, 5, wht[6])
        c.px(mx, 1, red[4])
        c.px(mx + 1, 1, red[3])

    # --- Main Oak Icebox Cabinet Body (x=4..27, y=12..45) ---
    c.rect(4, 12, 27, 45, dw[1])
    fill_wood_plane(c, 5, 12, 26, 42, tone="cha", light_bias=1, seed=9)
    c.vline(5, 12, 42, cha[6])
    c.vline(26, 12, 42, wod[3])

    # --- Upper Ice Block Compartment Door (x=6..25, y=13..22) ---
    c.outline_rect(6, 13, 25, 22, dw[1])
    fill_wood_plane(c, 7, 14, 24, 21, tone="cha", light_bias=0)
    # Inner recessed panel bevel
    c.outline_rect(8, 15, 23, 20, wod[2])
    c.hline(9, 22, 19, cha[6])
    # Brass "ICE" nameplate plaque in center (x=13..18, y=16..18)
    c.rect(13, 16, 18, 18, yel[4])
    c.hline(13, 18, 16, yel[5])
    c.hline(14, 17, 17, dw[2])
    # Antique ornate brass strap hinges (left) & lever latch (right)
    for hy in (15, 20):
        c.hline(5, 8, hy, yel[4])
        c.px(6, hy, yel[5])
    c.rect(23, 17, 25, 18, yel[5])
    c.px(24, 19, yel[3])

    # Horizontal oak rail between upper ice chest and lower chilled dairy cabinet
    c.hline(5, 26, 23, cha[6])

    # --- Lower Glass-Front Chilled Dairy Compartment (x=6..25, y=24..40) ---
    c.outline_rect(6, 24, 25, 40, dw[1])
    fill_wood_plane(c, 7, 25, 24, 39, tone="cha", light_bias=0)
    # Brass strap hinges (left) & heavy latch (right)
    for hy in (27, 37):
        c.hline(5, 8, hy, yel[4])
        c.px(6, hy, yel[5])
    c.rect(23, 31, 25, 33, yel[5])
    c.px(24, 33, yel[3])

    # Double-pane insulated glass display window (x=9..22, y=26..38)
    c.outline_rect(9, 26, 22, 38, dw[2])
    c.rect(10, 27, 21, 37, gls[1])  # cool chilled dark-blue interior

    # Wire rack shelf at y=32
    c.hline(10, 21, 32, stl[5])

    # Top Dairy Shelf (y=28..31): 3 Chilled White Glass Milk Bottles with red foil caps!
    for bx in (11, 15, 19):
        c.rect(bx, 29, bx + 1, 31, wht[6])
        c.vline(bx + 1, 29, 31, crm[4])
        c.px(bx, 28, red[4])
        c.px(bx + 1, 28, red[3])

    # Bottom Dairy Shelf (y=33..37): Golden Wrapped Butter Bricks & Farmhouse Cheese Wheel!
    # Stacked golden butter blocks (x=11..15, y=34..37)
    c.rect(11, 35, 15, 37, yel[4])
    c.hline(11, 15, 35, yel[5])
    c.rect(12, 33, 14, 34, yel[5])
    # Waxed cheddar cheese wheel (x=17..20, y=34..37)
    c.rect(17, 34, 20, 37, org[4])
    c.hline(17, 20, 34, yel[4])
    c.px(18, 36, org[2])

    # Crisp diagonal icy glass window reflection streaks
    c.line(10, 30, 13, 27, gls[6])
    c.px(11, 29, wht[6])
    c.line(18, 37, 21, 34, gls[5])

    # --- Carved Base Apron, Meltwater Tin Drip Pan & Sturdy Legs (y=41..45) ---
    c.hline(4, 27, 41, cha[6])
    c.hline(4, 27, 42, wod[3])
    # Open arch under cabinet showing gleaming tin meltwater drip pan (x=9..22, y=43..45)
    c.rect(8, 43, 23, 45, dw[0])
    c.rect(10, 43, 21, 44, stl[4])
    c.hline(10, 21, 43, stl[6])
    # Left & right carved oak bracket legs
    c.outline_rect(4, 42, 8, 45, dw[1])
    c.rect(5, 43, 7, 44, cha[5])
    c.outline_rect(23, 42, 27, 45, dw[0])
    c.rect(24, 43, 26, 44, wod[3])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-shp-mail.png — 16x32 (1x2, Class A)
# 시골 마을 목재 우체통·신문함 (Painted Red Rural Mailbox + Raised Flag + Timber Post)
# ---------------------------------------------------------------------------
def make_shp_mail() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]
    pnk = R["pink"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    stl = R["steel"]
    blu = R["blue"]
    mos = R["moss"]
    stn = R["stone"]

    # Ground contact shadow
    c.shadow_under(4, 13, 29, 30, dw[0])

    # --- Sturdy Hewn Timber Post & Base Stones/Grass (x=6..10, y=18..29) ---
    c.outline_rect(6, 18, 10, 29, dw[1])
    fill_wood_plane(c, 7, 19, 9, 28, tone="cha", vertical=True, light_bias=1)
    c.vline(7, 19, 28, cha[6])
    c.vline(9, 19, 28, wod[3])
    # Diagonal wooden corbel brace under newspaper box (x=4..6, y=19..21)
    c.px(5, 19, cha[5])
    c.px(4, 19, dw[1])
    c.px(5, 20, dw[1])
    # Mossy river pebble & grass tuft collar at post foot (y=27..29)
    c.rect(4, 28, 6, 29, stn[3])
    c.px(4, 28, stn[5])
    c.px(5, 27, mos[4])
    c.px(11, 28, mos[3])
    c.px(11, 29, mos[1])
    c.px(12, 29, stn[2])

    # --- Open Wooden Newspaper Cubby Mounted Under Mailbox (x=3..12, y=14..19) ---
    c.outline_rect(3, 14, 12, 19, dw[1])
    c.rect(4, 15, 11, 18, cha[4])
    # Open front cubby mouth (x=4..8, y=15..18) with rolled white newspaper sticking out!
    c.rect(4, 15, 8, 18, dw[0])
    # Rolled morning newspaper + blue string band
    c.rect(3, 16, 7, 17, wht[6])
    c.hline(3, 7, 17, crm[4])
    c.px(2, 16, wht[5])
    c.px(2, 17, crm[3])
    c.vline(5, 16, 17, blu[4])

    # --- 3/4 Painted Red Metal Arched Rural Mailbox (x=2..13, y=5..14) ---
    # Arched barrel roof top silhouette (y=5..7) + vertical sides (y=8..14)
    # Visible curved 3/4 top arch catching warm sunlight!
    c.hline(4, 11, 5, red[0])
    c.hline(3, 12, 6, red[0])
    c.hline(4, 11, 6, red[4])
    c.hline(5, 9, 6, pnk[4])  # glossy painted metal top arch highlight!

    c.outline_rect(2, 7, 13, 14, red[0])
    c.rect(3, 7, 12, 13, red[3])
    # Top-left bright painted metal plane (y=7..9)
    c.hline(3, 11, 7, red[4])
    c.hline(4, 8, 7, pnk[4])
    c.hline(3, 11, 8, red[4])
    # Receding right flank shading (x=9..12, y=8..13)
    c.rect(9, 9, 12, 13, brk[3])
    c.vline(12, 8, 13, red[1])

    # Front curved mailbox door (x=2..8, y=7..14) separated by crisp dark seam at x=8
    c.vline(8, 7, 13, red[1])
    c.rect(3, 8, 7, 13, red[3])
    c.hline(4, 6, 8, red[4])
    # Steel door pull latch handle at top-front of door (x=4..6, y=9)
    c.hline(4, 6, 9, stl[6])
    c.px(5, 10, stl[3])
    # Tiny white house number plate on front door (x=4..6, y=11..12)
    c.hline(4, 6, 12, crm[6])
    c.px(5, 12, red[2])

    # --- Raised Mail Signal Flag on Right Flank (x=11..14, y=2..11) ---
    # Steel pivot rivet & vertical flagstaff rising cleanly above the red arch!
    c.px(11, 11, stl[5])
    c.vline(12, 2, 11, stl[4])
    c.vline(11, 2, 5, dw[1])
    # Crisp bright golden-brass & cream signal flag waving right at y=2..5 (x=12..14)
    c.rect(12, 2, 14, 4, yel[5])
    c.hline(12, 14, 4, yel[4])
    c.px(14, 2, wht[6])
    c.px(14, 3, yel[4])
    c.outline_rect(11, 1, 15, 5, (0, 0, 0, 0))  # ensure outer margin clean
    # Re-stamp crisp outline around raised flag
    c.hline(12, 14, 1, dw[1])
    c.vline(15, 2, 4, dw[1])
    c.hline(13, 14, 5, dw[1])
    c.vline(11, 2, 4, dw[1])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-shp-mat-dc.png — 32x16 (2x1, Class C, decal=true)
# 상점 입구 웰컴 야자 현관 매트 (Walkable Woven Brown Coir Welcome Doormat Decal)
# ---------------------------------------------------------------------------
def make_shp_mat_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    strw = R["straw"]
    org = R["orange"]
    fol = R["foliage"]
    red = R["red"]

    # Flat walkable Class C floor decal (x=2..29, y=2..13, 28x12px)
    # 1px thin floor contact shadow along bottom/right edge only (zero vertical extrusion!)
    c.hline(4, 29, 14, wod[0])
    c.vline(30, 4, 13, wod[0])

    # Rounded braided coir outer border (x=2..29, y=2..13)
    for y in range(2, 14):
        for x in range(2, 30):
            # Clip 4 outer corner pixels so woven corners look softly rounded
            if (x in (2, 29)) and (y in (2, 13)):
                continue
            is_outer = (
                y in (2, 13)
                or x in (2, 29)
                or (x in (3, 28) and y in (2, 3, 12, 13))
            )
            if is_outer:
                if y == 2 or x == 2:
                    col = cha[3] if ((x + y) % 2 == 0) else wod[2]
                else:
                    col = dw[1] if ((x + y) % 2 == 0) else wod[1]
            elif y in (3, 12) or x in (3, 28):
                # Braided rope inner trim border
                col = cha[6] if ((x + y) % 2 == 0) else strw[3]
                if y == 12 or x == 28:
                    col = cha[4] if ((x + y) % 2 == 0) else ced[3]
            else:
                # Tactile coconut-coir bristle field (x=4..27, y=4..11)
                m = (x * 3 + y * 5) % 5
                if m in (0, 1):
                    col = cha[5]
                elif m == 2:
                    col = strw[3]
                elif m == 3:
                    col = cha[6]
                else:
                    col = org[3]
            c.px(x, y, col)

    # Subtle natural coir bristle fringe ticks on left & right ends
    for fy in (4, 6, 8, 10, 12):
        c.px(1, fy, cha[3] if (fy % 4 == 0) else wod[2])
        c.px(30, fy - 1, wod[2])

    # Dyed dark forest-green & espresso decorative inner rule (x=4..27, y=4..11)
    c.hline(5, 26, 4, fol[2])
    c.hline(5, 26, 11, fol[1])
    c.vline(4, 5, 10, fol[2])
    c.vline(27, 5, 10, fol[1])

    # Cute dyed red berry & green leaf sprig accents on left (x=5..6) and right (x=25..26)
    c.px(6, 7, red[2])
    c.px(5, 8, fol[2])
    c.px(6, 9, fol[3])
    c.px(25, 7, red[2])
    c.px(26, 8, fol[2])
    c.px(25, 9, fol[3])

    # Crisp dyed pixel "OPEN" welcome stencil centered on mat (y=6..9, x=9..22)
    glyphs = {
        # O (x=9..11)
        9: [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3)],
        # P (x=13..15)
        13: [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3)],
        # E (x=17..19)
        17: [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2), (0, 3), (1, 3), (2, 3)],
        # N (x=21..23)
        21: [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3)],
    }
    # Shift x by -1 so x=8..22 sits symmetrically between x=6 and x=25!
    for gx0, pts in glyphs.items():
        bx = gx0 - 1
        for dx, dy in pts:
            # Subtle light coir tuft below/right for crisp contrast
            if c.get_a(bx + dx, 6 + dy + 1) == 255 and (6 + dy + 1) <= 10:
                c.px(bx + dx, 6 + dy + 1, strw[4])
        for dx, dy in pts:
            c.px(bx + dx, 6 + dy, dw[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-shp-seed-rk", 3, 3, "Class A", make_shp_seed_rk),
    ("fm-w02-shp-cnt", 3, 2, "Class A", make_shp_cnt),
    ("fm-w02-shp-barrel", 3, 2, "Class A", make_shp_barrel),
    ("fm-w02-shp-shelf", 3, 3, "Class A", make_shp_shelf),
    ("fm-w02-shp-veggie", 3, 2, "Class A", make_shp_veggie),
    ("fm-w02-shp-sign", 2, 2, "Class A", make_shp_sign),
    ("fm-w02-shp-basket", 2, 2, "Class A", make_shp_basket),
    ("fm-w02-shp-icebox", 2, 3, "Class A", make_shp_icebox),
    ("fm-w02-shp-mail", 1, 2, "Class A", make_shp_mail),
    ("fm-w02-shp-mat-dc", 2, 1, "Class C (decal)", make_shp_mat_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b01 General Store & Seed Shop (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
