#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b03_as.

Generates 6 Gold-standard 3/4 top-down RPG interior props for `jp-city`:
  1. jp-ogv2-in-as-bookshelf-fallen.png (32x16, 2x1) - Fallen abandoned school bookshelf & spilled books
  2. jp-ogv2-in-as-piano-broken.png     (32x48, 2x3) - Broken dusty grand piano with cracked lid & missing keys
  3. jp-ogv2-in-bath-bucket.png         (16x16, 1x1) - Glossy Japanese bath washbasin (senmenki) with clear water
  4. jp-ogv2-in-bath-stool.png          (16x16, 1x1) - Low molded plastic bath stool (furo-isu) showing 3 legs
  5. jp-ogv2-in-bathtub.png             (32x32, 2x2) - Japanese unit-bath tub with water, inner wall & apron hatch
  6. jp-ogv2-in-bathtub-lid.png         (32x32, 2x2) - Unit-bath tub with half-folded shutter lid & warm steam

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
# 1. jp-ogv2-in-as-bookshelf-fallen.png (32x16, 2x1) - Fallen School Bookshelf
# =============================================================================
def gen_bookshelf_fallen() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    stone, conc, cream, white = R["stone"], R["concrete"], R["cream"], R["white"]
    red, maple, navy, blue = R["red"], R["maple"], R["navy"], R["blue"]
    fol, midori, org, yel = R["foliage"], R["midori"], R["orange"], R["yellow"]

    # --- Ground contact shadow (bottom-right & around spilled books) ---
    for x in range(3, 30):
        c.shadow(x, 13, inner=True)
        c.shadow(x, 14, inner=(4 <= x <= 28))
    for x in range(5, 27):
        if x in (6, 7, 11, 12, 20, 21, 22):
            c.shadow(x, 15, inner=False)
    for y in range(4, 14):
        c.shadow(28, y, inner=True)
        if y >= 6:
            c.shadow(29, y, inner=False)

    # --- Spilled Book 0 (upper-left corner peeking out behind fallen base, x=1..4, y=2..6) ---
    c.rect(1, 3, 2, 6, navy[1])
    c.set(1, 3, navy[3])
    c.set(1, 4, cream[5])
    c.set(1, 5, navy[2])

    # --- Main Fallen Tall Bookshelf Body (lying face-down horizontally: x=2..27, y=1..12) ---
    # Crown molding at right end (x=26..27, y=1..12 - top of the tall bookcase before it fell!)
    c.vline(27, 1, 12, dw[0])
    c.vline(26, 1, 8, cedar[4])
    c.set(26, 1, wood[1])
    c.set(26, 2, cedar[5])
    c.vline(26, 9, 12, wood[2])
    c.set(26, 9, cedar[5])
    c.set(26, 12, dw[0])

    # Outer structural oak frame surrounding upward-facing back panel (x=2..25, y=1..8)
    c.hline(2, 25, 1, wood[1])
    c.hline(3, 18, 1, wood[2])
    c.vline(2, 2, 8, wood[2])
    c.vline(3, 2, 8, cedar[5])  # sunlit left frame bevel
    c.hline(3, 25, 2, cedar[5])  # sunlit north frame bevel
    for x in range(4, 16, 3):
        c.set(x, 2, cedar[6])
    c.vline(25, 2, 8, wood[2])

    # Recessed tongue-and-groove vertical backboards (x=4..24, y=3..7)
    # Divided by central structural rail at x=14..15
    for y in range(3, 8):
        for x in range(4, 25):
            if x == 14:
                c.set(x, y, cedar[4] if y < 6 else wood[4])
                continue
            if x == 15:
                c.set(x, y, wood[2])
                continue
            # Vertical backboard plank grooves every 3px
            plank_seam = ((x - 4) % 3 == 2)
            lit = (x + y) < 15
            shd = (x > 19 and y > 4)
            if plank_seam:
                col = wood[1] if shd else wood[2]
            elif lit:
                col = cedar[4] if ((x + y) % 2 == 0) else wood[5]
            elif shd:
                col = wood[2] if (y % 2 == 0) else cha[2]
            else:
                col = wood[4] if ((x * 2 + y) % 3 != 0) else cedar[3]
            c.set(x, y, col)

    # Tiny oxidized nail dots along central batten & frame
    for ny in (3, 5, 7):
        c.set(14, ny, dw[2])
        c.set(4, ny, wood[2])
        c.set(24, ny, dw[1])

    # Patchy pale abandoned-school dust settled across the upward back panel
    dust_patches = [
        (5, 3, stone[5]), (6, 3, conc[5]), (7, 3, stone[4]),
        (5, 4, stone[4]), (6, 4, stone[5]), (8, 4, stone[3]),
        (10, 5, stone[4]), (11, 5, conc[4]), (11, 6, stone[3]),
        (21, 3, stone[4]), (22, 3, conc[4]), (22, 4, stone[3]),
        (16, 6, stone[4]), (17, 7, stone[3]),
    ]
    for dx, dy, dcol in dust_patches:
        c.set(dx, dy, dcol)

    # Splintered crack in the thin plywood back panel (x=17..19, y=3..6)
    # revealing dark interior & a bright red/teal book spine trapped inside!
    c.set(17, 3, cedar[5])  # splintered bright wood edge
    c.set(18, 3, dw[0])
    c.set(17, 4, dw[1])
    c.set(18, 4, red[3])    # trapped book spine inside shelf!
    c.set(19, 4, dw[0])
    c.set(18, 5, dw[0])
    c.set(19, 5, midori[4]) # adjacent green book inside!
    c.set(19, 6, dw[1])
    c.set(20, 5, cedar[4])  # splinter lip

    # --- Crisp Front-Top Bevel Lip (y=8..9) & South Side Plank Thickness (y=9..12) ---
    # Bright sunlit edge where top plane meets vertical side slab
    for x in range(2, 26):
        c.set(x, 8, cedar[6] if x < 12 else (cedar[5] if x < 21 else cedar[4]))
    c.set(2, 8, wood[2])

    # Vertical side plank face (y=9..11, x=2..25) showing shelf tenon mortises!
    # Shelf ends (남쪽 옆으로 선반 끝) visible at x=8..9, x=14..15, x=20..21
    for y in range(9, 12):
        for x in range(2, 26):
            if x == 2:
                c.set(x, y, wood[1])
            elif x == 25:
                c.set(x, y, dw[1])
            elif y == 9:
                c.set(x, y, wood[5] if x < 15 else wood[4])
            elif y == 10:
                c.set(x, y, wood[3] if ((x + y) % 4 != 0) else cha[3])
            else:
                c.set(x, y, wood[2] if x < 18 else dw[2])

    # Visible shelf-end tenon joints along the side plank (3 internal shelves + base rail)
    for sx in (3, 9, 15, 21):
        c.set(sx, 9, cedar[4])
        c.set(sx, 10, dw[1])
        c.set(sx + 1, 10, cha[2])
        c.set(sx, 11, dw[0])

    # Dark recessed gap beneath the face-down front edge (y=12, x=2..25)
    c.hline(2, 25, 12, dw[0])
    c.set(2, 12, wood[0])

    # --- Spilled & Scattered Books Around the Fallen Shelf ---
    # 1) Open splayed crimson textbook pinned half-under front-left (x=4..8, y=11..14)
    c.hline(4, 8, 14, maple[0])
    c.hline(4, 8, 12, red[3])
    c.set(4, 13, red[2]); c.set(8, 13, maple[1])
    # Open cream pages with center crease
    c.set(5, 12, white[6]); c.set(5, 13, cream[5])
    c.set(6, 12, cream[3]); c.set(6, 13, stone[2])  # spine gutter
    c.set(7, 12, white[5]); c.set(7, 13, cream[4])

    # 2) Tilted navy hardcover protruding at front-center (x=11..14, y=12..14)
    c.rect(11, 12, 13, 14, navy[2])
    c.set(11, 12, navy[4]); c.set(12, 12, yel[4]); c.set(13, 12, navy[3])
    c.hline(11, 13, 13, cream[5])  # fore-edge pages
    c.set(14, 13, navy[0])
    c.hline(11, 13, 14, navy[0])

    # 3) Loose dusty paper / worksheet slipped out on front-right (x=19..22, y=12..14)
    c.set(20, 12, white[5]); c.set(21, 12, cream[5])
    c.set(19, 13, white[6]); c.set(20, 13, stone[3]); c.set(21, 13, cream[4]); c.set(22, 13, stone[2])
    c.set(20, 14, stone[1]); c.set(21, 14, stone[2])

    # 4) Two tumbled books spilled past the right crown end (x=27..30, y=8..13)
    # Green reference volume (x=27..30, y=8..10)
    c.hline(27, 29, 8, fol[4])
    c.set(27, 8, fol[5]); c.set(30, 8, fol[1])
    c.set(27, 9, fol[3]); c.set(28, 9, cream[6]); c.set(29, 9, cream[4]); c.set(30, 9, fol[0])
    c.hline(27, 30, 10, fol[0])
    # Ochre/orange workbook below it (x=26..29, y=11..13)
    c.hline(26, 28, 11, org[4])
    c.set(26, 11, yel[4]); c.set(29, 11, org[1])
    c.set(26, 12, org[3]); c.set(27, 12, white[5]); c.set(28, 12, cream[4]); c.set(29, 12, org[0])
    c.hline(26, 29, 13, org[0])

    return c.save("jp-ogv2-in-as-bookshelf-fallen.png")


# =============================================================================
# 2. jp-ogv2-in-as-piano-broken.png (32x48, 2x3) - Broken Music Room Grand Piano
# =============================================================================
def gen_piano_broken() -> Path:
    c = Canvas(32, 48)
    kuro, steel, asph, ink = R["kuro"], R["steel"], R["asphalt"], R["ink"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, white, cw, stone = R["cream"], R["white"], R["coolwhite"], R["stone"]
    yel, org, brk = R["yellow"], R["orange"], R["brick"]

    # Grand piano S-curve right boundary per y (y=4..31), left spine at x=4
    def right_edge(y: int) -> int:
        if y == 4:
            return 13
        if y == 5:
            return 16
        if y == 6:
            return 18
        if y in (7, 8):
            return 19
        if y in (9, 10, 11):
            return 20
        if y in (12, 13):
            return 19  # subtle grand-piano waist indent!
        if y == 14:
            return 20
        if y == 15:
            return 21
        if y == 16:
            return 23
        if y == 17:
            return 25
        if y == 18:
            return 26
        return 27  # full front width y=19..31

    # --- Floor shadows: cast pool under elevated grand piano belly, legs & lyre ---
    # Soft dark ambient pool on the floor under the curved body (y=36..45)
    for y in range(37, 45):
        for x in range(5, 29):
            if y == 44 and (x < 7 or x > 27):
                continue
            if (y in (37, 38)) or (12 <= x <= 20 and y <= 44):
                c.shadow(x, y, inner=(13 <= x <= 19 and y <= 43))
    # Rear tail leg peeking at upper-mid under-belly (x=10..12, y=36..40) + its shadow
    c.vline(10, 36, 39, kuro[2])
    c.vline(11, 36, 39, kuro[0])
    c.set(10, 40, org[2]); c.set(11, 40, dw[1])  # rusted rear caster
    c.shadow(12, 39, inner=True); c.shadow(12, 40, inner=False); c.shadow(11, 41, inner=False)

    # Right-side case drop shadow (y=8..37)
    for y in range(8, 37):
        rx = right_edge(min(y, 31))
        c.shadow(rx + 1, y + 2, inner=True)
        if y >= 17:
            c.shadow(rx + 2, y + 2, inner=False)

    # --- Top Lid Surface (y=4..26) + 3D Curved Piano Case Belt (y=25..31) ---
    for y in range(4, 27):
        rx = right_edge(y)
        lx = 5 if y == 4 else 4
        for x in range(lx, rx + 1):
            # Material-tinted dark ebony outlines (kuro[0..1], ink[0])
            if y == 4 or (y == 5 and x >= 14):
                c.set(x, y, kuro[2] if x < 11 else kuro[1])
            elif x == lx:
                # Left straight spine with glossy top-left lacquer bevel
                c.set(x, y, kuro[3] if y < 18 else kuro[2])
            elif x == lx + 1:
                c.set(x, y, kuro[6] if y < 15 else kuro[5])
            elif x == rx:
                c.set(x, y, kuro[0])
            elif x == rx - 1 and y >= 7:
                # Curved right lid bevel catching subtle cool room light
                c.set(x, y, kuro[4] if y in (16, 17, 18) else kuro[3])
            else:
                # Glossy ebony lacquer lid gradient (top-left sheen -> deep mirror kuro)
                diag = x + y
                if diag < 15:
                    col = kuro[4] if ((x + y) % 3 == 0) else kuro[3]
                elif diag < 24:
                    col = kuro[3] if (x < 9) else kuro[2]
                elif diag < 34:
                    col = kuro[2] if ((x * 2 + y) % 5 != 0) else asph[1]
                else:
                    col = kuro[1]
                c.set(x, y, col)

    # Brass lid hinges along left spine (x=4..5)
    for hy in (8, 16, 23):
        c.set(4, hy, org[3])
        c.set(5, hy, yel[3])

    # --- Heavy Pale Dust Blanket on the Abandoned Piano Lid ---
    # Settled grey-white chalky dust speckles & soft patches on flat lid areas
    dust_zones = [
        (7, 6, cw[3]), (8, 6, stone[4]), (9, 6, kuro[5]), (10, 6, cw[4]),
        (6, 7, kuro[5]), (7, 7, cw[4]), (8, 7, cw[5]), (9, 7, stone[4]), (11, 7, kuro[5]),
        (7, 8, stone[4]), (8, 8, cw[3]), (13, 8, kuro[5]), (14, 8, cw[3]),
        (6, 10, kuro[5]), (7, 10, stone[3]), (15, 10, cw[3]), (16, 10, kuro[5]),
        (7, 12, cw[3]), (8, 12, kuro[5]), (16, 12, stone[4]), (17, 12, cw[3]),
        (6, 15, stone[3]), (7, 15, cw[3]), (8, 16, kuro[5]),
        (18, 18, kuro[5]), (19, 18, cw[3]), (20, 18, stone[4]), (21, 18, kuro[5]),
        (19, 19, stone[3]), (20, 19, cw[4]), (22, 20, kuro[5]), (23, 20, cw[3]),
        (8, 20, kuro[5]), (9, 21, stone[4]), (10, 21, cw[3]), (11, 22, kuro[5]),
    ]
    for dx, dy, dcol in dust_zones:
        c.set(dx, dy, dcol)

    # --- Long Jagged Structural Crack Across Lid + Glimpse of Gilded Harp & Strings! ---
    # Main fracture running from (9, 8) down-right to (21, 24), plus secondary branch
    crack_spine = [
        (9, 8), (10, 9), (10, 10), (11, 11), (12, 12), (12, 13),
        (13, 14), (14, 15), (14, 16), (15, 17), (16, 18), (17, 19),
        (17, 20), (18, 21), (19, 22), (20, 23), (20, 24),
    ]
    for idx, (cx_p, cy_p) in enumerate(crack_spine):
        # Dark split cavity + warm copper/gold harp string glimpse in wider middle gap (idx 4..11)
        if 4 <= idx <= 11:
            c.set(cx_p, cy_p, dw[0])
            # Widened fracture revealing gilded cast-iron frame & copper strings inside!
            c.set(cx_p + 1, cy_p, yel[3] if (cy_p % 2 == 0) else org[3])
            c.set(cx_p - 1, cy_p, wood[4] if idx % 2 == 0 else cedar[4])  # splintered wood core!
            c.set(cx_p + 2, cy_p, cw[4] if idx in (5, 8, 10) else kuro[5])  # bright cracked lacquer lip
        else:
            c.set(cx_p, cy_p, dw[0])
            c.set(cx_p + 1, cy_p, cw[3] if idx % 2 == 0 else kuro[5])

    # Secondary hairline fracture branching left from (13, 14) -> (9, 17)
    for bx, by, bcol in [
        (12, 15, dw[1]), (11, 15, kuro[5]),
        (11, 16, dw[0]), (10, 16, cw[3]),
        (10, 17, dw[1]), (9, 18, kuro[4]),
    ]:
        c.set(bx, by, bcol)

    # --- Battered Music Desk & Crooked Tattered Sheet Music (x=7..24, y=23..27) ---
    # Folded front lid lip & upright music stand
    c.hline(5, 26, 25, kuro[4])
    c.hline(5, 26, 26, kuro[1])
    # Tilted carved ebony music rack (x=8..22, y=23..26)
    c.hline(9, 21, 23, kuro[3])
    c.rect(9, 24, 21, 26, kuro[0])
    c.hline(8, 22, 26, wood[3])  # worn brass/wood music ledge
    # Crooked yellowed sheet music page slumped on left of music stand (x=10..15, y=22..25)
    c.rect(10, 23, 14, 25, cream[5])
    c.set(10, 22, cream[6]); c.set(11, 22, white[5]); c.set(12, 22, cream[4])
    c.set(11, 24, stone[2]); c.set(13, 24, stone[2])  # tiny musical staff ink marks
    c.set(14, 23, cream[3]); c.set(15, 25, cream[4])  # dog-eared corner

    # --- Protruding Keybed, Cheek Blocks & Broken 88-Key Keyboard (x=3..28, y=27..35) ---
    # Left cheek block (x=3..5, y=27..35) & Right cheek block (x=26..28, y=27..35)
    for bx0, bx1, is_left in [(3, 5, True), (26, 28, False)]:
        c.rect(bx0, 27, bx1, 35, kuro[2] if is_left else kuro[1])
        c.hline(bx0, bx1, 27, kuro[5] if is_left else kuro[4])  # sunlit top bevel of cheek block
        c.hline(bx0, bx1, 28, kuro[3] if is_left else kuro[2])
        c.vline(bx0 if is_left else bx1, 27, 35, kuro[0])
        c.hline(bx0, bx1, 35, kuro[0])

    # Recessed fallboard & red baize keybed strip (x=6..25, y=27..29)
    c.hline(6, 25, 27, kuro[3])
    c.hline(6, 25, 28, kuro[0])
    c.hline(6, 25, 29, brk[2])  # traditional crimson felt strip above piano keys!

    # Piano keyboard (x=6..25, y=30..33: 20px wide)
    # Missing white-key toothless gaps at x in {9, 10, 15, 20, 21}; crooked sunken key at x=16
    missing_cols = {9, 10, 15, 20, 21}
    black_key_cols = {7, 12, 14, 18, 23}
    for x in range(6, 26):
        if x in missing_cols:
            # Deep dark gap where ivory keys broke off, exposing rusty key pins!
            c.set(x, 30, ink[0])
            c.set(x, 31, dw[0])
            c.set(x, 32, wood[2] if x in (9, 20) else ink[0])  # exposed wooden key balance pin
            c.set(x, 33, ink[0])
        elif x == 16:
            # Half-sunken yellowed/tilted loose key
            c.set(x, 30, kuro[1])
            c.set(x, 31, cream[3])
            c.set(x, 32, cream[4])
            c.set(x, 33, cream[2])
        else:
            # Intact aged-ivory key + ebony sharp on upper half
            if x in black_key_cols:
                c.set(x, 30, kuro[2])
                c.set(x, 31, kuro[0])
            else:
                c.set(x, 30, white[6] if x < 15 else cream[6])
                c.set(x, 31, cream[5] if (x % 2 == 0) else white[5])
            # White key front & lip (y=32..33)
            c.set(x, 32, white[6] if (x % 2 == 0) else cream[5])
            c.set(x, 33, cream[3] if (x % 2 == 1) else cw[3])

    # Keybed front rail under keys (y=34..35, x=3..28)
    c.hline(4, 27, 34, kuro[2])
    c.hline(6, 13, 34, kuro[3])
    # Tarnished brass nameplate in center of keybed rail
    c.set(15, 34, yel[3]); c.set(16, 34, org[3])
    c.hline(3, 28, 35, kuro[0])

    # --- Front Turned Legs (left x=4..6, right x=25..27) & Rusted Pedal Lyre (y=36..45) ---
    for lx in (4, 25):
        for y in range(36, 44):
            # Turned leg profile: wider block at y=36..37, tapered shaft y=38..43
            if y in (36, 37):
                c.set(lx, y, kuro[3] if lx == 4 else kuro[2])
                c.set(lx + 1, y, kuro[2] if lx == 4 else kuro[1])
                c.set(lx + 2, y, kuro[0])
            else:
                c.set(lx, y, kuro[3] if (lx == 4 and y < 41) else kuro[2])
                c.set(lx + 1, y, kuro[1])
                if y == 39:
                    c.set(lx, y, kuro[4])  # turned ring highlight
        # Rusted brass caster wheel at bottom of leg (y=44..45)
        c.set(lx, 44, org[3]); c.set(lx + 1, 44, brk[2])
        c.set(lx, 45, dw[1]);  c.set(lx + 1, 45, ink[0])
        c.shadow(lx + 2, 44, inner=True)
        c.shadow(lx + 2, 45, inner=False)
        c.shadow(lx + 1, 46, inner=False)

    # Central Pedal Lyre & Rusted Three Pedals (x=13..18, y=36..45)
    # Diagonalbrace shadow behind lyre
    c.set(12, 36, kuro[1]); c.set(19, 36, kuro[1])
    # Left & right vertical lyre rods (x=14 and x=17, y=36..42)
    for y in range(36, 43):
        c.set(14, y, kuro[3] if y < 40 else kuro[2])
        c.set(15, y, ink[0] if y in (36, 42) else CLEAR)
        c.set(17, y, kuro[1])
    c.hline(13, 18, 42, kuro[2])
    c.hline(13, 18, 43, kuro[0])
    # 3 Rusted/oxidized pedals protruding forward at y=43..45 (una corda, sostenuto, damper)
    c.set(13, 44, org[3]); c.set(13, 45, brk[2])
    c.set(15, 44, yel[2]); c.set(15, 45, org[2])
    c.set(18, 44, org[4]); c.set(18, 45, brk[3])
    for sx in range(13, 20):
        c.shadow(sx, 45, inner=True)
        c.shadow(sx, 46, inner=False)

    # Tiny fallen broken ivory key piece on the dusty floor near front-left!
    c.set(8, 43, cream[5]); c.set(9, 43, cream[3])
    c.shadow(9, 44, inner=False)

    return c.save("jp-ogv2-in-as-piano-broken.png")


# =============================================================================
# 3. jp-ogv2-in-bath-bucket.png (16x16, 1x1) - Japanese Bath Washbasin (Oke)
# =============================================================================
def gen_bath_bucket() -> Path:
    c = Canvas(16, 16)
    cream, yel, org, wood = R["cream"], R["yellow"], R["orange"], R["wood"]
    glass, teal, white = R["glass"], R["teal"], R["white"]

    # --- Ground contact shadow (bottom-right, crisp opaque ink) ---
    for x in range(4, 13):
        c.shadow(x, 13, inner=(5 <= x <= 11))
    for x in range(6, 12):
        c.shadow(x, 14, inner=False)
    c.shadow(13, 10, inner=True)
    c.shadow(13, 11, inner=True)
    c.shadow(13, 12, inner=False)

    # --- 3/4 Elliptical Molded Plastic Washbasin (x=2..13, y=3..12) ---
    # Warm glossy ivory-yellow polypropylene (classic Japanese sento/unit-bath oke)
    # Row-by-row horizontal span for clean anti-jaggy pixel ellipse:
    #   y=3:  x=5..10 (6px)  - back top rim outline
    #   y=4:  x=3..12 (10px) - back rim highlight & inner lip
    #   y=5:  x=2..13 (12px) - upper basin + water meniscus
    #   y=6:  x=2..13 (12px) - wide water middle
    #   y=7:  x=2..13 (12px) - lower water middle
    #   y=8:  x=2..13 (12px) - front rolled rim highlight!
    #   y=9:  x=2..13 (12px) - upper exterior wall
    #   y=10: x=2..13 (12px) - mid exterior wall
    #   y=11: x=3..12 (10px) - tapered lower wall
    #   y=12: x=4..11 (8px)  - bottom rim

    # y=3: Back rim outline (material-tinted warm amber-brown, zero black)
    c.hline(5, 10, 3, yel[1])
    c.set(5, 3, yel[2]); c.set(6, 3, yel[2])

    # y=4: Sunlit upper-left rim + inner shaded wall above water
    c.set(3, 4, yel[2]); c.set(4, 4, white[6])
    c.hline(5, 10, 4, cream[4])  # inner back wall above water
    c.set(5, 4, cream[5])
    c.set(11, 4, yel[4]); c.set(12, 4, yel[1])

    # y=5..7: Rolled side rims + shimmering clear turquoise bathwater inside!
    water_rows = {
        5: [glass[6], white[6], glass[5], teal[4], teal[4], glass[4], glass[3], teal[2]],
        6: [glass[5], glass[6], teal[5], glass[5], white[6], teal[4], glass[4], teal[3]],
        7: [teal[4], glass[5], glass[5], teal[4], teal[4], glass[4], teal[3], glass[3]],
    }
    for y in (5, 6, 7):
        c.set(2, y, yel[2] if y < 7 else yel[1])      # left outer edge
        c.set(3, y, white[6] if y == 5 else yel[5])   # bright sunlit left rim
        for dx, wcol in enumerate(water_rows[y]):
            c.set(4 + dx, y, wcol)
        c.set(12, y, yel[4] if y == 5 else yel[3])    # right rim
        c.set(13, y, yel[0])                          # right outer edge

    # y=8: Front rolled rim sweeping across in front of the water!
    c.set(2, 8, yel[1])
    c.set(3, 8, yel[5])
    c.set(4, 8, white[6]); c.set(5, 8, white[6]); c.set(6, 8, cream[6])
    c.set(7, 8, cream[6]); c.set(8, 8, yel[5]);   c.set(9, 8, yel[5])
    c.set(10, 8, yel[4]);  c.set(11, 8, yel[4]);  c.set(12, 8, yel[3])
    c.set(13, 8, yel[0])

    # y=9..10: Smooth glossy front plastic cylinder wall (vertical specular bar at x=4..5!)
    for y in (9, 10):
        c.set(2, y, yel[1])
        c.set(3, y, yel[4] if y == 9 else yel[3])
        c.set(4, y, white[6] if y == 9 else cream[6])  # crisp plastic cylinder reflection!
        c.set(5, y, yel[5])
        c.set(6, y, yel[4]); c.set(7, y, yel[4]); c.set(8, y, yel[4] if y == 9 else yel[3])
        c.set(9, y, yel[3]); c.set(10, y, yel[3] if y == 9 else yel[2])
        c.set(11, y, yel[2]); c.set(12, y, yel[1])
        c.set(13, y, wood[1])

    # y=11: Tapered lower curve (x=3..12)
    c.set(3, 11, yel[1])
    c.set(4, 11, yel[4]); c.set(5, 11, yel[4]); c.set(6, 11, yel[3])
    c.set(7, 11, yel[3]); c.set(8, 11, yel[3]); c.set(9, 11, yel[2])
    c.set(10, 11, yel[2]); c.set(11, 11, yel[1])
    c.set(12, 11, wood[1])

    # y=12: Grounded bottom rim (x=4..11)
    c.set(4, 12, wood[1])
    c.hline(5, 9, 12, yel[1])
    c.set(5, 12, yel[2])
    c.set(10, 12, wood[1]); c.set(11, 12, wood[0])

    return c.save("jp-ogv2-in-bath-bucket.png")


# =============================================================================
# 4. jp-ogv2-in-bath-stool.png (16x16, 1x1) - Molded Plastic Bath Stool (3 Legs)
# =============================================================================
def gen_bath_stool() -> Path:
    c = Canvas(16, 16)
    blue, navy, glass, cw, white, kuro = (
        R["blue"], R["navy"], R["glass"], R["coolwhite"], R["white"], R["kuro"]
    )

    # --- Under-stool floor shadow & bottom-right contact shadow ---
    for x in range(3, 14):
        c.shadow(x, 12, inner=(4 <= x <= 12))
        c.shadow(x, 13, inner=(3 <= x <= 12))
    c.shadow(3, 14, inner=False); c.shadow(4, 14, inner=False)
    c.shadow(11, 14, inner=False); c.shadow(12, 14, inner=False); c.shadow(13, 14, inner=False)
    c.shadow(14, 11, inner=False); c.shadow(14, 12, inner=False); c.shadow(14, 13, inner=False)

    # --- 1) Rear/Center Third Leg visible beneath arched seat (x=7..8, y=9..11) ---
    # Clearly shows the 3rd back support leg in recessed shade!
    c.set(7, 9, navy[1]);  c.set(8, 9, navy[0])
    c.set(7, 10, blue[2]); c.set(8, 10, navy[1])
    c.set(7, 11, kuro[2]); c.set(8, 11, kuro[1])  # anti-slip rubber pad on 3rd leg

    # --- 2) Contoured 3/4 Top Seat Surface (x=2..13, y=3..7) ---
    # y=3: Back edge outline (x=4..11)
    c.hline(4, 11, 3, blue[2])
    c.set(4, 3, blue[3]); c.set(11, 3, blue[1])

    # y=4: Sunlit upper seat curve (x=3..12)
    c.set(3, 4, blue[3])
    c.set(4, 4, white[6]); c.set(5, 4, glass[6]); c.set(6, 4, blue[5])
    c.set(7, 4, blue[5]);  c.set(8, 4, blue[5]);  c.set(9, 4, blue[4])
    c.set(10, 4, blue[4]); c.set(11, 4, blue[3])
    c.set(12, 4, blue[1])

    # y=5..6: Wide seat deck (x=2..13) with iconic central oval drainage hole (x=6..9)!
    for y in (5, 6):
        c.set(2, y, blue[2])
        c.set(3, y, glass[6] if y == 5 else blue[5])
        c.set(4, y, blue[5]); c.set(5, y, blue[4])
        # Center oval hand/drain slot (x=6..9)
        if y == 5:
            c.set(6, 5, blue[2])
            c.set(7, 5, R["ink"][0]); c.set(8, 5, R["ink"][0])
            c.set(9, 5, blue[2])
        else:
            c.set(6, 6, blue[3])
            c.set(7, 6, blue[5]); c.set(8, 6, blue[4])  # sunlit lower inner rim of slot
            c.set(9, 6, blue[3])
        c.set(10, y, blue[4]); c.set(11, y, blue[4] if y == 5 else blue[3])
        c.set(12, y, blue[3]); c.set(13, y, blue[1])

    # y=7: Front top bevel highlight of contoured seat (x=2..13)
    c.set(2, 7, blue[2])
    c.set(3, 7, white[6]); c.set(4, 7, white[6]); c.set(5, 7, glass[6])
    c.set(6, 7, blue[5]);  c.set(7, 7, blue[5]);  c.set(8, 7, blue[5])
    c.set(9, 7, blue[5]);  c.set(10, 7, blue[4]); c.set(11, 7, blue[4])
    c.set(12, 7, blue[3]); c.set(13, 7, blue[1])

    # --- 3) Molded Front Skirt & Arched Cutout (y=8..9) ---
    # y=8: Continuous thick rolled rim across front
    c.set(2, 8, blue[1])
    c.set(3, 8, blue[4]); c.set(4, 8, blue[4]); c.set(5, 8, blue[3])
    c.set(6, 8, blue[3]); c.set(7, 8, blue[3]); c.set(8, 8, blue[3])
    c.set(9, 8, blue[2]); c.set(10, 8, blue[2]); c.set(11, 8, blue[2])
    c.set(12, 8, blue[2]); c.set(13, 8, navy[0])

    # y=9: Arched skirt shoulders transitioning into left & right flared legs
    c.set(2, 9, blue[1]); c.set(3, 9, blue[4]); c.set(4, 9, blue[3]); c.set(5, 9, blue[1])
    c.set(10, 9, blue[1]); c.set(11, 9, blue[3]); c.set(12, 9, blue[2]); c.set(13, 9, navy[0])

    # --- 4) Front-Left Flared Leg (x=2..4, y=10..13) & Front-Right Leg (x=11..13, y=10..13) ---
    for y in (10, 11, 12):
        # Front-left leg (glossy plastic highlight on x=3)
        c.set(2, y, blue[1])
        c.set(3, y, glass[5] if y == 10 else blue[4])
        c.set(4, y, blue[2] if y < 12 else blue[1])

        # Front-right leg (shaded right side)
        c.set(11, y, blue[2] if y < 12 else blue[1])
        c.set(12, y, blue[3] if y == 10 else blue[2])
        c.set(13, y, navy[0])

    # Dark rubber anti-slip feet at y=13 on both front legs
    c.set(2, 13, kuro[1]); c.set(3, 13, kuro[3]); c.set(4, 13, kuro[1])
    c.set(11, 13, kuro[1]); c.set(12, 13, kuro[2]); c.set(13, 13, kuro[0])

    return c.save("jp-ogv2-in-bath-stool.png")


# =============================================================================
# Shared Helper: Japanese Unit-Bath Bathtub Chassis (32x32, 2x2)
# =============================================================================
def _draw_bathtub_base(c: Canvas) -> None:
    """Draw the shared 32x32 unit-bath FRP/porcelain chassis, water, tap & apron."""
    white, cw, tile, steel = R["white"], R["coolwhite"], R["tile"], R["steel"]
    glass, teal, blue = R["glass"], R["teal"], R["blue"]
    red = R["red"]

    # --- Ground contact shadow (bottom y=28..30 & right side x=30) ---
    for y in range(28, 31):
        for x in range(3, 31):
            if y == 30 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(7, 29):
        c.shadow(30, y, inner=(y < 27))

    # --- 1) 3/4 Top FRP/Ceramic Tub Rim & Deck (x=2..29, y=5..18) ---
    # Material-tinted cool ceramic outline (tile[1..2], cw[0] - zero black!)
    c.hline(2, 29, 5, tile[2])
    c.set(2, 5, tile[3]); c.set(29, 5, tile[1])
    c.vline(2, 6, 18, cw[1])
    c.vline(29, 6, 18, tile[1])

    # Smooth porcelain/FRP top deck fill (y=6..17, x=3..28)
    for y in range(6, 18):
        for x in range(3, 29):
            if y == 6:
                col = white[6] if x < 20 else white[5]
            elif y == 17:
                # Crisp bright front bullnose highlight!
                col = white[6] if x < 23 else white[5]
            elif x == 3:
                col = white[6] if y < 14 else white[5]
            elif x >= 27:
                # Wider right-side armrest/headrest rim
                col = cw[4] if x == 28 else white[5]
            else:
                col = white[5] if (x + y < 26) else cw[4]
            c.set(x, y, col)

    # Softly rounded front bullnose underside bevel at y=18
    c.hline(3, 28, 18, cw[4])
    c.hline(4, 18, 18, white[4])
    c.set(2, 18, cw[0]); c.set(29, 18, tile[0])

    # Wall-side Chrome Mixer Tap & Hot/Cold Indicators on North Ledge (x=6..11, y=4..7)
    # Protruding slightly at y=4..5 like a real unit-bath deck faucet!
    c.hline(7, 10, 4, steel[2])
    c.set(7, 5, steel[5]); c.set(8, 5, white[6]); c.set(9, 5, steel[4]); c.set(10, 5, steel[2])
    c.set(6, 6, red[3])     # hot water dot
    c.set(7, 6, steel[4]); c.set(8, 6, steel[5]); c.set(9, 6, steel[3])
    c.set(11, 6, blue[4])   # cold water dot
    # Spout tip reaching toward tub rim at (8, 7)
    c.set(8, 7, white[6]); c.set(9, 7, steel[3])

    # Small recessed soap dish on north-right ledge (x=22..25, y=6)
    c.set(22, 6, cw[3]); c.set(23, 6, cw[2]); c.set(24, 6, cw[3])

    # --- 2) Recessed Inner Tub Basin, Porcelain Inner Walls & Clear Bathwater (x=5..26, y=8..16) ---
    # Inner rim lip bevel at y=7 (x=5..26) & x=4 (y=8..16)
    c.hline(5, 26, 7, cw[2])
    c.vline(4, 8, 16, cw[3])
    c.vline(27, 8, 16, white[5])  # sunlit inner right lip catching top-left light!

    # Visible north & left sloped inner porcelain walls above water line (y=8..9, x=5..26)
    for y in (8, 9):
        for x in range(5, 27):
            if x == 5:
                col = cw[2]
            elif x > 22:
                col = cw[3] if y == 8 else tile[5]
            else:
                col = cw[4] if (y == 8 and x < 16) else cw[3]
            c.set(x, y, col)
    # Left inner vertical wall strip down to water bottom (x=5, y=10..16)
    for y in range(10, 16):
        c.set(5, y, glass[4] if y == 10 else teal[3])

    # Chrome circulation reheater port (oihaki nozzle) on right inner wall (x=24..25, y=9)
    c.set(24, 9, steel[5]); c.set(25, 9, steel[2])

    # Warm Turquoise Bathwater Surface (x=5..26, y=10..16)
    for y in range(10, 17):
        for x in range(5, 27):
            # Submerged molded sitting bench on right side (x=21..26, y=11..16)
            in_bench = (x >= 21 and y >= 11)
            if y == 10:
                # Bright water meniscus line along north inner wall!
                col = white[6] if x in (7, 8, 14, 15) else (glass[6] if x < 21 else glass[5])
            elif y == 16:
                # Shaded front inner water margin right behind front rim
                col = teal[2] if in_bench else glass[3]
            elif in_bench:
                # Refracted submerged bench step
                if x == 21 or y == 11:
                    col = glass[5]  # submerged step bevel highlight
                else:
                    col = teal[3] if ((x + y) % 3 != 0) else glass[3]
            else:
                # Deep crystal-clear bathwater gradient
                if x + y < 22:
                    col = glass[5]
                elif x + y < 29:
                    col = teal[4] if (y % 2 == 0) else glass[4]
                else:
                    col = glass[4] if ((x + y) % 2 == 0) else blue[4]
            c.set(x, y, col)

    # Crisp horizontal pixel water shimmer & silver chain-stopper dot!
    c.hline(7, 12, 12, glass[6])
    c.set(8, 12, white[6]); c.set(9, 12, white[6])
    c.hline(13, 18, 14, glass[5])
    c.set(15, 14, glass[6])
    c.hline(8, 11, 15, glass[5])
    # Tiny chrome drain chain running down north-left wall into water (x=6, y=8..11)
    c.set(6, 8, steel[4]); c.set(6, 9, steel[3]); c.set(6, 10, glass[6])

    # --- 3) Front Vertical Unit-Bath Apron & Inspection Hatch (점검구, x=2..29, y=19..28) ---
    # Under-rim shadow groove at y=19
    c.hline(2, 29, 19, cw[1])
    c.set(2, 19, cw[0]); c.set(29, 19, tile[0])

    # Main vertical FRP apron slab (y=20..27, x=2..29)
    for y in range(20, 28):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, cw[1])
            elif x == 29:
                c.set(x, y, tile[1] if y < 25 else tile[0])
            elif y == 20:
                c.set(x, y, white[4] if x < 16 else cw[4])
            elif y == 27:
                c.set(x, y, cw[2] if x < 18 else cw[1])
            else:
                if x < 12:
                    col = cw[4] if y < 24 else cw[3]
                elif x < 22:
                    col = cw[3]
                else:
                    col = cw[2]
                c.set(x, y, col)

    # Sanitary recessed kick-base seal at y=28
    c.hline(2, 29, 28, tile[1])
    c.hline(3, 18, 28, cw[0])
    c.set(29, 28, tile[0])

    # Recessed Unit-Bath Inspection Access Panels (점검구: left main hatch x=5..16, right panel x=18..26, y=21..26)
    for px0, px1, has_latches in [(5, 16, True), (18, 26, True)]:
        # Top & left recessed shadow seam
        c.hline(px0, px1, 21, cw[1])
        c.vline(px0, 21, 26, cw[1])
        # Bottom & right subtle catch-light / flush seam
        c.hline(px0 + 1, px1, 26, white[4] if px0 == 5 else cw[4])
        c.vline(px1, 22, 26, cw[2])
        if has_latches:
            # Quarter-turn service latch caps at upper corners
            c.set(px0 + 1, 22, steel[3])
            c.set(px1 - 1, 22, steel[3])
        # Finger-pull service notch centered on bottom of main left inspection hatch
        if px0 == 5:
            c.hline(9, 12, 25, cw[1])
            c.hline(9, 12, 26, cw[2])


# =============================================================================
# 5. jp-ogv2-in-bathtub.png (32x32, 2x2) - Japanese Unit-Bath Bathtub
# =============================================================================
def gen_bathtub() -> Path:
    c = Canvas(32, 32)
    _draw_bathtub_base(c)
    return c.save("jp-ogv2-in-bathtub.png")


# =============================================================================
# 6. jp-ogv2-in-bathtub-lid.png (32x32, 2x2) - Bathtub with Half-Folded Lid
# =============================================================================
def gen_bathtub_lid() -> Path:
    c = Canvas(32, 32)
    _draw_bathtub_base(c)

    white, cw, cream, tile, steel = (
        R["white"], R["coolwhite"], R["cream"], R["tile"], R["steel"]
    )
    glass, teal = R["glass"], R["teal"]

    # --- 1) Cast Shadow of Half-Lid onto Open Left Water Surface (x=13..14, y=8..16) ---
    c.set(13, 8, cw[2]);  c.set(14, 8, tile[3])
    c.set(13, 9, tile[4]); c.set(14, 9, tile[2])
    for y in range(10, 17):
        c.set(13, y, teal[2] if y > 10 else glass[4])
        c.set(14, y, tile[2] if y < 16 else tile[1])

    # --- 2) Half-Folded Insulated Accordion Bath Lid (furo-buta) on Right Half (x=15..28, y=5..18) ---
    # Leftmost section (x=15..18, y=5..17) is a DOUBLE-STACKED folded accordion pleat (1px taller!)
    # Flat unrolled shutter slats cover x=19..28, y=6..17.

    # Cast drop shadow of lid front edge onto the tub's front bullnose rim at y=18
    c.hline(15, 28, 18, cw[2])
    c.hline(15, 19, 18, cw[1])  # deeper shadow under double-stacked fold!

    # A) Double-stacked folded section on left (x=15..18, y=5..17)
    # Top outline & rubberized end-cap trim at y=5
    c.hline(15, 18, 5, tile[2])
    # Left vertical edge of stacked fold (x=15, y=6..17)
    c.vline(15, 6, 17, tile[2])
    # Folded upper slab surface (x=16..18, y=6..14) - bright sunlit warm-white insulated resin
    for y in range(6, 15):
        c.set(16, y, white[6] if y < 12 else cream[6])
        c.set(17, y, cream[6] if y < 11 else cream[5])
        c.set(18, y, cw[3])  # fold crease shadow where top flap bends back!
    # Front 2-layer stacked edge profile at y=15..17 (clearly showing 2 stacked panels!)
    c.set(15, 15, tile[3]); c.set(16, 15, white[6]); c.set(17, 15, cream[6]); c.set(18, 15, cw[4])  # top panel lip
    c.set(15, 16, tile[1]); c.set(16, 16, tile[3]);  c.set(17, 16, tile[2]);  c.set(18, 16, tile[2])  # crease between 2 stacked flaps!
    c.set(15, 17, tile[2]); c.set(16, 17, cw[5]);    c.set(17, 17, cw[4]);    c.set(18, 17, cw[3])    # lower panel front edge

    # B) Flat ribbed shutter lid slats covering right half of tub (x=19..28, y=6..17)
    # North rubberized anti-mold edge rail (y=6..7)
    c.hline(19, 28, 6, tile[2])
    c.hline(19, 27, 7, tile[4])
    c.set(28, 7, tile[2])

    # Vertical ribbed insulated slats (x=19..27, y=8..15): 2px wide slats + 1px flexible hinge groove
    for y in range(8, 16):
        for x in range(19, 28):
            rel = (x - 19) % 3
            if rel == 2:
                # Flexible silicone hinge groove between shutter slats
                col = cw[2] if y > 11 else cw[3]
            elif rel == 0:
                # Sunlit left side of curved shutter slat
                col = white[6] if (x < 24 and y < 13) else cream[6]
            else:
                # Softly shaded right side of shutter slat
                col = cream[5] if x < 25 else cw[4]
            c.set(x, y, col)
        # Right outer edge cap of lid at x=28
        c.set(28, y, tile[2] if y > 10 else tile[3])

    # Front rubberized end-cap trim & thickness of flat lid (y=16..17, x=19..28)
    for x in range(19, 28):
        is_groove = ((x - 19) % 3 == 2)
        c.set(x, 16, tile[4] if not is_groove else tile[3])
        c.set(x, 17, cw[3] if not is_groove else tile[2])
    c.set(28, 16, tile[2]); c.set(28, 17, tile[1])

    # --- 3) Delicate Warm Steam Wisps Rising from Uncovered Left Water (온기 보존 연출) ---
    steam_dots = [
        (7, 9, white[6]), (8, 8, cw[5]), (7, 7, white[6]), (8, 6, cw[4]), (7, 5, cw[3]),
        (11, 10, white[6]), (11, 9, cw[5]), (12, 8, white[6]), (11, 7, cw[4]), (12, 6, cw[3]),
    ]
    for sx, sy, scol in steam_dots:
        c.set(sx, sy, scol)

    return c.save("jp-ogv2-in-bathtub-lid.png")


def main() -> None:
    funcs = [
        gen_bookshelf_fallen,
        gen_piano_broken,
        gen_bath_bucket,
        gen_bath_stool,
        gen_bathtub,
        gen_bathtub_lid,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
