#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp03_b09.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b09
Title: 네온 카지노·하이롤러 룸·경마 단말 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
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
# 1. cp-w03-cas-roul (4x3 = 64x48, Class A)
# Emerald-and-gold cyber casino roulette table with glowing spinning wheel and chips.
# ---------------------------------------------------------------------------
def make_cas_roul() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    dw = R["darkwood"]
    wd = R["wood"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    tea = R["teal"]
    gls = R["glass"]
    red = R["red"]
    pnk = R["pink"]
    crm = R["cream"]
    whi = R["white"]
    mapl = R["maple"]

    # Ground contact shadow + subtle emerald/gold floor neon bounce
    c.rect(5, 42, 58, 45, asp[0])
    c.hline(8, 55, 46, asp[1])
    c.hline(12, 26, 45, tea[0])
    c.hline(36, 51, 45, grn[0])

    # --- 1) Pedestal Legs & Sculpted Art-Deco Front Apron (y=28..44) ---
    # Left & right sculpted mahogany + gilded brass pedestal columns
    c.rect(8, 30, 21, 43, dw[0])
    c.rect(9, 31, 20, 42, dw[2])
    c.vline(9, 31, 41, wd[3])
    c.frame(11, 33, 18, 40, yel[2])
    c.hline(12, 17, 34, yel[4])
    c.hline(13, 16, 37, tea[4])      # recessed neon emerald bar
    c.hline(14, 15, 37, gls[6])
    # Left brass plinth foot
    c.rect(7, 42, 22, 44, dw[0])
    c.hline(8, 21, 42, yel[4])
    c.hline(8, 21, 43, yel[2])

    c.rect(42, 30, 55, 43, dw[0])
    c.rect(43, 31, 54, 42, dw[2])
    c.vline(43, 31, 41, wd[3])
    c.frame(45, 33, 52, 40, yel[2])
    c.hline(46, 51, 34, yel[3])
    c.hline(47, 50, 37, tea[4])
    c.hline(48, 49, 37, gls[5])
    # Right brass plinth foot
    c.rect(41, 42, 56, 44, dw[0])
    c.hline(42, 55, 42, yel[3])
    c.hline(42, 55, 43, yel[1])

    # Central dark-steel & gold art-deco bridge beam between pedestals (x=21..42, y=30..40)
    c.rect(21, 30, 42, 40, kur[0])
    c.rect(22, 31, 41, 38, kur[2])
    c.hline(22, 41, 31, yel[3])
    c.hline(22, 41, 39, yel[2])
    # Art-deco diamond & neon emerald chevron on front center apron
    c.hline(25, 38, 34, tea[3])
    c.hline(27, 36, 35, tea[5])
    c.rect(30, 33, 33, 36, yel[4])
    c.rect(31, 34, 32, 35, whi[6])

    # --- 2) Table Skirt / Glowing Neon Under-Rail Trim (x=3..60, y=27..31) ---
    c.rect(3, 27, 60, 31, dw[0])
    c.px(3, 31, None)
    c.px(60, 31, None)
    c.hline(4, 59, 28, yel[4])
    c.hline(4, 36, 28, yel[5])
    c.hline(4, 59, 29, tea[4])       # full-width cyber neon rim
    c.hline(7, 30, 29, gls[6])
    c.hline(35, 55, 29, tea[5])
    c.hline(4, 59, 30, yel[2])

    # --- 3) 3/4 Top Tabletop Plane (x=2..61, y=5..27) ---
    # Outer dark mahogany + gold trim silhouette with rounded corners
    c.rect(2, 5, 61, 27, dw[0])
    for rx, ry in (
        (2, 5), (3, 5), (2, 6),
        (61, 5), (60, 5), (61, 6),
        (2, 27), (3, 27), (2, 26),
        (61, 27), (60, 27), (61, 26),
    ):
        c.px(rx, ry, None)

    # Padded mahogany & gold rail around perimeter
    c.rect(4, 6, 59, 26, dw[3])
    c.hline(5, 58, 6, wd[5])         # top-left directional highlight on wood rail
    c.vline(4, 7, 25, wd[4])
    c.vline(59, 7, 25, dw[1])
    c.hline(5, 58, 26, dw[2])

    # Inner neon cyan-emerald piping & gilded brass bezel (x=6..57, y=8..24)
    c.frame(6, 8, 57, 24, yel[3])
    c.hline(6, 42, 8, yel[5])
    c.vline(6, 8, 21, yel[4])
    # Corner gold clasps
    for gx, gy in ((4, 6), (58, 6), (4, 25), (58, 25)):
        c.rect(gx, gy, gx + 1, gy + 1, yel[4])
    c.px(4, 6, whi[6])

    # Recessed emerald casino felt playfield (x=7..56, y=9..23)
    c.rect(7, 9, 56, 23, grn[2])
    c.hline(7, 56, 9, grn[1])        # recessed inner shadow under top rail
    c.vline(7, 9, 23, grn[1])
    c.rect(8, 10, 55, 22, grn[3])
    c.rect(28, 10, 48, 18, grn[4])   # subtle bright felt illumination on center

    # Dealer's recessed brass & chip rack at top-center rail (x=28..45, y=6..8)
    c.rect(28, 6, 45, 8, kur[0])
    c.frame(28, 6, 45, 8, yel[3])
    for cx, col in ((30, red[4]), (32, red[3]), (34, yel[5]), (36, gls[5]), (38, pnk[4]), (40, grn[5]), (42, whi[5])):
        c.vline(cx, 7, 7, col)
        c.px(cx + 1, 7, col)

    # --- 4) Left Bay: Sunken Mahogany Bowl & Glowing Spinning Roulette Wheel (cx=17.5, cy=16) ---
    c.ellipse(17.5, 16.0, 9.8, 7.2, dw[0])
    c.ellipse(17.5, 16.0, 8.8, 6.4, dw[2])
    # Gold outer wheel rim + neon cyan ball track
    c.ellipse(17.5, 16.0, 8.0, 5.7, yel[4])
    c.ellipse(17.5, 16.0, 7.1, 5.0, tea[4])
    c.ellipse(17.5, 16.0, 6.2, 4.3, kur[1])

    # Alternating crimson, black-kuro, and emerald-0 pockets around wheel ring
    for deg in range(0, 360, 24):
        rad = math.radians(deg)
        px = int(round(17.5 + 5.0 * math.cos(rad)))
        py = int(round(16.0 + 3.3 * math.sin(rad)))
        if deg == 0:
            pcol = grn[5]
        elif (deg // 24) % 2 == 0:
            pcol = red[4]
        else:
            pcol = kur[0]
        c.px(px, py, pcol)

    # Golden inner cone & cross-turret spindle
    c.ellipse(17.5, 16.0, 3.4, 2.4, yel[3])
    c.hline(15, 20, 16, yel[5])
    c.vline(17, 14, 18, yel[5])
    c.px(17, 15, whi[6])             # gleaming spindle apex
    # Spinning white-hot cyber roulette ball + cyan motion trail on upper-right track
    c.px(22, 13, whi[6])
    c.px(21, 12, gls[6])
    c.px(20, 12, tea[5])
    # Top-left rim highlight on bowl
    c.px(11, 12, yel[5])
    c.px(12, 11, whi[6])

    # --- 5) Right Bay: Roulette Betting Grid & Stacked High-Roller Chips (x=29..54, y=10..22) ---
    # Zero green triangle/box at x=29..31, y=11..19
    c.rect(29, 11, 31, 19, grn[4])
    c.frame(29, 11, 31, 19, crm[5])
    c.px(30, 15, whi[6])

    # 3 rows x 6 columns numbered crimson/obsidian pockets (x=31..49, y=11..19)
    for col_i in range(6):
        bx = 32 + col_i * 3
        for row_i in range(3):
            by = 11 + row_i * 3
            cell_col = red[3] if (col_i + row_i) % 2 == 0 else kur[1]
            c.rect(bx, by, bx + 1, by + 1, cell_col)
        c.vline(bx + 2, 11, 19, crm[4])
    c.hline(31, 50, 11, crm[5])
    c.hline(31, 50, 14, crm[4])
    c.hline(31, 50, 17, crm[4])
    c.hline(31, 50, 19, crm[5])

    # Outside dozen / red-black betting boxes along y=20..22
    c.frame(32, 19, 50, 22, yel[4])
    c.vline(38, 19, 22, yel[4])
    c.vline(44, 19, 22, yel[4])
    c.rect(34, 20, 36, 21, red[4])
    c.rect(40, 20, 42, 21, kur[0])

    # Stacked colorful casino chips placed across the betting layout & rail
    # Tall gold stack at (36, 13..15)
    c.vline(36, 13, 15, yel[3])
    c.vline(37, 13, 15, yel[4])
    c.px(36, 12, whi[6])
    c.px(37, 12, yel[5])
    # Cyan holo chip stack at (43, 15..17)
    c.vline(43, 15, 17, tea[4])
    c.px(43, 14, gls[6])
    # Magenta & red stack near right end (52..53, 13..16)
    c.vline(52, 13, 16, pnk[3])
    c.vline(53, 13, 16, pnk[4])
    c.px(52, 12, pnk[5])
    c.px(53, 12, whi[6])
    # Winning golden dolly marker on (40, 11..13)
    c.vline(40, 11, 13, yel[5])
    c.px(40, 10, whi[6])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-cas-card (4x2 = 64x32, Class A)
# Semi-circular dark velvet card table with glowing cyan betting circles and chip tray.
# ---------------------------------------------------------------------------
def make_cas_card() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    dw = R["darkwood"]
    mapl = R["maple"]
    nav = R["navy"]
    tea = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]

    # Curved ground contact shadow beneath semi-circular base
    c.ellipse(31.5, 21.0, 27.5, 9.5, asp[0])
    c.rect(5, 3, 58, 20, None)       # keep shadow strictly under lower front arc
    c.hline(15, 48, 30, asp[1])
    c.hline(22, 41, 29, gls[1])      # subtle cyan underglow bounce

    # --- 1) Curved 3/4 Pedestal Apron & Twin Gilded Support Pillars (y=16..28) ---
    # Semi-circular darkwood & obsidian skirt dropping 8px below the curved tabletop rim
    for y in range(15, 29):
        for x in range(4, 60):
            dx = (x - 31.5) / 26.5
            # Shift ellipse center down by 7px for vertical front elevation face
            dy_bot = (y - 14.0) / 14.2
            if y >= 15 and dx * dx + dy_bot * dy_bot <= 1.0:
                if dx * dx + ((y - 14.0) / 13.0) ** 2 > 1.0:
                    c.px(x, y, dw[0])
                else:
                    # Shaded cylindrical wood + dark-steel skirt (brighter on left, darker on right)
                    if x < 18:
                        col = dw[3]
                    elif x < 40:
                        col = kur[2]
                    else:
                        col = kur[1]
                    c.px(x, y, col)

    # Ornate gold art-deco molding & cyan LED strip curving along the front apron
    for x in range(7, 57):
        dx = (x - 31.5) / 25.5
        if abs(dx) <= 1.0:
            y_arc = int(round(8.0 + 13.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.px(x, y_arc + 1, yel[4] if x < 34 else yel[3])
            c.px(x, y_arc + 2, gls[5] if 16 <= x <= 46 else tea[4])
            c.px(x, y_arc + 5, yel[2])

    # Left, center, and right brass vertical trim pilasters on front apron
    for px in (15, 31, 32, 47):
        for py in range(20, 27):
            if c.buf[py, px, 3] == 255:
                c.px(px, py, yel[4] if px <= 31 else yel[2])

    # --- 2) Semi-Circular 3/4 Top Plane (Straight Dealer Back y=3 + Curved Player Front) ---
    # Outer dark outline + padded burgundy-mahogany VIP armrest rail
    for y in range(3, 23):
        for x in range(4, 60):
            dx = (x - 31.5) / 27.5
            dy = (y - 6.0) / 15.8
            in_outer = (y >= 3) and (dx * dx + dy * dy <= 1.0 or (y <= 6 and 5 <= x <= 58))
            if not in_outer:
                continue
            dx_in = (x - 31.5) / 23.8
            dy_in = (y - 6.2) / 12.6
            in_felt = (y >= 6) and (dx_in * dx_in + dy_in * dy_in <= 1.0)
            if in_felt:
                # Deep midnight-navy & dark-teal cyber velvet tabletop
                if y == 6:
                    c.px(x, y, ink[0])
                elif (x + y) % 7 == 0 and y < 14:
                    c.px(x, y, nav[2])
                else:
                    c.px(x, y, nav[1] if x < 42 else nav[0])
            else:
                # Border outline vs plush padded burgundy-leather armrest
                dx_edge = (x - 31.5) / 26.3
                dy_edge = (y - 6.0) / 14.7
                if y == 3 or (y > 6 and dx_edge * dx_edge + dy_edge * dy_edge > 1.0) or x in (4, 59):
                    c.px(x, y, dw[0])
                else:
                    if y == 4 or (x < 22 and y < 16):
                        c.px(x, y, mapl[3])
                    elif x < 44:
                        c.px(x, y, mapl[2])
                    else:
                        c.px(x, y, mapl[1])

    # Clean corner rounding on straight dealer back edge (y=3..4)
    for cx, cy in ((4, 3), (5, 3), (4, 4), (59, 3), (58, 3), (59, 4)):
        c.px(cx, cy, None)
    c.hline(6, 57, 3, dw[0])
    c.hline(6, 44, 4, mapl[4])       # top-left highlight on padded back rail
    # Brass corner & armrest cup-holder accents along curved rail
    for hx, hy in ((8, 9), (15, 16), (31, 20), (48, 16), (55, 9)):
        c.rect(hx, hy, hx + 1, hy, yel[4])
        c.px(hx, hy, yel[5])

    # --- 3) Dealer Chip Tray, Card Shoe & Discard Rack (y=5..8) ---
    # Central recessed gilded chip tray (x=24..39, y=5..8)
    c.rect(24, 5, 39, 8, kur[0])
    c.frame(24, 5, 39, 8, yel[3])
    c.hline(24, 35, 5, yel[5])
    for tx, tcol in ((26, red[4]), (28, yel[5]), (30, gls[5]), (32, pnk[4]), (34, tea[5]), (36, whi[6])):
        c.vline(tx, 6, 7, tcol)
        c.vline(tx + 1, 6, 7, tcol)

    # Left holographic card shoe (x=14..19, y=5..8)
    c.rect(14, 5, 19, 8, kur[0])
    c.rect(15, 6, 18, 7, gls[4])
    c.px(15, 6, whi[6])
    c.px(18, 7, pnk[4])

    # Right discard holder with red-backed cyber deck (x=44..48, y=5..8)
    c.rect(44, 5, 48, 8, kur[0])
    c.rect(45, 6, 47, 7, red[4])
    c.px(45, 6, yel[5])

    # Semi-circular golden insurance arc line across felt
    for x in range(15, 49):
        dx = (x - 31.5) / 18.0
        if abs(dx) <= 1.0:
            iy = int(round(7.2 + 5.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.px(x, iy, yel[3])

    # --- 4) 5 Glowing Cyan Betting Circles + Floating Holo-Cards & Chips ---
    spots = [(12, 11), (20, 14), (31, 16), (43, 14), (51, 11)]
    for idx, (sx, sy) in enumerate(spots):
        # Glowing cyan betting ring (3x2 / 4x3 pixel ring)
        c.hline(sx - 1, sx + 1, sy - 1, gls[5])
        c.hline(sx - 1, sx + 1, sy + 1, tea[4])
        c.px(sx - 2, sy, tea[4])
        c.px(sx + 2, sy, gls[5])
        c.px(sx, sy, nav[1])

        # Mini holographic cards & bet chips on active seats (seats 1, 2, 3)
        if idx == 1:
            # 2 crisp holo cards + gold chip
            c.rect(sx - 1, sy - 3, sx, sy - 1, whi[6])
            c.px(sx, sy - 2, red[4])
            c.rect(sx + 1, sy - 4, sx + 2, sy - 2, gls[6])
            c.px(sx - 2, sy, yel[5])
        elif idx == 2:
            # Blackjack centerpiece: glowing cyan-white & magenta holo projection cards + tall gold stack
            c.rect(sx - 2, sy - 4, sx - 1, sy - 2, whi[6])
            c.px(sx - 2, sy - 3, red[4])
            c.rect(sx + 1, sy - 5, sx + 2, sy - 3, gls[6])
            c.px(sx + 2, sy - 4, pnk[4])
            c.vline(sx, sy - 1, sy, yel[5])
            c.px(sx, sy - 2, whi[6])
        elif idx == 3:
            c.rect(sx - 1, sy - 3, sx, sy - 1, crm[6])
            c.px(sx + 1, sy, red[4])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-cas-slot (3x3 = 48x48, Class A)
# Trio of ornate gold-and-magenta cyber slot machines with bright spinning reels.
# ---------------------------------------------------------------------------
def make_cas_slot() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    nav = R["navy"]
    crm = R["cream"]
    whi = R["white"]
    dw = R["darkwood"]

    # Ground contact shadow + magenta/gold neon floor bounce
    c.rect(2, 43, 45, 45, asp[0])
    c.hline(4, 43, 46, asp[1])
    c.hline(7, 15, 45, pnk[0])
    c.hline(19, 29, 45, yel[0])
    c.hline(33, 41, 45, pnk[0])

    # Shared heavy casino podium plinth along bottom (x=1..46, y=39..44)
    c.rect(1, 39, 46, 44, kur[0])
    c.px(1, 44, None)
    c.px(46, 44, None)
    c.rect(2, 40, 45, 43, kur[2])
    c.hline(2, 45, 40, yel[4])       # polished brass podium trim
    c.hline(2, 30, 40, yel[5])
    c.hline(3, 44, 42, pnk[4])       # continuous neon magenta base strip

    # Three side-by-side slot machine cabinets: Left (x=2..15), Center (x=17..30), Right (x=32..45)
    machines = [
        (2, 15, False, "left"),
        (17, 30, True, "center"),    # center jackpot unit has taller flashing beacon
        (32, 45, False, "right"),
    ]

    for x0, x1, is_jackpot, kind in machines:
        top_y = 3 if is_jackpot else 5

        # Flashing rooftop jackpot beacon tower on each machine
        mx = (x0 + x1) // 2
        if is_jackpot:
            c.rect(mx - 2, 0, mx + 2, 3, kur[0])
            c.rect(mx - 1, 1, mx + 1, 2, yel[5])
            c.px(mx, 1, whi[6])
        else:
            c.rect(mx - 1, 2, mx + 1, 4, kur[0])
            c.px(mx, 3, pnk[5] if kind == "left" else gls[6])

        # --- A) Arched Ornate Gold-and-Magenta Topper Marquee (y=top_y..11) ---
        c.rect(x0, top_y, x1, 11, kur[0])
        c.px(x0, top_y, None)
        c.px(x1, top_y, None)
        c.frame(x0 + 1, top_y + 1, x1 - 1, 10, yel[4])
        c.hline(x0 + 1, x1 - 3, top_y + 1, yel[5])
        c.rect(x0 + 2, top_y + 2, x1 - 2, 9, pnk[1] if not is_jackpot else red[2])
        # Neon marquee header tubes & "777" / crown lights
        c.hline(x0 + 3, x1 - 3, top_y + 3, pnk[5] if not is_jackpot else yel[5])
        c.hline(x0 + 4, x1 - 4, top_y + 4, whi[6] if is_jackpot else gls[6])
        c.px(x0 + 3, 9, gls[5])
        c.px(x1 - 3, 9, gls[5])

        # --- B) 3/4 Sloped Upper Cabinet Hood (y=11..14) ---
        c.rect(x0, 11, x1, 14, kur[0])
        c.rect(x0 + 1, 12, x1 - 1, 13, yel[3])
        c.hline(x0 + 1, x1 - 2, 12, yel[5])   # top-left metallic gold plane highlight
        c.px(x0 + 2, 12, whi[6])

        # --- C) Main Reel Display Housing (y=15..25) ---
        c.rect(x0, 15, x1, 25, kur[0])
        # Magenta neon side pilasters flanking the reel glass
        c.vline(x0 + 1, 15, 24, pnk[4])
        c.vline(x1 - 1, 15, 24, pnk[3])
        if is_jackpot:
            c.vline(x0 + 1, 15, 21, pnk[5])

        # Gold reel bezel (x0+2 .. x1-2, y=15..24)
        c.frame(x0 + 2, 15, x1 - 2, 24, yel[3])
        # 3 crisp spinning vertical reels inside (each 2px wide, separated by 1px dark divider)
        rx_start = x0 + 3
        for r_i in range(3):
            rx = rx_start + r_i * 3
            c.rect(rx, 16, rx + 1, 23, crm[6])
            c.hline(rx, rx + 1, 16, crm[4])   # curved drum top shading
            c.hline(rx, rx + 1, 23, crm[3])   # curved drum bottom shading
            if r_i < 2:
                c.vline(rx + 2, 16, 23, dw[1])

            # Distinct crisp reel symbols per machine!
            if is_jackpot:
                # Triple blazing RED/GOLD 7-7-7 aligned on the payline!
                c.hline(rx, rx + 1, 18, red[4])
                c.px(rx + 1, 19, red[3])
                c.px(rx, 20, red[4])
                c.px(rx, 21, yel[5])
            elif kind == "left":
                if r_i == 0:
                    # Red cherries + green stem
                    c.px(rx, 20, red[4])
                    c.px(rx + 1, 20, red[3])
                    c.px(rx + 1, 18, grn[4])
                elif r_i == 1:
                    # Cyan cyber diamond
                    c.rect(rx, 19, rx + 1, 20, gls[5])
                    c.px(rx, 19, whi[6])
                else:
                    # Gold BAR
                    c.hline(rx, rx + 1, 19, kur[0])
                    c.hline(rx, rx + 1, 20, yel[4])
            else:
                if r_i == 0:
                    c.rect(rx, 18, rx + 1, 19, pnk[4])
                elif r_i == 1:
                    c.hline(rx, rx + 1, 19, red[4])
                    c.px(rx + 1, 20, red[3])
                else:
                    c.rect(rx, 19, rx + 1, 20, tea[4])
                    c.px(rx, 19, gls[6])

        # Glowing horizontal red/magenta payline ticks at y=19
        c.px(x0 + 2, 19, red[4])
        c.px(x1 - 2, 19, red[4])

        # --- D) Projecting 3/4 Angled Button Deck (y=25..29) ---
        c.rect(x0, 25, x1, 29, kur[0])
        c.rect(x0 + 1, 26, x1 - 1, 28, stl[3])
        c.hline(x0 + 1, x1 - 1, 26, stl[5])   # top-lit control shelf plane
        # Illuminated spin / bet buttons & cyan credit card slot
        c.px(x0 + 3, 27, red[4])
        c.px(x0 + 5, 27, yel[5])
        c.px(x0 + 7, 27, grn[5])
        c.hline(x1 - 4, x1 - 2, 27, gls[5])
        c.hline(x0 + 1, x1 - 1, 29, yel[3])   # brass front wrist-rest bar

        # Classic cyber pull-lever arm on right side of cabinet
        lx = x1 + 1 if x1 < 45 else 46
        c.vline(lx, 18, 25, stl[4])
        c.px(lx, 25, kur[0])
        c.rect(lx - 1 if lx == 46 else lx, 16, lx, 17, red[4] if is_jackpot else pnk[4])
        c.px(lx, 16, whi[6])

        # --- E) Lower Belly Art-Deco Panel & Coin Hopper Tray (y=30..39) ---
        c.rect(x0, 30, x1, 39, kur[0])
        c.frame(x0 + 1, 30, x1 - 1, 35, yel[2])
        c.rect(x0 + 2, 31, x1 - 2, 34, nav[1])
        # Neon belly glass artwork
        c.hline(x0 + 3, x1 - 3, 32, pnk[4] if not is_jackpot else yel[5])
        c.hline(x0 + 4, x1 - 4, 33, gls[5])

        # Dark chrome coin payout bin at y=36..39
        c.rect(x0 + 2, 36, x1 - 2, 38, kur[1])
        c.hline(x0 + 2, x1 - 2, 36, stl[4])
        if is_jackpot:
            # Overflowing golden jackpot coins glinting in center hopper!
            c.hline(x0 + 4, x1 - 4, 37, yel[4])
            c.px(x0 + 5, 37, whi[6])
            c.px(x0 + 7, 37, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-cas-cage (4x3 = 64x48, Class A)
# Gilded armored casino cashier window with glowing exchange rates and chip stacks.
# ---------------------------------------------------------------------------
def make_cas_cage() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    kaw = R["kawara"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    crm = R["cream"]
    whi = R["white"]
    dw = R["darkwood"]

    # Ground contact shadow + security cyan/magenta floor reflection
    c.rect(2, 43, 61, 45, asp[0])
    c.hline(5, 58, 46, asp[1])
    c.hline(14, 28, 45, gls[1])
    c.hline(36, 50, 45, pnk[0])

    # --- 1) 3/4 Armored Vault Roof Canopy & Overhead Exchange Marquee (x=2..61, y=2..12) ---
    c.rect(2, 3, 61, 12, kur[0])
    for cx, cy in ((2, 3), (3, 3), (61, 3), (60, 3)):
        c.px(cx, cy, None)
    # 3/4 Top roof plane (y=4..7) with dark armored steel ribs & gilded cornice
    c.rect(4, 4, 59, 7, kaw[2])
    c.hline(4, 52, 4, kaw[4])        # top-left roof bevel light
    for rx in range(8, 57, 8):
        c.vline(rx, 4, 7, kur[1])
        c.vline(rx + 1, 4, 7, kaw[3])

    # Twin art-deco brass finials & central security camera dome on roof
    c.rect(5, 1, 8, 4, kur[0])
    c.rect(6, 2, 7, 3, yel[4])
    c.px(6, 2, whi[6])
    c.rect(55, 1, 58, 4, kur[0])
    c.rect(56, 2, 57, 3, yel[3])
    # Central armored camera dome (x=29..34, y=1..4)
    c.rect(29, 1, 34, 4, kur[0])
    c.rect(30, 2, 33, 3, stl[4])
    c.px(31, 3, red[4])              # live recording LED

    # Gilded cornice molding & digital exchange ticker fascia (y=7..12)
    c.hline(3, 60, 7, yel[5])
    c.hline(3, 60, 8, yel[3])
    c.rect(10, 8, 53, 11, nav[0])
    c.frame(9, 7, 54, 12, yel[3])
    c.hline(9, 44, 7, yel[5])
    # Glowing ticker text: Gold "CASH / CR" + cyan & magenta live rate pips
    for gx in (12, 13, 15, 16, 18, 19):
        c.hline(gx, gx, 9, yel[5])
        c.px(gx, 10, yel[4])
    c.vline(22, 9, 10, gls[4])
    c.hline(25, 30, 9, gls[6])
    c.hline(25, 28, 10, tea[4])
    c.hline(33, 38, 9, pnk[5])
    c.hline(33, 36, 10, pnk[3])
    c.hline(41, 46, 9, grn[5])
    c.hline(48, 51, 9, yel[5])

    # --- 2) Heavy Gilded Armored Pillars & Bulletproof Cashier Glass Bay (y=13..29) ---
    c.rect(3, 13, 60, 29, kur[0])

    # Left & Right fluted gilded security pillars (x=4..9 and x=54..59)
    c.rect(4, 13, 9, 28, yel[2])
    c.vline(4, 13, 28, yel[4])
    c.vline(5, 13, 28, yel[5])       # bright left brass fluting
    c.vline(7, 14, 27, dw[1])
    c.vline(8, 13, 28, yel[3])
    # Left pillar biometric/card security pad
    c.rect(5, 19, 8, 23, kur[0])
    c.px(6, 20, tea[5])
    c.px(7, 21, red[4])

    c.rect(54, 13, 59, 28, yel[1])
    c.vline(54, 13, 28, yel[3])
    c.vline(56, 14, 27, dw[0])
    c.vline(58, 13, 28, yel[2])
    c.rect(55, 19, 58, 23, kur[0])
    c.px(56, 20, grn[5])

    # Central gilded mullion bar (x=31..32, y=13..28)
    c.rect(31, 13, 32, 28, yel[3])
    c.vline(31, 13, 27, yel[4])

    # Left & Right Tinted Armored Bulletproof Glass Windows (x=10..30 and x=33..53, y=13..28)
    for wx0, wx1, side in ((10, 30, "left"), (33, 53, "right")):
        c.frame(wx0, 13, wx1, 28, kur[2])
        # Interior dark vault backdrop visible through tinted armored glass
        c.rect(wx0 + 1, 14, wx1 - 1, 27, gls[1])
        c.hline(wx0 + 1, wx1 - 1, 14, gls[0])

        if side == "left":
            # Interior neon exchange rate board on back vault wall (x=12..21, y=15..22)
            c.rect(12, 15, 21, 22, nav[0])
            c.frame(12, 15, 21, 22, tea[3])
            c.hline(14, 19, 17, gls[6])
            c.hline(14, 18, 19, yel[5])
            c.hline(14, 19, 21, pnk[4])
            # Stacked gold bullion & high-roller chip trays behind left window (x=23..28, y=19..25)
            c.vline(23, 20, 24, yel[4])
            c.vline(24, 20, 24, yel[5])
            c.vline(26, 21, 24, red[4])
            c.vline(27, 19, 24, tea[4])
        else:
            # Right vault interior: tiered high-roller chip & credit-plaque safe rack (x=38..51, y=15..24)
            c.rect(40, 15, 51, 24, kur[1])
            c.hline(40, 51, 18, yel[3])
            c.hline(40, 51, 21, yel[3])
            for sx, scol in ((41, yel[5]), (43, yel[4]), (45, red[4]), (47, pnk[4]), (49, gls[5])):
                c.vline(sx, 16, 17, scol)
                c.vline(sx, 19, 20, scol)
                c.vline(sx, 22, 23, yel[4])

        # Circular brass armored voice-intercom speaker louver centered in each glass pane (y=18..21)
        icx = (wx0 + wx1) // 2
        c.rect(icx - 1, 18, icx + 1, 20, yel[3])
        c.px(icx, 19, kur[0])
        c.px(icx - 1, 18, yel[5])

        # Arched armored deal-tray pass-through slot at bottom of glass (y=25..28)
        c.rect(icx - 4, 25, icx + 4, 28, kur[0])
        c.hline(icx - 4, icx + 4, 25, yel[4])
        c.rect(icx - 3, 26, icx + 3, 28, kur[2])

        # Crisp diagonal bulletproof glass specular streaks
        c.line(wx0 + 2, 18, wx0 + 6, 14, gls[5])
        c.line(wx0 + 3, 19, wx0 + 8, 14, whi[6])
        c.line(wx1 - 6, 24, wx1 - 2, 20, gls[4])

    # --- 3) Projecting 3/4 Cream-Marble & Brass Teller Counter Ledge (x=2..61, y=29..33) ---
    c.rect(2, 29, 61, 33, kur[0])
    c.rect(3, 30, 60, 31, crm[5])
    c.hline(3, 46, 30, whi[6])       # top-left bright marble shelf surface
    # Recessed stainless & gold deal trays + glowing chip stacks on counter ledge
    c.rect(16, 30, 24, 31, stl[2])
    c.px(19, 30, yel[5])
    c.px(20, 30, yel[4])
    c.px(22, 30, gls[6])
    c.rect(39, 30, 47, 31, stl[2])
    c.px(42, 30, pnk[4])
    c.px(44, 30, yel[5])
    # Brass front counter nosing at y=32
    c.hline(3, 60, 32, yel[4])
    c.hline(3, 38, 32, yel[5])

    # --- 4) Armored Lower Front Bulkhead with Art-Deco Gold Medallions (x=3..60, y=34..43) ---
    c.rect(3, 34, 60, 43, kur[0])
    c.rect(4, 34, 59, 42, kur[2])
    c.hline(4, 59, 34, kur[1])       # shadow directly under counter overhang

    # Three recessed art-deco armored wall panels with golden diamond emblems
    for px0, px1 in ((6, 21), (24, 39), (42, 57)):
        c.frame(px0, 35, px1, 41, yel[2])
        c.hline(px0, px1 - 2, 35, yel[3])
        c.rect(px0 + 1, 36, px1 - 1, 40, kaw[1])
        mcx = (px0 + px1) // 2
        c.hline(mcx - 2, mcx + 2, 38, yel[4])
        c.vline(mcx, 37, 39, yel[5])
        c.px(mcx, 38, whi[6] if px0 == 24 else gls[5])

    # Bottom brass kickplate & neon cyan/magenta security strip
    c.hline(4, 59, 42, yel[3])
    c.hline(12, 27, 42, tea[4])
    c.hline(36, 51, 42, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-cas-bet (2x3 = 32x48, Class A)
# Sleek angled betting kiosk displaying glowing live race odds and ticket slot.
# ---------------------------------------------------------------------------
def make_cas_bet() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    kaw = R["kawara"]
    yel = R["yellow"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    whi = R["white"]

    # Ground contact shadow + cyan neon glow
    c.rect(4, 43, 27, 45, asp[0])
    c.hline(6, 25, 46, asp[1])
    c.hline(9, 22, 45, gls[1])

    # --- 1) 3/4 Angled Top Canopy & Holo-Antenna Crest (x=5..26, y=2..10) ---
    # Twin stubby telemetry aerials on top left/right
    c.vline(8, 1, 3, stl[4])
    c.px(8, 1, gls[6])
    c.vline(23, 1, 3, stl[3])
    c.px(23, 1, pnk[5])

    c.rect(5, 3, 26, 10, kur[0])
    c.px(5, 3, None)
    c.px(26, 3, None)
    # 3/4 Top metal hood plane (y=4..6)
    c.rect(6, 4, 25, 6, kaw[3])
    c.hline(6, 22, 4, kaw[5])        # top-left bevel highlight
    c.px(7, 4, whi[6])

    # Illuminated "RACE ODDS" marquee sign (x=6..25, y=7..10)
    c.frame(6, 7, 25, 10, yel[3])
    c.hline(6, 20, 7, yel[5])
    c.rect(7, 8, 24, 9, nav[0])
    c.hline(8, 13, 8, pnk[5])        # neon magenta "RACE"
    c.hline(15, 22, 8, gls[6])       # neon cyan "ODDS"
    c.hline(8, 22, 9, tea[3])

    # --- 2) Widescreen Live Drone-Racing & Odds Monitor (x=5..26, y=11..23) ---
    c.rect(5, 11, 26, 23, kur[0])
    # Gold & neon-cyan vertical side trim rails
    c.vline(6, 11, 22, yel[4])
    c.vline(25, 11, 22, yel[2])
    c.rect(7, 11, 24, 22, nav[0])
    c.frame(7, 11, 24, 22, kaw[2])

    # Upper half of screen (y=12..16): glowing cyber oval race-track telemetry + speeding drones
    c.frame(9, 12, 22, 16, tea[3])
    c.px(9, 12, nav[0])
    c.px(22, 12, nav[0])
    c.px(9, 16, nav[0])
    c.px(22, 16, nav[0])
    c.px(13, 12, yel[5])             # Gold #1 lead drone pip
    c.px(12, 12, whi[6])
    c.px(18, 16, pnk[5])             # Magenta #2 chaser drone pip
    c.px(22, 14, gls[6])             # Cyan #3 drone pip

    # Lower half of screen (y=18..21): 3 live pari-mutuel odds bars
    # Row 1: Gold favorite
    c.px(9, 18, yel[5])
    c.hline(11, 19, 18, yel[4])
    c.hline(21, 22, 18, grn[5])
    # Row 2: Cyan contender
    c.px(9, 19, gls[6])
    c.hline(11, 17, 19, tea[4])
    c.hline(21, 22, 19, whi[5])
    # Row 3: Magenta longshot
    c.px(9, 20, pnk[5])
    c.hline(11, 15, 20, pnk[4])
    c.hline(21, 22, 20, yel[4])

    # --- 3) Projecting 3/4 Slanted Bettor Console & Ticket Dispenser (x=4..27, y=23..30) ---
    c.rect(4, 23, 27, 30, kur[0])
    c.px(4, 23, None)
    c.px(27, 23, None)
    # Bright 3/4 angled control deck surface (y=24..27)
    c.rect(5, 24, 26, 27, kaw[3])
    c.hline(5, 23, 24, kaw[5])
    # Left glowing cyan touchscreen pad (x=7..14, y=25..26)
    c.rect(7, 25, 14, 26, gls[5])
    c.px(8, 25, whi[6])
    # Center gold BET confirm button & magenta NFC credit-chip pad
    c.rect(16, 25, 18, 26, yel[5])
    c.rect(20, 25, 23, 26, pnk[4])
    c.px(21, 25, pnk[5])

    # Console front bevel lip (y=28..29) with illuminated green ticket slot & white betting slip!
    c.hline(5, 26, 28, yel[4])
    c.rect(5, 29, 26, 30, kur[1])
    c.hline(9, 15, 29, grn[4])       # glowing green ticket mouth
    c.rect(11, 29, 13, 31, whi[6])   # printed white/cyan bet slip sticking out
    c.px(12, 30, tea[4])
    c.hline(19, 23, 29, yel[3])      # coin/chip return slot

    # --- 4) Sculpted Front Lower Chassis & Heavy Stabilizer Foot (x=5..26, y=31..44) ---
    c.rect(6, 31, 25, 41, kur[0])
    c.rect(7, 31, 24, 40, kur[2])
    # Recessed vertical neon cyan & magenta edge light strips
    c.vline(7, 32, 40, gls[5])
    c.vline(24, 32, 40, pnk[4])
    # Front armored service door with gold art-deco crest
    c.frame(9, 33, 22, 39, kaw[3])
    c.rect(10, 34, 21, 38, kur[1])
    c.rect(14, 35, 17, 37, yel[4])
    c.px(15, 36, whi[6])

    # Flared dark-steel & brass plinth base (x=4..27, y=41..44)
    c.rect(4, 41, 27, 44, kur[0])
    c.px(4, 44, None)
    c.px(27, 44, None)
    c.hline(5, 26, 41, yel[4])
    c.rect(5, 42, 26, 43, kaw[2])
    c.hline(6, 18, 42, kaw[4])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-cas-bar (2x2 = 32x32, Class A)
# Rolling brass cocktail trolley holding glowing crystal flutes and ice bucket.
# ---------------------------------------------------------------------------
def make_cas_bar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    dw = R["darkwood"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]

    # Ground contact shadow beneath trolley & 4 caster wheels
    c.rect(5, 28, 27, 30, asp[0])
    c.hline(7, 25, 30, asp[1])

    # --- 1) Four Spoked Brass Caster Wheels (y=25..29) ---
    # Back-left & back-right wheels slightly higher in 3/4 depth (y=24..27)
    for wx in (8, 23):
        c.rect(wx, 24, wx + 2, 27, kur[0])
        c.px(wx + 1, 25, yel[3])
    # Front-left & front-right wheels (y=25..29)
    for wx in (6, 24):
        c.rect(wx, 25, wx + 3, 29, kur[0])
        c.rect(wx + 1, 26, wx + 2, 28, yel[4])
        c.px(wx + 1, 26, yel[5])

    # --- 2) Lower 3/4 Mahogany & Brass Serving Shelf (x=5..26, y=19..25) ---
    c.rect(5, 19, 26, 25, dw[0])
    c.px(5, 19, None)
    c.px(26, 19, None)
    # 3/4 Lower tray surface (y=20..23)
    c.rect(6, 20, 25, 23, dw[2])
    c.hline(7, 23, 20, dw[4])
    # Items on lower shelf: folded crimson VIP napkins (left) + spare crystal glasses & gold decanter (right)
    c.rect(8, 20, 12, 22, red[3])
    c.hline(8, 11, 20, red[4])
    c.rect(14, 18, 17, 22, yel[3])   # small golden liqueur bottle
    c.px(15, 18, whi[6])
    c.px(15, 20, org[4])
    for gx in (19, 22):
        c.rect(gx, 20, gx + 1, 22, gls[5])
        c.px(gx, 20, whi[6])
    # Brass lower gallery rail along front (y=23..24)
    c.hline(6, 25, 23, yel[4])
    c.hline(6, 18, 23, yel[5])
    c.hline(6, 25, 24, yel[2])

    # Vertical tubular brass corner posts connecting upper & lower trays
    for px, hi in ((6, yel[5]), (15, yel[4]), (25, yel[3])):
        c.vline(px, 14, 24, hi)
        c.vline(px + (1 if px == 6 else -1 if px == 25 else 0), 15, 23, dw[0])

    # Curved brass push-handle extending on left (x=2..5, y=9..15)
    c.rect(2, 9, 5, 14, dw[0])
    c.px(2, 9, None)
    c.px(2, 14, None)
    c.vline(3, 10, 13, yel[5])
    c.px(3, 10, whi[6])
    c.hline(4, 5, 10, yel[4])
    c.hline(4, 5, 13, yel[3])

    # --- 3) Upper 3/4 Mirrored Cyan-Glass Tray & Brass Gallery Rail (x=5..27, y=10..16) ---
    c.rect(5, 10, 27, 16, dw[0])
    c.px(5, 10, None)
    c.px(27, 10, None)
    # Mirrored dark-cyan glass tray top (y=11..13)
    c.rect(6, 11, 26, 13, gls[2])
    c.hline(7, 24, 11, gls[4])
    # Polished brass gallery rail & front apron (y=14..15)
    c.hline(6, 26, 10, yel[4])
    c.hline(6, 26, 14, yel[5])
    c.hline(19, 26, 14, yel[4])
    c.hline(6, 26, 15, yel[2])
    # Subtle neon magenta VIP accent pip under front tray center
    c.hline(13, 18, 15, pnk[4])

    # --- 4) Glowing 3-Tier Crystal Champagne Pyramid (x=7..17, y=2..13) ---
    # Bottom tier: 3 crystal coupes filled with golden champagne (x=7..9, 11..13, 15..17 at y=9..12)
    for fx in (7, 11, 15):
        c.rect(fx, 9, fx + 2, 10, gls[5])
        c.px(fx + 1, 10, yel[5])     # glowing golden bubbly
        c.px(fx, 9, whi[6])          # crystal rim sparkle
        c.vline(fx + 1, 11, 12, gls[4])
    # Second tier: 2 crystal coupes (x=9..11, 13..15 at y=6..8)
    for fx in (9, 13):
        c.rect(fx, 6, fx + 2, 7, gls[6])
        c.px(fx + 1, 7, yel[5])
        c.px(fx, 6, whi[6])
        c.px(fx + 1, 8, gls[4])
    # Crown coupe at apex (x=11..13, y=2..5)
    c.rect(10, 2, 14, 5, kur[0])
    c.px(10, 5, None)
    c.px(14, 5, None)
    c.rect(11, 3, 13, 4, gls[6])
    c.px(11, 3, whi[6])
    c.px(12, 4, yel[5])
    c.px(12, 5, gls[5])

    # --- 5) Gilded Silver Ice Bucket & Angled Champagne Bottle on Right (x=19..26, y=4..13) ---
    # Tilted emerald-green magnum champagne bottle neck with gold foil top (x=22..26, y=3..8)
    c.rect(22, 4, 25, 8, kur[0])
    c.line(22, 8, 25, 4, grn[2])
    c.line(23, 7, 25, 4, yel[5])     # gold foil capsule
    c.px(25, 4, whi[6])
    # Gleaming silver-and-brass ice bucket (x=19..25, y=7..13)
    c.rect(19, 7, 25, 13, kur[0])
    c.hline(20, 24, 7, gls[6])       # crushed ice glistening at rim
    c.px(21, 7, whi[6])
    c.rect(20, 8, 24, 12, stl[4])
    c.vline(20, 8, 12, whi[5])       # bright specular highlight on bucket cylinder
    c.vline(24, 8, 12, stl[2])
    c.hline(20, 24, 10, yel[4])      # gold decorative band around ice bucket

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-cas-chip (2x2 = 32x32, Class A)
# Velvet-lined glass cube displaying stacked glowing gold-and-crimson high-roller chips.
# ---------------------------------------------------------------------------
def make_cas_chip() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    kaw = R["kawara"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]

    # Ground contact shadow + warm gold/cyan floor reflection
    c.rect(4, 28, 27, 29, asp[0])
    c.hline(6, 25, 30, asp[1])
    c.hline(11, 20, 29, tea[0])

    # --- 1) Heavy 3/4 Obsidian & Gilded Brass Pedestal Base (x=5..26, y=18..28) ---
    c.rect(5, 18, 26, 28, kur[0])
    # Brass collar molding directly beneath glass cube (y=18..19)
    c.hline(6, 25, 18, yel[5])
    c.hline(18, 25, 18, yel[3])
    c.hline(6, 25, 19, yel[2])

    # Fluted dark-obsidian column body (x=6..25, y=20..25)
    c.rect(6, 20, 25, 25, kur[2])
    c.vline(6, 20, 25, kaw[3])       # left-lit stone edge
    c.vline(8, 20, 25, yel[4])       # left vertical brass trim
    c.vline(23, 20, 25, yel[2])      # right vertical brass trim
    # Glowing VIP plaque centered on front pedestal face (x=11..20, y=21..24)
    c.frame(11, 21, 20, 24, yel[3])
    c.rect(12, 22, 19, 23, ink[0])
    c.hline(13, 18, 22, gls[6])      # cyan holo VIP text
    c.hline(14, 17, 23, pnk[4])

    # Stepped brass plinth foot (x=4..27, y=26..28)
    c.rect(4, 26, 27, 28, kur[0])
    c.px(4, 28, None)
    c.px(27, 28, None)
    c.hline(5, 26, 26, yel[4])
    c.hline(5, 17, 26, yel[5])
    c.hline(5, 26, 27, yel[2])

    # --- 2) 3/4 Illuminated Armored Glass Display Cube (x=5..26, y=2..17) ---
    c.rect(5, 3, 26, 17, gls[0])
    c.px(5, 3, None)
    c.px(26, 3, None)

    # 3/4 Top glass lid plane (x=6..25, y=3..6)
    c.rect(6, 3, 25, 6, gls[2])
    c.frame(6, 3, 25, 6, gls[5])
    c.hline(7, 21, 3, whi[6])        # crisp top-left glass bevel highlight
    c.hline(7, 24, 6, gls[6])        # front-top glass cube edge!

    # Interior dark-teal glass cavity (x=6..25, y=7..16)
    c.rect(6, 7, 25, 16, gls[1])
    c.vline(6, 6, 17, gls[5])        # illuminated left glass edge
    c.vline(25, 6, 17, gls[3])       # right glass edge

    # Plush deep-crimson velvet display cushion inside bottom of cube (x=7..24, y=13..17)
    c.rect(7, 13, 24, 17, mapl[1])
    c.rect(8, 13, 23, 15, mapl[3])
    c.hline(8, 19, 13, red[3])       # velvet cushion bevel

    # --- 3) High-Roller Stacked Gold & Crimson Chips + Glowing Credit Sticks Inside ---
    # Left stack: tall crimson & gold high-roller chips (x=9..12, y=9..15)
    for sy, scol in ((14, red[3]), (13, yel[4]), (12, red[4]), (11, yel[5]), (10, red[4])):
        c.hline(9, 12, sy, scol)
    c.hline(9, 12, 9, yel[5])
    c.px(10, 9, whi[6])

    # Center tower: gleaming solid-gold 100K casino plaques/chips (x=14..17, y=7..15)
    for sy in range(8, 16):
        c.hline(14, 17, sy, yel[4] if sy % 2 == 0 else yel[3])
        c.px(14, sy, yel[5])
    c.hline(14, 17, 7, whi[6])       # top plaque gleam
    c.px(15, 8, red[4])              # ruby inlay pip on plaque

    # Right display stand: two angled glowing cyan & magenta hexagonal credit sticks (x=19..23, y=8..15)
    c.vline(19, 9, 14, tea[4])
    c.vline(20, 8, 14, gls[6])
    c.px(20, 8, whi[6])
    c.px(20, 14, yel[4])             # gold contact cap
    c.vline(22, 10, 15, pnk[4])
    c.vline(23, 10, 15, pnk[5])
    c.px(22, 10, whi[6])
    c.px(22, 15, yel[4])

    # Tiny gilded brass corner brackets on the glass cube corners + diagonal glass sheen
    for bx, by in ((6, 3), (24, 3), (6, 6), (24, 6), (6, 16), (24, 16)):
        c.rect(bx, by, bx + 1, by, yel[4])
    c.px(6, 6, whi[6])
    c.line(8, 11, 11, 8, gls[5])
    c.px(9, 10, whi[6])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-cas-rope (3x1 = 48x16, Class A)
# Polished brass stanchions linked by lush crimson velvet crowd ropes.
# ---------------------------------------------------------------------------
def make_cas_rope() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    kur = R["kuro"]
    asp = R["asphalt"]
    dw = R["darkwood"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    whi = R["white"]

    # Subtle floor shadow beneath the two sagging rope spans (y=13..14)
    c.hline(10, 21, 14, asp[1])
    c.hline(27, 38, 14, asp[1])

    # Stanchion post centers: Left x=6, Center x=23.5 (23..24), Right x=41
    posts = [6, 23, 40]

    # Ground contact shadows under the 3 circular weighted brass bases
    for px in posts:
        c.rect(px - 3, 13, px + 4, 15, asp[0])
        c.px(px - 3, 15, None)
        c.px(px + 4, 15, None)

    # --- 1) Two Draped Catenary Crimson Velvet Crowd Ropes (drawn behind/between posts) ---
    # Span 1: x=8..22, Span 2: x=25..39
    for sx0, sx1 in ((8, 22), (25, 39)):
        mid = (sx0 + sx1) / 2.0
        half = (sx1 - sx0) / 2.0
        for x in range(sx0, sx1 + 1):
            t = (x - mid) / half  # -1.0 .. +1.0
            # Smooth catenary sag: y=5 at hooks, dipping to y=9 at center
            ry = int(round(9.2 - 4.0 * (t * t)))
            if x in (sx0, sx0 + 1, sx1 - 1, sx1):
                # Polished gold snap-hook clasps at both ends of rope
                c.px(x, ry - 1, dw[0])
                c.px(x, ry, yel[5] if x < mid else yel[4])
                c.px(x, ry + 1, dw[0])
            else:
                # Lush 3px thick braided crimson velvet rope with top highlight & dark underside
                c.px(x, ry - 1, mapl[0])
                c.px(x, ry, pnk[4] if (x % 2 == 0 and x < mid + 2) else red[4])
                c.px(x, ry + 1, red[2] if x % 2 == 0 else mapl[3])
                c.px(x, ry + 2, mapl[0])

    # --- 2) Three Polished Brass Stanchion Posts with 3/4 Domed Bases & Crown Finials ---
    for px in posts:
        # 3/4 Weighted circular brass base (x=px-3..px+4, y=11..14)
        c.rect(px - 3, 11, px + 4, 14, dw[0])
        c.px(px - 3, 11, None)
        c.px(px + 4, 11, None)
        c.px(px - 3, 14, None)
        c.px(px + 4, 14, None)
        c.hline(px - 2, px + 3, 12, yel[4])
        c.hline(px - 2, px, 12, yel[5])      # top-left bright gold dome highlight
        c.px(px - 1, 12, whi[6])
        c.hline(px - 2, px + 3, 13, yel[2])

        # Vertical turned brass post shaft (x=px-1..px+2, y=4..11)
        c.rect(px - 1, 4, px + 2, 11, dw[0])
        c.vline(px, 4, 11, yel[5])           # bright specular column cylinder
        c.vline(px + 1, 4, 11, yel[3])
        # Rope attachment collar ring at y=5
        c.rect(px - 2, 5, px + 3, 6, dw[0])
        c.hline(px - 1, px + 2, 5, yel[4])
        c.px(px, 5, whi[6])

        # Spherical brass crown finial at top (y=1..4)
        c.rect(px - 1, 1, px + 2, 4, dw[0])
        c.px(px - 1, 1, None)
        c.px(px + 2, 1, None)
        c.rect(px, 2, px + 1, 3, yel[4])
        c.px(px, 2, whi[6])                  # gleaming top-left finial dot
        c.px(px + 1, 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-cas-scr (3x2 = 48x32, Class A)
# Bright flashing gold-and-magenta overhead casino jackpot display sign.
# ---------------------------------------------------------------------------
def make_cas_scr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    kaw = R["kawara"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    whi = R["white"]

    # Subtle bottom mount/drop shadow along y=29..30
    c.rect(5, 29, 42, 30, asp[0])
    c.hline(12, 35, 30, pnk[0])

    # --- 1) Heavy 3/4 Steel Ceiling/Wall Suspension Struts & Top Housing Plane (y=1..8) ---
    for bx in (9, 36):
        c.rect(bx, 0, bx + 3, 5, kur[0])
        c.vline(bx + 1, 1, 4, stl[5])
        c.vline(bx + 2, 1, 4, stl[3])

    # Main 3/4 top cabinet plane (x=4..43, y=4..8) giving crisp overhead 3D box thickness
    c.rect(4, 4, 43, 8, kur[0])
    c.px(4, 4, None)
    c.px(43, 4, None)
    c.rect(5, 5, 42, 7, kaw[3])
    c.hline(6, 36, 5, kaw[5])        # top-left metallic housing bevel

    # --- 2) Stepped Art-Deco Gold & Hot-Magenta Neon Sign Frame (x=2..45, y=7..28) ---
    # Flanking neon-magenta cyber wing fins on left (x=1..4) and right (x=43..46)
    c.rect(1, 11, 4, 24, kur[0])
    c.px(1, 11, None)
    c.px(1, 24, None)
    c.vline(2, 12, 23, pnk[5])
    c.vline(3, 12, 23, yel[4])

    c.rect(43, 11, 46, 24, kur[0])
    c.px(46, 11, None)
    c.px(46, 24, None)
    c.vline(45, 12, 23, pnk[4])
    c.vline(44, 12, 23, yel[3])

    # Main marquee fascia (x=4..43, y=7..28)
    c.rect(4, 7, 43, 28, kur[0])
    c.px(4, 28, None)
    c.px(43, 28, None)

    # Outer gilded frame + chasing white/gold casino marquee bulbs
    c.frame(5, 8, 42, 27, yel[3])
    c.hline(5, 34, 8, yel[5])
    for bx in range(6, 42, 3):
        c.px(bx, 8, whi[6] if (bx // 3) % 2 == 0 else yel[5])
        c.px(bx, 27, yel[5] if (bx // 3) % 2 == 0 else org[4])
    for by in range(10, 27, 3):
        c.px(5, by, whi[6] if (by // 3) % 2 == 0 else yel[5])
        c.px(42, by, yel[4])

    # Inner hot-magenta neon tube frame (x=6..41, y=9..26)
    c.frame(6, 9, 41, 26, pnk[4])
    c.hline(6, 30, 9, pnk[5])

    # --- 3) Raised Crown Crest ("JACKPOT" Badge at x=13..34, y=2..10) ---
    c.rect(13, 2, 34, 10, kur[0])
    c.px(13, 2, None)
    c.px(34, 2, None)
    c.frame(14, 3, 33, 9, yel[4])
    c.hline(14, 29, 3, yel[5])
    c.rect(15, 4, 32, 8, red[2])
    # Sparkling cyan diamond jewel at top center (x=23..24, y=4..5) + gold pixel lettering
    c.rect(23, 4, 24, 5, whi[6])
    c.px(22, 5, gls[6])
    c.px(25, 5, gls[6])
    for lx in (16, 18, 20, 27, 29, 31):
        c.hline(lx, lx, 6, yel[5])
        c.px(lx, 7, whi[6] if lx in (16, 27) else org[4])

    # --- 4) Sunken High-Contrast Digital Progressive Counter Matrix (x=7..40, y=11..22) ---
    c.rect(7, 11, 40, 22, nav[0])
    c.hline(7, 40, 11, ink[0])

    # Cyber-credit currency glyph "₡" on left (x=9..12, y=13..20) in glowing cyan
    c.rect(9, 14, 11, 19, gls[5])
    c.rect(10, 15, 11, 18, nav[0])
    c.vline(10, 13, 20, gls[6])
    c.px(10, 13, whi[6])

    # 6 bold luminous 7-segment jackpot digits: "7 7 7 , 9 9 9" across x=14..38, y=13..20
    # Digit cells separated by subtle dark grid dividers
    digit_xs = [14, 18, 22, 27, 31, 35]
    for idx, dx in enumerate(digit_xs):
        c.rect(dx, 13, dx + 2, 20, kur[0])
        if idx < 3:
            # Blazing gold-white "7"
            c.hline(dx, dx + 2, 13, whi[6])
            c.px(dx + 2, 14, yel[5])
            c.px(dx + 2, 15, yel[5])
            c.px(dx + 1, 16, yel[5])
            c.px(dx + 1, 17, yel[4])
            c.vline(dx + 1, 18, 19, org[4])
        else:
            # Blazing hot-gold / magenta-edged "9"
            c.hline(dx, dx + 2, 13, whi[6])
            c.px(dx, 14, yel[5])
            c.px(dx + 2, 14, yel[5])
            c.hline(dx, dx + 2, 15, yel[5])
            c.vline(dx + 2, 16, 18, yel[4])
            c.hline(dx, dx + 2, 19, org[4])

    # Glowing comma separator at x=25, y=19..20
    c.px(25, 19, pnk[5])
    c.px(25, 20, pnk[4])

    # Lower live status ticker bar (x=7..40, y=23..25)
    c.rect(7, 23, 40, 25, kur[1])
    c.hline(9, 18, 24, tea[5])
    c.hline(20, 28, 24, yel[5])
    c.hline(30, 38, 24, pnk[5])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-cas-rug (3x2 = 48x32, Class C, decal)
# Walkable deep burgundy casino carpet patterned with ornate gold art-deco diamonds.
# ---------------------------------------------------------------------------
def make_cas_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mapl = R["maple"]
    aka = R["aka"]
    pnk = R["pink"]
    yel = R["yellow"]
    strw = R["straw"]
    roof = R["rooftile"]
    tea = R["teal"]
    dw = R["darkwood"]

    # Class C flat walkable floor decal: NO 3D elevation wall, NO drop shadow!
    # Woven golden fringe tassels on left (x=0..1) and right (x=46..47) edges (y=2..29)
    for y in range(2, 30):
        if y % 2 == 0:
            c.px(0, y, strw[3])
            c.px(1, y, yel[3])
            c.px(46, y, yel[2])
            c.px(47, y, strw[2])
        else:
            c.px(1, y, strw[1])
            c.px(46, y, strw[1])

    # Outer woven burgundy-plum binding edge (x=2..45, y=1..30)
    c.rect(2, 1, 45, 30, mapl[0])
    for cx, cy in ((2, 1), (45, 1), (2, 30), (45, 30)):
        c.px(cx, cy, None)

    # Plush deep burgundy-crimson carpet field with subtle textile weave texture
    for y in range(2, 30):
        for x in range(3, 45):
            if (x + y) % 4 == 0:
                c.px(x, y, aka[1])
            elif (x * 3 + y) % 7 == 0:
                c.px(x, y, mapl[2])
            else:
                c.px(x, y, mapl[1])

    # Double stepped Gold Art-Deco perimeter border (outer frame x=4..43, y=3..28; inner frame x=6..41, y=5..26)
    c.frame(4, 3, 43, 28, yel[3])
    c.hline(4, 43, 3, yel[4])
    c.frame(6, 5, 41, 26, strw[3])

    # Stepped Art-Deco gold corner fan motifs in all 4 corners
    corners = [
        (4, 3, 1, 1),
        (43, 3, -1, 1),
        (4, 28, 1, -1),
        (43, 28, -1, -1),
    ]
    for cx, cy, sx, sy in corners:
        c.rect(cx, cy, cx + 3 * sx, cy + 3 * sy, mapl[2])
        c.frame(cx, cy, cx + 3 * sx, cy + 3 * sy, yel[4])
        c.px(cx + sx, cy + sy, roof[5])
        c.px(cx + 4 * sx, cy + 2 * sy, yel[3])
        c.px(cx + 2 * sx, cy + 4 * sy, yel[3])

    # Subtle diagonal art-deco gold lattice lines across inner burgundy field (x=8..39, y=7..24)
    for y in range(7, 25):
        for x in range(8, 40):
            if (x + y) % 10 == 0 or (x - y) % 10 == 0:
                c.px(x, y, aka[2])

    # Three linked ornate Gold & Emerald Art-Deco Diamonds centered along y=15..16 (cx=13, 24, 35)
    # Horizontal golden art-deco spine linking the medallions
    c.hline(8, 39, 15, strw[3])
    c.hline(8, 39, 16, roof[4])

    medallions = [(13, 5), (24, 7), (35, 5)]  # center diamond larger (radius 7), side diamonds radius 5
    for mcx, rad in medallions:
        mcy = 15.5
        for y in range(int(mcy - rad - 1), int(mcy + rad + 2)):
            for x in range(mcx - rad - 1, mcx + rad + 2):
                dist = abs(x - mcx) + abs(y - 15.5)
                if dist <= rad + 0.5:
                    if dist >= rad - 0.5:
                        c.px(x, y, yel[4] if (y < 16 and x <= mcx) else yel[3])
                    elif abs(dist - (rad - 2.0)) <= 0.6:
                        c.px(x, y, roof[5])
                    elif dist <= 1.6:
                        # Deep emerald-teal jewel core inside each art-deco casino diamond
                        c.px(x, y, tea[3] if dist <= 0.8 else tea[2])
                    else:
                        c.px(x, y, mapl[2])
        # Crisp bright gold cardinal tips on center diamond
        if rad == 7:
            c.px(mcx, 8, yel[5])
            c.px(mcx, 23, yel[4])
            c.px(mcx - 7, 15, yel[5])
            c.px(mcx + 7, 16, yel[4])

    # Top & bottom symmetrical art-deco gold chevrons between diamonds (x=18..19 and x=28..29)
    for gx in (18, 29):
        c.hline(gx, gx + 1, 7, yel[3])
        c.hline(gx, gx + 1, 24, yel[3])
        c.px(gx, 8, strw[3])
        c.px(gx, 23, strw[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-cas-roul", 4, 3, "Class A", make_cas_roul),
    ("cp-w03-cas-card", 4, 2, "Class A", make_cas_card),
    ("cp-w03-cas-slot", 3, 3, "Class A", make_cas_slot),
    ("cp-w03-cas-cage", 4, 3, "Class A", make_cas_cage),
    ("cp-w03-cas-bet", 2, 3, "Class A", make_cas_bet),
    ("cp-w03-cas-bar", 2, 2, "Class A", make_cas_bar),
    ("cp-w03-cas-chip", 2, 2, "Class A", make_cas_chip),
    ("cp-w03-cas-rope", 3, 1, "Class A", make_cas_rope),
    ("cp-w03-cas-scr", 3, 2, "Class A", make_cas_scr),
    ("cp-w03-cas-rug", 3, 2, "Class C (decal)", make_cas_rug),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b09 Neon Casino & High-Roller Room (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
