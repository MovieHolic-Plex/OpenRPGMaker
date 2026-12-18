#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 34 (b34_sh).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city` neighborhood shops:
  1. jp-ogv2-in-sh-shutter-2.png     (32x16, 2x1) - Shop shutter floor sill (2-tile narrow storefront)
  2. jp-ogv2-in-sh-washer.png        (16x32, 1x2) - Compact barbershop back-room front-load washer
  3. jp-ogv2-in-sh-wrap-table.png    (32x16, 2x1) - Flower shop wooden wrapping workbench
  4. jp-ogv2-in-sh-shutter.png       (48x16, 3x1) - Shop shutter floor sill (3-tile wide storefront)
  5. jp-ogv2-in-sh-waiting-bench.png (32x32, 2x2) - Barbershop brown-vinyl & chrome waiting bench
  6. jp-ogv2-in-shoes-pair.png       (16x16, 1x1) - Pair of leather dress shoes removed on genkan tataki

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
# Shared Helper: Japanese Storefront Shutter Sill Plate (2-tile & 3-tile)
# =============================================================================
def _draw_shutter_sill(
    w: int,
    filename: str,
    screw_xs: list[int],
    latch_xs: list[int],
    seam_xs: list[int],
) -> Path:
    """Render a walkable galvanized/stainless steel shop shutter threshold sill (y=3..13)."""
    c = Canvas(w, 16)
    steel, ibushi, kuro = R["steel"], R["ibushi"], R["kuro"]
    cw, yel, pav = R["coolwhite"], R["yellow"], R["pavement"]

    x0, x1 = 1, w - 2  # leaves 1px side margin on left & right (with right contact shadow at w-1)

    # --- Subtle flush threshold contact shadow (bottom & right 1px lip) ---
    for x in range(x0 + 1, x1 + 1):
        c.shadow(x, 13, inner=(x < x1))
    for y in range(4, 13):
        c.shadow(x1 + 1, y, inner=(y < 11))

    # --- Main Stainless / Galvanized Sill Plate Body (x=x0..x1, y=3..12) ---
    for y in range(3, 13):
        for x in range(x0, x1 + 1):
            # Subtle central foot-traffic wear zone vs top-left metallic sheen
            mid_dist = abs(x - (w // 2))
            in_wear = mid_dist < (w // 5)
            lit_left = x < (w * 2 // 5)
            shd_right = x > (w * 3 // 4)

            if y == 3:
                # Top threshold mortar/rubber expansion joint edge
                c.set(x, y, ibushi[2] if lit_left else (kuro[1] if shd_right else ibushi[1]))
            elif y == 4:
                # Bright sunlit rear bevel of stainless sill plate
                if lit_left and (x + y) % 5 != 0:
                    col = cw[5] if x % 4 == 0 else steel[6]
                elif in_wear:
                    col = steel[5] if x % 2 == 0 else ibushi[5]
                elif shd_right:
                    col = steel[4]
                else:
                    col = steel[6] if x % 3 == 0 else steel[5]
                c.set(x, y, col)
            elif y == 5:
                # Upper flat strip (hosts top countersunk screws)
                if lit_left:
                    col = steel[5] if (x % 3 != 0) else steel[6]
                elif in_wear:
                    col = ibushi[4] if (x % 2 == 0) else steel[4]
                elif shd_right:
                    col = steel[3]
                else:
                    col = steel[4] if (x % 3 != 0) else steel[5]
                c.set(x, y, col)
            elif y == 6:
                # Groove 1 (deep shutter bottom-slat guide slot)
                c.set(x, y, kuro[1] if (not lit_left or x % 4 == 0) else steel[1])
            elif y == 7:
                # Crisp sunlit lower lip of Groove 1 (catches top-left light)
                if lit_left:
                    col = cw[5] if x % 5 == 0 else steel[6]
                elif shd_right:
                    col = steel[4]
                else:
                    col = steel[5] if not in_wear else ibushi[5]
                c.set(x, y, col)
            elif y == 8:
                # Center divider ridge between the two parallel grooves
                if lit_left:
                    col = steel[4] if x % 2 == 0 else ibushi[5]
                elif in_wear:
                    col = ibushi[3] if x % 2 == 0 else steel[3]
                elif shd_right:
                    col = steel[3] if x % 3 == 0 else ibushi[3]
                else:
                    col = steel[4]
                c.set(x, y, col)
            elif y == 9:
                # Groove 2 (parallel storm-seal / drainage channel)
                c.set(x, y, kuro[0] if shd_right else (kuro[1] if x % 3 != 0 else steel[1]))
            elif y == 10:
                # Lower flat strip (hosts bottom countersunk screws)
                if lit_left:
                    col = steel[5] if x % 2 == 0 else steel[4]
                elif in_wear:
                    col = ibushi[4] if x % 2 == 0 else steel[3]
                elif shd_right:
                    col = steel[3]
                else:
                    col = steel[4]
                c.set(x, y, col)
            elif y == 11:
                # Bevelled front anti-slip tread nosing (micro-ribbed texture)
                rib = (x % 2 == 0)
                if lit_left:
                    col = steel[4] if rib else steel[3]
                elif shd_right:
                    col = steel[2] if rib else ibushi[2]
                else:
                    col = steel[3] if rib else ibushi[3]
                c.set(x, y, col)
            else:  # y == 12
                # Crisp dark front steel edge stepping flush to shop floor
                c.set(x, y, steel[1] if x < w // 2 else kuro[1])

    # Subtle steel section expansion seams (for multi-bay wide sills)
    for sx in seam_xs:
        c.set(sx, 4, steel[3])
        c.set(sx, 5, steel[2])
        c.set(sx, 7, steel[3])
        c.set(sx, 8, steel[2])
        c.set(sx, 10, steel[2])
        c.set(sx, 11, steel[1])

    # Recessed stainless/dull-brass shutter drop-bolt keyhole sockets inside Groove 1 (y=6..7)
    for lx in latch_xs:
        c.set(lx - 1, 6, steel[3])
        c.set(lx, 6, kuro[0])
        c.set(lx + 1, 6, kuro[0])
        c.set(lx + 2, 6, steel[2])
        c.set(lx, 7, cw[5])
        c.set(lx + 1, 7, steel[4])

    # Countersunk anchor screw dots ("나사 점") on upper (y=5) and lower (y=10) flats
    for idx, scx in enumerate(screw_xs):
        # Upper row screw: dark countersunk dimple + 1px metallic rim glint
        c.set(scx, 5, steel[1] if idx >= len(screw_xs) - 1 else steel[2])
        if scx + 1 < x1 - 2:
            c.set(scx + 1, 5, cw[4] if scx < w // 2 else steel[5])
        # Lower row screw (slightly staggered or aligned cleanly)
        c.set(scx, 10, steel[1] if idx >= len(screw_xs) - 1 else steel[2])
        if scx - 1 > x0 + 2:
            c.set(scx - 1, 10, steel[5] if scx < w // 2 else steel[4])

    # --- Left & Right Cast-Steel Vertical Guide-Rail Base Shoes (x0..x0+2 and x1-2..x1) ---
    # Left guide shoe (x=1..3, y=3..12)
    c.rect(x0, 3, x0 + 2, 12, ibushi[2])
    c.vline(x0, 3, 12, kuro[2])
    c.hline(x0, x0 + 2, 3, kuro[1])
    c.hline(x0, x0 + 2, 4, steel[5])
    c.set(x0 + 1, 4, cw[5])  # top-left cast shoe highlight
    # U-shaped shutter guide pocket opening inward (y=6..9)
    c.rect(x0 + 1, 6, x0 + 2, 9, kuro[0])
    c.set(x0 + 1, 7, kuro[1])
    c.hline(x0 + 1, x0 + 2, 10, steel[4])
    c.set(x0 + 1, 5, steel[6])   # top anchor bolt
    c.set(x0 + 1, 11, steel[5])  # bottom anchor bolt
    c.hline(x0, x0 + 2, 12, kuro[1])

    # Right guide shoe (x=x1-2..x1, y=3..12)
    c.rect(x1 - 2, 3, x1, 12, ibushi[1])
    c.vline(x1, 3, 12, kuro[0])
    c.hline(x1 - 2, x1, 3, kuro[1])
    c.hline(x1 - 2, x1 - 1, 4, steel[4])
    # U-shaped shutter guide pocket opening inward (y=6..9)
    c.rect(x1 - 2, 6, x1 - 1, 9, kuro[0])
    c.set(x1 - 1, 7, kuro[1])
    c.hline(x1 - 2, x1 - 1, 10, steel[3])
    c.set(x1 - 1, 5, steel[5])   # top anchor bolt
    c.set(x1 - 1, 11, steel[4])  # bottom anchor bolt
    c.hline(x1 - 2, x1, 12, kuro[0])

    # Subtle diagonal brushed-steel specular glint across left-center plate
    glint_x = x0 + 5
    c.set(glint_x, 4, cw[5])
    c.set(glint_x + 1, 5, cw[4])
    c.set(glint_x + 3, 7, cw[5])
    c.set(glint_x + 4, 8, steel[5])

    return c.save(filename)


# =============================================================================
# 1. jp-ogv2-in-sh-shutter-2.png (32x16, 2x1) - 2-Tile Shop Shutter Sill
# =============================================================================
def gen_shutter_2() -> Path:
    return _draw_shutter_sill(
        w=32,
        filename="jp-ogv2-in-sh-shutter-2.png",
        screw_xs=[6, 12, 19, 25],
        latch_xs=[15],
        seam_xs=[],
    )


# =============================================================================
# 2. jp-ogv2-in-sh-washer.png (16x32, 1x2) - Compact Barbershop Washer
# =============================================================================
def gen_washer() -> Path:
    c = Canvas(16, 32)
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    glass, blue, navy = R["glass"], R["blue"], R["navy"]
    red, grn = R["red"], R["green"]

    # --- Ground Contact Shadow (bottom-right, y=29..30, x=2..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, inner=(x <= 13))
        if 3 <= x <= 14:
            c.shadow(x, 30, inner=(x <= 12))
    for y in range(8, 29):
        c.shadow(15, y, inner=(y >= 16))

    # --- Back Water-Inlet Fitting & Drain Hose Stub (y=4..5) ---
    c.set(4, 4, steel[2])
    c.set(5, 4, steel[5])   # cold-water brass/chrome coupling
    c.set(6, 4, blue[3])    # blue tap collar ring
    c.hline(10, 12, 4, steel[2])  # corrugated grey drain hose loop at rear-right
    c.set(11, 4, steel[4])

    # --- 3/4 Top Enameled Deck (x=1..14, y=5..11 -> 7px top plane ~30% of height) ---
    for y in range(5, 12):
        for x in range(1, 15):
            if y == 5 and x in (1, 14):
                continue
            if y == 5 or (y == 6 and x in (1, 14)):
                c.set(x, y, cw[1] if x < 10 else cw[0])
            elif x == 1:
                c.set(x, y, cw[2] if y < 10 else cw[1])
            elif x == 14:
                c.set(x, y, cw[0])
            elif y == 11:
                # Crisp sunlit front-top chamfered enamel edge
                c.set(x, y, white[6] if x < 11 else white[5])
            else:
                # Top-left lit white enamel with subtle recessed top cover seam
                if y == 6 and 3 <= x <= 12:
                    col = cw[3] if x > 8 else white[4]
                elif x + y < 13:
                    col = white[6]
                elif x > 11 and y > 8:
                    col = cw[3]
                else:
                    col = white[5] if (x + y) % 3 != 0 else cw[4]
                c.set(x, y, col)

    # Recessed soap/detergent dispenser lid seam on top-left (x=3..6, y=8..10)
    c.hline(3, 6, 8, cw[2])
    c.vline(6, 8, 10, cw[3])
    c.set(4, 9, white[6])
    c.set(5, 9, white[6])

    # --- Sky-Blue Control Fascia Strip ("위쪽에 하늘색 조작 띠", y=12..14, x=1..14) ---
    for y in range(12, 15):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, blue[2])
            elif x == 14:
                c.set(x, y, glass[1])
            elif y == 12:
                c.set(x, y, glass[6] if x < 9 else glass[5])
            elif y == 13:
                c.set(x, y, glass[5] if x < 9 else glass[4])
            else:  # y == 14 (crisp bottom seam of fascia)
                c.set(x, y, blue[3] if x < 9 else glass[3])

    # Control fascia details: left detergent pull, LEDs, right rotary program dial
    c.hline(2, 5, 13, white[6])   # white detergent drawer grip
    c.hline(2, 5, 14, glass[3])   # finger recess under drawer
    c.set(7, 13, red[4])          # power indicator LED
    c.set(8, 13, grn[4])          # wash-cycle LED
    c.set(9, 13, glass[2])        # mini cycle indicator window
    # Rotary dial on right (x=11..12, y=12..13)
    c.set(11, 12, white[6])
    c.set(12, 12, cw[4])
    c.set(11, 13, cw[3])
    c.set(12, 13, blue[2])

    # --- Front White Enamel Cabinet Body (y=15..28, x=1..14) ---
    for y in range(15, 29):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, cw[1] if y < 25 else steel[2])
            elif x == 14:
                c.set(x, y, steel[1] if y < 25 else kuro[1])
            elif y == 15:
                # Subtle shadow directly beneath control panel overhang
                c.set(x, y, cw[3] if x < 10 else cw[2])
            elif y >= 27:
                # Lower kickplate apron
                c.set(x, y, cw[2] if x < 9 else cw[1])
            else:
                # Curved subtle 3/4 shading across white front cabinet
                if x == 2:
                    col = white[6] if y < 23 else white[5]
                elif x <= 8:
                    col = white[5] if y < 24 else white[4]
                elif x <= 11:
                    col = white[4] if y < 24 else cw[3]
                else:
                    col = cw[3] if y < 23 else cw[2]
                c.set(x, y, col)

    # --- Round Front-Load Glass Door + Two Side Handles ("둥근 유리 문과 손잡이 둘") ---
    # Centered at (7.5, 20.5): 8x8 porthole ring spanning x=4..11, y=17..24
    for y in range(17, 25):
        for x in range(4, 12):
            dx = x - 7.5
            dy = y - 20.5
            d2 = dx * dx + dy * dy
            if d2 > 16.5:
                continue
            elif d2 >= 9.0:
                # Moulded silver/chrome outer bezel ring
                if dx + dy < -1.5:
                    col = white[6]
                elif dx + dy < 1.0:
                    col = steel[5]
                elif dx + dy < 3.0:
                    col = steel[3]
                else:
                    col = steel[2]
                c.set(x, y, col)
            elif d2 >= 5.2:
                # Dark inner rubber drum gasket rim
                c.set(x, y, glass[1] if dx + dy < 0 else kuro[1])
            else:
                # Convex tinted glass drum window + swirling suds/towel inside!
                if (x, y) in ((6, 19), (7, 19), (6, 20)):
                    col = glass[6] if (x, y) == (6, 19) else glass[5]  # bright glass reflection
                elif (x, y) in ((8, 21), (9, 21), (7, 22)):
                    col = white[5] if (x, y) == (8, 21) else glass[4]  # tumbling barber towel/suds
                elif dy < 0:
                    col = navy[2]
                else:
                    col = glass[2] if dx < 0 else glass[1]
                c.set(x, y, col)

    # Handle 1 (left chrome grip handle flanking drum bezel: x=2..3, y=20..21)
    c.set(2, 20, white[6]); c.set(3, 20, steel[3])
    c.set(2, 21, steel[5]); c.set(3, 21, steel[2])
    c.set(2, 22, cw[2])

    # Handle 2 (right ergonomic pull-latch handle: x=12..13, y=20..21)
    c.set(12, 20, steel[3]); c.set(13, 20, white[6])
    c.set(12, 21, kuro[2]);  c.set(13, 21, steel[4])  # dark finger pocket inside latch
    c.set(12, 22, cw[1]);    c.set(13, 22, cw[1])

    # --- Bottom Kickplate Seam, Lint-Filter Hatch & Twin Leveling Feet (y=26..29) ---
    c.hline(2, 13, 26, cw[2])
    # Recessed dark foot pockets left (x=2..4) & right (x=11..13) + drain filter hatch (x=7..9)
    c.rect(2, 27, 4, 28, steel[2])
    c.set(3, 28, kuro[1])
    c.rect(11, 27, 13, 28, steel[1])
    c.set(12, 28, kuro[0])
    # Tiny service filter flap outline in center-right
    c.rect(7, 27, 9, 28, cw[3])
    c.set(8, 27, cw[1])
    # Bottom cabinet rim & rubber anti-vibration feet at y=29
    c.hline(2, 13, 29, steel[1])
    c.hline(2, 4, 29, kuro[1])
    c.hline(11, 13, 29, kuro[0])

    return c.save("jp-ogv2-in-sh-washer.png")


# =============================================================================
# 3. jp-ogv2-in-sh-wrap-table.png (32x16, 2x1) - Flower Wrapping Workbench
# =============================================================================
def gen_wrap_table() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, pnk, steel, teal = R["cream"], R["pink"], R["steel"], R["teal"]
    fol, cw, kuro, yel = R["foliage"], R["coolwhite"], R["kuro"], R["yellow"]

    # --- Ground Contact Shadow (bottom & right) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(3, 15):
        c.shadow(30, y, inner=(y >= 8))

    # --- Under-Table Recessed Shadow & Corner/Center Timber Legs (y=8..14, x=1..29) ---
    c.rect(2, 12, 28, 14, dw[0])
    c.hline(4, 26, 14, R["ink"][0])

    # Left leg (x=1..3, y=8..14), Center stile (x=15, y=8..13), Right leg (x=27..29, y=8..14)
    c.vline(1, 8, 14, dw[1])
    c.vline(2, 8, 14, cedar[4])
    c.vline(3, 8, 14, wood[3])

    c.vline(15, 8, 13, wood[2])

    c.vline(27, 8, 14, wood[3])
    c.vline(28, 8, 14, wood[2])
    c.vline(29, 8, 14, dw[0])

    # Lower horizontal stretcher rail connecting legs in shadow (y=13)
    c.hline(4, 14, 13, dw[2])
    c.hline(16, 26, 13, dw[1])

    # --- Front Apron with Twin Florist Drawers ("앞은 서랍 선", y=8..12) ---
    # Deep shadow directly under overhanging tabletop lip (y=8)
    c.hline(2, 28, 8, dw[1])

    # Two wide drawers: Left (x=4..14, y=9..12) and Right (x=16..26, y=9..12)
    for dx0, dx1, hx in [(4, 14, 8), (16, 26, 20)]:
        # Crisp drawer outline seam ("서랍 선")
        c.rect(dx0, 9, dx1, 12, dw[1])
        # Planed warm wood drawer face (x=dx0+1..dx1-1, y=9..11)
        for py in range(9, 12):
            for px in range(dx0 + 1, dx1):
                if py == 9:
                    col = cedar[4] if px < 18 else cedar[3]
                elif py == 10:
                    col = wood[4] if (px % 3 != 0) else cedar[3]
                else:
                    col = wood[2] if px > 20 else wood[3]
                c.set(px, py, col)
        # Brushed brass/steel cup pull handle in center of each drawer
        c.set(hx, 10, yel[5])
        c.set(hx + 1, 10, yel[4])
        c.set(hx, 11, dw[0])
        c.set(hx + 1, 11, dw[0])

    # --- 3/4 Rich Oiled Keyaki/Walnut Workbench Top ("나무 윗면", x=1..29, y=1..7 -> 6px face) ---
    for y in range(1, 8):
        for x in range(1, 30):
            if y == 1 and x in (1, 29):
                continue
            if y == 1:
                c.set(x, y, dw[2] if x < 18 else dw[1])
            elif x == 1:
                c.set(x, y, wood[2] if y < 6 else wood[3])
            elif x == 29:
                c.set(x, y, dw[1])
            elif y == 7:
                # Sunlit chamfered front wood tabletop edge
                c.set(x, y, cedar[5] if x < 16 else (cedar[4] if x < 25 else wood[4]))
            else:
                # Rich oiled wood planks with grain & plank seam at y=4 (contrasts with kraft paper)
                if y == 4:
                    col = wood[3] if x < 18 else wood[2]
                elif x + y < 14:
                    col = wood[5] if (x % 4 != 0) else cedar[4]
                elif x > 23:
                    col = wood[3] if (x + y) % 2 == 0 else wood[4]
                else:
                    col = wood[4] if ((x * 2 + y) % 4 != 0) else cedar[3]
                c.set(x, y, col)

    # --- Prop 1 on Top: Sheet of Brown Kraft Wrapping Paper ("갈색 포장지 한 장", x=4..14, y=2..6) ---
    # Crisp cast shadow along right & bottom edge of paper sheet
    c.hline(5, 15, 6, dw[2])
    c.vline(15, 3, 6, wood[2])
    for py in range(2, 6):
        for px in range(4, 15):
            if py == 2 and px == 14:
                continue  # folded corner notch!
            if px == 4 or py == 2:
                col = cha[7] if px < 11 else cha[6]
            elif py == 5:
                col = cha[5] if px < 10 else cedar[4]
            else:
                col = cha[6] if ((px + py) % 3 != 0) else cream[4]
            c.set(px, py, col)
    # Dog-eared folded corner at top-right (x=13..14, y=2..3) + subtle fold crease & green stem snip
    c.set(13, 2, cream[5])
    c.set(13, 3, cha[5])
    c.set(14, 3, cha[4])
    c.hline(6, 11, 4, cedar[5])  # subtle wrapping fold line on kraft sheet
    c.set(7, 3, fol[4])          # tiny fresh green flower stem leaf resting on paper
    c.set(8, 3, fol[5])

    # --- Prop 2 on Top: Plump Pink Ribbon Spool ("분홍 리본 실패", x=17..21, y=2..6) ---
    # Trailing satin pink ribbon tail curling toward the kraft paper (x=15..17, y=5..6)
    c.set(15, 5, pnk[4])
    c.set(16, 5, pnk[3])
    c.set(16, 6, pnk[2])
    c.set(17, 6, wood[2])
    # Spool shadow on right/bottom
    c.hline(18, 22, 6, wood[2])
    c.vline(22, 3, 5, wood[2])
    # Cylindrical wound pink satin ribbon body (x=17..21, y=2..5)
    # Top wooden spool flange (x=18..20, y=2..3) with dark center spindle hole
    c.set(18, 2, cream[5]); c.set(19, 2, cream[6]); c.set(20, 2, cream[4])
    c.set(17, 3, pnk[4]);   c.set(18, 3, cream[4]); c.set(19, 3, dw[1]);    c.set(20, 3, cream[3]); c.set(21, 3, pnk[2])
    c.set(17, 4, pnk[5]);   c.set(18, 4, pnk[4]);   c.set(19, 4, pnk[3]);   c.set(20, 4, pnk[2]);   c.set(21, 4, pnk[1])
    c.set(18, 5, pnk[3]);   c.set(19, 5, pnk[2]);   c.set(20, 5, pnk[1])

    # --- Prop 3 on Top: Craft Cut Score Marks & Florist Scissors ("가위 자국", x=23..28, y=2..6) ---
    # Scored blade/scissor cut marks etched across the right cutting zone of the wood top
    c.set(22, 3, wood[2]); c.set(23, 4, wood[2]); c.set(24, 5, wood[2])
    c.set(23, 2, wood[3]); c.set(25, 6, wood[2]); c.set(27, 6, wood[2])
    # Open florist shears resting diagonally (steel blades left x=23..25, teal grip rings right x=26..27)
    c.set(23, 3, cw[5])      # upper open steel blade tip
    c.set(24, 3, steel[6])
    c.set(23, 5, steel[5])   # lower open steel blade tip
    c.set(24, 5, cw[4])
    c.set(25, 4, kuro[2])    # pivot screw
    # Classic florist green/teal finger-loop handles (x=26..27, y=2..3 and y=5..6)
    c.set(26, 2, teal[4]); c.set(27, 2, teal[3])
    c.set(26, 3, teal[2]); c.set(27, 3, dw[1])
    c.set(26, 5, teal[4]); c.set(27, 5, teal[2])
    c.set(27, 4, wood[2])

    return c.save("jp-ogv2-in-sh-wrap-table.png")


# =============================================================================
# 4. jp-ogv2-in-sh-shutter.png (48x16, 3x1) - 3-Tile Shop Shutter Sill
# =============================================================================
def gen_shutter_3() -> Path:
    return _draw_shutter_sill(
        w=48,
        filename="jp-ogv2-in-sh-shutter.png",
        screw_xs=[6, 13, 20, 27, 34, 41],
        latch_xs=[16, 31],
        seam_xs=[24],
    )


# =============================================================================
# 5. jp-ogv2-in-sh-waiting-bench.png (32x32, 2x2) - Barbershop Waiting Bench
# =============================================================================
def gen_waiting_bench() -> Path:
    c = Canvas(32, 32)
    cha, wood, cedar, dw = R["cha"], R["wood"], R["cedar"], R["darkwood"]
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]

    # --- Ground Contact Shadow (connecting rear & front chrome legs, bottom-right weighted) ---
    # Rear legs shadow line (y=26..27, x=6..28) + under-bench soft floor shadow
    for y in range(26, 31):
        for x in range(4, 30):
            if y == 26 and (x < 6 or x > 27):
                continue
            if y == 30 and not (4 <= x <= 8 or 25 <= x <= 29):
                continue
            inner = (y in (27, 28) and 5 <= x <= 28) or (y == 29 and (4 <= x <= 7 or 26 <= x <= 28))
            c.shadow(x, y, inner=inner)

    # --- Recessed Rear Chrome Legs & Side Stretchers (3/4 spatial depth, y=22..26) ---
    # Rear-left chrome leg (x=7..8, y=23..26) & Rear-right chrome leg (x=23..24, y=23..26)
    for rx in (7, 23):
        for y in range(23, 26):
            c.set(rx, y, steel[4])
            c.set(rx + 1, y, steel[1])
        c.set(rx, 26, kuro[1])
        c.set(rx + 1, 26, kuro[0])

    # Chrome horizontal under-frame tie stretcher (y=25, x=6..26)
    for x in range(6, 27):
        c.set(x, 25, steel[4] if x < 16 else steel[3])

    # --- Vertical Chrome Spine Uprights Bridging Seat & Backrest (y=13..16) ---
    for sx in (6, 24):
        for y in range(13, 16):
            c.set(sx, y, white[6] if sx == 6 else cw[4])
            c.set(sx + 1, y, steel[2])

    # --- Plush Brown Vinyl Backrest ("갈색 비닐 등받이", x=2..29, y=5..13) ---
    for y in range(5, 14):
        for x in range(2, 30):
            # Rounded top & bottom bolster corners
            if (y in (5, 13)) and (x in (2, 29)):
                continue
            # Material-tinted dark leather outline
            if y == 5 or (y == 6 and x in (2, 29)):
                c.set(x, y, dw[2] if x < 18 else dw[1])
            elif y == 13:
                c.set(x, y, dw[0] if x > 15 else dw[1])
            elif x == 2:
                c.set(x, y, dw[2] if y < 10 else dw[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif x in (15, 16):
                # Deep central cushion seam dividing the 2-seat bench
                c.set(x, y, dw[1] if x == 15 else cha[3])
            elif y == 6:
                # 3/4 Top bolster plane catching warm overhead barbershop light!
                if 4 <= x <= 11 or 18 <= x <= 23:
                    col = cha[7] if x % 3 == 0 else cha[6]
                elif x > 25:
                    col = cha[4]
                else:
                    col = cha[5]
                c.set(x, y, col)
            elif y == 7:
                # Rounded front-top vinyl crest of backrest
                col = cha[5] if x < 20 else cha[4]
                c.set(x, y, col)
            elif y == 12:
                # Shaded lower curve of backrest cushion
                c.set(x, y, cha[2] if x < 20 else cha[1])
            else:
                # Cushioned vertical brown vinyl face (y=8..11) with subtle horizontal pleat at y=10
                if y == 10:
                    col = cha[2] if x > 18 else cha[3]
                elif x < 12:
                    col = cha[4] if y == 8 else cha[3]
                elif x < 22:
                    col = cha[3]
                else:
                    col = cha[2]
                c.set(x, y, col)

    # Subtle retro vertical rib seams & soft vinyl button-tuft creases on both seat backs (y=8..11)
    for bx in (6, 11, 20, 25):
        c.set(bx, 9, cha[1])          # soft 1px leather button dimple
        c.set(bx - 1, 8, cha[5])      # upper-left leather pull highlight
        c.set(bx + 1, 10, cha[4])     # diagonal soft pillow crease highlight

    # --- Cushioned Brown Vinyl Seat ("방석", x=2..29, y=15..22) ---
    for y in range(15, 23):
        for x in range(2, 30):
            if y == 15 and x in (2, 29):
                continue
            if y == 15:
                # Rear edge of seat cushion tucked beneath backrest
                c.set(x, y, dw[1])
            elif x == 2:
                c.set(x, y, dw[2] if y < 20 else dw[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif y == 22:
                # Sleek dark steel/chrome under-seat frame rail
                c.set(x, y, steel[2] if x < 18 else kuro[1])
            elif x in (15, 16) and y <= 21:
                # Matching 2-seat center cushion seam
                if y == 19:
                    c.set(x, y, cha[3] if x == 15 else cha[5])
                else:
                    c.set(x, y, dw[1] if x == 15 else (cha[3] if y < 20 else cha[2]))
            elif y <= 18:
                # 3/4 Horizontal Sitting Plane (y=16..18) with soft sitting contour & vinyl sheen
                in_dimple = (y == 17 and (5 <= x <= 12 or 19 <= x <= 26))
                if in_dimple:
                    col = cha[3] if x > 16 else wood[4]
                elif x + y < 26:
                    col = cha[5] if (x % 4 != 0) else cha[6]
                elif x > 24:
                    col = cha[3]
                else:
                    col = cha[4]
                c.set(x, y, col)
            elif y == 19:
                # Crisp stitched vinyl welt/piping along the front bullnose edge!
                c.set(x, y, cha[6] if x < 15 else (cha[5] if x < 25 else cha[4]))
            elif y == 20:
                # Plump rounded front vertical face of seat cushion (upper half)
                c.set(x, y, cha[3] if x < 18 else cha[2])
            else:  # y == 21
                # Lower shaded roll of front vinyl bolster
                c.set(x, y, cha[1] if x < 20 else dw[1])

    # Chrome corner bracket glints on under-seat steel frame rail (y=22)
    for gx in (4, 5, 26, 27):
        c.set(gx, 22, steel[5] if gx in (4, 26) else steel[3])

    # --- Foreground Gleaming Tubular Chrome Legs ("크롬 다리", y=23..29) ---
    # Front-left leg (x=4..5, y=23..29) & Front-right leg (x=26..27, y=23..29)
    for lx in (4, 26):
        for y in range(23, 29):
            # Mirror-chrome vertical highlight + dark core reflection
            c.set(lx, y, white[6] if y < 27 else cw[5])
            c.set(lx + 1, y, steel[3] if y % 2 == 0 else steel[2])
        # Flared chrome collar & non-slip black rubber floor glide at y=28..29
        c.set(lx - 1, 29, kuro[2])
        c.set(lx, 29, steel[5])
        c.set(lx + 1, 29, kuro[1])
        c.set(lx + 2, 29, kuro[0])

    return c.save("jp-ogv2-in-sh-waiting-bench.png")


# =============================================================================
# 6. jp-ogv2-in-shoes-pair.png (16x16, 1x1) - Pair of Leather Shoes on Tataki
# =============================================================================
def gen_shoes_pair() -> Path:
    """Pair of polished leather dress shoes neatly removed facing EAST (matching legacy)."""
    c = Canvas(16, 16)
    dw, cha, cedar, wood = R["darkwood"], R["cha"], R["cedar"], R["wood"]
    cream, kuro = R["cream"], R["kuro"]

    # --- Shoe 1 (Left foot shoe, background/upper row: x=2..12, y=2..7, toe pointing EAST) ---
    # Flush ground shadow under upper shoe
    for sx in range(3, 13):
        c.shadow(sx, 7, inner=(sx <= 11))

    # Heel & ankle collar (x=2..6, y=2..5)
    c.hline(3, 6, 2, dw[1])
    c.set(2, 3, dw[1]); c.set(3, 3, dw[0]); c.set(4, 3, dw[0]); c.set(5, 3, cedar[4]); c.set(6, 3, dw[2])
    c.set(2, 4, dw[2]); c.set(3, 4, cha[2]); c.set(4, 4, cha[3]); c.set(5, 4, cha[3]); c.set(6, 4, cha[4])
    c.set(2, 5, dw[1]); c.set(3, 5, dw[2]); c.set(4, 5, cha[2]); c.set(5, 5, cha[2]); c.set(6, 5, cha[3])

    # Laced instep & polished rounded toe box pointing east (x=7..11, y=3..5)
    c.set(7, 3, cream[4])  # crisp lace tie glint
    c.set(8, 3, dw[2])
    c.set(7, 4, cha[3]); c.set(8, 4, cha[4]); c.set(9, 4, cha[5]); c.set(10, 4, cha[3]); c.set(11, 4, dw[1])
    c.set(7, 5, cha[2]); c.set(8, 5, cha[3]); c.set(9, 5, cha[3]); c.set(10, 5, cha[2]); c.set(11, 5, dw[2])

    # Stacked dark heel block + warm stitched leather welt (y=6, x=2..11)
    c.set(2, 6, kuro[0]); c.set(3, 6, kuro[1]); c.set(4, 6, dw[0])
    c.set(5, 6, wood[3]); c.set(6, 6, cedar[4]); c.set(7, 6, cedar[4])
    c.set(8, 6, cedar[5]); c.set(9, 6, cedar[4]); c.set(10, 6, cedar[3]); c.set(11, 6, dw[1])

    # --- Shoe 2 (Right foot shoe, foreground staggered forward-right: x=3..13, y=8..14) ---
    # Flush ground contact shadow under foreground shoe (y=14, x=4..14 + right toe shadow)
    for sx in range(4, 15):
        c.shadow(sx, 14, inner=(sx <= 13))
    c.shadow(14, 12, inner=False)
    c.shadow(14, 13, inner=True)

    # Heel counter & warm tan-lined ankle collar (x=3..7, y=8..12)
    c.hline(4, 7, 8, dw[1])
    c.set(3, 9, dw[1]);  c.set(4, 9, dw[0]);  c.set(5, 9, dw[0]);  c.set(6, 9, cedar[5]); c.set(7, 9, dw[2])
    c.set(3, 10, dw[2]); c.set(4, 10, cha[3]); c.set(5, 10, cha[4]); c.set(6, 10, cha[4]); c.set(7, 10, cha[5])
    c.set(3, 11, dw[2]); c.set(4, 11, cha[2]); c.set(5, 11, cha[3]); c.set(6, 11, cha[3]); c.set(7, 11, cha[4])
    c.set(3, 12, dw[1]); c.set(4, 12, dw[2]);  c.set(5, 12, cha[1]); c.set(6, 12, cha[2]); c.set(7, 12, cha[3])

    # Laced vamp & glossy rounded toe cap pointing east (x=8..13, y=9..12)
    c.set(8, 9, dw[2])
    c.set(8, 10, cream[5])  # bright oxford lace eyelet glint
    c.set(9, 10, cha[4]); c.set(10, 10, cha[5]); c.set(11, 10, dw[2])
    c.set(8, 11, cha[4]); c.set(9, 11, cha[5]); c.set(10, 11, cha[6]); c.set(11, 11, cha[5]); c.set(12, 11, cha[3]); c.set(13, 11, dw[1])
    c.set(8, 12, cha[3]); c.set(9, 12, cha[3]); c.set(10, 12, cha[4]); c.set(11, 12, cha[3]); c.set(12, 12, cha[2]); c.set(13, 12, dw[2])

    # Distinct stacked heel (x=3..5) + arch gap (x=6) + warm stitched leather welt sole (x=7..13) at y=13
    c.set(3, 13, kuro[0]); c.set(4, 13, kuro[1]); c.set(5, 13, dw[0])
    c.set(6, 13, R["ink"][0])  # realistic instep arch recess between heel and sole!
    c.set(7, 13, wood[4]); c.set(8, 13, cedar[5]); c.set(9, 13, cedar[5])
    c.set(10, 13, cedar[6]); c.set(11, 13, cedar[5]); c.set(12, 13, cedar[4]); c.set(13, 13, dw[1])

    return c.save("jp-ogv2-in-shoes-pair.png")


def main() -> None:
    generated = [
        gen_shutter_2(),
        gen_washer(),
        gen_wrap_table(),
        gen_shutter_3(),
        gen_waiting_bench(),
        gen_shoes_pair(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
