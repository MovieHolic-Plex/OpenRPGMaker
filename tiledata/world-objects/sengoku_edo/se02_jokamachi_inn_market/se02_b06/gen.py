#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b06.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b06
Title: 가부키 극장·게이샤 찻집(오차야)·풍류 무대 (10)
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
# 1. se-w02-kab-curt (4x3 = 64x48, Class A)
# 검정·주황·초록 삼색 가부키 무대 막(조시키)
# Iconic black, persimmon-orange, and green vertical-striped kabuki theater curtain frame.
# ---------------------------------------------------------------------------
def make_kab_curt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    org = R["orange"]
    brk = R["brick"]
    mid = R["midori"]
    grn = R["green"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    stn = R["stone"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under proscenium stage threshold & pillars
    c.rect(2, 44, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) Pale Hinoki Cypress Stage Apron Sill at Base (x=4..59, y=38..44) ---
    # 3/4 stage deck sliver peeking in front of & beneath the pleated curtain hem
    c.rect(6, 38, 57, 44, dwd[1])
    c.rect(7, 38, 56, 41, ced[5])
    for sx in range(7, 57):
        if (sx % 8) == 0:
            c.vline(sx, 38, 41, flw[3])
        elif (sx + 3) % 5 == 0:
            c.px(sx, 39, ced[6])
    c.hline(7, 56, 41, ced[6])      # sunlit front stage arris
    c.hline(7, 56, 42, flw[3])      # stage front fascia
    c.hline(7, 56, 43, flw[2])
    c.hline(6, 57, 44, dwd[0])

    # --- 2) Iconic Joshiki-maku Tri-Color Vertical-Striped Kabuki Curtain (x=8..55, y=10..42) ---
    # Authentic Edo Joshiki-maku sequence: Kuro (black), Kaki-iro (persimmon), Moegi (sprout green)
    # 12 crisp vertical bands x 4px = 48px wide (x=8..55)
    stripe_kinds = ["K", "O", "G", "K", "O", "G", "K", "O", "G", "K", "O", "G"]
    for idx, kind in enumerate(stripe_kinds):
        sx0 = 8 + idx * 4
        if kind == "K":
            # Kuro (sumi charcoal-black silk/cotton)
            cols = (kur[3], kur[2], kur[1], kur[0])
            top_fold = kur[4]
            hem_hi = kur[3]
        elif kind == "O":
            # Kaki-iro (persimmon-orange dyed cotton)
            cols = (org[4], org[3], brk[4], brk[2])
            top_fold = org[5]
            hem_hi = org[4]
        else:
            # Moegi (Edo kabuki sprout-green)
            cols = (grn[4], mid[4], grn[2], mid[2])
            top_fold = grn[5]
            hem_hi = mid[5]

        # Undulating scalloped bottom hem height per pleat
        hem_y = 41 if idx % 2 == 0 else 42
        for dx in range(4):
            x = sx0 + dx
            base_col = cols[dx]
            for y in range(11, hem_y + 1):
                # Subtle horizontal woven cloth texture & diagonal drape wave
                if y == 11:
                    c.px(x, y, top_fold if dx < 2 else cols[2])
                elif y == hem_y:
                    c.px(x, y, kur[0] if kind == "K" else cols[3])
                elif y == hem_y - 1 and dx in (0, 1):
                    c.px(x, y, hem_hi)
                elif (y + idx * 2) % 9 == 0 and dx == 1:
                    c.px(x, y, top_fold)
                elif (y - idx) % 11 == 0 and dx == 2:
                    c.px(x, y, cols[3])
                else:
                    c.px(x, y, base_col)

            # Curtain cast shadow onto cypress stage planks right below hem
            if hem_y + 1 <= 41:
                c.px(x, hem_y + 1, flw[2])

    # Top horizontal iron curtain rod & brass sliding rings (x=8..55, y=9..11)
    c.hline(8, 55, 9, stl[2])
    c.hline(8, 55, 10, kur[0])
    for rx in range(9, 55, 4):
        c.px(rx, 9, cha[7])
        c.px(rx + 1, 10, cha[5])

    # Decorative braided crimson-and-gold pull-cord & tassel hanging along right curtain edge (x=53..55)
    c.vline(54, 12, 29, red[3])
    for ty in range(13, 29, 3):
        c.px(54, ty, cha[7])
    c.rect(53, 29, 55, 32, red[3])
    c.hline(53, 55, 29, cha[7])
    c.px(53, 33, red[4])
    c.px(55, 33, red[2])

    # --- 3) Heavy Proscenium Hinoki Pillars & Carved Stone Plinths (Left x=2..8, Right x=55..61) ---
    for side, px0 in (("L", 3), ("R", 56)):
        # Pillar timber shaft (width 5px: px0..px0+4, y=7..40)
        c.rect(px0, 7, px0 + 4, 40, dwd[0])
        c.vline(px0 + 1, 8, 39, flw[4] if side == "L" else flw[3])
        c.vline(px0 + 2, 8, 39, flw[3] if side == "L" else flw[2])
        c.vline(px0 + 3, 8, 39, wod[3] if side == "L" else wod[2])
        if side == "L":
            c.vline(px0 + 1, 8, 26, ced[5])  # strong top-left shaft light
        # Engraved brass kanagu collar bands on upper & lower pillar
        for by in (10, 25, 37):
            c.hline(px0 + 1, px0 + 3, by, cha[6] if side == "L" else cha[5])
            c.px(px0 + 1, by, cha[7])

        # Carved granite pillar base plinth (soseki, y=40..45)
        bx0 = px0 - 1
        c.rect(bx0, 40, bx0 + 6, 45, stn[0])
        c.hline(bx0 + 1, bx0 + 5, 40, stn[5] if side == "L" else stn[4])  # 3/4 stone top bevel
        c.hline(bx0 + 1, bx0 + 5, 41, stn[4] if side == "L" else stn[3])
        c.rect(bx0 + 1, 42, bx0 + 5, 44, stn[2])
        c.px(bx0 + 1, 42, stn[4])

    # --- 4) Overhead 3/4 Proscenium Timber Lintel Beam & Golden Theater Crest Plaques (x=1..62, y=2..9) ---
    c.rect(1, 2, 62, 8, dwd[0])
    c.px(1, 2, None)
    c.px(62, 2, None)
    # 3/4 Top plane of heavy timber lintel (y=3..4)
    c.hline(2, 61, 3, ced[6])
    c.hline(2, 61, 4, flw[4])
    c.hline(2, 48, 3, yel[4])       # top-left sunlit wood highlight
    # Front vertical beam face (y=5..7)
    c.hline(2, 61, 5, flw[3])
    c.hline(2, 61, 6, wod[3])
    c.hline(2, 61, 7, wod[2])
    # Brass end-caps & central ornate black-and-gold Kabuki Za-mon plaque (x=26..37, y=3..8)
    for ex0 in (2, 59):
        c.rect(ex0, 4, ex0 + 2, 7, cha[6])
        c.px(ex0, 4, cha[7])
    c.rect(26, 3, 37, 8, kur[0])
    c.frame(27, 4, 36, 7, cha[6])
    c.rect(28, 5, 35, 6, kur[1])
    # Golden ginkgo-fan kabuki crest inside center plaque
    for gx, gy, gc in (
        (30, 5, cha[7]), (31, 5, yel[5]), (32, 5, yel[5]), (33, 5, cha[7]),
        (31, 6, org[5]), (32, 6, cha[7]),
    ):
        c.px(gx, gy, gc)

    # --- 5) Hyoshigi Wooden Stage Clappers on Mini Black-Lacquer Tray at Front Right (x=47..54, y=38..42) ---
    c.rect(47, 39, 54, 41, kur[0])
    c.rect(48, 39, 53, 40, red[2])
    # Twin golden-oak hyoshigi clapper sticks lying side-by-side
    c.hline(48, 52, 38, yel[5])
    c.hline(49, 53, 40, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-kab-sham (3x2 = 48x32, Class A)
# 샤미센·북·피리 놓인 오차야 연주 단상
# Red-draped performance platform holding a three-string shamisen, small tsuzumi drum, and fan.
# ---------------------------------------------------------------------------
def make_kab_sham() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    pnk = R["pink"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow beneath ochaya red-felt performance bench/platform
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Black-Lacquered Ochaya Bench Legs Peeking Under Red Mosen Cloth (y=26..29) ---
    for lx0 in (5, 22, 39):
        c.rect(lx0, 26, lx0 + 3, 29, kur[0])
        c.vline(lx0 + 1, 26, 28, kur[2])
        c.px(lx0 + 1, 28, cha[6])   # brass foot ferrule
    # Low stretcher bar under platform
    c.hline(8, 39, 27, kur[1])

    # --- 2) Iconic Ochaya Crimson-Felt (Mosen) Draped Platform (x=3..44, y=6..26) ---
    c.rect(3, 6, 44, 26, mapl[0])
    c.px(3, 6, None)
    c.px(44, 6, None)

    # 3/4 Sunlit scarlet felt top plane (x=4..43, y=7..19)
    c.rect(4, 7, 43, 19, red[2])
    c.hline(4, 38, 7, red[4])
    c.vline(4, 7, 18, red[4])
    for fy in range(8, 19):
        for fx in range(5, 43):
            if (fx + fy * 2) % 7 == 0:
                c.px(fx, fy, red[3])
            elif (fx - fy) % 9 == 0:
                c.px(fx, fy, mapl[2])
    # Crisp front top fold & woven gold brocade ribbon border (y=19..20)
    c.hline(4, 43, 19, red[4])
    for bx in range(4, 44):
        c.px(bx, 20, cha[7] if bx % 3 == 0 else org[4])

    # Front draped scarlet mosen skirt with vertical cloth pleats (y=21..26)
    for sx in range(4, 44):
        m = sx % 5
        scol = red[3] if m == 1 else (mapl[1] if m == 4 else red[1])
        c.vline(sx, 21, 25, scol)
        # Subtle scalloped/hem trim at y=25..26
        c.px(sx, 25, cha[6] if sx % 2 == 0 else red[2])
        c.px(sx, 26, mapl[0] if m != 4 else None)

    # --- 3) Lacquered Shinobue Bamboo Transverse Flute at Rear Top (x=13..29, y=8..9) ---
    c.hline(13, 29, 9, mapl[1])     # contact shadow on felt
    for fx in range(13, 30):
        if fx in (15, 19, 27):
            # Crimson silk ring bindings
            c.px(fx, 8, kur[1])
        elif fx in (21, 23, 25):
            # Finger holes along golden bamboo shaft
            c.px(fx, 8, dwd[1])
        else:
            c.px(fx, 8, cha[7] if fx < 22 else cha[6])

    # --- 4) Three-String Shamisen & Ivory Bachi Plectrum (x=6..28, y=9..19) ---
    # Soft cast shadow under shamisen dou & neck
    c.rect(7, 17, 15, 18, mapl[1])

    # Rounded-square white skin Dou (resonance body, x=6..14, y=11..18)
    c.rect(6, 11, 14, 18, dwd[1])
    c.px(6, 11, red[2])
    c.px(14, 11, red[2])
    c.px(6, 18, red[2])
    c.px(14, 18, red[2])
    # Stretched white skin top face
    c.rect(7, 12, 13, 17, whi[6])
    c.hline(7, 13, 17, crm[4])
    c.vline(13, 12, 17, crm[5])
    # Purple-gold Doukake protective brocade wrap on left/bottom arc of dou (x=6..9, y=12..17)
    c.rect(7, 13, 8, 16, red[3])
    c.px(7, 14, cha[7])
    c.px(8, 15, org[5])
    # Neo silk tailcord & ivory Koma bridge across skin
    c.px(6, 15, org[5])
    c.vline(10, 13, 16, cha[7])     # bridge
    c.hline(8, 13, 14, yel[5])      # strings crossing white skin
    c.hline(8, 13, 15, crm[5])

    # Long slender polished Karin/Redwood Sao neck angling toward upper-right (x=14..26, y=9..15)
    for step in range(13):
        nx = 14 + step
        ny = 14 - (step // 3)
        c.px(nx, ny + 1, dwd[0])    # dark neck underside
        c.px(nx, ny, dwd[3] if step % 2 == 0 else cha[3])
        # Fine golden silk strings gleaming atop neck
        if step % 2 == 0:
            c.px(nx, ny - 1, yel[5])

    # Bent Tenjin scroll pegbox & 3 hexagonal ivory/gold Itomaki tuning pegs (x=25..28, y=8..12)
    c.rect(26, 9, 28, 11, kur[1])
    c.px(25, 8, whi[6])             # top peg 1
    c.px(26, 7, cha[7])
    c.px(28, 8, whi[6])             # top peg 2
    c.px(28, 11, cha[7])            # lower peg 3
    c.px(27, 12, whi[5])

    # Flared Ivory/Ginkgo Bachi Plectrum resting beside shamisen (x=15..19, y=16..18)
    c.hline(15, 16, 17, cha[6])     # handle
    c.vline(17, 16, 18, crm[5])
    c.vline(18, 15, 18, whi[6])     # broad flared striking blade
    c.px(19, 16, whi[6])
    c.px(19, 17, crm[5])

    # --- 5) Kotsuzumi Hourglass Hand Drum on Right (x=30..38, y=9..15) ---
    c.hline(31, 38, 15, mapl[1])    # drum shadow on felt
    # Black-and-gold maki-e hourglass core wrapped in vermilion tuning cords
    c.rect(32, 10, 36, 14, kur[1])
    c.px(34, 10, red[2])            # hourglass waist pinch top
    c.px(34, 14, mapl[1])           # hourglass waist pinch bottom
    # Bright vermilion-orange tuning ropes (shirabeo) criss-crossing drum body
    for rx, ry in ((32, 11), (33, 12), (34, 11), (34, 13), (35, 12), (36, 11), (33, 13), (35, 13)):
        c.px(rx, ry, org[5] if ry <= 12 else org[4])
    # Left & Right circular cream horsehide drumheads (x=30..31 and x=37..38)
    for hx0, lit in ((30, True), (37, False)):
        c.vline(hx0, 10, 14, crm[6] if lit else crm[4])
        c.vline(hx0 + 1, 9, 14, whi[6] if lit else crm[5])
        c.px(hx0 + 1, 12, kur[1])   # center rim dot

    # --- 6) Open Gold-and-Sakura Mai-Ogi Dance Fan & Green Ochaya Teacup ---
    # Dainty celadon-green ochaya teacup on dark lacquer coaster at front-left corner (x=5..8, y=15..18)
    c.rect(5, 16, 8, 18, kur[1])
    c.rect(6, 15, 7, 17, mid[6])
    c.px(6, 15, whi[6])

    # Open golden folding dance fan (mai-ogi) at front-right (x=34..42, y=15..19)
    fan_pts = [
        (37, 18, cha[5]), (38, 18, kur[1]),                         # pivot kaname
        (35, 17, cha[7]), (36, 17, yel[5]), (37, 17, org[5]), (38, 17, cha[7]), (39, 17, yel[5]), (40, 17, cha[6]),
        (34, 16, whi[6]), (35, 16, pnk[4]), (36, 16, yel[5]), (37, 16, cha[7]), (38, 16, pnk[4]), (39, 16, yel[5]), (40, 16, cha[7]), (41, 16, whi[5]),
        (35, 15, cha[7]), (36, 15, whi[6]), (37, 15, pnk[4]), (38, 15, yel[5]), (39, 15, whi[6]), (40, 15, cha[7]),
    ]
    for fx, fy, fc in fan_pts:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-kab-sign (4x3 = 64x48, Class A)
# 가부키 배우 그림 화려한 대형 간판(마네키)
# Ornate theater facade signboard painted with bold kabuki kumadori face and gold borders.
# ---------------------------------------------------------------------------
def make_kab_sign() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow beneath heavy timber signboard posts & stone shoes
    c.rect(3, 44, 60, 46, asp[0])
    c.hline(6, 57, 47, asp[1])

    # --- 1) Twin Heavy Cedar Support Posts & Granite Street Shoes (x=4..8, x=55..59, y=8..45) ---
    for side, px0 in (("L", 4), ("R", 55)):
        c.rect(px0, 8, px0 + 4, 42, dwd[0])
        c.vline(px0 + 1, 9, 41, flw[4] if side == "L" else flw[3])
        c.vline(px0 + 2, 9, 41, wod[4] if side == "L" else wod[3])
        c.vline(px0 + 3, 9, 41, wod[2])
        # Stone base block (y=41..45)
        c.rect(px0 - 1, 41, px0 + 5, 45, stn[0])
        c.hline(px0, px0 + 4, 41, stn[5] if side == "L" else stn[4])
        c.rect(px0, 42, px0 + 4, 44, stn[2])
        c.px(px0, 42, stn[4])

    # Lower horizontal tie-beam with small crimson sponsor wooden tags (x=8..55, y=38..42)
    c.rect(8, 38, 55, 40, dwd[1])
    c.hline(8, 55, 38, flw[3])
    for tx0 in range(11, 51, 6):
        c.rect(tx0, 40, tx0 + 3, 43, red[2] if (tx0 // 6) % 2 == 0 else ced[5])
        c.px(tx0 + 1, 41, kur[1])
        c.px(tx0 + 2, 42, kur[1])

    # --- 2) Ornate Gold-Trimmed Black Urushi Signboard Frame (x=8..55, y=10..38) ---
    c.rect(8, 10, 55, 38, kur[0])
    c.frame(9, 11, 54, 37, cha[6])
    # Embossed golden corner & midpoint kanagu plates
    for gx, gy in ((9, 11), (53, 11), (9, 36), (53, 36), (19, 11), (43, 11), (19, 36), (43, 36)):
        c.rect(gx, gy, gx + 1, gy + 1, cha[7])
        c.px(gx, gy, yel[5])

    # Internal black-lacquer vertical dividers separating Left Maneki | Center E-Kanban | Right Maneki
    c.vline(19, 12, 36, kur[1])
    c.vline(20, 12, 36, cha[5])
    c.vline(43, 12, 36, cha[5])
    c.vline(44, 12, 36, kur[1])

    # --- 3) Left & Right Hinoki Maneki Actor-Name Plaques (x=10..18 and x=45..53, y=12..36) ---
    for px0 in (10, 45):
        c.rect(px0, 12, px0 + 8, 36, ced[5])
        # Pointed dark-copper maneki gable cap at top of plaque (y=12..14)
        c.hline(px0, px0 + 8, 12, kur[1])
        c.hline(px0 + 1, px0 + 7, 13, cha[6])
        c.px(px0 + 4, 12, cha[7])
        # Warm hinoki woodgrain
        for py in range(14, 36):
            for px in range(px0, px0 + 9):
                if (px + py) % 5 == 0:
                    c.px(px, py, ced[6] if px < px0 + 5 else flw[4])
        # Bold vertical Edo Kantei-ryu sumi-ink actor calligraphy strokes down center
        cx_m = px0 + 4
        callig = [
            (cx_m, 15), (cx_m - 1, 16), (cx_m, 16), (cx_m + 1, 16), (cx_m, 17),
            (cx_m - 1, 19), (cx_m + 1, 19), (cx_m, 20), (cx_m - 1, 21), (cx_m + 1, 21),
            (cx_m, 23), (cx_m - 1, 24), (cx_m, 24), (cx_m + 1, 24), (cx_m, 25), (cx_m + 1, 26),
            (cx_m - 1, 28), (cx_m, 28), (cx_m, 29), (cx_m - 1, 30), (cx_m + 1, 30),
        ]
        for kx, ky in callig:
            c.px(kx, ky, kur[0])
        # Vermilion theater seal stamp at bottom of maneki board
        c.rect(cx_m - 1, 32, cx_m + 1, 34, red[3])
        c.px(cx_m, 33, whi[6])

    # --- 4) Center Main Ukiyo-e Kabuki Kumadori Portrait Panel (x=21..42, y=12..36) ---
    # Luminous gold-flecked cream woodblock background with pine & cherry motif corners
    for py in range(12, 37):
        for px in range(21, 43):
            if py < 16 or (px + py) % 6 == 0:
                c.px(px, py, yel[5] if (px + py) % 2 == 0 else cha[7])
            else:
                c.px(px, py, crm[6] if px < 33 else crm[5])

    # Decorative painted green pine bough & red sun disc behind actor in upper panel
    c.ellipse(36.5, 16.5, 3.8, 3.5, red[4])
    for mx, my in ((22, 14), (23, 13), (24, 14), (22, 15), (25, 15), (23, 16)):
        c.px(mx, my, mid[4] if my < 15 else mid[3])

    # Broad dramatic Aragoto Kabuki Kimono Shoulders (x=21..42, y=28..36)
    c.rect(21, 30, 42, 36, nav[1])
    c.rect(22, 29, 41, 36, nav[2])
    # Bold persimmon-and-gold giant square Ichikawa Mimasu crest & kimono lapels
    c.rect(23, 30, 28, 36, org[4])
    c.rect(35, 30, 40, 36, org[3])
    c.frame(24, 31, 27, 35, cha[7])
    c.frame(36, 31, 39, 35, cha[6])
    # Layered white & crimson under-kimono V-collar at throat (x=29..34, y=28..35)
    c.line(28, 28, 31, 35, red[3])
    c.line(35, 28, 32, 35, red[3])
    c.line(29, 28, 31, 33, whi[6])
    c.line(34, 28, 32, 33, whi[5])

    # Wild Voluminous Black Kabuki Wig (Chigami / Bin, x=23..40, y=14..28)
    c.ellipse(31.5, 21.0, 8.2, 6.8, kur[0])
    c.ellipse(31.0, 20.0, 7.0, 5.5, kur[1])
    # Blue-slate hair highlights on top-left & sidelocks (bin)
    for hx, hy in ((25, 17), (26, 16), (27, 15), (24, 20), (25, 21), (37, 17), (38, 20)):
        c.px(hx, hy, ink[2])
    # Shaved purple-blue pate (sakayaki) & purple silk headband knot at crown (x=29..34, y=15..17)
    c.rect(29, 15, 34, 16, blu[4])
    c.hline(28, 35, 17, red[3])
    c.px(31, 16, cha[7])
    c.px(32, 16, cha[7])

    # Stark White Oshiroi Kabuki Face (x=27..36, y=18..28)
    c.rect(27, 18, 36, 27, whi[6])
    c.hline(28, 35, 28, whi[6])
    c.vline(36, 19, 27, crm[5])     # subtle right jaw shade

    # Iconic Bold Crimson Sujiguma Kumadori Makeup Stripes!
    kumadori_red = [
        # Flaring crimson flame-lines sweeping up from brow & temples
        (28, 18, red[3]), (27, 19, red[4]), (29, 19, red[3]),
        (35, 18, red[3]), (36, 19, red[3]), (34, 19, red[3]),
        # Sweeping cheek & nose-bridge kumadori bars
        (27, 22, red[4]), (28, 23, red[3]), (27, 25, red[3]), (28, 26, red[4]),
        (36, 22, red[3]), (35, 23, red[3]), (36, 25, red[2]), (35, 26, red[3]),
        # Chin red kumadori accent
        (30, 28, red[3]), (33, 28, red[3]),
    ]
    for kx, ky, kc in kumadori_red:
        c.px(kx, ky, kc)

    # Fierce Crossed Nirami Eyes, Bold Black Eyebrows & Grimacing Mie Mouth
    c.hline(28, 30, 20, kur[0])     # left fierce angled brow
    c.hline(33, 35, 20, kur[0])     # right fierce angled brow
    c.px(29, 21, kur[0])            # crossed left pupil (inward nirami glare!)
    c.px(30, 21, kur[0])
    c.px(33, 21, kur[0])            # crossed right pupil
    c.px(34, 21, whi[6])
    # Nose bridge & fierce downturned kabuki mie mouth
    c.vline(31, 22, 24, crm[4])
    c.hline(29, 34, 26, kur[0])     # wide grimacing mouth line
    c.px(29, 27, red[3])
    c.px(34, 27, red[3])
    c.hline(30, 33, 25, red[3])     # upper crimson lip

    # --- 5) Overhead 3/4 Pitched Kawara Grey-Tile Canopy Rooflet (x=1..62, y=2..10) ---
    c.rect(2, 2, 61, 4, ibu[1])
    c.hline(3, 60, 2, ibu[5])       # sunlit ridge roll cap
    c.hline(2, 61, 3, ibu[3])
    # Golden demon-tile (onigawara) finials at both ends of ridge
    c.rect(2, 2, 4, 4, cha[7])
    c.rect(59, 2, 61, 4, cha[6])

    # Sloped 3/4 kawara roof tile courses (y=4..8)
    for ry, x0, x1 in ((4, 2, 61), (5, 1, 62), (6, 1, 62), (7, 1, 62), (8, 1, 62)):
        for rx in range(x0, x1 + 1):
            is_rib = (rx % 3 == 0)
            if ry == 8:
                # Round軒瓦 (nokigawara) eave tile tips with tiny gold dots
                c.px(rx, ry, ibu[6] if is_rib else kaw[1])
            elif is_rib:
                c.px(rx, ry, ibu[5] if rx < 44 else ibu[4])
            else:
                c.px(rx, ry, kaw[3] if ry < 6 else kaw[2])
    c.hline(2, 61, 9, dwd[0])       # deep eave shadow under rooflet

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-kab-box (4x2 = 64x32, Class A)
# 붉은 난간 2층 귀빈 관람석(사지키) 부스
# Red-lacquered box-seat theater viewing balcony with bento boxes and sake flasks.
# ---------------------------------------------------------------------------
def make_kab_box() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    mid = R["midori"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    pnk = R["pink"]
    grn = R["green"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Balcony base shadow / lower cornice shadow
    c.rect(2, 28, 61, 29, asp[0])
    c.hline(4, 59, 30, asp[1])

    # --- 1) Rear & Side Box-Seat Timber Framing + 2-Bay Woven Tatami Deck (x=2..61, y=3..17) ---
    c.rect(2, 3, 61, 17, dwd[0])
    # Rear darkwood & crimson back sill (y=3..5)
    c.hline(3, 60, 3, flw[4])
    c.hline(3, 60, 4, red[2])
    c.hline(3, 60, 5, nav[1])       # rear tatami heri cloth border

    # Two cozy VIP tatami bays: Left Bay (x=5..30), Right Bay (x=33..58), y=6..16
    for bx0, bx1 in ((5, 30), (33, 58)):
        c.rect(bx0, 6, bx1, 16, mid[6])
        for ty in range(6, 17):
            for tx in range(bx0, bx1 + 1):
                if (ty - 6) % 3 == 1:
                    c.px(tx, ty, mid[5] if (tx + ty) % 4 != 0 else mid[6])
                elif (tx + ty * 2) % 7 == 0:
                    c.px(tx, ty, yel[4] if tx < bx0 + 16 else mid[7])
        # Indigo tatami border strips on left & right of each bay
        c.vline(bx0, 6, 16, nav[2])
        c.vline(bx1, 6, 16, nav[1])

    # Low central crimson-lacquered wooden box divider between Bay 1 & Bay 2 (x=31..32, y=4..16)
    c.vline(31, 4, 16, red[4])
    c.vline(32, 4, 16, mapl[1])
    c.rect(31, 4, 32, 5, cha[7])

    # --- 2) Left VIP Bay: Plump Zabuton Cushions & Open Makunouchi Bento Box (x=7..28, y=7..15) ---
    # Left guest zabuton silk cushion (x=7..14, y=8..14)
    c.rect(7, 8, 14, 14, nav[1])
    c.rect(8, 8, 13, 13, nav[3])
    c.hline(8, 12, 8, blu[4])
    c.rect(10, 10, 11, 11, cha[7])  # gold center tuft

    # Open 4-compartment Black & Vermilion Lacquer Makunouchi Bento Box (x=17..26, y=8..15)
    c.rect(17, 8, 26, 15, kur[0])
    c.frame(17, 8, 26, 14, red[3])
    # Internal red lacquer cross-dividers
    c.vline(21, 9, 13, red[2])
    c.hline(18, 25, 11, red[2])
    # Compartment 1 (top-left: white sesame rice + red umeboshi plum)
    c.rect(18, 9, 20, 10, whi[6])
    c.px(19, 9, red[3])
    # Compartment 2 (top-right: golden rolled tamagoyaki omelette)
    c.rect(22, 9, 25, 10, org[5])
    c.px(23, 9, yel[5])
    # Compartment 3 (bottom-left: pink-and-white kamaboko fishcake + grilled prawn)
    c.rect(18, 12, 20, 13, pnk[4])
    c.px(18, 12, whi[6])
    # Compartment 4 (bottom-right: emerald edamame / greens)
    c.rect(22, 12, 25, 13, grn[4])
    c.px(24, 12, grn[5])
    # Pair of pale bamboo chopsticks resting beside bento (x=27..28, y=9..14)
    c.vline(28, 9, 14, yel[5])

    # --- 3) Right VIP Bay: Crimson Cushion, Sake Tray, Tokkuri Flasks & Cups (x=35..56, y=7..15) ---
    # Right guest plum-pink brocade zabuton cushion (x=48..55, y=8..14)
    c.rect(48, 8, 55, 14, pnk[1])
    c.rect(49, 8, 54, 13, pnk[3])
    c.hline(49, 53, 8, pnk[4])
    c.rect(51, 10, 52, 11, cha[7])

    # Glossy black-lacquered sake serving tray (x=35..45, y=9..15)
    c.rect(35, 9, 45, 15, kur[0])
    c.rect(36, 10, 44, 14, kur[2])
    c.frame(35, 9, 45, 14, cha[5])
    # Twin blue-and-white porcelain Tokkuri sake flasks (x=37..39 and x=40..42, y=7..13)
    for fx0, lit in ((37, True), (41, False)):
        c.rect(fx0, 10, fx0 + 2, 13, whi[6] if lit else crm[5])
        c.hline(fx0, fx0 + 2, 11, blu[3])   # blue porcelain band
        c.px(fx0 + 1, 9, crm[5])            # narrow bottle neck
        c.px(fx0 + 1, 8, whi[6])            # flared pouring lip
    # Tiny red & white ochoko sake cups at front of tray
    c.px(39, 13, whi[6])
    c.px(43, 13, red[4])

    # --- 4) Iconic Front Vermilion-Lacquered Sajiki Balcony Railing & Giboshi Posts (x=2..61, y=14..28) ---
    # Top 3/4 vermilion handrail (y=16..18)
    c.hline(2, 61, 16, aka[6])      # bright sunlit top-left urushi highlight
    c.hline(2, 61, 17, red[3])
    c.hline(2, 61, 18, mapl[1])

    # Dark recessed shadow behind geometric balustrade lattice (y=19..24)
    c.rect(3, 19, 60, 24, kur[0])

    # Intricate vermilion geometric lattice balustrade (manji-kuzushi fretwork, y=19..24)
    for lx in range(4, 60):
        if lx % 4 == 0:
            c.vline(lx, 19, 24, red[3])
        elif lx % 4 == 2:
            c.px(lx, 20, red[3])
            c.px(lx, 22, red[2])
            c.px(lx, 24, red[2])
        else:
            c.px(lx, 21 if (lx // 2) % 2 == 0 else 23, red[3])
    c.hline(3, 60, 21, red[2])

    # Four sturdy vermilion newel posts topped with golden Giboshi onion finials (x=3, 21, 41, 59)
    for px0 in (3, 21, 41, 59):
        # Post shaft (y=16..26)
        c.rect(px0, 16, px0 + 1, 26, red[3])
        c.vline(px0, 16, 25, red[4])
        # Golden brass Giboshi finial cap (y=14..16)
        c.hline(px0, px0 + 1, 16, cha[6])
        c.px(px0, 15, yel[5])
        c.px(px0 + 1, 15, cha[7])
        c.px(px0, 14, org[5])

    # Heavy lower balcony timber fascia beam & carved brackets (x=2..61, y=25..28)
    c.hline(2, 61, 25, red[3])
    c.hline(2, 61, 26, dwd[2])
    c.hline(2, 61, 27, kur[1])
    for kx in range(6, 59, 8):
        c.rect(kx, 26, kx + 2, 28, cha[5])
        c.px(kx, 26, cha[7])

    # Two Festive Mini Glowing Chochin Crest Lanterns Hanging from Front Balcony Rail!
    for lcx, is_red in ((13, True), (50, False)):
        c.hline(lcx - 1, lcx + 1, 19, kur[0])
        c.hline(lcx - 1, lcx + 1, 25, kur[0])
        if is_red:
            c.rect(lcx - 2, 20, lcx + 2, 24, red[3])
            c.rect(lcx - 1, 21, lcx + 1, 23, org[5])
            c.px(lcx, 22, kur[0])   # crest mark
        else:
            c.rect(lcx - 2, 20, lcx + 2, 24, crm[5])
            c.rect(lcx - 1, 21, lcx + 1, 23, whi[6])
            c.px(lcx, 22, red[3])   # red crest mark
        c.px(lcx, 26, org[4])       # tiny bottom tassel

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-kab-lnt (4x2 = 64x32, Class A)
# 극장 처마 줄줄이 매달린 흰색·붉은 제등
# Horizontal timber beam hung with five bright alternating red and white theater lanterns.
# ---------------------------------------------------------------------------
def make_kab_lnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    nav = R["navy"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow under left/right freestanding eave trestle posts + soft lantern ground pools
    c.rect(2, 28, 9, 29, asp[0])
    c.rect(54, 28, 61, 29, asp[0])
    c.hline(10, 53, 29, asp[1])

    # --- 1) Left & Right Timber Support Posts & Trestle Feet (x=2..8, x=55..61, y=6..28) ---
    for side, px0 in (("L", 4), ("R", 57)):
        c.rect(px0, 6, px0 + 2, 27, dwd[0])
        c.vline(px0 + 1, 7, 26, flw[4] if side == "L" else flw[3])
        if side == "L":
            c.vline(px0, 7, 25, ced[5])
        # Broad mortised wooden shoe base (y=25..28)
        fx0 = px0 - 2
        c.rect(fx0, 26, fx0 + 6, 28, dwd[0])
        c.hline(fx0 + 1, fx0 + 5, 25, flw[4] if side == "L" else flw[3])
        c.hline(fx0 + 1, fx0 + 5, 26, wod[3])
        c.px(px0 + 1, 26, cha[6])   # brass peg

    # --- 2) Overhead 3/4 Cedar Eave Crossbeam, Ibushi Weather Cap & Mizuhiki Valance (x=1..62, y=2..11) ---
    # Slim pitched dark ibushi tile coping along beam top (y=2..4)
    c.hline(2, 61, 2, ibu[5])
    for tx in range(1, 63):
        c.px(tx, 3, ibu[4] if tx % 3 == 0 else kaw[2])
        c.px(tx, 4, ibu[6] if tx % 3 == 0 else kaw[1])

    # Horizontal 3/4 cedar timber crossbeam (y=5..8)
    c.rect(2, 5, 61, 8, dwd[1])
    c.hline(2, 61, 5, ced[6])       # sunlit top-left timber arris
    c.hline(2, 61, 6, flw[4])
    c.hline(2, 61, 7, wod[3])
    # Brass corner brackets on beam ends
    for bx0 in (2, 59):
        c.rect(bx0, 5, bx0 + 2, 7, cha[6])
        c.px(bx0, 5, cha[7])

    # Festive Indigo Kabuki Mizuhiki Cloth Valance Hanging Under Beam (x=7..56, y=8..10)
    for vx in range(7, 57):
        c.px(vx, 8, nav[1])
        c.px(vx, 9, nav[3] if (vx % 10) in (3, 4, 5, 6) else nav[2])
        if (vx % 10) == 5:
            c.px(vx, 9, cha[7])     # tiny gold crest dot above each lantern
        if vx % 2 == 0:
            c.px(vx, 10, nav[1])

    # --- 3) Five Glowing Alternating Red & White Theater Chochin Lanterns (cx = 12, 22, 32, 42, 52) ---
    lantern_specs = [
        (12, True),   # 1. Crimson lantern
        (22, False),  # 2. White lantern
        (32, True),   # 3. Center Crimson lantern
        (42, False),  # 4. White lantern
        (52, True),   # 5. Crimson lantern
    ]
    for cx, is_red in lantern_specs:
        # Brass hanger hook & upper black-lacquered wooden collar (y=10..12)
        c.px(cx, 10, cha[7])
        c.hline(cx - 2, cx + 2, 11, kur[2])
        c.hline(cx - 2, cx + 2, 12, kur[0])

        # Plump barrel-ribbed glowing paper lantern body (x=cx-3..cx+3, y=13..22)
        for ly in range(13, 23):
            half_w = 2 if ly in (13, 22) else 3
            is_rib = (ly in (15, 18, 20))
            for dx in range(-half_w, half_w + 1):
                lx = cx + dx
                dist = abs(dx) + abs(ly - 17.5) * 0.35
                if is_red:
                    if dx == -half_w and ly < 19:
                        col = aka[6] if not is_rib else red[3]   # top-left warm rim glow
                    elif dist < 1.5:
                        col = yel[5] if (dx == 0 and ly == 17) else org[5]
                    elif dist < 2.6:
                        col = org[4] if not is_rib else red[3]
                    elif dx == half_w:
                        col = mapl[1] if is_rib else red[1]
                    else:
                        col = red[3] if not is_rib else red[2]
                else:
                    if dx == -half_w and ly < 19:
                        col = whi[6] if not is_rib else crm[5]
                    elif dist < 1.6:
                        col = yel[5] if (dx == 0 and ly == 17) else whi[6]
                    elif dist < 2.6:
                        col = crm[6] if not is_rib else crm[4]
                    elif dx == half_w:
                        col = crm[3]
                    else:
                        col = crm[5] if not is_rib else crm[4]
                c.px(lx, ly, col)

        # Bold Kabuki Theater Crest & Brush Calligraphy on Front of Each Lantern!
        if is_red:
            # Dark sumi-ink vertical character flanked by white crest ring accents
            c.px(cx, 15, kur[0])
            c.px(cx - 1, 16, whi[6])
            c.px(cx, 17, kur[0])
            c.px(cx + 1, 16, whi[5])
            c.px(cx, 19, kur[0])
        else:
            # Vermilion top/bottom crest stripes & crisp black kanji down center
            c.hline(cx - 2, cx + 2, 14, red[3])
            c.hline(cx - 2, cx + 2, 21, red[3])
            c.px(cx, 16, kur[0])
            c.px(cx - 1, 17, kur[1])
            c.px(cx + 1, 17, kur[1])
            c.px(cx, 18, kur[0])
            c.px(cx, 19, kur[0])

        # Lower black-lacquered collar & swaying golden-crimson silk tassel (y=23..26)
        c.hline(cx - 2, cx + 2, 23, kur[1])
        c.px(cx, 24, cha[7])
        c.px(cx, 25, red[3] if is_red else org[5])
        c.px(cx, 26, red[4] if is_red else org[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-kab-drum (3x3 = 48x48, Class A)
# 극장 입구 홍보용 대형 북(야구라다이코)
# Tall wooden kabuki drum stand decorated with clan crests and crimson tassels.
# ---------------------------------------------------------------------------
def make_kab_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    brk = R["brick"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wide 4-legged yagura turret stand
    c.rect(5, 44, 42, 46, asp[0])
    c.hline(8, 39, 47, asp[1])

    # --- 1) Rear 3/4 Splayed Timber Legs & Cross-Braces (y=21..41) ---
    for step in range(20):
        # Rear-left leg sloping from (15, 21) down to (11, 40)
        rlx = 15 - (step // 5)
        # Rear-right leg sloping from (32, 21) down to (36, 40)
        rrx = 32 + (step // 5)
        ry = 21 + step
        c.rect(rlx, ry, rlx + 2, ry, dwd[1])
        c.px(rlx, ry, wod[3])
        c.rect(rrx - 2, ry, rrx, ry, dwd[0])
        c.px(rrx - 2, ry, dwd[2])
    c.hline(12, 35, 36, dwd[1])     # rear lower stretcher

    # --- 2) Festive Draped Yagura Bunting Curtain (Maku) in Mid-Turret (x=11..36, y=25..34) ---
    # Classic purple-indigo & crimson theater valance bearing golden theater mon crest
    c.rect(11, 25, 36, 33, nav[1])
    for mx in range(11, 37):
        band = ((mx - 11) // 4) % 2
        for my in range(26, 33):
            if band == 0:
                c.px(mx, my, nav[2] if mx < 25 else nav[1])
            else:
                c.px(mx, my, whi[5] if mx < 25 else crm[4])
        if mx % 2 == 0:
            c.px(mx, 34, cha[6])    # golden fringe along bottom of bunting
    # Central crimson-and-gold circular theater medallion sewn onto the bunting (cx=23.5, cy=29.5)
    c.ellipse(23.5, 29.5, 3.5, 3.2, red[2])
    c.ellipse(23.5, 29.5, 2.3, 2.1, cha[7])
    c.px(23, 29, red[3])
    c.px(24, 30, red[3])

    # --- 3) Front Splayed Heavy Cedar Yagura Turret Legs & Mortised Rails (y=19..45) ---
    # Upper & lower horizontal front cross-rails
    c.rect(10, 23, 37, 25, dwd[0])
    c.hline(11, 36, 23, ced[5])     # 3/4 top bevel of upper cross-beam
    c.hline(11, 36, 24, flw[3])

    c.rect(7, 38, 40, 40, dwd[0])
    c.hline(8, 39, 38, ced[5])      # 3/4 top bevel of lower cross-beam
    c.hline(8, 39, 39, flw[3])

    # Splayed front-left leg (x=12 at y=19 -> x=6 at y=44) & front-right leg (x=35 at y=19 -> x=41 at y=44)
    for step in range(27):
        ly = 19 + step
        flx = 12 - (step * 6) // 26
        frx = 35 + (step * 6) // 26
        # Left leg (3px thick, top-left lit)
        c.px(flx, ly, dwd[0])
        c.px(flx + 1, ly, ced[5] if step < 18 else flw[4])
        c.px(flx + 2, ly, flw[3])
        c.px(flx + 3, ly, dwd[1])
        # Right leg (3px thick)
        c.px(frx - 3, ly, dwd[1])
        c.px(frx - 2, ly, flw[3])
        c.px(frx - 1, ly, wod[3])
        c.px(frx, ly, dwd[0])

    # Brass kanagu joinery plates & studs at rail intersections + brass leg shoes
    for gx, gy in ((11, 24), (36, 24), (8, 39), (39, 39), (7, 44), (40, 44)):
        c.rect(gx, gy, gx + 1, gy + 1, cha[6])
        c.px(gx, gy, cha[7])

    # Pair of Pale Hinoki Bachi Drumsticks Slotted in Right Holster (x=37..42, y=27..34)
    c.line(38, 33, 41, 27, yel[5])
    c.line(39, 34, 42, 28, ced[6])
    c.rect(37, 31, 39, 33, red[3])  # red leather holster loop

    # --- 4) Massive 3/4 Barrel O-Daiko Drum Suspended in Carved Cradle (x=9..38, y=5..24) ---
    # Carved wooden saddle cradle arms supporting the drum belly (y=19..23)
    c.rect(14, 20, 33, 23, dwd[1])
    c.hline(15, 32, 21, cha[6])

    # 3/4 Barrel Body (x=15..36, y=5..22): rich crimson-lacquered keyaki wood visible on right/top 3/4 plane!
    for dy in range(5, 23):
        curve = int(round(2.5 * math.sin(((dy - 5) / 17.0) * math.pi)))
        bx0 = 16 - curve // 2
        bx1 = 34 + curve
        for bx in range(bx0, bx1 + 1):
            if dy in (5, 22) or bx == bx1:
                c.px(bx, dy, dwd[0])
            elif dy <= 8:
                c.px(bx, dy, brk[5] if bx < 29 else brk[4])  # sunlit upper barrel curve
            elif dy <= 13:
                c.px(bx, dy, brk[4] if (bx + dy) % 4 != 0 else red[3])
            elif dy <= 18:
                c.px(bx, dy, brk[2] if bx < 31 else mapl[1])
            else:
                c.px(bx, dy, dwd[1])

    # Golden Maki-e band & heavy brass carrying ring on visible right barrel body (x=29..34, y=8..19)
    for dy in range(7, 21):
        c.px(30, dy, cha[6] if dy < 15 else cha[5])
    c.rect(31, 12, 33, 15, cha[7])
    c.px(32, 13, dwd[1])            # brass ring center

    # Double row of black iron Byo tack studs along drumhead rim (x=25..28, y=6..21)
    for dy in range(7, 21, 2):
        rx_stud = 25 + int(round(1.8 * math.sin(((dy - 5) / 17.0) * math.pi)))
        c.px(rx_stud, dy, kur[0])
        c.px(rx_stud + 1, dy + 1, kur[1])

    # Taut 3/4 Front-Left Cream Cowhide Drumhead (cx=18.5, cy=13.5, rx=7.5, ry=8.5)
    c.ellipse(18.5, 13.5, 7.6, 8.6, kur[0])     # dark outer hide rim + tack ring
    c.ellipse(18.5, 13.5, 6.6, 7.6, crm[5])     # warm cream drumskin
    c.ellipse(17.8, 12.8, 5.2, 6.0, crm[6])     # sunlit top-left skin sheen
    c.ellipse(17.2, 11.5, 3.0, 3.4, whi[6])
    # Ring of black iron byo tacks around circumference of drumhead
    for ang_deg in range(0, 360, 30):
        rad = math.radians(ang_deg)
        tx = int(round(18.5 + 6.8 * math.cos(rad)))
        ty = int(round(13.5 + 7.8 * math.sin(rad)))
        c.px(tx, ty, kur[0])

    # Iconic Swirling Black-and-Gold Mitsudomoe Crest Painted on Drumhead (cx=18.5, cy=13.5)
    c.ellipse(18.5, 13.5, 3.8, 4.3, cha[6])
    c.ellipse(18.5, 13.5, 2.8, 3.3, crm[6])
    tomoe_pts = [
        # Upper comma
        (18, 11, kur[0]), (19, 11, kur[0]), (17, 12, kur[1]), (18, 12, kur[0]),
        # Lower-left comma
        (16, 14, kur[0]), (17, 15, kur[0]), (16, 15, kur[1]),
        # Lower-right comma
        (20, 14, kur[0]), (20, 15, kur[0]), (19, 16, kur[1]),
        # Gold center sparkle
        (19, 13, cha[7]), (18, 14, org[5]),
    ]
    for tx, ty, tc in tomoe_pts:
        c.px(tx, ty, tc)

    # --- 5) Lush Crimson Silk Ropes, Hanging Tassels & Overhead Golden Kaen Finial ---
    # Heavy braided crimson-and-gold suspension cords & side tassels (x=8..10 and x=37..39, y=12..24)
    for tx0, lit in ((8, True), (37, False)):
        c.px(tx0 + 1, 12, cha[7])
        c.rect(tx0 + 1, 13, tx0 + 2, 15, org[5] if lit else org[4])
        c.rect(tx0, 16, tx0 + 2, 21, red[3] if lit else red[2])
        c.vline(tx0, 16, 20, red[4] if lit else red[3])
        c.hline(tx0, tx0 + 2, 16, cha[7])   # gold tassel knot collar
        c.px(tx0, 22, red[3])
        c.px(tx0 + 2, 22, red[2])

    # Ornate Gilded Flame & Sun Finial (Kaen-daiko crest) atop Drum Barrel (x=21..27, y=1..5)
    finial = [
        (24, 1, yel[5]),
        (22, 2, org[5]), (24, 2, yel[5]), (26, 2, org[4]),
        (21, 3, cha[7]), (23, 3, yel[5]), (24, 3, red[3]), (25, 3, cha[7]), (27, 3, org[4]),
        (22, 4, org[5]), (23, 4, cha[7]), (24, 4, yel[5]), (25, 4, cha[6]), (26, 4, org[4]),
    ]
    for fx, fy, fc in finial:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-kab-prop (3x2 = 48x32, Class A)
# 분장실 가발·부채·화장 거울 분장대
# Backstage actor dressing desk cluttered with wooden wig stands, mirrors, and makeup jars.
# ---------------------------------------------------------------------------
def make_kab_prop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow under low backstage gakuya dressing desk
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Low 3/4 Cedar & Darkwood Backstage Dressing Desk (x=3..44, y=14..28) ---
    c.rect(3, 14, 44, 26, dwd[0])
    # Short sturdy corner legs (y=26..28)
    for lx0 in (4, 41):
        c.rect(lx0, 26, lx0 + 2, 28, dwd[0])
        c.px(lx0 + 1, 27, wod[2])

    # 3/4 Sunlit hinoki/cedar tabletop plane (x=4..43, y=15..20)
    c.rect(4, 15, 43, 20, flw[4])
    c.hline(4, 38, 15, ced[6])
    c.vline(4, 15, 20, ced[5])
    for ty in range(16, 20):
        for tx in range(5, 43):
            if (tx + ty * 3) % 7 == 0:
                c.px(tx, ty, ced[5])
            elif (tx - ty * 2) % 9 == 0:
                c.px(tx, ty, flw[3])
    c.hline(4, 43, 20, ced[6])      # crisp sunlit front tabletop arris

    # Small crimson backstage cloth runner laid on left-center of tabletop (x=6..18, y=16..19)
    c.rect(6, 16, 17, 19, red[2])
    c.hline(6, 17, 19, cha[6])

    # Front cabinet face with 3 drawers & brass pull rings (x=4..43, y=21..25)
    c.rect(4, 21, 43, 25, wod[2])
    for dx0, dx1 in ((6, 16), (18, 29), (31, 41)):
        c.rect(dx0, 22, dx1, 24, flw[2])
        c.hline(dx0, dx1, 22, flw[3])
        mid_x = (dx0 + dx1) // 2
        c.px(mid_x, 23, cha[7])     # brass ring pull
        c.px(mid_x + 1, 23, dwd[0])

    # --- 2) Left: Katsura-dai Wooden Stand Holding Ornate Kabuki Onnagata Wig (x=7..17, y=4..18) ---
    # Wooden pedestal base & upright T-post (x=9..14, y=13..18)
    c.rect(9, 17, 14, 18, dwd[1])
    c.hline(10, 13, 17, flw[4])
    c.vline(11, 12, 16, flw[3])
    c.vline(12, 12, 16, wod[2])

    # Sculpted mannequin head form under wig (x=10..13, y=10..13)
    c.rect(10, 10, 13, 13, ced[6])

    # Elaborate Glossy Black Edo Nihongami / Kabuki Wig (taka-shimada coiffure, x=7..16, y=4..14)
    # Sweeping side wings (bin) & top chignon (mage)
    c.ellipse(11.5, 8.5, 4.5, 3.8, kur[0])
    c.rect(9, 4, 14, 7, kur[0])     # high mage topknot roll
    c.rect(10, 4, 13, 6, kur[2])
    # Glossy blue-slate lacquer-oil hair highlights on top-left
    for hx, hy in ((8, 8), (9, 7), (10, 5), (11, 4), (8, 9), (14, 7)):
        c.px(hx, hy, ink[2])
    # Sweeping lower side-locks framing stand (y=10..13)
    c.rect(7, 9, 9, 13, kur[0])
    c.px(8, 10, kur[2])
    c.rect(14, 9, 16, 13, kur[0])
    # Ornate Golden Kanzashi Hairpins, Tortoiseshell Comb & Dangling Sakura Shidare Tassel!
    c.hline(10, 13, 6, cha[7])      # golden front comb (kushi)
    c.px(6, 6, yel[5])              # left projecting gold hairpin tip
    c.px(7, 7, cha[7])
    c.px(16, 6, pnk[4])             # right cherry-blossom kanzashi flower
    c.px(15, 7, red[4])
    c.px(17, 8, pnk[5])             # dangling blossom petal chain
    c.px(17, 10, pnk[4])

    # --- 3) Center: Black-Lacquer Kyodai Tilted Dressing Mirror Stand (x=19..29, y=3..18) ---
    # Lacquered mirror base box with tiny comb drawer (x=20..28, y=14..18)
    c.rect(20, 14, 28, 18, kur[0])
    c.rect(21, 15, 27, 17, kur[2])
    c.px(24, 16, cha[7])            # tiny gold drawer knob
    # Twin upright scrolled black-lacquer mirror pillars
    c.vline(20, 7, 15, kur[1])
    c.vline(28, 7, 15, kur[0])
    c.px(20, 6, cha[7])
    c.px(28, 6, cha[6])

    # Framed polished rectangular/oval Kabuki Makeup Mirror (x=20..28, y=3..13)
    c.rect(20, 3, 28, 13, kur[0])
    c.frame(21, 4, 27, 12, red[3])  # inner vermilion lacquer bezel
    c.rect(22, 5, 26, 11, gls[4])   # polished silver-blue mirror surface
    # Crisp diagonal specular mirror reflection glints
    c.line(22, 8, 25, 5, cwh[5])
    c.line(23, 10, 26, 7, gls[6])
    c.px(22, 5, whi[6])

    # --- 4) Right: Oshiroi White Powder Jar, Red Beni Kumadori Dish, Brushes & Stage Fan (x=30..42) ---
    # Blue-and-white ceramic brush pot with upright kabuki makeup brushes (x=30..33, y=9..16)
    c.rect(30, 12, 33, 16, whi[5])
    c.hline(30, 33, 14, blu[3])
    c.vline(30, 9, 11, cha[6])      # bamboo brush shaft 1 + white bristle tip
    c.px(30, 8, whi[6])
    c.vline(32, 8, 11, dwd[2])      # lacquer brush shaft 2 + crimson beni tip!
    c.px(32, 7, red[4])

    # Open white Oshiroi face-powder ceramic jar (x=35..38, y=12..15)
    c.rect(35, 12, 38, 15, crm[4])
    c.hline(35, 38, 12, whi[6])
    c.hline(36, 37, 13, whi[6])

    # Small vermilion Beni kumadori pigment saucer (x=31..34, y=17..19)
    c.rect(31, 17, 34, 19, whi[6])
    c.rect(32, 17, 33, 18, red[3])

    # Colorful Open Kabuki Prop Folding Fan lying at front-right corner (x=35..42, y=15..19)
    prop_fan = [
        (38, 19, cha[6]),
        (36, 18, red[3]), (37, 18, cha[7]), (38, 18, red[3]), (39, 18, cha[7]), (40, 18, red[2]),
        (35, 17, whi[6]), (36, 17, red[4]), (37, 17, org[5]), (38, 17, whi[6]), (39, 17, red[3]), (40, 17, org[5]), (41, 17, whi[5]),
        (36, 16, cha[7]), (37, 16, yel[5]), (38, 16, red[4]), (39, 16, yel[5]), (40, 16, cha[7]),
    ]
    for fx, fy, fc in prop_fan:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-kab-scrn (4x3 = 64x48, Class A)
# 벚꽃·금구름 화려한 오차야 4폭 금병풍
# Luminous gold-leaf folding screen adorned with blooming pink cherry blossoms.
# ---------------------------------------------------------------------------
def make_kab_scrn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    tel = R["teal"]
    mid = R["midori"]
    asp = R["asphalt"]

    # 4-panel wide zig-zag accordion folding screen layout
    hinge_x = [4, 18, 32, 46, 59]
    hinge_y = [8, 3, 8, 3, 8]
    panel_h = 36

    # Ground contact shadow following 4-panel zig-zag base
    col_top: dict[int, tuple[int, int]] = {}
    for p in range(4):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        ya, yb = hinge_y[p], hinge_y[p + 1]
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            yt = int(round(ya * (1 - t) + yb * t))
            col_top[x] = (yt, p)
            yb_col = yt + panel_h
            c.hline(x, x + 1, yb_col + 1, asp[0])
            c.px(x, yb_col + 2, asp[1])

    # --- 1) Glossy Black Urushi Frame, Crimson Silk Brocade Mounting & Luminous Gold Leaf ---
    for p in range(4):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        lit = (p % 2 == 0)  # Even panels catch bright top-left light
        top_bevel = kur[4] if lit else kur[2]
        brocade_c = red[2] if lit else mapl[2]
        gold_hi = yel[5] if lit else cha[7]
        gold_base = cha[7] if lit else org[4]
        gold_grid = cha[6] if lit else cha[5]

        for x in range(xa, xb + 1):
            yt, _ = col_top[x]
            yb = yt + panel_h
            is_stile = (x == xa or x == xb)

            # 3/4 Top black-lacquer frame thickness bevel (yt..yt+2)
            c.px(x, yt, kur[0])
            c.px(x, yt + 1, top_bevel)
            c.px(x, yt + 2, kur[1])

            if is_stile:
                c.vline(x, yt + 2, yb, kur[0] if x == xb else kur[2])
            else:
                # Top & bottom crimson-and-gold ochaya silk brocade borders
                c.px(x, yt + 3, brocade_c)
                c.px(x, yt + 4, cha[7] if (x + p) % 3 == 0 else brocade_c)
                c.px(x, yb - 3, cha[6] if (x + p) % 3 == 0 else brocade_c)
                c.px(x, yb - 2, brocade_c)
                c.px(x, yb - 1, kur[1])
                c.px(x, yb, kur[0])

                # Outer left/right brocade margins on Panel 0 & Panel 3, else hammered gold-leaf foil
                if (p == 0 and x == xa + 1) or (p == 3 and x == xb - 1):
                    c.vline(x, yt + 4, yb - 2, brocade_c)
                else:
                    for ry in range(5, panel_h - 3):
                        if ry % 6 == 0 or (x - xa) % 5 == 0:
                            gcol = gold_grid
                        elif ry < 13 and (x + ry) % 2 == 0:
                            gcol = gold_hi
                        else:
                            gcol = gold_base
                        c.px(x, yt + ry, gcol)

        # Engraved golden kanagu hinge & corner clasps
        for hx in (xa, xb):
            hy, _ = col_top[hx]
            for off, hc in ((2, yel[5]), (11, cha[7]), (24, cha[6]), (panel_h - 2, org[5])):
                c.px(hx, hy + off, hc)

    def paint_gold(x: int, rel_y: int, col: tuple[int, int, int, int]) -> None:
        if x not in col_top:
            return
        yt, p = col_top[x]
        xa, xb = hinge_x[p], hinge_x[p + 1]
        min_x = xa + 2 if p == 0 else xa + 1
        max_x = xb - 2 if p == 3 else xb - 1
        if min_x <= x <= max_x and 5 <= rel_y <= panel_h - 4:
            c.px(x, yt + rel_y, col)

    # --- 2) Luminous Embossed Suyari-Gasumi Golden Mist-Clouds ---
    cloud_bands = [
        (7, 23, 6), (10, 26, 7),
        (34, 55, 6), (37, 56, 7), (40, 54, 8),
        (6, 19, 24), (8, 22, 25),
    ]
    for cx0, cx1, ry in cloud_bands:
        for x in range(cx0, cx1 + 1):
            paint_gold(x, ry, crm[6] if (x + ry) % 2 == 0 else yel[5])

    # --- 3) Rinpa-Style Winding Indigo & Silver Stream Across Lower Panels 1..3 ---
    for sx in range(21, 57):
        wave_y = 28 + int(round(1.6 * math.sin((sx - 21) / 4.5)))
        for dy in range(4):
            ry = wave_y + dy
            if dy == 0:
                scol = whi[5] if sx % 3 == 0 else tel[4]
            elif dy == 1:
                scol = blu[4] if (sx + dy) % 2 == 0 else blu[3]
            elif dy == 2:
                scol = whi[6] if (sx % 5 == 0) else blu[2]
            else:
                scol = blu[1]
            paint_gold(sx, ry, scol)

    # Mossy spring bank at lower-left base of ancient cherry tree (Panel 0..1)
    for mx in range(6, 22):
        top_m = 29 if 9 <= mx <= 17 else 31
        for ry in range(top_m, 33):
            paint_gold(mx, ry, mid[4] if ry == top_m else mid[3])

    # --- 4) Ancient Gnarled Weeping Sakura Trunk & Arching Boughs Across All 4 Panels ---
    sakura_trunk = [
        # Moss-flecked dark cherry trunk rising in Panel 0-1 (x=10..15, rel_y=18..31)
        (10, 31, dwd[1]), (11, 31, wod[3]), (12, 31, wod[4]), (13, 31, dwd[2]),
        (11, 30, dwd[1]), (12, 30, wod[4]), (13, 30, wod[3]), (14, 30, dwd[2]),
        (11, 29, dwd[2]), (12, 29, wod[4]), (13, 29, mid[4]),
        (12, 28, dwd[1]), (13, 28, wod[3]), (14, 28, wod[4]),
        (12, 27, dwd[2]), (13, 27, wod[4]), (14, 27, dwd[2]),
        (13, 26, dwd[1]), (14, 26, wod[3]), (15, 26, wod[4]),
        (13, 25, dwd[2]), (14, 25, wod[4]), (15, 25, dwd[2]),
        (14, 24, dwd[1]), (15, 24, wod[3]), (16, 23, wod[4]), (16, 22, dwd[2]),
        (15, 21, dwd[1]), (16, 21, wod[3]), (17, 20, wod[4]),
        # Left branch into Panel 0
        (12, 23, dwd[2]), (11, 22, wod[3]), (10, 21, wod[4]), (9, 20, dwd[2]), (8, 19, dwd[1]),
        # Grand sweeping sakura bough arching across Panels 1 -> 2 -> 3 (x=17..51)
        (19, 19, wod[3]), (20, 18, wod[4]), (21, 18, dwd[2]), (22, 17, dwd[1]),
        (23, 17, wod[3]), (24, 16, wod[4]), (25, 16, dwd[2]), (26, 16, wod[3]),
        (27, 15, wod[4]), (28, 15, dwd[2]), (29, 16, dwd[1]), (30, 16, wod[3]),
        (31, 17, wod[4]), (33, 17, dwd[2]), (34, 16, wod[3]), (35, 15, wod[4]),
        (36, 15, dwd[2]), (37, 14, dwd[1]), (38, 14, wod[3]), (39, 15, wod[4]),
        (40, 15, dwd[2]), (41, 16, wod[3]), (42, 16, dwd[2]), (43, 15, wod[3]),
        (44, 15, dwd[1]), (45, 14, wod[3]), (47, 14, wod[4]), (48, 15, dwd[2]),
        (49, 16, dwd[1]), (50, 17, wod[3]),
        # Lower weeping branch over stream (Panels 2..3)
        (34, 18, dwd[2]), (35, 19, wod[3]), (36, 20, dwd[1]), (38, 21, wod[3]), (39, 22, dwd[2]),
    ]
    for bx, by, bc in sakura_trunk:
        paint_gold(bx, by, bc)

    # --- 5) Lush Blooming Pink Sakura Blossom Clouds & Drifting Petals Over Stream ---
    blossom_clusters = [
        (8, 17, 3), (13, 17, 4), (17, 15, 4), (22, 14, 5),
        (27, 12, 5), (31, 14, 4), (36, 12, 5), (41, 13, 4),
        (45, 12, 4), (50, 14, 4), (38, 20, 3), (43, 19, 3),
    ]
    for bcx, bcy, rad in blossom_clusters:
        for dy in range(-3, 3):
            for dx in range(-rad, rad + 1):
                if abs(dx) + abs(dy) * 1.7 <= rad + 0.6:
                    h_val = (bcx * 3 + dx * 5 + dy * 7) % 9
                    if dy <= -2 or (dy == -1 and dx <= 0 and h_val < 5):
                        bcol = whi[6] if h_val % 2 == 0 else pnk[5]
                    elif h_val == 0:
                        bcol = red[3]   # deep crimson sakura stamen heart
                    elif dy >= 1:
                        bcol = pnk[3] if h_val % 2 == 0 else pnk[2]
                    else:
                        bcol = pnk[4] if h_val < 6 else pnk[5]
                    paint_gold(bcx + dx, bcy + dy, bcol)

    # Drifting sakura petals floating through golden air & onto the indigo stream!
    petals = [
        (16, 23, pnk[5]), (19, 25, whi[6]), (24, 22, pnk[4]), (27, 25, pnk[5]),
        (29, 29, pnk[5]), (35, 25, whi[6]), (41, 24, pnk[4]), (44, 28, pnk[5]),
        (48, 22, whi[6]), (52, 20, pnk[4]), (53, 25, pnk[5]), (50, 29, whi[6]),
    ]
    for px, py, pcol in petals:
        paint_gold(px, py, pcol)

    # Artist's vermilion Rinpa seal stamp in lower-right corner of Panel 3
    paint_gold(55, 25, red[3])
    paint_gold(55, 26, red[2])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-kab-braz (2x2 = 32x32, Class A)
# 겨울 연회장 금박 칠기 대형 화로
# Round crimson-and-gold lacquered charcoal warmer with brass rim and iron tongs.
# ---------------------------------------------------------------------------
def make_kab_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    kin = R["kinari"]
    stn = R["stone"]
    stl = R["steel"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath round banquet hibachi brazier
    c.ellipse(15.5, 28.0, 10.5, 2.5, asp[0])
    c.hline(8, 23, 30, asp[1])

    # --- 1) Three Carved Black-Lacquer Bracket Feet & Base Ring (x=6..25, y=24..29) ---
    c.ellipse(15.5, 25.5, 8.8, 2.6, kur[0])
    c.ellipse(15.5, 25.0, 8.0, 2.0, kur[2])
    # Three short cabriole urushi feet (left, center-front, right) with golden tips
    for fx0 in (7, 15, 22):
        c.rect(fx0, 26, fx0 + 2, 28, kur[0])
        c.px(fx0 + 1, 27, kur[3])
        c.px(fx0 + 1, 28, cha[6])

    # --- 2) Plump Barrel-Curved Crimson Urushi & Gold Maki-e Bowl (x=4..27, y=10..25) ---
    for by in range(11, 26):
        t = (by - 11) / 14.0
        rx = 11.4 - 2.6 * ((t - 0.38) ** 2) * 2.2
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        for bx in range(x0, x1 + 1):
            nx = (bx - 15.5) / max(rx, 1.0)
            if bx == x0 or bx == x1 or by == 25:
                col = kur[0]
            elif nx < -0.55 and by < 21:
                col = aka[6] if by < 16 else red[4]      # glossy top-left lacquer specular gleam
            elif nx < -0.15:
                col = red[3] if by < 22 else red[2]
            elif nx < 0.35:
                col = red[2] if by < 22 else mapl[2]
            elif nx < 0.72:
                col = mapl[1]
            else:
                col = red[0]
            c.px(bx, by, col)

    # Ornate Gold Maki-e Peony-Scroll & Banquet Crest Band around Belly (y=17..22)
    makie_pts = [
        # Central golden floral medallion (x=14..17, y=18..21)
        (15, 18, yel[5]), (16, 18, cha[7]),
        (14, 19, cha[7]), (15, 19, org[5]), (16, 19, yel[5]), (17, 19, cha[6]),
        (14, 20, org[4]), (15, 20, cha[7]), (16, 20, org[5]), (17, 20, cha[5]),
        (15, 21, cha[6]), (16, 21, org[4]),
        # Sweeping golden karakusa arabesque tendrils left & right
        (9, 18, cha[7]), (10, 19, yel[5]), (11, 20, cha[6]), (12, 19, org[5]), (8, 20, cha[6]),
        (19, 19, cha[6]), (20, 20, cha[5]), (21, 19, org[4]), (22, 18, cha[6]), (23, 20, cha[5]),
    ]
    for mx, my, mc in makie_pts:
        c.px(mx, my, mc)

    # Twin Gilded Brass Lion-Ring Handles on Left & Right Sides (x=3..4, x=27..28, y=16..20)
    for hx, lit in ((3, True), (28, False)):
        c.px(hx, 16, cha[7] if lit else cha[6])
        c.px(hx, 17, yel[5] if lit else org[4])
        c.px(hx, 18, dwd[0])
        c.px(hx, 19, cha[6] if lit else cha[5])

    # --- 3) Wide 3/4 Top Gleaming Brass Collar Rim & Combed Grey-White Ash Bed (y=6..15) ---
    # Outer brass rim collar
    c.ellipse(15.5, 11.0, 11.0, 4.6, dwd[1])
    c.ellipse(15.5, 10.8, 10.2, 4.0, cha[6])
    # Top-left bright gold/brass specular arc along upper-left rim
    for rx in range(7, 21):
        c.px(rx, 7 if 11 <= rx <= 19 else 8, yel[5] if rx < 16 else cha[7])
    c.hline(9, 22, 14, cha[7])      # bright front brass lip catching ember & top light

    # Recessed combed white-grey ash bed (hai, cx=15.5, cy=11.0, rx=8.2, ry=2.8)
    c.ellipse(15.5, 11.0, 8.3, 2.8, stn[2])
    c.ellipse(15.5, 11.1, 7.6, 2.3, kin[4])
    for ax in range(9, 23):
        if ax % 2 == 0:
            c.px(ax, 10, kin[5])
            c.px(ax, 12, kin[3])

    # --- 4) Glowing Bincho-tan Charcoal Mound, Mini Iron Kettle & Brass/Iron Hibashi Tongs ---
    # Glowing crimson-amber charcoal cluster in center-right of ash bed (x=14..20, y=9..12)
    charcoal_pts = [
        (14, 10, kur[1]), (15, 9, kur[2]), (16, 9, red[3]), (17, 9, kur[1]),
        (14, 11, red[3]), (15, 10, org[5]), (16, 10, yel[5]), (17, 10, org[5]), (18, 10, kur[1]),
        (15, 11, yel[5]), (16, 11, org[5]), (17, 11, red[4]), (18, 11, red[3]), (19, 11, kur[0]),
        (16, 12, red[3]), (17, 12, org[4]),
    ]
    for cx, cy, cc in charcoal_pts:
        c.px(cx, cy, cc)

    # Small round cast-iron Tetsubin sake/tea kettle resting on ash trivet on left (x=9..13, y=6..11)
    c.rect(9, 8, 13, 11, stl[1])
    c.rect(10, 8, 12, 10, stl[2])
    c.px(10, 8, stl[4])             # top-left cast-iron sheen
    c.px(11, 7, cha[7])             # brass lid knob
    c.hline(10, 12, 6, stl[2])      # arched iron kettle handle
    c.px(9, 7, stl[2])
    c.px(13, 7, stl[1])
    c.px(8, 9, stl[3])              # tiny kettle spout + wisp of white steam
    c.px(8, 5, whi[6])

    # Slender Iron & Brass Hibashi Fire-Tongs Resting Diagonally Across Front-Right Rim (x=18..25, y=10..15)
    c.line(18, 11, 24, 14, stl[5])
    c.line(19, 10, 25, 13, stl[4])
    c.px(24, 14, cha[7])            # brass tong grip end 1
    c.px(25, 13, yel[5])            # brass tong grip end 2

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-kab-walk (4x2 = 64x32, Class C, decal=True)
# 관객석 관통 가부키 하나미치(꽃길) 무대(바닥)
# Walkable pale cypress raised kabuki hanamichi stage walkway planks.
# ---------------------------------------------------------------------------
def make_kab_walk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    kur = R["kuro"]

    # Walkable Class C decal: tiles horizontally seamlessly across x=0..63!
    # Calm pale-hinoki cypress palette on walkable deck (y=4..25) so RPG sprites stand out crisply,
    # framed by authentic raised hanamichi stage curbs along y=1..3 (rear edge) and y=26..30 (front 3/4 riser).

    # --- 1) Rear Raised Stage Curb Rail (x=0..63, y=1..3) ---
    c.hline(0, 63, 1, wod[2])
    c.hline(0, 63, 2, flw[4])       # 3/4 top bevel of rear curb timber
    c.hline(0, 63, 3, flw[3])
    for sx in range(7, 64, 16):
        c.px(sx, 2, cha[6])         # flush brass nailhead cap every tile

    # --- 2) Main Walkable Pale Hinoki Cypress Plank Deck (x=0..63, y=4..25) ---
    # 5 horizontal hinoki stage boards: y=4..7, 8..11, 12..16, 17..20, 21..25
    plank_seams = {8, 12, 17, 21}
    butt_joints = {
        0: (14, 46),
        1: (30,),
        2: (8, 54),
        3: (20, 44),
        4: (12, 38),
    }

    def plank_idx(y: int) -> int:
        if y < 8:
            return 0
        if y < 12:
            return 1
        if y < 17:
            return 2
        if y < 21:
            return 3
        return 4

    for y in range(4, 26):
        p_i = plank_idx(y)
        for x in range(64):
            if y in plank_seams:
                # Calm warm plank groove seam
                c.px(x, y, ced[4] if (x + y) % 7 != 0 else flw[3])
            else:
                # Smooth pale hinoki cypress grain (low contrast, calm figure-ground)
                g = (x * 3 + p_i * 11 + y * 5) % 13
                if y == 4 or (y - 1 in plank_seams and g < 5):
                    col = ced[6]
                elif g in (0, 5):
                    col = yel[4]
                elif g in (2, 9):
                    col = flw[5]
                else:
                    col = ced[5]
                c.px(x, y, col)

        # Staggered vertical plank butt-joints & tiny wooden dowels
        for jx in butt_joints[p_i]:
            if y not in plank_seams:
                c.px(jx, y, flw[3])
                if y in (6, 10, 14, 19, 23):
                    c.px((jx - 2) % 64, y, ced[4])
                    c.px((jx + 2) % 64, y, ced[4])

    # --- 3) Iconic Flush Suppon (すっぽん) Kabuki Actor Lift Trapdoor in Center (x=21..42, y=7..22) ---
    # Keeps low calm contrast inside deck while unmistakably identifying the Kabuki Hanamichi!
    c.frame(21, 7, 42, 22, flw[3])
    c.hline(22, 41, 8, ced[6])      # subtle top-left inner bevel of flush trapdoor hatch
    c.vline(22, 8, 21, ced[6])
    c.hline(22, 41, 21, ced[4])
    c.vline(41, 8, 21, ced[4])
    # Flush corner brass inlay L-plates on the Suppon hatch corners
    for cx0, cy0, dx, dy in ((22, 8, 1, 1), (41, 8, -1, 1), (22, 21, 1, -1), (41, 21, -1, -1)):
        c.px(cx0, cy0, cha[6])
        c.px(cx0 + dx, cy0, cha[5])
        c.px(cx0, cy0 + dy, cha[5])
    # Flush recessed brass ring-pull in center-right of hatch
    c.px(39, 14, flw[3])
    c.px(39, 15, cha[6])

    # --- 4) Front 3/4 Raised Hanamichi Stage Edge, Crimson Foot-Trim & Timber Riser (x=0..63, y=25..30) ---
    c.hline(0, 63, 25, ced[6])      # sunlit front stage deck arris
    c.hline(0, 63, 26, flw[3])      # upper cedar fascia
    # Festive narrow crimson-lacquer & gold kabuki apron moulding strip along front edge (y=27)
    for x in range(64):
        if x % 16 in (7, 8):
            # Mini brass footlight / bracket plate along stage apron
            c.px(x, 27, cha[7] if x % 2 == 1 else cha[6])
        else:
            c.px(x, 27, red[2] if (x // 4) % 2 == 0 else kur[2])
    c.hline(0, 63, 28, flw[2])      # lower timber riser
    c.hline(0, 63, 29, wod[1])      # dark stage base sill
    c.hline(0, 63, 30, kur[0])      # crisp floor contact line

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-kab-curt", 4, 3, "Class A", make_kab_curt),
    ("se-w02-kab-sham", 3, 2, "Class A", make_kab_sham),
    ("se-w02-kab-sign", 4, 3, "Class A", make_kab_sign),
    ("se-w02-kab-box", 4, 2, "Class A", make_kab_box),
    ("se-w02-kab-lnt", 4, 2, "Class A", make_kab_lnt),
    ("se-w02-kab-drum", 3, 3, "Class A", make_kab_drum),
    ("se-w02-kab-prop", 3, 2, "Class A", make_kab_prop),
    ("se-w02-kab-scrn", 4, 3, "Class A", make_kab_scrn),
    ("se-w02-kab-braz", 2, 2, "Class A", make_kab_braz),
    ("se-w02-kab-walk", 4, 2, "Class C (decal)", make_kab_walk),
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
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b06 Kabuki Theater & Ochaya Stage (4x QA + 1x | sengoku-edo.json)",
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
