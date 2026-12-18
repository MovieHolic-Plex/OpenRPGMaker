#!/usr/bin/env python3
"""1-Pass pixel-art generator for WL05 batch wl05_b05.

World: wasteland_ruins / Pack: wl05_convoy_oasis_radio_arena / Batch: wl05_b05
Title: 황무지 지하 벙커·교역 주점·물물교환대·의료 텐트 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w05-bnk-bar (4x2 = 64x32, Class B)
# Improvised wasteland saloon bar topped with a battered turquoise car hood,
# bottles, and lantern.
# ---------------------------------------------------------------------------
def make_bnk_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    tel = R["teal"]
    gls = R["glass"]
    grn = R["green"]
    aka = R["aka"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(32.0, 28.5, 28.5, 2.4, R["ink"][1])

    # --- Saloon Bar Front Base: Corrugated Iron + Vintage Car Grille & Chrome Bumper (y=17..28) ---
    for gx in range(5, 59):
        rib = (gx - 5) % 3
        c.vline(gx, 17, 27, ibu[4] if rib == 0 else (stl[2] if rib == 1 else kur[2]))
    # Central salvaged vintage car chrome radiator grille & twin dead headlights (x=18..45, y=19..25)
    c.rect(18, 19, 45, 25, kur[1])
    c.frame(18, 19, 45, 25, ibu[5])
    for vx in range(23, 41, 2):
        c.vline(vx, 20, 24, ibu[6])
    c.ellipse(20.5, 22.0, 1.8, 1.8, gls[4])
    c.ellipse(42.5, 22.0, 1.8, 1.8, gls[4])
    # Heavy chrome car bumper rail acting as bar foot-rail along bottom (x=4..59, y=25..27)
    c.rect(4, 25, 59, 27, stl[4])
    c.hline(5, 58, 25, ibu[7])
    c.rect(15, 24, 17, 27, ibu[6])  # chrome bumperette guard left
    c.rect(46, 24, 48, 27, ibu[6])  # chrome bumperette guard right

    # --- 3/4 Top Counter Plane: Battered Vintage Turquoise Car Hood (x=3..60, y=9..17) ---
    c.poly([(7, 9), (57, 9), (60, 16), (3, 16)], tel[3])
    c.hline(7, 57, 9, tel[5])
    c.hline(6, 58, 10, tel[4])
    # Sculpted classic car-hood center chrome spear & side character ridges!
    c.vline(31, 9, 16, ibu[7])
    c.vline(32, 9, 16, tel[2])
    c.line(15, 9, 12, 16, tel[4])
    c.line(48, 9, 51, 16, tel[2])
    # Oxidized rust-brown patches & front rolled turquoise hood lip (y=16..17)
    c.rect(20, 11, 26, 14, cha[4])
    c.px(22, 12, cha[5])
    c.rect(41, 13, 46, 15, cha[3])
    c.hline(3, 60, 16, tel[4])
    c.hline(3, 60, 17, tel[1])

    # --- Saloon Countertop Props: Liquor Bottles, Tin Mugs & Glowing Oil Lantern ---
    # Green & Amber Wasteland Liquor Bottles on Left (x=10..18, y=4..13)
    c.rect(10, 7, 12, 12, grn[3])
    c.vline(10, 7, 12, grn[5])
    c.px(11, 5, grn[4])
    c.px(11, 6, grn[3])
    c.px(11, 4, red[4])  # red bottle wax seal
    c.rect(14, 8, 16, 13, cha[5])
    c.px(15, 6, cha[6])
    c.px(15, 7, cha[5])
    # Two dented tin shot mugs in center-right (x=35..40, y=10..14)
    c.rect(35, 11, 37, 14, ibu[5])
    c.px(35, 11, ibu[7])
    c.rect(39, 12, 41, 14, ibu[4])

    # Hurricane Saloon Oil Lantern on Right End of Bar (x=50..55, y=4..13)
    c.rect(50, 5, 54, 13, red[2])
    c.hline(50, 54, 5, red[4])
    c.px(52, 4, ibu[6])

    c.outline_silhouette(ink)

    # Warm glowing saloon lantern glass flame core AFTER outline_silhouette!
    c.rect(51, 7, 53, 11, aka[6])
    c.rect(51, 8, 52, 10, aka[7])
    c.px(52, 9, yel[5])
    return c


# ---------------------------------------------------------------------------
# 2. wl-w05-bnk-dor (3x3 = 48x48, Class B)
# Heavy weathered yellow-and-slate steel bunker blast door with central spoked
# locking wheel.
# ---------------------------------------------------------------------------
def make_bnk_dor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(24.0, 44.0, 21.0, 2.4, R["ink"][1])

    # --- Massive Reinforced Concrete & Steel Bulkhead Frame (x=4..43, y=4..43) ---
    # 3/4 Top Lintel Slab Plane (y=4..8)
    c.poly([(7, 4), (40, 4), (43, 8), (4, 8)], con[4])
    c.hline(7, 40, 4, con[5])
    # Front Bulkhead Jamb Columns & Threshold Sill
    c.rect(4, 8, 43, 43, con[2])
    c.vline(4, 8, 43, con[4])
    # Diagonal yellow/dark hazard warning stripes across bottom threshold sill (y=40..43)
    for sx in range(6, 42):
        for sy in range(40, 43):
            c.px(sx, sy, cha[6] if ((sx + sy) // 2) % 2 == 0 else kur[1])

    # Recessed Armor-Steel Blast Door Leaf (x=9..38, y=9..39)
    c.rect(9, 9, 38, 39, kur[0])
    c.rect(10, 10, 37, 39, stl[2])
    c.hline(10, 37, 10, ibu[5])
    c.vline(10, 10, 39, stl[4])
    # Twin massive cylindrical steel barrel hinges welded on left jamb (x=7..11, y=14..20 & 29..35)
    for hy in (14, 29):
        c.rect(7, hy, 11, hy + 6, stl[4])
        c.vline(8, hy, hy + 6, ibu[6])
        c.hline(7, 11, hy + 3, kur[2])
    # Heavy horizontal sliding locking dogs on right edge (x=35..40)
    for ly in (16, 31):
        c.rect(35, ly, 40, ly + 3, ibu[5])
        c.hline(35, 40, ly, ibu[7])

    # Weathered Vault Yellow Identification Band & Radiation Trefoil Mark Across Door (y=13..20)
    c.rect(12, 13, 35, 19, cha[6])
    c.hline(12, 35, 13, aka[7])
    c.rect(28, 14, 33, 18, cha[4])  # rust patch over yellow paint
    # Dark radiation trefoil emblem stenciled on upper-left of yellow stripe (x=14..18, y=14..18)
    c.px(15, 15, kur[0])
    c.px(17, 15, kur[0])
    c.px(16, 16, aka[7])
    c.px(16, 18, kur[0])

    # --- Central Spoked Circular Steel Locking Handwheel (cx=24, cy=27, r=6) ---
    # Drop shadow cast onto blast door face behind wheel
    c.ellipse_ring(25.0, 28.0, 5.8, 5.8, kur[0], steps=36)
    # 4 crossed wheel spokes + outer rim + red-painted center hub cap
    c.hline(18, 30, 27, stl[4])
    c.vline(24, 21, 33, stl[4])
    c.line(20, 23, 28, 31, stl[3])
    c.line(28, 23, 20, 31, stl[3])
    c.ellipse_ring(24.0, 27.0, 5.8, 5.8, ibu[6], steps=40)
    c.ellipse_ring(23.7, 26.7, 5.2, 5.2, stl[4], steps=36)
    c.ellipse(24.0, 27.0, 2.0, 2.0, red[3])
    c.px(23, 26, red[5])

    c.outline_silhouette(ink)

    # Small red sealed-status light above blast door lintel AFTER outline_silhouette
    c.rect(23, 6, 25, 7, red[4])
    c.px(24, 6, aka[7])
    return c


# ---------------------------------------------------------------------------
# 3. wl-w05-bnk-med (3x2 = 48x32, Class B)
# Patched canvas field-medic cot beside an IV pole, rusted red-cross kit, and
# surgical lamp.
# ---------------------------------------------------------------------------
def make_bnk_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    wht = R["white"]
    red = R["red"]
    gls = R["glass"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 20.5, 2.4, R["ink"][1])

    # --- Left: Chrome IV Drip Pole & Clear Cyan Saline Bag (x=3..9, y=2..28) ---
    c.line(6, 25, 3, 28, stl[4])
    c.line(6, 25, 9, 28, stl[3])
    c.vline(6, 3, 26, ibu[6])
    c.hline(4, 8, 3, ibu[7])  # top IV hooks
    # Translucent cyan saline bag + thin tubing trailing to cot
    c.rect(3, 5, 5, 10, gls[5])
    c.vline(3, 5, 9, wht[6])
    c.line(4, 11, 10, 17, gls[4])

    # --- Center: Folding X-Legged Patched Canvas Field-Medic Cot (x=9..38, y=13..28) ---
    # Wooden/steel X-scissor legs at left, middle, right (y=20..28)
    for lx in (11, 23, 34):
        c.line(lx, 20, lx + 3, 27, ced[3])
        c.line(lx + 3, 20, lx, 27, wod[2])
    # 3/4 Stretched Olive-Tan Canvas Cot Surface (x=9..38, y=13..20)
    c.poly([(11, 13), (37, 13), (39, 19), (9, 19)], yel[3])
    c.hline(11, 37, 13, ibu[5])  # cot side pole back
    c.hline(9, 39, 19, ced[4])   # cot side pole front
    # Bleached white field pillow on left head of cot (x=11..16, y=13..18)
    c.poly([(12, 13), (16, 13), (15, 18), (10, 18)], wht[5])
    c.hline(12, 15, 13, wht[6])
    # Folded olive-drab medical blanket with stitched gray patch & red cross mark (x=21..37)
    c.poly([(22, 13), (37, 13), (38, 19), (21, 19)], mid[3])
    c.hline(22, 37, 14, mid[4])
    c.rect(28, 15, 33, 18, yel[4])  # stitched patch

    # --- Under-Cot Foreground: White-and-Red-Cross Steel Medkit Box (x=15..23, y=22..28) ---
    c.rect(15, 22, 23, 28, wht[4])
    c.hline(15, 23, 22, wht[6])
    c.rect(15, 22, 16, 28, cha[3])  # rusted corner on medkit
    # Crisp red cross emblem on front of medkit!
    c.hline(18, 20, 25, red[4])
    c.vline(19, 24, 26, red[4])

    # --- Right: Articulated Gooseneck Surgical Exam Lamp (x=39..45, y=4..28) ---
    c.hline(39, 44, 27, stl[4])
    c.vline(42, 10, 27, ibu[5])
    c.line(42, 10, 39, 5, ibu[6])  # curved gooseneck arm leaning over cot
    c.poly([(36, 6), (40, 4), (41, 8), (37, 9)], stl[4])  # domed reflector hood

    c.outline_silhouette(ink)

    # Bright warm-white surgical bulb core under lamp hood AFTER outline_silhouette!
    c.px(37, 7, wht[6])
    c.px(38, 8, yel[5])
    return c


# ---------------------------------------------------------------------------
# 4. wl-w05-bnk-trd (3x2 = 48x32, Class B)
# Scrap-wood barter stall crowded with tin cans, salvaged gears, gas masks,
# and hanging scales.
# ---------------------------------------------------------------------------
def make_bnk_trd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 20.5, 2.4, R["ink"][1])

    # --- Overhead Scrap-Timber Stall Frame & Hanging Brass Balance Scale (y=3..17) ---
    c.vline(6, 3, 17, wod[3])
    c.vline(41, 3, 17, wod[2])
    c.rect(5, 3, 42, 5, wod[4])
    c.hline(5, 42, 3, ced[4])
    # Hanging two-pan brass barter balance scale on left (x=8..16, y=5..14)
    c.vline(12, 5, 8, cha[6])
    c.hline(9, 15, 8, cha[7])
    c.vline(9, 8, 12, cha[5])
    c.vline(15, 8, 12, cha[5])
    c.hline(8, 10, 12, yel[5])   # left brass scale pan
    c.hline(14, 16, 12, yel[5])  # right brass scale pan

    # --- 3/4 Scrap-Plank Barter Countertop & Under-Table Supply Crates (x=4..43, y=14..28) ---
    c.rect(6, 19, 41, 27, dwd[1])
    # Under-counter burlap grain sack & wooden ammo crate
    c.ellipse(13.0, 24.5, 4.2, 3.0, yel[3])
    c.hline(11, 15, 22, yel[4])
    c.rect(24, 21, 36, 27, wod[3])
    c.hline(24, 36, 21, ced[4])
    c.line(25, 22, 35, 26, ced[3])
    # Front timber table legs
    c.rect(5, 18, 7, 28, wod[3])
    c.rect(40, 18, 42, 28, wod[2])
    # 3/4 Plank Tabletop Plane (y=14..18)
    c.poly([(6, 14), (41, 14), (43, 18), (4, 18)], wod[4])
    c.hline(6, 41, 14, ced[5])
    c.hline(4, 43, 18, dwd[2])

    # --- Barter Goods on Table: Olive Gas Mask, Pyramid of Ration Tins & Salvaged Gears! ---
    # 1) Center: Olive-rubber wasteland gas mask with twin glass eyepieces & snout filter (x=18..24, y=10..17)
    c.ellipse(21.0, 13.0, 3.0, 3.0, mid[3])
    c.px(19, 12, gls[5])  # left lens
    c.px(22, 12, gls[5])  # right lens
    c.rect(20, 15, 22, 17, kur[2])  # filter canister snout
    c.px(20, 16, red[3])

    # 2) Right-Center: Pyramid of red & blue tin ration cans (x=26..33, y=10..17)
    for cx_t, col_lbl in ((26, red[3]), (30, blu[3])):
        c.rect(cx_t, 13, cx_t + 2, 16, col_lbl)
        c.hline(cx_t, cx_t + 2, 13, ibu[6])
    c.rect(28, 10, 30, 13, cha[5])
    c.hline(28, 30, 10, ibu[7])

    # 3) Far-Right: Salvaged toothed iron cogwheel & brass wrench (x=35..40, y=11..17)
    c.ellipse(37.5, 14.0, 2.8, 2.8, stl[4])
    c.px(37, 11, ibu[6])
    c.px(40, 14, ibu[6])
    c.px(35, 14, ibu[6])
    c.px(37, 14, kur[0])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. wl-w05-bnk-fir (2x2 = 32x32, Class B)
# Cut oil-drum wasteland campfire glowing warm coals beneath a soot-blackened
# stew pot.
# ---------------------------------------------------------------------------
def make_bnk_fir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    stn = R["stone"]
    ced = R["cedar"]

    # Ground contact shadow & ring of fire-stones at base
    c.ellipse(16.0, 28.0, 12.5, 2.5, R["ink"][1])
    for sx in (5, 24):
        c.rect(sx, 25, sx + 3, 27, stn[2])
        c.hline(sx, sx + 3, 25, stn[4])

    # --- Cut Half Oil-Drum Firebox Base (x=7..24, y=17..28) ---
    for x in range(7, 25):
        t = (x - 7) / 17.0
        col = cha[4] if t < 0.25 else (cha[3] if t < 0.65 else cha[2])
        c.vline(x, 18, 27, col)
    c.hline(7, 24, 23, ibu[4])  # drum hoop rib
    # Draft air holes cut near bottom of half-drum
    for hx in (10, 15, 20):
        c.rect(hx, 24, hx + 1, 25, red[3])
    # Open 3/4 Top Rim of Half-Drum Filled with Burning Coals (y=16..19)
    c.ellipse(15.5, 17.5, 8.8, 2.6, ibu[5])
    c.ellipse(15.5, 17.5, 7.5, 1.8, red[3])

    # Rebar Spit Tripod / Cross-Bars Resting Across Drum Rim
    c.hline(5, 26, 16, stl[3])
    # Two angled meat/mushroom skewers roasting on left rim (x=6..11, y=12..17)
    c.line(6, 13, 11, 17, ibu[6])
    c.rect(8, 14, 9, 15, cha[5])

    # --- Soot-Darkened Iron Camp Stew Pot Simmering Over Coals (x=11..21, y=7..16) ---
    c.ellipse(16.0, 12.5, 5.2, 4.2, kur[1])
    c.ellipse(15.5, 12.0, 4.2, 3.4, kur[2])
    # Wire bail handle arching above pot + wooden soup ladle sticking out right
    c.hline(13, 19, 5, ibu[5])
    c.vline(12, 6, 9, ibu[4])
    c.vline(20, 6, 9, ibu[4])
    c.line(18, 9, 23, 5, ced[4])  # wooden ladle handle
    # Open 3/4 Pot Mouth Brimming with Bubbling Golden-Brown Wasteland Stew!
    c.ellipse(16.0, 9.0, 4.6, 1.8, stl[3])
    c.ellipse(16.0, 9.0, 3.6, 1.2, cha[6])

    c.outline_silhouette(ink)

    # Emissive Glowing Coals, Flame Licks Under Pot & Draft-Hole Embers AFTER outline!
    c.hline(10, 21, 17, red[4])
    c.hline(12, 19, 17, aka[6])
    c.px(11, 16, aka[7])
    c.px(14, 16, yel[5])
    c.px(18, 16, aka[7])
    c.px(20, 16, red[5])
    # Draft hole glow + stew bubble glint
    c.px(10, 25, aka[6])
    c.px(15, 25, aka[7])
    c.px(20, 25, red[4])
    c.px(15, 9, yel[5])
    return c


# ---------------------------------------------------------------------------
# 6. wl-w05-bnk-bed (3x3 = 48x48, Class B)
# Rusted olive steel bunker double bunk bed piled with patched gray blankets
# and ammo box.
# ---------------------------------------------------------------------------
def make_bnk_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mid = R["midori"]
    stn = R["stone"]
    til = R["tile"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 44.0, 20.5, 2.5, R["ink"][1])

    # Rear corner steel posts (3/4 depth: x=8, x=41, y=5..39)
    c.vline(8, 5, 39, mid[2])
    c.vline(41, 5, 39, mid[1])

    # --- Under-Bunk Military Olive Ammo Box & Rolled Gear (y=36..42) ---
    c.rect(12, 37, 22, 42, mid[3])
    c.hline(12, 22, 37, mid[5])
    c.hline(14, 20, 39, yel[4])  # yellow ammo stencil

    # --- Lower Bunk Tier (3/4 Mattress + Patched Blanket, x=6..41, y=26..35) ---
    c.poly([(8, 26), (41, 26), (39, 32), (6, 32)], stn[3])
    # Bleached pillow on left head
    c.poly([(9, 26), (15, 26), (14, 31), (8, 31)], wht[4])
    # Patched blue-slate blanket draped over right two-thirds of lower bunk
    c.poly([(17, 26), (40, 26), (39, 34), (16, 34)], til[3])
    c.hline(17, 40, 27, til[4])
    c.rect(24, 28, 29, 31, cha[4])  # stitched brown patch
    # Steel bed-frame rail under lower mattress (y=33..35)
    c.hline(6, 39, 34, mid[3])
    c.hline(6, 39, 35, kur[2])

    # --- Upper Bunk Tier (3/4 Mattress + Quilted Patched Blanket, x=6..41, y=10..19) ---
    c.poly([(8, 10), (41, 10), (39, 16), (6, 16)], stn[4])
    c.poly([(9, 10), (15, 10), (14, 15), (8, 15)], wht[5])
    c.poly([(17, 10), (40, 10), (39, 18), (16, 18)], stn[2])
    c.hline(17, 40, 11, stn[4])
    # Quilted stitching grid + olive patch on upper blanket
    for qx in range(20, 38, 4):
        c.vline(qx, 11, 16, stn[1])
    c.rect(27, 12, 32, 15, mid[4])
    # Upper safety guardrail & bed-frame rail
    c.hline(15, 33, 8, mid[4])
    c.hline(6, 39, 18, mid[3])
    c.hline(6, 39, 19, cha[3])

    # --- Foreground Olive-and-Rust Corner Posts & Welded Access Ladder (y=6..43) ---
    for px_i in (5, 39):
        c.vline(px_i, 7, 43, mid[4])
        c.vline(px_i + 1, 7, 43, cha[3] if px_i == 39 else mid[2])
        c.px(px_i, 6, ibu[6])  # post cap
    # Headboard crossbars on left end
    c.line(6, 11, 8, 9, mid[4])
    c.line(6, 27, 8, 25, mid[4])

    # Welded vertical bunk ladder on front-right (x=32..37, y=13..43)
    c.vline(32, 13, 43, ibu[5])
    c.vline(37, 13, 43, stl[3])
    for ry in range(17, 41, 5):
        c.hline(33, 36, ry, ibu[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. wl-w05-bnk-lkr (2x3 = 32x48, Class B)
# Dented olive-drab steel vault locker cracked open showing a gas mask,
# crowbar, and ration tins.
# ---------------------------------------------------------------------------
def make_bnk_lkr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    mid = R["midori"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    gls = R["glass"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow
    c.ellipse(16.0, 44.0, 12.5, 2.4, R["ink"][1])

    # --- Twin-Bay Olive-Drab Steel Vault Locker Body (x=5..24, y=6..43) ---
    # 3/4 Top Plane of Locker Cabinet (y=6..9) + dusty cardboard ration box on top!
    c.poly([(7, 6), (23, 6), (24, 9), (5, 9)], mid[4])
    c.hline(7, 23, 6, mid[5])
    c.rect(8, 3, 14, 7, wod[4])
    c.hline(8, 14, 3, ced[4])

    # Left Locker Bay (Closed & Dented, x=5..14, y=10..43)
    c.rect(5, 10, 14, 43, mid[2])
    c.vline(5, 10, 43, mid[4])
    c.vline(14, 10, 43, kur[1])
    # Stamped louver vents top & bottom + yellow vault number tag + rust dent
    for ly in (13, 15, 17, 36, 38):
        c.hline(7, 12, ly, kur[1])
    c.rect(8, 20, 11, 22, yel[4])
    c.px(12, 26, ibu[6])  # chrome latch handle
    c.rect(6, 29, 10, 33, cha[3])  # dented rust patch

    # --- Right Locker Bay (Swung Open Revealing Survival Gear Inside! x=15..23, y=10..43) ---
    c.rect(15, 10, 23, 42, kur[0])  # deep dark locker interior
    c.hline(15, 23, 21, stl[3])     # upper shelf divider
    c.hline(15, 23, 33, stl[3])     # lower shelf divider

    # 1) Top Shelf Gear: Olive Gas Mask with Cyan Lens & Canister (x=16..21, y=13..20)
    c.ellipse(18.5, 16.0, 2.5, 2.5, mid[4])
    c.px(17, 15, gls[6])
    c.px(20, 15, gls[6])
    c.rect(18, 18, 19, 20, stl[4])

    # 2) Middle Compartment Gear: Iconic Red Steel Crowbar Leaning Diagonally (x=16..21, y=22..32)
    c.line(17, 32, 20, 23, red[4])
    c.hline(19, 21, 23, ibu[7])  # curved pry-hook tip!

    # 3) Bottom Compartment Gear: Stacked Blue & Tin Ration Cans (x=16..22, y=35..41)
    c.rect(16, 37, 18, 41, blu[4])
    c.hline(16, 18, 37, ibu[6])
    c.rect(19, 38, 21, 41, yel[4])
    c.hline(19, 21, 38, ibu[6])

    # Swung-Open Right Locker Door Projecting Forward-Right at 3/4 Angle (x=23..28, y=10..44)
    c.poly([(23, 10), (28, 12), (28, 44), (23, 42)], mid[3])
    c.vline(28, 12, 44, mid[4])
    for ly in (15, 17, 19):
        c.line(24, ly, 27, ly + 1, kur[1])
    c.px(24, 27, ibu[6])  # inner latch hook

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. wl-w05-bnk-fil (3x2 = 48x32, Class B)
# Boxy industrial gray bunker air-scrubber machine with spinning fan grille
# and glowing green gauge.
# ---------------------------------------------------------------------------
def make_bnk_fil() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    grn = R["green"]
    fol = R["foliage"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(24.0, 28.5, 20.5, 2.4, R["ink"][1])

    # --- Left: Ribbed Cylindrical HEPA Filter Canister Drum (x=4..15, y=8..27) ---
    c.rect(5, 10, 15, 27, stl[2])
    c.vline(6, 10, 27, ibu[5])
    c.vline(7, 10, 27, stl[4])
    c.ellipse(10.0, 10.0, 5.2, 2.0, ibu[5])
    # Pleated HEPA filter cartridge bands & hazard clamp straps
    for hy in (14, 19, 24):
        c.hline(5, 15, hy, cha[5])
    c.rect(7, 15, 13, 18, wht[4])  # white pleated HEPA mesh window
    for px_f in range(8, 13, 2):
        c.vline(px_f, 15, 18, stl[2])

    # --- Center & Right: Boxy 3/4 Industrial Air-Scrubber Cabinet (x=15..43, y=6..27) ---
    # 3/4 Top Cabinet Plane + Top Galvanized Exhaust Duct Flange (y=3..11)
    c.poly([(17, 7), (41, 7), (43, 11), (15, 11)], stl[4])
    c.hline(17, 41, 7, ibu[6])
    # Top round duct collar on upper-right
    c.rect(31, 4, 38, 8, ibu[4])
    c.ellipse(34.5, 4.0, 3.8, 1.4, kur[1])
    c.hline(32, 37, 5, ibu[6])

    # Front Cabinet Elevation (x=15..43, y=11..27)
    c.rect(15, 11, 43, 27, stl[2])
    c.hline(15, 43, 11, ibu[5])
    c.rect(15, 25, 43, 27, kur[2])  # heavy bolted base plinth

    # Large Circular Wire-Caged Intake Fan Grille (cx=24, cy=19, r=6)
    c.ellipse(24.0, 19.0, 6.2, 6.2, kur[0])
    # Curved internal turbine fan blades
    c.line(20, 16, 28, 22, stl[4])
    c.line(21, 23, 27, 15, stl[4])
    c.hline(19, 29, 19, stl[3])
    c.vline(24, 14, 24, ibu[4])
    c.ellipse_ring(24.0, 19.0, 6.0, 6.0, ibu[5], steps=36)
    c.ellipse(24.0, 19.0, 1.6, 1.6, cha[5])  # brass fan hub

    # Right Control & Air-Quality Gauge Panel (x=33..41, y=13..24)
    c.rect(33, 13, 41, 24, kur[1])
    c.rect(34, 14, 37, 17, wht[5])  # analog airflow pressure gauge
    c.px(35, 15, red[3])

    c.outline_silhouette(ink)

    # Crisp glowing green HEPA air-quality bar & status LED AFTER outline_silhouette!
    c.hline(34, 39, 19, grn[5])
    c.hline(34, 38, 20, fol[5])
    c.px(34, 19, fol[6])
    c.px(39, 15, grn[5])
    c.px(39, 22, red[4])
    return c


# ---------------------------------------------------------------------------
# 9. wl-w05-bnk-bnt (3x2 = 48x32, Class B, hang=True)
# Bolted scrap-iron settlement bulletin board covered with faded notes, maps,
# and bounties. (hang=True: wall-mounted lugs, NO floor shadow!)
# ---------------------------------------------------------------------------
def make_bnk_bnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    yel = R["yellow"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]

    # 4 Bolted steel wall-mounting corner lugs (NO ground floor shadow — hang=True!)
    for bx in (2, 44):
        for by in (6, 24):
            c.rect(bx, by, bx + 1, by + 2, stl[3])
            c.px(bx, by, ibu[6])

    # --- 3/4 Top Narrow Angle-Iron Rain Lip & Riveted Scrap-Iron Board (x=4..43, y=4..27) ---
    c.poly([(5, 4), (42, 4), (43, 6), (4, 6)], ibu[5])
    c.hline(5, 42, 4, ibu[7])
    c.rect(4, 6, 43, 27, cha[2])
    c.frame(4, 6, 43, 27, stl[3])
    # Oxidized steel & dark cork-backed patchwork inside board
    c.rect(6, 8, 24, 25, wod[2])
    c.rect(25, 8, 41, 25, stl[1])

    # --- Pinned Notices, Settlement Map & Raider Bounty Poster ---
    # 1) Left: Tattered Regional Trade Map with Blue Oasis & Red Route (x=7..17, y=9..18)
    c.rect(7, 9, 17, 18, yel[4])
    c.hline(7, 16, 9, yel[5])
    c.line(8, 16, 15, 11, red[3])
    c.px(13, 14, blu[4])
    c.px(12, 9, red[4])  # red magnet pin

    # 2) Lower-Left: Small yellowed missing-person / ration slip (x=9..16, y=20..24)
    c.rect(9, 20, 16, 24, wht[4])
    c.hline(10, 14, 22, kur[2])
    c.px(12, 20, blu[4])

    # 3) Center: "WANTED" Raider Bounty Poster with Mugshot Silhouette (x=19..28, y=10..23)
    c.rect(19, 10, 28, 23, yel[5])
    c.hline(20, 27, 11, red[3])  # red WANTED header band
    # Mugshot box
    c.rect(21, 13, 26, 18, yel[3])
    c.rect(23, 14, 24, 16, kur[1])  # head silhouette
    c.hline(22, 25, 17, kur[1])     # shoulders
    c.hline(20, 26, 20, kur[2])     # reward digits
    c.px(26, 21, red[4])            # red wax/ink stamp

    # 4) Right: Overlapping white & blue trader barter notes (x=30..40, y=9..23)
    c.rect(30, 9, 39, 15, wht[5])
    c.hline(31, 37, 11, kur[2])
    c.hline(31, 36, 13, kur[2])
    c.px(34, 9, red[4])
    c.rect(32, 17, 40, 24, blu[5])
    c.hline(33, 38, 19, blu[2])
    c.hline(33, 37, 21, blu[2])
    c.px(36, 17, cha[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. wl-w05-bnk-rug (3x2 = 48x32, Class B, decal=True)
# Flat stitched dusty patchwork cloth floor mat laid over cracked bunker
# concrete.
# ---------------------------------------------------------------------------
def make_bnk_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — flat ground decal (NO outline_silhouette box!)
    wod = R["wood"]
    til = R["tile"]
    mid = R["midori"]
    brk = R["brick"]
    stw = R["straw"]
    yel = R["yellow"]
    kin = R["kinari"]
    sol = R["soil"]

    # Subtle outer woven hem border (x=6..41, y=5..26, with one tattered notch at top-right)
    c.rect(6, 5, 41, 26, wod[2])

    # Low-contrast dusty patchwork fabric squares across mat interior (x=7..40, y=6..25)
    patches = [
        (7, 6, 18, 15, til[2], til[3]),     # faded denim-slate patch
        (19, 6, 30, 14, stw[2], stw[3]),    # dusty gray-canvas patch
        (31, 6, 40, 15, mid[2], mid[3]),    # olive army-blanket patch
        (7, 16, 16, 25, brk[2], brk[3]),    # muted maroon wool patch
        (17, 15, 29, 25, wod[3], wod[4]),   # brown burlap patch
        (30, 16, 40, 25, til[2], stw[2]),   # patched slate corner
    ]
    for x0, y0, x1, y1, base_c, weave_c in patches:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Subtle 2px woven twill cluster texture (never harsh 1px noise!)
                col = weave_c if ((x // 2 + y) % 3 == 0) else base_c
                c.px(x, y, col)

    # Tattered worn notch on upper-right edge & dusty soil smudge near center
    c.rect(38, 5, 41, 6, None)
    c.px(37, 5, None)
    c.ellipse(23.0, 20.0, 3.2, 1.8, sol[2])

    # Crisp hand-sewn cross-stitch thread ticks joining the patchwork seams!
    for sy in range(7, 25, 3):
        c.hline(18, 19, sy, yel[3])
        c.hline(30, 31, sy + 1, kin[3])
    for sx in range(8, 39, 4):
        c.vline(sx, 15, 16, yel[3])

    # Frayed woven rug fringe tassels along left (x=4..5) and right (x=42..43) edges
    for fy in range(6, 26, 2):
        c.hline(4, 5, fy, stw[3] if fy % 4 == 0 else yel[2])
        if fy >= 8:
            c.hline(42, 43, fy, stw[2] if fy % 4 == 0 else yel[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w05-bnk-bar", 4, 2, "Class B", make_bnk_bar),
    ("wl-w05-bnk-dor", 3, 3, "Class B", make_bnk_dor),
    ("wl-w05-bnk-med", 3, 2, "Class B", make_bnk_med),
    ("wl-w05-bnk-trd", 3, 2, "Class B", make_bnk_trd),
    ("wl-w05-bnk-fir", 2, 2, "Class B", make_bnk_fir),
    ("wl-w05-bnk-bed", 3, 3, "Class B", make_bnk_bed),
    ("wl-w05-bnk-lkr", 2, 3, "Class B", make_bnk_lkr),
    ("wl-w05-bnk-fil", 3, 2, "Class B", make_bnk_fil),
    ("wl-w05-bnk-bnt", 3, 2, "Class B (hang)", make_bnk_bnt),
    ("wl-w05-bnk-rug", 3, 2, "Class B (decal)", make_bnk_rug),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WL05 Wasteland Ruins - Batch wl05_b05 Bunker Blast Door, Saloon Bar, Medic Cot & Barter Stall (4x QA | wasteland-ruins.json)",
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
            outline=(65, 72, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 272
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 52, 255))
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
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 52, 255), outline=(96, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wl05_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
