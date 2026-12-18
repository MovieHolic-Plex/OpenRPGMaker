#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b04_construction_1.

Generates 6 Gold-standard 3/4 top-down RPG `modern-city` street construction objects:
  1. mc-ogv2-prop-barrier-a.png (32x16, 2x1) - Japanese street A-frame hazard barricade + amber beacon
  2. mc-ogv2-prop-barrier-b.png (32x16, 2x1) - Red-and-white reflective beam on galvanized steel pipe stand
  3. mc-ogv2-prop-cone-a.png    (16x16, 1x1) - Vermilion road safety cone with double white reflective bands
  4. mc-ogv2-prop-cone-b.png    (16x16, 1x1) - Staggered pair of Japanese road cones with weighted bases
  5. mc-ogv2-prop-fence-a.png   (16x16, 1x1) - Modular yellow-and-silver tubular street guard-fence (tiles X)
  6. mc-ogv2-prop-fence-b.png   (16x16, 1x1) - White/silver pedestrian fence with dark-blue/teal cap (tiles X)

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
# 1. mc-ogv2-prop-barrier-a.png (32x16, 2x1)
#    Japanese A-frame hazard barricade + tubular steel legs + amber beacon
# =============================================================================
def gen_barrier_a() -> Path:
    c = Canvas(32, 16)
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    steel = R["steel"]
    kuro = R["kuro"]
    stone = R["stone"]

    # --- Grounded bottom-right contact & cast shadow (y=13..15) ---
    # Left & right A-frame foot shadows + cast plank bar shadow on street
    for x in range(3, 9):
        c.shadow(x, 13, inner=(x <= 7))
    for x in range(25, 31):
        c.shadow(x, 13, inner=(x <= 29))
    for x in range(2, 31):
        c.shadow(x, 14, inner=(3 <= x <= 29))
    for x in range(3, 31):
        c.shadow(x, 15, inner=False)

    # --- Tubular Steel A-Frame Side Stands (3/4 front + stepped rear legs) ---
    # Left A-frame stand (x=2..6, y=3..14)
    # Rear angled leg stepped back 2px in 3/4 depth (x=5..6, y=9..12)
    c.vline(5, 9, 11, steel[3])
    c.vline(6, 9, 11, steel[1])
    c.set(5, 12, kuro[2])
    c.set(6, 12, kuro[0])
    # Horizontal A-frame steel brace (y=11, x=4..6)
    c.set(4, 11, steel[4])
    c.set(5, 11, steel[3])
    # Front tubular steel leg (x=3..4, y=9..13) + weighted dark rubber boot (y=13..14)
    c.vline(2, 10, 13, steel[0])
    c.vline(3, 9, 13, steel[5])
    c.vline(4, 9, 13, steel[2])
    c.set(2, 13, kuro[2]); c.set(3, 13, kuro[3]); c.set(4, 13, kuro[1]); c.set(5, 13, kuro[0])
    c.set(2, 14, kuro[1]); c.set(3, 14, kuro[1]); c.set(4, 14, kuro[0])
    # Top tubular A-frame crown clamp (x=3..5, y=3)
    c.set(3, 3, steel[2]); c.set(4, 3, steel[5]); c.set(5, 3, steel[1])

    # Right A-frame stand (x=25..29, y=3..14)
    # Rear angled leg stepped back in 3/4 depth (x=25..26, y=9..12)
    c.vline(25, 9, 11, steel[3])
    c.vline(26, 9, 11, steel[1])
    c.set(25, 12, kuro[2])
    c.set(26, 12, kuro[0])
    # Horizontal A-frame brace
    c.set(26, 11, steel[3])
    # Front tubular steel leg (x=27..28, y=9..13) + weighted dark rubber boot (y=13..14)
    c.vline(27, 9, 13, steel[4])
    c.vline(28, 9, 13, steel[2])
    c.vline(29, 10, 13, steel[0])
    c.set(26, 13, kuro[2]); c.set(27, 13, kuro[3]); c.set(28, 13, kuro[1]); c.set(29, 13, kuro[0])
    c.set(26, 14, kuro[1]); c.set(27, 14, kuro[0]); c.set(28, 14, kuro[0])
    # Top tubular A-frame crown clamp (x=26..28, y=3)
    c.set(26, 3, steel[2]); c.set(27, 3, steel[4]); c.set(28, 3, steel[0])

    # --- 3/4 Yellow & Dark-Slate Diagonal Hazard Plank (x=1..29, y=4..9) ---
    # Steel channel end-caps at x=1..2 and x=28..29
    c.vline(1, 5, 9, steel[1])
    c.set(1, 4, steel[0])
    c.set(2, 4, steel[2]); c.set(2, 5, steel[6]); c.set(2, 6, steel[5]); c.set(2, 7, steel[4]); c.set(2, 8, steel[3]); c.set(2, 9, steel[1])
    c.set(28, 4, steel[1]); c.set(28, 5, steel[5]); c.set(28, 6, steel[4]); c.set(28, 7, steel[3]); c.set(28, 8, steel[2]); c.set(28, 9, steel[0])
    c.vline(29, 4, 9, steel[0])

    # Wrapping 45-degree yellow & dark-slate hazard stripes across x=3..27
    # Top plane (y=4..5) wraps directly over brow (y=6) and down front face (y=6..9)
    for x in range(3, 28):
        lit_right_drop = 1 if x >= 22 else 0
        top_band = ((x - 3) // 3) % 2
        if top_band == 0:
            # Yellow stripe on 3/4 top edge
            c.set(x, 4, yel[1])
            c.set(x, 5, yel[5] if x < 20 else yel[4])
        else:
            # Dark-slate stripe on 3/4 top edge
            c.set(x, 4, kuro[0])
            c.set(x, 5, kuro[4] if x < 18 else kuro[3])

        for y in range(6, 10):
            s = ((x - 3) + (y - 6)) // 3 % 2
            if y == 9:
                # Underside plank shadow lip
                c.set(x, y, yel[1] if s == 0 else kuro[0])
            elif s == 0:
                # Crisp hazard yellow front face with top-left to bottom-right falloff
                if y == 6:
                    col = yel[5] if x < 12 else yel[4]
                elif y == 7:
                    col = yel[4] if (x < 10 and (x % 3 == 0)) else yel[3 - lit_right_drop]
                else:
                    col = yel[2] if x < 21 else yel[1]
                c.set(x, y, col)
            else:
                # Crisp dark-slate hazard stripe
                if y == 6:
                    col = kuro[3] if x < 20 else kuro[2]
                elif y == 7:
                    col = kuro[2]
                else:
                    col = kuro[1]
                c.set(x, y, col)

    # Subtle metallic bolt rivets at A-frame plank mounts
    c.set(4, 7, steel[5])
    c.set(26, 7, steel[4])

    # --- Rotary Amber Warning Beacon Lamp Mounted on Top (x=14..17, y=0..4) ---
    # Dome cap outline y=0
    c.set(15, 0, org[2])
    c.set(16, 0, red[1])
    # Glowing Fresnel amber dome y=1..2
    c.set(14, 1, org[2]); c.set(15, 1, yel[5]); c.set(16, 1, org[4]); c.set(17, 1, red[1])
    c.set(14, 2, org[3]); c.set(15, 2, yel[4]); c.set(16, 2, org[3]); c.set(17, 2, red[2])
    # Galvanized steel mounting collar y=3..4
    c.set(14, 3, steel[2]); c.set(15, 3, steel[6]); c.set(16, 3, steel[4]); c.set(17, 3, steel[1])
    c.set(14, 4, steel[1]); c.set(15, 4, steel[4]); c.set(16, 4, steel[2]); c.set(17, 4, kuro[1])
    # Cast shadow & warm amber bounce on plank top y=5
    c.set(18, 4, kuro[0])
    c.set(18, 5, kuro[1])
    c.set(13, 5, yel[5])

    return c.save("mc-ogv2-prop-barrier-a.png")


# =============================================================================
# 2. mc-ogv2-prop-barrier-b.png (32x16, 2x1)
#    Red-and-white reflective diagonal stripe beam on galvanized steel pipe stand
# =============================================================================
def gen_barrier_b() -> Path:
    c = Canvas(32, 16)
    red = R["red"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    stone = R["stone"]

    # --- Grounded bottom-right contact & cast shadow (y=12..15) ---
    for x in range(5, 8):
        c.shadow(x, 12, inner=True)
    for x in range(28, 31):
        c.shadow(x, 12, inner=(x < 30))
    for x in range(2, 8):
        c.shadow(x, 13, inner=True)
    for x in range(26, 32):
        c.shadow(x, 13, inner=(x <= 30))
    for x in range(1, 32):
        c.shadow(x, 14, inner=(2 <= x <= 30))
    for x in range(2, 31):
        c.shadow(x, 15, inner=False)

    # --- Galvanized Tubular Steel Pipe Stand + 3/4 Skid Feet ---
    # Lower horizontal galvanized steel tension pipe (y=11, x=5..26) + center strut
    c.hline(5, 18, 11, steel[5])
    c.hline(19, 26, 11, steel[4])
    c.set(8, 11, white[5])  # metallic scuff sheen
    c.set(9, 11, steel[6])
    # Center vertical support pipe coupling beam to lower bar (x=15..16, y=9..12)
    c.vline(15, 9, 12, steel[5])
    c.vline(16, 9, 12, steel[2])
    c.set(15, 12, steel[1]); c.set(16, 12, steel[0])

    # Left vertical galvanized steel pipe stanchion (x=3..4, y=2..13) + 3/4 skid foot
    c.set(3, 2, steel[3]); c.set(4, 2, steel[1])  # rounded pipe cap
    c.set(3, 3, steel[6]); c.set(4, 3, steel[3])
    c.vline(2, 4, 12, steel[1])
    c.vline(3, 4, 13, steel[6])
    c.vline(4, 4, 13, steel[3])
    # Left 3/4 perpendicular tubular skid foot (front-left x=1..2, y=14 -> back-right x=5..6, y=12)
    c.set(5, 12, steel[4]); c.set(6, 12, kuro[1])  # rear foot tip + rubber end plug
    c.set(2, 13, steel[5]); c.set(5, 13, steel[2]); c.set(6, 13, kuro[0])
    c.set(1, 14, kuro[1]); c.set(2, 14, steel[4]); c.set(3, 14, steel[2]); c.set(4, 14, steel[1])

    # Right vertical galvanized steel pipe stanchion (x=27..28, y=2..13) + 3/4 skid foot
    c.set(27, 2, steel[3]); c.set(28, 2, steel[1])
    c.set(27, 3, steel[5]); c.set(28, 3, steel[2])
    c.vline(27, 4, 13, steel[5])
    c.vline(28, 4, 13, steel[2])
    c.vline(29, 4, 12, steel[0])
    # Right 3/4 perpendicular tubular skid foot (front-left x=25..26, y=14 -> back-right x=29..30, y=12)
    c.set(29, 12, steel[4]); c.set(30, 12, kuro[1])
    c.set(26, 13, steel[4]); c.set(29, 13, steel[2]); c.set(30, 13, kuro[0])
    c.set(25, 14, kuro[1]); c.set(26, 14, steel[3]); c.set(27, 14, steel[2]); c.set(28, 14, steel[0])

    # --- Red-and-White Reflective Diagonal Stripe Beam (x=4..27, y=4..9) ---
    # Heavy galvanized pipe clamp collars at x=4 and x=27
    for cx_col, lit_s, shd_s in [(4, steel[6], steel[3]), (27, steel[5], steel[2])]:
        c.set(cx_col, 4, steel[1])
        c.set(cx_col, 5, lit_s)
        c.set(cx_col, 6, shd_s)
        c.set(cx_col, 7, lit_s)
        c.set(cx_col, 8, shd_s)
        c.set(cx_col, 9, steel[0])

    # Reflective red & white diagonal bands across x=5..26
    for x in range(5, 27):
        top_band = ((x - 5) // 3) % 2
        if top_band == 0:
            # Red reflective stripe on 3/4 top thickness
            c.set(x, 4, red[1])
            c.set(x, 5, red[5] if x < 18 else red[4])
        else:
            # White reflective stripe on 3/4 top thickness
            c.set(x, 4, cw[1])
            c.set(x, 5, white[6] if x < 20 else cw[5])

        for y in range(6, 10):
            s = ((x - 5) + (y - 6)) // 3 % 2
            if y == 9:
                c.set(x, y, red[0] if s == 0 else cw[0])
            elif s == 0:
                # Crisp vermilion-red reflective band
                if y == 6:
                    col = red[4] if x < 19 else red[3]
                elif y == 7:
                    col = red[3] if x < 21 else red[2]
                else:
                    col = red[2] if x < 18 else red[1]
                c.set(x, y, col)
            else:
                # High-vis retro-reflective white/silver band
                if y == 6:
                    col = white[6] if x < 19 else white[5]
                elif y == 7:
                    col = white[5] if x < 15 else cw[4]
                else:
                    col = cw[3] if x < 18 else cw[2]
                c.set(x, y, col)

    # Weathered urban roadwork scuff highlights & chipped metal marks
    c.set(10, 7, white[6])
    c.set(11, 8, steel[5])
    c.set(12, 8, stone[3])
    c.set(20, 8, steel[4])
    c.set(21, 7, stone[4])

    return c.save("mc-ogv2-prop-barrier-b.png")


# =============================================================================
# 3. mc-ogv2-prop-cone-a.png (16x16, 1x1)
#    Vermilion/orange road safety cone + double white reflective bands + rubber base
# =============================================================================
def gen_cone_a() -> Path:
    c = Canvas(16, 16)
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    white = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]

    # --- Grounded bottom-right contact shadow (y=12..15) ---
    c.shadow(13, 12, inner=False)
    c.shadow(13, 13, inner=True)
    c.shadow(14, 13, inner=False)
    for x in range(3, 14):
        c.shadow(x, 14, inner=True)
    c.shadow(14, 14, inner=False)
    for x in range(4, 14):
        c.shadow(x, 15, inner=(x <= 11))

    # --- Weighted Dark Rubber Square Base in 3/4 Perspective (x=2..13, y=11..14) ---
    # Back corners peeking behind cone skirt (y=11..12)
    c.set(3, 11, kuro[2]); c.set(12, 11, kuro[1])
    c.set(2, 12, kuro[2]); c.set(3, 12, kuro[4]); c.set(4, 12, kuro[3])
    c.set(11, 12, kuro[2]); c.set(12, 12, kuro[1]); c.set(13, 12, kuro[0])
    # Sunlit front-top rubber bevel (y=13)
    c.set(2, 13, kuro[1]); c.set(3, 13, kuro[3]); c.set(4, 13, kuro[4]); c.set(5, 13, kuro[3])
    c.set(6, 13, kuro[3]); c.set(7, 13, kuro[2]); c.set(8, 13, kuro[2]); c.set(9, 13, kuro[2])
    c.set(10, 13, kuro[1]); c.set(11, 13, kuro[1]); c.set(12, 13, kuro[1]); c.set(13, 13, kuro[0])
    # Front rubber slab thickness (y=14, x=3..12)
    c.hline(3, 12, 14, kuro[0])
    c.set(4, 14, kuro[1]); c.set(5, 14, kuro[1]); c.set(6, 14, kuro[1])

    # --- Tapered 3D Cylindrical Cone Body (y=1..12, centered x=7..8) ---
    # y=1..2: 3/4 elliptical molded top rim
    c.set(6, 1, org[2]); c.set(7, 1, org[5]); c.set(8, 1, org[4]); c.set(9, 1, red[1])
    c.set(6, 2, org[3]); c.set(7, 2, yel[4]); c.set(8, 2, red[3]); c.set(9, 2, red[1])
    # y=3: Upper vermilion-orange neck
    c.set(5, 3, org[2]); c.set(6, 3, org[5]); c.set(7, 3, org[4]); c.set(8, 3, red[3]); c.set(9, 3, red[2]); c.set(10, 3, red[0])

    # y=4..5: Reflective White Band #1 (upper sleeve)
    c.set(5, 4, cw[1]); c.set(6, 4, white[6]); c.set(7, 4, white[6]); c.set(8, 4, cw[4]); c.set(9, 4, cw[2]); c.set(10, 4, cw[0])
    c.set(5, 5, cw[1]); c.set(6, 5, white[5]); c.set(7, 5, white[6]); c.set(8, 5, white[5]); c.set(9, 5, cw[3]); c.set(10, 5, cw[0])

    # y=6: Middle Vermilion-Orange Divider Ring
    c.set(4, 6, org[1]); c.set(5, 6, org[4]); c.set(6, 6, org[5]); c.set(7, 6, red[4])
    c.set(8, 6, red[3]); c.set(9, 6, red[2]); c.set(10, 6, red[1]); c.set(11, 6, red[0])

    # y=7..8: Reflective White Band #2 (lower wider sleeve)
    c.set(4, 7, cw[1]); c.set(5, 7, white[5]); c.set(6, 7, white[6]); c.set(7, 7, white[6])
    c.set(8, 7, cw[4]); c.set(9, 7, cw[3]); c.set(10, 7, cw[1]); c.set(11, 7, cw[0])
    c.set(4, 8, cw[1]); c.set(5, 8, white[4]); c.set(6, 8, white[6]); c.set(7, 8, white[5])
    c.set(8, 8, cw[4]); c.set(9, 8, cw[2]); c.set(10, 8, cw[1]); c.set(11, 8, cw[0])

    # y=9..12: Flaring Vermilion-Orange Lower Skirt curving onto 3/4 rubber base
    c.set(4, 9, org[1]); c.set(5, 9, org[4]); c.set(6, 9, org[5]); c.set(7, 9, red[4])
    c.set(8, 9, red[3]); c.set(9, 9, red[2]); c.set(10, 9, red[1]); c.set(11, 9, red[0])

    c.set(3, 10, org[1]); c.set(4, 10, org[4]); c.set(5, 10, org[5]); c.set(6, 10, red[4]); c.set(7, 10, red[3])
    c.set(8, 10, red[3]); c.set(9, 10, red[2]); c.set(10, 10, red[1]); c.set(11, 10, red[1]); c.set(12, 10, red[0])

    c.set(4, 11, org[2]); c.set(5, 11, org[4]); c.set(6, 11, red[4]); c.set(7, 11, red[3])
    c.set(8, 11, red[2]); c.set(9, 11, red[2]); c.set(10, 11, red[1]); c.set(11, 11, red[0])

    c.set(5, 12, org[2]); c.set(6, 12, red[3]); c.set(7, 12, red[3])
    c.set(8, 12, red[2]); c.set(9, 12, red[1]); c.set(10, 12, red[0])

    return c.save("mc-ogv2-prop-cone-a.png")


# =============================================================================
# 4. mc-ogv2-prop-cone-b.png (16x16, 1x1)
#    Compact staggered pair of traffic cones (amber-orange front + vermilion rear)
# =============================================================================
def gen_cone_b() -> Path:
    c = Canvas(16, 16)
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    white = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]

    # --- Grounded shadows for both rear cone (y=10..12) and front cone (y=13..15) ---
    c.shadow(14, 10, inner=True); c.shadow(15, 10, inner=False)
    for x in range(9, 16):
        c.shadow(x, 11, inner=(x <= 14))
    for x in range(10, 15):
        c.shadow(x, 12, inner=False)
    c.shadow(10, 13, inner=True); c.shadow(11, 13, inner=False)
    for x in range(2, 12):
        c.shadow(x, 14, inner=(x <= 10))
    for x in range(3, 11):
        c.shadow(x, 15, inner=(x <= 9))

    # --- Rear/Right Cone (x=7..14, y=1..11) ---
    # Weighted dark-slate square base (y=9..11, x=7..14)
    c.set(13, 9, kuro[1])
    c.set(8, 10, kuro[2]); c.set(9, 10, kuro[3]); c.set(10, 10, kuro[2]); c.set(11, 10, kuro[2])
    c.set(12, 10, kuro[1]); c.set(13, 10, kuro[1]); c.set(14, 10, kuro[0])
    c.hline(9, 13, 11, kuro[0])
    # Rear cone body (vermilion-red + crisp reflective white collar)
    c.set(9, 1, org[2]); c.set(10, 1, org[4]); c.set(11, 1, red[3]); c.set(12, 1, red[1])
    c.set(9, 2, org[3]); c.set(10, 2, red[4]);  c.set(11, 2, red[3]); c.set(12, 2, red[1])
    c.set(9, 3, org[3]); c.set(10, 3, red[4]);  c.set(11, 3, red[2]); c.set(12, 3, red[0])
    # Rear reflective collar (y=4..5, x=8..13)
    c.set(8, 4, cw[1]); c.set(9, 4, white[5]); c.set(10, 4, white[6]); c.set(11, 4, cw[4]); c.set(12, 4, cw[2]); c.set(13, 4, cw[0])
    c.set(8, 5, cw[1]); c.set(9, 5, white[5]); c.set(10, 5, cw[4]);    c.set(11, 5, cw[3]); c.set(12, 5, cw[1]); c.set(13, 5, cw[0])
    # Rear lower skirt (y=6..9)
    c.set(8, 6, org[2]); c.set(9, 6, red[4]); c.set(10, 6, red[3]); c.set(11, 6, red[2]); c.set(12, 6, red[1]); c.set(13, 6, red[0])
    c.set(8, 7, red[3]); c.set(9, 7, red[3]); c.set(10, 7, red[3]); c.set(11, 7, red[2]); c.set(12, 7, red[1]); c.set(13, 7, red[0])
    c.set(8, 8, red[3]); c.set(9, 8, red[3]); c.set(10, 8, red[2]); c.set(11, 8, red[2]); c.set(12, 8, red[1]); c.set(13, 8, red[0])
    c.set(9, 9, red[2]); c.set(10, 9, red[2]); c.set(11, 9, red[1]); c.set(12, 9, red[0])

    # --- Front/Left Bright Amber-Orange Cone (x=1..10, y=3..14) ---
    # Weighted black-slate square base (y=11..14, x=1..10)
    c.set(2, 11, kuro[2]); c.set(9, 11, kuro[1])
    c.set(1, 12, kuro[2]); c.set(2, 12, kuro[4]); c.set(3, 12, kuro[3])
    c.set(8, 12, kuro[2]); c.set(9, 12, kuro[1]); c.set(10, 12, kuro[0])
    c.set(1, 13, kuro[1]); c.set(2, 13, kuro[3]); c.set(3, 13, kuro[4]); c.set(4, 13, kuro[3]); c.set(5, 13, kuro[2])
    c.set(6, 13, kuro[2]); c.set(7, 13, kuro[1]); c.set(8, 13, kuro[1]); c.set(9, 13, kuro[1]); c.set(10, 13, kuro[0])
    c.hline(2, 9, 14, kuro[0])
    c.set(3, 14, kuro[1]); c.set(4, 14, kuro[1])

    # Front cone body (bright sunlit amber-orange + reflective white collar)
    # y=3..5: 3/4 molded top rim & upper amber neck
    c.set(4, 3, org[2]); c.set(5, 3, yel[5]); c.set(6, 3, org[4]); c.set(7, 3, org[0])
    c.set(4, 4, org[3]); c.set(5, 4, yel[4]); c.set(6, 4, org[4]); c.set(7, 4, org[0])
    c.set(3, 5, org[2]); c.set(4, 5, yel[4]); c.set(5, 5, org[4]); c.set(6, 5, org[3]); c.set(7, 5, org[1]); c.set(8, 5, org[0])
    # y=6..7: Crisp bright white reflective collar
    c.set(3, 6, cw[1]); c.set(4, 6, white[6]); c.set(5, 6, white[6]); c.set(6, 6, cw[4]); c.set(7, 6, cw[2]); c.set(8, 6, cw[0])
    c.set(3, 7, cw[1]); c.set(4, 7, white[5]); c.set(5, 7, white[6]); c.set(6, 7, cw[4]); c.set(7, 7, cw[2]); c.set(8, 7, cw[0])
    # y=8..12: Amber-orange skirt curving onto slate base (dark right edge cleanly separates from rear cone)
    c.set(3, 8, org[2]); c.set(4, 8, yel[4]); c.set(5, 8, org[5]); c.set(6, 8, org[4]); c.set(7, 8, org[2]); c.set(8, 8, org[0])
    c.set(2, 9, org[1]); c.set(3, 9, org[4]); c.set(4, 9, yel[4]); c.set(5, 9, org[4]); c.set(6, 9, org[3]); c.set(7, 9, org[2]); c.set(8, 9, org[1]); c.set(9, 9, org[0])
    c.set(2, 10, org[1]); c.set(3, 10, org[4]); c.set(4, 10, org[5]); c.set(5, 10, org[4]); c.set(6, 10, org[3]); c.set(7, 10, org[2]); c.set(8, 10, org[1]); c.set(9, 10, org[0])
    c.set(3, 11, org[2]); c.set(4, 11, org[4]); c.set(5, 11, org[4]); c.set(6, 11, org[3]); c.set(7, 11, org[2]); c.set(8, 11, org[0])
    c.set(4, 12, org[2]); c.set(5, 12, org[3]); c.set(6, 12, org[2]); c.set(7, 12, org[1])

    return c.save("mc-ogv2-prop-cone-b.png")


# =============================================================================
# 5. mc-ogv2-prop-fence-a.png (16x16, 1x1)
#    Modular yellow-and-silver tubular street guard-fence (tiles horizontally!)
# =============================================================================
def gen_fence_a() -> Path:
    c = Canvas(16, 16)
    yel = R["yellow"]
    red = R["red"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]

    # --- Seamless Horizontal Ground Shadow (y=14..15, x=0..15) ---
    for x in range(16):
        c.shadow(x, 14, inner=True)
        c.shadow(x, 15, inner=(x not in (5, 6, 9, 10)))

    # --- Vertical Tubular Stanchions & Inner Galvanized Bars ---
    # 2px Yellow Outer Stanchions at x=1..2 and x=13..14 (2px spacing across x=15|0 seam!)
    # Rounded stanchion dome caps at y=1
    c.set(1, 1, yel[2]); c.set(2, 1, yel[1])
    c.set(13, 1, yel[2]); c.set(14, 1, yel[1])

    for y in range(5, 14):
        c.set(1, y, yel[4]); c.set(2, y, yel[2])
        c.set(13, y, yel[4]); c.set(14, y, yel[1])

    # Weighted dark steel/rubber stanchion foot pads at y=13..14 (x=0..3 and x=12..15, tiling across x=15|0)
    c.set(0, 13, kuro[2]); c.set(1, 13, kuro[4]); c.set(2, 13, kuro[2]); c.set(3, 13, kuro[1])
    c.set(12, 13, kuro[2]); c.set(13, 13, kuro[3]); c.set(14, 13, kuro[2]); c.set(15, 13, kuro[2])
    c.set(0, 14, kuro[1]); c.set(1, 14, kuro[2]); c.set(2, 14, kuro[1]); c.set(3, 14, kuro[0])
    c.set(12, 14, kuro[1]); c.set(13, 14, kuro[1]); c.set(14, 14, kuro[0]); c.set(15, 14, kuro[1])

    # 2px Inner Silver Galvanized Vertical Stanchion Bars at x=5..6 and x=9..10 (y=5..11)
    for y in range(5, 11):
        c.set(5, y, steel[6] if y < 8 else steel[5])
        c.set(6, y, steel[3] if y < 8 else steel[2])
        c.set(9, y, steel[5] if y < 8 else steel[4])
        c.set(10, y, steel[2])

    # --- Top Horizontal Tubular Yellow Rail + Silver Seam Couplers (y=2..4, x=0..15) ---
    # y=2: Upper material-tinted outline
    c.hline(0, 15, 2, yel[1])
    c.set(0, 2, steel[2]); c.set(15, 2, steel[2])
    c.set(1, 2, yel[3]); c.set(2, 2, yel[2]); c.set(13, 2, yel[3]); c.set(14, 2, yel[2])
    # y=3: 3/4 Sunlit top plane of tubular rail (seamless x=15 -> x=0 silver joint)
    c.hline(1, 9, 3, yel[5])
    c.hline(10, 14, 3, yel[4])
    c.set(13, 3, yel[5])
    c.set(0, 3, steel[6]); c.set(15, 3, steel[5])
    # y=4: Shaded front underside of top rail
    c.hline(1, 8, 4, yel[3])
    c.hline(9, 14, 4, yel[2])
    c.set(0, 4, steel[3]); c.set(15, 4, steel[2])

    # --- Middle Horizontal Silver/Yellow Rail + Reflective Tape Accents (y=7..8, x=0..15) ---
    # Continuous silver tubular middle rail across x=0..15
    c.hline(0, 15, 7, steel[5])
    c.hline(0, 15, 8, steel[2])
    c.set(0, 7, steel[6]); c.set(15, 7, steel[5])
    c.set(0, 8, steel[3]); c.set(15, 8, steel[2])

    # Crisp red-and-white retro-reflective tape accents wrapped on stanchions & center rail
    # Stanchion reflective collars (y=6..8 on x=1..2 and x=13..14)
    c.set(1, 6, white[6]); c.set(2, 6, cw[3])
    c.set(1, 7, red[4]);   c.set(2, 7, red[2])
    c.set(1, 8, white[5]); c.set(2, 8, cw[2])

    c.set(13, 6, white[6]); c.set(14, 6, cw[3])
    c.set(13, 7, red[4]);   c.set(14, 7, red[2])
    c.set(13, 8, white[5]); c.set(14, 8, cw[2])

    # Clean 2px retro-reflective hazard plaque in center of middle rail (x=6..9, y=7..8)
    c.set(6, 7, white[6]); c.set(7, 7, white[5]); c.set(8, 7, red[4]); c.set(9, 7, red[3])
    c.set(6, 8, cw[4]);    c.set(7, 8, cw[3]);    c.set(8, 8, red[2]); c.set(9, 8, red[1])

    # --- Lower Horizontal Yellow-and-Silver Tubular Rail (y=11..12, x=0..15) ---
    c.hline(1, 8, 11, yel[4])
    c.hline(9, 14, 11, yel[3])
    c.set(0, 11, steel[5]); c.set(15, 11, steel[4])
    c.hline(1, 8, 12, yel[2])
    c.hline(9, 14, 12, yel[1])
    c.set(0, 12, steel[2]); c.set(15, 12, steel[1])

    return c.save("mc-ogv2-prop-fence-a.png")


# =============================================================================
# 6. mc-ogv2-prop-fence-b.png (16x16, 1x1)
#    White/silver galvanized pedestrian steel fence + dark-blue/teal trim cap (tiles X!)
# =============================================================================
def gen_fence_b() -> Path:
    c = Canvas(16, 16)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    teal = R["teal"]
    glass = R["glass"]
    navy = R["navy"]
    conc = R["concrete"]

    # --- Seamless Horizontal Ground Shadow (y=14..15, x=0..15) ---
    # Open air at y=13 between posts so the pedestrian rail stands above the sidewalk!
    for x in range(16):
        c.shadow(x, 14, inner=True)
        c.shadow(x, 15, inner=(x in (0, 7, 8, 15)))

    # --- 8px Periodic Post & Picket Architecture (x=15 + x=0 forms exact 2px post = x=7..8!) ---
    # Post caps rising 1px at y=1 on x=(15, 0) and x=(7, 8)
    c.set(15, 1, teal[3]); c.set(0, 1, navy[2])
    c.set(7, 1, teal[3]);  c.set(8, 1, navy[2])

    # Main vertical white/galvanized posts at x=(15, 0) and x=(7, 8), y=5..14
    for y in range(5, 15):
        if y == 6:
            # Crisp dark-blue/teal municipal collar ring under upper rail
            c.set(15, y, teal[2]); c.set(0, y, navy[1])
            c.set(7, y, teal[2]);  c.set(8, y, navy[1])
        elif y == 13:
            # Galvanized sidewalk anchor flange
            c.set(15, y, conc[5]); c.set(0, y, conc[3])
            c.set(7, y, conc[5]);  c.set(8, y, conc[3])
        elif y == 14:
            # Grounded base collar
            c.set(15, y, steel[2]); c.set(0, y, steel[1])
            c.set(7, y, steel[2]);  c.set(8, y, steel[1])
        else:
            # Lit left post face (x=7, 15) & shaded right post face (x=8, 0)
            c.set(15, y, white[6] if y < 10 else cw[5])
            c.set(0, y, cw[3] if y < 10 else cw[2])
            c.set(7, y, white[6] if y < 10 else cw[5])
            c.set(8, y, cw[3] if y < 10 else cw[2])

    # Crisp Vertical Galvanized Pickets inside each 6px bay: x=(2, 5) and x=(10, 13), y=6..10
    for px_idx in (2, 5, 10, 13):
        c.set(px_idx, 6, cw[3])
        c.set(px_idx, 7, white[6] if px_idx in (2, 10) else white[5])
        c.set(px_idx, 8, white[5])
        c.set(px_idx, 9, cw[4] if px_idx in (2, 10) else cw[3])
        c.set(px_idx, 10, cw[2])

    # Clean horizontal galvanized & teal mid-tie bar across y=8 (no stray diagonal pixels)
    for x in (1, 6, 9, 14):
        c.set(x, 8, cw[3])
    c.set(3, 8, teal[4]);  c.set(4, 8, glass[3])
    c.set(11, 8, teal[4]); c.set(12, 8, glass[3])

    # --- 3/4 Dark-Blue / Teal Trim Top Cap Rail (y=2..4, x=0..15) ---
    # y=2: Dark back-top outline
    for x in range(16):
        c.set(x, 2, teal[0] if x in (1, 2, 3, 9, 10, 11) else navy[1])
    # y=3: Visible 3/4 sunlit top thickness of dark-blue/teal trim rail
    for x in range(16):
        if x in (7, 15):
            c.set(x, 3, teal[5])
        elif x in (0, 8):
            c.set(x, 3, teal[3])
        elif x in (1, 2, 3, 9, 10, 11):
            c.set(x, 3, teal[4])
        else:
            c.set(x, 3, glass[4])
    # y=4: Shaded front lip of dark-blue/teal trim cap
    for x in range(16):
        if x in (7, 15):
            c.set(x, 4, glass[3])
        elif x in (0, 8):
            c.set(x, 4, navy[1])
        else:
            c.set(x, 4, glass[2] if (x % 8 < 5) else navy[2])

    # --- Crisp White/Silver Enameled Upper & Lower Horizontal Rails (y=5 and y=11..12, x=0..15) ---
    # y=5: Bright white enameled sub-rail right below the teal cap
    for x in range(16):
        if x in (0, 8):
            c.set(x, 5, cw[4])
        elif x in (6, 14):
            c.set(x, 5, cw[5])
        else:
            c.set(x, 5, white[6])

    # y=11..12: Lower galvanized white/silver horizontal rail
    for x in range(16):
        if x in (7, 15):
            c.set(x, 11, white[6])
            c.set(x, 12, cw[2])
        elif x in (0, 8):
            c.set(x, 11, cw[4])
            c.set(x, 12, steel[2])
        else:
            c.set(x, 11, white[5] if (x % 8 < 5) else cw[5])
            c.set(x, 12, cw[2] if (x % 8 < 5) else steel[2])

    return c.save("mc-ogv2-prop-fence-b.png")


def main() -> None:
    outputs = [
        gen_barrier_a(),
        gen_barrier_b(),
        gen_cone_a(),
        gen_cone_b(),
        gen_fence_a(),
        gen_fence_b(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
