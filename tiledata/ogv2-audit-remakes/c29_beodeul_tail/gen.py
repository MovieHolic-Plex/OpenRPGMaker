#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for c29_beodeul_tail (6 Beodeul port/dungeon 3/4 props).

Targets:
  1. bd-ogv2-pick-sea-cave-vines-2.png           (16x32) - Sea-cave cascading kelp & moss vines
  2. bd-ogv2-pick-temple-ruins-vines-2.png       (16x32) - Ancient temple ruin hanging ivy curtains
  3. bd-ogv2-pick-volcano-cave-hanging-chain.png (16x32) - Heavy forged iron volcano wall chain & hook
  4. bd-ogv2-pick-volcano-cave-lava-strip.png    (32x32) - 3/4 volcanic cavern lava channel & basalt banks
  5. bd-ogv2-out-ivy.png                         (16x32) - Cottage wall-clinging climbing ivy lattice
  6. bd-ogv2-out-ivy-corner.png                  (16x32) - Cottage L-corner eave-to-wall ivy drape
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            r = int(hx[1:3], 16)
            g = int(hx[3:5], 16)
            b = int(hx[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = col

    def save(self, name: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        out = OUT_DIR / name
        im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. bd-ogv2-pick-sea-cave-vines-2.png (16x32)
# ---------------------------------------------------------------------------
def build_sea_cave_vines() -> Path:
    c = Canvas(16, 32)
    teal = R["teal"]
    fol = R["foliage"]
    green = R["green"]
    midori = R["midori"]
    moss = R["moss"]
    glass = R["glass"]

    P = {
        ".": (0, 0, 0, 0),
        "o": teal[0],     # #0c2a34 deep sea-pine outline / cliff shadow
        "f": fol[0],      # #0e2024 deep forest-kelp crevice shadow
        "d": midori[1],   # #1c3638 dark damp slate-moss
        "1": teal[1],     # #144a50 dark sea-teal kelp
        "2": teal[2],     # #20706c mid sea-teal frond
        "3": teal[3],     # #3c9888 lit sea-teal frond
        "4": teal[4],     # #6cbca0 seafoam-teal highlight
        "5": teal[5],     # #a4dcc0 pale sea-mist crest
        "g": green[1],    # #164838 deep sea-emerald
        "G": green[2],    # #247048 mid sea-emerald leaf
        "E": green[3],    # #3c9858 lit emerald frond
        "m": midori[3],   # #3d6a5a muted sea-sage
        "M": midori[4],   # #588868 lit sea-sage cluster
        "S": midori[5],   # #7ea67e bright sage top-lip
        "s": moss[2],     # #566432 olive kelp stem/bladder shadow
        "B": moss[4],     # #98a85e glossy olive kelp float-bladder
        "w": glass[5],    # #86b8c8 damp water bead midtone
        "W": glass[6],    # #c4e0e4 crisp water-glisten specular glint
    }
    grid = [
        ".fooo..foooooof.",  # 0  overhanging sea-moss root crown on cliff lip
        "fo453oo4SM4321fo",  # 1  3/4 damp moss ledge top catching light
        "o4W321f3SW3M21go",  # 2  wet specular glisten on top-left cushion
        "o32G1fo12M3G1E2o",  # 3  thick kelp & moss strands emerging
        "fo2E32o1g1fo342o",  # 4  braiding into left, center, and right curtains
        ".o1G432o1oo.o3Mo",  # 5  cave rock peek-through window opens
        ".fo23W21oo.fo21o",  # 6  water glisten on braided left kelp
        ".oo1G2Bs1ofoE43o",  # 7  sea-bladder pod (Bs) + lush right frond
        "fo3431Go23o3W21o",  # 8  layered leaf clusters + wet glisten right
        "o3M21f1Eo2G12G1o",  # 9  organic overlapping kelp ribbons
        "o2G1o.o3421fo2Eo",  # 10 left outer strand + braided center-right
        "fo21o.fo2SW2o12o",  # 11 sea-sage rosette with water glisten
        ".o32o..o1G321ofo",  # 12
        ".o431o.fo2E431o.",  # 13 left strand swells into layered leaf cluster
        ".o3W2Go.o12B2Go.",  # 14 water glisten + olive kelp nodule
        ".fo2G1o..o3M21o.",  # 15
        "..o1E32o.fo231o.",  # 16 lower tile transition: graceful S-curve braid
        ".fo34M21o.o1G2o.",  # 17 sunlit sage-teal cluster left + slender right vine
        ".o231f1Go.fo3W2o",  # 18 outer-left tip + glistening right frond
        ".fo1o.o23o.o2G1o",  # 19 outer-left tip tapers; two main tendrils continue
        "..oo..fo43o.o12o",  # 20
        "......o3W21ofo2o",  # 21 lower leaf cluster with wet specular glint
        ".....fo2M31o.o3o",  # 22
        ".....o1G2G1o.f1o",  # 23 right tendril narrows toward tip
        ".....fo342fo..wo",  # 24 damp water bead on right tendril tip
        "......o2M1o...W.",  # 25 crisp glistening droplet at (14,25)
        ".....fo2E2o.....",  # 26 primary sea-kelp tail tapers gracefully
        ".....o3421o.....",  # 27
        ".....fo2G1o.....",  # 28
        "......o132o.....",  # 29
        "......foW1f.....",  # 30 glistening water bead clinging to tip
        ".......ooo......",  # 31
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"sea_cave row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-pick-sea-cave-vines-2.png")


# ---------------------------------------------------------------------------
# 2. bd-ogv2-pick-temple-ruins-vines-2.png (16x32)
# ---------------------------------------------------------------------------
def build_temple_ruins_vines() -> Path:
    c = Canvas(16, 32)
    fol = R["foliage"]
    moss = R["moss"]
    green = R["green"]
    wood = R["wood"]
    cedar = R["cedar"]
    cream = R["cream"]
    pink = R["pink"]

    P = {
        ".": (0, 0, 0, 0),
        "o": fol[0],      # #0e2024 deep forest underside leaf shadow
        "m": moss[0],     # #232a1c dark warm-olive shadow
        "1": fol[1],      # #163428 deep forest green
        "2": fol[2],      # #204c2c shaded emerald leaf
        "3": fol[3],      # #2f6a36 mid emerald heart-leaf
        "4": fol[4],      # #4b8c3c sunlit emerald leaf
        "5": fol[5],      # #73b83e bright sunlit leaf lobe
        "6": fol[6],      # #a4d468 sunlit top-left leaf highlight
        "g": green[2],    # #247048 cool emerald leaf accent
        "M": moss[2],     # #566432 shaded warm olive leaf
        "L": moss[3],     # #768644 sunlit warm olive leaf
        "H": moss[4],     # #98a85e golden-olive crown highlight
        "w": wood[1],     # #33202a dark gnarled liana stem
        "W": wood[3],     # #633f2e mid woody creeping vine stem
        "c": cedar[3],    # #9a7048 sunlit woody stem bark
        "F": cream[6],    # #faf3dc pale temple ruin blossom speck
        "P": pink[5],     # #f4c8cc soft pale blossom petal
        "p": pink[3],     # #c47088 blossom calyx accent
    }
    grid = [
        ".mwwom..moowwm..",  # 0  gnarled woody root-stems gripping temple cornice
        "moWc45oo56HLcWom",  # 1  sunlit 3/4 ivy crown spilling over stone lip
        "o56432Ww45FpL32o",  # 2  heart-leaf cluster + pale blossom speck (Fp)
        "o4321owW2342M1go",  # 3  woody stem bifurcating under lush leaves
        "mo354ow1o2L432om",  # 4  layered heart-shaped ivy lobes
        ".o2431Woom3541o.",  # 5  ruin wall peek gap around woody liana
        "mo5632cw.o24L2mo",  # 6  sunlit emerald cluster left + woody stem
        "o4PF41wo.mo3543o",  # 7  tiny pale blossom (PF) nestled in ivy curtain
        "o32321o.mW46531o",  # 8  overlapping sunlit right heart-leaf rosette
        "mo1o342owc4321mo",  # 9  branching woody stem across center-right
        "..o46531Wo2L32o.",  # 10 rich 4-tone emerald/olive leaf cluster
        ".mo3421wo.o3H4o.",  # 11
        ".o5L32go..mo231o",  # 12 warm olive + emerald curtains separate
        ".o32124o..o4531o",  # 13
        ".mo1o465o.o3Fp2o",  # 14 sunlit heart-leaf + tiny pale blossom on right
        "....o3431omo23mo",  # 15
        "...mo2L42Wo.o1o.",  # 16 woody stem peeking between lower curtains
        "..mo56421wo..m..",  # 17 outer-right sprig finishes cleanly
        "..o4532goW3m....",  # 18 main left garland + secondary right stem
        "..o3212o.o45m...",  # 19
        "..mo354o.o3L2o..",  # 20 secondary right heart-leaf cluster
        "...o4Fp2omo21o..",  # 21 delicate blossom speck near lower cluster
        "...o3231o.o34o..",  # 22
        "...mo243o.mo2m..",  # 23
        "....o452o..oo...",  # 24 right ivy strand tapers at y=24
        "...mo3L1o.......",  # 25 left main ivy garland tapers down to y=30
        "...o4531o.......",  # 26
        "...o322om.......",  # 27
        "....o34o........",  # 28
        "....mo2o........",  # 29
        ".....o1o........",  # 30
        "......o.........",  # 31
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"temple_vines row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-pick-temple-ruins-vines-2.png")


# ---------------------------------------------------------------------------
# 3. bd-ogv2-pick-volcano-cave-hanging-chain.png (16x32)
# ---------------------------------------------------------------------------
def build_volcano_hanging_chain() -> Path:
    c = Canvas(16, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    brick = R["brick"]
    rtile = R["rooftile"]
    orange = R["orange"]
    yellow = R["yellow"]

    P = {
        ".": (0, 0, 0, 0),
        "S": ink[0],      # #1a1226 wall drop shadow behind bracket/links
        "k": kuro[0],     # #14121f dark forged iron outline
        "1": kuro[1],     # #201e30 deep forged iron shadow
        "2": steel[1],    # #30303f dark gunmetal iron
        "3": steel[2],    # #484a58 mid forged iron
        "4": steel[3],    # #646874 lit forged steel
        "5": steel[4],    # #848a92 cool steel bevel highlight
        "6": steel[5],    # #a8aeb0 crisp steel catch-light
        "7": steel[6],    # #cdd2d0 peak cool specular glint
        "b": brick[2],    # #6b2c2b subtle warm magma-heated iron shadow
        "r": rtile[3],    # #a04a38 warm crimson-orange rim bounce
        "O": orange[3],   # #d07a2c bright ember-orange rim bounce
        "M": orange[4],   # #e8a448 hot golden-orange magma reflection
        "Y": yellow[4],   # #ecd060 peak ember glint on lowest hook curve
    }
    grid = [
        "....kkkkkkkk....",  # 0  heavy forged iron wall/arch anchor plate
        "...k67655432k...",  # 1  3/4 top bevel of iron bracket catching cool light
        "...k73544326kS..",  # 2  bolted corner rivets (7, 6) + wall shadow
        "...kk32bO31kkS..",  # 3  forged staple boss with warm underside bounce
        ".....k543rkS....",  # 4  heavy anchor collar clamping top link
        "....kk6753kk....",  # 5  Link 1 (front-facing oval): cool steel top-left
        "....k63kk21kS...",  # 6  thick forged side bars framing inner hole
        "....k52..3rkS...",  # 7  open link center + warm magma rim on right
        "....k42kk3OkS...",  # 8  inner bottom arch catching upward lava glow
        ".....k365OkS....",  # 9  Link 2 (edge-on vertical) interlocking Link 1!
        ".....k753rkS....",  # 10 edge-on bar: crisp steel left, warm rim right
        ".....k532OkS....",  # 11 ember bounce on lower vertical link
        "....kk6753kk....",  # 12 Link 3 (front-facing oval) interlocks cleanly
        "....k63kk21kS...",  # 13
        "....k52..3rkS...",  # 14 open link center!
        "....k42kk3OkS...",  # 15
        ".....k365OkS....",  # 16 Link 4 (edge-on vertical) interlocks Link 3
        ".....k753rkS....",  # 17
        ".....k532OkS....",  # 18
        "....kk6753kk....",  # 19 Link 5 (front-facing oval)
        "....k63kk21kS...",  # 20
        "....k52..3rkS...",  # 21 open link center!
        "....k42kk3MkS...",  # 22 stronger magma glow closer to volcano floor
        "....kk364Mkk....",  # 23
        ".....k653OkS....",  # 24 heavy forged swivel shackle collar
        "....k67532rkS...",  # 25 shackle clevis with bright steel bolt pin
        "...k6532kk1kS...",  # 26 thick forged grapple hook spine curving left
        "...k532k..kMk...",  # 27 open hook throat + sharp upturned point (M)
        "...k431k.k6OkS..",  # 28 hook point: cool upper glint (6) + ember rim (O)
        "...kk32454OMkS..",  # 29 heavy forged hook bend lit from below by lava
        "....kk2rOMYkk...",  # 30 intense golden-ember rim bounce on underside
        ".....kkkkkkk....",  # 31 crisp dark iron silhouette
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"volcano_chain row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-pick-volcano-cave-hanging-chain.png")


# ---------------------------------------------------------------------------
# 4. bd-ogv2-pick-volcano-cave-lava-strip.png (32x32)
# ---------------------------------------------------------------------------
def build_volcano_lava_strip() -> Path:
    c = Canvas(32, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    ibushi = R["ibushi"]
    brick = R["brick"]
    rtile = R["rooftile"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    cream = R["cream"]

    P = {
        ".": (0, 0, 0, 0),
        "S": ink[0],      # #1a1226 outer ground contact shadow
        "k": kuro[0],     # #14121f deep basalt outline / chasm crack
        "1": kuro[1],     # #201e30 dark vertical basalt face
        "2": kuro[2],     # #2f2e42 shaded basalt facet / obsidian crust
        "3": kuro[3],     # #414257 mid basalt 3/4 rock plane
        "4": kuro[4],     # #575a6c sunlit 3/4 basalt top ledge
        "5": kuro[5],     # #727685 bright 3/4 basalt top bevel
        "a": asph[3],     # #4c4a5a warm charcoal slag top
        "i": ibushi[4],   # #7c7d88 peak slate highlight on outer bank
        "b": brick[1],    # #4a2236 dark heat-warmed basalt cliff
        "w": brick[2],    # #6b2c2b crimson heat-lit inner rock face
        "W": rtile[2],    # #7a3440 glowing maroon-heated rock lip
        "g": rtile[3],    # #a04a38 strong orange-red heat rim on rock edge
        "r": red[1],      # #641a30 deep cooling magma shear near bank
        "R": red[2],      # #8e2a30 dark crimson magma eddy
        "C": red[3],      # #b84434 crimson-amber magma ridge
        "o": orange[2],   # #a85420 deep amber molten current
        "O": orange[3],   # #d07a2c bright orange molten magma
        "M": orange[4],   # #e8a448 hot golden-orange magma stream
        "G": orange[5],   # #f6cc7c glowing gold-orange core surround
        "Y": yellow[4],   # #ecd060 incandescent yellow magma vein
        "H": yellow[5],   # #f8eca0 white-gold hot magma core
        "X": cream[6],    # #faf3dc peak incandescent magma flare
    }
    grid = [
        "..kkkkkkk..kkkkkkkkkk..kkkkkkk..",  # 0  jagged basalt cavern banks + inflow sill
        ".k454321kkbWgCooOCgWbkk3454321k.",  # 1  3/4 top basalt shelves + heat-lit inflow lip
        "k5i5431bwgROMGYYGMORgwb245i4321k",  # 2  white-gold magma spilling into channel
        "k44321kwROOGYHXXHYGOORwk1344312k",  # 3  incandescent inflow crest (YHXXHY)
        "k3211kwROMGYHYYYYHGYMORwk123211k",  # 4  3/4 south-facing rock cliff (1bw) on north rim
        "k4542bwRCoMGYHMMHYGMoCRwb245321k",  # 5  stepped left & right basalt ledges
        "k5431wgRCoOMGGYYGGMOoCRgw35431kk",  # 6  molten current begins curving right
        "k321bwRCokkkkwgOgOMGYMORwb231k4k",  # 7  Island 1 (x=9..14) top outline + hot right stream
        "k21kwRCoCk3432bwOMGYHYMOgwb1k45k",  # 8  Island 1 3/4 charcoal top (3432)
        "k43bwRCoOk2a31wgOMGHXHYMORwk354k",  # 9  white-hot core sweeping past Island 1
        "k542wgROOk12bwwgMGYHYGMOoCRwb32k",  # 10 Island 1 heat-lit southern vertical edge (12bwwg)
        "k4311wgROOggggOMGYHGMkkkCRrwb11k",  # 11 magma reunites + small slag shard (x=21..23)
        "k321k43wgCOOMMGYHYGMk32kCRrw231k",  # 12 left bank juts out with 3/4 top plane (43)
        "k21k5542bwRCOMGHYGMOwbwkCRwb453k",  # 13 crisp 3/4 rock shelf on left & right banks
        "k11k4431kwRCoMGYHYGMOoCCRwb3542k",  # 14 central hot channel narrows between promontories
        "kk2k321bwgRCoOMGHXHYGMORgwb2431k",  # 15 white-gold flare in narrow rapid!
        ".k3211kwRCoOOMGYHYYHGMOk453211kk",  # 16 right basalt promontory 3/4 top (453) juts in
        "k4532bwRCoOMGYHGMMGGMOk5i5431kS.",  # 17 stream splits around central obsidian raft!
        "k5431wgROMGYHGMkkkkkkwk443211kS.",  # 18 Island 2 (drifting obsidian raft x=15..20)
        "k321kwROMGYHMwk344a32k12211kkSS.",  # 19 left rapid hot core + raft 3/4 top (344a32)
        "k21bwRCoMGHGMwk23g321bwgCRwb34k.",  # 20 glowing magma crack ('g') across obsidian raft!
        "k32wgRCoMGYGMwk12bw21wgOMORwb45k",  # 21 raft 3/4 south face warmed by magma
        "k431wgRCoMGYYMggggggOMGYHMORwk3k",  # 22 currents reconverge below obsidian raft!
        "k321bwRCoOMGYHGGMMGGYHYGMOCRwb2k",  # 23 wide glowing lower cavern pool
        "k211kwgRCoOMGYHHXXHHYGMOoCRgwb1k",  # 24 incandescent bubbling eddy in lower pool
        "kk2342bwgRCoMMGYYYYGMMoCRrwb231k",  # 25 lower-left 3/4 basalt boulder shelf (2342)
        ".k45431kwgRCoOOMMMMOOoCRgw24542k",  # 26 lower-right 3/4 basalt boulder shelf (4542)
        ".k343211kbwgRCCooOOooCCRwb35431k",  # 27 crimson-amber cooling ridges approaching sill
        "..k221k453bwggRRCCCCRRggwb2321kS",  # 28 foreground 3/4 basalt sill rocks (453, 232)
        "..kk11k44321kbwwggggwwbk44311kSS",  # 29 heat-lit inner lip + 3/4 top rim on south rocks
        "...kkkk32211kk23443211k3321kkSS.",  # 30 rugged stepped outer basalt edge + shadow
        "......kkkkkkkkkkkkkkkkkkkkkkSS..",  # 31 crisp dark cavern base silhouette
    ]
    for y, row in enumerate(grid):
        assert len(row) == 32, f"lava_strip row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-pick-volcano-cave-lava-strip.png")


# ---------------------------------------------------------------------------
# 5. bd-ogv2-out-ivy.png (16x32)
# ---------------------------------------------------------------------------
def build_out_ivy() -> Path:
    c = Canvas(16, 32)
    fol = R["foliage"]
    moss = R["moss"]
    green = R["green"]
    wood = R["wood"]
    cedar = R["cedar"]

    P = {
        ".": (0, 0, 0, 0),
        "o": fol[0],      # #0e2024 crisp leaf contact shadow on wall
        "m": moss[0],     # #232a1c warm dark olive shadow
        "1": fol[1],      # #163428 deep forest green
        "2": fol[2],      # #204c2c shaded emerald ivy leaf
        "3": fol[3],      # #2f6a36 mid cottage emerald leaf
        "4": fol[4],      # #4b8c3c sunlit emerald leaf
        "5": fol[5],      # #73b83e bright sunlit leaf lobe
        "6": fol[6],      # #a4d468 dappled sunbeam highlight
        "g": green[2],    # #247048 cool emerald leaf undertone
        "M": moss[2],     # #566432 warm mid-olive leaf
        "L": moss[3],     # #768644 sunlit warm-olive leaf
        "H": moss[4],     # #98a85e tender olive-gold shoot tip
        "w": wood[1],     # #33202a shaded woody climbing stem
        "W": wood[3],     # #633f2e mid woody stem
        "c": cedar[3],    # #9a7048 sunlit woody stem
    }
    grid = [
        "......mo........",  # 0  tender young climbing shoot tip at top
        ".....mH5o..mo...",  # 1  twin upward-reaching ivy shoots
        "....o5642omLHo..",  # 2  dappled sunlit upper leaves
        "....o432W2453o..",  # 3  leaves clinging tightly around fine stem
        "...mo21cw3421mo.",  # 4  sunlit stem node + wall peek-through
        "..mH542Wo.o3L2o.",  # 5  diagonal lattice branch left & right
        ".o56431wo.o4531o",  # 6  layered sunlit rosette on left, mid on right
        ".o432goW3mo232go",  # 7  open cottage-wall diamond window in center!
        ".mo21o3542Wc1omo",  # 8  crisscrossing diagonal stem + emerald cluster
        "...oLW46531wo...",  # 9  central lattice knot of overlapping ivy leaves
        "..mo453432goW3m.",  # 10 branching down-right & down-left
        ".o56421o1o.o454o",  # 11 wall peek-through window (x=8..10)
        ".o432goW2..o3L2o",  # 12 fine woody stem climbing on left-center
        ".mo1234cw.mo231o",  # 13
        "..o4L531Wom4652o",  # 14 lush sunlit leaf cluster on right lattice
        "..o3421woW35431o",  # 15 diagonal woody stem crossing center
        "..mo23goWc2321mo",  # 16 lower tile: continuous climbing lattice!
        "...mw1o4542w1o..",  # 17
        ".mo56435631Wo...",  # 18 broad sunlit emerald & olive leaf spray left
        "o564321342goW3m.",  # 19
        "o432goWo12o.o45o",  # 20 cottage wall peek window (x=6..11)
        "mo2124cw...mo3Lo",  # 21 woody stem curving toward right branch
        "..o3L531o.mW453o",  # 22
        "..mo3421wmw3421o",  # 23 lower stems converging toward main rootstock
        "...o23g2cW232go.",  # 24
        "..mo454345421mo.",  # 25 dense basal ivy rosette above cottage plinth
        "..o5H4323432Wo..",  # 26 warm olive & emerald basal leaves
        "..o4321oW21cw...",  # 27 thick woody climbing trunk peeking through
        "...mo2goWc3L4o..",  # 28 lower-right basal leaf tuft
        ".....oo.wc231o..",  # 29 rooted woody stem base
        "........wW1oo...",  # 30
        "........ww......",  # 31 root anchor at wall base
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"out_ivy row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-out-ivy.png")


# ---------------------------------------------------------------------------
# 6. bd-ogv2-out-ivy-corner.png (16x32)
# ---------------------------------------------------------------------------
def build_out_ivy_corner() -> Path:
    c = Canvas(16, 32)
    fol = R["foliage"]
    moss = R["moss"]
    green = R["green"]
    wood = R["wood"]
    cedar = R["cedar"]
    cream = R["cream"]
    pink = R["pink"]

    P = {
        ".": (0, 0, 0, 0),
        "o": fol[0],      # #0e2024 crisp leaf contact shadow
        "m": moss[0],     # #232a1c warm dark olive shadow
        "1": fol[1],      # #163428 deep forest green
        "2": fol[2],      # #204c2c shaded emerald leaf
        "3": fol[3],      # #2f6a36 mid cottage emerald
        "4": fol[4],      # #4b8c3c sunlit emerald leaf
        "5": fol[5],      # #73b83e bright sunlit leaf lobe
        "6": fol[6],      # #a4d468 dappled sunbeam highlight
        "g": green[2],    # #247048 cool emerald leaf undertone
        "M": moss[2],     # #566432 warm mid-olive leaf
        "L": moss[3],     # #768644 sunlit warm-olive leaf
        "H": moss[4],     # #98a85e bright olive-gold highlight
        "w": wood[1],     # #33202a dark woody eave/corner stem
        "W": wood[3],     # #633f2e mid woody stem
        "c": cedar[3],    # #9a7048 sunlit woody stem
        "F": cream[6],    # #faf3dc tiny pale cottage ivy flower
        "f": cream[4],    # #e4d6a8 shaded flower petal
        "p": pink[4],     # #e09aa8 subtle blush flower center
    }
    grid = [
        "ooowwmooowwmooo.",  # 0  dense top eave stem & crown hugging wall corner
        "5654cW56HL4cW43o",  # 1  sunlit top-left foliage crown wrapping across eave
        "64321W4Fp321w32o",  # 2  tiny pale blossom (Fp) in dense eave crown
        "532g1o3432go1L2o",  # 3  layered 4-tone emerald & olive eave drape
        "4564212L5421o21o",  # 4  thickest foliage mass at top-left corner
        "34532go3431om34o",  # 5  right eave valance begins tapering into scallops
        "23L21Wo232go.o2o",  # 6  woody corner stem + right eave scallop tip
        "46542cw121mo.mo.",  # 7  sunlit rosette wrapping down left wall corner
        "5Fp31wo.oo......",  # 8  L-corner opens cleanly on right (x=8..15)!
        "4342goW3m.......",  # 9  secondary corner tendril branching slightly right
        "212342c54o......",  # 10 lush sunlit leaf cluster along corner edge
        "W35643132o......",  # 11
        "cw4532go1o......",  # 12 woody stem hugging left corner post
        "1o3L421o........",  # 13
        "mo232goW2m......",  # 14 graceful scalloped edge cascading down left side
        "o46531wc45o.....",  # 15 sunlit cluster + stray corner leaf at x=8..10
        "o5432go13L2o....",  # 16 lower tile: cascading corner drape continues
        "o321242o21mo....",  # 17
        "mo1W4Ff3o.......",  # 18 tiny pale blossom (Ff) tucked in mid-corner cluster
        "o34c54321o......",  # 19
        "o453232go.......",  # 20
        "mo3L2121o.......",  # 21 tapering gradually toward lower corner
        ".o23453o........",  # 22
        "mo46531o........",  # 23 dappled highlight on lower leaf cluster
        "o4532go.........",  # 24
        "o32121o.........",  # 25
        "mo2L3o..........",  # 26
        ".o342o..........",  # 27 slender trailing corner tip
        ".mo21o..........",  # 28
        "..o32o..........",  # 29
        "..mo1o..........",  # 30
        "...oo...........",  # 31
    ]
    for y, row in enumerate(grid):
        assert len(row) == 16, f"out_ivy_corner row {y} len={len(row)}"
        for x, ch in enumerate(row):
            c.set(x, y, P[ch])

    return c.save("bd-ogv2-out-ivy-corner.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    outputs = [
        build_sea_cave_vines(),
        build_temple_ruins_vines(),
        build_volcano_hanging_chain(),
        build_volcano_lava_strip(),
        build_out_ivy(),
        build_out_ivy_corner(),
    ]
    for p in outputs:
        print(f"Wrote {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
