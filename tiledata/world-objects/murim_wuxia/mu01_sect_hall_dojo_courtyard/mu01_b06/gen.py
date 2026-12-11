#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b06.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b06
Title: 제자 숙소·문파 식당·부엌·목욕탕 (10)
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


def draw_steam_puff(c: Canvas, cx: int, cy: int, rad: int) -> None:
    """Draw a crisp 16-bit opaque steam cloud puff with coolwhite shadow & white highlight."""
    wht = R["white"]
    cwh = R["coolwhite"]
    if rad <= 1:
        c.rect(cx - 1, cy, cx + 1, cy + 1, cwh[3])
        c.px(cx, cy - 1, wht[5])
        c.px(cx - 1, cy, wht[6])
        c.px(cx, cy, wht[5])
        return
    c.ellipse(cx, cy, rad + 0.4, rad * 0.75 + 0.3, cwh[2])
    c.ellipse(cx, cy - 0.3, rad - 0.3, rad * 0.68, wht[4])
    c.ellipse(cx - 0.5, cy - 0.6, max(1.0, rad - 1.0), max(0.8, rad * 0.5), wht[6])


# ---------------------------------------------------------------------------
# 1. mu-w01-drm-bed — 32x48px (2x3, Class A)
# 제자 숙소 목재 평상 침대·이불 — Simple sturdy pine disciple bunk with neatly
# folded indigo quilt and bolster pillow.
# ---------------------------------------------------------------------------
def make_drm_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    ert = R["earth"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow under bunk frame & legs
    c.rect(3, 44, 28, 46, kur[0])
    c.hline(5, 26, 43, kur[1])
    c.px(3, 46, None)
    c.px(28, 46, None)

    # Low under-bed storage slat stretcher (between front & back legs)
    c.rect(6, 41, 25, 43, dwd[1])
    for sx in range(7, 25, 3):
        c.hline(sx, sx + 1, 41, wod[3])
        c.hline(sx, sx + 1, 42, wod[2])

    # --- Pine Headboard at North (x=3..28, y=2..11) ---
    c.rect(3, 2, 28, 11, dwd[0])
    # Corner posts (x=3..5, x=26..28)
    for px0, is_l in ((3, True), (26, False)):
        c.rect(px0 + 1, 2, px0 + 1, 3, cha[7] if is_l else cha[6])
        c.px(px0 + 2, 2, cha[6] if is_l else cha[5])
        c.vline(px0 + 1, 4, 10, cha[6] if is_l else cha[5])
        c.vline(px0 + 2, 4, 10, cha[4])
    # Top rail of headboard (x=6..25, y=3..5)
    c.hline(6, 25, 3, cha[7])
    c.hline(6, 25, 4, cha[5])
    c.hline(6, 25, 5, dwd[1])
    # Recessed decorative lattice panel in headboard (x=6..25, y=6..9)
    c.rect(6, 6, 25, 9, flw[2])
    c.hline(7, 24, 7, flw[3])
    for lx in (9, 13, 18, 22):
        c.vline(lx, 6, 9, dwd[2])
        c.vline(lx + 1, 6, 9, cha[5])
    # Central carved wood medallion in headboard
    c.rect(15, 6, 16, 9, cha[6])
    c.px(15, 7, cha[7])

    # --- Main Pine Platform Deck (x=2..29, y=10..38) ---
    c.rect(2, 10, 29, 39, dwd[0])
    # Left & Right pine side frame rails (x=3..4 and x=27..28)
    c.vline(3, 11, 37, cha[6])
    c.vline(4, 11, 37, cha[4])
    c.vline(27, 11, 37, cha[5])
    c.vline(28, 11, 37, cha[3])
    # Top inner edge below headboard
    c.hline(5, 26, 10, dwd[1])

    # Woven rush / straw sleeping mat inset on upper platform (x=5..26, y=11..22)
    for y in range(11, 23):
        for x in range(5, 27):
            weave = (x + (y % 2) * 2) % 4
            if weave == 0:
                col = ert[4]
            elif weave == 1:
                col = cha[6]
            elif weave == 2:
                col = ert[5]
            else:
                col = ert[3]
            if y == 11:
                col = ert[2]  # headboard cast shadow
            elif x == 5:
                col = cha[6]
            elif x == 26:
                col = ert[2]
            c.px(x, y, col)
    # Mat indigo cloth binding tape along left/right edges
    c.vline(5, 11, 22, nav[2])
    c.vline(26, 11, 22, nav[1])

    # --- Cylindrical Bolster Pillow (목침/원통 베개, x=7..24, y=12..17) ---
    # Drop shadow on mat
    c.hline(8, 24, 18, ert[1])
    c.rect(7, 12, 24, 17, nav[0])
    c.px(7, 12, ert[3])
    c.px(24, 12, ert[3])
    c.px(7, 17, ert[1])
    c.px(24, 17, ert[1])
    # Indigo bolster fabric cylinder with top-left highlight & embroidered white central band
    c.hline(8, 23, 13, blu[4])
    c.hline(9, 18, 13, blu[5])
    c.hline(8, 23, 14, nav[4])
    c.hline(8, 23, 15, nav[3])
    c.hline(8, 23, 16, nav[1])
    # Central crisp white cotton band around bolster (x=13..18)
    for by, wc in ((13, wht[6]), (14, wht[5]), (15, crm[4]), (16, crm[2])):
        c.hline(13, 18, by, wc)
    # Decorative indigo stitch dots on white band
    c.px(14, 14, nav[3])
    c.px(17, 14, nav[3])
    # Pleated circular wood/cloth bolster end caps
    c.vline(8, 13, 16, cha[6])
    c.vline(23, 13, 16, cha[4])

    # --- Turned-back White Cotton Undersheet Cuff (x=4..27, y=21..24) ---
    c.hline(4, 27, 21, crm[2])
    c.hline(4, 27, 22, wht[6])
    c.hline(4, 27, 23, wht[5])
    c.hline(4, 27, 24, crm[3])
    c.px(4, 22, crm[4])
    c.px(27, 22, crm[3])
    c.px(27, 23, crm[2])

    # --- Neatly Folded Thick Indigo Cotton Quilt (x=3..28, y=24..37) ---
    # Slight 1px soft overhang onto side timber rails
    c.rect(3, 24, 28, 37, nav[0])
    for y in range(25, 37):
        for x in range(4, 28):
            # Base 3/4 top plane lighting (brighter top-left, deeper bottom-right)
            if y == 25:
                col = blu[4] if x < 22 else nav[4]
            elif y >= 35:
                # Rounded front fold thickness of quilt
                col = nav[2] if y == 35 else nav[1]
            else:
                if x <= 6:
                    col = blu[3]
                elif x >= 25:
                    col = nav[2]
                else:
                    col = nav[3] if (x + y) % 7 != 0 else blu[3]

                # Traditional square quilting tack stitches & puff highlights
                gx = (x - 6) % 5
                gy = (y - 26) % 4
                if 6 <= x <= 25 and 26 <= y <= 34:
                    if gx == 0 and gy == 0:
                        col = nav[1]  # dimple tack stitch
                    elif gx == 1 and gy == 1:
                        col = blu[4] if x < 20 else nav[4]  # quilted puff highlight
                    elif gx == 4 or gy == 3:
                        col = nav[2]  # subtle quilt seam crease
            c.px(x, y, col)

    # Decorative pale-blue inner border trim on quilt
    c.hline(6, 25, 26, blu[4])
    c.hline(6, 25, 34, nav[4])
    c.vline(6, 26, 34, blu[4])
    c.vline(25, 26, 34, nav[4])

    # --- Front Vertical Pine Platform Apron & Sturdy Corner Legs (y=38..45) ---
    # Front rail top bevel (y=38) & front face (y=39..41)
    c.rect(2, 38, 29, 41, dwd[0])
    c.hline(3, 28, 38, cha[6])
    c.hline(4, 18, 38, cha[7])
    c.hline(3, 28, 39, cha[4])
    c.hline(3, 28, 40, cha[3])
    # Wooden tenon pegs on front apron
    c.px(5, 39, cha[6])
    c.px(26, 39, cha[5])

    # Left & Right Sturdy Square Pine Legs (x=2..6 and x=25..29, y=38..45)
    for lx, is_l in ((2, True), (25, False)):
        c.rect(lx, 38, lx + 4, 45, dwd[0])
        c.vline(lx + 1, 39, 44, cha[6] if is_l else cha[5])
        c.vline(lx + 2, 39, 44, cha[4])
        c.vline(lx + 3, 39, 44, cha[2])
        c.hline(lx + 1, lx + 3, 38, cha[7] if is_l else cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-drm-chest — 32x32px (2x2, Class A)
# 무복·행낭 보관 놋쇠 자물쇠 목궤 — Dark wooden clothes trunk with brass
# butterfly hinges and neatly folded martial robes.
# ---------------------------------------------------------------------------
def make_drm_chest() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(3, 28, 28, 30, kur[0])
    c.hline(2, 29, 29, kur[0])
    c.px(2, 30, None)
    c.px(29, 30, None)

    # --- Main Dark Rosewood / Walnut Clothes Trunk Body (x=2..29, y=8..29) ---
    c.rect(2, 8, 29, 27, dwd[0])

    # Carved bracket feet at left & right bottom corners (y=26..29)
    for fx, is_l in ((2, True), (24, False)):
        c.rect(fx, 26, fx + 5, 29, dwd[0])
        c.hline(fx + 1, fx + 4, 27, wod[3] if is_l else wod[2])
        c.hline(fx + 1, fx + 4, 28, dwd[2])
    # Shaped apron arch between feet
    c.hline(8, 23, 27, dwd[0])

    # --- 3/4 Top Lid Plane of Trunk (x=2..29, y=8..16) ---
    c.hline(3, 28, 9, wod[5])  # back top-left highlight bevel
    c.rect(3, 10, 28, 15, wod[3])
    # Recessed inner darkwood lid panel (x=5..26, y=10..14)
    c.rect(5, 10, 26, 14, dwd[3])
    for y in range(10, 15):
        for x in range(5, 27):
            if (x + y * 2) % 6 == 0:
                c.px(x, y, wod[3])  # subtle polished wood grain
            elif y == 10:
                c.px(x, y, dwd[2])
    c.vline(3, 9, 15, wod[5])
    c.vline(4, 10, 15, wod[4])
    c.vline(28, 9, 15, dwd[2])
    # Lid front lip overhang (y=16..17)
    c.hline(2, 29, 16, dwd[0])
    c.hline(3, 28, 16, wod[5])
    c.hline(4, 16, 16, ced[5])
    c.hline(2, 29, 17, dwd[0])

    # Brass corner brackets on lid corners
    for bx in (3, 26):
        c.rect(bx, 9, bx + 2, 10, org[4])
        c.px(bx, 9, org[5])
        c.rect(bx, 15, bx + 2, 16, org[4])
        c.px(bx, 15, org[5])

    # --- Brass Butterfly Hinges along back seam (x=7..10 and x=20..23, y=8..11) ---
    for hx in (7, 20):
        # Winged butterfly brass plates
        c.px(hx, 8, org[4])
        c.px(hx + 3, 8, org[3])
        c.hline(hx, hx + 3, 9, org[5])
        c.hline(hx + 1, hx + 2, 9, org[3])  # hinge pin center
        c.hline(hx, hx + 3, 10, org[4])
        c.px(hx, 11, org[3])
        c.px(hx + 3, 11, org[2])

    # --- Neatly Folded Disciple Martial Robes & Travel Pouch on Right Half of Lid ---
    # Placed at x=15..27, y=4..14 so left butterfly hinge & polished lid remain clear!
    # Shadow on lid
    c.hline(15, 27, 15, dwd[1])
    # Bottom folded white inner tunic layer (y=11..14, x=15..26)
    c.rect(15, 11, 26, 14, nav[0])
    c.hline(16, 25, 12, wht[5])
    c.hline(16, 25, 13, crm[3])
    # Upper folded indigo outer martial robe (무복, x=15..26, y=6..11)
    c.rect(15, 6, 26, 11, nav[0])
    c.rect(16, 7, 25, 9, blu[4])
    c.hline(16, 22, 7, blu[5])
    c.hline(16, 25, 10, nav[3])
    # Crossed white collar lapel & crimson martial belt sash (무복 깃·허리띠)
    c.line(18, 7, 21, 9, wht[6])
    c.line(23, 7, 20, 9, crm[4])
    c.rect(19, 7, 21, 11, red[2])
    c.vline(20, 7, 10, red[4])
    c.px(20, 7, red[5])
    # Small tied tan cloth travel pouch (행낭) resting behind robe corner (x=12..16, y=5..9)
    c.ellipse(14.0, 7.5, 2.5, 2.2, dwd[0])
    c.ellipse(14.0, 7.5, 1.7, 1.4, cha[6])
    c.px(13, 7, cha[7])
    c.px(14, 5, cha[7])  # top knot ears
    c.px(13, 5, cha[6])
    c.px(14, 6, red[3])  # red string tie

    # --- Front Vertical Face of Trunk (x=2..29, y=18..26) ---
    c.rect(3, 18, 28, 26, dwd[2])
    # Left & Right recessed front panels
    for px0, px1 in ((5, 12), (19, 26)):
        c.frame(px0, 19, px1, 25, dwd[1])
        c.rect(px0 + 1, 20, px1 - 1, 24, wod[2])
        c.hline(px0 + 1, px1 - 1, 20, dwd[1])
        c.hline(px0 + 1, px1 - 1, 24, wod[3])
    # Vertical corner stiles & brass corner guards
    c.vline(3, 18, 26, wod[3])
    c.vline(28, 18, 26, dwd[1])
    for bx in (3, 27):
        c.vline(bx, 24, 26, org[3])
        c.px(bx, 25, org[4])

    # Forged iron side carrying handles (x=1, x=30, y=18..22)
    for sx, col_h in ((1, stl[4]), (30, stl[2])):
        c.vline(sx, 19, 22, kur[1])
        c.px(sx, 20, col_h)
        c.px(sx, 21, col_h)

    # --- Ornate Central Brass Lock Escutcheon & Barrel Padlock (놋쇠 앞바탕·통자물쇠) ---
    # Circular/octagonal brass plate spanning lid seam (x=13..18, y=15..22)
    c.rect(13, 15, 18, 22, dwd[0])
    c.rect(14, 15, 17, 21, org[3])
    c.rect(13, 16, 18, 20, org[4])
    c.px(14, 16, org[5])
    c.px(15, 16, org[5])
    # Horizontal traditional Chinese/Korean brass barrel padlock (y=19..21, x=13..18)
    c.hline(14, 17, 18, kur[1])  # shackle bar
    c.rect(13, 19, 18, 21, org[2])
    c.hline(13, 17, 19, org[5])
    c.hline(14, 18, 20, org[4])
    c.px(18, 20, org[2])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-drm-wash — 32x32px (2x2, Class A)
# 나무 세숫대야·수건 걸이 세면대 — Tripod timber washstand holding a hammered
# copper basin and hanging linen towel.
# ---------------------------------------------------------------------------
def make_drm_wash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    nav = R["navy"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadow under tripod feet
    c.ellipse(15.5, 28.5, 11.5, 2.2, kur[0])

    # --- Rear Upright Towel Rack Frame (x=5..26, y=2..17) ---
    for px0, is_l in ((6, True), (23, False)):
        # Turned wood finial cap (y=2..4)
        c.rect(px0, 2, px0 + 2, 16, dwd[0])
        c.px(px0 + 1, 2, cha[7] if is_l else cha[6])
        c.px(px0 + 1, 3, cha[5])
        c.vline(px0 + 1, 5, 15, cha[6] if is_l else cha[5])
    # Horizontal top towel bar (x=5..26, y=4..6)
    c.rect(5, 4, 26, 6, dwd[0])
    c.hline(5, 26, 4, dwd[0])
    c.hline(6, 25, 5, cha[6])
    c.hline(7, 16, 5, cha[7])

    # --- Hanging Folded Linen Towel draped over Right Side of Top Bar (x=16..22, y=4..14) ---
    c.rect(16, 4, 22, 14, nav[1])
    c.rect(17, 4, 21, 13, wht[5])
    c.vline(17, 4, 13, wht[6])  # top-left bright linen edge
    c.vline(19, 6, 13, crm[4])  # vertical fold crease
    c.vline(21, 5, 13, crm[3])  # right shaded fold
    # Woven indigo stripe near towel hem (y=11..12)
    c.hline(17, 21, 11, nav[3])
    c.px(17, 11, blu_col := R["blue"][4])
    c.px(19, 11, nav[2])
    # Fringed bottom towel tassels (y=14)
    for tx in (17, 19, 21):
        c.px(tx, 14, crm[4])

    # --- Lower Tripod Legs & Triangular Soap Stretcher (y=18..29) ---
    # Rear center leg (x=14..16, y=20..27)
    c.rect(14, 20, 16, 27, dwd[0])
    c.vline(15, 20, 26, flw[2])

    # Lower horizontal stretcher shelf (x=8..23, y=23..25)
    c.rect(8, 23, 23, 25, dwd[0])
    c.hline(9, 22, 24, cha[4])
    # Small green herbal soap bar on wooden soap dish (x=13..17, y=22..24)
    c.rect(13, 22, 17, 23, mid[5])
    c.hline(13, 16, 22, mid[6])
    c.px(17, 23, mid[3])

    # Splayed Front-Left & Front-Right Tripod Legs
    # Front-left leg: (9,18) down-left to (5,29)
    for step in range(12):
        ly = 18 + step
        lx = 9 - (step * 4) // 11
        c.rect(lx, ly, lx + 3, ly, dwd[0])
        c.px(lx + 1, ly, cha[6])
        c.px(lx + 2, ly, cha[4])
    # Front-right leg: (19,18) down-right to (23,29)
    for step in range(12):
        ly = 18 + step
        lx = 19 + (step * 4) // 11
        c.rect(lx, ly, lx + 3, ly, dwd[0])
        c.px(lx + 1, ly, cha[5])
        c.px(lx + 2, ly, cha[3])

    # Circular timber basin cradle ring (cx=15.5, cy=17.5, rx=10.5, ry=4.5)
    c.ellipse(15.5, 17.8, 10.6, 4.4, dwd[0])
    c.ellipse(15.5, 17.5, 9.6, 3.6, cha[4])

    # --- Hammered Copper Washbasin (세숫대야, cx=15.5, cy=15.0) ---
    # Deep rounded copper exterior bowl (y=15..21)
    c.ellipse(15.5, 16.8, 9.5, 5.0, aka[0])
    for y in range(16, 22):
        for x in range(6, 26):
            dx = (x - 15.5) / 8.7
            dy = (y - 16.6) / 4.2
            if dx * dx + dy * dy <= 1.0:
                # Hammered copper facet pattern + cylindrical shading
                facet = ((x * 3 + y * 5) % 4 == 0)
                if dx < -0.35:
                    col = org[5] if facet else aka[6]
                elif dx < 0.15:
                    col = aka[6] if facet else aka[5]
                elif dx < 0.55:
                    col = aka[4] if facet else aka[3]
                else:
                    col = aka[2]
                c.px(x, y, col)

    # Wide Flared Hammered Copper Rim (cx=15.5, cy=14.8, rx=10.2, ry=4.4)
    c.ellipse(15.5, 14.8, 10.3, 4.5, aka[0])
    for y in range(10, 20):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.4
            dy = (y - 14.8) / 3.7
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.64:
                    # Flared copper lip with top-left specular gleam
                    if dx + dy < -0.3:
                        col = aka[7]
                    elif dx < 0.2:
                        col = org[4] if (x + y) % 2 == 0 else aka[6]
                    else:
                        col = aka[4]
                    c.px(x, y, col)
                else:
                    # Clear shimmering wash water inside copper bowl
                    if dy < -0.35:
                        col = aka[3]  # inner back copper wall visible above water line
                    else:
                        if dx + dy < -0.15:
                            col = gls[5]
                        elif dx > 0.35:
                            col = gls[3]
                        else:
                            col = gls[4]
                    c.px(x, y, col)

    # Crisp curved water ripple highlights
    c.hline(11, 15, 14, gls[6])
    c.px(12, 14, wht[6])
    c.px(13, 14, wht[6])
    c.hline(15, 18, 16, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-drm-tbl — 64x32px (4x2, Class A)
# 문파 식당 6인용 긴 원목 식탁·의자 — Long communal dining hall table set with
# steamed buns, rice bowls, and benches.
# ---------------------------------------------------------------------------
def make_drm_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    crm = R["cream"]
    grn = R["green"]
    mid = R["midori"]
    kur = R["kuro"]

    # Ground contact shadows under table & front/rear benches
    c.rect(5, 24, 58, 27, kur[0])
    c.rect(7, 29, 56, 30, kur[0])

    # --- Rear Communal 3-Person Wooden Bench peeking behind table (x=8..55, y=2..7) ---
    c.rect(8, 2, 55, 6, dwd[0])
    c.hline(9, 54, 3, flw[4])  # top-left lit plank edge
    c.hline(9, 54, 4, flw[3])
    c.hline(9, 54, 5, flw[2])
    # Bench plank divisions / tenons
    for tx in (12, 31, 51):
        c.px(tx, 4, dwd[2])

    # --- Main Heavy Rectangular Pine Dining Table (x=3..60, y=6..26) ---
    # Sturdy Table Legs behind front bench (visible at left x=5..8, center x=30..33, right x=55..58)
    for lx in (5, 30, 55):
        c.rect(lx, 19, lx + 3, 26, dwd[0])
        c.vline(lx + 1, 20, 25, flw[3])
        c.vline(lx + 2, 20, 25, flw[1])
    # Under-table horizontal apron rail (x=8..55, y=19..21)
    c.rect(8, 19, 55, 21, dwd[0])
    c.hline(9, 54, 20, wod[2])

    # 3/4 Solid Pine Tabletop (x=3..60, y=6..19)
    c.rect(3, 6, 60, 19, dwd[0])
    # Top plane (y=7..16)
    for y in range(7, 17):
        for x in range(4, 60):
            # Breadboard end caps at x=4..6 and x=57..59
            if x <= 6 or x >= 57:
                col = cha[6] if x <= 6 else cha[4]
                if y == 7:
                    col = cha[7] if x <= 6 else cha[5]
            else:
                # 3 wide horizontal pine planks with subtle wood grain
                if y in (10, 13):
                    col = flw[2]  # plank seam
                else:
                    base = cha[6] if (y < 10 and x < 36) else cha[5]
                    if x > 48:
                        base = cha[4]
                    if (x + y * 5) % 11 == 0:
                        base = cha[4] if base == cha[5] else cha[5]
                    col = base
                if y == 7:
                    col = cha[7] if x < 45 else cha[6]
            c.px(x, y, col)

    # Thick front vertical edge of tabletop slab (y=17..18)
    c.hline(4, 59, 17, cha[4])
    c.hline(4, 28, 17, cha[5])
    c.hline(4, 59, 18, flw[1])

    # --- Communal Dining Feast Set on Tabletop ---
    # 1) Central Woven Bamboo Steamer Platter of Plump White Steamed Buns (만두/찐빵, cx=31.5, cy=11.5)
    c.ellipse(31.5, 11.8, 6.2, 3.6, dwd[1])
    c.ellipse(31.5, 11.5, 5.4, 3.0, cha[4])
    c.ellipse(31.5, 11.5, 4.4, 2.3, cha[2])
    # 5 plump white steamed buns arranged inside basket
    bun_coords = [(29, 11), (32, 10), (34, 11), (30, 12), (33, 12)]
    for bx, by in bun_coords:
        c.rect(bx - 1, by, bx + 1, by + 1, crm[4])
        c.hline(bx - 1, bx, by, wht[6])
        c.px(bx + 1, by, wht[5])

    # 2) Side Dishes & Clay Tea Pot (left side x=20..23, right side x=40..44)
    # Left: Ceramic side-dish plate of stir-fried greens / pickled vegetables (x=20..24, y=10..13)
    c.ellipse(22.0, 11.5, 2.6, 1.8, nav[1])
    c.ellipse(22.0, 11.5, 1.9, 1.2, wht[5])
    c.px(21, 11, grn[4])
    c.px(22, 11, grn[5])
    c.px(23, 11, grn[3])
    c.px(22, 12, mid[4])

    # Right: Terracotta Zisha / clay tea pitcher + tea cups (x=40..44, y=9..13)
    c.ellipse(42.0, 11.5, 2.4, 2.0, dwd[0])
    c.ellipse(42.0, 11.2, 1.7, 1.4, brk[4])
    c.px(41, 10, brk[6])  # pot shoulder gleam
    c.px(42, 9, brk[5])   # lid knob
    c.px(40, 11, brk[5])  # spout

    # 3) 6 Individual Blue-and-White Porcelain Rice Bowls + Chopsticks (3 rear seats, 3 front seats)
    def draw_place_setting(cx_b: int, cy_b: int, is_top_row: bool) -> None:
        # Porcelain bowl shadow
        c.hline(cx_b - 1, cx_b + 2, cy_b + 2, flw[1])
        # Blue-glazed bowl rim & belly
        c.rect(cx_b - 1, cy_b, cx_b + 2, cy_b + 1, blu[2])
        c.px(cx_b - 1, cy_b + 1, blu[3])
        c.px(cx_b, cy_b + 1, wht[4])
        c.px(cx_b + 1, cy_b + 1, blu[3])
        # Fluffy white steamed rice mound on top
        c.hline(cx_b - 1, cx_b + 1, cy_b, wht[6])
        c.px(cx_b + 2, cy_b, crm[4])
        c.px(cx_b, cy_b - 1, wht[6])
        c.px(cx_b + 1, cy_b - 1, wht[5])
        # Pair of wooden chopsticks beside bowl
        chop_x = cx_b + 4 if is_top_row else cx_b + 4
        c.vline(chop_x, cy_b - 1, cy_b + 1, dwd[1])
        c.vline(chop_x + 1, cy_b - 1, cy_b + 1, cha[7])

    for sx in (11, 29, 48):
        draw_place_setting(sx, 8, True)
    for sx in (11, 29, 48):
        draw_place_setting(sx, 14, False)

    # --- Front Communal 3-Person Wooden Bench (x=7..56, y=21..30) ---
    # Trestle legs (left x=10..12, mid x=30..33, right x=51..53, y=25..30)
    for lx in (10, 30, 51):
        c.rect(lx, 25, lx + 2, 30, dwd[0])
        c.vline(lx + 1, 26, 29, cha[4])
    # Stretcher bar linking bench legs (y=27..28)
    c.hline(12, 51, 27, dwd[0])
    c.hline(13, 50, 28, wod[3])

    # Bench top seat plank (x=7..56, y=21..25)
    c.rect(7, 21, 56, 25, dwd[0])
    c.hline(8, 55, 22, cha[7])  # top-left lit bevel
    c.hline(8, 55, 23, cha[5])  # 3/4 seat surface
    c.hline(8, 55, 24, cha[3])  # front edge of bench plank
    for tx in (11, 31, 52):
        c.px(tx, 23, flw[2])  # mortise tenon pegs

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-drm-cauld — 48x48px (3x3, Class A)
# 부엌 대형 무쇠 가마솥·아궁이 화덕 — Masonry brick kitchen hearth with huge
# steaming cast-iron cauldron and ladle.
# ---------------------------------------------------------------------------
def make_drm_cauld() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    ibu = R["ibushi"]
    brk = R["brick"]
    aka = R["aka"]
    org = R["orange"]
    red = R["red"]
    cha = R["cha"]
    dwd = R["darkwood"]
    wht = R["white"]
    crm = R["cream"]

    # Ground contact shadow + front stone hearth ash apron
    c.rect(4, 43, 43, 46, kur[0])
    c.px(4, 46, None)
    c.px(43, 46, None)
    # Stone hearth threshold slab in front of firebox (x=12..35, y=42..45)
    c.rect(12, 42, 35, 45, kur[1])
    c.rect(13, 42, 34, 44, stn[3])
    c.hline(13, 34, 42, stn[4])
    # Warm firelight reflection on stone slab
    c.hline(19, 28, 42, aka[6])
    c.hline(20, 27, 43, aka[5])

    # --- Rear Masonry Chimney Flue Stack (back-left x=5..15, y=4..19) ---
    c.rect(5, 4, 15, 19, kur[1])
    # 3/4 Chimney cap & dark flue opening (y=4..8)
    c.rect(6, 5, 14, 7, stn[5])
    c.hline(6, 13, 5, stn[6])
    c.rect(8, 6, 12, 6, kur[0])  # flue hole
    # Brick/stone chimney shaft (y=8..18)
    for y in range(8, 19):
        for x in range(6, 15):
            if y % 3 == 0:
                col = stn[2]  # mortar line
            else:
                off = 2 if (y // 3) % 2 == 1 else 0
                if (x + off) % 4 == 0:
                    col = stn[2]
                else:
                    col = stn[4] if x < 11 else stn[3]
            c.px(x, y, col)

    # --- Main Masonry Brick & Granite Kitchen Hearth (x=3..44, y=17..43) ---
    c.rect(3, 19, 44, 42, kur[1])
    c.rect(5, 17, 42, 20, kur[1])
    c.px(3, 19, None)
    c.px(44, 19, None)

    # 3/4 Stove Top Masonry Deck (x=4..43, y=18..29)
    for y in range(18, 30):
        x0 = 6 if y == 18 else 4
        x1 = 41 if y == 18 else 43
        for x in range(x0, x1 + 1):
            # Mortared grey granite stove deck slabs with warm brick border
            if y == 18:
                col = stn[5] if x < 30 else stn[4]
            elif y == 29:
                col = stn[5] if x < 28 else stn[4]  # front stone coping lip
            elif x <= 6 or x >= 41:
                col = brk[5] if x <= 6 else brk[3]
            else:
                if x % 8 == 0 or y == 23:
                    col = stn[2]
                else:
                    col = stn[4] if (x + y) < 46 else stn[3]
            c.px(x, y, col)
    # Front stone coping overhang lip (y=29..30)
    c.hline(4, 43, 30, kur[1])

    # Front Vertical Brick Masonry Wall (x=4..43, y=31..41)
    for y in range(31, 42):
        row_idx = (y - 31) // 3
        is_mortar = ((y - 31) % 3 == 2)
        for x in range(4, 44):
            if x in (4, 43):
                c.px(x, y, kur[1])
                continue
            if is_mortar:
                col = ibu[2]
            else:
                brick_off = 3 if row_idx % 2 == 1 else 0
                if (x + brick_off) % 6 == 0:
                    col = ibu[2]
                else:
                    # Rich kiln-fired terracotta & soot-aged masonry bricks
                    b_hash = ((x + brick_off) // 6 + row_idx * 3) % 4
                    if x < 14:
                        col = brk[5] if b_hash != 0 else aka[5]
                    elif x > 34:
                        col = brk[3] if b_hash != 1 else brk[2]
                    else:
                        col = brk[4] if b_hash % 2 == 0 else aka[4]
            # Soot darkening just above firebox arch
            if 16 <= x <= 31 and 31 <= y <= 33:
                col = kur[2] if not is_mortar else kur[1]
            c.px(x, y, col)

    # --- Arched Stoking Firebox (아궁이 불구멍, x=15..32, y=32..42) ---
    # Granite arch voussoirs around firebox opening
    for y in range(33, 42):
        for x in range(15, 33):
            dx = (x - 23.5) / 8.5
            dy = (y - 39.0) / 7.0
            if y >= 37 or (dx * dx + dy * dy <= 1.05):
                if x in (15, 16, 31, 32) or (dx * dx + dy * dy >= 0.62 and y < 38):
                    # Stone arch ring
                    c.px(x, y, stn[4] if x < 24 else stn[2])
                else:
                    # Deep dark firebox interior
                    c.px(x, y, kur[0])
    # Keystone at top of arch
    c.rect(23, 32, 24, 34, stn[4])

    # Glowing Hearth Fire, Embers & Split Firewood inside Firebox (x=18..29, y=35..41)
    c.hline(18, 29, 41, red[1])
    c.hline(19, 28, 40, red[3])
    # Split pine firewood logs sticking into the flames
    c.line(18, 41, 23, 39, cha[4])
    c.px(18, 41, cha[6])  # cut log end
    c.line(29, 41, 24, 39, cha[3])
    c.px(29, 41, cha[5])
    # Flickering orange/gold flame tongues
    c.ellipse(23.5, 38.5, 4.2, 2.2, org[3])
    c.ellipse(23.5, 38.5, 2.8, 1.6, org[4])
    c.rect(22, 38, 25, 39, org[5])
    c.px(23, 36, org[4])
    c.px(21, 37, org[4])
    c.px(25, 37, org[4])
    c.px(23, 39, wht[6])  # white-hot ember core

    # --- Huge Cast-Iron Cauldron (대형 무쇠 가마솥, cx=25.5, cy=20.5) ---
    # Sunk deep into stove collar with massive flanged iron lip & twin handles
    # Lower iron belly seated in stove ring (cx=25.5, cy=22.5, rx=14.8, ry=7.2)
    c.ellipse(25.5, 23.0, 15.2, 7.2, kur[0])
    for y in range(18, 30):
        for x in range(10, 41):
            dx = (x - 25.5) / 14.4
            dy = (y - 22.8) / 6.5
            if dx * dx + dy * dy <= 1.0:
                if dx < -0.45:
                    col = kur[4]
                elif dx < 0.0:
                    col = kur[3]
                elif dx < 0.45:
                    col = kur[2]
                else:
                    col = kur[1]
                c.px(x, y, col)

    # Twin forged cast-iron loop handles (솥귀) at left (x=8..11) and right (x=40..43)
    c.rect(8, 18, 11, 22, kur[0])
    c.rect(9, 19, 10, 21, kur[4])
    c.px(9, 19, stl[5])
    c.rect(40, 18, 43, 22, kur[0])
    c.rect(41, 19, 42, 21, kur[2])
    c.px(41, 19, kur[4])

    # Wide Flanged Cast-Iron Rim & Simmering Golden Broth / Rice Gruel (cx=25.5, cy=19.5)
    c.ellipse(25.5, 19.5, 15.2, 6.8, kur[0])
    for y in range(12, 27):
        for x in range(10, 41):
            dx = (x - 25.5) / 14.4
            dy = (y - 19.5) / 6.1
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.68:
                    # Wide thick cast-iron rim flange
                    if dx + dy < -0.35:
                        col = stl[5]
                    elif dx < 0.15:
                        col = kur[5]
                    elif dx < 0.55:
                        col = kur[3]
                    else:
                        col = kur[2]
                    c.px(x, y, col)
                else:
                    # Inner iron wall at top vs bubbling hot golden broth/gruel
                    if dy < -0.42:
                        col = kur[1]
                    else:
                        # Rich simmering golden soup / rice congee
                        if ((x * 5 + y * 7) % 11 == 0):
                            col = wht[5]  # simmering bubble
                        elif dx + dy < -0.1:
                            col = cha[7]
                        elif dx > 0.35:
                            col = cha[5]
                        else:
                            col = cha[6]
                    c.px(x, y, col)

    # Bubbling soup rings & chopped green scallion flecks floating in cauldron
    grn = R["green"]
    for bx, by in ((20, 19), (25, 18), (29, 20), (23, 21)):
        c.px(bx, by, crm[6])
        c.px(bx + 1, by, cha[7])
    for gx, gy in ((22, 19), (27, 19), (25, 21)):
        c.px(gx, gy, grn[4])

    # --- Long Wooden Soup Ladle (나무 국자) resting across Right Rim (x=28..43, y=13..22) ---
    # Ladle bowl partially dipped inside cauldron at (29, 20)
    c.ellipse(29.0, 20.0, 3.0, 2.0, dwd[1])
    c.ellipse(29.0, 20.0, 2.2, 1.3, cha[5])
    c.px(28, 20, cha[7])  # broth inside ladle bowl
    c.px(29, 20, crm[5])
    # Diagonal wooden ladle handle extending up-right over iron rim to (42, 13)
    c.line(31, 19, 42, 13, dwd[0])
    c.line(31, 20, 42, 14, dwd[0])
    c.line(31, 19, 41, 13, cha[6])
    c.px(42, 13, cha[7])  # hooked handle tip

    # --- Billowing White Steam Puffs rising above Simmering Cauldron (y=2..15) ---
    draw_steam_puff(c, 22, 13, 3)
    draw_steam_puff(c, 29, 12, 2)
    draw_steam_puff(c, 25, 9, 3)
    draw_steam_puff(c, 19, 7, 2)
    draw_steam_puff(c, 28, 5, 2)
    draw_steam_puff(c, 23, 3, 2)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-drm-steam — 32x48px (2x3, Class A)
# 대나무 만두 찜통 5단 적층 선반 — Tall stack of round woven bamboo dim-sum
# steamers releasing puffs of white steam.
# ---------------------------------------------------------------------------
def make_drm_steam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ert = R["earth"]
    aka = R["aka"]
    org = R["orange"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 12.0, 2.5, kur[0])

    # --- Sturdy Square Timber & Boiling-Pot Base Stand (x=4..27, y=36..45) ---
    # 4 sturdy timber stand legs + cross-rails holding a simmering iron water pot
    for lx, is_l in ((5, True), (24, False)):
        c.rect(lx, 38, lx + 2, 45, dwd[0])
        c.vline(lx + 1, 39, 44, cha[5] if is_l else cha[3])
    # Horizontal timber stand apron & glowing charcoal brazier slot beneath pot
    c.rect(5, 39, 26, 42, dwd[0])
    c.hline(7, 24, 40, wod[3])
    c.hline(12, 19, 41, org[3])  # warm brazier ember glow underneath pot
    c.hline(14, 17, 41, org[5])

    # Flared cast-iron boiling water pot collar at base of bamboo stack (y=36..39)
    c.ellipse(15.5, 38.0, 11.2, 3.2, kur[0])
    c.ellipse(15.5, 37.6, 10.4, 2.5, kur[3])
    c.hline(8, 16, 37, stl[4])
    # Small side iron handles on boiling pot
    c.rect(3, 37, 5, 39, kur[1])
    c.px(4, 38, stl[4])
    c.rect(26, 37, 28, 39, kur[1])
    c.px(27, 38, kur[4])

    # --- 5 Stacked Cylindrical Woven Bamboo Steamer Tiers (대나무 찜통 5단) ---
    # Tiers stacked from bottom (tier 0 at y=33..37) up to top (tier 4 at y=13..17)
    tier_ys = [33, 28, 23, 18, 13]
    for t_idx, ty0 in enumerate(tier_ys):
        # Bottom interlocking dark rattan ring of this tier
        c.ellipse(15.5, ty0 + 3.8, 10.2, 2.6, dwd[0])
        # Cylindrical bamboo side wall (x=5..26, y=ty0..ty0+4)
        for y in range(ty0, ty0 + 5):
            for x in range(5, 27):
                # Slight elliptical curvature at bottom edge
                dx = (x - 15.5) / 10.2
                if abs(dx) > 1.0:
                    continue
                if x in (5, 26):
                    c.px(x, y, dwd[0])
                    continue
                # Top & bottom bent-bamboo hoop bands vs recessed center stave band
                is_hoop = (y == ty0 or y == ty0 + 4)
                # Vertical rattan lashing ties at 3 positions around cylinder
                is_lash = (x in (9, 16, 22)) and not (y == ty0)
                if dx < -0.55:
                    col = cha[6] if is_hoop else cha[5]
                elif dx < -0.10:
                    col = cha[7] if is_hoop else cha[6]
                elif dx < 0.35:
                    col = cha[6] if is_hoop else cha[5]
                elif dx < 0.72:
                    col = cha[5] if is_hoop else cha[4]
                else:
                    col = cha[3] if is_hoop else cha[2]

                if is_lash:
                    # Criss-cross dark rattan binding stitch
                    col = cha[2] if (y % 2 == 0) else aka[6]
                elif not is_hoop and ((x + t_idx) % 2 == 0) and y == ty0 + 2:
                    # Subtle woven bamboo grain
                    col = ert[4] if dx < 0.2 else ert[2]

                c.px(x, y, col)

        # Crisp dark seam shadow line directly under the upper tier's rim overhang
        c.hline(6, 25, ty0, dwd[1])
        c.hline(8, 19, ty0 + 1, cha[7])  # top-left lit bamboo hoop highlight

    # Tiny escaping steam wisps puffing from mid-tier joints (left & right)
    draw_steam_puff(c, 4, 26, 1)
    draw_steam_puff(c, 27, 21, 1)

    # --- Domed Woven Bamboo Steamer Lid crowning Tier 5 (y=9..15) ---
    # 3/4 elliptical lid rim (cx=15.5, cy=13.0, rx=10.3, ry=3.6)
    c.ellipse(15.5, 13.0, 10.4, 3.7, dwd[0])
    for y in range(9, 17):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.5
            dy = (y - 12.8) / 3.1
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.72:
                    # Outer bent-bamboo lid hoop
                    col = cha[7] if (dx + dy < -0.2) else (cha[5] if dx < 0.4 else cha[3])
                else:
                    # Woven herringbone bamboo dome pattern!
                    weave = (x + y) % 3
                    if dx + dy < -0.25:
                        col = cha[7] if weave != 0 else ert[5]
                    elif dx > 0.35:
                        col = cha[4] if weave != 0 else ert[2]
                    else:
                        col = cha[6] if weave == 1 else (ert[4] if weave == 2 else cha[5])
                c.px(x, y, col)

    # Braided bamboo bridge handle at crown of lid (x=13..18, y=9..11)
    c.rect(13, 10, 18, 11, dwd[1])
    c.hline(13, 18, 9, dwd[0])
    c.hline(14, 17, 10, cha[7])
    c.px(13, 11, cha[5])
    c.px(18, 11, cha[4])

    # --- Billowing White Steam Puffs rising from Top Steamer Lid (y=1..10) ---
    draw_steam_puff(c, 11, 9, 2)
    draw_steam_puff(c, 20, 8, 2)
    draw_steam_puff(c, 15, 6, 3)
    draw_steam_puff(c, 12, 3, 2)
    draw_steam_puff(c, 19, 3, 2)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-drm-rack — 48x32px (3x2, Class A)
# 부엌 식칼·국자·도마 벽면 조리대 — Heavy butcher-block wooden prep counter
# with cleaver, scallions, and ceramic jars.
# ---------------------------------------------------------------------------
def make_drm_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    lwn = R["lawn"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow
    c.rect(3, 28, 44, 30, kur[0])
    c.px(3, 30, None)
    c.px(44, 30, None)

    # --- Raised Back Utensil Hanging Rack (벽면 걸이대, x=4..43, y=1..10) ---
    for px0, is_l in ((4, True), (41, False)):
        c.rect(px0, 1, px0 + 2, 10, dwd[0])
        c.vline(px0 + 1, 2, 9, cha[6] if is_l else cha[4])
        c.px(px0 + 1, 1, cha[7])
    # Horizontal timber peg-rail at y=2..4
    c.rect(4, 2, 43, 4, dwd[0])
    c.hline(5, 42, 3, cha[6])

    # Hanging Kitchen Utensils on Back Rail:
    # 1) Hanging small steel paring/boning knife (x=9..11, y=3..8)
    c.px(10, 3, org[4])  # brass peg
    c.vline(10, 4, 5, wod[3])
    c.rect(9, 6, 11, 8, stl[5])
    c.px(9, 6, stl[6])
    c.px(11, 8, stl[3])
    # 2) Hanging forged iron soup ladle (국자, x=16..18, y=3..9)
    c.px(17, 3, org[4])
    c.vline(17, 4, 7, kur[3])
    c.rect(16, 7, 18, 9, kur[2])
    c.px(16, 8, stl[5])
    c.px(17, 8, stl[4])
    # 3) Hanging round perforated bamboo/steel skimmer (건지기 체, x=22..25, y=3..9)
    c.px(23, 3, org[4])
    c.vline(23, 4, 6, cha[5])
    c.ellipse(23.5, 7.8, 2.0, 1.6, stl[3])
    c.px(23, 7, stl[6])
    c.px(24, 8, kur[2])
    # 4) Hanging string of dried red chili peppers (말린 홍고추 꾸러미, x=29..31, y=3..9)
    c.px(30, 3, cha[6])
    for py in range(4, 9):
        c.px(29 + (py % 2), py, red[3])
        c.px(30 - (py % 2), py, red[4])
    c.px(30, 4, grn[3])

    # --- Heavy Butcher-Block Prep Counter Base & Lower Shelf (x=2..45, y=9..29) ---
    # Four thick square timber legs (front-left x=3..6, mid-post x=23..25, front-right x=41..44)
    for lx, lw in ((3, 3), (23, 2), (41, 3)):
        c.rect(lx, 19, lx + lw, 29, dwd[0])
        c.vline(lx + 1, 20, 28, cha[5])
        if lw == 3:
            c.vline(lx + 2, 20, 28, cha[3])

    # Recessed dark back shadow & lower slatted storage shelf (x=6..41, y=20..27)
    c.rect(6, 20, 41, 24, dwd[1])
    c.rect(6, 25, 41, 27, dwd[0])
    c.hline(7, 40, 25, flw[3])
    c.hline(7, 40, 26, flw[2])

    # Items stored neatly on lower shelf:
    # Left compartment (x=8..21): Stack of white porcelain bowls & woven basket
    c.rect(9, 21, 14, 24, blu[2])
    c.hline(9, 14, 21, wht[6])
    c.hline(9, 14, 23, wht[5])
    c.rect(16, 21, 21, 24, cha[3])
    c.hline(16, 21, 21, cha[6])
    c.hline(17, 20, 22, cha[5])
    # Right compartment (x=27..39): Folded white kitchen cloths & stoneware pot
    c.rect(28, 22, 33, 24, crm[4])
    c.hline(28, 33, 22, wht[6])
    c.ellipse(36.5, 23.0, 2.5, 1.8, wod[3])
    c.px(36, 22, cha[6])

    # --- Thick Solid Elm Butcher-Block Countertop (x=2..45, y=9..19) ---
    c.rect(2, 9, 45, 19, dwd[0])
    # 3/4 Countertop surface (y=10..16)
    for y in range(10, 17):
        for x in range(3, 45):
            col = cha[6] if (x < 30 and y < 14) else cha[5]
            if x >= 38:
                col = cha[4]
            if y in (12, 15):
                col = flw[3] if (x % 5 == 0) else col
            if y == 10:
                col = cha[7] if x < 34 else cha[6]
            c.px(x, y, col)
    # Thick 2px front butcher-block edge (y=17..18) with end-grain block pattern
    for x in range(3, 45):
        c.px(x, 17, cha[5] if (x // 3) % 2 == 0 else cha[4])
        c.px(x, 18, cha[3] if (x // 3) % 2 == 0 else flw[1])

    # --- Countertop Props: Chopping Board + Cleaver, Scallions, Ceramic Jars ---
    # 1) Thick Raised Wooden Chopping Board (도마, x=6..21, y=11..16)
    c.rect(6, 11, 21, 16, dwd[1])
    c.rect(7, 11, 20, 14, ced[6])
    c.hline(7, 19, 11, cha[7])
    c.hline(7, 20, 15, cha[4])  # board front thickness

    # Wide Chinese Steel Kitchen Cleaver (중식도 식칼) resting across board (x=9..19, y=11..14)
    # Wooden handle at left (x=8..11, y=13)
    c.rect(8, 12, 11, 13, dwd[0])
    c.hline(8, 10, 12, wod[5])
    c.px(11, 12, org[4])  # brass bolster collar
    # Wide rectangular gleaming steel blade (x=12..18, y=11..14)
    c.rect(12, 11, 18, 14, stl[1])
    c.rect(12, 11, 17, 13, stl[5])
    c.hline(12, 17, 11, stl[4])  # spine
    c.hline(12, 17, 13, wht[6])  # razor-sharp gleaming bevel edge!
    c.px(16, 12, kur[2])         # hanging hole near blade tip

    # 2) Fresh Whole & Chopped Green Scallions (대파, x=22..31, y=11..15)
    # White scallion root stems at left (x=22..25) -> bright emerald green tops at right (x=26..31)
    c.hline(22, 25, 12, wht[6])
    c.hline(22, 25, 13, crm[4])
    c.hline(23, 26, 14, wht[5])
    # Green stalks fanning right
    c.line(25, 12, 30, 11, grn[4])
    c.line(25, 13, 31, 13, grn[5])
    c.line(26, 14, 30, 15, lwn[4])
    c.px(28, 12, grn[3])
    # Tiny chopped green scallion rings on right edge of chopping board (x=19..20, y=12..13)
    c.px(19, 12, grn[4])
    c.px(20, 13, grn[5])
    c.px(19, 14, grn[3])

    # 3) Two Glazed Ceramic Spice / Sauce Jars on Right Counter (x=33..43, y=7..15)
    # Tall brown-glazed soy/oil jar with red cloth lid cover (x=33..38, y=7..15)
    c.ellipse(35.5, 11.8, 3.0, 3.4, dwd[0])
    c.ellipse(35.5, 11.8, 2.2, 2.6, wod[3])
    c.px(34, 10, cha[6])  # ceramic glaze specular glint
    c.px(34, 11, cha[5])
    # Red cloth tied over jar mouth (y=7..9)
    c.rect(34, 7, 37, 9, red[1])
    c.hline(34, 36, 7, red[4])
    c.hline(34, 37, 8, red[3])
    c.hline(34, 37, 9, cha[6])  # twine tie

    # Squat blue-and-white porcelain salt jar in front-right (x=38..43, y=10..15)
    c.ellipse(40.5, 13.0, 2.8, 2.4, nav[0])
    c.ellipse(40.5, 13.0, 2.0, 1.7, wht[5])
    c.px(39, 12, wht[6])
    c.hline(39, 41, 13, blu[4])  # cobalt floral band
    c.hline(39, 42, 10, nav[1])
    c.hline(40, 41, 10, wht[6])  # porcelain lid knob

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-drm-tub — 48x32px (3x2, Class A)
# 편백나무 대형 원형 목욕통·바가지 — Deep slatted cedar soaking tub bound in
# brass hoops with steaming hot water.
# ---------------------------------------------------------------------------
def make_drm_tub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadow & damp floor ring around large cedar tub + step stool
    c.ellipse(21.5, 25.0, 19.0, 5.8, kur[0])
    c.rect(35, 28, 45, 30, kur[0])

    # --- Deep Slatted Hinoki/Cedar Tub Barrel Body (cx=21.5, rx_top=18.2, rx_bot=16.8) ---
    cx = 21.5
    # Draw barrel body from y=13 down to y=29 with elliptical bottom curve
    for y in range(13, 30):
        t = (y - 13) / 16.0
        rx_y = 18.2 - 1.4 * t
        # Bottom ellipse curvature of tub at y_bot_center = 24.2, ry_bot = 5.2
        for x in range(2, 41):
            dx = (x - cx) / rx_y
            if abs(dx) > 1.0:
                continue
            # Check bottom elliptical cutoff below y=23
            yb_edge = 24.0 + 5.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y > yb_edge + 0.5:
                continue

            # Outer outline at left, right, and bottom edge
            if abs(dx) >= 0.93 or y >= yb_edge - 0.5:
                c.px(x, y, dwd[0])
                continue

            # Determine curved horizontal brass hoop rows following 3/4 ellipse!
            hoop1_y = 16.8 + 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
            hoop2_y = 21.6 + 3.4 * math.sqrt(max(0.0, 1.0 - dx * dx))
            on_hoop = (abs(y - hoop1_y) <= 0.65) or (abs(y - hoop2_y) <= 0.65)

            if on_hoop:
                # Burnished brass barrel hoop with top-left specular gleam & rivets
                if dx < -0.45:
                    col = org[5]
                elif dx < 0.05:
                    col = cha[7] if (int(x) % 6 == 0) else org[4]
                elif dx < 0.55:
                    col = org[3]
                else:
                    col = org[2]
            else:
                # Vertical cedar staves (편백나무 널빤지) every ~3px around cylinder
                angle_slot = int(round((dx + 1.0) * 7.5))
                prev_slot = int(round((((x - 1 - cx) / rx_y) + 1.0) * 7.5))
                is_stave_seam = (angle_slot != prev_slot)
                if is_stave_seam:
                    col = flw[1] if dx < 0.2 else dwd[2]
                else:
                    if dx < -0.50:
                        col = cha[7] if (angle_slot % 2 == 0) else ced[6]
                    elif dx < -0.05:
                        col = cha[6] if (angle_slot % 2 == 0) else ced[5]
                    elif dx < 0.45:
                        col = cha[5] if (angle_slot % 2 == 0) else ced[4]
                    else:
                        col = flw[2] if (angle_slot % 2 == 0) else ced[2]
            c.px(x, y, col)

    # --- 3/4 Elliptical Cedar Rim & Steaming Hot Turquoise Bath Water (cy=13.2) ---
    cy_rim = 13.2
    rx_rim = 18.2
    ry_rim = 6.2
    for y in range(6, 21):
        for x in range(3, 41):
            dx = (x - cx) / rx_rim
            dy = (y - cy_rim) / ry_rim
            r2 = dx * dx + dy * dy
            if r2 <= 1.04:
                if r2 >= 0.92:
                    c.px(x, y, dwd[0])
                elif r2 >= 0.72:
                    # Thick aromatic cedar tub rim plank
                    if dx + dy < -0.35:
                        col = cha[7]
                    elif dx < 0.25:
                        col = ced[6] if (x + y) % 3 != 0 else cha[6]
                    else:
                        col = cha[5]
                    c.px(x, y, col)
                else:
                    # Inner back cedar stave wall visible above water level (water sits 2px below rim)
                    dx_w = (x - cx) / (rx_rim * 0.84)
                    dy_w = (y - (cy_rim + 1.4)) / (ry_rim * 0.76)
                    if dx_w * dx_w + dy_w * dy_w > 1.0 and dy < 0.0:
                        is_seam = (x % 3 == 0)
                        col = flw[2] if is_seam else (cha[4] if dx < 0 else flw[2])
                    else:
                        # Clear steaming hot bath water (glass + teal)
                        if dx_w * dx_w + dy_w * dy_w < 0.22:
                            col = gls[5]
                        elif dx + dy < -0.15:
                            col = tel[4]
                        elif dx > 0.35:
                            col = gls[3]
                        else:
                            col = gls[4]
                    c.px(x, y, col)

    # Gentle hot water concentric ripples
    c.hline(12, 18, 13, gls[6])
    c.px(14, 13, wht[6])
    c.hline(19, 24, 15, gls[6])
    c.hline(15, 19, 16, tel[5])

    # Folded white cotton bath towel draped neatly over front-left tub rim (x=6..11, y=12..18)
    c.rect(6, 12, 11, 18, R["navy"][1])
    c.rect(7, 12, 10, 17, wht[5])
    c.hline(7, 10, 12, wht[6])
    c.vline(7, 12, 17, wht[6])
    c.hline(7, 10, 16, R["blue"][4])  # blue towel stripe

    # --- Floating / Rim-Resting Round Cedar Water Scoop (나무 바가지, x=26..34, y=11..15) ---
    # Round wooden scoop bowl floating on right side of bath water
    c.ellipse(29.0, 13.5, 3.2, 2.1, dwd[1])
    c.ellipse(29.0, 13.3, 2.4, 1.5, cha[6])
    # Water scooped inside wooden bowl
    c.ellipse(29.0, 13.5, 1.5, 0.9, gls[5])
    c.px(28, 13, wht[6])
    # Short cedar scoop handle extending right over tub rim
    c.hline(32, 35, 13, dwd[0])
    c.hline(32, 35, 14, cha[7])
    c.hline(32, 35, 15, dwd[0])

    # --- Low Slatted Cedar Footstep Block in Front-Right (발디딤대, x=35..45, y=22..29) ---
    c.rect(35, 22, 45, 29, dwd[0])
    # 3/4 top slats of step stool (y=23..25)
    c.rect(36, 23, 44, 25, cha[6])
    c.hline(36, 43, 23, cha[7])
    c.hline(36, 44, 24, flw[3])  # slat gap
    # Front face & short sturdy feet (y=26..28)
    c.hline(36, 44, 26, cha[4])
    c.rect(36, 27, 37, 28, cha[4])
    c.rect(43, 27, 44, 28, cha[3])
    c.rect(38, 27, 42, 29, kur[0])  # hollow arch under stool

    # --- Rising Bath Steam Wisps above Hot Water (y=1..9) ---
    draw_steam_puff(c, 16, 8, 2)
    draw_steam_puff(c, 24, 7, 2)
    draw_steam_puff(c, 20, 4, 2)
    draw_steam_puff(c, 28, 4, 1)

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-drm-rice — 48x32px (3x2, Class A)
# 쌀가마니·장독·간장 항아리 창고 — Plump tied burlap rice sacks stacked beside
# glazed brown earthenware sauce jars.
# ---------------------------------------------------------------------------
def make_drm_rice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ert = R["earth"]
    sol = R["soil"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    kur = R["kuro"]

    # Ground contact shadows under wooden pallet & earthenware jars
    c.rect(2, 27, 45, 30, kur[0])
    c.px(2, 30, None)
    c.px(45, 30, None)

    # --- Low Slatted Timber Storage Pallet under Rice Sacks (목재 깔판, x=2..28, y=24..29) ---
    c.rect(2, 24, 28, 29, dwd[0])
    c.hline(3, 27, 25, flw[4])
    c.hline(3, 27, 26, flw[2])
    # Pallet skid blocks & dark air gaps underneath (y=27..28)
    for sx in (3, 14, 25):
        c.rect(sx, 27, sx + 2, 28, wod[3])
    c.rect(6, 27, 13, 28, kur[0])
    c.rect(17, 27, 24, 28, kur[0])

    def draw_burlap_pillow_sack(cx_s: float, cy_s: float, rx_s: float, ry_s: float) -> None:
        """Draw a plump horizontal woven straw/burlap rice sack tied with straw ropes."""
        c.ellipse(cx_s, cy_s, rx_s + 0.8, ry_s + 0.8, dwd[0])
        x0 = int(cx_s - rx_s)
        x1 = int(cx_s + rx_s)
        y0 = int(cy_s - ry_s)
        y1 = int(cy_s + ry_s)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx_s) / rx_s
                dy = (y - cy_s) / ry_s
                if dx * dx + dy * dy <= 1.0:
                    # Woven straw/burlap cross-hatch texture
                    weave = (x + y) % 2
                    if dy < -0.35 or (dx + dy < -0.25):
                        col = cha[7] if weave == 0 else ert[5]
                    elif dy > 0.45 or dx > 0.55:
                        col = ert[1] if weave == 0 else sol[2]
                    else:
                        col = cha[6] if weave == 0 else ert[3]
                    c.px(x, y, col)
        # Double vertical straw rope bindings cinching the plump rice sack
        for rx_off in (-int(rx_s * 0.45), int(rx_s * 0.45)):
            bx = int(round(cx_s)) + rx_off
            for by in range(y0, y1 + 1):
                if c.get_alpha(bx, by) == 255:
                    c.px(bx, by, sol[1] if by > cy_s else cha[4])
                    if by == int(cy_s):
                        c.px(bx, by, cha[7])  # rope knot highlight
        # Flared tied sack corner ears at left & right ends
        c.px(x0, int(cy_s) - 1, cha[6])
        c.px(x0, int(cy_s) + 1, ert[3])
        c.px(x1, int(cy_s) - 1, ert[4])
        c.px(x1, int(cy_s) + 1, sol[2])

    # --- Stack of Plump Woven Burlap Rice Sacks (쌀가마니, Left Cluster x=3..27, y=4..25) ---
    # 1) Bottom-left plump sack
    draw_burlap_pillow_sack(9.5, 21.0, 6.2, 4.0)
    # 2) Bottom-right plump sack resting beside/slightly forward
    draw_burlap_pillow_sack(20.5, 21.5, 6.2, 4.0)
    # 3) Middle horizontal sack bridging the lower pair
    draw_burlap_pillow_sack(14.5, 15.5, 6.8, 3.8)

    # 4) Upright Plump Cinched-Neck Burlap Rice Sack resting on top-left (x=5..16, y=3..16)
    # Plump pear-shaped sack belly (cx=10.5, cy=11.5, rx=5.2, ry=4.6)
    c.ellipse(10.5, 11.5, 5.6, 4.8, dwd[0])
    for y in range(7, 17):
        for x in range(5, 17):
            dx = (x - 10.5) / 4.8
            dy = (y - 11.5) / 4.1
            if dx * dx + dy * dy <= 1.0:
                weave = (x + y) % 2
                if dx + dy < -0.25:
                    col = cha[7] if weave == 0 else ert[5]
                elif dx > 0.4 or dy > 0.45:
                    col = ert[2] if weave == 0 else sol[2]
                else:
                    col = cha[6] if weave == 0 else ert[4]
                c.px(x, y, col)
    # Cinched rope neck (y=6..7) & flared burlap ruffle top (y=3..5) showing white rice grains!
    c.rect(8, 3, 13, 6, dwd[0])
    c.hline(9, 12, 4, wht[6])  # gleaming white rice mound peeking inside open sack mouth!
    c.px(11, 5, crm[4])
    c.px(8, 4, cha[7])
    c.px(13, 4, ert[4])
    # Red/hemp cord tied tightly around neck (y=6)
    c.hline(8, 13, 6, red[2])
    c.hline(9, 11, 6, red[4])
    # Traditional white tally tag ("米") pinned to upright sack belly (x=10..12, y=10..13)
    c.rect(10, 10, 12, 13, wht[5])
    c.px(11, 11, ink[1])
    c.px(11, 12, ink[1])

    # --- Right Cluster: Glazed Dark-Brown Earthenware Onggi Sauce Jars (장독·간장 항아리) ---
    # 1) Large Bulbous Glazed Soy-Sauce Onggi Jar (대형 장독, cx=35.0, y=5..28)
    # Jar body from y=9..27
    for y in range(9, 28):
        t = (y - 9) / 18.0
        # Classic Korean/Chinese onggi profile: narrow neck -> wide upper shoulder -> tapered foot
        profile = math.sin(min(1.0, t * 1.15) * math.pi * 0.85)
        rx_j = 4.6 + 3.4 * profile
        for x in range(27, 44):
            dx = (x - 35.0) / rx_j
            if abs(dx) > 1.0:
                continue
            if abs(dx) >= 0.88 or y == 27:
                c.px(x, y, dwd[0])
                continue
            # Glossy dark-chestnut earthenware ceramic shading
            if -0.62 <= dx <= -0.28 and 11 <= y <= 16:
                col = cha[7] if (dx > -0.5 and y <= 13) else cha[5]  # glossy glaze reflection!
            elif dx < -0.35:
                col = wod[4]
            elif dx < 0.15:
                col = cha[3] if y < 18 else dwd[3]
            elif dx < 0.55:
                col = dwd[2]
            else:
                col = dwd[1]
            c.px(x, y, col)
    # Bright pinpoint ceramic glaze highlight on upper-left shoulder
    c.px(31, 12, wht[6])
    c.px(31, 13, cha[7])
    c.px(32, 12, cha[7])

    # Overhanging Glazed Onggi Lid (장독 뚜껑, cx=35.0, y=5..9)
    c.ellipse(35.0, 8.0, 6.2, 2.2, dwd[0])
    c.ellipse(35.0, 7.6, 5.4, 1.6, wod[4])
    c.hline(31, 36, 7, cha[6])
    # Lid knob at crown (x=34..36, y=5..6)
    c.rect(34, 5, 36, 6, dwd[0])
    c.hline(34, 35, 6, cha[7])

    # Traditional Diamond Crimson Paper Seal ("醬" / red talisman label) on Jar Belly (x=33..37, y=15..19)
    for dy_s in range(-2, 3):
        span = 2 - abs(dy_s)
        for dx_s in range(-span, span + 1):
            c.px(35 + dx_s, 17 + dy_s, red[3] if dx_s <= 0 else red[2])
    c.px(34, 17, red[4])
    c.px(35, 17, ink[0])  # brush-ink character stroke in center

    # 2) Smaller Squat Glazed Paste Jar nestled in Front-Right (소형 된장 항아리, cx=41.0, y=17..29)
    c.ellipse(41.0, 23.5, 4.6, 5.2, dwd[0])
    for y in range(19, 29):
        for x in range(37, 46):
            dx = (x - 41.0) / 3.9
            dy = (y - 23.5) / 4.4
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.35:
                    col = cha[6]
                elif dx < 0.15:
                    col = cha[4]
                elif dx < 0.55:
                    col = dwd[3]
                else:
                    col = dwd[1]
                c.px(x, y, col)
    c.px(39, 21, wht[5])  # ceramic specular highlight
    # Squat jar lid & braided straw fermentation rope (금줄, y=17..20)
    c.ellipse(41.0, 18.5, 3.6, 1.5, dwd[0])
    c.hline(39, 42, 18, cha[6])
    c.hline(38, 43, 20, cha[7])  # straw cord around neck
    c.px(40, 21, wht[5])         # tiny white paper charm tucked into cord
    c.px(42, 21, red[4])         # tiny dried red chili tucked into cord

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-drm-mat — 32x16px (2x1, Class C, decal)
# 숙소 현관 대나무 발판·짚신(바닥) — Walkable woven entry reed mat with a tidy
# pair of cloth martial shoes beside it.
# ---------------------------------------------------------------------------
def make_drm_mat() -> Canvas:
    c = Canvas(2, 1)  # 32x16 (Class C flat walkable floor decal — no drop shadow blob!)
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    ert = R["earth"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    wht = R["white"]
    crm = R["cream"]

    # --- 1) Walkable Woven Bamboo / Reed Entry Mat (x=1..21, y=2..13) ---
    # Crisp dark indigo cloth hem border (non-black #0e1030 navy[0])
    c.rect(1, 2, 21, 13, nav[0])
    # Indigo fabric binding tape frame (x=2..20, y=3..12 outer 1px band)
    c.hline(2, 20, 3, blu[3])
    c.hline(2, 20, 12, nav[2])
    c.vline(2, 3, 12, blu[3])
    c.vline(20, 3, 12, nav[2])
    # Corner miter stitch accents
    c.px(2, 3, blu[4])
    c.px(20, 3, nav[4])
    c.px(2, 12, nav[4])
    c.px(20, 12, nav[1])

    # Inner Golden Woven Bamboo & Reed Slats (x=3..19, y=4..11)
    for y in range(4, 12):
        for x in range(3, 20):
            # Vertical dark indigo warp threads at x=7, 11, 15 binding the bamboo slats
            if x in (7, 11, 15):
                col = nav[2] if (y % 2 == 0) else cha[5]
            else:
                # Alternating warm bamboo reed slats with top-left warm sheen
                slat_band = (x + (y % 2) * 2) % 4
                if y == 4:
                    col = cha[7] if slat_band < 2 else ert[5]
                elif y == 11:
                    col = cha[4] if slat_band < 2 else ert[2]
                else:
                    if slat_band == 0:
                        col = cha[7]
                    elif slat_band == 1:
                        col = cha[6]
                    elif slat_band == 2:
                        col = ert[4]
                    else:
                        col = cha[5]
            c.px(x, y, col)

    # --- 2) Tidy Pair of Traditional Cloth Martial Shoes (무림 포혜 한 켤레, x=23..30, y=4..13) ---
    # Left shoe at x=23..26, Right shoe at x=27..30, pointing north toward the room
    for sx in (23, 27):
        # Rounded toe cap (y=4..7) & heel (y=11..13)
        c.rect(sx, 5, sx + 3, 12, kur[0])
        c.hline(sx + 1, sx + 2, 4, kur[0])
        c.hline(sx + 1, sx + 2, 13, kur[0])

        # Crisp white layered-cotton shoe sole rim peeking around toe & outer edge (천신 흰 밑창 테)
        c.hline(sx + 1, sx + 2, 4, crm[5])
        c.px(sx, 5, wht[5])
        c.px(sx + 3, 5, crm[3])
        c.hline(sx + 1, sx + 2, 13, crm[3])

        # Dark indigo/black cloth upper vamp (y=5..7) with central raised toe ridge!
        c.hline(sx + 1, sx + 2, 5, nav[2])
        c.hline(sx + 1, sx + 2, 6, nav[3])
        c.px(sx + 1, 5, blu[3])  # central stitched toe seam highlight
        c.px(sx + 1, 6, blu[3])
        c.hline(sx + 1, sx + 2, 7, nav[1])

        # Warm woven straw / cream cotton insole foot opening (y=8..11)
        c.rect(sx + 1, 8, sx + 2, 11, cha[6])
        c.px(sx + 1, 8, ert[3])   # shadow under vamp arch
        c.px(sx + 2, 8, ert[2])
        c.px(sx + 1, 10, cha[7])  # bright insole heel pad
        c.px(sx + 2, 11, cha[5])

        # Cloth heel counter at back (y=12)
        c.hline(sx + 1, sx + 2, 12, nav[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-drm-bed", 2, 3, "Class A", make_drm_bed),
    ("mu-w01-drm-chest", 2, 2, "Class A", make_drm_chest),
    ("mu-w01-drm-wash", 2, 2, "Class A", make_drm_wash),
    ("mu-w01-drm-tbl", 4, 2, "Class A", make_drm_tbl),
    ("mu-w01-drm-cauld", 3, 3, "Class A", make_drm_cauld),
    ("mu-w01-drm-steam", 2, 3, "Class A", make_drm_steam),
    ("mu-w01-drm-rack", 3, 2, "Class A", make_drm_rack),
    ("mu-w01-drm-tub", 3, 2, "Class A", make_drm_tub),
    ("mu-w01-drm-rice", 3, 2, "Class A", make_drm_rice),
    ("mu-w01-drm-mat", 2, 1, "Class C (decal)", make_drm_mat),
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
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b06 Dorms, Dining Hall, Kitchen & Bath (4x QA + 1x | murim-wuxia.json)",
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
