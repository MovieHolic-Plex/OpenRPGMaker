#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for FM03 batch fm03_b05.

World: farm_valley (16-bit cozy countryside / Stardew Valley & Harvest Moon vibe)
Wave: fm03_ranch_forest_mine_harbor / Batch: fm03_b05
Title: 온천·시골 공중목욕탕·휴식 정자 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front vertical face,
             top-left warm key light, crisp material-tinted outlines, zero pillow shading;
             Class C decal lies flat and walkable on ground).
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas locked to RGBA palette tuples and binary alpha."""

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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Craft Primitives (3/4 Rocks, Steam, Wicker, Towels)
# ---------------------------------------------------------------------------

def draw_boulder_3d(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry_top: int,
    h_front: int,
    *,
    mossy: bool = False,
    seed: int = 0,
) -> None:
    """Draw a faceted 3/4 natural river boulder with distinct top plane & front face."""
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    mos = R["moss"]

    x0, x1 = cx - rx, cx + rx
    y_top = cy - ry_top
    y_bot = cy + h_front

    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx + 0.35, 1.0)
            if y <= cy:
                ny = (y - cy) / max(ry_top + 0.35, 1.0)
            else:
                ny = (y - cy) / max(h_front + 0.35, 1.0)
            # Subtle angular facet perturbation so rock isn't a smooth oval
            wob = 0.06 * math.sin((x * 1.7 + seed * 2.3)) + 0.05 * math.cos((y * 1.9 - seed))
            d2 = nx * nx + ny * ny + wob
            if d2 > 1.0:
                continue

            is_edge = d2 > 0.74 or x == x0 or x == x1 or y == y_top or y == y_bot
            if is_edge:
                if y == y_bot or nx > 0.45 or y > cy + h_front - 2:
                    col = stn[0]
                elif y <= cy and nx < 0.2:
                    col = stn[2]
                else:
                    col = stn[1]
            elif y <= cy:
                # Top rock plane lit from top-left
                light = -0.65 * nx - 0.55 * ny
                if light > 0.32:
                    col = stn[6] if ((x + y + seed) % 4 == 0) else stn[5]
                elif light > -0.05:
                    col = ibu[5] if ((x * 3 + y) % 5 == 0) else stn[4]
                else:
                    col = stn[3]
            else:
                # Vertical front rock elevation
                if y == cy + 1 and nx < 0.25:
                    col = stn[4]  # crisp top-front ridge
                elif nx < -0.15 and y < y_bot - 1:
                    col = stn[3]
                elif nx < 0.35 and y < y_bot - 1:
                    col = flg[2] if ((x + y) % 3 == 0) else stn[2]
                else:
                    col = stn[1]
            c.px(x, y, col)

    # Optional natural velvet moss cushion draped over boulder crown
    if mossy:
        for y in range(y_top + 1, cy + 2):
            for x in range(x0 + 1, x1):
                if c.get_a(x, y) != 255:
                    continue
                nx = (x - (cx - 1)) / max(rx * 0.85, 1.0)
                ny = (y - (cy - 1)) / max(ry_top * 0.9 + 0.5, 1.0)
                if nx * nx + ny * ny <= 0.72 + 0.15 * math.sin(x * 1.3 + seed):
                    if y == y_top + 1 or (nx < -0.15 and y < cy):
                        mcol = mos[4] if ((x + y) % 2 == 0) else mos[5]
                    elif y >= cy:
                        mcol = mos[1]
                    else:
                        mcol = mos[3] if ((x * 2 + y) % 3 != 0) else mos[2]
                    c.px(x, y, mcol)


def draw_steam_wisp(c: Canvas, x: int, y_bottom: int, height: int = 7, phase: int = 0) -> None:
    """Draw a delicate binary-alpha S-curve rising steam wisp."""
    wht = R["white"]
    cwh = R["coolwhite"]
    for dy in range(height):
        yy = y_bottom - dy
        shift = int(round(math.sin((dy * 0.85) + phase * 1.4) * 1.2))
        xx = x + shift
        if dy == 0 or dy == height - 1:
            c.px(xx, yy, cwh[4])
        elif dy % 2 == 1:
            c.px(xx, yy, wht[6])
            if dy in (2, 3):
                c.px(xx + 1, yy, cwh[5])
        else:
            c.px(xx, yy, cwh[5])


# ---------------------------------------------------------------------------
# 1. fm-w03-spa-bath.png — 64x48 (4x3, Class A)
# 노천 자연석 따뜻한 온천 욕조: Mossy boulder-rimmed steaming turquoise hot spring basin with bamboo water spout.
# ---------------------------------------------------------------------------
def make_spa_bath() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    pav = R["pavement"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    strw = R["straw"]
    mid = R["midori"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]

    # Ground contact shadow beneath the whole rocky basin
    c.ellipse(32, 29, 28.5, 16.5, pav[0])
    c.ellipse(32, 27, 27.5, 15.5, stn[1])

    # Steaming turquoise mineral water basin fill (cx=32, cy=25)
    for y in range(11, 39):
        for x in range(8, 56):
            dx = (x - 32.0) / 23.0
            dy = (y - 24.5) / 12.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Submerged stone shelf shadow under back/left boulders, glowing turquoise center
                if y <= 15 or (dx < -0.62 and y < 25):
                    col = tel[1] if ((x + y) % 3 != 0) else gls[2]
                elif d2 > 0.78:
                    col = tel[2] if y < 30 else gls[3]
                elif d2 > 0.36:
                    col = tel[3] if ((x + y * 2) % 5 != 0) else gls[4]
                else:
                    col = tel[4] if ((x + y) % 4 != 0) else gls[5]
                c.px(x, y, col)

    # Back & side ring of boulders (drawn back-to-front so 3/4 overlap is physically true!)
    back_boulders = [
        (25, 10, 6, 4, 4, True, 1),
        (34, 9, 6, 4, 4, False, 2),
        (43, 11, 6, 4, 4, True, 3),
        (16, 12, 7, 5, 5, True, 4),   # Hero spout anchor boulder
        (50, 15, 6, 4, 4, False, 5),
        (9, 17, 6, 4, 5, True, 6),
        (55, 20, 5, 4, 5, True, 7),
        (7, 23, 5, 4, 5, False, 8),
        (56, 26, 5, 4, 5, False, 9),
    ]
    for bx, by, rx, ryt, hf, mos_flag, sd in back_boulders:
        draw_boulder_3d(c, bx, by, rx, ryt, hf, mossy=mos_flag, seed=sd)

    # Wet dark waterline rim along inner base of back boulders
    for x in range(12, 52):
        for y in range(13, 18):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x]) == stn[0]:
                if y + 1 < 48 and tuple(c.buf[y + 1, x]) in (tel[1], tel[2], gls[2]):
                    c.px(x, y + 1, tel[0])

    # Carved bamboo water spout (kakehi) on top-left mossy boulders (x=9..23, y=4..15)
    # Crossed bamboo support cradle + dark hemp knot
    c.line(13, 13, 17, 5, cha[3])
    c.line(14, 13, 18, 5, strw[3])
    c.line(19, 13, 15, 5, cha[2])
    c.rect(15, 7, 17, 9, dkw[1])  # dark hemp binding

    # Angled bamboo water pipe feeding from top-left spring
    for i in range(14):
        px = 9 + i
        py = 5 + (i // 2)
        c.px(px, py - 1, dkw[2])       # upper warm outline
        c.px(px, py, mid[6] if i % 5 != 3 else strw[4])      # sunlit bamboo top
        c.px(px, py + 1, mid[4] if i % 5 != 3 else cha[4])   # bamboo cylinder mid
        c.px(px, py + 2, mid[2])       # cylinder underside shadow
    # Beveled hollow bamboo spout mouth at (22..24, 11..13)
    c.px(23, 11, strw[5])
    c.px(23, 12, cha[6])
    c.px(24, 12, strw[4])

    # Pouring hot-spring turquoise water stream + frothy splash rings in pool
    for wy in range(13, 21):
        c.px(23, wy, cwh[5] if wy % 2 == 0 else tel[5])
        c.px(24, wy, wht[6] if wy % 2 == 1 else gls[5])
        if wy >= 15:
            c.px(22, wy, tel[4])
    # Concentric frothy splash & ripple ellipses around (23, 21)
    c.hline(20, 27, 21, wht[6])
    c.hline(21, 26, 20, cwh[5])
    c.hline(19, 28, 22, tel[5])
    c.px(18, 21, tel[5])
    c.px(29, 21, tel[5])
    # Outer ripple arcs across turquoise water
    c.hline(17, 21, 24, gls[6])
    c.hline(26, 31, 24, tel[5])
    c.hline(33, 41, 21, tel[5])
    c.hline(36, 44, 25, gls[6])
    c.hline(25, 34, 28, tel[5])
    c.hline(16, 22, 28, gls[5])

    # Charming floating hinoki cypress tray with two golden yuzu citrus on right side of pool (x=41..47, y=27..30)
    c.rect(41, 28, 47, 30, cha[5])
    c.hline(41, 47, 27, cha[7])
    c.hline(41, 47, 30, cha[2])
    c.rect(42, 27, 43, 28, yel[5])
    c.px(43, 28, org[4])
    c.rect(45, 28, 46, 29, yel[4])
    c.px(45, 27, yel[5])

    # Rising steam wisps curling gently over the hot water
    draw_steam_wisp(c, 31, 23, height=8, phase=0)
    draw_steam_wisp(c, 40, 20, height=8, phase=2)
    draw_steam_wisp(c, 19, 27, height=6, phase=1)

    # Foreground boulder wall (y=28..45) — clearly overlaps front water edge with bold 3/4 rock height!
    front_boulders = [
        (9, 29, 6, 4, 6, True, 10),
        (54, 31, 6, 4, 6, True, 11),
        (16, 34, 6, 4, 6, False, 12),
        (47, 35, 6, 4, 6, True, 13),
        (24, 37, 6, 4, 6, True, 14),
        (39, 37, 6, 4, 6, False, 15),
        (32, 38, 6, 4, 6, True, 16),
    ]
    for bx, by, rx, ryt, hf, mos_flag, sd in front_boulders:
        draw_boulder_3d(c, bx, by, rx, ryt, hf, mossy=mos_flag, seed=sd)

    return c


# ---------------------------------------------------------------------------
# 2. fm-w03-spa-spout.png — 32x32 (2x2, Class A)
# 온천 대나무 물받이·나무 통: Carved bamboo hot-spring water spout pouring clear steam into a cedar wash bucket.
# ---------------------------------------------------------------------------
def make_spa_spout() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    mid = R["midori"]
    strw = R["straw"]
    cha = R["cha"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # 3/4 Wet mossy flagstone base plinth (x=3..28, y=20..29)
    c.rect(4, 29, 28, 30, stn[0])  # contact shadow
    # Plinth top plane (y=20..25)
    for y in range(20, 26):
        indent = 2 if y == 20 else (1 if y == 21 else 0)
        for x in range(3 + indent, 28 - indent + 1):
            if x == 3 + indent or y == 20:
                col = flg[4]
            elif x == 28 - indent:
                col = flg[1]
            else:
                col = flg[3] if ((x + y) % 4 != 0) else flg[2]
            c.px(x, y, col)
    # Plinth front vertical thickness (y=26..28)
    for y in range(26, 29):
        for x in range(3, 29):
            if y == 28 or x in (3, 28):
                c.px(x, y, stn[0])
            elif y == 26:
                c.px(x, y, flg[2] if x < 20 else flg[1])
            else:
                c.px(x, y, stn[1])
    # Moss patch on left corner of stone slab
    for mx, my, mc in [
        (4, 21, mos[4]), (5, 21, mos[5]), (6, 21, mos[3]),
        (4, 22, mos[3]), (5, 22, mos[4]), (6, 22, mos[2]), (7, 22, mos[3]),
        (4, 25, mos[2]), (5, 25, mos[3]), (4, 26, mos[1]), (5, 26, mos[2]),
    ]:
        c.px(mx, my, mc)

    # Vertical standing bamboo water post on back-left (x=6..10, y=3..23)
    c.ellipse(8, 23, 3.0, 1.4, stn[1])
    for y in range(4, 24):
        c.px(6, y, mid[2])
        if y in (9, 16):
            # Bamboo node rings
            c.px(7, y, strw[4])
            c.px(8, y, strw[3])
            c.px(9, y, mid[3])
        else:
            c.px(7, y, mid[6])
            c.px(8, y, mid[5])
            c.px(9, y, mid[3])
        c.px(10, y, mid[1])
    # Top 3/4 bevel cap of vertical bamboo post (y=3..4)
    c.hline(7, 9, 3, strw[5])
    c.px(8, 4, cha[4])  # hollow core hint

    # Diagonal carved bamboo spout arm jutting out (x=8..19, y=7..13)
    for i in range(11):
        px = 8 + i
        py = 8 + (i // 3)
        c.px(px, py - 1, mid[2])
        c.px(px, py, mid[6] if i != 5 else strw[4])
        c.px(px, py + 1, mid[4] if i != 5 else strw[3])
        c.px(px, py + 2, mid[1])
    # Neat dark hemp twine knot lashing spout to post (x=7..10, y=7..10)
    c.rect(7, 7, 10, 10, dkw[1])
    c.px(8, 8, dkw[3])
    c.px(9, 9, dkw[3])
    c.px(7, 9, dkw[0])
    c.px(10, 8, dkw[0])

    # Hollow beveled bamboo spout mouth at (18..20, 11..13)
    c.px(19, 11, strw[5])
    c.px(19, 12, cha[6])
    c.px(20, 12, strw[4])

    # Round 3/4 cedar wash bucket (oke tub) resting on stone plinth (cx=19, top_y=18, bot_y=27)
    # Draw bucket back rim & water surface first, then front staves
    for y in range(19, 28):
        half_w = 7 if y <= 22 else 6
        x0, x1 = 19 - half_w, 19 + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                col = dkw[1]
            elif y in (21, 25):
                # Dark iron/copper barrel hoops around cedar staves
                if x < 17:
                    col = stl[3]
                elif x < 22:
                    col = stl[2]
                else:
                    col = stl[1]
            else:
                # Vertical cedar wood staves with crisp stave joint seams
                if x in (15, 19, 23):
                    col = cha[3]
                elif x < 16:
                    col = cha[6]
                elif x < 20:
                    col = cha[5]
                elif x < 23:
                    col = ced[3]
                else:
                    col = cha[2]
            c.px(x, y, col)

    # Bucket 3/4 elliptical wooden top rim + brimming turquoise hot water (cx=19, cy=18, rx=7, ry=2.6)
    c.ellipse(19, 18, 7.2, 2.8, dkw[2])
    c.ellipse(19, 18, 6.4, 2.2, cha[7])
    c.ellipse(19, 18, 5.3, 1.6, tel[3])
    c.hline(15, 22, 18, tel[4])
    c.hline(16, 21, 19, gls[5])

    # Pouring hot water stream from bamboo mouth (19, 13) splashing into bucket center (19, 18)
    for wy in range(13, 19):
        c.px(19, wy, wht[6] if wy % 2 == 0 else tel[5])
        c.px(20, wy, cwh[5] if wy % 2 == 1 else gls[5])
    # Frothy splash crown in bucket water
    c.hline(17, 21, 18, wht[6])
    c.px(16, 18, tel[5])
    c.px(22, 18, cwh[5])

    # Soft rising steam wisps above bucket & spout
    draw_steam_wisp(c, 24, 15, height=8, phase=0)
    draw_steam_wisp(c, 15, 14, height=6, phase=2)

    return c


# ---------------------------------------------------------------------------
# 3. fm-w03-spa-screen.png — 48x32 (3x2, Class A)
# 노천 온천 대나무 발 가림막 울타리: Tied natural bamboo privacy fence bound with neat dark hemp knots.
# ---------------------------------------------------------------------------
def make_spa_screen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    strw = R["straw"]
    yel = R["yellow"]
    mid = R["midori"]
    cha = R["cha"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    wod = R["wood"]

    # Ground contact shadow strip under fence
    c.rect(3, 28, 44, 29, stn[0])

    # Left & right carved foundation stones (tsuka-ishi) at x=3..8 and x=39..44, y=24..29
    for sx0 in (3, 39):
        # Top face of foundation stone
        c.rect(sx0, 24, sx0 + 5, 25, stn[4])
        c.hline(sx0 + 1, sx0 + 4, 24, stn[5])
        # Front face of foundation stone
        c.rect(sx0, 26, sx0 + 5, 28, stn[2])
        c.vline(sx0 + 5, 25, 28, stn[1])
        c.box_outline(sx0, 24, sx0 + 5, 29, stn[0])

    # Two sturdy 3/4 end timber/bamboo posts (x=4..7 and x=40..43, y=3..26)
    for px0 in (4, 40):
        # 3/4 square top post cap (y=3..5)
        c.rect(px0, 3, px0 + 3, 5, cha[7])
        c.hline(px0, px0 + 3, 3, dkw[2])
        c.vline(px0, 3, 5, dkw[2])
        c.vline(px0 + 3, 3, 5, dkw[2])
        c.hline(px0 + 1, px0 + 2, 4, yel[5])
        # Vertical post shaft (y=6..26)
        for y in range(6, 27):
            c.px(px0, y, dkw[1])
            c.px(px0 + 1, y, cha[5])
            c.px(px0 + 2, y, cha[4])
            c.px(px0 + 3, y, dkw[1])
        c.hline(px0, px0 + 3, 26, dkw[0])

    # Packed vertical natural bamboo culms across inner span (x=8..39, y=8..27)
    # Alternating 2px-wide culms of golden seasoned bamboo and fresh pale green bamboo
    for idx, bx in enumerate(range(8, 40, 2)):
        is_green = (idx % 3 == 1)
        node_y1 = 11 + ((idx * 3) % 5)
        node_y2 = 19 + ((idx * 2) % 5)
        for y in range(8, 28):
            if y == 27:
                c.px(bx, y, dkw[1])
                c.px(bx + 1, y, dkw[0])
                continue
            if y in (node_y1, node_y2):
                # Crisp horizontal bamboo node ring
                c.px(bx, y, cha[6] if not is_green else strw[4])
                c.px(bx + 1, y, cha[3] if not is_green else mid[3])
            else:
                if is_green:
                    lcol = mid[6] if y < 18 else mid[5]
                    rcol = mid[4] if y < 18 else mid[3]
                else:
                    lcol = yel[4] if (idx % 2 == 0) else strw[4]
                    rcol = strw[3] if (idx % 2 == 0) else cha[5]
                # Cast 1px shadow right below the top coping bamboo & cross-rails
                if y in (9, 15, 23):
                    lcol = mid[3] if is_green else strw[2]
                    rcol = mid[2] if is_green else cha[3]
                c.px(bx, y, lcol)
                c.px(bx + 1, y, rcol)

    # Wide 3/4 Top Coping Bamboo Rail (tamabuchi, x=6..41, y=5..8) — shows thick rounded top plane!
    c.hline(6, 41, 5, dkw[2])
    for x in range(6, 42):
        if x in (13, 21, 29, 36):
            # Node segments along top coping tube
            c.px(x, 6, cha[7])
            c.px(x, 7, cha[5])
            c.px(x, 8, dkw[2])
        else:
            c.px(x, 6, yel[5] if x % 2 == 0 else strw[5])  # bright sunlit top crown
            c.px(x, 7, strw[4])                             # front curve
            c.px(x, 8, cha[3])                              # bottom lip outline
    # Heavy end hemp bindings on top coping rail
    for kx in (8, 9, 23, 24, 38, 39):
        c.vline(kx, 5, 8, dkw[0] if kx % 2 == 0 else dkw[2])

    # Two horizontal split-bamboo cross-rails (osae-dake) at y=13..14 and y=21..22
    for ry in (13, 21):
        for x in range(7, 41):
            c.px(x, ry, yel[4] if (x % 8 != 0) else cha[6])
            c.px(x, ry + 1, cha[4] if (x % 8 != 0) else cha[3])
        # Crisp dark hemp X-knots every 6px (otoko-musubi)
        for kx in (10, 16, 22, 28, 34, 37):
            c.px(kx, ry, dkw[0])
            c.px(kx + 1, ry + 1, dkw[0])
            c.px(kx + 1, ry, dkw[2])
            c.px(kx, ry + 1, dkw[2])
            c.px(kx, ry + 2, dkw[1])  # tiny hanging hemp tassel

    # Small mossy garden rocks at front-left base (x=9..16, y=25..29) for warm organic grounding
    draw_boulder_3d(c, 12, 27, 3, 2, 2, mossy=True, seed=3)
    c.px(16, 28, mos[3])
    c.px(17, 28, mos[4])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w03-spa-bench.png — 48x32 (3x2, Class A)
# 온천 탈의실 편백나무 휴식 벤치: Warm pale cypress-wood bathhouse bench laid with folded white towels and basket.
# ---------------------------------------------------------------------------
def make_spa_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    dkw = R["darkwood"]
    wod = R["wood"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    pnk = R["pink"]
    crm = R["cream"]

    # Soft floor contact shadow beneath bench
    c.rect(5, 27, 42, 29, ced[0])
    c.hline(7, 40, 26, wod[1])

    # Recessed back legs (x=9..11 and x=36..38, y=20..25)
    for lx in (9, 36):
        c.rect(lx, 20, lx + 2, 25, dkw[1])
        c.vline(lx + 1, 20, 24, cha[3])

    # Low horizontal timber stretcher rail connecting legs (x=8..39, y=24..25)
    c.hline(8, 39, 24, cha[4])
    c.hline(8, 39, 25, dkw[2])

    # Foreground front legs (x=6..9 and x=38..41, y=20..29)
    for lx in (6, 38):
        for y in range(20, 30):
            c.px(lx, y, dkw[2])
            c.px(lx + 1, y, cha[6] if y < 27 else cha[5])
            c.px(lx + 2, y, cha[4])
            c.px(lx + 3, y, dkw[1])
        c.hline(lx, lx + 3, 29, dkw[0])

    # 3/4 Slatted Pale Cypress (Hinoki) Seat Top Plane (x=3..44, y=9..18 — 10px visible top depth!)
    c.box_outline(3, 9, 44, 18, dkw[2])
    # 3 crisp slatted cypress planks on top plane: y=10..11, y=13..14, y=16..17, separated by slat grooves y=12, 15
    for y in range(10, 18):
        for x in range(4, 44):
            if y in (12, 15):
                # Slat gap groove
                col = cha[3] if (6 <= x <= 41) else cha[5]
            elif y == 10:
                col = yel[5] if x < 36 else cha[7]  # sunlit top-back edge
            elif x == 4:
                col = yel[5]
            elif x == 43:
                col = cha[5]
            else:
                # Warm pale hinoki wood grain
                grain = (x * 3 + y * 5) % 11
                if grain == 0:
                    col = ced[5]
                elif grain == 4:
                    col = org[5]
                else:
                    col = cha[7] if y < 15 else cha[6]
            c.px(x, y, col)
    # Dark wood mortise pegs near bench corners
    for px, py in [(6, 11), (6, 16), (41, 11), (41, 16)]:
        c.px(px, py, cha[4])

    # Bench front apron / vertical plank thickness (x=3..44, y=19..21)
    c.hline(3, 44, 19, cha[5])
    c.hline(3, 44, 20, cha[4])
    c.hline(3, 44, 21, dkw[2])
    c.vline(3, 19, 21, dkw[2])
    c.vline(44, 19, 21, dkw[1])

    # Prop 1 (Left, x=8..21, y=5..15): Double stack of crisp folded white onsen towels
    # Contact shadow on bench slats
    c.hline(9, 21, 16, cha[4])
    # Lower towel (y=11..15)
    c.rect(8, 11, 20, 15, cwh[3])
    c.hline(8, 20, 11, wht[5])
    c.hline(9, 19, 13, blu[3])  # classic blue bathhouse stripe on fold
    c.hline(8, 20, 15, cwh[1])
    # Upper folded towel (x=9..20, y=5..11) — 3/4 top face + front folded U-edge
    c.box_outline(9, 5, 20, 11, cwh[1])
    c.rect(10, 6, 19, 8, wht[6])     # crisp white top plane
    c.hline(11, 18, 7, blu[4])       # blue woven stripe across top towel
    c.px(10, 8, wht[5])
    c.rect(10, 9, 19, 10, cwh[4])    # front folded thickness
    c.hline(11, 18, 10, wht[5])

    # Prop 2 (Right, x=26..40, y=5..16): Woven wicker changing basket holding rolled towels
    c.hline(27, 40, 16, cha[4])  # basket shadow on bench
    # Basket front woven wall (x=26..39, y=10..15)
    for y in range(10, 16):
        for x in range(26, 40):
            if x in (26, 39) or y == 15:
                c.px(x, y, dkw[2])
            elif y == 10:
                c.px(x, y, cha[7] if x < 36 else cha[6])
            else:
                # Basket weave checkerboard
                wv = (x + y) % 2
                if x < 33:
                    c.px(x, y, cha[6] if wv == 0 else cha[4])
                else:
                    c.px(x, y, cha[5] if wv == 0 else cha[3])
    # Basket 3/4 open top rim & interior (x=26..39, y=6..10)
    c.box_outline(26, 6, 39, 10, dkw[2])
    c.rect(27, 7, 38, 9, dkw[3])  # recessed basket interior
    c.hline(27, 38, 10, cha[7])   # front basket braided rim
    # Rolled coral-pink & cream towels tucked neatly inside basket (x=28..37, y=5..9)
    c.rect(28, 5, 32, 8, pnk[4])
    c.hline(29, 31, 5, pnk[5])
    c.px(30, 7, pnk[2])  # spiral towel roll center
    c.rect(33, 5, 37, 8, crm[5])
    c.hline(34, 36, 5, wht[6])
    c.px(35, 7, crm[2])  # spiral towel roll center

    return c


# ---------------------------------------------------------------------------
# 5. fm-w03-spa-basket.png — 48x48 (3x3, Class A)
# 온천 탈의 바구니·수건 원목 선반: Cubby-hole wooden changing shelf holding woven wicker clothes baskets and towels.
# ---------------------------------------------------------------------------
def make_spa_basket() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    dkw = R["darkwood"]
    wod = R["wood"]
    strw = R["straw"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    mid = R["midori"]
    pnk = R["pink"]

    # Ground contact shadow
    c.rect(4, 44, 44, 46, dkw[0])

    # 3/4 Top Plane of Cypress Cubby Cabinet (x=4..43, y=6..13 — 8px deep sunlit top surface!)
    for y in range(6, 14):
        indent = (13 - y) // 3  # slight 3/4 orthographic side edge clean-up (indent 0..2? keep straight front-facing 3/4 block!)
        # True orthographic 3/4 RPG cabinet uses crisp rectangular top plane x=4..43, y=6..13!
        for x in range(4, 44):
            if y == 6 or x == 4 or x == 43:
                col = dkw[2]
            elif y == 7:
                col = yel[5]
            elif y == 13:
                col = cha[7]  # bright front bevel ridge
            elif y == 10:
                col = cha[5]  # plank seam across cabinet top
            else:
                col = cha[6] if ((x + y) % 7 != 0) else ced[5]
            c.px(x, y, col)

    # Props resting on top of the cabinet roof (y=2..11):
    # Left top: spare woven wicker basket (x=7..19, y=3..11)
    c.hline(8, 19, 11, cha[4])
    for y in range(5, 11):
        for x in range(7, 19):
            if x in (7, 18) or y == 10:
                c.px(x, y, dkw[2])
            else:
                c.px(x, y, cha[6] if ((x + y) % 2 == 0) else cha[4])
    c.rect(7, 3, 18, 5, cha[7])
    c.box_outline(7, 3, 18, 5, dkw[2])
    c.rect(8, 4, 17, 4, dkw[3])
    # Right top: neatly folded guest towel stack (x=27..39, y=3..11)
    c.hline(28, 39, 11, cha[4])
    c.rect(27, 7, 39, 10, cwh[4])
    c.box_outline(27, 7, 39, 10, cwh[1])
    c.hline(28, 38, 8, wht[6])
    c.rect(28, 3, 38, 7, wht[6])
    c.box_outline(28, 3, 38, 7, cwh[1])
    c.hline(29, 37, 5, blu[4])

    # Cabinet Front Elevation Body (x=4..43, y=14..43)
    c.rect(4, 14, 43, 42, cha[5])
    c.box_outline(4, 14, 43, 42, dkw[1])
    # Highlighted left stile & horizontal shelf edges
    c.vline(5, 14, 41, cha[6])
    c.vline(42, 14, 41, cha[3])
    c.hline(5, 42, 14, cha[6])
    c.hline(5, 42, 27, cha[6])
    c.hline(5, 42, 28, cha[4])
    c.hline(5, 42, 40, cha[5])
    c.hline(5, 42, 41, cha[3])
    # Vertical partition dividers at x=17..18 and x=30..31
    for vx in (17, 30):
        c.vline(vx, 15, 40, cha[6])
        c.vline(vx + 1, 15, 40, cha[3])

    # Cabinet corner feet (y=42..45) with recessed under-cabinet shadow
    c.rect(8, 42, 39, 44, dkw[0])
    for fx in (4, 39):
        c.rect(fx, 42, fx + 4, 45, cha[4])
        c.vline(fx + 1, 42, 44, cha[5])
        c.box_outline(fx, 42, fx + 4, 45, dkw[1])

    # 6 Recessed Cubby Holes: cols=[(6,16), (19,29), (32,41)], rows=[(16,26), (29,39)]
    cubby_cols = [(6, 16), (19, 29), (32, 41)]
    cubby_rows = [(16, 26), (29, 39)]

    def draw_cubby_recess(cx0: int, cy0: int, cx1: int, cy1: int) -> None:
        c.rect(cx0, cy0, cx1, cy1, dkw[2])
        c.hline(cx0, cx1, cy0, dkw[0])      # deep top overhang shadow
        c.hline(cx0, cx1, cy0 + 1, dkw[1])
        c.vline(cx0, cy0, cy1, dkw[1])      # left inner wall shadow
        c.hline(cx0, cx1, cy1, cha[3])      # cubby floor rim

    def draw_wicker_basket_in_cubby(cx0: int, cy0: int, cx1: int, cy1: int, cloth_col: list[RGBA] | None) -> None:
        draw_cubby_recess(cx0, cy0, cx1, cy1)
        bx0, bx1 = cx0 + 1, cx1 - 1
        by0, by1 = cy0 + 3, cy1
        # Optional folded yukata/shirt peeking above basket rim
        if cloth_col is not None:
            c.rect(bx0 + 1, by0 - 2, bx1 - 1, by0, cloth_col[4])
            c.hline(bx0 + 2, bx1 - 2, by0 - 2, cloth_col[5])
        # Woven basket front face
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                if y == by0:
                    c.px(x, y, strw[5] if x < (bx0 + bx1) // 2 + 2 else strw[4])
                elif x == bx0 or x == bx1 or y == by1:
                    c.px(x, y, dkw[2])
                else:
                    c.px(x, y, cha[6] if ((x + y) % 2 == 0) else cha[3])
        # Dark oval finger-pull handle slot in center of wicker basket
        mid_x = (bx0 + bx1) // 2
        c.hline(mid_x - 1, mid_x + 1, by0 + 2, dkw[1])

    def draw_towel_stack_in_cubby(cx0: int, cy0: int, cx1: int, cy1: int, accent: RGBA) -> None:
        draw_cubby_recess(cx0, cy0, cx1, cy1)
        tx0, tx1 = cx0 + 1, cx1 - 1
        # Bottom folded towel
        c.rect(tx0, cy1 - 3, tx1, cy1, cwh[3])
        c.hline(tx0, tx1, cy1 - 3, wht[6])
        c.hline(tx0 + 1, tx1 - 1, cy1 - 2, accent)
        c.hline(tx0, tx1, cy1, cwh[1])
        # Top folded towel
        c.rect(tx0, cy1 - 7, tx1, cy1 - 4, crm[5])
        c.hline(tx0, tx1, cy1 - 7, wht[6])
        c.hline(tx0 + 1, tx1 - 1, cy1 - 5, accent)
        c.hline(tx0, tx1, cy1 - 4, crm[2])

    # Populate all 6 cubbies with authentic bathhouse variety
    draw_wicker_basket_in_cubby(*cubby_cols[0][:1], cubby_rows[0][0], cubby_cols[0][1], cubby_rows[0][1], blu)
    draw_wicker_basket_in_cubby(cubby_cols[1][0], cubby_rows[0][0], cubby_cols[1][1], cubby_rows[0][1], None)
    draw_towel_stack_in_cubby(cubby_cols[2][0], cubby_rows[0][0], cubby_cols[2][1], cubby_rows[0][1], blu[3])

    draw_towel_stack_in_cubby(cubby_cols[0][0], cubby_rows[1][0], cubby_cols[0][1], cubby_rows[1][1], pnk[3])
    draw_wicker_basket_in_cubby(cubby_cols[1][0], cubby_rows[1][0], cubby_cols[1][1], cubby_rows[1][1], mid)
    draw_wicker_basket_in_cubby(cubby_cols[2][0], cubby_rows[1][0], cubby_cols[2][1], cubby_rows[1][1], None)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w03-spa-milk.png — 32x48 (2x3, Class A)
# 온천 후 차가운 병우유 냉장 자판기: Retro cream-and-blue wooden-trimmed bathhouse milk cooler stocked with glass bottles.
# ---------------------------------------------------------------------------
def make_spa_milk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    crm = R["cream"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    stl = R["steel"]
    cha = R["cha"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow & 4 dark rubber leveling feet (y=44..46)
    c.rect(5, 45, 27, 46, nav[0])
    for fx in (6, 23):
        c.rect(fx, 43, fx + 2, 45, stl[1])

    # 3/4 Top Roof Plane of Retro Milk Cooler (x=4..27, y=5..11)
    c.box_outline(4, 5, 27, 11, nav[1])
    for y in range(6, 11):
        for x in range(5, 27):
            if y == 6 or x == 5:
                c.px(x, y, wht[6])
            elif y == 10:
                c.px(x, y, blu[4])  # retro cobalt blue upper trim band
            else:
                c.px(x, y, crm[6] if x < 21 else crm[5])

    # Vintage Wooden-Framed Milk Sign Crest on Top (x=7..24, y=2..7)
    c.rect(7, 2, 24, 7, blu[3])
    c.box_outline(7, 2, 24, 7, dkw[2])
    c.hline(8, 23, 3, cha[6])  # warm wood top trim strip
    # Tiny white milk bottle & retro cream bars on sign plaque
    c.rect(10, 4, 11, 6, wht[6])
    c.px(10, 3, red[3])
    c.hline(14, 21, 4, wht[6])
    c.hline(14, 19, 6, crm[5])

    # Main Cooler Body — Warm Wooden Side Pillars + Cream Enamel Frame (x=4..27, y=11..43)
    c.rect(4, 11, 27, 43, crm[5])
    c.box_outline(4, 11, 27, 43, dkw[1])
    # Warm wooden trim rails along left & right cabinet corners (x=5..6 and x=25..26, y=12..34)
    for y in range(12, 35):
        c.px(5, y, cha[6])
        c.px(6, y, cha[4])
        c.px(25, y, cha[5])
        c.px(26, y, cha[3])

    # Chilled Glass Showcase Door Bezel (x=7..24, y=12..34)
    c.box_outline(7, 12, 24, 34, crm[2])
    c.box_outline(8, 13, 23, 33, stl[3])
    # Dark chilled glass interior (x=9..22, y=14..32)
    for y in range(14, 33):
        for x in range(9, 23):
            c.px(x, y, gls[1] if x > 18 else gls[2])

    # 3 Chrome Wire Shelves inside Showcase (y=19, y=25, y=31)
    for sy in (19, 25, 31):
        c.hline(9, 22, sy, stl[5])

    # Helper to draw tiny 3px-wide glass milk bottles with colored foil caps!
    def draw_milk_bottle(bx: int, by_bot: int, milk_body: RGBA, milk_hi: RGBA, cap_col: RGBA) -> None:
        # Bottle body (3x3 at by_bot-2 .. by_bot)
        c.rect(bx, by_bot - 2, bx + 1, by_bot, milk_body)
        c.vline(bx, by_bot - 2, by_bot, milk_hi)
        # Narrow bottle neck + foil cap (by_bot-4 .. by_bot-3)
        c.px(bx, by_bot - 3, gls[5])
        c.px(bx + 1, by_bot - 3, milk_body)
        c.hline(bx, bx + 1, by_bot - 4, cap_col)

    # Shelf 1 (top, y_bot=18): 4 fresh cold white whole milk bottles (blue foil caps)
    for bx in (10, 13, 16, 19):
        draw_milk_bottle(bx, 18, cwh[4], wht[6], blu[4])

    # Shelf 2 (mid, y_bot=24): 2 coffee milk (brown) + 2 fruit/banana milk (golden yellow)
    for bx in (10, 13):
        draw_milk_bottle(bx, 24, cha[5], cha[7], org[3])
    for bx in (16, 19):
        draw_milk_bottle(bx, 24, yel[4], yel[5], blu[3])

    # Shelf 3 (bottom, y_bot=30): 2 strawberry milk (pink) + 2 fresh white milk (red caps)
    for bx in (10, 13):
        draw_milk_bottle(bx, 30, pnk[4], pnk[5], red[3])
    for bx in (16, 19):
        draw_milk_bottle(bx, 30, cwh[4], wht[6], red[4])

    # Crisp diagonal glass reflection glint across front glass door + vertical chrome handle
    c.line(10, 16, 14, 14, gls[6])
    c.line(11, 22, 17, 16, gls[5])
    c.px(12, 21, wht[6])
    # Chrome door handle on right bezel (x=23..24, y=20..26)
    c.vline(23, 20, 26, stl[6])
    c.px(24, 20, stl[3])
    c.px(24, 26, stl[3])

    # Retro Lower Two-Tone Cobalt Blue & Cream Compressor Base (x=5..26, y=35..42)
    c.rect(5, 35, 26, 37, blu[3])
    c.hline(5, 26, 35, blu[5])
    c.hline(5, 26, 37, nav[2])
    # Cream enamel lower louver panel (y=38..42) with dark cooling vent slots & dispense coin/temp badge
    c.rect(5, 38, 26, 42, crm[4])
    for vy in (39, 41):
        c.hline(7, 17, vy, stl[1])
    # Tiny glowing green/blue "COLD" indicator lamp on right (x=21..23, y=39..40)
    c.rect(21, 39, 23, 40, gls[5])
    c.px(21, 39, wht[6])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w03-spa-lantern.png — 32x48 (2x3, Class A)
# 온천 정원 이끼 낀 석등롱: Carved mossy granite garden stone lantern glowing softly warm amber inside.
# ---------------------------------------------------------------------------
def make_spa_lantern() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]

    # Ground contact shadow beneath wide stone pedestal (y=44..46)
    c.ellipse(16, 44, 11.5, 2.5, stn[0])

    # 1. Stepped Mossy Granite Base Plinth / Pedestal (Kiso, x=6..25, y=38..44)
    # Top plane of base plinth (y=38..41)
    for y in range(38, 42):
        indent = 2 if y == 38 else (1 if y == 39 else 0)
        for x in range(6 + indent, 26 - indent):
            if x == 6 + indent or y == 38:
                col = stn[5]
            elif x >= 24 - indent:
                col = stn[2]
            else:
                col = stn[4] if ((x + y) % 3 != 0) else ibu[4]
            c.px(x, y, col)
    # Vertical front face of base plinth (y=42..44)
    for y in range(42, 45):
        for x in range(6, 26):
            if y == 44 or x in (6, 25):
                c.px(x, y, stn[0])
            elif y == 42:
                c.px(x, y, stn[3] if x < 18 else stn[2])
            else:
                c.px(x, y, stn[1])
    # Velvet moss patches on base plinth corners
    for mx, my, mc in [
        (7, 39, mos[4]), (8, 39, mos[5]), (9, 39, mos[3]), (7, 40, mos[3]), (8, 40, mos[4]),
        (7, 41, mos[2]), (8, 42, mos[2]), (22, 40, mos[3]), (23, 40, mos[2]), (24, 41, mos[1]),
    ]:
        c.px(mx, my, mc)

    # 2. Cylindrical Granite Column Shaft (Sao, x=11..20, y=29..39) with carved ring collar
    for y in range(29, 40):
        for x in range(11, 21):
            if x == 11 or x == 20 or y == 39:
                col = stn[0] if x == 20 else stn[1]
            elif y == 34:
                # Carved middle stone band (fushi)
                col = stn[5] if x < 16 else stn[3]
            elif y == 29 or y == 30:
                # Shadow cast under middle platform chudai
                col = stn[1]
            else:
                if x in (12, 13):
                    col = stn[5]
                elif x in (14, 15, 16):
                    col = stn[4]
                elif x in (17, 18):
                    col = stn[2]
                else:
                    col = stn[1]
            c.px(x, y, col)

    # 3. Middle Carved Platform Shelf (Chudai, x=7..24, y=26..29) — warmed on top by lantern glow!
    c.box_outline(8, 26, 23, 29, stn[0])
    for x in range(8, 24):
        # Top ledge receives warm amber bounce light near center!
        if 11 <= x <= 20:
            c.px(x, 26, cha[6] if 13 <= x <= 18 else cha[5])
        else:
            c.px(x, 26, stn[5] if x < 11 else stn[3])
        c.px(x, 27, stn[3] if x < 17 else stn[2])
        c.px(x, 28, stn[1])
    c.px(7, 27, stn[2])
    c.px(24, 27, stn[0])
    # Small moss tuft on left chudai ledge
    c.px(8, 26, mos[4])
    c.px(9, 26, mos[3])
    c.px(8, 27, mos[2])

    # 4. Glowing Firebox Chamber (Hibukuro, x=9..22, y=17..25)
    c.rect(9, 17, 22, 25, stn[2])
    c.box_outline(9, 17, 22, 25, stn[0])
    # Stone corner pillars of firebox (x=10..11 left, x=20..21 right)
    for y in range(18, 25):
        c.px(10, y, stn[4])
        c.px(11, y, cha[4])  # warm rim glow on inner stone jamb!
        c.px(20, y, cha[4])
        c.px(21, y, stn[1])
    # Warm amber-lit firebox window (x=12..19, y=18..24)
    for y in range(18, 25):
        for x in range(12, 20):
            dist = abs(x - 15.5) + abs(y - 21.5)
            if dist < 1.8:
                col = yel[5]  # bright warm flame heart
            elif dist < 3.2:
                col = aka[7]
            elif dist < 4.6:
                col = cha[6]
            else:
                col = org[3]
            c.px(x, y, col)
    # Delicate carved stone lattice cross-bar across top of firebox window (y=19)
    c.hline(12, 19, 19, cha[3])
    c.vline(15, 18, 20, cha[3])

    # 5. Wide Carved Pagoda Umbrella Roof (Kasa, x=4..27, y=7..17)
    for y in range(7, 18):
        # Flared pagoda slope from x=12..19 at y=7 out to x=4..27 at y=15..16
        t = (y - 7) / 8.0
        half_w = int(round(3.5 + t * 8.2))
        if y == 16:
            half_w = 11
        elif y == 17:
            half_w = 9
        x0 = 16 - half_w
        x1 = 15 + half_w
        for x in range(x0, x1 + 1):
            if y == 17:
                # Dark roof overhang soffit warmed slightly at center by firebox
                col = cha[2] if (12 <= x <= 19) else stn[0]
            elif y == 16 or x == x0 or x == x1:
                # Upturned eave tips at y=14..15
                if y in (14, 15) and (x == x0 or x == x1):
                    col = stn[5] if x == x0 else stn[3]
                else:
                    col = stn[0] if x > 18 or y == 16 else stn[1]
            else:
                # 3/4 Hexagonal roof facets: sunlit left facet, mid center facet, shaded right facet
                if x < 13:
                    col = stn[6] if y < 12 else stn[5]
                elif x <= 18:
                    col = stn[4] if ((x + y) % 4 != 0) else ibu[5]
                else:
                    col = stn[2] if y > 11 else stn[3]
            c.px(x, y, col)
    # Upturned pagoda eave horn accents at (3, 14) and (28, 14)
    c.px(4, 14, stn[6])
    c.px(3, 14, stn[4])
    c.px(3, 15, stn[1])
    c.px(27, 14, stn[3])
    c.px(28, 14, stn[2])
    c.px(28, 15, stn[0])

    # Lush velvet green moss draped over upper-left & mid roof slopes
    moss_pixels = [
        (11, 9, mos[5]), (12, 9, mos[4]), (13, 9, mos[3]),
        (9, 10, mos[5]), (10, 10, mos[4]), (11, 10, mos[4]), (12, 10, mos[3]),
        (8, 11, mos[4]), (9, 11, mos[5]), (10, 11, mos[3]), (11, 11, mos[2]),
        (7, 12, mos[4]), (8, 12, mos[3]), (9, 12, mos[2]),
        (6, 13, mos[3]), (7, 13, mos[2]),
        (18, 11, mos[3]), (19, 11, mos[4]), (20, 11, mos[2]),
        (19, 12, mos[3]), (20, 12, mos[2]), (21, 12, mos[1]),
        (21, 13, mos[2]), (22, 13, mos[1]),
    ]
    for mx, my, mc in moss_pixels:
        c.px(mx, my, mc)

    # 6. Lotus Jewel Finial (Hoju, x=13..18, y=2..7)
    c.hline(13, 18, 7, stn[1])
    c.hline(13, 18, 6, stn[4])
    c.rect(14, 3, 17, 5, stn[4])
    c.vline(14, 3, 5, stn[6])
    c.vline(17, 3, 5, stn[1])
    c.hline(15, 16, 2, stn[5])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w03-spa-foot.png — 64x32 (4x2, Class A)
# 마을 광장 편백나무 족욕 체험 탕: Warm timber-edged public footbath trough filled with clear steaming mineral water.
# ---------------------------------------------------------------------------
def make_spa_foot() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    dkw = R["darkwood"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    mid = R["midori"]
    strw = R["straw"]
    stn = R["stone"]

    # Ground contact shadow beneath footbath trough & stepping platform
    c.rect(3, 27, 60, 29, dkw[0])
    c.rect(14, 29, 49, 30, stn[0])

    # 1. Outer 3/4 Hinoki Timber Sitting Rim (Top Plane: x=3..60, y=5..22)
    c.rect(3, 5, 60, 22, cha[6])
    c.box_outline(3, 5, 60, 22, dkw[2])
    # Sunlit top-left edge bevels & plank grain on wide timber sitting rim
    c.hline(4, 59, 6, yel[5])
    c.vline(4, 6, 21, yel[5])
    c.hline(4, 59, 21, cha[7])  # crisp front top edge highlight
    # Mitered corner joinery lines & dark wood pegs on the 4 wide corners
    for i in range(1, 5):
        c.px(3 + i, 5 + i, cha[4])
        c.px(60 - i, 5 + i, cha[4])
        c.px(3 + i, 22 - i, cha[4])
        c.px(60 - i, 22 - i, cha[4])
    # Subtle plank seam along wide sitting rim
    c.hline(8, 55, 8, cha[5])
    c.hline(8, 55, 20, cha[5])
    for px in (18, 32, 46):
        c.vline(px, 6, 9, cha[4])
        c.vline(px, 19, 21, cha[4])

    # 2. Inner Recessed Footbath Basin (x=9..54, y=10..18)
    c.box_outline(9, 9, 54, 19, dkw[2])
    # Visible submerged inner back & left hinoki timber wall (y=10..11, x=10) proving 3D trough depth!
    c.hline(10, 53, 10, cha[3])
    c.hline(10, 53, 11, cha[2])
    c.vline(10, 10, 18, cha[3])

    # Clear Steaming Turquoise Mineral Water Fill (x=11..53, y=12..18)
    for y in range(12, 19):
        for x in range(11, 54):
            if y == 12 or x == 11:
                col = tel[2]  # submerged wood wall shadow in water
            elif y == 18 or x == 53:
                col = gls[4]
            else:
                # Clear turquoise mineral water with subtle smooth river pebbles visible on bottom
                if (x * 7 + y * 11) % 19 == 0:
                    col = tel[2]
                elif (x + y) % 3 == 0:
                    col = gls[5]
                else:
                    col = tel[4] if y > 14 else tel[3]
            c.px(x, y, col)

    # Water ripples & mineral sparkles across trough
    c.hline(19, 25, 14, tel[5])
    c.hline(29, 36, 16, wht[6])
    c.hline(39, 46, 14, gls[6])
    c.hline(23, 30, 17, tel[5])

    # Back-left bamboo mineral-water feeder spout pouring into footbath (x=13..18, y=2..14)
    c.rect(13, 2, 15, 7, mid[4])
    c.vline(13, 2, 7, mid[6])
    c.vline(15, 2, 7, mid[2])
    c.hline(13, 15, 2, strw[5])
    # Horizontal spout bamboo arm jutting forward into basin (x=14..17, y=6..9)
    c.rect(14, 6, 17, 8, mid[5])
    c.hline(14, 17, 6, strw[4])
    c.px(17, 8, cha[6])
    # Trickling hot water stream + splash ring at (17, 9..14)
    for wy in range(9, 15):
        c.px(17, wy, wht[6] if wy % 2 == 0 else tel[5])
    c.hline(15, 19, 14, wht[6])
    c.hline(14, 20, 15, tel[5])

    # Folded white guest foot-drying towels stacked neatly on back-right sitting rim (x=45..53, y=4..9)
    c.rect(45, 5, 53, 8, wht[6])
    c.box_outline(45, 5, 53, 8, cwh[1])
    c.hline(46, 52, 6, blu[4])
    c.hline(46, 52, 7, cwh[4])

    # 3. Front Vertical Timber Trough Elevation (x=3..60, y=23..27)
    for y in range(23, 28):
        for x in range(3, 61):
            if y == 27 or x in (3, 60):
                c.px(x, y, dkw[1])
            elif x in (4, 5, 58, 59):
                # Dark forged iron corner brackets on public trough corners
                c.px(x, y, stl[2] if x < 10 else stl[1])
            elif y == 25:
                c.px(x, y, cha[3])  # horizontal plank seam
            elif x in (18, 32, 46):
                c.px(x, y, cha[3])
            else:
                c.px(x, y, cha[5] if y == 23 else cha[4])

    # 4. Low Slatted Cypress Footstep Duckboard Platform in front center (x=15..48, y=26..29)
    c.box_outline(15, 26, 48, 29, dkw[1])
    for x in range(16, 48):
        c.px(x, 27, yel[4] if (x % 4 != 0) else cha[4])  # sunlit top of slatted step
        c.px(x, 28, cha[5] if (x % 4 != 0) else dkw[2])  # step front edge

    # Gentle rising steam wisps over the warm footbath water
    draw_steam_wisp(c, 26, 15, height=7, phase=0)
    draw_steam_wisp(c, 38, 16, height=7, phase=2)

    return c


# ---------------------------------------------------------------------------
# 9. fm-w03-spa-towel.png — 32x32 (2x2, Class A)
# 온천 마당 젖은 수건·가운 건조 걸이: Simple bamboo drying rack draped with crisp white cotton bath towels.
# ---------------------------------------------------------------------------
def make_spa_towel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    strw = R["straw"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    dkw = R["darkwood"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    red = R["red"]
    stn = R["stone"]

    # Ground contact shadows under left and right 3/4 trestle feet + soft towel shadow
    c.rect(3, 28, 10, 29, stn[0])
    c.rect(21, 28, 28, 29, stn[0])
    c.hline(9, 22, 28, stn[1])

    # Recessed rear bamboo posts & upper rear drying bar (gives clear 3/4 depth!)
    # Rear posts at x=7..8 and x=25..26, y=5..25
    for rx in (7, 25):
        for y in range(5, 26):
            c.px(rx, y, strw[3] if y % 6 != 0 else cha[5])
            c.px(rx + 1, y, dkw[2])
    # Upper rear bamboo drying bar (x=6..27, y=6..7)
    for x in range(6, 28):
        c.px(x, 6, yel[4] if x % 7 != 0 else cha[6])
        c.px(x, 7, cha[4])

    # Towel 1 (Back-left on upper bar, x=9..16, y=6..23): Crisp white bath towel with blue onsen double stripe
    # Back hanging flap peeking 1px below & right in cool shadow
    c.rect(10, 8, 17, 23, cwh[1])
    # Front hanging towel panel (x=9..16, y=6..22)
    for y in range(6, 23):
        for x in range(9, 17):
            if x in (9, 16) or y == 22:
                col = cwh[2] if (x == 9 and y < 18) else cwh[1]
            elif y == 6:
                col = wht[6]  # bright sunlit fold over top pole
            elif y in (19, 21):
                col = blu[4] if x < 14 else blu[3]  # classic blue bathhouse border stripes
            else:
                # Vertical fabric drape folds (no pillow shading!)
                if x in (10, 11, 14):
                    col = wht[6]
                elif x == 12:
                    col = cwh[4]  # soft vertical pleat valley
                else:
                    col = wht[5]
            c.px(x, y, col)

    # 3/4 Side connecting stabilizer bars joining front & rear posts (y=23..25)
    c.line(4, 27, 8, 24, cha[4])
    c.line(4, 28, 8, 25, dkw[2])
    c.line(23, 27, 27, 24, cha[4])
    c.line(23, 28, 27, 25, dkw[2])

    # Foreground bamboo posts (x=4..5 and x=22..23, y=9..28) + lower-front drying bar (y=10..11)
    for fx in (4, 22):
        for y in range(9, 29):
            if y in (15, 22):
                c.px(fx, y, cha[6])
                c.px(fx + 1, y, cha[3])
            else:
                c.px(fx, y, mid[6] if fx == 4 else strw[4])
                c.px(fx + 1, y, mid[3] if fx == 4 else cha[4])
        # Post top 3/4 cap & bottom foot
        c.hline(fx, fx + 1, 8, strw[5])
        c.hline(fx - 1, fx + 2, 28, dkw[1])

    # Foreground lower bamboo drying bar (x=3..25, y=10..11) with dark hemp knots at posts
    for x in range(3, 26):
        c.px(x, 10, yel[5] if x % 6 != 2 else cha[6])
        c.px(x, 11, strw[3])
    for kx in (4, 5, 22, 23):
        c.rect(kx, 10, kx, 11, dkw[1])
    # Diagonal 3/4 cross-beams at top connecting front & rear posts (y=6..10)
    c.line(5, 9, 7, 6, strw[4])
    c.line(23, 9, 25, 6, strw[4])

    # Towel 2 (Front-right draped over forward bar, x=14..21, y=10..26): Soft cream towel with warm red stripe
    c.rect(15, 12, 22, 26, crm[2])  # rear towel layer peeking
    for y in range(10, 26):
        for x in range(14, 22):
            if x in (14, 21) or y == 25:
                col = crm[2] if x == 14 else crm[1]
            elif y == 10:
                col = wht[6]  # crisp top fold crest over forward bamboo pole
            elif y == 23:
                col = red[4] if x < 19 else red[3]  # warm coral-red bathhouse stripe
            else:
                if x in (15, 16, 19):
                    col = crm[6]
                elif x == 17:
                    col = crm[4]  # vertical drape fold
                else:
                    col = crm[5]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 10. fm-w03-spa-steam.png — 32x32 (2x2, Class C, decal=true)
# 온천가 바닥 젖은 돌·김 서림(바닥): Walkable wet flagstone bathhouse floor decal with soft rising steam wisps.
# ---------------------------------------------------------------------------
def make_spa_steam() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    flg = R["flagstone"]
    stn = R["stone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # Walkable flat irregular cluster of 7 fitted wet natural flagstones (no drop-shadow cliff!)
    # Each stone defined as (cx, cy, rx, ry, shade_bias)
    stones = [
        (10, 9, 6.2, 4.4, 0),
        (21, 8, 6.5, 4.2, 1),
        (7, 17, 5.2, 4.3, 1),
        (16, 16, 5.8, 4.6, 0),
        (25, 16, 5.0, 4.5, 1),
        (11, 24, 6.4, 4.3, 0),
        (22, 24, 6.0, 4.4, 1),
    ]

    # First lay down damp mossy mortar bed under inner joints so stones interlock cleanly
    for y in range(4, 28):
        for x in range(4, 28):
            dx = (x - 16.0) / 12.0
            dy = (y - 16.0) / 11.5
            if dx * dx + dy * dy <= 0.88:
                c.px(x, y, mos[1] if ((x + y) % 3 == 0) else flg[0])

    # Carve each flat flagstone slab with subtle wet stone sheen
    for idx, (scx, scy, srx, sry, bias) in enumerate(stones):
        x0, x1 = max(1, int(scx - srx - 1)), min(30, int(scx + srx + 1))
        y0, y1 = max(1, int(scy - sry - 1)), min(30, int(scy + sry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - scx) / srx
                ny = (y - scy) / sry
                wob = 0.08 * math.sin(x * 1.5 + idx) + 0.07 * math.cos(y * 1.6 - idx)
                d2 = nx * nx + ny * ny + wob
                if d2 > 0.96:
                    continue
                if d2 > 0.74:
                    # Flat feathered stone slab margin (calm low-contrast walkable edge)
                    col = flg[1] if (nx > 0.2 or ny > 0.2) else flg[2]
                else:
                    # Damp slate surface — darker wet sheen toward center puddle, lighter dry rim
                    dist_center = math.hypot((x - 16.0) / 10.0, (y - 16.0) / 9.0)
                    if dist_center < 0.72:
                        # Wet splashed center puddle sheen across flagstones
                        if (x + y * 2) % 7 == 0:
                            col = gls[4]
                        elif (x * 3 + y) % 5 == 0:
                            col = tel[2]
                        else:
                            col = ibu[2] if bias else flg[2]
                    else:
                        if nx < -0.2 and ny < -0.1:
                            col = flg[4] if bias == 0 else ibu[4]
                        else:
                            col = flg[3] if ((x + y + idx) % 4 != 0) else stn[3]
                c.px(x, y, col)

    # Small mossy tufts tucked into flagstone mortar joints & glistening wet puddle glints
    for mx, my, mc in [
        (15, 11, mos[3]), (16, 11, mos[2]),
        (11, 19, mos[3]), (12, 20, mos[2]),
        (21, 19, mos[2]), (20, 20, mos[3]),
        (8, 12, mos[2]), (24, 11, mos[2]),
    ]:
        c.px(mx, my, mc)

    # Wet mineral water specular puddle glints (flat horizontal 2-3px wet reflections)
    c.hline(14, 17, 15, gls[5])
    c.px(15, 15, cwh[5])
    c.hline(18, 20, 18, tel[4])
    c.hline(11, 13, 17, gls[4])

    # Soft rising steam wisps drifting gently off the warm wet flagstones (binary alpha 255)
    draw_steam_wisp(c, 10, 15, height=7, phase=0)
    draw_steam_wisp(c, 17, 21, height=8, phase=1)
    draw_steam_wisp(c, 23, 14, height=6, phase=2)

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Self-Verification & 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w03-spa-bath", 4, 3, "Class A", make_spa_bath),
    ("fm-w03-spa-spout", 2, 2, "Class A", make_spa_spout),
    ("fm-w03-spa-screen", 3, 2, "Class A", make_spa_screen),
    ("fm-w03-spa-bench", 3, 2, "Class A", make_spa_bench),
    ("fm-w03-spa-basket", 3, 3, "Class A", make_spa_basket),
    ("fm-w03-spa-milk", 2, 3, "Class A", make_spa_milk),
    ("fm-w03-spa-lantern", 2, 3, "Class A", make_spa_lantern),
    ("fm-w03-spa-foot", 4, 2, "Class A", make_spa_foot),
    ("fm-w03-spa-towel", 2, 2, "Class A", make_spa_towel),
    ("fm-w03-spa-steam", 2, 2, "Class C (decal)", make_spa_steam),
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
    """Render 5x2 grid (4x NEAREST + 1x inset) QA contact sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 310, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM03 Farm Valley Ranch/Forest/Mine/Harbor - Batch fm03_b05 Hot Spring & Bathhouse (4x QA + 1x | farm-valley.json)",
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

        # 1x actual-size inset in bottom-right of cell
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w03-", "")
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
