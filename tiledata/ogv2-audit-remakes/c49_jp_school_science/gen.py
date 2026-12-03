#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c49_jp_school_science.

Generates all 9 `jp_city` Japanese school, science-room & abandoned-school interior
3/4 top-down remake sprites into `tiledata/ogv2-audit-remakes/c49_jp_school_science/pieces/`:
  1. jp-ogv2-in-sc-bookshelf.png        (32x32, 2x2) - School library warm-oak bookshelf
  2. jp-ogv2-in-sc-cleaning-locker.png  (16x32, 1x2) - Classroom pale-oak/steel cleaning locker
  3. jp-ogv2-in-sc-instrument-shelf.png (32x32, 2x2) - Music-room birch instrument storage rack
  4. jp-ogv2-in-sc-med-shelf.png        (16x32, 1x2) - Nurse's office white glass medicine cabinet
  5. jp-ogv2-in-sc-shoe-locker.png      (32x32, 2x2) - School entrance wooden getabako shoe rack
  6. jp-ogv2-in-sc-specimen-case.png    (16x32, 1x2) - Science-room dark-oak glass specimen cabinet
  7. jp-ogv2-in-sc-fume-hood.png        (16x32, 1x2) - Chemistry lab steel fume-hood exhaust cabinet
  8. jp-ogv2-in-as-bookshelf-dusty.png  (32x32, 2x2) - Abandoned-school dusty cobwebbed bookshelf
  9. jp-ogv2-in-as-shoe-locker-rot.png  (32x32, 2x2) - Abandoned-school rotting mossy getabako

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), material-tinted outlines (`#000000` == 0px),
and prominent 4-6px 3/4 top surfaces/roof planes to eliminate G2 FLAT_FRONT.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
ALLOWED_RGBA = {col for cols in R.values() for col in cols} | {CLEAR}


class Canvas:
    """Bounds-checked RGBA pixel canvas restricted strictly to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        assert col in ALLOWED_RGBA, f"Illegal color: {col}"
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only on transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["kuro"][0] if core else R["pavement"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-sc-bookshelf.png (32x32, 2x2)
# Japanese school library warm-oak bookshelf in 3/4 top-down: visible sunlit
# top shelf ledge (with bookend & small stack), 3 deep shelves densely packed
# with colorful hardcover books & encyclopedias, floor shadow.
# =============================================================================
def gen_sc_bookshelf() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    red, nav, blu, grn, mid = R["red"], R["navy"], R["blue"], R["green"], R["midori"]
    yel, org, tel, rft = R["yellow"], R["orange"], R["teal"], R["rooftile"]
    crm, wht, stl, ink = R["cream"], R["white"], R["steel"], R["ink"]

    # --- Sunlit Warm-Oak 3/4 Top Shelf Ledge (x=1..29, y=2..8 -> 6px deep top) ---
    c.hline(2, 28, 2, dw[1])                       # material-tinted NW rear outline
    c.vline(1, 3, 28, dw[1])                       # left wood outline
    c.vline(29, 3, 28, dw[0])                      # shaded right outline

    for y in range(3, 7):
        for x in range(2, 29):
            if y == 3:
                col = ced[6] if x < 18 else ced[5]
            elif x == 2:
                col = ced[6]
            elif x == 28:
                col = wood[4]
            elif y == 5 and 4 <= x <= 26:
                col = wood[6] if x < 17 else wood[5]  # subtle oak plank grain seam
            else:
                col = ced[5] if (x + y < 23) else ced[4]
            c.set(x, y, col)

    # Crisp sunlit front cornice bullnose lip (y=7) & cornice overhang shadow (y=8)
    c.hline(2, 19, 7, ced[6])
    c.hline(20, 28, 7, ced[5])
    c.hline(2, 28, 8, dw[1])

    # Top Prop 1 (Left x=5..10, y=1..6): L-shaped teal-steel bookend + 2 upright books
    c.vline(5, 2, 5, tel[4])                       # upright metal bookend plate
    c.set(5, 2, tel[5])
    c.hline(4, 5, 5, stl[4])                       # bookend foot
    # Crimson reference book (x=6..7, y=1..5)
    c.set(6, 1, crm[5]); c.set(7, 1, red[4])
    c.vline(6, 2, 5, red[4]); c.vline(7, 2, 5, red[2])
    c.set(6, 4, wht[6])                            # library call-number label
    # Navy dictionary volume (x=8..9, y=1..5)
    c.set(8, 1, crm[5]); c.set(9, 1, nav[3])
    c.vline(8, 2, 5, nav[4]); c.vline(9, 2, 5, nav[2])
    c.set(8, 3, yel[4])                            # gold spine band
    c.hline(6, 10, 6, wood[4])                     # top-ledge contact shadow

    # Top Prop 2 (Right x=18..24, y=2..6): Flat horizontal stack of 2 school books
    # Upper green hardcover (x=19..23, y=2..3)
    c.hline(19, 22, 2, grn[4]); c.set(23, 2, grn[3])
    c.set(19, 3, grn[3]); c.hline(20, 23, 3, wht[6])  # crisp white fore-edge pages
    # Lower ochre/orange textbook (x=18..24, y=4..5)
    c.hline(18, 22, 4, org[4]); c.hline(23, 24, 4, org[3])
    c.set(18, 5, org[3]); c.hline(19, 23, 5, crm[6]); c.set(24, 5, crm[4])
    c.hline(19, 25, 6, wood[4])                    # stack shadow on oak ledge

    # --- Oak Frame Uprights & Center Divider (y=9..27) ---
    for y in range(9, 27):
        c.set(2, y, ced[5] if y < 18 else wood[6])
        c.set(3, y, wood[5] if y < 18 else wood[4])
        c.set(15, y, ced[4] if y < 18 else wood[5])  # center vertical divider
        c.set(27, y, wood[4] if y < 18 else wood[3])
        c.set(28, y, wood[3] if y < 18 else wood[2])

    # Deep recessed interior shadow backing behind all 6 book bays
    c.rect(4, 9, 14, 25, ink[0])
    c.rect(16, 9, 26, 25, ink[0])

    def draw_book_run(y_floor: int, books: list[tuple[int, int, int, tuple, tuple, tuple | None, bool]]) -> None:
        """Draw packed school books: (x0, w, h, hi_col, sh_col, band_col, call_tag)."""
        for x0, bw, bh, hi_c, sh_c, band_c, tag in books:
            y_top = y_floor - bh + 1
            for bx in range(x0, x0 + bw):
                col = hi_c if bx == x0 else sh_c
                for by in range(y_top, y_floor + 1):
                    if by == y_top:
                        # Visible 3/4 top page edge under shelf shadow
                        c.set(bx, by, crm[5] if bx == x0 else hi_c)
                    elif tag and by == y_floor - 1 and bx == x0:
                        c.set(bx, by, wht[6])      # white Japanese library spine sticker
                    elif band_c is not None and by == y_top + 1:
                        c.set(bx, by, band_c)
                    else:
                        c.set(bx, by, col)

    # --- Shelf 1 (y=9..13, oak shelf plank at y=14) ---
    # Left bay (x=4..14): Matching 4-volume Navy Kanji Encyclopedia set + bright hardcovers
    draw_book_run(13, [
        (4, 2, 4, nav[3], nav[2], yel[4], True),
        (6, 2, 4, nav[3], nav[2], yel[4], True),
        (8, 2, 4, nav[3], nav[1], yel[4], True),
        (10, 1, 5, red[4], red[3], crm[5], False),
        (11, 2, 4, grn[3], grn[2], yel[4], True),
        (13, 2, 3, org[4], org[3], None, False),
    ])
    # Right bay (x=16..26): Colorful literature & history spines
    draw_book_run(13, [
        (16, 2, 4, red[3], red[2], yel[4], True),
        (18, 2, 5, crm[5], crm[3], blu[3], False),
        (20, 2, 4, blu[4], blu[2], wht[5], True),
        (22, 1, 4, yel[4], org[3], None, False),
        (23, 2, 4, mid[4], mid[2], crm[5], True),
        (25, 2, 3, rft[3], rft[2], None, False),
    ])
    c.hline(3, 19, 14, ced[5]); c.hline(20, 27, 14, wood[5])

    # --- Shelf 2 (y=15..19, oak shelf plank at y=20) ---
    draw_book_run(19, [
        (4, 2, 4, tel[4], tel[2], wht[5], True),
        (6, 2, 5, rft[3], rft[1], yel[4], False),
        (8, 1, 4, crm[6], crm[4], red[3], False),
        (9, 2, 4, blu[4], blu[3], None, True),
        (11, 2, 5, org[4], fw[2], yel[5], True),
        (13, 2, 4, grn[4], grn[2], None, False),
    ])
    # Right bay w/ matching 3-volume Crimson World Atlas set + leaning volume
    draw_book_run(19, [
        (16, 2, 5, red[3], red[1], yel[4], True),
        (18, 2, 5, red[3], red[1], yel[4], True),
        (20, 2, 5, red[2], red[1], yel[3], True),
        (22, 2, 4, nav[4], nav[2], wht[5], False),
    ])
    # Slightly leaning yellow-ochre book at x=24..26
    c.set(24, 16, yel[5]); c.set(25, 16, org[3])
    c.set(24, 17, yel[4]); c.set(25, 17, org[3])
    c.set(25, 18, yel[4]); c.set(26, 18, org[2])
    c.set(25, 19, wht[6]); c.set(26, 19, org[2])
    c.hline(3, 19, 20, ced[5]); c.hline(20, 27, 20, wood[5])

    # --- Shelf 3 (y=21..25, lower oak deck at y=26) ---
    draw_book_run(25, [
        (4, 2, 5, nav[3], nav[1], crm[5], True),
        (6, 2, 4, mid[4], mid[2], None, True),
        (8, 2, 5, wood[6], wood[4], yel[4], False),
        (10, 2, 4, red[4], red[2], None, True),
        (12, 3, 5, blu[3], nav[2], yel[4], True),
    ])
    draw_book_run(25, [
        (16, 2, 4, org[4], org[2], wht[5], True),
        (18, 2, 5, tel[3], tel[1], yel[4], True),
        (20, 2, 4, crm[5], crm[3], red[3], False),
        (22, 2, 5, grn[3], grn[1], yel[4], True),
        (24, 3, 4, rft[2], rft[1], crm[4], True),
    ])
    c.hline(2, 19, 26, ced[5]); c.hline(20, 28, 26, wood[5])

    # --- Warm-Oak Plinth Base & Grounded Floor Shadow (y=27..31) ---
    c.hline(2, 18, 27, wood[4]); c.hline(19, 28, 27, wood[3])
    c.hline(2, 5, 28, wood[3])
    c.hline(6, 24, 28, dw[1])                      # recessed toe-kick shadow
    c.hline(25, 28, 28, wood[2])
    c.hline(1, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 24))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-sc-bookshelf.png")


# =============================================================================
# 2. jp-ogv2-in-sc-cleaning-locker.png (16x32, 1x2)
# Japanese classroom pale-oak/steel cleaning locker in 3/4 top-down: visible
# top surface holding a small bucket/cloth, narrow double vertical doors with
# louver slits & handles, grounded shadow.
# =============================================================================
def gen_sc_cleaning_locker() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced, crm = R["darkwood"], R["wood"], R["cedar"], R["cream"]
    kaw, stl, cw, wht, kuro = R["kawara"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    blu, gls, yel = R["blue"], R["glass"], R["yellow"]

    # --- Pale-Oak 3/4 Top Surface (x=1..13, y=3..8 -> 5px inner horizontal top) ---
    c.hline(2, 12, 3, dw[1])
    c.vline(1, 4, 28, dw[1])
    c.vline(13, 4, 28, kuro[0])

    for y in range(4, 8):
        for x in range(2, 13):
            if y == 4:
                col = crm[6] if x < 9 else ced[6]
            elif x == 2:
                col = crm[6]
            elif x == 12:
                col = ced[4]
            else:
                col = ced[6] if (x + y < 13) else ced[5]
            c.set(x, y, col)
    c.hline(2, 9, 7, crm[6])                       # sunlit pale-oak front lip
    c.hline(10, 12, 7, ced[6])
    c.hline(2, 12, 8, dw[2])                       # crisp top overhang crease

    # Top Prop 1: Small Sky-Blue Classroom Plastic Bucket (x=3..7, y=1..6)
    c.hline(4, 6, 1, stl[5])                       # arched wire bail handle
    c.set(4, 1, wht[6])
    c.set(3, 2, gls[6]); c.hline(4, 6, 2, blu[5]); c.set(7, 2, blu[4])  # bucket rim
    c.set(4, 2, blu[2]); c.set(5, 2, gls[5])       # dark water/interior hollow
    c.set(3, 3, blu[5]); c.set(4, 3, blu[4]); c.set(5, 3, blu[4]); c.set(6, 3, blu[3]); c.set(7, 3, blu[2])
    c.set(4, 4, blu[5]); c.set(5, 4, blu[4]); c.set(6, 4, blu[3])
    c.set(4, 5, blu[4]); c.set(5, 5, blu[3]); c.set(6, 5, blu[2])
    c.hline(4, 7, 6, wood[5])                      # bucket contact shadow on pale oak

    # Top Prop 2: Folded White/Yellow Zokin Cleaning Cloth Draped on Right (x=8..11, y=4..7)
    c.set(8, 4, wht[6]); c.set(9, 4, wht[6]); c.set(10, 4, crm[6])
    c.set(8, 5, yel[5]); c.set(9, 5, wht[6]); c.set(10, 5, cw[4]); c.set(11, 5, wood[5])
    c.set(9, 6, yel[5]); c.set(10, 6, yel[4])      # cloth corner draping slightly forward
    c.set(9, 7, yel[4])

    # --- Pale-Oak Side Frame Stiles (x=2, x=12, y=9..27) ---
    for y in range(9, 27):
        c.set(2, y, ced[6] if y < 18 else ced[5])
        c.set(12, y, ced[4] if y < 18 else wood[5])
    c.hline(2, 8, 27, ced[5])
    c.hline(9, 12, 27, wood[5])

    # --- Narrow Double Painted-Steel Locker Doors (x=3..6 & x=8..11, y=9..26) ---
    c.vline(7, 9, 26, kuro[1])                     # center vertical door seam
    for y in range(9, 27):
        for x in range(3, 7):
            if y == 9:
                col = cw[5]
            elif y == 26:
                col = kaw[3]
            elif x == 3:
                col = cw[5] if y < 18 else kaw[6]
            else:
                col = kaw[6] if y < 17 else kaw[5]
            c.set(x, y, col)
        for x in range(8, 12):
            if y == 9:
                col = kaw[6]
            elif y == 26:
                col = kaw[2]
            elif x == 11:
                col = kaw[3]
            else:
                col = kaw[5] if y < 17 else kaw[4]
            c.set(x, y, col)

    # Upper & Lower Louver Ventilation Slits on Both Doors (y=11, 13, 15 & y=23, 25)
    for vy in (11, 13, 15, 23, 25):
        c.hline(4, 5, vy, kuro[2])
        c.hline(4, 5, vy + 1, cw[5])
        c.hline(9, 10, vy, kuro[2])
        c.hline(9, 10, vy + 1, kaw[6])

    # Classroom cleaning-duty nameplate card on left door (x=4..5, y=17)
    c.set(4, 17, blu[4]); c.set(5, 17, wht[6])

    # Twin Recessed Chrome Vertical Door Handles Flanking Seam (x=6 & x=8, y=18..20)
    c.set(6, 18, wht[6]); c.set(6, 19, stl[5]); c.set(6, 20, kuro[2])
    c.set(8, 18, wht[6]); c.set(8, 19, stl[5]); c.set(8, 20, kuro[2])

    # --- Steel Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[2])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[3])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-sc-cleaning-locker.png")


# =============================================================================
# 3. jp-ogv2-in-sc-instrument-shelf.png (32x32, 2x2)
# School music-room wooden instrument storage rack in 3/4 top-down: visible
# warm-birch top surface, recessed cubbies displaying a brass trumpet, wooden
# xylophone/glockenspiel, tambourine, recorder cases & sheet-music binders.
# =============================================================================
def gen_sc_instrument_shelf() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    crm, wht, cw, stl = R["cream"], R["white"], R["coolwhite"], R["steel"]
    yel, org, red, blu, nav, pnk, mid, ink = (
        R["yellow"], R["orange"], R["red"], R["blue"],
        R["navy"], R["pink"], R["midori"], R["ink"],
    )

    # --- Visible Warm-Birch 3/4 Top Surface (x=1..29, y=2..8 -> 6px deep top) ---
    c.hline(2, 28, 2, dw[1])
    c.vline(1, 3, 28, dw[1])
    c.vline(29, 3, 28, dw[0])

    for y in range(3, 7):
        for x in range(2, 29):
            if y == 3:
                col = crm[6] if x < 19 else crm[5]
            elif x == 2:
                col = crm[6]
            elif x == 28:
                col = ced[4]
            elif y == 5 and 4 <= x <= 26:
                col = ced[5] if x < 18 else ced[4]  # warm birch plank joint
            else:
                col = crm[5] if (x + y < 22) else ced[6]
            c.set(x, y, col)

    # Sunlit warm-birch front bullnose lip (y=7) & overhang crease (y=8)
    c.hline(2, 20, 7, crm[6])
    c.hline(21, 28, 7, ced[6])
    c.hline(2, 28, 8, dw[2])

    # Top Prop 1 (Left x=5..8, y=1..6): Pyramid Wooden Metronome w/ Silver Pendulum
    c.set(6, 1, cha[4]); c.set(7, 1, cha[3])
    c.set(6, 2, cha[5]); c.set(7, 2, wht[6])       # angled silver pendulum tip
    c.set(5, 3, cha[5]); c.set(6, 3, crm[6]); c.set(7, 3, stl[5]); c.set(8, 3, cha[2])
    c.set(5, 4, cha[4]); c.set(6, 4, stl[6]); c.set(7, 4, crm[5]); c.set(8, 4, cha[2])
    c.hline(5, 8, 5, cha[3]); c.set(5, 5, cha[5])
    c.hline(6, 9, 6, ced[4])                       # metronome contact shadow

    # Top Prop 2 (Right x=19..25, y=3..6): Sheet-Music Score Booklet on Birch Top
    c.hline(19, 24, 3, wht[6])
    c.hline(19, 24, 4, crm[6])
    c.set(20, 4, ink[2]); c.set(22, 4, ink[2]); c.set(23, 4, ink[2])  # tiny staff notes
    c.hline(19, 24, 5, cw[4]); c.set(19, 5, blu[4])
    c.hline(20, 25, 6, ced[4])

    # --- Warm-Birch Uprights, Cubby Dividers & Recessed Interior (y=9..27) ---
    for y in range(9, 27):
        c.set(2, y, crm[5] if y < 18 else ced[6])
        c.set(3, y, ced[5] if y < 18 else ced[4])
        c.set(27, y, ced[4] if y < 18 else wood[5])
        c.set(28, y, wood[5] if y < 18 else wood[4])

    c.rect(4, 9, 26, 25, ink[0])                   # deep dark cubby interior

    # Cubby vertical dividers per tier:
    # Tier 1 (y=9..13): divider at x=16 (wide trumpet bay left x=4..15, xylophone bay right x=17..26)
    c.vline(16, 9, 13, ced[5])
    # Tier 2 (y=15..19): divider at x=12 (tambourine bay left x=4..11, recorder/melodica bay right x=13..26)
    c.vline(12, 15, 19, ced[5])
    # Tier 3 (y=21..25): divider at x=16 (sheet-music binders left x=4..15, percussion/cymbals right x=17..26)
    c.vline(16, 21, 25, ced[4])

    # --- Tier 1 Left (x=4..15, y=9..13): Gleaming Brass Trumpet on Stand ---
    c.hline(4, 15, 13, dw[2])                      # recessed birch shelf floor
    # Felt trumpet cradle pegs at x=7 & x=12 (y=12..13)
    c.set(7, 13, red[2]); c.set(12, 13, red[2])
    # Silver mouthpiece (x=5, y=11), brass leadpipe & 3 silver piston valves (x=8..10, y=10)
    c.set(5, 11, wht[6])
    c.hline(6, 12, 11, yel[5])                     # sunlit upper brass tube
    c.hline(7, 11, 12, org[4])                     # lower brass tuning slide loop
    c.set(8, 10, wht[6]); c.set(9, 10, cw[5]); c.set(10, 10, wht[6])  # 3 piston valve caps!
    # Flared gleaming brass trumpet bell at right (x=13..15, y=10..12)
    c.set(13, 10, yel[5]); c.set(14, 10, wht[6]); c.set(15, 10, yel[4])
    c.set(13, 11, yel[5]); c.set(14, 11, yel[5]); c.set(15, 11, org[3])
    c.set(13, 12, org[4]); c.set(14, 12, yel[4]); c.set(15, 12, org[2])

    # --- Tier 1 Right (x=17..26, y=9..13): Wooden Xylophone / Glockenspiel + Mallets ---
    c.hline(17, 26, 13, dw[2])
    # Tapered rosewood/mahogany xylophone rails (y=10 & y=13)
    c.hline(18, 25, 10, cha[4])
    c.hline(18, 24, 13, cha[3])
    # Graduated tone bars (alternating gleaming silver glockenspiel & rosewood bars)
    for idx, bx in enumerate(range(18, 26)):
        bar_h = 3 if idx < 5 else 2
        hi_bar = wht[6] if idx % 2 == 0 else cw[4]
        lo_bar = cw[5] if idx % 2 == 0 else stl[4]
        c.set(bx, 11, hi_bar)
        if bar_h == 3:
            c.set(bx, 12, lo_bar)
    # Pair of yellow ball-headed mallets resting at right (x=24..26, y=12..13)
    c.set(25, 12, yel[5]); c.set(26, 13, yel[4])

    # Birch Shelf 1 Plank (y=14)
    c.hline(3, 19, 14, crm[5]); c.hline(20, 27, 14, ced[5])

    # --- Tier 2 Left (x=4..11, y=15..19): Tambourine & Red/Blue Castanets ---
    c.hline(4, 11, 19, dw[2])
    # Round tambourine leaning upright (x=5..9, y=15..19)
    c.set(6, 15, wht[6]); c.set(7, 15, ced[5]); c.set(8, 15, stl[5])  # top rim + silver jingles
    c.set(5, 16, stl[5]); c.set(6, 16, crm[6]); c.set(7, 16, crm[6]); c.set(8, 16, crm[5]); c.set(9, 16, ced[4])
    c.set(5, 17, ced[5]); c.set(6, 17, crm[6]); c.set(7, 17, crm[5]); c.set(8, 17, crm[4]); c.set(9, 17, wht[6])
    c.set(5, 18, wht[6]); c.set(6, 18, crm[5]); c.set(7, 18, crm[4]); c.set(8, 18, ced[4]); c.set(9, 18, ced[3])
    c.hline(6, 8, 19, ced[4])
    # Classic Japanese elementary red & blue wooden castanet at x=10..11, y=18..19
    c.set(10, 18, red[4]); c.set(11, 18, red[3])
    c.set(10, 19, blu[4]); c.set(11, 19, blu[3])

    # --- Tier 2 Right (x=13..26, y=15..19): Recorder Sleeves & Melodica Hard Cases ---
    c.hline(13, 26, 19, dw[2])
    # 4 Upright Japanese cream/brown canvas soprano & alto recorder cases (x=14..18, y=16..19)
    for rx, rcol, capcol in (
        (14, crm[6], red[3]),
        (15, crm[5], cha[4]),
        (16, cha[5], crm[6]),
        (17, crm[5], nav[3]),
    ):
        c.set(rx, 16, capcol)                      # snapped case flap button
        c.vline(rx, 17, 19, rcol)
    # Stacked sky-blue & sakura-pink Japanese school melodica (pianica) cases (x=19..25, y=16..19)
    c.hline(19, 25, 16, pnk[5]); c.set(25, 16, pnk[3])
    c.hline(19, 25, 17, pnk[4]); c.set(22, 17, wht[6])  # carry handle clasp
    c.hline(19, 25, 18, blu[5]); c.set(25, 18, blu[3])
    c.hline(19, 25, 19, blu[4]); c.set(22, 19, wht[6])

    # Birch Shelf 2 Plank (y=20)
    c.hline(3, 19, 20, crm[5]); c.hline(20, 27, 20, ced[5])

    # --- Tier 3 Left (x=4..15, y=21..25): Sheet-Music Binders & Choral Score Folders ---
    binder_specs = [
        (4, 2, nav[3], nav[2]),
        (6, 2, nav[3], nav[1]),
        (8, 2, red[3], red[2]),
        (10, 2, mid[4], mid[2]),
        (12, 2, blu[4], blu[2]),
        (14, 2, cha[4], cha[2]),
    ]
    for bx, bw, hi_b, sh_b in binder_specs:
        c.set(bx, 21, wht[5]); c.set(bx + 1, 21, hi_b)
        for by in range(22, 26):
            c.set(bx, by, wht[6] if by == 23 else hi_b)  # crisp white spine label
            c.set(bx + 1, by, sh_b)

    # --- Tier 3 Right (x=17..26, y=21..25): Brass Cymbals & Silver Triangle ---
    c.hline(17, 26, 25, dw[2])
    # Gleaming stacked brass hand cymbals (x=18..22, y=23..25)
    c.set(20, 23, red[3])                          # crimson cymbal strap knot
    c.hline(18, 21, 24, yel[5]); c.set(22, 24, org[3]); c.set(19, 24, wht[6])
    c.hline(18, 22, 25, org[4]); c.set(22, 25, org[2])
    # Silver concert triangle hanging/resting at right (x=23..26, y=22..25)
    c.set(24, 22, wht[6])
    c.set(23, 23, wht[6]); c.set(25, 23, cw[4])
    c.hline(23, 25, 24, cw[5]); c.set(26, 24, stl[5])

    # Lower Birch Shelf Deck & Plinth (y=26..29)
    c.hline(2, 19, 26, crm[5]); c.hline(20, 28, 26, ced[5])
    c.hline(2, 18, 27, ced[5]); c.hline(19, 28, 27, wood[5])
    c.hline(2, 5, 28, ced[4])
    c.hline(6, 24, 28, dw[1])
    c.hline(25, 28, 28, wood[3])
    c.hline(1, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 24))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-sc-instrument-shelf.png")


# =============================================================================
# 4. jp-ogv2-in-sc-med-shelf.png (16x32, 1x2)
# School nurse's office white glass-front medicine cabinet in 3/4 top-down:
# visible cream/white top slab with tiny red-cross first-aid box, upper glass
# doors showing medicine bottles & gauze rolls, lower drawers & floor shadow.
# =============================================================================
def gen_sc_med_shelf() -> Path:
    c = Canvas(16, 32)
    wht, cw, crm, kaw, stl = R["white"], R["coolwhite"], R["cream"], R["kawara"], R["steel"]
    gls, tel, blu, grn = R["glass"], R["teal"], R["blue"], R["green"]
    org, fw, red, pnk = R["orange"], R["floorwood"], R["red"], R["pink"]

    # --- Visible Cream/White 3/4 Top Slab (x=1..13, y=3..8 -> 5px horizontal roof) ---
    c.hline(2, 12, 3, cw[0])
    c.vline(1, 4, 28, kaw[1])
    c.vline(13, 4, 28, kaw[0])

    for y in range(4, 7):
        c.set(2, y, wht[6])                        # sunlit left bevel
        c.set(12, y, crm[3])                       # shaded right bevel
        for x in range(3, 12):
            if y == 4:
                col = crm[5] if x < 8 else cw[3]
            else:
                col = crm[4] if x < 7 else cw[3]   # shaded cream-white top so white kit pops!
            c.set(x, y, col)

    c.hline(2, 9, 7, wht[6])                       # crisp sunlit front cornice lip
    c.hline(10, 12, 7, crm[6])
    c.hline(2, 12, 8, cw[1])                       # cornice overhang shadow

    # --- Tiny Red-Cross First-Aid Box on Top Slab (x=5..10, y=1..5) ---
    c.hline(7, 8, 1, stl[3])                       # carry handle arch
    c.rect(5, 2, 10, 5, wht[6])                    # crisp white kit body
    c.hline(5, 10, 2, crm[6])                      # top kit lid bevel
    c.vline(5, 2, 5, cw[3])
    c.vline(10, 2, 5, cw[2])
    # Unmistakable 5-pixel crimson Red Cross (+) centered at (7, 3) surrounded by white
    c.set(7, 2, red[3])
    c.set(6, 3, red[3]); c.set(7, 3, red[4]); c.set(8, 3, red[3])
    c.set(7, 4, red[3])
    c.hline(6, 11, 6, cw[2])                       # roof contact shadow

    # --- Upper Double Glass Doors (x=2..12, y=9..19) ---
    for y in range(9, 28):
        c.set(2, y, wht[6] if y < 20 else crm[6])  # cream-white left cabinet stile
        c.set(12, y, cw[3] if y < 20 else cw[2])   # shaded right cabinet stile

    c.rect(3, 9, 6, 19, gls[2])                    # left recessed glass bay
    c.rect(8, 9, 11, 19, gls[1])                   # right recessed glass bay
    c.vline(7, 9, 19, cw[4])                       # center white double-door mullion
    c.set(7, 9, wht[6]); c.set(7, 19, crm[5])

    # Shelf 1 (y=10..13, glass shelf at y=14): Disinfectant & Antiseptic Medicine Bottles
    c.hline(3, 6, 14, gls[5])
    c.hline(8, 11, 14, gls[4])
    # Amber iodine bottle (x=3..4, y=10..13)
    c.set(3, 10, wht[6])
    c.set(3, 11, org[5]); c.set(4, 11, fw[3])
    c.set(3, 12, wht[6]); c.set(4, 12, org[3])     # white label on amber bottle
    c.set(3, 13, org[4]); c.set(4, 13, fw[2])
    # Ruby Mercurochrome bottle (x=5..6, y=11..13)
    c.set(5, 11, wht[6])
    c.set(5, 12, red[4]); c.set(6, 12, red[2])
    c.set(5, 13, red[3]); c.set(6, 13, red[1])
    # Emerald & cobalt medicine bottles in right pane (x=8..11, y=10..13)
    c.set(8, 10, wht[6])
    c.set(8, 11, grn[4]); c.set(9, 11, grn[2])
    c.set(8, 12, crm[6]); c.set(9, 12, grn[3])
    c.set(8, 13, grn[3]); c.set(9, 13, grn[1])
    c.set(10, 11, cw[5])
    c.set(10, 12, blu[4]); c.set(11, 12, blu[2])
    c.set(10, 13, blu[3]); c.set(11, 13, blu[1])

    # Shelf 2 (y=15..18): Sterile White Gauze Rolls + Cotton/Bandage Tin
    # Neat cylindrical gauze rolls (x=3..6, y=16..18)
    c.set(3, 16, wht[6]); c.set(4, 16, cw[5])
    c.set(3, 17, tel[4]); c.set(4, 17, tel[3])     # sterile aqua paper band
    c.set(3, 18, wht[6]); c.set(4, 18, cw[4])
    c.set(5, 16, crm[6]); c.set(6, 16, cw[4])
    c.set(5, 17, pnk[4]); c.set(6, 17, pnk[3])     # pink bandage wrapper band
    c.set(5, 18, wht[6]); c.set(6, 18, cw[3])
    # Stainless cotton canister & ointment box on right (x=8..11, y=15..18)
    c.set(8, 15, wht[6]); c.set(9, 15, cw[4])
    c.set(8, 16, cw[5]);  c.set(9, 16, stl[4])
    c.set(8, 17, wht[6]); c.set(9, 17, red[3])
    c.set(8, 18, cw[4]);  c.set(9, 18, stl[3])
    c.set(10, 16, crm[6]); c.set(11, 16, crm[4])
    c.set(10, 17, tel[4]); c.set(11, 17, tel[2])
    c.set(10, 18, wht[6]); c.set(11, 18, cw[3])

    # Specular glass reflection streaks + chrome door knobs at y=15
    c.set(3, 9, gls[6]); c.set(4, 9, gls[6]); c.set(3, 11, gls[6])
    c.set(8, 9, gls[5])
    c.set(6, 15, stl[5]); c.set(8, 15, stl[5])

    # --- Cream-White Waist Ledge & Lower Twin Medical Drawers (y=20..27) ---
    c.hline(2, 9, 20, wht[6]); c.hline(10, 12, 20, crm[5])
    for idx, y0 in enumerate((21, 24)):
        c.hline(3, 11, y0, cw[1])
        c.hline(3, 8, y0 + 1, wht[6] if idx == 0 else crm[6])
        c.hline(9, 11, y0 + 1, cw[5] if idx == 0 else cw[4])
        c.hline(3, 8, y0 + 2, cw[4])
        c.hline(9, 11, y0 + 2, cw[3])
        c.set(4, y0 + 1, tel[4] if idx == 0 else red[3])  # drawer label tag
        c.set(6, y0 + 1, stl[4]); c.set(7, y0 + 1, wht[6]); c.set(8, y0 + 1, cw[3])
        c.hline(6, 8, y0 + 2, cw[1])
    c.hline(2, 12, 27, cw[3])

    # --- Clinical Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(4, 10, 28, kaw[1])
    c.set(2, 28, cw[4]); c.set(3, 28, cw[3])
    c.set(11, 28, cw[2]); c.set(12, 28, cw[1])
    c.hline(1, 13, 29, kaw[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-sc-med-shelf.png")


# =============================================================================
# 5. jp-ogv2-in-sc-shoe-locker.png (32x32, 2x2)
# Iconic Japanese school entrance wooden shoe-cubby rack (getabako) in 3/4
# top-down: wide sunlit pale-oak top ledge (with potted plant & visitor-slipper
# tray), neat 4x3 grid of recessed cubbies containing tiny white/navy uwabaki
# indoor shoes & nameplates, grounded shadow.
# =============================================================================
def gen_sc_shoe_locker() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, crm = R["darkwood"], R["wood"], R["cedar"], R["cream"]
    wht, cw, nav, blu, red, grn = R["white"], R["coolwhite"], R["navy"], R["blue"], R["red"], R["green"]
    fol, mid, tel, brk, ink = R["foliage"], R["midori"], R["teal"], R["brick"], R["ink"]

    # --- Wide Sunlit Pale-Oak 3/4 Top Ledge (x=1..29, y=3..9 -> 5px inner plane) ---
    c.hline(2, 28, 3, dw[1])
    c.vline(1, 4, 28, dw[1])
    c.vline(29, 4, 28, dw[0])

    for y in range(4, 8):
        for x in range(2, 29):
            if y == 4:
                col = crm[6] if x < 19 else ced[6]
            elif x == 2:
                col = crm[6]
            elif x == 28:
                col = wood[5]
            elif y == 6 and 4 <= x <= 26:
                col = ced[5] if x < 18 else wood[6]
            else:
                col = ced[6] if (x + y < 23) else ced[5]
            c.set(x, y, col)

    c.hline(2, 20, 8, crm[6])                      # sunlit pale-oak front bullnose
    c.hline(21, 28, 8, ced[6])
    c.hline(2, 28, 9, dw[1])                       # overhang shadow crease

    # Top Prop 1 (Left x=4..9, y=1..7): Potted Green Genkan Foliage Plant
    c.set(6, 1, fol[5]); c.set(7, 1, fol[4])
    c.set(5, 2, fol[5]); c.set(6, 2, fol[6]); c.set(7, 2, fol[4]); c.set(8, 2, fol[3])
    c.set(4, 3, fol[4]); c.set(5, 3, fol[5]); c.set(6, 3, fol[3]); c.set(7, 3, fol[5]); c.set(8, 3, fol[2])
    # Warm terracotta pot (x=5..8, y=4..6)
    c.hline(5, 8, 4, brk[5]); c.set(8, 4, brk[3])
    c.set(5, 5, brk[5]); c.set(6, 5, brk[4]); c.set(7, 5, brk[3]); c.set(8, 5, brk[2])
    c.set(5, 6, brk[4]); c.set(6, 6, brk[3]); c.set(7, 6, brk[2])
    c.hline(5, 9, 7, wood[5])                      # pot contact shadow

    # Top Prop 2 (Right x=18..26, y=4..7): Wooden Visitor-Slipper Tray w/ 2 Green Pairs
    c.rect(18, 4, 26, 6, wood[3])
    c.hline(18, 25, 4, wood[5]); c.vline(18, 4, 6, ced[5])
    # Two pairs of classic green vinyl Japanese guest slippers inside tray
    c.set(19, 5, mid[5]); c.set(20, 5, tel[4])
    c.set(21, 5, mid[5]); c.set(22, 5, tel[3])
    c.set(23, 5, mid[5]); c.set(24, 5, tel[4])
    c.set(25, 5, mid[4])
    c.hline(19, 26, 7, wood[5])                    # tray contact shadow

    # --- 4x3 Grid of Recessed Getabako Cubbies (y=10..27) ---
    # Columns: Col0 x=3..7 (5px), Col1 x=9..14 (6px), Col2 x=16..21 (6px), Col3 x=23..27 (5px)
    # Dividers at x=8, 15, 22; outer stiles at x=2 & x=28
    for y in range(10, 27):
        c.set(2, y, ced[6] if y < 19 else ced[5])
        c.set(28, y, wood[5] if y < 19 else wood[4])

    c.rect(3, 10, 27, 26, ink[0])                  # deep dark cubby holes

    for dx in (8, 15, 22):
        for y in range(10, 27):
            c.set(dx, y, ced[5] if y < 19 else wood[5])

    # Horizontal shelves at y=15, y=21, y=27
    for sy in (15, 21, 27):
        c.hline(2, 19, sy, ced[6] if sy < 27 else ced[5])
        c.hline(20, 28, sy, ced[5] if sy < 27 else wood[5])

    cubby_cols = [(3, 7), (9, 14), (16, 21), (23, 27)]
    cubby_rows = [10, 16, 22]                      # each 5px tall (y0..y0+4), shelf at y0+5

    # Shoe occupancy matrix (r, col):
    # 'uwabaki_navy', 'uwabaki_red', 'uwabaki_grn', 'loafer', or 'empty'
    grid_shoes = [
        ["uwabaki_navy", "uwabaki_red",  "empty",        "uwabaki_navy"],
        ["uwabaki_grn",  "uwabaki_navy", "loafer",       "uwabaki_red"],
        ["loafer",       "empty",        "uwabaki_navy", "uwabaki_grn"],
    ]

    for r_idx, y0 in enumerate(cubby_rows):
        y_shelf = y0 + 5
        for c_idx, (x0, x1) in enumerate(cubby_cols):
            # Recessed cubby floor plank at y0+4 & back bevel at y0+3
            c.hline(x0, x1, y0 + 3, dw[1])
            c.hline(x0, x1, y0 + 4, wood[3])

            # Crisp white acrylic student nameplate on shelf edge below cubby!
            np_x = x0 + 1
            c.set(np_x, y_shelf, wht[6])
            c.set(np_x + 1, y_shelf, cw[4])

            kind = grid_shoes[r_idx][c_idx]
            if kind == "empty":
                continue

            # Left shoe at sx0, right shoe at sx1 inside cubby (y0+2..y0+4)
            sx0 = x0 + 1
            sx1 = x0 + 3
            if kind.startswith("uwabaki"):
                tip_col = (
                    nav[3] if kind == "uwabaki_navy"
                    else (red[4] if kind == "uwabaki_red" else grn[4])
                )
                # Pair of white canvas uwabaki w/ dark ankle opening & colored rubber toe band
                c.set(sx0, y0 + 2, cw[3]);     c.set(sx1, y0 + 2, cw[3])
                c.set(sx0, y0 + 3, wht[6]);    c.set(sx1, y0 + 3, wht[6])
                c.set(sx0, y0 + 4, tip_col);   c.set(sx1, y0 + 4, tip_col)
                if x1 - x0 >= 5:
                    c.set(sx0 + 1, y0 + 3, cw[4])
                    c.set(sx1 + 1, y0 + 3, cw[3])
            elif kind == "loafer":
                # Dark navy/brown Japanese outdoor school loafers
                c.set(sx0, y0 + 2, dw[2]);     c.set(sx1, y0 + 2, dw[2])
                c.set(sx0, y0 + 3, nav[2]);    c.set(sx1, y0 + 3, nav[1])
                c.set(sx0, y0 + 4, nav[3]);    c.set(sx1, y0 + 4, nav[2])

    # --- Wooden Kickplate Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 5, 28, wood[4])
    c.hline(6, 24, 28, dw[1])
    c.hline(25, 28, 28, wood[3])
    c.hline(1, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 24))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-sc-shoe-locker.png")


# =============================================================================
# 6. jp-ogv2-in-sc-specimen-case.png (16x32, 1x2)
# Science-room tall wooden glass-front specimen cabinet in 3/4 top-down:
# visible beveled dark-oak cornice top, clear glass doors displaying preserved
# biology jars, ammonite fossil & mineral samples on 3 recessed shelves,
# lower wood drawer & shadow.
# =============================================================================
def gen_sc_specimen_case() -> Path:
    c = Canvas(16, 32)
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    gls, tel, blu, grn, mid = R["glass"], R["teal"], R["blue"], R["green"], R["midori"]
    crm, straw, soil, yel, org, pnk, red = (
        R["cream"], R["straw"], R["soil"], R["yellow"], R["orange"], R["pink"], R["red"],
    )
    wht, cw, stl, ink = R["white"], R["coolwhite"], R["steel"], R["ink"]

    # --- Beveled Dark-Oak Cornice Top in 3/4 View (x=1..13, y=2..7 -> 5px top) ---
    c.hline(2, 12, 2, dw[0])
    c.vline(1, 3, 28, dw[0])
    c.vline(13, 3, 28, dw[0])

    for y in range(3, 6):
        for x in range(2, 13):
            if y == 3:
                col = cha[5] if x < 9 else cha[4]  # sunlit rear cornice bevel
            elif x == 2:
                col = cha[5]
            elif x == 12:
                col = dw[3]
            elif y == 4 and 4 <= x <= 10:
                col = dw[2]                        # recessed dark-oak coffer panel
            else:
                col = cha[4] if x < 9 else cha[3]
            c.set(x, y, col)

    # Small pinned insect/label box resting on cornice top (x=5..9, y=2..4)
    c.hline(5, 9, 2, cha[4])
    c.set(5, 3, cha[5]); c.set(6, 3, crm[6]); c.set(7, 3, yel[4]); c.set(8, 3, crm[5]); c.set(9, 3, dw[3])
    c.hline(6, 9, 4, dw[1])

    # Overhanging dark-oak cornice lip (y=6) & cornice shadow (y=7)
    c.hline(2, 9, 6, cha[5]); c.hline(10, 12, 6, cha[4])
    c.set(2, 6, yel[4]); c.set(12, 6, yel[3])      # antique brass corner clasps
    c.hline(2, 12, 7, dw[0])

    # --- Dark-Oak Side Stiles, Center Mullion & Glass Interior (y=8..22) ---
    for y in range(8, 28):
        c.set(2, y, cha[4] if y < 22 else cha[3])
        c.set(12, y, dw[3] if y < 22 else dw[2])

    c.rect(3, 8, 6, 21, gls[1])                    # left clear glass showcase bay
    c.rect(8, 8, 11, 21, gls[0])                   # right clear glass showcase bay
    c.vline(7, 8, 21, cha[3])                      # center dark-oak door mullion
    c.set(7, 8, cha[5])

    # --- Shelf 1 (y=8..11, dark-oak shelf at y=12): Preserved Biology Formalin Jars ---
    c.hline(3, 6, 12, wood[4]); c.hline(8, 11, 12, wood[3])
    # Left jar (x=4..5, y=8..11): Cyan-teal formalin jar w/ pale green frog/plant specimen
    c.set(4, 8, stl[5]); c.set(5, 8, stl[3])       # metal jar lid
    c.set(4, 9, gls[6]); c.set(5, 9, tel[3])
    c.set(4, 10, tel[4]); c.set(5, 10, grn[4])     # specimen suspended inside!
    c.set(4, 11, tel[3]); c.set(5, 11, tel[2])
    # Right jar (x=9..10, y=8..11): Amber formalin jar w/ preserved specimen
    c.set(9, 8, wht[6]); c.set(10, 8, cw[3])
    c.set(9, 9, yel[5]); c.set(10, 9, org[3])
    c.set(9, 10, crm[5]); c.set(10, 10, org[4])
    c.set(9, 11, org[3]); c.set(10, 11, cha[2])

    # --- Shelf 2 (y=13..16, shelf at y=17): Ammonite Spiral Fossil & Specimen Jar ---
    c.hline(3, 6, 17, wood[4]); c.hline(8, 11, 17, wood[3])
    # Left pane (x=3..6, y=13..16): Coiled Ammonite Fossil!
    c.set(4, 13, crm[6]); c.set(5, 13, straw[4])
    c.set(3, 14, crm[6]); c.set(4, 14, soil[1]); c.set(5, 14, crm[5]); c.set(6, 14, straw[3])
    c.set(3, 15, straw[4]); c.set(4, 15, straw[4]); c.set(5, 15, soil[2]); c.set(6, 15, straw[2])
    c.set(4, 16, straw[3]); c.set(5, 16, soil[3])
    # Right pane (x=8..11, y=13..16): Tall emerald biology specimen tube + small vial
    c.set(8, 13, cha[5]); c.set(9, 13, cha[3])     # cork stopper
    c.set(8, 14, mid[5]); c.set(9, 14, mid[3])
    c.set(8, 15, crm[5]); c.set(9, 15, mid[4])
    c.set(8, 16, mid[3]); c.set(9, 16, mid[2])
    c.set(10, 15, wht[6]); c.set(11, 15, gls[4])
    c.set(10, 16, org[4]); c.set(11, 16, org[2])

    # --- Shelf 3 (y=18..21, waist molding at y=22): Mineral & Crystal Samples ---
    # Left pane (x=3..6, y=19..21): Rose-quartz/ruby crystal cluster + golden pyrite
    c.set(4, 19, pnk[5])
    c.set(3, 20, wht[6]); c.set(4, 20, red[4]); c.set(5, 20, yel[5]); c.set(6, 20, org[3])
    c.set(3, 21, pnk[4]); c.set(4, 21, red[2]); c.set(5, 21, yel[4]); c.set(6, 21, wht[6])
    # Right pane (x=8..11, y=19..21): Azurite blue crystal + pale quartz + white tag
    c.set(9, 19, gls[6])
    c.set(8, 20, blu[5]); c.set(9, 20, blu[4]); c.set(10, 20, cw[5])
    c.set(8, 21, blu[3]); c.set(9, 21, wht[6]); c.set(10, 21, cw[4]); c.set(11, 21, stl[3])

    # Crisp diagonal glass door reflections + brass door latches at y=15
    c.set(3, 8, wht[6]); c.set(4, 8, gls[6]); c.set(3, 9, gls[6])
    c.set(11, 18, gls[5]); c.set(10, 19, gls[5])
    c.set(6, 15, yel[5]); c.set(8, 15, yel[4])

    # --- Waist Ledge & Lower Dark-Oak Specimen Drawer (y=22..29) ---
    c.hline(2, 9, 22, cha[5]); c.hline(10, 12, 22, cha[4])
    c.hline(3, 11, 23, dw[1])                      # drawer seam
    c.hline(3, 8, 24, cha[4]); c.hline(9, 11, 24, cha[3])
    c.hline(3, 8, 25, cha[3]); c.hline(9, 11, 25, dw[3])
    c.hline(3, 11, 26, dw[2])
    # Brass card-frame pull handle in center of drawer (x=6..8, y=24..25)
    c.set(6, 24, yel[5]); c.set(7, 24, wht[6]); c.set(8, 24, yel[4])
    c.hline(6, 8, 25, dw[1])

    # Stepped plinth & bracket feet (y=27..29)
    c.hline(2, 8, 27, cha[4]); c.hline(9, 12, 27, dw[3])
    c.hline(2, 4, 28, dw[2])
    c.hline(5, 9, 28, ink[0])                      # kickspace arch
    c.hline(10, 12, 28, dw[1])
    c.hline(1, 4, 29, dw[0]); c.hline(5, 9, 29, ink[0]); c.hline(10, 13, 29, dw[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(21, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-sc-specimen-case.png")


# =============================================================================
# 7. jp-ogv2-in-sc-fume-hood.png (16x32, 1x2)
# Science chemistry lab fume-hood exhaust cabinet in 3/4 top-down: visible grey
# steel roof plane with round exhaust duct collar rising slightly, recessed
# glass sash window showing glass Erlenmeyer flasks with amber/cyan liquid &
# Bunsen burner inside, lower steel chemical cabinet & shadow.
# =============================================================================
def gen_sc_fume_hood() -> Path:
    c = Canvas(16, 32)
    ibu, stl, cw, wht, kuro = R["ibushi"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    gls, tel, blu, grn = R["glass"], R["teal"], R["blue"], R["green"]
    yel, org, red = R["yellow"], R["orange"], R["red"]

    # --- Grey Steel 3/4 Roof Plane (x=1..13, y=3..8 -> 5px deep roof) ---
    c.hline(2, 12, 3, stl[1])
    c.vline(1, 4, 28, stl[1])
    c.vline(13, 4, 28, kuro[0])

    for y in range(4, 7):
        for x in range(2, 13):
            if y == 4:
                col = cw[5] if x < 8 else ibu[6]
            elif x == 2:
                col = cw[5]
            elif x == 12:
                col = ibu[3]
            else:
                col = ibu[6] if (x + y < 13) else ibu[5]
            c.set(x, y, col)

    # Front header fascia w/ airflow monitor LEDs (y=7..8)
    c.hline(2, 9, 7, cw[5]); c.hline(10, 12, 7, ibu[5])
    c.hline(2, 12, 8, stl[2])
    c.set(3, 8, grn[5])                            # green safe-airflow LED
    c.set(4, 8, gls[6]); c.set(5, 8, tel[4])       # digital airflow readout
    c.set(10, 8, org[4])                           # fan power switch

    # --- Round Galvanized Steel Exhaust Duct Collar Rising on Roof (x=5..9, y=1..5) ---
    c.hline(6, 8, 1, stl[2])                       # rear rim of round duct collar
    c.set(5, 2, cw[5]); c.set(6, 2, kuro[1]); c.set(7, 2, kuro[1]); c.set(8, 2, stl[1]); c.set(9, 2, stl[4])
    c.set(5, 3, wht[6]); c.set(6, 3, cw[5]);  c.set(7, 3, stl[5]);  c.set(8, 3, stl[4]); c.set(9, 3, stl[2])
    c.set(5, 4, cw[4]);  c.set(6, 4, stl[5]); c.set(7, 4, stl[4]);  c.set(8, 4, stl[3]); c.set(9, 4, stl[2])
    c.hline(5, 9, 5, stl[3]); c.set(5, 5, cw[4])   # bolted circular duct flange
    c.hline(6, 10, 6, ibu[3])                      # collar shadow on steel roof

    # --- Steel Airfoil Pillars & Recessed Glass Sash Chamber (y=9..20) ---
    for y in range(9, 28):
        c.set(2, y, cw[5] if y < 20 else ibu[5])
        c.set(12, y, ibu[4] if y < 20 else ibu[3])

    # Upper lowered safety-glass sash window (x=3..11, y=9..13)
    for y in range(9, 13):
        for x in range(3, 12):
            c.set(x, y, gls[3] if x < 8 else gls[2])
    # Specular diagonal reflection streaks across glass sash
    c.set(3, 10, wht[6]); c.set(4, 9, wht[6]); c.set(5, 9, gls[6])
    c.set(4, 11, gls[6]); c.set(9, 10, gls[5])
    # Horizontal stainless sash handle bar at y=13
    c.hline(3, 11, 13, cw[5])
    c.hline(5, 9, 13, wht[6])
    c.set(11, 13, stl[4])

    # Lower open fume-hood reaction chamber (x=3..11, y=14..19)
    c.rect(3, 14, 11, 18, kuro[1])                 # dark slate exhaust baffle interior
    c.hline(3, 11, 15, kuro[2])                    # rear exhaust slot baffle line
    c.hline(3, 11, 19, kuro[2])                    # dark epoxy lab worktop surface

    # Lab Apparatus 1 (Left x=3..5, y=15..18): Erlenmeyer Flask w/ Vivid Cyan Reagent
    c.set(4, 15, wht[6])                           # glass flask rim & neck
    c.set(4, 16, gls[6])
    c.set(3, 17, gls[6]); c.set(4, 17, tel[5]); c.set(5, 17, tel[4])
    c.set(3, 18, tel[5]); c.set(4, 18, tel[4]); c.set(5, 18, tel[3])

    # Lab Apparatus 2 (Center x=6..8, y=14..18): Bunsen Burner w/ Blue Gas Flame
    c.set(7, 14, wht[6])                           # hot inner flame cone tip
    c.set(7, 15, gls[6]); c.set(6, 15, blu[4])     # blue Bunsen flame!
    c.set(7, 16, yel[4])                           # brass burner barrel
    c.set(7, 17, stl[5])
    c.hline(6, 8, 18, stl[4]); c.set(6, 18, cw[4]) # heavy cast-metal burner foot

    # Lab Apparatus 3 (Right x=9..11, y=15..18): Erlenmeyer Flask w/ Glowing Amber Liquid
    c.set(10, 15, cw[5])                           # glass flask neck
    c.set(10, 16, gls[5])
    c.set(9, 17, yel[5]); c.set(10, 17, org[4]); c.set(11, 17, org[3])
    c.set(9, 18, org[4]); c.set(10, 18, org[4]); c.set(11, 18, org[2])

    # Aerodynamic stainless front spill-lip airfoil (y=20)
    c.hline(2, 9, 20, wht[6]); c.hline(10, 12, 20, cw[4])

    # --- Lower Steel Chemical Storage Cabinet (y=21..29) ---
    c.hline(3, 11, 21, kuro[1])
    c.vline(7, 22, 27, kuro[1])                    # center cabinet door seam
    for y in range(22, 28):
        for x in range(3, 7):
            c.set(x, y, ibu[5] if x < 5 else ibu[4])
        for x in range(8, 12):
            c.set(x, y, ibu[4] if x < 10 else ibu[3])

    # Yellow/red chemical hazard diamond sticker on left door (x=4..5, y=23..24)
    c.set(4, 23, yel[5]); c.set(5, 23, org[4])
    c.set(4, 24, red[4]); c.set(5, 24, yel[4])

    # Vertical chrome cabinet handles (x=6 & x=8, y=23..24) + bottom vents (y=26)
    c.set(6, 23, wht[6]); c.set(6, 24, stl[4])
    c.set(8, 23, wht[6]); c.set(8, 24, stl[4])
    c.hline(4, 5, 26, kuro[2]); c.hline(9, 10, 26, kuro[2])

    # Recessed steel plinth & grounded shadow (y=28..31)
    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[3]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-sc-fume-hood.png")


# =============================================================================
# 8. jp-ogv2-in-as-bookshelf-dusty.png (32x32, 2x2)
# Abandoned-school dusty weathered library bookshelf in 3/4 top-down: dusty
# faded-grey/umber top ledge with cobweb strands, warped shelves with tilted/
# missing faded books & scattered papers, grounded shadow.
# =============================================================================
def gen_as_bookshelf_dusty() -> Path:
    c = Canvas(32, 32)
    dw, soil, stn, con, flg = R["darkwood"], R["soil"], R["stone"], R["concrete"], R["flagstone"]
    kaw, ibu, aka, mid, cha = R["kawara"], R["ibushi"], R["aka"], R["midori"], R["cha"]
    crm, straw, wht, ink = R["cream"], R["straw"], R["white"], R["ink"]

    # --- Dusty Faded-Grey / Umber 3/4 Top Ledge (x=1..29, y=2..8 -> 6px deep top) ---
    c.hline(2, 28, 2, dw[1])
    c.vline(1, 3, 28, dw[1])
    c.vline(29, 3, 28, dw[0])

    for y in range(3, 7):
        for x in range(2, 29):
            if y == 3:
                col = stn[5] if x < 18 else stn[4]  # powdery grey dust blanket on rear ledge
            elif (x, y) in ((8, 4), (9, 4), (21, 5), (22, 5), (23, 5)):
                col = soil[2]                       # exposed dark-umber patches under dust
            elif y == 5 and 10 <= x <= 16:
                col = dw[2]                         # weathered crack in top plank
            elif x == 2:
                col = stn[5]
            elif x == 28:
                col = soil[2]
            else:
                col = stn[4] if (x + y < 22) else soil[3]
            c.set(x, y, col)

    # Weathered chipped front cornice lip (y=7) w/ missing splinter notch at x=19..20
    c.hline(2, 18, 7, stn[5])
    c.set(19, 7, dw[1]); c.set(20, 7, soil[2])     # chipped cornice notch!
    c.hline(21, 28, 7, soil[4])
    c.hline(2, 28, 8, dw[0])

    # Top Prop 1: Fallen dusty volume lying askew on top left (x=5..10, y=3..5)
    c.hline(5, 9, 3, kaw[4]); c.set(10, 3, kaw[3])
    c.set(5, 4, kaw[3]); c.hline(6, 10, 4, crm[3])
    c.hline(6, 10, 5, soil[2])

    # Top Prop 2: Loose yellowed sheet draping over front cornice lip (x=13..16, y=5..8)
    c.hline(13, 15, 5, crm[4])
    c.hline(13, 16, 6, crm[5])
    c.hline(14, 16, 7, straw[4])
    c.set(14, 8, crm[3]); c.set(15, 8, straw[3])   # paper corner hanging down over edge!

    # --- Weathered Umber Uprights & Cracked Divider (y=9..27) ---
    for y in range(9, 27):
        c.set(2, y, soil[4] if y < 17 else soil[3])
        c.set(3, y, soil[3] if y < 17 else soil[2])
        c.set(15, y, soil[3] if y != 17 else dw[0])  # cracked center divider
        c.set(27, y, soil[2] if y < 17 else dw[3])
        c.set(28, y, dw[3] if y < 17 else dw[2])

    c.rect(4, 9, 14, 25, ink[0])
    c.rect(16, 9, 26, 25, ink[0])
    # Subtle vertical plank seams visible inside dark empty backing
    for vx in (7, 11, 20, 24):
        c.vline(vx, 9, 25, dw[0])

    # --- Lacy Cobweb Strands in Top-Right Cornice & Empty Shelf Corners ---
    cobweb_px = [
        # Top-right cornice cobweb (x=24..28, y=3..11)
        (25, 3, wht[4]), (26, 4, con[5]), (27, 5, wht[4]), (28, 6, con[4]),
        (24, 9, con[5]), (25, 9, wht[4]), (26, 9, con[5]),
        (25, 10, con[4]), (26, 10, wht[4]), (26, 11, con[4]),
        # Upper-left shelf corner cobweb (x=11..14, y=9..12)
        (12, 9, con[5]), (13, 9, wht[4]), (14, 9, con[4]),
        (13, 10, con[5]), (14, 10, wht[4]), (14, 11, con[4]),
        # Middle-right empty corner cobweb (x=22..26, y=15..18)
        (23, 15, con[4]), (24, 15, con[5]), (25, 15, wht[4]), (26, 15, con[5]),
        (24, 16, con[4]), (25, 16, con[5]), (26, 16, wht[4]),
        (25, 17, con[4]), (26, 17, con[5]), (26, 18, con[4]),
    ]
    for wx, wy, wcol in cobweb_px:
        c.set(wx, wy, wcol)

    # --- Shelf 1 (y=9..13, warped shelf plank at y=14..15) ---
    # Left bay: 2 upright faded books + 1 diagonally slumping volume + empty cobwebbed gap
    c.vline(4, 10, 13, kaw[4]); c.vline(5, 10, 13, kaw[2]); c.set(4, 10, crm[3])
    c.vline(6, 9, 13, soil[4]); c.vline(7, 9, 13, soil[2]); c.set(6, 12, crm[4])
    # Tilted faded burgundy book leaning right (x=8..11, y=10..13)
    c.set(8, 10, aka[4]); c.set(9, 10, aka[2])
    c.set(8, 11, aka[3]); c.set(9, 11, aka[2])
    c.set(9, 12, aka[3]); c.set(10, 12, aka[1])
    c.set(9, 13, crm[3]); c.set(10, 13, aka[1])

    # Right bay: Warped shelf plank sagging 1px downward at x=19..23 (y=15)!
    c.hline(3, 14, 14, soil[4])
    c.hline(16, 18, 14, soil[3])
    c.hline(19, 23, 15, soil[3])                   # sagging warped shelf belly!
    c.hline(24, 27, 14, soil[2])
    # Faded books sitting in the sag (x=17..22)
    c.vline(17, 10, 13, flg[3]); c.vline(18, 10, 13, flg[2])
    c.vline(19, 11, 14, mid[3]); c.vline(20, 11, 14, mid[1]); c.set(19, 11, crm[3])
    c.set(21, 12, cha[3]); c.set(22, 12, cha[2])
    c.set(21, 13, cha[3]); c.set(22, 13, cha[1])
    c.set(22, 14, cha[2]); c.set(23, 14, dw[2])

    # --- Shelf 2 (y=15..19, dusty shelf plank at y=20) ---
    # Left bay: Flat fallen book stack (x=4..8, y=18..19) + lone upright grey ledger (x=12..13)
    c.hline(4, 7, 18, kaw[3]); c.set(8, 18, crm[3])
    c.hline(4, 8, 19, straw[2]); c.set(4, 19, cha[2])
    c.vline(12, 15, 19, ibu[4]); c.vline(13, 15, 19, ibu[2]); c.set(12, 18, crm[3])
    # Right bay: Tilted faded books on left (x=16..20), cobwebbed empty void on right
    c.vline(16, 16, 19, soil[3]); c.vline(17, 16, 19, dw[3])
    c.set(18, 16, kaw[4]); c.set(19, 16, kaw[2])
    c.set(18, 17, kaw[3]); c.set(19, 17, kaw[2])
    c.set(19, 18, kaw[3]); c.set(20, 18, kaw[1])
    c.set(19, 19, crm[3]); c.set(20, 19, kaw[1])
    c.hline(3, 14, 20, soil[3]); c.hline(16, 27, 20, soil[2])
    c.set(10, 20, stn[4]); c.set(11, 20, stn[5])   # thick dust drift on empty shelf ledge

    # --- Shelf 3 (y=21..25, base plank at y=26) ---
    c.vline(4, 21, 25, flg[3]); c.vline(5, 21, 25, flg[1])
    c.vline(6, 22, 25, aka[3]); c.vline(7, 22, 25, aka[1])
    # Crumpled loose pages stuffed in lower-left bay (x=9..12, y=23..25)
    c.set(9, 24, crm[4]); c.set(10, 23, straw[4]); c.set(10, 24, crm[3])
    c.set(11, 24, straw[3]); c.set(9, 25, straw[3]); c.set(11, 25, crm[4]); c.set(12, 25, straw[2])
    # Lower-right bay sparse dusty volumes
    c.vline(17, 21, 25, kaw[3]); c.vline(18, 21, 25, kaw[1]); c.set(17, 24, crm[3])
    c.vline(19, 22, 25, soil[3]); c.vline(20, 22, 25, dw[2])
    c.hline(22, 25, 25, stn[3])                    # fallen dusty binder
    c.hline(2, 18, 26, soil[3]); c.hline(19, 28, 26, soil[2])

    # --- Cracked Plinth, Grounded Shadow & Scattered Floor Papers (y=27..31) ---
    c.hline(2, 17, 27, soil[2]); c.hline(18, 28, 27, dw[3])
    c.hline(2, 5, 28, dw[2]); c.hline(6, 24, 28, ink[0]); c.hline(25, 28, 28, dw[1])
    c.hline(1, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 24))
        if y >= 26:
            c.shadow(31, y, core=False)

    # Scattered yellowed pages resting on the floor in front of plinth!
    c.set(8, 29, crm[4]); c.set(9, 29, crm[5]); c.set(10, 29, straw[3])
    c.set(9, 30, straw[4]); c.set(10, 30, crm[3])
    c.set(20, 30, crm[4]); c.set(21, 30, straw[4]); c.set(22, 30, straw[2])

    return c.save("jp-ogv2-in-as-bookshelf-dusty.png")


# =============================================================================
# 9. jp-ogv2-in-as-shoe-locker-rot.png (32x32, 2x2)
# Abandoned-school rotting mossy wooden shoe-locker (getabako) in 3/4 top-down:
# weathered cracked top plank with subtle damp moss patches, dark broken/empty
# cubbies with one or two stray dusty shoes & peeling cubby slats, floor shadow.
# =============================================================================
def gen_as_shoe_locker_rot() -> Path:
    c = Canvas(32, 32)
    dw, soil, stn, flg = R["darkwood"], R["soil"], R["stone"], R["flagstone"]
    moss, mid, kaw, cw = R["moss"], R["midori"], R["kawara"], R["coolwhite"]
    brk, straw, crm, ink = R["brick"], R["straw"], R["cream"], R["ink"]

    # --- Weathered Cracked 3/4 Top Plank w/ Damp Moss Patches (x=1..29, y=3..9) ---
    c.hline(2, 28, 3, dw[1])
    c.vline(1, 4, 28, dw[1])
    c.vline(29, 4, 28, dw[0])

    for y in range(4, 8):
        for x in range(2, 29):
            if y == 4:
                col = stn[4] if x < 17 else soil[3]
            elif x == 2:
                col = stn[4]
            elif x == 28:
                col = dw[3]
            elif y == 6 and 5 <= x <= 25:
                col = dw[2]                        # weathered plank split seam
            else:
                col = soil[3] if (x + y < 21) else flg[2]
            c.set(x, y, col)

    # Jagged rot crack splitting the top plank (x=13..16, y=4..8)
    c.set(13, 4, dw[0]); c.set(14, 5, ink[0]); c.set(14, 6, dw[0])
    c.set(15, 7, ink[0]); c.set(15, 8, ink[0])

    # Subtle Damp Moss Patches on Top Plank (rear-left x=3..7 & front-right x=22..27)
    moss_top = [
        (3, 4, moss[3]), (4, 4, moss[4]), (5, 4, moss[2]), (6, 4, mid[2]),
        (3, 5, moss[2]), (4, 5, moss[3]), (5, 5, moss[1]),
        (23, 5, moss[2]), (24, 5, moss[3]), (25, 5, moss[2]),
        (22, 6, mid[2]),  (23, 6, moss[4]), (24, 6, moss[3]), (25, 6, moss[2]), (26, 6, moss[1]),
        (24, 7, moss[3]), (25, 7, moss[2]), (26, 7, moss[1]),
        (25, 8, moss[2]),                          # moss creeping onto front lip
    ]
    for mx, my, mcol in moss_top:
        c.set(mx, my, mcol)

    # Tipped-over cracked terracotta pot spilling dry soil on top left (x=7..11, y=4..6)
    c.set(7, 5, soil[1]); c.set(8, 5, moss[2])     # spilled damp potting soil
    c.set(9, 4, brk[3]); c.set(10, 4, brk[2])
    c.set(9, 5, brk[4]); c.set(10, 5, dw[1]); c.set(11, 5, brk[2])
    c.hline(8, 11, 6, dw[2])

    # Weathered chipped front lip (y=8, keeping moss & crack) & overhang shadow (y=9)
    for x in range(2, 29):
        if x in (15, 25):
            continue
        c.set(x, 8, stn[4] if x < 15 else soil[3])
    c.set(9, 8, dw[1])                             # splintered lip chip
    c.hline(2, 28, 9, dw[0])

    # --- Rotting 4x3 Getabako Cubbies, Peeling Slats & Stray Dusty Shoes (y=10..27) ---
    for y in range(10, 27):
        c.set(2, y, soil[3] if y < 19 else soil[2])
        c.set(28, y, dw[3] if y < 19 else dw[2])

    c.rect(3, 10, 27, 26, ink[0])                  # dark cavernous empty cubbies

    # Vertical dividers at x=8, 15, 22 (with broken/missing rot gaps!)
    for y in range(10, 27):
        if not (23 <= y <= 24):                    # rot gap in lower-left divider x=8
            c.set(8, y, soil[3] if y < 18 else soil[2])
        if not (11 <= y <= 13):                    # snapped divider in upper-center x=15!
            c.set(15, y, soil[2] if y < 18 else dw[3])
        c.set(22, y, soil[2] if y < 18 else dw[2])
    # Splintered tips at broken upper-center divider (x=15)
    c.set(15, 10, straw[2]); c.set(15, 14, straw[1])

    # Horizontal shelf slats at y=15, y=21, y=27 — with Col 2 Row 1 slat peeling/sagging!
    # Shelf 1 (y=15, except x=16..21 sags diagonally down to y=16..17!)
    c.hline(2, 15, 15, soil[3])
    c.set(16, 15, soil[3]); c.set(17, 16, soil[3]); c.set(18, 16, straw[2])
    c.set(19, 17, soil[2]); c.set(20, 17, straw[1])  # broken peeling cubby slat hanging down!
    c.hline(22, 28, 15, soil[2])

    # Shelf 2 (y=21, w/ missing rot chip at x=10..11)
    c.hline(2, 9, 21, soil[3])
    c.set(10, 21, dw[1]); c.set(11, 21, dw[0])
    c.hline(12, 28, 21, soil[2])

    # Bottom cubby rail (y=27)
    c.hline(2, 18, 27, soil[2]); c.hline(19, 28, 27, dw[3])

    # Dim weathered cubby floor boards inside intact cubbies + faded peeling nameplates
    for r_idx, y0 in enumerate((10, 16, 22)):
        for c_idx, (x0, x1) in enumerate(((3, 7), (9, 14), (16, 21), (23, 27))):
            if r_idx == 0 and c_idx == 2:
                continue                           # broken peeling slat cubby
            c.hline(x0, x1, y0 + 4, dw[1])
            # Only a few faded/peeling nameplates survive
            if (r_idx, c_idx) in ((0, 0), (1, 1), (2, 2)):
                c.set(x0 + 1, y0 + 5, stn[5])
                c.set(x0 + 2, y0 + 5, crm[2])
            elif (r_idx, c_idx) == (1, 3):
                c.set(x0 + 1, y0 + 5, stn[4])
                c.set(x0 + 2, y0 + 6, crm[3])      # half-peeled nameplate hanging askew!

    # Stray Dusty Shoe 1 (Row 2, Col 0: x=4..5, y=19..20): Lone abandoned dusty uwabaki
    c.set(4, 19, cw[2]); c.set(5, 19, stn[4])
    c.set(4, 20, kaw[3]); c.set(5, 20, stn[5])     # faded navy toe cap

    # Stray Dusty Shoe 2 (Row 3, Col 2: x=17..19, y=25..26): Tilted dusty brown loafer
    c.set(17, 25, soil[3]); c.set(18, 25, soil[2])
    c.set(18, 26, soil[4]); c.set(19, 26, dw[2])

    # Damp moss patch creeping up rotting lower-right corner (x=24..28, y=24..28)
    for mx, my, mcol in (
        (26, 24, moss[1]), (27, 25, moss[2]), (28, 25, moss[1]),
        (25, 26, moss[2]), (26, 26, moss[3]), (27, 26, moss[2]),
        (24, 27, mid[1]),  (25, 27, moss[3]), (26, 27, moss[2]), (27, 27, moss[1]),
        (25, 28, moss[2]), (26, 28, moss[1]),
    ):
        c.set(mx, my, mcol)

    # --- Rotting Plinth, Stray Shoe on Floor & Grounded Shadow (y=28..31) ---
    c.hline(2, 5, 28, dw[2])
    c.hline(6, 24, 28, ink[0])
    c.set(27, 28, dw[1]); c.set(28, 28, dw[1])
    c.hline(1, 4, 29, dw[0]); c.hline(5, 24, 29, ink[0]); c.hline(25, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 24))
        if y >= 26:
            c.shadow(31, y, core=False)

    # Unmatched stray dusty uwabaki lying tipped outside plinth at x=11..13, y=29..30
    c.set(11, 29, stn[5]); c.set(12, 29, cw[2]); c.set(13, 29, kaw[2])
    c.set(12, 30, stn[3])

    return c.save("jp-ogv2-in-as-shoe-locker-rot.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    gens = [
        gen_sc_bookshelf,
        gen_sc_cleaning_locker,
        gen_sc_instrument_shelf,
        gen_sc_med_shelf,
        gen_sc_shoe_locker,
        gen_sc_specimen_case,
        gen_sc_fume_hood,
        gen_as_bookshelf_dusty,
        gen_as_shoe_locker_rot,
    ]
    for fn in gens:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
