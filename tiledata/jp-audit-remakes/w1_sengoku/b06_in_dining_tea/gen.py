#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku/b06_in_dining_tea.

Generates 6 Gold-standard 3/4 top-down RPG interior dining, tea & lighting objects:
  1. se-ogv2-in-chabudai.png  (16x32, 1x2) - Round polished zelkova wood low table (chabudai)
  2. se-ogv2-in-zataku.png    (32x32, 2x2) - Wide black-lacquered Edo banquet low table (zataku)
  3. se-ogv2-in-meal-tray.png (16x32, 1x2) - Legged lacquer meal tray (ozen) with ichiju-sansai meal
  4. se-ogv2-in-tea-set.png   (16x16, 1x1) - Japanese tea ceremony tray (chawan, chasen, tetsubin)
  5. se-ogv2-in-go-board.png  (16x32, 1x2) - Thick golden kaya-wood floor Go board (goban) + goke bowls
  6. se-ogv2-in-andon.png     (16x32, 1x2) - Edo standing paper lantern (kaku-andon) with glowing wick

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
# 1. se-ogv2-in-chabudai.png (16x32, 1x2) - Round Polished Zelkova Chabudai
# =============================================================================
def gen_in_chabudai() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    fw, cha, cream = R["floorwood"], R["cha"], R["cream"]

    # --- Ground Contact Shadow (elliptical pool under table + bottom-right offset) ---
    shadow_spans = [
        (26, 4, 13, True),
        (27, 3, 14, True),
        (28, 2, 14, True),
        (29, 3, 14, True),
        (30, 5, 13, False),
    ]
    for sy, sx0, sx1, is_in in shadow_spans:
        for sx in range(sx0, sx1 + 1):
            edge = sx in (sx0, sx1) and sy >= 29
            c.shadow(sx, sy, inner=(is_in and not edge))
    c.shadow(15, 27, inner=False)
    c.shadow(15, 28, inner=False)

    # --- Recessed Under-Table Cross-Battens (nuki) & Back Tucked Legs (y=22..26) ---
    c.hline(4, 11, 23, dw[1])
    c.hline(5, 10, 24, dw[0])
    # Glimpsed rear folding legs in deep shadow
    c.vline(5, 24, 26, dw[1])
    c.set(5, 26, dw[0])
    c.vline(10, 24, 26, dw[0])

    # --- Front Pair of Curved Folding Chabudai Legs (y=21..28) ---
    # Front-left curved leg (x=2..4, y=21..28) with sunlit keyaki outer knee
    fl_leg = [
        (3, 21, wood[2]), (4, 21, dw[1]),
        (2, 22, wood[3]), (3, 22, fw[3]),   (4, 22, wood[1]),
        (2, 23, fw[4]),   (3, 23, wood[3]), (4, 23, dw[1]),
        (2, 24, fw[3]),   (3, 24, wood[2]),
        (2, 25, wood[4]), (3, 25, wood[2]),
        (2, 26, wood[3]), (3, 26, wood[1]), (4, 26, dw[1]),
        (3, 27, wood[3]), (4, 27, dw[1]),
        (3, 28, wood[1]), (4, 28, dw[0]),
    ]
    for lx, ly, lcol in fl_leg:
        c.set(lx, ly, lcol)

    # Front-right curved leg (x=11..13, y=21..28) curving inward at toe
    fr_leg = [
        (11, 21, dw[1]),   (12, 21, wood[1]),
        (11, 22, wood[1]), (12, 22, wood[3]), (13, 22, dw[1]),
        (11, 23, dw[1]),   (12, 23, wood[3]), (13, 23, wood[0]),
        (12, 24, wood[2]), (13, 24, wood[1]),
        (12, 25, wood[2]), (13, 25, dw[1]),
        (11, 26, dw[1]),   (12, 26, wood[2]), (13, 26, dw[0]),
        (11, 27, wood[1]), (12, 27, dw[1]),
        (11, 28, dw[1]),   (12, 28, dw[0]),
    ]
    for lx, ly, lcol in fr_leg:
        c.set(lx, ly, lcol)

    # --- Thick Rounded Front Rim Skirt (molded keyaki edge, y=17..22) ---
    # 2px thick rounded bullnose rim following the front arc of the oval tabletop
    rim_pixels = [
        # Outer side transitions (x=1, 14)
        (1, 17, fw[3]),   (1, 18, wood[2]),
        (14, 17, wood[1]), (14, 18, dw[1]),
        # Shoulder curves (x=2, 13)
        (2, 18, fw[4]),   (2, 19, wood[2]),
        (13, 18, wood[2]), (13, 19, dw[1]),
        # Mid-front curves (x=3..4, 11..12)
        (3, 19, fw[4]),   (3, 20, wood[3]), (3, 21, dw[2]),
        (4, 19, fw[4]),   (4, 20, fw[3]),   (4, 21, wood[1]),
        (11, 19, fw[3]),  (11, 20, wood[2]), (11, 21, dw[1]),
        (12, 19, wood[3]), (12, 20, wood[1]), (12, 21, dw[0]),
        # Center-front molded rim & lower lip shadow (x=5..10, y=20..22)
        (5, 20, fw[4]),   (6, 20, fw[4]),   (7, 20, fw[3]),
        (8, 20, fw[3]),   (9, 20, wood[4]), (10, 20, wood[3]),
        (5, 21, wood[3]), (6, 21, wood[3]), (7, 21, wood[2]),
        (8, 21, wood[2]), (9, 21, wood[2]), (10, 21, wood[1]),
        (5, 22, dw[2]),   (6, 22, dw[1]),   (7, 22, dw[1]),
        (8, 22, dw[1]),   (9, 22, dw[1]),   (10, 22, dw[0]),
    ]
    for rx, ry, rcol in rim_pixels:
        c.set(rx, ry, rcol)

    # --- 3/4 Oval Polished Zelkova (Keyaki) Tabletop (x=1..14, y=10..19) ---
    oval_spans = {
        10: (5, 10),
        11: (3, 12),
        12: (2, 13),
        13: (1, 14),
        14: (1, 14),
        15: (1, 14),
        16: (1, 14),
        17: (2, 13),
        18: (3, 12),
        19: (5, 10),
    }
    for y, (x0, x1) in oval_spans.items():
        for x in range(x0, x1 + 1):
            # Back-most & side material-tinted wood outlines
            if y == 10:
                c.set(x, y, wood[3] if x <= 7 else wood[2])
                continue
            if y == 11 and x in (x0, x0 + 1, x1 - 1, x1):
                c.set(x, y, wood[3] if x < 8 else wood[2])
                continue
            if y == 12 and x in (x0, x1):
                c.set(x, y, fw[3] if x == x0 else wood[2])
                continue
            if y in (13, 14, 15, 16) and x == 1:
                c.set(x, y, fw[4] if y <= 14 else fw[3])
                continue
            if y in (13, 14, 15, 16) and x == 14:
                c.set(x, y, wood[2] if y <= 14 else wood[1])
                continue

            # Front-top sunlit beveled lip along the lower ellipse arc
            is_front_lip = (
                (y == 19)
                or (y == 18 and x in (3, 4, 11, 12))
                or (y == 17 and x in (2, 13))
            )
            if is_front_lip:
                c.set(x, y, cha[7] if x <= 7 else (cedar[6] if x <= 10 else fw[5]))
                continue

            # Polished warm keyaki plank grain + diagonal top-left specular sheen
            plank_seam = y in (13, 16)
            spec_band = 15 <= (x + y) <= 18 and x <= 9
            burl = ((x * 3 + y * 2) % 7 == 0)

            if spec_band and not plank_seam:
                col = cream[5] if (x + y == 16 and x <= 6) else cha[7]
            elif plank_seam:
                col = fw[4] if x <= 7 else fw[3]
            elif x + y <= 19:
                col = cedar[6] if not burl else fw[5]
            elif x >= 11 or y >= 17:
                col = fw[4] if ((x + y) % 2 == 0) else cha[5]
            else:
                col = fw[5] if not burl else cha[6]
            c.set(x, y, col)

    # Subtle keyaki cathedral wood-grain arc accents on tabletop
    c.set(8, 12, fw[4])
    c.set(9, 12, fw[4])
    c.set(6, 15, cha[6])
    c.set(10, 15, fw[3])
    c.set(11, 15, fw[3])

    return c.save("se-ogv2-in-chabudai.png")


# =============================================================================
# 2. se-ogv2-in-zataku.png (32x32, 2x2) - Black-Lacquered Edo Banquet Zataku
# =============================================================================
def gen_in_zataku() -> Path:
    c = Canvas(32, 32)
    kuro, dw, cha = R["kuro"], R["darkwood"], R["cha"]
    yel, red, maple, aka = R["yellow"], R["red"], R["maple"], R["aka"]
    white, cw, blue = R["white"], R["coolwhite"], R["blue"]

    # --- Ground Contact Shadow (wide banquet table footprint + right-side drop) ---
    for y in range(27, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and 3 <= x <= 29))
    for y in range(13, 30):
        c.shadow(30, y, inner=(y >= 24))
        if y >= 25:
            c.shadow(31, y, inner=False)

    # --- Recessed Back Legs (peeking in 3/4 perspective at y=23..26) ---
    for bx in (6, 23):
        c.vline(bx, 23, 26, dw[0])
        c.vline(bx + 1, 23, 25, kuro[0])
        c.set(bx, 26, R["ink"][0])

    # --- Sturdy Carved Waist Apron (koshi-ita) & Flared Corner Legs (y=19..29) ---
    # Front tabletop overhang thickness (y=19) & deep under-bevel shadow (y=20)
    c.hline(1, 29, 19, kuro[1])
    # Subtle vermilion-urushi inner molding gleam along front overhang
    c.hline(3, 27, 19, maple[2])
    for x in range(4, 26, 5):
        c.set(x, 19, red[2])
    c.hline(2, 28, 20, kuro[0])

    # Carved waisted apron across x=2..28, y=21..23 with 3 recessed sukashi-bori panels
    c.rect(2, 21, 28, 23, kuro[1])
    c.hline(4, 26, 21, kuro[2])
    # Openwork scroll cutouts (sukashi-bori) showing deep shadow + gold maki-e accents
    for px0, px1 in [(6, 11), (13, 17), (19, 24)]:
        c.rect(px0, 22, px1, 22, R["ink"][0])
        c.set(px0, 22, dw[1])
        c.set(px1, 22, dw[0])
    # Central gold mon / scroll emblem on center apron panel
    c.set(15, 21, yel[4])
    c.set(14, 22, yel[2])
    c.set(15, 22, yel[3])
    c.set(16, 22, yel[2])

    # Shaped lower apron rail (y=24, stepped up in middle for airy Edo banquet silhouette)
    c.hline(2, 8, 24, kuro[2])
    c.hline(9, 21, 23, kuro[2])
    c.hline(22, 28, 24, kuro[1])

    # Flared Cabriole / Karayou Left Corner Leg (x=1..5, y=20..29)
    left_leg = [
        (2, 20, kuro[2]), (3, 20, kuro[1]), (4, 20, kuro[0]),
        (1, 21, kuro[3]), (2, 21, yel[4]),  (3, 21, yel[2]),  (4, 21, kuro[1]),
        (1, 22, kuro[3]), (2, 22, kuro[2]), (3, 22, kuro[1]), (4, 22, kuro[0]),
        (1, 23, kuro[2]), (2, 23, kuro[2]), (3, 23, kuro[1]), (4, 23, kuro[0]),
        (1, 24, kuro[2]), (2, 24, kuro[3]), (3, 24, kuro[1]), (4, 24, kuro[0]),
        (2, 25, kuro[3]), (3, 25, kuro[2]), (4, 25, kuro[0]),
        (2, 26, kuro[2]), (3, 26, kuro[1]), (4, 26, kuro[0]),
        (2, 27, kuro[2]), (3, 27, kuro[1]), (4, 27, kuro[0]),
        (2, 28, kuro[1]), (3, 28, yel[3]),  (4, 28, yel[1]),  (5, 28, kuro[0]),
        (3, 29, kuro[1]), (4, 29, kuro[0]), (5, 29, kuro[0]),
    ]
    for lx, ly, lcol in left_leg:
        c.set(lx, ly, lcol)

    # Flared Cabriole / Karayou Right Corner Leg (x=25..29, y=20..29)
    right_leg = [
        (26, 20, kuro[1]), (27, 20, kuro[1]), (28, 20, kuro[0]),
        (26, 21, kuro[1]), (27, 21, yel[3]),  (28, 21, yel[2]),  (29, 21, kuro[0]),
        (26, 22, kuro[0]), (27, 22, kuro[2]), (28, 22, kuro[1]), (29, 22, kuro[0]),
        (26, 23, kuro[0]), (27, 23, kuro[2]), (28, 23, kuro[1]), (29, 23, kuro[0]),
        (26, 24, kuro[0]), (27, 24, kuro[2]), (28, 24, kuro[1]), (29, 24, kuro[0]),
        (26, 25, kuro[1]), (27, 25, kuro[2]), (28, 25, kuro[0]),
        (26, 26, kuro[1]), (27, 26, kuro[1]), (28, 26, kuro[0]),
        (26, 27, kuro[1]), (27, 27, kuro[1]), (28, 27, kuro[0]),
        (25, 28, kuro[0]), (26, 28, yel[2]),  (27, 28, yel[1]),  (28, 28, kuro[0]),
        (25, 29, kuro[0]), (26, 29, kuro[0]), (27, 29, kuro[0]),
    ]
    for lx, ly, lcol in right_leg:
        c.set(lx, ly, lcol)

    # --- 3/4 Top Plane: Glossy Black-Urushi Tabletop (x=1..29, y=9..18, 10px = 45%) ---
    # Outer mitered frame (kamachi)
    c.rect(1, 9, 29, 18, kuro[1])
    c.hline(2, 28, 9, kuro[1])
    c.set(1, 9, CLEAR)
    c.set(29, 9, CLEAR)
    c.vline(1, 10, 18, kuro[2])
    c.vline(29, 10, 18, kuro[0])

    # Fine gold fundame & vermilion-lacquer inner border around tabletop (x=2..28, y=10..17)
    c.hline(3, 27, 10, cha[4])
    for x in range(4, 27, 3):
        c.set(x, 10, yel[2])
    c.vline(2, 10, 17, cha[4])
    c.vline(28, 10, 17, aka[2])
    c.hline(3, 27, 17, aka[3])

    # Bright sunlit front-top black-urushi bevel lip at y=18 with gold edge trim!
    for x in range(2, 29):
        c.set(x, 18, kuro[4] if x < 16 else kuro[3])
    for gx in (5, 10, 15, 20, 25):
        c.set(gx, 18, yel[3] if gx < 20 else yel[2])

    # 4 Engraved Gold Corner Kanagu Fittings on Tabletop
    def gold_corner(gx: int, gy: int, bright: bool = True) -> None:
        c.set(gx, gy, yel[5] if bright else yel[4])
        c.set(gx + 1, gy, yel[3])
        c.set(gx, gy + 1, yel[3])
        c.set(gx + 1, gy + 1, yel[2] if bright else yel[1])

    gold_corner(2, 9, True)
    gold_corner(27, 9, False)
    gold_corner(2, 17, True)
    gold_corner(27, 17, False)

    # Mirror-Polished Jet Urushi Field (x=3..27, y=11..16) with Diagonal Specular Bands
    for y in range(11, 17):
        for x in range(3, 28):
            diag = x + y * 2
            # Primary broad diagonal reflection + secondary narrow sheen
            if 29 <= diag <= 32:
                col = kuro[4] if diag in (30, 31) and y <= 14 else kuro[3]
            elif diag == 35:
                col = kuro[3] if y <= 14 else kuro[2]
            elif x + y <= 18:
                col = kuro[2]
            elif x >= 22 and y >= 14:
                col = R["ink"][0]
            else:
                col = kuro[1] if ((x + y) % 5 == 0) else kuro[0]
            c.set(x, y, col)
    # Crisp pinpoint lacquer specular highlights
    c.set(7, 12, kuro[5])
    c.set(8, 12, kuro[5])
    c.set(6, 13, kuro[5])

    # --- Subtle Ceramic Sake Accent (Tokkuri Flask + 2 Ochoko Cups) on Right-Center ---
    # Mirror reflection directly on glossy black urushi (y=14..15)
    c.set(20, 14, kuro[2]); c.set(21, 14, blue[1]); c.set(22, 14, kuro[2])
    c.set(18, 15, kuro[2]); c.set(24, 14, kuro[2])

    # White-and-cobalt porcelain tokkuri sake flask (x=20..22, y=7..13)
    c.set(21, 7, white[6])                                             # flared lip
    c.set(20, 8, cw[2]);    c.set(21, 8, cw[5]);    c.set(22, 8, cw[1])  # slender neck
    c.set(20, 9, white[6]); c.set(21, 9, white[5]); c.set(22, 9, cw[3])  # upper shoulder
    c.set(20, 10, blue[4]); c.set(21, 10, blue[3]); c.set(22, 10, blue[1])  # indigo glaze band
    c.set(20, 11, white[6]); c.set(21, 11, cw[5]);  c.set(22, 11, cw[3])  # plump belly
    c.set(20, 12, cw[4]);   c.set(21, 12, cw[3]);   c.set(22, 12, cw[1])  # lower belly
    c.set(20, 13, cw[1]);   c.set(21, 13, cw[2]);   c.set(22, 13, kuro[2])  # foot ring

    # Tiny porcelain ochoko sake cup 1 (front-left of flask: x=17..18, y=13..14)
    c.set(17, 13, white[6]); c.set(18, 13, cw[4])
    c.set(17, 14, blue[3]);  c.set(18, 14, blue[2])

    # Tiny porcelain ochoko sake cup 2 (right of flask: x=24..25, y=12..13)
    c.set(24, 12, white[6]); c.set(25, 12, cw[4])
    c.set(24, 13, blue[3]);  c.set(25, 13, cw[2])

    return c.save("se-ogv2-in-zataku.png")


# =============================================================================
# 3. se-ogv2-in-meal-tray.png (16x32, 1x2) - Legged Ozen Meal Tray + Food
# =============================================================================
def gen_in_meal_tray() -> Path:
    c = Canvas(16, 32)
    red, maple, aka = R["red"], R["maple"], R["aka"]
    dw, kuro, wood, cedar = R["darkwood"], R["kuro"], R["wood"], R["cedar"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    blue, navy = R["blue"], R["navy"]
    org, yel, grn = R["orange"], R["yellow"], R["green"]

    # --- Ground Contact Shadow (y=27..30, x=2..15) ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(22, 29):
        c.shadow(15, y, inner=False)

    # --- Front Vertical Body & Butterfly Runner Feet of Ozen (y=21..29, x=1..14) ---
    # Upper lacquer tray side molding (y=21..22)
    c.hline(1, 14, 21, maple[2])
    c.set(1, 21, red[3]); c.set(14, 21, dw[1])
    c.hline(1, 14, 22, dw[1])
    c.set(2, 22, yel[3]); c.set(13, 22, yel[2])  # corner gold lacquer studs

    # Waisted arched cutout apron (y=23..25)
    c.hline(2, 13, 23, dw[2])
    c.set(1, 23, dw[1]); c.set(14, 23, dw[0])
    # Center arched opening (x=5..10, y=24..28) showing deep shadow under tray
    c.rect(5, 24, 10, 27, R["ink"][0])
    c.hline(5, 10, 24, dw[0])

    # Left & Right Chou-ashi (butterfly bracket) legged stands (y=24..29)
    for is_left, x0 in [(True, 2), (False, 11)]:
        for y in range(24, 29):
            c.set(x0, y, maple[2] if is_left else dw[2])
            c.set(x0 + 1, y, dw[2] if is_left else dw[1])
            c.set(x0 + 2, y, dw[1] if is_left else dw[0])
        # Flared bottom runner shoe (y=28..29)
        fx0 = 1 if is_left else 11
        fx1 = 4 if is_left else 14
        c.hline(fx0, fx1, 28, red[2] if is_left else maple[1])
        c.hline(fx0, fx1, 29, dw[1] if is_left else dw[0])

    # --- 3/4 Top Recessed Vermilion-and-Black Lacquer Tray (x=1..14, y=11..20) ---
    # Deep shaded urushi tray bed so every bowl/plate pops crisply
    c.rect(2, 12, 13, 19, dw[1])
    for y in range(12, 20):
        for x in range(2, 14):
            if (x + y) < 19:
                c.set(x, y, maple[1])
            elif x >= 11 or y >= 18:
                c.set(x, y, dw[0])
    # Raised vermilion-lacquer tray walls (x=1, x=14, y=11, y=20)
    c.hline(2, 13, 11, maple[2])
    c.vline(1, 11, 20, red[3])
    c.set(1, 11, red[2])
    c.vline(14, 11, 20, maple[1])
    c.set(14, 11, dw[1])
    # Crisp bright front-top raised tray lip (y=20)
    for x in range(1, 15):
        c.set(x, 20, red[4] if x < 10 else red[3])
    c.set(1, 20, yel[4])
    c.set(14, 20, yel[3])

    # --- Dish 1 (Upper-Right, x=6..13, y=10..14): Ceramic Plate + Grilled Fish ---
    # Blue-and-white rectangular sometsuke plate (x=6..13, y=11..14)
    c.rect(6, 11, 13, 14, cw[4])
    c.hline(6, 13, 11, blue[4])
    c.vline(6, 11, 14, cw[5])
    c.vline(13, 11, 14, blue[2])
    c.hline(6, 13, 14, blue[2])
    # Golden-brown grilled sea-bream / ayu fish (yakizakana) across x=7..13, y=11..13
    # Head on left (x=7), plump seared body (x=8..11), forked tail fin (x=12..13)
    c.set(8, 11, cedar[6]); c.set(9, 11, org[4]);   c.set(10, 11, cedar[5])
    c.set(7, 12, cedar[5]); c.set(8, 12, cream[5]); c.set(9, 12, wood[2])   # dark grill sear!
    c.set(10, 12, org[4]);  c.set(11, 12, cedar[4]); c.set(12, 12, cedar[5]); c.set(13, 11, org[3])
    c.set(7, 13, kuro[1])   # crisp fish eye/snout
    c.set(8, 13, grn[4])    # bright green shiso leaf garnish!
    c.set(9, 13, org[3]);   c.set(10, 13, wood[3]); c.set(12, 13, cedar[4])

    # --- Dish 2 (Front-Left, x=2..6, y=13..18): Indigo Bowl + Snowy White Rice ---
    # Fluffy mound of steamed white rice rising proudly at y=13..15
    c.set(3, 13, white[6]); c.set(4, 13, white[6]); c.set(5, 13, white[5])
    c.set(2, 14, cw[5]);    c.set(3, 14, white[6]); c.set(4, 14, white[6]); c.set(5, 14, white[5]); c.set(6, 14, cw[4])
    c.set(2, 15, navy[4]);  c.set(3, 15, white[6]); c.set(4, 15, white[5]); c.set(5, 15, cw[4]);    c.set(6, 15, navy[2])
    # Cobalt-blue porcelain rice bowl body (y=16..18)
    c.set(2, 16, blue[4]);  c.set(3, 16, blue[3]);  c.set(4, 16, navy[3]);  c.set(5, 16, navy[2]);  c.set(6, 16, navy[1])
    c.set(3, 17, navy[2]);  c.set(4, 17, navy[1]);  c.set(5, 17, navy[0])

    # --- Dish 3 (Front-Right, x=8..12, y=15..18): Red-Lacquer Miso Soup Bowl ---
    # Separated cleanly from rice bowl by x=7 dark tray gutter!
    c.set(9, 15, red[4]);   c.set(10, 15, red[3]);  c.set(11, 15, maple[3])
    # Warm miso broth + 1px white tofu cube (9,16) + 1px green negi scallion (11,16)!
    c.set(8, 16, red[4]);   c.set(9, 16, white[6]); c.set(10, 16, org[4]);  c.set(11, 16, grn[5]);  c.set(12, 16, maple[2])
    # Glossy vermilion bowl belly with crisp specular pixel at (9, 17)
    c.set(8, 17, red[3]);   c.set(9, 17, red[5]);   c.set(10, 17, red[3]);  c.set(11, 17, maple[2]); c.set(12, 17, maple[1])
    c.set(9, 18, maple[2]); c.set(10, 18, maple[1]); c.set(11, 18, dw[0])

    # --- Chopsticks (Hashi) on Front Margin (x=4..11, y=19) ---
    c.set(5, 19, yel[4])  # tiny gold/ceramic hashioki rest
    for hx in range(4, 12):
        if hx != 5:
            c.set(hx, 19, cream[6] if hx < 9 else cream[4])

    return c.save("se-ogv2-in-meal-tray.png")


# =============================================================================
# 4. se-ogv2-in-tea-set.png (16x16, 1x1) - Tea Ceremony Tray (Chawan & Tetsubin)
# =============================================================================
def gen_in_tea_set() -> Path:
    c = Canvas(16, 16)
    dw, kuro, cha = R["darkwood"], R["kuro"], R["cha"]
    steel, yel, org = R["steel"], R["yellow"], R["orange"]
    midori, grn, fol, teal = R["midori"], R["green"], R["foliage"], R["teal"]
    straw, cream, cedar = R["straw"], R["cream"], R["cedar"]

    # --- Ground Contact Shadow (y=13..15, x=2..15 & right edge x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(4, 14):
        c.shadow(x, 15, inner=False)
    for y in range(6, 14):
        c.shadow(15, y, inner=False)

    # --- Dark Urushi Lacquer Tea Tray (Bon, x=1..14, y=4..13) ---
    # 3/4 Top recessed dark mahogany/black urushi bed (y=4..10)
    c.rect(2, 5, 13, 10, dw[0])
    for y in range(5, 11):
        for x in range(2, 14):
            if (x + y) in (10, 11):
                c.set(x, y, dw[2])  # subtle diagonal lacquer sheen on tray bed
            elif x + y < 13:
                c.set(x, y, dw[1])
    # Raised outer tray rims
    c.hline(2, 13, 4, dw[2])
    c.vline(1, 5, 11, cha[3])
    c.set(1, 5, cha[4])
    c.vline(14, 5, 11, kuro[0])
    # Crisp sunlit front-top tray rim (y=11) with gold maki-e corner accents
    for x in range(1, 15):
        c.set(x, 11, cha[4] if x < 9 else cha[3])
    c.set(2, 11, yel[4]); c.set(3, 11, yel[2]); c.set(13, 11, yel[3])

    # Front vertical tray fascia (y=12) & low bracket feet (y=13)
    for x in range(1, 15):
        c.set(x, 12, dw[2] if x < 8 else dw[1])
    c.set(14, 12, dw[0])
    # Left & right feet + recessed under-tray shadow
    c.hline(2, 4, 13, dw[1])
    c.hline(5, 10, 13, R["ink"][0])
    c.hline(11, 13, 13, dw[0])

    # --- Vessel 1 (Back-Right, x=7..13, y=1..7): Cast-Iron Tetsubin Kettle ---
    # High arched wrought-iron handle (y=1..2)
    c.set(9, 1, kuro[3]); c.set(10, 1, steel[5]); c.set(11, 1, kuro[4]); c.set(12, 1, kuro[2])
    c.set(9, 2, kuro[2]); c.set(12, 2, kuro[1])
    # Flat iron lid + gleaming bronze/gold finial knob (y=3)
    c.set(9, 3, kuro[3]); c.set(10, 3, yel[5]); c.set(11, 3, org[3]); c.set(12, 3, kuro[2])
    # Plump hobnail (arare) cast-iron body + left spout + specular steel glint (y=4..7)
    c.set(7, 4, steel[4])  # crisp iron spout tip
    c.set(8, 4, kuro[4]); c.set(9, 4, steel[6]); c.set(10, 4, kuro[3]); c.set(11, 4, kuro[2]); c.set(12, 4, kuro[2]); c.set(13, 4, kuro[1])
    c.set(7, 5, kuro[2])   # spout underside
    c.set(8, 5, kuro[3]); c.set(9, 5, kuro[4]); c.set(10, 5, kuro[2]); c.set(11, 5, kuro[3]); c.set(12, 5, kuro[1]); c.set(13, 5, kuro[0])
    c.set(8, 6, kuro[2]); c.set(9, 6, kuro[2]); c.set(10, 6, kuro[1]); c.set(11, 6, kuro[2]); c.set(12, 6, kuro[0]); c.set(13, 6, kuro[0])
    c.set(9, 7, kuro[1]); c.set(10, 7, kuro[1]); c.set(11, 7, kuro[0]); c.set(12, 7, kuro[0])

    # --- Vessel 2 (Front-Left, x=2..6, y=5..9): Glazed Raku/Oribe Matcha Chawan ---
    # Separated cleanly by x=7 dark tray gutter!
    c.set(3, 5, midori[4]); c.set(4, 5, kuro[3]); c.set(5, 5, midori[3])
    # Frothy whisked emerald/jade matcha visible inside the bowl mouth (y=6..7)
    c.set(2, 6, midori[3]); c.set(3, 6, fol[6]);  c.set(4, 6, grn[5]);  c.set(5, 6, grn[4]);  c.set(6, 6, kuro[2])
    # Glazed ceramic specular highlight at (2, 7)!
    c.set(2, 7, teal[5]);   c.set(3, 7, midori[4]); c.set(4, 7, grn[3]); c.set(5, 7, kuro[2]); c.set(6, 7, kuro[1])
    c.set(2, 8, midori[2]); c.set(3, 8, midori[3]); c.set(4, 8, kuro[2]); c.set(5, 8, kuro[1]); c.set(6, 8, kuro[0])
    c.set(3, 9, kuro[2]);   c.set(4, 9, kuro[1]);   c.set(5, 9, kuro[0])

    # --- Vessel 3 (Front-Right, x=9..11, y=8..10): Golden Bamboo Chasen Whisk ---
    # Standing prongs-up on dark tray floor, separated from chawan by x=7..8!
    c.set(9, 8, cream[6]);  c.set(10, 8, straw[4]); c.set(11, 8, cream[5])  # fine bamboo tines
    c.set(9, 9, straw[4]);  c.set(10, 9, kuro[1]);  c.set(11, 9, straw[3])  # black thread waist
    c.set(10, 10, cedar[6]); c.set(11, 10, cedar[4])                        # bamboo handle base

    return c.save("se-ogv2-in-tea-set.png")


# =============================================================================
# 5. se-ogv2-in-go-board.png (16x32, 1x2) - Thick Golden Kaya Goban + Goke Bowls
# =============================================================================
def gen_in_go_board() -> Path:
    c = Canvas(16, 32)
    cream, straw, yel = R["cream"], R["straw"], R["yellow"]
    cedar, fw, wood, dw, cha = R["cedar"], R["floorwood"], R["wood"], R["darkwood"], R["cha"]
    white, cw, kuro = R["white"], R["coolwhite"], R["kuro"]

    # --- Ground Contact Shadow (under goban feet + under front-right goke bowl) ---
    for y in range(26, 30):
        for x in range(2, 15):
            if y == 29 and x < 4:
                continue
            c.shadow(x, y, inner=(y <= 28 and x <= 13))
    c.shadow(15, 27, inner=False)
    c.shadow(15, 28, inner=False)
    c.shadow(12, 30, inner=False)
    c.shadow(13, 30, inner=False)

    # --- Bowl 1 (Back-Left, x=1..5, y=7..11): Turned Chestnut Goke (Black Stones) ---
    c.set(2, 7, cha[4]);  c.set(3, 7, cha[5]);   c.set(4, 7, cha[3])
    c.set(1, 8, cha[5]);  c.set(2, 8, kuro[4]);  c.set(3, 8, kuro[1]); c.set(4, 8, kuro[0]); c.set(5, 8, cha[2])
    c.set(1, 9, cha[6]);  c.set(2, 9, cha[5]);   c.set(3, 9, cha[4]);  c.set(4, 9, cha[2]);  c.set(5, 9, wood[1])
    c.set(1, 10, wood[3]); c.set(2, 10, cha[3]); c.set(3, 10, cha[2]); c.set(4, 10, wood[1]); c.set(5, 10, dw[0])

    # --- Thick Solid Kaya-Wood Goban Block: Feet (y=25..28) & Timber Slab (y=20..24) ---
    # Under-board shadow bar & glimpsed back kuchinashi feet (y=25..26)
    c.hline(4, 10, 25, dw[0])
    c.set(5, 26, dw[0])
    c.set(9, 26, dw[0])

    # Front-left carved bulbous kuchinashi (gardenia-pod) foot (x=2..4, y=25..28)
    fl_foot = [
        (2, 25, wood[2]), (3, 25, fw[3]),   (4, 25, dw[1]),
        (2, 26, cedar[5]), (3, 26, fw[4]),  (4, 26, wood[2]),
        (2, 27, wood[4]), (3, 27, wood[2]), (4, 27, dw[1]),
        (2, 28, dw[1]),   (3, 28, wood[1]), (4, 28, dw[0]),
    ]
    for fx, fy, fcol in fl_foot:
        c.set(fx, fy, fcol)

    # Front-right carved kuchinashi foot (x=9..11, y=25..28)
    fr_foot = [
        (9, 25, dw[1]),   (10, 25, fw[3]),   (11, 25, wood[1]),
        (9, 26, wood[2]), (10, 26, fw[3]),   (11, 26, wood[1]),
        (9, 27, dw[1]),   (10, 27, wood[2]), (11, 27, dw[0]),
        (9, 28, dw[0]),   (10, 28, dw[1]),
    ]
    for fx, fy, fcol in fr_foot:
        c.set(fx, fy, fcol)

    # Massive 5px-thick golden kaya timber slab front face (x=1..13, y=20..24)
    # Authentic vertical masame end-grain striations
    c.hline(1, 13, 20, fw[4])
    c.set(1, 20, cedar[5]); c.set(12, 20, fw[3]); c.set(13, 20, wood[2])
    end_grain_cols = [
        cedar[4], fw[5], cedar[5], fw[4], cha[6], fw[4],
        cedar[5], fw[3], cha[5], fw[3], wood[4], fw[2], wood[1],
    ]
    for y in range(21, 24):
        for dx, base_col in enumerate(end_grain_cols):
            x = 1 + dx
            if y == 23 and x not in (1, 13):
                col = fw[3] if x < 8 else (fw[2] if x < 11 else wood[2])
            elif y == 22 and x in (3, 6, 9):
                col = yel[3] if x < 8 else fw[4]
            else:
                col = base_col
            c.set(x, y, col)
    # Bottom timber edge shadow molding (y=24)
    for x in range(1, 14):
        c.set(x, 24, wood[2] if x < 7 else (wood[1] if x < 12 else dw[1]))

    # --- 3/4 Top Playing Surface of Kaya Goban (x=1..13, y=11..19, 9px = 45% of goban) ---
    c.hline(1, 13, 11, cedar[3])
    c.set(13, 11, wood[3])
    for y in range(12, 19):
        c.set(1, y, cream[5] if y < 16 else cedar[6])
        c.set(13, y, cedar[3] if y < 16 else wood[3])
        for x in range(2, 13):
            # Subtle 3/4 grid intersections + warm golden kaya wood squares
            is_grid_x = (x in (3, 5, 7, 9, 11))
            is_grid_y = (y in (13, 15, 17))
            if is_grid_x and is_grid_y:
                col = cedar[3]  # crisp fine intersection point
            elif is_grid_x or is_grid_y:
                col = cedar[5] if (x + y < 22) else straw[3]
            else:
                if x + y <= 18:
                    col = cream[5] if ((x + y) % 2 == 0) else yel[5]
                elif x >= 10 and y >= 16:
                    col = straw[4]
                else:
                    col = straw[5] if ((x + y) % 2 == 0) else cedar[6]
            c.set(x, y, col)

    # Crisp sunlit front-top sharp edge of the golden kaya slab (y=19)
    for x in range(1, 14):
        if x == 1:
            c.set(x, 19, cedar[6])
        elif x == 13:
            c.set(x, 19, cedar[4])
        else:
            c.set(x, 19, cream[6] if x <= 9 else cream[5])

    # --- Active Mid-Game Go Stones (Clam-Shell White & Nachiguro Slate Black) ---
    white_stones = [
        (3, 13, white[6]), (4, 14, white[6]), (5, 13, cw[5]),
        (9, 15, white[6]), (10, 16, cw[5]), (6, 17, white[6]),
    ]
    black_stones = [
        (3, 14, kuro[1]), (5, 14, kuro[0]), (9, 13, kuro[1]),
        (11, 14, kuro[0]), (8, 16, kuro[1]), (5, 16, kuro[0]),
    ]
    for sx, sy, scol in white_stones + black_stones:
        c.set(sx, sy, scol)

    # --- Bowl 2 (Front-Right, x=11..15, y=24..28): Turned Chestnut Goke (White Stones) ---
    c.set(12, 24, cha[5]); c.set(13, 24, cha[6]);  c.set(14, 24, cha[4])
    c.set(11, 25, cha[5]); c.set(12, 25, white[6]); c.set(13, 25, white[5]); c.set(14, 25, cw[4]); c.set(15, 25, cha[2])
    c.set(11, 26, cha[6]); c.set(12, 26, cha[5]);  c.set(13, 26, cha[4]);  c.set(14, 26, cha[2]);  c.set(15, 26, wood[1])
    c.set(11, 27, wood[3]); c.set(12, 27, cha[3]); c.set(13, 27, cha[2]);  c.set(14, 27, wood[1]); c.set(15, 27, dw[0])
    c.set(12, 28, wood[1]); c.set(13, 28, dw[1]);  c.set(14, 28, dw[0])

    return c.save("se-ogv2-in-go-board.png")


# =============================================================================
# 6. se-ogv2-in-andon.png (16x32, 1x2) - Edo Standing Paper Lantern (Kaku-Andon)
# =============================================================================
def gen_in_andon() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha, fw = R["wood"], R["cedar"], R["darkwood"], R["cha"], R["floorwood"]
    cream, yel, org, red, white = R["cream"], R["yellow"], R["orange"], R["red"], R["white"]

    # --- Ground Contact Shadow + Subtle Warm Floor Lantern Spill (y=26..31) ---
    for y in range(28, 32):
        for x in range(2, 15):
            if y == 31 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 13))
    for y in range(25, 30):
        c.shadow(15, y, inner=False)
    # Warm amber lantern light kissing the floor directly in front of the base
    for gx in range(4, 9):
        c.set(gx, 30, wood[2] if gx in (4, 8) else cha[2])

    # --- Stepped Wooden Drawer Base (Hikidashi-dai, x=1..14, y=23..29) ---
    # 3/4 Base Tray Top (x=1..14, y=23..26) bathed in warm golden downward lantern light!
    c.hline(3, 14, 23, wood[3])
    c.hline(2, 13, 24, cedar[5])
    c.set(14, 24, wood[2])
    c.hline(1, 12, 25, cedar[6])
    # Warm pool of lantern light right under the open shade bottom
    for lx in range(4, 10):
        c.set(lx, 24, yel[4] if lx in (5, 6, 7) else org[5])
        c.set(lx, 25, org[5] if lx in (5, 6, 7) else cedar[6])
    # Front top bevel of base tray (y=26, x=1..11)
    for x in range(1, 12):
        c.set(x, 26, cedar[5] if x < 8 else fw[4])
    c.set(1, 26, cedar[6])

    # Front vertical drawer box (x=1..11, y=27..29) with tiny brass drawer pull
    c.rect(1, 27, 11, 29, dw[1])
    c.vline(1, 27, 29, wood[2])
    c.rect(2, 27, 10, 28, wood[3])
    c.hline(3, 9, 27, cha[3])
    c.set(6, 28, yel[4])  # brass/gold ring pull on oil-wick storage drawer!
    c.set(6, 29, dw[0])

    # Receding 3/4 right side of stepped base (x=12..14, y=24..28)
    base_side = [
        (12, 25, fw[3]),   (13, 25, wood[2]), (14, 25, dw[1]),
        (12, 26, wood[2]), (13, 26, wood[1]), (14, 26, dw[0]),
        (12, 27, wood[1]), (13, 27, dw[1]),   (14, 27, dw[0]),
        (12, 28, dw[1]),   (13, 28, dw[0]),
    ]
    for bx, by, bcol in base_side:
        c.set(bx, by, bcol)

    # --- 3D Kaku-Andon Frame Posts & Translucent Glowing Washi Shade (y=2..25) ---
    # 4 vertical corner posts descending into the base tray:
    #   Front-left: x=2 (y=6..25)
    #   Front-right: x=10 (y=6..25)
    #   Back-right: x=13 (y=3..23)
    c.vline(2, 7, 25, wood[3])
    c.vline(10, 7, 25, wood[3])
    c.vline(13, 4, 23, dw[1])
    # Post base tips resting on tray
    c.set(2, 25, wood[2]); c.set(10, 25, wood[2]); c.set(13, 23, dw[1])

    # --- Front Translucent Washi Paper Shade (x=3..9, y=9..21) ---
    # Upper panel (y=9..12): soft warm cream-gold glow
    front_rows = {
        9:  [cream[4], cream[5], cream[6], cream[6], cream[5], cream[4], yel[4]],
        10: [yel[4],   cream[5], cream[6], yel[5],   cream[5], yel[5],   org[5]],
        11: [yel[4],   yel[5],   cream[6], yel[5],   yel[5],   org[5],   org[4]],
        12: [org[5],   yel[5],   yel[5],   cream[6], yel[5],   org[5],   org[4]],
        # Middle panel (y=14..17): incandescent oil-wick flame core & oil saucer silhouette!
        14: [org[5],   yel[5],   yel[5],   white[6], yel[5],   yel[5],   org[5]],
        15: [org[4],   org[5],   white[6], white[6], yel[5],   org[5],   org[4]],
        16: [org[4],   yel[4],   org[3],   red[3],   org[3],   yel[4],   org[4]],  # abura-zara saucer!
        17: [org[4],   org[5],   yel[5],   org[3],   yel[5],   org[5],   org[4]],  # lamp stem
        # Lower panel (y=19..21): warm golden-amber downward wash
        19: [org[4],   org[5],   yel[5],   yel[5],   yel[5],   org[5],   org[3]],
        20: [org[3],   org[4],   org[5],   yel[5],   org[5],   org[4],   org[3]],
        21: [cha[5],   org[4],   org[4],   org[5],   org[4],   org[3],   cha[4]],
    }
    for y, cols in front_rows.items():
        for dx, col in enumerate(cols):
            c.set(3 + dx, y, col)

    # Slender horizontal cedar kumiko muntin bars on front shade (y=13, 18) & bottom rail (y=22)
    for my in (13, 18):
        for x in range(3, 10):
            c.set(x, my, cha[4] if x in (5, 6, 7) else wood[3])
    c.hline(2, 10, 22, wood[2])
    c.hline(4, 8, 22, cha[3])

    # Warm inner glow warming the front cedar posts (x=2, 10) near the flame core
    for wy in (13, 14, 15, 16):
        c.set(2, wy, fw[3])
        c.set(10, wy, fw[4])

    # --- Receding 3/4 Right-Side Washi Panel (x=11..12, y=6..21) ---
    for y in range(6, 21):
        if y in (12, 17):
            # Diagonal muntin bar stepping up toward back-right post
            c.set(11, y, wood[2])
            c.set(12, y - 1, dw[2])
            continue
        if 13 <= y <= 15:
            c.set(11, y, org[5])
            c.set(12, y, org[3])
        elif 9 <= y <= 16:
            c.set(11, y, org[4])
            c.set(12, y, org[2])
        else:
            c.set(11, y, cha[5] if y < 9 else org[3])
            c.set(12, y, cha[3] if y < 9 else org[2])
    # Bottom rail of receding right side (stepping from (10,22) -> (11,21) -> (12,20) -> (13,20))
    c.set(11, 21, wood[2])
    c.set(12, 20, dw[2])

    # --- 3/4 Open Top Frame & Arched Carrying Handle (x=2..13, y=2..8) ---
    # Back top rail (y=3..4, x=4..13)
    c.hline(4, 13, 3, wood[2])
    c.set(4, 3, cedar[4]); c.set(13, 3, dw[2])

    # Open illuminated lantern top well (x=4..12, y=4..7) looking down into warm glow!
    for y in range(4, 8):
        x_left = 4 if y == 4 else 3
        x_right = 12 if y <= 5 else 11
        for x in range(x_left, x_right + 1):
            c.set(x, y, yel[5] if (5 <= x <= 9 and y >= 5) else (org[5] if x < 10 else org[4]))

    # Left & Right 3/4 angled top rails
    c.set(3, 4, cedar[4]); c.set(3, 5, cedar[5]); c.set(2, 6, cedar[5]); c.set(2, 7, cedar[6])
    c.set(12, 4, wood[2]); c.set(12, 5, wood[3]); c.set(11, 6, cedar[3]); c.set(10, 7, cedar[5])

    # Front top rail (y=8, x=2..10)
    c.hline(2, 10, 8, cedar[5])
    c.set(2, 8, cedar[6]); c.set(10, 8, cedar[4])

    # Arched wooden carrying handle (totte) bridging across the open top (x=5..10, y=2..5)
    c.hline(6, 9, 2, cedar[6])
    c.set(6, 2, cedar[5]); c.set(9, 2, fw[4])
    c.set(5, 3, cedar[5]); c.set(6, 3, wood[3]); c.set(9, 3, wood[3]); c.set(10, 3, fw[3])
    c.set(5, 4, wood[4]);  c.set(10, 4, wood[2])

    return c.save("se-ogv2-in-andon.png")


def main() -> None:
    outputs = [
        gen_in_chabudai(),
        gen_in_zataku(),
        gen_in_meal_tray(),
        gen_in_tea_set(),
        gen_in_go_board(),
        gen_in_andon(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
