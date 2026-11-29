#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Fallen Star (beodeul_city P2 remake) — Wave 4: Medieval-Fantasy Aqueduct Pipes, Valve, Bones & Stone Rubble.

Generates 6 1x RGBA PNGs locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  1. fs-p2-bd-aqueduct-sewer-valve-wheel.png  (16x32)
  2. fs-p2-bd-aqueduct-sewer-pipe-copper.png  (16x16)
  3. fs-p2-bd-aqueduct-sewer-manifold-3.png   (48x32)
  4. fs-p2-bd-aqueduct-sewer-bones.png        (16x16)
  5. fs-p2-bd-aqueduct-sewer-rubble.png       (16x16)
  6. fs-p2-bd-dungeon-theme-rubble-heap.png   (32x32)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in hex_list]
        for c in ramps[name]:
            allowed_rgb.add(c[:3])
    return ramps, allowed_rgb


def render_grid(rows: list[str], cmap: dict[str, tuple[int, int, int, int]], w: int, h: int) -> Image.Image:
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} length {len(row)} != {w}: {row!r}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def build_metal_cmap(R: dict[str, list[tuple[int, int, int, int]]]) -> dict[str, tuple[int, int, int, int]]:
    return {
        # Crimson iron valve wheel
        "m": R["maple"][0],      # #2c1024 deep crimson-iron outline
        "d": R["red"][0],        # #3a1030 dark rim underside
        "u": R["red"][1],        # #641a30 shaded red iron
        "r": R["red"][2],        # #8e2a30 mid crimson iron
        "R": R["red"][3],        # #b84434 lit crimson iron
        "F": R["red"][4],        # #d86a44 bright wheel bevel
        "P": R["red"][5],        # #ee9a6a specular wheel highlight
        # Copper barrel ramp
        "D": R["darkwood"][1],   # #22141c deepest copper-bronze outline
        "o": R["orange"][0],     # #4a2028 warm copper top/side contour
        "w": R["floorwood"][0],  # #3c1e24 deep bronze core shadow
        "f": R["floorwood"][1],  # #5c3020 dark bronze
        "v": R["floorwood"][2],  # #804818 warm underside bounce
        "B": R["orange"][1],     # #783420 shaded bronze
        "A": R["orange"][2],     # #a85420 rich core copper
        "K": R["rooftile"][4],   # #c67832 warm mid-bright copper
        "C": R["orange"][3],     # #d07a2c sunlit copper
        "W": R["rooftile"][5],   # #e0a04c bright copper sheen
        "E": R["orange"][4],     # #e8a448 pre-specular copper
        "G": R["orange"][5],     # #f6cc7c primary cylindrical highlight
        "L": R["rooftile"][6],   # #ecdb95 specular metallic glint
        # Brass / bronze flanges & bolts
        "b": R["yellow"][0],     # #4a3020 dark brass outline
        "y": R["yellow"][1],     # #7a5420 shaded brass
        "Y": R["yellow"][2],     # #aa8024 mid brass
        "h": R["yellow"][3],     # #d4ac38 lit brass flange
        "J": R["yellow"][4],     # #ecd060 bright brass bevel
        "H": R["yellow"][5],     # #f8eca0 bright brass bolt specular
        # Verdigris patina
        "Q": R["teal"][1],       # #144a50 deep verdigris shadow
        "T": R["teal"][2],       # #20706c dark verdigris
        "t": R["teal"][3],       # #3c9888 mid verdigris patina
        "q": R["teal"][4],       # #6cbca0 bright verdigris fleck
        "M": R["midori"][2],     # #2a4e48 subtle green-bronze oxidation
        "n": R["midori"][3],     # #3d6a5a muted patina
        # Dark forged iron / steel brackets & bolts
        "k": R["steel"][0],      # #1c1c2c dark iron outline
        "s": R["steel"][1],      # #30303f dark iron body
        "S": R["steel"][2],      # #484a58 mid iron facet
        "z": R["steel"][3],      # #646874 lit iron edge
        "Z": R["steel"][4],      # #848a92 steel bolt / spindle sheen
        "X": R["steel"][5],      # #a8aeb0 bright steel highlight
        # Stone plinth & grounded opaque shadow
        "I": R["ink"][0],        # #1a1226 deep crevice
        "a": R["asphalt"][0],    # #1c1a2c opaque ground shadow
        "p": R["pavement"][0],   # #2a2640 stone shadow
        "1": R["pavement"][1],   # #403a56 dark stone base
        "2": R["pavement"][2],   # #5a546c shaded stone base
        "3": R["pavement"][3],   # #767084 mid stone base
        "4": R["pavement"][4],   # #948e98 lit stone base
        "5": R["pavement"][5],   # #b2aca8stone bevel highlight
    }


def gen_valve_wheel(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """1. fs-p2-bd-aqueduct-sewer-valve-wheel.png (16x32)"""
    cmap = build_metal_cmap(R)
    rows = [
        "........" "........",  # 00
        "........" "........",  # 01
        "....mRFF" "FRrm....",  # 02 top rim of 3/4 crimson wheel
        "..mRF..R" "u..FRm..",  # 03 upper rim + 2 open spoke holes
        ".mRFuRSH" "hsruFRm.",  # 04 horizontal spokes + brass hub nut
        ".muR..sZ" "Ss..Rum.",  # 05 lower-mid rim + 2 open spoke holes
        "..muRFFP" "FFRrum..",  # 06 sunlit front rim of 3/4 wheel
        "...mdduu" "uuddm...",  # 07 3D underside thickness of iron wheel
        "......kX" "Sk......",  # 08 polished steel valve stem
        ".....bJH" "hYb.....",  # 09 brass packing gland nut
        "...obJHL" "Ghhbo...",  # 10 upper bolted collar flange (top)
        "...DybYt" "YYybo...",  # 11 upper flange underside + verdigris dot
        "....owBA" "ABwD....",  # 12 shadow step under upper flange
        "....oCGE" "ABwD....",  # 13 vertical copper standpipe
        "....oCLE" "ABwD....",  # 14 bright cylindrical glint
        "....oCGE" "ABwD....",  # 15 copper standpipe
        "....oCGE" "AMwD....",  # 16 subtle bronze oxidation before ring
        "...obJHG" "Jhhbo...",  # 17 middle bolted reinforcement collar
        "...DybYT" "tYybo...",  # 18 collar lower edge + verdigris
        "....oCGE" "tBwD....",  # 19 tiny verdigris patina drip
        "....oCGE" "ABwD....",  # 20 lower copper standpipe
        "....oCLE" "ABwD....",  # 21 specular copper highlight
        "....oCGE" "ABwD....",  # 22 copper standpipe
        "....oCGE" "AnwD....",  # 23 lower patina accent
        "...oCGEE" "KAbwD...",  # 24 flared conical bronze neck
        "..obJHGH" "JhhYbo..",  # 25 wide bolted bronze base flange
        "..DybYtY" "hYYybo..",  # 26 bronze base flange bevel + patina
        "..p45455" "4321pa..",  # 27 stone floor plinth top bevel
        "..I23332" "2110aa..".replace("0", "p"),  # 28 stone plinth front face
        "...IIppI" "IIIaaa..",  # 29 grounded base & cast shadow
        ".....aaa" "aaaaa...",  # 30 subtle floor shadow
        "........" "........",  # 31
    ]
    return render_grid(rows, cmap, 16, 32)


def gen_pipe_copper(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """2. fs-p2-bd-aqueduct-sewer-pipe-copper.png (16x16)"""
    cmap = build_metal_cmap(R)
    rows = [
        "........" "........",  # 00
        "........" "........",  # 01
        "........" "........",  # 02
        "......bJ" "hb......",  # 03 center bolted collar flange top cap
        "ooooooJH" "hYoooooo",  # 04 pipe top contour (x=0..15) + top bolt
        "EEEECEhJ" "hYCEEEEE",  # 05 upper curve sheen + flange step
        "GGLGGGJH" "JYGGGLGG",  # 06 3/4 cylindrical specular highlight
        "CCCCAChX" "SyBCCCCC",  # 07 sunlit copper + central steel hex bolt
        "AAAAABYY" "tbBAAAAA",  # 08 rich core copper + verdigris accent
        "BBMBBByT" "qbQBBnBB",  # 09 warm oxidized bronze + teal verdigris
        "wwfwwDbY" "ybDwwfww",  # 10 underside bounce + deep bronze shadow
        "DDDDDDDw" "bDDDDDDD",  # 11 bottom pipe outline
        "ppppppkS" "sIpppppp",  # 12 wall shadow + iron anchor bracket
        "......pa" "ap......",  # 13 bracket shadow
        "........" "........",  # 14
        "........" "........",  # 15
    ]
    return render_grid(rows, cmap, 16, 16)


def gen_manifold_3(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """3. fs-p2-bd-aqueduct-sewer-manifold-3.png (48x32)"""
    cmap = build_metal_cmap(R)
    W, H = 48, 32
    grid = [["." for _ in range(W)] for _ in range(H)]

    def put(x: int, y: int, ch: str) -> None:
        if 0 <= x < W and 0 <= y < H and ch != ".":
            grid[y][x] = ch

    def stamp(x0: int, y0: int, lines: list[str]) -> None:
        for dy, line in enumerate(lines):
            for dx, ch in enumerate(line):
                if ch != ".":
                    put(x0 + dx, y0 + dy, ch)

    # 1) Grounded shadow under twin iron support brackets + subtle broken span shadow
    for x in range(3, 46):
        if x <= 11 or x >= 36:
            put(x, 29, "p")
            put(x, 30, "a")
        elif 12 <= x <= 35:
            put(x, 29, "a")

    # 2) Main heavy cylindrical copper manifold trunk spanning x=0..47 (y=9..21, 13px thick)
    barrel_profile = [
        (9, "o"),   # warm dark copper top contour
        (10, "C"),  # upper sky rim
        (11, "E"),  # pre-specular warm copper
        (12, "G"),  # primary bright specular band
        (13, "W"),  # secondary bright sheen
        (14, "C"),  # sunlit upper-front copper
        (15, "K"),  # rich mid copper
        (16, "A"),  # core copper (rivet seam row)
        (17, "B"),  # shaded oxidized bronze
        (18, "f"),  # dark bronze
        (19, "v"),  # cylindrical bounce light on underside
        (20, "w"),  # deep underside core shadow
        (21, "D"),  # bottom dark bronze outline
    ]
    for y, ch in barrel_profile:
        for x in range(W):
            put(x, y, ch)

    # Specular glints along row 12 (keeping x=0 and x=47 as 'G' for clean tiling)
    for gx in (2, 3, 6, 15, 16, 29, 30, 42, 43):
        put(gx, 12, "L")

    # Subtle longitudinal rivet seam along row 16
    for rx in (2, 16, 30, 45):
        put(rx, 16, "E")
        put(rx + 1, 16, "f")

    # Subtle verdigris oxidation flecks on lower copper barrel
    patina_pts = [
        (14, 18, "M"), (14, 19, "T"), (15, 19, "n"),
        (19, 18, "T"), (19, 19, "t"),
        (28, 18, "M"), (28, 19, "T"), (29, 18, "n"),
        (33, 18, "M"), (33, 19, "t"), (38, 18, "Q"), (38, 19, "T"),
    ]
    for px_, py_, pch in patina_pts:
        put(px_, py_, pch)

    # 3) Twin Heavy Dark Iron Floor-Support Saddle Brackets (left x=4..8, right x=39..43)
    bracket_art = [
        ".kzzk.",  # y=15 upper clamp lip on pipe
        "kSXXSk",  # y=16 upper rivet band
        "kSssSk",  # y=17 iron strap around lower pipe
        "kSzzSk",  # y=18 strap bevel
        "kSXXSk",  # y=19 lower rivet band
        "kssssk",  # y=20 saddle cradle
        "kSSSSk",  # y=21 saddle base under pipe
        ".kSSk.",  # y=22 stanchion neck
        ".kzsk.",  # y=23 forged iron leg
        ".kzsk.",  # y=24 forged iron leg
        ".kzsk.",  # y=25 forged iron leg
        ".kSSk.",  # y=26 leg flare
        "kSzzSk",  # y=27 iron footplate top
        "kXssXk",  # y=28 bolted iron footplate
        "p4332I",  # y=29 stone mounting pad
    ]
    stamp(3, 15, bracket_art)
    stamp(39, 15, bracket_art)

    # 4) Left & Right Heavy Bolted Brass Collar Flanges (x=10..13 and x=34..37, y=8..22)
    flange_art = [
        "bJhb",  # y=8 top flange cap
        "JHhY",  # y=9 top bolt
        "hJhY",  # y=10 upper bevel
        "JHJY",  # y=11 bright specular across collar
        "hJJY",  # y=12 upper-mid brass
        "hXSy",  # y=13 central steel hex bolt
        "hYhY",  # y=14 mid brass
        "YYtb",  # y=15 verdigris touch
        "YhYy",  # y=16 lower-mid brass
        "hXSy",  # y=17 lower steel hex bolt
        "yTqb",  # y=18 verdigris oxidation pocket
        "YYyb",  # y=19 underside brass
        "bJyb",  # y=20 bottom bolt
        "yybD",  # y=21 lower rim
        "DbDD",  # y=22 bottom flange projection
    ]
    stamp(10, 8, flange_art)
    stamp(34, 8, flange_art)
    # Cast shadow 1px to the right of left/right flanges
    for sy in range(10, 21):
        put(14, sy, "B" if sy < 16 else "w")
        put(38, sy, "B" if sy < 16 else "w")

    # 5) Small Brass Air-Bleed / Pressure Cap on Right Chamber (x=30..32, y=7..10)
    bleed_art = [
        ".H.",  # y=7 brass cap tip
        "bJh",  # y=8 hex bleed plug
        "yYy",  # y=9 collar seat
        "oTo",  # y=10 verdigris ring on pipe top
    ]
    stamp(30, 7, bleed_art)

    # 6) Center Cast-Bronze T-Manifold Saddle, Bottom Drain Cap & Top Crimson Valve Wheel
    saddle_art = [
        "..bJHHhYb..",  # y=7  bonnet packing collar
        ".obJHHJhybo.",  # y=8  upper T-flange ring
        ".DybYtYYybo.",  # y=9  T-flange underside + patina
        ".oCGEEEKAbD.",  # y=10 vertical bronze riser neck
        "obJHGLLGJhbo",  # y=11 saddle collar top rim
        "oCGLLLLGECwD",  # y=12 bright manifold junction highlight
        "oCEWWWWECBwD",  # y=13 curved bronze tee body
        ".oCKKKKABwD.",  # y=14 tapered saddle cheek
        ".obJHHJhybo.",  # y=15 center belt band + bolts
        "..oCAAABwD..",  # y=16 lower tee cheek
        "..oBAtABwD..",  # y=17 patina spot on tee belly
        "..ofBTTfwD..",  # y=18 oxidized lower tee
        "..owfvvfwD..",  # y=19 underside bounce
        "..obJHHybo..",  # y=20 bottom drain flange
        "..DybYYboD..",  # y=21 drain flange bevel
        "...bJHHyb...",  # y=22 drain cap nut
        "...DyTqbD...",  # y=23 verdigris on drain plug
        "....DqqD....",  # y=24 tiny oxidized copper drip tip
    ]
    stamp(18, 7, saddle_art)

    # Steel valve spindle (y=6..7) + 14x6 3/4 Spoked Crimson Iron Handwheel (x=17..30, y=1..6)
    wheel_art = [
        "....mRFFFRrm....",  # y=1 back rim of 3/4 wheel
        "..mRF..Ru..FRm..",  # y=2 upper rim + 2 transparent spoke holes
        ".mRFuRSHhsruFRm.",  # y=3 horizontal spokes + brass hub nut
        ".muR..sZSs..Rum.",  # y=4 lower-mid rim + 2 transparent spoke holes
        "..muRFFPFFRrum..",  # y=5 sunlit front rim
        "...mdduuuuddm...",  # y=6 3D underside rim + spindle top
        ".......XS.......",  # y=7 polished steel valve spindle
    ]
    stamp(16, 0 if False else 1, wheel_art)
    # Re-ensure open spoke holes inside the wheel at y=2 and y=4 are truly transparent!
    for hx in (21, 22, 25, 26):
        grid[2][hx] = "."
    for hx in (20, 21, 26, 27):
        grid[4][hx] = "."

    rows = ["".join(r) for r in grid]
    return render_grid(rows, cmap, W, H)


def gen_bones(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """4. fs-p2-bd-aqueduct-sewer-bones.png (16x16)"""
    cmap = {
        "I": R["ink"][0],        # #1a1226 eye sockets / deep crevices
        "p": R["pavement"][0],   # #2a2640 grounded bone shadow
        "0": R["stone"][0],      # #2b203f nasal cavity / dark outline
        "1": R["stone"][1],      # #4a3a52 dark weathered bone outline
        "2": R["cream"][1],      # #857466 shaded aged bone
        "3": R["cream"][2],      # #ab9a78 mid weathered ivory
        "4": R["cream"][3],      # #cdbd92 warm ivory
        "5": R["cream"][4],      # #e4d6a8 lit ivory bone
        "6": R["cream"][5],      # #f2e8c4 bright skull highlight
        "7": R["cream"][6],      # #faf3dc crisp specular bone tip
        "k": R["kinari"][3],     # #d6c4b4 subtle pinkish-ivory variation
    }
    rows = [
        "........" "........",  # 00
        "........" "........",  # 01
        "...1563." "........",  # 02 skull cranium top
        "..157752" "........",  # 03 rounded sunlit ivory cranium
        ".1576653" "1..143..",  # 04 cranium + upper rib shard
        ".0565642" "0.15311.",  # 05 brow ridge + curved rib
        ".04I5I31" ".1521672",  # 06 TWO EYE SOCKETS (x=3,5) + femur top-right knob
        ".I34032I" "..254651",  # 07 nasal cavity (x=4) + cheeks + femur shaft
        "..05250." ".147630.",  # 08 upper jaw teeth (x=3,5) + crossed X center
        "..IpIpI." ".05751..",  # 09 jaw shadow + crossed femur/tibia
        "........" "155I461.",  # 10 diverging lower shafts
        "..1442.1" "640.0562",  # 11 left rib fragment + femur + right knob
        ".1530316" "52...141",  # 12 curved rib + lower-left femur condyle
        "..IppI56" "3I...IpI",  # 13 bilobed femur end + contact shadows
        ".....I32" "I.......",  # 14 bottom condyle shadow
        "........" "........",  # 15
    ]
    return render_grid(rows, cmap, 16, 16)


def build_stone_cmap(R: dict[str, list[tuple[int, int, int, int]]]) -> dict[str, tuple[int, int, int, int]]:
    return {
        # Dark crevices & grounded shadows
        "I": R["ink"][0],        # #1a1226 deep crack / crevice
        "a": R["asphalt"][0],    # #1c1a2c ground contact shadow
        "p": R["pavement"][0],   # #2a2640 dark stone shadow
        "0": R["stone"][0],      # #2b203f warm-dark stone outline
        # Cool-grey ashlar / concrete-pavement ramp
        "1": R["pavement"][1],   # #403a56 shaded vertical facet
        "2": R["pavement"][2],   # #5a546c dark-mid vertical stone
        "3": R["pavement"][3],   # #767084 mid vertical stone
        "4": R["concrete"][3],   # #908a94 lit vertical / tilted facet
        "5": R["concrete"][4],   # #b0aaa6 3/4 top stone plane
        "6": R["concrete"][5],   # #cdc8ba sunlit top stone bevel
        "7": R["concrete"][6],   # #e6e2d0 razor sunlit corner highlight
        # Warm carved limestone / column stone ramp
        "u": R["stone"][1],      # #4a3a52 dark warm limestone shadow
        "v": R["stone"][2],      # #6d6363 shaded limestone face
        "w": R["stone"][3],      # #928484 mid limestone face
        "x": R["stone"][4],      # #aa9a94 warm top-mid limestone
        "y": R["stone"][5],      # #c4b8ac sunlit limestone top
        "z": R["stone"][6],      # #dcd4c4 bright carved limestone bevel
        # Damp dungeon moss & flagstone accents
        "f": R["flagstone"][2],  # #605f52 weathered mortar
        "m": R["moss"][1],       # #3a4526 dark crevice moss
        "M": R["moss"][2],       # #566432 damp dungeon moss fleck
        "g": R["moss"][3],       # #768644 tiny lit moss speck
    }


def gen_rubble_small(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """5. fs-p2-bd-aqueduct-sewer-rubble.png (16x16)"""
    cmap = build_stone_cmap(R)
    rows = [
        "........" "........",  # 00
        "........" "........",  # 01
        "........" "........",  # 02
        ".....167" "641.....",  # 03 back angular ashlar chunk top bevel
        "....1655" "5421....",  # 04 3/4 top plane of back block
        "..p61543" "3211.161",  # 05 left pebble + back block front + right shard
        "..13I332" "m21I.13p",  # 06 front face + moss crevice + shard shadow
        "..0zyx1I" "1I167641",  # 07 front-left cornerstone + front-right wedge
        ".0zyxxwu" "Mp655431",  # 08 sunlit bevels + damp moss crevice
        ".0ywvwwu" "I1543321",  # 09 chiseled vertical faces
        ".0wvuwvu" "1I33221p",  # 10 diagonal fracture crack on left stone
        ".puuvvup" "64I221pa",  # 11 lower facets + center chip
        "..pIIpI1" "32pIIpa.",  # 12 grounded crevices + chip face
        ".....p63" "pIa.....",  # 13 foreground tiny stone pebble
        ".....pIp" "........",  # 14 pebble contact shadow
        "........" "........",  # 15
    ]
    return render_grid(rows, cmap, 16, 16)


def gen_rubble_heap(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """6. fs-p2-bd-dungeon-theme-rubble-heap.png (32x32)"""
    cmap = build_stone_cmap(R)
    rows = [
        "........" "........" "........" "........",  # 00
        "........" "........" "........" "........",  # 01
        "........" "........" "........" "........",  # 02
        "........" "...0zzyy" "xxu....." "........",  # 03 apex tilted carved cornice block
        "........" "..0zyyxx" "xyxu...." "........",  # 04 sunlit 3/4 top plane of apex block
        "........" ".0zyxxyx" "uwxwu..." "........",  # 05 hairline fracture across top plane
        "........" ".0yxwwwu" "vwwvu1.." "........",  # 06 cornice front bevel & crack
        "........" ".0wvuuuu" "vvvu1651" "........",  # 07 carved moulding groove + side stone
        "....1765" "4Iuvvvvu" "uuuI6543" "1.......",  # 08 left ashlar block + upper-right stone
        "...17655" "541IIIpu" "pII15432" "21......",  # 09 sunlit top of left ashlar block
        "..175554" "4431.0zz" "yy61I321" "1p......",  # 10 fluted column drum starts (x=13..18)
        "..154433" "33210zyx" "wzz651II" "p.......",  # 11 carved column flutes (bright/dark ridges)
        "..133322" "f21I0wvu" "xwyzz640" "........",  # 12 diagonal flute channels along barrel
        "..p22211" "211Iuvwx" "vwwyzzyx" "u0......",  # 13 column elliptical face top rim (x=21..25)
        "..I12211" "11pI0xwv" "uvwyzxxw" "vu0.....",  # 14 fluted barrel + elliptical cross-section
        "...pII11" "pII16Iwu" "vvwyxIIw" "wvu0....",  # 15 square dowel socket (x=21..22) in drum face!
        "...0zzyx" "x11654Iw" "uvwyxIIx" "wvvu0...",  # 16 foreground-left slab + dowel socket
        "..0zzyyx" "yxI5431I" "uuwyxxxw" "wvvup...",  # 17 sunlit slab top + lower drum rim
        ".0zyyxxx" "uwxI321m" "MI0wxxxw" "vuup....",  # 18 fracture crack in slab + moss crevice
        ".0yxxwxx" "IyxuI1mM" "g1Iuvwwv" "uuI17641",  # 19 slab top + moss + right tumbled block
        ".0xwvwxx" "uxwu1765" "541pIIuu" "II176553",  # 20 chiseled front edge + center keystone
        ".0wvvIww" "vvvu1655" "4431m0zz" "yxI55442",  # 21 cracked slab face + keystone + right wedge
        ".0vvuIvv" "uuup1443" "3321I0yx" "xwu14321",  # 22 deep vertical crack + stepped blocks
        ".puuuuuu" "ppI165I3" "2211p0wv" "vvuI221p",  # 23 lower slab shadow + gravel chip
        "..ppIIIp" "p176542I" "111ppIuv" "vuupIIpa",  # 24 foreground broken brick + shadows
        "..p641.1" "6154331p" "pIIp64Ip" "uup164pa",  # 25 fine talus gravel & mortar chips
        "..132p.1" "3pI221pa" "a..132pa" "aa.131aa",  # 26 gravel skirt facets & ground shadow
        "..pIIa.p" "IapIIpaa" "...pIIpa" "a..pIpaa",  # 27 grounded shadow skirt
        "...aaa.." "..aaaaa." "....aaaa" "....aaa.",  # 28 tapered contact shadow
        "........" "........" "........" "........",  # 29
        "........" "........" "........" "........",  # 30
        "........" "........" "........" "........",  # 31
    ]
    return render_grid(rows, cmap, 32, 32)


def verify_image(path: Path, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> dict[str, int]:
    img = Image.open(path)
    assert img.mode == "RGBA", f"{path.name}: mode {img.mode} != RGBA"
    assert img.size == expected_size, f"{path.name}: size {img.size} != {expected_size}"
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            av += 1
        if a > 0:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed_rgb:
                pv += 1
    return {
        "width": img.size[0],
        "height": img.size[1],
        "opaque_px": opaque,
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black": pb,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p2-bd-aqueduct-sewer-valve-wheel.png", (16, 32), gen_valve_wheel(ramps)),
        ("fs-p2-bd-aqueduct-sewer-pipe-copper.png", (16, 16), gen_pipe_copper(ramps)),
        ("fs-p2-bd-aqueduct-sewer-manifold-3.png", (48, 32), gen_manifold_3(ramps)),
        ("fs-p2-bd-aqueduct-sewer-bones.png", (16, 16), gen_bones(ramps)),
        ("fs-p2-bd-aqueduct-sewer-rubble.png", (16, 16), gen_rubble_small(ramps)),
        ("fs-p2-bd-dungeon-theme-rubble-heap.png", (32, 32), gen_rubble_heap(ramps)),
    ]

    all_ok = True
    for filename, expected_size, img in specs:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_image(out_path, expected_size, allowed_rgb)
        print(f"{filename}: {stats}")
        if stats["palette_violations"] or stats["alpha_violations"] or stats["pure_black"]:
            all_ok = False

    if not all_ok:
        raise SystemExit("Verification failed!")
    print("ALL 6 SPRITES PASSED STRICT VERIFICATION (pv=0, av=0, pb=0).")


if __name__ == "__main__":
    main()
