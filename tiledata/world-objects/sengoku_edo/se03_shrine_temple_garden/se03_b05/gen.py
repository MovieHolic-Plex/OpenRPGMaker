#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b05.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b05
Title: 산촌 농가·계단식 논·물레방아·허수아비 (10)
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
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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


def hhash(x: int, y: int, seed: int = 17) -> int:
    """Deterministic integer pixel hash for organic texture variation."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


def paint_leaf_puff(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    shades: list[tuple[int, int, int, int]],
    seed: int = 1,
) -> None:
    """Paint an organic irregular multi-lobed foliage puff (5 shades: deep..sprout).

    Uses angular lobe modulation so silhouettes have crisp notched leaf clusters
    rather than smooth geometric ellipses.
    """
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(dy, dx)
            # Multi-lobed organic leaf silhouette modulation
            lobe = (
                0.16 * math.sin(ang * 3.0 + seed * 1.1)
                + 0.12 * math.cos(ang * 5.0 - seed * 0.7)
                + ((hhash(x, y, seed) % 11) - 5) * 0.022
            )
            dist = math.hypot(dx, dy)
            lim = 1.0 + lobe
            if dist <= lim:
                # Top-left sun direction (-0.65, -0.75)
                lit = (-dx * 0.55 - dy * 0.72) + ((hhash(x, y, seed + 9) % 9) - 4) * 0.045
                if dist > lim - 0.19 and (dy > 0.15 or dx > 0.35):
                    col = shades[0]
                elif lit < -0.30:
                    col = shades[0] if (x + y + seed) % 3 == 0 else shades[1]
                elif lit < 0.05:
                    col = shades[1] if hhash(x, y, seed + 3) % 4 == 0 else shades[2]
                elif lit < 0.42:
                    col = shades[3] if (x * 2 + y + seed) % 3 != 0 else shades[2]
                else:
                    col = shades[4] if hhash(x, y, seed + 21) % 3 != 0 else shades[3]
                c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. se-w03-vil-mill (4x3 = 64x48, Class A)
# 시냇가 돌아가는 목재 물레방아·방앗간 축
# Weathered timber waterwheel dripping clear creek water beside a rustic wooden mill frame.
# ---------------------------------------------------------------------------
def make_vil_mill() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    whi = R["white"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    mid = R["midori"]
    grn = R["green"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Creek Raceway Channel (y=36..46) ---
    c.rect(3, 41, 25, 45, asp[0])
    c.hline(5, 24, 46, asp[1])

    # Creek raceway stone channel (x=23..61, y=37..46)
    c.rect(23, 37, 61, 46, stn[0])
    c.px(23, 37, None)
    c.px(61, 37, None)
    c.px(23, 46, None)
    c.px(61, 46, None)
    # Rear stone bank of creek raceway (y=37..39)
    for x in range(24, 61):
        c.px(x, 37, stn[3] if x % 5 != 0 else mos[2])
        c.px(x, 38, stn[2] if (x + 2) % 6 != 0 else mos[1])
    # Flowing clear creek water in raceway (x=25..60, y=39..44)
    for wy in range(39, 45):
        for wx in range(25, 61):
            h = hhash(wx, wy, 41)
            if wy == 39:
                col = gls[2] if h % 3 != 0 else tel[2]
            elif (wx + wy * 2) % 7 == 0 and wx > 34:
                col = gls[5]
            elif (wx - wy * 3) % 9 == 0:
                col = tel[4]
            else:
                col = gls[3] if wy < 43 else gls[2]
            c.px(wx, wy, col)
    # Front mossy stone creek kerb (y=45..46)
    for x in range(24, 61):
        seg = (x // 6) % 2
        c.px(x, 45, stn[4] if seg == 0 else mos[3])
        c.px(x, 46, stn[1] if x % 6 != 0 else stn[0])

    # --- 2) Left Mossy Granite Plinth & Rustic Timber Mill Frame (x=3..26, y=13..43) ---
    # 3/4 Mossy stone foundation plinth (x=4..25, y=34..43)
    c.rect(4, 34, 25, 43, stn[0])
    # Top stone deck plane (y=34..37)
    for sy in range(34, 38):
        for sx in range(5, 25):
            if sy == 34:
                c.px(sx, sy, stn[4] if sx < 18 else stn[3])
            elif (sx + sy) % 7 == 0:
                c.px(sx, sy, mos[3])
            else:
                c.px(sx, sy, stn[3] if sx % 6 != 0 else flg[2])
    # Front stone masonry blocks (y=38..42)
    for sy in range(38, 43):
        for sx in range(5, 25):
            mortar = (sy == 40) or (sx in (11, 18) and sy < 40) or (sx in (8, 15, 21) and sy > 40)
            if mortar:
                c.px(sx, sy, stn[1])
            elif (sx * 3 + sy) % 11 == 0:
                c.px(sx, sy, mos[2])
            else:
                c.px(sx, sy, stn[2] if sx > 15 else stn[3])

    # Rustic mill timber superstructure (x=5..24, y=17..36)
    # Dark interior mill shadow cavity (x=7..21, y=19..34)
    c.rect(7, 19, 21, 34, dwd[0])
    # Rear slatted cedar wall planks
    for py in range(20, 34):
        for px_i in range(8, 21):
            c.px(px_i, py, dwd[1] if py % 3 == 0 else wod[1])

    # Wooden grain pounding mortar (usu) & cam hammer inside open mill shed (x=8..15, y=27..35)
    c.rect(9, 29, 14, 35, dwd[1])
    c.rect(10, 30, 13, 34, ced[3])
    c.vline(10, 30, 34, ced[4])
    c.hline(9, 14, 29, ced[5])  # mortar rim
    c.hline(10, 13, 28, yel[5])  # golden hulled rice inside mortar
    c.px(11, 28, cha[7])
    # Pounding wooden mallet pestle (kine) driven by shaft cam
    c.vline(11, 22, 28, ced[4])
    c.vline(12, 22, 28, wod[3])
    c.rect(10, 25, 13, 26, wod[4])

    # Woven straw grain sack leaning at left of plinth (x=4..8, y=28..36)
    c.rect(4, 29, 8, 35, cha[2])
    c.rect(5, 29, 7, 34, yel[3])
    c.px(5, 28, yel[4])
    c.px(6, 28, cha[6])
    c.hline(5, 7, 31, red_rope := R["red"][2])

    # Four sturdy corner cedar posts & cross beams of mill frame
    for px0, lit_post in ((5, True), (21, False)):
        c.rect(px0, 18, px0 + 2, 35, dwd[0])
        c.vline(px0, 18, 35, wod[4] if lit_post else wod[2])
        c.vline(px0 + 1, 18, 35, ced[4] if lit_post else wod[3])
    # Mid horizontal girder beam supporting axle bearing (y=24..26)
    c.rect(5, 24, 25, 26, dwd[1])
    c.hline(6, 24, 24, ced[4])
    c.hline(6, 24, 25, wod[3])
    # Iron axle pillow block on mill frame right post (x=21..25, y=23..26)
    c.rect(22, 23, 25, 26, stl[1])
    c.hline(22, 24, 23, stl[4])

    # 3/4 Sloped Weathered Cedar-Board Shed Rooflet over Mill Frame (x=3..26, y=13..19)
    for ry in range(13, 19):
        inset = max(0, (15 - ry))
        rx0 = 3 + inset
        rx1 = 26 - inset
        for rx in range(rx0, rx1 + 1):
            if ry == 13:
                c.px(rx, ry, ced[5] if rx < 20 else ced[4])
            elif ry == 18:
                c.px(rx, ry, dwd[0])
            elif (rx - 3) % 4 == 0:
                c.px(rx, ry, wod[2])
            else:
                c.px(rx, ry, ced[4] if ry < 16 and rx < 19 else wod[3])
    # Patch of green mountain moss growing on weathered mill rooflet
    paint_leaf_puff(c, 9, 15, 3, 1, [mos[1], mos[2], mos[3], mid[5], grn[4]], seed=7)

    # --- 3) 3/4 Large Wooden Waterwheel (Suisha) — Rear Rim, Bucket Paddles, Front Rim ---
    # Center of front wheel at (41, 25), rear wheel offset (-4, -2) -> (37, 23), radius rx=13, ry=14
    fcx, fcy = 42, 25
    bcx, bcy = 38, 23
    wrx, wry = 13.0, 14.0

    # Heavy horizontal wooden axle shaft running from mill frame (x=15) through wheel to right trestle (x=57)
    c.rect(16, 24, 39, 26, dwd[1])
    c.hline(16, 39, 24, wod[4])

    # Rear wheel dark timber rim & spokes (drawn behind front wheel)
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        bx = int(round(bcx + wrx * math.cos(rad)))
        by = int(round(bcy + wry * math.sin(rad)))
        bx_in = int(round(bcx + (wrx - 1.6) * math.cos(rad)))
        by_in = int(round(bcy + (wry - 1.6) * math.sin(rad)))
        c.px(bx, by, dwd[1])
        c.px(bx_in, by_in, wod[2])

    for s_deg in range(0, 360, 45):
        rad = math.radians(s_deg)
        c.line(
            bcx,
            bcy,
            int(round(bcx + (wrx - 1) * math.cos(rad))),
            int(round(bcy + (wry - 1) * math.sin(rad))),
            dwd[2],
        )

    # 12 Transverse Wooden Bucket Paddles connecting Rear Rim to Front Rim
    for p_idx in range(12):
        deg = p_idx * 30 + 10
        rad = math.radians(deg)
        fx = int(round(fcx + (wrx - 0.5) * math.cos(rad)))
        fy = int(round(fcy + (wry - 0.5) * math.sin(rad)))
        bx = int(round(bcx + (wrx - 0.5) * math.cos(rad)))
        by = int(round(bcy + (wry - 0.5) * math.sin(rad)))
        # Paddle board connecting (bx, by) to (fx, fy)
        is_top_wet = (-100 <= deg <= 75) or (deg >= 275)
        board_col = ced[4] if fy < fcy else wod[3]
        c.line(bx, by, fx, fy, board_col)
        c.line(bx, by + 1, fx, fy + 1, dwd[1] if fy >= fcy else wod[2])
        # Water brimming & spilling out of descending right-hand paddles (-65..85 deg)
        if deg >= 295 or deg <= 85:
            mx = (bx + fx) // 2
            my = (by + fy) // 2
            c.px(mx, my, gls[5])
            c.px(mx + 1, my, whi[6] if p_idx % 2 == 0 else tel[4])
            # Falling clear water droplets from right-side buckets into creek
            if fx >= fcx + 4 and fy < 39:
                for drop_y in range(fy + 2, min(40, fy + 9), 2):
                    c.px(fx - ((drop_y + p_idx) % 2), drop_y, gls[5] if drop_y % 4 == 0 else tel[4])
        elif is_top_wet:
            c.px((bx + fx) // 2, (by + fy) // 2, tel[3])

    # Front Wheel Spokes (8 sturdy cedar spokes radiating from central hub)
    for s_deg in range(0, 360, 45):
        rad = math.radians(s_deg)
        sx1 = int(round(fcx + (wrx - 1.5) * math.cos(rad)))
        sy1 = int(round(fcy + (wry - 1.5) * math.sin(rad)))
        lit_spoke = (180 <= s_deg <= 330)
        c.line(fcx, fcy, sx1, sy1, ced[4] if lit_spoke else wod[3])
        if abs(math.cos(rad)) > 0.5:
            c.line(fcx, fcy + 1, sx1, sy1 + 1, dwd[1])
        else:
            c.line(fcx + 1, fcy, sx1 + 1, sy1, dwd[1])

    # Front Wheel Timber Rim (crisp double-ring weathered cedar + dark iron joiner pins)
    for y in range(int(fcy - wry - 2), int(fcy + wry + 3)):
        for x in range(int(fcx - wrx - 2), int(fcx + wrx + 3)):
            dx = (x - fcx) / wrx
            dy = (y - fcy) / wry
            r = math.hypot(dx, dy)
            if 0.80 <= r <= 1.03:
                if r > 0.96 or r < 0.84:
                    c.px(x, y, dwd[0] if (dx > 0.2 or dy > 0.2) else dwd[2])
                else:
                    lit = (-dx * 0.6 - dy * 0.7)
                    if lit > 0.35:
                        c.px(x, y, ced[5])
                    elif lit > -0.1:
                        c.px(x, y, ced[3])
                    else:
                        c.px(x, y, wod[2])
    # Iron rim-bolt rivets every 45 deg on front rim
    for s_deg in range(22, 360, 45):
        rad = math.radians(s_deg)
        rx_p = int(round(fcx + (wrx * 0.90) * math.cos(rad)))
        ry_p = int(round(fcy + (wry * 0.90) * math.sin(rad)))
        c.px(rx_p, ry_p, stl[4])

    # Heavy Iron-Banded Central Wheel Hub & Extending Outer Axle (cx=42, cy=25)
    c.ellipse(fcx, fcy, 3.1, 3.1, dwd[0])
    c.ellipse(fcx, fcy, 2.2, 2.2, stl[2])
    c.px(fcx - 1, fcy - 1, stl[5])
    c.px(fcx, fcy, ced[4])
    # Outer axle stub extending right to outer A-frame trestle (x=44..57, y=24..26)
    c.hline(44, 57, 24, ced[4])
    c.hline(44, 57, 25, wod[2])
    c.hline(44, 57, 26, dwd[0])

    # Outer Right Timber A-Frame Bearing Trestle on Creek Stone Pier (x=53..60, y=23..44)
    c.rect(54, 39, 60, 44, stn[1])
    c.rect(55, 39, 59, 42, stn[3])
    c.px(55, 39, mos[3])
    c.line(56, 24, 54, 39, wod[4])
    c.line(57, 24, 55, 39, dwd[1])
    c.line(57, 24, 59, 39, wod[3])
    c.line(58, 24, 60, 39, dwd[0])
    c.hline(55, 59, 32, wod[3])
    c.rect(55, 23, 58, 26, stl[2])
    c.px(56, 23, stl[5])

    # --- 4) Elevated Split-Bamboo/Timber Water Flume (Kakehi) & Cascading Water Jet ---
    # Forked timber support props holding flume above mill roof (x=7, x=19)
    for sx in (7, 19):
        c.vline(sx, 7, 14, wod[3])
        c.vline(sx + 1, 7, 14, dwd[1])
    # Angled 3/4 bamboo & cedar flume trough running from (2, 4) down-right to (37, 8)
    for fx in range(2, 38):
        fy = 4 + (fx - 2) // 9
        c.px(fx, fy - 1, mid[3])           # rear bamboo rim
        c.px(fx, fy, whi[6] if fx % 5 == 0 else gls[5])      # sparkling creek water inside flume
        c.px(fx, fy + 1, tel[4] if fx % 4 == 0 else gls[4])
        c.px(fx, fy + 2, mid[5] if fx % 7 != 0 else cha[5])  # sunlit front green-bamboo trough wall
        c.px(fx, fy + 3, mid[2])           # shaded underside of bamboo flume

    # Pouring waterfall arc spilling out of flume mouth (37, 8) onto upper wheel buckets (38..45, 8..14)
    waterfall = [
        (37, 8, whi[6]), (38, 8, gls[6]), (39, 8, gls[5]),
        (38, 9, gls[5]), (39, 9, whi[6]), (40, 9, gls[5]), (41, 9, tel[4]),
        (39, 10, tel[4]), (40, 10, gls[6]), (41, 10, whi[6]), (42, 10, gls[4]),
        (40, 11, gls[4]), (41, 11, gls[5]), (42, 11, whi[6]), (43, 11, tel[4]),
        (42, 12, gls[5]), (43, 12, whi[6]), (44, 12, gls[4]),
        (37, 11, whi[6]), (45, 10, gls[6]),  # splash droplets
    ]
    for wx, wy, wc in waterfall:
        c.px(wx, wy, wc)

    # White foam splash at creek surface beneath descending right wheel paddles (x=47..56, y=38..42)
    for sx, sy, sc in (
        (48, 40, whi[6]), (49, 41, gls[6]), (51, 39, whi[6]), (52, 40, gls[5]),
        (53, 41, whi[6]), (50, 42, tel[5]), (54, 40, gls[6]), (46, 41, gls[5]),
    ):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-vil-scar (2x3 = 32x48, Class A)
# 삿갓 쓰고 화살 쥔 전통 논 허수아비(카카시)
# Classic Japanese rice-paddy straw scarecrow wearing a conical sedge hat and indigo vest.
# ---------------------------------------------------------------------------
def make_vil_scar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    sol = R["soil"]
    ear = R["earth"]
    lwn = R["lawn"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    asp = R["asphalt"]

    # --- 1) Muddy Paddy-Ridge Earth Mound & Organic Grass/Stubble Tufts (x=5..26, y=39..46) ---
    c.ellipse(15.5, 44.5, 10.5, 2.5, asp[0])
    c.ellipse(15.5, 43.0, 9.2, 2.8, sol[0])
    c.ellipse(15.5, 42.5, 8.2, 2.2, sol[2])
    c.ellipse(14.5, 42.0, 6.0, 1.5, ear[2])

    # Organic irregular clustered grass & rice-stubble puffs flanking stake base
    paint_leaf_puff(c, 9, 42, 3, 2, [fol[0], grn[1], lwn[2], lwn[4], grn[5]], seed=11)
    paint_leaf_puff(c, 22, 42, 3, 2, [fol[0], grn[1], mid[3], lwn[3], lwn[5]], seed=23)
    # Golden harvested rice-stubble sprouts
    for sx, sy in ((7, 40), (8, 41), (23, 40), (24, 41), (12, 43)):
        c.px(sx, sy, yel[4])
        c.px(sx, sy + 1, cha[5])

    # --- 2) Central Vertical Bamboo/Cedar Stake (x=15..16, y=13..43) ---
    c.vline(15, 14, 43, ced[4])
    c.vline(16, 14, 43, wod[2])
    c.vline(17, 35, 43, dwd[0])
    for ny in (36, 40):
        c.hline(15, 16, ny, dwd[2])  # bamboo joint nodes

    # --- 3) Flared Golden Straw Skirt/Sheaf Torso Base (x=9..22, y=28..37) ---
    for sy in range(28, 38):
        spread = (sy - 28) // 2
        x0 = 11 - spread
        x1 = 20 + spread
        for sx in range(x0, x1 + 1):
            # Ragged irregular bottom fringe at y=36..37
            if sy >= 36 and (sx + sy) % 3 == 0 and sx not in (15, 16):
                continue
            if sx == x0 or sx == x1:
                col = cha[2] if sx > 16 else cha[4]
            elif (sx - x0) % 3 == 0:
                col = dwd[2] if sx > 17 else cha[3]  # dark bundle crevice
            elif sx < 15:
                col = yel[4] if (sx + sy) % 2 == 0 else cha[7]
            else:
                col = cha[5] if (sx + sy) % 2 == 0 else yel[2]
            c.px(sx, sy, col)

    # --- 4) Horizontal Bamboo Crossbar Arms & Straw-Bundle Hands (x=3..28, y=19..23) ---
    c.hline(3, 28, 19, mid[5])
    c.hline(3, 28, 20, mid[2])
    # Frayed golden straw arm bundles wrapped around crossbar
    for sx in range(5, 11):
        c.px(sx, 19, yel[4] if sx % 2 == 0 else cha[6])
        c.px(sx, 20, cha[5])
        if sx < 8:
            c.px(sx, 21, yel[3])
    for sx in range(21, 27):
        c.px(sx, 19, cha[6] if sx % 2 == 0 else yel[3])
        c.px(sx, 20, cha[4])
        if sx > 23:
            c.px(sx, 21, cha[3])

    # --- 5) Patched Indigo Farmer's Vest (Noragi / Hanten, x=10..21, y=17..29) ---
    c.rect(10, 17, 21, 28, nav[0])
    c.rect(11, 18, 20, 27, nav[2])
    # Top-left sunlit indigo cloth shoulder & lapel
    c.rect(11, 18, 14, 24, nav[3])
    c.vline(11, 18, 25, blu[3])
    # Central V-neck overlap showing golden straw chest & dark collar band
    c.vline(15, 17, 21, yel[4])
    c.vline(16, 17, 20, cha[5])
    c.line(13, 17, 16, 22, nav[0])
    c.line(18, 17, 15, 22, nav[1])
    # White kasuri / sashiko stitch cross-flecks & small tan patch on right hem
    for kx, ky in ((12, 20), (13, 24), (19, 20)):
        c.px(kx, ky, whi[5])
    c.rect(17, 23, 19, 25, cha[5])  # rustic hemp patch on vest
    c.px(18, 24, cha[6])
    # Tied golden straw waist sash (y=26..27) with knot tassel
    c.hline(10, 21, 26, yel[4])
    c.hline(10, 21, 27, cha[4])
    c.px(15, 26, yel[5])
    c.px(15, 28, yel[4])
    c.px(16, 29, cha[6])

    # --- 6) Traditional Bamboo Sparrow-Scaring Bow (Yumi) & Fletched Arrow (Ya) ---
    # Curved vertical bamboo bow held in left straw hand (x=4..8, y=9..33)
    bow_pts = [
        (8, 9), (7, 10), (6, 12), (5, 14), (5, 16), (4, 18), (4, 20),
        (4, 22), (4, 24), (5, 26), (5, 28), (6, 30), (7, 32), (8, 33),
    ]
    for idx_b, (bx, by) in enumerate(bow_pts):
        c.px(bx, by, cha[7] if idx_b < 8 else cha[5])
        c.px(bx + 1, by, dwd[2])
    # Taut hemp bowstring drawn back from bow tips (8,9) & (8,33) to arrow nock (19,21)
    c.line(8, 10, 18, 21, crm[3])
    c.line(8, 32, 18, 21, crm[2])
    # Horizontal bamboo arrow shaft (x=2..19, y=21) aiming left!
    c.hline(3, 18, 21, yel[5])
    c.px(2, 21, stl[5])   # glinting steel arrowhead tip
    c.px(3, 20, stl[4])
    c.px(3, 22, stl[2])
    # Red-and-white feather fletching at arrow tail (x=17..19, y=20..22)
    c.px(18, 20, whi[6])
    c.px(19, 20, red[4])
    c.px(18, 22, red[3])
    c.px(19, 22, whi[5])

    # --- 7) Stuffed Straw-Cloth Head & Painted Henohenomoheji Face (x=12..19, y=11..17) ---
    c.rect(12, 11, 19, 16, cha[3])
    c.rect(13, 12, 18, 16, yel[4])
    c.hline(13, 17, 12, cha[2])  # cast shadow directly under conical hat brim
    # Sumi-ink henohenomoheji eyebrows/eyes/nose/mouth
    c.px(14, 13, ink[0])
    c.px(17, 13, ink[0])
    c.px(15, 14, ink[1])
    c.hline(15, 16, 15, ink[0])
    # Red cloth chin-tie cord knotted under chin
    c.px(12, 14, red[3])
    c.px(19, 14, red[2])
    c.hline(14, 16, 16, red[4])

    # --- 8) Crisp 3/4 Conical Woven Sedge Hat (Sugegasa, x=5..26, y=3..12) ---
    # Top woven apex knob (x=15..16, y=3..4)
    c.rect(15, 3, 16, 4, cha[6])
    c.px(15, 3, yel[5])
    # Sloping conical hat body expanding from y=4 down to wide brim at y=11
    cone_spans = [
        (4, 14, 17),
        (5, 12, 19),
        (6, 11, 20),
        (7, 9, 22),
        (8, 8, 23),
        (9, 6, 25),
        (10, 5, 26),
        (11, 6, 25),
    ]
    for hy, hx0, hx1 in cone_spans:
        mid_x = (hx0 + hx1) / 2.0
        half_w = max(1.0, (hx1 - hx0) / 2.0)
        for hx in range(hx0, hx1 + 1):
            rel = (hx - mid_x) / half_w  # -1.0 left .. +1.0 right
            if hy == 11:
                # 3/4 front elliptical rim binding of sugegasa
                col = cha[6] if rel < 0.1 else cha[3]
            elif hx == hx0 or hx == hx1:
                col = cha[3] if rel < 0 else dwd[2]
            elif hy == 8 and (hx % 2 == 0):
                # Woven concentric bamboo hoop ring
                col = org[4] if rel < 0 else cha[4]
            elif int(round(rel * 4)) in (-2, 0, 2) and hy >= 6:
                # Subtle radial split-bamboo rib lines
                col = cha[6] if rel < 0 else cha[3]
            else:
                if rel < -0.30:
                    col = yel[5]
                elif rel < 0.15:
                    col = yel[4] if (hx + hy) % 2 == 0 else cha[7]
                elif rel < 0.58:
                    col = cha[5]
                else:
                    col = yel[1]
            c.px(hx, hy, col)
    # Dark 3/4 rear/side under-brim thickness at left & right tips (y=11..12)
    c.hline(7, 11, 12, dwd[1])
    c.hline(20, 24, 12, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-vil-rack (4x2 = 64x32, Class A)
# 수확한 황금 벼 말리는 하자가케(벼 건조대)
# Long bamboo A-frame drying rack hung thick with drooping golden harvested rice sheaves.
# ---------------------------------------------------------------------------
def make_vil_rack() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    lwn = R["lawn"]
    grn = R["green"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Paddy Grass Tufts (y=26..30) ---
    c.rect(4, 27, 59, 29, asp[0])
    c.hline(7, 56, 30, asp[1])
    for gx, seed_g in ((6, 3), (20, 9), (43, 15), (57, 21)):
        paint_leaf_puff(c, gx, 28, 2, 1, [fol[0], grn[1], mid[3], lwn[3], lwn[5]], seed=seed_g)

    # --- 2) Rear A-Frame Trestle Legs & Lower Stabilizer Pole (behind rice sheaves) ---
    # Lower horizontal bamboo cross-pole glimpsed behind hanging grain tips (y=18..19)
    c.hline(4, 59, 18, mid[3])
    c.hline(4, 59, 19, mid[1])
    # Rear angled legs of left (x=6..11), center (x=31..35), and right (x=52..57) A-frames
    c.line(7, 6, 12, 28, dwd[2])
    c.line(8, 6, 13, 28, dwd[1])
    c.line(32, 6, 35, 28, dwd[1])
    c.line(55, 6, 59, 28, dwd[2])
    c.line(56, 6, 60, 28, dwd[0])

    # --- 3) Upper Horizontal Bamboo Ridge Pole (x=2..61, y=7..9) ---
    for x in range(2, 62):
        is_node = (x % 8 == 3)
        c.px(x, 7, mid[6] if not is_node else cha[6])
        c.px(x, 8, mid[4] if not is_node else mid[2])
        c.px(x, 9, dwd[1])
    # Cut hollow bamboo end-rings at left (x=2) and right (x=61)
    c.vline(2, 7, 8, yel[4])
    c.vline(61, 7, 8, cha[4])

    # --- 4) 11 Thick Multi-Lobed Drooping Golden Harvested Rice Sheaves (x=9..54, y=5..27) ---
    # Each bundle straddles the ridge pole with an organic rounded straw saddle on top
    # and heavy multi-lobed drooping golden rice-grain panicles (inaho) below!
    sheaf_specs = [
        (9, 13, 6, 25),
        (13, 17, 5, 26),
        (17, 21, 6, 25),
        (21, 25, 5, 27),
        (25, 29, 6, 26),
        (29, 34, 5, 26),
        (34, 38, 6, 27),
        (38, 42, 5, 25),
        (42, 46, 6, 26),
        (46, 50, 5, 27),
        (50, 54, 6, 25),
    ]
    for b_idx, (bx0, bx1, top_y, bot_y) in enumerate(sheaf_specs):
        bw = max(1, bx1 - bx0)
        for sy in range(top_y, bot_y + 1):
            for sx in range(bx0, bx1 + 1):
                # Rounded crown notch at top corners
                if sy == top_y and (sx == bx0 or sx == bx1):
                    continue
                # Ragged organic drooping grain-ear tips at bottom 2 rows
                if sy >= bot_y - 1 and ((sx * 3 + sy + b_idx) % 3 == 0):
                    continue

                is_seam = (sx == bx1 and b_idx < len(sheaf_specs) - 1)
                rel_x = (sx - bx0) / float(bw)
                h = hhash(sx, sy, b_idx + 31)

                if is_seam and sy >= top_y + 2:
                    # Deep vertical bundle-separation crevice between sheaves
                    col = dwd[1] if sy > 15 else cha[2]
                elif sy <= top_y + 3:
                    # Sunlit 3/4 straw saddle arched over top bamboo pole
                    if sy == top_y or (sy == top_y + 1 and rel_x < 0.65):
                        col = yel[5] if h % 3 != 0 else cha[7]
                    else:
                        col = yel[4] if rel_x < 0.5 else cha[6]
                elif sy == top_y + 4:
                    # Tied straw-rope binding cinch around bundle waist
                    col = org[3] if (sx + b_idx) % 2 == 0 else cha[3]
                elif sy <= 16:
                    # Hanging golden rice stems (wara stalks)
                    if rel_x < 0.35:
                        col = yel[4] if sy % 2 == 0 else cha[7]
                    elif rel_x < 0.75:
                        col = cha[6] if (sx + sy) % 2 == 0 else yel[3]
                    else:
                        col = cha[4]
                else:
                    # Heavy clustered multi-lobed golden grain panicles (inaho) drooping at bottom
                    if sy >= bot_y - 1:
                        col = cha[3] if h % 2 == 0 else org[2]
                    elif h % 5 == 0 and rel_x < 0.7:
                        col = org[5]
                    elif h % 4 == 1:
                        col = org[4] if rel_x < 0.6 else org[3]
                    elif h % 3 == 0:
                        col = cha[7] if rel_x < 0.5 else cha[5]
                    else:
                        col = yel[4] if rel_x < 0.45 else cha[4]
                c.px(sx, sy, col)

    # Extra organic drooping grain-ear puffs breaking straight horizontal lines along front
    grain_puffs = [
        (11, 21, 1), (16, 22, 2), (23, 23, 1), (28, 21, 2),
        (36, 23, 1), (41, 21, 2), (48, 22, 1), (52, 21, 2),
    ]
    for px_c, py_c, s_id in grain_puffs:
        paint_leaf_puff(
            c, px_c, py_c, 2, 3,
            [cha[2], org[2], org[3], org[4], org[5]],
            seed=50 + s_id * 7,
        )

    # --- 5) Front A-Frame Bamboo/Cedar Trestle Legs & Hemp Lashings (Left x=3..9, Right x=54..60) ---
    # Left front A-frame leg sloping from crossed apex (8, 4) down-left to (3, 29)
    c.line(8, 4, 3, 29, ced[5])
    c.line(9, 4, 4, 29, wod[3])
    c.line(6, 4, 8, 9, ced[4])  # crossed scissor horn at top-left apex
    # Right front A-frame leg sloping from crossed apex (55, 4) down-left to (52, 29)
    c.line(55, 4, 52, 29, ced[4])
    c.line(56, 4, 53, 29, wod[2])
    c.line(54, 4, 57, 9, wod[4])  # crossed scissor horn at top-right apex
    # Center front vertical support prop (x=31..32, y=7..29) breaking the 4-tile span authentically
    c.vline(31, 9, 29, mid[4])
    c.vline(32, 9, 29, dwd[1])

    # Crisp dark straw/hemp rope X-lashings at all three pole junctions
    for lx, ly in ((7, 7), (31, 8), (55, 7)):
        c.rect(lx, ly, lx + 1, ly + 1, dwd[0])
        c.px(lx, ly, cha[6])

    # Scattered fallen golden rice stalks at base
    for fx, fy in ((14, 28), (15, 28), (26, 29), (44, 28), (45, 29)):
        c.px(fx, fy, org[4] if fx % 2 == 0 else yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-vil-shrd (3x2 = 48x32, Class A)
# 발판식 옛 탈곡기·키·곡물 짚 바구니
# Traditional wooden foot-treadle rice thresher beside winnowing baskets of golden grain.
# ---------------------------------------------------------------------------
def make_vil_shrd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Woven Straw Ground Work Mat (Mushiro, x=2..45, y=20..30) ---
    c.rect(3, 28, 44, 30, asp[0])
    for my in range(20, 29):
        inset = max(0, (23 - my))
        x0 = 2 + inset
        x1 = 45 - inset
        for mx in range(x0, x1 + 1):
            if mx == x0 or mx == x1:
                col = cha[5] if my % 2 == 0 else yel[2]  # frayed straw mat fringe
            elif my == 20 or my == 28:
                col = cha[3]
            else:
                col = yel[2] if (mx + my * 2) % 3 != 0 else cha[4]
            c.px(mx, my, col)
    # Scattered threshed golden rice grains sparkling on straw mat
    for gx, gy in ((8, 25), (12, 27), (23, 24), (25, 26), (29, 23), (35, 27)):
        c.px(gx, gy, org[5] if (gx + gy) % 2 == 0 else yel[5])

    # --- 2) Wooden Foot-Treadle Rice Thresher (Ashibumi Dakkokuki, x=5..26, y=5..28) ---
    # Contact shadow on mat under thresher frame
    c.rect(6, 25, 25, 27, dwd[0])

    # Rear curved wooden grain-splash shield hood (x=7..24, y=5..11)
    c.rect(7, 6, 24, 11, dwd[1])
    c.hline(8, 23, 5, dwd[1])
    c.hline(8, 22, 6, ced[5])  # sunlit 3/4 top rim of hood
    c.rect(8, 7, 23, 10, wod[3])
    c.vline(8, 6, 10, ced[4])

    # Revolving Cylindrical Threshing Drum Studded with Steel Wire Teeth (x=8..23, y=8..16)
    c.rect(8, 9, 23, 16, dwd[0])
    for dy in range(9, 16):
        slat_col = ced[4] if dy in (10, 12) else (wod[3] if dy == 14 else dwd[2])
        c.hline(9, 22, dy, slat_col)
        # Glinting V-shaped iron wire threshing teeth staggered across drum slats
        if dy in (9, 11, 13, 15):
            offset = (dy // 2) % 2
            for tx in range(9 + offset, 23, 2):
                c.px(tx, dy, whi[6] if (dy <= 11 and tx < 17) else stl[5])
    # Side iron drum axle & flywheel pulley on right (x=24..26, y=11..16)
    c.rect(24, 11, 25, 15, stl[2])
    c.px(24, 12, stl[5])
    c.vline(25, 13, 23, stl[3])  # connecting iron pitman crank rod down to treadle

    # 3/4 Cedar Box Side Panels & Four Sturdy Trestle Legs (x=6..24, y=13..27)
    # Left & right leg posts
    c.rect(6, 11, 8, 27, dwd[0])
    c.vline(6, 12, 26, ced[4])
    c.vline(7, 12, 26, wod[3])
    c.rect(22, 11, 24, 27, dwd[0])
    c.vline(22, 12, 26, wod[3])
    c.vline(23, 12, 26, wod[2])

    # Front cedar apron board (x=8..22, y=16..21)
    c.hline(7, 23, 16, ced[5])  # sunlit front hopper lip
    c.rect(8, 17, 22, 21, wod[3])
    c.hline(8, 22, 19, dwd[2])  # plank seam
    c.rect(9, 22, 21, 24, cha[3])  # golden grain chute pile beneath drum
    c.hline(11, 19, 22, org[4])

    # Front Angled Wooden Foot-Treadle Pedal Board (x=10..21, y=24..28)
    c.rect(10, 24, 21, 28, dwd[1])
    c.rect(11, 24, 20, 26, flw[4])
    for sx in range(12, 20, 2):
        c.vline(sx, 24, 26, flw[2])  # slatted treadle cleats
    c.hline(11, 20, 24, ced[5])

    # Fresh golden rice sheaf resting across left feed rest (x=2..8, y=13..18)
    c.line(2, 17, 8, 13, yel[5])
    c.line(2, 18, 8, 14, cha[6])
    c.line(3, 18, 9, 14, org[4])
    c.px(5, 16, red[2])  # tied sheaf twine

    # --- 3) Large Round Woven Grain Basket Overflowing with Golden Rice (x=31..45, y=12..26) ---
    # Basket shadow
    c.ellipse(38.0, 25.5, 7.0, 2.2, dwd[0])
    # Woven cylindrical straw/bamboo basket body (x=32..44, y=16..25)
    c.rect(32, 16, 44, 24, dwd[1])
    c.hline(33, 43, 25, dwd[1])
    for by in range(17, 25):
        for bx in range(33, 44):
            rel = (bx - 38.0) / 6.0
            weave = (bx + by) % 2 == 0
            if rel < -0.3:
                col = cha[6] if weave else yel[3]
            elif rel < 0.35:
                col = cha[5] if weave else cha[3]
            else:
                col = cha[3] if weave else wod[2]
            c.px(bx, by, col)
    # Thick braided bamboo rim of basket (y=15..17)
    c.hline(32, 44, 16, cha[6])
    c.hline(33, 43, 17, dwd[2])
    # Mounded 3/4 Dome of Gleaming Golden Threshed Rice Grain (x=33..43, y=12..16)
    c.ellipse(38.0, 15.0, 5.2, 3.0, org[3])
    c.ellipse(37.5, 14.5, 4.2, 2.3, org[4])
    c.ellipse(36.8, 14.0, 2.8, 1.5, yel[5])
    for gx, gy, gc in ((35, 15, org[5]), (38, 13, yel[5]), (39, 15, cha[7]), (41, 15, org[3])):
        c.px(gx, gy, gc)

    # --- 4) Traditional U-Shaped Bamboo Winnowing Basket (Mi 箕, x=25..35, y=19..28) ---
    # Open front scoop facing down-left, rounded woven back at upper-right
    c.ellipse(30.5, 24.0, 5.0, 3.8, dwd[1])
    c.ellipse(30.5, 23.8, 4.2, 3.0, cha[5])
    # Open flat scoop mouth on front-left (x=26..30, y=22..27)
    c.rect(26, 22, 30, 26, yel[3])
    for wy in range(22, 27):
        for wx in range(27, 34):
            if c.get_alpha(wx, wy) > 0:
                c.px(wx, wy, yel[4] if (wx + wy) % 2 == 0 else cha[6])
    # Dark bent-wood rim & traditional crimson cherry-bark corner bindings on winnowing scoop
    c.hline(27, 33, 21, dwd[2])
    c.hline(27, 33, 27, dwd[1])
    c.vline(34, 22, 26, dwd[1])
    c.rect(26, 21, 27, 22, red[3])  # upper-left cherry-bark lip wrap
    c.rect(26, 26, 27, 27, red[2])  # lower-left cherry-bark lip wrap
    # Small golden pile of winnowed rice kernels inside scoop
    c.ellipse(30.5, 24.2, 2.3, 1.5, org[4])
    c.px(30, 24, yel[5])
    c.px(31, 24, org[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-vil-hay (3x3 = 48x48, Class A)
# 원뿔 모양으로 높이 쌓은 짚단(와라즈미)
# Tall conical bundled golden rice-straw stack tied neatly around a central timber pole.
# ---------------------------------------------------------------------------
def make_vil_hay() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stn = R["stone"]
    mos = R["moss"]
    lwn = R["lawn"]
    grn = R["green"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Raised Log Damp-Proof Platform (x=6..42, y=39..46) ---
    c.ellipse(23.5, 44.0, 17.5, 2.8, asp[0])
    # Mossy corner support stones under log grill (x=9..13, x=34..38, y=41..44)
    for sx0 in (9, 34):
        c.rect(sx0, 41, sx0 + 4, 44, stn[1])
        c.rect(sx0 + 1, 41, sx0 + 3, 43, stn[3])
        c.px(sx0 + 1, 41, mos[3])
    # Crossed horizontal cedar base logs keeping straw dry (x=8..39, y=40..43)
    c.rect(8, 40, 39, 42, dwd[1])
    c.hline(9, 38, 40, wod[4])
    c.hline(9, 38, 41, wod[2])
    # Round cut log end-grain circles facing front along y=41..44
    for lx in (11, 16, 21, 26, 31, 36):
        c.rect(lx, 41, lx + 2, 43, dwd[1])
        c.rect(lx, 41, lx + 1, 42, ced[5] if lx < 25 else ced[4])

    # Small grass tufts around base stones
    paint_leaf_puff(c, 7, 43, 2, 1, [fol[0], grn[1], lwn[2], lwn[4], grn[5]], seed=14)
    paint_leaf_puff(c, 40, 43, 2, 1, [fol[0], grn[1], lwn[2], lwn[3], lwn[5]], seed=29)

    # --- 2) Central Timber Pole (Shinboku, x=22..25, y=2..44) ---
    c.rect(22, 2, 25, 9, dwd[0])
    c.vline(22, 3, 8, ced[5])
    c.vline(23, 3, 8, ced[4])
    c.vline(24, 3, 8, wod[3])
    c.hline(22, 24, 2, ced[6])  # 3/4 cut top end of central timber pole
    # Base of central pole glimpsed beneath bottom straw skirt
    c.rect(22, 41, 25, 44, dwd[1])
    c.vline(23, 41, 44, wod[3])

    # --- 3) 4-Tier Conical Bundled Golden Rice-Straw Stack (Warazumi, x=7..40, y=6..41) ---
    # Tier definitions: (y_start, y_end, half_w_top, half_w_bot, cinch_y)
    tiers = [
        (33, 40, 14.0, 16.5, 36),  # Bottom tier 4 (painted bottom-up or top-down with overhang)
        (25, 33, 11.2, 14.5, 29),  # Mid-lower tier 3
        (18, 25, 8.2, 11.8, 21),   # Mid-upper tier 2
        (12, 18, 5.2, 8.8, 15),    # Upper shoulder tier 1
        (6, 13, 2.2, 5.8, 9),      # Steep conical straw rain-cap (waraboshi)
    ]

    cx = 23.5
    for t_idx, (y0, y1, hw0, hw1, cinch_y) in enumerate(tiers):
        span_y = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            t = (y - y0) / float(span_y)
            hw = hw0 * (1.0 - t) + hw1 * t
            # Slight pinch at braided rope cinch band
            if y == cinch_y:
                hw -= 0.4
            x_left = int(round(cx - hw))
            x_right = int(round(cx + hw))

            for x in range(x_left, x_right + 1):
                rel_x = (x - cx) / max(1.0, hw)  # -1.0 (lit left) .. +1.0 (shaded right)
                h = hhash(x, y, 70 + t_idx * 13)

                # Ragged multi-toothed straw fringe overhanging at bottom row of each tier!
                if y == y1:
                    if (x + t_idx) % 3 == 0:
                        # Deep overhang shadow cast onto the tier below
                        c.px(x, y, dwd[1] if rel_x > 0 else cha[2])
                        continue
                    c.px(x, y, yel[4] if rel_x < -0.1 else (cha[5] if rel_x < 0.4 else cha[2]))
                    if y + 1 <= 41:
                        c.px(x, y + 1, dwd[1] if rel_x > 0.1 else cha[2])
                    continue

                # Outer silhouette crisp dark/warm edge
                if x == x_left:
                    c.px(x, y, cha[5] if rel_x < 0 else cha[2])
                    continue
                if x == x_right:
                    c.px(x, y, dwd[1])
                    continue

                # Horizontal braided straw cinch rope (wara-nawa)
                if y == cinch_y:
                    rope_knot = abs(x - int(cx)) <= 1
                    if rope_knot:
                        c.px(x, y, org[4] if x <= cx else cha[3])
                    else:
                        twist = (x + t_idx) % 2 == 0
                        if rel_x < 0.0:
                            c.px(x, y, org[4] if twist else cha[4])
                        else:
                            c.px(x, y, cha[4] if twist else dwd[2])
                    continue

                # Vertical bundled straw stalks & bundle crevices
                bundle_seam = ((x - x_left) % 4 == 0) and (y > y0 + 1)
                if bundle_seam:
                    col = cha[4] if rel_x < -0.25 else (cha[2] if rel_x < 0.35 else dwd[1])
                else:
                    # Smooth 3/4 cylindrical-conical top-left lighting across golden straw
                    lit = -rel_x * 0.75 + (1.0 - t) * 0.22 + ((h % 7) - 3) * 0.04
                    if lit > 0.52:
                        col = yel[5]
                    elif lit > 0.25:
                        col = cha[7] if (x + y) % 2 == 0 else yel[4]
                    elif lit > -0.02:
                        col = yel[3] if h % 3 == 0 else cha[6]
                    elif lit > -0.32:
                        col = cha[5] if h % 2 == 0 else org[3]
                    else:
                        col = cha[3] if h % 3 != 0 else yel[1]
                c.px(x, y, col)

    # Top bindings tightly wrapping waraboshi straw cap to central pole (y=6..7)
    c.hline(21, 26, 7, org[3])
    c.px(22, 7, cha[7])

    # --- 4) Leaning Wooden 3-Prong Hay Fork on Right Flank (x=37..43, y=21..44) ---
    c.line(42, 43, 38, 24, flw[4])
    c.line(43, 43, 39, 24, dwd[1])
    # Wooden fork crossbar & 3 upturned wooden tines at top (y=20..24)
    c.hline(36, 40, 24, wod[3])
    for tx in (36, 38, 40):
        c.vline(tx, 20, 23, ced[5] if tx < 40 else ced[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-vil-fenc (3x2 = 48x32, Class A)
# 시골 농가 대나무·통나무 엮은 울타리
# Rustic hand-lashed countryside bamboo and sapling farm boundary fence.
# ---------------------------------------------------------------------------
def make_vil_fenc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    yel = R["yellow"]
    cha = R["cha"]
    mid = R["midori"]
    mos = R["moss"]
    lwn = R["lawn"]
    grn = R["green"]
    fol = R["foliage"]
    stn = R["stone"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow, Fieldstones & Organic Roadside Grass Tufts (y=25..30) ---
    c.rect(3, 27, 44, 29, asp[0])
    # Small mossy fieldstones wedged at post bases
    for sx, sy in ((8, 26), (15, 27), (31, 26), (38, 27)):
        c.rect(sx, sy, sx + 2, sy + 2, stn[1])
        c.px(sx, sy, stn[4])
        c.px(sx + 1, sy, mos[3])

    # --- 2) Woven Sapling Verticals & Diagonal Split-Bamboo Lattice (x=2..45, y=8..25) ---
    # Vertical rustic cured-bamboo & sapling pickets between the 4 main log posts
    picket_xs = [9, 11, 13, 15, 21, 23, 25, 27, 33, 35, 37, 39]
    for idx_p, px_i in enumerate(picket_xs):
        top_p = 8 + (idx_p % 2)
        is_green_bamboo = (idx_p % 3 == 0)
        c_hi = mid[5] if is_green_bamboo else yel[4]
        c_sh = mid[2] if is_green_bamboo else cha[4]
        c.px(px_i, top_p - 1, yel[5] if not is_green_bamboo else mid[6])  # cut tip
        c.vline(px_i, top_p, 25, c_hi)
        if idx_p % 2 == 0:
            c.vline(px_i + 1, top_p + 1, 25, dwd[1])
        else:
            c.px(px_i, 14, c_sh)
            c.px(px_i, 20, c_sh)

    # Diagonal rustic split-bamboo cross-braces across each of the 3 bays
    for bx0, bx1 in ((8, 15), (20, 27), (32, 39)):
        c.line(bx0, 11, bx1, 23, cha[6])
        c.line(bx0, 23, bx1, 11, yel[3])

    # --- 3) Three Horizontal Seasoned-Bamboo Double Rails (y=10..11, y=16..17, y=22..23) ---
    for ry, is_cured in ((10, False), (16, True), (22, False)):
        for x in range(2, 46):
            node = (x % 7 == (ry % 5))
            if is_cured:
                top_c = yel[4] if not node else cha[4]
                bot_c = cha[5] if not node else dwd[2]
            else:
                top_c = mid[6] if not node else cha[6]
                bot_c = mid[3] if not node else mid[1]
            c.px(x, ry, top_c)
            c.px(x, ry + 1, bot_c)
        # Hollow bamboo cut ends at x=2 and x=45
        c.vline(2, ry, ry + 1, yel[5])
        c.vline(45, ry, ry + 1, dwd[2])

    # --- 4) Four Sturdy Charred-Base Cedar Log Posts with 3/4 Cut End-Grain Tops ---
    post_xs = [4, 16, 28, 40]
    for p_idx, px0 in enumerate(post_xs):
        top_y = 6 if p_idx % 2 == 0 else 5
        # Post shaft (px0..px0+3, top_y+2..28)
        c.rect(px0, top_y + 1, px0 + 3, 28, dwd[0])
        for py in range(top_y + 2, 28):
            # Traditional yakisugi charred preservative bottom (y=24..27)
            if py >= 24:
                c.px(px0, py, kur[2])
                c.px(px0 + 1, py, kur[1])
                c.px(px0 + 2, py, kur[0])
            else:
                c.px(px0, py, wod[4])
                c.px(px0 + 1, py, ced[3] if (py + p_idx) % 4 != 0 else wod[3])
                c.px(px0 + 2, py, wod[2])

        # Crisp 3/4 oval cut wood end-grain top face (y=top_y..top_y+2)
        c.hline(px0, px0 + 3, top_y, dwd[1])
        c.hline(px0, px0 + 2, top_y + 1, ced[6])
        c.px(px0 + 1, top_y, ced[5])
        c.px(px0 + 2, top_y, ced[5])
        c.px(px0 + 3, top_y + 1, ced[4])
        c.hline(px0, px0 + 3, top_y + 2, dwd[2])

        # Black palm-hemp twine (shuro-nawa) cross-lashings binding rails to posts!
        for ry in (10, 16, 22):
            c.rect(px0, ry, px0 + 3, ry + 1, kur[0])
            c.px(px0 + 1, ry, kur[3])
            c.px(px0 + 2, ry + 1, kur[2])

    # Crisp black shuro-nawa knots on intermediate bamboo intersections
    for kx in (12, 24, 36):
        for ky in (10, 16, 22):
            c.px(kx, ky, kur[0])
            c.px(kx, ky + 1, kur[1])

    # Organic irregular clustered grass tufts hugging front of fence posts (y=26..29)
    for gx, sd in ((5, 31), (18, 37), (29, 43), (42, 53)):
        paint_leaf_puff(c, gx, 27, 3, 2, [fol[0], grn[1], mid[3], lwn[4], grn[5]], seed=sd)

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-vil-tea (4x2 = 64x32, Class B)
# 계단식 녹차밭 둥근 차나무 이랑 군락
# Lush manicured curved rows of vibrant emerald Japanese green-tea bushes.
# ---------------------------------------------------------------------------
def make_vil_tea() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    yel = R["yellow"]
    asp = R["asphalt"]

    def curve_offset(x: int) -> float:
        # Gentle sweeping S-terrace contour across 64px width
        return 2.2 * math.sin((x - 6) * math.pi / 32.0)

    # --- 1) Terraced Red-Loam Soil Furrow & Front Mossy Dry-Stone Terrace Retaining Wall ---
    for x in range(2, 62):
        cy_shift = int(round(curve_offset(x)))
        # Upper-to-lower furrow soil bed (y=12..29)
        y_top_soil = max(8, 12 + cy_shift)
        y_bot_wall = min(30, 28 + (cy_shift // 2))
        for y in range(y_top_soil, y_bot_wall + 1):
            if y >= y_bot_wall - 2:
                # Front rustic dry-stone & earth terrace kerb
                is_joint = (x % 5 == (y % 2) * 2)
                if is_joint:
                    c.px(x, y, sol[0])
                elif (x + y) % 7 == 0:
                    c.px(x, y, mos[2])
                else:
                    c.px(x, y, stn[3] if y == y_bot_wall - 2 else stn[1])
            else:
                # Rich dark loamy tea-garden soil furrow between rear and front hedges
                c.px(x, y, sol[1] if (x + y) % 3 != 0 else ear[0])
        if y_bot_wall + 1 < 32:
            c.px(x, y_bot_wall + 1, asp[0])

    # --- 2) Upper Terraced Curved Tea-Bush Hedge Row (Organic Multi-Lobed Leaf Clusters) ---
    rear_shades = [fol[0], grn[1], grn[2], lwn[4], grn[5]]
    rear_centers = [6, 10, 15, 20, 25, 30, 35, 40, 45, 50, 54, 58]
    # Dark under-canopy shadow cast onto inter-row soil furrow
    for idx_r, rcx in enumerate(rear_centers):
        rcy = int(round(9.5 + curve_offset(rcx)))
        c.ellipse(rcx, rcy + 5, 4.2, 1.8, sol[0])
    # Sculpted overlapping multi-lobed leaf puffs forming the upper tea row
    for idx_r, rcx in enumerate(rear_centers):
        rcy = int(round(8.8 + curve_offset(rcx)))
        rx_p = 4 + (idx_r % 2)
        ry_p = 4 if idx_r % 3 != 0 else 5
        paint_leaf_puff(c, rcx, rcy, rx_p, ry_p, rear_shades, seed=101 + idx_r * 11)

    # Secondary smaller top-left sprout puffs breaking up the upper crown rhythm
    for idx_r in range(0, len(rear_centers), 2):
        rcx = rear_centers[idx_r] - 1
        rcy = int(round(6.8 + curve_offset(rcx)))
        paint_leaf_puff(c, rcx, rcy, 3, 2, [grn[1], grn[2], lwn[3], lwn[5], grn[5]], seed=210 + idx_r * 7)

    # --- 3) Narrow Walkable Loam Furrow Glimpse & Cast Shadow Between Rows ---
    for x in range(4, 60):
        fy = int(round(14.5 + curve_offset(x)))
        c.px(x, fy, sol[0])
        if 6 <= x <= 57 and x % 4 != 0:
            c.px(x, fy + 1, ear[1] if x % 3 == 0 else sol[2])

    # --- 4) Front Lower Curved Tea-Bush Hedge Row (Rich Emerald Multi-Lobed Puffs) ---
    front_shades = [fol[0], fol[1], grn[2], grn[4], lwn[5]]
    front_centers = [5, 9, 14, 19, 24, 29, 34, 39, 44, 49, 54, 59]
    for idx_f, fcx in enumerate(front_centers):
        fcy = int(round(20.5 + curve_offset(fcx) * 0.75))
        c.ellipse(fcx, fcy + 5, 4.4, 1.6, fol[0])

    for idx_f, fcx in enumerate(front_centers):
        fcy = int(round(19.8 + curve_offset(fcx) * 0.75))
        rx_p = 4 + ((idx_f + 1) % 2)
        ry_p = 5 if idx_f % 2 == 0 else 4
        paint_leaf_puff(c, fcx, fcy, rx_p, ry_p, front_shades, seed=305 + idx_f * 13)

    # Tender bright spring shincha (young tea-leaf buds) clustered on sunlit upper-left crowns
    for idx_f in range(len(front_centers)):
        fcx = front_centers[idx_f] - 1
        fcy = int(round(17.2 + curve_offset(fcx) * 0.75))
        paint_leaf_puff(
            c, fcx, fcy, 2 + (idx_f % 2), 2,
            [grn[2], grn[3], lwn[4], grn[5], fol[6]],
            seed=411 + idx_f * 17,
        )
        # Occasional tiny pale yellow-green tender bud tip
        if idx_f % 3 == 1:
            c.px(fcx - 1, fcy - 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-vil-pers (3x2 = 48x32, Class A)
# 처마 밑 주황빛 곶감(호시가키) 건조 틀
# Wooden farmhouse frame hung with neat glowing rows of drying orange persimmons.
# ---------------------------------------------------------------------------
def make_vil_pers() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    org = R["orange"]
    aka = R["aka"]
    brk = R["brick"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]
    mid = R["midori"]
    mos = R["moss"]
    grn = R["green"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Wooden Trestle Feet (y=25..30) ---
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # Rear low wooden stretcher beam stabilizing drying rack (x=6..41, y=24..25)
    c.hline(6, 41, 24, wod[3])
    c.hline(6, 41, 25, dwd[1])

    # Left & Right 3/4 Timber Trestle Shoe Sleepers (x=3..9 and x=38..44, y=26..29)
    for sx0, lit_s in ((3, True), (38, False)):
        c.rect(sx0, 26, sx0 + 6, 29, dwd[0])
        c.hline(sx0 + 1, sx0 + 5, 26, ced[5] if lit_s else ced[3])
        c.hline(sx0 + 1, sx0 + 5, 27, wod[3] if lit_s else wod[2])

    # --- 2) Twin Upright Farmhouse Cedar Posts & Bamboo Hanging Bars ---
    for px0, lit_p in ((5, True), (40, False)):
        c.rect(px0, 6, px0 + 2, 28, dwd[0])
        c.vline(px0, 6, 27, ced[4] if lit_p else wod[3])
        c.vline(px0 + 1, 6, 27, wod[3] if lit_p else wod[2])
        # Diagonal knee braces under eaves
        if lit_p:
            c.line(8, 11, 11, 7, wod[4])
        else:
            c.line(39, 11, 36, 7, wod[2])

    # Twin horizontal seasoned bamboo hanging poles beneath eaves (y=8 and y=10)
    c.hline(7, 40, 8, mid[5])
    c.hline(7, 40, 9, dwd[1])
    c.hline(7, 40, 10, yel[4])

    # --- 3) 3/4 Sloped Weathered Cedar-Shingle Protective Mini-Eave Roof (x=2..45, y=2..7) ---
    # Clear 3/4 top shingle plane (y=2..5) + dark front fascia & eave shadow (y=6..7)
    c.hline(4, 43, 2, dwd[1])
    c.hline(4, 42, 3, ced[6])  # bright sunlit cedar ridge beam
    for ry in (4, 5):
        x0 = 3 if ry == 4 else 2
        x1 = 44 if ry == 4 else 45
        for rx in range(x0, x1 + 1):
            if (rx - 2) % 4 == 0:
                c.px(rx, ry, wod[2])  # shingle seam
            else:
                c.px(rx, ry, ced[4] if rx < 32 else ced[3])
    c.hline(2, 45, 6, wod[2])
    c.hline(3, 44, 7, dwd[0])  # crisp eave overhang shadow

    # --- 4) 8 Vertical Twisted-Straw Strings of Glowing Orange Hoshigaki Persimmons ---
    string_xs = [10, 14, 18, 22, 26, 30, 34, 37]
    for s_idx, sx in enumerate(string_xs):
        stagger = s_idx % 2
        # Twisted straw string from bamboo bar (y=8) down to bottom fruit (y=25)
        c.vline(sx, 8, 24 + stagger, yel[3] if s_idx % 2 == 0 else cha[5])
        c.px(sx, 8, yel[5])  # knot over bamboo pole

        # 3 plump peeled persimmons hung along each cord
        for f_idx, base_fy in enumerate((11, 16, 21)):
            fy = base_fy + stagger
            # Skip lowest middle-right fruit where harvest basket sits in front
            if f_idx == 2 and sx in (30, 34):
                continue
            # Dark dried 4-lobed persimmon calyx cap at top (sx-1..sx+1, fy)
            c.hline(sx - 1, sx + 1, fy, dwd[1])
            c.px(sx, fy, mos[1])
            # Plump 3x3 glowing orange persimmon body (fy+1..fy+3)
            c.rect(sx - 1, fy + 1, sx + 1, fy + 2, org[3])
            c.px(sx - 1, fy + 1, org[5])        # bright top-left sunlit orange gleam
            c.px(sx, fy + 1, org[4])
            c.px(sx + 1, fy + 1, aka[4])
            c.px(sx - 1, fy + 2, org[4])
            c.px(sx + 1, fy + 2, brk[3])        # rich warm terracotta right shade
            # Tapered sweet tip at fy+3 (with subtle powdery white sugar bloom on cured bottom row)
            if f_idx == 2 and s_idx in (1, 4):
                c.px(sx, fy + 2, crm[5])
            c.px(sx, fy + 3, org[2] if f_idx < 2 else red[2])

    # --- 5) Woven Bamboo Basket of Fresh Harvested Persimmons Under Rack (x=28..38, y=22..29) ---
    c.ellipse(33.0, 27.5, 5.2, 1.8, dwd[0])
    c.rect(29, 25, 37, 28, dwd[1])
    for bx in range(29, 38):
        c.px(bx, 25, cha[6] if bx % 2 == 0 else yel[3])
        c.px(bx, 26, cha[5] if bx % 2 == 1 else cha[3])
        c.px(bx, 27, wod[3])
    # Heaped fresh bright-orange persimmons inside basket (y=22..25)
    for fx, fy in ((30, 24), (32, 23), (34, 24), (36, 24)):
        c.rect(fx, fy, fx + 1, fy + 1, org[4])
        c.px(fx, fy, org[5])
        c.px(fx + 1, fy, grn[3])  # fresh green leafy calyx

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-vil-tool (3x2 = 48x32, Class A)
# 괭이·낫·삿갓·도롱이 걸린 농기구 거치대
# Timber farm shed rack holding iron hoes, sickles, bamboo rain-hat, and straw cloak.
# ---------------------------------------------------------------------------
def make_vil_tool() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]
    stw = R["straw"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & 3/4 Slatted Timber Tool Rack Frame (x=3..44, y=3..29) ---
    c.rect(3, 27, 44, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # 3/4 Bottom Slatted Baseboard Tray & Shoe Feet (x=4..43, y=23..28)
    c.rect(4, 24, 43, 28, dwd[0])
    c.rect(5, 24, 42, 26, wod[2])
    c.hline(5, 42, 24, ced[4])
    c.hline(5, 42, 27, dwd[1])
    # Shoe feet at left (x=4..7) & right (x=40..43)
    c.rect(4, 25, 7, 29, dwd[1])
    c.px(5, 25, ced[5])
    c.rect(40, 25, 43, 29, dwd[0])
    c.px(41, 25, ced[3])

    # Slatted Dark-Wood Backboard & Twin Peg Rails (x=6..41, y=6..24)
    # Two horizontal peg-board crossbars (y=8..10 and y=16..18) with open shed gaps
    for ry in (8, 16):
        c.rect(6, ry, 41, ry + 2, dwd[1])
        c.hline(6, 41, ry, wod[4])
        c.hline(6, 41, ry + 1, wod[3])
    # Vertical back slats stabilizing rack at x=15..16, x=24..25, x=33..34
    for vx in (15, 24, 33):
        c.vline(vx, 6, 24, wod[2])
        c.vline(vx + 1, 6, 24, dwd[1])

    # Twin Heavy Cedar Side Uprights (x=4..6 and x=41..43, y=5..27)
    c.rect(4, 5, 6, 27, dwd[0])
    c.vline(4, 5, 26, ced[5])
    c.vline(5, 5, 26, wod[3])
    c.rect(41, 5, 43, 27, dwd[0])
    c.vline(41, 5, 26, wod[3])
    c.vline(42, 5, 26, wod[2])

    # 3/4 Top Plank Ledge Rooflet (x=3..44, y=3..6)
    c.rect(3, 3, 44, 6, dwd[0])
    c.hline(4, 42, 3, ced[6])   # sunlit top-left arris
    c.hline(4, 43, 4, ced[4])   # 3/4 top board plane
    c.hline(4, 43, 5, wod[3])   # front board edge

    # --- 2) Left Section: Forged Iron Hoes (Kuwa & 3-Prong Bitchu-guwa, x=7..18, y=7..27) ---
    # Tool 1: Broad Iron Paddy Hoe (Kuwa, x=7..12, blade resting in bottom tray y=21..26)
    c.vline(9, 7, 23, flw[5])   # smooth white-oak shaft
    c.vline(10, 7, 23, ced[3])
    c.px(9, 9, cha[6])          # wooden peg
    # Angled 3/4 forged steel hoe blade at bottom (x=7..12, y=21..26)
    c.rect(7, 22, 12, 26, stl[1])
    c.rect(8, 22, 11, 25, stl[3])
    c.hline(8, 11, 22, stl[4])
    c.hline(7, 11, 26, stl[6])  # glinting sharpened hoe cutting edge

    # Tool 2: Three-Pronged Iron Fork-Hoe (Bitchu-guwa, x=13..18, hung head-up y=7..26)
    c.vline(15, 11, 26, flw[4])
    c.vline(16, 11, 26, wod[3])
    # Heavy forged iron socket & 3 gleaming steel tines at top (x=13..18, y=7..12)
    c.hline(13, 18, 8, stl[2])
    c.hline(13, 18, 7, stl[4])
    for tx in (13, 15, 18):
        c.vline(tx, 8, 12, stl[5] if tx < 18 else stl[3])
    c.px(13, 12, whi[6])
    c.px(15, 12, whi[6])

    # --- 3) Center Section: Paired Curved Iron Harvesting Sickles (Kama, x=19..25, y=8..23) ---
    for ky_top in (8, 15):
        # Wooden peg & short oak sickle handle (x=20..21, ky_top+2..ky_top+7)
        c.px(20, ky_top + 1, cha[6])
        c.vline(20, ky_top + 2, ky_top + 7, flw[5])
        c.vline(21, ky_top + 2, ky_top + 7, flw[3])
        # Crescent-curved blue-steel sickle blade sweeping right from top of handle
        blade = [
            (21, ky_top + 1, stl[4]),
            (22, ky_top, stl[5]),
            (23, ky_top, stl[6]),
            (24, ky_top + 1, stl[5]),
            (25, ky_top + 2, stl[4]),
            (22, ky_top + 1, whi[5]),  # razor inner bevel
            (23, ky_top + 1, stl[3]),
        ]
        for bx, by, bc in blade:
            c.px(bx, by, bc)

    # --- 4) Right Section: Shaggy Straw Rain-Cloak (Mino) & Bamboo Rain-Hat (Sugegasa) ---
    # Shaggy woven straw rain-cloak (mino, x=26..37, y=10..25) draped from peg
    c.hline(29, 34, 10, dwd[2])  # braided collar neckband on peg
    c.hline(30, 33, 9, cha[6])
    mino_tiers = [
        (11, 15, 28, 35),
        (15, 20, 27, 36),
        (20, 25, 26, 37),
    ]
    for mt_idx, (my0, my1, mx0, mx1) in enumerate(mino_tiers):
        for my in range(my0, my1 + 1):
            for mx in range(mx0, mx1 + 1):
                if my == my1 and (mx + mt_idx) % 2 == 1:
                    c.px(mx, my, dwd[1])  # layered tier shadow notch
                    continue
                rel = (mx - mx0) / max(1.0, float(mx1 - mx0))
                if (mx - mx0) % 3 == 0:
                    col = cha[3] if rel < 0.6 else dwd[2]
                elif rel < 0.35:
                    col = yel[4] if (mx + my) % 2 == 0 else cha[6]
                elif rel < 0.70:
                    col = cha[5] if (mx + my) % 2 == 0 else stw[3]
                else:
                    col = cha[3]
                c.px(mx, my, col)

    # Round Conical Woven Bamboo Rain-Hat (Sugegasa, x=31..41, y=5..15) hung at 3/4 tilt
    hat_cx, hat_cy = 36.0, 10.0
    c.ellipse(hat_cx, hat_cy, 5.2, 4.8, dwd[1])
    for hy in range(5, 16):
        for hx in range(31, 42):
            dx = (hx - hat_cx) / 4.6
            dy = (hy - hat_cy) / 4.2
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if 0.80 <= r <= 1.0:
                    col = cha[5] if (dx + dy) < 0 else cha[3]  # bamboo rim ring
                elif 0.44 <= r <= 0.56 and (hx + hy) % 2 == 0:
                    col = org[3]  # inner concentric hoop stitch
                else:
                    lit = -dx * 0.6 - dy * 0.6
                    if lit > 0.25:
                        col = yel[5]
                    elif lit > -0.15:
                        col = yel[4] if (hx + hy) % 2 == 0 else cha[7]
                    else:
                        col = cha[5]
                c.px(hx, hy, col)
    # Central conical peak & red tying cord on sugegasa
    c.px(36, 10, yel[5])
    c.px(35, 10, red[3])
    c.px(36, 9, red[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-vil-path (4x2 = 64x32, Class C, decal=True)
# 논두렁 좁은 흙길·나무 널빤지 다리(바닥)
# Walkable narrow grassy paddy embankment footpath bridged by two weathered planks.
# ---------------------------------------------------------------------------
def make_vil_path() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ear = R["earth"]
    sol = R["soil"]
    cha = R["cha"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    stn = R["stone"]
    mos = R["moss"]
    gls = R["glass"]
    tel = R["teal"]
    lwn = R["lawn"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    stl = R["steel"]
    whi = R["white"]
    ink = R["ink"]

    # --- 1) Organic Walkable Paddy Embankment Earth Footpath (Left x=1..25, Right x=38..62) ---
    for x in range(1, 63):
        if 26 <= x <= 37:
            continue  # central irrigation ditch cut
        # Gentle organic wave along the rural footpath
        wob = int(round(1.0 * math.sin(x * 0.18)))
        end_taper = 2 if (x <= 2 or x >= 61) else (1 if (x in (3, 60)) else 0)
        y_top = 5 + wob + end_taper
        y_bot = 26 + wob - end_taper

        for y in range(y_top, y_bot + 1):
            h = hhash(x, y, 91)
            if y >= y_bot - 1:
                # 3/4 front earth embankment lip shadow
                c.px(x, y, sol[0] if y == y_bot else sol[1])
            elif y <= y_top + 3 or y >= y_bot - 4:
                # Grassy shoulder base under turf puffs
                c.px(x, y, lwn[1] if h % 2 == 0 else mid[2])
            else:
                # Sun-baked compacted brown dirt footpath (y ~ 9..21)
                dist_mid = abs(y - (15.5 + wob))
                if dist_mid < 2.2:
                    col = ear[4] if h % 4 != 0 else ear[5]  # worn pale center footpath track
                elif dist_mid < 4.2:
                    col = ear[3] if h % 3 != 0 else ear[2]
                else:
                    col = sol[3] if h % 2 == 0 else ear[1]
                # Embedded small footpath pebbles
                if h % 29 == 0:
                    col = stn[4]
                elif h % 31 == 0:
                    col = sol[1]
                c.px(x, y, col)

    # --- 2) Irregular Multi-Lobed Grassy Shoulder Puffs Along Both Sides of Embankment ---
    grass_shades = [fol[0], grn[1], lwn[2], lwn[4], grn[5]]
    for gx in (4, 8, 13, 18, 23, 40, 45, 50, 55, 59):
        wob = int(round(1.0 * math.sin(gx * 0.18)))
        # Upper grassy bank puffs
        paint_leaf_puff(c, gx, 7 + wob, 3, 2, grass_shades, seed=500 + gx)
        # Lower 3/4 grassy embankment puffs
        paint_leaf_puff(c, gx, 23 + wob, 3, 2, grass_shades, seed=600 + gx)

    # Tiny wild white clover & yellow dandelion specks in grass borders
    for fx, fy, fc in (
        (6, 7, whi[6]), (15, 6, yel[5]), (21, 23, whi[6]),
        (43, 7, yel[5]), (52, 24, whi[6]), (57, 8, whi[5]),
    ):
        c.px(fx, fy, fc)

    # --- 3) Central Narrow Paddy Irrigation Ditch (Suiro, x=25..38, y=2..29) ---
    for y in range(2, 30):
        # Irregular organic top/bottom fade of ditch decal
        if (y == 2 or y == 29) and y % 2 == 0:
            x_d0, x_d1 = 27, 36
        else:
            x_d0, x_d1 = 25, 38
        for x in range(x_d0, x_d1 + 1):
            if x <= 26 or x >= 37:
                # Mossy river-stone ditch retaining walls
                stone_seg = (y // 4) % 2
                if y % 4 == 0:
                    c.px(x, y, stn[0])
                elif (x + y) % 5 == 0:
                    c.px(x, y, mos[3] if x <= 26 else mos[2])
                else:
                    c.px(x, y, stn[3] if (x == 26 or stone_seg == 0) else stn[2])
            else:
                # Clear flowing dark-cyan irrigation creek water
                h = hhash(x, y, 123)
                if x == 27:
                    col = gls[1]  # bank shadow on water
                elif (y + x * 2) % 7 == 0 and x in (29, 32, 34):
                    col = gls[5]  # rippling water highlight streak
                elif h % 4 == 0:
                    col = tel[3]
                else:
                    col = gls[2] if x < 34 else gls[3]
                c.px(x, y, col)

    # Bamboo water conduit pipe mouth jutting slightly at upper ditch (x=31..32, y=2..4)
    c.rect(31, 2, 32, 4, mid[4])
    c.px(31, 5, whi[6])

    # --- 4) Two Thick Weathered Timber Planks Bridging the Ditch (x=20..43) ---
    # Cast shadow of the two planks across the ditch water & earth banks
    for py_s in (15, 22):
        for sx in range(20, 44):
            if 27 <= sx <= 36:
                c.px(sx, py_s, ink[0])
            else:
                c.px(sx, py_s, sol[0])

    # Plank 1 (upper plank: y=9..14) and Plank 2 (lower plank: y=16..21), leaving 1px water gap at y=15
    plank_defs = [
        (9, 14, 20, 43, 1),
        (16, 21, 19, 44, 2),
    ]
    for py0, py1, px0, px1, p_seed in plank_defs:
        for y in range(py0, py1 + 1):
            for x in range(px0, px1 + 1):
                # Slight rustic weathered notch at plank corners
                if (x == px0 or x == px1) and (y == py0 or y == py1):
                    continue
                h = hhash(x, y, 180 + p_seed * 19)
                if y == py1:
                    # 3/4 front vertical thickness face of timber plank
                    col = dwd[1] if (x + p_seed) % 4 != 0 else dwd[0]
                elif y == py0:
                    # Sunlit top-left arris bevel of plank
                    col = ced[6] if x < 38 else ced[5]
                elif x == px0:
                    col = ced[5]
                elif x == px1:
                    col = wod[2]
                else:
                    # Weathered horizontal wood-grain streaks across 3/4 top plank surface
                    if (y == py0 + 2 and (x + p_seed * 3) % 5 != 0):
                        col = wod[3]
                    elif h % 6 == 0:
                        col = flw[4]
                    elif h % 5 == 1:
                        col = ced[3]
                    else:
                        col = ced[4]
                c.px(x, y, col)

        # Iron spike / wooden peg heads fastening plank ends over ditch stones (x=23, x=40)
        for nx in (px0 + 3, px1 - 3):
            c.px(nx, py0 + 1, stl[2])
            c.px(nx, py1 - 2, stl[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-vil-mill", 4, 3, "Class A", make_vil_mill),
    ("se-w03-vil-scar", 2, 3, "Class A", make_vil_scar),
    ("se-w03-vil-rack", 4, 2, "Class A", make_vil_rack),
    ("se-w03-vil-shrd", 3, 2, "Class A", make_vil_shrd),
    ("se-w03-vil-hay", 3, 3, "Class A", make_vil_hay),
    ("se-w03-vil-fenc", 3, 2, "Class A", make_vil_fenc),
    ("se-w03-vil-tea", 4, 2, "Class B", make_vil_tea),
    ("se-w03-vil-pers", 3, 2, "Class A", make_vil_pers),
    ("se-w03-vil-tool", 3, 2, "Class A", make_vil_tool),
    ("se-w03-vil-path", 4, 2, "Class C (decal)", make_vil_path),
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
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b05 Mountain Village & Rice Terraces (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w03-", "")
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
