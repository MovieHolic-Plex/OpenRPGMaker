#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000
Category: c09_school_lab / Batch: c09_b10 (기숙사·동아리·학용품·교정 소품 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_rgba(c) for c in cols] for ramp, cols in PAL_DATA.items()}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def outline_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ):
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0) / 2.0 + 0.35)
        ry = max(0.5, (y1 - y0) / 2.0 + 0.35)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = col


# ---------------------------------------------------------------------------
# 1. mo2k-c09-dorm-bunk-desk (48x48, 3x3, Class A)
# Compact university dorm oak loft bed with ladder, cozy striped duvet on top,
# and integrated study desk & shelf underneath
# ---------------------------------------------------------------------------
def draw_dorm_bunk_desk() -> Image.Image:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]

    # Ground contact shadow (strictly opaque)
    c.rect(3, 45, 46, 46, ku[1])
    c.hline(4, 45, 47, ku[0])

    # Recessed back oak wall of lower study alcove (strict vertical outer silhouette x=2..45)
    c.rect(2, 2, 45, 45, wd[1])
    c.rect(5, 19, 42, 44, dw[2])
    # Warm vertical plank subtle grain in alcove back
    for gx in range(8, 41, 5):
        c.vline(gx, 19, 31, dw[1])

    # --- Top Bunk 3/4 Deck (y=2..18, 12px deep sleeping plane!) ---
    # Back safety guardrail (y=2..5)
    c.rect(2, 2, 45, 5, wd[2])
    c.hline(3, 44, 2, cd[5])
    c.hline(3, 44, 3, cd[4])
    c.hline(3, 44, 4, wd[3])

    # Mattress & bedding top surface (x=4..43, y=5..15)
    c.rect(4, 5, 43, 15, wh[5])
    c.hline(4, 43, 5, wh[3])  # back crease under rail

    # Cozy pillow on left (x=5..14, y=6..12)
    c.rect(5, 6, 14, 12, cr[5])
    c.rect(6, 6, 13, 10, cr[6])
    c.hline(6, 13, 11, cr[4])
    c.hline(5, 14, 12, cr[2])
    c.vline(14, 7, 11, cr[3])

    # Striped navy & sky-blue cozy duvet blanket (x=15..43, y=6..15)
    c.rect(15, 6, 43, 15, bl[4])
    c.vline(15, 6, 15, wh[6])  # folded sheet cuff
    c.vline(16, 6, 15, wh[4])
    # Woven vertical/quilt stripes across the 3/4 top blanket plane
    for sx in range(18, 43, 5):
        c.rect(sx, 6, min(43, sx + 1), 14, nv[3])
        if sx + 2 <= 43:
            c.vline(sx + 2, 6, 14, bl[5])
    # Top-left highlight and front roll of duvet
    c.hline(17, 42, 6, bl[5])
    c.hline(17, 42, 14, bl[3])
    c.hline(15, 43, 15, nv[1])

    # Left & Right main structural vertical oak corner posts (strictly vertical x=2..4, x=43..45)
    for px0 in (2, 43):
        c.rect(px0, 2, px0 + 2, 46, wd[1])
        c.vline(px0, 2, 46, wd[0] if px0 == 2 else wd[2])
        c.vline(px0 + 1, 3, 45, cd[5] if px0 == 2 else cd[4])
        c.vline(px0 + 2, 3, 45, cd[3] if px0 == 2 else wd[0])
        # Post top cap
        c.hline(px0, px0 + 2, 2, cd[6])
        c.hline(px0, px0 + 2, 3, cd[4])

    # Front safety guardrail on top bunk anchored cleanly to front beam (x=5..34, y=11..15)
    c.hline(5, 34, 11, wd[1])
    c.hline(5, 34, 12, cd[6])
    c.hline(5, 34, 13, cd[4])
    c.rect(5, 14, 34, 15, nv[1])  # shaded mattress tuck behind guardrail slats
    c.vline(34, 11, 15, wd[1])
    c.vline(33, 12, 15, cd[4])
    for post_x in (9, 15, 21, 27):
        c.vline(post_x, 13, 15, cd[5])
        c.vline(post_x + 1, 13, 15, wd[2])

    # Main horizontal bunk deck beam (y=16..18) + eave shadow (y=19..20)
    c.hline(5, 42, 16, cd[6])  # crisp 1px front bevel
    c.hline(5, 42, 17, cd[4])
    c.hline(5, 42, 18, wd[2])
    c.hline(5, 42, 19, dw[0])  # deep eave shadow
    c.hline(5, 35, 20, dw[1])

    # --- Lower Study Alcove: Bookshelf + LED + Desk + Drawer + Chair ---
    # Upper hutch bookshelf (x=6..34, y=21..26)
    c.rect(6, 21, 34, 25, dw[1])
    # Colorful books standing on shelf
    books = [
        (7, 8, rd[3], rd[4]),
        (9, 10, bl[3], bl[4]),
        (11, 12, yl[3], yl[4]),
        (13, 14, gr[3], gr[4]),
        (15, 16, nv[3], nv[4]),
        (18, 20, cr[4], cr[5]),  # binder
        (21, 22, rd[2], rd[3]),
        (23, 24, bl[4], bl[5]),
    ]
    for bx0, bx1, bdark, blight in books:
        c.rect(bx0, 21, bx1, 25, bdark)
        c.vline(bx0, 21, 25, blight)
        c.set(bx0, 23, wh[5])
    # Mini clock & small succulent pot on right of shelf
    c.rect(27, 22, 29, 25, wh[5])
    c.set(28, 23, nv[2])
    c.rect(31, 23, 33, 25, P["brick"][4])
    c.hline(31, 33, 22, P["foliage"][5])
    c.set(32, 21, P["foliage"][6])

    # Shelf plank & warm under-shelf LED glow
    c.hline(5, 34, 26, cd[5])
    c.hline(5, 34, 27, wd[2])
    c.hline(7, 32, 28, yl[5])  # warm LED strip glow
    c.hline(6, 33, 29, cr[3])
    c.hline(6, 33, 30, cd[2])

    # Integrated Study Desktop (x=5..35, y=31..36 — 5px deep 3/4 desktop + bevel)
    c.rect(5, 31, 35, 34, cd[4])
    c.hline(5, 35, 31, cd[3])
    c.hline(5, 35, 35, cd[6])  # crisp 1px front bevel
    c.hline(5, 35, 36, wd[2])  # apron
    c.hline(5, 35, 37, dw[1])  # under-desk shadow

    # Props on desk: open laptop (left-center), notebook, mug, pen holder
    # Open sleek laptop (x=8..15, y=28..34)
    c.rect(8, 28, 15, 32, ku[1])
    c.rect(9, 29, 14, 31, P["glass"][5])
    c.hline(9, 13, 29, wh[6])
    c.rect(8, 33, 15, 34, st[4])
    # Open textbook/pad (x=17..24, y=31..34)
    c.rect(17, 32, 24, 34, wh[6])
    c.vline(20, 32, 34, wh[3])
    c.set(18, 33, bl[3])
    c.set(22, 33, rd[3])
    # Pen cup & coffee mug (x=27..33)
    c.rect(27, 30, 29, 33, nv[3])
    c.set(27, 29, yl[4])
    c.set(29, 29, rd[4])
    c.rect(31, 32, 33, 34, wh[6])
    c.set(32, 32, wd[3])

    # Right under-desk 2-drawer cabinet (x=25..34, y=37..45)
    c.rect(25, 37, 34, 45, wd[2])
    c.rect(26, 38, 33, 40, cd[4])
    c.hline(26, 33, 38, cd[5])
    c.hline(29, 30, 39, st[5])  # drawer pull 1
    c.rect(26, 42, 33, 44, cd[4])
    c.hline(26, 33, 42, cd[5])
    c.hline(29, 30, 43, st[5])  # drawer pull 2

    # Tucked-in Dorm Study Chair (x=11..21, y=34..46)
    # Chair backrest (3/4 top edge + front)
    c.rect(12, 34, 20, 39, nv[2])
    c.hline(12, 20, 34, bl[5])  # top rim highlight
    c.rect(13, 35, 19, 38, bl[3])
    # Chair seat peeking under/in front & legs
    c.rect(11, 40, 21, 42, nv[1])
    c.hline(12, 20, 40, bl[4])
    c.vline(12, 42, 46, ku[2])
    c.vline(13, 42, 46, st[3])
    c.vline(19, 42, 46, st[3])
    c.vline(20, 42, 46, ku[2])
    c.hline(13, 19, 44, ku[2])

    # --- Integrated Bunk Ladder on front-right (x=35..42, y=14..46) ---
    for lx in (35, 41):
        c.vline(lx, 14, 46, wd[1])
        c.vline(lx + 1, 14, 46, cd[5])
        c.set(lx + 1, 14, cd[6])
    for ry in (19, 25, 31, 37, 43):
        c.hline(37, 40, ry, cd[6])
        c.hline(37, 40, ry + 1, wd[2])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c09-dorm-wardrobe-2p (32x48, 2x3, Class A)
# Dual-door birch dormitory wardrobe closet with school hoodie hanging on side
# hook and laundry hamper beside it
# ---------------------------------------------------------------------------
def draw_dorm_wardrobe_2p() -> Image.Image:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    pk = P["pink"]
    st = P["steel"]
    ku = P["kuro"]
    sw = P["straw"]

    # Ground contact shadow
    c.rect(2, 45, 30, 46, ku[1])
    c.hline(3, 29, 47, ku[0])

    # --- Main Dual-Door Birch Wardrobe (x=2..22, y=3..45, strictly vertical walls) ---
    c.rect(2, 3, 22, 45, wd[2])
    c.vline(2, 3, 45, wd[1])
    c.vline(22, 3, 45, wd[1])

    # 5px deep 3/4 Top Deck (y=3..7) + 1px front bevel (y=8) + eave shadow (y=9)
    c.rect(3, 3, 21, 7, cd[5])
    c.hline(3, 21, 3, wd[2])
    c.hline(3, 21, 4, cd[4])
    # Neat storage box sitting on top-left of wardrobe deck (x=5..13, y=1..6)
    c.rect(5, 1, 13, 6, nv[2])
    c.rect(6, 1, 12, 3, bl[5])
    c.hline(6, 12, 4, bl[4])
    c.hline(6, 12, 5, bl[3])
    c.hline(7, 11, 2, wh[6])  # label strip on storage box

    c.hline(3, 21, 8, cr[6])   # crisp 1px front top bevel inside vertical walls
    c.hline(3, 21, 9, wd[2])   # eave shadow
    c.hline(3, 21, 10, cd[3])

    # Left Door (x=3..11, y=11..36) & Right Door (x=13..21, y=11..36)
    c.vline(12, 10, 44, wd[1])  # center door seam
    for dx0, dx1 in ((3, 11), (13, 21)):
        c.rect(dx0, 11, dx1, 36, cr[4])
        c.vline(dx0, 11, 36, cr[5])  # top-left bevel highlight
        c.hline(dx0, dx1, 11, cr[6])
        c.vline(dx1, 11, 36, cd[4])  # right inner bevel
        c.hline(dx0, dx1, 36, cd[3])
        # Louver ventilation slots near top
        for ly in (13, 15):
            c.hline(dx0 + 2, dx1 - 2, ly, wd[2])
            c.hline(dx0 + 2, dx1 - 2, ly + 1, cr[5])

    # Student room badges / sticky notes on doors
    # Left door: sky-blue room nameplate
    c.rect(5, 18, 9, 20, bl[4])
    c.hline(6, 8, 19, wh[6])
    # Right door: pink memo + yellow star sticker
    c.rect(15, 18, 18, 21, pk[4])
    c.set(19, 17, yl[4])

    # Vertical silver door handles
    c.vline(10, 23, 27, st[5])
    c.set(10, 27, st[2])
    c.vline(14, 23, 27, st[5])
    c.set(14, 27, st[2])

    # Bottom dual shoe/storage drawers (y=38..44)
    c.hline(3, 21, 37, wd[1])
    for dx0, dx1 in ((3, 11), (13, 21)):
        c.rect(dx0, 38, dx1, 43, cr[4])
        c.hline(dx0, dx1, 38, cr[5])
        c.hline(dx0 + 3, dx1 - 3, 40, st[5])
        c.hline(dx0 + 3, dx1 - 3, 41, wd[2])
    c.rect(2, 44, 22, 45, wd[1])

    # --- School Hoodie Hanging on Side Hook (x=21..28, y=14..30) ---
    # Chrome hook mounted at x=22..23, y=14
    c.set(23, 14, st[5])
    c.set(23, 15, st[3])
    # Navy & gold varsity school hoodie
    # Hood at top (x=22..26, y=15..18)
    c.rect(22, 15, 26, 18, nv[3])
    c.rect(23, 15, 25, 17, nv[4])
    c.set(24, 17, nv[1])  # hood fold
    # Torso & draped sleeve (x=21..28, y=19..29)
    c.rect(22, 19, 27, 29, nv[2])
    c.rect(22, 19, 25, 28, nv[3])
    c.vline(21, 20, 27, nv[2])  # left sleeve edge overlapping closet side
    c.vline(27, 20, 27, nv[1])  # right sleeve shadow
    # Gold varsity letter / stripes & white drawstring
    c.vline(23, 19, 21, wh[6])
    c.vline(25, 19, 21, wh[5])
    c.rect(23, 22, 25, 24, yl[4])
    c.set(24, 23, nv[2])
    c.hline(22, 27, 28, yl[4])  # ribbed hem stripe
    c.hline(22, 27, 29, nv[1])

    # --- Woven Laundry Hamper Beside Wardrobe (x=21..30, y=31..45) ---
    # Cylinder body with 4px 3/4 ellipse top rim
    c.rect(21, 34, 30, 45, sw[3])
    c.rect(22, 34, 27, 44, sw[4])
    c.vline(21, 34, 45, sw[1])
    c.vline(30, 34, 45, sw[1])
    c.vline(29, 34, 44, sw[2])
    # Woven basket checker texture
    for wy in range(36, 44, 2):
        for wx in range(22, 29, 2):
            c.set(wx + (wy // 2) % 2, wy, sw[2])
    c.hline(22, 29, 45, sw[1])

    # 3/4 Ellipse rim (y=31..35)
    c.ellipse(21, 31, 30, 35, sw[1])
    c.ellipse(22, 32, 29, 34, sw[5])
    c.rect(23, 32, 28, 33, sw[2])  # basket interior
    # Colorful laundry clothes peeking out of hamper!
    c.rect(23, 30, 26, 33, bl[5])
    c.set(24, 30, wh[6])
    c.rect(26, 31, 29, 33, pk[4])
    c.set(27, 31, pk[5])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c09-study-lamp-stack (32x16, 2x1, Class C)
# Student exam-week vignette: tilted wooden bookstand, thick colorful textbook
# stacks, highlighter pens, and warm lamp
# ---------------------------------------------------------------------------
def draw_study_lamp_stack() -> Image.Image:
    c = Canvas(32, 16)
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    pk = P["pink"]
    ku = P["kuro"]

    # Ground contact shadow
    c.rect(2, 13, 30, 14, ku[1])
    c.hline(4, 28, 15, ku[0])

    # --- Left: Stack of 3 Thick Colorful Textbooks (x=2..10, y=4..13) ---
    # Bottom book (Navy hardcover, pages facing front-right)
    c.rect(2, 10, 10, 13, nv[1])
    c.rect(3, 10, 9, 11, nv[3])
    c.hline(3, 9, 12, wh[5])  # page block
    c.set(2, 11, nv[4])
    # Middle book (Crimson red, slightly shifted)
    c.rect(2, 7, 10, 9, rd[2])
    c.hline(3, 9, 7, rd[4])
    c.hline(4, 9, 8, wh[6])   # white pages
    c.set(10, 8, yl[4])       # yellow bookmark flag sticking out!
    # Top book (Emerald green 3/4 cover visible!)
    c.rect(3, 4, 9, 6, gr[3])
    c.hline(3, 9, 4, gr[5])
    c.rect(4, 4, 8, 5, gr[4])
    c.set(5, 5, wh[6])        # title badge on top cover
    c.set(6, 5, wh[5])
    c.hline(3, 9, 6, wh[5])

    # --- Center: Tilted Wooden Bookstand with Open Textbook (x=11..21, y=2..12) ---
    # Oak bookstand frame
    c.rect(11, 2, 21, 12, wd[2])
    c.hline(11, 21, 2, cd[5])
    c.vline(11, 2, 12, cd[4])
    c.hline(11, 21, 11, cd[5])  # front lip ledge
    c.hline(11, 21, 12, wd[1])

    # Open double-page white textbook (x=12..20, y=3..10)
    c.rect(12, 3, 20, 10, wh[6])
    c.vline(16, 3, 10, wh[3])  # center spine crease
    c.hline(12, 20, 10, wh[4])
    # Left page: blue diagram & text lines + yellow highlighted row
    c.rect(13, 4, 15, 5, bl[4])
    c.hline(13, 15, 7, yl[5])  # yellow highlight!
    c.hline(13, 15, 9, ku[4])
    # Right page: pink highlighted header & notes
    c.hline(17, 19, 4, pk[4])
    c.hline(17, 19, 6, ku[4])
    c.hline(17, 19, 8, yl[5])
    # Wooden page-holder clips at bottom
    c.set(14, 10, cd[4])
    c.set(18, 10, cd[4])

    # Neon Highlighter Pens in front of bookstand (x=12..21, y=13..14)
    c.hline(12, 16, 13, yl[4])
    c.set(11, 13, ku[2])  # pen cap
    c.hline(17, 21, 14, pk[4])
    c.set(22, 14, ku[2])

    # --- Right: Warm Articulated Study Desk Lamp (x=22..30, y=1..13) ---
    # Weighted round lamp base (x=24..29, y=11..13)
    c.rect(24, 11, 29, 13, cd[2])
    c.hline(25, 28, 11, cr[6])
    c.hline(24, 29, 12, cr[4])
    c.set(26, 12, rd[4])  # tiny power switch
    # Articulated brass/steel arm arcing smoothly up-right then over
    c.vline(28, 5, 10, P["steel"][4])
    c.vline(29, 5, 10, P["steel"][2])
    c.set(28, 5, yl[4])   # lower brass joint
    c.set(28, 4, P["steel"][4])
    c.set(27, 3, P["steel"][5])
    c.set(27, 4, P["steel"][3])
    c.set(26, 2, yl[5])   # upper brass pivot
    c.set(26, 3, P["steel"][4])
    # Conical cream/brass lamp shade angled toward books (x=22..25, y=1..6)
    c.rect(23, 1, 25, 2, cr[5])
    c.rect(22, 3, 25, 5, cr[4])
    c.hline(22, 24, 3, cr[6])
    # Glowing warm light bulb underside!
    c.hline(22, 25, 5, yl[5])
    c.hline(23, 24, 6, cr[6])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c09-backpack-pile (32x16, 2x1, Class C)
# Cluster of colorful student backpacks, gym drawstring bag, and rolled poster
# tubes resting neatly by a wall
# ---------------------------------------------------------------------------
def draw_backpack_pile() -> Image.Image:
    c = Canvas(32, 16)
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    cr = P["cream"]
    wh = P["white"]
    gr = P["green"]
    yl = P["yellow"]
    sw = P["straw"]
    wd = P["wood"]
    ku = P["kuro"]
    st = P["steel"]

    # Ground contact shadow
    c.rect(2, 13, 30, 14, ku[1])
    c.hline(3, 29, 15, ku[0])

    # --- Left: Sky-Blue & Navy Student Backpack (x=2..11, y=2..14) ---
    # Top carry loop
    c.hline(5, 8, 1, nv[2])
    c.set(5, 2, nv[1])
    c.set(8, 2, nv[1])
    # Main rounded pack body
    c.rect(3, 3, 10, 13, bl[3])
    c.vline(2, 5, 13, nv[2])
    c.vline(11, 5, 13, nv[1])
    c.hline(3, 10, 14, nv[1])
    # 3/4 Top dome highlight
    c.rect(4, 3, 9, 5, bl[5])
    c.hline(4, 8, 3, wh[5])
    c.hline(3, 10, 6, bl[4])
    # Front zippered pocket (x=4..9, y=8..13)
    c.rect(4, 8, 9, 13, nv[3])
    c.hline(4, 9, 8, st[5])  # silver zipper line
    c.rect(5, 9, 8, 12, bl[4])
    # Cute yellow star/duck keychain hanging from zipper
    c.set(9, 9, yl[5])
    c.set(9, 10, yl[4])

    # --- Center-Back: Rolled Poster Tubes Leaning Behind (x=18..23, y=1..12) ---
    # Kraft cardboard architecture tube with red cap
    for i in range(10):
        tx = 18 + (i // 4)
        ty = 1 + i
        c.set(tx, ty, sw[4])
        c.set(tx + 1, ty, sw[2])
    c.hline(18, 19, 1, rd[3])  # red plastic cap
    # White rolled club poster scroll sticking out beside it
    for i in range(9):
        tx = 21 + (i // 5)
        ty = 2 + i
        c.set(tx, ty, wh[6])
        c.set(tx + 1, ty, wh[3])
    c.set(21, 5, rd[4])  # rubber band around scroll
    c.set(22, 5, rd[3])

    # --- Center: Coral-Red Student Daypack (x=11..19, y=2..14) ---
    c.hline(13, 16, 2, rd[1])  # handle
    c.rect(12, 3, 18, 13, rd[3])
    c.vline(11, 5, 13, rd[1])
    c.vline(19, 5, 13, rd[1])
    c.hline(12, 18, 14, rd[0])
    # Top 3/4 flap in warm coral highlight + cream trim
    c.rect(12, 3, 18, 6, rd[4])
    c.hline(13, 17, 3, rd[5])
    c.hline(12, 18, 7, cr[5])  # cream accent stripe
    # Front pouch with brown leather lash tab (diamond)
    c.rect(13, 8, 17, 13, rd[2])
    c.rect(13, 9, 17, 12, rd[3])
    c.rect(14, 5, 15, 6, cr[5])  # heritage diamond patch
    c.set(14, 5, wd[3])

    # --- Right: Sage-Green Gym Drawstring Shoe Bag (x=20..29, y=6..14) ---
    c.rect(21, 7, 28, 13, gr[3])
    c.vline(20, 9, 13, gr[1])
    c.vline(29, 9, 13, gr[1])
    c.hline(21, 28, 14, gr[0])
    # Cinched top pleats & white drawstrings
    c.hline(22, 27, 6, gr[4])
    c.set(23, 6, gr[1])
    c.set(26, 6, gr[1])
    c.rect(22, 7, 26, 10, gr[4])
    c.hline(22, 25, 8, gr[5])
    # White & yellow sporty stripe + drawstring cords
    c.hline(21, 28, 11, wh[6])
    c.hline(21, 28, 12, yl[4])
    c.vline(28, 7, 11, wh[5])
    c.set(29, 11, wh[6])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c09-recycle-bin-sch (48x32, 3x2, Class A)
# Color-coded school hallway 3-compartment recycling station
# (Paper blue, Plastic yellow, Cans green) with clear icons
# ---------------------------------------------------------------------------
def draw_recycle_bin_sch() -> Image.Image:
    c = Canvas(48, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    rd = P["red"]

    # Ground contact shadow
    c.rect(3, 29, 45, 30, ku[1])
    c.hline(4, 44, 31, ku[0])

    # --- Main 3-Bin Brushed Steel/White Cabinet (x=2..45, y=3..29, Class A) ---
    # Strictly vertical left (x=2) and right (x=45) silhouettes
    c.rect(2, 3, 45, 29, st[1])
    c.rect(3, 4, 44, 27, cw[4])
    c.vline(2, 3, 29, st[0])
    c.vline(45, 3, 29, st[0])

    # Compartment X ranges:
    # Bin 1 (Paper - Blue):   x=3..16
    # Divider 1:              x=16..17
    # Bin 2 (Plastic - Ylw):  x=17..30
    # Divider 2:              x=31
    # Bin 3 (Cans - Green):   x=32..44

    bins = [
        (3, 15, bl, "paper"),
        (17, 30, yl, "plastic"),
        (32, 44, gr, "cans"),
    ]

    # Dividers on top & front
    for dvx in (16, 31):
        c.vline(dvx, 3, 28, st[2])

    for x0, x1, ramp, kind in bins:
        # 7px deep 3/4 Top Lid (y=3..9)
        c.rect(x0, 3, x1, 9, ramp[4])
        c.hline(x0, x1, 3, ramp[2])   # back edge
        c.hline(x0, x1, 4, ramp[5])   # top-left bright sheen
        c.vline(x0, 4, 9, ramp[5])
        c.vline(x1, 4, 9, ramp[3])

        # Distinct shaped recycling drop slots on the 3/4 top deck!
        if kind == "paper":
            # Wide rectangular newspaper/paper slot
            c.rect(x0 + 2, 6, x1 - 2, 7, ramp[0])
            c.hline(x0 + 2, x1 - 2, 5, ramp[2])
            c.hline(x0 + 2, x1 - 2, 8, ramp[5])
        elif kind == "plastic":
            # Rounded square bottle opening
            c.rect(x0 + 4, 5, x1 - 4, 8, ramp[0])
            c.hline(x0 + 4, x1 - 4, 8, ramp[5])
        else:
            # Twin circular can holes
            c.rect(x0 + 2, 5, x0 + 4, 7, ramp[0])
            c.hline(x0 + 2, x0 + 4, 8, ramp[5])
            c.rect(x1 - 4, 5, x1 - 2, 7, ramp[0])
            c.hline(x1 - 4, x1 - 2, 8, ramp[5])

        # 1px crisp front lid lip (y=10) + 2px eave overhang shadow (y=11..12)
        c.hline(x0, x1, 10, wh[6] if kind != "plastic" else ramp[5])
        c.hline(x0, x1, 11, ramp[1])
        c.hline(x0, x1, 12, st[2])

        # Vertical Front Door Panel (y=13..27)
        c.rect(x0, 13, x1, 27, cw[4])
        c.vline(x0, 13, 27, cw[5])
        c.vline(x1, 13, 27, cw[2])
        c.hline(x0, x1, 27, cw[2])

        # Colored header accent bar (y=13..15)
        c.rect(x0, 13, x1, 15, ramp[3])
        c.hline(x0 + 1, x1 - 1, 14, ramp[4])

        # Clean Icon Plaque on Front Door (y=17..25)
        cx = (x0 + x1) // 2
        c.rect(cx - 4, 17, cx + 4, 25, wh[6])
        c.hline(cx - 4, cx + 4, 25, cw[2])

        if kind == "paper":
            # Crisp folded page / document icon in blue
            c.rect(cx - 2, 18, cx + 2, 24, bl[4])
            c.set(cx + 2, 18, wh[6])  # dog-ear corner
            c.set(cx + 1, 19, bl[2])
            c.hline(cx - 1, cx + 1, 20, wh[6])
            c.hline(cx - 1, cx + 1, 22, wh[6])
        elif kind == "plastic":
            # Crisp PET bottle silhouette in amber/yellow
            c.hline(cx - 1, cx, 18, rd[3])        # bottle cap
            c.rect(cx - 2, 19, cx + 1, 24, yl[3])  # bottle body
            c.vline(cx - 1, 19, 23, yl[5])         # highlight
            c.hline(cx - 2, cx + 1, 21, bl[4])     # bottle label band
        else:
            # Crisp aluminum beverage can icon in green
            c.hline(cx - 1, cx + 1, 18, st[4])     # silver top lid
            c.rect(cx - 2, 19, cx + 2, 24, gr[3])
            c.vline(cx - 1, 19, 24, gr[5])
            c.hline(cx - 1, cx + 1, 21, wh[6])     # pull-tab / wave stripe
            c.hline(cx - 1, cx + 1, 24, st[3])

    # Recessed dark steel kickbase (y=28..29)
    c.rect(3, 28, 44, 29, ku[2])
    c.hline(3, 44, 28, ku[1])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c09-grad-cap-scroll (32x32, 2x2, Class A)
# Celebratory graduation display table holding a black mortarboard cap,
# rolled red-ribbon diploma, and flower bouquet
# ---------------------------------------------------------------------------
def draw_grad_cap_scroll() -> Image.Image:
    c = Canvas(32, 32)
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    ku = P["kuro"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    pk = P["pink"]
    ki = P["kinari"]
    fl = P["foliage"]
    wd = P["wood"]
    cd = P["cedar"]

    # Ground contact shadow
    c.rect(3, 29, 29, 30, ku[1])
    c.hline(4, 28, 31, ku[0])

    # --- Ceremonial Draped Graduation Display Table (x=2..29, y=9..29, Class A) ---
    # Strictly vertical left (x=2) and right (x=29) edges
    # Sturdy oak table legs visible beneath table drape (y=26..29)
    c.rect(3, 25, 5, 29, wd[1])
    c.vline(4, 26, 28, cd[4])
    c.rect(26, 25, 28, 29, wd[1])
    c.vline(27, 26, 28, cd[3])
    c.rect(6, 26, 25, 28, ku[1])  # under-table shadow

    # 8px deep 3/4 Table Top Deck (y=9..16) in Royal Navy cloth + Gold trim
    c.rect(2, 9, 29, 16, nv[3])
    c.hline(2, 29, 9, nv[1])
    c.vline(2, 9, 26, nv[0])
    c.vline(29, 9, 26, nv[0])
    c.rect(3, 10, 28, 15, nv[4])
    c.rect(4, 10, 27, 14, bl[3])

    # Crisp 1px gold front bevel (y=17) + draped royal pleated skirt (y=18..25)
    c.hline(3, 28, 17, yl[4])
    c.hline(3, 28, 16, yl[5])
    c.rect(3, 18, 28, 25, nv[2])
    c.hline(3, 28, 18, nv[1])  # eave shadow under gold trim
    # Vertical pleats on front tablecloth skirt
    for px in range(5, 27, 4):
        c.vline(px, 19, 24, nv[3])
        c.vline(px + 2, 19, 24, nv[1])
    # Gold ceremonial crest & bottom hem fringe (y=25)
    c.hline(3, 28, 25, yl[3])
    c.rect(14, 20, 17, 23, yl[4])  # school crest emblem on front skirt
    c.rect(15, 21, 16, 22, nv[2])

    # --- Prop 1: Charcoal-Black Academic Mortarboard Cap (x=4..15, y=4..13) ---
    # Fitted skullcap base sitting on table (x=6..13, y=9..12)
    c.rect(6, 9, 13, 12, ku[1])
    c.rect(7, 10, 11, 11, ku[2])
    c.hline(6, 13, 12, nv[1])  # contact shadow on cloth
    # Flat diamond/rhomboid mortarboard top (x=4..15, y=4..9)
    c.hline(8, 11, 4, ku[3])
    c.hline(6, 13, 5, ku[3])
    c.hline(4, 15, 6, ku[2])
    c.hline(4, 15, 7, ku[1])
    c.hline(6, 13, 8, ku[1])
    c.hline(8, 11, 9, ku[0])
    # Top bevel highlight & center button + draping gold tassel!
    c.hline(7, 11, 5, ku[4])
    c.hline(5, 10, 6, ku[3])
    c.set(9, 6, yl[4])   # center gold button
    c.set(8, 7, yl[5])   # tassel cord draping left-front
    c.set(7, 8, yl[4])
    c.vline(6, 9, 12, yl[5])
    c.set(5, 12, yl[4])

    # --- Prop 2: Rolled Parchment Diploma with Crimson Ribbon (x=8..18, y=13..15) ---
    c.rect(8, 13, 17, 15, cr[5])
    c.hline(8, 17, 13, cr[6])
    c.hline(8, 17, 15, cr[3])
    # Scroll spiral end on left
    c.vline(8, 13, 15, cr[3])
    c.set(8, 14, wd[3])
    # Bright crimson ribbon & bow around middle (x=12..14)
    c.rect(12, 13, 13, 15, rd[3])
    c.set(12, 12, rd[4])
    c.set(14, 12, rd[4])
    c.set(13, 15, rd[2])

    # --- Prop 3: Diagonal Conical Hand-Tied Flower Bouquet on Right (x=18..28, y=3..15) ---
    # Tapered conical kraft & blush bouquet wrap angled down-left toward stems
    c.hline(19, 26, 9, ki[5])
    c.hline(19, 26, 10, ki[4])
    c.hline(19, 25, 11, ki[4])
    c.hline(20, 24, 12, ki[3])
    c.hline(20, 23, 13, ki[3])
    c.hline(19, 21, 14, fl[3])  # green flower stems emerging from bottom-left cone tip!
    c.set(19, 15, fl[2])
    c.set(20, 15, fl[4])
    # Paper fold highlight & crimson satin ribbon bow at bouquet waist
    c.vline(20, 10, 12, ki[5])
    c.rect(20, 12, 22, 13, rd[3])
    c.set(21, 12, rd[4])
    c.set(22, 14, rd[4])

    # Lush green foliage & colorful blossoms crowning the conical wrap (x=18..28, y=3..10)
    c.ellipse(18, 3, 28, 10, fl[3])
    c.ellipse(19, 4, 27, 9, fl[4])
    # Golden sunflowers
    c.rect(20, 5, 22, 7, yl[5])
    c.set(21, 6, wd[3])
    c.rect(24, 6, 26, 8, yl[4])
    c.set(25, 7, wd[3])
    # Pink roses & white baby's breath accents
    c.rect(23, 3, 25, 4, pk[4])
    c.set(24, 3, pk[5])
    c.rect(19, 7, 20, 8, pk[4])
    c.set(19, 7, pk[5])
    c.set(21, 4, wh[6])
    c.set(26, 5, wh[6])
    c.set(23, 8, wh[6])
    c.set(18, 6, fl[5])
    c.set(27, 7, fl[5])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c09-globe-atlas-stand (32x32, 2x2, Class C)
# Floor-standing brass-meridian illuminated school globe beside a wooden bin
# holding rolled wall maps
# ---------------------------------------------------------------------------
def draw_globe_atlas_stand() -> Image.Image:
    c = Canvas(32, 32)
    gl = P["glass"]
    tl = P["teal"]
    fl = P["foliage"]
    sw = P["straw"]
    yl = P["yellow"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]

    # Ground contact shadows for tripod globe stand & wooden map bin
    c.ellipse(3, 27, 17, 30, ku[1])
    c.rect(19, 28, 30, 30, ku[1])
    c.hline(20, 29, 31, ku[0])

    # --- Left: Floor-Standing Brass-Meridian Illuminated Globe (x=3..18, y=2..29) ---
    # Turned walnut & brass floor pedestal post (x=9..11, y=17..27)
    c.vline(9, 17, 27, cd[4])
    c.vline(10, 17, 27, wd[3])
    c.vline(11, 17, 27, wd[1])
    # Brass collar rings on post
    c.hline(9, 11, 18, yl[4])
    c.hline(9, 11, 22, yl[3])
    # 3-legged floor tripod feet with 3/4 depth offset
    # Back leg (higher, darker)
    c.hline(11, 14, 26, wd[1])
    c.set(15, 27, wd[0])
    # Front-left & front-right legs (lower, brighter)
    c.hline(6, 9, 27, cd[4])
    c.hline(4, 6, 28, wd[2])
    c.set(4, 29, yl[3])  # brass toe
    c.hline(11, 14, 28, cd[3])
    c.hline(14, 16, 29, wd[1])
    c.set(16, 29, yl[3])

    # Brass Meridian C-Ring arcing around globe (x=9..17, y=2..17)
    c.hline(9, 13, 2, yl[4])
    c.hline(13, 15, 3, yl[5])
    c.vline(16, 4, 6, yl[4])
    c.vline(17, 6, 12, yl[4])
    c.vline(16, 12, 14, yl[3])
    c.hline(13, 15, 15, yl[3])
    c.hline(9, 13, 16, yl[2])
    c.set(10, 2, yl[5])  # north pole finial

    # Illuminated School Globe Sphere (x=4..15, y=3..14, diameter 12px)
    c.ellipse(4, 3, 15, 14, gl[3])
    c.ellipse(4, 3, 14, 13, gl[4])
    c.ellipse(5, 4, 13, 12, gl[5])
    # Warm sunlit continents (Eurasia / Americas shapes)
    for gx, gy, col in [
        (6, 5, fl[5]), (7, 5, fl[6]), (8, 5, sw[4]),
        (6, 6, fl[5]), (7, 6, fl[4]), (8, 6, fl[5]), (9, 6, fl[4]),
        (7, 7, sw[4]), (8, 7, fl[4]),
        (11, 6, fl[5]), (12, 6, fl[4]),
        (10, 7, fl[5]), (11, 7, sw[4]), (12, 7, fl[3]),
        (11, 8, fl[4]), (12, 8, fl[3]), (11, 9, fl[3]),
        (6, 9, fl[4]), (7, 9, fl[5]), (7, 10, fl[4]), (8, 11, fl[3]),
    ]:
        c.set(gx, gy, col)
    # Illuminated specular highlight at top-left & warm equator line
    c.set(6, 4, wh[6])
    c.set(7, 4, gl[6])
    c.set(5, 5, gl[6])
    # Outline softening on dark side
    c.vline(4, 6, 11, gl[2])
    c.hline(7, 12, 14, gl[1])

    # --- Right: Wooden Map Storage Bin with Rolled Wall Maps (x=19..29, y=6..29) ---
    # First draw back rim of open bin (y=16..18)
    c.rect(19, 16, 29, 29, wd[1])
    c.rect(20, 17, 28, 19, dw[0])  # dark hollow interior

    # 4 Rolled Wall-Map Scrolls sticking up out of the bin (y=6..19)
    # Scroll 1 (left-back, cream historical map with red dowel caps)
    c.rect(20, 8, 22, 18, cr[5])
    c.vline(20, 8, 18, cr[6])
    c.vline(22, 8, 18, cr[3])
    c.hline(20, 22, 7, rd[3])   # wooden map roller cap
    c.set(21, 6, yl[4])         # hanging loop
    c.hline(20, 22, 13, rd[4])  # red tie cord

    # Scroll 2 (center-back, tallest pale-blue world ocean map)
    c.rect(23, 6, 25, 18, bl[5])
    c.vline(23, 6, 18, wh[6])
    c.vline(25, 6, 18, bl[3])
    c.hline(23, 25, 6, wd[2])
    c.hline(23, 25, 11, yl[4])  # ribbon tie

    # Scroll 3 (right, green topo chart roll)
    c.rect(26, 9, 28, 18, tl[5])
    c.vline(26, 9, 18, wh[5])
    c.vline(28, 9, 18, tl[3])
    c.hline(26, 28, 9, tl[4])

    # Front & 3/4 rim of wooden map bin (x=19..29, y=19..29)
    c.hline(20, 28, 19, cd[6])  # front rim bevel inside dark wood outer walls
    c.rect(20, 20, 28, 28, cd[4])
    c.vline(20, 20, 28, cd[5])
    c.vline(24, 20, 28, wd[3])  # vertical wood slat seam
    c.vline(28, 20, 28, wd[2])
    # Brass reinforcement bands & small atlas label plate
    c.hline(20, 28, 21, yl[3])
    c.set(20, 21, yl[5])
    c.hline(20, 28, 27, yl[3])
    c.set(20, 27, yl[5])
    c.rect(22, 23, 26, 25, cr[5])
    c.hline(23, 25, 24, bl[3])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c09-vending-school (32x48, 2x3, Class A)
# Classic sky-blue and white campus hallway canned-drink vending machine
# glowing with colorful cans and coin slot
# ---------------------------------------------------------------------------
def draw_vending_school() -> Image.Image:
    c = Canvas(32, 48)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    og = P["orange"]
    pk = P["pink"]
    cr = P["cream"]

    # Ground contact shadow
    c.rect(3, 45, 30, 46, ku[1])
    c.hline(4, 29, 47, ku[0])

    # --- Main Sky-Blue & White Cabinet (x=2..29, y=2..45, Class A strict vertical) ---
    c.rect(2, 2, 29, 45, nv[1])
    c.vline(2, 2, 44, bl[1])
    c.vline(29, 2, 44, nv[0])

    # 6px deep 3/4 Top Deck (y=2..7) + 1px front bevel (y=8) + 1px eave shadow (y=9)
    c.rect(3, 2, 28, 7, bl[4])
    c.hline(3, 28, 2, bl[2])
    c.rect(4, 3, 27, 6, bl[5])
    # Subtle recessed top service panel seam
    c.hline(7, 24, 4, bl[3])
    c.hline(3, 28, 8, wh[6])   # crisp 1px front bevel inside vertical cabinet walls
    c.hline(3, 28, 9, bl[2])   # overhang shadow

    # Front Facade: Sky-blue frame (x=3..28, y=10..43) with clean white center body
    c.rect(3, 10, 28, 43, bl[4])
    c.vline(3, 10, 43, bl[5])
    c.vline(28, 10, 43, bl[2])
    c.rect(5, 14, 21, 33, cw[5])

    # Top header banner (x=5..26, y=10..13): sky-blue & white wave logo
    c.rect(5, 10, 26, 13, bl[3])
    c.hline(6, 18, 11, wh[6])
    c.hline(8, 22, 12, gl[6])
    c.rect(23, 11, 25, 12, yl[4])  # sun/soy badge

    # --- Glowing Beverage Display Window (x=5..20, y=14..31) ---
    c.rect(5, 14, 20, 31, bl[1])
    c.rect(6, 15, 19, 30, cr[6])  # bright warm-white interior LED backlight
    # Subtle diagonal glass sheen
    c.set(7, 15, wh[6])
    c.set(6, 16, wh[6])

    # 3 shelves of colorful canned drinks & soy-milk packs!
    shelf_rows = [
        (16, [rd[3], bl[4], gr[3], yl[4], pk[4], og[4]]),
        (21, [bl[3], wh[5], yl[3], gr[4], rd[4], gl[4]]),
        (26, [cr[4], og[3], bl[4], pk[3], gr[3], rd[3]]),
    ]
    for sy, cans in shelf_rows:
        for idx, col in enumerate(cans):
            cx = 7 + idx * 2
            c.rect(cx, sy, cx + 1, sy + 2, col)
            c.set(cx, sy, wh[6])  # specular glint on can shoulder
        # White shelf bar + glowing button dots
        c.hline(6, 19, sy + 3, cw[3])
        for idx in range(6):
            cx = 7 + idx * 2
            c.set(cx, sy + 4, og[4] if idx % 2 == 0 else gl[5])

    # --- Right Payment & Control Column (x=22..27, y=14..33) ---
    c.rect(22, 14, 27, 33, cw[4])
    c.vline(22, 14, 33, cw[5])
    # Dark LED digital price readout
    c.rect(23, 15, 26, 17, ku[0])
    c.set(24, 16, gr[5])
    c.set(25, 16, gr[4])
    # Campus ID / transit card tap reader (yellow/blue pad)
    c.rect(23, 19, 26, 21, yl[4])
    c.rect(24, 20, 25, 20, wh[6])
    # Bill acceptor & chrome coin slot
    c.hline(23, 26, 23, ku[1])
    c.set(26, 25, st[5])  # coin slot
    c.set(26, 26, st[3])
    c.set(24, 25, rd[4])  # coin return lever
    # Coin return cup
    c.rect(23, 29, 25, 31, ku[1])
    c.hline(23, 25, 29, st[4])

    # --- Lower Sky-Blue Panel & Dispense Chute (y=34..43) ---
    c.rect(4, 34, 27, 43, bl[4])
    c.hline(4, 27, 34, wh[6])  # clean white accent trim stripe
    c.hline(4, 27, 35, bl[5])
    # Recessed dark dispense flap (x=6..20, y=37..42)
    c.rect(6, 37, 20, 42, ku[0])
    c.rect(7, 38, 19, 40, ku[2])
    c.hline(7, 19, 38, st[4])  # brushed metal push-flap bar
    # A chilled blue can visible at bottom of chute!
    c.rect(11, 41, 14, 41, bl[5])
    c.set(12, 41, wh[6])

    # Leveling feet & dark base (y=44..45)
    c.rect(3, 44, 28, 44, nv[0])
    c.rect(4, 45, 7, 45, ku[1])
    c.rect(24, 45, 27, 45, ku[1])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c09-copy-kiosk-campus (32x32, 2x2, Class A)
# Campus self-serve card-reader photocopier beside a neat stack of bound
# lecture course-packs
# ---------------------------------------------------------------------------
def draw_copy_kiosk_campus() -> Image.Image:
    c = Canvas(32, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]

    # Ground contact shadow
    c.rect(2, 29, 30, 30, ku[1])
    c.hline(3, 29, 31, ku[0])

    # --- Left-Main: Self-Serve Multifunction Photocopier (x=2..20, y=3..29, Class A) ---
    # Strictly vertical outer left (x=2) and right (x=20) walls
    c.rect(2, 3, 20, 29, ku[1])

    # 7px deep 3/4 Top ADF Document Feeder & Scanner Platen (y=3..9)
    c.rect(3, 3, 19, 9, cw[4])
    c.hline(3, 19, 3, cw[2])
    # Raised ADF feeder tray on top-left (x=4..13, y=3..7) with white paper loaded
    c.rect(4, 3, 13, 7, cw[5])
    c.rect(5, 4, 11, 6, wh[6])  # crisp white original sheet in feeder
    c.vline(12, 3, 7, st[3])    # feeder roller cover
    # Control panel & glowing touchscreen on front-right of top deck (x=14..19, y=6..9)
    c.rect(14, 6, 19, 9, ku[2])
    c.rect(15, 7, 17, 8, gl[5])  # glowing cyan screen
    c.set(18, 8, gr[5])          # green START button!

    # Crisp 1px front scanner lid bevel (y=10) + glowing green scan slit (y=11)
    c.hline(3, 19, 10, wh[6])
    c.hline(3, 19, 11, ku[1])
    c.hline(5, 13, 11, gr[5])    # green optical scan bar glow peeking through!

    # Recessed center output tray cavity (x=3..19, y=12..16)
    c.rect(3, 12, 19, 28, cw[4])
    c.vline(3, 12, 28, cw[5])
    c.vline(19, 12, 28, cw[2])
    c.rect(4, 12, 15, 16, ku[2])
    c.rect(5, 13, 14, 15, ku[1])
    # Freshly printed white pages resting in output catch tray!
    c.rect(5, 14, 12, 15, wh[6])
    c.hline(6, 11, 14, cw[4])

    # Front toner cover & twin paper cassette drawers (y=17..28)
    c.rect(4, 17, 18, 20, cw[5])
    c.hline(10, 13, 18, st[3])  # recessed latch
    # Paper Drawer 1 (A4)
    c.hline(3, 19, 21, st[2])
    c.rect(4, 22, 18, 24, cw[4])
    c.rect(5, 23, 7, 23, gr[4])  # A4 size badge
    c.hline(10, 13, 23, ku[3])   # handle
    # Paper Drawer 2 (B4/A3)
    c.hline(3, 19, 25, st[2])
    c.rect(4, 26, 18, 28, cw[4])
    c.rect(5, 27, 7, 27, bl[4])  # B4 size badge
    c.hline(10, 13, 27, ku[3])
    # Caster wheels at y=29
    c.rect(3, 29, 5, 29, ku[2])
    c.rect(17, 29, 19, 29, ku[2])

    # --- Right: Card-Reader Kiosk Side Counter & Bound Course-Packs (x=21..29, y=8..29) ---
    # Strictly vertical side counter (x=21..29, y=12..29, Class A)
    c.rect(21, 12, 29, 29, wd[1])
    # 5px 3/4 oak counter top (y=12..16)
    c.rect(22, 12, 28, 16, cd[4])
    c.hline(22, 28, 17, cd[6])  # front bevel inside vertical walls
    c.hline(22, 28, 18, wd[2])  # eave shadow

    # Upright Campus Card-Reader Payment Box on back-left of counter (x=21..24, y=7..14)
    c.rect(21, 7, 24, 14, ku[1])
    c.hline(21, 24, 7, st[4])
    c.rect(22, 8, 23, 9, gl[5])   # tiny LCD readout
    c.rect(22, 11, 23, 12, yl[4]) # NFC student-card tap zone
    c.set(22, 10, gr[5])          # READY LED

    # Neat stack of colorful spiral-bound lecture course-packs on counter (x=24..29, y=9..16)
    # Bottom pack (blue cover + white page block)
    c.rect(24, 14, 29, 15, wh[5])
    c.hline(24, 29, 13, bl[4])
    # Middle pack (coral-red cover)
    c.hline(24, 29, 12, wh[6])
    c.hline(24, 29, 11, rd[4])
    # Top pack (bright yellow cover with 3/4 face & black spiral binding along left!)
    c.rect(24, 8, 29, 10, yl[4])
    c.rect(25, 8, 28, 9, yl[5])
    c.rect(26, 9, 27, 9, wh[6])   # white title sticker on top course-pack
    for sy in (8, 10, 12, 14):
        c.set(24, sy, ku[1])      # spiral binding rings

    # Open storage cubby underneath holding blue-wrapped A4 paper reams (y=19..28)
    c.rect(22, 19, 28, 28, P["darkwood"][1])
    c.vline(21, 18, 29, cd[3])
    c.vline(29, 18, 29, wd[1])
    # Stacked blue-wrapped copy paper reams inside shelf
    c.rect(23, 21, 27, 23, bl[4])
    c.hline(24, 26, 22, wh[6])
    c.hline(22, 28, 24, cd[4])    # middle shelf plank
    c.rect(23, 25, 27, 27, bl[3])
    c.hline(24, 26, 26, wh[5])
    c.hline(21, 29, 28, cd[4])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c09-lost-found-box (32x32, 2x2, Class A)
# Open wooden school lost-and-found crate overflowing with umbrellas,
# a baseball cap, water bottle, and spectacles
# ---------------------------------------------------------------------------
def draw_lost_found_box() -> Image.Image:
    c = Canvas(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gl = P["glass"]
    st = P["steel"]
    ku = P["kuro"]

    # Ground contact shadow
    c.rect(3, 29, 29, 30, ku[1])
    c.hline(4, 28, 31, ku[0])

    # --- Open Wooden Lost-and-Found Crate (x=3..28, y=8..29, Class A) ---
    # Strictly vertical left (x=3) and right (x=28) outer walls
    c.rect(3, 8, 28, 29, wd[1])

    # 7px deep 3/4 Open Top Cavity (y=8..14)
    c.hline(3, 28, 8, cd[5])       # back wooden rim top highlight
    c.hline(4, 27, 9, wd[2])       # back inner wall
    c.rect(5, 10, 26, 14, dw[0])   # deep dark open interior
    c.vline(3, 8, 15, cd[5])       # left rim top
    c.vline(4, 9, 14, wd[2])
    c.vline(27, 9, 14, wd[2])
    c.vline(28, 8, 15, cd[4])      # right rim top

    # --- Overflowing Lost-and-Found School Props Inside Crate (y=2..14) ---
    # 1) Folded navy PE jersey/jacket tucked in back-center (x=11..20, y=9..14)
    c.rect(11, 10, 19, 14, nv[3])
    c.hline(12, 18, 10, nv[4])
    c.hline(11, 14, 12, wh[6])     # sporty white sleeve stripe

    # 2) Classic bright-yellow school umbrella on left with J-hook handle (x=5..10, y=2..14)
    # Curved wooden J-handle at top (y=2..5)
    c.hline(6, 8, 2, wd[3])
    c.set(7, 2, cd[5])
    c.set(5, 3, wd[3])
    c.set(5, 4, wd[2])
    c.vline(8, 3, 6, st[4])        # metal shaft
    # Furled bright yellow umbrella canopy
    c.rect(7, 6, 9, 14, yl[4])
    c.vline(7, 6, 14, yl[5])
    c.vline(9, 7, 14, yl[3])
    c.hline(7, 9, 10, yl[2])       # snap strap

    # 3) Sky-blue / clear vinyl umbrella leaning beside it (x=10..12, y=4..14)
    c.hline(10, 12, 4, wh[6])      # white plastic J-handle
    c.set(12, 5, wh[5])
    c.rect(10, 6, 11, 14, gl[5])
    c.vline(10, 6, 14, gl[6])

    # 4) Red & white sporty student baseball cap in center (x=12..18, y=7..13)
    c.rect(13, 8, 17, 12, rd[3])
    c.rect(14, 8, 16, 10, rd[4])
    c.set(15, 7, wh[6])            # top cap button
    c.rect(15, 9, 16, 11, wh[6])   # white front panel emblem
    # Curved cap visor pointing front-left
    c.hline(11, 15, 12, rd[4])
    c.hline(11, 14, 13, rd[2])

    # 5) Mint/teal stainless thermos water bottle on right (x=21..25, y=5..14)
    c.rect(22, 5, 24, 6, st[5])    # brushed steel lid
    c.hline(22, 24, 7, ku[2])      # seal ring
    c.rect(21, 8, 25, 14, tl[3])
    c.rect(22, 8, 23, 14, tl[5])   # cylindrical highlight
    c.vline(25, 8, 14, tl[1])

    # --- Front Crate Rim (y=15..16) + Overhang Shadow + Slatted Front Face (y=17..28) ---
    c.hline(4, 27, 15, cd[6])      # crisp 1px front rim top bevel inside vertical crate walls
    c.hline(4, 27, 16, cd[4])
    c.hline(4, 27, 17, wd[2])      # eave shadow

    # 6) Pair of round spectacles perched right on the front-right rim! (x=19..25, y=14..16)
    c.rect(19, 14, 21, 16, ku[1])
    c.set(20, 15, gl[6])           # left lens glint
    c.set(22, 15, ku[1])           # nose bridge
    c.rect(23, 14, 25, 16, ku[1])
    c.set(24, 15, gl[6])           # right lens glint

    # Horizontal cedar slats on front face (y=18..28)
    for py0 in (18, 22, 26):
        py1 = min(28, py0 + 2)
        c.rect(4, py0, 27, py1, cd[4])
        c.hline(4, 27, py0, cd[5])
        if py1 + 1 <= 28:
            c.hline(4, 27, py1 + 1, wd[2])  # plank gap

    # Corner dark-steel brackets for sturdy school crate craft
    for bx in (4, 27):
        for by in (18, 27):
            c.set(bx, by, st[2])
            c.set(bx, by + 1, st[1])

    # Cream painted wooden "LOST & FOUND" plaque centered on front (x=8..23, y=19..26)
    c.outline_rect(8, 19, 23, 26, cr[5], wd[2])
    c.hline(9, 22, 20, cr[6])
    # Bold navy question-mark '?' badge on left of sign + neat text bars on right
    c.hline(10, 12, 21, nv[3])
    c.set(12, 22, nv[3])
    c.set(11, 23, nv[3])
    c.set(11, 25, rd[3])  # red dot of '?'
    c.hline(14, 21, 21, nv[3])
    c.hline(14, 20, 23, wd[3])
    c.hline(14, 19, 25, wd[3])

    return c.img


SPRITES = [
    ("mo2k-c09-dorm-bunk-desk", "3x3 Class A", draw_dorm_bunk_desk),
    ("mo2k-c09-dorm-wardrobe-2p", "2x3 Class A", draw_dorm_wardrobe_2p),
    ("mo2k-c09-study-lamp-stack", "2x1 Class C", draw_study_lamp_stack),
    ("mo2k-c09-backpack-pile", "2x1 Class C", draw_backpack_pile),
    ("mo2k-c09-recycle-bin-sch", "3x2 Class A", draw_recycle_bin_sch),
    ("mo2k-c09-grad-cap-scroll", "2x2 Class A", draw_grad_cap_scroll),
    ("mo2k-c09-globe-atlas-stand", "2x2 Class C", draw_globe_atlas_stand),
    ("mo2k-c09-vending-school", "2x3 Class A", draw_vending_school),
    ("mo2k-c09-copy-kiosk-campus", "2x2 Class A", draw_copy_kiosk_campus),
    ("mo2k-c09-lost-found-box", "2x2 Class A", draw_lost_found_box),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 260
    pad = 20
    header_h = 46

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b10 (Dorm, Club, Stationery & Campus Props 10) [4x QA Sheet | fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card background with subtle checker pattern inside sprite viewport
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 8],
            fill=(46, 44, 62, 255),
            outline=(84, 76, 104, 255),
        )

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        vx = cx0 + (cell_w - up.width) // 2
        vy = cy0 + 18 + (192 - up.height) // 2

        # Checker backdrop behind sprite bounds
        for ty in range(0, up.height, 8):
            for tx in range(0, up.width, 8):
                ccol = (62, 60, 80, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (52, 50, 68, 255)
                draw.rectangle(
                    [vx + tx, vy + ty, min(vx + up.width - 1, vx + tx + 7), min(vy + up.height - 1, vy + ty + 7)],
                    fill=ccol,
                )

        sheet.alpha_composite(up, (vx, vy))

        short_id = sid.replace("mo2k-c09-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 44), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 28),
            f"{img.width}x{img.height}px ({meta})",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for sid, meta, fn in SPRITES:
        img = fn()
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, meta, img))
    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
