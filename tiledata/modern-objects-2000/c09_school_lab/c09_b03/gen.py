#!/usr/bin/env python3
"""
Generator for Modern Objects 2000 - Batch c09_b03:
도서관 서가·열람실·대출데스크 10종 (Library Bookshelves, Reading Room & Circulation Desk)

Style: object-gen-v2 blank-slate 1-Pass, 100% locked to fable-city.json,
strict 3/4 orthographic Form-Class A/B/C physical-depth rules, binary alpha, zero #000000.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            allowed.add(rgb)
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)


def draw_wood_deck(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[tuple[int, int, int, int]],
    seed: int = 0,
) -> None:
    """Draw a rich 3/4 flat wood top plane with subtle plank grain, top-left lighting, and front bevel."""
    out_c = ramp[0]
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, (y1 - y0))
        base = ramp[5] if t < 0.45 else ramp[4]
        for x in range(x0, x1 + 1):
            col = base
            if x > x1 - 4:
                col = ramp[4] if base == ramp[5] else ramp[3]
            elif x < x0 + 4 and y < y0 + 3:
                col = ramp[6] if len(ramp) > 6 else ramp[5]
            c.set(x, y, col)
    for gy in range(y0 + 2, y1 - 1, 2):
        gx = x0 + 3 + ((gy * 7 + seed * 5) % max(4, (x1 - x0 - 10)))
        c.hline(gx, min(x1 - 3, gx + 4), gy, ramp[3])
        if len(ramp) > 6 and gy + 1 < y1:
            c.hline(gx + 1, min(x1 - 3, gx + 3), gy - 1, ramp[6])
    c.hline(x0, x1, y0, out_c)
    c.vline(x0, y0, y1, out_c)
    c.vline(x1, y0, y1, out_c)
    lip = ramp[6] if len(ramp) > 6 else ramp[5]
    c.hline(x0 + 1, x1 - 1, y1, lip)
    c.set(x1 - 1, y1, ramp[4])


def draw_book_row(
    c: Canvas,
    x0: int,
    x1: int,
    y_bottom: int,
    max_h: int,
    specs: list[tuple[str, int, int, bool]],
    show_page_top: bool = True,
) -> None:
    """
    Draw upright books standing on y_bottom.
    specs: list of (ramp_name, width, height_delta, has_label)
    """
    x = x0
    idx = 0
    while x <= x1 and idx < len(specs):
        rname, bw, dh, has_lbl = specs[idx]
        idx += 1
        if x + bw - 1 > x1:
            bw = x1 - x + 1
        if bw <= 0:
            break
        bh = max(4, max_h - dh)
        yt = y_bottom - bh + 1
        rmp = R[rname]
        hi = rmp[min(4, len(rmp) - 1)]
        mid = rmp[min(3, len(rmp) - 1)]
        sh = rmp[min(1, len(rmp) - 1)]
        for bx in range(x, x + bw):
            col = hi if (bx == x and bw >= 2) else (sh if bx == x + bw - 1 and bw >= 3 else mid)
            if bw == 2 and bx == x + 1:
                col = rmp[min(2, len(rmp) - 1)]
            c.vline(bx, yt, y_bottom, col)
        if show_page_top and bh >= 5:
            c.hline(x, x + max(0, bw - 2), yt, R["cream"][5])
            if bw >= 3:
                c.set(x + bw - 1, yt, mid)
        if has_lbl and bh >= 5:
            ly = y_bottom - 1
            c.set(x, ly, R["white"][5])
            if bw >= 3:
                c.set(x + 1, ly, R["white"][4])
        elif bh >= 6:
            c.set(x, yt + 2, R["yellow"][4])
        x += bw


# ==============================================================================
# 1. mo2k-c09-lib-bookshelf-tall (3x3 = 48x48, Class A)
# ==============================================================================
def gen_bookshelf_tall() -> Image.Image:
    c = Canvas(48, 48)
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]

    # Ground contact shadow
    c.hline(4, 45, 46, R["pavement"][0])
    c.hline(5, 44, 47, R["kuro"][0])
    c.rect(45, 41, 46, 46, R["pavement"][0])

    # Strictly vertical outer oak cabinet body (x=3..44, y=2..45)
    # 7px flat top deck (y=2..8) -> Class A
    draw_wood_deck(c, 3, 2, 44, 8, ced, seed=1)
    c.hline(3, 44, 9, wd[0])
    c.hline(4, 43, 10, wd[2])

    # Main front body fill
    c.rect(3, 10, 44, 45, ced[3])
    c.vline(3, 9, 45, ced[0])
    c.vline(44, 9, 45, wd[0])

    # Left stile (x=4..6), center mullion (x=24..25), right stile (x=42..43)
    c.rect(4, 10, 6, 43, ced[4])
    c.vline(6, 10, 43, wd[2])
    c.rect(24, 10, 25, 43, ced[4])
    c.vline(25, 10, 43, ced[3])
    c.rect(42, 10, 43, 43, ced[3])
    c.vline(42, 10, 43, ced[4])

    # 4 recessed book bays (left bay x=7..23, right bay x=26..41)
    shelf_tiers = [
        (11, 17),  # Tier 1 (000-200 Blue/Navy/Cream)
        (19, 25),  # Tier 2 (300-500 Green/Teal/Yellow)
        (27, 33),  # Tier 3 (600-800 Red/Maple/Orange)
        (35, 42),  # Tier 4 (900 History/Folios/Archival)
    ]

    tier_books_left = [
        [("navy", 3, 1, True), ("blue", 2, 0, True), ("navy", 2, 1, False), ("cream", 3, 0, True), ("blue", 3, 1, True), ("teal", 2, 2, True), ("navy", 2, 0, True)],
        [("green", 2, 1, True), ("midori", 3, 0, True), ("teal", 2, 1, True), ("yellow", 2, 2, False), ("green", 3, 0, True), ("foliage", 2, 1, True), ("teal", 3, 0, True)],
        [("maple", 3, 0, True), ("red", 2, 1, True), ("aka", 3, 1, False), ("orange", 2, 0, True), ("brick", 3, 1, True), ("red", 2, 2, True), ("cream", 2, 0, True)],
        [("cha", 3, 0, True), ("wood", 3, 1, False), ("navy", 3, 0, True), ("maple", 3, 0, True), ("straw", 2, 1, True), ("cedar", 3, 0, True)],
    ]
    tier_books_right = [
        [("blue", 2, 1, True), ("glass", 2, 2, True), ("navy", 3, 0, True), ("white", 2, 1, False), ("blue", 3, 0, True), ("navy", 2, 1, True), ("teal", 2, 1, True)],
        [("teal", 3, 0, True), ("green", 2, 1, True), ("straw", 2, 0, True), ("midori", 3, 1, False), ("green", 2, 2, True), ("yellow", 2, 1, True)],
        [("orange", 2, 1, True), ("red", 3, 0, True), ("pink", 2, 2, True), ("maple", 3, 0, True), ("brick", 2, 1, False), ("red", 2, 0, True), ("yellow", 2, 1, True)],
        [("navy", 3, 0, True), ("brick", 3, 0, True), ("cream", 2, 1, True), ("green", 3, 0, True)],
    ]

    for ti, (yt, yb) in enumerate(shelf_tiers):
        c.rect(7, yt, 23, yb, dwd[0])
        c.hline(7, 23, yt, dwd[1])
        c.rect(26, yt, 41, yb, dwd[0])
        c.hline(26, 41, yt, dwd[1])

        max_h = yb - yt
        draw_book_row(c, 7, 23, yb, max_h, tier_books_left[ti], show_page_top=True)
        draw_book_row(c, 26, 41, yb, max_h, tier_books_right[ti], show_page_top=True)

        if ti == 1:
            c.vline(40, yb - 3, yb, R["steel"][4])
            c.hline(39, 41, yb, R["steel"][3])
        if ti == 3:
            c.set(37, yb - 4, R["yellow"][4])
            c.set(38, yb - 3, R["yellow"][4])
            c.set(38, yb - 2, R["yellow"][3])
            c.set(39, yb - 1, R["yellow"][3])
            c.set(39, yb, R["yellow"][2])
            c.vline(40, yb - 3, yb, R["steel"][5])

        sy = yb + 1
        c.hline(7, 23, sy, ced[5])
        c.set(11, sy, ced[4])
        c.set(19, sy, ced[4])
        c.hline(26, 41, sy, ced[5])
        c.set(29, sy, ced[4])
        c.set(38, sy, ced[4])
        c.hline(14, 16, sy, R["white"][5])
        c.hline(32, 34, sy, R["white"][5])

    # Brushed-steel Dewey range sign plate cleanly fitted on front-left stile (x=3..6, y=13..22)
    c.box(3, 13, 6, 22, R["steel"][5], R["steel"][1])
    c.hline(4, 5, 14, R["navy"][2])
    c.hline(4, 5, 15, R["navy"][2])
    c.set(4, 14, R["yellow"][4])
    c.hline(4, 5, 17, R["white"][6])
    c.hline(4, 5, 19, R["steel"][2])
    c.hline(4, 5, 20, R["white"][5])

    # Solid oak plinth kickbase (y=44..45)
    c.hline(4, 43, 44, wd[3])
    c.hline(3, 44, 45, wd[0])
    return c.im


# ==============================================================================
# 2. mo2k-c09-lib-reading-table (4x2 = 64x32, Class A)
# ==============================================================================
def gen_reading_table() -> Image.Image:
    c = Canvas(64, 32)
    ced = R["cedar"]
    wd = R["wood"]
    grn = R["green"]
    yel = R["yellow"]

    # Ground contact shadow under table & 4 chairs
    c.rect(5, 27, 60, 30, R["pavement"][0])
    c.hline(7, 58, 30, R["kuro"][0])

    # 2 Rear south-facing wooden chairs tucked behind table (y=1..6, x=13..23 & x=40..50)
    for cx in (13, 40):
        c.box(cx, 1, cx + 10, 5, wd[4], wd[0])
        c.hline(cx + 1, cx + 9, 2, ced[5])  # top backrest rail
        for sx in (cx + 3, cx + 5, cx + 7):
            c.vline(sx, 3, 4, wd[1])
        c.hline(cx + 1, cx + 9, 5, grn[2])  # glimpse of green padded seat behind table edge

    # Wide rectangular oak tabletop (x=4..59, y=6..19 -> 14px deep 3/4 top deck! Strictly vertical outer edges!)
    draw_wood_deck(c, 4, 6, 59, 19, ced, seed=3)
    # Front apron thickness (y=20..21)
    c.hline(4, 59, 20, wd[3])
    c.hline(4, 59, 21, wd[0])
    c.vline(4, 6, 21, ced[0])
    c.vline(59, 6, 21, wd[0])

    # Table corner legs (front legs x=5..7 & x=56..58, y=22..29; rear legs in shadow x=9..10 & x=53..54, y=22..26)
    for lx in (5, 56):
        c.rect(lx, 22, lx + 2, 29, wd[3])
        c.vline(lx, 22, 29, wd[0])
        c.vline(lx + 1, 22, 28, ced[4])
        c.vline(lx + 2, 22, 29, wd[0])
    for rlx in (9, 53):
        c.rect(rlx, 22, rlx + 1, 26, wd[1])

    # Warm pools of light cast on tabletop under the twin banker lamps
    for lx in (17, 39):
        c.rect(lx, 12, lx + 8, 16, ced[6])
        c.hline(lx + 1, lx + 7, 17, ced[5])

    # Center raised oak divider rail running across table (x=6..57, y=11..13)
    c.hline(6, 57, 11, ced[6])
    c.hline(6, 57, 12, wd[4])
    c.hline(6, 57, 13, wd[1])
    for bx in (7, 31, 56):
        c.vline(bx, 11, 13, yel[4])

    # Back-side study books peeking above divider (y=7..10)
    c.rect(15, 8, 21, 10, R["white"][5])
    c.vline(18, 8, 10, R["steel"][3])
    c.hline(15, 21, 7, R["navy"][2])

    c.rect(42, 8, 47, 10, R["maple"][3])
    c.hline(43, 46, 9, R["white"][5])

    # Twin Iconic Green Banker Lamps mounted along center divider (x=18..24 & x=40..46)
    for lx in (18, 40):
        c.hline(lx + 2, lx + 4, 13, yel[3])
        c.set(lx + 3, 12, yel[4])
        c.hline(lx + 1, lx + 5, 8, grn[1])
        c.hline(lx, lx + 6, 9, grn[4])
        c.hline(lx + 1, lx + 4, 9, grn[5])
        c.hline(lx, lx + 6, 10, grn[3])
        c.hline(lx, lx + 6, 11, grn[2])
        c.set(lx, 9, yel[4])
        c.set(lx + 6, 9, yel[3])
        c.hline(lx + 2, lx + 4, 11, yel[5])

    # Front-left open reference tome on desk (x=8..16, y=14..18)
    c.rect(8, 14, 16, 18, R["maple"][2])
    c.rect(9, 14, 15, 17, R["white"][6])
    c.vline(12, 14, 17, R["white"][3])
    c.hline(10, 11, 15, R["steel"][3])
    c.hline(13, 14, 15, R["steel"][3])
    c.hline(10, 11, 16, R["blue"][3])
    c.set(12, 18, R["red"][3])

    # Center stack of 2 reference books (x=28..34, y=14..18)
    c.box(28, 14, 34, 17, R["navy"][3], R["navy"][1])
    c.hline(29, 33, 15, R["navy"][4])
    c.set(30, 15, yel[4])
    c.hline(29, 33, 17, R["white"][5])
    c.hline(28, 34, 18, R["navy"][0])

    # Front-right open notebook + brass pen (x=47..55, y=14..18)
    c.rect(47, 14, 53, 17, R["white"][6])
    c.vline(50, 14, 17, R["coolwhite"][2])
    c.hline(48, 49, 15, R["blue"][4])
    c.hline(51, 52, 16, R["steel"][3])
    c.vline(55, 15, 17, yel[4])

    # 2 Front north-facing wooden chairs tucked at front of table (x=13..23 & x=40..50):
    # True 3/4 anatomy: green leather seat pad visible at y=19..21 in front of backrest (y=21..26), legs y=26..30!
    for cx in (13, 40):
        # Green leather padded seat peeking forward toward the table
        c.box(cx + 1, 19, cx + 9, 22, grn[3], wd[0])
        c.hline(cx + 2, cx + 8, 20, grn[4])
        # Wooden backrest closest to viewer (y=21..26)
        c.box(cx, 21, cx + 10, 26, wd[4], wd[0])
        c.hline(cx + 1, cx + 9, 22, ced[5])  # backrest top rail thickness
        # Open vertical slats showing dark recess / cushion hint
        for sx in (cx + 3, cx + 5, cx + 7):
            c.vline(sx, 23, 25, grn[1])
        for px_s in (cx + 2, cx + 4, cx + 6, cx + 8):
            c.vline(px_s, 23, 25, ced[3])
        # Rear & side chair legs (y=26..30)
        c.rect(cx, 26, cx + 1, 30, wd[2])
        c.vline(cx, 26, 30, wd[0])
        c.rect(cx + 9, 26, cx + 10, 30, wd[2])
        c.vline(cx + 10, 26, 30, wd[0])

    return c.im


# ==============================================================================
# 3. mo2k-c09-lib-carrel-booth (2x2 = 32x32, Class A)
# ==============================================================================
def gen_carrel_booth() -> Image.Image:
    c = Canvas(32, 32)
    birch = R["cha"]
    crm = R["cream"]
    wd = R["wood"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, R["pavement"][0])
    c.hline(5, 28, 30, R["kuro"][0])

    # Strictly vertical birch privacy side walls (x=3..28, y=2..29) -> zero protruding side walls!
    # Clean 6px top roof deck of the upper book hutch (y=2..7, x=3..28) -> Class A!
    draw_wood_deck(c, 3, 2, 28, 7, birch, seed=5)
    c.hline(3, 28, 8, birch[1])

    # Side privacy partition wings (x=3..5 and x=26..28, y=8..29)
    c.rect(3, 8, 5, 29, birch[5])
    c.vline(3, 2, 29, birch[0])
    c.vline(4, 8, 22, crm[5])
    c.vline(5, 8, 29, birch[2])

    c.rect(26, 8, 28, 29, birch[4])
    c.vline(26, 8, 29, birch[2])
    c.vline(27, 8, 22, birch[6])
    c.vline(28, 2, 29, birch[0])

    # Upper book hutch compartment (x=6..25, y=9..14)
    c.rect(6, 9, 25, 14, R["darkwood"][0])
    c.hline(6, 25, 9, birch[1])
    hutch_books = [
        ("red", 3, 0, True),
        ("navy", 2, 1, True),
        ("teal", 3, 0, False),
        ("orange", 2, 1, True),
        ("blue", 3, 0, True),
    ]
    draw_book_row(c, 7, 19, 14, 5, hutch_books, show_page_top=True)
    c.rect(21, 11, 24, 14, R["navy"][3])
    c.hline(21, 24, 12, R["white"][5])

    # Hutch shelf plank (y=15) + glowing warm LED strip light underneath (y=16)!
    c.hline(6, 25, 15, birch[5])
    c.hline(7, 24, 16, R["yellow"][5])
    c.set(6, 16, birch[3])
    c.set(25, 16, birch[3])

    # Deep warm honey-birch study desk surface (x=6..25, y=17..22 -> high contrast for white workbook & tumbler!)
    c.rect(6, 17, 25, 22, birch[6])
    c.hline(7, 24, 17, crm[5])   # warm LED light wash along rear of desk
    c.hline(6, 25, 21, birch[5])
    c.hline(6, 25, 22, crm[5])   # front desk bevel highlight
    c.hline(5, 26, 23, birch[2]) # desk apron shadow

    # Crisp open white workbook on center-left of desk (x=7..16, y=18..21)
    c.rect(7, 18, 16, 21, R["navy"][2])
    c.rect(8, 18, 15, 21, R["white"][6])
    c.vline(11, 18, 21, R["coolwhite"][2])  # center page gutter
    c.hline(9, 10, 19, R["blue"][4])
    c.hline(12, 14, 19, R["steel"][3])
    c.hline(9, 10, 20, R["yellow"][4])      # yellow highlighter line
    c.hline(12, 14, 20, R["steel"][3])
    # Orange pen next to workbook
    c.vline(18, 19, 21, R["orange"][3])

    # Sleek insulated stainless/mint coffee tumbler on right of desk (x=21..23, y=17..21)
    c.rect(21, 18, 23, 21, R["teal"][2])
    c.vline(21, 18, 21, R["teal"][4])
    c.vline(23, 18, 21, R["teal"][0])
    c.hline(21, 23, 17, R["steel"][6])  # bright steel lid
    c.set(23, 17, R["steel"][4])

    # Under-desk legroom shadow (x=6..25, y=24..28)
    c.rect(6, 24, 25, 28, R["kuro"][1])

    # True 3/4 north-facing tucked study chair (x=10..21):
    # Navy cushioned seat peeking at y=21..23 in front of oak/birch backrest (y=23..27) + legs y=27..30
    c.box(11, 21, 20, 23, R["navy"][3], R["navy"][0])
    c.hline(12, 19, 22, R["navy"][4])
    c.box(10, 23, 21, 27, wd[4], wd[0])
    c.hline(11, 20, 24, birch[6])
    c.hline(12, 19, 25, wd[3])
    c.vline(11, 27, 30, R["steel"][2])
    c.vline(20, 27, 30, R["steel"][2])
    c.vline(15, 27, 30, R["steel"][1])

    return c.im


# ==============================================================================
# 4. mo2k-c09-lib-circulation-d (4x2 = 64x32, Class B)
# ==============================================================================
def gen_circulation_desk() -> Image.Image:
    c = Canvas(64, 32)
    ced = R["cedar"]
    wd = R["wood"]
    kuro = R["kuro"]

    # Ground contact shadow
    c.hline(3, 62, 30, R["pavement"][0])
    c.hline(4, 61, 31, kuro[0])
    c.rect(61, 25, 62, 30, R["pavement"][0])

    # Deep warm-oak circulation counter top (x=2..60, y=7..14 -> 8px deep 3/4 counter deck!)
    draw_wood_deck(c, 2, 7, 60, 14, ced, seed=7)
    # Inlaid cream/birch transaction blotter mat
    c.box(19, 9, 44, 13, R["cream"][5], wd[3])

    # Overhang eave shadow (y=15)
    c.hline(2, 60, 15, wd[0])

    # Front oak architectural paneled facade (x=3..59, y=16..29)
    c.rect(3, 16, 59, 29, ced[3])
    c.vline(2, 7, 15, ced[0])
    c.vline(60, 7, 15, wd[0])
    c.vline(3, 16, 29, ced[0])
    c.vline(59, 16, 29, wd[0])

    for px in (4, 20, 41, 57):
        c.rect(px, 16, px + 1, 27, ced[4])
        c.vline(px, 16, 27, ced[5])

    for x0, x1 in ((7, 18), (23, 39), (44, 55)):
        c.box(x0, 17, x1, 26, wd[4], wd[2])
        c.hline(x0 + 1, x1 - 1, 26, ced[4])

    # Center welcoming "LOAN / INFO" navy & brass circulation plaque (x=25..37, y=18..24)
    c.box(25, 18, 37, 24, R["navy"][2], R["yellow"][3])
    c.hline(26, 36, 19, R["navy"][3])
    c.rect(27, 20, 29, 22, R["white"][6])
    c.vline(28, 20, 22, R["navy"][2])
    c.hline(31, 35, 20, R["yellow"][5])
    c.hline(31, 34, 22, R["white"][5])

    # Dark recessed toe-kick plinth (y=28..29)
    c.hline(4, 58, 28, kuro[1])
    c.hline(3, 59, 29, wd[0])

    # --- Countertop Props (Class B: physically slim 1-2px flatscreen monitor!) ---
    # 1) Left: Stack of 3 returned hardcover books (x=6..15, y=4..12)
    c.rect(6, 10, 15, 12, R["green"][2])
    c.hline(7, 14, 11, R["white"][5])
    c.hline(6, 15, 12, R["green"][0])

    c.rect(7, 7, 15, 9, R["navy"][3])
    c.hline(8, 14, 8, R["cream"][5])

    c.box(6, 4, 14, 7, R["red"][3], R["red"][0])
    c.hline(7, 13, 5, R["red"][4])
    c.set(9, 5, R["yellow"][4])
    c.hline(7, 13, 7, R["white"][6])

    # 2) Center: Slim librarian LCD monitor (x=23..35, y=2..11) — STRICTLY 1-2px slim flatscreen bezel!
    c.hline(27, 31, 11, R["steel"][3])
    c.vline(29, 9, 11, R["steel"][4])
    c.hline(23, 35, 2, kuro[5])
    c.box(23, 3, 35, 9, kuro[2], kuro[0])
    c.hline(24, 34, 4, kuro[3])
    c.rect(28, 5, 30, 8, R["steel"][3])
    c.set(33, 8, R["green"][4])

    # 3) Gooseneck barcode scanner scanning a patron library card/slip (x=37..43, y=5..12)
    c.rect(36, 10, 39, 12, R["white"][6])  # library card under scanner
    c.hline(37, 39, 11, R["red"][4])       # glowing red laser scan line across card!
    c.hline(40, 43, 12, kuro[1])           # scanner cradle base
    c.vline(42, 7, 11, kuro[2])            # gooseneck stem
    c.hline(38, 42, 6, kuro[3])            # scanner head
    c.hline(38, 41, 5, kuro[5])            # 1px top highlight
    c.set(38, 7, R["red"][4])

    # 4) Right: Tabletop "RETURN" acrylic & brass sign + pen cup (x=48..57)
    c.hline(48, 54, 12, R["yellow"][3])
    c.box(48, 6, 54, 11, R["teal"][2], R["teal"][0])
    c.hline(49, 53, 6, R["teal"][4])
    c.hline(49, 53, 8, R["white"][6])
    c.hline(50, 52, 10, R["yellow"][5])

    c.rect(56, 9, 57, 12, wd[2])
    c.set(56, 7, R["blue"][4])
    c.set(57, 8, R["red"][4])

    return c.im


# ==============================================================================
# 5. mo2k-c09-lib-self-checkout (2x3 = 32x48, Class B)
# ==============================================================================
def gen_self_checkout() -> Image.Image:
    c = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    ced = R["cedar"]
    kuro = R["kuro"]

    # Ground contact shadow
    c.hline(6, 27, 46, R["pavement"][0])
    c.hline(7, 26, 47, kuro[0])
    c.rect(26, 41, 27, 46, R["pavement"][0])

    # --- Upper Slim Touchscreen Module (x=7..24, y=3..19) — Class B 2px slim top! ---
    c.hline(7, 24, 3, cw[1])
    c.hline(8, 23, 4, wh[6])
    c.box(7, 5, 24, 19, kuro[1], kuro[0])
    c.vline(7, 4, 19, cw[1])
    c.vline(24, 4, 19, kuro[0])
    # Glowing Self-Checkout Touchscreen UI (x=9..22, y=6..17)
    c.rect(9, 6, 22, 17, wh[6])
    c.rect(9, 6, 22, 8, R["navy"][3])
    c.hline(10, 16, 7, wh[6])
    c.set(21, 7, R["green"][4])
    c.rect(10, 10, 14, 14, R["blue"][4])
    c.vline(12, 10, 14, wh[6])
    c.rect(16, 10, 21, 12, R["green"][3])
    c.hline(17, 20, 11, wh[6])
    c.rect(10, 15, 21, 16, R["teal"][3])

    # Sleek white-and-oak neck connecting screen to scanner deck (x=6..25, y=19..20)
    c.vline(6, 18, 20, cw[3])
    c.vline(25, 18, 20, cw[1])
    c.hline(7, 24, 20, ced[3])

    # --- Lower Deep RFID Scanner Counter & White-and-Oak Pedestal (x=5..26, y=21..45) ---
    # 7px deep 3/4 horizontal scanner shelf/counter (y=21..27) -> Class B deep lower base!
    draw_wood_deck(c, 5, 21, 26, 27, ced, seed=9)

    # Recessed glowing RFID flatbed book scanner pad (x=7..19, y=22..26)
    c.box(7, 22, 19, 26, cw[5], R["glass"][4])
    c.hline(8, 18, 22, R["glass"][6])
    # Crimson library book with white barcode label lying flat on RFID pad
    c.rect(9, 23, 16, 25, R["red"][3])
    c.hline(10, 15, 23, R["red"][4])
    c.hline(13, 14, 24, wh[6])        # white RFID/barcode sticker on book cover
    c.set(17, 24, R["green"][4])      # green scan confirmation LED on pad
    c.hline(10, 15, 25, wh[6])

    # Receipt printer slot on right of deck (x=21..24, y=23..26) with white paper receipt sticking out!
    c.rect(21, 23, 24, 24, kuro[1])
    c.rect(22, 24, 23, 26, wh[6])
    c.set(22, 25, cw[3])

    # Overhang eave shadow under counter lip (y=28)
    c.hline(5, 26, 28, cw[1])

    # Sleek white-and-oak vertical pedestal front (x=5..26, y=29..45)
    c.rect(5, 29, 26, 43, wh[5])
    c.vline(5, 28, 45, cw[0])
    c.vline(6, 29, 43, wh[6])
    c.rect(23, 29, 25, 43, cw[3])
    c.vline(26, 28, 45, cw[0])

    # Warm lower oak accent panel (x=7..24, y=39..43)
    c.rect(7, 39, 24, 43, ced[4])
    c.hline(7, 24, 39, ced[5])
    c.hline(7, 24, 43, R["wood"][2])

    # Front RFID student-ID tap reader pad (x=12..19, y=31..36)
    c.box(12, 31, 19, 36, cw[4], cw[1])
    c.hline(14, 17, 32, R["green"][4])
    c.hline(14, 17, 34, R["blue"][3])

    # Recessed dark steel kick-plinth (y=44..45)
    c.hline(6, 25, 44, R["steel"][2])
    c.hline(5, 26, 45, R["steel"][0])

    return c.im


# ==============================================================================
# 6. mo2k-c09-lib-book-cart (2x2 = 32x32, Class C)
# ==============================================================================
def gen_book_cart() -> Image.Image:
    c = Canvas(32, 32)
    grn = R["green"]
    mid = R["midori"]
    st = R["steel"]
    kuro = R["kuro"]

    # Ground contact shadow connecting casters
    c.hline(5, 27, 29, R["pavement"][0])
    c.hline(6, 26, 30, kuro[0])

    # Rear casters (higher & darker for 3/4 depth offset: y=25..28)
    for rx in (8, 22):
        c.vline(rx, 25, 26, st[2])
        c.rect(rx, 27, rx + 1, 28, kuro[1])

    # Forest-green tubular steel side uprights & arched push handles (x=3..5 & x=26..28, y=3..26)
    c.rect(4, 4, 5, 26, grn[2])
    c.vline(3, 5, 26, grn[0])
    c.vline(4, 4, 25, grn[4])
    c.hline(4, 6, 3, grn[3])
    c.set(3, 4, grn[1])

    c.rect(26, 4, 27, 26, grn[2])
    c.vline(28, 5, 26, grn[0])
    c.vline(26, 4, 25, grn[3])
    c.hline(25, 27, 3, grn[3])
    c.set(28, 4, grn[0])

    # Top tray back guard rail & recessed steel trough interior (x=6..25, y=4..6)
    c.hline(6, 25, 4, mid[3])
    c.hline(6, 25, 5, grn[1])
    c.rect(6, 6, 25, 12, grn[0])
    c.vline(25, 6, 12, mid[1])  # visible inner right wall of top metal book trough

    # --- Tier 1 (Top shelf: y=6..12) — neatly packed upright + tilted hardcovers ---
    top_books = [
        ("maple", 3, 0, True),
        ("navy", 2, 1, True),
        ("yellow", 2, 0, False),
        ("blue", 3, 0, True),
        ("cream", 2, 1, True),
        ("red", 2, 0, True),
    ]
    draw_book_row(c, 6, 19, 12, 7, top_books, show_page_top=True)
    for dy in range(6):
        bx = 20 + (dy // 2)
        c.set(bx, 7 + dy, R["teal"][4] if dy > 0 else R["cream"][5])
        c.set(bx + 1, 7 + dy, R["teal"][2] if dy > 0 else R["cream"][5])
        if dy > 1:
            c.set(bx + 2, 7 + dy, R["orange"][4])
    # Thin 2px green steel shelf lip (y=13..14)
    c.hline(5, 26, 13, grn[4])
    c.hline(5, 26, 14, grn[1])

    # --- Tier 2 (Middle shelf: y=15..19) ---
    c.rect(6, 15, 25, 19, kuro[0])
    mid_books = [
        ("blue", 2, 0, True),
        ("green", 2, 1, False),
        ("brick", 3, 0, True),
        ("cream", 2, 0, True),
        ("navy", 3, 1, True),
        ("pink", 2, 0, True),
        ("cha", 3, 0, True),
    ]
    draw_book_row(c, 8, 25, 19, 5, mid_books, show_page_top=False)
    c.set(7, 16, R["red"][4])
    c.set(7, 17, R["red"][3])
    c.set(6, 18, R["red"][3])
    c.set(6, 19, R["red"][2])
    c.hline(5, 26, 20, grn[3])
    c.hline(5, 26, 21, grn[1])

    # --- Tier 3 (Bottom shelf: y=22..25) — flat horizontal stacks ---
    c.rect(6, 22, 25, 25, kuro[0])
    c.hline(7, 14, 22, R["navy"][3])
    c.hline(7, 14, 23, R["white"][5])
    c.hline(7, 14, 24, R["maple"][3])
    c.hline(7, 14, 25, R["cream"][5])

    c.hline(16, 24, 23, R["cha"][4])
    c.hline(16, 24, 24, R["white"][5])
    c.hline(16, 24, 25, R["blue"][2])
    c.hline(4, 27, 26, grn[3])
    c.set(3, 26, grn[0])
    c.set(28, 26, grn[0])

    # Front swivel casters (x=5..6 & x=24..25, y=27..30)
    for fx in (5, 24):
        c.hline(fx, fx + 1, 27, st[5])
        c.rect(fx, 28, fx + 1, 30, kuro[2])
        c.set(fx, 29, st[4])
        c.set(fx + 1, 30, kuro[0])

    return c.im


# ==============================================================================
# 7. mo2k-c09-lib-book-drop (2x2 = 32x32, Class A)
# ==============================================================================
def gen_book_drop() -> Image.Image:
    c = Canvas(32, 32)
    nv = R["navy"]
    st = R["steel"]
    wh = R["white"]

    # Ground contact shadow
    c.hline(6, 27, 30, R["pavement"][0])
    c.hline(7, 26, 31, R["kuro"][0])
    c.rect(26, 25, 28, 30, R["pavement"][0])

    # Strictly vertical outer steel body (x=5..26, y=2..29)
    # Clean 7px top weather-hood deck (y=2..8) -> Class A!
    for y in range(2, 9):
        col = nv[4] if y <= 5 else nv[3]
        for x in range(5, 27):
            px_c = nv[5] if (x < 10 and y < 5) else (nv[2] if x > 22 else col)
            c.set(x, y, px_c)
    c.hline(5, 26, 2, nv[0])
    c.vline(5, 2, 29, nv[0])
    c.vline(26, 2, 29, nv[0])
    c.hline(6, 25, 8, nv[5])
    c.hline(6, 25, 9, nv[0])

    # Main navy steel body (x=6..25, y=10..27)
    c.rect(6, 10, 25, 27, nv[2])
    c.vline(6, 10, 27, nv[3])
    c.rect(23, 10, 25, 27, nv[1])

    # Brushed-chrome book deposit chute faceplate (x=7..24, y=10..15)
    c.box(7, 10, 24, 15, st[5], st[1])
    c.hline(8, 23, 11, st[6])
    c.set(8, 11, st[3])   # corner rivet
    c.set(23, 11, st[3])  # corner rivet
    c.rect(9, 12, 22, 13, R["kuro"][0])
    c.hline(9, 22, 14, st[4])
    # Returned red book sliding into deposit chute
    c.rect(13, 12, 18, 13, R["red"][3])
    c.hline(14, 17, 13, wh[6])

    # Lower locked service door & Book-Return Icon Badge (x=7..24, y=17..26)
    c.box(7, 17, 24, 26, nv[2], nv[1])
    c.vline(8, 18, 25, nv[3])
    c.rect(21, 21, 22, 22, st[6])

    # Downward yellow return arrow (y=18..20) + open white book icon (y=21..25)
    c.vline(15, 18, 20, R["yellow"][5])
    c.hline(14, 16, 19, R["yellow"][5])
    c.rect(11, 21, 14, 24, wh[6])
    c.rect(16, 21, 19, 24, wh[5])
    c.vline(15, 22, 25, nv[1])
    c.set(15, 21, nv[2])
    c.hline(11, 14, 25, nv[4])
    c.hline(16, 19, 25, nv[4])

    # Bolted steel plinth base (y=28..29)
    c.hline(5, 26, 28, st[3])
    c.set(7, 28, st[5])
    c.set(24, 28, st[5])
    c.hline(5, 26, 29, st[0])

    return c.im


# ==============================================================================
# 8. mo2k-c09-lib-periodical-rk (3x3 = 48x48, Class A)
# ==============================================================================
def gen_periodical_rack() -> Image.Image:
    c = Canvas(48, 48)
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    wh = R["white"]

    # Ground contact shadow
    c.hline(4, 45, 46, R["pavement"][0])
    c.hline(5, 44, 47, R["kuro"][0])
    c.rect(45, 41, 46, 46, R["pavement"][0])

    # Strictly vertical outer oak rack body (x=3..44, y=2..45)
    # Clean 6px top oak deck (y=2..7) -> Class A!
    draw_wood_deck(c, 3, 2, 44, 7, ced, seed=11)
    c.hline(3, 44, 8, wd[0])

    # Main cabinet frame fill
    c.rect(3, 9, 44, 45, ced[3])
    c.vline(3, 8, 45, ced[0])
    c.vline(44, 8, 45, wd[0])
    c.vline(4, 9, 43, ced[4])
    c.rect(29, 9, 30, 43, ced[4])
    c.vline(30, 9, 43, wd[2])
    c.vline(43, 9, 43, ced[2])

    # Header fascia strip (y=9..10)
    c.rect(5, 9, 28, 10, R["green"][1])
    c.hline(8, 20, 9, R["yellow"][4])
    c.rect(31, 9, 42, 10, R["navy"][1])
    c.hline(33, 40, 9, wh[5])

    # --- Left Section (x=5..28, y=11..43): 3 Slanted Display Tiers of Journals & Magazines ---
    mag_covers = [
        [("green", "white", "foliage", "yellow"), ("yellow", "kuro", "teal", "white"), ("navy", "white", "blue", "yellow")],
        [("red", "white", "yellow", "cream"), ("teal", "white", "glass", "navy"), ("cream", "maple", "cha", "red")],
        [("blue", "white", "navy", "glass"), ("orange", "white", "red", "yellow"), ("midori", "white", "green", "cream")],
    ]
    tier_ys = [(12, 20), (23, 31), (34, 42)]
    for ti, (yt, yb) in enumerate(tier_ys):
        c.rect(5, yt, 28, yb, dwd[0])
        c.hline(5, 28, yt, dwd[2])
        for mi in range(3):
            mx = 6 + mi * 8
            bg_r, hdr_r, pic_r, acc_r = mag_covers[ti][mi]
            c.rect(mx, yt + 1, mx + 5, yb - 1, R[bg_r][min(3, len(R[bg_r]) - 1)])
            c.vline(mx, yt + 1, yb - 1, R[bg_r][min(4, len(R[bg_r]) - 1)])
            c.hline(mx + 1, mx + 4, yt + 2, R[hdr_r][min(5, len(R[hdr_r]) - 1)])
            c.rect(mx + 1, yt + 4, mx + 4, yb - 2, R[pic_r][min(4, len(R[pic_r]) - 1)])
            # Varied cover focal artwork motif (globe dot, chart bar, portrait highlight)
            c.set(mx + 2 + (mi % 2), yt + 5, R[acc_r][min(4, len(R[acc_r]) - 1)])
            if (ti + mi) % 2 == 0:
                c.set(mx + 1, yt + 6, R["white"][5])
            if bg_r == "yellow":
                c.box(mx, yt + 1, mx + 5, yb - 1, R["kuro"][1], R["yellow"][4])
                c.rect(mx + 1, yt + 3, mx + 4, yb - 2, R["teal"][3])
                c.set(mx + 2, yt + 4, R["yellow"][5])
        c.hline(5, 28, yb, wd[2])
        c.hline(5, 28, yb + 1, ced[5])

    # --- Right Section (x=31..42, y=11..43): Wooden Newspaper Hanging Rods ---
    c.rect(31, 11, 42, 43, dwd[1])
    for ri, ry in enumerate((13, 23, 33)):
        c.set(31, ry, R["yellow"][3])
        c.set(42, ry, R["yellow"][3])
        c.hline(32, 41, ry, R["cha"][7])
        paper_h = 8 if ri < 2 else 9
        c.rect(33, ry + 1, 40, ry + paper_h, wh[5])
        c.hline(33, 40, ry + 1, wh[6])
        c.vline(40, ry + 2, ry + paper_h, R["coolwhite"][3])
        c.hline(33, 40, ry + paper_h, R["coolwhite"][2])
        c.hline(34, 39, ry + 2, R["kuro"][2])
        c.rect(34, ry + 4, 36, ry + 6, R["blue"][3] if ri == 0 else R["steel"][3])
        c.hline(37, 39, ry + 4, R["coolwhite"][2])
        c.hline(37, 39, ry + 6, R["coolwhite"][2])
        c.hline(34, 39, ry + 7, R["coolwhite"][2])

    # Solid oak kick-plinth (y=44..45)
    c.hline(4, 43, 44, wd[3])
    c.hline(3, 44, 45, wd[0])

    return c.im


# ==============================================================================
# 9. mo2k-c09-lib-opac-terminal (2x2 = 32x32, Class B)
# ==============================================================================
def gen_opac_terminal() -> Image.Image:
    c = Canvas(32, 32)
    ced = R["cedar"]
    wd = R["wood"]
    kuro = R["kuro"]
    wh = R["white"]

    # Ground contact shadow
    c.hline(4, 29, 30, R["pavement"][0])
    c.hline(5, 28, 31, kuro[0])
    c.rect(29, 25, 30, 30, R["pavement"][0])

    # --- Standing Oak Desk Counter (x=2..29, y=11..18 -> 8px deep 3/4 counter top!) ---
    draw_wood_deck(c, 2, 11, 29, 18, ced, seed=13)
    c.hline(2, 29, 19, wd[0])

    # --- Twin Slim OPAC Search Monitors (Class B: 1-2px slim flatscreen top bezel!) ---
    for mx in (4, 17):
        c.hline(mx + 3, mx + 7, 12, R["steel"][3])
        c.vline(mx + 5, 10, 12, R["steel"][4])
        c.hline(mx, mx + 10, 3, kuro[5])
        c.box(mx, 4, mx + 10, 10, kuro[1], kuro[0])
        c.rect(mx + 1, 5, mx + 9, 9, wh[6])
        c.hline(mx + 1, mx + 9, 5, R["navy"][3])
        c.hline(mx + 2, mx + 7, 6, R["glass"][6])
        c.set(mx + 8, 6, R["blue"][3])
        c.hline(mx + 2, mx + 8, 8, R["blue"][4])
        c.hline(mx + 2, mx + 6, 9, R["teal"][3])

        c.rect(mx + 1, 14, mx + 8, 16, kuro[2])
        c.hline(mx + 2, mx + 7, 15, kuro[5])

    # Call-number paper memo slips holder & pencil in center/right of counter
    c.box(14, 13, 16, 16, wh[6], wd[2])
    c.set(15, 14, wh[6])
    c.set(15, 15, R["cream"][5])
    c.set(16, 12, R["yellow"][4])
    c.rect(26, 15, 27, 17, R["yellow"][5])  # yellow call-number memo slip on right

    # --- Standing Oak Pedestal Cabinet Base (x=3..28, y=20..29) ---
    c.rect(3, 20, 28, 29, ced[3])
    c.vline(3, 20, 29, ced[0])
    c.vline(28, 20, 29, wd[0])
    c.vline(4, 20, 27, ced[4])
    c.rect(14, 20, 17, 27, ced[4])
    # Mini navy/white "OPAC" station plaque on center stile
    c.rect(14, 21, 17, 23, R["navy"][2])
    c.hline(15, 16, 22, wh[6])

    c.rect(6, 21, 12, 26, R["darkwood"][0])
    draw_book_row(c, 6, 12, 26, 5, [("navy", 2, 0, True), ("red", 2, 1, True), ("cream", 2, 0, False)], show_page_top=False)
    c.hline(6, 12, 27, ced[5])

    c.rect(19, 21, 25, 26, R["darkwood"][0])
    draw_book_row(c, 19, 25, 26, 5, [("green", 2, 0, True), ("blue", 3, 0, True), ("yellow", 2, 1, False)], show_page_top=False)
    c.hline(19, 25, 27, ced[5])

    c.hline(4, 27, 28, wd[2])
    c.hline(3, 28, 29, wd[0])

    return c.im


# ==============================================================================
# 10. mo2k-c09-lib-microfilm-rd (3x2 = 48x32, Class A)
# ==============================================================================
def gen_flatfile_map_cabinet() -> Image.Image:
    c = Canvas(48, 32)
    ced = R["cedar"]
    wd = R["wood"]
    yel = R["yellow"]
    crm = R["cream"]

    # Ground contact shadow
    c.hline(3, 45, 30, R["pavement"][0])
    c.hline(4, 44, 31, R["kuro"][0])
    c.rect(45, 25, 46, 30, R["pavement"][0])

    # Strictly vertical wide wooden cabinet body (x=2..44, y=8..29)
    # Clean 8px deep 3/4 cabinet top plane (y=8..15) -> Class A!
    draw_wood_deck(c, 2, 8, 44, 15, ced, seed=15)
    c.hline(2, 44, 16, wd[0])

    # --- Wide Flat-File Archival Map Drawers (2 columns x 4 shallow wide drawers, y=17..29) ---
    c.rect(2, 17, 44, 29, wd[3])
    c.vline(2, 8, 29, ced[0])
    c.vline(44, 8, 29, wd[0])
    c.vline(3, 17, 28, ced[4])
    c.vline(23, 17, 28, ced[4])
    c.vline(43, 17, 28, wd[2])

    for col_x0, col_x1 in ((4, 22), (24, 42)):
        mid_x = (col_x0 + col_x1) // 2
        for di in range(4):
            dy = 17 + di * 3
            c.hline(col_x0, col_x1, dy, ced[4])
            c.hline(col_x0, col_x1, dy + 1, wd[4])
            c.hline(col_x0, col_x1, dy + 2, wd[1])
            c.set(mid_x - 1, dy + 1, yel[2])
            c.set(mid_x, dy + 1, R["white"][5])
            c.set(mid_x + 1, dy + 1, yel[2])
            c.hline(col_x0 + 3, col_x0 + 4, dy + 1, yel[4])
            c.hline(col_x1 - 4, col_x1 - 3, dy + 1, yel[4])

    c.hline(2, 44, 29, wd[0])

    # --- Top Props: 1) Unrolled Historic Map on Right/Center of Top Deck (x=19..41, y=9..14) ---
    c.hline(19, 41, 14, wd[2])
    c.rect(21, 9, 39, 13, crm[5])
    c.hline(21, 39, 9, crm[3])
    c.vline(19, 9, 13, crm[3])
    c.vline(20, 9, 13, crm[6])
    c.vline(40, 9, 13, crm[6])
    c.vline(41, 9, 13, crm[2])
    c.rect(23, 10, 28, 12, R["glass"][5])
    c.set(25, 11, crm[4])
    c.set(29, 11, R["glass"][4])
    c.set(30, 12, R["glass"][4])
    c.rect(31, 10, 36, 12, crm[4])
    c.set(34, 11, R["red"][3])
    c.set(38, 10, yel[3])

    # --- Top Props: 2) Crisp Museum-Grade Brass Library Globe on Left (x=6..16, y=1..13) ---
    c.hline(8, 15, 13, wd[2])
    c.hline(9, 13, 13, yel[2])
    c.hline(10, 12, 12, yel[4])
    c.set(11, 11, yel[3])

    # Crisp 9x9 pixel-circle mask (rows y=2..10, cols x=7..15)
    circle_spans = {
        2: (9, 13),
        3: (8, 14),
        4: (7, 15),
        5: (7, 15),
        6: (7, 15),
        7: (7, 15),
        8: (7, 15),
        9: (8, 14),
        10: (9, 13),
    }
    for gy, (gx0, gx1) in circle_spans.items():
        for gx in range(gx0, gx1 + 1):
            is_rim = (gx == gx0 or gx == gx1 or gy in (2, 10) or (gy in (3, 9) and gx in (gx0, gx1)))
            dx = gx - 11
            dy = gy - 6
            if is_rim:
                col = R["teal"][2] if (dx + dy < 0) else R["teal"][0]
            elif dx + dy <= -2:
                col = R["glass"][5]
            elif dx + dy <= 2:
                col = R["teal"][4]
            else:
                col = R["teal"][2]
            c.set(gx, gy, col)

    # Crisp specular ocean glint inside top-left limb
    c.set(9, 4, R["glass"][6])
    c.set(8, 5, R["glass"][6])

    # Green/tan continents inside globe
    for cx_p, cy_p, cc in [
        (10, 4, R["moss"][5]), (11, 4, R["moss"][4]), (10, 5, R["moss"][4]), (11, 5, crm[4]),
        (12, 6, R["moss"][4]), (13, 6, R["moss"][3]), (12, 7, R["moss"][3]), (13, 7, R["moss"][2]),
        (9, 7, R["moss"][3]), (10, 8, R["moss"][2]),
    ]:
        c.set(cx_p, cy_p, cc)

    # Gleaming curved brass meridian C-ring & north/south axis finials
    for bx_p, by_p, bc in [
        (11, 1, yel[5]), (12, 1, yel[4]), (13, 2, yel[4]),
        (15, 3, yel[4]), (16, 4, yel[4]), (16, 5, yel[3]), (16, 6, yel[3]), (16, 7, yel[3]),
        (15, 8, yel[3]), (14, 9, yel[2]), (13, 10, yel[3]), (11, 11, yel[4]), (12, 11, yel[3]),
    ]:
        c.set(bx_p, by_p, bc)

    return c.im


SPRITES: list[tuple[str, str, str, callable]] = [
    ("mo2k-c09-lib-bookshelf-tall", "3x3 (48x48)", "Class A", gen_bookshelf_tall),
    ("mo2k-c09-lib-reading-table", "4x2 (64x32)", "Class A", gen_reading_table),
    ("mo2k-c09-lib-carrel-booth", "2x2 (32x32)", "Class A", gen_carrel_booth),
    ("mo2k-c09-lib-circulation-d", "4x2 (64x32)", "Class B", gen_circulation_desk),
    ("mo2k-c09-lib-self-checkout", "2x3 (32x48)", "Class B", gen_self_checkout),
    ("mo2k-c09-lib-book-cart", "2x2 (32x32)", "Class C", gen_book_cart),
    ("mo2k-c09-lib-book-drop", "2x2 (32x32)", "Class A", gen_book_drop),
    ("mo2k-c09-lib-periodical-rk", "3x3 (48x48)", "Class A", gen_periodical_rack),
    ("mo2k-c09-lib-opac-terminal", "2x2 (32x32)", "Class B", gen_opac_terminal),
    ("mo2k-c09-lib-microfilm-rd", "3x2 (48x32)", "Class A", gen_flatfile_map_cabinet),
]


def validate_strict(name: str, im: Image.Image) -> None:
    assert im.mode == "RGBA", f"{name}: mode must be RGBA"
    assert im.width % 16 == 0 and im.height % 16 == 0, f"{name}: non-16px multiple {im.size}"
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: unlocked RGB {(r,g,b)} at ({x},{y})"


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 260
    pad = 16
    header_h = 44
    W = pad * 2 + cols * cell_w
    H = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (W, H), (34, 37, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b03 (Library 10 Sprites) | 4x Nearest QA Sheet | Palette: fable-city.json (100% Locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, dim_label, fclass, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(46, 50, 62, 255), outline=(78, 84, 100, 255))

        stage_x0 = cx0 + 10
        stage_y0 = cy0 + 10
        stage_w = (cx1 - cx0) - 20
        stage_h = 200
        draw.rectangle([stage_x0, stage_y0, stage_x0 + stage_w, stage_y0 + stage_h], fill=(58, 63, 76, 255))

        up = im.resize((im.width * 4, im.height * 4), resample=Image.Resampling.NEAREST)
        sx = stage_x0 + (stage_w - up.width) // 2
        sy = stage_y0 + (stage_h - up.height) // 2

        for ty in range(0, up.height, 64):
            for tx in range(0, up.width, 64):
                chk = (64, 69, 84, 255) if ((tx // 64 + ty // 64) % 2 == 0) else (54, 58, 71, 255)
                draw.rectangle([sx + tx, sy + ty, sx + tx + 63, sy + ty + 63], fill=chk)

        sheet.alpha_composite(up, (sx, sy))

        short_id = sid.replace("mo2k-c09-", "")
        draw.text((cx0 + 10, cy0 + 216), f"{idx + 1}. {short_id}", fill=(248, 236, 160, 255), font=font)
        draw.text((cx0 + 10, cy0 + 232), f"{dim_label} | {fclass}", fill=(184, 200, 208, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, dim_label, fclass, fn in SPRITES:
        im = fn()
        validate_strict(sid, im)
        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, dim_label, fclass, im))
        print(f"Generated {out_path.name} ({im.width}x{im.height}, {fclass})")

    build_preview_4x(rendered)
    print(f"Wrote 4x contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
