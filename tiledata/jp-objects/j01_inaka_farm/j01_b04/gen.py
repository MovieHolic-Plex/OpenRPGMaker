#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Rural Objects -- J01 (j01_inaka_farm), Batch j01_b04
(무인 야채 판매대 無人販売所 & 마을 직판장 바리에이션 10종)

Strict compliance:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} (av=0)
- Zero pure black #000000 (0px)
- Form-Class A / C 3/4 top-down orthographic projection (zero trapezoid, zero isometric side face)
"""

from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_4X_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.dot(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.dot(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, name: str) -> Path:
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_ground_shadow(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Grounded opaque 2-tier drop shadow shifted slightly bottom-right (top-left light)."""
    sh_outer = P["pavement"][0]
    sh_inner = P["asphalt"][0]
    cv.rect(x0 + 1, y_base - 1, min(cv.w - 1, x1 + 2), min(cv.h - 1, y_base + 1), sh_outer)
    cv.hline(x0 + 2, min(cv.w - 2, x1 + 1), y_base, sh_inner)
    cv.clear(x0 + 1, min(cv.h - 1, y_base + 1))
    cv.clear(min(cv.w - 1, x1 + 2), y_base - 1)


# ==============================================================================
# 1. jp-j01-mujin-stand-wood (3x2 = 48x32, Form-Class A)
# Iconic Japanese countryside cedar-roofed wooden unmanned veggie stand with
# hand-painted '100' sign, white daikon, red tomatoes, green cucumbers, red coin box
# ==============================================================================
def gen_mujin_stand_wood() -> None:
    cv = Canvas(48, 32)
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    red = P["red"]
    wh = P["white"]
    cr = P["cream"]
    fol = P["foliage"]
    grn = P["green"]

    draw_ground_shadow(cv, 3, 43, 30)

    # Parallel vertical timber posts
    for lx in (5, 40):
        cv.rect(lx, 10, lx + 2, 30, wd[2])
        cv.vline(lx, 10, 30, wd[0])
        cv.vline(lx + 1, 11, 29, ced[3])
        cv.vline(lx + 2, 10, 30, dw[2])

    # Under-shelf brace & lower crate storage
    cv.hline(8, 39, 27, wd[2])
    cv.hline(8, 39, 28, dw[2])
    cv.rect(10, 25, 20, 29, wd[3])
    cv.box_outline(10, 25, 20, 29, dw[1])
    cv.hline(11, 19, 26, ced[4])
    cv.hline(11, 19, 28, ced[2])

    # Recessed dark wooden stall interior cavity (x=7..39, y=10..24)
    cv.rect(7, 10, 39, 24, dw[1])
    for sy in (13, 17):
        cv.hline(8, 38, sy, dw[3])
        cv.hline(8, 38, sy + 1, dw[2])
    cv.vline(7, 10, 24, dw[3])
    cv.vline(39, 10, 24, dw[0])

    # Upper inner shelf (3/4 top deck y=16..17 + front lip y=18)
    cv.rect(8, 16, 36, 17, ced[3])
    cv.hline(8, 36, 18, wd[3])

    # Lower main display counter (3/4 top deck y=21..23 + front rail y=24..25)
    cv.rect(6, 21, 39, 23, ced[4])
    cv.hline(7, 38, 21, ced[5])
    cv.hline(6, 39, 24, ced[2])
    cv.hline(6, 39, 25, dw[2])
    cv.vline(5, 21, 25, dw[1])
    cv.vline(40, 21, 25, dw[1])

    # --- PRODUCE ---
    # 1) Upper-left: Glossy red tomatoes in shallow tray (x=8..15, y=13..17)
    cv.rect(8, 15, 15, 17, wd[4])
    cv.hline(8, 15, 17, wd[2])
    for tx, ty in ((9, 13), (12, 13), (10, 14), (13, 14)):
        cv.rect(tx, ty, tx + 1, ty + 1, red[3])
        cv.dot(tx, ty, red[5])
        cv.dot(tx + 1, ty, grn[3])

    # 2) Upper-right: Crisp dark-green Japanese cucumbers (x=28..35, y=14..17)
    for cy_off, cx in ((14, 29), (15, 28), (16, 29)):
        cv.hline(cx, cx + 5, cy_off, fol[3])
        cv.hline(cx + 1, cx + 4, cy_off, grn[3])
        cv.dot(cx + 1, cy_off, grn[4])
        cv.dot(cx + 5, cy_off, fol[1])

    # 3) Lower-left: Three distinct plump white Daikon radishes with leafy crowns (x=8..20, y=19..23)
    for dx, dy in ((9, 19), (13, 21), (16, 19)):
        # Leafy green crown pointing left
        cv.dot(dx - 2, dy, fol[4])
        cv.dot(dx - 1, dy, grn[4])
        cv.dot(dx - 1, dy + 1, fol[3])
        # Distinct white radish cylinder with crisp bottom shadow edge
        cv.hline(dx, dx + 3, dy, wh[6])
        cv.hline(dx, dx + 3, dy + 1, wh[4])
        cv.dot(dx + 4, dy, wh[5])
        cv.hline(dx, dx + 3, dy + 2, dw[2] if dy == 19 else ced[3])

    # 4) Lower-center/right: Tomato punnet + bundled green cucumbers with red band (x=22..35)
    cv.rect(22, 20, 27, 23, cr[4])
    for tx, ty in ((23, 19), (25, 19), (23, 21), (25, 21)):
        cv.rect(tx, ty, tx + 1, ty + 1, red[3])
        cv.dot(tx, ty, red[5])
    cv.rect(29, 19, 35, 22, fol[2])
    cv.hline(29, 35, 19, grn[4])
    cv.hline(29, 35, 21, grn[3])
    cv.vline(32, 19, 22, red[3])

    # --- RED TIN COIN BOX (3/4 box mounted on right post x=37..43, y=14..22) ---
    cv.box_outline(37, 14, 43, 22, red[0])
    cv.rect(38, 14, 42, 16, red[4])
    cv.hline(38, 42, 14, red[5])
    cv.hline(39, 41, 15, dw[0])  # coin slot
    cv.rect(38, 17, 42, 21, red[3])
    cv.hline(38, 42, 17, red[2])
    cv.rect(39, 18, 41, 20, wh[5])
    cv.dot(40, 19, red[2])

    # --- 3/4 PITCHED CEDAR PLANK ROOF (Form-Class A: unbroken 8px top slab y=1..8 + lip y=8..9) ---
    cv.box_outline(2, 1, 44, 9, dw[1])
    cv.hline(3, 43, 1, ced[5])
    cv.hline(3, 43, 2, ced[6])
    for ry, col in ((3, ced[5]), (4, ced[4]), (5, ced[4]), (6, ced[3]), (7, ced[3])):
        cv.hline(3, 43, ry, col)
    for sx in range(7, 42, 5):
        cv.vline(sx, 2, 7, wd[3])
        cv.vline(sx + 1, 3, 7, ced[5])
    cv.dot(14, 5, wd[3])
    cv.dot(30, 4, wd[3])
    # Unbroken sunlit front eave trim across full width (y=8) + shadow (y=9..10)
    cv.hline(3, 43, 8, ced[6])
    cv.hline(3, 43, 9, wd[2])
    cv.hline(5, 41, 10, dw[0])

    # --- HAND-PAINTED '100' WOODEN SIGN BOARD hung cleanly below eave (x=15..30, y=9..14) ---
    cv.box_outline(15, 9, 30, 14, wd[1])
    cv.rect(16, 10, 29, 13, cr[6])
    cv.hline(16, 29, 13, cr[4])
    # '1' at x=18
    cv.vline(18, 10, 12, red[2])
    cv.dot(17, 11, red[3])
    # '0' at x=20..22
    cv.box_outline(20, 10, 22, 12, red[2])
    # '0' at x=24..26
    cv.box_outline(24, 10, 26, 12, red[2])
    # Red yen mark at x=28
    cv.dot(28, 11, red[3])
    cv.dot(28, 12, red[2])

    cv.save("jp-j01-mujin-stand-wood")


# ==============================================================================
# 2. jp-j01-mujin-stand-tin (3x2 = 48x32, Form-Class A)
# Weathered corrugated-tin roof roadside farm stand stocked with red-netted
# orange mikan tangerines, round green cabbages, and hanging metal money tube
# ==============================================================================
def gen_mujin_stand_tin() -> None:
    cv = Canvas(48, 32)
    stl = P["steel"]
    kaw = P["kawara"]
    rt = P["rooftile"]
    wd = P["wood"]
    dw = P["darkwood"]
    ced = P["cedar"]
    org = P["orange"]
    red = P["red"]
    grn = P["green"]
    fol = P["foliage"]
    mos = P["moss"]
    yel = P["yellow"]
    cr = P["cream"]

    draw_ground_shadow(cv, 3, 43, 30)

    # Rustic dark timber posts
    for lx in (5, 39):
        cv.rect(lx, 10, lx + 2, 30, dw[3])
        cv.vline(lx, 10, 30, dw[0])
        cv.vline(lx + 1, 11, 29, wd[3])

    # Blue plastic harvest crate under table
    cv.rect(9, 25, 20, 29, P["blue"][2])
    cv.box_outline(9, 25, 20, 29, P["blue"][0])
    cv.hline(10, 19, 25, P["blue"][4])
    for hx in (12, 15, 17):
        cv.dot(hx, 27, P["blue"][0])

    # Recessed shadowed back wall & side framing
    cv.rect(7, 10, 39, 24, dw[1])
    for sy in (13, 17):
        cv.hline(8, 38, sy, dw[2])
    cv.vline(7, 10, 24, dw[2])

    # Stepped wooden produce deck (upper y=15..16, main y=20..23)
    cv.rect(8, 15, 37, 16, wd[4])
    cv.hline(8, 37, 17, dw[2])
    cv.rect(6, 20, 39, 23, wd[5])
    cv.hline(7, 38, 20, ced[4])
    cv.hline(6, 39, 24, wd[3])
    cv.hline(6, 39, 25, dw[1])

    # --- PRODUCE ---
    # Left side: Red-netted orange Mikan tangerine bags!
    mikan_bags = [(9, 12), (15, 12), (8, 18), (14, 19), (19, 18)]
    for bx, by in mikan_bags:
        cv.rect(bx, by, bx + 4, by + 3, red[2])
        cv.dot(bx + 1, by, org[4])
        cv.dot(bx + 3, by + 1, org[5])
        cv.dot(bx + 1, by + 2, org[4])
        cv.dot(bx + 2, by + 1, org[3])
        cv.dot(bx + 3, by + 2, org[4])
        cv.dot(bx + 2, by - 1, grn[4])
        cv.dot(bx + 3, by - 1, P["white"][5])

    # Right side: Distinct plump round green cabbages!
    cabbages = [(22, 11), (29, 11), (24, 17), (31, 17)]
    for cx, cy in cabbages:
        cv.rect(cx, cy + 1, cx + 5, cy + 4, fol[3])
        cv.rect(cx + 1, cy, cx + 4, cy + 4, grn[3])
        cv.rect(cx + 1, cy + 1, cx + 3, cy + 2, grn[4])
        cv.dot(cx + 2, cy + 1, mos[5])
        cv.dot(cx + 3, cy + 2, grn[5])
        cv.dot(cx, cy + 3, fol[1])
        cv.dot(cx + 5, cy + 4, fol[0])

    # Yellow price card clipped cleanly on front counter beam (x=19..25, y=23..25)
    cv.rect(19, 23, 25, 25, yel[4])
    cv.hline(20, 24, 24, red[2])

    # --- HANGING GALVANIZED METAL MONEY TUBE (x=40..44, y=12..24) ---
    cv.dot(41, 11, stl[4])
    cv.dot(42, 11, stl[2])
    cv.box_outline(40, 12, 44, 24, stl[0])
    cv.rect(41, 12, 43, 14, stl[5])
    cv.hline(41, 42, 13, stl[0])  # coin slot
    for ty in range(15, 24):
        cv.dot(41, ty, stl[5])
        cv.dot(42, ty, stl[4])
        cv.dot(43, ty, stl[2])
    cv.rect(42, 22, 43, 23, yel[3])
    cv.dot(42, 22, yel[5])

    # --- 3/4 WEATHERED CORRUGATED-TIN ROOF (Form-Class A: unbroken y=2..9) ---
    cv.hline(3, 43, 1, stl[1])
    for x in range(3, 44):
        phase = (x - 3) % 3
        if phase == 0:
            for y in range(2, 9):
                cv.dot(x, y, stl[6] if y <= 4 else stl[5])
            cv.dot(x, 9, stl[5])
            cv.dot(x, 10, stl[1])
        elif phase == 1:
            for y in range(2, 9):
                cv.dot(x, y, kaw[5] if y <= 5 else stl[3])
            cv.dot(x, 9, stl[3])
            cv.dot(x, 10, dw[0])
        else:
            for y in range(2, 9):
                cv.dot(x, y, stl[2])
            cv.dot(x, 9, stl[1])
            cv.dot(x, 10, dw[0])

    cv.vline(2, 2, 9, stl[0])
    cv.vline(44, 2, 9, stl[0])

    # Weathered rust patches on tin roof
    for rx, ry in ((9, 4), (10, 5), (11, 5), (27, 3), (28, 4), (35, 6), (36, 7), (37, 7)):
        cv.dot(rx, ry, rt[3] if (rx + ry) % 2 == 0 else rt[2])

    cv.save("jp-j01-mujin-stand-tin")


# ==============================================================================
# 3. jp-j01-mujin-stand-empty (3x2 = 48x32, Form-Class A)
# Late-afternoon sold-out rural unmanned veggie stall with wooden flip-sign,
# empty woven bamboo baskets, and locked metal coin box
# ==============================================================================
def gen_mujin_stand_empty() -> None:
    cv = Canvas(48, 32)
    st = P["stone"]
    cha = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    strw = P["straw"]
    kaw = P["kawara"]
    cr = P["cream"]
    yel = P["yellow"]
    red = P["red"]
    fol = P["foliage"]

    draw_ground_shadow(cv, 3, 44, 30)

    # Weathered gray-brown cedar posts
    for lx in (5, 40):
        cv.rect(lx, 10, lx + 2, 30, st[2])
        cv.vline(lx, 10, 30, dw[1])
        cv.vline(lx + 1, 11, 29, cha[4])

    cv.hline(8, 39, 27, st[2])
    cv.hline(8, 39, 28, dw[1])

    # Deep dusk-shadowed empty stall interior (x=7..39, y=10..24)
    cv.rect(7, 10, 39, 24, dw[0])
    for sy in (13, 17):
        cv.hline(8, 38, sy, dw[2])

    # Wide empty display shelf deck (3/4 top y=20..23 + front lip y=24..25)
    cv.rect(6, 20, 40, 23, cha[4])
    cv.hline(7, 39, 20, cha[5])
    cv.hline(6, 40, 24, wd[2])
    cv.hline(6, 40, 25, dw[1])

    # --- EMPTY WOVEN BAMBOO BASKETS (zaru) showing deep recessed empty woven bottoms ---
    for bx, by in ((8, 18), (19, 19), (29, 18)):
        # 9x5 oval 3/4 woven bamboo basket
        cv.hline(bx + 1, bx + 7, by, strw[5])
        cv.hline(bx + 1, bx + 7, by + 4, strw[2])
        cv.vline(bx, by + 1, by + 3, strw[4])
        cv.vline(bx + 8, by + 1, by + 3, strw[2])
        for ix in range(bx + 1, bx + 8):
            for iy in range(by + 1, by + 4):
                cv.dot(ix, iy, strw[2] if (ix + iy) % 2 == 0 else strw[0])
        # Inner shadow under back rim
        cv.hline(bx + 1, bx + 7, by + 1, strw[0])
    # One stray leftover green leaf scrap in middle basket
    cv.dot(23, 21, fol[3])
    cv.dot(24, 21, fol[4])

    # --- LOCKED METAL COIN BOX on right post (x=37..43, y=14..22) ---
    cv.box_outline(37, 14, 43, 22, kaw[0])
    cv.rect(38, 14, 42, 16, kaw[5])
    cv.hline(39, 41, 15, kaw[0])
    cv.rect(38, 17, 42, 21, kaw[3])
    cv.dot(40, 18, kaw[6])
    cv.rect(39, 19, 41, 21, yel[3])
    cv.dot(39, 19, yel[5])

    # --- HANGING WOODEN 'SOLD OUT' (売切) FLIP-SIGN in center (x=16..30, y=11..17) ---
    cv.vline(18, 10, 11, kaw[5])
    cv.vline(28, 10, 11, kaw[5])
    cv.box_outline(16, 11, 30, 17, wd[1])
    cv.rect(17, 12, 29, 16, cr[5])
    cv.hline(17, 29, 16, cr[3])
    # '売' (x=18..22)
    cv.hline(18, 22, 12, red[2])
    cv.vline(20, 12, 14, red[2])
    cv.hline(19, 21, 13, red[2])
    cv.hline(18, 22, 14, red[2])
    cv.dot(18, 15, red[2])
    cv.dot(22, 15, red[2])
    # '切' (x=24..28)
    cv.vline(24, 12, 15, red[2])
    cv.hline(24, 28, 13, red[2])
    cv.vline(28, 13, 15, red[2])
    cv.dot(26, 14, red[2])
    cv.dot(25, 15, red[2])

    # --- 3/4 WEATHERED SHINGLE ROOF with warm sunset highlight (y=1..9) ---
    cv.box_outline(3, 1, 43, 9, dw[1])
    cv.hline(4, 42, 1, cha[6])
    cv.hline(4, 42, 2, cha[5])
    for ry, col in ((3, st[5]), (4, st[4]), (5, st[4]), (6, st[3]), (7, st[2])):
        cv.hline(4, 42, ry, col)
    for rx in range(4, 16):
        cv.dot(rx, 3, cha[6] if rx < 10 else cha[5])
        cv.dot(rx, 4, cha[5] if rx < 11 else st[4])
    for sx in range(8, 41, 6):
        cv.vline(sx, 2, 7, st[1])
    cv.hline(4, 42, 8, cha[5])
    cv.hline(4, 42, 9, dw[2])
    cv.hline(6, 40, 10, dw[0])

    cv.save("jp-j01-mujin-stand-empty")


# ==============================================================================
# 4. jp-j01-mujin-stand-locker (3x3 = 48x48, Form-Class A)
# Modern rural Japanese coin-operated glass-door locker farmstand cabinet
# (コインロッカー直売) with sunlit top canopy, strawberry packs, eggs, veggies
# ==============================================================================
def gen_mujin_stand_locker() -> None:
    cv = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    stl = P["steel"]
    gls = P["glass"]
    grn = P["green"]
    fol = P["foliage"]
    red = P["red"]
    org = P["orange"]
    cr = P["cream"]
    cha = P["cha"]
    conc = P["concrete"]
    yel = P["yellow"]

    draw_ground_shadow(cv, 3, 44, 46)
    cv.rect(4, 43, 43, 45, conc[3])
    cv.hline(4, 43, 43, conc[5])
    cv.hline(4, 43, 45, conc[1])
    cv.vline(4, 43, 45, conc[1])
    cv.vline(43, 43, 45, conc[1])

    # --- 3/4 TOP METAL CANOPY ROOF (Form-Class A: 8px deep parallel top slab y=1..8) ---
    cv.box_outline(2, 1, 45, 9, stl[1])
    cv.hline(3, 44, 1, cw[5])
    for ry, col in ((2, cw[5]), (3, cw[4]), (4, cw[4]), (5, cw[3]), (6, cw[3]), (7, cw[2])):
        cv.hline(3, 44, ry, col)
    for sx in (11, 20, 28, 36):
        cv.vline(sx, 2, 7, cw[1])
        cv.vline(sx + 1, 2, 7, cw[5])
    cv.hline(3, 44, 8, wh[6])

    # Green farm-direct signboard fascia ('新鮮直売' y=9..14)
    cv.rect(3, 9, 44, 14, grn[2])
    cv.hline(3, 44, 9, grn[3])
    cv.hline(3, 44, 14, grn[0])
    cv.vline(3, 9, 14, grn[0])
    cv.vline(44, 9, 14, grn[0])

    # Left strawberry emblem badge (x=5..8, y=10..13)
    cv.rect(5, 10, 8, 13, wh[6])
    cv.rect(6, 11, 7, 12, red[3])
    cv.dot(6, 10, grn[3])

    # Crisp 4-kanji pixel lettering ('新' '鮮' '直' '売') across x=11..36, y=10..13
    # Char 1 '新' (x=11..15)
    for px, py in ((11,10),(12,10),(13,10),(12,11),(11,12),(12,12),(13,12),(12,13),(14,10),(15,10),(14,11),(14,12),(14,13),(15,12)):
        cv.dot(px, py, wh[6])
    # Char 2 '鮮' (x=17..21)
    for px, py in ((17,10),(18,10),(17,11),(18,11),(17,12),(18,13),(20,10),(21,10),(20,11),(19,12),(20,12),(21,12),(20,13)):
        cv.dot(px, py, wh[6])
    # Char 3 '直' (x=24..28)
    for px, py in ((24,10),(25,10),(26,10),(27,10),(28,10),(26,11),(25,11),(27,11),(25,12),(27,12),(24,13),(25,13),(26,13),(27,13),(28,13)):
        cv.dot(px, py, wh[6])
    # Char 4 '売' (x=31..35)
    for px, py in ((31,10),(32,10),(33,10),(34,10),(35,10),(33,11),(31,12),(32,12),(33,12),(34,12),(35,12),(32,13),(34,13)):
        cv.dot(px, py, wh[6])

    # Right yellow coin badge (x=38..42, y=10..13)
    cv.rect(38, 10, 42, 13, yel[4])
    cv.hline(39, 41, 11, red[2])
    cv.dot(40, 12, red[2])

    # Eave shadow onto cabinet (y=15)
    cv.hline(4, 43, 15, stl[0])

    # --- MAIN LOCKER CABINET BODY (x=4..43, y=16..42) ---
    cv.rect(4, 16, 43, 42, cw[4])
    cv.box_outline(4, 16, 43, 42, stl[1])
    cv.vline(5, 16, 42, wh[6])
    cv.vline(42, 16, 42, cw[2])

    col_xs = [6, 18, 30]
    row_ys = [17, 26, 35]
    contents = [
        ["strawberry", "strawberry", "empty"],
        ["eggs", "greens", "eggs"],
        ["roots", "cabbage", "empty"],
    ]

    for r_idx, cy in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            item = contents[r_idx][c_idx]
            cv.box_outline(cx, cy, cx + 10, cy + 7, stl[2])
            cv.rect(cx + 1, cy + 1, cx + 7, cy + 6, gls[1] if item == "empty" else gls[2])
            cv.hline(cx + 1, cx + 7, cy + 6, cw[3] if item != "empty" else gls[3])

            if item == "strawberry":
                cv.rect(cx + 2, cy + 4, cx + 6, cy + 5, gls[5])
                for sx, sy in ((cx + 2, cy + 3), (cx + 4, cy + 2), (cx + 5, cy + 3), (cx + 3, cy + 4)):
                    cv.dot(sx, sy, red[3])
                cv.dot(cx + 4, cy + 3, red[5])
                cv.dot(cx + 3, cy + 2, grn[4])
            elif item == "eggs":
                cv.rect(cx + 2, cy + 4, cx + 6, cy + 5, cr[3])
                for ex in (cx + 2, cx + 4, cx + 6):
                    cv.dot(ex, cy + 3, cha[6] if ex != cx + 4 else cr[6])
                    cv.dot(ex, cy + 4, cha[5])
            elif item == "greens":
                cv.rect(cx + 2, cy + 2, cx + 6, cy + 5, fol[3])
                cv.dot(cx + 3, cy + 2, grn[4])
                cv.dot(cx + 5, cy + 3, grn[5])
                cv.hline(cx + 3, cx + 5, cy + 5, wh[5])
            elif item == "roots":
                cv.hline(cx + 2, cx + 5, cy + 4, org[4])
                cv.hline(cx + 2, cx + 6, cy + 5, wh[5])
                cv.dot(cx + 6, cy + 3, grn[4])
            elif item == "cabbage":
                cv.rect(cx + 2, cy + 2, cx + 6, cy + 5, grn[3])
                cv.rect(cx + 3, cy + 2, cx + 5, cy + 4, grn[5])
                cv.dot(cx + 4, cy + 3, P["moss"][5])

            cv.dot(cx + 1, cy + 2, gls[5])
            cv.dot(cx + 2, cy + 1, gls[6])

            cv.rect(cx + 8, cy + 1, cx + 9, cy + 6, cw[2])
            cv.dot(cx + 8, cy + 1, red[3] if item != "empty" else stl[3])
            cv.dot(cx + 9, cy + 3, stl[0])
            cv.dot(cx + 8, cy + 5, yel[4])

    cv.save("jp-j01-mujin-stand-locker")


# ==============================================================================
# 5. jp-j01-mujin-stand-flowers (2x2 = 32x32, Form-Class A)
# Charming small roofed roadside unmanned cut-flower stand with water buckets
# overflowing with yellow sunflowers, pink cosmos, and white mums
# ==============================================================================
def gen_mujin_stand_flowers() -> None:
    cv = Canvas(32, 32)
    brk = P["brick"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    blu = P["blue"]
    stl = P["steel"]
    yel = P["yellow"]
    pnk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    fol = P["foliage"]
    grn = P["green"]
    red = P["red"]

    draw_ground_shadow(cv, 2, 28, 30)

    for lx in (3, 26):
        cv.rect(lx, 8, lx + 1, 29, wd[3])
        cv.vline(lx, 8, 29, dw[1])

    cv.rect(5, 8, 25, 22, dw[1])
    cv.rect(5, 18, 25, 20, ced[3])
    cv.hline(5, 25, 21, wd[2])
    cv.rect(4, 24, 27, 27, ced[4])
    cv.hline(4, 27, 24, ced[5])
    cv.hline(4, 27, 28, dw[2])

    # --- THREE WATER BUCKETS WITH 3/4 ELLIPTICAL RIMS & OVERFLOWING FLOWERS ---
    # 1) Left bucket (blue plastic pail x=5..10, y=19..26) -> Golden Sunflowers!
    cv.rect(5, 20, 10, 26, blu[3])
    cv.vline(5, 20, 26, blu[1])
    cv.vline(6, 21, 26, blu[4])
    cv.vline(10, 20, 26, blu[1])
    cv.hline(6, 9, 19, blu[5])
    cv.hline(6, 9, 20, blu[1])  # dark water rim inside bucket
    cv.rect(6, 13, 9, 19, fol[3])
    cv.dot(5, 15, grn[4])
    cv.dot(10, 16, grn[3])
    for sx, sy in ((5, 9), (8, 12)):
        cv.rect(sx, sy, sx + 2, sy + 2, yel[4])
        cv.dot(sx, sy, yel[5])
        cv.dot(sx + 1, sy - 1, yel[4])
        cv.dot(sx + 1, sy + 3, yel[3])
        cv.dot(sx - 1, sy + 1, yel[4])
        cv.dot(sx + 3, sy + 1, yel[3])
        cv.dot(sx + 1, sy + 1, wd[1])

    # 2) Center bucket (galvanized steel pail x=12..17, y=20..27) -> Pink Cosmos!
    cv.rect(12, 21, 17, 27, stl[4])
    cv.vline(12, 21, 27, stl[2])
    cv.vline(13, 22, 27, stl[5])
    cv.vline(17, 21, 27, stl[1])
    cv.hline(13, 16, 20, stl[6])
    cv.hline(13, 16, 21, stl[1])
    # Small '100' price label taped to center bucket front (x=13..16, y=23..25)
    cv.rect(13, 23, 16, 25, cr[6])
    cv.dot(14, 24, red[2])
    cv.dot(15, 24, red[3])
    cv.rect(12, 13, 17, 20, fol[2])
    cv.dot(13, 15, grn[4])
    cv.dot(16, 17, grn[3])
    for px, py, c1, c2 in ((12, 10, pnk[4], pnk[5]), (15, 11, pnk[3], pnk[4]), (13, 14, pnk[4], pnk[5]), (16, 14, pnk[2], pnk[4])):
        cv.rect(px, py, px + 1, py + 1, c1)
        cv.dot(px, py, c2)
        cv.dot(px + 1, py + 1, yel[4])

    # 3) Right bucket (emerald pail x=19..24, y=19..26) -> Crisp White Mums!
    cv.rect(19, 20, 24, 26, grn[2])
    cv.vline(19, 20, 26, grn[0])
    cv.vline(20, 21, 26, grn[3])
    cv.vline(24, 20, 26, grn[0])
    cv.hline(20, 23, 19, grn[4])
    cv.hline(20, 23, 20, grn[0])
    cv.rect(19, 14, 23, 19, fol[3])
    for mx, my in ((19, 11), (22, 10), (21, 13)):
        cv.rect(mx, my, mx + 1, my + 1, wh[6])
        cv.dot(mx + 1, my + 1, cr[5])
        cv.dot(mx, my + 1, wh[4])

    # --- SMALL RED COIN BOX on right post (x=25..29, y=13..18) ---
    cv.box_outline(25, 13, 29, 18, red[0])
    cv.hline(26, 28, 13, red[4])
    cv.dot(27, 14, dw[0])
    cv.rect(26, 15, 28, 17, red[3])
    cv.dot(27, 16, wh[6])

    # --- 3/4 TERRACOTTA RED PAINTED METAL MINI-ROOF (Form-Class A: unbroken y=1..7) ---
    cv.box_outline(2, 1, 29, 7, brk[0])
    cv.hline(3, 28, 1, brk[5])
    for ry, col in ((2, brk[5]), (3, brk[4]), (4, brk[4]), (5, brk[3]), (6, brk[2])):
        cv.hline(3, 28, ry, col)
    for sx in (7, 12, 17, 22, 26):
        cv.vline(sx, 2, 6, brk[1])
        cv.vline(sx + 1, 2, 5, brk[5])
    cv.hline(3, 28, 7, cr[5])
    cv.hline(4, 26, 8, dw[0])

    cv.save("jp-j01-mujin-stand-flowers")


# ==============================================================================
# 6. jp-j01-mujin-stand-eggs (2x2 = 32x32, Form-Class A)
# Cozy timber countryside fresh-egg unmanned shelf stocked with brown egg cartons,
# cute painted chicken sign, and red coin box
# ==============================================================================
def gen_mujin_stand_eggs() -> None:
    cv = Canvas(32, 32)
    fw = P["floorwood"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cha = P["cha"]
    cr = P["cream"]
    strw = P["straw"]
    wh = P["white"]
    red = P["red"]
    org = P["orange"]

    draw_ground_shadow(cv, 3, 28, 30)

    for lx in (4, 25):
        cv.rect(lx, 9, lx + 2, 30, wd[3])
        cv.vline(lx, 9, 30, dw[1])
        cv.vline(lx + 1, 10, 29, ced[4])
    cv.hline(6, 25, 27, wd[2])
    cv.hline(6, 25, 28, dw[1])

    cv.rect(6, 9, 25, 24, dw[1])
    cv.hline(7, 24, 13, dw[2])
    cv.hline(7, 24, 19, dw[2])

    # Two wooden shelves lined with golden straw bedding
    cv.rect(6, 16, 23, 17, strw[4])
    cv.hline(6, 23, 18, ced[3])
    cv.rect(5, 22, 25, 23, strw[4])
    cv.hline(5, 25, 24, ced[4])
    cv.hline(5, 25, 25, wd[2])

    # --- BROWN & CREAM EGG CARTONS / TRAYS ---
    # Upper shelf right: Plump brown eggs in molded tray (x=14..22, y=14..16)
    cv.rect(14, 15, 22, 16, cr[3])
    for ex in (15, 17, 19, 21):
        cv.dot(ex, 14, cha[6])
        cv.dot(ex, 15, cha[4])
        cv.dot(ex + 1, 15, cha[3])

    # Lower shelf: Two distinct 6-egg cartons (brown carton left, ivory/mixed carton right)
    cv.rect(6, 21, 13, 22, strw[2])
    cv.hline(6, 13, 22, wd[3])
    for ex in (7, 9, 11):
        cv.dot(ex, 19, cha[6])
        cv.dot(ex, 20, cha[5])
        cv.dot(ex + 1, 20, cha[4])
    cv.rect(15, 21, 22, 22, cr[3])
    cv.hline(15, 22, 22, strw[2])
    for ex in (16, 18, 20):
        cv.dot(ex, 19, wh[6])
        cv.dot(ex, 20, cr[6])
        cv.dot(ex + 1, 20, cha[6] if ex == 18 else cr[4])

    # --- CUTE PAINTED WHITE CHICKEN SIGN BOARD hung cleanly below eave (x=5..12, y=9..15) ---
    cv.box_outline(5, 9, 12, 15, wd[1])
    cv.rect(6, 10, 11, 14, P["green"][2])
    # Crisp white hen sprite inside sign
    cv.rect(8, 12, 10, 13, wh[6])  # plump hen body
    cv.dot(7, 11, wh[6])           # hen head
    cv.dot(7, 12, wh[5])           # neck
    cv.dot(7, 10, red[3])          # red comb
    cv.dot(6, 11, org[4])          # orange beak
    cv.dot(10, 11, wh[5])          # tail feather

    # --- RED COIN BOX mounted on right post (x=24..28, y=14..21) ---
    cv.box_outline(24, 14, 28, 21, red[0])
    cv.rect(25, 14, 27, 15, red[4])
    cv.dot(26, 15, dw[0])
    cv.rect(25, 16, 27, 20, red[3])
    cv.dot(26, 18, wh[6])

    # --- 3/4 WARM GOLDEN TIMBER CLAPBOARD ROOF (Form-Class A: unbroken y=1..8) ---
    cv.box_outline(2, 1, 29, 8, dw[1])
    cv.hline(3, 28, 1, fw[5])
    cv.hline(3, 28, 2, ced[6])
    cv.hline(3, 28, 3, fw[4])
    cv.hline(3, 28, 4, fw[3])
    cv.hline(3, 28, 5, fw[4])
    cv.hline(3, 28, 6, fw[2])
    for sx in (8, 14, 20, 25):
        cv.vline(sx, 2, 6, fw[1])
    cv.hline(3, 28, 7, ced[6])
    cv.hline(3, 28, 8, fw[1])

    cv.save("jp-j01-mujin-stand-eggs")


# ==============================================================================
# 7. jp-j01-mujin-stand-melon (3x2 = 48x32, Form-Class A)
# Striped-awning summer countryside roadside stall piled high with dark-striped
# green watermelons and boxed sweet cantaloupes
# ==============================================================================
def gen_mujin_stand_melon() -> None:
    cv = Canvas(48, 32)
    grn = P["green"]
    fol = P["foliage"]
    mos = P["moss"]
    cr = P["cream"]
    wh = P["white"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    strw = P["straw"]
    stl = P["steel"]
    blu = P["blue"]
    red = P["red"]

    draw_ground_shadow(cv, 3, 44, 30)

    for px in (4, 41):
        cv.vline(px, 10, 30, stl[1])
        cv.vline(px + 1, 10, 30, stl[4])

    cv.rect(8, 25, 19, 29, wd[3])
    cv.box_outline(8, 25, 19, 29, dw[1])
    cv.hline(9, 18, 27, ced[3])
    # Extra spherical watermelon resting under table
    cv.rect(23, 26, 28, 28, fol[2])
    cv.rect(24, 25, 27, 29, grn[2])
    cv.vline(25, 25, 29, fol[0])
    cv.vline(27, 25, 29, fol[0])

    # Recessed shadowed stall interior (x=6..40, y=10..21)
    cv.rect(6, 10, 40, 21, dw[1])
    cv.rect(8, 11, 22, 14, blu[3])
    cv.dot(10, 12, wh[6])
    cv.dot(11, 13, wh[6])
    cv.dot(14, 12, wh[6])
    cv.dot(17, 12, red[4])
    cv.dot(18, 13, red[3])

    # Wide wooden table with golden straw mat (3/4 top y=19..22 + front board y=23..24)
    cv.rect(5, 19, 41, 22, strw[4])
    cv.hline(6, 40, 19, strw[5])
    cv.hline(5, 41, 23, ced[3])
    cv.hline(5, 41, 24, wd[2])

    # --- PRODUCE ---
    # 1) Left & Center: Plump spherical dark-striped summer Watermelons!
    def draw_watermelon(mx: int, my: int) -> None:
        # 6x5 rounded watermelon sphere
        cv.rect(mx + 1, my, mx + 4, my + 4, grn[3])
        cv.rect(mx, my + 1, mx + 5, my + 3, fol[3])
        cv.rect(mx + 1, my + 1, mx + 4, my + 3, grn[3])
        # Jagged dark stripes
        cv.vline(mx + 1, my + 1, my + 3, fol[0])
        cv.vline(mx + 3, my, my + 4, fol[0])
        cv.vline(mx + 5, my + 1, my + 3, fol[0])
        # Specular shine + curled stem
        cv.dot(mx + 2, my + 1, grn[5])
        cv.dot(mx + 2, my, grn[4])

    draw_watermelon(7, 16)
    draw_watermelon(14, 16)
    draw_watermelon(10, 12)

    # Red cut-watermelon wedge display on straw mat (x=20..24, y=19..22)
    cv.hline(20, 24, 22, grn[3])
    cv.hline(20, 24, 21, wh[5])
    cv.hline(21, 23, 20, red[3])
    cv.dot(22, 19, red[4])

    # 2) Right side: Boxed sweet netted Cantaloupe Melons with T-stems (x=26..37)
    for bx, by in ((26, 15), (32, 16)):
        cv.rect(bx, by + 3, bx + 5, by + 6, ced[5])
        cv.box_outline(bx, by + 3, bx + 5, by + 6, wd[3])
        cv.hline(bx + 1, bx + 4, by + 5, red[3])
        cv.rect(bx + 1, by, bx + 4, by + 3, mos[4])
        cv.dot(bx + 2, by + 1, mos[5])
        cv.dot(bx + 3, by + 2, mos[3])
        cv.dot(bx + 1, by + 2, mos[5])
        cv.hline(bx + 1, bx + 4, by - 1, strw[4])
        cv.dot(bx + 2, by - 1, mos[5])

    # --- SUMMER BLUE CASH BOX mounted on right pole (x=39..44, y=15..22) ---
    cv.box_outline(39, 15, 44, 22, blu[0])
    cv.rect(40, 15, 43, 16, blu[4])
    cv.hline(41, 42, 16, dw[0])
    cv.rect(40, 17, 43, 21, blu[3])
    cv.dot(41, 19, wh[6])

    # --- 3/4 STRIPED SUMMER CANVAS AWNING (Form-Class A: 8px deep parallel top y=1..8 + valance y=9..10) ---
    cv.hline(3, 43, 1, stl[2])
    for x in range(3, 44):
        stripe = ((x - 3) // 4) % 2
        if stripe == 0:
            for y in range(2, 9):
                cv.dot(x, y, grn[4] if y <= 3 else (grn[3] if y <= 6 else grn[2]))
            cv.dot(x, 9, grn[3])
            if (x - 3) % 4 in (1, 2):
                cv.dot(x, 10, grn[2])
        else:
            for y in range(2, 9):
                cv.dot(x, y, wh[6] if y <= 3 else (cr[6] if y <= 6 else cr[4]))
            cv.dot(x, 9, cr[5])
            if (x - 3) % 4 in (1, 2):
                cv.dot(x, 10, cr[3])
    cv.vline(2, 2, 9, grn[0])
    cv.vline(44, 2, 9, grn[0])

    cv.save("jp-j01-mujin-stand-melon")


# ==============================================================================
# 8. jp-j01-mujin-stand-bamboo (2x2 = 32x32, Form-Class A)
# Spring mountain-village wooden shelf selling freshly dug brown bamboo shoots
# (takenoko), bundled wild sansai greens, and an old hanging scale
# ==============================================================================
def gen_mujin_stand_bamboo() -> None:
    cv = Canvas(32, 32)
    mos = P["moss"]
    strw = P["straw"]
    cha = P["cha"]
    soil = P["soil"]
    dw = P["darkwood"]
    fol = P["foliage"]
    grn = P["green"]
    stl = P["steel"]
    wh = P["white"]
    red = P["red"]
    yel = P["yellow"]
    st = P["stone"]

    draw_ground_shadow(cv, 3, 28, 30)

    # Mountain stone footings + green-gold bamboo corner posts
    for lx in (3, 26):
        cv.rect(lx, 28, lx + 2, 30, st[3])
        cv.hline(lx, lx + 2, 28, st[5])
        cv.rect(lx, 8, lx + 1, 27, mos[3])
        cv.vline(lx, 8, 27, mos[1])
        for ny in (12, 18, 24):
            cv.hline(lx, lx + 1, ny, strw[4])

    cv.rect(5, 8, 25, 24, dw[1])
    cv.hline(5, 25, 13, dw[2])

    # Split-bamboo slat shelf (3/4 top deck y=21..23 + front bamboo pole lip y=24..25)
    cv.rect(4, 21, 26, 23, strw[3])
    for sx in range(5, 26, 2):
        cv.vline(sx, 21, 23, strw[4])
    cv.hline(4, 26, 24, mos[3])
    cv.hline(4, 26, 25, mos[1])

    # --- OLD HANGING DIAL SCALE (upper-right x=19..23, y=9..17) ---
    cv.dot(21, 9, stl[3])
    cv.box_outline(19, 10, 23, 13, stl[2])
    cv.rect(20, 11, 22, 12, wh[6])
    cv.dot(21, 11, red[3])
    cv.dot(20, 14, stl[3])
    cv.dot(22, 14, stl[3])
    cv.hline(19, 23, 16, yel[4])
    cv.hline(20, 22, 17, yel[2])

    # --- FRESHLY DUG CONICAL BROWN BAMBOO SHOOTS (takenoko, crisply separated!) ---
    cv.rect(5, 20, 17, 22, strw[2])
    shoots = [(6, 15), (10, 13), (14, 16)]
    for tx, ty in shoots:
        cv.dot(tx + 1, ty, strw[5])
        cv.hline(tx + 1, tx + 2, ty + 1, strw[4])
        cv.hline(tx, tx + 2, ty + 2, cha[5])
        cv.hline(tx, tx + 2, ty + 3, cha[4])
        cv.hline(tx, tx + 3, ty + 4, soil[2])
        cv.hline(tx + 1, tx + 2, ty + 5, cha[7])  # fresh ivory cut base
        cv.dot(tx + 1, ty + 2, dw[2])
        cv.dot(tx + 2, ty + 3, dw[1])
        cv.vline(tx + 3, ty + 2, ty + 5, dw[0])  # crisp dark separation shadow between shoots

    # --- BUNDLED WILD SANSAI MOUNTAIN GREENS (right side x=18..24, y=18..22) ---
    for bx, by in ((18, 19), (22, 18)):
        cv.rect(bx, by, bx + 2, by + 3, fol[3])
        cv.dot(bx, by, grn[4])
        cv.dot(bx + 1, by - 1, fol[5])
        cv.dot(bx + 2, by, grn[3])
        cv.hline(bx, bx + 2, by + 2, red[3])

    # --- BAMBOO COIN TUBE on right post (x=25..28, y=15..23) ---
    cv.box_outline(25, 15, 28, 23, mos[0])
    cv.hline(26, 27, 15, strw[5])
    cv.dot(26, 16, dw[0])
    cv.rect(26, 17, 27, 22, mos[4])
    cv.hline(26, 27, 19, mos[2])

    # --- 3/4 SPLIT-BAMBOO PITCHED ROOF (Form-Class A: 6px top plane y=1..6 + eave y=7) ---
    cv.box_outline(2, 1, 29, 7, mos[0])
    cv.hline(3, 28, 1, strw[5])
    for x in range(3, 29):
        c_hi = mos[4] if (x % 2 == 0) else strw[3]
        c_lo = mos[3] if (x % 2 == 0) else mos[2]
        for y in range(2, 7):
            cv.dot(x, y, c_hi if y <= 4 else c_lo)
        if x % 4 == 0:
            cv.dot(x, 4, strw[4])
    cv.hline(3, 28, 7, strw[4])
    cv.hline(4, 27, 8, dw[0])

    cv.save("jp-j01-mujin-stand-bamboo")


# ==============================================================================
# 9. jp-j01-mujin-stand-abandoned (3x2 = 48x32, Form-Class A)
# Abandoned crooked unmanned roadside farm stall swallowed by creeping green ivy
# with rusted corrugated tin roof, dangling sign, and broken wooden crates
# ==============================================================================
def gen_mujin_stand_abandoned() -> None:
    cv = Canvas(48, 32)
    stl = P["steel"]
    rt = P["rooftile"]
    brk = P["brick"]
    st = P["stone"]
    wd = P["wood"]
    dw = P["darkwood"]
    fol = P["foliage"]
    mos = P["moss"]
    cr = P["cream"]
    ink = P["ink"]

    draw_ground_shadow(cv, 3, 44, 30)

    # Decayed dark-gray timber posts (parallel vertical Form-Class A)
    for lx in (5, 40):
        cv.rect(lx, 10, lx + 2, 30, dw[2])
        cv.vline(lx, 10, 30, ink[0])
        cv.vline(lx + 1, 12, 28, st[2])

    cv.rect(7, 10, 40, 24, ink[0])
    cv.hline(8, 25, 13, dw[2])
    cv.hline(29, 39, 14, dw[2])
    cv.hline(8, 38, 18, dw[1])

    # Cracked display deck with rotted missing plank gap (x=24..26)
    cv.rect(6, 21, 39, 23, st[2])
    cv.hline(7, 22, 21, st[4])
    cv.hline(27, 38, 21, wd[3])
    cv.rect(24, 21, 26, 24, ink[0])
    cv.hline(6, 23, 24, dw[2])
    cv.hline(27, 39, 24, dw[1])

    # Smashed wooden crates (ground + right shelf)
    cv.rect(10, 26, 20, 29, dw[3])
    cv.hline(10, 16, 25, wd[4])
    cv.hline(15, 21, 27, st[4])
    cv.hline(11, 19, 29, dw[1])
    cv.dot(14, 26, ink[0])
    cv.dot(17, 28, ink[0])

    cv.rect(29, 18, 36, 21, dw[3])
    cv.hline(29, 35, 18, wd[4])
    cv.vline(32, 18, 21, ink[0])

    # Rusted pried-open coin box on right post (x=38..43, y=15..22)
    cv.box_outline(38, 15, 43, 22, dw[0])
    cv.rect(39, 15, 42, 16, rt[3])
    cv.rect(39, 17, 42, 21, brk[2])
    cv.rect(40, 18, 41, 21, ink[0])

    # Dangling crooked weathered sign hanging by left nail (x=16..26, y=10..17)
    cv.dot(17, 10, stl[4])
    for dx in range(10):
        sy = 11 + (dx // 3)
        cv.vline(16 + dx, sy, sy + 3, cr[3] if dx % 2 == 0 else st[4])
        cv.dot(16 + dx, sy, dw[2])
        cv.dot(16 + dx, sy + 3, dw[1])
    cv.dot(18, 12, brk[2])
    cv.dot(21, 13, brk[2])
    cv.dot(23, 14, brk[1])

    # --- 3/4 HEAVILY RUSTED CORRUGATED TIN ROOF (Form-Class A: 7px top plane y=2..8) ---
    cv.hline(3, 43, 1, dw[1])
    for x in range(3, 44):
        phase = (x - 3) % 3
        for y in range(2, 9):
            if phase == 0:
                c = stl[4] if y <= 4 else st[3]
            elif phase == 1:
                c = rt[3] if (x + y) % 3 == 0 else stl[2]
            else:
                c = dw[2]
            cv.dot(x, y, c)
        if x % 4 != 2:
            cv.dot(x, 9, rt[3] if phase == 0 else dw[1])
    cv.vline(2, 2, 9, ink[0])
    cv.vline(44, 2, 9, ink[0])

    # Vivid rust patches & missing roof tin hole exposing wooden rafters (x=30..33, y=4..7)
    for rx, ry in ((18, 3), (19, 4), (20, 5), (26, 6), (27, 5), (36, 4), (37, 5), (38, 6)):
        cv.dot(rx, ry, rt[4] if (rx + ry) % 2 == 0 else brk[3])
    cv.rect(30, 4, 33, 7, ink[0])
    cv.vline(31, 4, 7, wd[3])

    # --- CREEPING GREEN IVY & WEEDS SWALLOWING LEFT ROOF, POST & BASE ---
    ivy_clusters = [
        (3, 2, 13, 5), (2, 5, 11, 9), (4, 9, 9, 16), (5, 16, 11, 22),
        (3, 25, 10, 30), (37, 26, 43, 30), (22, 27, 27, 30)
    ]
    for ix0, iy0, ix1, iy1 in ivy_clusters:
        for iy in range(iy0, iy1 + 1):
            for ix in range(ix0, ix1 + 1):
                if (ix * 7 + iy * 13) % 5 != 0:
                    shade = (ix + iy) % 4
                    col = fol[1] if shade == 0 else (fol[2] if shade == 1 else (mos[3] if shade == 2 else fol[4]))
                    if iy == iy0 and shade >= 2:
                        col = mos[4]
                    cv.dot(ix, iy, col)
    for tx, ty_end in ((10, 14), (13, 12), (35, 12)):
        for ty in range(9, ty_end + 1):
            cv.dot(tx, ty, fol[3] if ty < ty_end else mos[4])

    cv.save("jp-j01-mujin-stand-abandoned")


# ==============================================================================
# 10. jp-j01-farm-nobori-flags (2x3 = 32x48, Form-Class C)
# Pair of tall fluttering Japanese vertical nobori roadside farm flags
# (emerald green & crimson-white) planted in weighted water bases
# ==============================================================================
def gen_farm_nobori_flags() -> None:
    cv = Canvas(32, 48)
    grn = P["green"]
    fol = P["foliage"]
    red = P["red"]
    org = P["orange"]
    wh = P["white"]
    cr = P["cream"]
    cw = P["coolwhite"]
    stl = P["steel"]
    blu = P["blue"]

    draw_ground_shadow(cv, 2, 13, 43)
    draw_ground_shadow(cv, 17, 28, 46)

    # --- 1) BACK-LEFT WEIGHTED WATER TANK BASE (x=3..13, y=36..43) ---
    cv.box_outline(3, 36, 13, 43, stl[1])
    cv.rect(4, 36, 12, 39, cw[4])
    cv.hline(4, 12, 36, cw[5])
    cv.dot(6, 38, blu[3])  # blue water filler cap
    cv.hline(4, 12, 40, cw[3])
    cv.rect(4, 41, 12, 42, cw[2])

    # Pole (x=12..13), top finial ball (y=1), & top horizontal arm (x=3..13, y=2)
    cv.hline(12, 13, 1, wh[6])
    cv.vline(12, 2, 38, cw[5])
    cv.vline(13, 2, 38, stl[2])
    cv.hline(3, 13, 2, cw[5])
    for lx in (4, 7, 10):
        cv.dot(lx, 3, wh[6])
    for ly in (6, 11, 16, 21, 26):
        cv.dot(11, ly, wh[6])

    # Emerald-green fluttering banner cloth (x=3..10, y=4..31)
    for y in range(4, 32):
        wave = 1 if (y // 5) % 2 == 1 else 0
        x_start = 3 + (1 if y in (14, 15, 29, 30) else 0)
        for x in range(x_start, 11):
            if y == 31 and x in (3, 4, 9):
                continue
            shade = grn[4] if (x + wave) % 4 == 0 else (grn[3] if (x + wave) % 3 != 0 else grn[2])
            if x == x_start:
                shade = fol[2]
            cv.dot(x, y, shade)

    # Crisp white vertical pixel calligraphy ('野菜') + orange/red veggie emblem
    # '野' (y=6..12, x=5..9)
    cv.box_outline(5, 6, 9, 9, wh[6])
    cv.vline(7, 6, 12, wh[6])
    cv.hline(5, 9, 11, wh[6])
    cv.dot(9, 12, wh[5])
    # '菜' (y=14..21, x=5..9)
    cv.hline(5, 9, 15, wh[6])
    cv.dot(6, 14, wh[6])
    cv.dot(8, 14, wh[6])
    cv.hline(6, 8, 17, wh[6])
    cv.vline(7, 16, 21, wh[6])
    cv.dot(5, 20, wh[5])
    cv.dot(9, 20, wh[5])
    # Veggie harvest icon (y=24..28)
    cv.rect(6, 25, 8, 28, org[4])
    cv.dot(6, 25, red[4])
    cv.dot(7, 24, grn[5])
    cv.dot(8, 24, grn[5])

    # --- 2) FRONT-RIGHT WEIGHTED WATER TANK BASE (x=18..28, y=39..46) ---
    cv.box_outline(18, 39, 28, 46, stl[1])
    cv.rect(19, 39, 27, 42, cw[4])
    cv.hline(19, 27, 39, wh[6])
    cv.dot(21, 41, blu[3])
    cv.hline(19, 27, 43, cw[3])
    cv.rect(19, 44, 27, 45, cw[2])

    # Pole (x=27..28), top finial ball (y=4), & top arm (x=18..28, y=5)
    cv.hline(27, 28, 4, wh[6])
    cv.vline(27, 5, 41, wh[6])
    cv.vline(28, 5, 41, stl[2])
    cv.hline(18, 28, 5, wh[6])
    for lx in (19, 22, 25):
        cv.dot(lx, 6, wh[6])
    for ly in (9, 14, 19, 24, 29):
        cv.dot(26, ly, wh[6])

    # Crimson & White '直売' banner cloth (x=18..25, y=7..35)
    for y in range(7, 36):
        x_start = 18 + (1 if y in (18, 19, 33, 34) else 0)
        for x in range(x_start, 26):
            if y == 35 and x in (18, 19, 25):
                continue
            if y <= 13:
                c = red[4] if x in (19, 20) else (red[3] if x < 24 else red[2])
                if x == x_start:
                    c = red[1]
            else:
                c = wh[6] if (x + y // 4) % 3 != 0 else cr[5]
                if x == x_start:
                    c = cw[2]
            cv.dot(x, y, c)

    # White crest in crimson header
    cv.hline(20, 24, 9, wh[6])
    cv.vline(22, 8, 12, wh[6])
    cv.hline(20, 24, 11, wh[5])

    # Bold crimson vertical kanji ('直' y=15..23, '売' y=25..32)
    cv.hline(20, 24, 16, red[2])
    cv.vline(22, 15, 17, red[2])
    cv.box_outline(20, 18, 24, 21, red[2])
    cv.hline(21, 23, 19, red[3])
    cv.hline(19, 24, 23, red[2])

    cv.hline(20, 24, 26, red[2])
    cv.vline(22, 25, 28, red[2])
    cv.hline(20, 24, 28, red[2])
    cv.vline(21, 29, 32, red[2])
    cv.vline(23, 29, 32, red[2])
    cv.dot(20, 32, red[3])
    cv.dot(24, 32, red[3])

    cv.save("jp-j01-farm-nobori-flags")


SPRITES = [
    ("jp-j01-mujin-stand-wood", "3x2 (48x32) Class A", gen_mujin_stand_wood),
    ("jp-j01-mujin-stand-tin", "3x2 (48x32) Class A", gen_mujin_stand_tin),
    ("jp-j01-mujin-stand-empty", "3x2 (48x32) Class A", gen_mujin_stand_empty),
    ("jp-j01-mujin-stand-locker", "3x3 (48x48) Class A", gen_mujin_stand_locker),
    ("jp-j01-mujin-stand-flowers", "2x2 (32x32) Class A", gen_mujin_stand_flowers),
    ("jp-j01-mujin-stand-eggs", "2x2 (32x32) Class A", gen_mujin_stand_eggs),
    ("jp-j01-mujin-stand-melon", "3x2 (48x32) Class A", gen_mujin_stand_melon),
    ("jp-j01-mujin-stand-bamboo", "2x2 (32x32) Class A", gen_mujin_stand_bamboo),
    ("jp-j01-mujin-stand-abandoned", "3x2 (48x32) Class A", gen_mujin_stand_abandoned),
    ("jp-j01-farm-nobori-flags", "2x3 (32x48) Class C", gen_farm_nobori_flags),
]


def build_preview_4x() -> None:
    """Build labeled 4x nearest-neighbor QA contact sheet."""
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 256
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 56 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 18),
        "J01 (j01_inaka_farm) / j01_b04 -- Unmanned Farmstands & Nobori Flags (4x Nearest-Neighbor QA)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, meta, _) in enumerate(SPRITES):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * cell_w
        y0 = 56 + r * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(48, 52, 64, 255), outline=(84, 92, 108, 255))

        stage_x = x0 + 14
        stage_y = y0 + 12
        stage_w = cell_w - 28
        stage_h = 196
        for cy in range(stage_y, stage_y + stage_h, 16):
            for cx in range(stage_x, stage_x + stage_w, 16):
                chk = (62, 86, 62, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (54, 76, 56, 255)
                draw.rectangle([cx, cy, min(cx + 15, stage_x + stage_w - 1), min(cy + 15, stage_y + stage_h - 1)], fill=chk)

        spr = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        spr4 = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)
        px = stage_x + (stage_w - spr4.width) // 2
        py = stage_y + (stage_h - spr4.height) // 2
        sheet.alpha_composite(spr4, (px, py))

        short_label = f"{idx + 1}. {name.replace('jp-j01-', '')}"
        draw.text((x0 + 12, y0 + 214), short_label, fill=(242, 238, 234, 255), font=font)
        draw.text((x0 + 12, y0 + 230), meta, fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_4X_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    for name, _, fn in SPRITES:
        fn()
    build_preview_4x()
    print(f"Generated {len(SPRITES)} pieces in {PIECES_DIR} and 4x preview at {PREVIEW_4X_PATH}")


if __name__ == "__main__":
    main()
