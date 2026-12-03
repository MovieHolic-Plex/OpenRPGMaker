#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b05_prop-bollard.

Generates 6 Gold-standard 3/4 top-down RPG street props for `jp-city`:
  1. jp-ogv2-prop-bollard.png     (16x16, 1x1) - Stainless-steel sidewalk bollard w/ yellow reflective band
  2. jp-ogv2-prop-cat-loaf.png    (16x16, 1x1) - Cozy Japanese alley orange-tabby/calico cat loaf
  3. jp-ogv2-prop-cat-sit.png     (16x16, 1x1) - Alert sitting street calico/tuxedo cat
  4. jp-ogv2-prop-cone.png        (16x16, 1x1) - Vermilion traffic safety cone w/ twin white bands & rubber base
  5. jp-ogv2-prop-garbage-net.png (32x16, 2x1) - Morning curb trash bags under yellow/blue anti-crow net
  6. jp-ogv2-prop-iron-stair.png  (32x64, 2x4) - Apartment exterior steel staircase ascending right/upward

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-prop-bollard.png (16x16, 1x1)
#    Japanese stainless-steel cylindrical sidewalk bollard w/ yellow band
# =============================================================================
def gen_bollard() -> Path:
    c = Canvas(16, 16)
    st, cw, wh = R["steel"], R["coolwhite"], R["white"]
    yel, org = R["yellow"], R["orange"]
    pav = R["pavement"]

    # --- Grounded bottom-right contact shadow (y=13..15, x=5..13) ---
    for sx, sy, inner in [
        (11, 12, False),
        (11, 13, True), (12, 13, True), (13, 13, False),
        (5, 14, False), (6, 14, True), (7, 14, True), (8, 14, True),
        (9, 14, True), (10, 14, True), (11, 14, True), (12, 14, False), (13, 14, False),
        (6, 15, False), (7, 15, False), (8, 15, False), (9, 15, False), (10, 15, False), (11, 15, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    # --- Bolted circular stainless base flange (x=4..11, y=12..14) ---
    # Collar ring at y=12
    for dx, col in enumerate([st[2], st[5], st[6], st[4], st[2], st[0]]):
        c.set(5 + dx, 12, col)
    # Wide circular flange at y=13 with 2 anchor bolt glints
    flange_y13 = [st[1], wh[5], st[5], st[4], st[3], cw[4], st[1], st[0]]
    for dx, col in enumerate(flange_y13):
        c.set(4 + dx, 13, col)
    # Front lip of base plate at y=14
    for dx, col in enumerate([pav[0], st[2], st[3], st[2], st[1], st[0]]):
        c.set(5 + dx, 14, col)

    # --- Brushed stainless cylindrical shaft (x=5..10, y=4..11) ---
    for y in range(4, 12):
        if y == 4:
            # Machined groove directly beneath top dome
            row = [st[1], st[3], st[5], st[3], st[1], st[0]]
        elif y == 5:
            # Upper row of yellow retro-reflective band
            row = [yel[1], yel[5], wh[6], yel[4], org[3], yel[0]]
        elif y == 6:
            # Lower row of yellow retro-reflective band (curved 3/4 wrap)
            row = [yel[1], yel[4], yel[5], yel[3], org[2], yel[0]]
        elif y == 7:
            # Recessed stainless groove ring below reflective tape
            row = [st[1], st[4], st[5], st[3], st[1], st[0]]
        elif y == 10:
            # Subtle machined lower ring groove
            row = [st[1], st[4], cw[4], st[3], st[1], st[0]]
        else:
            # Mirror-brushed vertical stainless cylinder (top-left specular core at x=7)
            row = [st[1], st[5], cw[5] if y == 8 else st[6], st[4], st[2], st[0]]
        for dx, col in enumerate(row):
            c.set(5 + dx, y, col)

    # Subtle side chain-eyelet lug on right of neck (x=11, y=4) & left (x=4, y=4)
    c.set(4, 4, st[3])
    c.set(11, 4, st[1])

    # --- Specular 3/4 Curved Dome Cap (y=1..3) ---
    # Crown y=1 (x=6..9)
    for dx, col in enumerate([st[2], st[6], st[5], st[1]]):
        c.set(6 + dx, 1, col)
    # Upper dome y=2 (x=5..10) with gleaming top-left specular highlight
    for dx, col in enumerate([st[2], wh[6], wh[6], cw[4], st[3], st[1]]):
        c.set(5 + dx, 2, col)
    # Dome shoulder y=3 (x=5..10)
    for dx, col in enumerate([st[2], cw[5], st[6], st[4], st[2], st[0]]):
        c.set(5 + dx, 3, col)

    return c.save("jp-ogv2-prop-bollard.png")


# =============================================================================
# 2. jp-ogv2-prop-cat-loaf.png (16x16, 1x1)
#    Cozy Japanese alley orange-tabby/calico cat in tucked loaf pose (香箱座り)
# =============================================================================
def gen_cat_loaf() -> Path:
    c = Canvas(16, 16)
    org, yel, cha, wd = R["orange"], R["yellow"], R["cha"], R["wood"]
    wh, cw, crm = R["white"], R["coolwhite"], R["cream"]
    pnk, ink = R["pink"], R["ink"]

    # --- Soft grounded floor shadow (bottom & bottom-right, y=11..14) ---
    for sx, sy, inner in [
        (14, 11, False),
        (14, 12, True), (15, 12, False),
        (2, 13, False), (3, 13, True), (4, 13, True), (5, 13, True), (6, 13, True),
        (7, 13, True), (8, 13, True), (9, 13, True), (10, 13, True), (11, 13, True),
        (12, 13, True), (13, 13, True), (14, 13, False),
        (4, 14, False), (5, 14, False), (6, 14, False), (7, 14, False),
        (8, 14, False), (9, 14, False), (10, 14, False), (11, 14, False), (12, 14, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    # --- Plump 3/4 Loaf Body & Striped Back (x=7..13, y=5..12) ---
    # Back arch outline y=5
    c.hline(9, 11, 5, cha[2])
    # y=6: sunlit ginger back + first brown tabby saddle stripe
    for x, col in [(8, orange := org[4]), (9, org[5]), (10, cha[3]), (11, org[4]), (12, cha[1])]:
        c.set(x, 6, col)
    # y=7: rounded back with 2 tabby stripes
    for x, col in [(9, org[5]), (10, cha[3]), (11, org[4]), (12, cha[3]), (13, cha[1])]:
        c.set(x, 7, col)
    # y=8: warm ginger flank + tabby stripe + dark-calico rump spot
    for x, col in [(9, org[4]), (10, org[4]), (11, org[3]), (12, cha[3]), (13, cha[1])]:
        c.set(x, 8, col)
    # y=9: mid loaf flank + curled tail starting on right (x=14)
    for x, col in [(8, org[4]), (9, org[4]), (10, org[3]), (11, cha[3]), (12, org[3]), (13, cha[2]), (14, cha[1])]:
        c.set(x, 9, col)
    # y=10: tucked white chest bib (x=2..7) + warm ginger haunch (x=8..11) + curled tail (x=12..14)
    row10 = [
        (2, cha[1]), (3, wh[6]), (4, wh[6]), (5, cw[3]), (6, wh[6]), (7, wh[5]),
        (8, org[3]), (9, org[3]), (10, org[2]), (11, cha[2]),
        (12, cha[1]), (13, org[4]), (14, cha[1]),
    ]
    for x, col in row10:
        c.set(x, 10, col)
    # y=11: folded "bread-loaf" front paw nubbins (x=3..7) + haunch fold + striped tail w/ white tip
    row11 = [
        (2, cha[0]), (3, wh[5]), (4, wh[6]), (5, cw[2]), (6, wh[5]), (7, crm[4]),
        (8, cha[3]), (9, cha[2]), (10, org[2]), (11, cha[2]),
        (12, org[3]), (13, wh[5]), (14, cha[0]),
    ]
    for x, col in row11:
        c.set(x, 11, col)
    # y=12: warm chestnut tucked base contour (zero pure black)
    for x, col in [
        (3, cha[0]), (4, cha[1]), (5, wd[0]), (6, cha[1]), (7, cha[0]),
        (8, wd[0]), (9, cha[1]), (10, cha[0]), (11, cha[1]), (12, cha[0]), (13, wd[0]),
    ]:
        c.set(x, 12, col)

    # --- Cozy Cat Head, Pointed Ears & Expressive Tabby Face (x=1..8, y=3..9) ---
    # y=3: Crisp pointed ear tips at x=2..3 and x=7..8
    c.set(2, 3, cha[2]); c.set(3, 3, cha[3])
    c.set(7, 3, cha[2]); c.set(8, 3, cha[1])

    # y=4: Pink inner ears + ginger crown w/ center tabby forehead stripe (x=5)
    for x, col in [
        (2, cha[1]), (3, pnk[4]), (4, org[4]), (5, cha[3]), (6, org[4]), (7, pnk[3]), (8, cha[1])
    ]:
        c.set(x, 4, col)

    # y=5: Warm sunlit forehead & tabby brow
    for x, col in [
        (2, cha[1]), (3, org[5]), (4, yel[4]), (5, cha[3]), (6, org[4]), (7, org[3]), (8, cha[1])
    ]:
        c.set(x, 5, col)

    # y=6: Fluffy cheeks widening to x=1..8
    for x, col in [
        (1, cha[1]), (2, org[5]), (3, org[4]), (4, crm[5]), (5, org[4]), (6, crm[5]), (7, org[4]), (8, cha[2])
    ]:
        c.set(x, 6, col)

    # y=7: Crisp lively dark eyes at x=3 and x=7 with cream muzzle bridge
    for x, col in [
        (1, cha[1]), (2, org[4]), (3, ink[0]), (4, crm[5]), (5, wh[6]), (6, crm[5]), (7, ink[0]), (8, cha[2])
    ]:
        c.set(x, 7, col)

    # y=8: Plump snowy whisker pads & tiny pink nose at (5, 8)
    for x, col in [
        (2, cha[1]), (3, wh[6]), (4, wh[6]), (5, pnk[3]), (6, wh[6]), (7, wh[5]), (8, cha[2])
    ]:
        c.set(x, 8, col)

    # y=9 (x=2..7): Fluffy white upper chest bib right under chin
    for x, col in [(2, cha[1]), (3, wh[5]), (4, wh[6]), (5, wh[5]), (6, wh[6]), (7, crm[4])]:
        c.set(x, 9, col)

    return c.save("jp-ogv2-prop-cat-loaf.png")


# =============================================================================
# 3. jp-ogv2-prop-cat-sit.png (16x16, 1x1)
#    Alert sitting Japanese street calico/tuxedo cat (三毛猫)
# =============================================================================
def gen_cat_sit() -> Path:
    c = Canvas(16, 16)
    wh, cw, crm = R["white"], R["coolwhite"], R["cream"]
    kuro, ink = R["kuro"], R["ink"]
    org, cha, pnk = R["orange"], R["cha"], R["pink"]

    # --- Grounded contact shadow (y=12..14, x=3..13) ---
    for sx, sy, inner in [
        (12, 12, True), (13, 12, False),
        (3, 13, False), (11, 13, True), (12, 13, True), (13, 13, False),
        (4, 14, False), (5, 14, True), (6, 14, True), (7, 14, True),
        (8, 14, True), (9, 14, True), (10, 14, True), (11, 14, False), (12, 14, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    # --- Upright Alert Ears & Tricolor Calico Head (x=3..9, y=1..7) ---
    # y=1: Tall pointed ear tips (left ginger, right tuxedo-charcoal)
    c.set(3, 1, cha[2])
    c.set(9, 1, kuro[1])

    # y=2: Upper ears
    c.set(3, 2, cha[2]); c.set(4, 2, org[4])
    c.set(8, 2, kuro[2]); c.set(9, 2, kuro[0])

    # y=3: Pink inner ears + calico forehead blaze
    for x, col in [
        (3, cha[1]), (4, pnk[4]), (5, org[4]), (6, wh[6]), (7, kuro[2]), (8, pnk[3]), (9, kuro[0])
    ]:
        c.set(x, 3, col)

    # y=4: Asymmetric ginger & charcoal brow patches over snowy white face
    for x, col in [
        (3, cha[2]), (4, org[4]), (5, org[3]), (6, wh[6]), (7, kuro[2]), (8, kuro[1]), (9, kuro[0])
    ]:
        c.set(x, 4, col)

    # y=5: Alert forward-looking eyes at x=4 and x=8
    for x, col in [
        (3, cha[1]), (4, ink[0]), (5, wh[6]), (6, wh[6]), (7, wh[5]), (8, ink[0]), (9, kuro[0])
    ]:
        c.set(x, 5, col)

    # y=6: Snowy cheeks + tiny pink nose at (6, 6)
    for x, col in [
        (3, cw[1]), (4, wh[6]), (5, wh[6]), (6, pnk[3]), (7, wh[6]), (8, wh[5]), (9, kuro[1])
    ]:
        c.set(x, 6, col)

    # y=7: Neat chin & neck collar transition
    for x, col in [(4, cw[1]), (5, wh[6]), (6, wh[5]), (7, wh[5]), (8, cw[3]), (9, kuro[1])]:
        c.set(x, 7, col)

    # --- Proud White Chest Bib, Calico Back & Curled Tail Around Paws (y=8..13) ---
    # y=8: Fluffy white chest bib + ginger shoulder patch + raised calico tail tip at (13, 8)
    for x, col in [
        (4, cw[1]), (5, wh[6]), (6, wh[6]), (7, wh[5]), (8, org[4]), (9, org[3]), (10, cha[1]),
        (13, org[4]),
    ]:
        c.set(x, 8, col)

    # y=9: Chest + ginger saddle + hooked dark tail tip (x=12..13)
    for x, col in [
        (4, cw[1]), (5, wh[6]), (6, wh[6]), (7, wh[5]), (8, org[4]), (9, org[2]), (10, cha[1]),
        (12, kuro[2]), (13, kuro[1]),
    ]:
        c.set(x, 9, col)

    # y=10: Straight front legs w/ subtle center seam + charcoal hip patch + tail curve
    for x, col in [
        (4, cw[1]), (5, wh[6]), (6, cw[3]), (7, wh[5]), (8, crm[4]), (9, kuro[2]), (10, kuro[1]),
        (12, kuro[2]), (13, kuro[0]),
    ]:
        c.set(x, 10, col)

    # y=11: Lower front legs + seated haunch + tail sweeping in from right
    for x, col in [
        (4, cw[1]), (5, wh[6]), (6, cw[2]), (7, wh[5]), (8, cw[4]), (9, kuro[2]), (10, kuro[1]),
        (11, kuro[2]), (12, kuro[0]),
    ]:
        c.set(x, 11, col)

    # y=12: Dainty white front paws + charcoal tail curling snugly forward around paws
    for x, col in [
        (4, cw[0]), (5, wh[6]), (6, cw[2]), (7, wh[6]),
        (8, kuro[3]), (9, kuro[2]), (10, kuro[1]), (11, kuro[0]),
    ]:
        c.set(x, 12, col)

    # y=13: Grounded front paws & curled tail tip resting in front of haunch
    for x, col in [
        (4, cw[0]), (5, wh[4]), (6, cw[1]), (7, wh[4]),
        (8, org[3]), (9, kuro[1]), (10, kuro[0]),
    ]:
        c.set(x, 13, col)

    return c.save("jp-ogv2-prop-cat-sit.png")


# =============================================================================
# 4. jp-ogv2-prop-cone.png (16x16, 1x1)
#    Vermilion Japanese traffic safety cone w/ twin reflective white bands
# =============================================================================
def gen_cone() -> Path:
    c = Canvas(16, 16)
    red, org, mpl = R["red"], R["orange"], R["maple"]
    wh, cw = R["white"], R["coolwhite"]
    kuro, asp = R["kuro"], R["asphalt"]

    # --- Grounded bottom-right contact shadow (y=12..15, x=3..14) ---
    for sx, sy, inner in [
        (13, 12, False),
        (13, 13, True), (14, 13, False),
        (3, 14, False), (4, 14, True), (5, 14, True), (6, 14, True), (7, 14, True),
        (8, 14, True), (9, 14, True), (10, 14, True), (11, 14, True), (12, 14, True),
        (13, 14, True), (14, 14, False),
        (5, 15, False), (6, 15, False), (7, 15, False), (8, 15, False),
        (9, 15, False), (10, 15, False), (11, 15, False), (12, 15, False),
    ]:
        c.shadow(sx, sy, inner=inner)

    # --- Weighted Dark Rubber Base Collar (コーンベット) + Red Flange Corners (y=11..14) ---
    # y=11: back edge of rubber weight ring (x=4..11)
    for dx, col in enumerate([kuro[2], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1], kuro[1], kuro[0]]):
        c.set(4 + dx, 11, col)
    # y=12: rubber weight ring + vermilion plastic base corners peeking at x=2, 13
    row12 = [
        (2, red[2]), (3, kuro[3]), (4, asp[4]), (5, kuro[2]), (6, kuro[2]),
        (7, kuro[1]), (8, kuro[1]), (9, kuro[1]), (10, kuro[0]), (11, kuro[0]),
        (12, kuro[0]), (13, mpl[0]),
    ]
    for x, col in row12:
        c.set(x, 12, col)
    # y=13: full 3/4 width of weighted rubber collar over red base flange
    row13 = [
        (2, red[1]), (3, red[3]), (4, kuro[3]), (5, asp[3]), (6, kuro[2]),
        (7, kuro[2]), (8, kuro[1]), (9, kuro[1]), (10, kuro[0]), (11, kuro[0]),
        (12, red[1]), (13, mpl[0]),
    ]
    for x, col in row13:
        c.set(x, 13, col)
    # y=14: front lip of weighted base (x=3..12)
    for dx, col in enumerate([mpl[0], red[2], kuro[1], kuro[1], kuro[0], kuro[0], kuro[0], kuro[0], red[1], mpl[0]]):
        c.set(3 + dx, 14, col)

    # --- Tapered Vermilion Cone Body & Twin Reflective White Bands (y=1..11) ---
    # y=1: truncated cone tip rim (x=7..8)
    c.set(7, 1, red[4]); c.set(8, 1, red[2])
    # y=2: 3/4 hollow cone tip mouth (x=6..9)
    for dx, col in enumerate([red[3], red[5], red[1], red[1]]):
        c.set(6 + dx, 2, col)
    # y=3: sunlit upper vermilion neck (x=6..9)
    for dx, col in enumerate([red[2], org[4], red[3], red[1]]):
        c.set(6 + dx, 3, col)

    # y=4..5: Reflective White Band #1 (x=5..10)
    for dx, col in enumerate([cw[2], wh[6], wh[6], cw[5], cw[3], cw[0]]):
        c.set(5 + dx, 4, col)
    for dx, col in enumerate([cw[1], wh[5], wh[6], cw[4], cw[2], cw[0]]):
        c.set(5 + dx, 5, col)

    # y=6..7: Middle vivid vermilion band (widening 6px -> 8px)
    for dx, col in enumerate([red[2], red[5], red[4], red[3], red[2], red[0]]):
        c.set(5 + dx, 6, col)
    for dx, col in enumerate([red[1], red[4], org[4], red[4], red[3], red[2], red[1], red[0]]):
        c.set(4 + dx, 7, col)

    # y=8..9: Reflective White Band #2 (x=4..11, subtle 3/4 elliptical curve)
    for dx, col in enumerate([cw[1], wh[6], wh[6], wh[5], cw[4], cw[3], cw[1], cw[0]]):
        c.set(4 + dx, 8, col)
    for dx, col in enumerate([red[1], wh[5], wh[6], wh[5], cw[4], cw[3], cw[1], red[0]]):
        c.set(4 + dx, 9, col)

    # y=10..11: Lower vermilion cone flare nestled into dark rubber weight ring
    for dx, col in enumerate([red[1], red[4], red[5], red[4], red[3], red[2], red[1], red[0]]):
        c.set(4 + dx, 10, col)
    for dx, col in enumerate([red[3], red[4], red[3], red[2], red[1], red[0]]):
        c.set(5 + dx, 11, col)

    return c.save("jp-ogv2-prop-cone.png")


# =============================================================================
# 5. jp-ogv2-prop-garbage-net.png (32x16, 2x1)
#    Japanese morning curb trash bags under crisp yellow/blue anti-crow net
# =============================================================================
def gen_garbage_net() -> Path:
    c = Canvas(32, 16)
    wh, cw, crm = R["white"], R["coolwhite"], R["cream"]
    blu, nav, gls = R["blue"], R["navy"], R["glass"]
    yel, org, pnk = R["yellow"], R["orange"], R["pink"]
    st = R["steel"]

    # --- Grounded bottom-right contact shadow (y=13..15, x=2..30) ---
    for x in range(2, 31):
        c.shadow(x, 14, inner=(3 <= x <= 29))
        if 4 <= x <= 29:
            c.shadow(x, 15, inner=False)
    c.shadow(30, 12, inner=False)
    c.shadow(30, 13, inner=True)

    # --- Sculpt 5 distinct plump translucent trash bags in 3/4 cluster ---
    # Each bag: (cx, cy, rx, ry, kind) painted back-to-front so front bags overlap cleanly
    bags = [
        (9.5, 6.2, 5.2, 3.8, "white_warm"),   # Back-left burnable bag
        (19.5, 6.2, 5.4, 3.8, "white_cool"),  # Back-right burnable bag
        (6.8, 9.5, 5.2, 4.0, "white_front"),  # Front-left white bag
        (15.2, 9.6, 5.6, 4.2, "white_pink"),  # Front-center white bag
        (23.8, 9.5, 5.2, 4.0, "blue_recyc"),  # Front-right translucent blue bag
    ]

    bag_mask: set[tuple[int, int]] = set()

    for cx, cy, rx, ry, kind in bags:
        for y in range(2, 14):
            for x in range(2, 30):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 > 1.0:
                    continue
                bag_mask.add((x, y))
                # Light vector from top-left (-0.6, -0.7)
                lit = -(dx * 0.55 + dy * 0.65)
                is_rim = d2 > 0.74

                if kind == "blue_recyc":
                    if is_rim:
                        col = blu[2] if lit > 0 else blu[1]
                    elif lit > 0.35:
                        col = gls[6] if (x + y) % 3 == 0 else blu[5]
                    elif lit > -0.1:
                        col = gls[5] if (x * 2 + y) % 5 == 0 else blu[4]
                    else:
                        col = blu[3] if dy < 0.5 else blu[2]
                else:
                    if is_rim:
                        col = cw[2] if lit > 0.1 else cw[1]
                    elif lit > 0.38:
                        col = wh[6]
                    elif lit > 0.05:
                        # Subtle translucent household contents muted inside bag
                        if kind == "white_warm" and (x == int(cx) and y == int(cy)):
                            col = crm[5]
                        elif kind == "white_pink" and (abs(x - 15) <= 1 and y == 9):
                            col = pnk[5] if x == 15 else crm[5]
                        else:
                            col = wh[5]
                    elif lit > -0.30:
                        col = cw[4] if kind != "white_warm" else crm[4]
                    else:
                        col = cw[3] if dy < 0.55 else cw[2]
                c.set(x, y, col)

    # Crisp bunny-ear tied bag knots peeking along top ridge & shoulders
    knots = [
        # Back-left white bag knot (around x=9, y=1..2)
        (8, 1, wh[6]), (10, 1, wh[5]), (9, 2, cw[3]), (8, 2, wh[5]), (10, 2, cw[4]),
        # Back-right white bag knot (around x=19, y=1..2)
        (18, 1, wh[6]), (20, 1, cw[5]), (19, 2, cw[3]), (18, 2, wh[5]), (20, 2, cw[4]),
        # Front-left bag knot ears (around x=5, y=4)
        (4, 4, wh[6]), (6, 4, wh[5]), (5, 5, cw[3]),
        # Front-center bag knot ears (around x=15, y=4)
        (14, 4, wh[6]), (16, 4, wh[6]), (15, 5, cw[3]),
        # Front-right translucent blue bag knot (around x=25, y=4)
        (24, 4, gls[6]), (26, 4, blu[5]), (25, 5, blu[3]),
    ]
    for kx, ky, kcol in knots:
        c.set(kx, ky, kcol)

    # --- Drape Crisp Woven Yellow Anti-Crow Net (カラスよけネット) ---
    # Net covers y=3..13 across the bag mound with clean 5px diagonal diamond lattice
    net_pixels: set[tuple[int, int]] = set()
    for (x, y) in bag_mask:
        if y >= 3:
            net_pixels.add((x, y))
    # Skirt flare where net drapes down onto curb at bottom corners
    for x in range(2, 30):
        if 3 <= x <= 28:
            net_pixels.add((x, 12))
        if 2 <= x <= 29:
            net_pixels.add((x, 13))

    for (x, y) in sorted(net_pixels):
        if y >= 12:
            continue  # y=12..13 will get the weighted blue perimeter hem
        # Outer left/right sloped border of net gets royal-blue binding trim
        if (x - 1, y) not in net_pixels or (x + 1, y) not in net_pixels:
            c.set(x, y, blu[4] if x < 16 else blu[2])
            continue
        # Upper scalloped rim of the net (y=3 or top boundary)
        if (x, y - 1) not in net_pixels and y <= 5:
            if x % 2 == 0:
                c.set(x, y, blu[4] if x < 20 else blu[3])
            else:
                c.set(x, y, yel[5] if x < 20 else yel[4])
            continue

        # Clean 1px 45-degree diamond weave — leaves open 3x3 translucent bag windows!
        d_pos = (x + y) % 5 == 0
        d_neg = (x - y + 20) % 5 == 0
        if d_pos or d_neg:
            # Shade yellow strand by global mound lighting (top-left sunlit -> bottom-right shaded)
            if d_pos and d_neg:
                # Woven knot intersection highlight
                col = yel[5] if x < 22 else yel[4]
            elif x + y < 19:
                col = yel[5]
            elif x > 23 or y >= 11:
                col = yel[3] if x < 26 else yel[2]
            else:
                col = yel[4]
            c.set(x, y, col)

    # --- Weighted Royal-Blue Perimeter Lead-Rope Hem along Curb (y=12..13, x=2..29) ---
    for x in range(2, 30):
        # Slight natural wave in the heavy weighted rope hugging the sidewalk
        wave = 1 if (x in (6, 7, 15, 16, 24, 25)) else 0
        # y=12: transition from net skirt into blue hem
        if wave == 0:
            c.set(x, 12, blu[4] if x < 18 else blu[3])
        else:
            # Show tiny yellow net triangle above dipped rope segment
            c.set(x, 12, yel[4] if (x % 2 == 0) else blu[3])
        # y=13: weighted bottom blue rope + metallic/yellow lead-sinker beads every 6px
        if x in (2, 29):
            c.set(x, 13, nav[1])
        elif x % 6 == 4:
            c.set(x, 13, yel[4] if x < 20 else st[5])  # weighted lead-core grommet/bead
        else:
            c.set(x, 13, blu[3] if x < 16 else (nav[2] if x < 25 else nav[1]))

    # Crisp small white/blue collection tag on front-left corner of net (x=4..6, y=10..11)
    c.set(4, 10, blu[3]); c.set(5, 10, wh[6]); c.set(6, 10, wh[5])
    c.set(4, 11, blu[2]); c.set(5, 11, wh[5]); c.set(6, 11, cw[3])

    return c.save("jp-ogv2-prop-garbage-net.png")


# =============================================================================
# 6. jp-ogv2-prop-iron-stair.png (32x64, 2x4)
#    Japanese apartment exterior steel staircase (ascending right/upward)
# =============================================================================
def gen_iron_stair() -> Path:
    c = Canvas(32, 64)
    st, ibu, kuro = R["steel"], R["ibushi"], R["kuro"]
    cw, wh, til = R["coolwhite"], R["white"], R["tile"]
    con, pav = R["concrete"], R["pavement"]
    cha, brk = R["cha"], R["brick"]

    # --- 1. Opaque Grounded Contact Shadow (y=58..63, x=2..31) ---
    # Shadow under left entry pad, diagonal under-stair cast shadow, & under right support piers
    for y in range(59, 63):
        for x in range(3, 31):
            if y == 62 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 61 and 4 <= x <= 29))
    for x in range(14, 30):
        c.shadow(x, 58, inner=(x <= 28))
    c.shadow(30, 58, inner=False)

    # --- 2. Structural Support Columns, Diagonal X-Braces & Concrete Footings ---
    # Concrete foundation pier blocks (基礎ブロック) at ground level y=57..60:
    #   Left stair foot pad (x=2..15, y=58..60)
    #   Mid-inner column pier (x=15..18, y=56..59)
    #   Right outer column pier (x=26..29, y=56..59)
    for px0, px1, py0, py1 in [(15, 18, 56, 59), (26, 29, 56, 59)]:
        c.hline(px0, px1, py0, con[5])
        c.hline(px0, px1, py0 + 1, con[3])
        c.hline(px0, px1, py1 - 1, con[1])
        c.hline(px0, px1, py1, pav[0])

    # Vertical dark-slate painted H-beam steel columns under the upper 2F landing:
    #   Back-left landing column: x=13..14, y=16..42 (tucks behind ascending stair)
    #   Mid-front column: x=16..17, y=28..56
    #   Right-rear column: x=24..25, y=16..55 (recessed darker steel)
    #   Right-front main column: x=27..28, y=15..56
    for y in range(16, 56):
        c.set(24, y, kuro[1])
        c.set(25, y, kuro[0])
    for y in range(15, 57):
        c.set(27, y, st[3] if y % 8 != 0 else cha[3])  # subtle rust patina at splice bolts
        c.set(28, y, kuro[1])
        c.set(29, y, kuro[0])
    for y in range(24, 57):
        c.set(16, y, st[2] if y % 9 != 0 else cha[2])
        c.set(17, y, kuro[0])

    # Horizontal steel tie-beam at mid-height (y=36..37, x=16..28)
    c.hline(16, 28, 36, st[3])
    c.hline(16, 28, 37, kuro[0])
    # Rust-tinted bolted gusset plates at column/tie-beam joints
    c.set(17, 36, cha[3]); c.set(27, 36, brk[3])

    # Authentic Japanese seismic X-bracing (鉄骨ブレース) in upper bay (y=17..35) & lower bay (y=38..55)
    for bay_y0, bay_y1 in [(17, 35), (38, 55)]:
        span_h = bay_y1 - bay_y0
        for dy in range(span_h + 1):
            y = bay_y0 + dy
            x_diag1 = 17 + round(dy * 9.0 / span_h)
            x_diag2 = 26 - round(dy * 9.0 / span_h)
            if c.get(x_diag1, y)[3] == 0:
                c.set(x_diag1, y, st[2])
            if c.get(x_diag2, y)[3] == 0:
                c.set(x_diag2, y, kuro[2])
        # Center turnbuckle gusset plate where X-braces cross
        mid_y = (bay_y0 + bay_y1) // 2
        c.rect(21, mid_y - 1, 22, mid_y, st[3])
        c.set(21, mid_y, cha[3])

    # --- 3. Upper 2F Landing Platform (踊り場, x=12..29, y=5..16) ---
    # Heavy dark-slate steel perimeter I-beam fascia under landing (y=14..16, x=12..29)
    c.hline(12, 29, 14, st[2])
    c.hline(12, 29, 15, kuro[1])
    c.hline(12, 29, 16, kuro[0])
    # Weathered rust-patina corner splice plates & rivets on landing girder
    for rx in (13, 14, 21, 27, 28):
        c.set(rx, 14, cha[3] if rx % 2 == 1 else brk[2])
    c.set(15, 15, brk[2]); c.set(27, 15, cha[2])

    # 3/4 Diamond-Tread Steel Landing Deck (縞鋼板, x=12..29, y=5..13)
    for y in range(5, 14):
        for x in range(12, 30):
            if x == 12 or x == 29:
                c.set(x, y, st[2] if x == 12 else kuro[1])
            elif y == 5:
                c.set(x, y, st[2])
            elif y == 13:
                # Crisp sunlit front landing nosing lip
                c.set(x, y, st[6] if x < 21 else st[5])
            elif x == 21:
                # Welded steel deck plate seam
                c.set(x, y, st[2])
            else:
                # Diamond-plate checker texture with top-left metallic sheen
                checker = (x + y) % 3 == 0 and (x % 2 == (y % 2))
                if checker:
                    col = cw[4] if (x + y < 28) else st[5]
                else:
                    col = st[4] if (x + y < 31) else ibu[3]
                c.set(x, y, col)

    # --- 4. Left/Back Sloped Steel Stringer & Handrail (behind steps, ascending right/upward) ---
    # Ascends from ground (x=2, y=56) up-and-right to upper landing (x=12, y=14)
    for s in range(11):
        sx = 2 + s
        sy_top = 54 - s * 4
        # Back steel channel stringer (x = sx..sx+1, y = sy_top-1 .. sy_top+3)
        c.vline(sx, sy_top - 1, sy_top + 2, st[4] if s % 3 != 2 else cha[4])
        c.vline(sx - 1, sy_top, sy_top + 3, kuro[1])
        # Back vertical tubular balusters at every 2nd step
        if s in (0, 2, 4, 6, 8, 10):
            c.vline(sx, sy_top - 7, sy_top - 2, st[3])
            c.vline(sx - 1, sy_top - 6, sy_top - 1, kuro[1])

    # Continuous sloped back tubular handrail & knee rail (from (2, 47) to (12, 7))
    for dx in range(11):
        rx = 2 + dx
        ry = round(47 - dx * 4.0)
        c.set(rx, ry, st[6])          # sunlit top tubular pipe
        c.set(rx, ry + 1, st[3])      # pipe underside
        c.set(rx, ry + 4, st[4])      # mid safety rail

    # --- 5. Bottom-Left Precast Concrete Entry Pad & 11 Diamond-Tread Metal Steps ---
    # Concrete threshold pad at bottom-left (x=2..15, y=58..60)
    c.hline(2, 15, 58, con[5])
    c.set(2, 58, con[3]); c.set(15, 58, con[2])
    c.hline(2, 15, 59, con[3])
    c.hline(2, 15, 60, pav[1])
    c.set(3, 59, cha[2]); c.set(14, 59, cha[2])  # steel anchor shoe rust stain

    # 11 ascending 3/4 diamond-tread metal steps (s=0 at bottom-left -> s=10 meeting upper landing)
    for s in range(11):
        x0 = 3 + s
        x1 = 14 + s  # 12px wide walkable metal step!
        yt = 54 - s * 4  # 3px deep top tread (yt..yt+2) + 1px dark open-riser shadow (yt+3)

        for x in range(x0, x1 + 1):
            # Back row of tread (tucked into shadow of step above)
            c.set(x, yt, st[2] if x < x0 + 8 else ibu[2])
            # Middle row: diamond-tread checker specular glints
            is_glint = ((x + s) % 2 == 0)
            if is_glint:
                c.set(x, yt + 1, st[5] if x < x0 + 7 else ibu[4])
            else:
                c.set(x, yt + 1, st[4] if x < x0 + 8 else st[3])
            # Front row: crisp bright anti-slip nosing bevel!
            if x == x0:
                c.set(x, yt + 2, st[4])
            elif x < x0 + 5:
                c.set(x, yt + 2, cw[4] if (s % 2 == 0 and x == x0 + 2) else st[6])
            elif x < x1:
                c.set(x, yt + 2, st[5])
            else:
                c.set(x, yt + 2, cha[4] if s in (2, 6, 9) else st[4])
            # Open-riser recessed dark shadow directly beneath nosing (gives unmistakable 3D steps!)
            c.set(x, yt + 3, kuro[0] if x > x0 + 2 else st[0])

    # --- 6. Front/Right Dark-Slate & Rust-Tinted Channel Stringer (ササラ桁) ---
    # Runs cleanly along the front-right ends of all 11 steps from (14, 57) up to (25, 14)
    for dy in range(45):
        y_str = 58 - dy
        x_str = 14 + (dy * 11) // 44
        # 3px thick structural steel stringer channel: sunlit top bevel + slate web + dark bottom flange
        c.set(x_str, y_str - 2, st[5] if dy % 12 != 5 else cha[5])
        if dy % 11 in (3, 4):
            # Rust-tinted bolted splice plate & weathered patina along outer stringer
            c.set(x_str, y_str - 1, brk[3] if dy % 2 == 0 else cha[3])
            c.set(x_str + 1, y_str - 1, cha[2])
        else:
            c.set(x_str, y_str - 1, til[1] if dy % 3 == 0 else kuro[2])
            c.set(x_str + 1, y_str - 1, kuro[1])
        c.set(x_str, y_str, kuro[0])
        c.set(x_str + 1, y_str, kuro[0])

    # --- 7. Front/Right Tubular Steel Safety Railing & Upper Landing Guardrail ---
    # Upper landing back guardrail (x=12..29, y=1..5)
    c.hline(12, 29, 1, st[6])     # gleaming top tubular rail
    c.set(13, 1, wh[5]); c.set(14, 1, cw[5])
    c.hline(12, 29, 2, kuro[1])   # rail underside
    c.hline(13, 28, 3, st[4])     # horizontal mid-rail
    for bx in (12, 17, 23, 29):
        c.vline(bx, 1, 5, st[4] if bx < 25 else st[3])
        if bx < 29:
            c.vline(bx + 1, 2, 5, kuro[1])

    # Upper landing right-end guardrail (x=28..29, y=2..13)
    c.vline(29, 2, 13, st[4])
    c.vline(30, 2, 14, kuro[0])
    c.vline(28, 6, 12, st[3])

    # Front-right landing newel post at (25, 7..14) connecting stair handrail to landing front rail
    c.hline(25, 29, 8, st[6])     # front-right landing top rail segment
    c.hline(25, 29, 9, kuro[1])
    c.hline(25, 29, 11, st[4])    # front-right landing mid-rail
    c.vline(25, 8, 14, st[5])
    c.vline(26, 9, 14, kuro[1])

    # Vertical balusters rising from front/right sloped stringer (at s = 0, 2, 4, 6, 8)
    for s in (0, 2, 4, 6, 8):
        bx = 15 + s
        by_bot = 55 - s * 4
        by_top = by_bot - 7
        c.vline(bx, by_top, by_bot, st[4] if s < 6 else st[5])
        c.vline(bx + 1, by_top + 1, by_bot, kuro[1])
    # Extra sturdy bottom newel post cap at ground entry (x=15..16, y=48..57)
    c.set(15, 48, wh[6])
    c.set(16, 48, st[4])

    # Continuous sloped front/right tubular handrail & mid-rail from (15, 48) up-and-right to (25, 8)
    for dy in range(41):
        ry = 48 - dy
        rx = 15 + (dy * 10) // 40
        # Gleaming sunlit top handrail pipe
        c.set(rx, ry, wh[5] if dy % 7 == 0 else st[6])
        c.set(rx + 1, ry, st[3])
        c.set(rx, ry + 1, kuro[1])
        # Parallel mid-rail 4px lower
        c.set(rx, ry + 4, st[4])
        c.set(rx + 1, ry + 4, kuro[1])

    return c.save("jp-ogv2-prop-iron-stair.png")


def main() -> None:
    generated = [
        gen_bollard(),
        gen_cat_loaf(),
        gen_cat_sit(),
        gen_cone(),
        gen_garbage_net(),
        gen_iron_stair(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name:30s} {im.width:2d}x{im.height:<2d}")


if __name__ == "__main__":
    main()
