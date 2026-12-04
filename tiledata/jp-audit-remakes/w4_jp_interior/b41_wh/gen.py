#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 41 (`b41_wh`).

Generates 6 Gold-standard 3/4 top-down RPG harbor warehouse interior objects (16x16):
  1. jp-ogv2-in-wh-catwalk-rail.png (16x16, 1x1) - Mezzanine yellow steel pipe railing
  2. jp-ogv2-in-wh-crate.png        (16x16, 1x1) - Nailed wooden cargo crate
  3. jp-ogv2-in-wh-debris-paper.png (16x16, 1x1) - Scattered crumpled paper, flyers & cardboard
  4. jp-ogv2-in-wh-drum.png         (16x16, 1x1) - Chipped blue steel oil drum with rust
  5. jp-ogv2-in-wh-fallen-panel.png (16x16, 1x1) - Fallen tilted gypsum ceiling panel & wires
  6. jp-ogv2-in-wh-glass-shards.png (16x16, 1x1) - Scattered sharp glinting glass shards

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

    def apply_grid(self, grid: list[list[tuple[int, int, int, int]]]) -> None:
        for y, row in enumerate(grid):
            for x, col in enumerate(row):
                if col is not CLEAR:
                    self.set(x, y, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-wh-catwalk-rail.png (16x16, 1x1) - Mezzanine Yellow Pipe Rail
# =============================================================================
def gen_catwalk_rail() -> Path:
    c = Canvas(16, 16)
    yel, org = R["yellow"], R["orange"]
    stl, asp, kur, ink = R["steel"], R["asphalt"], R["kuro"], R["ink"]

    Y0, Y1, Y2, Y3, Y4, Y5 = yel[0], yel[1], yel[2], yel[3], yel[4], yel[5]
    O1, O2 = org[1], org[2]
    S0, S1, S2, S3, S4, S5, S6 = stl[0], stl[1], stl[2], stl[3], stl[4], stl[5], stl[6]
    A0, A1 = asp[0], asp[1]
    K0, K1 = kur[0], kur[1]
    I0 = ink[0]

    # Horizontally seamless (x=0..15) mezzanine north-edge safety railing:
    #   y=0..1 : Deep warehouse abyss beyond catwalk edge (faint girder depth below)
    #   y=2..4 : Cylindrical yellow top handrail + bolted stanchion T-collars (x=2..3, 12..13)
    #   y=5..6 : Warehouse void visible between rails + vertical yellow stanchions
    #   y=7..8 : Cylindrical yellow mid-rail + cross-clamps
    #   y=9..10: Lower void + heavy steel stanchion gusset boots
    #   y=11..14: 3/4 steel kickplate / toe-board (riveted seam & hazard scuff accents)
    #   y=15   : Mezzanine steel grating contact lip
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0: cavernous warehouse void below
        [I0, A0, K0, K0, I0, A0, K0, K0, I0, A0, K0, K0, I0, A0, K0, K0],
        # y=1: abyss + stanchion dome-cap top outlines at x=2..3, 12..13
        [K0, K0, Y0, Y0, K0, K0, K0, K0, K0, K0, K0, K0, Y0, Y0, K0, K0],
        # y=2: top handrail upper rim + rounded stanchion collar caps
        [Y0, Y0, Y4, Y2, Y0, Y0, Y0, Y0, Y0, Y0, Y0, Y0, Y4, Y2, Y0, Y0],
        # y=3: sunlit 3/4 top curve of cylindrical yellow handrail + steel collar pins
        [Y5, Y4, S5, Y3, Y4, Y5, Y5, Y5, Y4, Y4, Y4, Y3, S5, Y3, Y4, Y5],
        # y=4: warm ochre cylindrical underside of top pipe + vertical post necks
        [Y2, O2, Y3, Y1, O2, Y2, Y2, O2, O2, O2, O2, Y1, Y3, Y1, O2, Y2],
        # y=5: shadow below top rail + vertical yellow posts (lit left, shaded right)
        [I0, I0, Y4, Y1, K0, I0, I0, I0, I0, I0, I0, I0, Y4, Y1, K0, I0],
        # y=6: warehouse void (faint distant girder A1) seen between rails
        [A1, K0, Y4, Y1, K0, K0, A1, A1, A1, A1, K0, K0, Y4, Y1, K0, A1],
        # y=7: middle pipe sunlit upper curve + bolted steel cross-clamps
        [Y4, Y3, S5, Y2, Y3, Y4, Y4, Y4, Y3, Y3, Y3, Y2, S5, Y2, Y3, Y4],
        # y=8: middle pipe shaded underside
        [Y1, O1, Y3, Y0, O1, Y1, Y1, O1, O1, O1, O1, Y1, Y3, Y0, O1, Y1],
        # y=9: lower gap showing deep warehouse darkness below
        [K0, I0, Y3, Y1, K0, K0, I0, K0, K0, I0, K0, K0, Y3, Y1, K0, K0],
        # y=10: bolted steel gusset brackets anchoring posts onto kickplate
        [I0, S4, Y3, Y1, S2, I0, K0, K0, K0, K0, I0, S4, Y3, Y1, S2, I0],
        # y=11: 3/4 sunlit top thickness bevel of steel toe-board (kickplate)
        [S5, S6, S5, S3, S5, S6, S6, S5, S4, S5, S5, S6, S5, S3, S4, S5],
        # y=12: upper vertical steel kickplate face (rivets + yellow post scuff accents)
        [S5, S3, Y3, Y2, S3, S4, S3, S5, S1, S5, S3, S4, Y3, Y2, S3, S5],
        # y=13: lower vertical steel kickplate face with industrial grime shading
        [S2, S2, S3, S1, S1, S2, S2, S2, S1, S2, S2, S2, S3, S1, S1, S2],
        # y=14: dark metallic weld seam at base of kickplate
        [S0, K1, S0, K0, S0, S0, K1, S0, K0, S0, K1, S0, S0, K0, S0, K1],
        # y=15: mezzanine steel grating lip & grounded shadow
        [A1, S1, A1, K1, A1, S1, A1, K1, A1, S1, A1, K1, A1, S1, A1, K1],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-catwalk-rail.png")


# =============================================================================
# 2. jp-ogv2-in-wh-crate.png (16x16, 1x1) - Nailed Wooden Cargo Crate
# =============================================================================
def gen_crate() -> Path:
    c = Canvas(16, 16)
    wood, ced, dw = R["wood"], R["cedar"], R["darkwood"]
    stl, red = R["steel"], R["red"]

    W0, W1, W2, W3, W4, W5, W6 = wood[0], wood[1], wood[2], wood[3], wood[4], wood[5], wood[6]
    C3, C4, C5, C6 = ced[3], ced[4], ced[5], ced[6]
    D0, D1, D2 = dw[0], dw[1], dw[2]
    S1, S2, S4, S5, S6 = stl[1], stl[2], stl[4], stl[5], stl[6]
    R2 = red[2]
    _ = CLEAR

    # Ground contact shadow (bottom y=15, right x=14..15)
    for x in range(2, 15):
        c.shadow(x, 15, inner=(x <= 13))
    for y in range(4, 15):
        c.shadow(14, y, inner=(y >= 6))
        if y >= 11:
            c.shadow(15, y, inner=False)

    # 3/4 Wooden Crate (x=1..13, y=1..14):
    #   y=1..6 : Closed 3-plank top lid (~43% height) with wood grain & iron nail glints
    #   y=7..13: Recessed horizontal front slats + raised left/right vertical battens with nails
    #   y=14   : Dark timber sill + iron corner shoes
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1: top-back timber edge
        [_,  W1, W0, W0, W0, D1, W0, W0, W0, D1, W0, W0, W0, D1, _,  _],
        # y=2: 3-plank lid back row + upper lid nail heads (x=3, 7, 11)
        [_,  W2, C6, S5, C5, W2, C5, S4, C4, W2, C4, S4, C3, W0, _,  _],
        # y=3: 3-plank lid sunlit grain
        [_,  W2, C6, C5, C4, W2, C5, W6, C4, W2, C4, C3, W5, W0, _,  _],
        # y=4: 3-plank lid mid-front grain (subtle timber knot at x=3)
        [_,  W2, C5, C3, C5, W1, C4, C5, C4, W1, C3, W5, C3, W0, _,  _],
        # y=5: 3-plank lid front nail row
        [_,  W2, C5, S5, C4, W1, C4, S4, C3, W1, C3, S4, W5, W0, _,  _],
        # y=6: overhanging front lid bevel catching top-left light
        [_,  W2, C6, C6, C5, W3, C5, C5, C4, W2, C4, C4, C3, D1, _,  _],
        # y=7: crisp lid-overhang shadow across battens & recessed top slat
        [_,  W1, W3, W2, D1, D1, D1, D1, D1, D1, D1, W2, W1, D1, _,  _],
        # y=8: upper iron nails on corner battens (x=2..3, 11..12) + top front slat & stencil
        [_,  W1, S6, S2, W2, C3, W5, W5, R2, R2, W4, S5, S1, D1, _,  _],
        # y=9: horizontal plank seam groove between slat 1 & slat 2
        [_,  W1, C4, W4, W1, W1, D2, W1, W1, D2, W1, W4, W2, D1, _,  _],
        # y=10: middle horizontal slat upper lit edge + raised corner battens
        [_,  W1, C4, W4, W2, C3, C4, W5, W5, W4, W4, W4, W2, D1, _,  _],
        # y=11: middle horizontal slat warm wood grain
        [_,  W1, W5, W4, W2, W4, W5, W4, W3, W4, W3, W3, W2, D1, _,  _],
        # y=12: lower iron nails on corner battens + horizontal seam groove
        [_,  W0, S5, S2, W1, D2, W1, W1, D1, W1, D1, S4, S1, D0, _,  _],
        # y=13: bottom horizontal slat + batten feet
        [_,  W0, W4, W3, W1, W3, W4, W3, W3, W2, W2, W3, W1, D0, _,  _],
        # y=14: grounded base sill with dark steel corner brackets
        [_,  D0, S2, W0, D0, D0, W0, D0, D0, W0, D0, W0, S1, D0, _,  _],
        # y=15: (contact shadow already painted via c.shadow)
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-crate.png")


# =============================================================================
# 3. jp-ogv2-in-wh-debris-paper.png (16x16, 1x1) - Scattered Paper & Flyers
# =============================================================================
def gen_debris_paper() -> Path:
    c = Canvas(16, 16)
    wht, cw, crm = R["white"], R["coolwhite"], R["cream"]
    ced, wd, stw = R["cedar"], R["wood"], R["straw"]
    red, aka, blu, tel = R["red"], R["aka"], R["blue"], R["teal"]
    yel, con, ink = R["yellow"], R["concrete"], R["ink"]

    W1, W2, W3, W4, W5, W6 = wht[1], wht[2], wht[3], wht[4], wht[5], wht[6]
    CW1, CW3, CW4, CW5 = cw[1], cw[3], cw[4], cw[5]
    CR2, CR3, CR4, CR5, CR6 = crm[2], crm[3], crm[4], crm[5], crm[6]
    C3, C4, C5 = ced[3], ced[4], ced[5]
    WD0, WD2, WD4 = wd[0], wd[2], wd[4]
    ST3, ST5 = stw[3], stw[5]
    R3, R4, AK5 = red[3], red[4], aka[5]
    B4, T3, T4, Y3, Y4 = blu[4], tel[3], tel[4], yel[3], yel[4]
    CN0, CN1 = con[0], con[1]
    I0, I1 = ink[0], ink[1]
    _ = CLEAR

    # Flush warehouse floor scatter (no text glyphs — faded color bands only):
    #   - Top-right (x=8..14, y=2..6): Torn corrugated cardboard scrap showing wavy inner flutes & tape
    #   - Top-left  (x=1..6,  y=3..7): Crumpled faceted manifest sheet with faded blue stripe
    #   - Mid-right (x=7..13, y=7..11): Skewed dog-eared cream flyer with faded red & teal stripes
    #   - Bot-left  (x=2..7,  y=9..14): Folded cool-white flyer with faded yellow band + small paper wad
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=2: top edge of torn corrugated cardboard scrap (x=9..13)
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   C5,  ST5, ST5, C4,  WD2, _,   _],
        # y=3: crumpled sheet top (x=2..5) + cardboard with packing tape & flute edge
        [_,   _,   W5,  W6,  W4,  CN1, _,   _,   C5,  C4,  ST5, C4,  C3,  WD4, I1,  _],
        # y=4: crumpled manifest with faded blue header band (x=1..6) + jagged corrugated edge
        [_,   W6,  B4,  B4,  CW4, W3,  _,   _,   C4,  C3,  C4,  WD2, C5,  WD2, I0,  _],
        # y=5: faceted creases in crumpled white paper + exposed corrugated ribs
        [_,   W4,  W6,  W2,  W5,  W2,  I1,  _,   WD2, C3,  WD2, C4,  WD2, I0,  _,   _],
        # y=6: crumpled sheet lower edge + cardboard ground contact shadow
        [_,   CN1, W3,  W5,  W3,  W1,  I0,  _,   _,   I0,  I0,  I1,  I0,  _,   _,   _],
        # y=7: shadow under top-left paper + top of faded cream flyer with dog-ear (x=7..12)
        [_,   _,   I0,  I1,  I0,  _,   _,   CR6, CR6, CR5, CR5, CR3, _,   _,   _,   _],
        # y=8: faded flyer vermilion-red header stripe (color band only, zero text)
        [_,   _,   _,   _,   _,   _,   _,   CR5, R4,  R4,  AK5, R3,  CR2, _,   _,   _],
        # y=9: bottom-left folded slip starts (x=3..6) + cream flyer body
        [_,   _,   _,   CW5, CW5, CW4, _,   CR5, CR6, CR5, CR4, CR4, CR3, I1,  _,   _],
        # y=10: folded slip faded yellow band + cream flyer secondary teal band
        [_,   _,   CW5, Y4,  Y4,  Y3,  CW3, _,   CR4, T4,  T4,  T3,  CR2, I0,  _,   _],
        # y=11: folded slip crease valley + bottom edge of cream flyer
        [_,   _,   CW4, CW3, W6,  CW4, CW1, _,   CN0, CR3, CR3, CR2, I0,  _,   _,   _],
        # y=12: lower folded slip corner + flyer floor shadow + tiny crumpled wad (x=10..11)
        [_,   _,   CN0, CW4, CW3, CW1, I0,  _,   _,   I0,  W6,  W3,  _,   _,   _,   _],
        # y=13: slip contact shadow + tiny crumpled wad base
        [_,   _,   _,   I0,  I0,  I1,  _,   _,   _,   _,   W2,  I0,  _,   _,   _,   _],
        # y=14..15
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-debris-paper.png")


# =============================================================================
# 4. jp-ogv2-in-wh-drum.png (16x16, 1x1) - Weathered Blue Steel Oil Drum
# =============================================================================
def gen_drum() -> Path:
    c = Canvas(16, 16)
    blu, nav, stl = R["blue"], R["navy"], R["steel"]
    brk, org, cha, wd = R["brick"], R["orange"], R["cha"], R["wood"]

    B0, B1, B2, B3, B4, B5 = blu[0], blu[1], blu[2], blu[3], blu[4], blu[5]
    N0, N1, N2 = nav[0], nav[1], nav[2]
    S1, S2, S3, S4, S5, S6 = stl[1], stl[2], stl[3], stl[4], stl[5], stl[6]
    BR1, BR3 = brk[1], brk[3]
    O2, O3 = org[2], org[3]
    CH2, CH3 = cha[2], cha[3]
    W0, W2 = wd[0], wd[2]
    _ = CLEAR

    # Elliptical bottom-right contact shadow (y=12..15, x=3..14)
    for x in range(4, 14):
        c.shadow(x, 15, inner=(5 <= x <= 12))
    for y in range(11, 15):
        c.shadow(13, y, inner=(y >= 12))
        if y >= 12:
            c.shadow(14, y, inner=False)

    # 3/4 Cylindrical 200L Steel Oil Drum (x=2..12, y=1..14):
    #   y=1..5 : Elliptical 3/4 lid (~36% height) with rolled chime, 2 steel bungs & rust spot
    #   y=6..14: Curved body with column specular (x=4..5), 2 curved rolling hoops (y=7..8, 10..11),
    #            flaked bare-steel paint chips, and oxidized rust creeping up the base (y=12..14)
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=1: upper elliptical rolled steel chime rim
        [_,  _,  _,  _,  N0, B1, B2, B2, B1, N0, N0, _,  _,  _,  _,  _],
        # y=2: sunlit top-left chime rim + recessed blue lid top
        [_,  _,  _,  B1, B5, B4, B4, B3, B3, B2, S4, N0, _,  _,  _,  _],
        # y=3: lid center with TWO bungs: large bung (x=4..5) & small vent bung (x=9)
        [_,  _,  B0, B5, S6, S2, B4, O2, B3, S5, N1, B1, N0, _,  _,  _],
        # y=4: lower recessed lid plane + front-side chime curve
        [_,  _,  B0, B4, B3, B3, B2, B2, B2, B1, B1, B2, N0, _,  _,  _],
        # y=5: protruding front chime lip catching bright 3/4 highlight (chipped steel at x=6)
        [_,  _,  N0, B3, B5, B5, S5, B4, B3, B2, B1, N1, N0, _,  _,  _],
        # y=6: upper drum band + crisp under-chime shadow crease
        [_,  _,  N0, B2, B4, B3, B2, B2, S3, B1, N1, N1, N0, _,  _,  _],
        # y=7: upper rolling hoop outer curve (x=3,11) + chipped bare-steel patch (x=8..9)
        [_,  _,  B0, B4, B5, B4, B3, B3, S4, S3, B1, B2, N0, _,  _,  _],
        # y=8: upper rolling hoop front crest (rubbed steel glint at x=5..6)
        [_,  _,  B0, B2, B5, S6, S4, B4, B3, B2, B1, N1, N0, _,  _,  _],
        # y=9: shadow crease directly under hoop 1 + mid cylinder shading
        [_,  _,  N0, B2, B4, B3, B2, B2, B1, N2, N1, B0, N0, _,  _,  _],
        # y=10: lower rolling hoop outer curve (x=3,11) + early rust speckle (x=7)
        [_,  _,  B0, B4, B5, B4, B3, CH3, B2, B1, N1, B2, N0, _,  _,  _],
        # y=11: lower rolling hoop front crest (chipped steel & rust scuff)
        [_,  _,  B0, B2, B5, B5, S4, B3, O2, B2, B1, N1, W0, _,  _,  _],
        # y=12: lower drum skirt where blue paint peels into crusty orange/brown rust
        [_,  _,  W0, BR3, B3, O3, O2, BR3, CH3, B1, CH2, W2, W0, _,  _,  _],
        # y=13: heavily corroded bottom chime outer curve (x=2,12) + rusted lower skirt
        [_,  _,  W0, O2, O3, BR3, CH3, W2, BR1, CH2, W2, BR1, W0, _,  _,  _],
        # y=14: curved bottom rusted chime resting on floor
        [_,  _,  _,  W0, W2, BR1, W0, W0, BR1, W0, W0, W0, _,  _,  _,  _],
        # y=15: (contact shadow painted via c.shadow)
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-drum.png")


# =============================================================================
# 5. jp-ogv2-in-wh-fallen-panel.png (16x16, 1x1) - Fallen Ceiling Panel & Wires
# =============================================================================
def gen_fallen_panel() -> Path:
    c = Canvas(16, 16)
    wht, con, crm = R["white"], R["concrete"], R["cream"]
    stl, kur, ink = R["steel"], R["kuro"], R["ink"]
    red, org, blu = R["red"], R["orange"], R["blue"]

    W3, W4, W5, W6 = wht[3], wht[4], wht[5], wht[6]
    C0, C1, C2, C3, C4, C5, C6 = con[0], con[1], con[2], con[3], con[4], con[5], con[6]
    CR3, CR4 = crm[3], crm[4]
    S2, S3, S4, S5, S6 = stl[2], stl[3], stl[4], stl[5], stl[6]
    K1, K2 = kur[1], kur[2]
    I0, I1 = ink[0], ink[1]
    R3, R4, O5, B4 = red[3], red[4], org[5], blu[4]
    _ = CLEAR

    # Blocking crashed acoustic gypsum ceiling slab (tilted diagonally) + dangling wires & rubble:
    #   y=0..3 : Snapped black conduit cable splitting into red/copper & blue wires + hanger wire
    #   y=3..11: Skewed gypsum tile with bent aluminum T-bar frame (left/top), diagonal fracture
    #            crack, water stain, and jagged broken right edge
    #   y=11..13: Thick bright chalky gypsum cross-section propped over dark hollow rubble cavity
    #   y=13..15: Scattered broken white plaster chunks & crumbs on floor
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0: snapped black conduit cable & copper spark tip at top-right
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  K1, _,  _,  _,  _,  _,  _],
        # y=1: split live red wire (copper tip O5) & dark cable
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  K2, R4, O5, _,  _,  _,  _],
        # y=2: blue neutral wire + red wire + bent steel suspension wire (x=6)
        [_,  _,  _,  _,  _,  _,  S4, _,  B4, K1, R3, _,  _,  _,  _,  _],
        # y=3: bent aluminum T-bar top rim (x=1..9) + wire entering broken corner
        [_,  S5, S6, S5, S5, S4, S3, S4, K1, C3, _,  _,  _,  _,  _,  _],
        # y=4: sunlit upper-left acoustic gypsum slab + jagged broken right corner
        [_,  S5, W6, W5, C6, W5, C3, W5, C5, W6, C2, _,  _,  _,  _,  _],
        # y=5: acoustic pinholes + diagonal fracture crack starting at x=6
        [_,  S4, W5, C4, W5, C6, C2, W6, C5, C4, W5, C1, _,  _,  _,  _],
        # y=6: tilted slab shifting right + warm water-stain patch (CR4/CR3)
        [_,  _,  S4, W5, C5, C2, W6, CR4, CR3, C5, C3, W6, C1, _,  _,  _],
        # y=7: fracture crack continues + acoustic pinhole texture
        [_,  _,  S3, C5, C2, W6, C5, CR3, C4, C2, C4, C3, C1, _,  _,  _],
        # y=8: mid-lower tilted plaster face
        [_,  _,  S3, C5, W5, C5, C3, C5, C4, C5, C3, W5, C2, I1, _,  _],
        # y=9: lower slab surface approaching thick snapped front edge
        [_,  _,  _,  S2, C4, C5, C4, C3, C4, C3, C4, C3, W6, C1, _,  _],
        # y=10: jagged front lip & bright white broken gypsum core cross-section
        [_,  _,  _,  C1, W6, W6, W5, C4, W6, W5, C4, W6, W5, C1, I1, _],
        # y=11: thick chalky cross-section overhanging dark under-slab cavity
        [_,  _,  W5, C1, C2, W5, W6, W5, C3, W6, W5, C3, C2, I0, I1, _],
        # y=12: dark hollow shadow cavity under propped slab + left plaster chunk
        [_,  W6, C3, I0, I0, I0, C1, I0, I0, C2, W5, C1, I0, I0, _,  _],
        # y=13: grounded shadow + scattered white gypsum chunks (left & right)
        [_,  C2, I0, _,  I0, I0, I0, I0, I0, I0, I0, I0, _,  W6, C3, _],
        # y=14: scattered chalky plaster crumbs on warehouse floor
        [_,  _,  _,  W6, C3, _,  _,  _,  _,  _,  W6, W4, I0, C1, I0, _],
        # y=15: tiny plaster dust speck & shadow
        [_,  _,  _,  I1, I0, _,  _,  _,  _,  _,  I1, I0, _,  _,  _,  _],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-fallen-panel.png")


# =============================================================================
# 6. jp-ogv2-in-wh-glass-shards.png (16x16, 1x1) - Broken Glinting Glass Shards
# =============================================================================
def gen_glass_shards() -> Path:
    c = Canvas(16, 16)
    gls, wht, cw, til = R["glass"], R["white"], R["coolwhite"], R["tile"]

    G0, G1, G2, G3, G4, G5, G6 = gls[0], gls[1], gls[2], gls[3], gls[4], gls[5], gls[6]
    W6 = wht[6]
    CW4, CW5 = cw[4], cw[5]
    T1, T5 = til[1], til[5]
    _ = CLEAR

    # Radial shatter of 5 angular triangular/dagger window-glass shards + 4 tiny splinters.
    # Every sharp shard has a bright specular glint (W6 / CW5), icy cyan refraction (G4..G6),
    # and a crisp dark-glass refractive thickness edge (G0 / G1 — zero #000000).
    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0..1
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=2: tiny top splinter (x=7) + tip of top-right triangular shard (x=10..11)
        [_,  _,  _,  _,  _,  _,  _,  CW5, _,  _,  G5, G3, _,  _,  _,  _],
        # y=3: NW dagger tip (x=2) + top-right shard with bright sparkle at (10,3)
        [_,  _,  G6, _,  _,  _,  _,  G2, _,  G5, W6, G6, G4, _,  _,  _],
        # y=4: NW dagger shard with bright sparkle at (3,4) + top-right refractive edge
        [_,  _,  G4, W6, G5, _,  _,  _,  _,  G1, G2, G3, G1, _,  _,  _],
        # y=5: NW dagger shard base
        [_,  _,  _,  G1, G3, G4, _,  _,  _,  _,  _,  G0, _,  _,  _,  _],
        # y=6: NW shard dark tip shadow + tiny mid-right glint splinter (x=13)
        [_,  _,  _,  _,  G0, G1, _,  _,  _,  _,  _,  _,  _,  CW5, _,  _],
        # y=7: small center-left splinter (x=5) + large central dagger tip (x=7..8)
        [_,  _,  _,  _,  _,  G5, _,  G6, G5, _,  _,  _,  _,  G2, _,  _],
        # y=8: large central jagged glass wedge with blazing sparkle at (8,8)
        [_,  _,  _,  _,  _,  T1, _,  G4, W6, G6, G5, _,  _,  _,  _,  _],
        # y=9: central wedge body & refractive bevel
        [_,  _,  _,  _,  _,  _,  _,  G1, G2, G4, G3, G2, _,  _,  _,  _],
        # y=10: SW shard upper tip (x=4..5) + central wedge dark thickness edge
        [_,  _,  _,  _,  G6, G4, _,  _,  _,  G0, G1, G0, _,  _,  _,  _],
        # y=11: SW shard sparkle at (3,11) + SE shard with sparkle at (12,11)
        [_,  _,  G5, W6, G5, G2, _,  _,  _,  _,  G4, G6, W6, G5, _,  _],
        # y=12: SW shard pointed tip (x=2) & refractive base + SE shard bevel
        [_,  _,  T5, G2, G1, _,  _,  _,  _,  _,  _,  G1, G3, G4, G1, _],
        # y=13: SW shard shadow + tiny bottom splinter (x=7..8) + SE edge
        [_,  _,  G0, _,  _,  _,  _,  CW4, G3, _,  _,  _,  G0, G1, _,  _],
        # y=14: bottom splinter dark glass edge
        [_,  _,  _,  _,  _,  _,  _,  _,  G1, _,  _,  _,  _,  _,  _,  _],
        # y=15
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
    ]
    c.apply_grid(grid)
    return c.save("jp-ogv2-in-wh-glass-shards.png")


def main() -> None:
    outputs = [
        gen_catwalk_rail(),
        gen_crate(),
        gen_debris_paper(),
        gen_drum(),
        gen_fallen_panel(),
        gen_glass_shards(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
