#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b07_cs.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-cs-car-b.png      (32x64, 2x4) - Parked red kei tall-wagon (facing North)
  2. jp-ogv2-in-cushion-floor.png (16x16, 1x1) - Azuki-brown stitched zabuton floor cushion
  3. jp-ogv2-in-cv-baskets.png    (16x32, 1x2) - Stack of 3 red mesh konbini baskets on stand
  4. jp-ogv2-in-cv-coffee.png     (16x32, 1x2) - Konbini self-serve coffee machine on counter
  5. jp-ogv2-in-cv-checkout.png   (16x48, 1x3) - Supermarket conveyor-belt checkout lane + POS
  6. jp-ogv2-in-cv-back-shelf.png (32x32, 2x2) - Konbini back-wall cigarette rack & cabinet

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
# 1. jp-ogv2-in-cs-car-b.png (32x64, 2x4) - Parked Red Kei Tall-Wagon (North)
# =============================================================================
def gen_cs_car_b() -> Path:
    c = Canvas(32, 64)
    red, maple = R["red"], R["maple"]
    org, yel = R["orange"], R["yellow"]
    glass = R["glass"]
    kuro, steel, asp = R["kuro"], R["steel"], R["asphalt"]
    white, cw = R["white"], R["coolwhite"]

    # --- Ground Contact Shadow (bottom & right-side showroom cast shadow) ---
    for y in range(55, 60):
        for x in range(5, 29):
            if y == 59 and (x < 7 or x > 27):
                continue
            c.shadow(x, y, inner=(y <= 58 and x <= 27))
    for y in range(18, 57):
        c.shadow(27, y, inner=True)
        if y >= 22:
            c.shadow(28, y, inner=False)

    # --- Rear Tires (x=5..8 & x=22..25, y=54..57) & Front Tire Peeks ---
    for tx0 in (5, 22):
        c.rect(tx0, 54, tx0 + 3, 57, kuro[0])
        c.vline(tx0 + 1, 55, 56, asp[1])
        c.set(tx0, 55, kuro[1])
    # Subtle front tire edges peeking at lower-front wheel arches
    c.vline(4, 15, 18, kuro[0])
    c.vline(26, 15, 18, kuro[0])

    # --- 1) Short Front Kei Bonnet / Hood (North tip: y=9..14, x=5..25) ---
    c.hline(8, 22, 9, maple[0])
    c.hline(6, 24, 10, maple[1])
    c.hline(8, 16, 10, red[3])
    for y in range(11, 15):
        c.set(5, y, maple[0])
        c.set(25, y, maple[0])
        for x in range(6, 25):
            if y == 11 and x in (6, 24):
                c.set(x, y, red[2] if x == 6 else maple[1])
            elif x < 12:
                c.set(x, y, red[5] if (y <= 12 and x in (8, 9)) else red[4])
            elif x < 19:
                c.set(x, y, red[3])
            else:
                c.set(x, y, red[2] if x < 23 else maple[3])
    # Hood character creases & dark wiper cowl seam at y=14
    c.vline(9, 11, 13, red[5])
    c.vline(21, 11, 13, maple[2])
    c.hline(7, 23, 14, kuro[1])
    c.set(6, 14, red[3])
    c.set(24, 14, maple[2])

    # --- Side Wing Mirrors (protruding at y=16..19 on left x=2..4 & right x=26..28) ---
    # Left mirror
    c.rect(2, 16, 4, 18, maple[0])
    c.set(2, 17, red[4])
    c.set(3, 17, red[3])
    c.set(3, 18, kuro[1])
    # Right mirror
    c.rect(26, 16, 28, 18, maple[0])
    c.set(26, 17, red[2])
    c.set(27, 17, maple[2])
    c.set(27, 18, kuro[0])

    # --- 2) Foreshortened Front Windshield (y=15..19, x=5..25) ---
    for y in range(15, 20):
        c.set(4, y, maple[0])
        c.set(26, y, maple[0])
        # Red A-pillars sloping back toward roof
        c.set(5, y, red[4] if y > 16 else red[3])
        c.set(25, y, maple[3] if y > 16 else maple[2])
        for x in range(6, 25):
            base = glass[2] if x < 14 else (glass[1] if x < 21 else glass[0])
            c.set(x, y, base)
    # Crisp diagonal sky glare across front windshield
    for d in range(5):
        c.set(8 + d, 19 - d, glass[5])
        c.set(9 + d, 19 - d, glass[4])
        c.set(14 + d, 19 - d, glass[4])

    # --- 3) Long Boxy Kei Wagon Roof (y=20..39, x=4..26) ---
    # Front roof header crown at y=20..21
    c.hline(5, 25, 20, red[4])
    c.hline(7, 16, 20, red[5])
    c.hline(20, 25, 20, red[3])
    c.set(4, 20, maple[0])
    c.set(26, 20, maple[0])

    for y in range(21, 39):
        # Outer body outline & 1px side-window glass beltline peek
        c.set(4, y, maple[0])
        c.set(26, y, maple[0])
        # B/C pillar breaks along the side window strip
        if y in (27, 28, 34):
            c.set(5, y, kuro[2])
            c.set(25, y, kuro[1])
        else:
            c.set(5, y, glass[3] if y < 32 else glass[2])
            c.set(25, y, glass[1] if y < 32 else glass[0])

        # Black longitudinal roof rails along x=6 and x=24
        if y in (22, 29, 37):
            c.set(6, y, steel[4])
            c.set(24, y, steel[2])
        elif 22 < y < 37:
            c.set(6, y, kuro[3])
            c.set(24, y, kuro[1])
        else:
            c.set(6, y, red[4])
            c.set(24, y, maple[3])

        # Glossy red roof sheet metal (x=7..23) with top-left sheen & stamped ribs
        for x in range(7, 24):
            d_light = (x - 7) + (y - 21) * 0.45
            if d_light < 7.0:
                col = red[5] if (x in (7, 8) and y < 29) else red[4]
            elif d_light < 16.5:
                col = red[3]
            else:
                col = red[2] if x < 22 else maple[3]
            c.set(x, y, col)

        # Two subtle stamped longitudinal kei roof stiffening ribs (x=11 & x=19)
        if 23 <= y <= 36:
            c.set(10, y, red[5] if y < 31 else red[4])
            c.set(11, y, red[2])
            c.set(18, y, red[4] if y < 30 else red[3])
            c.set(19, y, maple[3])

    # Short center-rear shark/rod antenna (x=15, y=35..37)
    c.set(15, 35, kuro[3])
    c.set(15, 36, kuro[1])
    c.set(16, 36, maple[2])

    # --- 4) Rear Roof Spoiler Lip & Center High-Mount Brake Lamp (y=39..40) ---
    c.set(4, 39, maple[0])
    c.set(26, 39, maple[0])
    for x in range(5, 26):
        c.set(x, 39, red[5] if x < 14 else (red[4] if x < 21 else red[3]))
    c.hline(4, 26, 40, maple[1])
    c.set(4, 40, maple[0])
    c.set(26, 40, maple[0])
    # Glowing high-mount third brake LED bar in spoiler center
    c.hline(12, 18, 40, red[5])
    c.hline(14, 16, 40, org[5])

    # --- 5) Vertical South Rear Tailgate (y=41..55, x=4..26) ---
    # Outline left/right
    c.vline(4, 41, 55, maple[0])
    c.vline(26, 41, 55, maple[0])

    # Vertical Pillar Tail Lamps (x=5..6 and x=24..25, y=41..49 — signature boxy kei wagon)
    for lx0, is_left in [(5, True), (24, False)]:
        # Red LED brake upper section (y=41..45)
        for y in range(41, 46):
            c.set(lx0, y, red[5] if (is_left or y == 42) else red[4])
            c.set(lx0 + 1, y, red[4] if is_left else red[3])
        c.set(lx0, 42, org[5])  # bright brake hotspot
        # Clear/white reverse lamp (y=46..47)
        c.set(lx0, 46, white[6])
        c.set(lx0 + 1, 46, cw[4])
        c.set(lx0, 47, cw[5])
        c.set(lx0 + 1, 47, cw[3])
        # Amber turn indicator (y=48) & dark bezel base (y=49)
        c.set(lx0, 48, yel[5] if is_left else org[5])
        c.set(lx0 + 1, 48, org[4])
        c.set(lx0, 49, maple[1])
        c.set(lx0 + 1, 49, maple[0])

    # Wide Vertical Tinted Rear Window (x=7..23, y=41..48)
    for y in range(41, 49):
        for x in range(7, 24):
            if y == 41 or y == 48 or x in (7, 23):
                c.set(x, y, kuro[0] if y == 48 else glass[0])
            else:
                c.set(x, y, glass[2] if (x < 14 and y < 45) else glass[1])
    # Subtle rear seat headrest silhouettes inside rear glass
    c.hline(9, 12, 45, kuro[1])
    c.hline(18, 21, 45, kuro[1])
    # Crisp diagonal sky reflection streaks on rear window
    for d in range(6):
        if 42 + d <= 47:
            c.set(14 - d, 42 + d, glass[6] if d < 4 else glass[5])
            c.set(15 - d, 42 + d, glass[4])
            c.set(19 - d, 42 + d, glass[5] if d < 3 else glass[3])
    # Rear wiper arm & blade resting horizontally along bottom of window
    c.hline(14, 21, 47, kuro[1])
    c.set(15, 48, kuro[2])

    # Lower Painted Red Tailgate & Blank License Plate (y=49..53, x=5..25)
    for y in range(49, 54):
        for x in range(5, 26):
            if y == 49 and x in (5, 6, 24, 25):
                continue
            if x < 11:
                col = red[3] if y < 52 else red[2]
            elif x < 20:
                col = red[2] if y < 52 else maple[3]
            else:
                col = maple[3] if y < 51 else maple[2]
            c.set(x, y, col)

    # Chrome kei emblem & recessed tailgate garnish handle
    c.set(14, 49, cw[4])
    c.set(15, 49, white[6])
    c.set(16, 49, steel[4])
    c.hline(11, 19, 50, maple[1])
    c.hline(12, 18, 50, steel[4])

    # Blank White License Plate ("빈 번호판", x=12..18, y=51..53) framed cleanly
    c.rect(11, 51, 19, 53, maple[0])
    for py in range(51, 54):
        for px in range(12, 19):
            if py == 51 and px < 17:
                c.set(px, py, white[6])
            elif py == 53 or px == 18:
                c.set(px, py, white[4])
            else:
                c.set(px, py, white[5])

    # Sculpted Rear Bumper, Corner Reflectors & Dark Lower Valance (y=54..55)
    for x in range(5, 26):
        c.set(x, 54, red[3] if x < 12 else (red[2] if x < 20 else maple[2]))
        c.set(x, 55, kuro[2] if x < 15 else kuro[1])
    # Bright red bumper safety reflectors on left & right
    c.hline(6, 8, 54, red[5])
    c.hline(22, 24, 54, red[4])
    # Chrome exhaust tip on bottom-right
    c.set(20, 55, steel[5])
    c.set(21, 55, kuro[0])
    c.hline(5, 25, 56, kuro[0])

    return c.save("jp-ogv2-in-cs-car-b.png")


# =============================================================================
# 2. jp-ogv2-in-cushion-floor.png (16x16, 1x1) - Azuki-Brown Floor Zabuton
# =============================================================================
def gen_cushion_floor() -> Path:
    c = Canvas(16, 16)
    aka, cha, maple = R["aka"], R["cha"], R["maple"]
    cream, kinari = R["cream"], R["kinari"]

    # --- Ground Contact Shadow (bottom-right) ---
    for x in range(3, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(5, 14):
        c.shadow(x, 15, inner=False)
    for y in range(4, 14):
        c.shadow(14, y, inner=(y <= 12))
        if y >= 6:
            c.shadow(15, y, inner=False)

    # --- Plump 3/4 Azuki-Brown Zabuton Cushion (x=1..13, y=2..13) ---
    for y in range(2, 14):
        for x in range(1, 14):
            # Rounded corners (leaving room for traditional corner tassel ears)
            if y in (2, 13) and x in (1, 13):
                continue
            # Material-tinted deep azuki-brown outline (zero #000000)
            if y == 2:
                c.set(x, y, cha[1] if x < 9 else cha[0])
            elif y == 13:
                c.set(x, y, cha[0])
            elif x == 1:
                c.set(x, y, cha[1] if y < 9 else cha[0])
            elif x == 13:
                c.set(x, y, cha[0])
            elif y in (11, 12):
                # 3/4 plump stuffed front bolster thickness
                if y == 11:
                    col = aka[3] if x < 6 else (aka[2] if x < 10 else cha[1])
                else:
                    col = aka[2] if x < 5 else (aka[1] if x < 10 else maple[0])
                c.set(x, y, col)
            elif y == 10:
                # Sunlit front welt seam lip separating top plane from front thickness
                c.set(x, y, aka[5] if x < 8 else aka[4])
            else:
                # Top cushioned azuki-cotton plane (y=3..9, x=2..12) with quilted loft
                d_tl = (x - 2) + (y - 3)
                if d_tl <= 4:
                    col = aka[6] if d_tl <= 2 else aka[5]
                elif d_tl <= 9:
                    col = aka[4] if ((x + y) % 2 == 0) else cha[4]
                else:
                    col = aka[3] if x < 11 else cha[2]
                c.set(x, y, col)

    # --- Stitched Perimeter Seam ("꿰맨 테두리") ---
    for sx in range(3, 12):
        c.set(sx, 3, kinari[4] if sx % 2 == 1 else aka[4])
        c.set(sx, 9, kinari[3] if sx % 2 == 1 else aka[2])
    for sy in range(4, 9):
        c.set(2, sy, kinari[4] if sy % 2 == 0 else aka[4])
        c.set(12, sy, cha[5] if sy % 2 == 0 else cha[2])

    # --- Center Tufted Dimple & Silk Knot ("가운데 술 한 점") ---
    c.set(6, 6, aka[2])
    c.set(8, 6, aka[2])
    c.set(6, 7, aka[3])
    c.set(7, 7, cha[2])
    c.set(8, 7, cha[2])
    c.set(7, 6, cream[6])  # crisp bright cream tuft knot at center!

    # --- Traditional 4-Corner Cotton Tassel Ears (yotsu-fusa) ---
    c.set(1, 2, cream[5])
    c.set(13, 2, cream[4])
    c.set(1, 12, cream[4])
    c.set(13, 12, kinari[3])

    return c.save("jp-ogv2-in-cushion-floor.png")


# =============================================================================
# 3. jp-ogv2-in-cv-baskets.png (16x32, 1x2) - Stacked Red Konbini Baskets
# =============================================================================
def gen_cv_baskets() -> Path:
    c = Canvas(16, 32)
    red, maple = R["red"], R["maple"]
    kuro, steel, cw = R["kuro"], R["steel"], R["coolwhite"]

    # --- Ground Contact Shadow (bottom & right of floor stand) ---
    for y in range(28, 31):
        for x in range(2, 16):
            if y == 30 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 14))
    for y in range(14, 29):
        c.shadow(14, y, inner=True)
        if y >= 18:
            c.shadow(15, y, inner=False)

    # --- 1) Dark Metal Wheeled Stand ("검은 받침대", y=25..29, x=1..14) ---
    # 3/4 rectangular tubular steel stand top rail peeking around bottom basket
    c.hline(2, 13, 25, kuro[4])
    c.hline(1, 14, 26, kuro[5])
    c.set(1, 26, steel[5])
    c.set(13, 26, kuro[3])
    c.set(14, 26, kuro[1])
    # Stand front frame bar (y=27)
    c.hline(1, 14, 27, kuro[2])
    c.set(1, 27, kuro[3])
    c.set(14, 27, kuro[0])
    c.hline(2, 13, 28, kuro[0])
    # Left & right caster wheels (y=28..29)
    for wx in (2, 12):
        c.set(wx, 28, steel[4])
        c.set(wx + 1, 28, kuro[2])
        c.set(wx, 29, kuro[1])
        c.set(wx + 1, 29, kuro[0])

    # --- 2) Three Nested Red Mesh Shopping Baskets (y=9..25) ---
    # Basket body helper for mesh walls (x=3..12)
    def paint_mesh_band(y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            c.set(2, y, maple[0])
            c.set(13, y, maple[0])
            for x in range(3, 13):
                if x == 3:
                    c.set(x, y, red[4])
                elif x == 12:
                    c.set(x, y, maple[2])
                else:
                    #Crisp diamond plastic mesh: red ribs over dark hollow perforations
                    is_rib = ((x + y) % 2 == 0)
                    if is_rib:
                        c.set(x, y, red[4] if x < 8 else red[3])
                    else:
                        c.set(x, y, maple[0] if x > 7 else maple[1])

    # Protruding molded plastic rim collar helper (x=2..13)
    def paint_rim_collar(ry: int) -> None:
        c.set(1, ry, maple[1])
        c.set(14, ry, maple[0])
        for x in range(2, 14):
            if x < 7:
                c.set(x, ry, red[5])
            elif x < 11:
                c.set(x, ry, red[4])
            else:
                c.set(x, ry, red[3])
        # Grey handle hinge clip in center of side/front rim
        c.set(7, ry, steel[5])
        c.set(8, ry, steel[3])

    # Bottom Basket (#3): collar at y=20, tall mesh body y=21..24, solid base lip y=25
    paint_rim_collar(20)
    c.hline(3, 12, 21, maple[1])  # crisp overhang shadow under collar #3
    paint_mesh_band(21, 24)
    # Molded solid red bottom band of basket #3 sitting in the stand
    c.set(2, 25, maple[0])
    c.set(13, 25, maple[0])
    for x in range(3, 13):
        c.set(x, 25, red[3] if x < 8 else (red[2] if x < 11 else maple[2]))

    # Middle Basket (#2): collar at y=17, mesh body y=18..19
    paint_rim_collar(17)
    paint_mesh_band(18, 19)

    # Top Basket (#1): 3/4 Open Hollow Top Rim (y=9..14) + front collar y=14 + mesh y=15..16
    paint_mesh_band(15, 16)

    # 3/4 Top Opening of Basket #1 (x=2..13, y=9..14)
    c.hline(3, 12, 9, maple[1])
    c.hline(2, 13, 10, red[4])
    c.hline(3, 8, 10, red[5])
    c.set(1, 10, maple[1])
    c.set(14, 10, maple[0])

    for y in range(11, 14):
        c.set(1, y, maple[1])
        c.set(2, y, red[5] if y < 13 else red[4])
        c.set(13, y, red[3])
        c.set(14, y, maple[0])
        # Hollow recessed basket interior (x=3..12) showing shaded inner mesh & bottom
        for x in range(3, 13):
            if y == 11:
                # Shaded inner back wall of top basket
                c.set(x, y, red[1] if (x % 2 == 0) else maple[1])
            else:
                # Shaded inner bottom lattice
                c.set(x, y, red[2] if ((x + y) % 2 == 0 and x < 9) else maple[0])

    # Folded Light-Grey Plastic Carrying Handles resting inside top rim (y=11 & y=13)
    c.hline(4, 11, 11, cw[4])
    c.set(4, 12, steel[4])
    c.set(11, 12, steel[3])
    c.hline(4, 11, 13, cw[5])

    # Front rim lip of Top Basket (#1) at y=14
    paint_rim_collar(14)

    return c.save("jp-ogv2-in-cv-baskets.png")


# =============================================================================
# 4. jp-ogv2-in-cv-coffee.png (16x32, 1x2) - Konbini Self-Serve Coffee Machine
# =============================================================================
def gen_cv_coffee() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    kuro, steel = R["kuro"], R["steel"]
    red, blue, grn, org = R["red"], R["blue"], R["green"], R["orange"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]

    # --- Ground Contact Shadow ---
    for y in range(29, 32):
        for x in range(2, 16):
            if y == 31 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 14))
    for y in range(17, 30):
        c.shadow(14, y, inner=True)
        if y >= 20:
            c.shadow(15, y, inner=False)

    # --- 1) Lower White Konbini Counter Unit ("아래는 카운터 몸통", x=1..13, y=15..29) ---
    # 3/4 Countertop Surface (y=15..19, x=1..13)
    c.hline(2, 12, 15, cw[2])
    for y in range(16, 19):
        c.set(1, y, cw[1])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            c.set(x, y, white[6] if x < 8 else (white[5] if x < 11 else cw[4]))
    # Cast shadow of coffee machine onto right side of countertop
    c.set(12, 16, cw[2])
    c.set(12, 17, cw[2])
    # Tiny round trash-drop hole for stirrers/sugar wrappers on front-left deck
    c.set(2, 17, kuro[1])
    c.set(3, 17, steel[3])

    # Crisp front countertop bullnose lip (y=19) & overhang shadow (y=20)
    c.set(1, 19, cw[2])
    c.hline(2, 12, 19, white[6])
    c.set(12, 19, white[5])
    c.set(13, 19, cw[1])
    c.hline(1, 13, 20, cw[1])
    c.set(13, 20, cw[0])

    # Front Vertical White Cabinet Body (y=21..27, x=1..13)
    for y in range(21, 28):
        c.set(1, y, cw[1] if y < 25 else cw[0])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            if x == 2:
                col = white[5] if y < 25 else white[4]
            elif x == 7:
                # Center cabinet double-door vertical seam
                col = cw[2]
            elif y == 27:
                col = cw[3]
            elif x < 8:
                col = white[4] if y < 25 else white[3]
            else:
                col = white[3] if y < 24 else cw[3]
            c.set(x, y, col)
    # Brushed-steel cabinet door handles flanking center seam
    c.vline(6, 22, 23, steel[4])
    c.vline(8, 22, 23, steel[3])

    # Recessed dark stainless kickplate plinth (y=28..29)
    c.hline(1, 13, 28, kuro[2])
    c.set(13, 28, kuro[0])
    c.hline(1, 13, 29, kuro[0])

    # --- 2) Upper Black Self-Serve Coffee Machine ("셀프 커피 머신", x=3..12, y=3..17) ---
    # 3/4 Top Plane + Tinted Coffee Bean Hopper Dome (y=3..6, x=3..12)
    c.hline(5, 10, 2, kuro[2])
    # Bean hopper on top (x=5..10, y=3..4) filled with dark roasted beans
    c.set(4, 3, kuro[2])
    c.set(11, 3, kuro[1])
    for bx in range(5, 11):
        c.set(bx, 3, cedar[3] if bx in (6, 8) else wood[2])
        c.set(bx, 4, wood[3] if bx == 6 else dw[2])
    c.set(5, 3, steel[5])  # glossy acrylic hopper highlight!
    # Machine 3/4 top deck around hopper (y=4..6, x=3..12)
    c.set(3, 4, kuro[2])
    c.set(4, 4, kuro[5])
    c.set(11, 4, kuro[3])
    c.set(12, 4, kuro[0])
    for x in range(3, 13):
        if x == 3:
            c.set(x, 5, kuro[4])
            c.set(x, 6, steel[5])
        elif x == 12:
            c.set(x, 5, kuro[0])
            c.set(x, 6, kuro[1])
        else:
            c.set(x, 5, kuro[4] if x < 9 else kuro[3])
            c.set(x, 6, steel[5] if x < 9 else steel[4])

    # Upper Black Control Panel with Red & Blue Selection Lights (y=7..9, x=3..12)
    for y in range(7, 10):
        c.set(3, y, kuro[3] if y < 9 else kuro[2])
        c.set(12, y, kuro[0])
        for x in range(4, 12):
            c.set(x, y, kuro[1] if x > 8 else kuro[2])
    # Illuminated HOT (red) & ICED (blue) buttons + green ready LED
    c.set(5, 8, red[5])
    c.set(6, 8, red[3])
    c.set(7, 8, grn[5])
    c.set(9, 8, R["glass"][6])
    c.set(10, 8, blue[4])
    # Brushed chrome accent bar above cup bay
    c.hline(4, 11, 9, steel[4])
    c.set(4, 9, steel[5])

    # Recessed Cup Dispensing Chamber ("컵 투입구와 흰 컵 하나", y=10..15, x=3..12)
    for y in range(10, 16):
        c.set(3, y, kuro[2])
        c.set(4, y, steel[4] if y < 14 else steel[3])  # stainless left cheek
        c.set(11, y, steel[2])                         # stainless right cheek
        c.set(12, y, kuro[0])
        for x in range(5, 11):
            c.set(x, y, kuro[0])

    # Espresso dispensing nozzle & warm brew streampip at top of chamber (y=10..11)
    c.set(7, 10, steel[5])
    c.set(8, 10, steel[3])
    c.set(7, 11, org[4])

    # Crisp White Paper Coffee Cup (x=6..9, y=12..15) with kraft sleeve
    c.set(6, 12, white[6])
    c.set(7, 12, dw[3])     # dark coffee crema visible at rim
    c.set(8, 12, dw[2])
    c.set(9, 12, white[5])
    # Kraft cardboard heat sleeve at y=13..14
    c.set(6, 13, cedar[5])
    c.set(7, 13, cedar[4])
    c.set(8, 13, wood[4])
    c.set(9, 13, wood[3])
    c.set(6, 14, cedar[4])
    c.set(7, 14, wood[4])
    c.set(8, 14, wood[3])
    c.set(9, 14, wood[2])
    # White lower cup base at y=15
    c.set(6, 15, white[6])
    c.set(7, 15, white[5])
    c.set(8, 15, white[4])
    c.set(9, 15, cw[3])

    # Perforated Stainless Steel Drip Tray & Machine Base (y=16..17, x=3..12)
    c.set(3, 16, kuro[2])
    c.set(12, 16, kuro[0])
    for x in range(4, 12):
        c.set(x, 16, steel[5] if (x % 2 == 0) else kuro[1])
    c.hline(3, 12, 17, kuro[1])
    c.set(12, 17, kuro[0])

    return c.save("jp-ogv2-in-cv-coffee.png")


# =============================================================================
# 5. jp-ogv2-in-cv-checkout.png (16x48, 1x3) - Supermarket Conveyor Checkout
# =============================================================================
def gen_cv_checkout() -> Path:
    c = Canvas(16, 48)
    white, cw = R["white"], R["coolwhite"]
    kuro, steel, asp = R["kuro"], R["steel"], R["asphalt"]
    blue, glass, teal = R["blue"], R["glass"], R["teal"]
    yel, grn, red = R["yellow"], R["green"], R["red"]

    # --- Ground Contact Shadow ---
    for y in range(43, 46):
        for x in range(2, 16):
            if y == 45 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 44 and x <= 14))
    for y in range(16, 44):
        c.shadow(14, y, inner=True)
        if y >= 20:
            c.shadow(15, y, inner=False)

    # --- 1) North POS Terminal Monitor ("북쪽 끝에 POS 단말", y=5..13, x=4..11) ---
    # Top bezel & glowing customer total display
    c.hline(5, 10, 5, kuro[4])
    c.set(4, 5, kuro[2])
    c.set(11, 5, kuro[1])
    for y in range(6, 11):
        c.set(4, y, kuro[3] if y < 9 else kuro[2])
        c.set(11, y, kuro[0])
        for x in range(5, 11):
            if y == 6:
                col = blue[4] if x < 9 else blue[3]
            elif y == 7:
                col = glass[6] if x in (6, 8, 9) else blue[3]  # crisp total digits!
            elif y == 8:
                col = yel[5] if x in (8, 9) else glass[4]
            elif y == 9:
                col = glass[5] if x < 8 else glass[3]
            else:
                col = kuro[2]
            c.set(x, y, col)
    # Monitor stand post (x=7..8, y=11..13) resting on north counter deck
    c.hline(2, 13, 12, cw[2])
    c.rect(2, 13, 13, 14, white[5])
    c.set(1, 13, cw[1])
    c.set(1, 14, cw[1])
    c.set(14, 13, cw[0])
    c.set(14, 14, cw[0])
    c.vline(7, 11, 13, steel[5])
    c.vline(8, 11, 13, steel[2])
    # Compact black IC card reader terminal beside POS stand (x=10..12, y=12..14)
    c.rect(10, 12, 12, 14, kuro[1])
    c.set(11, 12, grn[5])
    c.set(11, 13, glass[5])

    # --- 2) 3/4 Top Conveyor Belt & Side Metal Rails (y=15..30, x=1..14) ---
    for y in range(15, 29):
        # Outer counter side outlines
        c.set(1, y, cw[1])
        c.set(14, y, steel[0])
        # Left Brushed Stainless Steel Rail (x=2..3)
        c.set(2, y, white[6] if (17 <= y <= 21) else steel[6])
        c.set(3, y, steel[5] if y < 24 else steel[4])
        # Right Brushed Stainless Steel Rail (x=12..13)
        c.set(12, y, steel[5] if y < 22 else steel[4])
        c.set(13, y, steel[3])

        # Center Black Rubber Conveyor Belt (x=4..11) recessed between rails
        for x in range(4, 12):
            if x == 4:
                # 1px inner rail shadow + optical belt sensor eye at y=16
                col = red[4] if y == 16 else kuro[0]
            elif y in (17, 20, 23, 26):
                # Subtle conveyor belt slat/roller sheen lines
                col = kuro[3] if x < 8 else kuro[2]
            else:
                col = asp[1] if (x < 7 and y < 23) else kuro[1]
            c.set(x, y, col)

    # Yellow "Next Customer" divider bar resting across front of belt (y=27, x=5..9)
    c.hline(5, 8, 27, yel[5])
    c.set(9, 27, yel[3])
    c.hline(5, 9, 28, kuro[0])

    # Brushed stainless front scanner/bagging sill & bullnose lip (y=29..30)
    c.set(1, 29, cw[1])
    c.hline(2, 13, 29, steel[5])
    c.set(14, 29, steel[1])
    c.set(1, 30, cw[2])
    c.hline(2, 12, 30, white[6])
    c.set(13, 30, white[5])
    c.set(14, 30, cw[0])

    # --- 3) South Vertical White Counter Front Body ("남쪽 앞면은 흰 몸통", y=31..43) ---
    c.hline(1, 14, 31, cw[1])  # crisp overhang shadow under front lip
    c.set(14, 31, cw[0])

    for y in range(32, 42):
        c.set(1, y, cw[1] if y < 38 else cw[0])
        c.set(14, y, cw[0])
        for x in range(2, 14):
            if x == 2:
                col = white[6] if y < 37 else white[5]
            elif x == 13:
                col = cw[2]
            elif y == 40:
                # Brushed stainless shopping-cart bumper strip
                col = steel[5] if x < 9 else steel[4]
            elif x < 8:
                col = white[5] if y < 37 else white[4]
            else:
                col = white[4] if y < 36 else cw[3]
            c.set(x, y, col)

    # Blue/Teal Illuminated Lane Plaque on Front Panel (x=4..11, y=34..38)
    c.rect(4, 34, 11, 38, steel[2])
    for py in range(35, 38):
        for px in range(5, 11):
            c.set(px, py, blue[3] if (px + py < 43) else teal[2])
    c.set(5, 35, grn[5])            # green "LANE OPEN" indicator light
    c.hline(7, 9, 36, white[6])     # crisp white lane marker bar

    # Recessed dark stainless toe-kick base (y=42..43, x=1..14)
    c.hline(1, 14, 42, kuro[2])
    c.set(14, 42, kuro[0])
    c.hline(1, 14, 43, kuro[0])

    return c.save("jp-ogv2-in-cv-checkout.png")


# =============================================================================
# 6. jp-ogv2-in-cv-back-shelf.png (32x32, 2x2) - Back-Wall Cigarette Rack
# =============================================================================
def gen_cv_back_shelf() -> Path:
    c = Canvas(32, 32)
    white, cw = R["white"], R["coolwhite"]
    kuro, steel = R["kuro"], R["steel"]
    midori, grn, teal = R["midori"], R["green"], R["teal"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    blue, navy, pnk, cream = R["blue"], R["navy"], R["pink"], R["cream"]

    # --- Ground Contact Shadow ---
    for y in range(29, 32):
        for x in range(2, 32):
            if y == 31 and (x < 4 or x > 30):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 30))
    for y in range(5, 30):
        c.shadow(30, y, inner=True)
        if y >= 8:
            c.shadow(31, y, inner=False)

    # --- 1) 3/4 Top Canopy Deck & Illuminated Header Fascia (y=1..6, x=2..29) ---
    c.hline(3, 28, 1, cw[1])
    for y in range(2, 5):
        c.set(2, y, cw[2] if y < 4 else white[5])
        c.set(29, y, cw[0])
        for x in range(3, 29):
            if y == 4:
                c.set(x, y, white[6] if x < 20 else white[5])
            elif x == 15:
                c.set(x, y, cw[3])  # subtle panel seam on 3/4 top canopy
            else:
                c.set(x, y, white[5] if x < 16 else cw[4])

    # Backlit Konbini Header Strip (y=5) & Under-Canopy Shadow (y=6)
    c.set(2, 5, cw[1])
    c.set(29, 5, cw[0])
    for x in range(3, 29):
        if 4 <= x <= 7:
            c.set(x, 5, grn[4])
        elif 8 <= x <= 10:
            c.set(x, 5, org[4])
        else:
            c.set(x, 5, cream[6] if (x % 3 != 0) else white[6])
    c.hline(2, 29, 6, kuro[1])
    c.set(2, 6, cw[1])
    c.set(29, 6, cw[0])

    # --- 2) Upper Cigarette Dispenser Grid (y=7..18, x=2..29) ---
    # Cabinet side uprights (x=2..3 and x=28..29) & center vertical mullion (x=15..16)
    for y in range(7, 19):
        c.set(2, y, cw[1])
        c.set(3, y, white[5])
        c.set(28, y, cw[3])
        c.set(29, y, cw[0])
        # Recessed dark rack interior behind packs
        for x in range(4, 28):
            c.set(x, y, kuro[1] if x not in (15, 16) else steel[3])

    # 24 Distinct 2x3 Cigarette Pack Columns across 3 Tiers x 8 Columns!
    # Left Bay columns at x = 4, 7, 10, 13 (separated by 1px dark pusher divider at 6, 9, 12)
    # Right Bay columns at x = 17, 20, 23, 26 (separated by 1px dark pusher divider at 19, 22, 25)
    col_xs = [4, 7, 10, 13, 17, 20, 23, 26]

    # Each pack tuple: (cap_col, body_lit, body_shd)
    tier_packs = [
        # Tier 1 (y=7..9): Classic Reds, Menthol Greens, Navy & Gold brands
        [
            (white[6], red[4], red[3]),        # Red flip-top
            (white[6], red[5], maple[3]),      # Crimson/white
            (cream[6], navy[3], navy[2]),      # Deep navy gold-cap
            (white[6], blue[4], blue[3]),      # Sky blue light
            (white[6], teal[4], teal[2]),      # Menthol aqua
            (white[6], grn[4], grn[2]),        # Menthol emerald
            (cream[5], kuro[4], kuro[2]),      # Charcoal Seven-Stars style
            (white[6], org[4], org[3]),        # Amber warm pack
        ],
        # Tier 2 (y=11..13): Berry/Capsule, Yellow, Blue & Craft brands
        [
            (white[6], blue[5], blue[3]),
            (cream[6], yel[5], yel[3]),        # Yellow pack
            (white[6], pnk[4], pnk[2]),        # Berry capsule pink
            (white[6], maple[4], maple[2]),    # Burgundy pack
            (cream[6], white[5], cw[3]),       # Silver/white ultra-light
            (white[6], red[4], red[2]),
            (white[6], grn[5], teal[3]),
            (cream[6], navy[4], blue[2]),
        ],
        # Tier 3 (y=15..17): Heated-tobacco sticks & pocket packs
        [
            (white[6], teal[5], teal[3]),
            (white[6], grn[4], midori[3]),
            (cream[6], org[5], red[3]),
            (white[6], blue[4], navy[2]),
            (white[6], pnk[5], pnk[3]),
            (cream[6], yel[4], org[3]),
            (white[6], cw[5], steel[4]),
            (white[6], red[5], red[3]),
        ],
    ]

    tier_ys = [7, 11, 15]
    for t_idx, ty in enumerate(tier_ys):
        packs = tier_packs[t_idx]
        for c_idx, px in enumerate(col_xs):
            cap_c, lit_c, shd_c = packs[c_idx]
            # Row 0 of pack: foil/flip-top cap + brand shoulder
            c.set(px, ty, cap_c)
            c.set(px + 1, ty, lit_c)
            # Row 1..2 of pack: lit left half & shaded right half for crisp 3D volume
            c.set(px, ty + 1, lit_c)
            c.set(px + 1, ty + 1, shd_c)
            c.set(px, ty + 2, lit_c)
            c.set(px + 1, ty + 2, shd_c)

        # Acrylic front pusher lip & miniature number/price tags below each tier (ty + 3)
        lip_y = ty + 3
        for x in range(3, 29):
            if x in (15, 16):
                c.set(x, lip_y, steel[4])
            elif x in col_xs:
                # Tiny yellow/dark slot number tag pip on the shelf rail
                c.set(x, lip_y, yel[4] if (x + t_idx) % 2 == 0 else kuro[3])
            else:
                c.set(x, lip_y, white[5] if x < 18 else cw[4])

    # --- 3) Protruding 3/4 Counter Ledge & Green Lower Drawers/Doors (y=19..29) ---
    # 3/4 Lower Worktop Ledge protruding 1px forward (x=1..29, y=19..20)
    c.set(1, 19, cw[1])
    c.hline(2, 28, 19, white[5])
    c.set(29, 19, cw[1])
    c.set(1, 20, cw[2])
    c.hline(2, 28, 20, white[6])
    c.hline(20, 28, 20, white[5])
    c.set(29, 20, cw[0])

    # Under-ledge shadow seam (y=21)
    c.hline(1, 29, 21, midori[0])

    # Konbini Sage-Green Lower Cabinet Frame & Drawers ("아래는 서랍 문", y=22..28)
    for y in range(22, 29):
        c.set(1, y, midori[1] if y < 26 else midori[0])
        c.set(2, y, midori[4] if y < 26 else midori[3])
        c.set(15, y, midori[0])  # center vertical split between left & right bays
        c.set(28, y, midori[2])
        c.set(29, y, midori[0])

    # Upper Shallow Utility Drawers: Left (x=3..14, y=22..24) & Right (x=16..27, y=22..24)
    for dx0, dx1, is_left in [(3, 14, True), (16, 27, False)]:
        c.hline(dx0, dx1, 22, midori[5] if is_left else midori[4])
        c.hline(dx0, dx1, 23, midori[3] if is_left else midori[2])
        c.hline(dx0, dx1, 24, midori[1])  # drawer horizontal seam groove
        # Centered silver drawer pull
        mx = (dx0 + dx1) // 2
        c.set(mx, 23, white[6])
        c.set(mx + 1, 23, steel[4])

    # Lower Cabinet Doors: Left (x=3..14, y=25..28) & Right (x=16..27, y=25..28)
    for dx0, dx1, is_left in [(3, 14, True), (16, 27, False)]:
        for y in range(25, 29):
            for x in range(dx0, dx1 + 1):
                if y == 25:
                    col = midori[4] if is_left else midori[3]
                elif y == 28 or x == dx1:
                    col = midori[2] if is_left else midori[1]
                else:
                    col = midori[3] if (is_left or x < 22) else midori[2]
                c.set(x, y, col)
    # Crisp vertical silver door handles flanking center seam (matching before_strip!)
    c.vline(13, 26, 27, white[6])
    c.vline(17, 26, 27, cw[5])

    # Dark recessed cabinet toe-kick base (y=29, x=2..29)
    c.hline(2, 29, 29, kuro[1])
    c.set(29, 29, kuro[0])

    return c.save("jp-ogv2-in-cv-back-shelf.png")


def main() -> None:
    outputs = [
        gen_cs_car_b(),
        gen_cushion_floor(),
        gen_cv_baskets(),
        gen_cv_coffee(),
        gen_cv_checkout(),
        gen_cv_back_shelf(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name:34s} -> {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
