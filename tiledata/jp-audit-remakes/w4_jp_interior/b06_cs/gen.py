#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b06_cs.

Generates 6 Gold-standard 3/4 top-down RPG objects for `jp-city` indoor construction/parking:
  1. jp-ogv2-in-cs-fallen-board.png (32x32, 2x2) - Fallen formwork plywood & broken studs
  2. jp-ogv2-in-cs-tarp.png         (32x32, 2x2) - Blue-tarp covered construction materials
  3. jp-ogv2-in-cs-ramp-down.png    (32x48, 2x3) - Parking garage ramp going down
  4. jp-ogv2-in-cs-ramp-up.png      (32x48, 2x3) - Parking garage ramp going up
  5. jp-ogv2-in-cs-steel-beam.png   (48x32, 3x2) - Structural steel H-beam on timber skids
  6. jp-ogv2-in-cs-car-a.png        (32x64, 2x4) - Parked dusty white sedan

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
# 1. jp-ogv2-in-cs-fallen-board.png (32x32, 2x2) - Fallen Formwork Plywood
# =============================================================================
def gen_fallen_board() -> Path:
    c = Canvas(32, 32)
    cedar, wood, dw, fw = R["cedar"], R["wood"], R["darkwood"], R["floorwood"]
    cream, straw, conc, steel = R["cream"], R["straw"], R["concrete"], R["steel"]

    # --- Ground contact shadow (bottom-right under tilted plywood & broken studs) ---
    for y in range(21, 27):
        for x in range(5, 29):
            if y == 26 and (x < 7 or x > 27):
                continue
            c.shadow(x, y, inner=(y <= 25 and x <= 27))
    for y in range(13, 23):
        c.shadow(28, y, inner=(y < 21))
        if y >= 15:
            c.shadow(29, y, inner=False)
    # Shadow under foreground broken timber stud (x=14..30, y=26..30)
    for y in range(26, 30):
        for x in range(14, 31):
            if y == 29 and (x < 16 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 28 and x <= 29))
    # Shadow under protruding left broken stud (x=2..11, y=21..24)
    for y in range(21, 24):
        for x in range(2, 11):
            c.shadow(x, y, inner=(y == 21))

    # --- Broken Timber Stud #1 jutting from under left side (x=1..13, y=17..22) ---
    # Angled slightly down-left from under the propped formwork panel
    for x in range(3, 13):
        y_off = (12 - x) // 4
        yt = 17 + y_off
        c.set(x, yt, dw[2])
        c.set(x, yt + 1, cedar[6] if x < 9 else cedar[5])  # sunlit top bevel
        c.set(x, yt + 2, wood[4] if x < 8 else wood[3])    # front vertical face
        c.set(x, yt + 3, dw[1])                            # bottom dark wood edge
    # Splintered left break & pale wood end-grain fibers (x=1..3, y=18..22)
    c.set(1, 19, cedar[6])
    c.set(2, 18, dw[2]); c.set(2, 19, cream[5]); c.set(2, 20, cedar[5]); c.set(2, 21, wood[2])
    c.set(3, 19, cream[5]); c.set(3, 20, cedar[6])
    c.set(1, 21, straw[4])  # jutting splinter

    # --- Deep cavity shadow beneath propped plywood edge (y=21..24, x=6..26) ---
    for x in range(6, 27):
        y_front = 20 + (x - 4) // 11
        c.set(x, y_front + 2, dw[0])
        if 7 <= x <= 24:
            c.set(x, y_front + 3, R["ink"][0])

    # --- Tilted Formwork Plywood Sheet (거푸집 합판, x=4..27, y=6..23) ---
    # Skewed 3/4 geometry with jagged broken top-right corner
    for y in range(6, 22):
        # Left edge shifts slightly left as y increases (3/4 perspective)
        x_left = 6 - (y - 6) // 8
        # Top edge slopes gently down-right from y=6 (left) to y=8 (right)
        y_top_at_right = 7
        if y < 6:
            continue
        # Jagged broken top-right corner (깨진 모서리 around x=21..27, y=7..13)
        if y == 6:
            x_right = 15
        elif y == 7:
            x_right = 21
        elif y == 8:
            x_right = 22
        elif y == 9:
            x_right = 24
        elif y == 10:
            x_right = 23  # jagged inward notch!
        elif y == 11:
            x_right = 25
        elif y == 12:
            x_right = 26
        else:
            x_right = 27

        for x in range(x_left, x_right + 1):
            y_front = 19 + (x - 4) // 11
            if y > y_front:
                continue

            # Back/left/right outlines
            is_top_edge = (y == 6 and x <= 15) or (y == 7 and 16 <= x <= 21)
            if is_top_edge:
                c.set(x, y, wood[2] if x < 14 else wood[1])
                continue
            if x == x_left:
                c.set(x, y, wood[2] if y < 14 else wood[1])
                continue

            # Jagged broken corner exposed inner veneer plies (x near x_right on y=8..13)
            if 8 <= y <= 13 and x >= x_right - 1:
                if x == x_right:
                    c.set(x, y, wood[2] if (y % 2 == 0) else cedar[5])
                else:
                    c.set(x, y, cream[5] if (y % 2 == 0) else cedar[6])
                continue
            if x == x_right:
                c.set(x, y, wood[1])
                continue

            # Crisp sunlit front-top lip of plywood
            if y == y_front:
                c.set(x, y, cedar[6] if x < 17 else cedar[5])
                continue

            # Top surface: warm amber/ochre formwork plywood with flowing wood grain waves
            grain = ((x * 2 + y * 5) // 4 + (x // 5)) % 5
            lit = (x + y) < 23
            shd = (x + y) > 36
            if lit:
                col = cedar[6] if grain == 0 else (fw[5] if grain in (1, 2) else cedar[5])
            elif shd:
                col = cedar[4] if grain in (0, 1) else (fw[4] if grain == 2 else wood[4])
            else:
                col = cedar[5] if grain in (0, 3) else (fw[5] if grain == 1 else cedar[4])
            c.set(x, y, col)

    # Dried concrete mortar residue smears on formwork face (거푸집 시멘트 자국)
    mortar_spots = [
        (8, 9, conc[5]), (9, 9, conc[6]), (10, 9, conc[4]), (9, 10, conc[5]), (11, 10, conc[4]),
        (16, 15, conc[4]), (17, 15, conc[5]), (18, 15, conc[4]), (17, 16, conc[3]),
        (22, 17, conc[4]), (23, 17, conc[5]),
    ]
    for mx, my, mcol in mortar_spots:
        c.set(mx, my, mcol)

    # Formwork tie-rod separator holes (세퍼레이터 구멍) + steel washer glints
    for hx, hy in [(9, 12), (18, 11), (10, 17), (21, 16)]:
        c.set(hx, hy, dw[0])
        c.set(hx - 1, hy, steel[4])
        c.set(hx, hy - 1, wood[3])

    # Laminated multi-ply front thickness (2px vertical edge below y_front)
    for x in range(4, 28):
        y_front = 19 + (x - 4) // 11
        # Ply layer 1: alternating veneer edge
        c.set(x, y_front + 1, cedar[4] if (x % 3 != 0) else wood[3])
        # Ply layer 2: dark bottom laminated edge
        c.set(x, y_front + 2, dw[1] if x < 25 else dw[0])
    # Right side laminated edge (x=27, y=13..22)
    for y in range(13, 22):
        c.set(27, y, wood[1] if (y % 2 == 0) else dw[1])

    # Protruding bent formwork nails on plywood surface
    c.set(14, 13, steel[6]); c.set(14, 14, steel[3]); c.set(15, 14, wood[2])
    c.set(23, 14, steel[5]); c.set(24, 15, wood[2])

    # --- Broken Timber Stud #2 in foreground with crisp square end-grain (x=13..29, y=23..28) ---
    # Jagged splintered left break (x=13..15, y=24..27)
    c.set(13, 25, straw[4])
    c.set(14, 24, cedar[6]); c.set(14, 25, cream[5]); c.set(14, 26, wood[3])
    c.set(15, 24, dw[2]); c.set(15, 25, cedar[6]); c.set(15, 26, cedar[4]); c.set(15, 27, dw[1])

    # Long timber body sloping very slightly down-right (x=16..26)
    for x in range(16, 27):
        yb = 24 + (1 if x >= 22 else 0)
        c.set(x, yb - 1, dw[2])
        c.set(x, yb, cedar[6] if x < 22 else cedar[5])      # sunlit top plane
        c.set(x, yb + 1, cedar[4] if (x % 4 != 0) else wood[4])
        c.set(x, yb + 2, wood[2])                           # shaded vertical side
        c.set(x, yb + 3, dw[1])                             # bottom outline
    # Bent nail sticking out of front stud
    c.set(20, 22, steel[6]); c.set(20, 23, steel[3])

    # Crisp square cut end-grain cross-section (각재 끝 단면, x=27..29, y=25..28)
    c.rect(27, 25, 29, 28, wood[2])
    c.set(27, 25, cedar[5]); c.set(28, 25, cream[5]); c.set(29, 25, wood[2])
    c.set(27, 26, cream[5]); c.set(28, 26, cedar[4]); c.set(29, 26, cedar[5])
    c.set(27, 27, cedar[5]); c.set(28, 27, cream[4]); c.set(29, 27, wood[2])
    c.hline(27, 29, 28, dw[1])

    # Scattered wood splinters & concrete rubble crumbs on floor
    c.set(6, 25, conc[5]); c.set(7, 25, conc[3])
    c.set(10, 26, cedar[5]); c.set(11, 26, wood[2])
    c.set(25, 29, conc[6]); c.set(26, 29, conc[3])

    return c.save("jp-ogv2-in-cs-fallen-board.png")


# =============================================================================
# 2. jp-ogv2-in-cs-tarp.png (32x32, 2x2) - Blue-Tarp Covered Materials
# =============================================================================
def gen_tarp() -> Path:
    c = Canvas(32, 32)
    blue, navy, cw = R["blue"], R["navy"], R["coolwhite"]
    straw, yel, cream, soil = R["straw"], R["yellow"], R["cream"], R["soil"]
    steel, wood = R["steel"], R["wood"]

    # --- Ground contact shadow (bottom-right under tarp skirt & corner sandbags) ---
    for y in range(25, 30):
        for x in range(2, 31):
            if y == 29 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 28 and x <= 29))
    for y in range(11, 26):
        c.shadow(28, y, inner=(y < 24))
        if y >= 14:
            c.shadow(29, y, inner=False)

    # --- Lumpy 3/4 Blue Tarp Body (x=3..28, y=5..27) ---
    # Left taller pallet/crate mound (x=4..15, top y=5..6) + pinched waist + right stepped mound (x=16..27, top y=7..8)
    top_profile: dict[int, int] = {
        3: 10, 4: 7, 5: 6, 6: 5, 7: 5, 8: 5, 9: 5, 10: 5, 11: 5, 12: 6, 13: 6,
        14: 7, 15: 7,  # rope cinch dip
        16: 6, 17: 6, 18: 6, 19: 6, 20: 7, 21: 7, 22: 7, 23: 8, 24: 8, 25: 8, 26: 9, 27: 11,
    }
    bot_profile: dict[int, int] = {
        x: (26 if 8 <= x <= 23 else 25) for x in range(3, 28)
    }

    for x, y_top in top_profile.items():
        y_bot = bot_profile[x]
        # 3/4 boxy front ridge of underlying crates/sacks (y_ridge around 14..16)
        y_ridge = 14 if x <= 14 else (15 if x <= 21 else 16)

        for y in range(y_top, y_bot + 1):
            # Material-tinted dark navy/blue outlines (ZERO #000000!)
            if y == y_top:
                c.set(x, y, blue[0] if x < 18 else navy[0])
                continue
            if x == 3:
                c.set(x, y, blue[1] if y < 18 else blue[0])
                continue
            if x == 27:
                c.set(x, y, navy[0])
                continue
            if y == y_bot:
                c.set(x, y, navy[0])
                continue

            # 3/4 Upper Plane (y < y_ridge): lumpy top folds & polyethylene sheen
            if y < y_ridge:
                # Diagonal tension wrinkles radiating toward center rope cinch (14, 11)
                fold = (x * 2 - y * 3) % 7
                if x < 13 and y <= y_top + 2:
                    col = blue[5] if fold in (0, 1, 2) else blue[4]
                elif fold == 0:
                    col = cw[4] if (x < 18 and y < 12) else blue[5]  # sharp crinkle highlight!
                elif fold in (1, 2):
                    col = blue[4] if x < 21 else blue[3]
                elif fold in (3, 4):
                    col = blue[3] if x < 20 else blue[2]
                else:
                    col = blue[2] if x < 16 else blue[1]  # deep crease valley
                c.set(x, y, col)

            # Crisp 3/4 Boxy Corner Ridge where tarp bends down over front edge
            elif y == y_ridge:
                if x in (14, 15):
                    c.set(x, y, blue[2])  # pinched center crease
                elif x < 14:
                    c.set(x, y, cw[4] if (x % 4 == 0) else blue[5])
                elif x < 22:
                    c.set(x, y, blue[4] if (x % 3 != 0) else blue[5])
                else:
                    c.set(x, y, blue[3])

            # Vertical Draped Front Skirt (y > y_ridge): vertical/diagonal pleats & bottom hem
            else:
                pleat = (x + (y - y_ridge) // 3) % 5
                if y == y_bot - 1:
                    # Reinforced double-folded bottom tarp hem
                    col = blue[3] if (x < 18 and pleat != 4) else blue[2]
                elif x > 23:
                    col = navy[1] if pleat in (3, 4) else blue[1]
                elif pleat == 0 and y < y_bot - 2:
                    col = blue[3] if x < 19 else blue[2]
                elif pleat in (1, 2):
                    col = blue[2]
                else:
                    col = blue[1] if y < 22 else navy[1]
                c.set(x, y, col)

    # Extra crisp diagonal crinkle highlights & deep fold pockets for realism
    crinkles = [
        # Left crate corner bulge & diagonal pull creases
        (6, 7, cw[5]), (7, 8, cw[4]), (8, 9, blue[5]),
        (7, 9, blue[2]), (8, 10, blue[1]),
        (11, 8, blue[5]), (12, 9, blue[4]), (13, 10, blue[1]),
        # Right stepped sack bulge & diagonal fold
        (18, 8, cw[4]), (19, 9, blue[5]), (20, 10, blue[4]),
        (19, 10, blue[1]), (20, 11, blue[1]),
        (23, 10, blue[4]), (24, 11, blue[3]), (24, 12, blue[1]),
        # Front vertical drape creases
        (9, 17, blue[3]), (9, 18, blue[3]), (10, 17, navy[1]), (10, 21, navy[1]),
        (19, 17, blue[3]), (20, 17, navy[1]), (20, 21, navy[1]),
    ]
    for cx_p, cy_p, ccol in crinkles:
        c.set(cx_p, cy_p, ccol)

    # --- Lashed Polypropylene / Hemp Rope (끈으로 묶은) with 1px pinch shadows ---
    # 1) Diagonal top-across lashing strap from (4, 11) -> (15, 9) -> (26, 12)
    for x in range(4, 27):
        if x <= 15:
            ry = 11 - (x - 4) * 2 // 11
        else:
            ry = 9 + (x - 15) * 3 // 11
        c.set(x, ry, yel[4] if (x % 2 == 0) else straw[4])
        c.set(x, ry + 1, navy[0] if x > 14 else blue[1])  # pinch shadow on tarp

    # 2) Horizontal belly cinch rope around y=19..20 (dipping slightly at center knot)
    for x in range(3, 28):
        ry = 19 if (x < 11 or x > 19) else 20
        if x in (3, 27):
            c.set(x, ry, straw[1])
        else:
            c.set(x, ry, yel[5] if (x % 2 == 0 and x < 20) else straw[4])
            c.set(x, ry + 1, navy[0])  # taut indentation shadow under rope

    # 3) Vertical center cinch rope at x=14..15 from y=7..25 + tied knot at (14..15, 19..21)
    for y in range(7, 25):
        c.set(14, y, yel[4] if (y % 2 == 0) else straw[4])
        c.set(15, y, straw[2] if y > 15 else blue[1])
    # Knot & hanging rope tails at center (13..16, 19..23)
    c.set(14, 19, yel[5]); c.set(15, 19, yel[4])
    c.set(13, 20, straw[4]); c.set(14, 20, straw[3]); c.set(15, 20, yel[4])
    c.set(13, 21, straw[3]); c.set(15, 21, straw[4]); c.set(16, 22, straw[2])

    # --- Metallic Grommet Eyelets along bottom tarp skirt (앞면 아래 단추 구멍) ---
    for gx in (11, 15, 19):
        c.set(gx - 1, 24, steel[5])
        c.set(gx, 24, navy[0])       # dark eyelet hole center!
        c.set(gx + 1, 24, steel[3])
        c.set(gx, 23, steel[6])      # top metallic ring glint
        c.set(gx, 25, steel[2])

    # --- Heavy Woven Sandbags Weighing Down Front Corners (모서리를 누른 모래 포대) ---
    def draw_sandbag(sx0: int, sy0: int, w_sb: int, h_sb: int, tie_right: bool = True) -> None:
        sx1, sy1 = sx0 + w_sb - 1, sy0 + h_sb - 1
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                # Rounded plump sack corners
                if (y in (sy0, sy1)) and (x in (sx0, sx1)):
                    continue
                if y == sy0:
                    c.set(x, y, soil[2] if x < sx0 + w_sb // 2 else soil[1])
                elif y == sy1:
                    c.set(x, y, wood[0])
                elif x == sx0:
                    c.set(x, y, straw[1] if y < sy1 - 1 else wood[0])
                elif x == sx1:
                    c.set(x, y, wood[0])
                elif y == sy0 + 1:
                    c.set(x, y, cream[5] if x < sx1 - 1 else cream[4])
                elif y == sy1 - 1:
                    c.set(x, y, straw[2] if x < sx0 + w_sb // 2 else straw[1])
                else:
                    # Woven burlap cross-grain
                    weave = (x + y) % 2 == 0
                    c.set(x, y, cream[4] if weave else straw[3])
        # Tied neck & stitched seam
        tx = sx1 if tie_right else sx0
        c.set(tx, sy0 + 2, yel[3])
        if tie_right and tx + 1 < 31:
            c.set(tx + 1, sy0 + 2, cream[4])
            c.set(tx + 1, sy0 + 3, straw[2])

    # Left corner sandbag (x=2..9, y=23..28)
    draw_sandbag(2, 23, 8, 6, tie_right=True)
    # Right corner stacked sandbags: back-right (x=22..28, y=21..25) + front-right (x=21..29, y=23..28)
    draw_sandbag(22, 20, 7, 5, tie_right=False)
    draw_sandbag(21, 23, 8, 6, tie_right=False)

    return c.save("jp-ogv2-in-cs-tarp.png")


# =============================================================================
# 3. jp-ogv2-in-cs-ramp-down.png (32x48, 2x3) - Parking Garage Ramp (Down)
# =============================================================================
def gen_ramp_down() -> Path:
    c = Canvas(32, 48)
    conc, pave, asph, tarm = R["concrete"], R["pavement"], R["asphalt"], R["tarmac"]
    steel, kuro, yel, org, red, white, ink = (
        R["steel"], R["kuro"], R["yellow"], R["orange"], R["red"], R["white"], R["ink"]
    )

    # --- Ground / Wall Contact Shadow on right & bottom threshold ---
    for y in range(11, 47):
        c.shadow(30, y, inner=(y > 14))
    c.hline(2, 29, 47, ink[1])

    # --- 1) Overhead Hanging Chains & Yellow-Black Height Limit Bar (y=1..9) ---
    # Ceiling anchor brackets & vertical steel link chains at x=6 and x=25
    for cx_ch in (6, 25):
        c.hline(cx_ch - 1, cx_ch + 1, 1, steel[2])
        c.set(cx_ch, 1, steel[5])
        for y in range(2, 6):
            c.set(cx_ch, y, steel[5] if (y % 2 == 0) else steel[2])
            c.set(cx_ch + 1, y, kuro[1] if (y % 2 == 0) else steel[1])

    # Horizontal 3D hazard clearance bar (x=2..29, y=6..9)
    c.hline(2, 29, 6, kuro[1])
    for x in range(2, 30):
        if x in (2, 29):
            c.set(x, 7, kuro[1]); c.set(x, 8, kuro[0]); c.set(x, 9, kuro[0])
            continue
        # Crisp diagonal yellow & dark-charcoal hazard stripes
        is_yel7 = ((x + 0) % 4) < 2
        is_yel8 = ((x + 1) % 4) < 2
        c.set(x, 7, yel[5] if is_yel7 else kuro[2])
        c.set(x, 8, yel[3] if is_yel8 else kuro[1])
        c.set(x, 9, org[1] if is_yel8 else kuro[0])
    # Center reflector height sign plate ("2.1m" motif at x=13..18, y=7..8)
    c.rect(13, 7, 18, 8, white[5])
    c.set(13, 7, red[3]); c.set(18, 7, red[3])
    c.set(13, 8, red[2]); c.set(18, 8, red[2])
    c.set(15, 7, kuro[2]); c.set(16, 8, kuro[2])

    # --- 2) Concrete Underground Portal Piers & Headwall Lintel (y=10..19) ---
    # Concrete portal lintel beam spanning x=2..29, y=10..14
    for y in range(10, 15):
        for x in range(2, 30):
            if y == 10:
                c.set(x, y, conc[1])
            elif x == 2:
                c.set(x, y, conc[3])
            elif x == 29:
                c.set(x, y, conc[0])
            elif y == 11:
                c.set(x, y, conc[5] if x < 20 else conc[4])  # sunlit top concrete edge
            elif y == 14 and 5 <= x <= 26:
                c.set(x, y, conc[1])  # shaded tunnel soffit lip
            else:
                c.set(x, y, conc[3] if ((x + y) % 5 != 0) else conc[2])

    # Concrete side portal piers (x=1..4 and x=27..29, y=11..19)
    for y in range(11, 20):
        # Left pier
        c.set(1, y, conc[1])
        c.set(2, y, conc[5] if y < 16 else conc[4])
        c.set(3, y, conc[4] if y < 16 else conc[3])
        c.set(4, y, conc[2])
        # Right pier
        c.set(27, y, conc[3] if y < 16 else conc[2])
        c.set(28, y, conc[2])
        c.set(29, y, conc[0])

    # Deep dark subterranean portal throat (x=5..26, y=15..19)
    c.rect(5, 15, 26, 18, ink[0])
    c.hline(5, 26, 19, asph[0])

    # --- 3) Flanking Yellow-Black Hazard Curbs (양옆 연석, y=20..46) ---
    for y in range(20, 47):
        stripe = ((y // 2) % 2 == 0)
        # Left curb (x=1..4): outer concrete edge x=1, hazard top x=2..3, inner lip x=4
        c.set(1, y, conc[1])
        c.set(2, y, yel[5] if stripe else kuro[2])
        c.set(3, y, yel[4] if stripe else kuro[1])
        c.set(4, y, org[2] if stripe else kuro[0])
        # Right curb (x=27..29): inner lip x=27, hazard top x=28, outer dark edge x=29
        c.set(27, y, yel[3] if stripe else kuro[1])
        c.set(28, y, yel[4] if stripe else kuro[1])
        c.set(29, y, conc[0])

    # --- 4) Descending Ribbed Driveway Slope (홈 줄이 아래로 어두워진다, x=5..26, y=20..44) ---
    # Sunken retaining cheek walls visible inside the slope as it plunges below floor level!
    for y in range(20, 45):
        # Normalized progress from south entry (y=44 -> t=0.0, bright) to tunnel throat (y=20 -> t=1.0, dark)
        dist_from_portal = y - 20  # 0 at portal, 24 at entry
        is_rib_groove = (y % 3 == 0)

        if dist_from_portal < 3:
            base_col = asph[0]
            groove_col = ink[0]
            crest_col = asph[1]
        elif dist_from_portal < 7:
            base_col = asph[1]
            groove_col = asph[0]
            crest_col = asph[2]
        elif dist_from_portal < 12:
            base_col = tarm[1]
            groove_col = asph[1]
            crest_col = tarm[3]
        elif dist_from_portal < 17:
            base_col = pave[2]
            groove_col = pave[1]
            crest_col = pave[3]
        elif dist_from_portal < 21:
            base_col = pave[3]
            groove_col = pave[1]
            crest_col = pave[4]
        else:
            base_col = pave[4]
            groove_col = pave[2]
            crest_col = pave[5]

        # Inner sunken wall height grows toward portal (deeper cut on north end)
        wall_w = 2 if dist_from_portal < 10 else (1 if dist_from_portal < 19 else 0)

        for x in range(5, 27):
            # Left sunken wall shadow cheek
            if x < 5 + wall_w:
                c.set(x, y, asph[0] if dist_from_portal < 12 else conc[1])
                continue
            # Right sunken retaining cheek catching angled garage light
            if x >= 27 - wall_w:
                c.set(x, y, conc[2] if dist_from_portal >= 10 else asph[2])
                continue

            col = groove_col if is_rib_groove else (crest_col if (y % 3 == 1) else base_col)
            # Subtle twin rubber tire wear tracks at x=8..10 and x=21..23
            if (8 <= x <= 10 or 21 <= x <= 23) and not is_rib_groove and dist_from_portal >= 8:
                col = base_col if col == crest_col else groove_col
            # Cast shadow adjacent to left curb
            if x == 5 + wall_w and dist_from_portal >= 8 and not is_rib_groove:
                col = groove_col
            c.set(x, y, col)

    # Faded yellow/white directional chevron pointing into the descending ramp (y=32..41, x=13..18)
    arrow_px = [
        (15, 32), (16, 32),
        (14, 33), (15, 33), (16, 33), (17, 33),
        (13, 34), (14, 34), (17, 34), (18, 34),
        (15, 35), (16, 35),
        (15, 37), (16, 37),
        (15, 38), (16, 38),
        (15, 40), (16, 40),
        (15, 41), (16, 41),
    ]
    for ax, ay in arrow_px:
        if ay % 3 != 0:  # interrupted naturally by anti-slip grooves
            c.set(ax, ay, yel[4] if ay >= 37 else yel[3])

    # --- 5) Bolted Steel Floor Entry Transition Plate (y=45..46, x=2..29) ---
    c.hline(4, 27, 45, steel[5])
    c.hline(2, 29, 46, steel[2])
    for bx in range(6, 27, 4):
        c.set(bx, 45, steel[2])
        c.set(bx, 46, kuro[0])

    return c.save("jp-ogv2-in-cs-ramp-down.png")


# =============================================================================
# 4. jp-ogv2-in-cs-ramp-up.png (32x48, 2x3) - Parking Garage Ramp (Up)
# =============================================================================
def gen_ramp_up() -> Path:
    c = Canvas(32, 48)
    conc, pave, asph, tarm = R["concrete"], R["pavement"], R["asphalt"], R["tarmac"]
    steel, kuro, yel, org, white, ink = (
        R["steel"], R["kuro"], R["yellow"], R["orange"], R["white"], R["ink"]
    )

    # --- Ground / Side Skirt Contact Shadow (right & bottom) ---
    for y in range(6, 47):
        c.shadow(30, y, inner=(y > 10))
        if y >= 18:
            c.shadow(31, y, inner=False)
    c.hline(2, 30, 47, ink[1])

    # --- 1) North Wall Upper-Level Portal Opening (북쪽 벽 속 출구, y=2..11) ---
    # Concrete upper portal frame & lintel (x=2..29, y=2..5)
    c.hline(2, 29, 2, conc[1])
    c.hline(2, 29, 3, conc[5])
    c.set(2, 3, conc[3]); c.set(29, 3, conc[1])
    c.hline(2, 29, 4, conc[3])
    c.hline(2, 29, 5, conc[1])
    # Side portal jambs (x=2..4 and x=27..29, y=5..11)
    for y in range(5, 12):
        c.set(2, y, conc[4]); c.set(3, y, conc[3]); c.set(4, y, conc[1])
        c.set(27, y, conc[2]); c.set(28, y, conc[2]); c.set(29, y, conc[0])
    # Dark upper-floor tunnel recess that the ascending ramp climbs into (x=5..26, y=6..11)
    c.rect(5, 6, 26, 8, ink[0])
    c.hline(5, 26, 9, asph[0])
    c.hline(5, 26, 10, asph[1])
    c.hline(5, 26, 11, asph[2])

    # --- 2) Ascending Side Cheek Walls, Safety Rail & Yellow-Black Hazard Curbs (y=10..46) ---
    for y in range(10, 47):
        stripe = (((y + 1) // 2) % 2 == 0)
        # Left outer concrete cheek & steel tubular handrail (x=1) + hazard curb (x=2..4)
        c.set(1, y, steel[4] if (y % 6 != 0 and y < 43) else conc[2])
        c.set(2, y, yel[5] if stripe else kuro[2])
        c.set(3, y, yel[4] if stripe else kuro[1])
        c.set(4, y, org[3] if stripe else kuro[1])

        # Right hazard curb (x=27..28) + shaded concrete cheek wall (x=29)
        c.set(27, y, yel[3] if stripe else kuro[0])
        c.set(28, y, yel[4] if stripe else kuro[1])
        c.set(29, y, steel[2] if (y % 6 != 0 and y < 43) else conc[0])

    # --- 3) Ascending Anti-Slip Ribbed Concrete Slope (위로 갈수록 어두워짐, x=5..26, y=12..44) ---
    for y in range(12, 45):
        # y=44 is bright bottom entry, y=12 is dark top portal threshold
        progress_up = 44 - y  # 0 at bottom entry -> 32 at top portal
        is_groove = (y % 3 == 0)
        is_sunlit_step = (y % 3 == 1)  # Front-facing step of each anti-slip rib catches light!

        if progress_up >= 28:
            base_col = asph[1]
            groove_col = asph[0]
            crest_col = tarm[2]
        elif progress_up >= 22:
            base_col = tarm[2]
            groove_col = asph[1]
            crest_col = tarm[4]
        elif progress_up >= 16:
            base_col = pave[2]
            groove_col = pave[1]
            crest_col = pave[4]
        elif progress_up >= 9:
            base_col = pave[3]
            groove_col = pave[2]
            crest_col = pave[5]
        else:
            base_col = pave[4]
            groove_col = pave[2]
            crest_col = conc[5]

        for x in range(5, 27):
            col = groove_col if is_groove else (crest_col if is_sunlit_step else base_col)
            # Subtle darker tire-track wear bands at x=8..10 and x=21..23
            if (8 <= x <= 10 or 21 <= x <= 23) and not is_groove and progress_up < 25:
                col = base_col if is_sunlit_step else groove_col
            # Slight right-side falloff across driveway width
            if x >= 24 and is_sunlit_step and progress_up < 22:
                col = base_col
            c.set(x, y, col)

    # --- 4) Stenciled White UP Road Arrow (↑, x=12..19, y=26..41) ---
    up_arrow = [
        (15, 26), (16, 26),
        (14, 27), (15, 27), (16, 27), (17, 27),
        (13, 28), (14, 28), (15, 28), (16, 28), (17, 28), (18, 28),
        (12, 29), (13, 29), (15, 29), (16, 29), (18, 29), (19, 29),
        (15, 31), (16, 31),
        (15, 32), (16, 32),
        (15, 34), (16, 34),
        (15, 35), (16, 35),
        (15, 37), (16, 37),
        (15, 38), (16, 38),
        (15, 40), (16, 40),
    ]
    for ax, ay in up_arrow:
        if ay % 3 == 0:
            c.set(ax, ay, pave[4])  # darker inside recessed rib groove
        else:
            c.set(ax, ay, white[5] if ax <= 16 else white[4])

    # --- 5) Bolted Steel Floor Entry Apron Plate (y=45..46, x=2..29) ---
    c.hline(4, 27, 45, steel[6])
    c.hline(2, 29, 46, steel[3])
    c.set(2, 46, steel[1]); c.set(29, 46, kuro[0])
    for bx in range(6, 27, 4):
        c.set(bx, 45, steel[3])
        c.set(bx, 46, kuro[1])

    return c.save("jp-ogv2-in-cs-ramp-up.png")


# =============================================================================
# 5. jp-ogv2-in-cs-steel-beam.png (48x32, 3x2) - Structural Steel H-Beam
# =============================================================================
def gen_steel_beam() -> Path:
    c = Canvas(48, 32)
    steel, kuro, kaw = R["steel"], R["kuro"], R["kawara"]
    rt, brk, org, cha = R["rooftile"], R["brick"], R["orange"], R["cha"]
    cedar, wood, dw, cream = R["cedar"], R["wood"], R["darkwood"], R["cream"]

    # --- Ground Contact Shadow (under raised beam & both timber sleeper skids) ---
    for y in range(25, 29):
        for x in range(4, 47):
            if y == 28 and (x < 6 or x > 43):
                continue
            c.shadow(x, y, inner=(y <= 27 and x <= 45))
    # Deeper shadow pockets right around the two front sleeper blocks
    for sx0 in (7, 35):
        for y in range(27, 30):
            for x in range(sx0, sx0 + 7):
                if y == 29 and x == sx0 + 6:
                    continue
                c.shadow(x, y, inner=(y == 27))
    for y in range(13, 26):
        c.shadow(46, y, inner=(y > 20))

    # --- Back Ends of Two Timber Sleeper Skids peeking behind beam (y=9..10) ---
    for sx0 in (8, 36):
        c.hline(sx0, sx0 + 4, 9, dw[2])
        c.hline(sx0, sx0 + 4, 10, cedar[5])
        c.set(sx0 + 4, 10, wood[2])

    # --- 3m Rolled Steel H-Beam (x=2..45, y=10..23) ---
    # 1) Top Flange (위 플랜지, x=2..45, y=10..16)
    c.hline(2, 45, 10, steel[1])  # back outline
    for y in range(11, 15):
        for x in range(2, 46):
            if x == 2:
                c.set(x, y, steel[5] if y < 14 else steel[4])  # lit left cut edge
            elif x == 45:
                c.set(x, y, steel[1])                          # shaded right cut edge
            else:
                # Subtle horizontal rolled-mill steel sheen (top-left lit)
                streak = (x // 4 + y * 2) % 4
                if x < 18:
                    col = steel[5] if streak == 0 else (kaw[5] if streak == 1 else steel[4])
                elif x < 34:
                    col = steel[4] if streak in (0, 2) else kaw[4]
                else:
                    col = steel[4] if streak == 0 else steel[3]
                c.set(x, y, col)

    # Crisp sunlit front bevel & vertical thickness of top flange (y=15..16)
    for x in range(2, 46):
        if x == 2:
            c.set(x, 15, steel[6]); c.set(x, 16, steel[3])
        elif x == 45:
            c.set(x, 15, steel[2]); c.set(x, 16, steel[0])
        else:
            c.set(x, 15, steel[6] if x < 24 else steel[5])
            c.set(x, 16, steel[2] if x < 30 else steel[1])

    # Punched structural splice bolt holes on top flange (left & right ends)
    for bx in (5, 8, 39, 42):
        for by in (12, 14):
            c.set(bx, by, kuro[0])
            c.set(bx - 1, by, steel[6] if bx < 20 else steel[5])

    # 2) Deep Recessed Central Web (웨브, x=4..43, y=17..20 — notched inward at ends for true H-profile!)
    # End notch shadows at x=2..3 and x=44..45 prove the web sits recessed between top & bottom flanges
    c.vline(4, 17, 20, steel[3])   # left web cut edge catching angled light
    c.vline(43, 17, 20, kuro[0])   # right web recessed edge

    for y in range(17, 21):
        for x in range(5, 43):
            if y == 17:
                # Deep cast shadow immediately beneath overhanging top flange!
                c.set(x, y, kuro[0])
            elif y == 18:
                c.set(x, y, kuro[1] if x < 28 else kuro[0])
            elif y == 19:
                c.set(x, y, steel[1] if (x % 5 != 0) else kuro[2])
            else:
                c.set(x, y, kuro[2] if x < 30 else steel[1])

    # Welded vertical web stiffener plates (보강 리브) at x=16 and x=31 flush between flanges
    for rx in (16, 31):
        c.vline(rx, 17, 20, steel[4])      # lit weld edge
        c.vline(rx + 1, 17, 20, steel[2])  # stiffener thickness
        c.vline(rx + 2, 17, 20, kuro[0])   # cast shadow onto recessed web

    # Web splice bolt holes near both ends (y=19)
    for wx in (7, 10, 37, 40):
        c.set(wx, 19, kuro[0])
        c.set(wx - 1, 19, steel[3])

    # 3) Protruding Lower Flange (아래 플랜지, x=2..45, y=21..23)
    for x in range(2, 46):
        if x == 2:
            c.set(x, 21, steel[5]); c.set(x, 22, steel[3]); c.set(x, 23, steel[1])
        elif x == 45:
            c.set(x, 21, steel[2]); c.set(x, 22, steel[1]); c.set(x, 23, steel[0])
        else:
            # Upper shelf of lower flange juts out into the light!
            c.set(x, 21, steel[5] if x < 20 else (steel[4] if x < 36 else steel[3]))
            c.set(x, 22, steel[3] if x < 24 else steel[2])
            c.set(x, 23, steel[0])

    # 4) Authentic Weathered Iron-Oxide Rust Patina (녹 얼룩)
    rust_pixels = [
        # Top flange rust patches & water-run streaks
        (11, 12, cha[4]), (12, 12, rt[4]), (13, 12, org[3]), (14, 12, brk[3]),
        (12, 13, brk[3]), (13, 13, rt[3]), (14, 13, rt[4]), (15, 13, cha[4]),
        (13, 14, rt[3]), (14, 14, brk[2]), (13, 15, org[3]), (14, 15, rt[4]), (13, 16, brk[2]),
        # Second rust cluster near right-center top flange
        (27, 13, cha[4]), (28, 13, rt[4]), (29, 13, brk[3]),
        (28, 14, rt[3]), (29, 14, org[2]), (30, 14, cha[3]),
        (28, 15, rt[4]), (29, 15, brk[3]),
        # Rust pooling along recessed web & lower flange shelf
        (13, 19, brk[1]), (14, 20, rt[2]), (15, 20, brk[2]),
        (18, 20, brk[1]), (19, 20, rt[2]), (20, 20, brk[1]),
        (18, 21, rt[4]), (19, 21, org[3]), (20, 21, rt[3]), (21, 21, cha[4]),
        (19, 22, brk[2]), (20, 22, rt[2]),
        (33, 21, rt[3]), (34, 21, org[2]), (35, 21, brk[3]), (34, 22, brk[2]),
    ]
    for rx_p, ry_p, rcol in rust_pixels:
        c.set(rx_p, ry_p, rcol)

    # --- Protruding Front Ends of Two Heavy Timber Skids (받침목, y=24..28) ---
    for sx0 in (7, 35):
        # Contact shadow under beam flange at y=24
        c.hline(sx0, sx0 + 5, 24, dw[0])
        # Square cut front end-grain face (x=sx0..sx0+4, y=25..28) + shaded right side (x=sx0+5)
        for y in range(25, 29):
            c.set(sx0 + 5, y, wood[1] if y < 28 else dw[0])
        c.rect(sx0, 25, sx0 + 4, 28, wood[2])
        c.set(sx0 + 1, 25, cedar[6]); c.set(sx0 + 2, 25, cream[4]); c.set(sx0 + 3, 25, cedar[5])
        c.set(sx0 + 1, 26, cream[5]); c.set(sx0 + 2, 26, cedar[4]); c.set(sx0 + 3, 26, cedar[5])
        c.set(sx0 + 1, 27, cedar[5]); c.set(sx0 + 2, 27, cedar[5]); c.set(sx0 + 3, 27, wood[3])
        c.hline(sx0, sx0 + 5, 28, dw[1])

    return c.save("jp-ogv2-in-cs-steel-beam.png")


# =============================================================================
# 6. jp-ogv2-in-cs-car-a.png (32x64, 2x4) - Parked Dusty White Sedan
# =============================================================================
def gen_car_a() -> Path:
    c = Canvas(32, 64)
    white, cw, stone, pave = R["white"], R["coolwhite"], R["stone"], R["pavement"]
    glass, tile, steel, kuro = R["glass"], R["tile"], R["steel"], R["kuro"]
    red, maple, org, cream, ink = R["red"], R["maple"], R["orange"], R["cream"], R["ink"]

    # --- Ground Contact Shadow (bottom-right & under rear bumper/tires) ---
    for y in range(13, 59):
        c.shadow(28, y, inner=(y > 16))
        if y >= 18:
            c.shadow(29, y, inner=(22 <= y <= 57))
    for y in range(57, 61):
        for x in range(4, 30):
            if y == 60 and (x < 6 or x > 28):
                continue
            c.shadow(x, y, inner=(y <= 59 and x <= 28))

    # --- 1) Front Nose & Sculpted Dusty White Bonnet / Hood (보닛, y=8..18, x=4..27) ---
    # Curved front crown y=8..9
    c.hline(7, 24, 8, cw[0])
    c.hline(5, 26, 9, cw[1])
    c.hline(7, 24, 9, white[5])
    # Subtle front corner headlamp lenses peeking at nose corners (y=9..10)
    c.set(5, 10, org[4]); c.set(6, 9, cw[5]); c.set(6, 10, white[6])
    c.set(26, 10, org[3]); c.set(25, 9, cw[4]); c.set(25, 10, cw[5])

    # Hood body y=10..17 (x=4..27, 24px wide front clip)
    for y in range(10, 18):
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, cw[1] if y < 14 else cw[0])
                continue
            if x == 27:
                c.set(x, y, steel[1])
                continue
            # Sculpted hood character crease lines at x=8 and x=23
            if x == 8 and y >= 11:
                c.set(x, y, cw[3])
                continue
            if x == 9 and y >= 11:
                c.set(x, y, white[6])
                continue
            if x == 23 and y >= 11:
                c.set(x, y, cw[2])
                continue
            # Sunlit top-left pearl white fading slightly right
            if x + y < 24:
                col = white[6]
            elif x < 18:
                col = white[5]
            elif x < 23:
                col = white[4]
            else:
                col = cw[3]
            c.set(x, y, col)

    # Settled garage dust patches on hood (먼지 앉은 질감)
    hood_dust = [
        (13, 12, stone[6]), (14, 12, stone[6]), (15, 13, stone[5]), (16, 13, stone[6]),
        (19, 14, stone[5]), (20, 14, pave[6]), (21, 15, stone[5]), (20, 15, stone[6]),
        (11, 15, stone[6]), (12, 16, stone[5]),
    ]
    for dx, dy, dcol in hood_dust:
        c.set(dx, dy, dcol)

    # Dark windshield wiper cowl vent strip at y=18
    c.set(4, 18, cw[1]); c.set(5, 18, white[4])
    c.hline(6, 25, 18, kuro[1])
    for wx in (9, 12, 18, 21):
        c.set(wx, 18, kuro[3])  # wiper blades resting in cowl
    c.set(26, 18, cw[3]); c.set(27, 18, steel[1])

    # --- 2) Raked Front Windshield & Side Mirrors (앞 유리, y=19..24) ---
    # Side mirrors jutting at x=1..3 and x=28..30, y=21..23
    c.rect(1, 21, 3, 22, white[5])
    c.set(1, 21, cw[1]); c.hline(1, 3, 23, kuro[1])
    c.rect(28, 21, 30, 22, white[3])
    c.set(30, 21, steel[1]); c.hline(28, 30, 23, kuro[0])

    for y in range(19, 25):
        # Left fender/A-pillar (x=4..5) & right fender/A-pillar (x=26..27)
        c.set(4, y, cw[1]); c.set(5, y, white[6] if y < 23 else white[5])
        c.set(26, y, white[3]); c.set(27, y, steel[1])
        # Front glass (x=6..25)
        for x in range(6, 26):
            if y == 19 or x in (6, 25):
                col = glass[0]
            else:
                # Diagonal sky reflection bands (matching porter-nose Gold reference!)
                diag = x + y
                if diag in (29, 30):
                    col = glass[6] if diag == 29 else glass[5]
                elif diag == 34:
                    col = glass[4]
                elif x > 18 and y >= 22:
                    col = glass[0]
                else:
                    col = glass[2] if y <= 21 else glass[1]
            c.set(x, y, col)
    # Front roof header seal at y=25
    c.hline(6, 25, 24, kuro[1])

    # --- 3) Sedan Cabin Roof (지붕, y=25..35, x=4..27) ---
    for y in range(25, 36):
        c.set(4, y, cw[1])        # left door beltline outline
        c.set(5, y, kuro[2])      # left roof drip molding / side window top edge
        c.set(26, y, kuro[1])     # right roof drip molding
        c.set(27, y, steel[1])    # right door beltline outline
        for x in range(6, 26):
            if y == 25:
                col = white[6] if x < 18 else white[5]
            elif x + y < 44:
                col = white[6] if x < 14 else white[5]
            elif x < 21:
                col = white[5] if y < 33 else white[4]
            else:
                col = white[4] if y < 31 else cw[3]
            c.set(x, y, col)

    # Dusty roof film & center shark-fin antenna (x=15..16, y=33..34)
    roof_dust = [
        (10, 28, stone[6]), (11, 28, stone[6]), (12, 29, stone[5]),
        (18, 29, stone[6]), (19, 30, stone[5]), (20, 30, pave[6]), (21, 31, stone[5]),
        (13, 32, stone[6]),
    ]
    for dx, dy, dcol in roof_dust:
        c.set(dx, dy, dcol)
    c.set(15, 32, white[3]); c.set(16, 32, cw[2])
    c.set(15, 33, white[6]); c.set(16, 33, kuro[3])
    c.set(15, 34, cw[2]); c.set(16, 34, kuro[1])

    # --- 4) Sloped Rear Windshield facing South (뒷유리, y=36..43, x=4..27) ---
    for y in range(36, 44):
        # Widening rear quarter shoulder & C-pillars
        c.set(3, y, cw[1] if y >= 39 else CLEAR)
        c.set(4, y, white[5] if y >= 39 else cw[1])
        c.set(5, y, white[6] if y < 41 else white[5])
        c.set(26, y, white[3])
        c.set(27, y, cw[2] if y >= 39 else steel[1])
        if y >= 39:
            c.set(28, y, steel[1])

        for x in range(6, 26):
            if y in (36, 43) or x in (6, 25):
                col = kuro[1]  # black rubber rear-window gasket
            else:
                diag = x + y
                # Bold twin diagonal glass reflections (Gold standard porter-nose style!)
                if diag in (46, 47):
                    col = cw[5] if diag == 46 else glass[5]
                elif diag in (51, 52):
                    col = glass[5] if diag == 51 else glass[4]
                elif y in (38, 39) and (9 <= x <= 11 or 20 <= x <= 22):
                    col = kuro[1]  # rear seat headrests visible inside cabin!
                elif y % 2 == 0 and x < 21:
                    col = tile[2]  # subtle rear defroster line sheen
                elif x > 19:
                    col = glass[0]
                else:
                    col = glass[1]
            c.set(x, y, col)
    # High-mount third brake lamp at top-center of rear glass (y=36, x=13..18)
    c.hline(13, 18, 36, red[2])
    c.hline(14, 17, 36, red[3])

    # --- 5) Rear Trunk Deck (트렁크 윗면, y=44..49, x=3..28) ---
    for y in range(44, 50):
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, cw[1])
            elif x == 28:
                c.set(x, y, steel[1])
            elif y == 49:
                # Crisp bright rear trunk spoiler lip fold!
                c.set(x, y, white[6] if x < 20 else white[5])
            elif x in (6, 25) and y >= 45:
                # Crisp trunk lid shut-lines
                c.set(x, y, cw[2] if x == 6 else cw[1])
            else:
                if x < 13:
                    col = white[5]
                elif x < 22:
                    col = white[4]
                else:
                    col = cw[3]
                c.set(x, y, col)

    # Dusty patches on rear trunk deck
    for dx, dy, dcol in [(9, 46, stone[6]), (10, 46, stone[5]), (18, 45, stone[6]), (19, 46, stone[5]), (20, 47, pave[6])]:
        c.set(dx, dy, dcol)

    # --- 6) South Vertical Rear Fascia (뒷면: 빨간 뒷등 둘 · 빈 번호판 · 검은 범퍼 · 바퀴, y=50..59) ---
    # Vertical trunk rear panel & taillights (y=50..53, x=3..28)
    for y in range(50, 54):
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, cw[0])
            elif x == 28:
                c.set(x, y, steel[0])
            else:
                c.set(x, y, white[2] if x < 19 else cw[1])

    # Left Red Combination Taillight (빨간 뒷등 좌, x=4..9, y=50..52)
    c.rect(4, 50, 9, 52, red[3])
    c.set(4, 50, red[5]); c.set(5, 50, red[4]); c.set(6, 50, red[4])
    c.set(4, 52, maple[1]); c.set(5, 52, red[2]); c.set(6, 52, red[2])
    # Crisp clear/white reverse lamp strip on inner lower edge
    c.hline(7, 9, 52, cw[5])
    c.set(9, 50, maple[1]); c.set(9, 51, red[2])

    # Right Red Combination Taillight (빨간 뒷등 우, x=22..27, y=50..52)
    c.rect(22, 50, 27, 52, red[2])
    c.set(22, 50, red[4]); c.set(23, 50, red[3]); c.set(24, 50, red[3])
    c.set(27, 50, maple[1]); c.set(27, 51, maple[0]); c.set(27, 52, maple[0])
    # Clear reverse lamp strip on inner lower edge
    c.hline(22, 24, 52, cw[4])

    # Chrome trunk garnish strip (x=10..21, y=50) + recessed blank license plate (글자 없는 빈 번호판!)
    c.hline(10, 21, 50, steel[4])
    c.set(15, 50, steel[6]); c.set(16, 50, steel[5])  # tiny badge gleam
    c.rect(12, 51, 19, 53, cw[0])                     # recessed plate pocket shadow
    c.rect(13, 51, 18, 52, cream[6])                  # clean blank plate — ZERO letters!
    c.hline(13, 18, 53, cream[4])

    # Dark Molded Rear Bumper (검은 범퍼, y=54..56, x=3..28 — rich charcoal kuro, zero #000000!)
    c.hline(3, 28, 54, kuro[3])  # bumper top step highlight
    c.set(3, 54, kuro[1]); c.set(28, 54, kuro[0])
    c.hline(3, 28, 55, kuro[1])  # main dark bumper face
    c.hline(4, 27, 56, kuro[0])  # lower diffuser valence
    # Rear bumper red reflectors & steel exhaust tip
    c.set(5, 55, red[3]); c.set(6, 55, red[2])
    c.set(25, 55, red[2]); c.set(26, 55, red[1])
    c.set(22, 56, steel[5]); c.set(23, 56, steel[3])

    # Rear Rubber Tires (바퀴, x=4..8 and x=23..27, y=56..59) + under-chassis shadow
    c.rect(9, 57, 22, 58, ink[0])  # deep under-axle clearance shadow
    for tx0 in (4, 23):
        for y in range(56, 60):
            for x in range(tx0, tx0 + 5):
                if y == 59 and x in (tx0, tx0 + 4):
                    continue
                if x in (tx0, tx0 + 4) or y == 59:
                    c.set(x, y, kuro[0])
                else:
                    # Subtle tire tread ribs
                    c.set(x, y, kuro[2] if ((x - tx0) == 1 and y < 59) else kuro[1])

    return c.save("jp-ogv2-in-cs-car-a.png")


def main() -> None:
    outputs = [
        gen_fallen_board(),
        gen_tarp(),
        gen_ramp_down(),
        gen_ramp_up(),
        gen_steel_beam(),
        gen_car_a(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
