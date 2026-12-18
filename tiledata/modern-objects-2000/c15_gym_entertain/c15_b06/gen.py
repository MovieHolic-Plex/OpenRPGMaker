#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c15_b06 (영화관·극장·매표소·팝콘바 10종)
Blank-slate 1-Pass pixel art generator locked 100% to fable-city.json.
Enforces Form-Class A/B/C 3/4 orthographic physical depth, non-black material outlines,
binary alpha (0 or 255), and zero #000000 pixels.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c if c is not None else R["kuro"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)

    def save(self, path: Path) -> None:
        # Final pixel-by-pixel audit before saving
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path, "PNG")


# Tiny crisp 3x5 pixel glyphs for cinema numbers/letters
GLYPHS_3X5: dict[str, list[str]] = {
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["###", "..#", "###", "#..", "###"],
    "3": ["###", "..#", ".##", "..#", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "5": ["###", "#..", "###", "..#", "###"],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "P": ["###", "#.#", "###", "#..", "#.."],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "N": ["#.#", "###", "###", "#.#", "#.#"],
    "W": ["#.#", "#.#", "###", "###", "#.#"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "C": ["###", "#..", "#..", "#..", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "E": ["###", "#..", "##.", "#..", "###"],
    "S": ["###", "#..", "###", "..#", "###"],
    "M": ["#.#", "###", "###", "#.#", "#.#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
}


def draw_glyph(cv: Canvas, ch: str, x0: int, y0: int, col: tuple[int, int, int, int], shadow: tuple[int, int, int, int] | None = None) -> None:
    pat = GLYPHS_3X5.get(ch)
    if not pat:
        return
    if shadow is not None:
        for dy, row in enumerate(pat):
            for dx, cell in enumerate(row):
                if cell == "#":
                    cv.set(x0 + dx + 1, y0 + dy + 1, shadow)
    for dy, row in enumerate(pat):
        for dx, cell in enumerate(row):
            if cell == "#":
                cv.set(x0 + dx, y0 + dy, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c15-cinema-popcorn-b (4x2 -> 64x32, Form-Class A)
# Glowing multiplex cinema concession counter with golden glass popper,
# striped popcorn buckets, nacho cheese tray, soda fountain cups & POS.
# ---------------------------------------------------------------------------
def gen_popcorn_bar() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    kuro = R["kuro"]
    maple = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    stl = R["steel"]
    dwd = R["darkwood"]
    blu = R["blue"]
    nav = R["navy"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(4, 29, 62, 30, kuro[0])
    cv.hline(5, 61, 31, R["asphalt"][0])

    # === Counter Base & 7px 3/4 Rectangular Countertop (Class A) ===
    # Counter vertical bounds: top plane y=11..17 (7px), lip y=17, eave y=18, front y=19..29
    cv.rect(2, 11, 60, 29, dwd[0])  # outer silhouette outline

    # 7px deep 3/4 polished dark walnut & cream-stone concession countertop (y=12..17)
    cv.rect(3, 12, 59, 16, kuro[3])
    cv.hline(3, 59, 12, R["steel"][4])
    cv.hline(4, 58, 13, kuro[3])
    # Inlaid warm marble service mat zone on right half of countertop
    cv.rect(25, 13, 55, 15, crm[3])
    cv.hline(25, 55, 13, crm[4])
    # 1px gleaming brass front edge lip at y=17
    cv.hline(3, 59, 17, yel[4])
    cv.set(3, 17, yel[2])
    cv.set(59, 17, yel[2])
    for gx in range(8, 56, 10):
        cv.hline(gx, gx + 3, 17, yel[5])

    # 1px eave shadow under brass counter overhang (y=18)
    cv.hline(3, 59, 18, maple[0])

    # Front vertical facade (y=19..28): glamorous multiplex crimson fluted panels + gold brass pilasters + backlit combo posters
    cv.rect(3, 19, 59, 28, maple[2])
    # Fluted crimson velvet/wood vertical ribs
    for x in range(4, 59, 2):
        cv.vline(x, 19, 27, red[2] if (x // 2) % 2 == 0 else maple[3])
    cv.hline(4, 58, 19, red[3])
    # Brass pilasters dividing facade into 3 bays
    for px in (3, 22, 41, 59):
        cv.vline(px, 19, 28, yel[2])
        if px < 59:
            cv.vline(px + 1, 19, 27, yel[4])
    # Three glowing backlit combo signboxes across all 3 bays of counter front
    for bx in (7, 26, 45):
        cv.rect(bx, 20, bx + 11, 26, yel[2])
        cv.rect(bx + 1, 21, bx + 10, 25, nav[0])
        if bx < 45:
            # Mini popcorn icon + drink icon + amber price dots inside backlit box
            cv.rect(bx + 2, 23, bx + 4, 24, red[3])
            cv.set(bx + 3, 23, wht[5])
            cv.hline(bx + 2, bx + 4, 22, yel[5])
            cv.rect(bx + 6, 22, bx + 7, 24, blu[4])
            cv.set(bx + 6, 21, wht[6])
            cv.hline(bx + 9, bx + 9, 22, yel[4])
            cv.hline(bx + 9, bx + 9, 24, ora[4])
        else:
            # VIP Cinema Star & Hotdog/Nacho emblem in 3rd bay
            cv.hline(bx + 2, bx + 4, 23, yel[5])
            cv.vline(bx + 3, 22, 24, yel[5])
            cv.hline(bx + 6, bx + 9, 22, ora[4])
            cv.hline(bx + 6, bx + 8, 24, gls[5])
    # Warm under-counter gold LED kickplate strip (y=27..28)
    cv.hline(4, 58, 27, yel[4])
    cv.hline(3, 59, 28, kuro[1])
    cv.hline(2, 60, 29, kuro[0])

    # === Left Top: Golden Glass Popcorn Popper Machine (x=5..23, y=1..15, Class A) ===
    # Base pan sitting cleanly in 3/4 depth on the counter (y=13..15)
    cv.rect(5, 13, 23, 15, yel[2])
    cv.hline(6, 22, 14, yel[4])
    cv.hline(5, 23, 15, dwd[0])

    # Glass chamber (x=6..22, y=6..13)
    cv.rect(6, 6, 22, 13, gls[2])
    cv.rect(7, 6, 21, 12, ora[1])  # warm amber heat-lamp interior glow
    cv.rect(8, 6, 20, 10, ora[2])
    # Warm heat lamp ceiling glow
    cv.hline(9, 19, 6, yel[5])
    # Hanging stainless steel kettle tipping golden popcorn!
    cv.rect(11, 7, 17, 9, stl[4])
    cv.hline(12, 16, 7, stl[6])
    cv.hline(11, 17, 9, stl[2])
    cv.vline(14, 6, 7, stl[3])
    # Cascading & heaped fluffy golden-butter popcorn pile (y=9..13)
    popcorn_cols = [yel[5], crm[6], yel[4], crm[5], ora[4]]
    for py in range(10, 14):
        for px in range(7, 22):
            idx = (px * 3 + py * 5) % len(popcorn_cols)
            cv.set(px, py, popcorn_cols[idx])
    # Extra popcorn heap mound & tumbling kernels from kettle
    for px, py, c in [
        (9, 9, crm[6]), (10, 9, yel[5]), (13, 10, crm[6]), (14, 9, yel[5]),
        (15, 10, ora[4]), (18, 9, yel[5]), (19, 9, crm[5]), (12, 11, crm[6]),
        (16, 11, crm[6]), (8, 12, yel[5]), (20, 11, yel[5]),
    ]:
        cv.set(px, py, c)
    # Corner brass posts & glass specular highlight
    for post_x in (6, 22):
        cv.vline(post_x, 6, 14, yel[3])
    cv.vline(7, 7, 12, gls[5])
    cv.set(8, 7, wht[6])
    cv.set(8, 8, gls[6])

    # Popper 5px 3/4 Red & Gold Theater Canopy Roof (y=1..5)
    cv.rect(5, 1, 23, 5, maple[0])
    cv.rect(6, 2, 22, 4, red[3])
    cv.hline(6, 22, 2, red[4])
    cv.hline(7, 21, 3, red[3])
    # Gold corner trims & front marquee bar at y=5
    cv.hline(5, 23, 5, yel[3])
    cv.rect(8, 3, 20, 5, red[2])
    cv.frame(8, 3, 20, 5, yel[4])
    # Tiny glowing marquee lights along popper hood
    for lx in range(9, 20, 2):
        cv.set(lx, 4, yel[5] if (lx // 2) % 2 == 0 else wht[6])

    # === Center Top: Striped Popcorn Tubs & Nacho Cheese Combo Tray (x=26..47) ===
    # Tub 1 (back-left, x=26..32, y=7..14) & Tub 2 (front-right offset, x=33..39, y=8..15)
    for tx, ty in ((26, 7), (33, 8)):
        # Contact shadow on counter marble
        cv.hline(tx + 1, tx + 6, ty + 7, crm[0])
        # Striped bucket body
        for bx in range(tx, tx + 7):
            stripe = red[3] if (bx - tx) % 2 == 0 else wht[5]
            if bx == tx or bx == tx + 6:
                stripe = maple[1]
            cv.vline(bx, ty + 2, ty + 6, stripe)
        cv.hline(tx + 1, tx + 5, ty + 6, maple[1])
        # Fluffy overflowing 3/4 elliptical popcorn crown (4px tall cap ty..ty+3)
        cv.rect(tx + 1, ty + 1, tx + 5, ty + 2, yel[4])
        cv.hline(tx + 2, tx + 4, ty, crm[6])
        cv.set(tx + 1, ty + 1, crm[6])
        cv.set(tx + 3, ty + 1, yel[5])
        cv.set(tx + 4, ty + 2, ora[4])
        cv.set(tx + 2, ty + 2, crm[5])

    # Nacho & Cheese Tray (x=41..48, y=11..15)
    cv.rect(41, 12, 48, 15, kuro[1])
    cv.rect(42, 12, 45, 14, ora[4])  # tortilla chips
    cv.set(43, 12, yel[5])
    cv.set(44, 13, yel[4])
    cv.set(42, 13, yel[5])
    cv.rect(46, 12, 47, 13, red[3])  # salsa/cheese dip cup
    cv.set(46, 12, yel[5])

    # === Right Top: Multiplex Soda Cups with Dome Lids/Straws & POS Terminal (x=49..58) ===
    # Two fountain cups (back blue cup x=49..52 y=7..13, front crimson cup x=53..56 y=8..14)
    for cx, cy, body_c, hi_c in ((49, 7, blu[3], blu[4]), (53, 8, red[3], red[4])):
        cv.rect(cx, cy + 2, cx + 3, cy + 6, body_c)
        cv.vline(cx + 1, cy + 2, cy + 5, hi_c)
        # Elliptical white lid cap (3px)
        cv.rect(cx, cy + 1, cx + 3, cy + 2, wht[5])
        cv.hline(cx + 1, cx + 2, cy + 1, wht[6])
        # Bent straw
        cv.vline(cx + 2, cy - 1, cy + 1, yel[5] if cx == 49 else gls[5])
        cv.set(cx + 3, cy - 1, yel[5] if cx == 49 else gls[5])

    # Compact dark POS register terminal at right edge of counter (x=56..59, y=10..15)
    cv.rect(56, 10, 59, 14, kuro[1])
    cv.rect(57, 11, 58, 12, gls[5])
    cv.hline(56, 59, 14, stl[3])
    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c15-cinema-seats-4 (4x2 -> 64x32, Form-Class A)
# Row of 4 plush crimson velvet movie-theater recliner seats with cup-holder
# armrests, popcorn bucket, soda cup, numbered headrests & amber aisle glow.
# ---------------------------------------------------------------------------
def gen_cinema_seats_4() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    kuro = R["kuro"]
    maple = R["maple"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    gls = R["glass"]
    stl = R["steel"]

    # Theater riser step base & ground shadow (y=26..30)
    cv.rect(2, 27, 62, 30, kuro[0])
    cv.rect(2, 25, 61, 28, kuro[1])
    cv.hline(3, 60, 25, kuro[2])
    # Glowing amber LED aisle step markers on left & right ends
    cv.rect(2, 26, 4, 27, ora[4])
    cv.set(3, 26, yel[5])
    cv.rect(59, 26, 61, 27, ora[4])
    cv.set(60, 26, yel[5])

    # 4 plush seats across x=4..59
    # Seat centers / spans:
    # Armrests at x=3..5, 17..19, 31..33, 45..47, 58..60
    # Seats at x=6..16, 20..30, 34..44, 48..57
    seat_spans = [(6, 16, "1"), (20, 30, "2"), (34, 44, "3"), (48, 57, "4")]

    for sx0, sx1, num in seat_spans:
        # --- Backrest 5px 3/4 Top Cushion Crown (y=3..7) ---
        cv.rect(sx0, 3, sx1, 15, maple[0])  # dark crimson velvet outline
        cv.rect(sx0 + 1, 4, sx1 - 1, 6, red[4])
        cv.hline(sx0 + 1, sx1 - 1, 4, ora[4])  # sunlit top rear velvet crown
        cv.hline(sx0 + 1, sx1 - 1, 7, red[5])  # 1px crisp front-top edge highlight
        # 1px eave/crease shadow separating top crown from vertical backrest face (y=8)
        cv.hline(sx0 + 1, sx1 - 1, 8, maple[1])
        # --- Backrest Vertical Velvet Tufted Front (y=9..15) ---
        cv.rect(sx0 + 1, 9, sx1 - 1, 15, maple[3])
        # Plush headrest pillow seam & vertical stitch channels
        cv.hline(sx0 + 2, sx1 - 2, 9, red[2])
        cv.hline(sx0 + 1, sx1 - 1, 11, maple[1])
        cv.vline(sx0 + 3, 12, 15, maple[2])
        cv.vline(sx1 - 3, 12, 15, maple[2])
        cv.rect(sx0 + 4, 12, sx1 - 4, 14, red[2])
        # Subtle gold embroidered seat badge dot on upper right of headrest
        cv.set(sx1 - 2, 10, yel[4])

        # --- Deep 6px 3/4 Horizontal Seat Cushion Plane (y=16..21, Class A!) ---
        cv.rect(sx0, 16, sx1, 27, maple[0])
        cv.rect(sx0 + 1, 17, sx1 - 1, 20, red[4])
        cv.hline(sx0 + 1, sx1 - 1, 16, maple[1])  # crease shadow where seat meets backrest
        cv.hline(sx0 + 1, sx1 - 1, 17, red[3])
        # 1px bright velvet front knee-roll lip at y=21
        cv.hline(sx0 + 1, sx1 - 1, 21, red[5])
        cv.set(sx0 + 1, 21, ora[4])
        cv.set(sx1 - 1, 21, ora[4])
        # 1px deep under-knee overhang shadow (y=22)
        cv.hline(sx0 + 1, sx1 - 1, 22, maple[0])
        # Plush recliner leg-rest front apron (y=23..26) + dark steel pedestal foot (y=27..28)
        cv.rect(sx0 + 1, 23, sx1 - 1, 26, maple[2])
        cv.hline(sx0 + 2, sx1 - 2, 24, maple[3])
        mid = (sx0 + sx1) // 2
        cv.rect(mid - 2, 27, mid + 2, 28, stl[2])
        cv.hline(mid - 1, mid + 1, 27, stl[3])

    # --- 5 Molded Charcoal Armrests with Recessed Cup-Holders (5px 3/4 top y=13..17 + front y=18..25) ---
    arm_xs = [3, 17, 31, 45, 58]
    for idx, ax in enumerate(arm_xs):
        cv.rect(ax, 13, ax + 2, 26, kuro[0])
        # 5px 3/4 padded armrest top (y=14..18)
        cv.rect(ax, 13, ax + 2, 17, kuro[3])
        cv.hline(ax, ax + 2, 13, kuro[4])
        cv.hline(ax, ax + 2, 18, stl[4])  # front rim of cupholder
        # Recessed circular cup-holder well at front of armrest top
        cv.set(ax + 1, 16, kuro[0])
        cv.set(ax + 1, 17, kuro[1])
        # Armrest front vertical pillar (y=19..26)
        cv.rect(ax, 19, ax + 2, 26, kuro[2])
        cv.vline(ax + 1, 19, 25, kuro[3])

    # Special cinema props resting in cup-holder & seat!
    # Armrest #1 (x=17..19): Cinema soda cup with cyan lid & red straw
    cv.rect(17, 13, 19, 16, R["blue"][3])
    cv.hline(17, 19, 12, wht[5])
    cv.set(18, 10, red[4])
    cv.set(18, 11, red[4])
    cv.set(19, 10, red[4])

    # Seat #3 / Armrest #2 (x=35..40, y=13..19): Striped popcorn bucket sitting on plush velvet seat!
    cv.hline(36, 40, 19, maple[1])  # contact shadow on seat cushion
    for bx in range(35, 40):
        cv.vline(bx, 15, 18, red[4] if bx % 2 == 1 else wht[5])
    cv.hline(35, 39, 14, yel[5])
    cv.hline(36, 38, 13, crm[6])
    cv.set(37, 14, ora[4])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c15-cinema-poster-lb (2x3 -> 32x48, Form-Class B)
# Sleek matte-black backlit multiplex movie-poster lightbox displaying a
# dramatic sci-fi/action blockbuster poster with 5px 3/4 top housing & plinth.
# ---------------------------------------------------------------------------
def gen_poster_lightbox() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    cv.rect(5, 44, 29, 46, kuro[0])

    # === 5px 3/4 Top Housing Cap (y=2..6, Class B) ===
    cv.rect(4, 2, 27, 44, kuro[0])
    cv.rect(5, 3, 26, 6, kuro[3])
    cv.hline(5, 26, 3, stl[4])
    cv.hline(6, 25, 4, kuro[4])
    # 1px gold brass accent trim along front edge of top cap (y=6)
    cv.hline(5, 26, 6, yel[4])
    cv.hline(5, 26, 7, kuro[1])  # eave shadow

    # === Marquee Header Strip "NOW" (y=8..11) ===
    cv.rect(5, 8, 26, 11, nav[0])
    # Glowing crimson & gold LED header pixels
    cv.set(7, 9, red[4])
    cv.set(7, 10, red[3])
    for gx in (10, 11, 13, 14, 15, 17, 19, 21, 22, 24):
        cv.set(gx, 9, yel[5])
        cv.set(gx, 10, ora[4])
    cv.hline(5, 26, 11, kuro[2])

    # === Backlit Blockbuster Poster Window (x=6..25, y=12..37) ===
    cv.frame(5, 12, 26, 38, kuro[2])
    # Deep cosmic backdrop
    cv.rect(6, 13, 25, 23, nav[0])
    cv.rect(6, 20, 25, 26, nav[1])
    cv.rect(6, 25, 25, 30, tel[2])
    cv.rect(6, 29, 25, 33, ora[3])
    cv.rect(6, 33, 25, 37, nav[0])

    # Twinkling starfield
    for sx, sy, sc in [
        (8, 14, wht[6]), (12, 16, gls[5]), (22, 14, yel[5]),
        (24, 18, wht[6]), (9, 19, gls[6]), (19, 15, wht[5]),
    ]:
        cv.set(sx, sy, sc)

    # Glowing cyan ringed planet arc in upper-right sky
    cv.ellipse_fill(19, 18, 3.2, 3.2, gls[4])
    cv.ellipse_fill(18.5, 17.5, 2.2, 2.2, gls[6])
    cv.hline(14, 24, 19, tel[5])
    cv.set(15, 20, gls[6])
    cv.set(23, 18, gls[6])

    # Dramatic fiery horizon burst (y=26..31)
    cv.ellipse_fill(15.5, 28, 7.5, 3.0, ora[4])
    cv.ellipse_fill(15.5, 28, 4.8, 2.0, yel[5])
    cv.hline(13, 18, 28, wht[6])

    # Heroic dark silhouette figure & starfighter standing against the glow
    cv.rect(14, 22, 17, 31, kuro[0])
    cv.rect(15, 20, 16, 21, kuro[0])  # head
    # Flowing cape & cyan energy blade!
    cv.vline(13, 24, 31, nav[1])
    cv.vline(12, 27, 31, nav[1])
    for by in range(19, 26):
        cv.set(18 + (25 - by) // 2, by, gls[6])
    # Rim light on hero shoulders
    cv.set(14, 22, gls[6])
    cv.set(17, 22, yel[5])

    # Crisp gold movie title & billing credits block at bottom of poster (y=33..36)
    cv.hline(8, 23, 34, yel[5])
    cv.hline(10, 21, 35, ora[4])
    for cx in range(8, 24, 2):
        cv.set(cx, 36, gls[4])

    # Diagonal backlit glass reflection streak (upper-left corner)
    for d in range(4):
        cv.set(7 + d, 14 + d, gls[5] if d > 0 else wht[6])

    # === Stepped 3/4 Pedestal Plinth Base (y=39..44) ===
    cv.rect(3, 39, 28, 44, kuro[0])
    # 3px protruding 3/4 base shelf top (y=39..41)
    cv.rect(4, 39, 27, 41, kuro[3])
    cv.hline(4, 27, 39, stl[4])
    cv.hline(4, 27, 41, yel[3])  # brass trim line
    # Front base kickplate (y=42..43)
    cv.rect(4, 42, 27, 43, kuro[1])
    cv.hline(8, 23, 42, red[3])

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c15-cinema-ticket-k (2x3 -> 32x48, Form-Class B)
# Crimson-and-charcoal cinema lobby touchscreen ticket & photo-card printing
# kiosk with 5px crimson 3/4 top hood, seat-map UI & 5px transaction shelf.
# ---------------------------------------------------------------------------
def gen_ticket_kiosk() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    grn = R["green"]

    # Ground contact shadow
    cv.rect(5, 44, 29, 46, kuro[0])

    # Outer kiosk silhouette
    cv.rect(4, 2, 27, 44, kuro[0])

    # === 5px 3/4 Crimson Multiplex Top Hood (y=3..7, Class B) ===
    cv.rect(5, 3, 26, 6, red[3])
    cv.hline(5, 26, 3, red[4])
    cv.hline(6, 25, 4, red[4])
    cv.hline(5, 26, 7, ora[4])  # 1px crisp front edge highlight
    cv.hline(5, 26, 8, maple[0])  # eave shadow

    # Crimson vertical side cheeks along the kiosk body
    cv.rect(5, 9, 6, 42, red[2])
    cv.rect(25, 9, 26, 42, maple[3])

    # Header marquee "TICKET" banner (y=9..11)
    cv.rect(7, 9, 24, 11, maple[1])
    for tx in (9, 11, 13, 15, 17, 19, 21):
        cv.set(tx, 10, yel[5])
    cv.set(8, 10, wht[6])

    # === Slim-Bezel Glowing Seat-Map Touchscreen (x=7..24, y=12..26) ===
    cv.rect(7, 12, 24, 26, kuro[1])
    cv.rect(8, 13, 23, 25, nav[0])
    # Curved white cinema screen indicator bar at top of UI
    cv.hline(10, 21, 14, gls[6])
    cv.set(9, 15, gls[5])
    cv.set(22, 15, gls[5])
    # Auditorium seat grid UI (available=teal, selected=gold/red, taken=slate)
    seat_rows = [
        (17, [tel[4], tel[4], yel[5], yel[5], tel[4], kuro[3]]),
        (19, [tel[4], red[4], red[4], tel[4], tel[4], tel[4]]),
        (21, [kuro[3], tel[4], tel[4], tel[4], kuro[3], kuro[3]]),
    ]
    for ry, cols in seat_rows:
        for i, sc in enumerate(cols):
            cv.set(10 + i * 2, ry, sc)
    # Bottom UI bar + orange "OK / PRINT" button
    cv.hline(9, 16, 24, gls[4])
    cv.rect(18, 23, 22, 24, ora[4])
    cv.set(19, 23, yel[5])

    # === 5px 3/4 Protruding Transaction Ledge / Console (y=27..31, Class B!) ===
    cv.rect(3, 27, 28, 32, kuro[0])
    cv.rect(4, 27, 27, 30, kuro[3])
    cv.hline(4, 27, 27, stl[4])
    cv.hline(4, 27, 31, stl[5])  # bright front lip of shelf
    # Left on shelf: QR scanner glow + printed white ticket sticking out!
    cv.rect(6, 28, 9, 29, gls[5])
    cv.set(7, 28, wht[6])
    cv.rect(11, 28, 15, 30, wht[6])  # dispensed paper ticket
    cv.hline(12, 14, 29, red[4])
    # Right on shelf: card reader + NFC green LED
    cv.rect(19, 28, 24, 30, kuro[1])
    cv.hline(20, 23, 29, stl[4])
    cv.set(24, 28, grn[4])

    # === Lower Kiosk Body & Photo-Ticket Dispenser Bay (y=32..43) ===
    cv.rect(7, 32, 24, 42, kuro[2])
    cv.hline(7, 24, 32, kuro[0])  # shadow under protruding shelf
    # Illuminated Photo-Ticket output pocket (x=10..21, y=35..39)
    cv.rect(10, 35, 21, 39, kuro[0])
    cv.rect(11, 36, 20, 38, kuro[1])
    cv.hline(11, 20, 36, yel[4])  # warm slot LED light
    # Colorful glossy photo-card peeking inside slot
    cv.rect(13, 37, 17, 38, wht[5])
    cv.set(14, 37, red[4])
    cv.set(15, 37, tel[4])
    cv.set(16, 37, yel[5])
    # Brushed steel base kickplate (y=42..43)
    cv.hline(5, 26, 42, stl[3])
    cv.hline(5, 26, 43, stl[2])

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c15-cinema-proj-lens (3x2 -> 48x32, Form-Class A)
# Industrial dark-slate cinema projection-booth 4K laser movie projector
# with 7px 3/4 chassis top, elliptical exhaust duct & gleaming telephoto lens.
# ---------------------------------------------------------------------------
def gen_cinema_projector() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    grn = R["green"]
    pnk = R["pink"]
    wht = R["white"]

    # Ground contact shadow
    cv.rect(6, 29, 44, 30, kuro[0])
    cv.hline(8, 42, 31, R["asphalt"][0])

    # === Industrial Rolling Pedestal Rack Stand (x=6..35, y=22..29) ===
    cv.rect(6, 22, 35, 28, kuro[0])
    cv.rect(7, 22, 34, 27, kuro[1])
    # Server/laser power supply rack units inside stand
    cv.rect(9, 23, 24, 26, kuro[2])
    cv.hline(10, 23, 24, stl[2])
    cv.set(11, 24, grn[4])
    cv.set(13, 24, yel[4])
    cv.rect(26, 23, 32, 26, kuro[2])
    for vx in range(27, 32, 2):
        cv.vline(vx, 24, 25, kuro[0])
    # Heavy rubber caster feet
    cv.rect(7, 28, 10, 29, stl[1])
    cv.rect(31, 28, 34, 29, stl[1])

    # === Main 4K Laser Projector Chassis (x=5..36, y=7..22, Class A) ===
    cv.rect(5, 7, 36, 22, kuro[0])

    # 7px Deep 3/4 Rectangular Chassis Top Plane (y=8..14)
    cv.rect(6, 8, 35, 13, kuro[3])
    cv.hline(6, 35, 8, stl[3])
    cv.hline(7, 34, 9, kuro[4])
    # Recessed dark cooling louver grill on right half of top plane
    cv.rect(22, 9, 32, 12, kuro[1])
    for gy in (10, 11):
        cv.hline(23, 31, gy, kuro[2])
    # Yellow laser hazard badge on top plane
    cv.rect(18, 11, 20, 12, yel[4])
    cv.set(19, 11, ora[4])
    # 1px crisp metallic front bevel lip at y=14 + 1px shadow at y=15
    cv.hline(6, 35, 14, stl[5])
    cv.hline(6, 35, 15, kuro[1])

    # === Cylindrical Top Exhaust Duct Collar (x=9..17, y=1..10, 5px elliptical top cap!) ===
    cv.rect(9, 5, 17, 10, stl[1])
    cv.rect(10, 4, 16, 9, stl[3])
    cv.vline(11, 5, 9, stl[5])
    cv.vline(12, 5, 9, stl[4])
    cv.hline(10, 16, 7, stl[2])  # corrugated duct ring seam
    cv.hline(10, 16, 10, kuro[0])
    # 5px 3/4 elliptical top duct flange & dark interior exhaust bore (y=1..5)
    cv.ellipse_fill(13, 3, 4.2, 2.2, stl[5])
    cv.ellipse_fill(13, 3, 2.8, 1.3, kuro[1])
    cv.set(12, 2, kuro[0])
    cv.set(13, 2, kuro[0])

    # === Projector Front Vertical Face (y=16..21) ===
    cv.rect(6, 16, 35, 21, kuro[2])
    # Operator illuminated status LCD & interlock buttons on left
    cv.rect(8, 17, 15, 20, nav[0])
    cv.hline(9, 14, 18, tel[5])
    cv.hline(9, 12, 19, gls[5])
    cv.set(17, 17, grn[5])
    cv.set(19, 17, ora[4])
    cv.set(17, 19, red[4])
    # Red "4K" cinema badge strip
    cv.rect(21, 17, 23, 18, red[4])

    # === Protruding Anamorphic 4K Telephoto Lens Barrel (x=25..44, y=11..22) ===
    # Lens mount turret plate on front face
    cv.rect(24, 13, 34, 21, stl[1])
    cv.rect(25, 14, 33, 20, kuro[2])
    # Stepped machined barrel projecting forward-right
    cv.rect(28, 12, 41, 21, kuro[0])
    cv.rect(29, 13, 40, 20, kuro[2])
    cv.hline(29, 40, 13, stl[4])  # cylindrical top highlight
    cv.hline(29, 40, 14, stl[3])
    cv.hline(29, 40, 19, kuro[1])
    # Gold anodized focus & zoom calibration rings
    cv.vline(32, 13, 20, yel[4])
    cv.vline(35, 13, 20, stl[5])
    # Large flared front lens hood & multi-coated optical glass element (x=37..44, y=11..22)
    cv.ellipse_fill(40.5, 16.5, 3.6, 5.2, kuro[0])
    cv.ellipse_fill(40.5, 16.5, 2.8, 4.3, stl[3])
    cv.ellipse_fill(41.0, 16.5, 2.1, 3.4, blu[2])
    cv.ellipse_fill(41.0, 16.5, 1.5, 2.5, gls[4])
    # Multi-coated magenta/cyan/white optical glints!
    cv.set(40, 14, wht[6])
    cv.set(41, 15, gls[6])
    cv.set(41, 18, pnk[4])
    cv.set(42, 17, tel[5])

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c15-cinema-showtime (4x2 -> 64x32, Form-Class B)
# Sleek theater lobby multi-screen showtimes LED board with 5px 3/4 top casing,
# 3 widescreen digital bays, hall numbers, poster icons & seat status badges.
# ---------------------------------------------------------------------------
def gen_showtime_board() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    kuro = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]

    # Twin stanchion support legs & 3/4 footplates (y=24..30)
    for lx in (8, 49):
        cv.rect(lx - 1, 28, lx + 8, 30, kuro[0])  # contact shadow
        # 3px 3/4 footplate
        cv.rect(lx - 1, 27, lx + 6, 29, kuro[2])
        cv.hline(lx, lx + 5, 27, stl[4])
        # Support pillar
        cv.rect(lx + 1, 24, lx + 4, 27, stl[2])
        cv.vline(lx + 2, 24, 27, stl[4])

    # === Main Wide Display Housing (x=2..61, y=2..24) ===
    cv.rect(2, 2, 61, 24, kuro[0])

    # 5px 3/4 Rectangular Top Casing (y=2..6, Class B!)
    cv.rect(3, 3, 60, 5, kuro[3])
    cv.hline(3, 60, 3, stl[4])
    cv.hline(4, 59, 4, kuro[4])
    # Central crimson & gold cinema crest pod on top edge
    cv.rect(26, 1, 37, 5, maple[0])
    cv.rect(27, 2, 36, 4, red[3])
    cv.hline(27, 36, 2, red[4])
    cv.hline(29, 34, 4, yel[5])
    cv.set(31, 3, wht[6])
    cv.set(32, 3, yel[5])
    # 1px gleaming brushed-aluminum front lip at y=6
    cv.hline(3, 60, 6, stl[5])

    # Lower crimson/gold bottom trim bar (y=23..24)
    cv.hline(3, 60, 23, red[3])

    # === 3 Widescreen Showtime LED Monitor Bays (y=7..22) ===
    bays = [
        (4, 21, red[3], yel[5], "1", [
            (ora[4], wht[6], grn[4]),
            (blu[4], yel[4], grn[4]),
            (R["pink"][4], wht[5], ora[4]),
        ]),
        (23, 40, blu[3], wht[6], "2", [
            (tel[4], yel[5], red[4]),
            (red[4], wht[6], grn[4]),
            (yel[4], wht[5], grn[4]),
        ]),
        (42, 59, maple[3], yel[5], "3", [
            (gls[5], wht[6], ora[4]),
            (ora[4], yel[4], grn[4]),
            (grn[4], wht[5], red[4]),
        ]),
    ]

    for bx0, bx1, hdr_c, txt_c, hall_no, rows in bays:
        cv.rect(bx0, 7, bx1, 22, nav[0])
        # Hall header bar (y=8..10)
        cv.rect(bx0 + 1, 8, bx1 - 1, 10, hdr_c)
        # "HALL n" pixel indicator + digital clock dots on right
        cv.hline(bx0 + 2, bx0 + 6, 9, txt_c)
        cv.set(bx0 + 8, 9, yel[5])
        cv.hline(bx1 - 5, bx1 - 2, 9, gls[6])

        # 3 Movie Showtime Rows (y=12..13, 15..16, 18..19) + ticker at y=21
        for r_idx, (thumb_c, title_c, seat_c) in enumerate(rows):
            ry = 12 + r_idx * 3
            # Mini 2x2 poster thumbnail
            cv.rect(bx0 + 1, ry, bx0 + 2, ry + 1, thumb_c)
            cv.set(bx0 + 1, ry, wht[6])
            # Movie title & showtime digits
            cv.hline(bx0 + 4, bx0 + 10, ry, title_c)
            cv.hline(bx0 + 4, bx0 + 8, ry + 1, gls[4])
            # Remaining seats status pill on right (green=open, orange=fast, red=sold)
            cv.rect(bx1 - 5, ry, bx1 - 2, ry + 1, seat_c)
            cv.set(bx1 - 4, ry, wht[6])

        # Bottom scrolling amber info line
        for tx in range(bx0 + 2, bx1 - 2, 3):
            cv.set(tx, 21, yel[4])

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c15-cinema-ticket-pd (2x2 -> 32x32, Form-Class A)
# Theater hall entrance podium with barcode ticket scanner, 'H3' ('HALL 3')
# glow sign, and attached 3D cinema glasses tray bin (6px 3/4 top planes!).
# ---------------------------------------------------------------------------
def gen_ticket_podium() -> Canvas:
    cv = Canvas(2, 2)  # 32x32
    kuro = R["kuro"]
    dwd = R["darkwood"]
    wd = R["wood"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    nav = R["navy"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    stl = R["steel"]

    # Ground contact shadow
    cv.rect(4, 28, 30, 30, kuro[0])

    # === Left: Main Usher Ticket-Check Podium (x=3..19, y=4..28, Class A) ===
    cv.rect(3, 4, 19, 28, dwd[0])

    # 6px Deep 3/4 Rectangular Podium Top (y=5..10)
    cv.rect(4, 5, 18, 9, wd[3])
    cv.hline(4, 18, 5, wd[5])
    cv.hline(5, 17, 6, wd[4])
    # 1px gleaming gold brass front nosing at y=10 + 1px shadow at y=11
    cv.hline(4, 18, 10, yel[4])
    cv.hline(6, 16, 10, yel[5])
    cv.hline(4, 18, 11, maple[0])

    # Barcode / QR Laser Scanner & Ticket Stub Stack on Podium Top
    # Scanner stand (x=5..10, y=2..8)
    cv.rect(5, 3, 10, 6, kuro[1])
    cv.hline(6, 9, 3, stl[4])
    cv.rect(6, 4, 9, 5, tel[5])  # glowing cyan scan beam window!
    cv.set(7, 4, wht[6])
    cv.rect(7, 6, 8, 8, kuro[2])
    cv.hline(6, 10, 8, dwd[1])  # contact shadow on wood top
    # Neat torn ticket stubs stack on right side of podium top (x=13..17, y=6..8)
    cv.rect(13, 6, 17, 8, wht[5])
    cv.hline(13, 17, 6, wht[6])
    cv.vline(16, 6, 8, red[4])  # crimson stub tear-end

    # Podium Front Facade (y=12..27): Crimson & Walnut with glowing "H3" ('HALL 3') plaque
    cv.rect(4, 12, 18, 26, maple[2])
    cv.vline(4, 12, 26, wd[3])
    cv.vline(18, 12, 26, wd[2])
    # Backlit Hall 3 signbox (x=6..16, y=14..22)
    cv.frame(6, 14, 16, 22, yel[3])
    cv.rect(7, 15, 15, 21, nav[0])
    # Crisp 3x5 "H" and "3" in glowing gold!
    draw_glyph(cv, "H", 8, 16, yel[5])
    draw_glyph(cv, "3", 12, 16, ora[5] if len(ora) > 5 else yel[5])
    # Highlight top pixels of "3"
    cv.hline(12, 14, 16, wht[6])
    # Brass toe-kick at base (y=26..27)
    cv.hline(4, 18, 26, yel[3])
    cv.hline(4, 18, 27, kuro[1])

    # === Right: Attached 3D Cinema Glasses Tray Bin (x=19..29, y=10..28, Class A) ===
    cv.rect(19, 10, 29, 28, kuro[0])
    # 6px Deep 3/4 Open Tray Top Rim & Packed 3D Glasses (y=10..15)
    cv.rect(20, 10, 28, 15, stl[3])
    cv.rect(21, 11, 27, 14, kuro[1])  # recessed bin well
    # Neat rows of 3D cinema glasses (red/cyan lenses + white frame glints)
    for gy, c_left, c_right in ((11, red[4], gls[5]), (13, red[4], gls[6])):
        cv.set(21, gy, kuro[3])
        cv.set(22, gy, c_left)
        cv.set(23, gy, wht[6])
        cv.set(24, gy, c_right)
        cv.set(25, gy, c_left)
        cv.set(26, gy, gls[5])
    cv.hline(20, 28, 15, stl[5])  # 1px bright tray front rim
    cv.hline(20, 28, 16, kuro[0])  # eave shadow

    # Bin Front Body (y=17..27) with "3D" red/cyan glasses icon badge
    cv.rect(20, 17, 28, 27, kuro[2])
    cv.rect(21, 19, 27, 23, nav[0])
    cv.rect(22, 20, 23, 21, red[4])
    cv.set(24, 20, wht[5])
    cv.rect(25, 20, 26, 21, gls[5])
    cv.hline(22, 26, 22, yel[4])
    cv.hline(20, 28, 27, stl[2])

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c15-cinema-standee (3x3 -> 48x48, Form-Class B)
# Vibrant 3D cardboard cinema lobby promotional movie cutout standee
# featuring a 6px 3/4 cosmic carpet stage base, heroic starship & marquee title.
# ---------------------------------------------------------------------------
def gen_cinema_standee() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    kuro = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    red = R["red"]
    maple = R["maple"]
    ora = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    crm = R["cream"]
    wht = R["white"]
    cwt = R["coolwhite"]

    # Ground contact shadow
    cv.rect(4, 43, 45, 45, kuro[0])

    # === 6px 3/4 Display Stage Platform & Marquee Front Riser (x=3..44, y=34..43, Class B!) ===
    cv.rect(3, 34, 44, 43, kuro[0])
    # 6px 3/4 horizontal photo-zone platform top (y=34..39)
    cv.rect(4, 35, 43, 39, nav[2])
    cv.hline(4, 43, 35, blu[3])
    # Crimson VIP photo-spot center runner on stage deck
    cv.rect(15, 35, 32, 39, red[3])
    cv.vline(15, 35, 39, yel[4])
    cv.vline(32, 35, 39, yel[4])
    # Gold star emblem on photo spot
    cv.hline(22, 25, 37, yel[5])
    cv.vline(23, 36, 38, yel[5])
    # 1px gold brass stage front edge lip at y=40
    cv.hline(4, 43, 40, yel[4])
    # Marquee front riser (y=41..42) with alternating theatre chaser bulbs
    cv.rect(4, 41, 43, 42, maple[1])
    for lx in range(6, 42, 3):
        cv.set(lx, 41, yel[5] if (lx // 3) % 2 == 0 else ora[4])

    # === Back Layer: Die-Cut Cosmic Nebula Cardboard Arch (y=4..35, slim 1-2px foamcore edge!) ===
    for y in range(5, 36):
        # Arch curve at top (y=5..11), rectangular lower backdrop (y=12..35)
        inset = max(0, (11 - y) * 2 // 2) if y < 11 else 0
        x0 = 5 + inset
        x1 = 42 - inset
        # 1px dark outer contour + 1px cream cardboard die-cut edge thickness (slim Class B!)
        cv.set(x0 - 1, y, nav[0])
        cv.set(x1 + 1, y, nav[0])
        cv.set(x0, y, crm[5])
        cv.set(x1, y, crm[4])
        # Cosmic gradient fill inside backdrop
        if y < 14:
            fill_c = nav[0]
        elif y < 21:
            fill_c = nav[1]
        elif y < 26:
            fill_c = pnk[1]
        elif y < 31:
            fill_c = ora[2]
        else:
            fill_c = maple[1]
        cv.hline(x0 + 1, x1 - 1, y, fill_c)
    # Top die-cut foamcore rim (1px cream edge, never a 5px brick roof!)
    cv.hline(10, 37, 4, nav[0])
    cv.hline(11, 36, 5, crm[5])

    # Backdrop artwork: giant ringed magenta/gold planet & twinkling stars
    for sx, sy, sc in [
        (11, 8, wht[6]), (16, 7, yel[5]), (31, 7, wht[6]), (36, 10, gls[6]),
        (9, 14, gls[5]), (38, 15, yel[5]), (13, 18, wht[5]), (25, 8, gls[6]),
    ]:
        cv.set(sx, sy, sc)

    # Glowing golden-pink planet on upper left (cx=16, cy=14)
    cv.ellipse_fill(16, 14, 4.2, 4.2, pnk[3])
    cv.ellipse_fill(15.2, 13.5, 3.0, 3.0, ora[4])
    cv.ellipse_fill(14.8, 13.0, 1.8, 1.8, yel[5])
    cv.hline(10, 22, 15, yel[4])
    cv.hline(11, 21, 14, crm[6])

    # === Mid Pop-Out Cutout Layer: Heroic Banking Sci-Fi Starship (x=9..40, y=10..29) ===
    # Drop shadow cast onto cosmic backdrop (2px down-right)
    cv.ellipse_fill(26, 21, 10, 4, nav[0])

    # Blazing twin thruster plumes on left-rear (x=9..18, y=20..25)
    cv.ellipse_fill(13, 22, 4.5, 2.2, ora[4])
    cv.ellipse_fill(14, 22, 3.0, 1.4, yel[5])
    cv.hline(13, 16, 22, wht[6])

    # Swept delta wings (royal blue & coolwhite hull with 1px white die-cut rim)
    # Upper wing
    for i in range(9):
        cv.hline(18 + i, 24 + i, 18 - i // 2, blu[3])
        cv.set(18 + i, 18 - i // 2 - 1, wht[6])  # die-cut edge highlight
    # Lower wing
    for i in range(10):
        cv.hline(17 + i, 25 + i, 23 + i // 3, blu[4])
        cv.set(25 + i, 23 + i // 3 + 1, cwt[5])

    # Central fuselage nose pointing dynamically toward upper-right (x=16..39, y=14..23)
    for step in range(22):
        fx = 17 + step
        fy = 22 - (step * 7) // 22
        half_t = max(1, 3 - step // 8)
        cv.vline(fx, fy - half_t, fy + half_t, cwt[4])
        cv.set(fx, fy - half_t, wht[6])
        cv.set(fx, fy + half_t, cwt[2])
        if 4 <= step <= 16:
            cv.set(fx, fy, red[4])  # heroic crimson racing stripe!
    # Glowing cyan glass cockpit canopy
    cv.rect(27, 16, 32, 18, tel[4])
    cv.hline(28, 31, 16, gls[6])
    cv.set(29, 16, wht[6])
    # Laser cannon flash from nose tip!
    cv.hline(38, 40, 15, gls[6])
    cv.set(39, 14, wht[6])

    # === Front Pop-Out 3D Title Standee Plaque "NOVA" (x=10..37, y=26..35) ===
    cv.rect(10, 27, 37, 35, nav[0])
    cv.hline(11, 36, 26, crm[6])  # 1px white foamcore top cut edge
    cv.hline(11, 36, 27, yel[4])
    cv.hline(11, 36, 35, yel[3])
    cv.vline(10, 27, 35, yel[3])
    cv.vline(37, 27, 35, yel[3])
    # Crisp 3x5 pixel letters "N O V A" at y=29..33 with 1px dark breathing gap above & below!
    for idx, ch in enumerate(["N", "O", "V", "A"]):
        lx = 14 + idx * 5
        draw_glyph(cv, ch, lx, 29, yel[5], shadow=red[2])
        cv.set(lx + 1, 29, wht[6])

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c15-cinema-carpet-q (3x2 -> 48x32, Form-Class C)
# Glamorous movie-premiere plush crimson red-carpet runner flanked by front
# and back rows of gleaming gold brass stanchions & draped velvet ropes.
# ---------------------------------------------------------------------------
def gen_premiere_carpet() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    crm = R["cream"]
    wht = R["white"]

    # === Back Row of 3 Gold Brass Stanchions (x=8, 24, 40; base y=8..10, shaft y=1..8) ===
    back_posts = [8, 24, 40]
    for px in back_posts:
        # Elliptical weighted brass floor disc (5x3) + ground shadow
        cv.hline(px - 1, px + 3, 10, kuro[0])
        cv.rect(px - 2, 8, px + 2, 9, yel[2])
        cv.hline(px - 1, px + 1, 8, yel[4])
        # Slender 3px cylindrical post (shaded slightly deeper for back-row depth!)
        cv.vline(px - 1, 3, 8, yel[1])
        cv.vline(px, 3, 8, yel[4])
        cv.vline(px + 1, 3, 8, yel[2])
        # Round brass crown finial
        cv.rect(px - 1, 1, px + 1, 2, yel[3])
        cv.set(px, 1, crm[5])

    # Back Row Draped Velvet Ropes (catenary sag between 8..24 and 24..40)
    for seg_x0, seg_x1 in ((9, 23), (25, 39)):
        mid = (seg_x0 + seg_x1) / 2.0
        half = (seg_x1 - seg_x0) / 2.0
        for x in range(seg_x0, seg_x1 + 1):
            t = abs(x - mid) / half
            ry = int(round(6.8 - 2.6 * (t * t)))
            cv.set(x, ry, red[3])
            cv.set(x, ry + 1, maple[2])
        # Gold snap hooks at ends
        cv.set(seg_x0, 4, yel[4])
        cv.set(seg_x1, 4, yel[4])

    # === Plush Crimson Red-Carpet Runner (x=2..45, y=10..27) ===
    # Contact shadow at bottom & right
    cv.hline(3, 46, 28, kuro[0])
    # Gold fringe tassels on left & right ends
    for fy in range(11, 27):
        tassel = yel[4] if fy % 2 == 0 else yel[2]
        cv.set(2, fy, tassel)
        cv.set(3, fy, yel[3])
        cv.set(44, fy, yel[3])
        cv.set(45, fy, tassel)

    # Main plush crimson carpet pile (x=4..43, y=10..27)
    cv.rect(4, 10, 43, 27, maple[1])
    cv.rect(4, 11, 43, 26, red[2])
    # Woven gold Greek-key / premiere border stripes near top & bottom edges
    cv.hline(4, 43, 11, yel[3])
    cv.hline(4, 43, 12, maple[3])
    cv.hline(4, 43, 25, yel[4])
    cv.hline(4, 43, 26, maple[2])
    for gx in range(5, 43, 3):
        cv.set(gx, 11, yel[5])
        cv.set(gx + 1, 25, yel[5])

    # Subtle woven velvet pile sheen & central star-walk motif
    for y in range(13, 25):
        for x in range(5, 43):
            if (x + y * 2) % 7 == 0:
                cv.set(x, y, red[3])
            elif (x * 3 + y) % 11 == 0:
                cv.set(x, y, maple[3])
    # Three subtle gold premiere stars inlaid down the center of the runner!
    for scx in (14, 24, 34):
        cv.hline(scx - 1, scx + 1, 18, yel[4])
        cv.vline(scx, 17, 19, yel[4])
        cv.set(scx, 18, yel[5])

    # Shadow cast by front velvet ropes onto the carpet
    for seg_x0, seg_x1 in ((10, 23), (26, 39)):
        mid = (seg_x0 + seg_x1) / 2.0
        half = (seg_x1 - seg_x0) / 2.0
        for x in range(seg_x0, seg_x1 + 1):
            t = abs(x - mid) / half
            sy = int(round(25.2 - 1.8 * (t * t)))
            if 12 <= sy <= 25:
                cv.set(x, sy, maple[1])

    # === Front Row of 3 Gleaming Gold Brass Stanchions (x=8, 24, 40; base y=26..29, shaft y=15..27) ===
    # Offset down in Y (+18px below back row) with brighter foreground brass speculars!
    front_posts = [8, 24, 40]
    for px in front_posts:
        # Ground shadow beneath elliptical brass base
        cv.hline(px - 2, px + 3, 29, kuro[0])
        cv.hline(px - 1, px + 2, 30, kuro[0])
        # 6x3 elliptical brass base disc (y=26..28)
        cv.rect(px - 2, 27, px + 2, 28, yel[2])
        cv.hline(px - 2, px + 2, 27, yel[4])
        cv.hline(px - 1, px + 1, 26, yel[5])
        cv.set(px - 1, 27, crm[6])
        # Cylindrical 3px brass shaft (y=16..26)
        cv.vline(px - 1, 16, 26, yel[2])
        cv.vline(px, 16, 26, yel[5])
        cv.vline(px + 1, 16, 26, ora[3])
        cv.set(px, 18, wht[6])
        cv.set(px, 22, crm[6])
        # Gleaming ball finial crown (y=13..15)
        cv.rect(px - 1, 13, px + 1, 15, yel[4])
        cv.set(px, 13, wht[6])
        cv.set(px - 1, 14, yel[5])
        cv.set(px + 1, 15, ora[3])

    # Front Row Lush Braided Crimson Velvet Ropes (y=17..22)
    for seg_x0, seg_x1 in ((10, 22), (26, 38)):
        mid = (seg_x0 + seg_x1) / 2.0
        half = max(1.0, (seg_x1 - seg_x0) / 2.0)
        for x in range(seg_x0, seg_x1 + 1):
            t = abs(x - mid) / half
            ry = int(round(21.2 - 3.2 * (t * t)))
            cv.set(x, ry, red[4] if x % 2 == 0 else ora[4])
            cv.set(x, ry + 1, red[2])
            cv.set(x, ry + 2, maple[0])
        # Gold snap-hook collars
        cv.rect(seg_x0 - 1, 17, seg_x0, 18, yel[5])
        cv.rect(seg_x1, 17, seg_x1 + 1, 18, yel[5])

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c15-cinema-screen-ed (4x3 -> 64x48, Form-Class B)
# Classic theater glowing cinema screen framed by 5px 3/4 mahogany cornice,
# richly pleated crimson velvet stage curtains, 6px 3/4 stage deck & footlights.
# ---------------------------------------------------------------------------
def gen_cinema_screen_stage() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    kuro = R["kuro"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    wd = R["wood"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    cwt = R["coolwhite"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    nav = R["navy"]

    # Ground contact shadow
    cv.rect(3, 45, 62, 46, kuro[0])

    # === 5px 3/4 Upper Proscenium Cornice Box (x=2..61, y=2..6, Class B!) ===
    cv.rect(2, 2, 61, 36, dwd[0])
    cv.rect(3, 2, 60, 5, wd[3])
    cv.hline(3, 60, 2, wd[5])
    cv.hline(4, 59, 3, wd[4])
    # 1px gilded brass cornice front molding at y=6
    cv.hline(2, 61, 6, yel[4])
    for gx in range(5, 59, 6):
        cv.hline(gx, gx + 2, 6, yel[5])

    # === Glowing Widescreen Silver Cinema Screen (x=13..50, y=10..34) ===
    # Matte charcoal theater masking frame
    cv.rect(13, 10, 50, 34, kuro[0])
    cv.rect(14, 11, 49, 33, kuro[1])
    # Silver widescreen canvas (x=15..48, y=12..32) displaying a warm cinematic golden-hour skyline & starlight scene!
    for y in range(12, 33):
        for x in range(15, 49):
            if y < 16:
                c = blu[4] if 18 <= x <= 45 else blu[3]
            elif y < 20:
                c = gls[5] if 17 <= x <= 46 else gls[4]
            elif y < 24:
                c = crm[5]
            elif y < 28:
                c = yel[5] if 21 <= x <= 42 else crm[4]
            else:
                c = nav[1]
            cv.set(x, y, c)

    # Glowing cinema sun / spotlight center on screen (cx=32, cy=23)
    cv.ellipse_fill(31.5, 22.5, 6.5, 3.8, crm[6])
    cv.ellipse_fill(31.5, 22.5, 3.5, 2.2, wht[6])
    # Dramatic romantic city/mountain silhouette across bottom of movie frame (y=26..32)
    skyline = [29, 28, 28, 26, 26, 29, 27, 25, 25, 28, 30, 27, 26, 28, 29, 25, 25, 27, 29, 28, 26, 26, 28, 30, 27, 27, 29, 28, 26, 27, 29, 30, 28, 29]
    for idx, top_y in enumerate(skyline):
        sx = 15 + idx
        cv.vline(sx, top_y, 32, nav[1])
        if idx % 3 == 0 and top_y < 29:
            cv.set(sx, top_y + 2, yel[4])  # tiny lit skyscraper windows
    # Cinema letterbox subtle top/bottom 1px border & subtitle line
    cv.hline(25, 38, 30, wht[6])

    # === Left & Right Richly Pleated Crimson Velvet Wing Curtains (x=3..14 & x=49..60, y=7..35) ===
    pleat_pattern = [maple[1], maple[2], red[2], red[4], red[3], maple[2]]
    for side_x0, is_left in ((3, True), (49, False)):
        for dx in range(12):
            px = side_x0 + dx
            col = pleat_pattern[dx % len(pleat_pattern)]
            # Inner edge catches warm screen bounce-light!
            if (is_left and dx >= 10) or (not is_left and dx <= 1):
                col = red[4] if dx in (10, 1) else ora[4]
            # Curtain cinch silhouette around y=25..27 (curves inward toward wall!)
            for y in range(11, 36):
                cinch = 0
                if 22 <= y <= 29:
                    cinch = 2 if 24 <= y <= 27 else 1
                if is_left and dx >= 12 - cinch:
                    continue
                if not is_left and dx < cinch:
                    continue
                cv.set(px, y, col)

        # Gold braided tieback cord & dangling tassel at y=25..29
        tx0 = side_x0 + 1 if is_left else side_x0 + 2
        tx1 = side_x0 + 9 if is_left else side_x0 + 10
        cv.hline(tx0, tx1, 25, yel[4])
        cv.hline(tx0, tx1, 26, ora[3])
        tassel_x = tx1 if is_left else tx0
        cv.set(tassel_x, 25, yel[5])
        cv.vline(tassel_x, 27, 30, yel[4])
        cv.set(tassel_x, 30, yel[5])

    # === Upper Scalloped Crimson Velvet Valance & Gold Bullion Fringe (y=7..13) ===
    for x in range(3, 61):
        # 4 graceful festoon scallops across the width
        local = (x - 3) % 14
        scallop_drop = [0, 1, 2, 2, 3, 3, 3, 3, 3, 3, 2, 2, 1, 0][local]
        bot_y = 9 + scallop_drop
        pleat_c = red[3] if (local in (3, 4, 8, 9)) else (red[4] if local in (5, 6, 7) else maple[2])
        if local in (0, 13):
            pleat_c = maple[1]
        cv.vline(x, 7, bot_y, pleat_c)
        # Gold bullion fringe along the scalloped hem
        cv.set(x, bot_y + 1, yel[5] if x % 2 == 0 else yel[3])
        cv.set(x, bot_y + 2, maple[0] if x > 14 and x < 49 else maple[1])

    # === 6px Deep 3/4 Polished Theater Stage Deck & Footlights (x=2..61, y=35..44, Class B!) ===
    cv.rect(2, 35, 61, 45, dwd[0])
    # 6px 3/4 stage wooden plank deck (y=35..40)
    cv.rect(3, 35, 60, 39, fwd[2])
    cv.hline(3, 60, 35, fwd[1])
    cv.hline(3, 60, 37, fwd[3])
    cv.hline(3, 60, 39, fwd[3])
    # Warm screen reflection glow across center of polished wood stage floor
    cv.rect(18, 36, 45, 38, fwd[4])
    cv.hline(23, 40, 37, fwd[5])
    # Plank seams
    for sx in range(8, 58, 9):
        cv.vline(sx, 35, 39, fwd[1])
    # 1px gleaming brass/maple stage front nosing lip at y=40
    cv.hline(3, 60, 40, yel[3])
    cv.hline(16, 47, 40, yel[4])

    # 5 Warm Glowing Brass Theater Footlight Shells along front of stage deck (y=38..40)
    for fx in (11, 21, 31, 41, 51):
        cv.rect(fx - 1, 39, fx + 2, 40, dwd[1])
        cv.hline(fx, fx + 1, 39, yel[5])
        cv.hline(fx, fx + 1, 38, crm[6])  # warm upward pool of footlight!

    # Stage Front Riser Apron (y=41..44): mahogany recessed panels & subwoofer grilles
    cv.rect(3, 41, 60, 44, dwd[2])
    cv.hline(3, 60, 41, dwd[0])  # overhang shadow
    for rx in (6, 20, 35, 49):
        cv.rect(rx, 42, rx + 8, 43, kuro[1])
        for gx in range(rx + 1, rx + 8, 2):
            cv.set(gx, 42, dwd[3])

    return cv


# ---------------------------------------------------------------------------
# Batch Registry & 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c15-cinema-popcorn-b", 4, 2, "A", gen_popcorn_bar),
    ("mo2k-c15-cinema-seats-4", 4, 2, "A", gen_cinema_seats_4),
    ("mo2k-c15-cinema-poster-lb", 2, 3, "B", gen_poster_lightbox),
    ("mo2k-c15-cinema-ticket-k", 2, 3, "B", gen_ticket_kiosk),
    ("mo2k-c15-cinema-proj-lens", 3, 2, "A", gen_cinema_projector),
    ("mo2k-c15-cinema-showtime", 4, 2, "B", gen_showtime_board),
    ("mo2k-c15-cinema-ticket-pd", 2, 2, "A", gen_ticket_podium),
    ("mo2k-c15-cinema-standee", 3, 3, "B", gen_cinema_standee),
    ("mo2k-c15-cinema-carpet-q", 3, 2, "C", gen_premiere_carpet),
    ("mo2k-c15-cinema-screen-ed", 4, 3, "B", gen_cinema_screen_stage),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 320
    cell_h = 248
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    dr = ImageDraw.Draw(sheet)
    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c15_b06 (Cinema / Theater / Box-Office / Popcorn Bar 10) @ 4x QA",
        fill=(242, 232, 196, 255),
    )

    for idx, (item_id, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card box
        dr.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(40, 37, 54, 255), outline=(88, 84, 108, 255))
        label = f"{idx+1:02d}. {item_id}  [{wt}x{ht} | {img.width}x{img.height}px | Class {fcls}]"
        dr.text((cx0 + 12, cy0 + 10), label, fill=(236, 219, 149, 255))

        # Checkerboard stage centered inside card
        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 34 + (cell_h - 46 - up.height) // 2

        chk = 8
        for yy in range(0, up.height, chk):
            for xx in range(0, up.width, chk):
                cc = (58, 55, 74, 255) if ((xx // chk) + (yy // chk)) % 2 == 0 else (48, 45, 62, 255)
                dr.rectangle([sx + xx, sy + yy, min(sx + up.width - 1, sx + xx + chk - 1), min(sy + up.height - 1, sy + yy + chk - 1)], fill=cc)

        sheet.alpha_composite(up, (sx, sy))
        # Subtle 16px*4 tile grid boundary frame
        dr.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(118, 112, 138, 255))

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (wt * 16, ht * 16), f"Size mismatch for {item_id}"
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        rendered.append((item_id, wt, ht, fcls, cv.img))
        print(f"Generated {out_path.name} ({cv.w}x{cv.h}px, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
