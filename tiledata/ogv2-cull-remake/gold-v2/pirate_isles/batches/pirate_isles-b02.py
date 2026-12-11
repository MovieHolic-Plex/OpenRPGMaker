#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b02 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually crafted with bespoke 3/4 top-down orthographic geometry.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b02_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-bollard (16x16) — Cast-iron mooring bollard with wide mushroom cap & hawser on stone plinth
# ---------------------------------------------------------------------------
def draw_pi_bollard() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    st = P["stone"]
    ir = P["steel"]
    rust1 = P["brick"][2]
    rp1, rp2, rp3, rp4, rp5 = (
        P["yellow"][1],
        P["yellow"][2],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )

    # Grounded contact shadow around beveled square stone quay block (y=13..15)
    c.hline(3, 14, 15, sh)
    c.hline(2, 14, 14, sh)
    c.set(14, 12, sh)
    c.set(14, 13, sh)

    # Square beveled stone quay block: 3/4 horizontal top plane (x=2..13, y=9..11) + front face (y=12..14)
    c.hline(3, 12, 9, st[3])
    c.hline(2, 13, 10, st[5])
    c.set(2, 10, st[4])
    c.set(13, 10, st[3])
    c.hline(2, 13, 11, st[6])
    c.set(2, 11, st[4])
    c.set(13, 11, st[3])

    # Stone front vertical face (y=12..14) with chiseled center seam & directional shading
    c.hline(2, 13, 12, st[3])
    c.set(2, 12, st[4])
    c.set(8, 12, st[2])
    c.set(13, 12, st[1])
    c.hline(2, 13, 13, st[2])
    c.set(2, 13, st[3])
    c.set(8, 13, st[1])
    c.set(13, 13, st[0])
    c.hline(3, 12, 14, st[0])

    # 4 corner iron anchor bolts fastening base plate onto the stone quay block
    c.set(3, 10, ir[5])
    c.set(12, 10, ir[3])
    c.set(3, 11, ir[2])
    c.set(12, 11, ir[1])

    # Cast-iron base flange collar & shadow on stone top (x=4..11, y=10..11)
    c.hline(5, 11, 11, st[1])
    c.hline(4, 11, 10, ir[2])
    c.set(5, 10, ir[4])
    c.set(6, 10, ir[5])
    c.set(9, 10, rust1)
    c.set(10, 10, ir[1])
    c.set(11, 10, ir[0])

    # Sturdy waisted cast-iron bollard post (x=5..10, y=5..9)
    for y in range(5, 10):
        c.set(5, y, ir[4])
        c.set(6, y, ir[5])
        c.set(7, y, ir[3])
        c.set(8, y, ir[2])
        c.set(9, y, ir[1])
        c.set(10, y, ir[0])

    # Thick braided hemp mooring hawser wrapped twice around the iron post + trailing end
    for x, col in [(4, rp4), (5, rp5), (6, rp4), (7, rp3), (8, rp4), (9, rp2), (10, rp2), (11, rp1)]:
        c.set(x, 7, col)
    c.set(4, 6, rp3)
    c.set(11, 6, rp2)
    for x, col in [(4, rp3), (5, rp4), (6, rp5), (7, rp4), (8, rp3), (9, rp2), (10, rp1)]:
        c.set(x, 8, col)
    # Trailing hawser rope tail draping down left-front over the stone block
    c.set(3, 9, rp4)
    c.set(4, 9, rp2)
    c.set(2, 10, rp5)
    c.set(3, 10, rp3)
    c.set(1, 11, rp4)
    c.set(2, 11, rp2)
    c.set(1, 12, rp3)
    c.set(1, 13, sh)

    # Deep under-cap shadow right below the overhanging mushroom head (y=5)
    c.hline(5, 10, 5, ir[0])
    c.set(5, 5, ir[1])

    # Bold Overhanging 3/4 Elliptical Mushroom Cap (x=3..12, y=1..4 -> 10px wide flared head!)
    for x, y, col in [
        (5, 1, ir[4]), (6, 1, ir[5]), (7, 1, ir[5]), (8, 1, ir[4]), (9, 1, ir[3]), (10, 1, ir[2]),
        (4, 2, ir[5]), (5, 2, ir[6]), (6, 2, ir[6]), (7, 2, ir[5]), (8, 2, ir[4]), (9, 2, ir[4]), (10, 2, ir[3]), (11, 2, ir[1]),
        (3, 3, ir[4]), (4, 3, ir[5]), (5, 3, ir[5]), (6, 3, ir[4]), (7, 3, ir[4]), (8, 3, ir[3]), (9, 3, ir[3]), (10, 3, ir[2]), (11, 3, ir[2]), (12, 3, ir[0]),
        (4, 4, ir[2]), (5, 4, ir[3]), (6, 4, ir[3]), (7, 4, ir[2]), (8, 4, ir[2]), (9, 4, ir[1]), (10, 4, ir[1]), (11, 4, ir[0]),
    ]:
        c.set(x, y, col)

    c.save("pi-bollard")


# ---------------------------------------------------------------------------
# 2. pi-bones (16x16) — Bleached pile of three skulls & crossed bones on cave floor
# ---------------------------------------------------------------------------
def draw_pi_bones() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    cavity = P["darkwood"][0]
    bn0 = P["cream"][1]
    bn1 = P["straw"][2]
    bn2 = P["cream"][3]
    bn3 = P["cream"][4]
    bn4 = P["cream"][5]
    bn5 = P["cream"][6]

    # Irregular organic contact shadow under skulls and protruding bone knuckles
    for x, y in [
        (1, 13), (2, 13), (3, 13), (4, 13), (5, 13), (6, 13),
        (7, 13), (8, 13), (9, 13), (10, 13), (11, 13), (12, 13), (13, 13), (14, 13),
        (3, 14), (4, 14), (5, 14), (10, 14), (11, 14), (12, 14),
        (2, 6), (13, 6), (15, 12),
    ]:
        c.set(x, y, sh)

    # Crossed bleached femur bones extending diagonally from beneath the three skulls
    # Upper-left bone knuckle (x=1..4, y=4..6)
    for x, y, col in [
        (1, 4, bn4), (2, 4, bn5), (1, 5, bn3), (2, 5, bn4), (3, 5, bn3), (4, 6, bn2),
    ]:
        c.set(x, y, col)
    # Upper-right bone knuckle (x=11..14, y=4..6)
    for x, y, col in [
        (13, 4, bn4), (14, 4, bn3), (12, 5, bn3), (13, 5, bn4), (14, 5, bn1), (11, 6, bn2),
    ]:
        c.set(x, y, col)
    # Lower-left crossed femur knuckle (x=0..3, y=11..12)
    for x, y, col in [
        (1, 11, bn4), (2, 11, bn3), (0, 12, bn4), (1, 12, bn5), (2, 12, bn2),
    ]:
        c.set(x, y, col)
    # Lower-right femur knuckle (x=13..15, y=11..12)
    for x, y, col in [
        (13, 11, bn3), (14, 11, bn4), (13, 12, bn2), (14, 12, bn5), (15, 12, bn2),
    ]:
        c.set(x, y, col)
    # Central lower rib fragment bridging between the two foreground skulls (x=6..9, y=12)
    c.set(6, 12, bn2)
    c.set(7, 12, bn4)
    c.set(8, 12, bn3)

    # --- SKULL 1: Apex top-center skull (x=5..10, y=2..7) ---
    for x, y, col in [
        (6, 2, bn4), (7, 2, bn5), (8, 2, bn4), (9, 2, bn3),
        (5, 3, bn4), (6, 3, bn5), (7, 3, bn5), (8, 3, bn4), (9, 3, bn3), (10, 3, bn2),
        (5, 4, bn3), (6, 4, bn4), (7, 4, bn4), (8, 4, bn3), (9, 4, bn2), (10, 4, bn1),
        (5, 5, bn2), (6, 5, cavity), (7, 5, bn3), (8, 5, cavity), (9, 5, bn2), (10, 5, bn0),
        (6, 6, bn3), (7, 6, cavity), (8, 6, bn2), (9, 6, bn1),
        (6, 7, bn2), (7, 7, bn3), (8, 7, bn1), (9, 7, cavity),
    ]:
        c.set(x, y, col)

    # --- SKULL 2: Lower-left skull tilted slightly left (x=2..7, y=7..12) ---
    for x, y, col in [
        (3, 7, bn4), (4, 7, bn5), (5, 7, bn4), (6, 7, bn2),
        (2, 8, bn4), (3, 8, bn5), (4, 8, bn5), (5, 8, bn4), (6, 8, bn3), (7, 8, bn1),
        (2, 9, bn3), (3, 9, bn4), (4, 9, bn4), (5, 9, bn3), (6, 9, bn2), (7, 9, cavity),
        (2, 10, bn2), (3, 10, cavity), (4, 10, bn3), (5, 10, cavity), (6, 10, bn2),
        (3, 11, bn3), (4, 11, cavity), (5, 11, bn2), (6, 11, bn1),
        (3, 12, bn3), (4, 12, bn1), (5, 12, bn3),
    ]:
        c.set(x, y, col)

    # --- SKULL 3: Lower-right skull angled three-quarter right (x=8..13, y=7..12) ---
    for x, y, col in [
        (9, 7, bn3), (10, 7, bn4), (11, 7, bn4), (12, 7, bn2),
        (8, 8, bn2), (9, 8, bn4), (10, 8, bn5), (11, 8, bn4), (12, 8, bn3), (13, 8, bn1),
        (8, 9, bn1), (9, 9, bn3), (10, 9, bn4), (11, 9, bn3), (12, 9, bn2), (13, 9, bn1),
        (8, 10, bn1), (9, 10, bn3), (10, 10, cavity), (11, 10, bn3), (12, 10, cavity), (13, 10, bn0),
        (9, 11, bn2), (10, 11, bn3), (11, 11, cavity), (12, 11, bn2),
        (9, 12, bn1), (10, 12, bn3), (11, 12, bn1), (12, 12, bn2),
    ]:
        c.set(x, y, col)

    c.save("pi-bones")


# ---------------------------------------------------------------------------
# 3. pi-bookshelf-ship (32x32) — Captain's dark teak ship bookcase with rope rails & rolled charts
# ---------------------------------------------------------------------------
def draw_pi_bookshelf_ship() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    dw = P["darkwood"]
    wd = P["cha"]
    br1, br2, br3, br4 = P["orange"][1], P["orange"][2], P["orange"][3], P["orange"][4]
    gold_hi = P["rooftile"][6]
    rp3, rp4, rp5 = P["yellow"][3], P["yellow"][4], P["yellow"][5]
    cr = P["cream"]

    # Grounded shadow under bolted cabin plinth (y=30..31)
    c.hline(2, 30, 30, dw[0])
    c.hline(3, 30, 31, sh)

    # Outer ship cabinet frame (x=2..29, y=3..29) — strictly straight vertical sides!
    # 5px deep 3/4 Top Plane (y=3..7) + 1px front crown edge (y=8) + overhang shadow (y=9)
    c.hline(2, 29, 3, dw[2])
    for y in range(4, 8):
        c.hline(3, 28, y, wd[4] if y in (4, 6) else wd[3])
    c.hline(4, 27, 5, wd[5])
    c.vline(2, 4, 29, dw[1])
    c.vline(29, 4, 29, dw[0])

    # Brass corner reinforcement L-plates on top corners (shipboard joinery)
    for x, y, col in [
        (2, 3, br3), (3, 3, br4), (2, 4, br4),
        (28, 3, br3), (29, 3, br2), (29, 4, br2),
        (2, 8, gold_hi), (3, 8, br4),
        (28, 8, br4), (29, 8, br2),
    ]:
        c.set(x, y, col)

    # Front crown moulding lip (y=8) & eave shadow (y=9)
    c.hline(4, 27, 8, wd[6])
    c.hline(3, 28, 9, dw[0])

    # --- ROLLED NAUTICAL CHARTS & BRASS DIVIDER CASE ON TOP PLANE (y=2..7) ---
    # Back rolled parchment sea chart (x=5..17, y=2..4)
    c.hline(6, 17, 5, dw[1])
    c.hline(6, 16, 2, cr[5])
    c.hline(5, 16, 3, cr[6])
    c.hline(6, 16, 4, cr[3])
    c.set(5, 2, cr[3])
    c.set(5, 4, dw[2])
    c.set(11, 2, P["red"][4])
    c.set(11, 3, P["red"][3])
    c.set(11, 4, P["red"][1])

    # Overlapping foreground rolled chart (x=9..21, y=4..6)
    c.hline(10, 21, 7, dw[1])
    c.hline(10, 20, 4, cr[5])
    c.hline(9, 20, 5, cr[6])
    c.hline(10, 20, 6, cr[4])
    c.set(9, 4, cr[3])
    c.set(9, 6, dw[2])
    c.set(15, 4, P["blue"][4])
    c.set(15, 5, P["blue"][3])
    c.set(15, 6, P["blue"][1])

    # Brass navigator's instrument case on right top (x=22..26, y=3..6)
    c.hline(23, 27, 7, dw[1])
    c.hline(22, 26, 3, br3)
    c.hline(22, 26, 4, gold_hi)
    c.set(26, 4, br3)
    c.hline(22, 26, 5, br4)
    c.hline(22, 26, 6, br1)
    c.set(24, 5, gold_hi)

    # --- CABINET STILES & TWO SHELF TIERS (y=10..23) ---
    for y in range(10, 24):
        c.set(3, y, wd[4])
        c.set(4, y, wd[2])
        c.set(15, y, wd[4])
        c.set(16, y, wd[2])
        c.set(27, y, wd[3])
        c.set(28, y, wd[1])

    # Dark recessed interior alcoves
    c.fill(5, 10, 14, 23, dw[0])
    c.fill(17, 10, 26, 23, dw[0])

    # Middle horizontal shelf plank (y=16..17)
    c.hline(4, 15, 16, wd[5])
    c.hline(16, 27, 16, wd[5])
    c.hline(5, 14, 17, dw[2])
    c.hline(17, 26, 17, dw[2])

    # --- CLEAN SOLID LEATHER BOOK SPINES (no white confetti tops!) ---
    def draw_book(x0: int, x1: int, top_y: int, bot_y: int, hi: tuple, sh_c: tuple, band: tuple | None = None) -> None:
        for y in range(top_y, bot_y + 1):
            is_band = band is not None and y == top_y + 1
            c.set(x0, y, band if is_band else hi)
            if x1 > x0:
                for bx in range(x0 + 1, x1 + 1):
                    c.set(bx, y, sh_c)

    # Upper-left shelf books (y=10..15)
    draw_book(5, 6, 10, 15, P["red"][4], P["red"][2], br4)
    draw_book(7, 8, 11, 15, P["navy"][4], P["navy"][2])
    draw_book(9, 9, 10, 15, cr[4], cr[2])
    draw_book(10, 11, 11, 15, P["teal"][3], P["teal"][1])
    draw_book(12, 13, 10, 15, wd[5], wd[2], br4)
    draw_book(14, 14, 11, 15, P["brick"][4], P["brick"][2])

    # Upper-right shelf books + miniature brass globe (y=10..15)
    draw_book(17, 18, 11, 15, P["blue"][4], P["blue"][2])
    draw_book(19, 20, 10, 15, wd[4], wd[2], br4)
    draw_book(21, 21, 11, 15, P["red"][3], P["red"][1])
    # Miniature navigation globe (x=23..26, y=11..15)
    c.set(24, 11, P["teal"][4])
    c.set(25, 11, P["teal"][3])
    c.set(23, 12, P["teal"][5])
    c.set(24, 12, P["green"][4])
    c.set(25, 12, P["teal"][2])
    c.set(26, 12, gold_hi)
    c.set(23, 13, P["teal"][3])
    c.set(24, 13, P["teal"][2])
    c.set(25, 13, br4)
    c.set(24, 14, gold_hi)
    c.hline(23, 25, 15, br3)

    # Lower-left shelf books (y=18..22)
    draw_book(5, 6, 18, 22, wd[5], wd[2], br4)
    draw_book(7, 8, 17, 22, P["teal"][4], P["teal"][2])
    draw_book(9, 10, 18, 22, P["red"][4], P["red"][1], gold_hi)
    draw_book(11, 12, 18, 22, P["navy"][3], P["navy"][1])
    draw_book(13, 14, 17, 22, cr[4], cr[2], P["red"][3])

    # Lower-right shelf books (y=17..22)
    draw_book(17, 18, 17, 22, P["maple"][4], P["maple"][2])
    draw_book(19, 19, 18, 22, cr[5], cr[3])
    draw_book(20, 21, 17, 22, P["navy"][4], P["navy"][2], br4)
    draw_book(22, 23, 18, 22, P["foliage"][4], P["foliage"][2])
    draw_book(24, 26, 17, 22, wd[4], wd[2], gold_hi)

    # --- NAUTICAL ROPE RETAINING RAILS ACROSS BOTH SHELF ROWS (y=13 & y=20) ---
    for ry in (13, 20):
        for rx in list(range(5, 15)) + list(range(17, 27)):
            c.set(rx, ry + 1, dw[0])  # crisp 1px drop shadow behind the taut rope!
            c.set(rx, ry, rp5 if rx % 2 == 1 else rp4)
        # Brass eye-bolts anchoring the rope rails into the stiles
        c.set(4, ry, gold_hi)
        c.set(15, ry, gold_hi)
        c.set(16, ry, br3)
        c.set(27, ry, br4)

    # --- LOWER SEA-LOCKER DRAWER BASE (y=23..29) ---
    c.hline(2, 29, 23, wd[6])
    c.set(2, 23, wd[4])
    c.set(29, 23, wd[2])
    c.hline(3, 28, 24, dw[1])

    for dx0, dx1 in [(4, 14), (17, 27)]:
        c.hline(dx0, dx1, 25, wd[4])
        c.fill(dx0, 26, dx1, 27, wd[2])
        c.hline(dx0, dx1, 28, dw[1])
        c.vline(dx0, 25, 28, wd[4])
        c.vline(dx1, 25, 28, dw[1])
        mx = (dx0 + dx1) // 2
        c.set(mx, 26, gold_hi)
        c.set(mx + 1, 26, br3)
        c.set(mx, 27, br2)

    c.vline(15, 25, 28, wd[3])
    c.vline(16, 25, 28, dw[2])
    c.hline(2, 29, 29, dw[1])
    for bx in (2, 3, 28, 29):
        c.set(bx, 28, P["steel"][4] if bx < 10 else P["steel"][3])
        c.set(bx, 29, P["steel"][2] if bx < 10 else P["steel"][1])

    c.save("pi-bookshelf-ship")


# ---------------------------------------------------------------------------
# 4. pi-broken-rowboat (32x16) — Wrecked clinker skiff with sharp V-bow & cracked hull in sand
# ---------------------------------------------------------------------------
def draw_pi_broken_rowboat() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    dw = P["darkwood"]
    cd = P["cedar"]
    wd = P["cha"]
    sd1, sd2, sd3, sd4 = P["earth"][2], P["earth"][4], P["straw"][4], P["yellow"][5]
    ir2, ir4 = P["steel"][2], P["steel"][4]

    # Grounded contact shadow following sharp pointed V-bow on left & wide transom stern on right
    for x, y in [
        (1, 8), (2, 9), (3, 10), (4, 11), (5, 12), (6, 12), (7, 13), (8, 13),
        (9, 14), (10, 14), (11, 14), (12, 15), (13, 15), (14, 15),
        (15, 15), (16, 15), (17, 15), (18, 15), (19, 15), (20, 14),
        (21, 14), (22, 14), (23, 14), (24, 14), (25, 13), (26, 13),
        (27, 13), (28, 12), (29, 12), (30, 11),
    ]:
        c.set(x, y, sh)

    # Dark hollow boat interior cavity — pointed bow at left (x=5..9), broad mid/stern at right (x=10..27)
    hull_span = {
        3: (12, 25),
        4: (9, 27),
        5: (7, 28),
        6: (5, 28),
        7: (3, 28),
        8: (5, 28),
        9: (7, 27),
        10: (9, 26),
        11: (11, 24),
    }
    for y, (x0, x1) in hull_span.items():
        c.hline(x0, x1, y, dw[1] if y < 8 else dw[0])

    # Interior bottom planking & curved timber ribs inside hull
    c.hline(8, 25, 7, wd[2])
    c.hline(7, 25, 8, cd[2])
    c.hline(10, 24, 9, dw[2])
    for rx in (9, 13, 17, 21, 25):
        for ry in range(4, 10):
            x0, x1 = hull_span[ry]
            if x0 <= rx <= x1:
                c.set(rx, ry, cd[3] if ry < 7 else wd[1])

    # Sharp triangular wooden bow deck & pointed stempost on left (x=1..7, y=5..9)
    for x, y, col in [
        (5, 5, cd[6]), (6, 5, cd[5]),
        (3, 6, cd[6]), (4, 6, cd[5]), (5, 6, cd[5]), (6, 6, cd[4]),
        (1, 7, cd[6]), (2, 7, cd[6]), (3, 7, cd[5]), (4, 7, cd[4]), (5, 7, cd[4]), (6, 7, dw[2]),
        (2, 8, cd[4]), (3, 8, cd[4]), (4, 8, wd[3]), (5, 8, wd[3]),
        (4, 9, wd[2]), (5, 9, wd[2]),
    ]:
        c.set(x, y, col)

    # Back (north) curved gunwale rail (y=2..5) — smashed gap at x=18..20!
    back_gunwale = [
        (12, 2, cd[6]), (13, 2, cd[6]), (14, 2, cd[6]), (15, 2, cd[5]), (16, 2, cd[5]), (17, 2, cd[4]),
        (21, 2, cd[5]), (22, 2, cd[5]), (23, 2, cd[5]), (24, 2, cd[4]),
        (9, 3, cd[6]), (10, 3, cd[6]), (11, 3, cd[5]), (12, 3, cd[4]),
        (24, 3, cd[5]), (25, 3, cd[5]), (26, 3, cd[4]),
        (7, 4, cd[6]), (8, 4, cd[5]), (26, 4, cd[4]), (27, 4, cd[4]),
    ]
    for x, y, col in back_gunwale:
        c.set(x, y, col)
    # Rusted iron oarlock pin on north gunwale
    c.set(14, 1, ir4)
    c.set(14, 2, ir2)

    # Snapped rower's thwart (bench plank) at x=13..15, y=3..10 with splintered center break
    c.hline(13, 15, 3, cd[5])
    c.hline(13, 15, 4, cd[4])
    c.set(13, 5, cd[5])
    c.set(14, 5, cd[3])
    c.set(14, 8, cd[4])
    c.set(15, 8, cd[3])
    c.hline(13, 15, 9, cd[5])
    c.hline(13, 15, 10, cd[4])

    # Broken wooden oar lying diagonally across stern cavity (x=19..26, y=4..8)
    for x, y, col in [
        (19, 8, wd[6]), (20, 8, wd[4]), (21, 7, wd[6]), (22, 7, wd[5]),
        (23, 6, wd[6]), (24, 6, wd[4]), (25, 5, wd[7]), (26, 5, wd[4]),
    ]:
        c.set(x, y, col)

    # Broad angled transom stern on right, cracked & half-sunk (x=27..30, y=4..11)
    for x, y, col in [
        (28, 4, cd[5]), (28, 5, cd[5]), (29, 5, cd[3]),
        (28, 6, cd[4]), (29, 6, cd[3]), (30, 6, wd[2]),
        (28, 7, wd[3]), (29, 7, wd[2]), (30, 7, wd[1]),
        (27, 8, cd[4]), (28, 8, wd[3]), (29, 8, wd[2]),
        (27, 9, cd[4]), (28, 9, wd[2]), (29, 9, wd[1]),
        (26, 10, cd[3]), (27, 10, wd[2]), (28, 10, wd[1]),
    ]:
        c.set(x, y, col)

    # Foreground (south) curved gunwale & 3/4 clinker outer hull strakes with hull breach at x=16..19
    fg_gunwale = [
        (5, 9, cd[6]), (6, 9, cd[5]),
        (7, 10, cd[6]), (8, 10, cd[6]), (9, 10, cd[5]),
        (10, 11, cd[6]), (11, 11, cd[6]), (12, 11, cd[5]), (13, 11, cd[6]), (14, 11, cd[5]), (15, 11, cd[4]),
        # Jagged inward hull crack at x=16..18
        (16, 11, dw[0]), (17, 11, dw[0]), (18, 11, wd[2]),
        (19, 11, cd[5]), (20, 11, cd[5]), (21, 11, cd[5]), (22, 11, cd[4]),
        (23, 11, cd[4]), (24, 10, cd[5]), (25, 10, cd[4]),
    ]
    for x, y, col in fg_gunwale:
        c.set(x, y, col)

    # Clinker overlapping hull planks on foreground exterior (y=10..13)
    for x in range(5, 26):
        if 16 <= x <= 18:
            c.set(x, 12, dw[0] if x == 17 else wd[1])
            continue
        if x <= 6:
            c.set(x, 10, cd[3])
            c.set(x, 11, wd[2])
        elif x <= 9:
            c.set(x, 11, cd[3])
            c.set(x, 12, wd[2])
        elif x <= 23:
            c.set(x, 12, cd[3] if x % 4 != 0 else wd[3])
            c.set(x, 13, wd[2] if x < 16 else wd[1])
        else:
            c.set(x, 11, cd[3])
            c.set(x, 12, wd[2])

    # Warm drifted beach sand banking up against the buried lower-right hull & spilling into breach
    sand_pixels = [
        (17, 9, sd3), (18, 9, sd2),
        (16, 10, sd3), (17, 10, sd4), (18, 10, sd3),
        (17, 12, sd4), (16, 13, sd3), (17, 13, sd4), (18, 13, sd3), (19, 13, sd2),
        (11, 14, sd3), (12, 14, sd4), (13, 14, sd3), (14, 14, sd2),
        (15, 14, sd3), (16, 14, sd4), (17, 14, sd3), (18, 14, sd2), (19, 14, sd2),
        (20, 13, sd3), (21, 13, sd3), (22, 13, sd2), (23, 13, sd2),
        (24, 12, sd3), (25, 12, sd2), (26, 12, sd2), (27, 11, sd3), (28, 11, sd1),
    ]
    for x, y, col in sand_pixels:
        c.set(x, y, col)

    c.save("pi-broken-rowboat")


# ---------------------------------------------------------------------------
# 5. pi-bunk-ship (16x32) — Narrow dark-timber ship's bunk with north pillow, blue wool blanket & leeboards
# ---------------------------------------------------------------------------
def draw_pi_bunk_ship() -> None:
    c = Canvas(16, 32)
    sh = P["kuro"][0]
    dw = P["darkwood"]
    wd = P["cha"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    br1, br2, br3, br4 = P["orange"][1], P["orange"][2], P["orange"][3], P["orange"][4]
    gold_hi = P["rooftile"][6]

    # Grounded contact shadow beneath corner posts & sea-locker base (y=30..31)
    c.hline(1, 14, 30, dw[0])
    c.hline(2, 14, 31, sh)
    c.vline(15, 6, 30, sh)

    # --- NORTH HEADBOARD (x=1..14, y=1..8) ---
    # 4px deep 3/4 Top Plane on Headboard (y=1..4) + bright front edge (y=5)
    c.hline(1, 14, 1, dw[2])
    c.hline(2, 13, 2, wd[5])
    c.hline(2, 13, 3, wd[4])
    c.hline(2, 13, 4, wd[6])
    # Brass corner caps on thick 2x2 north posts
    for px, is_left in [(1, True), (13, False)]:
        c.set(px, 1, br3)
        c.set(px + 1, 1, gold_hi if is_left else br2)
        c.set(px, 2, br4)
        c.set(px + 1, 2, br3 if is_left else br1)
    c.hline(1, 14, 5, dw[1])
    for y in range(6, 9):
        c.set(1, y, dw[1])
        c.set(2, y, wd[4])
        c.hline(3, 12, y, wd[3] if y == 6 else wd[2])
        c.set(13, y, wd[3])
        c.set(14, y, dw[0])

    # --- MATTRESS & NORTH BOLSTER PILLOW (x=3..12, y=7..13) ---
    c.fill(3, 7, 12, 13, cr[4])
    # Plump canvas bolster pillow at north end (x=4..11, y=7..11)
    c.hline(5, 10, 7, cr[5])
    c.hline(4, 11, 8, cr[6])
    c.hline(4, 11, 9, cr[6])
    c.set(4, 9, cr[5])
    c.set(11, 9, cr[4])
    c.hline(4, 11, 10, cr[4])
    c.hline(5, 10, 11, cr[2])

    # Crisp folded linen sheet turn-down (y=12..13)
    c.hline(3, 12, 12, cr[6])
    c.hline(3, 12, 13, cr[3])

    # --- FOLDED BLUE SAILOR'S WOOL BLANKET (x=3..12, y=14..22) ---
    for y in range(14, 23):
        for x in range(3, 13):
            if x <= 4:
                tone = bl[4]
            elif x <= 9:
                tone = bl[3]
            elif x <= 11:
                tone = bl[2]
            else:
                tone = nv[2]
            c.set(x, y, tone)

    # Fold crease + woven maritime sky/cream stripe near foot of blanket (y=19..20)
    c.hline(4, 11, 16, bl[4])
    c.hline(4, 11, 17, nv[2])
    c.hline(3, 12, 19, bl[5])
    c.set(11, 19, bl[4])
    c.set(12, 19, bl[3])
    c.hline(3, 12, 20, cr[5])
    c.set(11, 20, cr[4])
    c.set(12, 20, cr[3])
    c.hline(3, 12, 22, nv[1])

    # --- RAISED WOODEN SIDE LEEBOARDS / ROLL-RAILS (x=1..2 and x=13..14, y=8..22) ---
    # Left leeboard with clean climb-in dip at y=13..17 + brass bolt pins at y=9 & y=21
    for y in range(8, 23):
        c.set(1, y, dw[1])
        if 13 <= y <= 17:
            c.set(1, y, wd[3])
            c.set(2, y, dw[2])
        else:
            c.set(2, y, wd[5] if y in (8, 12, 18) else wd[4])
            c.set(3, y, nv[1] if y >= 14 else cr[2])
    c.set(2, 9, gold_hi)
    c.set(2, 21, gold_hi)

    # Right continuous leeboard rail against ship bulkhead (x=13..14)
    for y in range(8, 23):
        c.set(13, y, wd[4] if y < 15 else wd[3])
        c.set(14, y, dw[0])
    c.set(13, 9, br4)
    c.set(13, 21, br4)

    # --- SOUTH FOOTBOARD & UNDER-BUNK SEA LOCKER DRAWER (x=1..14, y=22..29) ---
    # 3px deep 3/4 Footboard Top Rail (y=22..24) + bright front edge (y=25)
    c.hline(1, 14, 22, dw[2])
    c.hline(2, 13, 23, wd[5])
    c.hline(2, 13, 24, wd[4])
    c.hline(2, 13, 25, wd[6])
    # Brass corner caps on south footboard posts
    for px, is_left in [(1, True), (13, False)]:
        c.set(px, 23, br4)
        c.set(px + 1, 23, gold_hi if is_left else br2)
        c.set(px, 24, br3)
        c.set(px + 1, 24, br2 if is_left else br1)

    # Footboard & under-bunk drawer front face (y=26..29)
    c.hline(1, 14, 26, dw[1])
    for y in range(27, 30):
        c.set(1, y, dw[1])
        c.set(2, y, wd[3])
        c.set(13, y, wd[2])
        c.set(14, y, dw[0])
    c.hline(3, 12, 27, wd[4])
    c.hline(3, 12, 28, wd[2])
    c.hline(3, 12, 29, dw[1])
    c.set(3, 28, dw[2])
    c.set(12, 28, dw[1])
    c.set(7, 28, gold_hi)
    c.set(8, 28, br3)

    c.save("pi-bunk-ship")


# ---------------------------------------------------------------------------
# 6. pi-bush (16x16) — Asymmetric multi-clump tropical shrub (no center split, no sphere!)
# ---------------------------------------------------------------------------
def draw_pi_bush() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    f0, f1, f2, f3, f4, f5, f6 = P["foliage"]
    g2, g3, g4, g5 = P["green"][2:]
    wd1, wd2, wd3 = P["cha"][1], P["cha"][2], P["cha"][3]

    # Grounded 2-step dark contact shadow at bottom-right (y=13..15)
    c.hline(4, 13, 15, sh)
    c.hline(2, 14, 14, sh)
    c.hline(3, 14, 13, f0)

    # Woody base stems peeking beneath lower leaf clusters (y=12..13)
    c.set(6, 13, wd2)
    c.set(7, 13, wd3)
    c.set(9, 13, wd1)

    # Asymmetric scalloped leaf silhouette base
    rows = {
        1: (5, 9),
        2: (3, 11),
        3: (2, 13),
        4: (2, 14),
        5: (1, 14),
        6: (1, 15),
        7: (1, 15),
        8: (1, 15),
        9: (2, 14),
        10: (2, 14),
        11: (2, 13),
        12: (3, 12),
    }
    for y, (x0, x1) in rows.items():
        c.hline(x0, x1, y, f1 if y < 10 else f0)
    for nx, ny in [(10, 2), (2, 4), (14, 4), (15, 6), (14, 10)]:
        c.set(nx, ny, TRANSPARENT)

    # Asymmetric Cluster 1: Proud sunlit upper-center-left crown (x=4..9, y=1..5)
    for x, y, col in [
        (5, 1, g4), (6, 1, g5), (7, 1, g5), (8, 1, g4),
        (3, 2, g4), (4, 2, g5), (5, 2, f6), (6, 2, f6), (7, 2, g5), (8, 2, g4), (9, 2, f4),
        (2, 3, g3), (3, 3, g5), (4, 3, g5), (5, 3, g4), (6, 3, g4), (7, 3, f4), (8, 3, f4), (9, 3, f3),
        (3, 4, g4), (4, 4, f4), (5, 4, f4), (6, 4, f3), (7, 4, f3), (8, 4, f2),
    ]:
        c.set(x, y, col)

    # Cluster 2: Mid-right overlapping leaf mound (x=9..14, y=3..7)
    for x, y, col in [
        (11, 2, g3),
        (10, 3, g4), (11, 3, g4), (12, 3, f4), (13, 3, f2),
        (9, 4, g4), (10, 4, g5), (11, 4, f4), (12, 4, f3), (13, 4, f2),
        (9, 5, f4), (10, 5, f4), (11, 5, f3), (12, 5, f3), (13, 5, f2), (14, 5, f1),
        (10, 6, f3), (11, 6, f2), (12, 6, f2), (13, 6, f1),
    ]:
        c.set(x, y, col)

    # Cluster 3: Mid-left projecting sunlit leaf fan (x=1..6, y=5..10)
    for x, y, col in [
        (2, 5, g4), (3, 5, g5), (4, 5, f3),
        (1, 6, g3), (2, 6, g5), (3, 6, f6), (4, 6, g4), (5, 6, f3),
        (1, 7, g3), (2, 7, g4), (3, 7, g4), (4, 7, f4), (5, 7, f2),
        (1, 8, f3), (2, 8, f4), (3, 8, f3), (4, 8, f2),
        (2, 9, f3), (3, 9, f2),
    ]:
        c.set(x, y, col)

    # Cluster 4: Central foreground plump leaf pocket (x=5..10, y=5..11)
    for x, y, col in [
        (6, 5, g4), (7, 5, g5), (8, 5, f4),
        (6, 6, g5), (7, 6, f6), (8, 6, g4), (9, 6, f4),
        (6, 7, g4), (7, 7, g4), (8, 7, f4), (9, 7, f3), (10, 7, f2),
        (5, 8, f3), (6, 8, f4), (7, 8, f4), (8, 8, f3), (9, 8, f2),
        (5, 9, g3), (6, 9, f4), (7, 9, f3), (8, 9, f3), (9, 9, f2),
        (5, 10, f3), (6, 10, f3), (7, 10, f2), (8, 10, f2),
    ]:
        c.set(x, y, col)

    # Cluster 5: Lower-right shaded leaf lobes (x=10..15, y=7..12)
    for x, y, col in [
        (11, 7, f4), (12, 7, f3), (13, 7, f3), (14, 7, f2), (15, 7, f1),
        (10, 8, f3), (11, 8, f3), (12, 8, f3), (13, 8, f2), (14, 8, f1), (15, 8, f0),
        (10, 9, f3), (11, 9, f2), (12, 9, f2), (13, 9, f1), (14, 9, f1),
        (9, 10, f2), (10, 10, f2), (11, 10, f2), (12, 10, f1), (13, 10, f0),
        (3, 11, f2), (4, 11, f3), (5, 11, f2), (8, 11, f2), (9, 11, f2), (10, 11, f1),
        (4, 12, f1), (5, 12, f2), (8, 12, f1), (9, 12, f1),
    ]:
        c.set(x, y, col)

    c.save("pi-bush")


# ---------------------------------------------------------------------------
# 7. pi-bush-hibiscus (16x16) — Spreading tropical hibiscus shrub with crimson blooms & gold stamens
# ---------------------------------------------------------------------------
def draw_pi_bush_hibiscus() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    f0, f1, f2, f3, f4, _, _ = P["foliage"]
    g3, g4, g5 = P["green"][3:]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:]
    stamen = P["rooftile"][6]
    stamen_mid = P["orange"][4]
    wd2, wd3 = P["cha"][2], P["cha"][3]

    # Grounded shadow & woody root stems
    c.hline(3, 14, 15, sh)
    c.hline(2, 14, 14, sh)
    c.hline(2, 13, 13, f0)
    c.set(5, 13, wd3)
    c.set(8, 13, wd2)

    # Spreading multi-lobed tropical hibiscus foliage mass (x=0..15, y=2..13)
    foliage_rows = {
        2: (4, 12),
        3: (2, 14),
        4: (1, 14),
        5: (1, 15),
        6: (0, 15),
        7: (0, 15),
        8: (1, 15),
        9: (1, 14),
        10: (1, 14),
        11: (2, 13),
        12: (3, 12),
    }
    for y, (x0, x1) in foliage_rows.items():
        c.hline(x0, x1, y, f1 if y < 10 else f0)
    for nx, ny in [(7, 2), (10, 2), (14, 4), (0, 7), (15, 7), (14, 10)]:
        c.set(nx, ny, TRANSPARENT)

    leaf_pixels = [
        (4, 2, g4), (5, 2, g5), (6, 2, g4),
        (2, 3, g4), (3, 3, g5), (4, 3, g4), (5, 3, f4), (6, 3, f3),
        (1, 4, g3), (2, 4, g4), (6, 4, f3), (7, 4, g4),
        (8, 2, g4), (9, 2, g4), (11, 2, g3),
        (8, 3, g5), (9, 3, g4), (10, 3, f4), (11, 3, f4), (12, 3, f3), (13, 3, f2),
        (8, 4, g4), (9, 4, f4), (13, 4, f2),
        (0, 6, g3), (1, 6, g4), (2, 6, f4),
        (1, 7, g4), (2, 7, g3), (3, 7, f3),
        (1, 8, f4), (2, 8, f3), (3, 8, f2),
        (1, 9, g3), (2, 9, f4), (3, 9, f3), (4, 9, f2),
        (2, 10, f3), (3, 10, f3),
        (6, 6, g4), (7, 6, g5), (8, 6, f4),
        (5, 7, f3), (6, 7, g4), (7, 7, f4), (8, 7, f3), (9, 7, f2),
        (8, 8, g3), (9, 8, f4), (10, 8, f3), (13, 8, f2), (14, 8, f1),
        (8, 9, f3), (9, 9, f3), (10, 9, f2), (13, 9, f1),
        (8, 10, f3), (9, 10, f2), (13, 10, f1),
        (3, 11, f2), (4, 11, f3), (5, 11, f2), (8, 11, f2), (9, 11, f2), (10, 11, f1),
        (4, 12, f1), (5, 12, f2), (6, 12, f1), (9, 12, f1),
    ]
    for x, y, col in leaf_pixels:
        c.set(x, y, col)

    # Bloom 1: Upper-left hibiscus flower (x=2..5, y=3..6)
    for x, y, col in [
        (3, 3, rd4), (4, 3, rd5),
        (2, 4, rd4), (3, 4, rd1), (4, 4, stamen), (5, 4, rd4),
        (2, 5, rd3), (3, 5, rd4), (4, 5, rd3), (5, 5, rd2),
        (3, 6, rd2), (4, 6, rd1),
    ]:
        c.set(x, y, col)

    # Bloom 2: Upper-right hibiscus flower (x=10..13, y=4..7)
    for x, y, col in [
        (11, 4, rd4), (12, 4, rd5),
        (10, 5, rd4), (11, 5, rd1), (12, 5, stamen), (13, 5, rd3),
        (10, 6, rd3), (11, 6, rd4), (12, 6, rd3), (13, 6, rd2),
        (11, 7, rd2), (12, 7, rd1),
    ]:
        c.set(x, y, col)

    # Bloom 3: Foreground lower-left-center hibiscus flower (x=4..7, y=8..11)
    for x, y, col in [
        (5, 8, rd5), (6, 8, rd4),
        (4, 9, rd4), (5, 9, rd1), (6, 9, stamen), (7, 9, rd3),
        (4, 10, rd3), (5, 10, rd4), (6, 10, rd3), (7, 10, rd2),
        (5, 11, rd2), (6, 11, rd1),
    ]:
        c.set(x, y, col)

    # Bloom 4: Smaller lower-right blossom & top scarlet bud
    for x, y, col in [
        (11, 9, rd4), (12, 9, rd3),
        (10, 10, rd3), (11, 10, stamen_mid), (12, 10, rd2),
        (11, 11, rd1),
        (7, 1, rd4), (7, 2, rd3),
    ]:
        c.set(x, y, col)

    c.save("pi-bush-hibiscus")


# ---------------------------------------------------------------------------
# 8. pi-campfire (16x16) — Stone-ringed beach campfire with crossed driftwood logs & lively flames
# ---------------------------------------------------------------------------
def draw_pi_campfire() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    st = P["stone"]
    dw = P["darkwood"]
    wd = P["cha"]
    or1, or2, or3, or4, or5 = P["orange"][1:]
    rd2, rd3 = P["red"][2], P["red"][3]
    gold_hi = P["rooftile"][6]
    hot_core = P["cream"][6]

    # Grounded elliptical shadow beneath the cobble ring & protruding log ends (y=11..15)
    c.hline(3, 13, 15, sh)
    c.hline(2, 14, 14, sh)
    c.hline(1, 14, 13, sh)
    c.set(14, 11, sh)
    c.set(14, 12, sh)

    # Dark ash & glowing ember bed inside stone ring (x=3..12, y=8..13)
    c.fill(3, 8, 12, 12, dw[0])
    c.hline(4, 11, 11, or1)
    c.hline(5, 10, 10, or2)

    # Back semicircle stones peeking behind logs/flames (y=7..8)
    for sx0, sx1 in [(3, 4), (11, 12)]:
        c.hline(sx0, sx1, 7, st[4])
        c.hline(sx0, sx1, 8, or2)

    # Side cobbles forming elliptical ring (left x=1..2, right x=13..14, y=9..12)
    for x, y, col in [
        (1, 9, st[4]), (2, 9, st[5]),
        (1, 10, st[3]), (2, 10, or2),
        (1, 11, st[3]), (2, 11, st[4]),
        (1, 12, st[1]), (2, 12, st[2]),
        (13, 9, st[4]), (14, 9, st[2]),
        (13, 10, or2), (14, 10, st[1]),
        (13, 11, st[4]), (14, 11, st[1]),
        (13, 12, st[2]), (14, 12, st[0]),
    ]:
        c.set(x, y, col)

    # Distinct crisscrossed burning driftwood logs visibly extending across the firepit!
    # Diagonal log 1: upper-left (2,7) to lower-right (13,11)
    for x, y, col in [
        (2, 7, wd[5]), (2, 8, wd[3]), (3, 8, wd[4]), (4, 8, or3),
        (10, 10, or4), (11, 10, wd[5]), (12, 10, wd[4]), (12, 11, wd[2]), (13, 11, dw[2]),
    ]:
        c.set(x, y, col)
    # Diagonal log 2: upper-right (13,7) to lower-left (2,11)
    for x, y, col in [
        (13, 7, wd[4]), (12, 8, wd[4]), (13, 8, wd[2]), (11, 8, or3),
        (5, 10, or4), (4, 10, wd[5]), (3, 10, wd[4]), (3, 11, wd[3]), (2, 11, wd[2]),
        # Glowing ember core between crossed logs
        (6, 11, rd3), (7, 11, or4), (8, 11, or4), (9, 11, rd3),
    ]:
        c.set(x, y, col)

    # --- LIVELY MULTI-TONGUE PIXEL FLAMES (x=4..11, y=1..10) ---
    flames = [
        (6, 1, or4), (10, 2, or3),
        (7, 2, rd3), (8, 2, or3),
        (5, 3, rd3), (7, 3, or4), (8, 3, or4),
        (5, 4, or3), (6, 4, or4), (7, 4, or5), (8, 4, or4), (10, 4, rd3),
        (4, 5, rd3), (5, 5, or4), (6, 5, or5), (7, 5, gold_hi), (8, 5, or5), (9, 5, or3), (10, 5, or4),
        (4, 6, or3), (5, 6, or5), (6, 6, gold_hi), (7, 6, hot_core), (8, 6, gold_hi), (9, 6, or4), (10, 6, or3),
        (5, 7, or4), (6, 7, gold_hi), (7, 7, hot_core), (8, 7, hot_core), (9, 7, gold_hi), (10, 7, or4),
        (5, 8, or4), (6, 8, gold_hi), (7, 8, hot_core), (8, 8, hot_core), (9, 8, gold_hi), (10, 8, rd2),
        (5, 9, or3), (6, 9, or5), (7, 9, gold_hi), (8, 9, gold_hi), (9, 9, or4),
        (6, 10, or4), (7, 10, or5), (8, 10, or4),
    ]
    for x, y, col in flames:
        c.set(x, y, col)

    # Foreground rounded beach cobbles in front of the glowing log bed (y=12..14)
    # Left stone (x=2..5, y=12..14)
    c.hline(3, 5, 12, st[5])
    c.set(5, 12, or3)
    c.hline(2, 5, 13, st[3])
    c.set(5, 13, st[1])
    c.hline(3, 4, 14, st[1])
    # Center stone (x=6..9, y=12..14)
    c.hline(6, 9, 12, st[5])
    c.set(7, 12, or4)
    c.set(8, 12, or3)
    c.hline(6, 9, 13, st[4])
    c.set(9, 13, st[2])
    c.hline(6, 9, 14, st[2])
    c.set(9, 14, st[0])
    # Right stone (x=10..13, y=12..14)
    c.hline(10, 12, 12, st[4])
    c.set(10, 12, or3)
    c.hline(10, 13, 13, st[3])
    c.set(13, 13, st[1])
    c.hline(10, 12, 14, st[1])

    c.save("pi-campfire")


# ---------------------------------------------------------------------------
# 9. pi-candelabra (16x32) — Tall wrought-iron standing candelabra with wide round 3/4 drip pan & 3 distinct candles
# ---------------------------------------------------------------------------
def draw_pi_candelabra() -> None:
    c = Canvas(16, 32)
    sh = P["kuro"][0]
    kr = P["kuro"]
    ir = P["steel"]
    cr = P["cream"]
    or3, or4, or5 = P["orange"][3], P["orange"][4], P["orange"][5]
    rd3 = P["red"][3]
    gold_hi = P["rooftile"][6]

    # --- SPLAYED WROUGHT-IRON TRIPOD BASE (x=2..13, y=24..31) ---
    c.hline(3, 13, 30, sh)
    c.hline(5, 11, 29, sh)
    c.set(2, 30, sh)
    c.set(13, 30, sh)
    c.hline(4, 12, 31, sh)

    # Back tripod leg (higher & darker for 3/4 depth)
    c.set(7, 27, ir[2])
    c.set(8, 27, ir[1])
    c.set(7, 28, kr[1])
    c.set(8, 28, sh)

    # Left foreground scrolled iron leg (x=2..6, y=25..29)
    for x, y, col in [
        (5, 25, ir[4]), (6, 25, ir[3]),
        (4, 26, ir[5]), (5, 26, ir[3]),
        (3, 27, ir[5]), (4, 27, ir[2]),
        (2, 28, ir[4]), (3, 28, ir[3]), (4, 28, kr[1]),
        (2, 29, ir[5]), (3, 29, ir[2]), (4, 29, ir[3]),
    ]:
        c.set(x, y, col)

    # Right foreground scrolled iron leg (x=9..13, y=25..29)
    for x, y, col in [
        (9, 25, ir[3]), (10, 25, ir[2]),
        (10, 26, ir[4]), (11, 26, ir[2]),
        (11, 27, ir[3]), (12, 27, ir[1]),
        (11, 28, kr[1]), (12, 28, ir[3]), (13, 28, ir[1]),
        (11, 29, ir[2]), (12, 29, ir[1]), (13, 29, ir[2]),
    ]:
        c.set(x, y, col)

    # Turned central wrought-iron shaft & decorative forged knops (x=5..10, y=14..25)
    for y in range(14, 26):
        c.set(6, y, ir[3])
        c.set(7, y, ir[5])
        c.set(8, y, ir[2])
        c.set(9, y, kr[1])

    for cy in (18, 23):
        c.hline(5, 10, cy, ir[4])
        c.set(5, cy, ir[5])
        c.set(6, cy, ir[6])
        c.set(9, cy, ir[2])
        c.set(10, cy, ir[1])
        c.hline(5, 10, cy + 1, ir[2])
        c.set(6, cy + 1, ir[3])
        c.set(10, cy + 1, kr[1])

    # Scrolled wrought-iron corbel brackets supporting the wide round drip pan (x=3..12, y=14..16)
    for x, y, col in [
        (3, 14, ir[4]), (4, 14, ir[3]), (4, 15, ir[4]), (5, 15, ir[2]), (5, 16, ir[3]),
        (12, 14, ir[2]), (11, 14, ir[1]), (11, 15, ir[2]), (10, 15, kr[1]), (10, 16, kr[1]),
    ]:
        c.set(x, y, col)

    # --- WIDE ROUND 3/4 ELLIPTICAL IRON DRIP TRAY (x=1..14, y=8..14 -> 14x7 dish!) ---
    tray_rows = {
        8: (4, 11),
        9: (2, 13),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (2, 13),
        14: (4, 11),
    }
    for y, (x0, x1) in tray_rows.items():
        if y == 8:
            c.hline(x0, x1, y, ir[4])
        elif y in (9, 10, 11):
            c.hline(x0 + 1, x1 - 1, y, kr[1] if y < 11 else ir[1])  # deep dark dish basin!
            c.set(x0, y, ir[5])
            c.set(x1, y, ir[2])
        elif y == 12:
            c.hline(x0 + 1, x1 - 1, y, ir[2])
            c.set(x0, y, ir[5])
            c.set(x1, y, ir[1])
        elif y == 13:
            # Bright 3/4 front elliptical rim lip!
            c.hline(x0, x1, y, ir[5])
            c.set(3, y, ir[6])
            c.set(4, y, ir[6])
            c.set(11, y, ir[3])
            c.set(12, y, ir[2])
        elif y == 14:
            c.hline(x0, x1, y, ir[1])
            c.set(4, y, ir[2])
            c.set(11, y, kr[0])

    # --- THREE DISTINCT SEPARATED PILLAR CANDLES STANDING IN THE TRAY ---
    # Notice dark 1px separation gaps at x=5 and x=10 so all 3 candles read individually!
    dw_wick = P["darkwood"][1]

    # 1) Back-center tallest pillar candle (x=6..9, y=4..10, sitting higher in rear of ellipse)
    for y in range(5, 11):
        c.set(6, y, cr[6] if y <= 6 else cr[5])
        c.set(7, y, cr[5])
        c.set(8, y, cr[4])
        c.set(9, y, cr[2])
    c.hline(7, 8, 4, P["yellow"][5])
    c.set(7, 3, dw_wick)
    # Back-center flame (y=0..2, x=6..8)
    c.set(7, 0, or3)
    c.set(7, 1, gold_hi)
    c.set(8, 1, or4)
    c.set(6, 2, or4)
    c.set(7, 2, cr[6])
    c.set(8, 2, or5)

    # 2) Left foreground pillar candle (x=2..4, y=6..12) — separated by x=5 dark gap!
    for y in range(7, 13):
        c.set(2, y, cr[6] if y <= 8 else cr[5])
        c.set(3, y, cr[4])
        c.set(4, y, cr[2])
    c.hline(2, 3, 6, P["yellow"][5])
    c.set(3, 5, dw_wick)
    # Left flame (y=2..4, x=2..4)
    c.set(3, 2, or3)
    c.set(2, 3, or4)
    c.set(3, 3, gold_hi)
    c.set(4, 3, rd3)
    c.set(3, 4, cr[6])

    # 3) Right foreground pillar candle (x=11..13, y=6..12) — separated by x=10 dark gap!
    for y in range(7, 13):
        c.set(11, y, cr[5])
        c.set(12, y, cr[4])
        c.set(13, y, cr[2])
    c.hline(11, 12, 6, P["yellow"][5])
    c.set(12, 5, dw_wick)
    # Right flame (y=2..4, x=11..13)
    c.set(12, 2, or3)
    c.set(11, 3, or4)
    c.set(12, 3, gold_hi)
    c.set(13, 3, rd3)
    c.set(12, 4, cr[6])

    # Subtle wax drip spilling over front iron rim at x=3 & x=8
    c.set(3, 13, cr[5])
    c.set(3, 14, cr[3])
    c.set(8, 13, cr[4])

    c.save("pi-candelabra")


# ---------------------------------------------------------------------------
# 10. pi-cannon (32x32) — Heavy cast-iron naval cannon on wheeled oak carriage aimed south + shot stack
# ---------------------------------------------------------------------------
def draw_pi_cannon() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    kr = P["kuro"]
    ir = P["steel"]
    dw = P["darkwood"]
    wd = P["cha"]
    rp2, rp3, rp4, rp5 = (
        P["yellow"][2],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )
    br3, br4 = P["orange"][3], P["orange"][4]
    gold_hi = P["rooftile"][6]

    # Grounded contact shadow beneath 4 truck wheels, carriage, muzzle overhang & cannonball pyramid
    c.hline(3, 25, 27, sh)
    c.hline(5, 23, 28, sh)
    c.hline(10, 18, 29, sh)
    c.hline(2, 6, 17, sh)
    c.hline(22, 26, 17, sh)
    c.hline(24, 31, 29, sh)
    c.hline(25, 30, 30, sh)

    # --- BREECHING HAWSER ROPE LOOPING FROM NORTH CASCABEL TO LEFT DECK RING (x=2..12, y=4..14) ---
    for x, y, col in [
        (11, 4, rp4), (10, 5, rp5), (9, 5, rp3),
        (8, 6, rp4), (7, 7, rp3), (6, 8, rp4),
        (4, 11, rp4), (3, 12, rp5), (2, 13, rp3), (3, 13, rp2), (2, 14, sh),
    ]:
        c.set(x, y, col)

    # --- REAR OAK TRUCK WHEELS (x=3..5 and x=23..25, y=10..16) ---
    for wx0, is_left in [(3, True), (23, False)]:
        c.hline(wx0, wx0 + 2, 10, ir[4] if is_left else ir[3])
        for y in range(11, 16):
            c.set(wx0, y, wd[4] if is_left else wd[3])
            c.set(wx0 + 1, y, wd[3] if is_left else wd[2])
            c.set(wx0 + 2, y, wd[1])
        c.hline(wx0, wx0 + 2, 16, ir[1])
        hub_x = wx0 - 1 if is_left else wx0 + 3
        c.set(hub_x, 13, wd[5] if is_left else wd[3])
        c.set(hub_x, 14, dw[1])

    # --- STEPPED HEAVY OAK NAVAL GUN CARRIAGE (x=6..22, y=8..26) ---
    # Rear wooden bed & elevation quoin wedge beneath breech (x=9..19, y=8..14)
    c.fill(9, 8, 19, 14, wd[2])
    c.hline(9, 19, 8, wd[4])
    c.hline(10, 18, 13, br3)

    # Cohesive heavy oak cheek walls (left x=6..9, right x=19..22):
    # Clean 2-step 3/4 top geometry (rear step y=8..13, iron trunnion saddle y=13..15, front cheek top y=15..21, front face y=22..26)
    for cx0, is_left in [(6, True), (19, False)]:
        cx1 = cx0 + 3
        # Rear cheek top plane (y=8..12)
        c.hline(cx0, cx1, 8, dw[2])
        c.fill(cx0, 9, cx1, 11, wd[5] if is_left else wd[4])
        c.hline(cx0, cx1, 12, wd[6] if is_left else wd[5])
        # Iron trunnion cap strap clamping the barrel trunnions (y=13..14)
        c.hline(cx0, cx1, 13, ir[4] if is_left else ir[3])
        c.hline(cx0, cx1, 14, ir[1])
        # Front cheek 3/4 top plane (y=15..20) + crisp bright front edge (y=21)
        c.fill(cx0, 15, cx1, 20, wd[5] if is_left else wd[4])
        c.vline(cx0, 9, 21, wd[6] if is_left else wd[4])
        c.vline(cx1, 9, 21, wd[3] if is_left else dw[2])
        c.hline(cx0, cx1, 21, wd[7] if is_left else wd[5])
        # Vertical front face of carriage cheeks (y=22..26)
        c.hline(cx0, cx1, 22, dw[1])
        for y in range(23, 27):
            c.set(cx0, y, wd[4] if is_left else wd[3])
            c.set(cx0 + 1, y, wd[3] if is_left else wd[2])
            c.set(cx0 + 2, y, wd[2])
            c.set(cx1, y, dw[1] if is_left else dw[0])
        # Brass & iron bolt heads
        c.set(cx0 + 1, 17, ir[5] if is_left else ir[4])
        c.set(cx0 + 1, 24, gold_hi if is_left else br4)

    # Heavy recessed wooden front breast transom & axle beam under barrel (x=10..18, y=20..25)
    c.fill(10, 20, 18, 25, dw[1])
    c.hline(10, 18, 24, wd[2])
    c.hline(9, 19, 25, dw[0])

    # --- FRONT FOREGROUND OAK TRUCK WHEELS (x=3..5 and x=23..25, y=18..26) ---
    for wx0, is_left in [(3, True), (23, False)]:
        c.hline(wx0, wx0 + 2, 18, ir[5] if is_left else ir[4])
        c.hline(wx0, wx0 + 2, 19, ir[3] if is_left else ir[2])
        for y in range(20, 26):
            c.set(wx0, y, wd[5] if is_left else wd[4])
            c.set(wx0 + 1, y, wd[4] if is_left else wd[3])
            c.set(wx0 + 2, y, wd[2] if is_left else dw[1])
        c.hline(wx0, wx0 + 2, 26, ir[1])
        hub_x = wx0 - 1 if is_left else wx0 + 3
        c.set(hub_x, 21, ir[5] if is_left else ir[4])
        c.set(hub_x, 22, wd[6] if is_left else wd[4])
        c.set(hub_x, 23, dw[1])

    # --- MASSIVE CAST-IRON CANNON BARREL AIMED SOUTH (x=9..19, y=2..28) ---
    # 1) North Cascabel knob & neck (x=12..16, y=2..5)
    for x, y, col in [
        (13, 2, ir[5]), (14, 2, ir[6]), (15, 2, ir[3]),
        (12, 3, ir[5]), (13, 3, ir[6]), (14, 3, ir[4]), (15, 3, ir[3]), (16, 3, ir[1]),
        (13, 4, ir[3]), (14, 4, ir[2]), (15, 4, ir[1]),
    ]:
        c.set(x, y, col)
    c.set(12, 4, rp5)
    c.set(13, 5, rp5)
    c.set(14, 5, rp4)
    c.set(15, 5, rp3)
    c.set(16, 4, rp2)

    # 2) Iron Trunnions projecting sideways into the carriage cheeks (y=13..14)
    c.set(8, 13, ir[5])
    c.set(9, 13, ir[5])
    c.set(8, 14, ir[2])
    c.set(9, 14, ir[3])
    c.set(19, 13, ir[3])
    c.set(20, 13, ir[2])
    c.set(19, 14, ir[1])
    c.set(20, 14, kr[1])

    # 3) Foreshortened Tapered Cylindrical Iron Barrel (y=5..21)
    for y in range(5, 22):
        wide = y in (6, 11, 17) or y >= 20
        x0 = 9 if wide else 10
        x1 = 19 if wide else 18
        if y == 5:
            x0, x1 = 11, 17
        for x in range(x0, x1 + 1):
            rel = x - x0
            if rel == 0:
                col = ir[3] if not wide else ir[4]
            elif rel == 1:
                col = ir[6] if wide or y % 2 == 0 else ir[5]
            elif rel == 2:
                col = ir[5] if wide else ir[4]
            elif rel <= (x1 - x0) // 2 + 1:
                col = ir[4] if wide else ir[3]
            elif rel < x1 - x0 - 1:
                col = ir[2]
            elif rel == x1 - x0 - 1:
                col = ir[1]
            else:
                col = kr[1]
            c.set(x, y, col)

    # Vent / touch-hole on top of breech (x=14, y=7..8)
    c.set(14, 7, kr[0])
    c.set(14, 8, ir[5])

    # 4) Flared South-Facing Muzzle Swell & Deep Dark Bore Hole (x=9..19, y=21..28)
    muzzle_pixels = [
        (10, 21, ir[4]), (11, 21, ir[6]), (12, 21, ir[6]), (13, 21, ir[5]),
        (14, 21, ir[4]), (15, 21, ir[4]), (16, 21, ir[3]), (17, 21, ir[2]), (18, 21, ir[1]),
        (9, 22, ir[4]), (10, 22, ir[5]), (11, 22, ir[6]), (12, 22, ir[5]), (13, 22, ir[5]),
        (14, 22, ir[4]), (15, 22, ir[4]), (16, 22, ir[3]), (17, 22, ir[3]), (18, 22, ir[2]), (19, 22, ir[1]),
        (9, 23, ir[4]), (10, 23, ir[5]), (11, 23, ir[5]), (12, 23, ir[2]), (13, 23, ir[1]),
        (14, 23, ir[1]), (15, 23, ir[1]), (16, 23, ir[2]), (17, 23, ir[4]), (18, 23, ir[3]), (19, 23, ir[1]),
        (9, 24, ir[3]), (10, 24, ir[5]), (11, 24, ir[2]), (12, 24, kr[0]), (13, 24, kr[0]),
        (14, 24, kr[0]), (15, 24, kr[0]), (16, 24, kr[0]), (17, 24, ir[2]), (18, 24, ir[3]), (19, 24, kr[1]),
        (9, 25, ir[3]), (10, 25, ir[4]), (11, 25, ir[1]), (12, 25, kr[0]), (13, 25, kr[0]),
        (14, 25, kr[0]), (15, 25, kr[0]), (16, 25, kr[0]), (17, 25, ir[1]), (18, 25, ir[3]), (19, 25, kr[1]),
        (9, 26, ir[2]), (10, 26, ir[4]), (11, 26, ir[3]), (12, 26, ir[1]), (13, 26, kr[0]),
        (14, 26, kr[0]), (15, 26, kr[0]), (16, 26, ir[1]), (17, 26, ir[3]), (18, 26, ir[2]), (19, 26, kr[0]),
        (10, 27, ir[2]), (11, 27, ir[4]), (12, 27, ir[4]), (13, 27, ir[3]),
        (14, 27, ir[3]), (15, 27, ir[3]), (16, 27, ir[3]), (17, 27, ir[2]), (18, 27, ir[1]),
        (11, 28, ir[1]), (12, 28, ir[2]), (13, 28, ir[2]), (14, 28, ir[2]),
        (15, 28, ir[1]), (16, 28, ir[1]), (17, 28, kr[0]),
    ]
    for x, y, col in muzzle_pixels:
        c.set(x, y, col)

    # --- CRISP PYRAMID OF 3 DARK CAST-IRON CANNONBALLS BESIDE RIGHT WHEEL (x=24..31, y=22..29) ---
    def draw_shot(cx: int, cy: int) -> None:
        # 4x4 dark cast-iron sphere with dark separation rim & single upper-left specular glint
        for dx, dy, col in [
            (1, 0, ir[3]), (2, 0, ir[2]),
            (0, 1, ir[3]), (1, 1, ir[6]), (2, 1, ir[3]), (3, 1, ir[1]),
            (0, 2, ir[2]), (1, 2, ir[3]), (2, 2, ir[1]), (3, 2, kr[0]),
            (1, 3, ir[1]), (2, 3, kr[0]),
        ]:
            c.set(cx + dx, cy + dy, col)

    draw_shot(24, 25)  # bottom-left ball
    draw_shot(27, 25)  # bottom-right ball
    draw_shot(25, 22)  # apex stacked iron ball resting cleanly atop the two base balls!

    c.save("pi-cannon")


def main() -> None:
    draw_pi_bollard()
    draw_pi_bones()
    draw_pi_bookshelf_ship()
    draw_pi_broken_rowboat()
    draw_pi_bunk_ship()
    draw_pi_bush()
    draw_pi_bush_hibiscus()
    draw_pi_campfire()
    draw_pi_candelabra()
    draw_pi_cannon()
    print(f"Generated 10 bespoke sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
