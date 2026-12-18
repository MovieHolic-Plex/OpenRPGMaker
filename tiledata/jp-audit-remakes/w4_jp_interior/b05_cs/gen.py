#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b05_cs.

Generates 6 Gold-standard 3/4 top-down RPG indoor construction & parking fixtures (`jp-city`):
  1. jp-ogv2-in-cs-puddle.png      (16x16, 1x1) - Foreshortened 3/4 ceiling-leak puddle with damp rim & specular streaks
  2. jp-ogv2-in-cs-barrier.png     (16x32, 1x2) - Seamless horizontal construction barricade (white steel legs + twin hazard rails)
  3. jp-ogv2-in-cs-fire-hose.png   (16x32, 1x2) - Wall-mounted red steel fire hydrant cabinet with glowing red dome beacon
  4. jp-ogv2-in-cs-ladder-down.png (16x48, 1x3) - Concrete slab shaft hatch with hazard coaming curb & protruding aluminum ladder
  5. jp-ogv2-in-cs-ladder-up.png   (16x48, 1x3) - North-wall leaning aluminum ladder rising into dark ceiling slab hatch
  6. jp-ogv2-in-cs-pillar.png      (16x48, 1x3) - Underground parking white concrete pillar with blue zone plaque, corner guards & base grime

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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-cs-puddle.png (16x16, 1x1) - Foreshortened Ceiling-Leak Puddle
# =============================================================================
def gen_puddle() -> Path:
    c = Canvas(16, 16)
    gls = R["glass"]
    til = R["tile"]
    pav = R["pavement"]
    asp = R["asphalt"]
    cw = R["coolwhite"]

    # True 3/4 foreshortened floor puddle (wide horizontal spread x=0..15, y=3..13 + damp splash droplets):
    #   'd' = outer damp concrete seepage halo
    #   'm' = dark wet meniscus border
    #   'n' = recessed north liquid shadow edge
    #   '0' = deepest dark water core
    #   '1' = deep slate-blue water body
    #   '2' = mid reflective water surface
    #   '3' = south meniscus liquid catch-light
    #   'r' = subtle foreshortened ripple / secondary reflection
    #   'h' = bright horizontal reflection streak
    #   's' = crisp specular glint
    grid = [
        "................",  # 00
        "................",  # 01
        "....ddd..ddd.d..",  # 02 irregular damp concrete seepage + tiny droplet
        "..ddmmnnnnmmdd..",  # 03 wet concrete rim + north dark meniscus
        ".dmnn0001100nmd.",  # 04 deep recessed north water edge
        "dmn001hsr1011mmd",  # 05 short upper-left horizontal ceiling-light reflection streak
        "dm001rr0111221md",  # 06 subtle foreshortened ripple arc around drip point
        "dm011111222222md",  # 07 broad reflective dark water pool
        "dm11122222hhs2md",  # 08 crisp short lower-right reflection streak
        ".dm12223322r3md.",  # 09 liquid surface-tension sheen
        ".dmm23333332mmd.",  # 10 south meniscus rim catching overhead light
        "..ddmmmmmmmmdd..",  # 11 wet concrete outer edge
        ".d..dddddddd.d..",  # 12 damp concrete stain + small splash dots
        ".....ddddd......",  # 13
        "................",  # 14
        "................",  # 15
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            elif ch == "d":
                col = pav[1] if ((x + y) % 2 == 0) else asp[2]
            elif ch == "m":
                col = til[0] if y <= 5 else (pav[0] if y >= 11 else asp[1])
            elif ch == "n":
                col = gls[0]
            elif ch == "0":
                col = gls[1] if ((x + y) % 3 != 0) else gls[0]
            elif ch == "1":
                col = til[1] if ((x + y) % 2 == 0) else gls[1]
            elif ch == "2":
                col = gls[2] if ((x * 2 + y) % 3 != 0) else til[2]
            elif ch == "3":
                col = til[3] if x < 9 else gls[3]
            elif ch == "r":
                col = til[4]
            elif ch == "h":
                col = gls[5]
            elif ch == "s":
                col = cw[4] if y < 7 else gls[6]
            else:
                col = til[1]
            c.set(x, y, col)

    return c.save("jp-ogv2-in-cs-puddle.png")


# =============================================================================
# 2. jp-ogv2-in-cs-barrier.png (16x32, 1x2) - Seamless Construction Barricade
# =============================================================================
def gen_barrier() -> Path:
    c = Canvas(16, 32)
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    wht = R["white"]
    cw = R["coolwhite"]
    asp = R["asphalt"]

    # --- Ground contact shadow under & bottom-right of each weighted foot ---
    for lx in (2, 10):
        c.shadow(lx, 31, inner=False)
        c.shadow(lx + 1, 31, inner=True)
        c.shadow(lx + 2, 31, inner=True)
        c.shadow(lx + 3, 31, inner=True)
        c.shadow(lx + 4, 31, inner=False)
        c.shadow(lx + 4, 30, inner=True)
        c.shadow(lx + 4, 29, inner=False)

    # --- Two White Painted Tubular Steel Uprights (x=2..5 and x=10..13) ---
    for lx in (2, 10):
        # Rounded steel post cap peeking 1px above upper plank (y=7)
        c.set(lx, 7, stl[1])
        c.set(lx + 1, 7, wht[6])
        c.set(lx + 2, 7, cw[3])
        c.set(lx + 3, 7, stl[1])

        # Vertical cylindrical white-enameled steel tube (y=16..27) — open center between legs!
        for y in range(16, 28):
            under_rail_shadow = y in (16, 24)
            is_collar = (y == 27)
            if is_collar:
                c.set(lx, y, stl[1])
                c.set(lx + 1, y, stl[5])
                c.set(lx + 2, y, stl[3])
                c.set(lx + 3, y, stl[0])
            elif under_rail_shadow:
                c.set(lx, y, cw[0])
                c.set(lx + 1, y, cw[2])
                c.set(lx + 2, y, cw[1])
                c.set(lx + 3, y, stl[0])
            else:
                c.set(lx, y, cw[0])       # material-tinted cool steel-white left outline
                c.set(lx + 1, y, wht[6])  # crisp top-left cylindrical highlight
                c.set(lx + 2, y, cw[3])   # cool metallic midtone
                c.set(lx + 3, y, stl[1])  # shaded right tubular edge

        # Weighted dark vulcanized-rubber stabilizer foot block (y=28..30, x=lx-1..lx+3 -> 1..5 & 9..13)
        fx0, fx1 = lx - 1, lx + 3
        c.set(fx0, 28, asp[1])
        c.set(fx0 + 1, 28, asp[5])
        c.set(fx0 + 2, 28, asp[4])
        c.set(fx0 + 3, 28, asp[3])
        c.set(fx1, 28, asp[0])

        c.set(fx0, 29, asp[0])
        c.set(fx0 + 1, 29, asp[3])
        c.set(fx0 + 2, 29, asp[2])
        c.set(fx0 + 3, 29, asp[1])
        c.set(fx1, 29, asp[0])

        c.hline(fx0, fx1, 30, kuro[0])

    # --- Seamless Full-Width (x=0..15) 3/4 Hazard Planks ---
    # Stripe period = 8px -> divides 16px evenly so horizontal tiling has ZERO seam!
    def draw_hazard_plank(y_top: int, y_bot: int, phase: int) -> None:
        for y in range(y_top, y_bot + 1):
            y_eff = y if y > y_top + 1 else (y_top + 2)
            for x in range(16):
                yel_band = ((x + y_eff + phase) % 8) < 4
                band_pos = (x + y_eff + phase) % 4
                if y == y_top:
                    c.set(x, y, yel[0] if yel_band else kuro[0])
                elif y == y_top + 1:
                    # 3/4 sunlit top thickness plane of plank
                    c.set(x, y, (yel[5] if band_pos < 3 else yel[4]) if yel_band else kuro[3])
                elif y == y_top + 2:
                    # Crisp front-top highlight crease
                    c.set(x, y, yel[4] if yel_band else kuro[2])
                elif y == y_bot - 1:
                    # Lower shaded bevel of plank
                    c.set(x, y, (yel[2] if band_pos > 0 else org[2]) if yel_band else ink[0])
                elif y == y_bot:
                    c.set(x, y, yel[0] if yel_band else kuro[0])
                else:
                    c.set(x, y, (yel[3] if band_pos == 3 else yel[4]) if yel_band else (kuro[1] if band_pos == 0 else kuro[0]))

        # Subtle single-pixel silver mounting bolt heads aligned over each upright center
        bolt_y = (y_top + y_bot) // 2
        for bx in (3, 11):
            c.set(bx, bolt_y, cw[5])

    draw_hazard_plank(8, 15, phase=0)
    draw_hazard_plank(18, 23, phase=2)

    return c.save("jp-ogv2-in-cs-barrier.png")


# =============================================================================
# 3. jp-ogv2-in-cs-fire-hose.png (16x32, 1x2) - Wall Fire Hydrant Cabinet
# =============================================================================
def gen_fire_hose() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    stl = R["steel"]
    wht = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]

    # --- Wall & Floor Contact Shadow (right side x=15 & bottom y=31) ---
    for y in range(10, 32):
        c.shadow(15, y, inner=(12 <= y <= 30))
    for x in range(2, 16):
        c.shadow(x, 31, inner=(3 <= x <= 14))

    # --- Top Glowing Red Hydrant Indicator Beacon (赤色表示灯, x=5..10, y=1..7) ---
    # Steel conduit neck & chrome base collar (y=6..7)
    c.set(6, 6, stl[2]); c.set(7, 6, stl[6]); c.set(8, 6, stl[4]); c.set(9, 6, stl[1])
    c.set(6, 7, stl[1]); c.set(7, 7, stl[4]); c.set(8, 7, stl[2]); c.set(9, 7, kuro[0])

    # Rounded illuminated ruby-red dome (y=1..5, x=5..10) — unmistakably glowing RED!
    c.hline(6, 9, 1, red[1])
    c.set(6, 1, red[3]); c.set(7, 1, red[4])
    c.set(5, 2, red[1]); c.set(6, 2, red[5]); c.set(7, 2, wht[6]); c.set(8, 2, red[4]); c.set(9, 2, red[3]); c.set(10, 2, mpl[1])
    c.set(5, 3, red[1]); c.set(6, 3, red[4]); c.set(7, 3, org[4]); c.set(8, 3, red[4]); c.set(9, 3, red[3]); c.set(10, 3, mpl[1])
    c.set(5, 4, mpl[1]); c.set(6, 4, red[3]); c.set(7, 4, red[4]); c.set(8, 4, red[3]); c.set(9, 4, red[2]); c.set(10, 4, mpl[0])
    c.set(5, 5, mpl[0]); c.set(6, 5, red[2]); c.set(7, 5, red[3]); c.set(8, 5, red[2]); c.set(9, 5, mpl[2]); c.set(10, 5, mpl[0])

    # --- 3/4 Steel Fire Hydrant Cabinet Body (x=1..14, y=8..30) ---
    # 1) 3/4 Top Roof Plane of Wall Cabinet (y=8..11, x=1..14)
    c.hline(1, 14, 8, mpl[0])
    c.hline(2, 10, 8, red[0])
    for y in (9, 10):
        c.set(1, y, red[1])
        for x in range(2, 13):
            if 6 <= x <= 9 and y == 9:
                c.set(x, y, red[5])  # subtle red lamp glow spilled onto cabinet top
            elif x < 8:
                c.set(x, y, red[4])
            else:
                c.set(x, y, red[3])
        c.set(13, y, mpl[3])
        c.set(14, y, mpl[0])

    # Sunlit front-top cabinet lip (y=11) + overhang shadow groove (y=12)
    c.set(1, 11, red[2])
    for x in range(2, 13):
        c.set(x, 11, red[5] if x < 9 else red[4])
    c.set(13, 11, red[2])
    c.set(14, 11, mpl[0])

    # 2) Outer Steel Frame + 3/4 Shaded Right Side Wall (y=12..30, x=1..14)
    for y in range(12, 30):
        c.set(1, y, red[1] if y < 22 else mpl[1])   # left crimson outline
        c.set(2, y, red[4] if y < 24 else red[3])   # lit left cabinet frame
        c.set(12, y, red[2] if y < 22 else mpl[3])  # right front frame stile
        c.set(13, y, mpl[2] if y < 20 else mpl[1])  # 3/4 right side cabinet depth
        c.set(14, y, mpl[0])                        # dark crimson right outline

    c.hline(2, 12, 12, mpl[1])  # top overhang shadow seam

    # 3) Single Tall Recessed Steel Door Panel (y=13..28, x=3..11) — faithful to spec, zero pareidolia!
    c.hline(3, 11, 13, mpl[0])  # deep recessed top door seam
    for y in range(14, 28):
        c.set(3, y, mpl[1])                         # recessed left door shadow seam
        c.set(11, y, red[3] if y < 24 else mpl[3])  # inner right edge catch-light
        for x in range(4, 11):
            if x + y < 23:
                col = red[3]
            elif x + y < 30:
                col = red[2]
            else:
                col = mpl[3]
            c.set(x, y, col)
    c.hline(3, 11, 28, mpl[1])  # bottom door seam

    # Crisp Horizontal White Reflective Band across upper-middle of door (NO text! y=17..18, x=4..10)
    c.hline(4, 10, 16, mpl[2])
    for x in range(4, 11):
        c.set(x, 17, wht[6] if x < 9 else wht[5])
        c.set(x, 18, cw[4] if x < 8 else cw[3])
    c.hline(4, 10, 19, mpl[1])

    # Single Circular Alarm Transmitter Push-Button (発信機) off-center above white band (x=9..10, y=14..15)
    c.set(9, 14, stl[5]); c.set(10, 14, red[4])
    c.set(9, 15, stl[3]); c.set(10, 15, mpl[1])

    # Recessed Vertical Chrome Lever Latch Handle on right side of door (x=9..10, y=21..24)
    c.rect(9, 21, 10, 24, kuro[1])
    c.set(10, 21, wht[6])
    c.set(10, 22, stl[6])
    c.set(10, 23, stl[4])
    c.set(10, 24, stl[2])

    # Subtle Embossed Ventilation Louver Slits near bottom-left of door (x=5..7, y=25..26)
    c.hline(5, 7, 25, mpl[1])
    c.hline(5, 7, 26, red[3])

    # Two Steel Piano Hinges on left door seam (x=3, y=16 & y=25)
    for hy in (16, 25):
        c.set(3, hy, stl[4])
        c.set(3, hy + 1, stl[2])

    # Lower cabinet frame & grounded base outline (y=29..30)
    c.hline(2, 12, 29, mpl[2])
    c.set(2, 29, red[2]); c.set(13, 29, mpl[1])
    c.hline(1, 14, 30, mpl[0])

    return c.save("jp-ogv2-in-cs-fire-hose.png")


# =============================================================================
# 4. jp-ogv2-in-cs-ladder-down.png (16x48, 1x3) - Slab Hatch & Ladder Down
# =============================================================================
def gen_ladder_down() -> Path:
    c = Canvas(16, 48)
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    yel = R["yellow"]
    kuro = R["kuro"]
    ink = R["ink"]
    con = R["concrete"]
    asp = R["asphalt"]

    # TILE CONTRACT:
    #   y=0..15  (dy=-1): 1m protruding aluminum ladder top rising out of slab hatch
    #   y=16..31 (dy=0) : Rectangular slab opening framed by diagonal hazard coaming curb
    #   y=32..47 (dy=+1): Walkable front landing tile (y=32 curb base, y=33 contact shadow, y=34..47 clear!)

    # --- 1) Raised Concrete Safety Coaming Curb with True Diagonal Hazard Stripes (y=14..32, x=0..15) ---
    for x in range(1, 16):
        c.shadow(x, 33, inner=(2 <= x <= 14))

    # Back top rim of coaming curb (y=14..16, x=0..15) — period 4px diagonal stripes
    for x in range(16):
        s15 = ((x + 15) % 4) < 2
        s16 = ((x + 16) % 4) < 2
        c.set(x, 14, yel[0] if s15 else kuro[0])
        c.set(x, 15, yel[4] if s15 else kuro[2])
        c.set(x, 16, yel[3] if s16 else kuro[1])

    # Left & Right 3/4 Curb Walls (x=0..2 and x=13..15, y=15..31) — period 4px diagonal slant across 2px width!
    for y in range(15, 32):
        # Left curb (x=0 outline, x=1..2 diagonal stripes)
        s_l1 = ((1 + y) % 4) < 2
        s_l2 = ((2 + y) % 4) < 2
        c.set(0, y, yel[0] if s_l1 else kuro[0])
        c.set(1, y, yel[5] if s_l1 else kuro[2])
        c.set(2, y, yel[3] if s_l2 else kuro[1])

        # Right curb (x=13..14 diagonal stripes, x=15 shaded outline)
        s_r1 = ((13 + y) % 4) < 2
        s_r2 = ((14 + y) % 4) < 2
        c.set(13, y, yel[3] if s_r1 else kuro[1])
        c.set(14, y, yel[4] if s_r2 else kuro[2])
        c.set(15, y, kuro[0])

    # --- 2) Interior Concrete Slab Cutout & Dark Descending Shaft (x=3..12, y=17..28) ---
    # 3/4 Perspective North Inner Concrete Slab Thickness Wall (y=17..20, x=3..12)
    c.hline(3, 12, 17, kuro[0])
    for x in range(3, 13):
        c.set(x, 18, con[3] if x < 9 else con[2])
        c.set(x, 19, con[2] if x < 8 else con[1])
        c.set(x, 20, con[0])
    c.set(7, 19, con[0])  # subtle concrete tie-hole dimple

    # Deep pitch-dark lower-floor shaft abyss (y=21..28, x=3..12)
    for y in range(21, 29):
        for x in range(3, 13):
            c.set(x, y, kuro[0] if (y >= 23 or x >= 8) else ink[0])

    # --- 3) Extruded Aluminum Ladder Rising 1m Above Slab & Descending Into Shaft ---
    # Left aluminum box-rail: x=3..5, Right aluminum box-rail: x=10..12, y=2..28
    for lx in (3, 10):
        # Molded black/slate non-slip rubber top end cap (y=2..4)
        c.set(lx, 2, asp[0]); c.set(lx + 1, 2, asp[4]); c.set(lx + 2, 2, asp[1])
        c.set(lx, 3, asp[1]); c.set(lx + 1, 3, asp[3]); c.set(lx + 2, 3, asp[0])
        c.hline(lx, lx + 2, 4, stl[0])

        # Extruded brushed-aluminum side rails (y=5..28) darkening smoothly into the shaft
        for y in range(5, 29):
            if y < 18:
                c.set(lx, y, stl[0] if lx == 3 else stl[1])
                c.set(lx + 1, y, cw[5] if lx == 3 else stl[6])
                c.set(lx + 2, y, stl[3] if lx == 3 else stl[1])
            elif y < 22:
                c.set(lx, y, kuro[0])
                c.set(lx + 1, y, stl[4] if lx == 3 else stl[3])
                c.set(lx + 2, y, stl[1])
            elif y < 26:
                c.set(lx, y, kuro[0])
                c.set(lx + 1, y, stl[2])
                c.set(lx + 2, y, kuro[1])
            else:
                c.set(lx, y, kuro[0])
                c.set(lx + 1, y, kuro[2] if y == 26 else kuro[1])
                c.set(lx + 2, y, kuro[0])

    # Horizontal Ribbed Aluminum Rungs (x=6..9): 2 above floor (y=7, 12) + 2 descending inside pit (y=18, 23)
    for ry, in_pit in [(7, 0), (12, 0), (18, 1), (23, 2)]:
        for x in range(6, 10):
            if in_pit == 0:
                c.set(x, ry, cw[5] if x < 8 else stl[6])
                c.set(x, ry + 1, stl[2] if x == 6 else stl[3])
            elif in_pit == 1:
                c.set(x, ry, stl[4] if x < 8 else stl[3])
                c.set(x, ry + 1, stl[1])
            else:
                c.set(x, ry, stl[2] if x < 8 else kuro[2])
                c.set(x, ry + 1, kuro[0])
        if in_pit == 0:
            c.set(4, ry, wht[6]); c.set(11, ry, cw[5])
            c.set(5, ry + 1, stl[0]); c.set(10, ry + 1, stl[0])

    # --- 4) Front 3/4 Hazard Coaming Curb Wall (y=29..32, x=0..15) ---
    for x in range(16):
        s_top = ((x + 29) % 4) < 2
        s_f1 = ((x + 30) % 4) < 2
        s_f2 = ((x + 31) % 4) < 2
        if x in (0, 15):
            c.set(x, 29, kuro[0])
            c.set(x, 30, kuro[0])
            c.set(x, 31, con[0])
            c.set(x, 32, kuro[0])
        else:
            c.set(x, 29, (yel[5] if x < 10 else yel[4]) if s_top else kuro[2])
            c.set(x, 30, yel[4] if s_f1 else kuro[1])
            if x in (1, 14):
                c.set(x, 31, con[2] if x == 1 else con[1])
            else:
                c.set(x, 31, (yel[2] if x > 9 else yel[3]) if s_f2 else kuro[0])
            c.set(x, 32, con[0] if x in (1, 2, 13, 14) else kuro[0])

    return c.save("jp-ogv2-in-cs-ladder-down.png")


# =============================================================================
# 5. jp-ogv2-in-cs-ladder-up.png (16x48, 1x3) - North-Wall Ladder to Ceiling
# =============================================================================
def gen_ladder_up() -> Path:
    c = Canvas(16, 48)
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    con = R["concrete"]
    yel = R["yellow"]
    kuro = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]

    # --- 1) Overhead Ceiling Concrete Slab Hatch Opening (y=0..8, x=1..14) ---
    c.hline(1, 14, 0, con[0])
    # North inner concrete cut face (y=1) + deep dark ceiling void (y=2..6)
    c.set(1, 1, con[1]); c.set(14, 1, con[0])
    for x in range(2, 14):
        c.set(x, 1, con[2] if x < 9 else con[1])
    for y in range(2, 7):
        c.set(1, y, con[1] if y < 5 else con[0])
        c.set(14, y, con[0])
        for x in range(2, 14):
            c.set(x, y, kuro[0] if y <= 4 else ink[0])

    # Ceiling hatch lower concrete beam collar & corner hazard tabs (y=7..8, x=1..14)
    for x in range(1, 15):
        if x in (1, 14):
            c.set(x, 7, con[0])
            c.set(x, 8, ink[0])
        elif x in (2, 13):
            c.set(x, 7, yel[4] if x == 2 else yel[3])
            c.set(x, 8, con[0])
        else:
            c.set(x, 7, con[3] if x < 9 else con[2])
            c.set(x, 8, con[0])

    # --- 2) 3D Wall-Standoff Cast Shadow Behind Leaning Ladder (y=9..47) ---
    for y in range(9, 47):
        c.shadow(6, y, inner=False)
        c.shadow(14, y, inner=True)

    # Steel Wall-Anchor Standoff Brackets bolting ladder near ceiling (y=11..12, x=1 & x=14)
    c.set(1, 11, stl[3]); c.set(1, 12, stl[1])
    c.set(14, 11, stl[2]); c.set(14, 12, stl[0])

    # --- 3) Twin Extruded Aluminum Box-Channel Rails (x=2..5 & x=10..13, y=2..45) ---
    for lx in (2, 10):
        for y in range(2, 46):
            if y <= 4:
                c.set(lx, y, kuro[0])
                c.set(lx + 1, y, stl[2] if y <= 3 else stl[4])
                c.set(lx + 2, y, kuro[2] if y <= 3 else stl[2])
                c.set(lx + 3, y, kuro[0])
            elif y <= 7:
                c.set(lx, y, stl[0])
                c.set(lx + 1, y, stl[5])
                c.set(lx + 2, y, stl[3])
                c.set(lx + 3, y, stl[1])
            else:
                c.set(lx, y, stl[0])
                c.set(lx + 1, y, cw[5] if lx == 2 else stl[6])
                c.set(lx + 2, y, stl[4] if (y % 5 != 0) else stl[5])
                c.set(lx + 3, y, stl[1])

    # --- 4) Ribbed Non-Slip Square Aluminum Rungs (x=6..9) ---
    rung_ys = [4, 9, 14, 19, 24, 29, 34, 39, 44]
    for ry in rung_ys:
        in_void = (ry == 4)
        for x in range(6, 10):
            if in_void:
                c.set(x, ry, stl[3] if x < 8 else stl[2])
                c.set(x, ry + 1, kuro[1])
            else:
                if x == 6:
                    c.set(x, ry, stl[5])
                elif x in (7, 8):
                    c.set(x, ry, cw[5] if x == 7 else stl[6])
                else:
                    c.set(x, ry, stl[5])
                c.set(x, ry + 1, stl[1] if x in (6, 9) else stl[2])
                if ry + 2 <= 45 and x >= 7:
                    c.shadow(x, ry + 2, inner=False)
        if not in_void:
            c.set(4, ry, wht[6])
            c.set(12, ry, cw[5])

    # --- 5) Heavy Pivoting Anti-Slip Rubber/Amber Safety Shoes at Floor (y=45..47) ---
    for lx in (2, 10):
        c.set(lx, 45, yel[1])
        c.set(lx + 1, 45, yel[4])
        c.set(lx + 2, 45, yel[3])
        c.set(lx + 3, 45, kuro[1])

        c.set(lx, 46, asp[0])
        c.set(lx + 1, 46, asp[4])
        c.set(lx + 2, 46, asp[2])
        c.set(lx + 3, 46, asp[0])

        c.hline(lx, lx + 3, 47, kuro[0])
        c.shadow(lx + 4, 47, inner=True)

    return c.save("jp-ogv2-in-cs-ladder-up.png")


# =============================================================================
# 6. jp-ogv2-in-cs-pillar.png (16x48, 1x3) - Underground Parking Concrete Pillar
# =============================================================================
def gen_pillar() -> Path:
    c = Canvas(16, 48)
    wht = R["white"]
    cw = R["coolwhite"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    blu = R["blue"]
    nvy = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]

    # --- Ground Contact Shadow at Right Base (x=15, y=43..47) ---
    for y in range(43, 48):
        c.shadow(15, y, inner=(y >= 45))

    # --- 1) Overhead Ceiling Concrete Beam / Haunch Capital (y=0..3, x=0..15) ---
    for x in range(16):
        if x in (0, 15):
            c.set(x, 0, con[0])
            c.set(x, 1, con[1] if x == 0 else con[0])
            c.set(x, 2, con[0])
            c.set(x, 3, kuro[0])
        else:
            c.set(x, 0, con[3] if x < 10 else con[2])
            c.set(x, 1, con[4] if x < 6 else (con[3] if x < 12 else con[2]))
            c.set(x, 2, con[2] if x < 11 else con[1])
            c.set(x, 3, con[0])

    # --- 2) 3/4 Chamfered White-Painted Concrete Column Shaft (y=4..47, x=1..14) ---
    #   x=1      : left concrete outline
    #   x=2..3   : sunlit left bevel (`wht[6]` / `wht[5]`)
    #   x=4..10  : smooth architectural white-painted concrete front face (`wht[4]` -> `wht[3]`)
    #   x=11..13 : shaded 3/4 right concrete side plane (`con[3]` -> `con[2]` -> `con[1]`)
    #   x=14     : dark right concrete outline (`con[0]`)
    for y in range(4, 47):
        beam_shd = 2 if y == 4 else (1 if y == 5 else 0)
        grime = 3 if y >= 45 else (2 if y >= 43 else (1 if y >= 40 else 0))

        c.set(1, y, pav[1] if grime >= 2 else con[1])
        c.set(14, y, pav[0] if grime >= 2 else con[0])

        for x in range(2, 14):
            if x in (2, 3):
                idx = max(1, 6 - beam_shd - grime - (0 if x == 2 else 1))
                col = wht[idx] if grime < 2 else con[max(2, idx)]
            elif x <= 10:
                base_idx = 5 if x < 6 else (4 if x < 9 else 3)
                idx = max(1, base_idx - beam_shd - grime)
                if grime >= 3:
                    col = pav[2] if (x % 2 == 0) else pav[1]
                elif grime == 2:
                    col = con[3] if x < 8 else pav[2]
                elif grime == 1:
                    col = con[5] if x < 8 else con[4]
                else:
                    col = wht[idx]
            else:
                r_idx = 3 if x == 11 else (2 if x == 12 else 1)
                idx = max(0, r_idx - (1 if beam_shd > 0 else 0) - (1 if grime >= 2 else 0))
                col = pav[max(0, idx)] if grime >= 2 else con[idx]
            c.set(x, y, col)

    # Clean Horizontal Formwork Joint Seams & Tie-Rod Plugs (y=19 & y=26)
    for sy in (19, 26):
        for x in range(2, 11):
            c.set(x, sy, wht[3] if x < 7 else wht[2])
        for x in range(11, 14):
            c.set(x, sy, con[1])
    for tx, ty in [(5, 22), (9, 22), (12, 22)]:
        c.set(tx, ty, wht[2] if tx < 11 else con[1])

    # --- 3) Upper Blue Parking Zone Plaque (NO digits/letters! y=9..16, x=4..10) ---
    c.hline(5, 11, 17, wht[2])
    c.vline(11, 10, 16, con[2])
    c.rect(4, 9, 10, 16, blu[0])
    c.hline(4, 9, 9, nvy[1])
    for y in range(10, 16):
        for x in range(5, 10):
            if y == 10:
                col = cw[5] if x < 8 else blu[5]
            elif x + y <= 17:
                col = blu[4]
            elif x + y <= 20:
                col = blu[3]
            else:
                col = blu[2]
            c.set(x, y, col)
    c.set(5, 12, blu[5])
    c.set(6, 11, cw[4])
    c.set(8, 14, blu[4])

    # --- 4) Lower Two-Corner Rubber Hazard Bumper Guards (y=29..44) ---
    # Top 3/4 rubber cap bevel on both protruding corner guards (y=29)
    for gx0, gx1 in [(1, 5), (9, 13)]:
        for x in range(gx0, gx1 + 1):
            if x in (1, 13):
                c.set(x, 29, kuro[0])
            else:
                c.set(x, 29, yel[5] if (x % 2 == 0) else kuro[3])

    for y in range(30, 45):
        # Subtle vertical cast shadow of left rubber guard onto concrete center at x=6
        c.set(6, y, pav[2] if y >= 41 else con[4])

        # Left corner guard (x=1..5): clean `/` 45-degree hazard stripes (period 6)
        for x in range(1, 6):
            s = ((x + y) % 6) < 3
            if x == 1:
                c.set(x, y, yel[0] if s else kuro[0])
            elif s:
                if y >= 43:
                    col = yel[2] if x == 5 else yel[3]
                elif x == 2:
                    col = yel[5]
                elif x in (3, 4):
                    col = yel[4]
                else:
                    col = yel[3]
            else:
                col = kuro[2] if x == 2 else (kuro[1] if x < 5 else kuro[0])
            c.set(x, y, col)

        # Right corner guard (x=9..13): wraps across front face (x=9..11) onto 3/4 right side (x=12..13)
        for x in range(9, 14):
            phase = (11 - x + y) if x <= 11 else (x - 11 + y)
            s = (phase % 6) < 3
            if x == 9:
                c.set(x, y, yel[3] if s else kuro[1])
            elif x <= 11:
                if s:
                    col = yel[2] if y >= 43 else (yel[4] if x == 10 else yel[3])
                else:
                    col = kuro[1] if x == 10 else kuro[0]
                c.set(x, y, col)
            else:
                if s:
                    col = org[1] if (y >= 43 or x == 13) else yel[2]
                else:
                    col = kuro[0]
                c.set(x, y, col)

    # --- 5) Heavy Garage Base Plinth, Tire-Scuff & Moisture Stain (y=45..47, x=1..14) ---
    for x in range(2, 14):
        if x < 5:
            c.set(x, 45, pav[3] if x == 2 else pav[2])
            c.set(x, 46, pav[1] if x != 3 else asp[2])
        elif x <= 10:
            c.set(x, 45, pav[2] if (x % 2 == 0) else asp[3])
            c.set(x, 46, asp[1] if x != 7 else pav[1])
        else:
            c.set(x, 45, asp[2] if x == 11 else asp[1])
            c.set(x, 46, asp[0])

    c.hline(1, 14, 47, pav[0])
    c.set(13, 47, asp[0]); c.set(14, 47, kuro[0])

    return c.save("jp-ogv2-in-cs-pillar.png")


def main() -> None:
    outputs = [
        gen_puddle(),
        gen_barrier(),
        gen_fire_hose(),
        gen_ladder_down(),
        gen_ladder_up(),
        gen_pillar(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
