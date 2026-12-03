#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b04_bed.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-bed-side-table.png    (16x16, 1x1) - Wooden bedside drawer nightstand
  2. jp-ogv2-in-bed-single.png        (16x48, 1x3) - Single wooden bed (blue quilt & pillow)
  3. jp-ogv2-in-bed-double.png        (32x48, 2x3) - Double wooden bed (crimson quilt & twin pillows)
  4. jp-ogv2-in-chabudai.png          (32x16, 2x1) - Low round Japanese wooden table (chabudai)
  5. jp-ogv2-in-cs-item-blueprint.png (16x16, 1x1) - Black blueprint tube & two rolled blue blueprints
  6. jp-ogv2-in-cs-item-toolbox.png   (16x16, 1x1) - Red painted steel drawer toolbox with latch & handle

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
# 1. jp-ogv2-in-bed-side-table.png (16x16, 1x1) - Wooden Bedside Nightstand
# =============================================================================
def gen_bed_side_table() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    steel, white = R["steel"], R["white"]

    # --- Ground contact shadow (bottom-right & under cabinet gap) ---
    for x in range(3, 14):
        c.shadow(x, 14, inner=(4 <= x <= 12))
    for x in range(4, 14):
        c.shadow(x, 15, inner=False)
    for y in range(9, 15):
        c.shadow(13, y, inner=(y >= 11))
        if y >= 10:
            c.shadow(14, y, inner=False)

    # --- Overhanging 3/4 Warm Keyaki/Walnut Tabletop (x=1..13, y=2..7) ---
    # Chamfered back edge y=2
    c.hline(2, 7, 2, wood[1])
    c.hline(8, 12, 2, dw[1])

    # Sunlit top plane y=3..6 with fine horizontal wood grain & subtle joinery
    for y in range(3, 7):
        c.set(1, y, wood[2] if y <= 5 else wood[1])
        c.set(13, y, wood[1] if y == 3 else (wood[0] if y <= 5 else dw[0]))
        for x in range(2, 13):
            if y == 3:
                col = cedar[6] if x <= 7 else (cedar[5] if x <= 10 else cedar[4])
            elif y == 4:
                if x in (6, 7):
                    col = cha[5]
                elif x <= 5:
                    col = cedar[5]
                elif x <= 10:
                    col = cedar[4]
                else:
                    col = cha[4]
            elif y == 5:
                if x <= 4:
                    col = cha[6]
                elif x in (8, 9):
                    col = wood[5]
                elif x <= 10:
                    col = cedar[4]
                else:
                    col = cha[4]
            else:  # y == 6
                col = cedar[5] if x <= 5 else (cha[5] if x <= 9 else cedar[3])
            c.set(x, y, col)

    # Crisp sunlit 3/4 front tabletop bevel lip at y=7
    c.set(1, 7, wood[2])
    for x in range(2, 13):
        c.set(x, 7, cedar[6] if x <= 6 else (cedar[5] if x <= 10 else cedar[4]))
    c.set(13, 7, wood[1])

    # --- Shaded Front Carcass, Recessed Drawer & Molded Base (x=2..12, y=8..14) ---
    # Overhang cast shadow at y=8
    c.set(2, 8, dw[1])
    c.hline(3, 12, 8, dw[0])

    # Vertical cabinet stiles x=2 and x=12 (y=9..13)
    for y in range(9, 14):
        c.set(2, y, cedar[3] if y <= 10 else (wood[3] if y <= 12 else dw[1]))
        c.set(12, y, wood[1] if y <= 10 else (dw[1] if y <= 12 else dw[0]))

    # Recessed upper drawer (y=9..11, x=3..11)
    for x in range(3, 12):
        c.set(x, 9, cedar[4] if x <= 7 else (cha[4] if x <= 10 else wood[3]))
        c.set(x, 10, wood[5] if x <= 5 else (wood[4] if x <= 9 else wood[3]))
        c.set(x, 11, wood[2] if x <= 6 else wood[1])

    # Brushed steel/silver drawer knob & drop shadow (x=6..8, y=10..11)
    c.set(6, 10, white[5])
    c.set(7, 10, steel[5])
    c.set(8, 10, steel[3])
    c.set(7, 11, dw[1])
    c.set(8, 11, dw[0])

    # Lower shallow drawer / molded rail (y=12..13, x=3..11)
    for x in range(3, 12):
        c.set(x, 12, cedar[3] if x <= 6 else (wood[3] if x <= 9 else wood[2]))
        c.set(x, 13, dw[1] if x <= 8 else dw[0])

    # Two sturdy wooden legs at y=14 (x=2..4 and x=10..12)
    c.set(2, 14, wood[2])
    c.set(3, 14, wood[1])
    c.set(4, 14, dw[0])
    c.set(10, 14, wood[1])
    c.set(11, 14, dw[1])
    c.set(12, 14, dw[0])

    return c.save("jp-ogv2-in-bed-side-table.png")


# =============================================================================
# 2. jp-ogv2-in-bed-single.png (16x48, 1x3) - Wooden Single Bed (Blue Quilt)
# =============================================================================
def gen_bed_single() -> Path:
    c = Canvas(16, 48)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari = R["cream"], R["kinari"]
    white, cw = R["white"], R["coolwhite"]
    blue, navy = R["blue"], R["navy"]

    # --- Ground contact shadow (under bed & bottom-right) ---
    for y in range(44, 47):
        for x in range(2, 15):
            if y == 46 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 13))
    for y in range(18, 46):
        c.shadow(14, y, inner=(y >= 26))
        if y >= 32:
            c.shadow(15, y, inner=False)

    # --- Tall North-Wall Wooden Headboard (x=1..13, y=6..17) ---
    # Post finials & back edge at y=6
    c.set(1, 6, wood[2])
    c.set(2, 6, cedar[4])
    c.hline(3, 7, 6, wood[1])
    c.hline(8, 11, 6, dw[1])
    c.set(12, 6, wood[2])
    c.set(13, 6, wood[1])

    # Sunlit beveled top rail y=7 & upper molding y=8
    c.set(1, 7, cedar[5])
    for x in range(2, 13):
        c.set(x, 7, cedar[6] if x <= 7 else (cedar[5] if x <= 10 else cedar[4]))
    c.set(13, 7, wood[2])

    c.set(1, 8, wood[2])
    for x in range(2, 13):
        c.set(x, 8, cha[5] if x <= 6 else (cha[4] if x <= 10 else wood[4]))
    c.set(13, 8, dw[1])

    # Headboard stiles & warm recessed grain panel (y=9..16)
    for y in range(9, 17):
        c.set(1, y, wood[2] if y <= 13 else wood[1])
        c.set(2, y, cedar[4] if y <= 12 else cha[4])
        c.set(12, y, wood[3] if y <= 12 else wood[2])
        c.set(13, y, dw[1] if y <= 12 else dw[0])
        for x in range(3, 12):
            if y == 9:
                c.set(x, y, wood[1])
            elif y >= 15:
                c.set(x, y, dw[1] if x >= 7 else wood[1])
            elif x == 3:
                c.set(x, y, wood[2])
            elif x == 7:
                c.set(x, y, wood[3])  # subtle vertical plank join
            else:
                if x <= 6:
                    col = cha[4] if (y % 3 != 0) else cedar[3]
                elif x <= 9:
                    col = wood[4] if (y % 2 == 0) else cha[3]
                else:
                    col = wood[3] if y <= 12 else wood[2]
                c.set(x, y, col)

    # --- Exposed Fitted Cream Mattress Sheet (x=1..13, y=17..23) ---
    for y in range(17, 24):
        c.set(1, y, cream[2] if y <= 20 else cream[1])
        c.set(13, y, kinari[0])
        for x in range(2, 13):
            if y == 17:
                c.set(x, y, cream[4] if x <= 8 else cream[3])
            elif x <= 5:
                c.set(x, y, cream[6])
            elif x <= 9:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[4])

    # --- Plump 3D Cotton Pillow (x=3..11, y=15..21) ---
    # Soft cast shadow onto cream mattress sheet
    c.hline(4, 11, 22, cream[2])
    for sy in range(18, 22):
        c.set(12, sy, cream[2])

    c.hline(4, 8, 15, cw[1])
    c.hline(9, 10, 15, cw[0])
    for y in range(16, 21):
        c.set(3, y, cw[2] if y <= 18 else cw[1])
        c.set(11, y, cw[1] if y == 16 else cw[0])
        for x in range(4, 11):
            if y == 16:
                col = white[6] if x <= 8 else (white[5] if x == 9 else cw[4])
            elif y == 17:
                col = white[6] if x <= 7 else (white[5] if x <= 9 else cw[4])
            elif y == 18:
                # Subtle soft sleeping dimple in center
                col = white[6] if x == 4 else (white[5] if x <= 6 else (cw[4] if x <= 8 else cw[3]))
            elif y == 19:
                col = white[5] if x <= 6 else (cw[4] if x <= 9 else cw[2])
            else:  # y == 20 (plump 3/4 front underside of pillow)
                col = cw[3] if x <= 7 else cw[2]
            c.set(x, y, col)
    c.hline(4, 10, 21, cw[0])

    # --- Turned-Back Crisp White Collar Sheet (x=1..13, y=23..26) ---
    c.set(1, 23, cw[1])
    c.hline(2, 12, 23, cw[2])
    c.set(13, 23, cw[0])
    for y in (24, 25):
        c.set(1, y, cw[2] if y == 24 else cw[1])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            if y == 24:
                c.set(x, y, white[6] if x <= 8 else (white[5] if x <= 11 else cw[4]))
            else:
                c.set(x, y, white[5] if x <= 6 else (cw[4] if x <= 10 else cw[3]))
    # Natural curved sheet overlap onto quilt at y=26
    c.set(1, 26, navy[1])
    for x in range(2, 13):
        c.set(x, 26, cw[3] if x <= 5 else (cw[2] if x <= 9 else blue[2]))
    c.set(13, 26, navy[0])

    # --- Plump Sky-Blue / Indigo Quilted Comforter (x=1..13, y=27..39) ---
    for y in range(27, 40):
        c.set(1, y, blue[2] if y <= 33 else navy[1])
        c.set(13, y, navy[0])
        for x in range(2, 13):
            if y == 38:
                # Puffy front-top roll of quilt
                c.set(x, y, blue[4] if x <= 7 else (blue[3] if x <= 10 else navy[2]))
                continue
            if y == 39:
                # Shaded 3/4 front quilt thickness before footboard
                c.set(x, y, navy[1] if x <= 7 else navy[0])
                continue

            # Diagonal 3D comforter billows with top-left illumination
            fold = (x + y * 2) % 8
            if x <= 5 and y <= 30:
                col = blue[5] if fold in (1, 2, 3) else blue[4]
            elif fold == 0:
                col = blue[1] if x <= 7 else navy[1]  # soft fabric crease valley
            elif fold in (1, 2) and x <= 10:
                col = blue[4] if y <= 34 else blue[3]  # sunlit ridge next to crease
            elif x >= 10 or y >= 36:
                col = blue[2] if x <= 10 else navy[2]
            else:
                col = blue[3]
            c.set(x, y, col)

    # Quilted cotton tuft dimples & crisp stitch highlights
    for tx, ty in [(4, 29), (9, 30), (5, 34), (10, 35)]:
        c.set(tx, ty, navy[1])
        c.set(tx - 1, ty, blue[5] if tx <= 6 else blue[4])
        c.set(tx, ty - 1, cw[4] if tx <= 6 else blue[4])

    # --- Low Wooden Footboard & Sturdy Corner Legs (x=1..13, y=40..45) ---
    # Post finials at y=40 + tucked mattress shadow
    c.set(1, 40, wood[2])
    c.set(2, 40, cedar[5])
    for x in range(3, 12):
        c.set(x, 40, cream[3] if x <= 7 else cream[2])
    c.set(12, 40, cedar[4])
    c.set(13, 40, wood[1])

    # Sunlit beveled footboard top rail y=41
    c.set(1, 41, cedar[4])
    for x in range(2, 13):
        c.set(x, 41, cedar[6] if x <= 7 else (cedar[5] if x <= 10 else cedar[4]))
    c.set(13, 41, wood[1])

    # Footboard recessed front panel y=42 & lower apron y=43
    c.set(1, 42, wood[2])
    c.set(2, 42, cha[4])
    for x in range(3, 12):
        c.set(x, 42, wood[4] if x <= 7 else wood[3])
    c.set(12, 42, wood[2])
    c.set(13, 42, dw[0])

    c.set(1, 43, wood[1])
    for x in range(2, 13):
        c.set(x, 43, wood[2] if x <= 6 else (dw[2] if x <= 10 else dw[1]))
    c.set(13, 43, dw[0])

    # Sturdy corner legs y=44..45 (x=1..3 and x=11..13)
    for y in (44, 45):
        c.set(1, y, wood[2] if y == 44 else dw[1])
        c.set(2, y, wood[3] if y == 44 else wood[1])
        c.set(3, y, dw[1] if y == 44 else dw[0])
        c.set(11, y, dw[2] if y == 44 else dw[0])
        c.set(12, y, wood[1] if y == 44 else dw[1])
        c.set(13, y, dw[0])

    return c.save("jp-ogv2-in-bed-single.png")


# =============================================================================
# 3. jp-ogv2-in-bed-double.png (32x48, 2x3) - Wooden Double Bed (Crimson Quilt)
# =============================================================================
def gen_bed_double() -> Path:
    c = Canvas(32, 48)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari = R["cream"], R["kinari"]
    white, cw = R["white"], R["coolwhite"]
    red, maple, aka = R["red"], R["maple"], R["aka"]

    # --- Ground contact shadow (under bed & bottom-right) ---
    for y in range(44, 47):
        for x in range(3, 31):
            if y == 46 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(18, 46):
        c.shadow(30, y, inner=(y >= 26))
        if y >= 32:
            c.shadow(31, y, inner=False)

    # --- Wide 2-Bay Wooden Headboard (x=2..29, y=6..17) ---
    # Post finials & back outline y=6
    c.set(2, 6, wood[2])
    c.set(3, 6, cedar[4])
    c.hline(4, 14, 6, wood[1])
    c.set(15, 6, cedar[3])
    c.set(16, 6, wood[2])
    c.hline(17, 27, 6, dw[1])
    c.set(28, 6, wood[2])
    c.set(29, 6, wood[1])

    # Sunlit beveled top rail y=7 & upper molding y=8
    c.set(2, 7, cedar[5])
    for x in range(3, 29):
        c.set(x, 7, cedar[6] if x <= 14 else (cedar[5] if x <= 23 else cedar[4]))
    c.set(29, 7, wood[2])

    c.set(2, 8, wood[2])
    for x in range(3, 29):
        c.set(x, 8, cha[5] if x <= 13 else (cha[4] if x <= 22 else wood[4]))
    c.set(29, 8, dw[1])

    # Headboard posts (x=2..3, 15..16, 28..29) & two warm wood grain bays (y=9..16)
    for y in range(9, 17):
        c.set(2, y, wood[2] if y <= 13 else wood[1])
        c.set(3, y, cedar[4] if y <= 12 else cha[4])
        c.set(15, y, cedar[3] if y <= 13 else wood[3])
        c.set(16, y, wood[2] if y <= 13 else dw[2])
        c.set(28, y, wood[3] if y <= 12 else wood[2])
        c.set(29, y, dw[1] if y <= 12 else dw[0])

        for bx0, bx1, right_bay in [(4, 14, False), (17, 27, True)]:
            for x in range(bx0, bx1 + 1):
                if y == 9:
                    c.set(x, y, wood[1] if not right_bay else dw[1])
                elif y >= 15:
                    c.set(x, y, wood[1] if not right_bay else dw[1])
                elif x == bx0:
                    c.set(x, y, wood[2] if not right_bay else dw[2])
                else:
                    grain = (x + y * 2) % 5
                    if not right_bay:
                        col = cedar[4] if (y == 10 and x <= 9) else (cha[4] if grain != 0 else wood[4])
                    else:
                        col = cha[4] if (y == 10 and x <= 21) else (wood[4] if grain in (1, 2) else wood[3])
                    c.set(x, y, col)

    # --- Exposed Cream Fitted Sheet (x=2..29, y=17..23) ---
    for y in range(17, 24):
        c.set(2, y, cream[2] if y <= 20 else cream[1])
        c.set(29, y, kinari[0])
        for x in range(3, 29):
            if y == 17:
                c.set(x, y, cream[4] if x <= 18 else cream[3])
            elif x <= 11:
                c.set(x, y, cream[6])
            elif x <= 21:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[4])

    # --- Twin Plump Cotton Pillows: Left (x=4..14, y=15..21) & Right (x=17..27, y=15..21) ---
    for px0, px1, is_right in [(4, 14, False), (17, 27, True)]:
        # Cast shadow onto cream sheet below & right of each pillow
        c.hline(px0 + 1, px1, 22, cream[2])
        for sy in range(18, 23):
            c.set(px1 + 1, sy, cream[2] if not is_right else cream[1])

        c.hline(px0 + 1, px1 - 3, 15, cw[1])
        c.hline(px1 - 2, px1 - 1, 15, cw[0])
        for y in range(16, 21):
            c.set(px0, y, cw[2] if y <= 18 else cw[1])
            c.set(px1, y, cw[1] if (y == 16 and not is_right) else cw[0])
            for x in range(px0 + 1, px1):
                dx = x - px0
                if y == 16:
                    col = white[6] if dx <= (7 if not is_right else 5) else (white[5] if dx <= 8 else cw[4])
                elif y == 17:
                    col = white[6] if dx <= (6 if not is_right else 4) else (white[5] if dx <= 8 else cw[4])
                elif y == 18:
                    # Subtle center pillow dimple
                    if 4 <= dx <= 6:
                        col = cw[4] if not is_right else cw[3]
                    elif dx < 4:
                        col = white[6] if (dx == 1 and not is_right) else white[5]
                    else:
                        col = cw[4] if dx <= 7 else cw[3]
                elif y == 19:
                    col = white[5] if dx <= 4 else (cw[4] if dx <= 7 else cw[2])
                else:  # y == 20
                    col = cw[3] if dx <= 6 else cw[2]
                c.set(x, y, col)
        c.hline(px0 + 1, px1 - 1, 21, cw[0])

    # --- Turned-Back Crisp White Collar Sheet (x=2..29, y=23..26) ---
    c.set(2, 23, cw[1])
    c.hline(3, 28, 23, cw[2])
    c.set(29, 23, cw[0])
    for y in (24, 25):
        c.set(2, y, cw[2] if y == 24 else cw[1])
        c.set(29, y, cw[0])
        for x in range(3, 29):
            if y == 24:
                c.set(x, y, white[6] if x <= 17 else (white[5] if x <= 24 else cw[4]))
            else:
                c.set(x, y, white[5] if x <= 14 else (cw[4] if x <= 23 else cw[3]))
    # Gentle natural wave overlapping the crimson comforter at y=26
    c.set(2, 26, maple[1])
    for x in range(3, 29):
        wave = (x // 4) % 2
        if x <= 10:
            c.set(x, 26, cw[3] if wave == 0 else cw[2])
        elif x <= 21:
            c.set(x, 26, cw[2] if wave == 0 else red[3])
        else:
            c.set(x, 26, cw[2] if wave == 1 else maple[3])
    c.set(29, 26, maple[0])

    # --- Plump Warm Crimson / Terracotta Quilted Comforter (x=2..29, y=27..39) ---
    for y in range(27, 40):
        c.set(2, y, red[2] if y <= 33 else maple[1])
        c.set(29, y, maple[0])
        for x in range(3, 29):
            if y == 38:
                # Puffy rolled front comforter lip
                c.set(x, y, aka[6] if x <= 10 else (red[4] if x <= 20 else maple[4]))
                continue
            if y == 39:
                # Shaded front comforter thickness
                c.set(x, y, red[2] if x <= 12 else (maple[2] if x <= 22 else maple[1]))
                continue

            # Soft diagonal 3D fabric billows across the wide double bed
            fold = (x + y * 2) % 10
            if x <= 10 and y <= 30:
                col = aka[6] if fold in (1, 2, 3) else red[4]
            elif fold == 0:
                col = maple[2] if x <= 18 else maple[1]  # soft fabric crease valley
            elif fold in (1, 2) and x <= 24:
                col = red[4] if (x + y < 48) else aka[4]  # lit ridge beside valley
            elif x >= 24 or y >= 36:
                col = maple[3] if x <= 25 else maple[2]
            else:
                col = red[3] if (x + y < 49) else aka[4]
            c.set(x, y, col)

    # Staggered quilted tuft dimples & warm silk stitch highlights
    tufts = [(7, 29), (15, 29), (23, 30), (11, 33), (19, 33), (7, 36), (15, 36), (23, 36)]
    for tx, ty in tufts:
        c.set(tx, ty, maple[1])
        c.set(tx - 1, ty, aka[6] if tx <= 16 else red[4])
        c.set(tx, ty - 1, aka[7] if tx <= 11 else aka[5])

    # --- Wide 2-Bay Low Wooden Footboard & Sturdy Legs (x=2..29, y=40..45) ---
    c.set(2, 40, wood[2])
    c.set(3, 40, cedar[5])
    for x in range(4, 28):
        c.set(x, 40, cream[3] if x <= 16 else cream[2])
    c.set(15, 40, cedar[4])
    c.set(16, 40, wood[3])
    c.set(28, 40, cedar[4])
    c.set(29, 40, wood[1])

    # Sunlit beveled footboard top rail y=41
    c.set(2, 41, cedar[4])
    for x in range(3, 29):
        c.set(x, 41, cedar[6] if x <= 14 else (cedar[5] if x <= 23 else cedar[4]))
    c.set(29, 41, wood[1])

    # Recessed two-bay footboard face y=42 & lower apron y=43
    c.set(2, 42, wood[2])
    c.set(3, 42, cha[4])
    for x in range(4, 15):
        c.set(x, 42, wood[4] if x <= 10 else wood[3])
    c.set(15, 42, cedar[3])
    c.set(16, 42, wood[2])
    for x in range(17, 28):
        c.set(x, 42, wood[3] if x <= 22 else wood[2])
    c.set(28, 42, wood[2])
    c.set(29, 42, dw[0])

    c.set(2, 43, wood[1])
    for x in range(3, 29):
        c.set(x, 43, wood[2] if x <= 14 else (dw[2] if x <= 23 else dw[1]))
    c.set(29, 43, dw[0])

    # Sturdy corner legs y=44..45 (x=2..4 and x=27..29)
    for y in (44, 45):
        c.set(2, y, wood[2] if y == 44 else dw[1])
        c.set(3, y, wood[3] if y == 44 else wood[1])
        c.set(4, y, dw[1] if y == 44 else dw[0])
        c.set(27, y, dw[2] if y == 44 else dw[0])
        c.set(28, y, wood[1] if y == 44 else dw[1])
        c.set(29, y, dw[0])

    return c.save("jp-ogv2-in-bed-double.png")


# =============================================================================
# 4. jp-ogv2-in-chabudai.png (32x16, 2x1) - Low Round Wooden Chabudai Table
# =============================================================================
def gen_chabudai() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]

    # Smooth anti-jaggy elliptical row spans (11 - 4 - 2 - 1 - 2v - 1 - 2 - 4 - 11)
    spans: dict[int, tuple[int, int]] = {
        1: (10, 20),
        2: (6, 24),
        3: (4, 26),
        4: (3, 27),
        5: (2, 28),
        6: (2, 28),
        7: (3, 27),
        8: (4, 26),
        9: (6, 24),
        10: (10, 20),
    }

    # --- Grounded elliptical contact shadow beneath low table & bottom-right ---
    for y in range(8, 16):
        if y == 8:
            sx0, sx1 = 27, 29
        elif y == 9:
            sx0, sx1 = 25, 30
        elif y == 10:
            sx0, sx1 = 22, 30
        elif y == 11:
            sx0, sx1 = 5, 30
        elif y == 12:
            sx0, sx1 = 4, 30
        elif y == 13:
            sx0, sx1 = 5, 29
        elif y == 14:
            sx0, sx1 = 7, 27
        else:  # y == 15
            sx0, sx1 = 10, 23
        for x in range(sx0, sx1 + 1):
            inner = (11 <= y <= 13 and 6 <= x <= 28) or (y == 14 and 9 <= x <= 24)
            c.shadow(x, y, inner=inner)

    # --- Four Short Folding Wooden Legs (y=10..14) ---
    # Back/outer-left leg (x=4..5, y=10..12)
    c.set(4, 10, wood[2]); c.set(5, 10, wood[1])
    c.set(4, 11, wood[2]); c.set(5, 11, dw[1])
    c.set(4, 12, dw[1]);   c.set(5, 12, dw[0])

    # Back/outer-right leg (x=25..26, y=10..12)
    c.set(25, 10, dw[1]);  c.set(26, 10, dw[0])
    c.set(25, 11, dw[1]);  c.set(26, 11, dw[0])
    c.set(25, 12, dw[0]);  c.set(26, 12, dw[0])

    # Front-left folding leg (x=8..10, y=11..14)
    for y in range(11, 15):
        c.set(8, y, cedar[3] if y <= 12 else wood[2])
        c.set(9, y, wood[2] if y <= 13 else dw[1])
        c.set(10, y, dw[1] if y <= 12 else dw[0])

    # Front-right folding leg (x=20..22, y=11..14)
    for y in range(11, 15):
        c.set(20, y, wood[2] if y <= 12 else dw[2])
        c.set(21, y, dw[2] if y <= 13 else dw[1])
        c.set(22, y, dw[0])

    # --- Curved 3/4 Tabletop Thickness & Apron (makuita) Below Lower Rim ---
    for y in range(5, 11):
        x0, x1 = spans[y]
        for x in range(x0, x1 + 1):
            # Paint 2px vertical skirt below bottom boundary of tabletop ellipse
            is_lower_boundary = (y == 10) or (y >= 5 and (x < spans.get(y + 1, (99, -1))[0] or x > spans.get(y + 1, (99, -1))[1]))
            if is_lower_boundary:
                c.set(x, y + 1, cha[2] if x <= 14 else (dw[2] if x <= 22 else dw[1]))
                c.set(x, y + 2, dw[1] if x <= 12 else dw[0])

    # --- 3/4 Elliptical Tabletop: Dark Polished Wood Center + Bright Beveled Rim ---
    for y, (x0, x1) in spans.items():
        prev_span = spans.get(y - 1, (99, -1))
        next_span = spans.get(y + 1, (99, -1))
        for x in range(x0, x1 + 1):
            on_top_out = (x < prev_span[0] or x > prev_span[1])
            on_bot_out = (x < next_span[0] or x > next_span[1])
            on_side_out = (x == x0 or x == x1)

            # 1) Outer silhouette outline on back/sides; bright sunlit lip on front arc!
            if y == 1 or (y <= 4 and on_top_out):
                c.set(x, y, wood[1] if x <= 15 else dw[1])
                continue
            if y in (5, 6) and on_side_out:
                c.set(x, y, wood[1] if x == x0 else dw[0])
                continue
            if y >= 7 and on_bot_out:
                # Crisp bright beveled wooden rim along entire front-facing arc
                c.set(x, y, cedar[6] if x <= 14 else (cedar[5] if x <= 21 else cedar[4]))
                continue

            # 2) Inner bright beveled wooden rim ("밝은 가장자리") framing the dark wood top
            dist_top = 0
            while (y - 1 - dist_top) in spans and spans[y - 1 - dist_top][0] <= x <= spans[y - 1 - dist_top][1]:
                dist_top += 1
            dist_bot = 0
            while (y + 1 + dist_bot) in spans and spans[y + 1 + dist_bot][0] <= x <= spans[y + 1 + dist_bot][1]:
                dist_bot += 1
            dist_left = x - x0
            dist_right = x1 - x

            is_bright_rim = (
                dist_top == 0
                or dist_bot == 0
                or dist_left <= 1
                or dist_right <= 1
            )
            if is_bright_rim:
                if x + y <= 19:
                    c.set(x, y, cedar[6])
                elif x <= 21:
                    c.set(x, y, cedar[5])
                else:
                    c.set(x, y, cedar[4])
                continue

            # 3) Rich dark walnut/urushi wood tabletop ("짙은 나무 상판") with polished grain
            if 7 <= x <= 14 and 3 <= y <= 5 and ((x + y) % 3 != 0):
                # Warm top-left polished wood sheen
                col = cha[4] if (y == 4 and x <= 12) else wood[4]
            elif y in (4, 7) and ((x + y) % 4 == 0):
                # Subtle horizontal dark wood grain streak
                col = dw[2] if x >= 17 else dw[3]
            elif x + y <= 21:
                col = dw[5] if (x % 3 != 0) else wood[3]
            elif x >= 20 or y >= 7:
                col = dw[3] if x <= 22 else dw[2]
            else:
                col = dw[4]
            c.set(x, y, col)

    return c.save("jp-ogv2-in-chabudai.png")


# =============================================================================
# 5. jp-ogv2-in-cs-item-blueprint.png (16x16, 1x1) - Blueprint Tube & 2 Rolls
# =============================================================================
def gen_blueprint() -> Path:
    c = Canvas(16, 16)
    kuro, steel = R["kuro"], R["steel"]
    blue, navy, glass = R["blue"], R["navy"], R["glass"]
    white, cw = R["white"], R["coolwhite"]
    cha, straw, yel = R["cha"], R["straw"], R["yellow"]

    # --- Ground contact shadow beneath tube & staggered blueprint rolls ---
    for y in range(5, 16):
        if y <= 7:
            sx0, sx1 = 12, 14
        elif y <= 10:
            sx0, sx1 = 3, 14
        elif y <= 13:
            sx0, sx1 = 4, 15
        elif y == 14:
            sx0, sx1 = 4, 15
        else:  # y == 15
            sx0, sx1 = 5, 14
        for x in range(sx0, sx1 + 1):
            inner = (y <= 14 and x <= 13)
            c.shadow(x, y, inner=inner)

    # --- 1) Black Cylindrical Blueprint Case + Threaded Cap (x=1..13, y=2..6) ---
    # Top outline y=2
    c.hline(2, 9, 2, kuro[1])
    c.hline(10, 12, 2, kuro[2])  # cap ridge

    # Row y=3: sunlit top cylinder highlight + leather strap + metallic/ribbed cap
    c.set(1, 3, kuro[2])
    c.hline(2, 5, 3, kuro[5])
    c.set(6, 3, yel[4])          # tiny brass strap buckle!
    c.hline(7, 9, 3, kuro[4])
    c.set(10, 3, kuro[0])        # cap collar seam
    c.set(11, 3, steel[5])       # ribbed cap highlight
    c.set(12, 3, steel[4])
    c.set(13, 3, kuro[2])

    # Row y=4: matte-black cylinder mid-body + circular 3/4 cap end face
    c.set(1, 4, kuro[3])
    c.hline(2, 5, 4, kuro[3])
    c.set(6, 4, cha[3])          # leather strap band
    c.hline(7, 9, 4, kuro[2])
    c.set(10, 4, kuro[0])
    c.set(11, 4, kuro[4])
    c.set(12, 4, kuro[3])
    c.set(13, 4, steel[3])       # 3/4 circular cap face sheen

    # Row y=5: shaded lower cylinder curve
    c.set(1, 5, kuro[1])
    c.hline(2, 5, 5, kuro[1])
    c.set(6, 5, cha[1])
    c.hline(7, 9, 5, kuro[1])
    c.set(10, 5, kuro[0])
    c.set(11, 5, kuro[2])
    c.set(12, 5, kuro[1])
    c.set(13, 5, kuro[1])

    # Row y=6: bottom outline of black tube
    c.hline(2, 12, 6, kuro[0])

    # --- 2) First Rolled Blue Blueprint beside Tube (x=2..13, y=7..10) ---
    # Row y=7: sunlit cyan-blue paper cylinder + white floorplan line + spiral end
    c.set(2, 7, blue[2])
    c.hline(3, 6, 7, blue[5])
    c.set(7, 7, white[6])        # crisp white blueprint line tick
    c.set(8, 7, glass[5])
    c.hline(9, 10, 7, blue[5])
    c.set(11, 7, white[6])       # curled paper spiral rim ("종이 끝의 말린 결")
    c.set(12, 7, cw[5])
    c.set(13, 7, blue[2])

    # Row y=8: mid blueprint roll + hollow spiral paper end
    c.set(2, 8, blue[3])
    c.hline(3, 5, 8, blue[4])
    c.set(6, 8, cw[5])           # white architectural grid mark
    c.hline(7, 9, 8, blue[4])
    c.set(10, 8, blue[3])
    c.set(11, 8, cw[4])          # inner spiral paper wrap
    c.set(12, 8, navy[0])        # dark hollow center of rolled paper!
    c.set(13, 8, white[5])       # outer curled paper edge

    # Row y=9: shaded underside of first roll
    c.set(2, 9, navy[1])
    c.hline(3, 7, 9, blue[2])
    c.hline(8, 10, 9, blue[1])
    c.set(11, 9, cw[3])
    c.set(12, 9, cw[2])
    c.set(13, 9, blue[1])

    # --- 3) Second Staggered Rolled Blue Blueprint in Front (x=3..14, y=10..14) ---
    # Row y=10: separation crease shadow between the two blueprint rolls
    c.hline(3, 11, 10, navy[0])
    c.set(12, 10, blue[2])
    c.set(13, 10, blue[1])

    # Row y=11: sunlit top of 2nd blueprint roll + kraft tie band + spiral end
    c.set(3, 11, blue[2])
    c.set(4, 11, glass[6])
    c.hline(5, 7, 11, blue[5])
    c.set(8, 11, straw[5])       # paper/rubber band holding scroll
    c.hline(9, 11, 11, blue[5])
    c.set(12, 11, white[6])      # 2nd spiral paper rim
    c.set(13, 11, cw[5])
    c.set(14, 11, blue[2])

    # Row y=12: mid body of 2nd blueprint roll + white technical lines + spiral core
    c.set(3, 12, blue[3])
    c.set(4, 12, blue[4])
    c.set(5, 12, white[6])       # white technical diagram cross-tick
    c.hline(6, 7, 12, blue[4])
    c.set(8, 12, straw[3])
    c.hline(9, 11, 12, blue[3])
    c.set(12, 12, cw[4])
    c.set(13, 12, navy[0])       # dark hollow spiral core!
    c.set(14, 12, white[5])

    # Row y=13: uncurling front paper edge lip + shaded cylinder underside
    c.set(3, 13, navy[1])
    c.set(4, 13, cw[5])          # slightly flaring white/blue paper edge!
    c.set(5, 13, white[5])
    c.set(6, 13, cw[4])
    c.set(7, 13, blue[2])
    c.set(8, 13, straw[1])
    c.hline(9, 11, 13, blue[1])
    c.set(12, 13, cw[3])
    c.set(13, 13, cw[2])
    c.set(14, 13, navy[0])

    # Row y=14: dark material-tinted front outline
    c.hline(4, 13, 14, navy[0])

    return c.save("jp-ogv2-in-cs-item-blueprint.png")


# =============================================================================
# 6. jp-ogv2-in-cs-item-toolbox.png (16x16, 1x1) - Red Steel Drawer Toolbox
# =============================================================================
def gen_toolbox() -> Path:
    c = Canvas(16, 16)
    red, maple, aka = R["red"], R["maple"], R["aka"]
    steel, kuro, white = R["steel"], R["kuro"], R["white"]

    # --- Ground contact shadow (bottom & right) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(3 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 15, inner=False)
    for y in range(8, 15):
        c.shadow(14, y, inner=(y >= 10))
        if y >= 10:
            c.shadow(15, y, inner=False)

    # --- Top Carry Handle (x=5..9, y=1..4) ---
    c.set(5, 1, steel[2])
    c.hline(6, 8, 1, kuro[1])
    c.set(9, 1, steel[2])

    c.set(5, 2, steel[5])        # left chrome handle post
    c.set(6, 2, kuro[4])         # dark ergonomic grip highlight
    c.set(7, 2, kuro[3])
    c.set(8, 2, kuro[2])
    c.set(9, 2, steel[4])        # right chrome handle post

    # --- 3/4 Painted Red Steel Lid Top Plane (x=1..13, y=3..7) ---
    # Back outline y=3 with chrome handle posts passing down onto lid
    c.hline(2, 4, 3, red[1])
    c.set(5, 3, steel[6])
    c.hline(6, 8, 3, maple[0])   # recessed gap under grip bar
    c.set(9, 3, steel[4])
    c.hline(10, 12, 3, maple[0])

    # Row y=4: sunlit lid top + handle mount brackets & their cast shadows
    c.set(1, 4, red[1])
    c.hline(2, 4, 4, red[5])
    c.set(5, 4, steel[5])        # left bracket base
    c.set(6, 4, red[2])          # bracket shadow
    c.hline(7, 8, 4, red[4])
    c.set(9, 4, steel[3])        # right bracket base
    c.set(10, 4, maple[2])       # bracket shadow
    c.hline(11, 12, 4, red[3])
    c.set(13, 4, maple[0])

    # Row y=5..6: glossy stamped steel lid plane with top-left metallic sheen
    c.set(1, 5, red[2])
    c.set(2, 5, aka[6])
    c.hline(3, 5, 5, red[5])
    c.hline(6, 9, 5, red[4])
    c.hline(10, 12, 5, red[3])
    c.set(13, 5, maple[0])

    c.set(1, 6, red[2])
    c.hline(2, 4, 6, red[4])
    c.hline(5, 9, 6, red[3])
    c.hline(10, 12, 6, maple[3])
    c.set(13, 6, maple[0])

    # Row y=7: crisp sunlit 3/4 front lid bevel + top catch of central chrome latch
    c.set(1, 7, red[2])
    c.hline(2, 5, 7, red[5])
    c.set(6, 7, white[6])        # gleaming chrome latch top hinge!
    c.set(7, 7, steel[6])
    c.set(8, 7, steel[4])
    c.hline(9, 11, 7, red[4])
    c.set(12, 7, red[3])
    c.set(13, 7, maple[1])

    # --- Front Vertical Steel Chest: Lid Seam, Chrome Latch & 2 Drawer Lines (y=8..13) ---
    # Row y=8: dark lid overhang seam + mid chrome toggle latch
    c.set(1, 8, maple[0])
    c.hline(2, 5, 8, maple[1])
    c.set(6, 8, steel[6])
    c.set(7, 8, steel[5])
    c.set(8, 8, steel[3])
    c.hline(9, 13, 8, maple[0])

    # Row y=9: upper chest face + latch keyhole plate
    c.set(1, 9, red[1])
    c.hline(2, 5, 9, red[3])
    c.set(6, 9, steel[4])
    c.set(7, 9, kuro[1])         # tiny keyhole slot!
    c.set(8, 9, steel[2])
    c.hline(9, 11, 9, red[2])
    c.set(12, 9, maple[2])
    c.set(13, 9, maple[0])

    # Row y=10: 1st recessed drawer seam ("서랍 줄") + brushed steel pull trim
    c.set(1, 10, red[1])
    c.set(2, 10, red[3])
    c.hline(3, 4, 10, maple[0])
    c.hline(5, 7, 10, steel[5])
    c.hline(8, 9, 10, steel[4])
    c.hline(10, 11, 10, maple[0])
    c.set(12, 10, maple[2])
    c.set(13, 10, maple[0])

    # Row y=11: 1st steel drawer face
    c.set(1, 11, maple[1])
    c.hline(2, 6, 11, red[3])
    c.hline(7, 10, 11, red[2])
    c.hline(11, 12, 11, maple[2])
    c.set(13, 11, maple[0])

    # Row y=12: 2nd recessed drawer seam + brushed steel pull trim + corner bumpers
    c.set(1, 12, kuro[2])
    c.set(2, 12, red[2])
    c.hline(3, 4, 12, maple[1])
    c.hline(5, 7, 12, steel[4])
    c.hline(8, 9, 12, steel[3])
    c.hline(10, 11, 12, maple[0])
    c.set(12, 12, maple[1])
    c.set(13, 12, kuro[0])

    # Row y=13: heavy base rim & steel/rubber corner bumpers
    c.set(1, 13, kuro[2])
    c.set(2, 13, kuro[1])
    c.hline(3, 7, 13, maple[1])
    c.hline(8, 10, 13, maple[0])
    c.set(11, 13, kuro[1])
    c.hline(12, 13, 13, kuro[0])

    return c.save("jp-ogv2-in-cs-item-toolbox.png")


def main() -> None:
    outputs = [
        gen_bed_side_table(),
        gen_bed_single(),
        gen_bed_double(),
        gen_chabudai(),
        gen_blueprint(),
        gen_toolbox(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
