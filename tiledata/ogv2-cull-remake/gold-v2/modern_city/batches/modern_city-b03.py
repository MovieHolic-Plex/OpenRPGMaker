#!/usr/bin/env python3
"""
Gold-Standard object-gen-v2 Micro-Batch Generator: modern_city-b03 (10 items)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, 0 pure black)
All 10 sprites are hand-authored 16x32 pixel-art grids with true 3/4 orthographic physical depth.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
BATCH_JSON_PATH = ROOT / "tiledata/ogv2-cull-remake/gold-v2/modern_city/batches/modern_city-b03.json"
OUT_DIR = ROOT / "tiledata/ogv2-cull-remake/gold-v2/modern_city/batches/modern_city-b03_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name} {hx}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


def render_grid(
    rows: list[str],
    cmap: dict[str, tuple[str, int] | None],
    ramps: dict[str, list[tuple[int, int, int, int]]],
    expected_size: tuple[int, int] = (16, 32),
) -> Image.Image:
    w, h = expected_size
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} length {len(row)} != {w}: {row!r}"
        for x, ch in enumerate(row):
            assert ch in cmap, f"Unknown token {ch!r} at ({x}, {y})"
            spec = cmap[ch]
            if spec is None:
                px[x, y] = (0, 0, 0, 0)
            else:
                ramp_name, idx = spec
                px[x, y] = ramps[ramp_name][idx]
    return im


# ---------------------------------------------------------------------------
# Shared character palette map (all exact hunter-gate.json ramp entries)
# ---------------------------------------------------------------------------
CMAP: dict[str, tuple[str, int] | None] = {
    ".": None,
    # Grounded shadow & dark ink
    "S": ("ink", 0),      # #0e1724 crisp ground shadow
    "s": ("ink", 1),      # #1e2736 soft inner contact shadow
    # Kuro (matte black polymer / caster wheels / dark hardware)
    "K": ("kuro", 0),     # #0e141e deepest polymer outline
    "k": ("kuro", 1),     # #1a212b dark polymer shadow
    "d": ("kuro", 2),     # #2a313c dark polymer body
    "m": ("kuro", 3),     # #3d4550 mid-dark polymer
    "g": ("kuro", 4),     # #545c67 mid polymer pad
    "G": ("kuro", 5),     # #6f7883 lit polymer pad
    "H": ("kuro", 6),     # #919aa6 polymer specular edge
    # Steel & White (tin can lids, chrome piston, bright label/sign glints)
    "t": ("steel", 1),    # #29333e dark steel edge
    "T": ("steel", 2),    # #424c58 steel shadow / pull-tab crease
    "l": ("steel", 4),    # #808b96 mid silver
    "L": ("steel", 5),    # #a3aeba bright silver lid
    "C": ("steel", 6),    # #c7d2dd chrome highlight
    "w": ("white", 4),    # #dbe2ec soft white label stripe
    "W": ("white", 6),    # #f7faff pure specular / price highlight
    # Red & Maple (crimson tin cans & SALE header/glyphs)
    "R": ("red", 0),      # #3d0e2d deep crimson outline
    "r": ("red", 1),      # #641739 crimson right shadow
    "e": ("red", 2),      # #8c2848 crimson mid
    "E": ("red", 3),      # #b3445c crimson bright front
    "f": ("red", 4),      # #d06b76 crimson specular left
    "M": ("maple", 3),    # #942c30 warm vermilion label accent
    # Orange (golden-yellow tin cans & yellow discount POP sign)
    "O": ("orange", 0),   # #4a2028 deep amber outline
    "o": ("orange", 1),   # #783420 dark amber border
    "a": ("orange", 2),   # #a85420 amber right shade
    "A": ("orange", 3),   # #d07a2c golden mid
    "y": ("orange", 4),   # #e8a448 bright golden yellow
    "Y": ("orange", 5),   # #f6cc7c bright lemon-gold highlight
    "v": ("green", 3),    # #3c9858 tiny corn-can veggie motif dot
    # Cha & Soil (warm honey-oak chairs, pallet deck, armchair legs)
    "0": ("cha", 0),      # #24142a dark wood outline / fork cavity
    "1": ("cha", 1),      # #3d1f30 deep wood shadow
    "2": ("cha", 2),      # #5a2e33 dark wood shade / far legs
    "3": ("cha", 3),      # #77423a mid-dark oak
    "4": ("cha", 4),      # #95593f warm oak mid
    "5": ("cha", 5),      # #b47a4c warm honey oak bright
    "6": ("cha", 6),      # #d0a068 bright oak top plane
    "7": ("cha", 7),      # #e8c890 oak top-left bevel glint
    "u": ("soil", 3),     # #7e5c44 natural woodgrain streak
    "U": ("soil", 4),     # #9c7a5a light woodgrain streak
    # Pink & Brick (rose lounge armchairs — 장밋빛 안락의자)
    "P": ("pink", 0),     # #3c1c38 deep plum-rose outline
    "p": ("pink", 1),     # #6a3050 dark rose shadow
    "q": ("pink", 2),     # #984c6a rich rose mid-dark
    "Q": ("pink", 3),     # #c47088 dusty rose mid-bright
    "z": ("pink", 4),     # #e09aa8 soft rose top plane
    "Z": ("pink", 5),     # #f4c8cc petal rose highlight
    "B": ("brick", 0),    # #2e192b deep rosewood welt outline
    "b": ("brick", 2),    # #64303d tailored piping crease / tuft dimple
    "c": ("brick", 4),    # #9d555f woven rose fabric grain
    "i": ("brick", 5),    # #b7787a warm rose piping highlight
    # Navy & Blue (navy ergonomic swivel office chairs — 남색 회전의자)
    "N": ("navy", 0),     # #0e1030 deep navy outline
    "n": ("navy", 1),     # #181c4c dark navy shadow
    "j": ("navy", 2),     # #262e6c rich navy mid-dark
    "J": ("navy", 3),     # #3a468c navy cushion mid-bright
    "x": ("navy", 4),     # #5a68a8 navy 3/4 top cushion plane
    "X": ("navy", 5),     # #8690c4 navy crown / waterfall highlight
    "h": ("blue", 3),     # #4470b0 sapphire fabric mesh sheen
}


# ---------------------------------------------------------------------------
# 1. mc-in-opus-mart-promo-endcap (16x32)
#    "팔레트 위 빨강·노랑 통조림을 피라미드로 쌓고 노란 할인 팻말을 꽂은 행사 매대."
#    Bright unmistakable golden-yellow POP sign with crisp red % discount mark
#    on a slim side-mounted steel clip wire + zero-pinhole 3-tier 3/4 pyramid
#    of elliptical-lid red & yellow cans + 3/4 honey-oak wooden forklift pallet.
# ---------------------------------------------------------------------------
SPRITE_PROMO_ENDCAP = [
    "................",  # 00
    "...OOOOOOOOOO...",  # 01  Bright yellow POP sign top border
    "..OWYYYYYYYYyO..",  # 02  Unmistakable bright golden-yellow sign top bevel
    "..OYYEyYEyEEEo..",  # 03  Crisp red discount/SALE % motif on yellow board
    "..OYYyEYyEyyyo..",  # 04
    "..OYyEyEYyEEEo..",  # 05
    "..OYyyyyyyyyAo..",  # 06  Yellow sign lower bevel
    "...OOOOooLTao...",  # 07  Sign bottom border + offset steel POP clip wire
    ".........lt.....",  # 08  Slim 2px dark/silver clip wire behind apex can
    "......RLLlt.....",  # 09  Apex Red Can rounded silver lid crown + wire
    ".....RWCLLR.....",  # 10  Apex Red Can 4px 3/4 elliptical pull-tab lid
    ".....RfEwMr.....",  # 11  Apex Red Can cylindrical body + white label band
    ".....RfEEer.....",  # 12  Apex Red Can rich crimson body
    "...OCLTRerRLCO..",  # 13  Mid Tier: L & R Yellow Can elliptical silver lids
    "..OWCLlRCLTLCWO.",  # 14  Mid Tier: 3/4 silver lids (Yellow - Red - Yellow)
    "..OYyAaRWCLRYyAO",  # 15  Mid Tier: L/R yellow cans + center-front red lid
    "..OYwAaRfEwRYwAO",  # 16  Mid Tier: label stripes on all 3 cylindrical cans
    "..tLTaORfEErALTt",  # 17  Back-corner can lids peeking + mid tier bases
    ".OWCLlOORerOWCLO",  # 18  Bottom Tier: outer silver lids on 3/4 pallet
    ".RfEwRCLTRCLTYyA",  # 19  Bottom Tier: Red1 + inner 3/4 lids + Yellow4 (0 gaps!)
    ".RfEErWCLOWCLYwA",  # 20  Bottom Tier: front-center Yellow2 & Red3 silver lids
    ".RfeerYyAOfEwYAa",  # 21  Bottom Tier: 4 distinct alternating red/yellow cans
    ".6RerOYwAOfEErAO",  # 22  3/4 pallet back-left oak corner + 4 cans
    ".75RRRYyAOReer60",  # 23  Honey-oak pallet top deck visible around pyramid
    ".654u5OAaORrr540",  # 24  Front cans resting ON warm honey-oak pallet deck
    ".765654OO0RR5540",  # 25  Pallet front top bevel (clear 3/4 deck plane!)
    ".054k5434k434320",  # 26  Pallet top plank thickness + nail heads
    ".04300134200132S",  # 27  3 oak stringer blocks + 2 dark forklift slots!
    ".03200032100021S",  # 28  Forklift tunnel depth + right cast shadow
    ".02212222122121S",  # 29  Bottom pallet runner board
    "..SSSSSSSSSSSSSS",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 2. mc-in-opus-mci-armchair-e (16x32)
#    "옆모습 장밋빛 안락의자 - 오른쪽(동쪽) 탁자를 본다."
#    True 3/4 depth: backrest top crown + far North armrest + 5px plush rose
#    seat top plane + near South rolled armrest + depth-staggered oak feet.
# ---------------------------------------------------------------------------
SPRITE_ARMCHAIR_E = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "..PPPP..........",  # 08  Backrest crown outline
    ".PZZzzP.........",  # 09  3/4 top surface of plush rose backrest (row 1)
    ".PZzizP.........",  # 10  3/4 top surface of backrest (row 2)
    ".PbiQzqP........",  # 11  3/4 top welt + reclined inner East cushion
    ".PQqQzzPPPPPP...",  # 12  Far (North) rolled armrest top outline
    ".PQqQbzzzzzzqP..",  # 13  Far armrest 3/4 top surface (2px deep)
    ".PQqczbQQQQczP..",  # 14  Tufted backrest dimple + far armrest inner roll
    ".PQqQzzbbbbbbqP.",  # 15  Crease between far armrest & deep plush seat
    ".PQqQzzzzzzzzzP.",  # 16  5px 3/4 SEAT TOP PLANE (row 1 - bright rose)
    ".PQqczzQczQzzzqP",  # 17  5px 3/4 SEAT TOP PLANE (row 2 - woven texture)
    ".PQqbbbbbbbbzzqP",  # 18  Near (South) rolled armrest top piping + seat nose
    ".PZZzzzzzzzZzzqP",  # 19  Near armrest 3/4 bright top roll + East seat nose
    ".PzzzzzzzzQZbqqP",  # 20  Near armrest 3/4 top roll (row 2) + front piping
    ".PQQQQQQQQqpbQqP",  # 21  Near armrest plump upper side + protruding cushion
    ".PqqcqqcqqqpqQqP",  # 22  Tailored rose side panel + front cushion thickness
    ".PqqqqqqqqqpqqpP",  # 23  Lower upholstered skirt
    ".PpppppppppbpppP",  # 24  Bottom welt crease
    ".PbbbbbbbbbbbbpP",  # 25  Lower frame trim
    "..PPPPPPPPPPPP20",  # 26  Bottom outline + far-front NE oak leg higher (`y=26..27`)!
    "..042Ssssss0421S",  # 27  Near-SW & Near-SE tapered oak legs + far-NE leg tip
    "..042S.....042S.",  # 28  Near oak legs continue 2px lower than far leg
    "..021SSSSSS021SS",  # 29  Oak feet + grounded cast shadow
    "...SSSSSSSSSSSS.",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 3. mc-in-opus-mci-armchair-n (16x32)
#    "등판이 보이는 장밋빛 안락의자 - 위(북쪽) 탁자·TV 를 본다."
#    True 3/4 depth: 4px plush backrest 3/4 top crown + flanking North-jutting
#    rolled armrests with 4px top caps & peeking seat piping + tailored rear.
# ---------------------------------------------------------------------------
SPRITE_ARMCHAIR_N = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "...PPPPPPPPPP...",  # 09  Wide plush backrest top outline
    "..PZZZZzzzzzzP..",  # 10  4px 3/4 TOP PLANE of backrest (row 1 - highlight)
    "..PZzzzzzzzzqP..",  # 11  4px 3/4 TOP PLANE of backrest (row 2)
    ".PPziiiiiiiiqPP.",  # 12  4px 3/4 TOP PLANE welt + North armrest tips
    ".PzzbbbbbbbbpzpP",  # 13  Rear crown piping + L/R armrest 3/4 top rolls!
    ".PzzPQQQQQqqPzqP",  # 14  Balanced armrest 3/4 top caps + upper rear panel
    ".PQQPQcQQcqqPqqP",  # 15  Armrest 3/4 top caps + woven rose upholstery
    ".PbiPQQQQqqqPibP",  # 16  Armrest front-south knuckles + vertical seam lines
    ".PQqPQcQQcqqPqqP",  # 17  Tailored rear panel flanked by rolled side arms
    ".PQqPQQQQqqqPqpP",  # 18
    ".PQqPqqcqqpqPqpP",  # 19
    ".PqqPqqqqqpqPqpP",  # 20
    ".PqqPqqqqqppPppP",  # 21
    ".PqpPpppppppPppP",  # 22
    ".PqpbbbbbbbbpppP",  # 23  Lower rear upholstery welt seam
    ".PpppppppppppppP",  # 24  Plush lower skirt
    "..PbbbbbbbbbbbP.",  # 25  Base trim
    "..PPPPPPPPPPPPP.",  # 26  Bottom outline
    "..042SsssssS031S",  # 27  Left & right dark-oak rear legs + under-shadow
    "..042S......031S",  # 28  Oak legs
    "..021SSSSSSS021S",  # 29  Grounded feet + floor shadow
    "...SSSSSSSSSSSSS",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 4. mc-in-opus-mci-armchair-w (16x32)
#    "옆모습 장밋빛 안락의자 - 왼쪽(서쪽) 탁자를 본다."
#    Re-lit for true TOP-LEFT light source (never horizontally flipped!).
# ---------------------------------------------------------------------------
SPRITE_ARMCHAIR_W = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "..........PPPP..",  # 08  Backrest crown outline on East
    ".........PZZzzP.",  # 09  3/4 top surface of plush rose backrest (top-left lit)
    ".........PZzizP.",  # 10  3/4 top surface of backrest
    "........PZzQibP.",  # 11  Reclined inner West-facing cushion + welt
    "...PPPPPPzzQQqP.",  # 12  Far (North) rolled armrest top outline
    "..PZZZZzzzzbQqP.",  # 13  Far armrest 3/4 top surface (lit from top-left)
    "..PzzQQQQbzcqpP.",  # 14  Far armrest inner roll + tufted backrest dimple
    ".PZbbbbbbzzQqpP.",  # 15  Crease between far armrest & deep plush seat
    ".PZZzzzzzzzzqpP.",  # 16  5px 3/4 SEAT TOP PLANE (row 1 - bright West nose)
    "PZzzzQzcQzzcqpP.",  # 17  5px 3/4 SEAT TOP PLANE (row 2 - woven texture)
    "PZZzbbbbbbbbqpP.",  # 18  West seat nose + Near (South) rolled armrest piping
    "PZzzZZzzzzzzzqP.",  # 19  West seat nose + Near armrest 3/4 bright top roll
    "PQqbZzQzzzzzzqP.",  # 20  Front cushion piping + Near armrest 3/4 top roll
    "PQqbpQQQQQQQqqP.",  # 21  Protruding West cushion + Near armrest plump side
    "PQqqpqqcqqcqqpP.",  # 22  Front cushion thickness + tailored rose side panel
    "PqqppqqqqqqqppP.",  # 23  Lower upholstered skirt
    "PppppbppppppppP.",  # 24  Bottom welt crease
    "PpbbbbbbbbbbbbP.",  # 25  Lower frame trim
    "02PPPPPPPPPPPP..",  # 26  Far-front NW oak leg higher (`y=26..27`) + outline!
    "01042Ssssss031S.",  # 27  Far-NW leg tip + Near-SW & Near-SE tapered oak legs
    ".S042S.....031S.",  # 28  Near oak legs continue 2px lower
    "..021SSSSSS021SS",  # 29  Oak feet + bottom-right grounded cast shadow
    "...SSSSSSSSSSSSS",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 5. mc-in-opus-mci-chair-office-e (16x32)
#    "옆모습 남색 회전의자 - 오른쪽(동쪽) 탁자를 본다."
#    True 3/4 depth: ergonomic backrest 3px top crown + polymer spine +
#    far T-armrest + 5px navy seat top + near T-armrest + chrome lift + 5-star base.
# ---------------------------------------------------------------------------
SPRITE_OFFICE_E = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "..NNNN..........",  # 08  Backrest top outline
    ".NXXxxN.........",  # 09  3px 3/4 top crown of ergonomic navy backrest
    ".KgJxxN.........",  # 10  Polymer outer shell + 3/4 navy top rim
    ".KgdJxN.........",  # 11  Polymer outer shell + inner East navy cushion
    ".KmdJxxN........",  # 12  Ergonomic S-curve upper lumbar
    ".KmdJhxN........",  # 13  Sapphire mesh sheen on inner backrest
    "..KdjJxKKKKKK...",  # 14  Far (North) T-armrest top outline
    "..KdjJxgGGGGmK..",  # 15  Far T-armrest 3/4 urethane top pad
    "..KmdjJxxxxxxN..",  # 16  5px 3/4 NAVY SEAT TOP PLANE (row 1)
    "..KmdxxxxxxxxXN.",  # 17  5px 3/4 NAVY SEAT TOP PLANE (row 2 + waterfall front)
    "...KdJKKKKKKxXJN",  # 18  Near (South) T-armrest pad + East seat nose
    "...KmdHGGGGgJxjN",  # 19  Near T-armrest 2px bright 3/4 pad top + seat top
    "...KmdkKmddKjjnN",  # 20  Near T-armrest stalk + 5px seat South edge
    "....KdkgmnnnnnN.",  # 21  Polymer L-spine + navy seat side thickness
    ".....KKddmmmmK..",  # 22  Under-seat tilt mechanism housing
    ".......KCLTK....",  # 23  Chrome gas-lift piston (upper)
    ".......KCLTK....",  # 24  Chrome gas-lift piston (mid)
    "....KmmKCLTmmK..",  # 25  5-star swivel spider: far-NW & far-NE legs higher!
    "...KglggGGggmgK.",  # 26  Continuous 5-star spider arms radiating in 3/4
    "...KdK.KdmmK.KlK",  # 27  Far-left & East casters (`y=27`) + near spider legs
    "...SS..KlKKlK.KS",  # 28  Near-SW & Near-SE twin casters (`y=28..29`)
    "....SSSKSSSKSSSS",  # 29  Grounded shadow connecting 5-star wheel footprint
    ".....SSSSSSSSSS.",  # 30
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 6. mc-in-opus-mci-chair-office-n (16x32)
#    "등받이가 보이는 남색 회전의자 - 위(북쪽) 책상·회의 탁자 쪽을 본다."
#    True 3/4 depth: 3px backrest top crown + sleek matte-black T/Y lumbar spine
#    (zero eye-like dots!) + flanking 3/4 T-armrests + peeking seat + 5-star base.
# ---------------------------------------------------------------------------
SPRITE_OFFICE_N = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "....NNNNNNNN....",  # 08  Ergonomic backrest crown outline
    "...NXXXXxxxxN...",  # 09  3px 3/4 TOP CROWN of navy backrest (row 1)
    "...NXxxxxxxJN...",  # 10  3px 3/4 TOP CROWN (row 2)
    "...NKGGGGggkN...",  # 11  Polymer upper frame lip
    "...NxxxxJJjjN...",  # 12  Smooth upper navy mesh backrest (top-left lit)
    "...NJJJJJJjjN...",  # 13  Clean woven navy backrest panel
    ".KKNKGGGGggkNKK.",  # 14  Sleek horizontal polymer lumbar band + L/R arm pads!
    ".KGNJjkGGmdjNGmK",  # 15  3/4 top pads of L/R armrests + central spine
    ".KGNxJjKGdjjxGmK",  # 16  Navy seat corners (`x`) peeking North beside arms!
    ".KgKxJjkmdjjxdkK",  # 17  Armrest pads front edge + peeking seat cushion
    ".KdKNjjkmdjnNkdK",  # 18  Armrest vertical stalks + lower backrest
    "..KdNjnkmdnnNdK.",  # 19  Armrest stalks curving inward
    "..KddNnkmdnNddK.",  # 20  Armrest brackets joining under-seat frame
    "...KKddmmdmdKK..",  # 21  Under-seat mechanism housing
    ".....KKddddKK...",  # 22  Tilt block
    ".......KCLTK....",  # 23  Chrome gas-lift cylinder
    ".......KCLTK....",  # 24  Chrome gas-lift cylinder
    "....KmmKCLTmmK..",  # 25  5-star base hub + far-NW / far-NE spider arms
    "..KgmggGGGGggmdK",  # 26  Continuous 5-star legs radiating in 3/4 ellipse
    "..KlK.KmgKdmK.Kl",  # 27  Far-L & Far-R casters (`y=27`) + near spider legs
    "..SS..KlK.KlK.SS",  # 28  Near-L & Near-R twin casters (`y=28`)
    "...SSSKSSSSKSSSS",  # 29  Grounded shadow across 5-star footprint
    "....SSSSSSSSSSS.",  # 30
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 7. mc-in-opus-mci-chair-office-w (16x32)
#    "옆모습 남색 회전의자 - 왼쪽(서쪽) 탁자를 본다."
#    Re-lit for true TOP-LEFT light source (never horizontally flipped!).
# ---------------------------------------------------------------------------
SPRITE_OFFICE_W = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "..........NNNN..",  # 08  Backrest top outline on East
    ".........NXXxxN.",  # 09  3px 3/4 top crown of backrest (top-left lit)
    ".........NxxJgK.",  # 10  Inner West navy rim + polymer outer shell
    ".........NxJgmK.",  # 11  Inner West navy cushion + polymer spine
    "........NxxJmdK.",  # 12  Ergonomic S-curve upper lumbar
    "........NxhJmdK.",  # 13  Sapphire mesh sheen + polymer shell
    "...KKKKKKxJjdK..",  # 14  Far (North) T-armrest top outline
    "..KGGGGgxxJjdK..",  # 15  Far T-armrest 3/4 urethane top pad (top-left lit)
    "..NXXxxxxxJjdmK.",  # 16  5px 3/4 NAVY SEAT TOP PLANE (row 1)
    ".NXXxxxxxxxxdmK.",  # 17  5px 3/4 NAVY SEAT TOP PLANE (row 2 + West waterfall)
    "NXXxKKKKKKJjdK..",  # 18  West seat nose + Near (South) T-armrest pad
    "NJxJHGGGGgmdkK..",  # 19  Seat top + Near T-armrest 2px bright 3/4 pad top
    "NnjjKddmKkmdK...",  # 20  5px seat South edge + Near T-armrest stalk
    ".NnnnnnmgkdK....",  # 21  Navy seat side thickness + polymer L-spine
    "..KmmmmddKK.....",  # 22  Under-seat tilt mechanism housing
    "....KCLTK.......",  # 23  Chrome gas-lift piston (left-lit!)
    "....KCLTK.......",  # 24  Chrome gas-lift piston
    "..KmmKCLTmmK....",  # 25  5-star swivel spider: far-NW & far-NE legs higher!
    ".KGGggGGggmdK...",  # 26  Continuous 5-star spider arms radiating in 3/4
    ".KlK.KgmdK.KdK..",  # 27  West & far-right casters (`y=27`) + near spider legs
    ".SK.KlKKlK..SS..",  # 28  Near-SW & Near-SE twin casters (`y=28..29`)
    "..SSKSSSKSSSSS..",  # 29  Grounded shadow shifted bottom-right
    "...SSSSSSSSSSS..",  # 30
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 8. mc-in-opus-mci-chair-wood-e (16x32)
#    "옆모습 나무 의자 - 오른쪽(동쪽) 식탁을 본다."
#    True 3/4 open-frame wooden chair: distinct Far-NW stile & Near-SW stile
#    with open window gap between them + 3/4 crest rail + 5px solid honey-oak
#    seat top plane + 4 clearly separated depth-staggered legs (open air under!).
# ---------------------------------------------------------------------------
SPRITE_WOOD_E = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "...0000.........",  # 08  Far-NW post & crest rail upper outline
    "..076650........",  # 09  3/4 top surface of curved oak crest rail (row 1)
    ".0765540........",  # 10  Near-SW post + 3/4 crest rail top bevel (row 2)
    ".0654430........",  # 11  Warm honey-oak East-facing crest rail
    ".0540030........",  # 12  Crest rail bottom edge
    ".053..030.......",  # 13  TRUE 3/4 OPEN WINDOW between Near & Far stiles!
    ".06555540.......",  # 14  Middle horizontal backrest slat spanning depth
    ".053..030.......",  # 15  Open gap below middle slat between Near & Far stiles
    ".053.06666660...",  # 16  Far-NW stile meets 5px 3/4 OAK SEAT TOP (row 1)
    ".05307665U5650..",  # 17  5px 3/4 OAK SEAT TOP PLANE (row 2 - woodgrain)
    ".05366554u45540.",  # 18  5px 3/4 OAK SEAT TOP PLANE (row 3 - wide oak seat)
    ".05366555565540.",  # 19  5px 3/4 OAK SEAT TOP PLANE (row 4)
    ".05377666666540.",  # 20  5px 3/4 OAK SEAT TOP PLANE (row 5 - bright bevel!)
    ".05333333333220.",  # 21  Oak South seat apron
    ".05320111102530.",  # 22  Apron underside + far legs tucked beside near corners!
    ".05320....02530.",  # 23  Far-NW (`x=4`) & Far-NE (`x=11`) legs beside outer legs
    ".05320....02530.",  # 24  Open center air under chair; far legs shaded (`2`)
    ".05310....01530.",  # 25  Far-NW & Far-NE legs terminate 4px higher (`y=25`)!
    ".053SS.....S530.",  # 26  Far-leg floor contact; clean open space in middle!
    ".053........420.",  # 27  Near-SW (`x=1..3`) & Near-SE (`x=12..14`) legs continue
    ".042........420.",  # 28  Near oak legs lower shaft
    ".031SSSSSSSS31SS",  # 29  Near oak feet grounded + cast shadow
    "..SSSSSSSSSSSSS.",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 9. mc-in-opus-mci-chair-wood-n (16x32)
#    "등받이 뒷면이 보이는 나무 의자 - 위(북쪽) 식탁·책상을 본다."
#    Symmetrical geometry + top-left lighting: 3px bright 3/4 crest rail top +
#    central vertical splat with twin open windows revealing the 5px honey-oak
#    seat top jutting North + clean open leg space with corner-aligned far legs.
# ---------------------------------------------------------------------------
SPRITE_WOOD_N = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "................",  # 08
    "...0000000000...",  # 09  Symmetrical 10px crest rail & stiles top outline
    "..077666666540..",  # 10  3px 3/4 TOP PLANE of oak crest rail (row 1)
    "..06655U555430..",  # 11  3px 3/4 TOP PLANE of crest rail (row 2)
    "..05444u444320..",  # 12  Rear vertical oak plank of crest rail
    "..053004300320..",  # 13  Crest rail bottom edge + central splat join
    "..053..43..320..",  # 14  Symmetrical twin open windows (`x=5..6` & `x=9..10`)!
    "..053004300320..",  # 15  North edge of oak seat peeking behind backrest!
    ".06536643553250.",  # 16  5px OAK SEAT TOP (`6,5`) visible through gaps & sides!
    ".06536543543240.",  # 17  5px OAK SEAT TOP jutting North & flanking stiles
    ".05535543443240.",  # 18  Seat top + central vertical oak splat
    ".04534443433230.",  # 19  Seat top meeting lower backrest rail
    ".02534444443220.",  # 20  Lower backrest cross-rail + outer front-corner seat!
    ".02533333333220.",  # 21  Rear seat apron + far-North legs on outer corners
    ".02531111113210.",  # 22  Apron underside + far-North legs (`x=1..2` & `x=13..14`)
    ".0253......3210.",  # 23  Far-North legs tucked beside rear legs; clean open center!
    ".0153......3210.",  # 24  Far-North front legs shaded darker
    ".0153444444321S.",  # 25  Far-North legs terminate (`y=25`) + rear stretcher rail!
    "..S5311111132SS.",  # 26  Far-leg floor contact + stretcher underside
    "..053......320..",  # 27  Near-South rear legs (`x=2..4` & `x=11..13`) continue
    "..042......310..",  # 28  Rear oak legs
    "..031SSSSSS210S.",  # 29  Rear feet grounded + cast shadow
    "...SSSSSSSSSSSS.",  # 30  Grounded floor shadow
    "................",  # 31
]


# ---------------------------------------------------------------------------
# 10. mc-in-opus-mci-chair-wood-w (16x32)
#     "옆모습 나무 의자 - 왼쪽(서쪽) 식탁을 본다."
#     True 3/4 open-frame wooden chair facing West, re-lit for TOP-LEFT light!
# ---------------------------------------------------------------------------
SPRITE_WOOD_W = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    ".........0000...",  # 08  Far-NE post & crest rail upper outline
    "........076650..",  # 09  3/4 top surface of curved oak crest rail (top-left lit)
    "........0655650.",  # 10  3/4 crest rail top bevel + Near-SE post
    "........0544540.",  # 11  Warm honey-oak West-facing crest rail
    "........0300430.",  # 12  Crest rail bottom edge
    ".......040..430.",  # 13  TRUE 3/4 OPEN WINDOW between Far-NE & Near-SE stiles!
    ".......06555540.",  # 14  Middle horizontal backrest slat spanning depth
    ".......040..430.",  # 15  Open gap below middle slat between Far & Near stiles
    "...06666660.430.",  # 16  5px 3/4 OAK SEAT TOP (row 1) meets Far-NE stile
    "..07665U5650430.",  # 17  5px 3/4 OAK SEAT TOP PLANE (row 2 - woodgrain)
    ".076554u4554430.",  # 18  5px 3/4 OAK SEAT TOP PLANE (row 3 - wide oak seat)
    ".06655555544430.",  # 19  5px 3/4 OAK SEAT TOP PLANE (row 4)
    ".07766666554430.",  # 20  5px 3/4 OAK SEAT TOP PLANE (row 5 - bright bevel!)
    ".03333333322420.",  # 21  Oak South seat apron
    ".05320111102420.",  # 22  Apron underside + far legs tucked beside near corners!
    ".05320....02420.",  # 23  Far-NW (`x=4`) & Far-NE (`x=11`) legs beside outer legs
    ".05320....02420.",  # 24  Open center air under chair; far legs shaded (`2`)
    ".05310....01420.",  # 25  Far-NW & Far-NE legs terminate 4px higher (`y=25`)!
    ".053S.....SS420.",  # 26  Far-leg floor contact; clean open space in middle!
    ".053........310.",  # 27  Near-SW (`x=1..3`) & Near-SE (`x=12..14`) legs continue
    ".042........310.",  # 28  Near oak legs lower shaft
    ".031SSSSSSSS21SS",  # 29  Near oak feet grounded + bottom-right cast shadow
    "..SSSSSSSSSSSSSS",  # 30  Grounded floor shadow
    "................",  # 31
]


SPRITES: dict[str, list[str]] = {
    "mc-in-opus-mart-promo-endcap": SPRITE_PROMO_ENDCAP,
    "mc-in-opus-mci-armchair-e": SPRITE_ARMCHAIR_E,
    "mc-in-opus-mci-armchair-n": SPRITE_ARMCHAIR_N,
    "mc-in-opus-mci-armchair-w": SPRITE_ARMCHAIR_W,
    "mc-in-opus-mci-chair-office-e": SPRITE_OFFICE_E,
    "mc-in-opus-mci-chair-office-n": SPRITE_OFFICE_N,
    "mc-in-opus-mci-chair-office-w": SPRITE_OFFICE_W,
    "mc-in-opus-mci-chair-wood-e": SPRITE_WOOD_E,
    "mc-in-opus-mci-chair-wood-n": SPRITE_WOOD_N,
    "mc-in-opus-mci-chair-wood-w": SPRITE_WOOD_W,
}


def main() -> None:
    ramps = load_ramps()
    batch = json.loads(BATCH_JSON_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    expected_ids = [item["id"] for item in batch["items"]]
    assert set(expected_ids) == set(SPRITES.keys()), (
        f"ID mismatch: {set(expected_ids) ^ set(SPRITES.keys())}"
    )

    for item in batch["items"]:
        item_id = item["id"]
        size = (item["w"] * 16, item["h"] * 16)
        im = render_grid(SPRITES[item_id], CMAP, ramps, expected_size=size)
        out_path = OUT_DIR / f"{item_id}.png"
        im.save(out_path)
        print(f"Wrote {out_path.relative_to(ROOT)} ({size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
