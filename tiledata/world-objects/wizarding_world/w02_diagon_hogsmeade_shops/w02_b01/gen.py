#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W02 batch w02_b01.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b01
Title: 지팡이 장인 공방·목재선반·코어병 (10)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-wnd-box-wall (3x3 = 48x48, Class A)
# Narrow tall dark-wood shop shelving crammed with dozens of long colorful wand boxes.
# ---------------------------------------------------------------------------
def make_wnd_box_wall() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    cre = R["cream"]
    red = R["red"]
    aka = R["aka"]
    nav = R["navy"]
    blu = R["blue"]
    grn = R["green"]
    mid = R["midori"]
    mpl = R["maple"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(5, 44, 45, 46, asp[0])
    c.hline(7, 44, 47, asp[1])

    # Carved bracket feet Silhouette (not a flat bottom block!)
    for fx0, fx1 in ((3, 9), (20, 27), (38, 44)):
        c.rect(fx0, 43, fx1, 45, dkw[0])
        c.rect(fx0 + 1, 43, fx1 - 1, 44, dkw[3])
        c.px(fx0 + 1, 43, wod[4])

    # Main cabinet carcass (x=3..44, y=3..43) with stepped crown cornice at x=2..45
    c.rect(3, 4, 44, 43, dkw[0])

    # 3/4 Top plane of tall wand shelving (y=3..12 -> 10px visible top + crown!)
    c.hline(3, 44, 3, dkw[1])       # rear top edge
    c.rect(3, 4, 44, 10, dkw[4])    # visible 3/4 top walnut board
    c.hline(4, 43, 4, dkw[3])       # rear bevel
    # Wood plank seams across top plane
    c.hline(4, 43, 7, dkw[2])
    c.hline(4, 43, 8, wod[4])
    # Stepped Victorian crown molding overhang (x=2..45, y=10..13)
    c.hline(2, 45, 10, dkw[1])
    c.hline(2, 45, 11, cha[5])      # sunlit front cornice lip
    c.hline(2, 45, 12, cha[3])      # molded fascia
    c.hline(3, 44, 13, dkw[0])      # deep eave shadow under cornice

    # Extra tied wand-box bundles stacked on the 3/4 top deck (shows 3/4 depth!)
    # Left top bundle (crimson & navy long boxes seen in 3/4)
    c.rect(7, 2, 19, 8, mpl[0])
    c.rect(8, 3, 18, 5, red[3])     # top face of crimson wand box
    c.hline(8, 18, 3, red[4])
    c.rect(8, 6, 18, 7, red[1])     # front narrow side of box
    c.vline(13, 3, 7, yel[4])       # tied gold twine
    c.px(10, 6, cre[5])             # tiny box end label
    # Right top bundle (emerald & ochre boxes slightly offset)
    c.rect(26, 3, 39, 9, dkw[1])
    c.rect(27, 4, 38, 6, mid[4])    # top face of green box
    c.hline(27, 38, 4, mid[5])
    c.rect(27, 7, 38, 8, mid[2])    # front side
    c.vline(32, 4, 8, cre[4])       # twine strap

    # Brass rolling-ladder rail across upper frieze (y=14)
    c.hline(4, 43, 14, yel[3])
    for rx in (6, 17, 30, 41):
        c.px(rx, 14, yel[5])        # brass rail mounting brackets

    # Vertical carved pilasters dividing 3 bays:
    # Bay 0: x=6..16 (11px), Bay 1: x=19..28 (10px), Bay 2: x=31..41 (11px)
    pilasters = [(3, 5), (17, 18), (29, 30), (42, 44)]
    for px0, px1 in pilasters:
        c.rect(px0, 13, px1, 42, dkw[2])
        c.vline(px0, 13, 42, dkw[4] if px0 > 3 else dkw[1])
        if px1 - px0 >= 2:
            c.vline(px0 + 1, 13, 42, cha[3])

    # Horizontal shelf dividers & carved plinth base
    shelf_ys = [20, 27, 34, 41]
    for sy in shelf_ys:
        c.hline(4, 43, sy, cha[4])
        c.hline(4, 43, sy + 1, dkw[1])
    # Molded base apron (y=41..43)
    c.hline(4, 43, 41, cha[4])
    c.hline(4, 43, 42, dkw[3])
    c.hline(4, 43, 43, dkw[1])
    # Tiny brass bay-number plaques on pilasters
    for bx in (5, 17, 29, 42):
        c.px(bx, 20, yel[4])
        c.px(bx, 34, yel[3])

    # Wand box color schemes: (top/lit, face, shadow, label_col)
    box_styles = [
        (red[4], red[2], mpl[1], cre[6]),     # 0: Crimson Ollivander
        (blu[4], nav[3], nav[1], yel[5]),     # 1: Midnight Sapphire
        (mid[5], grn[2], grn[0], cre[5]),     # 2: Slytherin Emerald
        (aka[5], aka[3], cha[1], yel[5]),     # 3: Warm Russet
        (yel[4], yel[2], wod[2], cre[6]),     # 4: Ochre Gold
        (cha[5], cha[3], dkw[2], cre[5]),     # 5: Walnut Parcel
        (mpl[4], mpl[2], dkw[1], yel[4]),     # 6: Deep Plum
    ]

    bays = [(6, 16), (19, 28), (31, 41)]
    tiers = [(15, 19), (22, 26), (29, 33), (36, 40)]

    # Fill all 12 cubbies with crammed stacks of narrow wand-box ends!
    for ti, (ty0, ty1) in enumerate(tiers):
        for bi, (bx0, bx1) in enumerate(bays):
            # Dark recessed cubby interior
            c.rect(bx0, ty0, bx1, ty1, dkw[0])
            # Sub-grid of miniature wand box ends (each 3px wide x 2px tall, crammed in 2 rows)
            x = bx0
            col_idx = 0
            while x <= bx1 - 2:
                bw = 3 if (x + 2 <= bx1) else 2
                # Bottom row of boxes in cubby (y = ty1-1 .. ty1)
                st_b = box_styles[(ti * 5 + bi * 3 + col_idx) % len(box_styles)]
                c.rect(x, ty1 - 1, x + bw - 1, ty1, st_b[1])
                c.hline(x, x + bw - 1, ty1 - 1, st_b[0])
                c.px(x + bw - 1, ty1, st_b[2])
                if bw == 3:
                    c.px(x + 1, ty1, st_b[3])  # tiny parchment end-tag

                # Top row of boxes in cubby (y = ty0+1 .. ty0+2), some jutting or tilted
                st_t = box_styles[(ti * 3 + bi * 4 + col_idx + 2) % len(box_styles)]
                jut = ((ti + bi + col_idx) % 4 == 1)
                y_top = ty0 if jut else ty0 + 1
                c.rect(x, y_top, x + bw - 1, ty0 + 2, st_t[1])
                c.hline(x, x + bw - 1, y_top, st_t[0])
                c.px(x + bw - 1, ty0 + 2, st_t[2])
                if bw == 3:
                    c.px(x + 1, ty0 + 1, st_t[3])

                x += bw + (1 if (col_idx == 1 and (bx1 - bx0) >= 10) else 0)
                col_idx += 1

    # Special storytelling touches:
    # 1) One crimson wand box pulled halfway out of middle bay tier 1 (3/4 top lid visible!)
    c.rect(22, 21, 26, 25, mpl[0])
    c.rect(22, 21, 25, 23, red[4])  # protruding 3/4 top of pulled-out box
    c.rect(22, 24, 25, 25, red[2])  # box end face
    c.px(23, 24, cre[6])            # crisp white seal label
    c.px(24, 26, yel[4])            # dangling gold ribbon tab
    # 2) One emerald ribbon hanging from left bay tier 2
    c.vline(10, 33, 35, grn[4])
    c.px(10, 35, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-wnd-craft-bn (3x2 = 48x32, Class A)
# Woodworker bench with hand-carving lathe, wood shavings, chisels, and unfinished holly wands.
# ---------------------------------------------------------------------------
def make_wnd_craft_bn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    cre = R["cream"]
    aka = R["aka"]
    stw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # Lower stretcher shelf & seasoned wood blanks underneath (x=6..41, y=22..26)
    c.rect(6, 22, 41, 26, dkw[1])
    c.rect(7, 23, 40, 25, wod[3])
    c.hline(7, 40, 23, wod[2])
    # Stacked wand timber billets on lower shelf
    c.rect(11, 21, 24, 24, dkw[2])
    c.hline(12, 23, 22, ced[4])
    c.hline(12, 23, 23, cha[3])
    c.px(11, 22, cre[5])  # cut end-grain
    c.px(11, 23, ced[5])
    # Small brass glue/oil tin on lower right shelf
    c.rect(31, 21, 35, 24, yel[2])
    c.rect(32, 22, 34, 23, yel[4])
    c.px(32, 21, yel[5])

    # Sturdy timber legs (front & rear glimpse)
    for lx in (3, 41):
        c.rect(lx, 17, lx + 3, 29, dkw[1])
        c.rect(lx + 1, 17, lx + 2, 28, wod[4])
        c.vline(lx + 1, 17, 28, ced[4])
    # Rear inner leg hints
    for rlx in (8, 37):
        c.rect(rlx, 20, rlx + 2, 27, dkw[2])

    # Thick butcher-block workbench top (3/4 top plane: y=7..16 -> 10px deep!)
    c.rect(2, 6, 45, 19, dkw[1])     # bench upper silhouette
    c.hline(3, 44, 6, wod[3])        # back bevel
    c.rect(3, 7, 44, 15, ced[4])     # sunlit seasoned oak/cedar top plane
    c.hline(3, 44, 7, ced[5])        # top-left light edge
    c.vline(3, 7, 15, ced[5])
    # Butcher-block plank lamination lines & subtle vice dog-holes
    c.hline(4, 43, 10, ced[3])
    c.hline(4, 43, 13, ced[3])
    for dhx in (14, 20, 28, 34):
        c.px(dhx, 14, wod[2])
    # Crisp front lip & front apron (y=16..19)
    c.hline(3, 44, 15, ced[6])       # bright front tabletop bevel
    c.rect(3, 16, 44, 18, wod[4])    # front apron face
    c.hline(3, 44, 18, wod[2])
    # Small tool drawer in right apron (x=27..39, y=16..18)
    c.frame(27, 16, 39, 18, dkw[2])
    c.hline(28, 38, 17, cha[4])
    c.px(33, 17, yel[5])             # brass drawer knob

    # Front woodworker's face-vise on left apron (x=7..14, y=15..21)
    c.rect(7, 15, 14, 19, dkw[2])
    c.rect(8, 16, 13, 18, cha[4])
    c.hline(8, 13, 15, ced[5])       # top of vise jaw
    c.rect(10, 17, 11, 20, stl[3])   # steel vise screw hub
    c.hline(8, 13, 20, stl[5])       # T-bar vise handle
    c.px(8, 20, yel[4])
    c.px(13, 20, yel[4])

    # Hand-carving wood lathe mounted on left-center benchtop (x=5..26, y=2..12)
    # Cast-iron lathe bed bar (x=6..25, y=10..11)
    c.rect(6, 10, 25, 11, stl[1])
    c.hline(6, 25, 10, stl[3])
    c.hline(7, 25, 12, ced[2])       # cast shadow on tabletop
    # Headstock upright (left: x=6..9, y=3..11) + brass drive pulley/handwheel (x=4..5, y=4..8)
    c.rect(6, 3, 9, 11, stl[1])
    c.rect(7, 4, 8, 10, stl[3])
    c.px(7, 4, ibu[6])
    # Brass handwheel on far left
    c.vline(4, 4, 8, yel[3])
    c.vline(5, 3, 9, yel[4])
    c.px(4, 5, yel[5])
    c.px(10, 6, stl[5])              # drive spur chuck
    # Tailstock upright (right: x=23..25, y=4..11) + brass locking wheel
    c.rect(23, 4, 25, 11, stl[1])
    c.vline(24, 5, 10, stl[4])
    c.px(22, 6, stl[5])              # live center point
    c.px(26, 6, yel[5])              # brass feed screw knob
    c.px(24, 3, yel[4])              # top locking lever

    # Tapered pale holly wand blank spinning between lathe centers (x=11..21, y=6)
    c.hline(11, 14, 6, cre[5])       # carved handle bulb
    c.hline(12, 13, 5, cre[6])       # handle ring detail
    c.hline(12, 13, 7, stw[3])
    c.hline(15, 21, 6, cre[6])       # slender tapered holly shaft
    c.hline(15, 18, 7, cre[4])

    # Curled wood shavings scattered under the lathe on tabletop
    for sx, sy, sc in [
        (11, 9, cre[6]), (12, 9, cre[5]), (14, 8, stw[5]), (15, 9, cre[6]),
        (17, 9, cre[5]), (18, 8, ced[6]), (20, 9, cre[6]), (13, 12, cre[5]),
        (16, 12, stw[5]), (17, 13, cre[6]), (21, 12, ced[5]),
    ]:
        c.px(sx, sy, sc)

    # Right half of benchtop (x=28..43, y=7..14): Chisels, gouges & unfinished wands
    # Dark leather tool mat (x=28..35, y=8..13)
    c.rect(28, 8, 35, 13, cha[1])
    c.rect(29, 9, 34, 12, aka[2])
    # 3 steel carving chisels lying vertically/slightly staggered
    for cx, hcol in ((29, aka[5]), (31, yel[4]), (33, ced[5])):
        c.vline(cx, 8, 10, ibu[6])   # bright steel gouge blade
        c.vline(cx, 11, 13, hcol)    # turned wooden handle
    # Two unfinished wands (one dark ebony, one warm cherry) laid diagonally at x=36..43
    c.line(36, 13, 42, 8, dkw[1])
    c.px(36, 13, yel[5])             # brass pommel cap
    c.line(38, 14, 43, 10, cha[5])
    c.px(38, 14, aka[6])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-wnd-cushion (3x2 = 48x32, Class A)
# Glass-topped mahogany counter displaying three ornate carved wands on crimson velvet cushions.
# ---------------------------------------------------------------------------
def make_wnd_cushion() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    cre = R["cream"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right ground shadow
    c.rect(4, 28, 45, 30, asp[0])
    c.hline(6, 44, 31, asp[1])

    # Carved bracket feet along base (y=27..29)
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 27, fx1, 29, dkw[0])
        c.rect(fx0 + 1, 27, fx1 - 1, 28, cha[3])
        c.px(fx0 + 1, 27, yel[4])    # brass toe cap

    # Counter outer mahogany frame (x=2..45, y=4..27)
    c.rect(2, 4, 45, 27, dkw[0])

    # 3/4 Top plane: Mahogany & brass vitrine frame surrounding beveled glass top (y=4..16 -> 13px!)
    c.rect(3, 5, 44, 15, cha[3])     # top mahogany frame border
    c.hline(3, 44, 5, cha[5])        # sunlit rear-top mahogany edge
    c.vline(3, 5, 15, cha[5])
    c.hline(3, 44, 16, cha[6])       # crisp front counter lip highlight
    # Brass corner L-brackets on the 4 corners of the top vitrine frame
    for bx, by in ((3, 5), (43, 5), (3, 15), (43, 15)):
        c.px(bx, by, yel[5])
        c.px(bx + (1 if bx < 20 else -1), by, yel[4])

    # Interior glass-covered display well (x=5..42, y=6..14)
    c.rect(5, 6, 42, 14, dkw[1])     # dark recessed velvet well floor

    # Three plush tufted crimson-velvet display cushions inside the glass top!
    cushions = [
        (6, 15),   # Left cushion
        (19, 28),  # Center cushion
        (32, 41),  # Right cushion
    ]
    for idx, (cx0, cx1) in enumerate(cushions):
        # Gold-corded corner tassels
        c.rect(cx0, 7, cx1, 13, mpl[1])
        c.rect(cx0 + 1, 7, cx1 - 1, 12, red[2])   # plush crimson velvet body
        c.hline(cx0 + 1, cx1 - 2, 7, red[3])      # top-left velvet highlight sheen
        c.vline(cx0 + 1, 7, 11, red[3])
        c.hline(cx0 + 1, cx1 - 1, 13, mpl[0])     # cushion drop shadow
        # Gold tassel corners
        for tx, ty in ((cx0, 7), (cx1, 7), (cx0, 13), (cx1, 13)):
            c.px(tx, ty, yel[4])

        # Ornate carved wand displayed diagonally/horizontally on each cushion!
        if idx == 0:
            # 1) Pale Holly / Ivory spiral wand
            c.line(cx0 + 1, 11, cx1 - 1, 8, cre[5])
            c.px(cx0 + 1, 11, yel[5])             # gold pommel
            c.px(cx0 + 2, 11, cre[6])             # carved guard
            c.px(cx0 + 5, 9, cre[6])
            c.px(cx1 - 1, 8, cwh[5])              # silver-white tip glint
        elif idx == 1:
            # 2) Dark Elder wand with clustered spheres & gold collar
            c.line(cx0 + 1, 10, cx1 - 1, 10, dkw[1])
            c.px(cx0 + 1, 10, yel[5])
            c.px(cx0 + 3, 10, cha[5])             # elderberry node 1
            c.px(cx0 + 5, 10, cha[5])             # elderberry node 2
            c.px(cx0 + 7, 10, cha[4])             # elderberry node 3
            c.px(cx0 + 2, 9, mpl[3])              # subtle cushion indentation
        else:
            # 3) Ornate Cherry-wood & Emerald-inlaid wand with tiny golden spark
            c.line(cx0 + 1, 8, cx1 - 1, 11, aka[5])
            c.px(cx0 + 1, 8, grn[4])              # emerald jewel pommel
            c.px(cx0 + 2, 9, yel[5])              # gold collar
            c.px(cx1 - 1, 12, yel[5])             # faint warm shimmer near tip

    # Diagonal glass-top specular reflection lines (broken pixel glints so cushions stay sharp!)
    for gx, gy in [(8, 6), (9, 7), (10, 8), (22, 6), (23, 7), (24, 8), (37, 6), (38, 7)]:
        c.px(gx, gy, gls[6])
    c.hline(5, 42, 6, gls[4])        # subtle rear glass bevel

    # Front elevation (y=17..26):
    # Upper front glass showcase strip (y=17..20) showing cushion edge & brass dividers
    c.rect(4, 17, 43, 20, gls[2])
    c.hline(5, 42, 19, red[2])       # crimson velvet tray front edge visible through front glass
    c.hline(5, 42, 20, gls[1])
    for gx in (7, 20, 34):
        c.px(gx, 18, gls[5])         # front glass glint
        c.px(gx + 1, 17, gls[6])
    # Brass mullions on front vitrine
    for mx in (3, 17, 30, 44):
        c.vline(mx, 17, 20, yel[3])

    # Lower carved mahogany wainscoting panels (y=21..26)
    c.hline(3, 44, 21, yel[4])       # thin brass belt molding
    c.rect(3, 22, 44, 26, cha[2])
    for px0, px1 in ((5, 15), (19, 28), (32, 42)):
        c.frame(px0, 22, px1, 25, dkw[1])
        c.rect(px0 + 1, 23, px1 - 1, 24, cha[4])
        c.hline(px0 + 1, px1 - 1, 23, cha[5])
    c.hline(3, 44, 26, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-wnd-core-rack (2x2 = 32x32, Class A)
# Small illuminated apothecary shelf holding glowing bottles of phoenix feather and unicorn hair.
# ---------------------------------------------------------------------------
def make_wnd_core_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    cha = R["cha"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 28, 30, asp[0])
    c.hline(7, 27, 31, asp[1])

    # Carved bun feet
    for fx in (4, 25):
        c.rect(fx, 28, fx + 2, 29, dkw[1])
        c.px(fx + 1, 28, cha[4])

    # Main carved walnut apothecary cabinet body (x=3..28, y=3..28)
    c.rect(3, 4, 28, 28, dkw[0])

    # Ornate arched back gallery crest at rear of 3/4 top (y=2..4)
    c.hline(8, 23, 2, dkw[1])
    c.hline(6, 25, 3, cha[4])
    c.px(15, 2, yel[4])              # brass sun-star emblem on crest
    c.px(16, 2, yel[5])

    # 3/4 Top wooden deck (y=4..9 -> 6px deep top plane + 3px crest = 9px!)
    c.rect(4, 4, 27, 8, cha[4])
    c.hline(4, 27, 4, cha[3])
    c.hline(4, 27, 9, ced[5])        # sunlit front molding lip
    c.hline(4, 27, 10, dkw[0])       # overhang shadow
    # Small wax-sealed parchment core certificate & corked mini-vial resting on top deck
    c.rect(6, 5, 12, 7, cre[5])      # rolled parchment scroll on top left
    c.hline(6, 12, 5, cre[6])
    c.px(9, 6, red[3])               # red wax seal
    c.rect(21, 4, 23, 7, gls[4])     # tiny crystal vial on top right
    c.px(22, 3, ced[4])              # cork
    c.px(22, 5, ora[5])              # glowing ember drop

    # Cabinet side stiles & middle shelf + bottom drawer
    c.rect(3, 10, 5, 27, cha[2])
    c.vline(4, 10, 27, cha[4])
    c.rect(26, 10, 28, 27, dkw[2])
    c.vline(27, 10, 27, cha[2])

    # Illuminated Shelf 1 (Upper: y=11..17) — warm golden-amber candlelight backdrop
    c.rect(6, 11, 25, 17, dkw[1])
    c.rect(7, 12, 24, 16, wod[2])    # warm illuminated backboards

    # Jar 1A (x=7..11, y=11..17): Phoenix Tail Feather Jar (blazing amber-gold & scarlet plume!)
    c.rect(7, 12, 11, 17, gls[2])
    c.hline(8, 10, 11, ced[4])       # cork stopper
    c.vline(7, 13, 16, gls[5])       # glass rim highlight
    c.px(9, 13, yel[5])              # fiery tip of phoenix feather
    c.px(9, 14, ora[5])
    c.px(8, 15, ora[4])
    c.px(9, 15, yel[4])
    c.px(10, 16, red[4])             # crimson quill base
    c.px(6, 14, ora[3])              # warm glow spilled onto shelf wall!

    # Jar 1B (x=13..18, y=11..17): Unicorn Tail Hair Jar (luminous silver-moonlight strands!)
    c.rect(13, 12, 18, 17, gls[2])
    c.hline(14, 17, 11, ced[5])      # cork stopper
    c.vline(13, 13, 16, gls[6])
    c.px(15, 13, whi[6])             # coiled pearlescent hair loop
    c.px(16, 14, cwh[5])
    c.px(14, 15, whi[6])
    c.px(15, 16, gls[6])
    c.px(17, 15, gls[5])

    # Jar 1C (x=20..24, y=11..17): Dragon Heartstring Jar (pulsing ruby-magenta filament!)
    c.rect(20, 12, 24, 17, gls[1])
    c.hline(21, 23, 11, ced[4])
    c.vline(20, 13, 16, gls[5])
    c.px(22, 13, pnk[5])
    c.px(21, 14, red[4])
    c.px(22, 15, pnk[4])
    c.px(23, 16, red[3])

    # Shelf divider 1 (y=18) with tiny brass core labels
    c.hline(5, 26, 18, cha[4])
    for lx in (9, 15, 22):
        c.px(lx, 18, yel[5])

    # Illuminated Shelf 2 (Lower: y=19..24) — second row of glowing specimen bottles
    c.rect(6, 19, 25, 24, dkw[1])
    # Jar 2A (x=7..12, y=19..24): Golden Phoenix Down bottle
    c.rect(7, 20, 12, 24, gls[2])
    c.hline(8, 11, 19, yel[4])       # brass screw cap
    c.px(9, 21, yel[5])
    c.px(10, 22, ora[5])
    c.px(9, 23, ora[4])
    c.px(7, 21, gls[5])
    # Jar 2B (x=14..18, y=19..24): Veela/Thestral silver-violet essence bottle
    c.rect(14, 20, 18, 24, gls[2])
    c.hline(15, 17, 19, ced[4])
    c.px(16, 21, pnk[5])
    c.px(15, 22, cwh[5])
    c.px(16, 23, gls[5])
    # Jar 2C (x=20..24, y=19..24): Unicorn hair twin vial
    c.rect(20, 20, 24, 24, gls[3])
    c.hline(21, 23, 19, yel[4])
    c.px(22, 21, whi[6])
    c.px(21, 22, gls[6])
    c.px(22, 23, cwh[5])

    # Bottom carved apothecary drawer (y=25..27)
    c.hline(4, 27, 25, cha[4])
    c.rect(5, 26, 26, 27, dkw[3])
    c.px(11, 26, yel[5])             # left brass pull
    c.px(20, 26, yel[5])             # right brass pull

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-wnd-wood-bin (2x2 = 32x32, Class A)
# Wooden barrel stand packed upright with seasoned ash, willow, and elder wood billets.
# ---------------------------------------------------------------------------
def make_wnd_wood_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stw = R["straw"]
    cre = R["cream"]
    stl = R["steel"]
    yel = R["yellow"]
    red = R["red"]
    asp = R["asphalt"]

    # Elliptical bottom-right floor contact shadow
    c.ellipse(17.0, 28.5, 10.5, 2.5, asp[0])
    c.hline(10, 25, 30, asp[1])

    # Back rim of 3/4 barrel mouth (y=9..15, x=6..25)
    c.ellipse(15.5, 12.0, 9.8, 3.6, dkw[1])
    c.ellipse(15.5, 12.2, 8.6, 2.7, dkw[0])  # dark hollow barrel interior

    # Upright seasoned wand-wood billets protruding from barrel (y=2..14)
    # Each billet: (x0, w, y_top, y_bot, shaft_dark, shaft_lit, endgrain_col, heart_col)
    billets = [
        # Back row billets (drawn first so front billets overlap naturally!)
        (8,  3, 5, 12, dkw[1], dkw[3], ced[5], dkw[2]),   # Dark Elder branch (left rear)
        (12, 3, 2, 12, wod[2], ced[4], cre[6], ced[4]),   # Tall Pale Holly billet
        (16, 4, 4, 12, cha[2], cha[4], cre[5], cha[3]),   # Seasoned Cherry limb
        (21, 3, 5, 12, stw[2], stw[4], cre[6], stw[3]),   # Golden Ash stave (right rear)
        # Front row billets
        (7,  3, 8, 13, stw[1], stw[3], stw[5], wod[3]),   # Pale Willow rod (front left)
        (10, 3, 6, 14, cha[1], cha[5], ced[6], cha[3]),   # Warm Red-Oak billet
        (14, 3, 5, 14, dkw[1], dkw[4], cre[5], dkw[3]),   # Blackthorn knotted branch
        (18, 3, 7, 14, wod[2], ced[5], cre[6], wod[4]),   # English Yew billet
        (21, 3, 8, 13, cha[2], cha[4], ced[5], cha[2]),   # Mahogany billet (front right)
    ]
    for bx, bw, yt, yb, s_dk, s_lt, eg_col, ht_col in billets:
        # Cylindrical bark shaft
        c.rect(bx, yt + 1, bx + bw - 1, yb, s_dk)
        c.vline(bx, yt + 1, yb, s_lt)
        if bw >= 3:
            c.vline(bx + 1, yt + 1, yb, s_lt)
        # 3/4 Oval cut end-grain face at top of billet!
        c.hline(bx, bx + bw - 1, yt, eg_col)
        c.hline(bx, bx + bw - 1, yt + 1, eg_col)
        if bw >= 3:
            c.px(bx + 1, yt + 1, ht_col)  # tiny darker heartwood pith ring!

    # Gnarly side twig spur on tall holly/elder billets for organic silhouette
    c.px(11, 4, ced[4])
    c.px(20, 5, cha[4])

    # Barrel body front cylinder (x=6..25, y=13..28)
    for y in range(13, 29):
        # Slight barrel belly bulge in middle rows (y=17..23 -> x=5..26)
        bulge = 1 if 16 <= y <= 24 else 0
        x0, x1 = 6 - bulge, 25 + bulge
        for x in range(x0, x1 + 1):
            # Cylindrical horizontal shading (sunlit left-center, shaded right)
            rel = (x - x0) / max(1, (x1 - x0))
            if x == x0 or x == x1:
                col = dkw[0]
            elif rel < 0.22:
                col = ced[4]
            elif rel < 0.45:
                col = ced[5]
            elif rel < 0.68:
                col = wod[4]
            elif rel < 0.85:
                col = wod[2]
            else:
                col = dkw[2]
            # Vertical stave seams every 3px
            if x not in (x0, x1) and (x % 3 == 0):
                col = wod[2] if rel < 0.6 else dkw[1]
            c.px(x, y, col)

    # Front lip of 3/4 barrel wooden rim (curves across y=13..15)
    c.hline(7, 9, 14, ced[5])
    c.hline(10, 21, 15, ced[6])
    c.hline(22, 24, 14, wod[4])
    c.hline(10, 21, 16, dkw[1])      # crisp under-rim shadow

    # Curved wrought-iron & riveted hoops (upper hoop y=17..18, lower hoop y=24..25)
    for hy in (17, 24):
        bx0 = 5 if hy == 17 else 6
        bx1 = 26 if hy == 17 else 25
        c.hline(bx0 + 1, bx1 - 1, hy + 1, stl[2])
        c.hline(bx0, bx0 + 2, hy, stl[4])
        c.hline(bx1 - 2, bx1, hy, stl[1])
        c.hline(bx0 + 3, bx1 - 3, hy + 1, stl[3])
        c.hline(bx0 + 4, bx1 - 4, hy, ibu_or_stl := stl[4])
        # Brass rivets along iron hoop
        for rx in (bx0 + 3, 15, bx1 - 3):
            c.px(rx, hy + 1, yel[4])

    # Curved bottom rim of barrel (y=28..29)
    c.hline(8, 23, 28, dkw[1])
    c.hline(10, 21, 29, dkw[0])

    # Hanging parchment wood-grade tag draped over front-left barrel rim (x=8..11, y=15..19)
    c.vline(9, 14, 15, red[3])       # red twine
    c.rect(8, 16, 10, 19, cre[5])    # parchment label tag
    c.px(8, 16, cre[6])
    c.px(9, 18, dkw[3])              # tiny handwritten rune mark

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-wnd-measure (2x2 = 32x32, Class A)
# Quaint wooden shop desk with coiled brass tape measure, caliper, and customer ledger.
# ---------------------------------------------------------------------------
def make_wnd_measure() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    red = R["red"]
    mpl = R["maple"]
    stl = R["steel"]
    gls = R["glass"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 28, 30, asp[0])
    c.hline(7, 27, 31, asp[1])

    # Turned wooden legs & lower archive shelf (y=19..29)
    # Lower stretcher shelf (x=6..25, y=24..26)
    c.rect(6, 24, 25, 26, dkw[1])
    c.hline(7, 24, 24, wod[4])
    # Bound archive box of old wand measurements on lower shelf (x=10..20, y=21..24)
    c.rect(10, 21, 20, 24, dkw[2])
    c.rect(11, 22, 19, 23, cha[4])
    c.px(15, 22, cre[5])             # tiny archive label

    # Front & rear turned legs
    for lx in (4, 25):
        c.rect(lx, 18, lx + 2, 29, dkw[0])
        c.vline(lx + 1, 18, 28, cha[4])
        c.px(lx + 1, 21, ced[5])     # turned baluster ring highlight
        c.px(lx + 1, 26, ced[5])

    # Quaint desk upper body & 3/4 desktop (x=3..28, y=5..19)
    c.rect(3, 5, 28, 19, dkw[0])

    # Raised rear pigeonhole rail along back of desk (y=4..7)
    c.rect(4, 4, 27, 7, cha[3])
    c.hline(4, 27, 4, ced[5])        # sunlit top rim of back rail
    # Glass inkwell & tall white swan-quill perched at top-left (x=5..8, y=1..6)
    c.rect(5, 5, 7, 7, gls[2])       # inkpot
    c.px(6, 5, yel[4])               # brass inkpot rim
    c.line(6, 4, 8, 1, whi[6])       # white feather quill plume
    c.px(7, 2, whi[5])
    c.px(8, 2, cre[5])

    # 3/4 Top plane of polished walnut desk (y=7..15 -> 9px deep + 3px rail = 12px!)
    c.rect(4, 7, 27, 14, cha[4])
    c.hline(4, 27, 7, cha[3])
    c.vline(4, 7, 14, cha[5])
    c.hline(4, 27, 15, ced[5])       # crisp front desk edge highlight

    # Open Customer Wand-Measurement Ledger on left-center of desktop (x=6..16, y=8..13)
    c.rect(6, 8, 16, 13, mpl[1])     # burgundy leather cover edge
    c.rect(7, 8, 10, 12, cre[6])     # sunlit left parchment page
    c.rect(12, 8, 15, 12, cre[5])    # right parchment page
    c.vline(11, 8, 12, cha[2])       # center spine crease
    # Tiny ink handwriting lines on pages
    for py in (9, 11):
        c.hline(8, 9, py, ink[2])
        c.hline(13, 14, py, ink[2])
    # Red silk bookmark ribbon hanging over front lip of desk!
    c.vline(10, 12, 16, red[3])
    c.px(10, 16, yel[4])

    # Coiled Magical Brass Tape Measure on right of desktop (x=18..25, y=8..13)
    c.rect(18, 9, 22, 12, yel[2])
    c.rect(19, 9, 21, 11, yel[5])    # gleaming coiled brass spool
    c.px(20, 10, cha[2])             # spool center pin
    # Self-measuring enchanted golden tape arching playfully upward (y=6..12, x=22..26)!
    c.px(22, 8, yel[4])
    c.px(23, 7, yel[5])
    c.px(24, 6, yel[5])
    c.px(25, 7, ora[4])
    c.px(25, 8, yel[4])
    c.px(24, 9, dkw[2])              # tiny measurement tick mark
    c.px(25, 10, yel[5])
    # Precision brass/steel wand caliper beside ledger (x=17..23, y=13..14)
    c.hline(18, 23, 13, stl[5])
    c.px(18, 14, stl[4])
    c.px(21, 14, stl[4])
    c.px(23, 13, yel[4])

    # Front elevation: twin drawers in desk apron (y=16..19)
    c.rect(4, 16, 27, 18, cha[2])
    c.frame(5, 16, 15, 18, dkw[1])
    c.frame(16, 16, 26, 18, dkw[1])
    c.hline(6, 14, 17, cha[3])
    c.hline(17, 25, 17, cha[3])
    c.px(10, 17, yel[5])             # left brass drawer knob
    c.px(21, 17, yel[5])             # right brass drawer knob

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-wnd-sign-hang (2x2 = 32x32, Class A, hang=true)
# Wrought-iron hanging shop bracket holding a carved gold-wand wooden signboard.
# ---------------------------------------------------------------------------
def make_wnd_sign_hang() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    dkw = R["darkwood"]
    cha = R["cha"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]

    # NOTE: hang=true -> cleanly wall-mounted on left edge (x=1..4), NO ground puddle shadow!
    # Vertical wrought-iron wall mounting backplate (x=1..4, y=3..25)
    c.rect(1, 3, 4, 25, kur[0])
    c.rect(2, 4, 3, 24, kur[3])
    c.vline(2, 4, 24, stl[4])        # sunlit top-left bevel of iron plate
    # Brass mounting bolts top & bottom
    c.px(2, 5, yel[4])
    c.px(2, 23, yel[4])
    # Subtle 1px wall-contact shadow immediately behind backplate
    c.vline(5, 8, 25, kur[1])

    # Horizontal 3/4 wrought-iron cantilever arm (x=4..28, y=5..8)
    c.rect(4, 6, 27, 8, kur[0])
    c.hline(4, 27, 6, stl[4])        # visible 3/4 top edge of iron bar catching daylight!
    c.hline(4, 27, 7, kur[2])
    # Spear/acorn gilded finial at outer right tip (x=28..30, y=5..8)
    c.rect(28, 6, 29, 7, yel[4])
    c.px(28, 5, yel[5])
    c.px(30, 6, ora[4])
    c.px(28, 8, ora[2])

    # Upper decorative iron S-scroll above arm (x=6..18, y=2..5)
    for sx, sy, scol in [
        (5, 5, kur[2]), (6, 4, stl[3]), (7, 3, stl[4]), (8, 3, stl[4]),
        (9, 4, kur[2]), (10, 5, kur[1]), (14, 5, kur[2]), (15, 4, stl[3]),
        (16, 4, stl[4]), (17, 5, kur[2]),
    ]:
        c.px(sx, sy, scol)

    # Diagonal curved wrought-iron brace under left corner (x=4..11, y=9..15)
    c.line(4, 15, 10, 9, kur[1])
    c.line(4, 14, 9, 9, stl[3])
    c.px(7, 13, kur[2])              # small curled iron volute

    # Twin brass suspension chains/rings (x=11 and x=24, y=9..11)
    for cx in (11, 24):
        c.vline(cx, 9, 11, yel[4])
        c.px(cx, 10, yel[5])
        c.px(cx + 1, 10, ora[2])

    # Hanging Carved Wooden Signboard (x=7..28, y=12..28)
    # 3/4 Top beveled thickness of wooden signboard (y=12..14 -> visible top rim!)
    c.hline(9, 26, 12, dkw[1])
    c.hline(8, 27, 13, ced[5])       # sunlit top plank thickness of signboard
    c.hline(8, 27, 14, yel[4])       # gilded upper molding border

    # Scalloped Victorian shield-plaque silhouette (y=14..28)
    c.rect(7, 15, 28, 25, dkw[0])
    c.rect(8, 14, 27, 26, dkw[0])
    c.rect(10, 27, 25, 27, dkw[0])
    c.hline(14, 21, 28, dkw[0])

    # Gilded carved frame & rich dark mahogany plaque face
    c.frame(8, 15, 27, 25, yel[3])
    c.hline(8, 26, 15, yel[4])       # top-left sunlit gold frame
    c.vline(8, 15, 24, yel[4])
    c.hline(10, 25, 26, ora[2])      # lower scalloped gold trim
    c.hline(14, 21, 27, yel[3])

    # Recessed dark walnut/mahogany plaque background (x=9..26, y=16..24)
    c.rect(9, 16, 26, 24, dkw[2])
    c.rect(10, 17, 25, 23, dkw[1])
    c.hline(11, 24, 25, dkw[2])

    # Embossed Carved Golden Wand Emblem across the signboard!
    # Handle on bottom-left (x=11..15, y=21..23) tapering to tip at top-right (x=22, y=18)
    c.px(11, 23, ora[4])
    c.px(12, 22, yel[5])             # ornate gold pommel
    c.px(13, 22, ora[4])
    c.px(14, 21, yel[5])             # carved guard ring
    c.line(15, 21, 22, 18, yel[4])   # tapered golden wand shaft
    c.px(16, 20, yel[5])
    c.px(19, 19, yel[5])
    c.px(22, 18, cre[6])             # gleaming wand tip!

    # Carved golden star-sparks radiating around wand tip (x=21..25, y=16..21)
    c.px(24, 17, yel[5])
    c.px(24, 16, yel[4])
    c.px(24, 18, yel[4])
    c.px(23, 17, cre[6])
    c.px(25, 17, yel[4])
    c.px(21, 16, yel[5])
    c.px(24, 21, ora[4])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-wnd-display-w (3x2 = 48x32, Class A)
# Stepped dark-velvet storefront display stand spotlighting an antique boxed wand.
# ---------------------------------------------------------------------------
def make_wnd_display_w() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    nav = R["navy"]
    mpl = R["maple"]
    pnk = R["pink"]
    dkw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 45, 30, asp[0])
    c.hline(7, 44, 31, asp[1])

    # Stepped Lower Tier Podium (x=3..44, y=13..28)
    c.rect(3, 13, 44, 28, ink[0])
    # 3/4 Top plane of Lower Midnight-Velvet Deck (y=13..20 -> 8px deep!)
    c.rect(4, 14, 43, 20, nav[1])
    c.hline(4, 43, 14, nav[2])       # rear velvet highlight
    c.vline(4, 14, 20, nav[2])
    # Gilded brass rope-trim around lower tier perimeter (y=21)
    c.hline(3, 44, 21, yel[4])
    c.px(3, 21, yel[5])
    c.px(44, 21, ora[3])

    # Front pleated dark-velvet drape & carved mahogany plinth of lower tier (y=22..28)
    c.rect(4, 22, 43, 26, ink[1])
    # Subtle vertical velvet pleat folds across front riser
    for vx in range(6, 42, 4):
        c.vline(vx, 22, 25, nav[2])
        c.vline(vx + 1, 22, 26, ink[0])
    # Carved gilded wood base molding & corner feet (y=27..28)
    c.hline(3, 44, 27, cha[3])
    c.hline(4, 43, 28, dkw[1])
    for fx in (4, 23, 42):
        c.px(fx, 27, yel[4])
        c.px(fx + 1, 27, yel[3])

    # Stepped Upper Central Velvet Dais (x=11..36, y=8..19)
    c.rect(11, 8, 36, 19, ink[0])
    # 3/4 Top plane of Upper Dais (y=8..14 -> 7px deep; total stepped top planes = 15px!)
    c.rect(12, 9, 35, 14, mpl[1])    # rich royal plum-crimson velvet focal dais
    c.hline(12, 35, 9, mpl[2])
    # Warm spotlight glow pool across center of upper dais
    c.rect(15, 10, 32, 13, mpl[2])
    # Upper dais gold trim & front riser (y=15..19)
    c.hline(11, 36, 15, yel[4])
    c.rect(12, 16, 35, 18, mpl[0])
    c.hline(11, 36, 19, ink[0])

    # Cream-and-gold calligraphy lore placard centered on upper front riser (x=20..27, y=16..18)
    c.rect(20, 16, 27, 18, yel[3])
    c.rect(21, 16, 26, 17, cre[6])
    c.hline(22, 25, 17, dkw[3])      # fine serif inscription line

    # Open Antique Presentation Wand Box atop the upper dais (x=14..33, y=4..13)
    # Tilted-open velvet lid standing at rear (x=14..33, y=4..7)
    c.rect(14, 4, 33, 7, dkw[1])
    c.hline(14, 33, 4, yel[4])       # gilded lid rim
    c.rect(15, 5, 32, 6, red[2])     # crimson silk inner lid lining
    c.px(15, 5, yel[4])              # brass lid hinge left
    c.px(32, 5, yel[4])              # brass lid hinge right

    # Lower presentation box tray with cream-silk interior cushion (x=14..33, y=8..12)
    c.rect(14, 8, 33, 12, dkw[0])
    c.rect(15, 8, 32, 10, cre[5])    # cream silk interior bed
    c.hline(15, 32, 8, cre[6])
    c.rect(15, 11, 32, 12, cha[3])   # carved wood front wall of antique box
    c.px(23, 11, yel[5])             # tiny gold clasp on box front
    c.px(24, 11, yel[4])

    # Spotlighted Masterpiece Antique Wand resting across the cream silk bed (x=16..31, y=9)
    c.px(16, 9, yel[5])              # ornate filigree gold pommel
    c.px(17, 9, gls[6])              # tiny crystal jewel inset
    c.hline(18, 20, 9, dkw[2])       # carved dark-ebony handle grip
    c.px(21, 9, yel[5])              # gold ring guard
    c.hline(22, 30, 9, cha[4])       # tapered polished rosewood shaft
    c.px(31, 9, yel[5])              # gleaming tip

    # Twin Miniature Brass Spotlight Lamps flanking the lower tier (x=6..8 and x=39..41, y=9..17)
    for lx, aim_dir in ((6, 1), (39, -1)):
        # Brass pedestal base sitting on lower velvet deck
        c.rect(lx, 15, lx + 2, 17, ora[2])
        c.hline(lx, lx + 2, 15, yel[4])
        c.vline(lx + 1, 12, 14, yel[3])  # slender brass stem
        # Hooded brass spotlight reflector aimed inward toward antique box
        c.rect(lx, 9, lx + 2, 11, yel[4])
        c.px(lx + (2 if aim_dir > 0 else 0), 10, cre[6])   # bright spotlight lens!
        c.px(lx + (3 if aim_dir > 0 else -1), 10, yel[5])  # warm light beam glint

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-wnd-spark-urn (2x2 = 32x32, Class A)
# Brass-rimmed testing urn emitting safe golden and emerald test sparks.
# ---------------------------------------------------------------------------
def make_wnd_spark_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kaw = R["kawara"]
    til = R["tile"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    grn = R["green"]
    tel = R["teal"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Soft ground contact shadow
    c.ellipse(16.5, 28.5, 9.0, 2.3, asp[0])
    c.hline(10, 23, 30, asp[1])

    # Stepped octagonal dark-stone & brass pedestal base (x=8..23, y=24..29)
    c.rect(8, 26, 23, 28, kur[0])
    c.hline(9, 22, 29, kur[0])
    c.rect(9, 26, 22, 28, kaw[2])
    c.hline(9, 19, 26, kaw[4])       # sunlit top step of plinth
    c.rect(10, 24, 21, 25, ora[2])   # brass collar ring at waist of foot
    c.hline(11, 18, 24, yel[4])

    # Fluted slate-iron amphora urn belly (y=13..24)
    row_spans = [
        (13, 8, 23),
        (14, 7, 24),
        (15, 7, 24),
        (16, 6, 25),
        (17, 6, 25),
        (18, 6, 25),
        (19, 7, 24),
        (20, 7, 24),
        (21, 8, 23),
        (22, 9, 22),
        (23, 10, 21),
    ]
    for y, x0, x1 in row_spans:
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, (x1 - x0))
            if x == x0 or x == x1:
                col = kur[0]
            elif rel < 0.25:
                col = kaw[4]
            elif rel < 0.48:
                col = kaw[5]
            elif rel < 0.72:
                col = kaw[3]
            else:
                col = kaw[1]
            # Vertical carved fluting grooves on lower belly (y=19..22)
            if 19 <= y <= 22 and x not in (x0, x1) and (x % 3 == 1):
                col = kaw[2] if rel < 0.55 else kaw[1]
            c.px(x, y, col)

    # Engraved golden-brass rune band around urn equator (y=16..18, x=6..25)
    c.hline(7, 24, 16, yel[4])
    c.hline(7, 24, 17, ora[3])
    c.hline(7, 24, 18, ora[1])
    # Glowing emerald & gold rune glyphs inset around equator band
    for rx, rcol in ((9, yel[5]), (12, grn[4]), (15, yel[5]), (18, tel[4]), (21, yel[4])):
        c.px(rx, 17, rcol)

    # Twin forged brass lion-ring side handles (left x=4..6, right x=25..27, y=15..20)
    c.px(5, 15, yel[4])
    c.vline(4, 16, 18, yel[5])
    c.px(5, 19, yel[3])
    c.px(5, 16, ora[3])
    c.px(26, 15, yel[3])
    c.vline(27, 16, 18, ora[3])
    c.px(26, 19, ora[2])

    # 3/4 Top Hammered-Brass Elliptical Rim & Glowing Magical Basin (y=9..15, x=7..24 -> 7px deep!)
    c.ellipse(15.5, 12.0, 8.8, 3.3, ora[2])
    c.ellipse(15.5, 11.8, 8.2, 2.8, yel[4])   # sunlit broad brass lip
    c.hline(9, 19, 9, yel[5])                 # top-left bright brass rim highlight
    c.hline(9, 21, 14, yel[5])                # front brass rim highlight
    # Glowing enchanted testing-sand basin inside mouth (x=9..22, y=10..13)
    c.ellipse(15.5, 11.8, 6.4, 1.9, til[1])
    c.hline(11, 20, 12, grn[2])
    c.hline(13, 18, 11, tel[4])
    c.px(14, 12, yel[5])                      # glowing gold ember in basin
    c.px(17, 12, grn[5])                      # glowing emerald spark in basin

    # Safe Golden & Emerald Magical Test Sparks rising above urn mouth (y=1..11)
    # 1) Large golden 4-point star-spark at top-left-center (cx=13, cy=5)
    c.px(13, 5, cre[6])
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        c.px(13 + dx, 5 + dy, yel[5])
    c.px(13, 3, yel[4])
    c.px(13, 7, ora[4])
    c.px(11, 5, yel[4])
    c.px(15, 5, yel[4])

    # 2) Crisp emerald-teal 4-point star-spark at upper-right (cx=19, cy=4)
    c.px(19, 4, tel[5])
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        c.px(19 + dx, 4 + dy, grn[4])
    c.px(19, 2, grn[3])

    # 3) Secondary golden & emerald swirling magic motes rising from basin
    motes = [
        (10, 9, grn[5]), (11, 8, tel[4]),
        (15, 9, yel[5]), (16, 8, ora[4]),
        (20, 9, yel[5]), (21, 7, yel[4]),
        (17, 6, grn[5]), (10, 3, yel[4]),
        (16, 2, cre[6]), (22, 5, tel[4]),
    ]
    for mx, my, mcol in motes:
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-wnd-shaving-dc (2x1 = 32x16, Class C, decal=true)
# Walkable workshop floor decal of curled pale wood shavings and sawdust.
# ---------------------------------------------------------------------------
def make_wnd_shaving_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    cre = R["cream"]
    ced = R["cedar"]
    stw = R["straw"]
    wod = R["wood"]
    ear = R["earth"]
    soi = R["soil"]

    # Walkable flat floor decal (Class C): organic non-rectangular clusters,
    # gentle contrast, soft 1px wood-tone contact shadow (never pure black or tall elevation).

    # Soft fine sawdust patches (subtle warm earth/straw speckles lying flat on floor)
    sawdust = [
        (6, 7, ear[3]), (7, 8, stw[3]), (8, 7, ear[4]), (9, 9, ear[2]),
        (12, 5, stw[3]), (13, 6, ear[4]), (14, 10, ear[3]), (15, 11, stw[3]),
        (18, 6, ear[3]), (19, 7, stw[4]), (20, 9, ear[2]), (22, 8, ear[4]),
        (24, 10, stw[3]), (25, 6, ear[3]), (10, 12, ear[3]), (4, 10, ear[2]),
    ]
    for sx, sy, scol in sawdust:
        c.px(sx, sy, scol)

    # Helper for spiral curled plane shavings lying flat on ground
    # Curl 1 (left-center, x=5..10, y=5..9): Pale holly spiral ribbon
    for x, y, col in [
        (6, 9, soi[2]), (7, 10, soi[2]), (8, 10, soi[2]), (9, 9, soi[2]),  # soft contact shadow
        (5, 7, cre[4]), (6, 6, cre[5]), (7, 6, cre[6]), (8, 6, cre[5]),
        (9, 7, cre[4]), (9, 8, stw[4]), (8, 9, cre[5]), (7, 9, cre[6]),
        (6, 8, stw[3]), (7, 7, ced[3]),  # inner hollow curl shadow
    ]:
        c.px(x, y, col)

    # Curl 2 (center, x=13..18, y=6..11): Warm cedar S-ribbon shaving
    for x, y, col in [
        (14, 11, soi[2]), (15, 11, soi[2]), (17, 10, soi[2]), (18, 9, soi[2]),
        (13, 9, ced[4]), (14, 8, ced[5]), (15, 8, ced[6]), (16, 9, ced[4]),
        (17, 9, ced[5]), (18, 8, ced[6]), (17, 7, ced[4]), (16, 7, wod[3]),
        (14, 10, ced[5]), (15, 10, ced[4]),
    ]:
        c.px(x, y, col)

    # Curl 3 (upper center-left, x=10..14, y=2..5): Small ash curl
    for x, y, col in [
        (11, 5, soi[2]), (12, 5, soi[2]), (13, 4, soi[2]),
        (10, 3, stw[4]), (11, 2, cre[5]), (12, 2, cre[6]), (13, 3, stw[4]),
        (12, 4, stw[5]), (11, 4, stw[3]),
    ]:
        c.px(x, y, col)

    # Curl 4 (right, x=21..26, y=4..8): Pale golden birch curl
    for x, y, col in [
        (22, 8, soi[2]), (23, 8, soi[2]), (25, 7, soi[2]),
        (21, 6, cre[4]), (22, 5, cre[6]), (23, 4, cre[5]), (24, 5, stw[4]),
        (25, 6, cre[5]), (24, 7, cre[4]), (23, 7, stw[5]), (23, 6, ear[2]),
    ]:
        c.px(x, y, col)

    # Curl 5 (lower right, x=20..24, y=10..13): Tiny wood chip & curl
    for x, y, col in [
        (21, 13, soi[2]), (22, 13, soi[2]), (23, 12, soi[2]),
        (20, 11, ced[5]), (21, 11, ced[6]), (22, 12, ced[4]), (23, 11, cre[5]),
    ]:
        c.px(x, y, col)

    # Tiny scattered wood splinters & chips near edges (organic scatter)
    for x, y, col in [
        (3, 9, ced[4]), (4, 9, cre[5]),
        (9, 12, ced[5]), (8, 12, wod[3]),
        (17, 4, cre[5]), (18, 4, stw[4]),
        (27, 9, ced[4]), (28, 9, stw[5]), (27, 10, soi[2]),
    ]:
        c.px(x, y, col)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-wnd-box-wall", 3, 3, "Class A", make_wnd_box_wall),
    ("wz-w02-wnd-craft-bn", 3, 2, "Class A", make_wnd_craft_bn),
    ("wz-w02-wnd-cushion", 3, 2, "Class A", make_wnd_cushion),
    ("wz-w02-wnd-core-rack", 2, 2, "Class A", make_wnd_core_rack),
    ("wz-w02-wnd-wood-bin", 2, 2, "Class A", make_wnd_wood_bin),
    ("wz-w02-wnd-measure", 2, 2, "Class A", make_wnd_measure),
    ("wz-w02-wnd-sign-hang", 2, 2, "Class A (hang)", make_wnd_sign_hang),
    ("wz-w02-wnd-display-w", 3, 2, "Class A", make_wnd_display_w),
    ("wz-w02-wnd-spark-urn", 2, 2, "Class A", make_wnd_spark_urn),
    ("wz-w02-wnd-shaving-dc", 2, 1, "Class C (decal)", make_wnd_shaving_dc),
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
    cell_w, cell_h = 280, 276
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon & Hogsmeade Shops - Batch w02_b01 Wandmaker Workshop, Shelves & Core Jars (4x QA + 1x | fable-city.json)",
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
        stage_y = y0 + 12 + (196 - sp4.height) // 2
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

        short_id = item_id.replace("wz-w02-", "")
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
