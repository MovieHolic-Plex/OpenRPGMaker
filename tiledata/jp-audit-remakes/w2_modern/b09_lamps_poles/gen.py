#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern / b09_lamps_poles.

Generates 6 Gold-standard 3/4 top-down RPG urban lamps, utility pole & crosswalk signals:
  1. mc-ogv2-prop-park-lamp-a.png   (16x32, 1x2) - Classic Tokyo park globe lamp post
  2. mc-ogv2-prop-park-lamp-b.png   (16x32, 1x2) - Historic bronze/verdigris Victorian hexagonal park lantern
  3. mc-ogv2-prop-park-lamp-c.png   (16x32, 1x2) - Sleek contemporary LED cylindrical park bollard/post lamp
  4. mc-ogv2-prop-pole-a.png        (16x80, 1x5) - Iconic Japanese concrete utility pole (denchu + henatsuki)
  5. mc-ogv2-anim-ped-signal-ew.png (16x48, 1x3) - Japanese pedestrian signal (E-W side-bracket, glowing green)
  6. mc-ogv2-anim-ped-signal-ns.png (16x48, 1x3) - Japanese pedestrian signal (N-S front-facing, glowing red + button)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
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

    def row(self, x0: int, y: int, cols: list[tuple[int, int, int, int]]) -> None:
        for i, col in enumerate(cols):
            self.set(x0 + i, y, col)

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
# 1. mc-ogv2-prop-park-lamp-a.png (16x32, 1x2)
#    Classic Tokyo park globe lamp post: dark slate fluted iron post, warm
#    glowing frosted-glass spherical globe with metallic finial cap, bolted base
# =============================================================================
def gen_park_lamp_a() -> Path:
    c = Canvas(16, 32)
    kuro, steel, kawara = R["kuro"], R["steel"], R["kawara"]
    white, cream, yel, org, cha = R["white"], R["cream"], R["yellow"], R["orange"], R["cha"]

    # --- Ground contact shadow (bottom-right, y=28..31) ---
    for x in range(4, 14):
        c.shadow(x, 30, inner=(5 <= x <= 12))
    for x in range(6, 13):
        c.shadow(x, 31, inner=(x <= 10))
    c.shadow(13, 28, inner=False)
    c.shadow(13, 29, inner=True)
    c.shadow(14, 29, inner=False)
    c.shadow(14, 30, inner=False)

    # --- Top Metallic Finial Spire & 3/4 Dome Cap (y=1..3) ---
    c.row(7, 1, [steel[5], kuro[3]])
    c.row(5, 2, [kuro[2], steel[6], white[5], steel[4], kuro[3], kuro[1]])
    c.row(4, 3, [kuro[2], kuro[5], steel[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]])

    # --- Warm Frosted-Glass Spherical Globe (y=4..10, x=3..12) ---
    # 3/4 spherical shading: hot top-left core -> warm cream/golden glow -> amber rim
    c.row(4, 4, [cha[3], cream[6], white[6], cream[6], yel[5], cream[4], cream[2], cha[1]])
    c.row(3, 5, [cha[2], cream[5], white[6], white[6], cream[6], yel[5], org[5], cream[3], cha[3], kuro[1]])
    c.row(3, 6, [cha[2], yel[5], white[6], cream[6], yel[5], yel[4], org[5], org[4], cha[3], kuro[1]])
    c.row(3, 7, [cha[2], yel[5], cream[6], yel[5], org[5], yel[4], org[4], org[3], cha[2], kuro[1]])
    c.row(3, 8, [cha[1], org[5], yel[5], yel[4], org[4], org[4], org[3], cha[4], cha[2], kuro[0]])
    c.row(4, 9, [cha[2], org[4], yel[4], org[4], org[3], org[2], cha[3], kuro[1]])
    c.row(5, 10, [cha[2], org[3], org[4], org[3], cha[3], kuro[1]])

    # --- Cast-Iron Fitter Cup & Moulded Neck Collar (y=11..13) ---
    # Upward-cupping iron holder catching warm golden bounce light on inner rim
    c.row(4, 11, [kuro[2], cha[5], kuro[5], cha[4], kuro[3], kuro[2], kuro[1], kuro[0]])
    c.row(5, 12, [kuro[1], steel[4], kawara[5], kuro[3], kuro[2], kuro[0]])
    c.row(6, 13, [kuro[1], kawara[4], kuro[2], kuro[0]])

    # --- Dark Slate Fluted Cast-Iron Post (y=14..24, x=6..9) ---
    for y in range(14, 25):
        if y == 18:
            # Mid-post decorative cast-iron astragal ring (3/4 top bevel)
            c.row(5, y, [kuro[2], steel[5], kawara[6], kuro[4], kuro[2], kuro[0]])
        elif y == 19:
            # Under-ring cast shadow
            c.row(6, y, [kuro[0], kuro[2], kuro[1], kuro[0]])
        else:
            # Fluted slate post: bright left-center flute + grooved right flute
            flute_hi = steel[4] if (y % 3 != 0) else kawara[5]
            flute_mid = kuro[3] if (y % 2 == 0) else kawara[3]
            c.row(6, y, [kuro[1], flute_hi, flute_mid, kuro[0]])

    # --- Stepped Bell Pedestal & Bolted Flange Base (y=25..29) ---
    # 3/4 upper bell collar
    c.row(5, 25, [kuro[2], steel[5], kawara[5], kuro[4], kuro[2], kuro[0]])
    # Fluted octagonal pedestal body with tiny inspection panel seam
    c.row(5, 26, [kuro[1], kawara[4], kuro[4], kuro[2], kuro[1], kuro[0]])
    c.row(4, 27, [kuro[2], steel[4], kawara[4], kuro[3], kuro[3], kuro[2], kuro[1], kuro[0]])
    # 3/4 Bolted circular/octagonal base flange top surface (4 visible anchor bolts!)
    c.row(3, 28, [kuro[2], steel[6], kuro[4], kuro[3], steel[5], kuro[3], kuro[2], steel[4], kuro[1], kuro[0]])
    # Thick grounded iron base lip
    c.row(3, 29, [kuro[1], kuro[2], kuro[1], kuro[1], kuro[1], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0]])

    return c.save("mc-ogv2-prop-park-lamp-a.png")


# =============================================================================
# 2. mc-ogv2-prop-park-lamp-b.png (16x32, 1x2)
#    Historic bronze/verdigris Victorian-style Japanese park lantern post:
#    warm golden glass hexagonal lantern head, decorative collar & stepped pedestal
# =============================================================================
def gen_park_lamp_b() -> Path:
    c = Canvas(16, 32)
    mid, cha, straw, dw = R["midori"], R["cha"], R["straw"], R["darkwood"]
    white, yel, org, stone, flag = R["white"], R["yellow"], R["orange"], R["stone"], R["flagstone"]

    # --- Ground contact shadow (bottom-right, y=28..31) ---
    for x in range(4, 14):
        c.shadow(x, 30, inner=(5 <= x <= 12))
    for x in range(5, 13):
        c.shadow(x, 31, inner=(x <= 10))
    c.shadow(13, 28, inner=False)
    c.shadow(13, 29, inner=True)
    c.shadow(14, 29, inner=False)
    c.shadow(14, 30, inner=False)

    # --- Verdigris & Antique Bronze Hexagonal Pitched Lantern Roof (y=0..4) ---
    c.row(7, 0, [straw[4], mid[2]])  # brass finial tip
    c.row(6, 1, [mid[2], mid[6], mid[4], mid[1]])  # cupola vent cap
    # 3/4 sloped hexagonal copper-patina roof facets with antique bronze ribs
    c.row(4, 2, [mid[2], mid[5], mid[6], straw[4], mid[5], mid[4], mid[3], mid[1]])
    c.row(3, 3, [mid[1], mid[4], mid[6], mid[5], straw[3], mid[4], mid[3], straw[2], mid[2], mid[0]])
    # Overhanging hexagonal eave cornice + corner finial droplets
    c.row(2, 4, [straw[3], mid[2], straw[4], mid[3], mid[2], straw[3], mid[2], mid[1], mid[1], mid[0], dw[1], straw[2]])

    # --- Tapered Hexagonal Golden-Glass Lantern Head (y=5..11) ---
    # 3 visible facets separated by vertical bronze muntin bars (x=3, 6, 9, 12 -> tapering at y=10..11)
    c.row(3, 5, [dw[1], yel[4], yel[5], cha[2], yel[5], white[6], cha[2], org[4], org[3], mid[0]])
    c.row(3, 6, [dw[1], yel[5], white[6], cha[2], white[6], yel[5], cha[2], yel[4], org[3], mid[0]])
    c.row(3, 7, [mid[1], yel[5], yel[4], cha[3], white[6], yel[5], cha[2], org[4], org[3], mid[0]])
    c.row(3, 8, [mid[1], org[5], yel[4], cha[2], yel[5], org[5], cha[2], org[4], org[2], mid[0]])
    c.row(3, 9, [mid[0], org[4], org[5], cha[2], org[5], org[4], cha[1], org[3], org[2], dw[0]])
    # Tapered lower hexagonal glass skirt (x=4..11)
    c.row(4, 10, [mid[1], org[4], cha[2], yel[4], org[4], cha[1], org[3], dw[0]])
    c.row(4, 11, [mid[1], cha[4], straw[3], cha[5], straw[3], cha[3], mid[1], mid[0]])

    # --- Victorian Lamplighter Crossbar & Scrollwork Collar (y=12..14) ---
    # Iconic Meiji/Victorian horizontal ladder rest bar with brass end knobs
    c.row(2, 12, [straw[5], mid[3], mid[4], straw[4], cha[5], straw[3], mid[3], mid[2], mid[1], straw[3]])
    c.row(4, 13, [mid[1], straw[3], mid[4], cha[3], mid[2], straw[2], mid[1], dw[0]])
    c.row(5, 14, [mid[1], mid[4], straw[3], mid[2], mid[1], mid[0]])

    # --- Aged Bronze & Verdigris Column Post (y=15..23, x=6..9) ---
    for y in range(15, 24):
        if y == 18:
            # Antique brass decorative ring band
            c.row(5, y, [cha[2], straw[4], straw[5], cha[4], cha[2], dw[0]])
        elif y == 19:
            c.row(6, y, [dw[1], mid[3], cha[2], mid[0]])
        else:
            patina = mid[4] if (y % 2 == 0) else mid[5]
            bronze_core = cha[3] if (y % 3 != 0) else mid[2]
            c.row(6, y, [mid[1], patina, bronze_core, mid[0]])

    # --- Moulded Bronze Bell Base & Stepped Stone/Granite Pedestal (y=24..29) ---
    # Upper bronze moulding (y=24..25)
    c.row(5, 24, [mid[2], straw[4], mid[5], cha[4], mid[2], mid[0]])
    c.row(5, 25, [mid[1], mid[4], cha[3], cha[2], mid[1], dw[0]])
    # Stepped carved stone pedestal tier 1 (y=26..27, x=4..11) with bronze plaque
    c.row(4, 26, [flag[2], stone[6], stone[5], flag[5], stone[4], flag[4], stone[3], flag[0]])
    c.row(4, 27, [flag[1], stone[3], straw[3], cha[4], cha[3], stone[2], flag[1], flag[0]])
    # Stepped wider stone foundation plinth tier 2 (y=28..29, x=3..12)
    c.row(3, 28, [flag[2], stone[5], stone[6], stone[5], flag[4], stone[4], flag[3], stone[3], flag[2], flag[0]])
    c.row(3, 29, [flag[1], flag[2], flag[2], flag[1], stone[1], flag[1], flag[0], stone[0], flag[0], stone[0]])

    return c.save("mc-ogv2-prop-park-lamp-b.png")


# =============================================================================
# 3. mc-ogv2-prop-park-lamp-c.png (16x32, 1x2)
#    Sleek contemporary LED park bollard/post lamp: brushed cool-steel
#    cylindrical post, bright white-cyan horizontal ring diffuser & flat top cap
# =============================================================================
def gen_park_lamp_c() -> Path:
    c = Canvas(16, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    glass, teal, tile = R["glass"], R["teal"], R["tile"]

    # --- Ground contact shadow (bottom-right, y=28..31) ---
    for x in range(5, 14):
        c.shadow(x, 30, inner=(6 <= x <= 12))
    for x in range(6, 12):
        c.shadow(x, 31, inner=(x <= 10))
    c.shadow(12, 28, inner=True)
    c.shadow(13, 28, inner=False)
    c.shadow(12, 29, inner=True)
    c.shadow(13, 29, inner=False)

    # --- Minimalist Flat Disc Top Cap in 3/4 View (y=3..5, x=4..11) ---
    c.row(5, 3, [steel[3], cw[4], cw[5], steel[6], steel[5], steel[3]])
    c.row(4, 4, [steel[3], cw[5], white[6], cw[5], steel[5], steel[4], steel[3], steel[1]])
    c.row(4, 5, [steel[1], steel[3], steel[4], steel[3], steel[2], steel[2], steel[1], steel[0]])

    # --- Bright White-Cyan 360-Degree Horizontal Ring Diffuser (y=6..11, x=4..11) ---
    # Upper LED diffuser ring
    c.row(4, 6, [glass[3], glass[6], white[6], white[6], cw[5], glass[6], glass[4], tile[1]])
    c.row(4, 7, [glass[4], teal[5], white[6], cw[5], glass[6], teal[5], glass[4], glass[2]])
    # Precision internal anti-glare metallic louver fin
    c.row(4, 8, [tile[2], glass[5], cw[4], tile[6], glass[5], tile[4], tile[2], tile[0]])
    # Lower LED cyan-white diffuser band
    c.row(4, 9, [glass[4], glass[6], white[6], teal[5], glass[6], glass[5], glass[3], tile[1]])
    c.row(4, 10, [glass[3], glass[5], cw[5], glass[6], glass[5], glass[4], glass[2], tile[0]])
    # Beveled stainless reflector collar catching cyan downward glow
    c.row(4, 11, [steel[2], glass[5], cw[5], glass[6], tile[5], steel[4], steel[2], steel[0]])

    # --- Sleek Brushed Cool-Steel Cylindrical Column (y=12..26, x=5..10, 6px wide) ---
    c.row(5, 12, [steel[1], steel[3], steel[3], steel[2], steel[1], steel[0]])  # crisp machined reveal seam
    for y in range(13, 27):
        if y == 19:
            # Precision architectural micro-groove seam + tiny cyan LED indicator slit
            c.row(5, y, [steel[1], steel[3], glass[5], teal[4], steel[2], steel[0]])
        elif y == 20:
            # Sunlit top bevel immediately below machined groove
            c.row(5, y, [steel[2], white[5], cw[5], steel[5], steel[3], steel[0]])
        else:
            spec = cw[5] if (y < 19) else cw[4]
            mid_hi = steel[6] if (y % 4 != 0) else steel[5]
            c.row(5, y, [steel[2], spec, mid_hi, steel[4], steel[2], steel[0]])

    # --- Flush Contemporary Circular Steel Collar & Bolted Base (y=27..29, x=4..11) ---
    c.row(4, 27, [steel[3], cw[4], steel[6], steel[5], steel[5], steel[4], steel[2], steel[0]])
    c.row(4, 28, [steel[1], steel[5], steel[2], steel[4], steel[2], steel[4], steel[1], steel[0]])
    c.row(4, 29, [steel[1], steel[1], steel[1], steel[0], steel[0], steel[0], steel[0], steel[0]])

    return c.save("mc-ogv2-prop-park-lamp-c.png")


# =============================================================================
# 4. mc-ogv2-prop-pole-a.png (16x80, 1x5)
#    Iconic Japanese concrete utility pole (denchu): tapered pale concrete shaft
#    with climbing iron rungs, gray cylindrical pole transformer (henatsuki)
#    mounted near upper third, horizontal steel crossarms with ceramic
#    insulators, yellow-black lower safety wrap & grounded base shadow
# =============================================================================
def gen_utility_pole_a() -> Path:
    c = Canvas(16, 80)
    conc, pav, steel, kuro = R["concrete"], R["pavement"], R["steel"], R["kuro"]
    white, cw, yel, org, blue, cha = R["white"], R["coolwhite"], R["yellow"], R["orange"], R["blue"], R["cha"]

    # --- Ground contact shadow (bottom-right, y=76..79) ---
    for x in range(5, 14):
        c.shadow(x, 78, inner=(6 <= x <= 12))
    for x in range(6, 13):
        c.shadow(x, 79, inner=(x <= 10))
    c.shadow(12, 76, inner=True)
    c.shadow(13, 76, inner=False)
    c.shadow(12, 77, inner=True)
    c.shadow(13, 77, inner=True)
    c.shadow(14, 77, inner=False)
    c.shadow(14, 78, inner=False)

    # --- Lightning Arrester Spike & 3/4 Conical Galvanized Pole Cap (y=1..4) ---
    c.set(7, 1, steel[5])
    c.row(6, 2, [steel[3], white[6], steel[5], steel[2]])
    c.row(6, 3, [steel[2], cw[4], steel[4], steel[1]])

    # --- Tapered Pale Concrete Shaft (y=4..75) ---
    # Upper third (y=4..29): 4px wide (x=6..9)
    for y in range(4, 30):
        c.row(6, y, [conc[2], conc[6], conc[4], conc[1]])
    # Middle section (y=30..54): 5px wide (x=5..9)
    for y in range(30, 55):
        hi = conc[6] if (y % 5 != 0) else conc[5]
        c.row(5, y, [conc[2], hi, conc[5], conc[3], conc[1]])
    # Lower sturdier tapered base section (y=55..75): 6px wide (x=5..10)
    for y in range(55, 76):
        weathered = (y >= 72)
        if weathered:
            c.row(5, y, [pav[1], conc[4], conc[3], pav[3], pav[2], conc[0]])
        else:
            c.row(5, y, [conc[2], conc[6], conc[5], conc[4], conc[2], conc[0]])

    # Subtle spun-concrete horizontal joint seams along the shaft
    for sy in (19, 39, 55):
        x0 = 6 if sy < 30 else 5
        x1 = 9 if sy < 55 else 10
        for sx in range(x0, x1 + 1):
            c.set(sx, sy, conc[1] if sx >= x1 - 1 else conc[3])

    # --- Diagonal Galvanized V-Braces Under Both Crossarms ---
    for d in range(3):
        # Upper V-brace (y=9..11)
        c.set(4 + d, 9 + d, steel[4])
        c.set(11 - d, 9 + d, steel[2])
        # Lower V-brace (y=16..18)
        c.set(4 + d, 16 + d, steel[4])
        c.set(11 - d, 16 + d, steel[2])

    # --- Upper Galvanized Steel Crossarm & 3 Ceramic Pin Insulators (y=5..8, x=1..14) ---
    # 3/4 top surface of steel crossarm (y=7) + front shaded face (y=8)
    for x in range(1, 15):
        if x == 1:
            c.set(x, 7, steel[3]); c.set(x, 8, steel[1])
        elif x == 14:
            c.set(x, 7, steel[2]); c.set(x, 8, steel[0])
        elif x in (6, 7, 8, 9):
            # Center pole U-bolt clamp bracket
            c.set(x, 7, white[5] if x == 7 else steel[5])
            c.set(x, 8, steel[3] if x in (6, 7) else steel[1])
        else:
            c.set(x, 7, cw[4] if x < 9 else steel[5])
            c.set(x, 8, steel[2] if x < 9 else steel[1])
    # 3 White Porcelain High-Voltage Insulators (gaishi) at x=2..3, x=7..8, x=12..13 (y=5..6)
    for ix in (2, 7, 12):
        c.row(ix, 5, [white[6], cw[3]])
        c.row(ix, 6, [cw[4], steel[3]])

    # --- Lower Galvanized Steel Crossarm & 4 Ceramic Insulators (y=12..15, x=1..14) ---
    for x in range(1, 15):
        if x == 1:
            c.set(x, 14, steel[3]); c.set(x, 15, steel[1])
        elif x == 14:
            c.set(x, 14, steel[2]); c.set(x, 15, steel[0])
        elif x in (6, 7, 8, 9):
            c.set(x, 14, white[5] if x == 7 else steel[5])
            c.set(x, 15, steel[3] if x in (6, 7) else steel[1])
        else:
            c.set(x, 14, cw[4] if x < 9 else steel[5])
            c.set(x, 15, steel[2] if x < 9 else steel[1])
    # 4 Distribution Insulators (white & brown ceramic glaze) at x=2, 5, 10, 13
    for ix, glaze in [(2, white[6]), (5, cha[6]), (10, white[6]), (13, cw[5])]:
        c.set(ix, 12, glaze)
        c.set(ix, 13, cw[3] if glaze != cha[6] else cha[4])

    # --- Gray Cylindrical Pole Transformer (Henatsuki / 柱上変圧器) (y=18..31, x=8..14) ---
    # Heavy steel mounting bands wrapping concrete pole at y=22 and y=29
    c.row(6, 22, [steel[2], steel[5], steel[4], steel[1]])
    c.row(6, 29, [steel[2], steel[5], steel[4], steel[1]])
    # Drop-lead wires & twin angled porcelain bushings on top of transformer (y=18..20)
    c.set(10, 17, kuro[2]); c.set(12, 17, kuro[2])
    c.set(9, 18, cha[5]);  c.set(10, 18, cha[3])   # left bushing cap
    c.set(12, 18, cha[5]); c.set(13, 18, cha[2])   # right bushing cap
    c.set(9, 19, white[6]); c.set(10, 19, cw[3])
    c.set(12, 19, white[6]); c.set(13, 19, cw[3])
    # 3/4 Elliptical Top Lid of Cylindrical Transformer Tank (y=20..22, x=8..14)
    c.row(9, 20, [steel[3], cw[5], cw[4], steel[5], steel[3]])
    c.row(8, 21, [steel[2], cw[5], white[5], cw[4], steel[5], steel[4], steel[1]])
    c.row(8, 22, [steel[1], steel[4], steel[3], steel[3], steel[2], steel[1], steel[0]])
    # Cylindrical Gray Steel Tank Body with vertical cooling fin ribs & kVA stencil (y=23..30, x=8..14)
    for ty in range(23, 30):
        c.row(8, ty, [steel[2], cw[4], steel[5], steel[4], steel[3], steel[2], steel[0]])
        # Subtle vertical cooling radiator rib shadow on right half
        if ty in (24, 25, 26, 27, 28):
            c.set(12, ty, steel[1])
    # Crisp Japanese utility capacity badge / number stencil on front of tank
    c.set(10, 25, white[6]); c.set(11, 25, blue[4])
    c.set(10, 26, cw[5]);    c.set(11, 26, white[5])
    # Rounded bottom rim of transformer tank (y=30..31)
    c.row(8, 30, [steel[1], steel[3], steel[3], steel[2], steel[1], steel[0], CLEAR])
    c.row(9, 31, [steel[1], steel[1], steel[0], steel[0], steel[0]])
    # Cast shadow of transformer onto pole right side
    c.vline(8, 30, 32, conc[1])

    # --- Telecom Optical Closure Box & Vertical Pole ID Plaque (y=34..48) ---
    # Dark slate fiber-optic splice box strapped at y=34..36 (x=4..9)
    c.row(4, 34, [kuro[3], kuro[5], kuro[4], steel[4], kuro[3], kuro[1]])
    c.row(4, 35, [kuro[2], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]])
    c.row(5, 36, [steel[2], steel[5], steel[4], steel[3], steel[1]])
    # Vertical Japanese utility number plate (denchu-ban, y=43..48, x=6..7)
    c.row(6, 43, [blue[3], blue[2]])
    c.row(6, 44, [white[6], cw[4]])
    c.row(6, 45, [cw[5], blue[2]])
    c.row(6, 46, [white[6], cw[4]])
    c.row(6, 47, [yel[4], yel[3]])

    # --- Staggered Climbing Iron Step Bolts (Ashiba-bolt, y=33..56) ---
    # Left bolts (x=3..4)
    for by in (38, 46, 54):
        c.set(3, by - 1, steel[5])  # upturned safety tip
        c.row(3, by, [steel[4], steel[2]])
    # Right bolts (x=10..11)
    for by in (34, 42, 50):
        c.set(11, by - 1, steel[4])
        c.row(10, by, [steel[3], steel[1]])

    # --- Yellow & Dark-Slate Diagonal Lower Safety Wrap (y=58..70, x=5..10) ---
    # Top & bottom stainless strapping bands
    c.row(5, 58, [steel[2], white[5], steel[5], steel[4], steel[2], steel[0]])
    for y in range(59, 70):
        for x in range(5, 11):
            is_yellow = ((x + y) // 2) % 2 == 0
            if x == 5:
                col = yel[2] if is_yellow else kuro[1]
            elif x == 10:
                col = yel[1] if is_yellow else kuro[0]
            elif x in (6, 7):
                col = (yel[5] if x == 6 else yel[4]) if is_yellow else (kuro[2] if x == 6 else kuro[1])
            elif x == 8:
                col = yel[3] if is_yellow else kuro[1]
            else:  # x == 9
                col = org[3] if is_yellow else kuro[0]
            c.set(x, y, col)
    c.row(5, 70, [steel[2], steel[5], steel[4], steel[3], steel[2], steel[0]])

    # --- Sidewalk Asphalt/Concrete Collar Seal at Base (y=76..77, x=4..11) ---
    c.row(4, 76, [pav[2], conc[4], conc[5], conc[4], pav[4], pav[3], pav[2], pav[0]])
    c.row(4, 77, [pav[1], pav[2], pav[1], pav[1], pav[0], pav[0], pav[0], pav[0]])

    return c.save("mc-ogv2-prop-pole-a.png")


# =============================================================================
# 5. mc-ogv2-anim-ped-signal-ew.png (16x48, 1x3)
#    Japanese intersection pedestrian signal facing E-W crosswalk:
#    clean galvanized steel pole (right), side mounting brackets holding
#    dual-lens hooded signal housing with crisp glowing GREEN lower walking lens
# =============================================================================
def gen_ped_signal_ew() -> Path:
    c = Canvas(16, 48)
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    grn, teal, red, maple, blue = R["green"], R["teal"], R["red"], R["maple"], R["blue"]

    # --- Ground contact shadow (bottom-right under pole base, y=44..47) ---
    for x in range(8, 15):
        c.shadow(x, 46, inner=(9 <= x <= 13))
    for x in range(9, 14):
        c.shadow(x, 47, inner=(x <= 12))
    c.shadow(14, 44, inner=False)
    c.shadow(14, 45, inner=True)
    c.shadow(15, 45, inner=False)
    c.shadow(15, 46, inner=False)

    # --- Vertical Galvanized Steel Pole on Right (x=10..12, y=3..43) ---
    # 3/4 rounded galvanized pole cap (y=3..4)
    c.row(10, 3, [steel[3], white[5], steel[4]])
    c.row(10, 4, [cw[4], steel[5], steel[2]])
    for y in range(5, 44):
        c.row(10, y, [steel[3] if y % 6 == 0 else cw[4], steel[5], steel[1]])
    # Outer left dark edge along exposed lower pole for crisp separation
    for y in range(24, 44):
        c.set(9, y, steel[2])
        c.set(13, y, steel[0])

    # --- Horizontal Side Mounting Brackets & Clamps (y=7..9 and y=20..22, x=8..13) ---
    for by in (8, 21):
        # Bracket pipe arm + pole U-clamp
        c.row(8, by - 1, [steel[4], cw[5], white[5], steel[5], steel[4], steel[1]])
        c.row(8, by,     [steel[2], steel[3], steel[2], steel[3], steel[2], steel[0]])
    # Curved dark power cable loop under lower bracket (y=23..24)
    c.set(8, 23, kuro[2]); c.set(9, 24, kuro[1])

    # --- Cantilevered E-W Dual-Lens Hooded Signal Housing (x=1..8, y=5..23) ---
    # 3/4 Top Roof Plane of enameled Japanese signal box (y=5..6, x=1..8)
    c.row(2, 5, [steel[3], cw[5], white[6], cw[5], cw[4], steel[4]])
    c.row(1, 6, [steel[2], white[5], white[6], cw[5], cw[4], steel[5], steel[4], steel[2]])

    # Housing outer frame walls (y=7..23, x=1..8)
    for y in range(7, 24):
        c.set(1, y, cw[3] if y < 16 else steel[4])  # sunlit left enameled bezel
        c.set(8, y, steel[1])                       # shaded right bezel next to bracket
    c.row(1, 14, [cw[3], cw[4], cw[4], steel[5], steel[4], steel[4], steel[3], steel[1]])  # mid divider
    c.row(1, 23, [steel[2], steel[3], teal[3], teal[2], steel[2], steel[1], steel[1], steel[0]])  # bottom rim

    # Upper Bay (y=7..13, x=2..7): Deep 3/4 Visor Hood + Unlit Red Standing Lens
    c.row(1, 7, [kuro[2], kuro[5], kuro[4], kuro[4], kuro[3], kuro[2], kuro[1], steel[2]])  # 3/4 hood top
    c.row(1, 8, [kuro[1], kuro[2], kuro[0], kuro[0], kuro[0], kuro[0], kuro[1], steel[1]])  # hood lip
    for y in range(9, 14):
        c.row(2, y, [kuro[0], R["ink"][0], R["ink"][0], R["ink"][0], kuro[0], steel[2]])
    # Subtle dim unlit red pedestrian lens silhouette inside upper dark matrix
    c.set(4, 10, maple[1])
    c.set(3, 11, red[0]); c.set(4, 11, maple[2]); c.set(5, 11, red[0])
    c.set(4, 12, maple[1]); c.set(5, 12, red[0])

    # Lower Bay (y=15..22, x=2..7): Deep 3/4 Visor Hood + CRISP GLOWING GREEN WALKING LENS!
    c.row(1, 15, [kuro[2], kuro[5], kuro[4], kuro[4], kuro[3], kuro[2], kuro[1], steel[1]])  # 3/4 hood top
    c.row(1, 16, [kuro[1], teal[2], teal[3], grn[2], teal[2], grn[1], kuro[1], steel[1]])    # hood catching green glow!
    for y in range(17, 23):
        c.row(2, y, [grn[0], teal[0], teal[0], grn[0], teal[0], steel[2]])
    # Crisp glowing Japanese "Ao-shingo" walking pedestrian figure (facing left/east-west!)
    c.set(4, 17, white[6]); c.set(5, 17, teal[5])                                  # bright head
    c.set(3, 18, teal[4]);  c.set(4, 18, teal[5]); c.set(5, 18, grn[5])            # swinging arms & torso
    c.set(4, 19, white[6]); c.set(5, 19, teal[4]); c.set(6, 19, grn[3])            # hip core
    c.set(3, 20, grn[5]);   c.set(4, 20, teal[3]); c.set(5, 20, teal[5])           # striding legs!
    c.set(2, 21, teal[4]);  c.set(3, 21, grn[4]);  c.set(6, 21, grn[5])            # front & back feet
    c.row(2, 22, [teal[1], grn[2], teal[3], grn[2], teal[1], steel[2]])            # lower lens glow sill

    # --- Small Pole-Mounted Signal Terminal / Crosswalk Plaque (y=28..33, x=9..13) ---
    c.row(9, 28, [cw[4], white[6], cw[5], steel[4], steel[1]])
    c.row(9, 29, [cw[3], blue[3], blue[4], blue[2], steel[1]])
    c.row(9, 30, [cw[3], white[5], cw[4], steel[5], steel[0]])
    c.row(9, 31, [steel[4], cw[4], white[5], steel[4], steel[0]])
    c.row(9, 32, [steel[2], steel[3], steel[3], steel[2], steel[0]])

    # --- Bolted Galvanized Steel Flange Base (y=43..45, x=7..14) ---
    c.row(8, 43, [steel[3], cw[4], steel[5], steel[4], steel[3], steel[1]])
    c.row(7, 44, [steel[2], white[5], steel[4], steel[5], white[5], steel[3], steel[4], steel[0]])
    c.row(7, 45, [steel[1], steel[2], steel[1], steel[1], steel[0], steel[0], steel[0], steel[0]])

    return c.save("mc-ogv2-anim-ped-signal-ew.png")


# =============================================================================
# 6. mc-ogv2-anim-ped-signal-ns.png (16x48, 1x3)
#    Japanese intersection pedestrian signal facing N-S crosswalk:
#    centered steel pole, front-facing dual-lens hooded signal housing with
#    crisp glowing RED upper standing lens & yellow tactile push-button box
# =============================================================================
def gen_ped_signal_ns() -> Path:
    c = Canvas(16, 48)
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    red, org, maple, yel, cha, grn, teal, blue = (
        R["red"], R["orange"], R["maple"], R["yellow"], R["cha"], R["green"], R["teal"], R["blue"]
    )

    # --- Ground contact shadow (bottom-right, y=44..47) ---
    for x in range(5, 14):
        c.shadow(x, 46, inner=(6 <= x <= 12))
    for x in range(6, 13):
        c.shadow(x, 47, inner=(x <= 10))
    c.shadow(12, 44, inner=True)
    c.shadow(13, 44, inner=False)
    c.shadow(12, 45, inner=True)
    c.shadow(13, 45, inner=False)
    c.shadow(14, 46, inner=False)

    # --- Centered Galvanized Steel Pole (x=6..9, y=2..42) ---
    # Pole top cap peeking cleanly behind the front-mounted signal head (y=2..3)
    c.row(6, 2, [steel[3], white[5], cw[4], steel[2]])
    c.row(6, 3, [steel[2], cw[4], steel[4], steel[1]])
    for y in range(23, 43):
        c.row(6, y, [steel[2], cw[4], steel[5], steel[0]])

    # --- Front-Facing Dual-Lens Hooded Signal Housing (x=3..12, y=4..23) ---
    # 3/4 Top Roof Plane of enameled white-silver housing (y=4..6)
    c.row(4, 4, [steel[3], cw[5], white[6], white[5], cw[5], cw[4], steel[4], steel[2]])
    c.row(3, 5, [steel[3], cw[5], white[6], white[6], cw[5], cw[4], steel[5], steel[4], steel[3], steel[1]])
    c.row(3, 6, [steel[2], cw[4], cw[5], cw[4], steel[5], steel[4], steel[4], steel[3], steel[2], steel[0]])

    # Outer housing left/right bezels (y=7..22, x=3..12)
    for y in range(7, 23):
        c.set(3, y, cw[3] if y < 15 else steel[4])
        c.set(4, y, cw[4] if y < 15 else steel[5])
        c.set(11, y, steel[3] if y < 15 else steel[2])
        c.set(12, y, steel[0])
    # Horizontal mid bezel (y=14) & bottom housing collar (y=23)
    c.row(3, 14, [cw[3], red[4], cw[5], cw[4], steel[5], steel[4], steel[4], steel[3], steel[2], steel[0]])
    c.row(3, 23, [steel[2], steel[3], steel[2], steel[3], steel[2], steel[1], steel[1], steel[1], steel[0], steel[0]])

    # Upper Bay (y=7..13, x=4..11): Deep 3/4 Visor Hood + CRISP GLOWING RED STANDING LENS!
    c.row(3, 7, [steel[2], kuro[5], kuro[5], kuro[4], kuro[4], kuro[3], kuro[2], kuro[1], steel[2], steel[0]])
    c.row(3, 8, [cw[3], kuro[2], red[2], red[3], red[3], red[2], maple[1], kuro[1], steel[3], steel[0]])
    for y in range(9, 14):
        c.row(5, y, [maple[0], R["ink"][0], R["ink"][0], R["ink"][0], R["ink"][0], maple[0]])
    # Crisp glowing Red Standing Pedestrian Icon (x=6..9, y=9..13)
    c.set(7, 9, white[6]);  c.set(8, 9, org[5])                                     # bright glowing head
    c.set(6, 10, red[4]);   c.set(7, 10, org[5]); c.set(8, 10, red[5]); c.set(9, 10, red[3])  # shoulders & arms
    c.set(6, 11, red[3]);   c.set(7, 11, red[5]); c.set(8, 11, red[4]); c.set(9, 11, maple[4])
    c.set(7, 12, red[5]);   c.set(8, 12, red[4])                                    # standing legs together
    c.set(6, 13, maple[2]); c.set(7, 13, red[3]); c.set(8, 13, red[3]); c.set(9, 13, maple[2])

    # Lower Bay (y=15..22, x=4..11): Deep 3/4 Visor Hood + Unlit Dark Green Matrix
    c.row(3, 15, [steel[3], kuro[5], kuro[4], kuro[4], kuro[3], kuro[3], kuro[2], kuro[1], steel[2], steel[0]])
    c.row(3, 16, [steel[4], kuro[1], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], steel[2], steel[0]])
    for y in range(17, 23):
        c.row(5, y, [grn[0], R["ink"][0], R["ink"][0], R["ink"][0], R["ink"][0], grn[0]])
    # Faint unlit walking silhouette inside dark lower LED matrix
    c.set(7, 18, teal[1])
    c.set(6, 19, grn[1]); c.set(7, 19, teal[1]); c.set(8, 19, grn[1])
    c.set(7, 20, grn[1])
    c.set(6, 21, grn[1]); c.set(8, 21, teal[1])

    # --- Iconic Yellow Tactile Pedestrian Push-Button Box (押しボタン箱, y=29..36, x=5..10) ---
    # 3/4 angled yellow rain hood top (y=29)
    c.row(5, 29, [yel[3], yel[5], white[6], yel[5], yel[4], cha[2]])
    # White/blue instruction plaque upper half ("おしボタン", y=30..31)
    c.row(5, 30, [yel[4], white[6], blue[4], blue[3], cw[4], cha[2]])
    c.row(5, 31, [yel[4], cw[5], white[6], cw[4], yel[3], cha[1]])
    # Yellow metal body + recessed round tactile button & confirmation LED (y=32..35)
    c.row(5, 32, [yel[4], yel[5], org[4], red[4], yel[3], cha[2]])      # glowing "wait" indicator strip
    c.row(5, 33, [yel[3], yel[4], kuro[2], kuro[1], org[3], cha[1]])    # button bezel top
    c.row(5, 34, [yel[3], yel[4], white[6], steel[5], org[3], cha[1]])  # tactile push button center!
    c.row(5, 35, [yel[2], org[4], org[3], org[3], org[2], cha[0]])      # bottom bevel
    # Cast shadow of push-button box onto steel pole below (y=36)
    c.row(6, 36, [steel[1], steel[2], steel[1], steel[0]])

    # --- Bolted Galvanized Steel Flange Base (y=43..45, x=4..11) ---
    c.row(5, 43, [steel[3], cw[4], steel[5], steel[4], steel[3], steel[1]])
    c.row(4, 44, [steel[2], white[5], steel[4], steel[5], steel[4], white[5], steel[2], steel[0]])
    c.row(4, 45, [steel[1], steel[2], steel[1], steel[1], steel[1], steel[0], steel[0], steel[0]])

    return c.save("mc-ogv2-anim-ped-signal-ns.png")


def main() -> None:
    paths = [
        gen_park_lamp_a(),
        gen_park_lamp_b(),
        gen_park_lamp_c(),
        gen_utility_pole_a(),
        gen_ped_signal_ew(),
        gen_ped_signal_ns(),
    ]
    for p in paths:
        im = Image.open(p)
        print(f"wrote {p.name} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
