#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku/b05_in_bath_water.

Generates 6 Gold-standard 3/4 top-down RPG objects for `sengoku_edo`:
  1. se-ogv2-in-bathtub.png   (32x48, 2x3) - Edo hinoki cypress soaking tub (furo)
  2. se-ogv2-in-buckets.png   (16x32, 1x2) - Stacked wooden bath pails & cedar washbasin (oke)
  3. se-ogv2-in-water-jar.png (16x32, 1x2) - Glazed Edo earthenware water jar (mizugame)
  4. se-ogv2-bucket-stack.png  (16x16, 1x1) - Street fire-prevention water bucket rack (tensuioke)
  5. se-ogv2-in-irori.png     (32x48, 2x3) - Sunken hearth with jizaikagi fish hook & tetsubin kettle
  6. se-ogv2-in-hibachi.png   (16x32, 1x2) - Indigo-glazed ceramic Edo brazier (hibachi)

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
# 1. se-ogv2-in-bathtub.png (32x48, 2x3) - Edo Hinoki Cypress Soaking Tub (Furo)
# =============================================================================
def gen_in_bathtub() -> Path:
    c = Canvas(32, 48)
    cedar, wood, dw, fw = R["cedar"], R["wood"], R["darkwood"], R["floorwood"]
    straw, kuro, steel = R["straw"], R["kuro"], R["steel"]
    glass, teal, blue = R["glass"], R["teal"], R["blue"]
    white, cw = R["white"], R["coolwhite"]

    # --- Ground Contact Shadow (bottom-right & under raised drain skids) ---
    for y in range(43, 47):
        for x in range(3, 31):
            if y == 46 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(29, 45):
        c.shadow(29, y, inner=(y >= 34))
        if y >= 33:
            c.shadow(30, y, inner=False)

    # --- Raised Dark-Cypress Floor Skids (geta feet, y=42..44) ---
    c.hline(3, 27, 42, dw[1])
    for sx0, sx1 in [(5, 9), (21, 25)]:
        for sy in (42, 43, 44):
            for sx in range(sx0, sx1 + 1):
                if sy == 44 or sx == sx1:
                    c.set(sx, sy, dw[0])
                elif sx == sx0:
                    c.set(sx, sy, wood[3] if sx0 == 5 else wood[2])
                else:
                    c.set(sx, sy, wood[2] if sy == 42 else dw[2])

    # --- Front Vertical Slatted Hinoki Wood Staves (x=2..28, y=27..41) ---
    # 8 vertical staves across x=3..27 (seams every 3px at x=6, 9, 12, 15, 18, 21, 24)
    for y in range(27, 42):
        c.set(2, y, wood[1] if y < 39 else dw[1])   # left outer contour
        c.set(28, y, wood[0] if y < 38 else dw[0])  # right outer contour
        for x in range(3, 28):
            if y == 27:
                # Crisp overhang shadow directly beneath thick hinoki top rim
                c.set(x, y, wood[1] if x < 18 else dw[1])
                continue

            is_seam = (x in (6, 9, 12, 15, 18, 21, 24))
            damp_low = (y >= 40)
            stave_id = (x - 3) // 3
            stave_sub = (x - 3) % 3  # 0=seam/left, 1=mid, 2=right

            if is_seam:
                col = wood[2] if (x < 15 and not damp_low) else (wood[1] if x < 22 else dw[1])
            else:
                # Warm sunlit golden hinoki on left curving to shaded damp cypress on right
                if x < 10:
                    base = cedar[5] if stave_sub == 1 else (fw[5] if (y + stave_id) % 5 == 0 else cedar[4])
                    if damp_low:
                        base = cedar[3] if y == 40 else wood[4]
                elif x < 18:
                    base = cedar[4] if stave_sub == 1 else (fw[4] if (y + x) % 6 == 0 else cedar[3])
                    if damp_low:
                        base = wood[4] if y == 40 else wood[3]
                elif x < 24:
                    base = cedar[3] if stave_sub == 1 else wood[4]
                    if damp_low:
                        base = wood[3] if y == 40 else wood[2]
                else:
                    base = wood[4] if (stave_sub == 1 and y < 35) else (wood[3] if y < 39 else wood[2])
                    if x == 27:
                        base = wood[1]
                col = base
            c.set(x, y, col)

    # --- Two Horizontal Hoop Bands (Braided Bamboo Taga + Forged Iron Clasps) ---
    # Upper braided bamboo hoop at y=30..31, lower forged-iron & bamboo hoop at y=37..38
    # Both protrude 1px past the staves (x=1..29) and cast a 1px shadow below!
    for x in range(2, 29):
        # Cast shadows under hoops (y=32 and y=39)
        if 3 <= x <= 27:
            c.set(x, 32, wood[1] if x < 18 else dw[1])
            c.set(x, 39, wood[1] if x < 16 else dw[0])

        # Upper hoop (y=30..31): diagonal twisted golden bamboo weave
        if x == 2:
            c.set(x, 30, straw[2]); c.set(x, 31, straw[1])
        elif x == 28:
            c.set(x, 30, straw[0]); c.set(x, 31, dw[0])
        else:
            twist = (x % 3)
            if x < 12:
                c.set(x, 30, straw[5] if twist == 0 else (straw[4] if twist == 1 else straw[3]))
                c.set(x, 31, straw[4] if twist == 1 else (straw[3] if twist == 2 else straw[2]))
            elif x < 21:
                c.set(x, 30, straw[4] if twist == 0 else straw[3])
                c.set(x, 31, straw[3] if twist == 1 else straw[2])
            else:
                c.set(x, 30, straw[2] if twist == 0 else straw[1])
                c.set(x, 31, straw[1] if twist == 1 else straw[0])

        # Lower hoop (y=37..38): dark forged Edo iron hoop with metallic sheen
        if x == 2:
            c.set(x, 37, kuro[2]); c.set(x, 38, kuro[1])
        elif x == 28:
            c.set(x, 37, kuro[0]); c.set(x, 38, kuro[0])
        else:
            if x < 10:
                c.set(x, 37, steel[4] if x % 4 != 0 else kuro[5])
                c.set(x, 38, kuro[3])
            elif x < 20:
                c.set(x, 37, kuro[4] if x % 4 != 0 else kuro[3])
                c.set(x, 38, kuro[2])
            else:
                c.set(x, 37, kuro[2])
                c.set(x, 38, kuro[1] if x < 25 else kuro[0])

    # Forged dark-iron tension buckles & rivets on both hoops (x=14..16)
    for hy in (30, 37):
        c.set(14, hy, steel[5]); c.set(15, hy, kuro[3]); c.set(16, hy, kuro[1])
        c.set(14, hy + 1, kuro[3]); c.set(15, hy + 1, steel[4]); c.set(16, hy + 1, kuro[0])

    # --- 3/4 Top Plane: Thick Mortised Hinoki Cypress Rim (x=2..28, y=8..26) ---
    # Back rim (y=8..10), Left rim (x=2..4), Right rim (x=26..28), Front rim (y=24..26)
    c.rect(2, 8, 28, 26, cedar[5])
    # Outer material-tinted contours of top rim
    c.hline(3, 27, 8, wood[1])
    c.set(2, 8, CLEAR); c.set(28, 8, CLEAR)  # clean chamfered back corners
    c.set(2, 9, wood[1]); c.set(28, 9, wood[0])
    c.vline(2, 9, 25, wood[2])
    c.vline(28, 9, 25, wood[0])
    c.set(2, 26, wood[1]); c.set(28, 26, dw[0])

    # Top rim plank wood grain: back rail (y=9..10) & front rail (y=24..26)
    for x in range(3, 28):
        # Back rail
        c.set(x, 9, cedar[5] if x < 18 else cedar[4])
        c.set(x, 10, cedar[6] if (x < 16 and x % 5 != 0) else (cedar[5] if x < 23 else cedar[3]))
        # Front wide hinoki ledge (y=24..26)
        c.set(x, 24, cedar[6] if (x < 19 and x % 4 != 0) else cedar[5])
        c.set(x, 25, cedar[5] if (x < 15 and x % 6 != 0) else (fw[5] if x < 21 else cedar[4]))
        c.set(x, 26, cedar[4] if x < 16 else cedar[3])

    # Left & right side rim rails (y=11..23)
    for y in range(11, 24):
        c.set(3, y, cedar[6] if y < 20 else cedar[5])
        c.set(4, y, cedar[5] if y % 4 != 0 else fw[4])
        c.set(26, y, cedar[4] if y < 18 else cedar[3])
        c.set(27, y, cedar[3] if y < 17 else wood[4])

    # Traditional Edo mortise-and-tenon corner end-grain joinery blocks!
    corners = [(3, 9), (26, 9), (3, 24), (26, 24)]
    for cx0, cy0 in corners:
        c.set(cx0, cy0, fw[4]); c.set(cx0 + 1, cy0, wood[4])
        c.set(cx0, cy0 + 1, cedar[4]); c.set(cx0 + 1, cy0 + 1, fw[3])

    # Inner basin bevel outline just inside the rim
    c.hline(5, 25, 10, wood[3])
    c.vline(4, 10, 23, wood[4])

    # --- Interior Basin: Damp Stave Liner, Submerged Bench Step & Hot Water (x=5..25, y=11..23) ---
    # Row y=11: damp hinoki back inner wall visible just above the hot waterline
    for x in range(5, 26):
        is_seam = (x in (6, 9, 12, 15, 18, 21, 24))
        c.set(x, 11, wood[2] if is_seam else (cedar[3] if x < 16 else wood[4]))
    # Column x=5: damp left inner wall above water
    for y in range(12, 24):
        c.set(5, y, cedar[3] if y < 19 else wood[4])

    # Water body (x=6..25, y=12..23):
    #   Left zone x=6..13: Submerged wooden bench step (furo-isu / inner step) visible through
    #                      clear warm turquoise-aqua water!
    #   Col x=13:          Crisp refracted step edge highlight!
    #   Col x=14:          Submerged drop-off shadow into deep soaking well!
    #   Right zone x=15..25: Deep crystal azure soaking water!
    for y in range(12, 24):
        for x in range(6, 26):
            if y == 12:
                # Subtle meniscus shadow under back inner wall
                c.set(x, y, teal[2] if x <= 13 else glass[2])
                continue
            if x <= 12:
                # Submerged hinoki bench planks refracted through clear aqua water
                plank_seam = (y in (16, 20))
                if plank_seam:
                    col = teal[2]
                elif x + y < 23:
                    col = teal[4]
                else:
                    col = teal[3]
                c.set(x, y, col)
            elif x == 13:
                # Refracted edge of submerged wooden step
                c.set(x, y, glass[5] if y < 20 else teal[4])
            elif x == 14:
                # Underwater drop-off shadow beside bench step
                c.set(x, y, glass[1] if y > 14 else glass[2])
            else:
                # Deep crystal-clear hot bathwater
                if x == 25 or y == 23:
                    col = glass[2]
                elif (x + y) < 33:
                    col = glass[4]
                elif (x + y) < 39:
                    col = glass[3] if ((x + y) % 3 != 0) else blue[3]
                else:
                    col = blue[2] if x > 21 else glass[2]
                c.set(x, y, col)

    # Crisp horizontal water surface specular glints & gentle ripples
    ripples = [
        # Glint bridging across submerged bench & deep water
        (8, 14, glass[5]), (9, 14, glass[6]), (10, 14, white[6]), (11, 14, glass[6]),
        (16, 15, glass[5]), (17, 15, glass[6]), (18, 15, white[6]), (19, 15, glass[6]), (20, 15, glass[5]),
        (11, 18, teal[5]), (12, 18, glass[6]), (13, 18, white[6]), (14, 18, glass[5]), (15, 18, glass[4]),
        (18, 20, glass[4]), (19, 20, glass[5]), (20, 20, glass[6]), (21, 20, glass[5]),
        (7, 21, teal[5]), (8, 21, glass[6]), (9, 21, glass[5]),
    ]
    for rx, ry, rcol in ripples:
        c.set(rx, ry, rcol)

    # --- Opaque Pale Steam Wisps Curling Up from Hot Bathwater (y=1..13) ---
    steam_pixels = [
        # Left wisp rising from (10, 13) up to y=2
        (10, 13, glass[6]),
        (10, 12, cw[5]), (11, 12, cw[4]),
        (9, 11, white[6]), (10, 11, cw[4]),
        (9, 10, cw[5]),
        (9, 9, white[6]), (10, 9, cw[4]),
        (10, 8, cw[5]), (11, 8, white[6]),
        (11, 7, cw[5]), (10, 7, cw[3]),
        (10, 6, white[6]), (9, 6, cw[4]),
        (9, 5, cw[5]),
        (10, 4, cw[4]),
        (11, 3, cw[4]),
        (10, 2, cw[3]),
        # Right taller wisp rising from (19, 14) up to y=1
        (19, 14, glass[6]),
        (19, 13, cw[5]), (20, 13, cw[4]),
        (20, 12, white[6]), (19, 12, cw[4]),
        (20, 11, cw[5]),
        (19, 10, white[6]), (20, 10, cw[4]),
        (18, 9, cw[5]), (19, 9, white[6]),
        (18, 8, white[6]), (19, 8, cw[3]),
        (19, 7, cw[5]), (20, 7, cw[4]),
        (20, 6, white[6]), (21, 6, cw[3]),
        (20, 5, cw[5]), (19, 5, cw[4]),
        (19, 4, white[6]),
        (18, 3, cw[4]),
        (19, 2, cw[4]),
        (20, 1, cw[3]),
    ]
    for sx, sy, scol in steam_pixels:
        c.set(sx, sy, scol)

    return c.save("se-ogv2-in-bathtub.png")


# =============================================================================
# 2. se-ogv2-in-buckets.png (16x32, 1x2) - Stacked Bath Pails & Cedar Washbasin
# =============================================================================
def gen_in_buckets() -> Path:
    c = Canvas(16, 32)
    cedar, wood, dw, fw = R["cedar"], R["wood"], R["darkwood"], R["floorwood"]
    straw, yel = R["straw"], R["yellow"]
    glass, blue, navy = R["glass"], R["blue"], R["navy"]
    white, cw = R["white"], R["coolwhite"]

    # --- Ground Contact Shadow (bottom & right edge, y=26..30) ---
    for y in range(27, 31):
        for x in range(2, 16):
            if y == 30 and (x < 4 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 14))
    for y in range(20, 28):
        c.shadow(15, y, inner=(y >= 24))
    for x in range(1, 5):
        c.shadow(x, 20, inner=True)

    # --- 1) Lower Stacked Cedar Pail at Back-Left (x=1..9, y=11..19) ---
    for y in range(11, 20):
        for x in range(1, 10):
            if y == 19 and x in (1, 9):
                continue
            if x == 1:
                c.set(x, y, wood[2] if y < 17 else wood[1])
            elif x == 9 or y == 19:
                c.set(x, y, wood[0])
            elif y == 15:
                # Braided bamboo hoop around lower pail
                c.set(x, y, straw[5] if x < 4 else (straw[4] if x < 7 else straw[2]))
            elif y == 16:
                c.set(x, y, wood[2] if x < 6 else wood[1])  # hoop shadow + damp wood
            elif x in (4, 7):
                c.set(x, y, wood[3] if y < 17 else wood[2])  # stave groove
            else:
                # Cylindrical cedar shading + damp base darkening
                if y >= 17:
                    c.set(x, y, wood[4] if x < 5 else wood[3])
                else:
                    c.set(x, y, cedar[5] if x < 4 else (cedar[4] if x < 7 else cedar[3]))

    # --- 2) Upper Nested Bath Pail (Teoke with bail handle, x=2..10, y=3..12) ---
    # Cast shadow of upper pail onto lower pail at y=13
    c.hline(2, 8, 13, wood[1])

    # Upright wooden bail handle ears & crossbar (x=2, x=10, y=3..6)
    c.hline(3, 9, 3, wood[2])
    c.hline(4, 8, 3, cedar[5])
    c.set(2, 4, wood[2]); c.set(3, 4, cedar[6])
    c.set(9, 4, cedar[4]); c.set(10, 4, wood[1])
    c.set(2, 5, cedar[5]); c.set(10, 5, wood[1])

    # Elliptical 3/4 top mouth of upper pail (x=2..10, y=5..8)
    c.hline(3, 9, 5, wood[2])
    c.set(3, 6, cedar[6]); c.set(4, 6, wood[3]); c.set(5, 6, wood[2]); c.set(6, 6, wood[2]); c.set(7, 6, wood[1]); c.set(8, 6, wood[1]); c.set(9, 6, wood[2])
    c.set(2, 7, wood[2]); c.set(3, 7, cedar[5]); c.set(4, 7, glass[5]); c.set(5, 7, glass[4]); c.set(6, 7, glass[3]); c.set(7, 7, blue[2]); c.set(8, 7, cedar[4]); c.set(9, 7, cedar[3]); c.set(10, 7, wood[1])
    # Sunlit front wooden rim at y=8
    c.set(2, 8, wood[2])
    for x in range(3, 10):
        c.set(x, 8, cedar[6] if x < 6 else (cedar[5] if x < 8 else cedar[4]))
    c.set(10, 8, wood[1])

    # Upper pail staves & gleaming brass hoop (y=9..12, x=2..10)
    for y in range(9, 13):
        for x in range(2, 11):
            if y == 12 and x in (2, 10):
                continue
            if x == 2:
                c.set(x, y, wood[2])
            elif x == 10 or y == 12:
                c.set(x, y, wood[1] if x < 7 else wood[0])
            elif y == 10:
                # Polished brass hoop!
                c.set(x, y, yel[5] if x < 5 else (yel[4] if x < 7 else (yel[3] if x < 9 else yel[1])))
            else:
                if x in (5, 8):
                    c.set(x, y, wood[3])
                else:
                    c.set(x, y, cedar[5] if x < 5 else (cedar[4] if x < 8 else cedar[3]))

    # --- 3) Wide Front-Right Cedar Washbasin (Yuoke / Tarai, x=3..14, y=16..28) ---
    # 1px occlusion shadow against stacked pails behind
    c.hline(3, 9, 15, wood[0])

    # Elliptical 3/4 rim & shimmering clear bathwater (x=3..14, y=16..21)
    for y in range(16, 22):
        for x in range(3, 15):
            if y == 16 and x in (3, 4, 13, 14):
                continue
            if y == 17 and x in (3, 14):
                continue
            if y == 21 and x in (3, 14):
                c.set(x, y, wood[2] if x == 3 else wood[0])
                continue
            # Rim vs interior water
            dx = (x - 8.5) / 5.2
            dy = (y - 18.8) / 2.6
            r2 = dx * dx + dy * dy
            if r2 > 1.15:
                continue
            if r2 >= 0.62 or y in (16, 21) or x in (3, 14):
                # Warm hinoki basin rim
                if y == 16 or (y == 17 and x in (4, 13)):
                    c.set(x, y, wood[2] if x < 10 else wood[1])
                elif x == 3:
                    c.set(x, y, wood[2])
                elif x == 14:
                    c.set(x, y, wood[0])
                elif y >= 20:
                    c.set(x, y, cedar[6] if x < 9 else (cedar[5] if x < 12 else cedar[4]))
                else:
                    c.set(x, y, cedar[5] if x < 9 else cedar[3])
            else:
                # Clear bathwater inside washbasin
                if (x, y) in ((6, 18), (7, 18)):
                    c.set(x, y, white[6] if x == 6 else glass[6])
                elif x + y < 26:
                    c.set(x, y, glass[5])
                elif x + y < 29:
                    c.set(x, y, glass[4])
                else:
                    c.set(x, y, blue[3])

    # Curved vertical cedar staves, brass hoop & damp base (y=22..28, x=3..14)
    for y in range(22, 29):
        for x in range(3, 15):
            if y == 28 and x in (3, 14):
                continue
            if x == 3:
                c.set(x, y, wood[2] if y < 26 else wood[1])
            elif x == 14:
                c.set(x, y, wood[0] if y < 26 else dw[0])
            elif y == 28:
                c.set(x, y, wood[1] if x < 8 else dw[0])
            elif y == 25:
                # Gleaming brass hoop around washbasin!
                c.set(x, y, yel[5] if x < 7 else (yel[4] if x < 10 else (yel[3] if x < 12 else yel[1])))
            elif y == 27:
                # Damp lower braided bamboo hoop / wet wood ring
                c.set(x, y, straw[4] if x < 7 else (straw[3] if x < 11 else straw[1]))
            else:
                is_seam = (x in (6, 9, 12))
                if is_seam:
                    c.set(x, y, wood[3] if (x == 6 and y < 26) else wood[2])
                elif y == 26:
                    # Damp water-darkened wood grain near floor
                    c.set(x, y, wood[4] if x < 8 else (wood[3] if x < 11 else wood[2]))
                else:
                    if x < 6:
                        c.set(x, y, cedar[5] if y == 22 else fw[5])
                    elif x < 9:
                        c.set(x, y, cedar[4])
                    elif x < 12:
                        c.set(x, y, cedar[3])
                    else:
                        c.set(x, y, wood[4])

    # --- 4) Small Folded White & Indigo Cotton Towel (Tenugui, x=8..13, y=19..24) ---
    # Draped neatly across the front-right rim of the cedar washbasin!
    towel_pixels = [
        # Top folded surface resting on basin rim (y=19..20)
        (9, 19, cw[3]), (10, 19, white[5]), (11, 19, white[5]), (12, 19, cw[2]),
        (8, 20, white[6]), (9, 20, white[6]), (10, 20, blue[4]), (11, 20, white[5]), (12, 20, cw[4]),
        # Front vertical drape hanging over cedar staves (y=21..24)
        (8, 21, white[6]), (9, 21, white[5]), (10, 21, navy[3]), (11, 21, white[5]), (12, 21, cw[3]),
        (8, 22, white[5]), (9, 22, cw[4]),    (10, 22, navy[2]), (11, 22, cw[4]),    (12, 22, cw[2]),
        (8, 23, white[5]), (9, 23, white[4]), (10, 23, blue[3]), (11, 23, cw[3]),    (12, 23, cw[1]),
        (8, 24, cw[2]),    (9, 24, cw[3]),    (10, 24, navy[1]), (11, 24, cw[2]),    (12, 24, wood[1]),
    ]
    for tx, ty, tcol in towel_pixels:
        c.set(tx, ty, tcol)
    # 1px cast shadow to the right of hanging towel
    for sy in range(21, 25):
        c.set(13, sy, wood[2] if sy < 23 else wood[1])

    return c.save("se-ogv2-in-buckets.png")


# =============================================================================
# 3. se-ogv2-in-water-jar.png (16x32, 1x2) - Glazed Earthenware Jar (Mizugame)
# =============================================================================
def gen_in_water_jar() -> Path:
    c = Canvas(16, 32)
    cha, dw, wood, cedar, fw = R["cha"], R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    straw, cream, brk = R["straw"], R["cream"], R["brick"]
    glass, blue = R["glass"], R["blue"]

    # --- Ground Contact Shadow (elliptical base y=27..30, x=2..15) ---
    for y in range(27, 31):
        for x in range(3, 15):
            if y == 30 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    c.shadow(14, 25, inner=False)
    c.shadow(14, 26, inner=True)
    c.shadow(15, 27, inner=False)
    c.shadow(15, 28, inner=False)

    # --- Bulbous Glazed Earthenware Mizugame Body (y=11..29) ---
    # Row-by-row horizontal span (x0, x1) sculpting authentic wide shoulders & tapered foot
    body_spans: dict[int, tuple[int, int]] = {
        11: (2, 13),  # neck constriction under rolled rim
        12: (2, 13),
        13: (1, 14),  # wide swelling ceramic shoulder!
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),  # raised potter's cord ring
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),
        20: (1, 14),
        21: (2, 13),  # graceful belly taper
        22: (2, 13),
        23: (2, 13),
        24: (2, 13),
        25: (3, 12),
        26: (3, 12),
        27: (3, 12),
        28: (3, 12),
        29: (4, 11),  # stoneware foot-ring (kodai)
    }

    for y, (x0, x1) in body_spans.items():
        cx = (x0 + x1) / 2.0
        half_w = (x1 - x0) / 2.0
        for x in range(x0, x1 + 1):
            # Material-tinted dark ceramic contours (cha[0] / dw[0], zero #000000!)
            if y == 29:
                c.set(x, y, dw[1] if x < 8 else dw[0])
                continue
            if x == x0:
                c.set(x, y, cha[2] if (13 <= y <= 20) else cha[1])
                continue
            if x == x1:
                c.set(x, y, cha[0] if y < 22 else dw[0])
                continue
            if y == 28:
                c.set(x, y, cha[1] if x < 8 else dw[1])
                continue
            if y == 11:
                # Shaded neck crease directly beneath rolled rim & lid
                c.set(x, y, cha[2] if x < 7 else (cha[1] if x < 11 else cha[0]))
                continue

            # 3D spherical/pottery lighting from top-left around (4.5, 14.5)
            nx = (x - cx) / max(1.0, half_w)  # -1.0 (left) .. +1.0 (right)
            ny = (y - 18.5) / 9.5             # -0.7 (shoulder) .. +1.0 (base)
            illum = -0.68 * nx - 0.45 * ny

            # Raised horizontal potter's cord molding on shoulder (y=16)
            if y == 16:
                illum += 0.14
            elif y == 17:
                illum -= 0.10

            if illum > 0.48:
                col = cha[6]
            elif illum > 0.25:
                col = cha[5]
            elif illum > 0.02:
                col = cha[4] if ((x + y) % 5 != 0) else fw[3]
            elif illum > -0.22:
                col = cha[3] if ((x * 2 + y) % 6 != 0) else brk[2]
            elif illum > -0.46:
                col = cha[2]
            else:
                # Subtle kiln glaze bounce reflection just inside right contour (x == x1 - 1)
                col = cha[2] if (x == x1 - 1 and 14 <= y <= 21) else cha[1]
            c.set(x, y, col)

    # Crisp glossy Shigaraki/Seto ceramic shoulder specular highlights & ash-glaze drip!
    specular_pixels = [
        (3, 13, cha[7]), (4, 13, cream[6]), (5, 13, cha[7]),
        (3, 14, cream[6]), (4, 14, cream[6]), (5, 14, cha[6]),
        (3, 15, cha[7]), (4, 15, cha[6]),
        # Secondary specular bead on raised shoulder cord (y=16)
        (4, 16, cha[7]), (5, 16, cha[6]),
        # Natural kiln ash-glaze drip down left-mid belly
        (6, 15, fw[4]), (6, 16, cha[6]), (6, 17, fw[3]), (6, 18, cha[4]),
    ]
    for sx, sy, scol in specular_pixels:
        c.set(sx, sy, scol)

    # Small ceramic lug ear on right shoulder (x=14, y=15..16)
    c.set(14, 15, cha[3]); c.set(14, 16, cha[1])

    # --- 3/4 Top Rolled Ceramic Rim, Open Water Mouth & Curved Cedar Half-Lid (y=6..11) ---
    # Rolled glazed ceramic rim (x=2..13, y=6..10)
    c.hline(4, 11, 6, cha[1])
    c.set(3, 7, cha[2]); c.set(12, 7, cha[1])
    c.set(2, 8, cha[3]); c.set(13, 8, cha[0])
    c.set(2, 9, cha[3]); c.set(13, 9, cha[0])
    c.hline(3, 12, 10, cha[4])
    c.set(11, 10, cha[3]); c.set(12, 10, cha[2])

    # Right half open jar mouth filled with cool shimmering water (x=8..12, y=7..9)
    for wy in (7, 8, 9):
        for wx in range(8, 13):
            if wy == 7 and wx == 12:
                continue
            if wy == 7:
                c.set(wx, wy, glass[1])  # inner back rim shadow on water
            elif (wx, wy) == (10, 8):
                c.set(wx, wy, glass[6])  # bright water glint!
            elif (wx, wy) in ((9, 8), (11, 8), (10, 9)):
                c.set(wx, wy, glass[4])
            else:
                c.set(wx, wy, blue[2] if wx == 12 else glass[2])

    # Curved Wooden Half-Lid (han-buta) covering the left half of the mouth (x=2..8, y=6..10)
    lid_pixels = [
        (4, 6, wood[2]), (5, 6, cedar[5]), (6, 6, cedar[5]), (7, 6, wood[3]),
        (3, 7, cedar[6]), (4, 7, cedar[6]), (5, 7, cedar[5]), (6, 7, cedar[5]), (7, 7, cedar[4]), (8, 7, wood[2]),
        (2, 8, wood[3]), (3, 8, cedar[5]), (4, 8, wood[4]),  (5, 8, cedar[6]), (6, 8, wood[4]),  (7, 8, cedar[4]), (8, 8, wood[1]),
        (2, 9, wood[2]), (3, 9, cedar[6]), (4, 9, cedar[5]), (5, 9, cedar[6]), (6, 9, cedar[5]), (7, 9, cedar[4]), (8, 9, wood[1]),
        (3, 10, wood[3]), (4, 10, wood[3]), (5, 10, cedar[4]), (6, 10, wood[3]), (7, 10, wood[2]),
    ]
    for lx, ly, lcol in lid_pixels:
        c.set(lx, ly, lcol)
    # Raised vertical grip batten on half-lid (x=5, y=6..9) + 1px cast shadow (x=6)
    for by in (7, 8, 9):
        c.set(5, by, cedar[6])
        c.set(6, by, wood[3])

    # --- Bamboo Water Ladle (Hishaku) Resting Across Top (x=7..14, y=3..9) ---
    # Cylindrical golden bamboo cup (x=7..10, y=6..9)
    ladle_pixels = [
        # Cup rim & water drop inside cup
        (8, 6, straw[4]), (9, 6, straw[3]),
        (7, 7, straw[5]), (8, 7, glass[5]), (9, 7, straw[2]), (10, 7, straw[4]),
        (7, 8, straw[4]), (8, 8, straw[5]), (9, 8, straw[3]), (10, 8, straw[2]),
        (8, 9, wood[2]),  (9, 9, wood[1]),
        # Diagonal slender bamboo handle extending up-right (x=10..14, y=3..6)
        (10, 6, straw[5]), (11, 6, straw[2]),
        (11, 5, straw[5]), (12, 5, straw[2]),
        (12, 4, straw[5]), (13, 4, straw[3]),
        (13, 3, straw[4]), (14, 3, straw[1]),
    ]
    for bx, by, bcol in ladle_pixels:
        c.set(bx, by, bcol)

    return c.save("se-ogv2-in-water-jar.png")


# =============================================================================
# 4. se-ogv2-bucket-stack.png (16x16, 1x1) - Edo Fire-Prevention Bucket Rack
# =============================================================================
def gen_bucket_stack() -> Path:
    c = Canvas(16, 16)
    cedar, wood, dw = R["cedar"], R["wood"], R["darkwood"]
    straw, kuro = R["straw"], R["kuro"]
    glass, blue = R["glass"], R["blue"]

    # --- Ground Contact Shadow (y=14..15, x=1..15 + right edge x=15) ---
    for x in range(2, 16):
        c.shadow(x, 15, inner=(x <= 13))
    for x in range(4, 11):
        c.shadow(x, 14, inner=True)
    for y in range(10, 15):
        c.shadow(15, y, inner=(y >= 13))

    # --- Stepped Wooden Fire-Bucket Rack Stand (y=5..14, x=0..14) ---
    # Side rack uprights holding middle/top shelf (x=1 and x=13, y=6..12)
    c.vline(1, 7, 12, wood[3])
    c.vline(13, 7, 12, wood[1])
    # Main lower timber bench rail (y=12..13, x=0..14)
    c.hline(0, 14, 12, cedar[4])
    c.set(0, 12, wood[2]); c.set(14, 12, wood[1])
    for x in range(0, 15):
        if x == 0:
            c.set(x, 13, wood[2])
        elif x == 14:
            c.set(x, 13, dw[0])
        else:
            c.set(x, 13, wood[4] if x < 6 else (wood[3] if x < 11 else wood[2]))
    # Two stout wooden rack feet (x=1..3 and x=11..13, y=14)
    c.set(1, 14, wood[3]); c.set(2, 14, wood[2]); c.set(3, 14, dw[1])
    c.set(11, 14, wood[2]); c.set(12, 14, wood[1]); c.set(13, 14, dw[0])

    # --- Helper: 5x5 Mini Cypress Fire Pail Brimming with Blue Water ---
    def draw_fire_pail(px: int, py: int, shade_bias: int = 0) -> None:
        # Row 0: rounded back cedar rim (px+1..px+3)
        c.set(px + 1, py, wood[2])
        c.set(px + 2, py, cedar[4] if shade_bias == 0 else cedar[3])
        c.set(px + 3, py, wood[1])
        # Row 1: left stave + 3px brimming shimmering blue water + right stave
        c.set(px, py + 1, cedar[4] if shade_bias == 0 else wood[4])
        c.set(px + 1, py + 1, glass[6] if shade_bias == 0 else glass[5])
        c.set(px + 2, py + 1, blue[4])
        c.set(px + 3, py + 1, blue[3] if shade_bias == 0 else glass[2])
        c.set(px + 4, py + 1, wood[1])
        # Row 2: crisp sunlit 3/4 hinoki front rim
        c.set(px, py + 2, wood[3])
        c.set(px + 1, py + 2, cedar[6] if shade_bias == 0 else cedar[5])
        c.set(px + 2, py + 2, cedar[5] if shade_bias == 0 else cedar[4])
        c.set(px + 3, py + 2, cedar[4] if shade_bias == 0 else cedar[3])
        c.set(px + 4, py + 2, wood[1])
        # Row 3: vertical hinoki staves + braided bamboo hoop
        c.set(px, py + 3, wood[2])
        c.set(px + 1, py + 3, straw[5] if shade_bias == 0 else straw[4])
        c.set(px + 2, py + 3, straw[4] if shade_bias == 0 else straw[3])
        c.set(px + 3, py + 3, straw[2])
        c.set(px + 4, py + 3, dw[1])
        # Row 4: lower staves + dark forged iron hoop base
        c.set(px, py + 4, wood[1])
        c.set(px + 1, py + 4, cedar[4] if shade_bias == 0 else wood[4])
        c.set(px + 2, py + 4, kuro[3])
        c.set(px + 3, py + 4, wood[2])
        c.set(px + 4, py + 4, dw[0])

    # Stepped 6-pail pyramid (3 bottom + 2 middle + 1 top) — zero water occlusion!
    # 1) Middle tier first (2 pails at x=1, x=9, y=3..7)
    draw_fire_pail(1, 3, shade_bias=0)
    draw_fire_pail(9, 3, shade_bias=1)
    # 2) Top apex pail resting above middle crossbar (1 pail at x=5, y=0..4)
    draw_fire_pail(5, 0, shade_bias=0)
    # 3) Front-bottom tier on main stand rail (3 pails at x=0, x=5, x=10, y=7..11)
    draw_fire_pail(0, 7, shade_bias=0)
    draw_fire_pail(5, 7, shade_bias=0)
    draw_fire_pail(10, 7, shade_bias=1)

    return c.save("se-ogv2-bucket-stack.png")


# =============================================================================
# 5. se-ogv2-in-irori.png (32x48, 2x3) - Sunken Hearth, Jizaikagi & Tetsubin
# =============================================================================
def gen_in_irori() -> Path:
    c = Canvas(32, 48)
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    stone, cream, white, cw = R["stone"], R["cream"], R["white"], R["coolwhite"]
    straw, moss = R["straw"], R["moss"]
    kuro, steel = R["kuro"], R["steel"]
    red, org, yel, brk = R["red"], R["orange"], R["yellow"], R["brick"]

    # --- Ground Contact Shadow around Heavy Oak Hearth Frame (y=43..46, x=3..30) ---
    for y in range(44, 47):
        for x in range(3, 31):
            if y == 46 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(22, 45):
        c.shadow(29, y, inner=(y >= 26))
        if y >= 25:
            c.shadow(30, y, inner=False)

    # --- Heavy Dark-Oak Square Hearth Frame (Robuchi, x=2..28, y=20..44) ---
    # 3/4 Top Plane of Oak Frame: y=20..41 (back 20..22, left 2..4, right 26..28, front 39..41)
    c.rect(2, 20, 28, 41, dw[3])
    # Outer contours
    c.hline(2, 28, 20, dw[1])
    c.vline(2, 20, 41, dw[1])
    c.vline(28, 20, 41, dw[0])

    # Polished keyaki/dark-oak grain along back & front timbers
    for x in range(3, 28):
        # Back timber (y=21..22)
        c.set(x, 21, cha[4] if (x < 18 and x % 5 != 0) else dw[5])
        c.set(x, 22, dw[4] if x < 20 else dw[3])
        # Front timber (y=39..41): crisp inner step + bright sunlit bevel!
        c.set(x, 39, dw[2])
        c.set(x, 40, cha[5] if (x < 19 and x % 6 != 0) else (cha[4] if x < 24 else dw[5]))
        c.set(x, 41, cha[3] if x < 17 else dw[4])

    # Left & right oak timbers (y=22..39)
    for y in range(22, 40):
        c.set(3, y, cha[4] if (y < 34 and y % 5 != 0) else dw[5])
        c.set(4, y, dw[4] if y % 4 != 0 else cha[3])
        c.set(26, y, dw[4] if y < 32 else dw[3])
        c.set(27, y, dw[2] if y < 34 else dw[1])

    # Mitered corner diagonal seams & forged iron corner brackets (kanagu)
    for cx0, cy0 in [(2, 20), (27, 20), (2, 40), (27, 40)]:
        c.set(cx0, cy0, steel[4] if cx0 == 2 else kuro[3])
        c.set(cx0 + (1 if cx0 == 2 else -1), cy0, kuro[3])
        c.set(cx0, cy0 + 1, kuro[2])

    # Front Vertical Face of Heavy Dark-Oak Curb (y=42..44, x=2..28)
    for x in range(2, 29):
        if x == 2:
            c.set(x, 42, dw[2]); c.set(x, 43, dw[1]); c.set(x, 44, dw[0])
        elif x == 28:
            c.set(x, 42, dw[1]); c.set(x, 43, dw[0]); c.set(x, 44, dw[0])
        else:
            # Subtle warm hearth glow reflected on center of front oak curb
            warm_mid = (11 <= x <= 19)
            c.set(x, 42, cha[3] if warm_mid else (dw[4] if x < 18 else dw[3]))
            c.set(x, 43, dw[3] if warm_mid else (dw[2] if x < 20 else dw[1]))
            c.set(x, 44, dw[0])

    # --- Sunken Pit Liner & Pale Raked Wood-Ash Bed (x=5..25, y=23..38) ---
    # 2px recessed stone/clay pit wall on back (y=23..24) & left (x=5) showing sunken depth!
    c.hline(5, 25, 23, dw[0])
    for x in range(5, 26):
        c.set(x, 24, stone[1] if x % 4 == 0 else stone[2])
    for y in range(24, 39):
        c.set(5, y, stone[2] if y < 34 else stone[1])

    # Pale raked ash bed (x=6..25, y=25..38) with horizontal comb grooves & warm ember glow
    for y in range(25, 39):
        for x in range(6, 26):
            if x == 25 or y == 38:
                c.set(x, y, stone[3] if x < 22 else stone[2])
                continue
            dx = (x - 15.0)
            dy = (y - 33.0) * 1.25
            d2 = dx * dx + dy * dy
            rake_ridge = (y % 2 == 1)
            if d2 < 24.0:
                # Warm amber/peach firelight spilled onto ash around coals
                col = org[5] if d2 < 12.0 else (cream[5] if rake_ridge else cream[4])
            elif d2 < 46.0:
                col = cream[5] if rake_ridge else stone[5]
            else:
                if x > 21:
                    col = stone[5] if rake_ridge else stone[4]
                else:
                    col = stone[6] if rake_ridge else stone[5]
            c.set(x, y, col)

    # Slender pair of iron fire-chopsticks (hibashi) resting on lower-right ash (x=20..24, y=34..37)
    hibashi = [
        (20, 34, kuro[2]), (21, 35, steel[4]), (22, 36, kuro[3]), (23, 37, yel[3]),
        (21, 34, kuro[1]), (22, 35, kuro[3]),  (23, 36, steel[3]), (24, 37, yel[2]),
    ]
    for hx, hy, hcol in hibashi:
        c.set(hx, hy, hcol)

    # --- Glowing Charcoal Mound & Iron Gotoku Trivet Ring (x=10..20, y=30..36) ---
    # Iron trivet feet peeking out in ash
    c.set(11, 31, kuro[2]); c.set(19, 31, kuro[1]); c.set(15, 36, kuro[1])

    # Split binchotan charcoal logs & incandescent red/orange/gold/white embers
    ember_grid = [
        # y=31: upper coals & licking flame tips warming kettle underside
        (13, 31, brk[2]), (14, 31, org[4]), (15, 31, yel[5]), (16, 31, red[3]), (17, 31, dw[1]),
        # y=32: split charcoal + bright orange fire
        (11, 32, dw[1]), (12, 32, red[3]), (13, 32, org[4]), (14, 32, yel[5]), (15, 32, org[5]),
        (16, 32, yel[4]), (17, 32, red[3]), (18, 32, kuro[1]), (19, 32, brk[2]),
        # y=33: white-hot incandescent heart of hearth!
        (10, 33, brk[2]), (11, 33, kuro[1]), (12, 33, org[4]), (13, 33, yel[5]), (14, 33, white[6]),
        (15, 33, white[6]), (16, 33, yel[5]), (17, 33, org[4]), (18, 33, red[3]), (19, 33, dw[0]),
        # y=34: crossed dark charcoal bark over glowing crimson coals
        (11, 34, brk[3]), (12, 34, red[3]), (13, 34, dw[0]), (14, 34, kuro[1]), (15, 34, org[4]),
        (16, 34, red[4]), (17, 34, dw[1]), (18, 34, org[3]), (19, 34, red[2]),
        # y=35: front glowing ember bed
        (12, 35, brk[2]), (13, 35, org[3]), (14, 35, red[3]), (15, 35, yel[4]), (16, 35, org[3]),
        (17, 35, red[2]), (18, 35, brk[1]),
    ]
    for ex, ey, ecol in ember_grid:
        c.set(ex, ey, ecol)

    # --- Overhead Bamboo Jizaikagi Pothook + Carved Wooden Fish + Cast-Iron Tetsubin ---
    # 1) Vertical golden bamboo tube (x=14..15, y=0..15) + hemp rope (x=17, y=0..10)
    for y in range(0, 16):
        is_node = (y in (3, 8, 14))
        if is_node:
            c.set(14, y, straw[2])
            c.set(15, y, wood[2])
        else:
            c.set(14, y, straw[5] if y % 4 != 0 else straw[4])
            c.set(15, y, moss[3] if y % 3 == 0 else straw[2])
        if y <= 10:
            c.set(17, y, straw[3] if y % 2 == 0 else straw[1])

    # 2) Carved Wooden Fish Counterweight Lever (Yokogi, x=10..20, y=9..13)
    # Iconic Edo carved keyaki/hinoki fish lock across the bamboo pothook!
    fish_pixels = [
        # Dorsal fin & forked upper tail tip (y=9)
        (14, 9, cedar[6]), (15, 9, cha[6]), (19, 9, cha[5]), (20, 9, wood[2]),
        # Upper fish back (y=10)
        (11, 10, wood[2]), (12, 10, cha[6]), (13, 10, cedar[6]), (14, 10, cha[5]),
        (15, 10, cha[5]), (16, 10, cha[4]), (17, 10, wood[3]), (18, 10, cha[5]), (19, 10, cha[3]),
        # Plump mid-body with dark eye & gill arc (y=11)
        (10, 11, cha[5]), (11, 11, dw[0]),  (12, 11, cedar[5]), (13, 11, wood[2]),
        (14, 11, cha[6]), (15, 11, cha[4]), (16, 11, cha[5]),  (17, 11, cha[3]), (18, 11, wood[2]),
        # Shaded fish belly & lower forked tail (y=12)
        (10, 12, wood[2]), (11, 12, cha[4]), (12, 12, cha[3]), (13, 12, cha[4]),
        (14, 12, cha[3]), (15, 12, wood[2]), (16, 12, cha[2]), (18, 12, cha[4]), (19, 12, wood[2]),
        # Ventral fin & tail tip (y=13)
        (13, 13, wood[2]), (14, 13, wood[1]), (19, 13, cha[3]), (20, 13, dw[1]),
    ]
    for fx, fy, fcol in fish_pixels:
        c.set(fx, fy, fcol)

    # 3) Slender forged-iron pothook rod & J-hook (y=15..19)
    for y in range(15, 19):
        c.set(15, y, steel[4] if y % 2 == 0 else kuro[3])
    c.set(14, 18, kuro[2]); c.set(14, 19, steel[5]); c.set(15, 19, kuro[1])

    # 4) Cast shadow of suspended kettle onto ash slightly back-right
    c.hline(17, 21, 29, stone[3])

    # 5) Suspended Cast-Iron Tetsubin Kettle (x=9..20, y=19..29)
    # Arched wrought-iron bail handle (tsuru, x=12..18, y=19..23)
    c.hline(13, 17, 19, kuro[3])
    c.set(14, 19, steel[5])
    c.set(12, 20, kuro[4]); c.set(18, 20, kuro[1])
    c.set(12, 21, kuro[3]); c.set(18, 21, kuro[1])
    c.set(12, 22, kuro[2]); c.set(18, 22, kuro[0])

    # Bronze lid & brass finial knob (x=13..17, y=21..22)
    c.set(15, 21, yel[5])  # brass finial knob
    c.set(13, 22, cha[6]); c.set(14, 22, cha[5]); c.set(15, 22, cha[4]); c.set(16, 22, cha[3]); c.set(17, 22, wood[2])

    # Plump hobnail (arare) cast-iron kettle body (x=11..19, y=23..29) + left spout (x=9..10)
    kettle_rows = [
        # y=23: shoulder collar below bronze lid
        (12, [kuro[4], steel[4], kuro[3], kuro[3], kuro[2], kuro[1], kuro[0]]),
        # y=24: upper hobnail belly + spout tip at x=9
        (9,  [steel[5], CLEAR, kuro[4], steel[5], kuro[6], kuro[4], kuro[3], kuro[2], kuro[3], kuro[1], kuro[0]]),
        # y=25: wide hobnail belly + curved spout neck at x=9..10
        (9,  [kuro[4], steel[4], kuro[5], white[5], steel[4], kuro[3], kuro[4], kuro[2], kuro[1], kuro[2], kuro[0]]),
        # y=26: wide hobnail mid-belly + spout root
        (10, [kuro[2], kuro[4], kuro[3], kuro[4], kuro[2], kuro[3], kuro[1], kuro[2], kuro[1], kuro[0]]),
        # y=27: wide hobnail flange (skirt) of traditional Nambu tetsubin!
        (10, [kuro[3], steel[3], kuro[3], kuro[2], kuro[3], kuro[1], kuro[2], kuro[1], kuro[0], kuro[0]]),
        # y=28: lower belly warmed by orange charcoal glow underneath!
        (11, [kuro[2], brk[3], org[3], red[2], brk[3], brk[2], kuro[1], kuro[0]]),
        # y=29: rounded kettle bottom glowing with reflected firelight!
        (12, [brk[2], org[3], org[4], org[3], red[2], brk[1]]),
    ]
    for ky, (kx0, cols) in zip(range(23, 30), kettle_rows):
        for dx, col in enumerate(cols):
            if col is not CLEAR:
                c.set(kx0 + dx, ky, col)

    # Delicate curl of boiling white steam from the tetsubin spout (x=7..9, y=20..23)
    spout_steam = [
        (8, 23, white[6]),
        (7, 22, cw[5]), (8, 22, cw[4]),
        (7, 21, white[6]),
        (8, 20, cw[3]),
    ]
    for sx, sy, scol in spout_steam:
        c.set(sx, sy, scol)

    return c.save("se-ogv2-in-irori.png")


# =============================================================================
# 6. se-ogv2-in-hibachi.png (16x32, 1x2) - Indigo Porcelain Edo Brazier (Hibachi)
# =============================================================================
def gen_in_hibachi() -> Path:
    c = Canvas(16, 32)
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    navy, blue = R["navy"], R["blue"]
    dw, cha = R["darkwood"], R["cha"]
    kuro, steel = R["kuro"], R["steel"]
    red, org, yel, brk = R["red"], R["orange"], R["yellow"], R["brick"]

    # --- Ground Contact Shadow (y=28..30, x=2..15) ---
    for y in range(28, 31):
        for x in range(3, 15):
            if y == 30 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    c.shadow(14, 26, inner=False)
    c.shadow(14, 27, inner=True)
    c.shadow(15, 28, inner=False)
    c.shadow(15, 29, inner=False)

    # --- Three Short Dark-Wood / Glazed Cloud Feet (y=28..29) ---
    for fx in (3, 7, 11):
        c.set(fx, 28, dw[3] if fx < 10 else dw[2])
        c.set(fx + 1, 28, dw[1])
        c.set(fx, 29, dw[1]); c.set(fx + 1, 29, dw[0])

    # --- Barrel-Shaped Blue-and-White Sometsuke Porcelain Body (y=13..27, x=1..14) ---
    barrel_spans: dict[int, tuple[int, int]] = {
        13: (2, 13),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),  # upper cobalt fret band
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),  # central indigo sometsuke scroll band (19..23)
        20: (1, 14),
        21: (1, 14),
        22: (1, 14),
        23: (1, 14),
        24: (1, 14),
        25: (2, 13),
        26: (2, 13),  # lower cobalt ring band
        27: (3, 12),  # glazed foot-ring
    }

    for y, (x0, x1) in barrel_spans.items():
        for x in range(x0, x1 + 1):
            if y == 27:
                c.set(x, y, navy[2] if x < 8 else navy[0])
                continue
            if x == x0:
                c.set(x, y, cw[1] if y not in (16, 20, 21, 22, 26) else navy[1])
                continue
            if x == x1:
                c.set(x, y, navy[0] if y in (16, 20, 21, 22, 26, 25) else cw[0])
                continue

            # Cylindrical white porcelain base shading (top-left lit)
            if x in (3, 4) and y < 24:
                base_w = white[6]
            elif x <= 6:
                base_w = white[5]
            elif x <= 9:
                base_w = white[4] if y < 22 else cw[4]
            elif x <= 11:
                base_w = cw[3]
            else:
                base_w = cw[2] if y < 22 else cw[1]

            # Hand-painted Edo Sometsuke indigo bands & karakusa/plum motifs!
            is_cobalt = False
            cobalt_light = False
            if y == 16 and (x % 2 == 0):
                is_cobalt = True
            elif y == 26:
                is_cobalt = True
            elif y == 19 and x in (4, 5, 9, 10):
                is_cobalt = True
                cobalt_light = True
            elif y == 20 and x in (3, 6, 8, 11):
                is_cobalt = True
            elif y == 21 and x in (4, 5, 7, 9, 10, 12):
                is_cobalt = True
            elif y == 22 and x in (3, 6, 8, 11):
                is_cobalt = True
            elif y == 23 and x in (4, 5, 9, 10):
                is_cobalt = True
                cobalt_light = True

            if is_cobalt:
                if x <= 5:
                    col = blue[4] if cobalt_light else blue[3]
                elif x <= 9:
                    col = blue[3] if cobalt_light else navy[3]
                else:
                    col = navy[2] if x <= 11 else navy[1]
                c.set(x, y, col)
            else:
                c.set(x, y, base_w)

    # Glossy porcelain vertical specular highlight & gilded bronze side lug handles!
    c.set(3, 15, white[6]); c.set(3, 17, white[6]); c.set(3, 18, white[6])
    # Bronze lion/ring lug handles at x=1 and x=14 (y=17..18)
    c.set(1, 17, yel[4]); c.set(2, 17, cha[5]); c.set(1, 18, cha[3])
    c.set(14, 17, cha[4]); c.set(13, 17, cha[3]); c.set(14, 18, dw[2])

    # --- 3/4 Top Plane: Rolled Bronze/Indigo Rim, Fine White Ash & Glowing Charcoal (y=9..14) ---
    # Elliptical rolled porcelain/cobalt mouth rim (x=2..13, y=9..14)
    c.hline(4, 11, 9, navy[2])
    c.set(5, 9, blue[4]); c.set(6, 9, blue[4])
    c.set(3, 10, blue[4]); c.set(12, 10, navy[1])
    c.set(2, 11, blue[3]); c.set(3, 11, white[6]); c.set(12, 11, cw[3]); c.set(13, 11, navy[1])
    c.set(2, 12, navy[2]); c.set(3, 12, white[6]); c.set(12, 12, cw[3]); c.set(13, 12, navy[0])
    c.set(2, 13, blue[3]); c.set(3, 13, blue[4]);  c.set(12, 13, navy[2]); c.set(13, 13, navy[0])
    # Bright sunlit front-top rolled porcelain lip at y=14!
    for x in range(3, 13):
        c.set(x, 14, white[6] if x < 8 else (white[5] if x < 11 else cw[3]))
    c.hline(4, 11, 15, blue[3])
    c.set(9, 15, navy[3]); c.set(10, 15, navy[2]); c.set(11, 15, navy[2])

    # Fine white wood-ash bed inside bowl (x=4..11, y=10..13)
    for y in range(10, 14):
        for x in range(4, 12):
            if y == 10:
                c.set(x, y, cw[3] if x < 9 else cw[2])  # inner back rim shadow
            else:
                c.set(x, y, cream[5] if (5 <= x <= 9 and 11 <= y <= 13) else (white[5] if x < 9 else cw[4]))

    # Glowing red/orange charcoal coals nestled in center of white ash (x=5..9, y=11..13)
    coals = [
        (6, 11, kuro[1]), (7, 11, red[3]),  (8, 11, brk[1]),
        (5, 12, red[3]),  (6, 12, org[4]),  (7, 12, yel[5]), (8, 12, org[4]), (9, 12, kuro[2]),
        (6, 13, brk[2]),  (7, 13, red[4]),  (8, 13, org[3]),
    ]
    for cx_p, cy_p, ccol in coals:
        c.set(cx_p, cy_p, ccol)

    # --- Slender Pair of Iron Hibashi Chopsticks Sticking Out Diagonally (x=9..14, y=7..12) ---
    chopsticks = [
        # Left iron chopstick + brass finial tip
        (9, 11, kuro[2]), (10, 10, steel[4]), (11, 9, steel[5]), (12, 8, kuro[3]), (13, 7, yel[4]),
        # Right iron chopstick + brass finial tip
        (10, 12, kuro[1]), (11, 11, kuro[3]), (12, 10, steel[4]), (13, 9, kuro[2]), (14, 8, yel[3]),
    ]
    for hx, hy, hcol in chopsticks:
        c.set(hx, hy, hcol)

    return c.save("se-ogv2-in-hibachi.png")


def main() -> None:
    outputs = [
        gen_in_bathtub(),
        gen_in_buckets(),
        gen_in_water_jar(),
        gen_bucket_stack(),
        gen_in_irori(),
        gen_in_hibachi(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
