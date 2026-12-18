#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b07 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, 0 pure black, binary alpha).
Craft rule: Zero shared box34/framed_rect templates; every item has bespoke 3/4 geometry & silhouette.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b07_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    """Thin pixel-buffer wrapper with bounds-safe per-pixel & span primitives only."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vspan(x_self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            x_self.p(x, y, c)

    def slab(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. mc-in-opus-mart-cold-case (32x32) — 대형 냉장 쇼케이스
# ---------------------------------------------------------------------------
def draw_mart_cold_case(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, steel, white, glass = R["kuro"], R["steel"], R["white"], R["glass"]
    green, blue, orange, red, pink = R["green"], R["blue"], R["orange"], R["red"], R["pink"]

    # Grounded contact shadow (bottom + right offset)
    c.hspan(3, 30, 30, kuro[0])
    c.hspan(4, 29, 31, kuro[0])
    c.vspan(30, 8, 30, kuro[0])

    # Top condenser housing & parallel 6px 3/4 roof plane (x=2..29, y=1..6)
    c.hspan(2, 29, 1, steel[1])
    c.slab(3, 2, 28, 5, steel[5])
    c.hspan(3, 28, 2, white[5])
    c.vspan(2, 1, 6, steel[1])
    c.vspan(29, 1, 6, steel[0])
    # Raised twin condenser fan modules on the 3/4 roof plane
    for gx in (6, 18):
        c.slab(gx, 2, gx + 6, 4, steel[2])
        c.hspan(gx + 1, gx + 5, 2, steel[4])
        c.p(gx + 2, 3, kuro[0])
        c.p(gx + 3, 3, steel[5])
        c.p(gx + 4, 3, kuro[0])
    # Copper/brass refrigerant line linking fans
    c.hspan(13, 17, 3, orange[3])
    c.p(15, 2, orange[4])

    # Slightly overhanging Fresh Mart green canopy header (x=1..29, y=6..9)
    c.hspan(2, 28, 6, green[5])      # bright front-top edge of canopy
    c.hspan(2, 28, 7, green[3])
    c.hspan(2, 28, 8, green[2])
    c.hspan(2, 28, 9, green[0])      # under-eave shadow
    c.vspan(1, 6, 9, green[0])
    c.vspan(29, 6, 9, green[0])
    # Crisp white mart label strip + digital temperature LED
    c.hspan(4, 13, 7, white[6])
    c.p(6, 7, green[3])
    c.p(9, 7, green[3])
    c.p(11, 7, green[3])
    c.slab(23, 7, 26, 8, kuro[0])
    c.p(24, 7, R["teal"][5])
    c.p(25, 7, R["teal"][4])

    # Main twin glass-door refrigerated body (x=2..29, y=10..26, strict vertical outer edges)
    c.vspan(2, 10, 26, steel[1])
    c.vspan(3, 10, 26, white[4])
    c.vspan(28, 10, 26, steel[3])
    c.vspan(29, 10, 26, steel[0])

    # Two aluminum door frames: left (x=4..15), right (x=16..27)
    for dx0, dx1 in ((4, 15), (16, 27)):
        c.hspan(dx0, dx1, 10, steel[5])
        c.hspan(dx0, dx1, 26, steel[3])
        c.vspan(dx0, 10, 26, steel[5])
        c.vspan(dx1, 10, 26, steel[2])
        # Cool lit interior backdrop
        c.slab(dx0 + 1, 11, dx1 - 1, 25, glass[5])
        c.hspan(dx0 + 1, dx1 - 1, 11, white[6])  # top LED tube glow

    # Center mullion seal
    c.vspan(15, 10, 26, steel[2])
    c.vspan(16, 10, 26, steel[4])

    # Shelf 1 (y=15): Milk & juice gable-top cartons (y=12..14)
    c.hspan(5, 14, 15, white[5])
    c.hspan(17, 26, 15, white[5])
    for mx, top_c, body_c in ((5, blue[4], white[6]), (8, blue[3], white[5]), (11, pink[4], pink[5])):
        c.slab(mx, 12, mx + 1, 14, body_c)
        c.hspan(mx, mx + 1, 12, top_c)
        c.p(mx + 1, 13, top_c)
    for mx, top_c, body_c in ((18, orange[4], orange[5]), (21, green[4], white[6]), (24, blue[4], white[5])):
        c.slab(mx, 12, mx + 1, 14, body_c)
        c.hspan(mx, mx + 1, 12, top_c)

    # Shelf 2 (y=20): Bottled drinks & cans (y=17..19) + promo price tag
    c.hspan(5, 14, 20, white[4])
    c.hspan(17, 26, 20, white[4])
    c.p(9, 20, orange[5])
    c.p(21, 20, orange[5])
    drinks_l = [(5, red[3], red[5]), (7, red[2], white[6]), (9, orange[3], orange[5]), (11, blue[3], blue[5]), (13, green[3], green[5])]
    for bx, c1, c2 in drinks_l:
        c.vspan(bx, 17, 19, c1)
        c.p(bx, 17, c2)
    drinks_r = [(18, green[2], green[4]), (20, green[3], white[6]), (22, R["cha"][4], orange[5]), (24, blue[2], glass[6])]
    for bx, c1, c2 in drinks_r:
        c.vspan(bx, 17, 19, c1)
        c.p(bx, 17, white[6])
        c.p(bx + 1, 18, c2)
        c.p(bx + 1, 19, c1)

    # Shelf 3 (y=25): Fresh greens, salad bowls & yogurt packs (y=22..24)
    c.hspan(5, 14, 25, steel[4])
    c.hspan(17, 26, 25, steel[4])
    c.slab(5, 22, 8, 24, green[4])
    c.p(6, 22, green[5])
    c.p(7, 23, green[2])
    c.slab(10, 22, 13, 24, green[3])
    c.p(11, 22, orange[4])
    c.p(12, 23, green[5])
    c.slab(18, 23, 20, 24, white[6])
    c.hspan(18, 20, 22, blue[4])
    c.slab(22, 22, 25, 24, orange[5])
    c.p(23, 23, red[3])

    # Diagonal glass door specular reflections + chrome handles
    for gx, gy in ((6, 13), (7, 12), (6, 18), (7, 17), (8, 16), (19, 13), (20, 12), (19, 19), (20, 18)):
        c.p(gx, gy, white[6])
    c.vspan(14, 15, 20, white[6])
    c.vspan(17, 15, 20, white[6])
    c.p(14, 21, steel[2])
    c.p(17, 21, steel[2])

    # Lower kickplate & compressor grille (y=27..30)
    c.hspan(2, 29, 27, steel[3])
    c.slab(2, 28, 29, 29, kuro[2])
    c.vspan(2, 27, 29, kuro[0])
    c.vspan(29, 27, 29, kuro[0])
    for vx in range(5, 27, 3):
        c.hspan(vx, vx + 1, 28, kuro[0])
    c.hspan(3, 5, 30, kuro[1])
    c.hspan(26, 28, 30, kuro[1])
    return c


# ---------------------------------------------------------------------------
# 2. mc-in-opus-mart-meat-case (32x32) — 정육 냉장 쇼케이스
# ---------------------------------------------------------------------------
def draw_mart_meat_case(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, steel, ibushi, white = R["kuro"], R["steel"], R["ibushi"], R["white"]
    maple, red, pink, orange, green, glass = (
        R["maple"], R["red"], R["pink"], R["orange"], R["green"], R["glass"]
    )

    # Grounded shadow
    c.hspan(3, 30, 30, kuro[0])
    c.hspan(4, 29, 31, kuro[0])
    c.vspan(30, 7, 30, kuro[0])

    # Parallel 6px 3/4 canopy roof plane (x=2..29, y=4..9) — strict vertical sides x=2 and x=29 (no trapezoid!)
    c.hspan(2, 29, 4, maple[0])
    c.slab(3, 5, 28, 7, maple[3])
    c.hspan(3, 28, 5, red[4])
    # Stainless rear cooling vent strip on roof top
    c.hspan(4, 27, 6, steel[4])
    c.vspan(2, 4, 29, maple[0])
    c.vspan(29, 4, 29, kuro[0])
    c.hspan(3, 28, 8, red[5])       # bright crimson front canopy edge
    c.hspan(3, 28, 9, maple[1])     # under-canopy shadow

    # Raised rooftop red Butcher Signboard mounted on top center (x=7..24, y=1..5) — breaks boxy top!
    c.hspan(7, 24, 1, maple[0])
    c.slab(8, 2, 23, 4, maple[3])
    c.hspan(8, 23, 2, red[4])
    c.vspan(7, 1, 5, maple[0])
    c.vspan(24, 1, 5, maple[0])
    c.hspan(8, 23, 5, orange[5])    # gold sign trim
    # Crisp white butcher sign characters ("정 육")
    for lx, ly in ((10, 3), (11, 3), (12, 3), (11, 4), (14, 3), (14, 4), (18, 3), (19, 3), (20, 3), (18, 4), (20, 4)):
        c.p(lx, ly, white[6])

    # Open-front illuminated stainless butcher display bay (x=3..28, y=10..22)
    c.slab(4, 10, 27, 22, steel[2])      # clean cool stainless back wall (no dark checkerboard holes!)
    c.hspan(4, 27, 10, pink[5])          # warm butcher LED tube
    # Side tempered-glass cheek panels inside vertical steel pillars
    c.vspan(3, 10, 22, glass[5])
    c.vspan(28, 10, 22, glass[3])

    # Three crisp stainless shelves holding white meat trays & marbled prime red cuts!
    # Shelf 1 (y=11..13, stainless ledge y=14)
    c.hspan(4, 27, 14, ibushi[6])
    t1 = [(5, 9, maple[3], pink[5]), (11, 15, red[3], white[6]), (17, 21, maple[4], pink[5]), (23, 26, red[3], pink[4])]
    for x0, x1, mc, fat in t1:
        c.hspan(x0, x1, 13, white[6])          # white tray boat
        c.slab(x0 + 1, 11, x1 - 1, 12, mc)     # prime beef/pork cut
        c.p(x0 + 1, 11, red[4])
        c.p(x0 + 2, 12, fat)                   # white fat marbling
        c.p(x1 - 1, 12, orange[5])             # yellow weight sticker
    c.p(10, 13, green[4])
    c.p(16, 13, green[4])
    c.p(22, 13, green[4])

    # Shelf 2 (y=15..17, stainless ledge y=18)
    c.hspan(4, 27, 18, ibushi[6])
    t2 = [(4, 9, red[3], white[6]), (11, 15, maple[3], pink[5]), (17, 21, red[4], pink[5]), (23, 27, maple[3], white[6])]
    for x0, x1, mc, fat in t2:
        c.hspan(x0, x1, 17, white[6])
        c.slab(x0 + 1, 15, x1 - 1, 16, mc)
        c.p(x0 + 1, 15, fat)
        c.p(x0 + 3, 16, fat)
        c.p(x1 - 1, 16, orange[5])
    c.p(10, 17, green[4])
    c.p(16, 17, green[3])
    c.p(22, 17, green[4])

    # Shelf 3 — Deep chilled butcher tray well (y=19..22)
    t3 = [(4, 10, maple[3], pink[5]), (12, 19, red[3], white[6]), (21, 27, maple[4], pink[5])]
    for x0, x1, mc, fat in t3:
        c.hspan(x0, x1, 22, white[6])
        c.p(x0, 21, white[5])
        c.p(x1, 21, white[4])
        c.slab(x0 + 1, 19, x1 - 1, 21, mc)
        c.p(x0 + 2, 19, fat)
        c.p(x0 + 4, 20, fat)
        c.p(x0 + 2, 21, red[4])
        c.p(x1 - 1, 21, orange[5])
    c.vspan(11, 20, 22, green[4])
    c.vspan(20, 20, 22, green[4])

    # Projecting stainless cart bumper bar (x=1..29, y=23..24)
    c.hspan(1, 29, 23, white[6])
    c.hspan(1, 29, 24, steel[4])
    c.p(1, 23, steel[2])
    c.p(29, 23, steel[1])
    c.p(1, 24, steel[1])
    c.p(29, 24, kuro[0])

    # Lower crimson refrigerated tub apron (x=2..29, y=25..29)
    c.slab(3, 25, 28, 28, maple[2])
    c.hspan(3, 28, 25, maple[1])
    c.hspan(3, 28, 26, red[3])
    # Digital temperature readout panel
    c.slab(13, 26, 18, 27, kuro[0])
    c.p(14, 26, R["teal"][5])
    c.p(15, 26, R["teal"][4])
    c.p(17, 26, green[4])
    c.hspan(3, 28, 29, kuro[1])
    c.hspan(4, 7, 30, kuro[2])
    c.hspan(24, 27, 30, kuro[2])
    return c


# ---------------------------------------------------------------------------
# 3. mc-in-opus-museum-statue-pedestal (32x32) — 박물관 흉상 좌대
# ---------------------------------------------------------------------------
def draw_museum_statue_pedestal(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, stone, steel, white, glass, cha, orange = (
        R["kuro"], R["stone"], R["steel"], R["white"], R["glass"], R["cha"], R["orange"]
    )

    # Grounded shadow around flared marble plinth
    c.hspan(5, 28, 30, kuro[0])
    c.hspan(6, 27, 31, kuro[0])
    c.hspan(26, 29, 29, kuro[0])

    # Classical marble pedestal capital — 5px deep parallel 3/4 top slab (y=15..19, x=5..26)
    c.hspan(5, 26, 15, stone[2])
    c.slab(6, 16, 25, 18, white[4])
    c.hspan(6, 25, 16, white[5])
    c.vspan(5, 15, 19, stone[1])
    c.vspan(26, 15, 19, stone[0])
    c.hspan(5, 26, 19, white[6])    # crisp front cornice lip
    c.p(5, 19, stone[2])
    c.p(26, 19, stone[1])
    c.hspan(6, 25, 20, stone[1])    # under-cornice shadow

    # Arched glass vitrine dome seated elliptically ON the marble 3/4 top plane (y=1..17, x=8..23)
    dome_spans = {
        1: (12, 19),
        2: (10, 21),
        3: (9, 22),
        4: (8, 23),
    }
    for y, (x0, x1) in dome_spans.items():
        c.hspan(x0, x1, y, glass[3])
        c.p(x0, y, glass[5])
        c.p(x1, y, glass[1])
    c.hspan(12, 18, 1, glass[5])
    for y in range(5, 16):
        c.hspan(8, 23, y, glass[2])
        c.p(8, y, glass[4])
        c.p(9, y, glass[5])
        c.p(22, y, glass[1])
        c.p(23, y, glass[0])
    # Delicate elliptical dark-bronze dome base ring resting on marble top (y=16..17)
    c.p(8, 16, cha[3])
    c.p(23, 16, cha[2])
    c.hspan(9, 22, 17, cha[4])
    c.hspan(11, 16, 17, orange[4])

    # Noble Greco-Roman marble bust inside dome — 3/4 chiaroscuro planes (no cartoon dot eyes!)
    # Curly laurel/hair crown & cranium (x=13..18, y=4..8)
    c.hspan(14, 17, 4, white[6])
    c.hspan(13, 18, 5, white[5])
    c.p(13, 5, white[6])
    c.p(17, 5, stone[4])
    c.p(18, 5, stone[3])
    # Sculpted brow, nose bridge & shaded right cheek (y=6..8)
    c.hspan(13, 18, 6, white[5])
    c.p(14, 6, white[6])            # lit forehead/temple
    c.p(16, 6, stone[4])            # subtle classical eye-socket plane shadow
    c.p(18, 6, stone[2])
    c.hspan(13, 17, 7, white[5])
    c.p(15, 7, white[6])            # sculpted nose ridge
    c.p(17, 7, stone[3])
    c.hspan(14, 17, 8, white[4])
    c.p(14, 8, white[5])            # jaw highlight
    c.p(17, 8, stone[2])            # chin/beard shadow
    # Neck & clavicle hollow (y=9..10)
    c.hspan(14, 17, 9, stone[4])
    c.p(14, 9, white[5])

    # Draped classical toga shoulders & chest (x=10..21, y=10..13)
    c.hspan(11, 20, 10, white[5])
    c.hspan(10, 21, 11, white[6])
    c.hspan(10, 21, 12, white[4])
    c.hspan(12, 19, 13, stone[4])
    c.p(20, 10, stone[4])
    c.p(21, 11, stone[3])
    c.p(21, 12, stone[2])
    # Sculpted toga diagonal drapery folds
    c.p(13, 11, stone[4])
    c.p(14, 12, stone[3])
    c.p(15, 11, white[6])
    c.p(16, 12, white[5])
    c.p(18, 11, stone[4])
    # Turned marble bust socle (y=14..16)
    c.hspan(14, 17, 14, stone[3])
    c.hspan(13, 18, 15, white[4])
    c.p(18, 15, stone[3])
    c.hspan(13, 18, 16, stone[4])

    # Curved crystal dome specular highlight arc
    for gx, gy in ((11, 2), (10, 3), (9, 4), (9, 5), (9, 6), (9, 7), (9, 8)):
        c.p(gx, gy, white[6])
    c.p(21, 4, glass[5])

    # Narrower fluted marble column shaft (x=7..24, y=21..26)
    c.slab(7, 21, 24, 26, stone[4])
    c.vspan(7, 21, 26, stone[1])
    c.vspan(24, 21, 26, stone[0])
    # Vertical carved flutes across column
    for fx, ridge, groove in (
        (8, white[5], stone[2]),
        (10, white[4], stone[2]),
        (20, stone[5], stone[2]),
        (22, stone[4], stone[1]),
    ):
        c.vspan(fx, 21, 26, ridge)
        c.vspan(fx + 1, 21, 26, groove)

    # Gleaming gold museum plaque centered on column (x=12..19, y=22..25)
    c.slab(12, 22, 19, 25, cha[2])
    c.slab(13, 23, 18, 24, orange[5])
    c.p(13, 23, white[6])
    c.p(15, 23, cha[4])
    c.p(17, 23, cha[4])
    c.p(14, 24, cha[4])
    c.p(16, 24, cha[4])
    c.p(18, 24, orange[4])

    # Stepped two-tier marble plinth base (y=27..29, x=4..27)
    c.hspan(6, 25, 27, white[5])
    c.p(5, 27, stone[2])
    c.p(26, 27, stone[1])
    c.hspan(5, 26, 28, stone[4])
    c.hspan(4, 27, 29, stone[2])
    c.hspan(5, 20, 29, stone[3])
    c.p(4, 28, stone[1])
    c.p(27, 28, stone[0])
    return c


# ---------------------------------------------------------------------------
# 4. mc-in-opus-rest-wine-rack (32x32) — 와인 셀러 랙
# ---------------------------------------------------------------------------
def draw_rest_wine_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, darkwood, cha = R["kuro"], R["darkwood"], R["cha"]
    green, midori, maple, red, orange, white, glass = (
        R["green"], R["midori"], R["maple"], R["red"], R["orange"], R["white"], R["glass"]
    )

    # Grounded contact shadow under open legs
    c.hspan(3, 29, 30, kuro[0])
    c.hspan(4, 28, 31, kuro[0])

    # Walnut credenza 5px parallel 3/4 top counter plane (y=6..10, x=2..28) + cornice shadow (y=11)
    c.hspan(2, 28, 6, darkwood[1])
    c.slab(3, 7, 27, 9, cha[4])
    c.hspan(3, 27, 7, cha[5])
    for gx, gy in ((6, 8), (7, 8), (14, 7), (15, 7), (18, 9), (19, 9), (24, 8)):
        c.p(gx, gy, cha[3])
    c.vspan(2, 6, 10, darkwood[1])
    c.vspan(28, 6, 10, darkwood[0])
    c.hspan(2, 28, 10, cha[6])      # bright front wood edge
    c.p(2, 10, darkwood[1])
    c.p(28, 10, darkwood[0])
    c.hspan(3, 27, 11, darkwood[1])

    # Standing vintage wine bottles & ruby crystal decanter on the walnut top!
    # Bottle 1 (x=6..8, y=1..8): Emerald green bottle with crimson capsule
    c.p(7, 1, red[4])
    c.p(7, 2, red[3])
    c.p(7, 3, green[3])
    c.hspan(6, 8, 4, green[3])
    c.slab(6, 5, 8, 8, green[2])
    c.vspan(6, 4, 8, green[4])
    c.slab(6, 6, 7, 7, white[5])
    c.p(9, 8, cha[2])

    # Bottle 2 (x=10..12, y=2..8): Dark Bordeaux bottle with gold capsule
    c.p(11, 2, orange[5])
    c.p(11, 3, orange[4])
    c.p(11, 4, maple[2])
    c.slab(10, 5, 12, 8, darkwood[0])
    c.vspan(10, 5, 8, maple[3])
    c.hspan(10, 11, 7, cha[7])
    c.p(13, 8, cha[2])

    # Ruby wine decanter + stemmed glass on right (x=19..26, y=3..8)
    c.p(21, 3, glass[6])
    c.p(21, 4, glass[5])
    c.hspan(20, 22, 5, glass[5])
    c.hspan(19, 23, 6, maple[4])
    c.hspan(19, 23, 7, maple[3])
    c.p(20, 6, red[5])
    c.hspan(20, 22, 8, maple[1])
    c.hspan(24, 26, 5, glass[6])
    c.p(25, 6, red[4])
    c.p(25, 7, glass[5])
    c.hspan(24, 26, 8, glass[5])

    # Wine cellar cabinet body (x=3..27, y=12..27)
    c.slab(4, 12, 26, 26, darkwood[0])
    c.vspan(3, 11, 27, darkwood[1])
    c.vspan(4, 12, 26, cha[4])
    c.vspan(26, 12, 26, cha[3])
    c.vspan(27, 11, 27, darkwood[0])

    # 3 rows x 5 columns of wooden lattice cubbies
    for vx in (9, 13, 17, 21):
        c.vspan(vx, 12, 26, cha[3])
    for hy in (16, 21, 26):
        c.hspan(4, 26, hy, cha[4])
        for vx in (9, 13, 17, 21):
            c.p(vx, hy, cha[5])

    # Round bottle punts/necks inside dark 3x3 cubbies (corners kept darkwood[0] so each bottle reads circular!)
    bottle_grid = [
        [(6, "green"), (10, "red"), (14, "green"), (18, "gold"), (22, "red")],
        [(6, "red"), (10, "green"), (14, "red"), (18, "green"), (22, "olive")],
        [(6, "green"), (10, "gold"), (14, "green"), (18, "red"), (22, "green")],
    ]
    row_ys = [13, 18, 23]
    for r_idx, row in enumerate(bottle_grid):
        y0 = row_ys[r_idx]
        for x0, kind in row:
            if kind == "green":
                # Plus-shaped circular bottle silhouette inside 3x3 cubby
                c.p(x0 + 1, y0, green[4])
                c.p(x0, y0 + 1, green[5])
                c.p(x0 + 1, y0 + 1, green[1])  # dark concave punt dimple
                c.p(x0 + 2, y0 + 1, green[2])
                c.p(x0 + 1, y0 + 2, green[2])
                c.p(x0, y0, green[3])
            elif kind == "red":
                c.p(x0 + 1, y0, red[4])
                c.p(x0, y0 + 1, red[5])
                c.p(x0 + 1, y0 + 1, maple[1])  # punt dimple / crimson capsule
                c.p(x0 + 2, y0 + 1, maple[3])
                c.p(x0 + 1, y0 + 2, maple[2])
                c.p(x0, y0, maple[3])
            elif kind == "gold":
                c.p(x0 + 1, y0, midori[4])
                c.p(x0, y0 + 1, midori[5])
                c.p(x0 + 1, y0 + 1, orange[5])  # bright gold foil cork center!
                c.p(x0 + 2, y0 + 1, midori[3])
                c.p(x0 + 1, y0 + 2, midori[2])
                c.p(x0, y0, midori[3])
            else:
                c.p(x0 + 1, y0, midori[3])
                c.p(x0, y0 + 1, midori[4])
                c.p(x0 + 1, y0 + 1, cha[6])     # natural cork center
                c.p(x0 + 2, y0 + 1, midori[2])
                c.p(x0 + 1, y0 + 2, midori[1])

    # Carved lower apron & three short tapered legs (y=27..30)
    c.hspan(3, 27, 27, cha[3])
    c.hspan(3, 27, 28, darkwood[2])
    for lx in (3, 14, 25):
        c.slab(lx, 29, lx + 2, 30, darkwood[2])
        c.p(lx + 1, 29, cha[4])
    return c


# ---------------------------------------------------------------------------
# 5. mc-in-opus-subway-psd-door (32x32) — 스크린도어
# ---------------------------------------------------------------------------
def draw_subway_psd_door(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, ink, steel, ibushi, white, glass = R["kuro"], R["ink"], R["steel"], R["ibushi"], R["white"], R["glass"]
    orange, green, blue, red = R["orange"], R["green"], R["blue"], R["red"]

    # Grounded platform drop shadow
    c.hspan(1, 30, 31, kuro[0])

    # Structural top housing — 5px deep parallel 3/4 brushed steel top plane (y=1..5, x=1..30)
    c.hspan(1, 30, 1, steel[1])
    c.slab(2, 2, 29, 4, ibushi[6])
    c.hspan(2, 29, 2, white[5])
    c.hspan(4, 27, 3, steel[3])      # recessed top service channel
    c.p(10, 4, steel[3])
    c.p(21, 4, steel[3])
    c.vspan(1, 1, 5, steel[1])
    c.vspan(30, 1, 5, steel[0])
    c.hspan(1, 30, 5, white[6])
    c.p(1, 5, steel[2])
    c.p(30, 5, steel[1])

    # LED destination & next-train header fascia (y=6..10, x=1..30)
    c.slab(1, 6, 30, 10, steel[2])
    c.vspan(1, 6, 10, steel[1])
    c.vspan(30, 6, 10, kuro[0])
    c.slab(4, 7, 27, 9, ink[0])
    c.slab(5, 7, 6, 8, blue[4])
    c.p(5, 7, blue[5])
    for lx in (8, 9, 11, 12, 13, 19, 20, 22, 24, 25):
        c.p(lx, 8, orange[5] if lx < 16 else green[4])
    c.slab(15, 7, 16, 8, red[4])
    c.p(15, 7, orange[5])
    c.hspan(1, 30, 10, steel[1])

    # Left & right heavy stainless structural pillars (x=1..4 and x=27..30, y=11..27)
    c.vspan(1, 11, 27, steel[1])
    c.vspan(2, 11, 27, white[5])
    c.vspan(3, 11, 27, ibushi[6])
    c.vspan(4, 11, 27, steel[3])

    c.vspan(27, 11, 27, steel[3])
    c.vspan(28, 11, 27, ibushi[5])
    c.vspan(29, 11, 27, steel[4])
    c.vspan(30, 11, 27, kuro[0])

    # Emergency manual door release switch on left pillar
    c.slab(2, 17, 3, 19, kuro[1])
    c.p(2, 18, red[4])

    # Bi-parting sliding glass doors: left leaf (x=5..14), right leaf (x=17..26), y=11..27
    for dx0, dx1 in ((5, 14), (17, 26)):
        c.hspan(dx0, dx1, 11, ibushi[5])
        c.hspan(dx0, dx1, 27, steel[3])
        c.vspan(dx0, 11, 27, ibushi[5])
        c.vspan(dx1, 11, 27, white[5] if dx1 == 14 else ibushi[6])
        c.slab(dx0 + 1, 12, dx1 - 1, 26, glass[1])
        c.hspan(dx0 + 1, dx1 - 1, 23, ink[2])
        c.hspan(dx0 + 1, dx1 - 1, 25, glass[0])

    # Center rubber meeting-edge seal (x=15..16, y=11..27)
    c.vspan(15, 11, 27, kuro[0])
    c.vspan(16, 11, 27, kuro[1])

    # Diagonal safety-glass specular reflections
    for gx, gy in ((7, 15), (8, 14), (9, 13), (8, 22), (9, 21), (19, 15), (20, 14), (21, 13), (20, 22), (21, 21)):
        c.p(gx, gy, glass[5])
    c.p(8, 13, glass[6])
    c.p(20, 13, glass[6])

    # Yellow warning waist band & opening-direction caution stickers (y=18..19)
    for dx0, dx1, arrow_x in ((6, 13, 11), (18, 25, 20)):
        c.hspan(dx0, dx1, 18, orange[5])
        c.hspan(dx0, dx1, 19, orange[4])
        c.p(arrow_x, 18, kuro[0])
        c.p(arrow_x, 19, kuro[0])
        c.p(dx0 + 2, 18, red[3])

    # Bottom stainless door guide sill (y=28) + yellow tactile safety platform edge (y=29..30)
    c.hspan(1, 30, 28, steel[4])
    c.p(15, 28, kuro[1])
    c.p(16, 28, kuro[1])
    c.hspan(1, 30, 29, orange[5])
    c.hspan(1, 30, 30, orange[4])
    for tx in range(2, 30, 2):
        c.p(tx, 29, R["cha"][7])
        c.p(tx, 30, orange[3])
    c.p(1, 29, orange[3])
    c.p(30, 29, orange[2])
    c.p(30, 30, orange[1])
    return c


# ---------------------------------------------------------------------------
# 6. mc-in-opus-subway-ticket-machine (32x32) — 승차권 발매기 (파란 몸체 두 대)
# ---------------------------------------------------------------------------
def draw_subway_ticket_machine(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, steel, white, glass = R["kuro"], R["steel"], R["white"], R["glass"]
    blue, navy, orange, green = R["blue"], R["navy"], R["orange"], R["green"]

    # Grounded shadows under each of the twin kiosks (with recessed center gap at x=15..16!)
    c.hspan(2, 15, 30, kuro[0])
    c.hspan(3, 14, 31, kuro[0])
    c.hspan(17, 31, 30, kuro[0])
    c.hspan(18, 30, 31, kuro[0])
    c.vspan(15, 6, 30, kuro[0])
    c.vspan(16, 8, 30, kuro[1])
    c.vspan(31, 8, 30, kuro[0])

    # Twin blue ticket machines (Machine 1: x=1..14, Machine 2: x=17..30, strict vertical sides!)
    for idx, x0 in enumerate((1, 17)):
        x1 = x0 + 13

        # 5px parallel 3/4 top hood (y=2..6, x0..x1)
        c.hspan(x0, x1, 2, navy[0])
        c.slab(x0 + 1, 3, x1 - 1, 5, blue[4])
        c.hspan(x0 + 1, x1 - 1, 3, blue[5])
        c.hspan(x0 + 3, x1 - 3, 4, steel[5])   # top stainless service strip
        c.vspan(x0, 2, 29, navy[0])
        c.vspan(x1, 2, 29, navy[0])
        c.hspan(x0 + 1, x1 - 1, 6, white[5])

        # Illuminated transit header fascia (y=7..8)
        c.slab(x0 + 1, 7, x1 - 1, 8, navy[1])
        c.hspan(x0 + 2, x0 + 8, 7, glass[6])
        c.p(x1 - 2, 7, green[4] if idx == 0 else orange[5])

        # Recessed console bay framed by blue side cheek fins (y=9..18)
        c.slab(x0 + 2, 9, x1 - 2, 17, steel[2])
        c.vspan(x0 + 1, 9, 28, blue[4])
        c.vspan(x1 - 1, 9, 28, blue[2])

        # Sky-blue glowing touch screen (x0+2..x0+8, y=10..15)
        c.slab(x0 + 2, 10, x0 + 8, 15, glass[5])
        c.hspan(x0 + 2, x0 + 8, 10, glass[6])
        c.p(x0 + 3, 11, white[6])
        c.p(x0 + 4, 11, white[6])
        c.slab(x0 + 3, 12, x0 + 4, 13, blue[3])
        c.slab(x0 + 6, 12, x0 + 7, 13, orange[5] if idx == 0 else green[4])
        c.hspan(x0 + 3, x0 + 7, 14, white[6])

        # Payment column: coin slot, yellow card tap pad, bill slot (x0+9..x0+11, y=10..16)
        c.slab(x0 + 9, 10, x0 + 11, 16, steel[4])
        c.p(x0 + 10, 11, kuro[0])
        c.slab(x0 + 9, 13, x0 + 11, 14, orange[5])
        c.p(x0 + 10, 14, orange[3])
        c.hspan(x0 + 9, x0 + 10, 16, kuro[0])

        # Stainless counter ledge & ticket/change dispenser chute (y=18..21)
        c.hspan(x0 + 1, x1 - 1, 18, white[6])
        c.hspan(x0 + 1, x1 - 1, 19, steel[4])
        c.slab(x0 + 3, 20, x0 + 7, 21, kuro[0])
        if idx == 0:
            c.p(x0 + 5, 20, orange[5])         # freshly printed ticket peeking out!
        c.slab(x0 + 9, 20, x0 + 10, 21, kuro[1])

        # Lower blue cabinet skirt (y=22..28)
        c.slab(x0 + 2, 22, x1 - 2, 28, blue[3])
        c.hspan(x0 + 2, x1 - 2, 22, blue[2])
        c.slab(x0 + 3, 24, x1 - 3, 27, blue[2])
        c.p(x1 - 4, 25, steel[6])
        c.hspan(x0 + 1, x1 - 1, 29, kuro[2])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-opus-subway-trash-bins (32x32) — 분리수거함 (초록·파랑·노랑 3종 + 위 안내판)
# ---------------------------------------------------------------------------
def draw_subway_trash_bins(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, steel, ibushi, white = R["kuro"], R["steel"], R["ibushi"], R["white"]
    green, blue, orange, cha = R["green"], R["blue"], R["orange"], R["cha"]

    # Grounded shadows under each of the 3 bins
    for bx0 in (1, 11, 21):
        c.hspan(bx0 + 1, bx0 + 9, 30, kuro[0])
        c.hspan(bx0 + 2, bx0 + 8, 31, kuro[0])

    # Overhead sorting guide signboard (Class B slim sign panel: y=1..6, x=3..28)
    c.hspan(3, 28, 1, steel[3])
    c.hspan(4, 27, 2, white[6])
    c.vspan(3, 1, 6, steel[1])
    c.vspan(28, 1, 6, steel[0])
    c.slab(4, 3, 27, 5, white[5])
    c.hspan(3, 28, 6, steel[2])
    for sx, col_hi, col_lo in ((6, green[4], green[2]), (14, blue[4], blue[2]), (23, orange[5], orange[3])):
        c.slab(sx, 3, sx + 2, 4, col_hi)
        c.p(sx + 2, 4, col_lo)
        c.p(sx + 1, 3, white[6])

    # Twin slim chrome support posts holding the sign above the bins
    for px in (5, 25):
        c.vspan(px, 7, 9, steel[2])
        c.vspan(px + 1, 7, 9, white[5])

    # Three distinct individual recycling bins (width 9px each: x=1..9, x=11..19, x=21..29)
    bins = [
        (1, green[5], green[4], green[2], green[0], "round"),
        (11, blue[5], blue[4], blue[2], blue[0], "slot"),
        (21, orange[5], orange[4], orange[2], cha[1], "round"),
    ]
    for bx0, c_hi, c_mid, c_lo, c_out, hole_kind in bins:
        bx1 = bx0 + 8

        # 5px parallel 3/4 sloped recycling hood lid (y=10..14) + front lip (y=15)
        c.hspan(bx0 + 1, bx1 - 1, 10, c_out)
        c.slab(bx0 + 1, 11, bx1 - 1, 14, c_mid)
        c.hspan(bx0 + 1, bx1 - 1, 11, c_hi)
        c.vspan(bx1 - 1, 12, 14, c_lo)
        c.vspan(bx0, 11, 15, c_out)
        c.vspan(bx1, 11, 15, c_out)

        if hole_kind == "round":
            c.slab(bx0 + 3, 12, bx0 + 5, 13, kuro[0])
            c.hspan(bx0 + 3, bx0 + 5, 14, c_lo)
        else:
            c.hspan(bx0 + 2, bx0 + 6, 13, kuro[0])
            c.hspan(bx0 + 2, bx0 + 6, 12, c_lo)

        c.hspan(bx0 + 1, bx1 - 1, 15, c_hi)
        c.hspan(bx0 + 1, bx1 - 1, 16, kuro[1])

        # Brushed stainless steel bin body + color-coded recycling graphic (y=17..28)
        c.vspan(bx0, 16, 29, steel[1])
        c.vspan(bx1, 16, 29, kuro[0])
        c.vspan(bx0 + 1, 17, 28, white[5])
        c.slab(bx0 + 2, 17, bx1 - 2, 28, ibushi[5])
        c.vspan(bx1 - 1, 17, 28, steel[3])

        c.slab(bx0 + 2, 19, bx1 - 2, 24, c_mid)
        c.hspan(bx0 + 2, bx1 - 2, 19, c_hi)
        c.vspan(bx1 - 2, 19, 24, c_lo)
        c.p(bx0 + 4, 20, white[6])
        c.p(bx0 + 3, 22, white[6])
        c.p(bx0 + 5, 22, white[5])
        c.hspan(bx0 + 3, bx0 + 5, 23, white[5])

        c.hspan(bx0 + 1, bx1 - 1, 29, kuro[2])
        c.p(bx0 + 2, 29, kuro[3])

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-opus-train-gangway (32x32) — 연결 통로 문 (스테인리스 연결문 + 고무 주름막)
# ---------------------------------------------------------------------------
def draw_train_gangway(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, asphalt, steel, ibushi, white, glass = (
        R["kuro"], R["asphalt"], R["steel"], R["ibushi"], R["white"], R["glass"]
    )
    orange, red, green = R["orange"], R["red"], R["green"]

    # Grounded contact shadow
    c.hspan(3, 29, 31, kuro[0])

    # Outer U-shaped corrugated rubber accordion bellows (x=2..29, y=1..29)
    # 6px 3/4 top arch showing 3 distinct wrap-around rubber bellows folds (y=1..2, y=3..4, y=5..6)
    c.hspan(4, 27, 1, kuro[0])
    c.hspan(3, 28, 2, kuro[5])
    c.hspan(22, 28, 2, asphalt[3])
    c.hspan(3, 28, 3, kuro[1])
    c.hspan(2, 29, 4, kuro[5])
    c.hspan(23, 29, 4, asphalt[3])
    c.hspan(2, 29, 5, kuro[1])
    c.hspan(2, 29, 6, asphalt[4])
    c.hspan(5, 18, 6, kuro[5])

    # Clean vertical accordion rubber folds down left (x=2..7) and right (x=24..29) sides
    # Subtle 1px scalloped pleat indent every 4 rows (clean ribs, zero noisy checkerboard!)
    for y in range(6, 30):
        notch = 1 if (y % 4 == 0) else 0
        ridge = asphalt[5] if not notch else asphalt[3]
        mid_r = asphalt[4] if not notch else asphalt[2]
        # Left bellows (lit from upper-left)
        if notch:
            c.p(3, y, kuro[0])
            c.p(4, y, mid_r)
        else:
            c.p(2, y, kuro[0])
            c.p(3, y, ridge)
            c.p(4, y, kuro[1])
        c.p(5, y, ridge)
        c.p(6, y, kuro[1])
        c.p(7, y, mid_r)

        # Right bellows (shaded right side)
        c.p(24, y, kuro[1])
        c.p(25, y, mid_r)
        c.p(26, y, kuro[0])
        c.p(27, y, mid_r)
        if notch:
            c.p(28, y, kuro[0])
        else:
            c.p(28, y, asphalt[2])
            c.p(29, y, kuro[0])

    # Inner stainless steel carriage bulkhead frame (x=8..23, y=6..29)
    c.hspan(8, 23, 6, kuro[0])
    c.slab(8, 7, 23, 9, ibushi[5])
    c.hspan(8, 23, 7, white[5])
    # Car number LED badge in bulkhead header
    c.slab(14, 8, 17, 9, kuro[0])
    c.p(15, 8, orange[5])
    c.p(16, 8, red[4])

    # Left & right brushed steel door jambs (x=8..10 and x=21..23, y=10..29)
    c.vspan(8, 10, 29, steel[2])
    c.vspan(9, 10, 29, white[5])
    c.vspan(10, 10, 29, steel[3])
    c.vspan(21, 10, 29, steel[2])
    c.vspan(22, 10, 29, ibushi[5])
    c.vspan(23, 10, 29, steel[1])

    # Center stainless sliding gangway door (x=11..20, y=10..28)
    c.slab(11, 10, 20, 28, ibushi[6])
    c.hspan(11, 20, 10, steel[2])
    c.vspan(11, 11, 28, white[5])
    c.vspan(20, 11, 28, steel[3])

    # Rounded-corner gangway observation window (x=13..18, y=12..19)
    c.slab(13, 12, 18, 19, kuro[1])
    for cx_c, cy_c in ((13, 12), (18, 12), (13, 19), (18, 19)):
        c.p(cx_c, cy_c, ibushi[5])
    c.slab(14, 13, 17, 18, glass[2])
    c.hspan(15, 16, 13, glass[5])
    c.p(14, 15, white[6])
    c.p(15, 14, white[6])
    c.p(15, 17, glass[4])
    c.p(16, 16, glass[4])

    # Recessed lever handle & green unlocked indicator (x=18..19, y=21..23)
    c.slab(18, 21, 19, 23, steel[2])
    c.hspan(17, 19, 22, white[6])
    c.p(19, 21, green[4])

    # Lower stainless kickplate louvers (y=25..27)
    c.hspan(13, 18, 25, steel[3])
    c.hspan(13, 18, 27, steel[3])

    # Articulated steel diamond-tread gangway threshold plate + yellow caution edge (y=29..30)
    c.hspan(6, 25, 29, orange[5])
    c.hspan(5, 26, 30, steel[4])
    for tx in range(6, 26, 2):
        c.p(tx, 29, orange[3])
        c.p(tx, 30, white[5])
    return c


# ---------------------------------------------------------------------------
# 9. mc-in-opus-train-straps (32x32) — 손잡이 줄 (크롬 봉 + 삼각 손잡이 넷, 머리 위 오버헤드)
# ---------------------------------------------------------------------------
def draw_train_straps(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro, steel, ibushi, white, coolwhite = R["kuro"], R["steel"], R["ibushi"], R["white"], R["coolwhite"]
    blue, orange = R["blue"], R["orange"]

    # Class C overhead suspended handrail assembly (y=1..22; y=23..31 kept transparent over passengers!)
    # Rear parallel luggage-rack / stabilizer rod (y=3..4, x=2..29) for unmistakable 3/4 ceiling depth
    c.hspan(2, 29, 3, steel[4])
    c.hspan(2, 29, 4, steel[2])
    c.p(1, 3, steel[1])
    c.p(30, 4, steel[1])

    # Twin ceiling mount stanchions & 3/4 cross-brackets (x=4..6 and x=25..27)
    for mx in (4, 25):
        c.hspan(mx, mx + 2, 1, steel[3])
        c.hspan(mx, mx + 2, 2, white[5])
        c.p(mx + 2, 2, steel[3])
        c.slab(mx, 3, mx + 2, 5, ibushi[5])
        c.vspan(mx, 3, 5, white[5])
        c.vspan(mx + 2, 3, 5, steel[2])

    # Main foreground horizontal chrome grab bar (x=0..31, y=6..8)
    c.hspan(0, 31, 6, white[6])
    c.hspan(0, 31, 7, ibushi[5])
    c.hspan(0, 31, 8, steel[1])
    for ex in (0, 31):
        c.p(ex, 6, steel[4])
        c.p(ex, 7, steel[3])

    # Four hanging TRUE TRIANGULAR transit grab straps (/_\ shape with diagonal sides & hollow triangle hole!)
    strap_specs = [
        (4, 0, blue[4]),
        (12, 1, orange[5]),
        (19, 0, blue[4]),
        (27, 1, orange[5]),
    ]
    for cx, dy, tag_col in strap_specs:
        # Clamp collar around main chrome pipe
        c.vspan(cx - 1, 6, 8, steel[2])
        c.vspan(cx, 6, 8, kuro[3])
        c.vspan(cx + 1, 6, 8, kuro[1])
        c.p(cx, 6, steel[5])

        # Woven nylon strap + colorful ad sleeve tag (y=9..13+dy)
        c.vspan(cx, 9, 13 + dy, kuro[1])
        c.slab(cx - 1, 10 + dy, cx + 1, 11 + dy, kuro[2])
        c.p(cx + 1, 11 + dy, kuro[0])
        c.p(cx - 1, 10 + dy, tag_col)
        c.p(cx, 10 + dy, white[5])

        # Crisp hollow triangular PVC handle (apex at ay=14+dy flaring diagonally to base ay+6!)
        ay = 14 + dy
        # Row 0 (apex): width 1..2
        c.p(cx, ay, white[6])
        # Row 1: width 3 (cx-1..cx+1)
        c.p(cx - 1, ay + 1, white[6])
        c.p(cx, ay + 1, coolwhite[4])
        c.p(cx + 1, ay + 1, steel[3])
        # Row 2: width 5 (cx-2..cx+2), 1px hollow center at cx
        c.p(cx - 2, ay + 2, steel[3])
        c.p(cx - 1, ay + 2, white[6])
        c.clear(cx, ay + 2)
        c.p(cx + 1, ay + 2, coolwhite[3])
        c.p(cx + 2, ay + 2, steel[2])
        # Row 3: width 5..7 flaring diagonal (cx-2..cx+2 outer bevel + hollow cx-1..cx+1)
        c.p(cx - 2, ay + 3, white[6])
        c.clear(cx - 1, ay + 3)
        c.clear(cx, ay + 3)
        c.clear(cx + 1, ay + 3)
        c.p(cx + 2, ay + 3, coolwhite[3])
        c.p(cx + 3, ay + 3, steel[1])
        c.p(cx - 3, ay + 3, steel[2])
        # Row 4: wide base corners (cx-3..cx+3), 3px hollow triangle base (cx-1..cx+1)
        c.p(cx - 3, ay + 4, white[6])
        c.p(cx - 2, ay + 4, coolwhite[4])
        c.clear(cx - 1, ay + 4)
        c.clear(cx, ay + 4)
        c.clear(cx + 1, ay + 4)
        c.p(cx + 2, ay + 4, coolwhite[2])
        c.p(cx + 3, ay + 4, steel[1])
        # Row 5..6: straight horizontal bottom grip bar + subtle underside shadow
        c.hspan(cx - 3, cx + 3, ay + 5, white[6])
        c.p(cx - 3, ay + 5, coolwhite[4])
        c.p(cx + 3, ay + 5, steel[2])
        c.hspan(cx - 3, cx + 3, ay + 6, steel[2])
        c.p(cx - 3, ay + 6, steel[1])
        c.p(cx + 3, ay + 6, steel[1])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-opus-arcade-cabinet-pair (32x48) — 오락실 아케이드 게임기 쌍 (+ 스툴 2개)
# ---------------------------------------------------------------------------
def draw_arcade_cabinet_pair(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    kuro, ink, steel, white, coolwhite = R["kuro"], R["ink"], R["steel"], R["white"], R["coolwhite"]
    pink, red, blue, navy, teal, orange, green = (
        R["pink"], R["red"], R["blue"], R["navy"], R["teal"], R["orange"], R["green"]
    )

    # Cabinet base shadow (behind stools)
    c.hspan(2, 30, 41, kuro[0])
    c.vspan(30, 8, 41, kuro[0])

    # Twin Japanese Candy-Cab Arcade Machines (Cab 0: x=1..15 Pink Fighter, Cab 1: x=16..30 Blue Shmup)
    cab_themes = [
        (1, 15, pink, red, orange[5]),
        (16, 30, blue, teal, orange[5]),
    ]

    for idx, (x0, x1, accent, sub, glow) in enumerate(cab_themes):
        # Parallel 5px 3/4 ABS cabinet roof plane (y=3..7, strict vertical sides x0..x1!)
        c.hspan(x0, x1, 3, coolwhite[1])
        c.slab(x0 + 1, 4, x1 - 1, 6, white[5])
        c.hspan(x0 + 1, x1 - 1, 4, white[6])
        c.hspan(x0 + 3, x1 - 3, 5, accent[4])
        c.vspan(x0, 3, 40, coolwhite[0])
        c.vspan(x1, 3, 40, steel[1])
        c.hspan(x0 + 1, x1 - 1, 7, white[6])

        # Distinct narrow acrylic topper sign mounted on top-center of roof (x0+4..x1-4, y=1..3)
        c.hspan(x0 + 4, x1 - 4, 1, accent[1])
        c.slab(x0 + 4, 2, x1 - 4, 3, accent[4])
        c.p(x0 + 5, 2, white[6])
        c.p(x1 - 5, 2, glow)

        # Glowing Neon Marquee & Stereo Speaker Hood (y=8..11)
        c.slab(x0 + 1, 8, x1 - 1, 11, kuro[1])
        for sx in (x0 + 1, x1 - 2):
            c.slab(sx, 9, sx + 1, 10, steel[3])
            c.p(sx, 9, kuro[0])
            c.p(sx + 1, 10, kuro[0])
        c.slab(x0 + 3, 8, x1 - 3, 10, accent[4])
        c.hspan(x0 + 4, x1 - 4, 8, white[6])
        c.p(x0 + 5, 9, glow)
        c.p(x0 + 7, 9, white[6])
        c.p(x0 + 9, 9, sub[4])
        c.hspan(x0 + 3, x1 - 3, 11, kuro[0])

        # Recessed CRT monitor bay framed by molded cheek wings with side-art stripe (y=12..22)
        c.vspan(x0 + 1, 12, 22, white[5])
        c.vspan(x0, 12, 22, accent[2])
        c.vspan(x1 - 1, 12, 22, coolwhite[3])
        c.slab(x0 + 2, 12, x1 - 2, 22, kuro[0])
        c.slab(x0 + 3, 13, x1 - 3, 21, ink[1])
        for cx_c, cy_c in ((x0 + 3, 13), (x1 - 3, 13), (x0 + 3, 21), (x1 - 3, 21)):
            c.p(cx_c, cy_c, kuro[1])

        if idx == 0:
            # 2D Fighting Game CRT screen
            c.hspan(x0 + 4, x0 + 6, 14, orange[5])
            c.hspan(x1 - 6, x1 - 4, 14, green[4])
            c.p(x0 + 7, 14, white[6])
            c.hspan(x0 + 3, x1 - 3, 20, R["cha"][4])
            c.vspan(x0 + 5, 17, 19, white[6])
            c.p(x0 + 5, 16, red[4])
            c.p(x0 + 7, 18, teal[5])
            c.vspan(x1 - 5, 17, 19, blue[4])
            c.p(x1 - 5, 16, orange[5])
        else:
            # Vertical Neon Shmup CRT screen
            c.hspan(x0 + 4, x1 - 4, 14, teal[4])
            c.slab(x0 + 6, 15, x0 + 8, 16, pink[4])
            c.p(x0 + 7, 15, orange[5])
            c.vspan(x0 + 6, 17, 19, teal[5])
            c.vspan(x0 + 8, 17, 19, teal[5])
            c.p(x0 + 4, 18, pink[5])
            c.p(x1 - 4, 17, orange[5])
            c.hspan(x0 + 6, x0 + 8, 20, white[6])
            c.p(x0 + 7, 19, red[4])

        c.p(x0 + 4, 15, white[6])
        c.p(x0 + 5, 14, R["glass"][6])

        # Projecting 5px 3/4 Control Panel Deck (y=23..28)
        c.slab(x0 + 1, 23, x1 - 1, 27, white[6])
        c.hspan(x0 + 1, x1 - 1, 23, coolwhite[3])
        c.hspan(x0 + 2, x1 - 2, 24, accent[5])
        # 1P & 2P ball-top joysticks + colorful microswitch buttons
        c.p(x0 + 3, 26, kuro[1])
        c.p(x0 + 3, 25, accent[3])
        c.p(x0 + 5, 25, red[4])
        c.p(x0 + 6, 25, orange[5])
        c.p(x0 + 5, 26, blue[4])
        c.p(x0 + 6, 26, green[4])

        c.p(x0 + 9, 26, kuro[1])
        c.p(x0 + 9, 25, sub[4])
        c.p(x0 + 11, 25, red[4])
        c.p(x0 + 12, 25, orange[5])
        c.p(x0 + 11, 26, green[4])
        c.hspan(x0 + 1, x1 - 1, 28, coolwhite[3])
        c.hspan(x0 + 1, x1 - 1, 29, kuro[2])

        # Darker steel-toned lower cabinet front & coin door (y=30..40) so bright foreground stools POP!
        c.slab(x0 + 1, 30, x1 - 1, 40, steel[4])
        c.vspan(x0 + 1, 30, 40, coolwhite[3])
        c.vspan(x1 - 1, 30, 40, steel[2])
        c.slab(x0 + 5, 31, x0 + 10, 38, kuro[1])
        c.vspan(x0 + 5, 31, 38, kuro[0])
        c.p(x0 + 6, 32, red[4])
        c.p(x0 + 9, 32, red[4])
        c.p(x0 + 7, 34, steel[5])

    # Center seam between twin cabinets
    c.vspan(15, 3, 40, steel[2])
    c.vspan(16, 3, 40, coolwhite[1])

    # Foreground: Two Round Padded Vinyl Arcade Stools (y=34..46)
    stools = [
        (3, 11, red[4], pink[5], red[2], red[0]),
        (20, 28, blue[4], blue[5], blue[2], navy[0]),
    ]
    for sx0, sx1, s_mid, s_hi, s_lo, s_out in stools:
        c.hspan(sx0 + 1, sx1, 46, kuro[0])
        c.hspan(sx0 + 2, sx1 - 1, 47, kuro[0])

        # Dark backdrop under-seat shadow on cabinet & floor so chrome legs pop cleanly
        c.slab(sx0 + 2, 40, sx1 - 2, 44, kuro[1])

        # Back chrome legs (higher & shaded) + Front chrome legs (lower & bright)
        c.vspan(sx0 + 2, 39, 44, steel[3])
        c.vspan(sx1 - 2, 39, 44, steel[2])
        c.vspan(sx0 + 1, 39, 45, white[6])
        c.vspan(sx1 - 1, 39, 45, steel[5])
        c.p(sx0 + 1, 45, kuro[1])
        c.p(sx1 - 1, 45, kuro[1])
        # Chrome footrest hoop
        c.hspan(sx0 + 1, sx1 - 1, 42, white[6])
        c.p(sx1 - 1, 42, steel[4])

        # 5px elliptical 3/4 padded vinyl seat cushion (y=34..38) + chrome seat rim (y=39)
        c.hspan(sx0 + 2, sx1 - 2, 34, s_out)
        c.hspan(sx0 + 1, sx1 - 1, 35, s_hi)
        c.hspan(sx0, sx1, 36, s_mid)
        c.hspan(sx0, sx1, 37, s_mid)
        c.p(sx0, 36, s_out)
        c.p(sx1, 36, s_out)
        c.p(sx0, 37, s_out)
        c.p(sx1, 37, s_out)
        c.hspan(sx0 + 2, sx0 + 5, 36, s_hi)
        c.hspan(sx0 + 1, sx1 - 1, 38, s_lo)
        c.hspan(sx0 + 1, sx1 - 1, 39, white[5])
        c.p(sx0 + 1, 39, steel[3])
        c.p(sx1 - 1, 39, steel[2])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps()

    builders = {
        "mc-in-opus-mart-cold-case": draw_mart_cold_case,
        "mc-in-opus-mart-meat-case": draw_mart_meat_case,
        "mc-in-opus-museum-statue-pedestal": draw_museum_statue_pedestal,
        "mc-in-opus-rest-wine-rack": draw_rest_wine_rack,
        "mc-in-opus-subway-psd-door": draw_subway_psd_door,
        "mc-in-opus-subway-ticket-machine": draw_subway_ticket_machine,
        "mc-in-opus-subway-trash-bins": draw_subway_trash_bins,
        "mc-in-opus-train-gangway": draw_train_gangway,
        "mc-in-opus-train-straps": draw_train_straps,
        "mc-in-opus-arcade-cabinet-pair": draw_arcade_cabinet_pair,
    }

    for item_id, fn in builders.items():
        canvas = fn(R)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
