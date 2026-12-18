#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w1_sengoku / b04_boats_walls.

Generates 6 Gold-standard 3/4 top-down RPG objects for `sengoku-edo`:
  1. se-ogv2-boat.png          (48x16, 3x1) - Traditional Edo wooden river skiff (wasen)
  2. se-ogv2-boat-cargo.png    (64x32, 4x2) - Edo river cargo barge (takasebune) with bamboo canopy & rice bales
  3. se-ogv2-palanquin.png     (32x16, 2x1) - Edo bamboo/lacquer palanquin (kago) with carrying pole
  4. se-ogv2-pots.png          (32x16, 2x1) - Cluster of 3 glazed Edo earthenware jars/crocks (kame)
  5. se-ogv2-wall-plaster-v.png (16x16, 1x1) - N-S seamless Edo white plaster courtyard wall cap tile
  6. se-ogv2-castle-wall-v.png (16x16, 1x1) - N-S seamless Edo samurai castle rampart wall cap tile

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
        """Paint ground/waterline contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. se-ogv2-boat.png (48x16, 3x1) - Traditional Edo Wooden River Skiff (Wasen)
# =============================================================================
def gen_boat() -> Path:
    c = Canvas(48, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    straw, kuro, yel = R["straw"], R["kuro"], R["yellow"]
    glass, navy, ink = R["glass"], R["navy"], R["ink"]

    # Hull cross-section profile per column x in 1..43:
    # (y_top_gunwale, y_near_gunwale, y_hull_bottom)
    profile: dict[int, tuple[int, int, int]] = {
        1: (5, 6, 7),
        2: (5, 7, 9),
        3: (4, 8, 10),
        4: (4, 8, 11),
        5: (3, 9, 11),
        6: (3, 9, 12),
        7: (3, 9, 12),
        8: (2, 9, 12),
        9: (2, 10, 13),
        10: (2, 10, 13),
        11: (2, 10, 13),
    }
    for x in range(12, 36):
        profile[x] = (2, 10, 13)
    profile.update({
        36: (2, 10, 13),
        37: (2, 10, 12),
        38: (2, 9, 12),
        39: (3, 9, 12),
        40: (3, 9, 11),
        41: (3, 9, 11),
        42: (3, 8, 10),
        43: (3, 8, 9),
    })

    # --- Subtle Dark Waterline Shadow & Crisp Ripple Accents ---
    for x, (_, _, y_bot) in profile.items():
        if x >= 3:
            c.shadow(x, y_bot + 1, inner=True)
        if 7 <= x <= 41 and y_bot + 2 < 16:
            c.shadow(x, y_bot + 2, inner=False)
    # Oar stern shadow & waterline glints
    for sx, sy in [(43, 10), (44, 10), (45, 11), (46, 11)]:
        c.shadow(sx, sy, inner=(sx <= 44))

    # --- Draw Hull Interior, Far Gunwale, Near Gunwale & 3/4 Clinker Side ---
    for x, (y_top, y_rim, y_bot) in profile.items():
        # Upturned Edo bow stempost (miyoshi) with dark copper/iron nose sheath (x=1..3)
        if x == 1:
            c.set(1, 5, kuro[5])
            c.set(1, 6, kuro[2])
            c.set(1, 7, wood[0])
            continue
        if x == 2:
            c.set(2, 5, kuro[4])
            c.set(2, 6, cedar[6])
            c.set(2, 7, cedar[5])
            c.set(2, 8, wood[2])
            c.set(2, 9, wood[0])
            continue

        # Far (north) gunwale top edge + outer contour
        if x < 28:
            c.set(x, y_top, wood[2] if y_top == 2 else cedar[4])
        else:
            c.set(x, y_top, wood[1])

        # Interior deck / floorboards (y = y_top + 1 .. y_rim - 1)
        for y in range(y_top + 1, y_rim):
            # Foredeck raised triangular nose planks (x=3..8)
            if x <= 8:
                if y == y_top + 1:
                    c.set(x, y, cedar[5] if x < 7 else wood[3])
                else:
                    c.set(x, y, cedar[6] if (x + y) % 2 == 0 else cedar[5])
                continue
            # Raised stern platform (tomo-ita, x=38..42)
            if x >= 38:
                if x == 38:
                    c.set(x, y, wood[1])  # step shadow
                elif x == 43:
                    c.set(x, y, wood[1])
                else:
                    c.set(x, y, cedar[4] if y < 6 else cedar[3])
                continue

            # Recessed midship floorboards (shiki-ita)
            if y == y_top + 1:
                # Cast shadow right under the far gunwale
                c.set(x, y, dw[1] if x % 6 != 0 else dw[0])
            elif y in (5, 7):
                # Lengthwise plank seams
                c.set(x, y, wood[2] if x < 26 else wood[1])
            else:
                # Warm weathered cedar floorboards with subtle grain & hull ribs
                if x in (11, 22, 33):
                    c.set(x, y, wood[2])  # internal hull rib (funabari)
                else:
                    grain = (x * 3 + y) % 5
                    if x < 22:
                        c.set(x, y, cedar[4] if grain != 0 else cedar[3])
                    else:
                        c.set(x, y, cedar[3] if grain != 1 else wood[3])

        # Near (south) gunwale sunlit top bevel at y_rim
        if x == 43:
            for yy in range(y_top, y_bot + 1):
                c.set(x, yy, wood[1] if yy < y_bot else dw[0])
            c.set(43, y_top, cedar[3])
            continue

        if x < 18:
            c.set(x, y_rim, cedar[6])
        elif x < 34:
            c.set(x, y_rim, cedar[5])
        else:
            c.set(x, y_rim, cedar[4])

        # 3/4 Front Vertical Clinker Hull Planking (y = y_rim + 1 .. y_bot)
        for y in range(y_rim + 1, y_bot + 1):
            if y == y_bot:
                # Material-tinted dark hull chine
                c.set(x, y, wood[0] if x < 26 else dw[0])
            elif y == y_rim + 1:
                # Upper strake below gunwale with oxidized copper nail studs (funakugi)
                if x % 5 == 0 and 8 <= x <= 38:
                    c.set(x, y, kuro[2])
                else:
                    c.set(x, y, cedar[4] if x < 20 else (cedar[3] if x < 33 else wood[3]))
            else:
                # Lower lapstrake plank course
                c.set(x, y, wood[3] if x < 18 else (wood[2] if x < 32 else wood[1]))

    # Foredeck bulkhead edge & coiled straw mooring rope (x=5..9, y=5..7)
    c.vline(9, 3, 9, wood[1])
    c.set(6, 5, straw[5]); c.set(7, 5, straw[4]); c.set(8, 5, straw[3])
    c.set(6, 6, straw[4]); c.set(7, 6, wood[2]);  c.set(8, 6, straw[4])
    c.set(6, 7, straw[3]); c.set(7, 7, straw[2]); c.set(8, 7, straw[1])

    # --- 2 Raised Cross-Thwart Benches (koshikake-ita) ---
    for tx in (15, 28):
        for y in range(3, 10):
            c.set(tx, y, cedar[6] if y < 8 else cedar[5])
            c.set(tx + 1, y, cedar[5] if tx == 15 else cedar[4])
            c.set(tx + 2, y, wood[3])
            # Cast shadow on floorboards to the right of thwart
            if 4 <= y <= 9:
                c.set(tx + 3, y, dw[1])
        # Dark mortise joint ends at gunwales
        c.set(tx, 3, wood[3]); c.set(tx + 2, 3, wood[1])

    # Brass/iron stern oar-pivot pin (rodoko) at (41, 5)
    c.set(41, 5, yel[4])
    c.set(42, 5, kuro[2])

    # --- Traditional Wooden Sculling Oar (Ro) Resting Across Aft Thwart & Stern ---
    # Loom/handle inside boat (x=24..39, y=6..7) angling out over stern to blade (x=40..46, y=7..10)
    c.set(24, 6, straw[5]); c.set(25, 6, straw[4])  # wrapped grip + lanyard tie
    c.set(24, 7, straw[2])
    for ox in range(26, 36):
        c.set(ox, 6, cedar[6] if ox < 32 else cedar[5])
        c.set(ox, 7, wood[2])
    for ox in range(36, 42):
        c.set(ox, 7, cedar[5])
        c.set(ox, 8, wood[2])
    # Sculling blade extending off stern (x=42..46, y=7..10)
    blade_px = [
        (42, 7, cedar[6]), (43, 7, cedar[5]), (44, 7, wood[3]),
        (42, 8, wood[3]),  (43, 8, cedar[5]), (44, 8, cedar[4]), (45, 8, cedar[5]), (46, 8, wood[2]),
                           (44, 9, wood[2]),  (45, 9, cedar[3]), (46, 9, cedar[4]), (47, 9, wood[1]),
                                              (45, 10, wood[1]), (46, 10, wood[1]),
    ]
    for bx, by, bcol in blade_px:
        c.set(bx, by, bcol)

    # Crisp subtle water-lap glint accents along waterline
    for wx, wy, wcol in [
        (3, 11, glass[4]), (4, 12, glass[3]), (5, 12, navy[2]),
        (18, 14, navy[2]), (19, 14, glass[4]), (20, 14, glass[3]),
        (34, 14, glass[3]), (35, 14, navy[2]),
        (44, 11, glass[4]), (45, 12, glass[2]),
    ]:
        c.set(wx, wy, wcol)

    return c.save("se-ogv2-boat.png")


# =============================================================================
# 2. se-ogv2-boat-cargo.png (64x32, 4x2) - Edo River Cargo Barge (Takasebune)
# =============================================================================
def gen_boat_cargo() -> Path:
    c = Canvas(64, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    straw, cream, moss = R["straw"], R["cream"], R["moss"]
    kuro, yel, org, red = R["kuro"], R["yellow"], R["orange"], R["red"]
    glass, blue, navy = R["glass"], R["blue"], R["navy"]

    # Hull profile per x in 1..58: (y_top_gunwale, y_near_gunwale, y_hull_bottom)
    hull: dict[int, tuple[int, int, int]] = {
        1: (11, 13, 15),
        2: (11, 14, 17),
        3: (12, 15, 19),
        4: (12, 16, 21),
        5: (12, 17, 22),
        6: (12, 18, 23),
        7: (12, 18, 24),
        8: (12, 19, 25),
        9: (12, 19, 25),
        10: (12, 20, 26),
        11: (12, 20, 26),
        12: (12, 20, 27),
        13: (12, 21, 27),
    }
    for x in range(14, 48):
        hull[x] = (12, 21, 27)
    hull.update({
        48: (12, 21, 27),
        49: (12, 21, 27),
        50: (12, 20, 26),
        51: (12, 20, 26),
        52: (12, 20, 26),
        53: (13, 19, 25),
        54: (13, 19, 25),
        55: (13, 19, 24),
        56: (13, 18, 23),
        57: (13, 18, 22),
        58: (14, 17, 21),
    })

    # --- Grounded Dark Waterline Shadow ---
    for x, (_, _, y_bot) in hull.items():
        if x >= 3 and y_bot + 1 < 32:
            c.shadow(x, y_bot + 1, inner=True)
        if 6 <= x <= 56 and y_bot + 2 < 32:
            c.shadow(x, y_bot + 2, inner=(12 <= x <= 50))
        if 14 <= x <= 48 and y_bot + 3 < 32:
            c.shadow(x, y_bot + 3, inner=False)
    # Shadow under stern rudder (x=56..62, y=24..28)
    for rx in range(56, 63):
        c.shadow(rx, 26, inner=(rx <= 60))
        c.shadow(rx, 27, inner=False)

    # --- Sweeping Cedar Hull: Interior Deck, Gunwales & 3/4 Planking ---
    for x, (y_top, y_rim, y_bot) in hull.items():
        # Iron-sheathed upturned Edo bow stempost (miyoshi, x=1..3)
        if x == 1:
            c.set(1, 11, kuro[5]); c.set(1, 12, kuro[3]); c.set(1, 13, kuro[1])
            c.set(1, 14, red[3]);  c.set(1, 15, red[1])  # traditional red bow tassel
            continue
        if x == 2:
            c.set(2, 11, kuro[4]); c.set(2, 12, kuro[2])
            c.set(2, 13, cedar[6]); c.set(2, 14, cedar[5])
            c.set(2, 15, wood[3]);  c.set(2, 16, wood[1]); c.set(2, 17, dw[0])
            continue
        if x == 3:
            c.set(3, 12, kuro[2]); c.set(3, 13, cedar[6]); c.set(3, 14, cedar[5])
            c.set(3, 15, cedar[6]); c.set(3, 16, cedar[4]); c.set(3, 17, wood[3])
            c.set(3, 18, wood[2]);  c.set(3, 19, dw[0])
            continue

        # Far gunwale rail
        c.set(x, y_top, wood[2] if x < 30 else wood[1])

        # Interior deck area (y = y_top + 1 .. y_rim - 1)
        for y in range(y_top + 1, y_rim):
            if x <= 9:
                # Raised cedar foredeck (oshiita)
                c.set(x, y, cedar[5] if ((x + y) % 2 == 0) else cedar[4])
            elif x >= 51:
                # Stern deck planks (tomo-ita)
                if x == 58:
                    c.set(x, y, wood[1])
                elif y == 15:
                    c.set(x, y, wood[2])
                else:
                    c.set(x, y, cedar[4] if x < 55 else cedar[3])
            else:
                # Recessed cargo hold floorboards
                if y == y_top + 1:
                    c.set(x, y, dw[0])
                elif y in (15, 18):
                    c.set(x, y, wood[1])
                else:
                    c.set(x, y, wood[3] if (x % 4 != 0) else wood[2])

        # Squared transom outer edge at x=58
        if x == 58:
            for yy in range(y_top, y_bot + 1):
                c.set(58, yy, wood[1] if yy < y_bot else dw[0])
            c.set(58, y_top, cedar[3])
            continue

        # Near gunwale sunlit cap rail (y = y_rim)
        if x < 22:
            c.set(x, y_rim, cedar[6])
        elif x < 44:
            c.set(x, y_rim, cedar[5])
        else:
            c.set(x, y_rim, cedar[4])

        # 3/4 Curved Vertical Cedar Hull Side (y = y_rim + 1 .. y_bot)
        for y in range(y_rim + 1, y_bot + 1):
            dy = y - y_rim
            if y == y_bot:
                c.set(x, y, wood[0] if x < 32 else dw[0])
            elif dy == 1:
                # Heavy protective rubbing-wale shadow & iron clench nails
                if x % 6 == 0 and 8 <= x <= 52:
                    c.set(x, y, kuro[3])
                else:
                    c.set(x, y, wood[2] if x < 38 else wood[1])
            elif dy in (2, 3):
                # Upper cedar strake catching bounce light
                grain = (x * 5 + dy) % 7
                if x < 24:
                    c.set(x, y, cedar[5] if grain == 0 else cedar[4])
                elif x < 42:
                    c.set(x, y, cedar[4] if grain in (0, 1) else cedar[3])
                else:
                    c.set(x, y, wood[3])
            elif dy == 4:
                # Lapstrake overlap seam + lower iron nails
                c.set(x, y, kuro[2] if (x % 6 == 3 and 10 <= x <= 50) else wood[1])
            else:
                # Lower bilge strake curving into dark waterline
                c.set(x, y, wood[3] if x < 22 else (wood[2] if x < 42 else wood[1]))

    # Foredeck step bulkhead & coiled hemp bow line (x=5..8, y=14..16)
    c.vline(9, 13, 18, wood[1])
    c.set(6, 14, straw[5]); c.set(7, 14, straw[4])
    c.set(6, 15, straw[4]); c.set(7, 15, straw[2]); c.set(8, 15, straw[3])

    # --- Foredeck Cargo: 2 Bound Sake/Soy Barrels (Taru) + Stacked Straw Rice Bales (Tawara) ---
    def draw_barrel(bx: int, by: int) -> None:
        # 5x7 wooden barrel with 3/4 cedar top & braided green-bamboo hoops
        # Top ellipse (by..by+1)
        c.hline(bx + 1, bx + 3, by, wood[2])
        c.set(bx, by + 1, wood[2])
        c.set(bx + 1, by + 1, cedar[6])
        c.set(bx + 2, by + 1, cedar[5])
        c.set(bx + 3, by + 1, cedar[4])
        c.set(bx + 4, by + 1, wood[1])
        # Stave body + 2 braided bamboo hoops (by+2..by+5)
        for dy in range(2, 6):
            yy = by + dy
            is_hoop = dy in (2, 4)
            for dx in range(5):
                xx = bx + dx
                if dx == 4:
                    c.set(xx, yy, dw[1] if not is_hoop else moss[1])
                elif dx == 0:
                    c.set(xx, yy, wood[3] if not is_hoop else moss[3])
                elif is_hoop:
                    c.set(xx, yy, moss[4] if dx == 1 else (straw[4] if dx == 2 else moss[2]))
                else:
                    c.set(xx, yy, cedar[5] if dx == 1 else (cedar[4] if dx == 2 else wood[3]))
        c.hline(bx + 1, bx + 3, by + 6, dw[0])

    draw_barrel(12, 11)  # rear barrel
    draw_barrel(9, 13)   # front-left barrel

    def draw_rice_bale(rx: int, ry: int, w_bale: int = 7) -> None:
        # Plump cylindrical straw rice bale (kome-dawara) with spoked left end & rope bindings
        # Top outline / sunlit straw crest
        for dx in range(w_bale):
            xx = rx + dx
            if dx in (0, w_bale - 1):
                c.set(xx, ry + 1, straw[2])
                c.set(xx, ry + 2, straw[4] if dx == 0 else straw[1])
                c.set(xx, ry + 3, straw[3] if dx == 0 else straw[0])
                c.set(xx, ry + 4, straw[1] if dx == 0 else dw[0])
            else:
                is_rope = dx in (2, w_bale - 2)
                c.set(xx, ry, straw[2] if is_rope else straw[4])
                c.set(xx, ry + 1, straw[3] if is_rope else straw[5])
                c.set(xx, ry + 2, wood[3] if is_rope else (cream[4] if dx == 1 else straw[4]))
                c.set(xx, ry + 3, straw[1] if is_rope else straw[3])
                c.set(xx, ry + 4, straw[0] if is_rope else straw[2])
                c.set(xx, ry + 5, dw[0])
        # Spoked circular end-cap (sandawara) on left face
        c.set(rx + 1, ry + 2, cream[5])
        c.set(rx + 1, ry + 3, wood[2])

    # Bottom tier of rice bales (x=15..27) + upper stacked rice bale (x=17..24)
    draw_rice_bale(21, 13, 7)
    draw_rice_bale(15, 14, 7)
    draw_rice_bale(17, 9, 7)

    # --- Midship Cabin Coaming & Woven Bamboo Arched Canopy Roof (Toma-buki, x=26..51, y=3..20) ---
    # Wooden cabin side coaming sitting on hull (x=27..50, y=18..20)
    c.hline(27, 50, 18, dw[0])  # deep eave shadow under bamboo canopy
    c.hline(27, 50, 19, cedar[4])
    c.hline(27, 50, 20, wood[2])

    # Arched canopy profile per y in 4..17 -> (x_left, x_right)
    canopy_span: dict[int, tuple[int, int]] = {
        4: (29, 48),
        5: (28, 49),
        6: (27, 50),
        7: (27, 50),
        8: (26, 51),
        9: (26, 51),
        10: (26, 51),
        11: (26, 51),
        12: (26, 51),
        13: (26, 51),
        14: (26, 51),
        15: (26, 51),
        16: (26, 51),
        17: (26, 51),
    }

    for y, (xl, xr) in canopy_span.items():
        for x in range(xl, xr + 1):
            # Left arched entrance hoop (x=xl) & recessed dark cabin opening (x <= 29, y >= 7)
            if x == xl:
                c.set(x, y, cedar[5] if y < 12 else wood[3])
                continue
            if x == xr:
                c.set(x, y, wood[1] if y < 11 else dw[0])
                continue
            if x <= 29 and y >= 7 and (x - 26) + (y - 7) // 3 <= 3:
                # Dark arched interior cabin mouth!
                c.set(x, y, dw[0] if x == 27 else dw[1])
                continue

            # Ridge pole & cross-bindings along y=4..5
            if y == 4:
                c.set(x, y, wood[2] if (x % 5 == 0) else straw[3])
                continue
            if y == 5:
                c.set(x, y, wood[3] if (x % 5 == 0) else (cream[5] if x < 40 else straw[5]))
                continue

            # Bottom bamboo eave pole at y=17
            if y == 17:
                c.set(x, y, wood[2] if (x % 6 == 0) else (cedar[5] if x < 40 else cedar[4]))
                continue

            # Arched bamboo structural ribs dividing woven rush mats at x in (34, 40, 46)
            if x in (34, 40, 46):
                if y <= 9:
                    c.set(x, y, cedar[4] if x < 45 else wood[4])
                elif y <= 13:
                    c.set(x, y, wood[3])
                else:
                    c.set(x, y, wood[1])
                continue

            # Rich woven bamboo/rush mat texture (ajiro/toma weave) curving from sunlit top to shaded front
            weave = (x + y) % 3
            lit_left = x < 42
            if y <= 8:
                # Sunlit top-left arch plane
                if weave == 0:
                    col = cream[4] if lit_left else straw[5]
                elif weave == 1:
                    col = straw[5] if lit_left else straw[4]
                else:
                    col = straw[4] if (x + y) % 5 != 0 else moss[4]
            elif y <= 11:
                # 3/4 curved brow
                col = straw[5] if (weave == 0 and lit_left) else (straw[4] if weave != 2 else straw[3])
            elif y <= 14:
                # Shaded lower-front slope
                col = straw[3] if weave == 0 else (straw[2] if lit_left else straw[1])
            else:
                # Deep curve just above eave pole
                col = straw[2] if (weave == 0 and lit_left) else straw[1]
            c.set(x, y, col)

    # Interior details peeking inside dark cabin mouth (x=27..29, y=9..18):
    # Warm glowing brass/paper cabin lantern + edge of interior rice bale
    c.set(28, 9, kuro[2])
    c.set(28, 10, yel[5]); c.set(29, 10, org[4])
    c.set(28, 11, org[4]); c.set(29, 11, red[3])
    # Interior rice sack peeking at y=15..18
    c.set(27, 15, straw[3]); c.set(28, 15, straw[4])
    c.set(27, 16, straw[4]); c.set(28, 16, straw[2])
    c.set(27, 17, straw[2]); c.set(28, 17, straw[1])

    # --- Stern Rudder Post, Tiller & Wide Wooden River Rudder (Kaji, x=52..62, y=12..26) ---
    # Coiled stern line at (52..54, 15..16)
    c.set(52, 15, straw[4]); c.set(53, 15, straw[3])
    c.set(52, 16, straw[2]); c.set(53, 16, straw[4])

    # Vertical rudder post (kajizuka) at x=56..57, y=12..18 + forward tiller bar (x=52..56, y=12)
    c.hline(52, 56, 12, cedar[6])
    c.hline(52, 56, 13, wood[2])
    c.vline(56, 12, 19, cedar[5])
    c.vline(57, 12, 19, wood[2])

    # Heavy angled wooden rudder blade dipping into stern water (x=57..62, y=17..25)
    rudder_px = [
        (57, 17, kuro[3]), (58, 17, cedar[5]), (59, 17, wood[2]),
        (57, 18, kuro[2]), (58, 18, cedar[5]), (59, 18, cedar[4]), (60, 18, wood[2]),
        (58, 19, wood[2]), (59, 19, cedar[4]), (60, 19, cedar[4]), (61, 19, wood[2]),
        (58, 20, kuro[3]), (59, 20, wood[3]),  (60, 20, cedar[3]), (61, 20, cedar[4]), (62, 20, wood[1]),
        (58, 21, wood[1]), (59, 21, cedar[3]), (60, 21, wood[3]),  (61, 21, cedar[3]), (62, 21, wood[1]),
        (59, 22, wood[1]), (60, 22, wood[2]),  (61, 22, wood[3]),  (62, 22, wood[1]),
        (59, 23, dw[1]),   (60, 23, wood[2]),  (61, 23, wood[2]),  (62, 23, dw[0]),
        (60, 24, dw[0]),   (61, 24, wood[1]),  (62, 24, dw[0]),
        (60, 25, navy[1]), (61, 25, glass[3]),
    ]
    for rx, ry, rcol in rudder_px:
        c.set(rx, ry, rcol)

    # --- Waterline Reflection Rim (crisp Edo river ripples hugging bow, hull & rudder) ---
    ripples = [
        # Bow wave & waterline sheen
        (3, 20, glass[4]), (4, 22, glass[5]), (5, 23, glass[4]), (6, 24, blue[3]),
        (8, 26, glass[3]), (9, 26, navy[2]),
        # Midship broken waterline reflection glints
        (16, 28, navy[2]), (17, 28, glass[4]), (18, 28, glass[5]), (19, 28, glass[3]), (20, 28, blue[2]),
        (33, 28, blue[2]), (34, 28, glass[3]), (35, 28, glass[4]), (36, 28, glass[3]), (37, 28, navy[2]),
        (47, 28, glass[3]), (48, 28, blue[3]), (49, 27, glass[4]),
        # Stern rudder wake
        (58, 26, glass[4]), (59, 26, glass[5]), (60, 26, blue[3]), (62, 25, glass[3]),
    ]
    for wx, wy, wcol in ripples:
        c.set(wx, wy, wcol)

    return c.save("se-ogv2-boat-cargo.png")


# =============================================================================
# 3. se-ogv2-palanquin.png (32x16, 2x1) - Edo Bamboo/Lacquer Palanquin (Kago)
# =============================================================================
def gen_palanquin() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    kuro, yel = R["kuro"], R["yellow"]
    straw, cream = R["straw"], R["cream"]
    red, maple, navy = R["red"], R["maple"], R["navy"]

    # --- Grounded Contact Shadow (y=13..15) ---
    for x in range(7, 27):
        c.shadow(x, 14, inner=(x <= 25))
    for x in range(8, 26):
        c.shadow(x, 15, inner=False)
    for y in range(11, 15):
        c.shadow(25, y, inner=(y >= 13))
        c.shadow(26, y, inner=False)

    # --- Arched Woven-Mat Roof (x=6..25, y=3..7) ---
    # 3/4 arched bamboo/ajiro roof sloping outward to front & side eaves
    # Row y=3..4: upper roof crown (x=7..24)
    for y in range(3, 8):
        xl = 7 if y == 3 else 6
        xr = 24 if y == 3 else 25
        for x in range(xl, xr + 1):
            # Dark urushi lacquer gable bargeboards on left (xl..xl+1) & right (xr-1..xr)
            if x == xl:
                c.set(x, y, kuro[2] if y < 6 else kuro[1])
                continue
            if x == xr:
                c.set(x, y, kuro[0])
                continue
            if y == 7:
                # Front lacquer eave fascia rail
                c.set(x, y, kuro[3] if x < 17 else kuro[2])
                continue
            if x == xl + 1:
                c.set(x, y, cha[3] if y < 6 else dw[2])
                continue
            if x == xr - 1:
                c.set(x, y, kuro[1])
                continue

            # Woven split-bamboo mat (ajiro) texture across x=8..23, y=3..6
            weave = (x + y) % 2
            if y in (3, 4):
                col = cream[4] if (weave == 0 and x < 16) else (straw[5] if weave == 0 else straw[4])
            elif y == 5:
                col = straw[5] if (weave == 1 and x < 15) else (cedar[5] if weave == 0 else straw[3])
            else:
                col = straw[3] if weave == 0 else cedar[3]
            c.set(x, y, col)

    # Gold corner fittings on eave ends
    c.set(6, 7, yel[4]); c.set(24, 7, yel[3])

    # --- Long Horizontal Carrying Pole Across Top (katsugi-bou, x=0..31, y=1..3) ---
    # Runs full 32px width across roof crest with brass suspension brackets & wrapped shoulder grips!
    for x in range(0, 32):
        if x in (0, 31):
            # Brass/gold pole-end ferrules (kanagu)
            c.set(x, 1, wood[2])
            c.set(x, 2, yel[4] if x == 0 else yel[3])
            c.set(x, 3, wood[1])
            continue
        # Wrapped white/straw shoulder pads at x=2..4 and x=27..29
        if x in (2, 3, 4, 27, 28, 29):
            c.set(x, 1, straw[3])
            c.set(x, 2, cream[6] if x < 10 else cream[5])
            c.set(x, 3, straw[2] if (x < 7 or x > 24) else wood[2])
            continue
        # Polished hinoki timber beam
        c.set(x, 1, wood[2] if x < 22 else wood[1])
        c.set(x, 2, cedar[6] if x < 18 else cedar[5])
        if x < 7 or x > 24:
            c.set(x, 3, wood[2] if x < 7 else wood[1])
        else:
            # Cast shadow of carrying pole onto woven roof at y=3..4
            c.set(x, 3, wood[3] if x < 18 else wood[2])
            if 8 <= x <= 23:
                c.set(x, 4, straw[2] if (x % 2 == 0) else cedar[3])

    # Ornate gold & black-iron roof suspension brackets clamping the pole (x=8..9 and x=21..22)
    for bx in (8, 21):
        c.set(bx, 1, kuro[2]);     c.set(bx + 1, 1, kuro[1])
        c.set(bx, 2, yel[5]);      c.set(bx + 1, 2, yel[3])
        c.set(bx, 3, yel[4]);      c.set(bx + 1, 3, kuro[1])
        c.set(bx, 4, kuro[2]);     c.set(bx + 1, 4, kuro[0])

    # --- Dark Urushi Lacquer Cabin Frame & Resting Skids (x=7..24, y=8..14) ---
    # Deep interior backing
    c.rect(7, 8, 24, 13, dw[0])

    # Left front lacquer post (x=7)
    c.vline(7, 8, 13, kuro[2])
    c.set(7, 9, kuro[4])  # glossy lacquer highlight

    # Front-right post (x=21) + 3/4 receding right lacquer end-wall (x=22..24)
    c.vline(21, 8, 13, kuro[2])
    for y in range(8, 13):
        c.set(22, y, dw[2] if y > 8 else dw[0])
        c.set(23, y, maple[2] if y in (9, 10, 11) else dw[1])  # lacquered vermilion inset panel
        c.set(24, y, kuro[0])

    # Red-Trimmed Side Curtains (uchimaku) & Rolled Bamboo Sudare Window (x=8..20, y=8..12)
    # Upper crimson silk valance at y=8 (x=8..20)
    for x in range(8, 21):
        c.set(x, 8, red[4] if (x < 15 and x % 2 == 0) else red[3])

    # Left draped red-trimmed curtain (x=8..10, y=9..12)
    for y in range(9, 13):
        c.set(8, y, red[4] if y < 12 else red[3])
        c.set(9, y, red[2] if y != 10 else yel[5])  # gold silk tie-back knot at y=10!
        c.set(10, y, maple[1] if y < 11 else dw[0])

    # Right draped red-trimmed curtain (x=18..20, y=9..12)
    for y in range(9, 13):
        c.set(18, y, maple[1] if y < 11 else dw[0])
        c.set(19, y, red[3] if y != 10 else yel[4])  # gold silk tie-back knot at y=10!
        c.set(20, y, red[2])

    # Rolled bamboo sudare blind across upper window (x=11..17, y=9) with red cord ties
    for x in range(11, 18):
        c.set(x, 9, red[3] if x in (12, 16) else (straw[5] if x % 2 == 0 else straw[4]))

    # Shaded cabin interior (x=11..17, y=10..12): indigo screen + plush seat cushion & armrest
    c.hline(11, 17, 10, navy[0])
    c.hline(11, 17, 11, navy[1])
    c.set(12, 11, cha[5]); c.set(13, 11, cha[4])  # lacquered interior armrest
    # Plush cream & crimson floor zabuton peeking at y=12
    for x in range(11, 18):
        c.set(x, 12, cream[5] if x in (12, 13, 14) else (red[3] if x in (15, 16) else cream[3]))

    # Bottom lacquered base frame & resting feet (y=13..14)
    c.hline(7, 24, 13, kuro[2])
    c.set(7, 13, yel[4]); c.set(14, 13, yel[4]); c.set(21, 13, yel[3]); c.set(24, 13, kuro[0])
    # Grounded lacquer skids / feet (x=7..9 and x=20..23 at y=14)
    c.set(7, 14, kuro[1]); c.set(8, 14, kuro[2]); c.set(9, 14, kuro[0])
    c.set(20, 14, kuro[1]); c.set(21, 14, kuro[2]); c.set(22, 14, kuro[0]); c.set(23, 14, kuro[0])

    return c.save("se-ogv2-palanquin.png")


# =============================================================================
# 4. se-ogv2-pots.png (32x16, 2x1) - Cluster of 3 Glazed Edo Earthenware Jars
# =============================================================================
def gen_pots() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    navy, blue, cw, white = R["navy"], R["blue"], R["coolwhite"], R["white"]
    aka, brick, cream, straw = R["aka"], R["brick"], R["cream"], R["straw"]
    moss, soil, stone, ink = R["moss"], R["soil"], R["stone"], R["ink"]

    # --- Grounded Contact Shadow (y=13..15, x=3..30) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(x <= 28))
    for x in range(4, 29):
        c.shadow(x, 15, inner=False)
    for y in range(11, 15):
        c.shadow(29, y, inner=(y >= 13))
        c.shadow(30, y, inner=False)

    # -------------------------------------------------------------------------
    # Jar 1 (Left, Tallest: x=2..13, y=1..14)
    # Warm Amber-Brown Glazed Kame WITH Fitted 3/4 Cedar Wooden Lid
    # -------------------------------------------------------------------------
    jar1_spans = {
        4: (3, 12),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (3, 12),
        12: (3, 12),
        13: (4, 11),
    }
    for y, (xl, xr) in jar1_spans.items():
        for x in range(xl, xr + 1):
            if y == 13:
                # Unglazed stoneware foot-ring
                c.set(x, y, soil[3] if x < 8 else (soil[1] if x < 10 else dw[0]))
                continue
            if x == xl:
                c.set(x, y, cha[3] if y <= 9 else cha[1])
                continue
            if x == xr:
                c.set(x, y, cha[0] if y <= 10 else dw[0])
                continue
            if y == 4:
                # Shadow right below overhanging cedar lid
                c.set(x, y, cha[2] if x < 8 else cha[1])
                continue

            # 3D spherical amber-brown ceramic glaze shading
            nx = x - xl  # 1..10
            if nx <= 2:
                col = cha[6] if y in (6, 7) else cha[5]
            elif nx <= 5:
                col = cha[5] if y <= 8 else cha[4]
            elif nx <= 7:
                col = cha[4] if y <= 7 else cha[3]
            elif nx <= 9:
                col = cha[2] if y <= 9 else cha[1]
            else:
                col = cha[1]
            c.set(x, y, col)

    # Glossy ceramic specular highlight + kiln ash-glaze overpour drip on Jar 1 shoulder!
    c.set(4, 6, cream[6]); c.set(5, 6, cha[7]); c.set(4, 7, cha[7])
    c.set(7, 5, straw[4]); c.set(8, 5, moss[4]); c.set(8, 6, moss[3]); c.set(7, 6, straw[3])

    # Fitted 3/4 Cedar Wooden Lid (ki-buta, x=3..12, y=1..3)
    c.hline(5, 10, 1, wood[3])
    for x in range(4, 12):
        c.set(x, 2, cedar[6] if x < 8 else (cedar[5] if x < 11 else wood[2]))
    for x in range(3, 13):
        if x == 3:
            c.set(x, 3, wood[3])
        elif x == 12:
            c.set(x, 3, wood[1])
        else:
            c.set(x, 3, cedar[5] if x < 9 else cedar[4])
    # Raised cedar lid handle batten (zan) across center (x=5..10, y=1..2)
    c.hline(5, 9, 1, cedar[6])
    c.set(10, 1, wood[3])
    c.hline(5, 9, 2, wood[4])  # handle front edge
    c.set(5, 2, cedar[6])

    # -------------------------------------------------------------------------
    # Jar 2 (Center, Medium: x=11..22, y=3..14)
    # Deep Indigo (Namako/Ruri) Glazed Kame SHOWING DARK INTERIOR RIM
    # -------------------------------------------------------------------------
    jar2_spans = {
        6: (12, 21),
        7: (11, 22),
        8: (11, 22),
        9: (11, 22),
        10: (11, 22),
        11: (11, 22),
        12: (12, 21),
        13: (12, 21),
        14: (13, 20),
    }
    for y, (xl, xr) in jar2_spans.items():
        for x in range(xl, xr + 1):
            if y == 14:
                c.set(x, y, stone[2] if x < 17 else navy[0])
                continue
            if x == xl:
                # Crisp dark separation against Jar 1 on left
                c.set(x, y, navy[1] if y in (7, 8, 9) else navy[0])
                continue
            if x == xr:
                c.set(x, y, navy[0])
                continue

            nx = x - xl  # 1..10
            if nx <= 2:
                col = blue[4] if y <= 10 else navy[3]
            elif nx <= 5:
                col = blue[3] if y <= 9 else navy[3]
            elif nx <= 7:
                col = navy[2]
            else:
                col = navy[1]
            c.set(x, y, col)

    # 3/4 Open Rolled Ceramic Mouth & Deep Dark Interior Rim (x=12..21, y=3..6)
    # Back ceramic rim (y=3, x=13..20)
    c.set(13, 3, navy[2]); c.set(14, 3, blue[4]); c.set(15, 3, blue[4])
    c.set(16, 3, navy[4]); c.set(17, 3, navy[3]); c.set(18, 3, navy[3])
    c.set(19, 3, navy[2]); c.set(20, 3, navy[1])
    # Side lip walls + DEEP DARK INTERIOR CAVITY (y=4..5)
    for y in (4, 5):
        c.set(12, y, navy[2] if y == 4 else blue[4])
        c.set(13, y, navy[3] if y == 4 else blue[5])
        # Dark interior rim & deep shadow!
        for ix in range(14, 20):
            c.set(ix, y, navy[0] if (ix == 14 and y == 4) else ink[0])
        c.set(20, y, navy[2])
        c.set(21, y, navy[0])
    # Thick rolled front glazed lip catching top-left sun (y=6, x=12..21)
    lip_row = [navy[1], blue[4], cw[5], blue[5], blue[4], navy[4], navy[3], navy[3], navy[2], navy[0]]
    for dx, col in enumerate(lip_row):
        c.set(12 + dx, 6, col)

    # Crisp white/sky-blue ceramic glaze specular highlight & namako mottle on Jar 2 belly
    c.set(13, 8, white[6]); c.set(14, 8, cw[4]); c.set(13, 9, blue[5])
    c.set(16, 8, blue[4]);  c.set(17, 9, navy[4])

    # -------------------------------------------------------------------------
    # Jar 3 (Right-Front, Compact Squat: x=21..29, y=6..14)
    # Warm Russet Bizen/Terracotta Glazed Crock with Straw Neck-Rope & Glazed Collar
    # -------------------------------------------------------------------------
    jar3_spans = {
        8: (22, 28),
        9: (21, 29),
        10: (21, 29),
        11: (21, 29),
        12: (21, 29),
        13: (22, 28),
        14: (23, 27),
    }
    for y, (xl, xr) in jar3_spans.items():
        for x in range(xl, xr + 1):
            if y == 14:
                c.set(x, y, soil[2] if x < 26 else aka[0])
                continue
            if x == xl:
                c.set(x, y, aka[1] if y >= 10 else aka[2])
                continue
            if x == xr:
                c.set(x, y, aka[0])
                continue
            if y == 8:
                # Braided straw neck-rope tied around Jar 3's neck!
                c.set(x, y, straw[5] if x < 25 else (straw[4] if x < 27 else straw[2]))
                continue

            nx = x - xl
            if nx <= 2:
                col = aka[6] if y <= 10 else aka[5]
            elif nx <= 4:
                col = aka[5] if y <= 10 else brick[4]
            elif nx <= 6:
                col = brick[3] if y <= 11 else aka[2]
            else:
                col = aka[1]
            c.set(x, y, col)

    # Rolled stoneware collar + dark narrow mouth on Jar 3 (x=22..28, y=6..7)
    c.set(23, 6, aka[3]); c.set(24, 6, cream[5]); c.set(25, 6, cream[4]); c.set(26, 6, aka[4]); c.set(27, 6, aka[1])
    c.set(22, 7, aka[3]); c.set(23, 7, cream[6]); c.set(24, 7, dw[0]);    c.set(25, 7, dw[0]);    c.set(26, 7, cream[4]); c.set(27, 7, aka[3]); c.set(28, 7, aka[1])

    # Specular glaze dot on Jar 3's plump upper-left curve
    c.set(23, 9, aka[7])
    c.set(23, 10, aka[6])

    return c.save("se-ogv2-pots.png")


# =============================================================================
# 5. se-ogv2-wall-plaster-v.png (16x16, 1x1) - N-S Seamless Edo Courtyard Wall
# =============================================================================
def gen_wall_plaster_v() -> Path:
    c = Canvas(16, 16)
    kaw = R["kawara"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    stone, wood, moss, ink = R["stone"], R["wood"], R["moss"], R["ink"]

    # 16px vertical span = 4 seamless 4px kawara tile courses (ry = y % 4: 0=step, 1..2=body, 3=lip)
    # Cross-section x=2..13 (centered wall & roof x=2..12 + grounded shadow x=13):
    #   x=2     : outer left material-tinted contour
    #   x=3     : narrow sunlit Edo white-plaster (shirakabe) reveal beneath left eave
    #   x=4..5  : left sunlit sloped kawara eave overhang (scalloped nokimarugawara at x=4)
    #   x=6..7  : central raised cylindrical ridge tiles (munegawara / kanmuri-gawara)
    #   x=8..9  : right shaded sloped kawara eave overhang (scalloped lip at x=9)
    #   x=10..11: narrow shaded white-plaster side reveal + stone base trim
    #   x=12    : outer right material-tinted contour
    #   x=13    : grounded cast shadow
    for y in range(16):
        ry = y % 4
        course = y // 4  # 0..3

        # x=2: Left outer contour (scallops subtly with eave tiles)
        c.set(2, y, kaw[1] if ry in (2, 3) else stone[1])

        # x=3: Narrow sunlit white lime-plaster side reveal (with cedar tie-beam accent at y=8)
        if y == 8:
            c.set(3, y, wood[3])
        elif ry == 0:
            c.set(3, y, cw[4])      # subtle eave-tile step shadow on plaster
        elif ry == 3:
            c.set(3, y, cream[6])   # warm sunlit plaster bounce
        else:
            c.set(3, y, white[6] if course != 2 else white[5])

        # x=4: Left scalloped round eave-end tiles (nokimarugawara)
        if ry == 0:
            c.set(4, y, kaw[2])
        elif ry == 1:
            c.set(4, y, kaw[5])
        elif ry == 2:
            c.set(4, y, kaw[6] if course != 1 else kaw[7])
        else:
            c.set(4, y, kaw[4])

        # x=5: Left sunlit sloped concave pan tiles (hiragawara)
        if ry == 0:
            c.set(5, y, kaw[3])
        elif ry == 1:
            c.set(5, y, kaw[6] if course in (0, 2) else kaw[5])
        elif ry == 2:
            c.set(5, y, moss[3] if (course == 2 and y == 10) else kaw[5])
        else:
            c.set(5, y, kaw[6])

        # x=6..7: Central raised cylindrical kawara ridge (munegawara)
        if ry == 0:
            # Transverse dark overlap seam between stacked ridge drums
            c.set(6, y, kaw[2])
            c.set(7, y, kaw[1])
        elif ry == 1:
            # Bright sunlit collar of ridge tile + white shikkui mortar bedding gleam
            c.set(6, y, white[5] if course in (0, 2) else kaw[7])
            c.set(7, y, kaw[5])
        elif ry == 2:
            # Sculpted rounded drum body
            c.set(6, y, kaw[7] if course != 3 else kaw[6])
            c.set(7, y, kaw[4])
        else:
            # Overlapping front lip of ridge drum (leads seamlessly into next ry=0!)
            c.set(6, y, kaw[6])
            c.set(7, y, kaw[5])

        # x=8: Right shaded sloped pan tiles
        if ry == 0:
            c.set(8, y, kaw[1])
        elif ry in (1, 2):
            c.set(8, y, kaw[3] if ry == 1 else kaw[4])
        else:
            c.set(8, y, kaw[3])

        # x=9: Right scalloped eave overhang lip
        if ry == 0:
            c.set(9, y, kaw[0])
        elif ry == 1:
            c.set(9, y, kaw[2])
        elif ry == 2:
            c.set(9, y, kaw[4] if course != 2 else kaw[3])
        else:
            c.set(9, y, kaw[2])

        # x=10..11: Right 3/4 white-plaster wall reveal + stone plinth seam under eave
        if y == 8:
            # Matching cedar horizontal wall tie (nuki)
            c.set(10, y, wood[2])
            c.set(11, y, wood[1])
        elif ry == 0:
            c.set(10, y, cw[2])     # cast shadow of tile joint under eave
            c.set(11, y, cw[3])
        else:
            c.set(10, y, white[5] if ry == 2 else cw[4])
            # Lower stone base edge reveal along x=11
            c.set(11, y, stone[3] if y in (3, 11) else white[3])

        # x=12: Crisp material-tinted dark wall outline
        c.set(12, y, kaw[0] if ry in (0, 3) else stone[0])

        # x=13: Grounded contact shadow (seamless y=0..15)
        c.set(13, y, ink[0] if ry in (1, 2, 3) else ink[1])

    return c.save("se-ogv2-wall-plaster-v.png")


# =============================================================================
# 6. se-ogv2-castle-wall-v.png (16x16, 1x1) - N-S Seamless Castle Rampart Wall
# =============================================================================
def gen_castle_wall_v() -> Path:
    c = Canvas(16, 16)
    ibu, kuro = R["ibushi"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    stone, flag, ink = R["stone"], R["flagstone"], R["ink"]

    # Wider, heavier samurai castle rampart wall (x=1..14, seamless N-S y=0..15):
    #   x=1     : outer west rampart contour
    #   x=2     : thick white shikkui castle parapet edge (+ subtle west gun-loop seam y=11..12)
    #   x=3..5  : wide heavy dark ibushi-kawara west slope (alternating roll & pan tiles)
    #   x=6..8  : heavy 3px stacked castle ridge (hakomune) with white mortar lacing
    #   x=9..10 : heavy dark ibushi-kawara east slope
    #   x=11..12: white plaster parapet reveal + subtle east gun-loop (sama) at y=5..7 + battered stone base
    #   x=13    : outer east rampart contour
    #   x=14    : grounded rampart contact shadow
    for y in range(16):
        ry = y % 4
        course = y // 4

        # x=1: West outer contour
        c.set(1, y, kuro[0] if y in (11, 12) else stone[0])

        # x=2: Thick white plaster west parapet coping (+ subtle gun-loop seam at y=11..12)
        if y == 11:
            c.set(2, y, kuro[1])    # recessed gun-loop slit
        elif y == 12:
            c.set(2, y, cw[2])      # bevelled embrasure sill
        elif y == 13:
            c.set(2, y, white[6])   # sunlit lower bevel lip below embrasure
        elif ry == 0:
            c.set(2, y, cw[4])
        else:
            c.set(2, y, white[6] if ry == 2 else white[5])

        # x=3..5: Heavy smoked ibushi-kawara west slope
        if ry == 0:
            c.set(3, y, kuro[1])
            c.set(4, y, ibu[2])
            c.set(5, y, ibu[2])
        elif ry == 1:
            c.set(3, y, ibu[5])     # round eave-end tile collar
            c.set(4, y, ibu[5] if course != 2 else ibu[4])
            c.set(5, y, ibu[4])
        elif ry == 2:
            c.set(3, y, ibu[6])     # sunlit round nokimarugawara crest
            c.set(4, y, ibu[4])     # concave pan trough
            c.set(5, y, ibu[5])     # roll-tile rib
        else:
            c.set(3, y, ibu[3])
            c.set(4, y, ibu[6] if course in (0, 2) else ibu[5])
            c.set(5, y, ibu[5])

        # x=6..8: Wide heavy boxed castle ridge (hakomune)
        if ry == 0:
            # Stacked ridge course step
            c.set(6, y, ibu[3])
            c.set(7, y, ibu[1])
            c.set(8, y, kuro[1])
        elif ry == 1:
            # Crisp white shikkui lime-mortar ridge lacing on sunlit edge + smoked cap
            c.set(6, y, white[5])
            c.set(7, y, ibu[6])
            c.set(8, y, ibu[3])
        elif ry == 2:
            c.set(6, y, ibu[7] if course != 1 else ibu[6])
            c.set(7, y, ibu[5])
            c.set(8, y, ibu[2])
        else:
            c.set(6, y, ibu[6])
            c.set(7, y, ibu[4])
            c.set(8, y, ibu[3])

        # x=9..10: Heavy dark ibushi-kawara east slope
        if ry == 0:
            c.set(9, y, kuro[1])
            c.set(10, y, kuro[0])
        elif ry == 1:
            c.set(9, y, ibu[2])
            c.set(10, y, kuro[2])
        elif ry == 2:
            c.set(9, y, ibu[3])
            c.set(10, y, ibu[4] if course != 3 else ibu[3])
        else:
            c.set(9, y, ibu[2])
            c.set(10, y, ibu[2])

        # x=11..12: East white plaster parapet + gun-loop embrasure (sama, y=5..7) + ishigaki base
        if y == 5:
            # Upper lintel shadow of gun-loop embrasure
            c.set(11, y, cw[1])
            c.set(12, y, cw[2])
        elif y in (6, 7):
            # Deep dark recessed gun-loop loophole slit (teppo-zama)!
            c.set(11, y, kuro[0])
            c.set(12, y, kuro[1] if y == 6 else cw[2])
        elif y == 8:
            # Bright sunlit bevelled plaster sill of gun-loop!
            c.set(11, y, white[6])
            c.set(12, y, white[4])
        elif ry == 0:
            c.set(11, y, cw[2])     # eave tile shadow
            c.set(12, y, flag[2])   # castle stone mortar joint
        else:
            c.set(11, y, white[5] if ry == 2 else cw[4])
            # Battered stone foundation edge (ishigaki) peeking below white parapet
            c.set(12, y, stone[4] if y in (2, 10, 14) else flag[3])

        # x=13: Crisp dark rampart right outline
        c.set(13, y, kuro[0] if (ry == 0 or y in (6, 7)) else stone[0])

        # x=14: Grounded rampart shadow (seamless y=0..15)
        c.set(14, y, ink[0] if ry != 0 else ink[1])

    return c.save("se-ogv2-castle-wall-v.png")


def main() -> None:
    outputs = [
        gen_boat(),
        gen_boat_cargo(),
        gen_palanquin(),
        gen_pots(),
        gen_wall_plaster_v(),
        gen_castle_wall_v(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
