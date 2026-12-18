#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b10.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b10
Title: 황궁·관아·포쾌청·형틀 (10)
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
# 1. mu-w01-gov-desk — 64x32px (4x2, Class A)
# 관아 대청 사또·지현 심문 재판상 — Red-draped magistrate's bench topped with
# bamboo tally tokens, gavel block, and ink.
# ---------------------------------------------------------------------------
def make_gov_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    ink = R["ink"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    tea = R["teal"]

    # Ground contact shadow beneath wide ceremonial magistrate bench
    c.rect(4, 28, 59, 29, kur[0])
    c.hline(7, 56, 30, kur[1])

    # --- Heavy Carved Rosewood & Crimson Side Legs (left x=3..9, right x=54..60, y=14..29) ---
    for lx, is_left in ((3, True), (54, False)):
        c.rect(lx, 14, lx + 6, 29, dwd[0])
        # Stepped bottom plinth foot (y=26..28)
        c.rect(lx, 26, lx + 6, 28, dwd[0])
        c.hline(lx + 1, lx + 5, 26, aka[4] if is_left else brk[3])
        c.hline(lx + 1, lx + 5, 27, brk[2])
        c.px(lx + 1, 28, org[4])
        c.px(lx + 5, 28, org[3])
        # Vertical carved leg pillar + side cloud-scroll spandrel
        c.rect(lx + 1, 15, lx + 5, 25, brk[2] if is_left else brk[1])
        c.vline(lx + 1, 15, 25, aka[4] if is_left else brk[3])
        c.vline(lx + 2, 15, 25, brk[3] if is_left else brk[2])
        # Gilded cloud fret accent on leg knee
        c.px(lx + 2, 17, org[4])
        c.px(lx + 3, 17, org[5])
        c.px(lx + 2, 18, org[3])

    # Recessed dark under-desk kneehole shadow flanking the central cloth apron
    c.rect(9, 16, 54, 27, dwd[0])
    c.hline(9, 54, 27, kur[0])

    # --- 3/4 Top Desktop Surface (x=2..61, y=6..15) ---
    c.rect(2, 6, 61, 15, dwd[0])
    c.px(2, 6, None)
    c.px(61, 6, None)
    # Polished crimson-lacquered hardwood desktop plane (y=7..13)
    for y in range(7, 14):
        tone = brk[4] if y <= 8 else (brk[3] if y <= 11 else brk[2])
        c.hline(3, 60, y, tone)
    # Top-left directional specular edge highlight along lacquered rim
    c.hline(3, 59, 7, aka[5])
    c.vline(3, 7, 13, aka[5])
    # Front vertical edge thickness of tabletop (y=14..15) + brass corner mounts
    c.hline(3, 60, 14, brk[2])
    c.hline(3, 60, 15, dwd[1])
    for cx_b in (3, 4, 59, 60):
        c.px(cx_b, 14, org[4])
        c.px(cx_b, 7, org[5] if cx_b < 10 else org[4])

    # --- Draped Crimson Magistrate Tablecloth (桌圍: Desktop Runner -> Front Apron, x=9..54) ---
    # Top plane of scarlet cloth runner across desktop (x=10..53, y=7..14)
    c.rect(10, 7, 53, 14, red[2])
    c.hline(10, 53, 7, red[3])
    c.vline(10, 7, 14, org[4])   # golden brocade left ribbon border on top
    c.vline(53, 7, 14, org[3])   # golden brocade right ribbon border on top
    c.hline(11, 52, 14, red[4])  # bright cloth fold crest rolling over front desk edge!

    # Vertical front hanging crimson cloth apron (x=10..53, y=15..27)
    c.rect(10, 15, 53, 26, mpl[0])
    for y in range(15, 26):
        base = red[2] if y < 18 else (mpl[3] if y < 22 else mpl[2])
        c.hline(11, 52, y, base)
    # Pleated vertical cloth folds on left and right sides of the drape
    for fx in (13, 17, 46, 50):
        c.vline(fx, 15, 25, mpl[1])
        c.vline(fx + 1, 15, 24, red[3] if fx < 30 else mpl[3])

    # Golden-amber brocade perimeter border & corner fretwork on front cloth (x=11..52, y=15..25)
    c.vline(11, 15, 25, org[5])
    c.vline(12, 15, 25, org[3])
    c.vline(51, 15, 25, org[3])
    c.vline(52, 15, 25, org[4])
    c.hline(11, 52, 25, org[4])
    c.hline(12, 51, 24, org[2])
    # Golden hanging fringe tassels along bottom hem (y=26..27)
    for tx in range(11, 53):
        c.px(tx, 26, org[5] if tx % 2 == 0 else org[3])
        if tx % 2 == 0:
            c.px(tx, 27, org[3])

    # Central Embroidered Mandarin Badge (해태·파도 금수 흉배, x=25..38, y=16..23)
    c.rect(25, 16, 38, 23, mpl[1])
    c.frame(25, 16, 38, 23, org[4])
    c.px(25, 16, org[5])
    c.px(38, 16, org[5])
    # Teal/jade sea waves at base of badge (y=21..22)
    for wx in range(27, 37):
        c.px(wx, 22, tea[4] if wx % 2 == 0 else tea[2])
        if wx % 3 == 1:
            c.px(wx, 21, whi[5])
    # Fierce golden-white Xiezhi (해태) beast & auspicious sun motif inside badge
    c.px(28, 18, red[4])             # auspicious red sun pearl on left
    c.rect(30, 18, 34, 20, org[5])   # golden Xiezhi body
    c.px(30, 17, whi[6])             # single horn of justice!
    c.px(31, 17, org[5])
    c.px(34, 18, cha[7])             # curled golden mane/tail
    c.px(35, 19, org[4])
    c.px(31, 20, cha[6])
    c.px(33, 20, cha[6])

    # --- Desktop Magistrate Instruments (3/4 arranged back-to-front) ---

    # 1) Bamboo Judgment Tally Cylinder (화첨통/첨통, x=12..18, y=1..12)
    # Cast shadow on cloth
    c.hline(13, 19, 12, mpl[0])
    # Fanning bamboo judgment tallies (화첨 — red-tipped punishment & white-tipped summons sticks)
    tallies = [
        (12, 3, red[3]), (13, 2, red[4]), (14, 1, red[4]),
        (15, 2, whi[6]), (16, 1, red[3]), (17, 2, whi[5]), (18, 3, red[3]),
    ]
    for tx, ty_top, tip_col in tallies:
        c.vline(tx, ty_top + 2, 6, cha[7] if tx <= 15 else cha[5])
        c.px(tx, ty_top, tip_col)
        c.px(tx, ty_top + 1, tip_col)
    # Cylindrical carved crimson-and-rosewood tally holder pot (x=12..18, y=6..12)
    c.rect(12, 6, 18, 12, dwd[0])
    c.hline(13, 17, 6, cha[6])       # 3/4 rim opening
    for py in range(7, 12):
        c.px(13, py, aka[5])
        c.px(14, py, brk[4])
        c.px(15, py, brk[3])
        c.px(16, py, brk[2])
        c.px(17, py, dwd[2])
    c.hline(13, 17, 9, org[4])       # brass band around tally cylinder
    c.px(13, 9, org[5])

    # 2) Magistrate's Rosewood Gavel Block (경당목 / 驚堂木, x=21..27, y=9..12)
    c.hline(22, 28, 13, mpl[0])      # crisp contact shadow
    c.rect(21, 9, 27, 12, dwd[0])
    c.hline(22, 26, 9, cha[5])       # polished 3/4 top bevel
    c.hline(22, 26, 10, wod[3])      # dense hardwood top plane
    c.hline(22, 26, 11, dwd[2])      # front striking block face
    c.px(22, 9, org[5])              # brass corner inlay
    c.px(26, 9, org[4])

    # 3) Open Case Register / Confession Scroll (심문 조서, x=30..42, y=7..13)
    c.hline(31, 43, 13, mpl[0])
    c.rect(30, 7, 42, 12, kin[1])
    c.rect(31, 8, 41, 11, crm[6])
    c.vline(36, 8, 11, kin[3])       # center ledger fold crease
    c.vline(31, 8, 11, whi[6])       # rolled paper left scroll margin
    # Fine inked confession columns + bright vermilion magistrate seal
    for ix in (33, 35, 38, 40):
        c.px(ix, 9, ink[1])
        c.px(ix, 10, ink[2])
    c.rect(32, 10, 33, 11, red[3])   # stamped square red yamen seal!
    # Brass scroll paperweight bar at top
    c.hline(37, 40, 8, org[5])

    # 4) Carved Slate Inkstone, Brush Rest & Vermilion Seal-Paste Dish (x=44..56, y=5..13)
    # Three-peak wooden brush rest + calligraphy brush at back (x=45..51, y=5..8)
    c.hline(46, 50, 7, dwd[1])
    c.px(48, 6, cha[4])
    c.line(45, 6, 52, 6, cha[6])     # bamboo brush handle resting horizontally
    c.px(53, 6, whi[6])              # goat-hair brush tuft
    c.px(54, 6, ink[0])              # ink-dipped brush tip
    # Dark blue-grey slate inkstone (벼루, x=44..50, y=9..12)
    c.rect(44, 9, 50, 12, kur[0])
    c.rect(45, 9, 49, 11, ibu[3])
    c.hline(45, 49, 9, ibu[5])
    c.rect(46, 10, 48, 11, ink[0])   # glossy wet black-blue ink pool
    c.px(46, 10, kaw[6])             # wet ink specular glint
    # Round porcelain/lacquer vermilion seal-paste dish (인주함, x=52..55, y=10..12)
    c.rect(52, 10, 55, 12, dwd[0])
    c.rect(53, 10, 54, 11, red[3])
    c.px(53, 10, red[4])
    c.px(52, 11, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-gov-scr — 64x48px (4x3, Class A)
# 관아 배후 '명경고현' 해태·일월 병풍 — Imposing crimson-framed painted
# sunrise-and-crane magistrate screen.
# ---------------------------------------------------------------------------
def make_gov_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    fol = R["foliage"]
    kaw = R["kawara"]
    kur = R["kuro"]

    # Ground contact shadow under wide triptych screen shoe-feet
    c.rect(3, 44, 60, 45, kur[0])
    c.hline(6, 57, 46, kur[1])

    # --- Carved Crimson Shoe-Feet & Stabilizer Pedestals (left x=4..13, center x=28..35, right x=50..59) ---
    for sx, sw in ((4, 9), (15, 5), (43, 5), (50, 9)):
        c.rect(sx, 40, sx + sw, 45, dwd[0])
        c.hline(sx + 1, sx + sw - 1, 41, aka[4])
        c.rect(sx + 1, 42, sx + sw - 1, 44, brk[2])
        c.px(sx + 1, 42, org[4])
        c.px(sx + sw - 1, 42, org[3])

    # --- Side Wing Panels (Left x=4..16, Right x=47..59, y=9..41) ---
    for wx0, wx1, is_left in ((4, 16, True), (47, 59, False)):
        c.rect(wx0, 9, wx1, 41, dwd[0])
        # 3/4 Top crimson lacquer frame rail (y=9..10)
        c.hline(wx0 + 1, wx1 - 1, 9, aka[5] if is_left else aka[4])
        c.hline(wx0 + 1, wx1 - 1, 10, brk[3])
        # Vertical crimson lacquer stiles & lower carved dado apron (y=36..40)
        c.rect(wx0 + 1, 11, wx1 - 1, 40, brk[2])
        c.vline(wx0 + 1, 11, 40, aka[4] if is_left else brk[3])
        c.rect(wx0 + 2, 36, wx1 - 2, 39, mpl[1])
        c.hline(wx0 + 3, wx1 - 3, 37, org[4])  # gilt fret strip on dado
        c.hline(wx0 + 3, wx1 - 3, 38, org[3])
        # Brass corner brackets
        for cy_b in (10, 35):
            c.px(wx0 + 1, cy_b, org[5])
            c.px(wx1 - 1, cy_b, org[4])
        # Inner silk painting field (x=wx0+2..wx1-2, y=12..34)
        c.rect(wx0 + 2, 11, wx1 - 2, 35, org[3])  # inner gold brocade mat border
        c.rect(wx0 + 3, 12, wx1 - 3, 34, crm[5] if is_left else kin[4])

    # Left wing mural: Silver Moon (일월의 월), auspicious cloud & ancient pine over jade sea waves
    c.ellipse(10.0, 15.5, 2.2, 2.2, whi[6])
    c.px(11, 15, crm[5])  # crescent cut
    c.px(12, 15, crm[5])
    c.hline(8, 12, 18, cwh[4])
    # Pine bough jutting from left frame (y=20..26)
    c.line(7, 24, 11, 21, dwd[2])
    c.rect(9, 20, 13, 22, fol[3])
    c.hline(10, 12, 20, fol[5])
    c.rect(7, 22, 10, 24, fol[2])
    # Churning jade-blue waves at base of left wing (y=30..34)
    for y in range(30, 35):
        for x in range(7, 14):
            col = tea[3] if (x + y) % 2 == 0 else blu[3]
            if y == 30 and x % 3 == 1:
                col = whi[6]
            c.px(x, y, col)

    # Right wing mural: Golden cloud bands, craggy cliff & pine over jade sea waves
    c.hline(50, 54, 15, org[4])
    c.hline(51, 55, 16, org[5])
    c.hline(52, 56, 19, aka[6])
    # Pine & cliff rock on right wing
    c.rect(52, 23, 56, 29, kaw[3])
    c.vline(52, 23, 29, kaw[5])
    c.rect(50, 21, 54, 23, fol[3])
    c.hline(50, 53, 21, fol[5])
    for y in range(30, 35):
        for x in range(50, 57):
            col = tea[2] if (x + y) % 2 == 0 else blu[2]
            if y == 30 and x % 3 == 2:
                col = whi[5]
            c.px(x, y, col)

    # --- Tall Central Master Screen Panel (x=16..47, y=5..42) ---
    c.rect(16, 5, 47, 42, dwd[0])
    # 3/4 Top heavy crimson cornice rail (y=5..7)
    c.hline(17, 46, 5, aka[5])
    c.hline(17, 46, 6, brk[4])
    c.hline(17, 46, 7, brk[2])
    # Outer crimson lacquer stiles & carved lower dado panel (y=36..41)
    c.rect(17, 8, 46, 41, brk[3])
    c.vline(17, 8, 41, aka[4])
    c.vline(46, 8, 41, brk[1])
    # Lower carved dado skirt with golden dragon-scroll fretwork (x=18..45, y=36..40)
    c.rect(18, 36, 45, 40, mpl[1])
    c.frame(18, 36, 45, 40, org[3])
    for gx in range(20, 44, 3):
        c.px(gx, 38, org[5])
        c.px(gx + 1, 38, org[4])
    # Brass hinge plates joining left & right wings (x=16, x=47)
    for hy in (14, 25, 35):
        c.rect(15, hy, 17, hy + 1, org[4])
        c.rect(46, hy, 48, hy + 1, org[3])

    # --- Central Painted Silk Canvas (일월·해수강애·단정학도, x=19..44, y=10..35) ---
    c.frame(18, 9, 45, 35, org[4])  # gilt brocade silk mounting border
    for y in range(10, 35):
        # Subtle warm horizon glow across aged ivory silk
        silk_col = crm[6] if y < 18 else (crm[5] if y < 25 else aka[7])
        c.hline(19, 44, y, silk_col)

    # 1) Rising Imperial Crimson Sun (홍일, cx=37.5, cy=14.5, r=4.0) + Golden Cloud Halo
    c.ellipse(37.5, 14.5, 4.6, 4.6, aka[6])
    c.ellipse(37.5, 14.5, 3.6, 3.6, red[3])
    c.ellipse(37.0, 14.0, 2.3, 2.3, red[4])
    c.px(36, 13, org[5])
    # Drifting golden & coral auspicious clouds (상운)
    for cx0, cx1, cy_c, ccol in (
        (31, 35, 13, org[5]), (32, 36, 14, org[4]),
        (39, 43, 17, org[5]), (38, 42, 18, aka[5]),
        (20, 25, 12, org[5]), (21, 26, 13, aka[6]),
    ):
        c.hline(cx0, cx1, cy_c, ccol)

    # 2) Churning Blue-Jade Sea Waves & Sacred Haetae-Cliff Rock (해수강애, y=25..34)
    # Rolling wave base (y=29..34)
    for y in range(29, 35):
        for x in range(19, 45):
            wave_phase = (x + (y * 2)) % 5
            if wave_phase == 0:
                col = whi[6] if y <= 30 else tea[5]
            elif wave_phase in (1, 2):
                col = tea[3] if y < 32 else tea[2]
            else:
                col = blu[3] if y < 33 else nav[2]
            c.px(x, y, col)
    # Foaming white wave crests along y=28..29
    for wx in (20, 21, 25, 26, 36, 37, 41, 42):
        c.px(wx, 28, whi[6])
        c.px(wx, 29, tea[4])

    # Sacred central jagged cliff pillar rising from the waves (x=29..35, y=23..34)
    c.rect(30, 24, 34, 34, kaw[1])
    c.vline(30, 24, 34, kaw[5])
    c.vline(31, 23, 34, kaw[4])
    c.vline(32, 23, 34, tea[3])
    c.vline(33, 25, 34, kaw[2])
    c.px(31, 22, kaw[6])
    c.px(29, 28, whi[6])  # seafoam splash against rock base
    c.px(35, 28, whi[6])

    # 3) Soaring Red-Crowned White Crane (단정학, x=21..30, y=15..25)
    # Outspread upper-left & lower-right snow-white wings with ink-black primary feather tips
    c.line(21, 16, 26, 20, whi[6])
    c.line(22, 15, 27, 19, whi[6])
    c.line(21, 17, 25, 20, cwh[4])
    c.px(21, 16, kur[1])             # black wingtip feathers
    c.px(21, 17, kur[0])
    c.px(22, 18, kur[1])
    # Lower right wing sweeping upward
    c.line(26, 20, 30, 17, whi[6])
    c.line(26, 21, 30, 18, cwh[5])
    c.px(30, 18, kur[1])
    c.px(29, 19, kur[1])
    # Graceful crane body, black-and-white S-neck, crimson crown & golden beak/legs
    c.rect(24, 19, 27, 21, whi[6])
    c.px(24, 21, kur[1])             # black tail bustle feathers
    c.px(23, 22, kur[0])
    c.px(27, 18, kur[1])             # slender dark neck curve
    c.px(28, 16, whi[6])             # crane head
    c.px(28, 15, red[3])             # iconic red crown (단정)!
    c.px(29, 16, org[4])             # golden pointed beak facing the sun
    c.line(24, 22, 22, 24, org[3])   # trailing crane legs

    # --- Imperial '명경고현' (明鏡高懸) Overhead Plaque (x=19..44, y=1..9) ---
    # Drop shadow of overhanging plaque onto central screen frame
    c.hline(20, 44, 10, mpl[0])
    # Outer gilded carved dragon-frame tablet (x=19..44, y=2..9)
    c.rect(19, 2, 44, 9, dwd[0])
    c.frame(20, 3, 43, 8, org[4])
    c.hline(20, 43, 2, org[5])       # 3/4 gilded top edge of plaque!
    # Deep midnight-navy lacquer field inside plaque (x=21..42, y=4..7)
    c.rect(21, 4, 42, 7, nav[0])
    # Four crisp golden calligraphic characters: 明 (22..25) 鏡 (27..30) 高 (33..36) 懸 (38..41)
    # 1. 明
    c.rect(22, 4, 23, 7, org[5])
    c.px(22, 5, nav[0])
    c.vline(25, 4, 7, cha[7])
    c.px(24, 4, org[5])
    c.px(24, 6, org[4])
    # 2. 鏡
    c.vline(27, 4, 7, org[5])
    c.px(28, 5, org[4])
    c.rect(29, 4, 30, 6, cha[7])
    c.px(29, 7, org[4])
    c.px(30, 7, org[5])
    # 3. 高
    c.hline(33, 36, 4, org[5])
    c.px(34, 5, cha[7])
    c.px(35, 5, cha[7])
    c.rect(33, 6, 36, 7, org[4])
    c.px(34, 7, nav[0])
    # 4. 懸
    c.rect(38, 4, 39, 6, org[5])
    c.rect(40, 4, 41, 6, cha[7])
    c.hline(38, 41, 7, org[4])

    # Gleaming circular 'Bright Mirror' (명경) crest medallion crowning the plaque (x=30..33, y=0..3)
    c.rect(30, 1, 33, 3, org[4])
    c.rect(31, 1, 32, 2, cwh[5])
    c.px(31, 1, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-gov-drum — 32x48px (2x3, Class A)
# 백성 억울함 알리는 신문고 대형 북 — Red-lacquered grievance drum mounted
# outside a yamen gate with wooden striker.
# ---------------------------------------------------------------------------
def make_gov_drum() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    kaw = R["kawara"]
    til = R["tile"]
    nav = R["navy"]
    kur = R["kuro"]

    # Ground contact shadow beneath yamen pavilion drum stand
    c.ellipse(15.5, 44.0, 13.5, 2.6, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Heavy H-Frame Timber Base Pedestals (left x=2..8, right x=23..29, y=37..45) ---
    for sx, is_l in ((2, True), (23, False)):
        c.rect(sx, 37, sx + 6, 45, dwd[0])
        c.px(sx, 37, None)
        c.px(sx + 6, 37, None)
        # 3/4 Top plane of wooden shoe sleeper (y=38..40)
        c.rect(sx + 1, 38, sx + 5, 40, brk[3] if is_l else brk[2])
        c.hline(sx + 1, sx + 5, 38, aka[5] if is_l else aka[4])
        # Front cut end with brass bracket (y=41..44)
        c.rect(sx + 1, 41, sx + 5, 44, brk[1])
        c.hline(sx + 2, sx + 4, 42, brk[2])
        c.px(sx + 1, 41, org[4])
        c.px(sx + 5, 41, org[3])

    # Lower carved stabilizing cross-beam (x=8..23, y=39..42)
    c.rect(8, 39, 23, 42, dwd[0])
    c.hline(8, 23, 39, aka[4])
    c.hline(8, 23, 40, brk[3])
    c.hline(8, 23, 41, brk[1])
    for bx in (11, 15, 20):
        c.px(bx, 40, org[4])

    # --- Twin Crimson-Lacquered Upright Frame Pillars (x=4..7 and x=24..27, y=8..40) ---
    for px0, is_l in ((4, True), (24, False)):
        c.rect(px0, 8, px0 + 3, 40, dwd[0])
        c.vline(px0 + 1, 9, 39, aka[4] if is_l else brk[3])
        c.vline(px0 + 2, 9, 39, brk[2] if is_l else brk[1])
        # Brass collar bands
        for by in (12, 35):
            c.hline(px0 + 1, px0 + 2, by, org[4])

    # Upper Crimson Cross-Tie Beam & Carved Dougong Brackets (x=4..27, y=8..11)
    c.rect(4, 8, 27, 11, dwd[0])
    c.hline(5, 26, 9, brk[3])
    c.hline(5, 26, 10, brk[1])
    c.rect(7, 11, 9, 12, org[3])
    c.rect(22, 11, 24, 12, org[3])

    # --- Overhanging 3/4 Blue-Tile Mini Canopy Rooflet (청기와 지붕, x=1..30, y=1..8) ---
    # Golden ridge finial ornament at apex (x=15..16, y=1..2)
    c.rect(14, 1, 17, 2, dwd[0])
    c.hline(15, 16, 1, org[5])
    c.hline(15, 16, 2, org[4])
    # Ridge beam (x=5..26, y=2..3)
    c.rect(5, 2, 26, 3, kaw[0])
    c.hline(6, 25, 2, kaw[6])
    c.hline(6, 25, 3, kaw[3])
    # Sloped 3/4 blue-grey tile courses flaring out to upturned eaves (y=4..7)
    for ry, x_pad in ((4, 3), (5, 2), (6, 1), (7, 1)):
        c.hline(x_pad, 31 - x_pad, ry, kaw[0])
        for tx in range(x_pad + 1, 31 - x_pad):
            rib = (tx % 3 == 0)
            if ry == 4:
                col = kaw[5] if rib else til[3]
            elif ry in (5, 6):
                col = kaw[4] if rib else til[2]
            else:
                # Round eave drip-tiles (막새기와) along y=7
                col = kaw[6] if rib else kaw[1]
            c.px(tx, ry, col)
    # Upturned flying eave tips at left & right corners
    c.px(1, 5, kaw[5])
    c.px(0, 5, kaw[0])
    c.px(30, 5, kaw[4])
    c.px(31, 5, kaw[0])

    # Brass suspension chains/rings holding the heavy grievance drum (y=11..14)
    for hx in (11, 19):
        c.vline(hx, 11, 14, org[4])
        c.px(hx, 12, org[5])

    # --- Large 3/4 Barrel Red-Lacquered Grievance Drum (신문고, x=7..23, y=13..34) ---
    # 1) Left-extending curved crimson barrel shell (3/4 depth side, x=7..17, y=14..33)
    for y in range(14, 34):
        dy = (y - 23.5) / 9.8
        swell = int(round(math.sqrt(max(0.0, 1.0 - dy * dy)) * 3.2))
        lx = 10 - swell
        c.px(lx, y, dwd[0])
        for bx in range(lx + 1, 16):
            if y == 14 or y == 33:
                col = dwd[0]
            elif y <= 17:
                col = aka[5] if bx <= lx + 2 else red[3]   # glossy upper-left lacquer sheen!
            elif y <= 22:
                col = red[3] if bx <= lx + 2 else red[2]
            elif y <= 28:
                col = red[2] if bx <= lx + 2 else mpl[2]
            else:
                col = mpl[1]
            c.px(bx, y, col)
        # Golden cloud-scroll lacquer motif + brass tack row along barrel rim
        if y in (18, 23, 28) and lx + 2 < 14:
            c.px(lx + 2, y, org[4])
        if y % 2 == 1 and 15 <= y <= 32:
            c.px(lx + 4, y, org[5] if y < 24 else org[3])  # brass drumhead tacks!

    # Top brass ring mount & crimson silk knot atop drum barrel (x=12..15, y=12..14)
    c.rect(12, 13, 15, 14, org[4])
    c.px(13, 13, org[5])
    c.px(14, 12, red[4])

    # 2) Taut 3/4 Front Cowhide Drumhead (cx=17.5, cy=23.5, rx=5.6, ry=9.2)
    for y in range(14, 34):
        for x in range(11, 24):
            dx = (x - 17.5) / 5.6
            dy = (y - 23.5) / 9.2
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.80:
                    # Crimson rim lip + brass tack ring framing the cowhide
                    if (x + y) % 3 == 0 and dx < 0.2:
                        c.px(x, y, org[5])
                    else:
                        c.px(x, y, dwd[0] if r2 >= 0.90 else red[2])
                else:
                    # Warm stretched cowhide membrane with top-left light gradient
                    light = -dx * 0.6 - dy * 0.6
                    if light > 0.25:
                        col = whi[6]
                    elif light > -0.15:
                        col = crm[6]
                    elif light > -0.45:
                        col = crm[5]
                    else:
                        col = kin[3]
                    c.px(x, y, col)

    # 3) Painted Central Swirling Crimson-Gold-Indigo Drum Medallion (cx=18, cy=23.5)
    for y in range(20, 28):
        for x in range(15, 21):
            dx = (x - 17.8) / 2.6
            dy = (y - 23.5) / 3.4
            if dx * dx + dy * dy <= 1.0:
                ang = math.atan2(dy, dx)
                sector = int(((ang + math.pi) / (2 * math.pi)) * 3 + (dx + dy) * 0.4) % 3
                if sector == 0:
                    c.px(x, y, red[3])
                elif sector == 1:
                    c.px(x, y, org[4])
                else:
                    c.px(x, y, nav[3])
    c.px(18, 23, org[5])             # golden center bullseye

    # Hanging decorative crimson tassel beneath drum belly (x=14..16, y=34..38)
    c.px(15, 34, org[4])
    c.vline(15, 35, 37, red[3])
    c.px(14, 37, red[2])
    c.px(16, 37, red[2])

    # --- Hanging Wooden Striker Mallet on Right Pillar (북채, x=26..30, y=19..32) ---
    c.px(27, 19, org[5])             # brass hanging peg on right pillar
    c.px(28, 20, red[3])             # crimson lanyard loop
    c.px(28, 21, red[3])
    # Turned hardwood mallet handle (x=28..29, y=22..28)
    c.rect(27, 22, 29, 28, dwd[0])
    c.vline(28, 22, 28, cha[6])
    # Padded leather drum beater ball at bottom (x=27..30, y=28..32)
    c.rect(27, 29, 30, 32, dwd[0])
    c.rect(28, 29, 29, 31, crm[6])
    c.px(28, 30, red[3])             # red cord binding around striker head
    c.px(29, 30, red[2])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-gov-rack — 48x48px (3x3, Class A)
# 포쾌 숙정패·회피패·곤장 거치대 — Timber rack holding wooden 'Silence' and
# 'Clear Way' official placards and staves.
# ---------------------------------------------------------------------------
def make_gov_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    ink = R["ink"]
    kur = R["kuro"]

    # Ground contact shadow across 3-tile yamen rack footprint
    c.rect(3, 43, 44, 45, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Heavy Carved Base Sleepers (left x=3..10, right x=37..44, y=37..45) ---
    for sx, is_l in ((3, True), (37, False)):
        c.rect(sx, 37, sx + 7, 45, dwd[0])
        c.px(sx, 37, None)
        c.px(sx + 7, 37, None)
        # 3/4 Top plane of pedestal sleeper (y=38..40)
        c.rect(sx + 1, 38, sx + 6, 40, brk[3] if is_l else brk[2])
        c.hline(sx + 1, sx + 6, 38, aka[5] if is_l else aka[4])
        # Front plinth face + brass corner mounts (y=41..44)
        c.rect(sx + 1, 41, sx + 6, 44, brk[1])
        c.hline(sx + 2, sx + 5, 42, brk[2])
        c.px(sx + 1, 41, org[4])
        c.px(sx + 6, 41, org[3])

    # Lower Slotted Bottom Trough Beam (x=9..38, y=38..43)
    c.rect(9, 38, 38, 43, dwd[0])
    c.hline(10, 37, 38, cha[5])      # 3/4 top hardwood socket plank
    c.hline(10, 37, 39, flw[3])
    c.rect(10, 40, 37, 42, brk[1])   # front lacquered apron
    c.hline(10, 37, 40, brk[2])
    for bx in (14, 23, 33):
        c.px(bx, 41, org[4])

    # Left & Right Vertical Rack Uprights (x=5..8 and x=39..42, y=18..40)
    for ux, is_l in ((5, True), (39, False)):
        c.rect(ux, 18, ux + 3, 40, dwd[0])
        # Gilded brass cap finial (y=17..19)
        c.rect(ux, 17, ux + 3, 19, dwd[0])
        c.hline(ux + 1, ux + 2, 18, org[5] if is_l else org[4])
        # Vertical post shaft
        c.vline(ux + 1, 20, 39, aka[4] if is_l else brk[3])
        c.vline(ux + 2, 20, 39, brk[2] if is_l else brk[1])

    # Upper Notched Crossbar (x=4..43, y=23..26)
    c.rect(4, 23, 43, 26, dwd[0])
    c.hline(5, 42, 24, cha[6])       # 3/4 lit top edge of crossbar
    c.hline(5, 42, 25, brk[2])       # front face of crossbar
    c.px(5, 24, org[5])
    c.px(42, 24, org[4])

    def rack_notch(nx: int) -> None:
        c.px(nx, 24, dwd[1])
        c.px(nx, 38, dwd[1])

    # --- 1) Left: '숙정' (肅靜 — Silence!) Official Yamen Placard (x=9..18, y=2..39) ---
    rack_notch(13)
    # Crimson-lacquered carrying pole (x=13..14, y=17..39)
    c.rect(12, 17, 15, 39, dwd[0])
    c.vline(13, 17, 39, aka[4])
    c.vline(14, 17, 39, brk[2])
    c.hline(13, 14, 38, org[4])      # brass butt ferrule
    # Stepped carved cloud-pediment crown (x=10..17, y=2..5)
    c.rect(11, 2, 16, 4, dwd[0])
    c.hline(12, 15, 3, org[5])
    c.rect(10, 4, 17, 5, dwd[0])
    c.hline(11, 16, 4, red[3])
    # Rectangular gilded crimson tablet board (x=9..18, y=5..17)
    c.rect(9, 5, 18, 17, dwd[0])
    c.frame(10, 6, 17, 16, org[4])
    c.hline(10, 17, 5, org[5])       # 3/4 top gold bevel of placard!
    c.vline(10, 6, 16, org[5])
    c.rect(11, 7, 16, 15, mpl[2])    # deep vermilion lacquer field
    # Bold golden calligraphy: '肅' (y=7..10) & '靜' (y=12..15)
    c.hline(12, 15, 7, org[5])
    c.vline(13, 7, 10, cha[7])
    c.vline(14, 7, 10, org[5])
    c.hline(12, 15, 9, org[4])
    c.px(12, 10, cha[7])
    c.px(15, 10, org[4])
    # '靜'
    c.rect(12, 12, 13, 15, org[5])
    c.px(12, 13, mpl[2])
    c.vline(15, 12, 15, cha[7])
    c.px(14, 13, org[5])
    c.px(14, 15, org[4])

    # --- 2) Center: '회피' (迴避 — Clear the Way!) Official Yamen Placard (x=20..29, y=3..39) ---
    rack_notch(24)
    # Crimson-lacquered carrying pole (x=24..25, y=18..39)
    c.rect(23, 18, 26, 39, dwd[0])
    c.vline(24, 18, 39, aka[4])
    c.vline(25, 18, 39, brk[2])
    c.hline(24, 25, 38, org[4])
    # Stepped carved cloud-pediment crown (x=21..28, y=3..6)
    c.rect(22, 3, 27, 5, dwd[0])
    c.hline(23, 26, 4, org[5])
    c.rect(21, 5, 28, 6, dwd[0])
    c.hline(22, 27, 5, red[3])
    # Rectangular gilded crimson tablet board (x=20..29, y=6..18)
    c.rect(20, 6, 29, 18, dwd[0])
    c.frame(21, 7, 28, 17, org[4])
    c.hline(21, 28, 6, org[5])       # 3/4 top gold bevel!
    c.vline(21, 7, 17, org[5])
    c.rect(22, 8, 27, 16, red[1])    # rich crimson lacquer field
    # Bold golden calligraphy: '迴' (y=8..11) & '避' (y=13..16)
    c.rect(24, 8, 26, 10, cha[7])
    c.px(25, 9, red[1])              # inner hollow of 回
    c.vline(23, 8, 11, org[5])       # 辶 radical left+bottom sweep
    c.hline(23, 26, 11, org[4])
    # '避'
    c.rect(24, 13, 26, 15, org[5])
    c.px(25, 14, cha[7])
    c.vline(23, 13, 16, org[5])      # 辶 radical
    c.hline(23, 26, 16, cha[7])

    # --- 3) Right-A: Constable '수화곤' (水火棍 — Red & Black Yamen Staff, x=31..33, y=5..39) ---
    rack_notch(32)
    c.rect(31, 5, 33, 39, dwd[0])
    # Rounded 3/4 top tip
    c.px(32, 5, aka[5])
    # Upper 'Fire' half painted bright vermilion red (y=6..21)
    for y in range(6, 22):
        c.px(31, y, dwd[0])
        c.px(32, y, red[4] if y < 12 else red[3])
        c.px(33, y, mpl[1])
    # Brass middle divider ring (y=22)
    c.px(32, 22, org[5])
    # Lower 'Water' half painted glossy jet ink-lacquer (y=23..39)
    for y in range(23, 39):
        c.px(31, y, kur[0])
        c.px(32, y, ink[2] if y % 3 != 0 else kur[4])
        c.px(33, y, ink[0])

    # --- 4) Right-B: Heavy Broad Punishment Paddle '곤장' (棍杖, x=34..38, y=7..39) ---
    rack_notch(36)
    # Flattened wide paddle blade at top (x=34..38, y=7..21)
    c.rect(34, 7, 38, 21, dwd[0])
    c.px(34, 7, None)
    c.px(38, 7, None)
    # Crimson-painted warning tip on upper paddle blade (y=8..11)
    for y in range(8, 12):
        c.px(35, y, red[3])
        c.px(36, y, red[2])
        c.px(37, y, mpl[2])
    c.hline(35, 37, 8, red[4])       # 3/4 top edge of paddle blade
    # Seasoned ash/oak hardwood paddle belly (y=12..21)
    for y in range(12, 22):
        c.px(35, y, cha[7])
        c.px(36, y, cha[5])
        c.px(37, y, cha[3])
    # Tapered cylindrical grip shaft below crossbar (x=35..37, y=22..39)
    c.rect(35, 22, 37, 39, dwd[0])
    c.vline(36, 22, 38, cha[5])
    # Hemp grip cord wrap near lower third (y=31..35)
    for wy in range(31, 36):
        c.px(36, wy, wod[4] if wy % 2 == 0 else cha[3])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-gov-want — 48x32px (3x2, Class A)
# 지명수배 흑도 고수 초상화 벽보판 — Wooden government notice wall pinned
# with inked wanted portraits and reward seals.
# ---------------------------------------------------------------------------
def make_gov_want() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stn = R["stone"]
    kaw = R["kawara"]
    til = R["tile"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    ink = R["ink"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow under stone plinth bases
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Carved Blue-Grey Granite Post Plinths (주춧돌, left x=3..9, right x=38..44, y=24..29) ---
    for px0 in (3, 38):
        c.rect(px0, 24, px0 + 6, 29, stn[0])
        c.px(px0, 24, None)
        c.px(px0 + 6, 24, None)
        # 3/4 Top beveled granite collar (y=25)
        c.hline(px0 + 1, px0 + 5, 25, stn[5])
        # Front chiseled plinth block (y=26..28)
        c.rect(px0 + 1, 26, px0 + 5, 28, stn[3])
        c.px(px0 + 1, 26, stn[4])
        c.px(px0 + 5, 28, stn[1])

    # Twin Heavy Vertical Timber Posts (x=4..7 and x=40..43, y=7..25)
    for tx, is_l in ((4, True), (40, False)):
        c.rect(tx, 7, tx + 3, 25, dwd[0])
        c.vline(tx + 1, 8, 24, flw[3] if is_l else flw[2])
        c.vline(tx + 2, 8, 24, wod[2])

    # --- Framed Hardwood Notice Wall Board (x=6..41, y=8..25) ---
    c.rect(6, 8, 41, 25, dwd[0])
    # Lower 3/4 projecting wooden rain-sill rail (y=23..25)
    c.hline(6, 41, 23, cha[5])       # 3/4 top lip of lower sill
    c.hline(6, 41, 24, flw[2])       # front face of lower sill
    # Weathered horizontal cedar/hardwood backing planks (x=7..40, y=9..22)
    for y in range(9, 23):
        if y == 9:
            col = dwd[1]             # crisp under-eave cast shadow!
        elif y in (13, 18):
            col = wod[2]             # horizontal plank seam
        else:
            col = flw[3] if y < 16 else flw[2]
        c.hline(7, 40, y, col)
    # Subtle wood grain flecks on exposed board edges
    for gx, gy in ((7, 11), (19, 15), (32, 10), (40, 19)):
        c.px(gx, gy, ced[4])

    # --- Overhanging 3/4 Pitched Blue-Tile Canopy Roof (청기와 지붕, x=1..46, y=1..8) ---
    # Top ridge beam with upturned tile-end horns (x=3..44, y=1..2)
    c.rect(3, 1, 44, 2, kaw[0])
    c.hline(4, 43, 1, kaw[6])
    c.hline(4, 43, 2, kaw[4])
    c.px(3, 0, kaw[5])
    c.px(44, 0, kaw[4])
    # Sloped blue-grey tile courses (y=3..7)
    for ry, x_pad in ((3, 2), (4, 2), (5, 1), (6, 1), (7, 1)):
        c.hline(x_pad, 47 - x_pad, ry, kaw[0])
        for tx in range(x_pad + 1, 47 - x_pad):
            rib = (tx % 3 == 0)
            if ry <= 4:
                col = kaw[5] if rib else til[3]
            elif ry <= 6:
                col = kaw[4] if rib else til[2]
            else:
                col = kaw[6] if rib else kaw[1]  # drip-tile eaves (막새)
            c.px(tx, ry, col)
    # Swept corner eave tips
    c.px(0, 5, kaw[0])
    c.px(1, 4, kaw[5])
    c.px(47, 5, kaw[0])
    c.px(46, 4, kaw[4])

    # --- Pinned Wanted Posters (지명수배 흑도 고수 초상화 벽보 3종) ---

    # Poster 1 (Left, x=8..18, y=10..22): Scarred Heukdo Bandit Chief Portrait
    c.rect(9, 11, 19, 22, dwd[1])    # paper drop shadow on wood
    c.rect(8, 10, 18, 22, crm[5])
    c.hline(8, 17, 10, whi[6])
    c.px(13, 10, org[5])             # brass tack pin at top center
    c.px(18, 22, flw[2])             # dog-eared curled bottom-right corner
    c.px(17, 21, whi[6])
    # Inked portrait frame (x=9..14, y=12..18): wild topknot, fierce scowl, eye-patch/scar
    c.frame(9, 12, 14, 18, kin[2])
    c.px(11, 12, ink[0])             # bandit topknot
    c.px(12, 12, ink[0])
    c.rect(10, 13, 13, 16, crm[4])   # face contour
    c.hline(10, 13, 14, ink[0])      # fierce brow / eyepatch strap!
    c.px(11, 15, ink[1])
    c.hline(10, 13, 16, ink[1])      # bristling beard
    c.hline(9, 14, 17, ink[0])       # dark martial robe shoulders
    # Vertical ink bounty text + bright vermilion official seal (x=15..17)
    for ty in (12, 14, 16, 17):
        c.px(16, ty, ink[1])
    c.rect(15, 19, 16, 20, red[3])   # square red magistrate seal!
    c.hline(9, 13, 20, ink[2])

    # Poster 2 (Center, x=20..31, y=9..22): High-Bounty Sedge-Hat Assassin Notice
    c.rect(21, 10, 32, 22, dwd[1])
    c.rect(20, 9, 31, 22, whi[5])
    c.hline(21, 30, 10, red[3])      # urgent crimson imperial-bounty header strip!
    c.px(21, 9, org[5])              # left brass pin
    c.px(30, 9, org[5])              # right brass pin
    # Inked portrait of conical bamboo-hatted (삿갓) dark-sect swordsman (x=21..27, y=12..18)
    c.hline(23, 25, 12, ink[0])      # apex of conical hat
    c.hline(22, 26, 13, ink[0])
    c.hline(21, 27, 14, ink[1])      # wide hat brim
    c.rect(23, 15, 25, 16, kin[3])   # shadowed face beneath brim
    c.px(24, 16, ink[0])
    c.hline(22, 26, 17, ink[0])      # dark cloak collar + sword hilt behind shoulder!
    c.px(27, 12, ink[1])             # diagonal sword pommel peeking behind hat!
    c.px(26, 13, ink[1])
    # Ink reward lines, gold ingot bounty icon & twin vermilion stamps
    for ty in (12, 13, 15, 16, 18):
        c.px(29, ty, ink[0] if ty % 2 == 0 else ink[2])
    c.hline(28, 30, 17, org[4])      # golden tael reward mark
    c.rect(21, 19, 22, 20, red[3])   # left red yamen seal
    c.rect(28, 19, 29, 20, red[4])   # right red bounty seal
    c.hline(24, 26, 20, ink[1])

    # Poster 3 (Right, x=33..39, y=11..21): Overlapping Aged Warrant Slip
    c.rect(34, 10, 39, 18, kin[2])   # older greyed notice scrap underneath
    c.rect(33, 11, 39, 21, cha[7])   # yellowed parchment slip on top
    c.px(36, 11, org[4])             # tack pin
    # Torn lower-right edge
    c.px(39, 20, flw[2])
    c.px(39, 21, flw[2])
    c.px(38, 21, flw[2])
    # Ink columns & red stamp
    for ty in (13, 14, 16, 17, 19):
        c.px(35, ty, ink[1])
        if ty < 18:
            c.px(37, ty, ink[2])
    c.rect(34, 18, 35, 19, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-gov-cage — 48x48px (3x3, Class A)
# 죄수 호송용 목재 창살 수레(함거) — Wheeled heavy wooden barred prisoner
# transport cart.
# ---------------------------------------------------------------------------
def make_gov_cage() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    org = R["orange"]
    crm = R["cream"]
    red = R["red"]
    ink = R["ink"]

    # Ground contact shadow under cart wheels & lowered left-front pulling shafts
    c.ellipse(27.5, 43.0, 14.5, 2.8, kur[0])
    c.ellipse(8.0, 39.5, 6.5, 2.0, kur[0])
    c.hline(14, 40, 45, kur[1])

    def draw_spoked_wheel(cx: int, cy: int, r: int, foreground: bool) -> None:
        """Draw iron-rimmed multi-spoked hardwood prisoner cart wheel."""
        rim_wood = cha[5] if foreground else wod[3]
        rim_shd = cha[3] if foreground else wod[2]
        spoke_col = cha[4] if foreground else wod[2]
        iron_hi = stl[4] if foreground else kur[3]

        # Spokes first (8 directions: H, V, diagonals)
        c.hline(cx - r + 2, cx + r - 2, cy, spoke_col)
        c.vline(cx, cy - r + 2, cy + r - 2, spoke_col)
        d_diag = max(2, int(round((r - 2) * 0.7)))
        c.line(cx - d_diag, cy - d_diag, cx + d_diag, cy + d_diag, spoke_col)
        c.line(cx - d_diag, cy + d_diag, cx + d_diag, cy - d_diag, spoke_col)

        # Outer iron tire + wooden felloe ring
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                dist = math.hypot(x - cx, y - cy)
                if r - 0.55 <= dist <= r + 0.55:
                    # Forged iron tire band
                    c.px(x, y, iron_hi if (x + y < cx + cy - 2) else kur[0])
                elif r - 1.75 <= dist < r - 0.55:
                    # Thick hardwood felloe wheel rim
                    c.px(x, y, rim_wood if (x - cx + y - cy <= 0) else rim_shd)

        # Heavy iron-banded wooden axle hub
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, kur[0])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, stl[4] if foreground else kur[3])
        c.px(cx - 1, cy - 1, stl[6] if foreground else stl[4])
        c.px(cx, cy, dwd[1])

    # --- 1) Far-Side Back Wheel peeking behind chassis (cx=17, cy=35, r=6) ---
    draw_spoked_wheel(cx=17, cy=35, r=6, foreground=False)

    # --- 2) Cage Interior Cavity: Back Bars, Floor Straw & Hanging Iron Shackles ---
    # Deep dark interior box (x=11..43, y=13..32)
    c.rect(11, 13, 43, 32, dwd[1])
    c.rect(12, 28, 42, 32, dwd[0])
    # Far back-wall vertical bars in dim shadow (offset from front bars for 3D parallax!)
    for bx in (14, 19, 23, 27, 32, 36, 40):
        c.vline(bx, 13, 29, wod[1])
        c.vline(bx + 1, 13, 29, dwd[2])
    # Scattered dry golden straw on cage floor (y=29..31)
    for sx, sy, scol in (
        (15, 30, cha[6]), (16, 30, cha[7]), (19, 31, cha[5]), (22, 30, cha[6]),
        (23, 29, cha[7]), (27, 31, cha[6]), (31, 30, cha[7]), (34, 30, cha[5]),
        (37, 31, cha[6]), (39, 29, cha[5]),
    ):
        c.px(sx, sy, scol)
    # Dangling heavy forged-iron prisoner chains & wrist manacles inside cage!
    for chx in (23, 33):
        for cy_i in range(14, 25):
            c.px(chx, cy_i, stl[5] if cy_i % 2 == 0 else kur[2])
        # Open circular iron manacle cuff at bottom of chain (y=25..26)
        c.rect(chx - 1, 25, chx + 1, 26, stl[4])
        c.px(chx, 26, dwd[1])

    # --- 3) Heavy Timber Cart Bed Chassis & Left-Front Pulling Shafts (수레 채) ---
    # Back pulling shaft angling down-left to ground (x=1..11, y=29..35)
    c.line(11, 30, 2, 34, dwd[0])
    c.line(11, 31, 2, 35, flw[3])
    c.line(11, 32, 3, 35, dwd[0])
    # Yoke crossbar & iron harness ring joining the two shafts (x=3..6, y=34..38)
    c.line(3, 34, 6, 38, cha[4])
    c.px(2, 34, stl[4])

    # Main heavy timber cart bed chassis (x=10..45, y=31..35)
    c.rect(10, 31, 45, 35, dwd[0])
    c.hline(11, 44, 32, cha[5])      # 3/4 top edge of bed frame
    c.hline(11, 44, 33, flw[3])
    c.hline(11, 44, 34, wod[2])
    # Iron chassis bolts
    for ix in (12, 18, 25, 35, 43):
        c.px(ix, 33, stl[4])

    # Front pulling shaft extending forward-left (x=4..16, y=33..39)
    c.line(16, 33, 5, 38, dwd[0])
    c.line(16, 34, 5, 39, cha[6])
    c.line(16, 35, 6, 39, cha[3])
    c.line(15, 36, 6, 40, dwd[0])
    c.rect(4, 38, 6, 40, kur[1])     # iron shaft-tip ferrule
    c.px(5, 38, stl[5])

    # --- 4) 3/4 Heavy Hardwood Cage Superstructure (x=10..44, y=6..32) ---
    # A) 3/4 Top Bolted Timber Roof & Neck-Pillory Collar Hatch (x=10..44, y=6..14)
    c.rect(10, 6, 44, 14, dwd[0])
    c.px(10, 6, None)
    c.px(44, 6, None)
    # 3/4 Slatted roof top plane (y=7..12)
    c.rect(11, 7, 43, 12, flw[3])
    c.hline(11, 43, 7, ced[5])       # bright top-left timber highlight
    # Transverse roof bars across top plane
    for rx in (15, 19, 23, 32, 36, 40):
        c.vline(rx, 8, 12, dwd[1])
        c.vline(rx + 1, 8, 12, cha[5])
    # Central Wooden Pillory Collar Board (목칼 구멍 판, x=24..31, y=8..12)
    c.rect(24, 8, 31, 12, dwd[0])
    c.rect(25, 8, 30, 11, cha[6])
    c.rect(27, 9, 28, 10, kur[0])    # dark circular neck-lock hole!
    c.px(25, 10, stl[4])             # iron hinge
    c.px(30, 10, stl[5])             # iron hasp
    # Front lintel beam thickness of cage roof (y=13..14)
    c.hline(11, 43, 13, cha[5])
    c.hline(11, 43, 14, wod[2])

    # B) Heavy Corner Posts (back-left x=10..12, front-left corner x=15..17, front-right x=42..44)
    for px0, hi_col in ((10, flw[3]), (15, cha[6]), (42, cha[4])):
        c.rect(px0, 13, px0 + 2, 32, dwd[0])
        c.vline(px0 + 1, 13, 31, hi_col)
        # Forged iron corner L-straps at top & bottom of corner posts
        for iy in (14, 15, 30, 31):
            c.hline(px0, px0 + 2, iy, kur[1])
            c.px(px0 + 1, iy, stl[4])

    # Left-side angled 3/4 end-wall bar at x=13
    c.vline(13, 15, 30, flw[2])

    # C) Front Vertical Hardwood Prison Bars (x=20..40, y=15..31)
    for bx in (20, 24, 28, 32, 36, 40):
        c.vline(bx - 1, 15, 31, dwd[0])
        c.vline(bx, 15, 31, cha[5] if bx <= 32 else cha[4])
        c.vline(bx + 1, 15, 31, dwd[0])

    # Mid-height Forged-Iron Locking Cross-Bar across front door (x=18..41, y=22..23)
    c.rect(18, 22, 41, 23, kur[0])
    c.hline(18, 41, 22, stl[3])
    for rx in (20, 24, 28, 32, 36, 40):
        c.px(rx, 22, stl[5])         # iron bar rivets

    # Heavy Forged-Iron Padlock securing central cage gate (x=27..30, y=22..26)
    c.rect(27, 23, 30, 26, kur[0])
    c.rect(28, 24, 29, 25, stl[3])
    c.px(28, 23, stl[5])             # padlock shackle gleam
    c.px(29, 25, org[4])             # brass keyhole

    # Hanging Prisoner Crime Tally Placard tied to front-left post (죄명 목패, x=15..17, y=16..24)
    c.rect(15, 16, 17, 24, dwd[0])
    c.vline(16, 17, 23, crm[6])
    c.px(16, 17, red[3])             # red top seal mark
    c.px(16, 19, ink[0])
    c.px(16, 21, ink[1])
    c.px(16, 22, ink[0])

    # --- 5) Foreground Iron-Rimmed Spoked Wooden Cart Wheel (cx=29, cy=37, r=7) ---
    draw_spoked_wheel(cx=29, cy=37, r=7, foreground=True)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-gov-arch — 48x48px (3x3, Class A)
# 관아 문서·호적 보관 목재 서류장 — Tall pigeonhole cabinet stuffed with rolled
# official tax and criminal dossiers.
# ---------------------------------------------------------------------------
def make_gov_arch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    red = R["red"]
    org = R["orange"]
    blu = R["blue"]
    nav = R["navy"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow under heavy yamen archive cabinet
    c.rect(4, 43, 43, 45, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Cabinet Outer Hardwood Body & Legs (x=4..43, y=5..45) ---
    # Left & right sturdy short cabinet legs (x=4..8 and x=39..43, y=41..45)
    for lx in (4, 39):
        c.rect(lx, 41, lx + 4, 45, dwd[0])
        c.vline(lx + 1, 41, 44, cha[4])
        c.vline(lx + 2, 41, 44, wod[2])
        c.px(lx + 1, 44, org[4])     # brass foot ferrule
    # Carved front base apron skirt (x=9..38, y=41..43)
    c.rect(9, 41, 38, 43, dwd[0])
    c.hline(9, 38, 41, wod[3])
    c.hline(12, 35, 43, None)        # floor clearance cutout under central apron

    # Main cabinet carcass (x=4..43, y=8..41)
    c.rect(4, 8, 43, 41, dwd[0])
    # Outer vertical stiles (x=5..6 left, x=41..42 right)
    c.vline(5, 9, 40, cha[5])
    c.vline(6, 9, 40, flw[3])
    c.vline(41, 9, 40, flw[2])
    c.vline(42, 9, 40, wod[2])

    # --- 3/4 Top Cabinet Crown & Overflow Archive Bundles on Top (x=3..44, y=1..9) ---
    c.rect(3, 5, 44, 9, dwd[0])
    c.px(3, 5, None)
    c.px(44, 5, None)
    # Visible 3/4 flat top wood plane (y=6..7)
    c.hline(4, 43, 6, ced[5])
    c.hline(4, 43, 7, flw[4])
    # Front cornice molding overhang (y=8..9)
    c.hline(4, 43, 8, cha[5])
    c.hline(4, 43, 9, dwd[1])

    # Props resting on top of cabinet:
    # 1) Tied overflow tax scroll bundle on top-left (x=8..19, y=2..6)
    c.rect(8, 3, 19, 6, dwd[0])
    c.hline(9, 18, 3, whi[6])
    c.hline(9, 18, 4, crm[5])
    c.hline(9, 18, 5, kin[3])
    c.vline(13, 3, 5, red[3])        # crimson tying ribbon
    c.px(18, 4, dwd[2])              # rolled scroll core end
    # 2) Lacquered wooden seal/index box on top-right (x=27..38, y=2..6)
    c.rect(27, 2, 38, 6, dwd[0])
    c.hline(28, 37, 3, aka[5])
    c.hline(28, 37, 4, brk[3])
    c.hline(28, 37, 5, brk[2])
    c.px(32, 4, org[5])              # brass box clasp

    # --- 4x3 Pigeonhole Cubby Grid Stuffed with Rolled Dossiers & Census Ledgers (y=10..31) ---
    # Horizontal shelf planks at y=16..17, y=23..24, y=30..31
    col_bounds = [(7, 14), (16, 23), (25, 32), (34, 40)]
    row_bounds = [(10, 15), (18, 22), (25, 29)]

    # Deep darkwood cubby interior background
    c.rect(7, 10, 40, 30, dwd[0])

    # Vertical wooden cubby dividers (x=15, 24, 33)
    for vx in (15, 24, 33):
        c.vline(vx, 10, 30, cha[4])

    # Horizontal shelf ledges with lit 3/4 top edge
    for sy in (16, 23, 30):
        c.hline(7, 40, sy, cha[5])
        c.hline(7, 40, sy + 1, wod[2])

    def draw_scroll_end(sx: int, sy: int, paper_hi: RGBA, paper_lo: RGBA, core_col: RGBA) -> None:
        """Draw a crisp 3x2 foreshortened rolled paper dossier end jutting from cubby."""
        c.px(sx, sy, paper_hi)
        c.px(sx + 1, sy, paper_hi)
        c.px(sx + 2, sy, paper_lo)
        c.px(sx, sy + 1, paper_lo)
        c.px(sx + 1, sy + 1, core_col)  # spiral dowel core!
        c.px(sx + 2, sy + 1, paper_lo)

    # Populate each of the 12 pigeonholes with rich varied scrolls & bound ledgers!
    for r_idx, (ry0, ry1) in enumerate(row_bounds):
        for c_idx, (cx0, cx1) in enumerate(col_bounds):
            mode = (r_idx * 4 + c_idx) % 4
            if mode in (0, 2):
                # Cubby packed with pyramid of rolled paper tax/criminal scrolls (2 bottom + 2 top)
                p_hi = whi[6] if mode == 0 else cha[7]
                p_lo = crm[4] if mode == 0 else cha[5]
                core = red[2] if (r_idx + c_idx) % 2 == 0 else dwd[1]
                draw_scroll_end(cx0, ry1 - 1, p_hi, p_lo, core)
                draw_scroll_end(cx0 + 4, ry1 - 1, crm[6], kin[3], dwd[1])
                draw_scroll_end(cx0 + 1, ry1 - 3, whi[6], crm[4], red[3])
                if cx1 - cx0 >= 7:
                    draw_scroll_end(cx0 + 4, ry1 - 3, cha[7], cha[5], dwd[1])
            elif mode == 1:
                # Indigo thread-bound census ledgers (호적장부) standing beside rolled scrolls
                c.rect(cx0, ry0 + 1, cx0 + 1, ry1, blu[3])
                c.vline(cx0, ry0 + 1, ry1, blu[4])
                c.px(cx0, ry0 + 2, whi[6])  # white title label slip
                c.rect(cx0 + 2, ry0 + 1, cx0 + 3, ry1, nav[2])
                c.px(cx0 + 2, ry0 + 2, crm[5])
                draw_scroll_end(cx0 + 4, ry1 - 1, whi[6], crm[4], red[2])
                draw_scroll_end(cx0 + 4, ry1 - 3, cha[7], cha[5], dwd[1])
            else:
                # Horizontal flat-stacked red/blue dossier folders + top scroll
                c.hline(cx0, cx1, ry1, blu[2])
                c.hline(cx0, cx1, ry1 - 1, whi[5])  # paper pages edge
                c.hline(cx0, cx1, ry1 - 2, red[2])
                c.hline(cx0, cx1, ry1 - 3, crm[5])
                draw_scroll_end(cx0 + 2, ry0, whi[6], kin[3], red[3])

    # Dangling Wooden & Crimson Category Tags (분류 목패/점첨) hanging over shelf lips!
    tags = [
        (10, 16, red[3]), (20, 16, crm[6]), (29, 16, org[5]), (37, 16, red[3]),
        (12, 23, crm[6]), (18, 23, red[3]), (35, 23, crm[6]),
        (9, 30, org[5]), (27, 30, red[3]),
    ]
    for tx, ty_shelf, tcol in tags:
        c.px(tx, ty_shelf, red[2])
        c.px(tx, ty_shelf + 1, tcol)
        c.px(tx, ty_shelf + 2, tcol)

    # --- Lower Locked Confidential Double-Door Base (x=7..40, y=32..40) ---
    # Left door (x=7..23) & right door (x=25..40) separated by center stile x=24
    for dx0, dx1 in ((7, 23), (25, 40)):
        c.rect(dx0, 32, dx1, 40, flw[2])
        c.frame(dx0 + 1, 33, dx1 - 1, 39, dwd[1])
        c.rect(dx0 + 2, 34, dx1 - 2, 38, cha[4])
        c.hline(dx0 + 2, dx1 - 2, 34, cha[5])  # top-left panel bevel highlight
    c.vline(24, 32, 40, dwd[0])

    # Circular Brass Escutcheon Lock Plate & Iron Padlock (x=22..26, y=35..38)
    c.rect(22, 35, 26, 37, org[4])
    c.px(23, 35, org[5])
    c.rect(23, 36, 25, 38, kur[1])
    c.px(24, 37, stl[5])             # iron padlock gleam

    # Diagonal Official Paper Security Seal Strip (관인 봉조) pasted across door seam!
    c.line(20, 33, 28, 39, crm[6])
    c.line(21, 33, 28, 38, whi[5])
    c.px(22, 34, red[3])             # vermilion seal stamp on paper strip
    c.px(26, 37, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-gov-lnt — 16x48px (1x3, Class A)
# 관아 앞 '관(官)' 글자 대형 초롱 기둥 — Tall wooden official post hung with
# glowing hexagonal white-and-red yamen lantern.
# ---------------------------------------------------------------------------
def make_gov_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    crm = R["cream"]
    whi = R["white"]
    stn = R["stone"]
    kaw = R["kawara"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow under carved stone post plinth
    c.hline(1, 12, 45, kur[0])
    c.hline(2, 11, 46, kur[1])

    # --- Carved Blue-Grey Granite Pedestal Plinth (주춧돌, x=1..8, y=38..45) ---
    c.rect(1, 38, 8, 45, stn[0])
    c.px(1, 38, None)
    c.px(8, 38, None)
    # 3/4 Top beveled stone collar (y=39..40)
    c.hline(2, 7, 39, stn[5])
    c.hline(2, 7, 40, kaw[4])
    # Chiseled front stone block (y=41..44)
    c.rect(2, 41, 7, 44, stn[3])
    c.vline(2, 41, 44, stn[4])
    c.vline(7, 41, 44, stn[1])

    # --- Tall Crimson-Lacquered Yamen Post (x=2..5, y=2..39) ---
    c.rect(2, 2, 5, 39, dwd[0])
    # Brass top finial cap (x=2..5, y=1..3)
    c.rect(2, 1, 5, 2, dwd[0])
    c.px(3, 1, org[5])
    c.px(4, 1, org[4])
    c.hline(3, 4, 2, org[3])
    # Vertical post shaft with warm lantern bounce-light along y=13..25!
    for y in range(3, 39):
        c.px(3, y, aka[4] if (y < 13 or y > 25) else aka[5])
        # Right face of post catches warm golden-coral lantern glow near the lantern!
        c.px(4, y, org[4] if (14 <= y <= 24) else brk[2])
    # Wooden cheek-block braces anchoring post into stone plinth (y=35..38)
    c.vline(1, 36, 38, dwd[0])
    c.vline(6, 36, 38, dwd[0])
    c.px(2, 37, brk[3])
    c.px(5, 37, brk[2])

    # --- Ornate Top Gallows Cross-Arm & Diagonal Brace (x=5..14, y=2..9) ---
    c.rect(5, 3, 14, 5, dwd[0])
    c.hline(5, 13, 3, aka[5])        # 3/4 top edge of arm
    c.hline(5, 13, 4, brk[3])
    # Upturned golden cloud finial tip at x=13..14, y=2..4
    c.px(13, 2, org[5])
    c.px(14, 2, dwd[0])
    c.px(14, 3, org[4])
    # Diagonal wooden knee-brace strut (x=5..8, y=6..9)
    c.line(5, 8, 8, 5, dwd[0])
    c.line(5, 9, 9, 5, cha[4])

    # Forged-iron hook & crimson suspension cord at x=10, y=5..8
    c.px(10, 5, stl[5])
    c.px(10, 6, stl[3])
    c.px(10, 7, red[3])
    c.px(10, 8, org[5])

    # --- Glowing Hexagonal White-and-Red Yamen Lantern ('官' 초롱, x=5..15, y=9..27) ---
    # 1) Hexagonal Crimson-and-Gold Upper Canopy Cap (x=6..14, y=9..12)
    c.hline(8, 12, 9, dwd[0])
    c.rect(7, 10, 13, 11, dwd[0])
    c.hline(8, 12, 10, red[3])
    c.hline(7, 13, 11, red[2])
    c.hline(6, 14, 12, org[4])       # gilded upper hexagonal fret rim
    c.px(7, 12, org[5])
    c.px(13, 12, org[3])
    c.px(5, 12, dwd[0])
    c.px(15, 12, dwd[0])

    # 2) Luminous Oiled-Silk Hexagonal Body (x=5..15, y=13..24)
    # 3 hexagonal visible facets: left angled facet (x=6..7), wide center facet (x=8..12), right angled facet (x=13..14)
    for y in range(13, 25):
        c.px(5, y, mpl[0])           # dark crimson-wood outer left rib (zero pure black)
        c.px(15, y, mpl[0])          # dark crimson-wood outer right rib
        # Left angled facet (warm golden silk glow)
        c.px(6, y, aka[7] if 15 <= y <= 22 else org[4])
        c.px(7, y, brk[3] if y in (13, 24) else aka[6])  # subtle hexagonal rib seam at x=7/8
        # Wide glowing central front facet (x=8..12)
        for cx_f in range(8, 13):
            if y in (13, 24):
                col = red[3]         # upper & lower vermilion silk border bands
            elif 16 <= y <= 21 and 9 <= cx_f <= 11:
                col = whi[6]         # hottest candle-core radiance behind character
            else:
                col = crm[6] if cx_f <= 10 else org[5]
            c.px(cx_f, y, col)
        # Right angled facet (x=13..14, slightly deeper amber-gold silk shading)
        c.px(13, y, brk[2] if y in (13, 24) else org[5])
        c.px(14, y, red[1] if y in (13, 24) else org[4])

    # Crisp Hexagonal Vertical Wood Ribs at x=7 and x=13 (subtle red-lacquer mullions)
    c.vline(7, 13, 24, red[2])
    c.vline(13, 13, 24, mpl[2])

    # 3) Bold Vermilion-Ink '官' (관) Official Character on Center Facet (x=8..12, y=14..23)
    ch = mpl[1]  # deep crimson-ink calligraphy stroke
    # Top '宀' crown roof (y=14..16)
    c.px(10, 14, ch)                 # roof dot
    c.hline(8, 12, 15, ch)           # roof horizontal bar
    c.px(8, 16, ch)                  # left roof hook
    c.px(12, 16, ch)                 # right roof hook
    # Connected double-box '吕' body along left spine x=9 (y=17..23)
    c.vline(9, 17, 23, ch)           # continuous left vertical spine
    c.hline(9, 11, 17, ch)           # upper mouth top
    c.px(11, 18, ch)                 # upper mouth right (x=10,y=18 stays bright glowing hole!)
    c.hline(9, 11, 19, ch)           # upper mouth bottom
    # y=20 has only x=9 spine (clean gap between upper & lower boxes!)
    c.hline(9, 11, 21, ch)           # lower mouth top
    c.px(11, 22, ch)                 # lower mouth right (x=10,y=22 stays bright glowing hole!)
    c.hline(9, 11, 23, ch)           # lower mouth bottom

    # 4) Hexagonal Bottom Rim & Swaying Crimson Silk Tassel (y=25..34)
    c.px(5, 25, dwd[0])
    c.px(15, 25, dwd[0])
    c.hline(6, 14, 25, org[4])
    c.px(7, 25, org[5])
    c.rect(7, 26, 13, 27, dwd[0])
    c.hline(8, 12, 26, red[2])
    # Golden tassel bead + flowing crimson silk fringe (x=9..11, y=28..34)
    c.px(10, 28, org[5])
    c.vline(10, 29, 34, red[3])
    c.vline(9, 30, 33, red[4])
    c.vline(11, 30, 33, mpl[2])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-gov-seal — 32x32px (2x2, Class A)
# 옥새·관인 보관 황금 비단 함 탁자 — Small ornate lacquered side stand holding
# a gold-brocade imperial seal box.
# ---------------------------------------------------------------------------
def make_gov_seal() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    tea = R["teal"]
    whi = R["white"]
    kur = R["kuro"]

    # Ground contact shadow under ornate ceremonial seal stand
    c.rect(5, 27, 26, 28, kur[0])
    c.hline(7, 24, 29, kur[1])

    # --- Ornate Crimson-Lacquered Ceremonial Side Stand (향안/관인상, x=4..27, y=12..28) ---
    # Rectangular floor stretcher base rail & four carved bracket feet (x=5..26, y=25..28)
    c.rect(5, 25, 26, 27, dwd[0])
    c.hline(6, 25, 25, aka[4])       # 3/4 lit top edge of floor stretcher
    c.hline(6, 25, 26, brk[2])
    # Open clearance gap in middle of bottom edge (y=27) leaving 4 corner shoes
    c.hline(9, 22, 27, kur[0])
    c.rect(5, 26, 8, 28, dwd[0])
    c.rect(23, 26, 26, 28, dwd[0])
    c.px(6, 27, brk[3])
    c.px(7, 27, org[4])
    c.px(24, 27, org[3])
    c.px(25, 27, brk[2])

    # Left & right cabriole carved legs (x=5..8 and x=23..26, y=17..25) framing open center space
    for lx, is_l in ((5, True), (23, False)):
        c.rect(lx, 17, lx + 3, 25, dwd[0])
        c.vline(lx + 1, 17, 24, aka[4] if is_l else brk[3])
        c.vline(lx + 2, 17, 24, brk[2] if is_l else brk[1])
    # Back legs subtly visible inside open leg frame for true 3/4 depth!
    c.vline(9, 19, 24, dwd[2])
    c.vline(22, 19, 24, dwd[1])

    # Pierced carved crimson cloud-apron waist under tabletop (x=7..24, y=16..19)
    c.rect(7, 16, 24, 19, dwd[0])
    c.hline(8, 23, 17, mpl[2])
    c.hline(8, 23, 18, mpl[1])
    c.px(9, 18, org[4])
    c.px(22, 18, org[3])

    # 3/4 Crimson-Lacquered Tabletop Plane (x=4..27, y=11..16)
    c.rect(4, 11, 27, 16, dwd[0])
    c.px(4, 11, None)
    c.px(27, 11, None)
    c.rect(5, 12, 26, 14, brk[3])
    c.hline(5, 25, 12, aka[5])       # top-left bright lacquer rim
    c.vline(5, 12, 14, aka[5])
    c.hline(5, 26, 15, brk[2])       # front bevel thickness
    c.px(5, 15, org[4])
    c.px(26, 15, org[3])

    # Embroidered Crimson-and-Gold Brocade Table Mat + Pointed Front Flap (x=7..24, y=12..22)
    c.rect(7, 12, 24, 15, red[2])
    c.vline(7, 12, 15, org[4])
    c.vline(24, 12, 15, org[3])
    # Pointed triangular silk runner flap hanging over front apron (y=16..21)
    for dy, hw in enumerate((6, 5, 4, 3, 2, 1)):
        yy = 16 + dy
        c.hline(15 - hw, 16 + hw, yy, mpl[0])
        if hw >= 2:
            c.hline(16 - hw, 15 + hw, yy, red[3] if dy < 2 else mpl[3])
            c.px(16 - hw, yy, org[5])
            c.px(15 + hw, yy, org[4])
    # Tiny golden tassel dangling from tip of silk runner (x=15..16, y=22..23)
    c.px(15, 22, org[5])
    c.px(16, 22, org[4])
    c.px(15, 23, red[3])

    # --- Gold-Brocade Imperial Seal Coffer Box (옥새·관인 황금 비단 함, x=8..23, y=2..14) ---
    # Contact shadow of coffer on table cloth
    c.hline(9, 23, 14, mpl[0])

    # Outer coffer silhouette (x=8..23, y=3..13, warm dark-amber/wood outline — zero pure black)
    c.rect(8, 3, 23, 13, dwd[0])
    c.px(8, 3, None)
    c.px(23, 3, None)

    # 1) 3/4 Domed/Beveled Quilted Gold-Brocade Lid (x=9..22, y=4..7)
    for y in range(4, 8):
        for x in range(9, 23):
            # Woven golden diamond-brocade silk shimmer (top-left directional highlight)
            weave = ((x + y) % 2 == 0)
            if y == 4:
                col = whi[6] if (x <= 13 and weave) else org[5]
            elif y <= 6:
                col = org[5] if weave else cha[7]
            else:
                col = cha[6] if weave else org[4]
            c.px(x, y, col)

    # Braided Crimson Silk Imperial Knot Finial atop Lid Center (x=14..17, y=2..4)
    c.rect(14, 2, 17, 3, mpl[0])
    c.px(15, 2, red[4])
    c.px(16, 2, red[3])
    c.hline(14, 17, 3, red[3])
    c.px(13, 4, red[2])              # crimson silk cords crossing over lid
    c.px(18, 4, red[2])

    # 2) Lid Seam & Gilded Brass Corner Cloud-Clasps (y=8)
    c.hline(9, 22, 8, org[1])
    for gx in (9, 10, 21, 22):
        c.px(gx, 7, org[5])
        c.px(gx, 9, org[5] if gx < 15 else org[4])

    # 3) Front Vertical Gold-Brocade Coffer Face (x=9..22, y=9..12)
    for y in range(9, 13):
        for x in range(9, 23):
            weave = ((x - y) % 2 == 0)
            if x <= 11:
                col = org[5] if weave else org[4]
            elif x >= 20:
                col = org[3] if weave else org[2]
            else:
                col = org[4] if weave else org[3]
            c.px(x, y, col)
    # Gilded bottom corner mounts
    c.px(9, 12, org[5])
    c.px(22, 12, org[4])

    # 4) Central Imperial White-Jade & Gold Ruyi Lock Clasp + Sealing Cords (x=13..18, y=7..12)
    c.vline(12, 5, 12, red[3])       # left braided red silk binding cord
    c.vline(19, 5, 12, red[2])       # right braided red silk binding cord
    c.rect(14, 7, 17, 11, org[1])    # golden lock escutcheon frame
    c.rect(14, 8, 17, 10, org[5])
    c.rect(15, 8, 16, 9, tea[5])     # luminous pale imperial jade seal boss!
    c.px(15, 8, whi[6])              # jade specular sparkle
    c.px(15, 11, red[4])             # knotted red seal tassel under lock
    c.px(16, 11, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-gov-tile — 48x32px (3x2, Class C, decal)
# 관아 앞마당 청석 판석 포장(바닥) — Walkable crisp interlocking blue-grey
# yamen courtyard granite slabs.
# ---------------------------------------------------------------------------
def make_gov_tile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kaw = R["kawara"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    mos = R["moss"]

    # Flat walkable Class C courtyard slab decal: zero extruded height, zero drop shadow.
    # Calm figure-ground lightness budget so characters stand out cleanly over yamen paving.

    def draw_granite_slab(x0: int, y0: int, x1: int, y1: int, cool_tint: bool = True) -> None:
        """Render one chiseled blue-grey bluestone slab with 1px mortar border & subtle bevel."""
        # Outer recessed mortar joint border
        c.frame(x0, y0, x1, y1, kaw[1])
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        hi = kaw[4] if cool_tint else ibu[4]
        mid_a = kaw[3] if cool_tint else ibu[3]
        mid_b = ibu[3] if cool_tint else pav[2]
        lo = kaw[2] if cool_tint else ibu[2]

        # Flat dressed granite interior
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                # Subtle dressed-stone chisel grain
                grain = ((x * 5 + y * 9) % 13)
                if grain == 0:
                    col = hi
                elif grain in (4, 10):
                    col = mid_b
                else:
                    col = mid_a
                c.px(x, y, col)

        # Gentle 1px top-left chiseled stone edge catchlight & bottom-right seam shade
        c.hline(x0 + 1, x1 - 1, y0 + 1, hi)
        c.vline(x0 + 1, y0 + 1, y1 - 1, hi)
        c.hline(x0 + 2, x1 - 1, y1 - 1, lo)
        c.vline(x1 - 1, y0 + 2, y1 - 1, lo)

    # Interlocking formal yamen courtyard ashlar bluestone layout (11 fitted slabs within x=1..46, y=1..30)
    # Row 1 (y=1..10): 3 staggered header/stretcher slabs
    draw_granite_slab(2, 1, 16, 10, cool_tint=True)
    draw_granite_slab(16, 1, 33, 10, cool_tint=False)
    draw_granite_slab(33, 1, 45, 10, cool_tint=True)

    # Row 2 (y=10..21): 4 interlocking royal-walkway slabs (shifted seams for authentic ashlar bond!)
    draw_granite_slab(1, 10, 11, 21, cool_tint=False)
    draw_granite_slab(11, 10, 25, 21, cool_tint=True)
    draw_granite_slab(25, 10, 38, 21, cool_tint=True)
    draw_granite_slab(38, 10, 46, 21, cool_tint=False)

    # Row 3 (y=21..30): 3 staggered base course slabs
    draw_granite_slab(2, 21, 18, 30, cool_tint=True)
    draw_granite_slab(18, 21, 32, 30, cool_tint=False)
    draw_granite_slab(32, 21, 45, 30, cool_tint=True)

    # Carved diamond/square ceremonial key-bosses inlaid at two central T-intersections
    for kx, ky in ((25, 15), (18, 21)):
        c.rect(kx - 1, ky - 1, kx + 1, ky + 1, kaw[1])
        c.px(kx, ky, kaw[4])

    # Subtle hairline stone weathering & tiny courtyard moss flecks tucked into two mortar T-joints
    c.px(14, 6, kaw[2])
    c.px(15, 7, kaw[2])
    c.px(35, 25, ibu[2])
    c.px(36, 25, ibu[2])
    for mx, my in ((16, 9), (17, 10), (38, 20), (37, 21), (11, 20)):
        c.px(mx, my, mos[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-gov-desk", 4, 2, "Class A", make_gov_desk),
    ("mu-w01-gov-scr", 4, 3, "Class A", make_gov_scr),
    ("mu-w01-gov-drum", 2, 3, "Class A", make_gov_drum),
    ("mu-w01-gov-rack", 3, 3, "Class A", make_gov_rack),
    ("mu-w01-gov-want", 3, 2, "Class A", make_gov_want),
    ("mu-w01-gov-cage", 3, 3, "Class A", make_gov_cage),
    ("mu-w01-gov-arch", 3, 3, "Class A", make_gov_arch),
    ("mu-w01-gov-lnt", 1, 3, "Class A", make_gov_lnt),
    ("mu-w01-gov-seal", 2, 2, "Class A", make_gov_seal),
    ("mu-w01-gov-tile", 3, 2, "Class C (decal)", make_gov_tile),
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
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b10 Yamen, Magistrate & Constable Props (4x QA + 1x | murim-wuxia.json)",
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

        short_id = item_id.replace("mu-w01-", "")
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
