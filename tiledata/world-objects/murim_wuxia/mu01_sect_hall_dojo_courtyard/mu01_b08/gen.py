#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b08.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b08
Title: 산문·일주문·석사자·문파 비석 (10)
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


# ---------------------------------------------------------------------------
# 1. mu-w01-gat-arch — 80x64px (5x4, Class A)
# 문파 산문 웅장한 붉은 기둥 패방(문) — Grand crimson-columned wooden
# ceremonial archway topped with green glazed tiled eaves.
# ---------------------------------------------------------------------------
def make_gat_arch() -> Canvas:
    c = Canvas(5, 4)  # 80x64
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    wht = R["white"]
    dwd = R["darkwood"]
    mpl = R["maple"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    mid = R["midori"]
    nav = R["navy"]

    # --- Ground contact shadows around the 4 pillar bases (leaving portals open) ---
    for cx_b, rx_b, cy_b in ((8.5, 5.5, 57.5), (24.5, 6.8, 60.5), (54.5, 6.8, 60.5), (70.5, 5.5, 57.5)):
        c.ellipse(cx_b, cy_b, rx_b, 2.5, kur[0])

    # --- Helper for glazed emerald-green curved tiled roof section (3/4 top-down) ---
    def draw_green_roof(x_left: int, x_right: int, y_ridge: int, y_eave: int, is_main: bool) -> None:
        span_h = y_eave - y_ridge
        # Sloping 3/4 glazed green roof tile courses
        for y in range(y_ridge + 2, y_eave):
            t = (y - (y_ridge + 2)) / max(1, span_h - 2)
            # Flared upturned eave curve toward bottom
            flare = int(round((t ** 1.6) * (4 if is_main else 3)))
            xl = x_left + (4 if is_main else 3) - flare
            xr = x_right - (4 if is_main else 3) + flare
            c.hline(xl - 1, xr + 1, y, fol[0])
            for x in range(xl, xr + 1):
                # Alternating concave pan-tile & convex bamboo-rib glazed tile every 3px
                rib = (x - xl) % 3 == 1
                left_lit = x < (xl + xr) // 2
                if rib:
                    if t < 0.35:
                        col = fol[6] if left_lit else fol[5]
                    elif t < 0.75:
                        col = fol[5] if left_lit else grn[3]
                    else:
                        col = grn[4] if left_lit else fol[4]
                else:
                    if t < 0.35:
                        col = fol[4] if left_lit else fol[3]
                    elif t < 0.75:
                        col = fol[3] if left_lit else fol[2]
                    else:
                        col = fol[2] if left_lit else fol[1]
                # Horizontal tile overlap step every 3 rows
                if (y - y_ridge) % 3 == 0 and not rib:
                    col = fol[2] if left_lit else fol[1]
                c.px(x, y, col)
            # Upturned flying corner ridge highlights
            c.px(xl, y, fol[5])
            c.px(xr, y, fol[3])

        # Main horizontal ceramic roof ridge (용마루)
        rx0 = x_left + (3 if is_main else 2)
        rx1 = x_right - (3 if is_main else 2)
        c.rect(rx0, y_ridge, rx1, y_ridge + 2, fol[0])
        c.hline(rx0 + 1, rx1 - 1, y_ridge, fol[6])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 1, tel[3])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 2, fol[2])
        # Gold-trimmed ridge lattice accents
        for gx in range(rx0 + 3, rx1 - 2, 4):
            c.px(gx, y_ridge + 1, org[4])

        # Upturned dragon-tail ridge finials (치미 / 吻獸) at left and right ends of ridge
        for fx, sign in ((rx0, -1), (rx1, 1)):
            c.rect(fx - 1, y_ridge - 2, fx + 1, y_ridge + 1, fol[0])
            c.px(fx, y_ridge - 2, org[5])
            c.px(fx, y_ridge - 1, fol[5])
            c.px(fx + sign, y_ridge - 1, org[4])
            c.px(fx, y_ridge, tel[4])

        # Front drip-eave round end-tiles (수막새/암막새 row) + upturned flying eave tips
        ex0 = x_left
        ex1 = x_right
        c.hline(ex0 - 1, ex1 + 1, y_eave - 1, fol[0])
        c.hline(ex0, ex1, y_eave, fol[0])
        c.hline(ex0 + 1, ex1 - 1, y_eave + 1, dwd[0])
        for x in range(ex0, ex1 + 1):
            if (x - ex0) % 3 == 1:
                c.px(x, y_eave, org[4] if is_main and (x - ex0) % 6 == 1 else fol[5])
                c.px(x, y_eave - 1, fol[6])
            else:
                c.px(x, y_eave, fol[2])
        # Upturned flying corner eave hooks
        c.px(ex0 - 1, y_eave - 2, fol[0])
        c.px(ex0, y_eave - 2, fol[6])
        c.px(ex0 - 1, y_eave - 1, org[4])
        c.px(ex1 + 1, y_eave - 2, fol[0])
        c.px(ex1, y_eave - 2, fol[5])
        c.px(ex1 + 1, y_eave - 1, org[3])

    # --- Four Crimson Lacquered Wooden Pillars & Carved Granite Drum Bases ---
    # Outer left: x=6..10 (y=24..56), Inner left: x=22..27 (y=15..59),
    # Inner right: x=52..57 (y=15..59), Outer right: x=69..73 (y=24..56)
    pillars = [
        (6, 10, 25, 55, False),
        (22, 27, 15, 58, True),
        (52, 57, 15, 58, True),
        (69, 73, 25, 55, False),
    ]

    # First draw horizontal carved lintels & dougong brackets across side bays & center bay
    # Side bay lintels (left: x=10..22, right: x=57..69, y=26..33)
    for lx0, lx1 in ((10, 22), (57, 69)):
        # Upper dougong bracket frieze under side roof
        c.rect(lx0, 25, lx1, 28, dwd[0])
        for bx in range(lx0 + 1, lx1, 4):
            c.rect(bx, 26, min(lx1 - 1, bx + 1), 27, org[4])
            c.px(bx, 26, org[5])
        # Painted green/gold architrave beam (額枋)
        c.rect(lx0, 29, lx1, 33, dwd[0])
        c.hline(lx0 + 1, lx1 - 1, 29, red[4])
        c.hline(lx0 + 1, lx1 - 1, 30, tel[3])
        c.hline(lx0 + 1, lx1 - 1, 31, fol[3])
        c.hline(lx0 + 1, lx1 - 1, 32, mpl[2])
        for fx in range(lx0 + 2, lx1 - 1, 3):
            c.px(fx, 30, org[4])
        # Carved openwork corner sparrow-braces (雀替) under beam ends
        c.rect(lx0 + 1, 33, lx0 + 3, 35, mpl[1])
        c.px(lx0 + 1, 34, red[3])
        c.rect(lx1 - 3, 33, lx1 - 1, 35, mpl[1])
        c.px(lx1 - 2, 34, red[2])

    # Central Grand Lintel Beams & Multi-Cluster Dougong Brackets (x=27..52, y=15..30)
    c.rect(27, 15, 52, 30, dwd[0])
    # Upper dougong bracket tier (y=16..19)
    for bx in range(28, 52, 4):
        c.rect(bx, 16, min(51, bx + 2), 18, mpl[2])
        c.hline(bx, min(51, bx + 2), 16, org[5])
        c.px(bx + 1, 17, tel[4])
    # Upper vermilion tie-beam (y=19..21)
    c.hline(28, 51, 19, red[4])
    c.hline(28, 51, 20, mpl[3])
    # Decorative jade-and-gold lattice panel behind plaque (y=21..25)
    c.rect(28, 21, 51, 25, fol[2])
    for lx in range(28, 52, 2):
        c.px(lx, 22, tel[4])
        c.px(lx + 1 if lx + 1 <= 51 else lx, 24, org[3])
    # Main lower grand architrave beam (大額枋, y=26..29)
    c.hline(28, 51, 26, org[4])
    c.hline(28, 51, 27, red[3])
    c.hline(28, 51, 28, mpl[3])
    for px_d in range(30, 50, 4):
        c.px(px_d, 27, tel[4])
        c.px(px_d + 1, 27, org[5])
    # Carved crimson/gold sparrow-braces (雀替) flanking central walkthrough opening (y=30..33)
    c.rect(28, 30, 32, 32, dwd[0])
    c.rect(28, 30, 31, 31, red[3])
    c.px(29, 30, org[4])
    c.px(28, 33, dwd[0])
    c.rect(47, 30, 51, 32, dwd[0])
    c.rect(48, 30, 51, 31, red[2])
    c.px(50, 30, org[4])
    c.px(51, 33, dwd[0])

    # --- Render the 4 Vermilion Columns & Carved Stone Drum Plinths ---
    for x0, x1, y_top, y_bot, is_main in pillars:
        w_p = x1 - x0 + 1
        # Cylindrical crimson lacquer shaft
        for y in range(y_top, y_bot - 6):
            c.px(x0, y, dwd[0])
            c.px(x1, y, dwd[0])
            if w_p == 6:
                c.px(x0 + 1, y, red[3])
                c.px(x0 + 2, y, red[4])  # crisp top-left lacquer specular highlight
                c.px(x0 + 3, y, mpl[3])
                c.px(x0 + 4, y, mpl[1])
            else:
                c.px(x0 + 1, y, red[4])
                c.px(x0 + 2, y, mpl[3])
                c.px(x0 + 3, y, mpl[1])
        # Gold-banded collar ring near top & base of wooden shaft
        for gy in (y_top + 3, y_bot - 8):
            c.hline(x0 + 1, x1 - 1, gy, org[4])
            c.px(x0 + 1, gy, org[5])

        # Carved Granite Drum Base & Stabilizing Stone Drums (抱鼓石)
        by0 = y_bot - 6
        c.rect(x0 - 1, by0, x1 + 1, y_bot, stn[0])
        # 3/4 top collar of granite plinth
        c.hline(x0, x1, by0 + 1, wht[5])
        c.hline(x0, x1, by0 + 2, stn[5])
        # Chiseled vertical granite drum front
        for yy in range(by0 + 3, y_bot):
            c.px(x0, yy, stn[4])
            for xx in range(x0 + 1, x1):
                c.px(xx, yy, stn[5] if xx <= (x0 + x1) // 2 else stn[3])
            c.px(x1, yy, stn[2])
        # Flanking carved stone stabilizing brackets on main pillars
        if is_main:
            # Front-protruding carved drum stone (抱鼓石) centered on pillar front
            dx0, dx1 = x0 + 1, x1 - 1
            c.rect(dx0, y_bot - 4, dx1, y_bot + 2, stn[0])
            c.hline(dx0 + 1, dx1 - 1, y_bot - 3, wht[5])
            c.rect(dx0 + 1, y_bot - 2, dx1 - 1, y_bot + 1, stn[4])
            c.px(dx0 + 1, y_bot - 1, wht[4])
            c.px(dx1 - 1, y_bot, stn[2])

    # --- Hanging Crimson Silk Gate Lanterns under Left & Right Wing Eaves ---
    for lx in (16, 63):
        c.vline(lx, 33, 35, kur[1])
        c.hline(lx - 1, lx + 1, 35, org[4])
        c.rect(lx - 2, 36, lx + 2, 40, mpl[1])
        c.rect(lx - 1, 36, lx + 1, 39, red[4])
        c.px(lx, 37, org[5])
        c.px(lx, 38, org[4])
        c.hline(lx - 1, lx + 1, 40, org[3])
        c.vline(lx, 41, 43, red[3])

    # --- Grand Sect Nameplate Plaque (匾額) Centered at x=33..46, y=18..26 ---
    c.rect(33, 18, 46, 26, dwd[0])
    c.frame(34, 19, 45, 25, org[4])
    c.px(34, 19, org[5])
    c.hline(35, 44, 19, org[5])
    c.rect(35, 20, 44, 24, nav[0])
    # 3 crisp golden calligraphy characters on plaque (e.g. 天劍門 / 武林盟 style strokes)
    for cx_ch in (36, 39, 42):
        c.px(cx_ch, 21, org[5])
        c.px(cx_ch + 1, 21, org[4])
        c.px(cx_ch, 22, cha[7])
        c.px(cx_ch + 1, 23, org[5])
        c.px(cx_ch, 23, org[3])

    # --- Three-Tiered Glazed Emerald-Green Roofs (Wings first, then towering Main Roof) ---
    draw_green_roof(2, 23, 15, 24, is_main=False)
    draw_green_roof(56, 77, 15, 24, is_main=False)
    draw_green_roof(17, 62, 4, 15, is_main=True)

    # Central Golden Flaming Pearl Finial (寶珠) atop the main roof ridge (x=38..41, y=1..4)
    c.rect(38, 1, 41, 4, dwd[0])
    c.rect(39, 1, 40, 3, org[5])
    c.px(39, 1, wht[6])
    c.px(40, 3, org[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-gat-lion — 32x48px (2x3, Class A)
# 산문 수호 대형 화강암 석사자상 — Majestic carved granite guardian lion
# statue perched on an ornate stone pedestal.
# ---------------------------------------------------------------------------
def make_gat_lion() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    wht = R["white"]
    mos = R["moss"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 13.0, 2.5, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Ornate Waisted Sumeru Granite Pedestal (須彌座, x=4..27, y=31..45) ---
    # Lower stepped plinth (y=41..45)
    c.rect(4, 41, 27, 45, stn[0])
    c.hline(5, 26, 41, wht[4])  # 3/4 narrow step lip
    c.rect(5, 42, 26, 44, stn[3])
    c.rect(5, 42, 14, 44, stn[4])
    c.hline(5, 26, 44, stn[1])
    # Subtle moss in lower stone crevices
    c.px(6, 44, mos[2])
    c.px(7, 43, mos[3])
    c.px(24, 44, mos[2])

    # Recessed carved waist panel (束腰, x=6..25, y=37..40)
    c.rect(6, 37, 25, 40, stn[0])
    c.rect(7, 37, 24, 40, stn[1])
    c.frame(8, 38, 23, 39, stn[3])
    for lx in range(10, 22, 3):
        c.px(lx, 38, stn[5])
        c.px(lx + 1, 39, stn[2])

    # Upper lotus-petal platform slab (3/4 top surface y=31..34 + carved cornice y=35..36)
    c.rect(4, 31, 27, 36, stn[0])
    c.rect(5, 32, 26, 34, stn[5])
    c.hline(5, 25, 32, wht[5])
    c.hline(5, 18, 33, wht[4])
    # Carved downward lotus-petal relief row on cornice (y=35..36)
    for px_l in range(5, 26):
        is_petal = (px_l - 5) % 3 != 2
        c.px(px_l, 35, stn[4] if is_petal else stn[1])
        c.px(px_l, 36, stn[3] if is_petal else stn[1])

    # Cast shadow of lion body & paws on top of pedestal
    c.hline(8, 23, 33, stn[2])

    # --- Seated Granite Guardian Lion (石獅, x=6..25, y=3..33) ---
    # Curled stone haunches & thick spiral tail on right-rear (x=21..26, y=20..32)
    c.rect(20, 21, 25, 32, stn[0])
    c.rect(21, 22, 24, 31, stn[3])
    c.vline(21, 22, 30, stn[4])
    # Upward-curling fluffy stone tail tip on right flank (x=24..27, y=22..28)
    c.rect(24, 23, 26, 28, stn[0])
    c.px(25, 24, stn[4])
    c.px(25, 25, stn[3])
    c.px(25, 26, stn[2])

    # Torso & broad muscular chest (x=8..22, y=16..31)
    c.rect(8, 16, 22, 31, stn[0])
    for y in range(17, 31):
        for x in range(9, 22):
            if x <= 12:
                col = stn[5]
            elif x <= 17:
                col = stn[4]
            elif x <= 19:
                col = stn[3]
            else:
                col = stn[2]
            c.px(x, y, col)
    # Central chest muscular cleft & highlights
    c.rect(11, 18, 14, 23, wht[4])
    c.vline(15, 19, 25, stn[2])
    c.rect(16, 19, 18, 23, stn[4])

    # Carved collar band & round stone/bronze tassel bell across chest (y=17..20)
    c.hline(9, 21, 17, red[2])
    c.hline(10, 20, 18, red[3])
    # Central chest bell
    c.rect(14, 18, 16, 20, org[4])
    c.px(14, 18, org[5])
    c.px(15, 20, org[2])

    # Right Front Leg (viewer's right, x=18..22, y=22..33) planted firmly on pedestal
    c.rect(18, 22, 22, 33, stn[0])
    c.vline(19, 22, 31, stn[4])
    c.vline(20, 22, 31, stn[3])
    c.vline(21, 22, 31, stn[2])
    # Heavy stone claws on right paw
    c.rect(17, 31, 22, 33, stn[0])
    c.px(18, 32, wht[4])
    c.px(19, 32, stn[4])
    c.px(20, 32, stn[1])
    c.px(21, 32, stn[3])

    # Left Front Leg (viewer's left, x=7..12, y=21..29) raised onto Carved Brocade Ball (绣球)
    c.rect(7, 21, 12, 28, stn[0])
    c.vline(8, 22, 27, wht[5])
    c.vline(9, 22, 27, stn[5])
    c.vline(10, 22, 27, stn[4])
    c.vline(11, 22, 27, stn[3])
    # Carved openwork granite brocade ball under left paw (x=6..12, y=27..33)
    c.ellipse(9.0, 30.0, 3.2, 3.0, stn[0])
    c.ellipse(9.0, 30.0, 2.2, 2.0, stn[4])
    c.px(8, 29, wht[5])
    c.px(9, 29, stn[5])
    c.px(9, 30, stn[1])  # openwork lattice hole
    c.px(10, 31, stn[2])
    # Lion claws gripping top of ball
    c.hline(7, 11, 27, wht[5])
    c.px(8, 28, stn[2])
    c.px(10, 28, stn[2])

    # --- Large Fierce Guardian Lion Head & Spiral Mane Curls (x=6..24, y=3..17) ---
    c.ellipse(15.0, 10.0, 9.2, 7.0, stn[0])
    c.ellipse(15.0, 10.0, 8.0, 5.8, stn[4])

    # Flared stone ears sticking out at top-left & top-right
    c.rect(6, 5, 9, 8, stn[0])
    c.rect(7, 6, 8, 7, wht[5])
    c.rect(21, 5, 24, 8, stn[0])
    c.rect(22, 6, 23, 7, stn[3])

    # Tightly coiled spiral mane bumps (螺髮) across 3/4 crown & side cheeks
    mane_curls = [
        (10, 4, True), (13, 4, True), (16, 4, True), (19, 4, False),
        (8, 8, True), (21, 8, False), (7, 11, True), (22, 11, False),
        (8, 14, True), (21, 14, False),
    ]
    for mx, my, bright in mane_curls:
        c.rect(mx, my, mx + 1, my + 1, wht[5] if bright else stn[4])
        c.px(mx + 1, my + 1, stn[2] if bright else stn[1])

    # Bulging fierce brow ridge (y=7..8) & glaring recessed stone eyes (y=9..10)
    c.hline(10, 19, 7, wht[5])
    c.hline(10, 14, 8, wht[4])
    c.hline(16, 20, 8, stn[5])
    # Left & right deep-set eyes with stone pupils
    c.rect(10, 9, 12, 10, stn[0])
    c.px(11, 9, wht[6])
    c.rect(18, 9, 20, 10, stn[0])
    c.px(18, 9, wht[5])

    # Broad flat guardian-lion nose bridge & flared nostrils (x=13..17, y=9..12)
    c.rect(13, 9, 17, 12, stn[5])
    c.hline(13, 16, 9, wht[5])
    c.hline(13, 17, 11, wht[4])
    c.px(13, 12, stn[1])
    c.px(17, 12, stn[1])

    # Wide roaring open jaws with chiseled stone fangs (x=10..20, y=13..16)
    c.rect(10, 13, 20, 16, stn[0])
    c.rect(11, 13, 19, 15, pav[0])
    # Upper & lower sharp stone fangs
    c.px(11, 13, wht[6])
    c.px(19, 13, wht[4])
    c.px(12, 15, wht[5])
    c.px(18, 15, stn[5])
    # Rolled stone tongue / pearl inside mouth
    c.rect(14, 14, 16, 15, stn[3])
    c.px(14, 14, stn[5])
    # Chiseled lower jaw beard curls (y=16)
    c.hline(11, 19, 16, stn[4])
    c.px(12, 16, wht[4])
    c.px(15, 16, wht[4])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-gat-stel — 32x64px (2x4, Class A)
# 거북 받침(귀부) 문파 창립 대형 석비 — Tall inscribed granite stele carried
# on the back of a carved stone tortoise.
# ---------------------------------------------------------------------------
def make_gat_stel() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    kaw = R["kawara"]
    wht = R["white"]
    mos = R["moss"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(15.5, 60.0, 13.5, 2.6, kur[0])
    c.hline(4, 27, 62, kur[1])

    # --- Stepped Granite Foundation Plinth (x=3..28, y=52..60) ---
    c.rect(3, 52, 28, 60, stn[0])
    # 3/4 visible stone platform top (y=53..56)
    c.rect(4, 53, 27, 56, stn[4])
    c.hline(4, 26, 53, wht[4])
    c.hline(4, 18, 54, stn[5])
    # Front chiseled riser (y=57..59)
    c.rect(4, 57, 27, 59, stn[2])
    c.rect(4, 57, 14, 58, stn[3])
    for jx in (11, 20):
        c.vline(jx, 57, 59, stn[0])
    # Weathered moss tufts on plinth corners
    c.px(5, 59, mos[2])
    c.px(6, 58, mos[3])
    c.px(25, 59, mos[2])
    c.px(26, 59, mos[1])

    # --- Carved Stone Dragon-Tortoise Base (贔屭 / 귀부, x=5..26, y=38..56) ---
    # Heavy clawed tortoise feet gripping the slab (left & right front + hind hints)
    for fx0, is_l in ((5, True), (22, False)):
        c.rect(fx0, 48, fx0 + 4, 54, stn[0])
        c.rect(fx0 + 1, 49, fx0 + 3, 53, stn[4] if is_l else stn[3])
        c.px(fx0 + 1, 53, wht[5] if is_l else stn[4])
        c.px(fx0 + 3, 53, wht[4] if is_l else stn[4])

    # Domed Hexagonal-Carapace Tortoise Shell (x=6..25, y=39..52)
    c.ellipse(15.5, 45.5, 9.8, 6.2, stn[0])
    c.ellipse(15.5, 45.5, 8.6, 5.0, stn[3])
    c.ellipse(14.5, 44.5, 6.5, 3.8, stn[4])
    # Hexagonal tortoise scute engravings across carapace
    for hx, hy in ((10, 43), (14, 42), (18, 42), (21, 43), (9, 46), (22, 46)):
        c.rect(hx, hy, hx + 2, hy + 2, stn[5] if hx < 16 else stn[3])
        c.px(hx, hy, wht[4] if hx < 16 else stn[4])
        c.px(hx + 2, hy + 2, stn[1])
    # Scalloped carapace rim skirt
    c.hline(8, 23, 50, stn[1])
    for rx in range(8, 24, 2):
        c.px(rx, 49, wht[4] if rx < 16 else stn[4])

    # Carved Stele Saddle Moulding on Tortoise's Back (碑座, x=7..24, y=37..41)
    c.rect(7, 37, 24, 41, stn[0])
    c.hline(8, 23, 38, wht[5])
    c.hline(8, 23, 39, stn[4])
    c.hline(8, 23, 40, stn[2])

    # Protruding Fierce Dragon-Tortoise Head (3/4 forward-left at x=10..20, y=45..56)
    c.rect(10, 46, 20, 55, stn[0])
    c.rect(11, 47, 19, 54, stn[4])
    # Horned dragon brows & glowing stone eyes
    c.hline(11, 18, 47, wht[5])
    c.px(10, 46, wht[4])  # left horn tip
    c.px(20, 46, stn[4])  # right horn tip
    c.px(12, 49, stn[0])
    c.px(12, 48, wht[6])
    c.px(18, 49, stn[0])
    # Snout & open jaws resting forward on plinth
    c.rect(13, 49, 17, 52, stn[5])
    c.px(13, 50, wht[5])
    c.px(14, 51, stn[1])
    c.px(16, 51, stn[1])
    c.hline(12, 18, 53, pav[0])
    c.px(12, 53, wht[5])
    c.px(18, 53, stn[5])
    c.hline(12, 18, 54, stn[3])

    # --- Tall Polished Blue-Grey Granite Stele Tablet (碑身, x=8..23, y=12..38) ---
    c.rect(8, 12, 23, 38, stn[0])
    # 3/4 left thickness plane of stone slab (x=9..10, brightly lit from top-left)
    c.vline(9, 13, 37, wht[5])
    c.vline(10, 13, 37, stn[5])
    # Outer bevel frame around front tablet face (x=11..22, y=13..37)
    c.frame(11, 13, 22, 37, stn[4])
    c.vline(22, 13, 37, stn[2])
    # Deep dark-polished inscribed stone face (x=12..21, y=14..36)
    c.rect(12, 14, 21, 36, kaw[1])
    for y in range(14, 37):
        c.px(12, y, kaw[2])
        c.px(21, y, kaw[0])

    # Crisp vertical columns of engraved founding calligraphy + vermilion master seal
    cols_x = (13, 15, 17, 19)
    for ci, cx_t in enumerate(cols_x):
        y_end = 32 if ci == 0 else (35 if ci in (1, 2) else 30)
        for ty in range(16, y_end, 2):
            if (ty + ci) % 6 != 0:
                c.px(cx_t, ty, con[5] if ci < 2 else con[4])
                if (ty + ci * 3) % 4 == 0 and cx_t + 1 <= 20:
                    c.px(cx_t + 1, ty, kaw[3])
    # Vermilion-rubbed square founder's seal stamp at bottom-left column (x=13..14, y=33..34)
    c.rect(13, 33, 14, 34, red[3])
    c.px(13, 33, red[4])

    # Subtle diagonal weathered crack across right tablet edge
    c.px(21, 23, stn[1])
    c.px(20, 24, kaw[0])
    c.px(19, 25, kaw[3])

    # --- Intertwined Coiled-Dragon Crown (螭首 / 이수, x=6..25, y=2..13) ---
    c.ellipse(15.5, 8.5, 9.6, 6.2, stn[0])
    c.rect(6, 8, 25, 13, stn[0])
    # Inner carved dragon-relief stone mass
    c.ellipse(15.5, 8.5, 8.4, 5.0, stn[4])
    c.rect(7, 8, 24, 12, stn[3])
    # Sunlit 3/4 top arch crest of intertwined dragons
    c.hline(11, 19, 3, wht[5])
    c.hline(9, 21, 4, wht[4])
    # Coiled dragon body ridges wrapping left & right sides
    for ry in (6, 8, 10):
        c.rect(7, ry, 10, ry + 1, wht[4])
        c.px(8, ry + 1, stn[1])
        c.rect(21, ry, 24, ry + 1, stn[4])
        c.px(23, ry + 1, stn[1])
    # Central arched Title Cartouche (篆額, x=13..18, y=5..11)
    c.rect(12, 5, 19, 11, stn[0])
    c.frame(13, 6, 18, 10, wht[4])
    c.rect(14, 7, 17, 9, kaw[1])
    # Bold 2-character seal-script sect emblem inside cartouche
    c.px(14, 7, wht[5])
    c.px(15, 8, con[5])
    c.px(16, 7, con[5])
    c.px(17, 9, wht[4])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-gat-lamp — 16x48px (1x3, Class A)
# 산문 양옆 붉은 홍등 높은 기둥 — Tall timber gateway post hung with glowing
# red silk tassel lantern.
# ---------------------------------------------------------------------------
def make_gat_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stn = R["stone"]
    wht = R["white"]
    dwd = R["darkwood"]
    cha = R["cha"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    stl = R["steel"]

    # Ground contact shadow around stone plinth
    c.ellipse(4.5, 44.5, 4.2, 2.0, kur[0])
    c.hline(2, 8, 46, kur[1])

    # --- Carved Granite Drum Plinth Base (x=1..7, y=37..45) ---
    c.rect(1, 37, 7, 45, stn[0])
    # 3/4 top stone collar (y=38..39)
    c.hline(2, 6, 38, wht[5])
    c.hline(2, 6, 39, stn[5])
    # Chiseled vertical drum facets (y=40..44)
    for y in range(40, 45):
        c.px(2, y, wht[4])
        c.px(3, y, stn[5])
        c.px(4, y, stn[4])
        c.px(5, y, stn[3])
        c.px(6, y, stn[2])

    # --- Tall Lacquered Timber Gateway Post (x=2..5, y=2..38) ---
    c.rect(2, 2, 5, 38, dwd[0])
    # 3/4 carved post finial cap (y=2..5)
    c.rect(3, 2, 4, 3, org[5])
    c.px(3, 2, wht[6])
    c.hline(2, 5, 4, cha[6])
    # Vertical dark-crimson timber shaft with warm lantern bounce light around y=13..24
    for y in range(5, 38):
        in_glow = 13 <= y <= 24
        c.px(2, y, dwd[0])
        c.px(3, y, cha[5] if not in_glow else red[3])
        c.px(4, y, mpl[2] if not in_glow else red[4])
        c.px(5, y, dwd[0])
    # Brass collar bands on post
    for by in (11, 29, 36):
        c.hline(3, 4, by, org[4])

    # --- Cantilevered Horizontal Timber Arm & Carved Cloud Brace (x=2..14, y=5..11) ---
    # Diagonal carved wooden strut brace (x=5..9, y=8..12)
    c.line(5, 12, 9, 8, dwd[0])
    c.line(5, 11, 8, 8, cha[5])
    c.px(6, 11, mpl[3])
    # Horizontal arm beam (x=2..14, y=6..8)
    c.rect(2, 6, 14, 8, dwd[0])
    c.hline(3, 13, 6, cha[6])  # 3/4 top edge of arm
    c.hline(3, 13, 7, mpl[3])  # crimson-lacquered front face
    # Upturned bronze dragon-scroll finial at right tip (x=13..15, y=4..7)
    c.rect(13, 4, 14, 6, dwd[0])
    c.px(14, 4, org[5])
    c.px(13, 5, org[4])
    c.px(14, 5, org[3])

    # Iron hanging chain at x=10, y=8..11
    c.vline(10, 8, 11, stl[2])
    c.px(10, 9, stl[5])

    # --- Glowing Red Silk Tassel Palace Lantern (紅燈, x=6..14, y=11..34) ---
    # Upper carved darkwood & gold cap (x=8..12, y=11..12)
    c.rect(8, 11, 12, 12, dwd[0])
    c.hline(9, 11, 11, org[5])
    c.hline(8, 12, 12, org[3])

    # Plump ribbed crimson silk lantern body (x=6..14, y=13..23)
    c.ellipse(10.0, 18.0, 4.4, 5.4, mpl[0])
    for y in range(13, 24):
        dy = abs(y - 18.0) / 5.2
        half_w = int(round(3.8 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        for x in range(10 - half_w, 10 + half_w + 1):
            dist = math.hypot((x - 9.6) / 3.6, (y - 17.6) / 4.8)
            if dist < 0.34:
                col = org[5]  # incandescent inner candle flame core
            elif dist < 0.56:
                col = org[4]
            elif dist < 0.78:
                col = red[4]
            elif dist < 0.96:
                col = red[3]
            else:
                col = mpl[3]
            # Vertical curved dark-silk wireframe rib down middle-sides
            if x in (8, 12) and 14 <= y <= 22 and dist >= 0.48:
                col = red[2] if x == 8 else mpl[2]
            c.px(x, y, col)
    # Hot white-gold flame wick pinpoint at heart of lantern
    c.px(10, 17, wht[6])
    c.px(9, 17, org[5])

    # Lower gold-trimmed lantern collar (x=8..12, y=24..25)
    c.rect(8, 24, 12, 25, dwd[0])
    c.hline(9, 11, 24, org[4])
    c.hline(8, 12, 25, org[3])

    # Braided gold knot & swaying crimson silk fringe tassels (y=26..34)
    c.px(10, 26, org[5])
    c.px(10, 27, red[4])
    # Side mini-tassels
    c.vline(8, 26, 29, red[2])
    c.vline(12, 26, 29, mpl[2])
    # Main central flowing crimson tassel
    c.vline(9, 28, 32, red[3])
    c.vline(10, 28, 34, red[4])
    c.vline(11, 28, 33, mpl[3])
    c.px(10, 34, mpl[2])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-gat-post — 32x48px (2x3, Class A)
# 문파 경계 표지석·검흔 바위 — Tall natural cliff boulder slashed cleanly by
# an ancient sword-qi inscription.
# ---------------------------------------------------------------------------
def make_gat_post() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    pav = R["pavement"]
    kaw = R["kawara"]
    wht = R["white"]
    ink = R["ink"]
    mos = R["moss"]
    fol = R["foliage"]
    red = R["red"]
    mpl = R["maple"]

    # Ground contact shadow
    c.ellipse(15.5, 43.5, 13.5, 3.0, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Towering Natural Crag Monolith Silhouette (x=5..26, y=2..44) ---
    # Build natural faceted cliff widths row-by-row with a slight upper-right offset
    # above the diagonal sword-qi slash (as if the severed peak shifted 1px!)
    for y in range(2, 45):
        if y < 6:
            xl, xr = 12 - (y - 2), 20 + (y - 2)
        elif y < 14:
            xl, xr = 8 - (y - 6) // 3, 23 + (y - 6) // 4
        elif y < 30:
            xl, xr = 6, 25
        else:
            xl, xr = 4 + (y - 30) // 6, 27 - (y - 30) // 7

        # Sword-qi diagonal plane equation: y_slash(x) = 37 - x * 1.15
        for x in range(xl, xr + 1):
            y_sl = 37.0 - x * 1.15
            # Shift upper-right severed cap 1px right for unmistakable cleaved silhouette
            xx = x + (1 if y < y_sl - 1.0 and y < 18 else 0)
            if xx == xl or xx == xr + (1 if y < y_sl - 1.0 and y < 18 else 0) or y == 2 or y == 44:
                c.px(xx, y, stn[0])
            else:
                # Chiseled angular cliff rock planes (top-left lit, right shadowed)
                if y < 9 and xx < 18:
                    col = wht[4] if xx < 14 else stn[5]
                elif xx < 10:
                    col = stn[5] if (y // 4 + xx) % 3 != 0 else wht[4]
                elif xx < 18:
                    col = stn[4] if (y // 5) % 2 == 0 else pav[4]
                elif xx < 22:
                    col = stn[3] if (y // 3 + xx) % 2 == 0 else pav[2]
                else:
                    col = stn[2] if y < 28 else stn[1]
                c.px(xx, y, col)

    # Top 3/4 peak ridge facets (y=3..8)
    c.hline(12, 16, 3, wht[5])
    c.hline(10, 17, 4, wht[4])
    c.line(15, 5, 13, 12, stn[5])
    c.line(19, 8, 21, 18, stn[2])

    # Secondary jagged lower rock shoulders & cleaved stone fragments at base
    # Left shoulder boulder (x=3..10, y=31..44)
    c.rect(3, 33, 10, 44, stn[0])
    c.rect(4, 34, 9, 43, stn[4])
    c.hline(4, 8, 34, wht[4])
    c.vline(9, 35, 43, stn[2])
    # Right cleaved stone wedge fallen at base (x=22..28, y=35..44)
    c.rect(22, 36, 28, 44, stn[0])
    c.rect(23, 37, 27, 43, stn[3])
    c.hline(23, 26, 37, stn[5])
    c.vline(27, 38, 43, stn[1])

    # --- Engraved Vermilion Sect Boundary Inscription (劍門界 / 禁 strokes) ---
    # Vertical carved characters on flat central rock face (x=12..17, y=13..35)
    # Character 1 (top, y=13..19)
    c.hline(13, 17, 13, mpl[2])
    c.hline(12, 17, 15, red[3])
    c.vline(15, 13, 19, red[4])
    c.px(13, 17, red[3])
    c.px(17, 17, mpl[3])
    c.hline(13, 17, 19, red[2])
    # Character 2 (middle, y=21..27 — cleaved right through by the sword slash!)
    c.frame(13, 21, 17, 24, red[3])
    c.vline(15, 21, 27, red[4])
    c.px(13, 26, red[3])
    c.px(17, 26, mpl[2])
    # Character 3 (lower, y=29..35)
    c.hline(13, 17, 29, red[3])
    c.vline(14, 29, 34, red[4])
    c.vline(16, 29, 35, mpl[3])
    c.hline(12, 17, 32, red[3])

    # --- Ancient Grandmaster Sword-Qi Slash (劍痕, razor-straight diagonal cleft) ---
    # Drawn AFTER rock & characters so it slices cleanly through both stone and calligraphy!
    c.line(26, 6, 6, 30, ink[0])
    c.line(26, 7, 7, 30, kaw[0])
    # Bright razor-sharp sunlit stone bevel along lower cut lip
    c.line(25, 8, 7, 31, wht[5])
    c.px(18, 17, wht[6])
    c.px(15, 20, wht[6])
    c.px(12, 24, wht[6])
    # Upper shadowed lip of sword gash
    c.line(25, 5, 6, 29, stn[1])

    # Mountain moss patches & grass tufts growing in rock shelves & base
    for mx, my in ((5, 33), (6, 33), (8, 43), (9, 42), (21, 43), (23, 36), (24, 36)):
        c.px(mx, my, mos[3])
        c.px(mx, my + 1, mos[1])
    c.px(4, 43, fol[3])
    c.px(27, 43, fol[2])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-gat-post2 — 48x32px (3x2, Class A)
# 방문객 말 매는 나무 마주(말뚝)·물통 — Sturdy timber hitching rail beside a
# stone watering trough for visitors' horses.
# ---------------------------------------------------------------------------
def make_gat_post2() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    wht = R["white"]
    dwd = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    strw = R["straw"]
    stl = R["steel"]
    gls = R["glass"]
    mos = R["moss"]

    # Ground contact shadows under hitching posts & stone trough
    c.ellipse(6.0, 27.5, 4.5, 2.0, kur[0])
    c.ellipse(25.0, 27.5, 4.5, 2.0, kur[0])
    c.hline(6, 25, 28, kur[1])  # subtle cast shadow bar from overhead crossbar
    c.ellipse(37.5, 28.0, 8.5, 2.5, kur[0])

    # --- Left & Right Hitching Rail Stone Collars & Vertical Hardwood Posts ---
    post_xs = (4, 23)
    for px0 in post_xs:
        # Low chiseled granite collar block (y=23..28)
        c.rect(px0 - 1, 23, px0 + 5, 28, stn[0])
        c.hline(px0, px0 + 4, 24, wht[4])
        c.rect(px0, 25, px0 + 4, 27, stn[3])
        c.px(px0, 25, stn[5])
        c.px(px0 + 1, 25, stn[4])

        # Sturdy vertical hardwood post (x=px0..px0+4, y=3..24)
        c.rect(px0, 6, px0 + 4, 24, dwd[0])
        for y in range(7, 24):
            c.px(px0 + 1, y, cha[6])
            c.px(px0 + 2, y, cha[4])
            c.px(px0 + 3, y, cha[2])

        # Traditional carved lotus/Cloud馬樁頭 finial cap (y=2..6)
        c.rect(px0, 2, px0 + 4, 6, dwd[0])
        c.px(px0, 2, None)
        c.px(px0 + 4, 2, None)
        c.hline(px0 + 1, px0 + 3, 3, cha[7])
        c.hline(px0 + 1, px0 + 3, 4, cha[5])
        c.hline(px0, px0 + 4, 5, dwd[1])  # carved neck groove

    # --- Horizontal Timber Hitching Crossbar (x=1..29, y=10..14) ---
    c.rect(1, 10, 29, 14, dwd[0])
    # 3/4 sunlit top plane of hitching rail
    c.hline(2, 28, 11, cha[7])
    # Front vertical face of hitching rail with wood grain
    c.hline(2, 28, 12, cha[5])
    c.hline(2, 28, 13, cha[3])
    for gx in (7, 12, 19, 24):
        c.px(gx, 12, cha[4])
    # Forged iron tie-rings mounted on posts below crossbar (y=16..18)
    for rx in (6, 25):
        c.frame(rx - 1, 16, rx + 1, 18, stl[1])
        c.px(rx - 1, 16, stl[5])
        c.px(rx, 16, stl[4])

    # Coiled Hemp Horse-Tether Rope wrapped around crossbar (x=13..17, y=10..23)
    for cx_r in range(13, 18):
        c.px(cx_r, 10, strw[1])
        c.px(cx_r, 11, strw[5] if cx_r % 2 == 1 else strw[4])
        c.px(cx_r, 12, strw[4] if cx_r % 2 == 1 else strw[3])
        c.px(cx_r, 13, strw[2])
        c.px(cx_r, 14, strw[1])
    # Knot & dangling hemp lead rope swaying gently down
    c.rect(14, 14, 16, 16, strw[3])
    c.px(14, 15, strw[5])
    for ry, rx_off in enumerate((15, 15, 16, 16, 16, 15, 15), start=17):
        c.px(rx_off - 1, ry, dwd[0])
        c.px(rx_off, ry, strw[4] if ry % 2 == 0 else strw[3])
        c.px(rx_off + 1, ry, dwd[1])
    c.px(15, 24, strw[2])

    # --- Chiseled Granite Horse Watering Trough (石水槽, x=30..45, y=14..28) ---
    c.rect(30, 14, 45, 28, stn[0])
    # 3/4 Top stone rim of rectangular basin (y=15..20)
    c.rect(31, 15, 44, 20, stn[5])
    c.hline(31, 44, 15, wht[5])
    c.vline(31, 15, 20, wht[4])
    c.hline(31, 44, 20, wht[4])  # front rim top bevel

    # Clear cool mountain spring water filling interior (x=33..42, y=16..19)
    c.rect(33, 16, 42, 19, gls[3])
    c.hline(33, 42, 16, gls[1])  # inner back stone wall shadow on water
    c.hline(33, 41, 17, gls[4])
    c.hline(34, 42, 18, gls[5])
    # Crisp specular water ripple glints
    c.hline(35, 38, 17, wht[6])
    c.px(39, 18, gls[6])
    c.px(34, 19, gls[4])

    # Rough-chiseled granite front & side faces of trough (y=21..27)
    for y in range(21, 28):
        for x in range(31, 45):
            if x <= 33:
                col = stn[4]
            elif x <= 41:
                col = stn[3] if (x + y) % 4 != 0 else stn[2]
            else:
                col = stn[2] if y < 25 else stn[1]
            c.px(x, y, col)
    # Horizontal chisel band & damp moss near bottom of trough
    c.hline(32, 43, 24, stn[2])
    c.px(32, 27, mos[3])
    c.px(33, 27, mos[2])
    c.px(42, 27, mos[2])
    c.px(43, 26, mos[1])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-gat-bell — 32x32px (2x2, Class A)
# 산문 비상 경보 소형 쇠종·방패대 — Guard post wooden rack holding a bronze
# alarm bell and rattan shields.
# ---------------------------------------------------------------------------
def make_gat_bell() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    kaw = R["kawara"]
    dwd = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    strw = R["straw"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(15.5, 28.5, 13.5, 2.2, kur[0])
    c.hline(4, 27, 30, kur[1])

    # --- Sturdy Guard-Post Timber Frame & Lower Shield Rack ---
    # 3/4 Sleeper feet (left x=3..6, right x=25..28, y=23..29)
    for sx in (3, 25):
        c.rect(sx, 23, sx + 3, 29, dwd[0])
        c.rect(sx + 1, 24, sx + 2, 26, cha[5])
        c.px(sx + 1, 24, cha[7])
        c.rect(sx + 1, 27, sx + 2, 28, cha[3])

    # Lower horizontal rack rail supporting shields (x=6..25, y=24..26)
    c.rect(6, 24, 25, 26, dwd[0])
    c.hline(7, 24, 25, flw[3])

    # Left & Right vertical crimson-lacquered frame posts (x=4..6 and x=25..27, y=6..24)
    for px0 in (4, 25):
        c.rect(px0, 6, px0 + 2, 24, dwd[0])
        c.vline(px0 + 1, 7, 23, mpl[3] if px0 == 4 else mpl[2])
        c.px(px0 + 1, 8, org[4])

    # Under-roof main suspension beam (x=6..25, y=7..9)
    c.rect(6, 7, 25, 9, dwd[0])
    c.hline(7, 24, 8, cha[5])

    # --- Small Overhanging Grey-Tiled Canopy Rooflet (x=2..29, y=1..7) ---
    c.rect(4, 1, 27, 3, kaw[0])
    c.hline(5, 26, 2, kaw[6])  # sunlit main ridge
    c.px(4, 1, kaw[5])         # upturned ridge finials
    c.px(27, 1, kaw[4])
    for y in range(3, 7):
        xl = 4 - (y - 3) // 2
        xr = 27 + (y - 3) // 2
        c.hline(xl, xr, y, kaw[0])
        for x in range(xl + 1, xr):
            rib = (x - xl) % 3 == 1
            c.px(x, y, (kaw[5] if x < 16 else kaw[4]) if rib else (kaw[2] if x < 16 else kaw[1]))
    # Eave drip-tile dots at y=6
    for x in range(3, 29, 3):
        c.px(x, 6, kaw[5])

    # --- Suspended Cast-Bronze Sect Alarm Bell (警鐘, x=7..16, y=9..19) ---
    # Bronze dragon hanger loop (蒲牢)
    c.rect(11, 9, 12, 10, org[4])
    c.px(11, 9, org[5])
    # Domed bronze bell shoulder & body (x=8..15, y=11..17)
    c.rect(9, 11, 14, 12, dwd[0])
    c.hline(10, 13, 11, org[5])
    c.rect(8, 12, 15, 17, dwd[0])
    for y in range(12, 18):
        c.px(9, y, org[4])
        c.px(10, y, org[5])  # bright metallic specular highlight
        c.px(11, y, cha[6])
        c.px(12, y, org[3])
        c.px(13, y, cha[4])
        c.px(14, y, cha[2])
    # Raised bronze stud band (乳釘) & horizontal casting ring
    c.hline(9, 14, 15, org[4])
    c.px(10, 13, wht_gold := R["cha"][7])
    c.px(13, 13, org[4])
    # Flared bronze bell rim skirt (x=7..16, y=17..19)
    c.rect(7, 17, 16, 19, dwd[0])
    c.hline(8, 15, 18, org[4])
    c.px(8, 18, wht_gold)
    c.px(9, 18, org[5])
    c.px(15, 18, cha[3])

    # Hanging wooden striker mallet (撞木) on red silk cord (x=18..20, y=9..17)
    c.vline(19, 9, 13, red[3])
    c.rect(18, 14, 20, 16, dwd[0])
    c.px(18, 15, cha[6])
    c.px(19, 15, cha[4])
    c.px(19, 17, red[4])

    # --- Two Round Woven Rattan Guard Shields (藤牌) on Lower/Right Rack ---
    def draw_rattan_shield(cx: float, cy: float, rx: float, ry: float) -> None:
        c.ellipse(cx, cy, rx + 0.9, ry + 0.9, dwd[0])
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    dist = math.sqrt(r2)
                    lit = (dx + dy) < 0.1
                    if dist > 0.78:
                        # Crimson-painted outer rattan rim band
                        col = red[3] if lit else mpl[2]
                    elif 0.44 < dist <= 0.58:
                        # Coiled dark/light concentric cane weave ring
                        col = cha[4] if ((x + y) % 2 == 0) else strw[4]
                    else:
                        col = (cha[7] if (x + y) % 2 == 0 else cha[5]) if lit else (cha[5] if (x + y) % 2 == 0 else cha[3])
                    c.px(x, y, col)
        # Central domed forged-iron/brass shield boss
        bx, by = int(round(cx)), int(round(cy))
        c.rect(bx - 1, by - 1, bx + 1, by + 1, stl[2])
        c.px(bx - 1, by - 1, stl[6])
        c.px(bx, by - 1, org[5])
        c.px(bx, by, org[4])

    # Secondary rattan shield tucked behind on left-center (cx=12.0, cy=24.0)
    draw_rattan_shield(12.0, 24.0, 4.2, 4.0)
    # Primary rattan shield leaning prominently on right-front (cx=20.5, cy=22.5)
    draw_rattan_shield(20.5, 22.5, 5.2, 5.0)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-gat-wall — 64x32px (4x2, Class A)
# 기와 얹은 문파 외곽 백회 담장 구간 — Whitewashed sect perimeter wall capped
# with dark grey curved clay roof tiles.
# ---------------------------------------------------------------------------
def make_gat_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stn = R["stone"]
    pav = R["pavement"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    ink = R["ink"]
    mos = R["moss"]

    # Ground contact shadow band along entire 64px base
    c.hline(0, 63, 30, kur[0])
    c.hline(0, 63, 31, kur[1])

    # --- Lower Chiseled Granite Plinth Foundation (石基, x=0..63, y=23..29) ---
    c.rect(0, 23, 63, 29, stn[0])
    c.hline(0, 63, 23, stn[5])  # 1px sunlit granite plinth ledge
    for y in range(24, 29):
        course = (y - 24) // 3
        for x in range(0, 64):
            joint = (x + course * 6) % 12 == 0
            if joint or y == 26:
                col = stn[1]
            else:
                blk = (x + course * 6) // 12
                col = stn[4] if (blk + course) % 2 == 0 else pav[3]
                if y == 24 and not joint:
                    col = stn[5] if (blk % 2 == 0) else stn[4]
            c.px(x, y, col)
    # Weathered green moss creeping up granite plinth joints
    for mx in (7, 8, 19, 20, 44, 45, 55):
        c.px(mx, 28, mos[2])
        if mx % 2 == 0:
            c.px(mx, 27, mos[3])

    # --- Jiangnan/Murim Whitewashed Lime-Plaster Wall Face (白灰牆, x=0..63, y=11..22) ---
    for y in range(11, 23):
        for x in range(0, 64):
            if y == 11:
                col = cwh[0]  # deep cast shadow directly under tile eaves
            elif y == 12:
                col = cwh[2]
            elif y >= 21:
                col = crm[3]  # subtle ground-splash weathering near stone plinth
            else:
                # Crisp bright whitewashed plaster with subtle trowel texture
                if (x * 3 + y * 5) % 19 == 0:
                    col = crm[4]
                elif y <= 16:
                    col = wht[6] if (x + y) % 7 != 0 else wht[5]
                else:
                    col = wht[5] if (x + y) % 5 != 0 else cwh[4]
            c.px(x, y, col)

    # Slim grey-brick structural end pilasters at x=1..4 and x=59..62 (allows seamless tiling too!)
    for px0 in (1, 59):
        c.rect(px0, 11, px0 + 3, 22, kaw[1])
        for py in range(12, 22):
            if py % 2 == 0:
                c.hline(px0 + 1, px0 + 2, py, ibu[4] if py > 12 else ibu[2])
            else:
                c.px(px0 + 1, py, ibu[5])
                c.px(px0 + 2, py, ibu[3])

    # --- Traditional Carved Openwork Clay Lattice Window (漏窗 / 화창, x=24..39, y=13..20) ---
    c.rect(24, 13, 39, 20, kaw[1])
    c.frame(25, 14, 38, 19, ibu[4])
    c.hline(25, 38, 20, wht[4])  # sunlit bottom window sill highlight
    # Dark shaded courtyard void inside openwork lattice
    c.rect(26, 15, 37, 18, ink[0])
    # Geometric interlocking Wuxia begonia / coin fretwork tracery inside window
    c.hline(26, 37, 16, ibu[4])
    c.hline(26, 37, 17, ibu[3])
    for wx in (28, 31, 32, 35):
        c.vline(wx, 15, 18, ibu[4])
    # Punch crisp octagonal fretwork openings
    for ox in (27, 30, 33, 36):
        c.px(ox, 16, ink[0])
        c.px(ox, 17, ink[0])

    # --- 3/4 Sloped Dark Blue-Grey Curved Clay Roof Tile Coping (青瓦壓頂, x=0..63, y=2..11) ---
    # Raised horizontal main ridge (용마루, y=2..4)
    c.rect(0, 2, 63, 4, kaw[0])
    c.hline(1, 62, 2, kaw[6])
    c.hline(1, 62, 3, ibu[4])
    for rx in range(2, 62, 4):
        c.px(rx, 3, kaw[7])
    # Upturned ridge end caps so section looks finished standalone AND aligns side-by-side
    for ex in (0, 1, 62, 63):
        c.px(ex, 1, kaw[0])
    c.px(1, 1, kaw[6])
    c.px(62, 1, kaw[5])

    # 3/4 visible front-sloping curved bamboo-rib clay tiles (y=4..9)
    for y in range(4, 10):
        for x in range(0, 64):
            rib = x % 4 == 1
            rib_r = x % 4 == 2
            if rib:
                col = kaw[6] if y < 7 else kaw[5]
            elif rib_r:
                col = kaw[4] if y < 7 else kaw[3]
            else:
                col = kaw[2] if y % 3 != 0 else kaw[1]
            c.px(x, y, col)
    c.vline(0, 4, 10, kaw[0])
    c.vline(63, 4, 10, kaw[0])

    # Scalloped circular drip-eave end-tiles (수막새 row at y=10)
    c.hline(0, 63, 10, kaw[0])
    for x in range(1, 63):
        if x % 4 in (1, 2):
            c.px(x, 10, kaw[5] if x % 4 == 1 else ibu[4])
            c.px(x, 9, kaw[6] if x % 4 == 1 else kaw[4])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-gat-stair — 48x32px (3x2, Class C, decal)
# 산문 돌계단 중앙 용조각 어도(바닥) — Walkable carved pale granite
# imperial-style dragon relief center stone ramp.
# ---------------------------------------------------------------------------
def make_gat_stair() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Class C walkable full-footprint stone stair + central dragon relief ramp (48x32)
    c.rect(0, 0, 47, 31, stn[0])

    # --- Flanking Ascending Granite Stair Treads (left x=0..6, right x=41..47, 4 steps) ---
    for step_idx in range(4):
        sy0 = step_idx * 8
        sy1 = sy0 + 7
        for sx0, sx1, is_left in ((0, 6, True), (41, 47, False)):
            # Outer chiseled border
            c.vline(sx0 if is_left else sx1, sy0, sy1, stn[0])
            # 3/4 horizontal tread top plane (5px deep: sy0..sy0+4)
            tx0 = sx0 + (1 if is_left else 0)
            tx1 = sx1 - (0 if is_left else 1)
            c.rect(tx0, sy0, tx1, sy0 + 4, stn[5] if is_left else con[4])
            c.hline(tx0, tx1, sy0, wht[5] if is_left else wht[4])  # sunlit front/back tread lip
            c.hline(tx0, tx1, sy0 + 4, wht[5])  # crisp step nosing highlight
            # 3px vertical step riser face (sy0+5..sy1)
            c.rect(tx0, sy0 + 5, tx1, sy1 - 1, stn[2])
            c.hline(tx0, tx1, sy1, stn[0])  # deep step crease

    # --- Sloped Granite Ramp Cheek Rails (垂帶石, left x=7..10, right x=37..40, y=0..31) ---
    for rx0, is_l in ((7, True), (37, False)):
        c.vline(rx0, 0, 31, stn[0])
        c.vline(rx0 + 1, 0, 31, wht[5] if is_l else cwh[4])
        c.vline(rx0 + 2, 0, 31, stn[5] if is_l else stn[4])
        c.vline(rx0 + 3, 0, 31, stn[1])
        # Chiseled lotus scroll notches every 8px along cheek curb
        for ny in (7, 15, 23):
            c.px(rx0 + 1, ny, cwh[3])
            c.px(rx0 + 2, ny, stn[3])

    # --- Central Carved Pale Granite Dragon Relief Slab (御道, x=11..36, y=0..31) ---
    c.frame(11, 0, 36, 31, stn[4])
    c.hline(11, 36, 0, wht[5])
    c.hline(11, 36, 31, stn[1])
    # Recessed chiseled relief background bed (x=12..35, y=1..30)
    for y in range(1, 31):
        for x in range(12, 36):
            c.px(x, y, pav[2] if (x + y) % 3 != 0 else stn[2])

    # Inner scrolling fretwork border frame (x=12, x=35)
    for y in range(2, 30, 2):
        c.px(12, y, cwh[4])
        c.px(35, y, stn[4])

    # --- Sculpted Crashing Waves at Threshold Base (海水江崖, x=13..34, y=27..30) ---
    for wx in (15, 20, 24, 28, 32):
        c.ellipse(wx, 29.0, 2.5, 1.8, stn[4])
        c.px(wx - 1, 28, wht[5])
        c.px(wx, 28, cwh[5])
        c.px(wx + 1, 29, stn[1])
    # Central mountain peak rising from waves (x=22..25, y=26..30)
    c.rect(22, 27, 25, 30, stn[4])
    c.hline(23, 24, 26, wht[6])

    # --- High-Relief Ascending Coiled Cloud-Dragon (雲龍浮雕) ---
    # Swirling auspicious ruyi-clouds (祥雲) in the 4 quadrants around the dragon
    clouds = [(15, 6), (32, 6), (31, 15), (15, 21), (32, 23)]
    for cx_cl, cy_cl in clouds:
        c.rect(cx_cl - 1, cy_cl, cx_cl + 2, cy_cl + 1, stn[4])
        c.hline(cx_cl - 1, cx_cl + 1, cy_cl - 1, cwh[5])
        c.px(cx_cl + 2, cy_cl + 1, stn[1])

    # Flaming Stone Pearl (火珠) at top center (x=23..25, y=2..4)
    c.rect(23, 2, 25, 4, wht[5])
    c.px(23, 2, wht[6])
    c.px(24, 1, cwh[5])
    c.px(25, 4, stn[2])

    # S-curving scaled pale-granite dragon body path points from tail (bottom) to head (top)
    spine = [
        (19, 26), (22, 25), (26, 23), (28, 20), (27, 17),
        (23, 16), (19, 15), (17, 13), (19, 10), (23, 9),
    ]
    # First pass: dark relief shadow halo around dragon coils
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        for ox in (-2, -1, 0, 1, 2):
            for oy in (-1, 0, 1, 2):
                c.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, stn[1])
    # Second pass: sculpted pale granite dragon body + top-left chiseled scale highlights
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                c.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, stn[5])
        c.line(x0 - 1, y0 - 1, x1 - 1, y1 - 1, wht[5])
        c.line(x0, y0, x1, y1, cwh[5])
    # Chiseled dorsal spine scale dots
    for sx_d, sy_d in spine:
        c.px(sx_d, sy_d - 1, wht[6])
        c.px(sx_d + 1, sy_d + 1, stn[3])

    # Four outstretched 3-clawed dragon limbs gripping clouds
    for lx, ly, sign in ((16, 11, -1), (30, 11, 1), (16, 18, -1), (30, 21, 1)):
        c.line(lx - sign * 2, ly + 1, lx, ly, cwh[5])
        c.px(lx + sign, ly - 1, wht[6])
        c.px(lx + sign, ly + 1, wht[5])
        c.px(lx, ly - 1, wht[5])

    # Sculpted Front-Facing Horned Dragon Head at (x=21..26, y=5..9) gazing at the pearl
    c.rect(20, 5, 27, 9, stn[1])
    c.rect(21, 5, 26, 8, cwh[5])
    c.hline(21, 25, 5, wht[6])
    # Antler horns flaring left & right
    c.px(19, 5, wht[5])
    c.px(20, 4, wht[6])
    c.px(28, 5, stn[5])
    c.px(27, 4, cwh[4])
    # Fierce carved eyes & whiskers
    c.px(22, 7, stn[0])
    c.px(25, 7, stn[0])
    c.px(19, 8, wht[5])  # flowing left dragon whisker
    c.px(18, 7, cwh[4])
    c.px(28, 8, cwh[4])  # flowing right dragon whisker
    c.px(29, 7, stn[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-gat-sign — 48x48px (3x3, Class A)
# 강호 영웅첩·비무대회 공고 게시판 — Tile-roofed timber notice board covered
# with waxed calligraphy tournament posters.
# ---------------------------------------------------------------------------
def make_gat_sign() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stn = R["stone"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    tel = R["teal"]
    ink = R["ink"]

    # Ground contact shadow beneath left & right stone pier feet (leaving open air beneath board!)
    c.ellipse(9.0, 43.5, 6.0, 2.3, kur[0])
    c.ellipse(38.0, 43.5, 6.0, 2.3, kur[0])
    c.hline(9, 38, 44, kur[1])  # subtle cast shadow of notice board onto ground

    # --- Heavy Chiseled Granite Base Blocks & Timber Stabilizer Feet (y=37..45) ---
    for bx0 in (6, 35):
        # 3/4 cross-sleeper granite block
        c.rect(bx0, 37, bx0 + 6, 45, stn[0])
        c.rect(bx0 + 1, 38, bx0 + 5, 40, stn[5])
        c.hline(bx0 + 1, bx0 + 5, 38, wht[5])
        c.rect(bx0 + 1, 41, bx0 + 5, 44, stn[3])
        c.vline(bx0 + 1, 41, 44, stn[4])
        c.vline(bx0 + 5, 41, 44, stn[2])

    # --- Sturdy Crimson-Stained Timber Upright Posts & Framed Bulletin Board ---
    # Left post x=7..11, Right post x=36..40 (y=13..39)
    for px0 in (7, 36):
        c.rect(px0, 13, px0 + 4, 39, dwd[0])
        for y in range(14, 39):
            c.px(px0 + 1, y, mpl[4])
            c.px(px0 + 2, y, mpl[3])
            c.px(px0 + 3, y, mpl[1])
        # Brass collar strap near base
        c.hline(px0 + 1, px0 + 3, 36, org[4])

    # Framed Hardwood Bulletin Board Backing (x=11..36, y=14..37)
    # Note: y=38..43 between posts is LEFT TRANSPARENT so leg posts clearly stand above ground!
    c.rect(11, 14, 36, 37, dwd[0])
    # Lower horizontal carved timber sill rail with 3/4 sunlit top lip (y=35..37)
    c.hline(11, 36, 35, cha[6])
    c.hline(11, 36, 36, cha[4])
    # Recessed dark planked backing board (x=12..35, y=15..34)
    for y in range(15, 35):
        for x in range(12, 36):
            plank_seam = (x - 12) % 6 == 0
            c.px(x, y, dwd[1] if plank_seam else (wod[2] if y > 16 else dwd[0]))

    # --- Four Waxed Calligraphy Wuxia Posters Pinned to Board ---
    # 1) Upper-right Jade-Tinted Sect Rule Slip (x=30..34, y=16..22)
    c.rect(30, 16, 34, 22, tel[3])
    c.hline(30, 34, 16, tel[5])
    c.px(32, 16, org[5])  # brass tack
    for ty in (18, 20):
        c.px(31, ty, ink[0])
        c.px(33, ty, ink[1])

    # 2) Center-Left Grand Crimson & Gold Hero Invitation (英雄帖, x=13..21, y=17..29)
    c.rect(14, 18, 22, 30, dwd[0])  # 1px drop shadow on plank board
    c.rect(13, 17, 21, 29, red[3])
    c.hline(13, 21, 17, org[5])      # gold brocade top border
    c.hline(13, 21, 18, org[4])
    c.hline(13, 21, 29, mpl[2])
    c.px(17, 17, wht[6])             # gleaming brass pin
    # Bold vertical black-ink calligraphy columns on crimson paper
    for py in (20, 22, 24, 26, 27):
        c.px(15, py, ink[0])
        if py != 26:
            c.px(17, py, ink[0])
        if py < 26:
            c.px(19, py, mpl[0])

    # 3) Lower-Left Aged Parchment Challenge Notice (x=14..22, y=28..34, overlapping bottom)
    c.rect(15, 29, 23, 34, dwd[0])
    c.rect(14, 28, 22, 33, cha[7])
    c.hline(14, 22, 28, crm[5])
    c.px(18, 28, org[4])
    c.hline(15, 20, 30, ink[1])
    c.hline(15, 19, 32, ink[1])
    c.rect(20, 31, 21, 32, red[3])   # small red thumb/chop seal

    # 4) Main Waxed Cream Martial Tournament Proclamation (比武大會榜, x=22..33, y=16..33)
    c.rect(23, 17, 34, 34, dwd[0])   # crisp 1px drop shadow
    c.rect(22, 16, 33, 33, crm[5])
    c.hline(22, 33, 16, wht[6])
    c.vline(22, 16, 33, crm[6])
    # Curled bottom-right paper corner revealing shadow underneath
    c.px(33, 33, dwd[0])
    c.px(32, 33, crm[6])
    c.px(33, 32, crm[6])
    # Brass pins at top corners
    c.px(23, 16, org[5])
    c.px(32, 16, org[5])
    # Bold horizontal brush-ink tournament banner header (y=18..19)
    for hx in (24, 26, 28, 30):
        c.rect(hx, 18, hx + 1, 19, ink[0])
    # Vertical ink calligraphy columns & tournament bracket lines (y=21..31)
    for vx in (24, 26, 28, 30, 31):
        for vy in range(21, 31, 2):
            if not (vx >= 29 and vy >= 28):
                c.px(vx, vy, ink[1] if (vx + vy) % 3 == 0 else kin[0])
    # Official Vermilion Sect Stamp Seal (朱印, x=29..31, y=28..30)
    c.rect(29, 28, 31, 30, red[3])
    c.px(30, 29, crm[5])
    c.px(29, 28, red[4])

    # --- Overhanging 3/4 Pitched Blue-Grey Clay Tile Roof (x=2..45, y=2..14) ---
    # Main horizontal ceramic ridge (x=4..43, y=2..4)
    c.rect(4, 2, 43, 4, kaw[0])
    c.hline(5, 42, 2, kaw[6])
    c.hline(5, 42, 3, ibu[4])
    for rx in range(7, 41, 5):
        c.px(rx, 2, kaw[7])
    # Upturned dragon-tail ridge finials (치미) at x=3..4 and x=43..44
    c.rect(3, 1, 4, 3, kaw[0])
    c.px(4, 1, kaw[6])
    c.px(3, 2, org[4])
    c.rect(43, 1, 44, 3, kaw[0])
    c.px(43, 1, kaw[5])
    c.px(44, 2, org[3])

    # 3/4 front-sloping curved roof tile courses (y=5..12)
    for y in range(5, 13):
        flare = (y - 4) // 3
        xl = 4 - flare
        xr = 43 + flare
        c.hline(xl - 1, xr + 1, y, kaw[0])
        for x in range(xl, xr + 1):
            rib = (x - xl) % 3 == 1
            left_lit = x < 24
            if rib:
                col = (kaw[6] if left_lit else kaw[5]) if y < 9 else (kaw[5] if left_lit else kaw[4])
            else:
                col = (kaw[3] if left_lit else kaw[2]) if (y % 3 != 0) else kaw[1]
            c.px(x, y, col)

    # Scalloped round eave end-tiles (막새 row at y=13) + upturned flying eave corners
    c.hline(1, 46, 13, kaw[0])
    c.px(1, 11, kaw[0])
    c.px(2, 11, kaw[6])
    c.px(46, 11, kaw[0])
    c.px(45, 11, kaw[5])
    for x in range(2, 46):
        if (x - 2) % 3 == 1:
            c.px(x, 13, kaw[5] if x < 24 else ibu[4])
            c.px(x, 12, kaw[6] if x < 24 else kaw[5])

    # Small Crimson-and-Gold Header Plaque tucked under center eaves (英雄榜, x=18..29, y=11..15)
    c.rect(18, 11, 29, 15, dwd[0])
    c.frame(19, 12, 28, 14, org[4])
    c.rect(20, 13, 27, 13, mpl[2])
    for gx in (21, 24, 26):
        c.px(gx, 13, org[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-gat-arch", 5, 4, "Class A", make_gat_arch),
    ("mu-w01-gat-lion", 2, 3, "Class A", make_gat_lion),
    ("mu-w01-gat-stel", 2, 4, "Class A", make_gat_stel),
    ("mu-w01-gat-lamp", 1, 3, "Class A", make_gat_lamp),
    ("mu-w01-gat-post", 2, 3, "Class A", make_gat_post),
    ("mu-w01-gat-post2", 3, 2, "Class A", make_gat_post2),
    ("mu-w01-gat-bell", 2, 2, "Class A", make_gat_bell),
    ("mu-w01-gat-wall", 4, 2, "Class A", make_gat_wall),
    ("mu-w01-gat-stair", 3, 2, "Class C (decal)", make_gat_stair),
    ("mu-w01-gat-sign", 3, 3, "Class A", make_gat_sign),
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
    cell_w, cell_h = 356, 352
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b08 Mountain Gate, Lions & Sect Stele (4x QA + 1x | murim-wuxia.json)",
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
        stage_y = y0 + 14 + (264 - sp4.height) // 2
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
