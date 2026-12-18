#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM01 batch fm01_b07.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b07
Title: 양봉·낙농·치즈·제빵·와이너리 공방 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + detailed front elevation, top-left daylight)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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
        """Draw soft contact shadow only where pixels are transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. fm-w01-art-hive (2x2 = 32x32, Class A)
# Stacked cream-and-yellow Langstroth wooden beehive boxes with tiny landing board.
# ---------------------------------------------------------------------------
def make_art_hive() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    sol = R["soil"]

    # Soft bottom-right contact shadow (organic rounded footprint)
    c.ellipse(14.5, 29.0, 10.5, 2.0, sol[0])
    c.ellipse(25.5, 28.5, 4.5, 1.8, sol[0])

    # Wooden hive stand legs & bottom frame (x=4..22, y=24..29)
    for lx in (5, 19):
        c.rect(lx, 25, lx + 2, 29, wod[1])
        c.vline(lx + 1, 25, 28, ced[3])
    c.rect(5, 24, 21, 26, wod[1])
    c.hline(6, 20, 25, ced[4])

    # Sloped wooden front bee landing board jutting forward (x=5..21, y=25..28)
    c.rect(5, 25, 21, 28, wod[2])
    c.rect(6, 25, 20, 27, ced[5])
    c.hline(6, 20, 27, ced[6])  # bright front lip of landing board
    # Dark narrow hive entrance slot along base of lower brood box
    c.hline(9, 17, 24, dkw[0])
    c.hline(9, 17, 25, wod[1])

    # Lower Brood Box — pastel warm cream painted wood (x=4..22, y=17..24)
    c.rect(4, 17, 22, 24, ced[1])  # soft material wood outline
    c.rect(5, 17, 21, 23, cre[5])
    c.vline(5, 17, 23, whi[6])     # sunlit left edge
    c.vline(20, 17, 23, cre[4])
    c.vline(21, 17, 23, cre[3])    # shaded right side
    # Dovetail / box-finger joint ticks on corners
    for jy in (18, 20, 22):
        c.px(5, jy, ced[4])
        c.px(21, jy, ced[3])
    # Recessed horizontal finger-hold handle pocket on front
    c.hline(10, 16, 20, cre[2])
    c.hline(10, 16, 21, whi[6])

    # Upper Honey Super Box — pastel buttercup yellow painted wood (x=4..22, y=11..16)
    c.rect(4, 11, 22, 16, yel[1])  # warm ochre-brown outline
    c.hline(4, 22, 16, wod[2])     # inter-box seam shadow
    c.rect(5, 11, 21, 15, yel[4])
    c.vline(5, 11, 15, yel[5])     # sunlit left highlight
    c.hline(6, 18, 12, yel[5])
    c.vline(20, 11, 15, yel[3])
    c.vline(21, 11, 15, yel[2])
    for jy in (12, 14):
        c.px(5, jy, cha[5])
        c.px(21, jy, cha[4])
    # Recessed hand-hold slot on yellow super
    c.hline(10, 16, 13, yel[2])
    c.hline(10, 16, 14, yel[5])

    # Overhanging 3/4 Telescoping Metal-Clad Outer Roof Cover (x=3..23, y=2..10 -> 9px top + skirt!)
    c.rect(3, 3, 23, 10, cwh[1])
    c.hline(4, 22, 2, cwh[1])      # gently crowned rear ridge
    # Broad visible 3/4 tin-clad roof top plane (y=3..8)
    c.rect(4, 3, 22, 8, cwh[4])
    c.rect(5, 3, 18, 7, cwh[5])
    c.hline(5, 16, 4, whi[6])      # top-left daylight gleam on tin lid
    # Subtle standing metal seam lines across roof plane
    for sx in (8, 13, 18):
        c.vline(sx, 3, 8, cwh[3])
        c.vline(sx + 1, 4, 7, whi[5])
    # Front roof overhang skirt & crisp eave shadow
    c.hline(4, 22, 9, whi[6])      # bright front metal drip edge
    c.hline(4, 22, 10, cwh[2])
    c.hline(5, 21, 11, yel[1])     # 1px eave cast shadow onto super

    # Golden honey drip accent under lid corner + 2 tiny honeybees!
    # Bee 1 perched on landing board
    c.px(12, 26, yel[5])
    c.px(13, 26, dkw[1])
    c.px(12, 25, whi[6])
    # Bee 2 hovering near upper left
    c.px(1, 8, dkw[1])
    c.px(2, 8, yel[5])
    c.px(2, 7, whi[6])

    # Small Beekeeper's Stainless Smoker + Leather Bellows beside right foot (x=23..30, y=18..28)
    c.rect(24, 21, 28, 28, stl[1])
    c.rect(25, 22, 27, 27, stl[4])
    c.vline(25, 22, 27, stl[6])    # metallic sheen
    # Conical hinged smoker nozzle top (y=18..21)
    c.hline(25, 27, 20, stl[5])
    c.hline(25, 26, 19, stl[6])
    c.px(26, 18, stl[3])
    # Tiny puff of calm white smoke
    c.px(27, 16, whi[6])
    c.px(28, 15, cre[5])
    # Tan wood/leather bellows attached on right
    c.rect(28, 22, 30, 27, cha[2])
    c.vline(29, 23, 26, cha[5])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-art-honey (3x2 = 48x32, Class A)
# Wooden honey-house bench with steel extractor drum and glowing amber honey jars.
# ---------------------------------------------------------------------------
def make_art_honey() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    gls = R["glass"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, sol[0])
    c.px(4, 30, None)
    c.px(45, 29, None)

    # --- Sturdy Artisan Honey-House Workbench (x=2..45, y=12..29) ---
    # Rear legs & lower storage shelf (y=20..28)
    for lx in (4, 41):
        c.rect(lx, 19, lx + 3, 29, wod[1])
        c.vline(lx + 1, 20, 28, ced[4])
        c.vline(lx + 2, 20, 28, wod[3])
    # Lower slatted shelf (x=7..41, y=24..27)
    c.rect(7, 24, 41, 27, wod[1])
    c.hline(7, 41, 25, flw[3])
    c.hline(7, 41, 26, wod[2])
    # Extra empty glass jars & spare wood frame tucked on lower shelf
    for jx in (27, 32, 36):
        c.rect(jx, 21, jx + 3, 25, gls[3])
        c.vline(jx + 1, 22, 24, gls[6])
        c.hline(jx, jx + 3, 21, cha[5])
    c.rect(10, 22, 20, 25, ced[3])
    c.hline(11, 19, 23, yel[4])

    # 3/4 Plank Tabletop (x=2..45, y=12..19 -> 7px visible top plane + 2px front apron!)
    c.rect(2, 12, 45, 20, wod[1])
    c.rect(3, 13, 44, 17, flw[4])
    c.hline(3, 44, 13, flw[3])
    c.hline(3, 44, 15, wod[3])     # plank joint seam
    c.hline(3, 44, 16, ced[5])
    c.hline(3, 44, 18, ced[6])     # crisp sunlit front plank lip
    c.hline(3, 44, 19, wod[3])     # front apron beam

    # --- Left: Polished Stainless-Steel Centrifugal Honey Extractor Drum (x=5..21, y=1..18) ---
    # Cylindrical drum body (x=6..20, y=5..17) with curved bottom contour
    c.rect(6, 5, 20, 16, stl[1])
    c.hline(7, 19, 17, stl[1])
    for dx in range(7, 20):
        # Smooth cylindrical brushed-steel shading (top-left light)
        if dx <= 8:
            col = stl[5]
        elif dx <= 10:
            col = stl[6]
        elif dx <= 14:
            col = stl[4]
        elif dx <= 17:
            col = stl[3]
        else:
            col = stl[2]
        c.vline(dx, 6, 16, col)
    c.vline(9, 7, 15, whi[6])      # crisp specular highlight strip
    # Stamped horizontal steel reinforcing hoops
    for hy in (10, 14):
        c.hline(7, 19, hy, stl[2])
        c.hline(8, 12, hy, stl[5])

    # 3/4 Elliptical Open Drum Top (cx=13, cy=5.5, rx=7.0, ry=3.0)
    c.ellipse(13.0, 5.5, 7.2, 3.2, stl[1])
    c.ellipse(13.0, 5.5, 6.4, 2.5, stl[5])
    # Dark inner spin basket showing golden honeycomb frames inside!
    c.ellipse(13.0, 5.6, 5.2, 1.8, ibu[1])
    c.hline(9, 17, 5, yel[4])
    c.hline(10, 16, 6, cha[6])
    # Top steel cross-bridge, red gearbox & hand crank (x=7..22, y=1..6)
    c.hline(7, 19, 5, ibu[4])
    c.rect(12, 3, 14, 6, red[2])
    c.px(13, 4, red[4])
    # Angled crank arm & wooden knob handle
    c.hline(14, 19, 3, stl[5])
    c.vline(19, 1, 3, stl[4])
    c.rect(19, 1, 22, 2, cha[5])
    c.px(20, 1, cha[7])

    # Bottom brass honey-gate tap dripping amber honey into a glass catch jar (x=11..15, y=14..21)
    c.rect(12, 15, 14, 16, cha[6])
    c.px(13, 15, yel[5])
    # Glass catch jar perched on small front wooden bracket
    c.rect(11, 17, 15, 21, cha[2])
    c.rect(12, 17, 14, 20, cha[6])
    c.vline(13, 16, 19, yel[5])    # live golden honey stream!
    c.px(12, 18, whi[6])

    # --- Center-Right: Upright Uncapped Honeycomb Frame in Wood Stand (x=22..30, y=5..16) ---
    c.rect(22, 5, 30, 15, wod[1])
    c.frame(23, 6, 29, 14, ced[5])
    # Golden hexagonal-textured honeycomb cells + white beeswax capping corner
    c.rect(24, 7, 28, 13, cha[6])
    for hx in range(24, 29):
        for hy in range(7, 14):
            if (hx + hy) % 2 == 0:
                c.px(hx, hy, yel[5])
            elif (hx * hy) % 3 == 0:
                c.px(hx, hy, org[4])
    c.rect(24, 7, 26, 9, cre[6])   # fresh pale wax cappings

    # --- Right: Tiered Display of 5 Glowing Amber Honey Jars (x=31..44, y=4..17) ---
    # Wooden display step riser at back
    c.rect(31, 10, 43, 14, wod[2])
    c.hline(32, 42, 11, ced[5])

    def draw_honey_jar(jx: int, jy: int, tall: bool = True) -> None:
        jh = 7 if tall else 6
        # Warm amber-brown contour (never black)
        c.rect(jx, jy + 1, jx + 3, jy + jh, cha[2])
        # Gold/brass lid
        c.hline(jx, jx + 3, jy, cha[4])
        c.hline(jx + 1, jx + 2, jy, yel[5])
        c.hline(jx, jx + 3, jy + 1, cha[6])
        # Glowing translucent amber honey body
        c.rect(jx + 1, jy + 2, jx + 2, jy + jh - 1, org[4])
        c.vline(jx + 1, jy + 2, jy + jh - 1, yel[5])
        c.px(jx + 1, jy + 2, whi[6])  # bright glass shoulder glint
        # Tiny cream paper label
        c.hline(jx + 1, jx + 2, jy + jh - 2, cre[6])

    # 3 Rear upper jars
    draw_honey_jar(31, 4, tall=True)
    draw_honey_jar(35, 4, tall=True)
    draw_honey_jar(39, 4, tall=True)
    # 2 Front lower jars + small honey dipper stick
    draw_honey_jar(33, 10, tall=False)
    draw_honey_jar(38, 10, tall=False)
    # Wooden honey dipper resting at front-center
    c.hline(25, 31, 16, ced[5])
    c.rect(30, 15, 31, 16, yel[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-art-cheese (3x3 = 48x48, Class A)
# Tall wooden aging rack lined with golden waxed cheese wheels and sliced wedges.
# ---------------------------------------------------------------------------
def make_art_cheese() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    strw = R["straw"]
    mos = R["moss"]
    kur = R["kuro"]
    stl = R["steel"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(5, 44, 45, 46, sol[0])
    c.px(5, 46, None)
    c.px(45, 44, None)

    # Rear cellar posts (x=6..7 and x=40..41, y=5..43)
    for rx in (6, 40):
        c.rect(rx, 5, rx + 2, 43, dkw[1])
        c.vline(rx + 1, 6, 42, wod[2])

    def draw_shelf_plank(sy: int) -> None:
        """Draw a 6px-deep 3/4 spruce aging shelf at y=sy..sy+7."""
        c.rect(4, sy, 43, sy + 7, dkw[2])
        c.rect(5, sy + 1, 42, sy + 5, ced[4])
        c.hline(5, 42, sy + 1, ced[3])
        c.hline(5, 42, sy + 3, flw[3])  # plank slat groove
        c.hline(5, 42, sy + 5, ced[6])  # bright sunlit front edge
        c.hline(5, 42, sy + 6, wod[3])  # front fascia rail

    def draw_cheese_wheel(
        cx: float, cy_top: float, rx: float, ry: float, h_side: int,
        c_out: tuple[int, int, int, int],
        c_top: tuple[int, int, int, int],
        c_hi: tuple[int, int, int, int],
        c_mid: tuple[int, int, int, int],
        c_shd: tuple[int, int, int, int],
    ) -> None:
        """True 3/4 cylindrical cheese drum: elliptical top plane + shaded round rind."""
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        y_mid = int(round(cy_top))
        # Cylindrical vertical body
        for y_off in range(h_side + 1):
            c.ellipse(cx, cy_top + y_off, rx + 0.5, ry + 0.4, c_out)
        for y_off in range(1, h_side):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                if abs(dx) <= 0.96:
                    col = c_hi if dx < -0.35 else (c_mid if dx < 0.35 else c_shd)
                    for dy_e in range(int(ry) + 1):
                        yy = y_mid + y_off + int(dy_e * (1.0 - dx * dx) ** 0.5)
                        c.px(x, yy, col)
        # 3/4 elliptical top face
        c.ellipse(cx, cy_top, rx, ry, c_out)
        c.ellipse(cx, cy_top, rx - 0.8, max(1.0, ry - 0.7), c_top)
        c.ellipse(cx - rx * 0.25, cy_top - 0.3, rx * 0.45, max(0.8, ry * 0.45), c_hi)

    # =======================================================================
    # TIER 3 (Bottom Shelf, y=35..42) — Drawn back-to-front!
    # =======================================================================
    draw_shelf_plank(35)
    # Left: Massive Aged Parmigiano-Reggiano Drum (cx=14, y=29..39)
    draw_cheese_wheel(14.0, 32.0, 6.5, 2.5, 6, cha[2], cha[7], yel[5], cha[6], cha[4])
    # Pin-dot aged rind branding along front curve
    for px_d in (11, 13, 15, 17):
        c.px(px_d, 36, cha[3])
    # Right: Wide Golden Gruyere Wheel + Stacked Cream Brie on Board (x=26..40)
    draw_cheese_wheel(33.5, 33.0, 6.2, 2.3, 5, cha[2], yel[4], yel[5], org[4], cha[4])
    draw_cheese_wheel(33.5, 29.5, 4.0, 1.6, 3, cre[1], cre[6], whi[6], cre[5], cre[3])

    # Cast shadow under middle shelf onto lower cheeses' rear
    c.hline(6, 41, 29, dkw[1])

    # =======================================================================
    # TIER 2 (Middle Shelf, y=21..28)
    # =======================================================================
    draw_shelf_plank(21)
    # Left: Farmhouse Golden Cheddar Wheel WITH Cut-Out Wedge revealing creamy Swiss interior!
    draw_cheese_wheel(13.5, 18.5, 6.0, 2.3, 5, cha[2], yel[4], yel[5], cha[6], cha[4])
    # Cut interior V-notch revealing pale butter paste & cheese eyes
    c.rect(14, 18, 18, 23, cre[6])
    c.vline(14, 18, 23, yel[5])
    c.px(15, 20, cha[5])  # Swiss eye hole 1
    c.px(17, 22, cha[5])  # Swiss eye hole 2
    # Separated triangular cheese wedge + tasting knife beside it (x=20..25, y=20..25)
    c.rect(20, 21, 24, 24, cha[3])
    c.rect(20, 21, 23, 23, yel[5])
    c.hline(20, 23, 23, cre[6])
    c.hline(23, 26, 25, stl[5])  # tiny cheese knife blade

    # Right: Herb-Crusted Alpine Tomme Wheel (cx=34, y=16..25)
    draw_cheese_wheel(34.0, 18.5, 5.8, 2.2, 5, strw[0], strw[4], strw[5], strw[3], mos[2])
    for hx, hy in [(31, 18), (34, 19), (36, 18), (32, 22), (35, 22), (37, 21)]:
        c.px(hx, hy, mos[3])

    # =======================================================================
    # TIER 1 (Top Shelf, y=8..15)
    # =======================================================================
    draw_shelf_plank(8)
    # Left: Plump Sunny Gouda Wheel (cx=12.5, y=3..12)
    draw_cheese_wheel(12.5, 5.5, 5.5, 2.2, 5, cha[2], yel[5], whi[6], yel[4], cha[5])
    c.rect(11, 5, 13, 6, red[4])  # classic red/gold casein label seal on top!

    # Center: Glossy Crimson-Waxed Edam Cheese Globe (cx=24.0, y=3..12)
    draw_cheese_wheel(24.0, 5.8, 4.4, 2.0, 5, red[0], red[4], red[5], red[3], red[1])
    c.px(22, 5, whi[6])  # wax sheen highlight

    # Right: Twin Stacked Orange Mimolette / Aged Clothbound Wheels (cx=34.5, y=3..12)
    draw_cheese_wheel(34.5, 6.0, 5.2, 2.1, 5, org[0], org[4], org[5], org[3], org[1])

    # =======================================================================
    # Foreground Vertical Timber Corner Uprights & Cellar Slate Tag
    # =======================================================================
    for fx in (3, 42):
        c.rect(fx, 4, fx + 2, 45, dkw[1])
        c.vline(fx + 1, 5, 44, ced[4] if fx == 3 else ced[3])
        c.px(fx + 1, 4, ced[5])  # chamfered post finial cap

    # Small hanging cellar chalkboard aging tag on left front post (x=2..8, y=14..19)
    c.px(4, 13, cha[6])  # brass hook
    c.rect(2, 14, 8, 19, kur[1])
    c.frame(2, 14, 8, 19, ced[3])
    c.hline(4, 6, 16, whi[6])
    c.px(4, 17, yel[5])
    c.px(6, 17, whi[5])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-art-oven (3x3 = 48x48, Class A)
# Domed red-brick outdoor farm bake oven glowing warmly inside with wooden bread peel.
# ---------------------------------------------------------------------------
def make_art_oven() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    whi = R["white"]
    sol = R["soil"]

    # Ground contact shadow (rounded masonry base + leaning bread peel)
    c.rect(5, 44, 45, 46, sol[0])
    c.px(5, 46, None)
    c.px(45, 44, None)

    # --- 1) Lower River-Stone & Flagstone Hearth Pedestal (x=3..39, y=25..44) ---
    c.rect(4, 26, 38, 44, stn[0])
    c.rect(3, 27, 39, 43, stn[0])
    # Fitted multi-tone river-stone blocks across front & sides (y=29..43)
    c.rect(4, 29, 38, 43, stn[3])
    stone_blocks = [
        (4, 29, 9, 33, stn[4]), (10, 29, 16, 32, flg[3]), (26, 29, 32, 32, stn[4]),
        (33, 29, 38, 33, flg[2]), (4, 34, 10, 38, flg[3]), (32, 34, 38, 38, stn[2]),
        (4, 39, 9, 43, stn[4]), (33, 39, 38, 43, flg[2]),
    ]
    for x0, y0, x1, y1, scol in stone_blocks:
        c.rect(x0, y0, x1, y1, scol)
        c.hline(x0, x1 - 1, y0, stn[5])
        c.hline(x0, x1, y1, stn[1])
        c.vline(x1, y0, y1, stn[1])

    # Arched Firewood Storage Niche under Hearth (x=11..31, y=31..43)
    c.rect(12, 32, 30, 43, dkw[0])
    c.hline(14, 28, 31, dkw[0])
    # Stone arch lintel stones above wood niche
    c.hline(13, 29, 30, stn[5])
    c.vline(11, 32, 43, stn[4])
    c.vline(31, 32, 43, stn[2])
    # Stacked split round birch & oak firewood log ends packed inside!
    logs = [
        (14, 41, 2.2, cha[6], cha[3]), (19, 41, 2.3, ced[5], wod[2]),
        (24, 41, 2.2, cha[5], cha[2]), (28, 41, 2.0, ced[4], wod[2]),
        (16, 37, 2.2, ced[5], cha[3]), (21, 37, 2.3, cha[6], wod[2]),
        (26, 37, 2.1, cha[5], cha[2]), (19, 34, 2.0, cha[7], cha[3]),
        (24, 34, 2.0, ced[5], wod[2]),
    ]
    for lx, ly, lr, l_in, l_bark in logs:
        c.ellipse(lx, ly, lr, lr * 0.85, l_bark)
        c.ellipse(lx - 0.2, ly - 0.2, lr - 0.7, (lr - 0.7) * 0.85, l_in)
        c.px(int(lx), int(ly), yel[5])

    # Protruding 3/4 Flagstone Hearth Apron Ledge (x=2..40, y=24..28 -> 5px deep stone shelf!)
    c.rect(3, 24, 39, 28, stn[0])
    c.rect(2, 25, 40, 27, stn[0])
    c.rect(3, 25, 39, 27, stn[5])
    c.hline(3, 39, 27, stn[6])     # crisp front stone sill edge
    c.hline(3, 39, 28, stn[2])     # under-lip riser
    for jx in (10, 18, 25, 32):
        c.vline(jx, 25, 27, stn[3])
    # Warm golden-orange firelight spilling out onto center stone hearth!
    c.rect(15, 25, 27, 26, org[4])
    c.hline(17, 25, 25, yel[4])
    c.hline(16, 26, 27, org[5])

    # --- 2) True 3/4 Terracotta Red-Brick Igloo Dome (cx=21, cy=23, x=4..38, y=7..25) ---
    # Sculpt full dome silhouette using elliptical 3/4 dome geometry
    for y in range(7, 26):
        dy = (25.5 - y) / 18.5  # 0 at base (y=25), 1 at crown (y=7)
        half_w = int(round(16.8 * max(0.0, 1.0 - (dy ** 1.85)) ** 0.52))
        if half_w < 3:
            continue
        x0, x1 = 21 - half_w, 21 + half_w
        # Warm dark-terracotta outline (never black!)
        c.px(x0, y, brk[0])
        c.px(x1, y, brk[0])
        if y == 7:
            c.hline(x0, x1, y, brk[1])
            continue
        for x in range(x0 + 1, x1):
            nx = (x - 21.0) / max(half_w, 1)
            # Top-left 3/4 daylight shading across spherical brick dome
            light = -0.55 * nx + 0.65 * dy
            if light > 0.42:
                col = brk[6] if (x + y) % 5 == 0 else brk[5]
            elif light > 0.16:
                col = aka[5] if (y % 3 == 1) else brk[4]
            elif light > -0.15:
                col = brk[3]
            else:
                col = brk[2]
            c.px(x, y, col)

    # Curved horizontal mortar courses & staggered brick joints across the 3/4 dome
    for row_idx, my in enumerate((10, 13, 16, 19, 22)):
        for x in range(6, 37):
            if c.buf[my, x, 3] == 255 and tuple(c.buf[my, x]) != brk[0]:
                c.px(x, my, brk[2] if x > 21 else ced[4])
        # Vertical staggered brick joints between courses
        offset = (row_idx % 2) * 3
        for jx in range(8 + offset, 35, 6):
            for jy in range(my + 1, min(25, my + 3)):
                if c.buf[jy, jx, 3] == 255 and tuple(c.buf[jy, jx]) != brk[0]:
                    c.px(jx, jy, brk[2])

    # --- 3) Short Brick & Cast-Iron Chimney Stack + Warm Smoke (x=18..25, y=0..9) ---
    c.rect(18, 3, 24, 9, brk[1])
    c.rect(19, 4, 23, 8, brk[4])
    c.vline(19, 4, 8, brk[5])
    c.hline(19, 23, 6, brk[2])
    # Cast-iron rain cap hood (y=2..4)
    c.hline(17, 25, 3, ibu[2])
    c.hline(18, 24, 2, ibu[5])
    # Gentle drifting white/cream smoke wisps
    for sx, sy, sc in [(22, 1, cre[5]), (23, 1, whi[6]), (24, 0, cre[5]), (25, 0, whi[5])]:
        c.px(sx, sy, sc)

    # --- 4) Front Arched Brick Oven Mouth & Glowing Baking Hearth (x=13..29, y=14..25) ---
    # Outer radial brick arch ring
    c.ellipse(21.0, 20.5, 8.2, 6.2, brk[1])
    c.rect(13, 20, 29, 25, brk[1])
    c.ellipse(21.0, 20.5, 7.3, 5.3, brk[5])
    c.rect(14, 20, 28, 25, brk[4])
    # Keystone at arch crown
    c.rect(20, 14, 22, 16, stn[5])
    c.px(21, 14, stn[6])
    # Radial arch brick joints
    for ax, ay in [(15, 17), (17, 15), (25, 15), (27, 17), (14, 21), (28, 21)]:
        c.px(ax, ay, brk[2])

    # Glowing Fiery Oven Interior (x=16..26, y=17..25)
    c.ellipse(21.0, 21.5, 5.4, 4.2, red[1])
    c.rect(16, 21, 26, 25, red[2])
    c.ellipse(21.0, 22.0, 4.6, 3.2, red[4])
    c.rect(17, 21, 25, 24, org[4])
    # Dancing bright yellow/amber flames & glowing hearth coals
    for fx, fy, fc in [
        (18, 20, yel[5]), (19, 19, org[5]), (21, 18, yel[5]), (22, 19, yel[5]),
        (24, 20, org[5]), (17, 24, red[4]), (20, 24, yel[5]), (23, 24, yel[5]),
    ]:
        c.px(fx, fy, fc)
    # Crusty golden country boule loaf baking inside front-left of hearth!
    c.ellipse(19.5, 23.0, 2.4, 1.4, cha[5])
    c.hline(19, 20, 22, yel[5])

    # --- 5) Long-Handled Wooden Baker's Bread Peel Leaning at Right (x=36..45, y=10..44) ---
    # Pole handle leaning slightly from (x=37, y=10) down to paddle throat (x=40, y=32)
    for py in range(10, 33):
        px_h = 37 + (py - 10) // 7
        c.px(px_h - 1, py, wod[1])
        c.px(px_h, py, ced[5])
        c.px(px_h + 1, py, wod[2])
    # Broad flat bevel-edged wooden peel paddle blade (x=37..45, y=32..44)
    c.rect(37, 33, 45, 43, wod[1])
    c.hline(38, 44, 32, wod[1])
    c.hline(38, 44, 44, wod[1])
    c.rect(38, 33, 44, 43, ced[4])
    c.vline(38, 33, 43, ced[6])    # sunlit beveled left edge of peel
    c.vline(39, 33, 43, ced[5])
    c.vline(44, 34, 42, ced[3])
    # Dusted white flour marks on peel blade
    for fx, fy in [(40, 36), (41, 37), (40, 38), (42, 40), (41, 41)]:
        c.px(fx, fy, whi[6])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-art-bread (3x2 = 48x32, Class A)
# Bakery table piled with crusty golden loaves, wicker bread baskets, and flour sack.
# ---------------------------------------------------------------------------
def make_art_bread() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    strw = R["straw"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, sol[0])
    c.px(4, 30, None)
    c.px(46, 29, None)

    # --- Butcher-Block Oak Bakery Display Table (x=2..38, y=10..29) ---
    for lx in (4, 34):
        c.rect(lx, 19, lx + 2, 29, wod[1])
        c.vline(lx + 1, 20, 28, ced[4])
    # Lower cooling rack shelf (x=6..34, y=24..27) with golden dinner rolls
    c.rect(6, 24, 34, 26, wod[1])
    c.hline(7, 33, 25, ced[4])
    for rx in (10, 15, 20, 26):
        c.rect(rx, 22, rx + 3, 24, cha[4])
        c.hline(rx + 1, rx + 2, 22, cha[6])

    # 3/4 Butcher-block tabletop (x=2..38, y=10..19 -> 8px visible top plane!)
    c.rect(2, 10, 38, 20, wod[1])
    c.rect(3, 11, 37, 17, flw[4])
    c.hline(3, 37, 11, flw[3])
    c.hline(3, 37, 14, wod[3])     # plank seam
    c.hline(3, 37, 17, ced[6])     # crisp sunlit front lip
    # Front apron & baker's drawer
    c.rect(3, 18, 37, 19, wod[3])
    c.rect(15, 18, 25, 20, wod[2])
    c.hline(16, 24, 19, ced[4])
    c.px(20, 19, yel[5])           # brass drawer pull

    # Cheerful Red-and-Cream Gingham Cloth Runner on right end of table (x=27..36, y=11..19)
    for gx in range(27, 37):
        for gy in range(11, 19):
            c.px(gx, gy, red[4] if ((gx // 2) + (gy // 2)) % 2 == 0 else cre[6])
    c.hline(27, 36, 19, red[2])

    # --- 1) Left: Woven Wicker Basket Overflowing with 3 Crusty French Baguettes (x=3..15, y=2..16) ---
    # Baguettes angled upward out of basket (drawn before front basket rim!)
    baguettes = [(5, 3), (8, 2), (11, 4)]
    for bx, by in baguettes:
        for step in range(9):
            px_b = bx + step // 3
            py_b = by + step
            c.rect(px_b, py_b, px_b + 3, py_b + 1, cha[3])
            c.px(px_b + 1, py_b, cha[6])
            c.px(px_b + 2, py_b, aka[6])
            if step in (2, 5, 7):
                c.px(px_b + 1, py_b, yel[5])  # crispy pale slash score!
    # Woven willow basket body (x=3..15, y=9..16)
    c.rect(3, 9, 15, 15, cha[2])
    c.hline(4, 14, 16, cha[2])
    for wx in range(4, 15):
        for wy in range(10, 16):
            c.px(wx, wy, strw[4] if (wx + wy) % 2 == 0 else cha[5])
    c.hline(3, 15, 9, strw[5])     # braided top wicker rim

    # --- 2) Center: Crusty Flour-Dusted Sourdough Boule & Sliced Sandwich Loaf (x=16..27, y=6..16) ---
    # Rear golden Pullman sandwich loaf with pale sliced crumb face (x=19..27, y=5..11)
    c.rect(19, 5, 27, 11, cha[2])
    c.rect(20, 6, 25, 10, cha[6])
    c.hline(20, 25, 6, aka[6])
    # Open sliced front end showing creamy white bread crumb!
    c.rect(24, 7, 26, 10, cre[6])
    c.vline(25, 7, 10, yel[5])

    # Front plump artisan sourdough boule on oak board (cx=20, cy=13)
    c.rect(16, 14, 26, 16, wod[2])
    c.hline(17, 25, 15, ced[5])
    c.ellipse(20.5, 12.5, 4.2, 2.8, cha[2])
    c.ellipse(20.5, 12.3, 3.4, 2.1, aka[5])
    c.ellipse(19.8, 11.8, 2.2, 1.3, cha[7])
    # Signature white flour-dusted cross score on top of boule!
    c.hline(19, 22, 12, whi[6])
    c.vline(20, 11, 13, cre[6])

    # --- 3) Right: Braided Challah & Buttery Croissants on Gingham Cloth (x=28..36, y=7..15) ---
    # Braided golden loaf at back-right
    c.ellipse(32.0, 9.5, 4.2, 2.2, cha[2])
    for bx_c in (29, 31, 33, 35):
        c.ellipse(bx_c, 9.5, 1.4, 1.5, aka[6])
        c.px(bx_c, 9, yel[5])
    # 2 golden crescent croissants in front
    for cx_cr in (29, 33):
        c.rect(cx_cr, 12, cx_cr + 3, 14, cha[3])
        c.hline(cx_cr + 1, cx_cr + 2, 12, yel[5])
        c.hline(cx_cr, cx_cr + 3, 13, aka[6])

    # --- 4) Plump Tied Cream Burlap Flour Sack Leaning at Floor Right (x=36..46, y=14..29) ---
    c.ellipse(41.0, 23.5, 5.2, 5.5, strw[1])
    c.ellipse(41.0, 23.5, 4.3, 4.6, cre[4])
    c.ellipse(40.3, 22.8, 3.2, 3.6, cre[5])
    c.ellipse(39.6, 21.8, 2.0, 2.4, cre[6])
    # Tied ruffled sack ears & red baker's twine at neck (y=14..18)
    c.rect(39, 15, 43, 17, strw[2])
    c.px(39, 14, cre[6])
    c.px(41, 15, cre[5])
    c.px(43, 14, cre[6])
    c.hline(39, 43, 17, red[3])
    c.px(40, 17, red[4])
    # Tiny golden wheat-ear stencil on sack belly
    c.vline(41, 21, 25, cha[5])
    c.px(40, 22, yel[4])
    c.px(42, 22, yel[4])
    c.px(40, 24, yel[4])
    c.px(42, 24, yel[4])
    # Small spilled flour puff at sack foot
    c.hline(36, 39, 28, whi[6])
    c.px(35, 29, cre[5])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-art-wine-r (3x3 = 48x48, Class A)
# Heavy timber wine-cellar rack holding stacked oak casks with brass spigots.
# ---------------------------------------------------------------------------
def make_art_wine_r() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    ibu = R["ibushi"]
    stl = R["steel"]
    yel = R["yellow"]
    red = R["red"]
    rft = R["rooftile"]
    cre = R["cream"]
    whi = R["white"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(5, 44, 45, 46, sol[0])
    c.px(5, 46, None)
    c.px(45, 44, None)

    # Rear cellar cradle posts (x=6..7, x=23..24, x=40..41)
    for rx in (6, 23, 40):
        c.rect(rx, 6, rx + 2, 43, dkw[0])
        c.vline(rx + 1, 7, 42, dkw[3])

    def draw_oak_cask(cx: int, cy_head: int, show_full_top: bool) -> None:
        """Draw a horizontal 3/4 oak wine cask: curved stave back + circular front head + brass spigot."""
        # 1) 3/4 Curved upper barrel stave body extending up-back behind front head
        top_h = 6 if show_full_top else 4
        for dy in range(top_h, 0, -1):
            y_row = cy_head - 4 - dy
            hw = 7 if dy <= 3 else 6
            c.hline(cx - hw, cx + hw, y_row, dkw[1])
            for x in range(cx - hw + 1, cx + hw):
                # Top-left lit curved oak staves
                if x < cx - 2:
                    scol = cha[6]
                elif x <= cx + 2:
                    scol = cha[5] if dy >= 3 else wod[5]
                else:
                    scol = wod[3]
                c.px(x, y_row, scol)
            # Horizontal stave seam grooves
            c.px(cx - 4, y_row, wod[3])
            c.px(cx + 4, y_row, dkw[2])

        # Iron barrel hoops wrapping over 3/4 barrel top
        hoop_rows = [cy_head - 8, cy_head - 6] if show_full_top else [cy_head - 6]
        for hy in hoop_rows:
            c.hline(cx - 6, cx + 6, hy, ibu[2])
            c.hline(cx - 4, cx + 1, hy, ibu[5])  # metallic glint on iron hoop
        if show_full_top:
            # Red-stained wooden bung stopper on very top of upper casks!
            c.rect(cx - 1, cy_head - 9, cx, cy_head - 8, red[3])
            c.px(cx - 1, cy_head - 9, red[4])

        # 2) Circular/Elliptical Recessed Oak Barrel Front Head (rx=7.0, ry=4.6)
        c.ellipse(cx, cy_head, 7.2, 4.8, dkw[1])
        # Iron front chime hoop
        c.ellipse(cx, cy_head, 6.4, 4.2, ibu[3])
        c.ellipse(cx - 0.3, cy_head - 0.3, 6.0, 3.8, cha[6])  # sunlit oak chime bevel
        # Recessed flat front oak head planks
        c.ellipse(cx + 0.2, cy_head + 0.2, 4.9, 3.1, dkw[2])
        c.ellipse(cx + 0.3, cy_head + 0.3, 4.4, 2.7, cha[5])
        # Vertical oak head plank seams + subtle burgundy wine patina around rim
        for sx in (cx - 2, cx, cx + 2):
            c.vline(sx, cy_head - 2, cy_head + 2, wod[3])
        c.px(cx - 3, cy_head + 1, rft[2])
        c.px(cx + 3, cy_head + 1, rft[2])
        # Tiny white chalk cellar vintage mark on upper-left of head
        c.hline(cx - 2, cx - 1, cy_head - 1, cre[6])

        # 3) Gleaming Brass Spigot Tap & T-handle protruding from lower center!
        c.rect(cx - 1, cy_head + 1, cx + 1, cy_head + 3, cha[3])
        c.px(cx, cy_head + 1, yel[5])      # brass T-valve handle
        c.hline(cx - 1, cx + 1, cy_head + 1, cha[7])
        c.px(cx, cy_head + 2, cha[6])
        c.px(cx, cy_head + 3, yel[4])      # downward brass nozzle tip

    def draw_cradle_beam(by: int) -> None:
        """Heavy dark-oak horizontal cradle crossbeam with iron bolt plates."""
        c.rect(3, by, 44, by + 2, dkw[0])
        c.hline(4, 43, by + 1, dkw[4])
        c.hline(4, 43, by, wod[4])
        # Iron bracket rivets at left, center, right posts
        for bx in (4, 23, 42):
            c.rect(bx, by, bx + 2, by + 2, ibu[2])
            c.px(bx + 1, by + 1, stl[5])

    # =======================================================================
    # Render 3 Tiers Bottom-to-Top for True 3/4 Depth Overlap!
    # =======================================================================
    # Bottom cradle beam (y=41..43) + Tier 3 Casks (cy_head=37)
    draw_cradle_beam(41)
    # Upright timber posts flanking barrels
    for fx in (3, 22, 42):
        w_post = 3 if fx == 22 else 2
        c.rect(fx, 8, fx + w_post, 45, dkw[1])
        c.vline(fx + 1, 9, 44, wod[4] if fx < 42 else wod[3])

    draw_oak_cask(13, 37, show_full_top=False)
    draw_oak_cask(34, 37, show_full_top=False)

    # Middle cradle beam (y=28..30) + Tier 2 Casks (cy_head=24)
    draw_cradle_beam(28)
    draw_oak_cask(13, 24, show_full_top=False)
    draw_oak_cask(34, 24, show_full_top=False)

    # Upper cradle beam (y=15..17) + Tier 1 Casks (cy_head=11, full 3/4 barrel backs!)
    draw_cradle_beam(15)
    draw_oak_cask(13, 11, show_full_top=True)
    draw_oak_cask(34, 11, show_full_top=True)

    # Re-accent top post finials at y=7..9 & ceramic wine tasting drip bowl on floor!
    for fx in (3, 22, 42):
        c.rect(fx, 7, fx + 2, 9, dkw[1])
        c.px(fx + 1, 8, ced[4])
    # Small cream ceramic drip catch bowl filled with ruby wine beneath bottom-left tap (x=11..15, y=43..45)
    c.rect(11, 43, 15, 45, cre[2])
    c.hline(12, 14, 43, whi[6])
    c.hline(12, 14, 44, red[3])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-art-bottle (3x2 = 48x32, Class A)
# Artisan bottling table lined with emerald wine bottles, corker press, and labels.
# ---------------------------------------------------------------------------
def make_art_bottle() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    fol = R["foliage"]
    grn = R["green"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    rft = R["rooftile"]
    gls = R["glass"]
    strw = R["straw"]
    cre = R["cream"]
    whi = R["white"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, sol[0])
    c.px(4, 30, None)
    c.px(45, 29, None)

    # --- Winemaker's Oak Bottling Workbench (x=2..45, y=12..29) ---
    for lx in (4, 41):
        c.rect(lx, 19, lx + 3, 29, wod[1])
        c.vline(lx + 1, 20, 28, ced[4])
    # Lower storage shelf (x=7..41, y=24..27) holding wooden crate of emerald bottles
    c.rect(7, 24, 41, 27, wod[1])
    c.hline(7, 41, 25, flw[3])
    # Slatted wooden wine crate on lower shelf (x=10..25, y=20..25)
    c.rect(10, 20, 25, 25, wod[2])
    c.hline(11, 24, 21, ced[5])
    c.hline(11, 24, 23, ced[4])
    for bx in (12, 16, 20, 23):
        c.px(bx, 22, grn[4])
        c.px(bx, 20, red[4])

    # 3/4 Oak Tabletop (x=2..45, y=12..19 -> 7px deep plank top!)
    c.rect(2, 12, 45, 20, wod[1])
    c.rect(3, 13, 44, 17, flw[4])
    c.hline(3, 44, 13, flw[3])
    c.hline(3, 44, 15, wod[3])
    c.hline(3, 44, 18, ced[6])     # crisp front edge
    c.hline(3, 44, 19, wod[3])

    def draw_emerald_bottle(bx: int, by_base: int, sealed: bool = True, labeled: bool = True) -> None:
        """Sculpted 4px-wide emerald-green glass wine bottle (9px tall)."""
        # Body (4px wide, 6px tall) + shoulder + slender 2px neck (3px tall)
        c.rect(bx, by_base - 5, bx + 3, by_base, fol[0])     # dark emerald contour
        c.rect(bx + 1, by_base - 5, bx + 2, by_base - 1, grn[3])
        c.vline(bx + 1, by_base - 5, by_base - 1, grn[4])
        c.px(bx + 1, by_base - 5, whi[6])                    # bright glass shoulder glint
        # Neck
        c.rect(bx + 1, by_base - 8, bx + 2, by_base - 6, fol[2])
        c.px(bx + 1, by_base - 7, grn[4])
        # Cork / crimson wax capsule
        if sealed:
            c.hline(bx + 1, bx + 2, by_base - 9, red[4])
            c.px(bx + 1, by_base - 8, red[3])
        else:
            c.hline(bx + 1, bx + 2, by_base - 9, cha[6])     # natural tan cork peeking out
        # Cream parchment label
        if labeled:
            c.rect(bx + 1, by_base - 3, bx + 2, by_base - 2, cre[6])
            c.px(bx + 2, by_base - 3, rft[2])                # tiny burgundy grape crest

    # --- 1) Left: Staggered 3/4 Quartet of Emerald Wine Bottles (x=4..14, y=4..16) ---
    draw_emerald_bottle(5, 13, sealed=True, labeled=True)
    draw_emerald_bottle(10, 13, sealed=True, labeled=True)
    draw_emerald_bottle(4, 16, sealed=True, labeled=True)
    draw_emerald_bottle(9, 16, sealed=False, labeled=True)

    # --- 2) Center: Cast-Iron & Brass Tabletop Lever Corker Press (x=15..25, y=1..16) ---
    # Bolted cast-iron base plate
    c.rect(15, 14, 22, 16, ibu[1])
    c.hline(16, 21, 15, ibu[4])
    # Twin vertical steel guide rods
    c.vline(16, 3, 15, stl[4])
    c.vline(21, 3, 15, stl[2])
    # Emerald bottle actively seated inside press!
    draw_emerald_bottle(17, 15, sealed=False, labeled=False)
    # Brass cork-compression iris block & plunger rod (x=16..21, y=5..7)
    c.rect(16, 5, 21, 7, cha[3])
    c.hline(17, 20, 6, yel[5])
    c.vline(18, 2, 5, stl[5])
    # Angled lever arm with crimson-painted wooden handle rising up-right (x=17..25, y=1..4)
    c.hline(17, 21, 3, ibu[4])
    c.hline(20, 23, 2, stl[5])
    c.rect(22, 1, 25, 2, red[3])
    c.hline(23, 25, 1, red[5])

    # --- 3) Right: Wicker-Wrapped Glass Demijohn Carboy, Cork Bowl & Label Stack (x=26..43) ---
    # Plump glass demijohn jug filled with ruby wine/cider (x=26..33, y=4..15)
    c.ellipse(29.5, 11.0, 3.8, 4.0, gls[2])
    # Upper glass shoulder showing ruby wine level & bright glass reflection
    c.ellipse(29.5, 9.8, 3.0, 2.5, red[3])
    c.px(28, 8, gls[6])
    c.px(28, 9, whi[6])
    # Jug neck & red siphon tube arching left
    c.rect(29, 5, 30, 7, gls[5])
    c.hline(25, 29, 4, red[4])
    c.vline(25, 5, 8, red[3])
    # Woven straw basket protector around lower carboy belly (y=11..15)
    c.rect(26, 11, 33, 15, cha[2])
    for wx in range(27, 33):
        for wy in range(11, 15):
            c.px(wx, wy, strw[4] if (wx + wy) % 2 == 0 else cha[5])

    # Small bowl of tan corks (x=34..38, y=10..13) + stack of cream labels (x=34..38, y=14..17)
    c.rect(34, 11, 38, 13, wod[2])
    c.hline(35, 37, 10, cha[6])
    c.px(36, 10, yel[5])
    c.rect(34, 14, 38, 17, cre[3])
    c.rect(35, 14, 37, 16, whi[6])
    c.px(36, 15, red[4])

    # Freshly finished emerald bottle at far right (x=39..42, y=7..16)
    draw_emerald_bottle(39, 16, sealed=True, labeled=True)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-art-jam (3x2 = 48x32, Class A)
# Copper jam-boiling kettle simmering strawberry preserves beside clean canning jars.
# ---------------------------------------------------------------------------
def make_art_jam() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    brk = R["brick"]
    stn = R["stone"]
    ibu = R["ibushi"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    gls = R["glass"]
    cre = R["cream"]
    whi = R["white"]
    grn = R["green"]
    cha = R["cha"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, sol[0])
    c.px(4, 30, None)
    c.px(45, 29, None)

    # --- 1) Left Half: Red-Brick & Stone Jam-Boiling Hearth (x=2..24, y=12..29) ---
    c.rect(2, 12, 24, 29, brk[0])
    # 3/4 Stone hearth top slab (y=12..17 -> 6px deep top plane around kettle!)
    c.rect(3, 13, 23, 16, stn[4])
    c.hline(3, 23, 13, stn[3])
    c.hline(3, 23, 17, stn[6])     # crisp front stone coping lip
    # Brick front elevation (y=18..28) with staggered mortar joints
    c.rect(3, 18, 23, 28, brk[4])
    for by in (20, 23, 26):
        c.hline(3, 23, by, brk[2])
    for bx in (7, 13, 19):
        c.vline(bx, 18, 20, brk[2])
        c.vline(bx + 2, 21, 23, brk[2])

    # Arched Glowing Firebox Opening in front of hearth (x=8..18, y=20..28)
    c.rect(8, 21, 18, 28, brk[1])
    c.hline(9, 17, 20, stn[5])     # stone lintel arch
    c.rect(9, 22, 17, 27, red[1])
    c.rect(10, 23, 16, 27, org[4])
    # Bright crackling flames & embers under kettle
    for fx, fy, fc in [
        (11, 23, yel[5]), (13, 22, yel[5]), (15, 23, org[5]),
        (12, 25, yel[5]), (14, 25, yel[5]), (10, 27, ibu[2]), (16, 27, ibu[2]),
    ]:
        c.px(fx, fy, fc)

    # --- 2) Wide Hammered-Copper Jam Kettle Simmering Strawberry Preserves (x=2..24, y=2..16) ---
    # Forged dark-iron side loop handles (x=2..4 and x=22..24, y=6..9)
    c.frame(2, 6, 4, 9, ibu[2])
    c.px(2, 6, ibu[5])
    c.frame(22, 6, 24, 9, ibu[1])
    c.px(23, 6, ibu[4])

    # Flared hammered-copper maslin kettle belly (cx=13, y=5..16)
    for ky in range(7, 16):
        hw = 9 if ky <= 11 else (8 if ky <= 13 else 7)
        c.hline(13 - hw, 13 + hw, ky, aka[1])  # dark copper outline
        for kx in range(13 - hw + 1, 13 + hw):
            if kx <= 8:
                col = aka[6]
            elif kx <= 10:
                col = aka[7]
            elif kx <= 15:
                col = aka[5]
            elif kx <= 18:
                col = aka[4]
            else:
                col = aka[2]
            c.px(kx, ky, col)
    # Bright hammered-copper specular dimples on left belly
    c.px(8, 10, yel[5])
    c.px(9, 12, yel[5])
    c.px(10, 11, aka[7])

    # Wide 3/4 Elliptical Kettle Mouth Brimming with Bubbling Ruby Strawberry Jam!
    c.ellipse(13.0, 7.2, 8.8, 3.6, aka[1])
    c.ellipse(13.0, 7.2, 8.0, 3.0, aka[6])     # gleaming rolled copper rim
    c.ellipse(13.0, 7.4, 7.1, 2.4, red[2])     # deep ruby preserve pool
    c.ellipse(12.8, 7.4, 5.8, 1.8, red[4])
    # Foamy pink sugar-simmer swirls & plump whole strawberries
    for sx, sy, sc in [
        (9, 7, pnk[4]), (10, 8, pnk[5]), (12, 7, red[5]), (14, 8, pnk[5]),
        (16, 7, red[5]), (13, 6, pnk[4]), (11, 7, whi[6]),
    ]:
        c.px(sx, sy, sc)
    # Long wooden jam-stirring spoon sticking diagonally out back-right + sweet steam wisps!
    for step in range(6):
        c.px(16 + step, 6 - step // 2, ced[5])
        c.px(16 + step, 7 - step // 2, wod[2])
    c.px(10, 2, whi[6])
    c.px(11, 1, cre[5])
    c.px(14, 3, whi[6])
    c.px(15, 2, cre[5])

    # --- 3) Right Half: Attached Country Pine Canning Counter & Jars (x=24..45, y=5..29) ---
    c.rect(41, 19, 43, 29, wod[1])
    c.vline(42, 20, 28, ced[4])
    # Lower shelf (x=24..43, y=24..27) holding wicker basket of fresh ripe strawberries!
    c.rect(24, 24, 42, 27, wod[1])
    c.hline(25, 41, 25, flw[3])
    c.rect(28, 21, 38, 25, cha[2])
    c.rect(29, 22, 37, 24, cha[5])
    for bx, by in [(29, 20), (31, 19), (33, 20), (35, 19), (36, 20)]:
        c.rect(bx, by, bx + 1, by + 1, red[4])
        c.px(bx, by, grn[4])       # tiny green strawberry calyx!

    # 3/4 Pine Countertop (x=24..45, y=12..18 -> 6px visible plank plane)
    c.rect(24, 12, 45, 19, wod[1])
    c.rect(25, 13, 44, 16, flw[4])
    c.hline(25, 44, 15, ced[5])
    c.hline(25, 44, 17, ced[6])    # sunlit front lip
    c.hline(25, 44, 18, wod[3])

    # 3 Filled Strawberry Preserve Jars with Red/White Gingham Cloth Covers (x=26..37, y=6..15)
    for jx, jy in [(26, 6), (30, 8), (34, 6)]:
        c.rect(jx, jy + 1, jx + 3, jy + 7, red[0])
        # Gingham cloth bonnet lid tied with twine
        c.hline(jx, jx + 3, jy, red[4])
        c.px(jx + 1, jy, whi[6])
        c.px(jx + 2, jy + 1, whi[6])
        c.hline(jx - 1, jx + 4, jy + 1, pnk[4])  # ruffled gingham skirt edge
        # Ruby jam body + cream berry label
        c.rect(jx + 1, jy + 2, jx + 2, jy + 6, red[4])
        c.px(jx + 1, jy + 2, pnk[5])
        c.hline(jx + 1, jx + 2, jy + 4, cre[6])
        c.px(jx + 1, jy + 5, red[5])

    # 2 Sparkling Clean Empty Glass Canning Jars + Copper Canning Funnel (x=38..44, y=7..16)
    for ex, ey in [(38, 7), (41, 9)]:
        c.rect(ex, ey, ex + 2, ey + 6, gls[3])
        c.vline(ex + 1, ey + 1, ey + 5, gls[6])
        c.hline(ex, ex + 2, ey, whi[6])
    # Small wide-mouth copper funnel resting front-left of counter
    c.hline(25, 28, 14, aka[6])
    c.hline(26, 27, 15, aka[5])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-art-mill (2x2 = 32x32, Class A)
# Wooden mill table mounting a round granite grist stone dusted with white flour.
# ---------------------------------------------------------------------------
def make_art_mill() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, sol[0])
    c.px(4, 30, None)
    c.px(29, 28, None)

    # --- Heavy Square Timber Mill Stand Table (x=2..29, y=12..29) ---
    for lx in (3, 25):
        c.rect(lx, 19, lx + 3, 29, dkw[1])
        c.vline(lx + 1, 20, 28, ced[4])
    # Lower cross-stretcher beam (y=24..26)
    c.rect(6, 24, 25, 26, wod[1])
    c.hline(6, 25, 25, wod[4])

    # Wooden Catch Tub on lower right brimming with freshly ground white flour (x=16..26, y=22..29)
    c.ellipse(21.0, 26.5, 5.2, 2.5, wod[1])
    c.rect(16, 23, 26, 27, wod[1])
    c.rect(17, 24, 25, 27, ced[4])
    c.vline(17, 24, 27, ced[5])
    c.hline(17, 25, 25, wod[2])    # hoop band
    # Snowy mounded flour peak inside catch tub!
    c.ellipse(21.0, 23.2, 4.5, 1.8, cre[5])
    c.ellipse(20.8, 22.8, 3.2, 1.3, whi[6])

    # 3/4 Oak Mill Tabletop (x=2..29, y=12..19 -> 7px deep plank surface!)
    c.rect(2, 12, 29, 19, dkw[1])
    c.rect(3, 13, 28, 17, flw[4])
    c.hline(3, 28, 15, wod[3])
    c.hline(3, 28, 17, ced[6])     # crisp front lip
    c.hline(3, 28, 18, wod[3])
    # Scattered flour dusting on tabletop around millstone
    for fx, fy in [(6, 16), (23, 15), (24, 16), (25, 16), (26, 15)]:
        c.px(fx, fy, cre[6])

    # --- Mounted Round Granite Grist Millstones (cx=14.5, y=3..17) ---
    # 1) Lower Stationary Granite Bedstone & Carved Flour Chute Spout
    c.ellipse(14.5, 13.2, 8.8, 3.8, stn[0])
    c.ellipse(14.5, 12.6, 8.2, 3.3, flg[2])
    c.ellipse(14.5, 11.8, 8.0, 3.0, stn[4])
    # Carved stone flour spout projecting front-right over table edge (x=19..23, y=14..19)
    c.rect(19, 14, 23, 17, stn[1])
    c.hline(20, 22, 15, whi[6])    # white flour ribbon inside chute
    c.vline(21, 16, 22, whi[6])    # live trickle of white flour falling into catch tub!
    c.px(20, 19, cre[5])

    # 2) Upper Rotating Granite Runner Stone (cx=14.5, top cy=7.2, side height 4px)
    for y_off in range(4, 0, -1):
        c.ellipse(14.5, 7.2 + y_off, 8.0, 3.4, stn[0])
    for y_off in range(3, 0, -1):
        for x in range(7, 23):
            col = stn[4] if x < 12 else (stn[3] if x < 18 else stn[2])
            c.px(x, 8 + y_off, col)
    # 3/4 Elliptical Granite Top Face of Runner Stone
    c.ellipse(14.5, 7.2, 8.0, 3.5, stn[0])
    c.ellipse(14.5, 7.2, 7.2, 2.9, stn[5])
    c.ellipse(13.0, 6.6, 4.5, 1.8, stn[6])
    # Carved radial millstone grinding furrows + white wheat-flour dusting!
    for gx, gy in [(9, 7), (11, 5), (18, 5), (20, 7), (11, 9), (17, 9)]:
        c.px(gx, gy, stn[3])
    for fx, fy, fc in [
        (10, 8, whi[6]), (11, 8, cre[6]), (12, 9, whi[6]), (16, 8, cre[6]),
        (18, 8, whi[6]), (19, 7, cre[5]), (13, 5, whi[6]),
    ]:
        c.px(fx, fy, fc)

    # Central Round Grain Feed Eye filled with golden wheat kernels!
    c.ellipse(14.5, 7.2, 2.0, 1.1, dkw[1])
    c.px(14, 7, yel[5])
    c.px(15, 7, cha[6])

    # Upright Turned Wooden Crank Handle Peg near right rim of runner stone (x=19..21, y=1..7)
    c.rect(19, 1, 21, 7, wod[1])
    c.vline(20, 2, 6, ced[5])
    c.px(20, 1, ced[6])

    # Small Wooden Grain Scoop with Golden Wheat on left corner of table (x=3..7, y=12..16)
    c.rect(3, 13, 7, 16, cha[3])
    c.hline(4, 6, 14, yel[5])
    c.px(5, 13, cha[6])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-art-flour (2x1 = 32x16, Class C, decal=True)
# Walkable kitchen floor decal of dusted white wheat flour and rolling pin smudge.
# ---------------------------------------------------------------------------
def make_art_flour() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    whi = R["white"]
    cre = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    yel = R["yellow"]

    # Flat walkable floor decal (formClass=C): zero vertical box, zero drop shadow, calm flour tones!
    # Organic multi-lobe dusted flour cloud (binary alpha {0, 255})
    c.ellipse(15.5, 8.0, 10.5, 5.0, kin[3])
    c.ellipse(10.0, 8.5, 6.2, 3.8, kin[3])
    c.ellipse(21.5, 7.5, 6.0, 3.8, kin[3])

    # Carve organic irregular scallops into perimeter so it feels naturally dusted
    for nx, ny in [
        (4, 6), (4, 11), (8, 3), (13, 2), (19, 2), (26, 5), (27, 9), (24, 12), (17, 13), (9, 13),
    ]:
        c.px(nx, ny, None)

    # Soft mid-tone flour drift body
    c.ellipse(15.5, 8.0, 9.0, 4.1, cre[4])
    c.ellipse(10.5, 8.3, 4.8, 2.9, kin[4])
    c.ellipse(21.0, 7.6, 4.6, 2.8, cre[5])
    c.ellipse(15.5, 7.8, 7.2, 3.3, cre[5])

    # Distinct Horizontal/Slightly-Angled Rolling-Pin Pressed Smudge Track across center (x=9..22, y=6..9)
    # Flattened smooth pressed dough/flour band
    for rx in range(9, 23):
        ry_shift = (rx - 15) // 6  # gentle natural angle
        c.px(rx, 7 + ry_shift, kin[3])
        c.px(rx, 8 + ry_shift, cre[4])
        # Fluffy pushed-up white flour ridges flanking upper & lower roller edges!
        c.px(rx, 5 + ry_shift, whi[5])
        c.px(rx, 6 + ry_shift, cre[6])
        c.px(rx, 9 + ry_shift, cre[6])
        c.px(rx, 10 + ry_shift, whi[5])

    # Brightest pure-white sifted flour highlights along ridges
    for wx, wy in [(11, 5), (12, 5), (15, 6), (16, 6), (19, 6), (13, 9), (14, 9), (18, 10)]:
        c.px(wx, wy, whi[6])

    # Tiny rolling-pin handle pinch dimples at left & right ends of track
    c.rect(7, 7, 8, 8, kin[2])
    c.rect(23, 8, 24, 9, kin[2])

    # Subtle golden wheat-bran flecks & detached outer dusted flour specks
    for bx, by, bc in [
        (12, 7, strw[4]), (17, 8, yel[5]), (20, 7, strw[4]),
        (2, 9, kin[4]), (3, 5, cre[5]), (6, 13, kin[3]), (14, 1, cre[4]),
        (25, 3, cre[5]), (28, 6, kin[4]), (29, 9, cre[4]), (26, 12, kin[3]),
    ]:
        c.px(bx, by, bc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-art-hive", 2, 2, "Class A", make_art_hive),
    ("fm-w01-art-honey", 3, 2, "Class A", make_art_honey),
    ("fm-w01-art-cheese", 3, 3, "Class A", make_art_cheese),
    ("fm-w01-art-oven", 3, 3, "Class A", make_art_oven),
    ("fm-w01-art-bread", 3, 2, "Class A", make_art_bread),
    ("fm-w01-art-wine-r", 3, 3, "Class A", make_art_wine_r),
    ("fm-w01-art-bottle", 3, 2, "Class A", make_art_bottle),
    ("fm-w01-art-jam", 3, 2, "Class A", make_art_jam),
    ("fm-w01-art-mill", 2, 2, "Class A", make_art_mill),
    ("fm-w01-art-flour", 2, 1, "Class C", make_art_flour),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley - Batch fm01_b07 Apiary, Dairy, Cheese, Bakery & Winery (4x QA + 1x | farm-valley.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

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
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
