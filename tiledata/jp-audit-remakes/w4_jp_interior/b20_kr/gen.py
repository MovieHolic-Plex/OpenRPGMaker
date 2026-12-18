#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 20 (`b20_kr`).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`
(Japanese karaoke / manga-cafe / net-cafe & changing room):
  1. jp-ogv2-in-kr-reclining-seat.png (16x32, 1x2) - Black leather reclining chair (north-facing)
  2. jp-ogv2-in-kr-speaker-hang.png   (16x32, 1x2) - Ceiling-corner wall-mounted karaoke speaker
  3. jp-ogv2-in-kr-booth.png          (16x48, 1x3) - Net-cafe private booth (south door, horizontally tileable)
  4. jp-ogv2-in-kr-booth-n.png        (16x48, 1x3) - Net-cafe private booth (north door, closed south back)
  5. jp-ogv2-in-kr-screen.png         (48x32, 3x2) - Widescreen karaoke wall display with purple bloom
  6. jp-ogv2-in-laundry-basket.png    (16x16, 1x1) - Woven rattan laundry basket with peeking towels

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
# 1. jp-ogv2-in-kr-reclining-seat.png (16x32, 1x2) - North-Facing Leather Recliner
# =============================================================================
def gen_reclining_seat() -> Path:
    c = Canvas(16, 32)
    kuro, steel, cha = R["kuro"], R["steel"], R["cha"]
    ibushi, asphalt, ink = R["ibushi"], R["asphalt"], R["ink"]

    # --- Ground contact shadow under & bottom-right of round swivel pedestal ---
    for y in range(28, 32):
        for x in range(3, 14):
            if y == 31 and (x < 5 or x > 12):
                continue
            if y == 28 and (x < 4 or x > 12):
                continue
            c.shadow(x, y, inner=(y <= 30 and 4 <= x <= 11))

    # --- Heavy Round Swivel Pedestal Base (y=26..30, x=3..12) ---
    # Back rim of circular steel/matte-black base
    c.hline(5, 10, 26, kuro[1])
    c.set(6, 26, steel[3]); c.set(7, 26, steel[2])
    # Elliptical 3/4 disc top surface (y=27..28, x=3..12) with radial metallic sheen
    disc_y27 = [kuro[1], steel[4], steel[5], kuro[5], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]
    disc_y28 = [kuro[1], kuro[4], steel[5], kuro[6], kuro[4], steel[3], kuro[3], kuro[2], kuro[1], kuro[0]]
    for dx, col in enumerate(disc_y27):
        c.set(3 + dx, 27, col)
    for dx, col in enumerate(disc_y28):
        c.set(3 + dx, 28, col)
    # Front bevel lip & bottom outline of round pedestal (y=29..30)
    c.hline(3, 12, 29, kuro[1])
    c.set(4, 29, kuro[3]); c.set(5, 29, steel[4]); c.set(6, 29, kuro[3]); c.set(12, 29, kuro[0])
    c.hline(4, 11, 30, kuro[0])

    # Central hydraulic gas-lift cylinder column (x=7..8, y=24..27)
    c.set(6, 25, kuro[1]); c.set(9, 25, kuro[0])
    for y in range(24, 28):
        c.set(7, y, steel[5] if y < 27 else steel[4])
        c.set(8, y, steel[2] if y < 27 else kuro[2])

    # --- Molded Under-Seat Bucket & Right-Side Recline Lever (y=22..24, x=3..13) ---
    c.hline(3, 12, 22, kuro[2])
    c.set(3, 22, kuro[1]); c.set(12, 22, kuro[0])
    c.hline(3, 12, 23, kuro[1])
    c.set(4, 23, cha[2]); c.set(11, 23, cha[1]); c.set(12, 23, kuro[0])
    c.hline(4, 11, 24, kuro[0])
    # Brushed steel recliner lever sticking out right side
    c.set(12, 23, steel[3]); c.set(13, 23, steel[6]); c.set(13, 24, kuro[0])

    # --- Forward-Peeking Seat Cushion & Footrest Edge on North Side (y=10..12) ---
    # Hints of the front leather seat bolsters facing the north PC desk
    c.set(2, 10, kuro[2]); c.set(3, 10, kuro[4])
    c.set(12, 10, kuro[3]); c.set(13, 10, kuro[1])
    c.set(2, 11, kuro[3]); c.set(13, 11, kuro[2])

    # --- Plush Padded Armrests with Clear 3/4 Top Faces (left x=0..2, right x=13..15, y=12..21) ---
    # Left armrest (sunlit top-left leather pad y=12..18 + walnut/steel lower bracket y=19..21)
    c.set(1, 12, kuro[2]); c.set(2, 12, kuro[5])
    for y in range(13, 19):
        c.set(0, y, kuro[1] if y < 17 else kuro[0])
        c.set(1, y, kuro[5] if y < 16 else kuro[4])
        c.set(2, y, kuro[4] if y < 17 else kuro[3])
    # Front-to-rear leather seam roll & mahogany wood accent support
    c.set(0, 19, kuro[0]); c.set(1, 19, cha[4]); c.set(2, 19, cha[3])
    c.set(0, 20, kuro[0]); c.set(1, 20, cha[2]); c.set(2, 20, kuro[2])
    c.set(1, 21, kuro[0]); c.set(2, 21, kuro[1])

    # Right armrest (slightly shaded 3/4 top leather pad y=12..18 + lower bracket y=19..21)
    c.set(13, 12, kuro[4]); c.set(14, 12, kuro[1])
    for y in range(13, 19):
        c.set(13, y, kuro[4] if y < 15 else kuro[3])
        c.set(14, y, kuro[3] if y < 16 else kuro[2])
        c.set(15, y, kuro[0])
    c.set(13, 19, cha[3]); c.set(14, 19, cha[2]); c.set(15, 19, kuro[0])
    c.set(13, 20, kuro[1]); c.set(14, 20, cha[1]); c.set(15, 20, kuro[0])
    c.set(13, 21, kuro[1]); c.set(14, 21, kuro[0])

    # --- Tall Reclining Quilted Backrest Seen from Behind in 3/4 (x=2..13, y=9..21) ---
    # Rounded shoulder crown (y=9, x=3..12)
    c.hline(3, 12, 9, kuro[2])
    c.set(3, 9, kuro[1]); c.set(4, 9, kuro[5]); c.set(5, 9, kuro[5])
    c.set(6, 9, kuro[4]); c.set(7, 9, kuro[4]); c.set(12, 9, kuro[0])

    # Outer molded shell & warm stitched mahogany piping along x=2..3 and x=12..13
    for y in range(10, 22):
        c.set(2, y, kuro[1] if y < 16 else kuro[0])
        c.set(3, y, cha[3] if y in (11, 12, 15, 16, 19) else kuro[3])
        c.set(12, y, cha[2] if y in (11, 15, 19) else kuro[2])
        c.set(13, y, kuro[0])

    # 3 plump horizontal tufted leather lumbar/back bolsters across x=4..11:
    #   Tier 1: y=10..13, Tier 2: y=14..17, Tier 3: y=18..21
    tiers = [(10, 13), (14, 17), (18, 21)]
    for t_idx, (y0, y1) in enumerate(tiers):
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(4, 12):
                # Left-to-right cylindrical leather shading
                lit = 1 if x <= 6 else (0 if x <= 9 else -1)
                if dy == 0:
                    # Sunlit upper roll of quilted leather cushion
                    col = kuro[5] if (lit > 0 and t_idx < 2) else (kuro[4] if lit >= 0 else kuro[3])
                elif dy == 1:
                    col = ibushi[4] if (x in (5, 6) and t_idx == 0) else (kuro[4] if lit > 0 else (kuro[3] if lit == 0 else kuro[2]))
                elif dy == 2:
                    col = kuro[3] if lit > 0 else (asphalt[2] if lit == 0 else kuro[1])
                else:
                    # Deep stitched leather tuck crease between cushions
                    col = kuro[1] if (x in (4, 5) and y != 21) else kuro[0]
                c.set(x, y, col)
        # Subtle tufted dimple accents at x=6 and x=9
        c.set(6, y0 + 2, kuro[1]); c.set(6, y0 + 1, kuro[5] if t_idx < 2 else kuro[4])
        c.set(9, y0 + 2, kuro[0]); c.set(9, y0 + 1, kuro[3])

    # --- Plush Padded Headrest Pillow & Chrome Neck Posts (x=3..12, y=2..8) ---
    # Neck seam & twin chrome headrest posts at y=8
    c.hline(4, 11, 8, ink[0])
    c.set(5, 8, steel[5]); c.set(6, 8, steel[2])
    c.set(9, 8, steel[4]); c.set(10, 8, steel[1])

    # Rounded top edge of leather headrest (y=2, x=4..11)
    c.hline(4, 11, 2, kuro[1])
    c.set(5, 2, kuro[3]); c.set(6, 2, kuro[3]); c.set(11, 2, kuro[0])

    # Broad 3/4 top leather crown of headrest (y=3..4, x=3..12)
    c.set(3, 3, kuro[2]); c.set(12, 3, kuro[0])
    for x in range(4, 12):
        c.set(x, 3, kuro[6] if x in (5, 6) else (kuro[5] if x < 9 else kuro[4]))
    c.set(3, 4, kuro[2]); c.set(12, 4, kuro[0])
    for x in range(4, 12):
        c.set(x, 4, kuro[5] if x < 7 else (kuro[4] if x < 10 else kuro[3]))

    # Plump vertical rear pillow face with stitched side ears (y=5..7, x=3..12)
    for y in range(5, 8):
        c.set(3, y, kuro[1])
        c.set(4, y, kuro[4] if y < 7 else kuro[3])  # left side ear bolster
        c.set(11, y, kuro[2] if y < 7 else kuro[1])  # right side ear bolster
        c.set(12, y, kuro[0])
        for x in range(5, 11):
            if y == 7:
                c.set(x, y, kuro[2] if x < 8 else kuro[1])
            else:
                c.set(x, y, kuro[4] if (x < 7 and y == 5) else (kuro[3] if x < 9 else kuro[2]))

    return c.save("jp-ogv2-in-kr-reclining-seat.png")


# =============================================================================
# 2. jp-ogv2-in-kr-speaker-hang.png (16x32, 1x2) - Hanging Wall-Corner Speaker
# =============================================================================
def gen_speaker_hang() -> Path:
    c = Canvas(16, 32)
    kuro, steel, asphalt = R["kuro"], R["steel"], R["asphalt"]
    blue, glass, yel = R["blue"], R["glass"], R["yellow"]
    ink, pink = R["ink"], R["pink"]

    # NOTE: Strictly occupies upper wall y=1..23 (y=24..31 kept 100% transparent
    # so the hanging speaker clearly mounts near the ceiling without touching the floor).

    # --- Subtle Flush Wall Drop-Shadow (purple-tinted karaoke room wall shadow) ---
    for y in range(6, 21):
        c.set(14, y, ink[1] if y < 18 else ink[0])
    c.hline(4, 13, 21, pink[0])
    c.set(3, 21, ink[1]); c.set(13, 21, ink[0])

    # --- Ceiling / Upper-Wall Mounting Flange & Swivel Stem (y=1..4, x=5..10) ---
    c.hline(5, 10, 1, steel[2])
    c.set(5, 1, steel[4]); c.set(6, 1, steel[5]); c.set(9, 1, steel[3]); c.set(10, 1, kuro[1])
    c.hline(6, 9, 2, kuro[1])
    c.set(7, 2, steel[5]); c.set(8, 2, steel[3])
    for y in (3, 4):
        c.set(6, y, kuro[1])
        c.set(7, y, steel[5] if y == 3 else steel[4])
        c.set(8, y, steel[2])
        c.set(9, y, kuro[0])

    # --- 3/4 Downward-Tilted Top Cabinet Plane (y=4..8, x=2..13) ---
    # Back top edge (y=4, x=3..12)
    c.hline(3, 12, 4, kuro[2])
    c.set(7, 4, steel[4]); c.set(8, 4, steel[2]); c.set(12, 4, kuro[0])

    # Slanted top enclosure deck (y=5..7, x=2..13) with molded corner bumpers
    for y in range(5, 8):
        for x in range(2, 14):
            if x == 2:
                col = kuro[3] if y == 5 else kuro[2]
            elif x == 13:
                col = kuro[0]
            elif (x in (3, 12)) and (y in (5, 7)):
                # Molded corner bumper hardware
                col = steel[4] if x == 3 else kuro[2]
            else:
                col = kuro[5] if (x + y < 12) else (kuro[4] if x < 10 else kuro[3])
            c.set(x, y, col)
    # Swivel yoke bolt resting on top center (x=7..8, y=5)
    c.set(7, 5, steel[6]); c.set(8, 5, steel[3])

    # Crisp sunlit front-top cabinet bevel lip at y=8
    c.hline(2, 13, 8, kuro[5])
    c.set(2, 8, steel[4]); c.set(11, 8, kuro[4]); c.set(12, 8, kuro[3]); c.set(13, 8, kuro[0])

    # --- Tilted Front Baffle Face with Tweeter, LED & Woofer (y=9..20, x=2..13) ---
    for y in range(9, 20):
        c.set(2, y, kuro[2] if y < 16 else kuro[1])
        c.set(3, y, kuro[3] if y < 15 else kuro[2])
        c.set(12, y, kuro[1])
        c.set(13, y, kuro[0])
        for x in range(4, 12):
            c.set(x, y, asphalt[1] if ((x + y) % 3 == 0 and y < 14) else kuro[1])

    # Acoustic bass-reflex slot & bottom cabinet rim (y=19..20)
    c.hline(5, 6, 19, ink[0]); c.hline(9, 10, 19, ink[0])
    c.hline(2, 13, 20, kuro[0])
    c.set(2, 20, kuro[1]); c.set(3, 20, kuro[2])

    # 1) Upper Tweeter Waveguide Circle (x=5..8, y=10..12)
    tweeter_px = [
        (5, 10, steel[4]), (6, 10, kuro[5]),  (7, 10, kuro[4]),  (8, 10, kuro[2]),
        (5, 11, kuro[5]),  (6, 11, steel[6]), (7, 11, kuro[2]),  (8, 11, kuro[2]),
        (5, 12, kuro[3]),  (6, 12, kuro[2]),  (7, 12, kuro[3]),  (8, 12, kuro[1]),
    ]
    for tx, ty, tc in tweeter_px:
        c.set(tx, ty, tc)

    # Glowing Karaoke Blue Power LED + Brass Studio Badge on upper-right baffle
    c.set(9, 10, blue[3]); c.set(10, 10, glass[6]); c.set(10, 11, blue[4])
    c.set(10, 12, yel[4]); c.set(11, 12, yel[2])

    # 2) Large Lower Woofer Cone & Rubber Surround Ring (x=4..11, y=13..19, center ~7.5, 16)
    for y in range(13, 20):
        for x in range(4, 12):
            dx = x - 7.5
            dy = y - 16.0
            d2 = dx * dx + dy * dy
            if d2 > 13.0:
                continue
            elif d2 >= 7.2:
                # Raised rubber surround ring with top-left specular arc
                if dx + dy < -1.5:
                    col = steel[4] if (x == 5 and y == 14) else kuro[5]
                elif dx + dy < 1.2:
                    col = kuro[4]
                else:
                    col = kuro[3] if dy < 2.2 else kuro[2]
                c.set(x, y, col)
            elif d2 >= 2.0:
                # Concave ribbed paper speaker cone (shaded upper-left cavity, softly lit lower-right inner wall)
                if dx + dy < -0.5:
                    col = ink[0]
                elif dx + dy > 1.2:
                    col = asphalt[2]
                else:
                    col = kuro[0]
                c.set(x, y, col)
            else:
                # Convex center dust cap with crisp specular highlight
                if x == 7 and y == 15:
                    col = steel[6]
                elif x == 8 and y == 15:
                    col = kuro[5]
                elif x == 7 and y == 16:
                    col = kuro[4]
                else:
                    col = kuro[2]
                c.set(x, y, col)

    # --- Lower Wall-Bracket Support Arm (`밑에 브래킷 팔`, y=21..23, x=5..10) ---
    # Angled steel U-bracket arm extending down-back into the wall plate
    c.set(6, 21, steel[4]); c.set(7, 21, steel[5]); c.set(8, 21, steel[3]); c.set(9, 21, kuro[1])
    c.set(5, 22, ink[1]);   c.set(6, 22, kuro[2]);  c.set(7, 22, steel[4]); c.set(8, 22, steel[2]); c.set(9, 22, kuro[0]); c.set(10, 22, ink[0])
    c.set(6, 23, kuro[1]);  c.set(7, 23, steel[3]); c.set(8, 23, kuro[2]);  c.set(9, 23, kuro[0])

    return c.save("jp-ogv2-in-kr-speaker-hang.png")


# =============================================================================
# 3. jp-ogv2-in-kr-booth.png (16x48, 1x3) - Net-Cafe Private Booth (South Door)
# =============================================================================
def gen_kr_booth_south() -> Path:
    c = Canvas(16, 48)
    kawara, tile, steel, kuro = R["kawara"], R["tile"], R["steel"], R["kuro"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    glass, blue, teal = R["glass"], R["blue"], R["teal"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    yel, org, red = R["yellow"], R["orange"], R["red"]
    pave, ink = R["pavement"], R["ink"]

    # Full 16x48 footprint so horizontal side-by-side placement seamlessly joins partitions!

    # --- 1) North Back Partition Wall Top Cap (y=0..3, x=0..15) ---
    c.hline(0, 15, 0, tile[0])
    for x in range(16):
        c.set(x, 1, kawara[6] if x < 10 else kawara[5])
        c.set(x, 2, kawara[4] if x not in (0, 15) else kawara[5])
    c.hline(0, 15, 3, tile[2])

    # --- 2) Side Partition Wall Top Rails (x=0..1 and x=14..15, y=3..27) ---
    for y in range(3, 28):
        # Left shared partition rail (x=0 outer seam bevel, x=1 bright top cap)
        c.set(0, y, kawara[4] if y % 6 != 0 else kawara[3])
        c.set(1, y, kawara[5])
        # Right shared partition rail (x=14 bright top cap, x=15 shaded seam bevel)
        c.set(14, y, kawara[4])
        c.set(15, y, tile[1] if y % 6 != 0 else tile[0])

    # --- 3) Interior Cubicle: PC Monitor, Wood Desk & North-Facing Chair (x=2..13, y=4..26) ---
    # Cozy dark interior backboard & overhead warm LED desk sconce (y=4..5)
    c.rect(2, 4, 13, 6, tile[0])
    c.hline(5, 10, 4, cream[5])  # warm reading LED strip above monitor

    # Widescreen PC Monitor on North Wall facing South (x=3..12, y=5..11)
    c.hline(3, 12, 5, kuro[4])  # top monitor bezel bevel
    c.set(3, 5, kuro[2]); c.set(12, 5, kuro[1])
    for y in range(6, 11):
        c.set(2, y, dw[1])      # warm dark-wood acoustic wall inner lining
        c.set(13, y, dw[0])
        c.set(3, y, kuro[1])    # left bezel
        c.set(12, y, kuro[0])   # right bezel
        for x in range(4, 12):
            if y == 10:
                c.set(x, y, kuro[1])
            elif y == 6:
                # Top media/menu bar on net-cafe PC screen
                c.set(x, y, blue[4] if x < 9 else glass[5])
            elif y == 7:
                c.set(x, y, glass[6] if x in (5, 6) else (glass[4] if x < 10 else blue[3]))
            elif y == 8:
                c.set(x, y, glass[5] if x == 5 else (glass[3] if x < 9 else glass[2]))
            else:
                c.set(x, y, blue[2] if x < 8 else glass[1])
    # Tiny glowing teal power LED on bottom-right bezel + monitor stand neck
    c.set(11, 10, teal[4])
    c.hline(2, 13, 11, dw[2])
    c.set(7, 11, steel[3]); c.set(8, 11, kuro[2])

    # Honey-Cedar Wood PC Desk Surface (x=2..13, y=12..15)
    for y in range(12, 16):
        for x in range(2, 14):
            if x == 2:
                col = wood[2]
            elif x == 13:
                col = wood[1]
            elif y == 15:
                # Front desk edge bevel
                col = cedar[3] if x < 10 else wood[3]
            else:
                col = cedar[5] if (x + y < 19) else (cedar[4] if x < 11 else wood[4])
            c.set(x, y, col)

    # Desk accessories: cozy drink mug on left, compact white/dark keyboard & mouse
    c.set(3, 12, white[6]); c.set(3, 13, red[4])  # hot cocoa / coffee mug
    # Tenkeyless keyboard (x=5..9, y=13..14) + mouse (x=11, y=13..14)
    c.hline(5, 9, 13, white[5]); c.set(5, 13, cw[5]); c.set(9, 13, cw[3])
    c.hline(5, 9, 14, kuro[2])
    c.set(11, 13, white[5]); c.set(11, 14, kuro[3])

    # Carpeted Booth Floor & Plush Black Leather Recliner Chair Facing North (x=2..13, y=16..26)
    c.hline(2, 13, 16, dw[0])  # deep shadow under desk front lip
    for y in range(17, 27):
        for x in range(2, 14):
            c.set(x, y, pave[0] if (x in (2, 13) or y == 26) else pave[1])

    # Chair seat front & side armrests (y=17..23) + high backrest & headrest (y=19..25)
    c.hline(5, 10, 17, kuro[2])  # front edge of seat cushion tucked near desk
    c.hline(4, 11, 18, kuro[3])
    # Padded left/right armrests (x=3 and x=12, y=18..23)
    for y in range(18, 24):
        c.set(3, y, kuro[4] if y < 21 else kuro[2])
        c.set(12, y, kuro[3] if y < 21 else kuro[1])
    # Reclined quilted leather backrest & top headrest facing north (x=4..11, y=19..25)
    for y in range(19, 26):
        for x in range(4, 12):
            if y == 25 and x in (4, 11):
                continue
            if y == 19:
                col = kuro[2]
            elif y in (20, 21):
                col = kuro[4] if x < 8 else kuro[3]
            elif y == 22:
                col = kuro[1]  # stitched neck seam
            elif y in (23, 24):
                # Plush headrest top crown closest to south viewer
                col = kuro[5] if x in (5, 6, 7) else (kuro[4] if x < 10 else kuro[3])
            else:
                col = kuro[1]
            c.set(x, y, col)

    # --- 4) South Partition Wall Top Cap Rail (y=27..29, x=0..15) ---
    c.hline(0, 15, 27, tile[1])
    for x in range(16):
        c.set(x, 28, kawara[6] if x < 11 else kawara[5])
        c.set(x, 29, kawara[4] if x not in (0, 15) else kawara[3])
    # Brushed steel corner joint caps on top rail
    c.set(0, 28, steel[5]); c.set(15, 28, steel[4])

    # --- 5) South Facade: Continuous Stiles & Recessed Booth Door (y=30..47, x=0..15) ---
    for y in range(30, 46):
        # Left partition wall stile (x=0..1) - joins seamlessly with x=14..15 of left neighbor
        c.set(0, y, kawara[3] if y < 40 else tile[2])
        c.set(1, y, tile[3] if y < 38 else tile[2])
        # Right partition wall stile (x=14..15)
        c.set(14, y, tile[2] if y < 40 else tile[1])
        c.set(15, y, tile[1] if y < 40 else tile[0])

    # Deep doorway recess frame (x=2..13, y=30..45)
    c.hline(2, 13, 30, tile[0])  # lintel overhang shadow
    for y in range(31, 46):
        c.set(2, y, tile[1])     # recessed left door jamb
        c.set(13, y, ink[0])     # recessed right door jamb shadow

    # Recessed Door Leaf (x=3..12, y=31..45)
    for y in range(31, 46):
        for x in range(3, 13):
            if y == 31:
                col = kawara[4] if x < 10 else kawara[3]
            elif x == 3:
                col = kawara[3] if y < 41 else kawara[2]
            elif x == 12:
                col = kawara[1]
            elif y == 45:
                col = tile[0]
            else:
                # Subtle brushed slate-blue acoustic door grain
                col = kawara[3] if (x + y < 42 and (x % 3 != 0)) else kawara[2]
            c.set(x, y, col)

    # Warm wood horizontal designer trim strip across upper door (y=32..36 border accent)
    c.hline(4, 11, 32, dw[2])

    # Colored Seat Plaque (`자리 표지판(색 판, 숫자 없음)` — pure graphic color badge, ZERO digits!)
    # Framed 6x3 two-tone amber-gold & cream acrylic plate at x=5..10, y=33..35
    c.rect(5, 33, 10, 35, tile[0])
    c.set(5, 33, org[4]); c.set(6, 33, yel[5]); c.set(7, 33, cream[6]); c.set(8, 33, cream[5]); c.set(9, 33, cream[5]); c.set(10, 33, yel[3])
    c.set(5, 34, org[3]); c.set(6, 34, yel[4]); c.set(7, 34, cream[5]); c.set(8, 34, cream[4]); c.set(9, 34, cream[4]); c.set(10, 34, yel[2])
    c.hline(5, 10, 35, tile[1])

    # Sleek Vertical Brushed-Steel Door Handle & Occupancy Indicator (`손잡이`, x=10..11, y=38..41)
    c.set(10, 37, red[4])  # tiny crimson "occupied" indicator jewel
    c.set(10, 38, steel[6]); c.set(11, 38, steel[4])
    c.set(10, 39, white[5]); c.set(11, 39, steel[3])
    c.set(10, 40, steel[5]); c.set(11, 40, steel[2])
    c.set(10, 41, tile[0]);  c.set(11, 41, ink[0])

    # Lower Door Acoustic Ventilation Louvers (x=5..8, y=42..44)
    c.hline(5, 8, 42, tile[0])
    c.hline(5, 8, 43, kawara[3])
    c.hline(5, 8, 44, tile[0])

    # Base Stainless Kickplate & Ground Contact Shadow (y=46..47, x=0..15)
    c.hline(0, 15, 46, kuro[1])
    c.hline(2, 13, 46, ink[1])   # recessed doorway threshold
    c.set(0, 46, kuro[2]); c.set(15, 46, kuro[0])
    c.hline(0, 15, 47, ink[0])
    c.set(0, 47, ink[1]); c.set(15, 47, ink[1])

    return c.save("jp-ogv2-in-kr-booth.png")


# =============================================================================
# 4. jp-ogv2-in-kr-booth-n.png (16x48, 1x3) - Net-Cafe Private Booth (North Door)
# =============================================================================
def gen_kr_booth_north() -> Path:
    c = Canvas(16, 48)
    kawara, tile, steel, kuro = R["kawara"], R["tile"], R["steel"], R["kuro"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    glass, blue = R["glass"], R["blue"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    pave, ink = R["pavement"], R["ink"]

    # --- 1) North Partition Doorway Header & Side Posts (y=0..2, x=0..15) ---
    c.hline(0, 15, 0, tile[0])
    for x in range(16):
        if x <= 2 or x >= 13:
            c.set(x, 1, kawara[6] if x < 8 else kawara[5])
            c.set(x, 2, kawara[4])
        else:
            # Slightly recessed north doorway header trim
            c.set(x, 1, kawara[4])
            c.set(x, 2, dw[2])

    # --- 2) Side Partition Wall Top Rails (x=0..1 and x=14..15, y=3..28) ---
    for y in range(3, 29):
        c.set(0, y, kawara[4] if y % 6 != 0 else kawara[3])
        c.set(1, y, kawara[5])
        c.set(14, y, kawara[4])
        c.set(15, y, tile[1] if y % 6 != 0 else tile[0])

    # --- 3) North Door Inner Face Seen from Above-South (`위에서 문 안쪽 면이 보이고`, x=2..13, y=3..12) ---
    for y in range(3, 13):
        c.set(2, y, tile[1])   # left inner jamb
        c.set(13, y, tile[0])  # right inner jamb
        for x in range(3, 13):
            if y == 3:
                col = cedar[4] if x < 10 else wood[4]
            elif y == 12:
                col = dw[0]    # door bottom threshold seam
            elif x == 3:
                col = wood[4]
            elif x == 12:
                col = wood[1]
            else:
                # Warm walnut/cedar inner booth door paneling
                col = wood[5] if (x + y < 14 and x % 2 == 0) else (wood[4] if y < 9 else wood[3])
            c.set(x, y, col)

    # Clean blank inner room plaque (x=5..9, y=5..6, ZERO text/numbers) + inner thumb-latch (x=10..11, y=8..9)
    c.hline(5, 9, 5, white[6]); c.set(9, 5, cream[5])
    c.hline(5, 9, 6, cream[4]); c.set(5, 6, cream[5])
    c.set(10, 8, steel[6]); c.set(11, 8, steel[4])
    c.set(10, 9, steel[3]); c.set(11, 9, dw[1])

    # --- 4) Interior Carpet & South-Facing Black Leather Chair (`남쪽을 보는 의자`, x=2..13, y=13..21) ---
    for y in range(13, 22):
        for x in range(2, 14):
            c.set(x, y, pave[0] if x in (2, 13) else pave[1])

    # Chair headrest & backrest top at north (y=13..16, x=4..11) facing SOUTH toward the desk
    c.hline(5, 10, 13, kuro[5])
    c.set(5, 13, kuro[6]); c.set(10, 13, kuro[3])
    c.hline(4, 11, 14, kuro[4])
    c.set(4, 14, kuro[2]); c.set(5, 14, kuro[5]); c.set(11, 14, kuro[1])
    # Front-facing quilted leather backrest sloping down into seat (y=15..18, x=4..11)
    for y in range(15, 19):
        for x in range(4, 12):
            if x == 4:
                col = kuro[3]
            elif x == 11:
                col = kuro[1]
            elif y == 16:
                col = kuro[1]  # lumbar stitch crease
            else:
                col = blue[1] if (x in (6, 7, 8) and y == 17) else (kuro[3] if x < 8 else kuro[2])
            c.set(x, y, col)
    # Padded left & right armrests (x=3 and x=12, y=16..20)
    for y in range(16, 21):
        c.set(3, y, kuro[4] if y < 19 else cha[3])
        c.set(12, y, kuro[3] if y < 19 else cha[2])
    # Plush black leather seat pan extending south under desk edge (x=4..11, y=19..21)
    for y in range(19, 22):
        for x in range(4, 12):
            if y == 21:
                c.set(x, y, kuro[1])
            else:
                c.set(x, y, kuro[4] if (x < 8 and y == 19) else (kuro[3] if x < 10 else kuro[2]))

    # --- 5) South-Side Wood Desk & North-Facing Monitor Rear (`모니터 책상`, x=2..13, y=22..28) ---
    for y in range(22, 28):
        for x in range(2, 14):
            if x == 2:
                col = wood[2]
            elif x == 13:
                col = wood[1]
            elif y == 22:
                # North lip of desk facing the chair
                col = cedar[6] if x < 9 else cedar[5]
            else:
                col = cedar[5] if (x + y < 31) else (cedar[4] if x < 11 else wood[4])
            c.set(x, y, col)

    # Subtle blue monitor screen glow + white keyboard peeking on north side of desk (y=23..24)
    c.hline(5, 10, 23, cw[5]); c.set(10, 23, glass[5])
    c.set(3, 24, glass[4])  # ambient screen spill on left desk

    # North-facing widescreen PC Monitor seen from its sculpted rear/top (x=4..11, y=24..28)
    c.hline(4, 11, 24, kuro[5])  # sunlit top bezel of monitor
    c.set(4, 24, steel[4]); c.set(11, 24, kuro[3])
    for y in range(25, 29):
        for x in range(4, 12):
            if y == 28:
                col = kuro[0]
            elif x in (7, 8) and y >= 26:
                # Center VESA stand spine
                col = steel[4] if x == 7 else steel[2]
            elif x == 4:
                col = kuro[3]
            elif x == 11:
                col = kuro[0]
            else:
                col = kuro[2] if y == 25 else kuro[1]
            c.set(x, y, col)
    # Signature glowing cyan power/network LED on rear-right housing (matching legacy orientation!)
    c.set(10, 27, glass[6]); c.set(9, 27, blue[4])
    c.hline(2, 3, 28, dw[1]); c.hline(12, 13, 28, dw[0])

    # --- 6) South Partition Wall Top Cap Rail (y=29..31, x=0..15) ---
    c.hline(0, 15, 29, tile[1])
    for x in range(16):
        c.set(x, 30, kawara[6] if x < 11 else kawara[5])
        c.set(x, 31, kawara[4] if x not in (0, 15) else kawara[3])
    c.set(0, 30, steel[5]); c.set(15, 30, steel[4])

    # --- 7) Solid Closed South Partition Back-Panel (`남쪽 앞면은 막힌 칸막이 등판`, y=32..47, x=0..15) ---
    # Continuous left/right stiles (x=0..1, x=14..15) + 3 recessed horizontal acoustic panel bays
    for y in range(32, 46):
        c.set(0, y, kawara[3] if y < 40 else tile[2])
        c.set(1, y, tile[3] if y < 39 else tile[2])
        c.set(14, y, tile[2] if y < 40 else tile[1])
        c.set(15, y, tile[1] if y < 40 else tile[0])

    # 3 architectural acoustic bays: (32..36), (37..41), (42..45)
    bays = [(32, 36), (37, 41), (42, 45)]
    for b_idx, (by0, by1) in enumerate(bays):
        # Top horizontal rail groove + sunlit lower bevel
        c.hline(2, 13, by0, tile[0] if b_idx == 0 else tile[1])
        if by0 + 1 <= by1 - 1:
            c.hline(2, 13, by0 + 1, kawara[4] if b_idx < 2 else kawara[3])
            c.set(13, by0 + 1, tile[2])
        for y in range(by0 + 2, by1 + 1):
            for x in range(2, 14):
                if x == 2:
                    col = kawara[3] if b_idx < 2 else tile[3]
                elif x == 13:
                    col = tile[1]
                elif y == by1 and b_idx < 2:
                    col = tile[1]
                else:
                    # Subtle vertical soundproofing micro-rib texture with top-left falloff
                    lit = (x + (y - 32)) < 14
                    if lit:
                        col = kawara[4] if (x % 3 == 1 and b_idx == 0) else kawara[3]
                    else:
                        col = kawara[2] if (x % 2 == 0) else tile[2]
                c.set(x, y, col)
        # Brushed steel corner fastener studs on the upper two structural panels
        if b_idx < 2:
            c.set(2, by0 + 1, steel[5])
            c.set(13, by0 + 1, steel[3])

    # Base stainless kickplate & grounded floor contact shadow (y=46..47, x=0..15)
    c.hline(0, 15, 46, kuro[1])
    c.set(0, 46, kuro[2]); c.set(1, 46, kuro[2]); c.set(15, 46, kuro[0])
    c.hline(0, 15, 47, ink[0])
    c.set(0, 47, ink[1]); c.set(15, 47, ink[1])

    return c.save("jp-ogv2-in-kr-booth-n.png")


# =============================================================================
# 5. jp-ogv2-in-kr-screen.png (48x32, 3x2) - Karaoke Widescreen Wall Display
# =============================================================================
def gen_kr_screen() -> Path:
    c = Canvas(48, 32)
    kuro, steel = R["kuro"], R["steel"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    pink, aka, brk = R["pink"], R["aka"], R["brick"]
    white, cw = R["white"], R["coolwhite"]
    ink, kawara = R["ink"], R["kawara"]

    # ZERO people, ZERO letters/characters (`사람·글자 없음`)!

    # --- 1) Ambient Purple/Magenta LED Bias-Light Bloom on Wall (`테 둘레 벽에 보라 빛 번짐`) ---
    # Outer soft plum/violet halo ring (x=0..47, y=1..29, rounded corners)
    for y in range(1, 30):
        for x in range(0, 48):
            if (y in (1, 29)) and (x < 2 or x > 45):
                continue
            if (y in (2, 28)) and (x in (0, 47)):
                c.set(x, y, ink[1])
                continue
            # Distance outside bezel (bezel is x=2..45, y=3..27)
            if 2 <= x <= 45 and 3 <= y <= 27:
                continue
            outer = (x in (0, 47)) or (y in (1, 29))
            if outer:
                # Outer softer violet-plum bloom
                mid_band = (8 <= x <= 39) and (5 <= y <= 25)
                c.set(x, y, pink[0] if mid_band else ink[2])
            else:
                # Inner brighter neon-magenta/violet wall glow hugging the black bezel
                hot_band = (10 <= x <= 37) or (8 <= y <= 22)
                c.set(x, y, pink[2] if hot_band else pink[1])

    # --- 2) Sleek 3/4 Widescreen Obsidian-Black TV Bezel (`검은 테`, x=2..45, y=3..27) ---
    # 3/4 protruding top cabinet edge (y=3, x=2..45)
    c.hline(2, 45, 3, kuro[3])
    c.hline(4, 32, 3, kuro[4])
    c.set(2, 3, kuro[2]); c.set(45, 3, kuro[1])
    for sx in range(6, 18):
        c.set(sx, 3, steel[3])  # brushed metallic sheen along top-left cabinet edge

    # Front gloss-black frame (x=2..45, y=4..27)
    c.rect(2, 4, 45, 27, kuro[0])
    c.hline(3, 44, 4, kuro[1])
    c.vline(2, 4, 26, kuro[2])
    c.vline(3, 4, 26, kuro[1])
    c.vline(44, 5, 26, kuro[1])
    c.hline(3, 44, 26, kuro[1])
    # Crisp corner specular glint + subtle bottom-center status jewel
    c.set(3, 4, kuro[4]); c.set(4, 4, kuro[3])
    c.set(23, 26, steel[4]); c.set(24, 26, teal[4])

    # Bottom-center karaoke IR sensor / soundbar receiver bracket (x=18..29, y=28..30)
    c.hline(17, 30, 28, pink[1])
    c.rect(18, 28, 29, 29, kuro[1])
    c.hline(19, 28, 28, kuro[3])
    c.set(20, 29, glass[5])  # mic ch-A receiver LED
    c.set(22, 29, pink[4])   # mic ch-B receiver LED
    c.hline(24, 27, 29, steel[2])
    c.hline(18, 29, 30, ink[0])

    # --- 3) Active Karaoke Screen (`x=4..43, y=5..25` — 40x21 widescreen canvas) ---
    # Horizontal Indigo -> Violet -> Rose-Magenta Dusk Bands (`감색·보라·분홍 가로 띠 배경`)
    band_palette = [
        navy[0],   # y=5  deep midnight indigo
        navy[1],   # y=6
        navy[1],   # y=7
        navy[2],   # y=8  indigo
        navy[2],   # y=9
        navy[3],   # y=10 royal indigo-violet
        kawara[2], # y=11 muted dusk slate-violet
        ink[2],    # y=12 deep plum violet
        pink[0],   # y=13 dark berry purple
        pink[1],   # y=14 rich magenta-purple
        pink[1],   # y=15
        pink[2],   # y=16 glowing rose-pink horizon
        pink[3],   # y=17 bright rose band
        pink[2],   # y=18
        pink[0],   # y=19 dark translucent-style lyric overlay backdrop
        ink[1],    # y=20
        navy[0],   # y=21
        ink[1],    # y=22
        pink[0],   # y=23
        ink[0],    # y=24
        navy[0],   # y=25
    ]
    for dy, base_col in enumerate(band_palette):
        y = 5 + dy
        for x in range(4, 44):
            col = base_col
            # Subtle horizontal wave shimmer at band transitions so bands feel luminous, not flat
            if y == 7 and (x % 5 in (0, 1)):
                col = navy[2]
            elif y == 10 and ((x + 2) % 6 in (0, 1)):
                col = navy[2]
            elif y == 13 and (x % 4 == 0):
                col = ink[2]
            elif y == 15 and ((x + 1) % 5 in (0, 1)):
                col = pink[2]
            elif y == 17 and (8 <= x <= 38) and (x % 3 != 0):
                col = pink[3] if (x % 6 != 1) else pink[4]
            c.set(x, y, col)

    # Soft Glowing Rose-Pink Bokeh Orb on Upper-Left (`x=10..16, y=8..14`, matching legacy composition)
    for y in range(8, 15):
        for x in range(10, 17):
            dx = x - 13.0
            dy = y - 11.0
            d2 = dx * dx + dy * dy
            if d2 <= 2.2:
                c.set(x, y, pink[5] if (dx + dy < 0) else pink[4])
            elif d2 <= 5.5:
                c.set(x, y, pink[4] if (dx + dy < -0.5) else pink[3])
            elif d2 <= 9.5:
                c.set(x, y, pink[2])

    # Diagonal Stage Light Beams (`빛 줄기`) sweeping across the dusk bands
    # Beam 1: Crisp ice-cyan laser ribbon from (29, 5) down-left to (18, 16)
    for step in range(12):
        bx = 29 - step
        by = 5 + step
        if 4 <= bx <= 43 and 5 <= by <= 18:
            c.set(bx, by, white[6] if step in (2, 5, 8) else glass[6])
            if bx - 1 >= 4:
                c.set(bx - 1, by, glass[4] if step < 8 else blue[4])
            if bx + 1 <= 43:
                c.set(bx + 1, by, blue[3] if step < 7 else pink[2])

    # Beam 2: Secondary violet-pink & aqua spotlight ray from (34, 5) down-right to (39, 15)
    for step in range(11):
        bx = 34 + (step // 2)
        by = 5 + step
        if 4 <= bx <= 43 and 5 <= by <= 16:
            c.set(bx, by, pink[5] if step % 3 == 0 else pink[4])
            if bx + 1 <= 43 and step < 8:
                c.set(bx + 1, by, navy[4])

    # Glowing Aqua Bokeh Prism on Right (`x=34..38, y=12..16`, upgraded from legacy cyan square)
    for y in range(12, 17):
        for x in range(34, 39):
            dx = abs(x - 36)
            dy = abs(y - 14)
            if dx + dy == 0:
                c.set(x, y, white[6])
            elif dx + dy == 1:
                c.set(x, y, glass[6])
            elif dx + dy == 2:
                c.set(x, y, teal[4] if y <= 14 else glass[4])

    # Starlight bokeh sparkles in upper indigo sky (strictly dots/crosses, zero letters)
    sparkles = [
        (7, 7, white[6]), (7, 6, blue[4]), (6, 7, blue[4]), (8, 7, blue[4]), (7, 8, blue[4]),
        (20, 7, cw[5]), (21, 7, white[6]),
        (40, 7, glass[6]), (40, 6, teal[3]), (39, 7, teal[3]), (41, 7, teal[3]),
        (25, 13, pink[4]), (8, 15, pink[3]),
    ]
    for sx, sy, sc in sparkles:
        c.set(sx, sy, sc)

    # --- 4) Two Clean Karaoke Lyric Wipe Bars (`가사 띠 두 줄 — 글자 없이 흰·분홍 막대가 반쯤 칠해진 것`) ---
    # Bar 1 (upper line, y=19..20, x=8..36): left half wiped in glowing pink, right half crisp white
    c.hline(8, 37, 21, ink[0])  # crisp drop-shadow under Bar 1
    for x in range(8, 37):
        if x <= 21:
            # Sung portion: vivid pink-magenta bar
            c.set(x, 19, pink[4])
            c.set(x, 20, pink[3])
        elif x == 22:
            # Active glowing wipe cursor boundary
            c.set(x, 19, pink[5])
            c.set(x, 20, pink[4])
        else:
            # Unsung portion: crisp bright white bar
            c.set(x, 19, white[6])
            c.set(x, 20, cw[4])

    # Bar 2 (lower line, y=22..23, x=11..39): short pink start + white bar, offset right
    c.hline(11, 40, 24, ink[0])  # crisp drop-shadow under Bar 2
    for x in range(11, 40):
        if x <= 14:
            c.set(x, 22, pink[4])
            c.set(x, 23, pink[3])
        elif x == 15:
            c.set(x, 22, pink[5])
            c.set(x, 23, white[5])
        else:
            c.set(x, 22, white[6])
            c.set(x, 23, cw[4])

    return c.save("jp-ogv2-in-kr-screen.png")


# =============================================================================
# 6. jp-ogv2-in-laundry-basket.png (16x16, 1x1) - Woven Rattan Laundry Basket
# =============================================================================
def gen_laundry_basket() -> Path:
    c = Canvas(16, 16)
    straw, cedar, wood, dw = R["straw"], R["cedar"], R["wood"], R["darkwood"]
    white, cw = R["white"], R["coolwhite"]
    red, pink, blue = R["red"], R["pink"], R["blue"]
    ink = R["ink"]

    # --- Ground Contact Shadow on Changing-Room Floor (y=13..15, x=2..15) ---
    for x in range(3, 15):
        c.shadow(x, 15, inner=(4 <= x <= 13))
    c.shadow(14, 14, inner=True)
    c.shadow(15, 14, inner=False)
    c.shadow(14, 13, inner=False)

    # --- Back Handle Loop & Back Rim of Basket (y=1..3, x=3..12) ---
    c.hline(6, 9, 1, wood[2])
    c.set(6, 1, cedar[3]); c.set(7, 1, cedar[4])  # woven back carry loop
    c.hline(3, 12, 2, wood[2])
    c.set(2, 3, wood[2]); c.set(13, 3, wood[1])

    # --- Mounded Folded Spa/Bath Towels Peeking Out Top (`윗면으로 수건이 삐져나와 있다`, y=2..5, x=3..12) ---
    # Left: Soft folded coral-salmon towel (x=3..7, y=2..5)
    towel_coral = [
        (4, 2, pink[4]), (5, 2, red[5]),  (6, 2, red[4]),
        (3, 3, red[4]),  (4, 3, pink[5]), (5, 3, red[5]),  (6, 3, red[4]),  (7, 3, red[3]),
        (3, 4, red[3]),  (4, 4, red[4]),  (5, 4, pink[4]), (6, 4, red[3]),  (7, 4, red[2]),
        (3, 5, red[2]),  (4, 5, pink[4]), (5, 5, pink[3]), (6, 5, red[2]),
    ]
    for tx, ty, tc in towel_coral:
        c.set(tx, ty, tc)

    # Center-Right: Fluffy rolled white towel + folded sky-blue bath towel (x=7..12, y=2..5)
    towel_cool = [
        (7, 2, white[6]), (8, 2, white[6]), (9, 2, cw[4]),
        (8, 3, white[6]), (9, 3, white[5]), (10, 3, blue[5]), (11, 3, blue[4]),
        (7, 4, cw[4]),    (8, 4, white[5]), (9, 4, cw[3]),    (10, 4, blue[4]), (11, 4, blue[3]), (12, 4, blue[2]),
        (7, 5, cw[3]),    (8, 5, white[4]), (9, 5, blue[4]),  (10, 5, blue[3]), (11, 5, blue[2]), (12, 5, blue[1]),
    ]
    for tx, ty, tc in towel_cool:
        c.set(tx, ty, tc)

    # --- Thick Braided Rattan Rim & Side Carry Handles (y=4..6, x=1..14) ---
    # Side woven ear handles at x=1 and x=14 (y=4..6)
    c.set(1, 4, wood[2]);  c.set(1, 5, straw[4]); c.set(1, 6, wood[1])
    c.set(14, 4, wood[1]); c.set(14, 5, straw[2]); c.set(14, 6, wood[0])
    c.set(2, 4, straw[4]); c.set(13, 4, straw[2])
    c.set(2, 5, straw[5]); c.set(13, 5, straw[2])

    # Front braided rope-twist rim across y=6, x=2..13
    for x in range(2, 14):
        if x < 7:
            col = straw[5] if (x % 2 == 0) else cedar[5]
        elif x < 11:
            col = straw[4] if (x % 2 == 0) else cedar[4]
        else:
            col = straw[3] if (x % 2 == 0) else wood[3]
        c.set(x, 6, col)

    # Soft corner of the coral/white towel draping charmingly over the front-left rim (x=4..5, y=5..7)
    c.set(4, 6, white[6]); c.set(5, 6, pink[4])
    c.set(4, 7, cw[4]);    c.set(5, 7, pink[3])
    c.set(6, 7, wood[2])   # tiny cast shadow of draped towel corner on rattan weave

    # --- Tapered Checker-Weave Rattan Basket Body (`엮은 빨래 바구니`, y=7..14, x=1..14) ---
    for y in range(7, 15):
        # Slight natural basket taper at bottom rows y=12..14
        x_left = 2 if y >= 12 else 1
        x_right = 13 if y >= 12 else 14
        for x in range(x_left, x_right + 1):
            # Skip already-drawn draped towel pixels at (4..5, 7) and its shadow (6, 7)
            if y == 7 and x in (4, 5, 6):
                continue
            # Material-tinted warm dark-brown outline (zero #000000!)
            if y == 14:
                c.set(x, y, wood[0] if x > 5 else wood[1])
                continue
            if x == x_left:
                c.set(x, y, wood[2] if y < 11 else wood[1])
                continue
            if x == x_right:
                c.set(x, y, wood[0])
                continue
            if y == 7:
                # Under-rim shadow groove
                c.set(x, y, straw[2] if x < 9 else straw[1])
                continue
            if y == 13:
                # Braided bottom foot-ring
                c.set(x, y, cedar[4] if (x < 7 and x % 2 == 0) else (straw[2] if x < 10 else straw[1]))
                continue

            # Rich alternating rattan over-under weave with top-left sunlit cylindrical shading
            weave_hi = ((x + y) % 2 == 0)
            if x <= 5:
                col = straw[5] if (weave_hi and y <= 10) else (straw[4] if weave_hi else cedar[4])
            elif x <= 9:
                col = straw[4] if weave_hi else (straw[2] if y % 2 == 0 else wood[4])
            else:
                col = straw[2] if weave_hi else (straw[1] if x < 12 else straw[0])
            c.set(x, y, col)

    return c.save("jp-ogv2-in-laundry-basket.png")


def main() -> None:
    outputs = [
        gen_reclining_seat(),
        gen_speaker_hang(),
        gen_kr_booth_south(),
        gen_kr_booth_north(),
        gen_kr_screen(),
        gen_laundry_basket(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
