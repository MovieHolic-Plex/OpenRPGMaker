#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b01_benches.

Generates 6 Gold-standard 3/4 top-down RPG urban street benches & bollard:
  1. mc-ogv2-prop-bench-a.png  (32x16, 2x1) - Tokyo park brushed aluminum & cast-iron bench
  2. mc-ogv2-prop-bench-b.png  (32x16, 2x1) - Urban teak/cedar & bronze-slate bench w/ center armrest
  3. mc-ogv2-prop-bench-c.png  (32x16, 2x1) - Minimalist concrete & chamfered cool-slate plaza bench
  4. mc-ogv2-prop-bench2-a.png (32x16, 2x1) - Bus-stop waiting bench (dark cedar & curved dark steel)
  5. mc-ogv2-prop-bench2-b.png (32x16, 2x1) - Bus-stop waiting bench (dark-green enamel & riveted slate)
  6. mc-ogv2-prop-bollard-a.png (16x16, 1x1) - Japanese stainless-steel bollard w/ yellow/white collar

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

    def shadow(self, x: int, y: int, level: int = 0) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            idx = max(0, min(2, level))
            self.px[x, y] = R["ink"][idx]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-bench-a.png (32x16, 2x1)
#    Tokyo/urban park slatted steel-and-wood bench (variant A: clean silver/
#    blue-gray brushed aluminum slats & curved cast-iron armrests/legs)
# =============================================================================
def gen_bench_a() -> Path:
    c = Canvas(32, 16)
    steel, tile, cw, white = R["steel"], R["tile"], R["coolwhite"], R["white"]
    kuro, ink = R["kuro"], R["ink"]

    # --- Cast-iron vertical backrest posts (left x=3..4, spine x=15..16, right x=27..28) ---
    for y in range(1, 7):
        c.set(3, y, steel[2] if y in (1, 4) else steel[1])
        c.set(4, y, steel[4] if y in (1, 4) else steel[3])
        c.set(15, y, steel[3] if y < 4 else steel[2])
        c.set(16, y, kuro[1] if y < 4 else kuro[0])
        c.set(27, y, steel[3] if y in (1, 4) else steel[2])
        c.set(28, y, kuro[1] if y == 1 else kuro[0])

    # --- Backrest Slat 1 (y=1..2, x=5..26): Brushed silver / blue-gray aluminum ---
    for x in range(5, 27):
        if x < 12:
            top_c = white[6] if x in (6, 7, 10) else cw[5]
            bot_c = tile[5] if x % 3 != 0 else steel[5]
        elif x < 20:
            top_c = cw[4] if x != 15 else steel[6]
            bot_c = tile[4] if x % 2 == 0 else steel[4]
        else:
            top_c = tile[6] if x < 24 else steel[4]
            bot_c = tile[3] if x < 25 else steel[2]
        c.set(x, 1, top_c)
        c.set(x, 2, bot_c)
    # Recessed dark shadow slot between slats (y=3)
    for x in range(5, 27):
        if x not in (15, 16):
            c.set(x, 3, kuro[1] if x < 15 else ink[0])

    # --- Backrest Slat 2 (y=4..5, x=5..26) ---
    for x in range(5, 27):
        if x < 12:
            top_c = cw[5] if x % 4 != 0 else steel[6]
            bot_c = tile[4] if x != 6 else steel[4]
        elif x < 20:
            top_c = tile[5] if x % 3 == 0 else steel[5]
            bot_c = steel[3] if x == 15 else tile[3]
        else:
            top_c = steel[4] if x < 24 else tile[4]
            bot_c = steel[2] if x < 25 else tile[2]
        c.set(x, 4, top_c)
        c.set(x, 5, bot_c)
    # Countersunk stainless fastener glints on backrest slats
    for rx in (6, 15, 25):
        c.set(rx, 2, cw[4] if rx < 20 else steel[4])
        c.set(rx, 5, steel[5] if rx < 20 else steel[3])

    # Recessed shadow gap between backrest and 3/4 seat (y=6)
    for x in range(4, 28):
        if x not in (15, 16):
            c.set(x, 6, ink[0] if x > 10 else kuro[1])

    # --- 3/4 Slatted Brushed-Aluminum Seat Plane (y=7..10, x=4..27) ---
    # Rear seat slat (y=7..8)
    for x in range(4, 28):
        if x == 4:
            c.set(x, 7, steel[4]); c.set(x, 8, kuro[1])
        elif x == 27:
            c.set(x, 7, steel[3]); c.set(x, 8, kuro[0])
        else:
            if x < 13:
                c.set(x, 7, cw[5] if x % 3 != 0 else tile[6])
                c.set(x, 8, tile[4] if x % 2 == 0 else steel[4])
            elif x < 21:
                c.set(x, 7, steel[6] if x != 15 else cw[4])
                c.set(x, 8, steel[3] if x == 15 else tile[3])
            else:
                c.set(x, 7, tile[5] if x < 25 else steel[4])
                c.set(x, 8, tile[2] if x < 25 else steel[2])

    # Front bullnose seat slat (y=9..10, brightest 3/4 top edge + rolled front face)
    for x in range(3, 29):
        if x in (3, 28):
            c.set(x, 9, steel[4] if x == 3 else steel[2])
            c.set(x, 10, steel[2] if x == 3 else kuro[0])
            continue
        if x < 14:
            c.set(x, 9, white[6] if x in (5, 6, 7, 9, 10) else cw[5])
            c.set(x, 10, tile[5] if x < 10 else steel[5])
        elif x < 22:
            c.set(x, 9, cw[5] if x < 18 else cw[4])
            c.set(x, 10, tile[4] if x != 15 else steel[4])
        else:
            c.set(x, 9, tile[6] if x < 25 else steel[5])
            c.set(x, 10, tile[3] if x < 26 else steel[2])
    # Subtle slat expansion/bolt ticks on seat
    for rx in (6, 15, 25):
        c.set(rx, 8, kuro[2])
        c.set(rx, 10, steel[3] if rx < 20 else tile[2])

    # --- Under-seat cast-iron apron stringer (y=11, x=3..28) ---
    for x in range(3, 29):
        if x in (14, 15):
            c.set(x, 11, steel[2])
        elif x == 16:
            c.set(x, 11, kuro[0])
        else:
            c.set(x, 11, kuro[2] if x < 14 else kuro[1])

    # --- Curved Cast-Iron Loop Armrests (left x=1..3, right x=28..30, y=4..11) ---
    # Left sweeping loop
    c.set(2, 4, steel[2]); c.set(3, 4, steel[4])
    c.set(1, 5, steel[2]); c.set(2, 5, steel[5]); c.set(3, 5, steel[3])
    c.set(1, 6, steel[1]); c.set(2, 6, steel[4]); c.set(3, 6, kuro[2])
    c.set(1, 7, steel[2]); c.set(2, 7, steel[5]); c.set(3, 7, steel[3])
    c.set(1, 8, steel[1]); c.set(2, 8, steel[3]); c.set(3, 8, kuro[1])
    c.set(2, 9, steel[2]); c.set(3, 9, steel[4])
    c.set(2, 10, steel[1]); c.set(3, 10, steel[3])
    c.set(2, 11, steel[1]); c.set(3, 11, steel[4]); c.set(4, 11, kuro[2])

    # Right sweeping loop
    c.set(28, 4, steel[3]); c.set(29, 4, kuro[1])
    c.set(28, 5, steel[4]); c.set(29, 5, steel[2]); c.set(30, 5, kuro[0])
    c.set(28, 6, steel[3]); c.set(29, 6, kuro[2]); c.set(30, 6, kuro[0])
    c.set(28, 7, steel[4]); c.set(29, 7, steel[2]); c.set(30, 7, kuro[0])
    c.set(28, 8, kuro[1]); c.set(29, 8, steel[2]); c.set(30, 8, kuro[0])
    c.set(28, 9, steel[3]); c.set(29, 9, kuro[1])
    c.set(28, 10, steel[2]); c.set(29, 10, kuro[0])
    c.set(27, 11, kuro[2]); c.set(28, 11, steel[3]); c.set(29, 11, kuro[0])

    # --- Cast-Iron Legs & Flanged Feet (y=12..14) ---
    # Left leg + rear leg peek
    c.set(2, 12, steel[1]); c.set(3, 12, steel[4]); c.set(4, 12, kuro[1]); c.set(5, 12, kuro[2])
    c.set(2, 13, steel[1]); c.set(3, 13, steel[3]); c.set(4, 13, kuro[1])
    c.set(1, 14, kuro[2]); c.set(2, 14, steel[3]); c.set(3, 14, steel[2]); c.set(4, 14, kuro[0])

    # Center support strut
    for y in range(12, 15):
        c.set(15, y, steel[2] if y < 14 else kuro[2])
        c.set(16, y, kuro[0])

    # Right leg + rear leg peek
    c.set(26, 12, kuro[1]); c.set(27, 12, kuro[1]); c.set(28, 12, steel[3]); c.set(29, 12, kuro[0])
    c.set(27, 13, kuro[1]); c.set(28, 13, steel[2]); c.set(29, 13, kuro[0])
    c.set(27, 14, kuro[1]); c.set(28, 14, steel[2]); c.set(29, 14, kuro[1]); c.set(30, 14, kuro[0])

    # --- Grounded Contact Shadows (bottom-right, binary opaque) ---
    for sx, sy, slv in [
        (5, 13, 0), (6, 13, 1),
        (4, 14, 0), (5, 14, 0), (6, 14, 2),
        (2, 15, 0), (3, 15, 0), (4, 15, 1), (5, 15, 2),
        (14, 14, 1), (17, 14, 1),
        (14, 15, 2), (15, 15, 0), (16, 15, 0), (17, 15, 1),
        (25, 13, 1), (26, 13, 0), (30, 13, 1),
        (25, 14, 2), (26, 14, 0), (31, 14, 2),
        (27, 15, 1), (28, 15, 0), (29, 15, 0), (30, 15, 1), (31, 15, 2),
    ]:
        c.shadow(sx, sy, slv)

    return c.save("mc-ogv2-prop-bench-a.png")


# =============================================================================
# 2. mc-ogv2-prop-bench-b.png (32x16, 2x1)
#    Urban park bench (variant B: warm teak/cedar wooden slats with dark
#    bronze/slate iron frame & center divider armrest, subtle plank grain)
# =============================================================================
def gen_bench_b() -> Path:
    c = Canvas(32, 16)
    cedar, fw, wood = R["cedar"], R["floorwood"], R["wood"]
    ibushi, cha, straw, kuro, ink = R["ibushi"], R["cha"], R["straw"], R["kuro"], R["ink"]

    # --- Dark bronze-slate vertical uprights & finials (x=3..4, x=15..16, x=27..28) ---
    for y in range(1, 7):
        c.set(3, y, ibushi[2] if y > 1 else straw[3])
        c.set(4, y, ibushi[4] if y in (1, 4) else ibushi[2])
        c.set(15, y, ibushi[3] if y > 1 else straw[3])
        c.set(16, y, cha[0] if y > 1 else ibushi[1])
        c.set(27, y, ibushi[3] if y in (1, 4) else ibushi[2])
        c.set(28, y, ibushi[0] if y > 1 else straw[2])

    # --- Backrest Slat 1 (y=1..2, x=5..26): Warm Teak / Cedar Plank ---
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 15:
            top_c = cedar[6] if x in (6, 7, 10, 11) else cedar[5]
            bot_c = fw[4] if x % 3 != 0 else cedar[3]
        else:
            top_c = cedar[5] if x < 21 else cedar[4]
            bot_c = fw[3] if x < 23 else wood[3]
        c.set(x, 1, top_c)
        c.set(x, 2, bot_c)

    # Gap row y=3
    for x in range(5, 27):
        if x not in (15, 16):
            c.set(x, 3, wood[1] if x < 15 else wood[0])

    # --- Backrest Slat 2 (y=4..5, x=5..26): Warm Teak / Cedar Plank w/ grain ---
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 15:
            top_c = cedar[5] if x % 4 != 0 else fw[5]
            bot_c = wood[4] if x % 3 == 0 else fw[3]
        else:
            top_c = cedar[4] if x < 22 else fw[3]
            bot_c = wood[3] if x < 23 else wood[2]
        c.set(x, 4, top_c)
        c.set(x, 5, bot_c)

    # Warm bronze carriage bolts on backrest planks
    for bx in (6, 25):
        c.set(bx, 2, straw[3] if bx < 16 else straw[2])
        c.set(bx, 5, straw[3] if bx < 16 else straw[2])

    # Recessed gap between backrest and seat (y=6)
    for x in range(4, 28):
        if x not in (15, 16):
            c.set(x, 6, wood[1] if x < 14 else ink[0])

    # --- 3/4 Slatted Teak/Cedar Seat (y=7..10, x=4..27) ---
    for x in range(4, 28):
        if x in (15, 16):
            continue
        # Cast shadow just right of the center divider armrest (x=17)
        if x == 17:
            c.set(x, 7, cedar[3])
            c.set(x, 8, wood[2])
            c.set(x, 9, cedar[4])
            c.set(x, 10, wood[2])
            continue
        if x < 15:
            c.set(x, 7, cedar[6] if x in (6, 7, 8, 11, 12) else cedar[5])
            c.set(x, 8, fw[3] if x % 3 == 0 else wood[4])
            c.set(x, 9, cedar[6] if x < 13 else cedar[5])
            c.set(x, 10, fw[4] if x % 4 != 0 else cedar[4])
        else:
            c.set(x, 7, cedar[5] if x < 22 else cedar[4])
            c.set(x, 8, wood[3] if x < 24 else wood[2])
            c.set(x, 9, cedar[5] if x < 24 else fw[4])
            c.set(x, 10, fw[3] if x < 23 else wood[3])

    # Seat edge end-grain caps (x=4, 27)
    c.set(4, 7, ibushi[3]); c.set(4, 8, wood[2])
    c.set(27, 7, ibushi[2]); c.set(27, 8, wood[1])

    # --- Center Divider Armrest Loop (x=15..16, y=5..11) ---
    c.set(15, 5, straw[3]); c.set(16, 5, ibushi[2])
    c.set(15, 6, ibushi[5]); c.set(16, 6, ibushi[1])
    c.set(15, 7, ibushi[4]); c.set(16, 7, ibushi[1])
    c.set(15, 8, straw[3]); c.set(16, 8, cha[0])
    c.set(15, 9, ibushi[4]); c.set(16, 9, ibushi[1])
    c.set(15, 10, ibushi[3]); c.set(16, 10, cha[0])
    c.set(15, 11, ibushi[2]); c.set(16, 11, kuro[0])

    # --- Under-seat dark bronze/wood apron (y=11) ---
    for x in range(4, 28):
        if x not in (15, 16):
            c.set(x, 11, wood[2] if x in (6, 9, 12, 19, 23) else wood[1])

    # --- Outer Curved Bronze-Slate Armrests (left x=1..3, right x=28..30, y=4..11) ---
    c.set(2, 4, ibushi[2]); c.set(3, 4, ibushi[4])
    c.set(1, 5, ibushi[2]); c.set(2, 5, straw[3]); c.set(3, 5, ibushi[3])
    c.set(1, 6, ibushi[1]); c.set(2, 6, ibushi[4]); c.set(3, 6, cha[1])
    c.set(1, 7, ibushi[2]); c.set(2, 7, ibushi[4]); c.set(3, 7, ibushi[2])
    c.set(1, 8, cha[0]);    c.set(2, 8, ibushi[3]); c.set(3, 8, cha[1])
    c.set(2, 9, ibushi[2]); c.set(3, 9, ibushi[4])
    c.set(2, 10, ibushi[1]); c.set(3, 10, ibushi[3])
    c.set(2, 11, cha[0]);   c.set(3, 11, ibushi[3]); c.set(4, 11, ibushi[1])

    c.set(28, 4, ibushi[3]); c.set(29, 4, cha[0])
    c.set(28, 5, straw[2]);  c.set(29, 5, ibushi[2]); c.set(30, 5, ibushi[0])
    c.set(28, 6, ibushi[3]); c.set(29, 6, ibushi[1]); c.set(30, 6, kuro[0])
    c.set(28, 7, ibushi[3]); c.set(29, 7, ibushi[2]); c.set(30, 7, kuro[0])
    c.set(28, 8, cha[0]);    c.set(29, 8, ibushi[2]); c.set(30, 8, kuro[0])
    c.set(28, 9, ibushi[3]); c.set(29, 9, cha[0])
    c.set(28, 10, ibushi[2]); c.set(29, 10, kuro[0])
    c.set(27, 11, ibushi[1]); c.set(28, 11, ibushi[2]); c.set(29, 11, kuro[0])

    # --- Scrolled Wrought-Iron Legs (y=12..14) ---
    c.set(2, 12, ibushi[1]); c.set(3, 12, ibushi[3]); c.set(4, 12, cha[0]); c.set(5, 12, ibushi[1])
    c.set(2, 13, ibushi[1]); c.set(3, 13, ibushi[2]); c.set(4, 13, cha[0])
    c.set(1, 14, cha[0]);    c.set(2, 14, ibushi[3]); c.set(3, 14, ibushi[2]); c.set(4, 14, kuro[0])

    for y in range(12, 15):
        c.set(15, y, ibushi[2] if y < 14 else ibushi[1])
        c.set(16, y, kuro[0])

    c.set(26, 12, cha[0]); c.set(27, 12, ibushi[1]); c.set(28, 12, ibushi[3]); c.set(29, 12, kuro[0])
    c.set(27, 13, cha[0]); c.set(28, 13, ibushi[2]); c.set(29, 13, kuro[0])
    c.set(27, 14, cha[0]); c.set(28, 14, ibushi[2]); c.set(29, 14, ibushi[1]); c.set(30, 14, kuro[0])

    # --- Grounded Contact Shadows ---
    for sx, sy, slv in [
        (5, 13, 0), (6, 13, 1),
        (4, 14, 0), (5, 14, 0), (6, 14, 2),
        (2, 15, 0), (3, 15, 0), (4, 15, 1), (5, 15, 2),
        (14, 14, 1), (17, 14, 1),
        (14, 15, 2), (15, 15, 0), (16, 15, 0), (17, 15, 1),
        (25, 13, 1), (26, 13, 0), (30, 13, 1),
        (25, 14, 2), (26, 14, 0), (31, 14, 2),
        (27, 15, 1), (28, 15, 0), (29, 15, 0), (30, 15, 1), (31, 15, 2),
    ]:
        c.shadow(sx, sy, slv)

    return c.save("mc-ogv2-prop-bench-b.png")


# =============================================================================
# 3. mc-ogv2-prop-bench-c.png (32x16, 2x1)
#    Modern minimalist concrete & cool-slate bench (variant C: clean urban
#    plaza style with chamfered stone-slate top & recessed shadow base)
# =============================================================================
def gen_bench_c() -> Path:
    c = Canvas(32, 16)
    kawara, tile, steel, cw = R["kawara"], R["tile"], R["steel"], R["coolwhite"]
    conc, pave, tarmac, kuro = R["concrete"], R["pavement"], R["tarmac"], R["kuro"]

    # --- 3/4 Chamfered Stone-Slate Top Slab (y=4..9, x=2..29) ---
    # Back chamfer edge (y=4, x=3..28)
    for x in range(3, 29):
        if x in (11, 20):
            c.set(x, 4, kawara[2])
        elif x < 14:
            c.set(x, 4, kawara[4])
        elif x < 23:
            c.set(x, 4, kawara[3])
        else:
            c.set(x, 4, kawara[2])

    # Honed cool-slate top plane (y=5..7, x=2..29) split into 3 architectural slabs
    for y in range(5, 8):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, kawara[5] if y < 7 else kawara[6])
                continue
            if x == 29:
                c.set(x, y, kawara[2] if y == 5 else kawara[1])
                continue
            # Precision expansion joint grooves at x=11 and x=20
            if x in (11, 20):
                c.set(x, y, kawara[2] if y < 7 else kawara[3])
                continue
            if x in (12, 21) and y < 7:
                c.set(x, y, kawara[6] if x == 12 else kawara[5])
                continue
            # Sunlit top-left to cool shaded right slate sheen
            if x < 11:
                col = kawara[6] if ((x + y) % 4 != 0) else tile[5]
                if x in (4, 5) and y == 5:
                    col = kawara[7]
            elif x < 20:
                col = kawara[5] if ((x + y) % 3 != 0) else tile[4]
            else:
                col = kawara[4] if x < 26 else kawara[3]
                if (x + y) % 4 == 0:
                    col = tile[3]
            c.set(x, y, col)

    # Bright chamfered front-top slate bevel (y=8, x=2..29)
    for x in range(2, 30):
        if x == 2:
            c.set(x, 8, kawara[5])
        elif x == 29:
            c.set(x, 8, kawara[1])
        elif x in (11, 20):
            c.set(x, 8, kawara[3])
        elif x < 11:
            c.set(x, 8, cw[4] if x in (4, 5, 6, 7) else kawara[7])
        elif x < 20:
            c.set(x, 8, kawara[7] if x < 16 else kawara[6])
        else:
            c.set(x, 8, kawara[5] if x < 26 else kawara[4])

    # Slate slab vertical front fascia & drip shadow (y=9, x=2..29)
    for x in range(2, 30):
        if x == 2:
            c.set(x, 9, kawara[3])
        elif x == 29:
            c.set(x, 9, kuro[0])
        elif x in (11, 20):
            c.set(x, 9, kuro[1])
        elif x < 13:
            c.set(x, 9, kawara[3])
        elif x < 22:
            c.set(x, 9, kawara[2])
        else:
            c.set(x, 9, kawara[1])

    # --- Architectural Precast Concrete Body (y=10..12, x=2..29) ---
    for y in range(10, 13):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, conc[4] if y < 12 else conc[3])
                continue
            if x == 29:
                c.set(x, y, pave[0] if y == 12 else conc[0])
                continue
            if x in (11, 20):
                c.set(x, y, pave[2] if y < 12 else pave[1])
                continue
            if y == 10:
                # Subtle top shadow under overhanging slate drip edge, lit on left
                col = conc[5] if x < 11 else (conc[4] if x < 20 else conc[3])
            elif y == 11:
                col = conc[4] if x < 11 else (pave[4] if x < 20 else pave[3])
            else:
                col = pave[3] if x < 11 else (pave[2] if x < 22 else pave[1])
            c.set(x, y, col)

    # Formwork tie-cone holes (打ち放しコンクリート cones) on each concrete bay
    for cx in (6, 15, 25):
        c.set(cx, 11, pave[1])
        c.set(cx + 1, 11, conc[5] if cx < 20 else conc[4])

    # --- Recessed Shadow Kick-Plate Plinth Base (y=13..14, x=4..27) ---
    for x in range(4, 28):
        if x == 4:
            c.set(x, 13, tarmac[2]); c.set(x, 14, tarmac[1])
        elif x == 27:
            c.set(x, 13, kuro[0]); c.set(x, 14, kuro[0])
        elif x in (11, 20):
            c.set(x, 13, kuro[0]); c.set(x, 14, kuro[0])
        else:
            c.set(x, 13, tarmac[1] if x < 16 else tarmac[0])
            c.set(x, 14, kuro[1] if x < 14 else kuro[0])

    # --- Grounded Plaza Contact Shadow (bottom & right, y=8..15) ---
    for y in range(8, 15):
        c.shadow(30, y, 0 if y >= 11 else 1)
        if y >= 11:
            c.shadow(31, y, 2)
    # Shadow tucked under cantilevered left/right ends & front plinth
    c.shadow(3, 13, 0); c.shadow(28, 13, 0); c.shadow(29, 13, 0)
    c.shadow(3, 14, 1); c.shadow(28, 14, 0); c.shadow(29, 14, 0)
    for x in range(4, 31):
        lv = 0 if 5 <= x <= 28 else (1 if x in (4, 29) else 2)
        c.shadow(x, 15, lv)

    return c.save("mc-ogv2-prop-bench-c.png")


# =============================================================================
# 4. mc-ogv2-prop-bench2-a.png (32x16, 2x1)
#    Bus-stop waiting bench (variant A: dark cedar wood slats with clean
#    curved dark-steel backrest & armrests, 3/4 view)
# =============================================================================
def gen_bench2_a() -> Path:
    c = Canvas(32, 16)
    dw, wood, cha, cedar = R["darkwood"], R["wood"], R["cha"], R["cedar"]
    kuro, steel, ink = R["kuro"], R["steel"], R["ink"]

    # --- Curved Dark-Steel Tubular Backrest Outer Frame (x=3..28, y=1..6) ---
    # Top tubular dark-steel rail cap (y=1, x=4..27) with curved corner bends
    for x in range(4, 28):
        if x < 12:
            c.set(x, 1, steel[4] if x in (5, 6, 7) else kuro[4])
        elif x < 21:
            c.set(x, 1, kuro[3])
        else:
            c.set(x, 1, kuro[2] if x < 26 else kuro[1])
    # Rounded side frame tubes (x=3..4 and x=27..28, y=2..6) + center spine (x=15..16)
    for y in range(2, 7):
        c.set(3, y, kuro[2] if y < 5 else kuro[1])
        c.set(4, y, kuro[4] if y in (2, 4) else kuro[3])
        c.set(15, y, kuro[3] if y < 5 else kuro[2])
        c.set(16, y, kuro[1] if y < 5 else kuro[0])
        c.set(27, y, kuro[3] if y in (2, 4) else kuro[2])
        c.set(28, y, kuro[0])

    # --- Dark-Cedar Backrest Slat 1 (y=2..3, x=5..26) ---
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 14:
            top_c = cedar[4] if x in (6, 7, 10) else cha[5]
            bot_c = wood[4] if x % 3 != 0 else dw[4]
        elif x < 22:
            top_c = cha[4] if x % 2 == 0 else wood[5]
            bot_c = wood[3] if x % 3 != 0 else dw[3]
        else:
            top_c = wood[4] if x < 25 else cha[3]
            bot_c = dw[3] if x < 25 else dw[2]
        c.set(x, 2, top_c)
        c.set(x, 3, bot_c)

    # --- Dark-Cedar Backrest Slat 2 (y=4..5, x=5..26) ---
    # 1px dark groove on y=4 top-right / crisp sunlit cedar lip on y=4
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 14:
            top_c = cha[5] if x % 3 != 0 else wood[6]
            bot_c = dw[4] if x % 2 == 0 else wood[3]
        elif x < 22:
            top_c = wood[5] if x != 18 else cha[4]
            bot_c = dw[3] if x % 2 == 0 else dw[2]
        else:
            top_c = wood[4] if x < 25 else dw[4]
            bot_c = dw[2] if x < 25 else dw[1]
        c.set(x, 4, top_c)
        c.set(x, 5, bot_c)

    # Stainless carriage bolt heads on dark cedar backrest
    for bx in (6, 25):
        c.set(bx, 3, steel[4] if bx < 16 else steel[3])
        c.set(bx, 5, steel[4] if bx < 16 else steel[3])

    # Recessed gap above seat (y=6)
    for x in range(5, 27):
        if x not in (15, 16):
            c.set(x, 6, dw[0] if x > 12 else dw[1])

    # --- 3/4 Dark-Cedar Slatted Seat (y=7..10, x=3..28) ---
    for x in range(3, 29):
        if x == 3:
            c.set(x, 7, kuro[3]); c.set(x, 8, dw[2])
            c.set(x, 9, cha[4]);  c.set(x, 10, dw[3])
            continue
        if x == 28:
            c.set(x, 7, kuro[2]); c.set(x, 8, dw[1])
            c.set(x, 9, wood[3]); c.set(x, 10, dw[1])
            continue
        # Rear seat plank (y=7..8)
        if x < 14:
            c.set(x, 7, cha[6] if x in (5, 6, 9, 10) else cha[5])
            c.set(x, 8, dw[4] if x % 3 == 0 else wood[4])
        elif x < 22:
            c.set(x, 7, cha[5] if x != 16 else wood[5])
            c.set(x, 8, dw[3] if x % 2 == 0 else wood[3])
        else:
            c.set(x, 7, wood[5] if x < 26 else wood[4])
            c.set(x, 8, dw[2] if x < 26 else dw[1])

        # Front cantilevered dark-cedar seat plank (y=9..10)
        if x < 14:
            c.set(x, 9, cedar[5] if x in (5, 6, 7, 11) else cha[6])
            c.set(x, 10, wood[5] if x % 4 != 0 else cha[4])
        elif x < 22:
            c.set(x, 9, cha[6] if x < 18 else cha[5])
            c.set(x, 10, wood[4] if x != 16 else dw[4])
        else:
            c.set(x, 9, cha[5] if x < 26 else wood[5])
            c.set(x, 10, wood[3] if x < 26 else dw[2])

    # Stainless bolt glints on seat planks (aligned with inset transit pedestal legs x=6, 25)
    for bx in (6, 25):
        c.set(bx, 7, steel[5] if bx < 16 else steel[4])
        c.set(bx, 9, steel[5] if bx < 16 else steel[4])

    # --- Under-seat dark-steel channel beam (y=11, x=3..28) ---
    for x in range(3, 29):
        if x in (5, 6, 25, 26):
            c.set(x, 11, kuro[3] if x in (5, 25) else kuro[1])
        else:
            c.set(x, 11, kuro[2] if x < 15 else kuro[0])

    # --- Clean Curved Dark-Steel Tubular Armrests (left x=2..3, right x=28..29, y=5..10) ---
    c.set(2, 5, kuro[3]); c.set(3, 5, steel[4])
    c.set(2, 6, steel[4]); c.set(3, 6, kuro[2])
    c.set(2, 7, steel[4]); c.set(3, 7, kuro[3])
    c.set(2, 8, kuro[3]); c.set(3, 8, kuro[1])
    c.set(2, 9, kuro[2]); c.set(3, 9, kuro[4])
    c.set(2, 10, kuro[1]); c.set(3, 10, kuro[3])

    c.set(28, 5, kuro[3]); c.set(29, 5, kuro[1])
    c.set(28, 6, kuro[3]); c.set(29, 6, kuro[0])
    c.set(28, 7, kuro[4]); c.set(29, 7, kuro[1])
    c.set(28, 8, kuro[1]); c.set(29, 8, kuro[2])
    c.set(28, 9, kuro[3]); c.set(29, 9, kuro[0])
    c.set(28, 10, kuro[2]); c.set(29, 10, kuro[0])

    # --- Inset Bus-Stop Tubular Pedestal Legs & Bolted Base Plates (x=4..7, x=24..27, y=12..14) ---
    # Left pedestal leg
    c.set(5, 12, kuro[2]); c.set(6, 12, steel[3]); c.set(7, 12, kuro[0])
    c.set(5, 13, kuro[2]); c.set(6, 13, kuro[4]);  c.set(7, 13, kuro[0])
    c.set(4, 14, kuro[2]); c.set(5, 14, steel[4]); c.set(6, 14, kuro[3]); c.set(7, 14, kuro[1]); c.set(8, 14, kuro[0])

    # Right pedestal leg
    c.set(24, 12, kuro[1]); c.set(25, 12, kuro[3]); c.set(26, 12, kuro[0])
    c.set(24, 13, kuro[1]); c.set(25, 13, kuro[3]); c.set(26, 13, kuro[0])
    c.set(23, 14, kuro[1]); c.set(24, 14, steel[3]); c.set(25, 14, kuro[2]); c.set(26, 14, steel[3]); c.set(27, 14, kuro[0])

    # Horizontal tubular tie-bar tucked high under seat (y=12, x=8..23)
    for x in range(8, 24):
        c.set(x, 12, kuro[1] if x < 16 else kuro[0])

    # --- Grounded Contact Shadows ---
    for sx, sy, slv in [
        (8, 13, 1), (9, 14, 1), (10, 14, 2),
        (4, 15, 1), (5, 15, 0), (6, 15, 0), (7, 15, 0), (8, 15, 1), (9, 15, 2),
        (27, 13, 1), (28, 14, 0), (29, 14, 2),
        (23, 15, 2), (24, 15, 0), (25, 15, 0), (26, 15, 0), (27, 15, 0), (28, 15, 1), (29, 15, 2),
    ]:
        c.shadow(sx, sy, slv)

    return c.save("mc-ogv2-prop-bench2-a.png")


# =============================================================================
# 5. mc-ogv2-prop-bench2-b.png (32x16, 2x1)
#    Bus-stop waiting bench (variant B: urban dark-green/slate painted park
#    bench with riveted metal frame & specular top highlights)
# =============================================================================
def gen_bench2_b() -> Path:
    c = Canvas(32, 16)
    midori, fol, grn = R["midori"], R["foliage"], R["green"]
    kawara, steel, cw, kuro, ink = R["kawara"], R["steel"], R["coolwhite"], R["kuro"], R["ink"]

    # --- Riveted Slate-Metal Vertical Frame Straps (x=3..4, x=15..16, x=27..28) ---
    for y in range(1, 7):
        c.set(3, y, kawara[2] if y in (1, 4) else kawara[1])
        c.set(4, y, kawara[4] if y in (1, 4) else kawara[3])
        c.set(15, y, kawara[4] if y in (1, 4) else kawara[3])
        c.set(16, y, kawara[1] if y < 4 else kawara[0])
        c.set(27, y, kawara[3] if y in (1, 4) else kawara[2])
        c.set(28, y, kawara[0] if y > 1 else kawara[1])

    # --- Backrest Slat 1 (y=1..2, x=5..26): Glossy Dark-Green Enamel w/ Specular Top ---
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 13:
            top_c = midori[7] if x in (6, 7, 8, 10) else midori[6]
            bot_c = midori[3] if x % 3 != 0 else grn[2]
        elif x < 21:
            top_c = midori[6] if x < 18 else midori[5]
            bot_c = midori[2] if x % 2 == 0 else fol[2]
        else:
            top_c = midori[4] if x < 25 else midori[3]
            bot_c = midori[1] if x < 25 else grn[0]
        c.set(x, 1, top_c)
        c.set(x, 2, bot_c)

    # Gap row y=3
    for x in range(5, 27):
        if x not in (15, 16):
            c.set(x, 3, midori[0] if x < 15 else kuro[0])

    # --- Backrest Slat 2 (y=4..5, x=5..26): Dark-Green Enamel ---
    for x in range(5, 27):
        if x in (15, 16):
            continue
        if x < 13:
            top_c = midori[6] if x in (6, 7, 9, 11) else midori[5]
            bot_c = midori[2] if x % 2 == 0 else grn[1]
        elif x < 21:
            top_c = midori[5] if x < 18 else midori[4]
            bot_c = midori[2] if x == 17 else midori[1]
        else:
            top_c = midori[3] if x < 25 else midori[2]
            bot_c = midori[1] if x < 24 else midori[0]
        c.set(x, 4, top_c)
        c.set(x, 5, bot_c)

    # Bright silver steel rivets along vertical straps (x=4, 15, 27)
    for rx, rcol in [(4, cw[5]), (15, steel[6]), (27, steel[5])]:
        c.set(rx, 2, rcol)
        c.set(rx, 5, rcol)

    # Recessed shadow gap between backrest and seat (y=6)
    for x in range(4, 28):
        if x not in (15, 16):
            c.set(x, 6, midori[0] if x < 12 else ink[0])

    # --- 3/4 Dark-Green Painted Slatted Seat w/ Specular Enamel Glints (y=7..10, x=4..27) ---
    for x in range(4, 28):
        # Slate-metal riveted seat straps at x=4, 15, 27
        if x == 4:
            c.set(x, 7, kawara[5]); c.set(x, 8, kawara[3])
            c.set(x, 9, cw[5]);     c.set(x, 10, kawara[3])
            continue
        if x == 15:
            c.set(x, 7, kawara[4]); c.set(x, 8, kawara[2])
            c.set(x, 9, steel[6]);  c.set(x, 10, kawara[2])
            continue
        if x == 16:
            c.set(x, 7, midori[4]); c.set(x, 8, midori[1])
            c.set(x, 9, midori[5]); c.set(x, 10, midori[2])
            continue
        if x == 27:
            c.set(x, 7, kawara[4]); c.set(x, 8, kawara[2])
            c.set(x, 9, steel[5]);  c.set(x, 10, kawara[1])
            continue

        # Rear painted green slat (y=7..8)
        if x < 15:
            c.set(x, 7, midori[7] if x in (6, 7, 8) else midori[6])
            c.set(x, 8, midori[3] if x % 2 == 0 else grn[1])
        elif x < 22:
            c.set(x, 7, midori[5] if x < 20 else midori[4])
            c.set(x, 8, midori[2])
        else:
            c.set(x, 7, midori[4] if x < 25 else midori[3])
            c.set(x, 8, midori[1])

        # Front contoured green slat (y=9..10) with bright specular enamel top bar
        if x < 15:
            c.set(x, 9, cw[4] if x in (6, 7, 8, 9) else midori[7])
            c.set(x, 10, midori[4] if x < 11 else midori[3])
        elif x < 22:
            c.set(x, 9, midori[6] if x < 19 else midori[5])
            c.set(x, 10, midori[3] if x < 19 else midori[2])
        else:
            c.set(x, 9, midori[5] if x < 25 else midori[4])
            c.set(x, 10, midori[2] if x < 25 else midori[1])

    # --- Riveted Slate-Steel Under-Seat Apron (y=11, x=3..28) ---
    for x in range(3, 29):
        if x in (4, 15, 27):
            c.set(x, 11, steel[5] if x < 20 else steel[4])  # front apron rivets!
        elif x == 16:
            c.set(x, 11, kawara[0])
        else:
            c.set(x, 11, kawara[2] if x < 15 else kawara[1])

    # --- Angular Riveted Slate-Metal Armrests (left x=1..3, right x=28..30, y=5..11) ---
    c.set(1, 5, kawara[3]); c.set(2, 5, kawara[6]); c.set(3, 5, kawara[5])
    c.set(1, 6, kawara[2]); c.set(2, 6, cw[5]);     c.set(3, 6, kawara[2])  # armrest rivet
    c.set(1, 7, kawara[2]); c.set(2, 7, kawara[5]); c.set(3, 7, kawara[3])
    c.set(1, 8, kawara[1]); c.set(2, 8, kawara[3]); c.set(3, 8, kawara[1])
    c.set(2, 9, kawara[2]); c.set(3, 9, kawara[4])
    c.set(2, 10, kawara[1]); c.set(3, 10, kawara[3])
    c.set(2, 11, kawara[1]); c.set(3, 11, kawara[3])

    c.set(28, 5, kawara[4]); c.set(29, 5, kawara[5]); c.set(30, 5, kawara[1])
    c.set(28, 6, kawara[2]); c.set(29, 6, steel[5]);  c.set(30, 6, kawara[0])  # armrest rivet
    c.set(28, 7, kawara[4]); c.set(29, 7, kawara[3]); c.set(30, 7, kawara[0])
    c.set(28, 8, kawara[1]); c.set(29, 8, kawara[2]); c.set(30, 8, kuro[0])
    c.set(28, 9, kawara[3]); c.set(29, 9, kawara[1])
    c.set(28, 10, kawara[2]); c.set(29, 10, kuro[0])
    c.set(28, 11, kawara[2]); c.set(29, 11, kuro[0])

    # --- Riveted Slate-Steel Legs & Corner Gusset Brackets (y=12..14) ---
    # Left leg + gusset at x=5, y=12
    c.set(2, 12, kawara[1]); c.set(3, 12, kawara[4]); c.set(4, 12, kawara[2]); c.set(5, 12, kawara[3])
    c.set(2, 13, kawara[1]); c.set(3, 13, kawara[3]); c.set(4, 13, kawara[0])
    c.set(1, 14, kawara[1]); c.set(2, 14, steel[5]);  c.set(3, 14, kawara[3]); c.set(4, 14, kawara[0])

    # Center leg
    for y in range(12, 15):
        c.set(15, y, kawara[3] if y < 14 else steel[4])
        c.set(16, y, kuro[0])

    # Right leg + gusset at x=26, y=12
    c.set(26, 12, kawara[2]); c.set(27, 12, kawara[1]); c.set(28, 12, kawara[3]); c.set(29, 12, kuro[0])
    c.set(27, 13, kawara[0]); c.set(28, 13, kawara[2]); c.set(29, 13, kuro[0])
    c.set(27, 14, kawara[1]); c.set(28, 14, kawara[2]); c.set(29, 14, steel[4]);  c.set(30, 14, kuro[0])

    # --- Grounded Contact Shadows ---
    for sx, sy, slv in [
        (5, 13, 0), (6, 13, 1),
        (4, 14, 0), (5, 14, 0), (6, 14, 2),
        (2, 15, 0), (3, 15, 0), (4, 15, 1), (5, 15, 2),
        (14, 14, 1), (17, 14, 1),
        (14, 15, 2), (15, 15, 0), (16, 15, 0), (17, 15, 1),
        (25, 13, 1), (26, 13, 0), (30, 13, 1),
        (25, 14, 2), (26, 14, 0), (31, 14, 2),
        (27, 15, 1), (28, 15, 0), (29, 15, 0), (30, 15, 1), (31, 15, 2),
    ]:
        c.shadow(sx, sy, slv)

    return c.save("mc-ogv2-prop-bench2-b.png")


# =============================================================================
# 6. mc-ogv2-prop-bollard-a.png (16x16, 1x1)
#    Sleek Japanese stainless-steel sidewalk bollard with reflective
#    yellow/white safety collar band, domed specular cap, bolted flange base
# =============================================================================
def gen_bollard_a() -> Path:
    c = Canvas(16, 16)
    steel, tile, cw, white = R["steel"], R["tile"], R["coolwhite"], R["white"]
    yel, org, kuro = R["yellow"], R["orange"], R["kuro"]

    # --- 3/4 Domed Specular Stainless-Steel Cap (y=1..3, x=5..10) ---
    # y=1: Rounded dome crown (x=6..9)
    for dx, col in enumerate([steel[4], white[6], cw[5], steel[3]]):
        c.set(6 + dx, 1, col)
    # y=2: Sunlit 3/4 elliptical dome top plane (x=5..10)
    for dx, col in enumerate([steel[3], white[6], cw[5], steel[5], tile[4], steel[1]]):
        c.set(5 + dx, 2, col)
    # y=3: Lower dome bevel & specular rim (x=5..10)
    for dx, col in enumerate([steel[2], cw[5], steel[6], steel[4], steel[3], kuro[1]]):
        c.set(5 + dx, 3, col)

    # --- Machined Neck Groove Under Dome (y=4, x=5..10) ---
    for dx, col in enumerate([steel[1], steel[4], steel[3], steel[2], kuro[2], kuro[0]]):
        c.set(5 + dx, 4, col)

    # --- Retro-Reflective Yellow / White Safety Collar Band (y=5..6, x=5..10) ---
    # y=5: Crisp white/silver upper reflective prism tape
    for dx, col in enumerate([steel[2], white[6], white[6], cw[4], yel[5], yel[2]]):
        c.set(5 + dx, 5, col)
    # y=6: High-visibility safety amber-yellow lower reflective band
    for dx, col in enumerate([yel[2], yel[5], yel[5], yel[4], org[3], yel[0]]):
        c.set(5 + dx, 6, col)

    # --- Side Chain-Ring Lug Ears + Lower Collar Seam (y=7, x=4..11) ---
    c.set(4, 7, steel[3])  # left stainless chain-hook eyelet
    for dx, col in enumerate([steel[1], cw[4], steel[5], steel[3], steel[2], kuro[1]]):
        c.set(5 + dx, 7, col)
    c.set(11, 7, kuro[2])  # right stainless chain-hook eyelet

    # --- Brushed Stainless-Steel Cylindrical Shaft (y=8..11, x=5..10) ---
    shaft_rows = [
        (8,  [steel[2], white[6], steel[6], tile[5], steel[3], kuro[1]]),
        (9,  [steel[2], white[6], steel[5], tile[5], steel[2], kuro[1]]),
        (10, [steel[2], cw[5],    steel[5], tile[4], steel[2], kuro[1]]),
        (11, [steel[1], cw[5],    steel[4], steel[3], kuro[2], kuro[0]]),
    ]
    for sy, cols in shaft_rows:
        for dx, col in enumerate(cols):
            c.set(5 + dx, sy, col)

    # --- Bolted Circular Stainless Flange Base (y=12..14, x=4..11) ---
    # y=12: Upper elliptical flange bevel
    for dx, col in enumerate([steel[2], cw[4], steel[6], steel[5], steel[4], steel[3], steel[2], kuro[1]]):
        c.set(4 + dx, 12, col)
    # y=13: Flange deck with 3 raised hex anchor bolts (x=5, x=8, x=10)
    for dx, col in enumerate([steel[1], white[6], steel[4], steel[3], cw[5], steel[2], steel[4], kuro[0]]):
        c.set(4 + dx, 13, col)
    # y=14: Front circular flange lip (x=5..10)
    for dx, col in enumerate([steel[1], steel[3], steel[2], kuro[2], kuro[1], kuro[0]]):
        c.set(5 + dx, 14, col)

    # --- Grounded Sidewalk Contact Shadow (bottom-right, y=12..15) ---
    for sx, sy, slv in [
        (12, 12, 2),
        (12, 13, 0), (13, 13, 1),
        (4, 14, 1), (11, 14, 0), (12, 14, 0), (13, 14, 2),
        (5, 15, 1), (6, 15, 0), (7, 15, 0), (8, 15, 0), (9, 15, 0), (10, 15, 0), (11, 15, 1), (12, 15, 2),
    ]:
        c.shadow(sx, sy, slv)

    return c.save("mc-ogv2-prop-bollard-a.png")


def main() -> None:
    paths = [
        gen_bench_a(),
        gen_bench_b(),
        gen_bench_c(),
        gen_bench2_a(),
        gen_bench2_b(),
        gen_bollard_a(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
