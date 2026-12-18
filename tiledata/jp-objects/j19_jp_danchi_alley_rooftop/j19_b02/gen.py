#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b02.

Theme: 쇼와·헤이세이 단지(Danchi) 베란다·빨래·이불 (10 sprites)
Locked Palette: harness/object-gen-v2/palettes/fable-city.json
Perspective: True 3/4 orthographic RPG top-down (top-left light, binary alpha, 0 pure black).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image

Color = Tuple[int, int, int, int]

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps(path: Path) -> Dict[str, List[Color]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: Dict[str, List[Color]] = {}
    for name, hex_list in data["ramps"].items():
        cols: List[Color] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps(PALETTE_PATH)


class Canvas:
    """Exact integer pixel canvas restricted strictly to locked palette colors & binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if 0 <= y < self.h:
            xa = max(0, min(x0, x1))
            xb = min(self.w - 1, max(x0, x1))
            if xa <= xb:
                self.buf[y, xa : xb + 1] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if 0 <= x < self.w:
            ya = max(0, min(y0, y1))
            yb = min(self.h - 1, max(y0, y1))
            if ya <= yb:
                self.buf[ya : yb + 1, x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.buf[y, x] = c

    def bitmap(self, x0: int, y0: int, rows: Sequence[str], cmap: Dict[str, Color]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.px(x0 + dx, y0 + dy, cmap[ch])

    def save(self, name: str) -> Path:
        out = PIECES_DIR / f"{name}.png"
        Image.fromarray(self.buf, mode="RGBA").save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j19-danchi-futon-blc (4x3 = 64x48, Class A)
# Classic Japanese danchi concrete balcony railing draped with two sunlit futons
# ---------------------------------------------------------------------------
def gen_danchi_futon_blc() -> Path:
    cv = Canvas(64, 48)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    wht = P["white"]
    crm = P["cream"]
    aka = P["aka"]
    pnk = P["pink"]
    nvy = P["navy"]
    blu = P["blue"]
    wd = P["cedar"]

    # Ground / lower slab drop shadow
    cv.rect(4, 44, 61, 46, pav[0])
    cv.hline(5, 60, 46, pav[1])

    # Recessed 3/4 balcony box: left/right concrete side return walls + recessed balcony deck
    cv.rect(2, 3, 61, 43, con[0])
    # Recessed balcony interior floor slab (x=7..56, y=4..12)
    cv.rect(7, 4, 56, 12, con[2])
    cv.hline(7, 56, 4, con[1])
    cv.rect(8, 6, 55, 11, con[3])
    # Wooden sunoko duckboard slats & balcony slippers on recessed balcony floor
    for sx in range(9, 27, 3):
        cv.rect(sx, 6, sx + 1, 10, wd[3])
        cv.px(sx, 6, wd[4])
    cv.rect(50, 7, 52, 9, blu[4])
    cv.px(50, 7, blu[5])
    cv.rect(53, 7, 55, 9, blu[3])
    cv.px(53, 7, blu[4])

    # Left & Right 3/4 side return walls framing the balcony (x=3..6 and x=57..60, y=4..15)
    cv.rect(3, 4, 6, 15, con[5])
    cv.vline(6, 4, 12, con[2])
    cv.rect(57, 4, 60, 15, con[4])
    cv.vline(57, 4, 12, con[1])

    # Front Concrete Balcony Parapet Wall (Class A: 5px top coping y=12..16 + front y=17..43)
    cv.rect(3, 12, 60, 16, con[5])
    cv.hline(7, 56, 12, con[4])
    cv.hline(3, 48, 13, con[6])
    # Aluminum safety top rail mounted along parapet coping (y=10..12)
    for px_x in (7, 31, 56):
        cv.rect(px_x, 10, px_x + 1, 13, stl[2])
    cv.hline(6, 57, 10, stl[6])
    cv.hline(6, 57, 11, stl[3])

    # 1px crisp front coping lip + 2px under-coping eave shadow
    cv.hline(3, 60, 16, con[6])
    cv.hline(3, 60, 17, con[1])
    cv.hline(3, 60, 18, con[2])

    # Vertical concrete front wall (y=19..41)
    cv.rect(3, 19, 60, 40, con[4])
    cv.rect(54, 19, 60, 40, con[3])
    cv.vline(31, 19, 40, con[2])
    cv.vline(32, 19, 40, con[5])
    # Recessed precast panel grooves & subtle weathering
    cv.frame(5, 21, 29, 38, con[3])
    cv.frame(34, 21, 58, 38, con[3])
    for wx, wy in [(6, 20), (6, 22), (31, 35), (58, 25), (59, 27), (33, 39)]:
        cv.px(wx, wy, con[2])
    for hx, hy in [(7, 20), (15, 39), (40, 20), (48, 39)]:
        cv.px(hx, hy, con[5])

    # Balcony slab bottom drip edge & drain scupper (y=41..43)
    cv.hline(3, 60, 41, con[5])
    cv.hline(3, 60, 42, con[2])
    cv.hline(3, 60, 43, con[0])
    cv.rect(4, 39, 6, 42, stl[2])
    cv.px(5, 40, con[0])

    # --- LEFT FUTON (Warm coral-red & cream floral wagara quilt) ---
    # Cast shadow onto concrete wall right & below futon
    cv.rect(10, 18, 30, 38, con[1])
    cv.rect(28, 13, 30, 37, con[2])

    # Plump organic futon silhouette
    cv.rect(8, 9, 28, 36, aka[1])
    for cx_c, cy_c in [(8, 9), (28, 9), (8, 36), (28, 36)]:
        cv.px(cx_c, cy_c, con[2])

    # 3/4 Top curved fold over the rail & parapet (y=9..16, 8px deep!)
    cv.rect(9, 9, 27, 15, aka[4])
    cv.hline(10, 26, 9, aka[3])
    cv.rect(9, 10, 26, 13, aka[5])
    cv.hline(9, 27, 15, aka[5])
    cv.hline(9, 27, 16, aka[3])

    # Front hanging body of left futon (y=17..35)
    cv.rect(9, 17, 27, 35, aka[3])
    cv.rect(9, 17, 25, 34, aka[4])
    cv.vline(9, 11, 33, aka[5])

    # Crisp white cotton collar sheet (eri-kake) wrapping over top & upper front
    cv.rect(12, 9, 24, 19, wht[5])
    cv.rect(12, 10, 23, 14, wht[6])
    cv.hline(12, 24, 16, wht[4])
    cv.hline(13, 22, 17, wht[6])
    cv.hline(12, 24, 20, wht[3])

    # Central cream silk decorative panel with wagara floral lattice
    cv.rect(12, 21, 24, 32, crm[5])
    cv.frame(12, 21, 24, 32, crm[3])
    for fy in range(23, 32, 3):
        for fx in range(14, 24, 4):
            cv.px(fx, fy, pnk[3])
            cv.px(fx + 1, fy, aka[4])
            cv.px(fx, fy + 1, crm[6])
    # Softly billowing bottom quilt hem
    cv.hline(9, 27, 34, aka[2])
    cv.hline(10, 26, 35, aka[1])
    cv.px(18, 35, aka[3])
    cv.px(19, 35, aka[3])

    # Heavy plastic futon-basami clips clamping left futon to top rail
    for cx in (10, 25):
        cv.rect(cx, 10, cx + 1, 16, blu[4])
        cv.px(cx, 10, wht[6])
        cv.px(cx, 13, blu[5])
        cv.px(cx + 1, 16, blu[2])

    # --- RIGHT FUTON (Classic indigo-blue & white shippo/checkered quilt) ---
    cv.rect(36, 18, 56, 37, con[1])
    cv.rect(54, 13, 56, 36, con[2])

    cv.rect(34, 9, 54, 35, nvy[1])
    for cx_c, cy_c in [(34, 9), (54, 9), (34, 35), (54, 35)]:
        cv.px(cx_c, cy_c, con[2])

    # 3/4 Top curved fold over parapet (y=9..16, 8px deep)
    cv.rect(35, 9, 53, 15, blu[3])
    cv.hline(36, 52, 9, blu[2])
    cv.rect(35, 10, 52, 13, blu[4])
    cv.hline(35, 53, 14, blu[5])
    cv.hline(35, 53, 16, blu[2])

    # Front hanging body (y=17..34)
    cv.rect(35, 17, 53, 34, blu[2])
    cv.rect(35, 17, 51, 33, blu[3])
    cv.vline(35, 11, 32, blu[4])

    # Crisp white collar sheet wrapping top & upper front
    cv.rect(38, 9, 50, 19, wht[5])
    cv.rect(38, 10, 49, 14, wht[6])
    cv.hline(38, 50, 16, wht[4])
    cv.hline(39, 48, 17, wht[6])
    cv.hline(38, 50, 20, wht[3])

    # Inner indigo/light-blue shippo quilt center
    cv.rect(38, 21, 50, 31, blu[5])
    cv.frame(38, 21, 50, 31, nvy[2])
    for fy in range(22, 31, 2):
        for fx in range(39, 50, 2):
            if ((fx + fy) // 2) % 2 == 0:
                cv.px(fx, fy, wht[6])
                cv.px(fx + 1, fy, blu[4])
            else:
                cv.px(fx, fy, nvy[3])
    cv.hline(35, 53, 33, nvy[2])
    cv.hline(36, 52, 34, nvy[1])

    # White futon-basami clips on right futon
    for cx in (36, 51):
        cv.rect(cx, 10, cx + 1, 16, wht[5])
        cv.px(cx, 10, wht[6])
        cv.px(cx, 14, blu[4])
        cv.px(cx + 1, 16, stl[3])

    return cv.save("jp-j19-danchi-futon-blc")


# ---------------------------------------------------------------------------
# 2. jp-j19-danchi-laundry-p (4x3 = 64x48, Class A)
# Japanese balcony aluminum laundry drying pole stand with T-shirts, towels & pinch hanger
# ---------------------------------------------------------------------------
def gen_danchi_laundry_p() -> Path:
    cv = Canvas(64, 48)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    pnk = P["pink"]
    blu = P["blue"]
    tel = P["teal"]
    yel = P["yellow"]
    red = P["red"]
    nvy = P["navy"]

    # Ground shadow connecting concrete bases and hanging clothes
    cv.rect(4, 42, 15, 45, pav[0])
    cv.rect(49, 42, 60, 45, pav[0])
    cv.rect(14, 43, 52, 44, pav[1])
    cv.hline(16, 50, 42, pav[1])

    def draw_concrete_base(bx: int) -> None:
        # Class A weighted concrete monohoshi-dai block (10px wide, 5px top + 5px front)
        cv.rect(bx, 33, bx + 9, 43, con[0])
        cv.rect(bx + 1, 34, bx + 8, 37, con[5])
        cv.hline(bx + 1, bx + 7, 34, con[6])
        cv.hline(bx + 1, bx + 8, 38, con[6])
        cv.rect(bx + 1, 39, bx + 8, 42, con[3])
        cv.rect(bx + 1, 39, bx + 5, 42, con[4])
        cv.hline(bx + 1, bx + 8, 39, con[2])

    draw_concrete_base(4)
    draw_concrete_base(49)

    # Rear upright aluminum poles (darker/offset upward for 3/4 depth)
    for rx in (7, 52):
        cv.rect(rx, 6, rx + 1, 35, stl[2])
        cv.vline(rx, 6, 35, stl[3])
        cv.rect(rx - 1, 5, rx + 2, 8, blu[2])
        cv.px(rx, 5, blu[4])

    # Back horizontal aluminum monohoshi-zao pole (y=7..8)
    cv.hline(2, 61, 7, stl[5])
    cv.hline(2, 61, 8, stl[2])
    cv.rect(1, 7, 2, 8, blu[3])
    cv.rect(61, 7, 62, 8, blu[3])

    # Back-pole laundry: two crisp bath towels (x=33..43) with 3/4 folded top thickness
    cv.rect(33, 6, 38, 28, crm[1])
    cv.rect(34, 6, 37, 9, crm[6])
    cv.rect(34, 10, 37, 27, crm[5])
    cv.vline(37, 10, 27, crm[4])
    cv.hline(34, 37, 25, tel[3])

    cv.rect(38, 6, 43, 30, cw[1])
    cv.rect(39, 6, 42, 9, wht[6])
    cv.rect(39, 10, 42, 29, wht[5])
    cv.vline(39, 10, 29, wht[6])
    cv.vline(42, 10, 29, cw[3])
    cv.hline(39, 42, 26, blu[4])
    cv.hline(39, 42, 28, blu[3])

    # Crossbar connecting rear and front upright legs
    cv.line(7, 20, 10, 24, stl[3])
    cv.line(52, 20, 55, 24, stl[3])

    # Front horizontal aluminum monohoshi-zao pole (y=12..13)
    cv.hline(2, 61, 12, stl[6])
    cv.hline(2, 61, 13, stl[3])
    cv.rect(1, 12, 2, 13, red[3])
    cv.px(1, 12, red[4])
    cv.rect(61, 12, 62, 13, red[3])
    cv.px(61, 12, red[4])

    # Front upright aluminum poles (x=10..11 and x=55..56, y=10..37)
    for fx in (10, 55):
        cv.vline(fx, 10, 37, stl[5])
        cv.vline(fx + 1, 10, 37, stl[2])
        cv.rect(fx - 1, 10, fx + 2, 14, blu[3])
        cv.hline(fx - 1, fx + 1, 10, blu[5])

    # --- FRONT-POLE LAUNDRY ITEM 1: Pastel Pink Cotton T-shirt (x=13..23) ---
    cv.px(18, 11, stl[5])
    cv.px(18, 14, stl[4])
    cv.hline(16, 20, 15, wht[5])
    cv.rect(15, 16, 21, 31, pnk[1])
    cv.rect(13, 17, 15, 22, pnk[1])
    cv.rect(21, 17, 23, 22, pnk[1])
    cv.rect(16, 16, 20, 30, pnk[4])
    cv.rect(14, 18, 15, 21, pnk[4])
    cv.px(14, 17, pnk[5])
    cv.rect(21, 18, 22, 21, pnk[3])
    cv.vline(16, 16, 30, pnk[5])
    cv.vline(19, 19, 30, pnk[3])
    cv.hline(17, 19, 16, pnk[2])
    cv.hline(17, 19, 21, wht[6])

    # --- FRONT-POLE LAUNDRY ITEM 2: Sky-Blue Striped T-shirt (x=24..34) ---
    cv.px(29, 11, stl[5])
    cv.px(29, 14, stl[4])
    cv.hline(27, 31, 15, wht[5])
    cv.rect(26, 16, 32, 32, blu[1])
    cv.rect(24, 17, 26, 22, blu[1])
    cv.rect(32, 17, 34, 22, blu[1])
    cv.rect(27, 16, 31, 31, blu[5])
    cv.rect(25, 18, 26, 21, blu[5])
    cv.rect(32, 18, 33, 21, blu[4])
    cv.vline(27, 17, 31, cw[5])
    cv.vline(31, 17, 31, blu[4])
    for sy in (20, 23, 26, 29):
        cv.hline(27, 31, sy, wht[6])
    cv.hline(28, 30, 16, blu[3])

    # --- FRONT-POLE LAUNDRY ITEM 3: Airy Round/Oval Clothespin Hanger (x=44..53) ---
    cv.px(48, 11, blu[5])
    cv.vline(48, 13, 15, blu[4])
    cv.line(48, 14, 45, 17, stl[5])
    cv.line(48, 14, 52, 17, stl[5])
    # 3/4 Oval plastic hanger frame (y=17..19) with airy open center
    cv.hline(45, 52, 17, blu[5])
    cv.hline(45, 52, 19, wht[6])
    cv.px(44, 18, blu[4])
    cv.px(53, 18, blu[3])
    cv.hline(45, 52, 18, blu[3])
    # Distinct spaced clothespins + separated dangling socks (1px air gaps!)
    # Sock 1 (sunny yellow, x=44..45)
    cv.px(45, 20, wht[6])
    cv.vline(45, 21, 27, yel[4])
    cv.px(44, 26, yel[5])
    cv.px(44, 27, yel[3])
    # Sock 2 (coral red, x=48)
    cv.px(48, 20, wht[6])
    cv.vline(48, 21, 28, red[4])
    cv.px(49, 27, red[4])
    cv.px(49, 28, red[2])
    # Sock 3 (mint teal, x=52)
    cv.px(52, 20, wht[6])
    cv.vline(52, 21, 27, tel[4])
    cv.px(51, 26, tel[5])
    cv.px(51, 27, nvy[3])

    return cv.save("jp-j19-danchi-laundry-p")


# ---------------------------------------------------------------------------
# 3. jp-j19-danchi-planter-b (3x2 = 48x32, Class B)
# Balcony brown plastic planter boxes growing staked red cherry tomatoes and green shiso
# ---------------------------------------------------------------------------
def gen_danchi_planter_b() -> Path:
    cv = Canvas(48, 32)
    pav = P["pavement"]
    cha = P["cha"]
    soi = P["soil"]
    fol = P["foliage"]
    grn = P["green"]
    red = P["red"]
    org = P["orange"]
    strw = P["straw"]
    wht = P["white"]

    # Ground shadow under both planter drip trays
    cv.rect(3, 29, 24, 30, pav[0])
    cv.rect(25, 29, 46, 30, pav[0])

    def draw_planter_box(x0: int, x1: int) -> None:
        # Drip tray at bottom (y=28..29)
        cv.rect(x0, 28, x1, 29, cha[1])
        cv.hline(x0 + 1, x1 - 1, 28, cha[2])
        # Planter body outline (y=16..28) — clear 6px 3/4 top rim + soil plane (y=16..21)!
        cv.rect(x0, 16, x1, 28, cha[1])
        cv.rect(x0 + 1, 16, x1 - 1, 21, cha[4])
        cv.hline(x0 + 1, x1 - 1, 16, cha[5])
        cv.vline(x0 + 1, 16, 21, cha[5])
        # Rich dark potting soil bed visibly recessed inside top rim (y=17..20)
        cv.rect(x0 + 2, 17, x1 - 2, 20, soi[1])
        cv.hline(x0 + 2, x1 - 2, 17, soi[0])
        for sx in range(x0 + 3, x1 - 2, 3):
            cv.px(sx, 19, soi[2])
            cv.px(sx + 1, 18, soi[2])
        # Crisp 1px front rim lip + 1px under-rim shadow
        cv.hline(x0, x1, 21, cha[5])
        cv.px(x0, 21, cha[3])
        cv.px(x1, 21, cha[2])
        cv.hline(x0 + 1, x1 - 1, 22, cha[1])
        # Molded ribbed vertical front face (y=23..27)
        cv.rect(x0 + 1, 23, x1 - 1, 27, cha[3])
        cv.rect(x0 + 1, 23, (x0 + x1) // 2, 27, cha[4])
        for rx in range(x0 + 4, x1 - 2, 4):
            cv.vline(rx, 23, 27, cha[2])
            cv.vline(rx + 1, 23, 26, cha[5])

    draw_planter_box(2, 23)
    draw_planter_box(25, 45)

    # --- LEFT PLANTER: Staked cherry tomatoes (shifted 2px higher so 3/4 soil rim shows clearly!) ---
    for sx in (7, 13, 18):
        cv.vline(sx, 2, 19, strw[2])
        cv.px(sx, 2, strw[4])
    # Plant stems rooted visibly into soil at y=18..19
    for sx in (8, 13, 17):
        cv.vline(sx, 15, 19, fol[2])
    cv.hline(6, 19, 6, strw[3])
    cv.hline(6, 19, 12, strw[2])

    clusters_left = [
        (8, 13, 2.8, 2.0), (13, 14, 3.5, 2.0), (18, 13, 2.8, 2.0),
        (6, 9, 3.0, 2.0), (12, 9, 4.0, 2.6), (17, 9, 3.0, 2.0),
        (8, 5, 3.0, 2.0), (13, 5, 3.8, 2.0), (17, 6, 2.8, 1.8),
        (11, 2, 2.8, 1.8),
    ]
    for cx, cy, rx, ry in clusters_left:
        cv.ellipse_fill(cx, cy, rx + 0.6, ry + 0.6, fol[1])
    for cx, cy, rx, ry in clusters_left:
        cv.ellipse_fill(cx, cy, rx, ry, fol[3])
        cv.ellipse_fill(cx - 0.6, cy - 0.5, max(1.0, rx - 1), max(1.0, ry - 0.7), fol[4])
    for hx, hy in [(7, 4), (8, 4), (10, 1), (11, 1), (6, 8), (11, 7), (12, 7), (7, 12), (16, 5)]:
        cv.px(hx, hy, fol[5])
    for hx, hy in [(10, 1), (7, 4), (11, 7)]:
        cv.px(hx, hy, fol[6])
    for dx, dy in [(10, 6), (15, 7), (9, 11), (15, 11), (11, 15), (16, 15)]:
        cv.px(dx, dy, fol[0])

    tomatoes = [
        (6, 11, True), (9, 9, True), (15, 5, True),
        (12, 12, True), (17, 11, False), (19, 8, True), (8, 14, False), (15, 14, True),
    ]
    for tx, ty, is_red in tomatoes:
        c_dark = red[2] if is_red else org[2]
        c_mid = red[4] if is_red else org[4]
        c_hi = red[5] if is_red else org[5]
        cv.rect(tx, ty, tx + 1, ty + 1, c_mid)
        cv.px(tx + 1, ty + 1, c_dark)
        cv.px(tx, ty, c_hi)

    # --- RIGHT PLANTER: Lush broad serrated Shiso herbs rooted in visible 3/4 soil bed ---
    cv.rect(41, 14, 43, 18, wht[5])
    cv.px(41, 14, wht[6])
    cv.px(42, 15, grn[3])
    for sx in (30, 35, 39):
        cv.vline(sx, 15, 19, grn[1])

    shiso_mounds = [
        (29, 14, 3.0, 2.0), (35, 14, 3.4, 2.2), (39, 15, 2.4, 1.8),
        (28, 10, 3.0, 2.2), (33, 9.5, 3.6, 2.5), (39, 10.5, 2.8, 2.1),
        (31, 6.5, 2.8, 1.9), (36, 7, 2.6, 1.9),
    ]
    for cx, cy, rx, ry in shiso_mounds:
        cv.ellipse_fill(cx, cy, rx + 0.6, ry + 0.6, grn[0])
    for cx, cy, rx, ry in shiso_mounds:
        cv.ellipse_fill(cx, cy, rx, ry, grn[2])
        cv.ellipse_fill(cx - 0.5, cy - 0.5, max(1.0, rx - 0.9), max(1.0, ry - 0.7), grn[3])
    shiso_leaves = [
        (27, 9), (29, 6), (31, 5), (35, 6), (38, 9),
        (26, 12), (31, 9), (34, 8), (32, 12), (37, 12),
    ]
    for lx, ly in shiso_leaves:
        cv.px(lx, ly, grn[4])
        cv.px(lx + 1, ly, fol[5])
        cv.px(lx + 1, ly + 1, grn[3])
    for vx, vy in [(30, 11), (35, 11), (33, 7), (29, 14), (37, 14)]:
        cv.px(vx, vy, grn[0])

    return cv.save("jp-j19-danchi-planter-b")


# ---------------------------------------------------------------------------
# 4. jp-j19-danchi-washer-od (2x3 = 32x48, Class A)
# Compact white top-loading Japanese washing machine outdoors on balcony with drain hose
# ---------------------------------------------------------------------------
def gen_danchi_washer_od() -> Path:
    cv = Canvas(32, 48)
    pav = P["pavement"]
    con = P["concrete"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    gls = P["glass"]
    blu = P["blue"]
    tel = P["teal"]
    yel = P["yellow"]
    red = P["red"]

    # Ground drop shadow
    cv.rect(4, 44, 29, 46, pav[0])
    cv.rect(26, 40, 30, 45, pav[1])

    # Outdoor waterproof plastic washer pan (bousui-pan, y=39..45, x=2..26)
    cv.rect(2, 39, 26, 45, con[1])
    cv.rect(3, 39, 25, 43, con[5])
    cv.hline(3, 25, 39, con[6])
    cv.hline(3, 25, 44, con[3])

    # Flexible corrugated grey drain hose snaking out from lower right to floor trap
    hose_pts = [
        (24, 37), (26, 37), (27, 38), (28, 39), (28, 41),
        (27, 42), (26, 43), (28, 44), (29, 44),
    ]
    for i, (hx, hy) in enumerate(hose_pts):
        cv.rect(hx, hy, hx + 1, hy + 1, stl[2])
        cv.px(hx, hy, stl[5] if i % 2 == 0 else con[4])
    cv.rect(27, 44, 30, 45, stl[3])
    cv.px(28, 44, stl[5])

    # Main Washing Machine Body (x=3..24, y=6..42) — strict vertical sides, zero trapezoid!
    cv.rect(3, 6, 24, 42, cw[0])

    # Rear raised control console (y=6..10, 5px deep angled top control deck)
    cv.rect(4, 6, 23, 10, cw[4])
    cv.hline(4, 23, 6, wht[6])
    # Water inlet coupler neatly seated on top-left corner of rear deck
    cv.rect(5, 7, 7, 9, blu[4])
    cv.px(5, 7, wht[6])
    cv.px(6, 8, cw[5])
    # Control membrane buttons & tiny LED display
    cv.rect(9, 7, 13, 9, cw[5])
    cv.px(10, 8, tel[3])
    cv.px(12, 8, blu[4])
    cv.rect(14, 7, 17, 9, stl[1])
    cv.px(15, 8, yel[4])
    cv.rect(18, 7, 22, 9, blu[3])
    cv.px(19, 8, wht[6])
    cv.px(21, 8, red[4])

    # 3/4 Flat Top Deck & Folding Translucent Blue Lid (y=11..19, 9px deep!)
    cv.rect(4, 11, 23, 19, wht[5])
    cv.hline(4, 22, 11, wht[6])
    cv.vline(4, 11, 19, wht[6])
    cv.vline(23, 11, 19, cw[3])

    # Sunken rounded-rect top-loader bi-fold lid (x=6..21, y=12..18)
    cv.rect(6, 12, 21, 18, gls[2])
    cv.rect(7, 12, 20, 17, gls[4])
    cv.hline(7, 20, 15, gls[2])
    cv.hline(7, 19, 13, gls[5])
    cv.line(8, 13, 11, 16, gls[6])
    cv.line(13, 13, 15, 14, gls[6])
    # Recessed lid handle pocket at front center
    cv.rect(11, 17, 16, 18, cw[2])
    cv.hline(12, 15, 17, wht[5])

    # Crisp 1px front top edge + 1px shadow groove separating top & front
    cv.hline(4, 23, 19, wht[6])
    cv.hline(4, 23, 20, cw[1])

    # Vertical Front Body Elevation (y=21..41, x=4..23)
    cv.rect(4, 21, 23, 41, wht[4])
    cv.rect(4, 21, 8, 41, wht[5])
    cv.rect(20, 21, 23, 41, cw[2])
    cv.vline(4, 21, 41, wht[6])

    # Recessed stamped front body panel (x=6..21, y=24..38)
    cv.frame(6, 24, 21, 38, cw[2])
    cv.hline(7, 20, 25, cw[3])
    cv.vline(7, 25, 37, cw[3])
    cv.hline(7, 20, 38, wht[5])
    cv.rect(7, 22, 11, 23, blu[3])
    cv.px(8, 22, cw[5])
    cv.hline(4, 23, 39, cw[2])
    cv.rect(5, 42, 7, 43, stl[1])
    cv.rect(20, 42, 22, 43, stl[1])

    return cv.save("jp-j19-danchi-washer-od")


# ---------------------------------------------------------------------------
# 5. jp-j19-danchi-stair-flt (3x4 = 48x64, Class A)
# Iconic open-front Showa danchi concrete stairwell landing with pale turquoise steel handrail
# ---------------------------------------------------------------------------
def gen_danchi_stair_flt() -> Path:
    cv = Canvas(48, 64)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    tel = P["teal"]
    mid = P["midori"]
    wht = P["white"]
    stn = P["stone"]

    # Ground drop shadow
    cv.rect(3, 60, 45, 62, pav[0])
    cv.hline(4, 44, 62, pav[1])

    # Outer architectural stairwell portal frame (x=2..45, y=3..59)
    cv.rect(2, 3, 45, 59, con[0])

    # Class A 8px deep 3/4 upper floor concrete slab / roof lintel (y=3..10)
    cv.rect(3, 3, 44, 10, con[5])
    cv.hline(3, 44, 3, con[3])
    cv.rect(4, 4, 38, 8, con[6])
    # Concrete roof expansion joint & weathered gravel speckles on 3/4 top slab
    cv.vline(23, 4, 9, con[4])
    for wx, wy in [(8, 6), (15, 5), (31, 7), (40, 5), (41, 8)]:
        cv.px(wx, wy, con[4])
    # Crisp 1px front lintel edge + 3px upper soffit eave shadow
    cv.hline(3, 44, 10, con[6])
    cv.hline(3, 44, 11, con[1])
    cv.rect(3, 12, 44, 14, con[2])

    # Left & Right thick concrete side walls framing the open stairwell
    cv.rect(3, 12, 8, 58, con[4])
    cv.vline(3, 12, 58, con[5])
    cv.vline(8, 14, 56, con[1])
    cv.rect(39, 12, 44, 58, con[3])
    cv.vline(39, 14, 56, con[1])
    cv.vline(40, 14, 56, con[4])
    for py in (22, 34, 46):
        cv.hline(3, 7, py, con[2])
        cv.hline(3, 7, py + 1, con[5])
        cv.hline(40, 44, py, con[2])
        cv.hline(40, 44, py + 1, con[4])

    # Recessed dark stairwell interior cavity (x=9..38, y=14..55)
    cv.rect(9, 14, 38, 55, con[0])
    cv.rect(9, 15, 38, 22, con[1])
    # Rear concrete daylight window block on back wall
    cv.rect(19, 16, 28, 19, con[3])
    cv.rect(20, 17, 27, 18, P["glass"][5])
    cv.vline(23, 16, 19, con[1])
    # Floor indicator green sign plate ("1F") on rear wall
    cv.rect(11, 16, 16, 20, mid[2])
    cv.px(12, 17, wht[6])
    cv.px(12, 18, wht[6])
    cv.px(14, 17, wht[5])
    cv.px(14, 19, wht[5])

    # Mid-landing concrete platform (y=22..26, x=9..38)
    cv.rect(9, 22, 38, 26, con[3])
    cv.hline(9, 23, 22, con[4])
    cv.hline(9, 22, 27, con[1])

    # RIGHT HALF: Upper return stair flight ascending from mid-landing (visible behind turquoise rail!)
    for i in range(5):
        sy = 21 + i * 3
        cv.rect(25, sy, 38, sy + 1, con[4] if i >= 2 else con[3])
        cv.hline(25, 38, sy + 2, con[1])
    # Dark undercroft beneath upper right flight (y=37..55)
    cv.rect(25, 37, 38, 55, pav[0])
    cv.hline(25, 38, 36, con[2])
    cv.hline(25, 38, 37, con[1])
    cv.vline(35, 38, 54, stl[2])
    cv.vline(36, 38, 54, stl[1])
    cv.rect(26, 51, 37, 55, con[2])

    # LEFT HALF: Main lower concrete stair flight descending forward (x=9..22, y=27..55)
    for step in range(6):
        ty = 27 + step * 5
        tread_col = con[4] if step < 2 else con[5]
        nosing_col = stn[4] if step < 2 else con[6]
        cv.rect(9, ty, 22, ty + 2, tread_col)
        cv.hline(9, 22, ty + 2, nosing_col)
        cv.hline(9, 22, ty + 3, con[2])
        cv.hline(9, 22, ty + 4, con[1])
        cv.vline(9, ty, ty + 2, con[3])

    # Central concrete stringer & iconic PALE TURQUOISE-MINT STEEL HANDRAIL!
    cv.vline(23, 25, 56, con[3])
    cv.vline(24, 25, 56, con[1])

    # Mid-landing turquoise safety balustrade across right half (x=24..38, y=27..35)
    for bx in range(26, 38, 3):
        cv.vline(bx, 28, 35, tel[2])
    cv.hline(24, 38, 27, tel[5])
    cv.hline(24, 38, 28, tel[3])
    cv.hline(24, 38, 35, tel[2])

    # Sloped turquoise handrail descending along central stringer (x=22..24)
    for step in range(6):
        by = 24 + step * 5
        cv.vline(23, by, by + 5, tel[2])
        cv.px(22, by, tel[5])
        cv.px(23, by, tel[5])
        cv.px(22, by + 1, tel[4])
        cv.px(23, by + 1, tel[3])
    cv.rect(22, 50, 23, 57, tel[3])
    cv.vline(22, 50, 56, tel[5])
    cv.px(22, 49, tel[5])

    # Front ground threshold apron slab (x=3..44, y=56..59)
    cv.rect(3, 56, 44, 58, con[5])
    cv.hline(9, 23, 56, con[6])
    cv.hline(3, 44, 59, con[2])

    return cv.save("jp-j19-danchi-stair-flt")


# ---------------------------------------------------------------------------
# 6. jp-j19-danchi-mailbox-b (4x3 = 64x48, Class A)
# Grid of brushed-steel Japanese danchi apartment lobby collective mailboxes
# ---------------------------------------------------------------------------
def gen_danchi_mailbox_b() -> Path:
    cv = Canvas(64, 48)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    cw = P["coolwhite"]
    wht = P["white"]
    til = P["tile"]
    yel = P["yellow"]
    aka = P["aka"]
    blu = P["blue"]
    red = P["red"]

    # Ground drop shadow
    cv.rect(3, 44, 61, 46, pav[0])
    cv.hline(4, 60, 46, pav[1])

    # Concrete lobby wall enclosure (x=2..61, y=4..44) — strict vertical sides
    cv.rect(2, 4, 61, 44, con[0])

    # Class A 7px deep 3/4 concrete wall top slab (y=4..10)
    cv.rect(3, 4, 60, 9, con[5])
    cv.hline(3, 60, 4, con[3])
    cv.rect(4, 5, 52, 8, con[6])
    cv.vline(31, 5, 9, con[4])
    # 1px front lintel lip + 2px soffit shadow over mailbox bank
    cv.hline(3, 60, 10, con[6])
    cv.hline(3, 60, 11, con[1])
    cv.hline(3, 60, 12, con[2])

    # Left & right concrete side pilasters (x=3..7 and x=56..60, y=12..40)
    cv.rect(3, 12, 7, 40, con[4])
    cv.vline(3, 12, 40, con[5])
    cv.vline(7, 12, 40, con[2])
    # Tiny red-and-white Japanese postal mark (〒) badge on left pilaster!
    cv.rect(4, 15, 6, 19, wht[5])
    cv.hline(4, 6, 15, red[4])
    cv.hline(4, 6, 17, red[3])
    cv.vline(5, 17, 19, red[3])

    cv.rect(56, 12, 60, 40, con[3])
    cv.vline(56, 12, 40, con[2])
    cv.vline(57, 12, 40, con[4])

    # Lower lobby ceramic-tile baseboard plinth (y=40..43)
    cv.rect(3, 40, 60, 43, til[2])
    cv.hline(3, 60, 40, til[4])
    for tx in range(8, 58, 6):
        cv.vline(tx, 41, 43, til[1])
    cv.hline(3, 60, 43, til[0])

    # Brushed-steel collective mailbox cabinet frame (x=8..55, y=12..39)
    cv.rect(8, 12, 55, 39, stl[1])
    cv.hline(8, 55, 12, stl[6])
    cv.hline(8, 55, 13, stl[4])
    cv.vline(8, 12, 39, stl[5])
    cv.vline(55, 12, 39, stl[2])

    # 6 columns x 3 rows = 18 individual danchi mailboxes!
    peek_flyers = {(1, 0): wht[6], (4, 1): aka[4], (2, 2): blu[5]}
    for row in range(3):
        ry = 14 + row * 8
        for col in range(6):
            cx = 9 + col * 7 + (1 if col >= 3 else 0)
            cv.rect(cx, ry, cx + 6, ry + 6, stl[4])
            cv.hline(cx, cx + 5, ry, stl[5])
            cv.px(cx, ry, cw[4])
            cv.vline(cx + 6, ry, ry + 6, stl[2])
            cv.hline(cx, cx + 6, ry + 6, stl[2])

            cv.hline(cx + 1, cx + 5, ry + 1, stl[6])
            cv.hline(cx + 1, cx + 5, ry + 2, stl[1])

            if (col, row) in peek_flyers:
                fcol = peek_flyers[(col, row)]
                cv.px(cx + 2, ry + 1, fcol)
                cv.px(cx + 3, ry + 1, wht[6])
                cv.px(cx + 2, ry + 2, fcol)

            cv.rect(cx + 1, ry + 4, cx + 3, ry + 4, wht[6])
            cv.px(cx + 2, ry + 4, cw[3])
            cv.px(cx + 5, ry + 4, yel[3] if (col + row) % 3 == 0 else stl[1])

    cv.vline(30, 14, 38, stl[1])
    cv.hline(8, 55, 39, stl[2])

    return cv.save("jp-j19-danchi-mailbox-b")


# ---------------------------------------------------------------------------
# 7. jp-j19-danchi-num-sign (3x3 = 48x48, Class A)
# Weathered off-white concrete danchi wall panel painted with bold dark-green '5号棟'
# ---------------------------------------------------------------------------
def gen_danchi_num_sign() -> Path:
    cv = Canvas(48, 48)
    con = P["concrete"]
    pav = P["pavement"]
    crm = P["cream"]
    stl = P["steel"]
    mid = P["midori"]
    fol = P["foliage"]

    # Ground drop shadow
    cv.rect(4, 44, 45, 46, pav[0])
    cv.hline(5, 44, 46, pav[1])

    # Danchi concrete gable-wall block (x=3..44, y=4..44) — strict vertical sides
    cv.rect(3, 4, 44, 44, con[0])

    # Class A 7px deep 3/4 roof coping slab + aluminum flashing (y=4..10)
    cv.rect(4, 4, 43, 9, con[5])
    cv.hline(4, 43, 4, stl[3])
    cv.rect(5, 5, 38, 8, con[6])
    cv.vline(23, 5, 9, con[4])
    # 1px bright aluminum coping front edge + 2px eave shadow
    cv.hline(3, 44, 10, stl[6])
    cv.px(3, 10, stl[4])
    cv.px(44, 10, stl[3])
    cv.hline(4, 43, 11, con[2])
    cv.hline(4, 43, 12, crm[3])

    # Off-white weathered stucco concrete facade (y=13..39, x=4..43)
    cv.rect(4, 13, 43, 39, crm[5])
    cv.rect(4, 13, 37, 38, crm[6])
    cv.vline(4, 13, 39, crm[6])
    cv.rect(40, 13, 43, 39, crm[4])

    # Precast concrete horizontal seam grooves & subtle weathering streaks
    for gy in (16, 36):
        cv.hline(4, 43, gy, crm[4])
    for wx, wy in [(5, 13), (6, 14), (38, 13), (38, 14), (39, 15), (9, 37), (28, 38)]:
        cv.px(wx, wy, crm[3])

    # Vertical galvanized rainwater downspout along right wall edge (x=40..41)
    cv.vline(40, 11, 42, stl[5])
    cv.vline(41, 11, 42, stl[3])
    for by in (15, 25, 35):
        cv.hline(39, 42, by, stl[2])

    # Bold painted dark-green Showa building number signage: "5号棟"
    g_map = {
        "#": mid[1],
        "+": mid[2],
    }
    # Large crisp geometric numeral '5' (9x14 at x=6, y=18)
    glyph_5 = [
        "#########",
        "#########",
        "###......",
        "###......",
        "###......",
        "########.",
        "#########",
        "......###",
        "......###",
        "......###",
        "......###",
        "###...###",
        "#########",
        ".#######+",
    ]
    cv.bitmap(6, 18, glyph_5, g_map)

    # Crisp pixel kanji '号' (8x12 at x=17, y=20)
    glyph_go = [
        ".######.",
        ".##..##.",
        ".##..##.",
        ".######.",
        "........",
        "########",
        "..##....",
        "..#####.",
        ".....##.",
        ".....##.",
        ".....##.",
        "..####+.",
    ]
    cv.bitmap(17, 20, glyph_go, g_map)

    # Crisp pixel kanji '棟' (11x12 at x=27, y=20: 木 + 東 with open inner counters!)
    glyph_to = [
        ".#.....#...",
        ".#..#######",
        "###....#...",
        ".#...#####.",
        "###..#.#.#.",
        "#.#..#####.",
        ".#...#.#.#.",
        ".#...#####.",
        ".#.....#...",
        ".#....###..",
        ".#...#.#.#.",
        ".#..#..#..#",
    ]
    cv.bitmap(27, 20, glyph_to, g_map)

    # Painted dark-green underline bar beneath '5号棟'
    cv.hline(6, 38, 34, mid[2])

    # Concrete foundation plinth (y=40..43) + neat corner shrub tuft
    cv.rect(4, 40, 43, 43, con[3])
    cv.hline(4, 39, 40, con[4])
    cv.hline(4, 43, 43, con[1])
    cv.ellipse_fill(8.5, 41.5, 4.0, 2.3, fol[1])
    cv.ellipse_fill(8.5, 41.2, 3.2, 1.7, fol[3])
    cv.px(6, 40, fol[5])
    cv.px(7, 40, fol[4])
    cv.px(9, 41, fol[4])

    return cv.save("jp-j19-danchi-num-sign")


# ---------------------------------------------------------------------------
# 8. jp-j19-danchi-bike-shed (5x3 = 80x48, Class A)
# Corrugated dark-green roofed Japanese danchi communal bicycle parking shelter
# ---------------------------------------------------------------------------
def gen_danchi_bike_shed() -> Path:
    cv = Canvas(80, 48)
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    grn = P["green"]
    mid = P["midori"]
    kur = P["kuro"]
    crm = P["cream"]
    red = P["red"]
    blu = P["blue"]

    # Ground drop shadow for concrete pad
    cv.rect(4, 43, 76, 45, pav[0])
    cv.hline(5, 75, 45, pav[1])

    # Concrete bicycle parking floor pad extending cleanly behind racks (x=4..75, y=22..43)
    cv.rect(4, 22, 75, 43, con[1])
    # Deep roof-shaded rear zone of concrete slab (y=23..33)
    cv.rect(5, 23, 74, 33, con[2])
    # Sunlit front apron of concrete slab (y=34..41)
    cv.rect(5, 34, 74, 41, con[4])
    cv.hline(5, 74, 41, con[5])
    cv.hline(5, 74, 42, con[2])
    for jx in (28, 51):
        cv.vline(jx, 23, 41, con[1])

    # Rear galvanized support posts (x=8, 39, 70, y=18..27)
    for px_x in (8, 39, 70):
        cv.rect(px_x, 18, px_x + 1, 27, stl[1])
        cv.vline(px_x, 18, 27, stl[2])

    # Continuous steel wheel-rack anchor rail across slab + 9 wheel-slot hoops!
    cv.hline(7, 72, 26, stl[3])
    cv.hline(7, 72, 27, stl[1])
    rack_xs = [11, 18, 25, 32, 43, 50, 57, 64]
    for rx in rack_xs:
        # Angled 3/4 galvanized wheel-slot guide rails on concrete floor
        cv.vline(rx, 25, 36, stl[4])
        cv.vline(rx + 3, 25, 36, stl[2])
        cv.hline(rx, rx + 3, 25, stl[5])
        cv.hline(rx, rx + 3, 36, stl[4])
        cv.hline(rx + 1, rx + 2, 37, con[1])

    def draw_parked_mamachari(cx: int, frame_hi: Color, frame_lo: Color) -> None:
        """Crisp 1x2 nose-in Japanese mamachari bicycle parked inside rack slot."""
        # Cast shadow on concrete apron
        cv.rect(cx - 1, 37, cx + 4, 40, con[1])
        # Front tire seated inside wheel rack (north)
        cv.rect(cx + 1, 26, cx + 2, 31, kur[1])
        # Open-mesh wire front basket (y=23..26)
        cv.frame(cx - 1, 23, cx + 4, 26, stl[4])
        cv.hline(cx - 1, cx + 4, 23, stl[5])
        cv.px(cx + 1, 25, stl[3])
        cv.px(cx + 2, 24, stl[3])
        # Swept-back chrome handlebars & dark rubber grips (y=25..27)
        cv.hline(cx - 2, cx + 5, 26, stl[6])
        cv.px(cx - 2, 27, kur[1])
        cv.px(cx + 5, 27, kur[1])
        cv.px(cx + 1, 27, stl[5])
        # Step-through painted frame & rear carrier
        cv.rect(cx + 1, 28, cx + 2, 34, frame_lo)
        cv.vline(cx + 1, 28, 34, frame_hi)
        # 3/4 Padded bicycle saddle (y=30..32)
        cv.rect(cx, 30, cx + 3, 31, kur[2])
        cv.hline(cx, cx + 2, 30, kur[4])
        cv.hline(cx, cx + 3, 32, kur[0])
        # Rear wheel, painted fender, & ruby tail reflector facing south
        cv.rect(cx + 1, 34, cx + 2, 41, kur[0])
        cv.vline(cx + 1, 33, 37, frame_hi)
        cv.vline(cx + 2, 33, 37, stl[4])
        cv.px(cx + 1, 37, red[4])
        cv.px(cx + 1, 39, kur[2])
        # Side kickstand resting on slab
        cv.line(cx, 36, cx - 2, 39, stl[3])

    # Park 3 unmanned mamachari bikes in slots 18, 32, 57 — leaving 5 empty steel racks clear!
    draw_parked_mamachari(18, crm[6], crm[4])
    draw_parked_mamachari(32, blu[5], blu[3])
    draw_parked_mamachari(57, red[4], red[2])

    # --- 3/4 CORRUGATED DARK-GREEN SHELTER ROOF (x=2..77, y=3..19, 15px deep top plane!) ---
    cv.rect(2, 3, 77, 18, grn[0])
    cv.vline(3, 4, 17, stl[4])
    cv.vline(76, 4, 17, stl[2])
    cv.hline(3, 76, 3, stl[3])
    cv.hline(3, 76, 4, mid[5])

    for x in range(4, 76):
        phase = (x - 4) % 3
        if phase == 0:
            cv.vline(x, 5, 16, grn[3])
            cv.vline(x, 5, 9, grn[4])
            if x < 56:
                cv.px(x, 5, mid[6])
            cv.px(x, 17, grn[4])
            cv.px(x, 18, grn[2])
        elif phase == 1:
            cv.vline(x, 5, 16, grn[2])
            cv.vline(x, 5, 8, grn[3])
            cv.px(x, 17, grn[3])
            cv.px(x, 18, grn[1])
        else:
            cv.vline(x, 5, 16, grn[1])
            cv.px(x, 17, grn[1])
            cv.px(x, 18, stl[2])

    for x in range(4, 76, 3):
        cv.px(x + 1, 11, grn[1])
    cv.hline(3, 76, 19, stl[2])
    cv.hline(4, 75, 20, con[0])

    # Front galvanized steel upright support posts (x=6, 39, 72)
    for fx in (6, 39, 72):
        cv.vline(fx, 19, 41, stl[5])
        cv.vline(fx + 1, 19, 41, stl[2])
        cv.rect(fx - 1, 41, fx + 2, 42, stl[3])
        cv.px(fx, 41, stl[6])

    return cv.save("jp-j19-danchi-bike-shed")


# ---------------------------------------------------------------------------
# 9. jp-j19-danchi-notice-bd (3x3 = 48x48, Class A)
# Glass-fronted wooden danchi residents-association notice board under pitched mini-roof
# ---------------------------------------------------------------------------
def gen_danchi_notice_bd() -> Path:
    cv = Canvas(48, 48)
    pav = P["pavement"]
    con = P["concrete"]
    wd = P["wood"]
    ced = P["cedar"]
    kaw = P["kawara"]
    mid = P["midori"]
    wht = P["white"]
    crm = P["cream"]
    gls = P["glass"]
    stl = P["steel"]
    red = P["red"]
    blu = P["blue"]
    yel = P["yellow"]

    # Ground shadow under posts and board overhang
    cv.rect(6, 43, 14, 45, pav[0])
    cv.rect(33, 43, 41, 45, pav[0])
    cv.rect(12, 44, 35, 45, pav[1])

    # Two sturdy wooden legs & concrete footings (y=34..44)
    for lx in (8, 36):
        cv.rect(lx - 1, 40, lx + 4, 44, con[1])
        cv.rect(lx, 40, lx + 3, 41, con[5])
        cv.rect(lx, 42, lx + 3, 43, con[3])
        cv.rect(lx, 34, lx + 3, 40, wd[1])
        cv.vline(lx + 1, 34, 40, wd[4])
        cv.vline(lx + 2, 34, 40, wd[3])

    # --- 3/4 PITCHED MINI-ROOF (x=3..44, y=3..13, 8px deep visible slope!) ---
    cv.rect(4, 3, 43, 11, kaw[0])
    cv.rect(3, 6, 44, 12, kaw[0])
    cv.hline(5, 42, 3, kaw[5])
    cv.hline(5, 42, 4, kaw[6])
    cv.rect(4, 5, 43, 10, kaw[3])
    cv.rect(4, 5, 34, 8, kaw[4])
    for sx in range(6, 43, 4):
        cv.vline(sx, 5, 10, kaw[5])
        cv.vline(sx + 1, 5, 10, kaw[2])
    cv.hline(4, 43, 11, ced[4])
    cv.hline(4, 30, 11, ced[5])
    cv.hline(5, 42, 12, wd[0])
    cv.hline(6, 41, 13, wd[1])

    # --- WOODEN DISPLAY CABINET (x=6..41, y=14..34) ---
    cv.rect(6, 14, 41, 34, wd[0])
    cv.rect(7, 14, 40, 33, wd[3])
    cv.hline(7, 40, 14, ced[4])
    cv.vline(7, 14, 33, ced[4])
    cv.hline(5, 42, 32, ced[5])
    cv.hline(5, 42, 33, wd[3])
    cv.hline(6, 41, 34, wd[1])

    # Interior dark-green felt pinboard (x=9..38, y=16..31)
    cv.rect(9, 16, 38, 31, mid[1])
    cv.rect(10, 17, 37, 30, mid[2])

    # Pinned community notices & flyers
    cv.rect(11, 18, 16, 24, wht[5])
    cv.hline(11, 16, 18, blu[4])
    cv.px(13, 17, red[4])
    for ty in (20, 22):
        cv.hline(12, 15, ty, stl[3])

    cv.rect(12, 26, 16, 29, yel[5])
    cv.px(14, 26, red[4])
    cv.hline(13, 15, 28, yel[2])

    cv.rect(18, 18, 22, 28, wht[6])
    cv.px(20, 18, blu[4])
    for ty in (20, 22, 24, 26):
        cv.hline(19, 21, ty, stl[4])

    cv.rect(26, 18, 31, 26, crm[6])
    cv.hline(26, 31, 18, red[4])
    cv.hline(26, 31, 19, red[3])
    cv.rect(27, 21, 30, 24, red[4])
    cv.px(28, 22, yel[5])

    cv.rect(33, 19, 37, 28, wht[5])
    cv.hline(33, 37, 19, mid[4])
    for ty in (21, 23, 25, 27):
        cv.hline(34, 36, ty, stl[3])

    # Sliding glass doors aluminum inner frame & central meeting stile
    cv.frame(9, 16, 38, 31, stl[3])
    cv.vline(23, 16, 31, stl[5])
    cv.vline(24, 16, 31, stl[2])
    cv.line(11, 29, 15, 25, gls[6])
    cv.line(28, 29, 32, 25, gls[6])
    cv.px(22, 24, stl[6])
    cv.px(25, 24, stl[6])

    return cv.save("jp-j19-danchi-notice-bd")


# ---------------------------------------------------------------------------
# 10. jp-j19-danchi-sand-dc (4x2 = 64x32, Class C - Walkable Ground Decal)
# Sunken concrete-rimmed danchi courtyard sandpit with plastic shovel and bucket
# ---------------------------------------------------------------------------
def gen_danchi_sand_dc() -> Path:
    cv = Canvas(64, 32)
    con = P["concrete"]
    crm = P["cream"]
    strw = P["straw"]
    ert = P["earth"]
    red = P["red"]
    yel = P["yellow"]
    blu = P["blue"]
    wht = P["white"]

    # Outer flush rounded concrete curb ring (x=2..61, y=2..29)
    cv.rect(3, 2, 60, 29, con[2])
    cv.rect(2, 3, 61, 28, con[2])
    # Beveled low concrete curb top face (4px wide walkable rim)
    cv.rect(3, 3, 60, 28, con[4])
    cv.hline(4, 59, 3, con[5])
    cv.vline(3, 4, 27, con[5])
    cv.hline(4, 59, 28, con[3])
    cv.vline(60, 4, 27, con[3])
    for jx in range(14, 56, 12):
        cv.vline(jx, 3, 5, con[3])
        cv.vline(jx, 26, 28, con[3])
    cv.hline(3, 5, 15, con[3])
    cv.hline(58, 60, 15, con[3])

    # Sunken sandpit interior cavity (x=6..57, y=6..25)
    # 3/4 Sunken north concrete inner riser wall (3px tall: y=6..8) + west inner edge
    cv.rect(6, 6, 57, 8, con[2])
    cv.hline(6, 57, 6, con[1])
    cv.vline(6, 6, 25, con[2])
    cv.vline(57, 6, 25, con[3])
    cv.hline(6, 57, 25, con[5])

    # Calm warm sand bed (x=7..56, y=9..24)
    cv.rect(7, 9, 56, 24, crm[3])
    cv.hline(7, 56, 9, crm[2])
    cv.vline(7, 9, 24, crm[2])

    # Gentle organic sand mounds & shallow play scoop
    cv.ellipse_fill(20, 16, 9.0, 4.0, crm[4])
    cv.ellipse_fill(18, 15, 5.5, 2.5, crm[5])
    cv.ellipse_fill(41, 17, 11.0, 4.5, crm[4])
    cv.ellipse_fill(39, 15.5, 6.0, 2.3, crm[5])
    cv.ellipse_fill(29, 18, 4.2, 2.0, strw[3])
    cv.hline(27, 31, 19, crm[4])
    cv.hline(12, 17, 21, strw[3])
    cv.hline(13, 18, 22, crm[4])
    cv.hline(48, 53, 12, crm[4])
    cv.hline(22, 26, 12, crm[4])

    # Tiny molded sand-castle cake cylinder (x=20..24, y=13..16)
    cv.rect(20, 13, 24, 16, strw[3])
    cv.rect(20, 13, 23, 14, crm[5])
    cv.hline(21, 23, 15, ert[4])
    cv.hline(21, 24, 16, strw[2])

    # Micro toy 1: Blue plastic hand shovel with loop grip & scoop blade (x=32..40, y=19..22)
    # Loop handle on left
    cv.rect(32, 20, 33, 21, blu[4])
    cv.px(32, 20, blu[5])
    # Stem
    cv.hline(34, 36, 20, blu[4])
    # Scoop blade on right
    cv.rect(37, 19, 40, 21, blu[3])
    cv.hline(37, 39, 19, blu[5])
    cv.px(38, 20, blu[4])
    cv.hline(36, 40, 22, strw[2])

    # Micro toy 2: Tapered red & yellow plastic beach bucket (x=44..51, y=13..20)
    # Sand contact shadow
    cv.hline(45, 50, 21, strw[2])
    # Tapered pail body (wider at top y=15..17, narrower at base y=18..20)
    cv.rect(45, 15, 50, 17, red[3])
    cv.rect(46, 18, 49, 20, red[3])
    cv.vline(45, 15, 17, red[4])
    cv.vline(46, 18, 20, red[4])
    cv.vline(50, 15, 17, red[2])
    cv.vline(49, 18, 20, red[2])
    # 3/4 Oval yellow rim & sand inside top opening (y=13..15)
    cv.hline(45, 50, 13, yel[5])
    cv.rect(44, 14, 51, 15, yel[4])
    cv.hline(45, 50, 14, crm[5])
    # Curved white plastic bail handle resting to the right
    cv.px(51, 15, wht[6])
    cv.px(52, 16, wht[6])
    cv.px(52, 17, wht[5])
    cv.px(51, 18, wht[4])

    return cv.save("jp-j19-danchi-sand-dc")


def build_preview_4x_with_1x_inset(pieces: Sequence[Path], out_path: Path) -> Path:
    """Render 4x nearest-neighbor QA sheet + non-overlapping 1x actual-size inset box."""
    from PIL import ImageDraw

    cols = 5
    rows = (len(pieces) + cols - 1) // cols
    cell_w, cell_h = 352, 344
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (28, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(pieces):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(46, 52, 66, 255),
            outline=(76, 86, 106, 255),
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        label = f"{idx + 1}. {sp.stem} ({w}x{h})"
        draw.text((x0 + 8, y0 + 6), label, fill=(232, 238, 248, 255))

        # Dedicated upper stage for exact 4x nearest-neighbor sprite (zero overlap with 1x inset)
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        stage_top = y0 + 28
        stage_h = cell_h - 96
        px = x0 + (cell_w - im4.width) // 2
        py = stage_top + max(0, (stage_h - im4.height) // 2)
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in bottom-right corner strip
        inset_w = max(w + 12, 48)
        inset_h = max(h + 18, 52)
        ix0 = x0 + cell_w - 12 - inset_w
        iy0 = y0 + cell_h - 10 - inset_h
        draw.rectangle(
            [ix0, iy0, ix0 + inset_w, iy0 + inset_h],
            fill=(32, 36, 48, 255),
            outline=(96, 108, 132, 255),
        )
        draw.text((ix0 + 4, iy0 + 2), "1x", fill=(180, 190, 210, 255))
        sheet.alpha_composite(im, (ix0 + (inset_w - w) // 2, iy0 + 13 + (inset_h - 15 - h) // 2))

    sheet.save(out_path)
    return out_path


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        gen_danchi_futon_blc,
        gen_danchi_laundry_p,
        gen_danchi_planter_b,
        gen_danchi_washer_od,
        gen_danchi_stair_flt,
        gen_danchi_mailbox_b,
        gen_danchi_num_sign,
        gen_danchi_bike_shed,
        gen_danchi_notice_bd,
        gen_danchi_sand_dc,
    ]
    written: List[Path] = []
    for fn in builders:
        p = fn()
        written.append(p)
        print(f"Generated {p.name}")

    preview_path = build_preview_4x_with_1x_inset(sorted(written), BATCH_DIR / "preview_4x.png")
    print(f"Wrote 4x+1x QA preview: {preview_path}")


if __name__ == "__main__":
    main()
