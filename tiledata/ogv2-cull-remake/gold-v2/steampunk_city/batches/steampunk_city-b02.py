#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for micro-batch steampunk_city-b02.

Authors 10 distinct Victorian-steampunk sprites in strict 3/4 top-down orthographic
projection using ONLY locked colors from harness/object-gen-v2/palettes/fable-city.json,
binary alpha (0 or 255), and zero pure black (#000000).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "steampunk_city-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Low-level pixel canvas (binary alpha RGBA, no shared box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def span_fill(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. sp-coal-bin (2x1 -> 32x16)
#    무쇠 석탄 통(안이 보인다) — Flared boiler-room cast-iron coal trough with
#    forged side handles, heaped faceted anthracite coal lumps & brass badge.
# ---------------------------------------------------------------------------
def draw_sp_coal_bin() -> None:
    c = Canvas(32, 16)
    kuro, steel, asph, yel, org = R["kuro"], R["steel"], R["asphalt"], R["yellow"], R["orange"]

    # Ground contact shadow (bottom-right offset)
    c.hline(4, 29, 15, kuro[0])
    c.hline(5, 30, 14, kuro[0])

    # Forged cast-iron skid feet (left & right)
    for fx in (5, 6, 7):
        c.px(fx, 14, kuro[2] if fx == 5 else kuro[1])
    for fx in (24, 25, 26):
        c.px(fx, 14, kuro[2] if fx == 24 else kuro[1])

    # Side forged iron carry handles (x=1..2 and x=29..30)
    c.hline(1, 3, 7, steel[3])
    c.px(1, 8, steel[4])
    c.px(1, 9, kuro[2])
    c.hline(1, 3, 10, kuro[0])

    c.hline(28, 30, 7, steel[2])
    c.px(30, 8, kuro[2])
    c.px(30, 9, kuro[1])
    c.hline(28, 30, 10, kuro[0])
    c.px(31, 10, kuro[0])

    # Chamfered octagonal open top iron collar (y=2..7, x=3..28)
    c.hline(5, 26, 2, kuro[1])
    c.px(4, 3, kuro[1])
    c.px(27, 3, kuro[0])
    for y in range(4, 8):
        c.px(3, y, kuro[1])
        c.px(28, y, kuro[0])

    # Rolled iron rim top bevel (lit upper-left)
    c.hline(5, 26, 3, steel[3])
    c.hline(6, 18, 3, steel[4])
    for y in range(4, 7):
        c.px(4, y, steel[4])
        c.px(27, y, steel[2])

    # Deep interior basin shadow before coal lumps
    for y in range(4, 7):
        c.hline(5, 26, y, kuro[0])

    # Heaped anthracite coal chunks peaking at y=1 to break flat top silhouette!
    coal_blobs = [
        (8, 3, 4, 3, asph[3], kuro[2], kuro[0], steel[4]),
        (11, 1, 5, 4, asph[3], kuro[1], kuro[0], steel[5]),
        (16, 2, 5, 4, kuro[3], kuro[1], kuro[0], steel[4]),
        (20, 3, 4, 3, asph[2], kuro[1], kuro[0], steel[3]),
        (6, 4, 4, 3, kuro[3], kuro[1], kuro[0], steel[3]),
        (10, 4, 4, 3, kuro[2], kuro[1], kuro[0], steel[4]),
        (14, 4, 5, 3, kuro[3], asph[1], kuro[0], steel[5]),
        (19, 4, 4, 3, asph[2], kuro[1], kuro[0], steel[3]),
        (23, 4, 3, 3, kuro[2], kuro[0], kuro[0], None),
    ]
    for lx, ly, lw, lh, tc, mc, sc, gl in coal_blobs:
        for dy in range(lh):
            for dx in range(lw):
                if (dx == 0 or dx == lw - 1) and dy == 0 and lw >= 4:
                    continue
                col = tc if (dx < lw - 1 and dy == 0) else (mc if dx < lw - 1 else sc)
                if dy == lh - 1:
                    col = sc
                c.px(lx + dx, ly + dy, col)
        if gl is not None:
            c.px(lx + 1, ly, gl)

    # Small brass coal-scoop handle resting in right side of coal heap
    c.px(25, 1, yel[5])
    c.px(24, 2, yel[4])
    c.px(23, 3, org[3])
    c.px(22, 4, steel[3])

    # Front rolled iron lip (y=7) + brass corner gussets
    c.hline(4, 27, 7, steel[4])
    c.hline(19, 27, 7, steel[3])
    c.px(4, 7, yel[4])
    c.px(5, 7, yel[3])
    c.px(26, 7, yel[3])
    c.px(27, 7, yel[2])

    # Eave shadow under rolled lip (y=8)
    c.hline(4, 27, 8, kuro[0])
    c.px(3, 8, kuro[1])
    c.px(28, 8, kuro[0])

    # Tapered front cast-iron body (y=9..13)
    for y in range(9, 14):
        inset = 1 if y >= 12 else 0
        x0, x1 = 3 + inset, 28 - inset
        c.px(x0, y, kuro[1])
        c.px(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            base = kuro[3] if x < 14 else (kuro[2] if x < 23 else kuro[1])
            if y == 9 and x < 20:
                base = steel[2]
            c.px(x, y, base)

    # Recessed front cast-iron ribs & rivets
    for rx in (8, 12, 19, 23):
        c.vline(rx, 9, 12, kuro[1])
        c.vline(rx + 1, 9, 12, steel[2] if rx < 19 else kuro[3])
    for rvx in (6, 25):
        c.px(rvx, 9, steel[4])
        c.px(rvx, 12, steel[3])

    # Central riveted brass maker's plaque (x=14..17, y=10..11)
    c.hline(14, 17, 10, yel[4])
    c.hline(14, 17, 11, yel[2])
    c.px(15, 10, yel[5])
    c.px(17, 11, org[1])

    # Bottom iron band (y=13)
    c.hline(5, 26, 13, kuro[1])
    c.hline(6, 17, 13, kuro[2])

    c.save("sp-coal-bin")


# ---------------------------------------------------------------------------
# 2. sp-coal-bunker (2x2 -> 32x32)
#    석탄 상자(리벳 철판 통, 위에서 석탄이 보인다) — Heavy riveted steel factory
#    coal bunker with flared top hopper collar, brass-hinged rear lid lip,
#    heaped coal mound, side lifting lugs, front guillotine chute & shovel.
# ---------------------------------------------------------------------------
def draw_sp_coal_bunker() -> None:
    c = Canvas(32, 32)
    kuro, steel, asph, yel, org = R["kuro"], R["steel"], R["asphalt"], R["yellow"], R["orange"]
    wood = R["wood"]

    # Ground contact shadow
    c.hline(3, 30, 30, kuro[0])
    c.hline(5, 30, 29, kuro[0])

    # Propped-up rear hinged iron lid lip along back edge (y=1..3, x=5..26)
    c.hline(6, 25, 1, kuro[1])
    c.hline(5, 26, 2, steel[4])
    c.hline(18, 26, 2, steel[3])
    c.hline(5, 26, 3, kuro[2])
    for hx in (9, 21):
        c.vline(hx, 1, 4, yel[4])
        c.vline(hx + 1, 1, 4, yel[2])
        c.px(hx, 1, yel[5])

    # Flared 3/4 top hopper collar (y=3..12, x=2..29 — 10px visible top!)
    c.hline(3, 28, 3, kuro[1])
    for y in range(4, 12):
        c.px(2, y, kuro[1])
        c.px(3, y, steel[4] if y < 10 else steel[5])
        c.px(28, y, steel[2])
        c.px(29, y, kuro[0])
        c.hline(4, 27, y, kuro[0])

    c.hline(4, 27, 4, kuro[2])

    # Rich mounded heap of faceted anthracite coal swelling up in center (y=2..11)
    bunker_coals = [
        (12, 2, 6, 4, asph[4], kuro[2], kuro[0], steel[5]),
        (7, 4, 6, 4, asph[3], kuro[2], kuro[0], steel[4]),
        (17, 3, 6, 5, kuro[3], kuro[1], kuro[0], steel[5]),
        (5, 6, 5, 4, asph[3], kuro[2], kuro[0], steel[4]),
        (22, 5, 5, 4, kuro[2], kuro[1], kuro[0], steel[3]),
        (4, 8, 5, 3, kuro[3], kuro[1], kuro[0], steel[3]),
        (9, 7, 5, 4, asph[3], kuro[2], kuro[0], steel[4]),
        (14, 6, 6, 5, asph[3], asph[1], kuro[0], steel[5]),
        (19, 7, 5, 4, kuro[3], kuro[1], kuro[0], steel[4]),
        (23, 8, 4, 3, asph[2], kuro[1], kuro[0], None),
    ]
    for lx, ly, lw, lh, tc, mc, sc, gl in bunker_coals:
        for dy in range(lh):
            for dx in range(lw):
                if (dx == 0 or dx == lw - 1) and dy == 0 and lw >= 5:
                    continue
                if lx + dx < 4 or lx + dx > 27 or ly + dy > 11:
                    continue
                col = tc if (dy == 0 and dx < lw - 1) else (mc if dx < lw - 1 and dy < lh - 1 else sc)
                c.px(lx + dx, ly + dy, col)
        if gl is not None:
            c.px(lx + 1, ly + 1, gl)

    # Heavy riveted front flange of flared hopper rim (y=11..12, x=2..29)
    c.hline(3, 28, 11, steel[5])
    c.hline(18, 28, 11, steel[4])
    c.hline(3, 28, 12, steel[3])
    c.hline(20, 28, 12, steel[2])
    c.px(2, 12, kuro[1])
    c.px(29, 12, kuro[0])
    for gx in (3, 4):
        c.px(gx, 4, yel[4])
        c.px(gx, 11, yel[4])
    for gx in (27, 28):
        c.px(gx, 4, yel[3])
        c.px(gx, 11, yel[3])
    for rx in range(7, 26, 4):
        c.px(rx, 11, steel[6])

    # Stepped-in main riveted steel body (x=4..27, y=13..27) so top collar overhangs!
    c.hline(3, 28, 13, kuro[0])
    for y in range(14, 28):
        c.px(4, y, kuro[1])
        c.px(27, y, kuro[0])
        for x in range(5, 27):
            col = steel[2] if x < 12 else (kuro[3] if x < 21 else kuro[2])
            if y == 14 and x < 18:
                col = steel[3]
            c.px(x, y, col)

    # Forged side crane-lifting lugs protruding on left & right walls (y=16..19)
    c.hline(2, 3, 16, steel[4])
    c.px(2, 17, steel[3])
    c.hline(2, 3, 18, kuro[0])
    c.hline(28, 29, 16, steel[2])
    c.px(29, 17, kuro[2])
    c.hline(28, 29, 18, kuro[0])

    # Vertical angle-iron ribs & horizontal riveted plate strap (y=18..19)
    for y in range(14, 28):
        c.px(5, y, steel[3])
        c.px(6, y, kuro[2])
        c.px(25, y, kuro[2])
        c.px(26, y, kuro[1])
    c.hline(5, 26, 18, steel[3])
    c.hline(19, 26, 18, kuro[3])
    c.hline(5, 26, 19, kuro[1])
    for ry in (15, 17, 21, 24, 26):
        c.px(5, ry, steel[5])
        c.px(26, ry, steel[3])
    for rx in (8, 12, 16, 20, 23):
        c.px(rx, 15, steel[4])
        c.px(rx, 18, steel[5] if rx < 18 else steel[3])

    # Protruding front guillotine coal-chute hatch (x=9..22, y=19..29)
    c.hline(9, 22, 19, steel[4])
    c.hline(16, 22, 19, steel[3])
    c.hline(9, 22, 20, kuro[1])
    for y in range(21, 29):
        c.px(9, y, kuro[1])
        c.px(10, y, steel[3])
        c.px(21, y, kuro[2])
        c.px(22, y, kuro[0])
        for x in range(11, 21):
            c.px(x, y, kuro[3] if y < 25 else kuro[0])
    c.hline(11, 20, 25, steel[4])
    # Brass locking handwheel on guillotine hatch (x=14..17, y=21..24)
    c.hline(15, 16, 21, yel[4])
    c.hline(14, 17, 22, yel[3])
    c.px(14, 22, yel[5])
    c.hline(14, 17, 23, yel[2])
    c.hline(15, 16, 24, org[1])
    # Dark coal nuggets visible in open lower scoop trough (y=26..27)
    c.hline(11, 20, 26, kuro[0])
    c.hline(11, 20, 27, asph[2])
    c.px(13, 27, steel[4])
    c.px(17, 27, asph[3])
    c.px(19, 27, steel[3])
    c.hline(9, 22, 28, steel[4])
    c.hline(9, 22, 29, kuro[1])

    # Heavy corner iron legs (y=28..30)
    for lx in (4, 5, 6):
        c.vline(lx, 28, 30, steel[3] if lx == 4 else kuro[1])
    for rx in (25, 26, 27):
        c.vline(rx, 28, 30, kuro[2] if rx == 25 else kuro[0])

    # Small boiler shovel leaning against right side (x=28..30, y=19..29)
    c.px(29, 19, yel[4])     # brass D-handle grip
    c.px(30, 19, yel[3])
    c.vline(29, 20, 25, wood[5])
    c.span_fill(28, 26, 30, 29, steel[3])
    c.vline(28, 26, 28, steel[4])
    c.hline(28, 30, 29, kuro[1])

    # Spilled coal lumps at bottom-left (x=2..4, y=28..30)
    c.px(2, 29, asph[3])
    c.px(3, 28, steel[4])
    c.px(3, 29, kuro[2])
    c.px(2, 30, kuro[0])
    c.px(3, 30, kuro[1])

    c.save("sp-coal-bunker")


# ---------------------------------------------------------------------------
# 3. sp-drafting-table (2x2 -> 32x32)
#    제도대(설계도 — 선만, 글자 없음) — Tilted walnut drafting board on open
#    cast-iron & brass-quadrant trestle legs, blueprint with pure geometric
#    compass/crosshair/triangle linework (ZERO text or digit lookalikes!),
#    horizontal brass T-square & articulated brass gooseneck lamp.
# ---------------------------------------------------------------------------
def draw_sp_drafting_table() -> None:
    c = Canvas(32, 32)
    wood, dwood, cedar = R["wood"], R["darkwood"], R["cedar"]
    blue, white, cwhite = R["blue"], R["white"], R["coolwhite"]
    kuro, steel, yel = R["kuro"], R["steel"], R["yellow"]

    # Ground contact shadow under open trestle legs
    c.hline(4, 10, 30, kuro[0])
    c.hline(22, 29, 30, kuro[0])
    c.hline(7, 27, 29, kuro[0])

    # Open cast-iron & walnut A-frame trestle legs (y=19..30)
    c.hline(6, 25, 20, dwood[1])
    c.hline(6, 25, 21, dwood[0])

    for y in range(19, 30):
        c.px(5, y, dwood[1])
        c.px(6, y, wood[4])
        c.px(7, y, wood[2])
        c.px(8, y, dwood[0])
    c.hline(4, 8, 29, steel[3])
    c.hline(4, 8, 30, kuro[1])

    for y in range(19, 30):
        c.px(23, y, dwood[1])
        c.px(24, y, wood[3])
        c.px(25, y, wood[2])
        c.px(26, y, dwood[0])
    c.hline(23, 27, 29, steel[2])
    c.hline(23, 27, 30, kuro[0])

    # Footrest crossbar + toothed brass tilt-adjuster quadrant arcs
    c.hline(8, 23, 25, wood[4])
    c.hline(8, 23, 26, dwood[2])
    for gx, gy in ((9, 20), (10, 21), (11, 22), (10, 23), (9, 23)):
        c.px(gx, gy, yel[3])
    c.px(9, 22, yel[5])
    for gx, gy in ((22, 20), (21, 21), (20, 22), (21, 23), (22, 23)):
        c.px(gx, gy, yel[2])
    c.px(22, 22, yel[4])

    # Rolled blueprint tube resting on lower rack (x=11..20, y=22..23)
    c.hline(12, 19, 22, blue[4])
    c.hline(12, 19, 23, blue[2])
    c.px(11, 22, cwhite[4])
    c.px(20, 22, blue[1])

    # Tilted Walnut Drafting Board (x=2..29, y=4..18 — 15px deep 3/4 tilted top!)
    c.hline(3, 28, 4, dwood[1])
    for y in range(5, 18):
        c.px(2, y, dwood[1])
        c.px(29, y, dwood[0])
        for x in range(3, 29):
            wcol = cedar[4] if (x + y < 22) else (wood[5] if x < 24 else wood[4])
            c.px(x, y, wcol)

    # Raised front pencil-stop ledge (y=17) & board front thickness (y=18..19)
    c.hline(3, 28, 17, cedar[5])
    c.hline(20, 28, 17, wood[5])
    c.hline(2, 29, 18, wood[2])
    c.hline(3, 28, 19, dwood[0])
    for bx in (3, 4):
        c.px(bx, 5, yel[4])
        c.px(bx, 17, yel[4])
    for bx in (27, 28):
        c.px(bx, 5, yel[3])
        c.px(bx, 17, yel[3])

    # Large Cyanotype Blueprint Sheet pinned on board (x=5..23, y=6..15)
    for y in range(6, 16):
        for x in range(5, 24):
            c.px(x, y, blue[2] if (x + y < 25) else blue[1])
    c.hline(6, 22, 6, blue[3])
    c.hline(6, 22, 15, blue[3])
    c.vline(5, 6, 15, blue[3])
    c.vline(23, 6, 15, blue[3])
    for tx, ty in ((6, 6), (22, 6), (6, 15), (22, 15)):
        c.px(tx, ty, yel[4])

    # Pure geometric line-only engineering schematic (NO text, NO digit-like shapes!):
    # Subtle construction crosshairs + diagonal elevation roof/truss lines & semi-arc
    c.hline(7, 21, 13, blue[4])        # baseline horizon
    c.vline(14, 7, 14, blue[4])        # vertical symmetry axis
    c.line(8, 13, 14, 7, cwhite[5])    # left diagonal truss/gable line
    c.line(14, 7, 20, 13, cwhite[5])   # right diagonal truss/gable line
    c.hline(9, 19, 11, cwhite[4])      # internal chord line
    c.px(14, 7, white[6])              # apex node
    c.px(8, 13, white[6])
    c.px(20, 13, white[6])

    # Horizontal Brass T-Square clamped along left board edge (x=3..18, y=14)
    c.vline(4, 12, 15, yel[4])         # T-head riding left edge of board
    c.hline(5, 17, 14, yel[4])         # horizontal brass straightedge blade
    c.px(5, 14, yel[5])

    # Right-side recessed tool tray with brass compass & ink bottle (x=25..27, y=7..15)
    c.vline(25, 7, 15, dwood[2])
    c.vline(26, 7, 15, dwood[3])
    c.px(26, 8, steel[5])
    c.px(26, 9, kuro[0])
    c.px(26, 12, yel[4])
    c.px(27, 13, steel[4])
    c.px(25, 13, steel[4])

    # Articulated Brass Gooseneck Drafting Lamp clamped to top-left (x=4..10, y=1..5)
    c.px(4, 4, yel[2])
    c.px(4, 3, yel[3])
    c.px(5, 2, yel[4])
    c.px(6, 1, yel[4])
    c.px(7, 1, yel[3])
    c.hline(7, 10, 2, R["teal"][2])
    c.px(8, 2, R["teal"][4])
    c.hline(7, 10, 3, yel[3])
    c.hline(8, 9, 4, yel[5])

    c.save("sp-drafting-table")


# ---------------------------------------------------------------------------
# 4. sp-dresser (2x2 -> 32x32)
#    서랍장(거울 없음, 위에 단지) — Victorian mahogany chest of drawers (NO mirror)
#    with deep 8px 3/4 top slab, lace runner, graceful necked ceramic-and-brass
#    jar on top, fluted pilasters, brass bail pulls & scalloped cabriole feet.
# ---------------------------------------------------------------------------
def draw_sp_dresser() -> None:
    c = Canvas(32, 32)
    wood, dwood, cedar = R["wood"], R["darkwood"], R["cedar"]
    yel, org, teal, cream, aka, kuro = (
        R["yellow"], R["orange"], R["teal"], R["cream"], R["aka"], R["kuro"]
    )

    # Ground contact shadow
    c.hline(3, 29, 30, kuro[0])
    c.hline(4, 8, 29, kuro[0])
    c.hline(24, 29, 29, kuro[0])

    # Deep 3/4 Top Slab of Dresser (x=2..29, y=6..13 — 8px top + bevel!)
    c.hline(3, 28, 6, dwood[1])
    for y in range(7, 13):
        c.px(2, y, dwood[1])
        c.px(29, y, dwood[0])
        for x in range(3, 29):
            col = wood[5] if (x < 18 and y < 11) else (wood[4] if x < 24 else wood[3])
            if y == 7 and x < 20:
                col = cedar[4]
            c.px(x, y, col)

    # Embroidered cream & crimson cloth runner draped over right-center top (x=16..24, y=7..15)
    for y in range(7, 13):
        for x in range(16, 25):
            col = cream[5] if x < 22 else cream[4]
            if x in (16, 24):
                col = aka[4]
            c.px(x, y, col)
    c.hline(16, 24, 13, cream[4])
    c.hline(16, 24, 14, aka[3])
    for fx in range(16, 25, 2):
        c.px(fx, 15, cream[3])

    # Beveled front molding edge of dresser top (y=13..14)
    for x in range(2, 30):
        if 16 <= x <= 24:
            continue
        c.px(x, 13, cedar[5] if x < 16 else wood[5])
    c.px(2, 13, dwood[1])
    c.px(29, 13, dwood[0])
    for x in range(3, 29):
        if not (16 <= x <= 24):
            c.px(x, 14, dwood[1])

    # Small brass trinket box on right cloth runner (x=19..23, y=7..10)
    c.hline(19, 23, 7, yel[4])
    c.hline(19, 23, 8, yel[5])
    c.hline(19, 23, 9, yel[2])
    c.hline(19, 23, 10, org[1])
    c.px(21, 9, yel[4])

    # Graceful Necked Glazed Ceramic & Brass Jar on Top-Left (x=6..15, y=1..11)
    c.hline(7, 15, 11, dwood[2])
    c.px(15, 10, dwood[2])
    # Domed brass finial & lid (y=1..3)
    c.hline(10, 11, 1, yel[5])
    c.hline(8, 13, 2, yel[4])
    c.hline(9, 11, 2, yel[5])
    c.hline(8, 13, 3, yel[3])
    c.px(13, 3, org[1])
    # Constricted ceramic jar neck (y=4, x=9..12) -> flared round shoulder & belly (y=5..10)!
    jar_rows = [
        (4, 9, 12, [teal[3], teal[5], teal[3], teal[1]]),
        (5, 7, 14, [teal[2], teal[4], teal[5], R["white"][6], teal[4], teal[3], teal[2], teal[0]]),
        (6, 6, 15, [teal[1], teal[4], teal[5], R["white"][5], teal[4], teal[3], teal[3], teal[2], teal[1], teal[0]]),
        (7, 6, 15, [teal[1], teal[3], teal[4], teal[5], teal[4], teal[3], teal[2], teal[2], teal[1], teal[0]]),
        (8, 6, 15, [teal[0], yel[3], yel[4], yel[5], yel[4], yel[3], yel[3], yel[2], org[1], kuro[0]]),
        (9, 7, 14, [teal[1], teal[3], teal[4], teal[3], teal[2], teal[2], teal[1], teal[0]]),
        (10, 8, 13, [yel[2], yel[4], yel[3], yel[3], yel[2], org[1]]),
    ]
    for ry, x0, x1, cols in jar_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            c.px(x, ry, cols[i])

    # Main Chest Body with Fluted Corner Pilasters (x=3..28, y=15..27)
    for y in range(15, 28):
        c.px(3, y, dwood[0])
        c.px(4, y, wood[4])
        c.px(5, y, dwood[2])
        c.px(26, y, dwood[2])
        c.px(27, y, wood[2])
        c.px(28, y, dwood[0])
        for x in range(6, 26):
            c.px(x, y, dwood[3])
    c.px(4, 15, yel[4])
    c.px(27, 15, yel[3])
    c.px(4, 27, yel[3])
    c.px(27, 27, yel[2])

    # Top row: Two side-by-side small drawers (x=6..15 and x=16..25, y=15..18)
    for dx0, dx1 in ((6, 15), (16, 25)):
        c.hline(dx0, dx1, 15, wood[4])
        for y in range(16, 18):
            c.hline(dx0 + 1, dx1 - 1, y, wood[3] if dx0 == 6 else dwood[4])
        c.hline(dx0, dx1, 18, dwood[1])
        c.vline(dx0, 15, 18, wood[4] if dx0 == 6 else wood[3])
        c.vline(dx1, 15, 18, dwood[1])
        kx = (dx0 + dx1) // 2
        c.px(kx, 16, yel[5])
        c.px(kx + 1, 16, yel[3])
        c.px(kx, 17, org[2])

    # Middle & Bottom wide drawers (y=19..22 and y=23..26, x=6..25)
    for dy0, dy1 in ((19, 22), (23, 26)):
        c.hline(6, 25, dy0, wood[4])
        for y in range(dy0 + 1, dy1):
            for x in range(7, 25):
                c.px(x, y, wood[3] if x < 17 else dwood[4])
        c.hline(6, 25, dy1, dwood[1])
        c.vline(6, dy0, dy1, wood[4])
        c.vline(25, dy0, dy1, dwood[1])
        c.px(15, dy0 + 1, yel[4])
        c.px(16, dy0 + 1, yel[3])
        for px_pull in (9, 21):
            c.px(px_pull, dy0 + 1, yel[5])
            c.px(px_pull + 1, dy0 + 1, yel[3])
            c.hline(px_pull, px_pull + 1, dy0 + 2, yel[4])

    # Carved Victorian Scalloped Apron & Cabriole Bracket Feet (y=27..30)
    c.hline(3, 28, 27, wood[3])
    c.px(3, 27, dwood[0])
    c.px(28, 27, dwood[0])
    c.hline(3, 8, 28, wood[3])
    c.hline(3, 6, 29, wood[4])
    c.hline(3, 5, 30, dwood[2])
    c.px(3, 28, dwood[0])
    c.px(3, 29, dwood[0])
    c.hline(9, 22, 28, dwood[1])
    c.hline(14, 17, 28, yel[3])
    c.hline(23, 28, 28, dwood[4])
    c.hline(25, 28, 29, dwood[3])
    c.hline(26, 28, 30, dwood[1])
    c.px(28, 28, dwood[0])
    c.px(28, 29, dwood[0])

    c.save("sp-dresser")


# ---------------------------------------------------------------------------
# 5. sp-dynamo (2x2 -> 32x32)
#    발전기(구리 코일 드럼 + 무쇠 받침 상자) — Industrial electrical dynamo
#    with wound copper armature drum inside cast-iron magnetic pole shoes,
#    3/4 elliptical drive pulley wheel, brass commutator, porcelain insulators,
#    copper cable conduit & analog voltmeter on bolted cast-iron base box.
# ---------------------------------------------------------------------------
def draw_sp_dynamo() -> None:
    c = Canvas(32, 32)
    kuro, steel, yel, org, roof = R["kuro"], R["steel"], R["yellow"], R["orange"], R["rooftile"]
    glass, cream, red = R["glass"], R["cream"], R["red"]

    # Ground contact shadow
    c.hline(3, 30, 30, kuro[0])
    c.hline(4, 30, 29, kuro[0])

    # Lower Cast-Iron Bedplate Box (x=3..28, y=17..29)
    c.hline(4, 27, 17, kuro[1])
    for y in range(18, 21):
        c.px(3, y, kuro[1])
        c.px(28, y, kuro[0])
        for x in range(4, 28):
            c.px(x, y, steel[4] if (y == 18 and x < 20) else (steel[3] if x < 18 else steel[2]))
    c.hline(3, 28, 21, steel[5])
    c.hline(19, 28, 21, steel[3])
    c.px(3, 21, kuro[1])
    c.px(28, 21, kuro[0])
    c.hline(3, 28, 22, kuro[0])

    # Front cast-iron housing face (y=23..28)
    for y in range(23, 29):
        c.px(3, y, kuro[1])
        c.px(4, y, steel[2])
        c.px(27, y, kuro[1])
        c.px(28, y, kuro[0])
        for x in range(5, 27):
            c.px(x, y, kuro[3] if x < 17 else kuro[2])

    # Flared bolted anchor feet at bottom corners (x=2..6, x=25..29, y=28..30)
    c.hline(2, 6, 28, steel[3])
    c.hline(2, 6, 29, kuro[2])
    c.px(3, 28, yel[4])
    c.hline(25, 29, 28, steel[2])
    c.hline(25, 29, 29, kuro[1])
    c.px(27, 28, yel[3])

    # Round analog voltmeter gauge (x=6..10, y=23..27)
    for gy in range(23, 28):
        for gx in range(6, 11):
            if (gx in (6, 10)) and (gy in (23, 27)):
                continue
            if gx in (6, 10) or gy in (23, 27):
                c.px(gx, gy, yel[3] if gx + gy < 33 else yel[2])
            else:
                c.px(gx, gy, cream[5])
    c.px(8, 25, red[3])
    c.px(9, 24, red[2])

    # Cast-iron ventilation louvers (x=13..19, y=24..27)
    for ly in (24, 26):
        c.hline(13, 19, ly, kuro[0])
        c.hline(13, 19, ly + 1, steel[2])

    # Copper knife-switch & terminal block (x=22..25, y=24..27)
    c.span_fill(22, 24, 25, 27, kuro[1])
    c.vline(23, 24, 26, org[4])
    c.vline(24, 24, 26, yel[4])
    c.px(23, 27, red[3])

    # Left Spoked Cast-Iron Belt Pulley Wheel (3/4 foreshortened ellipse x=1..5, y=6..17)
    c.hline(2, 4, 6, steel[5])
    for y in range(7, 17):
        c.px(1, y, steel[4] if y < 13 else kuro[2])
        c.px(2, y, steel[5] if y < 11 else steel[3])
        c.px(3, y, yel[4] if y in (11, 12) else (steel[3] if y in (7, 16) else kuro[0]))
        c.px(4, y, kuro[3] if y < 12 else kuro[1])
    c.hline(2, 4, 17, kuro[0])

    # Left shaft bearing pedestal (x=5..7, y=10..19) + glass/brass drip oiler
    for y in range(10, 19):
        c.px(5, y, steel[3])
        c.px(6, y, kuro[3])
        c.px(7, y, kuro[1])
    c.px(6, 8, yel[4])
    c.px(6, 9, glass[5])

    # Top forged iron lifting ring on dynamo yoke (x=14..16, y=2..3)
    c.hline(14, 16, 2, steel[4])
    c.px(14, 3, steel[5])
    c.px(16, 3, kuro[2])

    # Cylindrical Wound Copper Coil Drum (x=8..22, y=5..17)
    drum_profile = [
        (5, 10, 20, org[2]),
        (6, 9, 21, org[4]),
        (7, 8, 22, org[5]),
        (8, 8, 22, yel[4]),
        (9, 8, 22, org[4]),
        (10, 8, 22, org[3]),
        (11, 8, 22, roof[4]),
        (12, 8, 22, org[2]),
        (13, 8, 22, roof[3]),
        (14, 8, 22, org[1]),
        (15, 9, 21, org[1]),
        (16, 9, 21, org[0]),
        (17, 10, 20, kuro[0]),
    ]
    for ry, x0, x1, row_col in drum_profile:
        for x in range(x0, x1 + 1):
            col = row_col
            if (x % 2 == 0) and 6 < ry < 15:
                if row_col == org[5]:
                    col = org[4]
                elif row_col == org[3]:
                    col = roof[3]
                elif row_col == org[2]:
                    col = org[1]
            if x == x0:
                col = org[2] if ry < 11 else org[0]
            elif x == x1:
                col = org[1] if ry < 11 else kuro[0]
            c.px(x, ry, col)

    # Curved cast-iron magnetic pole shoe arch & brass retention bands
    c.hline(12, 18, 4, steel[4])
    c.hline(11, 19, 5, steel[3])
    c.hline(11, 19, 17, kuro[2])
    c.hline(12, 18, 18, kuro[0])
    for rx in (8, 22):
        c.vline(rx, 6, 16, steel[3] if rx == 8 else kuro[2])
    for bx in (12, 18):
        for y in range(5, 17):
            bcol = yel[5] if y in (7, 8) else (yel[3] if y < 12 else (yel[2] if y < 15 else org[1]))
            c.px(bx, y, bcol)

    # Right end: Segmented Brass Commutator + Brush Rigging + Porcelain Insulators (x=23..29)
    for y in range(8, 16):
        col = yel[5] if y == 9 else (yel[4] if y < 12 else (yel[2] if y < 14 else org[1]))
        c.hline(23, 26, y, col)
        c.px(24, y, org[2] if y >= 11 else yel[3])
    for y in range(10, 19):
        c.px(27, y, steel[3])
        c.px(28, y, kuro[2])
        c.px(29, y, kuro[0])
    # Curved copper power cable routing from brush holder down to base switch (x=29..30, y=14..24)
    c.px(29, 14, org[4])
    c.vline(30, 15, 23, org[3])
    c.px(29, 24, org[2])

    # Twin ribbed porcelain high-voltage terminal insulators on top-right (x=24, 27, y=3..7)
    for ix in (24, 27):
        c.px(ix, 3, yel[5])
        c.px(ix, 4, glass[6])
        c.px(ix + 1, 4, glass[4])
        c.px(ix, 5, glass[3])
        c.px(ix, 6, glass[5])
        c.px(ix + 1, 6, glass[3])
        c.px(ix, 7, yel[3])

    c.save("sp-dynamo")


# ---------------------------------------------------------------------------
# 6. sp-engine (4x3 -> 64x48)
#    세운 실린더 증기 기관(받침대 + 뚜껑이 보이는 실린더 + 크로스헤드 + 누운 플라이휠)
#    Refined silhouette separation: spinning brass Watt flyball governor stands
#    cleanly in dark silhouette above center gearbox while copper steam pipe
#    routes cleanly below it, and the horizontal spoked flywheel shows crisp
#    3/4 elliptical spokes + 4px rim depth.
# ---------------------------------------------------------------------------
def draw_sp_engine() -> None:
    c = Canvas(64, 48)
    kuro, steel, yel, org, roof = R["kuro"], R["steel"], R["yellow"], R["orange"], R["rooftile"]
    wood, dwood, cream, red, white = R["wood"], R["darkwood"], R["cream"], R["red"], R["white"]

    # 1) Ground contact shadow (y=44..46)
    c.hline(4, 61, 46, kuro[0])
    c.hline(3, 62, 45, kuro[0])
    c.hline(5, 62, 44, kuro[0])

    # 2) Heavy Stepped Cast-Iron Engine Bedplate (x=3..60, y=28..45)
    c.hline(5, 58, 28, kuro[1])
    for y in range(29, 35):
        inset = 1 if y == 29 else 0
        x0, x1 = 3 + inset, 60 - inset
        c.px(x0, y, kuro[1])
        c.px(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            col = steel[3] if (y <= 31 and x < 42) else (kuro[4] if x < 48 else kuro[3])
            if y == 29 and x < 38:
                col = steel[4]
            c.px(x, y, col)

    c.span_fill(7, 30, 23, 33, kuro[1])
    c.hline(7, 23, 30, kuro[0])
    c.span_fill(35, 29, 58, 33, kuro[0])

    c.hline(3, 60, 35, steel[5])
    c.hline(40, 60, 35, steel[3])
    c.px(3, 35, kuro[1])
    c.px(60, 35, kuro[0])
    c.hline(3, 60, 36, kuro[0])

    for y in range(37, 44):
        c.px(3, y, kuro[1])
        c.px(4, y, steel[2])
        c.px(59, y, kuro[1])
        c.px(60, y, kuro[0])
        for x in range(5, 59):
            c.px(x, y, kuro[3] if x < 38 else kuro[2])

    for bx0, bx1 in ((7, 22), (25, 36), (39, 56)):
        c.hline(bx0, bx1, 38, kuro[0])
        c.hline(bx0, bx1, 42, steel[2])
        c.vline(bx0, 38, 42, kuro[0])
        c.vline(bx1, 38, 42, steel[2])
        for y in range(39, 42):
            c.hline(bx0 + 1, bx1 - 1, y, kuro[2] if bx0 < 39 else kuro[1])
    c.span_fill(28, 39, 33, 41, yel[3])
    c.hline(28, 32, 39, yel[5])
    c.hline(28, 33, 41, org[1])

    for fx0, fx1 in ((2, 8), (20, 26), (35, 41), (54, 60)):
        c.hline(fx0, fx1, 43, steel[3])
        c.hline(fx0, fx1, 44, kuro[2])
        c.hline(fx0, fx1, 45, kuro[0])
        c.px(fx0 + 2, 43, yel[4])
        c.px(fx1 - 2, 43, yel[3])

    # 3) Right Section: Horizontally-Mounted Spoked Flywheel ("누운 플라이휠")
    #    Smooth 2D vertical extrusion of ellipse (cx=47.5, cy=23.5, rx=12.0, ry=6.8, depth=4px)
    cx_fw, cy_fw, rx_fw, ry_fw = 47.5, 23.5, 12.0, 6.8
    for y in range(16, 36):
        for x in range(35, 61):
            dx = (x - cx_fw) / rx_fw
            # Check if on top elliptical face
            dy_top = (y - cy_fw) / ry_fw
            d2_top = dx * dx + dy_top * dy_top
            if d2_top <= 1.02:
                if d2_top >= 0.60:
                    if d2_top >= 0.89:
                        col = kuro[1] if dx < 0 else kuro[0]
                    elif dx + dy_top < -0.3:
                        col = steel[6]
                    elif dx + dy_top < 0.30:
                        col = steel[5]
                    elif dx < 0.5:
                        col = steel[4]
                    else:
                        col = steel[3]
                    c.px(x, y, col)
                else:
                    c.px(x, y, kuro[0])
            elif y > cy_fw and abs(dx) <= 1.0:
                # Check if inside 4px vertical extruded front rim skirt
                y_edge = cy_fw + ry_fw * math.sqrt(max(0.0, 1.0 - dx * dx))
                if y_edge < y <= y_edge + 4.2:
                    if y > y_edge + 3.2 or abs(dx) > 0.94:
                        rcol = kuro[0]
                    elif dx < -0.35:
                        rcol = steel[3]
                    elif dx < 0.25:
                        rcol = steel[2]
                    else:
                        rcol = kuro[2] if dx < 0.7 else kuro[1]
                    if x % 2 == 0 and (y_edge + 1.2 < y < y_edge + 2.6):
                        rcol = kuro[1] if dx < 0.25 else kuro[0]
                    c.px(x, y, rcol)

    # 6 radial spokes inside the horizontal flywheel ellipse
    for angle_deg in (20, 80, 140, 200, 260, 320):
        rad = math.radians(angle_deg)
        tx = int(round(cx_fw + math.cos(rad) * (rx_fw * 0.76)))
        ty = int(round(cy_fw + math.sin(rad) * (ry_fw * 0.76)))
        c.line(int(cx_fw), int(cy_fw), tx, ty, steel[4] if angle_deg in (140, 200, 260) else steel[3])
        c.line(int(cx_fw) + 1, int(cy_fw), tx, ty, kuro[3])

    # Vertical flywheel main axle & gleaming central brass hub (x=45..50, y=20..32)
    c.vline(47, 24, 32, steel[3])
    c.vline(48, 24, 32, kuro[2])
    for hy in range(21, 25):
        for hx in range(45, 51):
            if (hx in (45, 50)) and (hy in (21, 24)):
                continue
            c.px(hx, hy, yel[5] if (hx < 48 and hy <= 22) else (yel[3] if hx < 49 else org[2]))
    c.px(47, 20, yel[5])
    c.px(48, 20, yel[4])

    # Horizontal eccentric crank arm connecting flywheel hub to center bevel-gear box
    c.hline(33, 45, 22, steel[5])
    c.hline(33, 45, 23, steel[3])
    c.hline(33, 44, 24, kuro[1])
    c.px(43, 22, yel[5])

    # 4) Left Section: A-Frame Columns, Crosshead & Vertical Cylinder with Elliptical Lid!
    for y in range(20, 34):
        lean = (y - 20) // 6
        lx = 8 - lean
        rx = 21 + lean
        c.px(lx, y, kuro[1])
        c.px(lx + 1, y, steel[4])
        c.px(lx + 2, y, kuro[3])
        c.px(rx - 1, y, steel[2])
        c.px(rx, y, kuro[2])
        c.px(rx + 1, y, kuro[0])

    c.vline(12, 20, 31, steel[3])
    c.vline(18, 20, 31, kuro[2])
    c.vline(14, 19, 24, steel[4])
    c.vline(15, 19, 24, steel[6])
    c.vline(16, 19, 24, steel[2])
    c.hline(13, 17, 19, yel[4])
    c.hline(13, 17, 20, yel[2])
    # Sliding Crosshead Block
    c.span_fill(12, 24, 18, 27, yel[3])
    c.hline(12, 17, 24, yel[5])
    c.span_fill(14, 25, 16, 26, steel[5])
    c.px(15, 25, white[6])
    c.vline(14, 27, 31, steel[3])
    c.vline(15, 27, 31, steel[5])
    c.vline(16, 27, 31, kuro[2])
    c.span_fill(13, 30, 17, 32, yel[3])
    c.hline(18, 28, 30, steel[4])
    c.hline(18, 28, 31, kuro[2])

    # Vertical Steam Cylinder Barrel (x=7..23, y=6..19)
    for y in range(7, 19):
        c.px(7, y, dwood[0])
        c.px(23, y, kuro[0])
        for x in range(8, 23):
            if x < 11:
                col = wood[4]
            elif x < 14:
                col = wood[6]
            elif x < 18:
                col = wood[4]
            elif x < 21:
                col = wood[2]
            else:
                col = dwood[1]
            c.px(x, y, col)

    for hy_base in (10, 14, 18):
        for x in range(8, 23):
            curve = 1 if 11 <= x <= 19 else 0
            hy = hy_base + curve
            bcol = yel[5] if 10 <= x <= 14 else (yel[4] if x < 18 else (yel[2] if x < 21 else org[1]))
            c.px(x, hy, bcol)
    c.hline(7, 23, 19, steel[3])
    c.hline(16, 23, 19, kuro[2])

    # Prominent 3/4 Elliptical Bolted Cylinder Head Lid (cx=15, cy=6, rx=8.5, ry=3.2)
    cx_cyl, cy_cyl, rx_cyl, ry_cyl = 15.0, 6.0, 8.5, 3.2
    for y in range(2, 11):
        for x in range(6, 25):
            dx = (x - cx_cyl) / rx_cyl
            dy = (y - cy_cyl) / ry_cyl
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.80:
                    col = kuro[1] if dx + dy < 0 else kuro[0]
                elif dx + dy < -0.35:
                    col = steel[6]
                elif dx + dy < 0.25:
                    col = steel[5]
                elif dx < 0.55:
                    col = steel[4]
                else:
                    col = steel[3]
                c.px(x, y, col)
    for x in range(7, 24):
        dx = (x - cx_cyl) / rx_cyl
        if abs(dx) <= 0.96:
            yf = int(round(cy_cyl + ry_cyl * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.px(x, yf, steel[3] if dx < 0.2 else kuro[2])
            c.px(x, yf + 1, kuro[1] if dx < 0.2 else kuro[0])
    for bx, by in ((9, 5), (12, 4), (18, 4), (21, 5), (9, 7), (12, 8), (18, 8), (21, 7)):
        c.px(bx, by, steel[6] if bx < 18 else steel[4])
    c.hline(14, 16, 5, yel[3])
    c.hline(14, 16, 4, yel[5])
    c.px(15, 3, yel[4])
    c.px(15, 2, yel[5])
    c.px(13, 1, white[5])
    c.px(12, 1, white[4])

    # Side Valve Chest attached to right of cylinder (x=23..26, y=9..18)
    c.span_fill(23, 9, 26, 17, steel[3])
    c.hline(23, 26, 9, steel[5])
    c.vline(26, 9, 17, kuro[1])
    c.vline(24, 18, 29, steel[4])

    # 5) Center Section: Copper Steam Pipe routed cleanly at y=16..18, leaving
    #    Watt Flyball Governor (y=4..15) in crystal-clear open silhouette!
    for px_x in range(26, 39):
        c.px(px_x, 16, org[5] if px_x < 35 else org[4])
        c.px(px_x, 17, org[3])
        c.px(px_x, 18, roof[2])
    for y in range(17, 29):
        c.px(37, y, org[4])
        c.px(38, y, org[3])
        c.px(39, y, roof[2])
    for fy in (20, 26):
        c.hline(36, 40, fy, yel[4])

    # Cast-iron bevel-gear housing (x=28..35, y=21..33)
    c.hline(29, 34, 21, steel[5])
    c.span_fill(28, 22, 35, 32, kuro[3])
    c.vline(28, 22, 32, steel[3])
    c.vline(35, 22, 32, kuro[1])
    c.span_fill(30, 24, 33, 28, kuro[0])
    c.px(30, 25, yel[4])
    c.px(31, 26, yel[5])
    c.px(32, 25, yel[3])
    c.px(32, 27, yel[4])

    # Spinning Brass Watt Flyball Governor cleanly isolated in upper center (x=27..36, y=4..20)!
    c.vline(31, 5, 20, steel[4])
    c.vline(32, 5, 20, kuro[2])
    c.hline(30, 33, 4, yel[5])
    c.hline(30, 33, 5, yel[3])
    c.line(31, 6, 28, 10, steel[5])
    c.line(32, 6, 35, 10, steel[4])
    c.line(28, 11, 31, 14, steel[4])
    c.line(35, 11, 32, 14, kuro[3])
    # Twin gleaming brass flyballs (x=26..28 & x=35..37, y=9..11)
    for bx0 in (26, 35):
        c.span_fill(bx0, 9, bx0 + 2, 11, yel[3])
        c.px(bx0, 9, yel[5])
        c.px(bx0 + 1, 9, yel[4])
        c.px(bx0 + 2, 11, org[1])

    # Round Cream-Dial Steam Pressure Gauge mounted at x=39..44, y=8..13 above pipe elbow
    c.vline(41, 13, 17, yel[3])
    c.hline(38, 41, 17, org[4])
    for gy in range(7, 13):
        for gx in range(39, 45):
            if (gx in (39, 44)) and (gy in (7, 12)):
                continue
            if gx in (39, 44) or gy in (7, 12):
                c.px(gx, gy, yel[4] if gx + gy < 49 else yel[2])
            else:
                c.px(gx, gy, cream[6] if gx < 42 else cream[4])
    c.px(41, 10, red[3])
    c.px(42, 9, red[2])

    c.save("sp-engine")


# ---------------------------------------------------------------------------
# 7. sp-fireplace (3x2 -> 48x32)
#    벽난로(돌 벽난로 + 넓은 선반 + 화덕 바닥 + 불) — Victorian tavern cut-stone
#    fireplace with deep 7px 3/4 walnut mantelpiece shelf, riveted cast-iron
#    firebox arch + brass keystone plaque, fire-poker stand, projecting stone
#    hearth floor & roaring multi-layer fire.
# ---------------------------------------------------------------------------
def draw_sp_fireplace() -> None:
    c = Canvas(48, 32)
    stone, pave = R["stone"], R["pavement"]
    wood, dwood, cedar = R["wood"], R["darkwood"], R["cedar"]
    kuro, steel, yel, org, red, cream = (
        R["kuro"], R["steel"], R["yellow"], R["orange"], R["red"], R["cream"]
    )

    # Ground contact shadow
    c.hline(2, 46, 31, kuro[0])
    c.px(46, 30, kuro[0])
    c.px(46, 29, kuro[0])

    # 1) Wide 3/4 Walnut & Brass Mantelpiece Shelf (x=2..45, y=3..10 — 6px top + 2px front!)
    c.hline(3, 44, 3, dwood[1])
    for y in range(4, 9):
        c.px(2, y, dwood[1])
        c.px(45, y, dwood[0])
        for x in range(3, 45):
            col = wood[5] if (x < 30 and y < 7) else (wood[4] if x < 38 else wood[3])
            if y == 4 and x < 32:
                col = cedar[4]
            if y == 6 and x in (11, 12, 29, 30):
                col = wood[3]
            c.px(x, y, col)

    c.hline(2, 45, 9, cedar[5])
    c.hline(34, 45, 9, wood[5])
    c.px(2, 9, dwood[1])
    c.px(45, 9, dwood[0])
    c.hline(2, 45, 10, wood[2])
    for bx in (3, 4, 43, 44):
        c.px(bx, 9, yel[4] if bx < 10 else yel[3])
        c.px(bx, 10, yel[2])
    c.hline(20, 27, 10, yel[3])
    c.hline(3, 44, 11, kuro[0])

    # Compact mantel accents (leaving wide 3/4 shelf plane unmistakably readable)
    c.hline(7, 8, 5, yel[3])
    c.px(7, 4, yel[4])
    c.px(7, 3, cream[5])
    c.px(7, 2, cream[6])
    c.px(7, 1, yel[5])

    c.span_fill(35, 2, 39, 6, dwood[3])
    c.hline(36, 38, 1, yel[4])
    c.span_fill(36, 3, 38, 5, cream[5])
    c.px(37, 4, red[3])
    c.hline(35, 39, 6, yel[3])

    # 2) Dressed Cut-Stone Masonry Piers & Chimney Breast (x=4..43, y=12..26)
    for y in range(12, 27):
        c.px(4, y, stone[0])
        c.px(43, y, kuro[0])
        for x in range(5, 43):
            # Subtle varied ashlar stone tone blocks
            alt = ((x // 8) + (y // 4)) % 2 == 0
            if x < 16:
                base = stone[4] if alt else pave[4]
            elif x < 34:
                base = stone[3]
            else:
                base = stone[2] if alt else pave[2]
            c.px(x, y, base)

    for cy_line in (15, 19, 23):
        c.hline(5, 42, cy_line, stone[1])
        c.hline(5, 30, cy_line + 1, stone[5] if cy_line < 23 else stone[4])
    for row_idx, (y0, y1) in enumerate(((12, 14), (16, 18), (20, 22), (24, 26))):
        offset = 4 if (row_idx % 2 == 1) else 0
        for vx in range(9 + offset, 41, 8):
            c.vline(vx, y0, y1, stone[1])
            if vx + 1 < 42:
                c.vline(vx + 1, y0, y1, stone[5] if vx < 24 else stone[3])

    c.span_fill(5, 12, 8, 13, dwood[3])
    c.px(6, 12, yel[3])
    c.span_fill(39, 12, 42, 13, dwood[2])
    c.px(40, 12, yel[2])

    # 3) Riveted Cast-Iron Firebox Surround & Embossed Brass Keystone (x=13..34, y=12..26)
    c.hline(14, 33, 13, steel[4])
    c.hline(13, 34, 14, steel[3])
    # Central brass keystone escutcheon above arch (x=22..25, y=12..14)
    c.span_fill(22, 12, 25, 14, yel[3])
    c.hline(22, 24, 12, yel[5])
    for y in range(15, 27):
        c.px(13, y, steel[3])
        c.px(14, y, kuro[2])
        c.px(33, y, kuro[2])
        c.px(34, y, kuro[0])
    for rx in (15, 19, 28, 32):
        c.px(rx, 14, yel[4])
    for ry in (17, 21, 25):
        c.px(13, ry, yel[4])
        c.px(33, ry, yel[3])

    # 4) Deep Firebox Interior, Grate, Charred Logs & Roaring Fire (x=15..32, y=15..26)
    for y in range(15, 27):
        for x in range(15, 33):
            fcol = kuro[0] if y < 19 else (dwood[1] if (x + y) % 3 != 0 else dwood[2])
            c.px(x, y, fcol)
    for y in range(16, 26):
        c.px(15, y, org[1] if y > 19 else dwood[2])
        c.px(32, y, dwood[1])

    c.hline(17, 30, 25, red[2])
    c.hline(18, 29, 24, red[3])
    c.hline(17, 29, 23, dwood[2])
    c.px(19, 23, red[4])
    c.px(23, 23, org[4])
    c.px(27, 23, red[3])

    flame_rows = [
        (16, [(23, red[3])]),
        (17, [(22, red[3]), (23, org[4]), (26, red[3])]),
        (18, [(20, red[3]), (22, org[4]), (23, yel[4]), (24, org[3]), (26, org[4])]),
        (19, [(19, red[3]), (20, org[4]), (22, org[5]), (23, yel[5]), (24, org[4]), (26, yel[4]), (27, org[3])]),
        (20, [(18, red[3]), (19, org[4]), (20, yel[4]), (21, org[5]), (22, yel[5]), (23, cream[6]), (24, yel[5]), (25, org[4]), (26, yel[4]), (27, org[4]), (28, red[3])]),
        (21, [(18, org[3]), (19, org[5]), (20, yel[5]), (21, yel[5]), (22, cream[6]), (23, cream[6]), (24, yel[5]), (25, yel[4]), (26, org[5]), (27, org[4]), (28, red[3])]),
        (22, [(18, red[4]), (19, org[4]), (20, yel[4]), (21, yel[5]), (22, yel[5]), (23, cream[6]), (24, yel[5]), (25, org[5]), (26, yel[4]), (27, org[3]), (28, red[3])]),
    ]
    for fy, pts in flame_rows:
        for fx, fcol in pts:
            c.px(fx, fy, fcol)

    for gx in (19, 22, 25, 28):
        c.vline(gx, 23, 25, kuro[1])
    c.hline(17, 30, 24, kuro[1])
    for ax in (17, 30):
        c.px(ax, 22, yel[5])
        c.px(ax, 23, yel[3])
        c.vline(ax, 24, 26, kuro[2])

    # 5) Projecting 3/4 Stone Hearth Floor Slab (x=2..45, y=26..30)
    for y in range(26, 29):
        c.px(2, y, stone[1])
        c.px(45, y, kuro[0])
        for x in range(3, 45):
            if 16 <= x <= 31 and y <= 27:
                col = R["rooftile"][6] if (20 <= x <= 27 and y == 26) else stone[5]
            elif 14 <= x <= 33:
                col = stone[5]
            else:
                col = stone[4] if x < 24 else stone[3]
            if x in (11, 20, 28, 36):
                col = stone[2]
            c.px(x, y, col)

    c.hline(2, 45, 29, stone[3])
    c.hline(3, 28, 29, stone[4])
    c.hline(2, 45, 30, stone[1])
    c.px(2, 29, stone[1])
    c.px(45, 29, kuro[0])
    c.px(45, 30, kuro[0])

    # Brass-handled wrought-iron fire poker & tool stand standing on right hearth (x=38..40, y=17..27)
    c.px(39, 17, yel[5])
    c.px(39, 18, yel[3])
    c.vline(39, 19, 26, kuro[1])
    c.hline(38, 40, 27, yel[3])

    c.save("sp-fireplace")


# ---------------------------------------------------------------------------
# 8. sp-fountain (3x2 -> 48x32)
#    광장 분수(둥근 돌 수반 + 놋쇠 증기 꼭지) — Smooth 2D-extruded circular 3/4
#    cut-stone plaza fountain basin (zero jagged side steps!) filled with
#    rippling turquoise water and a central riveted brass steam-spigot column.
# ---------------------------------------------------------------------------
def draw_sp_fountain() -> None:
    c = Canvas(48, 32)
    stone, conc = R["stone"], R["concrete"]
    glass, teal, white = R["glass"], R["teal"], R["white"]
    yel, org, kuro, steel = R["yellow"], R["orange"], R["kuro"], R["steel"]

    cx, cy = 23.5, 16.0
    rx_out, ry_out = 20.5, 9.2
    rx_in, ry_in = 16.5, 6.6
    wall_h = 5.2

    # 1) Smooth 2D-extruded ground contact shadow ellipse shifted (+1.2, +wall_h + 1.0)
    for y in range(18, 32):
        for x in range(3, 46):
            dx_s = (x - (cx + 1.0)) / (rx_out + 0.5)
            dy_s = (y - (cy + wall_h + 0.8)) / ry_out
            if dx_s * dx_s + dy_s * dy_s <= 1.0:
                c.px(x, y, kuro[0])

    # 2) Smooth 2D-extruded Cylindrical Front Stone Basin Wall (between cy and cy + wall_h)
    for y in range(15, 31):
        for x in range(3, 45):
            dx = (x - cx) / rx_out
            if abs(dx) > 1.01:
                continue
            # Distance to bottom ellipse centered at cy + wall_h
            dy_bot = (y - (cy + wall_h)) / ry_out
            in_cyl_band = (y >= cy) and (
                (y <= cy + wall_h and abs(dx) <= 1.0)
                or (y > cy + wall_h and (dx * dx + dy_bot * dy_bot <= 1.02))
            )
            if not in_cyl_band:
                continue
            # Skip points already inside top ellipse (drawn in pass 3)
            dy_top = (y - cy) / ry_out
            if dx * dx + dy_top * dy_top <= 1.0:
                continue

            y_rim_here = cy + ry_out * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            depth_y = y - y_rim_here
            if abs(dx) > 0.94 or (y > cy + wall_h and dx * dx + dy_bot * dy_bot >= 0.90):
                col = stone[0] if dx > 0 else stone[1]
            elif depth_y <= 1.1:
                col = stone[1]
            elif depth_y >= 3.8:
                col = stone[5] if dx < -0.1 else (stone[4] if dx < 0.45 else stone[2])
            else:
                if dx < -0.35:
                    col = stone[4]
                elif dx < 0.15:
                    col = stone[5] if depth_y < 2.5 else stone[4]
                elif dx < 0.6:
                    col = stone[3]
                else:
                    col = stone[2]
                if x in (9, 15, 21, 27, 33, 39):
                    col = stone[1]
            c.px(x, y, col)

    # 3) 3/4 Elliptical Stone Coping Rim & Rippling Water Basin
    for y in range(6, 27):
        for x in range(3, 45):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            d2_o = dx_o * dx_o + dy_o * dy_o
            if d2_o > 1.02:
                continue

            dx_i = (x - cx) / rx_in
            dy_i = (y - cy) / ry_in
            d2_i = dx_i * dx_i + dy_i * dy_i

            if d2_i >= 1.0:
                if d2_o >= 0.90:
                    col = stone[1] if (dx_o + dy_o < 0.2) else stone[0]
                elif dx_o + dy_o < -0.45:
                    col = conc[6]
                elif dx_o + dy_o < 0.2:
                    col = stone[5]
                elif dx_o < 0.55:
                    col = stone[4]
                else:
                    col = stone[3]
                ang = int((math.degrees(math.atan2(dy_o, dx_o)) + 360) % 360)
                if ang % 36 in (0, 1) and d2_o < 0.90 and d2_i > 1.04:
                    col = stone[2]
                c.px(x, y, col)
            else:
                dx_w = (x - cx) / rx_in
                dy_w = (y - (cy + 2.0)) / ry_in
                if (dx_w * dx_w + dy_w * dy_w) > 1.0 and y < cy:
                    c.px(x, y, stone[2] if dx_w < 0.2 else stone[1])
                else:
                    r_norm = math.sqrt(d2_i)
                    if r_norm > 0.86:
                        wcol = glass[2]
                    elif 0.52 <= r_norm <= 0.60 or 0.28 <= r_norm <= 0.35:
                        wcol = glass[5] if (x + y) % 2 == 0 else teal[4]
                    else:
                        wcol = glass[4] if (dx_i + dy_i < 0.15) else glass[3]
                    c.px(x, y, wcol)

    for wx, wy in ((13, 15), (14, 15), (16, 18), (17, 18), (30, 15), (31, 15), (28, 19), (29, 19)):
        c.px(wx, wy, glass[6])

    # 4) Central Stone Plinth & Ornate Riveted Brass Steam-Spigot Fountainhead
    c.hline(19, 28, 17, glass[6])
    c.hline(20, 27, 18, white[5])
    for y in range(13, 17):
        c.hline(20, 27, y, stone[3])
        c.px(20, y, stone[4])
        c.px(21, y, stone[5])
        c.px(27, y, stone[1])

    c.hline(20, 27, 13, steel[2])
    c.hline(21, 26, 12, steel[4])
    for y in range(8, 12):
        c.px(21, y, yel[4])
        c.px(22, y, yel[5])
        c.px(23, y, yel[4])
        c.px(24, y, yel[3])
        c.px(25, y, yel[2])
        c.px(26, y, org[1])
    c.hline(22, 25, 5, yel[5])
    c.hline(21, 26, 6, yel[4])
    c.hline(21, 26, 7, org[2])
    c.px(23, 9, R["red"][4])
    c.px(24, 9, R["red"][3])
    c.px(23, 10, R["red"][2])

    c.hline(18, 20, 8, yel[5])
    c.hline(17, 20, 9, yel[3])
    c.px(17, 10, org[2])
    c.hline(27, 29, 8, yel[4])
    c.hline(27, 30, 9, yel[2])
    c.px(30, 10, org[1])

    c.vline(23, 3, 5, yel[5])
    c.vline(24, 3, 5, yel[3])
    for sx, sy, scol in (
        (23, 1, white[6]), (22, 1, white[5]), (21, 2, white[4]),
        (25, 1, white[5]), (26, 2, white[4]),
    ):
        c.px(sx, sy, scol)

    left_jet = [(16, 10, white[6]), (15, 11, glass[6]), (14, 12, white[6]), (13, 14, glass[6]), (13, 15, white[6]), (12, 16, glass[6]), (14, 16, glass[5])]
    right_jet = [(31, 10, white[6]), (32, 11, glass[6]), (33, 12, white[5]), (34, 14, glass[6]), (34, 15, white[6]), (33, 16, glass[5]), (35, 16, glass[6])]
    for jx, jy, jcol in left_jet + right_jet:
        c.px(jx, jy, jcol)

    c.save("sp-fountain")


# ---------------------------------------------------------------------------
# 9. sp-gas-lamp (1x3 -> 16x48)
#    가스 가로등(무쇠 기둥·켜진 등) — Victorian cast-iron street gas lamp with
#    burnished copper ventilator dome, glowing amber six-sided glass lantern,
#    wrought-iron scroll brackets, lamplighter's cross-arm & octagonal plinth.
# ---------------------------------------------------------------------------
def draw_sp_gas_lamp() -> None:
    c = Canvas(16, 48)
    kuro, steel, yel, org, roof = R["kuro"], R["steel"], R["yellow"], R["orange"], R["rooftile"]
    cream, glass = R["cream"], R["glass"]

    # Ground contact shadow
    c.hline(4, 14, 46, kuro[0])
    c.hline(11, 14, 45, kuro[0])

    # 1) Top Brass Spike Finial & Burnished Copper Pagoda Ventilator Cap (y=1..7)
    c.px(7, 1, yel[5])
    c.px(7, 2, yel[4])
    c.px(8, 2, yel[2])
    c.hline(6, 9, 3, roof[3])
    c.px(6, 3, org[4])
    c.hline(5, 10, 4, org[4])
    c.hline(8, 10, 4, roof[2])
    c.hline(4, 11, 5, org[5])
    c.hline(7, 11, 5, org[3])
    c.px(11, 5, roof[1])
    c.hline(3, 12, 6, kuro[3])
    c.hline(8, 12, 6, kuro[1])
    c.hline(2, 13, 7, kuro[0])
    c.hline(3, 12, 7, yel[3])
    c.hline(4, 7, 7, yel[5])

    # 2) Glowing Tapered Victorian Glass Lantern Cage (y=8..17)
    for y in range(8, 18):
        taper = 1 if y >= 13 else 0
        x0, x1 = 3 + taper, 12 - taper
        c.px(x0, y, kuro[1])
        c.px(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            c.px(x, y, yel[4] if y < 15 else org[4])

    c.span_fill(6, 10, 9, 14, yel[5])
    c.span_fill(7, 11, 8, 13, cream[6])
    c.px(5, 9, glass[5])
    c.px(5, 10, yel[5])
    c.px(10, 10, org[4])
    c.px(10, 11, org[3])
    for y in range(8, 18):
        c.px(9 if y < 13 else 8, y, org[2] if 10 <= y <= 14 else kuro[1])

    # Wrought-iron scroll brackets & brass lantern cup (y=18..20)
    c.hline(4, 11, 18, yel[4])
    c.px(4, 18, yel[5])
    c.px(11, 18, org[1])
    c.px(4, 19, steel[3])   # left iron scroll curl
    c.px(11, 19, kuro[1])   # right iron scroll curl
    c.hline(5, 10, 19, kuro[2])
    c.hline(6, 9, 20, yel[3])
    c.px(10, 20, yel[4])

    # 3) Lamplighter's Horizontal Ladder Cross-Bar (x=2..13, y=22)
    c.hline(3, 12, 22, steel[4])
    c.hline(8, 12, 22, kuro[2])
    c.px(2, 22, yel[5])
    c.px(13, 22, yel[3])
    c.hline(6, 9, 21, steel[3])
    c.hline(6, 9, 23, kuro[1])

    # 4) Slender Turned Cast-Iron Shaft with Brass Collar Ring (y=24..35)
    for y in range(24, 36):
        c.px(6, y, steel[4])
        c.px(7, y, kuro[3])
        c.px(8, y, kuro[2])
        c.px(9, y, kuro[0])
    c.hline(5, 10, 29, yel[4])
    c.px(9, 29, yel[2])
    c.px(10, 29, kuro[0])
    c.hline(5, 10, 30, kuro[1])

    # 5) Flared Fluted Victorian Cast-Iron Pedestal Base (y=36..45)
    c.hline(5, 10, 36, steel[4])
    c.px(9, 36, kuro[2])
    c.px(10, 36, kuro[0])
    c.hline(4, 11, 37, steel[3])
    c.hline(8, 11, 37, kuro[2])
    c.hline(4, 11, 38, kuro[1])

    for y in range(39, 44):
        c.px(4, y, kuro[1])
        c.px(5, y, steel[4])
        c.px(6, y, kuro[3])
        c.px(7, y, steel[3])
        c.px(8, y, kuro[2])
        c.px(9, y, kuro[2])
        c.px(10, y, kuro[1])
        c.px(11, y, kuro[0])
    c.hline(6, 8, 40, yel[4])
    c.hline(6, 8, 41, yel[2])

    c.hline(3, 12, 44, steel[4])
    c.hline(8, 12, 44, kuro[2])
    c.px(3, 44, kuro[1])
    c.px(12, 44, kuro[0])
    c.hline(3, 12, 45, kuro[1])
    c.hline(8, 12, 45, kuro[0])

    c.save("sp-gas-lamp")


# ---------------------------------------------------------------------------
# 10. sp-gasometer (4x4 -> 64x64)
#     가스 저장탑(무쇠 기둥 틀 안의 둥근 저장통, 위 뚜껑이 보인다)
#     Smooth 2D-extruded brick water-seal pit & telescopic riveted steel bell
#     (zero jagged side teeth!) inside a closed hexagonal ring of 6 lattice
#     cast-iron guide columns, overhead truss girders & visible 3/4 dome lid.
# ---------------------------------------------------------------------------
def draw_sp_gasometer() -> None:
    c = Canvas(64, 64)
    kuro, steel, ibu = R["kuro"], R["steel"], R["ibushi"]
    stone, brick = R["stone"], R["brick"]
    yel, org, roof, cream, red = R["yellow"], R["orange"], R["rooftile"], R["cream"], R["red"]

    cx, cy_top = 31.5, 17.5
    rx_bell, ry_bell = 20.5, 8.5

    # 1) Smooth 2D-extruded ground contact shadow ellipse
    for y in range(48, 63):
        for x in range(8, 59):
            dx_s = (x - 33.0) / 23.8
            dy_s = (y - 51.0) / 10.2
            if dx_s * dx_s + dy_s * dy_s <= 1.0:
                c.px(x, y, kuro[0])

    # 2) Rear Guide Columns & Overhead Lattice Truss Girders (behind the bell lid!)
    for col_x in (16, 45):
        for y in range(3, 15):
            c.px(col_x, y, steel[3] if col_x == 16 else kuro[3])
            c.px(col_x + 1, y, kuro[2] if y % 2 == 0 else steel[2])
            c.px(col_x + 2, y, kuro[0])
        c.px(col_x + 1, 1, yel[4])
        c.hline(col_x, col_x + 2, 2, yel[3])

    c.hline(18, 45, 3, steel[3])
    c.hline(18, 45, 6, kuro[2])
    for x in range(19, 45, 3):
        c.line(x, 3, min(45, x + 2), 6, kuro[3])
        c.line(min(45, x + 2), 3, x, 6, kuro[2])
    c.line(7, 9, 16, 3, steel[3])
    c.line(7, 12, 16, 6, kuro[2])
    c.line(47, 3, 56, 9, kuro[3])
    c.line(47, 6, 56, 12, kuro[1])
    for x in range(8, 16, 2):
        gy = 9 - (x - 7) * 6 // 9
        c.vline(x, gy, gy + 3, kuro[3])
    for x in range(48, 56, 2):
        gy = 3 + (x - 47) * 6 // 9
        c.vline(x, gy, gy + 3, kuro[2])

    # 3) Smooth 2D-Extruded Circular Brick & Stone Sealing Tank Basin (cy_pit=41 -> 50)
    rx_pit, ry_pit = 22.5, 9.5
    cy_pit_top, cy_pit_bot = 41.0, 49.5
    for y in range(39, 61):
        for x in range(9, 55):
            dx = (x - cx) / rx_pit
            if abs(dx) > 1.01:
                continue
            dy_t = (y - cy_pit_top) / ry_pit
            dy_b = (y - cy_pit_bot) / ry_pit
            in_top_coping = dx * dx + dy_t * dy_t <= 1.02
            in_pit_wall = (cy_pit_top <= y <= cy_pit_bot and abs(dx) <= 1.0) or (
                y > cy_pit_bot and (dx * dx + dy_b * dy_b <= 1.02)
            )
            if not (in_top_coping or in_pit_wall):
                continue

            if in_top_coping:
                # 3/4 stone coping rim top visible around steel bell
                c.px(x, y, stone[5] if dx < -0.1 else (stone[4] if dx < 0.4 else stone[2]))
            else:
                y_rim_here = cy_pit_top + ry_pit * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
                depth_y = y - y_rim_here
                if abs(dx) > 0.95 or (y > cy_pit_bot and dx * dx + dy_b * dy_b >= 0.91):
                    bcol = kuro[0]
                elif depth_y <= 1.1:
                    bcol = stone[1]
                elif depth_y >= 7.2:
                    bcol = stone[3] if dx < 0.2 else stone[1]
                else:
                    row_k = int(depth_y)
                    if dx < -0.35:
                        bcol = brick[4]
                    elif dx < 0.2:
                        bcol = brick[5] if (row_k % 3 != 0) else stone[2]
                    elif dx < 0.65:
                        bcol = brick[3] if (row_k % 3 != 0) else brick[1]
                    else:
                        bcol = brick[1]
                    if (x + (row_k // 3) * 3) % 6 == 0 and row_k % 3 != 0:
                        bcol = brick[2] if dx < 0.2 else brick[0]
                c.px(x, y, bcol)

    # 4) Smooth 2D-Extruded Cylindrical Riveted Steel Gas Bell (cy_top=17.5 -> cy_bot=40.5)
    cy_bell_bot = 40.5
    for y in range(17, 51):
        for x in range(11, 53):
            dx = (x - cx) / rx_bell
            if abs(dx) > 1.0:
                continue
            dy_b = (y - cy_bell_bot) / ry_bell
            in_bell = (cy_top <= y <= cy_bell_bot) or (y > cy_bell_bot and dx * dx + dy_b * dy_b <= 1.01)
            if not in_bell:
                continue

            arc_drop = ry_bell * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            y_top_edge = int(round(cy_top + arc_drop))
            if y < y_top_edge:
                continue
            y_cup_flange = int(round(31.0 + arc_drop))

            if abs(dx) > 0.93:
                sh = 0
            elif dx < -0.55:
                sh = 3
            elif dx < -0.15:
                sh = 5
            elif dx < 0.25:
                sh = 4
            elif dx < 0.60:
                sh = 2
            else:
                sh = 1

            steel_lut = [kuro[0], kuro[1], kuro[3], steel[3], ibu[4], steel[5]]
            col = steel_lut[sh]

            if y == y_cup_flange:
                col = steel[6] if sh >= 4 else (steel[4] if sh >= 2 else kuro[2])
            elif y == y_cup_flange + 1:
                col = kuro[0] if sh <= 2 else kuro[1]
            else:
                rel_y = y - y_top_edge
                if rel_y in (0, 7):
                    col = kuro[1] if sh >= 3 else kuro[0]
                elif rel_y in (1, 8) and sh >= 2:
                    col = steel[min(6, sh + 1)]
                if x in (16, 23, 31, 39, 46):
                    col = kuro[2] if sh >= 3 else kuro[1]
                elif x in (17, 24, 32, 40, 47) and (rel_y % 3 == 2) and sh >= 2:
                    col = steel[min(6, sh + 1)]
            c.px(x, y, col)

    # 5) Clearly Visible 3/4 Round Riveted Steel Top Lid of the Gasometer!
    for y in range(8, 27):
        for x in range(11, 53):
            dx = (x - cx) / rx_bell
            dy = (y - cy_top) / ry_bell
            d2 = dx * dx + dy * dy
            if d2 > 1.02:
                continue
            if d2 >= 0.91:
                col = steel[5] if (dx + dy < -0.2) else (steel[3] if dx < 0.4 else kuro[1])
                if d2 >= 0.97:
                    col = kuro[1] if dx + dy < 0 else kuro[0]
            elif 0.44 <= d2 <= 0.50:
                col = steel[3] if (dx + dy < 0.1) else kuro[3]
            else:
                illum = -0.65 * dx - 0.75 * dy
                if illum > 0.42:
                    col = steel[6]
                elif illum > 0.10:
                    col = steel[5]
                elif illum > -0.25:
                    col = ibu[5]
                elif illum > -0.55:
                    col = steel[3]
                else:
                    col = kuro[3]
            c.px(x, y, col)

    for angle_deg in (15, 55, 100, 145, 195, 235, 280, 325):
        rad = math.radians(angle_deg)
        for step in range(5, 19):
            sx = int(round(cx + math.cos(rad) * step))
            sy = int(round(cy_top + math.sin(rad) * step * (ry_bell / rx_bell)))
            c.px(sx, sy, steel[3] if angle_deg in (145, 195, 235) else kuro[3])

    # Central Brass Pressure-Relief Crown Turret & Copper Swan-Neck Vent on Lid Center
    for y in range(14, 20):
        for x in range(27, 37):
            dx = (x - 31.5) / 4.8
            dy = (y - 17.0) / 2.4
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, yel[5] if (dx + dy < -0.1) else (yel[4] if dx < 0.3 else yel[2]))
    c.hline(29, 34, 19, org[1])
    c.span_fill(30, 12, 33, 15, yel[4])
    c.hline(30, 32, 12, yel[5])
    c.px(33, 11, org[4])
    c.px(34, 10, org[5])
    c.px(35, 10, org[4])
    c.px(35, 11, roof[2])

    # 6) Mid-Left & Mid-Right Outer Cast-Iron Lattice Guide Columns (x=5..8 & x=55..58, y=9..55)
    for side, col_x in (("L", 5), ("R", 55)):
        c.span_fill(col_x - 1, 50, col_x + 3, 55, stone[3] if side == "L" else stone[2])
        c.hline(col_x - 1, col_x + 3, 50, stone[5] if side == "L" else stone[4])
        c.vline(col_x + 3, 50, 55, kuro[0])
        c.hline(col_x - 1, col_x + 3, 55, kuro[0])
        for y in range(10, 50):
            c.px(col_x, y, steel[4] if side == "L" else steel[2])
            c.px(col_x + 1, y, kuro[1] if (y % 3 == 1) else kuro[3])
            c.px(col_x + 2, y, kuro[2] if side == "L" else kuro[1])
            c.px(col_x + 3, y, kuro[0])
        c.hline(col_x, col_x + 3, 9, yel[4] if side == "L" else yel[3])
        c.px(col_x + 1, 8, yel[5] if side == "L" else yel[4])
        for ry_r in (20, 34):
            if side == "L":
                c.hline(9, 11, ry_r, yel[4])
            else:
                c.hline(52, 54, ry_r, yel[3])

    # 7) Closed Hexagonal Overhead Lattice Trusses, Tie-Rods & Front Two Guide Columns!
    # Diagonal side-front trusses with vertical lattice web struts
    c.line(8, 10, 18, 15, steel[5])
    c.line(8, 13, 18, 18, kuro[2])
    for x in range(10, 18, 2):
        gy = 10 + (x - 8) * 5 // 10
        c.vline(x, gy, gy + 3, steel[3])

    c.line(45, 15, 55, 10, steel[3])
    c.line(45, 18, 55, 13, kuro[1])
    for x in range(47, 55, 2):
        gy = 15 - (x - 45) * 5 // 10
        c.vline(x, gy, gy + 3, kuro[3])

    # Front horizontal overhead lattice truss spanning in front of upper tank lid (x=21..42, y=15..18)
    c.hline(21, 42, 15, steel[5])
    c.hline(21, 42, 18, kuro[1])
    for x in range(22, 41, 3):
        c.line(x, 15, x + 2, 18, steel[3])
        c.line(x + 2, 15, x, 18, kuro[2])

    # Diagonal X-brace tie-rods across front bay + brass turnbuckle ring
    c.line(21, 21, 42, 37, kuro[1])
    c.line(42, 21, 21, 37, kuro[1])
    c.span_fill(31, 28, 32, 30, yel[4])
    c.px(31, 28, yel[5])

    # Cast shadow from front columns onto steel gas bell
    c.vline(22, 19, 49, kuro[0])
    c.vline(46, 19, 49, kuro[0])

    # Front-Left & Front-Right Lattice Cast-Iron Guide Columns (x=18..21 & x=42..45)
    for side, col_x in (("FL", 18), ("FR", 42)):
        c.hline(col_x + 1, col_x + 2, 12, yel[5] if side == "FL" else yel[4])
        c.hline(col_x, col_x + 3, 13, yel[4] if side == "FL" else yel[3])
        c.hline(col_x, col_x + 3, 14, org[2])
        for y in range(15, 56):
            c.px(col_x, y, steel[5] if side == "FL" else steel[3])
            if y % 4 in (0, 1):
                c.px(col_x + 1, y, steel[3] if side == "FL" else kuro[3])
                c.px(col_x + 2, y, kuro[2])
            else:
                c.px(col_x + 1, y, kuro[1])
                c.px(col_x + 2, y, steel[2] if side == "FL" else kuro[2])
            c.px(col_x + 3, y, kuro[0])
        c.hline(col_x - 1, col_x + 4, 55, stone[5] if side == "FL" else stone[4])
        c.span_fill(col_x - 1, 56, col_x + 4, 60, stone[3] if side == "FL" else stone[2])
        c.vline(col_x - 1, 56, 60, stone[4] if side == "FL" else stone[3])
        c.vline(col_x + 4, 55, 60, kuro[0])
        c.hline(col_x - 1, col_x + 4, 61, kuro[0])

    # 8) Foreground Copper Gas-Main Outlet Manifold, Red Valve Wheel & Pressure Gauge
    for y in range(52, 61):
        c.px(26, y, org[5])
        c.px(27, y, org[4])
        c.px(28, y, org[3])
        c.px(29, y, roof[2])
    c.hline(25, 30, 52, yel[4])
    c.hline(25, 30, 58, yel[3])
    c.hline(26, 29, 54, red[4])
    c.hline(25, 30, 55, red[3])
    c.px(26, 55, red[5])
    c.px(27, 55, yel[5])
    c.hline(25, 30, 56, red[2])
    c.hline(26, 29, 57, red[1])
    c.span_fill(31, 51, 34, 54, yel[3])
    c.span_fill(32, 52, 33, 53, cream[6])
    c.px(32, 52, red[3])

    c.save("sp-gasometer")


def main() -> None:
    draw_sp_coal_bin()
    draw_sp_coal_bunker()
    draw_sp_drafting_table()
    draw_sp_dresser()
    draw_sp_dynamo()
    draw_sp_engine()
    draw_sp_fireplace()
    draw_sp_fountain()
    draw_sp_gas_lamp()
    draw_sp_gasometer()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
