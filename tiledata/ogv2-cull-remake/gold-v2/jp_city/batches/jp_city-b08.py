#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b08 (10 items)
Palette: harness/object-gen-v2/palettes/fable-city.json (locked, pv=0, av=0, pure_black=0)

Every sprite is individually hand-authored via explicit pixel grids (zero box34 /
framed_rect templates), enforcing Form-Class Physical-Depth 3/4 orthographic perspective,
top-left specular highlights -> textured midtones -> bottom-right bevel & cast shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "jp_city-b08.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b08_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for hx in hexes:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def render_grid(
    rows: list[str],
    legend: dict[str, tuple[str, int]],
    ramps: dict[str, list[tuple[int, int, int, int]]],
    expected_size: tuple[int, int],
    sprite_id: str,
) -> Image.Image:
    w, h = expected_size
    if len(rows) != h:
        raise ValueError(f"{sprite_id}: expected {h} rows, got {len(rows)}")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(
                f"{sprite_id} row {y}: expected width {w}, got {len(row)} ({row!r})"
            )
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                if ch not in legend:
                    raise KeyError(f"{sprite_id} ({x},{y}): unknown symbol {ch!r}")
                rname, idx = legend[ch]
                px[x, y] = ramps[rname][idx]
    return img


# =============================================================================
# 1. jp-in-hp-bed-rusty (16x48, w=1, h=3)
# Abandoned ward rusted 1-person hospital bed:
# - Arched tubular steel headboard (north) corroded with flaking orange-brown rust
# - Sunken grimy pillow with yellowed center depression
# - Deep 3/4 greyish-white mattress plane with yellow stains & diagonal jagged rip
#   exposing aged yellow foam and a glinting coiled spring
# - Folded faded hospital sage-green blanket draped across the foot
# - Rusted tubular footboard rail, steel legs/casters, and grounded shadow
# =============================================================================
HP_BED_RUSTY_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheel core
    "I": ("darkwood", 0),   # #140c14 deep torn mattress cavity shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Rusted steel pipe frame
    "L": ("steel", 6),      # #cdd2d0 bright steel pipe catchlight & exposed spring glint
    "M": ("steel", 5),      # #a8aeb0 lit steel pipe
    "m": ("steel", 3),      # #646874 dull grey steel frame
    "s": ("steel", 1),      # #30303f dark steel underside / wheel yoke
    "R": ("rooftile", 4),   # #c67832 bright flaking orange rust
    "r": ("rooftile", 3),   # #a04a38 mid red-brown rust corrosion
    "b": ("brick", 2),      # #6b2c2b deep dark rust crust
    # Grey-white dirty sheet & sunken pillow
    "W": ("white", 5),      # #f2eeea cleanish highlight on pillow/sheet edge
    "w": ("white", 4),      # #e4e0e2 lit grey-white mattress fabric
    "v": ("white", 3),      # #d0ccd4 mid aged hospital sheet
    "u": ("white", 2),      # #b4b0be shaded sheet crease / side bolster
    "a": ("white", 1),      # #9490a4 dark dirty mattress side / shadow
    # Yellowish stains & exposed torn foam
    "Y": ("cream", 4),      # #e4d6a8 pale yellow stain edge
    "c": ("cream", 3),      # #cdbd92 yellowed mattress stain / sunken pillow center
    "q": ("cream", 2),      # #ab9a78 deeper grimy stain
    "f": ("straw", 4),      # #cabe7c exposed dry yellow foam inside tear
    "z": ("darkwood", 3),   # #462a28 dark ragged tear inner rim
    # Folded faded sage-green hospital blanket at foot
    "G": ("midori", 6),     # #a8c49a faded blanket top-left fold highlight
    "g": ("midori", 5),     # #7ea67e lit faded sage blanket
    "t": ("midori", 4),     # #588868 mid worn blanket tone
    "e": ("midori", 3),     # #3d6a5a blanket fold crease / right shade
    "d": ("midori", 2),     # #2a4e48 blanket front hang shadow
}

HP_BED_RUSTY_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "...KKKKKKKKKK...",  # 05 arched north steel pipe headboard
    "..KLMmRrrMmrbK..",  # 06 pipe highlight + rust corrosion patches
    ".KMKssKssKssKrK.",  # 07 open vertical spindle bars
    ".KMK.mK.rK.mKbK.",  # 08 see-through gaps between rusted headboard bars
    ".KrK.rK.bK.mKbK.",  # 09
    ".KbKKKKKKKKKKbK.",  # 10 headboard lower crossbar
    ".KMKaaaaaaaaKmK.",  # 11 headboard shadow cast onto head of mattress
    ".KmKWwwwwwwuKrK.",  # 12 sunken stained pillow top edge
    ".KWwWwwccwvuvaK.",  # 13 sunken yellowed hollow in pillow center
    ".KwvwvccccvuvaK.",  # 14 pillow resting on 3/4 mattress top
    ".KwvuuqvqvuuaaK.",  # 15 pillow bottom crease
    ".KwvaaaaaaaauaK.",  # 16 contact shadow under sunken pillow
    ".KWwwwYYYvvvuaK.",  # 17 3/4 mattress top plane
    ".KWwwYYYYcvvuaK.",  # 18 yellow stain halo spreading toward center
    ".KwvvYYccqzvuaK.",  # 19 top tip of diagonal jagged rip
    ".KwvYYcqzIfzuaK.",  # 20 jagged diagonal tear opening in sheet!
    ".KwvYcczIffzvaK.",  # 21 dry yellow foam exposed inside rip
    ".KwvczIILmzfvaK.",  # 22 glinting steel spring coil inside dark gash
    ".KvvczffIzqcvuK.",  # 23 lower jagged flap of torn fabric
    ".KvvYczzqqccauK.",  # 24 tear bottom tail + stain
    ".KwvvYYccccvauK.",  # 25 lower stain halo
    ".KwvvvvYYvvvauK.",  # 26
    ".KwwvvvvvvvvauK.",  # 27
    ".KuuuuuuuuuuauK.",  # 28 shadow crease before folded blanket
    ".KGGGGggggttteK.",  # 29 folded faded sage blanket top fold highlight
    ".KGgggggttttteK.",  # 30
    ".KeeeetttteeedK.",  # 31 blanket double-fold seam crease
    ".KGGgggggtttteK.",  # 32 second blanket layer at foot of bed
    ".KggggttttteedK.",  # 33
    ".KMRrmmmmRrrrbK.",  # 34 south rusted iron footboard upper arch rail (clean!)
    ".KMKggKttKeeKbK.",  # 35 blanket overhang visible through footboard bars
    ".KrKddKddKddKbK.",  # 36 blanket/mattress front behind rusted bars
    ".KbKuuKuuKaaKbK.",  # 37 mattress front apron peeking through bars
    ".KmKKKKKKKKKKsK.",  # 38 steel bed frame front crossbar
    ".KMRrmmmmmrrbsK.",  # 39 rusted steel bed rail front face
    ".KKKKKKKKKKKKKK.",  # 40 frame underside outline
    ".KMKSSSSSSSSKsK.",  # 41 tubular front legs + under-bed floor shadow
    ".KrKSSSSSSSSKbK.",  # 42
    ".KsK........KsK.",  # 43 caster yokes
    ".KKK........KKK.",  # 44 small dark hospital caster wheels
    "..KSS......SSK..",  # 45 wheel contact + grounded shadow
    "...SSSSSSSSSS...",  # 46 cast shadow
    "................",  # 47
]


# =============================================================================
# 2. jp-in-hp-boiler (32x48, w=2, h=3)
# Basement heavy cylindrical steel boiler (cold/dead):
# - Twin overhead iron steam pipes + vivid red circular valve handwheel
# - True 3/4 elliptical domed boiler head (9px tall curved cap) with rivet seam
# - Cylindrical grey steel drum with vertical & horizontal rivet lines & rust streaks
# - Industrial brass-rimmed pressure gauge mounted on pipe stem (diagonal red/dark
#   zero-pressure needle, crisp dial markings) + vertical water sight-glass tube
# - Heavy cast-iron firebox door at lower front (dark cold grate slots, zero fire)
# - Weathered 3/4 concrete pedestal plinth with 1px bright lip & floor shadow
# =============================================================================
HP_BOILER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & cold grate slots
    "D": ("kuro", 1),       # #201e30 deep cast-iron door shadow / cold firebox
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Riveted steel cylinder & pipes
    "L": ("steel", 6),      # #cdd2d0 bright specular rivet/dome/pipe highlight
    "M": ("steel", 5),      # #a8aeb0 lit steel cylinder & flange gleam
    "n": ("steel", 4),      # #848a92 upper-mid grey iron plate
    "m": ("steel", 3),      # #646874 mid iron drum body
    "s": ("steel", 2),      # #484a58 shaded right cylinder curve & gauge ticks
    "d": ("steel", 1),      # #30303f deep core shadow on right drum
    # Rust corrosion streaks
    "R": ("rooftile", 4),   # #c67832 bright orange-rust streak
    "r": ("rooftile", 3),   # #a04a38 mid red-brown rust patch
    "h": ("cha", 3),        # #77423a dark brown rust bleed from rivets
    "b": ("brick", 2),      # #6b2c2b crusty dark rust shadow
    # Red valve wheel & gauge pointer
    "V": ("red", 5),        # #ee9a6a bright red valve rim catchlight
    "v": ("red", 4),        # #d86a44 lit red valve wheel
    "e": ("red", 3),        # #b84434 mid red wheel & zero-needle pointer
    "a": ("red", 1),        # #641a30 dark red wheel underside
    # Pressure gauge dial & sight-glass
    "W": ("white", 6),      # #fcfaf4 crisp white pressure gauge dial face
    "w": ("coolwhite", 4),  # #dde2e8 shaded dial face
    "g": ("coolwhite", 2),  # #a4acbe grimy gauge dial shadow
    "T": ("glass", 4),      # #5490a8 cold water sight-glass glint
    "t": ("glass", 2),      # #224868 dark sight-glass tube
    "y": ("yellow", 3),     # #d4ac38 tarnished brass gauge bezel
    "o": ("yellow", 1),     # #7a5420 shaded brass gauge bezel
    # Concrete pedestal plinth
    "C": ("concrete", 6),   # #e6e2d0 concrete pedestal 1px front lip highlight
    "c": ("concrete", 5),   # #cdc8ba lit 3/4 concrete top surface
    "p": ("concrete", 4),   # #b0aaa6 mid concrete top / lit front
    "q": ("concrete", 3),   # #908a94 concrete vertical front face
    "u": ("concrete", 2),   # #706a80 shaded right concrete / crack
    "x": ("concrete", 1),   # #544c68 dark concrete base recess
}

HP_BOILER_ROWS = [
    "................................",  # 00
    "......KKKKKKKK..................",  # 01 upper steam pipe elbow bending left
    ".....KLMnnnnmmK.....KKKKK.......",  # 02 pipe top + red valve wheel top
    ".....KmmssddnmK....KVVvvvK......",  # 03 valve wheel upper rim
    ".....KKK..KLMmK...KVvKMKveK.....",  # 04 open valve spokes + silver hub nut
    "..........KLMmK...KvvMLMeeK.....",  # 05 vertical main steam pipe + valve hub
    "..........KMnRK...KveKMKeaK.....",  # 06 rust spot on pipe + lower spokes
    "..........KMnrK....KeeaaaK......",  # 07 red valve wheel bottom rim
    ".........KKLMmKK....KKKKK.......",  # 08 bolted pipe flange collar
    "........KMLMnmmsK...KMnK........",  # 09 flange + secondary valve pipe stem
    "......KKnMLLMMnnmKKKMnmsKK......",  # 10 3/4 elliptical boiler dome top curve
    ".....KnMLLLLMMnnnnmmnmmssdK.....",  # 11 bright top-left specular dome highlight
    "....KnMLLLMMMnnnnnRrmmmssddK....",  # 12 24px wide rounded 3/4 dome cap
    "...KnMMLLMMMnnnnnRrhhmmmssddK...",  # 13 rust patch on dome
    "...KnMMMMMnnnnnnmmhmmmmsssddK...",  # 14
    "...KnnnnnnnnnmmmmmmmmmmsssddK...",  # 15 lower curve of 3/4 elliptical dome
    "...KmLmmLmmLmmRmmLmmnmmssdmdK...",  # 16 dome-to-drum rivet ring (bright rivets!)
    "...KshsshsshssbsshsscssdddsdK...",  # 17 dark rivet undersides & dome seam
    "...KnMMnnnnmmmmhmmmmmmmsssddK...",  # 18 vertical riveted cylinder body begins
    "...KnMMnnyyyommmKmmmmmmsssddK...",  # 19 chamfered brass gauge bezel + center seam
    "...KnMMnyWsWwoKmKmRrmyysssddK...",  # 20 dial scale ticks + right sight-glass mount
    "...KnMMnyWWwwoKLmmrhmoTtssddK...",  # 21 dial face + cold water sight-glass (T/t)
    "...KnMMnyWewgoKhmmhmmoTtssddK...",  # 22 thin red/dark needle resting at zero (e)!
    "...KnMMnyewggoKmmmmmmottssddK...",  # 23 needle tip down-left at 0 pressure
    "...KnMMnnoyyooKLmmmmmyysssddK...",  # 24 brass gauge bottom + lower sight-glass nut
    "...KnMMnnnKmnKmhmmmmmmrsssddK...",  # 25 short pipe stem mounting gauge to boiler
    "...KmLmLmmLmmRmLmmLmmnrssdmdK...",  # 26 mid-drum horizontal rivet band
    "...KshshsshssbshsshssbrdddsdK...",  # 27 rivet shadow band + rust drips
    "...KnMMnnrhhhhhhhhhhmmrsssddK...",  # 28 rust stain above firebox frame
    "...KnMMnKKKKKKKKKKKKmmhsssddK...",  # 29 heavy cast-iron firebox hatch frame
    "...KnMMKKMnnnnnnnnmsKmmsssddK...",  # 30 top bevel of cast-iron firebox door
    "...KnMMKMDKKKKKKKKDsKmmsssddKK..",  # 31 upper hinge + dark recessed door panel
    "...KnMMKnDKsDKsDKsDsKmmsrsddKMK.",  # 32 cold dark air-grate slots (no fire!)
    "...KnMMKnDKsDKsDKsDMKKmsrsddKmRK",  # 33 latch bar on right + side drain stub
    "...KnMMKMDKKKKKKKKDsKmmshsddKsbK",  # 34 lower hinge
    "...KnMMnKssssssssssdKmmsssddKKK.",  # 35 firebox door bottom bevel
    "...KnMMnnKKKKKKKKKKKmmmsssddK...",  # 36
    "...KnnMnnnnmmmmhmmmmmmmsssddK...",  # 37 lower drum curving into base
    "..KKcKnnnnmmmmmmhmmmmmmsssdKuKK.",  # 38 3/4 concrete pedestal back corners
    ".KccpcKKnnnnmmmmmmmmmmsssKKppupK",  # 39 curved boiler base meeting concrete top
    ".KccpppcKKKKKKKKKKKKKKKKKppppupK",  # 40 visible 3/4 concrete plinth top plane!
    ".KCCCCccccpppppppppppppppppqqquK",  # 41 1px bright concrete front lip!
    ".KqqqqqqqquqqqqqqqquqqqqquuuuuxK",  # 42 weathered concrete front with cracks
    ".KqqqqqqquxqqqrhqqqquqqqqquuuuxK",  # 43 rust stain & crack on concrete front
    ".KqqquuuuxqqqqhbqqqqxuuuuuuuuuxK",  # 44
    ".KxxxxxxxxxxxxxxxxxxxxxxxxxxxxxK",  # 45 dark concrete base outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 46 grounded floor cast shadow
    "................................",  # 47
]


# =============================================================================
# 3. jp-in-hp-elevator-dead (32x48, w=2, h=3)
# Stopped hospital elevator with rusted stainless doors pried half-open:
# - 5px 3/4 concrete/metal header lintel + 1px bright front lip + overhang shadow
# - Powered-off dark floor indicator display window in upper transom
# - Two brushed-stainless steel doors rusted at seams & base, parted 6px wide
# - Pitch-dark elevator shaft abyss with TWO smooth, continuous slack hanging
#   steel cables (no checkerboard noise — clean vertical/gentle sway + curled end!)
# - Dead call-button plate on right jamb, grooved metal threshold sill & shadow
# =============================================================================
HP_ELEVATOR_DEAD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f abyssal shaft void & crisp dark outline
    "D": ("kuro", 1),       # #201e30 deep shaft inner recess / unlit display glass
    "g": ("glass", 0),      # #0e1630 deep dark glass / elevator shaft depth
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Concrete / stone outer elevator surround (3/4 lintel & jamb pillars)
    "C": ("concrete", 6),   # #e6e2d0 1px front lintel lip catchlight
    "c": ("concrete", 5),   # #cdc8ba lit 3/4 concrete header top
    "p": ("concrete", 4),   # #b0aaa6 mid concrete top & left jamb highlight
    "q": ("concrete", 3),   # #908a94 concrete pillar face
    "u": ("concrete", 2),   # #706a80 shaded concrete / grime
    "x": ("concrete", 1),   # #544c68 dark concrete recess / sill front
    # Brushed stainless steel doors, transom & slack hoist cables
    "W": ("coolwhite", 4),  # #dde2e8 bright diagonal stainless specular sheen
    "L": ("steel", 6),      # #cdd2d0 sharp steel door edge / cable glint
    "M": ("steel", 5),      # #a8aeb0 lit brushed stainless door panel
    "n": ("steel", 4),      # #848a92 mid stainless steel & main cable highlight
    "m": ("steel", 3),      # #646874 shaded stainless & slack cable body
    "s": ("steel", 2),      # #484a58 dark steel inner jamb & secondary cable
    "d": ("steel", 1),      # #30303f deep steel door bumper & shaft rail
    # Rust stains on stainless doors & cables
    "R": ("rooftile", 4),   # #c67832 bright orange-rust crust
    "r": ("rooftile", 3),   # #a04a38 mid red-brown rust stain
    "h": ("cha", 3),        # #77423a dark brown rust streak
    "b": ("brick", 2),      # #6b2c2b deep dark rust buildup at door bottom
}

HP_ELEVATOR_DEAD_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 02 back edge of 3/4 elevator casing
    ".KccpppupppppppuppppppuupppquuK.",  # 03 4px parallel 3/4 concrete header top
    ".KccpppppppppppuupppppppppqquuK.",  # 04
    ".KcpppppppppppppppppuupppqqquuK.",  # 05
    ".KCCCCCccccppppppppppppppqqqquK.",  # 06 1px bright front lintel lip!
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 07 overhang shadow groove
    ".KpqKssssssssssssssssssssssKquK.",  # 08 recessed steel transom top shadow
    ".KpqKnnmmKKKKKKDDKKKKKKmmmsKquK.",  # 09 transom fascia + indicator frame
    ".KpqKnmmsKDgDsDgDDsDgDKmmssKquK.",  # 10 DEAD dark floor display (unlit ghosts)
    ".KpqKmmssKDDDDDDDDDDDDKmsrsKquK.",  # 11 completely dark/off lamps + rust spot
    ".KpqKsssssssssssssssssshrssKquK.",  # 12 transom lower bezel
    ".KpqKKKKKKKKKKKKKKKKKKKKKKKKquK.",  # 13 upper door pocket lintel
    ".KpqKddddddddKKKKKKKKddddddKquK.",  # 14 recessed 3/4 door header track reveal
    ".KpqKdLMMnnmdKKnKKsKKdMnnmsKquK.",  # 15 half-parted doors + 2 smooth shaft cables!
    ".KpqKdMWWMnmdKKmKKsKKdMWnmsKquK.",  # 16 diagonal stainless sheen + pitch-dark shaft
    ".KpqKdMMWWnmdKKnKKsKKdMMWmsKquK.",  # 17 cable 1 (left, x=15) & cable 2 (right, x=18)
    ".KpqKdMnMWWmdKKmKKdKKdMnMWsKquK.",  # 18
    ".KpqKdMnnMWrdKgLKKsKKdMnnMsKquK.",  # 19 cable 1 metallic glint (L)
    ".KpqKdMnnnMhdKgrKKsKKdMnnmsKquK.",  # 20 rust patch on cable 1
    ".KpqKdMnnnnmdKgmKsdKKdMnnmsKquK.",  # 21 cable 2 gently bowing inward (x=17)
    ".KpqKdrnnnnmdKKnKsKKKdhnnmsKquK.",  # 22
    ".KpqKdhMnnnmdKKnmsKKKdrMnmsKKKK.",  # 23 call-button plate top on right pillar
    ".KpqKdMMnnnmdKKhmsKKKdMMnmsKsDK.",  # 24 dead dark UP button on right jamb
    ".KpqKdMWnnnmdKKKmsKKKdMWnmsKssK.",  # 25 cable 1 curving smoothly to x=16
    ".KpqKdMMWnnrdKKKnsKKKbMMWmsKsDK.",  # 26 dead dark DOWN button + pry dent
    ".KpqKdMnMWnhKggKLKsKKRrnMWsKKKK.",  # 27 pried gap dent in doors + cable glint
    ".KpqKdMnnMWbKggKmKsKKhrnMMsKquK.",  # 28
    ".KpqKdMnnnMdKKgKrKsdKdMnnmsKquK.",  # 29 cable 2 swaying right to x=18
    ".KpqKdMnnnnmdKKKmKKsKdMnnmsKquK.",  # 30
    ".KpqKdmnnnrmdKKnKKKsKdmnnmsKquK.",  # 31 cable 1 curving back to x=15
    ".KpqKdmnnnhmdKKmKKsdKdmnrmsKquK.",  # 32
    ".KpqKdmnRrhmdKKrKKsKKdmnrhsKquK.",  # 33 rust creeping up lower doors
    ".KpqKdmrRhhmdKKmKsKKKdmrRhsKquK.",  # 34 frayed cable 2 curling at end
    ".KpqKdmhrbhmdKKnKsdKKdmhRbsKquK.",  # 35
    ".KpqKdhbrbbmdKKKmKKKKdmsrbsKquK.",  # 36 cable 1 dangling loose near bottom
    ".KpqKdbbhbbmdKKKrmKKKdmsrbsKquK.",  # 37 frayed curled tip of cable 1!
    ".KpqKdbbbbbmdKKKKKKKKdhbrbsKquK.",  # 38 heavy rust corrosion along door base
    ".KpqKKKKKKKKKKKKKKKKKKKKKKKKquK.",  # 39 bottom door slot shadow
    ".KpqqLMnMMnrMnnrhrnnMMnnmmssquK.",  # 40 protruding 3/4 metal threshold sill
    ".KqqqddddddddbbbhbbbdddddddduuK.",  # 41 dark sliding door track groove in sill
    ".KCCCLLMMnnnnrrhhrrnnnnmmsssuuK.",  # 42 1px bright front sill lip with rust
    ".KqqquuuuuuuxxhbbhxxuuuuuuuuuxK.",  # 43 vertical sill step face
    ".KxxxxxxxxxxxxxxxxxxxxxxxxxxxxK.",  # 44 base step underside
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 45 crisp bottom outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 46 grounded floor cast shadow
    "................................",  # 47
]


# =============================================================================
# 4. jp-in-hs-bedside-cabinet (16x32, w=1, h=2)
# Clean active hospital bedside cabinet (shōtōdai 床頭台):
# - Small black hospital card-TV on top-left (3/4 top rim + glossy blue screen)
# - Small ceramic vase with crisp-outlined pink/yellow flowers & green leaves
# - Unbroken 5px 3/4 cream laminate tabletop + 1px bright front overhang lip
# - Cream cabinet front with TWO stacked drawers (silver pulls) + lower door
# =============================================================================
HS_BEDSIDE_CABINET_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline
    "D": ("kuro", 1),       # #201e30 black TV front bezel & stand shadow
    "k": ("kuro", 2),       # #2f2e42 black TV 3/4 top casing
    "h": ("kuro", 4),       # #575a6c black TV top-left bevel catchlight
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # TV screen & ceramic vase glass
    "g": ("glass", 1),      # #162a4a dark glossy TV screen
    "t": ("glass", 3),      # #346a86 mid screen blue sheen / shaded vase
    "T": ("glass", 5),      # #86b8c8 bright diagonal TV reflection / vase water
    "V": ("coolwhite", 5),  # #eef2f2 ceramic vase highlight & silver handle glint
    "m": ("steel", 4),      # #848a92 recessed silver drawer pull
    "r": ("red", 4),        # #d86a44 tiny TV standby LED
    # Bouquet flowers & leaves (with crisp dark ramp outlines!)
    "o": ("foliage", 0),    # #0e2024 crisp dark botanical outline for bouquet
    "P": ("pink", 5),       # #f4c8cc bright pink petal
    "p": ("pink", 3),       # #c47088 mid pink blossom
    "Y": ("yellow", 5),     # #f8eca0 bright yellow flower center/petal
    "F": ("green", 4),      # #68bc74 fresh green leaf highlight
    "f": ("foliage", 3),    # #2f6a36 deep green leaf stem
    # Warm hospital cream cabinet body
    "C": ("cream", 6),      # #faf3dc 1px bright cream front lip highlight
    "c": ("cream", 5),      # #f2e8c4 lit 3/4 cream tabletop & upper drawer face
    "e": ("cream", 4),      # #e4d6a8 mid cream cabinet front
    "a": ("cream", 3),      # #cdbd92 shaded right cabinet & recessed panel
    "q": ("cream", 2),      # #ab9a78 drawer/door inner bevel groove
    "x": ("cream", 1),      # #857466 crisp drawer divider seam & lip shadow
    "z": ("cream", 0),      # #5e4f5c dark plinth recess
}

HS_BEDSIDE_CABINET_ROWS = [
    "................",  # 00
    "..........oooo..",  # 01 crisp dark bouquet top outline (centered x=10..13)
    "...KKKKKKoPPYpo.",  # 02 TV back edge + pink & yellow blossoms
    "..KhkkkkkKoPYPo.",  # 03 3/4 black TV top depth + bouquet blossoms
    "..KhDDDDDKoFfFo.",  # 04 TV bezel top + symmetric green leaves
    "..KDgTTgDKKVTTK.",  # 05 glossy TV screen glint + straight ceramic vase rim
    "..KDgtggDKKVTtK.",  # 06 TV screen + light-blue/white vase body (x=10..14)
    "..KDggggDKKVttK.",  # 07 straight vertical vase sitting on tabletop
    "..KDDDDDrKKtttK.",  # 08 TV bottom bezel with tiny red LED + vase base
    ".KKKKKKKKKVttKK.",  # 09 unbroken back outline of 3/4 cream cabinet top!
    ".KcccDDcccxxxxK.",  # 10 3/4 cream tabletop with TV stand & vase contact shadow
    ".KccccccccceeaK.",  # 11 clean 3/4 cream laminate tabletop surface
    ".KCCCCccccceeaK.",  # 12 1px bright cream front overhang lip!
    ".KxxxxxxxxxxxaK.",  # 13 overhang shadow under tabletop lip
    ".KcccceeeeeeeaK.",  # 14 Drawer 1 top highlight
    ".KceeeVmmeeeqaK.",  # 15 Drawer 1 face + silver pill handle
    ".KxxxxxxxxxxxaK.",  # 16 Drawer 1 / Drawer 2 horizontal seam
    ".KcccceeeeeeeaK.",  # 17 Drawer 2 top highlight
    ".KceeeVmmeeeqaK.",  # 18 Drawer 2 face + silver pill handle
    ".KxxxxxxxxxxxaK.",  # 19 Drawer 2 / lower cabinet seam
    ".KceqqqqqqqqqaK.",  # 20 Lower storage door top frame
    ".KceqceeeeeaqaK.",  # 21 recessed door panel top
    ".KceqVeeeeeaqaK.",  # 22 vertical silver door handle on left (V/m)
    ".KceqmeeeeeaqaK.",  # 23
    ".KceqceeeaaaqaK.",  # 24
    ".KceqqaaaaaqqqK.",  # 25 door panel bottom frame
    ".KceeeeeaaaaaqK.",  # 26 cabinet lower rail
    ".KzzzzzzzzzzzzK.",  # 27 recessed hospital cabinet kickplate
    ".KKKKKKKKKKKKKK.",  # 28 crisp dark bottom outline
    "..SSSSSSSSSSSSS.",  # 29 grounded floor cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 5. jp-in-hs-chart-cart (16x32, w=1, h=2)
# Wheeled electronic medical chart cart (EMR / WOW laptop cart):
# - Open laptop on top: sky-blue clinical chart screen + angled dark keyboard
# - 5px 3/4 white molded worktop with curved handles, blue mouse & 1px bright lip
# - Compact white under-desk drawer pod with hospital blue accent stripe
# - Single central telescopic column (snug coiled cord) & 5-wheel star base
# =============================================================================
HS_CHART_CART_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheels
    "D": ("kuro", 2),       # #2f2e42 dark keyboard matrix & coiled cord
    "k": ("kuro", 4),       # #575a6c lit keycap dots
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # White / cool-white cart plastics & aluminum column
    "W": ("white", 6),      # #fcfaf4 pure bright worktop lip & screen UI bar
    "w": ("coolwhite", 5),  # #eef2f2 lit 3/4 white worktop & laptop bezel
    "c": ("coolwhite", 4),  # #dde2e8 mid white tray / column left
    "u": ("coolwhite", 3),  # #c4cad6 shaded drawer face / star leg
    "a": ("coolwhite", 2),  # #a4acbe right bevel / column shade
    "x": ("coolwhite", 1),  # #8088a0 drawer seam & underside shadow
    # Sky-blue EMR laptop screen & medical trim
    "C": ("glass", 6),      # #c4e0e4 bright sky-blue screen glow
    "T": ("glass", 5),      # #86b8c8 sky-blue chart display background
    "B": ("blue", 4),       # #6c98cc blue chart header, trim stripe & mouse
    "b": ("blue", 3),       # #4470b0 deeper blue accent
    "g": ("teal", 4),       # #6cbca0 vital-sign waveform dot on screen
    "m": ("steel", 3),      # #646874 caster forks & laptop hinge
}

HS_CHART_CART_ROWS = [
    "................",  # 00
    "................",  # 01
    "....KKKKKKKK....",  # 02 open laptop lid top edge
    "...KwBBBBBBcK...",  # 03 laptop bezel + blue EMR header bar
    "...KwWCTTTTcK...",  # 04 glowing sky-blue screen with white chart pane
    "...KwWCggTTcK...",  # 05 green/teal vital line on sky-blue screen
    "...KwTTTTTTcK...",  # 06
    "..KKwmmmmmmcKK..",  # 07 laptop hinge + curved rear corners of cart tray
    ".KwwKDkDkDkDcaK.",  # 08 3/4 angled keyboard row 1 on white worktop
    ".KwwKkDkDkDDcaK.",  # 09 3/4 angled keyboard row 2 + tray side handles
    ".KwwwccccccBcaK.",  # 10 laptop palmrest + blue wireless mouse (B) on right!
    ".KwwwwcccccuuaK.",  # 11 front 3/4 white worktop surface
    ".KWWWWWwwwwccaK.",  # 12 1px crisp bright white front lip!
    ".KKxxxxxxxxxxKK.",  # 13 underside shadow of worktop
    "..KBBBBbbbbbbK..",  # 14 sky-blue medical trim band on drawer pod
    "..KwccccccuuaK..",  # 15 under-top storage drawer body
    "..KwcuxxxxuuaK..",  # 16 recessed drawer handle slot
    "..KcuuuuuuaaaK..",  # 17 lower drawer pod face
    "..KKKKKKKKKKKK..",  # 18 drawer pod bottom outline
    "......KcaDK.....",  # 19 central telescopic column + snug coiled cord
    "......KcaKD.....",  # 20
    "......KcaDK.....",  # 21
    "......KxxK......",  # 22 height-adjustment collar ring
    "......KcaK......",  # 23
    "...KKKKcaKKKK...",  # 24 5-prong star base: 2 upper-back legs
    "..KDKwcuaauKDK..",  # 25 upper-back caster wheels + star hub
    "..KKwcKKcaKKuaK.",  # 26 wide front-left, center, & front-right prongs
    "..KmK.KuaK..KmK.",  # 27 caster yokes
    "..KKK.KDDK..KKK.",  # 28 dark twin-wheel medical casters
    "..KSS..KK...SSK.",  # 29 center-front wheel lowest in 3/4!
    "...SSSSSSSSSSS..",  # 30 grounded floor cast shadow
    "................",  # 31
]


# =============================================================================
# 6. jp-in-hs-exam-stool (16x32, w=1, h=2)
# Backless round doctor's swivel exam stool:
# - Plump 3/4 elliptical navy-blue vinyl seat pad clearly seen from above (5px
#   top ellipse + stitched piping seam + 2px cushioned vertical bolster)
# - Slender gleaming chrome gas cylinder with clean steel foot-ring
# - Wide 5-prong star base with 5 distinct caster wheels in 3/4 perspective
# =============================================================================
HS_EXAM_STOOL_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheels
    "D": ("kuro", 2),       # #2f2e42 black gas-lift sleeve & wheel tread
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Navy vinyl round cushion
    "H": ("navy", 5),       # #8690c4 bright top-left vinyl specular highlight
    "N": ("navy", 4),       # #5a68a8 lit navy vinyl top ellipse
    "n": ("navy", 3),       # #3a468c mid navy vinyl top & left side
    "v": ("navy", 2),       # #262e6c stitched seam & right bolster shade
    "u": ("navy", 1),       # #181c4c deep navy bolster underside
    # Chrome gas cylinder, foot-ring & 5-prong star base
    "W": ("coolwhite", 5),  # #eef2f2 bright chrome specular streak
    "L": ("steel", 6),      # #cdd2d0 lit chrome prong
    "M": ("steel", 5),      # #a8aeb0 mid-light chrome
    "m": ("steel", 3),      # #646874 shaded chrome leg & foot-ring
    "s": ("steel", 2),      # #484a58 dark chrome underside
}

HS_EXAM_STOOL_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "................",  # 09
    "....KKKKKKKK....",  # 10 back curve of round navy seat
    "...KHHNNNNnnK...",  # 11 5px tall 3/4 elliptical seat top (vinyl sheen!)
    "..KHNNNNNnnnnK..",  # 12
    "..KNNNNNnnnnvK..",  # 13 wide 12px oval cushion top surface
    "..KnnnnnnvvvvK..",  # 14 front curve of top ellipse
    "..KvvvvvvvuuuK..",  # 15 welted vinyl piping seam + cushioned front bolster
    "...KnnvvvvuuK...",  # 16 thick round cushion front edge
    "....KKKKKKKK....",  # 17 seat pan underside
    "......KDDK......",  # 18 black gas-lift telescopic collar
    "......KWmK......",  # 19 slender chrome gas cylinder
    "....KKmsmsKK....",  # 20 subtle shaded back arc of circular foot-ring
    "....KmKWmKsK....",  # 21 bright chrome cylinder passing through foot-ring
    ".....KmmmmK.....",  # 22 front arc of foot-ring
    "......KWmK......",  # 23 lower chrome gas cylinder
    "...KKKMWmsKKK...",  # 24 symmetric 5-prong star base: 2 upper-back legs
    "...KDKLMWmKDK...",  # 25 2 upper-back caster wheels + center hub
    "..KKLMKWmKmsKK..",  # 26 2 wide front-side legs + center-front leg (x=2..13!)
    "..KDKsKWmKsKDK..",  # 27 symmetric front-left & front-right casters
    "..KKK.KDDK.KKK..",  # 28 center-front caster wheel lowest in 3/4!
    "...SS.SKKS.SS...",  # 29 grounded floor cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 7. jp-in-hs-instrument-cart (16x32, w=1, h=2)
# 2-tier stainless steel surgical instrument cart:
# - Raised chrome side push handles & 6px 3/4 stainless top tray + 1px bright lip
# - Top tray holds: sky-blue surgical tray with glinting silver scissors/forceps,
#   plus a neat stack of crisp white sterile gauze pads
# - Four corner stainless posts (front + visible inner back posts with open gap)
# - Lower 3/4 stainless shelf holding a white medical supply box with cross label
# - Symmetric 4 corner swivel casters aligned directly under posts & floor shadow
# =============================================================================
HS_INSTRUMENT_CART_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheels
    "D": ("kuro", 2),       # #2f2e42 rubber wheel tread / scissor pivot
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Brushed stainless steel frame & trays
    "W": ("white", 6),      # #fcfaf4 crisp sterile white gauze & forceps glint
    "w": ("coolwhite", 5),  # #eef2f2 bright stainless lip & gauze top
    "L": ("steel", 6),      # #cdd2d0 lit stainless tray & front left post
    "M": ("steel", 5),      # #a8aeb0 mid-light stainless surface
    "m": ("steel", 4),      # #848a92 mid stainless steel
    "s": ("steel", 3),      # #646874 shaded right post & tray rim
    "d": ("steel", 2),      # #484a58 inner back posts & tray underside bevel
    # Sky-blue surgical kidney/instrument tray
    "C": ("glass", 6),      # #c4e0e4 sky-blue tray rim highlight
    "T": ("glass", 5),      # #86b8c8 sky-blue surgical tray interior
    "t": ("glass", 3),      # #346a86 shaded blue tray wall
    # Supply box & gauze shading
    "c": ("coolwhite", 4),  # #dde2e8 supply box 3/4 lid & gauze side
    "u": ("coolwhite", 3),  # #c4cad6 supply box front face
    "a": ("coolwhite", 2),  # #a4acbe supply box right shade
    "B": ("blue", 4),       # #6c98cc blue medical label stripe on lower box
    "R": ("red", 4),        # #d86a44 red medical cross emblem on box
}

HS_INSTRUMENT_CART_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..KK........KK..",  # 04 raised stainless side push-handle loops
    ".KLmK......KmsK.",  # 05
    ".KLKKKKKKKKKKsK.",  # 06 back gallery rail of upper stainless tray
    ".KLMCCCCmWWWmsK.",  # 07 3/4 top tray: sky-blue tray (left) + white gauze (right)
    ".KLMCWTWmWWWcsK.",  # 08 crossed silver scissors/forceps glinting in blue tray!
    ".KLMTWDLmWwwasK.",  # 09 scissor pivot (D) & blades + folded gauze stack
    ".KLMtWTtmmccasK.",  # 10 blue tray front rim + gauze shadow
    ".KLMMmmmmmmmasK.",  # 11 stainless top shelf deck in front of props
    ".KwwwLLLLMMMmsK.",  # 12 1px bright stainless front lip!
    ".KddddddddddddK.",  # 13 upper shelf dark underside bevel
    ".KLK.KdKKdK.KsK.",  # 14 4 corner posts! Open air (.) + inner back posts (d)
    ".KLK.Kd..dK.KsK.",  # 15 clear see-through gap between upper & lower tiers
    ".KLK.KKKKKK.KsK.",  # 16 medical supply box back edge on lower shelf
    ".KLKKwccccuKKsK.",  # 17 3/4 lid of supply carton tucked under upper shelf
    ".KLKdKuuuuuaKsK.",  # 18 supply carton front top
    ".KLKMKuRuuBBKsK.",  # 19 red medical cross/mark + blue label on box!
    ".KLKMKuuuuuaKsK.",  # 20 lower steel tray visible at left/right of box
    ".KLKMMmmmmmmasK.",  # 21 3/4 lower stainless shelf front margin
    ".KLLLLMmmmmmmsK.",  # 22 1px bright lower stainless shelf front lip!
    ".KddddddddddddK.",  # 23 lower shelf underside
    ".KKKKKKKKKKKKKK.",  # 24 lower frame outline
    ".KMK.KDK.KDK.KsK",  # 25Wait -> keep symmetric x=1..14! Let's align cleanly:
    ".KDK.SS...SS.KDK",  # placeholder replaced right below
    ".KKK.........KKK",
    "..KS.........SK.",
    "..SSSSSSSSSSSS..",
    "................",
    "................",
]
# Fix rows 25..29 of HS_INSTRUMENT_CART_ROWS for exact x=1..14 post symmetry:
HS_INSTRUMENT_CART_ROWS[25] = ".KMK.KDK..KDKsK."  # 25 front & inner rear caster forks (x=1..14!)
HS_INSTRUMENT_CART_ROWS[26] = ".KDK.SS...SSKDK."  # 26 symmetric dark swivel wheels under posts!
HS_INSTRUMENT_CART_ROWS[27] = ".KKK........KKK."  # 27 front rubber wheel bottoms (x=1..3 & x=12..14)
HS_INSTRUMENT_CART_ROWS[28] = "..KSS......SSK.."  # 28 grounded wheel contact
HS_INSTRUMENT_CART_ROWS[29] = "...SSSSSSSSSS..."  # 29 grounded floor cast shadow


# =============================================================================
# 8. jp-in-hs-med-cart (16x32, w=1, h=2)
# Hospital medication cassette cart (与薬カート / 투약 카트):
# - Clean side push-bar handle on left + 5px 3/4 white recessed top tray holding
#   distinct medicine cups & pill vials + 1px bright white front lip
# - Crisp 3x3 colorful patient cassette drawer grid:
#   Blue (파랑), Yellow (노랑), and Pink (분홍) small drawers with white label tabs
# - Protective grey bumper base, 4 medical swivel casters & floor shadow
# =============================================================================
HS_MED_CART_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheels
    "D": ("kuro", 2),       # #2f2e42 dark caster wheel tread
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # White / cool-white medical cart body & grid dividers
    "W": ("white", 6),      # #fcfaf4 1px bright front lip, cup glint & drawer label tabs
    "w": ("coolwhite", 5),  # #eef2f2 lit 3/4 white top tray
    "c": ("coolwhite", 4),  # #dde2e8 crisp white drawer grid dividers
    "u": ("coolwhite", 3),  # #c4cad6 shaded cart side cheek
    "a": ("coolwhite", 2),  # #a4acbe tray inner wall / lower bumper
    "x": ("coolwhite", 1),  # #8088a0 overhang shadow & subtle divider bevel
    "m": ("steel", 4),      # #848a92 metal push handle & bumper corner
    "s": ("steel", 2),      # #484a58 shaded bumper & caster fork
    "T": ("glass", 5),      # #86b8c8 translucent medicine cup / vial on top
    "t": ("glass", 3),      # #346a86 medicine cup bottom shade
    # Colorful cassette drawers: Blue (파랑)
    "B": ("blue", 5),       # #a0c0e0 blue drawer top highlight
    "b": ("blue", 4),       # #6c98cc blue drawer midtone
    "d": ("blue", 2),       # #2c4c90 blue drawer bottom bevel
    # Colorful cassette drawers: Yellow (노랑)
    "Y": ("yellow", 5),     # #f8eca0 yellow drawer top highlight
    "y": ("yellow", 4),     # #ecd060 yellow drawer midtone & pill cup
    "o": ("yellow", 2),     # #aa8024 yellow drawer bottom bevel
    # Colorful cassette drawers: Pink (분홍)
    "P": ("pink", 5),       # #f4c8cc pink drawer top highlight
    "p": ("pink", 4),       # #e09aa8 pink drawer midtone & cup
    "k": ("pink", 2),       # #984c6a pink drawer bottom bevel
}

HS_MED_CART_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..KKKKKKKKKKKK..",  # 04 cart rear raised gallery rim
    ".KwaWywaWpwaBuK.",  # 05 3 medicine cups/vials peeking over 3/4 top tray!
    "KKwaTtcaTtcwTuK.",  # 06 side push-handle top + translucent cups on tray
    "KmwwwxcccxwwxuK.",  # 07 cup contact shadows on white tray floor
    "KmwwwwwwwwcccuK.",  # 08 open 3/4 white tray surface
    "KmwwwwwwwwcccuK.",  # 09 5px deep 3/4 top surface
    "KKWWWWWwwwwccuK.",  # 10 1px bright white front worktop lip!
    ".KxxxxxxxxxxxuK.",  # 11 lip overhang shadow
    ".KBBBcBBBcBBBuK.",  # 12 Row 1: 3 Blue drawers (top highlight)
    ".KbWdbbWdbbWduK.",  # 13 Row 1: mid blue + 1px white patient label tab (W)
    ".KdddcdddcddduK.",  # 14 Row 1: blue drawer bottom bevel
    ".KcccccccccccxK.",  # 15 crisp white horizontal grid divider
    ".KYYYcYYYcYYYuK.",  # 16 Row 2: 3 Yellow drawers (top highlight)
    ".KyWoyyWoyyWouK.",  # 17 Row 2: mid yellow + 1px white label tab (W)
    ".KooocooocooouK.",  # 18 Row 2: yellow drawer bottom bevel
    ".KcccccccccccxK.",  # 19 crisp white horizontal grid divider
    ".KPPPcPPPcPPPuK.",  # 20 Row 3: 3 Pink drawers (top highlight)
    ".KpWkkpWkkpWkuK.",  # 21 Row 3: mid pink + 1px white label tab (W)
    ".KkkkckkkckkkuK.",  # 22 Row 3: pink drawer bottom bevel
    ".KcccccccccccxK.",  # 23 lower white cabinet rail
    ".KmmmaaaaaaaasK.",  # 24 grey protective hospital bumper skirt
    ".KKKKKKKKKKKKKK.",  # 25 bottom cabinet outline
    ".KmK.KsK..KsKmK.",  # 26 4 symmetric caster forks (x=1..3 & x=12..14)
    ".KDK.SS...SSKDK.",  # 27 dark swivel caster wheels
    ".KKK........KKK.",  # 28 wheel bottoms
    "..SSSSSSSSSSSS..",  # 29 grounded floor cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 9. jp-in-hs-sanitizer-stand (16x32, w=1, h=2)
# Hospital entrance hand-sanitizer stand (손 소독제 받침대):
# - Centered pump alcohol-gel bottle (forward-left pump spout + teal 消毒 label)
# - Centered 3/4 elliptical silver top dish cradling the bottle
# - Projecting lower drip-catcher dish positioned cleanly below the pump spout
# - Slender centered chrome column & 3/4 elliptical weighted silver floor base
# =============================================================================
HS_SANITIZER_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Silver stand dishes, pole & round floor base
    "W": ("white", 6),      # #fcfaf4 bright white pump head & label cross
    "w": ("coolwhite", 5),  # #eef2f2 chrome specular highlight
    "L": ("steel", 6),      # #cdd2d0 lit silver dish & base plate top
    "M": ("steel", 5),      # #a8aeb0 mid-light brushed silver
    "m": ("steel", 4),      # #848a92 mid silver disc
    "s": ("steel", 2),      # #484a58 shaded silver rim / right pole edge
    # Translucent sanitizer pump bottle
    "C": ("glass", 6),      # #c4e0e4 clear bottle highlight & drip glint
    "T": ("glass", 5),      # #86b8c8 alcohol gel fill inside bottle
    "t": ("glass", 3),      # #346a86 bottle right shade
    "G": ("teal", 4),       # #6cbca0 clean teal medical sanitizer label
    "g": ("teal", 2),       # #20706c shaded label edge
}

HS_SANITIZER_STAND_ROWS = [
    "................",  # 00
    "................",  # 01
    "....KKKKKK......",  # 02 centered pump head + left dispenser spout
    "...KWWWWWwK.....",  # 03 white pump press-cap & forward-left nozzle
    "...KCKKwLsK.....",  # 04 nozzle tip (x=4) + silver pump neck (x=7..8)
    ".....KCWTTK.....",  # 05 centered bottle shoulder (x=5..10)
    ".....KCTTTtK....",  # 06 clear upper bottle
    ".....KGWGGtK....",  # 07 teal medical 消毒 label band with white cross
    "...KKKGGggtKKK..",  # 08 centered 3/4 elliptical top silver dish back curve
    "..KwLLCTTTtMMsK.",  # 09 3/4 round top dish cradling bottle base (x=2..14)
    "..KLMMTTTTmmmsK.",  # 10 bottle seated inside round silver dish
    "...KwLLLMMmmmsK.",  # 11 visible front surface of 3/4 round top dish
    "....KssssssssK..",  # 12 1px thick front rim of upper dish
    "...KKKKKwLsKK...",  # 13 lower drip-catcher dish under nozzle spout!
    "..KwLCCMwLsK....",  # 14 3/4 oval drip-catcher saucer with gel droplet (C)
    "...KsssswLsK....",  # 15 drip-catcher front rim + centered silver pole (x=7..9)
    "....KKKKwLsK....",  # 16 pole continues cleanly down center
    ".......KwLsK....",  # 17 slender brushed-silver vertical column
    ".......KwLsK....",  # 18
    ".......KwLsK....",  # 19
    ".......KwLsK....",  # 20
    ".......KwLsK....",  # 21
    ".......KwLsK....",  # 22
    ".......KwLsK....",  # 23
    "....KKKKwLsKKKK.",  # 24 back curve of centered 3/4 elliptical base plate
    "...KwLLLwLsMMmK.",  # 25 5px tall round silver floor base seen from 3/4 above!
    "..KwLLLLMMmmmmsK",  # 26 wide elliptical silver base top
    "...KLLMMMmmmmssK",  # 27 front curve of base top surface
    "....KsssssssssK.",  # 28 1px thick weighted metal rim
    ".....KKKKKKKKK..",  # 29 crisp dark base outline
    ".....SSSSSSSSSS.",  # 30 grounded elliptical cast shadow
    "................",  # 31
]


# =============================================================================
# 10. jp-in-hs-iv-stand (16x48, w=1, h=3)
# Hospital silver IV drip stand (링거 걸이 / 점적 스탠드):
# - 4 curved stainless ram's-horn hooks at the crown in 3/4 perspective
# - Translucent saline fluid bag hanging freely from left hook with a clear 1px
#   open air gap separating the hanging pouch from the vertical chrome pole!
# - Thin clear IV tubing flowing down past a blue roller clamp & looping to pole
# - Slender telescopic chrome pole with blue height-locking collar
# - 5-prong star caster base clearly forming a 3/4 star shape from above
# =============================================================================
HS_IV_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & caster wheels
    "D": ("kuro", 2),       # #2f2e42 caster tread & collar grip
    "t": ("tile", 1),       # #2c3858 dark blue-slate outline for clear IV bag & tube
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Chrome pole, 4 top hooks & 5-prong star base
    "W": ("white", 6),      # #fcfaf4 crisp white bag label & luer-lock tip
    "w": ("coolwhite", 5),  # #eef2f2 bright chrome pole highlight & air pocket
    "L": ("steel", 6),      # #cdd2d0 lit stainless hook & star leg
    "M": ("steel", 5),      # #a8aeb0 mid-light stainless
    "m": ("steel", 4),      # #848a92 mid stainless hook / back star leg
    "s": ("steel", 2),      # #484a58 shaded right pole edge & star underside
    # Translucent IV fluid bag, drip chamber & thin tubing
    "C": ("glass", 6),      # #c4e0e4 bright translucent saline bag & tube glint
    "T": ("glass", 5),      # #86b8c8 clear saline fluid & flowing IV tube
    "g": ("glass", 3),      # #346a86 fluid shade & tube shadow edge
    "B": ("blue", 4),       # #6c98cc blue medical label stripe, clamp & pole knob
    "b": ("blue", 2),       # #2c4c90 shaded blue height-lock collar
}

HS_IV_STAND_ROWS = [
    "................",  # 00
    "................",  # 01
    "....KKK...KKK...",  # 02 upper-back pair of ram's-horn hooks (4 hooks total!)
    "...KmLmK.KmLmK..",  # 03 curved stainless back hooks
    ".KK..KmKKwLsK.KK",  # 04 front-left & front-right hook tips rising
    ".KLmKKKKwLsKKmLK",  # 05 wide 4-hook stainless crown!
    "..KLLM.KwLsKMLLK",  # 06 front-left hook at x=3..4 + pole at x=8..10
    "..KtK..KwLsKKKK.",  # 07 IV bag eyelet hanging freely from left hook!
    ".KtCCt.KwLsK....",  # 08 clear 1px open gap (x=6) between bag & pole!
    ".KtCwt.KwLsK....",  # 09 upper air pocket inside translucent pouch
    ".KtCTt.KwLsK....",  # 10 saline fluid meniscus line
    ".KtWBt.KwLsK....",  # 11 white & blue medical dosage sticker on bag
    ".KtWWt.KwLsK....",  # 12
    ".KtCTt.KwLsK....",  # 13 clear saline body
    ".KtTgt.KwLsK....",  # 14 lower fluid pouch
    "..KtCt.KwLsK....",  # 15 tapered bag port
    "..KTCt.KwLsK....",  # 16 clear drip-chamber bulb beneath bag
    "..Ktgt.KwLsK....",  # 17 drip chamber
    "...tCt.KwLsK....",  # 18 thin translucent IV tube exits drip chamber
    "...tTt.KwLsK....",  # 19 flowing down freely beside the pole
    "...tTt.KwLsK....",  # 20
    "....tTtKwLsK....",  # 21 gentle inward drape of thin tube
    "....tBtKBBbK....",  # 22 blue roller clamp on tube + blue pole collar!
    "....tTtKDbK.....",  # 23 height-adjustment locking knob
    ".....tTKwLsK....",  # 24 tube curving toward mid-pole clip
    ".....tTKwLsK....",  # 25
    "......tKwLsK....",  # 26 clipped lightly at mid-pole
    ".....tTKwLsK....",  # 27 slack lower loop of thin IV tubing
    ".....tCtwLsK....",  # 28
    ".....tTtwLsK....",  # 29
    ".....tWtwLsK....",  # 30 white luer-lock connector tip
    ".......KwLsK....",  # 31 clean lower silver pole
    ".......KwLsK....",  # 32
    ".......KwLsK....",  # 33
    ".......KwLsK....",  # 34
    ".......KwLsK....",  # 35
    ".......KwLsK....",  # 36
    ".......KwLsK....",  # 37
    "...KK..KwLsK.KK.",  # 38 5-prong star base seen from above: 2 upper-back legs!
    "..KDKmKKwLsKmKDK",  # 39 upper-left & upper-right casters + angled star arms
    "..SS.KmmwLsmmKSS",  # 40 star hub convergence
    "....KKLLwLsMMKK.",  # 41 2 wide front-side legs + 1 forward center leg!
    "..KKLMKKLMsKKmsK",  # 42 star arms spreading out in 3/4 view
    ".KDKsK.KLMsK.KDK",  # 43 front-left & front-right caster wheels + center leg
    ".KKK...KDDDK..KK",  # 44 center-front caster wheel lowest in 3/4!
    "..SS...SKKSS..SS",  # 45 wheel contact + star shadow
    ".......SSSSS....",  # 46 grounded floor cast shadow
    "................",  # 47
]


SPRITES: dict[str, tuple[tuple[int, int], list[str], dict[str, tuple[str, int]]]] = {
    "jp-in-hp-bed-rusty": ((16, 48), HP_BED_RUSTY_ROWS, HP_BED_RUSTY_LEGEND),
    "jp-in-hp-boiler": ((32, 48), HP_BOILER_ROWS, HP_BOILER_LEGEND),
    "jp-in-hp-elevator-dead": ((32, 48), HP_ELEVATOR_DEAD_ROWS, HP_ELEVATOR_DEAD_LEGEND),
    "jp-in-hs-bedside-cabinet": ((16, 32), HS_BEDSIDE_CABINET_ROWS, HS_BEDSIDE_CABINET_LEGEND),
    "jp-in-hs-chart-cart": ((16, 32), HS_CHART_CART_ROWS, HS_CHART_CART_LEGEND),
    "jp-in-hs-exam-stool": ((16, 32), HS_EXAM_STOOL_ROWS, HS_EXAM_STOOL_LEGEND),
    "jp-in-hs-instrument-cart": ((16, 32), HS_INSTRUMENT_CART_ROWS, HS_INSTRUMENT_CART_LEGEND),
    "jp-in-hs-med-cart": ((16, 32), HS_MED_CART_ROWS, HS_MED_CART_LEGEND),
    "jp-in-hs-sanitizer-stand": ((16, 32), HS_SANITIZER_STAND_ROWS, HS_SANITIZER_STAND_LEGEND),
    "jp-in-hs-iv-stand": ((16, 48), HS_IV_STAND_ROWS, HS_IV_STAND_LEGEND),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = spec["items"]
    assert len(spec_items) == 10, f"Expected 10 items in spec, got {len(spec_items)}"

    for item in spec_items:
        sid = item["id"]
        expected_w = item["w"] * 16
        expected_h = item["h"] * 16
        if sid not in SPRITES:
            raise KeyError(f"Missing sprite definition for {sid}")
        size, rows, legend = SPRITES[sid]
        assert size == (expected_w, expected_h), (
            f"{sid}: size mismatch {size} vs spec {(expected_w, expected_h)}"
        )
        img = render_grid(rows, legend, ramps, size, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected_w}x{expected_h})")


if __name__ == "__main__":
    main()
