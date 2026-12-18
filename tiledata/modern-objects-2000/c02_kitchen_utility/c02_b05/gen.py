#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c02_b05.
Kitchen Storage, Pantries & Upper Cabinets (10 items).
Locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if c is None else c

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c: tuple[int, int, int, int] | None,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def outline_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        c: tuple[int, int, int, int],
        corners: bool = True,
    ) -> None:
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y0, c)
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y1, c)
        self.vline(x0, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)
        self.vline(x1, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c02-pantry-cabinet-open (2x3 = 32x48, Class A)
#    Tall wooden pantry shelf stocked with glass pasta jars, cereal boxes,
#    olive oil bottles, and woven baskets
# ---------------------------------------------------------------------------
def draw_pantry_cabinet_open() -> Path:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    gl = R["glass"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    gr = R["green"]
    bl = R["blue"]
    st = R["straw"]
    pv = R["pavement"]

    # Ground contact shadow (right & bottom)
    c.hline(3, 30, 46, pv[0])
    c.vline(30, 6, 45, pv[1])

    # Main vertical cabinet outer frame (x=2..29, y=1..45)
    c.rect(2, 1, 29, 45, wd[1])
    c.outline_box(2, 1, 29, 45, dw[0], corners=True)

    # 6px 3/4 horizontal top plane (y=2..6) + 1px front lip (y=7) + 2px eave shadow (y=8..9)
    c.rect(3, 2, 28, 6, cd[4])
    c.hline(3, 28, 2, cd[5])  # top-rear bevel catch
    # Subtle oak woodgrain streaks on top surface
    for gx, gy in [(6, 4), (7, 4), (8, 4), (16, 3), (17, 3), (22, 5), (23, 5), (24, 5)]:
        c.set(gx, gy, cd[3])
    for gx, gy in [(10, 5), (11, 5), (19, 4), (20, 4)]:
        c.set(gx, gy, cd[5])
    # Crisp 1px front lip highlight
    c.hline(2, 29, 7, cd[6])
    c.set(2, 7, wd[1])
    c.set(29, 7, wd[1])
    # Cornice molding + deep eave shadow
    c.hline(3, 28, 8, wd[2])
    c.hline(4, 27, 9, dw[1])

    # Left & right vertical oak stiles (x=2..4, x=27..29)
    c.rect(3, 8, 4, 44, cd[4])
    c.vline(4, 8, 44, cd[3])
    c.rect(27, 8, 28, 44, cd[3])
    c.vline(28, 8, 44, wd[3])

    # Interior recessed dark-oak back panel (x=5..26, y=9..42)
    c.rect(5, 9, 26, 42, dw[2])
    for vx in range(8, 26, 4):
        c.vline(vx, 9, 42, dw[1])  # subtle vertical tongue-and-groove planks

    # Shelf helper (y_shelf = top of plank, front edge at y_shelf+1)
    shelf_ys = [17, 25, 34, 42]
    for sy in shelf_ys:
        c.hline(5, 26, sy, cd[3])
        c.hline(4, 27, sy + 1, cd[5])
        if sy < 42:
            c.hline(5, 26, sy + 2, dw[0])  # under-shelf cast shadow

    # --- TIER 1 (y=10..16): 4 Glass Pasta & Grain Jars ---
    # Jar 1: Tall spaghetti jar (x=6..9, y=10..16)
    c.rect(6, 11, 9, 16, yl[3])
    c.vline(6, 11, 16, gl[5])
    c.vline(7, 12, 16, yl[4])  # bright pasta strands
    c.vline(9, 11, 16, yl[2])
    c.hline(6, 9, 10, cd[4])   # cork/wood lid
    c.set(6, 12, wh[6])        # glass glint

    # Jar 2: Red tomato/lentil jar (x=11..14, y=11..16)
    c.rect(11, 12, 14, 16, rd[3])
    c.vline(11, 12, 16, gl[5])
    c.rect(12, 13, 13, 15, rd[4])
    c.hline(11, 14, 11, cd[4])
    c.set(12, 14, wh[5])       # tiny white label

    # Jar 3: Farfalle / oats jar (x=16..19, y=10..16)
    c.rect(16, 11, 19, 16, R["cream"][4])
    c.vline(16, 11, 16, gl[5])
    c.hline(16, 19, 10, cd[4])
    c.rect(17, 13, 18, 14, bl[3])  # blue pantry label

    # Jar 4: Green herbs / pickles jar (x=21..24, y=12..16)
    c.rect(21, 13, 24, 16, R["foliage"][3])
    c.set(22, 14, R["foliage"][5])
    c.vline(21, 13, 16, gl[4])
    c.hline(21, 24, 12, wh[5])

    # --- TIER 2 (y=19..24): Cereal Boxes & Flour Tin ---
    # Box 1: Red/Yellow cornflakes box (x=6..10, y=19..24)
    c.rect(6, 19, 10, 24, rd[3])
    c.hline(6, 10, 19, rd[4])  # box top edge
    c.vline(6, 19, 24, rd[4])
    c.rect(7, 20, 9, 21, yl[4])  # banner
    c.rect(7, 22, 9, 23, wh[5])  # cereal bowl graphic
    c.set(8, 22, og[3])

    # Box 2: Blue granola/oatmeal box (x=12..16, y=20..24)
    c.rect(12, 20, 16, 24, bl[3])
    c.hline(12, 16, 20, bl[4])
    c.hline(13, 15, 22, yl[4])
    c.set(14, 23, wh[6])

    # Canister 3: Cream enamel flour canister + small jam jar (x=18..22, 23..25)
    c.rect(18, 20, 21, 24, wh[5])
    c.vline(21, 20, 24, wh[3])
    c.hline(18, 21, 19, cd[3])
    c.hline(19, 20, 22, bl[3])
    c.rect(23, 21, 25, 24, og[3])  # marmalade jar
    c.hline(23, 25, 21, wh[6])

    # --- TIER 3 (y=27..33): Olive Oil, Vinegar, Canned Goods, Honey ---
    # Tall emerald olive oil bottle (x=6..8, y=27..33)
    c.rect(6, 29, 8, 33, gr[2])
    c.vline(6, 29, 33, gr[4])
    c.set(7, 28, gr[3])
    c.set(7, 27, yl[4])  # gold pourer cap
    c.rect(7, 30, 8, 31, R["cream"][5])  # oil label

    # Amber balsamic/oil bottle (x=10..12, y=28..33)
    c.rect(10, 30, 12, 33, og[2])
    c.vline(10, 30, 33, og[4])
    c.set(11, 29, og[3])
    c.set(11, 28, rd[3])
    c.set(11, 31, yl[5])

    # Stacked tomato cans (x=14..17, y=29..33) & (x=18..21, y=30..33)
    c.rect(14, 29, 17, 33, rd[3])
    c.hline(14, 17, 29, R["steel"][5])
    c.hline(14, 17, 31, wh[5])
    c.rect(18, 30, 21, 33, bl[3])
    c.hline(18, 21, 30, R["steel"][5])
    c.set(19, 32, wh[6])

    # Golden honey pot (x=22..25, y=30..33)
    c.rect(22, 31, 25, 33, yl[3])
    c.set(23, 31, yl[5])
    c.hline(22, 25, 30, wd[4])

    # --- TIER 4 (y=36..41): Two Woven Rattan Storage Baskets ---
    for bx in (6, 16):
        c.rect(bx, 36, bx + 9, 41, st[3])
        c.hline(bx, bx + 9, 36, st[5])  # top woven rim
        # Checkerboard rattan texture
        for wy in range(37, 42):
            for wx in range(bx, bx + 10):
                if (wx + wy) % 2 == 0:
                    c.set(wx, wy, st[4] if wx < bx + 6 else st[2])
                else:
                    c.set(wx, wy, st[2] if wx < bx + 8 else st[1])
        # Cut-out hand grip slot
        c.hline(bx + 3, bx + 6, 38, dw[1])

    # Base toe-kick plinth (y=44..45)
    c.rect(3, 44, 28, 44, wd[2])
    c.rect(4, 45, 27, 45, dw[1])
    c.rect(3, 44, 4, 45, cd[3])
    c.rect(27, 44, 28, 45, wd[2])

    return c.save("mo2k-c02-pantry-cabinet-open")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-pantry-doors-white (2x3 = 32x48, Class A)
#    Tall clean cream-white pantry cupboard with louvered upper doors & brass handles
# ---------------------------------------------------------------------------
def draw_pantry_doors_white() -> Path:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Contact shadow
    c.hline(3, 30, 46, pv[0])
    c.vline(30, 6, 45, pv[1])

    # Outer cabinet silhouette (x=2..29, y=1..45) with material-colored outline
    c.rect(2, 1, 29, 45, wh[4])
    c.outline_box(2, 1, 29, 45, wh[0], corners=True)

    # 6px horizontal top plane (y=2..6) + 1px bright front lip (y=7) + 2px cornice/eave shadow (y=8..9)
    c.rect(3, 2, 28, 6, wh[4])
    c.hline(3, 28, 2, wh[5])
    c.rect(4, 3, 22, 5, cr[5])  # warm cream-white top plane clearly distinct from front lip
    c.hline(3, 28, 6, wh[3])    # subtle crease before crown lip
    c.hline(2, 29, 7, wh[6])    # crisp 1px bright front crown lip
    c.set(2, 7, wh[0])
    c.set(29, 7, wh[0])
    c.hline(3, 28, 8, wh[2])    # under-crown molding
    c.hline(3, 28, 9, wh[1])    # crisp eave shadow

    # Left/right outer stiles
    c.vline(3, 10, 43, wh[5])
    c.vline(28, 10, 43, wh[3])

    # Center door gap seam (x=15..16)
    c.vline(15, 10, 27, wh[1])
    c.vline(16, 10, 27, wh[5])

    # --- Upper Double Louvered Doors (y=10..27) ---
    # Left door frame (x=4..14), Right door frame (x=17..27)
    for dx0, dx1 in [(4, 14), (17, 27)]:
        c.rect(dx0, 10, dx1, 27, wh[5])
        c.vline(dx1, 10, 27, wh[3])
        # Recessed louver panel (dx0+2 .. dx1-2, y=12..25)
        c.rect(dx0 + 1, 12, dx1 - 1, 25, wh[3])
        c.vline(dx0 + 1, 12, 25, wh[1])
        c.hline(dx0 + 1, dx1 - 1, 12, wh[1])
        # Crisp louver slats inside panel
        for ly in range(13, 25, 2):
            c.hline(dx0 + 2, dx1 - 2, ly, wh[5])      # lit louver blade
            c.hline(dx0 + 2, dx1 - 2, ly + 1, wh[2])  # louver slot shadow

    # Brass vertical handles on upper doors (x=13, x=18, y=21..25)
    for hx in (13, 18):
        c.vline(hx, 21, 24, yl[4])
        c.set(hx, 21, yl[5])
        c.set(hx, 25, wh[1])  # tiny handle shadow

    # Mid-waist molding rail (y=28..29) + 1px shadow (y=30)
    c.hline(3, 28, 28, wh[6])
    c.hline(3, 28, 29, cr[4])
    c.hline(4, 27, 30, wh[1])

    # --- Lower Double Shaker Cupboard Doors (y=31..42) ---
    c.vline(15, 31, 42, wh[1])
    c.vline(16, 31, 42, wh[5])
    for dx0, dx1 in [(4, 14), (17, 27)]:
        c.rect(dx0, 31, dx1, 42, wh[5])
        c.vline(dx1, 31, 42, wh[3])
        # Recessed shaker panel
        c.rect(dx0 + 2, 33, dx1 - 2, 40, wh[4])
        c.hline(dx0 + 2, dx1 - 2, 33, wh[2])
        c.vline(dx0 + 2, 33, 40, wh[2])
        c.hline(dx0 + 2, dx1 - 2, 40, wh[6])
        c.vline(dx1 - 2, 34, 40, wh[6])

    # Brass knobs on lower doors
    for kx in (13, 18):
        c.set(kx, 34, yl[5])
        c.set(kx, 35, yl[2])

    # Base plinth & short tapered feet with recessed toe-kick (y=43..45)
    c.hline(3, 28, 43, wh[3])
    c.rect(3, 44, 5, 45, wh[4])
    c.rect(26, 44, 28, 45, wh[3])
    c.rect(6, 44, 25, 45, cw[0])  # recessed toe-kick shadow

    return c.save("mo2k-c02-pantry-doors-white")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-upper-cab-glass (3x2 = 48x32, Class A)
#    Wall-mounted oak-and-glass kitchen upper cabinet displaying stacked
#    white bowls, mugs, and tea tins
# ---------------------------------------------------------------------------
def draw_upper_cab_glass() -> Path:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    gl = R["glass"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    pk = R["pink"]
    nv = R["navy"]
    pv = R["pavement"]

    # Wall drop shadow (bottom y=28..29 & right x=46)
    c.rect(4, 28, 46, 29, pv[1])
    c.hline(5, 45, 28, pv[0])
    c.vline(46, 5, 28, pv[1])

    # Main wall cabinet box (x=2..45, y=1..27)
    c.rect(2, 1, 45, 27, cd[3])
    c.outline_box(2, 1, 45, 27, dw[0], corners=True)

    # 6px horizontal oak top plane (y=2..6) + 1px front lip (y=7) + 2px eave shadow (y=8..9)
    c.rect(3, 2, 44, 6, cd[4])
    c.hline(3, 44, 2, cd[5])
    for gx, gy in [(8, 4), (9, 4), (10, 4), (21, 3), (22, 3), (34, 5), (35, 5), (36, 5)]:
        c.set(gx, gy, cd[3])
    for gx, gy in [(14, 5), (15, 5), (28, 4), (29, 4)]:
        c.set(gx, gy, cd[5])
    c.hline(2, 45, 7, cd[6])
    c.set(2, 7, dw[0])
    c.set(45, 7, dw[0])
    c.hline(3, 44, 8, wd[2])
    c.hline(3, 44, 9, wd[1])

    # 3 Equal Oak-Framed Glass Doors:
    # Door 1: x=3..16, Door 2: x=17..30, Door 3: x=31..44 (y=10..26)
    bays = [(3, 16), (17, 30), (31, 44)]
    for idx, (bx0, bx1) in enumerate(bays):
        # Oak door stiles & rails
        c.rect(bx0, 10, bx1, 26, cd[4])
        c.vline(bx0, 10, 26, cd[5] if idx == 0 else cd[4])
        c.vline(bx1, 10, 26, wd[2])
        c.hline(bx0, bx1, 26, wd[3])
        # Inner glass window opening (bx0+2 .. bx1-2, y=11..24)
        gx0, gx1 = bx0 + 2, bx1 - 2
        c.outline_box(gx0 - 1, 11, gx1 + 1, 25, wd[1])
        c.rect(gx0, 11, gx1, 24, gl[1])
        # Interior middle wooden shelf (y=18)
        c.hline(gx0, gx1, 18, cd[3])
        c.hline(gx0, gx1, 19, gl[0])

    # --- Contents inside Bay 1 (x=5..14): Stacked White Bowls & Pastel Mugs ---
    # Top shelf (y=12..17): two stacks of white porcelain bowls
    c.rect(6, 14, 9, 17, wh[5])
    c.hline(6, 9, 14, wh[6])
    c.hline(6, 9, 16, wh[3])
    c.rect(11, 15, 13, 17, wh[5])
    c.hline(11, 13, 15, wh[6])
    # Bottom shelf (y=20..24): 3 colorful ceramic mugs
    c.rect(6, 21, 8, 24, pk[4])
    c.hline(6, 8, 21, wh[6])
    c.rect(10, 21, 12, 24, tl[4])
    c.hline(10, 12, 21, wh[6])

    # --- Contents inside Bay 2 (x=19..28): Decorative Tea Tins & Teapot ---
    # Top shelf (y=12..17): 3 tea tins (teal, coral-red, navy) with gold lids
    c.rect(19, 13, 21, 17, tl[3])
    c.hline(19, 21, 13, yl[4])
    c.set(20, 15, wh[5])
    c.rect(23, 13, 25, 17, rd[3])
    c.hline(23, 25, 13, yl[4])
    c.set(24, 15, wh[5])
    c.rect(26, 14, 28, 17, nv[3])
    c.hline(26, 28, 14, yl[4])
    # Bottom shelf (y=20..24): White ceramic teapot & stacked plates
    c.rect(20, 21, 23, 24, wh[5])
    c.hline(21, 22, 20, wh[6])
    c.set(19, 22, wh[6])  # spout
    c.set(24, 22, wh[4])  # handle
    c.rect(25, 22, 28, 24, wh[5])
    c.hline(25, 28, 22, wh[6])

    # --- Contents inside Bay 3 (x=33..42): Glass Tumblers & Stacked Dinnerware ---
    # Top shelf (y=12..17): 3 clear glass tumblers/goblets
    for tx in (34, 37, 40):
        c.rect(tx, 13, tx + 1, 17, gl[4])
        c.vline(tx, 13, 17, gl[6])
    # Bottom shelf (y=20..24): Stacked white plates & warm wooden salad bowl
    c.rect(33, 22, 37, 24, wh[5])
    c.hline(33, 37, 22, wh[6])
    c.hline(33, 37, 23, wh[3])
    c.rect(39, 21, 42, 24, cd[4])
    c.hline(39, 42, 21, cd[6])

    # Crisp diagonal glass reflection streaks overlaid on top of each pane + brass knobs
    for idx, (bx0, bx1) in enumerate(bays):
        gx0 = bx0 + 2
        for d in range(4):
            c.set(gx0 + 1 + d, 15 - d, gl[6])
            c.set(gx0 + 2 + d, 15 - d, gl[4])
        for d in range(3):
            c.set(gx0 + 6 + d, 23 - d, gl[5])
        # Brass door knobs
        kx = bx1 - 1 if idx == 0 else bx0 + 1
        c.set(kx, 23, yl[5])
        c.set(kx, 24, wd[1])

    # Warm subtle under-cabinet task glow along wall shadow top
    c.hline(6, 42, 28, yl[3])

    return c.save("mo2k-c02-upper-cab-glass")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-upper-cab-plain (3x2 = 48x32, Class A)
#    Sleek handleless matte-white wall-mounted kitchen upper cabinet with
#    warm under-cabinet LED strip
# ---------------------------------------------------------------------------
def draw_upper_cab_plain() -> Path:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    pv = R["pavement"]

    # Right-side wall shadow
    c.vline(46, 5, 28, pv[2])

    # Main sleek handleless cabinet body (x=2..45, y=1..26)
    c.rect(2, 1, 45, 26, wh[5])
    c.outline_box(2, 1, 45, 26, cw[0], corners=True)

    # 6px horizontal matte-white top plane (y=2..6) + 1px crisp front lip (y=7)
    c.rect(3, 2, 44, 6, cw[4])
    c.hline(3, 44, 2, wh[5])
    c.rect(4, 3, 34, 5, wh[4])  # smooth matte top plane distinct from bright front edge
    # Subtle structural carcass seams on top at x=16 and x=30
    c.vline(16, 2, 6, cw[2])
    c.vline(30, 2, 6, cw[2])
    # Crisp 1px bright front lip
    c.hline(2, 45, 7, wh[6])
    c.set(2, 7, cw[0])
    c.set(45, 7, cw[0])

    # 2px recessed shadow reveal above flush handleless doors (y=8..9)
    c.hline(3, 44, 8, cw[2])
    c.hline(3, 44, 9, cw[1])

    # 3 Flush Handleless Bi-Fold Matte-White Doors (x=3..15, 17..29, 31..44, y=10..25)
    bays = [(3, 15), (17, 29), (31, 44)]
    for bx0, bx1 in bays:
        # Upper lift panel (y=10..17)
        c.rect(bx0, 10, bx1, 17, wh[6])
        c.rect(bx0 + 3, 12, bx1, 17, wh[5])
        c.vline(bx0, 10, 17, wh[6])
        c.hline(bx0, bx1, 17, cw[3])
        # Subtle horizontal bi-fold seam (y=18)
        c.hline(bx0, bx1, 18, cw[1])
        # Lower lift panel (y=19..24)
        c.rect(bx0, 19, bx1, 24, wh[5])
        c.hline(bx0, bx1, 19, wh[6])
        c.vline(bx0, 19, 24, wh[6])
        c.rect(bx1 - 3, 20, bx1, 24, wh[4])
        # Recessed finger-pull channel at bottom of door (y=25)
        c.hline(bx0, bx1, 25, cw[2])

    # Vertical door gap reveals (x=16, x=30)
    c.vline(16, 10, 25, cw[0])
    c.vline(30, 10, 25, cw[0])

    # Under-cabinet aluminum LED housing & glowing warm LED task light strip (y=26..30)
    c.hline(3, 44, 26, st[2])   # recessed aluminum channel
    c.hline(4, 43, 27, yl[5])   # bright warm-white LED core (#f8eca0)
    c.set(4, 27, yl[4])
    c.set(43, 27, yl[4])
    # Warm wall wash halo underneath (opaque palette tones!)
    c.hline(4, 43, 28, yl[4])
    c.hline(6, 41, 29, cr[4])
    c.hline(9, 38, 30, cr[3])

    return c.save("mo2k-c02-upper-cab-plain")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-spice-rack-wall (2x1 = 32x16, Class B)
#    Slim oak kitchen wall rail with colorful glass spice jars above and
#    hanging ladle, whisk, and spatula
# ---------------------------------------------------------------------------
def draw_spice_rack_wall() -> Path:
    c = Canvas(2, 1)  # 32x16
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    rd = R["red"]
    yl = R["yellow"]
    fl = R["foliage"]
    og = R["orange"]
    gl = R["glass"]
    pv = R["pavement"]

    # Slim oak wall shelf (x=2..29, y=5..7) — Class B proportional 2px top + 1px front lip
    c.rect(2, 5, 29, 7, cd[4])
    c.hline(3, 28, 5, cd[5])   # 3/4 shelf top rear strip
    c.hline(2, 29, 6, cd[5])   # 3/4 shelf top front
    c.hline(2, 29, 7, cd[6])   # 1px front oak edge highlight
    c.hline(2, 29, 8, wd[1])   # underside oak shadow + wall shadow
    c.vline(1, 5, 8, dw[0])
    c.vline(30, 5, 8, dw[0])

    # 6 Colorful Glass Spice Jars resting on the oak shelf (y=1..6)
    jars = [
        (4, rd[3], rd[4]),     # paprika
        (8, yl[3], yl[4]),     # turmeric
        (12, fl[3], fl[5]),    # dried basil
        (16, og[2], og[4]),    # cinnamon
        (20, wh[4], wh[6]),    # sea salt
        (24, R["stone"][2], R["stone"][4]),  # black pepper
    ]
    for jx, c_dark, c_lit in jars:
        # Cork/steel cap (y=1)
        c.hline(jx, jx + 2, 1, st[4])
        c.set(jx, 1, st[6])
        # Glass jar body (y=2..6)
        c.rect(jx, 2, jx + 2, 6, c_dark)
        c.vline(jx, 2, 6, c_lit)
        c.set(jx, 2, gl[6])    # glass highlight pixel
        c.set(jx + 1, 4, wh[6])  # tiny spice label dot
        c.vline(jx + 3, 2, 6, dw[1])  # crisp separation shadow between jars

    # Iron wall brackets & steel hanging rail (y=9)
    c.rect(3, 8, 4, 10, kr[1])
    c.rect(27, 8, 28, 10, kr[1])
    c.hline(5, 26, 9, st[4])
    c.hline(5, 20, 9, st[5])   # bright brushed steel rail catchlight

    # Hanging Kitchen Utensils (y=9..15) with subtle 1px right wall shadow
    # 1) Soup Ladle (x=6..9)
    c.set(7, 9, kr[1])         # hook
    c.vline(7, 10, 13, st[5])
    c.vline(8, 10, 13, pv[2])  # wall shadow
    c.rect(6, 13, 8, 15, st[4])
    c.set(6, 13, st[6])
    c.set(7, 14, st[2])        # bowl hollow
    c.set(9, 14, pv[2])

    # 2) Wire Balloon Whisk (x=12..14)
    c.set(13, 9, kr[1])
    c.vline(13, 10, 11, kr[2])
    c.rect(12, 12, 14, 14, st[4])
    c.set(13, 13, pv[3])       # open wire center
    c.set(13, 15, st[5])

    # 3) Slotted Spatula Turner (x=17..19)
    c.set(18, 9, kr[1])
    c.vline(18, 10, 12, kr[2])
    c.rect(17, 12, 19, 15, kr[2])
    c.vline(17, 12, 15, st[4])
    c.set(18, 13, st[5])       # slot highlight
    c.set(20, 13, pv[2])

    # 4) Mini Copper Saucepan / Measuring Skillet (x=22..25)
    c.set(24, 9, kr[1])
    c.vline(24, 10, 11, og[3])
    c.rect(22, 12, 25, 15, og[3])
    c.rect(22, 12, 24, 14, og[4])
    c.set(23, 13, og[5])       # copper sheen
    c.vline(26, 13, 15, pv[2])

    return c.save("mo2k-c02-spice-rack-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-baker-rack-steel (2x3 = 32x48, Class C)
#    Open black-iron and oak kitchen baker's rack holding cast-iron Dutch oven,
#    bread box, and mixing bowls
# ---------------------------------------------------------------------------
def draw_baker_rack_steel() -> Path:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    st = R["steel"]
    sw = R["straw"]
    pv = R["pavement"]

    # Ground contact shadow connecting rear & front feet (3/4 open-frame depth!)
    c.hline(4, 28, 43, pv[2])
    c.hline(3, 29, 46, pv[0])
    c.rect(4, 44, 28, 45, pv[1])

    # --- Open Rear Black-Iron Frame Posts & Cross-Brace Wire ---
    # Rear posts inset at x=5 and x=26, terminating at y=43 (3px higher than front feet y=46!)
    c.vline(5, 3, 43, kr[1])
    c.vline(26, 3, 43, kr[1])
    c.hline(5, 26, 2, kr[2])   # top decorative iron header bar
    c.hline(6, 25, 4, kr[1])   # double iron scroll bar
    for sx in (9, 13, 18, 22):
        c.set(sx, 3, kr[2])

    # Subtle X-brace tension rod on open upper back (y=11..20)
    for i in range(10):
        c.set(7 + int(i * 1.7), 11 + i, kr[2])
        c.set(24 - int(i * 1.7), 11 + i, kr[2])

    # --- Upper Narrow Hutch Oak Shelf (y=8..10) ---
    c.rect(4, 8, 27, 9, cd[4])
    c.hline(4, 27, 8, cd[5])
    c.hline(3, 28, 10, cd[6])  # 1px front plank lip
    # Items on top hutch shelf:
    # 1. Potted green kitchen basil (x=6..10, y=3..8)
    c.rect(7, 6, 9, 8, R["brick"][4])
    c.vline(7, 6, 8, R["brick"][5])
    c.rect(6, 4, 10, 5, fl[3])
    c.set(7, 3, fl[5])
    c.set(9, 3, fl[4])
    c.set(6, 4, fl[5])
    # 2. Two ceramic canisters (coffee & sugar, x=13..16, x=18..21)
    c.rect(13, 5, 16, 8, wh[5])
    c.hline(13, 16, 4, cd[4])
    c.set(14, 6, bl[3])
    c.rect(18, 5, 21, 8, tl[4])
    c.hline(18, 21, 4, cd[4])
    c.set(19, 6, wh[6])
    # 3. Cookbook stack on right (x=23..25, y=4..8)
    c.vline(23, 4, 8, rd[3])
    c.vline(24, 5, 8, yl[4])
    c.vline(25, 4, 8, bl[3])

    # --- Main Counter-Depth Butcher-Block Worktop (y=21..25) ---
    c.rect(3, 21, 28, 24, cd[4])
    c.hline(4, 27, 21, cd[5])
    c.hline(3, 28, 25, cd[6])  # bright oak front edge
    c.hline(4, 27, 26, wd[1])  # under-counter shadow

    # On Main Worktop Left: Cream & Oak Roll-Top Bread Box (x=5..15, y=15..23)
    c.rect(5, 16, 15, 23, cr[5])
    c.hline(6, 14, 15, cr[6])  # curved roll-top crown
    c.vline(5, 16, 23, cd[4])  # wooden side cheek
    c.vline(15, 16, 23, cd[3])
    c.hline(6, 14, 19, cr[3])  # roll-top seam
    c.hline(9, 11, 21, cd[3])  # little wooden handle
    # Golden baguette tip peeking slightly beside bread box
    c.rect(14, 22, 16, 23, og[4])
    c.set(15, 22, yl[5])

    # On Main Worktop Right: Enameled Red-Orange Cast-Iron Dutch Oven (x=18..26, y=16..23)
    c.rect(18, 18, 26, 23, rd[3])
    c.rect(19, 19, 23, 22, rd[4])
    c.set(17, 19, kr[1])       # cast-iron side loop handle left
    c.set(27, 19, kr[1])       # cast-iron side loop handle right
    # Elliptical 3/4 lid + brass knob
    c.hline(19, 25, 17, rd[5])
    c.hline(18, 26, 18, og[4])
    c.hline(21, 23, 16, yl[5])  # brass lid knob

    # --- Lower Oak Shelf 1 (y=32..35): Nested Mixing Bowls ---
    c.rect(4, 32, 27, 34, cd[3])
    c.hline(3, 28, 35, cd[5])
    # Large blue ceramic mixing bowl + nested white bowl (x=6..14, y=28..33)
    c.rect(6, 30, 14, 33, bl[3])
    c.rect(7, 30, 11, 32, bl[4])
    c.hline(6, 14, 29, wh[6])  # nested white bowl rim
    c.hline(7, 13, 28, wh[4])
    # Brushed stainless steel prep bowl Stack (x=17..25, y=29..33)
    c.rect(17, 30, 25, 33, st[4])
    c.rect(18, 30, 21, 32, st[6])
    c.hline(17, 25, 29, st[5])
    c.hline(18, 24, 30, st[2])  # elliptical inner rim

    # --- Bottom Slatted Iron Shelf (y=41..43): Woven Basket & Flour Sack ---
    c.rect(4, 41, 27, 42, kr[2])
    c.hline(3, 28, 43, kr[4])
    # Woven storage basket (x=6..15, y=37..42)
    c.rect(6, 37, 15, 42, sw[3])
    c.hline(6, 15, 37, sw[5])
    for wx in range(6, 16, 2):
        c.set(wx, 39, sw[4])
        c.set(wx + 1 if wx + 1 < 16 else wx, 40, sw[2])
    c.hline(9, 12, 39, dw[1])
    # Linen grain sack / baking pans (x=18..25, y=38..42)
    c.rect(18, 38, 25, 42, cr[4])
    c.hline(19, 24, 37, cr[5])
    c.hline(19, 24, 40, rd[3])  # red stripe on flour sack

    # --- Front Left & Right Vertical Black-Iron Uprights (drawn last in foreground!) ---
    # Connect diagonal side scrolls from rear header (5,3) & (26,3) to front posts (3,7) & (28,7)
    c.set(4, 5, kr[2])
    c.set(3, 6, kr[4])  # iron finial cap left
    c.set(4, 6, kr[2])
    c.set(27, 5, kr[1])
    c.set(27, 6, kr[3])  # iron finial cap right
    c.set(28, 6, kr[1])
    c.vline(3, 7, 46, kr[2])
    c.vline(4, 7, 46, kr[3])   # cylindrical iron highlight
    c.vline(2, 21, 46, kr[0])  # outer dark iron silhouette on lower deeper section
    c.vline(27, 7, 46, kr[2])
    c.vline(28, 7, 46, kr[1])
    c.vline(29, 21, 46, kr[0])

    return c.save("mo2k-c02-baker-rack-steel")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-wine-rack-tall (1x2 = 16x32, Class C)
#    Slatted walnut vertical wine rack filled with emerald and amber wine
#    bottles with cork ends visible (6x3 = 18 bottles!)
# ---------------------------------------------------------------------------
def draw_wine_rack_tall() -> Path:
    c = Canvas(1, 2)  # 16x32
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    gr = R["green"]
    og = R["orange"]
    mp = R["maple"]
    rd = R["red"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Ground contact shadow
    c.hline(2, 14, 31, pv[0])
    c.vline(15, 4, 30, pv[2])

    # Walnut frame body (x=1..14, y=1..30)
    c.rect(1, 1, 14, 29, dw[1])
    c.vline(1, 2, 30, dw[0])
    c.vline(14, 2, 30, dw[0])
    c.hline(2, 13, 1, dw[0])

    # 4px horizontal 3/4 walnut top tray/cap (y=2..4) + 1px front lip (y=5)
    c.rect(2, 2, 13, 4, wd[4])
    c.hline(2, 13, 2, wd[5])
    c.set(5, 3, wd[3])
    c.set(10, 3, wd[3])
    c.hline(1, 14, 5, cd[5])  # crisp front walnut lip
    c.set(1, 5, dw[0])
    c.set(14, 5, dw[0])

    # Vertical slatted walnut side posts & internal dividers (x=2, 6, 10, 13? Wait:
    # Let's make 3 columns of 3px bottles: x=2..4, x=6..8, x=10..12 + frame x=1, x=13, right post x=13..14)
    c.vline(2, 6, 30, wd[3])
    c.vline(13, 6, 30, wd[2])
    # Wait: let's center 3 columns cleanly across x=2..13 (width 12px) or x=2..12 (width 11px: 2..4, 6..8, 10..12)!
    # Let's use x=1..13 (width 13px, centered in 16px with shadow at x=14!):
    # Clear x=14..15 and redraw centered x=1..13!
    c.rect(0, 0, 15, 31, None)
    c.hline(2, 14, 31, pv[0])
    c.vline(14, 5, 30, pv[1])

    # Frame x=1..13, y=1..30
    c.rect(1, 2, 13, 29, dw[1])
    c.hline(2, 12, 1, dw[0])
    c.vline(1, 2, 30, dw[0])
    c.vline(13, 2, 30, dw[0])

    # 4px horizontal 3/4 walnut top plane (y=2..4) + 1px front lip (y=5)
    c.rect(2, 2, 12, 4, wd[4])
    c.hline(2, 12, 2, wd[5])
    c.set(4, 3, wd[3])
    c.set(9, 4, wd[3])
    c.hline(1, 13, 5, cd[5])
    c.set(1, 5, dw[0])
    c.set(13, 5, dw[0])

    # Vertical walnut cradle dividers at x=5 and x=9 -> 3 columns: (2..4), (6..8), (10..12)!
    c.vline(5, 6, 28, wd[2])
    c.vline(9, 6, 28, wd[2])

    # 6 horizontal rows x 3 cols = 18 Wine Bottles!
    # Rows at y = 6..8, 10..12, 14..16, 18..20, 22..24, 26..28
    # Walnut cradle slats at y = 9, 13, 17, 21, 25, 29
    bottle_types = [
        # (shoulder_dark, shoulder_mid, glint, cork_color)
        (gr[1], gr[2], gr[5], cd[5]),   # E: Emerald green + natural cork
        (og[1], og[3], yl[4], yl[5]),   # A: Amber white wine + gold foil cork
        (mp[1], mp[3], rd[4], rd[4]),   # R: Burgundy dark bottle + crimson foil
    ]
    pattern = [
        [0, 1, 0],
        [2, 0, 1],
        [0, 2, 0],
        [1, 0, 2],
        [0, 1, 0],
        [2, 0, 1],
    ]
    col_xs = [2, 6, 10]
    for r_idx in range(6):
        ry = 6 + r_idx * 4
        # Horizontal walnut cradle slat below row
        sy = ry + 3
        c.hline(2, 12, sy, wd[3])
        c.set(5, sy, wd[4])
        c.set(9, sy, wd[4])
        for c_idx, bx in enumerate(col_xs):
            b_dark, b_mid, b_glint, b_cork = bottle_types[pattern[r_idx][c_idx]]
            # 3x3 bottle end in 3/4 perspective
            c.rect(bx, ry, bx + 2, ry + 2, b_dark)
            c.set(bx + 1, ry, b_mid)
            c.set(bx, ry + 1, b_mid)
            c.set(bx, ry, b_glint)         # top-left glass shoulder specular
            c.set(bx + 1, ry + 1, b_cork)  # protruding center cork / capsule end!
            c.set(bx + 2, ry + 2, dw[0])   # deep recess corner

    # Front walnut legs at y=30 (rear frame ends at y=29 for 3/4 depth)
    c.rect(1, 29, 3, 30, wd[3])
    c.vline(1, 29, 30, dw[0])
    c.rect(11, 29, 13, 30, wd[2])
    c.vline(13, 29, 30, dw[0])
    c.hline(4, 10, 30, pv[1])  # open space under bottom slat

    return c.save("mo2k-c02-wine-rack-tall")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-plate-hutch-wood (2x3 = 32x48, Class A)
#    Warm pine country kitchen dresser with open plate-display upper shelves
#    and closed lower cupboards
# ---------------------------------------------------------------------------
def draw_plate_hutch_wood() -> Path:
    c = Canvas(2, 3)  # 32x48
    fw = R["floorwood"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cr = R["cream"]
    bl = R["blue"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Contact shadow
    c.hline(3, 30, 46, pv[0])
    c.vline(30, 26, 45, pv[1])
    c.vline(29, 5, 23, pv[2])

    # --- Upper Pine Hutch (x=3..28, y=1..24) ---
    c.rect(3, 1, 28, 24, cd[4])
    c.outline_box(3, 1, 28, 24, wd[0], corners=True)

    # 5px horizontal warm-pine top crown plane (y=2..5) + 1px overhanging cornice lip (y=6)
    c.rect(4, 2, 27, 5, cd[5])
    c.hline(4, 27, 2, cd[6])
    for gx, gy in [(8, 4), (9, 4), (18, 3), (19, 3), (23, 4)]:
        c.set(gx, gy, cd[4])
    c.hline(2, 29, 6, cd[6])   # overhanging country crown cornice
    c.set(2, 6, wd[1])
    c.set(29, 6, wd[1])
    c.hline(4, 27, 7, fw[3])   # country frieze trim
    c.hline(5, 26, 8, wd[1])   # eave shadow

    # Beadboard pine back inside hutch (x=5..26, y=9..23)
    c.rect(5, 9, 26, 23, fw[2])
    for bx in range(6, 26, 2):
        c.vline(bx, 9, 23, cd[3])

    # Upper Shelf 1 (y=9..15, shelf plank at y=16): 3 Round 5x5 Upright Porcelain Display Plates!
    for idx, px0 in enumerate((6, 13, 20)):
        # True 5x5 round plate silhouette (3-5-5-5-3)
        c.hline(px0 + 1, px0 + 3, 10, wh[6])
        c.rect(px0, 11, px0 + 4, 13, wh[5])
        c.vline(px0, 11, 13, wh[6])
        c.hline(px0 + 1, px0 + 3, 14, wh[4])
        # Cobalt blue Delft inner decorative ring
        rim = bl[3] if idx != 1 else R["red"][3]
        c.set(px0 + 2, 11, rim)
        c.set(px0 + 1, 12, rim)
        c.set(px0 + 3, 12, rim)
        c.set(px0 + 2, 13, rim)
        c.set(px0 + 2, 12, wh[6])  # bright porcelain center
    # Wooden plate guard rail & shelf 1 plank
    c.hline(5, 26, 15, cd[4])  # front plate-retaining rail cleanly at base of plates
    c.hline(5, 26, 16, cd[6])
    c.hline(5, 26, 17, wd[1])

    # Upper Shelf 2 (y=18..23): Upright Saucer Plates, Blue-and-White Pitcher & Teacups
    for px0 in (6, 12):
        c.hline(px0 + 1, px0 + 2, 19, wh[6])
        c.rect(px0, 20, px0 + 3, 22, wh[5])
        c.hline(px0 + 1, px0 + 2, 23, wh[4])
        c.set(px0 + 1, 21, bl[4])
    # Blue & white ceramic pitcher (x=17..20, y=19..23)
    c.rect(18, 19, 20, 23, wh[6])
    c.hline(18, 20, 21, bl[3])
    c.set(17, 19, wh[6])  # spout
    c.set(21, 20, wh[4])  # handle
    # Stacked teacups on right (x=23..25, y=20..23)
    c.rect(23, 21, 25, 23, cr[5])
    c.hline(23, 25, 20, wh[6])

    # --- Stepped-Out Lower Pine Buffet Counter & Cupboards (x=2..29, y=24..45) ---
    c.rect(2, 24, 29, 45, cd[4])
    c.outline_box(2, 24, 29, 45, wd[0], corners=True)

    # Protruding 4px pine counter deck ledge (y=24..26) + 1px front lip (y=27) + shadow (y=28)
    c.rect(3, 24, 28, 26, cd[5])
    c.hline(2, 29, 27, cd[6])
    c.set(2, 27, wd[0])
    c.set(29, 27, wd[0])
    c.hline(3, 28, 28, wd[2])

    # Two Side-by-Side Pine Cutlery Drawers (y=29..33)
    for dx0, dx1 in [(4, 15), (16, 27)]:
        c.rect(dx0, 29, dx1, 32, cd[5])
        c.hline(dx0, dx1, 32, cd[3])
        c.vline(dx1, 29, 32, wd[2])
        # Black-iron cup pull handle
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 30, kr[1])
        c.set(mx, 31, wd[2])
    c.hline(3, 28, 33, wd[2])

    # Two Raised-Panel Lower Pine Cupboard Doors (y=34..43)
    c.vline(15, 34, 43, wd[1])
    c.vline(16, 34, 43, cd[5])
    for idx, (dx0, dx1) in enumerate([(4, 14), (17, 27)]):
        c.rect(dx0, 34, dx1, 42, cd[4])
        c.vline(dx0, 34, 42, cd[5])
        c.vline(dx1, 34, 42, cd[3])
        # Raised inner pine panel
        c.rect(dx0 + 2, 36, dx1 - 2, 40, cd[5])
        c.hline(dx0 + 2, dx1 - 2, 35, wd[2])
        c.vline(dx0 + 1, 36, 40, wd[2])
        # Wooden knob
        kx = dx1 - 1 if idx == 0 else dx0 + 1
        c.set(kx, 38, cd[6])
        c.set(kx, 39, wd[1])

    # Scalloped country bracket feet (y=43..45)
    c.hline(3, 28, 43, wd[3])
    c.rect(7, 44, 24, 45, dw[1])   # recessed scalloped apron cutout
    c.rect(3, 44, 6, 45, cd[4])
    c.rect(25, 44, 28, 45, cd[3])

    return c.save("mo2k-c02-plate-hutch-wood")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-rolling-pantry-cart (1x2 = 16x32, Class C)
#    Rolling 3-tier sage-green steel mesh kitchen trolley filled with
#    potatoes, onions, oranges, and snacks
# ---------------------------------------------------------------------------
def draw_rolling_pantry_cart() -> Path:
    c = Canvas(1, 2)  # 16x32
    md = R["midori"]   # sage-green enamel ramp!
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    ea = R["earth"]
    sw = R["straw"]
    pk = R["pink"]
    wh = R["white"]
    fl = R["foliage"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground contact shadow under 4 casters
    c.hline(3, 13, 30, pv[1])
    c.hline(2, 13, 31, pv[0])

    # Curved sage-green side uprights (x=2, x=13, y=2..27)
    c.vline(2, 3, 27, md[4])
    c.vline(1, 3, 27, md[0])   # outer dark sage outline left
    c.vline(13, 3, 27, md[3])
    c.vline(14, 3, 27, md[0])  # outer dark sage outline right
    # Top arched push-handle ears (y=1..2)
    c.hline(2, 4, 1, md[5])
    c.hline(11, 13, 1, md[4])
    c.set(2, 2, md[6])
    c.set(13, 2, md[5])

    def draw_mesh_basket(y_top: int, y_rim: int, y_bot: int) -> None:
        # Back rim visible behind produce
        c.hline(3, 12, y_top, md[3])
        # Front rounded rim highlight
        c.hline(2, 13, y_rim, md[6])
        c.set(2, y_rim, md[4])
        c.set(13, y_rim, md[3])
        # Perforated sage-green steel mesh front wall
        for my in range(y_rim + 1, y_bot + 1):
            for mx in range(3, 13):
                if (mx + my) % 2 == 0:
                    c.set(mx, my, md[4] if mx < 9 else md[3])
                else:
                    c.set(mx, my, md[1])  # mesh perforation shadow dot
        c.hline(3, 12, y_bot, md[2])

    # --- TIER 1 (y=2..9): Oranges & Colorful Snack Bags ---
    draw_mesh_basket(2, 6, 9)
    # Red snack pouch & yellow biscuit box on left (x=3..7, y=2..5)
    c.rect(3, 2, 5, 5, rd[3])
    c.vline(3, 2, 5, rd[4])
    c.set(4, 3, yl[5])
    c.rect(6, 3, 8, 5, yl[4])
    c.set(7, 3, wh[6])
    # Bright oranges piled on right (x=8..12, y=3..5)
    c.rect(9, 3, 12, 5, og[3])
    c.set(9, 3, og[5])
    c.set(11, 4, og[4])
    c.set(10, 3, fl[4])  # tiny green citrus leaf

    # Open air gap at y=10 (only vertical sage struts visible at x=2, 13, plus rear struts x=4, 11)
    c.set(4, 10, md[1])
    c.set(11, 10, md[1])

    # --- TIER 2 (y=11..18): Potatoes & Red Onions ---
    draw_mesh_basket(11, 15, 18)
    # Golden russet potatoes on left (x=3..8, y=12..14)
    c.rect(3, 12, 8, 14, ea[3])
    c.set(4, 12, sw[4])
    c.set(6, 13, sw[4])
    c.set(5, 14, ea[1])
    # Purple-red onions on right (x=8..12, y=12..14)
    c.rect(9, 12, 12, 14, pk[2])
    c.set(9, 12, pk[4])
    c.set(11, 13, pk[3])
    c.set(10, 11, sw[4])  # onion papery sprout tip

    # Open air gap at y=19
    c.set(4, 19, md[1])
    c.set(11, 19, md[1])

    # --- TIER 3 (y=20..27): Garlic Bulbs, Carrots & Root Veggies ---
    draw_mesh_basket(20, 24, 27)
    # White garlic bulbs (x=3..6, y=21..23)
    c.rect(3, 21, 6, 23, wh[5])
    c.set(4, 21, wh[6])
    c.set(5, 22, wh[3])
    # Fresh carrots with green leafy tops (x=7..12, y=21..23)
    c.rect(7, 22, 10, 23, og[4])
    c.set(8, 21, og[5])
    c.rect(10, 21, 12, 23, fl[4])
    c.set(11, 21, fl[5])

    # --- 4 Swivel Caster Wheels (y=28..30) with 3/4 front/back offset ---
    # Rear inset casters (darker, higher y=28..29 at x=5, x=10)
    c.rect(5, 28, 5, 29, kr[1])
    c.rect(10, 28, 10, 29, kr[1])
    # Front outer casters (x=2..3, x=12..13, y=28..30)
    for wx in (2, 12):
        c.hline(wx, wx + 1, 28, st[4])  # chrome caster fork
        c.rect(wx, 29, wx + 1, 30, kr[2])
        c.set(wx, 29, kr[4])

    return c.save("mo2k-c02-rolling-pantry-cart")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-knife-block-set (1x1 = 16x16, Class B)
#     Angled walnut countertop knife block with steel chef knives beside an
#     upright wooden cutting board
# ---------------------------------------------------------------------------
def draw_knife_block_set() -> Path:
    c = Canvas(1, 1)  # 16x16
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground contact shadow
    c.hline(2, 14, 15, pv[0])
    c.set(15, 14, pv[1])

    # --- Back-Right: Upright Honey-Oak Cutting Board (x=8..14, y=1..14) ---
    c.rect(8, 2, 13, 13, cd[4])
    c.hline(9, 13, 1, dw[1])   # top rounded board outline
    c.vline(8, 2, 13, cd[6])   # 1px lit left board thickness edge
    c.vline(14, 2, 14, wd[1])  # right dark wood outline
    # Butcher-block vertical woodgrain strips on board
    c.vline(10, 4, 12, cd[5])
    c.vline(12, 4, 12, cd[3])
    # Top handle cutout slot (x=10..11, y=2..3)
    c.hline(9, 13, 2, cd[5])
    c.hline(10, 12, 3, dw[1])
    c.set(11, 2, None)         # transparent handle cutout hole
    # Walnut stand base holding board upright (x=8..14, y=13..14)
    c.rect(8, 13, 13, 14, wd[2])
    c.hline(9, 13, 13, wd[4])

    # --- Front-Left: Angled Walnut Chef Knife Block (x=1..8, y=6..14) ---
    c.rect(1, 6, 8, 14, wd[3])
    c.outline_box(1, 6, 8, 14, dw[0], corners=True)
    # Sloped 3/4 walnut slot face (y=6..8) + 1px front lip (y=8)
    c.hline(2, 7, 6, cd[4])
    c.hline(2, 7, 7, cd[5])
    c.hline(2, 7, 8, cd[6])    # crisp front lip of angled block
    # Front & side block body (y=9..13)
    c.rect(2, 9, 6, 13, wd[4])
    c.vline(2, 9, 13, cd[4])   # warm left edge catchlight
    c.vline(7, 9, 13, wd[2])   # shaded right side plane

    # --- 3 Clean Protruding Chef Knives + Shears Loop (y=1..7) ---
    # 1. Left Chef's Knife (angled up-left, x=1..2, y=2..6)
    c.vline(1, 2, 3, kr[2])
    c.vline(2, 2, 4, kr[1])
    c.set(1, 2, kr[4])         # ergonomic handle highlight
    c.set(2, 5, st[6])         # gleaming steel bolster
    c.set(2, 6, dw[0])         # dark entry slot

    # 2. Center Tall Santoku / Bread Knife (x=4..5, y=1..6)
    c.vline(4, 1, 3, kr[3])
    c.vline(5, 1, 3, kr[1])
    c.set(4, 2, st[6])         # crisp single silver rivet
    c.hline(4, 5, 4, st[6])    # gleaming steel blade tang
    c.set(4, 5, st[4])
    c.hline(4, 5, 6, dw[0])    # dark entry slot

    # 3. Right Paring Knife / Kitchen Shears Red Handle (x=6..7, y=3..6)
    c.set(7, 3, rd[4])
    c.set(6, 4, rd[4])
    c.set(7, 4, rd[2])
    c.set(6, 5, st[5])         # shears steel pivot
    c.set(6, 7, dw[0])         # lower-row slot

    return c.save("mo2k-c02-knife-block-set")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render clean 4x visual inspection sheet with 16px tile grid & labels."""
    scale = 4
    cols = 5
    cell_w = 48 * scale + 32
    cell_h = 48 * scale + 44
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 24, rows * cell_h + 24), (46, 50, 62, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cx = 12 + (idx % cols) * cell_w
        cy = 12 + (idx // cols) * cell_h

        # Checkerboard backdrop for exact silhouette & alpha border check
        bx = cx + (cell_w - up.width) // 2
        by = cy + (cell_h - 24 - up.height) // 2
        cs = 8
        for yy in range(0, up.height, cs):
            for xx in range(0, up.width, cs):
                shade = (64, 68, 82, 255) if ((xx // cs + yy // cs) % 2 == 0) else (56, 60, 74, 255)
                draw.rectangle([bx + xx, by + yy, bx + min(xx + cs, up.width) - 1, by + min(yy + cs, up.height) - 1], fill=shade)

        sheet.alpha_composite(up, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up.width, by + up.height], outline=(110, 118, 138, 255))
        label = p.stem.replace("mo2k-c02-", "") + f" ({im.width//16}x{im.height//16})"
        draw.text((cx + 6, cy + cell_h - 22), label, fill=(230, 234, 242, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        draw_pantry_cabinet_open(),
        draw_pantry_doors_white(),
        draw_upper_cab_glass(),
        draw_upper_cab_plain(),
        draw_spice_rack_wall(),
        draw_baker_rack_steel(),
        draw_wine_rack_tall(),
        draw_plate_hutch_wood(),
        draw_rolling_pantry_cart(),
        draw_knife_block_set(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
