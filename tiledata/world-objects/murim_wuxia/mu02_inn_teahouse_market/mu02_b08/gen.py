#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b08.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b08
Title: 강변 나루터·화방(유람선)·수상 시장 (10)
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


def draw_small_lantern(c: Canvas, cx: int, y_top: int) -> None:
    """Draw a suspended glowing crimson Jiangnan silk lantern with gold cap and tassel."""
    dwd = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    # Suspension cord + darkwood top cap
    c.px(cx, y_top, dwd[0])
    c.hline(cx - 1, cx + 1, y_top + 1, dwd[0])
    # Glowing round crimson silk body (3px wide x 3px tall)
    c.rect(cx - 2, y_top + 2, cx + 2, y_top + 4, red[0])
    c.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, red[3])
    c.px(cx - 1, y_top + 2, red[4])
    c.px(cx, y_top + 3, org[5])  # warm candle core
    c.px(cx - 1, y_top + 3, org[4])
    # Bottom brass rim + red silk tassel
    c.hline(cx - 1, cx + 1, y_top + 5, org[3])
    c.px(cx, y_top + 6, red[3])
    c.px(cx, y_top + 7, red[2])


# ---------------------------------------------------------------------------
# 1. mu-w02-riv-boat — 80x48px (5x3, Class A)
# 붉은 등롱 매단 강남 풍류 화방(유람선) — Graceful covered timber river
# pleasure-boat with curved tiled canopy and red lanterns.
# ---------------------------------------------------------------------------
def make_riv_boat() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    kaw = R["kawara"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    kur = R["kuro"]
    gls = R["glass"]
    ink = R["ink"]
    ear = R["earth"]

    # Waterline contact shadow & subtle broken hull reflection ripples
    c.ellipse(39.5, 42.5, 33.5, 3.2, ink[0])
    c.hline(12, 67, 44, gls[0])
    for rx0, rx1, ry in ((14, 21, 45), (27, 36, 45), (43, 53, 45), (58, 65, 44)):
        c.hline(rx0, rx1, ry, gls[3])
        c.px(rx0 + 2, ry, gls[5])

    # --- Swept Jiangnan Timber Hull (x=3..75, y=24..43) ---
    # Compute graceful sheer curve (upturned bow on left, low midships, raised stern on right)
    for x in range(3, 76):
        if x < 18:
            t = (18 - x) / 15.0
            y_back = int(round(28 - 5.5 * (t ** 1.35)))
            y_front = int(round(34 - 6.0 * (t ** 1.30)))
            y_keel = int(round(42 - 8.5 * (t ** 1.45)))
        elif x <= 59:
            y_back = 28
            y_front = 34
            y_keel = 42
        else:
            t = (x - 59) / 16.0
            y_back = int(round(28 - 4.5 * (t ** 1.3)))
            y_front = int(round(34 - 5.0 * (t ** 1.25)))
            y_keel = int(round(42 - 7.5 * (t ** 1.4)))

        y_keel = max(y_front + 2, y_keel)

        # 3/4 Top Planked Deck (foredeck x=5..19, aft deck x=59..74, side gangways between)
        c.px(x, y_back, dwd[0])
        for yd in range(y_back + 1, y_front):
            # Transverse deck planks every 3px
            if x % 3 == 0:
                pcol = wod[3]
            else:
                pcol = flw[4] if yd <= y_back + 2 else flw[3]
            if yd == y_back + 1 and x % 3 != 0:
                pcol = ced[5]  # sunlit back gunwale rim
            c.px(x, yd, pcol)

        # Ornate gold/vermilion gunwale rubbing strake at y_front
        c.px(x, y_front, dwd[0])
        if y_front + 1 < y_keel:
            c.px(x, y_front + 1, org[4] if x % 4 != 0 else aka[4])

        # Front vertical hull strakes (oiled dark teak/mahogany)
        for yh in range(y_front + 2, y_keel):
            rel = yh - (y_front + 2)
            if rel == 0:
                hcol = brk[3]
            elif rel == 2:
                hcol = dwd[1]  # plank strake seam
            elif yh >= y_keel - 2:
                hcol = dwd[1]  # dark pitch-sealed waterline
            else:
                hcol = cha[3] if x < 48 else cha[2]
                if x < 24 and rel == 1:
                    hcol = cha[4]  # top-left bow highlight
            c.px(x, yh, hcol)
        c.px(x, y_keel, dwd[0])

    # Carved golden cloud/dragon prow ornament at bow tip (x=2..6, y=21..26)
    c.rect(2, 22, 4, 25, dwd[0])
    c.px(3, 21, dwd[0])
    c.px(3, 22, org[5])
    c.px(3, 23, org[4])
    c.px(4, 23, org[5])
    c.px(4, 24, aka[4])
    # Red silk bow charm dangling under prow
    c.px(3, 26, red[3])
    c.px(3, 27, red[2])

    # Low carved foredeck & aft-deck balustrades + coiled rope + wine jar
    for bx in range(7, 18, 2):
        by = 28 if bx >= 14 else 27
        c.px(bx, by - 1, cha[5])
    c.hline(7, 17, 26, cha[6])
    # Coiled mooring rope on foredeck (x=10..14, y=29..31)
    c.rect(10, 29, 14, 31, ear[1])
    c.rect(11, 29, 13, 30, ear[4])
    c.px(11, 29, cha[7])

    # Aft steering sweep oar (노/요) trailing diagonally from stern post into water (x=68..78, y=29..43)
    c.line(68, 29, 77, 41, dwd[0])
    c.line(68, 30, 77, 42, cha[5])
    c.rect(75, 40, 78, 43, dwd[0])
    c.rect(76, 41, 77, 42, cha[6])
    # Small glazed celadon/terracotta wine jar on aft deck (x=64..67, y=28..31)
    c.rect(64, 28, 67, 31, dwd[0])
    c.rect(65, 29, 66, 30, aka[4])
    c.hline(65, 66, 28, red[3])

    # --- Central Ornate Cabin Pavilion (x=19..59, y=16..34) ---
    # Cabin base sill & carved wooden railing along front gangway
    c.rect(19, 17, 59, 34, dwd[0])
    # Interior warm candlelit paper lattice screens (화선지 격자창, x=21..57, y=18..30)
    c.rect(21, 18, 57, 30, crm[4])
    # Warm golden interior glow across lower-center window panes
    for wy in range(20, 29):
        for wx in range(22, 57):
            if (wx + wy) % 2 == 0 and 24 <= wx <= 54:
                c.px(wx, wy, org[5] if wy >= 24 else crm[6])
            elif wy < 22:
                c.px(wx, wy, crm[5])

    # Darkwood window lattice muntin grid
    for lx in range(24, 56, 4):
        c.vline(lx, 18, 30, wod[2])
    for ly in (21, 24, 27):
        c.hline(21, 57, ly, wod[2])

    # Central open doorway arch into cabin salon (x=37..41, y=19..32)
    c.rect(36, 19, 42, 33, dwd[0])
    c.rect(37, 20, 41, 32, brk[1])
    c.rect(38, 21, 40, 29, org[4])  # warm amber salon light inside doorway
    c.vline(39, 22, 28, org[5])
    # Rolled bamboo curtain at top of doorway
    c.hline(37, 41, 20, cha[6])
    c.hline(37, 41, 21, cha[4])

    # Four crimson-lacquered cabin columns (x=20..21, 33..34, 44..45, 57..58)
    for px0 in (20, 33, 44, 57):
        c.vline(px0, 17, 33, aka[4])
        c.vline(px0 + 1, 17, 33, brk[2])

    # Carved front cabin balustrade skirt (y=30..33)
    c.hline(20, 35, 30, aka[5])
    c.hline(43, 58, 30, aka[5])
    for bx in list(range(21, 35, 2)) + list(range(44, 58, 2)):
        c.px(bx, 31, cha[6])
        c.px(bx, 32, cha[4])
    c.hline(20, 58, 33, brk[3])

    # Under-eave shadow band + carved bracket frieze (y=17..18)
    c.hline(20, 58, 17, dwd[0])
    for gx in range(21, 58, 3):
        c.px(gx, 18, aka[4])
        c.px(gx + 1, 18, org[4])

    # --- Curved Jiangnan Blue-Grey Tiled Canopy Roof (청기와 지붕, x=13..65, y=3..17) ---
    # 3/4 Sloped Tiled Roof Plane (y=5..16) with upturned flying eaves at left & right!
    for ry in range(5, 17):
        t = (ry - 5) / 11.0  # 0 at ridge, 1 at eave
        half_w = int(round(20 + 6.5 * t))
        lx = 39 - half_w
        rx = 39 + half_w
        # Upturned flying eave tips flare outward at y=12..15
        if 12 <= ry <= 15:
            flare = 16 - ry
            lx -= flare
            rx += flare
        c.px(lx, ry, kaw[0])
        c.px(rx, ry, kaw[0])
        for x in range(lx + 1, rx):
            # Ribbed vertical concave/convex tile courses (기와 골)
            rib = (x - 39) % 3
            if x < 39:
                base_col = kaw[5] if rib == 0 else (kaw[4] if rib == 1 else kaw[2])
                if ry <= 7 and rib == 0:
                    base_col = kaw[6]  # top-left sunlit tile sheen
            else:
                base_col = kaw[4] if rib == 0 else (kaw[3] if rib == 1 else kaw[1])
            c.px(x, ry, base_col)

    # Eave drip-tile rim (막새, y=16..17) with upturned corner sweep
    c.hline(17, 61, 16, kaw[5])
    for mx in range(18, 61, 3):
        c.px(mx, 16, kaw[7])
    c.hline(17, 61, 17, kaw[0])
    # Upturned left flying eave horn (x=12..17, y=11..15)
    c.line(17, 16, 12, 11, kaw[0])
    c.line(17, 15, 13, 11, kaw[6])
    c.px(12, 10, kaw[0])
    c.px(13, 10, kaw[7])
    # Upturned right flying eave horn (x=61..66, y=11..15)
    c.line(61, 16, 66, 11, kaw[0])
    c.line(61, 15, 65, 11, kaw[5])
    c.px(66, 10, kaw[0])
    c.px(65, 10, kaw[6])

    # Main Roof Ridge Beam (용마루, x=19..59, y=3..5) + upturned ridge finials (치미)
    c.hline(19, 59, 3, kaw[0])
    c.hline(20, 58, 4, kaw[6])
    c.hline(20, 58, 5, kaw[3])
    # Left & right ridge-end ornamental horns
    for hx, dir_x in ((19, -1), (59, 1)):
        c.rect(hx, 2, hx + dir_x, 4, kaw[0])
        c.px(hx, 2, kaw[7])
        c.px(hx, 3, kaw[5])

    # --- Four Glowing Red Silk Lanterns Suspended Under Eaves ---
    draw_small_lantern(c, 14, 15)
    draw_small_lantern(c, 64, 15)
    draw_small_lantern(c, 31, 17)
    draw_small_lantern(c, 47, 17)

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-riv-samp — 64x32px (4x2, Class A)
# 대나무 삿대 얹힌 소형 나룻배(삼판선) — Slender wooden river sampan skiff
# with arched woven-bamboo rain hood and pole.
# ---------------------------------------------------------------------------
def make_riv_samp() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    ear = R["earth"]
    gls = R["glass"]
    ink = R["ink"]
    stl = R["steel"]

    # Ground / waterline contact shadow + subtle ripple gleams
    c.ellipse(31.5, 26.5, 26.5, 2.8, ink[0])
    c.hline(10, 53, 28, gls[0])
    c.hline(15, 23, 29, gls[3])
    c.hline(38, 47, 29, gls[3])
    c.px(18, 29, gls[5])

    # --- Slender Flat-Bottomed Wooden Sampan Skiff Hull (x=3..60, y=13..27) ---
    for x in range(3, 61):
        if x < 16:
            t = (16 - x) / 13.0
            y_back = int(round(15 - 3.5 * (t ** 1.35)))
            y_front = int(round(21 - 5.5 * (t ** 1.25)))
            y_keel = int(round(26 - 8.0 * (t ** 1.45)))
        elif x <= 48:
            y_back = 15
            y_front = 21
            y_keel = 26
        else:
            t = (x - 48) / 12.0
            y_back = int(round(15 - 3.0 * (t ** 1.3)))
            y_front = int(round(21 - 4.5 * (t ** 1.25)))
            y_keel = int(round(26 - 6.5 * (t ** 1.4)))

        y_keel = max(y_front + 1, y_keel)

        # Back gunwale rim
        c.px(x, y_back, dwd[0])
        if y_back + 1 < y_front:
            c.px(x, y_back + 1, ced[5] if x < 45 else ced[4])

        # Open 3/4 recessed interior bilge floor & hull ribs (visible fore and aft of hood!)
        for yi in range(y_back + 2, y_front):
            if x % 5 == 0:
                c.px(x, yi, dwd[2])  # internal boat framing rib
            else:
                c.px(x, yi, wod[2] if yi == y_back + 2 else flw[2])

        # Front gunwale rail (bright top-left bevel)
        c.px(x, y_front, cha[6] if x < 42 else cha[5])

        # Front exterior hull planks (weathered river cedar)
        for yh in range(y_front + 1, y_keel):
            if yh == y_front + 2:
                c.px(x, yh, dwd[1])  # lapstrake seam
            elif yh == y_keel - 1:
                c.px(x, yh, wod[1])  # wet lower strake
            else:
                c.px(x, yh, flw[3] if x < 36 else flw[2])
        c.px(x, y_keel, dwd[0])

    # Fore & Aft Cross-Thwart Bench Planks inside open hull (3/4 top planes!)
    for tx0, tx1, ty0, ty1 in ((11, 14, 16, 20), (48, 51, 16, 20)):
        c.rect(tx0, ty0, tx1, ty1, dwd[0])
        c.rect(tx0 + 1, ty0, tx1 - 1, ty1 - 1, ced[5])
        c.px(tx0 + 1, ty0, ced[6])

    # Coiled hemp mooring line on bow plank (x=6..9, y=15..17)
    c.rect(6, 15, 9, 17, ear[2])
    c.px(7, 15, cha[6])
    c.px(8, 16, ear[4])

    # --- Arched Woven-Bamboo Rain Hood (우봉/삿갓 지붕, x=19..44, y=6..20) ---
    for x in range(19, 45):
        # Vaulted 3/4 arch profile across canopy length
        y_arch_top = 6 if 22 <= x <= 41 else 7
        y_arch_bot = 20
        c.px(x, y_arch_top, dwd[0])
        for y in range(y_arch_top + 1, y_arch_bot):
            # Split-bamboo structural arch hoops at x=20, 27, 35, 43
            if x in (20, 27, 35, 43):
                col = mid[6] if y < 12 else (mid[4] if y < 17 else mid[2])
                if y % 3 == 0:
                    col = dwd[1]  # rattan lashing knot
            else:
                # Herringbone woven bamboo mat texture shaded top-left to bottom-right
                weave = ((x * 2) + y) % 3
                if y <= 9:
                    col = cha[7] if weave == 0 else cha[6]
                elif y <= 13:
                    col = cha[6] if weave == 0 else (ear[4] if weave == 1 else cha[5])
                elif y <= 17:
                    col = ear[3] if weave == 0 else cha[4]
                else:
                    col = ear[1] if weave == 0 else wod[2]
            c.px(x, y, col)
        c.px(x, y_arch_bot, dwd[0])

    # Dark 3/4 hollow entrance opening visible on left arch mouth of hood (x=19..22, y=11..19)
    c.rect(19, 11, 22, 19, dwd[0])
    c.rect(20, 12, 22, 18, dwd[1])
    c.vline(19, 9, 19, cha[6])  # lit front-left bamboo rim of hood arch
    c.px(20, 8, cha[7])
    c.vline(44, 8, 19, dwd[0])  # right hood end outline

    # --- Long Segmented Bamboo Punting Pole (대나무 삿대) laid across front gunwale ---
    # Runs slightly diagonally from bow (x=7, y=22) across front of hood to stern (x=59, y=15)
    for px_x in range(7, 60):
        t = (px_x - 7) / 52.0
        py = int(round(22 - 7.0 * t))
        # Dark bottom outline of pole for crisp separation over hull & hood
        c.px(px_x, py + 1, dwd[0])
        # Segmented bamboo culm with dark nodes every 6px
        if (px_x - 7) % 6 == 0:
            c.px(px_x, py, mid[2])
            c.px(px_x, py - 1, dwd[1])
        else:
            c.px(px_x, py, mid[6] if px_x < 40 else mid[5])
            c.px(px_x, py - 1, cha[7] if (px_x - 7) % 6 == 1 else dwd[0])
    # Forged iron punting fork tip at bow end of pole (x=5..7, y=21..23)
    c.px(5, 22, stl[5])
    c.px(6, 22, stl[4])
    c.px(5, 23, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-riv-pier — 64x32px (4x2, Class A)
# 강변 목재 선착장 잔교·계류 말뚝 — Weathered plank river jetty supported
# on timber pilings with coiled hemp rope.
# ---------------------------------------------------------------------------
def make_riv_pier() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    ear = R["earth"]
    mos = R["moss"]
    fol = R["foliage"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    ink = R["ink"]

    # --- Sub-Deck Horizontal Ledger Beam & Diagonal Bracing (y=20..25) ---
    c.rect(8, 20, 55, 22, dwd[0])
    c.hline(9, 54, 21, dwd[2])
    # Diagonal under-deck timber knee braces
    for bx0, bx1 in ((11, 17), (25, 19), (39, 45), (52, 46)):
        c.line(bx0, 25, bx1, 20, dwd[1])

    # --- Four Heavy Timber Pilings Descending into Riverbed/Waterline (y=19..30) ---
    for px0 in (7, 22, 37, 52):
        # Waterline contact shadow ring around each piling
        c.ellipse(px0 + 2.0, 29.0, 4.2, 1.8, ink[0])
        c.hline(px0 - 1, px0 + 5, 30, gls[2])
        c.px(px0, 30, gls[4])

        c.rect(px0, 19, px0 + 4, 29, dwd[0])
        for py in range(20, 29):
            if py >= 26:
                # Wet river-moss & damp algae waterline zone
                c.px(px0 + 1, py, mos[3] if py == 26 else mos[2])
                c.px(px0 + 2, py, mos[2] if py == 26 else fol[1])
                c.px(px0 + 3, py, mos[0])
            else:
                # Shaded weathered piling timber under deck overhang
                c.px(px0 + 1, py, wod[3] if py > 21 else dwd[2])
                c.px(px0 + 2, py, wod[2] if py > 21 else dwd[1])
                c.px(px0 + 3, py, dwd[2])

    # Back-row piling stubs subtly visible in shadow gaps (x=14..16, x=45..47, y=22..26)
    for bpx in (14, 45):
        c.rect(bpx, 22, bpx + 2, 26, dwd[0])
        c.vline(bpx + 1, 22, 25, dwd[2])
        c.px(bpx + 1, 26, mos[1])

    # --- 3/4 Weathered Plank Jetty Deck (x=2..61, y=7..20) ---
    c.rect(2, 7, 61, 20, dwd[0])

    # Transverse wooden deck planks across top plane (y=8..17, 4px per plank)
    for idx, px0 in enumerate(range(3, 60, 4)):
        px1 = min(px0 + 2, 60)
        # Subtle board-to-board weathering variation
        tone = idx % 3
        top_hi = ced[6] if tone == 0 else (ced[5] if tone == 1 else flw[5])
        mid_col = ced[4] if tone == 0 else (flw[4] if tone == 1 else ced[3])
        low_col = flw[3] if tone != 2 else wod[4]

        for y in range(8, 18):
            for x in range(px0, px1 + 1):
                if y == 8:
                    col = top_hi
                elif y <= 11:
                    col = mid_col
                elif y <= 15:
                    col = low_col
                else:
                    col = flw[4]  # sunlit front curb bevel
                # Subtle wood grain knot / striation
                if (x + y * 2 + idx) % 11 == 0 and 9 < y < 16:
                    col = wod[3]
                c.px(x, y, col)

        # Dark gap seam between transverse planks
        if px1 + 1 <= 60:
            c.vline(px1 + 1, 8, 17, dwd[1])

        # Iron spike nail heads along back and front stringers
        c.px(px0 + 1, 9, kur[2])
        c.px(px0 + 1, 16, kur[2])

    # Continuous horizontal timber edge curbs along back (y=8) and front (y=17)
    c.hline(3, 60, 17, flw[4])
    # Front vertical timber fascia beam (y=18..19) + iron bolt plates
    c.hline(3, 60, 18, wod[2])
    c.hline(3, 60, 19, dwd[2])
    for bx in (9, 24, 39, 54):
        c.rect(bx - 1, 18, bx + 1, 19, kur[1])
        c.px(bx, 18, stl[4])

    # Hanging rope bumper fender draped on front-left fascia (x=14..20, y=18..23)
    c.line(14, 18, 16, 22, ear[3])
    c.line(20, 18, 18, 22, ear[2])
    c.hline(16, 18, 22, cha[6])
    c.hline(16, 18, 23, dwd[0])

    # --- Mooring Bollard Posts Rising Above Deck (계류 말뚝) ---
    def draw_bollard(bx: int, y_top: int, y_bot: int, with_rope: bool) -> None:
        # Deck cast shadow to bottom-right
        c.hline(bx + 1, bx + 6, y_bot, dwd[1])
        c.rect(bx, y_top + 1, bx + 5, y_bot, dwd[0])
        for y in range(y_top + 2, y_bot):
            c.px(bx + 1, y, ced[4])
            c.px(bx + 2, y, flw[4])
            c.px(bx + 3, y, wod[3])
            c.px(bx + 4, y, wod[2])
        # Iron anti-split collar band near top
        c.hline(bx, bx + 5, y_top + 3, kur[1])
        c.px(bx + 1, y_top + 3, stl[5])
        c.px(bx + 2, y_top + 3, stl[3])
        # 3/4 cut-log flat oval cap
        c.hline(bx + 1, bx + 4, y_top, dwd[0])
        c.hline(bx + 1, bx + 4, y_top + 1, ced[6])
        c.hline(bx + 1, bx + 4, y_top + 2, ced[4])
        c.px(bx + 2, y_top + 2, cha[5])
        # Hemp mooring turns wrapped tightly around bollard waist
        if with_rope:
            for ry in (y_bot - 4, y_bot - 3, y_bot - 2):
                c.px(bx, ry, dwd[0])
                c.px(bx + 1, ry, cha[7] if ry % 2 == 0 else ear[4])
                c.px(bx + 2, ry, cha[6] if ry % 2 == 0 else ear[3])
                c.px(bx + 3, ry, ear[3])
                c.px(bx + 4, ry, ear[1])
                c.px(bx + 5, ry, dwd[0])

    # Back-left bollard post (x=6..11, y=1..10)
    draw_bollard(6, 1, 10, with_rope=True)
    # Trailing mooring line hanging off back-left bollard toward water edge
    c.line(6, 8, 3, 12, ear[4])

    # Front-right main bollard post (x=51..56, y=3..15)
    draw_bollard(51, 3, 15, with_rope=True)

    # --- Neat Spiral Coiled Hemp Rope on Right Deck Planks (x=40..49, y=10..15) ---
    c.ellipse(44.5, 13.0, 4.8, 2.7, dwd[0])
    c.ellipse(44.5, 12.7, 3.9, 2.0, ear[3])
    c.ellipse(44.5, 12.6, 2.6, 1.3, cha[6])
    c.px(44, 12, dwd[2])  # center eye of rope coil
    c.px(45, 12, ear[2])
    c.hline(42, 46, 11, cha[7])  # sunlit top coil strands
    # Rope tail connecting coil to front-right bollard wrap
    c.line(48, 13, 51, 12, cha[6])
    c.line(48, 14, 51, 13, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-riv-net — 48x48px (3x3, Class A)
# 대나무 프레임 사각 들망 어망 거치대 — Traditional levered bamboo fishing
# dip-net frame overlooking river water.
# ---------------------------------------------------------------------------
def make_riv_net() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    ear = R["earth"]
    str_r = R["straw"]
    kin = R["kinari"]
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    org = R["orange"]
    ink = R["ink"]

    # --- 1) Shore Timber Winch Crib & Stone Counterweight Anchor (x=28..45, y=24..45) ---
    # Ground contact shadow beneath shore winch frame
    c.ellipse(36.5, 43.0, 9.0, 3.0, kur[0])

    # Timber base sleepers (3/4 staked platform on riverbank, x=28..45, y=37..44)
    c.rect(28, 37, 45, 44, dwd[0])
    c.rect(29, 38, 44, 41, flw[3])
    c.hline(29, 44, 38, ced[5])
    c.hline(29, 44, 40, wod[2])
    c.rect(29, 42, 44, 43, flw[1])

    # Lashed River-Stone Counterweight Basket on back-right of crib (x=37..44, y=31..39)
    c.rect(37, 32, 44, 39, dwd[0])
    c.ellipse(40.5, 34.5, 3.2, 2.8, stn[3])
    c.px(39, 33, stn[5])
    c.px(40, 33, stn[6])
    c.px(42, 35, stn[1])
    # Woven bamboo & rope lashing grid over counterweight boulder
    c.hline(38, 43, 35, cha[6])
    c.hline(38, 43, 37, ear[3])
    c.vline(40, 33, 38, cha[5])

    # Twin A-frame timber pivot uprights & wooden hand-winch drum (x=30..39, y=23..39)
    for ux in (30, 37):
        c.rect(ux, 24, ux + 2, 39, dwd[0])
        c.vline(ux + 1, 25, 38, flw[4] if ux == 30 else flw[3])
    # Horizontal winch drum & wound hemp cable (x=31..38, y=26..29)
    c.rect(31, 26, 38, 29, dwd[0])
    for wx in range(32, 38):
        c.px(wx, 27, cha[6] if wx % 2 == 0 else ear[4])
        c.px(wx, 28, ear[3] if wx % 2 == 0 else ear[2])
    # Wooden winch crank handle on right (x=39..41, y=25..30)
    c.vline(40, 25, 29, dwd[0])
    c.px(41, 25, cha[6])

    # --- 2) Taut Hemp Lift Guy-Rope from Winch Drum (34, 26) up to Boom Apex (17, 5) ---
    c.line(35, 26, 18, 5, ear[3])

    # --- 3) Cantilevered Double-Bamboo Main Boom Pole (pivot x=35,y=35 -> apex x=16,y=3) ---
    for step in range(35):
        t = step / 34.0
        bx = int(round(35 - 19.0 * t))
        by = int(round(35 - 32.0 * t))
        # Dark outline envelope around angled bamboo pole
        c.rect(bx - 1, by - 1, bx + 2, by + 1, dwd[0])
    for step in range(35):
        t = step / 34.0
        bx = int(round(35 - 19.0 * t))
        by = int(round(35 - 32.0 * t))
        is_node = step % 6 == 0
        c.px(bx, by, dwd[1] if is_node else mid[6])
        c.px(bx + 1, by, ear[3] if is_node else mid[4])
        if step % 11 == 2:
            c.px(bx, by, cha[6])  # hemp lashing wrap

    # Secondary lower bamboo strut bracing boom from base (31, 38) to mid-boom (25, 19)
    c.line(31, 38, 25, 19, dwd[0])
    c.line(30, 38, 24, 19, mid[5])

    # --- 4) Suspended 4-Corner Crossed Bamboo Arch & Open-Mesh Dip Net ---
    # Vertical drop rope from boom apex (16, 4) to wooden cross-spreader block (16, 10)
    c.vline(16, 5, 10, dwd[0])
    c.vline(17, 5, 10, cha[6])
    c.rect(15, 9, 18, 11, dwd[0])
    c.rect(16, 10, 17, 10, cha[5])

    # Four 3/4 net corners suspended below arched split-bamboo cross-ribs:
    # Back-Left (6, 17), Back-Right (27, 15), Front-Left (3, 24), Front-Right (25, 23)
    corners = [(6, 17), (27, 15), (3, 24), (25, 23)]

    def draw_arched_rib(x0: int, y0: int, x1: int, y1: int, lift: float, bright: bool) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0)) + 4
        pts: list[tuple[int, int]] = []
        for i in range(steps + 1):
            u = i / steps
            px_f = x0 + (x1 - x0) * u
            py_f = y0 + (y1 - y0) * u - lift * math.sin(math.pi * u)
            pts.append((int(round(px_f)), int(round(py_f))))
        for px_i, py_i in pts:
            c.px(px_i, py_i + 1, dwd[0])
            c.px(px_i, py_i - 1, dwd[0])
        for px_i, py_i in pts:
            c.px(px_i, py_i, cha[7] if bright else cha[5])

    # Draw back ribs first, then net pouch, then front ribs for true 3/4 overlap!
    draw_arched_rib(16, 10, 6, 17, 2.5, bright=True)
    draw_arched_rib(17, 10, 27, 15, 2.5, bright=False)

    # Water drip ripples directly below the lifted net belly (cx=15, y=42..45)
    c.ellipse(15.0, 43.0, 7.5, 2.0, gls[1])
    c.hline(10, 20, 43, gls[4])
    c.hline(12, 18, 42, gls[5])
    c.px(15, 39, gls[5])  # falling water droplet
    c.px(13, 41, gls[6])

    # Suspended Sagging Square Diamond-Mesh Net (pouch nadir at x=15, y=36)
    pouch_x, pouch_y = 15.0, 36.0
    # Compute smooth sagging upper & lower envelope of the 3/4 square net
    for y in range(16, 38):
        for x in range(3, 28):
            # Normalized horizontal coordinate across net width
            if y < 23:
                # Upper rim transitions between back edge (y~16..18) and front edge (y~23..25)
                x_left = 6 - int(round(3.0 * max(0.0, (y - 17) / 7.0)))
                x_right = 27 - int(round(2.0 * max(0.0, (y - 15) / 8.0)))
            else:
                # Parabolic sagging pouch converging toward (15, 36)
                v = (y - 23) / 14.0
                spread_l = 12.0 * math.sqrt(max(0.0, 1.0 - v * v * 0.92))
                spread_r = 10.5 * math.sqrt(max(0.0, 1.0 - v * v * 0.92))
                x_left = int(round(pouch_x - spread_l))
                x_right = int(round(pouch_x + spread_r))

            if x < x_left or x > x_right:
                continue

            # Back catenary rim (between BL(6,17) and BR(27,15) with 2px sag)
            u_back = (x - 6) / 21.0
            y_back_rim = int(round(17 - 2.0 * u_back + 2.2 * math.sin(math.pi * max(0.0, min(1.0, u_back)))))
            if y < y_back_rim:
                continue

            is_border = (x == x_left or x == x_right or y == y_back_rim or y >= 36)
            # Front catenary rim between FL(3,24) and FR(25,23) with 2.5px sag
            u_front = (x - 3) / 22.0
            y_front_rim = int(round(24 - 1.0 * u_front + 2.5 * math.sin(math.pi * max(0.0, min(1.0, u_front)))))
            is_front_cord = (y == y_front_rim and 3 <= x <= 25)

            if is_front_cord:
                c.px(x, y, cha[6])
            elif is_border:
                c.px(x, y, str_r[2] if x > 18 else str_r[4])
            else:
                # Crisp open-weave diamond mesh lattice (transparent holes inside cells!)
                if (x + y) % 3 == 0 or (x - y) % 3 == 0:
                    if y < y_front_rim:
                        # Upper back wall of net seen behind front rim
                        c.px(x, y, str_r[2])
                    elif y > 31:
                        # Shaded lower net belly
                        c.px(x, y, kin[3] if x < 16 else str_r[2])
                    else:
                        c.px(x, y, kin[4] if x < 15 else str_r[3])

    # Gleaming Silver River Carp caught inside bottom of net pouch (x=11..19, y=31..35)
    c.rect(12, 32, 17, 34, gls[2])
    c.hline(12, 16, 32, cwh[5])
    c.hline(13, 17, 33, gls[6])
    c.px(11, 33, blu[3])
    c.px(18, 32, org[4])  # carp tail fin flash
    c.px(18, 34, org[3])

    # Draw front two arched bamboo ribs in foreground + corner tie knots
    draw_arched_rib(16, 10, 3, 24, 2.0, bright=True)
    draw_arched_rib(17, 10, 25, 23, 2.0, bright=False)
    for cx_k, cy_k in corners:
        c.rect(cx_k, cy_k, cx_k + 1, cy_k + 1, red_or_knot := ear[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-riv-bask — 32x32px (2x2, Class A)
# 생선·게 담은 대나무 어망 통발 더미 — Cluster of woven bamboo fish creels
# and drying nets beside wooden buckets.
# ---------------------------------------------------------------------------
def make_riv_bask() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    mid = R["midori"]
    ear = R["earth"]
    str_r = R["straw"]
    kin = R["kinari"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    org = R["orange"]
    brk = R["brick"]

    # Ground contact shadow beneath cluster
    c.ellipse(15.5, 27.5, 13.8, 3.0, kur[0])
    c.hline(4, 27, 29, kur[1])

    # --- 1) Back-Right Conical Bamboo Funnel Trap + Draped Drying Net (x=14..29, y=6..19) ---
    # Conical woven bamboo eel/crab trap lying horizontally
    for x in range(15, 29):
        rad = max(1, int(round(4.5 - (x - 15) * 0.22)))
        cy = 11
        c.px(x, cy - rad - 1, dwd[0])
        c.px(x, cy + rad + 1, dwd[0])
        for dy in range(-rad, rad + 1):
            if x % 3 == 0:
                col = mid[3] if dy > 0 else mid[5]
            else:
                col = cha[6] if dy < 0 else (cha[4] if dy == 0 else ear[2])
            c.px(x, cy + dy, col)
    # Dark inverted funnel mouth on left of trap (x=14..16, y=8..14)
    c.ellipse(15.5, 11.0, 1.8, 3.5, dwd[0])
    c.vline(15, 9, 13, dwd[1])

    # Folded drying fishing net with orange cork floats draped across (x=17..29, y=5..13)
    for ny in range(6, 13):
        for nx in range(18, 29):
            if ny <= 8 + (nx - 18) // 3:
                if (nx + ny) % 2 == 0:
                    c.px(nx, ny, kin[4] if ny < 9 else str_r[3])
                elif ny == 6:
                    c.px(nx, ny, str_r[2])
    # Cork net floats
    for fx, fy in ((19, 6), (23, 6), (27, 7)):
        c.px(fx, fy, org[4])
        c.px(fx + 1, fy, org[5])

    # --- 2) Back-Left Tall Woven Bamboo Fish Creel (통발 바구니, x=3..15, y=4..23) ---
    for y in range(6, 23):
        # Classic narrow-neck, plump-belly creel profile
        if y < 10:
            hw = 4 if y < 8 else 3
        else:
            hw = min(6, 3 + int(round(3.2 * math.sin(math.pi * (y - 9) / 14.0))))
        cx = 9
        c.px(cx - hw, y, dwd[0])
        c.px(cx + hw, y, dwd[0])
        for dx in range(-hw + 1, hw):
            weave = (dx + y) % 2 == 0
            if dx < 0:
                col = cha[7] if weave and y < 16 else cha[5]
            elif dx == 0:
                col = cha[5] if weave else ear[3]
            else:
                col = ear[3] if weave else ear[1]
            if y == 9:
                col = brk[3] if dx >= 0 else org[4]  # braided neck cord
            c.px(cx + dx, y, col)
    c.hline(5, 13, 22, dwd[0])
    # 3/4 Open Woven Rim at Top (cx=9, cy=5.5) with silver fish tail sticking out!
    c.ellipse(9.0, 5.5, 4.3, 2.0, dwd[0])
    c.ellipse(9.0, 5.5, 3.3, 1.2, dwd[1])
    c.hline(6, 11, 4, cha[6])
    # Fish tail & scales peeking out of creel mouth
    c.px(9, 4, cwh[5])
    c.px(10, 4, gls[5])
    c.px(10, 5, blu[4])
    c.px(8, 3, gls[6])

    # --- 3) Front-Right Wooden Stave Bucket with Live River Crabs (x=16..29, y=14..28) ---
    for y in range(17, 28):
        taper = 1 if y >= 25 else 0
        lx, rx = 16 + taper, 29 - taper
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            if y in (20, 25):
                # Dark braided bamboo/iron bucket hoops
                c.px(x, y, kur[3] if x < 22 else kur[1])
            elif (x - 16) % 3 == 0:
                c.px(x, y, wod[2])  # vertical stave seam
            else:
                c.px(x, y, flw[4] if x < 21 else (flw[3] if x < 25 else wod[2]))
    c.hline(17, 28, 28, dwd[0])

    # 3/4 Elliptical Bucket Rim + Shimmering River Water + Live Orange-Red Crabs
    c.ellipse(22.5, 16.5, 6.5, 2.8, dwd[0])
    c.ellipse(22.5, 16.3, 5.6, 2.1, flw[4])
    c.ellipse(22.5, 16.6, 4.8, 1.6, tel[2])
    c.hline(19, 25, 16, gls[4])
    c.px(19, 16, gls[6])
    # Live river crab carapace & raised claw inside bucket water!
    c.rect(21, 15, 24, 17, brk[4])
    c.px(22, 15, org[5])
    c.px(23, 16, org[4])
    c.px(20, 14, org[4])  # raised left crab pincer
    c.px(25, 14, org[3])  # raised right crab pincer

    # --- 4) Front-Left Shallow Bamboo Catch Tray with Fresh Silver Fish (x=2..16, y=18..28) ---
    c.ellipse(9.0, 24.0, 7.0, 3.8, dwd[0])
    c.ellipse(9.0, 23.6, 6.0, 3.0, ear[2])
    c.ellipse(9.0, 23.2, 5.2, 2.3, cha[5])
    c.hline(5, 12, 21, cha[7])  # lit front-left basket rim
    # Two plump silver-blue river carp lying in tray
    c.hline(5, 12, 22, blu[3])
    c.hline(6, 11, 23, cwh[5])
    c.hline(6, 12, 24, gls[5])
    c.px(7, 22, cwh[5])
    c.px(13, 23, org[4])  # tail fin

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-riv-cargo — 48x32px (3x2, Class A)
# 나루터 하역 차 상자·도자기 꾸러미 — Straw-wrapped porcelain crates and
# stamped tea chests piled on dockside pallets.
# ---------------------------------------------------------------------------
def make_riv_cargo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    ear = R["earth"]
    soi = R["soil"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    til = R["tile"]
    red = R["red"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath dockside pallet
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- 1) Slatted Timber Dockside Pallet (목재 깔판, x=2..45, y=21..28) ---
    c.rect(2, 21, 45, 28, dwd[0])
    c.px(2, 21, None)
    c.px(45, 21, None)
    # 3/4 Top slatted pallet deck (y=22..25)
    for y_s, col_s in ((22, ced[5]), (23, flw[3]), (24, dwd[1]), (25, flw[4])):
        c.hline(3, 44, y_s, col_s)
    # Front pallet runner blocks & dark fork cutouts (y=26..27)
    c.rect(3, 26, 44, 27, kur[0])
    for rx0 in (4, 21, 39):
        c.rect(rx0, 26, rx0 + 4, 27, flw[2])
        c.px(rx0, 26, flw[3])

    # --- 2) Back-Right Slatted Wooden Crate with Blue-and-White Porcelain Jar (x=23..43, y=5..24) ---
    c.rect(23, 8, 43, 24, dwd[0])
    # Golden packing straw nest & porcelain belly inside crate (x=24..42, y=9..23)
    for y in range(9, 23):
        for x in range(24, 43):
            c.px(x, y, cha[6] if (x + y) % 2 == 0 else ear[3])

    # Blue-and-White Jiangnan Porcelain Jar (청화백자) emerging through top of open-slat crate (x=27..39, y=4..16)
    c.ellipse(33.0, 11.0, 5.8, 5.2, til[1])
    c.ellipse(33.0, 11.0, 4.8, 4.3, whi[5])
    # Sunlit glazed ceramic shoulder gleam + cobalt-blue cloud/wave motifs
    c.px(30, 8, whi[6])
    c.px(31, 8, whi[6])
    c.px(30, 9, whi[6])
    for bx, by in ((29, 11), (31, 10), (33, 11), (35, 10), (36, 12), (32, 13)):
        c.px(bx, by, blu[3] if bx < 34 else blu[2])
    # Rolled porcelain jar mouth & red oiled-cloth stopper cover (x=30..36, y=3..6)
    c.rect(30, 4, 36, 6, dwd[0])
    c.hline(31, 35, 4, red[4])
    c.hline(31, 35, 5, red[2])
    c.hline(30, 36, 6, cha[6])  # hemp tie string under lip

    # Wooden crate outer corner posts & horizontal slats overlapping jar belly!
    # 3/4 crate top rim bars (y=8..10)
    c.hline(24, 28, 9, ced[5])
    c.hline(38, 42, 9, ced[5])
    c.hline(24, 42, 11, dwd[0])
    c.hline(24, 42, 12, ced[5])  # front top crate rail
    # Front horizontal slats at y=16..17 and y=21..22
    for sy in (16, 21):
        c.hline(24, 42, sy, dwd[0])
        c.hline(24, 42, sy + 1, flw[4])
    # Vertical corner & center battens
    for vx in (24, 33, 42):
        c.vline(vx, 12, 23, ced[4] if vx < 42 else flw[2])

    # --- 3) Left Bottom Large Stamped Jiangnan Tea Chest (차 상자, x=4..23, y=11..25) ---
    c.rect(4, 11, 23, 25, dwd[0])
    # 3/4 Top lid plane (y=12..15)
    c.rect(5, 12, 22, 15, flw[4])
    c.hline(5, 22, 12, ced[6])
    c.vline(5, 12, 15, ced[5])
    # Front chest face (y=16..24) with darkwood corner battens
    c.rect(5, 16, 22, 24, cha[4])
    c.hline(5, 22, 16, cha[6])
    c.vline(5, 16, 24, wod[3])
    c.vline(22, 16, 24, wod[2])
    # Pasted white rice-paper tea label + red cinnabar merchant seal (x=10..17, y=17..23)
    c.rect(10, 17, 17, 23, crm[5])
    c.hline(10, 16, 17, whi[6])
    # Vertical black ink calligraphy strokes + red stamp
    c.px(12, 18, ink[1])
    c.px(12, 20, ink[1])
    c.px(12, 21, ink[1])
    c.rect(14, 20, 16, 22, red[3])
    c.px(15, 21, crm[5])

    # --- 4) Upper Offset Oiled-Paper Sage Tea Box with Bamboo Straps (x=6..20, y=3..13) ---
    c.hline(7, 21, 14, wod[2])  # cast shadow onto lower chest lid
    c.rect(6, 3, 20, 13, dwd[0])
    # 3/4 Top plane (y=4..6) in sage-jade oiled tea paper
    c.rect(7, 4, 19, 6, mid[5])
    c.hline(7, 18, 4, mid[6])
    # Front face (y=7..12)
    c.rect(7, 7, 19, 12, mid[3])
    c.hline(7, 19, 7, mid[4])
    # Split-bamboo binding straps wrapping top & front
    for sx in (9, 17):
        c.vline(sx, 4, 6, cha[7])
        c.vline(sx, 7, 12, cha[5])
    c.hline(7, 19, 9, cha[5])
    # Diamond red tea guild seal on front center
    c.rect(12, 8, 14, 10, crm[5])
    c.px(13, 9, red[3])

    # --- 5) Front-Right Straw-Bundled Porcelain Vase Parcel (짚단 꾸러미, x=31..44, y=14..26) ---
    c.ellipse(37.5, 21.0, 6.2, 5.2, dwd[0])
    for y in range(17, 26):
        for x in range(32, 44):
            if c.get_alpha(x, y) and (x - 37.5) ** 2 / 31.0 + (y - 21.0) ** 2 / 22.0 <= 1.0:
                # Braided straw jacket texture
                if (x + y) % 3 == 0:
                    col = ear[4] if x < 38 else ear[2]
                else:
                    col = cha[6] if (x < 38 and y < 22) else cha[4]
                c.px(x, y, col)
    # Crisscross dark hemp rope bindings across straw bundle
    c.line(33, 20, 42, 23, soi[2])
    c.line(33, 23, 42, 20, soi[2])
    c.hline(33, 42, 18, dwd[1])
    # Porcelain vase neck & blue rim peeking out top of straw jacket (x=35..40, y=13..17)
    c.rect(35, 13, 40, 17, dwd[0])
    c.rect(36, 14, 39, 16, whi[6])
    c.hline(36, 39, 15, blu[3])
    c.px(39, 16, til[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-riv-will — 64x64px (4x4, Class B)
# 강변 늘어진 수양버들 나무(클러스터 잎) — Graceful lakeside weeping willow
# with cascading layered emerald frond clusters (CRITICAL: organic drooping
# multi-lobed hanging leaf curtains + gnarled trunk/boughs, NEVER a smooth oval).
# ---------------------------------------------------------------------------
def make_riv_will() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    kur = R["kuro"]

    # --- 1) Grounded Root Shadow & Mossy Earth Flare (y=55..61) ---
    c.ellipse(31.5, 58.0, 16.5, 3.2, kur[0])
    c.ellipse(30.5, 57.5, 13.0, 2.4, mos[0])

    # --- 2) Back-Layer Deep Shadow Hanging Willow Curtains (behind trunk & boughs!) ---
    # Staggered pendant background curtains creating hollow 3D canopy depth (NEVER an oval!)
    back_strands = [
        (11, 21, 46), (14, 18, 49), (17, 16, 44), (20, 15, 42),
        (23, 14, 39), (38, 15, 41), (41, 15, 45), (44, 17, 48),
        (47, 19, 50), (50, 22, 47), (53, 25, 44),
    ]
    for sx, y0, y1 in back_strands:
        for y in range(y0, y1 + 1):
            sway = int(round(0.8 * math.sin((y + sx) * 0.25)))
            xx = sx + sway
            w = 2 if y < y1 - 3 else 1
            for dx in range(w):
                col = fol[0] if (y + dx) % 3 == 0 else (fol[1] if y < y1 - 5 else grn[0])
                c.px(xx + dx, y, col)

    # --- 3) Gnarled Ancient Leaning Riverside Trunk, Roots & Spreading Boughs ---
    # Flared mossy roots gripping riverbank (y=52..59)
    root_lines = [
        (28, 52, 19, 58, True),
        (30, 53, 24, 59, True),
        (33, 53, 33, 60, False),
        (35, 52, 42, 58, False),
    ]
    for rx0, ry0, rx1, ry1, lit_root in root_lines:
        c.line(rx0, ry0, rx1, ry1 + 1, dwd[0])
        c.line(rx0, ry0 - 1, rx1, ry1 - 1, dwd[0])
        c.line(rx0, ry0, rx1, ry1, mos[3] if lit_root else wod[2])

    # Twisted leaning main trunk rising from (x=27..36, y=55) up to fork at (x=26..35, y=29)
    for y in range(28, 56):
        # Gentle organic S-lean in trunk
        cx_t = 31.0 - 1.6 * math.sin((y - 28) * 0.14)
        hw = 4.6 if y > 48 else (3.8 if y > 38 else 4.2)
        lx = int(round(cx_t - hw))
        rx = int(round(cx_t + hw))
        c.px(lx, y, dwd[0])
        c.px(rx, y, dwd[0])
        for x in range(lx + 1, rx):
            rel = x - lx
            # Deep gnarled bark fissures & mossy damp left bark highlight
            fissure = ((x * 3 + y) % 7 == 0) or (x == int(round(cx_t)) and y % 4 != 0)
            if fissure:
                col = dwd[1]
            elif rel <= 2:
                col = mos[3] if y > 47 else (ced[4] if y % 3 != 0 else wod[4])
            elif rel <= 4:
                col = wod[3]
            else:
                col = wod[1] if rel == rx - lx - 1 else wod[2]
            c.px(x, y, col)

    # Three sweeping gnarled primary boughs forking upward into the lobes
    boughs = [
        # Left low sweeping bough
        [(28, 32), (24, 28), (19, 24), (14, 22), (10, 23)],
        # Upper-left main crown bough
        [(29, 29), (26, 23), (22, 17), (18, 14)],
        # Center-top crown bough
        [(31, 28), (31, 21), (30, 15)],
        # Upper-right sweeping bough
        [(33, 30), (38, 25), (43, 20), (48, 19)],
        # Far-right lower drooping bough
        [(34, 33), (40, 30), (46, 27), (52, 27)],
    ]
    for pts in boughs:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, dwd[0])
            c.line(x0, y0 - 1, x1, y1 - 1, dwd[0])
            c.line(x0, y0, x1, y1, wod[4] if x1 <= 31 else wod[2])

    # --- 4) Multi-Lobed Crown Sub-Canopies (5 irregular scalloped leaf clusters, NOT an oval!) ---
    def draw_leaf_tuft(cx: int, cy: int, rad: int, tone: int) -> None:
        """Stamp an irregular notched willow leaf cluster tuft (never smooth)."""
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                # Star/notched Manhattan+Euclidean blend for jagged leaf silhouette
                dist = dx * dx + dy * dy + ((dx * 5 + dy * 3) % 3) - 1
                if dist <= rad * rad:
                    px_x, px_y = cx + dx, cy + dy
                    # Top-left directional lighting within each tuft
                    lit = (-dx - dy)
                    if dist >= rad * rad - 1 and dy >= 0:
                        col = fol[0] if tone <= 1 else fol[1]
                    elif lit >= 2:
                        col = fol[6] if tone >= 4 else (grn[5] if tone == 3 else fol[4])
                    elif lit >= 0:
                        col = fol[5] if tone >= 3 else (grn[3] if tone == 2 else fol[2])
                    else:
                        col = fol[3] if tone >= 3 else (fol[2] if tone == 2 else fol[1])
                    c.px(px_x, px_y, col)

    # Scalloped multi-dome crown puffs arranged across 5 distinct asymmetric sub-crowns
    crown_tufts = [
        # Deep shadow base puffs under the 5 crown domes
        (30, 13, 6, 1), (22, 15, 5, 1), (39, 14, 5, 1),
        (15, 19, 5, 1), (46, 18, 5, 1), (9, 25, 4, 1), (53, 24, 4, 1),
        # Mid-emerald overlapping sub-lobes (distinctly notched gaps between lobes!)
        (29, 10, 5, 2), (24, 12, 4, 2), (35, 11, 5, 2), (41, 13, 4, 2),
        (17, 16, 4, 2), (12, 20, 4, 2), (47, 16, 4, 2), (52, 21, 4, 2),
        # Sunlit top-left & crown crest tufts
        (28, 7, 4, 4), (23, 9, 4, 4), (33, 8, 4, 3),
        (16, 14, 3, 4), (11, 18, 3, 3), (8, 23, 3, 3),
        (39, 10, 3, 3), (45, 14, 3, 3), (51, 19, 3, 2),
    ]
    for tx, ty, tr, tt in crown_tufts:
        draw_leaf_tuft(tx, ty, tr, tt)

    # --- 5) Signature Cascading Drooping Willow Frond Curtains (24 distinct hanging strands!) ---
    # Notice the deliberate airy gap/shorter high curtain over the central trunk (x=26..35)
    # so the gnarled bark & fork remain prominently visible!
    # Format: (x_anchor, y_start, y_tip, light_tier 1..4, sway_dir -1/0/1)
    front_fronds = [
        # Far-left cascading curtain wing (drooping deep down to y=46..53)
        (5, 24, 46, 3, -1),
        (8, 20, 52, 4, -1),
        (11, 18, 49, 3, 0),
        (14, 15, 54, 4, -1),
        (17, 14, 50, 3, 0),
        (20, 13, 46, 4, 0),
        (23, 14, 41, 3, 0),
        # Central shorter arched canopy curtains draping ABOVE trunk fork (revealing trunk below!)
        (26, 11, 30, 4, 0),
        (29, 10, 27, 4, 0),
        (32, 11, 29, 3, 0),
        (35, 12, 33, 3, 1),
        # Right cascading curtain wing (drooping deep down to y=43..54, shaded cooler emerald)
        (38, 14, 43, 2, 0),
        (41, 13, 49, 3, 1),
        (44, 14, 53, 2, 1),
        (47, 15, 48, 3, 0),
        (50, 17, 54, 2, 1),
        (53, 20, 50, 2, 1),
        (56, 23, 47, 1, 1),
        (58, 26, 42, 1, 1),
    ]

    for fx, y0, y1, tier, sdir in front_fronds:
        length = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            prog = (y - y0) / length
            # Gentle pendulous willow breeze sway toward bottom tip
            dx_sway = int(round(sdir * (prog ** 1.6) * 1.6 + 0.45 * math.sin((y + fx * 2) * 0.35)))
            cx_f = fx + dx_sway

            # Opposing leaf-pair bead cadence along drooping stem (2~3px wide tufts tapering to 1px tip)
            leaf_beat = (y - y0) % 3
            is_tip = y >= y1 - 2

            # Choose crisp ramp shades by tier + vertical light falloff
            if tier == 4:
                hi_c = fol[6] if prog < 0.35 else (grn[5] if prog < 0.7 else fol[5])
                mid_c = lwn[5] if prog < 0.4 else fol[4]
                sh_c = fol[2]
            elif tier == 3:
                hi_c = fol[5] if prog < 0.5 else grn[4]
                mid_c = grn[3] if prog < 0.65 else fol[3]
                sh_c = fol[1]
            elif tier == 2:
                hi_c = fol[4] if prog < 0.45 else grn[3]
                mid_c = fol[3] if prog < 0.7 else fol[2]
                sh_c = fol[0]
            else:
                hi_c = fol[3]
                mid_c = fol[2]
                sh_c = fol[0]

            if is_tip:
                # Delicate pointed dangling willow leaf tip
                c.px(cx_f, y, mid_c if y < y1 else hi_c)
                if y == y1 - 2:
                    c.px(cx_f + 1, y, sh_c)
            else:
                # Central flexible willow shoot + paired opposite lancet leaves
                c.px(cx_f, y, hi_c if leaf_beat != 2 else mid_c)
                if leaf_beat == 0:
                    c.px(cx_f - 1, y, hi_c)
                    c.px(cx_f + 1, y, sh_c)
                elif leaf_beat == 1:
                    c.px(cx_f + 1, y, mid_c)
                    if prog < 0.6:
                        c.px(cx_f - 1, y, mid_c)
                else:
                    # Slight constriction between leaf clusters + dark vertical separation slit
                    c.px(cx_f + 1, y, sh_c)

    # Dappled top-left sunlight sparkles across upper-left willow crown clusters
    sparkles = [
        (25, 6), (27, 5), (21, 8), (19, 10), (15, 13), (13, 15),
        (10, 18), (8, 22), (31, 7), (35, 9), (23, 13), (16, 19),
    ]
    for sx, sy in sparkles:
        c.px(sx, sy, fol[6])
        c.px(sx + 1, sy + 1, grn[5])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-riv-pav — 48x48px (3x3, Class A)
# 나루터 대기용 작은 사각 목재 정자 기둥 — Open riverfront timber waiting
# shelter with curved grey roof eaves and bench.
# ---------------------------------------------------------------------------
def make_riv_pav() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    org = R["orange"]
    crm = R["cream"]
    ink = R["ink"]

    # Ground contact shadow beneath stone platform & front step
    c.rect(5, 44, 42, 45, kur[0])
    c.hline(17, 30, 46, kur[1])

    # --- 1) Raised 3/4 Square Stone Plinth Deck (기단, x=6..41, y=32..44) ---
    c.rect(6, 32, 41, 44, stn[0])
    # 3/4 Paved flagstone top surface (y=33..39)
    c.rect(7, 33, 40, 39, flg[3])
    c.hline(7, 40, 33, stn[5])  # sunlit back/left stone curb
    c.vline(7, 33, 39, stn[5])
    # Flagstone paving grid seams
    c.hline(8, 39, 36, flg[2])
    for gx in (15, 24, 32):
        c.vline(gx, 34, 39, flg[2])
    # Front stone curb lip (y=40) + chiseled vertical granite plinth face (y=41..43)
    c.hline(7, 40, 40, stn[5])
    c.rect(7, 41, 40, 43, stn[2])
    for bx in (15, 23, 32):
        c.vline(bx, 41, 43, stn[1])

    # Centered front stone threshold step jutting forward (x=18..29, y=40..45)
    c.rect(18, 40, 29, 45, stn[0])
    c.hline(19, 28, 41, stn[6])  # lit top tread
    c.hline(19, 28, 42, stn[4])
    c.rect(19, 43, 28, 44, stn[2])

    # --- 2) Back Timber Pillars & Built-In Waiting Benches (미인고 의자) ---
    # Back two pillars recessed in 3/4 depth (x=12..14, x=33..35, y=21..35)
    for bpx in (12, 33):
        c.rect(bpx, 21, bpx + 2, 35, dwd[0])
        c.vline(bpx + 1, 22, 34, brk[2])

    # Back & Side Wooden Waiting Benches with Lattice Backrests (x=10..37, y=28..36)
    # Back bench backrest lattice (x=13..34, y=28..31)
    c.hline(13, 34, 28, dwd[0])
    c.hline(13, 34, 29, cha[5])
    for lx in range(14, 34, 3):
        c.px(lx, 30, wod[3])
    # 3/4 Flat wooden bench seat across back (x=12..35, y=31..33)
    c.rect(12, 31, 35, 34, dwd[0])
    c.hline(13, 34, 32, flw[5])
    c.hline(13, 34, 33, flw[3])
    # Left & Right foreshortened side waiting benches extending forward (y=32..38)
    for sx0, is_l in ((10, True), (34, False)):
        c.rect(sx0, 32, sx0 + 3, 38, dwd[0])
        c.rect(sx0 + 1, 33, sx0 + 2, 36, flw[4] if is_l else flw[3])
        c.px(sx0 + 1, 37, wod[2])

    # --- 3) Foreground Open Front Columns on Carved Stone Drum Bases (x=8..12, x=35..39) ---
    for fx, is_left in ((9, True), (35, False)):
        # Carved round granite drum base (주초석, y=38..40)
        c.rect(fx - 1, 38, fx + 4, 40, stn[0])
        c.hline(fx, fx + 3, 38, stn[6] if is_left else stn[5])
        c.hline(fx, fx + 3, 39, stn[3])
        # Lacquered chestnut-crimson timber pillar (y=20..38)
        c.rect(fx, 20, fx + 3, 38, dwd[0])
        c.vline(fx + 1, 21, 37, aka[4] if is_left else brk[3])
        c.vline(fx + 2, 21, 37, brk[2])

    # Small wooden ferry schedule notice board hung on left front pillar (x=7..10, y=25..30)
    c.rect(7, 25, 10, 30, dwd[0])
    c.rect(8, 26, 9, 29, crm[5])
    c.px(8, 27, ink[1])
    c.px(9, 28, ink[1])

    # Carved front tie-beam & bracket frieze under eaves (x=9..38, y=20..22)
    c.rect(9, 20, 38, 22, dwd[0])
    c.hline(10, 37, 21, brk[3])
    for kx in (12, 18, 29, 35):
        c.px(kx, 21, aka[5])

    # Central warm red lantern suspended in open front archway (cx=24, y_top=21)
    draw_small_lantern(c, 24, 21)

    # --- 4) Pyramidal Curved Grey-Blue Tiled Roof (사모지붕, x=2..45, y=2..20) ---
    # Back upturned corner eaves peeking out at y=11..13 (3/4 roof perspective!)
    for bx, dir_s in ((6, -1), (41, 1)):
        c.rect(bx, 11, bx - dir_s, 13, ibu[0])
        c.px(bx, 11, ibu[6])
        c.px(bx, 12, ibu[4])

    # Four-sided curved pyramidal roof slopes converging at central finial (cx=23.5, y=5)
    for ry in range(5, 20):
        t = (ry - 5) / 14.0
        half_w = int(round(2 + 16.5 * (t ** 0.92)))
        lx = 24 - half_w
        rx = 23 + half_w
        # Dramatic flying-eave corner flare near bottom (y=15..18)
        if 15 <= ry <= 18:
            flare = 19 - ry
            lx -= flare
            rx += flare
        c.px(lx, ry, ibu[0])
        c.px(rx, ry, ibu[0])
        for x in range(lx + 1, rx):
            dx_c = x - 23.5
            # Diagonal hip ridges running from apex (23.5, 5) to front corners (4, 19) and (43, 19)
            hip_x = 1.5 + 18.0 * t
            on_left_hip = abs(dx_c + hip_x) <= 0.85
            on_right_hip = abs(dx_c - hip_x) <= 0.85

            if on_left_hip:
                col = ibu[6]
            elif on_right_hip:
                col = ibu[4]
            elif dx_c < -hip_x:
                # Left side roof slope (brightly sunlit from top-left!)
                col = ibu[6] if (x + ry) % 2 == 0 else ibu[5]
            elif dx_c > hip_x:
                # Right side roof slope (deep cool slate shadow)
                col = ibu[2] if (x + ry) % 2 == 0 else ibu[1]
            else:
                # Broad front 3/4 roof face with vertical ribbed tile courses (기와 골)
                rib = (x - 24) % 3
                if rib == 0:
                    col = ibu[5] if x < 24 else ibu[4]
                elif rib == 1:
                    col = kaw[4] if x < 24 else ibu[3]
                else:
                    col = ibu[2]
            c.px(x, ry, col)

    # Eave drip-tile rim (막새, y=19..20) + upturned left/right corner horns
    c.hline(6, 41, 19, ibu[5])
    for mx in range(7, 41, 3):
        c.px(mx, 19, ibu[7])
    c.hline(6, 41, 20, ibu[0])
    # Left upturned flying eave tip (x=2..6, y=14..18)
    c.line(6, 19, 2, 15, ibu[0])
    c.line(6, 18, 3, 15, ibu[7])
    c.px(2, 14, ibu[0])
    c.px(3, 14, ibu[7])
    # Right upturned flying eave tip (x=41..45, y=14..18)
    c.line(41, 19, 45, 15, ibu[0])
    c.line(41, 18, 44, 15, ibu[5])
    c.px(45, 14, ibu[0])
    c.px(44, 14, ibu[6])

    # Central Carved Stone/Brass Gourd Roof Finial (절병통/보주, x=22..25, y=2..6)
    c.rect(22, 3, 25, 6, ibu[0])
    c.hline(23, 24, 2, ibu[0])
    c.px(23, 3, org[5])
    c.px(24, 3, org[4])
    c.px(23, 4, ibu[6])
    c.px(24, 4, ibu[4])
    c.hline(22, 25, 5, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-riv-lnt — 32x64px (2x4, Class A)
# 나루터 야간 항로 안내 높은 등대 기둥 — Tall wooden riverside beacon mast
# suspending a bright glowing oil lantern.
# ---------------------------------------------------------------------------
def make_riv_lnt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    stn = R["stone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    ear = R["earth"]
    red = R["red"]
    org = R["orange"]
    whi = R["white"]
    crm = R["cream"]

    # Ground contact shadow beneath heavy stone pedestal
    c.ellipse(14.5, 59.5, 11.5, 2.8, kur[0])
    c.hline(6, 23, 61, kur[1])

    # --- 1) Carved Granite Foundation Plinth (x=4..24, y=52..60) ---
    c.rect(4, 52, 24, 60, stn[0])
    c.px(4, 52, None)
    c.px(24, 52, None)
    # 3/4 Top granite slab plane (y=53..55)
    c.rect(5, 53, 23, 55, stn[4])
    c.hline(5, 22, 53, stn[6])
    c.vline(5, 53, 55, stn[5])
    # Front chiseled stone block face (y=56..59)
    c.rect(5, 56, 23, 59, stn[2])
    c.hline(5, 23, 56, stn[3])
    c.vline(14, 56, 59, stn[1])

    # Diagonal timber shore braces flanking mast base (x=6..10 and x=18..22, y=47..54)
    c.line(11, 47, 6, 54, dwd[0])
    c.line(11, 48, 7, 54, flw[4])
    c.line(17, 47, 22, 54, dwd[0])
    c.line(17, 48, 21, 54, wod[2])

    # Twin Vertical Granite Clamping Cheeks (협주석, x=9..12 and x=16..19, y=43..55)
    for cx0, is_l in ((9, True), (16, False)):
        c.rect(cx0, 43, cx0 + 2, 55, stn[0])
        c.px(cx0 + 1, 43, stn[6] if is_l else stn[5])
        c.vline(cx0 + 1, 44, 54, stn[4] if is_l else stn[3])
    # Two forged iron clamping bolts pinning mast between stone cheeks (y=46, y=51)
    for by in (46, 51):
        c.hline(9, 18, by, kur[1])
        c.px(10, by, stl[5])
        c.px(17, by, stl[4])

    # --- 2) Tall Tapered Hardwood Beacon Mast (x=12..16, y=4..54) ---
    c.rect(12, 5, 16, 54, dwd[0])
    for y in range(6, 54):
        c.px(13, y, cha[6] if y < 30 else cha[5])  # sunlit left mast edge
        c.px(14, y, flw[3])
        c.px(15, y, wod[2])
        if y % 7 == 0:
            c.px(14, y, wod[2])

    # Forged iron mast hoops at intervals
    for hy in (16, 27, 38):
        c.hline(12, 16, hy, kur[1])
        c.px(13, hy, stl[5])
        c.px(14, hy, stl[3])

    # Taut hemp halyard rope descending left side of mast to tie-off cleat (x=10..11, y=12..42)
    c.vline(11, 12, 41, ear[4])
    # Wooden rope cleat & coiled halyard bundle at y=39..43
    c.rect(9, 39, 12, 42, dwd[0])
    c.px(10, 40, cha[6])
    c.px(11, 40, ear[4])
    c.px(10, 41, ear[3])

    # Masthead Carved Finial Cap (x=11..17, y=2..6)
    c.rect(11, 4, 17, 6, kaw[0])
    c.hline(12, 16, 5, kaw[5])
    c.rect(13, 2, 15, 4, dwd[0])
    c.px(14, 2, org[5])
    c.px(14, 3, org[4])

    # --- 3) Upper Cantilevered Cross-Arm & Knee Brace (x=9..28, y=8..16) ---
    # Diagonal wooden knee strut supporting arm (x=16..21, y=11..16)
    c.line(16, 16, 21, 11, dwd[0])
    c.line(16, 15, 20, 11, aka[4])

    # Horizontal lacquered cantilever beam projecting right over river (x=9..28, y=8..11)
    c.rect(9, 8, 28, 11, dwd[0])
    c.hline(10, 27, 9, aka[5])   # 3/4 top edge of arm
    c.hline(10, 27, 10, brk[3])  # front face of arm
    # Upturned carved cloud-scroll tip at right end of arm (x=27..29, y=7..10)
    c.rect(27, 7, 29, 10, dwd[0])
    c.px(28, 8, org[5])
    c.px(27, 9, aka[4])

    # Small river-crossing wooden sign plaque hung on left stub of cross-arm (x=7..10, y=12..19)
    c.vline(9, 11, 12, dwd[0])
    c.rect(7, 13, 10, 19, dwd[0])
    c.rect(8, 14, 9, 18, ced[5])
    c.px(8, 15, red[3])
    c.px(9, 17, dwd[2])

    # --- 4) Suspended Glowing Hexagonal River Beacon Oil Lantern (x=18..30, y=11..33) ---
    # Iron suspension hook & chain under cross-arm at x=24
    c.vline(24, 11, 13, kur[1])
    c.px(24, 12, stl[5])

    # Mini curved blue-grey tiled rain canopy over beacon lantern (x=18..30, y=13..17)
    for ry, hw in ((13, 2), (14, 4), (15, 6)):
        c.hline(24 - hw, 24 + hw, ry, kaw[0])
        for rx in range(24 - hw + 1, 24 + hw):
            c.px(rx, ry, kaw[6] if rx <= 24 else kaw[4])
    c.hline(18, 30, 16, kaw[5])
    c.px(18, 15, kaw[7])
    c.px(30, 15, kaw[6])
    c.hline(19, 29, 17, kaw[0])

    # Hexagonal wooden-framed beacon lantern body (x=20..28, y=18..26)
    c.rect(20, 18, 28, 26, dwd[0])
    # Warm glowing oiled-paper glass panes + bright white-gold oil flame core!
    c.rect(21, 19, 27, 25, org[3])
    c.rect(22, 19, 26, 25, org[4])
    c.rect(23, 20, 25, 24, org[5])
    c.px(24, 21, whi[6])  # brilliant beacon flame wick
    c.px(24, 22, whi[6])
    c.px(23, 22, crm[6])
    # Crimson lacquered vertical corner ribs dividing hexagonal lantern faces
    c.vline(22, 18, 26, brk[2])
    c.vline(26, 18, 26, brk[2])
    c.hline(21, 27, 18, aka[4])
    c.hline(21, 27, 26, aka[3])

    # Brass bottom ring & swaying crimson silk beacon tassel (x=23..25, y=27..33)
    c.hline(22, 26, 27, dwd[0])
    c.hline(23, 25, 27, org[4])
    c.px(24, 28, org[5])
    c.vline(24, 29, 32, red[3])
    c.px(23, 30, red[4])
    c.px(25, 31, red[2])
    c.px(24, 33, red[2])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-riv-reed — 48x32px (3x2, Class B)
# 물가 무성한 갈대·부들 수초 군락(바닥) — Lush cluster of riverbank reeds,
# cattails, and smooth wet pebbles.
# ---------------------------------------------------------------------------
def make_riv_reed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    soi = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    tel = R["teal"]
    stn = R["stone"]
    kaw = R["kawara"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kur = R["kuro"]

    # --- 1) Organic Wet Riverbank Mud, Moss & Smooth Cobble Base (y=21..30) ---
    # Irregular overlapping ground shadow pockets (NO rectangular mat!)
    c.ellipse(13.0, 26.5, 9.5, 3.0, kur[0])
    c.ellipse(25.0, 27.0, 10.5, 3.2, kur[0])
    c.ellipse(36.5, 26.0, 8.5, 2.8, kur[0])

    # Damp mossy riverbank mud pockets around reed roots
    c.ellipse(13.5, 25.5, 8.0, 2.3, mos[1])
    c.ellipse(25.0, 26.0, 9.0, 2.5, fol[0])
    c.ellipse(36.0, 25.0, 7.2, 2.2, mos[1])

    # Helper for arching organic reed/sedge blades
    def draw_blade(x0: int, y0: int, x1: int, y1: int, bend: float, col_base: RGBA, col_tip: RGBA, outline_back: bool = False) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0)) + 3
        for i in range(steps + 1):
            t = i / steps
            # Quadratic Bezier-like arch bowing outward
            px_f = x0 + (x1 - x0) * t + bend * math.sin(math.pi * t)
            py_f = y0 + (y1 - y0) * t - abs(bend) * 0.35 * math.sin(math.pi * t)
            xi, yi = int(round(px_f)), int(round(py_f))
            col = col_base if t < 0.55 else col_tip
            if outline_back:
                c.px(xi + 1, yi, fol[0])
            c.px(xi, yi, col)

    # --- 2) Back-Layer Deep Teal & Dark Emerald Reed Blades (fanning left & right) ---
    back_blades = [
        (9, 25, 3, 14, -1.5, fol[1], tel[2]),
        (11, 25, 6, 9, -1.2, fol[0], fol[2]),
        (13, 25, 14, 7, 0.5, fol[1], fol[3]),
        (16, 25, 20, 10, 1.2, fol[0], tel[2]),
        (21, 26, 17, 8, -1.0, fol[1], fol[2]),
        (24, 26, 25, 6, 0.6, fol[0], fol[3]),
        (27, 26, 31, 8, 1.4, fol[1], tel[2]),
        (30, 26, 34, 12, 1.8, fol[0], fol[2]),
        (34, 25, 31, 9, -0.8, fol[1], fol[3]),
        (37, 25, 41, 9, 1.5, fol[0], tel[2]),
        (39, 25, 45, 14, 2.0, fol[1], fol[2]),
    ]
    for args in back_blades:
        draw_blade(*args, outline_back=False)

    # --- 3) Feathery Wind-Swept Silver-Cream Reed Plumes (갈대 꽃이삭, arching upper-right) ---
    plumes = [
        # (stem_x0, stem_y0, head_x, head_y)
        (13, 25, 16, 7),
        (26, 26, 30, 6),
        (37, 25, 41, 8),
    ]
    for sx0, sy0, hx, hy in plumes:
        draw_blade(sx0, sy0, hx, hy, 0.8, mid[3], mid[5], outline_back=True)
        # Feathery drooping wind-blown plume head (4~5px plume spray to upper-right)
        for pstep in range(5):
            px_p = hx + pstep
            py_p = hy - (1 if pstep in (1, 2) else 0) + (1 if pstep == 4 else 0)
            c.px(px_p, py_p + 1, mid[4])
            c.px(px_p, py_p, crm[5] if pstep < 3 else mid[6])
            if pstep in (1, 2, 3):
                c.px(px_p, py_p - 1, crm[6] if pstep == 1 else cha[7])

    # --- 4) Signature Velvet-Brown Cattail Spikes (부들 이삭, 4 staggered vertical stalks) ---
    cattails = [
        # (cx, y_root, y_cigar_top, y_cigar_bot)
        (9, 25, 8, 13),
        (22, 26, 5, 11),
        (28, 26, 10, 15),
        (36, 25, 7, 12),
    ]
    for cx_t, yr, y_top, y_bot in cattails:
        # Crisp upright stalk from root to cattail base
        c.vline(cx_t, y_bot + 1, yr, grn[2])
        c.vline(cx_t + 1, y_bot + 1, yr, fol[0])
        # Thin golden spike tip rising 2px above velvety brown cylinder
        c.px(cx_t, y_top - 2, cha[5])
        c.px(cx_t, y_top - 1, cha[6])
        # Plump cylindrical dark-brown cattail head (3px wide with dark outline & warm left highlight)
        for cy in range(y_top, y_bot + 1):
            c.px(cx_t - 1, cy, ear[3] if cy < y_bot else soi[2])  # warm velvety highlight
            c.px(cx_t, cy, soi[2] if cy == y_top else soi[1])
            c.px(cx_t + 1, cy, dwd[0])  # crisp dark shadow edge
        c.px(cx_t, y_top, ear[3])

    # --- 5) Foreground Sunlit Emerald & Chartreuse Arching Reed Blades ---
    front_blades = [
        (8, 26, 3, 18, -1.6, grn[3], lwn[5]),
        (10, 26, 6, 12, -1.1, fol[4], fol[6]),
        (12, 26, 14, 11, 0.9, grn[3], grn[5]),
        (15, 26, 19, 15, 1.5, lwn[3], lwn[5]),
        (20, 27, 16, 13, -1.3, fol[4], fol[5]),
        (23, 27, 24, 10, 0.7, grn[4], grn[5]),
        (25, 27, 29, 14, 1.4, lwn[4], fol[6]),
        (29, 27, 33, 17, 1.8, grn[3], lwn[5]),
        (33, 26, 30, 13, -1.0, fol[4], fol[5]),
        (35, 26, 39, 12, 1.2, grn[3], grn[5]),
        (38, 26, 44, 17, 2.0, lwn[3], lwn[5]),
    ]
    for args in front_blades:
        draw_blade(*args, outline_back=True)

    # --- 6) Smooth Wet Riverbank Pebbles & Mossy Stones Nestled Around Roots (y=23..29) ---
    def draw_wet_pebble(cx: float, cy: float, rx: float, ry: float, mossy: bool = False) -> None:
        c.ellipse(cx, cy + 0.4, rx + 0.8, ry + 0.6, stn[0])
        c.ellipse(cx, cy, rx, ry, kaw[3] if not mossy else mos[2])
        # Top-left wet specular stone highlight
        c.px(int(round(cx - rx * 0.4)), int(round(cy - ry * 0.4)), cwh[5] if not mossy else mos[4])
        c.px(int(round(cx)), int(round(cy - ry * 0.4)), stn[5] if not mossy else mos[3])
        c.px(int(round(cx + rx * 0.4)), int(round(cy + ry * 0.3)), kaw[1])

    pebbles = [
        (6.5, 26.5, 2.4, 1.5, False),
        (11.0, 27.5, 2.0, 1.2, True),
        (16.5, 27.0, 2.8, 1.6, False),
        (21.0, 28.0, 1.8, 1.2, False),
        (26.5, 28.0, 2.6, 1.5, True),
        (31.5, 27.2, 2.2, 1.4, False),
        (37.0, 27.0, 2.8, 1.6, False),
        (41.5, 26.0, 2.1, 1.3, True),
    ]
    for px_c, py_c, prx, pry, pmoss in pebbles:
        draw_wet_pebble(px_c, py_c, prx, pry, mossy=pmoss)

    # Tiny wet water-edge glints along bottom-front pebbles
    for wx, wy in ((8, 29), (18, 29), (29, 29), (39, 29)):
        c.px(wx, wy, gls[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-riv-boat", 5, 3, "Class A", make_riv_boat),
    ("mu-w02-riv-samp", 4, 2, "Class A", make_riv_samp),
    ("mu-w02-riv-pier", 4, 2, "Class A", make_riv_pier),
    ("mu-w02-riv-net", 3, 3, "Class A", make_riv_net),
    ("mu-w02-riv-bask", 2, 2, "Class A", make_riv_bask),
    ("mu-w02-riv-cargo", 3, 2, "Class A", make_riv_cargo),
    ("mu-w02-riv-will", 4, 4, "Class B", make_riv_will),
    ("mu-w02-riv-pav", 3, 3, "Class A", make_riv_pav),
    ("mu-w02-riv-lnt", 2, 4, "Class A", make_riv_lnt),
    ("mu-w02-riv-reed", 3, 2, "Class B", make_riv_reed),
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
    cell_w, cell_h = 360, 348
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b08 River Ferry, Pleasure Boat & Floating Market (4x QA + 1x | murim-wuxia.json)",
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
        stage_y = y0 + 12 + (260 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
