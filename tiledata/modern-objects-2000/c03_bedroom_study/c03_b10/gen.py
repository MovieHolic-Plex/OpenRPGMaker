#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000 — Batch c03_b10.

Category: c03_bedroom_study / c03_b10 (침실·서재 소품 & 생활 디테일 10종)
Palette:  100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            cols.append((int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


def gen_bed_pillow_basket() -> Path:
    """1. mo2k-c03-bed-pillow-basket (1x1, Class A)
    Wide woven rattan basket neatly holding two rolled pastel decorative cushions.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    ced = R["cedar"]
    strw = R["straw"]
    wd = R["wood"]
    pk = R["pink"]
    md = R["midori"]

    # Grounded bottom-right contact shadow
    c.hline(4, 14, 14, sh)
    c.hline(5, 13, 15, sh)

    # Back basket inner rim glimpse
    c.hline(2, 13, 5, ced[1])

    # Left rolled pastel-rose cushion (x=3..8, y=1..6)
    c.hline(4, 7, 1, pk[2])
    c.p(3, 2, pk[2])
    c.p(4, 2, pk[5])
    c.p(5, 2, pk[5])
    c.p(6, 2, pk[4])
    c.p(7, 2, pk[3])
    c.p(8, 2, pk[1])

    c.p(2, 3, pk[2])
    c.p(3, 3, pk[5])
    c.p(4, 3, pk[4])
    c.p(5, 3, pk[2])  # rolled swirl tuck
    c.p(6, 3, pk[5])
    c.p(7, 3, pk[3])
    c.p(8, 3, pk[1])

    c.p(2, 4, pk[1])
    c.p(3, 4, pk[4])
    c.p(4, 4, pk[5])
    c.p(5, 4, pk[4])
    c.p(6, 4, pk[3])
    c.p(7, 4, pk[2])
    c.p(8, 4, pk[1])

    for y in (5, 6):
        c.p(3, y, pk[3])
        c.p(4, y, pk[4])
        c.p(5, y, pk[4] if y == 5 else pk[3])
        c.p(6, y, pk[3])
        c.p(7, y, pk[2])

    # Right rolled pastel-sage cushion (x=8..13, y=2..6)
    c.hline(9, 11, 2, md[2])
    c.p(8, 3, md[2])
    c.p(9, 3, md[7])
    c.p(10, 3, md[6])
    c.p(11, 3, md[5])
    c.p(12, 3, md[2])

    c.p(8, 4, md[2])
    c.p(9, 4, md[6])
    c.p(10, 4, md[3])  # rolled swirl tuck
    c.p(11, 4, md[7])
    c.p(12, 4, md[4])
    c.p(13, 4, md[1])

    c.p(8, 5, md[2])
    c.p(9, 5, md[5])
    c.p(10, 5, md[6])
    c.p(11, 5, md[5])
    c.p(12, 5, md[4])
    c.p(13, 5, md[1])

    c.hline(8, 12, 6, md[4])
    c.p(8, 6, md[2])
    c.p(12, 6, md[3])

    # Side woven rattan ear handles (x=1 and x=14, y=6..8)
    c.p(1, 6, ced[2])
    c.p(1, 7, strw[4])
    c.p(1, 8, ced[1])
    c.p(14, 6, ced[1])
    c.p(14, 7, ced[3])
    c.p(14, 8, ced[0])

    # Front braided rattan rim (y=7) + under-rim lip shadow (y=8)
    c.p(2, 6, ced[3])
    c.p(13, 6, ced[1])
    for x in range(2, 14):
        if x in (2, 13):
            c.p(x, 7, ced[2] if x == 2 else ced[1])
        elif x < 8:
            c.p(x, 7, strw[5] if x % 2 == 1 else ced[6])
        elif x < 11:
            c.p(x, 7, ced[5] if x % 2 == 1 else strw[3])
        else:
            c.p(x, 7, ced[4] if x % 2 == 1 else ced[3])

    # Woven rattan basket front wall (y=8..13)
    for y in range(8, 13):
        c.p(2, y, ced[0])
        c.p(13, y, wd[0])
        for x in range(3, 13):
            if y == 8:
                # Subtle rim shadow over weave
                c.p(x, y, ced[3] if x < 8 else ced[2] if x < 11 else ced[1])
            else:
                alt = (x + y) % 2 == 0
                if x <= 6:
                    c.p(x, y, strw[4] if alt else ced[4])
                elif x <= 9:
                    c.p(x, y, ced[5] if alt else ced[3])
                else:
                    c.p(x, y, ced[3] if alt else ced[2])

    # Tapered bottom woven row & contour (y=13..14)
    c.p(2, 12, ced[0])
    c.p(3, 13, ced[0])
    for x in range(4, 12):
        c.p(x, 13, ced[3] if x < 8 else ced[2])
    c.p(12, 13, wd[0])
    c.hline(4, 11, 14, wd[0])

    return c.save("mo2k-c03-bed-pillow-basket")


def gen_headphone_stand() -> Path:
    """2. mo2k-c03-headphone-stand (1x1, Class C)
    Curved walnut desktop stand holding sleek silver over-ear studio headphones.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    yl = R["yellow"]

    # Grounded shadow
    c.hline(5, 13, 14, sh)
    c.hline(6, 12, 15, sh)

    # Walnut desktop base (3/4 rectangular block with top plane y=11..12, front edge y=13..14)
    c.hline(5, 10, 11, wd[4])
    c.p(4, 12, dw[1])
    c.p(5, 12, wd[6])
    c.p(6, 12, wd[5])
    c.p(7, 12, wd[4])
    c.p(8, 12, wd[4])
    c.p(9, 12, wd[3])
    c.p(10, 12, yl[4])  # tiny brass audio plug resting on walnut tray
    c.p(11, 12, dw[1])

    c.p(4, 13, dw[0])
    c.hline(5, 8, 13, dw[3])
    c.hline(9, 10, 13, dw[2])
    c.p(11, 13, dw[0])
    c.hline(4, 11, 14, dw[0])

    # Central curved walnut stand post (x=7..8, y=3..11)
    for y in range(3, 12):
        c.p(7, y, wd[5] if y < 6 else wd[4])
        c.p(8, y, dw[3] if y < 8 else dw[2])

    # Headband arch (y=1..4, x=3..12)
    c.hline(5, 10, 1, st[2])
    c.p(6, 1, cw[5])
    c.p(7, 1, cw[4])
    c.p(8, 1, st[5])

    c.p(4, 2, st[2])
    c.p(5, 2, cw[5])
    c.p(6, 2, st[6])
    c.p(7, 2, kr[2])  # padded leather headband underside
    c.p(8, 2, kr[1])
    c.p(9, 2, st[5])
    c.p(10, 2, st[4])
    c.p(11, 2, st[1])

    c.p(3, 3, st[2])
    c.p(4, 3, st[5])
    c.p(5, 3, kr[2])
    c.p(10, 3, kr[1])
    c.p(11, 3, st[4])
    c.p(12, 3, st[1])

    # Slim metallic yokes (y=4..5)
    c.p(3, 4, st[5])
    c.p(4, 4, st[3])
    c.p(11, 4, st[2])
    c.p(12, 4, st[4])
    c.p(3, 5, st[4])
    c.p(12, 5, st[3])

    # Left silver over-ear cup (x=2..6, y=6..11)
    c.hline(3, 5, 6, st[2])
    c.p(5, 6, kr[2])
    for y in range(7, 11):
        c.p(2, y, st[2] if y < 9 else st[1])
        c.p(3, y, cw[5] if y == 7 else st[6] if y == 8 else st[5])
        c.p(4, y, st[5] if y < 9 else st[4])
        c.p(5, y, kr[2] if y < 9 else kr[1])  # plush earpad
        c.p(6, y, kr[1] if y in (7, 10) else kr[2])
    c.hline(3, 5, 11, st[1])
    c.p(5, 11, kr[0])

    # Right silver over-ear cup (x=9..13, y=6..11)
    c.hline(10, 12, 6, st[1])
    c.p(10, 6, kr[1])
    for y in range(7, 11):
        c.p(9, y, kr[0] if y in (7, 10) else kr[1])
        c.p(10, y, kr[1] if y < 9 else kr[0])  # plush earpad
        c.p(11, y, st[5] if y == 7 else st[4] if y < 10 else st[3])
        c.p(12, y, st[4] if y == 7 else st[3] if y < 10 else st[2])
        c.p(13, y, st[1] if y < 9 else st[0])
    c.hline(10, 12, 11, st[0])

    return c.save("mo2k-c03-headphone-stand")


def gen_desk_organizer_set() -> Path:
    """3. mo2k-c03-desk-organizer-set (1x1, Class A)
    Warm birch desktop organizer caddy packed with colorful pens, sticky notes, scissors, and tape.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    ced = R["cedar"]
    crm = R["cream"]
    wd = R["wood"]
    org = R["orange"]
    st = R["steel"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]
    pk = R["pink"]
    tl = R["teal"]
    wh = R["white"]

    # Grounded shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)

    # Back compartment rim of birch caddy (y=4..8, x=2..13)
    c.hline(2, 13, 4, ced[3])
    c.rect(2, 5, 13, 8, ced[2])
    c.vline(9, 4, 8, ced[4])  # internal wooden divider

    # 1) Orange-handled craft scissors (x=2..4, y=1..6)
    c.p(2, 1, org[4])
    c.p(3, 1, org[5])
    c.p(1, 2, org[3])
    c.p(2, 2, org[1])  # finger hole
    c.p(3, 2, org[4])
    c.p(4, 2, org[5])
    c.p(2, 3, org[4])
    c.p(3, 3, org[3])
    c.p(4, 3, org[2])
    c.p(3, 4, st[6])
    c.p(4, 4, st[4])
    c.p(3, 5, st[5])
    c.p(4, 5, st[3])
    c.p(3, 6, st[4])

    # 2) Colorful pens & markers (x=5..8, y=1..6)
    # Blue gel pen
    c.p(5, 1, bl[5])
    c.p(6, 1, bl[3])
    c.p(5, 2, bl[4])
    c.p(6, 2, bl[2])  # pen clip
    for y in range(3, 7):
        c.p(5, y, bl[4] if y < 5 else bl[3])
    # Crimson marker
    c.p(7, 2, wh[6])
    for y in range(3, 7):
        c.p(7, y, rd[4] if y < 5 else rd[3])
    # Mint-green highlighter
    c.p(8, 2, gr[5])
    c.p(8, 3, gr[4])
    for y in range(4, 7):
        c.p(8, y, gr[3])

    # 3) Mini ruler & tape dispenser in right compartment (x=10..13, y=1..8)
    for y in range(1, 7):
        c.p(10, y, crm[6] if y % 2 == 1 else ced[4])  # wooden ruler with tick marks
    # Teal tape dispenser + cream tape wheel (x=11..13, y=4..7)
    c.p(11, 4, tl[4])
    c.p(12, 4, crm[6])
    c.p(13, 4, tl[2])
    c.p(11, 5, crm[6])
    c.p(12, 5, tl[2])  # tape core
    c.p(13, 5, crm[5])
    c.hline(11, 13, 6, tl[3])
    c.p(13, 6, tl[1])

    # 4) Front low tray with canary-yellow & pastel-pink sticky note pads (y=7..9)
    # Yellow sticky notes (x=3..6)
    c.rect(3, 7, 6, 8, yl[5])
    c.hline(3, 6, 8, yl[4])
    c.p(6, 7, yl[4])
    # Pink sticky notes (x=7..9)
    c.rect(7, 7, 9, 8, pk[5])
    c.hline(7, 9, 8, pk[4])
    # Right tray tape cutter lip
    c.hline(10, 12, 7, tl[4])
    c.hline(10, 12, 8, tl[2])

    # Birch wood caddy outer walls & front face (Class A 3/4 caddy: top compartments y=4..8, front rim y=9, face y=10..13)
    c.vline(1, 5, 12, ced[1])
    c.vline(14, 5, 12, wd[0])
    # Front birch upper rim (y=9)
    c.hline(2, 8, 9, crm[5])
    c.hline(9, 13, 9, ced[6])

    # Front birch panel (y=10..12)
    for y in range(10, 13):
        for x in range(2, 14):
            if x <= 6:
                c.p(x, y, ced[6] if y == 10 else ced[5])
            elif x <= 10:
                c.p(x, y, ced[5] if y == 10 else ced[4])
            else:
                c.p(x, y, ced[4] if y == 10 else ced[3])

    # Mini drawer seam & brass pull dot on front birch face
    c.hline(3, 12, 11, ced[3])
    c.p(7, 11, wd[1])
    c.p(8, 11, yl[4])

    # Bottom contour
    c.hline(2, 13, 13, wd[0])

    return c.save("mo2k-c03-desk-organizer-set")


def gen_calendar_desk() -> Path:
    """4. mo2k-c03-calendar-desk (1x1, Class B)
    Spiral desk calendar next to an open fountain-pen journal and leather bookmark.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    ced = R["cedar"]
    wd = R["wood"]
    nv = R["navy"]
    crm = R["cream"]
    mp = R["maple"]
    kr = R["kuro"]
    yl = R["yellow"]

    # Grounded shadows
    c.hline(2, 8, 9, sh)
    c.hline(5, 15, 14, sh)

    # --- Part A: Standing A-frame Spiral Desk Calendar (x=1..8, y=1..8) ---
    c.p(1, 2, cw[1])
    for x in range(2, 8):
        c.p(x, 1, st[6] if x % 2 == 0 else st[2])  # twin-ring spiral binding
    # Red month header bar (y=2)
    for x in range(2, 8):
        c.p(x, 2, rd[4] if x < 6 else rd[3])
    c.p(3, 2, wh[6])  # tiny month number highlight

    # White calendar page with date grid (y=3..6, x=2..7)
    for y in range(3, 7):
        c.p(1, y, cw[1])
        for x in range(2, 8):
            c.p(x, y, wh[6] if x < 6 else wh[5])
    # Date grid dots + circled red D-day
    for gx, gy in ((3, 4), (5, 4), (6, 4), (3, 5), (4, 5), (3, 6), (5, 6)):
        c.p(gx, gy, cw[2])
    c.p(6, 5, rd[3])  # circled red highlight date!

    # A-frame kraft/oak side gusset & bottom stand ledge
    c.vline(8, 2, 7, ced[2])
    c.p(8, 7, wd[1])
    c.hline(2, 7, 7, ced[4])
    c.hline(1, 4, 8, wd[1])

    # --- Part B: Open Fountain-Pen Journal + Leather Bookmark (x=4..15, y=7..15) ---
    # Navy leather hardcover border
    c.rect(4, 7, 14, 13, nv[1])
    c.hline(4, 14, 13, nv[0])
    c.vline(14, 7, 13, nv[0])

    # Left & right open cream pages (y=8..11)
    for y in range(8, 12):
        # Left page (x=5..8)
        for x in range(5, 9):
            c.p(x, y, crm[6] if x < 8 else crm[5])
        # Center spine crease (x=9)
        c.p(9, y, crm[2] if y < 11 else crm[1])
        # Right page (x=10..13)
        for x in range(10, 14):
            c.p(x, y, crm[5] if x < 12 else crm[4])

    # Handwritten ink lines on pages
    c.hline(6, 7, 9, crm[2])
    c.hline(5, 7, 10, crm[2])
    c.hline(10, 12, 9, crm[2])
    c.hline(10, 11, 11, crm[2])

    # Page block front thickness (y=12)
    c.hline(5, 8, 12, crm[3])
    c.p(9, 12, mp[4])  # bookmark emerging from spine
    c.hline(10, 13, 12, crm[2])

    # Burgundy leather bookmark ribbon draping down front (x=8..9, y=13..15)
    c.p(9, 13, rd[4])
    c.p(8, 14, rd[4])
    c.p(9, 14, mp[3])
    c.p(8, 15, mp[2])

    # Black & gold fountain pen resting diagonally across right cream page (x=10..14, y=8..12)
    c.p(10, 8, st[6])   # fine silver nib tip on bright cream page
    c.p(11, 9, yl[4])   # gold nib collar
    c.p(12, 10, kr[1])  # black lacquer barrel contrasting against cream page
    c.p(12, 9, yl[5])   # gold pocket clip glint
    c.p(13, 11, kr[0])  # lower barrel
    c.p(14, 12, yl[4])  # gold end finial

    return c.save("mo2k-c03-calendar-desk")


def gen_tissue_box_wood() -> Path:
    """5. mo2k-c03-tissue-box-wood (1x1, Class A)
    Minimalist matte-white tissue box with warm oak lid and crisp white tissue peeking up.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    wh = R["white"]
    cw = R["coolwhite"]
    ced = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]

    # Grounded shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)

    # Class A 3/4 Matte-White Tissue Case (x=2..13, y=5..13)
    # Top surface (y=5..8, 4px deep flat parallel plane)
    c.hline(3, 12, 5, cw[2])
    c.p(2, 6, cw[1])
    c.p(13, 6, cw[0])
    c.p(2, 7, cw[2])
    c.p(13, 7, cw[0])
    c.p(2, 8, cw[2])
    c.p(13, 8, cw[0])

    # Warm natural oak inset lid (x=3..12, y=6..8)
    for y in range(6, 9):
        for x in range(3, 13):
            if x <= 6:
                c.p(x, y, ced[6] if y == 6 else ced[5])
            elif x <= 9:
                c.p(x, y, fw[4] if y == 7 else ced[4])
            else:
                c.p(x, y, ced[4] if y == 6 else ced[3])

    # Dark oval dispensing slot in oak lid (x=5..10, y=7)
    c.hline(5, 10, 7, wd[1])

    # Crisp fan-folded white tissue plume peeking out (x=5..10, y=1..7)
    c.p(7, 1, wh[6])
    c.p(8, 1, wh[6])
    c.p(6, 1, cw[3])
    c.p(9, 1, cw[3])

    c.p(6, 2, cw[3])
    c.p(7, 2, wh[6])
    c.p(8, 2, wh[6])
    c.p(9, 2, wh[5])
    c.p(10, 2, cw[2])

    c.p(5, 3, cw[3])
    c.p(6, 3, wh[6])
    c.p(7, 3, wh[6])
    c.p(8, 3, cw[4])  # delicate inner tissue pleat
    c.p(9, 3, wh[5])
    c.p(10, 3, cw[2])

    c.p(5, 4, cw[3])
    c.p(6, 4, wh[6])
    c.p(7, 4, wh[5])
    c.p(8, 4, cw[4])
    c.p(9, 4, wh[5])
    c.p(10, 4, cw[2])

    for y in (5, 6):
        c.p(6, y, wh[6])
        c.p(7, y, wh[5])
        c.p(8, y, cw[4])
        c.p(9, y, wh[4])
    c.p(7, 7, wh[6])
    c.p(8, 7, cw[4])

    # Front 1px top rim bevel (y=9)
    c.p(2, 9, cw[1])
    c.hline(3, 9, 9, wh[6])
    c.hline(10, 12, 9, wh[5])
    c.p(13, 9, cw[0])

    # Front vertical matte-white body (y=10..12)
    for y in range(10, 13):
        c.p(2, y, cw[1])
        c.p(13, y, cw[0])
        for x in range(3, 13):
            if y == 12:
                c.p(x, y, wh[4] if x < 8 else cw[3])
            elif x <= 7:
                c.p(x, y, wh[5])
            elif x <= 10:
                c.p(x, y, wh[4])
            else:
                c.p(x, y, cw[3])

    # Clean rounded bottom edge (y=13)
    c.hline(3, 12, 13, cw[0])

    return c.save("mo2k-c03-tissue-box-wood")


def gen_humidifier_mini() -> Path:
    """6. mo2k-c03-humidifier-mini (1x1, Class A)
    Cute rounded cream bedside mini mist humidifier with soft amber nightlight ring.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    crm = R["cream"]
    stn = R["stone"]
    yl = R["yellow"]
    org = R["orange"]
    cw = R["coolwhite"]
    gl = R["glass"]
    wh = R["white"]

    # Grounded shadow
    c.hline(5, 12, 14, sh)
    c.hline(6, 11, 15, sh)

    # Fine cool-mist wisp drifting up in soft S-curve from nozzle (y=0..3)
    c.p(9, 0, cw[4])
    c.p(8, 1, wh[6])
    c.p(9, 1, gl[6])
    c.p(7, 2, gl[6])
    c.p(8, 2, wh[6])
    c.p(8, 3, cw[5])

    # Class A Elliptical 3/4 Top Cap (y=4..7, x=4..11, 4px tall ellipse)
    c.hline(5, 10, 4, crm[2])
    c.p(6, 4, crm[4])
    c.p(7, 4, crm[5])

    c.p(4, 5, crm[2])
    c.p(5, 5, crm[6])
    c.p(6, 5, crm[6])
    c.p(7, 5, stn[2])  # mist nozzle opening
    c.p(8, 5, stn[1])
    c.p(9, 5, crm[5])
    c.p(10, 5, crm[4])
    c.p(11, 5, crm[1])

    c.p(4, 6, crm[2])
    c.p(5, 6, crm[6])
    c.p(6, 6, crm[5])
    c.p(7, 6, crm[5])
    c.p(8, 6, crm[4])
    c.p(9, 6, crm[4])
    c.p(10, 6, crm[3])
    c.p(11, 6, crm[1])

    c.p(4, 7, crm[1])
    c.hline(5, 7, 7, crm[6])
    c.hline(8, 10, 7, crm[4])
    c.p(11, 7, crm[0])

    # Glowing soft amber LED nightlight ring (y=8..9)
    c.p(4, 8, org[2])
    c.p(5, 8, yl[5])
    c.p(6, 8, yl[5])
    c.p(7, 8, yl[4])
    c.p(8, 8, org[5])
    c.p(9, 8, org[4])
    c.p(10, 8, org[3])
    c.p(11, 8, org[1])

    # Warm amber glow falloff onto upper cream cylinder (y=9)
    c.p(4, 9, crm[1])
    c.p(5, 9, crm[6])
    c.p(6, 9, yl[5])
    c.p(7, 9, crm[5])
    c.p(8, 9, crm[4])
    c.p(9, 9, org[4])
    c.p(10, 9, crm[2])
    c.p(11, 9, crm[0])

    # Rounded cream lower cylinder body (y=10..13)
    for y in range(10, 13):
        c.p(4, y, crm[1])
        c.p(5, y, crm[6] if y < 12 else crm[5])
        c.p(6, y, crm[5])
        c.p(7, y, crm[4])
        c.p(8, y, crm[4] if y == 10 else gl[5] if y == 11 else gl[4])  # water-level slit
        c.p(9, y, crm[3])
        c.p(10, y, crm[2])
        c.p(11, y, crm[0])

    # Cute warm power button dot
    c.p(6, 11, org[4])

    # Rounded capsule base (y=13)
    c.hline(5, 10, 13, crm[0])

    return c.save("mo2k-c03-humidifier-mini")


def gen_slippers_pair() -> Path:
    """7. mo2k-c03-slippers-pair (1x1, Class A)
    Flat floor-layer pair of plush oatmeal-beige waffle-knit indoor house slippers.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    crm = R["cream"]
    kn = R["kinari"]
    ced = R["cedar"]
    stn = R["stone"]

    def draw_slipper(x0: int, y0: int, right_shoe: bool) -> None:
        # 6px wide (x0..x0+5) x 12px long (y0..y0+11) plush waffle-knit house slipper
        # Ground shadow
        c.hline(x0 + 1, x0 + 5, y0 + 12, sh)
        if right_shoe:
            c.vline(x0 + 6, y0 + 4, y0 + 11, sh)

        # Rounded toe cap contour (y0)
        c.hline(x0 + 1, x0 + 4, y0, crm[1])

        # Plump waffle-knit closed toe vamp (y0+1 .. y0+4)
        for dy in range(1, 5):
            y = y0 + dy
            c.p(x0, y, crm[0] if right_shoe else crm[1])
            c.p(x0 + 5, y, crm[0])
            for dx in range(1, 5):
                x = x0 + dx
                waffle = (dx + dy) % 2 == 0
                if dx <= 2 and dy <= 2:
                    c.p(x, y, crm[6] if waffle else crm[4])
                elif dx <= 3:
                    c.p(x, y, crm[5] if waffle else kn[3])
                else:
                    c.p(x, y, crm[4] if waffle else crm[2])

        # Plush raised collar piping arch (y0+5)
        c.p(x0, y0 + 5, crm[1])
        c.p(x0 + 1, y0 + 5, crm[6])
        c.p(x0 + 2, y0 + 5, crm[6])
        c.p(x0 + 3, y0 + 5, kn[5])
        c.p(x0 + 4, y0 + 5, crm[5])
        c.p(x0 + 5, y0 + 5, crm[0])

        # Hollow slipper opening shadow under vamp + cushioned insole (y0+6 .. y0+9)
        c.p(x0, y0 + 6, crm[1])
        c.hline(x0 + 1, x0 + 4, y0 + 6, crm[1])  # deep opening shadow
        c.p(x0 + 5, y0 + 6, crm[0])

        for dy in range(7, 10):
            y = y0 + dy
            c.p(x0, y, crm[1])
            c.p(x0 + 1, y, kn[4] if dy < 9 else kn[3])
            c.p(x0 + 2, y, crm[5] if dy == 7 else ced[4] if dy == 8 else kn[4])  # tiny woven heel tag at dy=8
            c.p(x0 + 3, y, kn[4] if dy < 9 else kn[3])
            c.p(x0 + 4, y, kn[2])
            c.p(x0 + 5, y, crm[0])

        # Rounded heel cup & EVA rubber sole rim (y0+10 .. y0+11)
        c.p(x0 + 1, y0 + 10, crm[2])
        c.hline(x0 + 2, x0 + 3, y0 + 10, crm[3])
        c.p(x0 + 4, y0 + 10, stn[1])
        c.p(x0, y0 + 9, stn[1])
        c.p(x0 + 5, y0 + 9, stn[0])
        c.hline(x0 + 1, x0 + 4, y0 + 11, stn[1])

    # Left slipper at (2, 1), Right slipper staggered 1px lower at (8, 2)
    draw_slipper(2, 1, right_shoe=False)
    draw_slipper(8, 2, right_shoe=True)

    return c.save("mo2k-c03-slippers-pair")


def gen_power_strip_box() -> Path:
    """8. mo2k-c03-power-strip-box (1x1, Class A)
    Clean matte-white and oak cable management box with tidy braided charging cords emerging.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    wh = R["white"]
    cw = R["coolwhite"]
    ced = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    bl = R["blue"]
    gr = R["green"]
    pk = R["pink"]

    # Grounded shadow under box
    c.hline(3, 14, 13, sh)
    c.hline(4, 13, 14, sh)

    # Class A 3/4 Elongated Cable Management Box (x=2..13, y=5..12)
    # Top surface: matte-white rim framing warm oak cable-tray lid (y=5..8, 4px deep)
    c.hline(3, 12, 5, cw[2])
    for y in range(6, 9):
        c.p(2, y, cw[2] if y > 6 else cw[1])
        c.p(13, y, cw[0])
        for x in range(3, 13):
            c.p(x, y, ced[6] if x <= 7 and y == 6 else ced[5] if x <= 9 else ced[4])

    # Rear charging-cable pass-through slot in oak lid (x=4..11, y=6)
    c.hline(4, 11, 6, wd[1])

    # Tidy charging connector tips peeking up from the oak lid slot (y=3..5)
    # Cord 1: White USB-C tip
    c.p(5, 3, st[5])
    c.p(5, 4, wh[6])
    c.p(5, 5, cw[4])
    # Cord 2: Pastel blue braided plug
    c.p(8, 3, st[5])
    c.p(8, 4, bl[5])
    c.p(8, 5, bl[3])
    # Cord 3: Pastel coral/pink braided plug
    c.p(10, 4, st[5])
    c.p(10, 5, pk[4])

    # Front 1px crisp white bevel (y=9)
    c.p(2, 9, cw[1])
    c.hline(3, 9, 9, wh[6])
    c.hline(10, 12, 9, wh[5])
    c.p(13, 9, cw[0])

    # Front vertical matte-white case (y=10..11)
    for y in (10, 11):
        c.p(2, y, kr[2] if y == 10 else cw[1])   # left cord slot cutout
        c.p(13, y, kr[1] if y == 10 else cw[0])  # right cord slot cutout
        for x in range(3, 13):
            if y == 11:
                c.p(x, y, wh[4] if x <= 8 else cw[3])
            else:
                c.p(x, y, wh[5] if x <= 8 else wh[4] if x <= 10 else cw[3])

    # Glowing green surge-protector LED on front right
    c.p(10, 10, gr[5])
    c.p(11, 10, gr[3])

    # Bottom contour (y=12)
    c.hline(2, 13, 12, cw[0])

    # Tidy braided AC power cord emerging on left floor (x=0..1, y=10..13)
    c.p(1, 10, kr[2])
    c.p(0, 11, st[3])
    c.p(1, 11, kr[1])
    c.p(0, 12, kr[2])
    c.p(1, 13, st[2])

    # Tidy coiled braided USB cords emerging on right floor (x=14..15, y=10..13)
    c.p(14, 10, bl[4])
    c.p(15, 11, bl[5])
    c.p(14, 11, cw[4])
    c.p(15, 12, st[4])
    c.p(14, 12, bl[3])
    c.p(14, 13, cw[3])

    return c.save("mo2k-c03-power-strip-box")


def gen_diary_lamp_vign() -> Path:
    """9. mo2k-c03-diary-lamp-vign (1x1, Class B)
    Tiny bedside vignette of open novel, glowing mini candle, and ceramic mug on coaster.
    """
    c = Canvas(1, 1)
    sh = R["pavement"][1]
    yl = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wd = R["wood"]
    ced = R["cedar"]
    tl = R["teal"]
    cha = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    brk = R["brick"]
    rd = R["red"]

    # Grounded shadows
    c.hline(10, 14, 12, sh)
    c.hline(2, 10, 15, sh)

    # --- 1) Glowing Mini Jar Candle (x=2..6, y=1..7) ---
    # Warm teardrop flame
    c.p(4, 1, org[4])
    c.p(3, 2, yl[4])
    c.p(4, 2, yl[5])
    # Frosted amber votive glass jar
    c.hline(2, 6, 3, org[3])
    c.p(3, 3, yl[5])
    c.p(4, 3, wh[6])  # lit rim below flame
    for y in range(4, 7):
        c.p(2, y, org[2])
        c.p(3, y, yl[5] if y == 4 else yl[4])
        c.p(4, y, yl[5] if y <= 5 else org[5])
        c.p(5, y, org[4] if y <= 5 else org[3])
        c.p(6, y, org[1])
    c.hline(3, 5, 7, wd[1])

    # --- 2) Ceramic Mug on Round Wood Coaster (x=9..15, y=2..11) ---
    # Tiny delicate steam wisp
    c.p(11, 2, cw[4])
    c.p(12, 3, wh[5])

    # Round cork/oak coaster (x=9..14, y=9..11)
    c.hline(9, 14, 10, ced[4])
    c.p(9, 10, ced[5])
    c.hline(9, 14, 11, ced[1])

    # Glazed sage-teal ceramic mug (x=10..13, y=5..10 + handle x=14, y=7..9)
    c.hline(10, 13, 5, crm[5])
    c.p(10, 6, crm[6])
    c.p(11, 6, cha[3])  # hot cocoa / black tea inside mug
    c.p(12, 6, cha[2])
    c.p(13, 6, crm[4])

    for y in range(7, 10):
        c.p(10, y, tl[5] if y == 7 else tl[4])
        c.p(11, y, tl[4])
        c.p(12, y, tl[3])
        c.p(13, y, tl[1])
    # Mug handle loop on right
    c.p(14, 7, tl[3])
    c.p(15, 8, tl[2])
    c.p(14, 9, tl[1])
    c.hline(10, 13, 10, tl[1])

    # --- 3) Open Bedside Novel (x=1..10, y=8..14) ---
    # Terracotta cloth hardcover border
    c.rect(1, 8, 10, 14, brk[3])
    c.hline(1, 10, 14, brk[1])
    c.vline(10, 8, 14, brk[1])

    # Open cream pages warmly lit by candle (y=8..12)
    for y in range(8, 13):
        for x in range(2, 6):
            c.p(x, y, crm[6] if (x <= 4 and y <= 10) else crm[5])
        c.p(6, y, crm[2])  # center spine gutter
        for x in range(7, 10):
            c.p(x, y, crm[5] if x == 7 else crm[4])

    # Tiny printed text line hints
    c.hline(3, 4, 9, crm[3])
    c.hline(2, 4, 11, crm[3])
    c.hline(7, 8, 9, crm[2])
    c.hline(7, 9, 11, crm[2])

    # Front page block thickness + crimson bookmark tail
    c.hline(2, 5, 13, crm[3])
    c.p(6, 13, rd[4])
    c.hline(7, 9, 13, crm[2])
    c.p(6, 14, rd[4])
    c.p(5, 15, rd[3])

    return c.save("mo2k-c03-diary-lamp-vign")


def gen_plush_toy_pile() -> Path:
    """10. mo2k-c03-plush-toy-pile (1x2 = 16x32, Class A)
    Adorable plump brown teddy bear plush sitting beside a round pastel star cushion.
    """
    c = Canvas(1, 2)
    sh = R["pavement"][1]
    cha = R["cha"]
    dw = R["darkwood"]
    crm = R["cream"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    org = R["orange"]

    # Grounded floor contact shadow (y=26..30)
    c.hline(2, 13, 27, sh)
    c.hline(3, 14, 28, sh)
    c.hline(7, 15, 29, sh)
    c.hline(8, 14, 30, sh)

    # =========================================================================
    # 1) Jumbo Plump Caramel-Brown Teddy Bear Plush (x=1..13, y=3..27)
    # =========================================================================
    # Round fluffy ears (Left ear x=2..5, y=3..6; Right ear x=9..12, y=3..6)
    for ex0, is_left in ((2, True), (9, False)):
        c.hline(ex0 + 1, ex0 + 2, 3, cha[2] if is_left else cha[1])
        c.p(ex0, 4, cha[2] if is_left else cha[1])
        c.p(ex0 + 1, 4, cha[6] if is_left else cha[5])
        c.p(ex0 + 2, 4, cha[5] if is_left else cha[4])
        c.p(ex0 + 3, 4, cha[1])
        c.p(ex0, 5, cha[2] if is_left else cha[1])
        c.p(ex0 + 1, 5, crm[5])  # cream inner ear pad
        c.p(ex0 + 2, 5, pk[4] if is_left else crm[4])
        c.p(ex0 + 3, 5, cha[1])

    # Big cuddly round bear head (x=2..12, y=5..14)
    head_rows = {
        5:  (4, 10),
        6:  (3, 11),
        7:  (2, 12),
        8:  (2, 12),
        9:  (2, 12),
        10: (2, 12),
        11: (2, 12),
        12: (2, 12),
        13: (3, 11),
        14: (4, 10),
    }
    for y, (x0, x1) in head_rows.items():
        for x in range(x0, x1 + 1):
            if y == 5 or y == 14 or x == x0 or x == x1:
                c.p(x, y, cha[2] if (x <= 6 and y <= 10) else cha[1])
            else:
                if x <= 5 and y <= 9:
                    c.p(x, y, cha[6])
                elif x <= 8 and y <= 11:
                    c.p(x, y, cha[5])
                elif x <= 10:
                    c.p(x, y, cha[4])
                else:
                    c.p(x, y, cha[3])

    # Cute plush forehead seam stitch
    c.p(7, 6, cha[3])
    c.p(7, 7, cha[3])

    # Shiny dark bead eyes + rosy plush cheeks
    c.p(4, 9, dw[0])
    c.p(10, 9, dw[0])
    c.p(3, 10, pk[4])
    c.p(11, 10, pk[3])

    # Plump cream oval snout muzzle (x=5..9, y=10..12)
    c.hline(6, 8, 10, crm[5])
    c.rect(5, 11, 9, 12, crm[5])
    c.p(5, 11, crm[6])
    c.p(9, 12, crm[4])
    # Cute oval chocolate button nose & gentle stitched smile
    c.p(6, 10, dw[0])
    c.p(7, 10, dw[0])
    c.p(6, 12, cha[3])
    c.p(7, 12, cha[3])

    # Plump sitting teddy torso (x=2..12, y=15..25)
    torso_rows = {
        15: (3, 11),
        16: (2, 12),
        17: (2, 12),
        18: (1, 12),
        19: (1, 12),
        20: (1, 12),
        21: (2, 11),
        22: (2, 11),
        23: (2, 10),
        24: (2, 10),
        25: (3, 9),
    }
    for y, (x0, x1) in torso_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                c.p(x, y, cha[1])
            elif x <= 5:
                c.p(x, y, cha[5])
            elif x <= 8:
                c.p(x, y, cha[4])
            else:
                c.p(x, y, cha[3])

    # Soft cream oval belly patch (x=5..9, y=17..23)
    for y in range(17, 24):
        bx0, bx1 = (6, 8) if y in (17, 23) else (5, 9)
        for x in range(bx0, bx1 + 1):
            c.p(x, y, crm[6] if x <= 6 and y <= 20 else crm[5] if x <= 8 else crm[4])

    # Cute crimson ribbon bow around neck (x=4..10, y=14..16)
    c.p(4, 14, rd[4])
    c.p(5, 14, rd[5])
    c.p(9, 14, rd[4])
    c.p(10, 14, rd[3])
    c.p(4, 15, rd[3])
    c.p(5, 15, rd[4])
    c.p(6, 15, rd[3])
    c.p(7, 15, rd[2])  # bow center knot
    c.p(8, 15, rd[3])
    c.p(9, 15, rd[4])
    c.p(10, 15, rd[2])
    c.p(6, 16, rd[4])  # ribbon tails
    c.p(8, 16, rd[3])

    # Chubby left arm & paw (x=1..4, y=16..21)
    c.p(2, 16, cha[2])
    c.p(1, 17, cha[2])
    c.p(2, 17, cha[6])
    c.p(3, 17, cha[5])
    c.p(1, 18, cha[2])
    c.p(2, 18, cha[5])
    c.p(3, 18, cha[4])
    c.p(4, 18, cha[2])
    c.p(1, 19, cha[1])
    c.p(2, 19, cha[5])
    c.p(3, 19, crm[5])  # cream inner paw pad
    c.p(4, 19, cha[2])
    c.p(2, 20, cha[1])
    c.p(3, 20, cha[1])

    # Chubby right arm hugging toward the star cushion (x=10..13, y=16..19)
    c.p(11, 16, cha[4])
    c.p(12, 16, cha[1])
    c.p(11, 17, cha[4])
    c.p(12, 17, cha[3])
    c.p(13, 17, cha[1])
    c.p(11, 18, cha[3])
    c.p(12, 18, crm[4])
    c.p(13, 18, cha[1])

    # Chubby left upturned sitting foot & paw pad (x=1..5, y=22..27)
    c.hline(2, 4, 22, cha[2])
    for y in range(23, 27):
        c.p(1, y, cha[1])
        c.p(5, y, cha[1])
        for x in range(2, 5):
            c.p(x, y, crm[5] if y <= 25 else crm[4])
    c.p(3, 25, pk[3])  # adorable pink paw heart dot!
    c.hline(2, 4, 27, cha[1])

    # =========================================================================
    # 2) Plump Round Pastel Star Cushion nestled front-right (x=5..15, y=18..29)
    # =========================================================================
    star_mask_rows: dict[int, list[int]] = {
        18: [10, 11],                           # top rounded star tip
        19: [9, 10, 11, 12],
        20: [9, 10, 11, 12],
        21: [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],  # wide plump horizontal arms
        22: [6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
        23: [7, 8, 9, 10, 11, 12, 13, 14],
        24: [8, 9, 10, 11, 12, 13],             # chubby star waist
        25: [7, 8, 9, 10, 11, 12, 13, 14],
        26: [7, 8, 9, 10, 11, 12, 13, 14],      # splaying lower star legs
        27: [6, 7, 8, 9, 12, 13, 14, 15],       # outward diagonal star rays!
        28: [6, 7, 8, 13, 14, 15],
        29: [7, 14],
    }
    star_mask: set[tuple[int, int]] = set()
    for y, xs in star_mask_rows.items():
        for x in xs:
            star_mask.add((x, y))

    for (x, y) in sorted(star_mask):
        # Outline check: any 4-neighbor outside star_mask
        is_edge = any((x + dx, y + dy) not in star_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            if x <= 10 and y <= 22:
                c.p(x, y, yl[2])
            else:
                c.p(x, y, yl[1])
        else:
            if x <= 10 and y <= 22:
                c.p(x, y, crm[6])
            elif x <= 11 and y <= 24:
                c.p(x, y, yl[5])
            elif x <= 12 and y <= 26:
                c.p(x, y, yl[4])
            else:
                c.p(x, y, yl[3])

    # Cute tufted button / sleepy stitch in center of pastel star cushion
    c.p(10, 23, org[4])
    c.p(11, 23, yl[3])
    c.p(9, 22, crm[6])

    return c.save("mo2k-c03-plush-toy-pile")


GENERATORS = [
    ("mo2k-c03-bed-pillow-basket", "쿠션·베개 라탄 바구니", gen_bed_pillow_basket),
    ("mo2k-c03-headphone-stand", "원목 헤드폰 스탠드", gen_headphone_stand),
    ("mo2k-c03-desk-organizer-set", "데스크 문구 정리함 세트", gen_desk_organizer_set),
    ("mo2k-c03-calendar-desk", "탁상 캘린더 & 다이어리", gen_calendar_desk),
    ("mo2k-c03-tissue-box-wood", "원목 뚜껑 티슈 케이스", gen_tissue_box_wood),
    ("mo2k-c03-humidifier-mini", "무드등 미니 탁상 가습기", gen_humidifier_mini),
    ("mo2k-c03-slippers-pair", "침실 거실화 슬리퍼 1켤레", gen_slippers_pair),
    ("mo2k-c03-power-strip-box", "멀티탭 케이블 정리함", gen_power_strip_box),
    ("mo2k-c03-diary-lamp-vign", "스탠드·책·찻잔 침실 소품", gen_diary_lamp_vign),
    ("mo2k-c03-plush-toy-pile", "대형 인형 & 쿠션 코너", gen_plush_toy_pile),
]


def render_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    """Render clean 5x2 4x nearest-neighbor inspection board to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 180, 190
    board = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(board)

    for idx, (item_id, _ko, p) in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        # Dual-tone backdrop (dark left/top + warm mid floor card) to inspect outlines & alpha cleanly
        draw.rectangle([x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6], fill=(46, 52, 66, 255), outline=(76, 84, 104, 255))
        draw.rectangle([x0 + 10, y0 + 104, x0 + cell_w - 10, y0 + cell_h - 10], fill=(72, 66, 62, 255))

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short = item_id.replace("mo2k-c03-", "")
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {short} ({w}x{h})", fill=(232, 236, 244, 255))

        # Both 4x and 1x inset for crystal-clear silhouette check
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 26 + ((cell_h - 36) - im4.height) // 2
        board.alpha_composite(im4, (px, py))
        board.alpha_composite(im, (x0 + cell_w - 14 - w, y0 + 30))

    board.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, ko, fn in GENERATORS:
        out = fn()
        generated.append((item_id, ko, out))
    render_preview_4x(generated)
    print(f"Generated {len(generated)} sprites into {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
