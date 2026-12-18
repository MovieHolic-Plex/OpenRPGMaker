#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b10_getabako.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-getabako.png      (32x32, 2x2) - Louvered double-door getabako shoe cabinet
  2. jp-ogv2-in-gy-ball-cart.png  (16x32, 1x2) - Wire-mesh gym basketball cart on 4 casters
  3. jp-ogv2-in-gy-score-board.png(16x32, 1x2) - Tabletop/stand flip scoreboard (red & blue bundles)
  4. jp-ogv2-in-gy-vault-box.png  (16x32, 1x2) - 5-tier wooden vaulting box (tobibako) w/ canvas top
  5. jp-ogv2-in-gy-wall-bars.png  (16x48, 1x3) - Hardwood gym stall bars / wall ladder (rokuboku)
  6. jp-ogv2-in-gy-curtain.png    (32x32, 2x2) - Deep burgundy velvet stage curtain w/ gold valance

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
# 1. jp-ogv2-in-getabako.png (32x32, 2x2) - Louvered Getabako Shoe Cabinet
# =============================================================================
def gen_getabako() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, fw = R["wood"], R["cedar"], R["darkwood"], R["floorwood"]
    steel, kuro, yel, red = R["steel"], R["kuro"], R["yellow"], R["red"]

    # --- Ground contact shadow (bottom & right 3/4 projection) ---
    for y in range(29, 32):
        for x in range(3, 31):
            if y == 31 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(10, 30):
        c.shadow(30, y, inner=(y >= 16))

    # --- Receding 3/4 Right Side Cabinet Wall (x=28..29, y=6..28) ---
    for y in range(6, 29):
        if y <= 14:
            c.set(28, y, wood[3] if y < 10 else wood[2])
            c.set(29, y, wood[1] if y < 12 else wood[0])
        else:
            c.set(28, y, wood[2] if (y % 3 != 0) else fw[2])
            c.set(29, y, wood[0])
    # Side horizontal molding & counter overhang wrap
    c.set(28, 14, cedar[4]); c.set(29, 14, wood[2])
    c.set(28, 15, dw[0]);    c.set(29, 15, dw[0])

    # --- Raised Rear Backsplash Gallery Lip (y=4..5, x=2..28) ---
    c.hline(3, 27, 4, wood[1])
    c.set(2, 5, wood[1]); c.set(28, 5, wood[1])
    for x in range(3, 28):
        c.set(x, 5, cedar[6] if x < 14 else (cedar[5] if x < 23 else cedar[4]))

    # --- 3/4 Varnished Hardwood Top Counter Plane (y=6..13, x=2..27) ---
    c.hline(3, 27, 6, wood[3])  # subtle shadow seam at foot of rear lip
    for y in range(7, 14):
        c.set(2, y, wood[1] if y < 11 else wood[0])  # left outer edge
        c.set(3, y, cedar[6] if y < 11 else cedar[5])  # sunlit left miter stile
        c.set(27, y, cedar[3])  # right miter stile
        for x in range(4, 27):
            # Subtle horizontal plank seam at y=10
            if y == 10:
                col = cedar[3] if (x % 5 != 0) else wood[4]
            else:
                grain = (x * 3 + y * 5) % 9
                if x + y < 19:
                    col = cedar[6] if grain not in (0, 4) else cedar[5]
                elif x > 21 and y > 10:
                    col = cedar[4] if grain != 2 else fw[3]
                else:
                    col = cedar[5] if grain not in (1, 6) else fw[4]
            c.set(x, y, col)

    # Small neat entrance key-tray on far-left corner (x=5..9, y=7..10), leaving counter open
    c.hline(6, 9, 10, wood[2])  # tray shadow on counter
    c.rect(5, 7, 9, 9, kuro[1])
    c.hline(5, 8, 7, kuro[3])
    c.set(5, 8, kuro[3]); c.set(9, 8, kuro[0])
    # Glinting brass house key + red fob inside tray
    c.set(6, 8, red[4])
    c.set(7, 8, yel[5])
    c.set(8, 8, yel[3])

    # --- Overhanging Front Counter Bullnose Lip (y=14) & Under-Shadow (y=15) ---
    c.set(1, 14, wood[1])
    for x in range(2, 28):
        c.set(x, 14, cedar[6] if x < 16 else cedar[5])
    c.set(1, 15, dw[1])
    c.hline(2, 27, 15, dw[0])

    # --- Front Cabinet Frame: Stiles, Rails & Twin Louvered Doors (y=16..27, x=2..27) ---
    # Base fill for cabinet front frame
    c.rect(2, 16, 27, 27, wood[3])
    c.vline(1, 16, 28, wood[0])  # crisp warm-dark outer left edge

    # Outer frame posts & center divider stile: x=2..3, x=14..15, x=26..27
    for y in range(16, 28):
        # Left post
        c.set(2, y, cedar[4] if y < 23 else cedar[3])
        c.set(3, y, wood[3])
        # Center divider post
        c.set(14, y, cedar[3] if y < 22 else wood[3])
        c.set(15, y, wood[2])
        # Right post
        c.set(26, y, cedar[3] if y < 21 else wood[3])
        c.set(27, y, wood[1])

    # Top & bottom cabinet rails (y=16 and y=27)
    for x in range(3, 27):
        c.set(x, 16, wood[3] if x < 16 else wood[2])
        c.set(x, 27, cedar[3] if x < 14 else wood[3])

    # Twin Louvered Doors: Left (x=4..13, y=17..26), Right (x=16..25, y=17..26)
    for dx0, dx1, is_left in [(4, 13, True), (16, 25, False)]:
        # Inset shadow at top & right of door leaf
        c.hline(dx0, dx1, 17, cedar[4] if is_left else cedar[3])
        c.hline(dx0, dx1, 26, wood[2] if is_left else wood[1])
        for y in range(17, 27):
            c.set(dx0, y, cedar[4] if is_left else cedar[3])
            c.set(dx1, y, wood[2] if is_left else wood[1])

        # Inner door stile band next to center divider (where handle sits)
        hx = dx1 - 1 if is_left else dx0 + 1
        for y in range(18, 26):
            c.set(hx, y, cedar[4] if y < 22 else wood[4])

        # Louver slat bay (7px wide): left door x=5..11, right door x=18..24
        lx0 = dx0 + 1 if is_left else dx0 + 2
        lx1 = dx1 - 2 if is_left else dx1 - 1
        for y in range(18, 26):
            is_slot = ((y - 18) % 2 == 1)
            for lx in range(lx0, lx1 + 1):
                if is_slot:
                    # Deep dark louver ventilation slot
                    c.set(lx, y, dw[0] if (lx > lx0 and lx < lx1) else wood[1])
                else:
                    # Sunlit angled wooden louver blade
                    if is_left and y <= 20:
                        c.set(lx, y, cedar[5] if lx < lx1 else cedar[4])
                    elif not is_left and y >= 22:
                        c.set(lx, y, fw[3] if lx > lx0 else cedar[4])
                    else:
                        c.set(lx, y, cedar[4])

        # Brushed steel vertical pull handle (3px tall + 1px drop shadow)
        c.set(hx, 20, steel[6])
        c.set(hx, 21, steel[4])
        c.set(hx, 22, steel[2])
        c.set(hx, 23, dw[1])

    # --- Recessed Toe-Kick Plinth & Block Feet (y=28..29) ---
    c.rect(2, 28, 28, 29, dw[0])
    # Solid wooden corner & center feet
    for fx0, fx1 in [(2, 4), (14, 15), (25, 28)]:
        c.hline(fx0, fx1, 28, cedar[3] if fx0 == 2 else wood[2])
        c.hline(fx0, fx1, 29, wood[1] if fx0 < 20 else wood[0])
    # Subtle warm wood toe-kick trim inside recess
    c.hline(5, 13, 28, dw[1])
    c.hline(16, 24, 28, dw[1])

    return c.save("jp-ogv2-in-getabako.png")


# =============================================================================
# 2. jp-ogv2-in-gy-ball-cart.png (16x32, 1x2) - Wire-Mesh Gym Basketball Cart
# =============================================================================
def gen_ball_cart() -> Path:
    c = Canvas(16, 32)
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    org, yel, brk, dw = R["orange"], R["yellow"], R["brick"], R["darkwood"]
    navy, blue, white = R["navy"], R["blue"], R["white"]

    # --- Ground Contact Shadow (y=28..31, x=2..15) ---
    for y in range(28, 32):
        for x in range(2, 15):
            if y == 31 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and 3 <= x <= 13))
    for y in range(25, 30):
        c.shadow(14, y, inner=(y >= 27))
        if y >= 28:
            c.shadow(15, y, inner=False)

    # --- 4 Swivel Caster Wheels (2 rear recessed, 2 front foreground) ---
    # Rear-left (x=4..5, y=25..27) & rear-right (x=12..13, y=25..27)
    for rx in (4, 12):
        c.set(rx, 25, steel[3]); c.set(rx + 1, 25, steel[1])
        c.set(rx, 26, kuro[2]);  c.set(rx + 1, 26, kuro[0])
        c.set(rx, 27, kuro[0]);  c.set(rx + 1, 27, kuro[0])

    # Front-left (x=2..3, y=26..29) & front-right (x=10..11, y=26..29)
    for fx in (2, 10):
        c.set(fx, 26, steel[5]); c.set(fx + 1, 26, steel[3])
        c.set(fx, 27, steel[4]); c.set(fx + 1, 27, kuro[1])
        c.set(fx, 28, kuro[3]);  c.set(fx + 1, 28, kuro[1])
        c.set(fx, 29, kuro[1]);  c.set(fx + 1, 29, kuro[0])

    # --- Helper: Sculpted Round 4x4 / 5x5 Basketball ---
    def draw_ball_5(bx: int, by: int, bright: bool = True) -> None:
        """Draw a crisp 5x5 round basketball with top-left specular & curved rib seam."""
        hi = yel[4] if bright else org[5]
        lit = org[4] if bright else org[3]
        mid = org[3] if bright else org[2]
        shd = org[2] if bright else org[1]
        rim = org[0] if bright else dw[1]
        seam = brk[1] if bright else dw[1]
        rows = [
            [None, rim,  rim,  rim,  None],
            [rim,  hi,   lit,  seam, rim],
            [rim,  lit,  seam, mid,  rim],
            [rim,  seam, mid,  shd,  rim],
            [None, rim,  rim,  rim,  None],
        ]
        for dy, r_cols in enumerate(rows):
            for dx, col in enumerate(r_cols):
                if col is not None:
                    c.set(bx + dx, by + dy, col)

    def draw_ball_4(bx: int, by: int, bright: bool = False) -> None:
        """Draw a compact 4x4 round basketball inside the cage."""
        hi = org[5] if bright else org[4]
        mid = org[3] if bright else org[2]
        shd = org[2] if bright else org[1]
        seam = brk[1]
        c.set(bx + 1, by, hi);      c.set(bx + 2, by, mid)
        c.set(bx, by + 1, hi);      c.set(bx + 1, by + 1, seam); c.set(bx + 2, by + 1, mid); c.set(bx + 3, by + 1, shd)
        c.set(bx, by + 2, mid);     c.set(bx + 1, by + 2, mid);  c.set(bx + 2, by + 2, seam); c.set(bx + 3, by + 2, shd)
        c.set(bx + 1, by + 3, shd); c.set(bx + 2, by + 3, org[0])

    # --- Rear Steel Basket Rim & Interior Cavity (y=8..25, x=1..14) ---
    c.hline(2, 13, 8, steel[2])
    c.rect(2, 11, 13, 24, dw[0])

    # --- Heaped Basketball Mound Rising Above Rim (y=3..12, back-to-front) ---
    draw_ball_5(7, 3, bright=True)   # high peak ball (back-right)
    draw_ball_5(2, 4, bright=True)   # back-left ball
    draw_ball_5(9, 6, bright=True)   # right-side heaped ball
    draw_ball_5(1, 7, bright=True)   # front-left heaped ball
    draw_ball_5(5, 6, bright=True)   # hero front-center basketball

    # --- Packed Basketballs Visible Inside Wire Cage (y=12..24, x=2..12) ---
    draw_ball_4(2, 12, bright=True)
    draw_ball_4(6, 13, bright=True)
    draw_ball_4(9, 12, bright=False)
    draw_ball_4(3, 16, bright=True)
    draw_ball_4(8, 16, bright=False)
    draw_ball_4(2, 20, bright=True)
    draw_ball_4(6, 20, bright=False)
    draw_ball_4(9, 20, bright=False)

    # --- 3/4 Tubular Steel Frame & Fine 1px Wire Mesh Overlay ---
    # Side receding rails at top (wrapping around ball mound)
    c.set(1, 9, steel[4]);  c.set(1, 10, steel[5])
    c.set(13, 9, steel[3]); c.set(14, 10, steel[2]); c.set(14, 11, steel[2])

    # Front horizontal tubular steel rim (passes IN FRONT of lower mound at y=11..12!)
    c.set(1, 11, steel[5])
    for x in range(2, 13):
        c.set(x, 11, steel[6] if x < 8 else steel[5])
        c.set(x, 12, steel[2] if x < 9 else steel[1])
    c.set(13, 11, steel[4]); c.set(13, 12, steel[2])

    # Vertical corner steel posts: front-left (x=1..2), front-right (x=12), rear-right (x=14)
    for y in range(12, 26):
        c.set(1, y, steel[1] if y > 13 else steel[2])
        c.set(2, y, steel[5] if y < 20 else steel[4])
        c.set(12, y, steel[4] if y < 19 else steel[3])
        c.set(14, y, steel[1] if y < 21 else steel[0])
    # Receding right-side mesh face (x=13, y=13..24)
    for y in range(13, 25):
        if y in (15, 18, 21):
            c.set(13, y, steel[2])
        elif c.get(13, y) == CLEAR:
            c.set(13, y, org[1] if (y % 2 == 0) else dw[0])

    # Bottom tubular steel chassis bar (y=24..25)
    c.hline(2, 12, 24, steel[2])
    for x in range(1, 13):
        c.set(x, 25, steel[5] if (2 <= x <= 7) else steel[3])
    c.set(13, 24, steel[3]); c.set(13, 25, steel[1])

    # Crisp 1px front wire mesh grid (verticals x=5, 9; horizontals y=15, 18, 21)
    for wx in (5, 9):
        for y in range(13, 24):
            c.set(wx, y, steel[4] if wx == 5 else steel[3])
    for wy in (15, 18, 21):
        for x in range(3, 12):
            c.set(x, wy, cw[3] if x in (5, 9) else (steel[4] if x < 8 else steel[3]))

    # Iconic blue-and-white school gym cart plate mounted at center (x=6..8, y=16..17)
    c.hline(6, 8, 16, blue[3])
    c.set(6, 16, white[5]); c.set(7, 16, blue[4])
    c.hline(6, 8, 17, navy[2])
    c.set(7, 17, white[5])

    return c.save("jp-ogv2-in-gy-ball-cart.png")


# =============================================================================
# 3. jp-ogv2-in-gy-score-board.png (16x32, 1x2) - Flip Scoreboard on Steel Stand
# =============================================================================
def gen_score_board() -> Path:
    c = Canvas(16, 32)
    steel, kuro, white, cw = R["steel"], R["kuro"], R["white"], R["coolwhite"]
    red, maple, blue, navy, yel = R["red"], R["maple"], R["blue"], R["navy"], R["yellow"]

    # --- Ground Contact Shadow (y=28..31, x=1..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, inner=(x <= 13))
        c.shadow(x, 30, inner=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, inner=False)
    c.shadow(14, 28, inner=False)

    # --- 3/4 Tubular Steel Stand & Stabilizer T-Feet (y=17..29) ---
    # Left & Right 3/4 stabilizer feet (y=26..29)
    for fx0 in (1, 9):
        # Back tip of foot (x=fx0+3..fx0+4, y=26)
        c.set(fx0 + 3, 26, kuro[2]); c.set(fx0 + 4, 26, kuro[0])
        # Angled steel foot bar (y=27..28)
        c.set(fx0 + 1, 27, steel[5]); c.set(fx0 + 2, 27, steel[5]); c.set(fx0 + 3, 27, steel[3])
        c.set(fx0 + 1, 28, steel[3]); c.set(fx0 + 2, 28, steel[2]); c.set(fx0 + 3, 28, kuro[1])
        # Front rubber floor cap (x=fx0..fx0+1, y=28..29)
        c.set(fx0, 28, kuro[2]); c.set(fx0, 29, kuro[1]); c.set(fx0 + 1, 29, kuro[0])

    # Lower horizontal steel stretcher bar connecting feet (x=4..9, y=27..28)
    c.hline(4, 9, 27, steel[5])
    c.hline(4, 9, 28, steel[2])

    # Twin vertical steel uprights: left (x=3..4), right (x=10..11), y=17..27
    for y in range(17, 27):
        if y == 17:
            # Cast shadow directly under scoreboard tray
            c.set(3, y, steel[1]); c.set(4, y, kuro[0])
            c.set(10, y, steel[1]); c.set(11, y, kuro[0])
        else:
            c.set(3, y, steel[5]); c.set(4, y, steel[2])
            c.set(10, y, steel[4]); c.set(11, y, steel[1])

    # Mid-height horizontal brace & center adjustment knob (y=22)
    c.hline(5, 9, 22, steel[4])
    c.hline(5, 9, 23, steel[1])
    c.set(7, 22, kuro[2]); c.set(7, 23, kuro[0])

    # --- 3/4 Folding Easel Scoreboard Housing (y=4..16, x=1..14) ---
    # Top 3/4 spine bevel (y=4, x=1..13)
    c.set(1, 4, kuro[2])
    for x in range(2, 13):
        c.set(x, 4, kuro[5] if x < 8 else kuro[4])
    c.set(13, 4, kuro[2])

    # Main dark slate easel board (x=1..13, y=5..15) + 3/4 receding A-frame depth (x=14)
    c.rect(1, 5, 13, 15, kuro[1])
    c.vline(1, 5, 15, kuro[3])   # lit left easel bezel
    c.vline(7, 5, 15, kuro[2])   # center divider strip
    c.vline(13, 5, 15, kuro[1])  # right front bezel
    c.vline(14, 5, 16, kuro[0])  # 3/4 receding right side of folding A-frame!

    # Protruding aluminum bottom card ledge (y=16, x=1..14)
    for x in range(1, 13):
        c.set(x, 16, steel[6] if x < 7 else steel[4])
    c.set(13, 16, steel[2])

    # --- Left Red & Right Blue Flip-Card Bundles (y=5..15) ---
    # Left Red Bundle (x=2..6)
    for y in range(5, 15):
        for x in range(2, 7):
            is_margin = (y in (5, 6, 14) or x in (2, 6))
            if is_margin:
                if x == 6 or y == 14:
                    c.set(x, y, cw[3] if y < 14 else white[4])
                else:
                    c.set(x, y, white[6] if (x + y < 11) else white[5])
            else:
                # Vibrant dimensional red color block (x=3..5, y=7..13, no numbers!)
                if y == 7 and x <= 4:
                    col = red[5]
                elif y <= 9:
                    col = red[4] if x < 5 else red[3]
                elif y == 10:
                    col = red[2]  # subtle horizontal flip-card sheen step
                elif y <= 12:
                    col = red[3] if x == 3 else red[2]
                else:
                    col = maple[2]
                c.set(x, y, col)
    # Stacked flip-sheet deck edges at bottom of left bundle (y=15, x=2..6)
    c.set(2, 15, white[2]); c.set(3, 15, red[2]); c.set(4, 15, white[3]); c.set(5, 15, red[1]); c.set(6, 15, cw[1])

    # Right Blue Bundle (x=8..12)
    for y in range(5, 15):
        for x in range(8, 13):
            is_margin = (y in (5, 6, 14) or x in (8, 12))
            if is_margin:
                if x == 12 or y == 14:
                    c.set(x, y, cw[2] if y < 14 else white[3])
                else:
                    c.set(x, y, white[6] if (x == 8 and y < 10) else white[5])
            else:
                # Vibrant dimensional royal-blue color block (x=9..11, y=7..13, no numbers!)
                if y == 7 and x <= 10:
                    col = blue[5]
                elif y <= 9:
                    col = blue[4] if x < 11 else blue[3]
                elif y == 10:
                    col = blue[2]
                elif y <= 12:
                    col = blue[3] if x == 9 else blue[2]
                else:
                    col = navy[2]
                c.set(x, y, col)
    # Stacked flip-sheet deck edges at bottom of right bundle (y=15, x=8..12)
    c.set(8, 15, white[2]); c.set(9, 15, blue[2]); c.set(10, 15, white[3]); c.set(11, 15, navy[2]); c.set(12, 15, cw[1])

    # Small yellow period/set marker tab on center divider (x=7, y=8..10)
    c.set(7, 8, yel[5])
    c.set(7, 9, yel[4])
    c.set(7, 10, yel[2])

    # --- 4 Top Metal Flip Rings Looping Over Spine (x=3, 5 and x=9, 11, y=3..5) ---
    for rx in (3, 5, 9, 11):
        c.set(rx, 3, steel[5] if rx < 8 else steel[4])  # arched ring top above spine
        c.set(rx, 4, white[6] if rx in (3, 9) else steel[6])  # bright metallic glint
        c.set(rx, 5, cw[1])  # ring hole shadow on upper white card

    return c.save("jp-ogv2-in-gy-score-board.png")


# =============================================================================
# 4. jp-ogv2-in-gy-vault-box.png (16x32, 1x2) - 5-Tier Wooden Vaulting Box
# =============================================================================
def gen_vault_box() -> Path:
    c = Canvas(16, 32)
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    wood, cedar, fw, dw = R["wood"], R["cedar"], R["floorwood"], R["darkwood"]
    kuro, steel = R["kuro"], R["steel"]

    # --- Ground Contact Shadow (y=29..31, x=1..15) ---
    for y in range(29, 32):
        for x in range(1, 15):
            if y == 31 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and 2 <= x <= 14))
    for y in range(23, 31):
        c.shadow(15, y, inner=(y >= 27))

    # --- Padded White Sailcloth Cushion Top (y=4..11, x=3..12) ---
    # Soft cool-grey canvas back edge (zero black!)
    c.hline(4, 11, 4, cw[1])
    # 3/4 Top Padded Canvas Surface (y=5..8, x=3..11) + receding right bevel (x=12)
    for y in range(5, 9):
        c.set(3, y, cw[2] if y == 5 else white[4])  # rounded left canvas shoulder
        c.set(12, y, cw[1] if y == 5 else cw[2])    # receding right padded side
        for x in range(4, 12):
            if x + y < 12:
                col = white[6]
            elif x >= 10:
                col = white[4]
            else:
                col = cream[6] if ((x + y) % 3 == 0) else white[5]
            c.set(x, y, col)

    # Plump front-top canvas roll (y=9) & tacked front canvas skirt (y=10)
    c.set(3, 9, cw[2])
    for x in range(4, 12):
        c.set(x, 9, white[6] if x < 9 else white[5])
    c.set(12, 9, cw[2])

    c.set(3, 10, cw[1])
    for x in range(4, 12):
        # Upholstery tack dots along lower canvas hem
        c.set(x, 10, steel[3] if (x in (5, 8, 10)) else (white[4] if x < 9 else cw[3]))
    c.set(12, 10, cw[0])

    # Crisp shadow seam directly beneath canvas cap (y=11)
    c.hline(3, 11, 11, wood[1])
    c.set(12, 11, wood[0])

    # --- 5 Widening Varnished Cedar/Hinoki Wooden Tiers (y=12..29) ---
    # Each tuple: (y0, y1, fx0, fx1, rx1, slot_x0, slot_x1)
    tiers = [
        (12, 15, 3, 11, 12, 6, 8),   # Tier 1 (top wooden section)
        (16, 19, 2, 11, 13, 6, 8),   # Tier 2 (steps out left & right)
        (20, 23, 2, 12, 13, 6, 8),   # Tier 3 (widens front-right)
        (24, 26, 1, 12, 14, 5, 8),   # Tier 4 (steps out left & right)
        (27, 29, 1, 12, 14, -1, -1), # Tier 5 (widest base w/ rubber corner pads)
    ]

    for t_idx, (y0, y1, fx0, fx1, rx1, sx0, sx1) in enumerate(tiers):
        for y in range(y0, y1 + 1):
            # Left outer wood edge (material-tinted dark wood)
            c.set(fx0, y, wood[2] if y == y0 else wood[1])
            # Front varnished cedar plank face (x=fx0+1 .. fx1)
            for x in range(fx0 + 1, fx1 + 1):
                is_corner_tenon = (x == fx0 + 1 or x == fx1)
                if y == y0:
                    # Sunlit top bevel / step-out shoulder of each wooden tier!
                    col = cedar[6] if x < (fx0 + fx1) // 2 + 1 else cedar[5]
                elif y == y1:
                    # Horizontal tier separation joint
                    col = wood[2] if t_idx < 4 else wood[0]
                elif is_corner_tenon:
                    # Finger-joint / dovetail corner tenon grain
                    col = wood[3] if ((y + x) % 2 == 0) else cedar[4]
                else:
                    col = cedar[5] if (x < 7 and t_idx < 3) else (cedar[4] if x < 10 else fw[3])
                c.set(x, y, col)

            # Receding 3/4 shaded right side face (x=fx1+1 .. rx1)
            for rx in range(fx1 + 1, rx1 + 1):
                if rx == rx1 and rx1 - fx1 >= 2:
                    c.set(rx, y, wood[0])
                elif y == y0:
                    c.set(rx, y, wood[3])
                elif y == y1:
                    c.set(rx, y, dw[0])
                else:
                    c.set(rx, y, wood[2] if rx == fx1 + 1 else wood[1])

        # Recessed oval handhold cutout on tiers 1..4
        if sx0 > 0:
            slot_y = y0 + 1
            for sx in range(sx0, sx1 + 1):
                c.set(sx, slot_y, dw[0])
                # Crisp lit lower lip of handhold cutout if tier is 4px tall
                if y1 - y0 >= 3:
                    c.set(sx, slot_y + 1, cedar[5] if sx < sx1 else cedar[4])

    # Heavy dark rubber floor-grip corner shoes on Tier 5 base (y=28..29)
    for gx in (1, 2, 11, 12):
        c.set(gx, 28, kuro[2] if gx in (1, 11) else kuro[1])
        c.set(gx, 29, kuro[0])
    c.set(13, 29, kuro[0]); c.set(14, 29, kuro[0])

    return c.save("jp-ogv2-in-gy-vault-box.png")


# =============================================================================
# 5. jp-ogv2-in-gy-wall-bars.png (16x48, 1x3) - Hardwood Gym Wall Bars (Rokuboku)
# =============================================================================
def gen_wall_bars() -> Path:
    c = Canvas(16, 48)
    wood, cedar, fw, dw = R["wood"], R["cedar"], R["floorwood"], R["darkwood"]
    cream, steel = R["cream"], R["steel"]

    # --- Ground Contact Shadow (y=45..47, x=1..15) ---
    for x in range(1, 15):
        c.shadow(x, 46, inner=(2 <= x <= 13))
    for x in range(2, 15):
        c.shadow(x, 47, inner=False)
    for y in range(42, 47):
        c.shadow(15, y, inner=(y >= 45))

    # --- Steel Wall-Mount Brackets (y=8..9, y=24..25, y=40..41) ---
    for by in (8, 24, 40):
        # Left wall bracket flange
        c.set(0, by, steel[2]); c.set(0, by + 1, steel[1])
        c.set(4, by, steel[5]); c.set(4, by + 1, steel[2])
        # Right wall bracket flange
        c.set(11, by, steel[4]); c.set(11, by + 1, steel[1])
        c.set(15, by, steel[1])

    # --- Two Tall Varnished Hardwood Uprights (x=1..3 and x=12..14, y=2..45) ---
    for y in range(2, 46):
        # Vertical lighting falloff from top-left gym clerestory windows
        if y < 18:
            l_front, r_front = cedar[6], cedar[5]
        elif y < 34:
            l_front, r_front = cedar[5], cedar[4]
        else:
            l_front, r_front = cedar[4], fw[3]

        # Subtle natural wood grain variation every 7px
        if (y * 3) % 11 == 0:
            l_front = cedar[4] if y >= 18 else cedar[5]

        # Left upright (x=1..3)
        c.set(1, y, wood[1] if y < 38 else wood[0])
        c.set(2, y, l_front)
        c.set(3, y, fw[3] if y < 30 else wood[3])

        # Right upright (x=12..14)
        c.set(12, y, r_front)
        c.set(13, y, wood[3] if y < 24 else wood[2])
        c.set(14, y, wood[0])

    # --- 3/4 Top Gusset Cheeks & Projecting Chin-Up Header Bar (y=2..6) ---
    # Sunlit 3/4 top bevels of the left & right uprights
    c.set(1, 2, wood[2]); c.set(2, 2, cream[5]); c.set(3, 2, cedar[6])
    c.set(12, 2, cedar[6]); c.set(13, 2, cedar[4]); c.set(14, 2, wood[1])
    # Rear upper tie beam between posts (y=3..4, x=4..11)
    c.hline(4, 11, 3, cedar[4])
    c.hline(4, 11, 4, wood[2])
    # Forward-projecting cylindrical chin-up bar (y=5..6, x=2..13)
    for x in range(2, 14):
        c.set(x, 5, cream[5] if (3 <= x <= 8) else cedar[6])
        c.set(x, 6, fw[3] if x < 10 else wood[3])
    # Pocket cast shadows under chin-up bar ends
    c.set(3, 7, wood[1]); c.set(12, 7, wood[1])

    # --- 9 Cylindrical Turned Hardwood Rungs (x=4..11, 2px tall every 4px) ---
    rung_ys = [10, 14, 18, 22, 26, 30, 34, 38, 42]
    for ry in rung_ys:
        # Dowel socket shadow on inner face of left upright
        c.set(3, ry, wood[2])
        c.set(3, ry + 1, wood[1])
        for x in range(4, 12):
            if x == 4:
                # Cast shadow from left post onto rung root
                c.set(x, ry, wood[3])
                c.set(x, ry + 1, wood[1])
            elif x == 11:
                c.set(x, ry, cedar[4])
                c.set(x, ry + 1, wood[1])
            else:
                # Crisp cylindrical roundness: bright sunlit top + warm shaded bottom
                top_col = cream[5] if (x <= 6 and ry <= 22) else (cedar[6] if x <= 8 else cedar[5])
                bot_col = fw[3] if x <= 8 else wood[3]
                c.set(x, ry, top_col)
                c.set(x, ry + 1, bot_col)

    # --- Flared Floor Anchor Shoes & Bottom Stabilizer Sill (y=44..45) ---
    # Left floor shoe (x=0..4) & Right floor shoe (x=11..14)
    c.hline(0, 4, 44, cedar[5]); c.set(0, 44, wood[2])
    c.hline(0, 4, 45, wood[1]);  c.set(2, 45, steel[4]); c.set(3, 45, steel[2])

    c.hline(11, 14, 44, cedar[4]); c.set(14, 44, wood[1])
    c.hline(11, 14, 45, wood[0]);  c.set(12, 45, steel[4]); c.set(13, 45, steel[2])

    # Low threshold tie-rail along wall base (x=5..10, y=44..45)
    c.hline(5, 10, 44, wood[3])
    c.hline(5, 10, 45, dw[0])

    return c.save("jp-ogv2-in-gy-wall-bars.png")


# =============================================================================
# 6. jp-ogv2-in-gy-curtain.png (32x32, 2x2) - Deep Burgundy Velvet Stage Curtain
# =============================================================================
def gen_curtain() -> Path:
    c = Canvas(32, 32)
    pink, maple, aka, red = R["pink"], R["maple"], R["aka"], R["red"]
    yel, org, dw, cha, ink = R["yellow"], R["orange"], R["darkwood"], R["cha"], R["ink"]

    # --- Stage Floor Grounded Shadow (y=30..31, full width x=0..31 for seamless tiling) ---
    c.hline(0, 31, 30, ink[0])
    c.hline(0, 31, 31, ink[1])

    # --- 3/4 Top Wooden Curtain Cornice / Pelmet Track (y=1..3, x=0..31) ---
    c.hline(0, 31, 1, dw[1])
    for x in range(32):
        # Subtle warm cornice top sheen + brass mounting studs every 8px
        if x % 8 == 3:
            c.set(x, 2, yel[4])
        else:
            c.set(x, 2, cha[4] if (x % 16 < 9) else cha[3])
        c.set(x, 3, yel[2] if (x % 2 == 0) else dw[1])

    # --- Scalloped Upper Velvet Valance (y=4..11, 4x 8px swags -> seamless x=0..31) ---
    for x in range(32):
        u = x % 8  # position inside 8px swag
        # Scallop bottom dip: deeper in center (u=2..5), higher at pleats (u=0,1,6,7)
        fringe_top = 9 if u in (2, 3, 4, 5) else 8
        fringe_bot = 11 if u in (3, 4) else (10 if u in (1, 2, 5, 6) else 9)

        # Pleated burgundy-plum velvet body of valance (y=4 .. fringe_top-1)
        for y in range(4, fringe_top):
            if u in (0, 7):
                col = maple[0] if u == 7 else pink[0]  # deep box-pleat crease
            elif u == 1:
                col = pink[2] if y <= 6 else pink[1]
            elif u == 2:
                col = pink[3] if y == 5 else pink[2]   # lush velvet sheen!
            elif u in (3, 4):
                col = pink[1] if y < fringe_top - 1 else maple[2]
            else:  # u in (5, 6)
                col = maple[1] if u == 5 else pink[0]
            c.set(x, y, col)

        # Embroidered gold brocade trim band along scalloped edge
        if u in (2, 5):
            c.set(x, fringe_top, red[3])
            c.set(x, fringe_top - 1, yel[4])
        else:
            c.set(x, fringe_top, yel[5] if u in (1, 3) else yel[3])

        # Hanging gold silk bullion fringe / tassels (금색 술)
        for fy in range(fringe_top + 1, fringe_bot + 1):
            if x % 2 == 0:
                c.set(x, fy, yel[5] if fy == fringe_top + 1 else yel[4])
            else:
                c.set(x, fy, org[3] if fy == fringe_top + 1 else yel[2])

    # --- Main Heavy Velvet Drapery (y=10..30, seamless 16px dual-fold period x2 = 32px) ---
    # 16px period contains two asymmetric organic folds:
    #   Fold A (9px wide: p=0..8) + Fold B (7px wide: p=9..15) -> non-robotic yet 100% tileable!
    fold_profile_16 = [
        # p: (shade_rank 0..5, hem_drop 0..1)
        (0, 0),  # 0: deep velvet trough
        (2, 0),  # 1: rising left flank
        (4, 1),  # 2: lit velvet crest (grazing highlight)
        (5, 1),  # 3: brightest velvet nap sheen
        (3, 1),  # 4: plush crimson-plum mid-crest
        (3, 1),  # 5: midbody
        (2, 1),  # 6: shaded right flank
        (1, 0),  # 7: deep burgundy recess
        (0, 0),  # 8: deep fold trough
        (2, 0),  # 9: rising flank of narrower fold B
        (4, 1),  # 10: lit velvet crest B
        (3, 1),  # 11: plush mid-crest B
        (2, 1),  # 12: right flank B
        (1, 0),  # 13: deep burgundy recess
        (1, 0),  # 14: inner shadow
        (0, 0),  # 15: shared trough wrapping into p=0!
    ]

    velvet_ramp = [
        ink[0],     # 0: deepest plum-velvet crease (#1a1226)
        maple[0],   # 1: dark wine shadow (#2c1024)
        maple[1],   # 2: rich dark burgundy (#4c1428)
        pink[1],    # 3: mid burgundy-plum (#6a3050)
        pink[2],    # 4: lit plum velvet (#984c6a)
        pink[3],    # 5: soft specular velvet nap (#c47088)
    ]

    for x in range(32):
        # Gentle 1px natural fabric sway halfway down while keeping x=0/31 wrap identical!
        for y in range(10, 31):
            if c.get(x, y) != CLEAR and y <= 11:
                continue  # preserve overhanging gold valance fringe!

            sway = 1 if (18 <= y <= 25) else 0
            p = (x + sway) % 16
            rank, hem_drop = fold_profile_16[p]

            y_hem = 29 + hem_drop
            if y > y_hem:
                continue  # leave grounded floor shadow visible in tucked-up fold troughs!

            # Deep 2px cast shadow directly beneath the overhanging valance fringe
            if y <= 13 and (
                c.get(x, y - 1) in (yel[5], yel[4], yel[2], org[3])
                or c.get(x, y - 2) in (yel[5], yel[4], yel[2], org[3])
            ):
                c.set(x, y, ink[0] if rank <= 2 else maple[0])
                continue

            # Woven gold stage-curtain lower border band (undulates with fold contour!)
            y_gold = y_hem - 2
            if y == y_gold:
                gold_col = yel[4] if rank >= 4 else (yel[3] if rank >= 2 else yel[1])
                c.set(x, y, gold_col)
                continue

            # Bottom velvet hem lip
            if y == y_hem:
                c.set(x, y, maple[1] if rank >= 3 else (maple[0] if rank >= 1 else ink[0]))
                continue

            # Vertical stage-lighting falloff (brightest velvet sheen at y=14..21, richer below)
            eff_rank = rank
            if rank == 5 and not (14 <= y <= 20 and x < 24):
                eff_rank = 4
            elif y >= 24 and eff_rank >= 3:
                eff_rank -= 1
            elif x >= 24 and y >= 21 and eff_rank >= 4:
                eff_rank -= 1

            # Subtle warm crimson-velvet undertone in midtones
            if eff_rank == 2 and ((x + y) % 3 == 0):
                col = aka[1]
            elif eff_rank == 3 and (y >= 22):
                col = aka[2]
            else:
                col = velvet_ramp[eff_rank]

            c.set(x, y, col)

    return c.save("jp-ogv2-in-gy-curtain.png")


def main() -> None:
    outputs = [
        gen_getabako(),
        gen_ball_cart(),
        gen_score_board(),
        gen_vault_box(),
        gen_wall_bars(),
        gen_curtain(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
