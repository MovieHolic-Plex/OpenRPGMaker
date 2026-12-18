#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b17_planters_water.

Generates 6 Gold-standard 3/4 top-down RPG urban planters & plaza water fountain:
  1. mc-ogv2-prop-bigpot-a.png  (16x32, 1x2) - Tall shopfront potted ficus/olive shrub in glazed terracotta pot
  2. mc-ogv2-prop-bigpot-b.png  (16x32, 1x2) - Modern chamfered granite square planter with bamboo/palm fronds
  3. mc-ogv2-prop-planter-a.png (16x16, 1x1) - Sidewalk warm cedar flower box with pink/yellow/white blossoms
  4. mc-ogv2-prop-planter-b.png (16x16, 1x1) - Urban terracotta/brick round planter with red/orange marigolds
  5. mc-ogv2-prop-planter-c.png (16x16, 1x1) - Contemporary white/slate concrete planter with emerald boxwood & lavender
  6. mc-ogv2-prop-fountain-a.png (64x64, 4x4) - Iconic urban park plaza 2-tier carved granite water fountain

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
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
# 1. mc-ogv2-prop-bigpot-a.png (16x32, 1x2)
#    Tall ornamental shopfront potted ficus/olive shrub in glazed terracotta pot
# =============================================================================
def gen_bigpot_a() -> Path:
    c = Canvas(16, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    brk, rt = R["brick"], R["rooftile"]
    soil = R["soil"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    straw = R["straw"]

    # --- Ground Contact Shadow (bottom-right elliptical drop shadow, y=27..31) ---
    for y in range(27, 32):
        for x in range(3, 15):
            dx = (x - 8.5) / 5.6
            dy = (y - 29.2) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.shadow(x, y, inner=(d2 <= 0.62))

    # --- Warm Glazed Terracotta Ceramic Pot (y=19..30, x=2..13) ---
    # 1) Pot base saucer & tapered body (y=23..30)
    # Row widths: y=23..24 (3..12), y=25..26 (3..12), y=27..28 (4..11), y=29 (3..12 saucer lip), y=30 (4..11 saucer foot)
    body_spans = {
        23: (3, 12),
        24: (3, 12),
        25: (3, 12),
        26: (3, 12),
        27: (4, 11),
        28: (4, 11),
        29: (3, 12),
        30: (4, 11),
    }
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, brk[2] if y in (24, 25, 29) else brk[1])
            elif x == x1:
                c.set(x, y, brk[0])
            elif y == 30:
                c.set(x, y, brk[1] if x < 8 else brk[0])
            elif y == 29:
                # Glazed terracotta saucer rim catching sunlight on left
                c.set(x, y, brk[5] if x <= 5 else (brk[4] if x <= 8 else (brk[2] if x <= 10 else brk[1])))
            elif y == 28:
                # Recessed shadow crease above saucer
                c.set(x, y, brk[1] if x > 6 else brk[2])
            elif y == 23:
                # Crisp shadow directly under protruding pot collar
                c.set(x, y, brk[1] if x <= 6 else brk[0])
            elif y == 25:
                # Subtle embossed terracotta ring around belly
                if x == 4:
                    c.set(x, y, brk[6])
                elif x in (5, 6):
                    c.set(x, y, rt[5])
                elif x in (7, 8):
                    c.set(x, y, brk[4])
                elif x in (9, 10):
                    c.set(x, y, brk[3])
                else:
                    c.set(x, y, brk[1])
            else:
                # Curved glazed ceramic cylinder shading (left specular glaze -> warm mid -> right shadow)
                if x == 4:
                    c.set(x, y, brk[5])
                elif x == 5:
                    c.set(x, y, brk[6] if y in (24, 26) else rt[5])
                elif x in (6, 7):
                    c.set(x, y, brk[4])
                elif x in (8, 9):
                    c.set(x, y, brk[3])
                else:
                    c.set(x, y, brk[2] if x == 10 else brk[1])

    # 2) 3/4 Elliptical Beveled Terracotta Rim & Dark Soil Bed (y=19..22, x=2..13)
    # y=19: back rim arc (x=4..11)
    for x in range(4, 12):
        c.set(x, 19, brk[2] if x in (4, 11) else (brk[5] if x <= 7 else brk[3]))
    # y=20: outer rim + dark rich potting soil interior
    c.set(3, 20, brk[2]); c.set(4, 20, brk[5])
    for x in range(5, 11):
        c.set(x, 20, soil[2] if x in (5, 6) else (soil[1] if x != 9 else soil[3]))
    c.set(11, 20, brk[3]); c.set(12, 20, brk[0])
    # y=21: widest mouth ellipse + soil & pebble flecks
    c.set(2, 21, brk[2]); c.set(3, 21, brk[6])
    for x in range(4, 12):
        c.set(x, 21, soil[1] if x in (4, 10) else (soil[2] if x == 5 else soil[0]))
    c.set(12, 21, brk[3]); c.set(13, 21, brk[0])
    # y=22: thick 3/4 front-top glazed beveled collar lip!
    c.set(2, 22, brk[1])
    c.set(3, 22, brk[5]); c.set(4, 22, brk[6]); c.set(5, 22, brk[6]); c.set(6, 22, rt[5])
    c.set(7, 22, brk[5]); c.set(8, 22, brk[5]); c.set(9, 22, brk[4]); c.set(10, 22, brk[4])
    c.set(11, 22, brk[3]); c.set(12, 22, brk[2]); c.set(13, 22, brk[0])

    # --- Sculpted Braided Woody Ficus/Olive Trunk (y=14..21, x=6..9) ---
    # Trunk base rooted in soil with warm sunlit bark on left, dark bark on right
    c.set(6, 21, wood[3]); c.set(7, 21, cedar[4]); c.set(8, 21, wood[2]); c.set(9, 21, dw[0])
    for y in range(16, 21):
        c.set(6, y, wood[2] if y == 16 else wood[3])
        c.set(7, y, cedar[5] if y in (18, 19) else cedar[4])
        c.set(8, y, wood[3] if y == 19 else wood[2])
        c.set(9, y, wood[0] if y >= 18 else CLEAR)
    # Branch fork reaching up into canopy pockets (y=14..15)
    c.set(5, 15, wood[3]); c.set(6, 15, cedar[4]); c.set(8, 15, wood[2]); c.set(9, 15, wood[1])
    c.set(5, 14, wood[2]); c.set(9, 14, wood[1])

    # --- Multi-Cluster Sculpted Ficus / Olive Canopy (y=1..16, x=1..14) ---
    # Following keyaki 2-4px cluster grammar:
    #   5 distinct overlapping leaf masses with sunlit olive/emerald tops, mid leaf pockets,
    #   deep fol[0..1] crevices, and 3 tiny sunlit olive drupes (M5/S4).
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    M3, M4, M5 = moss[3], moss[4], moss[5]
    G2, G3 = grn[2], grn[3]
    S4 = straw[4]
    _ = CLEAR

    canopy: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  F2, F2, _,  _,  _,  _,  _,  _,  _,  _],
        # y=1 (top crown tuft)
        [_,  _,  _,  _,  F2, F4, F6, F5, F3, F2, _,  _,  _,  _,  _,  _],
        # y=2
        [_,  _,  _,  F2, F5, F6, F6, M5, F4, F3, F1, _,  _,  _,  _,  _],
        # y=3 (crown pocket + emerging side boughs)
        [_,  _,  F2, F4, F5, F4, F3, F4, F5, F4, F3, F2, _,  _,  _,  _],
        # y=4 (upper-left & upper-right distinct clusters)
        [_,  F2, F5, F6, F5, F2, F4, F6, F5, M4, F4, F3, F1, _,  _,  _],
        # y=5
        [_,  F3, F6, M5, F4, F3, F5, F6, S4, F4, F3, F4, F2, F1, _,  _],
        # y=6 (crevice separating upper & lower-mid clusters)
        [F2, F4, F5, F4, F2, F1, F4, F5, F4, F2, F3, F4, F3, F1, _,  _],
        # y=7 (plump mid-front sunlit brow clusters)
        [F2, F5, F6, F5, F4, F3, F5, F6, F5, F3, F4, M4, F3, F2, F0, _],
        # y=8
        [F1, F4, F5, S4, F5, F4, F4, M4, F4, F2, F3, F4, G2, F1, F0, _],
        # y=9 (deep cluster pocket separation)
        [F1, F3, F4, F3, F2, F1, F3, F4, F2, F1, F2, F3, F2, F1, F0, _],
        # y=10 (lower-left & lower-right full leaf clusters)
        [_,  F2, F4, F5, F4, F3, F4, F5, F3, F2, F3, G3, F2, F1, F0, _],
        # y=11
        [_,  F1, F3, G3, F4, F2, F3, F4, M3, F1, F2, F3, F2, F0, _,  _],
        # y=12 (shaded cluster undersides)
        [_,  F1, F2, F3, F2, F1, F2, F3, F2, F1, F1, F2, F1, F0, _,  _],
        # y=13 (scalloped lower skirt revealing woody branches below)
        [_,  _,  F0, F2, F2, F0, F1, F2, F1, F0, F1, F2, F0, _,  _,  _],
        # y=14 (hanging leaf tips framing the forked trunk)
        [_,  _,  _,  F0, F1, _,  _,  F1, F0, _,  F0, F1, _,  _,  _,  _],
    ]
    for y, row in enumerate(canopy):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("mc-ogv2-prop-bigpot-a.png")


# =============================================================================
# 2. mc-ogv2-prop-bigpot-b.png (16x32, 1x2)
#    Modern urban concrete/granite square planter with tall bamboo/palm foliage
# =============================================================================
def gen_bigpot_b() -> Path:
    c = Canvas(16, 32)
    conc, pav, asp = R["concrete"], R["pavement"], R["asphalt"]
    stone, soil = R["stone"], R["soil"]
    fol, grn, mid, teal = R["foliage"], R["green"], R["midori"], R["teal"]
    straw, moss = R["straw"], R["moss"]

    # --- Crisp Rectangular + Right-Side Contact Shadow (y=24..31, x=2..15) ---
    for y in range(28, 32):
        for x in range(3, 15):
            if y == 31 and (x < 4 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 13))
    for y in range(23, 29):
        c.shadow(14, y, inner=(y >= 26))
        if y >= 26:
            c.shadow(15, y, inner=False)

    # --- Sleek Chamfered Architectural Granite Square Planter (y=19..30, x=2..13) ---
    # 1) 3/4 Square Top Rim Plane (y=19..23, x=2..13) - 5px deep top face (~42% of pot height!)
    for y in range(19, 24):
        for x in range(2, 14):
            # Chamfered outer corners on y=19 and y=23
            if y == 19 and x in (2, 13):
                continue
            if y == 19:
                c.set(x, y, conc[2] if x < 10 else conc[1])
            elif y == 23:
                # Crisp sunlit front-top architectural granite lip!
                if x == 2:
                    c.set(x, y, conc[2])
                elif x == 13:
                    c.set(x, y, conc[0])
                elif x <= 6:
                    c.set(x, y, conc[6])
                elif x <= 10:
                    c.set(x, y, conc[5])
                else:
                    c.set(x, y, conc[4])
            elif x == 2:
                c.set(x, y, conc[2])
            elif x == 3:
                c.set(x, y, conc[5] if y < 22 else conc[6])
            elif x == 12:
                c.set(x, y, conc[3])
            elif x == 13:
                c.set(x, y, conc[0])
            else:
                # Recessed soil & modern white/grey decorative river gravel inside (x=4..11, y=20..22)
                if y == 20:
                    c.set(x, y, pav[1] if x % 2 == 0 else soil[1])
                elif (x + y) % 3 == 0:
                    c.set(x, y, stone[4] if x < 8 else stone[2])  # river pebble accent
                else:
                    c.set(x, y, soil[1] if x < 8 else soil[0])

    # 2) Front Vertical Chamfered Granite Wall & Recessed Slate Toe-Kick (y=24..30, x=2..13)
    for y in range(24, 31):
        for x in range(2, 14):
            if y == 30 and x in (2, 13):
                continue
            if y == 30:
                # Recessed dark slate plinth foot
                c.set(x, y, asp[0] if x > 7 else asp[1])
            elif y == 29:
                c.set(x, y, pav[1] if x in (3, 4, 5) else pav[0])
            elif x == 2:
                c.set(x, y, conc[1])
            elif x == 13:
                c.set(x, y, pav[0])
            elif x == 3:
                # Sunlit left vertical chamfer bevel
                c.set(x, y, conc[5] if y <= 25 else conc[4])
            elif x == 12:
                # Shaded right vertical chamfer bevel
                c.set(x, y, pav[1])
            elif y == 24:
                # Crisp under-lip shadow bevel
                c.set(x, y, conc[2] if x < 9 else pav[2])
            elif y == 26:
                # Modern horizontal architectural reveal groove
                c.set(x, y, pav[2] if x < 8 else pav[1])
            else:
                # Smooth bush-hammered granite face with subtle grain
                if x <= 6:
                    c.set(x, y, conc[4] if (x + y) % 4 != 0 else conc[3])
                elif x <= 9:
                    c.set(x, y, conc[3])
                else:
                    c.set(x, y, conc[2])

    # --- 3 Tall Ornamental Bamboo Culms Rising From Gravel Bed (x=5, 8, 10; y=11..22) ---
    # Left cane (x=5, y=13..21), tall center cane (x=8, y=10..22), right cane (x=10, y=13..21)
    for cx, y_top, y_bot, lit in [(5, 13, 21, True), (8, 10, 22, True), (10, 13, 21, False)]:
        for y in range(y_top, y_bot + 1):
            if (y - y_top) % 3 == 1:
                # Crisp bamboo node ring
                c.set(cx, y, moss[2] if lit else fol[1])
            else:
                c.set(cx, y, straw[4] if (lit and y < 19) else (moss[4] if lit else moss[3]))
        # Dark cast shadow at culm root on gravel
        c.set(cx + 1, y_bot, soil[0])

    # --- Layered Airy Bamboo / Urban Palm Fronds (y=1..19, x=0..15) ---
    # Sculpted feathered arching leaf sprays in cool emerald/jade/foliage ramps
    # (distinct silhouette with pointed lance tips & airy negative space!)
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G1, G2, G3, G4, G5 = grn[1], grn[2], grn[3], grn[4], grn[5]
    T1, T2, T3 = teal[1], teal[2], teal[3]
    _ = CLEAR

    fronds: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    def paint_rows(y_start: int, rows: list[list[tuple[int, int, int, int]]]) -> None:
        for dy, r in enumerate(rows):
            for x, col in enumerate(r):
                if col is not CLEAR:
                    fronds[(x, y_start + dy)] = col

    paint_rows(1, [
        # y=1: high arching crown lance tips
        [_,  _,  _,  _,  _,  G2, G4, _,  _,  G3, G4, G2, _,  _,  _,  _],
        # y=2: sunlit upper crown fronds fanning left & right
        [_,  _,  _,  G2, G4, G5, F6, G3, G4, G5, G4, G3, G1, _,  _,  _],
        # y=3
        [_,  _,  G2, G5, F6, G4, G2, F5, G5, F5, G3, T3, G2, G1, _,  _],
        # y=4: airy notched separation between upper & mid-high sprays
        [_,  G2, G4, G3, F2, _,  G3, G4, F4, G2, _,  G2, G3, G1, _,  _],
        # y=5: broad arching second tier of palm/bamboo fronds
        [_,  G3, G5, F6, G4, G3, F5, G5, G4, G3, G4, G4, T3, G2, G1, _],
        # y=6
        [G1, G4, F5, G4, G2, G4, G5, F4, G2, G3, G4, T2, G2, G1, F0, _],
        # y=7: drooping lance tips on outer edges + dense inner heart
        [G1, G2, F2, _,  G3, F5, G4, G3, F3, G4, G3, G1, _,  F1, F0, _],
        # y=8: lush mid-canopy frond tier
        [_,  _,  G2, G4, F6, G5, G3, G4, G5, F4, G3, G3, T3, G1, _,  _],
        # y=9
        [_,  G1, G4, G5, G4, F3, G2, F5, G4, G2, T2, G3, G2, G1, F0, _],
        # y=10
        [G1, G3, F4, G3, G1, _,  G3, G4, F3, G1, G2, T2, G1, F0, _,  _],
        # y=11: lower-mid cascading frond sprays (bamboo culms peek between sprays!)
        [G0 := F0, G2, G1, G3, G4, F5, G3, _,  G3, G4, G3, G2, G1, _,  _,  _],
        # y=12
        [_,  _,  G2, G4, F5, G3, G2, _,  F4, G3, T2, G2, G1, F0, _,  _],
        # y=13: lower arching skirt fronds
        [_,  G1, G3, G4, G2, _,  G2, F3, _,  G2, G3, T2, G1, F0, _,  _],
        # y=14
        [_,  G1, G2, F2, _,  _,  F2, G2, _,  _,  G1, G2, F1, _,  _,  _],
        # y=15: low accent bamboo/fern tuft near pot mouth + draping frond tip
        [_,  _,  F1, _,  G2, F4, G3, _,  G2, G3, _,  F1, F0, _,  _,  _],
        # y=16
        [_,  _,  _,  G2, G4, _,  F3, G3, _,  G2, G1, _,  _,  _,  _,  _],
        # y=17: delicate lower frond tips overhanging granite rim
        [_,  _,  _,  G1, F2, _,  F2, _,  _,  _,  F1, _,  _,  _,  _,  _],
    ])
    for (x, y), col in fronds.items():
        c.set(x, y, col)

    # Drape 2 crisp emerald frond tips slightly over the sunlit left/right rim (y=18..19)
    c.set(3, 18, G2); c.set(4, 18, G3); c.set(4, 19, F2)
    c.set(11, 18, T2); c.set(11, 19, F1)

    return c.save("mc-ogv2-prop-bigpot-b.png")


# =============================================================================
# 3. mc-ogv2-prop-planter-a.png (16x16, 1x1)
#    Sidewalk wooden flower planter box (warm timber + pink/yellow/white blossoms)
# =============================================================================
def gen_planter_a() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    steel, kuro = R["steel"], R["kuro"]
    fol, grn = R["foliage"], R["green"]
    pnk, yel, org, white, cw = R["pink"], R["yellow"], R["orange"], R["white"], R["coolwhite"]
    soil = R["soil"]

    # --- Ground Contact Shadow (y=13..15, x=2..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 15, inner=False)
    for y in range(10, 15):
        c.shadow(14, y, inner=(y >= 12))
        if y >= 12:
            c.shadow(15, y, inner=False)

    # --- Warm Cedar Timber Planter Box (y=8..14, x=1..13) ---
    # Dark soil backing inside rim (y=7..8, x=2..12)
    c.rect(2, 7, 12, 8, soil[0])
    c.hline(3, 10, 8, soil[1])

    # Top-front wooden box rim lip (y=8..9)
    c.set(1, 8, wood[2]); c.set(13, 8, wood[0])
    for x in range(2, 13):
        c.set(x, 9, cedar[6] if x <= 5 else (cedar[5] if x <= 9 else cedar[4]))
    c.set(1, 9, wood[2]); c.set(13, 9, wood[0])

    # Front vertical plank body (y=10..13, x=1..13) + sturdy corner posts & iron rivets
    for y in range(10, 14):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, wood[1])
            elif x == 13:
                c.set(x, y, dw[0])
            elif x == 2:
                # Sunlit left corner post
                c.set(x, y, cedar[5] if y < 13 else wood[3])
            elif x == 12:
                # Shaded right corner post
                c.set(x, y, wood[2] if y < 13 else wood[1])
            elif y == 11:
                # Horizontal plank tongue-and-groove seam!
                c.set(x, y, wood[2] if x < 9 else wood[1])
            elif y == 10:
                c.set(x, y, cedar[4] if x <= 7 else wood[4])
            elif y == 12:
                c.set(x, y, cedar[5] if (x <= 6 and x != 5) else (cedar[4] if x <= 9 else wood[3]))
            else:
                # Bottom edge of box apron y=13
                c.set(x, y, wood[2] if x <= 7 else wood[1])

    # Wrought-iron corner straps/rivets & wooden block feet (y=10, 13, 14)
    c.set(2, 10, steel[3]); c.set(12, 10, kuro[2])
    c.set(2, 13, steel[2]); c.set(12, 13, kuro[1])
    # Raised timber block feet at x=2..3 and x=11..12 (y=14), recessed shadow under center
    c.set(2, 14, wood[3]); c.set(3, 14, wood[1])
    for x in range(4, 11):
        c.set(x, 14, dw[0])
    c.set(11, 14, wood[2]); c.set(12, 14, dw[0])

    # --- Lush Clustered Foliage & Colorful Pink / White / Yellow Street Blossoms (y=1..9) ---
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G3, G4 = grn[3], grn[4]
    P2, P3, P4, P5 = pnk[2], pnk[3], pnk[4], pnk[5]
    Y3, Y4, Y5 = yel[3], yel[4], yel[5]
    O3 = org[3]
    W5, W6, C3 = white[5], white[6], cw[3]
    _ = CLEAR

    # Sculpted flowerbed rows y=1..8 (overhanging wooden rim at x=4..5 and x=9..10 on y=9!)
    flora: list[list[tuple[int, int, int, int]]] = [
        # y=1: airy blossom & leaf crown tips
        [_,  _,  _,  F2, P4, P5, _,  F2, F4, _,  Y4, Y5, _,  _,  _,  _],
        # y=2: Left pink geranium cluster + center sunlit leaf tuft + right yellow flower
        [_,  _,  F2, P4, P5, Y5, P3, F5, F6, F3, Y5, O3, Y4, F1, _,  _],
        # y=3
        [_,  F2, F5, P3, P4, P2, F4, F6, G4, F4, Y4, Y3, F3, F2, _,  _],
        # y=4: Center crisp white street petunias emerging on 3/4 brow!
        [_,  F3, F6, F5, F3, W6, W6, F4, F5, F3, F4, F5, P4, F1, _,  _],
        # y=5
        [F1, F4, G4, P4, P5, W6, Y4, W5, F3, P4, P5, F4, P3, F2, _,  _],
        # y=6: Plump 3/4 floral front brow
        [F1, F3, F4, P3, P2, C3, W5, F4, G3, P3, Y5, P3, F2, F0, _,  _],
        # y=7: Shaded foliage pockets resting in dark soil inside wooden rim
        [_,  F1, F3, F4, F2, F1, F3, F4, F2, F1, F3, F2, F1, _,  _,  _],
        # y=8: Scalloped leaves overlapping rim (leaving warm cedar rim visible between tufts!)
        [_,  _,  _,  F1, F3, F2, _,  _,  F1, F2, F1, _,  _,  _,  _,  _],
    ]
    for dy, row in enumerate(flora):
        y = 1 + dy
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Two delicate overhanging leaf tips + cast shadow notches on the cedar rim (y=9..10)
    c.set(4, 9, F2); c.set(5, 9, F1); c.set(5, 10, wood[2])
    c.set(9, 9, F1); c.set(10, 10, wood[2])

    return c.save("mc-ogv2-prop-planter-a.png")


# =============================================================================
# 4. mc-ogv2-prop-planter-b.png (16x16, 1x1)
#    Urban terracotta/brick round street planter with red/orange marigolds
# =============================================================================
def gen_planter_b() -> Path:
    c = Canvas(16, 16)
    brk, rt = R["brick"], R["rooftile"]
    soil = R["soil"]
    fol, moss = R["foliage"], R["moss"]
    red, org, yel = R["red"], R["orange"], R["yellow"]

    # --- Elliptical Ground Contact Shadow (y=13..15, x=2..15) ---
    for y in range(13, 16):
        for x in range(2, 15):
            dx = (x - 8.2) / 5.8
            dy = (y - 14.0) / 1.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.shadow(x, y, inner=(d2 <= 0.6))

    # --- Curved Round Terracotta / Brick Bowl Planter (y=7..14, x=1..13) ---
    # 1) Curved tapered lower terracotta bowl (y=9..14)
    bowl_spans = {
        9: (1, 13),
        10: (1, 13),
        11: (2, 12),
        12: (2, 12),
        13: (3, 11),
        14: (4, 10),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, brk[2] if y <= 11 else brk[1])
            elif x == x1:
                c.set(x, y, brk[0])
            elif y == 14:
                c.set(x, y, brk[1] if x <= 7 else brk[0])
            elif y == 10:
                # Crisp shadow directly under rolled round terracotta rim
                c.set(x, y, brk[2] if x <= 5 else (brk[1] if x <= 9 else brk[0]))
            else:
                # Curved vertical brick-fluted bowl shading
                flute = (x % 3 == 0) and (y in (11, 12))
                if x <= 4:
                    c.set(x, y, brk[5] if not flute else brk[4])
                elif x <= 6:
                    c.set(x, y, rt[5] if (y == 11 and x == 5) else (brk[4] if not flute else brk[3]))
                elif x <= 8:
                    c.set(x, y, brk[3] if not flute else brk[2])
                elif x <= 10:
                    c.set(x, y, brk[2])
                else:
                    c.set(x, y, brk[1])

    # 2) Thick 3/4 Elliptical Terracotta Rim & Dark Soil Interior (y=7..9, x=1..13)
    # y=7: side rim shoulders
    c.set(2, 7, brk[3]); c.set(12, 7, brk[1])
    # y=8: curved sides + dark soil pocket
    c.set(1, 8, brk[2]); c.set(2, 8, brk[6]); c.set(3, 8, soil[1])
    for x in range(4, 11):
        c.set(x, 8, soil[0])
    c.set(11, 8, brk[3]); c.set(12, 8, brk[2]); c.set(13, 8, brk[0])
    # y=9: bright sunlit front curved terracotta collar!
    c.set(1, 9, brk[1]); c.set(2, 9, brk[5]); c.set(3, 9, brk[6]); c.set(4, 9, brk[6])
    c.set(5, 9, rt[5]);  c.set(6, 9, brk[5]); c.set(7, 9, brk[5]); c.set(8, 9, brk[4])
    c.set(9, 9, brk[4]); c.set(10, 9, brk[3]); c.set(11, 9, brk[3]); c.set(12, 9, brk[2]); c.set(13, 9, brk[0])

    # --- Compact Sculpted Mound of Red & Orange Marigolds + Serrated Leaves (y=1..8) ---
    F0, F1, F2, F3, F4, F5 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]
    M3, M4 = moss[3], moss[4]
    R1, R2, R3, R4 = red[1], red[2], red[3], red[4]
    O2, O3, O4, O5 = org[2], org[3], org[4], org[5]
    Y4, Y5 = yel[4], yel[5]
    _ = CLEAR

    marigolds: list[list[tuple[int, int, int, int]]] = [
        # y=1: sculpted dome crown (bright orange-gold marigold & sunlit foliage)
        [_,  _,  _,  _,  F2, O4, Y5, O4, F2, _,  _,  _,  _,  _,  _,  _],
        # y=2: plump crimson-red & tangerine marigold pom-pom heads
        [_,  _,  _,  F2, F5, O5, O3, O4, F4, R3, R4, _,  _,  _,  _,  _],
        # y=3
        [_,  _,  F2, R3, R4, F4, F5, M4, F3, R4, O4, R2, F1, _,  _,  _],
        # y=4: rich layered marigold clusters (left crimson, center gold, right tangerine)
        [_,  F2, F4, R4, O4, R2, F4, Y5, O5, F3, R2, F4, F3, _,  _,  _],
        # y=5
        [_,  F2, M4, R2, R1, F3, O4, O5, O3, F4, O4, Y4, F2, F1, _,  _],
        # y=6: front 3/4 floral cushion brow
        [_,  F1, F3, F4, O4, O5, F3, O2, F3, R3, O3, O2, F2, F0, _,  _],
        # y=7: serrated dark-green marigold leaves nestling into the round rim
        [_,  _,  F1, F3, O3, O2, F2, F4, F2, R2, F2, F1, _,  _,  _,  _],
        # y=8: crisp foliage tufts tucked inside the curved terracotta mouth
        [_,  _,  _,  F1, F2, F1, F0, F2, F1, F0, F1, _,  _,  _,  _,  _],
    ]
    for dy, row in enumerate(marigolds):
        y = 1 + dy
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("mc-ogv2-prop-planter-b.png")


# =============================================================================
# 5. mc-ogv2-prop-planter-c.png (16x16, 1x1)
#    Contemporary white/slate concrete plaza planter (manicured boxwood & lavender)
# =============================================================================
def gen_planter_c() -> Path:
    c = Canvas(16, 16)
    white, cw, conc = R["white"], R["coolwhite"], R["concrete"]
    kaw, kuro = R["kawara"], R["kuro"]
    fol, grn, mid = R["foliage"], R["green"], R["midori"]
    navy, blue, pnk = R["navy"], R["blue"], R["pink"]

    # --- Ground Contact Shadow (y=13..15, x=2..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(3, 15):
        c.shadow(x, 15, inner=False)
    for y in range(10, 15):
        c.shadow(14, y, inner=(y >= 12))
        if y >= 12:
            c.shadow(15, y, inner=False)

    # --- Contemporary White Concrete & Dark Slate Plinth Planter (y=8..14, x=1..13) ---
    # 1) Recessed Dark Slate Architectural Plinth Base (y=13..14, x=2..12)
    for x in range(2, 13):
        c.set(x, 13, kaw[2] if x <= 6 else (kaw[1] if x <= 10 else kuro[1]))
        c.set(x, 14, kaw[1] if x <= 5 else kuro[0])

    # 2) Crisp White Precast Concrete Body & Beveled Rim (y=8..12, x=1..13)
    for y in range(8, 13):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, cw[1] if y < 12 else cw[0])
            elif x == 13:
                c.set(x, y, cw[0] if y <= 9 else conc[0])
            elif y == 8:
                # Back/side rim corners
                c.set(x, y, white[6] if x <= 4 else cw[3])
            elif y == 9:
                # Bright sunlit modern white concrete front-top lip!
                c.set(x, y, white[6] if x <= 6 else (white[5] if x <= 10 else cw[4]))
            elif y == 10:
                # Subtle crisp bevel shadow under architectural lip + center panel joint (x=7)
                c.set(x, y, cw[2] if x == 7 else (cw[4] if x <= 6 else cw[3]))
            elif y == 11:
                if x == 2:
                    c.set(x, y, white[6])
                elif x == 7:
                    c.set(x, y, cw[2])  # architectural precast panel joint!
                elif x <= 6:
                    c.set(x, y, white[5])
                elif x <= 10:
                    c.set(x, y, cw[4])
                else:
                    c.set(x, y, cw[3])
            else:
                # y=12 lower edge of white concrete casing above dark slate plinth
                c.set(x, y, cw[2] if x == 7 else (cw[3] if x <= 7 else cw[2]))

    # --- Manicured Clipped Emerald Boxwood + Subtle Lavender/Blue Accents (y=1..8, x=1..13) ---
    # Inspired by se-ogv2-hedge.png: geometric karikomi top plane (y=1..4), crisp 3/4 brow (y=5),
    # shaded vertical emerald wall (y=6..8), accented with neat lavender/periwinkle flower spikes!
    F0, F1, F2, F3, F4 = fol[0], fol[1], fol[2], fol[3], fol[4]
    G1, G2, G3, G4, G5 = grn[1], grn[2], grn[3], grn[4], grn[5]
    D3, D4, D5 = mid[3], mid[4], mid[5]
    L3, L4, L5 = navy[3], navy[4], navy[5]   # cool lavender/violet florets
    B4, B5 = blue[4], blue[5]                # periwinkle blue florets
    P4 = pnk[4]                              # pale lilac tip highlight
    _ = CLEAR

    boxwood: list[list[tuple[int, int, int, int]]] = [
        # y=1: neat architectural clipped boxwood top edge + tiny lavender tips
        [_,  _,  G2, G4, G4, L5, G3, G4, G4, B5, G3, G2, _,  _,  _,  _],
        # y=2: sunlit 3/4 manicured emerald top plane
        [_,  G2, G5, G5, G4, L4, P4, G5, G4, B4, L5, G3, G1, _,  _,  _],
        # y=3: rich emerald & midori top leaf clusters
        [_,  G2, G5, D5, G4, G3, G4, G5, D4, G3, L4, G4, G2, _,  _,  _],
        # y=4: front-top sunlit brow of clipped rectangular hedge!
        [_,  G3, G5, G5, G4, G5, G5, G4, G4, G4, G3, D4, G2, _,  _,  _],
        # y=5: 3/4 ridge transition + neat front border of lavender/blue florets
        [_,  G1, G4, B5, L5, G3, G4, G3, L5, B5, G3, G2, F1, _,  _,  _],
        # y=6: shaded vertical boxwood wall with cluster pockets
        [_,  F1, G3, B4, L4, G2, G3, G2, L4, B4, G2, G1, F0, _,  _,  _],
        # y=7: lower emerald pockets above white concrete rim
        [_,  F0, G2, G3, G2, F1, G2, G3, G2, F1, G2, F1, F0, _,  _,  _],
        # y=8: crisp trimmed bottom edge seated inside concrete trough (x=2..12)
        [_,  _,  F0, F2, F1, F0, F1, F2, F1, F0, F1, F0, _,  _,  _,  _],
    ]
    for dy, row in enumerate(boxwood):
        y = 1 + dy
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("mc-ogv2-prop-planter-c.png")


# =============================================================================
# 6. mc-ogv2-prop-fountain-a.png (64x64, 4x4)
#    Iconic Tokyo/urban park plaza tiered carved granite stone water fountain
# =============================================================================
def gen_fountain_a() -> Path:
    c = Canvas(64, 64)
    conc, pav = R["concrete"], R["pavement"]
    stone = R["stone"]
    glass, teal, blue, tile = R["glass"], R["teal"], R["blue"], R["tile"]
    white, cw = R["white"], R["coolwhite"]

    # Geometry center for the grand 3/4 plaza basin:
    #   Horizontal span: x=3..59 (width 57px, cx=31.0, rx=28.0)
    #   Top rim 3/4 ellipse centered at (31.0, 36.0) with rx=28.0, ry=19.0 (y=17..55)
    #   Octagonal-round superellipse blend (subtle architectural facet + carved curve!)
    cx, cy = 31.0, 36.0

    def norm_dist(px: float, py: float, cx0: float, cy0: float, rx: float, ry: float) -> float:
        """Octagonal-round blended metric (88% Euclidean + 12% octagonal L_inf/L_1)."""
        dx = abs(px - cx0) / rx
        dy = abs(py - cy0) / ry
        euc = math.hypot(dx, dy)
        octa = max(dx, dy, (dx + dy) * 0.7071)
        return 0.86 * euc + 0.14 * octa

    # --- 1. Grounded Plaza Contact Shadow (bottom-right of stepped plinth, y=28..62) ---
    for y in range(28, 63):
        for x in range(5, 63):
            d_sh = norm_dist(x, y, cx + 2.2, cy + 7.2, 28.8, 19.8)
            if d_sh <= 1.0:
                c.shadow(x, y, inner=(d_sh <= 0.92))

    # --- 2. Stepped Flared Granite Plinth & Front Vertical Carved Basin Wall ---
    # In 3/4 view, the vertical granite wall drops 6px down from the top rim's lower arc,
    # resting on a 2px stepped stone plinth at the base (reaching y=60).
    for y in range(17, 61):
        for x in range(2, 61):
            # Stepped base plinth ring (centered at cy + 6.0, slightly wider rx=28.6, ry=19.2)
            if y >= 37:
                d_plinth = norm_dist(x, y, cx, cy + 6.0, 28.6, 19.2)
                if d_plinth <= 1.0:
                    if d_plinth >= 0.955 or y == 60:
                        # Material-tinted stone base outline
                        c.set(x, y, stone[0] if x >= cx - 4 else pav[1])
                    elif d_plinth >= 0.90:
                        # Sunlit top bevel of the stepped granite foot on left, shaded on right
                        if x < cx - 8:
                            c.set(x, y, conc[4])
                        elif x < cx + 6:
                            c.set(x, y, conc[3])
                        else:
                            c.set(x, y, pav[1])
                    else:
                        c.set(x, y, pav[2] if x < cx else pav[1])

    # Vertical carved granite basin drum (extruded from cy=36.0 down to cy+4.8=40.8, rx=27.6, ry=18.6)
    for y in range(20, 60):
        for x in range(3, 60):
            # Check if (x, y) lies on the vertical front wall below the top coping lip
            d_top = norm_dist(x, y, cx, cy, 28.0, 19.0)
            if d_top <= 1.0:
                continue  # Top plane will be painted next!
            # Vertical drum spans shifts s in [0.5 .. 4.8]
            in_wall = False
            min_s = 99.0
            for step in range(1, 11):
                s = step * 0.48
                if norm_dist(x, y, cx, cy + s, 27.6, 18.6) <= 1.0:
                    in_wall = True
                    min_s = s
                    break
            if not in_wall:
                continue

            # Radial angle for directional left-to-right cylindrical granite shading & masonry joints
            ang = math.atan2(y - (cy + 2.5), x - cx)
            joint = (int(round((ang + math.pi) * 8.0 / math.pi)) % 2 == 0) and (
                abs(((ang + math.pi) * 8.0 / math.pi) - round((ang + math.pi) * 8.0 / math.pi)) < 0.09
            )
            d_wall_edge = norm_dist(x, y, cx, cy + 4.8, 27.6, 18.6)

            if d_wall_edge > 0.965 and min_s >= 4.0:
                # Crisp lower masonry crease sitting on plinth
                c.set(x, y, pav[0] if x >= cx else pav[1])
            elif min_s <= 1.0:
                # Crisp shadow directly under the overhanging granite coping lip!
                c.set(x, y, pav[1] if x < cx + 6 else pav[0])
            elif joint:
                c.set(x, y, pav[2] if x < cx else pav[1])
            else:
                # Sculpted ashlar granite wall with recessed middle band
                recess = (2.0 <= min_s <= 3.4)
                if x < cx - 14:
                    col = conc[4] if not recess else conc[3]
                elif x < cx - 3:
                    col = conc[3] if not recess else pav[3]
                elif x < cx + 9:
                    col = pav[3] if not recess else pav[2]
                elif x < cx + 19:
                    col = pav[2] if not recess else pav[1]
                else:
                    col = pav[1]
                c.set(x, y, col)

    # --- 3. Wide Carved Granite Coping Rim (Top Plane) & Inner Basin Cavity ---
    # Outer rim: rx=28.0, ry=19.0 (y=17..55, x=3..59)
    # Inner mouth: rx=23.2, ry=15.4 (leaving a substantial 4.8px wide carved granite coping!)
    for y in range(17, 56):
        for x in range(3, 60):
            d_out = norm_dist(x, y, cx, cy, 28.0, 19.0)
            if d_out > 1.0:
                continue
            d_in = norm_dist(x, y, cx, cy, 23.2, 15.4)

            if d_in >= 1.0:
                # --- Carved Granite Coping Top Plane ---
                ang = math.atan2(y - cy, x - cx)
                # 16 radial carved granite coping stone joints around the plaza basin!
                sector_pos = (ang + math.pi) * 8.0 / math.pi
                is_radial_seam = abs(sector_pos - round(sector_pos)) < 0.055

                if d_out >= 0.955:
                    # Outer material-tinted outline (brighter stone[2] on top-left, stone[0]/pav[0] on bottom-right)
                    if x + y < 60:
                        c.set(x, y, conc[2])
                    elif y > cy + 8:
                        # Front-top sunlit granite lip overhang edge!
                        c.set(x, y, conc[5] if x < cx else (conc[4] if x < cx + 14 else conc[2]))
                    else:
                        c.set(x, y, pav[0] if x > cx + 8 else conc[1])
                elif d_in <= 1.055:
                    # Crisp inner coping bevel framing the water basin
                    if y < cy:
                        # Back inner edge casts shadow onto inner wall
                        c.set(x, y, conc[3] if x < cx else conc[2])
                    else:
                        # Sunlit inner southern bevel catching top-left light!
                        c.set(x, y, white[5] if x < cx + 4 else conc[5])
                elif is_radial_seam:
                    c.set(x, y, conc[3] if (x + y < 68) else conc[2])
                else:
                    # Sunlit top-left to warm-cool granite coping plane + carved center groove
                    mid_ring = (1.09 <= d_in <= 1.13)
                    if x + y < 56:
                        col = white[5] if not mid_ring else conc[5]
                    elif x + y < 68:
                        col = conc[6] if not mid_ring else conc[4]
                    elif x + y < 80:
                        col = conc[5] if not mid_ring else conc[4]
                    else:
                        col = conc[4] if not mid_ring else conc[3]
                    c.set(x, y, col)
            else:
                # --- Inside Basin: Visible 3/4 North Inner Granite Wall + Shimmering Water Pool ---
                # Water surface is recessed 4px below the rim! So points inside d_in < 1.0 where
                # norm_dist(x, y, cx, cy + 4.0, 23.0, 15.2) >= 1.0 show the vertical inner north wall!
                d_water = norm_dist(x, y, cx, cy + 4.0, 23.0, 15.2)
                if d_water >= 1.0 and y < cy + 4:
                    # Visible 3/4 vertical inner north stone wall above waterline
                    ang_in = math.atan2(y - cy, x - cx)
                    seam_in = abs(((ang_in + math.pi) * 8.0 / math.pi) - round((ang_in + math.pi) * 8.0 / math.pi)) < 0.06
                    if d_water <= 1.055:
                        # Dark wet waterline right where stone meets teal water!
                        c.set(x, y, teal[1] if x > cx - 10 else tile[2])
                    elif seam_in:
                        c.set(x, y, pav[1])
                    else:
                        # Inner basin wall: shaded on left (facing away from top-left sun), lit on right-inner!
                        if x < cx - 8:
                            c.set(x, y, pav[2])
                        elif x < cx + 6:
                            c.set(x, y, conc[2])
                        else:
                            c.set(x, y, conc[3])
                else:
                    # --- Shimmering Cerulean-Teal Fountain Pool ---
                    # Radial distance from central pedestal splash center (31, 39)
                    r_pool = math.hypot((x - cx) / 1.0, (y - (cy + 3.0)) / 0.68)
                    if d_water > 0.90 and y < cy + 4:
                        # Cool deep shadow band along north inner wall
                        col = glass[2] if (x + y) % 3 != 0 else teal[1]
                    elif r_pool < 8.5:
                        # Bright aerated turquoise water around central pedestal splash zone
                        col = teal[4] if (x + y) % 2 == 0 else glass[5]
                    elif 11.2 <= r_pool <= 12.6:
                        # First concentric ripple ring!
                        col = glass[5] if y < cy + 5 else teal[4]
                    elif 16.5 <= r_pool <= 17.7:
                        # Outer gentle ripple ring
                        col = teal[3] if (x % 2 == 0) else glass[4]
                    elif x + y < 64:
                        col = teal[3] if ((x + y * 2) % 5 != 0) else glass[4]
                    elif x + y > 78:
                        col = glass[3] if ((x + y) % 4 != 0) else teal[2]
                    else:
                        col = teal[2] if ((x * 3 + y) % 5 == 0) else glass[3]
                    c.set(x, y, col)

    # --- 4. Crisp Horizontal Water Ripple Highlights Across the Pool ---
    # Hand-placed horizontal pixel shimmer streaks (authentic 16px RPG water grammar!)
    ripples = [
        (15, 29, 18, glass[6]), (42, 29, 45, glass[5]),
        (12, 32, 16, white[6]), (45, 33, 49, glass[6]),
        (10, 36, 14, glass[6]), (19, 35, 22, teal[4]), (40, 36, 43, teal[4]), (48, 37, 51, glass[5]),
        (11, 40, 15, glass[5]), (47, 41, 51, white[5]),
        (14, 44, 18, white[6]), (22, 45, 26, glass[6]), (36, 45, 40, glass[6]), (43, 44, 47, glass[5]),
        (19, 48, 24, glass[5]), (28, 49, 34, white[6]), (38, 48, 42, teal[4]),
    ]
    for rx0, ry_w, rx1, rcol in ripples:
        c.hline(rx0, rx1, ry_w, rcol)

    # Submerged granite step collar visible through clear teal water around pedestal base (y=36..43)
    for y in range(36, 44):
        for x in range(22, 41):
            d_sub = norm_dist(x, y, cx, 39.5, 8.5, 4.2)
            if d_sub <= 1.0:
                c.set(x, y, tile[4] if x < cx else tile[3])

    # --- 5. Central 2-Tier Sculpted Granite Pedestal & Bowls (cx=31, y=7..42) ---
    # Cast shadow of central tiers onto east/southeast water surface
    for y in range(34, 43):
        for x in range(35, 45):
            if norm_dist(x, y, 36.5, 39.0, 7.5, 4.0) <= 1.0:
                c.set(x, y, glass[1])

    # Lower Pedestal Plinth emerging from pool (x=26..36, y=35..41)
    for y in range(35, 42):
        for x in range(26, 37):
            d_ped = norm_dist(x, y, cx, 38.5, 5.4, 3.0)
            if d_ped <= 1.0:
                if x <= 27:
                    c.set(x, y, conc[2])
                elif x <= 30:
                    c.set(x, y, conc[5])
                elif x <= 33:
                    c.set(x, y, conc[3])
                elif x <= 35:
                    c.set(x, y, pav[2])
                else:
                    c.set(x, y, pav[0])

    # Lower Fluted Granite Column (x=28..34, y=28..37)
    for y in range(28, 38):
        c.set(28, y, conc[2])
        c.set(29, y, conc[5] if y > 29 else conc[3])
        c.set(30, y, conc[6] if y > 30 else conc[4])
        c.set(31, y, conc[4] if y > 29 else pav[2])
        c.set(32, y, conc[3] if y > 29 else pav[1])
        c.set(33, y, pav[2])
        c.set(34, y, pav[0])

    # --- Tier 1: Middle Wide Scalloped Granite Bowl (x=19..43, y=20..29) ---
    # Underside sculpted stone bowl (y=24..29)
    for y in range(24, 30):
        half_w = {24: 12, 25: 11, 26: 10, 27: 8, 28: 6, 29: 4}[y]
        x0, x1 = int(cx) - half_w, int(cx) + half_w
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, conc[2])
            elif x == x1 or y == 29:
                c.set(x, y, pav[0] if x >= cx else pav[1])
            elif y == 25:
                c.set(x, y, pav[2] if x < cx else pav[1])  # under-lip shadow
            else:
                # Scalloped stone ribs on underside of middle bowl
                rib = ((x - int(cx)) % 3 == 0)
                if x < cx - 4:
                    c.set(x, y, conc[5] if not rib else conc[4])
                elif x <= cx + 3:
                    c.set(x, y, conc[3] if not rib else pav[3])
                else:
                    c.set(x, y, pav[2] if not rib else pav[1])

    # Tier 1 3/4 Top Rim & Turquoise Bowl Water (x=19..43, y=19..25, centered at (31, 22.2), rx=12.2, ry=3.6)
    for y in range(19, 26):
        for x in range(19, 44):
            d_b1 = norm_dist(x, y, cx, 22.2, 12.2, 3.6)
            if d_b1 > 1.0:
                continue
            d_b1_in = norm_dist(x, y, cx, 22.2, 9.8, 2.3)
            if d_b1_in >= 1.0:
                if d_b1 >= 0.90 and y < 22:
                    c.set(x, y, conc[2] if x < cx + 5 else pav[1])
                elif y >= 23:
                    # Sunlit front stone rim of Tier 1 bowl
                    c.set(x, y, white[5] if x < cx - 2 else (conc[6] if x < cx + 5 else conc[4]))
                else:
                    c.set(x, y, conc[5] if x < cx else conc[4])
            else:
                # Shimmering cyan water inside Tier 1 bowl
                c.set(x, y, glass[6] if (x + y) % 3 == 0 else (teal[4] if x < cx else teal[3]))

    # Upper Sculpted Baluster Column (x=29..33, y=13..22)
    for y in range(13, 23):
        c.set(29, y, conc[3] if y > 14 else conc[2])
        c.set(30, y, conc[6] if y > 15 else conc[4])
        c.set(31, y, conc[4])
        c.set(32, y, pav[2])
        c.set(33, y, pav[1])
    # Decorative stone ring collar mid-shaft at y=17
    c.set(28, 17, conc[4]); c.set(29, 17, white[5]); c.set(33, 17, pav[2]); c.set(34, 17, pav[0])

    # --- Tier 2: Upper Crown Stone Bowl (x=24..38, y=9..14) ---
    # Underside of upper bowl (y=12..14)
    for y, hw in [(12, 7), (13, 5), (14, 3)]:
        x0, x1 = int(cx) - hw, int(cx) + hw
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, conc[2])
            elif x == x1:
                c.set(x, y, pav[0])
            else:
                c.set(x, y, conc[4] if x < cx else (conc[3] if x <= cx + 2 else pav[2]))

    # Upper bowl 3/4 rim & sparkling water (centered at (31, 10.8), rx=7.4, ry=2.4)
    for y in range(8, 14):
        for x in range(24, 39):
            d_b2 = norm_dist(x, y, cx, 10.8, 7.4, 2.4)
            if d_b2 > 1.0:
                continue
            d_b2_in = norm_dist(x, y, cx, 10.8, 5.4, 1.4)
            if d_b2_in >= 1.0:
                if y >= 11:
                    c.set(x, y, white[5] if x <= cx + 2 else conc[5])
                else:
                    c.set(x, y, conc[4] if x < cx else conc[3])
            else:
                c.set(x, y, white[6] if x == 30 else glass[6])

    # Top Carved Finial Nozzle (x=29..33, y=7..10)
    c.set(30, 10, conc[5]); c.set(31, 10, conc[4]); c.set(32, 10, pav[2])
    c.set(30, 9, white[5]); c.set(31, 9, conc[5]); c.set(32, 9, conc[3])
    c.set(30, 8, conc[5]);  c.set(31, 8, white[5]); c.set(32, 8, pav[2])
    c.set(31, 7, conc[6])

    # --- 6. Sparkling Fountain Plume Jet & Cascading White-Foam Water Arcs! ---
    # A) Top Finial Plume Jet (y=2..10, x=25..37): vertical white-foam plume arching into Tier 2 bowl!
    plume_pixels = [
        # Crown spray crest (y=2..4)
        (30, 2, cw[5]), (31, 2, white[6]), (32, 2, glass[6]),
        (28, 3, glass[6]), (29, 3, white[6]), (30, 3, white[6]), (31, 3, white[6]), (32, 3, white[6]), (33, 3, cw[5]), (34, 3, glass[6]),
        (27, 4, glass[5]), (28, 4, white[6]), (30, 4, cw[5]), (31, 4, white[6]), (32, 4, glass[6]), (34, 4, white[6]), (35, 4, glass[5]),
        # Arching side jets & central water column (y=5..9)
        (26, 5, glass[6]), (27, 5, cw[5]), (30, 5, glass[6]), (31, 5, white[6]), (32, 5, cw[5]), (35, 5, cw[5]), (36, 5, glass[6]),
        (25, 6, glass[5]), (26, 6, white[6]), (31, 6, white[6]), (36, 6, white[6]), (37, 6, glass[5]),
        (25, 7, white[6]), (26, 7, glass[6]), (36, 7, glass[6]), (37, 7, white[6]),
        (25, 8, cw[5]),    (26, 8, teal[5]),  (36, 8, teal[5]),  (37, 8, cw[5]),
        (26, 9, white[6]), (27, 9, white[6]), (35, 9, white[6]), (36, 9, white[6]),
        # Sparkling airborne water droplets around top plume
        (24, 4, glass[6]), (38, 4, glass[6]), (23, 7, cw[5]), (39, 7, cw[5]),
    ]
    for px_w, py_w, pcol in plume_pixels:
        c.set(px_w, py_w, pcol)

    # B) Tier 2 -> Tier 1 Cascading Water Curtains (3 parabolic streams, y=11..23)
    # Left stream (x=24->21), Front-center stream (x=31), Right stream (x=38->41)
    for step in range(12):
        y = 11 + step
        t = step / 11.0
        # Left parabolic water arc
        xl = int(round(24.5 - 3.2 * (t ** 0.75)))
        c.set(xl, y, white[6] if step % 2 == 0 else glass[6])
        c.set(xl + 1, y, cw[5] if step < 5 else teal[4])
        # Right parabolic water arc
        xr = int(round(37.5 + 3.2 * (t ** 0.75)))
        c.set(xr, y, glass[6] if step % 2 == 0 else cw[5])
        c.set(xr - 1, y, teal[4] if step > 3 else glass[5])
        # Center-front cascading stream (over front lip from y=12..22)
        if step >= 1:
            c.set(31, y, white[6] if step % 3 != 2 else cw[5])
            if step % 2 == 0:
                c.set(30, y, glass[6])
    # Foam splash tufts inside Tier 1 bowl where Tier 2 streams land (y=21..23)
    for sx, sy in [(20, 22), (21, 22), (22, 23), (30, 23), (31, 23), (32, 23), (40, 23), (41, 22), (42, 22)]:
        c.set(sx, sy, white[6])

    # C) Tier 1 -> Main Pool Grand Cascading Water Arcs (5 lush parabolic streams, y=23..42)
    # Outer-left, front-left, front-center, front-right, outer-right!
    arc_specs = [
        (19.2, -4.6, 22, 38, True),   # Outer-left arc landing at x~15, y=38
        (24.0, -2.5, 24, 41, True),   # Front-left arc landing at x~21..22, y=41
        (31.0,  0.0, 25, 42, True),   # Center-front showcase stream landing at x=31, y=42
        (38.0,  2.5, 24, 41, False),  # Front-right arc landing at x~40..41, y=41
        (42.8,  4.6, 22, 38, False),  # Outer-right arc landing at x~47, y=38
    ]
    for x_start, dx_arc, y0_arc, y1_arc, sunlit_arc in arc_specs:
        span = max(1, y1_arc - y0_arc)
        for step in range(span + 1):
            y = y0_arc + step
            t = step / span
            xa = int(round(x_start + dx_arc * (t ** 0.72)))
            # Crisp foamy crest at lip & splash, translucent cyan-white curtain mid-fall
            if step <= 2 or step >= span - 1:
                c.set(xa, y, white[6])
                c.set(xa + (1 if dx_arc <= 0 else -1), y, cw[5])
            else:
                primary = white[6] if (sunlit_arc and step % 2 == 0) else (cw[5] if sunlit_arc else glass[6])
                secondary = glass[6] if (step % 2 == 0) else teal[4]
                c.set(xa, y, primary)
                if dx_arc == 0.0:
                    c.set(xa - 1, y, glass[6] if step % 2 == 1 else teal[4])
                    c.set(xa + 1, y, glass[5] if step % 3 == 0 else teal[3])
                else:
                    c.set(xa + (1 if dx_arc < 0 else -1), y, secondary)

    # Frothy White-Foam Splash Collars & Spray Droplets on the Main Pool Surface!
    splash_clusters = [
        (15, 38), (21, 41), (26, 40), (31, 42), (36, 40), (41, 41), (47, 38),
    ]
    for sx, sy in splash_clusters:
        c.set(sx, sy, white[6])
        c.set(sx - 1, sy, white[6])
        c.set(sx + 1, sy, cw[5])
        c.set(sx - 2, sy, glass[6])
        c.set(sx + 2, sy, glass[6])
        c.set(sx, sy + 1, teal[5])
        c.set(sx - 1, sy + 1, glass[6])
        c.set(sx + 1, sy + 1, glass[5])
        # Tiny sparkling mist droplet 2px above splash impact
        c.set(sx + (-1 if sx < 31 else 1), sy - 2, white[6])

    return c.save("mc-ogv2-prop-fountain-a.png")


def main() -> None:
    outputs = [
        gen_bigpot_a(),
        gen_bigpot_b(),
        gen_planter_a(),
        gen_planter_b(),
        gen_planter_c(),
        gen_fountain_a(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
