#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b31_sc.

Generates 6 Gold-standard 3/4 top-down RPG school interior objects for `jp-city`:
  1. jp-ogv2-in-sc-scale.png       (16x32, 1x2) - School infirmary digital weighing scale
  2. jp-ogv2-in-sc-sink.png        (16x32, 1x2) - School wall-mounted porcelain sink & mirror
  3. jp-ogv2-in-sc-urinal.png      (16x32, 1x2) - School wall-mounted porcelain stall urinal
  4. jp-ogv2-in-sc-nurse-bed.png   (16x48, 1x3) - School infirmary single bed (north steel headboard)
  5. jp-ogv2-in-sc-book-island.png (32x32, 2x2) - Double-sided low library book island (2-bay, 2-tier)
  6. jp-ogv2-in-sc-whiteboard.png  (32x32, 2x2) - Staff room monthly schedule calendar whiteboard

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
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
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-sc-scale.png (16x32, 1x2) - School Infirmary Weighing Scale
# =============================================================================
def gen_sc_scale() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro, tile = R["steel"], R["kuro"], R["tile"]
    grn, fol, teal = R["green"], R["foliage"], R["teal"]
    red, blue = R["red"], R["blue"]

    # --- Ground contact shadow (bottom & right of base platform) ---
    for y in range(29, 31):
        for x in range(3, 15):
            if y == 30 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 13))
    for y in range(21, 30):
        c.shadow(14, y, inner=(y >= 25))

    # --- Weighing Platform Base (x=2..13, y=19..29) ---
    # 3/4 Top Enameled Steel Deck (y=19..25)
    c.hline(3, 12, 19, cw[2])
    c.set(12, 19, cw[1])
    for y in range(20, 26):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, cw[3] if y < 24 else cw[2])
            elif x == 13:
                c.set(x, y, cw[0])
            elif y == 20:
                c.set(x, y, white[6] if x < 9 else white[5])
            elif y == 25:
                # Crisp sunlit front-top enamel lip
                c.set(x, y, white[6] if x < 10 else white[5])
            else:
                # Side enamel deck around non-slip rubber footpad
                c.set(x, y, white[6] if x == 3 else cw[4])

    # Recessed Non-Slip Ribbed Rubber Foot Mat (x=4..11, y=21..24)
    for y in range(21, 25):
        for x in range(4, 12):
            if y == 21:
                c.set(x, y, steel[1] if x not in (7, 8) else cw[3])
            elif x in (7, 8):
                # Subtle center enamel divider strip between left & right footpads
                c.set(x, y, cw[4] if x == 7 else cw[3])
            else:
                # Ribbed dark slate-rubber grip texture
                rib = (y % 2 == 0)
                if x < 7:
                    c.set(x, y, tile[3] if rib else steel[2])
                else:
                    c.set(x, y, steel[3] if rib else steel[1])

    # Front Vertical Metal Scale Skirt & Load-Cell Chassis (y=26..29, x=2..13)
    for x in range(2, 14):
        if x == 2:
            c.set(x, 26, cw[1])
            c.set(x, 27, steel[2])
            c.set(x, 28, steel[1])
        elif x == 13:
            c.set(x, 26, steel[1])
            c.set(x, 27, steel[0])
            c.set(x, 28, steel[0])
        else:
            c.set(x, 26, cw[3] if x < 9 else cw[2])
            c.set(x, 27, steel[5] if x < 7 else (steel[4] if x < 11 else steel[3]))
            c.set(x, 28, cw[1] if x < 9 else cw[0])

    # Small blue manufacturer nameplate on front skirt (x=7..8, y=27)
    c.set(7, 27, blue[3])
    c.set(8, 27, blue[2])

    # Recessed rubber leveling feet at bottom corners (y=29)
    c.set(3, 29, kuro[2]); c.set(4, 29, kuro[1])
    c.set(11, 29, kuro[1]); c.set(12, 29, kuro[0])

    # --- Rear Die-Cast Column Collar & Slender Vertical Pillar (x=6..9, y=10..20) ---
    # Bolted base collar socket (x=6..9, y=19..20)
    c.set(6, 19, steel[2]); c.set(7, 19, steel[5]); c.set(8, 19, steel[3]); c.set(9, 19, steel[0])
    c.set(6, 20, steel[3]); c.set(7, 20, white[6]); c.set(8, 20, steel[4]); c.set(9, 20, steel[1])
    c.set(10, 20, cw[3])  # tiny collar cast shadow on white deck

    # Slender cylindrical steel column (y=10..18)
    for y in range(10, 19):
        c.set(6, y, steel[2] if y < 15 else steel[1])
        # Specular metallic column highlight on left-center + subtle height-rod ticks
        if y in (12, 13):
            c.set(7, y, white[6])
        else:
            c.set(7, y, steel[6] if y % 2 == 1 else steel[5])
        c.set(8, y, steel[4] if y % 2 == 0 else steel[3])
        c.set(9, y, steel[0])

    # Neck bracket shadow right beneath display head (y=10)
    c.set(6, 10, kuro[1]); c.set(7, 10, kuro[2]); c.set(8, 10, kuro[1]); c.set(9, 10, kuro[0])

    # --- Top Digital Display Head (x=3..12, y=3..9) ---
    # 3/4 Top Metallic Sun-Hood (y=3..4)
    c.hline(4, 11, 3, kuro[2])
    c.set(11, 3, kuro[1])
    c.set(3, 4, steel[2])
    c.hline(4, 8, 4, steel[6])
    c.hline(9, 11, 4, steel[4])
    c.set(12, 4, kuro[0])
    c.set(5, 4, white[6])  # crisp top-left metallic glint

    # Angled Display Housing & Recessed Bezel (y=5..9, x=3..12)
    for y in range(5, 10):
        for x in range(3, 13):
            if x == 3:
                c.set(x, y, steel[3] if y < 8 else steel[2])
            elif x == 12:
                c.set(x, y, kuro[0])
            elif y == 9:
                c.set(x, y, kuro[2] if x < 8 else kuro[1])
            elif x in (4, 11):
                c.set(x, y, kuro[4] if x == 4 else kuro[2])
            else:
                c.set(x, y, kuro[2])

    # Recessed Glowing Green Display Window (x=5..10, y=5..7) - Pure light cluster, ZERO digits!
    c.hline(5, 10, 5, grn[0])  # deep recessed hood shadow inside screen
    c.set(5, 6, grn[3])
    c.set(6, 6, grn[5])
    c.set(7, 6, fol[6])
    c.set(8, 6, grn[5])
    c.set(9, 6, grn[4])
    c.set(10, 6, grn[2])

    c.set(5, 7, grn[1])
    c.set(6, 7, grn[4])
    c.set(7, 7, grn[4])
    c.set(8, 7, teal[4])
    c.set(9, 7, grn[3])
    c.set(10, 7, grn[1])

    # Lower bezel status dots (zero/tare indicator dots, y=8)
    c.hline(5, 10, 8, kuro[1])
    c.set(5, 8, teal[4])
    c.set(10, 8, red[3])

    return c.save("jp-ogv2-in-sc-scale.png")


# =============================================================================
# 2. jp-ogv2-in-sc-sink.png (16x32, 1x2) - School Wall-Mounted Porcelain Sink
# =============================================================================
def gen_sc_sink() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, glass, tile = R["steel"], R["glass"], R["tile"]
    grn, blue, red = R["green"], R["blue"], R["red"]

    # --- Wall & Floor Contact Shadows ---
    # Mirror subtle wall shadow (right & bottom)
    for y in range(3, 12):
        c.shadow(13, y, inner=False)
    for x in range(4, 13):
        c.shadow(x, 12, inner=False)
    # Basin right wall shadow & floor pedestal shadow
    for y in range(16, 23):
        c.shadow(15, y, inner=False)
    for x in range(5, 12):
        c.shadow(x, 30, inner=(6 <= x <= 10))

    # --- Upper Wall Mirror (x=3..12, y=2..11) ---
    # Stainless-steel mirror frame
    c.hline(4, 11, 2, steel[5])
    c.set(3, 2, steel[3]); c.set(11, 2, steel[4]); c.set(12, 2, steel[1])
    for y in range(3, 11):
        c.set(3, y, steel[5] if y < 8 else steel[4])
        c.set(12, y, steel[1])
    # Mirror bottom mini-shelf ledge (y=11)
    c.set(3, 11, steel[2])
    c.hline(4, 9, 11, steel[5])
    c.hline(10, 11, 11, steel[3])
    c.set(12, 11, steel[0])

    # Reflective Glass Interior (x=4..11, y=3..10)
    for y in range(3, 11):
        for x in range(4, 12):
            if y == 3:
                c.set(x, y, glass[2] if x < 9 else glass[1])
            elif x + y < 12:
                c.set(x, y, glass[5])
            elif x + y < 16:
                c.set(x, y, glass[4])
            elif y == 10:
                c.set(x, y, tile[3])
            else:
                c.set(x, y, glass[3])

    # Crisp diagonal mirror specular streaks
    for sx, sy, scol in [
        (5, 8, white[6]), (6, 7, white[6]), (7, 6, white[6]), (8, 5, glass[6]), (9, 4, glass[6]),
        (7, 9, glass[6]), (8, 8, glass[6]), (9, 7, glass[5]),
    ]:
        c.set(sx, sy, scol)

    # --- Wall-Mounted Glazed White Porcelain Washbasin (x=1..14, y=14..23) ---
    # Rear Backsplash Ledge (y=14..15, x=2..13)
    c.hline(2, 13, 14, cw[2])
    c.set(13, 14, cw[1])
    c.hline(2, 13, 15, white[6])
    c.hline(10, 13, 15, white[5])

    # Classic Japanese school green bar soap on right rear corner (x=11..12, y=14..15)
    c.set(11, 14, grn[5]); c.set(12, 14, grn[3])
    c.set(11, 15, grn[4]); c.set(12, 15, cw[3])

    # 3/4 Top Rim & Deep Concave Ceramic Bowl (y=16..20, x=1..14)
    for y in range(16, 21):
        c.set(1, y, cw[2] if y < 20 else cw[1])
        c.set(2, y, white[6])
        c.set(13, y, white[5] if y == 20 else cw[4])
        c.set(14, y, cw[0])

    # Concave inner porcelain basin (x=3..12, y=16..19)
    for x in range(3, 13):
        # y=16: inner overhang shadow under rear deck
        c.set(x, 16, cw[1] if x in (3, 11, 12) else cw[2])
        # y=17: smooth upper concave bowl wall
        c.set(x, 17, cw[3] if x < 9 else cw[2])
        # y=18: basin floor
        c.set(x, 18, cw[4] if x < 8 else cw[3])
        # y=19: front inner curve rising to front lip
        c.set(x, 19, white[5] if x < 8 else (white[4] if x < 11 else cw[3]))

    # Silver sink drain strainer & stopper ring at bottom of bowl (x=7..8, y=18)
    c.set(7, 18, steel[1])
    c.set(8, 18, steel[4])

    # Gleaming sunlit front porcelain rim (y=20, x=2..13)
    c.hline(2, 9, 20, white[6])
    c.hline(10, 13, 20, white[5])

    # Chrome School Faucet Assembly (x=6..9, y=13..16)
    # Tap base & cold/hot handles
    c.set(5, 14, steel[5]); c.set(5, 15, blue[4])  # left tap + blue cold dot
    c.set(10, 14, steel[4]); c.set(10, 15, red[3])  # right tap + red dot
    c.set(6, 14, steel[3]); c.set(9, 14, steel[2])
    # Central chrome spout curving forward over basin
    c.set(7, 13, white[6]); c.set(8, 13, steel[4])
    c.set(7, 14, white[6]); c.set(8, 14, steel[5])
    c.set(7, 15, steel[6]); c.set(8, 15, steel[3])
    c.set(7, 16, steel[5]); c.set(8, 16, steel[1])

    # Rounded Front Ceramic Belly / Apron (y=21..23)
    # y=21 (x=1..14)
    c.set(1, 21, cw[1])
    c.hline(2, 5, 21, cw[4])
    c.hline(6, 10, 21, cw[3])
    c.hline(11, 13, 21, cw[2])
    c.set(14, 21, cw[0])
    # y=22 (x=2..13)
    c.set(2, 22, cw[1])
    c.hline(3, 6, 22, cw[3])
    c.hline(7, 10, 22, cw[2])
    c.hline(11, 12, 22, cw[1])
    c.set(13, 22, cw[0])
    # y=23 (x=4..11)
    c.set(4, 23, cw[0])
    c.hline(5, 8, 23, cw[1])
    c.hline(9, 11, 23, cw[0])

    # --- Exposed Chrome Drain Trap & Pedestal Pipe (y=24..30) ---
    # Brass/chrome slip-nut & P-trap collar (y=24..26)
    c.set(6, 24, steel[1]); c.set(7, 24, steel[5]); c.set(8, 24, steel[3]); c.set(9, 24, steel[0])
    for y in range(25, 29):
        c.set(6, y, steel[1])
        c.set(7, y, white[6] if y == 26 else steel[5])
        c.set(8, y, steel[4] if y == 26 else steel[3])
        c.set(9, y, steel[0])

    # Stepped floor mounting flange / base escutcheon (x=5..10, y=29..30)
    c.set(5, 29, steel[2]); c.set(6, 29, steel[5]); c.set(7, 29, steel[6])
    c.set(8, 29, steel[4]); c.set(9, 29, steel[2]); c.set(10, 29, steel[0])
    c.hline(5, 10, 30, steel[0])
    c.set(6, 30, steel[1]); c.set(7, 30, steel[2])

    return c.save("jp-ogv2-in-sc-sink.png")


# =============================================================================
# 3. jp-ogv2-in-sc-urinal.png (16x32, 1x2) - School Porcelain Stall Urinal
# =============================================================================
def gen_sc_urinal() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, tile = R["steel"], R["tile"]

    # --- Wall & Floor Contact Shadows ---
    for y in range(9, 29):
        c.shadow(13, y, inner=(y >= 24))
    for x in range(5, 13):
        c.shadow(x, 30, inner=(5 <= x <= 10))

    # --- Top Silver Flush Pipe & Push-Button Flushometer (y=2..7) ---
    # Vertical supply pipe from upper wall/ceiling (x=6..9, y=2..4)
    for y in range(2, 5):
        c.set(6, y, steel[1])
        c.set(7, y, steel[6] if y > 2 else steel[5])
        c.set(8, y, steel[3])
        c.set(9, y, steel[0])

    # Horizontal push-button flush valve body (x=5..10, y=5..6)
    c.set(5, 5, steel[5]); c.set(6, 5, white[6]); c.set(7, 5, steel[6])
    c.set(8, 5, steel[4]); c.set(9, 5, steel[2]); c.set(10, 5, steel[0])
    c.set(5, 6, steel[2]); c.set(6, 6, steel[4]); c.set(7, 6, steel[4])
    c.set(8, 6, steel[3]); c.set(9, 6, steel[1]); c.set(10, 6, steel[0])

    # Spud nut collar entering porcelain top hood (x=6..9, y=7)
    c.set(6, 7, steel[2]); c.set(7, 7, steel[5]); c.set(8, 7, steel[3]); c.set(9, 7, steel[0])

    # --- Tall Glazed White Porcelain Urinal Body (x=3..12, y=8..26) ---
    # 3/4 Rounded Top Porcelain Hood (y=8..10)
    c.set(4, 8, cw[2]); c.hline(5, 9, 8, white[5]); c.set(10, 8, cw[4]); c.set(11, 8, cw[1])
    c.set(3, 9, cw[2]); c.hline(4, 8, 9, white[6]); c.hline(9, 11, 9, white[5]); c.set(12, 9, cw[0])
    c.set(3, 10, cw[3]); c.hline(4, 7, 10, white[6]); c.hline(8, 10, 10, white[5])
    c.set(11, 10, cw[4]); c.set(12, 10, cw[0])

    # Elongated Side Wings & Deep Shaded Concave Inner Basin (y=11..23, x=3..12)
    for y in range(11, 24):
        # Left sunlit ceramic wing (x=3..4)
        c.set(3, y, cw[2] if y < 19 else cw[1])
        c.set(4, y, white[6] if y < 21 else white[5])
        # Right shaded ceramic wing (x=11..12)
        c.set(11, y, white[4] if y < 15 else cw[4])
        c.set(12, y, cw[0])

        # Recessed inner flushing channel (x=5..10)
        if y == 11:
            c.set(5, y, cw[0]); c.set(6, y, cw[0])
            c.set(7, y, steel[5]); c.set(8, y, steel[2])  # silver water spreader nozzle
            c.set(9, y, cw[0]); c.set(10, y, cw[0])
        elif y == 12:
            c.hline(5, 10, y, cw[1])
            c.set(5, y, cw[0]); c.set(10, y, cw[0])
        elif y < 22:
            # Smooth vertical ceramic shadow & glazed center highlight
            c.set(5, y, cw[1] if y < 17 else cw[2])
            c.set(6, y, cw[2] if y < 16 else cw[3])
            c.set(7, y, cw[3] if y < 15 else (cw[4] if y < 19 else white[4]))
            c.set(8, y, cw[3] if y < 17 else cw[4])
            c.set(9, y, cw[2] if y < 19 else cw[3])
            c.set(10, y, cw[1])
        else:
            # Lower catch-bowl drain sump & perforated strainer (y=22..23)
            c.set(5, y, cw[2]); c.set(6, y, cw[3]); c.set(9, y, cw[2]); c.set(10, y, cw[1])
            if y == 22:
                c.set(7, y, steel[4]); c.set(8, y, steel[1])
            else:
                c.set(7, y, steel[1]); c.set(8, y, steel[3])

    # Protruding 3/4 Lower Catch-Bowl Rim & Porcelain Belly (y=24..26)
    c.set(3, 24, cw[2]); c.hline(4, 8, 24, white[6]); c.hline(9, 10, 24, white[5])
    c.set(11, 24, cw[3]); c.set(12, 24, cw[0])

    c.set(3, 25, cw[1]); c.hline(4, 6, 25, cw[4]); c.hline(7, 9, 25, cw[3])
    c.hline(10, 11, 25, cw[2]); c.set(12, 25, cw[0])

    c.set(4, 26, cw[1]); c.hline(5, 7, 26, cw[2]); c.hline(8, 10, 26, cw[1]); c.set(11, 26, cw[0])

    # --- Recessed Ceramic Drain Pedestal / Floor Receptor Base (x=4..11, y=27..29) ---
    c.set(4, 27, tile[2]); c.hline(5, 8, 27, cw[4]); c.hline(9, 10, 27, cw[3]); c.set(11, 27, tile[0])
    c.set(4, 28, tile[1]); c.hline(5, 7, 28, cw[2]); c.hline(8, 10, 28, cw[1]); c.set(11, 28, tile[0])
    c.hline(4, 11, 29, tile[0])
    c.set(5, 29, tile[1]); c.set(6, 29, tile[1])

    return c.save("jp-ogv2-in-sc-urinal.png")


# =============================================================================
# 4. jp-ogv2-in-sc-nurse-bed.png (16x48, 1x3) - School Infirmary Single Bed
# =============================================================================
def gen_sc_nurse_bed() -> Path:
    c = Canvas(16, 48)
    white, cw = R["white"], R["coolwhite"]
    blue, glass = R["blue"], R["glass"]
    steel, kuro = R["steel"], R["kuro"]
    cedar, wood = R["cedar"], R["wood"]

    # --- Ground Contact Shadow (under bed frame & along right side x=14) ---
    for y in range(12, 46):
        c.shadow(14, y, inner=(22 <= y <= 43))
    for y in range(42, 46):
        for x in range(2, 14):
            if y == 45 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 44 and 3 <= x <= 12))

    # --- 1. North White Tubular Steel Headboard (x=1..13, y=4..11) ---
    # Curved white enameled top pipe rail (y=4..5)
    c.hline(2, 8, 4, cw[3])
    c.hline(9, 12, 4, cw[2])
    c.set(1, 5, cw[2])
    c.hline(2, 8, 5, white[6])
    c.hline(9, 11, 5, white[5])
    c.set(12, 5, cw[4])
    c.set(13, 5, cw[0])

    # Corner tubular posts (x=1..2 and x=12..13) + 3 vertical spindles (x=5, 7, 9), leaving open gaps!
    for y in range(6, 11):
        # Left 2px tubular corner post
        c.set(1, y, cw[2] if y < 9 else cw[1])
        c.set(2, y, white[6] if y < 9 else white[5])
        # 3 inner vertical white steel bars (x=5, 7, 9)
        c.set(5, y, white[6] if y < 8 else cw[4])
        c.set(7, y, white[5] if y < 8 else cw[4])
        c.set(9, y, cw[5] if y < 8 else cw[3])
        # Right 2px tubular corner post
        c.set(12, y, white[5] if y < 8 else cw[3])
        c.set(13, y, cw[0])

    # Lower headboard cross-rail meeting mattress head (y=11, x=1..13)
    c.set(1, 11, cw[1])
    c.hline(2, 8, 11, cw[3])
    c.hline(9, 12, 11, cw[2])
    c.set(13, 11, cw[0])

    # --- 2. Crisp White Fitted Sheet & Plump Infirmary Pillow (y=12..20, x=1..13) ---
    for y in range(12, 21):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, cw[2])
            elif x == 13:
                c.set(x, y, cw[0])
            elif x == 2:
                c.set(x, y, white[6] if y < 18 else white[5])
            elif x == 12:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, white[5] if x < 8 else cw[4])

    # Plump Soft White Pillow (x=3..11, y=12..18)
    c.hline(4, 10, 12, cw[3])
    for y in range(13, 18):
        for x in range(3, 12):
            if y in (13, 17) and x in (3, 11):
                continue
            if x == 3:
                c.set(x, y, white[5] if y < 16 else cw[3])
            elif x == 11:
                c.set(x, y, cw[2])
            elif y == 13:
                c.set(x, y, white[6] if x < 9 else white[5])
            elif y == 17:
                # Plump shaded pillow underside
                c.set(x, y, cw[3] if x < 8 else cw[2])
            else:
                # Cozy head-dimple crease in pillow center
                if y == 15 and 6 <= x <= 8:
                    c.set(x, y, cw[4])
                elif y == 14 and x == 7:
                    c.set(x, y, white[5])
                else:
                    c.set(x, y, white[6] if x < 9 else white[5])

    # Soft cast shadow of pillow onto white sheet (y=18, x=4..11)
    c.hline(4, 8, 18, cw[2])
    c.hline(9, 11, 18, cw[1])

    # --- 3. Neatly Folded White Top-Sheet Cuff (y=20..22, x=1..13) ---
    c.hline(2, 12, 20, cw[3])
    c.set(1, 21, cw[3]); c.hline(2, 9, 21, white[6]); c.hline(10, 12, 21, white[5]); c.set(13, 21, cw[1])
    c.set(1, 22, cw[2]); c.hline(2, 7, 22, white[5]); c.hline(8, 11, 22, cw[4]); c.set(12, 22, cw[3]); c.set(13, 22, cw[0])

    # --- 4. Sky-Blue Infirmary Blanket (y=23..38, x=1..13) ---
    for y in range(23, 39):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, blue[2] if y < 34 else blue[1])
                continue
            if x == 13:
                c.set(x, y, blue[0])
                continue
            if y == 23:
                # Crisp shadow directly under folded white sheet cuff
                c.set(x, y, blue[3] if x < 7 else blue[2])
            elif y == 35:
                # Woven hospital/infirmary pale stripe near foot of blanket
                c.set(x, y, glass[6] if x < 8 else (blue[5] if x < 12 else blue[4]))
            elif y == 37:
                # Front curved edge of mattress blanket
                c.set(x, y, blue[5] if x < 7 else (blue[4] if x < 11 else blue[3]))
            elif y == 38:
                # Front vertical tucked blanket thickness
                c.set(x, y, blue[3] if x < 7 else blue[2])
            elif x == 2:
                # Sunlit left blanket roll
                c.set(x, y, glass[6] if y < 32 else blue[5])
            elif x == 12:
                # Shaded right drape of mattress
                c.set(x, y, blue[3] if y < 31 else blue[2])
            else:
                # Cushioned top blanket plane (top-left lit with soft fabric drape)
                c.set(x, y, blue[5] if (x + (y - 24) // 3) < 11 else blue[4])

    # Soft diagonal cotton blanket drape creases (sunlit ridge + soft valley)
    for bx, by, bcol in [
        # Upper gentle fold
        (4, 26, glass[6]), (5, 27, glass[6]), (6, 28, glass[6]),
        (6, 27, blue[4]), (7, 28, blue[3]), (8, 29, blue[3]), (9, 30, blue[3]),
        # Lower gentle fold
        (3, 31, glass[6]), (4, 32, glass[6]), (5, 33, glass[6]),
        (6, 32, blue[4]), (7, 33, blue[3]), (8, 34, blue[3]),
    ]:
        c.set(bx, by, bcol)

    # --- 5. South White Steel Footboard Rail, Chart Clipboard & Casters (y=39..45) ---
    # White steel pipe footboard rail (y=39..41, x=1..13)
    c.set(1, 39, cw[2]); c.hline(2, 8, 39, white[6]); c.hline(9, 11, 39, white[5])
    c.set(12, 39, cw[3]); c.set(13, 39, cw[0])

    c.set(1, 40, steel[2]); c.hline(2, 11, 40, cw[3]); c.set(12, 40, cw[1]); c.set(13, 40, steel[0])
    c.hline(1, 12, 41, steel[1]); c.set(13, 41, steel[0])

    # Tiny wooden medical chart clipboard hung on center of footboard (x=6..8, y=39..41)
    c.set(6, 39, wood[3]); c.set(7, 39, steel[5]); c.set(8, 39, wood[2])
    c.set(6, 40, cedar[5]); c.set(7, 40, white[6]); c.set(8, 40, cedar[4])
    c.set(6, 41, wood[2]); c.set(7, 41, cw[4]); c.set(8, 41, wood[1])

    # Corner steel legs & locking hospital caster wheels (x=1..3 and x=11..13, y=42..45)
    # Left leg & caster
    c.set(1, 42, steel[2]); c.set(2, 42, cw[4]); c.set(3, 42, steel[1])
    c.set(2, 43, steel[4]); c.set(3, 43, steel[2])
    c.set(2, 44, kuro[2]); c.set(3, 44, kuro[1])
    c.set(2, 45, kuro[1]); c.set(3, 45, kuro[0])
    # Right leg & caster
    c.set(11, 42, steel[2]); c.set(12, 42, cw[3]); c.set(13, 42, steel[0])
    c.set(11, 43, steel[3]); c.set(12, 43, steel[1])
    c.set(11, 44, kuro[2]); c.set(12, 44, kuro[0])
    c.set(11, 45, kuro[1]); c.set(12, 45, kuro[0])

    return c.save("jp-ogv2-in-sc-nurse-bed.png")


# =============================================================================
# 5. jp-ogv2-in-sc-book-island.png (32x32, 2x2) - Double-Sided Low Book Island
# =============================================================================
def gen_sc_book_island() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, fw, cha = R["wood"], R["cedar"], R["darkwood"], R["floorwood"], R["cha"]
    white, cream, cw = R["white"], R["cream"], R["coolwhite"]
    red, maple, brk, org, yel = R["red"], R["maple"], R["brick"], R["orange"], R["yellow"]
    navy, blue, teal, fol, grn, moss, straw, pnk, steel = (
        R["navy"], R["blue"], R["teal"], R["foliage"], R["green"],
        R["moss"], R["straw"], R["pink"], R["steel"],
    )

    # --- Ground Contact Shadow (bottom & right of free-standing library island) ---
    for y in range(29, 31):
        for x in range(3, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 29))
    for y in range(8, 30):
        c.shadow(30, y, inner=(y >= 18))

    # --- 3/4 Top Polished Wooden Countertop (x=2..29, y=5..13 - 36% top face) ---
    # Rear beveled wood edge (y=5, x=3..28)
    c.hline(3, 17, 5, wood[1])
    c.hline(18, 28, 5, wood[0])

    for y in range(6, 14):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, wood[2] if y < 11 else wood[1])
            elif x == 29:
                c.set(x, y, wood[0])
            elif x == 3:
                c.set(x, y, cedar[6])
            elif x == 28:
                c.set(x, y, cedar[4] if y == 13 else wood[4])
            elif y == 13:
                # Crisp sunlit front overhang lip of wooden top slab
                c.set(x, y, cedar[6] if x < 19 else cedar[5])
            elif y == 9:
                # Central longitudinal joinery seam of double-sided (양면) island top
                c.set(x, y, wood[4] if x in (15, 16) else cedar[3])
            else:
                # Warm oak/cedar plank grain with top-left illumination
                lit = (x + y) < 23
                shd = (x + y) > 33
                grain = ((x + y * 5) % 7 == 0)
                if lit:
                    col = cedar[6] if not grain else cedar[5]
                elif shd:
                    col = cedar[4] if not grain else fw[4]
                else:
                    col = cedar[5] if not grain else cedar[4]
                c.set(x, y, col)

    # Subtle staggered plank joints & center tenon marks on top wood slab
    c.set(11, 7, cedar[4]); c.set(12, 7, cedar[4])
    c.set(22, 11, fw[3]); c.set(23, 11, fw[3])
    c.set(15, 6, cedar[4]); c.set(16, 6, cedar[4])
    c.set(15, 12, cedar[6]); c.set(16, 12, cedar[5])

    # --- Two-Bay, Two-Tier Wooden Bookcase Body (x=2..29, y=14..29) ---
    # Deep recessed interior back-wall fill
    c.rect(2, 14, 29, 29, dw[0])

    # Outer side panels (x=2..3 and x=28..29) & Center 2-Bay Partition (x=15..16)
    for y in range(14, 29):
        # Left side panel
        c.set(2, y, wood[1])
        c.set(3, y, wood[2] if y == 14 else (cedar[4] if y < 27 else wood[3]))
        # Center bay divider ("2칸")
        c.set(15, y, wood[2] if y == 14 else cedar[4])
        c.set(16, y, wood[1] if y == 14 else wood[3])
        # Right side panel
        c.set(28, y, wood[1] if y == 14 else wood[3])
        c.set(29, y, wood[0])

    # Middle Horizontal Shelf Plank (y=20..21)
    c.hline(3, 18, 20, cedar[5])
    c.hline(19, 27, 20, cedar[4])
    c.set(28, 20, wood[3])
    # Under-shelf overhang shadow at y=21 inside both bays
    c.hline(4, 14, 21, dw[0])
    c.hline(17, 27, 21, dw[0])

    # Bottom Shelf Lip & Recessed Toe-Kick Plinth (y=27..29)
    c.set(2, 27, wood[1])
    c.hline(3, 16, 27, cedar[5])
    c.hline(17, 27, 27, cedar[4])
    c.set(28, 27, wood[2]); c.set(29, 27, wood[0])

    # Recessed kickboard (y=28..29)
    c.hline(4, 27, 28, dw[2])
    c.set(2, 28, wood[1]); c.set(3, 28, wood[3])
    c.set(15, 28, wood[2]); c.set(16, 28, dw[1])
    c.set(28, 28, wood[2]); c.set(29, 28, wood[0])
    c.hline(2, 29, 29, dw[0])

    # Helper to paint a vertical book spine with optional top band & NDC call-number label
    def book(
        x: int,
        w: int,
        y_top: int,
        y_bot: int,
        col_hi: tuple[int, int, int, int],
        col_sh: tuple[int, int, int, int],
        band_col: tuple[int, int, int, int] | None = None,
        label_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        for bx in range(x, x + w):
            base = col_hi if (w == 1 or bx == x) else col_sh
            for by in range(y_top, y_bot + 1):
                if by == y_top:
                    # Slight top page/crown highlight
                    c.set(bx, by, col_hi)
                else:
                    c.set(bx, by, base)
        if band_col is not None and y_top + 1 < y_bot:
            for bx in range(x, x + w):
                c.set(bx, y_top + 1, band_col)
        if label_col is not None:
            c.set(x, y_bot - 1, label_col)

    # --- Upper-Left Shelf Books (x=4..14, y=15..19) ---
    c.hline(4, 14, 15, dw[1])  # subtle upper-back shelf cavity depth
    book(4, 2, 15, 19, red[4], red[2], band_col=yel[4], label_col=white[5])
    book(6, 1, 16, 19, navy[4], navy[2], label_col=white[5])
    book(7, 2, 15, 19, fol[4], fol[2], band_col=cream[5])
    book(9, 1, 16, 19, org[4], org[3], label_col=white[6])
    book(10, 2, 15, 19, blue[4], blue[2], band_col=white[5], label_col=yel[4])
    book(12, 1, 16, 19, cream[5], cream[3], band_col=red[3])
    book(13, 2, 15, 19, maple[4], maple[2], label_col=white[5])

    # --- Upper-Right Shelf Books (x=17..27, y=15..19) ---
    c.hline(17, 27, 15, dw[1])
    c.rect(24, 15, 27, 19, dw[0])  # deep recessed cavity on right end
    c.hline(24, 27, 16, dw[1])
    book(17, 2, 15, 19, teal[4], teal[2], band_col=white[5], label_col=yel[4])
    book(19, 1, 15, 19, cream[6], cream[4], band_col=cha[3])
    book(20, 2, 16, 19, navy[4], navy[2], band_col=yel[4])
    book(22, 1, 15, 19, red[4], red[2], label_col=white[5])
    book(23, 1, 16, 19, moss[4], moss[2])
    # Slightly leaning leather book (x=24..25) supported by grey steel L-bookend (x=26)
    c.set(24, 16, cha[6]); c.set(24, 17, cha[5]); c.set(25, 18, cha[5]); c.set(25, 19, cha[4])
    c.set(24, 18, cha[3]); c.set(24, 19, dw[1])
    c.set(26, 17, steel[4]); c.set(26, 18, steel[4]); c.set(26, 19, steel[3]); c.set(27, 19, steel[2])

    # --- Lower-Left Shelf Books (x=4..14, y=22..26) ---
    c.hline(4, 14, 22, dw[1])
    book(4, 2, 22, 26, navy[4], navy[2], band_col=yel[4], label_col=white[5])
    book(6, 1, 23, 26, yel[4], yel[3], label_col=white[6])
    book(7, 2, 22, 26, brk[5], brk[3], band_col=cream[5])
    book(9, 1, 22, 26, cw[5], cw[3], band_col=blue[3])
    book(10, 2, 23, 26, grn[4], grn[2], label_col=white[5])
    book(12, 1, 22, 26, straw[4], straw[2], label_col=white[5])
    book(13, 2, 22, 26, blue[4], blue[2], band_col=white[6], label_col=yel[4])

    # --- Lower-Right Shelf Books + Flat Oversized Stack (x=17..27, y=22..26) ---
    c.rect(17, 22, 27, 26, dw[0])
    c.hline(17, 27, 22, dw[1])
    book(17, 1, 23, 26, pnk[4], pnk[2], label_col=white[6])
    book(18, 2, 22, 26, cha[5], cha[3], band_col=yel[4], label_col=white[5])
    book(20, 1, 22, 26, cream[6], cream[4], band_col=teal[3])
    book(21, 2, 23, 26, red[4], red[2], label_col=white[5])
    book(23, 1, 22, 26, teal[4], teal[2], label_col=white[5])
    # Two horizontally stacked artbooks on right end (x=24..27, y=24..26)
    c.set(24, 24, blue[4]); c.set(25, 24, white[6]); c.set(26, 24, white[5]); c.set(27, 24, blue[3])
    c.hline(24, 27, 25, red[3])
    c.set(24, 26, red[2]); c.set(25, 26, cream[5]); c.set(26, 26, cream[4]); c.set(27, 26, red[2])

    return c.save("jp-ogv2-in-sc-book-island.png")


# =============================================================================
# 6. jp-ogv2-in-sc-whiteboard.png (32x32, 2x2) - Staff Room Schedule Whiteboard
# =============================================================================
def gen_sc_whiteboard() -> Path:
    c = Canvas(32, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    red, blue, yel, grn, org, pnk = (
        R["red"], R["blue"], R["yellow"], R["green"], R["orange"], R["pink"],
    )

    # --- Subtle Wall Depth Shadow (flush wall-mounted fixture) ---
    for y in range(5, 26):
        c.shadow(30, y, inner=False)
    for x in (3, 4, 28, 29):
        c.shadow(x, 25, inner=False)
    for x in range(5, 29):
        c.shadow(x, 27, inner=(6 <= x <= 26))

    # --- Top Silver Wall-Mounting Hanger Loops (y=3) ---
    c.set(8, 3, steel[5]); c.set(9, 3, steel[2])
    c.set(22, 3, steel[4]); c.set(23, 3, steel[1])

    # --- Extruded Brushed Aluminum Frame (x=2..29, y=4..24) ---
    # Top 3/4 aluminum bevel & front rail (y=4..5)
    c.hline(4, 17, 4, steel[6])
    c.hline(18, 27, 4, steel[5])
    c.hline(6, 10, 4, white[6])  # brushed metallic specular glint
    c.hline(4, 18, 5, steel[4])
    c.hline(19, 27, 5, steel[3])

    # Left & right vertical aluminum rails (y=6..22)
    for y in range(6, 23):
        c.set(2, y, steel[3] if y < 16 else steel[2])
        c.set(3, y, steel[5] if y < 15 else steel[4])
        c.set(28, y, steel[3] if y < 14 else steel[2])
        c.set(29, y, steel[0])

    # Bottom frame rail (y=24)
    c.hline(4, 27, 24, steel[2])

    # 4 Molded Dark-Grey ABS Corner Safety Caps (Japanese school whiteboard hallmark)
    c.set(2, 4, steel[2]); c.set(3, 4, steel[3]); c.set(2, 5, steel[3]); c.set(3, 5, steel[1])
    c.set(28, 4, steel[2]); c.set(29, 4, steel[0]); c.set(28, 5, steel[1]); c.set(29, 5, steel[0])
    c.set(2, 23, steel[2]); c.set(3, 23, steel[1]); c.set(2, 24, steel[1]); c.set(3, 24, steel[0])
    c.set(28, 23, steel[1]); c.set(29, 23, steel[0]); c.set(28, 24, steel[0]); c.set(29, 24, steel[0])

    # --- Glossy White Enamel Board Surface (x=4..27, y=6..23) ---
    for y in range(6, 24):
        for x in range(4, 28):
            s = x + y
            if s < 21 or s in (24, 25):
                c.set(x, y, white[6])
            elif s > 40:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[5])

    # --- Monthly Calendar Marker Grid (x=4..27, y=6..23) - ONLY lines & dots, ZERO text/digits! ---
    # Top Calendar Day-Header Strip (y=6..7): Sunday=Red (x=4..7), Mon-Fri=Black (x=9..23), Sat=Blue (x=25..27)
    c.hline(4, 7, 6, red[2]); c.hline(4, 7, 7, red[3])
    c.hline(9, 23, 6, kuro[2]); c.hline(9, 23, 7, kuro[3])
    c.hline(25, 27, 6, blue[2]); c.hline(25, 27, 7, blue[3])

    # Vertical Calendar Grid Lines at x = 8 (red Sunday divider), 12, 16, 20, 24 (black marker)
    for y in range(6, 24):
        c.set(8, y, red[3] if y <= 8 else pnk[3])
        for vx in (12, 16, 20, 24):
            c.set(vx, y, kuro[4] if y > 8 else kuro[2])

    # Horizontal Calendar Week Lines at y = 8, 12, 16, 20
    c.hline(4, 7, 8, red[2])
    c.hline(8, 27, 8, kuro[2])
    for hy in (12, 16, 20):
        c.hline(4, 8, hy, red[4])
        c.set(8, hy, red[3])
        c.hline(9, 27, hy, kuro[5])
        for vx in (12, 16, 20, 24):
            c.set(vx, hy, kuro[3])  # crisp marker line intersections

    # --- Event Lines & Dots Inside 3x3 Calendar Cells (NO letters or numbers!) ---
    # Row 1 (y=9..11): Red 2-day event bar across cols 2-3 + black dot
    c.hline(9, 14, 10, red[3])
    c.set(9, 10, red[2])
    c.set(17, 9, kuro[1])
    c.set(25, 9, blue[3])

    # Row 2 (y=13..15): Red Sunday dot + Black 2-day schedule bar + Red event highlight box
    c.set(5, 13, red[3])
    c.hline(13, 18, 14, kuro[1])
    # Red marker box around important school event cell (x=21..23, y=13..15)
    c.hline(21, 23, 13, red[3])
    c.hline(21, 23, 15, red[3])
    c.set(21, 14, red[3]); c.set(22, 14, white[6]); c.set(23, 14, red[3])

    # Row 3 (y=17..19): Black short line + red dot + blue dot
    c.set(9, 18, kuro[2]); c.set(10, 18, kuro[2])
    c.set(18, 17, red[3])
    c.set(25, 17, blue[3])

    # Row 4 (y=21..23): Red Sunday dot + Black multi-day event bar
    c.set(5, 21, red[3])
    c.hline(17, 22, 22, kuro[2])

    # --- Glossy Colored Round Magnets (색 자석) with Specular Glint + Tiny Shadow ---
    def magnet(mx: int, my: int, hi: tuple[int, int, int, int], body: tuple[int, int, int, int]) -> None:
        c.set(mx, my, hi)
        c.set(mx + 1, my, body)
        c.set(mx, my + 1, body)
        c.set(mx + 1, my + 1, cw[2])  # crisp tiny magnet cast shadow on board

    magnet(5, 9, red[5], red[3])       # Red magnet (top-left)
    magnet(18, 9, yel[5], yel[3])      # Yellow magnet (top-right)
    magnet(9, 13, blue[5], blue[3])    # Blue magnet (mid-left)
    magnet(13, 18, grn[5], grn[3])     # Green magnet (lower-mid)
    magnet(25, 21, org[5], red[3])     # Orange-red magnet (bottom-right)

    # --- Protruding Aluminum Marker Tray, Felt Eraser & Markers (x=4..27, y=23..26) ---
    # Protruding silver tray ledge (y=25..26)
    c.set(4, 25, steel[2])
    c.hline(5, 17, 25, steel[6])
    c.hline(18, 26, 25, steel[5])
    c.set(27, 25, steel[1])

    c.set(4, 26, steel[0])
    c.hline(5, 18, 26, steel[2])
    c.hline(19, 26, 26, steel[1])
    c.set(27, 26, steel[0])

    # Japanese blue whiteboard eraser sitting on left of tray (x=6..9, y=23..24)
    c.set(6, 23, blue[4]); c.set(7, 23, blue[5]); c.set(8, 23, blue[4]); c.set(9, 23, blue[3])
    c.set(6, 24, kuro[2]); c.set(7, 24, kuro[1]); c.set(8, 24, kuro[1]); c.set(9, 24, kuro[0])

    # Black & Red dry-erase markers resting horizontally on tray (y=24)
    c.set(12, 24, kuro[1]); c.set(13, 24, white[6]); c.set(14, 24, cw[4]); c.set(15, 24, cw[3])
    c.set(17, 24, red[3]); c.set(18, 24, white[6]); c.set(19, 24, cw[4]); c.set(20, 24, cw[3])

    return c.save("jp-ogv2-in-sc-whiteboard.png")


def main() -> None:
    paths = [
        gen_sc_scale(),
        gen_sc_sink(),
        gen_sc_urinal(),
        gen_sc_nurse_bed(),
        gen_sc_book_island(),
        gen_sc_whiteboard(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
