#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 32 (b32_sc).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-sc-back-locker.png (48x32, 3x2) - Classroom rear wooden cubby lockers (6x2) + 2 bags
  2. jp-ogv2-in-sc-piano.png       (32x48, 2x3) - Music room black grand piano (wing lid, keys, 3 legs, pedals)
  3. jp-ogv2-in-sc-washstand.png   (48x32, 3x2) - Corridor stainless steel trough washstand (pipe, 4 taps)
  4. jp-ogv2-in-sc-water-tank.png  (32x48, 2x3) - Rooftop elevated FRP panel water tank (stand, hatch, ladder)
  5. jp-ogv2-in-sc-blackboard.png  (64x32, 4x2) - Classroom green blackboard (wood frame, chalk tray, lines/circles)
  6. jp-ogv2-in-sh-consult.png     (16x16, 1x1) - Pharmacy glass showcase consultation counter

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-sc-back-locker.png (48x32, 3x2) - Classroom Rear Lockers (6x2)
# =============================================================================
def gen_sc_back_locker() -> Path:
    c = Canvas(48, 32)
    wood, cedar, dw, fw = R["wood"], R["cedar"], R["darkwood"], R["floorwood"]
    navy, blue, teal = R["navy"], R["blue"], R["teal"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    grn, white, cw, cream = R["green"], R["white"], R["coolwhite"], R["cream"]
    kuro, steel = R["kuro"], R["steel"]

    # --- Ground Contact Shadow (bottom y=30..31 & right x=47) ---
    for y in range(29, 32):
        for x in range(1, 48):
            if y == 31 and (x < 2 or x > 46):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 46))
    for y in range(12, 30):
        c.shadow(47, y, inner=(y >= 18))

    # --- 3/4 Top Wooden Counter Plane (x=0..46, y=9..15, 7px deep) ---
    for y in range(9, 16):
        for x in range(0, 47):
            if y == 9:
                # Top back outline (material-tinted dark wood)
                c.set(x, y, wood[1] if x < 24 else wood[0])
            elif x == 0:
                c.set(x, y, wood[1] if y < 14 else wood[2])
            elif x == 46:
                c.set(x, y, wood[0])
            elif y == 15:
                # Crisp sunlit front-top wooden lip bevel
                if x in (15, 31):
                    c.set(x, y, cedar[4])  # subtle unit seam across 3 joined cabinets
                elif x < 18:
                    c.set(x, y, cedar[6])
                elif x < 34:
                    c.set(x, y, cedar[5])
                else:
                    c.set(x, y, cedar[4])
            elif y == 10:
                # Back inner bevel highlight
                c.set(x, y, cedar[5] if x < 28 else cedar[4])
            else:
                # Rich horizontal school beech/cedar plank grain
                unit_seam = x in (15, 31)
                if unit_seam:
                    c.set(x, y, wood[3] if y < 13 else wood[4])
                else:
                    plank_row = y in (12,)
                    grain = ((x * 3 + y * 5) % 7 == 0)
                    lit = (x + y < 28)
                    shd = (x > 36 and y > 12)
                    if plank_row and (x % 5 != 0):
                        c.set(x, y, cedar[3] if not lit else cedar[4])
                    elif lit:
                        c.set(x, y, cedar[5] if not grain else cedar[6])
                    elif shd:
                        c.set(x, y, cedar[3] if not grain else wood[4])
                    else:
                        c.set(x, y, cedar[4] if not grain else fw[4])

    # --- Front Vertical Open Cubbies: 6 columns x 2 tiers (x=0..46, y=16..29) ---
    # Base dark interior fill
    c.rect(0, 16, 46, 29, dw[0])

    # Cubby column x-ranges (each 6px wide):
    # Unit 1: [2..7], [9..14] | Unit 2: [17..22], [24..29] | Unit 3: [32..37], [39..44]
    cubby_cols = [(2, 7), (9, 14), (17, 22), (24, 29), (32, 37), (39, 44)]

    # Paint empty 3/4 recessed wooden cubby interiors first (angled floor + shaded side wall)
    for cx0, cx1 in cubby_cols:
        for row_y0, row_y1 in [(16, 21), (23, 27)]:
            for y in range(row_y0, row_y1 + 1):
                for x in range(cx0, cx1 + 1):
                    if y == row_y0:
                        c.set(x, y, dw[0])  # deep top overhang shadow
                    elif y == row_y1:
                        # Visible 3/4 wooden cubby floor strip
                        c.set(x, y, cedar[2] if x < cx0 + 4 else wood[2])
                    elif y == row_y1 - 1:
                        c.set(x, y, wood[2] if x < cx0 + 3 else dw[2])
                    elif x == cx0:
                        # Slightly shaded left inner partition wall
                        c.set(x, y, dw[1])
                    else:
                        c.set(x, y, dw[0] if y == row_y0 + 1 else dw[1])

    # Vertical frame stiles & partition dividers (y=16..28)
    for y in range(16, 29):
        # Left outer frame (x=0..1)
        c.set(0, y, wood[0])
        c.set(1, y, cedar[4] if y < 25 else cedar[3])
        # Thin inner dividers (x=8, 23, 38)
        for dx in (8, 23, 38):
            c.set(dx, y, wood[2] if y in (16, 23) else cedar[3])
        # Double stiles between the 3 locker cabinets (x=15..16, 30..31)
        for sx in (15, 30):
            c.set(sx, y, wood[3] if y != 16 else wood[1])
            c.set(sx + 1, y, cedar[4] if y != 16 else wood[2])
        # Right outer frame (x=45..46)
        c.set(45, y, wood[3] if y != 16 else wood[1])
        c.set(46, y, wood[0])

    # Middle horizontal shelf lip (y=22) & Bottom shelf rail + kickboard plinth (y=28..29)
    for x in range(1, 46):
        if x in (15, 30):
            c.set(x, 22, wood[3])
            c.set(x, 28, wood[2])
        else:
            c.set(x, 22, cedar[5] if x < 30 else cedar[4])
            c.set(x, 28, cedar[4] if x < 28 else wood[4])
        # Recessed wooden kickboard plinth at y=29
        c.set(x, 29, dw[1] if x % 15 != 0 else dw[0])
    c.set(0, 29, dw[0])
    c.set(46, 29, dw[0])

    # Tiny white classroom student name labels (이름표) stuck on shelf edges (y=22 & y=28)
    for cx0, _ in cubby_cols:
        c.set(cx0 + 2, 22, white[5]); c.set(cx0 + 3, 22, cw[4])
        c.set(cx0 + 2, 28, white[4]); c.set(cx0 + 3, 28, cw[3])

    # --- Cubby Contents: Colorful School Bags, Folded Gym Clothes & Books (6x2) ---
    # Upper Row (y=17..21):
    # [0,0] (x=2..7): Folded navy PE jersey (체육복) with white side stripe
    c.hline(3, 6, 18, navy[4]); c.set(6, 18, navy[2])
    c.hline(2, 7, 19, white[5]); c.set(2, 19, navy[3]); c.set(7, 19, navy[1])
    c.hline(2, 7, 20, navy[3]); c.set(7, 20, navy[1])
    c.hline(2, 7, 21, navy[2]); c.set(4, 21, navy[1])

    # [0,1] (x=9..14): Crimson pouch / mini randoseru with brass clasp
    c.hline(10, 13, 17, red[3]); c.set(13, 17, red[2])
    c.rect(9, 18, 14, 21, red[2])
    c.hline(9, 13, 18, red[4])
    c.vline(9, 18, 21, red[3])
    c.vline(14, 18, 21, maple[1])
    c.set(11, 19, yel[5]); c.set(12, 19, yel[3])  # brass clasp
    c.hline(10, 13, 21, maple[1])

    # [0,2] (x=17..22): Sky-blue quilted gym/music bag + upright notebook
    c.rect(17, 18, 21, 21, blue[3])
    c.hline(17, 20, 18, blue[5])
    c.set(18, 19, blue[4]); c.set(20, 20, blue[2]); c.set(21, 20, blue[1])
    c.set(19, 19, white[5])  # stitched tag
    c.vline(22, 17, 21, cream[5]); c.set(22, 17, red[3])  # notebook spine

    # [0,3] (x=24..29): Flat-stacked watercolor box / sketchbook leaving upper recess open
    c.hline(25, 28, 20, yel[4]); c.set(28, 20, yel[2])
    c.hline(24, 29, 21, cw[4]); c.set(29, 21, cw[2])

    # [0,4] (x=32..37): Mostly open dark cubby with green recorder case on floor
    c.hline(33, 36, 21, teal[4]); c.set(36, 21, teal[2])

    # [0,5] (x=39..44): Folded white/cream gym shirt with red collar trim
    c.hline(40, 43, 19, white[6]); c.set(41, 19, red[3]); c.set(42, 19, red[3])
    c.hline(39, 44, 20, white[5]); c.set(44, 20, cw[2])
    c.hline(39, 44, 21, cw[3]); c.set(41, 21, cw[2])

    # Lower Row (y=23..27):
    # [1,0] (x=2..7): Cobalt-blue drawstring shoe bag (실내화 주머니)
    c.set(4, 24, white[5]); c.set(5, 24, blue[4])
    c.rect(2, 25, 6, 27, blue[3])
    c.hline(2, 5, 25, blue[5])
    c.vline(6, 25, 27, blue[1])
    c.hline(2, 6, 27, blue[2])

    # [1,1] (x=9..14): Open cubby with thin stacked textbook spine at bottom
    c.hline(10, 13, 27, cream[4]); c.set(10, 27, blue[3])

    # [1,2] (x=17..22): Emerald-green folded PE tracksuit bundle with white stripe
    c.hline(18, 21, 24, grn[4])
    c.rect(17, 25, 22, 27, grn[3])
    c.hline(17, 21, 25, grn[5])
    c.hline(18, 21, 26, white[5])
    c.vline(22, 25, 27, grn[1])
    c.hline(17, 22, 27, grn[2])

    # [1,3] (x=24..29): Mustard-yellow canvas lunch/craft pouch
    c.hline(25, 28, 24, yel[5])
    c.rect(24, 25, 29, 27, yel[3])
    c.hline(24, 28, 25, yel[4])
    c.vline(29, 25, 27, org[2])
    c.hline(24, 29, 27, org[3])

    # [1,4] (x=32..37): Open dark cubby showing recessed cedar floor

    # [1,5] (x=39..44): Plump red gym duffel slightly overhanging bottom-right shelf lip
    c.hline(40, 44, 24, red[4])
    c.rect(39, 25, 45, 28, red[3])
    c.hline(39, 43, 25, red[4]); c.set(41, 25, white[5])
    c.vline(45, 25, 28, maple[0])
    c.hline(39, 44, 28, maple[1])

    # --- Top Surface Props: Two Japanese School Bags in 3/4 View (y=3..13) ---
    # 1) Left Bag (x=5..16, y=3..12): Classic Navy Japanese School Shoulder Bag (스쿨백)
    # Cast shadow on wooden top surface
    c.hline(6, 17, 13, wood[2])
    c.vline(17, 7, 12, wood[2])
    # Top arched double handles (x=9..12, y=3..4)
    c.hline(9, 12, 3, navy[1])
    c.set(9, 4, navy[2]); c.set(12, 4, navy[1])
    # 3/4 Top plane of navy school bag (x=5..16, y=5..7)
    c.hline(6, 15, 5, navy[0])
    c.hline(5, 16, 6, navy[4])
    c.set(5, 6, navy[1]); c.set(16, 6, navy[0])
    # Silver zipper track along top center
    c.hline(7, 14, 6, cw[4]); c.set(10, 6, white[6])
    c.hline(5, 16, 7, cw[5])  # crisp grey/white piping welt
    c.set(5, 7, navy[1]); c.set(16, 7, navy[0])
    # Front vertical face of bag (x=5..16, y=8..12) with vertical grey handle straps
    for y in range(8, 13):
        for x in range(5, 17):
            if x == 5:
                c.set(x, y, navy[1])
            elif x == 16 or y == 12:
                c.set(x, y, navy[0])
            elif x in (8, 13):
                # Woven grey nylon shoulder/hand straps running down front
                c.set(x, y, cw[3] if y < 11 else cw[1])
            else:
                c.set(x, y, navy[3] if (x + y < 18) else navy[2])
    # Little yellow/red mascot charm dangling on left strap
    c.set(7, 9, yel[5]); c.set(7, 10, red[4])

    # 2) Right Bag (x=29..40, y=4..13): Dark Charcoal/Black Enamel Sport Bag
    # Cast shadow on wooden top surface
    c.hline(30, 41, 13, wood[2])
    c.vline(41, 8, 13, wood[2])
    # Top arched handles (x=33..36, y=4..5)
    c.hline(33, 36, 4, kuro[1])
    c.set(33, 5, kuro[2]); c.set(36, 5, kuro[0])
    # 3/4 Top plane (x=29..40, y=6..8)
    c.hline(30, 39, 6, kuro[0])
    c.hline(29, 40, 7, kuro[4])
    c.set(29, 7, kuro[1]); c.set(40, 7, kuro[0])
    c.hline(31, 38, 7, steel[5])  # metallic zipper
    c.hline(29, 40, 8, kuro[5])   # glossy top-front bevel highlight
    c.set(29, 8, kuro[1]); c.set(40, 8, kuro[0])
    # Front vertical body (x=29..40, y=9..12)
    for y in range(9, 13):
        for x in range(29, 41):
            if x == 29:
                c.set(x, y, kuro[1])
            elif x == 40 or y == 12:
                c.set(x, y, kuro[0])
            elif x in (32, 37):
                c.set(x, y, kuro[4] if y < 11 else kuro[2])
            else:
                c.set(x, y, kuro[3] if (x < 35 and y == 9) else kuro[2])
    # Small white/red sporty logo badge on front pocket
    c.set(34, 10, white[5]); c.set(35, 10, red[4])

    return c.save("jp-ogv2-in-sc-back-locker.png")


# =============================================================================
# 2. jp-ogv2-in-sc-piano.png (32x48, 2x3) - Music Room Black Grand Piano
# =============================================================================
def gen_sc_piano() -> Path:
    c = Canvas(32, 48)
    kuro, steel = R["kuro"], R["steel"]
    white, cw = R["white"], R["coolwhite"]
    yel, red, wood = R["yellow"], R["red"], R["wood"]

    # Wing-shaped bentside right boundary x_right(y) for y=4..30:
    # Straight bass spine on left x=3; rounded upper-right tail & subtle S-waist on right!
    right_edge: dict[int, int] = {
        4: 15,
        5: 19,
        6: 21,
        7: 23,
        8: 24,
        9: 25,
        10: 26,
        11: 26,
        12: 27,
        13: 27,
        14: 27,
        15: 27,
        16: 26,
        17: 26,
        18: 25,  # graceful grand-piano S-curve waist
        19: 25,
        20: 25,
        21: 26,
        22: 26,
        23: 27,
        24: 27,  # flaring out to treble cheek
        25: 28,
        26: 28,
        27: 28,
        28: 28,
        29: 28,
        30: 28,
    }

    # --- Ground Contact Shadow & Under-Piano Floor Shadow (y=40..46) ---
    # Main floor shadow connecting the 3 legs & pedal lyre (y=40..46, x=4..29)
    for y in range(40, 47):
        for x in range(4, 30):
            if y == 46 and (x < 5 or x > 28):
                continue
            if y <= 43:
                c.shadow(x, y, inner=(5 <= x <= 27))
            else:
                # Shadow pools around left leg (4..8), center pedal lyre (12..19), right leg (24..29)
                in_pool = (4 <= x <= 8) or (12 <= x <= 20) or (24 <= x <= 29)
                if in_pool:
                    c.shadow(x, y, inner=(y <= 45 and x < 28))
    # Subtle right-side floor shadow under curved treble cheek & bentside
    for y in range(26, 41):
        c.shadow(29, y, inner=(y >= 31))

    # --- 3/4 Curved Case Side Wall (Rim Apron on Right Bentside Curve, 3px vertical drop) ---
    for y in range(6, 31):
        xr = right_edge[y]
        for dy in range(1, 4):
            yy = y + dy
            if yy <= 34:
                c.set(xr, yy, kuro[0])
                if xr - 1 >= 4:
                    c.set(xr - 1, yy, kuro[1])

    # --- Top Plane: Polished Ebony Wing Lid (y=4..30, x=3..right_edge[y]) ---
    for y in range(4, 31):
        xr = right_edge[y]
        prev_xr = right_edge.get(y - 1, 2)
        next_xr = right_edge.get(y + 1, xr)
        for x in range(3, xr + 1):
            # Material-tinted dark ebony outline (kuro[0] = #14121f, zero pure black)
            if y == 4 and x <= 15:
                c.set(x, y, kuro[0])
            elif x == 3:
                c.set(x, y, kuro[0])
            elif x > prev_xr or x == xr or x > next_xr:
                c.set(x, y, kuro[0])
            elif x == 4:
                # Sunlit left straight bass spine bevel!
                c.set(x, y, kuro[5] if y < 18 else kuro[4])
            elif y == 5 and x <= 18:
                # Sunlit curved north tail rim bevel
                c.set(x, y, kuro[5] if x < 13 else kuro[4])
            elif x == xr - 1:
                # Inner rim highlight/shadow along curved bentside
                c.set(x, y, kuro[3] if y < 14 else kuro[2])
            elif y == 24:
                # Front lid fold hinge seam + brass hinge pins
                if x in (7, 13, 19, 24):
                    c.set(x, y, yel[4])
                else:
                    c.set(x, y, kuro[0])
            elif y == 25:
                # Sunlit bevel of front folded lid flap
                c.set(x, y, kuro[4] if x < 20 else kuro[3])
            else:
                # Mirror-gloss ebony lacquer surface with diagonal specular bands
                diag = x + y
                if diag in (14, 15):
                    col = kuro[5] if x < 12 else kuro[4]  # crisp primary specular streak
                elif diag in (13, 16, 17):
                    col = kuro[3]
                elif diag in (26, 27) and 9 <= x <= 22:
                    col = kuro[4]  # secondary soft gloss reflection
                elif diag in (25, 28) and 8 <= x <= 23:
                    col = kuro[3]
                elif x + y > 42:
                    col = kuro[1]
                else:
                    col = kuro[2] if (x + y < 32) else kuro[1]
                c.set(x, y, col)

    # Extra crisp specular glint dots on rounded upper-right wing curve
    c.set(18, 6, kuro[6])
    c.set(20, 7, kuro[5])
    c.set(22, 8, kuro[4])

    # --- Raised Music Desk (보면대) & Open Sheet Music Score (x=8..23, y=26..30) ---
    c.hline(8, 23, 26, kuro[4])  # top edge of music rack
    c.set(8, 26, yel[4]); c.set(23, 26, yel[3])  # brass music desk brackets
    c.rect(8, 27, 23, 30, kuro[1])
    c.vline(8, 27, 30, kuro[3])
    c.vline(23, 27, 30, kuro[0])
    # Open 2-page white musical score resting on music desk (x=11..20, y=26..29)
    for py in range(26, 30):
        for px in range(11, 21):
            if px in (15, 16):
                # Center page crease
                c.set(px, py, cw[3] if px == 15 else cw[2])
            elif py in (27, 29):
                # Tiny horizontal musical staff notation lines
                c.set(px, py, cw[4] if (px % 2 == 0) else white[5])
            else:
                c.set(px, py, white[6] if px < 16 else white[5])

    # --- Keyboard Box, Cheek Blocks & 88-Key Ivory/Ebony Keyboard (y=31..39, x=3..28) ---
    # Left & Right polished ebony cheek blocks framing the keyboard (x=3..4 and x=27..28)
    for y in range(30, 39):
        c.set(3, y, kuro[0]); c.set(4, y, kuro[4] if y < 35 else kuro[2])
        c.set(27, y, kuro[2] if y < 34 else kuro[1]); c.set(28, y, kuro[0])

    # Crimson wool keybed felt strip right behind the keys (y=31, x=5..26)
    c.hline(5, 26, 31, red[2])
    for x in range(6, 25, 3):
        c.set(x, 31, red[3])

    # White ivory keys (y=32..35, x=5..26)
    for x in range(5, 27):
        is_gap = (x % 2 == 0)
        c.set(x, 32, white[5] if is_gap else white[6])
        c.set(x, 33, white[5] if not is_gap else cw[4])
        c.set(x, 34, white[6] if not is_gap else white[4])
        # Vertical key fronts facing south at y=35
        c.set(x, 35, cw[3] if not is_gap else cw[2])

    # Raised Ebony Black Sharp/Flat Keys (y=32..33, authentic 2-3 octave grouping!)
    black_key_xs = [6, 8, 11, 13, 15, 18, 20, 23, 25]
    for bx in black_key_xs:
        c.set(bx, 32, kuro[3])  # tiny top specular tip on ebony sharp
        c.set(bx, 33, kuro[0])

    # Front vertical keybed apron rail beneath keyboard (y=36..39, x=3..28)
    c.hline(3, 28, 36, kuro[0])  # crisp shadow line under keys
    c.hline(4, 27, 37, kuro[3])  # sunlit keybed molding
    c.set(15, 37, yel[4]); c.set(16, 37, yel[3])  # brass keyhole escutcheon!
    c.hline(4, 27, 38, kuro[1])
    c.hline(3, 28, 39, kuro[0])

    # --- Three Turned Ebony Legs + Brass Casters & Center Pedal Lyre (y=40..45) ---
    # 3rd Rear Tail Leg (receding in 3/4 depth under the bass/tail belly, x=9..10, y=40..42)
    for y in range(40, 43):
        c.set(9, y, kuro[2] if y == 40 else kuro[1])
        c.set(10, y, kuro[0])
    c.set(9, 43, yel[3]); c.set(10, 43, yel[1])  # receding rear brass caster

    # Left front leg (x=4..6, y=40..45)
    for y in range(40, 45):
        c.set(4, y, kuro[0])
        c.set(5, y, kuro[3] if y < 43 else kuro[2])
        c.set(6, y, kuro[1])
    c.set(5, 45, yel[5]); c.set(6, 45, yel[2])  # brass caster

    # Right front leg (x=25..27, y=40..45)
    for y in range(40, 45):
        c.set(25, y, kuro[2])
        c.set(26, y, kuro[1])
        c.set(27, y, kuro[0])
    c.set(25, 45, yel[4]); c.set(26, 45, yel[2])  # brass caster

    # Center Pedal Lyre Box (페달, x=13..18, y=40..45)
    for y in range(40, 44):
        c.set(14, y, kuro[2])
        c.set(15, y, steel[3])  # inner pedal rods
        c.set(16, y, steel[2])
        c.set(17, y, kuro[0])
    # Horizontal pedal box bottom bar & 3 gleaming brass pedals (una corda, sostenuto, damper)
    c.hline(13, 18, 44, kuro[1])
    c.set(13, 45, yel[4])
    c.set(15, 45, yel[5])
    c.set(16, 44, yel[4])
    c.set(18, 45, yel[3])

    return c.save("jp-ogv2-in-sc-piano.png")


# =============================================================================
# 3. jp-ogv2-in-sc-washstand.png (48x32, 3x2) - Corridor Stainless Washstand
# =============================================================================
def gen_sc_washstand() -> Path:
    c = Canvas(48, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    glass, tile = R["glass"], R["tile"]
    blue, red, grn, yel = R["blue"], R["red"], R["green"], R["yellow"]
    kuro = R["kuro"]

    # --- Ground Contact Shadow under Open Tubular Frame (y=28..30, x=2..47) ---
    for y in range(28, 31):
        for x in range(2, 48):
            if y == 30 and (x < 3 or x > 46):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 46))
    for y in range(14, 28):
        c.shadow(47, y, inner=(y >= 20))

    # --- Exposed Wall-Mounted Horizontal Steel Water Pipe & 4 Taps (y=6..12) ---
    # Wall mounting flange brackets behind pipe (x=4..5, 23..24, 42..43)
    for bx in (4, 23, 42):
        c.rect(bx, 6, bx + 1, 9, steel[2])
        c.set(bx, 6, steel[4])

    # Main horizontal galvanized steel supply pipe (x=2..45, y=7..8)
    c.hline(2, 45, 6, steel[1])   # upper pipe outline
    c.hline(2, 45, 7, cw[5])      # bright cylindrical specular highlight
    c.hline(2, 45, 8, steel[3])   # shaded lower half of pipe
    c.hline(3, 44, 9, steel[0])   # crisp bottom pipe outline
    c.vline(2, 6, 8, steel[1])    # left pipe end cap
    c.vline(45, 6, 8, steel[0])   # right pipe end cap

    # --- 3/4 Stainless-Steel Deep Trough Basin (개수통, x=1..46, y=11..20) ---
    # Rear flat stainless deck / splash lip (y=11..12)
    c.hline(1, 46, 10, steel[1])  # back outline
    c.hline(2, 45, 11, cw[5])     # bright rear stainless ledge
    c.hline(2, 45, 12, steel[5])

    # Left & Right rolled stainless outer rims (x=1..2 and x=45..46, y=11..20)
    for y in range(11, 21):
        c.set(1, y, steel[1])
        c.set(2, y, cw[5] if y < 18 else white[6])
        c.set(45, y, steel[4] if y < 16 else steel[5])
        c.set(46, y, steel[0])

    # Deep Recessed Trough Interior (x=3..44, y=13..18)
    for y in range(13, 19):
        for x in range(3, 45):
            if y == 13:
                # Steep north inner basin wall in deep shadow
                c.set(x, y, steel[0] if x > 8 else steel[1])
            elif y == 14:
                # Transition down inner back wall
                c.set(x, y, steel[1] if x > 20 else steel[2])
            elif x == 3:
                # Lit inner left wall
                c.set(x, y, steel[3])
            elif x == 44:
                # Shaded inner right wall
                c.set(x, y, steel[1])
            else:
                # Sloped wet stainless trough floor with subtle diagonal metallic sheen
                diag = (x + y * 2) % 11
                if diag in (0, 1):
                    col = steel[4] if y >= 16 else steel[3]
                elif y == 18:
                    col = tile[4] if (x % 5 == 0) else steel[3]  # subtle wet reflection along front crease
                else:
                    col = steel[2] if x > 30 else steel[3]
                c.set(x, y, col)

    # Two Recessed Circular Stainless Drain Strainers (배수구) on trough floor
    for dx in (14, 33):
        c.set(dx - 1, 16, steel[1]); c.set(dx, 16, steel[0]); c.set(dx + 1, 16, steel[1])
        c.set(dx - 1, 17, steel[3]); c.set(dx, 17, steel[0]); c.set(dx + 1, 17, steel[2])

    # Bright Rolled Front Stainless Rim Lip (테두리 밝다, y=19..20, x=1..46)
    for x in range(2, 46):
        c.set(x, 19, white[6] if x < 26 else cw[5])
        c.set(x, 20, steel[5] if x < 30 else steel[4])
    c.set(1, 19, steel[2]); c.set(1, 20, steel[1])
    c.set(46, 19, steel[1]); c.set(46, 20, steel[0])

    # --- 4 Chrome School Faucets (수도꼭지 넷) Dropping from Pipe into Trough ---
    faucet_xs = [8, 19, 29, 40]
    for idx, fx in enumerate(faucet_xs):
        # Cross/star tap handle above pipe (y=5..6) with blue cold-water cap
        c.set(fx - 1, 6, cw[5])
        c.set(fx + 1, 6, steel[4])
        c.set(fx, 5, blue[4] if idx != 2 else red[4])
        c.set(fx, 6, white[6])
        # T-collar on pipe (y=7..8)
        c.set(fx, 7, white[6])
        c.set(fx, 8, steel[5])
        # Vertical/curved chrome spout overhanging rear ledge into dark basin (y=9..13)
        c.set(fx, 9, cw[5]); c.set(fx + 1, 9, steel[2])
        c.set(fx, 10, white[6]); c.set(fx + 1, 10, steel[2])
        c.set(fx, 11, cw[5]); c.set(fx + 1, 11, steel[1])
        c.set(fx, 12, steel[5])
        c.set(fx, 13, glass[5] if idx in (1, 3) else steel[3])  # tiny water glint at spout tip!

    # Classic Japanese school green mesh soap bag (비누망) hanging at x=24..25, y=10..13
    c.set(24, 9, steel[4])  # small hook on pipe
    c.set(24, 10, grn[4])
    c.set(24, 11, grn[5]); c.set(25, 11, yel[5])  # yellow lemon soap peeking inside green net!
    c.set(24, 12, yel[4]); c.set(25, 12, grn[3])

    # --- Front Vertical Stainless Apron Skirt (앞판, y=21..24, x=1..46) ---
    for y in range(21, 25):
        for x in range(1, 47):
            if x == 1:
                c.set(x, y, steel[1])
            elif x == 46 or y == 24:
                c.set(x, y, steel[0])
            elif x in (16, 31):
                # Subtle 3-bay panel seam
                c.set(x, y, steel[2] if y < 23 else steel[1])
            elif y == 21:
                # Soft reflection under rolled front rim
                c.set(x, y, steel[3] if x < 32 else steel[2])
            else:
                # Brushed stainless apron gradient with diagonal specular band
                if 10 <= x + y <= 14 or 28 <= x + y <= 31:
                    col = steel[5] if y == 22 else steel[4]
                else:
                    col = steel[4] if x < 20 else (steel[3] if x < 36 else steel[2])
                c.set(x, y, col)

    # --- Tubular Steel Support Legs, Lower Stretcher Bar & S-Trap Drain Pipes (y=25..29) ---
    # Horizontal lower rear stretcher bar (y=27, x=4..43)
    c.hline(4, 43, 27, steel[2])
    c.hline(4, 43, 26, steel[4])

    # Two under-sink U/S-trap drain pipes under the drains (x=14, 33)
    for dx in (14, 33):
        c.vline(dx, 25, 28, steel[3])
        c.vline(dx + 1, 25, 28, steel[1])
        c.set(dx, 28, steel[2])

    # 4 Front tubular steel legs (다리, x=2..3, 16..17, 30..31, 44..45, y=25..29)
    for lx in (2, 16, 30, 44):
        for y in range(25, 29):
            c.set(lx, y, cw[4] if lx < 35 else steel[4])
            c.set(lx + 1, y, steel[1])
        # Non-slip rubber leg glides at y=29
        c.set(lx, 29, kuro[2])
        c.set(lx + 1, 29, kuro[0])

    return c.save("jp-ogv2-in-sc-washstand.png")


# =============================================================================
# 4. jp-ogv2-in-sc-water-tank.png (32x48, 2x3) - Rooftop Elevated Water Tank
# =============================================================================
def gen_sc_water_tank() -> Path:
    c = Canvas(32, 48)
    cw, white, conc = R["coolwhite"], R["white"], R["concrete"]
    steel, kuro = R["steel"], R["kuro"]
    blue, red, yel = R["blue"], R["red"], R["yellow"]

    # --- Ground Contact Shadow on Rooftop Slab (y=43..47, x=3..30) ---
    for y in range(43, 48):
        for x in range(3, 31):
            if y == 47 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 28))

    # --- 3/4 Top FRP Panel Deck (x=4..26, y=4..14, 11px deep) ---
    for y in range(4, 15):
        for x in range(4, 27):
            if y == 4 or x == 4:
                c.set(x, y, steel[2] if x + y < 22 else steel[1])
            elif x == 26:
                c.set(x, y, steel[1])
            elif y == 14:
                # Bright sunlit front-top FRP flange lip
                c.set(x, y, white[6] if x < 19 else cw[5])
            elif x in (11, 19) or y == 9:
                # Bolted FRP top roof panel flange grid seams (3x2 panels)
                c.set(x, y, cw[3] if (x + y) % 2 == 0 else white[5])
            else:
                # Top-left lit fiberglass roof panels
                if x + y < 19:
                    c.set(x, y, white[5] if (x + y) % 3 != 0 else cw[5])
                elif x > 20 and y > 10:
                    c.set(x, y, cw[3])
                else:
                    c.set(x, y, cw[4])

    # Curved gooseneck air-vent pipe (통기관) on top-left panel (x=6..8, y=5..8)
    c.set(6, 8, steel[2])
    c.set(6, 7, steel[4]); c.set(6, 6, cw[5])
    c.set(7, 5, white[6]); c.set(8, 5, steel[4])
    c.set(8, 6, steel[1])  # downward vent mouth
    c.set(7, 8, cw[2])     # cast shadow on top deck

    # Raised Circular Bolted Inspection Manhole Lid (윗면 둥근 맨홀 뚜껑, x=12..19, y=6..11)
    # Cast shadow of raised manhole neck onto top deck
    c.hline(13, 20, 11, cw[2])
    c.vline(20, 8, 10, cw[2])
    # Manhole collar & domed bolted lid
    for y in range(6, 11):
        for x in range(12, 20):
            if (y in (6, 10)) and (x in (12, 19)):
                continue
            if y == 10:
                c.set(x, y, steel[1])  # front vertical neck rim
            elif y == 6 or x in (12, 19):
                c.set(x, y, steel[2] if x < 17 else steel[1])
            elif y == 7:
                c.set(x, y, white[6] if x < 17 else cw[5])
            else:
                c.set(x, y, cw[4] if x < 16 else steel[4])
    # Perimeter bolt dots & yellow padlock/latch on manhole
    c.set(14, 7, steel[3]); c.set(17, 7, steel[3])
    c.set(15, 10, yel[4])  # safety latch

    # --- Front Vertical Molded FRP Panel Wall: 4x3 Grid (x=4..26, y=15..32) ---
    # Outer vertical outlines
    c.vline(4, 15, 32, steel[1])
    c.vline(26, 15, 32, steel[0])
    c.hline(4, 26, 15, steel[2])  # shadow crease right under top flange lip

    # 4 columns: [5..9], [11..14], [16..19], [21..25] | Flange seams at x=10, 15, 20
    # 3 rows:    [16..20], [22..26], [28..31]         | Flange seams at y=21, 27, 32
    col_spans = [(5, 9), (11, 14), (16, 19), (21, 25)]
    row_spans = [(16, 20), (22, 26), (28, 31)]

    # Draw crisp bolted FRP panel grid seams (4x3 grid)
    for sx in (10, 15, 20):
        for y in range(15, 33):
            c.set(sx, y, steel[2] if (y % 2 == 0) else steel[3])
    for sy in (21, 27, 32):
        for x in range(5, 26):
            c.set(x, sy, steel[2] if (x % 2 == 0 or sy == 32) else steel[3])
    c.hline(4, 26, 32, steel[1])

    # Fill each of the 12 FRP molded panels with smooth 3D pillowed shading!
    for ci, (px0, px1) in enumerate(col_spans):
        for ri, (py0, py1) in enumerate(row_spans):
            for y in range(py0, py1 + 1):
                for x in range(px0, px1 + 1):
                    # Overall left-to-right cylindrical/planar light falloff across tank
                    if ci == 0:
                        hi, mid, lo = white[5], cw[4], cw[3]
                    elif ci in (1, 2):
                        hi, mid, lo = cw[5], cw[4], cw[3]
                    else:
                        hi, mid, lo = cw[4], cw[3], conc[4]

                    if y == py0 or x == px0:
                        # Sunlit top/left raised panel bevel next to seam
                        c.set(x, y, hi if (y == py0 and x < px1) else mid)
                    elif y == py1 or x == px1:
                        # Subtle shaded bottom/right panel bevel next to seam
                        c.set(x, y, lo)
                    else:
                        # Smooth molded FRP panel face
                        c.set(x, y, hi if (ci == 0 and ri == 0) else mid)

    # Vertical water-level gauge tube + red indicator & capacity badge on left column (x=6, y=17..29)
    c.vline(6, 17, 29, cw[5])
    c.vline(7, 17, 29, steel[2])
    c.set(6, 20, red[4])   # high-water level float marker!
    c.set(6, 26, blue[4])  # low-water marker
    # Small blue "受水槽" safety plate on panel (1,0) (x=12..13, y=18..19)
    c.set(12, 18, blue[4]); c.set(13, 18, blue[3])
    c.set(12, 19, white[5]); c.set(13, 19, blue[2])

    # --- Side Steel Maintenance Ladder (옆 쇠 사다리, x=25..29, y=6..43) ---
    # Curved top grab hoops arching onto tank roof (y=6..13)
    c.hline(24, 27, 6, steel[5])
    c.hline(25, 28, 8, steel[4])
    # Cast shadow of ladder onto right edge of tank panels (x=24..25)
    for y in range(15, 33, 3):
        c.set(24, y + 1, conc[2])
    # Left & Right vertical ladder rails (x=25 and x=28, y=7..43) + steel rungs
    for y in range(7, 44):
        c.set(25, y, steel[5] if y < 30 else steel[4])
        c.set(28, y, steel[4] if y < 28 else steel[3])
        c.set(29, y, steel[0])  # crisp outer dark steel outline
        # Mounting standoffs attaching ladder to tank & frame
        if y in (15, 24, 33):
            c.set(24, y, steel[1])
        # Horizontal ladder rungs every 3px
        if y >= 10 and (y % 3 == 1):
            c.set(26, y, cw[4])
            c.set(27, y, steel[5])
            if y + 1 <= 32:
                c.set(26, y + 1, steel[1])
                c.set(27, y + 1, steel[1])

    # --- Elevated Structural Steel I-Beam Support Stand (쇠 받침대, y=33..45) ---
    # Heavy horizontal I-beam girder frame under tank (x=3..27, y=33..35)
    c.hline(3, 27, 33, cw[4])     # sunlit top flange of steel girder
    c.set(3, 33, steel[2]); c.set(27, 33, steel[2])
    c.hline(3, 27, 34, steel[2])  # recessed girder web
    for bx in range(5, 26, 4):
        c.set(bx, 34, steel[4])   # splice bolts
    c.hline(3, 27, 35, steel[0])  # dark bottom flange

    # Rear shadowed steel legs + insulated central vertical supply pipe (y=36..44)
    for y in range(36, 44):
        c.set(8, y, steel[1])     # rear-left leg in shadow
        c.set(21, y, steel[1])    # rear-right leg in shadow
        # Central silver-lagged main water outlet pipe (x=11..12)
        c.set(11, y, cw[3])
        c.set(12, y, steel[2])
    c.set(11, 38, red[3]); c.set(12, 38, red[2])  # red main shutoff valve wheel!

    # Diagonal structural steel X-bracing across left bay (6..14) and right bay (17..24), y=36..44
    for i in range(9):
        yy = 36 + i
        # Left bay X-brace (x=6..14)
        xl1 = 6 + i
        xl2 = 14 - i
        c.set(xl2, yy, steel[1])
        c.set(xl1, yy, steel[4] if i < 5 else steel[3])
        # Right bay X-brace (x=17..24)
        xr1 = 17 + (i * 7) // 8
        xr2 = 24 - (i * 7) // 8
        c.set(xr2, yy, steel[1])
        c.set(xr1, yy, steel[3])

    # 3 Heavy Front Steel H-Columns (x=4..5, 15..16, 25..26, y=36..44) + Concrete Footing Pads
    for cx in (4, 15, 25):
        for y in range(36, 44):
            c.set(cx, y, steel[5] if cx < 20 else steel[4])
            c.set(cx + 1, y, steel[1] if cx < 25 else steel[0])
        # Bolted gusset plate at top of column (y=36)
        c.set(cx + (2 if cx == 4 else -1), 36, steel[3])
        # Raised rooftop concrete foundation pad (콘크리트 패드, y=44..45)
        pad_x0 = max(3, cx - 1)
        pad_x1 = min(28, cx + 2)
        c.hline(pad_x0, pad_x1, 44, conc[5] if cx < 20 else conc[4])
        c.hline(pad_x0, pad_x1, 45, conc[1])

    return c.save("jp-ogv2-in-sc-water-tank.png")


# =============================================================================
# 5. jp-ogv2-in-sc-blackboard.png (64x32, 4x2) - Classroom Green Blackboard
# =============================================================================
def gen_sc_blackboard() -> Path:
    c = Canvas(64, 32)
    midori, fol, grn = R["midori"], R["foliage"], R["green"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    red, pnk, yel, blue, org = R["red"], R["pink"], R["yellow"], R["blue"], R["orange"]

    # --- Subtle Flush Wall-Mount Shadow (bottom y=29..30 & right x=63) ---
    for x in range(2, 64):
        c.shadow(x, 29, inner=(x <= 62))
    for x in range(54, 61):
        c.shadow(x, 30, inner=False)  # extra shadow under chalk-dust box
    for y in range(4, 29):
        c.shadow(63, y, inner=(y >= 24))

    # --- Varnished Wooden Outer Frame (나무 틀, x=1..62, y=3..25) ---
    # Top wooden frame rail (y=3..4)
    c.hline(1, 62, 3, wood[1])
    c.hline(2, 61, 4, cedar[5])
    for x in range(3, 61):
        if x > 42:
            c.set(x, 4, cedar[4])
        elif x % 9 == 0:
            c.set(x, 4, cedar[6])  # subtle wood grain highlight

    # Left (x=1..2) and Right (x=61..62) vertical wooden frame stiles (y=3..25)
    for y in range(3, 26):
        c.set(1, y, wood[1])
        c.set(2, y, cedar[5] if y < 18 else cedar[4])
        c.set(61, y, cedar[3] if y < 16 else wood[4])
        c.set(62, y, wood[0])
    # 45-degree mitered corner seams
    c.set(1, 3, wood[2]); c.set(2, 4, wood[3])
    c.set(62, 3, wood[0]); c.set(61, 4, wood[2])

    # --- Deep Matte Dark-Green Slate Surface (짙은 녹색 판, x=3..60, y=5..23) ---
    for y in range(5, 24):
        for x in range(3, 61):
            if y == 5 or x == 3:
                # Crisp recessed frame overhang shadow onto slate!
                c.set(x, y, midori[0])
                continue
            # Tri-panel classroom blackboard subtle vertical panel seams at x=21, 42
            if x in (21, 42):
                c.set(x, y, midori[1] if y > 14 else midori[2])
                continue

            # Natural top-left to bottom-right matte slate gradient + smooth wiped chalk-dust clouds
            diag = x + y * 2
            in_smudge_a = (8 <= x <= 18 and y in (10, 11)) or (10 <= x <= 16 and y == 13)
            in_smudge_b = (34 <= x <= 43 and y in (13, 14, 16)) or (36 <= x <= 41 and y in (12, 17))
            if in_smudge_a or in_smudge_b:
                col = midori[3]
            elif diag < 38:
                col = midori[2]
            elif diag < 76:
                col = midori[2] if (y < 15 and x < 38) else midori[1]
            else:
                col = midori[1] if (x < 52 or y < 19) else fol[1]
            c.set(x, y, col)

    # --- Chalk Lines & Geometric Circles ONLY (글자 없음 — zero text/letters!) ---
    # 1) Left panel: two crisp horizontal chalk lines + yellow chalk scatter dots
    for x in range(7, 19):
        c.set(x, 9, midori[6] if x % 4 != 0 else midori[5])
    for x in range(8, 17):
        c.set(x, 12, midori[5] if x % 3 != 0 else midori[4])
    # Yellow chalk dots (matching legacy left-lower yellow plot points)
    for yx, yy, ycol in [
        (9, 18, yel[4]), (11, 17, yel[5]), (13, 18, yel[4]),
        (15, 16, yel[5]), (17, 17, yel[4]), (18, 15, yel[3]),
    ]:
        c.set(yx, yy, ycol)

    # 2) Middle-left: small faint chalk circle (center 27.5, 9.5) + short segment
    small_circle = [
        (27, 8), (28, 8),
        (26, 9), (29, 9),
        (26, 10), (29, 10),
        (27, 11), (28, 11),
    ]
    for cx_p, cy_p in small_circle:
        c.set(cx_p, cy_p, midori[5])
    c.hline(30, 35, 9, midori[5])

    # 3) Center-right: crisp large geometric chalk circle (center 38, 15, radius ~4) + chord line
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        px = round(38 + 4.2 * math.cos(rad))
        py = round(15 + 4.0 * math.sin(rad))
        c.set(px, py, midori[7] if (deg < 160) else midori[6])
    # Center point dot of circle & horizontal reference line on right
    c.set(38, 15, midori[6])
    for x in range(47, 56):
        c.set(x, 16, midori[6] if x < 54 else midori[5])
    # Second small overlapping circle on right (x=50..53, y=10..13)
    for cx_p, cy_p in [(51, 10), (52, 10), (50, 11), (53, 11), (50, 12), (53, 12), (51, 13), (52, 13)]:
        c.set(cx_p, cy_p, midori[5])

    # --- Protruding 3/4 Chalk Tray / Ledge (아래 분필 받침, x=1..62, y=24..28) ---
    # Recessed tray channel (y=24..25) with subtle chalk-dust flecks
    c.hline(2, 61, 24, wood[2])
    c.hline(2, 61, 25, cedar[3])
    for dx in (9, 13, 17, 38, 45, 51):
        c.set(dx, 24, midori[5])  # fine white chalk dust settled in groove
    c.set(1, 24, wood[1]); c.set(62, 24, wood[0])
    c.set(1, 25, wood[2]); c.set(62, 25, wood[0])

    # Protruding sunlit front wooden/aluminum chalk-rail lip (y=26, x=0..62)
    c.set(0, 26, wood[2])
    for x in range(1, 62):
        c.set(x, 26, cedar[6] if x < 34 else cedar[5])
    c.set(62, 26, wood[1])

    # Shaded vertical underside of chalk tray (y=27..28, x=1..62)
    c.hline(1, 62, 27, wood[2])
    c.set(1, 27, wood[1]); c.set(62, 27, dw[0])
    c.hline(1, 62, 28, dw[0])

    # Little metal chalk-dust collector box hanging under right corner (분필가루 받이, x=55..59, y=27..29)
    c.rect(55, 27, 59, 29, steel[3])
    c.hline(55, 58, 27, cw[4])
    c.vline(59, 27, 29, steel[1])
    c.hline(55, 59, 29, steel[0])

    # --- Chalk Sticks (흰·빨강·노랑 분필) & Blackboard Eraser (지우개) on Tray ---
    # White chalk sticks (x=9..12, y=24..25)
    c.hline(9, 11, 24, white[6])
    c.hline(10, 12, 25, white[5])
    # Red/coral chalk stick (x=14..16, y=24..25)
    c.set(14, 24, pnk[5]); c.set(15, 24, red[4])
    c.set(15, 25, red[4]); c.set(16, 25, red[3])
    # Yellow chalk stick (x=18..20, y=24..25)
    c.set(18, 24, yel[5]); c.set(19, 24, yel[4])
    c.set(19, 25, yel[5]); c.set(20, 25, yel[3])

    # 3D Kokuban-Keshi Blackboard Eraser (지우개, x=45..51, y=22..25)
    # Classic blue/orange molded plastic handle + yellow sponge band + dark felt wiping pad!
    c.hline(46, 50, 22, blue[5])                  # top curved grip highlight
    c.set(45, 23, blue[4]); c.hline(46, 50, 23, blue[3]); c.set(51, 23, blue[1])
    c.hline(45, 50, 24, yel[5]); c.set(51, 24, org[3])   # bright sponge middle layer
    c.hline(45, 51, 25, dw[1]); c.set(47, 25, midori[5]) # dusty corduroy felt pad!
    # Cast shadow of eraser onto slate & tray right beside it
    c.set(52, 23, midori[0]); c.set(52, 24, wood[1]); c.set(52, 25, wood[1])

    return c.save("jp-ogv2-in-sc-blackboard.png")


# =============================================================================
# 6. jp-ogv2-in-sh-consult.png (16x16, 1x1) - Pharmacy Glass Consultation Counter
# =============================================================================
def gen_sh_consult() -> Path:
    c = Canvas(16, 16)
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    glass = R["glass"]
    blue, grn, teal = R["blue"], R["green"], R["teal"]
    red, pnk, org, yel = R["red"], R["pink"], R["orange"], R["yellow"]

    # --- Ground Contact Shadow (y=15, x=1..15) ---
    for x in range(1, 16):
        c.shadow(x, 15, inner=(x <= 14))

    # --- 3/4 Clean White Consultation Countertop (흰 윗면, x=0..15, y=1..6) ---
    c.hline(1, 14, 1, cw[1])  # back top outline (material-tinted cool slate, zero pure black)
    c.set(0, 2, cw[1]); c.set(15, 2, steel[1])
    for y in range(2, 6):
        for x in range(0, 16):
            if x == 0:
                c.set(x, y, cw[2] if y < 5 else cw[3])
            elif x == 15:
                c.set(x, y, steel[1])
            else:
                # Top-left sunlit white laminate countertop
                if x + y < 11:
                    c.set(x, y, white[6])
                elif x > 11 and y >= 4:
                    c.set(x, y, cw[4])
                else:
                    c.set(x, y, white[5])
    # Crisp bright front countertop bevel lip at y=6
    c.hline(1, 14, 6, white[6])
    c.set(0, 6, cw[2]); c.set(15, 6, steel[1])

    # Small green pharmacy consultation mat & prescription card on top-left (x=2..6, y=2..4)
    c.rect(2, 2, 6, 4, teal[3])
    c.hline(2, 5, 2, teal[4])
    c.set(3, 3, white[6]); c.set(4, 3, white[5])  # tiny white prescription slip on mat

    # --- Front Glass Showcase Body (앞이 유리라 안에 약 상자와 병이 보인다, y=7..14) ---
    # Under-countertop shadow line & white/steel outer cabinet stiles
    c.hline(0, 15, 7, cw[2])
    c.set(0, 7, steel[1]); c.set(15, 7, steel[0])
    for y in range(8, 14):
        c.set(0, y, steel[2])
        c.set(1, y, cw[4] if y < 12 else cw[3])
        c.set(14, y, cw[2])
        c.set(15, y, steel[0])

    # Stainless steel kickplate plinth at bottom (y=14, x=0..15)
    c.hline(1, 14, 14, steel[2])
    c.hline(2, 9, 14, steel[3])
    c.set(0, 14, steel[1]); c.set(15, 14, steel[0])

    # Recessed Illuminated Glass Display Window (x=2..13, y=8..13, 12x6px)
    c.rect(2, 8, 13, 13, glass[1])
    c.hline(2, 13, 8, glass[0])  # deep interior top shadow
    c.hline(2, 13, 13, glass[3]) # glass shelf bottom edge

    # Medicine Boxes & Amber Syrup Bottles Inside Glass Showcase:
    # 1) Left (x=2..5, y=10..12): Cobalt-blue cold medicine box with white label band
    c.rect(2, 10, 4, 12, blue[4])
    c.hline(2, 4, 10, white[6])   # white box top/header band
    c.vline(4, 11, 12, blue[2])

    # 2) Center-left (x=6..8, y=10..12): Green herbal/stomach medicine box with cross dot
    c.rect(6, 10, 8, 12, grn[4])
    c.hline(6, 7, 10, grn[5])
    c.set(7, 11, white[6])        # crisp white label dot
    c.vline(8, 10, 12, grn[2])

    # 3) Center-right (x=9..10, y=9..12): Amber-brown glass syrup bottle with white cap!
    c.set(9, 9, white[6]); c.set(10, 9, cw[4])   # screw cap
    c.set(9, 10, org[4]);  c.set(10, 10, org[2]) # amber shoulder
    c.set(9, 11, white[5]); c.set(10, 11, cw[3]) # white bottle label
    c.set(9, 12, org[3]);  c.set(10, 12, org[1]) # amber base

    # 4) Right (x=11..13, y=10..12): Pink/red vitamin box + tiny white bottle cap behind
    c.set(12, 9, white[6])
    c.rect(11, 10, 13, 12, pnk[4])
    c.hline(11, 12, 10, pnk[5])
    c.set(12, 11, red[3])
    c.vline(13, 10, 12, pnk[2])

    # Crisp diagonal glass pane specular reflection streak across showcase front!
    c.set(3, 9, glass[6])
    c.set(4, 9, white[6])
    c.set(5, 9, glass[5])
    c.set(5, 10, glass[6])
    c.set(4, 11, glass[5])

    return c.save("jp-ogv2-in-sh-consult.png")


def main() -> None:
    funcs = [
        gen_sc_back_locker,
        gen_sc_piano,
        gen_sc_washstand,
        gen_sc_water_tank,
        gen_sc_blackboard,
        gen_sh_consult,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
