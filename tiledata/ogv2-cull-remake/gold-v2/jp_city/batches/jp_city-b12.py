#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b12 (10 items)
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
SPEC_PATH = HERE / "jp_city-b12.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b12_out"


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
# 1. jp-in-ml-shelf-goods (32x32, w=2, h=2)
# White-framed cedar wood 3-tier zakka / lifestyle wall shelf:
# - 5px flat 3/4 cedar-and-white top plane (y=2..6) + 1px bright lip (y=7)
#   + 1px deep under-eave shadow (y=8)
# - Tier 1 (y=9..14): ceramic mugs (coral, teal, yellow) + potted green sprout
#   on left; stacked pink/blue pastel gift boxes with ribbons on right
# - Tier 2 (y=16..21): rainbow stationery binders + pen cup with colored tips
#   on left; twin cream wooden mini-drawers + kraft organizer box on right
# - Tier 3 (y=23..28): plump tufted pink & mustard cushions on left; mint
#   plush cushion + woven straw rattan basket on right
# =============================================================================
ML_SHELF_GOODS_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("white", 0),      # #6e6a84 soft top-left white-frame outline
    "K": ("kuro", 1),       # #201e30 crisp dark bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    "D": ("darkwood", 1),   # #22141c deep shelf cavity / under-eave shadow
    "d": ("wood", 2),       # #4a2e2c warm recessed shelf backboard
    # White outer frame & uprights
    "W": ("white", 6),      # #fcfaf4 specular white frame highlight
    "w": ("white", 5),      # #f2eeea lit white frame upright
    "v": ("white", 4),      # #e4e0e2 mid white frame
    "u": ("white", 2),      # #b4b0be shaded white frame bevel
    # Natural cedar wood top & shelf planks
    "C": ("cedar", 6),      # #e6c898 bright cedar front lip highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar top plank
    "m": ("cedar", 4),      # #b88e5c mid cedar grain
    "n": ("cedar", 2),      # #7a543e dark cedar edge / grain accent
    # Colorful goods: coral/red, teal, yellow, blue, pink, green, cream, straw
    "R": ("red", 5),        # #ee9a6a coral highlight
    "r": ("red", 3),        # #b84434 coral mug / binder spine
    "a": ("red", 2),        # #8e2a30 shaded red
    "T": ("teal", 5),       # #a4dcc0 bright mint-teal highlight
    "t": ("teal", 3),       # #3c9888 mid teal mug / cushion
    "e": ("teal", 2),       # #20706c shaded teal cushion edge
    "Y": ("yellow", 5),     # #f8eca0 bright sunny yellow highlight
    "y": ("yellow", 3),     # #d4ac38 mid mustard yellow mug / cushion
    "z": ("yellow", 2),     # #aa8024 shaded mustard yellow
    "B": ("blue", 5),       # #a0c0e0 sky blue box / binder highlight
    "b": ("blue", 3),       # #4470b0 mid blue box / binder
    "n": ("navy", 2),       # #262e6c deep blue shade
    "P": ("pink", 5),       # #f4c8cc pastel pink highlight
    "p": ("pink", 3),       # #c47088 rose-pink gift box / cushion
    "q": ("pink", 2),       # #984c6a shaded rose-pink
    "G": ("foliage", 5),    # #73b83e bright sprout / green binder
    "g": ("foliage", 3),    # #2f6a36 mid green leaf / binder
    "E": ("cream", 5),      # #f2e8c4 cream box / mug rim
    "f": ("cream", 3),      # #cdbd92 kraft stationery drawer / basket highlight
    "h": ("straw", 3),      # #aa9c5c woven rattan basket midtone
    "j": ("straw", 1),      # #5f5230 woven rattan basket dark weave
}

ML_SHELF_GOODS_ROWS = [
    "................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 outer top edge
    ".OWwccccccccmmccccccmmcccccccwK.",  # 02 3/4 top plane row 1 (5px deep)
    ".OWcmccccmcccmcccmcccccmcccmcwK.",  # 03 3/4 top plane row 2 (wood grain)
    ".OwccccmmccccccmmcccccmmcccccwK.",  # 04 3/4 top plane row 3
    ".OwcmmcccccmccccccmcccccmmcccvK.",  # 05 3/4 top plane row 4
    ".OvwccccccccccccccccccccccccvuK.",  # 06 3/4 top plane row 5
    ".OWWCCCCCCCCCCCCCCCCCCCCCCCCWUK.".replace("U", "u"),  # 07 1px bright front lip
    ".OwuDDDDDDDDDDDDDDDDDDDDDDDDvuK.",  # 08 1px eave cast shadow
    ".OwDdDDDDDDDDDDwuDDDDDDDDDDdvuK.",  # 09 tier 1 upper recess
    ".OwDdEEddTTdGGdwudPPWPPdBBddvuK.",  # 10 mugs + plant | ribbon box + blue box
    ".OwDdRrdTttdGgdwudppWppdBbbRRuK.",  # 11 mug handles & gift boxes
    ".OwDdraDTetdEEYwudqqWqqdbnbryuK.",  # 12 mugs + yellow cup | stacked boxes
    ".OwDdraDTeedYyzwudEEfEEdEEfrauK.",  # 13 lower kraft box under pink box
    ".OwDdddddddddddWudddddddddddvuK.",  # 14 shelf back base
    ".OwCCCCCCCCCCCCwCCCCCCCCCCCCvuK.",  # 15 cedar shelf plank 1 bright edge
    ".OwDDDDDDDDDDDDwuDDDDDDDDDDDvuK.",  # 16 under-shelf 1 shadow
    ".OwDdBbPpGgYydDwudEEEEEddBTdvuK.",  # 17 tier 2: binders + pen tips | drawers
    ".OwDdbbppggyydRYudffwffdffffvuK.",  # 18 binders + colorful pens | drawer top
    ".OwDdbEqEgbzydffudEEEEEdfBbfvuK.",  # 19 spine labels + pen cup | drawer pull
    ".OwDdbbqpgbzydffudffwffdfbbfvuK.",  # 20 binders + kraft cup | lower drawer
    ".OwDdbnqngbzydjdudfffffdfnnfvuK.",  # 21 shelf 2 base
    ".OwCCCCCCCCCCCCwCCCCCCCCCCCCvuK.",  # 22 cedar shelf plank 2 bright edge
    ".OwDDDDDDDDDDDDwuDDDDDDDDDDDvuK.",  # 23 under-shelf 2 shadow
    ".OwDdPPPpdYYYydwudTTTtddffffvuK.",  # 24 tier 3: pink & yellow cushions | teal + basket
    ".OwDdPppqdYyyzdwudTttedejhjhvuK.",  # 25 plump cushion curves & rattan weave
    ".OwDdpqppdyzyydwudtetedehjhjvuK.",  # 26 center button tufts & basket weave
    ".OwDdppqqdyyzzdwudtttedejhjhvuK.",  # 27 lower cushion volume
    ".OwDdqqqqdzzzzdwudeeeeddjjjjvuK.",  # 28 cushion grounded base on bottom shelf
    ".OWwwwwwwwwwwwwWwwwwwwwwwwwwvuK.",  # 29 white base plinth bright lip
    ".OuuuuuuuuuuuuuuuuuuuuuuuuuuuKK.",  # 30 white kickboard
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 grounded floor shadow
]


# =============================================================================
# 2. jp-in-ml-tray-return (32x32, w=2, h=2)
# Mall food-court stainless steel tray return & waste-sorting counter:
# - 5px brushed stainless 3/4 top deck (y=2..6) + 1px specular lip (y=7)
#   + 1px eave shadow (y=8)
# - Left rack (x=3..10): 2 shelves of nested red & brown trays + stacked bowls
# - Center pass-through return hole (x=11..20): sleek green header band above
#   (y=9..11, zero text/letters!) + deep dark pass-through opening (y=12..18)
#   with a returned tray & bowl on the counter sill
# - Right rack (x=21..28): stacked cream trays + blue tumbler wash crate
# - Projecting middle counter lip (y=19..20)
# - Three lower waste-sorting stainless cabinet doors (y=21..29) with color-coded
#   non-text badges, swing-flap chutes, bottle/can circular ports & handles
# =============================================================================
ML_TRAY_RETURN_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("steel", 2),      # #484a58 top-left brushed steel outline
    "K": ("kuro", 0),       # #14121f deep pass-through cavity & bottom-right outline
    "I": ("ink", 0),        # #1a1226 dark chute slot interior
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Brushed stainless steel body
    "W": ("coolwhite", 5),  # #eef2f2 bright chrome/stainless specular highlight
    "L": ("steel", 6),      # #cdd2d0 lit brushed steel
    "M": ("steel", 5),      # #a8aeb0 upper-mid stainless
    "m": ("steel", 4),      # #848a92 mid stainless steel
    "s": ("steel", 3),      # #646874 shaded stainless panel
    "d": ("steel", 1),      # #30303f dark stainless recess / door seam
    # Green header band (strictly NO letters/text)
    "H": ("green", 5),      # #a0dca0 bright green header bevel highlight
    "G": ("green", 4),      # #68bc74 lit emerald green fascia band
    "g": ("green", 3),      # #3c9858 mid emerald green fascia band
    "e": ("green", 2),      # #247048 deep emerald green bottom trim
    # Stacked trays, bowls, wash rack, color-coded sorting badges
    "R": ("red", 4),        # #d86a44 red tray highlight / burnable badge
    "r": ("red", 2),        # #8e2a30 dark burgundy tray rim
    "C": ("cedar", 5),      # #d2ac78 wood-grain tray highlight
    "c": ("cedar", 3),      # #9a7048 wood-grain tray mid
    "E": ("cream", 5),      # #f2e8c4 cream tray / ceramic bowl highlight
    "f": ("cream", 3),      # #cdbd92 shaded cream tray rim
    "B": ("blue", 4),       # #6c98cc blue cup crate / bottle badge highlight
    "b": ("blue", 2),       # #2c4c90 deep blue cup crate / bowl stripe
    "T": ("teal", 4),       # #6cbca0 stacked melamine cups
    "Y": ("yellow", 4),     # #ecd060 plastic-sorting yellow/green accent
}

ML_TRAY_RETURN_ROWS = [
    "................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 top stainless outline
    ".OWLLMmmmmLLmmmmmmmLLmmmmmmmMLK.",  # 02 3/4 brushed stainless top row 1
    ".OLWLLmmmmWLmmmmmmmWLmmmmmmmMmK.",  # 03 3/4 top row 2 (diagonal sheen)
    ".OLmWLmmmmLLmmmmmmmLLmmmmmmmsMK.",  # 04 3/4 top row 3
    ".OMmmWLmmmmmmmmmmmmmmmmmmmmmsmK.",  # 05 3/4 top row 4
    ".OMmmmLmmmmmmmmmmmmmmmmmmmmmsdK.",  # 06 3/4 top row 5
    ".OWWWWWLLLLLLLLLLLLLLLLLLLLLLmK.",  # 07 1px bright specular front lip
    ".OMddddddddddddddddddddddddddmK.",  # 08 1px eave shadow
    ".OLddddddddHHHHHHHHHHddddddddmK.",  # 09 left rack | green band top | right rack
    ".OLdRRRCCCdGGGGGGGGGGdEEEEEEsmK.",  # 10 stacked red/wood trays | green band | cream trays
    ".OLdrrrcccdggggggggggdffffffsmK.",  # 11 layered tray rims | green band | tray rims
    ".OLdRRRCCCdeeeeeeeeeedEEEEEEsmK.",  # 12 nested trays | green trim | nested trays
    ".OLdrrrcccdKKKKKKKKKKdffffffsmK.",  # 13 tray base | dark return hole | tray base
    ".OLMMMMMMMMKKKKKKKKKKMMMMMMMMmK.",  # 14 inner stainless rack shelves
    ".OLddddddddKKKKKKKKKKddddddddmK.",  # 15 lower rack shadow + deep dark hole
    ".OLdEEEdTTdKKKKKKKKKKdWBBWBWdmK.",  # 16 ceramic bowls + cups | hole | tumbler crate
    ".OLdbbbNTTdKKKEEEKKKKdBBBBBBdmK.".replace("N", "d"),  # 17 bowl stripe + returned bowl in window
    ".OLdEEEdTTdKKRRRRRRKKdbbbbbbdmK.",  # 18 bowl stack + returned red tray on sill
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWLK.",  # 19 projecting middle stainless counter lip
    ".OsssssssssssssssssssssssssssdK.",  # 20 under-counter shadow apron
    ".OLmLLLLLLdmLLLLLLLLdmLLLLLLsmK.",  # 21 3 sorting cabinet doors top bevel
    ".OLmLRRRRLdmLBBddBBLdmLGGGYLsmK.",  # 22 non-text color-coded sorting strips
    ".OLmLIIIIsdmLddWWddLdmLIIIIssmK.",  # 23 left swing flap | round rims | right flap
    ".OLmLIIIIsdmLdIKKIdLdmLIIIIssmK.",  # 24 dark chute flaps | twin bottle holes
    ".OLmLsssssdmLddssddLdmLssssssmK.",  # 25 lower bevel of chutes & round ports
    ".OLmLmmmmmdmLmmmmmmLdmLmmmmmsmK.",  # 26 brushed stainless door faces
    ".OLmLmmmLsdmLmmmmmLsdmLmmmLssmK.",  # 27 recessed vertical door pulls
    ".OLmLmmmLsdmLmmmmmLsdmLmmmLssmK.",  # 28 door pulls lower
    ".OLmssssssdmssssssssdmsssssssmK.",  # 29 cabinet door bottom seam
    ".OddddddddddddddddddddddddddddK.",  # 30 recessed dark stainless kickplate
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 grounded floor shadow
]


# =============================================================================
# 3. jp-in-ml-tv-shelf (32x32, w=2, h=2)
# Electronics store wall TV display gondola:
# - 5px dark gunmetal 3/4 canopy top (y=2..6) + 1px aluminum front rail (y=7)
#   + 1px canopy shadow (y=8)
# - Upper display tier (y=9..18): two switched-on widescreen flat-panel TVs
#   with slim 1px Class-B bezels on V-stands — left TV glowing pure ambient
#   blue gradient, right TV glowing pure ambient emerald-green gradient
#   (strictly NO pictures and NO letters!)
# - Middle heavy steel shelf beam (y=19..20)
# - Lower storage tier (y=21..29): stacked boxed appliances in white, kraft
#   cardboard, and navy cartons with packing tape, die-cut handles & color bands
# =============================================================================
ML_TV_SHELF_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("kuro", 2),       # #2f2e42 top-left gunmetal outline
    "K": ("kuro", 0),       # #14121f crisp dark bezel & bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Dark gunmetal gondola rack & brushed aluminum trim
    "k": ("kuro", 1),       # #201e30 dark perforated pegboard backwall
    "p": ("kuro", 3),       # #414257 gunmetal canopy midtone
    "q": ("kuro", 4),       # #575a6c lit gunmetal canopy top
    "W": ("coolwhite", 5),  # #eef2f2 spotlight glint / white appliance carton highlight
    "L": ("steel", 6),      # #cdd2d0 bright aluminum rail / TV stand glint
    "M": ("steel", 4),      # #848a92 mid steel shelf / stand
    "s": ("steel", 2),      # #484a58 shaded steel frame
    # Left TV glowing blue screen (zero pictures/letters)
    "C": ("glass", 6),      # #c4e0e4 bright cyan-blue screen sheen
    "B": ("blue", 5),       # #a0c0e0 upper-left bright blue glow
    "b": ("blue", 4),       # #6c98cc mid-bright blue screen
    "u": ("blue", 3),       # #4470b0 rich blue screen
    "n": ("blue", 2),       # #2c4c90 deep royal blue corner glow
    # Right TV glowing green screen (zero pictures/letters)
    "T": ("teal", 5),       # #a4dcc0 bright mint-green screen sheen
    "H": ("green", 5),      # #a0dca0 upper-left bright green glow
    "G": ("green", 4),      # #68bc74 mid-bright green screen
    "g": ("green", 3),      # #3c9858 rich emerald screen
    "e": ("green", 2),      # #247048 deep emerald corner glow
    # Lower tier boxed appliance cartons (white, kraft, navy)
    "w": ("coolwhite", 4),  # #dde2e8 white carton face
    "v": ("coolwhite", 3),  # #c4cad6 shaded white carton
    "a": ("coolwhite", 2),  # #a4acbe carton 3/4 top / side shade
    "E": ("cream", 5),      # #f2e8c4 packing tape / light kraft highlight
    "F": ("cedar", 5),      # #d2ac78 lit kraft cardboard box
    "f": ("cedar", 4),      # #b88e5c mid kraft cardboard box
    "c": ("cedar", 3),      # #9a7048 shaded kraft cardboard
    "R": ("red", 3),        # #b84434 tiny standby LED / fragile color square (no text)
    "N": ("tile", 3),       # #546a88 dark slate-blue appliance carton
    "t": ("tile", 2),       # #3e5070 shaded slate-blue carton
}

ML_TV_SHELF_ROWS = [
    "................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 canopy top outline
    ".OqqpppqqppppppqqppppppqqpppppK.",  # 02 3/4 gunmetal canopy top row 1 (5px)
    ".OqqppWLqppppppqqppppWLqpppppsK.",  # 03 3/4 canopy top row 2 (recessed spots)
    ".OpqqppppppqqppppppqqppppppppsK.",  # 04 3/4 canopy top row 3
    ".OppqqpppppppppppppppppppppppsK.",  # 05 3/4 canopy top row 4
    ".OpppppppppppppppppppppppppppsK.",  # 06 3/4 canopy top row 5
    ".OLLLLLbLLLLLLLLLLLLLLLgLLLLLMK.",  # 07 1px bright aluminum front lip
    ".OsKKKKKKKKKKKKKKKKKKKKKKKKKKsK.",  # 08 1px canopy eave shadow
    ".OskkkkkkkkkkkkkkkkkkkkkkkkkksK.",  # 09 dark pegboard display backwall
    ".OskOOOOOOOOOOOkkOOOOOOOOOOOksK.",  # 10 slim 1px TV top bezels (Class B)
    ".OskKCBBbbuuuunkkKTHHGGgggeeksK.",  # 11 blue TV & green TV row 1
    ".OskKBCBbubuuunkkKHTHGgGggeeksK.",  # 12 smooth ambient diagonal glow
    ".OskKbbCbuuuuunkkKGGTHgggggeksK.",  # 13 pure color screens (no pics/text)
    ".OskKbuubbuunnnkkKgggGgggeeeksK.",  # 14 lower screen glow
    ".OskKbuuuunnnnnkkKgggggeeeeeksK.",  # 15 deep corner glow
    ".OskKuuuuunnnnnkkKgggggeeeeeksK.",  # 16 bottom of screen
    ".OskKKKKKRKKKKKkkKKKKKKRKKKKksK.",  # 17 slim bottom bezel + tiny power LED
    ".OskkkkLMMMLkkkkkkkkLMMMLkkkksK.",  # 18 sleek silver V-stands on shelf
    ".OLLLLLbWWLLLLLLLLLLgWWLLLLLLMK.",  # 19 middle steel shelf beam + color tabs
    ".OsKKKKKKKKKKKKKKKKKKKKKKKKKKsK.",  # 20 under-shelf shadow
    ".OskaaaaaaaaakFFFFFFFFkEEEkkksK.",  # 21 3/4 top lips of recessed appliance boxes
    ".OskWWWWWWWWwkFFFEFFFFkEEEEEksK.",  # 22 stacked white box | tall kraft | small box
    ".OskwbbbbbbbwkfffEffffkfffffksK.",  # 23 blue stripe | tape seam | accessory box
    ".OskwwwwKKwwwkfffKKfffkaaaaaasK.",  # 24 die-cut carry handles | lower large box top
    ".OskvvvvvvvvvkffRfffffkNNNNNNsK.",  # 25 seam between stacked white cartons | navy box
    ".OskWWWWWWWWwkffffffffkNTTTNNsK.",  # 26 lower white carton | kraft | cyan band
    ".OskwnnnnnnnwkfffEffffkNNKKNNsK.",  # 27 navy stripe | tape | handle slot
    ".OskwwwwwwwwwkcccEcccckttttttsK.",  # 28 carton bases
    ".OskvvvvvvvvvkcccccccckttttttsK.",  # 29 resting on bottom gondola deck
    ".OsMMMMMMMMMMMMMMMMMMMMMMMMMMsK.",  # 30 heavy steel gondola base rail
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 grounded floor shadow
]


# =============================================================================
# 4. jp-in-ml-escalator-down (32x48, w=2, h=3)
# Mall descending escalator (moving DOWN northward):
# - Pure 3/4 orthographic parallel vertical balustrades (x=2..29, ZERO trapezoid!)
# - North tempered-glass safety partition (y=2..11) across the back of the
#   stairwell opening with stainless top rail & diagonal glass glints
# - Left (x=2..6) & Right (x=25..29) glass balustrades with black rubber moving
#   handrails curving into rounded bullnose returns at the south entry (y=36..45)
# - Central 18px step trough (x=7..24): silver grooved treads with yellow edge
#   demarcation descending progressively from the bright south comb-plate
#   landing (y=36..46) down into the deep dark stairwell void at north (y=12..19)
# =============================================================================
ML_ESCALATOR_DOWN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f deep stairwell pit & black handrail core
    "I": ("ink", 0),        # #1a1226 lower stairwell abyss shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow / deep step pit
    "A": ("asphalt", 1),    # #2a2838 dimmest submerged step tread
    "a": ("asphalt", 2),    # #3a3848 dim lower step groove
    # Black rubber handrail ramp
    "k": ("kuro", 1),       # #201e30 dark rubber handrail body
    "p": ("kuro", 2),       # #2f2e42 mid rubber handrail
    "q": ("kuro", 4),       # #575a6c rubber handrail specular ridge
    "r": ("kuro", 5),       # #727685 bright rubber curve catchlight
    # Brushed stainless steel deck, skirt & grooved treads
    "W": ("coolwhite", 5),  # #eef2f2 chrome specular glint
    "L": ("steel", 6),      # #cdd2d0 bright silver comb & upper tread rib
    "M": ("steel", 5),      # #a8aeb0 lit silver tread / stainless trim
    "m": ("steel", 4),      # #848a92 mid silver groove
    "s": ("steel", 3),      # #646874 shaded silver groove / lower tread
    "d": ("steel", 2),      # #484a58 deep shaded step tread / skirt wall
    "x": ("steel", 1),      # #30303f dark stairwell inner cheek wall
    # Tempered glass balustrade & north glass safety barrier
    "C": ("glass", 6),      # #c4e0e4 bright glass reflection streak
    "B": ("glass", 5),      # #86b8c8 lit cyan tempered glass
    "g": ("glass", 4),      # #5490a8 mid cyan tempered glass
    "t": ("glass", 3),      # #346a86 shaded glass over stairwell
    "u": ("glass", 1),      # #162a4a dark glass over deep stairwell pit
    # Safety yellow comb teeth / tread borders & green entry LED
    "Y": ("yellow", 5),     # #f8eca0 bright yellow safety comb tooth
    "y": ("yellow", 3),     # #d4ac38 mid yellow tread border
    "z": ("yellow", 2),     # #aa8024 dim yellow border deep down
    "z": ("yellow", 1),     # #7a5420 dark yellow border far down
    "G": ("green", 4),      # #68bc74 green "boarding OK" indicator LED
}

ML_ESCALATOR_DOWN_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..dddddddddddddddddddddddddddd..",  # 02 north glass barrier stainless cap top
    "..MWLLLLLLLLLLMLLMLLLLLLLLLLLM..",  # 03 2px 3/4 stainless top rail
    "..MssssssssssssMMssssssssssssdK.",  # 04 top rail front lip
    "..MBCCggggtgggBMMBggggtggCCgBdK.",  # 05 north safety glass partition (upper)
    "..MgBCCgggtgggBMMBggggtggBCCgdK.",  # 06 diagonal glass specular streaks
    "..MggBCttutttuBMMButttutttBCgdK.",  # 07 stairwell darkness visible behind glass
    "..MgtuuKKuKKuuBMMBuuKKuKKuutgdK.",  # 08 lower glass over deep stairwell void
    "..MtuKKKKKKKKuBMMBuKKKKKKKKutdK.",  # 09 deep void behind glass
    "..MssssssssssssMMssssssssssssdK.",  # 10 stainless bottom shoe of glass barrier
    "..MddddddddddddddddddddddddddmK.",  # 11 stairwell north headwall curb
    "..MqpkBKKKKKKKKKKKKKKKKKKBkpqmK.",  # 12 side handrails begin + abyss pit
    "..MqpkBKKKKKKKKKKKKKKKKKKBkpqmK.",  # 13 deep north stairwell abyss
    "..MqpktxIIIIIIIIIIIIIIIIxtkpqmK.",  # 14 inner cheek walls + abyss
    "..MqpktxxSSSSSSSSSSSSSSxxtkpqmK.",  # 15 step 6 disappearing into darkness
    "..MqpktxxAKKKKKKKKKKKKKxxtkpqmK.",  # 16 riser shadow drop
    "..MqpktxxAaAaAaAaAaAaAaxxtkpqmK.",  # 17 step 5 dim submerged grooved tread
    "..MqpktxxzAaAaAaAaAaAazxxtkpqmK.",  # 18 step 5 faint yellow edge ticks
    "..MqpktxxKKKKKKKKKKKKKKxxtkpqmK.",  # 19 step 4 drop shadow
    "..MqpkbgxdxdxdxdxdxdxdxdgbkpqmK.",  # 20 step 4 shaded grooved silver tread
    "..MqpkbgxzxdxdxdxdxdxdzxgbkpqmK.".replace("b", "B"),  # 21 step 4 tread
    "..MqpkBgxKKKKKKKKKKKKKKxgBkpqmK.",  # 22 step 3 drop shadow
    "..MqpkBgsdsdsdsdsdsdsdsdsBkpqmK.",  # 23 step 3 mid-shaded grooved tread
    "..MqpkBgysdsdsdsdsdsdsdsyBkpqmK.",  # 24 step 3 yellow side demarcation
    "..MqpkBgKKKKKKKKKKKKKKKKgBkpqmK.",  # 25 step 2 drop shadow
    "..MqpkCBmsmsmsmsmsmsmsmsBCkpqmK.",  # 26 step 2 lit-mid grooved tread
    "..MqpkCBysmsmsmsmsmsmsmsyCkpqmK.",  # 27 step 2 yellow side ticks
    "..MqpkBgddddddddddddddddgBkpqmK.",  # 28 step 2 drop shadow
    "..MqpkBgMyMmMmMmMmMmMmMyMBkpqmK.",  # 29 step 1 upper grooved silver tread
    "..MqpkBgyMmMmMmMmMmMmMmMyBkpqmK.",  # 30 step 1 yellow side demarcation
    "..MqpkBgyLmLmLmLmLmLmLmLyBkpqmK.",  # 31 step 1 bright tread top
    "..MqpkBgddddddddddddddddgBkpqmK.",  # 32 step seam entering comb
    "..MqpkBgLmLmLmLmLmLmLmLmLBkpqmK.",  # 33 emerging tread under comb
    "..MrqkCBmLmLmLmLmLmLmLmLmBCkrmK.",  # 34 handrails begin south bullnose curve
    "..MrqpkBYYYYYmYYYYYmYYYYYBkpqmK.",  # 35 bright yellow comb teeth row 1
    "..MkrqkLYsYsYsYsYsYsYsYsYLkqrMK.",  # 36 yellow comb teeth + newel curve
    "..MKkrkGMLmLmLmLmLmLmLmLMGkrkMK.",  # 37 green boarding LEDs + comb landing
    "..MBCkkMLLmLmLmLmLmLmLmLLMMkkBMK"[:31] + ".",  # placeholder safely replaced below
]
ML_ESCALATOR_DOWN_ROWS = ML_ESCALATOR_DOWN_ROWS[:20] + [
    "..MqpkBgxdxdxdxdxdxdxdxdgbkpqmK.".replace("b", "B"),  # 20 step 4 shaded grooved tread
    "..MqpkBgxzxdxdxdxdxdxdzxgBkpqmK.",  # 21 step 4 dim yellow edge ticks
    "..MqpkBgxKKKKKKKKKKKKKKxgBkpqmK.",  # 22 step 3 drop shadow
    "..MqpkBgsdsdsdsdsdsdsdsdsBkpqmK.",  # 23 step 3 mid-shaded grooved tread
    "..MqpkBgysdsdsdsdsdsdsdsyBkpqmK.",  # 24 step 3 yellow side demarcation
    "..MqpkBgKKKKKKKKKKKKKKKKgBkpqmK.",  # 25 step 2 drop shadow
    "..MqpkCBmsmsmsmsmsmsmsmsBCkpqmK.",  # 26 step 2 lit-mid grooved tread
    "..MqpkCBysmsmsmsmsmsmsmsyCkpqmK.",  # 27 step 2 yellow side ticks
    "..MqpkBgddddddddddddddddgBkpqmK.",  # 28 step 2 drop shadow
    "..MqpkBgMyMmMmMmMmMmMmMyMBkpqmK.",  # 29 step 1 upper grooved silver tread
    "..MqpkBgyMmMmMmMmMmMmMmMyBkpqmK.",  # 30 step 1 yellow side demarcation
    "..MqpkBgyLmLmLmLmLmLmLmLyBkpqmK.",  # 31 step 1 bright tread top
    "..MqpkBgddddddddddddddddgBkpqmK.",  # 32 step seam entering comb
    "..MqpkBgLmLmLmLmLmLmLmLmLBkpqmK.",  # 33 emerging tread under comb
    "..MrqkCBmLmLmLmLmLmLmLmLmBCkrmK.",  # 34 handrails begin south bullnose curve
    "..MrqpkBYYYYYmYYYYYmYYYYYBkpqmK.",  # 35 bright yellow comb teeth row 1
    "..MkrqkLYsYsYsYsYsYsYsYsYLkqrMK.",  # 36 yellow comb teeth + newel curve
    "..MLkrkGMLmLmLmLmLmLmLmLMGkrkMK.",  # 37 green boarding LEDs + comb plate
    "..MBCkkMLmLmLmLmLmLmLmLmLMkkCBK.",  # 38 rounded handrail bullnose front + glass
    "..MBgKKMLmLmLmLmLmLmLmLmLMKKgBK.",  # 39 black handrail tuck-under return
    "..MLMMsMLmLmLmLmLmLmLmLmLMsMMLK.",  # 40 stainless newel base + grooved mat
    "..MLsssMddddddddddddddddddsssLK.",  # 41 comb-plate horizontal panel seam
    "..MWLLLMMLmLmLmLmLmLmLmLMMLLLMK.",  # 42 south boarding comb mat lower half
    "..MmmmmMLmLmLmLmLmLmLmLmLMmmmmK.",  # 43 fine vertical anti-slip comb ribs
    "..MssssMLmLmLmLmLmLmLmLmLMssssK.",  # 44 boarding mat front zone
    "..MWWWWWLLLLLLLLLLLLLLLLLLWWWLK.",  # 45 stainless front threshold bevel highlight
    "..OdddddddddddddddddddddddddddK.",  # 46 threshold base edge
    "...SSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 47 grounded floor shadow
]
ML_ESCALATOR_DOWN_LEGEND["O"] = ("steel", 2)


# =============================================================================
# 5. jp-in-ml-escalator-up (32x64, w=2, h=4)
# Mall ascending escalator (moving UP northward into upper-floor landing):
# - Pure 3/4 orthographic parallel vertical balustrades (x=2..29, ZERO trapezoid!)
# - North upper-floor landing deck & exit comb plate (y=2..11) where steps crest
#   into the upper floor slab, flanked by curved upper handrail returns
# - 7 crisp ascending 3/4 steps (y=12..49, x=7..24): EVERY step clearly displays
#   BOTH its horizontal grooved silver tread top (3px) + bright yellow safety
#   nosing/side border + dark grooved vertical front steel riser (2~3px),
#   getting progressively brighter as it climbs toward upper-floor lighting!
# - Prominent rounded black-rubber handrail bullnose loops at south boarding end
#   (y=48..59) + yellow comb teeth + brushed silver boarding comb mat (y=51..62)
# =============================================================================
ML_ESCALATOR_UP_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("steel", 2),      # #484a58 outer steel outline
    "K": ("kuro", 0),       # #14121f black rubber handrail core & riser shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Black rubber moving handrail
    "k": ("kuro", 1),       # #201e30 dark rubber handrail body
    "p": ("kuro", 2),       # #2f2e42 mid rubber handrail
    "q": ("kuro", 4),       # #575a6c rubber handrail top-left ridge highlight
    "r": ("kuro", 5),       # #727685 bright rubber curve catchlight
    # Brushed stainless treads, risers, comb plates & upper floor trim
    "W": ("coolwhite", 5),  # #eef2f2 bright chrome highlight
    "L": ("steel", 6),      # #cdd2d0 bright silver upper tread / comb rib
    "M": ("steel", 5),      # #a8aeb0 lit silver tread rib
    "m": ("steel", 4),      # #848a92 mid silver tread groove
    "s": ("steel", 3),      # #646874 lower tread / stainless frame shade
    "d": ("steel", 2),      # #484a58 vertical step riser groove highlight
    "x": ("steel", 1),      # #30303f dark vertical step riser face
    "c": ("concrete", 5),   # #cdc8ba upper-floor slab trim
    "v": ("concrete", 3),   # #908a94 upper-floor slab edge shade
    # Tempered glass side balustrades
    "C": ("glass", 6),      # #c4e0e4 bright glass diagonal specular glint
    "B": ("glass", 5),      # #86b8c8 lit cyan tempered glass
    "g": ("glass", 4),      # #5490a8 mid cyan tempered glass
    "t": ("glass", 3),      # #346a86 lower glass shade
    # Yellow safety borders/comb teeth & green boarding LED
    "Y": ("yellow", 5),     # #f8eca0 bright yellow safety nosing / comb tooth
    "y": ("yellow", 3),     # #d4ac38 mid yellow tread side border
    "z": ("yellow", 2),     # #aa8024 shaded yellow riser tick
    "G": ("green", 4),      # #68bc74 green boarding arrow LED
}

ML_ESCALATOR_UP_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..cccccccccccccccccccccccccccc..",  # 02 upper-floor slab north threshold
    "..cMLMMMWLLLLLLLLLLLLLLWMMMMLcK.",  # 03 upper newel plinths + upper comb plate
    "..vMBgKMLmLmLmLmLmLmLmLMMKgBMvK.",  # 04 upper black handrail return loop base
    "..OMBCkMLmLmLmLmLmLmLmLMMkCBMsK.",  # 05 curved upper glass end + handrail loop
    "..OMkrqMLmLmLmLmLmLmLmLMMqrkMsK.",  # 06 upper handrail bullnose crest
    "..OMrrqMddddddddddddddddMqrrMsK.",  # 07 upper handrail crest highlight + seam
    "..OMqpkBLmLmLmLmLmLmLmLmBkpqMsK.",  # 08 upper comb threshold
    "..OMqpkBYYYYmYYYYYYmYYYYBkpqMsK.",  # 09 upper yellow exit comb strip
    "..OMqpkBYYYYYYYYYYYYYYYYBkpqMsK.",  # 10 top crest yellow safety nosing
    "..OMqpkBxdxdxdxdxdxdxdxdBkpqMsK.",  # 11 top vertical riser face (dark grooved)
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 12 riser shadow base
    "..OMqpkCyLmLmLmLmLmLmLmyCkpqMsK.",  # 13 Step 7 (highest) bright tread top
    "..OMqpkCyLmLmLmLmLmLmLmyCkpqMsK.",  # 14 Step 7 grooved tread top
    "..OMqpkBYYYYYYYYYYYYYYYYBkpqMsK.",  # 15 Step 7 bright yellow front nosing
    "..OMqpkBxdxdxdxdxdxdxdxdBkpqMsK.",  # 16 Step 7 vertical steel riser
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 17 Step 7 riser base shadow
    "..OMqpkByLmLmLmLmLmLmLmyBkpqMsK.",  # 18 Step 6 grooved tread top
    "..OMqpkByLmLmLmLmLmLmLmyBkpqMsK.",  # 19 Step 6 grooved tread top
    "..OMqpkBYYYYYYYYYYYYYYYYBkpqMsK.",  # 20 Step 6 yellow front nosing
    "..OMqpkBxdxdxdxdxdxdxdxdBkpqMsK.",  # 21 Step 6 vertical steel riser
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 22 Step 6 riser base shadow
    "..OMqpkByMmMmMmMmMmMmMmyBkpqMsK.",  # 23 Step 5 grooved tread top
    "..OMqpkByMmMmMmMmMmMmMmyBkpqMsK.",  # 24 Step 5 grooved tread top
    "..OMqpkCYYYYYYYYYYYYYYYYCkpqMsK.",  # 25 Step 5 yellow front nosing + glass glint
    "..OMqpkCxdxdxdxdxdxdxdxdCkpqMsK.",  # 26 Step 5 vertical steel riser
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 27 Step 5 riser base shadow
    "..OMqpkByMmMmMmMmMmMmMmyBkpqMsK.",  # 28 Step 4 grooved tread top
    "..OMqpkgyMmMmMmMmMmMmMmygkpqMsK.",  # 29 Step 4 grooved tread top
    "..OMqpkgYYYYYYYYYYYYYYYYgkpqMsK.",  # 30 Step 4 yellow front nosing
    "..OMqpkgxdxdxdxdxdxdxdxdgkpqMsK.",  # 31 Step 4 vertical steel riser
    "..OMqpkgxKxKxKxKxKxKxKxKgkpqMsK.",  # 32 Step 4 riser base shadow
    "..OMqpkgymsmsmsmsmsmsmsygkpqMsK.",  # 33 Step 3 grooved tread top
    "..OMqpkgymsmsmsmsmsmsmsygkpqMsK.",  # 34 Step 3 grooved tread top
    "..OMqpkBYYYYYYYYYYYYYYYYBkpqMsK.",  # 35 Step 3 yellow front nosing
    "..OMqpkBxdxdxdxdxdxdxdxdBkpqMsK.",  # 36 Step 3 vertical steel riser
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 37 Step 3 riser base shadow
    "..OMqpkCymsmsmsmsmsmsmsyCkpqMsK.",  # 38 Step 2 grooved tread top + glass glint
    "..OMqpkCymsmsmsmsmsmsmsyCkpqMsK.",  # 39 Step 2 grooved tread top
    "..OMqpkByYYYYYYYYYYYYYYyBkpqMsK.",  # 40 Step 2 yellow front nosing
    "..OMqpkBxdxdxdxdxdxdxdxdBkpqMsK.",  # 41 Step 2 vertical steel riser
    "..OMqpkBxKxKxKxKxKxKxKxKBkpqMsK.",  # 42 Step 2 riser base shadow
    "..OMqpkgymsmsmsmsmsmsmsygkpqMsK.",  # 43 Step 1 (lowest) grooved tread top
    "..OMqpkgymsmsmsmsmsmsmsygkpqMsK.",  # 44 Step 1 grooved tread top
    "..OMqpkgyYYYYYYYYYYYYYYygkpqMsK.",  # 45 Step 1 yellow front nosing
    "..OMqpktxdxdxdxdxdxdxdxdtkpqMsK.",  # 46 Step 1 emerging lower riser
    "..OMrqktxKxKxKxKxKxKxKxKtkqrMsK.",  # 47 handrails swell into lower bullnose loop
    "..OMrrqkBymsmsmsmsmsmsmyBkrrMsK.",  # 48 rounded rubber handrail bullnose top
    "..OMkrqkBYYYYYYYYYYYYYYYBkqrMsK.",  # 49 lower yellow comb teeth row 1
    "..OMKkrkLYsYsYsYsYsYsYsYLkrkMsK.",  # 50 lower yellow comb teeth row 2
    "..OMBCkkGMLmLmLmLmLmLmLMGkkCBMK.",  # 51 curved glass end + green boarding LEDs
    "..OMBgKKMLmLmLmLmLmLmLmLMKKgBMK.",  # 52 black rubber loop tucking underneath
    "..OMBtKKMLmLmLmLmLmLmLmLMKKtBMK.",  # 53 lower loop return shadow
    "..OMLMMsMLmLmLmLmLmLmLmLMsMMLsK.",  # 54 stainless newel plinth + comb mat
    "..OMLsssMddddddddddddddddsssLsK.",  # 55 comb-plate horizontal joint seam
    "..OMWLLLMMLmLmLmLmLmLmLMMLLLMsK.",  # 56 lower-floor silver boarding comb mat
    "..OMmmmmMLmLmLmLmLmLmLmLMmmmmsK.",  # 57 fine vertical comb grooves
    "..OMmmmmMLmLmLmLmLmLmLmLMmmmmsK.",  # 58 fine vertical comb grooves
    "..OMssssMLmLmLmLmLmLmLmLMsssssK.",  # 59 boarding mat front edge zone
    "..OMWWWWWLLLLLLLLLLLLLLLLWWWLmK.",  # 60 bright stainless front threshold bevel
    "..OssssssssssssssssssssssssssdK.",  # 61 threshold vertical lip
    "..OKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 62 grounded base edge
    "...SSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 63 grounded floor cast shadow
]


# =============================================================================
# 6. jp-in-ml-shopfront-clothes (48x48, w=3, h=3)
# Clothing boutique mall shopfront showcase window (3x1 wall module):
# - 6px deep Class A white architectural top deck (y=1..6) + 1px bright lip (y=7)
#   + 1px cornice shadow (y=8)
# - Illuminated rose-pink fascia lightbox sign (y=9..15, strictly NO letters!)
# - Large tempered-glass showcase window (y=17..39) with warm boutique lighting,
#   3/4 oak display stage floor, THREE headless/armless dressed mannequin torsos
#   (coral blazer, sky-blue dress with white collar, pastel-pink cardigan) on
#   slim pole stands + chrome garment rack bar on right with 4 hanging outfits,
#   and subtle diagonal window-glass reflection streaks
# - Polished sill & 3-bay architectural dado knee-wall (y=40..46) + shadow (y=47)
# =============================================================================
ML_SHOPFRONT_CLOTHES_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("white", 0),      # #6e6a84 soft architectural top-left outline
    "K": ("kuro", 1),       # #201e30 crisp dark bottom-right outline & skirt hem
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Architectural white frame, top deck & dado panels
    "W": ("white", 6),      # #fcfaf4 specular cornice / glass glint / white collar
    "w": ("white", 5),      # #f2eeea lit white pilaster & top deck
    "v": ("white", 4),      # #e4e0e2 mid white architectural top & dado
    "u": ("white", 2),      # #b4b0be recessed dado panel / top seam
    "a": ("white", 1),      # #9490a4 cornice shadow / kickbase trim
    "d": ("steel", 1),      # #30303f dark mall kickplate & window gasket
    # Illuminated pink sign box (strictly NO text/letters!)
    "Q": ("pink", 5),       # #f4c8cc bright glowing pink acrylic highlight
    "P": ("pink", 4),       # #e09aa8 lit pastel pink lightbox
    "p": ("pink", 3),       # #c47088 mid rose pink lightbox / cardigan
    "q": ("pink", 2),       # #984c6a deep rose pink sign bevel / cardigan shade
    # Boutique interior backdrop, warm spotlights & oak stage floor
    "i": ("stone", 1),      # #4a3a52 warm boutique backwall shadow
    "j": ("stone", 2),      # #6d6363 lit boutique backwall under spotlights
    "h": ("kinari", 2),     # #b8a49e spotlight cone core on backwall
    "F": ("floorwood", 5),  # #dcb070 lit oak boutique window stage floor
    "f": ("floorwood", 4),  # #c48a48 mid oak stage floor
    "c": ("floorwood", 2),  # #804818 oak stage front edge
    # Mannequin torsos (headless/armless!), outfits & chrome garment rail
    "E": ("cream", 5),      # #f2e8c4 ivory mannequin neck cap & cream blouse
    "e": ("cream", 3),      # #cdbd92 brass stand pole / trench trim
    "R": ("red", 5),        # #ee9a6a coral blazer highlight
    "r": ("red", 3),        # #b84434 coral-red tailored jacket
    "z": ("red", 2),        # #8e2a30 shaded coral jacket
    "B": ("blue", 5),       # #a0c0e0 sky-blue blouse highlight
    "b": ("blue", 3),       # #4470b0 mid blue boutique dress
    "n": ("navy", 2),       # #262e6c pleated navy skirt / hanging navy coat
    "N": ("navy", 3),       # #3a468c lit navy pleat
    "T": ("teal", 4),       # #6cbca0 mint shirt / hanging mint cardigan
    "t": ("teal", 2),       # #20706c shaded mint garment
    "Y": ("yellow", 4),     # #ecd060 waist belt accent / hanging yellow coat
    "y": ("yellow", 2),     # #aa8024 shaded yellow coat sleeve
    "L": ("steel", 6),      # #cdd2d0 chrome garment bar & glass reflection
    "M": ("steel", 4),      # #848a92 chrome rack upright / stand base
    "C": ("glass", 6),      # #c4e0e4 window glass diagonal sheen
}

ML_SHOPFRONT_CLOTHES_ROWS = [
    "................................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 top outline
    ".OWwwwwwwwwwwwwuwwwwwwwwwwwwwwuwwwwwwwwwwwwwwwK.",  # 02 6px 3/4 top plane (1/6)
    ".OWwvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 03 6px 3/4 top plane (2/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 04 6px 3/4 top plane (3/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvvK.",  # 05 6px 3/4 top plane (4/6)
    ".OvvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvuK.",  # 06 6px 3/4 top plane (5/6)
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWvK.",  # 07 1px bright cornice front lip
    ".OaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaauK.",  # 08 1px cornice shadow
    ".OwuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuwK.",  # 09 pink lightbox aluminum frame top
    ".OwuQQQQQQQQQQQQQQPPPPPPPPPPPPPPPPPPPPPPPPPPuwK.",  # 10 pink lightbox glow (NO text!)
    ".OwuQPPPPPPPPPPPPPPPPPPPPPPPPPPPPpppppppppppuwK.",  # 11 smooth backlit pink acrylic
    ".OwuQPQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQppppuwK.",  # 12 subtle inner decorative rule (no letters)
    ".OwuPPPPPPPPPPPPPPPPppppppppppppppppppppqqqquwK.",  # 13 lower pink acrylic gradient
    ".OwuppppppppppppppppqqqqqqqqqqqqqqqqqqqqqqqquwK.",  # 14 deep rose bottom bevel
    ".OwuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuwK.",  # 15 lightbox aluminum bottom frame
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 16 deep soffit shadow over glass
    ".OwdhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhdK.",  # 17 warm continuous ceiling valance light
    ".OwdiiCjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjiidK.",  # 18 glass glint + smooth lit upper wall
    ".OwdiCiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiidK.",  # 19 clean dark-stone wall (NO blobs over necks!)
    ".OwdCiiiiiiiiiiiiiEEiiiiiiiiiiiiiiiiiLLLLLLMMdK.",  # 20 torso 2 neck knob + chrome rack bar
    ".OwdiiiiEEiiiiiiWWBBWWiiiiiiEEiiiiiiiLMLMLMLMdK.",  # 21 torso 1 & 3 neck knobs (no heads!) + hangers
    ".OwdiiRRERrriiiiWBBBBWiiiiiPPTTppiiiiYYTTWWNNdK.",  # 22 shoulders (no arms!) + 4 hung outfits
    ".OwdiiRrEErriiiiBBBBBBiiiiiPpTTppiiiiYyTtWwNndK.",  # 23 coral blazer | blue bodice | pink cardigan
    ".OwdiiRrrzrriiiibbBBbbiiiiippTTqpiiiiYyTtWwNndK.",  # 24 tailored lapels & draped sleeves on rack
    ".OwdiiirEEriiiiiYYYYYYiiiiiiqpqqiiiiiYyTtWwNndK.",  # 25 waistlines & yellow ribbon belt
    ".OwdiiereereiiiNNbNNbNNiiiiipTTpiiiiiYyTtWwNndK.",  # 26 blazer peplum | pleated skirt | cardigan
    ".OwdiirrzrzziiiNnnNNnnNiiiiipqqqiiiiiYyTtiiNndK.",  # 27 white shirt ends higher on rack
    ".OwdiiKKKKKKiiiNnnNNnnNiiiiiKKKKiiiiiyyttiiNndK.",  # 28 mint cardigan & blazer hems
    ".OwdiiiKKKKiiiiNnnNNnnNiiiiiKKKKiiiiiyyiiiiMdK."[:0] + ".OwdiiiKKKKiiiiNnnNNnnNiiiiiKKKKiiiiiyyiiiiiMdK.",  # 29 yellow long coat hem + chrome upright
    ".OwdiiiieiiiiiiinnnnnnniiiiiieiiiiiiiiiiiiiiMdK.",  # 30 slim brass/chrome mannequin poles
    ".OwdiiiieiiiiiiiiiiMiiiiiiiiieiiiiiiiiiiiiiiMdK.",  # 31 mannequin poles
    ".OwdiiiieiiiiiiiiiiMiiiiiiiiieiiiiiiiiiiiiCCMdK.",  # 32 poles + lower-right glass reflection
    ".OwdiiiieiiiiiiiiWWWWWiiiiiiieiiiiiiiiiiiCCiMdK.",  # 33 center mannequin round display podium
    ".OwdiiiieiiiiiiiwvvvvvwiiiiiieiiiiiiiiiiCCiiMdK.",  # 34 podium front + glass reflection
    ".OwdFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFdK.",  # 35 3/4 oak boutique stage floor back
    ".OwdFFeeeFFFFFFFFvvvvvFFFFFFeeeFFFFFFFFFFMMMFFK.".replace("FFK", "FdK"),  # 36 round stand bases on oak stage
    ".OwdffffffffffffffffffffffffffffffffffffffCffdK.",  # 37 3/4 oak stage floor mid
    ".OwdcccccccccccccccccccccccccccccccccccccccccCK.".replace("cCK", "cdK"),  # 38 oak stage front edge
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 39 bottom aluminum window frame
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwK.",  # 40 projecting white window sill
    ".OwvvvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 41 3-bay architectural dado wall
    ".OwvuuuuuuuuuuuvuvuuuuuuuuuuuvuvuuuuuuuuuuuuvwK.",  # 42 recessed dado panel top
    ".OwvuvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 43 dado panel face
    ".OwvuuuuuuuuuuuvuvuuuuuuuuuuuvuvuuuuuuuuuuuuvuK.",  # 44 dado panel bottom
    ".OwadaddddddddddddddddddddddddddddddddddddddauK.",  # 45 recessed dark mall kickplate
    ".OaddddddddddddddddddddddddddddddddddddddddddKK.",  # 46 base edge
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 47 grounded floor shadow
]


# =============================================================================
# 7. jp-in-ml-shopfront-goods (48x48, w=3, h=3)
# Zakka / lifestyle goods store mall shopfront showcase window (3x1 wall module):
# - Cohesive 6px deep Class A architectural top deck (y=1..6) + 1px bright lip
#   (y=7) + 1px cornice shadow (y=8)
# - Illuminated botanical emerald/sage green fascia lightbox sign (y=9..15,
#   framed in warm cedar trim, strictly NO text/letters!)
# - Large glass display window (y=17..39) revealing THREE full-width cedar wood
#   shelves densely packed with colorful mugs, teapots, potted succulents,
#   rainbow stationery binders, pen cups, pastel gift boxes, cushions & baskets
# - Warm cream/stone architectural sill & dado base (y=40..46) + shadow (y=47)
# =============================================================================
ML_SHOPFRONT_GOODS_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("stone", 2),      # #6d6363 warm stone top-left outline
    "K": ("kuro", 1),       # #201e30 crisp dark bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Warm white/cream mall pilasters, 6px top deck & lower dado
    "W": ("white", 6),      # #fcfaf4 specular highlight & glass glint
    "w": ("cream", 6),      # #faf3dc bright warm cream architectural trim
    "v": ("cream", 5),      # #f2e8c4 mid-light cream top deck & dado
    "u": ("cream", 3),      # #cdbd92 recessed cream seam / dado groove
    "a": ("cream", 1),      # #857466 cornice shadow & dado trim
    "d": ("steel", 1),      # #30303f dark window gasket & kickplate
    # Illuminated green sign box (strictly NO text/letters!)
    "J": ("midori", 7),     # #d0dcb8 soft pale sage-green lightbox top glow
    "H": ("green", 5),      # #a0dca0 bright green acrylic glow
    "G": ("green", 4),      # #68bc74 lit emerald-green sign box
    "g": ("green", 3),      # #3c9858 mid emerald-green sign box
    "e": ("green", 2),      # #247048 deep forest-green sign bottom bevel
    # Interior wooden backdrop & 3 cedar shelves
    "D": ("darkwood", 1),   # #22141c deep shelf shadow
    "i": ("wood", 2),       # #4a2e2c warm wooden display backdrop
    "C": ("cedar", 6),      # #e6c898 bright cedar shelf lip & sign frame
    "c": ("cedar", 4),      # #b88e5c mid cedar wood frame / kraft box
    "m": ("cedar", 2),      # #7a543e dark cedar wood shadow
    # Packed zakka merchandise (cups, boxes, stationery, cushions, baskets)
    "R": ("red", 5),        # #ee9a6a coral mug / box highlight
    "r": ("red", 3),        # #b84434 coral-red mug / binder
    "T": ("teal", 5),       # #a4dcc0 mint-teal cup / cushion highlight
    "t": ("teal", 3),       # #3c9888 mid teal cup / cushion
    "Y": ("yellow", 5),     # #f8eca0 sunny yellow highlight
    "y": ("yellow", 3),     # #d4ac38 mustard yellow mug / clock / cushion
    "z": ("yellow", 2),     # #aa8024 shaded mustard yellow cushion edge
    "E": ("cream", 4),      # #e4d6a8 warm cream canister / box highlight
    "B": ("blue", 5),       # #a0c0e0 sky blue box / binder highlight
    "b": ("blue", 3),       # #4470b0 mid blue box / binder
    "n": ("navy", 2),       # #262e6c deep navy box / binder shade
    "P": ("pink", 5),       # #f4c8cc pastel pink box / cushion highlight
    "p": ("pink", 3),       # #c47088 rose pink box / cushion
    "F": ("foliage", 5),    # #73b83e potted succulent sprout
    "h": ("straw", 4),      # #cabe7c woven rattan basket highlight
    "j": ("straw", 2),      # #857644 woven rattan basket midweave
    "Z": ("glass", 6),      # #c4e0e4 window glass diagonal reflection
}

ML_SHOPFRONT_GOODS_ROWS = [
    "................................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 top outline
    ".OWwwwwwwwwwwwwuwwwwwwwwwwwwwwuwwwwwwwwwwwwwwwK.",  # 02 6px 3/4 top plane (1/6)
    ".OWwvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 03 6px 3/4 top plane (2/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 04 6px 3/4 top plane (3/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvvK.",  # 05 6px 3/4 top plane (4/6)
    ".OvvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvuK.",  # 06 6px 3/4 top plane (5/6)
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWvK.",  # 07 1px bright cornice front lip
    ".OaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaauK.",  # 08 1px cornice shadow
    ".OwCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCwK.",  # 09 cedar-framed green sign box top
    ".OwCJJJJJJJJJJJJHHHHHHHHHHHHHHHHHHHHHHHHHHHHcwK.",  # 10 green lightbox glow (NO text!)
    ".OwCHHHHHHHHHHHHGGGGGGGGGGGGGGGGGGGGGGGGGGGGcwK.",  # 11 smooth luminous green acrylic
    ".OwCHJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJJGGGGGcwK.",  # 12 clean geometric highlight rule (no letters)
    ".OwCGGGGGGGGGGGGGGGGggggggggggggggggggggggggcwK.",  # 13 mid-to-deep emerald gradient
    ".OwCggggggggggggggggeeeeeeeeeeeeeeeeeeeeeeeeewK.".replace("ewK", "cwK"),  # 14 bottom green bevel
    ".OwccccccccccccccccccccccccccccccccccccccccccwK.",  # 15 cedar sign frame bottom
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 16 soffit shadow over showcase glass
    ".OwdDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDdK.",  # 17 window top inner shadow
    ".OwdiiZiiiiFFiiiiiiPPWPPiiiiiiiiiBBWBBiiiiiFFdK.",  # 18 glass glint + plants + ribbon gift boxes
    ".OwdiZiiWWiFFiWWiiippWppiiWWiTTiibbWbbiiYYiFFdK.",  # 19 tier 1: mugs, plants, gift boxes, bowls
    ".OwdZiiiRriRRiTtiEEppWppiBbiTttibnnWnniiYyirrdk.".replace("dk.", "dK."),  # 20 colorful ceramic mugs & canisters
    ".OwdiiiirriccietivvccccciBbitttivvvccciiYyiRRdK.",  # 21 mug bases & stacked kraft boxes
    ".OwdiiiirriccietivvccccciBbitttivvvccciiyyirrdK.",  # 22 tier 1 items resting on shelf 1
    ".OwdCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCK.".replace("CCK", "CdK"),  # 23 cedar shelf plank 1 bright front
    ".OwdDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDdK.",  # 24 under-shelf 1 shadow
    ".OwdiiRrYyGgBbPpiiRTYiiiwwwwwwiiYYYYiiPpBbGgidK.",  # 25 tier 2: rainbow binders + pen cup + clock
    ".OwdiirryyggbbppiihjhiiiccwccciiYWWYiippbbggidK.",  # 26 binders + pen holder + drawer + round jar
    ".OwdiivvyyvvbbvviihjhiiiwwwwwwiiYWyYiivvbbvvidK.",  # 27 spine bands + organizer boxes
    ".OwdiirryyggbbppiihjhiiiccwccciiYYYYiippbbggidK.",  # 28 dense stationery row
    ".OwdiirnynggbnpniijjjiiicccccciicccciipnbnggidK.",  # 29 tier 2 items resting on shelf 2
    ".OwdCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCdK." + "" if False else ".OwdCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCcdK.",  # 30 cedar shelf plank 2 bright front
    ".OwdDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDdK.",  # 31 under-shelf 2 shadow
    ".OwdiiPPPpiTTTtihhhhhhiYYYYyiBBBBBihhhhhhPPPWdK.",  # 32 tier 3: cushions + rattan baskets + crates
    ".OwdiiPpppiTtttiijhjhjiYyyyziBbbbbijhjhjhPppZdK.",  # 33 tufted cushions & woven basket texture
    ".OwdiipWppitWttiihjhjhiyyWyziBbWbbihjhjhippZpdK.",  # 34 cushion buttons + crate handles + glass glint
    ".OwdiippppittttiijhjhjiyyyyzibbbbbijhjhjhpZppdK.",  # 35 lower cushion & basket volume
    ".OwdiippppittttiiijjjiiyyyyzinnnnniijjjjZppppdK.",  # 36 resting on bottom window deck
    ".OwdCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCCZCCCCcdK.",  # 37 3/4 bottom cedar display deck
    ".OwdmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmdK.",  # 38 cedar deck front apron
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 39 bottom window frame
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwK.",  # 40 projecting cream window sill
    ".OwvvvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 41 3-bay cream architectural dado
    ".OwvuuuuuuuuuuuvuvuuuuuuuuuuuvuvuuuuuuuuuuuuvwK.",  # 42 recessed dado panel top
    ".OwvuvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 43 dado panel face
    ".OwvuuuuuuuuuuuvuvuuuuuuuuuuuvuvuuuuuuuuuuuuvuK.",  # 44 dado panel bottom
    ".OwaadddddddddddddddddddddddddddddddddddddddauK.",  # 45 dark mall kickplate
    ".OaddddddddddddddddddddddddddddddddddddddddddKK.",  # 46 base edge
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 47 grounded floor shadow
]


# =============================================================================
# 8. jp-in-ml-shopfront-tech (48x48, w=3, h=3)
# Electronics store mall shopfront showcase window (3x1 wall module):
# - Cohesive 6px deep Class A cool-white/metallic architectural top deck (y=1..6)
#   + 1px bright aluminum lip (y=7) + 1px shadow (y=8)
# - Illuminated electric navy-blue fascia lightbox sign (y=9..15, strictly NO
#   text/letters!)
# - Large glass display window (y=17..39):
#   * Upper shelf (y=19..29): THREE switched-on widescreen TVs with glowing blue
#     screens (smooth diagonal cyan-blue sheen, strictly NO pictures or text!)
#   * Lower angled white/silver demo counter (y=31..38): neat row of 7 glowing
#     smartphones & tablets on tilted display stands!
# - Brushed metallic/cool-white dado base (y=40..46) + grounded shadow (y=47)
# =============================================================================
ML_SHOPFRONT_TECH_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("coolwhite", 0),  # #5c6480 cool architectural top-left outline
    "K": ("kuro", 0),       # #14121f crisp TV bezel, tablet bezel & bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Cool-white & brushed steel architectural frame, 6px top & dado
    "W": ("coolwhite", 5),  # #eef2f2 bright specular lip / demo table highlight
    "w": ("coolwhite", 4),  # #dde2e8 lit cool-white pilaster & top plane
    "v": ("coolwhite", 3),  # #c4cad6 mid cool-white top plane & dado
    "u": ("coolwhite", 2),  # #a4acbe dado recess / panel joint
    "a": ("coolwhite", 1),  # #8088a0 cornice shadow
    "L": ("steel", 6),      # #cdd2d0 bright aluminum trim / V-stands
    "M": ("steel", 4),      # #848a92 mid brushed steel frame
    "s": ("steel", 2),      # #484a58 dark steel frame
    "d": ("steel", 1),      # #30303f dark kickplate & window gasket
    # Illuminated navy-blue sign box (strictly NO text/letters!)
    "N": ("navy", 5),       # #8690c4 bright electric navy-indigo glow
    "H": ("navy", 4),       # #5a68a8 lit navy acrylic
    "h": ("navy", 3),       # #3a468c mid navy sign box
    "n": ("navy", 2),       # #262e6c deep navy sign box
    "m": ("navy", 1),       # #181c4c dark navy sign bottom bevel
    # Dark showroom interior + 3 blue-screen TVs + phone/tablet row
    "k": ("kuro", 1),       # #201e30 dark electronics showroom backwall
    "p": ("kuro", 2),       # #2f2e42 showroom spotlight falloff
    "C": ("glass", 6),      # #c4e0e4 bright cyan-blue screen sheen & glass glint
    "B": ("blue", 5),       # #a0c0e0 bright blue screen glow
    "b": ("blue", 4),       # #6c98cc mid-bright blue screen
    "g": ("blue", 3),       # #4470b0 rich blue screen
    "e": ("blue", 2),       # #2c4c90 deep blue screen corner
    "T": ("teal", 4),       # #6cbca0 cyan-teal tablet/phone screen glow
    "R": ("red", 3),        # #b84434 tiny TV power LED dot
}

ML_SHOPFRONT_TECH_ROWS = [
    "................................................",  # 00
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 01 top outline
    ".OWwwwwwwwwwwwwuwwwwwwwwwwwwwwuwwwwwwwwwwwwwwwK.",  # 02 6px 3/4 top plane (1/6)
    ".OWwvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 03 6px 3/4 top plane (2/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 04 6px 3/4 top plane (3/6)
    ".OwvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvvK.",  # 05 6px 3/4 top plane (4/6)
    ".OvvvvvvvvvvvvvuvvvvvvvvvvvvvvuvvvvvvvvvvvvvvuK.",  # 06 6px 3/4 top plane (5/6)
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWvK.",  # 07 1px bright cornice lip
    ".OaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaauK.",  # 08 1px cornice shadow
    ".OwLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLwK.",  # 09 aluminum-framed navy sign top
    ".OwLNNNNNNNNNNNNNHHHHHHHHHHHHHHHHHHHHHHHHHHHMwK.",  # 10 electric navy lightbox (NO text!)
    ".OwLNHHHHHHHHHHHHHHHHHHHHHhhhhhhhhhhhhhhhhhhMwK.",  # 11 smooth backlit navy gradient
    ".OwLNBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBhhhhhMwK.",  # 12 sleek non-text electric blue line
    ".OwLhhhhhhhhhhhhhhhhhnnnnnnnnnnnnnnnnnnnnnnnMwK.",  # 13 deep navy acrylic
    ".OwLnnnnnnnnnnnnnnnnnmmmmmmmmmmmmmmmmmmmmmmmMwK.",  # 14 bottom navy bevel
    ".OwMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMMwK.",  # 15 aluminum sign bottom frame
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 16 soffit shadow over glass
    ".OwdkkkpppppppkkkkkkppppppppkkkkkkpppppppkkkkdK.",  # 17 dark showroom ceiling + LED wash
    ".OwdkkCpppppppkkkkkkppppppppkkkkkkpppppppkkkkdK.",  # 18 upper-left glass reflection glint
    ".OwdkCkkKKKKKKKKKKKkkKKKKKKKKKKKKkkKKKKKKKKKKdK."[:45] + "kdK.",  # fixed cleanly below
]
ML_SHOPFRONT_TECH_ROWS = ML_SHOPFRONT_TECH_ROWS[:18] + [
    ".OwdkkCpppppppkkkkkkppppppppkkkkkkpppppppkkkkdK.",  # 18 upper-left glass reflection glint
    ".OwdkCkKKKKKKKKKKKkkKKKKKKKKKKKKkkKKKKKKKKKKkdK.",  # 19 THREE slim 1px TV top bezels
    ".OwdCkkKCBBbbgggeKkkKCBBBbbgggeKkkKCBBbbgggekdK.",  # 20 3 switched-on blue TVs (NO pics/text!)
    ".OwdkkkKBCBbgggggKkkKBCBBbgggggKkkKBCBbgggggkdK.",  # 21 smooth diagonal blue screen glow
    ".OwdkkkKbbCbgggeeKkkKbbbCbgggeeKkkKbbCbgggeekdK.",  # 22 luminous ambient blue panels
    ".OwdkkkKbggbgggeeKkkKbgggbgggeeKkkKbggbgggeekdK.",  # 23 mid-lower blue screen gradient
    ".OwdkkkKgggggeeeeKkkKggggggeeeeKkkKgggggeeeekdK.",  # 24 deep royal-blue corner glow
    ".OwdkkkKgggggeeeeKkkKggggggeeeeKkkKgggggeeeekdK.",  # 25 lower TV screen area
    ".OwdkkkKKKKKRKKKKKkkKKKKKKRKKKKKkkKKKKKRKKKKkdK.",  # 26 slim bottom bezels + tiny standby LED
    ".OwdkkkkkkLMMMLkkkkkkkkLMMMMLkkkkkkkkLMMMLkkkdK.",  # 27 three sleek silver V-stands
    ".OwdLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLLdK.",  # 28 middle steel/glass TV shelf
    ".OwdkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkdK.",  # 29 shadow below TV shelf
    ".OwdkkKKKKkKKKkKKKKkKKKkKKKKkKKKkKKKKkKKKkkkkdK.",  # 30 tilted tablets (4w) & phones (3w) top bezels
    ".OwdkkKCBKkKTKkKBCKkKCKkKCTKkKBKkKBCKkKTKkkkkdK.",  # 31 glowing phone & tablet screens row 1
    ".OwdWWKbbKkKbKkKggKkKbKkKbbKkKgKkKggKkKbKWWWWdK.",  # 32 screens row 2 + white 3/4 demo table back
    ".OwdWWKKKKwKKKwKKKKwKKKwKKKKwKKKwKKKKwKKKwwCWdK.",  # 33 device bottom bezels on white demo deck
    ".OwdwwwwLLwwLwwwLLwwwLwwwLLwwwLwwwLLwwwLwwCwwdK.",  # 34 silver angled display stand feet + glint
    ".OwdwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwCwwwdK.",  # 35 3/4 white demo counter top plane
    ".OwdvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvvCvvvvdK.",  # 36 demo counter front bevel + glass glint
    ".OwdWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwdK.",  # 37 illuminated LED edge on demo counter
    ".OwdsssssssssssssssssssssssssssssssssssssssssdK.",  # 38 demo counter dark steel base
    ".OwddddddddddddddddddddddddddddddddddddddddddvK.",  # 39 bottom window frame
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwK.",  # 40 projecting cool-white window sill
    ".OwvvvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 41 3-bay tech architectural dado
    ".OwvMMMMMMMMMMMuvuMMMMMMMMMMMuvuMMMMMMMMMMMMvwK.",  # 42 brushed steel dado trim top
    ".OwvuvvvvvvvvvvvuvvvvvvvvvvvvvuvvvvvvvvvvvvvvwK.",  # 43 dado panel face
    ".OwvuuuuuuuuuuuvuvuuuuuuuuuuuvuvuuuuuuuuuuuuvuK.",  # 44 dado panel bottom
    ".OwaadddddddddddddddddddddddddddddddddddddddauK.",  # 45 recessed dark mall kickplate
    ".OaddddddddddddddddddddddddddddddddddddddddddKK.",  # 46 base edge
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 47 grounded floor shadow
]


# =============================================================================
# 9. jp-in-of-desk-chair-n (16x32, w=1, h=2)
# Office swivel mesh chair facing NORTH (placed south of a desk):
# - Seated person faces NORTH; camera looks from south-above (3/4 view):
# - North-peeking navy padded seat edge (y=8..9) + foreshortened left/right
#   black polymer T-armrest pads extending northward (x=2..3, x=12..13, y=10..15)
# - Sculpted REAR of the ergonomic navy mesh backrest (y=10..19): 2px curved
#   polymer top rail + breathable navy mesh panels bisected by the distinctive
#   black polymer rear lumbar Y-frame spine!
# - Pneumatic gas-lift cylinder (y=21..24) + 3/4 depth-offset black 5-star
#   caster leg base with dual-wheel casters (y=24..28) + grounded shadow (y=29)
# =============================================================================
OF_DESK_CHAIR_N_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark polymer outline & caster wheels
    "k": ("kuro", 1),       # #201e30 dark polymer frame / rear Y-spine shade
    "p": ("kuro", 2),       # #2f2e42 mid polymer frame / rear leg
    "q": ("kuro", 3),       # #414257 lit polymer Y-spine / front leg
    "r": ("kuro", 4),       # #575a6c polymer armrest & top rail highlight
    "w": ("kuro", 5),       # #727685 specular polymer top-left catchlight
    "L": ("steel", 5),      # #a8aeb0 chrome gas-piston & caster axle glint
    "s": ("steel", 2),      # #484a58 gas-cylinder shade
    "B": ("blue", 4),       # #6c98cc bright navy-blue seat front highlight
    "N": ("navy", 4),       # #5a68a8 lit navy mesh / seat pad
    "h": ("navy", 3),       # #3a468c mid navy mesh weave
    "n": ("navy", 2),       # #262e6c shaded navy mesh weave
    "m": ("navy", 1),       # #181c4c deep navy mesh shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
}

OF_DESK_CHAIR_N_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "....KKKKKKKK....",  # 07 north-protruding navy seat cushion front edge
    "...KBBNNNNhhK...",  # 08 3px 3/4 navy seat pad peeking ahead of backrest!
    "...KBNNNNhhnK...",  # 09 navy seat pad inner depth
    ".KKKwwrqqqrpKKK.",  # 10 T-armrest tips + curved 2px backrest top rail
    ".KwrKqqqqqqKrpK.",  # 11 3/4 armrest top pads + polymer backrest rim
    ".KrqKBNhqNhKqpK.",  # 12 left/right navy mesh + center rear polymer spine
    ".KpqKNhhqhnKpkK.",  # 13 breathable mesh + rear spine
    ".KkkKnhqqqnKkkK.",  # 14 sculpted horizontal lumbar Y-bar across rear mesh
    "..KkKqqqqqqKkK..",  # 15 armrest lower brackets + lumbar spine hub
    "...KKhnhqnmKK...",  # 16 lower wide backrest mesh & center spine
    "...KKnhmqmnKK...",  # 17 lower backrest mesh
    "....KKpqqpKK....",  # 18 sturdy backrest base frame
    ".....KkkkkK.....",  # 19 under-seat tilt mechanism housing
    "......KLsK......",  # 20 compact chrome pneumatic gas piston
    "......KqsK......",  # 21 lower gas cylinder sleeve
    "...KKpKqpKpKK...",  # 22 2 rear star legs (higher & darker in 3/4 depth)
    "..KpkpKqpKpkpK..",  # 23 connected rear star arms + central hub
    "..KqppKqqKppqK..",  # 24 2 front-side star legs + center-front leg (lit)
    "..KLK..rq..KLK..",  # 25 side dual-wheel casters + center-front leg tip
    "..SSS.KKLK.SSS..",  # 26 front dual-wheel caster + grounded shadow pads
    "......SSSS......",  # 27 center caster grounded shadow
    "................",  # 28
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 10. jp-in-of-desk-chair-s (16x32, w=1, h=2)
# Office swivel mesh chair facing SOUTH (placed north of a desk):
# - Seated person faces SOUTH (toward camera); true 3/4 top-down view:
# - Ergonomic curved navy mesh backrest at north (y=7..14): 2px polymer top rim
#   + wide open breathable navy mesh front weave + subtle horizontal lumbar band
# - Left & right T-armrests (x=2..3, x=12..13, y=13..18) with 3px 3/4 top pads
# - Full 4px deep 3/4 contoured navy padded seat plane (y=15..18) + 1px curved
#   front waterfall edge (y=19) + 1px dark seat pan & tilt lever (y=20)
# - Chrome/black pneumatic gas cylinder (y=21..23) + 3/4 5-star caster base
#   (y=24..28) + grounded shadow (y=28..29)
# =============================================================================
OF_DESK_CHAIR_S_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark polymer outline & caster wheels
    "k": ("kuro", 1),       # #201e30 dark polymer frame / seat pan underside
    "p": ("kuro", 2),       # #2f2e42 mid polymer frame / rear star leg
    "q": ("kuro", 3),       # #414257 lit polymer frame / front star leg
    "r": ("kuro", 4),       # #575a6c polymer top rim & armrest highlight
    "w": ("kuro", 5),       # #727685 specular polymer top-left catchlight
    "L": ("steel", 5),      # #a8aeb0 chrome gas-piston & caster axle glint
    "s": ("steel", 2),      # #484a58 gas-cylinder shade
    "C": ("blue", 5),       # #a0c0e0 bright ergonomic seat thigh highlight
    "B": ("blue", 4),       # #6c98cc lit navy-blue mesh & seat contour
    "N": ("navy", 4),       # #5a68a8 upper-mid navy mesh & cushion
    "h": ("navy", 3),       # #3a468c mid navy mesh & cushion
    "n": ("navy", 2),       # #262e6c shaded navy mesh / seat waterfall lip
    "m": ("navy", 1),       # #181c4c deep rear seat crease / lumbar shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
}

OF_DESK_CHAIR_S_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "...KKKKKKKKKK...",  # 07 wide curved north backrest outer top edge
    "..KwwrqqqqqpkK..",  # 08 2px 3/4 top polymer frame thickness
    "..KqBNNhNhnhpK..",  # 09 open front breathable navy mesh row 1
    "..KqNhBNhNhnkK..",  # 10 breathable mesh checkerboard texture row 2
    "..KqBNhNhNhmkK..",  # 11 breathable mesh texture row 3
    ".KKqnhmnmmnmkKK.",  # 12 subtle lumbar band behind mesh + T-armrest tips
    ".KwrKmmmmmmmmrpK",  # 13 3/4 armrest top pads + backrest-to-seat crease
    ".KrqKCCBNNNhhqpK",  # 14 5px 3/4 contoured navy seat plane (1/5) + armrests
    ".KpqKCCBNNNhhpkK",  # 15 5px 3/4 contoured navy seat plane (2/5)
    ".KkkKBNNhhhhnkkK",  # 16 5px 3/4 contoured navy seat plane (3/5) + arm posts
    "..KkKNNhhhhnnkK.",  # 17 5px 3/4 contoured navy seat plane (4/5)
    "...KKnhhhhnnnK..",  # 18 5px 3/4 contoured navy seat plane (5/5)
    "...KKnnnnnnnnK..",  # 19 1px rounded front waterfall lip of seat cushion
    "....KkkkkkkkqK..",  # 20 dark seat pan underside + height-adjust paddle
    "......KLsK......",  # 21 compact chrome pneumatic gas piston shaft
    "......KqsK......",  # 22 black gas cylinder sleeve
    "...KKpKqpKpKK...",  # 23 2 rear star legs (higher & darker in 3/4 depth)
    "..KpkpKqpKpkpK..",  # 24 connected rear star arms + central column hub
    "..KqppKqqKppqK..",  # 25 2 front-side star legs + center-front leg (lit)
    "..KLK..rq..KLK..",  # 26 side dual-wheel casters + center-front leg tip
    "..SSS.KKLK.SSS..",  # 27 front dual-wheel caster + grounded shadow pads
    "......SSSS......",  # 28 center caster grounded shadow
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


SPRITES = [
    ("jp-in-ml-shelf-goods", (32, 32), ML_SHELF_GOODS_LEGEND, ML_SHELF_GOODS_ROWS),
    ("jp-in-ml-tray-return", (32, 32), ML_TRAY_RETURN_LEGEND, ML_TRAY_RETURN_ROWS),
    ("jp-in-ml-tv-shelf", (32, 32), ML_TV_SHELF_LEGEND, ML_TV_SHELF_ROWS),
    ("jp-in-ml-escalator-down", (32, 48), ML_ESCALATOR_DOWN_LEGEND, ML_ESCALATOR_DOWN_ROWS),
    ("jp-in-ml-escalator-up", (32, 64), ML_ESCALATOR_UP_LEGEND, ML_ESCALATOR_UP_ROWS),
    ("jp-in-ml-shopfront-clothes", (48, 48), ML_SHOPFRONT_CLOTHES_LEGEND, ML_SHOPFRONT_CLOTHES_ROWS),
    ("jp-in-ml-shopfront-goods", (48, 48), ML_SHOPFRONT_GOODS_LEGEND, ML_SHOPFRONT_GOODS_ROWS),
    ("jp-in-ml-shopfront-tech", (48, 48), ML_SHOPFRONT_TECH_LEGEND, ML_SHOPFRONT_TECH_ROWS),
    ("jp-in-of-desk-chair-n", (16, 32), OF_DESK_CHAIR_N_LEGEND, OF_DESK_CHAIR_N_ROWS),
    ("jp-in-of-desk-chair-s", (16, 32), OF_DESK_CHAIR_S_LEGEND, OF_DESK_CHAIR_S_ROWS),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    expected = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    authored_ids = [sid for sid, _, _, _ in SPRITES]
    if set(authored_ids) != set(expected.keys()):
        raise AssertionError(
            f"Spec mismatch: authored={authored_ids}, spec={list(expected.keys())}"
        )

    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sid, sz, legend, rows in SPRITES:
        if expected[sid] != sz:
            raise AssertionError(f"{sid}: size {sz} != spec {expected[sid]}")
        img = render_grid(rows, legend, ramps, sz, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({sz[0]}x{sz[1]})")


if __name__ == "__main__":
    main()
