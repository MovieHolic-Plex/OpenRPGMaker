#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b40_ug.

Generates 6 Gold-standard 3/4 top-down RPG interior & underground utility objects for `jp-city`:
  1. jp-ogv2-in-ug-light-emergency.png (16x32, 1x2) - Underground green emergency exit light
  2. jp-ogv2-in-ug-light-off.png       (16x32, 1x2) - Dead/burnt-end wall fluorescent fixture
  3. jp-ogv2-in-ug-rat-hole.png        (16x32, 1x2) - Collapsed arched brick wall-base breach
  4. jp-ogv2-in-ug-cable-rack.png      (32x32, 2x2) - Heavy 3-tier tunnel cable rack w/ rust & sag
  5. jp-ogv2-in-wall-clock.png         (16x16, 1x1) - Round wooden-bezel residential wall clock
  6. jp-ogv2-in-wardrobe.png           (32x32, 2x2) - Two-door recessed-panel wooden wardrobe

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
        """Paint contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-ug-light-emergency.png (16x32, 1x2) - Green Emergency Exit Light
# =============================================================================
def gen_ug_light_emergency() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    grn, teal = R["green"], R["teal"]
    red = R["red"]

    # --- Top steel ceiling/wall conduit pipe & flange (y=0..3, x=6..9) ---
    c.hline(6, 9, 0, steel[2])
    c.set(7, 0, steel[5]); c.set(8, 0, steel[3])
    for y in range(1, 4):
        c.set(7, y, steel[5] if y == 1 else steel[4])
        c.set(8, y, steel[2])
        c.shadow(9, y, inner=False)
    # Conduit hex collar joining box top (y=3, x=6..9)
    c.set(6, 3, steel[3]); c.set(7, 3, steel[6]); c.set(8, 3, steel[4]); c.set(9, 3, steel[1])

    # --- Wall-mounted 3/4 Emergency Light Housing (x=1..14, y=4..14) ---
    # 3/4 Top bezel plane (y=4..5): enameled white-steel casing catching top-left light
    c.hline(2, 13, 4, steel[1])
    c.set(1, 5, steel[2])
    for x in range(2, 14):
        c.set(x, 5, white[6] if x < 8 else (cw[5] if x < 12 else cw[3]))
    c.set(4, 5, cw[3]); c.set(11, 5, steel[3])  # tiny top latch/screw rivets
    c.set(14, 5, kuro[1])

    # Front enameled off-white bezel frame (y=6..14, x=1..14)
    for y in range(6, 15):
        # Left & right outer casing edges
        c.set(1, y, steel[2] if y < 12 else steel[1])
        c.set(14, y, kuro[0] if y > 9 else kuro[1])
        # Inner molded white plastic bezel (x=2, x=13, y=6, y=13)
        if y == 6:
            for x in range(2, 14):
                c.set(x, y, white[6] if x < 10 else white[4])
        elif y == 13:
            for x in range(2, 14):
                c.set(x, y, cw[4] if x < 9 else cw[2])
        elif y == 14:
            for x in range(2, 14):
                c.set(x, y, steel[1] if x < 8 else kuro[1])
        else:
            c.set(2, y, white[5] if y < 11 else cw[4])
            c.set(13, y, cw[3] if y < 10 else cw[2])

    # --- Recessed Luminous Emerald-Green Acrylic Panel (x=3..12, y=7..12) ---
    for y in range(7, 13):
        for x in range(3, 13):
            # Subtle recessed top/left inner rim shadow + bright internal LED backlight core
            if y == 7:
                col = grn[2] if x in (3, 12) else grn[3]
            elif x == 3:
                col = grn[3]
            elif x == 12 or y == 12:
                col = teal[3] if (x + y < 22) else grn[2]
            else:
                col = grn[4] if ((x + y) % 3 != 0) else grn[5]
            c.set(x, y, col)

    # Soft luminous emerald bloom around center pictograms
    for bx, by in [(4, 8), (5, 8), (8, 9), (8, 10), (4, 11), (8, 11)]:
        c.set(bx, by, grn[5])

    # Crisp Pictogram 1 (Left, x=3..7, y=8..11): Directional Right Arrow (->)
    # No human figure, no text — pure directional arrow + exit doorway matching legacy orientation!
    c.set(5, 8, grn[5])
    c.set(6, 8, white[6])
    c.hline(3, 7, 9, white[6])
    c.set(3, 9, white[5])
    c.hline(4, 7, 10, white[5])
    c.set(7, 10, grn[5])
    c.set(6, 10, white[6])
    c.set(5, 11, grn[5])
    c.set(6, 11, white[4])

    # Crisp Pictogram 2 (Right, x=9..11, y=8..11): Open Exit Doorway Frame
    c.rect(9, 8, 11, 11, white[6])
    # Recessed open door jamb slit & tiny knob contrast inside door icon (no person!)
    c.set(10, 9, grn[3])
    c.set(10, 10, grn[2])
    c.set(9, 11, white[5])
    c.set(11, 8, white[5])

    # --- Bottom Inspection Bracket & Red Pilot Indicator Pod (y=15..16, x=5..10) ---
    c.hline(4, 11, 15, kuro[1])  # under-bezel mounting lip
    c.rect(6, 15, 9, 16, kuro[1])
    c.set(6, 15, steel[2]); c.set(9, 15, kuro[0])
    c.set(6, 16, kuro[1]);  c.set(9, 16, kuro[0])
    # Glowing red battery/charge status LED dot + tiny test button
    c.set(7, 15, red[5])
    c.set(8, 15, red[3])
    c.set(7, 16, red[1])
    c.set(8, 16, kuro[2])

    # --- Subtle Wall Drop Shadow (bottom-right) ---
    for y in range(6, 16):
        c.shadow(15, y, inner=(y < 14))
    for x in range(3, 15):
        c.shadow(x, 15, inner=True)
    for x in range(7, 11):
        c.shadow(x, 17, inner=False)

    return c.save("jp-ogv2-in-ug-light-emergency.png")


# =============================================================================
# 2. jp-ogv2-in-ug-light-off.png (16x32, 1x2) - Dead/Burnt Fluorescent Light
# =============================================================================
def gen_ug_light_off() -> Path:
    c = Canvas(16, 32)
    steel, kuro, ibushi = R["steel"], R["kuro"], R["ibushi"]
    stone, flag, conc = R["stone"], R["flagstone"], R["concrete"]
    cw, cha, asph = R["coolwhite"], R["cha"], R["asphalt"]
    org, red = R["orange"], R["red"]

    # --- Twin Steel Suspension Brackets / Wall Straps (y=0..2, x=3..4 & x=11..12) ---
    for bx in (3, 11):
        c.set(bx, 0, steel[4]); c.set(bx + 1, 0, steel[1])
        c.set(bx, 1, steel[3]); c.set(bx + 1, 1, kuro[2])
        c.set(bx, 2, steel[4]); c.set(bx + 1, 2, steel[2])

    # --- 3/4 Stamped-Steel Dusty Reflector Hood (y=3..6, x=0..15) ---
    # Back top flange y=3
    c.hline(1, 14, 3, kuro[1])
    c.set(3, 3, steel[4]); c.set(4, 3, steel[2])
    c.set(11, 3, steel[3]); c.set(12, 3, steel[1])

    # Sloped 3/4 hood top plane (y=4..5) covered in tunnel dust & grime mottling
    hood_y4 = [
        steel[1], steel[4], flag[4], steel[4], conc[3], flag[3], steel[3], stone[3],
        flag[3], steel[3], conc[2], flag[2], steel[2], stone[2], steel[1], kuro[0],
    ]
    hood_y5 = [
        steel[2], steel[5], steel[4], flag[4], steel[4], conc[3], flag[3], steel[3],
        stone[3], conc[3], steel[3], flag[2], steel[2], steel[2], kuro[2], kuro[0],
    ]
    for x in range(16):
        c.set(x, 4, hood_y4[x])
        c.set(x, 5, hood_y5[x])

    # Bent front reflector overhang lip (y=6)
    for x in range(16):
        if x == 0:
            col = steel[1]
        elif x == 15:
            col = kuro[0]
        elif x < 6:
            col = steel[5] if x % 2 == 1 else conc[4]
        elif x < 11:
            col = steel[4] if x != 8 else flag[3]
        else:
            col = steel[3] if x < 14 else steel[2]
        c.set(x, 6, col)

    # --- Under-Hood Recessed Channel & Heavy Tombstone End-Sockets (y=7..10) ---
    # Left steel socket (x=0..1, y=7..10)
    c.set(0, 7, steel[1]); c.set(1, 7, kuro[1])
    c.set(0, 8, steel[2]); c.set(1, 8, steel[3])
    c.set(0, 9, steel[1]); c.set(1, 9, steel[2])
    c.set(0, 10, kuro[1]); c.set(1, 10, kuro[1])

    # Right steel socket (x=14..15, y=7..10) - burnt/cracked bottom housing
    c.set(14, 7, kuro[1]); c.set(15, 7, kuro[0])
    c.set(14, 8, steel[2]); c.set(15, 8, kuro[1])
    c.set(14, 9, kuro[2]);  c.set(15, 9, kuro[0])
    c.set(14, 10, kuro[1]); c.set(15, 10, kuro[0])

    # --- Dead Horizontal Glass Fluorescent Tube w/ Blackened Burnt Ends (x=2..13, y=7..9) ---
    # y=7: Deep hood-overhang shadow + faint lifeless glass upper cylinder edge in center
    tube_y7 = [
        kuro[0], kuro[1], cha[1], ibushi[3], cw[2], ibushi[4],
        cw[2], ibushi[3], steel[2], cha[1], kuro[1], kuro[0],
    ]
    # y=8: Core dead phosphor glass cylinder — burnt soot rings at x=2..4 & x=11..13, cold grey mid
    tube_y8 = [
        kuro[0], asph[0], cha[1], ibushi[3], ibushi[5], steel[4],
        ibushi[4], steel[4], ibushi[3], cha[1], asph[0], kuro[0],
    ]
    # y=9: Shaded cylinder underside
    tube_y9 = [
        kuro[0], kuro[0], kuro[1], kuro[2], ibushi[2], kuro[2],
        ibushi[2], kuro[2], kuro[1], kuro[1], kuro[0], kuro[0],
    ]
    for i, x in enumerate(range(2, 14)):
        c.set(x, 7, tube_y7[i])
        c.set(x, 8, tube_y8[i])
        c.set(x, 9, tube_y9[i])

    # Lower metal ballast tray rim (y=10..11, x=1..14) — unlit, grimy
    for x in range(1, 15):
        c.set(x, 10, steel[2] if x in (3, 4, 10) else kuro[1])
    c.hline(2, 14, 11, R["ink"][0])  # grounded wall cast shadow beneath ballast

    # --- Snapped Insulated Wire Dangling from Right End (y=11..18, x=13..15) ---
    wire_pts = [
        (14, 11, kuro[1]),
        (14, 12, kuro[2]),
        (13, 13, kuro[2]),
        (13, 14, kuro[1]),
        (13, 15, kuro[2]),
        (14, 16, kuro[1]),
        # Exposed frayed copper strands at snapped tip (no glow, metallic copper glint)
        (14, 17, org[3]),
        (13, 18, red[2]),
        (14, 18, org[1]),
    ]
    for wx, wy, wcol in wire_pts:
        c.set(wx, wy, wcol)
    # Subtle 1px wall shadow behind dangling wire
    for sy in (12, 13, 14, 15, 17):
        c.shadow(15 if sy in (12, 17) else 14, sy, inner=False)

    return c.save("jp-ogv2-in-ug-light-off.png")


# =============================================================================
# 3. jp-ogv2-in-ug-rat-hole.png (16x32, 1x2) - Collapsed Arched Brick Wall Hole
# =============================================================================
def gen_ug_rat_hole() -> Path:
    c = Canvas(16, 32)
    conc, stone, pav = R["concrete"], R["stone"], R["pavement"]
    brk, aka, soil = R["brick"], R["aka"], R["soil"]
    dw, kuro, ink = R["darkwood"], R["kuro"], R["ink"]

    # --- Upper Plaster/Concrete Fracture Hairlines Radiating Upward (y=18..20) ---
    cracks = [
        (6, 18, conc[1]), (7, 18, conc[3]),
        (5, 19, conc[1]), (6, 19, stone[1]), (9, 19, conc[1]), (10, 19, conc[3]),
        (4, 20, conc[2]), (11, 20, conc[1]),
    ]
    for cx, cy, ccol in cracks:
        c.set(cx, cy, ccol)

    # --- Spalled Concrete Edge + Broken Clay Brick Arch Frame (y=20..30, x=2..13) ---
    # Crown bricks (y=20..22, x=5..10)
    c.set(5, 20, brk[4]); c.set(6, 20, brk[5]); c.set(7, 20, stone[4])  # mortar joint
    c.set(8, 20, brk[4]); c.set(9, 20, brk[3]); c.set(10, 20, brk[2])

    c.set(4, 21, brk[5]); c.set(5, 21, brk[3]); c.set(6, 21, brk[2]); c.set(7, 21, stone[2])
    c.set(8, 21, brk[3]); c.set(9, 21, brk[2]); c.set(10, 21, brk[1]); c.set(11, 21, conc[2])

    # Left jagged brick jamb (x=2..4, y=22..29) — 3 staggered broken brick courses
    left_jamb = [
        # Course A (y=22..23)
        (3, 22, conc[3]), (4, 22, brk[4]), (5, 22, brk[2]),
        (2, 23, conc[2]), (3, 23, brk[5]), (4, 23, brk[3]),
        # Mortar seam y=24
        (3, 24, stone[4]), (4, 24, stone[2]),
        # Course B (y=25..26)
        (2, 25, conc[3]), (3, 25, aka[5]), (4, 25, brk[3]),
        (2, 26, stone[1]), (3, 26, brk[3]), (4, 26, brk[2]),
        # Mortar seam y=27
        (2, 27, conc[2]), (3, 27, stone[3]), (4, 27, brk[1]),
        # Course C (y=28..29)
        (2, 28, brk[4]), (3, 28, brk[3]), (4, 28, brk[1]),
        (2, 29, brk[2]), (3, 29, brk[2]), (4, 29, soil[1]),
    ]
    for lx, ly, lcol in left_jamb:
        c.set(lx, ly, lcol)

    # Right jagged brick jamb (x=11..13, y=22..29) — shaded side
    right_jamb = [
        (10, 22, brk[1]), (11, 22, brk[3]), (12, 22, conc[2]),
        (11, 23, brk[2]), (12, 23, brk[1]), (13, 23, pav[1]),
        (11, 24, stone[2]), (12, 24, stone[1]),
        (11, 25, brk[3]), (12, 25, brk[2]), (13, 25, conc[1]),
        (11, 26, brk[1]), (12, 26, brk[1]), (13, 26, pav[0]),
        (11, 27, stone[2]), (12, 27, conc[1]), (13, 27, pav[1]),
        (11, 28, brk[2]), (12, 28, brk[1]), (13, 28, brk[0]),
        (11, 29, brk[1]), (12, 29, soil[1]), (13, 29, stone[0]),
    ]
    for rx, ry, rcol in right_jamb:
        c.set(rx, ry, rcol)

    # --- Deep 3/4 Arched Breach Void (x=5..10, y=22..29) — ZERO animals, ZERO #000000 ---
    for y in range(22, 30):
        for x in range(5, 11):
            if y == 22 and x in (5, 10):
                continue  # arch shoulder corners already brick
            # 3/4 inner right brick jamb thickness (x=9..10) dimly catching top-left light!
            if x == 10 and y >= 23:
                col = brk[1] if y in (24, 25, 27) else stone[0]
            elif x == 9 and y >= 24:
                col = brk[0] if y < 28 else soil[0]
            # Deep receding dark tunnel void (using darkwood[0], kuro[0], ink[0])
            elif y <= 25:
                col = dw[0]
            elif y <= 27:
                col = kuro[0] if x < 8 else dw[0]
            else:
                col = ink[0] if x in (6, 7) else soil[0]
            c.set(x, y, col)

    # Jagged broken brick tooth overhanging top of arch opening
    c.set(7, 22, brk[1])
    c.set(8, 22, brk[0])

    # --- Crumbled Brick Shards, Mortar & Dirt Debris on Floor Threshold (y=29..31, x=1..14) ---
    # Earthen dust tongue spilling out of breach mouth (x=5..10, y=29..31)
    c.hline(5, 10, 30, soil[1])
    c.set(6, 29, soil[0]); c.set(7, 30, soil[2]); c.set(8, 30, stone[1])
    c.hline(4, 11, 31, ink[0])
    c.set(6, 31, soil[1]); c.set(7, 31, soil[0]); c.set(9, 31, stone[1])

    # Left rubble cluster: half-brick + pale mortar lump (x=1..5, y=29..31)
    c.set(1, 30, brk[3]); c.set(2, 30, brk[5]); c.set(3, 30, brk[2])
    c.set(4, 30, conc[4]); c.set(5, 30, soil[2])
    c.set(1, 31, ink[0]); c.set(2, 31, brk[1]); c.set(3, 31, ink[0]); c.set(4, 31, stone[1])

    # Right rubble cluster: broken brick wedge + mortar crumbs (x=10..14, y=30..31)
    c.set(10, 30, conc[3]); c.set(11, 30, brk[4]); c.set(12, 30, brk[2]); c.set(13, 30, stone[3])
    c.set(11, 31, brk[0]);  c.set(12, 31, ink[0]); c.set(13, 31, ink[0]); c.set(14, 31, ink[1])

    return c.save("jp-ogv2-in-ug-rat-hole.png")


# =============================================================================
# 4. jp-ogv2-in-ug-cable-rack.png (32x32, 2x2) - 3-Tier Industrial Cable Rack
# =============================================================================
def gen_ug_cable_rack() -> Path:
    c = Canvas(32, 32)
    steel, kuro, ibushi = R["steel"], R["kuro"], R["ibushi"]
    asph, pav, ink = R["asphalt"], R["pavement"], R["ink"]
    org, roof, cha, brk = R["orange"], R["rooftile"], R["cha"], R["brick"]
    yel, red, blue = R["yellow"], R["red"], R["blue"]

    # --- Recessed Dark Wall Shadow Backdrop Behind Rack Bay (y=3..29, x=2..29) ---
    # Note: y=0..2 between stanchions (x=7..24) remains transparent like legacy silhouette!
    c.rect(2, 4, 29, 29, ink[0])
    # Subtle damp concrete mortar bands visible in gaps between tiers (y=10..11, y=19..20)
    for gy in (10, 11, 19, 20):
        for x in range(7, 25):
            if gy in (10, 19):
                c.set(x, gy, kuro[0])
            else:
                c.set(x, gy, pav[0] if (x % 6 != 0) else ink[0])

    # --- Ground Curb & Rust-Stained Base Shadow (y=29..31, x=0..31) ---
    c.hline(1, 30, 30, ink[0])
    c.hline(0, 31, 31, ink[0])
    c.set(0, 31, ink[1]); c.set(31, 31, ink[1])
    # Open dark gap under center bay at y=29..30 with damp concrete stone tone
    for x in range(7, 25):
        c.set(x, 29, ink[0])
        c.set(x, 30, pav[0] if (x % 4 != 0) else ink[0])

    # --- Two Heavy Vertical Galvanized C-Channel Stanchions (x=2..6 & x=25..29, y=0..30) ---
    for sx in (2, 25):
        is_left = (sx == 2)
        # 3/4 Top end-cap of steel post (y=0..1)
        c.set(sx, 0, steel[2])
        c.set(sx + 1, 0, steel[6] if is_left else steel[5])
        c.set(sx + 2, 0, steel[5] if is_left else steel[4])
        c.set(sx + 3, 0, steel[3])
        c.set(sx + 4, 0, kuro[1])

        c.set(sx, 1, steel[4] if is_left else steel[3])
        c.set(sx + 1, 1, steel[5])
        c.set(sx + 2, 1, steel[3])
        c.set(sx + 3, 1, steel[2])
        c.set(sx + 4, 1, kuro[0])

        # Vertical C-channel body (y=2..29)
        for y in range(2, 30):
            c.set(sx, y, steel[1] if not is_left else steel[2])           # outer left edge
            c.set(sx + 1, y, steel[5] if is_left else steel[4])           # sunlit left flange
            # Slotted recessed center web (punched slot every 3px)
            slot = (y % 3 == 1)
            c.set(sx + 2, y, kuro[0] if slot else steel[2])
            c.set(sx + 3, y, steel[3] if not slot else steel[1])          # inner right flange
            c.set(sx + 4, y, kuro[0])                                     # dark right edge
            # Hex wall-anchor bolts at y=2, 11, 20, 28
            if y in (2, 11, 20, 28):
                c.set(sx + 2, y, steel[6])
                c.set(sx + 3, y, kuro[1])

        # --- Rust Streaks Dripping Under Both Stanchions ("받침 밑 녹물 줄", y=26..31) ---
        c.set(sx + 1, 27, cha[4]);  c.set(sx + 2, 27, roof[3])
        c.set(sx + 1, 28, org[2]);  c.set(sx + 2, 28, cha[3]);  c.set(sx + 3, 28, roof[2])
        c.set(sx, 29, cha[2]);      c.set(sx + 1, 29, org[3]);  c.set(sx + 2, 29, brk[2]); c.set(sx + 3, 29, cha[1])
        c.set(sx + 1, 30, org[2]);  c.set(sx + 2, 30, cha[2]);  c.set(sx + 3, 30, brk[1])
        c.set(sx + 1, 31, cha[1]);  c.set(sx + 2, 31, brk[0])

    # Right-side wall cast shadow of whole rack
    for y in range(4, 31):
        c.shadow(30, y, inner=(y > 8))

    # --- Helper to Paint Each 3/4 Cantilever Cable Tray + Multi-Cable Bundles ---
    # Tier 1: y=3..9, Tier 2: y=12..18, Tier 3: y=21..27
    tiers = [
        (3, 0),   # Tier 1
        (12, 1),  # Tier 2
        (21, 2),  # Tier 3
    ]
    for ty, tidx in tiers:
        # Back tray edge (y = ty)
        c.hline(1, 30, ty, kuro[1])

        # Row ty+1: Thick black armored high-voltage trunk cable at back of 3/4 tray bed
        for x in range(1, 31):
            if x in (1, 30):
                c.set(x, ty + 1, steel[2] if x == 1 else kuro[0])
                continue
            # Ribbed black rubber armor highlights every 3px
            rib = ((x + tidx) % 3 == 0)
            c.set(x, ty + 1, kuro[3] if (rib and x < 23) else (kuro[2] if rib else kuro[1]))

        # Row ty+2: Core shadow groove + braided grey armored steel conduit bundle
        for x in range(1, 31):
            if x in (1, 30):
                c.set(x, ty + 2, steel[3] if x == 1 else kuro[0])
                continue
            braid = ((x + tidx * 2) % 2 == 0)
            if x < 18:
                col = ibushi[5] if braid else steel[3]
            else:
                col = ibushi[4] if braid else steel[2]
            c.set(x, ty + 2, col)

        # Row ty+3: Secondary dark/navy utility multi-core cables nestled in front of tray
        for x in range(1, 31):
            if x in (1, 30):
                c.set(x, ty + 3, steel[4] if x == 1 else kuro[1])
                continue
            twist = ((x + tidx) % 4)
            if tidx == 1 and 8 <= x <= 23:
                col = blue[2] if twist == 0 else (kuro[2] if twist == 2 else asph[1])
            else:
                col = asph[3] if twist == 0 else (kuro[1] if twist != 2 else ibushi[2])
            c.set(x, ty + 3, col)

        # Stainless U-clamp saddles strapping cables across both stanchions (x=3..5 & x=26..28)
        for cx_clamp in (4, 27):
            c.set(cx_clamp, ty + 1, steel[5])
            c.set(cx_clamp, ty + 2, steel[6] if cx_clamp == 4 else steel[4])
            c.set(cx_clamp, ty + 3, steel[3])

        # Color-coded industrial phase-marker & inspection tape bands on cables!
        if tidx == 0:
            c.set(9, ty + 1, yel[4]); c.set(9, ty + 2, yel[3])
            c.set(20, ty + 3, red[4]); c.set(21, ty + 3, red[2])
        elif tidx == 1:
            c.set(12, ty + 2, org[4]); c.set(12, ty + 3, org[3])
            c.set(22, ty + 1, yel[4])
        else:
            c.set(8, ty + 2, red[4])
            c.set(18, ty + 1, blue[4]); c.set(18, ty + 2, blue[3])

        # Row ty+4: Bright 3/4 top rolled-steel front lip of cantilever tray!
        for x in range(1, 31):
            if x == 1:
                col = steel[3]
            elif x == 30:
                col = kuro[1]
            elif x in (3, 4, 26, 27):
                # Protruding cantilever bracket nose caps!
                col = steel[6] if x < 10 else steel[5]
            elif x < 16:
                col = steel[5]
            elif x < 25:
                col = steel[4]
            else:
                col = steel[3]
            c.set(x, ty + 4, col)

        # Row ty+5: Perforated vertical steel tray front flange
        for x in range(1, 31):
            if x == 1:
                col = steel[2]
            elif x == 30:
                col = kuro[0]
            elif x in (4, 27):
                col = steel[5]  # bright bracket bolt head
            elif x in (8, 12, 16, 20, 23):
                col = kuro[1]   # punched tray drainage/tie slot
            else:
                col = steel[3] if x < 18 else steel[2]
            c.set(x, ty + 5, col)
        # Subtle rust stain spotting on Tier 3 flange near stanchions
        if tidx == 2:
            c.set(5, ty + 5, cha[3])
            c.set(26, ty + 5, roof[3])

        # Row ty+6: Crisp cast shadow under steel tray lip
        c.hline(2, 29, ty + 6, kuro[0])

    # --- Prominent Sagging Black Cable Looping Downward ("한 가닥은 아래로 처진다") ---
    # Drops out over Tier 3 lip around x=10, sags smoothly down to y=29..30, returns at x=22!
    sag_pixels = [
        # Coming over Tier 3 front rail (x=10..11, y=24..26)
        (10, 24, kuro[2]), (10, 25, kuro[3]), (11, 25, kuro[1]),
        (11, 26, kuro[3]), (11, 27, kuro[1]),
        # Descending catenary curve (x=12..20, y=27..30) with specular sheen + yellow tag
        (12, 27, steel[4]), (12, 28, kuro[1]),
        (13, 28, kuro[3]),  (13, 29, kuro[1]),
        (14, 28, kuro[2]),  (14, 29, kuro[1]),
        (15, 29, yel[4]),   (15, 30, yel[2]),   # yellow caution tape tag at lowest sag!
        (16, 29, steel[4]), (16, 30, kuro[1]),
        (17, 29, kuro[3]),  (17, 30, kuro[1]),
        (18, 28, kuro[3]),  (18, 29, kuro[1]),
        (19, 28, kuro[2]),  (19, 29, kuro[0]),
        (20, 27, kuro[3]),  (20, 28, kuro[1]),
        # Climbing back into Tier 3 rail (x=21..22, y=25..27)
        (21, 26, kuro[2]),  (21, 27, kuro[0]),
        (22, 25, kuro[2]),  (22, 26, kuro[1]),
    ]
    for sx_p, sy_p, scol in sag_pixels:
        c.set(sx_p, sy_p, scol)

    return c.save("jp-ogv2-in-ug-cable-rack.png")


# =============================================================================
# 5. jp-ogv2-in-wall-clock.png (16x16, 1x1) - Round Residential Wall Clock
# =============================================================================
def gen_wall_clock() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    white, cw, cream, glass = R["white"], R["coolwhite"], R["cream"], R["glass"]
    kuro, steel, red = R["kuro"], R["steel"], R["red"]

    # Hand-crafted 12x12 circular wooden-bezel clock (x=2..13, y=1..12) +
    # 1px 3/4 lower-right case rim depth (y=13) + soft wall cast shadow (x=14 / y=14)
    W0, W1, W2, W3, W4, W5 = dw[0], dw[1], wood[2], wood[3], wood[4], wood[5]
    C5, C6 = cedar[5], cedar[6]
    D6, D5, D4 = white[6], cream[6], white[5]
    S2, S3 = cw[2], cw[3]   # inner bezel shadow on dial
    G6 = glass[6]            # subtle glass cover reflection
    T2 = steel[2]            # crisp hour tick mark
    H0, H1 = kuro[0], kuro[1]
    R3, R4 = red[3], red[4]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0 (1px top breathing room)
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1 (top outer wooden bezel arc - sunlit top-left)
        [_,  _,  _,  _,  _,  W3, C6, C6, C5, W4, W2, _,  _,  _,  _,  _],
        # y=2 (upper wooden bezel + top inner dial rim)
        [_,  _,  _,  W3, C6, C5, S2, T2, S3, D5, C5, W3, _,  _,  _,  _],
        # y=3 (11, 12-hand tip, 1 o'clock)
        [_,  _,  W3, C6, S2, G6, D6, H0, D6, D6, D5, W4, W1, _,  _,  _],
        # y=4 (10 & 2 o'clock + glass sheen)
        [_,  W3, C6, S2, G6, D6, D6, H0, D6, D5, D4, W4, W1, I1, _,  _],
        # y=5 (upper-mid dial)
        [_,  C5, S2, D6, D6, D6, D6, H0, D6, D6, D5, W3, W1, I0, _,  _],
        # y=6 (9 & 3 o'clock ticks + minute/hour hands meeting at center (7,6)!)
        [_,  C5, T2, D6, D6, D6, D6, R3, H0, H0, T2, W3, W0, I0, _,  _],
        # y=7 (sweeping red second-hand tail + lower-mid dial)
        [_,  W4, S3, D6, D6, D6, R4, H1, D6, D5, D4, W2, W0, I0, _,  _],
        # y=8 (8 & 4 o'clock)
        [_,  W3, W4, D5, D6, D6, D6, D5, D5, D4, W3, W2, W0, I0, _,  _],
        # y=9 (7 & 5 o'clock)
        [_,  _,  W2, W4, D5, D5, D5, D4, D4, W4, W2, W1, I0, I1, _,  _],
        # y=10 (6 o'clock tick + lower inner wooden bezel highlight catching top-left light!)
        [_,  _,  _,  W2, W3, C5, D4, T2, C5, W3, W1, W0, I0, _,  _,  _],
        # y=11 (bottom wooden bezel arc)
        [_,  _,  _,  _,  W1, W2, W3, W3, W2, W1, W0, I0, _,  _,  _,  _],
        # y=12 (3/4 bottom cylindrical case thickness!)
        [_,  _,  _,  _,  _,  W0, W1, W1, W0, W0, I0, I1, _,  _,  _,  _],
        # y=13 (soft grounded wall cast shadow beneath clock)
        [_,  _,  _,  _,  _,  _,  I0, I0, I0, I1, _,  _,  _,  _,  _,  _],
        # y=14..15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-in-wall-clock.png")


# =============================================================================
# 6. jp-ogv2-in-wardrobe.png (32x32, 2x2) - Two-Door Recessed-Panel Wardrobe
# =============================================================================
def gen_wardrobe() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    fw, cha = R["floorwood"], R["cha"]
    steel, cw = R["steel"], R["coolwhite"]
    ink = R["ink"]

    # --- Grounded 3/4 Contact Shadow (right side x=30 & floor y=30..31) ---
    for y in range(5, 31):
        c.shadow(30, y, inner=(y >= 10))
    for x in range(3, 31):
        c.shadow(x, 30, inner=True)
        if 4 <= x <= 30:
            c.shadow(x, 31, inner=(x <= 29))

    # --- 3/4 Top Plane of Wardrobe (y=1..8, x=2..29 — 8px / ~27% top plane!) ---
    # Back outer cornice outline (y=1, x=3..28)
    c.hline(3, 28, 1, dw[1])
    c.set(2, 2, dw[1]); c.set(29, 2, dw[0])

    # Sunlit perimeter crown frame & recessed planked top board (y=2..6, x=2..29)
    for y in range(2, 7):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, wood[2] if y > 2 else dw[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif y == 2:
                # Back top molding rail catching top-left light
                c.set(x, y, cedar[6] if x < 14 else (cedar[5] if x < 24 else cedar[4]))
            elif x == 3:
                c.set(x, y, cedar[6] if y < 5 else cedar[5])
            elif x == 28:
                c.set(x, y, wood[4] if y < 5 else wood[3])
            else:
                # Horizontal top plank grain (plank seam at y=4)
                if y == 4:
                    col = wood[4] if (x % 7 == 0) else (cedar[4] if x < 18 else wood[5])
                elif x + y < 16:
                    col = cedar[6] if ((x + y) % 4 != 0) else cedar[5]
                elif x > 22:
                    col = cedar[4] if y == 3 else wood[5]
                else:
                    col = cedar[5] if ((x * 2 + y) % 5 != 0) else fw[4]
                c.set(x, y, col)

    # Molded overhanging front cornice lip (y=7..8, x=2..29)
    c.set(2, 7, wood[3]); c.set(29, 7, dw[1])
    for x in range(3, 29):
        c.set(x, 7, cedar[6] if x < 19 else cedar[5])  # crisp sunlit front-top brow!
    c.set(2, 8, dw[2]); c.set(29, 8, dw[0])
    for x in range(3, 29):
        c.set(x, 8, wood[4] if x < 16 else (wood[3] if x < 25 else wood[2]))

    # Deep 1px cornice overhang shadow cast onto upper cabinet face (y=9, x=2..29)
    c.hline(2, 29, 9, dw[0])
    c.set(3, 9, dw[1])

    # --- Main Cabinet Frame & Twin Recessed Framed Doors (y=10..25, x=2..29) ---
    # Exact symmetric layout across 28px width (x=2..29):
    #   x=2      : left outer darkwood outline
    #   x=3..4   : left vertical frame post (hashira)
    #   x=5..14  : LEFT RECESSED DOOR (10px wide)
    #   x=15..16 : center meeting astragal bead (x=15) + parting seam shadow (x=16)
    #   x=17..26 : RIGHT RECESSED DOOR (10px wide)
    #   x=27..28 : right vertical frame post
    #   x=29     : right outer darkwood outline
    for y in range(10, 26):
        # Outer cabinet stiles
        c.set(2, y, dw[1])
        c.set(3, y, cedar[4] if (y % 5 != 0) else wood[5])   # sunlit left post w/ subtle grain
        c.set(4, y, wood[2] if y > 10 else dw[1])            # inner step casting shadow onto door

        c.set(27, y, wood[4] if y < 22 else wood[3])         # inner right reveal catching top-left light!
        c.set(28, y, wood[2] if (y % 4 != 0) else wood[1])   # shaded right post
        c.set(29, y, dw[0])                                  # dark right outline

        # Center meeting astragal & door parting seam (x=15..16)
        c.set(15, y, cedar[3] if y < 22 else wood[3])
        c.set(16, y, dw[0] if y > 10 else dw[0])

    # Render Left Door (dx0=5..14) and Right Door (dx0=17..26)
    for dx0 in (5, 17):
        dx1 = dx0 + 9
        is_left_door = (dx0 == 5)
        # Door outer rails & stiles (y=10..25)
        for y in range(10, 26):
            for x in range(dx0, dx1 + 1):
                if y == 10:
                    c.set(x, y, dw[2] if is_left_door else dw[1])   # shaded under cornice
                elif y == 25:
                    c.set(x, y, wood[3] if is_left_door else wood[2])
                elif y in (17, 18):
                    # Middle horizontal lock-rail dividing upper & lower door panels
                    if y == 17:
                        c.set(x, y, cedar[4] if (is_left_door and x < dx1) else wood[4])
                    else:
                        c.set(x, y, wood[3] if is_left_door else wood[2])
                elif x == dx0:
                    c.set(x, y, cedar[3] if is_left_door else wood[3])
                elif x == dx1:
                    c.set(x, y, wood[2] if is_left_door else dw[2])

        # Upper Recessed Mitered Wood Panel (x=dx0+1..dx1-1, y=11..16) &
        # Lower Recessed Mitered Wood Panel (x=dx0+1..dx1-1, y=19..24)
        for py0, py1 in [(11, 16), (19, 24)]:
            px0, px1 = dx0 + 1, dx1 - 1  # 8px wide x 6px tall recessed panel
            for y in range(py0, py1 + 1):
                for x in range(px0, px1 + 1):
                    # Recessed inner bevels: top & left dark shadow, bottom & right warm bounce light!
                    if y == py0:
                        col = dw[1]
                    elif x == px0:
                        col = dw[2] if y < py1 else wood[2]
                    elif y == py1:
                        col = cedar[4] if is_left_door else wood[4]
                    elif x == px1:
                        col = wood[4] if is_left_door else wood[3]
                    else:
                        # Rich cathedral wood grain inside panel core (6x4 inner field)
                        rel_x = x - (px0 + 1)  # 0..5
                        rel_y = y - (py0 + 1)  # 0..3
                        arch = abs(rel_x - 2.5) + rel_y * 0.45
                        if arch < 1.3:
                            col = fw[3] if is_left_door else cha[4]
                        elif arch < 2.2:
                            col = cedar[3] if is_left_door else wood[4]
                        else:
                            col = wood[3] if is_left_door else wood[2]
                    c.set(x, y, col)

    # --- Twin Brushed-Steel / Silver Vertical Door Handles (x=13 & x=18, y=16..19) ---
    for hx in (13, 18):
        c.set(hx, 16, cw[5])      # bright top specular glint
        c.set(hx, 17, steel[6])   # polished pull bar upper
        c.set(hx, 18, steel[4])   # pull bar lower
        c.set(hx, 19, steel[2])   # lower escutcheon pin
        # Crisp 1px handle cast shadow onto wood door
        c.set(hx + 1, 17, dw[1])
        c.set(hx + 1, 18, dw[0])
        c.set(hx + 1, 19, dw[1])

    # --- Molded Lower Base Drawer / Waist Plinth & Bracket Feet (y=26..30, x=2..29) ---
    # Projecting waist molding bevel at y=26
    c.set(2, 26, wood[2]); c.set(29, 26, dw[0])
    for x in range(3, 29):
        c.set(x, 26, cedar[5] if x < 16 else (cedar[4] if x < 24 else wood[4]))

    # Recessed lower apron / base rail (y=27..28)
    for y in (27, 28):
        c.set(2, y, dw[1]); c.set(29, y, dw[0])
        for x in range(3, 29):
            if y == 27:
                col = wood[2] if x not in (15, 16) else dw[1]
            else:
                col = wood[3] if x < 18 else wood[2]
            c.set(x, y, col)

    # Sturdy corner bracket feet (x=2..6 & x=25..29, y=29..30) + recessed toe-kick shadow!
    for fx0, fx1, is_lf in [(2, 6, True), (25, 29, False)]:
        c.set(fx0, 29, dw[1]); c.set(fx1, 29, dw[0])
        for x in range(fx0 + 1, fx1):
            c.set(x, 29, wood[3] if is_lf else wood[2])
        c.hline(fx0, fx1, 30, dw[0])
        c.set(fx0 + 1, 30, dw[1] if is_lf else dw[0])

    # Recessed dark shadow under center apron arch (x=7..24, y=29)
    c.hline(7, 24, 29, dw[0])

    return c.save("jp-ogv2-in-wardrobe.png")


def main() -> None:
    outputs = [
        gen_ug_light_emergency(),
        gen_ug_light_off(),
        gen_ug_rat_hole(),
        gen_ug_cable_rack(),
        gen_wall_clock(),
        gen_wardrobe(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
