#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 33 (b33_sh).

Generates 6 Gold-standard 3/4 top-down RPG Japanese neighborhood shop interior objects:
  1. jp-ogv2-in-sh-tray-stand.png     (16x16, 1x1) - Bakery tray & tong stand
  2. jp-ogv2-in-sh-barber-chair-n.png (16x32, 1x2) - Vintage red-leather barber chair (North-facing)
  3. jp-ogv2-in-sh-barber-chair-s.png (16x32, 1x2) - Vintage red-leather barber chair (South-facing)
  4. jp-ogv2-in-sh-dough-bench.png    (32x16, 2x1) - Bakery butcher-block dough workbench
  5. jp-ogv2-in-sh-fish-ice.png       (32x16, 2x1) - Fishmonger 2-bay iced stainless fish display
  6. jp-ogv2-in-sh-shampoo.png        (16x32, 1x2) - Barbershop porcelain shampoo basin & mirror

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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-sh-tray-stand.png (16x16, 1x1) - Bakery Tray & Tong Stand
# =============================================================================
def gen_tray_stand() -> Path:
    c = Canvas(16, 16)
    cream, white, cw = R["cream"], R["white"], R["coolwhite"]
    steel = R["steel"]
    wood, cedar, cha, dw = R["wood"], R["cedar"], R["cha"], R["darkwood"]

    # --- Ground contact shadow (bottom & right) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 15, inner=False)
    for y in range(6, 14):
        c.shadow(14, y, inner=(y >= 9))

    # --- Stand Top Deck (3/4 counter surface: x=1..13, y=4..8) ---
    c.hline(2, 12, 4, cream[2])
    c.vline(1, 5, 8, cream[2])
    c.vline(13, 5, 8, steel[1])
    for y in range(5, 8):
        for x in range(2, 13):
            c.set(x, y, cream[5] if x < 9 else cream[4])
    # Sunlit front bevel lip at y=8
    for x in range(2, 13):
        c.set(x, 8, cream[6] if x < 9 else cream[5])
    c.set(1, 8, cream[3])
    c.set(13, 8, cream[2])

    # --- Stand Front Cabinet & Recessed Liner Shelf (x=1..13, y=9..13) ---
    c.hline(1, 13, 9, steel[2])
    c.set(1, 9, steel[2])
    c.set(13, 9, steel[0])

    for y in range(10, 13):
        c.set(1, y, steel[2])
        c.set(2, y, cw[4] if y == 10 else cw[3])
        c.set(12, y, steel[3])
        c.set(13, y, steel[0])

    # Recessed front cubby (x=3..11, y=10..12) with wax bread-paper stack & kraft bag box
    c.hline(3, 11, 10, steel[1])
    c.set(3, 11, white[4])
    c.set(4, 11, white[6])
    c.set(5, 11, white[6])
    c.set(6, 11, white[5])
    c.set(7, 11, cream[4])
    c.set(8, 11, steel[1])
    c.set(9, 11, cedar[5])
    c.set(10, 11, cedar[4])
    c.set(11, 11, wood[2])
    for x in range(3, 12):
        c.set(x, 12, cw[4] if x < 8 else steel[4])

    c.hline(1, 13, 13, steel[1])
    c.set(2, 13, steel[2])
    c.set(12, 13, steel[0])
    c.set(13, 13, steel[0])

    # --- Stacked Brown Wooden Bakery Trays (x=2..8, y=1..7) ---
    c.vline(9, 5, 7, cream[2])
    c.hline(3, 8, 8, cream[4])

    # Top tray (x=2..8, y=1..4) - raised wooden rim around recessed mahogany/walnut bed
    c.hline(3, 7, 1, wood[2])
    c.set(3, 1, cedar[4]); c.set(4, 1, cedar[4])

    # y=2: recessed walnut bed upper row
    c.set(2, 2, cedar[5])
    c.set(3, 2, wood[2])
    c.set(4, 2, cha[3])
    c.set(5, 2, cha[4])
    c.set(6, 2, cha[3])
    c.set(7, 2, wood[2])
    c.set(8, 2, wood[1])

    # y=3: recessed walnut bed lower row
    c.set(2, 3, cedar[6])
    c.set(3, 3, cha[4])
    c.set(4, 3, cha[5])
    c.set(5, 3, cha[4])
    c.set(6, 3, cha[3])
    c.set(7, 3, wood[3])
    c.set(8, 3, wood[1])

    # y=4: sunlit front wooden rim of top tray (#1)
    c.set(2, 4, wood[3])
    c.hline(3, 5, 4, cedar[6])
    c.hline(6, 7, 4, cedar[5])
    c.set(8, 4, wood[1])

    # y=5: nested tray #2 front edge
    c.set(2, 5, wood[1])
    c.set(3, 5, cha[5])
    c.set(4, 5, cha[4])
    c.set(5, 5, wood[3])
    c.set(6, 5, cha[4])
    c.set(7, 5, wood[2])
    c.set(8, 5, dw[1])

    # y=6: nested tray #3 front edge
    c.set(2, 6, wood[2])
    c.set(3, 6, cedar[5])
    c.set(4, 6, cedar[5])
    c.set(5, 6, cha[5])
    c.set(6, 6, cha[4])
    c.set(7, 6, wood[3])
    c.set(8, 6, wood[1])

    # y=7: nested tray #4 dark base
    c.set(2, 7, dw[1])
    c.hline(3, 7, 7, wood[2])
    c.set(4, 7, wood[3])
    c.set(8, 7, dw[0])

    # --- Stainless Tong Stand & Crisp Open-Jaw Silver Bread Tongs (x=9..13, y=1..7) ---
    # Cylindrical stainless cup (x=10..12, y=5..7)
    c.set(10, 5, white[6])
    c.set(11, 5, steel[1])   # dark cup hollow opening
    c.set(12, 5, steel[4])
    c.set(10, 6, cw[5])
    c.set(11, 6, steel[5])
    c.set(12, 6, steel[2])
    c.set(10, 7, steel[4])
    c.set(11, 7, steel[3])
    c.set(12, 7, steel[1])

    # Crisp V-shaped stainless bread tongs rising from cup (spring hinge at top-right (12,1), open claws left!)
    c.set(12, 1, white[6])   # spring hinge apex
    c.set(11, 1, cw[5])
    c.set(10, 2, white[6])   # upper tong arm
    c.set(9, 3, white[6])    # upper scalloped claw tip!
    c.set(12, 2, steel[5])   # lower tong arm
    c.set(12, 3, cw[5])
    c.set(11, 4, white[6])   # lower arm entering cup
    c.set(10, 4, steel[4])

    return c.save("jp-ogv2-in-sh-tray-stand.png")


# =============================================================================
# 2. jp-ogv2-in-sh-barber-chair-n.png (16x32, 1x2) - Barber Chair (North-Facing)
# =============================================================================
def gen_barber_chair_n() -> Path:
    c = Canvas(16, 32)
    red, maple, pink = R["red"], R["maple"], R["pink"]
    steel, white, cw, kuro = R["steel"], R["white"], R["coolwhite"], R["kuro"]

    # --- Ground Contact Shadow (bottom & right of round hydraulic base) ---
    for x in range(4, 14):
        c.shadow(x, 28, inner=(x <= 12))
        c.shadow(x, 29, inner=(5 <= x <= 11))
    for x in range(5, 12):
        c.shadow(x, 30, inner=False)
    c.shadow(13, 27, inner=False)

    # --- Heavy Round Chrome Hydraulic Base Plate (x=3..12, y=25..28) ---
    base_rows = [
        (25, 5, [steel[3], white[6], cw[5], steel[5], steel[4], steel[2]]),
        (26, 3, [steel[1], cw[5], white[6], cw[5], steel[5], steel[5], steel[4], steel[3], steel[2], steel[1]]),
        (27, 3, [steel[0], steel[3], steel[5], cw[4], steel[4], steel[3], steel[3], steel[2], steel[1], steel[0]]),
        (28, 4, [kuro[1], kuro[2], kuro[2], kuro[1], kuro[1], kuro[1], kuro[0], kuro[0]]),
    ]
    for by, bx0, cols in base_rows:
        for dx, col in enumerate(cols):
            c.set(bx0 + dx, by, col)

    # --- Telescoping Central Chrome Column & Hydraulic Step-Pump Pedal (y=20..25) ---
    for y in range(20, 26):
        if y == 20:
            c.set(6, y, steel[1])
            c.set(7, y, steel[4])
            c.set(8, y, steel[2])
            c.set(9, y, kuro[0])
        elif y == 25:
            c.set(5, y, steel[3])
            c.set(6, y, white[6])
            c.set(7, y, cw[5])
            c.set(8, y, steel[4])
            c.set(9, y, steel[3])
            c.set(10, y, steel[1])
        else:
            c.set(6, y, steel[2])
            c.set(7, y, white[6])
            c.set(8, y, steel[4])
            c.set(9, y, steel[1])

    # Barber's hydraulic foot-pump lever protruding right (x=10..13, y=22..23)
    c.set(10, 23, steel[4])
    c.set(11, 22, cw[5])
    c.set(11, 23, steel[2])
    c.set(12, 22, white[6])
    c.set(13, 22, steel[4])
    c.set(12, 23, kuro[2])
    c.set(13, 23, kuro[0])

    # --- Side Armrests Seen from Rear 3/4 (x=1..2 left, x=13..14 right, y=14..19) ---
    c.set(1, 14, maple[2]); c.set(2, 14, red[4])
    c.set(1, 15, red[2]);   c.set(2, 15, red[3])
    c.set(1, 16, steel[2]); c.set(2, 16, white[6])
    c.set(1, 17, steel[2]); c.set(2, 17, steel[5])
    c.set(1, 18, steel[1]); c.set(2, 18, steel[4])
    c.set(2, 19, steel[2])

    c.set(13, 14, red[3]);   c.set(14, 14, maple[1])
    c.set(13, 15, red[2]);   c.set(14, 15, maple[0])
    c.set(13, 16, steel[5]); c.set(14, 16, steel[1])
    c.set(13, 17, steel[4]); c.set(14, 17, steel[1])
    c.set(13, 18, steel[3]); c.set(14, 18, steel[0])
    c.set(13, 19, steel[1])

    # --- Deep Crimson Leather Backrest Rear Shell (x=3..12, y=8..20) ---
    shoulder_8 = [maple[2], red[4], red[5], red[4], red[3], red[3], red[2], maple[1]]
    for dx, col in enumerate(shoulder_8):
        c.set(4 + dx, 8, col)

    shoulder_9 = [maple[2], red[4], pink[4], red[4], red[3], red[3], red[2], maple[3], maple[2], maple[0]]
    for dx, col in enumerate(shoulder_9):
        c.set(3 + dx, 9, col)

    # Rich crimson rear upholstery (y=10..18) with stitched welt seams at y=13 & y=16
    for y in range(10, 19):
        c.set(3, y, maple[1] if y >= 14 else maple[2])
        c.set(12, y, maple[0])
        is_seam = y in (13, 16)
        is_ridge = y in (14, 17)
        for x in range(4, 12):
            if is_seam:
                col = maple[1] if x < 8 else maple[0]
            elif is_ridge:
                if x == 4:
                    col = red[3]
                elif x <= 7:
                    col = red[3] if x <= 5 else red[2]
                else:
                    col = maple[3] if x <= 9 else maple[2]
            else:
                if x == 4:
                    col = red[3] if y < 15 else maple[3]
                elif x <= 6:
                    col = red[2]
                elif x <= 9:
                    col = maple[3] if y < 14 else maple[2]
                else:
                    col = maple[2] if x == 10 else maple[1]
            c.set(x, y, col)

    # Chrome rear barber push-handle / towel bar across upper back (x=5..10, y=11)
    towel_bar = [steel[3], white[6], cw[5], steel[5], steel[4], steel[2]]
    for dx, col in enumerate(towel_bar):
        c.set(5 + dx, 11, col)
    c.hline(6, 10, 12, maple[0])

    # Lower chrome rear skirt & dark chassis pan (y=19..20)
    skirt_19 = [steel[2], cw[5], white[6], steel[5], steel[5], steel[4], steel[4], steel[3], steel[2], steel[0]]
    for dx, col in enumerate(skirt_19):
        c.set(3 + dx, 19, col)
    chassis_20 = [kuro[2], steel[2], steel[3], steel[3], steel[2], steel[2], kuro[1], kuro[0]]
    for dx, col in enumerate(chassis_20):
        c.set(4 + dx, 20, col)

    # --- Rear of Headrest & Chrome Mounting Stem (x=5..10, y=3..7) ---
    c.set(6, 3, maple[2]); c.set(7, 3, red[4]); c.set(8, 3, red[3]); c.set(9, 3, maple[1])
    hr_4 = [maple[2], red[4], pink[4], red[3], red[2], maple[0]]
    hr_5 = [maple[1], red[3], red[2], red[2], maple[2], maple[0]]
    hr_6 = [maple[1], maple[2], white[6], steel[4], maple[1], maple[0]]
    for dx in range(6):
        c.set(5 + dx, 4, hr_4[dx])
        c.set(5 + dx, 5, hr_5[dx])
        c.set(5 + dx, 6, hr_6[dx])
    c.set(6, 7, maple[1])
    c.set(7, 7, cw[5])
    c.set(8, 7, steel[3])
    c.set(9, 7, maple[0])

    return c.save("jp-ogv2-in-sh-barber-chair-n.png")


# =============================================================================
# 3. jp-ogv2-in-sh-barber-chair-s.png (16x32, 1x2) - Barber Chair (South-Facing)
# =============================================================================
def gen_barber_chair_s() -> Path:
    c = Canvas(16, 32)
    red, maple, pink = R["red"], R["maple"], R["pink"]
    steel, white, cw, kuro = R["steel"], R["white"], R["coolwhite"], R["kuro"]

    # --- Ground Contact Shadow (bottom & right) ---
    for x in range(4, 14):
        c.shadow(x, 29, inner=(x <= 12))
    for x in range(5, 13):
        c.shadow(x, 30, inner=False)
    c.shadow(12, 27, inner=False)
    c.shadow(12, 28, inner=True)
    c.shadow(13, 28, inner=False)

    # --- Round Chrome Pedestal Base Under Footrest (x=4..11, y=26..28) ---
    c.set(5, 26, steel[3]); c.set(6, 26, steel[4])
    c.set(7, 26, white[6]); c.set(8, 26, steel[3])
    c.set(9, 26, steel[3]); c.set(10, 26, steel[1])

    base_27 = [steel[2], white[6], cw[5], steel[5], steel[4], steel[3], steel[2], steel[0]]
    base_28 = [kuro[1], kuro[2], kuro[2], kuro[1], kuro[1], kuro[1], kuro[0], kuro[0]]
    for dx in range(8):
        c.set(4 + dx, 27, base_27[dx])
        c.set(4 + dx, 28, base_28[dx])

    # --- Upholstered Crimson Calf Pad & Slotted Chrome Barber Footrest (y=20..25) ---
    for y in range(20, 24):
        c.set(4, y, white[6] if y >= 22 else cw[5])
        c.set(11, y, steel[3] if y < 22 else steel[2])

    c.hline(5, 10, 20, maple[0])
    calf_21 = [red[3], red[4], red[3], red[3], red[2], maple[2]]
    calf_22 = [maple[2], red[2], red[2], maple[3], maple[2], maple[1]]
    for dx in range(6):
        c.set(5 + dx, 21, calf_21[dx])
        c.set(5 + dx, 22, calf_22[dx])

    foot_23 = [white[6], steel[2], cw[5], steel[2], steel[5], steel[2], steel[4], steel[1]]
    for dx, col in enumerate(foot_23):
        c.set(4 + dx, 23, col)

    foot_24 = [steel[2], white[6], cw[5], steel[2], white[6], steel[2], cw[5], steel[4], steel[3], steel[1]]
    for dx, col in enumerate(foot_24):
        c.set(3 + dx, 24, col)

    foot_25 = [steel[1], steel[4], cw[5], white[6], cw[5], steel[4], steel[2], steel[0]]
    for dx, col in enumerate(foot_25):
        c.set(4 + dx, 25, col)

    # --- Plush Crimson Leather Seat Cushion (x=3..12, y=15..19) ---
    seat_rows = [
        (15, [maple[1], maple[2], red[2], red[2], maple[3], maple[3], red[2], maple[2], maple[1], maple[0]]),
        (16, [maple[2], red[3], red[4], red[3], red[2], red[2], red[3], red[2], maple[2], maple[1]]),
        (17, [red[2], red[3], red[4], red[3], red[3], red[3], red[3], red[2], maple[3], maple[1]]),
        (18, [maple[2], red[4], pink[4], red[4], red[3], red[4], red[3], red[2], maple[2], maple[0]]),  # glossy front bolster!
        (19, [maple[1], maple[2], red[2], maple[2], maple[1], maple[1], maple[2], maple[1], maple[0], maple[0]]),
    ]
    for sy, cols in seat_rows:
        for dx, col in enumerate(cols):
            c.set(3 + dx, sy, col)

    # --- Padded Crimson Armrests & Cast-Chrome Front Knuckles (x=1..3, x=12..14, y=13..19) ---
    # Left armrest
    c.set(2, 13, red[3]);   c.set(3, 13, red[2])
    c.set(1, 14, maple[2]); c.set(2, 14, red[4]);   c.set(3, 14, red[3])
    c.set(1, 15, maple[1]); c.set(2, 15, red[3]);   c.set(3, 15, maple[2])
    c.set(1, 16, steel[2]); c.set(2, 16, white[6]); c.set(3, 16, steel[4])
    c.set(1, 17, steel[1]); c.set(2, 17, cw[5]);    c.set(3, 17, steel[3])
    c.set(2, 18, steel[4]); c.set(3, 18, steel[2])
    c.set(3, 19, steel[1])

    # Right armrest
    c.set(12, 13, red[2]);   c.set(13, 13, maple[2])
    c.set(12, 14, red[3]);   c.set(13, 14, red[2]);   c.set(14, 14, maple[1])
    c.set(12, 15, maple[3]); c.set(13, 15, maple[2]); c.set(14, 15, maple[0])
    c.set(12, 16, white[6]); c.set(13, 16, steel[4]); c.set(14, 16, steel[1])
    c.set(12, 17, steel[4]); c.set(13, 17, steel[3]); c.set(14, 17, steel[0])
    c.set(12, 18, steel[3]); c.set(13, 18, steel[2])
    c.set(12, 19, steel[1])

    # --- Channel-Cushioned Deep Crimson Inner Backrest (x=3..12, y=8..14) ---
    top_8 = [maple[2], red[4], pink[4], red[3], red[3], red[3], red[2], maple[1]]
    for dx, col in enumerate(top_8):
        c.set(4 + dx, 8, col)

    # Outer chrome side trim (x=3 and x=12) + vertical side bolsters (x=4, 11) + 2 plush horizontal cushions!
    back_rows = [
        (9,  [cw[5],    red[4], red[4], red[3], red[3], red[3], red[2], maple[3], red[2], steel[2]]),
        (10, [steel[5], red[3], red[3], red[3], red[2], red[2], maple[3], maple[2], maple[2], steel[2]]),
        (11, [steel[5], red[3], maple[1], maple[1], maple[1], maple[1], maple[1], maple[1], maple[1], steel[1]]),  # deep horizontal channel crease!
        (12, [steel[4], red[3], red[4], red[3], red[3], red[3], red[2], maple[3], maple[2], steel[1]]),
        (13, [steel[4], red[2], red[3], red[2], red[2], maple[3], maple[2], maple[2], maple[1], steel[1]]),
        (14, [steel[2], maple[2], maple[2], maple[2], maple[1], maple[1], maple[2], maple[1], maple[1], steel[0]]),
    ]
    for ty, cols in back_rows:
        for dx, col in enumerate(cols):
            c.set(3 + dx, ty, col)

    # --- Padded Front Crimson Headrest & Twin Chrome Support Rods (x=5..10, y=3..7) ---
    c.set(6, 3, maple[2]); c.set(7, 3, red[4]); c.set(8, 3, red[3]); c.set(9, 3, maple[1])
    fhr_4 = [maple[2], red[4], pink[4], red[3], red[2], maple[1]]
    fhr_5 = [maple[2], red[3], red[2], red[2], maple[3], maple[1]]
    fhr_6 = [maple[1], maple[2], maple[2], maple[2], maple[1], maple[0]]
    for dx in range(6):
        c.set(5 + dx, 4, fhr_4[dx])
        c.set(5 + dx, 5, fhr_5[dx])
        c.set(5 + dx, 6, fhr_6[dx])

    c.set(6, 7, white[6])
    c.set(7, 7, kuro[1])
    c.set(8, 7, kuro[1])
    c.set(9, 7, cw[5])

    return c.save("jp-ogv2-in-sh-barber-chair-s.png")


# =============================================================================
# 4. jp-ogv2-in-sh-dough-bench.png (32x16, 2x1) - Bakery Dough Workbench
# =============================================================================
def gen_dough_bench() -> Path:
    c = Canvas(32, 16)
    wood, cedar, cha, dw, fw = R["wood"], R["cedar"], R["cha"], R["darkwood"], R["floorwood"]
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    red, maple, blue = R["red"], R["maple"], R["blue"]

    # --- Ground Contact Shadow (bottom & right) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(4, 15):
        c.shadow(30, y, inner=(y >= 8))
        if y >= 6:
            c.shadow(31, y, inner=False)

    # --- Thick Butcher-Block Wooden Tabletop (x=1..29, y=2..9) ---
    c.hline(2, 28, 2, wood[2])
    for x in range(18, 29):
        c.set(x, 2, wood[1])
    c.vline(1, 3, 9, wood[2])
    c.vline(29, 3, 9, wood[0])

    for y in range(3, 9):
        for x in range(2, 29):
            strip = (y + (x // 7)) % 3
            if x < 10:
                col = cedar[6] if strip == 0 else cedar[5]
            elif x < 21:
                col = cedar[5] if strip != 2 else cedar[4]
            else:
                col = cedar[4] if strip == 0 else (cedar[5] if strip == 1 else wood[5])
            if (x + y * 5) % 13 == 0:
                col = cedar[3] if x > 15 else cedar[4]
            c.set(x, y, col)

    # Sunlit front end-grain bevel of thick wooden slab at y=9
    for x in range(2, 29):
        if x % 3 == 0:
            c.set(x, 9, cream[5] if x < 18 else cedar[5])
        elif x < 16:
            c.set(x, 9, cedar[6])
        else:
            c.set(x, 9, cedar[5] if x < 24 else cedar[4])
    c.set(1, 9, wood[1])
    c.set(29, 9, dw[1])

    # --- Front Timber Apron & Twin Drawers (x=2..29, y=10..14) ---
    c.hline(2, 28, 10, dw[1])
    c.set(29, 10, dw[0])

    for y in range(11, 15):
        c.set(2, y, wood[1])
        c.set(3, y, wood[4] if y < 14 else wood[2])
        c.set(15, y, wood[4] if y < 14 else wood[2])
        c.set(16, y, wood[2] if y < 14 else dw[1])
        c.set(28, y, wood[3] if y < 14 else wood[1])
        c.set(29, y, dw[0])

    # Twin recessed wooden drawers: Left (x=4..14, y=11..14), Right (x=17..27, y=11..14)
    for dx0, dx1, hx in [(4, 14, 8), (17, 27, 21)]:
        c.vline(dx0, 11, 14, dw[1])
        c.vline(dx1, 11, 14, dw[1])
        c.hline(dx0, dx1, 14, dw[1])
        for x in range(dx0 + 1, dx1):
            c.set(x, 11, cedar[4] if dx0 == 4 else wood[5])
            c.set(x, 12, cha[4] if ((x % 2 == 0) and dx0 == 4) else wood[3])
            c.set(x, 13, wood[2])
        c.set(hx, 12, steel[4])
        c.set(hx + 1, 12, white[6] if dx0 == 4 else cw[5])
        c.set(hx + 2, 12, steel[3])
        c.hline(hx, hx + 2, 13, dw[0])

    # --- Top Prop 1: Left Tied Flour Sack (x=3..9, y=0..7) ---
    c.hline(4, 9, 8, wood[4])
    c.vline(10, 4, 7, wood[3])

    c.set(5, 0, cream[3]); c.set(6, 0, cream[6]); c.set(7, 0, cream[5]); c.set(8, 0, cream[2])
    c.set(5, 1, cream[5]); c.set(6, 1, white[6]); c.set(7, 1, cream[5]); c.set(8, 1, cream[3])
    c.set(5, 2, red[2]);   c.set(6, 2, red[4]);   c.set(7, 2, red[3]);   c.set(8, 2, maple[1])

    sack_l = [
        (3, 4, [cream[3], cream[6], white[6], cream[5], cream[4], cream[2]]),
        (4, 3, [cream[3], cream[6], cream[6], cream[5], cream[4], cream[3], cream[1]]),
        (5, 3, [cream[2], cream[5], cream[5], red[3],   red[2],   cream[3], cream[1]]),
        (6, 3, [cream[2], cream[4], cream[5], cream[4], kinari[3], cream[2], cream[1]]),
        (7, 4, [cream[1], cream[3], cream[3], cream[2], cream[2], cream[0]]),
    ]
    for sy, sx0, cols in sack_l:
        for dx, col in enumerate(cols):
            c.set(sx0 + dx, sy, col)

    # --- Top Prop 2: Right Open Rolled-Cuff Flour Sack + Scoop (x=21..28, y=1..7) ---
    c.hline(22, 28, 8, wood[3])
    c.vline(28, 4, 7, wood[2])

    c.set(23, 1, cream[4]); c.set(24, 1, cream[5]); c.set(25, 1, cream[4]); c.set(26, 1, white[6])
    c.set(22, 2, cream[4]); c.set(23, 2, white[6]); c.set(24, 2, white[6]); c.set(25, 2, cw[5]); c.set(26, 2, steel[4]); c.set(27, 2, cream[2])
    c.set(21, 3, cream[3]); c.set(22, 3, straw[5]); c.set(23, 3, white[6]); c.set(24, 3, white[5]); c.set(25, 3, straw[4]); c.set(26, 3, straw[3]); c.set(27, 3, cream[1])
    sack_r = [
        (4, 21, [cream[3], straw[5], cream[5], cream[5], cream[4], straw[3], cream[1]]),
        (5, 21, [cream[2], cream[5], cream[5], blue[3],  blue[2],  cream[3], cream[1]]),
        (6, 21, [cream[2], cream[4], cream[4], kinari[3], cream[3], cream[2], cream[0]]),
        (7, 22, [cream[1], cream[3], cream[2], cream[2], cream[1]]),
    ]
    for sy, sx0, cols in sack_r:
        for dx, col in enumerate(cols):
            c.set(sx0 + dx, sy, col)

    # --- Top Prop 3: Plump Creamy-White Dough Mound (x=12..17, y=2..5) + Clear Shadow Rim ---
    # Scattered flour flecks on wood
    c.set(11, 5, white[6]); c.set(18, 4, white[6]); c.set(19, 5, cream[6])

    dough_rows = [
        (2, 13, [cream[4], white[6], white[6], cream[5]]),
        (3, 12, [cream[4], white[6], white[6], white[5], cream[6], cream[3]]),
        (4, 12, [cream[3], white[5], cream[6], cream[5], cream[4], cream[2]]),
        (5, 13, [cream[2], cream[4], cream[3], cream[2]]),
    ]
    for dy, dx0, cols in dough_rows:
        for dx, col in enumerate(cols):
            c.set(dx0 + dx, dy, col)
    # Crisp 1px board shadow under dough mound at y=6 separating dough from rolling pin!
    c.hline(13, 17, 6, wood[3])

    # --- Top Prop 4: Rich Golden-Wood Rolling Pin in Front (x=11..20, y=7..8) ---
    # Dark walnut handles (x=11..12, x=19..20) + golden-amber turned barrel (x=13..18)
    c.set(11, 7, dw[4]); c.set(12, 7, dw[2])
    c.set(13, 7, fw[5]); c.set(14, 7, cream[6]); c.set(15, 7, fw[5])
    c.set(16, 7, fw[4]); c.set(17, 7, fw[4]);    c.set(18, 7, fw[3])
    c.set(19, 7, dw[4]); c.set(20, 7, dw[2])

    # Shaded lower edge of rolling pin on board at y=8
    c.set(11, 8, wood[2]); c.set(12, 8, cedar[4])
    for x in range(13, 19):
        c.set(x, 8, fw[2] if x < 17 else wood[2])
    c.set(19, 8, cedar[4]); c.set(20, 8, wood[2])

    return c.save("jp-ogv2-in-sh-dough-bench.png")


# =============================================================================
# 5. jp-ogv2-in-sh-fish-ice.png (32x16, 2x1) - Fishmonger Iced Fish Display
# =============================================================================
def gen_fish_ice() -> Path:
    c = Canvas(32, 16)
    steel, white, cw = R["steel"], R["white"], R["coolwhite"]
    glass, tile = R["glass"], R["tile"]
    navy, blue, teal = R["navy"], R["blue"], R["teal"]
    fol, grn = R["foliage"], R["green"]
    ink = R["ink"]

    # --- Ground Contact Shadow (bottom & right) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(3, 15):
        c.shadow(30, y, inner=(y >= 8))
        if y >= 5:
            c.shadow(31, y, inner=False)

    # --- Stainless Steel 2-Bay Tray Rim (x=1..29, y=1..9) ---
    c.hline(1, 29, 1, steel[2])
    c.set(29, 1, steel[1])
    c.vline(1, 2, 9, steel[2])
    c.vline(2, 2, 8, cw[5])       # inner left stainless rim
    c.vline(28, 2, 8, steel[4])   # inner right stainless rim
    c.vline(29, 2, 9, steel[0])   # dark outer right steel outline

    # Center stainless divider splitting into 2 distinct trays (x=15..16, y=2..8)
    for y in range(2, 9):
        c.set(15, y, cw[5] if y <= 4 else steel[5])
        c.set(16, y, steel[3] if y <= 5 else steel[2])

    # --- High-Key Crisp White & Pale-Cyan Crushed Ice Bed (clean figure-ground separation!) ---
    for x0, x1 in [(3, 14), (17, 27)]:
        for y in range(2, 9):
            for x in range(x0, x1 + 1):
                h = (x * 3 + y * 5) % 6
                if h in (0, 1, 2):
                    col = white[6]
                elif h in (3, 4):
                    col = cw[5]
                else:
                    col = glass[6]
                c.set(x, y, col)

    # Fresh green shiso garnish leaf at bottom-left corner of each tray
    c.set(3, 7, fol[5]); c.set(3, 8, grn[4]); c.set(4, 8, fol[4])
    c.set(17, 7, fol[5]); c.set(17, 8, grn[4]); c.set(18, 8, fol[4])

    # --- Helper: High-Contrast Gleaming Silver Fish (9px x 3px, unmistakable silhouette!) ---
    def draw_silver_fish(
        fx: int,
        fy: int,
        back_dark: tuple[int, int, int, int],
        back_mid: tuple[int, int, int, int],
    ) -> None:
        # Cold cyan ice contact shadow directly under fish belly (1px strip)
        for sx in range(fx + 1, fx + 7):
            if fy + 3 <= 8:
                c.set(sx, fy + 3, glass[5])
        # Pointed metallic snout (dx=0)
        c.set(fx, fy + 1, steel[3])
        # Head + dark eye + metallic silver cheek (dx=1)
        c.set(fx + 1, fy, back_dark)
        c.set(fx + 1, fy + 1, ink[0])
        c.set(fx + 1, fy + 2, steel[4])
        # Sleek fusiform body: dark blue-silver dorsal + bright silver flank + cool silver belly (dx=2..5)
        c.set(fx + 2, fy, back_dark); c.set(fx + 2, fy + 1, white[6]); c.set(fx + 2, fy + 2, cw[3])
        c.set(fx + 3, fy, back_mid);  c.set(fx + 3, fy + 1, white[6]); c.set(fx + 3, fy + 2, tile[5])
        c.set(fx + 4, fy, back_dark); c.set(fx + 4, fy + 1, cw[5]);    c.set(fx + 4, fy + 2, steel[4])
        c.set(fx + 5, fy, back_mid);  c.set(fx + 5, fy + 1, tile[5]);  c.set(fx + 5, fy + 2, steel[3])
        # Tapering body & narrow tail peduncle (dx=6..7)
        c.set(fx + 6, fy, back_mid);  c.set(fx + 6, fy + 1, steel[4])
        c.set(fx + 7, fy, white[6])      # clean white ice above tail waist
        c.set(fx + 7, fy + 1, steel[2])  # narrow dark-silver tail waist!
        c.set(fx + 7, fy + 2, white[6])  # clean white ice below tail waist
        # Crisp forked V-tail fin (dx=8)
        c.set(fx + 8, fy, back_dark)     # upper tail fork
        c.set(fx + 8, fy + 1, white[6])  # white ice inside V-notch!
        c.set(fx + 8, fy + 2, steel[2])  # lower tail fork

    # Left Tray: 2 staggered silvery blue-back mackerel (saba)
    draw_silver_fish(3, 2, navy[1], blue[3])
    draw_silver_fish(5, 5, navy[1], blue[3])

    # Right Tray: 2 staggered silvery horse-mackerel / saury
    draw_silver_fish(17, 2, teal[1], tile[3])
    draw_silver_fish(18, 5, navy[1], tile[3])

    # --- Gleaming Uninterrupted Front Stainless Tray Lip (y=9, x=1..29) ---
    for x in range(2, 29):
        if x < 12:
            c.set(x, 9, white[6])
        elif x < 21:
            c.set(x, 9, cw[5])
        else:
            c.set(x, 9, steel[6] if x < 27 else steel[5])
    c.set(1, 9, steel[2])
    c.set(29, 9, steel[1])

    # --- Brushed Stainless Steel Front Panel (x=1..29, y=10..14) ---
    for x in range(2, 29):
        c.set(x, 10, steel[2] if x < 18 else steel[1])
    c.set(1, 10, steel[2])
    c.set(29, 10, steel[0])

    for y in range(11, 14):
        c.set(1, y, steel[2])
        c.set(29, y, steel[0])
        for x in range(2, 29):
            if x == 15:
                col = steel[2]
            elif x == 16:
                col = cw[4] if y < 13 else steel[4]
            else:
                band = x + y
                if band in (16, 17, 30, 31):
                    col = cw[5]
                elif band in (18, 19, 32):
                    col = steel[6]
                elif x < 15:
                    col = steel[5] if y < 13 else steel[4]
                else:
                    col = steel[4] if y < 13 else steel[3]
            c.set(x, y, col)

    c.hline(1, 29, 14, steel[1])
    c.set(29, 14, steel[0])
    for rx in (3, 14, 17, 27):
        c.set(rx, 14, steel[3])

    return c.save("jp-ogv2-in-sh-fish-ice.png")


# =============================================================================
# 6. jp-ogv2-in-sh-shampoo.png (16x32, 1x2) - Barbershop Shampoo Basin & Mirror
# =============================================================================
def gen_shampoo() -> Path:
    c = Canvas(16, 32)
    wood, cedar, cha, dw = R["wood"], R["cedar"], R["cha"], R["darkwood"]
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    glass, tile = R["glass"], R["tile"]
    red, blue = R["red"], R["blue"]

    # --- Ground Contact Shadow (bottom & right of lower cabinet) ---
    for x in range(3, 15):
        c.shadow(x, 29, inner=(x <= 13))
        c.shadow(x, 30, inner=(4 <= x <= 12))
    for y in range(20, 29):
        c.shadow(14, y, inner=(y >= 24))

    # --- 1) Upper Wall-Mounted Small Mirror (x=3..12, y=1..9) ---
    for y in range(2, 10):
        c.shadow(13, y, inner=False)

    c.hline(3, 12, 1, wood[2])
    c.hline(4, 10, 1, cedar[4])
    c.vline(3, 2, 8, cedar[5])
    c.vline(12, 2, 8, wood[1])
    for x in range(3, 13):
        c.set(x, 9, cedar[6] if x < 9 else cedar[4])
    c.set(3, 9, wood[3])
    c.set(12, 9, wood[1])

    for y in range(2, 9):
        for x in range(4, 12):
            if y == 2 or x == 4:
                col = tile[3]
            elif (x + y) in (8, 9):
                col = white[6] if (x + y == 8) else glass[6]
            elif (x + y) == 14:
                col = glass[6]
            elif x + y < 11:
                col = glass[5]
            else:
                col = glass[4] if y < 7 else tile[4]
            c.set(x, y, col)

    # --- 2) Porcelain Shampoo Basin (x=2..13, y=12..19) ---
    # Back splash deck at y=12
    c.hline(3, 12, 12, white[6])
    c.set(2, 12, cw[2])
    c.set(13, 12, cw[1])

    # Deep concave white porcelain bowl (y=13..16, x=2..13)
    for y in range(13, 17):
        c.set(2, y, cw[3] if y < 15 else cw[2])
        c.set(3, y, white[6])
        c.set(12, y, white[5] if y < 15 else cw[4])
        c.set(13, y, cw[1] if y < 15 else cw[0])
        for x in range(4, 12):
            if y == 13:
                col = cw[2] if x < 9 else cw[1]
            elif y == 14:
                col = cw[3] if x < 9 else cw[2]
            elif y == 15:
                col = white[4] if x < 8 else cw[3]
            else:
                # y=16: front rim rises on left/right (x=4..5, 10..11) while center (x=6..9) dips into U-neck cutout!
                if x in (4, 5):
                    col = white[6]
                elif x in (10, 11):
                    col = white[5]
                else:
                    col = cw[2]  # recessed bowl visible through neck cutout!
            c.set(x, y, col)

    # Gleaming chrome center drain inside basin floor
    c.set(7, 15, steel[1])
    c.set(8, 15, steel[4])

    # y=17: Glossy porcelain front shoulder + cushioned black-rubber U-neck-rest cradle at x=6..9
    rim_17 = [
        cw[2], white[6], white[6], white[5],
        kuro[2], kuro[3], kuro[2], kuro[1],
        white[5], white[4], cw[3], cw[0],
    ]
    for dx, col in enumerate(rim_17):
        c.set(2 + dx, 17, col)

    # y=18..19: Glossy 3D front vertical porcelain apron overhanging wooden cabinet
    apron_18 = [cw[2], white[6], white[6], white[5], white[5], white[4], white[4], white[5], white[5], cw[4], cw[3], cw[0]]
    apron_19 = [cw[1], cw[3], cw[4], cw[4], cw[3], cw[3], cw[3], cw[3], cw[3], cw[2], cw[1], cw[0]]
    for dx in range(12):
        c.set(2 + dx, 18, apron_18[dx])
        c.set(2 + dx, 19, apron_19[dx])

    # Blue barbershop shampoo pump bottle on back-left basin corner (x=3..4, y=10..12)
    c.set(4, 10, white[6])
    c.set(3, 11, blue[4]); c.set(4, 11, blue[3])
    c.set(3, 12, white[6]); c.set(4, 12, blue[2])

    # Chrome hot/cold mixer faucet rising at center (x=5..8, y=10..13)
    c.set(5, 12, red[4])      # hot tap dot
    c.set(6, 12, steel[4])
    c.set(7, 12, white[6])    # central chrome column
    c.set(8, 12, blue[4])     # cold tap dot
    c.set(6, 10, white[6]); c.set(7, 10, white[6]); c.set(8, 10, steel[3])  # gooseneck arch
    c.set(7, 11, steel[4]); c.set(8, 11, steel[2])
    c.set(6, 11, cw[5])       # spout tip aimed into bowl

    # Pull-out chrome hand shower head + coiled hose docked on right (x=10..13, y=10..15)
    c.set(10, 10, white[6]); c.set(11, 10, cw[5])
    c.set(10, 11, kuro[2])    # dark perforated spray face aimed inward
    c.set(11, 11, white[6]); c.set(12, 11, steel[3])
    c.set(11, 12, steel[4]); c.set(12, 12, steel[1])
    # Chrome flexible shower hose looping down into right basin deck
    c.set(13, 13, steel[4])
    c.set(12, 14, white[6])
    c.set(11, 14, steel[3])

    # --- 3) Lower Warm Wooden Vanity Cabinet (x=2..13, y=20..29) ---
    c.hline(2, 12, 20, dw[1])
    c.set(13, 20, dw[0])

    for y in range(21, 28):
        c.set(2, y, wood[2] if y < 26 else wood[1])
        c.set(13, y, dw[0])
        if y == 21:
            for x in range(3, 13):
                c.set(x, y, cedar[5] if x < 8 else (dw[1] if x == 8 else cedar[4]))
        elif y == 27:
            for x in range(3, 13):
                c.set(x, y, wood[2] if x != 8 else dw[1])
        else:
            c.set(3, y, cedar[5])
            c.set(4, y, cedar[4] if y % 2 == 0 else wood[5])
            c.set(5, y, wood[4] if y < 25 else cha[3])
            c.set(6, y, wood[4])
            c.set(7, y, cedar[3])
            c.set(8, y, dw[1])
            c.set(9, y, cedar[4])
            c.set(10, y, wood[4] if y % 2 == 1 else wood[3])
            c.set(11, y, cha[2])
            c.set(12, y, wood[2])

    c.set(6, 24, white[6]); c.set(6, 25, dw[0])
    c.set(9, 24, cw[5]);    c.set(9, 25, dw[0])

    c.hline(2, 13, 28, dw[1])
    c.set(13, 28, dw[0])
    c.hline(2, 12, 29, dw[2])
    c.set(2, 29, dw[1])
    c.set(12, 29, dw[1])
    c.set(13, 29, dw[0])

    return c.save("jp-ogv2-in-sh-shampoo.png")


def main() -> None:
    funcs = [
        gen_tray_stand,
        gen_barber_chair_n,
        gen_barber_chair_s,
        gen_dough_bench,
        gen_fish_ice,
        gen_shampoo,
    ]
    for fn in funcs:
        p = fn()
        print(f"Generated {p.relative_to(REPO_ROOT)} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
