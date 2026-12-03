#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 11 (b11_gy).

Generates 6 Gold-standard 3/4 top-down RPG interior/balcony objects for `jp-city`:
  1. jp-ogv2-in-gy-shoe-cubby.png    (32x32, 2x2) - Kindergarten low wooden shoe cubby (2 units, 8 cubbies + tiny shoes)
  2. jp-ogv2-in-gy-upright-piano.png (32x32, 2x2) - Glossy black upright piano (top lid, sheet music, 2-3 keys, gold pedals)
  3. jp-ogv2-in-gy-cubby.png         (48x32, 3x2) - Kindergarten wooden cubby (3 bays / 12 slots, stickers, bags & yellow hats)
  4. jp-ogv2-in-gy-hoop-e.png        (32x64, 2x4) - Portable school basketball hoop facing East (wheeled blue base, boom, net)
  5. jp-ogv2-in-gy-hoop-w.png        (32x64, 2x4) - Portable school basketball hoop facing West (mirror geometry, TL lighting)
  6. jp-ogv2-in-h2-ac-outdoor.png    (16x16, 1x1) - White balcony AC outdoor condenser unit with circular fan grille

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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-gy-shoe-cubby.png (32x32, 2x2) - Kindergarten Wooden Shoe Cubby
# =============================================================================
def gen_shoe_cubby() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, blue, yel, pnk, grn, org, teal, fol = (
        R["red"], R["blue"], R["yellow"], R["pink"],
        R["green"], R["orange"], R["teal"], R["foliage"],
    )

    # --- Ground contact shadow (bottom-right offset) ---
    for y in range(28, 32):
        for x in range(3, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(13, 29):
        c.shadow(29, y, inner=True)
        if y >= 16:
            c.shadow(30, y, inner=False)

    # --- Outer cabinet silhouette & 3/4 right side face (x=1..29, y=7..29) ---
    c.hline(2, 27, 7, wood[0])          # back top dark-wood contour
    c.vline(1, 8, 28, wood[0])          # left dark-wood contour
    c.vline(29, 9, 28, wood[0])         # right dark-wood contour
    c.hline(2, 28, 29, wood[0])         # bottom base contour

    # Right 3/4 side wall (x=28, y=9..28)
    c.vline(28, 9, 13, cedar[3])
    c.vline(28, 14, 28, wood[2])
    c.set(28, 8, wood[1])

    # --- 3/4 Sunlit Wooden Top Plane (y=8..13, x=2..27) ---
    for y in range(8, 13):
        for x in range(2, 28):
            if y == 8:
                col = cedar[6] if x < 15 else cedar[5]
            elif y == 10:
                # Subtle horizontal plank grain + 2-section center join
                col = cedar[4] if (x % 7 != 0) else cedar[3]
            elif x <= 6 and y <= 11:
                col = cedar[6]
            elif x >= 23:
                col = cedar[4]
            else:
                col = cedar[5]
            c.set(x, y, col)
    # Subtle 2-unit join seam across top at x=14..15
    c.vline(15, 8, 12, cedar[4])
    c.set(15, 10, wood[3])

    # Front bullnose lip of top board (y=13)
    for x in range(2, 28):
        c.set(x, 13, cream[5] if x < 12 else (cedar[6] if x < 22 else cedar[5]))

    # Cute kindergarten entryway mini potted sprout & name-card tray on right corner (x=22..26, y=5..10)
    # Small pastel tray / tissue-wipe box (x=19..23, y=8..10)
    c.rect(19, 9, 22, 10, blue[3])
    c.hline(19, 22, 8, blue[4])
    c.set(20, 7, white[6])
    c.set(21, 7, white[5])
    c.set(20, 8, white[6])
    # Tiny ceramic cup with fresh green sprout (x=24..26, y=6..10)
    c.set(25, 5, fol[6])
    c.set(24, 6, fol[5]); c.set(25, 6, grn[4]); c.set(26, 6, fol[4])
    c.set(25, 7, fol[3])
    c.hline(24, 26, 8, white[6])
    c.set(24, 9, white[5]); c.set(25, 9, cw[3]); c.set(26, 9, cw[2])
    c.hline(24, 26, 10, cedar[3])  # tiny contact shadow on wood top

    # --- Recessed Cabinet Interior (2 Units x 2 Tiers = 8 Cubbies, y=14..26) ---
    c.rect(2, 14, 27, 26, dw[0])

    # Structural wooden stiles:
    # Left frame x=2, sub-divider x=8, center double-frame x=14..15, sub-divider x=21, right frame x=27
    c.vline(2, 14, 28, cedar[5])
    c.vline(8, 14, 26, cedar[3])
    c.vline(14, 14, 27, cedar[5])
    c.vline(15, 14, 27, wood[2])
    c.vline(21, 14, 26, cedar[3])
    c.vline(27, 14, 28, cedar[4])

    # Top overhang shadow (y=14)
    for x in range(3, 27):
        if x not in (8, 14, 15, 21):
            c.set(x, 14, dw[0])

    # Middle horizontal shelf (y=20) & under-shelf shadow (y=21)
    for x in range(2, 28):
        c.set(x, 20, cedar[5] if x < 16 else cedar[4])
    c.set(15, 20, wood[3])
    for x in range(3, 27):
        if x not in (8, 14, 15, 21):
            c.set(x, 21, dw[0])

    # Bottom shelf (y=26) & recessed kickboard plinth (y=27..28)
    for x in range(2, 28):
        c.set(x, 26, cedar[5] if x < 15 else cedar[4])
    c.rect(3, 27, 26, 28, wood[2])
    c.hline(3, 26, 27, wood[1])
    c.set(14, 27, wood[3]); c.set(14, 28, wood[3])
    c.set(15, 27, wood[1]); c.set(15, 28, wood[1])

    # Helper to draw a tiny pair of children's uwabaki or sneakers inside a 5px-wide cubby
    # Cubby columns start at x0 in (3, 9, 16, 22), width=5 (dx=0..4)
    def draw_shoe_pair(x0: int, y_floor: int, kind: str, accent: list[tuple[int, int, int, int]]) -> None:
        # Back warm wood wall glint behind shoes
        for dx in range(5):
            c.set(x0 + dx, y_floor - 3, dw[1])
            c.set(x0 + dx, y_floor - 2, dw[1] if dx == 2 else wood[1])
        # Center 1px gap between left and right shoe
        c.set(x0 + 2, y_floor - 1, dw[0])
        c.set(x0 + 2, y_floor, dw[1])

        for side, sx in enumerate((x0, x0 + 3)):
            if kind == "uwabaki":
                # Classic Japanese white indoor slipper with colored elastic band across vamp
                c.set(sx, y_floor - 2, white[4])
                c.set(sx + 1, y_floor - 2, dw[1])  # collar opening
                c.set(sx, y_floor - 1, accent[4])
                c.set(sx + 1, y_floor - 1, accent[3])
                c.set(sx, y_floor, white[6])
                c.set(sx + 1, y_floor, white[5] if side == 0 else cw[4])
            else:
                # Plump colorful kids' sneaker with white velcro strap & rubber toe/sole
                c.set(sx, y_floor - 2, accent[3])
                c.set(sx + 1, y_floor - 2, accent[2])
                c.set(sx, y_floor - 1, white[6])      # crisp white strap/laces
                c.set(sx + 1, y_floor - 1, accent[4])
                c.set(sx, y_floor, white[6])          # rubber toe cap
                c.set(sx + 1, y_floor, white[4])

    # Upper tier (y_floor = 19): 4 pairs of tiny shoes + tiny shelf color tags on y=20
    upper_specs = [
        (3, "uwabaki", red, red[4]),
        (9, "sneaker", blue, blue[4]),
        (16, "uwabaki", pnk, pnk[4]),
        (22, "sneaker", yel, yel[4]),
    ]
    for x0, kind, ramp, tag_col in upper_specs:
        draw_shoe_pair(x0, 19, kind, ramp)
        c.set(x0 + 2, 20, tag_col)

    # Lower tier (y_floor = 25): 4 pairs of tiny shoes + tiny shelf color tags on y=26
    lower_specs = [
        (3, "sneaker", grn, grn[4]),
        (9, "uwabaki", teal, teal[4]),
        (16, "sneaker", org, org[4]),
        (22, "uwabaki", blue, blue[4]),
    ]
    for x0, kind, ramp, tag_col in lower_specs:
        draw_shoe_pair(x0, 25, kind, ramp)
        c.set(x0 + 2, 26, tag_col)

    return c.save("jp-ogv2-in-gy-shoe-cubby.png")


# =============================================================================
# 2. jp-ogv2-in-gy-upright-piano.png (32x32, 2x2) - Glossy Black Upright Piano
# =============================================================================
def gen_upright_piano() -> Path:
    c = Canvas(32, 32)
    kuro, ink, navy = R["kuro"], R["ink"], R["navy"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    yel, red, maple, blue, conc = R["yellow"], R["red"], R["maple"], R["blue"], R["concrete"]

    # --- Ground contact shadow (bottom-right offset) ---
    for y in range(28, 32):
        for x in range(3, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(6, 29):
        c.shadow(29, y, inner=True)
        if y >= 12:
            c.shadow(30, y, inner=False)

    # --- Main Piano Cabinet Silhouette & 3/4 Right Side Wall (x=2..28, y=2..29) ---
    c.hline(3, 26, 2, kuro[0])          # rear top lid edge
    c.vline(2, 3, 15, kuro[0])          # upper left contour
    c.vline(28, 4, 28, kuro[0])         # outer 3/4 right contour
    c.vline(27, 3, 28, kuro[1])         # 3/4 right lacquer side wall
    c.set(27, 3, kuro[0])

    # --- 3/4 Glossy Top Lid (뚜껑 윗면, y=3..8, x=3..26) ---
    for y in range(3, 8):
        for x in range(3, 27):
            # Base dark ebony lacquer with top-left cool sheen
            if x <= 5:
                col = kuro[3]
            elif x >= 23:
                col = kuro[1]
            else:
                col = kuro[2]
            # Crisp diagonal polished-lacquer specular streaks
            d = x + y
            if d in (11, 12):
                col = kuro[6] if y <= 5 else kuro[5]
            elif d == 13 or d == 16:
                col = kuro[4]
            c.set(x, y, col)

    # Hinged front bullnose edge of top lid (y=8)
    for x in range(3, 27):
        if x in (6, 22):
            c.set(x, 8, yel[3])         # tiny brass lid hinge glints
        elif x < 14:
            c.set(x, 8, kuro[5])
        elif x < 23:
            c.set(x, 8, kuro[4])
        else:
            c.set(x, 8, kuro[3])

    # --- Upper Front Acoustic Panel & Music Desk (악보 받침 앞판, y=9..16) ---
    c.rect(3, 9, 26, 16, kuro[1])
    # Left & right vertical cabinet stiles
    c.vline(3, 9, 15, kuro[3])
    c.vline(4, 9, 15, kuro[2])
    c.vline(25, 9, 15, kuro[2])
    c.vline(26, 9, 15, kuro[0])
    # Framed recessed front panel bevel (x=5..24, y=10..15)
    c.hline(5, 24, 9, kuro[0])
    c.hline(5, 24, 10, kuro[3])
    c.vline(5, 10, 15, kuro[3])
    c.vline(24, 10, 15, kuro[0])
    # Subtle diagonal lacquer sheen on left panel recess
    c.set(6, 12, kuro[2]); c.set(7, 11, kuro[3]); c.set(7, 13, kuro[2]); c.set(8, 12, kuro[2])

    # Open Two-Page Children's Sheet Music Book on Music Stand (x=9..20, y=10..15)
    c.hline(8, 21, 15, kuro[4])         # music rest ledge
    c.set(9, 15, yel[3])                # left brass page-holder clip
    c.set(20, 15, yel[3])               # right brass page-holder clip
    c.hline(8, 21, 16, kuro[0])         # shadow under music ledge

    # Left page (x=10..14, y=10..14) & Right page (x=15..19, y=10..14)
    for y in range(10, 15):
        for x in range(10, 20):
            if x == 14:
                col = cream[3]          # center book spine crease
            elif x < 14:
                col = white[6] if y < 14 else cream[5]
            else:
                col = cream[6] if y < 13 else cream[4]
            c.set(x, y, col)
    # Musical staff/note rows & cheerful red/blue songbook accent
    c.set(10, 10, red[3])               # songbook cover corner peek
    c.set(19, 10, red[2])
    for sx in (11, 12, 13, 16, 17, 18):
        c.set(sx, 11, conc[3] if sx % 2 == 1 else cream[4])
        c.set(sx, 13, kuro[3] if sx in (11, 13, 16, 18) else conc[4])
    c.set(12, 12, blue[3])              # small pastel illustration spot on left page

    # --- Projecting Keybed, Cheek Blocks & Crisp 2-3 Keys (y=16..22, x=1..28) ---
    # Left cheek block (x=2..3, protruding 1px left with outline at x=1)
    c.vline(1, 17, 29, kuro[0])
    c.hline(2, 3, 16, kuro[5])
    c.rect(2, 17, 3, 21, kuro[3])
    c.vline(3, 17, 21, kuro[2])

    # Right cheek block (x=26..27)
    c.hline(26, 27, 16, kuro[4])
    c.rect(26, 17, 27, 21, kuro[2])
    c.vline(27, 17, 21, kuro[1])

    # Classic red wool felt strip at top of piano keys (y=17, x=4..25)
    for x in range(4, 26):
        c.set(x, 17, maple[4] if x < 15 else maple[3])

    # Ivory white keys base (y=18..21, x=4..25 = 22px wide)
    for x in range(4, 26):
        c.set(x, 18, white[6] if x < 22 else white[5])
        c.set(x, 19, white[6] if x < 23 else white[5])
        # Subtle vertical key-division rhythm on white key fronts (y=20..21)
        is_seam = (x in (6, 8, 11, 13, 15, 18, 20, 23))
        c.set(x, 20, cw[4] if is_seam else white[6])
        c.set(x, 21, cw[2] if is_seam else cw[5])

    # Raised glossy ebony black keys (y=18..19) in authentic 2 - 3 - 2 - 3 piano grouping!
    for bx in (5, 7, 10, 12, 14, 17, 19, 22, 24):
        c.set(bx, 18, kuro[3])          # crisp specular glint on top of black key
        c.set(bx, 19, kuro[0])          # deep ebony front tip of black key

    # Keybed front rail & central brass keyhole lock (y=22)
    for x in range(2, 28):
        c.set(x, 22, kuro[4] if x < 10 else (kuro[3] if x < 22 else kuro[2]))
    c.set(14, 22, yel[4])               # brass lock escutcheon

    # --- Lower Knee Panel, Front Support Legs & 3 Gold Pedals (y=23..29) ---
    c.hline(2, 27, 23, kuro[0])         # deep shadow directly under overhanging keybed
    c.rect(4, 24, 25, 28, kuro[1])      # recessed kneeboard panel
    # Subtle framed molding on lower knee panel
    c.hline(6, 23, 24, kuro[2])
    c.vline(6, 24, 27, kuro[2])
    c.set(7, 25, kuro[3]); c.set(8, 26, kuro[2])

    # Projecting front piano legs / toe blocks (left x=2..4, right x=25..27)
    c.rect(2, 23, 3, 28, kuro[3])
    c.vline(4, 24, 28, kuro[1])
    c.set(2, 23, kuro[4])
    c.set(2, 29, yel[2]); c.set(3, 29, kuro[0])  # left brass caster cup

    c.rect(25, 23, 26, 28, kuro[2])
    c.set(25, 23, kuro[3])
    c.set(25, 29, yel[2]); c.set(26, 29, kuro[0])  # right brass caster cup

    # Plinth base & recessed pedal aperture (y=27..29)
    c.hline(4, 24, 28, kuro[2])
    c.hline(4, 24, 29, kuro[0])
    c.rect(10, 27, 19, 29, kuro[0])     # dark pedal box cutout

    # 3 Gleaming Brass/Gold Pedals (soft, muffler/practice, damper: x=11, 14, 17)
    for px in (11, 14, 17):
        c.set(px, 27, yel[3])
        c.set(px, 28, yel[5])           # bright specular gold reflection
        c.set(px, 29, yel[4])           # projecting pedal toe

    return c.save("jp-ogv2-in-gy-upright-piano.png")


# =============================================================================
# 3. jp-ogv2-in-gy-cubby.png (48x32, 3x2) - Kindergarten 3-Bay / 12-Child Cubby
# =============================================================================
def gen_kindergarten_cubby() -> Path:
    c = Canvas(48, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    white, cw, cream, steel = R["white"], R["coolwhite"], R["cream"], R["steel"]
    red, blue, yel, pnk, grn, org, teal, navy = (
        R["red"], R["blue"], R["yellow"], R["pink"],
        R["green"], R["orange"], R["teal"], R["navy"],
    )

    # --- Ground contact shadow (bottom-right offset across 48px width) ---
    for y in range(28, 32):
        for x in range(3, 47):
            if y == 31 and (x < 5 or x > 45):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 45))
    for y in range(11, 29):
        c.shadow(46, y, inner=True)
        if y >= 15:
            c.shadow(47, y, inner=False)

    # --- Outer Wooden Frame & 3/4 Right Side Wall (x=2..45, y=6..29) ---
    c.hline(3, 43, 6, wood[0])          # rear top edge
    c.vline(2, 7, 28, wood[0])          # left darkwood outline
    c.vline(45, 8, 28, wood[0])         # right darkwood outline
    c.hline(3, 44, 29, wood[0])         # base outline

    # 3/4 Right side thickness (x=44, y=8..28)
    c.vline(44, 8, 12, cedar[3])
    c.vline(44, 13, 28, wood[2])
    c.set(44, 7, wood[1])

    # --- 3/4 Sunlit Wooden Top Plane across 3 Connected Bays (y=7..12, x=3..43) ---
    for y in range(7, 12):
        for x in range(3, 44):
            if y == 7:
                col = cedar[6] if x < 24 else cedar[5]
            elif y == 9:
                col = cedar[4] if (x % 8 != 0) else cedar[3]
            elif x < 14 and y <= 10:
                col = cedar[6]
            elif x > 36:
                col = cedar[4]
            else:
                col = cedar[5]
            c.set(x, y, col)

    # Visible modular bay join seams across the top plane at x=16..17 and x=29..30
    for jx in (16, 29):
        c.vline(jx, 7, 11, wood[3])
        c.vline(jx + 1, 7, 11, cedar[6] if jx == 16 else cedar[5])

    # Front bullnose lip of top board (y=12)
    for x in range(3, 44):
        if x in (16, 29):
            c.set(x, 12, cedar[4])
        elif x < 18:
            c.set(x, 12, cream[5])
        elif x < 34:
            c.set(x, 12, cedar[6])
        else:
            c.set(x, 12, cedar[5])

    # Neat folded craft mat / attendance book resting on right bay top (x=36..41, y=7..10)
    c.rect(36, 8, 41, 10, teal[3])
    c.hline(36, 41, 7, teal[4])
    c.hline(37, 40, 8, white[6])
    c.hline(36, 41, 10, wood[3])

    # --- 3 Modular Bays x (2 Cols x 2 Rows) = 12 Cubbies (y=13..27) ---
    c.rect(3, 13, 43, 27, dw[0])

    # Vertical wooden posts:
    # Left end-post x=3..4; Bay 1|2 post x=16..17; Bay 2|3 post x=29..30; Right end-post x=42..43
    c.vline(3, 13, 28, cedar[6])
    c.vline(4, 13, 28, cedar[5])
    c.vline(16, 13, 28, cedar[5])
    c.vline(17, 13, 28, wood[2])
    c.vline(29, 13, 28, cedar[5])
    c.vline(30, 13, 28, wood[2])
    c.vline(42, 13, 28, cedar[4])
    c.vline(43, 13, 28, cedar[3])

    # Sub-dividers inside each bay (x=10, 23, 36) -> 6 identical 5px columns:
    # Cols at x0 = 5, 11, 18, 24, 31, 37
    for sx in (10, 23, 36):
        c.vline(sx, 13, 27, cedar[3])

    # Upper sticker header bar (y=13), middle shelf & sticker bar (y=20), bottom shelf (y=27)
    for x in range(5, 42):
        if x not in (16, 17, 29, 30):
            c.set(x, 13, cedar[4] if x not in (10, 23, 36) else cedar[3])
    for x in range(3, 44):
        c.set(x, 20, cedar[5] if x < 29 else cedar[4])
        c.set(x, 27, cedar[5] if x < 29 else cedar[4])
    for jx in (16, 29):
        c.set(jx + 1, 20, wood[3])
        c.set(jx + 1, 27, wood[3])

    # Plinth kickboard (y=28)
    c.hline(4, 42, 28, wood[2])
    c.set(17, 28, wood[1]); c.set(30, 28, wood[1])

    col_xs = [5, 11, 18, 24, 31, 37]

    # --- Upper Tier (y=14..19): Color Stickers + 6 Plump Kindergarten Bags (색 가방) ---
    upper_bags = [
        # (sticker_col, bag_ramp, clasp_col)
        (pnk[4], grn, white[6]),
        (blue[4], blue, white[6]),
        (yel[4], red, yel[5]),
        (grn[4], navy, white[6]),
        (org[4], pnk, white[6]),
        (red[4], teal, yel[5]),
    ]
    for idx, x0 in enumerate(col_xs):
        st_col, bag, clasp = upper_bags[idx]
        # Non-text 2x1 color sticker badge centered on upper header rail (y=13)
        c.set(x0 + 1, 13, st_col)
        c.set(x0 + 2, 13, st_col)

        # Recessed cubby shadow ceiling & wood back
        for dx in range(5):
            c.set(x0 + dx, 14, dw[0])
            c.set(x0 + dx, 15, dw[1])
            c.set(x0 + dx, 19, wood[1])

        # Slight width/position variation so bags feel lived-in, never stamped
        bx = x0 if (idx % 2 == 0) else x0 + 1
        # Shoulder strap arch peeking at y=15
        c.set(bx + 1, 15, bag[2])
        c.set(bx + 2, 15, dw[0])
        c.set(bx + 3, 15, bag[1])
        # Rounded top flap (y=16..17, 4px wide)
        c.set(bx, 16, bag[4]); c.set(bx + 1, 16, bag[4]); c.set(bx + 2, 16, bag[3]); c.set(bx + 3, 16, bag[2])
        c.set(bx, 17, bag[3]); c.set(bx + 1, 17, clasp);  c.set(bx + 2, 17, bag[3]); c.set(bx + 3, 17, bag[1])
        # Lower plump bag body (y=18..19)
        c.set(bx, 18, bag[3]); c.set(bx + 1, 18, bag[2]); c.set(bx + 2, 18, bag[2]); c.set(bx + 3, 18, bag[1])
        c.set(bx, 19, bag[2]); c.set(bx + 1, 19, bag[1]); c.set(bx + 2, 19, bag[1]); c.set(bx + 3, 19, dw[1])

    # --- Lower Tier (y=21..26): Color Stickers + Hooks & Yellow Sun Hats (고리에 노란 모자) ---
    lower_stickers = [yel[4], red[4], teal[4], pnk[4], blue[4], grn[4]]
    hat_ribbons = [blue[3], red[3], navy[3], grn[3], blue[3], org[3]]

    for idx, x0 in enumerate(col_xs):
        # Non-text 2x1 color sticker badge for the lower 6 children on middle shelf (y=20)
        c.set(x0 + 1, 20, lower_stickers[idx])
        c.set(x0 + 2, 20, lower_stickers[idx])

        # Recessed lower cubby interior (y=21..26)
        for dy in range(21, 27):
            for dx in range(5):
                c.set(x0 + dx, dy, dw[0] if dy == 21 else (dw[1] if dy < 25 else wood[1]))

        # Crisp metal peg hook on back panel (y=22)
        hx = x0 + 2
        c.set(hx, 21, dw[0])
        c.set(hx, 22, steel[5])

        # Plump yellow kindergarten sun hat (노란 통원 모자) hanging from the hook!
        # Alternate 1px vertical hang offset on idx in (1, 4) for natural variety
        hy = 23 if idx not in (1, 4) else 24
        rib = hat_ribbons[idx]
        if hy == 23:
            # Crown dome (3px wide)
            c.set(x0 + 1, 23, yel[5])
            c.set(x0 + 2, 23, yel[5])
            c.set(x0 + 3, 23, yel[4])
            # Hatband ribbon & lower crown (3px wide)
            c.set(x0 + 1, 24, yel[4])
            c.set(x0 + 2, 24, rib)
            c.set(x0 + 3, 24, yel[3])
            # Flared sun-hat brim (5px wide across x0..x0+4)
            c.set(x0, 25, yel[4])
            c.set(x0 + 1, 25, yel[5])
            c.set(x0 + 2, 25, yel[4])
            c.set(x0 + 3, 25, yel[3])
            c.set(x0 + 4, 25, org[3])
            # Soft shadow under brim
            c.set(x0 + 1, 26, dw[0])
            c.set(x0 + 2, 26, dw[0])
            c.set(x0 + 3, 26, dw[0])
        else:
            # Hook stem visible one pixel longer at y=23, hat hanging slightly lower (y=24..26)
            c.set(hx, 23, yel[3])  # yellow hanging loop on hook
            c.set(x0 + 1, 24, yel[5])
            c.set(x0 + 2, 24, yel[5])
            c.set(x0 + 3, 24, yel[4])
            c.set(x0 + 1, 25, yel[4])
            c.set(x0 + 2, 25, rib)
            c.set(x0 + 3, 25, yel[3])
            c.set(x0, 26, yel[4])
            c.set(x0 + 1, 26, yel[5])
            c.set(x0 + 2, 26, yel[4])
            c.set(x0 + 3, 26, yel[3])
            c.set(x0 + 4, 26, org[3])

    return c.save("jp-ogv2-in-gy-cubby.png")


# =============================================================================
# 4 & 5. Portable School Basketball Hoops (32x64, 2x4) - East & West Facing
# =============================================================================
def _draw_portable_hoop(facing: str) -> Path:
    """Render portable wheeled gym basketball stanchion facing 'e' or 'w' with strict TL lighting."""
    assert facing in ("e", "w")
    c = Canvas(32, 64)
    blue, navy = R["blue"], R["navy"]
    steel, kuro = R["steel"], R["kuro"]
    white, cw, glass = R["white"], R["coolwhite"], R["glass"]
    org, red, yel = R["orange"], R["red"], R["yellow"]

    def mx(x_east: int) -> int:
        """Map canonical East-facing x coordinate to target facing."""
        return x_east if facing == "e" else (31 - x_east)

    # --- 1. Ground Contact Shadow (always offset bottom-right for top-left lighting!) ---
    if facing == "e":
        # Base spans x=3..16, overhang extends East -> shadow x=4..22, y=57..61
        for y in range(57, 62):
            for x in range(4, 23):
                if y == 61 and (x < 5 or x > 20):
                    continue
                if y == 57 and x > 18:
                    continue
                c.shadow(x, y, inner=(y <= 60 and x <= 19))
    else:
        # Base spans x=15..28 -> shadow offsets bottom-right to x=16..31, y=57..61
        for y in range(57, 62):
            for x in range(16, 31):
                if y == 61 and (x < 17 or x > 30):
                    continue
                c.shadow(x, y, inner=(y <= 60 and x <= 29))
        # Subtle floor cast shadow directly under overhanging West hoop (connected feel on base side)
        for x in range(12, 17):
            c.shadow(x, 59, inner=False)
            c.shadow(x, 60, inner=False)

    # --- 2. Wheeled Blue Weighted Base (바퀴 달린 파란 무게 받침, canonical x=3..16, y=42..59) ---
    bx0 = min(mx(3), mx(16))
    bx1 = max(mx(3), mx(16))
    # Rear push-handle bar on back of base (canonical x=3..5, y=40..43)
    hx0, hx1 = min(mx(3), mx(5)), max(mx(3), mx(5))
    c.vline(hx0, 40, 43, steel[4])
    c.vline(hx1, 40, 43, steel[2])
    c.hline(hx0, hx1, 40, steel[5])

    # Heavy rubber caster wheels under base (y=57..59)
    wheel_pairs = [(min(mx(4), mx(6)), max(mx(4), mx(6))), (min(mx(12), mx(14)), max(mx(12), mx(14)))]
    for wx0, wx1 in wheel_pairs:
        c.hline(wx0, wx1, 57, steel[4])         # caster fork bracket
        c.set(wx0, 58, kuro[3]); c.set(wx0 + 1, 58, steel[5]); c.set(wx1, 58, kuro[1])
        c.set(wx0, 59, kuro[1]); c.set(wx0 + 1, 59, kuro[2]); c.set(wx1, 59, kuro[0])

    # Base outer contour (navy[0] — deep blue-tinted outline, zero #000000!)
    c.hline(bx0 + 1, bx1 - 1, 42, navy[0])
    c.vline(bx0, 43, 56, navy[0])
    c.vline(bx1, 44, 56, navy[0])
    c.hline(bx0 + 1, bx1 - 1, 57, navy[0])

    # 3/4 Top Plane of Weighted Base (y=43..47, bx0+1 .. bx1-1) — strict TL light
    for y in range(43, 48):
        for x in range(bx0 + 1, bx1):
            rel = x - (bx0 + 1)
            if y == 43:
                col = blue[5] if rel < 7 else blue[4]
            elif y == 47:
                col = blue[5] if rel < 8 else (blue[4] if rel < 11 else blue[3])
            else:
                col = blue[4] if rel < 8 else blue[3]
            c.set(x, y, col)
    # Recessed ballast weight hatch detail on rear half of base top
    bal_x0, bal_x1 = min(mx(4), mx(7)), max(mx(4), mx(7))
    c.rect(bal_x0, 44, bal_x1, 46, steel[2])
    c.hline(bal_x0, bal_x1, 44, steel[4])

    # Front & 3/4 Right Side of Weighted Base (y=48..56) — strict TL light
    for y in range(48, 57):
        for x in range(bx0 + 1, bx1):
            rel = x - (bx0 + 1)
            if x == bx1 - 1:
                # Rightmost 3/4 vertical side thickness
                col = navy[1] if y >= 54 else blue[1]
            elif y >= 55:
                # Protective dark navy lower vinyl bumper skirt
                col = navy[2] if rel < 6 else navy[1]
            elif rel == 0:
                col = blue[4]
            elif rel < 7:
                col = blue[3]
            elif rel == 7:
                col = blue[1]   # vertical molded padding seam
            else:
                col = blue[2]
            c.set(x, y, col)

    # --- 3. Diagonal Steel Support Struts + Vertical Mast & Blue Safety Pad ---
    # Mast canonical center x=9..11 (3px steel mast), wrapped in 5px blue safety pad x=8..12 for y=28..44
    mast_x0 = min(mx(9), mx(11))    # 3px wide: mast_x0 .. mast_x0+2
    pad_x0 = mast_x0 - 1            # 5px wide: pad_x0 .. pad_x0+4

    # Diagonal front/rear bracing struts from base top into mast (y=38..45)
    for step in range(6):
        sy = 44 - step
        # Left strut
        lx = pad_x0 - 3 + (step // 2)
        if bx0 < lx < pad_x0:
            c.set(lx, sy, steel[5])
            c.set(lx, sy + 1, steel[2])
        # Right strut
        rx = pad_x0 + 7 - (step // 2)
        if pad_x0 + 4 < rx < bx1:
            c.set(rx, sy, steel[3])
            c.set(rx, sy + 1, steel[1])

    # Upper Painted Steel Mast (y=11..27, mast_x0 .. mast_x0+2) — TL lit on left!
    c.hline(mast_x0, mast_x0 + 2, 11, steel[2])
    c.set(mast_x0, 11, steel[5])    # top cap glint
    for y in range(12, 28):
        c.set(mast_x0 - 1, y, steel[0])         # crisp dark steel left contour
        c.set(mast_x0, y, steel[6] if y < 20 else steel[5])
        c.set(mast_x0 + 1, y, steel[3])
        c.set(mast_x0 + 2, y, steel[1])
        c.set(mast_x0 + 3, y, steel[0])         # crisp dark steel right contour

    # Thick Blue Safety Pole Pad (y=28..44, pad_x0 .. pad_x0+4) — cylindrical TL shading
    c.hline(pad_x0 + 1, pad_x0 + 3, 28, blue[5])
    for y in range(28, 45):
        c.set(pad_x0, y, navy[0])
        if y in (33, 39):
            # Horizontal safety pad strap seams
            c.set(pad_x0 + 1, y, blue[3])
            c.set(pad_x0 + 2, y, blue[2])
            c.set(pad_x0 + 3, y, blue[1])
        else:
            c.set(pad_x0 + 1, y, blue[5])
            c.set(pad_x0 + 2, y, blue[4] if y < 38 else blue[3])
            c.set(pad_x0 + 3, y, blue[2])
        c.set(pad_x0 + 4, y, navy[0])

    # --- 4. Extension Boom Arm & Diagonal Truss Brace (팔이 코트 쪽으로 뻗어, y=12..23) ---
    # Canonical East boom runs from mast (x=11) to rear of backboard (x=21)
    boom_xs = list(range(12, 22)) if facing == "e" else list(range(10, 20))
    for x in boom_xs:
        # Upper horizontal main boom arm (y=13..15)
        c.set(x, 12, steel[0])
        c.set(x, 13, steel[6])          # sunlit top edge
        c.set(x, 14, steel[3])          # steel core
        c.set(x, 15, steel[0])          # bottom shadow edge

    # Lower angled truss brace rising from mast (canonical x=12, y=23) to backboard mount (x=21, y=18)
    for i in range(10):
        tx = mx(12 + i)
        ty = 23 - (i * 5) // 9
        c.set(tx, ty - 1, steel[5])
        c.set(tx, ty, steel[2])
        c.set(tx, ty + 1, steel[0])

    # Bolted gusset plate & rear H-mount behind backboard (canonical x=21, y=10..21)
    mount_x = mx(21)
    c.vline(mount_x, 10, 21, steel[2])
    c.set(mount_x, 13, yel[4])          # top bolt glint
    c.set(mount_x, 18, yel[4])          # lower bolt glint
    c.set(mx(12), 14, yel[4])           # mast pivot bolt glint

    # --- 5. 3/4 Side-Profile Backboard (백보드 옆모습, canonical x=22..25, y=5..24) ---
    # Court-facing vertical plane is canonical x=25; rear frame is canonical x=22
    bb_left = min(mx(22), mx(25))
    bb_right = max(mx(22), mx(25))
    court_edge = mx(25)
    rear_edge = mx(22)

    # Top frame cap (y=5)
    c.hline(bb_left, bb_right, 5, cw[1])
    c.set(bb_left + 1, 5, white[6])

    # Backboard body (y=6..22): white perimeter frame + translucent tempered glass depth
    for y in range(6, 23):
        for x in range(bb_left, bb_right + 1):
            if x == bb_left:
                col = white[6] if facing == "w" else cw[2]
            elif x == bb_right:
                col = cw[1] if facing == "w" else white[6]
            else:
                # Inner 3/4 board plane: crisp white frame top/bottom + cool tempered glass center
                if y in (6, 22):
                    col = white[6]
                elif (x + y) % 4 == 0:
                    col = glass[6]      # diagonal glass sheen
                else:
                    col = glass[5] if y < 16 else cw[5]
            c.set(x, y, col)

    # Outer dark steel frame contour on rear side so backboard pops cleanly against any floor
    c.vline(rear_edge, 6, 22, steel[2] if facing == "e" else steel[1])

    # Iconic Red Shooter's Square Target Mark near lower court-facing side (y=16..20)
    sq_x0 = min(mx(24), mx(25))
    sq_x1 = max(mx(24), mx(25))
    c.hline(sq_x0, sq_x1, 16, red[3])
    c.vline(court_edge, 16, 20, red[4] if facing == "w" else red[3])
    c.hline(sq_x0, sq_x1, 20, red[3])

    # Blue Lower Backboard Safety Padding along bottom edge (y=23..24)
    for x in range(bb_left, bb_right + 1):
        c.set(x, 23, blue[4] if x <= (bb_left + 1) else blue[3])
        c.set(x, 24, navy[1] if x == bb_right else blue[1])

    # --- 6. Orange Breakaway Rim & Tapered Woven White Net (주황 링·흰 그물, y=20..30) ---
    # Canonical East rim spans x=25..30 (6px wide), mounted at x=25
    rim_x0 = min(mx(25), mx(30))
    rim_x1 = max(mx(25), mx(30))
    mount_rim_x = mx(25)

    # Heavy orange spring-box bracket at backboard face (y=20..22)
    c.set(mount_rim_x, 20, org[4])
    c.set(mount_rim_x, 21, org[3])
    c.set(mount_rim_x, 22, red[1])

    # 3/4 Oval Orange Rim (y=20..22, rim_x0 .. rim_x1)
    for x in range(rim_x0, rim_x1 + 1):
        if x in (rim_x0, rim_x1):
            c.set(x, 20, org[2])
            c.set(x, 21, org[5] if x == rim_x0 else org[3])
            c.set(x, 22, org[1])
        else:
            c.set(x, 20, org[5] if x <= rim_x0 + 3 else org[4])  # back sunlit arc
            c.set(x, 21, steel[1])                                # hollow rim interior mouth
            c.set(x, 22, org[4] if x <= rim_x0 + 3 else org[3])  # front lower arc

    # Crisp Tapered Diamond-Mesh White Net (y=23..29)
    # Upper net ring (y=23..24, 6px wide: rim_x0 .. rim_x1)
    for y in (23, 24):
        for dx in range(6):
            x = rim_x0 + dx
            if (dx + y) % 2 == 1:
                c.set(x, y, white[6] if dx < 4 else cw[5])       # lit white net cord
            elif dx in (0, 5):
                c.set(x, y, CLEAR)                               # tapered outer contour
            else:
                c.set(x, y, cw[2])                               # shaded rear cord mesh

    # Tapered mid-waist & bottom loops of net (y=25..29, 4px wide: rim_x0+1 .. rim_x0+4)
    nx0 = rim_x0 + 1
    for y in range(25, 29):
        for dx in range(4):
            x = nx0 + dx
            if (dx + y) % 2 == 0:
                c.set(x, y, white[6] if dx < 2 else cw[5])
            else:
                c.set(x, y, cw[2] if y < 28 else CLEAR)
    # Individual bottom net cord tips at y=29
    c.set(nx0, 29, white[6])
    c.set(nx0 + 2, 29, cw[5])
    c.set(nx0 + 3, 29, cw[4])

    return c.save(f"jp-ogv2-in-gy-hoop-{facing}.png")


def gen_hoop_e() -> Path:
    return _draw_portable_hoop("e")


def gen_hoop_w() -> Path:
    return _draw_portable_hoop("w")


# =============================================================================
# 6. jp-ogv2-in-h2-ac-outdoor.png (16x16, 1x1) - Balcony White AC Outdoor Unit
# =============================================================================
def gen_ac_outdoor() -> Path:
    c = Canvas(16, 16)
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    org, cream, teal = R["orange"], R["cream"], R["teal"]

    # --- Ground contact shadow (bottom-right offset, y=13..15, x=2..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 15, inner=False)
    for y in range(6, 15):
        c.shadow(14, y, inner=(y >= 10))
        if y >= 11:
            c.shadow(15, y, inner=False)

    # --- Outer Metal Cabinet Silhouette (x=1..13, y=2..13) ---
    c.hline(2, 12, 2, cw[0])            # top-back steel-tinted dark edge (zero #000000)
    c.vline(1, 3, 12, cw[0])            # left edge
    c.vline(13, 3, 12, steel[1])        # 3/4 right edge
    c.hline(2, 12, 13, steel[1])        # bottom cabinet edge

    # --- 3/4 Stamped Sheet-Metal Top Lid (y=3..5, x=2..12) ---
    for x in range(2, 13):
        c.set(x, 3, white[6] if x < 8 else white[5])
        # Stamped reinforcement ribs on top lid
        if x in (4, 5, 8, 9):
            c.set(x, 4, cw[4])
        else:
            c.set(x, 4, white[6] if x < 7 else white[5])
        c.set(x, 5, white[6] if x < 9 else cw[5])  # crisp front overhang lip
    # Right 3/4 lid bevel & side wall (x=12..13)
    c.set(12, 3, cw[3])
    c.vline(12, 6, 12, cw[3])           # right front corner bevel
    c.vline(13, 4, 12, cw[1])           # 3/4 shaded right side wall

    # --- Front Body Sheet Metal (x=2..11, y=6..12) ---
    for y in range(6, 13):
        for x in range(2, 12):
            if y == 6:
                col = cw[4]             # subtle overhang shadow under top lid
            elif x <= 4 and y <= 9:
                col = white[6]
            else:
                col = white[5] if y <= 10 else cw[4]
            c.set(x, y, col)

    # Vertical service panel seam (x=9) & right service louvers (x=10..11)
    c.vline(9, 6, 12, cw[2])
    c.set(10, 7, teal[3])               # crisp mini manufacturer badge
    c.set(11, 7, teal[2])
    c.hline(10, 11, 9, cw[2])           # side intake louver 1
    c.hline(10, 11, 11, cw[2])          # side intake louver 2

    # --- Circular Condenser Fan Grille (둥근 팬 그릴, x=2..8, y=6..12 — 7x7 circle) ---
    cx, cy = 5, 9
    for y in range(6, 13):
        for x in range(2, 9):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 6:
                # Deep dark circular fan cavity
                c.set(x, y, kuro[1])
            elif d2 <= 10:
                # Rounded outer grille bevel ring (shaded top-left inward)
                c.set(x, y, cw[1] if (x + y < cx + cy) else cw[3])

    # 3-Blade Condenser Fan + Center Hub + Fine Wire Grille Glints inside circle
    c.set(5, 9, steel[5])               # bright center spinner hub
    # Blade 1 (upper-left)
    c.set(4, 7, steel[3]); c.set(4, 8, steel[4]); c.set(3, 8, steel[2])
    # Blade 2 (upper-right)
    c.set(6, 7, steel[2]); c.set(7, 8, steel[3]); c.set(6, 8, steel[3])
    # Blade 3 (bottom)
    c.set(5, 10, steel[3]); c.set(5, 11, steel[2]); c.set(6, 10, steel[2])
    # Subtle wire-mesh protective guard glints across fan aperture
    c.set(3, 9, cw[3])
    c.set(7, 9, steel[4])
    c.set(4, 11, steel[3])

    # --- Side Brass Refrigerant Valve Cover & Insulated Pipe Stub (x=13..14, y=9..12) ---
    c.set(13, 8, cw[3])                 # plastic valve shroud top
    c.set(13, 9, cw[2])
    c.set(13, 10, org[3])               # brass service valve glint
    c.set(14, 10, cream[3])             # insulated refrigerant pipe bend
    c.set(14, 11, cream[2])
    c.set(14, 12, steel[1])

    # --- Anti-Vibration Rubber Mounting Feet (y=13..14) ---
    for fx in (2, 3, 10, 11):
        c.set(fx, 13, steel[2] if fx in (2, 10) else steel[1])
        c.set(fx, 14, kuro[1])

    return c.save("jp-ogv2-in-h2-ac-outdoor.png")


def main() -> None:
    generators = [
        gen_shoe_cubby,
        gen_upright_piano,
        gen_kindergarten_cubby,
        gen_hoop_e,
        gen_hoop_w,
        gen_ac_outdoor,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
