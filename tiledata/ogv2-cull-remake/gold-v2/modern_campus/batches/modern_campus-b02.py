#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch modern_campus-b02.

10 campus interior furniture & architectural items authored individually with
authentic 3/4 orthographic physical depth, non-boxy silhouettes, rich material
shading, and strict hunter-gate.json palette lock (pv=0, av=0, pure_black=0).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Minimal pixel canvas with strict bounds & binary alpha primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = c

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


def draw_book_cart(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """1. mc-in-mc-book-cart (16x32): 3-tier wheeled wooden book return cart."""
    c = Canvas(16, 32)
    cha, dw, ink, kuro, st = R["cha"], R["darkwood"], R["ink"], R["kuro"], R["steel"]
    red, maple, blue, navy, grn, teal, org, wht = (
        R["red"], R["maple"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["white"]
    )

    # Grounded contact shadow under cart & casters
    c.hline(3, 13, 30, ink[0])
    c.hline(4, 12, 31, ink[0])

    # Curved side push-handles protruding at x=1 and x=14
    c.vline(1, 6, 10, cha[2])
    c.dot(1, 6, cha[5])
    c.dot(1, 7, cha[4])
    c.vline(14, 6, 10, cha[1])
    c.dot(14, 6, cha[4])

    # Side wooden cheek uprights (x=2 and x=13)
    c.vline(2, 5, 27, cha[2])
    c.vline(3, 6, 27, cha[4])
    c.vline(12, 6, 27, cha[3])
    c.vline(13, 5, 27, cha[1])
    c.dot(2, 5, cha[5])
    c.dot(13, 5, cha[3])

    # Deep 3/4 wooden top tray (y=6..11, lip y=11, eave shadow y=12)
    c.hline(3, 12, 5, cha[2])
    c.fill(3, 6, 12, 10, cha[5])
    c.hline(3, 12, 6, cha[4])
    c.hline(3, 12, 10, cha[6])
    c.hline(2, 13, 11, cha[7])
    c.dot(2, 11, cha[4])
    c.dot(13, 11, cha[3])
    c.hline(3, 12, 12, dw[1])

    # TWO distinct separated horizontal book piles on top tray (x=3..6 red, x=9..12 blue, wood visible at x=7..8!)
    # Left red pile (x=3..6, y=3..9)
    c.hline(3, 6, 3, red[2])
    c.fill(3, 4, 6, 5, red[4])
    c.hline(3, 6, 5, red[5])
    c.hline(3, 6, 6, wht[5])     # upper red book white pages
    c.hline(3, 6, 7, maple[4])   # lower crimson book
    c.hline(3, 6, 8, wht[4])     # lower pages
    c.dot(7, 5, red[2])
    c.dot(7, 7, cha[3])          # shadow between piles showing wood separation!
    c.hline(3, 7, 9, cha[3])

    # Right blue pile (x=9..12, y=5..10, slightly forward)
    c.hline(9, 12, 4, navy[1])
    c.fill(9, 5, 12, 6, blue[4])
    c.hline(9, 12, 6, blue[5])
    c.hline(9, 12, 7, wht[6])    # white page block
    c.hline(9, 12, 8, navy[3])   # second blue volume underneath
    c.hline(9, 12, 9, wht[4])
    c.hline(9, 12, 10, cha[3])

    # 3 recessed shelves on front (y=13..16, y=18..21, y=23..26)
    c.fill(3, 13, 12, 26, dw[0])

    # Shelf 1 spines (y=13..16)
    spines_1 = [
        (3, 13, red[3], red[4]),
        (4, 13, org[4], org[5]),
        (5, 14, blue[3], blue[4]),
        (6, 14, navy[3], navy[4]),
        (7, 13, wht[4], wht[5]),
        (8, 13, grn[3], grn[4]),
        (9, 14, maple[3], maple[4]),
        (11, 13, teal[3], teal[4]),
        (12, 14, blue[2], blue[3]),
    ]
    for x, yt, c_body, c_top in spines_1:
        c.vline(x, yt, 16, c_body)
        c.dot(x, yt, c_top)
    c.hline(3, 12, 17, cha[6])
    c.dot(3, 17, cha[4])
    c.dot(12, 17, cha[3])

    # Shelf 2 spines (y=18..21)
    spines_2 = [
        (3, 19, blue[3], blue[5]),
        (4, 18, blue[4], wht[5]),
        (5, 19, red[3], red[4]),
        (6, 18, grn[3], grn[5]),
        (7, 19, teal[2], teal[4]),
        (9, 18, org[3], org[5]),
        (10, 18, cha[6], cha[7]),
        (11, 19, navy[3], navy[5]),
        (12, 19, red[2], red[3]),
    ]
    for x, yt, c_body, c_top in spines_2:
        c.vline(x, yt, 21, c_body)
        c.dot(x, yt, c_top)
    c.hline(3, 12, 22, cha[5])

    # Shelf 3 spines (y=23..26)
    spines_3 = [
        (3, 24, teal[3], teal[4]),
        (4, 23, org[4], org[5]),
        (5, 23, maple[3], maple[4]),
        (6, 24, wht[3], wht[5]),
        (7, 23, blue[3], blue[4]),
        (8, 24, blue[2], blue[3]),
        (9, 23, grn[3], grn[4]),
        (10, 24, red[3], red[4]),
        (12, 24, cha[5], cha[6]),
    ]
    for x, yt, c_body, c_top in spines_3:
        c.vline(x, yt, 26, c_body)
        c.dot(x, yt, c_top)

    # Bottom wooden apron (y=27)
    c.hline(2, 13, 27, cha[4])
    c.dot(2, 27, cha[2])
    c.dot(13, 27, cha[1])

    # Swivel caster wheels (left x=3..5, right x=10..12, y=28..30)
    for wx in (3, 10):
        c.hline(wx, wx + 1, 28, st[4])
        c.dot(wx + 2, 28, st[2])
        c.hline(wx, wx + 1, 29, kuro[2])
        c.dot(wx, 29, kuro[4])
        c.dot(wx + 2, 29, kuro[0])
        c.hline(wx, wx + 1, 30, kuro[0])

    c.save("mc-in-mc-book-cart")


def draw_book_trolley(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """2. mc-in-mc-book-trolley (32x32): Low 2-bay wooden trolley with 3 flat book stacks."""
    c = Canvas(32, 32)
    cha, dw, ink, kuro, st = R["cha"], R["darkwood"], R["ink"], R["kuro"], R["steel"]
    red, maple, blue, navy, grn, teal, org, wht, crm = (
        R["red"], R["maple"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["white"], R["cream"]
    )

    # Grounded contact shadow (y=30..31)
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 8, 31, ink[0])
    c.hline(24, 28, 31, ink[0])

    # Bolted steel tubular push handles on left (x=1..2) & right (x=29..30)
    c.hline(1, 2, 10, st[5])
    c.vline(1, 10, 15, st[4])
    c.hline(1, 2, 15, st[2])
    c.hline(29, 30, 10, st[4])
    c.vline(30, 10, 15, st[2])
    c.hline(29, 30, 15, st[1])

    # Main low wooden body (x=3..28, y=7..27)
    # Deep 6px 3/4 wooden top deck (y=7..12, front lip y=13, eave shadow y=14)
    c.hline(4, 27, 6, cha[2])
    c.fill(3, 7, 28, 12, cha[5])
    c.hline(4, 27, 7, cha[4])
    c.hline(4, 27, 12, cha[6])
    for gx, gy in ((11, 8), (19, 8), (12, 11)):
        c.hline(gx, gx + 1, gy, cha[4])
    c.vline(3, 7, 27, cha[2])
    c.vline(4, 13, 26, cha[4])
    c.vline(27, 13, 26, cha[3])
    c.vline(28, 7, 27, cha[1])

    # Crisp front lip & under-lip shadow
    c.hline(3, 28, 13, cha[7])
    c.dot(3, 13, cha[4])
    c.dot(28, 13, cha[3])
    c.hline(4, 27, 14, dw[1])

    # THREE flat horizontal book piles sitting naturally in 3/4 view on the deep wooden deck
    # Stack 1 (Left, x=5..10, y=5..10): Red horizontal book stack (wide & flat, not upright box!)
    c.hline(5, 10, 4, red[2])
    c.fill(5, 5, 10, 6, red[4])     # 2px foreshortened 3/4 top cover
    c.dot(7, 5, wht[5])             # tiny library barcode sticker on cover
    c.dot(8, 5, wht[5])
    c.hline(5, 10, 7, wht[5])       # crisp white page block
    c.hline(5, 11, 8, maple[4])     # slightly offset second crimson book underneath
    c.hline(5, 11, 9, crm[4])       # lower page edge
    c.vline(5, 5, 9, red[3])
    c.hline(5, 11, 10, cha[3])      # deck contact shadow

    # Stack 2 (Center, x=13..19, y=6..11): Wide blue reference volumes placed slightly forward
    c.hline(13, 18, 5, navy[1])
    c.fill(13, 6, 18, 7, blue[4])   # foreshortened blue top cover
    c.hline(13, 18, 7, blue[5])
    c.hline(13, 18, 8, wht[6])      # top volume page fore-edge
    c.hline(13, 19, 9, navy[3])     # thicker navy encyclopedia underneath
    c.hline(14, 19, 10, crm[5])     # lower pages
    c.vline(13, 6, 10, blue[3])
    c.hline(13, 19, 11, cha[3])

    # Stack 3 (Right, x=21..26, y=5..10): Green textbook stack + orange bookmark tab
    c.hline(21, 26, 4, grn[1])
    c.fill(21, 5, 26, 6, grn[4])
    c.hline(21, 26, 6, grn[5])
    c.hline(21, 26, 7, wht[5])
    c.dot(24, 7, org[5])            # bookmark slip!
    c.hline(21, 26, 8, teal[3])     # second green-teal volume
    c.hline(21, 26, 9, wht[4])
    c.vline(26, 5, 9, grn[2])
    c.hline(21, 26, 10, cha[3])

    # Recessed 2-bay, 2-tier shelving (left bay x=5..14, center divider x=15..16, right bay x=17..26)
    c.fill(5, 15, 26, 25, dw[0])
    c.vline(15, 15, 26, cha[4])
    c.vline(16, 15, 26, cha[2])

    # Upper shelf tier (y=15..19, shelf board y=20)
    upper_left = [
        (5, 16, red[3], red[4]),
        (6, 16, red[4], wht[5]),
        (7, 15, blue[3], blue[5]),
        (8, 16, org[4], org[5]),
        (9, 15, grn[3], grn[4]),
        (10, 16, wht[4], wht[6]),
        (11, 15, navy[3], navy[4]),
        (12, 16, maple[3], maple[4]),
        (14, 16, teal[3], teal[4]),
    ]
    upper_right = [
        (17, 15, blue[4], blue[5]),
        (18, 15, blue[3], wht[5]),
        (19, 16, org[3], org[5]),
        (20, 16, red[3], red[5]),
        (21, 15, teal[3], teal[5]),
        (22, 16, cha[6], cha[7]),
        (23, 15, grn[3], grn[5]),
        (24, 16, navy[3], navy[4]),
    ]
    for x, yt, cb, ct in upper_left + upper_right:
        c.vline(x, yt, 19, cb)
        c.dot(x, yt, ct)
    # Leaning book at end of upper-right shelf
    c.dot(25, 17, maple[4])
    c.dot(25, 18, maple[3])
    c.dot(26, 18, maple[4])
    c.dot(26, 19, maple[3])

    c.hline(5, 14, 20, cha[6])
    c.hline(17, 26, 20, cha[6])

    # Lower shelf tier (y=21..25, bottom rail y=26..27)
    lower_left = [
        (5, 22, teal[3], teal[4]),
        (6, 21, navy[3], navy[5]),
        (7, 21, blue[3], blue[4]),
        (8, 22, crm[4], wht[6]),
        (9, 21, red[3], red[4]),
        (10, 22, maple[3], maple[4]),
        (11, 21, org[4], org[5]),
        (12, 22, grn[3], grn[4]),
        (13, 22, grn[2], grn[3]),
    ]
    lower_right = [
        (17, 22, org[4], org[5]),
        (18, 21, red[3], red[4]),
        (19, 21, wht[4], wht[5]),
        (20, 22, blue[3], blue[5]),
        (21, 22, navy[3], navy[4]),
        (22, 21, grn[3], grn[5]),
        (23, 22, teal[3], teal[4]),
        (24, 21, maple[3], maple[5]),
        (25, 22, cha[5], cha[7]),
        (26, 22, blue[2], blue[4]),
    ]
    for x, yt, cb, ct in lower_left + lower_right:
        c.vline(x, yt, 25, cb)
        c.dot(x, yt, ct)

    # Bottom deck rail (y=26..27)
    c.hline(3, 28, 26, cha[5])
    c.hline(3, 28, 27, cha[2])
    c.dot(3, 26, cha[3])
    c.dot(28, 26, cha[2])

    # 4 heavy-duty swivel casters
    for rx in (9, 21):
        c.hline(rx, rx + 1, 28, kuro[1])
        c.hline(rx, rx + 1, 29, ink[0])
    for wx in (5, 24):
        c.hline(wx, wx + 2, 28, st[4])
        c.dot(wx, 28, st[5])
        c.hline(wx, wx + 1, 29, kuro[3])
        c.dot(wx + 2, 29, kuro[1])
        c.dot(wx, 29, st[5])
        c.hline(wx, wx + 1, 30, kuro[1])

    c.save("mc-in-mc-book-trolley")


def draw_cabinet_glass(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """3. mc-in-mc-cabinet-glass (32x32): Classroom glass-door textbook cabinet."""
    c = Canvas(32, 32)
    cha, dw, soil, ink, st, gl = R["cha"], R["darkwood"], R["soil"], R["ink"], R["steel"], R["glass"]
    red, blue, navy, grn, teal, org, wht, crm = (
        R["red"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["white"], R["cream"]
    )

    # Contact shadow
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 8, 31, ink[0])
    c.hline(23, 28, 31, ink[0])

    # Deep 5px wooden top plane (y=2..6, projecting cornice lip y=7, eave shadow y=8)
    c.hline(3, 28, 2, cha[2])
    c.fill(3, 3, 28, 6, cha[5])
    c.hline(3, 28, 3, cha[4])
    c.hline(3, 28, 6, cha[6])
    c.hline(12, 15, 4, cha[4])
    c.hline(21, 24, 5, cha[4])

    # Small classroom chalk/file box resting on top-left corner (x=5..9, y=1..5)
    c.hline(5, 9, 1, blue[2])
    c.fill(5, 2, 9, 3, blue[4])
    c.hline(5, 9, 3, wht[5])
    c.hline(5, 9, 4, blue[3])
    c.hline(5, 10, 5, cha[3])

    # Projecting top cornice lip (x=2..29, y=7) & overhang shadow (y=8)
    c.hline(2, 29, 7, cha[7])
    c.dot(2, 7, cha[4])
    c.dot(29, 7, cha[2])
    c.hline(3, 28, 8, dw[0])

    # Outer cabinet stiles (x=3..28, y=8..29)
    c.vline(3, 8, 29, cha[2])
    c.vline(4, 9, 28, cha[4])
    c.vline(27, 9, 28, cha[3])
    c.vline(28, 8, 29, cha[1])

    # Upper twin glass doors with distinct inner wooden door frames (x=5..14 & x=17..26, y=9..19)
    for gx0, gx1 in ((5, 14), (17, 26)):
        c.fill(gx0, 9, gx1, 19, cha[4])
        c.fill(gx0 + 1, 10, gx1 - 1, 18, gl[1])

    # Internal shelf visible behind glass at y=14
    c.hline(6, 13, 14, cha[4])
    c.hline(18, 25, 14, cha[4])

    # Textbooks & ring binders inside glass shelf 1 (y=11..13)
    binders_top = [
        (7, blue[4], wht[5]),
        (8, teal[4], wht[5]),
        (9, red[3], crm[4]),
        (10, red[4], wht[5]),
        (11, org[4], wht[5]),
        (12, navy[4], crm[4]),
        (19, grn[4], wht[5]),
        (20, blue[4], wht[5]),
        (21, cha[6], crm[5]),
        (22, red[4], wht[5]),
        (24, navy[4], wht[5]),
    ]
    for x, cb, cl in binders_top:
        c.vline(x, 11, 13, cb)
        c.dot(x, 12, cl)

    # Textbooks & file stacks inside glass shelf 2 (y=16..18)
    binders_mid = [
        (7, teal[4], wht[5]),
        (8, navy[4], wht[5]),
        (9, crm[4], blue[4]),
        (11, org[4], wht[5]),
        (12, grn[4], crm[4]),
        (19, red[4], wht[5]),
        (20, blue[4], wht[5]),
        (21, teal[4], crm[5]),
    ]
    for x, cb, cl in binders_mid:
        c.vline(x, 16, 18, cb)
        c.dot(x, 17, cl)
    # Horizontal stacked workbooks on bottom-right glass shelf (x=22..24, y=16..18)
    c.hline(22, 24, 16, org[4])
    c.hline(22, 24, 17, wht[5])
    c.hline(22, 24, 18, blue[4])

    # Clean glass pane corner glints & top rim highlight (reads unmistakably as glass pane!)
    for gx0, gx1 in ((6, 13), (18, 25)):
        c.hline(gx0, gx1, 10, gl[3])
        c.dot(gx0, 10, wht[6])
        c.dot(gx0 + 1, 10, gl[5])
        c.dot(gx0, 11, gl[5])
        c.dot(gx0, 15, gl[5])
        c.dot(gx0 + 1, 15, gl[4])
        c.vline(gx1, 10, 18, gl[2])

    # Center wooden door meeting stile (x=15..16, y=9..19) + silver glass-door handles
    c.vline(15, 9, 19, cha[5])
    c.vline(16, 9, 19, cha[3])
    c.dot(14, 15, wht[6])
    c.dot(17, 15, st[5])

    # Projecting waist ledge (x=2..29, y=20..21)
    c.hline(2, 29, 20, cha[6])
    c.dot(2, 20, cha[4])
    c.dot(29, 20, cha[2])
    c.hline(4, 27, 21, dw[1])

    # Lower closed double wooden doors (y=22..28) with recessed panels & silver handles
    c.fill(5, 22, 14, 28, cha[4])
    c.fill(17, 22, 26, 28, cha[4])
    c.vline(15, 22, 28, cha[3])
    c.vline(16, 22, 28, dw[1])

    for lx, rx in ((6, 12), (19, 25)):
        c.hline(lx, rx, 23, cha[2])
        c.vline(lx, 23, 27, cha[2])
        c.fill(lx + 1, 24, rx, 27, soil[3])
        c.hline(lx + 1, rx, 27, cha[5])
        c.vline(rx, 24, 27, cha[5])

    c.vline(13, 24, 25, st[5])
    c.dot(13, 24, wht[6])
    c.vline(18, 24, 25, st[5])
    c.dot(18, 24, wht[6])

    # Plinth bracket feet (y=29..30) with cutout center arch
    c.hline(3, 28, 29, cha[2])
    c.hline(9, 22, 29, dw[0])
    c.hline(3, 7, 30, cha[1])
    c.hline(24, 28, 30, cha[1])

    c.save("mc-in-mc-cabinet-glass")


def draw_club_shelf(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """4. mc-in-mc-club-shelf (32x32): Clubroom 2-bay open utility shelf with boxes & balls."""
    c = Canvas(32, 32)
    aka, cha, dw, ink, st, kuro = R["aka"], R["cha"], R["darkwood"], R["ink"], R["steel"], R["kuro"]
    red, blue, navy, grn, teal, org, wht, crm = (
        R["red"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["white"], R["cream"]
    )

    # Contact shadow around open post legs
    c.hline(3, 29, 30, ink[0])
    c.hline(3, 6, 31, ink[0])
    c.hline(15, 17, 31, ink[0])
    c.hline(26, 29, 31, ink[0])

    # Deep 5px wooden top shelf board (x=2..29, y=5..9, front lip y=10, shadow y=11)
    c.hline(3, 28, 5, aka[2])
    c.fill(2, 6, 29, 9, aka[5])
    c.hline(3, 28, 6, aka[4])
    c.hline(3, 28, 9, aka[6])
    c.hline(2, 29, 10, aka[7])
    c.dot(2, 10, aka[4])
    c.dot(29, 10, aka[3])
    c.hline(3, 28, 11, dw[0])

    # TOP CLUTTER: Two boxes + a round sports ball breaking the upper silhouette (y=1..8)!
    # Box 1 (Left x=4..11, y=1..7): Cardboard storage box with lid & white label
    c.hline(5, 10, 1, cha[3])
    c.fill(4, 2, 11, 3, cha[6])
    c.hline(4, 11, 3, cha[7])
    c.fill(5, 4, 10, 7, cha[5])
    c.vline(4, 2, 7, cha[3])
    c.vline(11, 2, 7, cha[2])
    c.fill(6, 5, 8, 6, wht[5])
    c.hline(4, 11, 8, aka[3])

    # Box 2 (Center x=12..17, y=3..8): Blue plastic club equipment case
    c.hline(13, 17, 3, navy[1])
    c.fill(12, 4, 17, 5, blue[4])
    c.hline(12, 17, 5, blue[5])
    c.fill(12, 6, 17, 7, blue[3])
    c.dot(14, 6, wht[5])
    c.dot(15, 6, st[5])
    c.vline(17, 4, 7, navy[1])
    c.hline(12, 18, 8, aka[3])

    # Ball on top-right (x=21..26, y=2..7): Smooth spherical 6x6 orange basketball (no gift-ribbon cross!)
    c.hline(22, 25, 2, org[4])
    c.fill(21, 3, 26, 6, org[4])
    c.hline(22, 25, 7, org[2])
    # Spherical upper-left highlight & lower-right crescent shade
    c.dot(22, 3, org[5])
    c.dot(23, 3, org[5])
    c.dot(22, 4, org[5])
    c.dot(26, 3, org[3])
    c.vline(26, 4, 6, org[2])
    c.hline(23, 25, 6, org[3])
    # Subtle curved seam arc (reads as spherical sports ball!)
    c.dot(24, 3, org[3])
    c.dot(25, 4, org[3])
    c.dot(24, 5, org[2])
    c.hline(22, 26, 8, aka[3])

    # Open frame posts (left x=2..3, center x=15..16, right x=28..29) down to y=30
    c.vline(2, 6, 30, aka[2])
    c.vline(3, 11, 30, aka[4])
    c.vline(28, 11, 30, aka[3])
    c.vline(29, 6, 30, aka[1])

    # Dark recessed interior across 3 open tiers (y=12..27)
    c.fill(4, 12, 27, 27, dw[0])
    c.vline(15, 11, 29, aka[4])
    c.vline(16, 11, 29, aka[2])

    # Horizontal shelf planks: tier 1 y=16, tier 2 y=22, tier 3 y=28
    for sy in (16, 22, 28):
        c.hline(3, 14, sy, aka[6])
        c.hline(17, 28, sy, aka[6])
        if sy < 28:
            c.hline(4, 14, sy + 1, dw[1])
            c.hline(17, 27, sy + 1, dw[1])

    # --- TIER 1 CLUTTER (y=12..15) ---
    for x, yt, cb, ct in (
        (4, 12, red[3], red[4]),
        (5, 13, org[4], org[5]),
        (6, 12, blue[4], blue[5]),
        (7, 12, navy[3], wht[5]),
        (8, 13, grn[3], grn[4]),
    ):
        c.vline(x, yt, 15, cb)
        c.dot(x, yt, ct)
    c.fill(10, 13, 13, 15, crm[4])
    c.hline(10, 13, 13, wht[5])
    c.dot(11, 14, cha[3])

    # Right bay tier 1: green tote bin (x=17..21) + crisp 4x4 round white soccer ball (x=23..26)
    c.fill(17, 13, 21, 15, grn[3])
    c.hline(17, 21, 13, grn[5])
    c.hline(18, 20, 14, grn[1])
    c.hline(24, 25, 12, wht[6])
    c.fill(23, 13, 26, 14, wht[5])
    c.hline(24, 25, 15, crm[3])
    c.dot(23, 13, wht[6])
    c.dot(25, 13, kuro[2])
    c.dot(24, 14, kuro[2])

    # --- TIER 2 CLUTTER (y=18..21) ---
    c.fill(4, 18, 9, 21, cha[5])
    c.hline(4, 9, 18, cha[7])
    c.hline(6, 7, 19, cha[2])
    c.vline(11, 18, 21, teal[4])
    c.vline(12, 19, 21, org[4])
    c.vline(13, 18, 21, red[4])
    c.dot(11, 18, wht[5])
    c.dot(13, 18, red[5])

    c.hline(17, 21, 19, blue[4])
    c.hline(17, 21, 20, wht[5])
    c.hline(17, 21, 21, org[4])
    c.fill(22, 18, 26, 21, red[3])
    c.hline(22, 26, 18, red[4])
    c.dot(24, 19, wht[6])
    c.hline(23, 25, 20, wht[6])
    c.dot(24, 21, wht[6])

    # --- TIER 3 CLUTTER (y=24..27) ---
    # Left bay: blue crate (x=4..8) + crisp 4x4 round yellow-orange ball (x=10..13, y=24..27)
    c.fill(4, 24, 8, 27, blue[3])
    c.hline(4, 8, 24, blue[5])
    c.hline(5, 7, 25, navy[1])
    c.hline(11, 12, 24, org[5])
    c.fill(10, 25, 13, 26, org[4])
    c.dot(10, 25, cha[7])
    c.dot(13, 26, org[3])
    c.hline(11, 12, 27, org[3])

    # Right bay: teal storage box (x=17..21) + thick album/books (x=22..26)
    c.fill(17, 24, 21, 27, teal[3])
    c.hline(17, 21, 24, teal[5])
    c.dot(19, 25, wht[5])
    for x, cb, ct in (
        (22, navy[3], navy[5]),
        (23, cha[5], cha[7]),
        (24, red[3], red[5]),
        (25, grn[3], grn[5]),
        (26, wht[4], wht[6]),
    ):
        c.vline(x, 24, 27, cb)
        c.dot(x, 24, ct)

    c.save("mc-in-mc-club-shelf")


def draw_cork_board(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """5. mc-in-mc-cork-board (32x32): Wood-framed cork bulletin board with 7 colored sheets."""
    c = Canvas(32, 32)
    cha, soil, aka, kuro, st = R["cha"], R["soil"], R["aka"], R["kuro"], R["steel"]
    org, pink, gl, blue, red, grn, teal, wht = (
        R["orange"], R["pink"], R["glass"], R["blue"], R["red"], R["green"], R["teal"], R["white"]
    )

    # Metal wall-mounting brackets on top (x=7..8 & x=23..24, y=3..4)
    for bx in (7, 23):
        c.hline(bx, bx + 1, 3, st[5])
        c.dot(bx, 4, st[3])
        c.dot(bx + 1, 4, st[2])

    # Class B slim physical depth: 2px 3/4 top edge of wood frame (y=4..5) + front frame bevel (y=6)
    c.hline(2, 29, 4, cha[3])
    c.hline(1, 30, 5, cha[6])
    c.dot(1, 5, cha[4])
    c.dot(30, 5, cha[3])
    c.hline(1, 30, 6, cha[7])
    c.dot(1, 6, cha[5])
    c.dot(30, 6, cha[3])

    # Side wooden frame stiles (x=1..2 and x=29..30, y=5..26)
    c.vline(1, 6, 26, cha[3])
    c.vline(2, 6, 25, cha[5])
    c.vline(29, 6, 25, cha[4])
    c.vline(30, 6, 26, cha[2])

    # Textured brown cork surface (x=3..28, y=7..24)
    c.fill(3, 7, 28, 24, cha[4])
    for y in range(7, 25):
        for x in range(3, 29):
            h = (x * 7 + y * 13) % 11
            if h in (0, 1):
                c.dot(x, y, soil[3])
            elif h == 2:
                c.dot(x, y, aka[4])
            elif h == 3:
                c.dot(x, y, cha[3])
            elif h == 4:
                c.dot(x, y, soil[4])

    # Inner recessed frame shadow along top (y=7) & left (x=3) of cork
    c.hline(3, 28, 7, cha[2])
    c.vline(3, 7, 24, cha[2])

    def flyer(
        x0: int, y0: int, x1: int, y1: int,
        c_main: tuple[int, int, int, int],
        c_hi: tuple[int, int, int, int],
        c_fold: tuple[int, int, int, int],
        pin_c: tuple[int, int, int, int],
        dog_ear: bool = False,
    ) -> None:
        c.hline(x0 + 1, x1 + 1, y1 + 1, cha[1])
        c.vline(x1 + 1, y0 + 1, y1 + 1, cha[1])
        c.fill(x0, y0, x1, y1, c_main)
        c.hline(x0, x1, y0, c_hi)
        c.vline(x0, y0, y1, c_hi)
        if dog_ear:
            c.dot(x1, y1, cha[2])
            c.dot(x1 - 1, y1, c_fold)
            c.dot(x1, y1 - 1, c_fold)
        else:
            c.hline(x0 + 1, x1, y1, c_fold)
        px = (x0 + x1) // 2
        c.dot(px, y0, pin_c)

    # SEVEN distinct colored paper blocks (yellow/amber, pink, sky-blue) + jewel-tone pushpins, zero text
    flyer(4, 8, 8, 14, org[5], cha[7], org[4], red[2], dog_ear=True)
    flyer(10, 9, 13, 13, pink[4], pink[5], pink[3], blue[3])
    flyer(15, 8, 20, 14, gl[5], gl[6], gl[4], red[3])
    flyer(22, 9, 26, 14, cha[7], wht[6], org[5], grn[3], dog_ear=True)
    flyer(5, 16, 10, 22, blue[5], gl[6], gl[4], red[3])
    flyer(12, 15, 17, 22, pink[4], pink[5], pink[3], teal[2], dog_ear=True)
    flyer(19, 16, 25, 22, org[5], cha[7], org[4], blue[2])

    # Projecting wooden bottom pin/chalk rail ledge (x=0..31, y=25..27)
    c.hline(0, 31, 25, cha[7])
    c.dot(0, 25, cha[4])
    c.dot(31, 25, cha[3])
    c.hline(0, 31, 26, cha[5])
    c.hline(1, 30, 27, cha[2])
    c.hline(24, 26, 24, blue[4])
    c.dot(27, 24, wht[5])

    # Crisp wall drop shadow under projecting bottom rail (y=28..29)
    c.hline(2, 30, 28, kuro[1])
    c.hline(3, 29, 29, kuro[2])

    c.save("mc-in-mc-cork-board")


def draw_dorm_desk(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """6. mc-in-mc-dorm-desk (32x32): Light-wood dorm desk + top book hutch, lamp & laptop."""
    c = Canvas(32, 32)
    cha, aka, dw, ink, st, gl = R["cha"], R["aka"], R["darkwood"], R["ink"], R["steel"], R["glass"]
    red, blue, navy, grn, teal, org, wht, crm = (
        R["red"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["white"], R["cream"]
    )

    # Grounded contact shadow around open desk legs
    c.hline(2, 6, 30, ink[0])
    c.hline(25, 29, 30, ink[0])
    c.hline(3, 6, 31, ink[0])
    c.hline(26, 29, 31, ink[0])
    c.hline(5, 26, 28, ink[0])

    # --- UPPER HUTCH BOOKSHELF (x=3..28, y=2..13) ---
    c.hline(4, 27, 2, cha[4])
    c.fill(3, 3, 28, 4, cha[6])
    c.hline(9, 12, 3, cha[5])
    c.hline(20, 23, 4, cha[5])
    c.hline(3, 28, 5, cha[7])
    c.dot(3, 5, cha[5])
    c.dot(28, 5, cha[4])
    c.hline(4, 27, 6, cha[3])

    # Small alarm clock resting on top-right of hutch (x=22..25, y=1..4) breaking top line!
    c.hline(23, 24, 1, red[3])
    c.fill(22, 2, 25, 3, red[4])
    c.hline(23, 24, 2, wht[6])
    c.hline(22, 25, 4, cha[4])

    # Hutch side uprights & dark recessed back panel (y=6..13)
    c.vline(3, 3, 13, cha[3])
    c.vline(4, 6, 13, cha[5])
    c.vline(27, 6, 13, cha[4])
    c.vline(28, 3, 13, cha[2])
    c.fill(5, 7, 26, 12, dw[1])

    # Row of colorful textbooks & binders on upper rear shelf (x=9..23, y=7..12)
    hutch_books = [
        (9, 8, teal[3], teal[5]),
        (10, 7, navy[3], navy[5]),
        (11, 7, blue[4], blue[5]),
        (12, 7, blue[3], wht[5]),
        (13, 8, red[3], red[5]),
        (14, 7, org[4], org[5]),
        (15, 8, crm[4], wht[6]),
        (16, 7, grn[3], grn[5]),
        (17, 8, teal[4], teal[5]),
        (19, 8, red[4], red[5]),
        (20, 7, navy[4], wht[5]),
        (21, 7, cha[5], cha[7]),
        (22, 8, grn[3], grn[4]),
    ]
    for x, yt, cb, ct in hutch_books:
        c.vline(x, yt, 12, cb)
        c.dot(x, yt, ct)
    # White mug/pen cup on hutch right (x=24..25, y=9..12)
    c.fill(24, 10, 25, 12, wht[5])
    c.dot(24, 9, org[4])
    c.dot(25, 9, blue[4])

    # --- DEEP 3/4 LIGHT-WOOD DESKTOP (x=1..30, y=13..18, front lip y=19) ---
    c.hline(2, 29, 13, cha[4])
    c.fill(1, 14, 30, 18, cha[6])
    c.hline(2, 29, 18, cha[7])
    c.vline(1, 14, 19, cha[3])
    c.vline(30, 14, 19, cha[2])
    c.hline(1, 30, 19, aka[7])
    c.dot(1, 19, cha[4])
    c.dot(30, 19, cha[3])

    # Warm lamp light pool on desktop surface
    c.fill(6, 15, 10, 17, cha[7])

    # Articulated Desk Lamp on left of desktop (x=4..9, y=9..17)
    c.hline(4, 7, 17, teal[2])
    c.hline(5, 6, 16, teal[4])
    c.vline(5, 11, 15, st[5])
    c.dot(6, 10, st[6])
    c.hline(7, 8, 9, teal[4])
    c.hline(7, 9, 10, teal[5])
    c.hline(8, 9, 11, org[5])

    # Open Laptop clump in center of desktop (x=12..20, y=11..17)
    c.fill(13, 11, 20, 14, st[1])
    c.fill(14, 12, 19, 13, gl[5])
    c.hline(14, 17, 12, gl[6])
    c.dot(15, 12, wht[6])
    c.fill(12, 15, 20, 17, st[5])
    c.hline(13, 19, 16, st[2])
    c.hline(12, 20, 17, st[6])

    # Notebook + mouse on right of desktop (x=22..27, y=15..17)
    c.fill(22, 15, 25, 17, red[4])
    c.hline(22, 25, 17, wht[5])
    c.vline(27, 16, 17, wht[6])

    # --- OPEN-KNEEHOLE UNDERFRAME + SINGLE FRONT DRAWER (y=20..30) ---
    c.hline(2, 29, 20, dw[1])

    c.vline(5, 21, 27, cha[2])
    c.vline(6, 21, 27, cha[3])
    c.vline(25, 21, 27, cha[3])
    c.vline(26, 21, 27, cha[2])
    c.hline(6, 25, 26, cha[2])

    c.vline(2, 20, 30, cha[3])
    c.vline(3, 20, 30, cha[6])
    c.vline(4, 20, 29, cha[4])
    c.vline(27, 20, 29, cha[4])
    c.vline(28, 20, 30, cha[5])
    c.vline(29, 20, 30, cha[2])

    # Single wide front drawer under desktop (x=5..26, y=21..23)
    c.hline(5, 26, 21, cha[6])
    c.fill(5, 22, 26, 23, cha[5])
    c.hline(5, 26, 24, cha[2])
    c.hline(14, 17, 22, st[5])
    c.dot(15, 22, wht[6])
    c.hline(14, 17, 23, cha[3])

    c.save("mc-in-mc-dorm-desk")


def draw_dorm_dresser(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """7. mc-in-mc-dorm-dresser (32x32): Low & wide 3-drawer warm light-birch dresser + props."""
    c = Canvas(32, 32)
    cha, aka, earth, ink, st = R["cha"], R["aka"], R["earth"], R["ink"], R["steel"]
    fol, grn, tile, red, teal, wht = (
        R["foliage"], R["green"], R["tile"], R["red"], R["teal"], R["white"]
    )

    # Contact shadow under splayed short legs
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 7, 31, ink[0])
    c.hline(25, 28, 31, ink[0])

    # Low & wide warm light-birch/ash wooden body (x=2..29, y=8..28)
    # Deep 6px 3/4 top plane (y=8..13, crisp lip y=14, overhang shadow y=15)
    c.hline(3, 28, 8, earth[2])
    c.fill(2, 9, 29, 13, cha[6])
    c.hline(3, 28, 9, earth[4])
    c.hline(3, 28, 13, cha[7])
    c.dot(11, 11, earth[4])
    c.hline(18, 20, 10, earth[4])

    c.vline(2, 9, 28, cha[3])
    c.vline(3, 15, 27, earth[4])
    c.vline(28, 15, 27, earth[3])
    c.vline(29, 9, 28, cha[2])

    c.hline(2, 29, 14, aka[7])
    c.dot(2, 14, cha[5])
    c.dot(29, 14, cha[4])
    c.hline(3, 28, 15, cha[3])

    # --- THREE PROPS ON TOP OF DRESSER (potted plant, storage box, book stack) ---
    # 1. Potted houseplant on left (x=4..10, y=2..11)
    c.hline(6, 8, 2, fol[5])
    c.hline(4, 9, 3, fol[4])
    c.dot(5, 3, fol[6])
    c.dot(8, 3, fol[5])
    c.hline(4, 10, 4, fol[3])
    c.dot(4, 4, fol[5])
    c.dot(7, 4, fol[6])
    c.hline(3, 10, 5, fol[2])
    c.dot(5, 5, fol[4])
    c.dot(9, 5, fol[4])
    c.hline(5, 9, 6, fol[1])
    c.dot(4, 6, grn[4])
    c.dot(10, 6, fol[3])
    c.hline(5, 9, 7, aka[5])
    c.dot(9, 7, aka[3])
    c.fill(5, 8, 9, 10, aka[4])
    c.vline(5, 8, 10, aka[5])
    c.vline(9, 8, 10, aka[2])
    c.hline(6, 8, 11, aka[3])
    c.hline(5, 10, 12, earth[3])

    # 2. Small keepsake box in center (x=12..18, y=6..11)
    c.hline(13, 17, 6, tile[2])
    c.fill(12, 7, 18, 8, tile[5])
    c.hline(12, 18, 8, tile[6])
    c.fill(12, 9, 18, 11, tile[4])
    c.vline(12, 7, 11, tile[3])
    c.vline(18, 7, 11, tile[2])
    c.dot(15, 9, wht[6])
    c.hline(13, 18, 12, earth[3])

    # 3. Stacked books on right (x=20..26, y=7..12)
    c.hline(21, 25, 7, red[2])
    c.fill(20, 8, 25, 9, red[4])
    c.hline(21, 25, 10, wht[5])
    c.hline(20, 26, 11, teal[4])
    c.hline(21, 26, 12, wht[4])
    c.dot(20, 11, teal[2])
    c.dot(26, 11, teal[2])

    # --- 3 WIDE DRAWER TIERS ON FRONT (y=16..19, y=20..23, y=24..27) ---
    for dy in (16, 20, 24):
        c.hline(4, 27, dy, cha[7])
        c.fill(4, dy + 1, 27, dy + 2, earth[5])
        c.vline(4, dy, dy + 2, earth[4])
        c.vline(27, dy, dy + 2, earth[3])
        c.hline(4, 27, dy + 3, cha[3])
        c.hline(12, 15, dy + 1, earth[4])
        c.hline(17, 20, dy + 2, cha[6])
        # Twin steel knob dots per drawer (x=9 & x=22)
        for kx in (9, 22):
            c.dot(kx, dy + 1, wht[6])
            c.dot(kx + 1, dy + 1, st[3])
            c.dot(kx, dy + 2, earth[2])

    # Bottom rail & short splayed wooden feet (y=28..30)
    c.hline(2, 29, 28, cha[4])
    c.hline(4, 6, 29, earth[4])
    c.hline(4, 5, 30, cha[3])
    c.hline(25, 27, 29, earth[3])
    c.hline(26, 27, 30, cha[2])

    c.save("mc-in-mc-dorm-dresser")


def draw_hall_locker(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """8. mc-in-mc-hall-locker (32x32): Blue-grey steel corridor locker bank (6 doors, vents)."""
    c = Canvas(32, 32)
    tile, st, kaw, asp, ink, wht = (
        R["tile"], R["steel"], R["kawara"], R["asphalt"], R["ink"], R["white"]
    )

    # Contact shadow
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 28, 31, ink[0])

    # Wide brushed blue-grey steel top plate (x=2..29, y=3..8, crisp lip y=8, shadow y=9)
    c.hline(3, 28, 3, tile[1])
    c.fill(2, 4, 29, 7, tile[4])
    c.hline(3, 28, 4, tile[3])
    c.hline(3, 28, 7, tile[5])
    c.vline(11, 4, 7, tile[3])
    c.vline(20, 4, 7, tile[3])
    c.hline(5, 8, 5, tile[5])
    c.hline(14, 17, 6, tile[5])
    c.hline(2, 29, 8, tile[6])
    c.dot(2, 8, tile[3])
    c.dot(29, 8, tile[2])

    # Main steel cabinet frame + crisp top overhang shadow at y=9
    c.fill(2, 9, 29, 28, tile[1])
    c.hline(3, 28, 9, tile[0])
    c.vline(2, 4, 28, tile[1])
    c.vline(29, 4, 28, st[0])
    c.vline(11, 9, 28, tile[2])
    c.vline(20, 9, 28, tile[2])
    c.hline(3, 28, 19, tile[1])

    # 6 Locker compartments (3 columns x 2 rows = 6 doors!), each slightly different blue-grey tone
    door_specs = [
        (3, 10, 10, 18, tile[3], tile[4], tile[5]),
        (12, 10, 19, 18, kaw[4], kaw[5], tile[5]),
        (21, 10, 28, 18, st[3], st[4], st[5]),
        (3, 20, 10, 28, st[3], st[4], tile[5]),
        (12, 20, 19, 28, tile[4], tile[5], tile[6]),
        (21, 20, 28, 28, kaw[3], kaw[4], kaw[5]),
    ]

    for x0, y0, x1, y1, c_sh, c_mid, c_hi in door_specs:
        c.fill(x0, y0, x1, y1, c_mid)
        c.hline(x0, x1, y0, c_hi)
        c.vline(x0, y0, y1, c_hi)
        c.vline(x1, y0, y1, c_sh)
        c.hline(x0, x1, y1, c_sh)

        # Three horizontal louver vent slits
        for vy in (y0 + 2, y0 + 4, y0 + 6):
            c.hline(x0 + 2, x1 - 2, vy, tile[0])
        c.hline(x0 + 2, x1 - 2, y0 + 3, c_hi)
        c.hline(x0 + 2, x1 - 2, y0 + 5, c_hi)

        # Tiny number tag & recessed latch handle
        c.dot(x0 + 2, y0 + 1, wht[4])
        c.vline(x1 - 1, y0 + 5, y0 + 6, st[1])
        c.dot(x1 - 2, y0 + 6, wht[5])

    # Recessed dark steel plinth base & leveling feet (y=29..30)
    c.hline(3, 28, 29, asp[1])
    c.hline(3, 5, 30, asp[0])
    c.hline(14, 17, 30, asp[0])
    c.hline(26, 28, 30, asp[0])

    c.save("mc-in-mc-hall-locker")


def draw_trophy_case(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """9. mc-in-mc-trophy-case (32x32): Wood & glass display cabinet with gold cups & silver shields."""
    c = Canvas(32, 32)
    dw, wood, brick, cha, ink, st, gl = (
        R["darkwood"], R["wood"], R["brick"], R["cha"], R["ink"], R["steel"], R["glass"]
    )
    org, blue, wht = R["orange"], R["blue"], R["white"]

    # Contact shadow
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 8, 31, ink[0])
    c.hline(23, 28, 31, ink[0])

    # Ceremonial stepped pediment crest at top center (x=9..22, y=1..2)
    c.hline(10, 21, 1, dw[2])
    c.hline(9, 22, 2, wood[4])
    c.hline(13, 18, 2, org[4])

    # Deep 5px rich mahogany top plane (x=3..28, y=3..6, projecting cornice y=7, shadow y=8)
    c.fill(3, 3, 28, 6, wood[3])
    c.hline(3, 28, 3, wood[2])
    c.hline(4, 27, 6, wood[4])
    c.hline(7, 10, 4, brick[2])
    c.hline(21, 24, 5, brick[2])
    c.hline(2, 29, 7, wood[5])
    c.dot(2, 7, wood[3])
    c.dot(29, 7, wood[2])
    c.hline(3, 28, 8, dw[0])

    # Outer mahogany frame stiles (x=3..28, y=8..29)
    c.vline(3, 8, 29, dw[1])
    c.vline(4, 9, 28, wood[3])
    c.vline(27, 9, 28, wood[2])
    c.vline(28, 8, 29, dw[0])

    # Panoramic glass vitrine (y=9..22) with 3 trophy display shelves (shelves at y=13, y=18, y=22)
    c.fill(5, 9, 14, 22, gl[0])
    c.fill(17, 9, 26, 22, gl[0])
    for sy in (13, 18):
        c.hline(5, 14, sy, gl[3])
        c.hline(17, 26, sy, gl[3])

    # Clean glass corner glints in open corners (never colliding with trophies!)
    for gx in (5, 17):
        c.dot(gx, 9, wht[6])
        c.dot(gx + 1, 9, gl[5])
        c.dot(gx, 10, gl[5])
        c.dot(gx, 14, gl[4])
        c.dot(gx, 19, gl[4])
    c.vline(14, 9, 22, gl[2])
    c.vline(26, 9, 22, gl[2])

    # --- SHELF 1 TROPHIES (y=9..12): Grand Gold Cup + Silver Crest Shield ---
    # Left pane: Grand Gold Championship Cup (x=8..12, y=9..12)
    c.hline(9, 11, 9, cha[7])
    c.hline(8, 12, 10, org[5])   # curved handles out to x=8 and x=12!
    c.dot(10, 9, wht[6])
    c.dot(10, 10, cha[7])
    c.dot(10, 11, org[4])        # goblet stem
    c.hline(9, 11, 12, org[3])   # pedestal

    # Right pane: Heraldic Silver Shield (x=19..21) + Gold Goblet (x=23..25)
    c.hline(19, 21, 9, st[6])
    c.fill(19, 10, 21, 11, st[5])
    c.dot(19, 9, wht[6])
    c.dot(20, 12, st[4])         # pointed shield tip
    c.hline(23, 25, 10, cha[7])
    c.dot(24, 11, org[4])
    c.hline(23, 25, 12, org[3])

    # --- SHELF 2 TROPHIES (y=14..17): Silver Shield Plaque + Tall Gold Cup w/ Ribbon ---
    # Left pane: Silver Shield on crimson plaque (x=7..10) + small gold cup (x=12..13)
    c.fill(7, 14, 10, 17, brick[2])
    c.fill(8, 15, 9, 16, st[6])
    c.dot(8, 15, wht[6])
    c.hline(12, 13, 15, cha[7])
    c.dot(12, 16, org[4])
    c.hline(12, 13, 17, org[3])

    # Right pane: Gold Loving Cup with blue winner ribbon (x=18..22) + Silver Medal Shield (x=24..25)
    c.hline(19, 21, 14, cha[7])
    c.hline(18, 22, 15, org[5])
    c.dot(20, 14, wht[6])
    c.dot(20, 16, org[4])
    c.dot(19, 16, blue[4])       # blue ribbon tail
    c.hline(19, 21, 17, org[3])
    c.fill(24, 15, 25, 17, st[5])
    c.dot(24, 15, wht[6])

    # --- SHELF 3 TROPHIES (y=19..22): Gold Cup + Silver Shield + Twin Cups ---
    # Left pane: Gold Cup (x=6..8) + Wide Silver Shield (x=10..13)
    c.hline(6, 8, 19, cha[7])
    c.dot(7, 20, org[5])
    c.dot(7, 21, org[4])
    c.hline(6, 8, 22, dw[4])
    c.hline(10, 12, 19, st[6])
    c.fill(10, 20, 12, 21, st[5])
    c.dot(10, 19, wht[6])
    c.dot(11, 22, st[4])

    # Right pane: Silver Cup (x=18..20) + Gold Shield Plaque (x=22..25)
    c.hline(18, 20, 19, wht[6])
    c.dot(19, 20, st[5])
    c.dot(19, 21, st[4])
    c.hline(18, 20, 22, dw[4])
    c.fill(22, 19, 25, 22, brick[2])
    c.fill(23, 20, 24, 21, org[5])
    c.dot(23, 20, cha[7])

    # Center wooden vitrine meeting stile (x=15..16, y=9..22)
    c.vline(15, 9, 22, wood[4])
    c.vline(16, 9, 22, dw[2])
    c.dot(14, 16, org[5])
    c.dot(17, 16, org[4])

    # Waist molding rail (x=2..29, y=23..24)
    c.hline(2, 29, 23, wood[5])
    c.hline(4, 27, 24, dw[0])

    # Compact lower closed doors (y=25..28) with brass knobs
    c.fill(5, 25, 14, 28, wood[3])
    c.fill(17, 25, 26, 28, wood[3])
    c.vline(15, 25, 28, wood[2])
    c.vline(16, 25, 28, dw[0])
    for lx, rx in ((6, 13), (18, 25)):
        c.hline(lx, rx, 26, dw[2])
        c.hline(lx, rx, 27, wood[4])
    c.dot(13, 26, org[5])
    c.dot(18, 26, org[5])

    # Carved bracket plinth feet (y=29..30)
    c.hline(3, 28, 29, dw[2])
    c.hline(9, 22, 29, dw[0])
    c.hline(3, 7, 30, dw[1])
    c.hline(24, 28, 30, dw[1])

    c.save("mc-in-mc-trophy-case")


def draw_window_class(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """10. mc-in-mc-window-class (32x32): Aluminium sliding classroom window, sky & white sill."""
    c = Canvas(32, 32)
    st, cw, wht, gl, blue, kuro = (
        R["steel"], R["coolwhite"], R["white"], R["glass"], R["blue"], R["kuro"]
    )

    # Top aluminium casing lintel with 2px 3/4 depth (x=1..30, y=3..5)
    c.hline(2, 29, 3, st[3])
    c.hline(1, 30, 4, cw[4])
    c.dot(1, 4, st[3])
    c.dot(30, 4, st[2])
    c.hline(1, 30, 5, cw[5])
    c.dot(1, 5, st[4])
    c.dot(30, 5, st[3])

    # Outer vertical aluminium frame jambs (x=1..2 and x=29..30, y=5..24)
    c.vline(1, 5, 24, st[3])
    c.vline(2, 6, 23, cw[3])
    c.vline(29, 6, 23, st[4])
    c.vline(30, 5, 24, st[2])

    # Upper & lower sliding track rails (y=6 and y=23)
    c.hline(3, 28, 6, st[2])
    c.hline(3, 28, 23, st[4])
    c.dot(7, 23, st[1])
    c.dot(24, 23, st[1])

    # Inner sash frames: left pane recessed (x=3..14), center meeting stile (x=15..16), right pane forward (x=17..28)
    c.hline(3, 14, 7, st[3])
    c.vline(3, 7, 22, st[3])
    c.hline(16, 28, 7, cw[4])
    c.vline(28, 7, 22, st[3])

    # Clean unobstructed two-pane sky gradient (x=4..14 and x=17..27, y=8..21)
    for y in range(8, 22):
        if y <= 10:
            sky = blue[4]
        elif y <= 14:
            sky = blue[5]
        elif y <= 18:
            sky = gl[5]
        else:
            sky = gl[6]
        c.hline(4, 14, y, sky)
        c.hline(17, 27, y, sky)

    # Fluffy white cloud in left sky pane + gentle cloud wisp in right sky pane
    c.hline(8, 10, 10, wht[6])
    c.hline(6, 11, 11, wht[6])
    c.hline(6, 12, 12, wht[5])
    c.hline(7, 11, 13, cw[4])

    c.hline(21, 23, 11, wht[6])
    c.hline(20, 24, 12, wht[5])
    c.hline(21, 23, 13, cw[4])

    # Crisp diagonal glass reflection streaks on lower sky panes
    for d in range(4):
        c.dot(5 + d, 20 - d, wht[6])
        c.dot(19 + d, 20 - d, wht[6])
    c.dot(6, 20, wht[6])
    c.dot(20, 20, wht[6])

    c.hline(4, 14, 22, st[3])
    c.hline(17, 27, 22, cw[3])

    # Center vertical aluminium interlocking stile (x=15..16, y=6..23) + crescent sash lock!
    c.vline(15, 6, 23, cw[5])
    c.vline(16, 6, 23, st[3])
    c.dot(14, 14, kuro[2])
    c.dot(15, 14, st[1])

    # Projecting WHITE WINDOW SILL BOARD at bottom (x=0..31, y=24..27) — 1px wider on each side!
    c.hline(0, 31, 24, cw[4])
    c.fill(0, 25, 31, 26, wht[5])
    c.hline(1, 30, 25, wht[6])
    c.dot(0, 25, cw[3])
    c.dot(31, 25, cw[2])
    c.hline(0, 31, 27, wht[6])
    c.dot(0, 27, cw[4])
    c.dot(31, 27, cw[3])
    c.hline(1, 30, 28, cw[2])

    # Grounded wall drop-shadow under projecting sill (y=29..30)
    c.hline(2, 30, 29, kuro[2])
    c.hline(3, 29, 30, kuro[3])

    c.save("mc-in-mc-window-class")


def main() -> None:
    ramps = load_ramps()
    draw_book_cart(ramps)
    draw_book_trolley(ramps)
    draw_cabinet_glass(ramps)
    draw_club_shelf(ramps)
    draw_cork_board(ramps)
    draw_dorm_desk(ramps)
    draw_dorm_dresser(ramps)
    draw_hall_locker(ramps)
    draw_trophy_case(ramps)
    draw_window_class(ramps)
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
