#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b21 (10 items)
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
SPEC_PATH = HERE / "jp_city-b21.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b21_out"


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
# 1. jp-in-ug-manhole-ladder (16x48, w=1, h=3)
# Manhole vertical shaft & U-shaped steel rungs embedded in damp brick wall:
# - Full-width 3/4 elliptical concrete shaft collar at top (y=0..9) seamlessly
#   capping the 16px brick shaft, with recessed iron manhole cover pierced by
#   faint daylight pinpricks (yellow/coolwhite dots)
# - Recessed damp red-brown brick vertical shaft channel flanked by brick piers
# - 6 protruding 3D ㄷ-shaped steel rungs (anchor sockets bolted into wall 1px
#   above the forward-jutting lit horizontal steel tread + cast brick shadow)
# - Grounded wet concrete/mossy step ledge at bottom (tile [0,2])
# =============================================================================
UG_MANHOLE_LADDER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("ink", 0),        # #1a1226 crisp dark outline / anchor socket hole
    "O": ("brick", 0),      # #2e1830 dark brick outline & rung cast shadow
    "d": ("asphalt", 0),    # #1c1a2c deep shaft under-collar shadow
    "C": ("concrete", 5),   # #cdc8ba bright concrete shaft collar lip
    "c": ("concrete", 4),   # #b0aaa6 lit concrete collar
    "p": ("concrete", 2),   # #706a80 shaded concrete collar / curb
    "q": ("concrete", 1),   # #544c68 dark concrete curb face
    "W": ("steel", 6),      # #cdd2d0 specular highlight on steel rung tread
    "S": ("steel", 5),      # #a8aeb0 bright lit steel rung top
    "s": ("steel", 3),      # #646874 steel rung side arms & cover waffle rib
    "i": ("steel", 2),      # #484a58 dark iron manhole cover waffle
    "j": ("steel", 1),      # #30303f rung underside & iron rim
    "Y": ("yellow", 5),     # #f8eca0 faint warm daylight pinprick in cover
    "L": ("coolwhite", 5),  # #eef2f2 faint cool sky pinprick in cover
    "g": ("tile", 3),       # #546a88 faint daylight gleam on upper shaft bricks
    "B": ("brick", 4),      # #a8503e lit brick face
    "b": ("brick", 3),      # #893437 mid damp underground brick
    "r": ("brick", 2),      # #6b2c2b shaded brick course
    "m": ("brick", 1),      # #4a2236 dark mortar joint / deep brick
    "u": ("rooftile", 3),   # #a04a38 orange-brown rust stain on rung/bolts
    "n": ("rooftile", 2),   # #7a3440 dark rust drip streak
    "M": ("moss", 3),       # #768644 damp green sewer moss
    "z": ("moss", 1),       # #3a4526 dark damp moss stain
    "w": ("glass", 3),      # #346a86 wet sheen at floor seam
}

UG_MANHOLE_LADDER_ROWS = [
    "...KKKKKKKKKK...",  # 00 elliptical shaft collar top outline
    ".KKccCCCCCCccKK.",  # 01 3/4 concrete manhole collar back rim
    "KcCjjiiiiiijjCcK",  # 02 full-width collar + recessed iron cover rim
    "KCjisiisisiisjCK",  # 03 iron manhole cover waffle grid
    "KcjisYsiisiLijpK",  # 04 daylight pinpricks (Y, L) shining through holes
    "KcjisiisssiisjpK",  # 05 center iron manhole hub & waffle ribs
    "KcjiiLsiisYisjpK",  # 06 two more faint surface light dots
    "KcCjiisisiisjCpK",  # 07 front arc of recessed iron cover
    "KqccCCCCCCCCcppK",  # 08 bright 3/4 front concrete lip of shaft collar
    "OKqddddddddddpqK",  # 09 curved concrete corbel + deep under-collar shadow
    "OBddgbmbbmgbddrK",  # 10 curved brick shaft throat catching faint sky glint
    "OBmmgmmmmmmgdmmK",  # 11 brick mortar joint under shaft throat
    "OBbdKsbbbbbsKdbK",  # 12 Rung 1 anchors bolted into brick + side arms (ㄷ)
    "OBbmKsWSSuSsKbmK",  # 13 Rung 1 protruding front steel tread + rust fleck
    "OBmrOjjjjjjjOmrK",  # 14 Rung 1 thick bar underside
    "OBbmnOOOOOOOnbmK",  # 15 Rung 1 cast shadow onto brick + bolt rust drips
    "OBmmmmmmmmmmmmmK",  # 16 mortar line
    "OBbdKsbrbbbsKdbK",  # 17 Rung 2 wall sockets & side arms
    "OBbrKsuSWSSsKbrK",  # 18 Rung 2 forward tread bar
    "OBmmOjjjjjjjOmmK",  # 19 Rung 2 underside
    "OBbbnOOOOOOOnbbK",  # 20 Rung 2 cast shadow + rust streaks
    "OBbrmbbrbbrmbrbK",  # 21 staggered damp brick course
    "OBmmKsmmmmmsKmmK",  # 22 Rung 3 wall sockets & side arms
    "OBbdKsSWSSSsKdbK",  # 23 Rung 3 forward tread bar
    "OBbrOjjjjjjjObrK",  # 24 Rung 3 underside
    "OBmmnOOOOOOOnmmK",  # 25 Rung 3 cast shadow
    "OBbrbbrbbbrbbrbK",  # 26 mid-lower damp brickwork
    "OBbdKsbrrbbsKdbK",  # 27 Rung 4 wall sockets & side arms
    "OBmmKsWSuSSsKmmK",  # 28 Rung 4 forward tread bar with rust patch
    "OBbrOjjjjjjjObrK",  # 29 Rung 4 underside
    "OBbbnOOOOOOOnbbK",  # 30 Rung 4 cast shadow
    "OBmmmmmmmmmmmmmK",  # 31 mortar line
    "OBbdKsbrbbbsKdbK",  # 32 Rung 5 wall sockets & side arms
    "OBbrKsSWSSSsKbrK",  # 33 Rung 5 forward tread bar
    "OBmmOjjjjjjjOmmK",  # 34 Rung 5 underside
    "OBzrnOOOOOOOnzrK",  # 35 Rung 5 cast shadow on damp mossy bricks
    "OBbrmbbrzbrmzrbK",  # 36 damp brick + sewer moss
    "OBmmKsmmmmmsKmmK",  # 37 Rung 6 (lowest step) wall sockets & side arms
    "OBzdKsWSSuSsKzrK",  # 38 Rung 6 forward tread bar
    "OBzrOjjjjjjjOzrK",  # 39 Rung 6 underside
    "OBMmnOOOOOOOmzrK",  # 40 Rung 6 cast shadow + mossy brick base
    "OBbrmzbrzbrmMzbK",  # 41 damp lower brick course above floor curb
    "OBmmmmmmmmmmmmmK",  # 42 base mortar seam
    "OcCCCCCCCCCCCcpK",  # 43 3/4 concrete floor curb top plane (step-up ledge)
    "OccppcppppcppppK",  # 44 3/4 curb front bevel
    "OqpqqzqqqqMqqzqK",  # 45 vertical concrete curb face with damp moss
    "OqMqqwqqwqqqqzqK",  # 46 wet sheen & moss along sewer floor joint
    "KKKKKKKKKKKKKKKK",  # 47 crisp grounded base outline
]


# =============================================================================
# 2. jp-in-ug-refuge-niche (16x48, w=1, h=3)
# Subway / railway tunnel refuge niche (待避所):
# - 5px flat 3/4 concrete wall crown (y=1..5) + 1px bright lip (y=6) + eave shadow
# - Chamfered concrete portal piers framing a deeply recessed dark tunnel alcove
# - Crisp white reflective clearance band (흰 반사 띠) wrapping across the recess
# - Recessed inner floor holding a glistening water puddle behind one unified,
#   chunky 3/4 raised concrete threshold curb (한 단 높은 턱) with wet seepage
# =============================================================================
UG_REFUGE_NICHE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("ink", 0),        # #1a1226 crisp dark outline & deepest soffit shadow
    "D": ("asphalt", 0),    # #1c1a2c deep recessed niche shadow
    "d": ("asphalt", 1),    # #2a2838 recessed dark concrete back wall
    "a": ("asphalt", 2),    # #3a3848 faint concrete form-line inside alcove
    "e": ("asphalt", 3),    # #4c4a5a subtle inner pier bevel
    "C": ("concrete", 6),   # #e6e2d0 bright concrete crown & step front lip
    "c": ("concrete", 5),   # #cdc8ba lit 3/4 concrete top surface
    "m": ("concrete", 4),   # #b0aaa6 mid-lit concrete pier / top grain
    "p": ("concrete", 3),   # #908a94 mid concrete pier face
    "q": ("concrete", 2),   # #706a80 shaded right concrete pier & step face
    "s": ("concrete", 1),   # #544c68 dark concrete shadow / joint
    "u": ("concrete", 0),   # #3a3452 deep concrete crevice
    "W": ("white", 6),      # #fcfaf4 bright white reflective band highlight
    "w": ("coolwhite", 4),  # #dde2e8 shaded right side of white reflective band
    "v": ("coolwhite", 2),  # #a4acbe reflective band edge bevel
    "G": ("glass", 5),      # #86b8c8 bright water puddle specular glint
    "g": ("glass", 3),      # #346a86 standing water puddle midtone
    "t": ("glass", 1),      # #162a4a dark standing water puddle
    "M": ("moss", 2),       # #566432 damp tunnel moss fleck
    "z": ("moss", 1),       # #3a4526 dark damp stain at curb base
}

UG_REFUGE_NICHE_ROWS = [
    "KKKKKKKKKKKKKKKK",  # 00 top outline
    "KcccccccccmccccK",  # 01 3/4 concrete wall crown top plane
    "KcmccccccccccmcK",  # 02 3/4 concrete top aggregate texture
    "KccccccmcccccccK",  # 03 3/4 concrete top plane
    "KcccmccccccccmcK",  # 04 3/4 concrete top plane
    "KmmmmmmmmmmmmqmK",  # 05 3/4 concrete top front transition
    "KCCCCCCCCCCCCCmK",  # 06 1px bright concrete front lip
    "KuuuuuuuuuuuuuuK",  # 07 1px under-crown shadow seam
    "KmpKKKKKKKKKKqqK",  # 08 concrete portal lintel & deep alcove soffit
    "KmpeKKKKKKKKuqqK",  # 09 chamfered concrete arch haunches
    "KmppKDDDDDDKuqqK",  # 10 upper recessed alcove shadow
    "KmppKDDDDDDduqqK",  # 11 recessed dark concrete back wall
    "KsssKdddddddussK",  # 12 concrete form-tie joint line
    "KmppKddadddduqqK",  # 13 dark recessed concrete wall texture
    "KmppKddddddDuqqK",  # 14 subtle vertical damp seepage streak on right
    "KmppKdaadddDuqqK",  # 15 dark alcove interior
    "KmppKddddddDuqqK",  # 16 dark alcove interior
    "KsssKddddddDussK",  # 17 concrete form-tie joint line
    "KmppKddadddDuqqK",  # 18 mid alcove wall
    "KmppKddddddDuqqK",  # 19 mid alcove wall
    "KmppKDDDDDDDuqqK",  # 20 top mounting shadow of reflective band
    "KmpvWWWWWWWWvqqK",  # 21 crisp white reflective clearance band (흰 반사 띠)
    "KmpWWWWwwwwwvqqK",  # 22 reflective band core gleam + right falloff
    "KmpvwwwwwwwwvqqK",  # 23 reflective band lower edge
    "KmppKDDDDDDDuqqK",  # 24 bottom mounting shadow of reflective band
    "KmppKddddddDuqqK",  # 25 lower recessed concrete wall
    "KsssKddadddDussK",  # 26 concrete form joint
    "KmppKddddddDuqqK",  # 27 lower recessed concrete wall
    "KmppKdaadddDuqqK",  # 28 lower recessed concrete wall
    "KmppKddddddDuqqK",  # 29 damp lower wall
    "KmppKdDDDDdDuqqK",  # 30 damp shadow above alcove floor corner
    "KsssKKKKKKKKussK",  # 31 recessed inner floor corner crease
    "KmppdaaaaaadsqqK",  # 32 3/4 recessed alcove inner floor back
    "KmppdattggtdsqqK",  # 33 standing water puddle (고인 물) inside alcove
    "KmppdtgGGGgtsqqK",  # 34 bright water glint on recessed puddle
    "KmppdtggggttsqqK",  # 35 broad standing puddle behind threshold
    "KmppddttttddsqqK",  # 36 puddle front edge against raised step inner lip
    "KmppccccccccpqqK",  # 37 unified raised concrete step (턱) 3/4 top back
    "KmppcmmcmtmmqqqK",  # 38 3/4 step top plane (4px deep!) with wet seep
    "KmppmmmmgtmmqqqK",  # 39 3/4 step top plane
    "KcccCCCCgCCCcmqK",  # 40 1px bright concrete step front lip + overflow seep
    "KppppqqqtqqqpqqK",  # 41 vertical concrete curb front face
    "KqqqqsqqgqqqssqK",  # 42 vertical curb face with water trickle
    "KqqzssqqtzqqssqK",  # 43 weathered concrete curb face
    "KsqMzsqqtgzqMzqK",  # 44 damp moss & wet stain near tunnel floor
    "KsuuzsqgtGgqusqK",  # 45 pooled water glint along base of raised curb
    "KuuuuuuttttuuuuK",  # 46 dark wet floor contact seam
    "KKKKKKKKKKKKKKKK",  # 47 crisp grounded base outline
]


# =============================================================================
# 3. jp-in-ug-fan (32x32, w=2, h=2)
# Square steel tunnel ventilation fan housing (1.6m circular rotor, stationary):
# - 6px flat 3/4 steel housing top plane (y=1..6) + 1px bright lip (y=7)
# - Heavy bolted corner plates with vertical orange-brown rust drips under bolts
# - True smooth circular cylindrical shroud (radius ~10px) containing 4 distinct
#   wide pitched stationary blades around a round machined hub, overlaid by crisp
#   front protective wire grill bars
# =============================================================================
UG_FAN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark steel outline & deep duct void
    "D": ("ink", 0),        # #1a1226 cast shadow & inner duct throat
    "d": ("kuro", 1),       # #201e30 dark inner cylinder shroud wall
    "k": ("kuro", 2),       # #2f2e42 blade trailing-edge shadow
    "s": ("steel", 1),      # #30303f dark steel bevel / bolt shadow
    "m": ("steel", 2),      # #484a58 shaded steel frame & inner shroud
    "p": ("steel", 3),      # #646874 mid steel housing plate
    "q": ("steel", 4),      # #848a92 lit steel top plane & protective grill wire
    "S": ("steel", 5),      # #a8aeb0 bright steel blade leading edge & bolt
    "W": ("steel", 6),      # #cdd2d0 specular front lip & central hub highlight
    "b": ("kawara", 4),     # #6a7592 cool blue-grey pitched rotor blade body
    "B": ("kawara", 5),     # #8a94a8 lit pitched rotor blade face
    "R": ("rooftile", 4),   # #c67832 bright rust spot under bolt
    "r": ("rooftile", 3),   # #a04a38 mid rust streak
    "u": ("rooftile", 2),   # #7a3440 dark rust drip trail
    "z": ("moss", 1),       # #3a4526 damp tunnel grime at base
}

UG_FAN_ROWS = [
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 00 top housing outline
    ".KSSqqqqqqqqqqqmsqqqqqqqqqqqqK..",  # 01 3/4 steel housing top (back edge + center seam)
    ".KqSqqpqqqqqqqqmsqqqqqpqqqqpqK..",  # 02 3/4 steel top plane with lifting-lug rivets
    ".KqqqqqqqqpqqqqmsqqqqqqqqqqpqK..",  # 03 3/4 steel top plane
    ".KqqpqqqqqqqqqqmsqqqpqqqqqqpqK..",  # 04 3/4 steel top plane
    ".KqqqqqqqpqqqqqmsqqqqqqqpqqpqK..",  # 05 3/4 steel top plane
    ".KpppppppppppppmspppppppppppmK..",  # 06 3/4 steel top front transition (6px top)
    ".KWWWWWWWWWWWWWSWWWWWWWWWWWWSKD.",  # 07 1px bright steel front lip
    ".KdddddddddddddddddddddddddddKD.",  # 08 1px under-lip eave shadow
    ".KSpppppppppKKKKKKKKppppppppmKD.",  # 09 upper housing face & circular shroud top arc
    ".KpWspsppKKKddddddddKKKppWsmpKD.",  # 10 corner bolts + smooth circular duct upper rim
    ".KppRppKKddKKKKKKKKKKddKKpRmmKD.",  # 11 rust under bolts + circular shroud widening
    ".KppupKddKSBBbKKKKsSBBKddKummKD.",  # 12 Blade 1 (NW) & Blade 2 (NE) wide outer tips
    ".KqpupKqqqSSBBbKKsSBBbkqqKummKD.",  # 13 front protective grill bar 1 + wide blades
    ".KppppKdKKSBBbbKKsBBbbkKdKmmmKD.",  # 14 smooth round circle arc + 4-blade separation
    ".KpWsmKdKKkSBBbqqsBBbkKKdKWsmKD.",  # 15 mid bolts + blades narrowing to hub
    ".KpRppKdKKKKsBBqqBBbkKKKdKRmmKD.",  # 16 dark duct space clearly separating left/right
    ".KqrupKqqqqqkSBWSSBSkqqqqKrmmKD.",  # 17 grill bar 2 + machined round central hub top
    ".KpuupKdKKKKqWSSSSWmkKKKdKummKD.",  # 18 central rotor hub (WSSSSWm) with specular glint
    ".KppppKdKKKKqSSmmmSmkKKKdKmmmKD.",  # 19 central rotor hub lower half
    ".KppppKdKKKKkbBWmmSBsKKKdKmmmKD.",  # 20 Blade 4 (SW) & Blade 3 (SE) roots leaving hub
    ".KqpppKqqqqqsBBqqBBBSqqqqKmmmKD.",  # 21 front protective grill bar 3 + lower blades
    ".KppppKdKKsSBBbqqbBBBSKKdKmmmKD.",  # 22 wide pitched lower paddle blades
    ".KpWsmKdKsSBBbkKKkbBBBSKdKWsmKD.",  # 23 lower-mid bolts + wide lower fan paddles
    ".KpRppKddKSBBkKKKKkbBBSddKRmmKD.",  # 24 rust under bolts + circular shroud curving in
    ".KqrupKKqqqKKKKKKKKKKqqqKKrmmKD.",  # 25 front protective grill bar 4 + lower circle arc
    ".KpuuppKKmmqqqqSSqqqqmmKKpummKD.",  # 26 lit lower inner cylinder shroud wall (3/4 depth!)
    ".KpWsmpzpKKKmmmqqmmmKKKpzWsmmKD.",  # 27 bottom corner bolts + smooth circular bezel base
    ".KpRppppzpppKKKKKKKKpppzpRmmmKD.",  # 28 lower steel housing plate + rust & damp grime
    ".KmsrmmmzmmmmmmmmmmmmmmzmrsssKD.",  # 29 heavy bolted base flange
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKD.",  # 30 crisp dark steel bottom outline
    "..DDDDDDDDDDDDDDDDDDDDDDDDDDDDD.",  # 31 grounded cast shadow
]


# =============================================================================
# 4. jp-in-ug-pump (32x32, w=2, h=2, kind=floor)
# Industrial drainage pump on 3/4 concrete plinth:
# - Left: green cylindrical electric motor with smooth rounded top, horizontal
#   cooling fins, top junction box, bolted feet, peeling paint & rust spots
# - Center: exposed steel drive shaft & bolted coupling collar
# - Right: grey cast-iron volute pump body + vertical discharge pipe capped by
#   a 3/4 elliptical pipe flange + round white-dial pressure gauge with red needle
# - Base: 5px 3/4 concrete top surface + 1px front lip + 5px weathered front face
# =============================================================================
UG_PUMP_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & pipe bore
    "D": ("ink", 0),        # #1a1226 cast floor/plinth shadow
    "C": ("concrete", 6),   # #e6e2d0 bright concrete plinth front lip
    "c": ("concrete", 4),   # #b0aaa6 lit 3/4 concrete plinth top
    "p": ("concrete", 3),   # #908a94 mid concrete plinth top & front face
    "q": ("concrete", 2),   # #706a80 shaded concrete plinth front
    "u": ("concrete", 1),   # #544c68 dark concrete crack / shadow under machine
    "W": ("steel", 6),      # #cdd2d0 specular steel flange & shaft highlight
    "S": ("steel", 5),      # #a8aeb0 lit grey pump casing & discharge pipe
    "s": ("steel", 4),      # #848a92 mid grey pump volute & pipe
    "m": ("steel", 3),      # #646874 shaded grey pump body
    "i": ("steel", 2),      # #484a58 dark cast-iron pump shadow
    "j": ("steel", 1),      # #30303f deep metal crevice
    "G": ("midori", 6),     # #a8c49a bright top cooling-fin highlight on motor
    "g": ("midori", 5),     # #7ea67e lit green motor enamel
    "e": ("midori", 4),     # #588868 mid green motor cylinder & fin ridge
    "f": ("midori", 3),     # #3d6a5a shaded green motor body
    "n": ("midori", 2),     # #2a4e48 deep fin groove on green motor
    "t": ("midori", 1),     # #1c3638 dark underside of green motor
    "R": ("rooftile", 4),   # #c67832 bright orange-rust chip
    "r": ("rooftile", 3),   # #a04a38 mid rust stain
    "a": ("rooftile", 2),   # #7a3440 dark rust streak
    "V": ("white", 6),      # #fcfaf4 crisp white pressure-gauge dial
    "N": ("red", 3),        # #b84434 red needle inside pressure gauge
    "Y": ("yellow", 3),     # #d4ac38 brass pressure-gauge stem
    "M": ("moss", 2),       # #566432 damp moss on concrete plinth
    "z": ("moss", 1),       # #3a4526 dark damp concrete stain
}

UG_PUMP_ROWS = [
    "..................KKKKKK........",  # 00 top outline of discharge pipe flange
    ".................KSWWWWsK.......",  # 01 3/4 elliptical pipe flange back rim
    ".................KWKKKKsK.......",  # 02 dark circular pipe bore inside flange
    ".................KSWWWWmK.KKKK..",  # 03 3/4 pipe flange front lip + round gauge top
    "..................KSSsmK.KsVVVK.",  # 04 flange neck + symmetric round gauge dial
    "..................KWSsmK.KsVNVsK",  # 05 vertical discharge pipe + red gauge needle (N)!
    ".....KKKKK........KWSsmK.KmVVVmK",  # 06 motor terminal box top + gauge dial bottom
    "....KGgggGK.......KWSrmK..KKYmK.",  # 07 green terminal box 3/4 lid + brass stem (Y)
    "....KgeReeK.......KWSsYYKKKYmK..",  # 08 chipped paint on box + brass stem bend
    "..KKKgggggKKKK....KSSssmmmmKK...",  # 09 smooth cylindrical motor top + pump neck
    ".KGGgGGGGGgRsGK..KSWWsssssmiKK..",  # 10 motor crown highlight + peeled metal/rust
    ".KgeKGggggGGeeK.KSWssKssKssmiSK.",  # 11 cooling fin 1 (bright top fin) + pump volute
    ".KefKnnnnnnnfRK.KSssSssssSsmjWK.",  # 12 fin groove 1 + bolted circular volute cover
    ".KggKGGGGgGGeaKKKKWssSmmSssmjSK.",  # 13 cooling fin 2 + shaft housing + intake flange
    ".KefKnnnnnnnffKWSSsRssSSssrmjSK.",  # 14 fin groove 2 + exposed steel shaft + rust chip
    ".KgeKeeeeRssfeKssmiKssKssKsmjiK.",  # 15 cooling fin 3 (chipped grey/rust) + volute bolts
    ".KfnKnnnnrannfKmmjiSsssssSimKK..",  # 16 fin groove 3 + coupling + lower pump volute
    ".KffKffffffeeeKKKKismmmmmriK....",  # 17 cooling fin 4 + pump volute underside
    ".KtnKttttttttnK..KjimmiimjiK....",  # 18 dark rounded underside of motor & pump
    ".KKKKSfKKKKfSKKKKKjSiKKKKiSjKK..",  # 19 concrete plinth back edge + bolted mounting feet
    ".KccKjiDDDDijKccccKjiDDDDijKcpK.",  # 20 3/4 concrete pad top + cast shadows under machine
    ".KccKKKKKKKKKKcuuuKKKKKKKKKKcpKD",  # 21 bolted feet shadows on concrete top plane
    ".KccccpcccccpcccpcccccpcccccppKD",  # 22 3/4 concrete pad top surface (5px deep!)
    ".KppccccccccccccccccpccccccpqpKD",  # 23 3/4 concrete pad top front transition
    ".KCCCCCCCCCCCCCCpCCCCCCCCCCCcCKD",  # 24 1px bright concrete front lip (chipped notch p)
    ".KpppqpqqpppppqqqppppppraqqpqqKD",  # 25 concrete plinth front face + rust drip under pump
    ".KqpqqquqqqqqpqqqqqqpqqqaqqqqqKD",  # 26 weathered concrete front face with hairline crack
    ".KqqzqqqqqqqpqqqqquqqqqqqqqzqqKD",  # 27 damp lower concrete face
    ".KqzMzzquqqqqqqquuuqqqqqquzMzuKD",  # 28 damp green sewer moss along plinth base
    ".KuuuuuuuuuuuuuuuuuuuuuuuuuuuuKD",  # 29 concrete plinth base bevel
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKD",  # 30 crisp dark bottom outline
    "..DDDDDDDDDDDDDDDDDDDDDDDDDDDDDD",  # 31 grounded floor shadow
]


# =============================================================================
# 5. jp-in-ug-sluice (32x32, w=2, h=2)
# Rusted iron sewer sluice gate between grooved steel guide piers:
# - 3/4 elliptical red handwheel & 3D cylindrical threaded steel spindle rod
# - 4px 3/4 flat top plane on the head-beam + grooved left/right H-beam piers
# - Recessed dark iron sluice plate with 2 horizontal stiffening ribs, rust drips,
#   and damp green moss patches
# - Pressurized turquoise sewer water & white foam surging out beneath bottom gap
# =============================================================================
UG_SLUICE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & under-gate gap
    "D": ("ink", 0),        # #1a1226 deep guide slot & cast shadow
    "k": ("kuro", 2),       # #2f2e42 dark iron sluice gate plate
    "d": ("kuro", 3),       # #414257 mid-dark iron sluice gate plate
    "W": ("steel", 6),      # #cdd2d0 bright steel beam lip & thread glint
    "S": ("steel", 5),      # #a8aeb0 lit steel beam/pier top & screw thread
    "s": ("steel", 4),      # #848a92 mid steel guide column & crossbeam
    "m": ("steel", 3),      # #646874 shaded steel pier & spindle shadow side
    "i": ("steel", 2),      # #484a58 dark steel bevel & screw groove
    "H": ("red", 5),        # #ee9a6a bright red handwheel highlight
    "R": ("red", 4),        # #d86a44 lit red handwheel rim
    "e": ("red", 3),        # #b84434 mid crimson handwheel rim
    "a": ("red", 1),        # #641a30 dark red handwheel underside
    "O": ("rooftile", 4),   # #c67832 bright rust streak on iron gate
    "r": ("rooftile", 3),   # #a04a38 mid orange-brown rust stain
    "u": ("rooftile", 2),   # #7a3440 dark rust drip
    "M": ("moss", 4),       # #98a85e bright damp moss highlight
    "g": ("moss", 3),       # #768644 mid green moss on wet iron
    "z": ("moss", 1),       # #3a4526 dark damp moss shadow
    "F": ("white", 6),      # #fcfaf4 frothy white water foam crest
    "f": ("coolwhite", 4),  # #dde2e8 pale bubbly water foam
    "B": ("glass", 5),      # #86b8c8 bright aerated water splash
    "b": ("teal", 3),       # #3c9888 rushing sewer water midtone
    "t": ("teal", 2),       # #20706c deep rushing water stream
    "w": ("teal", 1),       # #144a50 dark channel water shadow
}

UG_SLUICE_ROWS = [
    "...........KKKKKKKKKK...........",  # 00 elliptical red handwheel top outline
    ".........KKHRRRRRRReeKK.........",  # 01 3/4 red handwheel back arc
    "........KHRKKsSWmSsKKeRK........",  # 02 handwheel spokes & central steel spindle nut
    "........KReeeaaRRaaeeeRK........",  # 03 3/4 red handwheel front rim
    ".KKKKK...KKKKKKWmKKKKKK...KKKKK.",  # 04 pier caps + threaded 3D spindle under wheel
    ".KSSsKKKKKKKKmsSimmKKKKKKKKSSsK.",  # 05 3/4 pier tops + gearbox collar on head-beam
    ".KSssSsssssssmSWmSmssssssssssSK.",  # 06 3/4 flat top plane of top crossbeam
    ".KsssmssssssssSSimmssssssssssmK.",  # 07 3/4 crossbeam top surface
    ".KmmmmmmmmmmmmSWmSmmmmmmmmmmmiK.",  # 08 crossbeam front bevel
    ".KWWWWWWWWWWWWSWmSWWWWWWWWWWWSKD",  # 09 1px bright steel front lip on head-beam
    ".KssmiDDDDDDDDDSiDDDDDDDDDsmiiKD",  # 10 under-beam shadow + side guide columns
    ".KSsmDkdOdkdkdiWmidkdkdrdkDsmiKD",  # 11 recessed iron sluice plate + threaded spindle
    ".KssmDkdkukddkiSiidkddkudkDsmiKD",  # 12 screw thread shading (W/S left, m/i right)
    ".KrsSDkddkddkdiWmidkdkdukkDSmrKD",  # 13 pier bolts + sluice plate upper panel
    ".KssmDSSSOSSSSSSmSSSSSrSSSDsmiKD",  # 14 Horizontal stiffening rib 1 (lit top bevel)
    ".KssmDiiiiiiiiSWmiiiiiiiiiDsmiKD",  # 15 Horizontal stiffening rib 1 (dark bottom)
    ".KssmDKKKKKKKKiSiiKKKKKKKKDsmiKD",  # 16 rib 1 cast shadow onto sluice plate
    ".KssmDkdrukddkiWmidkddOrdkDsmiKD",  # 17 mid sluice plate with rust drips
    ".KssmDkdukkdzkiSiidkzdkudkDsmiKD",  # 18 damp moss creeping onto mid-lower plate
    ".KusSDkzgzkdzgiWmimzdkzrukDSmuKD",  # 19 pier bolts + moss patches above rib 2
    ".KssmDSSrgSSSSSSmSSSSSgMrSDsmiKD",  # 20 Horizontal stiffening rib 2 (rust & moss)
    ".KssmDiizziizzSWmiizziizziDsmiKD",  # 21 Horizontal stiffening rib 2 underside
    ".KssmDKKKKKKKKsmmiKKKKKKKKDsmiKD",  # 22 rib 2 cast shadow + bolted spindle shoe
    ".KszmDzMgzkddkzuuzkddkzMgzDmziKD",  # 23 wet mossy lower sluice plate
    ".KgzmDgMMgzkzzkddkzzkzgMMgDmzgKD",  # 24 thick green moss along wet gate bottom
    ".KzzmDKKKKKKKKKKKKKKKKKKKKDmzzKD",  # 25 heavy iron gate bottom edge
    ".KmiiKFFfBFfFFFfBFFfFFfBFfKiimKD",  # 26 pressurized white foam bursting under gap!
    ".KssmKffBBbFFfBbbBFffBbbFfKsmiKD",  # 27 churning white foam & aerated splash
    ".KssmwBfbbtBffbtwbBffbtwbBwsmmKD",  # 28 rushing turquoise water between concrete sills
    ".KmmmwbbttwbbFbtwwbFbbttwbwmmiKD",  # 29 foaming ripples flowing forward
    ".KiiiwwtwwwwtfftwtwfftwwwwtiiiKD",  # 30 wet channel floor seam
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKD",  # 31 crisp grounded bottom outline
]


# =============================================================================
# 6. jp-in-umbrella-stand (16x32, w=1, h=2, kind=floor)
# Genkan glazed ceramic umbrella stand (傘立て) holding two umbrellas:
# - Grounded on floor tile [0,1] with curved J-hook umbrella handles rising
#   naturally into upper tile [0,0]
# - Left: warm carved wood J-handle + folded crimson umbrella with brass snap
# - Right: crisp white J-handle + folded sky-blue vinyl umbrella
# - Stand: continuous smooth 10px-wide glazed indigo ceramic cylinder with
#   4px 3/4 elliptical hollow mouth, celadon lattice band & floor drop shadow
# =============================================================================
UMBRELLA_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & deep stand interior
    "D": ("ink", 0),        # #1a1226 floor cast shadow
    "C": ("cedar", 6),      # #e6c898 bright wood J-handle highlight
    "c": ("cedar", 4),      # #b88e5c mid wood J-handle
    "R": ("red", 5),        # #ee9a6a lit red umbrella fabric highlight
    "r": ("red", 3),        # #b84434 mid crimson umbrella canopy
    "a": ("red", 2),        # #8e2a30 dark red umbrella fold crease
    "Y": ("yellow", 5),     # #f8eca0 brass snap-button on red umbrella strap
    "W": ("white", 6),      # #fcfaf4 crisp white vinyl handle & ceramic glint
    "v": ("coolwhite", 4),  # #dde2e8 shaded white handle & ceramic pattern
    "B": ("glass", 6),      # #c4e0e4 bright sky-vinyl umbrella pleat
    "b": ("glass", 4),      # #5490a8 mid sky-blue vinyl umbrella
    "g": ("glass", 2),      # #224868 dark vinyl fold shadow
    "S": ("steel", 5),      # #a8aeb0 metal umbrella shaft ferrule
    "T": ("tile", 6),       # #b8c8d0 bright glazed ceramic rim highlight
    "t": ("tile", 5),       # #92a8b8 lit glazed indigo-slate ceramic
    "m": ("tile", 3),       # #546a88 mid glazed ceramic cylinder
    "n": ("tile", 2),       # #3e5070 shaded glazed ceramic cylinder
    "p": ("tile", 1),       # #2c3858 deep ceramic core shadow
}

UMBRELLA_STAND_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "................",  # 07
    "...KKKK.........",  # 08 wood J-hook handle top outline
    "..KCCccK........",  # 09 curved wooden J-hook handle (left umbrella)
    "..KcKKcK.KKKK...",  # 10 wood hook tip + right white J-hook top
    "..KK.KcKKWWvvK..",  # 11 wood stem + curved white resin J-hook
    ".....KSKKvKKvK..",  # 12 chrome shaft collar + white hook tip
    "....KRRrKKvKK...",  # 13 folded red umbrella top + right shaft
    "....KRraKBBbK...",  # 14 red pleats + sky-blue vinyl umbrella top
    "....KRraKBbgK...",  # 15 two distinct umbrellas side-by-side
    "....KRYrKBbgK...",  # 16 brass snap-strap button (Y) on red umbrella
    "....KtRrKBbgtK..",  # 17 3/4 elliptical ceramic back rim behind shafts
    "...KTKRraKbgnmK.",  # 18 smooth 10px cylinder mouth cradling umbrellas
    "...KTKKKKKKtnpK.",  # 19 dark hollow interior + curved front rim sides
    "...KtTTTTTTmnpK.",  # 20 bright 3/4 front glazed ceramic lip (4px ellipse!)
    "...KttmmmmnnppK.",  # 21 smooth glazed indigo-slate ceramic cylinder
    "...KtmmmmmnnppK.",  # 22 cylindrical shading (left lit -> right core shadow)
    "...KvtmvmvnvppK.",  # 23 Japanese celadon diamond lattice band
    "...KtvmvmvmnppK.",  # 24 lattice band middle row
    "...KvtmvmvnvppK.",  # 25 lattice band lower row
    "...KttmmmmnnppK.",  # 26 lower glazed ceramic body
    "...KtmmmmmnnppKD",  # 27 lower cylinder + right cast shadow start
    "...KmmmnnnnnppKD",  # 28 curved ceramic base bevel
    "....KKKKKKKKKKDD",  # 29 curved cylindrical bottom outline
    ".....DDDDDDDDDD.",  # 30 grounded floor shadow
    "................",  # 31
]


# =============================================================================
# 7. jp-in-washbasin (16x32, w=1, h=2, kind=wall)
# Japanese dressing-room vanity washstand (洗面化粧台) with mirror & cabinet:
# - Distinct 4px 3/4 top cabinet plane (y=1..4) + bright front lip + LED lamp bar
# - Reflective glass mirror on left + 2-tier toiletries cubby (lotion + cup) on right
# - 6px deep 3/4 porcelain washbasin deck (y=14..19) + 1px bright apron lip (y=20)
#   with chrome mixer faucet, crisp shaded oval sink bowl, drain & teal soap pump
# - Twin cedar-wood lower storage doors with silver handles + recessed plinth
# =============================================================================
WASHBASIN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline
    "D": ("ink", 0),        # #1a1226 cast floor/wall shadow & drain dot
    "W": ("white", 6),      # #fcfaf4 LED light bar, porcelain lip & mirror glint
    "w": ("white", 5),      # #f2eeea lit porcelain sink deck
    "v": ("coolwhite", 4),  # #dde2e8 vanity hood lip & inner bowl curve
    "q": ("coolwhite", 2),  # #a4acbe 3/4 vanity hood top & inner sink wall
    "u": ("coolwhite", 1),  # #8088a0 sink bowl shadow & under-counter overhang
    "z": ("coolwhite", 0),  # #5c6480 crisp shadow seam under top hood
    "G": ("glass", 6),      # #c4e0e4 bright mirror diagonal reflection
    "g": ("glass", 4),      # #5490a8 mid mirror reflection
    "b": ("glass", 3),      # #346a86 deep mirror glass tone
    "S": ("steel", 6),      # #cdd2d0 chrome faucet & cabinet door handles
    "s": ("steel", 3),      # #646874 shaded chrome / shelf divider
    "P": ("pink", 4),       # #e09aa8 pink lotion bottle on upper cubby
    "p": ("pink", 2),       # #984c6a shaded pink bottle base
    "B": ("blue", 4),       # #6c98cc blue toothbrush tumbler on lower cubby
    "R": ("red", 4),        # #d86a44 tiny hot-water dot on mixer faucet
    "T": ("teal", 4),       # #6cbca0 teal hand-soap pump bottle on sink rim
    "t": ("teal", 2),       # #20706c shaded teal soap bottle
    "C": ("cedar", 5),      # #d2ac78 lit cedar cabinet door face
    "c": ("cedar", 4),      # #b88e5c mid cedar woodgrain
    "m": ("cedar", 3),      # #9a7048 shaded right cedar door
    "n": ("wood", 2),       # #4a2e2c cabinet door seam & recessed toe-kick
}

WASHBASIN_ROWS = [
    ".KKKKKKKKKKKKKK.",  # 00 top vanity hood outline
    ".KqqqqqqqqqqquK.",  # 01 3/4 flat top plane of mirror cabinet
    ".KqvqqqqqqqvquK.",  # 02 3/4 top plane subtle panel grain
    ".KvvvvvvvvvvvqK.",  # 03 3/4 hood front lip highlight (4px top!)
    ".KzzzzzzzzzzzzK.",  # 04 crisp under-hood shadow groove
    ".KWWWWWWWWWWWWK.",  # 05 bright glowing LED vanity light strip
    ".KgGGggggbbqPqK.",  # 06 diagonal mirror glint + pink lotion bottle
    ".KggGGgggbbqpqK.",  # 07 mirror glass + pink bottle base
    ".KgggGGggbbqqqK.",  # 08 cubby middle shelf divider
    ".KgggggGgbbsWsK.",  # 09 toothbrush tip (W) in right cubby
    ".KggggggbbbqBqK.",  # 10 blue tumbler cup (B) in lower cubby
    ".KgbggggbbbqBqK.",  # 11 mirror glass + blue tumbler base
    ".KgbbSSgbbbqqqK.",  # 12 chrome faucet top emerging in front of mirror
    ".KvvRSBvvvvWvvK.",  # 13 back splash + hot/cold mixer faucet + soap nozzle
    ".KwwuSSuuuwwTwK.",  # 14 3/4 basin deck back + faucet spout + teal soap (T)
    ".KwuuuuuuuwttwK.",  # 15 deep shaded oval sink bowl back wall + soap base
    ".KwqvvvvvvqwwwK.",  # 16 curved inner porcelain sink bowl
    ".KwqwwwDwwqwwwK.",  # 17 chrome drain (D) centered in bright bowl floor
    ".KwwwwwwwwwwwvK.",  # 18 wide front porcelain deck rim (6px 3/4 top!)
    ".KWWWWWWWWWWWwKD",  # 19 1px bright porcelain front apron lip
    ".KzzzzzzzzzzzzKD",  # 20 1px under-counter shadow overhang
    ".KCCCCCnmmmmmCKD",  # 21 twin cedar storage cabinet doors top
    ".KCcCcCnmmmcmmKD",  # 22 woodgrain left & right vanity doors
    ".KCcccSnmSmcmmKD",  # 23 sleek silver vertical door handles (S) at x=6, 9
    ".KCcCcSnmSmccmKD",  # 24 door handles lower half
    ".KCcccCnmmmcmmKD",  # 25 cedar cabinet doors mid-lower grain
    ".KCcCcCnmmmmmmKD",  # 26 cedar cabinet doors lower panel
    ".KmmmmmnmmmmmmKD",  # 27 lower door bevel
    ".KnnnnnnnnnnnnKD",  # 28 recessed dark wood toe-kick plinth
    ".KKKKKKKKKKKKKKD",  # 29 crisp grounded cabinet bottom outline
    "..DDDDDDDDDDDDDD",  # 30 floor cast shadow
    "................",  # 31
]


# =============================================================================
# 8. jp-in-wh-item-crate-open (16x16, w=1, h=1, kind=floor)
# Opened wooden warehouse treasure crate with straight leaning lid plank:
# - 5px 3/4 open top rim (y=1..5) + 1px bright cedar front lip (y=6)
# - Golden packing straw inside open top cradling a glinting steel item corner
# - Slatted wooden crate front face with vertical corner battens (y=7..13)
# - Rigid wooden lid plank leaning cleanly at a straight diagonal on the right
# =============================================================================
WH_CRATE_OPEN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark wood outline
    "D": ("ink", 0),        # #1a1226 floor & under-lid cast shadow
    "d": ("darkwood", 1),   # #22141c deep interior crate gap & under-lip shadow
    "C": ("cedar", 6),      # #e6c898 bright front crate rim & lid top bevel
    "c": ("cedar", 5),      # #d2ac78 lit cedar crate rim & leaning lid edge
    "m": ("cedar", 4),      # #b88e5c mid cedar crate planks
    "u": ("cedar", 3),      # #9a7048 shaded right crate batten & lid plank
    "f": ("floorwood", 3),  # #a4662c warm honey wood plank on leaning lid
    "w": ("wood", 3),       # #633f2e dark plank seam & lid cleat batten
    "Y": ("yellow", 5),     # #f8eca0 bright golden straw highlight
    "y": ("straw", 4),      # #cabe7c mid packing straw
    "t": ("straw", 2),      # #857644 shaded straw nest
    "W": ("white", 6),      # #fcfaf4 crisp specular glint on metallic treasure!
    "B": ("glass", 6),      # #c4e0e4 cool cyan-white metallic sparkle halo
    "S": ("steel", 5),      # #a8aeb0 exposed steel item corner in straw
    "s": ("steel", 2),      # #484a58 iron corner nail / shaded metal edge
}

WH_CRATE_OPEN_ROWS = [
    "................",  # 00
    ".KKKKKKKKKK.....",  # 01 crate top back outline
    ".KccccccccKK....",  # 02 3/4 crate back rim + leaning lid top corner
    ".KctyYBWtyKCK...",  # 03 golden straw + sparkling tip (BW) + lid top
    ".KcyYSBSYyKcfK..",  # 04 glinting steel corner (SBS) nestled in straw!
    ".KctysSytdKcfuK.",  # 05 shaded steel base in straw + rigid diagonal lid
    ".KsCCCCCCCscfwK.",  # 06 1px bright front crate lip + lid cross-batten
    ".KddddddddKdcCK.",  # 07 under-rim shadow + diagonal lid plank
    ".KcmmmmmmmuKcfuK",  # 08 upper horizontal crate slat + straight slant lid
    ".KcmcmcmcmuKDcfK",  # 09 woodgrain crate front + dark gap under lid
    ".KcwwwwwwwuKDfuK",  # 10 horizontal plank seam + cast shadow under lid
    ".KcmmmmmmmuKDfwK",  # 11 lower horizontal crate slat + lower lid cleat
    ".KcmwmmwmmuKDCfK",  # 12 lower crate slat + lid foot reaching floor
    ".KuuuuwwuuuKKfuK",  # 13 crate base bevel + lid bottom corner
    ".KKKKKKKKKKKKKKD",  # 14 crisp dark bottom outline
    "..DDDDDDDDDDDDDD",  # 15 grounded floor shadow
]


# =============================================================================
# 9. jp-in-wh-guide-board (16x32, w=1, h=2, kind=floor)
# Freestanding underground shopping mall floor directory board (lights OFF):
# - 3/4 brushed dark-steel top hood (y=2..5) + steel bezel frame
# - Unlit deep navy-blue directory panel showing rectangular shop blocks divided
#   by grey grid lines, green & yellow corridor lines, red "You Are Here" dot
# - Sharp branching diagonal crack across the protective glass face
# - Twin open steel legs welded onto a 4px 3/4 weighted steel floor pedestal
# =============================================================================
WH_GUIDE_BOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark steel outline & glass crack shadow
    "D": ("ink", 0),        # #1a1226 floor cast shadow
    "W": ("steel", 6),      # #cdd2d0 bright steel front lip highlight
    "S": ("steel", 5),      # #a8aeb0 lit brushed steel frame
    "s": ("steel", 4),      # #848a92 mid steel hood & pedestal top
    "m": ("steel", 3),      # #646874 shaded steel right bezel & shop grid lines
    "i": ("steel", 2),      # #484a58 muted grey shop partition lines on dark map
    "j": ("steel", 1),      # #30303f dark steel leg shadow
    "N": ("navy", 0),       # #0e1030 unlit deep navy directory board background
    "n": ("navy", 1),       # #181c4c unlit dark-blue shop block interior
    "G": ("green", 4),      # #68bc74 emerald-green underground corridor line
    "g": ("green", 3),      # #3c9858 shaded green corridor line
    "Y": ("yellow", 4),     # #ecd060 golden-yellow underground corridor line
    "y": ("yellow", 3),     # #d4ac38 muted yellow corridor line
    "R": ("red", 4),        # #d86a44 bright red "You Are Here" location dot!
    "C": ("coolwhite", 5),  # #eef2f2 sharp glass fracture highlight (유리에 금)
    "c": ("glass", 5),      # #86b8c8 secondary branching glass crack
}

WH_GUIDE_BOARD_ROWS = [
    "................",  # 00
    "................",  # 01
    ".KKKKKKKKKKKKK..",  # 02 top steel frame outline
    ".KSSSSSSSSsssK..",  # 03 3/4 brushed steel top hood plane
    ".KsssssssssmmK..",  # 04 3/4 steel top front transition
    ".KWWWWWWWWWWSKD.",  # 05 1px bright steel front lip
    ".KSNNNNcNNNNmKD.",  # 06 upper shadow + secondary crack branch from top
    ".KSnniGnCKnnmKD.",  # 07 shop rooms (n), grey divider (i), crack (C)!
    ".KSnniGCKinCmKD.",  # 08 branching fracture spiders across upper glass
    ".KSiiiGCGGGGmKD.",  # 09 horizontal shop divider + green branch + crack
    ".KSnniCKninNmKD.",  # 10 diagonal crack cutting over green corridor
    ".KSnnCKGninNmKD.",  # 11 fracture tip terminating on left quadrant
    ".KSiiiiiGiiimKD.",  # 12 grey shop partition border along main concourse
    ".KSyyyYRYyyymKD.",  # 13 yellow corridor (Y/y) + RED "You Are Here" dot (R)!
    ".KSiiiiiGiiimKD.",  # 14 shop partition border south of concourse
    ".KSninGninNnmKD.",  # 15 lower shop rooms divided by vertical grey lines
    ".KSninGninNnmKD.",  # 16 lower shop blocks + green north-south concourse
    ".KSiiiGiiiiimKD.",  # 17 lower shop row partition line
    ".KSninGgGnNnmKD.",  # 18 lower shop blocks + green route terminal
    ".KSNNNNNNNNNmKD.",  # 19 bottom margin of unlit navy directory panel
    ".KsmmmmmmmmmiKD.",  # 20 lower steel display bezel
    ".KKKKKKKKKKKKKD.",  # 21 display case bottom outline
    "..KSsK...KsmK...",  # 22 twin vertical steel legs (open gap between legs!)
    "..KSsK...KsmK...",  # 23 twin steel legs
    "..KsmK...KmiK...",  # 24 twin steel legs meeting base plate
    ".KKsmKKKKKmiKK..",  # 25 3/4 weighted steel floor pedestal back edge
    ".KssjjsssjjssmK.",  # 26 3/4 steel pedestal top plane + leg weld shadows
    ".KssssssssssmmKD",  # 27 3/4 pedestal top front transition
    ".KWWWWWWWWWWWSKD",  # 28 1px bright steel pedestal front lip
    ".KKKKKKKKKKKKKKD",  # 29 crisp grounded base outline
    "..DDDDDDDDDDDDDD",  # 30 floor cast shadow
    "................",  # 31
]


# =============================================================================
# 10. jp-in-wh-light-off (16x32, w=1, h=2, kind=hang, place=roof)
# Suspended unlit iron warehouse pendant lamp on long cord:
# - 3/4 elliptical ceiling mount canopy at y=0..2 + long dark iron cord (y=3..14)
#   with turnbuckle coupler midway
# - Wide conical iron shade (x=2..13, y=18..24) curving into a smooth 3/4
#   elliptical front rim with patches of settled dust along the shoulder & rim
# - Deep dark cavity beneath shade cradling a cold, unlit dark-glass bulb (no glow,
#   no floor shadow beneath ceiling-hung fixture)
# =============================================================================
WH_LIGHT_OFF_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark iron outline & deep under-shade shadow
    "k": ("kuro", 1),       # #201e30 dark cord & shade underside shadow
    "d": ("kuro", 3),       # #414257 lit left edge of dark suspension cord
    "S": ("steel", 5),      # #a8aeb0 lit brushed iron shade highlight
    "s": ("steel", 4),      # #848a92 mid-lit iron shade & socket neck
    "m": ("steel", 3),      # #646874 mid slate-iron shade
    "i": ("steel", 2),      # #484a58 shaded right iron shade slope
    "j": ("steel", 1),      # #30303f deep shaded iron rim
    "P": ("stone", 5),      # #c4b8ac pale settled dust clump on shade rim
    "p": ("stone", 4),      # #aa9a94 dusty grey-tan deposit on iron shade
    "q": ("stone", 3),      # #928484 muted dust speck on right slope
    "B": ("glass", 3),      # #346a86 tiny dull cold glass reflection on unlit bulb
    "b": ("glass", 1),      # #162a4a cold dark unlit glass bulb midtone
    "n": ("glass", 0),      # #0e1630 deep dark unlit bulb shadow
}

WH_LIGHT_OFF_ROWS = [
    ".....KKKKKK.....",  # 00 ceiling canopy mount flush against roof rafter
    "....KssSSmiK....",  # 01 3/4 elliptical steel ceiling rose
    ".....KKdkKK.....",  # 02 cord grip under ceiling rose
    "......KdkK......",  # 03 long suspension cord (긴 줄)
    "......KdkK......",  # 04 suspension cord
    "......KdkK......",  # 05 suspension cord
    "......KdkK......",  # 06 suspension cord
    "......KdkK......",  # 07 suspension cord
    "......KdkK......",  # 08 suspension cord
    ".....KsmiK......",  # 09 mid-cord metal coupler / strain collar
    ".....KijjK......",  # 10 coupler lower ring
    "......KdkK......",  # 11 suspension cord lower span
    "......KdkK......",  # 12 suspension cord
    "......KdkK......",  # 13 suspension cord
    "......KdkK......",  # 14 suspension cord meeting lamp socket
    ".....KSsmiK.....",  # 15 cylindrical iron lamp-holder socket cap
    ".....KsmmiK.....",  # 16 lamp-holder socket body
    "....KKpSSqKK....",  # 17 dusty socket flange joining shade crown
    "...KsSpSSmqik...",  # 18 conical iron shade upper shoulder + dust flecks
    "..KSSsSSpmmiik..",  # 19 conical iron shade widening + top-left highlight
    ".KSSpSSsmmmqiik.",  # 20 wide iron shade slope with settled dust patches
    ".KsPPssmmmmiqpK.",  # 21 outer rim corners + dusty rim patches (P, p, q)
    ".KkkPPsssmqqjkK.",  # 22 curved 3/4 front elliptical dusty iron rim!
    "..KKkKKKKKKkKK..",  # 23 smooth curved front rim outline & dark underside
    "....KKbnnbKK....",  # 24 dark under-shade socket + unlit dark bulb top
    ".....KbBnbK.....",  # 25 cold dark unlit bulb (알이 어둡고) + tiny dull glint
    ".....KbnnbK.....",  # 26 rounded dark glass bulb bottom
    "......KKKK......",  # 27 unlit bulb tip outline
    "................",  # 28 clean transparent air below ceiling-hung lamp
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


SPRITES = {
    "jp-in-ug-manhole-ladder": (
        (16, 48),
        UG_MANHOLE_LADDER_ROWS,
        UG_MANHOLE_LADDER_LEGEND,
    ),
    "jp-in-ug-refuge-niche": (
        (16, 48),
        UG_REFUGE_NICHE_ROWS,
        UG_REFUGE_NICHE_LEGEND,
    ),
    "jp-in-ug-fan": (
        (32, 32),
        UG_FAN_ROWS,
        UG_FAN_LEGEND,
    ),
    "jp-in-ug-pump": (
        (32, 32),
        UG_PUMP_ROWS,
        UG_PUMP_LEGEND,
    ),
    "jp-in-ug-sluice": (
        (32, 32),
        UG_SLUICE_ROWS,
        UG_SLUICE_LEGEND,
    ),
    "jp-in-umbrella-stand": (
        (16, 32),
        UMBRELLA_STAND_ROWS,
        UMBRELLA_STAND_LEGEND,
    ),
    "jp-in-washbasin": (
        (16, 32),
        WASHBASIN_ROWS,
        WASHBASIN_LEGEND,
    ),
    "jp-in-wh-item-crate-open": (
        (16, 16),
        WH_CRATE_OPEN_ROWS,
        WH_CRATE_OPEN_LEGEND,
    ),
    "jp-in-wh-guide-board": (
        (16, 32),
        WH_GUIDE_BOARD_ROWS,
        WH_GUIDE_BOARD_LEGEND,
    ),
    "jp-in-wh-light-off": (
        (16, 32),
        WH_LIGHT_OFF_ROWS,
        WH_LIGHT_OFF_LEGEND,
    ),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    expected_ids = [item["id"] for item in spec["items"]]
    if set(expected_ids) != set(SPRITES.keys()):
        missing = set(expected_ids) - set(SPRITES.keys())
        extra = set(SPRITES.keys()) - set(expected_ids)
        raise RuntimeError(f"Spec mismatch! missing={missing}, extra={extra}")

    for item in spec["items"]:
        sid = item["id"]
        ew, eh = item["w"] * 16, item["h"] * 16
        sz, rows, legend = SPRITES[sid]
        if sz != (ew, eh):
            raise ValueError(f"{sid}: size {sz} != spec {(ew, eh)}")
        img = render_grid(rows, legend, ramps, sz, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({ew}x{eh})")


if __name__ == "__main__":
    main()
