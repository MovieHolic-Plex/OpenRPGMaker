#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 44 (b44_wh).

Generates 6 Gold-standard 3/4 top-down RPG harbor warehouse & cargo yard interior objects:
  1. jp-ogv2-in-wh-pallet.png       (16x32, 1x2)  - Stretch-wrapped cardboard boxes on wooden pallet
  2. jp-ogv2-in-wh-fluor-broken.png (32x32, 2x2)  - Fallen hanging broken fluorescent fixture (unlit)
  3. jp-ogv2-in-wh-fountain-dry.png (32x32, 2x2)  - Dry underground plaza stone fountain with leaves/trash
  4. jp-ogv2-in-wh-office-cabin.png (32x32, 2x2)  - Prefab warehouse office front wall with blinds
  5. jp-ogv2-in-wh-tarp-pile.png    (32x32, 2x2)  - Blue tarp-covered contraband crate stack with rope
  6. jp-ogv2-in-wh-container-v.png  (32x112, 2x7) - Red 20ft vertical steel shipping container (no text)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pure black pixels).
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
# 1. jp-ogv2-in-wh-pallet.png (16x32, 1x2)
#    Wrapped cardboard boxes stacked on wooden forklift pallet (~1.2m)
# =============================================================================
def gen_pallet() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, straw, kinari = R["cream"], R["straw"], R["kinari"]
    white, cw, glass = R["white"], R["coolwhite"], R["glass"]
    red, kuro = R["red"], R["kuro"]

    # --- Ground contact shadow (bottom-right under pallet) ---
    for y in range(29, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 13))
    for y in range(25, 30):
        c.shadow(15, y, inner=(y >= 27))
    for y in range(7, 25):
        c.shadow(14, y, inner=False)

    # --- WoodenJIS/Euro Pallet Base (x=1..14, y=24..29) ---
    # Exposed top pallet deck boards peeking around carton base (y=24)
    c.hline(1, 14, 24, cedar[5])
    c.set(1, 24, wood[2])
    c.set(14, 24, wood[1])
    for gx in (5, 10):
        c.set(gx, 24, wood[2])  # deck slat gaps
    c.set(2, 24, cedar[6])
    c.set(3, 24, cedar[6])

    # Top deck board front edge (y=25)
    for x in range(1, 15):
        if x == 1:
            c.set(x, 25, wood[1])
        elif x == 14:
            c.set(x, 25, wood[0])
        elif x < 7:
            c.set(x, 25, cedar[4])
        elif x < 11:
            c.set(x, 25, wood[5])
        else:
            c.set(x, 25, wood[3])
    # Nail heads on pallet deck
    for nx in (2, 7, 12):
        c.set(nx, 25, kuro[2])

    # Middle tier (y=26..27): 3 timber stringer blocks + 2 dark forklift entry holes
    # Left stringer block (x=1..2)
    c.vline(1, 26, 27, wood[1])
    c.set(2, 26, cedar[3])
    c.set(2, 27, wood[4])
    # Left forklift hole (x=3..5, y=26..27)
    c.hline(3, 5, 26, dw[0])
    c.set(3, 27, dw[1])
    c.set(4, 27, wood[1])
    c.set(5, 27, dw[0])
    # Center stringer block (x=6..9, y=26..27)
    c.set(6, 26, wood[2]); c.set(7, 26, cedar[4]); c.set(8, 26, cedar[3]); c.set(9, 26, wood[2])
    c.set(6, 27, wood[1]); c.set(7, 27, wood[4]);  c.set(8, 27, wood[3]);  c.set(9, 27, wood[1])
    # Right forklift hole (x=10..12, y=26..27)
    c.hline(10, 12, 26, dw[0])
    c.set(10, 27, dw[1])
    c.set(11, 27, wood[1])
    c.set(12, 27, dw[0])
    # Right stringer block (x=13..14)
    c.set(13, 26, wood[3]); c.set(13, 27, wood[2])
    c.vline(14, 26, 27, wood[0])

    # Bottom runner board & outline (y=28..29)
    for x in range(1, 15):
        if x == 1:
            c.set(x, 28, wood[1])
        elif x == 14:
            c.set(x, 28, wood[0])
        elif x < 8:
            c.set(x, 28, wood[4] if x % 3 != 0 else wood[3])
        else:
            c.set(x, 28, wood[2])
    c.hline(1, 14, 29, wood[0])

    # --- Stacked Corrugated Cardboard Boxes (x=2..13, y=3..23) ---
    # 1) 3/4 Top Face of Stacked Cartons (y=3..11, x=2..13) - ~35% of stack height
    for y in range(3, 12):
        for x in range(2, 14):
            if y == 3 and x in (2, 13):
                continue  # crisp slightly rounded stretch-wrapped corners
            if y == 3 or (y == 4 and x in (2, 13)):
                c.set(x, y, wood[2] if x < 9 else wood[1])
            elif x == 2:
                c.set(x, y, cedar[3] if y < 9 else wood[2])
            elif x == 13:
                c.set(x, y, wood[1])
            elif y == 11:
                # Front-top sunlit bevel of top cartons under taut wrap
                c.set(x, y, cream[6] if x < 8 else cedar[6])
            else:
                # Two interlocking cartons on top: back carton y=4..7, front-left/right y=8..10
                if y == 7:
                    c.set(x, y, wood[3] if x < 8 else wood[2])  # cross carton seam
                elif y >= 8 and x == 8:
                    c.set(x, y, wood[3])  # front split between two smaller boxes
                elif x + y < 12:
                    c.set(x, y, cream[5] if (x + y) % 2 == 0 else cedar[6])
                elif x > 10:
                    c.set(x, y, cedar[4])
                else:
                    c.set(x, y, cedar[5])

    # Kraft packing tape across back carton top (y=5, x=3..12) + shipping manifest label
    c.hline(3, 12, 5, straw[3])
    c.set(4, 5, straw[4]); c.set(5, 5, straw[4])
    # Small white shipping barcode label on front-left carton top (x=4..6, y=9..10)
    c.set(4, 9, white[6]); c.set(5, 9, white[5]); c.set(6, 9, cw[4])
    c.set(4, 10, white[5]); c.set(5, 10, kuro[2]); c.set(6, 10, white[4])

    # Stretch-wrap corner tension highlights on top face
    for wx, wy, wc in [
        (3, 4, white[6]), (4, 4, cw[5]), (11, 4, cw[4]), (12, 5, cw[5]),
        (3, 8, white[6]), (11, 9, cw[4]), (12, 10, white[5]),
    ]:
        c.set(wx, wy, wc)

    # 2) Shaded Front Vertical Face of Stacked Cartons (y=12..23, x=2..13)
    for y in range(12, 24):
        for x in range(2, 14):
            if x == 2:
                # Translucent plastic wrap sheen along left vertical edge
                c.set(x, y, cw[3] if y in (14, 15, 20, 21) else wood[2])
            elif x == 13:
                c.set(x, y, wood[0])
            elif y == 17:
                # Shadowed horizontal seam between upper cartons and lower master carton
                c.set(x, y, wood[1] if x > 7 else wood[2])
            elif y == 18:
                # Slight lip of lower carton
                c.set(x, y, cedar[4] if x < 8 else cedar[3])
            elif y == 23:
                # Bottom shadow crease where boxes meet pallet deck
                c.set(x, y, wood[1] if x > 5 else wood[2])
            elif y < 17 and x == 8:
                # Vertical gap between upper-left and upper-right boxes
                c.set(x, y, wood[2])
            else:
                # Corrugated kraft cardboard vertical shading (left-lit -> right-shaded)
                if x < 6:
                    col = cedar[4] if y % 3 != 0 else wood[5]
                elif x < 10:
                    col = cedar[3] if (x + y) % 3 != 0 else wood[4]
                else:
                    col = wood[3] if y < 20 else wood[2]
                c.set(x, y, col)

    # Vertical brown packing tape on lower carton (x=7, y=18..22)
    c.vline(7, 18, 22, straw[2])
    # Tiny red/white handling label on upper-left carton (x=4..5, y=13..14)
    c.set(4, 13, white[5]); c.set(5, 13, red[3])
    c.set(4, 14, red[3]);   c.set(5, 14, white[4])

    # 3) Signature Taut Transparent Stretch-Wrap Specular Bands (랩의 흰 반사 줄)
    wrap_streaks = [
        # Upper diagonal wrap band 1 (top-left to mid)
        (3, 12, white[6]), (4, 13, white[6]), (5, 14, cw[5]), (6, 15, cw[4]), (7, 16, kinari[3]),
        # Upper diagonal wrap band 2 (mid-top to right)
        (8, 12, cw[5]), (9, 13, white[6]), (10, 14, white[5]), (11, 15, cw[4]), (12, 16, cw[3]),
        # Horizontal tension wrinkle across middle waist (y=16..18)
        (3, 17, cw[4]), (4, 17, white[5]), (10, 18, cw[4]), (11, 18, white[6]), (12, 18, cw[4]),
        # Lower diagonal wrap band 3 (left to bottom-center)
        (3, 19, white[6]), (4, 20, cw[5]), (5, 20, white[6]), (6, 21, cw[4]), (8, 22, cw[3]),
        # Lower-right wrap glint
        (10, 20, glass[5]), (11, 21, white[6]), (12, 22, cw[4]),
    ]
    for wx, wy, wcol in wrap_streaks:
        c.set(wx, wy, wcol)

    return c.save("jp-ogv2-in-wh-pallet.png")


# =============================================================================
# 2. jp-ogv2-in-wh-fluor-broken.png (32x32, 2x2)
#    Ceiling fluorescent fixture hanging askew on one wire, unlit & one tube shattered
# =============================================================================
def gen_fluor_broken() -> Path:
    c = Canvas(32, 32)
    steel, kuro, ibushi = R["steel"], R["kuro"], R["ibushi"]
    white, cw, glass, tile = R["white"], R["coolwhite"], R["glass"], R["tile"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    # --- 1) Ceiling Mounting Channel & Junction Box (y=2..5, x=3..28) ---
    c.hline(3, 28, 2, steel[1])
    for x in range(3, 29):
        if x in (3, 28):
            c.set(x, 3, kuro[1])
            c.set(x, 4, kuro[0])
        else:
            c.set(x, 3, steel[5] if x < 14 else (steel[4] if x < 22 else steel[3]))
            c.set(x, 4, kuro[2] if x < 18 else kuro[1])
    # Ceiling bolts along track
    for bx in (6, 12, 20, 25):
        c.set(bx, 3, steel[6] if bx < 16 else steel[2])

    # Center ceiling electrical junction box (x=14..17, y=2..5)
    c.rect(14, 2, 17, 5, steel[2])
    c.hline(14, 17, 2, kuro[1])
    c.set(15, 3, steel[5]); c.set(16, 3, steel[4])
    c.hline(14, 17, 5, kuro[0])

    # Left intact suspension stem/bracket (short: x=6..7, y=4..6)
    c.vline(6, 4, 6, steel[4])
    c.vline(7, 4, 6, kuro[1])

    # Right snapped bracket on ceiling (x=24..26, y=4..5)
    c.set(25, 4, steel[4]); c.set(26, 4, kuro[1])
    c.set(25, 5, steel[3])  # bent broken clip tab

    # Long dangling electrical power cord & thin safety wire on right (y=5..15, x=22..25)
    # Power cord looping from junction box / right clip down into fallen fixture end
    cord_pts = [
        (17, 5, kuro[1]), (18, 6, kuro[1]), (19, 7, kuro[1]), (20, 8, kuro[2]),
        (21, 9, kuro[1]), (22, 10, kuro[1]), (22, 11, kuro[2]), (23, 12, kuro[1]),
        (23, 13, kuro[0]),
    ]
    for cx, cy, ccol in cord_pts:
        c.set(cx, cy, ccol)
    # Vertical taut safety wire holding the right end from x=24, y=5..14
    for wy in range(5, 15):
        c.set(24, wy, steel[2] if wy % 2 == 0 else kuro[2])
    # Frayed colored inner lead wires exposed at torn grommet (x=22..23, y=13..14)
    c.set(22, 13, red[3])
    c.set(23, 14, org[4])

    # --- 2) Tilted 2-Tube Trapezoidal White Enamel Reflector Hood ---
    # Slopes down-right from x=4 (y_top=6) to x=27 (y_top=15.5), slope = 0.413
    def y_axis(x: int) -> float:
        return 6.0 + 0.413 * (x - 4)

    # Paint hood body column by column (x=4..27)
    for x in range(4, 28):
        yt = int(round(y_axis(x)))
        # Top outline of angled white hood
        c.set(x, yt, cw[0] if x < 18 else steel[2])
        # Sunlit sloped 3/4 top face of white enamel reflector (yt+1 .. yt+3)
        is_rib = (x in (9, 14, 19, 23))
        if x < 13:
            c1 = white[6] if not is_rib else cw[4]
            c2 = white[5] if not is_rib else cw[3]
            c3 = cw[4]
        elif x < 21:
            c1 = white[5] if not is_rib else cw[3]
            c2 = cw[4] if not is_rib else cw[2]
            c3 = cw[3]
        else:
            c1 = cw[4] if not is_rib else cw[2]
            c2 = cw[3]
            c3 = cw[2]
        c.set(x, yt + 1, c1)
        c.set(x, yt + 2, c2)
        c.set(x, yt + 3, c3)

        # Dark recessed underside reflector trough (yt+4 .. yt+6)
        c.set(x, yt + 4, kuro[2])
        c.set(x, yt + 5, kuro[1])
        c.set(x, yt + 6, steel[1])

    # Raised central ballast housing on hood spine (x=11..19)
    for x in range(11, 20):
        yt = int(round(y_axis(x)))
        c.set(x, yt - 1, steel[2])
        c.set(x, yt, cw[5] if x < 16 else cw[4])
        c.set(x, yt + 1, ibushi[5] if x != 15 else yel[4])  # tiny voltage label speck at x=15
    c.set(16, int(round(y_axis(16))) + 1, red[3])

    # Left & Right stamped steel end-cap plates + tombstone lamp sockets
    # Left end-cap (x=3..5)
    yl = int(round(y_axis(4)))
    c.vline(3, yl + 1, yl + 5, steel[2])
    c.vline(4, yl + 1, yl + 6, steel[4])
    c.set(4, yl + 4, kuro[1]); c.set(4, yl + 5, kuro[0])
    c.set(5, yl + 6, kuro[1])

    # Right end-cap (x=26..28)
    yr = int(round(y_axis(27)))
    c.vline(27, yr + 1, yr + 6, steel[2])
    c.vline(28, yr + 2, yr + 6, kuro[1])
    c.set(26, yr + 6, kuro[0]); c.set(27, yr + 6, kuro[0])

    # --- 3) Twin Fluorescent Tubes (UNLIT / OFF; front tube SHATTERED!) ---
    # Back/Upper Tube (yt + 4): Intact dead grey-blue glass tube with darkened burnt ends
    for x in range(5, 27):
        yt = int(round(y_axis(x)))
        ty = yt + 4
        if x in (5, 6, 25, 26):
            # Burnt-out blackened cathode collar & dull dark ring
            c.set(x, ty, kuro[2] if x in (5, 26) else steel[3])
        else:
            # Cold dead unlit phosphor glass
            c.set(x, ty, cw[3] if (x < 14 and x % 3 != 0) else tile[4])

    # Front/Lower Tube (yt + 5..6): SHATTERED — only jagged broken stubs at each end!
    # Left broken stub (x=5..10)
    for x in range(5, 11):
        yt = int(round(y_axis(x)))
        ty = yt + 5
        if x == 5:
            c.set(x, ty, steel[2])  # socket pin collar
            c.set(x, ty + 1, kuro[1])
        elif x in (6, 7, 8):
            c.set(x, ty, cw[4] if x < 8 else cw[3])
            c.set(x, ty + 1, tile[3])
        elif x == 9:
            # Jagged broken glass edge!
            c.set(x, ty, white[6])
            c.set(x, ty + 1, glass[5])
        elif x == 10:
            c.set(x, ty, glass[6])  # sharp protruding glass fang + filament

    # Right broken stub (x=23..26)
    for x in range(23, 27):
        yt = int(round(y_axis(x)))
        ty = yt + 5
        if x == 23:
            c.set(x, ty + 1, glass[6])  # sharp shard tip
        elif x == 24:
            c.set(x, ty, white[5])
            c.set(x, ty + 1, cw[3])
        elif x == 25:
            c.set(x, ty, cw[2])
            c.set(x, ty + 1, tile[2])
        else:
            c.set(x, ty, kuro[2])
            c.set(x, ty + 1, kuro[0])

    # --- 4) Fallen Shattered Glass Shards on Warehouse Floor Below (y=24..29, x=9..25) ---
    # Subtle soft floor shadow spots directly under larger glass splinters
    shards = [
        # (x, y, col, has_right_px, right_col)
        (10, 26, cw[5], True, glass[4]),
        (13, 24, white[6], False, CLEAR),
        (14, 28, glass[6], True, cw[4]),
        (17, 25, cw[5], True, white[6]),
        (19, 27, white[6], True, glass[5]),
        (22, 26, glass[5], False, CLEAR),
        (24, 28, cw[4], True, tile[4]),
    ]
    for sx, sy, scol, has_r, rcol in shards:
        c.set(sx, sy, scol)
        c.shadow(sx, sy + 1, inner=True)
        if has_r:
            c.set(sx + 1, sy, rcol)
            c.shadow(sx + 1, sy + 1, inner=False)
        else:
            c.shadow(sx + 1, sy + 1, inner=False)

    return c.save("jp-ogv2-in-wh-fluor-broken.png")


# =============================================================================
# 3. jp-ogv2-in-wh-fountain-dry.png (32x32, 2x2)
#    Dry underground plaza stone fountain with rusted central nozzle, leaves & trash
# =============================================================================
def gen_fountain_dry() -> Path:
    c = Canvas(32, 32)
    conc, pav, stone, flag = R["concrete"], R["pavement"], R["stone"], R["flagstone"]
    steel, kuro = R["steel"], R["kuro"]
    brick, org, cha, maple, straw = R["brick"], R["orange"], R["cha"], R["maple"], R["straw"]
    white, cw, blue = R["white"], R["coolwhite"], R["blue"]

    # --- Ground contact shadow (bottom & right edge) ---
    for y in range(29, 31):
        for x in range(3, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 29))
    for y in range(6, 30):
        c.shadow(30, y, inner=(y >= 24))

    # --- 1) 3/4 Top Plane of Square Dressed-Stone Curb Ring (x=2..29, y=3..23) ---
    # Outer bounds x=2..29, y=3..23 with chamfered outer granite corners;
    # Inner basin opening x=6..25, y=7..19 (so curb top ring is 4px wide all around!)
    for y in range(3, 24):
        for x in range(2, 30):
            # Chamfered outer corners (matching plaza curb silhouette)
            if y == 3 and (x < 4 or x > 27):
                continue
            if y == 4 and (x < 3 or x > 28):
                continue
            if y == 23 and (x == 2 or x == 29):
                continue

            # Skip interior basin cutout (handled in step 3)
            if 6 <= x <= 25 and 7 <= y <= 19:
                continue

            # Outer stone outline
            is_top_out = (y == 3) or (y == 4 and x in (3, 28)) or (y == 5 and x in (2, 29))
            if is_top_out:
                c.set(x, y, pav[1] if x < 18 else pav[0])
                continue
            if x == 2:
                c.set(x, y, pav[2] if y < 16 else pav[1])
                continue
            if x == 29:
                c.set(x, y, pav[0])
                continue

            # Inner rim edge bordering the recessed basin (x=5/26 or y=6/20)
            if y == 6 and 5 <= x <= 26:
                c.set(x, y, pav[2] if x < 18 else pav[1])
                continue
            if y == 20 and 5 <= x <= 26:
                # Sunlit inner south coping lip catching top-left light!
                c.set(x, y, conc[6] if x < 18 else conc[5])
                continue
            if x == 5 and 6 <= y <= 20:
                c.set(x, y, pav[2])
                continue
            if x == 26 and 6 <= y <= 20:
                c.set(x, y, conc[5] if y < 16 else conc[4])
                continue

            # Bright front-top bevel of stone curb (y=23)
            if y == 23:
                c.set(x, y, conc[6] if x < 16 else (conc[5] if x < 24 else conc[4]))
                continue

            # Ashlar mortar joints dividing the stone coping blocks
            is_joint = (
                (y in (3, 4, 5) and x in (10, 16, 22))
                or (y in (21, 22) and x in (9, 16, 23))
                or (x in (3, 4) and y in (9, 15, 20))
                or (x in (27, 28) and y in (9, 15, 20))
            )
            if is_joint:
                c.set(x, y, pav[2] if (x + y < 26) else pav[1])
            else:
                # Top-left sunlit granite coping gradient with subtle stone grain
                if x + y < 18:
                    col = conc[6] if (x * 3 + y) % 5 == 0 else conc[5]
                elif x + y > 38:
                    col = conc[3] if (x + y) % 3 != 0 else pav[3]
                else:
                    col = conc[4] if (x + y * 2) % 4 != 0 else stone[5]
                c.set(x, y, col)

    # --- 2) Front Vertical Stone Curb Face & Molded Base Plinth (y=24..29, x=2..29) ---
    # Overhang shadow under front coping lip (y=24)
    c.hline(2, 29, 24, pav[0])
    c.set(2, 24, pav[1])

    # Vertical dressed-stone apron (y=25..27)
    for y in range(25, 28):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, pav[1])
            elif x == 29:
                c.set(x, y, pav[0])
            elif x in (9, 16, 23):
                c.set(x, y, pav[1])  # vertical masonry seam
            else:
                if y == 25:
                    col = conc[3] if x < 16 else pav[3]
                elif x < 12:
                    col = pav[3] if (x + y) % 4 != 0 else stone[3]
                elif x < 22:
                    col = pav[2] if y == 26 else pav[1]
                else:
                    col = pav[1]
                c.set(x, y, col)

    # Stepped/molded plaza base plinth (y=28..29, x=2..29)
    for x in range(2, 30):
        if x in (2, 29):
            c.set(x, 28, pav[1] if x == 2 else pav[0])
        else:
            c.set(x, 28, conc[4] if x < 14 else (conc[3] if x < 23 else pav[2]))
    c.hline(2, 29, 29, pav[0])

    # --- 3) Recessed Dry Basin Interior (x=6..25, y=7..19) ---
    # Inner north vertical wall drop (y=7..9) & west inner wall shadow (x=6..7)
    for x in range(6, 26):
        c.set(x, 7, pav[1] if x < 18 else pav[0])
        # Old brownish mineral water-line stain along dry wall (y=8)
        c.set(x, 8, flag[1] if x % 3 != 0 else cha[1])
        c.set(x, 9, pav[0])  # deep wall-to-floor shadow crease

    for y in range(10, 20):
        for x in range(6, 26):
            if x == 6:
                c.set(x, y, pav[0])
            elif x == 7:
                c.set(x, y, flag[1] if y % 2 == 0 else pav[1])
            else:
                # Dusty dry grey-olive basin tiles with subtle grid & dry stain
                tile_seam = (x % 4 == 0) or (y % 3 == 0)
                if tile_seam:
                    col = flag[1] if (x + y < 30) else pav[1]
                else:
                    col = flag[2] if ((x + y) % 5 != 0) else stone[2]
                c.set(x, y, col)

    # Hairline dry crack across left-bottom basin floor
    c.set(9, 15, pav[0]); c.set(10, 16, pav[0]); c.set(11, 16, flag[0])

    # Rusty mineral ring stain on dry basin floor around central pedestal (x=12..20, y=13..18)
    for rx, ry, rcol in [
        (12, 15, cha[1]), (12, 16, brick[1]), (13, 18, cha[2]), (14, 18, brick[2]),
        (17, 18, cha[1]), (19, 17, cha[1]), (19, 16, pav[0]), (20, 16, flag[0]),
    ]:
        c.set(rx, ry, rcol)

    # --- 4) Central Rusted Fountain Nozzle Pedestal (x=13..18, y=8..17) ---
    # Pedestal base collar sitting on dry basin floor (x=13..18, y=14..17)
    c.rect(13, 14, 18, 17, stone[2])
    c.hline(13, 18, 14, stone[4])
    c.set(13, 14, stone[5]); c.set(18, 14, stone[2])
    c.vline(13, 15, 17, stone[3])
    c.vline(18, 15, 17, pav[0])
    c.hline(13, 18, 17, pav[0])
    # Rust streaks running down pedestal base
    c.set(15, 15, brick[3]); c.set(15, 16, cha[3]); c.set(16, 15, cha[2]); c.set(16, 16, brick[2])

    # Corroded vertical iron standpipe (x=14..17, y=10..14)
    for y in range(10, 15):
        c.set(14, y, steel[2] if y % 2 == 0 else cha[3])
        c.set(15, y, org[2] if y in (11, 13) else brick[3])
        c.set(16, y, cha[2] if y != 12 else brick[2])
        c.set(17, y, kuro[1])

    # Top rusted T-spigot / bubbler head (x=13..18, y=8..10) - echo legacy T-head in 3D!
    c.hline(13, 18, 8, steel[3])
    c.set(13, 8, steel[4]); c.set(14, 8, steel[5])
    c.set(15, 8, kuro[0]);  c.set(16, 8, kuro[0])  # dry dark nozzle orifice
    c.set(17, 8, cha[3]);   c.set(18, 8, kuro[1])
    c.hline(13, 18, 9, brick[3])
    c.set(13, 9, steel[2]); c.set(14, 9, org[3]); c.set(17, 9, brick[2]); c.set(18, 9, kuro[0])
    c.hline(14, 17, 10, kuro[0])

    # --- 5) Dry Dead Leaves & Crumpled Paper Trash Inside Basin ---
    # Dead autumn leaves (warm maple, orange, dry straw)
    leaves = [
        # Bottom-left drift
        (8, 17, maple[4]), (9, 17, org[3]), (9, 18, maple[2]),
        (10, 18, straw[3]), (11, 17, cha[4]),
        # Upper-left leaf
        (9, 11, org[3]), (10, 11, maple[3]),
        # Upper-right drift
        (21, 11, maple[4]), (22, 11, org[4]), (22, 12, cha[3]), (23, 12, straw[3]),
        # Mid-right leaf
        (23, 15, maple[3]), (24, 15, org[2]),
    ]
    for lx, ly, lcol in leaves:
        c.set(lx, ly, lcol)

    # Crumpled paper trash & discarded wrapper scraps
    trash = [
        # Crumpled flyer/cup in bottom-right corner (x=20..22, y=16..18)
        (20, 17, white[6]), (21, 17, cw[4]), (22, 17, white[5]),
        (20, 18, cw[3]),    (21, 18, pav[0]), (22, 18, cw[2]),
        # Small torn white receipt on left (x=10..11, y=13)
        (10, 13, white[5]), (11, 13, cw[3]),
        # Crushed blue-and-white snack wrapper on right (x=20..21, y=13..14)
        (20, 13, blue[4]),  (21, 13, white[5]), (21, 14, blue[2]),
    ]
    for tx, ty, tcol in trash:
        c.set(tx, ty, tcol)

    return c.save("jp-ogv2-in-wh-fountain-dry.png")


# =============================================================================
# 4. jp-ogv2-in-wh-office-cabin.png (32x32, 2x2)
#    Prefab warehouse office front wall: steel roof frame, 2 blind windows, grey steel dado
# =============================================================================
def gen_office_cabin() -> Path:
    c = Canvas(32, 32)
    steel, ibushi, kuro = R["steel"], R["ibushi"], R["kuro"]
    white, cw, glass, navy, teal = R["white"], R["coolwhite"], R["glass"], R["navy"], R["teal"]

    # --- Ground contact shadow (bottom & right) ---
    for x in range(2, 32):
        c.shadow(x, 30, inner=(x <= 30))
    for x in range(4, 31):
        c.shadow(x, 31, inner=False)
    for y in range(4, 30):
        c.shadow(31, y, inner=(y >= 20))

    # --- 1) 3/4 Steel Roof & Top Structural Frame (y=2..10, x=1..30) [32% top plane] ---
    # Outer dark steel C-channel roof frame
    c.rect(1, 2, 30, 10, steel[2])
    c.hline(1, 30, 2, kuro[1])       # back top outline
    c.hline(2, 29, 3, steel[4])      # inner back steel flange
    c.vline(1, 2, 10, steel[1])      # left roof rail outline
    c.vline(2, 3, 9, steel[5])       # sunlit left roof channel
    c.vline(29, 3, 9, steel[3])      # right roof channel
    c.vline(30, 2, 10, kuro[0])      # right roof outline
    # Center roof seam bar (x=15..16)
    c.vline(15, 3, 9, steel[4])
    c.vline(16, 3, 9, steel[2])

    # Recessed light-grey ribbed prefab steel roof panels (left x=3..14, right x=17..28, y=4..8)
    for px0, px1 in [(3, 14), (17, 28)]:
        for y in range(4, 9):
            for x in range(px0, px1 + 1):
                # Subtle corrugated longitudinal steel roof ribs every 3px
                is_rib_hi = ((x - px0) % 3 == 1)
                is_rib_lo = ((x - px0) % 3 == 2)
                if y == 4:
                    col = ibushi[3]
                elif is_rib_hi:
                    col = steel[6] if x < 18 else ibushi[6]
                elif is_rib_lo:
                    col = ibushi[4] if x < 18 else ibushi[3]
                else:
                    col = ibushi[5] if x < 20 else ibushi[4]
                c.set(x, y, col)

    # Corner gusset bolts & small electrical conduit box on roof (x=23..26, y=5..7)
    for gx, gy in [(2, 3), (29, 3), (2, 9), (29, 9)]:
        c.set(gx, gy, steel[6] if gx < 15 else steel[4])
    c.rect(23, 5, 26, 7, steel[3])
    c.hline(23, 26, 5, steel[5])
    c.hline(23, 26, 7, kuro[2])

    # Crisp sunlit front roof eaves fascia (y=9..10)
    c.hline(2, 29, 9, steel[6])
    c.hline(18, 29, 9, steel[5])
    c.hline(1, 30, 10, kuro[2])
    c.set(1, 10, steel[1]); c.set(30, 10, kuro[0])

    # --- 2) Front Wall Vertical Framing & Twin Half-Blind Windows (y=11..20, x=1..30) ---
    # Eave overhang cast shadow at y=11
    c.hline(1, 30, 11, kuro[0])

    # Vertical steel wall posts: left (x=1..2), center mullion (x=15..16), right (x=29..30)
    for y in range(12, 30):
        c.set(1, y, kuro[1])
        c.set(2, y, steel[4] if y < 22 else steel[3])
        c.set(15, y, steel[4] if y < 21 else ibushi[4])
        c.set(16, y, steel[2] if y < 21 else ibushi[2])
        c.set(29, y, steel[2])
        c.set(30, y, kuro[0])

    # Twin Aluminum-Sash Windows: Left (x=3..14, y=12..19), Right (x=17..28, y=12..19)
    for wx0, wx1 in [(3, 14), (17, 28)]:
        # Inner aluminum window sash frame
        c.vline(wx0, 12, 19, steel[2])
        c.vline(wx1, 12, 19, kuro[1])

        # A) Half-Drawn White Venetian Blinds (y=12..16, x=wx0+1 .. wx1-1)
        bx0, bx1 = wx0 + 1, wx1 - 1
        for by in range(12, 17):
            is_slat_lit = (by % 2 == 0)
            for bx in range(bx0, bx1 + 1):
                if by == 16:
                    # Bottom weighted blind rail
                    col = white[6] if bx < bx0 + 6 else cw[4]
                elif is_slat_lit:
                    col = white[6] if (bx < 16) else white[5]
                else:
                    # Shaded slat underside
                    col = cw[2] if (bx < 18) else cw[1]
                # Two vertical blind ladder cords per window
                if bx in (bx0 + 2, bx1 - 2) and by != 16:
                    col = white[4] if is_slat_lit else cw[3]
                c.set(bx, by, col)

        # B) Dark Unlit Office Interior Seen Below Blinds (y=17..19, x=bx0..bx1)
        for by in range(17, 20):
            for bx in range(bx0, bx1 + 1):
                if by == 17:
                    col = navy[0]  # shadow directly beneath blind bottom rail
                else:
                    col = glass[0] if (bx + by) % 3 != 0 else kuro[0]
                c.set(bx, by, col)

        # Subtle interior silhouette hint + crisp diagonal window glass glint
        c.set(bx1 - 2, 19, kuro[2])
        c.set(bx1 - 1, 19, steel[1])
        # Diagonal glass reflection
        c.set(bx0 + 1, 19, glass[4])
        c.set(bx0 + 2, 18, glass[5])
        c.set(bx0 + 3, 18, glass[3])
        # Thin white blind pull-cord & plastic acorn knob dangling on right of each window
        c.set(bx1 - 1, 17, cw[3])
        c.set(bx1 - 1, 18, white[5])

    # Protruding steel window sill across both bays (y=20) + under-sill shadow (y=21)
    c.hline(2, 29, 20, steel[5])
    c.hline(17, 29, 20, ibushi[5])
    c.hline(2, 29, 21, kuro[1])
    c.set(15, 21, steel[2]); c.set(16, 21, kuro[1])

    # --- 3) Lower Grey Ribbed Steel Waist Wall (아래 회색 강판 허리벽, y=22..29) ---
    for px0, px1 in [(3, 14), (17, 28)]:
        for y in range(22, 28):
            for x in range(px0, px1 + 1):
                # Pressed horizontal steel panel grooves at y=24 and y=26
                if y in (24, 26):
                    col = ibushi[2] if x < 16 else ibushi[1]
                elif y in (25, 27):
                    col = ibushi[5] if x < 14 else ibushi[4]
                else:
                    col = ibushi[4] if x < 16 else ibushi[3]
                c.set(x, y, col)
        # Corner panel rivets
        c.set(px0 + 1, 22, steel[5])
        c.set(px1 - 1, 22, steel[3])
        c.set(px0 + 1, 27, steel[3])
        c.set(px1 - 1, 27, ibushi[2])

    # Subtle warehouse scuff marks near bottom waist
    c.set(6, 27, ibushi[2]); c.set(7, 27, ibushi[2]); c.set(24, 27, ibushi[1])

    # Dark steel baseboard kick-plate (y=28..29, x=1..30)
    c.hline(2, 29, 28, kuro[2])
    c.hline(17, 29, 28, kuro[1])
    c.hline(1, 30, 29, kuro[0])

    return c.save("jp-ogv2-in-wh-office-cabin.png")


# =============================================================================
# 5. jp-ogv2-in-wh-tarp-pile.png (32x32, 2x2)
#    Contraband crates stacked under folded blue poly tarp with hemp ropes;
#    bottom-right corner lifted to expose nailed wooden crate corner
# =============================================================================
def gen_tarp_pile() -> Path:
    c = Canvas(32, 32)
    blue, navy, cw, steel = R["blue"], R["navy"], R["coolwhite"], R["steel"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    straw, cream, kuro = R["straw"], R["cream"], R["kuro"]

    # --- Ground contact shadow (bottom-right) ---
    for y in range(29, 31):
        for x in range(3, 30):
            if y == 30 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 28))
    for y in range(8, 30):
        c.shadow(29, y, inner=(y >= 21))
        if y >= 14:
            c.shadow(30, y, inner=False)

    # --- 1) 3/4 Top Plane of Stacked Crates Under Taut Blue Poly Tarp (y=3..14, x=2..28) ---
    # Left crate stack is slightly taller (starts y=3, x=3..16); right crate stack steps down (starts y=5, x=17..28)
    for x in range(2, 29):
        if x == 2:
            y_top = 5
        elif x <= 16:
            y_top = 3 if 4 <= x <= 15 else 4
        elif x == 17:
            y_top = 4
        elif x <= 27:
            y_top = 5 if x <= 26 else 6
        else:
            y_top = 7

        for y in range(y_top, 15):
            # Material-tinted navy/blue perimeter outline
            if y == y_top:
                c.set(x, y, blue[1] if x < 16 else navy[1])
                continue
            if x == 2:
                c.set(x, y, blue[2] if y < 11 else blue[1])
                continue
            if x == 28:
                c.set(x, y, navy[0])
                continue

            # Front-top tarp brow crease (y=13..14) before dropping down front face
            if y == 14:
                if x < 16:
                    c.set(x, y, blue[5] if x % 4 != 0 else blue[4])
                else:
                    c.set(x, y, blue[4] if x < 24 else blue[3])
                continue

            # Diagonal tarp valley between higher left crate & lower right crate (x=16..18)
            if x == 16 and y < 13:
                c.set(x, y, blue[2])
                continue
            if x == 17 and y < 13:
                c.set(x, y, navy[2] if y > 6 else blue[1])
                continue

            # Diagonal tension folds & glossy poly sheen across top plane
            fold = (x + y * 2) % 7
            if x < 15 and y < 8:
                col = blue[5] if fold in (0, 1) else blue[4]
            elif x < 16:
                col = blue[4] if fold != 3 else blue[3]
            elif x < 24:
                col = blue[4] if (y < 9 and fold == 0) else blue[3]
            else:
                col = blue[2] if fold != 0 else blue[3]
            c.set(x, y, col)

    # Crisp plastic specular glints along taut top crate corners
    for sx, sy in [(5, 5), (6, 5), (12, 5), (13, 6), (20, 7), (21, 7), (6, 13), (7, 13)]:
        c.set(sx, sy, cw[5] if sx < 14 else blue[5])

    # --- 2) Draped Front Vertical Blue Tarp (y=15..28) ---
    # Left & center full-drop tarp skirt (x=2..17, y=15..28)
    # Right side (x=18..28) hangs down to y=19..20 where it is folded back over the wooden crate!
    for x in range(2, 29):
        y_end = 28 if x <= 17 else (20 if x == 18 else 19)
        for y in range(15, y_end + 1):
            if x == 2:
                c.set(x, y, navy[1] if y < 24 else navy[0])
                continue
            if x == 28:
                c.set(x, y, navy[0])
                continue
            if y == 28 and x <= 17:
                c.set(x, y, navy[0])  # grounded bottom tarp hem outline
                continue
            if y == 27 and x <= 17:
                # Double-stitched bottom tarp hem
                c.set(x, y, blue[2] if x % 3 != 0 else navy[2])
                continue

            # Heavy vertical & slightly diagonal draped tarp folds
            pleat = (x + (y - 15) // 3) % 4
            if pleat == 0:
                col = blue[3] if x < 15 else blue[2]
            elif pleat == 1:
                col = blue[2]
            elif pleat == 2:
                col = blue[1] if y < 24 else navy[1]
            else:
                col = navy[1] if x < 20 else navy[0]
            c.set(x, y, col)

    # Metal tarp grommet eyelets along bottom-left hem
    c.set(5, 27, steel[5]); c.set(13, 27, steel[4])

    # --- 3) Exposed Nailed Wooden Contraband Crate at Bottom-Right (x=18..28, y=20..28) ---
    # Cast shadow from lifted tarp overhang onto top/left of exposed crate
    c.hline(18, 28, 20, dw[0])
    c.vline(18, 20, 28, dw[0])
    c.hline(19, 27, 21, wood[1])

    # Wooden crate body (x=19..28, y=22..28)
    for y in range(22, 29):
        for x in range(19, 29):
            if x == 28 or y == 28:
                c.set(x, y, wood[0])  # crisp dark wood outer & bottom outline
            elif x in (19, 20):
                # Left vertical corner stile of exposed crate
                c.set(x, y, cedar[4] if x == 19 else wood[4])
            elif x == 27:
                # Right vertical corner stile
                c.set(x, y, wood[2])
            elif y == 25:
                # Horizontal plank seam across crate face
                c.set(x, y, wood[1])
            else:
                # Warm pine crate planks with subtle grain
                c.set(x, y, cedar[5] if (y in (22, 26) and x < 25) else (cedar[4] if x < 25 else wood[4]))

    # Crate iron nails & abstract stencil bar mark (no letters!)
    for nx, ny in [(19, 22), (19, 27), (27, 22), (27, 27)]:
        c.set(nx, ny, dw[1])
    c.set(24, 23, kuro[2]); c.set(25, 23, kuro[2])  # tiny stencil dash

    # Diagonal folded-back blue tarp flap above exposed crate (x=16..28, y=18..22)
    # Shows lighter creased tarp fold turning upward from (17,22) -> (21,19) -> (27,20)
    flap_pixels = [
        (16, 23, navy[0]), (17, 22, blue[3]), (17, 23, blue[2]), (17, 24, navy[1]),
        (18, 20, blue[4]), (18, 21, steel[5]),  # grommet at lifted corner!
        (19, 19, blue[4]), (20, 19, blue[4]), (21, 19, blue[3]),
        (24, 19, blue[3]), (25, 19, blue[3]), (26, 20, blue[2]), (27, 20, navy[2]),
    ]
    for fx, fy, fcol in flap_pixels:
        c.set(fx, fy, fcol)

    # --- 4) Twisted Tan Hemp Lashing Ropes & Knots (위로 방수포 주름과 밧줄) ---
    # Horizontal top rope (y=8, x=3..27) + pinch shadow at y=9
    for x in range(3, 28):
        c.set(x, 8, cream[5] if x % 2 == 0 else straw[3])
        if x not in (28,):
            c.set(x, 9, navy[1] if x < 18 else navy[0])

    # Horizontal brow/waist binding rope (y=15, x=3..27) + pinch shadow at y=16
    for x in range(3, 28):
        c.set(x, 15, straw[5] if x % 2 == 1 else straw[3])
        c.set(x, 16, navy[0])

    # Left vertical lashing rope (x=9, y=3..28) + 1px shadow at x=10
    for y in range(3, 29):
        if y == 28:
            c.set(9, y, straw[1])
        else:
            c.set(9, y, cream[5] if y % 2 == 0 else straw[3])
            if y >= 5:
                c.set(10, y, navy[0] if y != 8 and y != 15 else straw[2])

    # Right vertical lashing rope (x=22, y=5..28 — binds over tarp AND down across exposed crate!)
    for y in range(5, 29):
        if y == 28:
            c.set(22, y, wood[1])
        else:
            c.set(22, y, straw[5] if y % 2 == 0 else straw[3])
            if y <= 19 and y not in (8, 15):
                c.set(23, y, navy[0])
            elif 21 <= y <= 27:
                c.set(23, y, wood[1])  # rope shadow on wooden crate planks

    # Chunky rope cross-knots at intersections (9,8), (22,8), (9,15), (22,15)
    for kx, ky in [(9, 8), (22, 8), (9, 15), (22, 15)]:
        c.set(kx - 1, ky, straw[4])
        c.set(kx, ky, cream[6] if kx == 9 else straw[5])
        c.set(kx + 1, ky, straw[2])
        c.set(kx, ky + 1, straw[3])

    return c.save("jp-ogv2-in-wh-tarp-pile.png")


# =============================================================================
# 6. jp-ogv2-in-wh-container-v.png (32x112, 2x7)
#    Red 20ft vertical steel shipping container: pressed corrugated roof,
#    south-end double cargo doors, 4 locking bars, handles, hinges, corner castings.
#    Strictly ZERO text or logos.
# =============================================================================
def gen_container_v() -> Path:
    c = Canvas(32, 112)
    red, maple, brick, org = R["red"], R["maple"], R["brick"], R["orange"]
    steel, kuro, cw = R["steel"], R["kuro"], R["coolwhite"]
    cha = R["cha"]

    # --- Ground contact shadow (right side x=30..31 & south base y=109..110) ---
    for y in range(5, 110):
        c.shadow(30, y, inner=True)
        if y >= 8:
            c.shadow(31, y, inner=False)
    for x in range(3, 32):
        c.shadow(x, 109, inner=(x <= 29))
    for x in range(5, 31):
        c.shadow(x, 110, inner=False)

    # --- 1) Long Corrugated Red Steel Roof (y=2..82, x=2..29) ---
    # North top header rail (y=2..4)
    c.hline(2, 29, 2, maple[0])
    c.hline(5, 26, 3, red[3])
    c.hline(5, 26, 4, red[2])

    # Longitudinal West & East steel top side rails (x=2..4 and x=27..29, y=5..80)
    for y in range(5, 81):
        # West (left) sunlit side rail
        c.set(2, y, maple[1] if y < 65 else maple[0])
        c.set(3, y, red[5] if y < 40 else red[4])
        c.set(4, y, red[3])
        # East (right) shaded side rail
        c.set(27, y, red[2])
        c.set(28, y, maple[3] if y < 50 else maple[2])
        c.set(29, y, maple[0])

    # Recessed roof panel drainage border strips (x=5 and x=26) + transverse pressed ribs (x=6..25)
    for y in range(5, 81):
        # Flat border strips where pressed corrugations terminate
        c.set(5, y, red[2] if y % 5 != 4 else maple[2])
        c.set(26, y, maple[2] if y % 5 != 4 else maple[1])

        # Transverse welded sheet seams at y=23, 42, 61
        if y in (23, 42, 61):
            for x in range(6, 26):
                c.set(x, y, maple[1] if x > 16 else red[1])
            for wx in range(7, 25, 5):
                c.set(wx, y, red[3])  # spot-weld rivet dots
            continue

        # 5px-pitch ISO pressed roof corrugations
        phase = (y - 5) % 5
        for x in range(6, 26):
            # Subtle left-to-right sun falloff across the 20px pressed panel width
            lit_zone = 1 if x < 13 else (0 if x < 20 else -1)
            if phase == 0:
                # Sunlit upper rib bevel
                col = red[5] if lit_zone == 1 else (red[4] if lit_zone == 0 else red[3])
            elif phase in (1, 2):
                # Raised flat rib crown
                col = red[4] if (lit_zone == 1 and phase == 1) else (red[3] if lit_zone >= 0 else brick[3])
            elif phase == 3:
                # Shaded south-facing rib slope
                col = red[2] if lit_zone >= 0 else maple[2]
            else:
                # Deep pressed trough
                col = maple[2] if lit_zone == 1 else maple[1]
            c.set(x, y, col)

    # Tasteful subtle harbor oxide/weathering patches on roof (small cohesive clusters, zero noise)
    weather_patches = [
        (7, 18, brick[4]), (8, 18, cha[3]), (8, 19, brick[3]),
        (21, 24, cha[2]),  (22, 24, brick[2]), (23, 24, cha[3]),
        (10, 43, brick[3]), (11, 43, cha[3]),
        (19, 62, cha[2]),  (20, 62, brick[2]), (20, 63, cha[2]),
        (13, 74, brick[4]), (14, 74, brick[3]),
    ]
    for wx, wy, wcol in weather_patches:
        c.set(wx, wy, wcol)

    # --- 2) ISO Cast-Steel Corner Castings (모서리 쇠붙이) on Roof & Front ---
    def draw_corner_casting(cx: int, cy: int, right_side: bool, bottom_corner: bool = False) -> None:
        # 4x3 heavy steel block with dark oblong twistlock aperture
        base_hi = steel[4] if right_side else steel[5]
        base_mid = steel[3] if right_side else steel[4]
        base_lo = steel[1] if right_side else steel[2]
        c.rect(cx, cy, cx + 3, cy + 2, base_mid)
        c.hline(cx, cx + 3, cy, kuro[1] if bottom_corner else base_hi)
        c.hline(cx, cx + 3, cy + 2, kuro[0] if bottom_corner else base_lo)
        if right_side:
            c.vline(cx + 3, cy, cy + 2, kuro[0])
        else:
            c.vline(cx, cy, cy + 2, steel[2])
        # Dark twistlock hole
        hx = cx + 2 if right_side else cx + 1
        c.set(hx, cy + 1, kuro[0])

    # North-West & North-East roof corner castings (y=2..4)
    draw_corner_casting(2, 2, right_side=False)
    draw_corner_casting(26, 2, right_side=True)

    # South-Top roof/header corner castings (y=81..83)
    draw_corner_casting(2, 81, right_side=False)
    draw_corner_casting(26, 81, right_side=True)

    # South-Top red steel header beam between castings (x=6..25, y=81..84)
    for x in range(6, 26):
        c.set(x, 81, red[5] if x < 16 else red[4])  # bright front-top header bevel!
        c.set(x, 82, red[4] if x < 18 else red[3])
        c.set(x, 83, red[2] if x < 18 else maple[2])
    c.hline(2, 29, 84, maple[0])  # header drip lip overhang

    # --- 3) South End Double Cargo Doors (y=85..108, x=2..29) ---
    # Vertical red steel corner posts (x=2..4 and x=27..29, y=85..105)
    for y in range(85, 106):
        c.set(2, y, maple[1])
        c.set(3, y, red[4] if y < 98 else red[3])
        c.set(4, y, red[2])
        c.set(27, y, red[2])
        c.set(28, y, maple[2])
        c.set(29, y, maple[0])

    # Bottom ISO corner castings (y=106..108)
    draw_corner_casting(2, 106, right_side=False, bottom_corner=True)
    draw_corner_casting(26, 106, right_side=True, bottom_corner=True)

    # Heavy bottom steel sill beam (x=6..25, y=106..108)
    c.hline(6, 25, 106, kuro[1])
    for x in range(6, 26):
        c.set(x, 107, red[2] if x < 16 else maple[2])
    # Sill stiffener cutouts
    for sx in (9, 10, 21, 22):
        c.set(sx, 107, kuro[1])
    c.hline(6, 25, 108, maple[0])

    # Recessed double doors: Left door (x=5..15, y=85..105), Right door (x=16..26, y=85..105)
    # Dark EPDM rubber weather-seal perimeter & center split (x=15..16)
    c.hline(5, 26, 85, kuro[0])  # deep top door gasket + header shadow
    for y in range(86, 106):
        for x in range(5, 27):
            if x == 5 or x == 26:
                c.set(x, y, kuro[1])  # side rubber gasket
            elif x == 15:
                c.set(x, y, kuro[1])  # center overlap Astragal seal
            elif x == 16:
                c.set(x, y, kuro[0])  # center split shadow
            elif y == 105:
                c.set(x, y, kuro[1])  # bottom rubber seal
            else:
                # Pressed horizontal red door panel ribs
                if y in (88, 92, 96, 100, 103):
                    col = maple[1] if x > 16 else red[1]
                elif y in (89, 93, 97, 101, 104):
                    col = red[4] if x < 15 else red[3]
                else:
                    col = red[3] if x < 15 else red[2]
                c.set(x, y, col)

    # 8 Heavy Door Hinges (경첩): 4 on left post (x=3..5) & 4 on right post (x=26..28)
    for hy in (87, 92, 97, 102):
        # Left hinge leaf + pin
        c.set(3, hy, steel[5]); c.set(4, hy, steel[4]); c.set(5, hy, red[4])
        c.set(3, hy + 1, steel[3]); c.set(4, hy + 1, kuro[1])
        # Right hinge leaf + pin
        c.set(26, hy, red[3]); c.set(27, hy, steel[4]); c.set(28, hy, steel[3])
        c.set(27, hy + 1, kuro[1]); c.set(28, hy + 1, steel[2])

    # 4 Full-Height Galvanized Steel Locking Bars (잠금 막대 넷: x=8, 12, 19, 23)
    for bx in (8, 12, 19, 23):
        # Top & bottom cam-lock keepers engaging header (y=84..85) and sill (y=105..106)
        c.set(bx, 84, steel[4])
        c.set(bx, 85, steel[5])
        c.set(bx, 105, steel[4])
        c.set(bx, 106, steel[3])

        # Vertical galvanized locking rod shaft (y=86..104) + 1px dark cast shadow on right
        for y in range(86, 105):
            if y in (90, 101):
                # Rod guide bracket collar
                c.set(bx, y, steel[3])
            else:
                c.set(bx, y, cw[5] if (y < 94 and bx < 15) else steel[5])
            # Cast shadow immediately to right of rod (without overwriting center gasket)
            if bx + 1 not in (15, 16, 26):
                c.set(bx + 1, y, maple[0] if y not in (90, 101) else kuro[1])

    # 4 Forged Steel Locking Handles & Retainer Latches (손잡이, y=98..99)
    # Left door handles project right from x=8 and x=12; right door handles project left from x=19 and x=23
    for hx0, hx1 in [(8, 10), (12, 14), (17, 19), (21, 23)]:
        c.hline(hx0, hx1, 98, steel[6] if hx0 < 15 else steel[5])
        c.hline(hx0, hx1, 99, kuro[1])  # crisp handle drop shadow
        # Latch retainer catch tab
        mid_x = (hx0 + hx1) // 2
        c.set(mid_x, 97, steel[4])

    return c.save("jp-ogv2-in-wh-container-v.png")


def main() -> None:
    funcs = [
        gen_pallet,
        gen_fluor_broken,
        gen_fountain_dry,
        gen_office_cabin,
        gen_tarp_pile,
        gen_container_v,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
