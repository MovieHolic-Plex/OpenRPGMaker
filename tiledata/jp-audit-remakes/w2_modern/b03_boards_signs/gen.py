#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern / b03_boards_signs.

Generates 6 Gold-standard 3/4 top-down RPG sidewalk A-frame boards & illuminated signboards
(all 16x32, 1x2 tiles) for `modern-city`:
  1. mc-ogv2-prop-board-a-b.png   - Cafe wooden A-frame chalkboard menu stand
  2. mc-ogv2-prop-board-a-c.png   - Bakery/bistro cream-and-amber illuminated standing poster board
  3. mc-ogv2-prop-board-b-b.png   - Clinic/pharmacy cool-teal & white sleek standing signboard
  4. mc-ogv2-prop-board-b-c.png   - Modern urban indigo/sky-blue shop standing display board
  5. mc-ogv2-prop-signboard-a.png - Tokyo street vertical glowing light-box standing sign
  6. mc-ogv2-prop-signboard-b.png - Warm vintage wood-framed restaurant menu stand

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
# 1. mc-ogv2-prop-board-a-b.png (16x32, 1x2)
#    Cafe wooden A-frame chalkboard menu stand
# =============================================================================
def gen_board_a_b() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    kuro, midori = R["kuro"], R["midori"]
    cream, white, pnk = R["cream"], R["white"], R["pink"]
    yel, org = R["yellow"], R["orange"]

    # --- Ground contact shadow (angled 3/4 A-frame footprint) ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 27 and x < 10:
                continue
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 12)
            c.shadow(x, y, inner=inner)
    c.shadow(14, 26, inner=False)
    c.shadow(13, 26, inner=True)

    # --- Rear-left A-frame leg peeking inside lower gap ---
    c.set(4, 26, dw[2])
    c.set(4, 27, dw[1])
    c.shadow(5, 27, inner=True)

    # --- Rear-right angled A-frame leg & open side gusset (x=12..13, y=11..26) ---
    c.vline(12, 11, 18, dw[2])
    c.set(12, 11, wood[2])
    c.set(12, 12, wood[2])
    # Slanting rear leg stepping out to x=13 toward the ground
    c.set(12, 19, dw[1]); c.set(13, 19, dw[1])
    c.set(12, 20, yel[3])  # brass folding spreader stay bar!
    c.set(13, 20, wood[2])
    c.set(12, 21, dw[0]); c.set(13, 21, wood[2])
    c.set(13, 22, wood[2])
    c.set(13, 23, dw[3])
    c.set(13, 24, dw[2])
    c.set(13, 25, dw[1])
    c.set(13, 26, dw[0])   # rear rubber/wood foot tip

    # --- 3/4 Top Wooden Hinge Crown (y=9..12, x=2..12) ---
    # y=9: rear leaf top edge + brass hinge knuckles
    c.hline(3, 7, 9, wood[2])
    c.hline(8, 11, 9, wood[1])
    c.set(4, 9, yel[3])
    c.set(9, 9, yel[2])
    # y=10: sunlit 3/4 top wood crown plane + brass hinge plates
    c.set(2, 10, wood[2])
    c.hline(3, 6, 10, cedar[5])
    c.hline(7, 10, 10, cedar[4])
    c.set(11, 10, wood[2])
    c.set(12, 10, dw[1])
    c.set(4, 10, yel[5])
    c.set(9, 10, yel[4])
    # y=11: crisp front-top bevel of wooden frame
    c.set(2, 11, wood[3])
    c.hline(3, 5, 11, cedar[6])
    c.hline(6, 8, 11, cedar[5])
    c.hline(9, 10, 11, wood[5])
    c.set(11, 11, wood[2])
    c.set(4, 11, cha[4])
    c.set(9, 11, cha[3])
    # y=12: front upper rail face
    c.set(2, 12, wood[2])
    c.hline(3, 7, 12, wood[4])
    c.hline(8, 10, 12, wood[3])
    c.set(11, 12, dw[2])

    # --- Warm Dark Wood Front Stiles & Legs (y=13..29) ---
    # Left stile & front-left leg (x=2..3)
    c.vline(2, 13, 21, wood[2])
    c.vline(2, 22, 28, wood[1])
    c.set(2, 29, dw[0])
    c.vline(3, 13, 18, cedar[4])
    c.vline(3, 19, 24, wood[5])
    c.vline(3, 25, 28, wood[4])
    c.set(3, 29, dw[1])
    # Subtle wood grain ticks
    c.set(3, 16, wood[4])
    c.set(3, 22, wood[3])

    # Right front stile & front-right leg (x=10..11)
    c.vline(10, 13, 17, wood[4])
    c.vline(10, 18, 25, wood[3])
    c.vline(10, 26, 28, wood[2])
    c.set(10, 29, dw[1])
    c.vline(11, 13, 23, dw[2])
    c.vline(11, 24, 28, dw[1])
    c.set(11, 29, dw[0])

    # --- Protruding Bottom Chalk Tray Ledge & Apron (y=24..25, x=2..11) ---
    c.hline(3, 6, 24, cedar[5])
    c.hline(7, 9, 24, wood[5])
    c.set(10, 24, wood[3])
    # Tiny white & pink chalk sticks resting on the ledge!
    c.set(7, 24, white[6])
    c.set(8, 24, cream[5])
    c.set(9, 24, pnk[4])
    # Shaded bottom apron rail y=25
    c.set(2, 25, wood[1])
    c.hline(3, 6, 25, wood[2])
    c.hline(7, 10, 25, dw[2])
    c.set(11, 25, dw[1])

    # --- Dark Slate Chalkboard Panel (x=4..9, y=13..23) ---
    for y in range(13, 24):
        for x in range(4, 10):
            if y == 13:
                c.set(x, y, kuro[0])  # recessed top frame shadow
            elif x == 4:
                c.set(x, y, midori[0])  # recessed left slate shadow
            else:
                # Subtle dark green-charcoal slate texture
                col = midori[1] if ((x + y) % 3 == 0 and y > 16) else kuro[1]
                if x >= 8 and y >= 20:
                    col = kuro[2]
                c.set(x, y, col)

    # --- Warm Chalk Art: Steaming Coffee Cup + Menu Lines ---
    # Rising chalk steam wisps (y=14..15)
    c.set(6, 14, cream[5])
    c.set(8, 14, cream[3])
    c.set(5, 15, cream[4])
    c.set(7, 15, cream[5])
    # Chalk coffee cup & handle (y=16..18)
    c.set(5, 16, white[6]); c.set(6, 16, cream[6]); c.set(7, 16, cream[5])
    c.set(5, 17, cream[6]); c.set(6, 17, cha[5]);   c.set(7, 17, cream[4]); c.set(8, 17, cream[4])
    c.set(5, 18, cream[5]); c.set(6, 18, cream[4]); c.set(7, 18, cream[3])
    # Chalk saucer (y=19)
    c.set(4, 19, cream[3])
    c.set(5, 19, cream[5])
    c.set(6, 19, cream[6])
    c.set(7, 19, cream[5])
    c.set(8, 19, cream[3])
    # Warm chalk menu lines & price accents (y=21..22)
    c.set(5, 21, yel[4]); c.set(6, 21, cream[5]); c.set(7, 21, cream[4]); c.set(8, 21, org[4])
    c.set(5, 22, yel[3]); c.set(6, 22, cream[4]); c.set(7, 22, cream[3]); c.set(8, 22, yel[4])

    return c.save("mc-ogv2-prop-board-a-b.png")


# =============================================================================
# 2. mc-ogv2-prop-board-a-c.png (16x32, 1x2)
#    Bakery/bistro cream-and-amber illuminated standing poster board
# =============================================================================
def gen_board_a_c() -> Path:
    c = Canvas(16, 32)
    steel, kuro, cw = R["steel"], R["kuro"], R["coolwhite"]
    cream, white = R["cream"], R["white"]
    yel, org, red, cha = R["yellow"], R["orange"], R["red"], R["cha"]

    # --- Ground contact shadow ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 27 and x < 10:
                continue
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 12)
            c.shadow(x, y, inner=inner)
    c.shadow(14, 26, inner=False)
    c.shadow(13, 26, inner=True)

    # --- Rear-left steel leg peeking in lower gap ---
    c.set(4, 26, steel[2])
    c.set(4, 27, kuro[1])
    c.shadow(5, 27, inner=True)

    # --- Rear-right slim steel A-frame strut & scissor hinge (x=12..13, y=11..26) ---
    c.vline(12, 11, 18, steel[2])
    c.set(12, 19, steel[1]); c.set(13, 19, steel[2])
    c.set(12, 20, steel[5])  # metallic folding spreader bar glint
    c.set(13, 20, steel[3])
    c.set(12, 21, kuro[1]);  c.set(13, 21, steel[2])
    c.set(13, 22, steel[2])
    c.set(13, 23, steel[2])
    c.set(13, 24, steel[1])
    c.set(13, 25, kuro[1])
    c.set(13, 26, kuro[0])   # rear rubber foot tip

    # --- 3/4 Top Brushed-Steel Light Hood & Hinge Cap (y=9..12, x=2..12) ---
    c.hline(3, 7, 9, steel[3])
    c.hline(8, 11, 9, steel[2])
    # y=10: sunlit brushed-steel top hood plane
    c.set(2, 10, steel[3])
    c.set(3, 10, cw[5]); c.set(4, 10, cw[5])
    c.hline(5, 7, 10, steel[6])
    c.hline(8, 10, 10, steel[5])
    c.set(11, 10, steel[3])
    c.set(12, 10, steel[1])
    # y=11: crisp front hood visor bevel
    c.set(2, 11, steel[4])
    c.hline(3, 6, 11, steel[6])
    c.hline(7, 10, 11, steel[5])
    c.set(11, 11, steel[2])
    # y=12: warm integrated LED lightbar under hood
    c.set(2, 12, steel[3])
    c.set(3, 12, yel[5]); c.set(4, 12, cream[6]); c.set(5, 12, yel[5]); c.set(6, 12, cream[6])
    c.set(7, 12, yel[5]); c.set(8, 12, yel[5]);   c.set(9, 12, org[5]); c.set(10, 12, yel[4])
    c.set(11, 12, steel[2])

    # --- Slim Steel Front Frame & Legs (y=13..29) ---
    # Left slim steel stile (x=2) + sturdy steel foot (x=2..3, y=26..29)
    c.vline(2, 13, 19, steel[4])
    c.vline(2, 20, 25, steel[3])
    c.set(2, 14, steel[5])
    c.set(2, 26, steel[3]); c.set(3, 26, steel[4])
    c.set(2, 27, steel[2]); c.set(3, 27, steel[4])
    c.set(2, 28, steel[1]); c.set(3, 28, steel[3])
    c.set(2, 29, kuro[0]);  c.set(3, 29, kuro[1])

    # Right slim steel stile (x=11) + front-right steel foot (x=10..11, y=26..29)
    c.vline(11, 13, 20, steel[3])
    c.vline(11, 21, 25, steel[2])
    c.set(10, 26, steel[3]); c.set(11, 26, steel[2])
    c.set(10, 27, steel[3]); c.set(11, 27, steel[1])
    c.set(10, 28, steel[2]); c.set(11, 28, kuro[1])
    c.set(10, 29, kuro[1]);  c.set(11, 29, kuro[0])

    # Bottom brushed-steel snap-rail y=25, x=2..11
    c.set(2, 25, steel[2])
    c.hline(3, 7, 25, steel[5])
    c.hline(8, 10, 25, steel[4])
    c.set(11, 25, steel[1])

    # --- Illuminated Cream & Golden-Amber Bakery/Bistro Poster (x=3..10, y=13..24) ---
    # Golden-amber illuminated header band (y=13..15)
    c.hline(3, 6, 13, yel[5])
    c.hline(7, 9, 13, yel[4])
    c.set(10, 13, org[4])
    c.hline(3, 10, 14, org[4])
    c.set(10, 14, org[3])
    # Crisp cream bistro header glyphs on amber band
    for gx, gc in [(4, cream[6]), (6, cream[6]), (7, cream[5]), (9, cream[6])]:
        c.set(gx, 14, gc)
    c.hline(3, 7, 15, yel[3])
    c.hline(8, 10, 15, org[3])

    # Bright backlit cream poster body (y=16..24, x=3..10)
    for y in range(16, 25):
        for x in range(3, 11):
            if x + y <= 24:
                col = cream[6]
            elif x == 10 or y == 24:
                col = cream[4]
            else:
                col = cream[5]
            c.set(x, y, col)

    # Artisan golden croissant & berry tart illustration (y=17..20, x=4..9)
    c.set(5, 17, org[4]); c.set(6, 17, yel[5]); c.set(7, 17, org[4]); c.set(8, 17, org[3])
    c.set(4, 18, org[4]); c.set(5, 18, yel[4]); c.set(6, 18, org[3]); c.set(7, 18, yel[4]); c.set(8, 18, org[3]); c.set(9, 18, cha[4])
    c.set(4, 19, cha[5]); c.set(5, 19, org[2]); c.set(6, 19, red[3]); c.set(7, 19, white[6]); c.set(8, 19, org[2]); c.set(9, 19, cha[3])

    # Clean bistro menu typography & warm amber badge (y=21..23)
    c.set(4, 21, cha[3]); c.set(5, 21, cha[4]); c.set(6, 21, cha[3]); c.set(8, 21, org[4]); c.set(9, 21, yel[4])
    c.set(4, 22, cream[2]); c.set(5, 22, cream[3]); c.set(6, 22, cream[2]); c.set(8, 22, org[3]); c.set(9, 22, org[4])
    c.set(4, 23, cream[3]); c.set(5, 23, cream[2]); c.set(7, 23, cream[3])

    return c.save("mc-ogv2-prop-board-a-c.png")


# =============================================================================
# 3. mc-ogv2-prop-board-b-b.png (16x32, 1x2)
#    Clinic/pharmacy cool-teal & white sleek standing signboard
# =============================================================================
def gen_board_b_b() -> Path:
    c = Canvas(16, 32)
    steel, cw, white, asp = R["steel"], R["coolwhite"], R["white"], R["asphalt"]
    teal, blue = R["teal"], R["blue"]

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 13)
            c.shadow(x, y, inner=inner)
    c.shadow(14, 27, inner=False)

    # --- Rounded Brushed-Aluminum 3/4 Top Hood (y=8..10, x=2..12) ---
    c.hline(4, 7, 8, steel[3])
    c.hline(8, 10, 8, steel[2])
    # y=9: sunlit 3/4 rounded aluminum top deck
    c.set(3, 9, steel[3])
    c.hline(4, 6, 9, cw[5])
    c.hline(7, 9, 9, steel[6])
    c.set(10, 9, steel[4])
    c.set(11, 9, steel[2])
    # y=10: rounded front-top aluminum bezel + 3/4 right casing edge
    c.set(2, 10, steel[4])
    c.set(3, 10, white[6])
    c.hline(4, 6, 10, cw[5])
    c.hline(7, 9, 10, steel[6])
    c.set(10, 10, steel[5])
    c.set(11, 10, steel[3])
    c.set(12, 10, steel[1])

    # --- Rounded Brushed-Aluminum Side Bezels & 3/4 Casing Depth (y=11..24, x=2..12) ---
    c.vline(2, 11, 16, steel[5])
    c.vline(2, 17, 22, steel[4])
    c.set(2, 23, steel[3])
    c.vline(11, 11, 17, steel[4])
    c.vline(11, 18, 23, steel[3])
    # 3/4 right side casing depth (x=12)
    c.vline(12, 11, 18, steel[2])
    c.vline(12, 19, 23, steel[1])
    c.set(12, 16, steel[0])  # clean casing panel seam
    # Bottom rounded aluminum bezel y=24
    c.set(2, 24, steel[3])
    c.hline(3, 7, 24, steel[6])
    c.hline(8, 10, 24, steel[5])
    c.set(11, 24, steel[3])
    c.set(12, 24, steel[1])

    # --- Cool-Teal & Crisp White Clinic/Pharmacy Panel (x=3..10, y=11..23) ---
    # Upper cool-teal field (y=11..19)
    for y in range(11, 20):
        for x in range(3, 11):
            if y == 11:
                col = teal[1] if x >= 7 else teal[2]
            elif x + y <= 19:
                col = teal[4]
            elif x >= 9 or y >= 18:
                col = teal[2]
            else:
                col = teal[3]
            c.set(x, y, col)

    # Subtle drop shadow for embossed 6x6 medical cross
    c.hline(4, 5, 17, teal[1])
    c.hline(8, 9, 17, teal[1])
    c.hline(6, 7, 19, teal[1])
    c.vline(10, 15, 16, teal[1])
    c.set(8, 13, teal[2]); c.set(8, 14, teal[2])

    # Bold 6x6 White Medical Cross (x=4..9, y=13..18, 2px arms)
    for y in range(13, 19):
        for x in range(4, 10):
            in_vert = (6 <= x <= 7)
            in_horz = (15 <= y <= 16)
            if in_vert or in_horz:
                if x <= 6 and y <= 15:
                    col = white[6]
                elif x == 9 or y == 18:
                    col = cw[4]
                else:
                    col = cw[5]
                c.set(x, y, col)

    # Mint-teal divider stripe (y=20)
    c.hline(3, 7, 20, teal[5])
    c.hline(8, 10, 20, teal[4])

    # Crisp white clinic info footer (y=21..23, x=3..10)
    for y in range(21, 24):
        for x in range(3, 11):
            c.set(x, y, white[6] if (x < 8 and y < 23) else cw[5])
    # Clean pharmacy/clinic hours & directional pixels
    c.set(4, 21, teal[2]); c.set(5, 21, teal[2]); c.set(6, 21, teal[3]); c.set(8, 21, blue[3]); c.set(9, 21, teal[3])
    c.set(4, 22, cw[2]);   c.set(5, 22, cw[2]);   c.set(8, 22, teal[2]); c.set(9, 22, teal[2])

    # --- Weighted 3/4 Brushed-Metal Pedestal Base (y=25..29, x=1..13) ---
    # Twin aluminum neck struts (y=25)
    c.set(4, 25, steel[5]); c.set(5, 25, steel[3])
    c.set(6, 25, steel[1]); c.set(7, 25, steel[1])
    c.set(8, 25, steel[4]); c.set(9, 25, steel[2])
    c.set(10, 25, steel[1])
    # Wide 3/4 weighted metal top deck (y=26..27)
    c.set(2, 26, steel[3])
    c.hline(3, 7, 26, steel[5])
    c.hline(8, 11, 26, steel[4])
    c.set(12, 26, steel[2])
    c.set(3, 26, steel[2])   # hex anchor bolt left
    c.set(11, 26, steel[2])  # hex anchor bolt right

    c.set(1, 27, steel[3])
    c.hline(2, 6, 27, cw[5])
    c.hline(7, 10, 27, steel[5])
    c.set(11, 27, steel[4])
    c.set(12, 27, steel[3])
    c.set(13, 27, steel[1])
    # Vertical front riser of weighted steel base (y=28)
    c.set(1, 28, steel[1])
    c.hline(2, 7, 28, steel[3])
    c.hline(8, 11, 28, steel[2])
    c.set(12, 28, steel[1])
    c.set(13, 28, steel[0])
    # Dark rubberized floor gasket (y=29)
    c.hline(2, 8, 29, asp[0])
    c.hline(9, 12, 29, steel[0])

    return c.save("mc-ogv2-prop-board-b-b.png")


# =============================================================================
# 4. mc-ogv2-prop-board-b-c.png (16x32, 1x2)
#    Modern urban indigo/sky-blue shop standing display board
# =============================================================================
def gen_board_b_c() -> Path:
    c = Canvas(16, 32)
    kuro, steel = R["kuro"], R["steel"]
    navy, blue, glass = R["navy"], R["blue"], R["glass"]
    white, cw, yel = R["white"], R["coolwhite"], R["yellow"]

    # --- Ground contact shadow ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 13)
            c.shadow(x, y, inner=inner)
    c.shadow(14, 27, inner=False)

    # --- 3/4 Top Anodized Gunmetal Cap (y=7..10, x=2..12) ---
    c.hline(3, 7, 7, kuro[2])
    c.hline(8, 11, 7, kuro[1])
    # y=8: 3/4 top cap deck
    c.set(2, 8, kuro[2])
    c.hline(3, 6, 8, kuro[6])
    c.hline(7, 9, 8, kuro[5])
    c.hline(10, 11, 8, kuro[3])
    c.set(12, 8, kuro[1])
    # y=9: sunlit front-top cap lip
    c.set(2, 9, kuro[3])
    c.hline(3, 5, 9, steel[6])
    c.hline(6, 10, 9, kuro[5])
    c.set(11, 9, kuro[2])
    c.set(12, 9, kuro[1])
    # y=10: upper recessed gunmetal collar
    c.set(2, 10, kuro[3])
    c.hline(3, 10, 10, kuro[2])
    c.set(11, 10, kuro[1])
    c.set(12, 10, kuro[0])

    # --- Slim Gunmetal Frame & 3/4 Side Return (y=11..24, x=2..12) ---
    c.vline(2, 11, 16, kuro[4])
    c.vline(2, 17, 22, kuro[3])
    c.vline(2, 23, 24, kuro[2])
    c.vline(11, 11, 17, kuro[3])
    c.vline(11, 18, 24, kuro[2])
    # 3/4 right side casing depth (x=12)
    c.vline(12, 11, 19, kuro[1])
    c.vline(12, 20, 24, kuro[0])
    c.set(12, 12, glass[5])  # subtle side indicator LED dot
    c.set(12, 18, kuro[2])
    # Lower gunmetal frame lip (y=24)
    c.hline(3, 7, 24, kuro[5])
    c.hline(8, 10, 24, kuro[4])

    # --- Illuminated Indigo / Sky-Blue Poster Graphic (x=3..10, y=11..23) ---
    # Deep urban indigo header band (y=11..13)
    for y in range(11, 14):
        for x in range(3, 11):
            c.set(x, y, navy[1] if (y == 11 or x >= 8) else navy[2])
    c.set(4, 12, white[6]); c.set(5, 12, glass[6]); c.set(6, 12, blue[5]); c.set(9, 12, yel[5])

    # Luminous sky-blue & azure poster field (y=14..19)
    for y in range(14, 20):
        for x in range(3, 11):
            if y <= 15 and x <= 6:
                col = glass[5]
            elif y >= 18 or x >= 9:
                col = blue[3]
            else:
                col = blue[4] if ((x + y) % 2 == 0) else blue[5]
            c.set(x, y, col)

    # Stylized modern indigo/white diamond-wave graphic centerpiece (x=5..8, y=15..18)
    c.set(6, 15, white[6]); c.set(7, 15, cw[5])
    c.set(5, 16, white[6]); c.set(6, 16, navy[3]); c.set(7, 16, navy[2]); c.set(8, 16, blue[5])
    c.set(5, 17, cw[5]);    c.set(6, 17, navy[2]); c.set(7, 17, navy[1]); c.set(8, 17, navy[3])
    c.set(6, 18, blue[2]);  c.set(7, 18, navy[2])

    # Deep indigo footer band (y=20..23)
    c.hline(3, 10, 20, blue[2])
    for y in range(21, 24):
        for x in range(3, 11):
            c.set(x, y, navy[2] if (x < 7 and y < 23) else navy[1])
    c.set(4, 21, glass[6]); c.set(5, 21, blue[5]); c.set(6, 21, blue[4]); c.set(8, 21, yel[4])
    c.set(4, 22, blue[4]);  c.set(5, 22, navy[4]); c.set(7, 22, blue[4]); c.set(8, 22, blue[3])

    # Subtle diagonal tempered-glass specular streak across panel
    for gx, gy, gcol in [
        (3, 16, glass[6]),
        (4, 15, white[6]),
        (5, 14, white[6]),
        (6, 13, navy[4]),
        (7, 12, navy[5]),
        (7, 19, glass[5]),
        (8, 18, glass[6]),
        (9, 17, white[6]),
        (10, 16, glass[5]),
    ]:
        c.set(gx, gy, gcol)

    # --- Weighted 3/4 Gunmetal T-Pedestal Base (y=25..29, x=1..13) ---
    c.hline(4, 6, 25, kuro[3])
    c.hline(7, 9, 25, kuro[2])
    c.set(10, 25, kuro[1])
    # 3/4 top deck of stepped base (y=26..27)
    c.set(2, 26, kuro[3])
    c.hline(3, 7, 26, kuro[5])
    c.hline(8, 11, 26, kuro[4])
    c.set(12, 26, kuro[2])

    c.set(1, 27, kuro[3])
    c.hline(2, 6, 27, steel[5])
    c.hline(7, 10, 27, kuro[5])
    c.set(11, 27, kuro[3])
    c.set(12, 27, kuro[2])
    c.set(13, 27, kuro[1])
    # Vertical front edge of base (y=28) & contact rim (y=29)
    c.set(1, 28, kuro[1])
    c.hline(2, 6, 28, kuro[2])
    c.hline(7, 11, 28, kuro[1])
    c.hline(12, 13, 28, kuro[0])
    c.hline(2, 12, 29, kuro[0])

    return c.save("mc-ogv2-prop-board-b-c.png")


# =============================================================================
# 5. mc-ogv2-prop-signboard-a.png (16x32, 1x2)
#    Tokyo street vertical glowing light-box standing sign
# =============================================================================
def gen_signboard_a() -> Path:
    c = Canvas(16, 32)
    kuro, steel, conc = R["kuro"], R["steel"], R["concrete"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    # --- Ground contact shadow under wheeled H-base ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 27 and x < 11:
                continue
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 12)
            c.shadow(x, y, inner=inner)

    # --- 3/4 Top Dark-Steel Weather Hood (y=5..8, x=3..12) ---
    c.hline(4, 7, 5, kuro[2])
    c.hline(8, 11, 5, kuro[1])
    # y=6: sunlit 3/4 top steel roof plate
    c.set(3, 6, kuro[3])
    c.hline(4, 6, 6, steel[6])
    c.hline(7, 9, 6, kuro[5])
    c.hline(10, 11, 6, kuro[4])
    c.set(12, 6, kuro[2])
    # y=7: front-top steel cap lip
    c.set(3, 7, kuro[4])
    c.hline(4, 6, 7, white[5])
    c.hline(7, 10, 7, steel[4])
    c.set(11, 7, kuro[2])
    c.set(12, 7, kuro[1])
    # y=8: dark steel upper collar
    c.set(3, 8, kuro[2])
    c.hline(4, 10, 8, kuro[1])
    c.hline(11, 12, 8, kuro[0])

    # --- Vertical Glowing White Acrylic Box & Dark Steel Frame (y=9..23, x=3..12) ---
    c.vline(3, 9, 15, kuro[3])
    c.vline(3, 16, 22, kuro[2])
    c.vline(10, 9, 16, kuro[2])   # front-right dark steel corner mullion
    c.vline(10, 17, 22, kuro[1])
    # 3/4 shaded glowing acrylic side cheek (x=11) + rear steel channel (x=12)
    c.vline(11, 9, 15, cw[4])
    c.vline(11, 16, 22, cw[3])
    c.set(11, 11, red[2])         # side wrap of red graphic band!
    c.set(11, 12, red[2])
    c.set(11, 21, org[3])
    c.vline(12, 9, 16, kuro[1])
    c.vline(12, 17, 22, kuro[0])

    # Glowing white acrylic front panel (x=4..9, y=9..22)
    for y in range(9, 23):
        for x in range(4, 10):
            if y <= 14 and x <= 7:
                col = white[6]
            elif (x + y) % 3 == 0:
                col = cream[6]
            else:
                col = white[6] if x < 8 else white[5]
            c.set(x, y, col)

    # Vibrant red/orange vertical izakaya/ramen stripe along left acrylic edge (x=4, y=10..21)
    for y in range(10, 22):
        c.set(4, y, org[4] if (y % 3 == 0) else (red[4] if y < 16 else red[3]))

    # Top Red/Orange Steaming Ramen / Lantern Emblem (x=5..9, y=10..13)
    c.set(6, 10, org[4]); c.set(7, 10, red[4]); c.set(8, 10, org[4])
    c.set(5, 11, red[4]); c.set(6, 11, yel[5]); c.set(7, 11, white[6]); c.set(8, 11, yel[4]); c.set(9, 11, red[3])
    c.set(5, 12, red[3]); c.set(6, 12, red[4]); c.set(7, 12, org[4]);   c.set(8, 12, red[3]); c.set(9, 12, red[2])
    c.set(6, 13, red[2]); c.set(7, 13, red[3]); c.set(8, 13, red[2])

    # Crisp vertical Japanese shop lettering strokes (x=6..8, y=15..20)
    c.set(6, 15, kuro[1]); c.set(7, 15, kuro[1]); c.set(8, 15, kuro[2])
    c.set(7, 16, kuro[1])
    c.set(6, 17, kuro[2]); c.set(8, 17, kuro[1])
    c.set(6, 18, kuro[1]); c.set(7, 18, red[3]);  c.set(8, 18, kuro[2])
    c.set(7, 19, kuro[1]); c.set(8, 19, kuro[2])
    c.set(6, 20, kuro[2]); c.set(7, 20, kuro[1])

    # Bottom red/orange graphic stripe (y=21, x=4..9)
    c.set(4, 21, org[4]); c.set(5, 21, red[4]); c.set(6, 21, red[3])
    c.set(7, 21, org[4]); c.set(8, 21, red[3]); c.set(9, 21, red[2])

    # Lower dark-steel box collar (y=23..24, x=3..12)
    c.set(3, 23, kuro[3])
    c.hline(4, 8, 23, steel[4])
    c.hline(9, 10, 23, kuro[3])
    c.set(11, 23, kuro[2])
    c.set(12, 23, kuro[0])
    c.hline(4, 11, 24, kuro[1])

    # --- Wheeled 3/4 Steel H-Base & Ballast Block (y=25..29, x=1..13) ---
    # Vertical leg brackets (x=4..5 & x=9..10) + concrete ballast block in center (x=6..8)
    c.set(4, 25, steel[5]); c.set(5, 25, kuro[3])
    c.hline(6, 8, 25, conc[4])   # sunlit top of street ballast weight block
    c.set(9, 25, steel[4]); c.set(10, 25, kuro[2])
    c.set(12, 25, steel[4])      # rear-right stabilizer end

    # 3/4 receding stabilizer runners & crossbar (y=26..27)
    c.set(2, 26, steel[4]); c.set(3, 26, steel[5]); c.set(4, 26, steel[5]); c.set(5, 26, kuro[4])
    c.hline(6, 8, 26, conc[2])
    c.set(9, 26, steel[4]); c.set(10, 26, kuro[3]); c.set(11, 26, steel[4]); c.set(12, 26, steel[3])

    c.set(3, 27, steel[6]); c.hline(4, 9, 27, steel[4]); c.set(10, 27, steel[5]); c.set(11, 27, steel[3])
    c.set(4, 27, steel[5]); c.set(9, 27, kuro[3])

    # 4 Caster Wheels in 3/4 perspective (rear y=26..27, front y=28..29 with orange wheel locks)
    c.set(1, 27, kuro[2]); c.set(2, 27, kuro[1])                 # rear-left caster
    c.set(12, 27, kuro[1]); c.set(13, 26, steel[3]); c.set(13, 27, kuro[0])  # rear-right caster
    c.set(2, 28, org[4]);  c.set(3, 28, steel[5])                # front-left caster + lock tab
    c.set(2, 29, kuro[1]); c.set(3, 29, kuro[0])
    c.set(10, 28, org[3]); c.set(11, 28, steel[4])               # front-right caster + lock tab
    c.set(10, 29, kuro[1]); c.set(11, 29, kuro[0])

    return c.save("mc-ogv2-prop-signboard-a.png")


# =============================================================================
# 6. mc-ogv2-prop-signboard-b.png (16x32, 1x2)
#    Warm vintage wood-framed restaurant menu stand
# =============================================================================
def gen_signboard_b() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari = R["cream"], R["kinari"]
    red, maple, yel, org = R["red"], R["maple"], R["yellow"], R["orange"]

    # --- Grounded contact shadow under twin sled runners ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 27 and x < 10:
                continue
            if y == 30 and (x < 3 or x > 13):
                continue
            inner = (y <= 29 and 3 <= x <= 12)
            c.shadow(x, y, inner=inner)

    # --- Overhanging 3/4 Pitched Mini-Eave Roof Cap (y=6..10, x=1..14) ---
    # y=6: dark timber & copper ridge beam
    c.set(3, 6, yel[4])
    c.hline(4, 8, 6, wood[2])
    c.hline(9, 11, 6, wood[1])
    c.set(12, 6, yel[2])
    # y=7: sunlit upper cedar shingle course
    c.set(2, 7, wood[2])
    c.hline(3, 7, 7, cedar[6])
    c.hline(8, 11, 7, cedar[4])
    c.set(12, 7, wood[3])
    c.set(13, 7, dw[1])
    c.set(5, 7, wood[3]); c.set(9, 7, wood[3])  # shingle seams
    # y=8: mid cedar shingle course
    c.set(2, 8, wood[3])
    c.hline(3, 7, 8, cedar[5])
    c.hline(8, 11, 8, wood[5])
    c.set(12, 8, wood[2])
    c.set(13, 8, dw[1])
    c.set(4, 8, wood[2]); c.set(7, 8, wood[3]); c.set(10, 8, wood[2])
    # y=9: wide overhanging lower eave course
    c.set(1, 9, wood[2])
    c.hline(2, 5, 9, cedar[6])
    c.hline(6, 9, 9, cedar[5])
    c.hline(10, 12, 9, wood[4])
    c.set(13, 9, wood[2])
    c.set(14, 9, dw[0])
    # y=10: eave fascia & protruding cedar rafter dentils
    c.set(1, 10, wood[1])
    for rx in range(2, 13):
        if rx % 2 == 0:
            c.set(rx, 10, cedar[5] if rx < 9 else wood[4])
        else:
            c.set(rx, 10, wood[2])
    c.set(13, 10, dw[1])
    c.set(14, 10, dw[0])

    # --- Vintage Wood Menu Cabinet + 3/4 Right Side Wall (y=11..23, x=2..13) ---
    # y=11: deep under-eave cast shadow + tiny warm brass downlight
    c.set(2, 11, dw[1])
    c.hline(3, 13, 11, dw[0])
    c.set(6, 11, yel[5])
    c.set(7, 11, org[4])

    # Left wood cabinet stile (x=2..3)
    c.vline(2, 12, 18, wood[2])
    c.vline(2, 19, 21, wood[1])
    c.vline(3, 12, 17, cha[5])
    c.vline(3, 18, 21, wood[4])

    # Right front cabinet stile (x=10..11) + 3/4 right wooden side wall (x=12..13)
    c.vline(10, 12, 17, cha[4])
    c.vline(10, 18, 21, wood[3])
    c.vline(11, 12, 18, wood[2])
    c.vline(11, 19, 21, dw[2])
    c.vline(12, 12, 17, wood[2])
    c.vline(12, 18, 21, dw[3])
    c.vline(13, 12, 18, dw[1])
    c.vline(13, 19, 21, dw[0])

    # --- Warm Cream Paper Menu Sheet + Crimson Stamp Accent (x=4..9, y=12..21) ---
    for y in range(12, 22):
        for x in range(4, 10):
            if y == 12:
                col = cream[6] if (5 <= x <= 8) else cream[4]
            elif x + y <= 21:
                col = cream[6]
            elif x == 9 or y == 21:
                col = kinari[4]
            else:
                col = cream[5]
            c.set(x, y, col)
    c.set(6, 12, yel[5])  # warm pool of lamp light on top of menu paper

    # Vintage restaurant calligraphy header (y=13..14)
    c.set(5, 13, wood[2]); c.set(6, 13, dw[2]);    c.set(7, 13, wood[2]); c.set(8, 13, cha[3])
    c.set(5, 14, cha[4]);  c.set(6, 14, cream[3]); c.set(7, 14, cha[4]);  c.set(8, 14, cream[3])
    # Golden-brown divider rule (y=15)
    c.set(5, 15, cha[5]); c.set(6, 15, cha[6]); c.set(7, 15, cha[5]); c.set(8, 15, cha[4])
    # Menu course lines (y=16..20)
    c.set(5, 16, wood[3]);  c.set(6, 16, wood[2]);  c.set(7, 16, cha[4]);  c.set(8, 16, cream[3])
    c.set(5, 17, cream[2]); c.set(6, 17, wood[3]);  c.set(7, 17, cream[2])
    c.set(5, 18, wood[3]);  c.set(6, 18, cha[4]);   c.set(8, 18, cream[2])
    c.set(5, 19, cream[2]); c.set(5, 20, wood[3])

    # Crisp 2x2 Crimson Hanko Stamp Accent (x=7..8, y=19..20)
    c.set(7, 19, red[4]); c.set(8, 19, red[3])
    c.set(7, 20, red[3]); c.set(8, 20, maple[3])

    # --- Protruding Wooden Cabinet Sill & Apron (y=22..23, x=2..13) ---
    c.set(2, 22, wood[3])
    c.hline(3, 7, 22, cedar[6])
    c.hline(8, 10, 22, cedar[5])
    c.set(11, 22, wood[4])
    c.set(12, 22, wood[3])
    c.set(13, 22, dw[1])

    c.set(2, 23, wood[1])
    c.hline(3, 9, 23, wood[2])
    c.hline(10, 12, 23, dw[2])
    c.set(13, 23, dw[0])

    # --- Grounded 3/4 Twin-Post & Sled-Runner Base (y=24..29, x=2..12) ---
    # Left upright post (x=3..4) & sled foot (x=2..5, y=27..29)
    c.vline(3, 24, 27, cedar[4])
    c.vline(4, 24, 27, wood[3])
    c.set(5, 27, wood[2])
    c.set(2, 28, cedar[5]); c.set(3, 28, wood[4]); c.set(4, 28, wood[3])
    c.set(2, 29, dw[0]);    c.set(3, 29, dw[1]);   c.set(4, 29, dw[0])

    # Mortised horizontal cross-stretcher bar (x=5..8, y=26..27)
    c.set(5, 26, cedar[5]); c.set(6, 26, cedar[4]); c.set(7, 26, wood[4]); c.set(8, 26, wood[3])
    c.set(5, 27, wood[2]);  c.set(6, 27, wood[1]);  c.set(7, 27, dw[2]);   c.set(8, 27, dw[1])

    # Right upright post (x=9..10) & 3/4 receding sled runner (x=8..12, y=26..29)
    c.vline(9, 24, 27, wood[4])
    c.vline(10, 24, 27, wood[2])
    c.set(12, 26, wood[3])
    c.set(11, 27, wood[3]); c.set(12, 27, dw[1])
    c.set(8, 28, cedar[4]); c.set(9, 28, wood[4]); c.set(10, 28, wood[2]); c.set(11, 28, dw[0])
    c.hline(8, 10, 29, dw[0])

    return c.save("mc-ogv2-prop-signboard-b.png")


def main() -> None:
    outputs = [
        gen_board_a_b(),
        gen_board_a_c(),
        gen_board_b_b(),
        gen_board_b_c(),
        gen_signboard_a(),
        gen_signboard_b(),
    ]
    for p in outputs:
        print(f"Generated: {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
