#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W01 batch w01_b02.

Slug: w01_academy_classrooms_library / Batch: w01_b02
Title: 마법약·연금술 실험실 기구·솥·시약대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-pot-brass-still (3x2 = 48x32, Class A)
# Stone-topped alchemy bench with gleaming copper alembic still, coiled
# condenser tube, and glowing green flask.
# ---------------------------------------------------------------------------
def make_brass_still() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    stl = R["steel"]
    kur = R["kuro"]
    whi = R["white"]
    cre = R["cream"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- Under-bench heavy oak frame & lower reagent shelf (x=3..44, y=20..29) ---
    # Recessed shadow cavity under benchtop
    c.rect(4, 21, 43, 27, dkw[0])
    # Lower wooden stretcher shelf (y=25..27)
    c.rect(6, 25, 41, 26, wod[3])
    c.hline(6, 41, 25, wod[2])
    c.hline(6, 41, 26, ced[4])
    c.hline(6, 41, 27, dkw[1])

    # Stored bottles & stoneware jar tucked on lower shelf
    # Cobalt reagent bottle
    c.rect(9, 22, 12, 25, blu[1])
    c.rect(10, 23, 11, 24, blu[4])
    c.px(10, 22, ced[4])
    # Amber bottle
    c.rect(14, 22, 17, 25, org[1])
    c.rect(15, 23, 16, 24, org[4])
    c.px(15, 22, ced[4])
    # Stoneware crock on right lower shelf
    c.rect(31, 22, 36, 25, stn[1])
    c.rect(32, 22, 35, 24, stn[5])
    c.hline(32, 35, 22, ced[3])

    # Front oak apron & three sturdy gothic legs (left, center, right)
    c.hline(4, 43, 21, dkw[1])
    c.hline(4, 43, 22, wod[3])
    for lx0 in (3, 22, 41):
        c.rect(lx0, 21, lx0 + 3, 29, dkw[0])
        c.rect(lx0 + 1, 21, lx0 + 2, 28, wod[3])
        c.vline(lx0 + 1, 21, 28, ced[4])
        c.hline(lx0 + 1, lx0 + 2, 28, wod[4])

    # --- Thick Carved Grey Stone Alchemy Benchtop (x=1..46, y=11..20) ---
    # 7px visible 3/4 flat stone plane (y=12..18) + 2px front stone thickness (y=19..20)
    c.rect(1, 11, 46, 20, stn[0])
    c.rect(2, 12, 45, 18, con[4])
    c.hline(2, 45, 12, con[5])   # rear sunlit bevel
    c.vline(2, 12, 18, con[5])   # left sunlit bevel
    c.vline(45, 12, 18, con[3])  # right shaded edge
    # Carved liquid-catch groove & masonry joint on stone slab
    c.vline(24, 12, 18, con[2])
    c.vline(25, 12, 18, con[5])
    c.hline(4, 43, 17, con[3])
    # Faint potion stain & weathering flecks on stone top
    for sx, sy, sc in [(16, 15, pav[3]), (17, 16, pav[2]), (33, 16, mid[4]), (34, 17, grn[4]), (39, 14, con[5])]:
        c.px(sx, sy, sc)
    # Crisp 3/4 front stone lip & carved front fascia
    c.hline(2, 45, 18, con[6])
    c.hline(2, 45, 19, con[3])
    c.hline(2, 45, 20, pav[1])

    # --- Left: Gleaming Copper Alembic Still over Iron Spirit Burner (x=4..17, y=1..16) ---
    # Wrought-iron tripod burner stand (x=5..15, y=13..16)
    c.rect(5, 13, 15, 16, kur[1])
    c.vline(6, 13, 16, stl[3])
    c.vline(14, 13, 16, stl[2])
    c.hline(6, 14, 13, stl[4])
    # Glowing spirit burner flame under copper pot
    c.rect(8, 14, 12, 15, red[3])
    c.hline(9, 11, 14, org[5])
    c.px(10, 14, yel[5])
    c.px(10, 15, org[4])

    # Bulbous copper cucurbit boiler (x=5..15, y=7..13)
    c.ellipse(10.0, 10.2, 5.2, 3.2, cha[1])
    c.ellipse(10.0, 10.2, 4.3, 2.5, cha[4])
    c.ellipse(9.2, 9.8, 3.0, 1.8, org[4])
    c.px(8, 9, org[5])
    c.px(7, 10, yel[5])
    # Riveted brass collar ring between boiler and helmet (y=7..8)
    c.hline(7, 13, 7, cha[1])
    c.hline(7, 13, 8, yel[4])
    c.px(8, 8, yel[5])
    c.px(10, 8, cha[2])
    c.px(12, 8, yel[4])

    # Onion-domed copper alembic helmet (x=6..14, y=2..7)
    c.ellipse(10.0, 4.8, 4.2, 2.8, cha[1])
    c.ellipse(10.0, 4.8, 3.3, 2.1, org[3])
    c.ellipse(9.2, 4.4, 2.1, 1.4, org[4])
    c.px(8, 3, yel[5])
    c.px(9, 3, cre[6])
    c.px(8, 4, org[5])
    # Top turret cap & arched copper swan-neck vapor delivery tube (x=9..23, y=1..5)
    c.rect(9, 1, 11, 2, cha[2])
    c.px(10, 1, yel[5])
    for tx, ty in [(12, 2), (13, 2), (14, 2), (15, 2), (16, 2), (17, 2), (18, 3), (19, 3), (20, 3), (21, 4), (22, 4)]:
        c.px(tx, ty - 1, cha[1])
        c.px(tx, ty, org[4])
        c.px(tx, ty + 1, cha[2])
    c.hline(13, 17, 2, yel[5])  # gleaming top sheen along swan-neck

    # --- Center: Coiled Copper Worm Condenser in Glass Cooling Column (x=18..28, y=4..16) ---
    # Iron retort support base & vertical clamp rod
    c.rect(18, 15, 27, 16, kur[2])
    c.hline(19, 26, 15, stl[4])
    c.vline(18, 5, 15, kur[1])
    c.vline(19, 5, 15, stl[3])
    c.hline(19, 20, 9, stl[5])  # clamp arm

    # Vertical glass condenser jacket (x=20..27, y=4..14)
    c.rect(20, 4, 27, 14, gls[1])
    # Brass top & bottom end-caps with 3/4 rim
    c.hline(20, 27, 4, cha[1])
    c.hline(21, 26, 5, yel[5])
    c.hline(20, 27, 13, yel[4])
    c.hline(20, 27, 14, cha[2])
    # Cool blue-tinted condenser water interior
    c.rect(21, 6, 26, 12, gls[3])
    # Coiled copper helical worm spiral clearly visible inside glass!
    for cy_coil in (6, 8, 10, 12):
        c.hline(22, 25, cy_coil, org[4])
        c.px(22, cy_coil, yel[5])
        c.px(25, cy_coil + 1 if cy_coil < 12 else 12, cha[3])
        if cy_coil < 12:
            c.px(23, cy_coil + 1, cha[2])
            c.px(24, cy_coil + 1, org[3])
    # Crisp vertical glass highlight down left side of cylinder
    c.vline(21, 6, 12, gls[6])
    c.px(21, 7, whi[6])

    # Copper distillate outlet spout curving over to receiving flask (x=27..34, y=8..10)
    for sx, sy in [(27, 10), (28, 10), (29, 9), (30, 8), (31, 8), (32, 8), (33, 8), (34, 9)]:
        c.px(sx, sy - 1, cha[1])
        c.px(sx, sy, org[4])
        c.px(sx, sy + 1, cha[2])
    c.hline(30, 33, 8, yel[5])
    # Glowing emerald potion drop falling from copper spout into flask mouth!
    c.px(34, 10, fol[6])

    # --- Right: Glowing Emerald Round-Bottom Receiving Flask & Lab Notes (x=30..44, y=9..17) ---
    # Flask neck & flared glass lip (x=33..36, y=10..12)
    c.rect(33, 11, 36, 12, gls[2])
    c.hline(32, 37, 10, gls[5])
    c.px(33, 10, whi[6])
    # Spherical glass flask belly filled with bubbling emerald elixir (x=30..39, y=12..17)
    c.ellipse(34.5, 14.5, 4.4, 2.8, gls[1])
    c.ellipse(34.5, 14.3, 3.5, 2.1, gls[4])
    # Glowing emerald potion lower pool + bright meniscus
    c.ellipse(34.5, 15.0, 3.4, 1.8, grn[3])
    c.hline(32, 37, 14, grn[5])
    c.hline(33, 36, 14, fol[6])
    c.px(33, 15, grn[4])
    c.px(35, 16, grn[4])
    c.px(32, 13, whi[6])  # crisp curved glass specular highlight
    c.px(34, 15, whi[6])  # tiny fizz bubble

    # Open parchment recipe note & cork stopper on front-right stone counter (x=39..44, y=13..16)
    c.rect(40, 13, 44, 16, cre[3])
    c.rect(40, 13, 43, 15, cre[6])
    c.px(41, 14, wod[3])
    c.px(42, 14, grn[3])
    c.rect(38, 16, 39, 17, ced[4])  # resting cork stopper

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-pot-iron-cauld (2x2 = 32x32, Class A)
# Bubbling cast-iron pewter cauldron suspended over a low brick firebox
# emitting emerald steam wisps.
# ---------------------------------------------------------------------------
def make_iron_cauld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    brk = R["brick"]
    stn = R["stone"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    ced = R["cedar"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Soft ground contact shadow
    c.ellipse(16.5, 28.5, 12.5, 2.6, asp[0])
    c.hline(6, 26, 31, asp[1])

    # --- Low Circular Brick Firebox Hearth (x=3..28, y=18..29) ---
    c.ellipse(15.5, 24.5, 12.5, 5.0, brk[0])
    # 3/4 stone & brick top rim of hearth visible around cauldron base (y=18..22)
    c.ellipse(15.5, 21.0, 11.8, 3.2, stn[3])
    c.ellipse(15.5, 21.0, 9.5, 2.2, brk[0])
    # Curved brick masonry front wall (x=4..27, y=22..28)
    for by in range(22, 29):
        span = 11 if by < 27 else (10 if by == 27 else 8)
        for bx in range(16 - span, 16 + span):
            # Top-left sunlit bricks vs right shaded bricks
            tone = brk[4] if bx < 12 else (brk[3] if bx < 20 else brk[2])
            c.px(bx, by, tone)
    # Horizontal & staggered vertical mortar joints
    c.hline(5, 26, 24, stn[1])
    c.hline(6, 25, 27, stn[1])
    for mx in (8, 13, 19, 23):
        c.vline(mx, 22, 24, stn[1])
        c.vline(mx + 2, 25, 27, stn[1])
    # Sunlit brick edge highlights on left
    c.px(6, 23, brk[5])
    c.px(7, 25, brk[5])
    c.px(6, 26, brk[4])

    # Arched Iron Firebox Grate Opening with Roaring Embers (x=10..21, y=23..28)
    c.rect(10, 24, 21, 28, kur[0])
    c.hline(11, 20, 23, kur[1])
    # Glowing bed of coals & flickering amber fire
    c.rect(11, 25, 20, 27, red[3])
    c.rect(12, 25, 19, 27, org[4])
    c.hline(13, 18, 26, yel[4])
    c.px(14, 26, yel[5])
    c.px(16, 25, yel[5])
    c.px(15, 26, cre[6])
    c.px(12, 27, red[4])
    c.px(19, 27, red[4])
    # Vertical wrought-iron fire grate bars in front of coals
    for gx in (12, 15, 18):
        c.vline(gx, 24, 28, kur[1])
        c.px(gx, 24, stl[3])

    # Wrought-iron side trunnion A-posts supporting cauldron (x=3..5 and x=26..28, y=12..22)
    for px0, hi in ((3, stl[4]), (26, stl[3])):
        c.rect(px0, 12, px0 + 2, 22, kur[0])
        c.vline(px0 + 1, 13, 21, hi)
        c.px(px0 + 1, 12, ibu[5])

    # --- Bulbous Cast-Iron Pewter Cauldron (x=5..26, y=8..23) ---
    c.ellipse(15.5, 16.2, 9.8, 6.8, kur[0])
    c.ellipse(15.5, 16.0, 8.8, 5.9, kur[2])
    # Metallic pewter volume shading (top-left sheen, mid belly, right shadow)
    c.ellipse(13.5, 15.4, 6.2, 4.3, kur[3])
    c.ellipse(11.8, 15.0, 3.8, 2.8, ibu[4])
    c.rect(9, 14, 11, 16, ibu[5])
    c.px(9, 15, ibu[6])
    # Riveted cast-iron belly seam band
    for rx in range(8, 24, 3):
        c.px(rx, 17, ibu[4] if rx < 16 else kur[3])
    # Warm orange firelight bounce-glow on bottom underside of cauldron!
    c.hline(11, 20, 21, red[2])
    c.hline(13, 18, 21, org[3])
    c.hline(14, 17, 22, org[4])

    # Forged iron side ring handles (x=5..6 and x=25..26, y=13..16)
    c.rect(5, 13, 6, 16, kur[1])
    c.px(5, 14, ibu[5])
    c.rect(25, 13, 26, 16, kur[1])
    c.px(26, 14, stl[3])

    # --- Wide Flared 3/4 Rolled Cauldron Rim & Bubbling Emerald Brew (y=7..14) ---
    c.ellipse(15.5, 10.6, 9.2, 3.5, kur[0])
    c.ellipse(15.5, 10.6, 8.3, 2.8, ibu[4])
    # Crisp sunlit front rolled lip (y=13)
    c.hline(9, 22, 13, ibu[5])
    c.hline(11, 19, 13, ibu[6])

    # Inner 3/4 elliptical emerald potion pool (x=8..23, y=9..12)
    c.ellipse(15.5, 10.6, 7.1, 2.0, grn[1])
    c.ellipse(15.5, 10.7, 6.2, 1.6, grn[3])
    c.ellipse(15.2, 10.7, 4.6, 1.2, grn[4])
    c.hline(12, 18, 11, grn[5])
    c.hline(13, 16, 10, fol[6])

    # Plump round fizzing emerald bubbles breaking the surface!
    for bx, by in [(11, 10), (15, 10), (18, 11), (13, 11)]:
        c.px(bx, by, fol[6])
    c.px(11, 9, grn[5])
    c.px(15, 9, whi[6])  # bright bubble pop glint
    c.px(18, 10, whi[6])

    # Wooden stirring ladle resting out of right side of cauldron (x=20..26, y=6..10)
    for d in range(5):
        c.px(20 + d, 10 - d, wod[1])
        c.px(21 + d, 10 - d, ced[5])
        c.px(21 + d, 11 - d, ced[3])

    # --- Graceful Rising Emerald & Cyan Steam Wisps (y=1..7) ---
    steam_pixels = [
        # Left plume
        (12, 7, grn[4]), (11, 6, grn[5]), (12, 6, tea[4]),
        (10, 5, tea[5]), (11, 5, fol[6]), (10, 4, grn[4]),
        (11, 3, tea[5]), (12, 2, tea[4]), (12, 1, grn[4]),
        # Right plume
        (17, 7, tea[4]), (18, 6, grn[5]), (17, 5, fol[6]),
        (18, 5, tea[4]), (16, 4, tea[5]), (17, 3, grn[5]),
        (16, 2, grn[4]),
    ]
    for sx, sy, sc in steam_pixels:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-pot-ingredient-cb (3x3 = 48x48, Class A)
# Tall apothecary cabinet packed with labeled jars of dried roots, dragon
# scales, mushrooms, and colored elixirs.
# ---------------------------------------------------------------------------
def make_ingredient_cb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cre = R["cream"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    strw = R["straw"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 46, 46, asp[0])
    c.hline(6, 45, 47, asp[1])

    # --- Main Tall Oak Apothecary Cabinet Silhouette (x=2..45, y=4..45) ---
    c.rect(2, 4, 45, 45, dkw[0])

    # 1) 3/4 Top Carved Oak Cornice Roof (y=4..10 -> 7px deep visible top surface!)
    c.rect(3, 5, 44, 8, wod[4])
    c.hline(3, 44, 5, wod[3])
    c.hline(3, 44, 7, ced[3])   # wood plank seam
    c.hline(3, 44, 9, ced[5])   # sunlit front cornice edge
    # Gothic dentil molding along y=10
    for dx in range(3, 45):
        c.px(dx, 10, ced[4] if dx % 2 == 0 else wod[2])
    c.hline(3, 44, 11, dkw[0])  # overhang shadow

    # Extra apothecary clutter stored atop the 3/4 roof plane (y=1..7)
    # Left porcelain herb ginger-jar (x=6..12, y=1..7)
    c.rect(6, 2, 12, 7, stn[1])
    c.rect(7, 3, 11, 6, cre[5])
    c.hline(7, 11, 4, blu[3])   # blue cobalt apothecary stripe
    c.px(7, 3, whi[6])
    c.rect(8, 1, 10, 2, ced[4]) # cork lid
    # Center-right rolled alchemy scroll tied in crimson ribbon (x=23..31, y=5..7)
    c.rect(23, 5, 31, 7, wod[2])
    c.hline(24, 30, 6, cre[5])
    c.px(27, 6, red[4])
    # Right dark-glass pickled herb bottle (x=34..40, y=1..7)
    c.rect(34, 2, 40, 7, gls[1])
    c.rect(35, 3, 39, 6, tea[3])
    c.px(36, 4, tea[5])
    c.px(35, 3, whi[6])
    c.rect(36, 1, 38, 2, ced[4])

    # 2) Upper Display Hutch with 3 Packed Ingredient Tiers (x=3..44, y=12..31)
    # Outer vertical oak stiles & center gothic mullion post
    c.rect(3, 12, 5, 31, wod[3])
    c.vline(3, 12, 31, ced[4])
    c.rect(42, 12, 44, 31, wod[2])
    c.vline(43, 12, 31, wod[3])
    c.rect(23, 12, 24, 31, wod[3])
    c.vline(23, 12, 31, ced[4])

    # Dark recessed interior alcoves (left bay x=6..22, right bay x=25..41)
    c.rect(6, 12, 22, 31, dkw[0])
    c.rect(25, 12, 41, 31, dkw[0])
    # Subtle vertical wood paneling inside backboards
    for bx in (10, 15, 19, 29, 34, 38):
        c.vline(bx, 12, 30, dkw[1])

    # Horizontal shelves at y=17..18, y=24..25, and waist counter y=31..32
    for sy in (17, 24):
        c.hline(6, 22, sy, ced[4])
        c.hline(25, 41, sy, ced[4])
        c.hline(6, 22, sy + 1, wod[2])
        c.hline(25, 41, sy + 1, wod[2])

    # Helper for drawing a crisp labeled glass jar or elixir bottle
    def draw_jar(x0: int, y_bot: int, wj: int, hj: int, body_c1: tuple, body_c2: tuple, label: bool = True) -> None:
        y_top = y_bot - hj + 1
        # Cork & glass rim
        c.hline(x0 + 1, x0 + wj - 2, y_top, ced[4])
        c.hline(x0, x0 + wj - 1, y_top + 1, gls[4])
        # Jar body
        c.rect(x0, y_top + 2, x0 + wj - 1, y_bot, body_c1)
        if wj >= 3:
            c.rect(x0 + 1, y_top + 2, x0 + wj - 2, y_bot, body_c2)
        # Specular glass highlight on top-left
        c.px(x0, y_top + 2, whi[6])
        # Tiny parchment apothecary label
        if label and wj >= 4:
            c.hline(x0 + 1, x0 + wj - 2, y_bot - 1, cre[5])

    # --- Shelf Tier 1 (y_bot=16): Dried roots, emerald dragon scales, crimson elixir, toadstools, amber, starlight ---
    draw_jar(7, 16, 4, 5, strw[2], strw[4], label=True)     # Dried mandrake roots
    c.px(8, 14, strw[5])
    draw_jar(12, 16, 5, 5, grn[2], grn[4], label=True)      # Shimmering dragon scales
    c.px(14, 14, tea[5])
    c.px(15, 13, fol[6])
    draw_jar(18, 16, 4, 4, red[2], red[4], label=False)     # Ruby blood elixir
    c.px(19, 14, red[5])

    draw_jar(26, 16, 5, 5, gls[2], red[4], label=False)     # Red-cap spotted mushrooms
    c.px(28, 14, whi[6])
    c.px(29, 15, cre[5])
    draw_jar(32, 16, 4, 5, org[2], yel[4], label=True)      # Golden amber resin
    c.px(33, 14, yel[5])
    draw_jar(37, 16, 4, 5, blu[2], blu[4], label=True)      # Cobalt potion

    # --- Shelf Tier 2 (y_bot=23): Pickled violet orchid, sage leaves, cyan flask, dragon peppers, pearl dust, emerald ---
    draw_jar(7, 23, 5, 5, nav[2], pnk[3], label=True)       # Violet specimen
    c.px(9, 21, pnk[5])
    draw_jar(13, 23, 4, 5, fol[2], fol[4], label=True)      # Dried sage & herbs
    draw_jar(18, 23, 4, 4, tea[2], tea[5], label=False)     # Luminous cyan vial

    draw_jar(26, 23, 4, 5, mapl[2], red[4], label=True)     # Dried crimson peppers
    draw_jar(31, 23, 5, 5, stn[3], cre[5], label=True)      # Bone/pearl powder jar
    draw_jar(37, 23, 4, 5, grn[2], fol[5], label=False)     # Glowing green draught

    # --- Shelf Tier 3 (y_bot=30): Herb box, sapphire globe, golden elixir, teal jar, rose philter, stoneware ---
    # Small wooden herb drawer box on shelf 3 left
    c.rect(7, 27, 12, 30, wod[2])
    c.rect(8, 28, 11, 29, ced[4])
    c.px(9, 28, cre[5])
    draw_jar(14, 30, 4, 5, blu[2], blu[5], label=False)
    draw_jar(19, 30, 3, 5, org[3], yel[5], label=False)

    draw_jar(26, 30, 5, 5, tea[2], tea[4], label=True)
    draw_jar(32, 30, 4, 5, pnk[2], pnk[4], label=False)
    # Stoneware apothecary jar
    c.rect(37, 26, 40, 30, stn[2])
    c.rect(38, 27, 39, 29, stn[5])
    c.hline(37, 40, 26, ced[3])

    # 3) Lower Stepped-Out Apothecary Drawer Chest (x=2..45, y=31..45)
    c.hline(2, 45, 31, ced[5])  # 1px sunlit waist counter ledge
    c.hline(2, 45, 32, wod[3])
    c.rect(3, 33, 44, 43, dkw[1])

    # 2 rows x 4 columns of labeled herb & powder drawers
    drawer_cols = [(4, 13), (14, 23), (24, 33), (34, 43)]
    drawer_rows = [(33, 37), (38, 42)]
    for dy0, dy1 in drawer_rows:
        for dx0, dx1 in drawer_cols:
            c.rect(dx0, dy0, dx1, dy1, dkw[0])
            c.rect(dx0 + 1, dy0 + 1, dx1 - 1, dy1 - 1, wod[3])
            c.hline(dx0 + 1, dx1 - 1, dy0 + 1, ced[4])
            # White apothecary index label & tiny brass pull
            mx = (dx0 + dx1) // 2
            c.hline(mx - 1, mx + 1, dy0 + 2, cre[5])
            c.px(mx, dy0 + 3, yel[4])

    # Carved gothic base apron & bracket feet (y=43..45)
    c.hline(3, 44, 43, wod[2])
    # Carve central toe-kick arch cutouts so bracket feet stand clearly
    for cx0, cx1 in ((9, 20), (27, 38)):
        c.rect(cx0, 44, cx1, 45, asp[0])
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 43, fx1, 44, wod[3])
        c.hline(fx0, fx1, 43, ced[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-pot-mortar-desk (2x2 = 32x32, Class A)
# Stained oak student workbench with stone mortar and pestle, brass balance
# scale, and chopped herbs.
# ---------------------------------------------------------------------------
def make_mortar_desk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    con = R["concrete"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    mid = R["midori"]
    pnk = R["pink"]
    red = R["red"]
    strw = R["straw"]
    stl = R["steel"]
    cre = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 30, 30, asp[0])
    c.hline(5, 29, 31, asp[1])

    # --- Stained Oak Student Workbench Base & Legs (x=2..29, y=19..29) ---
    # Rear legs & lower H-stretcher visible beneath bench
    c.rect(6, 22, 8, 27, dkw[1])
    c.rect(23, 22, 25, 27, dkw[1])
    c.hline(7, 24, 25, wod[2])
    c.hline(7, 24, 26, dkw[0])

    # Front oak apron with central tool drawer (x=3..28, y=19..23)
    c.rect(3, 19, 28, 23, dkw[0])
    c.rect(4, 20, 27, 22, wod[2])
    # Central student drawer (x=8..23, y=20..22)
    c.rect(8, 20, 23, 22, wod[3])
    c.hline(8, 23, 20, ced[4])
    c.px(11, 21, yel[4])  # left brass drawer knob
    c.px(20, 21, yel[4])  # right brass drawer knob

    # Front sturdy square oak legs (x=3..5 and x=26..28, y=19..29)
    for lx0 in (3, 26):
        c.rect(lx0, 19, lx0 + 2, 29, dkw[0])
        c.vline(lx0 + 1, 20, 28, ced[4] if lx0 == 3 else wod[3])
        c.px(lx0 + 1, 28, ced[5])

    # --- 3/4 Stained Oak Plank Tabletop (x=1..30, y=9..19 -> 10px visible top!) ---
    c.rect(1, 9, 30, 19, dkw[0])
    c.rect(2, 10, 29, 17, wod[4])
    c.hline(2, 29, 10, ced[4])   # sunlit rear bevel
    c.vline(2, 10, 17, ced[4])   # sunlit left bevel
    # Horizontal oak plank seams
    c.hline(2, 29, 13, wod[3])
    c.hline(2, 29, 16, wod[3])
    # Authentic student potion-class emerald/teal stains on wood!
    for sx, sy, sc in [(9, 15, mid[3]), (10, 15, mid[4]), (11, 16, mid[2]), (22, 12, wod[2])]:
        c.px(sx, sy, sc)
    # Crisp front plank edge & front thickness
    c.hline(2, 29, 18, ced[5])
    c.hline(2, 29, 19, wod[2])

    # --- Left: Carved Granite Mortar & Angled Pestle (x=3..12, y=5..15) ---
    # Heavy rounded granite bowl (x=3..11, y=8..15)
    c.ellipse(7.0, 12.0, 4.2, 3.0, stn[0])
    c.ellipse(7.0, 12.0, 3.4, 2.3, stn[4])
    c.px(5, 12, con[5])
    c.px(5, 13, stn[5])
    # 3/4 Rim of mortar bowl + crushed emerald herb paste inside (y=9..11)
    c.ellipse(7.0, 10.0, 3.8, 1.8, stn[0])
    c.ellipse(7.0, 10.0, 3.0, 1.2, stn[5])
    c.hline(5, 9, 10, grn[3])
    c.px(6, 10, grn[5])
    c.px(7, 10, fol[5])
    c.hline(5, 9, 11, con[6])  # bright front stone rim lip
    # Diagonal stone pestle sticking up-right out of mortar (x=8..12, y=5..9)
    for d in range(5):
        c.px(8 + d, 9 - d, stn[1])
        c.px(8 + d, 8 - d, con[5])
    c.px(12, 5, whi[5])

    # --- Right-Rear: Gleaming Brass Apothecary Balance Scale (x=14..28, y=2..14) ---
    # Stepped brass base & vertical pillar (x=18..23, y=2..14)
    c.rect(18, 12, 23, 14, cha[1])
    c.hline(19, 22, 13, yel[4])
    c.px(19, 12, yel[5])
    c.vline(20, 3, 12, yel[5])
    c.vline(21, 3, 12, org[3])
    c.px(20, 2, yel[5])  # top finial needle
    # Horizontal brass balance beam (x=15..26, y=4..5, slightly tilted)
    c.hline(15, 20, 4, yel[5])
    c.hline(21, 26, 5, yel[4])
    c.hline(15, 20, 5, cha[2])
    # Left weighing pan (x=14..18, y=9..11) holding glowing cyan crystal powder
    c.vline(15, 6, 8, strw[3])
    c.vline(17, 6, 8, strw[3])
    c.hline(14, 18, 9, yel[4])
    c.hline(15, 17, 10, org[3])
    c.px(15, 8, tea[4])
    c.px(16, 8, tea[5])
    c.px(17, 8, grn[5])
    # Right weighing pan (x=23..27, y=10..12) holding miniature brass weights
    c.vline(24, 6, 9, strw[3])
    c.vline(26, 6, 9, strw[3])
    c.hline(23, 27, 10, yel[4])
    c.hline(24, 26, 11, org[3])
    c.px(25, 9, yel[5])
    c.px(26, 9, org[4])

    # --- Front-Center/Right: Chopping Board, Chopped Herbs, Silver Knife & Recipe Note ---
    # Cedar cutting board (x=11..19, y=14..17)
    c.rect(11, 14, 19, 17, wod[2])
    c.rect(12, 14, 18, 16, ced[5])
    # Minced green sage & purple lavender flecks on board
    for hx, hy, hc in [(13, 15, fol[3]), (14, 14, fol[5]), (15, 15, grn[4]), (14, 16, fol[4]), (16, 15, pnk[3])]:
        c.px(hx, hy, hc)
    # Tiny silver herb-mincing knife resting diagonally on board edge
    c.hline(17, 19, 16, stl[6])
    c.px(20, 16, wod[1])
    # Small parchment formula card at front-right (x=22..27, y=15..17)
    c.rect(22, 15, 27, 17, cre[5])
    c.px(23, 16, wod[3])
    c.px(25, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-pot-vial-rack (2x2 = 32x32, Class A)
# Tiered dark wood display stand holding rows of glowing cobalt, crimson,
# amber, and violet potion vials.
# ---------------------------------------------------------------------------
def make_vial_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    nav = R["navy"]
    pnk = R["pink"]
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    whi = R["white"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 29, 30, 30, asp[0])
    c.hline(5, 29, 31, asp[1])

    # --- 3-Tier Stepped Dark-Wood Stand Architecture (x=2..29, y=8..29) ---
    # Stepped gothic side cheeks (left x=2..4, right x=27..29)
    # Rear full height (y=8..29), middle step (y=14..29), front step (y=20..29)
    c.rect(2, 8, 29, 29, dkw[0])
    # Carve stepped profile at upper-left & upper-right corners if needed — keep crisp orthographic steps:
    # Tier 1 rear shelf plane (x=4..27, y=8..12)
    c.rect(4, 8, 27, 11, wod[2])
    c.hline(4, 27, 12, ced[4])
    c.hline(4, 27, 13, dkw[1])

    # Tier 2 middle shelf plane (x=4..27, y=14..18)
    c.rect(4, 14, 27, 17, wod[3])
    c.hline(4, 27, 18, ced[4])
    c.hline(4, 27, 19, dkw[1])

    # Tier 3 front shelf plane (x=4..27, y=20..24)
    c.rect(4, 20, 27, 23, wod[3])
    c.hline(4, 27, 24, ced[5])

    # Left & right carved wood side cheeks with brass corner studs
    for sx0, hi in ((2, ced[4]), (27, wod[3])):
        c.rect(sx0, 8, sx0 + 2, 29, dkw[0])
        c.vline(sx0 + 1, 9, 28, hi)
        for ry in (11, 17, 23):
            c.px(sx0 + 1, ry, yel[4])

    # Front base apron & brass apothecary crest plaque (y=25..29)
    c.rect(4, 25, 27, 28, dkw[2])
    c.hline(4, 27, 25, wod[2])
    c.rect(12, 26, 19, 27, yel[3])
    c.hline(13, 18, 26, yel[5])
    # Carve central toe arch under base
    c.rect(7, 29, 24, 29, asp[0])

    # Helper to draw a radiant corked glass potion vial standing in its socket
    def draw_vial(x0: int, y_bot: int, dark_c: tuple, mid_c: tuple, bright_c: tuple, core_c: tuple) -> None:
        # Clear space above rear tier if y_top < 8
        # Vial is 4px wide, 8px tall (y_bot-7 .. y_bot)
        yt = y_bot - 7
        # Cork stopper (2px wide centered)
        c.hline(x0 + 1, x0 + 2, yt, ced[5])
        # Flared glass neck lip (4px wide)
        c.hline(x0, x0 + 3, yt + 1, gls[5])
        c.px(x0 + 1, yt + 1, whi[6])
        # Glowing glass vial body (4px wide, 6px tall)
        c.rect(x0, yt + 2, x0 + 3, y_bot, dark_c)
        c.rect(x0 + 1, yt + 2, x0 + 2, y_bot - 1, mid_c)
        c.hline(x0 + 1, x0 + 2, yt + 3, bright_c)
        c.px(x0 + 1, yt + 4, core_c)
        c.px(x0 + 2, yt + 4, bright_c)
        c.px(x0 + 1, yt + 2, whi[6])  # crisp glass glint
        # Colored bounce-light glow pixel on wood shelf directly in front!
        c.px(x0 + 1, y_bot + 1, mid_c)

    # --- Tier 1 (Rear Top Row, y_bot=10): Cobalt, Crimson, Brass Finial, Amber, Violet ---
    draw_vial(5, 10, blu[1], blu[3], blu[5], gls[6])
    draw_vial(10, 10, red[1], red[3], red[4], red[5])
    # Decorative central gothic brass finial (x=15..16, y=4..10)
    c.rect(15, 5, 16, 10, yel[3])
    c.px(15, 4, yel[5])
    c.px(15, 6, yel[5])
    draw_vial(18, 10, org[1], org[4], yel[4], yel[5])
    draw_vial(23, 10, nav[1], nav[3], pnk[4], pnk[5])

    # --- Tier 2 (Middle Row, y_bot=16): Emerald, Magenta-Violet, Luminous Cyan, Sapphire ---
    draw_vial(6, 16, grn[1], grn[3], grn[5], fol[6])
    draw_vial(11, 16, pnk[1], pnk[3], pnk[4], pnk[5])
    draw_vial(17, 16, tea[1], tea[3], tea[5], gls[6])
    draw_vial(22, 16, blu[1], blu[3], blu[4], blu[5])

    # --- Tier 3 (Front Row, y_bot=22): Golden Elixir, Ruby, Parchment Tag, Cobalt, Arcane Violet ---
    draw_vial(5, 22, yel[1], org[4], yel[4], yel[5])
    draw_vial(10, 22, red[1], red[3], red[4], org[5])
    # Tiny ivory index tag between front vials (x=15..16, y=20..22)
    c.rect(15, 20, 16, 22, cre[5])
    c.px(15, 21, wod[3])
    draw_vial(18, 22, blu[1], blu[4], tea[4], gls[6])
    draw_vial(23, 22, nav[1], nav[4], pnk[4], whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-pot-crystal-vat (2x3 = 32x48, Class A)
# Brass-capped tall glass alchemy vat filled with luminous cyan liquid and
# suspended crystal shards.
# ---------------------------------------------------------------------------
def make_crystal_vat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    con = R["concrete"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    pnk = R["pink"]
    whi = R["white"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.ellipse(16.5, 44.8, 12.2, 2.5, asp[0])
    c.hline(6, 26, 47, asp[1])

    # --- Heavy Octagonal Stone & Riveted Brass Pedestal Base (x=4..27, y=33..45) ---
    # Carved stone plinth (x=4..27, y=40..45)
    c.rect(4, 40, 27, 45, stn[0])
    c.rect(5, 41, 26, 42, con[5])  # 3/4 stone ledge top
    c.hline(5, 26, 42, stn[6])
    c.rect(5, 43, 26, 44, stn[3])  # stone plinth front
    for fx in (6, 13, 18, 25):
        c.vline(fx, 43, 44, stn[1])
    # Brass claw/rivet corner brackets on stone plinth
    c.rect(5, 43, 7, 45, yel[3])
    c.px(5, 43, yel[5])
    c.rect(24, 43, 26, 45, org[2])

    # Cylindrical Brass Lower Chamber & Pressure Gauge (x=5..26, y=33..41)
    c.rect(5, 33, 26, 41, cha[0])
    for bx in range(6, 26):
        col = yel[4] if bx < 10 else (yel[3] if bx < 16 else (org[3] if bx < 21 else cha[2]))
        c.vline(bx, 34, 40, col)
    c.vline(8, 34, 40, yel[5])  # vertical specular sheen on brass cylinder
    # Upper brass ring with glowing cyan under-vat illumination seam
    c.hline(6, 25, 33, yel[5])
    c.hline(7, 24, 34, tea[5])
    c.hline(6, 25, 40, cha[2])

    # Front round pressure gauge dial (x=13..17, y=35..39)
    c.rect(13, 35, 17, 39, cha[1])
    c.rect(14, 36, 16, 38, cre[6])
    c.px(15, 37, red[4])
    c.px(16, 36, red[3])
    # Side copper drain cock valve on right (x=24..28, y=36..39)
    c.rect(25, 37, 27, 38, org[4])
    c.hline(26, 28, 36, red[4])  # red valve wheel

    # --- Tall Glass Cylinder Vat with Luminous Cyan Liquid & Crystals (x=6..25, y=10..33) ---
    # Exterior vertical brass tie-rods flanking the glass
    c.vline(6, 11, 32, yel[4])
    c.vline(5, 11, 32, cha[1])
    c.vline(25, 11, 32, org[3])
    c.vline(26, 11, 32, cha[0])

    # Glass wall & luminous cyan alchemy bath (x=7..24, y=11..32)
    c.vline(7, 11, 32, gls[1])
    c.vline(24, 11, 32, gls[1])

    # Headspace air gap at top of cylinder (y=11..13)
    c.rect(8, 11, 23, 13, gls[2])
    # Cylindrical radial cyan glow fill (y=14..32)
    for gx in range(8, 24):
        if gx in (8, 23):
            lcol = tea[2]
        elif gx in (9, 21, 22):
            lcol = tea[3]
        elif gx in (10, 11, 19, 20):
            lcol = tea[4]
        else:
            lcol = tea[5]
        c.vline(gx, 14, 32, lcol)

    # 3/4 Elliptical Liquid Surface Meniscus at y=13..14!
    c.hline(9, 22, 13, tea[4])
    c.hline(10, 21, 14, gls[6])
    c.hline(12, 19, 14, whi[6])

    # Deeper teal shading toward very bottom of tank for vertical depth
    c.rect(8, 30, 23, 32, tea[3])
    c.hline(10, 21, 32, tea[4])

    # --- Suspended Faceted Arcane Crystal Shards Floating Inside ---
    # 1) Large central diamond crystal (x=13..18, y=18..27)
    crystal_pts = [
        (15, 18, whi[6]), (16, 18, gls[6]),
        (14, 19, whi[6]), (15, 19, whi[6]), (16, 19, gls[6]), (17, 19, blu[4]),
        (13, 20, whi[6]), (14, 20, gls[6]), (15, 20, pnk[5]), (16, 20, gls[5]), (17, 20, blu[3]),
        (13, 21, whi[6]), (14, 21, pnk[4]), (15, 21, whi[6]), (16, 21, blu[4]), (17, 21, blu[3]), (18, 21, tea[2]),
        (13, 22, gls[6]), (14, 22, yel[5]), (15, 22, pnk[5]), (16, 22, gls[5]), (17, 22, blu[3]), (18, 22, tea[2]),
        (13, 23, whi[6]), (14, 23, gls[6]), (15, 23, gls[5]), (16, 23, blu[4]), (17, 23, blu[2]),
        (14, 24, whi[6]), (15, 24, gls[6]), (16, 24, blu[4]), (17, 24, blu[2]),
        (14, 25, gls[6]), (15, 25, gls[5]), (16, 25, blu[3]),
        (15, 26, gls[6]), (16, 26, blu[3]),
        (15, 27, whi[6]),
    ]
    for cx_p, cy_p, cc in crystal_pts:
        c.px(cx_p, cy_p, cc)

    # 2) Upper-left smaller floating shard (x=10..12, y=16..19)
    for cx_p, cy_p, cc in [
        (11, 16, whi[6]), (10, 17, whi[6]), (11, 17, gls[6]), (12, 17, blu[4]),
        (10, 18, gls[6]), (11, 18, pnk[4]), (12, 18, blu[3]), (11, 19, gls[5]),
    ]:
        c.px(cx_p, cy_p, cc)

    # 3) Lower-right smaller floating shard (x=19..21, y=25..29)
    for cx_p, cy_p, cc in [
        (20, 25, whi[6]), (19, 26, whi[6]), (20, 26, gls[6]), (21, 26, blu[3]),
        (19, 27, gls[6]), (20, 27, pnk[4]), (21, 27, blu[2]), (20, 28, gls[5]),
    ]:
        c.px(cx_p, cy_p, cc)

    # Rising effervescent bubbles + crisp left vertical glass reflection streak
    for bx, by in [(11, 29), (12, 24), (18, 17), (14, 16), (19, 22)]:
        c.px(bx, by, whi[6])
    c.vline(8, 12, 30, gls[6])
    c.vline(8, 15, 22, whi[6])

    # --- Top 3/4 Riveted Brass Cap Dome & Copper Pressure Manifold (x=5..26, y=1..11) ---
    c.ellipse(15.5, 8.0, 10.6, 3.4, cha[0])
    c.ellipse(15.5, 7.8, 9.6, 2.6, yel[3])
    c.ellipse(13.8, 7.3, 6.5, 1.8, yel[4])
    c.hline(10, 17, 6, yel[5])
    # Riveted front brass collar rim (y=10)
    c.hline(6, 25, 10, yel[5])
    for rx in range(7, 25, 3):
        c.px(rx, 10, cha[2])
    c.hline(7, 24, 11, cha[1])

    # Top central brass valve turret & curved copper pressure relief pipe (x=12..23, y=1..6)
    c.rect(13, 3, 18, 6, cha[1])
    c.rect(14, 4, 17, 6, yel[4])
    c.hline(14, 17, 3, yel[5])
    c.px(15, 2, yel[5])
    # Curved copper loop pipe on top-right
    for px_t, py_t in [(18, 3), (19, 2), (20, 2), (21, 3), (22, 4), (22, 5), (22, 6)]:
        c.px(px_t, py_t - 1, cha[1])
        c.px(px_t, py_t, org[4])
    c.hline(19, 20, 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-pot-cauld-stack (2x2 = 32x32, Class A)
# Sturdy timber rack storing nested pewter cauldrons, wooden ladles, and
# measuring scoops.
# ---------------------------------------------------------------------------
def make_cauld_stack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    stn = R["stone"]
    cre = R["cream"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 30, 30, asp[0])
    c.hline(5, 29, 31, asp[1])

    # --- Sturdy 2-Tier Oak & Cedar Storage Rack (x=2..28, y=7..29) ---
    # Rear upright posts & dark under-shelf shadow space
    c.rect(3, 13, 27, 24, dkw[0])

    # Lower 3/4 slatted timber shelf (x=2..28, y=21..26 -> 5px deep visible shelf)
    c.rect(2, 21, 28, 26, dkw[0])
    c.rect(3, 22, 27, 24, wod[3])
    c.hline(3, 27, 23, dkw[1])   # plank slat gap
    c.hline(3, 27, 25, ced[5])   # sunlit front edge
    c.hline(3, 27, 26, wod[2])

    # Upper 3/4 slatted timber shelf (x=2..28, y=9..14 -> 5px deep visible shelf)
    c.rect(2, 9, 28, 14, dkw[0])
    c.rect(3, 10, 27, 12, ced[3])
    c.hline(3, 27, 11, wod[2])   # plank slat gap
    c.hline(3, 27, 13, ced[5])   # sunlit front edge
    c.hline(3, 27, 14, wod[2])

    # Four sturdy corner timber posts (front left x=2..4, front right x=26..28) down to y=29
    for px0, hi in ((2, ced[4]), (26, wod[3])):
        c.rect(px0, 8, px0 + 2, 29, dkw[0])
        c.vline(px0 + 1, 9, 28, hi)
        c.px(px0 + 1, 8, ced[5])

    # --- Upper Shelf Left: Nested Twin Pewter Cauldrons (x=5..16, y=1..12) ---
    # Bottom medium pewter cauldron (x=5..16, y=6..12)
    c.ellipse(10.5, 9.5, 5.5, 3.0, kur[0])
    c.ellipse(10.5, 9.4, 4.6, 2.3, ibu[3])
    c.ellipse(9.2, 9.2, 2.8, 1.6, ibu[5])
    c.hline(6, 15, 7, ibu[6])    # rolled pewter rim
    c.px(5, 9, stl[4])           # side ring handle
    c.px(16, 9, stl[2])

    # Smaller upper pewter cauldron tilted/nested inside! (x=6..15, y=1..7)
    c.ellipse(10.5, 4.5, 4.4, 2.6, kur[0])
    c.ellipse(10.5, 4.5, 3.5, 1.9, ibu[4])
    c.px(8, 4, ibu[6])
    # Visible 3/4 dark interior opening of top cauldron (y=2..3)
    c.ellipse(10.5, 2.8, 3.5, 1.4, kur[0])
    c.hline(8, 13, 2, kur[2])
    c.hline(8, 13, 3, kur[1])
    c.hline(8, 13, 4, whi[5])    # gleaming front pewter lip!

    # --- Upper Shelf Right: Small Brass Cauldron & Graduated Scoops (x=17..25, y=4..12) ---
    c.ellipse(21.5, 8.8, 3.8, 2.8, cha[1])
    c.ellipse(21.5, 8.8, 3.0, 2.0, yel[3])
    c.px(20, 8, yel[5])
    c.hline(19, 24, 6, cha[0])   # dark 3/4 opening
    c.hline(19, 24, 7, yel[5])   # brass front lip
    # Pewter measuring scoop resting in front
    c.rect(16, 10, 18, 11, stl[5])
    c.px(15, 11, ced[4])

    # --- Lower Shelf Left: Heavy Inverted Reserve Pewter Cauldron (x=5..15, y=15..24) ---
    c.ellipse(10.0, 19.8, 5.2, 3.8, kur[0])
    c.ellipse(10.0, 19.8, 4.3, 3.0, stl[3])
    c.ellipse(8.8, 19.0, 2.6, 2.0, ibu[5])
    c.px(8, 18, ibu[6])
    c.hline(6, 14, 20, kur[2])   # cast-iron belly band
    c.hline(6, 14, 23, kur[1])   # resting rim on lower shelf

    # --- Lower Shelf Right: Stoneware Utensil Crock with Wooden Ladles & Scoops (x=17..25, y=14..24) ---
    # Utensil crock (x=18..24, y=18..24)
    c.rect(18, 18, 24, 24, stn[1])
    c.rect(19, 19, 23, 23, stn[5])
    c.vline(19, 19, 23, cre[5])
    c.hline(19, 23, 18, stn[2])
    # Fanning wooden stirring ladles & pewter scoop handles (y=14..18)
    for lx, ly, lc in [
        (18, 15, ced[5]), (19, 16, ced[4]), (19, 17, ced[4]), (17, 14, ced[6]),
        (21, 14, flw[4]), (21, 15, flw[3]), (21, 16, flw[3]), (21, 17, flw[2]),
        (24, 15, stl[6]), (23, 16, stl[5]), (23, 17, stl[4]),
    ]:
        c.px(lx, ly, lc)

    # Hanging long-handled wooden ladle on right upright post hook (x=28..30, y=12..21)
    c.px(28, 12, stl[4])  # iron hook peg
    c.vline(29, 13, 19, ced[4])
    c.vline(28, 13, 19, dkw[1])
    c.rect(28, 19, 30, 21, dkw[1])
    c.rect(29, 19, 30, 20, ced[5])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-pot-herb-dry (2x3 = 32x48, Class A)
# Free-standing timber frame hung with bundles of lavender, sage, dried roots,
# and garlic bulbs.
# ---------------------------------------------------------------------------
def make_herb_dry() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    strw = R["straw"]
    ear = R["earth"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadow under trestle runners
    c.rect(3, 45, 30, 46, asp[0])
    c.hline(4, 29, 47, asp[1])

    # --- Free-Standing Timber Drying Frame (x=2..29, y=3..45) ---
    # Bottom trestle runner feet (left x=2..8, right x=23..29, y=40..45)
    for fx0 in (2, 23):
        c.rect(fx0, 40, fx0 + 6, 45, dkw[0])
        c.rect(fx0 + 1, 41, fx0 + 5, 42, ced[4])  # 3/4 foot top plane
        c.hline(fx0 + 1, fx0 + 5, 42, ced[5])
        c.rect(fx0 + 1, 43, fx0 + 5, 44, wod[3])

    # Lower slatted drying tray shelf between posts (x=5..26, y=37..42)
    c.rect(5, 37, 26, 42, dkw[0])
    c.rect(6, 38, 25, 40, wod[4])
    c.hline(6, 25, 39, dkw[1])
    c.hline(6, 25, 41, ced[5])

    # Wicker herb basket & root bundle sitting on lower tray (y=35..40)
    c.rect(8, 35, 17, 40, sol[1])
    c.rect(9, 36, 16, 39, strw[3])
    c.hline(9, 16, 36, strw[4])
    # Sliced dried mushrooms & red rosehips inside basket
    for bx, by, bc in [(10, 36, cre[6]), (11, 37, cre[5]), (13, 36, red[4]), (14, 37, cre[6]), (15, 36, fol[4])]:
        c.px(bx, by, bc)
    # Tied dried root bundle on right of lower tray
    c.rect(19, 36, 24, 39, ear[2])
    c.hline(20, 23, 37, strw[4])
    c.px(21, 38, yel[4])

    # Tall twin upright timber posts (left x=4..6, right x=25..27, y=5..43)
    for px0, hi in ((4, ced[4]), (25, wod[3])):
        c.rect(px0, 5, px0 + 2, 43, dkw[0])
        c.vline(px0 + 1, 6, 42, hi)

    # Middle horizontal hanging cross-rail (x=5..26, y=22..24)
    c.rect(5, 22, 26, 24, dkw[0])
    c.hline(6, 25, 22, ced[5])
    c.hline(6, 25, 23, wod[3])
    # Iron hanging hooks along middle rail
    for hx in (9, 15, 21):
        c.px(hx, 23, stl[5])

    # Upper 3/4 Rectangular Timber Overhead Pergola Frame (x=2..29, y=3..9 -> 7px deep 3/4 top!)
    c.rect(2, 3, 29, 9, dkw[0])
    # Open 3/4 interior rectangle showing iron hanging rod spanning across (x=6..25, y=5..6)
    c.rect(6, 5, 25, 6, asp[1])
    c.hline(6, 25, 5, stl[4])   # rear iron herb-hanging rod
    # Rear, side, and front 3/4 timber beams of top frame
    c.hline(3, 28, 4, wod[4])   # rear beam top
    c.rect(3, 4, 5, 8, ced[4])  # left side beam top
    c.rect(26, 4, 28, 8, wod[3])  # right side beam top
    c.hline(3, 28, 7, ced[5])   # sunlit front beam top plane
    c.hline(3, 28, 8, wod[3])   # front beam fascia
    # Iron hooks under front top beam
    for hx in (8, 13, 18, 22):
        c.px(hx, 9, stl[5])

    # --- Upper Row of Hanging Botanical Bundles (y=10..21) ---
    # 1) Purple Lavender Bundle (x=7..10, y=10..20)
    c.hline(8, 9, 10, strw[4])  # twine tie
    c.rect(8, 11, 9, 13, fol[3])
    c.rect(7, 14, 10, 19, nav[2])
    for lx, ly, lc in [
        (8, 14, nav[4]), (9, 15, pnk[4]), (7, 16, nav[4]), (8, 17, pnk[4]),
        (9, 18, blu[4]), (8, 19, nav[4]), (8, 20, pnk[3]), (9, 20, nav[3]),
    ]:
        c.px(lx, ly, lc)

    # 2) Silver-Green Dried Sage Leaf Bundle (x=12..15, y=10..19)
    c.hline(13, 14, 10, strw[4])
    c.rect(12, 11, 15, 18, mid[2])
    c.rect(13, 12, 14, 17, mid[5])
    c.px(12, 14, mid[4])
    c.px(13, 13, mid[6])
    c.px(14, 16, mos[4])
    c.px(13, 19, mid[4])

    # 3) Braided White Garlic Bulb String (x=17..20, y=10..21)
    c.vline(18, 10, 12, strw[4])
    garlic_bulbs = [(17, 13), (19, 14), (17, 16), (19, 17), (18, 19)]
    for gx, gy in garlic_bulbs:
        c.rect(gx, gy, gx + 1, gy + 1, kin[2])
        c.px(gx, gy, whi[6])
        c.px(gx + 1, gy, cre[5])
        c.px(gx, gy + 1, cre[6])

    # 4) Dried Scarlet Rosehip & Rosemary Sprig (x=21..24, y=10..19)
    c.px(22, 10, strw[4])
    c.rect(21, 11, 24, 18, fol[1])
    c.vline(22, 11, 18, fol[3])
    for rx, ry, rc in [(21, 13, red[4]), (23, 14, red[5]), (22, 16, red[4]), (23, 17, org[4]), (22, 19, red[3])]:
        c.px(rx, ry, rc)

    # --- Lower Row of Hanging Roots & Herbs (y=24..35) ---
    # 1) Gnarled Mandrake & Ginseng Roots (x=7..11, y=24..34)
    c.hline(8, 9, 24, strw[4])
    c.rect(8, 25, 10, 30, sol[1])
    c.vline(9, 25, 31, ear[4])
    c.px(8, 27, strw[4])
    # Forked root legs
    c.px(7, 30, ear[3])
    c.px(7, 31, strw[3])
    c.px(8, 32, ear[4])
    c.px(8, 33, strw[3])
    c.px(10, 31, ear[3])
    c.px(11, 32, ear[4])
    c.px(11, 33, sol[2])

    # 2) Golden Chamomile & Yarrow Flower Bundle (x=13..17, y=24..34)
    c.hline(14, 15, 24, strw[4])
    c.rect(14, 25, 16, 29, fol[2])
    c.vline(14, 25, 28, fol[4])
    c.rect(13, 29, 17, 33, org[2])
    for cx_f, cy_f, cc in [
        (13, 30, yel[5]), (14, 29, yel[4]), (15, 30, cre[6]), (16, 30, yel[5]),
        (14, 31, org[4]), (15, 32, yel[5]), (13, 32, yel[4]), (16, 32, org[4]), (15, 34, yel[4]),
    ]:
        c.px(cx_f, cy_f, cc)

    # 3) Deep Woodland Mint & Violet Belladonna Bundle (x=19..23, y=24..35)
    c.hline(20, 21, 24, strw[4])
    c.rect(19, 25, 23, 33, grn[1])
    c.rect(20, 26, 22, 32, grn[3])
    for mx, my, mc in [(20, 27, grn[4]), (21, 29, pnk[4]), (22, 30, nav[4]), (20, 31, fol[5]), (21, 33, pnk[4]), (21, 34, grn[3])]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-pot-sink-basin (3x2 = 48x32, Class A)
# Deep carved grey stone lab trough sink with brass goose-neck taps and
# rinsed glass retorts.
# ---------------------------------------------------------------------------
def make_sink_basin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    mos = R["moss"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- Under-Sink Carved Stone Support Piers, Drainpipe & Scrub Bucket (y=20..29) ---
    # Central recessed stone archway cavity (x=11..35, y=21..28)
    c.rect(11, 21, 35, 28, pav[0])
    c.hline(11, 35, 21, stn[0])
    c.hline(11, 35, 22, pav[1])
    # Copper S-trap drainpipe beneath trough (x=17..20, y=22..28)
    c.rect(17, 22, 19, 27, cha[2])
    c.vline(18, 22, 27, org[4])
    c.hline(17, 20, 26, yel[4])

    # Wooden scrub bucket tucked under right side of arch (x=25..31, y=23..28)
    c.rect(25, 23, 31, 28, dkw[1])
    c.rect(26, 24, 30, 27, ced[4])
    c.hline(26, 30, 23, tea[4])  # soapy water rim in bucket
    c.hline(25, 31, 25, stl[3])  # iron bucket hoop
    c.px(30, 22, ced[5])         # scrub brush handle sticking out

    # Left & Right heavy carved stone support piers (x=3..11 and x=35..44, y=20..29)
    for px0, px1 in ((3, 11), (35, 44)):
        c.rect(px0, 20, px1, 29, stn[0])
        c.rect(px0 + 1, 21, px1 - 1, 28, con[3])
        c.vline(px0 + 1, 21, 28, con[4])
        c.hline(px0 + 1, px1 - 1, 25, con[1])  # masonry joint
        c.hline(px0 + 1, px1 - 1, 26, con[4])
        c.px(px0 + 2, 28, mos[2])
        c.px(px0 + 3, 27, mos[3])

    # --- Deep 3/4 Carved Grey Stone Trough Basin & Right Drainboard (x=2..45, y=9..21) ---
    c.rect(2, 9, 45, 21, stn[0])
    # Outer 3/4 stone rim plane (y=10..19)
    c.rect(3, 10, 44, 19, con[4])
    c.vline(3, 10, 19, con[5])

    # Deep recessed stone trough cavity (x=6..33, y=11..17)
    c.rect(6, 11, 33, 17, pav[1])
    # Inner rear & left stone trough walls showing 3D depth (y=11..13)
    c.rect(7, 11, 33, 13, con[2])
    c.vline(19, 11, 13, pav[1])  # inner stone block joint
    c.hline(7, 33, 13, til[1])   # wet waterline shadow

    # Shimmering cyan-tinted rinse water filling trough bottom (x=7..33, y=14..17)
    c.rect(7, 14, 33, 17, til[3])
    c.rect(8, 14, 32, 16, gls[4])
    c.hline(9, 25, 15, tea[4])   # faint emerald/cyan potion rinse swirl
    # Concentric water ripples around tap drips
    for rx, ry in [(13, 15), (15, 15), (14, 16), (26, 15), (28, 15)]:
        c.px(rx, ry, gls[6])
    c.px(14, 15, whi[6])

    # Soaking glass beaker partially submerged inside trough (x=19..23, y=12..16)
    c.rect(19, 13, 23, 16, gls[3])
    c.hline(19, 23, 12, gls[6])
    c.px(20, 12, whi[6])
    c.px(20, 14, gls[5])

    # Integrated grooved stone drainboard on right side (x=34..44, y=10..18)
    c.rect(34, 10, 44, 18, con[5])
    for gy in (12, 14, 16):
        c.hline(35, 43, gy, con[3])  # carved drainage runnels

    # Front thick carved stone apron lip of trough (y=18..20)
    c.hline(3, 44, 18, con[6])   # crisp sunlit front top edge
    c.hline(3, 44, 19, con[3])   # carved stone front fascia
    c.vline(16, 18, 20, con[2])  # stone block seam
    c.vline(31, 18, 20, con[2])
    c.hline(3, 44, 20, pav[1])

    # --- Raised Rear Stone Splashback Wall (x=2..45, y=5..10) ---
    c.rect(2, 5, 45, 10, stn[0])
    c.rect(3, 6, 44, 7, con[5])  # 3/4 stone splashback coping top
    c.hline(3, 44, 7, stn[6])
    c.rect(3, 8, 44, 9, con[3])  # splashback front face
    for jx in (15, 29):
        c.vline(jx, 6, 9, con[2])

    # --- Twin Arched Brass Goose-Neck Lab Faucets (x=11..15 and x=24..28, y=2..12) ---
    for tx in (11, 24):
        # Brass mounting escutcheon & cross valve handle at splashback (y=7..9)
        c.rect(tx, 7, tx + 2, 9, cha[2])
        c.px(tx + 1, 8, yel[5])
        c.hline(tx - 1, tx + 1, 9, org[4])
        # High arched brass goose-neck pipe curving forward to spout at tx+3
        for px_f, py_f, fc in [
            (tx + 1, 6, org[4]), (tx + 1, 5, yel[4]), (tx + 1, 4, yel[4]),
            (tx + 1, 3, yel[5]), (tx + 2, 2, yel[5]), (tx + 3, 2, yel[5]),
            (tx + 4, 3, yel[4]), (tx + 4, 4, org[4]), (tx + 4, 5, cha[3]),
        ]:
            c.px(px_f, py_f, fc)
            if c.get_a(px_f - 1, py_f) == 0:
                c.px(px_f - 1, py_f, cha[1])
        c.px(tx + 4, 6, yel[5])  # brass nozzle tip
        # Falling water droplets into trough!
        c.px(tx + 3, 10, whi[6])
        c.px(tx + 3, 12, gls[6])

    # --- Rinsed Glass Retort & Vial Drying on Right Stone Drainboard (x=35..43, y=7..17) ---
    # Clean upturned glass retort with curved swan beak pointing left into trough
    c.ellipse(39.5, 11.0, 3.0, 2.5, gls[2])
    c.ellipse(39.5, 11.0, 2.2, 1.8, gls[5])
    c.px(38, 10, whi[6])
    c.px(39, 10, whi[6])
    # Tapering glass retort neck & beak curving down-left (x=34..37, y=11..14)
    for rx_g, ry_g in [(37, 11), (36, 12), (35, 13), (34, 14)]:
        c.px(rx_g, ry_g, gls[6])
        c.px(rx_g, ry_g + 1, gls[3])
    # Small rinsed glass phial upright beside retort (x=41..43, y=13..17)
    c.rect(41, 13, 43, 17, gls[2])
    c.vline(42, 14, 16, gls[6])
    c.px(42, 13, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-pot-spill-dc (2x2 = 32x32, Class C, decal=True)
# Walkable stone floor decal of spilled glowing emerald potion puddle with
# cracked glass flecks.
# ---------------------------------------------------------------------------
def make_spill_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    grn = R["green"]
    fol = R["foliage"]
    tea = R["teal"]
    mid = R["midori"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    ced = R["cedar"]
    wod = R["wood"]

    # Flat walkable floor decal (Class C): ZERO vertical walls, ZERO drop shadow!
    # Organic multi-lobed puddle composed of 4 asymmetric lobes + splatter drops
    lobes = [
        (16.0, 15.5, 8.8, 5.6),
        (10.5, 11.5, 4.8, 3.5),
        (21.8, 19.2, 5.2, 3.6),
        (11.5, 20.5, 4.2, 2.8),
    ]

    # Layer 1: 1px damp dark-teal stone wet-halo contour (material-colored, zero black)
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 1.0, ry + 1.0, mid[0])
    # Satellite splatter droplets (outer damp ring)
    for sx, sy, sr in [(5.5, 7.5, 1.8), (25.5, 9.5, 2.0), (26.5, 15.0, 1.5), (18.5, 25.0, 1.8)]:
        c.ellipse(sx, sy, sr, sr * 0.8, mid[0])

    # Layer 2: Deep emerald liquid rim
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, grn[1])
    for sx, sy, sr in [(5.5, 7.5, 1.1), (25.5, 9.5, 1.3), (26.5, 15.0, 0.9), (18.5, 25.0, 1.1)]:
        c.ellipse(sx, sy, sr, sr * 0.75, grn[3])
    c.px(5, 7, grn[5])
    c.px(25, 9, fol[6])
    c.px(18, 25, grn[5])

    # Layer 3: Mid emerald potion body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.1, ry - 0.9, grn[3])

    # Layer 4: Radiant glowing emerald-cyan core
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx - 0.3, cy - 0.2, max(1.2, rx - 2.4), max(1.0, ry - 1.8), grn[4])
    c.ellipse(15.5, 15.0, 4.8, 2.8, grn[5])
    c.ellipse(10.5, 11.2, 2.2, 1.4, grn[5])
    c.ellipse(21.5, 19.0, 2.4, 1.5, tea[5])
    # Luminous fluorescent lime-emerald center swirl
    c.ellipse(15.2, 14.8, 2.8, 1.5, fol[6])
    c.px(10, 11, fol[6])
    c.px(21, 19, fol[6])

    # Wet liquid surface specular glints & fizzing potion bubbles
    for bx, by, bc in [
        (8, 10, whi[6]), (9, 10, gls[6]), (13, 12, whi[6]), (14, 12, gls[6]),
        (17, 14, whi[6]), (20, 18, whi[6]), (11, 19, gls[6]), (16, 17, tea[5]),
    ]:
        c.px(bx, by, bc)

    # --- Cracked Broken Glass Flask Neck, Cork Stopper & Sharp Glass Flecks ---
    # Rolled cork stopper at lower-left edge (x=4..6, y=21..23)
    c.rect(4, 21, 6, 23, wod[2])
    c.rect(4, 21, 5, 22, ced[5])
    c.px(5, 22, ced[4])

    # Shattered glass flask neck ring & jagged shard at x=7..11, y=18..22
    glass_neck = [
        (7, 19, gls[2]), (8, 18, gls[5]), (9, 18, whi[6]), (10, 19, gls[6]),
        (7, 20, whi[6]), (8, 21, gls[6]), (9, 21, cwh[4]), (10, 20, gls[3]),
        (11, 21, whi[6]), (11, 22, gls[4]),
    ]
    for gx, gy, gc in glass_neck:
        c.px(gx, gy, gc)

    # Scattered sharp cracked glass flecks across & beside the glowing spill
    glass_flecks = [
        # Upper-right shard
        (19, 11, gls[3]), (20, 11, whi[6]), (21, 12, gls[6]),
        # Right-edge shard
        (24, 18, whi[6]), (25, 18, gls[5]), (24, 19, cwh[4]),
        # Lower-center fleck
        (14, 22, whi[6]), (15, 22, gls[5]),
        # Upper-center tiny glint shard
        (15, 9, gls[6]), (16, 9, whi[6]),
    ]
    for gx, gy, gc in glass_flecks:
        c.px(gx, gy, gc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-pot-brass-still", 3, 2, "Class A", make_brass_still),
    ("wz-w01-pot-iron-cauld", 2, 2, "Class A", make_iron_cauld),
    ("wz-w01-pot-ingredient-cb", 3, 3, "Class A", make_ingredient_cb),
    ("wz-w01-pot-mortar-desk", 2, 2, "Class A", make_mortar_desk),
    ("wz-w01-pot-vial-rack", 2, 2, "Class A", make_vial_rack),
    ("wz-w01-pot-crystal-vat", 2, 3, "Class A", make_crystal_vat),
    ("wz-w01-pot-cauld-stack", 2, 2, "Class A", make_cauld_stack),
    ("wz-w01-pot-herb-dry", 2, 3, "Class A", make_herb_dry),
    ("wz-w01-pot-sink-basin", 3, 2, "Class A", make_sink_basin),
    ("wz-w01-pot-spill-dc", 2, 2, "Class C", make_spill_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> dict[str, int]:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    av = len(alphas - {0, 255})
    assert av == 0, f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    pv = 0
    pure_black = 0
    for r, g, b in opaque:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += 1
        if rgb not in allowed_rgbs:
            pv += 1
    assert pure_black == 0, f"{name}: {pure_black} pure #000000 pixels!"
    assert pv == 0, f"{name}: {pv} off-palette pixels!"
    return {"opaque_px": int(len(opaque)), "pv": pv, "av": av, "pure_black": pure_black}


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b02 Potions & Alchemy Lab (4x QA + 1x | fable-city.json)",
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

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        stats = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"OK {out_path.name:28s} | {canvas.w:2d}x{canvas.h:2d}px ({wt}x{ht}) | {fcls} | "
            f"opaque={stats['opaque_px']:4d} pv={stats['pv']} av={stats['av']} black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} ({PREVIEW_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
