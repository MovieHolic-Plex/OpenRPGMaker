#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl04_b03.

World: wasteland_ruins / Wave: wl04_survival_gear_relics / Batch: wl04_b03
Title: 구문명 유물·자판기·거리 표지 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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


# ---------------------------------------------------------------------------
# 1. wl-w04-rel-arc — 32x48px (2x3, Class A)
# 전원 켜진 구문명 오락기 — Rare working pre-war arcade cabinet glowing softly amid dust.
# ---------------------------------------------------------------------------
def make_rel_arc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    kaw = R["kawara"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    aka = R["aka"]
    pnk = R["pink"]
    yel = R["yellow"]
    blu = R["blue"]
    cha = R["cha"]
    ear = R["earth"]

    # Ground contact shadow + faint cyan CRT floor spill
    c.rect(5, 44, 26, 46, ink[1])
    c.hline(6, 25, 45, ink[0])

    # Upright arcade cabinet side panels & silhouette (x=6..25, y=3..44)
    c.rect(6, 3, 25, 44, kur[0])

    # 3/4 Dusty top cabinet hood (y=4..8)
    c.rect(7, 4, 24, 8, kaw[3])
    c.hline(7, 24, 4, kaw[5])
    # Dust patch on top right
    c.rect(17, 5, 23, 7, ear[3])

    # Illuminated retro marquee banner (x=7..24, y=9..13)
    c.rect(7, 9, 24, 13, aka[6])
    c.hline(8, 23, 10, yel[5])
    # Retro pixel arcade logo glyphs inside marquee
    for lx in (9, 11, 14, 15, 18, 21, 22):
        c.px(lx, 11, pnk[3])
        c.px(lx, 12, red[3])

    # Recessed CRT monitor alcove (x=7..24, y=14..24)
    c.rect(7, 14, 24, 24, ink[0])
    # Side cabinet trim columns
    c.vline(7, 14, 24, kaw[4])
    c.vline(24, 14, 24, kaw[2])
    # Glowing curved phosphor CRT screen (x=9..22, y=15..23)
    c.rect(9, 15, 22, 23, tel[1])
    c.rect(10, 16, 21, 22, tel[3])
    c.hline(11, 19, 16, tel[4])
    c.px(10, 16, gls[6])  # CRT glass corner glare
    # Tiny glowing 8-bit space-invader / starfighter pixels on screen!
    c.hline(14, 17, 18, grn[5])
    c.px(15, 17, grn[5])
    c.px(16, 17, grn[5])
    c.px(15, 20, aka[7])  # laser shot
    c.hline(14, 16, 22, gls[5])  # player ship

    # Protruding 3/4 arcade control panel deck (x=5..26, y=24..29)
    c.rect(5, 24, 26, 29, kur[0])
    c.rect(6, 25, 25, 28, kaw[4])
    c.hline(6, 25, 25, tel[4])  # CRT glow reflecting onto control deck!
    # Player 1 & 2 joysticks + arcade buttons
    c.vline(10, 24, 26, stl[5])
    c.px(10, 23, red[4])  # red ball-top stick
    c.px(13, 26, blu[4])
    c.px(15, 26, yel[4])
    c.px(14, 27, red[4])
    c.vline(19, 24, 26, stl[4])
    c.px(19, 23, blu[4])
    c.px(22, 26, red[4])
    c.px(23, 27, grn[4])

    # Lower cabinet front with retro side stripes, coin door & wasteland rust/dust (y=30..43)
    c.rect(7, 30, 24, 43, kaw[2])
    c.vline(7, 30, 43, tel[3])
    c.vline(24, 30, 43, kaw[1])
    # Steel coin door (x=11..20, y=32..41)
    c.rect(11, 32, 20, 41, kur[0])
    c.rect(12, 33, 19, 40, kur[2])
    c.px(14, 35, red[4])  # glowing orange coin-return buttons
    c.px(17, 35, red[4])
    c.rect(14, 38, 17, 39, kur[0])  # coin return slot
    # Peeling bottom wood & rust stains
    c.rect(7, 41, 10, 43, cha[3])
    c.rect(21, 40, 24, 43, ear[2])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w04-rel-col — 32x48px (2x3, Class A)
# 녹슨 콜라 자판기 — Faded red vintage soda vending machine with cracked front glass.
# ---------------------------------------------------------------------------
def make_rel_col() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    brk = R["brick"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]
    ear = R["earth"]

    # Ground contact shadow & leveling feet
    c.rect(4, 44, 27, 46, ink[1])
    c.rect(6, 43, 9, 45, kur[0])
    c.rect(22, 43, 25, 45, kur[0])

    # Main faded crimson vending machine body (x=5..26, y=4..44)
    c.rect(5, 5, 26, 44, red[0])
    c.hline(6, 25, 4, red[0])

    # 3/4 Sun-bleached red steel top plane (y=5..11)
    c.rect(6, 5, 25, 11, brk[4])
    c.hline(6, 25, 5, red[4])
    c.rect(18, 6, 24, 9, ear[3])  # accumulated wasteland dust
    c.rect(7, 8, 11, 10, cha[3])  # rust patch on top edge
    c.hline(6, 25, 11, red[1])

    # Front cabinet shell (y=12..43)
    c.rect(6, 12, 25, 43, red[2])
    c.vline(6, 12, 43, red[3])

    # Left glass display & retro cola header window (x=7..18, y=13..33)
    c.rect(7, 13, 18, 33, kur[0])
    # Retro red-and-white wave cola marquee inside upper window (y=14..19)
    c.rect(8, 14, 17, 19, red[3])
    c.line(8, 17, 13, 15, wht[5])
    c.line(13, 15, 17, 17, wht[5])
    c.line(8, 18, 13, 16, wht[4])

    # Dark bottle/can display interior behind cracked glass (y=20..32)
    c.rect(8, 20, 17, 32, gls[0])
    # Rows of leftover pre-war soda cans on shelves
    for sy in (23, 28):
        c.hline(8, 17, sy + 2, stl[2])
        c.rect(9, sy, 10, sy + 1, red[4])
        c.rect(12, sy, 13, sy + 1, tel[4])
        c.rect(15, sy, 16, sy + 1, cha[5])
    # Jagged spiderweb glass cracks & shattered dark hole!
    c.rect(11, 24, 13, 26, ink[0])
    c.line(11, 24, 8, 20, gls[5])
    c.line(13, 24, 17, 21, cwh[4])
    c.line(12, 26, 9, 31, gls[5])
    c.line(13, 26, 16, 30, gls[4])

    # Right coin-mech & drink selection column (x=20..24, y=13..33)
    c.rect(20, 13, 24, 33, stl[1])
    c.rect(21, 14, 23, 32, stl[3])
    c.px(22, 16, kur[0])  # coin slot
    for by, bcol in ((20, red[4]), (22, wht[5]), (24, tel[4]), (26, cha[5])):
        c.px(22, by, bcol)
    c.rect(21, 29, 23, 31, kur[0])  # coin return pocket

    # Bottom recessed bottle delivery chute & heavy rust corrosion (y=35..43)
    c.rect(8, 36, 19, 41, kur[0])
    c.rect(9, 37, 18, 40, stl[2])
    c.hline(9, 18, 37, ink[0])
    # Heavy rust & grime creeping up lower corners
    c.rect(6, 39, 8, 43, cha[3])
    c.rect(20, 37, 25, 43, cha[2])
    c.rect(21, 40, 24, 42, cha[4])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w04-rel-atm — 32x48px (2x3, Class A)
# 부서진 은행 ATM 기기 — Pried-open concrete-mounted ATM terminal with dark screen.
# ---------------------------------------------------------------------------
def make_rel_atm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    cnc = R["concrete"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    cha = R["cha"]
    mid = R["midori"]

    # Ground contact shadow + 2 worthless pre-war paper bills scattered on floor
    c.rect(4, 44, 27, 46, ink[1])
    c.rect(8, 45, 11, 46, mid[4])
    c.rect(22, 44, 25, 45, mid[5])

    # Concrete kiosk surround housing (x=4..27, y=4..44)
    c.rect(4, 4, 27, 44, cnc[0])
    # 3/4 Weathered concrete top slab (y=5..10)
    c.rect(5, 5, 26, 10, cnc[4])
    c.hline(5, 26, 5, cnc[5])
    # Chipped concrete right corner exposing rusty rebar
    c.rect(23, 5, 26, 7, cnc[1])
    c.hline(24, 26, 6, cha[4])
    # Concrete side pillars
    c.rect(5, 11, 7, 43, cnc[3])
    c.rect(24, 11, 26, 43, cnc[2])

    # Faded teal bank header fascia ("ATM" pixel mark, x=8..23, y=11..15)
    c.rect(8, 11, 23, 15, tel[1])
    c.rect(9, 12, 22, 14, tel[3])
    for gx in (11, 13, 15, 18, 20):
        c.px(gx, 13, wht[5])

    # Recessed terminal bay with dead cracked screen & angled keypad (x=8..23, y=16..29)
    c.rect(8, 16, 23, 29, stl[1])
    # Dead dark monitor screen (x=9..19, y=17..24)
    c.rect(9, 17, 19, 24, asp[0])
    c.rect(10, 18, 18, 23, asp[1])
    c.line(11, 18, 16, 23, gls[3])  # cracked LCD glass
    c.px(13, 20, gls[5])
    # Card slot & function keys on right of screen
    c.rect(20, 19, 22, 20, kur[0])
    c.px(21, 18, red[3])
    # 3/4 Angled stainless PIN keypad shelf (x=8..23, y=25..29)
    c.rect(8, 25, 23, 28, stl[4])
    c.hline(8, 23, 25, stl[5])
    c.rect(11, 26, 16, 28, stl[2])  # keypad grid
    c.hline(9, 22, 29, kur[0])      # cash dispenser slot

    # Pried-open lower steel cash-vault compartment (x=8..23, y=30..43)
    c.rect(8, 30, 23, 43, ink[0])  # dark looted vault cavity
    # Bent steel vault door hanging ajar on left side (x=6..14, y=31..43)
    c.rect(6, 31, 14, 43, kur[0])
    c.rect(7, 32, 13, 42, stl[3])
    c.vline(13, 32, 42, stl[5])    # crowbar-bent door edge
    c.px(12, 36, cha[4])
    c.px(12, 37, cha[3])
    # Severed red & blue wiring + empty cassette rails inside dark cavity
    c.line(16, 31, 18, 36, red[4])
    c.line(20, 31, 19, 37, blu[4])
    c.hline(15, 22, 40, stl[2])
    c.rect(16, 42, 23, 43, cnc[2])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w04-rel-trf — 32x64px (2x4, Class A)
# 기울어진 사거리 신호등 — Bent rusted steel traffic light pole with hanging yellow casing.
# ---------------------------------------------------------------------------
def make_rel_trf() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    cnc = R["concrete"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    tel = R["teal"]
    mid = R["midori"]
    wht = R["white"]
    mos = R["moss"]

    # Cracked concrete street footing & contact shadow (x=7..21, y=54..62)
    c.ellipse(14, 60, 7.5, 2.5, ink[1])
    c.rect(8, 55, 20, 60, cnc[0])
    c.rect(9, 55, 19, 57, cnc[4])  # 3/4 concrete base top
    c.rect(9, 58, 19, 59, cnc[2])
    # Bolted steel pole flange + weeds sprouting at base
    c.rect(11, 53, 17, 56, stl[1])
    c.hline(12, 16, 53, stl[4])
    c.px(8, 59, mos[3])
    c.px(9, 60, mos[4])

    # Lower vertical rusted tubular steel pole (x=12..15, y=31..53)
    c.rect(12, 31, 15, 53, kur[0])
    c.vline(13, 31, 53, stl[4])
    c.vline(14, 31, 53, stl[2])
    for ry in (36, 44, 50):
        c.px(13, ry, cha[4])
        c.px(14, ry + 1, cha[3])

    # Pedestrian crosswalk push-button box on lower pole (x=10..13, y=41..46)
    c.rect(10, 41, 12, 46, kur[0])
    c.rect(11, 42, 12, 45, cha[5])
    c.px(11, 44, kur[1])

    # Bent upper pole leaning left-to-right above kink at y=31 (y=8..31)
    c.line(13, 31, 10, 9, kur[0])
    c.line(14, 31, 11, 9, stl[4])
    c.line(15, 31, 12, 9, cha[3])
    c.line(16, 31, 13, 9, kur[0])

    # Crooked green street-name sign blade bolted near bend (x=13..27, y=28..33)
    c.line(14, 29, 26, 31, mid[0])
    c.line(14, 30, 26, 32, mid[3])
    c.line(14, 31, 26, 33, mid[0])
    for sx in (16, 18, 20, 23, 24):
        c.px(sx, 30 + (sx - 14) // 6, wht[5])

    # Cantilevered mast arm extending right from pole top (x=10..24, y=7..12)
    c.line(10, 9, 24, 11, kur[0])
    c.line(10, 8, 24, 10, stl[4])
    c.line(12, 13, 20, 10, stl[2])  # diagonal truss brace

    # Hanging tilted 3-lens yellow traffic signal housing (x=18..26, y=12..30)
    c.vline(22, 11, 13, stl[2])  # single remaining hanger bracket (tilted!)
    # Loose black power cable dangling in loop
    c.line(15, 10, 17, 15, kur[1])
    c.line(17, 15, 19, 14, kur[1])

    # Yellow signal box with 3/4 top hood (x=18..26, y=13..28)
    c.rect(18, 13, 26, 28, cha[1])
    c.rect(19, 13, 25, 14, cha[6])  # 3/4 yellow top plane
    c.rect(19, 15, 25, 27, cha[5])
    c.vline(19, 15, 27, yel[4])
    # Three hooded dark signal visors & dead/cracked lenses:
    # 1) Red top lens (dead/cracked)
    c.rect(20, 16, 24, 18, kur[0])
    c.rect(21, 17, 23, 18, red[1])
    c.px(21, 17, red[3])
    # 2) Amber middle lens (dimmed)
    c.rect(20, 20, 24, 22, kur[0])
    c.rect(21, 21, 23, 22, cha[3])
    # 3) Shattered hollow green bottom lens
    c.rect(20, 24, 24, 26, kur[0])
    c.px(21, 25, tel[2])
    c.px(23, 26, cha[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w04-rel-mal — 32x32px (2x2, Class C)
# 녹슨 구형 우체통 — Weathered blue-and-rust street mailbox leaning on its base.
# ---------------------------------------------------------------------------
def make_rel_mal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    cnc = R["concrete"]
    blu = R["blue"]
    nvy = R["navy"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    red = R["red"]
    yel = R["yellow"]
    soi = R["soil"]

    # Cracked concrete sidewalk pad & contact shadow (y=25..30)
    c.rect(4, 27, 27, 30, ink[1])
    c.rect(5, 26, 26, 29, cnc[1])
    c.hline(6, 25, 26, cnc[3])

    # Four short rusted angle-iron mailbox legs (y=24..28)
    for lx in (8, 22):
        c.rect(lx, 24, lx + 2, 28, nvy[0])
        c.vline(lx + 1, 24, 27, cha[3])

    # Slightly leaning curved-top postal collection box (top shifted +1px right for lean!)
    # Lower rectangular body (x=7..24, y=12..25)
    c.rect(7, 12, 24, 25, nvy[0])
    c.rect(8, 13, 23, 24, blu[2])
    c.vline(8, 13, 24, blu[3])
    c.vline(9, 13, 24, blu[3])

    # Domed 3/4 barrel-vault top (x=8..25, y=3..12 — +1px lean to right!)
    c.rect(8, 6, 25, 12, nvy[0])
    c.rect(9, 4, 24, 6, nvy[0])
    c.hline(11, 22, 3, nvy[0])
    c.hline(11, 22, 4, blu[4])
    c.rect(10, 5, 23, 7, blu[3])
    c.rect(9, 7, 24, 11, blu[2])
    c.hline(10, 18, 5, blu[5])  # top-left sunlit highlight
    # Orange-brown oxidation rust patches across dome
    c.rect(18, 5, 22, 8, cha[3])
    c.px(20, 6, cha[4])
    c.rect(10, 8, 12, 10, cha[2])

    # Protruding pull-down mail chute snorkel hood (x=9..23, y=10..15)
    c.rect(9, 10, 23, 15, nvy[0])
    c.hline(10, 22, 11, blu[4])
    c.rect(10, 12, 22, 14, ink[0])  # jammed ajar mail slot
    c.hline(14, 18, 12, stl[5])     # chrome pull handle
    # Corner of yellowed pre-war letter jammed in slot!
    c.rect(11, 13, 14, 14, yel[4])

    # Faded white/red postal eagle stripe + bottom collection door & rust (y=17..24)
    c.hline(8, 23, 17, wht[4])
    c.hline(8, 17, 18, red[3])
    c.frame(10, 20, 21, 24, nvy[1])
    # Heavy rust & mud splash along lower skirt
    c.rect(8, 22, 12, 24, cha[3])
    c.rect(18, 21, 23, 24, cha[2])
    c.px(20, 23, soi[2])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w04-rel-hyd — 16x32px (1x2, Class C)
# 부서진 빨간 소화전 — Chipped rusted cast-iron fire hydrant with cracked nozzle cap.
# ---------------------------------------------------------------------------
def make_rel_hyd() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    red = R["red"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]

    # Ground contact shadow & wide bolted base flange (x=2..13, y=25..30)
    c.ellipse(7.5, 28.5, 6.0, 2.0, ink[1])
    c.rect(3, 25, 12, 29, red[0])
    c.hline(4, 11, 26, red[3])
    c.hline(4, 11, 27, cha[3])
    c.px(4, 26, stl[4])  # flange anchor bolts
    c.px(11, 26, stl[3])

    # Fluted cast-iron hydrant barrel (x=4..11, y=12..25)
    c.rect(4, 12, 11, 25, red[0])
    for hy in range(13, 25):
        c.px(5, hy, red[4])
        c.px(6, hy, red[3])
        c.px(7, hy, red[2])
        c.px(8, hy, red[3])
        c.px(9, hy, red[2])
        c.px(10, hy, red[1])

    # Left & right side hose nozzles (x=1..3 and x=12..14, y=14..18)
    c.rect(1, 14, 3, 18, kur[0])
    c.rect(2, 15, 3, 17, stl[3])
    c.px(2, 15, stl[5])
    c.rect(12, 14, 14, 18, kur[0])
    c.rect(12, 15, 13, 17, cha[3])
    # Dangling broken cap chain on right side
    c.px(13, 19, stl[3])
    c.px(12, 20, stl[2])

    # Cracked/missing front pumper nozzle exposing dark iron bore (x=5..10, y=15..20)
    c.rect(5, 15, 10, 20, kur[0])
    c.frame(6, 16, 9, 19, stl[4])
    c.rect(7, 17, 8, 18, ink[0])  # open dark nozzle bore
    # Faint rusty water trickle below open bore
    c.px(7, 21, gls[3])
    c.px(7, 22, cha[4])
    c.px(8, 23, cha[3])

    # Domed 3/4 bonnet top & pentagonal operating nut (x=3..12, y=6..12)
    c.rect(3, 10, 12, 12, red[0])
    c.hline(4, 11, 11, red[4])
    c.rect(4, 8, 11, 10, red[0])
    c.rect(5, 8, 10, 10, red[3])
    c.hline(5, 9, 8, red[5])
    c.px(9, 9, cha[4])  # chipped paint rust spot
    # Top operating nut (x=6..9, y=5..7)
    c.rect(6, 5, 9, 7, stl[0])
    c.hline(7, 8, 6, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w04-rel-nws — 32x32px (2x2, Class C)
# 파손된 신문 판매함 — Row of two rusted street newspaper dispenser boxes.
# ---------------------------------------------------------------------------
def make_rel_nws() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    tel = R["teal"]
    blu = R["blue"]
    gls = R["glass"]
    kin = R["kinari"]

    # Ground contact shadow
    c.rect(2, 28, 29, 30, ink[1])
    c.hline(3, 28, 29, ink[0])

    # --- Left Dispenser Box (x=2..15, faded amber-yellow metal on pedestal) ---
    # Pedestal stand & base plate (y=23..29)
    c.rect(3, 27, 14, 29, kur[0])
    c.hline(4, 13, 27, cha[4])
    c.rect(7, 22, 10, 27, kur[0])
    c.vline(8, 23, 26, cha[4])

    # Upper box body (x=2..15, y=6..23)
    c.rect(2, 6, 15, 23, cha[1])
    # 3/4 Flat metal top plane (y=7..10) + raised coin mechanism at top-right (x=11..14, y=3..8)
    c.rect(3, 7, 14, 10, aka[5])
    c.hline(3, 14, 7, aka[6])
    c.rect(11, 3, 14, 8, stl[0])
    c.rect(12, 4, 13, 7, stl[4])
    c.px(12, 4, stl[6])

    # Front door with cracked glass showing pre-war newspaper headline (y=11..22)
    c.rect(3, 11, 14, 22, cha[5])
    c.hline(5, 11, 11, stl[5])  # pull bar handle
    c.rect(4, 13, 13, 20, kur[0])
    c.rect(5, 14, 12, 19, yel[4])  # yellowed front-page paper
    c.hline(6, 11, 15, ink[1])     # bold headline bar
    c.rect(6, 17, 8, 18, cha[3])   # photo box
    c.line(5, 14, 9, 18, gls[5])   # diagonal glass crack

    # --- Right Dispenser Box (x=16..29, rusted blue-teal box with smashed open door) ---
    # Pedestal stand & base plate (y=23..29)
    c.rect(17, 27, 28, 29, kur[0])
    c.hline(18, 27, 27, tel[2])
    c.rect(21, 22, 24, 27, kur[0])
    c.vline(22, 23, 26, cha[3])

    # Upper box body (x=16..29, y=7..23)
    c.rect(16, 7, 29, 23, blu[0])
    c.rect(17, 8, 28, 11, tel[3])
    c.hline(17, 23, 8, tel[4])
    c.rect(23, 9, 27, 10, cha[3])  # rust patch on top
    # Coin mechanism turret (x=25..28, y=4..9)
    c.rect(25, 4, 28, 9, stl[0])
    c.rect(26, 5, 27, 8, stl[3])

    # Smashed open front compartment + spilling crumpled newspaper sheet!
    c.rect(17, 12, 28, 22, tel[2])
    c.rect(18, 13, 27, 21, ink[0])  # dark looted interior
    c.hline(19, 26, 17, stl[2])     # inner wire shelf
    # Crumpled torn paper spilling over bottom lip (x=19..25, y=19..24)
    c.rect(19, 19, 24, 23, kin[3])
    c.rect(20, 20, 23, 22, kin[4])
    c.px(21, 21, ink[2])
    # Rust streaks on right casing
    c.rect(26, 18, 28, 22, cha[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w04-rel-blb — 64x48px (4x3, Class A)
# 찢어진 대형 광고판 틀 — Rusted steel billboard frame with peeling faded retro poster.
# ---------------------------------------------------------------------------
def make_rel_blb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    cnc = R["concrete"]
    cha = R["cha"]
    crm = R["cream"]
    tel = R["teal"]
    red = R["red"]
    aka = R["aka"]
    nvy = R["navy"]
    yel = R["yellow"]

    # Ground contact shadows around twin concrete pier footings (leave open space between piers!)
    c.ellipse(14, 44, 6.5, 2.2, ink[1])
    c.ellipse(49, 44, 6.5, 2.2, ink[1])

    # Twin concrete pier footings & heavy rusted I-beam legs (y=31..45)
    for px_c in (12, 47):
        c.rect(px_c - 2, 40, px_c + 6, 45, cnc[0])
        c.rect(px_c - 1, 40, px_c + 5, 42, cnc[4])  # 3/4 concrete pier cap
        c.rect(px_c - 1, 43, px_c + 5, 44, cnc[2])
        # Steel I-beam column (y=31..41)
        c.rect(px_c, 31, px_c + 4, 41, kur[0])
        c.vline(px_c + 1, 31, 40, stl[4])
        c.vline(px_c + 2, 31, 40, cha[3])
        c.vline(px_c + 3, 31, 40, stl[1])

    # Diagonal steel cross-brace cables behind piers (y=32..40)
    c.line(16, 33, 47, 39, stl[1])
    c.line(47, 33, 16, 39, stl[1])

    # Main 3/4 Billboard Steel Frame (x=3..60, y=4..31)
    c.rect(3, 4, 60, 31, kur[0])
    # 3/4 Top steel girder plane (y=5..7)
    c.rect(4, 5, 59, 7, stl[4])
    c.hline(4, 59, 5, stl[5])
    c.rect(39, 5, 48, 7, cha[3])  # rusted top flange section
    # Outer rusted steel border molding
    c.frame(4, 8, 59, 29, cha[3])
    c.vline(4, 8, 29, stl[3])

    # Interior backing: rusted horizontal steel slats & open dark gaps (visible on torn right side!)
    c.rect(5, 9, 58, 28, ink[0])
    for sy in range(10, 28, 3):
        c.hline(5, 58, sy, stl[2])
        c.hline(5, 58, sy + 1, cha[2])

    # Faded Pre-War Retro Poster covering left & center (x=5..46, y=9..28), torn & peeling on right!
    for py in range(9, 29):
        # Jagged diagonal tear boundary around x=41..48
        tear_x = 47 - ((py - 9) // 2) + (py % 3)
        for px_i in range(5, min(58, tear_x)):
            # Faded retro teal sky on upper half, warm cream horizon on lower half
            col = tel[4] if py < 19 else crm[4]
            if (px_i + py) % 9 == 0:
                col = tel[3] if py < 19 else yel[3]
            c.px(px_i, py, col)

    # Retro red-orange sunburst & bottle/emblem graphic on left side of poster (x=9..21, y=11..25)
    c.ellipse(15, 18, 5.5, 5.5, aka[6])
    c.ellipse(15, 18, 3.8, 3.8, red[3])
    # Vintage soda bottle silhouette inside emblem
    c.rect(14, 15, 16, 22, crm[5])
    c.px(15, 13, crm[5])
    c.px(15, 14, crm[5])

    # Bold faded retro headline & sub-tagline bars in center (x=23..41, y=12..24)
    for gx in (24, 25, 27, 28, 30, 31, 33, 35, 36, 38, 39):
        c.vline(gx, 12, 16, nvy[2])
    c.hline(24, 37, 19, red[3])
    c.hline(24, 35, 20, red[4])
    c.hline(24, 33, 23, nvy[3])

    # Peeling curled triangular poster flap hanging down at tear edge (x=38..45, y=18..26)
    c.line(43, 16, 39, 24, crm[2])
    c.line(44, 17, 40, 25, crm[4])
    c.line(45, 18, 41, 25, crm[5])
    c.line(44, 19, 42, 26, ink[1])  # shadow cast by peeling flap

    # Protruding 3/4 front maintenance catwalk grate & handrail (x=4..59, y=29..33)
    c.rect(4, 30, 59, 33, kur[0])
    c.hline(5, 58, 30, stl[4])  # 3/4 catwalk plank grate
    for gx in range(6, 58, 3):
        c.px(gx, 31, stl[3])
        c.px(gx + 1, 31, cha[3])
    # Low front safety rail posts
    c.hline(5, 58, 28, stl[3])
    for rx in (6, 20, 34, 48, 57):
        c.vline(rx, 28, 31, stl[2])

    # Two overhanging gooseneck floodlight hoods at very top (y=1..5)
    for lx in (17, 45):
        c.vline(lx, 2, 4, stl[3])
        c.rect(lx - 1, 1, lx + 2, 2, stl[5])
        c.px(lx, 3, kur[1])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w04-rel-clk — 32x64px (2x4, Class A)
# 멈춘 광장 시계탑 기둥 — Corroded ornamental street clock post frozen at 11:55.
# ---------------------------------------------------------------------------
def make_rel_clk() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    mos = R["moss"]
    cha = R["cha"]
    crm = R["cream"]
    yel = R["yellow"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(15.5, 60.5, 9.5, 2.5, ink[1])
    c.ellipse(15.5, 61.0, 7.5, 1.8, ink[0])

    # Ornate stepped cast-iron pedestal plinth with verdigris patina (x=8..23, y=47..61)
    c.rect(8, 57, 23, 61, kur[0])
    c.rect(9, 57, 22, 58, mos[3])  # bottom step 3/4 ledge
    c.rect(9, 59, 22, 60, ibu[2])

    c.rect(9, 48, 22, 57, kur[0])
    c.hline(10, 21, 48, mos[4])    # plinth 3/4 cap molding
    c.rect(10, 49, 21, 56, ibu[2])
    # Recessed bronze/verdigris relief panel on plinth front
    c.frame(11, 50, 20, 55, mos[2])
    c.rect(12, 51, 19, 54, cha[3])
    c.px(13, 52, mos[4])

    # Fluted Victorian cast-iron post column (x=12..19, y=25..48)
    c.rect(12, 25, 19, 48, kur[0])
    for cy in range(26, 48):
        c.px(13, cy, mos[3])
        c.px(14, cy, ibu[4])
        c.px(15, cy, ibu[2])
        c.px(16, cy, mos[2])
        c.px(17, cy, ibu[1])
        c.px(18, cy, cha[2] if cy % 5 == 0 else kur[1])
    # Decorative cast-iron collar rings along post
    for ry in (27, 37, 46):
        c.rect(11, ry, 20, ry + 1, kur[0])
        c.hline(12, 19, ry, mos[4])

    # Ornamental iron scrollwork brackets beneath clock drum (y=22..26)
    c.rect(9, 23, 11, 25, mos[2])
    c.px(9, 23, mos[4])
    c.rect(20, 23, 22, 25, ibu[2])
    c.px(21, 24, cha[3])

    # Top finial spire above clock drum (x=14..17, y=1..6)
    c.vline(15, 1, 5, kur[0])
    c.vline(16, 1, 5, mos[3])
    c.rect(14, 4, 17, 6, cha[4])
    c.px(15, 2, cha[6])

    # Circular 3/4 Drum Clock Housing (cx=15.5, cy=15.0, rx=9.5, ry=9.5)
    # Rear/top 3/4 drum depth band shifted 2px up to show thick bronze drum roof!
    c.ellipse(15.5, 13.5, 9.6, 8.8, kur[0])
    c.ellipse(15.5, 13.5, 8.6, 7.8, mos[3])
    c.ellipse(14.5, 12.5, 7.5, 6.8, mos[4])
    # Main front clock bezel ring
    c.ellipse(15.5, 15.5, 9.5, 9.2, kur[0])
    c.ellipse(15.5, 15.5, 8.5, 8.2, cha[4])
    c.ellipse(15.0, 15.0, 8.0, 7.7, ibu[3])

    # Weathered cream clock dial face (cx=15.5, cy=15.5, r=6.8)
    c.ellipse(15.5, 15.5, 6.8, 6.6, crm[4])
    c.ellipse(14.8, 14.8, 5.5, 5.3, crm[5])
    # Rust & water stain on lower-right dial edge + cracked glass glint
    c.rect(18, 18, 20, 20, yel[2])
    c.line(11, 12, 13, 10, gls[5])

    # Cardinal hour ticks (12, 3, 6, 9) in dark ink
    c.px(15, 10, ink[1])
    c.px(16, 10, ink[1])  # 12 o'clock
    c.px(21, 15, ink[1])  # 3 o'clock
    c.px(15, 21, ink[1])  # 6 o'clock
    c.px(10, 15, ink[1])  # 9 o'clock

    # Frozen clock hands at 11:55!
    # Center pin at (15, 15): hour hand straight up toward 12, minute hand angled up-left to 11!
    c.vline(16, 12, 15, ink[0])          # short hour hand near 12
    c.line(15, 15, 12, 11, ink[0])       # longer minute hand pointing to 11 (55 min)
    c.px(15, 15, cha[5])                 # brass center arbor cap

    return c


# ---------------------------------------------------------------------------
# 10. wl-w04-rel-man — 32x32px (2x2, Class D, decal=true)
# 녹슨 거리 맨홀 뚜껑 — Flat embossed rusted cast-iron manhole cover decal.
# ---------------------------------------------------------------------------
def make_rel_man() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    asp = R["asphalt"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    cha = R["cha"]
    soi = R["soil"]

    # Flat slightly foreshortened 3/4 circular cast-iron collar & manhole lid (cx=15.5, cy=15.5)
    c.ellipse(15.5, 15.5, 13.5, 12.2, asp[0])
    c.ellipse(15.5, 15.5, 12.6, 11.3, pav[1])
    c.ellipse(15.0, 15.0, 12.0, 10.8, pav[2])

    # Dark recessed gap seam between outer street collar and inner removable lid
    c.ellipse(15.5, 15.5, 10.8, 9.6, asp[0])
    c.ellipse(15.5, 15.5, 9.9, 8.8, ibu[2])

    # Embossed waffle-stud tread across lid + muted oxidized rust patches
    for y in range(7, 25):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.4
            dy = (y - 15.5) / 8.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if 0.42 <= r2 <= 0.54:
                    # Inner concentric rib ring
                    c.px(x, y, ibu[3] if (x + y) < 31 else asp[1])
                elif (x % 2 == 0) and (y % 2 == 0):
                    # Cast-iron embossed grip studs
                    c.px(x, y, ibu[3] if x < 17 else ibu[1])
                else:
                    c.px(x, y, asp[2])
                # Warm muted rust patches on lower-right & upper-left quadrant
                if ((x - 19) ** 2 + (y - 18) ** 2 <= 11) or ((x - 11) ** 2 + (y - 12) ** 2 <= 6):
                    c.px(x, y, cha[3] if (x + y) % 2 == 0 else soi[2])

    # Central municipal stamp disk & 4 dark vent/pick holes
    c.ellipse(15.5, 15.5, 3.2, 2.8, asp[1])
    c.ellipse(15.5, 15.5, 2.2, 1.9, cha[3])
    c.hline(14, 17, 15, ibu[3])
    for hx, hy in ((8, 15), (23, 15), (15, 9), (16, 22)):
        c.px(hx, hy, ink[0])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w04-rel-arc", 2, 3, "Class A", make_rel_arc),
    ("wl-w04-rel-col", 2, 3, "Class A", make_rel_col),
    ("wl-w04-rel-atm", 2, 3, "Class A", make_rel_atm),
    ("wl-w04-rel-trf", 2, 4, "Class A", make_rel_trf),
    ("wl-w04-rel-mal", 2, 2, "Class C", make_rel_mal),
    ("wl-w04-rel-hyd", 1, 2, "Class C", make_rel_hyd),
    ("wl-w04-rel-nws", 2, 2, "Class C", make_rel_nws),
    ("wl-w04-rel-blb", 4, 3, "Class A", make_rel_blb),
    ("wl-w04-rel-clk", 2, 4, "Class A", make_rel_clk),
    ("wl-w04-rel-man", 2, 2, "Class D (decal)", make_rel_man),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl04_survival_gear_relics - Batch wl04_b03 Pre-War Relics & Street Props (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
