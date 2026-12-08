#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2,000
Category: c04_bath_spa | Batch: c04_b10 (욕실·스파 데코 & 아로마 소품 10종)
Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
        ramps[name] = cols
    return ramps


P = load_palette()


def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


# ---------------------------------------------------------------------------
# 1. mo2k-c04-bath-bomb-jar (1x1 = 16x16, Class C)
#    Large clear apothecary glass jar filled with staggered round bath bombs
# ---------------------------------------------------------------------------
def draw_bath_bomb_jar() -> Image.Image:
    img = new_canvas(1, 1)
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    tl = P["teal"]
    nv = P["navy"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground shadow (bottom-right)
    hline(img, 5, 12, 15, pv[0])
    px(img, 13, 14, pv[0])

    # Cylindrical jar silhouette & thick glass base (x=3..12, y=5..14)
    hline(img, 4, 11, 14, gl[1])
    px(img, 3, 13, gl[1])
    px(img, 12, 13, gl[0])
    hline(img, 4, 6, 13, gl[5])
    hline(img, 7, 9, 13, gl[4])
    hline(img, 10, 11, 13, gl[2])

    # Jar side walls
    vline(img, 3, 5, 12, gl[2])
    vline(img, 12, 5, 12, gl[0])

    # Dark glass cavity background (leaves natural crevices between spherical bombs!)
    rect(img, 4, 6, 11, 12, gl[2])

    # Helper for 3x3 round 3D bath-bomb sphere (clipped corners -> true round ball!)
    def bomb3(bx: int, by: int, hi, mid, lo):
        px(img, bx + 1, by, hi)
        px(img, bx, by + 1, hi)
        px(img, bx + 1, by + 1, mid)
        px(img, bx + 2, by + 1, mid)
        px(img, bx + 1, by + 2, lo)
        px(img, bx + 2, by + 2, lo)

    # Staggered pile of round pastel bath bombs inside glass jar:
    # Back-top cream bomb (x=8..10, y=6..8)
    bomb3(8, 6, cr[6], cr[5], cr[3])
    # Top-left lavender bomb (x=5..7, y=6..8)
    bomb3(5, 6, cw[5], nv[5], nv[4])
    # Mid-right rose-pink bomb (x=8..10, y=8..10)
    bomb3(8, 8, pk[5], pk[4], pk[2])
    # Bottom-left pink bomb (x=4..6, y=9..11)
    bomb3(4, 9, pk[5], pk[4], pk[3])
    px(img, 5, 12, pk[2])
    # Bottom-center-right mint bomb (x=7..9, y=10..12)
    bomb3(7, 10, tl[5], tl[4], tl[2])
    # Right-bottom lavender peek (x=10, y=11..12)
    px(img, 10, 11, nv[5])
    px(img, 10, 12, nv[3])

    # Clear glass specular streak on left & subtle rim reflection on right
    vline(img, 4, 7, 11, wh[6])
    px(img, 4, 12, gl[6])
    px(img, 5, 6, gl[6])
    vline(img, 11, 7, 11, gl[4])

    # 3/4 Elliptical Apothecary Glass Lid (y=0..5)
    hline(img, 4, 11, 5, gl[2])
    px(img, 4, 5, gl[5])
    px(img, 5, 5, wh[6])
    px(img, 6, 5, gl[6])
    hline(img, 4, 11, 3, gl[5])
    px(img, 3, 4, gl[2])
    px(img, 12, 4, gl[1])
    hline(img, 4, 7, 4, wh[6])
    hline(img, 8, 10, 4, gl[6])
    px(img, 11, 4, gl[4])
    hline(img, 5, 10, 2, gl[3])
    px(img, 5, 3, wh[6])
    px(img, 6, 3, wh[6])
    # Round glass finial knob (x=6..9, y=0..2)
    px(img, 7, 0, gl[3])
    px(img, 8, 0, gl[1])
    px(img, 6, 1, gl[3])
    px(img, 7, 1, wh[6])
    px(img, 8, 1, gl[5])
    px(img, 9, 1, gl[1])
    px(img, 7, 2, gl[6])
    px(img, 8, 2, gl[4])

    return img


# ---------------------------------------------------------------------------
# 2. mo2k-c04-loofah-brush-set (1x1 = 16x16, Class C)
#    Small oak tray holding wooden dry brush, natural sea sponge, handmade soap
# ---------------------------------------------------------------------------
def draw_loofah_brush_set() -> Image.Image:
    img = new_canvas(1, 1)
    cd = P["cedar"]
    wd = P["wood"]
    fw = P["floorwood"]
    st = P["straw"]
    yl = P["yellow"]
    pk = P["pink"]
    cr = P["cream"]
    or_ = P["orange"]

    # Ground shadow
    hline(img, 3, 14, 15, wd[0])
    vline(img, 15, 9, 14, wd[0])

    # 3/4 Rectangular Oak Tray (x=1..14, y=6..14)
    hline(img, 2, 13, 6, cd[4])
    px(img, 1, 6, wd[2])
    px(img, 14, 6, wd[1])
    vline(img, 1, 7, 12, cd[5])
    vline(img, 14, 7, 12, wd[2])

    # Recessed oak tray interior top (5px deep: y=7..11, x=2..13)
    rect(img, 2, 7, 13, 11, cd[3])
    hline(img, 2, 13, 7, wd[3])
    hline(img, 2, 13, 11, cd[4])

    # Crisp 1px front rim lip (y=12) + 2px front thickness (y=13..14)
    hline(img, 1, 10, 12, cd[6])
    hline(img, 11, 14, 12, cd[5])
    hline(img, 1, 14, 13, cd[2])
    hline(img, 1, 14, 14, wd[1])
    px(img, 1, 14, wd[0])
    px(img, 14, 14, wd[0])

    # Item 1: Fluffy Golden Natural Sea Sponge (back-left, x=2..6, y=3..8)
    rect(img, 3, 4, 5, 7, yl[4])
    px(img, 2, 5, yl[4])
    px(img, 2, 6, yl[3])
    px(img, 6, 5, yl[3])
    px(img, 6, 6, yl[2])
    px(img, 3, 3, yl[5])
    px(img, 4, 3, yl[5])
    px(img, 3, 4, yl[5])
    px(img, 5, 4, yl[5])
    px(img, 2, 7, yl[2])
    hline(img, 3, 5, 8, yl[1])
    # Natural honeycomb sponge pores
    px(img, 4, 5, yl[1])
    px(img, 3, 6, or_[1])
    px(img, 5, 6, yl[1])
    px(img, 4, 7, or_[1])

    # Item 2: Handmade Pastel Rose-Cream Bar Soap (front-right, x=9..13, y=8..11)
    hline(img, 9, 13, 8, pk[5])
    hline(img, 9, 13, 9, pk[4])
    px(img, 10, 8, cr[6])
    px(img, 12, 9, cr[5])
    hline(img, 9, 13, 10, pk[3])
    hline(img, 9, 13, 11, pk[1])
    # Kraft belly band around soap center (x=11)
    px(img, 11, 8, st[5])
    px(img, 11, 9, st[4])
    px(img, 11, 10, st[2])
    px(img, 11, 11, wd[1])

    # Item 3: Long-Handled Wooden Dry Body Brush (diagonal from (2,12) to (13,2))
    rect(img, 9, 2, 12, 5, st[4])
    px(img, 8, 3, st[5])
    px(img, 8, 4, st[4])
    px(img, 13, 3, st[3])
    px(img, 13, 4, fw[3])
    px(img, 9, 2, cr[6])
    px(img, 11, 2, st[5])
    px(img, 10, 3, st[5])
    px(img, 12, 3, cr[5])
    px(img, 9, 4, st[3])
    px(img, 11, 4, st[2])
    hline(img, 9, 12, 6, fw[4])
    px(img, 13, 5, fw[2])
    px(img, 8, 5, fw[4])
    px(img, 12, 6, wd[2])
    handle_pts = [(8, 6), (7, 7), (6, 8), (5, 9), (4, 10), (3, 11)]
    for hx, hy in handle_pts:
        px(img, hx, hy, cd[6])
        px(img, hx + 1, hy, fw[3])
    px(img, 2, 11, cd[5])
    px(img, 3, 12, wd[2])
    px(img, 1, 12, cr[5])
    px(img, 2, 13, cr[4])

    return img


# ---------------------------------------------------------------------------
# 3. mo2k-c04-plant-bath-fern (1x2 = 16x32, Class C)
#    Lush cascading green Boston fern in matte-white ceramic planter on oak stand
# ---------------------------------------------------------------------------
def draw_plant_bath_fern() -> Image.Image:
    img = new_canvas(1, 2)
    fo = P["foliage"]
    gr = P["green"]
    wh = P["white"]
    cd = P["cedar"]
    wd = P["wood"]
    so = P["soil"]
    pv = P["pavement"]

    # Ground shadow (y=30..31)
    hline(img, 4, 13, 30, pv[0])
    hline(img, 5, 12, 31, pv[0])

    # Mid-Century Oak Cross Stand (y=21..30)
    vline(img, 6, 26, 28, wd[2])
    vline(img, 10, 26, 28, wd[1])
    hline(img, 4, 11, 26, cd[3])
    hline(img, 4, 11, 27, wd[2])
    vline(img, 3, 21, 29, cd[5])
    vline(img, 4, 21, 29, cd[3])
    px(img, 3, 30, wd[2])
    vline(img, 11, 21, 29, cd[4])
    vline(img, 12, 21, 29, wd[2])
    px(img, 11, 30, wd[1])

    # Matte-White Cylindrical Ceramic Planter (x=4..11, y=16..26)
    for y in range(17, 25):
        px(img, 4, y, wh[2])
        px(img, 5, y, wh[6])
        px(img, 6, y, wh[6])
        px(img, 7, y, wh[5])
        px(img, 8, y, wh[5])
        px(img, 9, y, wh[4])
        px(img, 10, y, wh[3])
        px(img, 11, y, wh[0])
    hline(img, 5, 7, 25, wh[4])
    hline(img, 8, 10, 25, wh[2])
    hline(img, 5, 10, 26, wh[0])
    hline(img, 4, 11, 16, wh[6])
    px(img, 10, 16, wh[4])
    px(img, 11, 16, wh[1])
    hline(img, 5, 10, 15, so[1])

    # Lush Connected Fountain of Boston Fern Fronds (y=2..22, zero orphan pixels!)
    # Dense shadowed base crown (x=3..12, y=7..15)
    rect(img, 4, 7, 11, 15, fo[2])
    rect(img, 5, 9, 10, 15, fo[1])
    rect(img, 6, 12, 9, 15, fo[0])

    # Connected arching frond spines + serrated leaflets
    def arch_frond(pts: list[tuple[int, int]], hi, mid, lo):
        for i, (fx, fy) in enumerate(pts):
            px(img, fx, fy, mid)
            if i < len(pts) - 1:
                px(img, fx, fy - 1, hi if i % 2 == 0 else mid)
            if i % 2 == 1:
                px(img, fx, fy + 1, lo)

    # Top-left & center-top lush fountain arches
    arch_frond([(7, 10), (6, 8), (6, 6), (5, 4), (4, 3), (3, 3)], fo[6], fo[5], fo[3])
    arch_frond([(8, 10), (8, 8), (8, 6), (9, 4), (10, 3), (11, 3), (12, 4)], fo[5], fo[4], fo[2])
    arch_frond([(7, 8), (7, 6), (7, 4), (6, 3)], fo[6], fo[5], fo[3])
    # Upper-left & upper-right spreading arches
    arch_frond([(6, 11), (5, 9), (4, 8), (3, 7), (2, 7), (1, 8)], fo[6], fo[5], fo[3])
    arch_frond([(9, 11), (10, 9), (11, 8), (12, 7), (13, 7), (14, 8)], fo[5], fo[4], fo[2])
    # Mid-left & mid-right lush full arches
    arch_frond([(5, 13), (4, 11), (3, 11), (2, 11), (1, 12), (1, 13)], fo[6], gr[4], fo[2])
    arch_frond([(10, 13), (11, 11), (12, 11), (13, 11), (14, 12), (14, 13)], fo[4], fo[3], fo[1])

    # Sunlit central leaflet clusters & deep frond crevices for crisp 3D depth
    for sx, sy in [(5, 6), (6, 7), (8, 5), (5, 9), (7, 9), (4, 10), (6, 11), (8, 8), (9, 7)]:
        px(img, sx, sy, fo[5])
    for hx, hy in [(4, 4), (6, 5), (3, 6), (5, 8), (7, 7), (2, 10), (4, 12)]:
        px(img, hx, hy, fo[6])
    for dx, dy in [(7, 10), (9, 10), (6, 12), (8, 11), (10, 12), (5, 14), (9, 14)]:
        px(img, dx, dy, fo[1])

    # Cascading fern fronds trailing gracefully down over the matte-white pot!
    # Left trailing frond (x=1..3, y=14..22)
    for cx, cy, col in [
        (4, 14, fo[4]), (3, 14, fo[5]), (3, 15, fo[4]), (2, 15, fo[6]),
        (2, 16, fo[4]), (3, 16, fo[3]), (2, 17, fo[5]), (1, 17, fo[4]),
        (2, 18, fo[4]), (2, 19, fo[3]), (1, 19, fo[5]), (2, 20, fo[3]),
        (1, 20, fo[4]), (1, 21, fo[3]), (2, 21, fo[2]), (1, 22, fo[2]),
    ]:
        px(img, cx, cy, col)

    # Center-front trailing frond cascading over white rim (x=6..8, y=15..21)
    for cx, cy, col in [
        (7, 15, fo[5]), (8, 15, fo[3]), (7, 16, fo[5]), (6, 16, fo[6]),
        (7, 17, fo[4]), (8, 17, fo[2]), (7, 18, fo[4]), (6, 18, fo[5]),
        (7, 19, fo[3]), (7, 20, fo[2]), (6, 20, fo[3]),
    ]:
        px(img, cx, cy, col)

    # Right trailing frond (x=12..14, y=14..22)
    for cx, cy, col in [
        (11, 14, fo[3]), (12, 14, fo[4]), (12, 15, fo[3]), (13, 15, fo[4]),
        (13, 16, fo[3]), (12, 16, fo[2]), (13, 17, fo[3]), (14, 17, fo[2]),
        (13, 18, fo[2]), (13, 19, fo[2]), (14, 19, fo[3]), (13, 20, fo[2]),
        (14, 20, fo[1]), (14, 21, fo[2]), (13, 21, fo[1]), (14, 22, fo[1]),
    ]:
        px(img, cx, cy, col)

    return img


# ---------------------------------------------------------------------------
# 4. mo2k-c04-plant-eucalyptus (1x2 = 16x32, Class C)
#    Amber glass cylinder vase holding fresh silvery-green eucalyptus branches
# ---------------------------------------------------------------------------
def draw_plant_eucalyptus() -> Image.Image:
    img = new_canvas(1, 2)
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wd = P["wood"]
    br = P["brick"]
    md = P["midori"]
    tl = P["teal"]

    # Ground shadow
    hline(img, 5, 13, 30, wd[0])
    hline(img, 6, 12, 31, wd[0])

    # True 3/4 Open-Top Amber Glass Cylinder Vase (x=4..11, y=17..30)
    # 3/4 Elliptical open glass mouth (y=17..19, x=4..11)
    hline(img, 5, 10, 17, or_[3])
    px(img, 4, 18, or_[3])
    hline(img, 5, 10, 18, or_[1])  # dark inner mouth cavity behind stems
    px(img, 11, 18, wd[1])
    # Front lip of cylinder mouth (y=19)
    px(img, 4, 19, or_[3])
    hline(img, 5, 8, 19, yl[5])
    px(img, 5, 19, cr[6])
    hline(img, 9, 10, 19, or_[4])
    px(img, 11, 19, or_[1])

    # Upper glass wall above water meniscus (y=20..21)
    for y in (20, 21):
        px(img, 4, y, or_[1])
        px(img, 5, y, yl[5])
        px(img, 6, y, or_[3])
        px(img, 7, y, or_[2])
        px(img, 8, y, or_[3])
        px(img, 9, y, or_[2])
        px(img, 10, y, or_[1])
        px(img, 11, y, or_[0])

    # 3/4 Water meniscus ellipse at y=22
    px(img, 4, 22, or_[1])
    hline(img, 5, 9, 22, or_[5])
    px(img, 5, 22, cr[6])
    px(img, 10, 22, or_[3])
    px(img, 11, 22, or_[0])

    # Lower glowing golden-amber water-filled glass cylinder (y=23..28)
    for y in range(23, 29):
        px(img, 4, y, or_[1])
        px(img, 5, y, cr[6] if y <= 25 else yl[5])  # crisp glass specular streak
        px(img, 6, y, or_[4])
        px(img, 7, y, or_[4] if y < 25 else yl[4])
        px(img, 8, y, yl[4] if 24 <= y <= 27 else or_[4])
        px(img, 9, y, or_[4] if 25 <= y <= 27 else or_[3])
        px(img, 10, y, or_[2])
        px(img, 11, y, wd[0])

    # Subtle diagonal refracted stems inside water (soft warm amber, not harsh stripes)
    for sx, sy in [(7, 20), (7, 21), (7, 23), (6, 25), (6, 27), (9, 20), (9, 23), (9, 25)]:
        px(img, sx, sy, or_[2] if sy >= 23 else or_[1])

    # Thick curved amber glass base (y=29..30)
    px(img, 4, 29, or_[0])
    hline(img, 5, 7, 29, yl[4])
    hline(img, 8, 10, 29, or_[3])
    px(img, 11, 29, wd[0])
    hline(img, 5, 10, 30, or_[0])

    # Continuous Woody Eucalyptus Stems rising from open vase mouth (y=2..18)
    left_stem = [(6, 18), (6, 17), (6, 16), (5, 15), (5, 14), (5, 13), (4, 12), (4, 11), (4, 10), (4, 9), (3, 8), (3, 7), (3, 6), (3, 5)]
    ctr_stem = [(8, 18), (8, 17), (8, 16), (8, 15), (8, 14), (8, 13), (8, 12), (8, 11), (8, 10), (8, 9), (7, 8), (7, 7), (8, 6), (8, 5), (8, 4), (8, 3)]
    right_stem = [(9, 18), (9, 17), (10, 16), (10, 15), (10, 14), (11, 13), (11, 12), (11, 11), (11, 10), (12, 9), (12, 8), (12, 7), (13, 6)]
    for sx, sy in left_stem + ctr_stem:
        px(img, sx, sy, wd[2] if sy % 2 == 0 else br[1])
    for sx, sy in right_stem:
        px(img, sx, sy, br[1] if sy % 2 == 0 else wd[1])

    # Iconic Rounded Coin-Shaped Silvery-Sage Eucalyptus Leaves (all touching stems!)
    def coin_leaf(cx: int, cy: int, bright: bool = True, small: bool = False):
        if small:
            px(img, cx, cy, md[7] if bright else md[5])
            px(img, cx + 1, cy, md[5] if bright else md[4])
            px(img, cx, cy + 1, md[4] if bright else md[3])
            px(img, cx + 1, cy + 1, md[2])
        else:
            px(img, cx, cy, md[7] if bright else md[6])
            px(img, cx + 1, cy, md[6] if bright else md[5])
            px(img, cx - 1, cy + 1, tl[5] if bright else md[5])
            px(img, cx, cy + 1, md[5] if bright else md[4])
            px(img, cx + 1, cy + 1, md[3] if bright else md[2])
            px(img, cx, cy + 2, md[2] if bright else md[1])

    # Center branch leaves (touching x=7..8)
    coin_leaf(7, 1, bright=True, small=True)
    coin_leaf(8, 3, bright=True, small=True)
    coin_leaf(6, 5, bright=True)
    coin_leaf(8, 6, bright=False)
    coin_leaf(6, 9, bright=True)
    coin_leaf(8, 10, bright=False)
    coin_leaf(7, 13, bright=True, small=True)

    # Left branch leaves (touching x=3..6)
    coin_leaf(2, 4, bright=True, small=True)
    coin_leaf(2, 7, bright=True)
    coin_leaf(4, 8, bright=True, small=True)
    coin_leaf(2, 11, bright=True)
    coin_leaf(4, 14, bright=False)

    # Right branch leaves (touching x=10..13)
    coin_leaf(13, 5, bright=True, small=True)
    coin_leaf(12, 7, bright=False)
    coin_leaf(10, 9, bright=True, small=True)
    coin_leaf(11, 11, bright=False)
    coin_leaf(10, 14, bright=False, small=True)

    return img


# ---------------------------------------------------------------------------
# 5. mo2k-c04-candle-trio-spa (1x1 = 16x16, Class C)
#    Cluster of three staggered ivory, sage, and terracotta lit pillar candles
# ---------------------------------------------------------------------------
def draw_candle_trio_spa() -> Image.Image:
    img = new_canvas(1, 1)
    as_ = P["asphalt"]
    cr = P["cream"]
    md = P["midori"]
    br = P["brick"]
    or_ = P["orange"]
    yl = P["yellow"]
    wd = P["wood"]

    # 3/4 Dark Slate Coaster Disc (x=0..15, y=11..15)
    hline(img, 2, 13, 15, as_[0])
    hline(img, 1, 14, 14, as_[1])
    px(img, 2, 14, as_[3])
    hline(img, 1, 14, 13, as_[3])
    px(img, 0, 13, as_[2])
    px(img, 15, 13, as_[0])
    hline(img, 1, 14, 12, as_[2])
    hline(img, 3, 12, 11, as_[2])

    # Candle 1: Back-Left Tall Ivory Pillar (x=1..5, y=3..12)
    hline(img, 2, 4, 3, cr[6])
    hline(img, 1, 5, 4, cr[5])
    px(img, 2, 4, cr[6])
    for y in range(5, 13):
        px(img, 1, y, cr[3])
        px(img, 2, y, cr[6])
        px(img, 3, y, cr[5])
        px(img, 4, y, cr[4])
        px(img, 5, y, cr[2])
    hline(img, 2, 4, 12, cr[2])
    # Wick & warm flame (x=3, y=0..3)
    px(img, 3, 3, wd[1])
    px(img, 3, 2, cr[6])
    px(img, 3, 1, yl[5])
    px(img, 3, 0, or_[4])

    # Candle 2: Back-Right Medium Sage Pillar (x=10..14, y=5..13)
    hline(img, 11, 13, 5, md[6])
    hline(img, 10, 14, 6, md[5])
    px(img, 11, 6, md[6])
    for y in range(7, 13):
        px(img, 10, y, md[3])
        px(img, 11, y, md[5])
        px(img, 12, y, md[4])
        px(img, 13, y, md[3])
        px(img, 14, y, md[1])
    hline(img, 11, 13, 13, md[1])
    # Wick & flame (x=12, y=2..5)
    px(img, 12, 5, wd[1])
    px(img, 12, 4, cr[6])
    px(img, 12, 3, yl[5])
    px(img, 12, 2, or_[4])

    # Candle 3: Front-Center Short Terracotta Pillar (x=5..10, y=7..14)
    # Flame at x=7..8, y=4..6 sits cleanly against open dark space between ivory & sage!
    hline(img, 6, 9, 7, br[6])
    hline(img, 5, 10, 8, br[5])
    px(img, 6, 8, br[6])
    px(img, 7, 8, or_[5])
    for y in range(9, 14):
        px(img, 5, y, br[3])
        px(img, 6, y, br[6])
        px(img, 7, y, br[5])
        px(img, 8, y, br[4])
        px(img, 9, y, br[3])
        px(img, 10, y, br[1])
    hline(img, 6, 9, 14, br[1])
    px(img, 7, 7, wd[1])
    px(img, 7, 6, cr[6])
    px(img, 7, 5, yl[5])
    px(img, 8, 5, or_[4])
    px(img, 7, 4, or_[4])

    return img


# ---------------------------------------------------------------------------
# 6. mo2k-c04-incense-burner (1x1 = 16x16, Class B)
#    Minimalist ceramic boat incense burner with glowing stick & curling smoke
# ---------------------------------------------------------------------------
def draw_incense_burner() -> Image.Image:
    img = new_canvas(1, 1)
    kn = P["kinari"]
    cc = P["concrete"]
    cw = P["coolwhite"]
    wh = P["white"]
    cd = P["cedar"]
    wd = P["wood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground shadow under boat base
    hline(img, 3, 13, 15, pv[0])
    px(img, 14, 14, pv[0])

    # Sleek 3/4 Ceramic Boat Ash Catcher (x=1..14, y=9..14)
    px(img, 1, 9, kn[5])
    px(img, 2, 9, kn[4])
    px(img, 1, 10, kn[4])
    px(img, 1, 11, kn[2])
    px(img, 1, 12, kn[0])

    px(img, 13, 10, kn[4])
    px(img, 14, 10, kn[3])
    px(img, 14, 11, kn[2])
    px(img, 14, 12, kn[1])
    px(img, 14, 13, kn[0])

    hline(img, 2, 12, 10, kn[3])
    px(img, 2, 10, kn[5])

    # Visible 3/4 concave interior ash channel (y=11..12, x=2..13)
    hline(img, 2, 13, 11, kn[4])
    hline(img, 2, 13, 12, kn[5])
    px(img, 7, 11, cc[3])
    px(img, 9, 11, cc[2])
    px(img, 10, 11, cc[3])

    # Brass sphere incense-holder bead at left end (x=3, y=10..11)
    px(img, 3, 10, yl[5])
    px(img, 3, 11, yl[3])

    # Curved stoneware front hull wall (y=13..14)
    hline(img, 2, 10, 13, kn[3])
    hline(img, 11, 13, 13, kn[2])
    hline(img, 3, 12, 14, kn[0])
    px(img, 2, 13, kn[1])

    # Slanted Sandalwood Incense Stick from (4,10) up-right to (12,6)
    stick_pts = [(4, 10), (5, 9), (6, 9), (7, 8), (8, 8), (9, 7), (10, 7)]
    for sx, sy in stick_pts:
        px(img, sx, sy, cd[3] if sx % 2 == 0 else wd[3])

    # Glowing Ember Tip at (11,6) -> (12,5..6)
    px(img, 11, 6, rd[3])
    px(img, 12, 6, or_[4])
    px(img, 12, 5, yl[5])

    # Gentle Curling White Aroma Smoke Wisp (y=0..4, binary alpha 255)
    px(img, 13, 4, cw[3])
    px(img, 13, 3, cw[5])
    px(img, 12, 2, wh[6])
    px(img, 11, 2, cw[4])
    px(img, 10, 1, cw[5])
    px(img, 11, 1, wh[6])
    px(img, 11, 0, cw[3])
    px(img, 12, 0, cw[2])

    return img


# ---------------------------------------------------------------------------
# 7. mo2k-c04-tea-kettle-spa (1x1 = 16x16, Class A)
#    Matte-black Japanese cast-iron tetsubin teapot & 2 tea cups on bamboo tray
# ---------------------------------------------------------------------------
def draw_tea_kettle_spa() -> Image.Image:
    img = new_canvas(1, 1)
    ku = P["kuro"]
    st = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    wh = P["white"]
    yl = P["yellow"]
    ms = P["moss"]
    cr = P["cream"]

    # Ground shadow (y=15)
    hline(img, 2, 14, 15, wd[0])
    vline(img, 15, 9, 14, wd[0])

    # Class A 3/4 Bamboo Serving Tray (x=1..14, y=7..14)
    rect(img, 2, 8, 13, 12, st[4])
    hline(img, 2, 13, 9, cd[5])
    hline(img, 2, 13, 11, cd[5])
    hline(img, 1, 14, 7, st[3])
    vline(img, 1, 7, 12, st[5])
    vline(img, 14, 7, 12, st[2])
    hline(img, 1, 11, 13, cr[5])
    hline(img, 12, 14, 13, st[5])
    hline(img, 1, 14, 14, st[1])
    px(img, 14, 14, wd[0])

    # Matte-Black Cast-Iron Tetsubin Teapot (x=2..9, y=1..11)
    hline(img, 5, 7, 1, ku[3])
    px(img, 6, 1, ku[5])
    px(img, 4, 2, ku[2])
    px(img, 4, 3, ku[1])
    px(img, 8, 2, ku[1])
    px(img, 8, 3, ku[0])

    # Squat rounded tetsubin body (x=3..9, y=4..10)
    px(img, 6, 3, yl[4])  # bronze lid knob
    hline(img, 4, 8, 4, ku[3])
    px(img, 5, 4, ku[5])
    hline(img, 4, 8, 5, ku[1])
    rect(img, 3, 6, 9, 9, ku[1])
    vline(img, 3, 6, 9, ku[2])
    vline(img, 9, 6, 9, ku[0])
    hline(img, 4, 8, 10, ku[0])
    for hx, hy in [(4, 6), (6, 6), (8, 6), (5, 7), (7, 7), (4, 8), (6, 8), (5, 9)]:
        px(img, hx, hy, ku[4] if hx <= 6 and hy <= 7 else ku[3])
    px(img, 2, 6, ku[4])
    px(img, 2, 7, ku[1])

    # Two Ceramic Herbal Tea Cups on Right of Tray
    hline(img, 10, 12, 6, wh[6])
    px(img, 10, 7, wh[5])
    px(img, 11, 7, ms[4])
    px(img, 12, 7, wh[4])
    px(img, 10, 8, wh[5])
    px(img, 11, 8, wh[4])
    px(img, 12, 8, wh[2])
    hline(img, 10, 12, 9, wh[1])

    hline(img, 10, 11, 9, wh[6])
    px(img, 9, 10, wh[6])
    px(img, 10, 10, yl[4])
    px(img, 11, 10, ms[4])
    px(img, 12, 10, wh[4])
    px(img, 9, 11, wh[5])
    px(img, 10, 11, wh[5])
    px(img, 11, 11, wh[3])
    px(img, 12, 11, wh[2])
    hline(img, 10, 11, 12, wh[1])

    return img


# ---------------------------------------------------------------------------
# 8. mo2k-c04-bamboo-fountain (1x2 = 16x32, Class C)
#    Zen indoor spa bamboo shishi-odoshi fountain pouring water into pebble basin
# ---------------------------------------------------------------------------
def draw_bamboo_fountain() -> Image.Image:
    img = new_canvas(1, 2)
    ms = P["moss"]
    fo = P["foliage"]
    st = P["straw"]
    sn = P["stone"]
    cc = P["concrete"]
    ku = P["kuro"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]

    # Ground shadow (y=30..31)
    hline(img, 3, 14, 30, ku[0])
    hline(img, 4, 13, 31, ku[0])

    # Carved Dark Stone Pebble & Water Basin (x=1..14, y=17..29)
    hline(img, 4, 11, 17, sn[3])
    hline(img, 2, 13, 18, sn[4])
    px(img, 1, 19, sn[3])
    px(img, 14, 19, sn[1])
    vline(img, 1, 20, 22, sn[4])
    vline(img, 14, 20, 22, sn[0])

    rect(img, 2, 19, 8, 22, tl[3])
    rect(img, 3, 20, 7, 21, gl[4])
    px(img, 4, 20, wh[6])
    px(img, 5, 20, gl[6])
    px(img, 3, 20, gl[6])
    px(img, 6, 21, gl[5])
    px(img, 4, 22, gl[5])

    pebbles = [
        (9, 19, cc[4]), (10, 19, cc[3]), (11, 19, sn[3]), (12, 19, ku[3]),
        (8, 20, sn[4]), (9, 20, sn[2]), (10, 20, ku[4]), (11, 20, cc[4]), (12, 20, sn[2]), (13, 20, sn[1]),
        (8, 21, ku[3]), (9, 21, cc[5]), (10, 21, cc[3]), (11, 21, sn[1]), (12, 21, ku[4]), (13, 21, ku[2]),
        (9, 22, sn[3]), (10, 22, ku[2]), (11, 22, cc[4]), (12, 22, sn[2]),
    ]
    for px_x, px_y, col in pebbles:
        px(img, px_x, px_y, col)

    hline(img, 2, 9, 23, sn[5])
    hline(img, 10, 13, 23, sn[3])
    px(img, 1, 23, sn[2])
    px(img, 14, 23, sn[0])
    hline(img, 2, 13, 24, sn[1])
    px(img, 2, 24, sn[2])
    px(img, 13, 24, sn[0])

    for y in range(25, 29):
        x0 = 2 if y < 28 else 3
        x1 = 13 if y < 28 else 12
        for x in range(x0, x1 + 1):
            if x == x0:
                c = sn[2]
            elif x <= 5:
                c = sn[4] if y < 27 else sn[3]
            elif x <= 9:
                c = sn[3] if y < 27 else sn[2]
            elif x < x1:
                c = sn[1]
            else:
                c = sn[0]
            px(img, x, y, c)
    hline(img, 4, 11, 29, sn[0])

    # Tiny Zen moss/fern tuft on back-left basin rim (x=2..4, y=16..18)
    px(img, 2, 17, fo[5])
    px(img, 3, 16, fo[6])
    px(img, 3, 17, fo[4])
    px(img, 4, 17, fo[3])
    px(img, 2, 18, fo[3])

    # Vertical Green Bamboo Water Post (back-right: x=11..13, y=2..18)
    px(img, 11, 2, ms[5])
    px(img, 12, 2, st[4])
    px(img, 13, 2, ms[3])
    for y in range(3, 19):
        if y in (7, 13):
            px(img, 11, y, ms[5])
            px(img, 12, y, ms[3])
            px(img, 13, y, fo[0])
        else:
            px(img, 11, y, ms[5] if y < 15 else ms[4])
            px(img, 12, y, ms[4] if y < 15 else ms[3])
            px(img, 13, y, fo[1])

    hline(img, 11, 13, 5, ku[1])
    hline(img, 11, 13, 6, ku[0])
    px(img, 11, 5, ku[2])

    spout_pts = [(10, 5), (9, 6), (8, 6), (7, 7), (6, 7), (5, 8)]
    for sx, sy in spout_pts:
        px(img, sx, sy, ms[5])
        px(img, sx, sy + 1, ms[3])
    px(img, 5, 8, st[5])

    px(img, 5, 9, wh[6])
    px(img, 5, 10, gl[6])
    px(img, 5, 11, wh[6])

    vline(img, 7, 14, 18, ms[4])
    vline(img, 8, 14, 18, fo[1])
    rocker_pts = [(10, 11), (9, 11), (8, 12), (7, 12), (6, 13), (5, 13), (4, 14)]
    for rx, ry in rocker_pts:
        px(img, rx, ry, ms[5])
        px(img, rx, ry + 1, ms[3])
        px(img, rx, ry + 2, fo[1])
    px(img, 7, 13, ku[0])
    px(img, 4, 14, st[4])
    px(img, 4, 15, gl[6])

    px(img, 4, 16, wh[6])
    px(img, 4, 17, gl[6])
    px(img, 4, 18, wh[6])
    px(img, 4, 19, gl[5])
    px(img, 5, 18, gl[6])

    return img


# ---------------------------------------------------------------------------
# 9. mo2k-c04-salt-lamp-glow (1x1 = 16x16, Class C)
#    Rough-hewn glowing warm-orange Himalayan pink salt crystal lamp on wood base
# ---------------------------------------------------------------------------
def draw_salt_lamp_glow() -> Image.Image:
    img = new_canvas(1, 1)
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]

    # Ground shadow
    hline(img, 4, 13, 15, dw[0])

    # Turned Dark Walnut Plinth Base (x=3..12, y=12..14)
    hline(img, 3, 12, 12, fw[3])
    px(img, 3, 12, dw[3])
    px(img, 12, 12, dw[1])
    hline(img, 3, 12, 13, dw[4])
    px(img, 4, 13, dw[5])
    px(img, 5, 13, dw[5])
    px(img, 11, 13, dw[2])
    px(img, 12, 13, dw[0])
    hline(img, 4, 11, 14, dw[1])
    px(img, 3, 14, dw[0])
    px(img, 12, 14, dw[0])

    # Asymmetric Rough-Hewn Faceted Himalayan Salt Crystal Rock (x=3..12, y=1..12)
    crystal_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        1: [(6, or_[4]), (7, rd[3])],
        2: [(6, or_[5]), (7, or_[4]), (8, rd[3])],
        3: [(4, rd[3]), (5, or_[4]), (6, yl[5]), (7, or_[5]), (8, rd[4]), (9, rd[2])],
        4: [(4, or_[4]), (5, pk[4]), (6, yl[5]), (7, yl[5]), (8, or_[4]), (9, pk[3]), (10, rd[2])],
        5: [(3, rd[2]), (4, rd[4]), (5, or_[5]), (6, yl[5]), (7, cr[6]), (8, yl[5]), (9, rd[5]), (10, rd[3]), (11, rd[1])],
        6: [(3, rd[3]), (4, or_[4]), (5, yl[5]), (6, cr[6]), (7, cr[6]), (8, or_[5]), (9, or_[4]), (10, pk[3]), (11, rd[2])],
        7: [(3, rd[2]), (4, pk[4]), (5, yl[5]), (6, cr[6]), (7, cr[6]), (8, yl[5]), (9, rd[5]), (10, rd[4]), (11, pk[2]), (12, rd[0])],
        8: [(3, or_[2]), (4, or_[4]), (5, or_[5]), (6, yl[5]), (7, cr[6]), (8, or_[5]), (9, or_[3]), (10, rd[3]), (11, rd[2]), (12, or_[0])],
        9: [(3, rd[1]), (4, rd[4]), (5, or_[4]), (6, or_[5]), (7, yl[5]), (8, or_[4]), (9, rd[4]), (10, pk[3]), (11, rd[1]), (12, or_[0])],
        10: [(4, rd[2]), (5, pk[3]), (6, or_[4]), (7, or_[5]), (8, or_[4]), (9, rd[4]), (10, rd[3]), (11, rd[1])],
        11: [(4, rd[1]), (5, rd[3]), (6, or_[3]), (7, or_[4]), (8, or_[3]), (9, rd[3]), (10, rd[2]), (11, rd[0])],
        12: [(5, or_[2]), (6, or_[3]), (7, or_[4]), (8, or_[3]), (9, rd[2]), (10, rd[1])],
    }
    for y, cols in crystal_rows.items():
        for x, c in cols:
            px(img, x, y, c)

    # Angular crystal cleavage ridge lines
    px(img, 5, 6, rd[4])
    px(img, 8, 6, or_[3])
    px(img, 9, 8, rd[3])

    return img


# ---------------------------------------------------------------------------
# 10. mo2k-c04-bath-duck-toys (1x1 = 16x16, Class A)
#     Cute mesh bath toy caddy holding yellow rubber duck, blue boat, pink cup
# ---------------------------------------------------------------------------
def draw_bath_duck_toys() -> Image.Image:
    img = new_canvas(1, 1)
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    rd = P["red"]
    pk = P["pink"]
    ik = P["ink"]
    pv = P["pavement"]

    # Ground shadow (y=15)
    hline(img, 3, 14, 15, pv[0])

    # Class A 3/4 Open-Top Mesh Bath Toy Caddy Basket (x=1..14, y=5..14)
    hline(img, 2, 13, 5, cw[3])
    px(img, 1, 6, cw[4])
    px(img, 1, 7, cw[5])
    px(img, 1, 8, cw[3])
    px(img, 14, 6, cw[3])
    px(img, 14, 7, cw[2])
    px(img, 14, 8, cw[1])

    rect(img, 2, 6, 13, 8, cw[1])

    # Toy 2 (Back-Right): Tiny Blue & Red Tugboat (x=8..13, y=2..6)
    px(img, 10, 2, rd[3])
    px(img, 11, 2, rd[2])
    px(img, 9, 3, wh[6])
    px(img, 10, 3, wh[6])
    px(img, 11, 3, cw[4])
    px(img, 10, 4, bl[1])
    px(img, 9, 4, wh[6])
    px(img, 11, 4, cw[4])
    hline(img, 8, 13, 5, bl[4])
    px(img, 8, 5, bl[5])
    px(img, 13, 5, bl[2])
    hline(img, 8, 12, 6, bl[3])

    # Toy 3 (Front-Right): Pastel Pink Pouring Cup (x=9..13, y=6..8)
    hline(img, 10, 12, 6, pk[5])
    px(img, 9, 7, pk[5])
    px(img, 10, 7, pk[3])
    px(img, 11, 7, pk[3])
    px(img, 12, 7, pk[4])
    px(img, 13, 7, pk[4])
    hline(img, 9, 12, 8, pk[4])
    px(img, 12, 8, pk[2])

    # Toy 1 (Front-Left Hero): Plump Yellow Rubber Duck! (x=1..7, y=1..8)
    hline(img, 4, 5, 1, yl[5])
    hline(img, 3, 6, 2, yl[4])
    px(img, 4, 2, yl[5])
    hline(img, 3, 6, 3, yl[4])
    px(img, 3, 3, ik[0])
    hline(img, 3, 6, 4, yl[3])
    px(img, 4, 4, yl[4])
    px(img, 2, 3, or_[4])
    px(img, 1, 4, or_[4])
    px(img, 2, 4, or_[3])
    px(img, 7, 5, yl[5])
    hline(img, 3, 7, 6, yl[4])
    px(img, 3, 6, yl[5])
    hline(img, 2, 7, 7, yl[4])
    px(img, 4, 7, yl[5])
    px(img, 5, 7, yl[5])
    px(img, 6, 7, yl[2])
    hline(img, 3, 7, 8, yl[3])

    # Crisp 1px Front Rim Lip of Basket (y=9, x=2..13)
    hline(img, 2, 9, 9, wh[6])
    hline(img, 10, 13, 9, cw[5])

    # Perforated Mesh Basket Front Wall (x=2..13, y=10..14)
    for y in range(10, 14):
        px(img, 2, y, cw[3])
        for x in range(3, 13):
            px(img, x, y, cw[5] if x <= 6 else (cw[4] if x <= 10 else cw[3]))
        px(img, 13, y, cw[1])
    hline(img, 2, 13, 14, cw[0])

    for hx in (4, 6, 8, 10, 12):
        if hx <= 6:
            c11 = yl[3]
        elif hx == 8:
            c11 = bl[3]
        else:
            c11 = pk[3]
        px(img, hx, 11, c11)
        px(img, hx, 13, cw[1])

    return img


SPRITES = [
    ("mo2k-c04-bath-bomb-jar", draw_bath_bomb_jar),
    ("mo2k-c04-loofah-brush-set", draw_loofah_brush_set),
    ("mo2k-c04-plant-bath-fern", draw_plant_bath_fern),
    ("mo2k-c04-plant-eucalyptus", draw_plant_eucalyptus),
    ("mo2k-c04-candle-trio-spa", draw_candle_trio_spa),
    ("mo2k-c04-incense-burner", draw_incense_burner),
    ("mo2k-c04-tea-kettle-spa", draw_tea_kettle_spa),
    ("mo2k-c04-bamboo-fountain", draw_bamboo_fountain),
    ("mo2k-c04-salt-lamp-glow", draw_salt_lamp_glow),
    ("mo2k-c04-bath-duck-toys", draw_bath_duck_toys),
]


def render_preview_4x(generated: list[tuple[str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 24 * scale
    cell_h = 38 * scale
    pad = 12
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (38, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, spr) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        ox = pad + c * cell_w
        oy = pad + r * cell_h

        card_x0, card_y0 = ox + 4, oy + 4
        card_x1, card_y1 = ox + cell_w - 5, oy + cell_h - 18
        draw.rectangle([card_x0, card_y0, card_x1, card_y1], fill=(56, 54, 68, 255), outline=(88, 84, 104, 255))

        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)
        sx = card_x0 + (card_x1 - card_x0 - up.width) // 2
        sy = card_y1 - 8 - up.height
        sheet.alpha_composite(up, (sx, sy))

        short_label = item_id.replace("mo2k-c04-", "")
        draw.text((ox + 6, card_y1 + 3), short_label[:16], fill=(220, 216, 228, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, Image.Image]] = []
    for item_id, fn in SPRITES:
        spr = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        spr.save(out_path)
        generated.append((item_id, spr))
    render_preview_4x(generated)
    print(f"Generated {len(generated)} sprites in {PIECES_DIR} and preview at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
