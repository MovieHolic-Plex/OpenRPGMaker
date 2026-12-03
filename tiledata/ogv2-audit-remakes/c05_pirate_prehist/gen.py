#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for c05_pirate_prehist (6 Gold-standard 3/4 sprites).

Targets:
  1. pi-ogv2-stall-fish.png   (32x32) - Pirate harbor fishmonger market stall
  2. pi-ogv2-stall-fruit.png  (32x32) - Tropical pirate port fruit stall
  3. pi-ogv2-seaweed.png      (16x16) - Tangled 3/4 coastal kelp & seaweed cluster
  4. ph-ogv2-chief-seat.png   (32x32) - Prehistoric stone & mammoth-tusk chieftain throne
  5. ph-ogv2-lava-spire.png   (16x32) - Jagged volcanic basalt lava spire
  6. ph-ogv2-menhir-tall.png  (16x48) - Monumental weathered standing stone menhir
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y * self.w + x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        out = OUT_DIR / name
        im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. pi-ogv2-stall-fish.png (32x32)
# ---------------------------------------------------------------------------
def build_stall_fish() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    pav = R["pavement"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    navy = R["navy"]
    cream = R["cream"]
    straw = R["straw"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    white = R["white"]
    red = R["red"]
    aka = R["aka"]
    pink = R["pink"]
    teal = R["teal"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    moss = R["moss"]
    orange = R["orange"]

    # 1) Ground shadow (bottom-right opaque)
    for y in range(27, 31):
        for x in range(3, 30):
            if y == 27 and x < 24:
                continue
            if y == 30 and (x < 5 or x > 29):
                continue
            c.set(x, y, pav[0] if (x == 29 or (y == 30 and x > 26)) else ink[0])
    c.hline(23, 29, 31, ink[0])
    c.set(30, 29, pav[0])
    c.set(30, 30, pav[0])

    # 2) Back interior shadow & hanging dried fish (y=12..17)
    c.rect(4, 12, 25, 17, dwood[0])
    c.rect(5, 13, 24, 16, ink[0])
    # Back posts
    c.vline(4, 11, 17, dwood[1])
    c.vline(24, 11, 17, dwood[1])
    # Twine line with two small cured kippers in deep stall interior
    for x in range(6, 23):
        c.set(x, 13 + (1 if 10 <= x <= 18 else 0), straw[1])
    for fx in (9, 15):
        c.set(fx, 14, orange[3])
        c.set(fx + 1, 14, orange[2])
        c.set(fx, 15, orange[4])
        c.set(fx + 1, 15, orange[2])
        c.set(fx, 16, straw[2])

    # 3) Driftwood vertical front support posts (x=2..3 and x=25..26)
    for px in (2, 25):
        c.vline(px, 11, 28, wood[0])
        c.vline(px + 1, 11, 28, cedar[3] if px == 2 else wood[3])
        c.set(px + 1, 12, dwood[1])
        c.set(px + 1, 15, cedar[4] if px == 2 else cedar[2])
        c.set(px + 1, 27, ibushi[2])
        c.set(px + 1, 28, wood[1])

    # 4) Hanging carved fish sign on right eave (x=26..31, y=11..17)
    c.set(27, 12, straw[2])
    c.set(27, 13, straw[3])
    c.set(30, 12, straw[1])
    c.set(30, 13, straw[2])
    # Fish plaque silhouette (pointing left)
    fish_sign = [
        (27, 14, teal[1]), (28, 14, teal[2]), (29, 14, teal[1]), (31, 14, teal[1]),
        (26, 15, teal[2]), (27, 15, cwhite[5]), (28, 15, teal[4]), (29, 15, teal[3]), (30, 15, teal[2]), (31, 15, teal[3]),
        (26, 16, teal[1]), (27, 16, ink[0]), (28, 16, cwhite[4]), (29, 16, teal[4]), (30, 16, teal[1]), (31, 16, teal[2]),
        (27, 17, teal[1]), (28, 17, teal[1]), (29, 17, teal[1]), (31, 17, teal[1]),
    ]
    for fx, fy, fc in fish_sign:
        c.set(fx, fy, fc)
    # Swap eye to front (27,15) and silver belly below
    c.set(27, 15, ink[0])
    c.set(27, 16, cwhite[4])
    c.set(28, 15, teal[4])
    c.set(28, 16, cwhite[5])

    # 5) 3/4 Patched Navy & Cream Sailcloth Canopy Roof (y=1..13)
    # Top driftwood ridge spar (y=1..2, x=3..26)
    c.hline(3, 26, 1, wood[0])
    for x in range(3, 27):
        col = cedar[4] if x < 14 else (cedar[3] if x < 21 else wood[3])
        if x in (3, 26):
            col = wood[1]
        c.set(x, 2, col)
    # Rope lashings on top spar
    for lx in (4, 14, 24):
        c.set(lx, 1, straw[2])
        c.set(lx + 1, 1, straw[4])
        c.set(lx, 2, straw[4])
        c.set(lx + 1, 2, straw[3])

    # Sloped 3/4 sailcloth top plane (y=3..10)
    for y in range(3, 11):
        xl = 2 if y < 6 else 1
        xr = 27 if y < 6 else 28
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.set(x, y, navy[0] if x < 7 or x > 21 else wood[1])
                continue
            # Stripe index (width 5px)
            stripe = (x - 2) // 5  # 0:navy, 1:cream, 2:navy, 3:cream, 4:navy
            is_navy = (stripe % 2 == 0)
            # Top-left lighting falloff
            lit = (10 - y) + (14 - x) // 6
            if is_navy:
                if lit >= 7:
                    col = navy[5]
                elif lit >= 4:
                    col = navy[4]
                elif lit >= 2:
                    col = navy[3]
                else:
                    col = navy[2]
                # Subtle canvas seam/fold
                if (x - 2) % 5 == 0:
                    col = navy[1]
            else:
                if lit >= 7:
                    col = cream[6]
                elif lit >= 4:
                    col = cream[5]
                elif lit >= 2:
                    col = cream[4]
                else:
                    col = cream[3]
                if (x - 2) % 5 == 0:
                    col = cream[2]
            c.set(x, y, col)

    # Patched weathered tan sailcloth square on right-center roof (x=17..23, y=4..8)
    for y in range(4, 9):
        for x in range(17, 24):
            if x == 17 or y == 4:
                c.set(x, y, straw[4] if (x + y) % 2 == 0 else straw[3])
            elif x == 23 or y == 8:
                c.set(x, y, wood[2])
            else:
                c.set(x, y, straw[3] if y < 7 else straw[2])
    # Cross-stitch marks on patch edges
    for sx, sy in ((17, 5), (17, 7), (19, 4), (21, 4), (23, 5), (23, 7), (19, 8), (21, 8)):
        c.set(sx, sy, cream[5])

    # Diagonal taut rigging rope across left awning
    for i in range(6):
        c.set(4 + i, 3 + i, straw[3] if i < 3 else straw[2])

    # Front eave cross-spar line at y=10 (subtle scalloped fold transition)
    for x in range(2, 28):
        stripe = (x - 2) // 5
        c.set(x, 10, navy[1] if stripe % 2 == 0 else cream[2])
    c.set(1, 10, navy[0])
    c.set(28, 10, navy[0])

    # Draped scalloped valance (y=11..13, x=1..28)
    for x in range(1, 29):
        if x in (1, 28):
            c.set(x, 11, navy[0])
            c.set(x, 12, navy[0])
            continue
        stripe = (x - 2) // 5
        is_navy = (stripe % 2 == 0)
        dip = ((x - 2) % 5 in (1, 2, 3))
        c.set(x, 11, navy[2] if is_navy else cream[3])
        c.set(x, 12, navy[1] if is_navy else cream[2])
        if dip:
            c.set(x, 13, navy[0] if is_navy else cream[0])
        else:
            c.set(x, 12, navy[0] if is_navy else cream[1])
    # Corner rope tassels on valance
    c.set(2, 13, straw[4])
    c.set(27, 13, straw[3])

    # 6) 3/4 Driftwood Counter & Crushed-Ice Fish Trays (y=16..28, x=2..26)
    # Outer counter rim (y=16..22, x=2..26)
    c.hline(2, 26, 16, wood[0])
    c.hline(3, 25, 17, cedar[4])
    c.hline(2, 26, 22, wood[0])
    c.vline(2, 16, 22, wood[0])
    c.vline(3, 17, 21, cedar[3])
    c.vline(26, 16, 22, wood[0])
    c.vline(25, 17, 21, wood[2])
    # Center wooden tray divider (x=14, y=17..21)
    c.vline(14, 17, 21, wood[2])
    c.set(14, 17, cedar[3])

    # Fill both trays with sparkling crushed ice (x=4..13 and x=15..24, y=18..21 + y=17 interior)
    for tx0, tx1 in ((4, 13), (15, 24)):
        for y in range(17, 22):
            for x in range(tx0, tx1 + 1):
                h = (x * 7 + y * 13) % 6
                if y == 17:
                    col = glass[4] if h < 3 else cwhite[3]
                elif h == 0:
                    col = white[6]
                elif h in (1, 2):
                    col = glass[6]
                elif h == 3:
                    col = cwhite[5]
                else:
                    col = glass[5]
                c.set(x, y, col)

    # Left tray: 3 gleaming silver-blue mackerel laid diagonally on ice
    mackerels = [
        # (head_x, head_y) -> diagonal down-right 4px body + tail
        (4, 18),
        (7, 17),
        (10, 18),
    ]
    for mx, my in mackerels:
        c.set(mx, my, ink[0])              # eye/snout
        c.set(mx + 1, my, navy[2])         # dorsal back
        c.set(mx + 1, my + 1, white[6])    # gleaming silver belly
        c.set(mx + 2, my + 1, navy[3])     # dorsal stripe
        c.set(mx + 2, my + 2, cwhite[5])   # silver flank
        c.set(mx + 3, my + 2, teal[3])     # caudal peduncle
        if mx + 3 <= 13 and my + 3 <= 21:
            c.set(mx + 3, my + 3, steel[4])  # forked tail lower
        if mx + 4 <= 13 and my + 2 <= 21:
            c.set(mx + 4, my + 2, navy[2])   # forked tail upper

    # Right tray: 2 plump red snappers on crushed ice
    # Snapper 1 (x=15..19, y=17..20)
    snap1 = [
        (16, 17, red[3]), (17, 17, red[4]), (18, 17, aka[4]),
        (15, 18, red[2]), (16, 18, ink[0]), (17, 18, red[5]), (18, 18, aka[5]), (19, 18, red[3]),
        (16, 19, pink[4]), (17, 19, white[5]), (18, 19, pink[4]), (19, 19, red[2]),
        (20, 18, red[4]), (20, 19, red[2]),  # tail fin
    ]
    for sx, sy, sc in snap1:
        c.set(sx, sy, sc)
    # Snapper 2 (x=19..24, y=19..21)
    snap2 = [
        (20, 19, red[3]), (21, 19, red[4]), (22, 19, aka[5]),
        (19, 20, red[2]), (20, 20, ink[0]), (21, 20, red[5]), (22, 20, pink[4]), (23, 20, red[3]), (24, 20, red[4]),
        (20, 21, pink[4]), (21, 21, white[5]), (22, 21, aka[4]), (24, 21, red[2]),
    ]
    for sx, sy, sc in snap2:
        c.set(sx, sy, sc)

    # Counter front driftwood planks (y=23..28, x=2..25)
    c.hline(2, 25, 29, wood[0])
    for y in range(23, 29):
        c.set(2, y, wood[0])
        c.set(25, y, wood[0])
        for x in range(3, 25):
            if y == 23:
                c.set(x, y, dwood[1])  # under-counter overhang shadow
                continue
            # Vertical plank seams every 4px
            if (x - 3) % 4 == 0:
                c.set(x, y, dwood[1] if y < 27 else wood[0])
            else:
                shade = 4 if x < 12 else (3 if x < 19 else 2)
                if y >= 27:
                    # Damp harbor salt/moss weathering near dock floor
                    col = moss[1] if (x in (5, 6, 16) and y == 28) else (ibushi[2] if (x + y) % 3 == 0 else wood[max(1, shade - 1)])
                else:
                    col = cedar[shade] if (x // 4) % 2 == 0 else wood[shade]
                c.set(x, y, col)
    # Horizontal driftwood batten rail at y=25 with iron nails
    for x in range(3, 25):
        c.set(x, 25, wood[1] if (x - 3) % 4 == 0 else cedar[3])
        if (x - 5) % 4 == 0:
            c.set(x, 25, steel[3])

    # 7) Coiled thick hemp dock rope at front-right (x=22..29, y=24..30)
    rope_px = [
        # y=24 top arc
        (24, 24, wood[0]), (25, 24, straw[4]), (26, 24, straw[5]), (27, 24, straw[3]), (28, 24, wood[0]),
        # y=25
        (23, 25, wood[0]), (24, 25, straw[5]), (25, 25, straw[2]), (26, 25, wood[1]), (27, 25, straw[2]), (28, 25, straw[4]), (29, 25, wood[0]),
        # y=26 (3/4 inner coil hole + bright upper-left braid)
        (22, 26, wood[0]), (23, 26, straw[4]), (24, 26, cream[4]), (25, 26, wood[0]), (26, 26, ink[0]), (27, 26, wood[1]), (28, 26, straw[3]), (29, 26, wood[0]),
        # y=27
        (22, 27, wood[0]), (23, 27, straw[3]), (24, 27, straw[4]), (25, 27, straw[3]), (26, 27, straw[4]), (27, 27, straw[2]), (28, 27, straw[2]), (29, 27, wood[0]),
        # y=28 lower stacked coil ring
        (22, 28, wood[0]), (23, 28, straw[2]), (24, 28, straw[3]), (25, 28, straw[4]), (26, 28, straw[3]), (27, 28, straw[2]), (28, 28, straw[1]), (29, 28, wood[0]),
        # y=29 bottom base + trailing rope tail
        (23, 29, wood[0]), (24, 29, straw[1]), (25, 29, straw[2]), (26, 29, straw[2]), (27, 29, straw[1]), (28, 29, wood[0]), (29, 29, straw[2]), (30, 29, straw[3]),
        (24, 30, wood[0]), (25, 30, wood[0]), (26, 30, wood[0]), (27, 30, wood[0]), (29, 30, wood[0]), (30, 30, wood[0]),
    ]
    for rx, ry, rc in rope_px:
        c.set(rx, ry, rc)

    return c.save("pi-ogv2-stall-fish.png")


# ---------------------------------------------------------------------------
# 2. pi-ogv2-stall-fruit.png (32x32)
# ---------------------------------------------------------------------------
def build_stall_fruit() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    pav = R["pavement"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    straw = R["straw"]
    fol = R["foliage"]
    moss = R["moss"]
    green = R["green"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    rtile = R["rooftile"]
    white = R["white"]
    cream = R["cream"]
    soil = R["soil"]

    # 1) Ground shadow (bottom-right opaque)
    for y in range(27, 31):
        for x in range(3, 31):
            if y == 27 and x < 24:
                continue
            if y == 30 and x < 5:
                continue
            c.set(x, y, pav[0] if (x == 30 or (y == 30 and x > 27)) else ink[0])
    c.hline(23, 29, 31, ink[0])

    # 2) Stall dark interior & hanging banana cluster (y=12..16)
    c.rect(4, 12, 25, 16, dwood[0])
    c.rect(5, 13, 24, 15, ink[0])
    # Hanging yellow banana bunch on left (x=5..8, y=12..15)
    ban_hang = [
        (6, 12, moss[2]), (7, 12, straw[2]),
        (5, 13, yellow[4]), (6, 13, yellow[5]), (7, 13, yellow[3]), (8, 13, yellow[2]),
        (5, 14, yellow[3]), (6, 14, yellow[4]), (7, 14, yellow[4]), (8, 14, yellow[2]),
        (6, 15, straw[1]), (7, 15, yellow[2]),
    ]
    for bx, by, bc in ban_hang:
        c.set(bx, by, bc)

    # Bamboo vertical posts (x=2..3 and x=25..26)
    for px in (2, 25):
        for y in range(11, 29):
            c.set(px, y, wood[0])
            is_node = (y in (14, 19, 24))
            if is_node:
                c.set(px + 1, y, moss[2] if px == 2 else wood[2])
            else:
                c.set(px + 1, y, straw[4] if px == 2 else straw[3])

    # 3) 3/4 Thatched Palm-Frond + Warm Ochre Cloth Canopy Roof (y=1..13)
    # Bamboo ridge pole (y=1..2, x=3..26)
    c.hline(3, 26, 1, straw[0])
    for x in range(3, 27):
        if x in (3, 26):
            c.set(x, 2, straw[1])
        elif x % 5 == 0:
            c.set(x, 2, moss[2])
        else:
            c.set(x, 2, straw[5] if x < 16 else straw[4])
    # Rattan lashings on bamboo pole
    for lx in (4, 14, 24):
        c.set(lx, 1, wood[2])
        c.set(lx, 2, fwood[3])
        c.set(lx + 1, 2, fwood[2])

    # Palm-frond thatch canopy surface (y=3..11, x=1..28)
    for y in range(3, 12):
        xl = 2 if y < 6 else 1
        xr = 27 if y < 6 else 28
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.set(x, y, fol[0] if y < 9 else moss[0])
                continue
            # Diagonal radiating palm-frond ribs & dry golden thatch mix
            diag = (x + y * 2) % 5
            lit = (11 - y) + (15 - x) // 6
            if diag == 0:
                # Dry golden thatch frond midrib
                col = straw[4] if lit >= 5 else (straw[3] if lit >= 2 else straw[2])
            elif diag in (1, 2):
                # Lush tropical palm green frond
                col = fol[5] if lit >= 7 else (fol[4] if lit >= 4 else (fol[3] if lit >= 2 else fol[2]))
            else:
                # Olive sun-cured palm leaflet
                col = moss[4] if lit >= 6 else (moss[3] if lit >= 3 else moss[2])
            c.set(x, y, col)

    # Jagged palm-frond tips along front eaves (x=1..8 and x=21..28, y=11..13)
    for x in range(1, 29):
        if 9 <= x <= 20:
            continue
        if x % 2 == 1:
            c.set(x, 12, fol[2] if x < 15 else moss[2])
            c.set(x, 13, fol[0])
        else:
            c.set(x, 11, moss[1])
            c.set(x, 12, fol[0])

    # Warm ochre & saffron woven cloth canopy runner draped over center (x=8..20, y=2..13)
    for y in range(2, 13):
        for x in range(8, 21):
            if x in (8, 20):
                c.set(x, y, orange[0] if y >= 9 else rtile[2])
                continue
            lit = (11 - y) + (16 - x) // 4
            if y == 2:
                col = yellow[4] if x < 15 else orange[4]
            elif y == 9:
                # Crimson/terracotta woven tribal stripe along front fold
                col = red[3] if (x % 2 == 0) else yellow[4]
            elif y == 10:
                col = red[2] if (x % 2 == 1) else orange[3]
            elif y >= 11:
                # Draped ochre valance
                col = orange[2] if y == 11 else orange[1]
            else:
                if lit >= 7:
                    col = yellow[4]
                elif lit >= 5:
                    col = orange[5]
                elif lit >= 3:
                    col = orange[4]
                else:
                    col = rtile[4]
                # Subtle woven stripe at x=11, 17
                if x in (11, 17):
                    col = rtile[3] if y > 5 else orange[3]
            c.set(x, y, col)
    # Scalloped ochre valance fringe & golden tassels at y=13 (x=9..19)
    for x in range(9, 20):
        if x % 3 == 0:
            c.set(x, 13, yellow[4])
        elif x % 3 == 1:
            c.set(x, 13, orange[0])

    # 4) Slanted 3/4 Wooden Fruit Crates (y=15..22, x=2..26)
    c.hline(2, 26, 16, wood[0])
    c.hline(3, 25, 17, fwood[4])
    c.hline(2, 26, 22, wood[0])
    c.vline(2, 16, 22, wood[0])
    c.vline(3, 17, 21, fwood[3])
    c.vline(26, 16, 22, wood[0])
    c.vline(25, 17, 21, fwood[2])
    # Crate dividers at x=10 and x=18
    for dx in (10, 18):
        c.vline(dx, 16, 21, wood[1])
        c.set(dx, 17, fwood[3])

    # Dark crate bed interior before heaping fruit
    c.rect(4, 18, 9, 21, dwood[1])
    c.rect(11, 18, 17, 21, dwood[1])
    c.rect(19, 18, 24, 21, dwood[1])

    # Crate 1 (x=4..9, y=16..21): Husked brown & fresh green Coconuts
    coconuts = [
        # Green coconut top-left (x=4..6, y=16..18)
        (5, 16, fol[4]), (6, 16, fol[3]),
        (4, 17, fol[5]), (5, 17, green[4]), (6, 17, fol[2]),
        (4, 18, fol[3]), (5, 18, fol[2]), (6, 18, fol[1]),
        # Brown coconut top-right (x=7..9, y=16..18)
        (7, 16, wood[4]), (8, 16, wood[3]),
        (7, 17, cedar[4]), (8, 17, wood[3]), (9, 17, wood[1]),
        (7, 18, wood[2]), (8, 18, dwood[1]), (9, 18, wood[1]),
        # Brown coconut front-left (x=4..6, y=19..21)
        (4, 19, cedar[4]), (5, 19, wood[4]), (6, 19, wood[2]),
        (4, 20, wood[3]), (5, 20, dwood[0]), (6, 20, wood[1]),
        (4, 21, wood[1]), (5, 21, wood[2]), (6, 21, wood[0]),
        # Fresh green drinking coconut front-right (x=7..9, y=19..21)
        (7, 19, green[4]), (8, 19, cream[5]), (9, 19, fol[3]),
        (7, 20, fol[4]), (8, 20, fol[3]), (9, 20, fol[1]),
        (7, 21, fol[2]), (8, 21, fol[1]), (9, 21, fol[0]),
    ]
    for cx, cy, cc in coconuts:
        c.set(cx, cy, cc)

    # Crate 2 (x=11..17, y=14..21): Golden Pineapples with spiky green crowns!
    pineapples = [
        # Spiky palm crowns poking above rim (y=14..16)
        (12, 14, fol[3]), (14, 14, fol[4]), (16, 14, fol[2]),
        (11, 15, fol[4]), (12, 15, green[3]), (13, 15, fol[1]), (14, 15, green[4]), (15, 15, fol[3]), (16, 15, fol[3]), (17, 15, fol[1]),
        (12, 16, fol[2]), (13, 16, fol[3]), (15, 16, fol[2]), (16, 16, fol[2]),
        # Plump diamond-hatched golden pineapple bodies (y=17..21)
        (11, 17, orange[4]), (12, 17, yellow[4]), (13, 17, orange[3]), (14, 17, orange[4]), (15, 17, yellow[4]), (16, 17, orange[3]), (17, 17, orange[2]),
        (11, 18, yellow[4]), (12, 18, orange[3]), (13, 18, yellow[3]), (14, 18, yellow[5]), (15, 18, orange[3]), (16, 18, yellow[3]), (17, 18, orange[1]),
        (11, 19, orange[3]), (12, 19, yellow[4]), (13, 19, orange[2]), (14, 19, orange[4]), (15, 19, yellow[4]), (16, 19, orange[2]), (17, 19, rtile[2]),
        (11, 20, orange[2]), (12, 20, orange[3]), (13, 20, yellow[3]), (14, 20, yellow[3]), (15, 20, orange[3]), (16, 20, yellow[3]), (17, 20, orange[1]),
        (11, 21, rtile[2]), (12, 21, orange[2]), (13, 21, orange[1]), (14, 21, orange[2]), (15, 21, orange[2]), (16, 21, orange[1]), (17, 21, dwood[1]),
    ]
    for px, py, pc in pineapples:
        c.set(px, py, pc)

    # Crate 3 (x=19..24, y=16..21): Sunburst Mangoes & Bananas
    mango_ban = [
        # Curved yellow bananas on right (x=22..24, y=16..19)
        (22, 16, moss[3]), (23, 16, yellow[4]), (24, 16, yellow[3]),
        (22, 17, yellow[5]), (23, 17, yellow[4]), (24, 17, yellow[2]),
        (22, 18, yellow[4]), (23, 18, yellow[3]), (24, 18, straw[1]),
        # Blushing red-gold mangoes (x=19..24, y=17..21)
        (19, 17, red[4]), (20, 17, orange[4]), (21, 17, yellow[4]),
        (19, 18, red[3]), (20, 18, orange[5]), (21, 18, orange[3]),
        (19, 19, orange[4]), (20, 19, yellow[4]), (21, 19, red[3]), (22, 19, orange[4]), (23, 19, yellow[4]), (24, 19, orange[2]),
        (19, 20, orange[3]), (20, 20, orange[2]), (21, 20, red[4]), (22, 20, orange[5]), (23, 20, orange[3]), (24, 20, rtile[2]),
        (19, 21, rtile[2]), (20, 21, red[2]), (21, 21, orange[2]), (22, 21, orange[3]), (23, 21, orange[2]), (24, 21, dwood[1]),
    ]
    for mx, my, mc in mango_ban:
        c.set(mx, my, mc)

    # 5) Woven Rattan & Bamboo Stall Skirt (y=23..29, x=2..25)
    c.hline(2, 25, 29, wood[0])
    for y in range(23, 29):
        c.set(2, y, wood[0])
        c.set(25, y, wood[0])
        for x in range(3, 25):
            if y == 23:
                c.set(x, y, dwood[1])
            elif x in (3, 13, 14, 24) or y == 28:
                c.set(x, y, fwood[2] if x < 15 else wood[2])
            else:
                # Crisp diagonal rattan basketweave
                wv = (x + y) % 2
                if wv == 0:
                    c.set(x, y, straw[4] if x < 14 else straw[3])
                else:
                    c.set(x, y, fwood[3] if x < 14 else cedar[2])

    # 6) Overflowing Round Wicker Fruit Basket + Halved Coconut at front-right (x=22..30, y=22..30)
    basket_px = [
        # Heaped mangoes & bananas on basket top (y=22..24)
        (24, 22, red[3]), (25, 22, orange[4]), (26, 22, yellow[4]), (27, 22, yellow[5]), (28, 22, yellow[3]),
        (23, 23, orange[4]), (24, 23, orange[5]), (25, 23, yellow[4]), (26, 23, fol[3]), (27, 23, yellow[4]), (28, 23, orange[3]), (29, 23, wood[1]),
        # Halved coconut showing bright white flesh on left of basket top (x=23..25, y=24..25)
        (22, 24, wood[0]), (23, 24, wood[2]), (24, 24, white[6]), (25, 24, white[5]), (26, 24, wood[2]), (27, 24, orange[4]), (28, 24, red[3]), (29, 24, wood[0]),
        # Wicker basket rim (y=25)
        (22, 25, wood[0]), (23, 25, straw[4]), (24, 25, white[5]), (25, 25, wood[3]), (26, 25, straw[4]), (27, 25, straw[3]), (28, 25, fwood[2]), (29, 25, wood[0]),
        # Wicker basket woven belly (y=26..29)
        (22, 26, wood[0]), (23, 26, fwood[3]), (24, 26, straw[4]), (25, 26, fwood[3]), (26, 26, straw[3]), (27, 26, fwood[2]), (28, 26, straw[2]), (29, 26, wood[0]),
        (22, 27, wood[0]), (23, 27, straw[3]), (24, 27, fwood[3]), (25, 27, straw[4]), (26, 27, fwood[2]), (27, 27, straw[2]), (28, 27, wood[2]), (29, 27, wood[0]),
        (23, 28, wood[0]), (24, 28, fwood[2]), (25, 28, straw[3]), (26, 28, fwood[2]), (27, 28, wood[2]), (28, 28, wood[0]),
        (24, 29, wood[0]), (25, 29, wood[1]), (26, 29, wood[1]), (27, 29, wood[0]),
    ]
    for bx, by, bc in basket_px:
        c.set(bx, by, bc)

    return c.save("pi-ogv2-stall-fruit.png")


# ---------------------------------------------------------------------------
# 3. pi-ogv2-seaweed.png (16x16)
# ---------------------------------------------------------------------------
def build_seaweed() -> Path:
    c = Canvas(16, 16)
    ink = R["ink"]
    fol = R["foliage"]
    moss = R["moss"]
    green = R["green"]
    teal = R["teal"]
    straw = R["straw"]
    cream = R["cream"]
    ibushi = R["ibushi"]
    kawara = R["kawara"]
    glass = R["glass"]
    pink = R["pink"]
    kinari = R["kinari"]

    # Pixel-precise 16x16 3/4 coastal kelp & bladderwrack mound on wet tidal rock
    # Legend mapped directly to locked palette colors
    P = {
        ".": (0, 0, 0, 0),
        "S": ink[0],      # compact deep ground shadow
        "o": fol[0],      # dark sea-moss outline (#0e2024)
        "m": moss[0],     # dark olive outline (#232a1c)
        "1": fol[1],      # deep kelp shadow
        "2": fol[2],      # mid emerald frond
        "3": fol[3],      # sunlit emerald frond
        "4": fol[4],      # bright green kelp
        "M": moss[1],     # shaded olive kelp
        "N": moss[2],     # mid olive blade
        "O": moss[3],     # sunlit olive blade
        "L": moss[4],     # bright olive-lime frond crest
        "H": moss[5],     # glossy wet top-left highlight
        "W": cream[5],    # crisp 1px wet specular glint
        "T": teal[2],     # sea-teal wet frond undertone
        "B": straw[3],    # golden-olive bladderwrack float pod
        "b": straw[2],    # shaded float pod
        "r": kawara[0],   # wet rock outline
        "R": ibushi[2],   # wet tidal rock shaded face
        "K": kawara[4],   # wet tidal rock 3/4 top plane
        "G": glass[5],    # wet water glint on rock
        "p": pink[2],     # coral seashell shadow
        "P": pink[4],     # coral seashell lit whorl
        "k": kinari[4],   # seashell tip highlight
    }
    grid = [
        ".....ooo........",  # 0
        "...ooOLHoo......",  # 1  arching top-left sunlit kelp crest
        "..oOLW32NOoo....",  # 2  wet glint + curled olive-emerald ribbon
        ".oO321o1NONOo...",  # 3  layered 3/4 frond folds
        ".oL31oBWb2OLNo..",  # 4  bladderwrack float pod + upper right frond
        "oOH32oBb132ONMo.",  # 5  glossy left curl + deep center pocket
        "oN211To2431MNOmo",  # 6  emerald & sea-teal mid-layer fronds
        ".oM1rKKo32oBWbMo",  # 7  wet rock top plane peeking + right float pod
        ".omrKGKR121oBbNo",  # 8  wet glinting cobble + layered kelp ribbons
        "..oMRRR1o3421Nmo",  # 9  fronds draping forward over rock
        ".oOLN11Mo2L31MoS",  # 10 lower-left curled frond + sunlit tip
        "oOWO21mpPo1N2MoS",  # 11 wet highlight + pink coastal shell tucked in
        "oMN1ompkPmo1MmoS",  # 12 shell whorl + sea-moss shadow
        ".oomoSSmmmmoooSS",  # 13 compact bottom-right ground contact shadow
        "...SSSS..SSSSSS.",  # 14
        "................",  # 15
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"Row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("pi-ogv2-seaweed.png")


# ---------------------------------------------------------------------------
# 4. ph-ogv2-chief-seat.png (32x32)
# ---------------------------------------------------------------------------
def build_chief_seat() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    pav = R["pavement"]
    stone = R["stone"]
    flag = R["flagstone"]
    conc = R["concrete"]
    cream = R["cream"]
    white = R["white"]
    straw = R["straw"]
    wood = R["wood"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    cha = R["cha"]
    orange = R["orange"]
    brick = R["brick"]
    red = R["red"]
    moss = R["moss"]
    soil = R["soil"]
    teal = R["teal"]

    # 1) Ground shadow around stepped stone dais (y=25..31)
    for y in range(25, 31):
        for x in range(3, 31):
            if y == 25 and x < 27:
                continue
            if y == 26 and x < 26:
                continue
            if y == 30 and (x < 5 or x > 29):
                continue
            c.set(x, y, pav[0] if (x == 30 or (y == 30 and x > 27)) else ink[0])

    # 2) Stepped 3/4 Rough Hewn Stone Dais (y=20..29, x=2..28)
    # 3/4 horizontal top step plane (y=20..23, x=3..27)
    c.hline(4, 26, 20, stone[0])
    for y in range(21, 24):
        c.set(2, y, stone[0])
        c.set(28, y, stone[0])
        for x in range(3, 28):
            if x in (8, 16, 22) and y >= 22:
                c.set(x, y, stone[2])  # chiseled slab joint
            else:
                col = stone[6] if (y == 21 and x < 14) else (stone[5] if x < 19 else stone[4])
                if (x + y) % 5 == 0:
                    col = flag[4]
                c.set(x, y, col)

    # Front vertical megalithic stone blocks (y=24..29, x=2..28)
    c.hline(3, 27, 29, stone[0])
    for y in range(24, 29):
        c.set(2, y, stone[0])
        c.set(28, y, stone[0])
        for x in range(3, 28):
            # Irregular block vertical joints
            if x in (8, 15, 22):
                c.set(x, y, stone[0] if y > 25 else stone[1])
                continue
            if y == 24:
                # Crisp top-front stone bevel lip
                c.set(x, y, stone[5] if x < 16 else stone[4])
            elif y == 28:
                c.set(x, y, stone[1] if x > 15 else flag[1])
            else:
                shade = 3 if x < 15 else 2
                c.set(x, y, stone[shade] if ((x // 7) % 2 == 0) else flag[shade])

    # Prehistoric moss tufts tucked into dais stone crevices
    for mx, my, mc in (
        (4, 27, moss[3]), (5, 27, moss[2]), (4, 28, moss[1]), (6, 28, moss[2]),
        (23, 26, moss[3]), (24, 27, moss[2]), (25, 27, moss[1]), (24, 28, moss[1]),
    ):
        c.set(mx, my, mc)

    # 3) Megalithic Carved Stone Backrest Slab (x=8..23, y=4..16)
    # 3/4 Top beveled stone ridge (y=4..6)
    c.hline(9, 21, 4, stone[0])
    for x in range(9, 22):
        c.set(x, 5, conc[6] if x < 16 else stone[5])
        c.set(x, 6, stone[5] if x < 16 else stone[4])
    # Shaded right 3D thickness of stone backrest (x=22..23, y=5..16)
    for y in range(5, 17):
        c.set(22, y, stone[2] if y < 10 else stone[1])
        c.set(23, y, stone[0])
    # Backrest front face (x=8..21, y=6..15)
    for y in range(6, 16):
        c.set(8, y, stone[0])
        for x in range(9, 22):
            if y >= 7:
                col = stone[4] if (x < 14 and y < 11) else (stone[3] if x < 18 else pav[2])
                c.set(x, y, col)
    # Red-ochre tribal chevron warpaint carved on backrest (y=9..12, x=10..20)
    for dx in range(10, 21):
        wy = 10 + ((dx - 10) % 2)
        c.set(dx, wy, brick[4] if dx < 16 else brick[3])
        c.set(dx, wy + 1, red[2])

    # 4) Spreading Prehistoric Stag/Megaloceros Antlers & Bone Fetish Poles (y=1..10)
    antlers = [
        # Left palmate antler crown (x=2..9, y=1..9)
        (4, 1, soil[1]), (5, 1, cream[6]), (8, 1, cream[5]),
        (3, 2, soil[1]), (4, 2, cream[6]), (5, 2, cream[4]), (7, 2, soil[1]), (8, 2, cream[5]),
        (2, 3, cream[5]), (3, 3, cream[5]), (4, 3, straw[4]), (6, 3, cream[4]), (7, 3, cream[4]),
        (2, 4, soil[1]), (3, 4, cream[4]), (4, 4, cream[5]), (5, 4, cream[4]), (6, 4, straw[3]), (9, 4, cream[4]),
        (4, 5, soil[1]), (5, 5, cream[4]), (6, 5, cream[5]), (7, 5, straw[3]), (8, 5, cream[3]), (9, 5, straw[2]),
        (6, 6, soil[1]), (7, 6, cream[3]), (8, 6, straw[3]), (9, 6, wood[2]),
        (7, 7, soil[1]), (8, 7, wood[2]),  # rawhide lashing at backrest corner
        # Right palmate antler crown (x=22..29, y=1..9)
        (23, 1, cream[5]), (26, 1, cream[5]), (27, 1, soil[1]),
        (23, 2, cream[4]), (24, 2, soil[1]), (26, 2, cream[5]), (27, 2, straw[3]), (28, 2, soil[1]),
        (24, 3, cream[4]), (25, 3, straw[3]), (27, 3, cream[4]), (28, 3, straw[3]), (29, 3, cream[4]),
        (22, 4, straw[3]), (25, 4, cream[4]), (26, 4, cream[4]), (27, 4, straw[3]), (28, 4, straw[2]), (29, 4, soil[1]),
        (22, 5, straw[2]), (23, 5, cream[3]), (24, 5, straw[3]), (25, 5, cream[3]), (26, 5, straw[2]), (27, 5, soil[1]),
        (22, 6, wood[2]), (23, 6, straw[2]), (24, 6, straw[1]), (25, 6, soil[1]),
        (23, 7, wood[2]), (24, 7, soil[1]),
    ]
    for ax, ay, ac in antlers:
        c.set(ax, ay, ac)

    # Center Horned Beast Skull Totem on top of backrest (x=13..18, y=2..8)
    skull = [
        (14, 2, soil[1]), (15, 2, white[6]), (16, 2, cream[5]), (17, 2, soil[1]),
        (13, 3, cream[5]), (14, 3, white[6]), (15, 3, brick[4]), (16, 3, white[5]), (17, 3, cream[4]), (18, 3, straw[3]),
        (13, 4, soil[1]), (14, 4, ink[0]), (15, 4, cream[5]), (16, 4, cream[4]), (17, 4, ink[0]), (18, 4, soil[1]),
        (14, 5, soil[1]), (15, 5, white[5]), (16, 5, cream[4]), (17, 5, soil[1]),
        (14, 6, wood[2]), (15, 6, cream[5]), (16, 6, cream[3]), (17, 6, wood[2]),
        (15, 7, soil[1]), (16, 7, soil[1]),
    ]
    for sx, sy, sc in skull:
        c.set(sx, sy, sc)

    # Flanking bone totem stakes with crimson/teal feathers (x=5, x=26, y=10..20)
    for tx, is_left in ((5, True), (26, False)):
        c.vline(tx, 11, 20, straw[3] if is_left else straw[2])
        c.set(tx, 10, cream[5])
        # Hanging tribal feathers
        fx = tx - 1 if is_left else tx + 1
        c.set(fx, 12, red[4])
        c.set(fx, 13, red[3])
        c.set(fx, 14, teal[4] if is_left else teal[3])
        c.set(fx, 15, teal[2])

    # 5) Throne Stone Seat Block + Lush 3/4 Draped Warm Pelt Cushion (y=14..25)
    # Stone armrest side blocks (x=6..9 and x=21..25, y=15..22)
    c.rect(6, 16, 9, 22, stone[3])
    c.vline(6, 16, 22, stone[0])
    c.hline(6, 9, 15, stone[5])
    c.rect(21, 16, 25, 22, stone[2])
    c.vline(25, 16, 22, stone[0])
    c.hline(21, 25, 15, stone[4])

    # 3/4 Horizontal Fur Pelt Seat Plane (y=14..19, x=9..21) - wide & unmistakable from above!
    for y in range(14, 20):
        for x in range(9, 22):
            if y == 14 and x in (9, 21):
                c.set(x, y, dwood[1])
                continue
            # Fluffy cream-buff outer fur collar at edges
            if x in (9, 21) or (y == 14 and x in (10, 11, 19, 20)):
                c.set(x, y, cream[5] if x < 16 else cream[4])
                continue
            # Warm amber/chestnut saber-pelt with dark spots/stripes
            spot = ((x * 3 + y * 5) % 9 == 0)
            if spot:
                col = cha[1]
            elif y <= 16 and x < 16:
                col = cha[6] if (x + y) % 2 == 0 else fwood[5]
            elif y <= 18:
                col = cha[5] if (x + y) % 2 == 0 else fwood[4]
            else:
                col = orange[4] if x < 15 else cha[4]
            c.set(x, y, col)

    # Draped Pelt Front Apron hanging over throne seat front (y=20..25, x=10..20)
    for y in range(20, 26):
        xl = 10 + (1 if y >= 23 else 0) + (1 if y == 25 else 0)
        xr = 20 - (1 if y >= 23 else 0) - (1 if y == 25 else 0)
        for x in range(xl, xr + 1):
            if y == 25 or (y == 24 and x in (xl, xr)):
                # Jagged fur-tuft lower tail + claws/trim
                c.set(x, y, cream[4] if x % 2 == 0 else cha[1])
            elif x in (xl, xr):
                c.set(x, y, cha[1] if x == xr else cream[4])
            else:
                spot = ((x + y * 2) % 6 == 0)
                c.set(x, y, dwood[1] if spot else (cha[4] if x < 16 else cha[3]))

    # 6) Sweeping Curved Ivory Mammoth Tusk Armrests (x=4..9 & x=21..27, y=10..21)
    # Left tusk sweeps forward-left and curves up to a sharp ivory tip at (4,10)
    left_tusk = [
        (4, 10, white[6]),
        (3, 11, soil[1]), (4, 11, white[6]), (5, 11, cream[5]),
        (3, 12, soil[1]), (4, 12, cream[6]), (5, 12, cream[4]),
        (4, 13, soil[1]), (5, 13, cream[5]), (6, 13, straw[4]),
        # Red-ochre & rawhide leather band mid-tusk
        (4, 14, wood[0]), (5, 14, brick[4]), (6, 14, brick[3]), (7, 14, wood[2]),
        (5, 15, wood[1]), (6, 15, cream[5]), (7, 15, cream[4]), (8, 15, straw[3]),
        (6, 16, soil[1]), (7, 16, cream[4]), (8, 16, cream[3]), (9, 16, wood[2]),
        (7, 17, soil[1]), (8, 17, straw[3]), (9, 17, wood[1]),
    ]
    for tx, ty, tc in left_tusk:
        c.set(tx, ty, tc)

    # Right tusk sweeps forward-right and curves up to a sharp ivory tip at (27,10)
    right_tusk = [
        (27, 10, white[6]),
        (26, 11, cream[5]), (27, 11, cream[6]), (28, 11, soil[1]),
        (26, 12, cream[4]), (27, 12, cream[5]), (28, 12, soil[1]),
        (25, 13, straw[3]), (26, 13, cream[4]), (27, 13, soil[1]),
        # Red-ochre & rawhide leather band mid-tusk
        (24, 14, wood[2]), (25, 14, brick[4]), (26, 14, brick[2]), (27, 14, wood[0]),
        (23, 15, straw[3]), (24, 15, cream[4]), (25, 15, straw[3]), (26, 15, wood[1]),
        (22, 16, wood[2]), (23, 16, cream[3]), (24, 16, straw[2]), (25, 16, soil[1]),
        (22, 17, wood[1]), (23, 17, straw[2]), (24, 17, soil[1]),
    ]
    for tx, ty, tc in right_tusk:
        c.set(tx, ty, tc)

    return c.save("ph-ogv2-chief-seat.png")


# ---------------------------------------------------------------------------
# 5. ph-ogv2-lava-spire.png (16x32)
# ---------------------------------------------------------------------------
def build_lava_spire() -> Path:
    c = Canvas(16, 32)
    kuro = R["kuro"]
    ink = R["ink"]
    asph = R["asphalt"]
    ibushi = R["ibushi"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    brick = R["brick"]
    rtile = R["rooftile"]

    P = {
        ".": (0, 0, 0, 0),
        "S": ink[0],      # opaque ground shadow
        "s": kuro[0],     # deep volcanic basalt outline (#14121f)
        "1": kuro[1],     # deepest shaded basalt facet
        "2": kuro[2],     # dark vertical basalt column
        "3": kuro[3],     # mid-dark basalt ridge
        "4": kuro[4],     # sunlit 3/4 basalt top facet
        "5": kuro[5],     # bright 3/4 basalt top bevel
        "6": ibushi[5],   # peak sunlit volcanic slate highlight
        "A": asph[2],     # warm-neutral charcoal facet
        "w": brick[1],    # subtle ember-warmed dark basalt
        "W": rtile[2],    # warm crimson-orange glow on adjacent rock
        "g": rtile[3],    # strong orange rim-light on fissure lip
        "R": red[3],      # cooling magma crust
        "O": orange[3],   # molten orange magma
        "M": orange[4],   # hot orange-gold magma
        "Y": yellow[4],   # incandescent yellow magma core
        "H": yellow[5],   # white-hot magma vent highlight (#f8eca0)
    }
    grid = [
        "......ss........",  # 0
        ".....s56ss......",  # 1  jagged top crown ridge
        "....s564Wgs.....",  # 2  sunlit 3/4 beveled summit plane
        "....s4gHYOws....",  # 3  3/4 glowing summit crater vent!
        "...s54WYMO21s...",  # 4  molten vent spilling over crater lip
        "...s43wOMR21s...",  # 5  shaded right facet + warm fissure rim
        "...s32wORw21ss..",  # 6
        "..ss45wMOw121s..",  # 7  secondary left shoulder step begins
        ".s5654gYMw211s..",  # 8  crisp 3/4 sunlit top plane on left basalt column!
        ".s543wOYRw321s..",  # 9
        ".s322wMRw4541ss.",  # 10 right-center stepped basalt column 3/4 top plane!
        ".s221wORg55321s.",  # 11
        ".s21wOMRw33211s.",  # 12
        ".s32gYMOw22112s.",  # 13 main magma fissure widen node
        "s453wOMgW32111s.",  # 14 lower-left basalt ledge 3/4 top bevel
        "s432wORgO21121s.",  # 15 magma fissure forks into two veins!
        "s22wOMwWMOw111ss",  # 16
        "s21gYRw2wOR2111s",  # 17 left & right glowing fissures
        "s11wOww32wOMw21s",  # 18
        "s21wRw453wOYg11s",  # 19 front-center basalt step 3/4 top plane
        "s321w2432wOMw11s",  # 20
        "s4321221wOYMw21s",  # 21 talus boulder left 3/4 top + hot fissure
        "s321112wgMHYg12s",  # 22 glowing lower magma chamber crack!
        "s211343wOMYOw43s",  # 23 right talus rock 3/4 top plane
        "s112432wROYw342s",  # 24
        "ss12211swORw221s",  # 25
        ".s2321sswgOws1ss",  # 26 angular rocky base boulders
        ".ss11ssSSsswssSS",  # 27 ground contact + opaque bottom-right shadow
        "..ssssSSSSssssSS",  # 28
        "....SSSSSSSSSSS.",  # 29
        "......SSSSSSSS..",  # 30
        "................",  # 31
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"Row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("ph-ogv2-lava-spire.png")


# ---------------------------------------------------------------------------
# 6. ph-ogv2-menhir-tall.png (16x48)
# ---------------------------------------------------------------------------
def build_menhir_tall() -> Path:
    c = Canvas(16, 48)
    ink = R["ink"]
    pav = R["pavement"]
    stone = R["stone"]
    conc = R["concrete"]
    flag = R["flagstone"]
    cream = R["cream"]
    moss = R["moss"]
    fol = R["foliage"]
    soil = R["soil"]

    P = {
        ".": (0, 0, 0, 0),
        "S": ink[0],      # opaque ground shadow (#1a1226)
        "p": pav[0],      # outer shadow step (#2a2640)
        "o": stone[0],    # dark stone outline (#2b203f)
        "1": pav[1],      # shaded right 3D side wall deep (#403a56)
        "2": conc[1],     # shaded right 3D side wall mid (#544c68)
        "3": stone[2],    # weathered lower/crevice granite (#6d6363)
        "4": stone[3],    # mid granite front face (#928484)
        "5": stone[4],    # sunlit granite front face (#aa9a94)
        "6": stone[5],    # bright beveled granite (#c4b8ac)
        "7": conc[5],     # 3/4 top face sunlit granite (#cdc8ba)
        "8": conc[6],     # crisp sunlit top bevel / rune catch-light (#e6e2d0)
        "9": cream[5],    # peak rune bevel glint (#f2e8c4)
        "r": stone[1],    # deeply etched tribal rune groove (#4a3a52)
        "f": flag[3],     # base boulder mid-warm stone
        "F": flag[4],     # base boulder sunlit 3/4 top
        "B": flag[5],     # base boulder bright top bevel
        "d": soil[0],     # dark earth/stone base tuck
        "m": moss[0],     # moss outline
        "M": moss[1],     # shaded moss
        "N": moss[2],     # mid moss tuft
        "L": moss[3],     # sunlit moss pad
        "H": moss[4],     # bright moss highlight
        "g": fol[2],      # rich emerald moss accent
    }
    grid = [
        "................",  # 0
        ".....oooooo.....",  # 1  monumental tapered crown
        "....o887776o....",  # 2  3/4 beveled top granite plane begins
        "...o88777762o...",  # 3  broad 3/4 top slab surface (clearly seen from above!)
        "...o877776621o..",  # 4  3/4 top surface + right 3D thickness edge
        "...mHL7766621o..",  # 5  moss cushion spilling onto 3/4 top-left bevel
        "..mHLNg888721o..",  # 6  crisp front bevel lip (888) separating top & front face!
        "..mNgMo5665211o.",  # 7  moss tuft + chipped right shoulder
        "...mMo55554221o.",  # 8
        "...oo655554376o.",  # 9  stepped right shoulder 3/4 ledge (76)!
        "...o65rrrr5421o.",  # 10 Upper Spiral Tribal Rune begins
        "...o6r8889r421o.",  # 11 chiseled groove 'r' + sunlit lower-right bevel '8/9'
        "...o5r8rr8r421o.",  # 12 spiral inner turn!
        "...o5r8r98r421o.",  # 13 spiral center eye
        "...o5r88rr5421o.",  # 14
        "...o55rrr88421o.",  # 15 spiral outer tail bevel
        "...o6558885421o.",  # 16
        "...o5544554321o.",  # 17 natural weathered granite band
        "...o5333454211o.",  # 18 horizontal fracture seam on left
        "...o688554mHLMo.",  # 19 catch-light below crack + right crevice moss tuft!
        "..oo65544mHLNMo.",  # 20 slightly wider lower-mid monolith body
        "..o65r55r4mNMo..",  # 21 tribal chevron divider runes
        "..o658r58r4211o.",  # 22
        "..o554r44r5421o.",  # 23
        "..o55rrrrrr421o.",  # 24 Lower Spiral / Sun-Wheel Tribal Rune
        "..o6r888889r21o.",  # 25
        "..o5r8rrrr8r21o.",  # 26
        "..o5r8r99r8r21o.",  # 27 glowing-bright chiseled granite relief center
        "..o5r8rrrr5421o.",  # 28
        "..o55rrrr88421o.",  # 29
        "..o55488885321o.",  # 30
        "..o54445544321o.",  # 31
        "..o54434443321o.",  # 32 lower weathered stone
        "..o443mHLm3311o.",  # 33 clinging base moss tufts begin
        "..mLMmHLNgm211o.",  # 34
        ".ooNMNgNMm32FBo.",  # 35 back-right packing stone (FB)
        "oBFoMMm3343oFF1o",  # 36 back-left boulder (BF) + right boulder
        "oFF3o43333mHLf1o",  # 37
        "o331oBB6mHLNM3oo",  # 38 front-left boulder (BB6) + lush moss pocket
        "do1ooBFfNMoBB62o",  # 39 front-right boulder (BB62)
        ".ddoBFFf3oBFFf1o",  # 40 front-center wedging stone + 3/4 boulder tops
        "..doff331offf21S",  # 41 shaded boulder bellies + shadow starts
        "..ddo311do3311SS",  # 42
        "...ddoooddoooSSS",  # 43 dark stone/soil base ring + opaque shadow
        ".....dddddddSSSS",  # 44
        "......SSSSSSSSSp",  # 45 bottom-right monument cast shadow
        "........SSSSSSpp",  # 46
        "................",  # 47
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"Row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("ph-ogv2-menhir-tall.png")


def main() -> None:
    outputs = [
        build_stall_fish(),
        build_stall_fruit(),
        build_seaweed(),
        build_chief_seat(),
        build_lava_spire(),
        build_menhir_tall(),
    ]
    for p in outputs:
        print(f"Wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
