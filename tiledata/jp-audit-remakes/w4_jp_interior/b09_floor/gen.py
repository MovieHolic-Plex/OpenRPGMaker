#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior / b09_floor.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-floor-lamp.png      (16x32, 1x2) - Warm pleated floor standing lamp
  2. jp-ogv2-in-fr-kids-chair.png   (16x16, 1x1) - Famires wooden baby high-chair (facing north)
  3. jp-ogv2-in-fr-pass-window.png  (32x48, 2x3) - Kitchen pass-through window + counter cabinet
  4. jp-ogv2-in-futon.png           (16x32, 1x2) - Laid-out Japanese floor futon bed
  5. jp-ogv2-in-genkan-mat.png      (32x16, 2x1) - Woven genkan hallway mat with border & fringes
  6. jp-ogv2-in-getabako-narrow.png (16x32, 1x2) - Narrow 1-tile wooden genkan shoe cabinet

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
# 1. jp-ogv2-in-floor-lamp.png (16x32, 1x2) - Warm Pleated Floor Standing Lamp
# =============================================================================
def gen_floor_lamp() -> Path:
    c = Canvas(16, 32)
    cream, yel, org = R["cream"], R["yellow"], R["orange"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    steel, white = R["steel"], R["white"]

    # --- Ground Contact Shadow (bottom-right around circular base, y=28..31) ---
    for x in range(5, 13):
        c.shadow(x, 30, inner=(x <= 11))
    for x in range(6, 12):
        c.shadow(x, 31, inner=False)
    c.shadow(12, 28, inner=True)
    c.shadow(12, 29, inner=True)
    c.shadow(13, 29, inner=False)

    # --- Weighted Circular 3/4 Base (x=4..11, y=26..29) ---
    # Top 3/4 walnut-and-brushed-steel stepped disc
    c.hline(5, 10, 26, steel[3])
    c.set(6, 26, steel[5])
    c.set(7, 26, yel[4])  # brass center flange
    c.set(8, 26, yel[2])
    # Main elliptical base top plane (y=27..28)
    c.set(4, 27, steel[2])
    c.set(5, 27, steel[6])
    c.set(6, 27, steel[5])
    c.set(7, 27, steel[4])
    c.set(8, 27, steel[4])
    c.set(9, 27, steel[3])
    c.set(10, 27, steel[2])
    c.set(11, 27, steel[1])
    # Warm wooden lower base plinth ring (y=28) + dark wood/steel rim (y=29)
    c.set(4, 28, wood[2])
    c.set(5, 28, cedar[5])
    c.set(6, 28, cedar[4])
    c.set(7, 28, wood[4])
    c.set(8, 28, wood[3])
    c.set(9, 28, wood[2])
    c.set(10, 28, wood[1])
    c.set(11, 28, dw[0])
    c.hline(5, 10, 29, dw[0])
    c.set(6, 29, wood[1])
    c.set(7, 29, wood[1])

    # --- Slender Turned Pole with Walnut Mid-Grip & Brass Rings (x=7..8, y=14..25) ---
    for y in range(14, 26):
        if y in (14, 15):
            # Warm illuminated upper brass neck right under bulb
            c.set(7, y, yel[5] if y == 14 else yel[4])
            c.set(8, y, org[3] if y == 14 else yel[2])
        elif y in (18, 22):
            # Brass decorative rings
            c.set(7, y, yel[4])
            c.set(8, y, yel[2])
        elif 19 <= y <= 21:
            # Turned walnut mid-accent grip
            c.set(7, y, cedar[5] if y == 19 else wood[4])
            c.set(8, y, wood[1])
        else:
            # Brushed steel slender column
            c.set(7, y, steel[5])
            c.set(8, y, steel[2])

    # Delicate brass pull-chain switch hanging on right side under shade (x=10, y=14..16)
    c.set(10, 14, yel[2])
    c.set(10, 15, yel[3])
    c.set(10, 16, yel[5])  # tiny brass pull-bead catching warm lamp glow

    # --- Trapezoidal Pleated Washi/Fabric Lampshade (y=3..14, x=3..12) ---
    # Top brass finial & 3/4 elliptical top opening (y=3..5)
    c.set(7, 3, yel[4])
    c.set(8, 3, yel[2])
    c.hline(5, 10, 4, wood[2])
    c.set(6, 4, cream[4])
    c.set(7, 4, white[6])  # warm bulb top glow peeking inside rim
    c.set(8, 4, yel[5])
    c.set(9, 4, org[4])

    # Flaring pleated shade rows (y=5..12)
    # Each row: (x0, x1) with warm top-left cream light + golden internal bulb glow + soft brown outlines
    shade_spans = {
        5: (5, 10),
        6: (5, 10),
        7: (4, 11),
        8: (4, 11),
        9: (4, 11),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
    }
    for y, (x0, x1) in shade_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, cream[2] if y <= 8 else wood[2])
            elif x == x1:
                c.set(x, y, wood[1])
            else:
                # Distance to internal warm bulb core around (7.5, 9)
                pleat = (x % 2 == 1)
                if 7 <= y <= 10 and 6 <= x <= 8:
                    col = white[6] if (x == 7 and y == 8) else (yel[5] if pleat else cream[6])
                elif x <= 6 and y <= 9:
                    col = cream[6] if pleat else cream[5]
                elif y >= 11:
                    if x <= 5:
                        col = cream[5]
                    elif x <= 8:
                        col = yel[5] if pleat else org[5]
                    else:
                        col = cream[3] if pleat else org[4]
                elif x >= 9:
                    col = cream[4] if pleat else cream[3]
                else:
                    col = cream[5] if pleat else yel[5]
                c.set(x, y, col)

    # Decorative woven walnut-and-brass lower shade rim (y=13, x=3..12) & warm underside (y=14)
    c.set(3, 13, wood[2])
    c.set(4, 13, cedar[5])
    c.set(5, 13, cedar[6])
    c.set(6, 13, yel[4])
    c.set(7, 13, yel[5])
    c.set(8, 13, yel[4])
    c.set(9, 13, cedar[4])
    c.set(10, 13, cedar[3])
    c.set(11, 13, wood[2])
    c.set(12, 13, wood[1])

    # Subtle 3/4 underside shadow rim of shade (y=14, x=4..11) around glowing neck
    c.set(4, 14, wood[1])
    c.set(5, 14, wood[2])
    c.set(6, 14, org[3])
    c.set(9, 14, org[2])
    c.set(10, 14, wood[1])
    c.set(11, 14, dw[1])

    return c.save("jp-ogv2-in-floor-lamp.png")


# =============================================================================
# 2. jp-ogv2-in-fr-kids-chair.png (16x16, 1x1) - Famires Baby High-Chair (North)
# =============================================================================
def gen_fr_kids_chair() -> Path:
    """High baby chair placed at south end of a table, facing NORTH.

    Seen from the south in 3/4 view:
      - Protruding white wrap-around feeding tray edge at north & side wings
      - Pale beechwood backrest rear face with rounded hand-grip cutout
      - Wooden seat frame & 4 wide anti-tip splayed legs + horizontal footrest bar
    """
    c = Canvas(16, 16)
    cedar, cream, wood, dw = R["cedar"], R["cream"], R["wood"], R["darkwood"]
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]

    # --- Ground Contact Shadow under 4 splayed legs (y=12..15) ---
    c.shadow(2, 13, inner=True)
    c.shadow(14, 12, inner=True)
    c.shadow(15, 12, inner=False)
    for x in (2, 3, 4):
        c.shadow(x, 15, inner=(x == 3))
    for x in (12, 13, 14):
        c.shadow(x, 15, inner=(x <= 13))
    c.shadow(14, 14, inner=True)

    # --- Front Pair of Splayed Legs (further north, y=9..12, peeking outside) ---
    # Front-left leg
    c.set(2, 9, wood[3])
    c.set(2, 10, cedar[4])
    c.set(1, 11, cedar[3])
    c.set(1, 12, steel[1])  # rubber non-slip foot glide
    # Front-right leg
    c.set(13, 9, wood[2])
    c.set(13, 10, cedar[3])
    c.set(14, 11, wood[2])
    c.set(14, 12, steel[0])  # rubber non-slip foot glide

    # Side stabilizer rungs connecting front & rear legs (y=11)
    c.set(2, 11, cedar[4])
    c.set(13, 11, wood[2])

    # --- Protruding White Feeding Tray at North & Side Armrest Wings (y=1..4, x=2..13) ---
    # North lip of white molded plastic tray sticking forward toward table
    c.set(3, 1, cw[2])
    for x in range(4, 12):
        c.set(x, 1, white[6] if x <= 8 else white[5])
    c.set(12, 1, cw[1])

    # Left & right wrap-around tray wings extending past backrest stiles (x=2..3 & x=12..13)
    c.set(2, 2, cw[2]);    c.set(3, 2, white[6])
    c.set(12, 2, cw[3]);   c.set(13, 2, cw[1])  # cup-holder dimple on right tray corner
    c.set(2, 3, cw[3]);    c.set(13, 3, cw[1])
    c.set(2, 4, cw[1]);    c.set(13, 4, cw[0])

    # --- Pale Beechwood Backrest Seen from South (y=2..7, x=3..12) ---
    # Top rounded wooden crest rail bevel (y=2, x=4..11)
    c.set(4, 2, wood[2])
    for x in range(5, 11):
        c.set(x, 2, cream[6] if x <= 8 else cedar[6])
    c.set(11, 2, wood[2])

    # Rear face of pale beechwood backrest (y=3..7, x=3..12)
    for y in range(3, 8):
        c.set(3, y, wood[2])   # left wooden stile outline
        c.set(4, y, cream[5] if y <= 5 else cedar[6])  # sunlit left stile
        c.set(11, y, cedar[4] if y <= 5 else cedar[3])  # shaded right stile
        c.set(12, y, wood[1])  # right wooden stile outline
        for x in range(5, 11):
            if y == 4 and 6 <= x <= 9:
                # Classic famires curved hand-hold cutout slot in backrest!
                c.set(x, y, dw[2])
            elif y == 5 and 6 <= x <= 9:
                # Sunlit lower wood bevel of the cutout slot
                c.set(x, y, cream[6] if x <= 7 else cedar[6])
            else:
                if x + y <= 10:
                    c.set(x, y, cream[5])
                elif x >= 9 or y == 7:
                    c.set(x, y, cedar[4])
                else:
                    c.set(x, y, cedar[5])

    # Subtle joinery dowel dots on rear stiles
    c.set(4, 4, wood[4])
    c.set(11, 4, wood[3])

    # --- Wooden Seat Box & Apron (y=8..9, x=3..12) ---
    c.set(3, 8, wood[2])
    for x in range(4, 11):
        c.set(x, 8, cream[5] if x <= 7 else cedar[5])
    c.set(11, 8, cedar[4])
    c.set(12, 8, wood[1])

    c.set(3, 9, wood[1])
    for x in range(4, 12):
        c.set(x, 9, wood[3] if x <= 7 else wood[2])
    c.set(12, 9, dw[1])

    # --- Rear Splayed Beechwood Legs & Horizontal Footrest ("발판", y=10..14) ---
    # Rear-left splayed leg: (4,10) -> (3,11..12) -> (2,13..14)
    c.set(4, 10, cedar[5]); c.set(5, 10, wood[2])
    c.set(3, 11, cream[5]); c.set(4, 11, wood[3])
    c.set(3, 12, cedar[5])
    c.set(2, 13, cream[4]); c.set(3, 13, wood[2])
    c.set(2, 14, steel[1]); c.set(3, 14, dw[1])  # rubber foot cap

    # Rear-right splayed leg: (11,10) -> (12,11..12) -> (13,13..14)
    c.set(10, 10, wood[2]); c.set(11, 10, cedar[4])
    c.set(11, 11, wood[2]); c.set(12, 11, cedar[3])
    c.set(12, 12, cedar[3])
    c.set(12, 13, wood[1]); c.set(13, 13, cedar[3])
    c.set(12, 14, dw[0]);   c.set(13, 14, steel[0])  # rubber foot cap

    # Sturdy horizontal wooden footrest bar spanning across y=12, x=4..11
    for x in range(4, 12):
        c.set(x, 12, cream[5] if x <= 7 else cedar[5])
        c.set(x, 13, wood[2] if x <= 8 else wood[1])

    return c.save("jp-ogv2-in-fr-kids-chair.png")


# =============================================================================
# 3. jp-ogv2-in-fr-pass-window.png (32x48, 2x3) - Kitchen Pass Window & Counter
# =============================================================================
def gen_fr_pass_window() -> Path:
    """2x3 famires kitchen pass-through window (wall y=1..28) + lower counter (y=31..47).

    Leaves y=29..30 transparent so the 2-tile partition wall baseboard shows cleanly
    between the recessed stainless pass opening and the floor-row service cabinet.
    """
    c = Canvas(32, 48)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    asph, ink = R["asphalt"], R["ink"]
    org, yel, red = R["orange"], R["yellow"], R["red"]
    cha, wood, dw, cream, fol = R["cha"], R["wood"], R["darkwood"], R["cream"], R["foliage"]

    # =========================================================================
    # PART A: Wall-Recessed Stainless Pass-Through Window (y=1..28, x=1..30)
    # =========================================================================
    # Outer stainless frame outline (material-tinted steel, zero #000000)
    c.hline(2, 29, 1, steel[2])
    c.vline(1, 2, 27, steel[2])
    c.vline(30, 2, 27, steel[0])

    # Brushed stainless outer casing (x=2..29, y=2..25)
    for y in range(2, 26):
        c.set(2, y, cw[5] if y < 16 else steel[5])
        c.set(3, y, steel[4])
        c.set(28, y, steel[4] if y < 12 else steel[3])
        c.set(29, y, steel[2])
    c.hline(2, 29, 2, cw[5])
    c.set(29, 2, steel[4])
    c.hline(3, 28, 3, steel[4])
    # Mitred corner joinery ticks
    c.set(2, 2, white[6]); c.set(3, 3, steel[2])
    c.set(29, 2, steel[3]); c.set(28, 3, steel[2])

    # Inner shadow reveal of recessed kitchen opening (x=4..27, y=4..22)
    c.rect(4, 4, 27, 22, asph[0])
    # Subtle commercial kitchen back-wall tile & stainless shelf depth (y=11..21)
    for y in range(11, 22):
        for x in range(5, 27):
            if y == 16:
                c.set(x, y, asph[2])  # distant kitchen prep counter line
            elif y < 16 and (x % 4 == 0 or y == 13):
                c.set(x, y, asph[1])  # dim back-kitchen wall tiles
            elif y > 16:
                c.set(x, y, ink[0] if x > 15 else asph[0])

    # Distant stainless stockpot on kitchen range (left background, x=5..8, y=12..15)
    c.rect(5, 13, 8, 15, steel[1])
    c.hline(5, 8, 13, steel[3])
    c.set(6, 12, steel[3]); c.set(7, 12, steel[2])

    # Distant copper/steel sauce pan stack on kitchen rack (right background, x=23..26, y=13..15)
    c.hline(23, 26, 14, cha[2])
    c.hline(23, 25, 13, cha[4])
    c.hline(23, 26, 15, steel[1])

    # --- Overhead Stainless Reflector & Orange Infrared Heat-Lamp Strip (y=4..10) ---
    # Reflector hood + aluminum order-ticket clip bar (y=4..5, x=5..26)
    c.hline(5, 26, 4, steel[4])
    c.hline(5, 26, 5, steel[2])

    # Glowing orange-gold infrared food-warmer lamp tube (y=6..7, x=6..25)
    c.set(5, 6, steel[1]); c.set(26, 6, steel[1])
    for x in range(6, 26):
        if x in (6, 25):
            c.set(x, 6, org[3])
            c.set(x, 7, red[2])
        else:
            c.set(x, 6, yel[5] if (x % 3 != 0) else org[5])
            c.set(x, 7, org[4] if (x % 2 == 0) else org[3])

    # Downward warm amber radiant heat glow rays inside dark kitchen pass (y=8..10)
    for x in range(7, 25):
        if x % 2 == 1:
            c.set(x, 8, org[2])
            if x in (9, 13, 17, 21):
                c.set(x, 9, red[1])
                c.set(x, 10, cha[1])
        else:
            c.set(x, 8, red[1])

    # Two clipped white kitchen order tickets ("전표") hanging at sides (x=5..6 & x=24..25)
    for tx in (5, 24):
        c.rect(tx, 5, tx + 1, 8, cream[5])
        c.set(tx, 5, white[6])
        c.set(tx + 1, 7, steel[3])  # tiny handwritten order line

    # --- Brushed Stainless Pass Sill / Counter Shelf (y=23..28, x=1..30) ---
    # 3/4 Horizontal shelf surface (y=23..25, x=3..28) catching warm amber lamp reflection
    for y in range(23, 26):
        for x in range(3, 29):
            if y == 23:
                c.set(x, y, steel[4] if (x < 7 or x > 24) else cream[3])
            elif y == 24:
                c.set(x, y, cw[4] if x < 16 else steel[5])
            else:
                c.set(x, y, steel[6] if x < 18 else steel[5])

    # Protruding stainless bullnose sill front (y=26..28, x=1..30)
    c.hline(1, 30, 26, cw[5])
    c.set(1, 26, steel[3]); c.set(30, 26, steel[2])
    c.hline(1, 30, 27, steel[4])
    c.set(1, 27, steel[2]); c.set(29, 27, steel[3]); c.set(30, 27, steel[1])
    c.hline(1, 30, 28, steel[0])

    # --- Two Steaming Hot Famires Dishes on the Pass Shelf (y=14..25) ---
    # Dish 1 (Left, x=6..14, y=21..25): Hamburg Steak Demi-Glace & Rice on Oval White Plate
    c.hline(7, 13, 25, steel[2])  # plate contact shadow on stainless shelf
    # Oval white ceramic rim
    c.hline(7, 13, 21, white[5])
    c.hline(6, 14, 22, white[6])
    c.hline(6, 14, 23, white[6])
    c.set(14, 22, cw[3]); c.set(14, 23, cw[2])
    c.hline(7, 13, 24, cw[4])
    c.set(12, 24, cw[3]); c.set(13, 24, cw[2])
    # Savory hamburg + demi-glace + sunny egg + rice + parsley
    c.set(7, 22, white[6]); c.set(8, 22, cream[6])  # fluffy rice
    c.set(9, 22, cha[3]);   c.set(10, 22, cha[4]); c.set(11, 22, cha[2])  # hamburg steak
    c.set(8, 23, cha[2]);   c.set(9, 23, red[2]);  c.set(10, 23, cha[3]); c.set(11, 23, cha[1])
    c.set(10, 21, yel[5])   # sunny egg yolk
    c.set(12, 22, fol[5])   # fresh green garnish
    # Curly white steam wisps rising above Dish 1 (y=14..19)
    for sx, sy, scol in [
        (9, 19, white[6]), (8, 18, cw[4]), (9, 17, white[5]), (10, 16, cw[3]), (9, 15, steel[5]),
        (11, 19, cw[4]),   (12, 18, steel[5]), (11, 16, steel[4]),
    ]:
        c.set(sx, sy, scol)

    # Dish 2 (Right, x=16..24, y=21..25): Golden Omurice with Red Ketchup Swirl
    c.hline(17, 23, 25, steel[2])  # plate contact shadow
    c.hline(17, 23, 21, white[5])
    c.hline(16, 24, 22, white[6])
    c.hline(16, 24, 23, white[6])
    c.set(24, 22, cw[3]); c.set(24, 23, cw[2])
    c.hline(17, 23, 24, cw[4])
    c.set(22, 24, cw[3]); c.set(23, 24, cw[2])
    # Plump golden omurice + ketchup drizzle + broccoli floret
    c.set(18, 22, yel[5]); c.set(19, 22, yel[5]); c.set(20, 22, yel[4]); c.set(21, 22, org[4])
    c.set(18, 23, yel[4]); c.set(19, 23, red[3]); c.set(20, 23, red[4]); c.set(21, 23, org[3])
    c.set(19, 21, red[3])  # ketchup ribbon peak
    c.set(22, 22, fol[5]); c.set(22, 23, fol[3])  # green garnish
    # Curly white steam wisps rising above Dish 2 (y=14..19)
    for sx, sy, scol in [
        (19, 19, white[6]), (20, 18, cw[4]), (19, 17, white[5]), (18, 16, cw[3]), (19, 15, steel[5]),
        (21, 19, cw[4]),    (22, 17, steel[5]), (21, 16, steel[4]),
    ]:
        c.set(sx, sy, scol)

    # Little silver call-bell on far right of pass shelf (x=26..27, y=23..24)
    c.set(26, 22, yel[4])
    c.set(26, 23, cw[5]); c.set(27, 23, steel[4])
    c.set(26, 24, steel[2]); c.set(27, 24, steel[1])

    # =========================================================================
    # PART B: Floor-Row Stainless Service Cabinet (y=31..47, x=2..30)
    # =========================================================================
    # Ground Contact Shadow (y=46..47 & right side x=30, y=34..46)
    for x in range(3, 31):
        c.shadow(x, 46, inner=(x <= 29))
    for x in range(4, 30):
        c.shadow(x, 47, inner=False)
    for y in range(34, 46):
        c.shadow(30, y, inner=True)

    # 3/4 Brushed Stainless Countertop (y=31..35, x=2..29)
    c.hline(2, 29, 31, steel[2])
    for y in range(32, 35):
        c.set(2, y, steel[3])
        c.set(29, y, steel[1])
        for x in range(3, 29):
            if x + (y - 32) * 3 < 16:
                c.set(x, y, cw[5] if ((x + y) % 5 != 0) else steel[6])
            elif x < 24:
                c.set(x, y, steel[6])
            else:
                c.set(x, y, steel[5])

    # Stacked dark-mahogany famires serving trays on left corner of counter (x=4..10, y=31..34)
    c.hline(5, 10, 31, wood[1])
    c.set(4, 32, wood[2]); c.hline(5, 9, 32, cha[5]); c.set(10, 32, cha[3])
    c.set(4, 33, wood[2]); c.hline(5, 9, 33, cha[4]); c.set(10, 33, wood[1])
    c.hline(4, 10, 34, dw[1])  # stacked tray shadow rim

    # Napkin / cutlery caddy on right corner of counter (x=24..27, y=31..33)
    c.rect(24, 31, 27, 33, wood[3])
    c.set(25, 31, white[6]); c.set(26, 31, white[5])  # folded paper napkins peeking up
    c.hline(24, 27, 33, wood[1])

    # Crisp bullnose front counter lip (y=35) + under-lip shadow (y=36)
    c.hline(2, 29, 35, white[5])
    c.set(2, 35, steel[3]); c.set(28, 35, steel[5]); c.set(29, 35, steel[2])
    c.hline(2, 29, 36, steel[2])
    c.set(29, 36, steel[0])

    # Commercial Double Sliding Stainless Cabinet Doors (y=37..43, x=2..29)
    for y in range(37, 44):
        c.set(2, y, steel[2])
        c.set(29, y, steel[0])
        # Left sliding door (x=3..15)
        for x in range(3, 16):
            if x == 15:
                c.set(x, y, steel[1])  # center overlap shadow seam
            elif x == 3 or y == 37:
                c.set(x, y, steel[5])
            elif x + (y - 37) < 13:
                c.set(x, y, steel[5])
            else:
                c.set(x, y, steel[4])
        # Right sliding door (x=16..28)
        for x in range(16, 29):
            if x == 16:
                c.set(x, y, steel[5])  # sunlit leading edge of overlapping door
            elif x == 28 or y == 43:
                c.set(x, y, steel[3])
            else:
                c.set(x, y, steel[4] if x < 23 else steel[3])

    # Recessed vertical pocket handles on both doors (x=13 and x=18, y=39..41)
    for hy in range(39, 42):
        c.set(12, hy, steel[2]); c.set(13, hy, steel[6])
        c.set(18, hy, steel[1]); c.set(19, hy, steel[5])

    # Subtle 2-slit ventilation louvers near lower corners of doors
    for ly in (41, 42):
        c.hline(5, 8, ly, steel[3] if ly == 41 else steel[2])
        c.hline(23, 26, ly, steel[2])

    # Recessed dark stainless kick-plate ("걸레받이", y=44..45, x=2..29)
    c.hline(2, 29, 44, steel[1])
    c.set(29, 44, steel[0])
    c.hline(2, 29, 45, steel[0])

    return c.save("jp-ogv2-in-fr-pass-window.png")


# =============================================================================
# 4. jp-ogv2-in-futon.png (16x32, 1x2) - Laid-Out Japanese Floor Futon Bed
# =============================================================================
def gen_futon() -> Path:
    """1x2 walkable floor futon: sobagara pillow at head, crisp white collar,
    refreshing Japanese blue/indigo quilted comforter with side ties, thin front edge.
    """
    c = Canvas(16, 32)
    cream, kinari = R["cream"], R["kinari"]
    white, cw = R["white"], R["coolwhite"]
    blue, navy = R["blue"], R["navy"]
    straw, wood = R["straw"], R["wood"]

    # --- Ground Contact Shadow (bottom & right edge, y=28..30, x=14) ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(5, 29):
        c.shadow(14, y, inner=(y >= 12))

    # --- Cream Quilted Cotton Shikibuton Under-Mattress (x=1..13, y=3..28) ---
    for y in range(3, 29):
        for x in range(1, 14):
            if (y in (3, 28)) and (x in (1, 13)):
                continue
            if y == 3 or (y == 4 and x in (1, 13)):
                c.set(x, y, kinari[0])
            elif y == 28:
                c.set(x, y, kinari[0])
            elif x == 1:
                c.set(x, y, cream[1] if y < 12 else navy[0])
            elif x == 13:
                c.set(x, y, kinari[0])
            elif y == 27:
                # Thin walkable 3/4 front cotton mattress edge peeking under comforter
                c.set(x, y, cream[5] if x < 8 else cream[3])
            else:
                if x + y < 12:
                    c.set(x, y, cream[6])
                elif x > 10:
                    c.set(x, y, cream[4])
                else:
                    c.set(x, y, cream[5])

    # Subtle cotton quilting tufts on head of shikibuton
    c.set(3, 7, kinari[2]); c.set(11, 7, kinari[2])

    # --- Cylindrical Sobagara (Buckwheat-Hull) Pillow at Head (x=4..10, y=2..6) ---
    c.hline(5, 11, 7, cream[2])  # soft cast shadow on mattress
    c.set(11, 5, cream[2]); c.set(11, 6, cream[2])
    c.hline(5, 9, 2, wood[2])
    # Sunlit upper cylinder curve (y=3): natural woven sobagara ends + white center band
    c.set(4, 3, wood[2]);  c.set(5, 3, straw[5]); c.set(6, 3, white[6]); c.set(7, 3, white[6]); c.set(8, 3, white[5]); c.set(9, 3, straw[4]); c.set(10, 3, wood[2])
    # Mid cylinder (y=4)
    c.set(4, 4, straw[2]); c.set(5, 4, straw[4]); c.set(6, 4, white[6]); c.set(7, 4, white[5]); c.set(8, 4, cw[4]);    c.set(9, 4, straw[3]); c.set(10, 4, straw[1])
    # Lower shaded curve (y=5)
    c.set(4, 5, wood[2]);  c.set(5, 5, straw[2]); c.set(6, 5, cw[3]);    c.set(7, 5, cw[3]);    c.set(8, 5, cw[2]);    c.set(9, 5, straw[1]); c.set(10, 5, wood[1])
    c.hline(5, 9, 6, straw[0])

    # --- Turned-Back Crisp White Collar Sheet ("흰 깃", y=9..12, x=1..13) ---
    c.hline(2, 12, 9, cw[2])
    for y in (10, 11):
        c.set(1, y, cw[1])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            if y == 10:
                c.set(x, y, white[6] if x < 9 else white[5])
            else:
                c.set(x, y, white[5] if x < 8 else cw[4])
    c.hline(2, 12, 12, cw[2])
    c.set(3, 12, white[4]); c.set(4, 12, white[4]); c.set(5, 12, white[4])

    # --- Refreshing Blue-Indigo Quilted Kakebuton Comforter ("푸른 이불", y=13..26, x=1..13) ---
    for y in range(13, 27):
        for x in range(1, 14):
            if y == 26 and x in (1, 13):
                c.set(x, y, cream[3] if x == 1 else kinari[1])
                continue
            if x == 1:
                c.set(x, y, blue[1] if y < 21 else navy[0])
                continue
            if x == 13 or y == 26:
                c.set(x, y, navy[0])
                continue
            if y == 25:
                # Thin 3/4 quilted blanket front edge
                c.set(x, y, blue[1] if x > 7 else blue[2])
                continue
            if y == 24:
                # Soft puffy front comforter roll
                c.set(x, y, blue[4] if x < 8 else blue[3])
                continue

            # Gentle diagonal sleeping folds + top-left daylight
            fold_val = (x + y * 2) % 9
            if x <= 5 and y <= 17:
                col = blue[4] if fold_val not in (0, 1) else blue[3]
            elif fold_val == 0:
                col = blue[1]
            elif fold_val in (1, 2) and x < 10:
                col = blue[4]
            elif x >= 10 or y >= 22:
                col = blue[2]
            else:
                col = blue[3]
            c.set(x, y, col)

    # Woven Japanese shippo/star cross-stitch dots across the blue comforter
    motifs = [(4, 15), (9, 15), (6, 18), (10, 19), (4, 21), (8, 22)]
    for mx, my in motifs:
        c.set(mx, my, white[5] if mx < 9 else cw[4])
        c.set(mx - 1, my, blue[5] if mx < 8 else blue[4])
        c.set(mx + 1, my, blue[3])
        c.set(mx, my - 1, blue[5] if my < 19 else blue[4])
        c.set(mx, my + 1, blue[3])

    # Tiny sky-blue cotton cover side-ties (musubi-himo) on right edge (preserving before_strip charm)
    c.set(14, 16, blue[4]); c.set(14, 21, blue[3])

    return c.save("jp-ogv2-in-futon.png")


# =============================================================================
# 5. jp-ogv2-in-genkan-mat.png (32x16, 2x1) - Woven Genkan Hallway Mat
# =============================================================================
def gen_genkan_mat() -> Path:
    """2x1 flat woven genkan floor mat placed on hallway wood just above agarikamachi:
    beige woven center with 5 folk diamond motifs, reddish-brown wool border, knotted end fringes.
    """
    c = Canvas(32, 16)
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    brick, aka, maple, cha = R["brick"], R["aka"], R["maple"], R["cha"]

    # --- Thin 1px Ground Contact Shadow (flat walkable textile, y=13 & right side) ---
    for x in range(4, 29):
        c.shadow(x, 13, inner=(x <= 27))
    for y in (5, 7, 9, 11, 12):
        c.shadow(30, y, inner=False)

    # --- Knotted Cotton Tassel Fringes at Left (x=1..2) & Right (x=28..29), y=3..11 ---
    for y in range(3, 12):
        if y % 2 == 1:
            # Full knotted fringe tassel strand
            c.set(1, y, cream[6] if y <= 7 else cream[5])
            c.set(2, y, cream[4])
            c.set(28, y, cream[4])
            c.set(29, y, cream[5] if y <= 7 else cream[3])
        else:
            # Recessed knot root between strands so tassels read individually!
            c.set(2, y, kinari[1])
            c.set(28, y, kinari[0])

    # --- Reddish-Brown Woven Wool Border ("붉은 갈색 테두리", x=3..27, y=2..12) ---
    # Soft madder-brown outer edges (zero #000000)
    c.hline(3, 27, 2, brick[1])
    c.vline(3, 3, 11, brick[2])
    c.vline(27, 3, 11, maple[0])
    # 1px flat woven mat front thickness at y=12
    for x in range(3, 28):
        c.set(x, 12, brick[1] if (x % 2 == 0) else maple[1])
    c.set(3, 12, maple[0]); c.set(27, 12, maple[0])

    # Rich twill-woven reddish-brown border bands (top y=3..4, bottom y=10..11, sides x=4, 26)
    for y in range(3, 12):
        for x in range(4, 27):
            weave = ((x + y) % 2 == 0)
            if y == 3:
                c.set(x, y, aka[5] if (x < 18 and weave) else brick[4])
            elif y == 4:
                c.set(x, y, straw[4] if (5 <= x <= 25 and x % 2 == 1) else brick[3])
            elif y == 10:
                c.set(x, y, straw[3] if (5 <= x <= 25 and x % 2 == 1) else brick[3])
            elif y == 11:
                c.set(x, y, brick[3] if weave else brick[2])
            elif x == 4:
                c.set(x, y, brick[4] if weave else aka[4])
            elif x == 26:
                c.set(x, y, brick[2] if weave else brick[3])

    # --- Warm Oatmeal-Beige Jacquard Center Field ("베이지 바탕", x=5..25, y=5..9) ---
    for y in range(5, 10):
        for x in range(5, 26):
            if y == 5 and x < 20:
                col = cream[6] if ((x + y) % 2 == 0) else cream[5]
            elif y == 9 or x >= 23:
                col = cream[4] if ((x + y) % 2 == 0) else cream[3]
            else:
                col = cream[5] if ((x + y) % 2 == 0) else cream[4]
            c.set(x, y, col)

    # 5 Symmetric Woven Folk Diamond Medallions across y=6..8 (cx = 7, 11, 15, 19, 23)
    for cx in (7, 11, 15, 19, 23):
        c.set(cx, 6, straw[2])
        c.set(cx - 1, 7, straw[2])
        c.set(cx, 7, brick[3])  # warm madder-red woven heart dot
        c.set(cx + 1, 7, straw[1])
        c.set(cx, 8, straw[1])
        # Subtle corner accent dots between diamonds
        if cx < 23:
            c.set(cx + 2, 5, cream[3])
            c.set(cx + 2, 9, cream[3])

    return c.save("jp-ogv2-in-genkan-mat.png")


# =============================================================================
# 6. jp-ogv2-in-getabako-narrow.png (16x32, 1x2) - Narrow Genkan Shoe Cabinet
# =============================================================================
def gen_getabako_narrow() -> Path:
    """1x2 waist-high narrow wooden shoe cabinet (getabako).

    Flat, clean wooden counter top (y=8..13) so objects can be placed on top,
    shallow key/shoehorn drawer (y=15..17), breathable louvered shoe door (y=19..27),
    and recessed plinth feet with bottom-right contact shadow.
    """
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, steel, yel = R["cream"], R["steel"], R["yellow"]

    # --- Ground Contact Shadow (y=29..31, x=2..15 & right side x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, inner=False)
    for y in range(11, 30):
        c.shadow(14, y, inner=True)
        if y >= 22:
            c.shadow(15, y, inner=False)

    # --- 3/4 Flat Wooden Top Plane ("윗면에 물건을 올릴 수 있다", y=8..13, x=1..13) ---
    # Subtle low rear gallery lip (y=8) so keys/items placed on top look framed
    c.hline(2, 12, 8, wood[2])
    c.set(1, 8, wood[2]); c.set(13, 8, dw[2])
    c.hline(2, 12, 9, cedar[6])
    c.set(2, 9, cream[5]); c.set(12, 9, cedar[4])

    # Smooth flat warm cedar/walnut counter top surface (y=10..12, x=1..13)
    for y in range(10, 13):
        c.set(1, y, wood[3] if y < 12 else wood[2])
        c.set(13, y, dw[2])
        for x in range(2, 13):
            if y == 10 and x <= 8:
                col = cedar[6] if x % 4 != 0 else cedar[5]
            elif x >= 10:
                col = cedar[4]
            else:
                col = cedar[5] if ((x + y * 3) % 5 != 0) else cedar[4]
            c.set(x, y, col)

    # Crisp sunlit front chamfer bevel of wooden counter top (y=13) + under-overhang shadow (y=14)
    c.set(1, 13, wood[3])
    for x in range(2, 13):
        c.set(x, 13, cream[5] if x <= 7 else cedar[6])
    c.set(13, 13, wood[2])

    c.hline(1, 13, 14, dw[2])
    c.set(13, 14, dw[0])

    # --- Cabinet Carcass & Joinery Front (y=15..29, x=1..13) ---
    for y in range(15, 30):
        c.set(1, y, wood[2] if y < 24 else wood[1])  # left outer frame outline
        c.set(2, y, wood[4] if y < 23 else wood[3])  # sunlit left wooden stile
        c.set(12, y, wood[2])                        # right wooden stile
        c.set(13, y, dw[0])                          # right dark walnut outline

    # 1) Upper Shallow Accessory Drawer (shoehorn / hankostamp drawer, y=15..17, x=3..11)
    for x in range(3, 12):
        c.set(x, 15, cedar[4] if x <= 7 else wood[4])
        c.set(x, 16, wood[4] if x <= 8 else wood[3])
        c.set(x, 17, wood[3] if x <= 6 else wood[2])
    # Brushed brass cup-pull handle centered on drawer (x=6..8, y=16)
    c.set(6, 16, yel[4]); c.set(7, 16, yel[3]); c.set(8, 16, dw[1])
    # Horizontal rail divider below drawer (y=18)
    c.hline(2, 12, 18, dw[2])
    c.hline(3, 11, 19, wood[4])

    # 2) Breathable Slatted Louver Shoe Door (y=20..27, x=3..11)
    for y in range(20, 28):
        c.set(3, y, cedar[4] if y < 25 else wood[4])   # door left stile
        c.set(10, y, wood[3])                          # door right stile
        c.set(11, y, dw[2])                            # door right shadow reveal
        for x in range(4, 10):
            if y == 27:
                c.set(x, y, wood[3])                   # door bottom rail
            elif y % 2 == 0:
                # Sunlit angled wooden louver blade
                c.set(x, y, cedar[5] if x <= 6 else cedar[4])
            else:
                # Ventilated dark louver slot shadow
                c.set(x, y, dw[1])

    # Brushed steel/brass vertical door handle on right door stile (x=10, y=22..24)
    c.set(10, 22, steel[5])
    c.set(10, 23, steel[4])
    c.set(10, 24, steel[2])
    c.set(9, 23, dw[1])  # subtle handle shadow

    # 3) Cabinet Bottom Plinth & Recessed Arch Feet (y=28..29, x=1..13)
    c.hline(2, 12, 28, wood[2])
    c.set(2, 28, wood[3]); c.set(12, 28, dw[2])
    # Left & right corner block feet at y=29 with recessed dark toe-space in center (x=5..9)
    c.set(1, 29, dw[1]); c.set(2, 29, wood[2]); c.set(3, 29, wood[1]); c.set(4, 29, dw[1])
    for x in range(5, 10):
        c.set(x, 29, R["ink"][0])
    c.set(10, 29, dw[1]); c.set(11, 29, dw[1]); c.set(12, 29, dw[0]); c.set(13, 29, dw[0])

    return c.save("jp-ogv2-in-getabako-narrow.png")


def main() -> None:
    generated = [
        gen_floor_lamp(),
        gen_fr_kids_chair(),
        gen_fr_pass_window(),
        gen_futon(),
        gen_genkan_mat(),
        gen_getabako_narrow(),
    ]
    for p in generated:
        print(f"Generated {p.relative_to(REPO_ROOT)} ({Image.open(p).size})")


if __name__ == "__main__":
    main()
