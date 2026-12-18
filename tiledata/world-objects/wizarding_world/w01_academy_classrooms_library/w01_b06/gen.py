#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W01 batch w01_b06.

Slug: w01_academy_classrooms_library / Batch: w01_b06
Title: 4개 기숙사 휴게실 벽난로·소파·체스탁 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% visible top plane, detailed front elevation,
             top-left daylight, soft bottom-right contact shadow; hang=true mounts cleanly on wall)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
        """Draw contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-com-fireplace (4x3 = 64x48, Class A)
# Grand carved stone hearth with crackling logs, brass grate, and mantelpiece trophies.
# ---------------------------------------------------------------------------
def make_com_fireplace() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    brk = R["brick"]
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    dkw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    grn = R["green"]
    rft = R["rooftile"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 62, 44, 46, asp[0])
    c.shadow_under(6, 61, 46, 46, asp[1])

    # --- 1) Upper Chimney Breast (x=14..49, y=1..11) ---
    c.rect(14, 1, 49, 11, stn[0])
    # 3/4 chimney breast top stone ledge (y=2..5)
    c.rect(15, 2, 48, 4, stn[4])
    c.hline(15, 48, 2, stn[3])
    c.hline(15, 34, 3, stn[5])
    c.hline(15, 48, 5, stn[6])
    # Chimney breast carved overmantel face (y=6..10)
    c.rect(15, 6, 48, 10, stn[3])
    c.vline(15, 6, 10, stn[4])
    c.vline(48, 6, 10, stn[2])
    # Recessed gothic panel with carved stone heraldic shield
    c.rect(20, 6, 43, 10, stn[2])
    c.hline(21, 42, 10, stn[4])
    for jx in (19, 44):
        c.vline(jx, 6, 10, stn[1])
    # Carved crest emblem above mantel clock
    c.rect(29, 6, 34, 8, stn[4])
    c.px(30, 7, yel[3])
    c.px(33, 7, yel[3])

    # --- 2) Projecting Carved Stone Mantelpiece Shelf (x=4..59, y=10..17) ---
    # Stepped chamfered ends so mantel has sculpted gothic profile
    c.rect(5, 10, 58, 16, stn[0])
    c.rect(4, 11, 59, 15, stn[0])
    # 3/4 flat stone mantel top plane (y=11..14 -> generous sunlit stone shelf!)
    c.rect(5, 11, 58, 14, stn[5])
    c.hline(6, 57, 11, stn[4])
    c.rect(5, 12, 32, 14, stn[6])  # top-left daylight across left half
    c.hline(5, 58, 14, stn[6])     # crisp front bevel highlight
    # Mantel stone slab joints
    for jx in (17, 31, 46):
        c.vline(jx, 11, 13, stn[3])
        c.px(jx + 1, 12, stn[6])
    # Molded cornice fascia & under-mantel shadow (y=15..17)
    c.hline(5, 58, 15, stn[3])
    c.hline(6, 57, 16, stn[1])
    c.hline(7, 56, 17, stn[0])

    # --- 3) Mantelpiece Trophies, Clock, Books & Candlesticks (sitting on y=11..13) ---
    # Left: Gleaming Golden Quidditch / House Cup Trophy (x=8..13, y=4..13)
    c.rect(9, 12, 12, 13, dkw[1])       # dark wood trophy plinth
    c.hline(10, 11, 12, cha[4])
    c.px(13, 13, stn[3])                # contact shadow on mantel
    c.hline(10, 11, 11, yel[3])         # brass stem foot
    c.hline(10, 11, 10, yel[4])         # stem
    c.rect(9, 6, 12, 9, yel[3])         # cup bowl
    c.vline(9, 6, 8, yel[5])            # sunlit left bowl
    c.px(10, 6, cre[6])                 # specular glint
    c.vline(12, 6, 9, org[3])           # shaded right bowl
    c.hline(8, 13, 5, yel[4])           # flared cup lip
    c.px(8, 7, yel[4])                  # left handle ear
    c.px(13, 7, org[3])                 # right handle ear

    # Left-center: Stacked leather grimoires on mantel (x=17..23, y=9..13)
    c.rect(17, 11, 23, 13, mpl[1])
    c.hline(18, 22, 11, mpl[3])
    c.hline(18, 22, 12, cre[5])         # gilt page edges
    c.rect(18, 9, 22, 10, grn[1])
    c.hline(19, 21, 9, grn[3])
    c.px(20, 10, yel[4])

    # Center: Ornate Domed Mahogany & Brass Mantel Clock (x=28..35, y=4..13)
    c.rect(28, 6, 35, 13, cha[1])
    c.rect(29, 5, 34, 12, cha[3])
    c.hline(30, 33, 4, cha[4])          # arched clock dome
    c.px(29, 4, yel[4])                 # tiny brass spire left
    c.px(34, 4, yel[3])                 # tiny brass spire right
    c.rect(30, 7, 33, 10, cre[6])       # ivory clock dial
    c.px(31, 8, dkw[2])                 # clock hands
    c.px(31, 9, dkw[2])
    c.px(32, 9, dkw[2])
    c.hline(28, 35, 12, yel[4])         # brass base trim
    c.px(36, 13, stn[3])

    # Right-center: Silver/Emerald House Shield Plaque (x=39..43, y=7..13)
    c.rect(39, 8, 43, 12, stl[2])
    c.rect(40, 8, 42, 11, grn[2])
    c.px(40, 8, stl[6])
    c.px(41, 9, yel[4])
    c.hline(39, 43, 12, dkw[2])

    # Right: Twin Brass Candlesticks with Glowing Candles (x=47..54, y=3..13)
    for cx_cd, h_top in ((48, 4), (52, 5)):
        c.px(cx_cd, h_top - 1, yel[5])        # candle flame tip
        c.px(cx_cd, h_top, org[4])            # warm flame base
        c.vline(cx_cd, h_top + 1, 9, cre[6])  # ivory wax taper
        c.px(cx_cd + 1, h_top + 2, cre[4])    # wax drip
        c.hline(cx_cd - 1, cx_cd + 1, 10, yel[4])  # brass drip pan
        c.px(cx_cd, 11, yel[3])
        c.hline(cx_cd - 1, cx_cd + 1, 12, yel[4])  # candlestick foot
        c.px(cx_cd + 2, 13, stn[3])

    # --- 4) Carved Stone Jamb Pillars & Tudor Gothic Arch Surround (x=6..57, y=17..39) ---
    c.rect(6, 17, 57, 39, stn[0])

    # Left stone jamb pillar (x=7..16, y=18..38)
    c.rect(7, 18, 16, 38, stn[3])
    c.vline(7, 18, 38, stn[5])   # top-left lit outer pilaster edge
    c.vline(8, 18, 38, stn[4])
    # Carved corbel bracket under mantel (y=18..20)
    c.rect(6, 18, 15, 20, stn[4])
    c.hline(6, 15, 18, stn[2])
    c.hline(7, 14, 19, stn[5])
    # Fluted gothic recess & ashlar courses on left pillar
    c.rect(10, 22, 13, 35, stn[2])
    c.vline(11, 23, 34, stn[4])
    for ay in (24, 29, 34):
        c.hline(7, 15, ay, stn[1])
        c.hline(7, 14, ay + 1, stn[4])
    # Inner jamb bevel catching warm orange firelight!
    c.vline(16, 22, 38, rft[4])
    c.vline(15, 25, 37, rft[5])

    # Right stone jamb pillar (x=47..56, y=18..38)
    c.rect(47, 18, 56, 38, stn[2])
    c.vline(48, 18, 38, stn[3])
    c.vline(56, 18, 38, stn[1])
    # Right corbel bracket
    c.rect(48, 18, 57, 20, stn[3])
    c.hline(48, 57, 18, stn[1])
    c.hline(49, 56, 19, stn[4])
    # Fluted gothic recess & ashlar courses on right pillar
    c.rect(50, 22, 53, 35, stn[1])
    c.vline(51, 23, 34, stn[3])
    for ay in (24, 29, 34):
        c.hline(48, 56, ay, stn[1])
        c.hline(49, 55, ay + 1, stn[3])
    # Inner jamb bevel catching warm orange firelight!
    c.vline(47, 22, 38, rft[4])
    c.vline(48, 25, 37, brk[5])

    # Tudor Arch Spandrel across top of firebox (x=16..47, y=18..23)
    c.rect(16, 18, 47, 23, stn[3])
    c.hline(16, 47, 18, stn[1])
    # Voussoir radial joint lines
    for vx in (20, 25, 31, 32, 38, 43):
        c.vline(vx, 18, 21, stn[2])

    # --- 5) Recessed Soot-Brick Firebox, Crackling Logs & Brass Grate (x=17..46, y=20..39) ---
    # Carve Tudor arch opening into soot-darkened firebrick back wall
    for y in range(20, 39):
        if y == 20:
            ax0, ax1 = 25, 38
        elif y == 21:
            ax0, ax1 = 21, 42
        elif y == 22:
            ax0, ax1 = 18, 45
        else:
            ax0, ax1 = 17, 46
        c.hline(ax0, ax1, y, ink[0] if y < 27 else brk[0])
        # Warm firelight rim on stone arch soffit
        if y <= 23:
            c.px(ax0 - 1, y, rft[4])
            c.px(ax1 + 1, y, brk[4])

    # Coursed soot-stained firebrick texture on rear wall (y=22..35)
    for by in range(22, 36, 2):
        c.hline(18, 45, by, ink[0])
        offset = 2 if (by // 2) % 2 == 0 else 0
        for bx in range(19 + offset, 44, 4):
            brick_tone = brk[1] if by < 28 else (brk[2] if by < 32 else brk[3])
            c.hline(bx, min(44, bx + 2), by + 1, brick_tone)

    # Warm radial fire glow on back bricks behind flames
    c.ellipse(31.5, 31.5, 11.0, 6.5, brk[2])
    c.ellipse(31.5, 32.5, 8.5, 5.0, red[1])

    # Glowing bed of hot coals & embers at bottom of firebox (x=19..44, y=35..38)
    c.rect(19, 36, 44, 38, red[2])
    c.rect(21, 36, 42, 38, org[3])
    for ex, ey, ec in [
        (22, 37, yel[4]), (25, 36, org[5]), (28, 37, yel[5]), (31, 37, cre[6]),
        (34, 36, yel[5]), (37, 37, org[5]), (40, 37, yel[4]), (26, 38, red[4]), (35, 38, red[4]),
    ]:
        c.px(ex, ey, ec)

    # Criss-crossed charred oak logs (x=20..43, y=32..36)
    # Left-leaning log
    for i in range(13):
        lx = 21 + i
        ly = 33 + (i // 5)
        c.hline(lx, lx + 1, ly, dkw[2])
        c.px(lx, ly - 1, wod[3])
        if i % 3 == 1:
            c.px(lx, ly, org[4])  # glowing ember crack in bark
    # Right-leaning log
    for i in range(13):
        lx = 41 - i
        ly = 33 + (i // 5)
        c.hline(lx - 1, lx, ly, dkw[1])
        c.px(lx, ly - 1, wod[2])
        if i % 3 == 0:
            c.px(lx, ly, red[4])
    # Cut log end rings
    c.rect(20, 33, 21, 34, cha[4])
    c.rect(41, 33, 42, 34, cha[3])

    # Multi-tongued crackling flames (y=23..35)
    # Outer crimson flame licks
    flame_tongues = [
        (24, 28, 34), (25, 27, 34), (27, 25, 34), (28, 24, 35),
        (30, 23, 35), (31, 22, 35), (32, 23, 35), (33, 25, 35),
        (35, 24, 34), (36, 26, 34), (38, 27, 34), (39, 29, 34),
    ]
    for fx, fy_top, fy_bot in flame_tongues:
        c.vline(fx, fy_top, fy_bot, red[3])
        c.vline(fx, fy_top + 1, fy_bot, org[3])
        if fy_bot - fy_top >= 7:
            c.vline(fx, fy_top + 2, fy_bot - 1, org[4])
            c.vline(fx, fy_top + 4, fy_bot - 1, yel[4])
    # Bright golden-ivory flame hearts
    for hx, hy0, hy1 in [(27, 29, 33), (30, 27, 34), (31, 26, 34), (32, 28, 34), (35, 29, 33), (38, 31, 33)]:
        c.vline(hx, hy0, hy1, yel[5])
    for cx_core, cy_core in [(30, 31), (31, 30), (31, 32), (32, 32), (28, 32), (35, 32)]:
        c.px(cx_core, cy_core, cre[6])
    # Rising ember sparks inside dark arch
    for sx, sy, sc in [(23, 25, org[4]), (29, 21, yel[5]), (34, 22, org[5]), (40, 25, red[4])]:
        c.px(sx, sy, sc)

    # Wrought-Iron Basket Grate & Twin Brass Fire-Dog Andirons (x=19..44, y=31..39)
    # Horizontal iron grate rails
    c.hline(21, 42, 34, kur[2])
    c.hline(21, 42, 37, kur[1])
    # Vertical iron basket bars (allowing fire to gleam between bars)
    for gx in range(23, 41, 3):
        c.vline(gx, 33, 38, kur[1])
        c.px(gx, 33, kur[4])
    # Twin tall Brass Andirons (fire-dogs) at x=19..21 and x=42..44
    for ax in (20, 43):
        c.px(ax, 30, cre[6])
        c.rect(ax - 1, 31, ax + 1, 32, yel[4])  # brass finial ball
        c.px(ax - 1, 31, yel[5])
        c.vline(ax, 33, 38, yel[3])             # brass column
        c.hline(ax - 1, ax + 1, 38, yel[2])     # brass splayed legs

    # --- 6) Projecting Stone Hearth Apron Slab (x=2..61, y=38..45) ---
    c.rect(2, 39, 61, 44, stn[0])
    # 3/4 flagstone hearth top plane (y=39..42 -> 4px deep projecting slab)
    c.rect(3, 39, 60, 42, flg[4])
    c.hline(3, 60, 42, stn[5])  # front stone lip
    # Warm golden-orange firelight bounce across center hearthstones!
    c.rect(18, 39, 45, 41, rft[5])
    c.rect(23, 39, 40, 40, rft[6])
    c.hline(20, 43, 42, cre[5])
    # Flagstone joints on apron
    for jx in (11, 21, 32, 42, 52):
        c.vline(jx, 39, 42, flg[2])
    # Front carved stone hearth riser (y=43)
    c.hline(3, 60, 43, stn[3])
    c.hline(19, 44, 43, stn[4])
    for jx in (11, 21, 32, 42, 52):
        c.px(jx, 43, stn[1])

    # --- 7) Brass Fireplace Companion Tool Set on Right Hearth (x=55..60, y=27..42) ---
    c.px(57, 27, cre[6])
    c.hline(56, 58, 28, yel[5])         # top brass tool ring
    c.vline(57, 29, 40, yel[3])         # center stand rod
    c.vline(55, 30, 39, stl[4])         # hanging iron poker
    c.px(55, 30, yel[4])
    c.vline(59, 30, 39, stl[3])         # hanging brass/iron shovel
    c.rect(58, 38, 59, 39, kur[3])
    c.rect(55, 40, 59, 41, yel[4])      # heavy round brass base on hearthstone
    c.hline(55, 59, 42, org[1])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-com-red-sofa (3x2 = 48x32, Class A)
# Plush tufted crimson velvet chesterfield sofa with rolled arms and gold tassel cushions.
# ---------------------------------------------------------------------------
def make_com_red_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    dkw = R["darkwood"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 45, 28, 30, asp[0])

    # 4 Turned Mahogany Bun Feet (y=26..29)
    for fx0 in (5, 16, 29, 39):
        c.rect(fx0, 26, fx0 + 3, 29, dkw[0])
        c.rect(fx0 + 1, 27, fx0 + 2, 28, cha[3])
        c.px(fx0 + 1, 27, cha[5])

    # --- Gently Arched Chesterfield Backrest Silhouette & 3/4 Rolled Top (y=3..15) ---
    # Soft dark-burgundy velvet outer contour (NOT a box)
    c.rect(6, 4, 41, 15, mpl[0])
    c.hline(10, 37, 3, mpl[0])   # curved upper crest arch
    # Plush 3/4 cylindrical backrest top roll (y=4..8 -> 5px deep visible velvet roll)
    c.hline(10, 37, 4, mpl[3])
    c.rect(7, 5, 40, 8, red[3])
    c.hline(9, 36, 5, red[4])    # top-left daylight highlight along velvet crest
    c.hline(11, 28, 6, red[5])   # plush velvet sheen
    # Button-roll dimples along top crest
    for tx in range(11, 38, 5):
        c.px(tx, 5, mpl[2])
        c.px(tx, 7, red[2])
    c.hline(8, 39, 8, red[2])

    # Diamond-Tufted Velvet Backrest Front Face (x=8..39, y=9..15)
    c.rect(8, 9, 39, 15, mpl[2])
    # Row 1 puffs & sunken buttons
    for bx in range(11, 38, 5):
        c.rect(bx - 2, 9, bx - 1, 11, red[3])
        c.px(bx - 2, 9, red[4])
        c.px(bx, 10, mpl[0])     # deep button dimple
        c.px(bx + 1, 11, mpl[1])
    # Row 2 staggered puffs & sunken buttons
    for bx in range(13, 37, 5):
        c.rect(bx - 2, 12, bx - 1, 14, red[3])
        c.px(bx - 2, 12, red[4])
        c.px(bx, 13, mpl[0])     # deep button dimple
        c.px(bx - 1, 14, mpl[1])

    # --- Deep 3/4 Velvet Seat Deck (x=9..38, y=15..22 -> 8px deep 3/4 seat plane!) ---
    c.rect(9, 15, 38, 22, mpl[1])
    # 3 plump seat cushions: x=9..18, 19..28, 29..38
    for c_idx, (sx0, sx1) in enumerate(((9, 18), (19, 28), (29, 38))):
        c.rect(sx0, 15, sx1, 21, red[3])
        c.hline(sx0 + 1, sx1 - 1, 15, mpl[2])  # rear seat tuck shadow
        c.rect(sx0 + 1, 16, sx1 - 1, 19, red[4] if c_idx < 2 else red[3])
        c.hline(sx0 + 1, sx1 - 2, 17, red[4])
        # Plump rounded front cushion nose + golden piping cord (y=20..22)
        c.hline(sx0 + 1, sx1 - 1, 20, red[4])
        c.hline(sx0, sx1, 21, yel[3])          # gold piping trim!
        if c_idx < 2:
            c.px(sx0 + 2, 21, yel[4])
        c.hline(sx0, sx1, 22, mpl[2])
        # Cushion divider crease
        if sx1 < 38:
            c.vline(sx1, 15, 22, mpl[0])

    # --- Outward-Flared Rolled Chesterfield Scroll Armrests (Left x=2..9, Right x=38..45) ---
    # Left Rolled Arm (x=2..9, y=9..24)
    c.rect(3, 9, 9, 24, mpl[0])
    c.rect(2, 10, 8, 17, mpl[0])
    # 3/4 curved cylindrical top surface of left arm (y=10..16)
    c.rect(3, 10, 8, 16, red[3])
    c.rect(3, 11, 7, 15, red[4])
    c.vline(4, 11, 14, red[5])   # bright top-left velvet highlight
    c.vline(8, 11, 16, mpl[2])   # inner arm tuck
    # Front pleated spiral scroll face of left arm (y=17..23) with brass nailheads
    c.rect(3, 17, 8, 23, mpl[2])
    c.rect(4, 18, 7, 22, red[2])
    c.px(5, 19, mpl[0])          # spiral center button
    c.px(5, 18, red[4])
    for ax, ay in [(3, 18), (4, 17), (7, 17), (8, 19), (8, 21), (4, 22), (6, 23)]:
        c.px(ax, ay, yel[4])     # brass nailhead studs

    # Right Rolled Arm (x=38..45, y=9..24)
    c.rect(38, 9, 44, 24, mpl[0])
    c.rect(39, 10, 45, 17, mpl[0])
    # 3/4 curved cylindrical top surface of right arm (y=10..16)
    c.rect(39, 10, 44, 16, red[2])
    c.rect(39, 11, 43, 15, red[3])
    c.vline(40, 11, 14, red[4])
    # Front spiral scroll face of right arm (y=17..23) with brass nailheads
    c.rect(39, 17, 44, 23, mpl[1])
    c.rect(40, 18, 43, 22, mpl[3])
    c.px(42, 19, mpl[0])
    c.px(41, 18, red[3])
    for ax, ay in [(39, 19), (40, 17), (43, 17), (44, 18), (43, 22), (41, 23), (39, 21)]:
        c.px(ax, ay, yel[3])

    # --- Two Angled Gold-Tassel Velvet Throw Pillows in Corners ---
    # Left cushion (x=9..15, y=11..18)
    c.rect(9, 12, 14, 17, org[1])
    c.rect(10, 12, 14, 16, yel[4])
    c.rect(10, 12, 12, 14, yel[5])
    c.px(11, 13, cre[6])
    c.px(12, 14, red[3])         # embroidered crimson lion dot
    c.px(9, 11, yel[5])          # top-left gold tassel
    c.px(15, 17, org[4])         # bottom-right gold tassel

    # Right cushion (x=33..38, y=11..18)
    c.rect(33, 12, 38, 17, org[1])
    c.rect(33, 12, 37, 16, yel[3])
    c.rect(34, 12, 36, 14, yel[4])
    c.px(35, 14, red[3])
    c.px(38, 11, yel[4])         # top-right gold tassel
    c.px(32, 17, org[4])         # bottom-left gold tassel

    # --- Lower Upholstered Skirt & Gold Bullion Fringe (x=4..43, y=23..26) ---
    c.rect(4, 23, 43, 26, mpl[0])
    c.hline(5, 42, 23, mpl[2])
    c.hline(5, 42, 24, red[2])
    # Gold tassel fringe skirt row at y=25
    for gx in range(5, 43):
        c.px(gx, 25, yel[4] if gx % 2 == 0 else org[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-com-grn-sofa (3x2 = 48x32, Class A)
# Sleek dark-emerald tufted leather gothic sofa framed in carved ebony wood.
# ---------------------------------------------------------------------------
def make_com_grn_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    grn = R["green"]
    fol = R["foliage"]
    tel = R["teal"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 45, 28, 30, asp[0])

    # 4 Sculpted Ebony Claw-and-Ball Feet (y=26..29)
    for fx0 in (4, 16, 29, 40):
        c.rect(fx0, 26, fx0 + 3, 29, kur[0])
        c.rect(fx0 + 1, 27, fx0 + 2, 28, kur[3])
        c.px(fx0 + 1, 28, stl[4])  # silver claw highlight

    # --- Gothic Carved Ebony Crest Frame & Finials (y=2..7) ---
    # Center pointed gothic arch crest (x=19..28, y=2..5)
    c.rect(19, 3, 28, 6, kur[0])
    c.hline(22, 25, 2, kur[2])
    c.hline(20, 27, 4, kur[3])
    c.px(23, 3, stl[6])          # silver serpent crest jewel
    c.px(24, 3, tel[4])
    # Left & Right Gothic Corner Finials (x=5..8 and x=39..42, y=3..6)
    for px0 in (5, 39):
        c.rect(px0, 3, px0 + 3, 6, kur[0])
        c.hline(px0 + 1, px0 + 2, 3, kur[4])
        c.hline(px0 + 1, px0 + 2, 4, stl[4])
    # Molded 3/4 ebony top rail spanning sofa back (x=6..41, y=4..6)
    c.hline(8, 39, 4, kur[1])
    c.hline(7, 40, 5, kur[3])
    c.hline(10, 35, 5, kur[4])

    # --- 3/4 Dark-Emerald Leather Top Roll & Tufted Gothic Backrest (x=7..40, y=6..15) ---
    c.rect(7, 6, 40, 15, fol[0])
    # 4px sleek emerald leather 3/4 top roll (y=6..9)
    c.rect(8, 6, 39, 9, grn[2])
    c.hline(9, 36, 7, grn[3])
    c.hline(10, 29, 7, tel[4])   # glossy leather specular sheen!
    # Diamond-tufted dark-emerald leather front face (x=9..38, y=9..15)
    c.rect(9, 9, 38, 15, grn[1])
    for bx in range(12, 37, 5):
        c.rect(bx - 2, 9, bx - 1, 11, grn[2])
        c.px(bx - 2, 9, grn[4])  # tight leather puff highlight
        c.px(bx, 10, fol[0])     # deep leather crease
        c.px(bx, 11, stl[5])     # silver tufting button
    for bx in range(14, 36, 5):
        c.rect(bx - 2, 12, bx - 1, 14, grn[2])
        c.px(bx - 2, 12, tel[3])
        c.px(bx, 13, fol[0])
        c.px(bx, 14, stl[4])

    # --- Deep 3/4 Sleek Emerald Leather Seat Deck (x=9..38, y=15..22 -> 8px top plane!) ---
    c.rect(9, 15, 38, 22, fol[0])
    for c_idx, (sx0, sx1) in enumerate(((9, 18), (19, 28), (29, 38))):
        c.rect(sx0, 15, sx1, 21, grn[2])
        c.hline(sx0 + 1, sx1 - 1, 15, grn[1])  # rear shadow tuck
        c.rect(sx0 + 1, 16, sx1 - 1, 19, grn[3] if c_idx < 2 else grn[2])
        # Glossy diagonal leather sheen on top-left of each cushion
        c.hline(sx0 + 1, sx0 + 5, 17, grn[4])
        c.px(sx0 + 2, 17, tel[4])
        # Tailored front bolster + silver piping (y=20..22)
        c.hline(sx0 + 1, sx1 - 1, 20, grn[3])
        c.hline(sx0, sx1, 21, stl[4])
        c.hline(sx0, sx1, 22, grn[1])
        if sx1 < 38:
            c.vline(sx1, 15, 22, fol[0])

    # --- Carved Ebony S-Scroll Armrests with Padded Leather Tops (x=3..9 & x=38..44) ---
    for ax0, ax1, is_left in ((3, 9, True), (38, 44, False)):
        c.rect(ax0, 10, ax1, 25, kur[0])
        # 3/4 ebony wood side rails + inset emerald leather arm pad (y=11..16)
        c.rect(ax0 + 1, 11, ax1 - 1, 16, kur[3] if is_left else kur[2])
        c.rect(ax0 + 2, 11, ax1 - 2, 15, grn[3] if is_left else grn[2])
        c.px(ax0 + 2, 12, tel[4] if is_left else grn[3])
        c.hline(ax0 + 1, ax1 - 1, 16, kur[4] if is_left else kur[3])
        # Carved ebony front knuckle with silver serpent/scroll inlay (y=17..24)
        c.rect(ax0 + 1, 17, ax1 - 1, 24, kur[2] if is_left else kur[1])
        c.vline(ax0 + 2, 18, 22, stl[5] if is_left else stl[4])
        c.px(ax0 + 3, 18, cwh[5])
        c.px(ax0 + 3, 22, stl[4])

    # Sleek Silver-Trimmed Emerald Silk Throw Pillow on Left (x=10..15, y=12..18)
    c.rect(10, 12, 15, 17, tel[0])
    c.rect(10, 12, 14, 16, tel[3])
    c.px(11, 13, tel[5])
    c.px(12, 14, cwh[5])         # silver embroidery thread
    c.px(13, 15, stl[5])

    # --- Carved Gothic Ebony Front Apron with Trefoil Arches (x=5..42, y=23..26) ---
    c.rect(5, 23, 42, 26, kur[0])
    c.hline(6, 41, 23, kur[3])
    c.hline(6, 41, 24, kur[2])
    # Silver gothic studs & carved arch recesses along apron
    for gx in range(8, 41, 4):
        c.px(gx, 24, stl[5])
        c.hline(gx + 1, min(40, gx + 2), 25, kur[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-com-blu-chair (2x2 = 32x32, Class A)
# High-backed cobalt velvet armchair paired with a matching brass-studded footstool.
# ---------------------------------------------------------------------------
def make_com_blu_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    dkw = R["darkwood"]
    wod = R["wood"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows for L-shaped armchair + offset foreground footstool
    c.shadow_under(4, 23, 25, 27, asp[0])
    c.shadow_under(16, 30, 28, 30, asp[0])

    # ================= PART A: High-Backed Cobalt Wingback Armchair (x=2..23, y=2..26) =================
    # Walnut cabriole legs (y=22..26)
    for lx in (4, 19):
        c.rect(lx, 22, lx + 2, 26, dkw[0])
        c.vline(lx + 1, 23, 25, wod[4])
    # Rear legs peeking slightly
    c.rect(7, 23, 8, 25, dkw[1])

    # Arched high crest & 3/4 top roll of backrest (x=5..20, y=2..6)
    c.rect(5, 3, 20, 15, nav[0])
    c.hline(8, 17, 2, nav[0])
    c.hline(8, 17, 3, blu[4])    # 3/4 top crest roll catching top-left sun
    c.rect(6, 4, 19, 5, blu[3])
    c.hline(7, 15, 4, blu[5])

    # Projecting Side "Wings" angled forward in 3/4 view (Left x=2..6, Right x=19..23, y=5..14)
    # Left wing (sunlit outer/top bevel)
    c.rect(3, 5, 6, 13, nav[0])
    c.rect(2, 6, 5, 12, nav[0])
    c.rect(3, 6, 5, 11, blu[4])
    c.vline(3, 6, 10, blu[5])
    c.vline(5, 7, 12, blu[2])
    # Right wing (inner face + 3/4 top thickness)
    c.rect(19, 5, 22, 13, nav[0])
    c.rect(20, 6, 23, 12, nav[0])
    c.rect(20, 6, 22, 11, blu[2])
    c.hline(20, 22, 6, blu[4])   # 3/4 top edge of right wing
    c.vline(20, 7, 11, nav[2])   # shaded inner cheek

    # Tufted Cobalt Velvet High Backrest (x=6..19, y=6..14)
    c.rect(6, 6, 19, 14, blu[2])
    for bx, by in [(9, 8), (13, 8), (16, 8), (11, 11), (15, 11)]:
        c.px(bx - 1, by - 1, blu[4])
        c.px(bx, by, nav[1])     # button dimple
        c.px(bx, by, yel[3])     # tiny bronze-gold tuft button

    # Plush 3/4 Cobalt Velvet Seat Cushion (x=6..19, y=14..19 -> 6px deep seat plane)
    c.rect(6, 14, 19, 19, blu[3])
    c.hline(7, 18, 14, nav[2])
    c.rect(7, 15, 17, 18, blu[4])
    c.hline(6, 19, 19, yel[3])   # bronze-gold seat piping

    # Small Bronze-Star Accent Lumbar Pillow (x=8..15, y=11..15)
    c.rect(8, 12, 15, 15, nav[1])
    c.rect(9, 12, 14, 14, nav[3])
    c.px(11, 13, yel[5])         # embroidered bronze star
    c.px(12, 13, cre[5])

    # Rolled Cobalt Armrests with Brass Studs (Left x=2..6, Right x=19..22, y=12..21)
    # Left arm
    c.rect(2, 12, 6, 21, nav[0])
    c.rect(3, 13, 5, 16, blu[4])  # 3/4 top cylinder of left arm
    c.vline(3, 13, 15, blu[5])
    c.rect(3, 17, 5, 20, blu[2])  # front scroll
    c.px(4, 17, yel[4])           # brass nailhead arch
    c.px(3, 19, yel[4])
    c.px(5, 19, yel[4])
    # Right arm
    c.rect(19, 12, 23, 21, nav[0])
    c.rect(20, 13, 22, 16, blu[3])  # 3/4 top cylinder of right arm
    c.rect(20, 17, 22, 20, nav[2])
    c.px(21, 17, yel[4])
    c.px(20, 19, yel[3])
    c.px(22, 19, yel[3])

    # Chair lower apron with brass studs (x=4..21, y=20..22)
    c.rect(4, 20, 21, 22, nav[0])
    c.hline(5, 20, 20, blu[2])
    for sx in range(5, 20, 2):
        c.px(sx, 21, yel[4])

    # ================= PART B: Matching Brass-Studded Footstool (x=15..29, y=18..29) =================
    # Petite turned walnut legs (y=27..29)
    for fx in (16, 27):
        c.rect(fx, 27, fx + 1, 29, dkw[0])
        c.px(fx, 28, wod[4])
    c.px(20, 28, dkw[1])

    # Footstool cushion & frame body (x=15..29, y=18..27)
    c.rect(16, 18, 28, 27, nav[0])
    c.rect(15, 19, 29, 26, nav[0])
    # Plush 3/4 tufted cobalt velvet top cushion (y=19..23 -> 5px deep visible top!)
    c.rect(16, 19, 28, 23, blu[3])
    c.rect(17, 19, 26, 22, blu[4])
    c.hline(17, 23, 20, blu[5])  # top-left velvet sheen
    # Center tuft dimple & brass button on ottoman top
    c.px(22, 21, yel[5])
    c.px(21, 21, blu[2])
    c.px(23, 21, blu[2])
    c.hline(16, 28, 23, blu[4])  # front cushion lip
    # Walnut & brass-studded side band (y=24..26)
    c.hline(16, 28, 24, dkw[2])
    c.hline(16, 28, 25, nav[1])
    for sx in range(17, 28, 2):
        c.px(sx, 25, yel[4] if sx < 24 else org[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-com-ylw-chair (2x2 = 32x32, Class A)
# Cozy warm mustard-and-ochre patchwork plush armchair with knitted throw blanket.
# ---------------------------------------------------------------------------
def make_com_ylw_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yel = R["yellow"]
    org = R["orange"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cre = R["cream"]
    red = R["red"]
    brk = R["brick"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    def patch(x: int, y: int, lift: int = 0) -> tuple[int, int, int, int]:
        """Cozy 3x3 woven mustard, ochre, and russet-honey patchwork pattern."""
        cell = ((x // 3) + (y // 3)) % 3
        if cell == 0:
            ramp = yel
            idx = 3 + lift
        elif cell == 1:
            ramp = org
            idx = 3 + lift
        else:
            ramp = ced
            idx = 3 + lift
        return ramp[max(1, min(len(ramp) - 1, idx))]

    # Soft bottom-right contact shadow
    c.shadow_under(5, 29, 28, 30, asp[0])

    # 4 Warm Honey-Oak Bun Feet (y=26..29)
    for fx in (5, 24):
        c.rect(fx, 26, fx + 2, 29, dkw[1])
        c.rect(fx + 1, 27, fx + 2, 28, flw[4])
        c.px(fx + 1, 27, flw[5])

    # --- Plump Rounded Overstuffed Armchair Silhouette (x=3..28, y=3..26) ---
    # Soft warm dark-brown outline (rounded ears, zero sharp box corners!)
    c.rect(6, 3, 25, 26, flw[0])
    c.rect(5, 4, 26, 26, flw[0])
    c.rect(3, 11, 28, 25, flw[0])
    c.px(3, 11, None)
    c.px(28, 11, None)

    # 1) Thick Rounded 3/4 Backrest Top Roll (x=6..25, y=4..8 -> 5px deep top roll!)
    for y in range(4, 9):
        for x in range(6, 26):
            lift = 2 if (y <= 6 and x <= 18) else 1
            c.px(x, y, patch(x, y, lift))
    # Subtle stitched seam along backrest crest
    for x in range(7, 25, 3):
        c.px(x, 6, yel[2])

    # 2) Cushioned Patchwork Backrest Front (x=7..24, y=9..15)
    for y in range(9, 16):
        for x in range(7, 25):
            lift = 0 if y < 14 else -1
            c.px(x, y, patch(x, y, lift))
    # Cozy tufted buttons on backrest
    for bx, by in [(10, 11), (15, 11), (20, 11)]:
        c.px(bx, by, flw[1])
        c.px(bx - 1, by - 1, yel[5])

    # 3) Deep Plush 3/4 Seat Cushion (x=8..23, y=15..22 -> 8px deep 3/4 seat plane!)
    for y in range(15, 22):
        for x in range(8, 24):
            lift = 1 if y in (16, 17, 18, 20) else 0
            if y == 15:
                lift = -1
            c.px(x, y, patch(x, y, lift))
    # Plump front seat bolster highlight & seam (y=21..22)
    c.hline(8, 23, 21, yel[4])
    c.hline(8, 23, 22, org[2])

    # 4) Chubby Rolled Cylindrical Armrests (Left x=4..8, Right x=23..27, y=11..24)
    for y in range(11, 17):
        for x in range(4, 8):
            c.px(x, y, patch(x, y, 2 if x <= 5 else 1))
        for x in range(24, 28):
            c.px(x, y, patch(x, y, 1 if x <= 25 else 0))
    # Pleated round arm scroll fronts (y=17..23)
    c.rect(4, 17, 7, 23, org[3])
    c.rect(5, 18, 6, 21, yel[4])
    c.px(5, 19, flw[1])          # left scroll button
    c.rect(24, 17, 27, 23, org[2])
    c.rect(25, 18, 26, 21, yel[3])
    c.px(25, 19, flw[1])

    # Lower cozy skirt front (x=5..26, y=23..25)
    for x in range(6, 26):
        c.px(x, 23, patch(x, 23, 0))
        c.px(x, 24, patch(x, 24, -1))
        c.px(x, 25, flw[1])

    # 5) Plump Russet-Berry Cushion nestled in left corner (x=8..14, y=11..17)
    c.rect(8, 12, 13, 17, brk[1])
    c.rect(9, 12, 13, 16, brk[4])
    c.rect(9, 12, 11, 14, brk[5])
    c.px(11, 14, cre[6])         # wooden/cream center button

    # 6) Cozy Knitted Cream & Burgundy Throw Blanket Draped over Right Shoulder & Arm!
    # Cascades from backrest top (x=18..25, y=4..9) across right arm & down side (x=20..28, y=10..26)
    # Backrest drape
    c.rect(18, 4, 24, 9, cre[2])
    c.rect(19, 4, 23, 8, cre[5])
    c.hline(19, 23, 5, cre[6])
    c.hline(19, 23, 7, red[3])   # woven burgundy stripe
    # Diagonal fold across seat corner into right armrest (x=19..28, y=10..25)
    c.rect(20, 10, 25, 15, cre[4])
    c.rect(21, 11, 24, 14, cre[5])
    c.rect(22, 13, 28, 25, cre[1])
    c.rect(23, 13, 27, 24, cre[5])
    c.vline(24, 13, 23, cre[6])  # cable-knit highlight ridge
    # Woven burgundy & mustard stripes on hanging blanket end
    c.hline(23, 27, 16, red[3])
    c.hline(23, 27, 19, yel[4])
    c.hline(23, 27, 22, red[3])
    # Hanging wool blanket tassels at bottom-right (y=25..27)
    for tx in (23, 25, 27):
        c.vline(tx, 25, 27, cre[5])
        c.px(tx, 27, cre[6])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-com-chess-tbl (2x2 = 32x32, Class A)
# Carved square oak table inlaid with marble chessboard and miniature stone chess pieces.
# ---------------------------------------------------------------------------
def make_com_chess_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    whi = R["white"]
    kaw = R["kawara"]
    til = R["tile"]
    yel = R["yellow"]
    mpl = R["maple"]
    red = R["red"]
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 28, 28, 30, asp[0])

    # --- Turned Gothic Oak Legs & H-Stretcher (y=21..29) ---
    # Rear legs & cross stretcher (y=23..27)
    c.rect(8, 23, 9, 27, dkw[1])
    c.rect(22, 23, 23, 27, dkw[1])
    c.hline(7, 24, 26, dkw[2])
    c.hline(8, 23, 25, wod[3])
    # Front carved legs (x=5..7 and x=24..26, y=22..29)
    for lx in (5, 24):
        c.rect(lx, 22, lx + 2, 29, dkw[0])
        c.vline(lx + 1, 22, 28, wod[4] if lx == 5 else wod[3])
        c.px(lx + 1, 24, ced[5])  # turned wood knop highlight
        c.px(lx + 1, 28, ced[4])

    # --- Chamfered Carved Oak Tabletop (x=3..28, y=6..19 -> 14px deep 3/4 top plane!) ---
    c.rect(4, 6, 27, 19, dkw[1])
    c.rect(3, 7, 28, 18, dkw[1])
    # Warm oak mitered tabletop frame
    c.rect(4, 7, 27, 18, ced[4])
    c.hline(5, 26, 7, ced[3])
    c.vline(4, 7, 18, ced[5])     # sunlit left bevel
    c.hline(4, 27, 18, ced[5])    # bright sunlit front tabletop lip!
    # Brass corner inlay clasps
    for bx, by in [(5, 8), (26, 8), (5, 17), (26, 17)]:
        c.px(bx, by, yel[4])

    # Carved Oak Front Apron & Piece-Storage Drawer (x=5..26, y=20..22)
    c.rect(5, 20, 26, 22, dkw[1])
    c.hline(6, 25, 20, wod[3])
    c.rect(10, 20, 21, 21, flw[2])
    c.hline(15, 16, 21, yel[5])   # tiny brass drawer pull

    # --- Inlaid Marble Chessboard (x=7..24, y=8..16 -> 6x4 foreshortened 3/4 grid) ---
    c.frame(6, 8, 25, 17, dkw[2])
    # 6 columns (3px wide each: x=7..24) x 4 rows (2px tall each: y=9..16)
    for row in range(4):
        for col in range(6):
            sx0 = 7 + col * 3
            sy0 = 9 + row * 2
            is_light = (row + col) % 2 == 0
            if is_light:
                sq_col = cre[6] if (col + row) < 4 else cre[5]
            else:
                sq_col = kaw[2] if col < 3 else kaw[1]
            c.rect(sx0, sy0, sx0 + 2, sy0 + 1, sq_col)
            if is_light:
                c.px(sx0, sy0, whi[6])
            else:
                c.px(sx0, sy0, til[2])

    # --- Miniature 3D Carved Stone Wizard Chess Pieces (standing UP from squares!) ---
    # 1) Ivory Marble Pieces (left/rear army)
    # Tall White King at (10..11, y=4..10) — rises above rear rim for crisp 3D profile!
    c.px(12, 10, stn[2])          # cast shadow on square
    c.rect(10, 5, 11, 10, stn[3])
    c.vline(10, 5, 10, whi[6])
    c.vline(11, 6, 10, cre[4])
    c.px(10, 4, yel[5])           # tiny golden crown tip!
    c.px(11, 4, whi[5])

    # White Queen at (14, y=6..11)
    c.px(15, 11, kaw[0])
    c.vline(14, 6, 11, whi[6])
    c.px(14, 6, cre[5])
    c.px(13, 10, stn[4])

    # White Knight & Pawn at (8, y=9..13) and (13, y=11..14)
    c.vline(8, 9, 13, whi[5])
    c.px(9, 10, whi[6])           # horse muzzle facing right!
    c.px(9, 13, stn[2])
    c.vline(13, 11, 14, cre[6])
    c.px(14, 14, stn[2])

    # Captured White Pawn resting on left oak border (x=5, y=12..14)
    c.vline(5, 12, 14, whi[5])
    c.px(5, 12, whi[6])

    # 2) Dark Crimson / Obsidian Armored Pieces (right/front army)
    # Tall Crimson-Obsidian King at (20..21, y=5..11)
    c.px(22, 11, kaw[0])
    c.rect(20, 6, 21, 11, kur[1])
    c.vline(20, 6, 11, mpl[3])
    c.px(20, 5, red[4])           # scarlet helm plume!
    c.px(21, 5, mpl[2])

    # Obsidian Queen/Bishop at (17, y=8..13)
    c.vline(17, 8, 13, kur[2])
    c.px(17, 8, mpl[4])
    c.px(18, 13, kaw[0])

    # Crimson Rook & Pawn at (22, y=10..15) and (16, y=12..15)
    c.rect(22, 10, 23, 15, mpl[1])
    c.vline(22, 10, 15, mpl[3])
    c.px(22, 10, red[4])
    c.vline(16, 12, 15, mpl[3])
    c.px(16, 12, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-com-notice-bd (3x2 = 48x32, Class A)
# Framed wooden bulletin board pinned with parchment flyers, Quidditch tryouts, and lost owl notes.
# ---------------------------------------------------------------------------
def make_com_notice_bd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    blu = R["blue"]
    grn = R["green"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadows under twin carved T-trestle feet
    c.shadow_under(5, 13, 29, 30, asp[0])
    c.shadow_under(35, 44, 29, 30, asp[0])
    c.shadow_under(11, 38, 28, 29, asp[0])

    # --- Freestanding Carved Oak T-Trestle Posts & Lower Stretcher (y=23..30) ---
    # Lower cross-stretcher bar (x=9..38, y=26..27)
    c.rect(9, 26, 38, 27, dkw[1])
    c.hline(10, 37, 26, wod[3])
    # Twin carved T-feet with 3/4 forward-projecting base shoes (x=5..11 and x=36..42, y=24..30)
    for fx0 in (5, 36):
        c.rect(fx0 + 1, 24, fx0 + 5, 28, dkw[0])
        c.rect(fx0 + 2, 24, fx0 + 4, 27, wod[3])
        # 3/4 projecting timber shoe foot (y=27..30)
        c.rect(fx0, 27, fx0 + 6, 30, dkw[0])
        c.rect(fx0 + 1, 27, fx0 + 5, 28, ced[4])  # 3/4 top of wooden foot
        c.hline(fx0 + 1, fx0 + 5, 29, wod[2])

    # --- Molded 3/4 Gothic Oak Cornice Hood Roof at Top (x=3..44, y=2..8 -> 7px top plane!) ---
    c.rect(4, 2, 43, 7, dkw[0])
    c.rect(3, 4, 44, 7, dkw[0])
    # Twin gothic acorn finials on top corners (x=6..7 and x=40..41, y=1..2)
    for px0 in (6, 40):
        c.rect(px0, 1, px0 + 1, 2, yel[4])
        c.px(px0, 1, cre[6])
    # 3/4 sloped oak hood top plane (y=3..6)
    c.rect(5, 3, 42, 6, wod[4])
    c.hline(5, 42, 3, wod[3])
    c.rect(4, 4, 34, 5, ced[4])
    c.hline(4, 43, 6, ced[5])     # crisp sunlit front eave lip of wooden hood!
    c.hline(4, 43, 7, dkw[2])     # front fascia trim

    # --- Main Oak Bulletin Frame & Textured Corkboard (x=5..42, y=8..24) ---
    c.rect(5, 8, 42, 24, dkw[0])
    # Left & right carved oak stiles with brass corner brackets
    c.rect(6, 8, 7, 22, wod[4])
    c.vline(6, 8, 22, ced[4])
    c.rect(40, 8, 41, 22, wod[2])
    for bx, by in [(6, 8), (41, 8), (6, 21), (41, 21)]:
        c.px(bx, by, yel[4])

    # Projecting 3/4 Bottom Pin & Chalk Ledge Tray (x=4..43, y=22..24 -> 3px shelf!)
    c.rect(4, 22, 43, 24, dkw[0])
    c.hline(5, 42, 22, ced[4])    # 3/4 top tray surface
    c.hline(5, 42, 23, ced[5])    # bright front lip
    # Tiny chalk pieces & brass pins sitting on tray
    c.hline(12, 14, 22, whi[6])
    c.px(28, 22, red[4])
    c.px(30, 22, yel[5])

    # Warm Textured Cork Interior (x=8..39, y=8..21)
    c.rect(8, 8, 39, 21, flw[3])
    c.hline(8, 39, 8, dkw[2])     # under-hood cast shadow on top of cork
    c.vline(8, 8, 21, wod[2])     # left inner frame recess shadow
    # Subtle natural cork grain speckles
    for gx in range(9, 39, 4):
        for gy in range(10, 21, 3):
            c.px(gx + (gy % 2), gy, ced[3] if (gx + gy) % 3 == 0 else wod[3])

    # --- Asymmetric Overlapping Wizard Flyers & Notices Pinned to Cork ---
    # 1) Scarlet & Gold Quidditch Tryouts Poster (left, x=9..17, y=9..19)
    c.rect(10, 10, 18, 20, wod[2])  # paper drop shadow
    c.rect(9, 9, 17, 19, cre[5])
    c.rect(9, 9, 17, 11, red[3])    # scarlet banner header
    c.hline(10, 16, 10, yel[4])     # gold title stripe
    # Mini Quidditch broom & golden hoop emblem!
    c.hline(11, 15, 14, wod[4])
    c.px(15, 14, yel[4])
    c.px(16, 13, yel[5])
    c.px(13, 12, yel[5])            # golden goal ring
    c.hline(10, 15, 17, red[3])
    c.px(13, 9, yel[5])             # gleaming brass thumbtack

    # 2) Official Head-of-House Parchment Decree with Red Wax Seal (center-top, x=19..28, y=9..16)
    c.rect(20, 10, 29, 17, wod[2])
    c.rect(19, 9, 28, 16, cre[6])
    c.hline(20, 26, 11, dkw[2])
    c.hline(20, 27, 13, dkw[3])
    c.hline(20, 24, 15, dkw[2])
    c.rect(26, 14, 27, 15, red[3])  # red wax seal!
    c.px(26, 14, red[4])
    c.px(26, 16, red[2])            # tiny hanging seal ribbon
    c.px(23, 9, red[4])             # red pushpin

    # 3) Tilted Yellow Prefect / Hogsmeade Memo (center-bottom, x=18..25, y=16..21)
    c.rect(18, 16, 25, 20, yel[4])
    c.hline(18, 24, 16, yel[5])
    c.hline(19, 23, 18, org[3])
    c.hline(19, 22, 19, org[2])
    c.px(21, 16, grn[4])            # emerald pushpin

    # 4) Pale-Blue "LOST OWL" Notice with Snowy Owl Doodle & Tear-Off Tabs (right, x=30..38, y=9..18)
    c.rect(31, 10, 39, 18, wod[2])
    c.rect(30, 9, 38, 17, cwh[5])
    c.hline(30, 38, 9, blu[3])      # blue "LOST OWL" header
    # Tiny 3x3 white snowy owl silhouette in center of flyer
    c.rect(33, 11, 35, 13, whi[6])
    c.px(33, 12, yel[4])            # owl eyes
    c.px(35, 12, yel[4])
    c.hline(31, 37, 15, blu[2])
    # Tear-off vertical tabs along bottom of flyer (y=17)
    for tx in range(30, 39, 2):
        c.px(tx, 17, cwh[5])
        if tx + 1 <= 38:
            c.px(tx + 1, 17, flw[3])
    c.px(34, 9, stl[6])             # silver pin

    # 5) Pinned House Pennant Ribbon draping slightly over bottom ledge (x=27..29, y=18..24)
    c.rect(27, 18, 29, 23, red[3])
    c.vline(28, 18, 23, yel[4])
    c.px(27, 24, red[2])
    c.px(29, 24, red[2])
    c.px(28, 18, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-com-tea-table (2x2 = 32x32, Class A)
# Low oval oak coffee table holding steaming cocoa mugs, biscuit plate, and open textbook.
# ---------------------------------------------------------------------------
def make_com_tea_table() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]
    yel = R["yellow"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Oval ground contact shadow
    c.ellipse(16.2, 27.2, 12.2, 3.0, asp[0])

    # --- Lower Cabriole Legs & Oval Magazine Undershelf (y=20..29) ---
    # Oval undershelf (cx=15.5, cy=25.0, rx=9.0, ry=2.6)
    c.ellipse(15.5, 25.2, 9.2, 2.7, dkw[1])
    c.ellipse(15.5, 24.8, 8.2, 2.0, wod[3])
    # Rolled parchment scroll tucked on undershelf!
    c.hline(12, 18, 24, cre[4])
    c.px(12, 24, cre[6])
    c.px(15, 24, red[3])

    # 4 Carved Oak Cabriole Legs (left, front-left, front-right, right)
    for lx, ly0, ly1, lit in ((4, 18, 27, True), (10, 21, 29, True), (20, 21, 29, False), (26, 18, 27, False)):
        c.rect(lx, ly0, lx + 1, ly1, dkw[0])
        c.vline(lx, ly0 + 1, ly1 - 1, ced[4] if lit else wod[3])
        c.px(lx, ly1 - 1, ced[5] if lit else wod[4])

    # --- Low Oval Carved Oak Tabletop (cx=15.5, cy=14.5, rx=13.5, ry=6.8 -> 14px deep 3/4 oval!) ---
    # 2px vertical apron thickness of oval tabletop
    c.ellipse(15.5, 16.0, 13.5, 6.8, dkw[0])
    c.ellipse(15.5, 15.4, 13.0, 6.4, wod[2])
    # 3/4 oval sunlit oak top surface
    c.ellipse(15.5, 14.3, 13.2, 6.3, dkw[1])
    c.ellipse(15.5, 14.3, 12.3, 5.5, ced[4])
    # Warm horizontal oak plank grain & top-left beveled rim highlight
    for gy, gcol in ((11, flw[4]), (13, ced[3]), (15, flw[3]), (17, ced[4])):
        for gx in range(4, 28):
            if ((gx - 15.5) / 11.8) ** 2 + ((gy - 14.3) / 5.1) ** 2 <= 1.0:
                c.px(gx, gy, gcol)
    # Bright front-left carved rim gleam along front oval lip
    for gx in range(6, 25):
        for gy in range(17, 21):
            d = ((gx - 15.5) / 12.3) ** 2 + ((gy - 14.3) / 5.5) ** 2
            if 0.76 <= d <= 1.02:
                c.px(gx, gy, ced[5] if gx < 20 else ced[4])

    # --- Tabletop Props on 3/4 Oval Surface ---
    # 1) Crimson Ceramic Mug of Steaming Hot Cocoa (left, x=6..10, y=7..12)
    c.hline(7, 11, 12, wod[2])     # mug contact shadow on oak
    c.px(5, 9, red[3])             # mug handle ear on left
    c.px(5, 10, red[2])
    c.rect(6, 8, 10, 11, red[1])
    c.rect(6, 8, 9, 11, red[3])
    c.vline(6, 8, 10, red[4])
    c.hline(6, 10, 7, cre[5])      # 3/4 ceramic mug rim
    c.hline(7, 9, 8, cha[1])       # rich dark hot chocolate surface!
    c.px(8, 8, whi[6])             # floating mini marshmallow!
    # Delicate rising warm steam wisps (connected or 1px curl above mug)
    c.px(7, 6, cwh[4])
    c.px(8, 5, cwh[5])
    c.px(8, 4, whi[5])

    # 2) Cream & Cobalt Mug of Hot Cocoa (center-left, x=11..14, y=11..16)
    c.hline(12, 15, 16, wod[2])
    c.rect(11, 12, 14, 15, cre[4])
    c.vline(11, 12, 15, cre[6])
    c.hline(11, 14, 14, blu[3])    # blue painted stripe
    c.px(15, 13, cre[4])           # right handle
    c.px(15, 14, blu[2])
    c.hline(11, 14, 11, cre[6])
    c.hline(12, 13, 12, cha[1])    # cocoa inside
    c.px(12, 12, whi[6])           # marshmallow
    c.px(13, 10, cwh[4])           # steam wisp
    c.px(12, 9, cwh[5])

    # 3) Porcelain Plate of Golden Shortbread & Chocolate Biscuits (rear-right, x=15..22, y=8..12)
    c.ellipse(18.5, 10.2, 3.8, 2.0, cwh[2])
    c.ellipse(18.5, 9.8, 3.5, 1.8, whi[6])
    # Stacked biscuits
    c.rect(17, 8, 19, 10, yel[4])
    c.px(17, 8, yel[5])
    c.px(18, 9, cha[2])            # chocolate chip
    c.rect(19, 9, 21, 10, ced[5])
    c.px(20, 9, cha[3])

    # 4) Open Leather-Bound Spell Textbook with Trailing Red Ribbon (front-right, x=16..25, y=13..19)
    c.rect(16, 14, 25, 18, mpl[1])  # maroon leather cover edge
    # Left & right open cream parchment pages
    c.rect(17, 13, 20, 17, cre[6])
    c.rect(21, 13, 24, 17, cre[5])
    c.vline(20, 13, 17, cre[3])     # center book spine valley
    # Tiny ink rune lines & blue diagram on pages
    c.hline(18, 19, 14, dkw[2])
    c.hline(18, 19, 16, dkw[3])
    c.rect(22, 14, 23, 15, blu[3])
    c.px(22, 16, dkw[2])
    # Scarlet bookmark ribbon trailing over front lip of table!
    c.vline(20, 17, 21, red[3])
    c.px(20, 19, red[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-com-gramophone (2x2 = 32x32, Class A)
# Antique mahogany cabinet topped with a gleaming flared brass phonograph horn.
# ---------------------------------------------------------------------------
def make_com_gramophone() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    cha = R["cha"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(7, 26, 28, 30, asp[0])

    # --- 1) Antique Mahogany Turntable Cabinet (x=5..25, y=15..30) ---
    # 4 Carved Mahogany Bracket Feet (y=28..30)
    for fx in (6, 22):
        c.rect(fx, 28, fx + 2, 30, dkw[0])
        c.px(fx + 1, 28, cha[4])

    # Molded 3/4 Mahogany Top Turntable Deck (x=5..25, y=15..21 -> 7px deep 3/4 top plane!)
    c.rect(6, 15, 24, 28, dkw[0])
    c.rect(5, 16, 25, 21, dkw[0])
    c.rect(6, 16, 24, 20, cha[4])
    c.hline(7, 23, 16, cha[3])
    c.vline(6, 16, 20, cha[5])     # sunlit left deck bevel
    c.hline(6, 24, 20, cha[6])     # crisp front cornice gleam!

    # Spinning Vinyl Shellac Record on Emerald Felt Platter (x=8..20, y=16..19)
    c.ellipse(14.0, 17.6, 5.8, 2.1, grn[2])   # green felt mat rim
    c.ellipse(14.0, 17.5, 5.2, 1.8, kur[1])   # black 78rpm shellac disc
    # Record diagonal groove sheen + crimson/gold center label
    c.px(10, 17, kur[5])
    c.px(11, 17, kur[4])
    c.px(17, 18, kur[5])
    c.rect(13, 17, 15, 18, red[3])
    c.px(14, 17, yel[5])           # brass center spindle

    # Silver Tonearm extending from rear-right bracket to record grooves
    c.hline(17, 21, 16, stl[5])
    c.px(16, 17, stl[6])           # gleaming soundbox needle head

    # Carved Mahogany Front Body & Gothic Fretwork Speaker Grille (x=6..24, y=21..28)
    c.rect(7, 21, 23, 27, cha[3])
    c.vline(7, 21, 27, cha[4])     # sunlit left corner pilaster
    c.vline(23, 21, 27, cha[2])    # shaded right pilaster
    # Brass corner clasps & bottom molding
    c.px(7, 22, yel[4])
    c.px(23, 22, yel[3])
    c.hline(6, 24, 27, cha[4])
    # Recessed gothic speaker grille (x=9..21, y=22..26)
    c.rect(9, 22, 21, 26, dkw[0])
    for gx in (11, 13, 15, 17, 19):
        c.vline(gx, 22, 26, cha[4] if gx <= 15 else cha[3])
    c.hline(10, 20, 24, cha[3])
    c.px(15, 24, yel[4])           # tiny brass maker emblem in center

    # S-Curved Winding Crank Handle on Right Side of Cabinet (x=25..28, y=21..25)
    c.hline(25, 26, 23, stl[4])
    c.vline(26, 21, 23, stl[5])
    c.hline(26, 28, 21, cha[4])    # turned wooden crank grip
    c.px(28, 21, cha[6])

    # --- 2) Sweeping Brass Elbow & Large Flared Morning-Glory Brass Horn (x=5..24, y=1..16) ---
    # Rear brass neck bracket rising from behind turntable (x=18..22, y=10..16)
    c.rect(19, 11, 22, 16, org[1])
    c.rect(19, 10, 21, 15, yel[3])
    c.vline(19, 10, 15, yel[4])

    # Curved 3/4 outer brass cone sweeping up and left toward viewer (x=12..23, y=2..12)
    c.ellipse(17.5, 7.5, 6.0, 4.8, org[1])
    c.ellipse(17.2, 7.3, 5.2, 4.0, yel[3])
    # Ribbed sunlit top-left brass cone highlights
    for hx, hy in [(14, 3), (15, 3), (16, 3), (17, 4), (18, 4), (19, 5), (20, 6)]:
        c.px(hx, hy, yel[5])
        c.px(hx, hy + 1, yel[4])
    c.px(15, 3, cre[6])
    c.px(16, 3, cre[6])

    # Wide Flared Scalloped Brass Horn Mouth opening toward front-left (cx=12.0, cy=7.5, rx=6.8, ry=5.8)
    c.ellipse(12.0, 7.5, 6.8, 5.8, org[1])   # dark brass outer contour
    c.ellipse(12.0, 7.5, 6.0, 5.0, yel[4])   # gleaming flared brass bell rim
    # Scalloped petal notches & specular rim highlights around horn bell
    for sx, sy in [(7, 4), (9, 2), (12, 2), (15, 3), (6, 7), (7, 11)]:
        c.px(sx, sy, yel[5])
    for gx, gy in [(8, 3), (10, 2), (11, 2), (6, 5), (6, 6)]:
        c.px(gx, gy, cre[6])
    # Concentric warm golden-copper acoustic interior depth!
    c.ellipse(12.6, 7.8, 4.5, 3.8, yel[3])
    c.ellipse(13.2, 8.0, 3.3, 2.8, org[3])
    c.ellipse(13.8, 8.2, 2.1, 1.8, org[2])
    c.rect(14, 8, 15, 9, org[0])             # deep inner horn throat
    # Radial petal crease lines inside flared bell
    for rx_p, ry_p in [(8, 7), (10, 4), (10, 11), (13, 5), (13, 11)]:
        c.px(rx_p, ry_p, org[3])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-com-banner-red (2x3 = 32x48, Class A, hang=true)
# Wall-hung crimson and gold heraldic woven banner with brass mounting rod and fringe.
# ---------------------------------------------------------------------------
def make_com_banner_red() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    nav = R["navy"]
    kur = R["kuro"]
    ink = R["ink"]

    # --- 1) Wall-Mounting Rosette Brackets & Turned Brass Crossbar (x=1..30, y=2..7) ---
    # Twin wrought-iron & brass wall cleats (x=7..9 and x=22..24, y=2..5)
    for bx in (7, 22):
        c.rect(bx, 2, bx + 2, 5, kur[1])
        c.px(bx + 1, 2, kur[4])
        c.px(bx + 1, 3, yel[4])

    # Cylindrical 3/4 Brass Mounting Rod (x=4..27, y=4..6)
    c.hline(4, 27, 4, yel[5])      # sunlit top cylinder edge
    c.hline(6, 18, 4, cre[6])      # top-left brass gleam
    c.hline(4, 27, 5, yel[3])      # brass rod front
    c.hline(4, 27, 6, org[1])      # under-rod shadow

    # Ornate Fleur-de-Lis / Spherical Brass End Finials (x=1..4 and x=27..30, y=3..7)
    # Left finial
    c.rect(1, 4, 3, 6, org[1])
    c.rect(2, 3, 4, 7, org[1])
    c.rect(2, 4, 3, 6, yel[4])
    c.px(2, 4, cre[6])
    c.px(1, 5, yel[5])
    # Right finial
    c.rect(28, 4, 30, 6, org[1])
    c.rect(27, 3, 29, 7, org[1])
    c.rect(28, 4, 29, 6, yel[3])
    c.px(28, 4, yel[5])
    c.px(30, 5, yel[4])

    # Brass hanging rings / crimson loops along rod (y=6..8)
    for lx in range(6, 26, 3):
        c.px(lx, 6, yel[4])
        c.px(lx, 7, mpl[2])

    # --- 2) Heavy Woven Crimson Heraldic Tapestry Body (x=5..26, y=8..42) ---
    # Shaped shield-point bottom hem: straight sides y=8..34, stepping to center tip at y=42!
    def row_span(y: int) -> tuple[int, int]:
        if y <= 34:
            return 5, 26
        shrink = (y - 34) * 4 // 3
        return 5 + shrink, 26 - shrink

    # Subtle 1px right/under wall cast shadow so banner sits cleanly proud of a castle wall
    for y in range(8, 43):
        lx, rx = row_span(y)
        if lx <= rx:
            c.px(rx + 1, y + 1, ink[0])

    # Fill woven crimson wool cloth with vertical 3D drape folds (top-left lit!)
    for y in range(8, 43):
        lx, rx = row_span(y)
        if lx > rx:
            continue
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 8:
                c.px(x, y, mpl[0])
            else:
                # Soft vertical fabric drape waves + subtle woven weft texture
                if x in (6, 7, 11, 12, 18, 19):
                    col = red[3] if (x + y) % 2 == 0 else red[2]
                elif x in (8, 13, 20):
                    col = red[4] if y < 28 else red[3]
                elif x in (10, 16, 23, 24, 25):
                    col = mpl[1] if (x + y) % 2 == 0 else mpl[2]
                else:
                    col = red[2] if (x + y) % 3 != 0 else mpl[2]
                c.px(x, y, col)

    # Ornate Woven Gold Brocade Border following rectangular sides + pointed V-bottom!
    c.hline(7, 24, 9, yel[4])
    for y in range(9, 41):
        lx, rx = row_span(y)
        bx_l, bx_r = lx + 2, rx - 2
        if bx_l <= bx_r:
            c.px(bx_l, y, yel[4] if y % 2 == 0 else yel[5])
            c.px(bx_r, y, yel[3] if y % 2 == 0 else org[3])
    # Gold corner diamond florets at top corners
    for cx_f, cy_f in ((8, 10), (23, 10)):
        c.px(cx_f, cy_f, cre[6])
        c.px(cx_f + 1, cy_f, yel[4])
        c.px(cx_f, cy_f + 1, yel[4])

    # --- 3) Center Woven Heraldic House Crest Medallion (x=9..22, y=11..34) ---
    # Woven Gold Crown / Star Header above Shield (x=13..18, y=11..13)
    c.hline(13, 18, 13, yel[4])
    for kx in (13, 15, 16, 18):
        c.px(kx, 12, yel[5])
    c.px(15, 11, cre[6])
    c.px(16, 11, yel[5])

    # Heater-Shield Crest Frame & Quartered Field (x=9..22, y=14..30)
    for y in range(14, 31):
        if y <= 24:
            sx0, sx1 = 9, 22
        else:
            sh = y - 24
            sx0, sx1 = 9 + sh, 22 - sh
        if sx0 > sx1:
            continue
        for x in range(sx0, sx1 + 1):
            is_border = x == sx0 or x == sx1 or y == 14 or (y >= 25 and (x == sx0 + 1 or x == sx1 - 1))
            if is_border:
                c.px(x, y, yel[4] if x < 16 else org[3])
            else:
                # Quartered rich heraldic field (crimson + deep navy quarters)
                in_q_navy = (x >= 16 and y < 22) or (x < 16 and y >= 22)
                c.px(x, y, nav[1] if in_q_navy else mpl[1])
    c.hline(10, 21, 14, yel[5])

    # Bold Golden Rampant Lion Emblem inside Shield (x=11..20, y=16..28)
    lion_gold = [
        # Crowned lion head & mane (facing left)
        (14, 16), (15, 16),
        (13, 17), (14, 17), (15, 17), (16, 17),
        (12, 18), (13, 18), (15, 18), (16, 18),
        # Raised forepaws & muscular chest
        (11, 19), (12, 19), (14, 19), (15, 19), (16, 19),
        (12, 20), (14, 20), (15, 20), (16, 20),
        (11, 21), (13, 21), (14, 21), (15, 21),
        # Arched torso & S-curved tufted tail on right
        (14, 22), (15, 22), (16, 22), (19, 19), (20, 20),
        (14, 23), (15, 23), (16, 23), (19, 21), (18, 22),
        (13, 24), (15, 24), (16, 24), (17, 23),
        # Hind legs striding
        (13, 25), (14, 25), (16, 25), (17, 25),
        (13, 26), (17, 26),
        (12, 27), (13, 27), (17, 27),
    ]
    for lx_p, ly_p in lion_gold:
        c.px(lx_p, ly_p, yel[5] if lx_p <= 15 else yel[4])
    # Specular cream-gold highlights & warm amber shading on lion
    for hx_p, hy_p in [(14, 16), (13, 17), (11, 19), (14, 20), (19, 19)]:
        c.px(hx_p, hy_p, cre[6])
    for sx_p, sy_p in [(16, 18), (16, 20), (16, 23), (17, 26)]:
        c.px(sx_p, sy_p, org[3])

    # Woven Golden Motto Scroll Ribbon below Shield (x=10..21, y=32..34)
    c.hline(11, 20, 32, cre[5])
    c.hline(12, 19, 33, yel[4])
    c.px(10, 33, org[3])
    c.px(21, 33, org[3])
    for mx in (13, 15, 17, 18):
        c.px(mx, 32, mpl[2])

    # --- 4) Lush Golden Bullion Fringe & Hanging Tassels along Pointed Hem (y=35..46) ---
    for x in range(5, 27):
        # Find lowest fabric y in column x
        bot_y = 34
        for y in range(34, 43):
            lx, rx = row_span(y)
            if lx <= x <= rx:
                bot_y = y
        # 3px golden bullion fringe hanging from hem
        fringe_col = yel[4] if x % 2 == 0 else org[3]
        c.vline(x, bot_y + 1, min(46, bot_y + 3), fringe_col)
        if x % 2 == 0 and x < 20:
            c.px(x, bot_y + 1, yel[5])

    # Plump hanging golden tassels at left corner (x=5..6), right corner (x=25..26), and center point (x=15..16)
    for tx, ty0, ty1, bright in ((5, 36, 41, True), (25, 36, 41, False), (15, 42, 46, True)):
        c.rect(tx, ty0, tx + 1, ty1, yel[4] if bright else org[3])
        c.px(tx, ty0, cre[6] if bright else yel[5])
        c.px(tx + 1, ty1, ink[0])  # crisp wall shadow tip

    return c


ITEMS: list[tuple[str, int, int, str, bool, Callable[[], Canvas]]] = [
    ("wz-w01-com-fireplace", 4, 3, "Class A", False, make_com_fireplace),
    ("wz-w01-com-red-sofa", 3, 2, "Class A", False, make_com_red_sofa),
    ("wz-w01-com-grn-sofa", 3, 2, "Class A", False, make_com_grn_sofa),
    ("wz-w01-com-blu-chair", 2, 2, "Class A", False, make_com_blu_chair),
    ("wz-w01-com-ylw-chair", 2, 2, "Class A", False, make_com_ylw_chair),
    ("wz-w01-com-chess-tbl", 2, 2, "Class A", False, make_com_chess_tbl),
    ("wz-w01-com-notice-bd", 3, 2, "Class A", False, make_com_notice_bd),
    ("wz-w01-com-tea-table", 2, 2, "Class A", False, make_com_tea_table),
    ("wz-w01-com-gramophone", 2, 2, "Class A", False, make_com_gramophone),
    ("wz-w01-com-banner-red", 2, 3, "Class A", True, make_com_banner_red),
]


def verify_png_strict(
    name: str,
    png_path: Path,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> dict[str, int]:
    img = Image.open(png_path).convert("RGBA")
    assert img.size == (expected_w, expected_h), f"{name}: size {img.size} != {(expected_w, expected_h)}"
    buf = np.array(img, dtype=np.uint8)

    alphas = buf[:, :, 3]
    av = int(np.sum((alphas != 0) & (alphas != 255)))
    assert av == 0, f"{name}: av={av} non-binary alpha pixels!"

    opaque_mask = alphas == 255
    opaque = buf[opaque_mask][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    unique_rgbs = np.unique(opaque, axis=0)
    for r, g, b in unique_rgbs:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += int(np.sum((opaque[:, 0] == 0) & (opaque[:, 1] == 0) & (opaque[:, 2] == 0)))
        if rgb not in allowed_rgbs:
            pv += int(np.sum((opaque[:, 0] == r) & (opaque[:, 1] == g) & (opaque[:, 2] == b)))

    assert pure_black == 0, f"{name}: pure_black={pure_black}!"
    assert pv == 0, f"{name}: pv={pv} off-palette pixels!"
    return {
        "w": expected_w,
        "h": expected_h,
        "opaque_px": int(len(opaque)),
        "colors": int(len(unique_rgbs)),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, bool, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b06 Four House Common Rooms (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, is_hang, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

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
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w01-", "")
        tag = f"{fcls} | hang" if is_hang else fcls
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {tag}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    # Cross-check against catalog.json w01_b06 specification
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"]["w01_b06"]["items"]
    assert len(cat_items) == len(ITEMS) == 10, "Catalog item count mismatch"
    for c_item, (item_id, wt, ht, fcls, is_hang, _) in zip(cat_items, ITEMS):
        assert c_item["id"] == item_id, f"ID mismatch: {c_item['id']} vs {item_id}"
        assert (c_item["w"], c_item["h"]) == (wt, ht), f"Tile dims mismatch for {item_id}"
        assert f"Class {c_item['formClass']}" == fcls, f"formClass mismatch for {item_id}"
        assert bool(c_item.get("hang", False)) == is_hang, f"hang flag mismatch for {item_id}"

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, bool, Path]] = []

    for item_id, wt, ht, fcls, is_hang, fn in ITEMS:
        canvas = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        stats = verify_png_strict(item_id, out_path, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, is_hang, out_path))
        print(
            f"OK {out_path.name:<26} {stats['w']}x{stats['h']}px | "
            f"opaque={stats['opaque_px']:<4} colors={stats['colors']:<2} "
            f"pv={stats['pv']} av={stats['av']} pure_black={stats['pure_black']}"
        )

    assert len(generated) == 10
    png_files = sorted(p.name for p in PIECES_DIR.glob("*.png"))
    assert len(png_files) == 10, f"Expected 10 PNGs, found {len(png_files)}: {png_files}"

    build_preview_4x(generated)
    assert PREVIEW_PATH.is_file(), "preview_4x.png missing!"
    print(f"Wrote {PREVIEW_PATH} (all 10 pieces verified: pv=0, av=0, pure_black=0)")


if __name__ == "__main__":
    main()
