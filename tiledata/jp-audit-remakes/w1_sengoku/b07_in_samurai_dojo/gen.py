#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku / b07_in_samurai_dojo.

Generates 6 Sengoku-Edo samurai mansion & dojo interior objects in strict 3/4 RPG view:
  1. se-ogv2-in-armor.png       (16x48, 1x3) - Samurai yoroi-kabuto display on gusoku-bitsu chest
  2. se-ogv2-in-sword-rack.png  (16x32, 1x2) - Lacquered katana-kake holding katana & wakizashi
  3. se-ogv2-in-weapon-rack.png (32x32, 2x2) - Edo dojo wooden rack with bokken, shinai & yari
  4. se-ogv2-in-taiko.png       (16x32, 1x2) - Ceremonial taiko drum on crossed cedar stand + bachi
  5. se-ogv2-in-tokonoma.png    (32x48, 2x3) - Traditional tokonoma alcove with scroll & ikebana
  6. se-ogv2-in-scroll.png      (16x32, 1x2) - Wall-mounted sumi-e mountain & pine kakejiku scroll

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
        """Paint grounded contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. se-ogv2-in-armor.png (16x48, 1x3)
#    Iconic Sengoku samurai yoroi-kabuto mounted on lacquered gusoku-bitsu chest
# =============================================================================
def gen_in_armor() -> Path:
    c = Canvas(16, 48)
    kuro, steel = R["kuro"], R["steel"]
    dw, cha, wood = R["darkwood"], R["cha"], R["wood"]
    red, maple = R["red"], R["maple"]
    yel, cream, straw, navy = R["yellow"], R["cream"], R["straw"], R["navy"]

    # --- Grounded Contact Shadow (bottom-right of gusoku-bitsu chest) ---
    for y in range(44, 47):
        for x in range(2, 15):
            if y == 46 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 13))
    for y in range(33, 45):
        c.shadow(14, y, inner=(y >= 36))
        if y >= 37:
            c.shadow(15, y, inner=False)

    # --- Dark Lacquered Armor Chest (Gusoku-bitsu, x=1..13, y=31..45) ---
    # 3/4 Beveled Lid Top Plane (y=31..35, x=1..13)
    c.hline(2, 12, 31, dw[1])
    for y in range(32, 35):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, dw[2] if y < 34 else cha[3])
            elif x == 13:
                c.set(x, y, dw[0])
            else:
                # Glossy top-left urushi lacquer sheen across chest lid
                if x + (y - 32) < 6:
                    col = cha[4] if ((x + y) % 2 == 0) else dw[4]
                elif x > 9:
                    col = kuro[2] if y == 32 else dw[2]
                else:
                    col = dw[3] if y != 33 else cha[2]
                c.set(x, y, col)
    # Sunlit front-top lid bevel lip (y=35) + brass lid corner clasps (kanagu)
    c.hline(1, 13, 35, cha[4])
    c.hline(8, 12, 35, cha[3])
    c.set(1, 35, yel[5]); c.set(2, 35, yel[4])
    c.set(12, 35, yel[4]); c.set(13, 35, yel[2])
    c.set(1, 32, yel[4]); c.set(12, 32, yel[3])
    # Lid overhang shadow at y=36
    c.hline(1, 13, 36, dw[0])
    c.set(1, 36, yel[2]); c.set(13, 36, yel[1])

    # Front Vertical Lacquered Chest Body (y=37..45, x=1..13)
    for y in range(37, 45):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, dw[2])
            elif x == 13:
                c.set(x, y, dw[0])
            elif y == 37:
                c.set(x, y, cha[2] if x < 8 else dw[2])
            elif y == 43:
                c.set(x, y, dw[1])
            elif y == 44:
                c.set(x, y, cha[3] if x < 8 else dw[2])
            else:
                # Subtle horizontal urushi panel grain
                c.set(x, y, dw[3] if (x < 9 and y % 2 == 0) else (dw[2] if x < 11 else kuro[1]))

    # Footed chest base at y=45 (recessed center cutout)
    c.hline(1, 3, 45, dw[1])
    c.hline(11, 13, 45, dw[0])
    for x in range(4, 11):
        c.shadow(x, 45, inner=True)

    # Brass corner clasps & central golden clan crest / lock-plate on chest front
    for bx, col_hi, col_lo in [(1, yel[4], yel[3]), (12, yel[3], yel[1])]:
        c.set(bx, 37, col_hi); c.set(bx, 38, col_lo)
        c.set(bx, 43, col_hi); c.set(bx, 44, col_lo)
        if bx == 1:
            c.set(2, 37, yel[2]); c.set(2, 44, yel[2])
        else:
            c.set(11, 37, yel[2]); c.set(11, 44, yel[1])
    # Side braided crimson carrying cord knots on chest flanks
    c.set(3, 40, red[3]); c.set(11, 40, maple[2])
    # Central golden diamond mon & lock plate (x=6..8, y=39..42)
    c.set(7, 39, yel[5])
    c.set(6, 40, yel[4]); c.set(7, 40, yel[3]); c.set(8, 40, yel[4])
    c.set(7, 41, yel[2])
    c.set(7, 42, red[4])  # crimson lock tassel

    # --- Wooden Yoroi-Date Support Post Anchored into Chest Lid (y=30..33) ---
    c.rect(6, 30, 8, 33, dw[1])
    c.vline(6, 30, 32, wood[4])
    c.vline(7, 30, 32, wood[2])
    # Cast shadow of armor tassets & post onto chest lid
    c.hline(4, 11, 32, dw[1])
    c.hline(5, 10, 33, dw[2])

    # --- Flared 3-Panel Kusazuri Tassets (Armored Skirt, x=2..12, y=24..30) ---
    # 3 distinct overlapping panels: Left (2..5), Center (6..8), Right (9..12)
    for y in range(24, 31):
        row_idx = y - 24
        is_lace = (row_idx % 2 == 1)
        x_left = 3 if y < 26 else 2
        x_right = 11 if y < 26 else 12
        for x in range(x_left, x_right + 1):
            if x == x_left:
                c.set(x, y, kuro[1] if not is_lace else maple[1])
                continue
            if x == x_right:
                c.set(x, y, kuro[0] if not is_lace else maple[0])
                continue
            # Panel seam splits between left/center/right kusazuri flaps
            if y >= 26 and x in (5, 9) and not is_lace:
                c.set(x, y, kuro[0])
                continue
            if y == 30:
                # Golden hem rivets & crimson silk fringe
                c.set(x, y, yel[4] if x in (3, 7, 11) else (red[4] if x < 8 else red[2]))
            elif is_lace:
                c.set(x, y, red[4] if x < 6 else (red[3] if x < 9 else maple[2]))
            else:
                c.set(x, y, kuro[3] if x < 6 else (kuro[2] if x < 9 else kuro[1]))

    # --- Armored Kote Sleeves & Layered Sode Pauldrons + Do Cuirass (y=14..23) ---
    # Dark indigo brocade & iron kote sleeves tucked beside torso (y=21..24)
    for ky in range(21, 24):
        c.set(2, ky, navy[2]); c.set(3, ky, kuro[2])
        c.set(11, ky, kuro[1]); c.set(12, ky, navy[1])
    c.set(2, 23, yel[3]); c.set(12, 23, yel[2])  # tekko hand-plate glint

    # Broad 3/4 Sode Shoulder Shields: Left (x=1..4, y=14..20), Right (x=10..13, y=14..20)
    for sy in range(14, 21):
        is_lace = ((sy - 14) % 2 == 1)
        # Left sunlit sode
        c.set(1, sy, kuro[1] if sy > 14 else yel[3])
        if sy == 14:
            c.set(2, sy, yel[5]); c.set(3, sy, cha[5]); c.set(4, sy, yel[4])
        elif is_lace:
            c.set(2, sy, red[5]); c.set(3, sy, red[4]); c.set(4, sy, red[3])
        else:
            c.set(2, sy, kuro[4]); c.set(3, sy, kuro[3]); c.set(4, sy, kuro[2])
        # Right shaded sode
        c.set(13, sy, kuro[0])
        if sy == 14:
            c.set(10, sy, yel[4]); c.set(11, sy, cha[4]); c.set(12, sy, yel[3])
        elif is_lace:
            c.set(10, sy, red[3]); c.set(11, sy, maple[3]); c.set(12, sy, maple[1])
        else:
            c.set(10, sy, kuro[2]); c.set(11, sy, kuro[2]); c.set(12, sy, kuro[1])

    # Central Curved Do Cuirass (x=4..10, y=14..23)
    # Upper munaita brocade & gold breastplate trim (y=14..15)
    c.set(5, 14, yel[4]); c.set(6, 14, red[4]); c.set(7, 14, kuro[1]); c.set(8, 14, red[3]); c.set(9, 14, yel[3])
    c.set(4, 15, kuro[2]); c.set(5, 15, yel[5]); c.set(6, 15, cha[5]); c.set(7, 15, cha[4]); c.set(8, 15, cha[3]); c.set(9, 15, yel[3]); c.set(10, 15, kuro[1])

    # Alternating black urushi scales & vibrant crimson ake-odoshi lacing (y=16..21)
    for dy in range(16, 22):
        is_lace = (dy % 2 == 0)
        c.set(4, dy, kuro[2] if not is_lace else maple[2])
        c.set(10, dy, kuro[0])
        for dx in range(5, 10):
            if is_lace:
                col = red[5] if dx == 5 else (red[4] if dx <= 7 else (red[3] if dx == 8 else maple[2]))
            else:
                col = kuro[4] if dx == 5 else (kuro[3] if dx <= 7 else (kuro[2] if dx == 8 else kuro[1]))
            c.set(dx, dy, col)
    # Golden clan crest embossed on center of breastplate
    c.set(7, 17, yel[5]); c.set(6, 18, yel[4]); c.set(8, 18, yel[3])

    # Silk Uwobi Waist Sash & Front Bow Knot (y=22..23, x=4..10)
    c.hline(4, 10, 22, cream[4])
    c.set(4, 22, straw[2]); c.set(5, 22, cream[6]); c.set(10, 22, straw[1])
    c.set(6, 22, yel[4]); c.set(7, 22, yel[5]); c.set(8, 22, yel[3])
    c.hline(4, 10, 23, kuro[1])
    c.set(6, 23, cream[5]); c.set(7, 23, straw[3]); c.set(8, 23, cream[4])  # sash knot tails

    # --- Kabuto Helmet, Menpo War Mask, Shikoro Neck-Guard & Golden Crescent Horns (y=1..13) ---
    # Neck throat-guard (nodowa / yodarekake) at y=12..13
    c.hline(4, 10, 13, red[3])
    c.set(4, 13, maple[1]); c.set(5, 13, red[4]); c.set(9, 13, maple[2]); c.set(10, 13, kuro[0])

    # Flared layered Shikoro neck plates (x=2..4 and x=10..12, y=7..12)
    for hy in range(7, 13):
        lace = (hy % 2 == 1)
        if hy >= 8:
            c.set(2, hy, kuro[1] if not lace else maple[2])
            c.set(12, hy, kuro[0])
        c.set(3, hy, red[4] if lace else kuro[3])
        c.set(4, hy, red[3] if lace else kuro[2])
        c.set(10, hy, red[3] if lace else kuro[2])
        c.set(11, hy, maple[2] if lace else kuro[1])
    # Ornamental fukigaeshi ear turnbacks with gold studs
    c.set(3, 8, yel[4]); c.set(11, 8, yel[3])

    # Domed 3/4 Iron Hachi Helmet Bowl (x=4..10, y=3..8)
    c.hline(5, 9, 3, kuro[2])
    c.set(6, 3, kuro[4]); c.set(7, 3, kuro[3])
    # y=4..7 helmet dome with crisp top-left steel specular sheen
    dome_rows = [
        (4, [kuro[2], steel[5], kuro[5], kuro[3], kuro[2], kuro[1], kuro[0]]),
        (5, [kuro[2], kuro[5],  kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]]),
        (6, [kuro[2], kuro[4],  kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]),
        (7, [kuro[1], kuro[3],  kuro[2], kuro[2], kuro[1], kuro[1], kuro[0]]),
    ]
    for dy, cols in dome_rows:
        for idx, col in enumerate(cols):
            c.set(4 + idx, dy, col)
    # Mabizashi front visor rim at y=8
    c.set(5, 8, yel[4]); c.set(6, 8, cha[4]); c.set(7, 8, yel[5]); c.set(8, 8, cha[3]); c.set(9, 8, yel[3])

    # Fierce Lacquered Iron Menpo War-Mask (x=5..9, y=9..12)
    c.set(5, 9, kuro[2]); c.set(6, 9, kuro[0]); c.set(7, 9, kuro[3]); c.set(8, 9, kuro[0]); c.set(9, 9, kuro[1])
    c.set(5, 10, kuro[2]); c.set(6, 10, kuro[3]); c.set(7, 10, kuro[4]); c.set(8, 10, kuro[2]); c.set(9, 10, kuro[1])
    # Bristling mustache & crimson chin plate
    c.set(5, 11, cream[5]); c.set(6, 11, cream[6]); c.set(7, 11, red[3]); c.set(8, 11, cream[5]); c.set(9, 11, cream[3])
    c.set(5, 12, kuro[1]); c.set(6, 12, red[4]); c.set(7, 12, yel[4]); c.set(8, 12, red[3]); c.set(9, 12, kuro[0])

    # Sweeping Golden Crescent Kuwagata Horns & Central Sun-Jewel Maedate (y=1..6)
    kuwagata_pixels = [
        # Left sweeping crescent horn
        (2, 1, yel[5]),
        (2, 2, yel[5]), (3, 2, yel[4]),
        (2, 3, yel[3]), (3, 3, yel[5]),
        (3, 4, yel[4]), (4, 4, yel[5]),
        (4, 5, yel[3]), (5, 5, yel[4]),
        (5, 6, yel[3]), (6, 6, yel[4]),
        # Right sweeping crescent horn
        (12, 1, yel[4]),
        (11, 2, yel[4]), (12, 2, yel[3]),
        (11, 3, yel[4]), (12, 3, yel[2]),
        (10, 4, yel[4]), (11, 4, yel[3]),
        (9, 5, yel[3]),  (10, 5, yel[2]),
        (8, 6, yel[3]),  (9, 6, yel[2]),
        # Central maedate sun-disc & crimson jewel
        (7, 4, yel[5]),
        (6, 5, yel[5]), (7, 5, red[4]), (8, 5, yel[4]),
        (7, 6, yel[5]),
    ]
    for kx, ky, kcol in kuwagata_pixels:
        c.set(kx, ky, kcol)

    return c.save("se-ogv2-in-armor.png")


# =============================================================================
# 2. se-ogv2-in-sword-rack.png (16x32, 1x2)
#    Lacquered black wooden katana-kake holding matched katana & wakizashi
# =============================================================================
def gen_in_sword_rack() -> Path:
    c = Canvas(16, 32)
    kuro, dw, cha = R["kuro"], R["darkwood"], R["cha"]
    yel, red, maple = R["yellow"], R["red"], R["maple"]
    white, cream = R["white"], R["cream"]

    # --- Grounded Contact Shadow (y=27..30, x=2..15) ---
    for y in range(28, 30):
        for x in range(3, 15):
            if y == 29 and (x < 4 or x > 14):
                continue
            c.shadow(x, y, inner=(y == 28 and x <= 13))
    for y in range(22, 29):
        c.shadow(14, y, inner=(y >= 25))

    # --- 3/4 Footed Black-Urushi Lacquered Base (x=2..13, y=21..28) ---
    # 3/4 Horizontal Base Top Deck (y=21..24, x=2..13)
    c.hline(3, 12, 21, kuro[1])
    for y in (22, 23):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, kuro[3])
            elif x == 13:
                c.set(x, y, kuro[0])
            else:
                # Glossy lacquer top surface with diagonal top-left sheen
                if x + (y - 22) < 7:
                    c.set(x, y, kuro[4] if x != 5 else cha[3])
                elif x > 10:
                    c.set(x, y, kuro[2])
                else:
                    c.set(x, y, kuro[3] if y == 22 else dw[3])
    # Sunlit front-top lacquer bevel lip (y=24) with gold maki-e corner studs
    c.hline(2, 13, 24, cha[4])
    c.hline(9, 12, 24, cha[3])
    c.set(2, 24, yel[5]); c.set(13, 24, yel[3])
    c.set(2, 21, yel[3]); c.set(13, 21, yel[2])

    # Front Vertical Apron & Carved Bracket Feet (y=25..28, x=2..13)
    c.hline(2, 13, 25, dw[1])
    c.hline(2, 13, 26, kuro[2])
    c.set(2, 26, kuro[3]); c.set(13, 26, kuro[0])
    # Golden family crest medallion on center apron
    c.set(7, 25, yel[5]); c.set(8, 25, yel[4])
    c.set(7, 26, yel[3]); c.set(8, 26, yel[2])
    # Carved left & right bracket feet (x=2..4 and x=11..13) + arched center cutout
    for y in (27, 28):
        c.set(2, y, kuro[2] if y == 27 else kuro[1])
        c.set(3, y, dw[3] if y == 27 else kuro[1])
        c.set(4, y, kuro[1] if y == 27 else dw[0])
        c.set(11, y, kuro[1] if y == 27 else dw[0])
        c.set(12, y, dw[2] if y == 27 else kuro[0])
        c.set(13, y, kuro[0])
    c.set(2, 28, yel[3]); c.set(13, 28, yel[2])  # brass foot shoes
    for x in range(5, 11):
        c.shadow(x, 27, inner=True)
        c.shadow(x, 28, inner=True)

    # --- Twin Lacquered Uprights with Staghorn Cradles (x=4..5 & x=10..11, y=6..23) ---
    for ux in (4, 10):
        is_left = (ux == 4)
        for y in range(7, 23):
            c.set(ux, y, kuro[3] if is_left else kuro[2])
            c.set(ux + 1, y, dw[2] if is_left else kuro[1])
        # Scrolled warabite top finial with gold maki-e dot (y=6..7)
        c.set(ux, 6, yel[4] if is_left else yel[3])
        c.set(ux + 1, 6, kuro[2])
        # Cast shadow on base top deck
        c.set(ux + 2, 22, kuro[1])
        c.set(ux + 2, 23, dw[1])

    # Horizontal cross-stretcher bar stabilizing the uprights (y=19, x=6..9)
    c.hline(6, 9, 19, cha[3])
    c.hline(6, 9, 20, dw[1])

    # --- Upper Sword: Long Curved Katana (x=0..15, y=7..12, edge-up sori curve!) ---
    # Curve centerline y_top by x (graceful samurai katana sori dipping in middle, rising to tip):
    #   x=0..2: y=8..9 | x=3..4: y=9..10 | x=5: tsuba y=7..11 | x=6..10: y=9..10 | x=11..13: y=8..9 | x=14..15: y=7..8
    # 1) Wrapped Tsuka Hilt (x=0..4) - gold kashira + crimson/white diamond tsuka-ito wrap
    c.set(0, 8, yel[5]);  c.set(0, 9, yel[2])
    c.set(1, 8, red[4]);  c.set(1, 9, white[6]); c.set(1, 10, maple[1])
    c.set(2, 8, white[6]); c.set(2, 9, red[3]);  c.set(2, 10, kuro[1])
    c.set(3, 9, red[4]);  c.set(3, 10, cream[5]); c.set(3, 11, kuro[1])
    c.set(4, 9, white[5]); c.set(4, 10, red[3]); c.set(4, 11, maple[1])

    # 2) Golden Tsuba Guard (x=5, y=7..11) & Brass Habaki Collar (x=6)
    c.set(5, 7, yel[5])
    c.set(5, 8, yel[5])
    c.set(5, 9, yel[4])
    c.set(5, 10, yel[3])
    c.set(5, 11, yel[1])
    c.set(6, 9, yel[4]); c.set(6, 10, cha[3])

    # 3) Curved Glossy Black-Urushi Saya Scabbard (x=7..15)
    katana_saya = [
        (7, 9, kuro[5], kuro[2]),
        (8, 9, kuro[6], kuro[2]),
        (9, 9, kuro[5], kuro[1]),
        (10, 9, kuro[4], kuro[1]),
        (11, 8, kuro[5], kuro[2]),
        (12, 8, kuro[4], kuro[1]),
        (13, 8, kuro[4], kuro[1]),
        (14, 7, kuro[5], kuro[2]),
        (15, 7, yel[4], yel[2]),  # golden kojiri end-chape
    ]
    for sx, sy, col_top, col_bot in katana_saya:
        c.set(sx, sy, col_top)
        c.set(sx, sy + 1, col_bot)
        # Soft dark contour underneath curved scabbard where needed
        if sx in (8, 9, 12, 13):
            c.set(sx, sy + 2, kuro[0])

    # Crimson silk sageo cord knotted at kurikata (x=7..8, y=10..13)
    c.set(7, 10, red[4])
    c.set(7, 11, red[4]); c.set(8, 11, red[3])
    c.set(8, 12, red[3]); c.set(8, 13, maple[2])

    # --- Lower Sword: Companion Wakizashi (x=2..14, y=13..18, shorter 13px span!) ---
    # 1) Wrapped Tsuka Hilt (x=2..5)
    c.set(2, 14, yel[4]);  c.set(2, 15, yel[2])
    c.set(3, 14, red[4]);  c.set(3, 15, cream[6])
    c.set(4, 15, white[5]); c.set(4, 16, red[3])
    c.set(5, 15, red[4]);  c.set(5, 16, maple[1])

    # 2) Golden Tsuba Guard (x=6, y=13..17)
    c.set(6, 13, yel[5])
    c.set(6, 14, yel[4])
    c.set(6, 15, yel[4])
    c.set(6, 16, yel[2])
    c.set(6, 17, yel[1])

    # 3) Curved Deep Vermilion-Lacquer (Shu-nuri / Cha-urushi) Companion Saya (x=7..14)
    wakizashi_saya = [
        (7, 15, yel[4], cha[3]),
        (8, 15, red[4], maple[2]),
        (9, 15, cha[5], maple[2]),
        (10, 15, cha[4], maple[1]),
        (11, 14, cha[5], maple[2]),
        (12, 14, cha[4], maple[1]),
        (13, 14, cha[3], dw[1]),
        (14, 13, yel[4], yel[2]),  # golden kojiri chape
    ]
    for sx, sy, col_top, col_bot in wakizashi_saya:
        c.set(sx, sy, col_top)
        c.set(sx, sy + 1, col_bot)

    # Neat sageo knot on wakizashi (x=8, y=16..17)
    c.set(8, 16, red[4])
    c.set(8, 17, maple[2])

    return c.save("se-ogv2-in-sword-rack.png")


# =============================================================================
# 3. se-ogv2-in-weapon-rack.png (32x32, 2x2)
#    Edo dojo pegged timber weapon rack with angled bokken, bamboo shinai & yari
# =============================================================================
def gen_in_weapon_rack() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    straw, cream, white, kinari = R["straw"], R["cream"], R["white"], R["kinari"]
    kuro, steel, ibushi = R["kuro"], R["steel"], R["ibushi"]
    red, yel = R["red"], R["yellow"]

    # --- Grounded Floor Shadow (y=28..31, x=3..31 and right edge x=30) ---
    for y in range(28, 31):
        for x in range(3, 31):
            if y == 30 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(22, 29):
        c.shadow(30, y, inner=(y >= 25))

    # --- Sturdy 3/4 Shoe-Footed Timber Base Trough (x=2..29, y=22..29) ---
    # Back rail of trough (y=22)
    c.hline(2, 29, 22, wood[2])
    c.hline(3, 27, 22, cedar[4])
    # Recessed dark groove holding weapon butts (y=23..24)
    c.rect(3, 23, 28, 24, dw[1])
    c.hline(4, 27, 24, dw[2])
    # Side trough cheeks (x=2..3 and x=28..29)
    for y in range(22, 29):
        c.set(2, y, wood[1] if y < 25 else wood[0])
        c.set(3, y, cedar[5] if y < 26 else wood[3])
        c.set(28, y, wood[2] if y < 26 else wood[1])
        c.set(29, y, wood[0])

    # Sunlit front-top cedar lip of base trough (y=25)
    c.hline(2, 29, 25, cedar[5])
    c.hline(3, 18, 25, cedar[6])
    c.set(2, 25, cedar[4]); c.set(29, 25, wood[1])

    # Front vertical pegged timber apron (y=26..28) & sled feet (y=29)
    for x in range(3, 29):
        c.set(x, 26, cedar[4] if x < 19 else cedar[3])
        c.set(x, 27, wood[3] if (x % 4 != 0) else cedar[3])
        c.set(x, 28, wood[1] if x > 16 else wood[2])
    # Pegged mortise-and-tenon joinery accents
    for px in (4, 15, 27):
        c.set(px, 27, dw[1])
        c.set(px + 1, 27, cedar[5])

    # Sled shoe feet at left (x=2..6), center (x=14..17), right (x=25..29) at y=29
    for fx0, fx1 in [(2, 6), (14, 17), (25, 29)]:
        c.hline(fx0, fx1, 29, wood[0])
        c.set(fx0 + 1, 29, wood[2])
    for sx in list(range(7, 14)) + list(range(18, 25)):
        c.shadow(sx, 29, inner=True)

    # --- Side Timber Uprights & Notched 3/4 Upper Crossbar (y=8..24) ---
    # Side uprights (x=3..4 and x=27..28, y=8..24) + center post (x=14, y=11..24)
    for y in range(8, 25):
        c.set(3, y, cedar[5] if y < 22 else cedar[4])
        c.set(4, y, wood[3])
        c.vline(2, 9, 24, wood[0])
        c.set(27, y, cedar[4] if y < 20 else wood[3])
        c.set(28, y, wood[1])
        c.vline(29, 9, 24, wood[0])
    c.set(3, 7, cedar[6]); c.set(4, 7, wood[3])
    c.set(27, 7, cedar[4]); c.set(28, 7, wood[1])
    c.vline(14, 11, 24, wood[2])

    # Upper Notched Crossbar (y=9..11, x=2..29)
    c.hline(2, 29, 9, cedar[5])
    c.hline(3, 18, 9, cedar[6])
    c.set(2, 9, wood[2]); c.set(29, 9, wood[1])
    c.hline(2, 29, 10, cedar[3])
    c.hline(2, 29, 11, dw[1])
    # Pegged tenon ends on crossbar
    c.set(3, 10, dw[1]); c.set(27, 10, dw[1])

    # --- Helper to place angled weapons leaning 1px from top (x_top) to base trough (x_top+1) ---
    # 1) Bokken #1 (Red-Oak Daito, x=5..6 -> 6..7, y=5..24)
    for y in range(5, 25):
        xt = 5 if y < 14 else 6
        if y == 5:
            c.set(xt + 1, y, cha[6])  # curved kissaki sword tip
        elif y == 17:
            # Leather tsuba handguard ring
            c.set(xt - 1, y, dw[2]); c.set(xt, y, cha[3]); c.set(xt + 1, y, dw[1])
        elif y > 17:
            # Wrapped hilt (tsuka)
            c.set(xt, y, cream[5] if (y % 2 == 0) else wood[3])
            c.set(xt + 1, y, wood[1])
        else:
            c.set(xt, y, cha[6] if y < 11 else cha[5])
            c.set(xt + 1, y, cha[3] if y < 15 else wood[2])
    c.set(6, 24, dw[0])

    # 2) Bokken #2 (White-Oak Daito, x=8..9 -> 9..10, y=5..24)
    for y in range(5, 25):
        xt = 8 if y < 14 else 9
        if y == 5:
            c.set(xt + 1, y, cedar[6])
        elif y == 17:
            c.set(xt - 1, y, dw[2]); c.set(xt, y, cha[4]); c.set(xt + 1, y, dw[1])
        elif y > 17:
            c.set(xt, y, kuro[3] if (y % 2 == 0) else kuro[2])
            c.set(xt + 1, y, kuro[1])
        else:
            c.set(xt, y, cedar[6] if y < 12 else cedar[5])
            c.set(xt + 1, y, cedar[3] if y < 15 else wood[3])
    c.set(9, 24, dw[0])

    # 3) Bokken #3 (Shorter Kodachi / Shoto Training Sword, x=11..12 -> 12..13, y=8..24)
    for y in range(8, 25):
        xt = 11 if y < 15 else 12
        if y == 8:
            c.set(xt + 1, y, cha[6])
        elif y == 18:
            c.set(xt, y, cha[4]); c.set(xt + 1, y, dw[1])
        elif y > 18:
            c.set(xt, y, cha[4] if (y % 2 == 0) else dw[3])
            c.set(xt + 1, y, dw[1])
        else:
            c.set(xt, y, cha[5])
            c.set(xt + 1, y, cha[3])

    # 4 & 5) Matched Pair of Split-Bamboo Shinai (x=15..16->16..17 and x=18..19->19..20, y=4..24)
    for base_x in (15, 18):
        for y in range(4, 25):
            xt = base_x if y < 14 else base_x + 1
            if y in (4, 5):
                # Crisp white deer-leather tip cap (sakigawa)
                c.set(xt, y, white[6] if y == 4 else cream[5])
                c.set(xt + 1, y, kinari[3])
            elif y == 9:
                # White leather mid-strap (nakayui)
                c.set(xt, y, white[6])
                c.set(xt + 1, y, cream[3])
            elif y == 16:
                # Round rawhide shinai tsuba guard
                c.set(xt - 1, y, cha[4]); c.set(xt, y, cream[5]); c.set(xt + 1, y, cha[2])
            elif y > 16:
                # Long white suede tsukagawa kendo grip
                c.set(xt, y, white[6] if (y % 2 == 0) else cream[5])
                c.set(xt + 1, y, kinari[2] if y < 23 else kinari[1])
            else:
                # Golden split-bamboo staves
                c.set(xt, y, straw[5] if y < 12 else straw[4])
                c.set(xt + 1, y, straw[2])

    # 6) Seasoned Oak Bo / Practice Polearm Staff (x=21..22 -> 22..23, y=3..24)
    for y in range(3, 25):
        xt = 21 if y < 14 else 22
        if y in (13, 14):
            # Padded white cotton center grip wrap
            c.set(xt, y, cream[6])
            c.set(xt + 1, y, cream[3])
        else:
            c.set(xt, y, wood[5] if y < 12 else wood[4])
            c.set(xt + 1, y, dw[3] if y < 16 else dw[2])

    # 7) Tall Samurai Sojutsu Yari Spear Rising Proudly at Right (x=24..25 -> 25..26, y=1..24)
    # Gleaming 3-sided steel su-yari spearhead (y=1..5)
    c.set(24, 1, white[6])
    c.set(24, 2, steel[6]); c.set(25, 2, steel[3])
    c.set(24, 3, steel[5]); c.set(25, 3, ibushi[2])
    c.set(24, 4, steel[4]); c.set(25, 4, kuro[2])
    # Brass ferrule collar & crimson horsehair tassel (chi-dome, y=5..7)
    c.set(24, 5, yel[5]);   c.set(25, 5, yel[3])
    c.set(23, 6, red[4]);   c.set(24, 6, red[5]); c.set(25, 6, red[3]); c.set(26, 6, red[2])
    c.set(23, 7, red[2]);   c.set(24, 7, kuro[3]); c.set(25, 7, red[2])
    # Long black-lacquered oak yari shaft (y=8..24)
    for y in range(8, 25):
        xt = 24 if y < 15 else 25
        if y in (11, 12):
            # Mother-of-pearl / brass raden ring band below crossbar
            c.set(xt, y, yel[4] if y == 11 else kuro[4])
            c.set(xt + 1, y, kuro[1])
        else:
            c.set(xt, y, kuro[3])
            c.set(xt + 1, y, kuro[1])

    # Crisp wooden retaining peg caps along front of upper crossbar (y=10) between weapons
    for peg_x in (7, 10, 13, 17, 20, 23):
        c.set(peg_x, 10, cedar[6])
        c.set(peg_x, 11, wood[2])

    return c.save("se-ogv2-in-weapon-rack.png")


# =============================================================================
# 4. se-ogv2-in-taiko.png (16x32, 1x2)
#    Ceremonial taiko drum tilted on crossed dark cedar stand + wooden bachi
# =============================================================================
def gen_in_taiko() -> Path:
    c = Canvas(16, 32)
    cream, kinari, white = R["cream"], R["kinari"], R["white"]
    red, maple, cha = R["red"], R["maple"], R["cha"]
    dw, wood, cedar = R["darkwood"], R["wood"], R["cedar"]
    yel, kuro = R["yellow"], R["kuro"]

    # --- Grounded Contact Shadow (y=28..30, x=2..15 and right edge) ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(24, 29):
        c.shadow(14, y, inner=(y >= 26))

    # --- Crossed Dark Cedar Stand (Yagura-dai, x=2..13, y=21..29) ---
    # Back support shadow under drum belly
    c.rect(4, 22, 11, 25, dw[0])
    # Left & right heavy angled dark-cedar legs
    for dy in range(22, 30):
        # Left leg (x=2..4)
        if dy <= 28:
            c.set(2, dy, dw[2] if dy < 27 else dw[1])
            c.set(3, dy, dw[4] if dy < 26 else dw[3])
            c.set(4, dy, dw[2])
        # Right leg (x=11..13)
        if dy <= 28:
            c.set(11, dy, dw[2])
            c.set(12, dy, dw[3] if dy < 26 else dw[2])
            c.set(13, dy, dw[0])
    # Foot pads at y=29
    c.hline(2, 4, 29, dw[1]); c.set(2, 29, cha[3])
    c.hline(11, 13, 29, dw[0]); c.set(11, 29, dw[2])

    # Crossed X-brace stretcher rails across front of stand (y=23..27, x=4..11)
    x_brace = [
        (4, 23, wood[3]), (5, 24, wood[4]), (6, 25, cedar[3]), (9, 26, dw[3]), (10, 27, dw[2]),
        (11, 23, dw[2]),  (10, 24, wood[2]), (9, 25, wood[3]), (6, 26, wood[3]), (5, 27, dw[2]),
        (7, 25, yel[4]),  (8, 25, yel[3]),  # central brass joinery pin!
    ]
    for bx, by, bcol in x_brace:
        c.set(bx, by, bcol)
    c.hline(4, 11, 27, dw[2])

    # --- Pair of Pale Hinoki Wooden Bachi Drumsticks Resting on/beside Stand (y=26..28) ---
    # Bachi #1 (upper angled stick x=4..10, y=26..27)
    c.set(4, 26, red[4])  # crimson grip cord tassel
    c.set(5, 26, cream[6]); c.set(6, 26, cream[6]); c.set(7, 26, cedar[6])
    c.set(8, 27, cream[5]); c.set(9, 27, cedar[6]); c.set(10, 27, cedar[5])
    # Bachi #2 (lower companion stick x=5..11, y=27..28)
    c.set(5, 27, red[3])
    c.set(6, 27, cedar[5]); c.set(7, 28, cream[6]); c.set(8, 28, cream[5])
    c.set(9, 28, cedar[6]); c.set(10, 28, cedar[5]); c.set(11, 28, cedar[4])

    # --- Bulging Curved Dark-Stained Crimson/Mahogany Barrel Body (x=1..14, y=10..22) ---
    # Swells from 12px at rims (x=2..13) to 14px at mid-belly (x=1..14, y=13..18)!
    for y in range(10, 23):
        wide = (13 <= y <= 18)
        x0 = 1 if wide else 2
        x1 = 14 if wide else 13
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, maple[1] if x == 2 else dw[1])
                continue
            if x == x1:
                c.set(x, y, dw[0])
                continue
            # Cylindrical keyaki-urushi barrel shading + subtle wood grain
            grain = ((x + y * 2) % 5 == 0)
            if x in (2, 3):
                col = maple[3] if not grain else cha[3]
            elif x in (4, 5):
                # Glossy cylindrical highlight band on left-front curve
                col = red[4] if (x == 4 and not grain) else cha[5]
            elif x in (6, 7):
                col = red[3] if not grain else maple[4]
            elif x in (8, 9):
                col = maple[3] if not grain else cha[3]
            elif x in (10, 11):
                col = maple[2] if x == 10 else maple[1]
            else:
                col = dw[2] if x == 12 else dw[1]
            c.set(x, y, col)

    # Forged black-iron carrying ring (kan) & brass escutcheon on right flank (x=10..12, y=14..17)
    c.set(10, 14, yel[3]); c.set(11, 14, kuro[2])
    c.set(10, 15, kuro[4]); c.set(12, 15, kuro[1])
    c.set(10, 16, kuro[3]); c.set(11, 16, kuro[2]); c.set(12, 16, kuro[0])

    # Lower rawhide cuff & curved golden byo rivet row (y=20..22)
    c.hline(3, 12, 21, cream[3])
    c.hline(8, 12, 21, cream[2])
    c.hline(4, 11, 22, cream[1])
    for rx, ry, rcol in [(3, 19, yel[4]), (5, 20, yel[5]), (7, 20, yel[4]), (9, 20, yel[4]), (11, 19, yel[3]), (12, 19, yel[2])]:
        c.set(rx, ry, rcol)

    # --- 3/4 Tilted Elliptical Taut Cream Hide Drumhead (x=2..13, y=3..11) ---
    head_spans = {
        3: (5, 10),
        4: (3, 12),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (5, 10),
    }
    for y, (hx0, hx1) in head_spans.items():
        for x in range(hx0, hx1 + 1):
            is_top_outline = (y == 3) or (y == 4 and x in (3, 4, 11, 12)) or (y == 5 and x in (2, 13))
            is_side_outline = (x == hx0 or x == hx1) and y in (6, 7, 8)
            is_front_lip = (y == 11) or (y == 10 and x in (3, 4, 11, 12)) or (y == 9 and x in (2, 13))
            if is_top_outline:
                c.set(x, y, cream[1] if x < 9 else cream[0])
            elif is_side_outline:
                c.set(x, y, cream[2] if x == hx0 else cream[1])
            elif is_front_lip:
                # Thick rolled rawhide rim facing viewer
                c.set(x, y, cream[4] if x < 8 else cream[3])
            else:
                # Taut stretched cowhide face with luminous top-left highlight & subtle strike tone
                dx = x - 7.5
                dy = y - 7.0
                d2 = dx * dx + dy * dy * 1.6
                if x + y <= 10:
                    col = white[6] if (x in (5, 6) and y == 5) else cream[6]
                elif d2 <= 3.2:
                    col = cream[5] if ((x + y) % 2 == 0) else kinari[4]
                elif x >= 10 or y >= 9:
                    col = cream[4]
                else:
                    col = cream[5]
                c.set(x, y, col)

    # Upper curved row of gleaming golden byo tack rivets around drumhead collar (y=10..12)
    upper_rivets = [
        (2, 10, yel[4]), (4, 11, yel[5]), (6, 12, yel[5]),
        (8, 12, yel[4]), (10, 11, yel[4]), (12, 10, yel[3]), (13, 9, yel[2]),
    ]
    for rx, ry, rcol in upper_rivets:
        c.set(rx, ry, rcol)

    return c.save("se-ogv2-in-taiko.png")


# =============================================================================
# 5. se-ogv2-in-tokonoma.png (32x48, 2x3)
#    Traditional Edo tokonoma alcove: cedar tokobashira, dark-lacquer dais,
#    sumi-e mountain scroll on textured plaster wall & ikebana pine/plum vase
# =============================================================================
def gen_in_tokonoma() -> Path:
    c = Canvas(32, 48)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari, straw, stone = R["cream"], R["kinari"], R["straw"], R["stone"]
    kuro, ibushi, kawara = R["kuro"], R["ibushi"], R["kawara"]
    midori, teal, fol = R["midori"], R["teal"], R["foliage"]
    yel, red, pink, white = R["yellow"], R["red"], R["pink"], R["white"]

    # --- Grounded Contact Shadow (y=43..46, x=2..31 and right edge x=30..31) ---
    for y in range(44, 46):
        for x in range(2, 31):
            if y == 45 and (x < 4 or x > 30):
                continue
            c.shadow(x, y, inner=(y == 44 and x <= 29))
    for y in range(5, 45):
        c.shadow(30, y, inner=(y >= 10))
        if y >= 14:
            c.shadow(31, y, inner=False)

    # --- Textured Edo Sand-Plaster Back Wall & 3/4 Recessed Left Cheek (x=4..25, y=7..28) ---
    for y in range(7, 29):
        for x in range(4, 26):
            if x in (4, 5):
                # 3/4 recessed left interior wall cheek casting subtle depth
                c.set(x, y, cream[1] if (x == 4 or y < 9) else cream[2])
                continue
            if y == 7:
                # Deep shadow cast under otoshigake transom beam
                c.set(x, y, stone[2] if x < 18 else stone[1])
                continue
            if y == 8:
                c.set(x, y, cream[2] if x < 20 else cream[1])
                continue
            # Organic juraku sand-plaster troweling (soft 2-3px patches, zero harsh noise)
            patch = ((x // 2) * 3 + (y // 2) * 5) % 7
            if x > 22 or y > 25:
                col = cream[2] if patch in (0, 3) else cream[3]
            elif x + y < 22:
                col = cream[4] if patch != 1 else kinari[3]
            else:
                col = cream[3] if patch not in (2, 5) else straw[4]
            c.set(x, y, col)

    # --- Hanging Ink-Wash Mountain Kakejiku Scroll on Back Wall (x=7..19, y=7..26) ---
    # Brass wall hook & silk hanging triangle cord (y=7..8)
    c.set(13, 7, yel[4])
    c.set(11, 8, wood[2]); c.set(12, 8, straw[3]); c.set(14, 8, straw[3]); c.set(15, 8, wood[2])
    # Wall drop shadow behind scroll right & bottom edges
    c.vline(19, 10, 26, cream[1])
    c.hline(9, 19, 26, cream[1])

    # Top wooden rod (hassoku, y=9, x=7..18)
    c.hline(8, 17, 9, wood[4])
    c.set(7, 9, yel[4]); c.set(18, 9, yel[3])

    # Sage-celadon silk brocade border (x=8..17, y=10..24)
    for sy in range(10, 25):
        for sx in range(8, 18):
            if sx == 8:
                c.set(sx, sy, midori[5] if sy < 20 else midori[4])
            elif sx == 17:
                c.set(sx, sy, midori[2])
            elif sy in (11, 23) and 9 <= sx <= 16:
                # Gold brocade ichimonji strips
                c.set(sx, sy, yel[4] if sx % 2 == 0 else straw[4])
            else:
                c.set(sx, sy, midori[4] if ((sx + sy) % 3 != 0) else midori[3])

    # Inner Washi Sumi-e Mountain & Mist Painting (x=10..15, y=12..22 — ZERO text!)
    for sy in range(12, 23):
        for sx in range(10, 16):
            c.set(sx, sy, white[6] if (sx + sy < 25) else cream[6])
    # Distant misty ink peak (right-back x=13..15, y=13..16)
    distant_mt = [
        (14, 13, ibushi[5]),
        (13, 14, ibushi[5]), (14, 14, ibushi[4]), (15, 14, ibushi[5]),
        (13, 15, ibushi[6]), (14, 15, ibushi[5]), (15, 15, ibushi[4]),
        (14, 16, ibushi[6]), (15, 16, ibushi[5]),
    ]
    for mx, my, mcol in distant_mt:
        c.set(mx, my, mcol)
    # Bold foreground sumi-e crag (left-center x=10..14, y=14..19)
    fore_mt = [
        (12, 14, kuro[2]),
        (11, 15, kuro[2]), (12, 15, ibushi[3]), (13, 15, ibushi[4]),
        (10, 16, kuro[3]), (11, 16, kuro[1]),   (12, 16, ibushi[2]), (13, 16, ibushi[4]),
        (10, 17, ibushi[2]), (11, 17, kuro[1]), (12, 17, kuro[2]),   (13, 17, ibushi[3]), (14, 17, ibushi[5]),
        (10, 18, ibushi[3]), (11, 18, ibushi[2]), (12, 18, ibushi[4]), (13, 18, ibushi[5]),
        # Gnarled dark sumi pine accent on cliff ledge
        (10, 15, fol[1]), (11, 14, fol[2]),
    ]
    for mx, my, mcol in fore_mt:
        c.set(mx, my, mcol)
    # Calm slate river strokes & tiny vermilion rakkan artist seal at bottom
    c.hline(10, 13, 20, kawara[5])
    c.hline(11, 14, 21, kawara[4])
    c.set(14, 21, red[3])  # 1px red hanko seal

    # Bottom heavy cylindrical wooden roller (jiku, y=25, x=7..18)
    c.hline(8, 17, 25, cha[3])
    c.set(8, 25, cha[5]); c.set(9, 25, cha[4])
    c.set(7, 25, cream[5]); c.set(18, 25, cream[3])  # ivory roller ends

    # --- Raised Dark-Lacquer Floor Dais (Toko-ita & Tokogamachi, x=1..29, y=28..43) ---
    # 3/4 Horizontal Polished Dark-Urushi Floor Deck (y=28..36, x=3..26)
    c.hline(4, 25, 28, dw[1])
    for y in range(29, 37):
        # Diagonal recessed left cheek line from (4,28) to (2,36)
        for x in range(3, 27):
            if y in (31, 34):
                # Subtle horizontal urushi floorboard seam
                c.set(x, y, dw[1] if x > 14 else dw[2])
                continue
            # Mirror-polished dark lacquer sheen from top-left
            diag = x + (y - 29) * 2
            if 7 <= diag <= 16:
                col = cha[4] if diag in (10, 11, 12) else dw[4]
            elif diag < 7:
                col = dw[3]
            elif x > 21:
                col = kuro[1] if y > 33 else dw[2]
            else:
                col = dw[3] if ((x + y) % 3 != 0) else cha[2]
            c.set(x, y, col)

    # Left Timber Wall Stile (x=1..3, y=2..37) & Upper 3/4 Lintel Frame (x=1..29, y=2..6)
    c.hline(2, 28, 2, wood[1])
    for y in (3, 4):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, wood[2])
            elif x == 29:
                c.set(x, y, wood[0])
            else:
                c.set(x, y, cedar[6] if (y == 3 and x < 16) else (cedar[5] if x < 22 else cedar[4]))
    # Front otoshigake transom beam (y=5..6)
    c.hline(1, 29, 5, cha[5])
    c.hline(18, 28, 5, cha[4])
    c.hline(1, 29, 6, wood[2])
    c.set(1, 5, cedar[5]); c.set(29, 5, wood[0]); c.set(29, 6, wood[0])

    # Left structural column (x=1..3, y=5..37)
    for y in range(5, 38):
        c.set(1, y, wood[0])
        c.set(2, y, cedar[5] if y < 28 else cedar[4])
        c.set(3, y, wood[3] if y < 30 else wood[2])

    # Right Polished Natural Cedar Tokobashira Pillar (x=26..29, y=2..38)
    # 3/4 top end-grain cap
    c.set(26, 2, cedar[5]); c.set(27, 2, cedar[6]); c.set(28, 2, cedar[4]); c.set(29, 2, wood[1])
    for y in range(3, 39):
        knot = (y in (11, 22, 31))
        c.set(26, y, cedar[6] if not knot else cedar[5])
        c.set(27, y, cedar[5] if (y % 4 != 0) else cha[5])
        c.set(28, y, cedar[3] if not knot else wood[3])
        c.set(29, y, wood[0])
    # Cast shadow of tokobashira onto dais floor left of pillar
    for y in range(29, 37):
        c.set(25, y, dw[0])

    # Front Gleaming Lacquered Tokogamachi Beam (y=37..38, x=1..29)
    c.hline(1, 29, 37, cha[5])
    c.hline(16, 28, 37, cha[4])
    c.hline(1, 29, 38, dw[3])
    c.set(1, 38, dw[1]); c.set(29, 38, dw[0])
    # Gold corner & center kanagu fittings on tokogamachi
    for gx in (1, 14, 27):
        c.set(gx, 37, yel[5]); c.set(gx + 1, 37, yel[3])
        c.set(gx, 38, yel[3]); c.set(gx + 1, 38, yel[1])

    # Stepped Front Vertical Riser & Plinth (y=39..43, x=1..29)
    c.hline(1, 29, 39, dw[0])
    for y in range(40, 43):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, dw[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif x in (14, 15):
                c.set(x, y, cha[2] if x == 14 else dw[1])
            elif y == 40:
                c.set(x, y, cha[3] if x < 18 else cha[2])
            else:
                c.set(x, y, dw[3] if ((x + y) % 2 == 0 and y == 41) else dw[2])
    # Stepped base dodai plinth at y=43
    c.hline(1, 29, 43, dw[1])
    c.hline(16, 29, 43, dw[0])
    for gx in (1, 14, 27):
        c.set(gx, 42, yel[3]); c.set(gx + 1, 42, yel[2])
        c.set(gx, 43, yel[2])

    # --- Dais Prop 1 (Left, x=5..10, y=30..35): Carved Stand & Celadon Koro Censer ---
    c.hline(6, 10, 35, dw[0])  # stand shadow on dais
    c.hline(5, 9, 34, cha[4])
    c.set(5, 35, dw[2]); c.set(9, 35, dw[1])
    # Tripod celadon/bronze koro incense burner (x=6..8, y=31..33)
    c.set(7, 31, yel[5])  # golden lid finial
    c.set(6, 32, midori[6]); c.set(7, 32, midori[4]); c.set(8, 32, midori[2])
    c.set(6, 33, midori[3]); c.set(7, 33, midori[2]); c.set(8, 33, midori[1])
    # Delicate curling incense wisp
    c.set(7, 29, white[5]); c.set(8, 28, cream[5])

    # --- Dais Prop 2 (Right, x=16..25, y=18..35): Ikebana Vase + Pine & Plum Blossom Branch ---
    # Lacquered kaita placement board (x=18..24, y=34..35)
    c.hline(19, 25, 35, dw[0])
    c.hline(18, 24, 34, kuro[4])
    c.set(23, 34, kuro[2]); c.set(24, 34, kuro[1])
    c.hline(18, 24, 35, kuro[1])
    c.set(18, 34, yel[4])

    # Bulbous Glazed Celadon/Teal Ceramic Ikebana Vase (x=19..23, y=27..33)
    # 3/4 flared mouth rim (y=27..28)
    c.set(20, 27, teal[5]); c.set(21, 27, midori[1]); c.set(22, 27, teal[3])
    c.set(20, 28, teal[4]); c.set(21, 28, teal[3]);   c.set(22, 28, teal[2])
    # Plump rounded ceramic belly (y=29..32) + foot ring (y=33)
    vase_rows = [
        (29, [teal[4], white[6], teal[4], teal[2], midori[1]]),
        (30, [teal[3], teal[5],  teal[3], teal[2], teal[0]]),
        (31, [teal[2], teal[4],  teal[3], teal[1], teal[0]]),
        (32, [midori[2], teal[3], teal[2], teal[1], midori[0]]),
    ]
    for vy, vcols in vase_rows:
        for idx, vcol in enumerate(vcols):
            c.set(19 + idx, vy, vcol)
    c.hline(20, 22, 33, teal[1])

    # Sculpted Ikebana Pine & Red/White Plum Blossom Branch (x=16..25, y=18..27)
    # Gnarled woody plum bough & twigs
    branch_px = [
        (21, 26, dw[2]), (20, 25, wood[2]), (20, 24, wood[3]),
        (19, 23, wood[2]), (18, 22, wood[3]), (18, 21, wood[2]), (17, 20, wood[3]),
        (21, 24, wood[2]), (22, 23, wood[3]), (23, 22, wood[2]), (24, 21, dw[2]),
    ]
    for bx, by, bcol in branch_px:
        c.set(bx, by, bcol)

    # Lush evergreen pine needle clusters
    pine_px = [
        (19, 25, fol[4]), (22, 25, fol[3]), (23, 25, fol[2]),
        (16, 22, fol[4]), (17, 22, fol[5]), (17, 23, fol[3]),
        (22, 22, fol[5]), (23, 23, fol[3]), (24, 23, fol[2]),
        (16, 19, fol[5]), (17, 19, fol[3]),
    ]
    for px_i, py_i, pcol in pine_px:
        c.set(px_i, py_i, pcol)

    # Jewel-bright pink, crimson & white ume (plum) blossoms!
    blossoms = [
        (17, 18, pink[5]), (18, 18, white[6]), (18, 19, pink[3]),
        (19, 21, red[4]),  (20, 21, pink[5]),  (19, 22, pink[4]),
        (24, 20, pink[5]), (25, 20, pink[3]),  (25, 21, white[6]),
        (21, 22, white[6]),
    ]
    for bx, by, bcol in blossoms:
        c.set(bx, by, bcol)

    return c.save("se-ogv2-in-tokonoma.png")


# =============================================================================
# 6. se-ogv2-in-scroll.png (16x32, 1x2)
#    Wall-mounted kakejiku scroll: silk brocade, roller & tassels, sumi-e mountain/pine
# =============================================================================
def gen_in_scroll() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, white, straw = R["cream"], R["white"], R["straw"]
    midori, fol, navy = R["midori"], R["foliage"], R["navy"]
    kuro, ibushi, kawara = R["kuro"], R["ibushi"], R["kawara"]
    yel, red = R["yellow"], R["red"]

    # --- Crisp Wall Drop Shadow (right edge x=13..14 & below roller y=28..30) ---
    for y in range(5, 29):
        c.shadow(13, y, inner=(y <= 27))
        if y >= 7:
            c.shadow(14, y, inner=False)
    for x in range(3, 14):
        c.shadow(x, 29, inner=(x <= 12))

    # --- Brass Hanging Nail & Silk Kakeo Cord Triangle (y=1..3) ---
    c.set(7, 1, yel[5]); c.set(8, 1, yel[3])
    c.set(6, 2, straw[4]); c.set(8, 2, straw[3])
    c.set(5, 3, straw[4]); c.set(9, 3, wood[3])

    # --- Upper Cylindrical Wooden Rod (Hassoku, x=2..12, y=4..5) ---
    c.set(2, 4, yel[5]);  c.set(2, 5, yel[2])     # left brass/ivory end cap
    c.set(12, 4, yel[4]); c.set(12, 5, yel[1])    # right brass/ivory end cap
    for x in range(3, 12):
        c.set(x, 4, cedar[5] if x < 8 else cedar[4])
        c.set(x, 5, wood[2] if x < 9 else dw[1])

    # --- Silk Brocade Mounting (Hyogu, x=2..12, y=6..25) ---
    for y in range(6, 26):
        for x in range(2, 13):
            if x == 2:
                # Material-tinted sunlit left silk edge
                c.set(x, y, midori[2] if y < 22 else midori[1])
            elif x == 12:
                # Material-tinted shaded right silk edge
                c.set(x, y, midori[0])
            elif y in (8, 23) and 4 <= x <= 10:
                # Golden brocade ichimonji strips above & below honshi painting
                c.set(x, y, yel[4] if (x % 2 == 0) else straw[5])
            else:
                # Woven sage-celadon silk brocade with subtle shimmer
                if x + y < 14:
                    col = midori[6] if ((x + y) % 3 == 0) else midori[5]
                elif x >= 10 or y >= 23:
                    col = midori[3] if ((x + y) % 2 == 0) else midori[4]
                else:
                    col = midori[5] if ((x + y) % 2 == 0) else midori[4]
                c.set(x, y, col)

    # Decorative silk futai wind-strips hanging from top rod (x=5 & x=9, y=5..7)
    for fx in (5, 9):
        c.set(fx, 5, navy[3])
        c.set(fx, 6, navy[2])
        c.set(fx, 7, yel[4])

    # --- Inner Washi Sumi-e Mountain, Pine & River Painting (x=4..10, y=9..22 — ZERO text!) ---
    for y in range(9, 23):
        for x in range(4, 11):
            if x + y < 17:
                c.set(x, y, white[6])
            elif x + y > 27:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[6])

    # 1) Distant pale misty peak on right (x=7..10, y=10..14)
    distant_peak = [
        (8, 10, ibushi[5]),
        (7, 11, ibushi[6]), (8, 11, ibushi[4]), (9, 11, ibushi[5]),
        (7, 12, ibushi[5]), (8, 12, ibushi[5]), (9, 12, ibushi[4]), (10, 12, ibushi[5]),
        (8, 13, ibushi[6]), (9, 13, ibushi[5]), (10, 13, ibushi[6]),
    ]
    for px_i, py_i, pcol in distant_peak:
        c.set(px_i, py_i, pcol)

    # 2) Dramatic charcoal sumi-e foreground mountain crag (x=4..8, y=12..18)
    fore_peak = [
        (6, 12, kuro[2]),
        (5, 13, kuro[2]),   (6, 13, ibushi[3]), (7, 13, ibushi[4]),
        (5, 14, kuro[1]),   (6, 14, kuro[2]),   (7, 14, ibushi[3]), (8, 14, ibushi[5]),
        (4, 15, kuro[2]),   (5, 15, kuro[1]),   (6, 15, ibushi[2]), (7, 15, ibushi[4]), (8, 15, ibushi[5]),
        (4, 16, ibushi[2]), (5, 16, ibushi[2]), (6, 16, ibushi[3]), (7, 16, ibushi[5]),
        (4, 17, ibushi[3]), (5, 17, ibushi[4]), (6, 17, ibushi[5]),
    ]
    for px_i, py_i, pcol in fore_peak:
        c.set(px_i, py_i, pcol)

    # 3) Gnarled cliffside pine bough (matsu, x=4..7, y=15..18) jutting over mist
    pine_strokes = [
        (4, 15, fol[1]), (5, 15, fol[2]),
        (6, 16, fol[1]), (7, 16, midori[2]),
        (4, 17, kuro[1]), (5, 18, kuro[2]),
    ]
    for px_i, py_i, pcol in pine_strokes:
        c.set(px_i, py_i, pcol)

    # 4) Calm ink-wash river ripples at base (y=20..21) + 1px vermilion artist seal
    c.hline(4, 8, 20, kawara[5])
    c.set(5, 20, kawara[4])
    c.hline(5, 9, 21, kawara[4])
    c.set(8, 21, ibushi[5])
    c.set(9, 21, red[3])  # crisp 1px vermilion rakkan seal

    # --- Heavy Cylindrical Bottom Wooden Roller (Jiku, x=1..13, y=26..28) ---
    # Protruding turned ivory/brass roller knobs (jikugashira) at x=1 and x=13
    c.set(1, 26, cream[6]);  c.set(1, 27, yel[4]);   c.set(1, 28, wood[1])
    c.set(13, 26, cream[4]); c.set(13, 27, yel[2]);  c.set(13, 28, dw[0])
    # Cylindrical lacquered roller shaft (x=2..12)
    for x in range(2, 13):
        c.set(x, 26, cha[5] if x < 8 else cha[4])
        c.set(x, 27, wood[3] if x < 9 else wood[2])
        c.set(x, 28, dw[1] if x < 9 else dw[0])

    # --- Weighted Silk Fuchin Scroll Tassels Dangling from Roller Ends (x=2 & x=12, y=28..30) ---
    c.set(2, 28, yel[4]);  c.set(2, 29, red[4]);  c.set(2, 30, red[2])
    c.set(12, 28, yel[3]); c.set(12, 29, red[3]); c.set(12, 30, R["maple"][1])
    c.shadow(3, 30, inner=False)
    c.shadow(13, 30, inner=False)

    return c.save("se-ogv2-in-scroll.png")


def main() -> None:
    outputs = [
        gen_in_armor(),
        gen_in_sword_rack(),
        gen_in_weapon_rack(),
        gen_in_taiko(),
        gen_in_tokonoma(),
        gen_in_scroll(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
