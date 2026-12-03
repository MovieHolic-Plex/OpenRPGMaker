#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b14_trash_recycle.

Generates 6 Gold-standard 3/4 top-down 16x16 modern-city Japanese recycling stations
and curbside/alleyway tied garbage bag clusters:
  1. mc-ogv2-prop-recycle3-a.png  (16x16, 1x1) - Konbini/vending silver-white steel triple bin
  2. mc-ogv2-prop-recycle3-b.png  (16x16, 1x1) - Park wooden-slat triple bin w/ slate hoods
  3. mc-ogv2-prop-recycle3-c.png  (16x16, 1x1) - Station-concourse dark-steel sorting unit
  4. mc-ogv2-prop-trashbags-a.png (16x16, 1x1) - 3 milky-white tied curbside garbage bags
  5. mc-ogv2-prop-trashbags-b.png (16x16, 1x1) - Alleyway blue & dark-slate bags + cardboard
  6. mc-ogv2-prop-trashbags-c.png (16x16, 1x1) - Tokyo golden anti-crow mesh netted bag pile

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

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked 16px-grid RGBA pixel canvas restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def paint_grid(self, grid: list[list[RGBA]]) -> None:
        assert len(grid) == self.h, f"Expected {self.h} rows, got {len(grid)}"
        for y, row in enumerate(grid):
            assert len(row) == self.w, f"Row {y}: expected {self.w} cols, got {len(row)}"
            for x, col in enumerate(row):
                if col is not CLEAR:
                    self.px[x, y] = col

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-recycle3-a.png (16x16, 1x1)
#    Japanese konbini / vending-side clean silver-white steel triple bin station
# =============================================================================
def gen_recycle3_a() -> Path:
    c = Canvas(16, 16)
    WH = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    KU = R["kuro"]
    RD = R["red"]
    BL = R["blue"]
    GR = R["green"]
    IN = R["ink"]
    _ = CLEAR

    WH4, WH5, WH6 = WH[4], WH[5], WH[6]
    CW0, CW1, CW2, CW3, CW4, CW5 = CW[0], CW[1], CW[2], CW[3], CW[4], CW[5]
    ST0, ST1, ST2, ST3, ST4, ST5 = ST[0], ST[1], ST[2], ST[3], ST[4], ST[5]
    KU0, KU1 = KU[0], KU[1]
    RD2, RD3, RD4, RD5 = RD[2], RD[3], RD[4], RD[5]
    BL2, BL3, BL4, BL5 = BL[2], BL[3], BL[4], BL[5]
    GR2, GR3, GR4, GR5 = GR[2], GR[3], GR[4], GR[5]
    IN0, IN1 = IN[0], IN[1]

    # 3/4 Top plane: y=1..5 (5 rows / 13 height = 38.5% top face)
    #   Left bay (x=2..4): Red burnable rectangular slot
    #   Mid bay  (x=6..8): Blue PET/can round aperture
    #   Right bay(x=10..12): Green glass round aperture
    # Front vertical enameled white doors: y=6..12 + dark steel plinth y=13 + shadow y=14..15
    grid: list[list[RGBA]] = [
        # y=0 (1px top breathing room)
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (back-top brushed steel lid rim)
        [_,   _,   CW1, CW2, CW2, ST2, CW2, CW1, CW1, ST2, CW1, ST3, ST2, _,   _,   _],
        # y=2 (sloped 3/4 silver-white lid deck + upper color-coded slot collars)
        [_,   CW2, RD5, RD4, RD3, CW3, BL5, BL4, BL3, CW2, GR5, GR4, GR3, ST2, _,   _],
        # y=3 (recessed dark disposal apertures: burnable wide slot + bottle/can round holes)
        [_,   CW4, KU0, KU0, RD2, CW4, BL4, KU0, BL2, CW3, GR4, KU0, GR2, ST1, _,   _],
        # y=4 (lower color-coded slot bevels on 3/4 top hood)
        [_,   CW5, RD4, RD3, RD2, CW4, BL4, BL3, BL2, CW3, GR4, GR3, GR2, ST2, _,   _],
        # y=5 (sunlit 3/4 front-top white/silver lid brow)
        [_,   WH5, WH6, WH6, WH5, CW3, WH6, WH5, CW5, CW2, WH5, CW5, CW4, ST2, _,   _],
        # y=6 (lid overhang shadow & upper cabinet seam)
        [_,   CW1, CW2, CW2, CW1, ST1, CW2, CW1, CW1, ST1, CW1, CW1, ST2, ST0, _,   _],
        # y=7 (color-coded konbini sorting sticker bands w/ crisp white icon dot)
        [_,   CW3, RD4, WH6, RD3, CW1, BL4, WH6, BL3, CW1, GR4, WH6, GR3, ST1, _,   _],
        # y=8 (enameled white steel front doors - sunlit left to cool-shaded right)
        [_,   CW3, WH5, WH5, WH4, CW1, WH5, WH4, CW4, CW0, CW4, CW4, CW3, ST1, _,   _],
        # y=9 (recessed stainless door latches / keyholes at x=3, 7, 11)
        [_,   CW3, WH5, ST3, WH4, CW1, WH4, ST3, CW3, CW0, CW4, ST2, CW3, ST1, _,   _],
        # y=10 (mid-lower enameled white steel doors)
        [_,   CW2, WH5, WH4, CW3, CW1, WH4, CW3, CW3, CW0, CW3, CW3, CW2, ST0, IN1, _],
        # y=11 (lower door face)
        [_,   CW2, WH4, CW3, CW3, CW0, CW3, CW3, CW2, ST1, CW3, CW2, CW1, ST0, IN0, _],
        # y=12 (brushed stainless lower bumper trim)
        [_,   ST2, ST5, ST4, ST3, ST1, ST4, ST4, ST3, ST1, ST3, ST3, ST2, ST0, IN0, _],
        # y=13 (recessed dark-steel kickplate plinth & rubber leveling feet)
        [_,   ST1, KU0, ST2, ST1, ST0, ST1, KU0, ST1, ST0, ST1, KU1, KU0, KU0, IN0, IN1],
        # y=14 (grounded contact shadow)
        [_,   _,   IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN1],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-recycle3-a.png")


# =============================================================================
# 2. mc-ogv2-prop-recycle3-b.png (16x16, 1x1)
#    Park/plaza wooden-slat triple recycling station w/ dark slate hooded chutes
# =============================================================================
def gen_recycle3_b() -> Path:
    c = Canvas(16, 16)
    CD = R["cedar"]
    WD = R["wood"]
    FW = R["floorwood"]
    DW = R["darkwood"]
    IB = R["ibushi"]
    KU = R["kuro"]
    CR = R["cream"]
    WH = R["white"]
    RD = R["red"]
    OR = R["orange"]
    BL = R["blue"]
    GR = R["green"]
    FO = R["foliage"]
    IN = R["ink"]
    _ = CLEAR

    CD2, CD3, CD4, CD5, CD6 = CD[2], CD[3], CD[4], CD[5], CD[6]
    WD0, WD1, WD2, WD3, WD4 = WD[0], WD[1], WD[2], WD[3], WD[4]
    FW3, FW4 = FW[3], FW[4]
    DW0, DW1, DW2 = DW[0], DW[1], DW[2]
    IB2, IB3, IB4, IB5, IB6 = IB[2], IB[3], IB[4], IB[5], IB[6]
    KU0, KU1, KU2 = KU[0], KU[1], KU[2]
    CR6, WH6 = CR[6], WH[6]
    RD2, RD3, RD4, OR4 = RD[2], RD[3], RD[4], OR[4]
    BL2, BL3, BL4, BL5 = BL[2], BL[3], BL[4], BL[5]
    GR2, GR3, FO5, FO6 = GR[2], GR[3], FO[5], FO[6]
    IN0, IN1 = IN[0], IN[1]

    # Scalloped 3-hood dark-slate rain covers (y=1..4) + warm cedar coping (y=5)
    # + vertical timber-slat wrap w/ colored eco plaques (y=6..12) + raised park legs (y=13)
    grid: list[list[RGBA]] = [
        # y=0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (3 individual dark-slate pitched rain-hood crests)
        [_,   _,   IB3, IB4, IB2, _,   IB3, IB4, IB2, _,   IB2, IB3, KU2, _,   _,   _],
        # y=2 (sunlit 3/4 slate hood slopes + wooden corner/divider posts)
        [_,   WD2, IB5, IB6, IB4, WD2, IB5, IB5, IB3, WD1, IB4, IB5, IB3, WD1, _,   _],
        # y=3 (slate hood front eaves overhanging the 3 chutes)
        [_,   WD3, IB4, IB5, IB3, CD3, IB4, IB4, IB2, CD2, IB3, IB4, KU2, WD1, _,   _],
        # y=4 (deep shadowed under-hood chute mouths)
        [_,   CD4, IB2, KU0, KU1, CD3, IB2, KU0, KU1, CD2, KU2, KU0, KU0, WD1, _,   _],
        # y=5 (warm sunlit cedar top frame coping rail)
        [_,   CD5, CD6, CD6, CD5, CD4, CD6, CD5, CD5, CD3, CD5, CD4, CD4, WD2, _,   _],
        # y=6 (recessed shadow groove under timber coping)
        [_,   WD2, WD3, WD2, WD2, WD1, WD2, WD2, WD1, WD1, WD2, WD1, WD1, DW1, _,   _],
        # y=7 (color-coded eco sorting plaques - upper row w/ cream/white icon dots)
        [_,   CD4, RD4, CR6, RD3, WD2, BL4, WH6, BL3, WD2, FO5, CR6, GR3, WD0, _,   _],
        # y=8 (color-coded eco sorting plaques - lower row)
        [_,   CD4, RD3, OR4, RD2, WD2, BL3, BL5, BL2, WD1, GR3, FO6, GR2, WD0, _,   _],
        # y=9 (vertical warm cedar & oak slats inside timber stiles)
        [_,   CD4, CD5, FW3, CD4, WD2, CD5, FW3, CD3, WD1, CD4, WD4, CD3, WD0, _,   _],
        # y=10 (vertical timber slats w/ top-left to right light falloff)
        [_,   CD3, CD5, WD4, FW4, WD2, CD4, WD4, CD3, WD1, CD3, WD3, CD2, WD0, IN1, _],
        # y=11 (lower vertical timber slats)
        [_,   CD3, FW4, WD3, CD4, WD1, CD4, WD3, CD3, WD1, CD3, WD3, WD4, DW1, IN0, _],
        # y=12 (bottom timber rail w/ wrought-iron corner brackets)
        [_,   KU2, CD4, CD3, CD3, WD2, CD3, CD3, WD4, WD1, CD3, WD4, WD3, KU1, IN0, _],
        # y=13 (sturdy short park post legs w/ grounded shadow under raised frame)
        [_,   DW2, WD2, IN0, IN0, DW2, IN0, IN0, IN0, DW1, IN0, IN0, WD1, DW0, IN0, IN1],
        # y=14 (grounded contact shadow)
        [_,   _,   IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN1],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-recycle3-b.png")


# =============================================================================
# 3. mc-ogv2-prop-recycle3-c.png (16x16, 1x1)
#    Sleek JR/Metro station-concourse dark-steel triple sorting bins
# =============================================================================
def gen_recycle3_c() -> Path:
    c = Canvas(16, 16)
    KU = R["kuro"]
    NV = R["navy"]
    ST = R["steel"]
    TL = R["tile"]
    CW = R["coolwhite"]
    GL = R["glass"]
    TE = R["teal"]
    YL = R["yellow"]
    OR = R["orange"]
    IN = R["ink"]
    _ = CLEAR

    KU0, KU1, KU2, KU3 = KU[0], KU[1], KU[2], KU[3]
    NV0, NV1, NV2, NV3 = NV[0], NV[1], NV[2], NV[3]
    ST2, ST3, ST4, ST5, ST6 = ST[2], ST[3], ST[4], ST[5], ST[6]
    TL1, TL2, TL4 = TL[1], TL[2], TL[4]
    CW5 = CW[5]
    GL2, GL3, GL4, GL5, GL6 = GL[2], GL[3], GL[4], GL[5], GL[6]
    TE4 = TE[4]
    YL1, YL3, YL4, YL5 = YL[1], YL[3], YL[4], YL[5]
    OR1, OR3, OR4, OR5 = OR[1], OR[3], OR[4], OR[5]
    IN0, IN1 = IN[0], IN[1]

    # Curved brushed-stainless aerodynamic cowls (y=1..4) + bright cyan/yellow/orange tabs (y=5)
    # + cool dark-charcoal/navy steel housing w/ JR clear security windows (y=6..13)
    grid: list[list[RGBA]] = [
        # y=0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (curved stainless-steel aerodynamic cowl crests)
        [_,   _,   TL4, ST5, ST4, NV1, ST5, ST4, TL4, NV1, ST4, TL4, TL2, _,   _,   _],
        # y=2 (gleaming sunlit brushed-stainless curved hoods + dark navy side cheeks)
        [_,   NV2, CW5, ST6, ST5, KU2, CW5, ST6, ST4, KU2, ST6, ST5, TL4, NV0, _,   _],
        # y=3 (lower curve of stainless cowls sloping toward angled sorting slots)
        [_,   NV2, ST5, ST4, TL4, KU2, ST5, TL4, ST3, KU1, ST4, TL4, ST3, NV0, _,   _],
        # y=4 (recessed angled sorting chutes tucked under stainless hoods)
        [_,   KU3, GL2, KU0, NV0, KU2, YL1, KU0, NV0, KU1, OR1, KU0, KU0, KU0, _,   _],
        # y=5 (high-visibility cyan / yellow / orange sorting tabs along 3/4 brow)
        [_,   NV3, GL6, GL5, TE4, KU3, YL5, YL4, YL3, KU2, OR5, OR4, OR3, NV0, _,   _],
        # y=6 (sleek recessed shadow seam under sorting tab lip)
        [_,   KU2, NV1, NV1, KU1, KU0, NV1, NV1, KU1, KU0, NV1, KU1, KU1, NV0, _,   _],
        # y=7 (upper charcoal-navy doors w/ matching cyan/yellow/orange pictogram dots)
        [_,   KU3, NV2, GL5, NV2, KU1, NV2, YL4, NV1, KU0, NV1, OR4, KU2, NV0, _,   _],
        # y=8 (station security see-through window slits - upper specular glint)
        [_,   KU3, KU3, GL5, NV2, KU1, KU2, GL5, NV1, KU0, NV2, GL4, KU2, NV0, _,   _],
        # y=9 (station security see-through window slits - mid tinted glass)
        [_,   KU3, NV2, GL3, KU2, KU1, NV2, GL3, KU2, KU0, NV1, GL2, KU1, KU0, _,   _],
        # y=10 (station security see-through window slits - lower sill)
        [_,   KU2, NV2, TL2, KU2, KU1, NV1, TL2, KU1, KU0, NV1, TL1, KU1, KU0, IN1, _],
        # y=11 (lower dark-charcoal/navy powder-coated housing)
        [_,   KU2, KU2, NV1, KU2, KU0, KU2, NV1, KU1, KU0, KU1, NV1, KU1, KU0, IN0, _],
        # y=12 (brushed stainless-steel concourse kick-trim)
        [_,   ST3, ST5, ST4, ST4, KU1, ST4, ST4, ST3, KU1, ST4, ST3, ST2, KU0, IN0, _],
        # y=13 (heavy dark-steel recessed station plinth)
        [_,   KU1, KU1, NV0, KU1, KU0, KU1, NV0, KU1, KU0, KU1, NV0, KU0, KU0, IN0, IN1],
        # y=14 (grounded contact shadow)
        [_,   _,   IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN1],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-recycle3-c.png")


# =============================================================================
# 4. mc-ogv2-prop-trashbags-a.png (16x16, 1x1)
#    Japanese curbside morning cluster: 3 plump semi-opaque milky-white bags
# =============================================================================
def gen_trashbags_a() -> Path:
    c = Canvas(16, 16)
    WH = R["white"]
    CW = R["coolwhite"]
    CR = R["cream"]
    PK = R["pink"]
    IN = R["ink"]
    _ = CLEAR

    WH0, WH3, WH4, WH5, WH6 = WH[0], WH[3], WH[4], WH[5], WH[6]
    CW0, CW1, CW2, CW3, CW4 = CW[0], CW[1], CW[2], CW[3], CW[4]
    CR4, CR5, PK5 = CR[4], CR[5], PK[5]
    IN0, IN1 = IN[0], IN[1]

    # 3 plump overlapping semi-opaque polyethylene bags:
    #   - Back-center tall bag (x=4..11, y=1..7) w/ rabbit-ear knot & faint pastel interior
    #   - Front-left bag (x=0..7, y=5..13) w/ rabbit-ear tie & stretched diagonal crease
    #   - Front-right bag (x=7..13, y=6..14) w/ rabbit-ear tie & cool shaded bottom roll
    grid: list[list[RGBA]] = [
        # y=0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (back bag knotted rabbit-ear tips)
        [_,   _,   _,   _,   _,   CW2, WH5, _,   _,   WH5, CW1, _,   _,   _,   _,   _],
        # y=2 (back bag rabbit ears converging to neck)
        [_,   _,   _,   _,   _,   WH5, WH6, CW2, WH6, CW4, CW0, _,   _,   _,   _,   _],
        # y=3 (back bag pinched tie knot)
        [_,   _,   _,   _,   _,   CW1, WH3, WH6, CW3, CW1, _,   _,   _,   _,   _,   _],
        # y=4 (back bag sunlit 3/4 upper dome w/ faint warm semi-opaque carton tint)
        [_,   _,   _,   _,   CW1, WH6, WH6, WH5, CR5, WH4, CW2, CW0, _,   _,   _,   _],
        # y=5 (front-left bag rabbit-ear tips at x=2,5 + back bag belly)
        [_,   _,   CW2, WH5, CW1, WH5, WH5, PK5, CR4, WH4, CW3, CW0, _,   _,   _,   _],
        # y=6 (front-left bag knot x=3..4 + front-right bag rabbit-ear tips x=9,11)
        [_,   _,   CW1, WH6, CW3, WH4, CW2, WH4, CW2, WH6, CW1, WH5, CW1, _,   _,   _],
        # y=7 (front-left bag sunlit upper shoulder + front-right bag cinched knot)
        [_,   CW1, WH6, WH6, WH5, WH4, CW1, CW2, CW1, WH4, WH6, CW3, CW0, _,   _,   _],
        # y=8 (plump 3/4 domes of both front bags separated by crisp overlap crease)
        [CW1, WH6, WH6, WH5, CR5, WH5, CW2, CW0, WH6, WH6, WH5, CW4, CW2, CW0, _,   _],
        # y=9 (stretched specular plastic fold at x=4 + faint translucent interior x=10)
        [CW1, WH5, WH6, WH4, WH6, CW4, CW2, WH0, WH6, WH5, CR5, WH4, CW3, CW0, _,   _],
        # y=10 (diagonal plastic tension creases at x=5 & x=11)
        [CW0, WH4, WH5, CW4, CW3, WH5, CW1, WH0, WH5, CW4, CW3, WH5, CW2, CW0, IN1, _],
        # y=11 (shaded lower plastic bellies curving into contact)
        [CW0, CW3, WH4, CW3, CW2, CW2, CW0, WH0, WH4, CW4, CW3, CW2, CW1, CW0, IN0, _],
        # y=12 (front-left bag bottom roll + front-right bag lower curve)
        [_,   CW0, CW2, CW2, CW1, CW1, CW0, CW1, CW3, CW3, CW2, CW1, CW1, CW0, IN0, _],
        # y=13 (front-left bag grounded base + front-right bag bottom roll)
        [_,   _,   CW0, CW0, CW0, CW0, IN0, CW0, CW1, CW1, CW1, CW0, CW0, IN0, IN0, IN1],
        # y=14 (grounded contact shadow beneath cluster)
        [_,   _,   _,   IN0, IN0, IN0, IN0, IN0, CW0, CW0, CW0, CW0, IN0, IN0, IN1, _],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   _,   IN1, IN1, IN1, IN1, IN0, IN0, IN0, IN0, IN1, IN1, _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-trashbags-a.png")


# =============================================================================
# 5. mc-ogv2-prop-trashbags-b.png (16x16, 1x1)
#    Alleyway pile: royal-blue bag + dark-slate bag + pale bag + leaning cardboard
# =============================================================================
def gen_trashbags_b() -> Path:
    c = Canvas(16, 16)
    BL = R["blue"]
    NV = R["navy"]
    KU = R["kuro"]
    ST = R["steel"]
    WH = R["white"]
    CW = R["coolwhite"]
    CD = R["cedar"]
    WD = R["wood"]
    FW = R["floorwood"]
    CR = R["cream"]
    STW = R["straw"]
    IN = R["ink"]
    _ = CLEAR

    BL2, BL3, BL4, BL5 = BL[2], BL[3], BL[4], BL[5]
    NV0, NV1, NV2 = NV[0], NV[1], NV[2]
    KU0, KU1, KU2, KU3, KU4, KU5, KU6 = KU[0], KU[1], KU[2], KU[3], KU[4], KU[5], KU[6]
    ST6 = ST[6]
    WH4, WH5, WH6 = WH[4], WH[5], WH[6]
    CW0, CW1, CW2, CW3, CW4, CW5 = CW[0], CW[1], CW[2], CW[3], CW[4], CW[5]
    CD3, CD4, CD5, CD6 = CD[3], CD[4], CD[5], CD[6]
    WD0, WD1, WD2, WD3, WD4 = WD[0], WD[1], WD[2], WD[3], WD[4]
    FW4 = FW[4]
    CR5, STW4 = CR[5], STW[4]
    IN0, IN1 = IN[0], IN[1]

    # 4 layered back-alley elements:
    #   - Bulky glossy blue commercial bag (back-left x=1..8, y=1..8) w/ pinpoint specular glint
    #   - Flattened corrugated kraft cardboard bundle leaning beside (x=9..14, y=2..11) w/ tape
    #   - Heavy dark-slate charcoal vinyl bag (front-left x=0..6, y=6..13) w/ crisp vinyl ridges
    #   - Smaller pale tied bag nestled front-right (x=7..12, y=7..14)
    grid: list[list[RGBA]] = [
        # y=0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (royal-blue bag knotted rabbit-ear tips)
        [_,   _,   _,   _,   BL2, BL4, _,   BL3, NV1, _,   _,   _,   _,   _,   _,   _],
        # y=2 (blue bag ears + sunlit top flap of leaning flattened cardboard)
        [_,   _,   _,   _,   BL4, BL5, BL2, BL4, NV1, _,   WD2, CD6, CD5, WD2, _,   _],
        # y=3 (blue bag cinched neck + stepped double-layer kraft cardboard edge)
        [_,   _,   _,   NV1, BL2, BL5, BL3, NV1, _,   WD2, CD6, CD4, CD5, CD4, WD1, _],
        # y=4 (blue bag glossy shoulder w/ WH6 glint + cardboard face)
        [_,   _,   NV1, BL4, WH6, BL5, BL3, BL2, NV0, CD5, CD4, WD3, CD4, WD4, WD1, _],
        # y=5 (blue bag stretched crease + cardboard packing tape strip CR5/STW4)
        [_,   NV1, BL4, BL5, BL3, BL5, BL2, NV2, NV0, CD5, CR5, STW4, CD3, WD3, WD1, _],
        # y=6 (front-left dark-slate bag ears + blue bag + folded cardboard crease)
        [_,   KU2, KU5, KU1, KU4, BL3, BL4, NV2, NV0, CD4, FW4, WD2, CD4, WD3, WD0, _],
        # y=7 (dark-slate bag knot + front-right pale bag ears + cardboard)
        [_,   KU1, KU4, KU6, KU2, BL2, NV1, CW2, WH5, CW1, WH4, WD2, CD3, WD2, WD0, _],
        # y=8 (dark-slate bag ST6 specular shoulder + pale bag cinched knot + cardboard)
        [KU1, KU5, ST6, KU4, KU3, KU2, KU0, CW1, WH4, WH6, CW3, CW0, CD3, WD2, WD0, _],
        # y=9 (dark-slate bag diagonal fold + pale bag sunlit 3/4 dome + cardboard foot)
        [KU1, KU4, KU5, KU5, KU2, KU2, KU0, WH6, WH6, CW5, CW4, CW2, WD2, WD3, WD0, _],
        # y=10 (dark-slate bag tension crease + pale bag specular fold + cardboard base)
        [KU0, KU3, KU4, KU2, KU5, KU1, KU0, WH6, CW5, WH5, CW3, CW2, CW0, WD1, WD0, IN1],
        # y=11 (shaded lower vinyl bellies + cardboard grounded tip)
        [KU0, KU3, KU2, KU2, KU1, KU1, KU0, CW4, CW4, CW3, CW4, CW2, CW0, WD0, IN0, IN1],
        # y=12 (rounded bag undersides + shadow beneath cardboard)
        [_,   KU0, KU2, KU1, KU1, KU0, KU0, CW3, CW3, CW2, CW1, CW1, CW0, IN0, IN0, IN1],
        # y=13 (dark-slate bag grounded base + pale bag bottom roll)
        [_,   _,   KU0, KU0, KU0, KU0, IN0, CW0, CW1, CW1, CW0, CW0, IN0, IN0, IN1, _],
        # y=14 (grounded contact shadow)
        [_,   _,   _,   IN0, IN0, IN0, IN0, IN0, CW0, CW0, CW0, IN0, IN0, IN1, _,   _],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   _,   IN1, IN1, IN1, IN1, IN0, IN0, IN0, IN1, IN1, _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-trashbags-b.png")


# =============================================================================
# 6. mc-ogv2-prop-trashbags-c.png (16x16, 1x1)
#    Tokyo golden-yellow anti-crow mesh net draped over translucent white/yellow bags
# =============================================================================
def gen_trashbags_c() -> Path:
    c = Canvas(16, 16)
    YL = R["yellow"]
    OR = R["orange"]
    WH = R["white"]
    CW = R["coolwhite"]
    CR = R["cream"]
    STW = R["straw"]
    BL = R["blue"]
    IN = R["ink"]
    _ = CLEAR

    YL0, YL1, YL2, YL3, YL4, YL5 = YL[0], YL[1], YL[2], YL[3], YL[4], YL[5]
    OR3, OR4 = OR[3], OR[4]
    WH4, WH5, WH6 = WH[4], WH[5], WH[6]
    CW1, CW2, CW3, CW4, CW5 = CW[1], CW[2], CW[3], CW[4], CW[5]
    CR5, CR6 = CR[5], CR[6]
    STW4, STW5 = STW[4], STW[5]
    BL2, BL3, BL4 = BL[2], BL[3], BL[4]
    IN0, IN1 = IN[0], IN[1]

    # Classic Tokyo residential morning `karasu-yoke netto`:
    #   - Peeking white bag rabbit-ear tie at upper-left (x=4..5, y=1..2)
    #   - 3 plump white & translucent-yellow bags underneath (left white, top-mid yellow-cream,
    #     front-right white) visible through clean 4x4 diagonal golden diamond mesh windows!
    #   - Gathered golden-yellow braided skirt rope + blue lead-chain weight tabs at hem (y=13)
    grid: list[list[RGBA]] = [
        # y=0
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1 (peeking white bag rabbit-ear tip + golden net apex over top bag)
        [_,   _,   _,   _,   CW2, WH6, YL3, YL4, YL3, _,   _,   _,   _,   _,   _,   _],
        # y=2 (draped golden anti-crow net crest catching top-left sun)
        [_,   _,   _,   YL2, WH5, YL5, CR6, YL5, CR5, YL4, YL2, _,   _,   _,   _,   _],
        # y=3 (upper 3/4 mound: golden diagonal cords framing translucent yellow & white bags)
        [_,   _,   YL2, YL5, WH6, YL4, CR6, YL4, CR6, YL3, WH5, YL2, _,   _,   _,   _],
        # y=4 (diamond mesh knot row at x=4, 8 + plump bag highlights inside cells)
        [_,   YL2, WH6, WH6, YL5, WH5, CR6, STW5, YL4, WH5, CW4, YL3, YL1, _,   _,   _],
        # y=5 (diagonal mesh strands at x=3,5,7,9,11 over sunlit left & mid bags)
        [_,   YL3, WH6, YL4, WH6, YL4, CR5, YL4, WH5, YL3, WH5, YL3, CW3, YL1, _,   _],
        # y=6 (diamond mesh knot row at x=2, 6, 10 - wide 3px bag windows between knots!)
        [YL1, YL4, YL5, WH6, WH5, CW3, YL5, WH6, WH5, CW4, YL4, CW4, CW3, YL1, _,   _],
        # y=7 (diagonal mesh strands at x=3,5,7,9,11 + inter-bag seam shadow under net)
        [YL1, WH5, CW4, YL4, WH5, YL4, CW2, YL4, WH6, YL3, CW4, YL2, CW2, YL1, _,   _],
        # y=8 (diamond mesh knot row at x=4, 8, 12 over plump front-left & front-right bags)
        [YL1, WH5, WH6, CW4, YL5, CW3, CW2, WH5, YL4, WH5, CW3, CW2, YL3, YL0, _,   _],
        # y=9 (diagonal mesh strands at x=3,5,7,9,11 curving down the front mound)
        [YL1, CW4, WH5, YL4, CW4, YL3, CW2, YL3, CW4, YL3, CW3, YL2, CW2, YL0, IN1, _],
        # y=10 (lower diamond knot row at x=2, 6, 10 over shaded lower bag bellies)
        [YL0, YL3, YL4, CW4, CW3, CW2, OR4, CW3, CW3, CW2, YL3, CW2, CW1, YL0, IN0, _],
        # y=11 (gathered golden mesh folds pooling toward street skirt)
        [YL0, CW2, YL3, CW3, YL3, CW1, YL3, CW2, YL3, CW2, YL2, CW1, YL2, YL0, IN0, _],
        # y=12 (thick braided golden-yellow anti-crow net skirt border)
        [_,   YL1, YL4, OR4, YL4, YL3, OR4, YL4, YL3, OR3, YL3, YL2, YL2, YL0, IN0, _],
        # y=13 (weighted net hem on pavement w/ classic Tokyo blue lead-rope corner tabs)
        [_,   BL2, BL4, YL2, YL1, YL2, BL2, BL3, YL2, YL1, YL1, BL2, BL3, YL0, IN0, IN1],
        # y=14 (grounded contact shadow under netted mound)
        [_,   _,   IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN0, IN1, _],
        # y=15 (soft outer ground shadow edge)
        [_,   _,   _,   IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, IN1, _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("mc-ogv2-prop-trashbags-c.png")


def main() -> None:
    outputs = [
        gen_recycle3_a(),
        gen_recycle3_b(),
        gen_recycle3_c(),
        gen_trashbags_a(),
        gen_trashbags_b(),
        gen_trashbags_c(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
