#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se01_b01.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b01
Title: 천수각 다이묘 알현실·금박 병풍·어좌 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
# 1. se-w01-cas-thrn (3x3 = 48x48, Class A)
# 다이묘 단상·비단 좌석·팔걸이(쿄소쿠)
# Elevated dark-lacquered tatami dais with crimson silk cushion and curved armrest.
# ---------------------------------------------------------------------------
def make_cas_thrn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    mid = R["midori"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath elevated jodan-no-ma dais
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # --- 1) Elevated Glossy Black-Lacquer Agedatami Dais Frame (x=2..45, y=9..44) ---
    c.rect(2, 9, 45, 44, kur[0])
    c.px(2, 9, None)
    c.px(45, 9, None)
    c.px(2, 44, None)
    c.px(45, 44, None)

    # Top-left lit black urushi perimeter rail (3/4 top bevel)
    c.hline(3, 44, 9, kur[2])
    c.hline(3, 42, 10, kur[4])
    c.vline(3, 10, 35, kur[4])
    c.vline(44, 10, 35, kur[2])

    # Engraved golden kanagu corner fittings at rear & front dais corners
    for gx0, gy0 in ((3, 10), (42, 10), (3, 35), (42, 35)):
        c.rect(gx0, gy0, gx0 + 2, gy0 + 1, cha[6])
        c.px(gx0, gy0, org[5])
        c.px(gx0 + 1, gy0 + 1, cha[7])

    # --- 2) 3/4 Woven Pale-Green Agedatami Top Plane & Korai-beri Borders (x=4..43, y=11..35) ---
    # Royal indigo-and-gold korai-beri brocade borders on left (x=4..7) & right (x=40..43)
    c.rect(4, 11, 7, 35, nav[1])
    c.rect(40, 11, 43, 35, nav[1])
    for by in range(12, 35):
        m = (by - 12) % 4
        if m == 0:
            c.px(5, by, cha[7])
            c.px(6, by, org[4])
            c.px(41, by, cha[6])
            c.px(42, by, org[4])
        elif m == 1 or m == 3:
            c.px(5, by, org[4])
            c.px(6, by, cha[6])
            c.px(41, by, org[3])
            c.px(42, by, cha[5])
        else:
            c.px(5, by, blu[2])
            c.px(6, by, nav[2])
            c.px(41, by, nav[2])
            c.px(42, by, blu[2])
    c.vline(7, 11, 35, nav[0])
    c.vline(40, 11, 35, nav[0])

    # Woven igusa pale-green tatami surface (x=8..39, y=11..35)
    c.rect(8, 11, 39, 35, mid[6])
    for ty in range(11, 36):
        for tx in range(8, 40):
            if ty == 11:
                c.px(tx, ty, mid[7] if tx < 32 else mid[6])
            elif (ty - 11) % 3 == 1:
                c.px(tx, ty, mid[5] if (tx + ty) % 5 != 0 else mid[6])
            elif (tx + ty * 2) % 7 == 0:
                c.px(tx, ty, yel[4] if tx < 26 else mid[7])
    c.hline(8, 39, 35, mid[7])  # crisp sunlit front tatami arris

    # --- 3) Front Urushi Kamachi Sill & Carved Gilded Riser Panels (y=36..44) ---
    c.hline(3, 44, 36, kur[5])      # glossy urushi specular edge
    c.hline(3, 44, 37, kur[2])
    c.hline(6, 41, 37, cha[5])      # fine gold lacquer pinstripe
    # Central golden Tokugawa/Oda-style medallion clasp on front sill
    c.rect(22, 36, 25, 38, org[4])
    c.px(23, 36, cha[7])
    c.px(24, 37, org[5])

    # Front vertical riser face (y=38..43) with 3 recessed vermilion-lacquer & gold maki-e panels
    c.rect(3, 38, 44, 43, kur[1])
    for px0, px1 in ((5, 16), (18, 29), (31, 42)):
        c.rect(px0, 39, px1, 42, dwd[1])
        c.frame(px0, 39, px1, 42, kur[2])
        c.hline(px0 + 2, px1 - 2, 40, mapl[2])
        cx_p = (px0 + px1) // 2
        c.px(cx_p, 40, cha[7])
        c.px(cx_p - 1, 41, org[4])
        c.px(cx_p + 1, 41, cha[5])
    # Bracket feet cutouts along y=43..44 so dais stands on carved corner/center feet
    for gap_x0, gap_x1 in ((9, 19), (28, 38)):
        c.rect(gap_x0, 43, gap_x1, 44, asp[0])

    # --- 4) Plump Square Crimson Silk Shitone Cushion (x=11..30, y=15..31) ---
    # Soft ambient shadow cast onto tatami around cushion bottom-right
    c.hline(12, 31, 32, mid[4])
    c.vline(31, 17, 31, mid[4])

    # Four golden-crimson silk corner tassels resting on tatami
    for tx, ty in ((10, 15), (30, 15), (10, 30), (30, 30)):
        c.px(tx, ty, org[5])
        c.px(tx + 1, ty, cha[7])
        c.px(tx, ty + 1, red[3])

    # Plump 3/4 crimson silk brocade cushion body
    c.rect(11, 15, 30, 30, red[0])
    c.rect(12, 16, 29, 27, red[2])
    # Sunlit top-left silk sheen & subtle woven damask diamonds
    c.hline(12, 26, 16, red[4])
    c.vline(12, 16, 26, red[4])
    for cy in range(17, 27):
        for cx in range(13, 29):
            if (cx + cy) % 4 == 0:
                c.px(cx, cy, red[3])
            elif (cx - cy) % 5 == 0:
                c.px(cx, cy, mapl[2])
    # Inner gold-embroidered square brocade border & central Daimyo mon crest (cx=20..21, cy=21..22)
    c.frame(14, 18, 27, 25, cha[6])
    c.rect(19, 20, 22, 23, org[4])
    c.px(20, 20, cha[7])
    c.px(21, 21, yel[5])
    c.px(20, 22, org[5])
    c.px(21, 22, cha[7])

    # Plump rounded front cushion thickness & golden piping cord (y=28..30)
    c.hline(12, 29, 28, red[4])
    c.hline(11, 30, 29, cha[6])     # gold silk piping seam
    c.hline(12, 29, 30, red[1])

    # --- 5) Daimyo's Saihai Command Baton on Left Tatami (x=8..10, y=21..31) ---
    # Black-and-gold lacquered baton handle
    c.px(9, 21, cha[7])
    c.px(9, 22, kur[1])
    c.px(9, 23, kur[1])
    c.px(9, 24, org[5])
    # Flared white-and-gold washi paper tassel strips
    for sy, wx0, wx1 in ((25, 8, 10), (26, 8, 10), (27, 8, 10), (28, 8, 10), (29, 8, 10)):
        for sx in range(wx0, wx1 + 1):
            c.px(sx, sy, whi[6] if sx == 8 else (crm[5] if sy % 2 == 0 else cha[7]))
    c.px(8, 30, whi[5])
    c.px(10, 30, crm[4])

    # --- 6) Curved Black-Lacquer & Brocade Kyosoku Armrest on Right (x=31..39, y=13..29) ---
    # Tatami contact shadow under kyosoku base rail
    c.hline(32, 39, 29, mid[4])
    # Curved bottom lacquer base stretcher rail (y=25..28)
    c.vline(33, 25, 28, kur[1])
    c.vline(37, 24, 28, kur[0])
    c.rect(34, 27, 37, 28, kur[2])
    c.px(33, 28, cha[6])            # front brass shoe
    c.px(37, 28, cha[5])
    # Three slender cabriole upright struts connecting base to curved armrest bar
    c.vline(34, 17, 26, kur[1])
    c.vline(35, 18, 26, kur[3])
    c.vline(37, 15, 24, kur[1])
    c.px(35, 22, cha[6])            # gold maki-e ring on center strut

    # Curved 3/4 padded brocade & urushi top armrest bar curving along Daimyo's right side (y=13..22)
    arm_pts = [
        # Rear inward curl (y=13..15)
        (32, 13, org[5]), (33, 13, kur[3]), (34, 13, red[3]), (35, 13, kur[1]),
        (33, 14, kur[4]), (34, 14, red[4]), (35, 14, red[3]), (36, 14, cha[6]), (37, 14, kur[1]),
        # Main ergonomic padded crimson-gold brocade top rail (y=15..20)
        (34, 15, kur[4]), (35, 15, red[4]), (36, 15, red[3]), (37, 15, cha[6]), (38, 15, kur[1]),
        (34, 16, kur[3]), (35, 16, red[4]), (36, 16, cha[7]), (37, 16, red[2]), (38, 16, kur[1]),
        (34, 17, kur[3]), (35, 17, red[4]), (36, 17, red[3]), (37, 17, cha[6]), (38, 17, kur[1]),
        (34, 18, kur[3]), (35, 18, red[3]), (36, 18, cha[7]), (37, 18, red[2]), (38, 18, kur[1]),
        (33, 19, kur[4]), (34, 19, red[4]), (35, 19, red[3]), (36, 19, cha[6]), (37, 19, kur[1]),
        # Front inward curl & golden finial cap (y=20..22)
        (32, 20, kur[4]), (33, 20, red[4]), (34, 20, red[2]), (35, 20, cha[6]), (36, 20, kur[0]),
        (32, 21, org[5]), (33, 21, cha[7]), (34, 21, kur[2]), (35, 21, kur[0]),
    ]
    for ax, ay, ac in arm_pts:
        c.px(ax, ay, ac)

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-cas-byob (4x3 = 64x48, Class A)
# 금박 소나무·학 6폭 대형 병풍(뵤부)
# Ornate six-panel gold-leaf folding screen painted with pine boughs and white cranes.
# ---------------------------------------------------------------------------
def make_cas_byob() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    nav = R["navy"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    mid = R["midori"]
    mos = R["moss"]
    fol = R["foliage"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    asp = R["asphalt"]

    # 6-panel zig-zag accordion hinge layout
    hinge_x = [3, 12, 22, 32, 42, 51, 60]
    hinge_y = [7, 3, 7, 3, 7, 3, 7]
    panel_h = 36

    # Ground contact shadow following zig-zag bottom edge
    col_top: dict[int, tuple[int, int]] = {}
    for p in range(6):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        ya, yb = hinge_y[p], hinge_y[p + 1]
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            yt = int(round(ya * (1 - t) + yb * t))
            col_top[x] = (yt, p)
            yb_col = yt + panel_h
            c.hline(x, x + 1, yb_col + 1, asp[0])
            c.px(x, yb_col + 2, asp[1])

    # --- 1) Glossy Black Urushi Frame, Brocade Silk Border & Hammered Kinpaku Gold Leaf ---
    for p in range(6):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        lit = (p % 2 == 0)  # Even panels angle toward top-left daylight
        top_bevel = kur[4] if lit else kur[2]
        brocade_c = nav[2] if lit else nav[1]
        gold_hi = yel[4] if lit else cha[6]
        gold_base = cha[7] if lit else org[4]
        gold_grid = cha[6] if lit else cha[5]

        for x in range(xa, xb + 1):
            yt, _ = col_top[x]
            yb = yt + panel_h
            is_stile = (x == xa or x == xb)

            # 3/4 Top lacquer thickness bevel (yt..yt+2)
            c.px(x, yt, kur[0])
            c.px(x, yt + 1, top_bevel)
            c.px(x, yt + 2, kur[1])

            if is_stile:
                c.vline(x, yt + 2, yb, kur[0] if x == xb else kur[2])
            else:
                # Top & bottom indigo-gold silk brocade mounting strips
                c.px(x, yt + 3, brocade_c)
                c.px(x, yt + 4, cha[6] if (x + p) % 3 == 0 else brocade_c)
                c.px(x, yb - 3, cha[5] if (x + p) % 3 == 0 else brocade_c)
                c.px(x, yb - 2, brocade_c)
                c.px(x, yb - 1, kur[1])
                c.px(x, yb, kur[0])

                # Left/right vertical brocade margin inside outer panels, or hammered gold leaf field
                if (p == 0 and x == xa + 1) or (p == 5 and x == xb - 1):
                    c.vline(x, yt + 4, yb - 2, brocade_c)
                else:
                    for ry in range(5, panel_h - 3):
                        # Subtle Kano-school square gold-leaf foil grid
                        if ry % 7 == 0 or (x - xa) % 5 == 0:
                            gcol = gold_grid
                        elif ry < 11 and (x + ry) % 3 == 0:
                            gcol = gold_hi
                        else:
                            gcol = gold_base
                        c.px(x, yt + ry, gcol)

        # Golden kanagu hinge & corner hardware plates
        for hx in (xa, xb):
            hy, _ = col_top[hx]
            for off, hc in ((2, org[5]), (12, cha[7]), (24, cha[6]), (panel_h - 2, org[4])):
                c.px(hx, hy + off, hc)

    # Helper that paints strictly onto the gold-leaf canvas of each folding panel
    def paint_gold(x: int, rel_y: int, col: tuple[int, int, int, int]) -> None:
        if x not in col_top:
            return
        yt, p = col_top[x]
        xa, xb = hinge_x[p], hinge_x[p + 1]
        min_x = xa + 2 if p == 0 else xa + 1
        max_x = xb - 2 if p == 5 else xb - 1
        if min_x <= x <= max_x and 5 <= rel_y <= panel_h - 4:
            c.px(x, yt + rel_y, col)

    # --- 2) Embossed Golden-Cream Suyari-Gasumi Clouds across Upper Panels 2..5 ---
    for cx0, cx1, ry in ((20, 35, 7), (23, 38, 8), (39, 56, 6), (41, 58, 7), (15, 27, 29)):
        for x in range(cx0, cx1 + 1):
            paint_gold(x, ry, yel[5] if (x + ry) % 2 == 0 else crm[5])

    # --- 3) Sweeping Ancient Gnarled Black Pine (Matsu) across Panels 0..3 ---
    # Green mossy mound at base of pine (Panels 0..1)
    for mx in range(5, 21):
        top_m = 29 if 8 <= mx <= 16 else 31
        for ry in range(top_m, 33):
            paint_gold(mx, ry, mos[2] if ry == top_m else mid[2])

    # Thick gnarled pine trunk & sweeping horizontal boughs
    trunk_strokes = [
        # Massive trunk rising on Panel 0-1 (x=8..14, rel_y=16..31)
        (9, 31, dwd[1]), (10, 31, wod[3]), (11, 31, wod[4]), (12, 31, dwd[2]),
        (9, 30, dwd[1]), (10, 30, wod[3]), (11, 30, wod[4]), (12, 30, dwd[2]),
        (10, 29, dwd[1]), (11, 29, wod[3]), (12, 29, wod[4]),
        (10, 28, dwd[2]), (11, 28, wod[4]), (12, 28, dwd[2]),
        (11, 27, dwd[1]), (12, 27, wod[3]), (13, 27, wod[4]),
        (11, 26, dwd[2]), (12, 26, wod[4]), (13, 26, dwd[2]),
        (11, 25, dwd[1]), (12, 25, wod[3]),
        (10, 24, dwd[1]), (11, 24, wod[4]), (12, 24, dwd[2]),
        (10, 23, dwd[2]), (11, 23, wod[3]),
        (10, 22, dwd[1]), (11, 22, wod[4]),
        (11, 21, dwd[1]), (12, 21, wod[3]),
        (11, 20, dwd[2]), (12, 20, wod[4]), (13, 20, dwd[2]),
        # Left bough reaching into Panel 0
        (9, 22, dwd[2]), (8, 21, wod[3]), (7, 20, dwd[2]), (6, 20, dwd[1]),
        # Great sweeping dragon-like pine bough arching across Panels 1, 2, 3 (x=13..39)
        (13, 19, dwd[1]), (14, 19, wod[3]), (15, 18, wod[4]), (16, 18, dwd[2]),
        (17, 18, dwd[1]), (18, 17, wod[3]), (19, 17, wod[4]), (20, 17, dwd[2]),
        (21, 18, dwd[1]), (23, 18, wod[3]), (24, 19, wod[4]), (25, 19, dwd[2]),
        (26, 18, dwd[1]), (27, 17, wod[3]), (28, 16, wod[4]), (29, 16, dwd[2]),
        (30, 16, dwd[1]), (31, 15, wod[3]), (33, 15, wod[4]), (34, 16, dwd[2]),
        (35, 16, dwd[1]), (36, 15, wod[3]), (37, 14, dwd[2]),
        # Secondary lower pine branch on Panel 2
        (20, 20, dwd[2]), (21, 21, wod[3]), (23, 22, dwd[1]), (24, 22, wod[3]),
    ]
    for bx, by, bc in trunk_strokes:
        paint_gold(bx, by, bc)

    # Layered fan-shaped Japanese pine-needle clusters (Matsu-ba)
    pine_fans = [
        (7, 18, 3), (11, 16, 4), (16, 14, 4), (20, 14, 3),
        (25, 15, 3), (29, 13, 4), (35, 12, 3), (24, 20, 3),
    ]
    for fcx, fcy, rad in pine_fans:
        for dy in range(-2, 2):
            for dx in range(-rad, rad + 1):
                if abs(dx) + abs(dy) * 2 <= rad + 1:
                    if dy == -2 or (dy == -1 and dx <= 0):
                        ncol = fol[4] if (dx + dy) % 2 == 0 else mid[4]
                    elif dy == 1:
                        ncol = fol[1]
                    else:
                        ncol = mid[2] if (dx + fcx) % 2 == 0 else fol[2]
                    paint_gold(fcx + dx, fcy + dy, ncol)

    # --- 4) Three Graceful Red-Crowned White Cranes (Tancho-zuru) on Panels 3..5 ---
    # Crane 1: Standing tall on Panel 3-4 looking right (x=34..40, rel_y=21..31)
    crane1 = [
        # Legs
        (36, 29, ink[1]), (36, 30, ink[1]), (36, 31, ink[0]),
        (38, 29, ink[1]), (38, 30, ink[1]), (38, 31, ink[0]),
        # Plump white folded wing body & black tail plume
        (34, 26, ink[0]), (34, 27, ink[1]), (35, 27, ink[0]),
        (35, 25, whi[6]), (36, 25, whi[6]), (37, 25, whi[6]), (38, 25, crm[5]),
        (35, 26, whi[6]), (36, 26, whi[6]), (37, 26, crm[6]), (38, 26, whi[5]),
        (36, 27, whi[5]), (37, 27, crm[5]), (38, 27, ink[1]),
        (36, 28, crm[4]), (37, 28, crm[5]),
        # Slender S-curved neck, crimson tancho crown & golden beak
        (38, 24, whi[6]), (39, 23, ink[0]), (39, 22, whi[6]),
        (39, 21, red[3]), (40, 21, whi[6]), (41, 21, cha[6]),
    ]
    for cx, cy, cc in crane1:
        paint_gold(cx, cy, cc)

    # Crane 2: Companion crane bowing gracefully on Panel 4 (x=44..50, rel_y=24..31)
    crane2 = [
        (46, 29, ink[1]), (46, 30, ink[1]), (46, 31, ink[0]),
        (47, 29, ink[1]), (48, 30, ink[0]),
        (44, 26, ink[0]), (45, 26, whi[6]), (46, 25, whi[6]), (47, 25, whi[6]),
        (45, 27, ink[1]), (46, 26, whi[6]), (47, 26, crm[5]), (48, 26, whi[6]),
        (46, 27, crm[5]), (47, 27, whi[5]),
        # Graceful bowed neck & red crown
        (49, 27, ink[0]), (50, 28, whi[6]), (50, 27, red[4]), (50, 29, cha[6]),
    ]
    for cx, cy, cc in crane2:
        paint_gold(cx, cy, cc)

    # Crane 3: Soaring crane with outspread wings in upper right sky (Panels 4..5, x=46..57, rel_y=10..17)
    crane3 = [
        # Spread upper left wing
        (47, 10, ink[0]), (48, 10, whi[6]), (48, 11, ink[1]), (49, 11, whi[6]), (50, 12, whi[6]),
        (49, 12, crm[5]), (50, 13, whi[6]), (51, 13, whi[6]),
        # Body, trailing legs & soaring neck/red crown flying left-upward
        (46, 13, cha[6]), (47, 13, red[4]), (48, 13, whi[6]), (49, 14, ink[0]),
        (51, 14, whi[6]), (52, 14, crm[6]), (53, 14, whi[5]), (54, 15, ink[0]), (55, 15, ink[1]),
        # Spread lower right wing
        (52, 15, whi[6]), (53, 16, whi[6]), (54, 16, crm[5]), (54, 17, ink[0]), (55, 17, ink[1]),
    ]
    for cx, cy, cc in crane3:
        paint_gold(cx, cy, cc)

    # Young bamboo leaves & Kano red artist seal at lower right of Panel 5 (x=54..57)
    for bx, by, bc in ((53, 30, mid[3]), (54, 29, fol[3]), (54, 31, mid[2]), (55, 30, fol[2])):
        paint_gold(bx, by, bc)
    paint_gold(57, 29, red[3])
    paint_gold(57, 30, red[2])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-cas-armr (2x3 = 32x48, Class A)
# 붉은 칠 오요로이 다이묘 갑옷 거치대
# Grand crimson-lacquered samurai armor suit with golden crescent kabuto on wood stand.
# ---------------------------------------------------------------------------
def make_cas_armr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath yoroi-bitsu armor chest
    c.rect(4, 44, 27, 46, asp[0])
    c.hline(6, 25, 47, asp[1])

    # --- 1) Black-Lacquered Yoroi-bitsu Armor Storage Chest Base (x=5..26, y=31..44) ---
    c.rect(5, 31, 26, 44, kur[0])
    # Iron pole-carrying rings on left & right sides of chest
    c.vline(4, 37, 39, stl[3])
    c.vline(27, 37, 39, stl[2])
    # 3/4 Top chest lid overhang (y=31..35)
    c.rect(6, 32, 25, 34, kur[2])
    c.hline(6, 23, 32, kur[4])
    c.hline(5, 26, 35, kur[3])
    # Front chest face (y=36..43) with golden Takeda-diamond / wheel clan mon crest
    c.rect(6, 36, 25, 43, kur[1])
    c.frame(6, 36, 25, 43, kur[2])
    # Golden circular clan mon in center of chest (cx=15.5, cy=39.5)
    c.ellipse(15.5, 39.5, 3.2, 3.0, org[4])
    c.ellipse(15.5, 39.5, 2.0, 1.8, kur[1])
    for mx, my in ((15, 38), (16, 38), (14, 39), (17, 39), (15, 40), (16, 40), (15, 39)):
        c.px(mx, my, cha[7] if (mx + my) % 2 == 0 else org[5])
    # Brass corner brackets on chest
    for bx, by in ((6, 36), (25, 36), (6, 43), (25, 43)):
        c.px(bx, by, cha[6])

    # --- 2) Suneate Shin Guards & Haidate Brocade Thigh Apron Draped Over Chest Front (y=28..37) ---
    # Twin crimson-lacquered vertical suneate greaves flanking center (x=8..11 and x=20..23, y=32..37)
    for sx0 in (8, 20):
        c.rect(sx0, 32, sx0 + 3, 37, dwd[0])
        c.vline(sx0 + 1, 32, 36, red[3])
        c.vline(sx0 + 2, 32, 36, mapl[2])
        c.hline(sx0 + 1, sx0 + 2, 34, cha[6])
    # Haidate thigh guard panels (x=7..24, y=28..33)
    c.rect(7, 28, 14, 33, nav[1])
    c.rect(17, 28, 24, 33, nav[1])
    for hy in (29, 31):
        c.hline(8, 13, hy, red[3])
        c.hline(18, 23, hy, red[2])
    c.hline(8, 13, 32, cha[6])
    c.hline(18, 23, 32, cha[5])

    # --- 3) Kusazuri Flared Lamellar Tassets & Crimson Do Cuirass (y=14..29) ---
    # 4-panel flared kusazuri tasset skirt (x=6..25, y=23..28)
    c.rect(6, 23, 25, 28, mapl[0])
    for ky in range(23, 29):
        if ky % 2 == 1:
            # Glossy crimson lacquer lamellar plate row
            c.hline(7, 14, ky, red[3])
            c.hline(17, 24, ky, red[2])
            c.px(8, ky, red[4])
        else:
            # Navy & gold silk odoshi lacing row
            for kx in range(7, 25):
                if kx not in (15, 16):
                    c.px(kx, ky, cha[6] if kx % 3 == 0 else nav[2])
    c.vline(15, 24, 28, kur[0])
    c.vline(16, 24, 28, kur[1])

    # Internal wooden display stand post glimpsed at neck/waist
    c.vline(15, 13, 23, wod[3])
    c.vline(16, 13, 23, wod[2])

    # Grand Crimson-Lacquered Do Breastplate (x=9..22, y=14..23)
    c.rect(9, 14, 22, 23, mapl[0])
    c.rect(10, 15, 21, 22, red[2])
    # Sunlit top-left urushi gleam on curved breastplate
    c.rect(10, 15, 15, 19, red[3])
    c.hline(11, 14, 16, red[4])
    c.px(11, 16, aka[6])
    # Horizontal lamellar tiers & gold chest ornaments (gyoyo & munaita)
    c.hline(10, 21, 15, cha[7])     # gilded upper breastplate trim
    c.hline(10, 21, 18, mapl[1])
    c.hline(10, 21, 20, mapl[1])
    c.px(11, 16, org[5])            # left golden cord shield
    c.px(20, 16, org[4])            # right golden cord shield
    # Braided crimson-and-gold silk waist sash (uwa-obi) knotted in center (y=21..23)
    c.hline(10, 21, 22, cha[6])
    c.rect(14, 21, 17, 23, org[4])
    c.px(15, 22, cha[7])

    # --- 4) Twin Broad Tiered O-Sode Shoulder Shields & Kote Sleeves (x=3..8, x=23..28, y=14..24) ---
    for side, sx0 in (("L", 3), ("R", 23)):
        c.rect(sx0, 14, sx0 + 5, 23, mapl[0])
        c.hline(sx0 + 1, sx0 + 4, 14, cha[7] if side == "L" else cha[6])  # gold cap plate (kanmuri-ita)
        for sy in range(15, 23):
            if sy % 2 == 1:
                c.hline(sx0 + 1, sx0 + 4, sy, red[4] if side == "L" else red[2])
            else:
                c.hline(sx0 + 1, sx0 + 4, sy, nav[2])
                c.px(sx0 + 2, sy, cha[6])
        # Armored kote sleeve cuff peeking below o-sode
        c.rect(sx0 + 1, 23, sx0 + 4, 25, nav[1])
        c.px(sx0 + 2, 24, cha[6])

    # --- 5) Fierce Menpo War Mask, Flared Shikoro Kabuto & Golden Crescent Kuwagata (y=1..14) ---
    # Fierce crimson/iron Menpo face mask & white bristling mustache (x=12..19, y=9..14)
    c.rect(12, 9, 19, 14, kur[0])
    c.rect(13, 10, 18, 13, mapl[2])
    c.px(14, 10, org[5])            # fierce gilded eye slit left
    c.px(17, 10, org[5])            # fierce gilded eye slit right
    # Bristling white samurai war-mask mustache
    c.hline(12, 14, 12, whi[6])
    c.hline(17, 19, 12, whi[5])
    c.hline(14, 17, 13, red[3])     # yodarekake throat guard
    c.hline(13, 18, 14, cha[6])

    # Wide flared 4-tier crimson Shikoro helmet neck-guard & Fukigaeshi side wings (x=7..24, y=7..12)
    for tier, (tx0, tx1, ty) in enumerate(((9, 22, 8), (8, 23, 9), (7, 24, 10), (7, 24, 11))):
        col_l = red[4] if tier % 2 == 0 else nav[2]
        col_r = red[2] if tier % 2 == 0 else nav[1]
        c.hline(tx0, 11, ty, col_l)
        c.hline(20, tx1, ty, col_r)
        c.px(tx0, ty, kur[0])
        c.px(tx1, ty, kur[0])
    # Turned-back Fukigaeshi wing crests flanking visor (x=9..10, x=21..22, y=7..9)
    c.rect(9, 7, 10, 9, kur[1])
    c.px(9, 8, cha[7])
    c.rect(21, 7, 22, 9, kur[1])
    c.px(22, 8, cha[6])

    # Ribbed Suji-bachi Crimson & Black Kabuto Helmet Bowl (x=10..21, y=4..9)
    c.rect(11, 4, 20, 8, kur[0])
    c.rect(12, 4, 19, 7, red[2])
    c.hline(13, 18, 3, kur[0])
    c.hline(13, 17, 4, red[4])      # top-left helmet sheen
    c.vline(13, 4, 7, red[4])
    c.vline(16, 4, 7, cha[6])       # gilded central helmet ridge
    c.hline(10, 21, 8, kur[1])      # mabizashi visor peak
    c.hline(11, 20, 7, cha[6])      # gilded visor trim

    # Magnificent Sweeping Golden Crescent-Moon Kuwagata / Maedate Crest (x=5..26, y=1..7)
    # Central golden sun-disc socket on brow (x=14..17, y=4..6)
    c.rect(14, 4, 17, 6, org[5])
    c.rect(15, 4, 16, 5, yel[5])
    # Left sweeping golden crescent horn curving from (14,6) out and up to (5,1)
    left_horn = [
        (13, 6, org[4]), (12, 6, org[5]), (11, 6, cha[7]), (10, 5, org[5]), (9, 5, cha[7]),
        (11, 5, yel[5]), (8, 4, org[5]), (9, 4, yel[5]), (7, 3, org[5]), (8, 3, cha[7]),
        (6, 2, cha[7]), (7, 2, yel[5]), (5, 1, yel[5]), (6, 1, org[5]),
    ]
    # Right sweeping golden crescent horn curving from (18,6) out and up to (26,1)
    right_horn = [
        (18, 6, org[3]), (19, 6, org[4]), (20, 6, org[5]), (21, 5, org[4]), (22, 5, org[5]),
        (20, 5, cha[7]), (23, 4, org[4]), (22, 4, cha[7]), (24, 3, org[5]), (23, 3, cha[6]),
        (25, 2, org[5]), (24, 2, cha[7]), (26, 1, cha[7]), (25, 1, org[4]),
    ]
    for hx, hy, hc in left_horn + right_horn:
        c.px(hx, hy, hc)

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-cas-swd (3x2 = 48x32, Class A)
# 흑칠 가문 문장 다이쇼 카타나 거치대
# Glossy black-lacquered sword stand displaying paired katana and wakizashi with gold tsuba.
# ---------------------------------------------------------------------------
def make_cas_swd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    nav = R["navy"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath glossy black-lacquered katanakake stand
    c.rect(6, 28, 41, 29, asp[0])
    c.hline(9, 38, 30, asp[1])

    # --- 1) 3/4 Glossy Black-Lacquer Katanakake Base & Scroll Feet (x=7..40, y=21..29) ---
    c.rect(8, 21, 39, 28, kur[0])
    # Upturned scroll feet on left (x=7..10) & right (x=37..40)
    c.rect(7, 24, 10, 29, kur[0])
    c.px(7, 25, kur[4])
    c.px(8, 28, cha[6])
    c.rect(37, 24, 40, 29, kur[0])
    c.px(40, 25, kur[2])
    c.px(39, 28, cha[5])

    # 3/4 Top base deck (y=21..24)
    c.rect(9, 22, 38, 24, kur[2])
    c.hline(9, 35, 22, kur[4])      # top-left urushi gleam
    c.hline(9, 38, 24, kur[5])      # crisp front top edge

    # Front carved apron with golden maki-e clan mon crest (y=25..28)
    c.rect(10, 25, 37, 27, kur[1])
    # Open floor arch under center apron at y=28
    c.rect(12, 28, 35, 28, asp[0])
    # Golden circular maki-e clan mon medallion in center (x=22..25, y=24..27)
    c.rect(22, 24, 25, 27, org[4])
    c.px(23, 24, yel[5])
    c.px(24, 25, cha[7])
    c.px(23, 26, cha[7])
    c.px(24, 26, org[5])
    # Gold karakusa scroll vines flanking the mon
    for gx in (14, 16, 19, 28, 31, 33):
        c.px(gx, 26, cha[6] if gx < 24 else cha[5])

    # --- 2) Twin Upright Sculpted Lacquer Stanchions & Stretcher Bar (x=13..16, x=31..34, y=4..23) ---
    # Lower horizontal connecting rail (x=16..31, y=19..20)
    c.hline(16, 31, 19, kur[3])
    c.hline(16, 31, 20, kur[0])
    for sx0 in (13, 31):
        c.rect(sx0, 5, sx0 + 3, 23, kur[0])
        c.vline(sx0 + 1, 6, 22, kur[3] if sx0 == 13 else kur[2])
        c.vline(sx0, 6, 22, kur[4] if sx0 == 13 else kur[1])
        # Flared golden-tipped staghorn top finial
        c.px(sx0, 4, kur[3])
        c.px(sx0 + 3, 4, kur[2])
        c.px(sx0 + 1, 5, cha[6])
        # Crimson felt-lined sword notches at upper (y=8..9) and lower (y=15..16) cradles
        c.hline(sx0 + 1, sx0 + 2, 9, red[3])
        c.hline(sx0 + 1, sx0 + 2, 16, red[3])
        c.px(sx0 + 1, 12, cha[6])   # gold floral maki-e inlay on upright

    # --- 3) Upper Tier: Long Curved Katana (x=2..45, gentle upward sori curve) ---
    def katana_y(x: int) -> int:
        # Gentle authentic Japanese sori curve: y=6 at ends (x=2, 45), dipping to y=8 at center (x=24)
        norm = (x - 24.0) / 21.0
        return int(round(8.2 - 2.0 * (norm * norm)))

    # Tsuka diamond-braided hilt on left (x=2..11)
    for x in range(2, 12):
        ky = katana_y(x)
        c.px(x, ky - 1, kur[0])
        c.px(x, ky + 2, kur[0])
        if x == 2:
            # Golden kashira pommel cap
            c.px(x, ky, cha[7])
            c.px(x, ky + 1, org[4])
        else:
            # Alternating dark silk tsuka-ito braid & white ray-skin samegawa diamonds
            is_diam = (x % 2 == 1)
            c.px(x, ky, whi[5] if is_diam else nav[2])
            c.px(x, ky + 1, nav[1] if is_diam else kur[2])
            if x == 7:
                c.px(x, ky, org[5])  # golden dragon menuki under braid

    # Ornate Circular Golden Tsuba Handguard (x=12..13) & Brass Habaki Collar (x=14)
    ty_k = katana_y(12)
    c.rect(12, ty_k - 2, 13, ty_k + 3, org[4])
    c.vline(12, ty_k - 2, ty_k + 2, cha[7])
    c.px(12, ty_k - 2, yel[5])
    c.px(14, ty_k, cha[7])
    c.px(14, ty_k + 1, org[4])

    # Glossy Black Roiro-nuri Saya Scabbard (x=15..45)
    for x in range(15, 46):
        ky = katana_y(x)
        c.px(x, ky - 1, kur[0])
        if x >= 44:
            # Golden kojiri scabbard chape
            c.px(x, ky, cha[7])
            c.px(x, ky + 1, org[4])
        else:
            # Razor-crisp specular lacquer highlight along top ridge + deep black belly
            c.px(x, ky, kur[6] if 17 <= x <= 39 and x % 5 != 0 else kur[4])
            c.px(x, ky + 1, kur[1])
            if x in (26, 27, 36):
                c.px(x, ky + 1, cha[6])  # delicate gold maki-e family crest flecks
        c.px(x, ky + 2, kur[0])

    # Knotted Crimson Silk Sageo Cord draping gracefully from katana kurikata (x=18..21, y=8..14)
    for sx, sy, sc in (
        (18, 8, red[4]), (19, 8, red[3]), (19, 9, red[4]), (20, 10, red[3]),
        (20, 11, red[4]), (21, 12, red[3]), (21, 13, red[2]), (20, 13, org[5]),
    ):
        c.px(sx, sy, sc)

    # --- 4) Lower Tier: Companion Wakizashi Short Sword (x=7..40, matching sori curve) ---
    def waki_y(x: int) -> int:
        norm = (x - 24.0) / 16.5
        return int(round(15.2 - 1.5 * (norm * norm)))

    # Wakizashi Tsuka hilt (x=7..14)
    for x in range(7, 15):
        wy = waki_y(x)
        c.px(x, wy - 1, kur[0])
        c.px(x, wy + 2, kur[0])
        if x == 7:
            c.px(x, wy, cha[7])
            c.px(x, wy + 1, org[4])
        else:
            is_diam = (x % 2 == 0)
            c.px(x, wy, whi[5] if is_diam else nav[2])
            c.px(x, wy + 1, nav[1] if is_diam else kur[2])
            if x == 11:
                c.px(x, wy, org[5])

    # Wakizashi Golden Tsuba (x=15..16) & Habaki (x=17)
    ty_w = waki_y(15)
    c.rect(15, ty_w - 2, 16, ty_w + 3, org[4])
    c.vline(15, ty_w - 2, ty_w + 2, cha[7])
    c.px(17, ty_w, cha[6])
    c.px(17, ty_w + 1, org[4])

    # Wakizashi Vermilion-Flecked Black Lacquer Saya (x=18..40)
    for x in range(18, 41):
        wy = waki_y(x)
        c.px(x, wy - 1, kur[0])
        if x >= 39:
            c.px(x, wy, cha[7])
            c.px(x, wy + 1, org[4])
        else:
            c.px(x, wy, kur[5] if 19 <= x <= 36 else kur[3])
            c.px(x, wy + 1, mapl[2] if x % 4 == 0 else kur[1])
        c.px(x, wy + 2, kur[0])

    # Wakizashi crimson sageo knot & tassel (x=21..23, y=15..19)
    for sx, sy, sc in ((21, 15, red[4]), (22, 16, red[3]), (22, 17, red[4]), (23, 18, cha[7])):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-cas-fusu (4x3 = 64x48, Class A)
# 황금 운룡 그림 미닫이 후스마 장지문
# Sliding gilded fusuma palace doors painted with sweeping black-ink clouds and dragon.
# ---------------------------------------------------------------------------
def make_cas_fusu() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    flw = R["floorwood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    ink = R["ink"]
    kaw = R["kawara"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath palace shikii threshold beam
    c.rect(2, 45, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) Heavy 3/4 Hinoki Timber Kamoi Lintel, Side Posts & Double-Groove Shikii Track ---
    # 3/4 Top Kamoi header beam (x=2..61, y=2..8)
    c.rect(2, 2, 61, 8, dwd[0])
    c.px(2, 2, None)
    c.px(61, 2, None)
    # Visible 3/4 top wood surface of lintel (y=3..5)
    c.rect(3, 3, 60, 5, flw[3])
    c.hline(3, 55, 3, flw[5])
    c.hline(3, 60, 5, ced[5])       # sunlit top-front lintel arris
    # Front face of kamoi lintel (y=6..8) with golden kugikakushi nail-head covers
    c.rect(3, 6, 60, 7, flw[2])
    c.hline(3, 60, 8, dwd[0])
    for kx in (11, 31, 52):
        c.rect(kx, 6, kx + 1, 7, org[4])
        c.px(kx, 6, cha[7])

    # Left & Right Sturdy Hinoki Doorway Posts (x=2..6 and x=57..61, y=5..44)
    c.rect(2, 5, 6, 44, dwd[0])
    c.vline(3, 6, 43, flw[5])       # lit left outer bevel
    c.rect(4, 6, 5, 43, flw[3])
    c.rect(57, 5, 61, 44, dwd[0])
    c.vline(58, 6, 43, flw[3])
    c.rect(59, 6, 60, 43, flw[2])

    # 3/4 Bottom Shikii Double-Track Sliding Threshold (x=2..61, y=39..44)
    c.rect(2, 39, 61, 44, dwd[0])
    c.rect(6, 39, 57, 42, flw[4])
    c.hline(7, 56, 40, dwd[1])      # rear sliding fusuma groove
    c.hline(7, 56, 41, dwd[1])      # front sliding fusuma groove
    c.hline(3, 60, 42, flw[5])      # sunlit front threshold lip
    c.rect(3, 43, 60, 43, flw[2])

    # --- 2) Pair of Overlapping Gilded Fusuma Sliding Doors (Left rear, Right stepped 1px forward) ---
    # Left Fusuma Leaf (x=7..32, y=9..40 in rear groove)
    c.rect(7, 9, 32, 40, kur[0])
    c.vline(7, 9, 40, kur[2])
    c.hline(7, 32, 9, kur[2])

    # Gold-leaf canvas of Left Door (x=8..30, y=10..39)
    for y in range(10, 40):
        for x in range(8, 31):
            if (x - 8) % 6 == 0 or (y - 10) % 6 == 0:
                col = cha[6]
            elif (x + y) % 5 == 0:
                col = yel[4]
            else:
                col = cha[7]
            c.px(x, y, col)
    # 1px overlap shadow cast by front Right Door onto Left Door at x=30
    c.vline(30, 10, 39, cha[4])

    # Right Fusuma Leaf (x=31..56, y=9..41 stepped forward into front groove y=41!)
    c.rect(31, 9, 56, 41, kur[0])
    c.vline(31, 9, 41, kur[4])      # crisp lit leading black-lacquer stile of overlapping front door!
    c.vline(32, 9, 41, kur[1])
    c.hline(31, 56, 9, kur[3])

    # Gold-leaf canvas of Right Door (x=33..55, y=10..40)
    for y in range(10, 41):
        for x in range(33, 56):
            if (x - 33) % 6 == 0 or (y - 10) % 6 == 0:
                col = cha[5]
            elif (x + y) % 5 == 0:
                col = cha[7]
            else:
                col = org[4] if y > 28 else cha[6]
            c.px(x, y, col)

    # Helper that paints ink/dragon strictly inside the two gold-leaf door canvases (preserving center lacquer stile!)
    def paint_fusuma(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 8 <= x <= 30 and 10 <= y <= 39:
            c.px(x, y, col)
        elif 33 <= x <= 55 and 10 <= y <= 40:
            c.px(x, y, col)

    # --- 3) Kano-School Sweeping Sumi-Ink Clouds & Coiled Dragon (Unryu-zu 雲龍図) ---
    # A) Turbulent diagonal sumi-ink wash storm clouds billowing across both gilded doors
    cloud_blobs = [
        (12, 34, 6.0, 3.8), (19, 32, 6.5, 4.0), (26, 28, 5.5, 3.8),
        (14, 14, 5.2, 2.8), (37, 23, 6.2, 4.2), (45, 17, 6.8, 4.2),
        (51, 14, 5.0, 3.2), (47, 35, 6.0, 3.5),
    ]
    for ccx, ccy, crx, cry in cloud_blobs:
        for y in range(int(ccy - cry - 1), int(ccy + cry + 2)):
            for x in range(int(ccx - crx - 1), int(ccx + crx + 2)):
                dx = (x - ccx) / crx
                dy = (y - ccy) / cry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 < 0.35:
                        scol = kur[2] if (x + y) % 2 == 0 else kur[3]
                    elif d2 < 0.72:
                        scol = kaw[4] if dy < 0 else kur[4]
                    else:
                        scol = kaw[6] if dy < 0 else kaw[5]
                    paint_fusuma(x, y, scol)

    # B) Sinuous Coiled Sumi-Ink Dragon emerging from storm clouds across both doors
    # Thick coiled dragon spine path from Head (left door x=16..24, y=17..23) -> Coils across center -> Tail (right door x=51, y=13)
    spine_pts = [
        (21, 21), (23, 23), (25, 25), (27, 25), (29, 24), (30, 22),
        (33, 20), (35, 19), (37, 20), (39, 22), (40, 25), (41, 27),
        (43, 28), (45, 27), (46, 24), (47, 21), (48, 18), (50, 15), (52, 13),
    ]
    for idx, (sx, sy) in enumerate(spine_pts):
        rad = 2 if idx < 13 else 1
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad + 1:
                    px_x, px_y = sx + dx, sy + dy
                    if dy == -rad:
                        dcol = cha[6] if (px_x + idx) % 2 == 0 else ink[0]  # golden dorsal ridge spines!
                    elif dy == rad:
                        dcol = ink[0]
                    else:
                        # Crisp individual dragon scale pattern
                        dcol = kaw[5] if (px_x + px_y) % 2 == 0 else kur[1]
                    paint_fusuma(px_x, px_y, dcol)

    # Fierce Horned Kano Dragon Head on Left Door (x=14..23, y=14..24) facing left-downward
    dragon_head = [
        # Antler horns & flying mane
        (21, 14, ink[0]), (22, 13, ink[1]), (23, 15, ink[0]), (24, 14, cha[5]),
        (19, 15, ink[0]), (20, 15, kur[2]), (21, 15, ink[0]),
        # Skull, glaring golden eyes & scaled brow
        (17, 16, cha[7]), (18, 16, ink[0]), (19, 16, kaw[5]), (20, 16, kur[1]), (21, 16, ink[0]),
        (16, 17, ink[0]), (17, 17, org[5]), (18, 17, whi[6]), (19, 17, ink[0]), (20, 17, kaw[4]), (21, 17, kur[1]),
        # Snout, white fangs, crimson tongue & sweeping sumi whiskers
        (14, 18, ink[0]), (15, 18, kur[2]), (16, 18, kaw[5]), (17, 18, kur[1]), (18, 18, ink[0]), (19, 18, kur[2]),
        (12, 17, ink[1]), (13, 17, ink[0]),  # left whisker
        (15, 19, whi[6]), (16, 19, red[3]), (17, 19, whi[6]), (18, 19, ink[0]), (19, 19, cha[6]),
        (15, 20, ink[0]), (16, 20, kur[1]), (17, 20, ink[0]), (18, 20, cha[6]),
        (13, 21, ink[1]), (14, 20, ink[0]),  # lower jaw barbel
    ]
    for hx, hy, hc in dragon_head:
        paint_fusuma(hx, hy, hc)

    # Three-clawed Dragon Forelimb & Talons clutching through clouds on Right Door (x=35..40, y=27..32)
    dragon_claws = [
        (37, 26, ink[0]), (38, 27, kur[1]), (37, 28, kaw[5]), (38, 28, ink[0]),
        (35, 29, cha[7]), (36, 29, ink[0]), (38, 29, ink[0]), (39, 30, cha[7]),
        (36, 30, whi[6]), (37, 30, ink[0]), (37, 31, cha[7]),
    ]
    for cx, cy, cc in dragon_claws:
        paint_fusuma(cx, cy, cc)

    # --- 4) Recessed Black-and-Gold Oval Hikite Finger-Pull Medallions on Both Doors ---
    for hx, hy in ((10, 24), (35, 25)):
        c.rect(hx, hy, hx + 1, hy + 3, org[4])
        c.px(hx, hy, cha[7])
        c.px(hx + 1, hy + 1, kur[0])
        c.px(hx, hy + 2, kur[0])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-cas-braz (2x2 = 32x32, Class A)
# 청동 용조각 알현실 대형 히바치 화로
# Heavy patinated bronze hibachi charcoal brazier set on a carved cedar pedestal.
# ---------------------------------------------------------------------------
def make_cas_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    flw = R["floorwood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    kin = R["kinari"]
    crm = R["cream"]
    ink = R["ink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath carved hinoki/cedar pedestal
    c.rect(3, 28, 28, 30, asp[0])
    c.hline(5, 26, 31, asp[1])

    # --- 1) Carved Cedar/Hinoki Square Pedestal Plinth (x=3..28, y=20..29) ---
    c.rect(3, 20, 28, 29, dwd[0])
    c.px(3, 20, None)
    c.px(28, 20, None)
    # 3/4 Top wood rim around brazier base (y=21..24)
    c.rect(4, 21, 27, 24, flw[3])
    c.hline(4, 24, 21, flw[5])
    c.vline(4, 21, 24, flw[4])
    c.hline(4, 27, 24, ced[5])      # sunlit front wood arris
    # Engraved brass corner fittings on cedar stand
    for bx in (4, 5, 26, 27):
        c.px(bx, 24, cha[6])
        c.px(bx, 25, org[4])
    # Carved front cedar waist & corner bracket feet (y=25..29)
    c.rect(4, 25, 27, 27, flw[2])
    c.hline(8, 23, 26, dwd[2])
    c.px(15, 26, cha[6])
    c.px(16, 26, org[4])
    # Open cutout under center apron at y=28..29
    c.rect(8, 28, 23, 29, asp[0])
    c.rect(4, 28, 7, 28, flw[1])
    c.rect(24, 28, 27, 28, flw[1])

    # --- 2) Heavy Patinated Bronze Hibachi Bowl & Twin Lion-Ring Handles (x=2..29, y=4..23) ---
    # Twin sculpted bronze beast-head ring handles on left (x=2..4) & right (x=27..29)
    c.rect(2, 13, 4, 18, mid[0])
    c.px(2, 14, cha[6])
    c.px(3, 13, org[4])
    c.px(3, 16, None)               # pierced ring hole
    c.rect(27, 13, 29, 18, mid[0])
    c.px(29, 14, cha[5])
    c.px(28, 13, cha[6])
    c.px(28, 16, None)

    # Rounded patinated bronze drum belly (cx=15.5, cy=15.0, rx=11.2, ry=8.2)
    c.ellipse(15.5, 15.0, 11.4, 8.3, mid[0])
    c.ellipse(15.5, 14.8, 10.3, 7.3, mid[2])
    # Top-left patinated verdigris-bronze highlight
    c.ellipse(12.2, 14.2, 6.2, 4.6, mos[3])
    c.ellipse(10.5, 13.5, 3.4, 2.5, mos[4])
    c.px(9, 13, mos[5])
    # Right-side deep bronze core shadow
    for sy in range(11, 21):
        c.px(24, sy, mid[1])
        if 13 <= sy <= 19:
            c.px(23, sy, mid[1])

    # Embossed Golden-Bronze Coiled Dragon Relief across Front Belly (x=8..23, y=15..20)
    c.hline(8, 23, 15, mid[1])
    c.hline(8, 23, 20, mid[0])
    dragon_relief = [
        (9, 17, cha[5]), (10, 16, cha[6]), (11, 17, org[4]), (12, 18, cha[7]),
        (13, 17, org[5]), (14, 16, cha[7]), (15, 16, yel[5]), (16, 17, org[5]),
        (15, 18, org[4]), (17, 18, cha[7]), (18, 17, org[4]), (19, 16, cha[6]),
        (20, 17, cha[5]), (21, 18, org[4]), (22, 17, cha[5]),
    ]
    for rx, ry, rc in dragon_relief:
        c.px(rx, ry, rc)

    # --- 3) Wide 3/4 Bronze Rim, Sifted Wood-Ash Bed & Glowing Binchotan Charcoal (y=4..14) ---
    # Thick rolled 3/4 elliptical bronze collar rim (cx=15.5, cy=9.0, rx=11.0, ry=4.8)
    c.ellipse(15.5, 9.0, 11.0, 4.8, mid[0])
    c.ellipse(15.5, 9.0, 10.0, 3.9, mos[3])
    # Gleaming rubbed antique-gold rim highlight along top-left & front lip
    for rx in range(7, 23):
        c.px(rx, 5 if 11 <= rx <= 20 else 6, cha[6] if rx < 17 else mos[4])
    for rx in range(8, 24):
        c.px(rx, 13 if 11 <= rx <= 20 else 12, cha[7] if rx < 18 else cha[5])

    # Sifted warm grey-white wood-ash bed (hai, cx=15.5, cy=9.2, rx=8.4, ry=2.8)
    c.ellipse(15.5, 9.2, 8.4, 2.8, kin[3])
    c.ellipse(15.0, 9.0, 6.8, 2.0, crm[5])
    c.hline(10, 21, 10, kin[4])

    # Stacked Glowing Binchotan Charcoal Sticks & Incandescent Ember Heart (x=12..19, y=7..10)
    charcoal_pts = [
        (12, 9, ink[1]), (13, 8, ink[0]), (13, 9, red[3]), (14, 8, org[5]),
        (14, 9, yel[5]), (15, 8, whi[6]), (15, 9, org[5]), (16, 8, yel[5]),
        (16, 9, red[4]), (17, 8, ink[0]), (17, 9, org[5]), (18, 9, red[3]),
        (18, 10, ink[1]), (14, 10, red[3]), (15, 10, org[4]), (16, 7, ink[1]),
    ]
    for cx_e, cy_e, cc_e in charcoal_pts:
        c.px(cx_e, cy_e, cc_e)

    # Pair of slender brass hibashi fire-chopsticks resting neatly on right ash bed (x=20..23, y=7..10)
    c.line(20, 10, 23, 7, cha[7])
    c.line(21, 10, 24, 8, cha[5])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-cas-lamp (1x3 = 16x48, Class A)
# 고급 흑칠 6각 실내 안돈(행등) 스탠드
# Tall black-lacquered wooden andon floor lantern glowing warm amber through washi paper.
# ---------------------------------------------------------------------------
def make_cas_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath hexagonal/square lacquer pedestal
    c.rect(2, 45, 13, 46, asp[0])
    c.hline(4, 11, 47, asp[1])

    # --- 1) Stepped Black-Lacquer Pedestal Drawer Base (x=1..14, y=36..45) ---
    c.rect(2, 36, 13, 44, kur[0])
    c.rect(1, 42, 14, 45, kur[0])
    c.px(1, 42, None)
    c.px(14, 42, None)
    # 3/4 Top drip-tray surface of base (y=36..39)
    c.rect(3, 37, 12, 39, kur[2])
    c.hline(3, 10, 37, kur[4])      # top-left urushi gleam
    c.hline(3, 12, 39, kur[4])      # front top arris
    # Oil-wick storage drawer front (y=40..42) with golden ring pull
    c.rect(3, 40, 12, 42, kur[1])
    c.px(7, 41, cha[7])
    c.px(8, 41, org[5])
    # Carved bracket feet & floor arch cutout at y=44..45
    c.rect(5, 44, 10, 45, asp[0])
    c.px(2, 44, cha[6])
    c.px(13, 44, cha[5])

    # --- 2) Turned Black-Lacquer Pillar Stem & Curved Splay Struts (y=26..37) ---
    c.rect(6, 26, 9, 37, kur[0])
    c.vline(7, 26, 37, kur[3])
    c.vline(6, 27, 36, kur[4])      # lit left stem edge
    # Golden brass collar ring at midpoint of pillar
    c.hline(6, 9, 31, cha[7])
    c.hline(6, 9, 32, org[4])
    # Curved stabilizer side struts (x=4..5, x=10..11, y=33..37)
    c.vline(5, 33, 37, kur[2])
    c.px(4, 36, kur[3])
    c.vline(10, 33, 37, kur[1])
    c.px(11, 36, kur[1])

    # --- 3) Tall 3/4 Hexagonal Black-Lacquer & Glowing Washi Andon Cage (x=2..13, y=2..26) ---
    # Arched black-and-gold lacquer top carrying handle (x=4..11, y=2..4)
    c.hline(5, 10, 2, kur[3])
    c.px(7, 2, org[5])              # central brass knob finial
    c.px(8, 2, cha[7])
    c.px(4, 3, kur[3])
    c.px(4, 4, kur[2])
    c.px(11, 3, kur[1])
    c.px(11, 4, kur[0])

    # 3/4 Hexagonal Top Canopy Rim (x=2..13, y=5..7)
    c.rect(3, 5, 12, 7, kur[0])
    c.rect(2, 6, 13, 7, kur[0])
    c.hline(4, 11, 5, kur[4])
    c.hline(4, 11, 6, cha[6])       # warm upward amber spill inside open top!
    c.hline(3, 12, 7, kur[3])

    # Outer & facet vertical black-lacquer cage ribs (x=2, 5, 10, 13, y=7..25)
    c.rect(2, 7, 13, 26, kur[0])
    # Fill 3 faceted vertical translucent washi paper panels:
    # Left angled facet (x=3..4), Broad front facet (x=6..9), Right angled facet (x=11..12)
    for y in range(8, 25):
        # Radial distance from interior oil-wick saucer flame at (7.5, 18.0)
        for x in (3, 4, 6, 7, 8, 9, 11, 12):
            dist = ((x - 7.5) ** 2 * 0.7 + (y - 18.0) ** 2 * 0.35) ** 0.5
            is_right_facet = (x >= 11)
            if dist < 1.3:
                wcol = whi[6] if y == 18 else yel[5]
            elif dist < 2.6:
                wcol = org[5] if not is_right_facet else org[4]
            elif dist < 4.2:
                wcol = aka[7] if not is_right_facet else cha[7]
            elif dist < 6.0:
                wcol = cha[7] if not is_right_facet else cha[6]
            else:
                wcol = yel[4] if not is_right_facet else cha[5]
            c.px(x, y, wcol)

    # Crisp black-lacquer vertical facet mullions & delicate horizontal kumiko lattice bars
    for rx, rcol in ((2, kur[2]), (5, kur[3]), (10, kur[1]), (13, kur[0])):
        c.vline(rx, 7, 25, rcol)
    for ky in (12, 16, 20):
        for kx in (3, 4, 6, 7, 8, 9, 11, 12):
            c.px(kx, ky, dwd[3] if 6 <= kx <= 9 else dwd[2])

    # Subtle interior oil saucer silhouette visible behind lower front washi at y=19..20
    c.hline(7, 8, 19, org[4])

    # Bottom hexagonal cage sill & golden corner fittings (y=25..26)
    c.hline(2, 13, 25, kur[3])
    c.hline(3, 12, 26, kur[0])
    c.px(3, 25, cha[6])
    c.px(12, 25, cha[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-cas-chab (4x2 = 64x32, Class A)
# 장군 회의용 흑칠 낮은 상·부채·두루마리
# Long lacquered war-council low table spread with tactical scroll and iron war fan.
# ---------------------------------------------------------------------------
def make_cas_chab() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ink = R["ink"]
    mapl = R["maple"]
    red = R["red"]
    nav = R["navy"]
    til = R["tile"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath long war-council low table
    c.rect(3, 27, 60, 29, asp[0])
    c.hline(6, 57, 30, asp[1])

    # --- 1) Wide 3/4 Glossy Black-and-Vermilion Lacquered Tabletop (x=2..61, y=5..20) ---
    c.rect(2, 5, 61, 20, kur[0])
    c.px(2, 5, None)
    c.px(61, 5, None)
    # Outer mitered glossy black urushi bezel (x=3..60, y=6..18)
    c.rect(3, 6, 60, 18, kur[2])
    c.hline(3, 54, 6, kur[4])       # sunlit rear-left lacquer edge
    c.vline(3, 6, 18, kur[4])
    c.vline(60, 6, 18, kur[1])
    # Engraved golden kanagu corner mounts at all 4 tabletop corners
    for gx0, gy0 in ((3, 6), (58, 6), (3, 17), (58, 17)):
        c.rect(gx0, gy0, gx0 + 2, gy0 + 1, cha[6])
        c.px(gx0, gy0, org[5])

    # Vermilion shu-nuri lacquer inner pinstripe & deep mirror-black tabletop field
    c.frame(5, 7, 58, 17, mapl[3])
    c.rect(6, 8, 57, 16, kur[1])
    # Subtle diagonal mirror-lacquer sheen across left tabletop
    for sx in range(7, 14):
        c.px(sx, 8 + (sx - 7) // 2, kur[2])

    # Crisp sunlit front tabletop thickness & gold maki-e molding (y=18..20)
    c.hline(3, 60, 18, kur[5])
    c.hline(3, 60, 19, cha[6])
    c.hline(3, 60, 20, kur[0])

    # --- 2) Front Scalloped Kozama Apron & Curved Cabriole Legs (y=21..28) ---
    c.rect(5, 21, 58, 23, kur[1])
    c.hline(6, 57, 21, kur[2])
    # Three golden clan mon emblems along front apron
    for mx in (16, 31, 47):
        c.rect(mx, 21, mx + 1, 22, org[4])
        c.px(mx, 21, cha[7])

    # Open under-table clearance with recessed rear leg hints & sturdy curved outer cabriole legs
    # Rear legs in 3/4 depth
    c.rect(10, 24, 12, 26, kur[0])
    c.rect(51, 24, 53, 26, kur[0])
    # Center sculpted trestle bracket
    c.rect(29, 24, 34, 26, kur[0])
    c.hline(30, 33, 24, cha[5])
    # Front-left curved cabriole leg (x=4..8, y=21..28)
    c.rect(4, 21, 7, 28, kur[0])
    c.vline(5, 21, 27, kur[4])
    c.vline(6, 21, 27, kur[2])
    c.hline(4, 7, 28, cha[6])
    # Front-right curved cabriole leg (x=56..59, y=21..28)
    c.rect(56, 21, 59, 28, kur[0])
    c.vline(57, 21, 27, kur[3])
    c.vline(58, 21, 27, kur[1])
    c.hline(56, 59, 28, cha[5])

    # --- 3) Tactical Castle-Siege Emaki Map Scroll on Center-Left Tabletop (x=10..37, y=7..16) ---
    # Left vermilion-and-gold roller spindle (x=10..11, y=7..16)
    c.rect(10, 8, 11, 15, mapl[2])
    c.px(10, 7, cha[7])
    c.px(10, 16, cha[6])
    # Open washi parchment tactical map sheet (x=12..34, y=8..15)
    c.rect(12, 8, 34, 15, yel[5])
    c.hline(12, 34, 8, crm[6])
    c.hline(12, 34, 15, yel[3])
    # Right half-rolled scroll cylinder showing spiral edge (x=35..37, y=7..16)
    c.rect(35, 7, 37, 16, yel[4])
    c.vline(35, 7, 15, crm[6])
    c.vline(37, 7, 15, cha[5])
    c.px(36, 16, ink[1])            # spiral roll core at bottom end

    # Painted tactical siege details on the open scroll:
    # Meandering blue castle moat / river across map
    for rx, ry in ((14, 14), (15, 13), (16, 13), (17, 12), (18, 12), (19, 11), (20, 11), (21, 10), (22, 9)):
        c.px(rx, ry, til[4])
    # Central Honmaru Castle Keep box (x=23..26, y=10..12)
    c.frame(23, 10, 26, 12, ink[0])
    c.rect(24, 11, 25, 11, whi[6])
    # Sumi-ink mountain ridges at top-left & right
    for mx, my in ((14, 9), (15, 9), (15, 10), (30, 9), (31, 9), (31, 10), (32, 10)):
        c.px(mx, my, ink[1])
    # Crimson & Indigo Lacquered Clan Troop Formation Tokens surrounding the keep!
    for tx, ty in ((19, 13), (21, 14), (25, 14)):
        c.px(tx, ty, red[3])        # attacking red army tokens
    for tx, ty in ((28, 11), (29, 13)):
        c.px(tx, ty, nav[3])        # defending indigo army tokens

    # --- 4) Partially Spread Iron-Ribbed Samurai War Fan (Tessen/Gunsen, x=40..49, y=9..16) ---
    # Fanned crimson-and-gold paper wedge (x=41..49, y=9..14)
    fan_pts = [
        (43, 9, cha[7]), (44, 9, red[3]), (45, 9, red[3]), (46, 9, cha[7]),
        (42, 10, red[4]), (43, 10, red[3]), (44, 10, org[5]), (45, 10, yel[5]), (46, 10, red[3]), (47, 10, red[2]),
        (42, 11, red[3]), (43, 11, org[5]), (44, 11, yel[5]), (45, 11, org[5]), (46, 11, red[3]), (47, 11, red[2]), (48, 11, cha[6]),
        (42, 12, cha[6]), (43, 12, red[3]), (44, 12, org[5]), (45, 12, red[3]), (46, 12, cha[6]), (47, 12, red[2]), (48, 12, stl[3]),
        (41, 13, stl[5]), (42, 13, cha[6]), (43, 13, cha[5]), (44, 13, cha[6]), (45, 13, stl[4]), (46, 13, stl[3]),
    ]
    for fx, fy, fc in fan_pts:
        c.px(fx, fy, fc)
    # Heavy forged iron outer tessen guard ribs converging to golden pivot pin at (41, 15)
    c.line(41, 15, 42, 9, stl[5])
    c.line(41, 15, 48, 13, stl[3])
    c.px(41, 15, cha[7])            # golden kaname pivot rivet
    c.px(40, 15, red[3])            # tiny crimson silk wrist tassel

    # --- 5) Black-Lacquer Suzuri-bako Inkstone Box & Calligraphy Brush on Right (x=51..56, y=8..15) ---
    c.rect(51, 8, 55, 14, kur[0])
    c.frame(51, 8, 55, 14, cha[5])
    c.rect(52, 9, 54, 11, ink[0])   # wet sumi ink pool
    c.px(52, 9, kur[4])             # wet ink glint
    c.px(53, 13, org[4])            # tiny copper water dropper (suiteki)
    # Slender bamboo calligraphy brush resting beside inkstone (x=56, y=8..15)
    c.vline(56, 8, 13, cha[6])
    c.px(56, 14, whi[6])            # white goat-hair brush tip
    c.px(56, 15, ink[0])            # ink-dipped tip point

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-cas-toko (3x3 = 48x48, Class A)
# 도코노마 족자·생화(이케바나) 단상
# Recessed wooden tokonoma alcove centerpiece with ink calligraphy scroll and plum vase.
# ---------------------------------------------------------------------------
def make_cas_toko() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    flw = R["floorwood"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    ink = R["ink"]
    kin = R["kinari"]
    crm = R["cream"]
    whi = R["white"]
    mid = R["midori"]
    yel = R["yellow"]
    nav = R["navy"]
    til = R["tile"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow beneath tokonoma alcove dais
    c.rect(2, 44, 45, 46, asp[0])
    c.hline(4, 43, 47, asp[1])

    # --- 1) Recessed Juraku Sand-Plaster Alcove Back Wall (x=6..39, y=8..31) ---
    c.rect(6, 8, 39, 31, kin[3])
    for y in range(8, 32):
        for x in range(6, 40):
            # Realistic 3/4 recessed shadow cast by overhanging otoshigake beam & left pillar!
            if y <= 9 or x <= 8:
                c.px(x, y, kin[1])
            elif y == 10 or x == 9:
                c.px(x, y, kin[2])
            elif (x * 3 + y * 5) % 11 == 0:
                c.px(x, y, crm[4])
            elif (x + y * 2) % 9 == 0:
                c.px(x, y, kin[2])

    # --- 2) Architectural 3/4 Timber Header, Left Pillar & Natural Gnarled Toko-bashira Post ---
    # 3/4 Top Hinoki Header & Otoshigake upper lintel (x=2..45, y=2..8)
    c.rect(2, 2, 45, 8, dwd[0])
    c.px(2, 2, None)
    c.px(45, 2, None)
    c.rect(3, 3, 44, 5, flw[3])     # visible 3/4 top timber plane
    c.hline(3, 40, 3, flw[5])
    c.hline(3, 44, 5, ced[5])       # sunlit top-front edge
    c.rect(3, 6, 44, 7, flw[2])     # front otoshigake beam face
    c.hline(6, 40, 8, dwd[0])

    # Left Squared Hinoki Pillar (x=2..6, y=5..43)
    c.rect(2, 5, 6, 43, dwd[0])
    c.vline(3, 6, 42, ced[5])       # lit left bevel
    c.rect(4, 6, 5, 42, flw[3])

    # Right Signature Natural Polished Cedar Trunk Toko-bashira (床柱, x=40..45, y=5..43)
    c.rect(40, 5, 45, 43, dwd[0])
    for ty in range(6, 43):
        # Organic subtle trunk taper & natural polished kitayama-sugi wood grain/knots
        c.px(41, ty, wod[5] if ty % 7 != 0 else wod[3])
        c.px(42, ty, flw[3] if (ty + 2) % 6 != 0 else wod[4])
        c.px(43, ty, wod[3])
        c.px(44, ty, wod[2])
    # Natural polished wood knot whorls on the toko-bashira
    for ky in (15, 28):
        c.px(42, ky, dwd[2])
        c.px(43, ky, wod[4])

    # --- 3) Elevated 3/4 Tatami-doko Alcove Deck & Glossy Black Toko-gamachi Sill (y=31..44) ---
    # Rear brocade border strip against back wall
    c.hline(7, 39, 31, nav[1])
    # 3/4 Woven alcove tatami top plane (x=7..39, y=32..37)
    c.rect(7, 32, 39, 37, mid[6])
    for ty in range(32, 38):
        if ty % 2 == 1:
            c.hline(7, 39, ty, mid[5])
    c.hline(7, 39, 37, mid[7])

    # Glossy black-lacquered Toko-gamachi front timber sill beam (x=2..45, y=38..43)
    c.rect(2, 38, 45, 43, kur[0])
    c.hline(3, 44, 38, kur[5])      # razor-crisp glossy urushi highlight
    c.hline(3, 44, 39, kur[3])
    c.rect(4, 40, 43, 42, kur[1])
    # Engraved golden end-caps on toko-gamachi sill
    c.rect(3, 38, 4, 40, cha[6])
    c.px(3, 38, org[5])
    c.rect(43, 38, 44, 40, cha[5])

    # --- 4) Hanging Kakejiku Sumi-Ink Calligraphy Scroll on Back Wall (x=11..25, y=9..29) ---
    # Golden hanging cord & bamboo wall peg at (18, 9)
    c.px(18, 9, org[5])
    c.px(17, 10, cha[6])
    c.px(19, 10, cha[6])
    # Top rod (x=11..25, y=11) & wider ivory-tipped bottom Jikusaki roller rod (x=10..26, y=28)
    c.hline(11, 25, 11, kur[1])
    c.hline(10, 26, 28, kur[1])
    c.px(10, 28, whi[6])            # left ivory roller tip
    c.px(26, 28, whi[5])            # right ivory roller tip
    # Soft wall shadow cast to bottom-right of hanging scroll
    c.vline(26, 12, 27, kin[1])
    c.hline(12, 26, 29, kin[1])

    # Celadon-and-gold silk brocade kakejiku mounting (x=12..24, y=12..27)
    c.rect(12, 12, 24, 27, mid[3])
    c.frame(12, 12, 24, 27, mid[2])
    # Twin vertical golden futai wind-strips hanging from top bar
    c.vline(15, 12, 14, cha[6])
    c.vline(21, 12, 14, cha[6])

    # Inner white washi calligraphy paper (x=14..22, y=15..25)
    c.rect(14, 15, 22, 25, crm[6])
    c.hline(14, 21, 15, whi[6])
    # Expressive vertical Zen sumi-ink kanji brushwork down center + tiny red hanko seal
    kanji_pts = [
        (16, 16, ink[0]), (17, 16, ink[0]), (18, 16, ink[0]), (19, 16, ink[1]),
        (18, 17, ink[0]), (17, 18, ink[0]), (18, 18, ink[0]), (19, 18, ink[0]),
        (16, 19, ink[1]), (20, 19, ink[1]),
        (17, 21, ink[0]), (18, 21, ink[0]), (19, 21, ink[1]),
        (18, 22, ink[0]), (16, 23, ink[1]), (18, 23, ink[0]), (20, 23, ink[1]),
        (18, 24, ink[0]),
    ]
    for kx, ky, kc in kanji_pts:
        c.px(kx, ky, kc)
    c.px(15, 24, red[3])            # vermilion artist hanko seal

    # --- 5) Ikebana Red-and-White Plum Blossom Arrangement on Right Dais (x=27..38, y=17..36) ---
    # Tatami shadow & glossy black-vermilion lacquered display board (aita, x=28..37, y=35..36)
    c.hline(29, 38, 37, mid[4])
    c.hline(28, 37, 35, kur[4])
    c.hline(28, 37, 36, mapl[2])

    # Glazed cobalt-blue ceramic hanaire flower vase (x=30..35, y=28..34)
    c.rect(31, 28, 34, 29, til[1])
    c.hline(31, 34, 28, blu[4])     # glazed rim
    c.ellipse(32.5, 31.8, 3.0, 2.8, blu[1])
    c.ellipse(32.3, 31.6, 2.2, 2.1, blu[3])
    c.px(31, 30, whi[6])            # crisp porcelain specular highlight
    c.px(31, 31, blu[5])

    # Asymmetrical Rikka/Ikebana gnarled dark plum branches (ume) + pink/white blossoms
    branches = [
        (32, 27), (32, 26), (31, 25), (30, 23), (29, 21), (28, 19), (28, 18),
        (33, 26), (34, 25), (35, 24), (36, 23), (37, 22),
        (31, 24), (32, 22), (33, 20),
    ]
    for bx, by in branches:
        c.px(bx, by, dwd[1])

    # Vibrant crimson-pink & white 5-petal ume plum blossoms + tender green spring buds
    blossoms = [
        (27, 18, pnk[4]), (28, 17, whi[6]), (29, 18, pnk[5]),
        (29, 20, red[3]), (30, 20, pnk[5]),
        (32, 19, whi[6]), (33, 19, pnk[4]), (34, 20, pnk[5]),
        (36, 21, pnk[5]), (37, 21, whi[6]), (38, 22, pnk[4]),
        (34, 23, red[3]), (35, 23, pnk[4]),
        (30, 22, mid[5]), (35, 25, mid[5]),  # fresh green buds
    ]
    for fx, fy, fc in blossoms:
        c.px(fx, fy, fc)

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-cas-tatm (4x2 = 64x32, Class C, decal=True)
# 금색 비단 테두리 상급 다다미 매트(바닥)
# Walkable woven pale-green palace tatami mats trimmed with brocade indigo-gold borders.
# ---------------------------------------------------------------------------
def make_cas_tatm() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    mid = R["midori"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    cha = R["cha"]
    org = R["orange"]

    # Class C flat walkable floor decal: NO external drop shadow, calm low-contrast rush weave!
    # 4 paired 2:1 palace tatami mats (top-left, top-right, bottom-left, bottom-right) inside x=1..62, y=1..30
    c.rect(1, 1, 62, 30, nav[1])

    # Helper to weave an authentic calm low-contrast pale-green igusa tatami rush panel
    def fill_igusa_panel(x0: int, y0: int, x1: int, y1: int, grain_phase: int) -> None:
        # Subtle 1-step woven rush stitch line adjacent to the brocade border
        c.rect(x0, y0, x1, y1, mid[6])
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Fine horizontal woven igusa reed courses (calm figure-ground contrast!)
                if y == y0:
                    col = mid[7] if (x + grain_phase) % 4 != 0 else mid[6]
                elif y == y1:
                    col = mid[5]
                elif (y + grain_phase) % 2 == 1:
                    col = mid[5] if (x + y * 3) % 6 == 0 else mid[6]
                else:
                    col = yel[4] if (x * 3 + y + grain_phase) % 11 == 0 else (
                        mid[7] if (x + y) % 5 == 0 else mid[6]
                    )
                c.px(x, y, col)

    # Four 2:1 palace tatami rush fields:
    # Left pair (x=4..30) and Right pair (x=33..59), Upper row (y=4..13) and Lower row (y=18..27)
    fill_igusa_panel(4, 4, 30, 13, 0)
    fill_igusa_panel(33, 4, 59, 13, 1)
    fill_igusa_panel(4, 18, 30, 27, 1)
    fill_igusa_panel(33, 18, 59, 27, 0)

    # Crisp folded vertical center rush-end joint between left & right mats (x=31..32)
    for y in list(range(4, 14)) + list(range(18, 28)):
        c.px(31, y, mid[4])
        c.px(32, y, mid[7] if y % 2 == 0 else mid[6])

    # --- Royal Indigo-and-Gold Brocade Korai-beri Borders (高麗縁) ---
    # Horizontal brocade ribbons: top (y=1..3), center double-mat seam (y=14..17), bottom (y=28..30)
    def paint_h_brocade(y_top: int, y_bot: int) -> None:
        for x in range(1, 63):
            if x in (31, 32):
                # Subtle vertical mat-division seam across brocade
                for yy in range(y_top, y_bot + 1):
                    c.px(x, yy, nav[0] if x == 31 else nav[2])
                continue
            m = (x - 4) % 6
            for yy in range(y_top, y_bot + 1):
                if yy in (y_top, y_bot):
                    c.px(x, yy, cha[5] if m in (1, 2, 3) else nav[1])
                else:
                    # Repeating golden chrysanthemum-diamond crest inside indigo silk ribbon
                    if m == 2:
                        c.px(x, yy, cha[7])
                    elif m in (1, 3):
                        c.px(x, yy, org[4])
                    elif m == 0:
                        c.px(x, yy, blu[2])
                    else:
                        c.px(x, yy, nav[2])

    paint_h_brocade(1, 3)
    # Center back-to-back double brocade border (y=14..15 upper mat bottom heri + y=16..17 lower mat top heri)
    for x in range(1, 63):
        if x in (31, 32):
            c.vline(x, 14, 17, nav[0] if x == 31 else nav[2])
            continue
        m = (x - 4) % 6
        c.px(x, 14, cha[6] if m == 2 else (org[4] if m in (1, 3) else nav[2]))
        c.px(x, 15, nav[0])         # crisp center meeting seam between upper & lower mats!
        c.px(x, 16, nav[1])
        c.px(x, 17, cha[6] if m == 5 else (org[4] if m in (4, 0) else nav[2]))
    paint_h_brocade(28, 30)

    # Vertical outer palace brocade trim on left (x=1..3) and right (x=60..62)
    for y in range(1, 31):
        if y in (15, 16):
            c.hline(1, 3, y, nav[0] if y == 15 else nav[1])
            c.hline(60, 62, y, nav[0] if y == 15 else nav[1])
            continue
        m = (y - 3) % 5
        mid_col = cha[7] if m == 2 else (org[4] if m in (1, 3) else nav[2])
        edge_col = cha[5] if m in (1, 2, 3) else nav[1]
        c.px(1, y, nav[1])
        c.px(2, y, mid_col)
        c.px(3, y, edge_col)
        c.px(60, y, edge_col)
        c.px(61, y, mid_col)
        c.px(62, y, nav[1])

    # Four ornate gold-brocade corner squares at outer corners
    for cx0, cy0 in ((1, 1), (60, 1), (1, 28), (60, 28)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, nav[1])
        c.px(cx0 + 1, cy0 + 1, cha[7])
        c.px(cx0 + 1, cy0, org[4])
        c.px(cx0, cy0 + 1, org[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-cas-thrn", 3, 3, "Class A", make_cas_thrn),
    ("se-w01-cas-byob", 4, 3, "Class A", make_cas_byob),
    ("se-w01-cas-armr", 2, 3, "Class A", make_cas_armr),
    ("se-w01-cas-swd", 3, 2, "Class A", make_cas_swd),
    ("se-w01-cas-fusu", 4, 3, "Class A", make_cas_fusu),
    ("se-w01-cas-braz", 2, 2, "Class A", make_cas_braz),
    ("se-w01-cas-lamp", 1, 3, "Class A", make_cas_lamp),
    ("se-w01-cas-chab", 4, 2, "Class A", make_cas_chab),
    ("se-w01-cas-toko", 3, 3, "Class A", make_cas_toko),
    ("se-w01-cas-tatm", 4, 2, "Class C (decal)", make_cas_tatm),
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
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b01 Tenshukaku Daimyo Audience Hall (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w01-", "")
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
