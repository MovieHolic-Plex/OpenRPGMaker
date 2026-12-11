#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b03.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b03
Title: 강남 찻집·만두집·국수 노점 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_steam_wisp(c: Canvas, bx: int, by: int, height: int = 6, phase: int = 0) -> None:
    """Delicate curling white steam puff rising upward."""
    wht = R["white"]
    cwt = R["coolwhite"]
    for i in range(height):
        yy = by - i
        sway = int(round(math.sin((i + phase) * 0.95) * 1.2))
        xx = bx + sway
        if i == 0:
            c.px(xx, yy, cwt[3])
        elif i < height - 2:
            c.px(xx, yy, wht[6] if i % 2 == 1 else wht[5])
            if i in (2, 3):
                c.px(xx + (1 if sway >= 0 else -1), yy, cwt[4])
        else:
            c.px(xx, yy, cwt[4] if i == height - 2 else cwt[3])


def draw_bamboo_steamer_stack(c: Canvas, cx: int, base_y: int, rx: int, tiers: int, open_buns: bool = True) -> None:
    """3/4 woven golden-bamboo steamer basket stack filled with plump white buns."""
    dwd = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    wht = R["white"]
    crm = R["cream"]

    tier_h = 4
    for t in range(tiers):
        ty_bot = base_y - t * tier_h
        ty_top = ty_bot - tier_h
        # Cylinder wall of bamboo steamer tier
        for y in range(ty_top + 1, ty_bot + 1):
            for x in range(cx - rx, cx + rx + 1):
                if x == cx - rx or x == cx + rx or y == ty_bot:
                    c.px(x, y, dwd[0])
                else:
                    nx = (x - cx) / max(rx, 1)
                    if y == ty_top + 2:
                        # Woven split-bamboo hoop band
                        col = cha[7] if nx < -0.25 else (cha[6] if nx < 0.35 else cha[4])
                        if (x + t) % 3 == 0:
                            col = cha[5] if nx < 0.2 else cha[3]
                    else:
                        col = cha[6] if nx < -0.3 else (cha[5] if nx < 0.3 else cha[3])
                    c.px(x, y, col)
        # Rim ring between tiers
        c.hline(cx - rx + 1, cx + rx - 1, ty_top + 1, wod[2])

    top_cy = base_y - tiers * tier_h + 0.5
    c.ellipse(cx, top_cy, rx, 2.8, dwd[0])
    c.ellipse(cx, top_cy, rx - 1.0, 2.0, cha[6])
    c.ellipse(cx, top_cy + 0.3, rx - 2.0, 1.4, wod[2])

    if open_buns:
        # Plump steamed white baozi buns nestled inside open top basket
        bun_offsets = [(-3, -0.5), (0, -1.2), (3, -0.4), (-1, 0.7), (2, 0.7)]
        for ox, oy in bun_offsets:
            if abs(ox) <= rx - 2:
                bx = int(round(cx + ox))
                by = int(round(top_cy + oy))
                c.rect(bx - 1, by - 1, bx + 1, by, wht[5])
                c.px(bx - 1, by - 1, wht[6])
                c.px(bx, by - 1, crm[4])  # pleated bun crown dot
                c.px(bx + 1, by, crm[3])
    else:
        # Woven domed bamboo lid
        c.ellipse(cx, top_cy - 0.5, rx - 1.0, 2.1, cha[5])
        for x in range(cx - rx + 2, cx + rx - 1):
            for y in range(int(top_cy) - 2, int(top_cy) + 2):
                if ((x + y) % 2 == 0) and c.get_alpha(x, y) == 255:
                    c.px(x, y, cha[6] if x <= cx else cha[4])
        # Braided bamboo handle loop on lid center
        c.hline(cx - 1, cx + 1, int(top_cy) - 2, dwd[1])
        c.px(cx, int(top_cy) - 2, cha[7])


# ---------------------------------------------------------------------------
# 1. mu-w02-tea-stall — 64x48px (4x3, Class A)
# 천막 친 길거리 호빵·왕만두 노점 — Cloth-canopied street stall with steaming
# bamboo bun baskets and signboard.
# ---------------------------------------------------------------------------
def make_tea_stall() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    nav = R["navy"]
    blu = R["blue"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]
    stl = R["steel"]
    mid = R["midori"]

    # Ground contact shadow footprint
    c.ellipse(31.5, 44.5, 29.0, 2.8, kur[0])
    c.rect(5, 43, 58, 45, kur[0])
    c.hline(7, 56, 46, kur[1])

    # Back shaded interior backdrop between posts (gives crisp contrast for steam!)
    c.rect(7, 15, 49, 27, dwd[1])
    c.hline(7, 49, 15, kur[0])
    c.hline(7, 49, 16, dwd[0])
    # Subtle back wooden slat shelf inside stall
    c.hline(8, 48, 22, wod[2])
    c.hline(8, 48, 23, dwd[2])

    # Back-shelf stacked spare bowls & vinegar bottles
    for bx in (32, 36):
        c.rect(bx, 19, bx + 2, 21, wht[4])
        c.hline(bx, bx + 2, 19, blu[3])
    c.rect(41, 18, 43, 21, cha[3])
    c.px(42, 17, red[3])

    # --- Four Vertical Bamboo/Timber Stall Posts ---
    # Back-right post behind signboard area
    c.rect(48, 13, 50, 42, dwd[0])
    c.vline(49, 14, 41, cha[3])

    # Front-left main timber post (x=5..7, y=13..45) & front-right post (x=54..56, y=13..45)
    for px0, is_left in ((5, True), (54, False)):
        c.rect(px0, 13, px0 + 2, 45, dwd[0])
        c.vline(px0 + 1, 14, 44, cha[5] if is_left else cha[4])
        # Bamboo/iron joint lashings
        for jy in (18, 27, 41):
            c.hline(px0, px0 + 2, jy, dwd[1])
            c.px(px0 + 1, jy, cha[6])

    # --- Main Stall Counter Body (x=6..53, y=25..44) ---
    c.rect(6, 25, 53, 44, dwd[0])
    # 3/4 Polished warm timber counter tabletop (y=26..32)
    for y in range(26, 33):
        shade = cha[6] if y <= 27 else (cha[5] if y <= 30 else cha[4])
        c.hline(7, 52, y, shade)
        # Plank join lines
        if y in (28, 31):
            c.hline(7, 52, y, flw[3])
    c.hline(7, 51, 26, cha[7])  # top-left bevel highlight
    c.hline(7, 52, 33, wod[2])  # front lip molding

    # Front vertical paneled wooden apron (y=34..43) with woven bamboo lattice insets
    c.rect(7, 34, 52, 43, wod[2])
    for pan_x0, pan_x1 in ((9, 21), (24, 37), (40, 50)):
        c.frame(pan_x0, 35, pan_x1, 42, dwd[1])
        for py in range(36, 42):
            for px in range(pan_x0 + 1, pan_x1):
                weave = cha[4] if (px + py) % 2 == 0 else cha[3]
                if py == 36:
                    weave = cha[3]
                c.px(px, py, weave)
    # Center stove firebox vent inset in left-front apron (under steamer)
    c.rect(12, 37, 18, 42, kur[0])
    c.hline(13, 17, 37, stl[2])
    c.hline(13, 17, 41, org[3])
    c.px(14, 40, org[5])
    c.px(15, 40, red[4])
    c.px(16, 41, org[4])

    # --- Steaming Hearth Ring & Stacked Bamboo Bun Baskets on Left Counter ---
    # Cast-iron cauldron base ring recessed into counter (cx=16, cy=28)
    c.ellipse(16.0, 28.5, 7.2, 2.8, kur[0])
    c.ellipse(16.0, 28.2, 6.2, 2.1, stl[2])
    c.px(11, 28, stl[4])
    # Tall 3-tier open steaming basket stack (x=10..22)
    draw_bamboo_steamer_stack(c, cx=16, base_y=28, rx=6, tiers=3, open_buns=True)

    # Second 2-tier lidded bamboo steamer stack right beside it (x=24..34)
    draw_bamboo_steamer_stack(c, cx=29, base_y=29, rx=5, tiers=2, open_buns=False)

    # Open woven bamboo display tray of fresh oversized white & golden buns (x=36..46, y=25..30)
    c.ellipse(41.0, 28.5, 5.5, 2.6, dwd[0])
    c.ellipse(41.0, 28.3, 4.6, 1.9, cha[5])
    for bx, by, is_gold in ((39, 27, False), (42, 27, False), (40, 28, True), (43, 28, False)):
        c.rect(bx - 1, by - 1, bx + 1, by, cha[7] if is_gold else wht[6])
        c.px(bx + 1, by, cha[5] if is_gold else crm[4])
        c.px(bx, by - 1, red[3] if not is_gold else org[4])  # traditional red stamp dot on baozi!

    # Chili-oil condiment pot & bamboo tongs on front-right counter corner (x=47..51)
    c.rect(48, 27, 50, 30, dwd[0])
    c.rect(48, 28, 50, 29, red[2])
    c.px(48, 28, red[4])
    c.hline(48, 50, 27, crm[5])

    # --- Hanging Red Paper Lantern under Left Canopy Eave (x=8..12, y=15..21) ---
    c.vline(10, 14, 15, dwd[0])
    c.rect(8, 16, 12, 20, red[0])
    c.rect(9, 17, 11, 19, red[3])
    c.px(9, 17, org[4])
    c.px(10, 18, org[5])
    c.hline(9, 11, 16, cha[5])
    c.hline(9, 11, 20, cha[4])
    c.px(10, 21, red[3])

    # --- Vertical Wooden Calligraphy Signboard ('왕만두/包子') on Right Side (x=51..61, y=15..36) ---
    # Horizontal support arm projecting right from post
    c.rect(55, 16, 62, 18, dwd[0])
    c.hline(56, 61, 17, cha[5])
    # Hanging cords
    c.px(57, 19, cha[4])
    c.px(60, 19, cha[4])
    # Framed signboard plaque (x=55..62, y=20..37)
    c.rect(55, 20, 62, 37, dwd[0])
    c.frame(56, 21, 61, 36, cha[4])
    c.vline(56, 21, 36, cha[6])
    c.rect(57, 22, 60, 35, crm[5])
    c.vline(57, 22, 34, crm[6])
    # Crisp pixel ink calligraphy characters (2 vertical glyphs + red cinnabar seal at bottom)
    # Upper glyph ('包')
    c.hline(58, 59, 23, kur[1])
    c.px(58, 24, kur[1])
    c.px(60, 24, kur[1])
    c.hline(58, 59, 25, kur[1])
    c.px(58, 26, kur[1])
    c.hline(58, 60, 27, kur[1])
    # Lower glyph ('子')
    c.hline(58, 60, 29, kur[1])
    c.px(59, 30, kur[1])
    c.hline(58, 60, 31, kur[1])
    c.px(59, 32, kur[1])
    # Red shop seal stamp
    c.rect(58, 33, 59, 34, red[3])

    # --- 3/4 Sloped Jiangnan Indigo-and-Hemp Striped Cloth Canopy (x=2..59, y=2..16) ---
    # Top bamboo ridge pole (y=2..3, x=6..55)
    c.rect(5, 2, 56, 4, dwd[0])
    c.hline(6, 55, 2, cha[7])
    c.hline(6, 55, 3, cha[5])
    # Protruding bamboo ridge ends
    c.rect(3, 2, 5, 3, cha[6])
    c.rect(56, 2, 58, 3, cha[4])
    c.px(3, 3, dwd[0])
    c.px(58, 3, dwd[0])

    # Pitched 3/4 top awning slope (y=4..12, flares slightly forward from x=5..56 to x=2..59)
    for y in range(4, 13):
        t = (y - 4) / 8.0
        lx = int(round(5 - 3 * t))
        rx = int(round(56 + 3 * t))
        c.px(lx, y, nav[0])
        c.px(rx, y, nav[0])
        for x in range(lx + 1, rx):
            # Perspective stripe fan from center x=30.5
            rel = (x - 30.5) / (1.0 + 0.14 * t)
            stripe_idx = int(math.floor((rel + 32.0) / 5.5))
            is_indigo = (stripe_idx % 2 == 0)
            # Top-left directional lighting across pitched cloth
            lit = (x < 34 and y < 9)
            if is_indigo:
                col = blu[3] if (y == 4 and x < 38) else (nav[3] if lit else nav[2])
                if y == 12:
                    col = nav[4]  # front awning fold highlight
            else:
                col = crm[6] if (y <= 5 and x < 36) else (crm[5] if lit else crm[4])
                if y == 12:
                    col = crm[6]
            # Subtle bamboo rafter crease every stripe boundary
            if int(math.floor((rel + 32.0) % 5.5)) == 0:
                col = nav[1] if is_indigo else crm[3]
            c.px(x, y, col)

    # Hanging front scalloped cloth valance (y=13..16, x=2..59)
    c.hline(2, 59, 13, nav[0])
    for x in range(3, 59):
        stripe_idx = int(math.floor((x - 30.5) / 6.2 + 6))
        is_indigo = (stripe_idx % 2 == 0)
        flap_h = 3 if (x % 6) in (1, 2, 3, 4) else 2
        for dy in range(flap_h):
            yy = 14 + dy
            if dy == flap_h - 1:
                c.px(x, yy, red[3] if not is_indigo else nav[0])  # crimson trim stitch
            else:
                c.px(x, yy, nav[1] if is_indigo else crm[3])
        c.px(x, 14 + flap_h, nav[0])

    # Curling white steam wisps rising from open bun steamer against shaded under-canopy!
    draw_steam_wisp(c, 13, 21, height=6, phase=0)
    draw_steam_wisp(c, 17, 20, height=6, phase=2)
    draw_steam_wisp(c, 20, 21, height=5, phase=4)

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-tea-nood — 48x32px (3x2, Class A)
# 국수 삶는 솥·면발 거치대 포장마차 — Wheeled wooden street noodle cart with
# boiling broth pot and hanging dried noodles.
# ---------------------------------------------------------------------------
def make_tea_nood() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    stl = R["steel"]
    grn = R["green"]
    brk = R["brick"]

    # Ground contact shadow
    c.ellipse(22.5, 29.0, 20.0, 2.2, kur[0])
    c.hline(5, 40, 30, kur[1])

    # Back wheel peek (slightly higher/behind main body at cx=22, cy=22)
    c.ellipse(22.0, 23.0, 4.5, 4.5, dwd[1])

    # Left wooden support leg (x=6..8, y=23..29)
    c.rect(6, 23, 8, 29, dwd[0])
    c.vline(7, 24, 28, cha[4])

    # --- Push Handles extending to the Right (x=37..46, y=13..18) ---
    # Back handle bar (higher in 3/4)
    c.line(36, 13, 44, 13, dwd[0])
    c.line(36, 14, 44, 14, cha[5])
    c.px(45, 13, cha[6])
    # Front handle bar (lower in 3/4)
    c.line(37, 16, 46, 16, dwd[0])
    c.line(37, 17, 46, 17, cha[6])
    c.line(37, 18, 45, 18, dwd[0])

    # --- Main Wooden Noodle Cart Chassis (x=4..38, y=11..25) ---
    c.rect(4, 11, 38, 25, dwd[0])
    # 3/4 Top wooden work deck (y=12..16)
    for y in range(12, 17):
        c.hline(5, 37, y, cha[6] if y <= 13 else cha[5])
    c.hline(5, 36, 12, cha[7])
    c.hline(5, 37, 17, wod[2])

    # Front cart body: left clay/brick firebox housing (x=5..19, y=18..24) + right timber cabinet (x=20..37, y=18..24)
    c.rect(5, 18, 19, 24, brk[2])
    for by in (19, 21, 23):
        c.hline(5, 19, by, brk[1])
    for bx in (8, 13, 17):
        c.px(bx, 18, brk[3])
        c.px(bx + 1, 20, brk[3])
    # Glowing stove mouth under broth cauldron (x=9..14, y=20..24)
    c.rect(9, 20, 14, 24, kur[0])
    c.hline(10, 13, 20, stl[2])
    c.hline(10, 13, 23, org[4])
    c.px(11, 22, org[5])
    c.px(12, 22, red[4])

    # Right paneled condiment drawer & cupboard
    c.rect(20, 18, 37, 24, flw[2])
    c.frame(21, 19, 36, 23, dwd[1])
    c.vline(28, 19, 23, dwd[1])
    c.px(24, 21, org[4])  # brass drawer pull
    c.px(32, 21, org[4])

    # --- Boiling Cast-Iron Broth Cauldron on Left Deck (cx=12.5, cy=12.5) ---
    # Brick collar rim
    c.ellipse(12.5, 13.5, 7.2, 3.6, dwd[0])
    c.ellipse(12.5, 13.2, 6.4, 3.0, brk[3])
    # Wide iron pot rim & belly
    c.ellipse(12.5, 12.0, 6.2, 3.2, kur[0])
    c.ellipse(12.5, 11.7, 5.4, 2.6, stl[2])
    c.hline(8, 13, 9, stl[4])  # metallic rim highlight
    # Simmering golden bone broth with floating noodles & green scallions
    c.ellipse(12.5, 11.9, 4.4, 1.9, cha[6])
    c.hline(9, 15, 12, cha[7])
    c.px(10, 11, crm[6])  # rolling boil bubble
    c.px(13, 12, crm[6])
    c.px(11, 12, grn[3])  # chopped scallion fleck
    c.px(14, 11, grn[4])
    # Long wooden ladle handle angled out top-left (x=4..9, y=7..11)
    c.line(9, 11, 4, 7, dwd[0])
    c.line(9, 10, 5, 7, cha[5])

    # Rising broth steam wisps (y=2..8)
    draw_steam_wisp(c, 10, 7, height=5, phase=1)
    draw_steam_wisp(c, 14, 7, height=6, phase=3)

    # --- Upright Bamboo Noodle Drying/Display Rack on Right Deck (x=21..35, y=2..15) ---
    # Left & right bamboo posts
    for rx in (22, 34):
        c.rect(rx, 2, rx + 1, 15, dwd[0])
        c.vline(rx, 3, 14, cha[5])
    # Top bamboo crossbar (y=2..3, x=21..36)
    c.rect(21, 2, 36, 3, dwd[0])
    c.hline(22, 35, 2, cha[7])

    # Three hanging skeins of pale golden-cream dried wheat noodles (x=24..26, 27..29, 30..32)
    for sx in (24, 27, 30):
        # Red paper wrapper band near top bar
        c.rect(sx, 3, sx + 1, 4, red[3])
        c.px(sx, 3, red[4])
        # Fine vertical noodle strands hanging down to y=11
        for ny in range(5, 12):
            c.px(sx, ny, crm[6] if ny % 2 == 0 else cha[7])
            c.px(sx + 1, ny, cha[6] if ny % 2 == 0 else crm[4])
        # Uneven delicate strand tips
        c.px(sx, 12, crm[5])

    # Stack of blue-and-white porcelain noodle bowls & chopstick jar on front-right deck
    for stack_y in (14, 13):
        c.rect(23, stack_y, 27, stack_y + 1, wht[5])
        c.hline(23, 27, stack_y, blu[3])
        c.px(23, stack_y, wht[6])
    c.hline(24, 26, 15, dwd[0])

    # Bamboo chopstick holder tube with protruding chopsticks (x=31..33, y=11..15)
    c.rect(31, 12, 33, 15, dwd[0])
    c.px(32, 13, cha[4])
    c.px(32, 14, cha[3])
    c.px(31, 10, cha[7])
    c.px(32, 11, cha[6])
    c.px(33, 10, red[3])

    # --- Prominent Spoked Wooden Cartwheel in Foreground (cx=23.5, cy=24.5, r=5.2) ---
    wcx, wcy = 23.5, 24.5
    # Outer iron tire ring
    for y in range(19, 31):
        for x in range(18, 30):
            dist = math.hypot(x - wcx, y - wcy)
            if 4.2 <= dist <= 5.5:
                c.px(x, y, kur[0] if dist > 5.0 else (stl[3] if (x + y) < 47 else kur[2]))
            elif 3.3 <= dist < 4.2:
                # Wooden wheel felloe rim
                c.px(x, y, cha[6] if (x < wcx and y < wcy) else cha[4])
    # 8 Wooden spokes radiating from hub
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):
        c.line(int(wcx), int(wcy), int(wcx + dx), int(wcy + dy), cha[5])
    # Iron & brass axle hub
    c.rect(23, 24, 24, 25, kur[0])
    c.px(23, 24, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-tea-bar — 48x32px (3x2, Class A)
# 찻집 찻잎 항아리·다기 진열 카운터 — Warm timber teahouse counter lined with
# ceramic tea caddies and bamboo scoops.
# ---------------------------------------------------------------------------
def make_tea_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    tel = R["teal"]
    mid = R["midori"]
    wht = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadow
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(4, 43, 30, kur[1])

    # --- Warm Timber Teahouse Counter Structure (x=3..44, y=10..29) ---
    c.rect(3, 10, 44, 28, dwd[0])
    # Corner bracket feet
    c.rect(4, 28, 7, 29, dwd[0])
    c.hline(5, 6, 28, wod[3])
    c.rect(40, 28, 43, 29, dwd[0])
    c.hline(41, 42, 28, wod[2])

    # 3/4 Polished walnut & honey-wood counter top plane (y=11..17)
    for y in range(11, 18):
        col = cha[6] if y <= 12 else (cha[5] if y <= 15 else cha[4])
        c.hline(4, 43, y, col)
    c.hline(4, 42, 11, cha[7])  # crisp top-left highlight edge
    c.vline(4, 11, 17, cha[6])
    # Subtle grain & join line
    c.hline(5, 42, 14, flw[4])
    # Overhanging counter front nosing molding (y=18)
    c.hline(3, 44, 18, dwd[0])
    c.hline(4, 43, 17, wod[3])

    # Front vertical carved teahouse facade (y=19..27): 3 recessed lattice panels
    c.rect(4, 19, 43, 27, wod[2])
    for px0, px1 in ((6, 16), (19, 28), (31, 41)):
        c.frame(px0, 20, px1, 26, dwd[1])
        c.rect(px0 + 1, 21, px1 - 1, 25, flw[3])
        c.hline(px0 + 1, px1 - 1, 21, flw[2])
        # Traditional Jiangnan cloud/fretwork corner dots & center brass boss
        c.px(px0 + 1, 25, flw[4])
        c.px(px1 - 1, 21, dwd[2])
        cx_p = (px0 + px1) // 2
        c.hline(cx_p - 1, cx_p + 1, 23, cha[5])
        c.px(cx_p, 22, cha[6])
        c.px(cx_p, 24, cha[4])
    # Brass corner reinforces on stiles
    for sx in (4, 17, 29, 43):
        c.px(sx, 19, org[4])
        c.px(sx, 27, org[3])

    # --- Three Ceramic Tea Caddies ('찻잎 항아리') Lined on Left-Center Counter ---
    # 1) Left caddy (x=6..12, y=5..14): Jade Longquan Celadon Caddy
    c.ellipse(9.0, 14.0, 3.6, 1.4, dwd[1])  # counter contact shadow
    c.rect(6, 6, 12, 13, tel[0])
    c.px(6, 6, None)
    c.px(12, 6, None)
    for y in range(7, 13):
        c.px(7, y, tel[4])
        c.px(8, y, tel[5])  # specular celadon glaze
        c.px(9, y, tel[4])
        c.px(10, y, tel[3])
        c.px(11, y, tel[2])
    c.px(8, 8, wht[6])  # ceramic specular pinpoint
    # Turned wooden lid
    c.hline(7, 11, 5, dwd[0])
    c.hline(8, 10, 4, dwd[0])
    c.hline(7, 11, 6, cha[5])
    c.px(8, 5, cha[6])
    c.px(9, 5, cha[5])
    # Tilted red diamond '茶' paper label on belly
    c.px(9, 9, red[3])
    c.hline(8, 10, 10, red[3])
    c.px(9, 10, crm[6])
    c.px(9, 11, red[2])

    # 2) Middle-left caddy (x=15..21, y=4..14): Blue-and-White Porcelain Caddy
    c.ellipse(18.0, 14.0, 3.6, 1.4, dwd[1])
    c.rect(15, 5, 21, 13, nav[0])
    c.px(15, 5, None)
    c.px(21, 5, None)
    for y in range(6, 13):
        c.px(16, y, wht[5])
        c.px(17, y, wht[6])
        c.px(18, y, wht[5])
        c.px(19, y, wht[4])
        c.px(20, y, wht[3])
    # Cobalt blue floral band motifs
    c.hline(16, 20, 7, blu[3])
    c.px(17, 7, blu[4])
    c.hline(16, 20, 12, blu[2])
    # Pewter/steel cap
    c.hline(16, 20, 4, kur[1])
    c.hline(17, 19, 3, kur[1])
    c.hline(17, 19, 4, R["steel"][5])
    # Red tea seal
    c.px(18, 9, red[3])
    c.hline(17, 19, 10, red[3])
    c.px(18, 10, crm[6])
    c.px(18, 11, red[2])

    # 3) Middle-right caddy (x=23..29, y=6..14): Russet Yixing Purple-Clay Caddy
    c.ellipse(26.0, 14.0, 3.4, 1.4, dwd[1])
    c.rect(23, 7, 29, 13, dwd[0])
    c.px(23, 7, None)
    c.px(29, 7, None)
    for y in range(8, 13):
        c.px(24, y, brk[4])
        c.px(25, y, brk[5])
        c.px(26, y, brk[3])
        c.px(27, y, brk[2])
        c.px(28, y, brk[1])
    c.hline(24, 28, 6, dwd[0])
    c.hline(25, 27, 6, brk[4])
    c.px(26, 5, org[4])  # brass knob
    c.rect(25, 10, 27, 11, red[3])
    c.px(26, 10, crm[5])

    # --- Dark Slatted Tea Tray ('다반') with Tasting Teapot & Cups + Bamboo Scoops (x=31..42) ---
    c.rect(31, 11, 41, 15, dwd[0])
    c.rect(32, 12, 40, 14, wod[1])
    c.hline(32, 40, 13, dwd[2])  # drainage slat line

    # Small celadon teapot on tray (x=32..36, y=9..13)
    c.rect(33, 10, 35, 12, tel[3])
    c.px(33, 10, tel[5])
    c.px(32, 11, tel[4])  # tiny spout
    c.px(36, 11, dwd[0])  # loop handle
    c.px(34, 9, org[4])   # lid pearl

    # Two tiny white porcelain tasting cups filled with jade tea (x=38..39, 39..40)
    for cx_cup, cy_cup in ((38, 11), (39, 13)):
        c.rect(cx_cup, cy_cup, cx_cup + 1, cy_cup + 1, wht[5])
        c.px(cx_cup, cy_cup, mid[4])

    # Two Curved Golden Bamboo Tea Scoops ('차칙') resting on counter front-left/center (y=15..16)
    # Scoop 1 (x=11..15, y=15..16) with loose green tea leaves inside!
    c.hline(11, 15, 16, dwd[1])
    c.hline(11, 14, 15, cha[7])
    c.px(12, 15, mid[3])  # green tea leaf mound inside bamboo scoop
    c.px(13, 15, mid[4])
    # Scoop 2 angled slightly (x=27..30, y=15..16)
    c.line(27, 16, 30, 15, cha[6])
    c.px(28, 15, cha[7])
    c.px(27, 16, cha[5])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-tea-tbl — 48x32px (3x2, Class A)
# 대나무 찻집 원탁·다과 접시 — Light bamboo teahouse table set with celadon
# teapot, mooncakes, and stools.
# ---------------------------------------------------------------------------
def make_tea_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    mid = R["midori"]
    tel = R["teal"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]

    # Ground contact shadows for two bamboo stools + central round table
    c.ellipse(7.5, 26.5, 5.0, 2.0, kur[0])
    c.ellipse(39.5, 26.5, 5.0, 2.0, kur[0])
    c.ellipse(23.5, 28.0, 9.5, 2.6, kur[0])

    # --- Helper for Left & Right 3/4 Woven Round Bamboo Stools ---
    for scx in (7.5, 39.5):
        ix = int(scx - 3.5)
        # Bamboo legs (left, center-front, right) + circular stretcher ring
        for lx, ly_end in ((ix, 26), (ix + 3, 27), (ix + 7, 26)):
            c.rect(lx, 18, lx + 1, ly_end, dwd[0])
            c.vline(lx, 19, ly_end - 1, cha[5] if lx <= ix + 3 else cha[4])
            c.px(lx, 22, mid[4])  # bamboo node tint
        # Bamboo hoop stretcher connecting legs at y=23..24
        c.hline(ix + 1, ix + 6, 23, dwd[0])
        c.hline(ix + 1, ix + 6, 24, cha[4])
        # 3/4 Woven rattan/bamboo round stool seat (cy=16.5, rx=4.8, ry=2.5)
        c.ellipse(scx, 17.2, 4.8, 2.5, dwd[0])
        c.ellipse(scx, 16.5, 4.8, 2.5, dwd[0])
        c.ellipse(scx, 16.5, 3.8, 1.7, cha[5])
        for sy in range(15, 19):
            for sx in range(int(scx - 3), int(scx + 4)):
                if c.get_alpha(sx, sy) == 255 and (sx + sy) % 2 == 0:
                    c.px(sx, sy, cha[7] if sx <= scx else cha[4])

    # --- Central Round Light Bamboo Teahouse Table (cx=23.5, y=6..29) ---
    # Back bamboo legs (x=18, 28)
    for lx in (18, 28):
        c.rect(lx, 17, lx + 1, 26, dwd[0])
        c.vline(lx, 18, 25, cha[3])

    # Lower bamboo ring stretcher (cx=23.5, cy=24.0, rx=6.8, ry=2.0)
    c.ellipse(23.5, 24.0, 6.8, 2.2, dwd[0])
    c.ellipse(23.5, 24.0, 5.6, 1.3, cha[5])
    c.ellipse(23.5, 24.0, 4.6, 0.7, None)  # hollow ring center!
    # Re-fill shadow where hollow punch overlapped
    for x in range(19, 29):
        if c.get_alpha(x, 24) == 0:
            pass

    # Front bamboo legs (x=15..16, x=31..32, y=16..28) + center front brace
    for lx, hi in ((15, cha[6]), (31, cha[4])):
        c.rect(lx, 16, lx + 1, 28, dwd[0])
        c.vline(lx, 17, 27, hi)
        c.px(lx, 21, mid[5])  # fresh green-gold bamboo node ring
        c.px(lx, 25, mid[4])

    # Curved bamboo Lattice Apron below tabletop (y=16..19, x=15..32)
    c.ellipse(23.5, 14.5, 10.6, 5.6, dwd[0])
    c.ellipse(23.5, 14.2, 9.6, 4.8, cha[4])

    # 3/4 Round Woven Bamboo Tabletop Plane (cx=23.5, cy=12.5, rx=10.8, ry=5.6)
    c.ellipse(23.5, 12.5, 10.8, 5.6, dwd[0])
    for y in range(7, 19):
        for x in range(13, 35):
            dx = (x - 23.5) / 9.8
            dy = (y - 12.5) / 4.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.74:
                    # Segmented outer bamboo rim hoop
                    col = cha[7] if (dx + dy) < -0.1 else (cha[5] if (dx + dy) < 0.5 else cha[4])
                    if (x - y) % 5 == 0:
                        col = mid[5] if (dx + dy) < 0.2 else wod[3]  # bamboo joint segment
                else:
                    # Split-bamboo slat tabletop weave
                    col = cha[6] if y < 12 else cha[5]
                    if y % 2 == 0:
                        col = cha[7] if (x < 24 and y < 13) else cha[5]
                    if x in (19, 24, 28):
                        col = cha[4]  # cross binding strip
                c.px(x, y, col)

    # --- Tea Service & Mooncake Platter Set on Tabletop ---
    # 1) Glazed Jade Celadon Teapot (left-center of table: x=17..23, y=6..12)
    c.ellipse(20.0, 12.2, 3.2, 1.3, cha[3])  # table shadow
    # Spout (left) & loop handle (back-right)
    c.line(16, 8, 18, 10, tel[0])
    c.px(16, 8, tel[4])
    c.px(17, 9, tel[5])
    c.rect(22, 8, 23, 10, tel[0])
    c.px(23, 9, tel[3])
    # Plump celadon pot belly
    c.ellipse(20.0, 10.0, 2.8, 2.3, tel[0])
    c.ellipse(20.0, 10.0, 2.0, 1.6, tel[4])
    c.px(19, 9, tel[5])
    c.px(19, 10, wht[6])  # specular glaze dot
    c.px(21, 11, tel[2])
    # Lid & golden knob
    c.hline(19, 21, 8, tel[5])
    c.px(20, 7, org[4])

    # 2) Three Tiny Celadon Teacups filled with green tea
    for cx_t, cy_t in ((16, 13), (21, 14), (24, 9)):
        c.rect(cx_t, cy_t, cx_t + 1, cy_t + 1, tel[0])
        c.px(cx_t, cy_t, mid[5])      # green tea surface
        c.px(cx_t + 1, cy_t, tel[5])  # porcelain rim highlight
        c.px(cx_t + 1, cy_t + 1, tel[3])

    # 3) Crimson Lacquer Dessert Plate stacked with Stamped Golden Mooncakes ('다과 접시', x=25..31, y=10..15)
    c.ellipse(28.0, 13.0, 3.6, 1.9, dwd[0])
    c.ellipse(28.0, 12.8, 2.8, 1.3, red[2])
    c.px(26, 12, red[4])
    # Pyramid of 3 golden baked mooncakes
    for mx, my in ((27, 12), (29, 12), (28, 11)):
        c.rect(mx, my, mx + 1, my + 1, org[3])
        c.px(mx, my, org[5])
        c.px(mx + 1, my, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-tea-cand — 16x32px (1x2, Class A)
# 빨간 탕후루(산사과 꼬치) 짚단 거치대 — Straw-wrapped bamboo post bristling
# with glossy red candied hawthorn skewers.
# ---------------------------------------------------------------------------
def make_tea_cand() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    mid = R["midori"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    wht = R["white"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(7.5, 29.5, 5.5, 1.8, kur[0])
    c.hline(3, 12, 30, kur[1])

    # Crossed Wooden Stand Feet at Base (x=2..13, y=26..30)
    c.rect(2, 27, 13, 29, dwd[0])
    c.hline(3, 12, 27, cha[5])
    c.hline(3, 12, 28, wod[3])
    # Forward-protruding center foot (x=6..9, y=26..30)
    c.rect(6, 26, 9, 30, dwd[0])
    c.rect(7, 27, 8, 29, cha[6])
    c.px(8, 29, cha[4])

    # Lower Bamboo Support Post (x=6..9, y=19..27)
    c.rect(6, 19, 9, 27, dwd[0])
    for y in range(20, 27):
        c.px(7, y, mid[5] if y != 23 else cha[6])
        c.px(8, y, mid[3] if y != 23 else cha[4])

    # Thick Golden-Straw Wrapped Bundle ('짚단 거치대', x=4..11, y=7..20)
    c.rect(4, 7, 11, 20, dwd[0])
    c.px(4, 7, None)
    c.px(11, 7, None)
    for y in range(8, 20):
        for x in range(5, 11):
            if y in (9, 18):
                # Tight crimson hemp binding cords around straw bundle
                c.px(x, y, red[3] if x <= 7 else red[1])
                if x == 6:
                    c.px(x, y, red[4])
            else:
                # Textured golden rice-straw fibers
                base = cha[7] if x == 5 else (cha[6] if x <= 7 else (cha[5] if x == 8 else cha[3]))
                if (x + y) % 3 == 0 and x < 10:
                    base = org[5] if x <= 6 else cha[4]
                c.px(x, y, base)
    # 3/4 Top straw crown
    c.hline(5, 10, 7, cha[6])
    c.hline(6, 9, 6, cha[7])

    # --- Bristling Bouquet of Glossy Red Candied Hawthorn Skewers ('탕후루') ---
    def draw_berry(bx: int, by: int, bright: bool = True) -> None:
        """2x2 glossy sugar-glazed crimson hawthorn berry with dark outline accent & white specular."""
        c.px(bx, by, wht[6] if bright else pnk[5])
        c.px(bx + 1, by, red[3])
        c.px(bx, by + 1, red[4] if bright else red[3])
        c.px(bx + 1, by + 1, mpl[1])

    # Skewer tips & bamboo sticks radiating out from straw post
    # Left-lower skewer
    c.px(4, 15, cha[6])
    draw_berry(2, 13, True)
    draw_berry(1, 11, True)
    # Right-lower skewer
    c.px(11, 15, cha[5])
    draw_berry(12, 13, False)
    draw_berry(13, 11, True)
    # Left-mid skewer
    c.px(4, 11, cha[6])
    draw_berry(2, 8, True)
    draw_berry(1, 6, True)
    # Right-mid skewer
    c.px(11, 11, cha[5])
    draw_berry(12, 8, True)
    draw_berry(13, 6, False)
    # Upper-left angled skewer
    c.px(5, 6, cha[6])
    draw_berry(3, 4, True)
    draw_berry(2, 2, True)
    c.px(2, 1, cha[7])  # tiny bamboo skewer tip
    # Upper-right angled skewer
    c.px(10, 6, cha[5])
    draw_berry(11, 4, True)
    draw_berry(12, 2, False)
    c.px(13, 1, cha[6])
    # Center-top vertical hero skewers
    draw_berry(6, 4, True)
    draw_berry(6, 2, True)
    c.px(6, 1, cha[7])
    draw_berry(8, 3, False)
    draw_berry(8, 1, True)
    # Front-center skewer angling toward viewer over top of straw
    draw_berry(7, 11, True)
    draw_berry(7, 13, True)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-tea-roast — 32x32px (2x2, Class A)
# 화덕 군밤·고구마 파는 솥 노점 — Small brick-and-iron street roaster filled
# with glossy chestnuts and paper cones.
# ---------------------------------------------------------------------------
def make_tea_roast() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 13.5, 2.4, kur[0])
    c.hline(4, 28, 30, kur[1])

    # --- Attached Wooden Side Tray / Stool on Right for Paper Cones (x=21..29, y=14..28) ---
    # Front & back legs
    c.rect(22, 19, 23, 27, dwd[0])
    c.vline(22, 20, 26, cha[3])
    c.rect(27, 19, 28, 28, dwd[0])
    c.vline(27, 20, 27, cha[5])
    c.hline(23, 27, 24, dwd[1])
    # 3/4 small wooden side shelf top (x=21..29, y=14..19)
    c.rect(21, 14, 29, 19, dwd[0])
    c.rect(22, 15, 28, 17, cha[5])
    c.hline(22, 28, 15, cha[6])
    c.hline(22, 28, 18, wod[3])

    # Rolled Cream Paper Cones ('종이 고깔') filled with roasted chestnuts on right tray (x=23..28, y=9..16)
    # Upright bamboo cone-holder cup
    c.rect(24, 13, 27, 16, dwd[1])
    c.hline(25, 26, 14, cha[4])
    # Fan of 2 crisp rolled paper cones stuffed with hot chestnuts
    c.line(25, 14, 23, 10, crm[5])
    c.line(25, 13, 24, 10, crm[6])
    c.px(23, 9, brk[3])   # chestnut peeking out of paper cone!
    c.px(24, 9, org[5])
    c.line(26, 14, 28, 10, crm[4])
    c.line(26, 13, 27, 10, crm[6])
    c.px(27, 9, brk[4])
    c.px(28, 9, brk[2])

    # --- Cylindrical Brick-and-Clay Street Roasting Hearth ('화덕', x=3..22, y=10..29) ---
    for y in range(12, 29):
        # Slight barrel profile
        rx = 9.5 if 14 <= y <= 26 else 8.8
        for x in range(3, 23):
            dx = (x - 12.5) / rx
            if abs(dx) <= 1.0:
                if abs(dx) > 0.88 or y == 28:
                    c.px(x, y, dwd[0])
                elif y in (16, 23):
                    # Forged iron hoop bands strapping the brick stove
                    c.px(x, y, stl[4] if dx < -0.2 else (stl[2] if dx < 0.4 else kur[1]))
                else:
                    # Staggered terracotta & soot-aged clay brick masonry
                    row_idx = (y - 12) // 3
                    mortar_h = ((y - 12) % 3 == 0)
                    mortar_v = ((x + row_idx * 3) % 5 == 0)
                    if mortar_h or mortar_v:
                        col = stn[2] if dx < 0.2 else stn[1]
                    else:
                        col = brk[4] if dx < -0.35 else (brk[3] if dx < 0.25 else brk[2])
                        if (row_idx + x) % 7 == 0:
                            col = aka[4] if dx < 0 else brk[1]
                    c.px(x, y, col)

    # Arched Glowing Charcoal Firebox Mouth on Front of Brick Stove (x=9..15, y=20..27)
    c.rect(9, 21, 15, 27, kur[0])
    c.hline(10, 14, 20, kur[0])
    c.hline(10, 14, 20, stn[3])  # stone arch lintel
    c.hline(10, 14, 21, kur[0])
    # Glowing red-orange coals inside hearth
    c.hline(10, 14, 26, red[2])
    c.hline(10, 14, 25, org[3])
    c.px(11, 25, org[5])
    c.px(12, 24, org[5])
    c.px(13, 25, red[4])
    c.px(11, 26, org[4])

    # --- Wide Cast-Iron Roasting Wok Recessed on Top (cx=12.5, cy=11.0, rx=9.6, ry=5.0) ---
    c.ellipse(12.5, 11.2, 9.8, 5.2, kur[0])
    c.ellipse(12.5, 11.0, 8.9, 4.4, stl[3])
    # Top-left iron rim specular highlight
    for x in range(5, 15):
        for y in range(6, 10):
            if c.get_alpha(x, y) == 255 and (x - 12.5) ** 2 / 79.0 + (y - 11.0) ** 2 / 19.0 > 0.72:
                c.px(x, y, stl[5])
    # Dark hot black-iron roasting gravel bed inside wok
    c.ellipse(12.5, 11.2, 7.6, 3.5, kur[1])
    for gx, gy in ((8, 11), (11, 9), (15, 10), (17, 12), (10, 13), (14, 13)):
        c.px(gx, gy, kur[2])

    # Glossy Mahogany Roasted Chestnuts ('군밤') with Golden Split Seams!
    chestnuts = [(8, 10), (10, 11), (12, 10), (14, 11), (11, 12), (13, 13), (9, 12)]
    for cx_n, cy_n in chestnuts:
        c.rect(cx_n, cy_n, cx_n + 1, cy_n + 1, brk[2])
        c.px(cx_n, cy_n, brk[5])      # glossy roasted shell sheen
        c.px(cx_n + 1, cy_n, org[5])  # golden split chestnut kernel

    # Two Roasted Sweet Potatoes ('군고구마') nestled on right side of wok (x=15..18, y=9..12)
    c.rect(15, 9, 18, 10, red[1])
    c.hline(16, 17, 9, aka[4])
    c.px(16, 10, org[5])  # split golden-orange sweet potato flesh
    c.rect(15, 11, 18, 12, red[2])
    c.px(16, 11, aka[5])

    # Wooden Roasting Stir-Spade Handle sticking out top-left of wok (x=3..8, y=5..9)
    c.line(8, 9, 3, 5, dwd[0])
    c.line(8, 8, 4, 5, cha[6])

    # Hot aroma / steam wisps above roasting chestnuts (y=1..5)
    draw_steam_wisp(c, 11, 5, height=4, phase=0)
    draw_steam_wisp(c, 15, 5, height=4, phase=2)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-tea-umbr — 48x48px (3x3, Class A)
# 대형 기름종이 양산 아래 야외 찻상 — Oiled-paper crimson market parasol
# shading a rustic tea table and two stools.
# ---------------------------------------------------------------------------
def make_tea_umbr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stn = R["stone"]
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    crm = R["cream"]
    tel = R["teal"]
    mid = R["midori"]
    wht = R["white"]

    # Broad Parasol Shade Footprint + Furniture Contact Shadows (y=39..45)
    c.ellipse(23.5, 41.5, 18.5, 4.0, kur[1])
    c.ellipse(8.5, 41.5, 5.0, 2.0, kur[0])
    c.ellipse(38.5, 41.5, 5.0, 2.0, kur[0])
    c.ellipse(23.5, 42.5, 10.5, 2.8, kur[0])

    # Heavy Carved Stone Umbrella Base Block under Table Center (x=20..27, y=40..44)
    c.rect(20, 40, 27, 44, stn[0])
    c.rect(21, 41, 26, 43, stn[3])
    c.hline(21, 26, 41, stn[4])

    # --- Left & Right Rustic Wooden Stools Flanking the Table (x=4..12 & x=35..43, y=31..42) ---
    for sx0 in (4, 35):
        # Stool legs
        c.rect(sx0 + 1, 35, sx0 + 2, 41, dwd[0])
        c.vline(sx0 + 1, 36, 40, cha[4])
        c.rect(sx0 + 6, 35, sx0 + 7, 41, dwd[0])
        c.vline(sx0 + 6, 36, 40, cha[3])
        c.hline(sx0 + 2, sx0 + 6, 38, dwd[1])
        # 3/4 Thick rustic timber stool seat
        c.rect(sx0, 31, sx0 + 8, 35, dwd[0])
        c.px(sx0, 31, None)
        c.px(sx0 + 8, 31, None)
        c.rect(sx0 + 1, 32, sx0 + 7, 33, cha[5] if sx0 < 20 else cha[4])
        c.hline(sx0 + 1, sx0 + 6, 32, cha[6] if sx0 < 20 else cha[5])
        c.hline(sx0 + 1, sx0 + 7, 34, wod[2])

    # --- Central Rustic Outdoor Tea Table under Parasol (x=13..34, y=27..43) ---
    # Back table legs
    for lx in (16, 30):
        c.rect(lx, 33, lx + 1, 40, dwd[0])
        c.vline(lx, 34, 39, wod[2])
    # Front table legs
    for lx, hi in ((14, cha[5]), (32, cha[3])):
        c.rect(lx, 33, lx + 1, 43, dwd[0])
        c.vline(lx, 34, 42, hi)
    # Lower cross-stretcher passing through stone umbrella weight
    c.hline(16, 31, 39, dwd[1])

    # 3/4 Rectangular Rustic Plank Tabletop (x=13..34, y=27..34)
    c.rect(13, 27, 34, 34, dwd[0])
    for y in range(28, 33):
        # Cast shadow under parasol center makes center slightly warmer-deep, left edge sun-kissed
        for x in range(14, 34):
            in_shade = (18 <= x <= 29)
            col = flw[3] if in_shade else cha[5]
            if y == 28 and not in_shade:
                col = cha[6]
            if y == 30:
                col = wod[2] if in_shade else flw[3]
            c.px(x, y, col)
    c.hline(14, 33, 33, wod[2])

    # Celadon Tea Pitcher, Two Cups & Snack Plate on Table around Central Pole
    # Left teacup
    c.rect(16, 29, 17, 30, wht[5])
    c.px(16, 29, mid[4])
    # Right celadon teapot (x=27..30, y=27..30)
    c.rect(27, 28, 30, 30, tel[0])
    c.rect(28, 28, 29, 29, tel[4])
    c.px(28, 27, org[4])
    c.px(31, 29, tel[3])
    # Front-left snack plate with sweet cakes (x=18..21, y=30..32)
    c.rect(18, 30, 21, 31, crm[5])
    c.px(19, 30, org[4])
    c.px(20, 30, red[3])

    # Central Thick Bamboo Parasol Pole Rising from Table Center into Canopy (x=22..25, y=21..41)
    c.rect(22, 34, 25, 41, dwd[0])
    c.vline(23, 35, 40, cha[4])
    c.vline(24, 35, 40, cha[2])
    c.rect(22, 20, 25, 31, dwd[0])
    for y in range(21, 31):
        c.px(23, y, cha[5] if y != 26 else mid[4])
        c.px(24, y, cha[3] if y != 26 else wod[2])
    # Wooden rib runner collar under umbrella (`우산살 뭉치`, y=22..23)
    c.rect(21, 22, 26, 23, red[1])
    c.hline(22, 25, 22, org[4])

    # --- Large 3/4 Oiled-Paper Crimson Market Parasol Canopy (cx=23.5, cy=12.5, rx=20.8, ry=10.2) ---
    ucx, ucy = 23.5, 12.5
    apex_x, apex_y = 23.5, 9.2  # 3/4 foreshortened crown apex shifted slightly up!
    rx, ry = 20.5, 9.8

    # Fill translucent oiled-paper crimson dome with directional sun warmth (top-left bright, bottom-right deep)
    for y in range(2, 24):
        for x in range(2, 46):
            dx = (x - ucx) / rx
            dy = (y - ucy) / ry
            # Subtle 14-gore scalloped edge modulation
            ang = math.atan2(y - apex_y, (x - apex_x) * 0.52)
            scallop = 1.0 + 0.032 * math.cos(ang * 14.0)
            r = math.hypot(dx, dy) / scallop
            if r <= 1.0:
                if r >= 0.93:
                    c.px(x, y, mpl[0])  # crisp dark crimson outline
                else:
                    # Directional sun illumination on 3/4 conical oiled-paper surface
                    light = -0.62 * dx - 0.78 * ((y - apex_y) / ry)
                    if r > 0.81 and r < 0.89:
                        # Hand-painted cream & gold Jiangnan cloud-border band near rim!
                        col = crm[5] if light > -0.1 else (org[4] if light > -0.45 else aka[5])
                    else:
                        if light > 0.42:
                            col = aka[6]  # warm oiled-vermilion sun glow
                        elif light > 0.14:
                            col = red[4]
                        elif light > -0.18:
                            col = red[3]
                        elif light > -0.48:
                            col = red[2]
                        else:
                            col = mpl[2]
                    c.px(x, y, col)

    # 14 Radiating Dark-Bamboo Parasol Ribs from Crown Apex to Scalloped Rim Tips
    num_ribs = 14
    for i in range(num_ribs):
        theta = (2.0 * math.pi * i) / num_ribs
        tip_x = int(round(ucx + rx * 0.96 * math.cos(theta)))
        tip_y = int(round(ucy + ry * 0.96 * math.sin(theta)))
        # Draw crisp rib line inside canopy
        steps = max(abs(tip_x - int(apex_x)), abs(tip_y - int(apex_y)), 1)
        for s in range(2, steps):
            px_r = int(round(apex_x + (tip_x - apex_x) * (s / steps)))
            py_r = int(round(apex_y + (tip_y - apex_y) * (s / steps)))
            if c.get_alpha(px_r, py_r) == 255:
                c.px(px_r, py_r, mpl[1] if py_r >= apex_y else red[1])
        # Tiny protruding bamboo rib tip bead around perimeter
        c.px(tip_x, tip_y, cha[6] if tip_y < ucy + 4 else cha[4])

    # Concentric Oiled-Paper Tension Thread Ring halfway out
    for i in range(48):
        th = (2.0 * math.pi * i) / 48.0
        tx = int(round(apex_x + rx * 0.46 * math.cos(th)))
        ty = int(round(apex_y + ry * 0.46 * math.sin(th) + 1.2))
        if c.get_alpha(tx, ty) == 255:
            c.px(tx, ty, red[2] if ty < apex_y else mpl[1])

    # Turned Brass & Lacquer Finial Cap at Parasol Crown (x=21..26, y=7..10)
    c.ellipse(apex_x, apex_y, 2.6, 1.6, mpl[0])
    c.rect(22, 8, 25, 9, org[4])
    c.px(23, 8, org[5])
    c.px(23, 7, cha[7])
    c.px(24, 7, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-tea-jar — 48x48px (3x3, Class A)
# 청자·백자 명차 찻잎 보관 찬장 — Wooden apothecary-style tea shelf neatly
# displaying labeled porcelain tea canisters.
# ---------------------------------------------------------------------------
def make_tea_jar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    wht = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    mid = R["midori"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    brk = R["brick"]

    # Ground contact shadow
    c.rect(4, 44, 43, 45, kur[0])
    c.hline(5, 42, 46, kur[1])

    # --- Tall 3/4 Wooden Apothecary Tea Shelf Frame (x=5..42, y=4..45) ---
    # Carved bracket feet (left x=6..9, right x=38..41, y=43..45)
    for fx in (6, 38):
        c.rect(fx, 43, fx + 3, 45, dwd[0])
        c.hline(fx + 1, fx + 2, 44, wod[3])

    # Main cabinet outer box (x=5..42, y=5..43)
    c.rect(5, 5, 42, 43, dwd[0])

    # 3/4 Overhanging Top Cornice Plane (x=4..43, y=4..8)
    c.rect(4, 4, 43, 8, dwd[0])
    c.hline(5, 42, 5, cha[6])
    c.hline(5, 42, 6, cha[5])
    c.hline(5, 42, 7, flw[3])
    c.px(5, 5, cha[7])

    # Decorative objects atop shelf cornice (small celadon bud vase + wrapped tea cake box)
    c.rect(10, 2, 12, 5, tel[0])
    c.px(11, 2, mid[5])
    c.rect(11, 3, 11, 4, tel[5])
    c.rect(33, 3, 38, 5, dwd[0])
    c.hline(34, 37, 4, crm[5])
    c.px(35, 4, red[3])

    # Left & Right Vertical Cabinet Pillars (x=6..7 & x=40..41, y=9..42)
    for y in range(9, 43):
        c.px(6, y, cha[5])
        c.px(7, y, wod[3])
        c.px(40, y, cha[4])
        c.px(41, y, wod[2])

    # Three Open Display Alcoves (y=9..17, y=19..27, y=29..36)
    shelf_ranges = [(9, 16), (19, 26), (29, 35)]
    for sy0, sy1 in shelf_ranges:
        # Deep shaded interior back wall
        c.rect(8, sy0, 39, sy1, dwd[1])
        c.hline(8, 39, sy0, dwd[0])  # under-shelf shadow
        # Subtle vertical plank lines in back panel
        for vx in (15, 23, 31):
            c.vline(vx, sy0 + 1, sy1, dwd[2])
        # 3/4 Shelf floor ledge below alcove
        c.hline(8, 39, sy1 + 1, cha[5])
        c.hline(6, 41, sy1 + 2, wod[3])
        if sy1 + 2 < 37:
            c.hline(6, 41, sy1 + 2, dwd[0])
            c.hline(7, 40, sy1 + 1, cha[5])

    # --- Tier 1 (y=10..16): 4 Blue-and-White & Pure White Porcelain Tea Canisters ('백자·청화백자') ---
    for idx, jx in enumerate((10, 17, 25, 32)):
        # Jar outline & white porcelain cylinder
        c.rect(jx, 10, jx + 5, 16, nav[0])
        c.px(jx, 10, dwd[1])
        c.px(jx + 5, 10, dwd[1])
        for y in range(11, 16):
            c.px(jx + 1, y, wht[5])
            c.px(jx + 2, y, wht[6])
            c.px(jx + 3, y, wht[4])
            c.px(jx + 4, y, wht[3])
        # Cobalt blue shoulder motif on alternating jars
        if idx % 2 == 0:
            c.hline(jx + 1, jx + 4, 11, blu[3])
            c.hline(jx + 1, jx + 4, 15, blu[2])
        # Lid & crimson diamond tea label
        c.hline(jx + 1, jx + 4, 10, R["steel"][4] if idx % 2 == 0 else cha[5])
        c.rect(jx + 2, 13, jx + 3, 14, red[3])
        c.px(jx + 2, 13, crm[6])

    # --- Tier 2 (y=20..26): 4 Plump Longquan Celadon Jade-Glazed Tea Jars ('청자 명차 항아리') ---
    for jx in (10, 17, 25, 32):
        c.rect(jx, 20, jx + 5, 26, tel[0])
        c.px(jx, 20, dwd[1])
        c.px(jx + 5, 20, dwd[1])
        for y in range(21, 26):
            c.px(jx + 1, y, tel[4])
            c.px(jx + 2, y, tel[5])
            c.px(jx + 3, y, mid[5] if y == 22 else tel[3])
            c.px(jx + 4, y, tel[2])
        c.px(jx + 2, 21, wht[6])  # jade glaze highlight
        # Cork/wooden stopper
        c.hline(jx + 2, jx + 3, 20, cha[6])
        # Red calligraphy label
        c.rect(jx + 2, 23, jx + 3, 24, red[3])
        c.px(jx + 3, 23, crm[5])

    # --- Tier 3 (y=30..35): Larger Master Tea Jars + Stacked Wrapped Pu'er Tea Cakes ('보이차 병차') ---
    # Left large white master jar (x=9..15, y=30..35)
    c.rect(9, 30, 15, 35, nav[0])
    c.rect(10, 31, 14, 34, wht[5])
    c.vline(11, 31, 34, wht[6])
    c.hline(10, 14, 31, blu[3])
    c.rect(11, 32, 13, 33, red[3])
    c.px(12, 32, crm[6])
    c.hline(11, 13, 30, cha[5])

    # Center russet Yixing clay jar (x=17..23, y=30..35)
    c.rect(17, 30, 23, 35, dwd[0])
    c.rect(18, 31, 22, 34, brk[3])
    c.vline(19, 31, 34, brk[5])
    c.rect(19, 32, 21, 33, red[3])
    c.px(20, 32, org[5])
    c.hline(19, 21, 30, org[4])

    # Right two stacks of round cotton-paper wrapped Pu'er tea cakes (x=26..38, y=31..35)
    for px0 in (26, 33):
        for py in (34, 32):
            c.rect(px0, py, px0 + 4, py + 1, crm[3])
            c.hline(px0, px0 + 4, py, crm[6])
            c.px(px0 + 2, py, red[3])  # central red tea stamp on paper disc

    # --- Lower Apothecary Tea-Leaf Drawers Base (y=37..42, x=8..39) ---
    c.hline(6, 41, 37, dwd[0])
    for dx0 in (8, 16, 24, 32):
        c.frame(dx0, 38, dx0 + 7, 42, dwd[1])
        c.rect(dx0 + 1, 39, dx0 + 6, 41, flw[3])
        c.hline(dx0 + 1, dx0 + 6, 39, cha[5])
        # Small white drawer label + brass pull ring
        c.rect(dx0 + 2, 39, dx0 + 3, 40, crm[5])
        c.px(dx0 + 5, 40, org[4])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-tea-ket — 32x32px (2x2, Class A)
# 숯불 풍로 위 다기 끓이는 옹기 주전자 — Clay charcoal brazier simmering a
# rustic ceramic teapot beside a bamboo fan.
# ---------------------------------------------------------------------------
def make_tea_ket() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    org = R["orange"]
    red = R["red"]
    stl = R["steel"]
    mid = R["midori"]
    wht = R["white"]

    # Ground contact shadow under stone trivet & bamboo fan
    c.ellipse(13.0, 28.0, 10.0, 2.5, kur[0])
    c.ellipse(25.0, 27.5, 5.2, 2.2, kur[0])
    c.hline(5, 28, 29, kur[1])

    # --- Low Slate Hearth Tile under Clay Brazier (x=4..21, y=24..28) ---
    c.ellipse(13.0, 26.2, 8.8, 2.6, stn[0])
    c.ellipse(13.0, 25.8, 7.8, 2.0, stn[3])
    c.hline(8, 15, 25, stn[4])

    # --- Woven Bamboo Fire-Fan ('부채') Resting Beside Brazier on Right (x=20..29, y=19..28) ---
    # Angled dark bamboo fan handle (x=20..22, y=26..29)
    c.line(23, 25, 20, 28, dwd[0])
    c.px(21, 27, cha[5])
    c.px(22, 26, cha[6])
    # Leaf-shaped woven bamboo fan blade with crimson cloth binding (cx=25.5, cy=23.5)
    for y in range(19, 28):
        for x in range(21, 30):
            dx = (x - 25.5) / 4.2
            dy = (y - 23.5) / 3.8
            r = dx * dx + dy * dy
            if r <= 1.0:
                if r >= 0.72:
                    c.px(x, y, red[2] if (dx + dy) > 0 else red[3])  # crimson cloth edge binding
                else:
                    weave = cha[7] if (x + y) % 2 == 0 else cha[5]
                    if dx > 0.2 and dy > 0.2:
                        weave = cha[4]
                    c.px(x, y, weave)
    # Iron charcoal tongs resting next to fan (x=19..23, y=28)
    c.line(18, 28, 23, 29, stl[3])
    c.px(19, 28, stl[5])

    # --- 3/4 Terracotta Clay Charcoal Brazier ('숯불 풍로', x=6..20, y=15..27) ---
    # Three stubby clay feet
    for fx, fy in ((7, 25), (13, 26), (18, 25)):
        c.rect(fx, fy, fx + 1, fy + 1, dwd[0])
        c.px(fx, fy, brk[3])

    # Plump terracotta brazier bowl
    for y in range(16, 26):
        rx = 7.0 if 18 <= y <= 23 else 6.2
        for x in range(6, 21):
            dx = (x - 13.0) / rx
            if abs(dx) <= 1.0:
                if abs(dx) > 0.84 or y == 25:
                    c.px(x, y, dwd[0])
                else:
                    col = aka[5] if (dx < -0.3 and y < 21) else (brk[4] if dx < 0.0 else (brk[3] if dx < 0.45 else brk[2]))
                    if y == 17:
                        col = aka[6] if dx < 0 else brk[4]  # molded shoulder ridge
                    c.px(x, y, col)

    # Brazier top rim & 3 raised clay kettle-support lugs ('풍로 받침발')
    c.ellipse(13.0, 16.0, 6.4, 2.2, dwd[0])
    c.ellipse(13.0, 16.0, 5.4, 1.5, kur[0])  # glowing charcoal pit interior
    c.hline(10, 16, 16, org[4])  # bed of hot embers peeking under kettle!
    c.px(12, 16, org[5])
    for lug_x in (8, 13, 18):
        c.rect(lug_x, 15, lug_x + 1, 16, brk[5] if lug_x <= 13 else brk[3])

    # Arched Draft Window on Front of Brazier Revealing Red-Hot Coals (x=10..16, y=20..24)
    c.rect(10, 21, 16, 24, kur[0])
    c.hline(11, 15, 20, dwd[0])
    c.hline(11, 15, 23, red[3])
    c.hline(11, 15, 22, org[4])
    c.px(12, 22, org[5])
    c.px(13, 21, org[5])
    c.px(14, 22, red[4])

    # --- Rustic Glazed Earthenware Kettle ('옹기 주전자', x=4..20, y=4..16) ---
    # Curved earthenware spout on left (x=4..8, y=9..13)
    c.line(8, 13, 4, 9, dwd[0])
    c.line(8, 12, 5, 9, cha[5])
    c.px(5, 8, cha[7])
    c.px(4, 9, dwd[0])

    # Overhead arched woven-rattan / iron bail handle (x=8..18, y=4..9)
    for x in range(9, 18):
        hy = 4 if 11 <= x <= 15 else (5 if 10 <= x <= 16 else 6)
        c.px(x, hy, dwd[0])
        if 11 <= x <= 15:
            c.px(x, hy + 1, cha[6] if x % 2 == 1 else cha[4])  # rattan grip wrap
    c.vline(8, 6, 9, dwd[0])
    c.vline(18, 6, 9, dwd[0])
    c.px(9, 7, stl[4])
    c.px(17, 7, stl[3])

    # Plump dark-amber onggi ceramic kettle body (cx=13.0, cy=12.0, rx=5.6, ry=3.8)
    for y in range(8, 16):
        rx = 5.5 if 10 <= y <= 14 else 4.5
        for x in range(7, 20):
            dx = (x - 13.0) / rx
            if abs(dx) <= 1.0:
                if abs(dx) > 0.82 or y == 15:
                    c.px(x, y, dwd[0])
                else:
                    # Rich glossy dark-brown onggi glaze with top-left highlight
                    if dx < -0.35 and y <= 12:
                        col = cha[6]
                    elif dx < 0.05:
                        col = cha[4]
                    elif dx < 0.45:
                        col = cha[3]
                    else:
                        col = wod[1]
                    c.px(x, y, col)
    c.px(10, 10, cha[7])  # crisp ceramic glaze specular highlight
    c.px(11, 10, cha[6])

    # Domed earthenware lid & knob (x=10..16, y=7..9)
    c.ellipse(13.0, 8.8, 3.6, 1.3, dwd[0])
    c.hline(11, 15, 8, cha[5])
    c.px(12, 8, cha[6])
    c.rect(12, 7, 13, 7, cha[7])

    # Puffing white steam wisps curling from kettle spout!
    draw_steam_wisp(c, 4, 7, height=6, phase=1)
    draw_steam_wisp(c, 2, 6, height=4, phase=3)

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-tea-mat — 48x16px (3x1, Class C, decal)
# 노점 앞 대나무 엮은 바닥 깔개(바닥) — Walkable rustic woven bamboo mat
# laid in front of a street tea stall.
# ---------------------------------------------------------------------------
def make_tea_mat() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    mid = R["midori"]
    nav = R["navy"]
    red = R["red"]

    # Walkable flat Class C decal (hugs ground cleanly, zero vertical wall or floating drop shadow)
    # Rustic split-bamboo slat fringe protruding 1px on left (x=1) and right (x=46) ends
    for y in range(2, 14):
        if y % 2 == 0:
            c.px(1, y, cha[5] if y < 10 else cha[4])
            c.px(46, y, cha[4] if y > 5 else cha[5])
        else:
            c.px(1, y, dwd[1])
            c.px(46, y, dwd[1])

    # Outer darkwood / deep-indigo cloth hem outline (x=2..45, y=1..14)
    c.rect(2, 1, 45, 14, nav[0])
    c.px(2, 1, None)
    c.px(45, 1, None)
    c.px(2, 14, None)
    c.px(45, 14, None)

    # Jiangnan indigo fabric border binding (top y=2, bottom y=13, left x=3..4, right x=43..44)
    c.hline(3, 44, 2, nav[3])
    c.hline(3, 44, 13, nav[1])
    c.vline(3, 2, 13, nav[3])
    c.vline(4, 3, 12, red[2])   # crimson accent stitch along left end binding
    c.vline(43, 3, 12, red[2])  # crimson accent stitch along right end binding
    c.vline(44, 2, 13, nav[2])

    # Corner hemp tie knots
    for kx, ky in ((3, 2), (44, 2), (3, 13), (44, 13)):
        c.px(kx, ky, cha[6])

    # Interior Woven Split-Bamboo Slat Surface (x=5..42, y=3..12)
    for y in range(3, 13):
        is_even_slat = (y % 2 == 1)
        for x in range(5, 43):
            # Horizontal split-bamboo strip tone with subtle natural node variation
            seg = (x + (3 if is_even_slat else 0)) // 8
            if is_even_slat:
                col = cha[6] if (seg % 2 == 0) else cha[5]
                if y == 3:
                    col = cha[7]  # top-left sunlit bamboo strip highlight
            else:
                col = mid[6] if (seg % 3 == 1) else cha[5]
                if y >= 11:
                    col = cha[4]

            # Bamboo node joint tick along individual slats
            if (x + y * 5) % 13 == 0:
                col = mid[4] if is_even_slat else wod[3]

            # Vertical dark hemp twine warp cords binding bamboo slats every 7px
            if x in (11, 18, 29, 36):
                col = dwd[1] if y % 2 == 0 else cha[3]

            c.px(x, y, col)

    # Subtle Woven Crimson-and-Indigo Diamond Medallion in Mat Center (cx=23.5, cy=7.5)
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        yy = 7 + dy
        if 3 <= yy <= 12:
            c.px(23 - span, yy, red[3])
            c.px(24 + span, yy, red[2])
            if span >= 2:
                c.px(23, yy, nav[2])
                c.px(24, yy, nav[2])
    c.rect(23, 7, 24, 8, cha[7])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-tea-stall", 4, 3, "Class A", make_tea_stall),
    ("mu-w02-tea-nood", 3, 2, "Class A", make_tea_nood),
    ("mu-w02-tea-bar", 3, 2, "Class A", make_tea_bar),
    ("mu-w02-tea-tbl", 3, 2, "Class A", make_tea_tbl),
    ("mu-w02-tea-cand", 1, 2, "Class A", make_tea_cand),
    ("mu-w02-tea-roast", 2, 2, "Class A", make_tea_roast),
    ("mu-w02-tea-umbr", 3, 3, "Class A", make_tea_umbr),
    ("mu-w02-tea-jar", 3, 3, "Class A", make_tea_jar),
    ("mu-w02-tea-ket", 2, 2, "Class A", make_tea_ket),
    ("mu-w02-tea-mat", 3, 1, "Class C (decal)", make_tea_mat),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b03 Teahouse, Bun & Noodle Stalls (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
