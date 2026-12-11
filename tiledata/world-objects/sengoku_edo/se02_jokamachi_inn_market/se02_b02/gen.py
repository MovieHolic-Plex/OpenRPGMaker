#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b02.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b02
Title: 이자카야·선술집·사케 양조장·술통 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
OBJGEN_SRC = OBJGEN_ROOT / "src"
for _p in (str(OBJGEN_SRC), str(OBJGEN_ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


# ---------------------------------------------------------------------------
# 1. se-w02-izk-cnt (4x2 = 64x32, Class A)
# 따뜻한 원목 이자카야 바 카운터·도쿠리
# Polished cedar izakaya tavern counter lined with ceramic sake flasks, bowls, and skewers.
# ---------------------------------------------------------------------------
def make_izk_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    mid = R["midori"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow beneath counter base & customer footrest
    c.rect(2, 28, 61, 30, asp[0])
    c.hline(4, 59, 31, asp[1])

    # --- 1) Front Cedar Counter Body & Vertical Koshi Slats (x=3..60, y=16..28) ---
    c.rect(3, 16, 60, 28, dwd[0])
    # Heavy corner & center timber posts (x=3..5, 21..22, 41..42, 58..60)
    c.rect(4, 17, 59, 27, fwd[1])
    for px0, px1 in ((3, 5), (21, 22), (41, 42), (58, 60)):
        c.rect(px0, 17, px1, 28, dwd[1])
        c.vline(px0, 17, 27, dwd[3] if px0 < 45 else dwd[2])
        c.px(px0 + 1, 18, cha[5])  # brass peg cap

    # Three recessed vertical cedar slat bays (x=6..20, 23..40, 43..57)
    for bx0, bx1 in ((6, 20), (23, 40), (43, 57)):
        c.hline(bx0, bx1, 17, dwd[0])  # under-overhang cast shadow
        for x in range(bx0, bx1 + 1):
            if (x - bx0) % 2 == 0:
                c.vline(x, 18, 26, ced[3] if x < 38 else ced[2])
                c.px(x, 18, cha[5] if x < 38 else ced[3])
            else:
                c.vline(x, 18, 26, fwd[1])
        c.hline(bx0, bx1, 27, dwd[1])

    # Iron-bracketed cedar customer footrest bar running along lower front (y=24..25)
    for fx in (9, 26, 37, 53):
        c.rect(fx, 24, fx + 1, 26, kur[1])
        c.px(fx, 24, kur[3])
    c.hline(5, 58, 25, ced[4])
    c.hline(5, 58, 26, dwd[1])

    # --- 2) Thick 3/4 Polished Hinoki/Cedar Bar Top Slab (x=2..61, y=5..17) ---
    # Outer dark outline
    c.rect(2, 5, 61, 17, dwd[0])
    c.px(2, 5, None)
    c.px(61, 5, None)

    # Rear raised bartender splash lip (y=5..6)
    c.hline(3, 60, 5, cha[6])
    c.hline(3, 60, 6, cha[4])

    # Wide 3/4 polished warm cedar counter top plane (x=3..60, y=7..15)
    for y in range(7, 16):
        for x in range(3, 61):
            if y == 7:
                col = cha[7] if x < 44 else cha[6]
            elif y in (10, 13):
                # Subtle long horizontal hinoki wood-grain streaks
                col = cha[5] if (x + y * 3) % 7 != 0 else cha[6]
            else:
                col = cha[6] if (x < 48 and (x + y) % 9 != 0) else cha[5]
            if x == 3:
                col = cha[7]
            elif x == 60:
                col = cha[4]
            c.px(x, y, col)

    # Thick front slab nosing bevel (y=15..17)
    c.hline(3, 60, 15, cha[7])      # crisp sunlit front arris
    c.hline(3, 60, 16, cha[4])      # front slab thickness
    c.hline(3, 60, 17, dwd[1])      # bottom slab lip

    # --- 3) Tabletop Izakaya Props: Sake Tokkuri, Yakitori Platter, Stew Bowl, Masu & Mini-Andon ---
    # (A) Left: Dark-lacquer Obon Tray (x=6..18, y=8..14) with Porcelain Tokkuri & Twin Ochoko Cups
    c.rect(6, 9, 18, 14, kur[0])
    c.rect(7, 10, 17, 13, kur[2])
    c.frame(6, 9, 18, 14, red[2])
    c.hline(6, 16, 9, red[3])
    # Tall white-and-cobalt porcelain tokkuri flask (x=8..11, y=4..12)
    c.hline(9, 10, 4, whi[6])       # flared spout mouth
    c.px(9, 5, crm[4])              # slender neck
    c.px(10, 5, whi[5])
    c.rect(8, 6, 11, 11, whi[5])    # bulbous porcelain belly
    c.vline(8, 6, 10, whi[6])       # top-left glaze gleam
    c.hline(8, 11, 8, blu[3])       # cobalt indigo stripe
    c.hline(8, 11, 10, blu[2])
    c.hline(9, 10, 12, crm[3])      # base foot
    # Two small ochoko sake cups on tray (x=13..14, y=10..11 and x=15..16, y=11..12)
    for cx0, cy0 in ((13, 10), (15, 11)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, whi[6])
        c.px(cx0 + 1, cy0, gls[6])  # clear sake glint
        c.px(cx0, cy0 + 1, blu[3])

    # (B) Left-Center: Wooden Plate of Glazed Yakitori Skewers & Red Shichimi Spice Jar (x=21..34)
    # Dark ceramic rectangular yakitori dish (x=21..31, y=9..14)
    c.rect(21, 9, 31, 14, kur[1])
    c.rect(22, 10, 30, 13, kur[3])
    c.hline(21, 30, 9, kur[4])
    # 3 grilled tare-glazed chicken & green-onion skewers lying diagonally/horizontally
    for sy in (10, 11, 12):
        c.px(20, sy, ced[6])        # bamboo skewer grip sticking left
        c.px(21, sy, ced[5])
        c.px(23, sy, org[4])        # roasted chicken chunk
        c.px(24, sy, aka[5])
        c.px(25, sy, mid[5])        # charred green negi scallion
        c.px(26, sy, org[5])        # golden tare chicken
        c.px(27, sy, aka[4])
        c.px(28, sy, mid[4])
        c.px(29, sy, org[4])
    # Tiny red-topped bamboo shichimi chili shaker (x=33..34, y=8..11)
    c.rect(33, 9, 34, 11, ced[4])
    c.hline(33, 34, 8, red[4])
    c.px(34, 12, cha[4])

    # (C) Right-Center: Warm Nimono Simmered Dish Bowl & Chopsticks on Rest (x=37..47)
    # Chopsticks resting parallel in front (x=37..45, y=14)
    c.px(38, 14, red[3])            # red lacquer hashioki rest
    c.hline(37, 45, 13, ced[6])
    # Round earthenware bowl (x=38..45, y=7..12)
    c.ellipse(41.5, 9.5, 3.6, 2.5, dwd[1])
    c.ellipse(41.5, 9.0, 3.0, 1.9, cha[3])
    # Golden broth, tofu cube, carrot & green garnish inside bowl
    c.rect(40, 8, 41, 9, whi[6])    # white tofu
    c.px(42, 8, org[4])             # carrot flower
    c.px(43, 9, mid[5])             # snap pea garnish
    c.px(41, 10, cha[6])            # dashi broth gleam

    # (D) Right: Overflowing Square Cedar Masu Cup, Stoneware Jug & Warm Mini Counter Andon (x=48..59)
    # Square cedar masu cup (x=48..51, y=10..13)
    c.rect(48, 10, 51, 13, ced[2])
    c.rect(48, 10, 51, 11, ced[6])
    c.rect(49, 10, 50, 11, gls[6])  # brimming sake meniscus
    c.hline(48, 51, 12, cha[5])
    # Glazed brown-and-cream stoneware sake bottle (x=52..55, y=5..12)
    c.hline(53, 54, 5, crm[5])
    c.rect(52, 7, 55, 12, cha[2])
    c.rect(52, 7, 54, 9, crm[5])    # white top glaze drip
    c.px(52, 7, whi[6])
    c.hline(52, 55, 10, cha[4])
    # Warm glowing miniature wooden tabletop andon lamp at far right corner (x=56..59, y=4..11)
    c.rect(56, 4, 59, 11, dwd[1])
    c.rect(57, 5, 58, 9, org[5])
    c.px(57, 6, yel[5])             # warm candle core
    c.px(58, 7, yel[5])
    c.hline(56, 59, 4, dwd[3])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-izk-keg (3x3 = 48x48, Class A)
# 짚 장식 대형 사케 술통(코모다루) 3단 적층
# Iconic straw-wrapped Edo ceremonial sake casks stacked neatly with calligraphy labels.
# ---------------------------------------------------------------------------
def make_izk_keg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    stw = R["straw"]
    whi = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    mid = R["midori"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow & low dark-timber brewery display pallet (x=2..45, y=42..46)
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])
    c.rect(2, 41, 45, 44, dwd[0])
    c.hline(3, 44, 41, wod[4])      # 3/4 pallet top bevel
    c.hline(3, 44, 42, dwd[2])      # front beam
    for foot_x in (5, 22, 39):
        c.rect(foot_x, 43, foot_x + 3, 44, dwd[1])
    for gap_x0, gap_x1 in ((9, 21), (26, 38)):
        c.hline(gap_x0, gap_x1, 44, asp[0])

    def draw_komodaru(cx: int, top_y: int, bw: int, bh: int, motif: int) -> None:
        """Draw one crisp 3/4 straw-wrapped ceremonial komodaru sake cask."""
        half = bw // 2
        x0 = cx - half
        x1 = x0 + bw - 1
        y1 = top_y + bh - 1

        # 1) Cylindrical straw-wrapped komo body with gentle barrel bulge
        for y in range(top_y + 2, y1 + 1):
            rel = (y - (top_y + 2)) / max(1.0, (bh - 3))
            bulge = 1 if 0.22 <= rel <= 0.78 else 0
            lx = x0 - bulge
            rx = x1 + bulge
            c.px(lx, y, dwd[1])
            c.px(rx, y, dwd[0])
            for x in range(lx + 1, rx):
                nx = (x - lx) / max(1.0, rx - lx)
                # Woven straw vertical & horizontal texture locked to top-left sun
                if nx < 0.28:
                    base = yel[5] if (x + y) % 3 == 0 else yel[4]
                elif nx < 0.65:
                    base = yel[4] if (y % 2 == 0 and x % 2 == 0) else cha[6]
                elif nx < 0.85:
                    base = cha[5] if (x + y) % 2 == 0 else yel[2]
                else:
                    base = yel[1]
                c.px(x, y, base)

        # Bottom curved rim shadow
        c.hline(x0 + 1, x1 - 1, y1, dwd[1])

        # 2) Three horizontal braided black/indigo-and-straw binding ropes (nawa)
        for ry_off in (4, bh // 2 + 1, bh - 3):
            ry = top_y + ry_off
            bulge = 1 if 0.22 <= ((ry - top_y - 2) / max(1.0, bh - 3)) <= 0.78 else 0
            for x in range(x0 - bulge + 1, x1 + bulge):
                c.px(x, ry, kur[1] if (x + ry) % 2 == 0 else nav[2])

        # Diagonal upper-shoulder festive green/gold binding ties
        c.px(x0 + 1, top_y + 3, mid[3])
        c.px(x1 - 1, top_y + 3, mid[2])

        # 3) Crisp 3/4 Elliptical Woven-Straw Top Lid (top_y .. top_y+3)
        c.hline(x0 + 2, x1 - 2, top_y, dwd[1])
        c.hline(x0 + 1, x1 - 1, top_y + 1, yel[5])
        c.hline(x0 + 1, x1 - 1, top_y + 2, yel[4])
        c.hline(x0 + 2, x1 - 2, top_y + 3, cha[6])
        # Criss-cross dark hemp crown ropes across 3/4 top lid
        c.line(x0 + 2, top_y + 1, x1 - 2, top_y + 3, kur[1])
        c.line(x0 + 2, top_y + 3, x1 - 2, top_y + 1, kur[2])
        c.px(cx, top_y + 2, org[4])  # central cedar bung / knot accent

        # 4) Iconic Square White Washi Brewery Crest & Bold Sumi Calligraphy Label
        lw0 = cx - 4
        lw1 = cx + 4
        ly0 = top_y + 5
        ly1 = min(y1 - 2, top_y + bh - 3)
        c.rect(lw0, ly0, lw1, ly1, whi[6])
        c.vline(lw1, ly0, ly1, crm[4])
        c.frame(lw0, ly0, lw1, ly1, nav[2] if motif % 2 == 0 else red[2])
        c.rect(lw0 + 1, ly0 + 1, lw1 - 1, ly1 - 1, whi[6])

        # Bold Edo brush-calligraphy kanji character & vermilion hanko brewer's stamp
        cy_m = (ly0 + ly1) // 2
        if motif % 3 == 0:
            # Bold sake crest + vertical brush strokes
            c.vline(cx, ly0 + 2, ly1 - 2, ink[0])
            c.hline(cx - 2, cx + 2, cy_m - 1, ink[0])
            c.hline(cx - 2, cx + 2, cy_m + 1, ink[1])
        elif motif % 3 == 1:
            # Red rising-sun brewer emblem + calligraphy flank
            c.rect(cx - 1, cy_m - 1, cx + 1, cy_m + 1, red[3])
            c.px(cx, cy_m, red[4])
            c.vline(cx + 2, ly0 + 2, ly1 - 2, ink[0])
            c.vline(cx - 2, ly0 + 2, cy_m + 1, ink[1])
        else:
            # Indigo wave + gold gourd crest + kanji stroke
            c.hline(cx - 2, cx + 2, ly1 - 2, blu[3])
            c.vline(cx - 1, ly0 + 2, cy_m + 1, ink[0])
            c.vline(cx + 1, ly0 + 2, cy_m + 1, ink[0])
            c.hline(cx - 2, cx + 2, cy_m, ink[1])
        # Tiny red vermilion hanko stamp at lower-left of label
        c.px(lw0 + 1, ly1 - 1, red[3])

    # Render 3-tier pyramid back-to-front / bottom-to-top so 3/4 overlaps stack naturally:
    # Tier 1 (Bottom row: 3 casks across x=3..44, y=27..41, bw=13, bh=15)
    draw_komodaru(9, 27, 13, 15, motif=0)
    draw_komodaru(24, 27, 13, 15, motif=1)
    draw_komodaru(38, 27, 13, 15, motif=2)

    # Tier 2 (Middle row: 2 casks nestled in valleys, y=15..29, bw=13, bh=15)
    draw_komodaru(16, 15, 13, 15, motif=2)
    draw_komodaru(31, 15, 13, 15, motif=0)

    # Tier 3 (Top crowning cask: centered at x=24, y=2..17, bw=14, bh=16)
    draw_komodaru(24, 2, 14, 16, motif=1)

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-izk-gril (3x2 = 48x32, Class A)
# 숯불 생선·닭꼬치 굽는 로바타 화덕
# Glowing charcoal robatayaki grill hearth skewered with golden-brown fish and yakitori.
# ---------------------------------------------------------------------------
def make_izk_gril() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    mid = R["midori"]
    stw = R["straw"]
    stn = R["stone"]
    stl = R["steel"]
    kur = R["kuro"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath robata hearth box
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Seasoned Keyaki Timber Robata Hearth Outer Frame (x=3..44, y=5..28) ---
    c.rect(3, 5, 44, 28, dwd[0])
    # Thick 3/4 top timber surround frame (x=4..43, y=6..18)
    c.rect(4, 6, 43, 18, fwd[3])
    c.hline(4, 41, 6, cha[6])       # sunlit top-left frame bevel
    c.vline(4, 6, 17, cha[6])
    c.hline(4, 43, 18, cha[6])      # crisp front top arris
    # Iron/copper corner reinforcement plates (kanagu) at 4 corners of hearth rim
    for kx, ky in ((4, 6), (41, 6), (4, 17), (41, 17)):
        c.rect(kx, ky, kx + 2, ky + 1, kur[2])
        c.px(kx, ky, kur[4])
        c.px(kx + 1, ky, cha[6])

    # --- 2) Front Vertical Timber Hearth Box, Ash Damper & Charcoal Cubby (y=19..27) ---
    c.rect(4, 19, 43, 27, fwd[1])
    c.hline(4, 43, 19, dwd[1])      # lip shadow under top rail
    c.vline(4, 19, 27, fwd[3])
    c.vline(43, 19, 27, dwd[1])
    # Sliding iron ash-draft vent door on left-center front (x=9..23, y=21..26)
    c.rect(9, 21, 23, 26, kur[0])
    c.rect(10, 22, 22, 25, kur[2])
    for vx in (12, 14, 16, 18):
        c.vline(vx, 23, 24, org[3] if vx in (14, 16) else kur[0])  # faint warm ember glow through vents!
    c.px(20, 23, cha[6])            # brass slide knob
    # Recessed spare binchotan charcoal log cubby on right front (x=27..40, y=21..26)
    c.rect(27, 21, 40, 26, dwd[0])
    for lx, ly in ((28, 22), (31, 22), (34, 22), (37, 22), (29, 24), (32, 24), (35, 24), (38, 24)):
        c.rect(lx, ly, lx + 1, ly + 1, kur[1])
        c.px(lx, ly, kur[3])        # round charcoal end-grain

    # --- 3) Sunken Fine Grey Ash Bed & Glowing Binchotan Charcoal Pit (x=7..40, y=8..16) ---
    c.rect(7, 7, 40, 16, dwd[0])    # inner sunken hearth wall
    c.hline(8, 39, 8, wod[1])       # inner back wall thickness
    # Textured warm grey-white wood ash bed (x=8..39, y=9..16)
    for y in range(9, 17):
        for x in range(8, 40):
            c.px(x, y, stw[4] if (x + y * 2) % 3 == 0 else (stn[4] if (x * y) % 5 == 0 else stw[3]))

    # Glowing binchotan charcoal fire pit across center (x=11..36, y=10..15)
    for y in range(10, 16):
        for x in range(11, 37):
            dist = abs(x - 23.5) / 13.5 + abs(y - 12.5) / 3.2
            if dist <= 1.15:
                if (x + y) % 5 == 0:
                    col = kur[1]    # dark charcoal chunk silhouette over coals
                elif dist < 0.55:
                    col = yel[5] if (x * 3 + y) % 3 == 0 else org[5]
                elif dist < 0.85:
                    col = org[4] if (x + y) % 2 == 0 else aka[5]
                else:
                    col = red[2] if (x + y) % 2 == 0 else org[2]
                c.px(x, y, col)

    # --- 4) Left Side: Genshiyaki Skewered Whole River Fish (Ayu) Planted in Ash (x=9..21, y=3..15) ---
    # Three diagonal golden-grilled whole ayu sweetfish on bamboo skewers leaning over the coals
    fish_specs = [(10, 8), (15, 7), (20, 8)]
    for fx, fy in fish_specs:
        # Bamboo skewer planted into ash at (fx, fy+7) rising up-left
        c.px(fx + 1, fy + 6, ced[5])
        c.px(fx, fy + 5, ced[6])
        # Whole curved grilled fish body (6px long, crisp golden skin, silvery belly & char stripes)
        c.px(fx - 1, fy, cha[6])            # tail fin
        c.px(fx - 2, fy - 1, cha[5])
        c.px(fx, fy, cha[5])
        c.px(fx, fy + 1, org[4])            # golden roasted dorsal
        c.px(fx + 1, fy + 1, whi[5])        # salted silvery belly
        c.px(fx + 1, fy + 2, cha[6])
        c.px(fx + 2, fy + 2, dwd[1])        # grill sear stripe
        c.px(fx + 2, fy + 3, org[5])
        c.px(fx + 3, fy + 3, whi[6])        # head & salt crust
        c.px(fx + 3, fy + 4, kur[1])        # eye

    # --- 5) Right Side: Iron Grill Rack Sizzling with Yakitori Skewers & Tare Sauce Pot (x=24..42) ---
    # Twin iron grill bars spanning right half of pit (x=24..37, y=9 and y=15)
    c.hline(24, 37, 9, stl[3])
    c.hline(24, 37, 15, stl[4])
    # 4 plump yakitori chicken & negi scallion skewers grilling across the bars (x=25, 28, 31, 34)
    for sx in (25, 28, 31, 34):
        c.px(sx, 8, ced[5])                 # rear skewer tip
        c.rect(sx, 10, sx + 1, 10, org[5])  # golden glazed chicken
        c.rect(sx, 11, sx + 1, 11, mid[5])  # green scallion piece
        c.rect(sx, 12, sx + 1, 12, aka[5])  # tare-glazed thigh meat
        c.px(sx + 1, 12, dwd[1])            # char kiss
        c.rect(sx, 13, sx + 1, 13, mid[4])  # scallion
        c.rect(sx, 14, sx + 1, 14, org[4])  # chicken chunk
        c.vline(sx, 16, 17, ced[6])         # bamboo handle protruding over front timber rail!

    # Glazed dark-brown ceramic tare basting-sauce pot & bamboo brush on right rim (x=39..42, y=8..13)
    c.rect(39, 9, 42, 13, kur[0])
    c.rect(40, 10, 41, 12, cha[3])
    c.hline(39, 41, 9, cha[5])
    c.px(42, 7, ced[6])                     # basting brush handle sticking out of pot
    c.px(41, 8, ced[5])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-izk-tbl (3x2 = 48x32, Class A)
# 낮은 4인 원목 술상·술병·안주 접시
# Low varnished wooden tavern table crowded with sake cups, sashimi plate, and cushions.
# ---------------------------------------------------------------------------
def make_izk_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    mid = R["midori"]
    grn = R["green"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]

    def draw_zabuton(x0: int, y0: int, x1: int, y1: int) -> None:
        """Plump indigo-and-crimson Edo tavern zabuton floor cushion."""
        c.hline(x0 + 1, x1 - 1, y1 + 1, asp[0])
        c.rect(x0, y0, x1, y1, nav[0])
        c.px(x0, y0, None)
        c.px(x1, y0, None)
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, nav[2])
        c.hline(x0 + 1, x1 - 2, y0 + 1, blu[3])  # top-left cotton sheen
        c.hline(x0 + 1, x1 - 1, y1 - 1, nav[1])  # front cushion thickness
        # Corner crimson tassels & center white kasuri stitch tuft
        c.px(x0 + 1, y0 + 1, red[4])
        c.px(x1 - 1, y0 + 1, red[3])
        cx_z, cy_z = (x0 + x1) // 2, (y0 + y1) // 2
        c.px(cx_z, cy_z, whi[6])
        c.px(cx_z + 1, cy_z, blu[4])

    # --- 1) Rear Pair of Zabuton Floor Cushions Peeking Behind Table (y=2..7) ---
    draw_zabuton(9, 2, 19, 7)
    draw_zabuton(28, 2, 38, 7)

    # --- 2) Low Varnished Zelkova 4-Person Zataku Tavern Table (x=5..42, y=6..25) ---
    # Table ground shadow under 4 legs
    c.hline(5, 42, 25, asp[0])

    # Front carved apron & sturdy corner legs (y=19..25)
    c.rect(6, 19, 9, 25, dwd[0])     # front-left leg
    c.rect(7, 19, 8, 24, fwd[2])
    c.vline(7, 19, 24, cha[4])
    c.rect(38, 19, 41, 25, dwd[0])   # front-right leg
    c.rect(39, 19, 40, 24, fwd[1])
    # Sculpted front apron rail between legs (x=9..38, y=19..21)
    c.rect(9, 19, 38, 21, dwd[1])
    c.hline(9, 38, 20, fwd[2])

    # Rich varnished 3/4 reddish-amber zelkova tabletop (x=5..42, y=6..19)
    c.rect(5, 6, 42, 19, dwd[0])
    c.px(5, 6, None)
    c.px(42, 6, None)
    for y in range(7, 18):
        for x in range(6, 42):
            if y == 7 or x == 6:
                col = cha[6]
            elif (x + y * 4) % 9 == 0:
                col = aka[4]         # warm urushi-varnished wood grain
            elif x > 35:
                col = cha[4]
            else:
                col = cha[5] if (x + y) % 5 != 0 else aka[5]
            c.px(x, y, col)
    c.hline(6, 41, 17, cha[6])       # sunlit front tabletop edge
    c.hline(6, 41, 18, aka[3])       # front bevel thickness

    # --- 3) Crowded Izakaya Feast on Tabletop: Sashimi Geta Platter, Sake Flasks, Cups & Edamame ---
    # Center: Black-lacquer sashimi platter (x=18..29, y=8..15)
    c.rect(18, 9, 29, 15, kur[0])
    c.rect(19, 9, 28, 14, kur[2])
    c.hline(19, 27, 9, kur[4])
    # Green shiso leaf bed, red maguro tuna sashimi slices, white tai slices & wasabi dab
    c.rect(20, 10, 23, 12, mid[4])
    c.rect(20, 11, 22, 13, red[3])   # crimson maguro tuna slices
    c.px(21, 11, red[4])
    c.px(22, 12, red[4])
    c.rect(24, 10, 26, 12, whi[6])   # white sea-bream sashimi
    c.px(25, 11, pnk[4])
    c.px(27, 13, grn[4])             # tiny green wasabi mound
    # Tiny soy sauce dish below platter (x=22..24, y=15..16)
    c.rect(22, 15, 24, 16, whi[5])
    c.px(23, 15, dwd[1])             # dark shoyu soy sauce center

    # Left setting: Tall white-and-blue tokkuri sake flask (x=11..14, y=5..12) & 2 sake cups
    c.hline(12, 13, 5, whi[6])
    c.hline(12, 13, 6, crm[4])
    c.rect(11, 7, 14, 11, whi[5])
    c.vline(11, 7, 10, whi[6])
    c.hline(11, 14, 9, blu[3])
    c.hline(12, 13, 12, crm[3])
    # Left & rear-left guest ochoko sake cups + chopsticks
    for cx0, cy0 in ((8, 10), (14, 14)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, whi[6])
        c.px(cx0 + 1, cy0, gls[6])
    c.hline(10, 16, 16, ced[6])      # front-left chopsticks

    # Right setting: Bowl of bright green salted edamame (x=32..37, y=8..11), yakitori dish & 2 sake cups
    c.rect(32, 8, 37, 11, wod[2])
    c.rect(33, 8, 36, 10, grn[4])
    c.px(34, 8, grn[5])
    c.px(35, 9, mid[5])
    # Second warm stoneware sake flask on upper right (x=38..40, y=6..11)
    c.px(39, 6, cha[6])
    c.rect(38, 7, 40, 11, cha[3])
    c.vline(38, 7, 10, cha[5])
    # Right & front-right guest ochoko cups + chopsticks
    for cx0, cy0 in ((31, 13), (37, 13)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, whi[6])
        c.px(cx0 + 1, cy0, gls[6])
    c.hline(31, 37, 16, ced[6])      # front-right chopsticks

    # --- 4) Front Pair of Zabuton Cushions Drawn in Foreground (y=23..29) ---
    draw_zabuton(10, 23, 20, 29)
    draw_zabuton(27, 23, 37, 29)

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-izk-menu (3x2 = 48x32, Class A)
# 나무 팻말 주렁주렁 걸린 이자카야 메뉴벽
# Dark wooden wall rack hung with neat vertical rows of pale-wood drink and dish plaques.
# ---------------------------------------------------------------------------
def make_izk_menu() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    whi = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    ib = R["ibushi"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow beneath freestanding dark-timber menu rack base
    c.rect(2, 28, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) 3/4 Sloped Ibushi-Tile & Cedar Eave Hood + Freestanding Base Feet (x=2..45, y=2..29) ---
    # 3/4 Top protective mini-eave rooflet (y=2..6) giving unmistakable 3/4 top depth
    c.rect(2, 2, 45, 6, dwd[0])
    c.hline(3, 44, 2, ib[4])
    for x in range(3, 45):
        rib = (x % 3 == 0)
        c.px(x, 3, ib[6] if rib else ib[4])
        c.px(x, 4, ib[5] if rib else ib[3])
        c.px(x, 5, ib[6] if rib else ib[2])
    c.hline(2, 45, 6, cha[5])        # warm cedar fascia trim under rooflet

    # Dark charred-cedar (yakisugi) backboard & heavy side posts (x=3..44, y=7..28)
    c.rect(3, 7, 44, 28, dwd[0])
    c.rect(4, 7, 43, 26, dwd[1])
    # Horizontal timber plank seams across dark backboard
    for py in (11, 16, 21):
        c.hline(6, 41, py, dwd[0])
        c.hline(6, 41, py + 1, dwd[2])
    # Heavy left & right vertical posts (x=3..5, x=42..44) + 3/4 projecting shoe feet (y=26..29)
    for px0 in (3, 42):
        c.rect(px0, 7, px0 + 2, 29, dwd[0])
        c.vline(px0 + 1, 7, 28, wod[3] if px0 == 3 else wod[2])
        c.px(px0 + 1, 27, cha[6])    # brass joint pin
    # Bottom sill beam (y=26..28)
    c.hline(5, 42, 26, wod[4])
    c.hline(5, 42, 27, dwd[2])

    # Twin horizontal wooden peg rails at y=7 and y=17
    c.hline(6, 41, 7, wod[4])
    c.hline(6, 41, 17, wod[4])

    # --- 2) Two Dense Rows of Hanging Pale-Hinoki Shinagaki Menu Plaques ---
    # 8 plaques per row (each 3px wide, 1px dark gap between plaques) across x=6..37,
    # leaving x=38..41 on right for a glowing mini red "酒" chochin lantern charm!
    upper_styles = [
        ("hinoki", 8), ("hinoki", 9), ("red", 9), ("hinoki", 8),
        ("washi", 9), ("hinoki", 8), ("hinoki", 9), ("hinoki", 8),
    ]
    lower_styles = [
        ("hinoki", 8), ("washi", 8), ("hinoki", 8), ("hinoki", 7),
        ("hinoki", 8), ("red", 8), ("hinoki", 8), ("hinoki", 7),
    ]

    def draw_plaque_row(y_rail: int, specs: list[tuple[str, int]], seed: int) -> None:
        for idx, (kind, plen) in enumerate(specs):
            px0 = 6 + idx * 4
            px1 = px0 + 2
            py0 = y_rail + 1
            py1 = py0 + plen - 1

            # Brass hanging peg on rail
            c.px(px0 + 1, y_rail, cha[7])
            # Cast drop-shadow on dark backboard right/bottom of plaque
            c.vline(px1 + 1, py0 + 1, py1 + 1, dwd[0])
            c.hline(px0 + 1, px1 + 1, py1 + 1, dwd[0])

            if kind == "red":
                # Vermilion lacquer "Today's Special / Seasonal Sake" plaque
                c.rect(px0, py0, px1, py1, red[2])
                c.vline(px0, py0, py1, red[4])
                c.px(px0 + 1, py0, org[5])
                for ky in range(py0 + 2, py1):
                    if (ky + idx) % 2 == 0:
                        c.px(px0 + 1, ky, whi[6])
            elif kind == "washi":
                # Crisp white handmade washi paper slip pasted over cedar board
                c.rect(px0, py0, px1, py1, whi[5])
                c.vline(px0, py0, py1, whi[6])
                c.hline(px0, px1, py0, ced[5])
                for ky in range(py0 + 2, py1 - 1):
                    c.px(px0 + 1, ky, ink[0] if (ky + seed) % 2 == 0 else whi[5])
                c.px(px0 + 1, py1 - 1, red[3])  # red price seal
            else:
                # Classic pale golden hinoki cypress wooden menu tag
                hi = cha[7] if idx % 2 == 0 else yel[5]
                mid_c = cha[6] if idx % 2 == 0 else ced[5]
                c.rect(px0, py0, px1, py1, mid_c)
                c.vline(px0, py0, py1, hi)
                c.px(px0 + 1, py0, dwd[2])      # peg hole
                # Sumi-ink vertical brush-written dish characters & price mark
                for ky in range(py0 + 2, py1):
                    if ky == py1 - 1 and (idx + seed) % 3 == 0:
                        c.px(px0 + 1, ky, red[3])
                    elif (ky + idx + seed) % 2 == 0:
                        c.px(px0 + 1, ky, ink[0])
                    elif (ky * 3 + idx) % 4 == 0:
                        c.px(px0 + 1, ky, ink[2])

    draw_plaque_row(7, upper_styles, seed=1)
    draw_plaque_row(17, lower_styles, seed=4)

    # --- 3) Glowing Red Mini Izakaya Chochin Lantern Hung at Right Post (x=38..42, y=8..17) ---
    c.px(40, 7, cha[6])              # hook
    c.hline(39, 41, 8, dwd[0])       # top lantern cap
    c.rect(38, 9, 42, 14, red[2])
    c.rect(39, 9, 41, 14, red[4])
    c.vline(40, 10, 13, org[5])      # warm inner candle glow
    c.px(40, 11, ink[0])             # brush stroke on lantern
    c.px(40, 12, yel[5])
    c.hline(39, 41, 15, dwd[0])      # bottom lantern ring
    c.px(40, 16, org[4])             # tassel

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-izk-sugi (2x3 = 32x48, Class A)
# 양조장 처마 매단 초록 삼나무 구(스기다마)
# Timber brewery post suspending a classic round green cedar-needle sugidama brewer's ball.
# ---------------------------------------------------------------------------
def make_izk_sugi() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    red = R["red"]
    org = R["orange"]
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]
    grn = R["green"]
    stn = R["stone"]
    ib = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone plinth & ceramic sake jug
    c.rect(3, 44, 23, 46, asp[0])
    c.hline(5, 21, 47, asp[1])

    # --- 1) Carved Granite Tsuka-ishi Post Plinth & Ceramic Brewery Jug at Base (y=37..45) ---
    c.rect(3, 39, 14, 45, stn[0])
    c.hline(4, 13, 40, stn[5])       # 3/4 top granite bevel
    c.hline(4, 13, 41, stn[4])
    c.rect(4, 42, 13, 44, stn[2])    # front stone face
    c.px(4, 42, stn[4])

    # Glazed brown-and-white ceramic sakagura jug resting beside post base (x=14..21, y=35..44)
    c.hline(17, 18, 35, whi[6])      # jug mouth
    c.hline(17, 18, 36, crm[4])      # neck + straw cord
    c.px(19, 36, yel[4])
    c.rect(15, 37, 20, 43, dwd[1])
    c.rect(15, 37, 19, 39, whi[5])   # white upper glaze
    c.px(16, 37, whi[6])
    c.rect(15, 40, 19, 43, cha[3])   # rich brown Tamba lower glaze
    c.vline(15, 40, 42, cha[5])
    c.rect(17, 40, 18, 42, whi[6])   # tiny white brewery slip label
    c.px(17, 41, ink[0])

    # --- 2) Heavy Vertical Dark-Cedar Brewery Pillar & Cantilevered Tiled Eave Arm (y=2..40) ---
    # Vertical post (x=6..11, y=8..40)
    c.rect(6, 8, 11, 40, dwd[0])
    c.vline(7, 9, 39, wod[4])        # sunlit left wood grain
    c.vline(8, 9, 39, wod[3])
    c.vline(9, 9, 39, dwd[3])
    c.vline(10, 9, 39, dwd[2])

    # Diagonal cedar knee-brace supporting cantilevered eave beam (x=11..17, y=10..16)
    for i in range(6):
        c.px(12 + i, 15 - i, wod[3])
        c.px(12 + i, 16 - i, dwd[1])

    # Cantilevered horizontal eave beam (x=3..28, y=8..10)
    c.rect(3, 8, 28, 10, dwd[0])
    c.hline(4, 27, 9, wod[4])
    c.px(27, 9, cha[6])              # brass beam-end cap plate

    # Crisp 3/4 Sloped Ibushi-Kawara Grey Tiled Brewery Eave Rooflet (x=2..29, y=2..8)
    c.rect(2, 2, 29, 8, ib[0])
    c.px(2, 2, None)
    c.px(29, 2, None)
    for y in range(3, 8):
        for x in range(3, 29):
            is_ridge = ((x - 3) % 3 == 0)
            if y == 3:
                col = ib[6] if x < 22 else ib[5]
            elif y == 7:
                # Round gawara eave-end tiles with tiny pale crests
                col = ib[6] if is_ridge else ib[2]
            else:
                col = ib[5] if is_ridge else ib[3]
            c.px(x, y, col)

    # Sacred white shide zigzag paper blessings tucked along beam (x=13..15 and x=25..26, y=10..13)
    for sx in (14, 26):
        c.px(sx, 10, whi[6])
        c.px(sx - 1, 11, whi[5])
        c.px(sx, 12, whi[6])
        c.px(sx - 1, 13, crm[4])

    # --- 3) Braided Straw Rope, Conical Woven Cap & Spherical Green Sugidama Cedar Ball ---
    # Hanging rope at x=20..21, y=10..14
    c.vline(20, 10, 14, yel[4])
    c.vline(21, 10, 14, cha[5])

    # Woven bamboo/straw conical rain-cap atop the sugidama (x=16..25, y=13..16)
    c.hline(19, 22, 13, yel[5])
    c.hline(17, 24, 14, yel[4])
    c.hline(16, 25, 15, cha[6])
    c.hline(16, 25, 16, dwd[2])

    # Lush Spherical Trimmed Green Cedar-Needle Sugidama (cx=20.5, cy=23.5, r=8.2 -> x=12..29, y=15..32)
    cx_s, cy_s, rad = 20.5, 23.5, 8.2
    for y in range(15, 33):
        for x in range(12, 30):
            # Preserve conical straw cap on top center
            if y <= 16 and 16 <= x <= 25 and (y < 16 or 17 <= x <= 24):
                continue
            dx = x - cx_s
            dy = y - cy_s
            dist = math.hypot(dx, dy)
            # Subtle bristling cedar-needle outer edge modulation
            edge_mod = 0.35 if ((x * 5 + y * 3) % 4 == 0) else 0.0
            if dist <= rad + edge_mod:
                # Top-left 3D spherical lighting (-0.6, -0.65) + needle tuft texture
                light = (-dx * 0.62 - dy * 0.65) / rad
                tuft = ((x * 7 + y * 11) % 5)
                if dist >= rad - 0.7:
                    col = mid[0] if light < 0.1 else mid[2]
                elif light > 0.45:
                    col = mid[6] if tuft in (0, 2) else grn[4]
                elif light > 0.10:
                    col = grn[3] if tuft % 2 == 0 else mid[4]
                elif light > -0.28:
                    col = mid[3] if tuft % 2 == 0 else fol[3]
                else:
                    col = fol[1] if tuft != 0 else mid[1]
                c.px(x, y, col)

    # --- 4) Hanging Wooden Sake-Fuda ("新酒" Fresh Brew Plaque) Below Sugidama (x=18..23, y=32..41) ---
    c.px(20, 32, red[3])             # crimson braided cord knot
    c.px(21, 32, red[2])
    c.rect(18, 33, 23, 40, dwd[1])
    c.rect(19, 33, 22, 39, ced[6])
    c.vline(19, 33, 39, cha[7])
    # Crisp vertical sumi kanji strokes + red brewer stamp
    c.px(20, 34, ink[0])
    c.px(21, 35, ink[0])
    c.px(20, 36, ink[1])
    c.px(21, 37, ink[0])
    c.px(20, 38, red[3])
    # Hanging crimson tassel tail at y=41..42
    c.px(20, 41, red[4])
    c.px(21, 42, red[3])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-izk-vat (3x3 = 48x48, Class A)
# 사케 양조장 대형 삼나무 발효 탱크·사다리
# Massive bamboo-hooped cedar sake brewing vat with wooden stirring paddle and step.
# ---------------------------------------------------------------------------
def make_izk_vat() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    mid = R["midori"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow beneath massive kioke cedar vat, cradle & ladder feet
    c.ellipse(22.5, 43.0, 17.5, 3.8, asp[0])
    c.rect(34, 43, 45, 46, asp[0])

    # Dark-timber brewery floor cradle beams keeping giant vat off damp stone (x=7..38, y=41..45)
    for bx0 in (10, 31):
        c.rect(bx0, 41, bx0 + 4, 45, dwd[0])
        c.hline(bx0 + 1, bx0 + 3, 42, wod[3])
        c.hline(bx0 + 1, bx0 + 3, 43, dwd[2])

    # --- 1) Giant Tapered Cedar-Stave Kioke Vat Body (cx=22.5, y=11..42) ---
    cx_v = 22.5
    for y in range(12, 43):
        t = (y - 12) / 30.0
        rx = 16.2 - 1.8 * t          # authentic gentle downward kioke taper
        # Curved bottom ellipse profile at y=39..42
        x_min = int(round(cx_v - rx))
        x_max = int(round(cx_v + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - cx_v) / max(rx, 0.1)  # -1.0 .. +1.0
            # Curved bottom cutoff
            bot_curve = 40.2 + 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > bot_curve:
                continue
            if x == x_min or x == x_max or y >= int(bot_curve):
                c.px(x, y, dwd[0])
                continue
            # Individual vertical cedar stave plank seams every 3..4 px
            stave_id = (x - 6) // 3
            is_seam = ((x - 6) % 3 == 0)
            if is_seam:
                col = wod[2] if nx < 0.2 else dwd[1]
            elif nx < -0.55:
                col = ced[5] if stave_id % 2 == 0 else cha[6]
            elif nx < 0.05:
                col = cha[6] if (stave_id + y // 6) % 2 == 0 else ced[5]
            elif nx < 0.50:
                col = ced[4] if stave_id % 2 == 0 else cha[5]
            elif nx < 0.80:
                col = ced[2] if stave_id % 2 == 0 else wod[4]
            else:
                col = wod[2]
            c.px(x, y, col)

    # --- 2) Four Thick Braided Split-Bamboo Hoops (Take-Taga) Wrapping the Cedar Vat ---
    for hy_base in (18, 25, 32, 38):
        t = (hy_base - 12) / 30.0
        rx = 16.5 - 1.8 * t
        x_min = int(round(cx_v - rx))
        x_max = int(round(cx_v + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - cx_v) / max(rx, 0.1)
            curve_y = int(round(hy_base + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if x == x_min or x == x_max:
                c.vline(x, curve_y - 1, curve_y + 1, dwd[0])
                continue
            # Diagonal braided golden/green bamboo hoop strands (3px tall band)
            braid = ((x + hy_base) % 3 == 0)
            if nx < -0.15:
                top_c = yel[5] if braid else mid[5]
                mid_c = cha[6] if braid else yel[4]
            elif nx < 0.45:
                top_c = yel[4] if braid else cha[6]
                mid_c = mid[3] if braid else cha[5]
            else:
                top_c = cha[4] if braid else yel[2]
                mid_c = dwd[2]
            c.px(x, curve_y - 1, top_c)
            c.px(x, curve_y, mid_c)
            c.px(x, curve_y + 1, dwd[1])

    # Wooden drainage spigot plug (nomikuchi) at lower front-left (x=18..20, y=36..38)
    c.rect(18, 36, 20, 38, dwd[1])
    c.px(18, 36, cha[6])
    c.px(19, 37, ced[5])

    # --- 3) Wide 3/4 Elliptical Open Top Rim & Foaming Creamy Moromi Sake Mash (y=6..18) ---
    # Outer dark outline & thick cedar stave lip
    c.ellipse(cx_v, 12.0, 16.8, 6.0, dwd[0])
    c.ellipse(cx_v, 12.0, 15.8, 5.3, cha[6])
    c.ellipse(cx_v, 11.7, 15.4, 5.0, ced[6])
    # Inner vat wall shadow above mash level
    c.ellipse(cx_v, 12.0, 14.2, 4.3, wod[2])

    # Bubbling, frothy creamy-white fermenting moromi rice-koji mash (cy=12.4, rx=13.8, ry=3.9)
    for y in range(8, 17):
        for x in range(8, 37):
            dx = (x - cx_v) / 13.8
            dy = (y - 12.5) / 3.8
            if dx * dx + dy * dy <= 1.0:
                # Frothy fermentation foam domes & yeast bubble rings
                pat = (x * 5 + y * 7) % 11
                if pat in (0, 3):
                    col = whi[6]
                elif pat in (1, 6):
                    col = yel[5]     # warm golden koji foam highlight
                elif pat in (2, 8):
                    col = kin[4]
                else:
                    col = crm[6] if x < 24 else crm[5]
                c.px(x, y, col)

    # Re-affirm crisp sunlit front inner-and-outer cedar rim curve in front of mash (y=15..18)
    for x in range(8, 38):
        nx = (x - cx_v) / 16.0
        if abs(nx) <= 1.0:
            ry_f = int(round(12.0 + 5.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.px(x, ry_f - 1, ced[6] if nx < 0.35 else cha[5])
            c.px(x, ry_f, dwd[1])

    # --- 4) Brewer's Long Wooden Stirring Paddle (Kaibo) Emerging from Moromi Mash ---
    # T-handle at upper left (x=8..13, y=2..4) plunging diagonally into mash at (19, 13)
    c.line(10, 3, 19, 13, dwd[1])
    c.line(11, 3, 20, 13, cha[7])
    c.line(12, 4, 20, 12, ced[5])
    # Cross T-grip at top-left (x=8..13, y=2..4)
    c.line(8, 4, 13, 2, cha[7])
    c.line(8, 5, 13, 3, wod[3])
    # Frothy white moromi foam clinging around paddle entry at (18..21, 12..13)
    c.hline(18, 21, 13, whi[6])
    c.px(19, 12, yel[5])

    # --- 5) Lean-to Brewer's Wooden Step-Ladder on Right & Small Cedar Tasting Bucket on Left ---
    # Angled wooden ladder leaning from floor (x=37..44, y=45) up to right vat rim (x=33..39, y=13)
    for rail_off, rcol in ((0, cha[7]), (5, cha[5])):
        x_top = 33 + rail_off
        x_bot = 38 + rail_off
        c.line(x_top, 13, x_bot, 44, rcol)
        c.line(x_top + 1, 13, x_bot + 1, 44, dwd[1])
    # 6 horizontal wooden ladder rungs between the two angled rails
    for step_t in (0.14, 0.30, 0.46, 0.62, 0.78, 0.92):
        ry = int(round(13 + step_t * 31))
        lx = int(round(33 + step_t * 5))
        c.hline(lx + 1, lx + 5, ry, cha[6])
        c.hline(lx + 1, lx + 5, ry + 1, dwd[1])

    # Small hooped cedar kiki-zake tasting pail at front-left base (x=3..9, y=37..44)
    c.rect(3, 38, 9, 44, dwd[0])
    c.hline(4, 8, 38, whi[6])        # fresh sake inside small pail
    c.hline(4, 8, 39, ced[6])
    c.rect(4, 40, 8, 43, cha[5])
    c.vline(4, 40, 43, cha[6])
    c.hline(4, 8, 41, yel[4])        # tiny bamboo hoop
    c.vline(6, 35, 38, ced[5])       # upright ladle/handle tab

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-izk-jar (3x3 = 48x48, Class A)
# 도자기 술병·마수(나무 잔) 진열 목재 찬장
# Tavern timber bottle shelf filled with glazed stoneware sake jugs and square wood cups.
# ---------------------------------------------------------------------------
def make_izk_jar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath tall sakadana bottle hutch
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) Tall 3/4 Zelkova/Cedar Bottle Hutch Frame & Top Deck (x=3..44, y=4..44) ---
    c.rect(3, 4, 44, 44, dwd[0])
    # Crisp 3/4 top deck plane (y=5..8)
    c.rect(4, 5, 43, 7, fwd[4])
    c.hline(4, 41, 5, cha[6])        # sunlit top-left edge
    c.hline(4, 43, 8, cha[6])        # front cornice arris
    c.hline(4, 43, 9, fwd[2])

    # Outer side stiles (x=4..5, x=42..43) & dark-timber interior backboard
    c.rect(6, 10, 41, 38, dwd[1])
    c.vline(4, 9, 43, fwd[4])
    c.vline(5, 9, 43, fwd[2])
    c.vline(42, 9, 43, fwd[2])
    c.vline(43, 9, 43, dwd[1])

    # Horizontal shelf planks at y=18..19, y=28..29, and cabinet deck y=38..39
    for sy in (18, 28, 38):
        c.hline(5, 42, sy, cha[6])
        c.hline(5, 42, sy + 1, fwd[2])
        if sy < 38:
            c.hline(6, 41, sy + 2, dwd[0])  # under-shelf shadow

    # Bottom twin drawer apron & bracket feet (y=40..44)
    c.rect(6, 40, 22, 43, fwd[2])
    c.frame(6, 40, 22, 43, dwd[1])
    c.hline(13, 15, 41, cha[7])      # left brass drawer pull
    c.rect(25, 40, 41, 43, fwd[2])
    c.frame(25, 40, 41, 43, dwd[1])
    c.hline(32, 34, 41, cha[7])      # right brass drawer pull
    c.vline(23, 40, 43, dwd[1])
    c.vline(24, 40, 43, fwd[3])
    # Center floor cutout between bracket feet at y=44
    c.rect(9, 44, 38, 44, asp[0])

    # --- 2) Top Hutch Crown Display (y=1..6): Stacked Masu Cups & Cobalt Sake Bottle ---
    # Mini pyramid of 3 square cedar masu cups on top-left (x=8..16, y=2..6)
    for mx0, my0 in ((8, 4), (13, 4), (10, 1)):
        c.rect(mx0, my0, mx0 + 3, my0 + 2, ced[5])
        c.hline(mx0, mx0 + 3, my0, cha[7])
        c.px(mx0 + 3, my0 + 2, wod[3])
    # Squat celadon ceramic sake bottle on top-right (x=33..37, y=1..6)
    c.hline(34, 36, 1, tel[5])
    c.rect(33, 3, 37, 6, tel[3])
    c.vline(33, 3, 6, tel[5])
    c.px(35, 2, tel[4])

    # --- 3) Shelf 1 (y=10..17): Glazed Two-Tone Kayoi-Dokkuri Stoneware Sake Jugs ---
    jug_xs = [8, 15, 22, 29, 35]
    for idx, jx in enumerate(jug_xs):
        # Stopper & flared ceramic lip
        c.hline(jx + 1, jx + 2, 10, red[3] if idx % 2 == 0 else yel[4])
        c.hline(jx + 1, jx + 2, 11, whi[6])
        if idx == 2:
            # Cobalt-blue & white Arita porcelain tokkuri
            c.rect(jx, 12, jx + 4, 17, whi[5])
            c.vline(jx, 12, 17, whi[6])
            c.hline(jx, jx + 4, 14, blu[3])
            c.hline(jx, jx + 4, 16, blu[2])
        else:
            # Classic Edo two-tone Tamba stoneware kayoi-dokkuri (white shoulder, dark amber belly)
            c.rect(jx, 12, jx + 4, 13, whi[5])
            c.px(jx, 12, whi[6])
            c.rect(jx, 14, jx + 4, 17, cha[3] if idx % 2 == 0 else wod[3])
            c.vline(jx, 14, 17, cha[5])
            # Tiny white hanging wooden tally tag / calligraphy label
            c.rect(jx + 1, 14, jx + 2, 16, whi[6])
            c.px(jx + 1, 15, ink[0])

    # --- 4) Shelf 2 (y=20..27): Neat Stacks of Square Hinoki & Red-Lacquer Masu Wooden Cups ---
    # Center vertical divider post in Shelf 2 at x=23..24
    c.vline(23, 20, 27, fwd[3])
    c.vline(24, 20, 27, dwd[1])

    # Left bay (x=7..22): Pyramid & rows of square pale-hinoki masu cups with burnt brewer brands
    masu_coords = [(7, 24), (12, 24), (17, 24), (9, 21), (15, 21)]
    for mx, my in masu_coords:
        c.rect(mx, my, mx + 3, my + 3, cha[5])
        c.hline(mx, mx + 3, my, cha[7])      # 3/4 square cedar rim
        c.vline(mx, my, my + 3, yel[5])      # sunlit left face
        c.px(mx + 2, my + 2, dwd[2])         # yak印 burnt brand mark

    # Right bay (x=26..40): Celebration vermilion-lacquer masu cups + twin celadon flasks
    for mx, my in ((26, 24), (31, 24), (28, 21)):
        c.rect(mx, my, mx + 3, my + 3, red[2])
        c.hline(mx, mx + 3, my, red[4])
        c.px(mx + 1, my + 1, org[5])         # gold crest dot
    for tx in (36, 39):
        c.px(tx, 21, tel[5])
        c.rect(tx, 22, tx + 1, 27, tel[3])
        c.vline(tx, 22, 27, tel[4])

    # --- 5) Shelf 3 (y=30..37): Plump Earthenware Sake Kame Jars & Ochoko Cup Tray ---
    # Three large round-bellied stoneware sake jars (x=7..14, 16..23, 25..32)
    for k_idx, kx in enumerate((7, 16, 25)):
        # Red cloth or braided straw tied lid cover
        c.hline(kx + 2, kx + 4, 30, red[3] if k_idx != 1 else yel[4])
        c.hline(kx + 1, kx + 5, 31, red[4] if k_idx != 1 else cha[6])
        # Plump glazed stoneware belly
        c.rect(kx + 1, 32, kx + 5, 37, cha[2] if k_idx != 2 else nav[1])
        c.vline(kx, 33, 36, cha[4] if k_idx != 2 else nav[3])
        c.vline(kx + 6, 33, 36, dwd[1])
        c.vline(kx + 1, 32, 36, cha[5] if k_idx != 2 else blu[3])
        # Diamond white washi belly label with kanji
        c.rect(kx + 2, 33, kx + 4, 35, whi[6])
        c.px(kx + 3, 34, ink[0])

    # Small wooden tray of white porcelain ochoko cups at lower right (x=34..40, y=34..37)
    c.rect(34, 36, 40, 37, ced[4])
    for ox in (35, 37, 39):
        c.rect(ox, 34, ox + 1, 35, whi[6])
        c.px(ox, 35, blu[3])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-izk-scrn (3x2 = 48x32, Class A)
# 좌석 분리용 대나무 격자 칸막이(츠이타테)
# Freestanding woven bamboo-and-cedar tavern partition screen.
# ---------------------------------------------------------------------------
def make_izk_scrn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    fol = R["foliage"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath perpendicular stabilizer shoe-feet & low stretcher
    c.rect(5, 24, 11, 30, asp[0])
    c.rect(36, 24, 42, 30, asp[0])
    c.hline(11, 36, 28, asp[0])

    # --- 1) Twin 3/4 Perpendicular Cedar Stabilizer Shoe-Feet (Ashi) (x=5..10, x=37..42, y=22..29) ---
    for fx0 in (5, 37):
        # Rear half of shoe-foot extending behind screen plane (y=22..24)
        c.rect(fx0 + 1, 22, fx0 + 4, 24, dwd[1])
        c.hline(fx0 + 1, fx0 + 4, 22, wod[4])
        # Front projecting half of shoe-foot extending toward viewer (y=25..29)
        c.rect(fx0, 25, fx0 + 5, 29, dwd[0])
        c.rect(fx0 + 1, 25, fx0 + 4, 27, fwd[3])
        c.hline(fx0 + 1, fx0 + 3, 25, cha[6])  # sunlit 3/4 top chamfer of front foot
        c.hline(fx0 + 1, fx0 + 4, 28, fwd[1])

    # --- 2) Sturdy Cedar Outer Partition Frame & 3/4 Top Cap Beam (x=4..43, y=3..26) ---
    # Projecting winged 3/4 top cap beam (kasagi, x=4..43, y=3..6)
    c.rect(4, 3, 43, 6, dwd[0])
    c.hline(5, 42, 3, cha[7])        # bright 3/4 top plane highlight
    c.hline(5, 42, 4, cha[5])        # 3/4 top plane mid
    c.hline(4, 43, 5, fwd[2])        # front cap face
    # Mortised dark-wood end caps on projecting top rail
    c.rect(4, 3, 5, 5, dwd[2])
    c.rect(42, 3, 43, 5, dwd[1])

    # Vertical main side posts (x=7..9 and x=38..40, y=6..27)
    for px0 in (7, 38):
        c.rect(px0, 6, px0 + 2, 27, dwd[0])
        c.vline(px0 + 1, 6, 26, fwd[3] if px0 == 7 else fwd[2])
        c.px(px0 + 1, 12, cha[6])    # brass tenon pin
        c.px(px0 + 1, 20, cha[6])

    # Horizontal divider rails at y=11..12, y=20..21, and bottom rail y=25..26
    for ry in (11, 20, 25):
        c.hline(9, 38, ry, cha[5])
        c.hline(9, 38, ry + 1, dwd[1])

    # --- 3) Upper Open-Work Bamboo Koshi Lattice Transom (x=10..37, y=7..10) ---
    # Genuine semi-open vertical bamboo bars with transparent apertures so floor tiles peek through!
    for x in range(10, 38):
        if (x - 10) % 3 == 0:
            c.vline(x, 7, 10, mid[5] if x < 28 else mid[4])
        elif (x - 10) % 3 == 1:
            c.vline(x, 7, 10, dwd[1])
        else:
            # Open 1px lattice window with a thin horizontal mid-tie at y=8
            c.vline(x, 7, 10, None)
            c.px(x, 8, cha[5])

    # --- 4) Main Center Panel: Hand-Woven Golden & Green Split-Bamboo Ajiro Mat (x=10..37, y=13..19) ---
    for y in range(13, 20):
        for x in range(10, 38):
            # Crisp diagonal herringbone bamboo-strip weave (ajiro-ami)
            diag = (x + y * 2) % 6
            knot = ((x - y) % 7 == 0)
            if knot:
                col = mid[4] if x < 28 else mid[3]   # fresh green bamboo node accent
            elif diag in (0, 1):
                col = yel[5] if x < 26 else yel[4]
            elif diag in (2, 3):
                col = cha[6] if x < 30 else cha[5]
            else:
                col = cha[4] if (x + y) % 2 == 0 else yel[2]
            c.px(x, y, col)
    # Recessed inner frame shadow along top & left of woven panel
    c.hline(10, 37, 13, dwd[1])

    # --- 5) Lower Panel: Fluted Dark-Cedar Kickboard Dado (x=10..37, y=22..24) ---
    for x in range(10, 38):
        if x == 23 or x == 24:
            c.vline(x, 22, 24, dwd[2] if x == 23 else dwd[0])  # central muntin stile
        elif x % 2 == 0:
            c.vline(x, 22, 24, fwd[2])
        else:
            c.vline(x, 22, 24, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-izk-mat (2x1 = 32x16, Class C, decal=true)
# 선술집 입구 짚 발판·게타 나막신(바닥)
# Walkable woven straw tavern entrance mat with a pair of wooden geta sandals.
# ---------------------------------------------------------------------------
def make_izk_mat() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    dwd = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    stw = R["straw"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    red = R["red"]
    asp = R["asphalt"]

    # --- 1) Walkable Braided Rice-Straw Mushiro Entrance Mat (x=1..21, y=2..13) ---
    # Soft 1px floor contact edge along bottom & right of mat (y=14, x=22)
    c.hline(2, 21, 14, asp[1])

    # Top & bottom indigo cotton cloth heri borders (y=2..3 and y=12..13, x=2..20)
    for by0 in (2, 12):
        for x in range(2, 21):
            is_kasuri = ((x - 3) % 4 == 0)
            c.px(x, by0, blu[3] if is_kasuri else nav[2])
            c.px(x, by0 + 1, whi[5] if is_kasuri else nav[1])

    # Woven golden straw body (x=2..20, y=4..11)
    for y in range(4, 12):
        for x in range(2, 21):
            # Subtle worn center footpath & crisp horizontal braided straw texture
            in_center = (8 <= x <= 14 and 6 <= y <= 9)
            if (x - 2) % 6 == 0:
                # Vertical warp twine binding rows
                col = cha[4] if y % 2 == 0 else dwd[2]
            elif in_center and (x + y) % 2 == 0:
                col = stw[3] if y % 2 == 0 else cha[5]
            elif y % 2 == 0:
                col = yel[4] if (x + y) % 3 != 0 else yel[5]
            else:
                col = cha[6] if (x * 3 + y) % 4 != 0 else yel[3]
            c.px(x, y, col)

    # Short soft straw fringe wisps along left (x=1) & right (x=21) ends (y=4..11)
    for y in range(4, 12):
        if y % 2 == 0:
            c.px(1, y, yel[4])
            c.px(21, y, cha[5])
        else:
            c.px(1, y, cha[5])
            c.px(21, y, yel[3])

    # --- 2) Pair of Neatly Removed Cedar Geta Wooden Sandals Beside Mat (x=23..30, y=4..13) ---
    # Left & right sandal arranged side-by-side pointing toward tavern doorway (upward)
    for idx, gx in enumerate((23, 27)):
        gy = 4 + idx  # slight natural 1px stagger so the pair looks organic & lived-in!
        # Subtle low floor contact shadow around wooden teeth
        c.rect(gx, gy + 1, gx + 3, gy + 7, asp[0])
        # Rectangular pale-cedar geta platform (3px wide x 7px long: gx..gx+2, gy..gy+6)
        c.rect(gx, gy, gx + 2, gy + 6, ced[5])
        c.vline(gx, gy, gy + 5, cha[7])      # sunlit left cedar grain
        c.hline(gx, gx + 2, gy + 6, dwd[2])  # low front/back wooden ha tooth edge
        c.hline(gx, gx + 2, gy + 2, cha[5])  # subtle wood grain line
        c.hline(gx, gx + 2, gy + 4, cha[5])
        # Iconic V-shaped crimson hanao fabric thong straps!
        c.px(gx + 1, gy + 1, red[4])         # front toe knot (maetsubo)
        c.px(gx, gy + 3, red[3])             # left strap wing
        c.px(gx + 2, gy + 3, red[3])         # right strap wing
        c.px(gx, gy + 4, red[2])
        c.px(gx + 2, gy + 4, red[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-izk-cnt", 4, 2, "Class A", make_izk_cnt),
    ("se-w02-izk-keg", 3, 3, "Class A", make_izk_keg),
    ("se-w02-izk-gril", 3, 2, "Class A", make_izk_gril),
    ("se-w02-izk-tbl", 3, 2, "Class A", make_izk_tbl),
    ("se-w02-izk-menu", 3, 2, "Class A", make_izk_menu),
    ("se-w02-izk-sugi", 2, 3, "Class A", make_izk_sugi),
    ("se-w02-izk-vat", 3, 3, "Class A", make_izk_vat),
    ("se-w02-izk-jar", 3, 3, "Class A", make_izk_jar),
    ("se-w02-izk-scrn", 3, 2, "Class A", make_izk_scrn),
    ("se-w02-izk-mat", 2, 1, "Class C (decal)", make_izk_mat),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b02 Izakaya, Tavern & Sake Brewery (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
