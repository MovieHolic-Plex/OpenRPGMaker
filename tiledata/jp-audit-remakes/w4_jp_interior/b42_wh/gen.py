#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 42 (b42_wh).

Generates 6 Gold-standard 16x16 (1x1) 3/4 top-down harbor warehouse interior props:
  1. jp-ogv2-in-wh-item-bag.png     (16x16, 1x1) - Abandoned navy Boston bag (half-open zipper, two handles, white seam)
  2. jp-ogv2-in-wh-item-safe.png    (16x16, 1x1) - Squat black steel floor safe (beveled top, round dial, handle, hinges)
  3. jp-ogv2-in-wh-ladder-hatch.png (16x16, 1x1) - Catwalk floor hatch & yellow safety ladder descending into dark pit
  4. jp-ogv2-in-wh-puddle.png       (16x16, 1x1) - Dark-blue ceiling leak puddle (damp concrete rim, 2 lamp reflections)
  5. jp-ogv2-in-wh-rope-coil.png    (16x16, 1x1) - Concentric coiled cream mooring rope with loose uncoiled end
  6. jp-ogv2-in-wh-rubble.png       (16x16, 1x1) - Fractured concrete rubble pile with bent rusty rebar rods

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
CLEAR: RGBA = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def paint_grid(self, grid: list[list[RGBA]]) -> None:
        assert len(grid) == self.h, f"Expected {self.h} rows, got {len(grid)}"
        for y, row in enumerate(grid):
            assert len(row) == self.w, f"Row {y}: expected {self.w} cols, got {len(row)}"
            for x, col in enumerate(row):
                if col != CLEAR:
                    self.px[x, y] = col

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-wh-item-bag.png (16x16, 1x1) - Abandoned Navy Boston Bag
# =============================================================================
def gen_item_bag() -> Path:
    c = Canvas(16, 16)
    N0, N1, N2, N3, N4, N5 = R["navy"]
    B2, B3, B4, B5 = R["blue"][2], R["blue"][3], R["blue"][4], R["blue"][5]
    W5, W6 = R["white"][5], R["white"][6]
    CW0, CW1, CW2, CW3, CW4, CW5 = R["coolwhite"]
    ST2, ST3, ST4, ST5, ST6 = R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    Y2, Y3, Y4 = R["yellow"][2], R["yellow"][3], R["yellow"][4]
    CR5 = R["cream"][5]
    K0, K1, K2 = R["kuro"][0], R["kuro"][1], R["kuro"][2]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: twin arched carry handles rising above Boston bag top
        [_,   _,   _,   _,  N3,  N4,  N2,   _,   _,  N3,  N4,  N2,   _,   _,   _,   _],
        # y=2: handle loop legs descending to bag crown
        [_,   _,   _,   _,  N4,   _,  N1,   _,   _,  N4,   _,  N1,   _,   _,   _,   _],
        # y=3: rounded 3/4 top back arch + white end-cap piping at x=3,12
        [_,   _,  N1, CW4,  N4,  N5,  N3,  N4,  N3,  N3,  N4,  N2, CW2,  N0,   _,   _],
        # y=4: upper 3/4 crown + unzipped upper zipper teeth (x=4..8)
        [_,  N2, CW5,  N5, ST5, CW4, ST4, CW4, ST3,  N3,  N3,  N2, CW3,  N1,   _,   _],
        # y=5: gaping dark half-open interior (x=4..8) w/ subtle clue glint + brass pull (x=9)
        [_,  N2, CW5,  B4,  K0,  I0, CR5,  Y3,  K0,  Y4, ST3,  K2, CW2,  N1,  N0,   _],
        # y=6: lower zipper teeth lip + sunlit front-top duffel brow
        [_,  N3, CW5,  B5, ST4, CW3, ST3, CW3, ST2,  Y2,  N4,  N3, CW2,  N2,  N0,   _],
        # y=7: upper front wall w/ silver D-ring strap anchors (x=5, 10) & plump end gussets
        [_,  N4,  B4, CW4,  N5, ST6,  B4,  N4,  N4,  N3, ST4,  N3, CW2,  N2,  N0,  I1],
        # y=8: front navy canvas wall w/ 2 vertical webbing straps (x=5, 10) & soft creases
        [_,  N3,  B4, CW4,  B4,  N1,  N4,  B4,  N3,  N2,  N0,  N2, CW1,  N1,  N0,  I1],
        # y=9: mid front canvas wall w/ cushioned fabric shading
        [_,  N3,  N4, CW3,  N4,  N1,  N3,  B3,  N3,  N2,  N0,  N2, CW1,  N1,  N0,  I0],
        # y=10: lower-mid canvas curving toward white seam trim
        [_,  N2,  N3, CW3,  N3,  N1,  N3,  B2,  N3,  N1,  N0,  N1, CW0,  N1,  N0,  I0],
        # y=11: signature horizontal white seam / trim stripe across front
        [_,  N2,  N2,  W6,  W6, CW3,  W5, CW5, CW4, CW3, CW1, CW3, CW2,  N1,  N0,  I0],
        # y=12: lower reinforced navy base bolster
        [_,  N1,  N2, CW2,  N2,  K1,  N2,  N2,  N1,  N1,  K0,  N1, CW0,  N0,  K0,  I0],
        # y=13: dark leather bottom welt + bottom-right contact shadow
        [_,   _,  K1,  N0,  K1,  K0,  N0,  N0,  K1,  N0,  K0,  K1,  N0,  K0,  I0,  I1],
        # y=14: grounded contact shadow
        [_,   _,   _,  I1,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I1,   _],
        # y=15: empty
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-item-bag.png")


# =============================================================================
# 2. jp-ogv2-in-wh-item-safe.png (16x16, 1x1) - Squat Black Steel Clue Safe
# =============================================================================
def gen_item_safe() -> Path:
    c = Canvas(16, 16)
    K0, K1, K2, K3, K4, K5, K6, _K7 = R["kuro"]
    ST1, ST2, ST3, ST4, ST5, ST6 = R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    IB6 = R["ibushi"][6]
    W6 = R["white"][6]
    Y2, Y3, Y4 = R["yellow"][2], R["yellow"][3], R["yellow"][4]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: heavy beveled top-back steel rim
        [_,   _,   _,  K2,  K3,  K3,  K3,  K3,  K2,  K2,  K2,  K2,  K1,   _,   _,   _],
        # y=2: 3/4 gunmetal steel top face row 1 w/ corner rivets & diagonal metallic sheen
        [_,   _,  K3, ST6, ST5,  K6,  K5,  K5,  K4,  K4,  K3,  K3,  K4,  K1,   _,   _],
        # y=3: 3/4 gunmetal steel top face row 2
        [_,   _,  K4,  K6,  K6, ST5,  K5,  K4,  K4,  K4,  K3,  K3,  K3,  K1,   _,   _],
        # y=4: 3/4 gunmetal steel top face row 3 w/ front corner bolts
        [_,   _,  K4, ST6,  K5,  K5,  K5,  K4,  K4,  K3,  K3,  K3,  K4,  K1,   _,   _],
        # y=5: crisp sunlit front-top beveled steel brow (~36% top plane)
        [_,   _,  K5, ST6, ST6, ST5,  K6,  K5,  K5,  K4,  K4,  K4,  K3,  K1,   _,   _],
        # y=6: recessed vault door upper seam framed by thick steel chassis
        [_,   _,  K4,  K3,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K2,  K1,   _,   _],
        # y=7: upper left barrel hinge (x=3) + brass dial index mark (x=6..7)
        [_,   _,  K4, ST6,  K3,  K3,  Y4,  Y3,  K3,  K2,  K2,  K2,  K2,  K0,  I1,   _],
        # y=8: upper hinge body + knurled dial upper arc (x=5..7) + chrome handle top (x=10..11)
        [_,   _,  K3, ST3,  K3, ST5, IB6, ST4,  K2,  K2, ST6, ST4,  K2,  K0,  I0,   _],
        # y=9: round dial center w/ bright spindle hub (x=6) + vertical lever handle shaft
        [_,   _,  K3,  K2,  K2, ST5,  W6,  K0, ST3,  K2, ST5,  K1,  K1,  K0,  I0,   _],
        # y=10: lower barrel hinge cap (x=3) + dial lower rim + brass clue keyhole escutcheon (x=10)
        [_,   _,  K3, ST5,  K2, ST3, ST2,  K0,  K1,  K1,  Y4,  K0,  K1,  K0,  I0,   _],
        # y=11: lower hinge body + shaded vault door + keyhole bottom
        [_,   _,  K2, ST3,  K2,  K2,  K2,  K1,  K1,  K1,  Y2,  K1,  K1,  K0,  I0,  I1],
        # y=12: recessed bottom vault door seam
        [_,   _,  K2,  K2,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K1,  K0,  I0,  I1],
        # y=13: heavy steel lower sill & corner safe feet
        [_,   _,  K1, ST2,  K1,  K0, ST1,  K1,  K1,  K1,  K0,  K1,  K1,  K0,  I0,  I1],
        # y=14: squat safe feet pads (x=3..4, 11..12) & grounded contact shadow
        [_,   _,   _,  K0,  K0,  I0,  I0,  I0,  I0,  I0,  I0,  K0,  K0,  I0,  I0,   _],
        # y=15: soft outer shadow feather
        [_,   _,   _,   _,  I1,  I1,  I1,  I1,  I1,  I1,  I1,  I1,  I1,  I1,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-item-safe.png")


# =============================================================================
# 3. jp-ogv2-in-wh-ladder-hatch.png (16x16, 1x1) - Catwalk Hatch & Yellow Ladder
# =============================================================================
def gen_ladder_hatch() -> Path:
    c = Canvas(16, 16)
    K0, K1, K2, K3, K4 = R["kuro"][0], R["kuro"][1], R["kuro"][2], R["kuro"][3], R["kuro"][4]
    ST1, ST2, ST3, ST4, ST5, ST6 = R["steel"][1], R["steel"][2], R["steel"][3], R["steel"][4], R["steel"][5], R["steel"][6]
    Y0, Y1, Y2, Y3, Y4, Y5 = R["yellow"]
    O0, O1, O2, O3 = R["orange"][0], R["orange"][1], R["orange"][2], R["orange"][3]
    N0 = R["navy"][0]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: twin arched safety-yellow ladder handhold loops rising above north rim
        [_,   _,   _,   _,  Y4,  Y5,   _,   _,   _,   _,  Y4,  Y5,   _,   _,   _,   _],
        # y=1: handhold loops curving over north steel coaming edge
        [_,   _,  K2,  Y3,  Y5,  O3,  K2,  K2,  K2,  K2,  O2,  Y5,  Y3,  K1,   _,   _],
        # y=2: sunlit north steel hatch coaming top w/ corner rivets & bolted loop bases
        [_,  K3, ST6, ST5,  Y5,  Y3, ST4, ST4, ST3, ST3,  Y2,  Y4, ST3, ST4,  K1,   _],
        # y=3: inner north steel shaft lip stepping down + yellow vertical rails (x=4, 11)
        [_,  K3, ST4,  K2,  Y5,  O2,  K2, ST1, ST1,  K2,  O1,  Y4,  K1, ST2,  K0,   _],
        # y=4: upper recessed shaft wall shadow + vertical yellow ladder stringers
        [_,  K4, ST4,  K1,  Y4,  K1,  K1,  K1,  K1,  K1,  K1,  Y3,  K0, ST2,  K0,   _],
        # y=5: 1st sunlit ladder rung (x=5..10) over pitch-dark shaft abyss
        [_,  K3, ST5,  N0,  Y4,  Y4,  Y5,  Y4,  Y3,  Y3,  O3,  Y3,  K0, ST2,  K0,  I1],
        # y=6: pitch-dark shaft abyss below 1st rung (N0/K0, zero pure black)
        [_,  K3, ST4,  N0,  Y4,  O1,  N0,  N0,  K0,  K0,  O0,  Y3,  K0, ST1,  K0,  I0],
        # y=7: deep dark shaft interior + bolted side steel coaming curbs
        [_,  K3, ST5,  K0,  Y3,  K0,  N0,  N0,  N0,  K0,  K0,  Y2,  K0, ST2,  K0,  I0],
        # y=8: 2nd mid-depth ladder rung (x=5..10) descending into shadow
        [_,  K3, ST4,  K0,  Y3,  Y3,  Y3,  Y2,  Y2,  O2,  O1,  Y2,  K0, ST1,  K0,  I0],
        # y=9: deep dark abyss below 2nd rung
        [_,  K2, ST4,  K0,  Y2,  K0,  K0,  N0,  N0,  K0,  K0,  Y1,  K0, ST1,  K0,  I0],
        # y=10: lower abyss + rails fading into darkness
        [_,  K2, ST3,  K0,  Y2,  K0,  N0,  N0,  K0,  K0,  K0,  Y1,  K0, ST1,  K0,  I0],
        # y=11: 3rd deep dim ladder rung (x=5..10) glimpsed just before south coaming
        [_,  K2, ST4,  K0,  Y1,  Y1,  Y1,  O1,  O1,  Y0,  Y0,  Y0,  K0, ST1,  K0,  I0],
        # y=12: sunlit south steel coaming top rim w/ corner rivets & diamond-plate sheen
        [_,  K3, ST6, ST5, ST5, ST4, ST5, ST4, ST4, ST3, ST4, ST3, ST3, ST4,  K0,  I0],
        # y=13: 3/4 front vertical steel coaming curb face sitting proud on catwalk floor
        [_,  K1,  K3, ST3, ST2,  K2, ST2,  K2, ST2,  K2, ST1,  K1, ST1,  K1,  K0,  I0],
        # y=14: dark steel coaming base outline + right contact shadow
        [_,   _,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  K0,  I0,  I1],
        # y=15: grounded contact shadow along bottom-right
        [_,   _,   _,  I1,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I1,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-ladder-hatch.png")


# =============================================================================
# 4. jp-ogv2-in-wh-puddle.png (16x16, 1x1) - Dark-Blue Ceiling Leak Puddle
# =============================================================================
def gen_puddle() -> Path:
    c = Canvas(16, 16)
    PV0, PV1 = R["pavement"][0], R["pavement"][1]
    AS1, AS2 = R["asphalt"][1], R["asphalt"][2]
    GL0, GL1, GL2, GL3, GL4, GL5, GL6 = R["glass"]
    TL0, TL1, TL2, TL3 = R["tile"][0], R["tile"][1], R["tile"][2], R["tile"][3]
    NV0 = R["navy"][0]
    CW5 = R["coolwhite"][5]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0..2: empty floor margin (natural flush puddle)
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=3: damp concrete outer wetting border (north edge)
        [_,   _,   _,   _,   _, AS2, PV1, PV1, AS2, AS2,   _,   _,   _,   _,   _,   _],
        # y=4: upper damp edge + satellite splash droplet rim at x=13..14
        [_,   _,   _, AS2, PV0, TL0, GL0, GL0, TL0, PV0, AS2,   _,   _, AS2, PV1,   _],
        # y=5: deep dark-blue northern water body + tiny satellite droplet (x=13..14)
        [_,   _, AS2, PV0, GL0, NV0, GL0, GL1, GL1, GL0, TL0, PV0,   _, PV0, GL2,   _],
        # y=6: ceiling fluorescent lamp reflection streak #1 (x=4..8) on dark water
        [_, AS2, PV0, GL0, GL4, GL6, CW5, GL5, GL3, GL1, GL1, TL1, PV0, AS2,   _,   _],
        # y=7: dark indigo-blue water between the twin lamp reflections
        [_, PV1, TL0, GL1, GL1, GL2, GL2, GL1, GL0, GL1, GL2, GL1, TL0, PV0, AS2,   _],
        # y=8: coalescing lower-right puddle lobe
        [_, PV1, TL0, GL1, GL1, GL1, TL1, GL1, GL2, GL2, GL1, GL1, GL1, TL0, PV0,   _],
        # y=9: ceiling fluorescent lamp reflection streak #2 (x=7..11)
        [_, AS2, PV0, TL1, GL2, GL2, TL1, GL4, GL6, GL6, GL5, GL3, GL2, TL1, PV0,   _],
        # y=10: lower pool w/ subtle surface-tension meniscus sheen
        [_,   _, AS2, PV0, TL1, GL2, GL2, TL2, GL3, GL3, TL2, GL2, TL2, PV0, AS2,   _],
        # y=11: lower meniscus highlight inside dark damp concrete wetting rim
        [_,   _,   _, AS2, PV0, PV0, TL2, TL3, TL3, GL3, TL3, TL2, PV0, AS1,   _,   _],
        # y=12: south damp concrete wetting border
        [_,   _,   _,   _,   _, AS2, AS1, PV0, PV0, PV0, AS1, AS2,   _,   _,   _,   _],
        # y=13..15: empty floor margin
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-puddle.png")


# =============================================================================
# 5. jp-ogv2-in-wh-rope-coil.png (16x16, 1x1) - Coiled Cream Mooring Rope
# =============================================================================
def gen_rope_coil() -> Path:
    c = Canvas(16, 16)
    _CR0, CR1, CR2, CR3, CR4, CR5, CR6 = R["cream"]
    STW0, STW1 = R["straw"][0], R["straw"][1]
    SO0 = R["soil"][0]
    BR3 = R["brick"][3]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0..1: breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=2: north crest of outer concentric rope ring
        [_,   _,   _,   _, STW1, CR4, CR6, CR5, CR6, CR3, STW1,   _,   _,   _,   _,   _],
        # y=3: sunlit twisted strands on north outer hawser turn
        [_,   _, STW1, CR5, CR6, CR4, CR5, CR4, CR3, CR4, CR3, CR2, STW0,   _,   _,   _],
        # y=4: concentric spiral groove separating outer & inner turns (north)
        [_, STW1, CR5, CR4, STW1, CR1, STW1, CR1, STW1, CR1, STW0, CR3, CR2, STW0,   _,   _],
        # y=5: inner concentric rope ring (north arc, x=4..9) w/ twisted strand ticks
        [_,  CR4, CR6, STW1, CR4, CR6, CR5, CR6, CR4, CR3, STW0, CR3, CR2, STW0,   _,   _],
        # y=6: dark recessed center hole of coil (x=6..7) flanked by inner & outer turns
        [_,  CR5, CR4, STW1, CR5, CR4,  I0, SO0, CR3, CR2, STW0, CR4, CR2, SO0,   _,   _],
        # y=7: inner concentric rope ring (south arc, x=4..9) closing around center well
        [_,  CR4, CR5, STW1, CR4, CR5, CR6, CR4, CR5, CR3, STW0, CR3, CR2, SO0,   _,   _],
        # y=8: concentric spiral groove separating inner & outer turns (south)
        [_, STW1, CR5, CR4, STW1, CR1, STW1, CR1, STW1, STW0, STW0, CR3, CR1, SO0,  I1,   _],
        # y=9: sunlit front-top crest of outer rope turn w/ diagonal braided highlights
        [_, STW0, CR4, CR6, CR5, CR4, CR6, CR5, CR3, CR5, CR4, CR2, STW0,  I0,  I1,   _],
        # y=10: horizontal stack seam between upper & lower coil wraps + tail peeling off (x=11..13)
        [_,   _, SO0, STW1, CR2, STW1, CR2, STW1, CR1, STW0, STW0, CR4, CR5, STW1,   _,   _],
        # y=11: 3/4 lower stacked base hawser wrap + loose rope strand curving down-right
        [_,   _, SO0, CR3, CR4, CR2, CR4, CR3, CR2, CR3, STW0, SO0, STW1, CR5, CR3,  I1],
        # y=12: dark hemp bottom outline of coil + sailor's red whipping band (x=13) on tail
        [_,   _,   _, SO0, STW0, SO0, SO0, STW0, SO0, SO0,  I0,  I0, SO0, BR3, CR4, SO0],
        # y=13: grounded shadow under main coil + frayed cream rope end tip (x=13..14)
        [_,   _,   _,   _,  I1,  I0,  I0,  I0,  I0,  I0,  I0,  I1, SO0, CR6, CR3,  I0],
        # y=14: grounded shadow under loose rope tip
        [_,   _,   _,   _,   _,  I1,  I1,  I1,  I1,  I1,   _,   _,   _, SO0,  I0,  I1],
        # y=15: empty
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-rope-coil.png")


# =============================================================================
# 6. jp-ogv2-in-wh-rubble.png (16x16, 1x1) - Concrete Rubble Pile w/ Bent Rebar
# =============================================================================
def gen_rubble() -> Path:
    c = Canvas(16, 16)
    _C0, _C1, C2, C3, C4, C5, C6 = R["concrete"]
    P0, P1, P2 = R["pavement"][0], R["pavement"][1], R["pavement"][2]
    S5 = R["stone"][5]
    R2, R3, R4, R5 = R["brick"][2], R["brick"][3], R["brick"][4], R["brick"][5]
    K0 = R["kuro"][0]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid: list[list[RGBA]] = [
        # y=0: breathing room
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=1: bent rusty rebar #1 arching up-left above fractured concrete
        [_,   _,   _,  R4,  R5,  R3,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
        # y=2: hooked rebar tip (x=2) + upper slab back edge (x=7..12) + rebar #2 tip (x=13)
        [_,   _,  R3,   _,   _,  R4,  R2,  P1,  C5,  C6,  C5,  C4,  P1,  R4,   _,   _],
        # y=3: bright sunlit 3/4 top plane of upper broken concrete slab + protruding rebars
        [_,   _,   _,   _,   _,  P1,  R3,  R2,  C6,  C6,  S5,  C5,  R3,  R2,   _,   _],
        # y=4: lower sunlit top plane of upper slab + top apex of left wedge slab
        [_,   _,  P1,  C4,  P1,  P0,  C5,  C6,  C5,  C4,  C5,  C4,  C3,  P0,   _,   _],
        # y=5: sunlit top plane of left wedge slab (x=2..4) + shaded face of upper slab (x=6..12)
        [_,  P1,  C6,  C5,  S5,  P0,  C3,  C2,  P2,  C3,  C2,  P2,  P1,  P0,   _,   _],
        # y=6: left slab brow + twisted rebar #3 in deep central crevice (x=6..7)
        [_,  P1,  C5,  C6,  C4,  K0,  R4,  R2,  P1,  P0,  P1,  C4,  C3,  P0,   _,   _],
        # y=7: left slab vertical face + deep shadow pocket + sunlit top of front-right slab (x=8..13)
        [_,  P1,  C3,  C2,  P2,  P0,  K0,  I0,  C5,  C6,  C5,  S5,  C4,  P1,   _,   _],
        # y=8: sunlit top of front-left chunk (x=4..7) + deep crack (x=8) + front-right top brow
        [_,  P0,  C2,  P1,  C6,  C5,  S5,  C4,  K0,  C6,  C5,  C4,  C4,  P1,  P0,   _],
        # y=9: front-left chunk top/brow + deep vertical crack + front-right fractured face
        [_,  P0,  P1,  K0,  C5,  C6,  C4,  C3,  K0,  C3,  C3,  P2,  C2,  P1,  P0,  I1],
        # y=10: rusty rebar stub on left (x=1..2) + pitted vertical concrete faces & deep shadow
        [_,  R4,  R2,  P1,  C3,  C2,  P2,  P1,  K0,  C2,  P2,  C3,  P1,  P1,  P0,  I0],
        # y=11: broken spall pebble on left (x=1..2) + lower shaded faces of front chunks
        [_,  P1,  C4,  P1,  C2,  P2,  P1,  P0,  I0,  P2,  P1,  C2,  P1,  P0,  K0,  I0],
        # y=12: rubble base outlines + small broken concrete chip on right (x=13)
        [_,  P0,  P1,  P0,  P1,  P1,  P0,  K0,  K0,  P1,  P1,  P0,  P0,  C3,  P0,  I0],
        # y=13: heavy impassable base rim & inner contact shadow
        [_,   _,  I1,  I0,  K0,  K0,  K0,  I0,  I0,  K0,  K0,  K0,  I0,  P0,  I0,  I1],
        # y=14: grounded bottom-right contact shadow
        [_,   _,   _,  I1,  I1,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I0,  I1,   _],
        # y=15: empty
        [_,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _,   _],
    ]
    c.paint_grid(grid)
    return c.save("jp-ogv2-in-wh-rubble.png")


def main() -> None:
    outputs = [
        gen_item_bag(),
        gen_item_safe(),
        gen_ladder_hatch(),
        gen_puddle(),
        gen_rope_coil(),
        gen_rubble(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
