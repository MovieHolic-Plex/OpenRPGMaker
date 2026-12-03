#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c30_interior_barrels.

Generates all 10 `atlas_biome_interior` 1x1 market produce & seafood barrels
(16x16 px each, 3/4 top-down):
  1.  ai-ogv2-barrel-apple.png     - Glossy crimson & rosy apples w/ green leaf accents
  2.  ai-ogv2-barrel-crab.png      - Coral-orange/crimson crabs w/ pincers & legs over rim
  3.  ai-ogv2-barrel-fish.png      - Silvery-slate mackerel/cod heads & forked tails
  4.  ai-ogv2-barrel-fish-ice.png  - Silvery-blue fish nestled in sparkling cyan/white ice
  5.  ai-ogv2-barrel-fishg.png     - Sea-green/teal coastal fish w/ seafoam fin highlights
  6.  ai-ogv2-barrel-fishr.png     - Bright red snapper / sea bream packed in barrel
  7.  ai-ogv2-barrel-grape.png     - Lush deep-violet/plum grape clusters w/ vine leaves
  8.  ai-ogv2-barrel-potato.png    - Bumpy golden-tan & warm-ochre earthy potatoes
  9.  ai-ogv2-barrel-shell.png     - Cream, pearl-pink & slate-blue fan scallops & clams
  10. ai-ogv2-barrel-squid.png     - Pale ivory-pink squid mantles & curled tentacles

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (zero `#000000` pixels).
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


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}: {s}"
            rgba = (rgb[0], rgb[1], rgb[2], 255)
            cols.append(rgba)
            allowed.add(rgba)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGBA = load_ramps()


class Canvas:
    """Bounds-checked 16x16 RGBA canvas strictly enforcing fable-city palette & binary alpha."""

    def __init__(self, w: int = 16, h: int = 16) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert col == CLEAR or col in ALLOWED_RGBA, f"Illegal RGBA {col} at ({x}, {y})"
            self.px[x, y] = col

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

    def paint(self, pts: list[tuple[int, int, tuple[int, int, int, int]]]) -> None:
        for x, y, col in pts:
            self.set(x, y, col)

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.set(x, y, R["ink"][0] if core else R["pavement"][0])

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def make_open_barrel() -> Canvas:
    """Build a 16x16 3/4 top-down open oak barrel with 4-tone curved staves,
    twin brushed-iron hoops, beveled elliptical rim, and soft 2-tone ground shadow.
    """
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kuro, steel = R["kuro"], R["steel"]

    # --- Elliptical Open Top Rim & Dark Recessed Cavity (y=1..6) ---
    # y=1: rear rim contour (6px)
    c.hline(5, 10, 1, dw[0])

    # y=2: rear beveled oak rim (10px)
    c.paint([
        (3, 2, dw[0]), (4, 2, dw[0]),
        (5, 2, ced[5]), (6, 2, ced[5]), (7, 2, ced[4]), (8, 2, ced[4]), (9, 2, wood[6]), (10, 2, wood[5]),
        (11, 2, dw[0]), (12, 2, dw[0]),
    ])

    # y=3..4: open barrel mouth (12px) with sunlit left rim & shaded right rim
    for y in (3, 4):
        c.set(2, y, dw[0])
        c.set(3, y, ced[5] if y == 3 else ced[6])
        for x in range(4, 12):
            c.set(x, y, dw[2] if (y == 3 and x in (5, 8)) else dw[1])
        c.set(12, y, wood[5] if y == 3 else wood[4])
        c.set(13, y, dw[0])

    # y=5: lower curve of open mouth transitioning to front rim (12px)
    c.paint([
        (2, 5, dw[0]), (3, 5, ced[6]), (4, 5, ced[5]),
        (5, 5, dw[0]), (6, 5, dw[0]), (7, 5, dw[0]), (8, 5, dw[0]), (9, 5, dw[0]), (10, 5, dw[0]),
        (11, 5, wood[5]), (12, 5, wood[3]), (13, 5, dw[0]),
    ])

    # y=6: wide front beveled wooden rim lip + outer belly shoulders (14px)
    c.paint([
        (1, 6, dw[0]), (2, 6, wood[4]), (3, 6, ced[5]),
        (4, 6, ced[5]), (5, 6, ced[6]), (6, 6, ced[6]), (7, 6, ced[6]),
        (8, 6, ced[5]), (9, 6, ced[5]), (10, 6, wood[6]), (11, 6, wood[5]),
        (12, 6, wood[3]), (13, 6, dw[2]), (14, 6, dw[0]),
    ])

    # --- Upper Brushed-Iron Hoop & Under-Rim Oak Staves (y=7..8, 14px) ---
    # y=7: iron hoop high on left/right shoulders; recessed oak stave tips under front rim
    c.paint([
        (1, 7, kuro[0]), (2, 7, steel[4]), (3, 7, steel[5]),
        (4, 7, wood[4]), (5, 7, dw[2]), (6, 7, wood[5]), (7, 7, wood[4]),
        (8, 7, dw[2]), (9, 7, wood[4]), (10, 7, wood[3]), (11, 7, dw[2]),
        (12, 7, kuro[3]), (13, 7, kuro[2]), (14, 7, kuro[0]),
    ])

    # y=8: curved front upper brushed-iron hoop w/ twin steel rivets at x=5, 10
    c.paint([
        (1, 8, dw[0]), (2, 8, wood[4]), (3, 8, ced[4]),
        (4, 8, steel[4]), (5, 8, steel[6]), (6, 8, steel[5]), (7, 8, steel[4]),
        (8, 8, kuro[4]), (9, 8, kuro[3]), (10, 8, steel[4]), (11, 8, kuro[2]),
        (12, 8, wood[3]), (13, 8, dw[2]), (14, 8, dw[0]),
    ])

    # --- Curved 4-Tone Oak Belly Staves w/ Vertical Stave Seams at x=5, 8, 11 (y=9..10, 14px) ---
    c.paint([
        (1, 9, dw[0]), (2, 9, wood[5]), (3, 9, ced[5]), (4, 9, ced[5]),
        (5, 9, wood[3]), (6, 9, ced[4]), (7, 9, wood[6]),
        (8, 9, wood[2]), (9, 9, wood[5]), (10, 9, wood[4]),
        (11, 9, dw[2]), (12, 9, wood[3]), (13, 9, dw[2]), (14, 9, dw[0]),
    ])
    c.paint([
        (1, 10, dw[0]), (2, 10, wood[4]), (3, 10, ced[4]), (4, 10, ced[5]),
        (5, 10, wood[2]), (6, 10, wood[6]), (7, 10, wood[5]),
        (8, 10, wood[2]), (9, 10, wood[4]), (10, 10, wood[3]),
        (11, 10, dw[2]), (12, 10, wood[2]), (13, 10, dw[1]), (14, 10, dw[0]),
    ])

    # --- Lower Brushed-Iron Hoop & Tapered Chimb Base (y=11..14) ---
    # y=11: lower hoop shoulders (14px)
    c.paint([
        (1, 11, kuro[0]), (2, 11, steel[4]), (3, 11, steel[5]),
        (4, 11, ced[4]), (5, 11, wood[2]), (6, 11, wood[6]), (7, 11, wood[5]),
        (8, 11, wood[2]), (9, 11, wood[4]), (10, 11, wood[3]), (11, 11, dw[2]),
        (12, 11, kuro[3]), (13, 11, kuro[2]), (14, 11, kuro[0]),
    ])

    # y=12: curved front lower brushed-iron hoop tapering to 12px
    c.paint([
        (2, 12, kuro[0]), (3, 12, steel[4]), (4, 12, steel[5]), (5, 12, steel[6]),
        (6, 12, steel[4]), (7, 12, steel[3]), (8, 12, kuro[4]), (9, 12, kuro[3]),
        (10, 12, steel[4]), (11, 12, kuro[2]), (12, 12, kuro[1]), (13, 12, kuro[0]),
    ])

    # y=13: lower oak chimb stave ends tapering to 10px
    c.paint([
        (3, 13, dw[0]), (4, 13, ced[4]), (5, 13, wood[2]), (6, 13, wood[5]),
        (7, 13, wood[4]), (8, 13, wood[2]), (9, 13, wood[3]), (10, 13, wood[2]),
        (11, 13, dw[2]), (12, 13, dw[0]),
    ])

    # y=14: curved dark-umber bottom rim contour (8px)
    c.hline(4, 11, 14, dw[0])

    # --- Soft 2-Tone Ground Contact Shadow (bottom y=14..15 + right cast x=12..14) ---
    c.shadow(14, 12, core=False)
    c.shadow(13, 13, core=True)
    c.shadow(14, 13, core=False)
    c.shadow(3, 14, core=False)
    c.shadow(12, 14, core=True)
    c.shadow(13, 14, core=True)
    c.shadow(14, 14, core=False)
    c.shadow(4, 15, core=False)
    for x in range(5, 12):
        c.shadow(x, 15, core=True)
    c.shadow(12, 15, core=False)
    c.shadow(13, 15, core=False)

    return c


# =============================================================================
# 1. ai-ogv2-barrel-apple.png — Glossy crimson & rosy apples w/ green leaves
# =============================================================================
def gen_barrel_apple() -> Path:
    c = make_open_barrel()
    red, mpl, pnk = R["red"], R["maple"], R["pink"]
    fol, dw, wood = R["foliage"], R["darkwood"], R["wood"]

    c.paint([
        # Crown apple + stem & bright green leaf at top (y=0..2)
        (6, 0, red[0]), (7, 0, dw[1]), (8, 0, fol[5]), (9, 0, fol[3]),
        (4, 1, red[0]), (5, 1, red[2]), (6, 1, pnk[5]), (7, 1, red[4]),
        (8, 1, fol[6]), (9, 1, fol[4]), (10, 1, mpl[1]),

        # Second tier: plump left rosy-red apple, center ruby, right crimson apple (y=2..3)
        (3, 2, red[0]), (4, 2, pnk[5]), (5, 2, red[4]), (6, 2, red[3]),
        (7, 2, red[2]), (8, 2, mpl[1]), (9, 2, red[4]), (10, 2, red[3]), (11, 2, mpl[2]),

        (3, 3, fol[5]), (4, 3, red[4]), (5, 3, red[3]), (6, 3, mpl[1]),
        (7, 3, pnk[5]), (8, 3, red[4]), (9, 3, mpl[2]), (10, 3, red[3]), (11, 3, mpl[1]),

        # Front row of glossy apples + tucked right leaf nestled against beveled rim (y=4..6)
        (4, 4, red[1]), (5, 4, pnk[5]), (6, 4, red[4]), (7, 4, red[3]),
        (8, 4, red[2]), (9, 4, red[4]), (10, 4, red[3]), (11, 4, fol[5]),

        (4, 5, red[3]), (5, 5, red[4]), (6, 5, red[3]), (7, 5, mpl[1]),
        (8, 5, red[3]), (9, 5, red[2]), (10, 5, fol[4]),

        # Single plump front apple resting slightly over the sunlit front lip
        (5, 6, red[3]), (6, 6, red[2]), (7, 6, wood[4]),
    ])
    return c.save("ai-ogv2-barrel-apple.png")


# =============================================================================
# 2. ai-ogv2-barrel-crab.png — Coral-orange/crimson crabs w/ pincers & legs
# =============================================================================
def gen_barrel_crab() -> Path:
    c = make_open_barrel()
    org, red, crm, ink = R["orange"], R["red"], R["cream"], R["ink"]
    wood, dw = R["wood"], R["darkwood"]

    c.paint([
        # Raised left & right coral pincer claws + top crab eyes (y=0..1)
        (4, 0, red[1]), (5, 0, org[4]), (10, 0, org[3]), (11, 0, red[1]),
        (3, 1, red[1]), (4, 1, org[5]), (5, 1, red[3]),
        (6, 1, ink[0]), (7, 1, red[3]), (8, 1, org[3]), (9, 1, ink[0]),
        (10, 1, red[3]), (11, 1, org[4]), (12, 1, red[1]),

        # Broad oval coral-orange hero carapace + flanking claws (y=2..3)
        (3, 2, red[3]), (4, 2, red[4]), (5, 2, red[2]),
        (6, 2, org[5]), (7, 2, crm[6]), (8, 2, org[4]), (9, 2, red[3]),
        (10, 2, red[2]), (11, 2, red[4]), (12, 2, red[2]),

        (4, 3, org[3]), (5, 3, org[4]), (6, 3, org[4]), (7, 3, org[3]),
        (8, 3, red[3]), (9, 3, red[2]), (10, 3, org[4]), (11, 3, red[3]),

        # Second crab nestled lower-right & left crab legs (y=4..5)
        (2, 4, red[2]), (3, 4, org[5]), (4, 4, red[3]), (5, 4, red[1]),
        (6, 4, org[4]), (7, 4, red[3]), (8, 4, red[1]),
        (9, 4, org[5]), (10, 4, org[4]), (11, 4, red[3]),

        (2, 5, red[1]), (3, 5, org[4]), (4, 5, red[3]), (5, 5, org[3]),
        (6, 5, red[2]), (7, 5, red[1]), (8, 5, org[4]), (9, 5, red[3]), (10, 5, red[2]),

        # Pointed crab legs & front claw hooking OVER the wooden barrel rim (y=6..7)
        (3, 6, red[3]), (4, 6, org[4]), (5, 6, wood[4]),
        (8, 6, wood[4]), (9, 6, org[5]), (10, 6, red[3]), (11, 6, red[2]),
        (3, 7, red[1]), (9, 7, red[3]), (10, 7, dw[2]),
    ])
    return c.save("ai-ogv2-barrel-crab.png")


# =============================================================================
# 3. ai-ogv2-barrel-fish.png — Silvery-slate mackerel/cod tails & heads
# =============================================================================
def gen_barrel_fish() -> Path:
    c = make_open_barrel()
    kaw, til, cw, wht, ink = R["kawara"], R["tile"], R["coolwhite"], R["white"], R["ink"]
    wood = R["wood"]

    c.paint([
        # Forked V-shaped mackerel tail #1 jutting above upper-right rim (y=0..1)
        (8, 0, til[1]), (9, 0, cw[4]), (11, 0, til[4]), (12, 0, til[1]),
        (5, 1, til[0]), (6, 1, til[2]), (8, 1, til[3]), (9, 1, cw[5]), (10, 1, til[4]), (11, 1, til[2]),

        # Plump mackerel head #1 facing up-left w/ bright eye + tail peduncle #1 (y=2..3)
        (4, 2, til[1]), (5, 2, ink[0]), (6, 2, cw[5]), (7, 2, til[3]),
        (8, 2, til[1]), (9, 2, til[4]), (10, 2, cw[4]), (11, 2, kaw[2]),

        (4, 3, til[3]), (5, 3, wht[6]), (6, 3, cw[4]), (7, 3, til[2]),
        (8, 3, til[4]), (9, 3, cw[5]), (10, 3, til[2]), (11, 3, cw[4]), (12, 3, til[3]),

        # Fish head #2 nestled front-center + second forked tail at right (y=4..5)
        (4, 4, cw[4]), (5, 4, kaw[4]), (6, 4, til[0]),
        (7, 4, ink[0]), (8, 4, wht[6]), (9, 4, cw[4]), (10, 4, til[3]), (11, 4, til[5]),

        (4, 5, til[3]), (5, 5, cw[3]), (6, 5, til[2]),
        (7, 5, cw[5]), (8, 5, cw[4]), (9, 5, til[3]), (10, 5, til[1]), (11, 5, cw[3]),

        # Silvery tail fin tip resting over sunlit front-left rim
        (4, 6, til[4]), (5, 6, cw[5]), (6, 6, wood[4]),
    ])
    return c.save("ai-ogv2-barrel-fish.png")


# =============================================================================
# 4. ai-ogv2-barrel-fish-ice.png — Silvery fish nestled in sparkling cyan/white ice
# =============================================================================
def gen_barrel_fish_ice() -> Path:
    c = make_open_barrel()
    gls, cw, wht = R["glass"], R["coolwhite"], R["white"]
    nav, til, ink = R["navy"], R["tile"], R["ink"]

    c.paint([
        # Dark-cobalt forked fish tail emerging out of ice at upper-right (y=0..1)
        (9, 0, nav[1]), (10, 0, til[4]), (12, 0, til[3]),
        (5, 1, nav[1]), (6, 1, til[3]), (10, 1, til[4]), (11, 1, til[3]),

        # Left fish head w/ eye + sparkling pale-cyan & white crushed ice bed (y=2..3)
        (4, 2, nav[2]), (5, 2, ink[0]), (6, 2, cw[5]), (7, 2, gls[6]),
        (8, 2, wht[6]), (9, 2, nav[2]), (10, 2, til[3]), (11, 2, gls[5]),

        (4, 3, til[3]), (5, 3, wht[6]), (6, 3, til[4]), (7, 3, wht[6]),
        (8, 3, gls[5]), (9, 3, til[2]), (10, 3, wht[6]), (11, 3, gls[6]),

        # Faceted crushed ice chunks embracing the fish bodies (y=4..5)
        (4, 4, wht[6]), (5, 4, gls[6]), (6, 4, gls[4]), (7, 4, gls[6]),
        (8, 4, wht[6]), (9, 4, gls[5]), (10, 4, gls[6]), (11, 4, cw[5]),

        (4, 5, gls[5]), (5, 5, wht[6]), (6, 5, gls[6]), (7, 5, gls[4]),
        (8, 5, gls[6]), (9, 5, wht[6]), (10, 5, gls[4]),

        # Two crisp ice cubes glinting on the front rim bevel
        (6, 6, wht[6]), (7, 6, gls[5]),
    ])
    return c.save("ai-ogv2-barrel-fish-ice.png")


# =============================================================================
# 5. ai-ogv2-barrel-fishg.png — Sea-green/teal coastal fish w/ fin highlights
# =============================================================================
def gen_barrel_fishg() -> Path:
    c = make_open_barrel()
    teal, grn, wht, ink = R["teal"], R["green"], R["white"], R["ink"]
    wood = R["wood"]

    c.paint([
        # Bright seafoam dorsal crest & forked tail rising above barrel (y=0..1)
        (7, 0, teal[1]), (10, 0, teal[5]), (12, 0, teal[3]),
        (5, 1, teal[1]), (6, 1, teal[4]), (7, 1, teal[5]), (8, 1, grn[3]),
        (10, 1, teal[4]), (11, 1, teal[5]), (12, 1, teal[1]),

        # Arched emerald-teal coastal fish + lower-left fish head (y=2..3)
        (4, 2, teal[1]), (5, 2, ink[0]), (6, 2, wht[6]), (7, 2, teal[4]),
        (8, 2, teal[3]), (9, 2, teal[4]), (10, 2, teal[2]), (11, 2, grn[3]),

        (3, 3, grn[1]), (4, 3, grn[3]), (5, 3, teal[5]), (6, 3, teal[3]),
        (7, 3, teal[1]), (8, 3, grn[4]), (9, 3, teal[5]), (10, 3, teal[3]), (11, 3, teal[2]),

        # Packed lower coastal fish w/ seafoam pectoral fins (y=4..5)
        (3, 4, teal[1]), (4, 4, ink[0]), (5, 4, teal[5]), (6, 4, grn[3]),
        (7, 4, teal[2]), (8, 4, teal[4]), (9, 4, teal[5]), (10, 4, grn[3]), (11, 4, teal[2]),

        (4, 5, teal[4]), (5, 5, grn[4]), (6, 5, teal[2]),
        (7, 5, teal[1]), (8, 5, teal[3]), (9, 5, teal[5]), (10, 5, teal[4]),

        # Crisp seafoam-teal fin highlight overhanging front-right rim
        (8, 6, wood[4]), (9, 6, teal[5]), (10, 6, teal[3]),
    ])
    return c.save("ai-ogv2-barrel-fishg.png")


# =============================================================================
# 6. ai-ogv2-barrel-fishr.png — Bright red snapper / sea bream packed in barrel
# =============================================================================
def gen_barrel_fishr() -> Path:
    c = make_open_barrel()
    red, pnk, org, yel, wht, ink = R["red"], R["pink"], R["orange"], R["yellow"], R["white"], R["ink"]
    wood = R["wood"]

    c.paint([
        # Forked scarlet snapper tail on left + spiny dorsal fin ridge (y=0..1)
        (4, 0, red[1]), (5, 0, red[4]), (8, 0, org[4]), (9, 0, red[3]),
        (4, 1, red[3]), (5, 1, red[4]), (7, 1, red[4]), (8, 1, red[4]), (9, 1, red[3]), (10, 1, red[1]),

        # Plump upper sea bream w/ pearly pink belly & golden-ringed eye facing right (y=2..3)
        (4, 2, red[1]), (5, 2, red[3]), (6, 2, red[4]), (7, 2, pnk[4]),
        (8, 2, red[4]), (9, 2, yel[5]), (10, 2, ink[0]), (11, 2, red[2]),

        (4, 3, red[2]), (5, 3, red[3]), (6, 3, pnk[5]), (7, 3, wht[6]),
        (8, 3, pnk[4]), (9, 3, red[3]), (10, 3, red[4]), (11, 3, red[2]),

        # Second red snapper below facing left + forked crimson tail on right (y=4..5)
        (3, 4, red[1]), (4, 4, ink[0]), (5, 4, yel[5]), (6, 4, red[4]),
        (7, 4, red[3]), (8, 4, red[1]), (9, 4, red[4]), (10, 4, red[4]), (11, 4, red[2]),

        (4, 5, pnk[5]), (5, 5, wht[6]), (6, 5, pnk[4]), (7, 5, red[4]),
        (8, 5, red[3]), (9, 5, red[2]), (10, 5, red[4]),

        # Snapper pectoral/tail tip peeking over front center rim
        (7, 6, red[4]), (8, 6, wood[4]),
    ])
    return c.save("ai-ogv2-barrel-fishr.png")


# =============================================================================
# 7. ai-ogv2-barrel-grape.png — Lush deep-violet/plum grapes w/ vine leaves
# =============================================================================
def gen_barrel_grape() -> Path:
    c = make_open_barrel()
    pnk, ink, nav = R["pink"], R["ink"], R["navy"]
    fol, ced, dw = R["foliage"], R["cedar"], R["darkwood"]

    c.paint([
        # Woody vine stem & green grape leaf at top-left (y=0..2)
        (4, 0, fol[2]), (5, 0, fol[5]), (7, 0, ced[3]),
        (3, 1, fol[2]), (4, 1, fol[6]), (5, 1, fol[4]),
        (6, 1, pnk[0]), (7, 1, pnk[4]), (8, 1, pnk[2]), (9, 1, ink[1]), (10, 1, fol[4]),

        # Plump round violet-plum berries w/ crisp lilac specular glints + right leaf (y=2..4)
        (3, 2, fol[3]), (4, 2, pnk[4]), (5, 2, pnk[2]), (6, 2, ink[1]),
        (7, 2, pnk[2]), (8, 2, nav[5]), (9, 2, pnk[1]), (10, 2, fol[5]), (11, 2, fol[3]),

        (4, 3, pnk[1]), (5, 3, nav[5]), (6, 3, pnk[2]), (7, 3, pnk[0]),
        (8, 3, pnk[4]), (9, 3, pnk[2]), (10, 3, pnk[1]), (11, 3, ink[1]),

        (4, 4, ink[1]), (5, 4, pnk[2]), (6, 4, pnk[4]), (7, 4, pnk[2]),
        (8, 4, ink[1]), (9, 4, nav[5]), (10, 4, pnk[2]), (11, 4, pnk[0]),

        # Heavy cascading grape cluster draping right over the front wooden rim (y=5..7)
        (4, 5, pnk[2]), (5, 5, pnk[1]), (6, 5, pnk[4]), (7, 5, pnk[2]),
        (8, 5, pnk[4]), (9, 5, pnk[1]), (10, 5, ink[1]),

        (6, 6, pnk[2]), (7, 6, nav[5]), (8, 6, pnk[1]), (9, 6, dw[2]),
        (7, 7, pnk[1]), (8, 7, pnk[0]),
    ])
    return c.save("ai-ogv2-barrel-grape.png")


# =============================================================================
# 8. ai-ogv2-barrel-potato.png — Bumpy golden-tan & warm-ochre earthy potatoes
# =============================================================================
def gen_barrel_potato() -> Path:
    c = make_open_barrel()
    crm, strw, yel, soil = R["cream"], R["straw"], R["yellow"], R["soil"]

    c.paint([
        # High mounded top oblong golden-tan tuber (y=1)
        (5, 1, soil[1]), (6, 1, crm[5]), (7, 1, crm[6]), (8, 1, strw[4]), (9, 1, soil[1]),

        # Bumpy overlapping tubers w/ dark earthy crevices & tiny potato-eye dimples (y=2..3)
        (4, 2, soil[1]), (5, 2, strw[5]), (6, 2, crm[4]), (7, 2, soil[2]),
        (8, 2, strw[3]), (9, 2, crm[5]), (10, 2, yel[4]), (11, 2, soil[1]),

        (4, 3, crm[5]), (5, 3, soil[2]), (6, 3, strw[4]), (7, 3, soil[1]),
        (8, 3, yel[4]), (9, 3, strw[4]), (10, 3, soil[2]), (11, 3, strw[3]),

        # Chunky front tubers separated cleanly from the oak rim by dark soil crevices (y=4..5)
        (4, 4, strw[3]), (5, 4, crm[6]), (6, 4, crm[5]), (7, 4, strw[4]),
        (8, 4, soil[1]), (9, 4, crm[5]), (10, 4, yel[3]), (11, 4, soil[1]),

        (4, 5, soil[0]), (5, 5, strw[4]), (6, 5, soil[2]), (7, 5, strw[3]),
        (8, 5, crm[4]), (9, 5, strw[3]), (10, 5, soil[0]),
    ])
    return c.save("ai-ogv2-barrel-potato.png")


# =============================================================================
# 9. ai-ogv2-barrel-shell.png — Cream, pearl-pink & slate-blue scallops & clams
# =============================================================================
def gen_barrel_shell() -> Path:
    c = make_open_barrel()
    crm, pnk, til, cw, wht = R["cream"], R["pink"], R["tile"], R["coolwhite"], R["white"]
    soil = R["soil"]

    c.paint([
        # Fluted pearl-pink fan scallop crowning the center (y=0..2)
        (6, 0, pnk[2]), (7, 0, pnk[5]), (8, 0, pnk[2]),
        (5, 1, pnk[4]), (6, 1, wht[6]), (7, 1, pnk[3]), (8, 1, pnk[5]), (9, 1, pnk[3]),

        # Left ivory fan scallop + center scallop hinge + right slate-blue clam (y=2..3)
        (3, 2, soil[1]), (4, 2, crm[6]), (5, 2, crm[4]), (6, 2, pnk[4]),
        (7, 2, pnk[5]), (8, 2, pnk[2]), (9, 2, til[4]), (10, 2, cw[5]), (11, 2, til[2]),

        (4, 3, wht[6]), (5, 3, crm[5]), (6, 3, soil[1]), (7, 3, pnk[2]),
        (8, 3, til[1]), (9, 3, til[5]), (10, 3, til[3]), (11, 3, til[1]),

        # Front trio: slate-blue clam left, bright pearl clam center, rose scallop right (y=4..5)
        (4, 4, til[4]), (5, 4, cw[5]), (6, 4, til[2]),
        (7, 4, wht[6]), (8, 4, crm[5]), (9, 4, pnk[5]), (10, 4, pnk[3]), (11, 4, pnk[4]),

        (4, 5, til[2]), (5, 5, til[3]), (6, 5, wht[6]),
        (7, 5, crm[6]), (8, 5, crm[3]), (9, 5, pnk[4]), (10, 5, pnk[2]),
    ])
    return c.save("ai-ogv2-barrel-shell.png")


# =============================================================================
# 10. ai-ogv2-barrel-squid.png — Pale ivory-pink squid & curled tentacles
# =============================================================================
def gen_barrel_squid() -> Path:
    c = make_open_barrel()
    kin, pnk, wht, ink = R["kinari"], R["pink"], R["white"], R["ink"]
    wood, dw = R["wood"], R["darkwood"]

    c.paint([
        # Pointed triangular/spearhead squid tail fin rising at top (y=0..1)
        (6, 0, pnk[1]), (7, 0, pnk[4]), (8, 0, pnk[1]),
        (5, 1, pnk[2]), (6, 1, kin[5]), (7, 1, wht[6]), (8, 1, pnk[4]), (9, 1, pnk[1]),

        # Glossy pale ivory-pink squid mantles + dark squid eyes at collar (y=2..4)
        (4, 2, pnk[2]), (5, 2, kin[5]), (6, 2, wht[6]), (7, 2, kin[5]),
        (8, 2, pnk[3]), (9, 2, kin[5]), (10, 2, pnk[4]), (11, 2, pnk[1]),

        (4, 3, kin[4]), (5, 3, pnk[4]), (6, 3, kin[5]), (7, 3, kin[4]),
        (8, 3, pnk[2]), (9, 3, wht[6]), (10, 3, kin[4]), (11, 3, pnk[2]),

        (4, 4, pnk[3]), (5, 4, kin[5]), (6, 4, ink[0]), (7, 4, kin[4]),
        (8, 4, kin[5]), (9, 4, kin[4]), (10, 4, ink[0]), (11, 4, pnk[3]),

        # Tentacle bases spilling out & curling OVER the front wooden barrel rim (y=5..7)
        (4, 5, kin[5]), (5, 5, pnk[3]), (6, 5, kin[5]), (7, 5, wht[6]),
        (8, 5, pnk[3]), (9, 5, kin[5]), (10, 5, pnk[4]),

        (4, 6, kin[5]), (5, 6, wood[4]), (6, 6, pnk[4]), (7, 6, kin[5]),
        (8, 6, wood[4]), (9, 6, kin[4]), (10, 6, pnk[3]),

        # Curled tentacle tips hanging against upper front barrel staves
        (3, 7, pnk[4]), (4, 7, pnk[2]),
        (6, 7, kin[5]), (7, 7, dw[2]),
        (10, 7, pnk[3]), (11, 7, dw[2]),
    ])
    return c.save("ai-ogv2-barrel-squid.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    builders = [
        gen_barrel_apple,
        gen_barrel_crab,
        gen_barrel_fish,
        gen_barrel_fish_ice,
        gen_barrel_fishg,
        gen_barrel_fishr,
        gen_barrel_grape,
        gen_barrel_potato,
        gen_barrel_shell,
        gen_barrel_squid,
    ]
    for fn in builders:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
