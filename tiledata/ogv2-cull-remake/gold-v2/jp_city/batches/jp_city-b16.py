#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b16 (10 items)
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
SPEC_PATH = HERE / "jp_city-b16.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b16_out"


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
# 1. jp-in-sh-bookshelf (16x32, w=1, h=2, kind=wall)
# Bookstore wall bookshelf:
# - 5px flat 3/4 warm cedar top plane (y=1..4 + y=5 bright front lip) + y=6 eave shadow
# - 4 densely packed tiers of colorful book spines (12 columns per shelf, varied top
#   heights with dark cabinet cavity behind shorter books, staggered horizontal color
#   obi bands so individual spines have strong vertical rhythm, zero letters/text)
# =============================================================================
SH_BOOKSHELF_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a top-left wood outline
    "K": ("darkwood", 0),   # #140c14 crisp bottom-right dark outline
    "D": ("darkwood", 1),   # #22141c deep shelf cavity shadow
    "C": ("cedar", 6),      # #e6c898 bright front lip highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar top & left upright
    "m": ("cedar", 4),      # #b88e5c mid cedar plank grain
    "u": ("cedar", 3),      # #9a7048 shaded right upright
    "n": ("wood", 3),       # #633f2e lower plinth wood
    "w": ("wood", 2),       # #4a2e2c dark plinth shadow
    # Book spine colors + obi band accents
    "R": ("red", 4),        # #d86a44 bright coral-red spine
    "r": ("red", 3),        # #b84434 crimson book spine
    "a": ("red", 2),        # #8e2a30 deep red base
    "B": ("blue", 5),       # #a0c0e0 sky-blue spine / band
    "b": ("blue", 3),       # #4470b0 cobalt book spine
    "N": ("navy", 3),       # #3a468c navy book spine
    "v": ("navy", 2),       # #262e6c deep navy base
    "G": ("foliage", 5),    # #73b83e leaf-green spine / band
    "g": ("green", 3),      # #3c9858 emerald book spine
    "f": ("green", 2),      # #247048 shaded green base
    "T": ("teal", 4),       # #6cbca0 mint-teal spine
    "t": ("teal", 2),       # #20706c deep teal spine
    "Y": ("yellow", 5),     # #f8eca0 bright yellow obi band
    "y": ("yellow", 3),     # #d4ac38 mustard book spine
    "z": ("orange", 3),     # #d07a2c amber-orange spine
    "P": ("pink", 4),       # #e09aa8 pastel pink spine
    "p": ("pink", 2),       # #984c6a rose spine
    "W": ("white", 6),      # #fcfaf4 crisp white spine / obi band
    "E": ("cream", 5),      # #f2e8c4 warm cream spine / obi band
    "e": ("cream", 3),      # #cdbd92 kraft/tan spine
}

SH_BOOKSHELF_ROWS = [
    "OOOOOOOOOOOOOOOK",  # 00 top outline
    "OCcccccccccccmcK",  # 01 3/4 cedar top plane (back highlight)
    "OccmccccmccccccK",  # 02 3/4 cedar top plane (wood grain)
    "OccccccccccmcccK",  # 03 3/4 cedar top plane
    "OmccccmccccccccK",  # 04 3/4 cedar top plane
    "OCCCCCCCCCCCCCCK",  # 05 1px bright cedar front lip (5px total top)
    "ODDDDDDDDDDDDDDK",  # 06 1px under-eave shadow
    "OcDRrDEbNNDTDDyK",  # 07 Tier 1: varied tall book tops against dark cavity
    "OcgRrzEbNNWTpByK",  # 08 Tier 1: all 12 spines packed tight
    "OcYEezBYYNrWEByK",  # 09 Tier 1: upper obi bands on select spines
    "OcgRrzWbENrTWByK",  # 10 Tier 1: staggered lower obi bands on other spines
    "OcfaazebvvetpbzK",  # 11 Tier 1: shaded bottom edge on shelf
    "OCcccccccccccmuK",  # 12 Shelf 1 plank
    "OcDTtDyDrRDbDEeK",  # 13 Tier 2: under-shelf cavity + tall spines
    "OcGTtPyNrRWbgEeK",  # 14 Tier 2: dense 12-spine row
    "OcWWtPyNEERbYEeK",  # 15 Tier 2: staggered upper obi bands
    "OcGTtWYWrRWbgeeK",  # 16 Tier 2: staggered lower obi bands
    "OcfttpzvaaebfeeK",  # 17 Tier 2: shaded spine bases
    "OCcccccccccccmuK",  # 18 Shelf 2 plank
    "OcNDDzRDBDggDPDK",  # 19 Tier 3: under-shelf cavity + tall spines
    "OcNEbzRWBaggYPtK",  # 20 Tier 3: dense 12-spine row
    "OcWEbzEYBaggYWtK",  # 21 Tier 3: staggered upper color bands
    "OcNEbWRWbWWgYPtK",  # 22 Tier 3: staggered lower color bands
    "OcvebzaebaffzptK",  # 23 Tier 3: shaded spine bases
    "OCcccccccccccmuK",  # 24 Shelf 3 plank
    "OcBbDRrDEDTtNDyK",  # 25 Tier 4: oversized artbooks & encyclopedias
    "OcBbWRrgEpTtNByK",  # 26 Tier 4: dense 12-spine row
    "OcEEWRrYEpTtWByK",  # 27 Tier 4: folio upper obi bands
    "OcBbrWWgBpEEvByK",  # 28 Tier 4: folio lower obi bands
    "OcbbvaafepttvbzK",  # 29 Tier 4: folio bases
    "OcnnnnnnnnnnnnwK",  # 30 sturdy bottom wooden kickboard plinth
    "KKKKKKKKKKKKKKKK",  # 31 grounded dark base outline
]


# =============================================================================
# 2. jp-in-sh-crate-stack (16x32, w=1, h=2, kind=floor)
# Greengrocer back-room crate stack:
# - Three weathered slatted wooden crates stacked with 1px organic stagger
# - Open gaps between wooden slats showing glimpses of stored produce inside
# - Top crate piled high in 3/4 view with lush ruffled green leafy vegetables
#   (left/back) and two clearly separated plump white daikon radishes with
#   fresh green leaf tufts (right/front)
# =============================================================================
SH_CRATE_STACK_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a dark wood outline
    "K": ("darkwood", 0),   # #140c14 crisp bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    "D": ("darkwood", 1),   # #22141c dark gap between crate slats
    # Wood & cedar ramps for the 3 stacked crates
    "C": ("cedar", 6),      # #e6c898 bright crate rim highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar slat
    "m": ("cedar", 4),      # #b88e5c mid cedar slat
    "u": ("cedar", 3),      # #9a7048 shaded cedar slat
    "n": ("wood", 4),       # #7e5536 lower crate weathered wood
    "w": ("wood", 3),       # #633f2e shaded weathered wood
    "d": ("wood", 2),       # #4a2e2c cast shadow under upper crate / nail dot
    # Leafy greens (napa / spinach / radish tops)
    "L": ("foliage", 6),    # #a4d468 bright lime leaf tip highlight
    "G": ("foliage", 5),    # #73b83e fresh green leaf
    "g": ("foliage", 4),    # #4b8c3c mid foliage leaf
    "f": ("foliage", 2),    # #204c2c deep leaf crease
    "e": ("foliage", 1),    # #163428 dark leaf outline
    "M": ("green", 5),      # #a0dca0 tender cabbage heart highlight
    # White daikon radishes + peeking carrots/roots
    "W": ("white", 6),      # #fcfaf4 snowy daikon highlight
    "v": ("white", 5),      # #f2eeea lit daikon root body
    "q": ("coolwhite", 3),  # #c4cad6 shaded daikon cylinder edge
    "s": ("coolwhite", 1),  # #8088a0 crisp daikon separation crease
    "z": ("orange", 4),     # #e8a448 carrot glimpse inside middle crate gap
    "h": ("straw", 4),      # #cabe7c root/straw glimpse inside bottom crate gap
}

SH_CRATE_STACK_ROWS = [
    "................",  # 00
    ".........eLe....",  # 01 daikon #1 green leaf tuft sprouting top
    "...eLLe..eGGeLe.",  # 02 leafy greens mound + twin radish tops
    "..eGMLGe.efGeGfe",  # 03 lush cabbage/spinach leaves + radish crowns
    ".eGLggLGesWvesGe",  # 04 daikon #1 & #2 emerging separately from greens
    ".eGfgMLfsWWqesWe",  # 05 crisp crease s separating the two white daikons!
    ".OcGfggsWWqsWWve",  # 06 3/4 left crate rim + twin plump cylindrical daikons
    ".OCfggWWvqsWWvqe",  # 07 daikon #1 tip overhanging front-center, daikon #2 right
    ".OCCgWWqsCCCvvqK",  # 08 bright 3/4 wooden crate front lip around produce
    ".OcdWqscccccsqK.",  # 09 daikon #1 root tip hanging 1px over top wood slat!
    ".OcdccccccccmdK.",  # 10 Crate 3 upper slat (corner nails d)
    ".ODgDfgDDvvDDDK.",  # 11 Crate 3 open slat gap (greens & white radish peek!)
    ".OcmccccccccmuK.",  # 12 Crate 3 lower slat (lit top edge)
    ".OduuuuuuuuuudK.",  # 13 Crate 3 lower slat base
    ".OOOOOOOOOOOOcCK",  # 14 Crate 3 bottom seam + Crate 2 right 3/4 rim peeking!
    "..OddddddddddcCK",  # 15 Crate 2 cast shadow under Crate 3 + lit right rim
    "..OdmcccccccmudK",  # 16 Crate 2 upper slat (shifted 1px right)
    "..OduuuuuuuuudwK",  # 17 Crate 2 upper slat shade
    "..ODDzDDggDDzDDK",  # 18 Crate 2 open slat gap (carrots & greens peek!)
    "..OdmcccccccmudK",  # 19 Crate 2 lower slat
    "..OdwwwwwwwwwwdK",  # 20 Crate 2 lower slat shade
    ".OCOOOOOOOOOOOOK",  # 21 Crate 1 left 3/4 corner rim peeking + Crate 2 seam
    ".OCcddddddddddK.",  # 22 Crate 1 3/4 left rim + cast shadow under Crate 2
    ".Odnmmmmmmmmnud.",  # 23 Crate 1 sturdy weathered upper slat
    ".Odnnnnnnnnnnwd.",  # 24 Crate 1 upper slat grain
    ".ODDDhhDDvvDDDK.",  # 25 Crate 1 open slat gap (roots/straw peek!)
    ".Odnmmmmmmmmnwd.",  # 26 Crate 1 lower slat
    ".Odwwwwwwwwwwwd.",  # 27 Crate 1 lower slat shade
    ".OdwdOOOOOOOdwdS",  # 28 Crate 1 corner skid feet + under-crate gap
    ".OKKKSSSSSSSKKKS",  # 29 grounded feet outline + floor cast shadow
    "..SSSSSSSSSSSSSS",  # 30 soft grounded shadow
    "................",  # 31
]


# =============================================================================
# 3. jp-in-sh-drug-shelf (16x32, w=1, h=2, kind=wall)
# Pharmacy wall shelf:
# - Clean clinical cool-white steel cabinet with 5px 3/4 top plane (y=1..4 + y=5 lip)
# - 5 tightly packed tiers of small 2px medicine boxes (white, blue, green, pink),
#   each beveled left-to-right with varied 3px/4px heights and crisp colored bands
#   across the middle (no letters)
# =============================================================================
SH_DRUG_SHELF_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("coolwhite", 0),  # #5c6480 clinical steel-blue top-left outline
    "K": ("kuro", 1),       # #201e30 crisp dark right/bottom outline
    "D": ("steel", 1),      # #30303f dark shelf recess cavity
    # Cabinet frame & shelves
    "W": ("white", 6),      # #fcfaf4 specular white lip / white box left / white band
    "s": ("coolwhite", 5),  # #eef2f2 lit cool-white top plane & shelf front
    "c": ("coolwhite", 4),  # #dde2e8 mid cool-white top plane
    "u": ("coolwhite", 3),  # #c4cad6 shaded right upright / top seam
    "d": ("coolwhite", 2),  # #a4acbe base plinth & shelf under-bevel
    "v": ("coolwhite", 3),  # #c4cad6 white medicine box right bevel (crisp box separation!)
    # Blue medicine boxes & bands
    "B": ("blue", 5),       # #a0c0e0 pastel blue box left
    "b": ("blue", 3),       # #4470b0 blue box right / blue middle band
    "n": ("blue", 2),       # #2c4c90 deep blue band
    # Green / mint medicine boxes & bands
    "G": ("green", 5),      # #a0dca0 mint-green box left
    "g": ("green", 3),      # #3c9858 green box right / green middle band
    "t": ("teal", 2),       # #20706c deep teal-green band
    # Pink & coral medicine boxes & bands
    "P": ("pink", 5),       # #f4c8cc pastel pink box left
    "p": ("pink", 3),       # #c47088 pink box right / pink middle band
    "q": ("pink", 2),       # #984c6a deep rose band
    "r": ("red", 3),        # #b84434 first-aid red band
}

SH_DRUG_SHELF_ROWS = [
    "OOOOOOOOOOOOOOOK",  # 00 top outline
    "OssssssssssssscK",  # 01 3/4 cool-white top plane
    "OscccsssssscccsK",  # 02 3/4 top plane subtle steel panel seam
    "OccccccccccccccK",  # 03 3/4 top plane mid
    "OssssssssssssscK",  # 04 3/4 top plane near edge
    "OWWWWWWWWWWWWWuK",  # 05 1px bright specular front lip (5px total top)
    "OsWvDDGgWvBbDDuK",  # 06 Tier 1: taller 4px boxes + 3px recess gaps D
    "OsWvPpGgWvBbGguK",  # 07 Tier 1: 6 neat 2px medicine boxes (W,P,G,W,B,G)
    "OsbbWWttppWWttuK",  # 08 Tier 1: colored middle bands across every box
    "OsWvPpGgWvBbGguK",  # 09 Tier 1: box bottom halves
    "OssssssssssssduK",  # 10 Shelf 1 strip
    "OsBbWvDDGgDDPpuK",  # 11 Tier 2: varied box tops against dark recess
    "OsBbWvPpGgWvPpuK",  # 12 Tier 2: 6 packed boxes (B,W,P,G,W,P)
    "OsWWggqqWWbbWWuK",  # 13 Tier 2: middle color bands
    "OsBbWvPpGgWvPpuK",  # 14 Tier 2: box bottom halves
    "OssssssssssssduK",  # 15 Shelf 2 strip
    "OsDDWvBbDDPpBbuK",  # 16 Tier 3: varied box tops
    "OsGgWvBbWvPpBbuK",  # 17 Tier 3: 6 packed boxes (G,W,B,W,P,B)
    "OsWWppnnggWWWWuK",  # 18 Tier 3: middle color bands
    "OsGgWvBbWvPpBbuK",  # 19 Tier 3: box bottom halves
    "OssssssssssssduK",  # 20 Shelf 3 strip
    "OsPpDDWvGgWvDDuK",  # 21 Tier 4: varied box tops
    "OsPpBbWvGgWvGguK",  # 22 Tier 4: 6 packed boxes (P,B,W,G,W,G)
    "OsWWWWrrttbbWWuK",  # 23 Tier 4: middle color bands (first-aid red in center)
    "OsPpBbWvGgWvGguK",  # 24 Tier 4: box bottom halves
    "OssssssssssssduK",  # 25 Shelf 4 strip
    "OsWvGgDDWvPpBbuK",  # 26 Tier 5: larger lower supplement/medicine boxes
    "OsWvGgBbWvPpBbuK",  # 27 Tier 5: 6 packed boxes (W,G,B,W,P,B)
    "OsggWWWWppqqnnuK",  # 28 Tier 5: middle color bands
    "OsWvGgBbWvPpBbuK",  # 29 Tier 5: box bottom halves
    "OddddddddddddduK",  # 30 steel/white bottom cabinet plinth
    "KKKKKKKKKKKKKKKK",  # 31 crisp bottom outline
]


# =============================================================================
# 4. jp-in-sh-flower-cooler (16x32, w=1, h=2)
# Florist glass-door display cooler:
# - White commercial refrigerator frame with 5px+1px 3/4 top housing & condenser vent
# - Sky-blue chilled glass door with diagonal specular glass reflection & silver handle
#   set cleanly on the door stile inside the continuous dark right outline
# - Two interior tiers of colorful flower clusters (pink, yellow, coral-red, white/blue)
#   with crisp green stems descending into florist water buckets
# - Lower white compressor base with cooling louvers & green power indicator LED
# =============================================================================
SH_FLOWER_COOLER_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("coolwhite", 0),  # #5c6480 top-left cooler outline
    "K": ("kuro", 1),       # #201e30 continuous bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # White body & door frame
    "W": ("white", 6),      # #fcfaf4 specular white frame / white flower petal / glint
    "w": ("white", 5),      # #f2eeea lit white cooler frame
    "c": ("coolwhite", 4),  # #dde2e8 mid white panel
    "u": ("coolwhite", 3),  # #c4cad6 shaded frame / bucket rim
    "d": ("coolwhite", 2),  # #a4acbe top vent recess / bucket shade
    "H": ("steel", 5),      # #a8aeb0 sleek vertical silver door handle
    "h": ("steel", 3),      # #646874 silver handle shadow / bucket base
    "v": ("steel", 2),      # #484a58 lower compressor louver slots
    # Sky-blue chilled glass interior
    "I": ("glass", 6),      # #c4e0e4 bright cyan-white glass reflection & chiller shelf
    "i": ("glass", 5),      # #86b8c8 lit sky-blue chilled glass background
    "j": ("glass", 4),      # #5490a8 deeper sky-blue glass interior tint
    "l": ("glass", 3),      # #346a86 cool glass corner shade
    # Flower clusters & stems
    "P": ("pink", 5),       # #f4c8cc bright pastel pink petals
    "p": ("pink", 3),       # #c47088 rose-pink flower mass
    "q": ("pink", 2),       # #984c6a shaded rose flower depth
    "Y": ("yellow", 5),     # #f8eca0 sunny yellow flower highlight
    "y": ("yellow", 3),     # #d4ac38 golden flower petal
    "R": ("red", 5),        # #ee9a6a coral-red blossom highlight
    "r": ("red", 3),        # #b84434 crimson rose mass
    "z": ("orange", 4),     # #e8a448 marigold orange blossom
    "B": ("blue", 5),       # #a0c0e0 blue hydrangea petals
    "G": ("foliage", 5),    # #73b83e bright green stem / LED
    "g": ("foliage", 4),    # #4b8c3c mid green flower stem
    "f": ("foliage", 2),    # #204c2c deep green stem bundle
}

SH_FLOWER_COOLER_ROWS = [
    ".OOOOOOOOOOOOOK.",  # 00 top outline
    ".OwwwwwwwwwwwwK.",  # 01 3/4 white cooler top plane
    ".OwddddddddddwK.",  # 02 3/4 top recessed condenser panel
    ".OwcucucucucuwK.",  # 03 3/4 top condenser louver detail
    ".OwwwwwwwwwwwcK.",  # 04 3/4 top plane front
    ".OWWWWWWWWWWWWK.",  # 05 1px bright white overhang lip
    ".OccccccccccccK.",  # 06 upper header seam
    ".OwIIIIIIIIIIuK.",  # 07 white door top rail + cool cyan interior glow
    ".OwWIiijjjijjuK.",  # 08 sky-blue glass + top-left diagonal glint WI
    ".OwiWPpiYYiRruK.",  # 09 Tier 1 flower crowns: pink, yellow, coral-red
    ".OwPpqpiWYiRrpK.",  # 10 Tier 1 plump flower clusters
    ".OwiqpGgfGfgrgK.",  # 11 Tier 1 upper green stems & leaves behind glass
    ".OwiiGfgiGfgfgK.",  # 12 Tier 1 green flower stems bundled in sky-blue glass
    ".OwiiudhiudhudK.",  # 13 Tier 1 florist water buckets (3 neat buckets)
    ".OwiiuhhiuhhuHK.",  # 14 Tier 1 bucket bases + silver door handle H on right stile
    ".OwIIIIIIIIIIHK.",  # 15 Interior glass shelf + silver door handle H
    ".OwiIiijjjjjlHK.",  # 16 Tier 2 sky-blue glass space + glass sheen I + handle
    ".OwiWBiPPiiYzHK.",  # 17 Tier 2 flower crowns: white-blue, pink, orange-yellow
    ".OwBWBiPpqizyhK.",  # 18 Tier 2 lush flower clusters + handle base h
    ".OwiBGgiqpigzuK.",  # 19 Tier 2 lower petals & green calyces
    ".OwiiGfgGfgiGuK.",  # 20 Tier 2 green flower stems in chilled sky-blue glass
    ".OwiigfgfgiiguK.",  # 21 Tier 2 stems descending into buckets
    ".OwiiudhudiiuuK.",  # 22 Tier 2 florist water buckets
    ".OwlluhhuhllhuK.",  # 23 Tier 2 bucket bases + cool lower glass shade
    ".OwiiiiiiiiiiuK.",  # 24 lower sky-blue glass inner margin
    ".OwwwwwwwwwwwuK.",  # 25 lower white glass-door rail
    ".OddddddddddddK.",  # 26 door-to-base recessed gasket seam
    ".OcccccccccccwK.",  # 27 lower compressor housing panel
    ".OcvvvvvvvvcGwK.",  # 28 dark cooling louver grille + green power LED G
    ".OcvvvvvvvvccuKS",  # 29 second cooling louver slot + right floor shadow
    ".OuuuuuuuuuuudKS",  # 30 sturdy bottom cooler base
    "..KKKKKKKKKKKKSS",  # 31 grounded dark outline & cast shadow
]


# =============================================================================
# 5. jp-in-sh-pass-window (16x32, w=1, h=2, kind=hang, place=roof)
# Bakery tile-workshop pass-through window (plate glass):
# - Projecting 3/4 warm cedar top lintel (y=3..5) & frame stiles
# - Plate-glass pane (with diagonal glass glint) looking into a white ceramic
#   tile workshop wall on the upper/left and a glowing brick/iron bakery oven
#   with warm amber-yellow firelight on the lower-right
# - Narrow pass-through slot above a deep projecting 3/4 wooden service counter
#   (y=20..25) holding two crisp toasted golden-brown bread loaves on a tray
# =============================================================================
SH_PASS_WINDOW_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a dark wood outline
    "K": ("darkwood", 0),   # #140c14 crisp bottom-right outline
    "S": ("asphalt", 1),    # #2a2838 soft wall shadow under counter sill
    # Cedar wooden window frame & service counter
    "C": ("cedar", 6),      # #e6c898 bright projecting lintel / counter lip
    "c": ("cedar", 5),      # #d2ac78 lit cedar 3/4 counter & frame
    "m": ("cedar", 4),      # #b88e5c mid cedar grain
    "u": ("cedar", 3),      # #9a7048 shaded frame upright / counter apron
    "n": ("wood", 3),       # #633f2e under-lintel & corbel bracket wood
    "d": ("wood", 2),       # #4a2e2c deep under-sill shadow & toasted bread outline
    # Plate glass & white tile workshop wall behind glass
    "G": ("glass", 6),      # #c4e0e4 plate glass specular reflection & sash edge
    "W": ("white", 5),      # #f2eeea white workshop wall tiles behind glass
    "w": ("coolwhite", 4),  # #dde2e8 cool-tinted white tile face
    "t": ("tile", 5),       # #92a8b8 soft blue-grey tile grout lines behind glass
    "g": ("glass", 4),      # #5490a8 plate glass corner tint
    # Bakery oven & warm firelight inside workshop
    "B": ("brick", 2),      # #6b2c2b brick oven arch
    "k": ("kuro", 2),       # #2f2e42 cast-iron oven hood
    "r": ("red", 3),        # #b84434 deep oven ember glow
    "z": ("orange", 4),     # #e8a448 warm oven firelight & golden bread crust
    "Z": ("orange", 5),     # #f6cc7c bright oven flame / bread highlight
    "Y": ("yellow", 5),     # #f8eca0 hot oven heart glow
    "e": ("cream", 6),      # #faf3dc crisp parchment bread tray & firelit reflection
    # Baked bread on bottom counter
    "b": ("floorwood", 3),  # #a4662c baked golden-brown bread loaf body
    "a": ("floorwood", 1),  # #5c3020 rich dark-toasted bread crust base
}

SH_PASS_WINDOW_ROWS = [
    "................",  # 00
    "................",  # 01
    ".OOOOOOOOOOOOOK.",  # 02 top outline of projecting wooden header
    ".OCccccccccccmK.",  # 03 3/4 top surface of wooden window lintel
    ".OccmcccccccmcK.",  # 04 3/4 wooden lintel grain
    ".OCCCCCCCCCCCCK.",  # 05 1px bright cedar lintel front lip
    ".OnnnnnnnnnnnnK.",  # 06 upper window frame bar + under-lintel shadow
    ".OcGWtWWtWWtWuK.",  # 07 plate glass glint G + white workshop tile wall
    ".OcWGtWWtWWtWuK.",  # 08 diagonal glass glint + white tile grid
    ".OctGttttttttuK.",  # 09 horizontal tile grout line + glass reflection
    ".OcwWtWWtBBBBuK.",  # 10 white tiles left + brick bakery oven hood right
    ".OcwWtWWBkkkkuK.",  # 11 cast-iron oven upper chamber
    ".OctttttBkrzruK.",  # 12 tile grout + glowing oven mouth opening
    ".OcwWteezrZYZuK.",  # 13 warm amber-yellow oven firelight illuminating tiles
    ".OcwWteezZYZYuK.",  # 14 bright glowing oven hearth fire
    ".OctttetBzzzzuK.",  # 15 warm oven sill inside workshop
    ".OcgwteeeBBBBuK.",  # 16 firelit workshop counter behind glass
    ".OcGGGGGGGGGGuK.",  # 17 lower bevel edge of sliding plate-glass pane
    ".OcddddzezzzzuK.",  # 18 2px open pass-through slot spilling warm oven glow
    ".OcdddeeeeeeeuK.",  # 19 pass-through opening onto service counter
    "OOCcccccccccccOK",  # 20 projecting 3/4 wooden pass-through counter back
    "OCccedZZedZZdcmK",  # 21 two crisp golden bread loaves on white parchment tray!
    "OCccedzbadzbadmK",  # 22 toasted dark-brown crust bases separating both loaves!
    "OCccdeeeeeeeedmK",  # 23 crisp tray front rim resting on wooden counter
    "OCccccccccccccmK",  # 24 deep 3/4 wooden service counter foreground
    "OCCCCCCCCCCCCCCK",  # 25 1px bright cedar counter front lip
    "OuuuuuuuuuuuuunK",  # 26 wooden counter front apron
    "OddnnnnnnnnnnndK",  # 27 counter underside molding
    ".OdnKSSSSSSKndK.",  # 28 twin wooden corbel wall brackets + wall shadow
    "..KKS......SKK..",  # 29 bracket tips
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 6. jp-in-sh-register (16x32, w=1, h=2, kind=floor)
# Shop checkout register on 1-tile counter end unit:
# - Sleek black cash register body (kuro charcoal ramp, pure_black=0)
# - White paper receipt tape on top-left + bright glowing cyan-blue LCD display
# - 3/4 sloped black keypad deck dotted with colorful single-pixel keys
# - Front cash drawer seam with silver key latch
# - Resting on a 1-tile warm cedar & cream-paneled shop counter block with
#   visible 3/4 wooden countertop wrapping around the register
# =============================================================================
SH_REGISTER_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a wooden counter outline
    "K": ("kuro", 0),       # #14121f dark register & counter bottom-right outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Black register body (kuro ramp, non-black)
    "k": ("kuro", 1),       # #201e30 deep black register shadow / screen bezel
    "b": ("kuro", 2),       # #2f2e42 black register front & drawer body
    "a": ("kuro", 3),       # #414257 lit 3/4 black keypad deck & turret top
    "l": ("kuro", 4),       # #575a6c specular bevel edge on black register
    # Bright cyan-blue screen, receipt & colorful keypad dots
    "I": ("glass", 6),      # #c4e0e4 bright cyan screen highlight
    "i": ("glass", 5),      # #86b8c8 glowing blue-cyan LCD screen
    "j": ("blue", 4),       # #6c98cc lower blue LCD screen
    "W": ("white", 6),      # #fcfaf4 receipt paper roll & white key dot
    "v": ("white", 4),      # #e4e0e2 shaded receipt curl
    "Y": ("yellow", 5),     # #f8eca0 yellow function key dot
    "G": ("green", 5),      # #a0dca0 green enter key dot
    "R": ("red", 4),        # #d86a44 coral-red cancel key dot
    "B": ("blue", 5),       # #a0c0e0 blue key dot / counter pen
    "H": ("steel", 6),      # #cdd2d0 silver drawer keyhole latch
    # 1-tile shop counter stand underneath
    "C": ("cedar", 6),      # #e6c898 bright cedar countertop overhang lip
    "c": ("cedar", 5),      # #d2ac78 lit 3/4 cedar countertop surface
    "m": ("cedar", 4),      # #b88e5c mid cedar counter frame
    "u": ("cedar", 3),      # #9a7048 shaded cedar frame
    "d": ("darkwood", 1),   # #22141c under-counter cast shadow
    "E": ("cream", 5),      # #f2e8c4 lit cream shop-counter front panel
    "e": ("cream", 4),      # #e4d6a8 mid cream counter panel
    "f": ("cream", 2),      # #ab9a78 recessed panel bevel
    "n": ("wood", 2),       # #4a2e2c counter kickplate
}

SH_REGISTER_ROWS = [
    "................",  # 00
    ".....KKKKKKK....",  # 01 black LCD display turret top outline
    "..KKKlaaaaalK...",  # 02 receipt housing + 3/4 top of black display turret
    "..KWWkkkkkkkK...",  # 03 white receipt paper W + black screen upper bezel
    "..KWvkIIiiiikK..",  # 04 receipt paper curl + bright glowing blue-cyan screen
    "..KlaaiijjjikK..",  # 05 receipt slot + glowing blue LCD digits
    "..KlakkkkkkkkK..",  # 06 lower screen bezel
    "..KlaWYaBaRalK..",  # 07 3/4 sloped black keypad row 1 (white/yellow/blue/red dots)
    "..KlaWaWaBaGlK..",  # 08 3/4 sloped black keypad row 2 (number & green enter keys)
    "..KlaaWaYaaGGK..",  # 09 3/4 sloped black keypad row 3
    "OOKllllllllllKOO",  # 10 crisp front bevel of black register + counter back corners
    "OCkbbbbbbbbbbkCO",  # 11 black upper base + 3/4 cedar countertop peeking L/R
    "OCkkkkkkkkkkkkcK",  # 12 recessed horizontal cash-drawer top seam
    "OCkbbbbHHbbbbkcK",  # 13 black cash drawer front + silver keyhole latch HH
    "OCkbbbbbbbbbbkcK",  # 14 lower black cash drawer body
    "OCkkkkkkkkkkkkcK",  # 15 register base shadow resting on wooden countertop
    "OCccccccccBcccmK",  # 16 visible 3/4 cedar countertop in front (with blue pen B)
    "OCccccccccccccmK",  # 17 3/4 cedar countertop foreground depth
    "OCCCCCCCCCCCCCCK",  # 18 1px bright cedar countertop front overhang lip
    "OddddddddddddddK",  # 19 1px deep under-counter cast shadow
    "OcmmmmmmmmmmmmuK",  # 20 counter upper wooden rail
    "OcEEEEEEEEEEEfuK",  # 21 recessed cream shopfront panel (top highlight)
    "OcEeeeeeeeeeefuK",  # 22 shop counter panel
    "OcEeeeeeeeeeefuK",  # 23 shop counter panel
    "OcffffffffffffuK",  # 24 horizontal mid-rail bevel
    "OcmmmmmmmmmmmmuK",  # 25 wooden mid-rail
    "OcEeeeeeeeeeefuK",  # 26 lower counter panel
    "OcEeeeeeeeeeefuK",  # 27 lower counter panel
    "OcmfffffffffffuK",  # 28 lower panel bottom bevel
    "OnnnnnnnnnnnnnnK",  # 29 recessed dark-wood kickplate
    "KKKKKKKKKKKKKKKK",  # 30 crisp counter base outline
    ".SSSSSSSSSSSSSS.",  # 31 grounded floor cast shadow
]


# =============================================================================
# 7. jp-in-sh-book-table (32x16, w=2, h=1)
# Bookstore 2-bay flat display island table (평대):
# - 8px deep 3/4 display bed (y=1..8) + 1px bright cedar front lip (y=9)
# - Divided by a center wooden strip (x=15..16) into 2 bays (2칸), holding
#   2 clearly separated horizontal rows x 6 stacks = 12 colorful flat-laid
#   book stacks (y=2..4 back row w/ cream page edges, y=5 dark shadow gap,
#   y=6..8 front row w/ white/cream page edges)!
# - 5px vertical wooden front panel (나무 앞판, y=10..14) + 1px floor shadow (y=15)
# =============================================================================
SH_BOOK_TABLE_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a top-left wood outline
    "K": ("darkwood", 0),   # #140c14 crisp bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    "D": ("darkwood", 1),   # #22141c under-lip shadow & row/stack separation shadow
    # Cedar table frame & wooden front panels
    "C": ("cedar", 6),      # #e6c898 bright front lip highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar rim & front panel top
    "m": ("cedar", 4),      # #b88e5c mid cedar front panel
    "u": ("cedar", 3),      # #9a7048 shaded cedar bevel
    "n": ("wood", 3),       # #633f2e dark wood panel groove
    "d": ("wood", 2),       # #4a2e2c recessed wooden kickboard
    # Stacked book page-block edges & cover colors
    "W": ("white", 6),      # #fcfaf4 crisp white cover / white page block
    "e": ("cream", 5),      # #f2e8c4 cream stacked-page front edge & cover
    "q": ("cream", 3),      # #cdbd92 shaded page-edge thickness
    "R": ("red", 4),        # #d86a44 coral-red book cover highlight
    "r": ("red", 3),        # #b84434 crimson book cover
    "B": ("blue", 5),       # #a0c0e0 sky-blue book cover highlight
    "b": ("blue", 3),       # #4470b0 cobalt book cover
    "N": ("navy", 3),       # #3a468c navy book cover
    "T": ("teal", 4),       # #6cbca0 mint-teal cover highlight
    "t": ("teal", 2),       # #20706c deep teal cover
    "G": ("green", 4),      # #68bc74 emerald cover highlight
    "g": ("foliage", 3),    # #2f6a36 forest-green cover
    "Y": ("yellow", 5),     # #f8eca0 bright yellow cover highlight
    "y": ("yellow", 3),     # #d4ac38 mustard cover
    "P": ("pink", 4),       # #e09aa8 pastel pink cover
    "p": ("pink", 2),       # #984c6a rose cover
}

SH_BOOK_TABLE_ROWS = [
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOK.",  # 00 top outline
    ".OCccccccccccccccccccccccccccmK.",  # 01 raised wooden back rim of 2-bay display table
    ".OcRRrDNNbDYYycmTTtDPPpDGGgDmuK.",  # 02 Back row book covers (coral, navy, yellow | teal, pink, green)
    ".OcrWeDNBeDygycmtWeDpeeDgYgDmuK.",  # 03 Back row cover obi motifs (no letters)
    ".OceeqDeeqDWWqcmeeqDWWqDeeqDmuK.",  # 04 Back row 1px cream/white page-stack front thickness!
    ".OcDDDDDDDDDDDcmDDDDDDDDDDDDmuK.",  # 05 Crisp 1px shadow gap separating back stacks from front stacks!
    ".OcBBbDeeeDGGgcmYYyDRRrDWWWDmuK.",  # 06 Front row book covers (sky, cream, green | yellow, red, white)
    ".OcbWbDeReDgYgcmyNyDrWrDWbWDmuK.",  # 07 Front row cover bands & color blocks
    ".OcWWqDeeqDWWqcmeeqDWWqDeeqDmuK.",  # 08 Front row 1px white/cream page-stack front thickness!
    ".OCCCCCCCCCCCCCCCCCCCCCCCCCCCCK.",  # 09 1px bright cedar front lip (9px 3/4 top!)
    ".ODDDDDDDDDDDDDDDDDDDDDDDDDDDDK.",  # 10 1px crisp under-lip cast shadow
    ".OcccccccccccccmuccccccccccccuK.",  # 11 2-bay wooden front panel (lit top rail)
    ".OcmmmmmmmmmmmnmucmmmmmmmmmmnuK.",  # 12 2-bay recessed cedar front panels
    ".OcuuuuuuuuuuunmucuuuuuuuuuunuKS",  # 13 wooden front panel lower bevel + right shadow
    ".OddddddddddddddddddddddddddddKS",  # 14 dark wood recessed kickboard plinth
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKSS",  # 15 grounded base outline & floor shadow
]


# =============================================================================
# 8. jp-in-sh-bread-table (32x16, w=2, h=1)
# Bakery low 2-bay entrance display table (빵 매대):
# - 8px deep 3/4 warm honey-wood tabletop (y=1..8) + 1px bright front lip (y=9)
# - Two distinct dark-wood bakery trays lined with cream parchment paper:
#   * Left tray (x=3..14): 6 individually separated plump round golden buns
#   * Right tray (x=17..28): 2 distinct golden crusty loaves w/ diagonal flour
#     slashes + 1 round roll on crisp cream parchment
# - Cozy vertical-slat wooden front apron (나무 앞판, y=11..13) + corner legs (y=14)
# =============================================================================
SH_BREAD_TABLE_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a top-left wood outline
    "K": ("darkwood", 0),   # #140c14 bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Table wood & bakery wainscot front panel
    "C": ("cedar", 6),      # #e6c898 bright front lip highlight
    "c": ("cedar", 5),      # #d2ac78 lit wood tabletop & corner posts
    "m": ("floorwood", 4),  # #c48a48 warm honey-wood front slat
    "u": ("floorwood", 3),  # #a4662c mid honey-wood slat / baked bread midtone
    "n": ("wood", 3),       # #633f2e vertical slat groove / under-lip shadow
    "d": ("darkwood", 2),   # #331e22 dark walnut bread-tray rim
    # Parchment liner & golden-brown baked breads
    "W": ("cream", 6),      # #faf3dc crisp parchment liner & flour slash highlight
    "e": ("cream", 4),      # #e4d6a8 shaded parchment floor separating breads!
    "Y": ("yellow", 5),     # #f8eca0 golden glazed crust specular glint
    "Z": ("orange", 5),     # #f6cc7c warm golden bread top
    "z": ("orange", 4),     # #e8a448 baked orange-brown crust
    "b": ("floorwood", 2),  # #804818 rich toasted brown crust base
    "a": ("wood", 2),       # #4a2e2c toasted shadow under each loaf
}

SH_BREAD_TABLE_ROWS = [
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOK.",  # 00 top outline
    ".OCccccccccccccccccccccccccccmK.",  # 01 3/4 wooden tabletop back edge
    ".OcddddddddddddcmdddddddddddduK.",  # 02 Twin dark-wood bread tray back rims (left & right)
    ".OcdYZeYZeYZeWdcmdWZzWzeWYzeduK.",  # 03 Left: 3 separated round buns | Right: Loaf #1 & top roll
    ".OcdzbezbezbeedcmdzbbbaezzbeduK.",  # 04 Crisp toasted bases & parchment spacing e between buns!
    ".OcdeYZeYZeYZedcmdWeWZzWzeWWduK.",  # 05 Left: 3 offset front round buns | Right: Loaf #2 on parchment
    ".OcdezbezbezbWdcmdWezbbbaeWWduK.",  # 06 Crisp toasted bases & white parchment corners W!
    ".OcddddddddddddcmdddddddddddduK.",  # 07 Twin dark-wood bread tray front rims
    ".OcccccccccccccccccccccccccccmK.",  # 08 Foreground 3/4 wooden tabletop ledge
    ".OCCCCCCCCCCCCCCCCCCCCCCCCCCCCK.",  # 09 1px bright front tabletop lip
    ".OnnnnnnnnnnnnnnnnnnnnnnnnnnnnK.",  # 10 1px under-lip cast shadow
    ".OcmmnmmnmmnmmncmmnmmnmmnmmncuK.",  # 11 Bakery vertical-slat wooden front apron (나무 앞판)
    ".OcmunmunmunmuncmunmunmunmuncuK.",  # 12 Warm honey-wood vertical wainscot slats
    ".OcuunuunuunuuncuunuunuunuuncuKS",  # 13 Lower wooden apron rail + right floor shadow
    ".OcnnKSSSSSSSSKccKSSSSSSSSKnnuKS",  # 14 Sturdy corner & center table legs + under-table shadow
    "..KKK..........KK..........KKKSS",  # 15 Grounded leg bases & shadow
]


# =============================================================================
# 9. jp-in-sh-dispense-counter (32x16, w=2, h=1)
# Pharmacy back-room 2-bay dispensing / compounding counter (조제대):
# - Clean white countertop (y=2..8 + y=9 bright white lip), with bottle tops
#   breaking the top silhouette at y=0..1
# - Left: 2 clearly separated amber-brown medicine bottles (with white gap
#   between them, white caps, amber glints & prescription labels)
# - Center: crisp stoneware-rimmed ceramic mortar & angled pestle (막자사발)
#   outlined cleanly against the white counter with herbal green powder inside
# - Right: 2 translucent sky-cyan glass reagent jars (cork stopper & silver lid)
# - Front face (y=11..14): 2 rows x 7 columns = 14 miniature wooden apothecary
#   drawers, each with its own 1px white label/knob card!
# =============================================================================
SH_DISPENSE_COUNTER_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("coolwhite", 0),  # #5c6480 white counter top-left outline
    "K": ("kuro", 1),       # #201e30 crisp bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # White porcelain/melamine countertop
    "W": ("white", 6),      # #fcfaf4 specular white lip, bottle caps, mortar rim & drawer labels
    "w": ("white", 5),      # #f2eeea lit white countertop surface
    "s": ("coolwhite", 4),  # #dde2e8 subtle shaded white surface
    "u": ("coolwhite", 3),  # #c4cad6 bottle contact shadow on white top / mortar belly
    "d": ("coolwhite", 1),  # #8088a0 crisp mortar & bottle outline against white top
    "q": ("concrete", 2),   # #706a80 dark stoneware mortar rim & shadow crease
    # Amber-brown medicine bottles (left)
    "Z": ("orange", 4),     # #e8a448 amber glass specular glint
    "b": ("floorwood", 2),  # #804818 rich amber-brown medicine glass
    "a": ("floorwood", 1),  # #5c3020 dark amber bottle shadow
    "e": ("cream", 6),      # #faf3dc tiny prescription label on amber bottle & pestle
    # Mortar & pestle (center) + Clear/cyan glass jars (right)
    "g": ("green", 3),      # #3c9858 herbal compound trace inside mortar
    "I": ("glass", 6),      # #c4e0e4 bright glass jar highlight
    "i": ("glass", 5),      # #86b8c8 translucent cyan glass jar body
    "j": ("glass", 3),      # #346a86 glass jar outline/edge
    "H": ("steel", 5),      # #a8aeb0 silver jar lid
    "p": ("pink", 4),       # #e09aa8 pastel tablets visible inside glass jar
    # Wooden apothecary mini-drawer grid (front)
    "c": ("cedar", 5),      # #d2ac78 lit cedar mini-drawer face & cork stopper
    "m": ("cedar", 4),      # #b88e5c mid cedar mini-drawer face
    "n": ("wood", 3),       # #633f2e dark drawer seam
    "x": ("darkwood", 1),   # #22141c deep drawer intersection shadow
}

SH_DISPENSE_COUNTER_ROWS = [
    "....WW...............cc.........",  # 00 tall amber bottle cap WW & cork stopper cc breaking silhouette
    ".OOOdWOwwOOOOOOOOOOOjcmjOOOHHOK.",  # 01 counter back outline + Bottle #1 neck, Jar #1 cork, Jar #2 lid
    ".OwZbaawWWOwwwwwwcedjIIjwwjIijK.",  # 02 Bottle #1, white gap, Bottle #2 cap WW, pestle tip ce, 2 jars!
    ".OwbeabwZbawqWWWqcdwjppjwwjIijK.",  # 03 Bottle #1 label, gap w, Bottle #2, crisp mortar rim + pestle!
    ".OwbeabwbeaqWgggWqwwjiijwwjiijK.",  # 04 Both amber bottles separated! Mortar hollow w/ green herb ggg
    ".OwbaaawbaawqWWuqdwwjuujwwjiijK.",  # 05 Amber bases, rounded mortar bowl qWWuq, Jar #1 base
    ".OwwuuuwwuuuwwqqwwwwuuuuwwjuujK.",  # 06 Contact shadows grounding all 4 bottles & mortar on white top
    ".OwwwwwwwwwwwwwwwwwwwwwwwwwwwsK.",  # 07 Clean foreground expanse of 3/4 white compounding counter
    ".OwwwwwwwwwwwwwwwwwwwwwwwwwwwsK.",  # 08 White countertop depth
    ".OWWWWWWWWWWWWWWWWWWWWWWWWWWWsK.",  # 09 1px bright white countertop overhang lip
    ".OxxxxxxxxxxxxxxxxxxxxxxxxxxxxK.",  # 10 1px crisp under-counter cast shadow
    ".OcWmncWmncWmncWmncWmncWmncWmnK.",  # 11 Row 1 of 7 apothecary mini-drawers (each w/ white label W)
    ".OnnnxnnnxnnnxnnnxnnnxnnnxnnnxK.",  # 12 Horizontal drawer seam separating upper & lower mini-drawers
    ".OcWmncWmncWmncWmncWmncWmncWmnKS",  # 13 Row 2 of 7 apothecary mini-drawers (14 drawers total)
    ".OnnnxnnnxnnnxnnnxnnnxnnnxnnnxKS",  # 14 Cabinet bottom base seam + right cast shadow
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKSS",  # 15 Grounded dark outline & floor shadow
]


# =============================================================================
# 10. jp-in-sh-paper-table (32x16, w=2, h=1)
# Florist back-room 2-bay wrapping workbench (포장지 작업대):
# - 8px deep 3/4 natural wood workbench top (나무 상판, y=1..8) + 1px bright lip (y=9)
# - Left: cylindrical pastel-pink wrapping paper roll (with spiral end core,
#   under-roll shadow & unrolled pink sheet flap)
# - Center: cylindrical sky-blue wrapping paper roll (offset 1px forward with
#   spiral core end & unrolled sky-blue sheet flap)
# - Right: upright cylindrical crimson-red ribbon spool (crisp 4px circular
#   wooden top flange w/ spindle hole, 4px wound red ribbon barrel, bottom
#   flange, and curly trailing red ribbon tail) beside tiny silver shears!
# - Front (y=10..14): sturdy wooden workbench apron w/ 2 utility drawers, legs,
#   and recessed lower shelf holding a spare kraft roll in shadow
# =============================================================================
SH_PAPER_TABLE_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("wood", 1),       # #33202a top-left wood outline
    "K": ("darkwood", 0),   # #140c14 bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    "D": ("darkwood", 1),   # #22141c under-lip shadow & paper roll / spool core hole
    # Natural wood tabletop, workbench apron & legs
    "C": ("cedar", 6),      # #e6c898 bright front lip highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar tabletop plank
    "m": ("cedar", 4),      # #b88e5c mid cedar tabletop grain
    "u": ("cedar", 3),      # #9a7048 plank seam / workbench apron
    "n": ("wood", 3),       # #633f2e shaded workbench apron & contact shadow on wood
    "d": ("wood", 2),       # #4a2e2c deep under-bench recess
    "k": ("cream", 2),      # #ab9a78 spare kraft roll stored on lower shelf
    # Pastel-pink wrapping paper roll (left)
    "P": ("pink", 5),       # #f4c8cc bright pastel pink roll highlight
    "p": ("pink", 4),       # #e09aa8 mid pink wrapping paper sheet
    "q": ("pink", 2),       # #984c6a shaded pink cylinder bottom
    # Sky-blue wrapping paper roll (center)
    "I": ("glass", 6),      # #c4e0e4 bright sky-cyan roll highlight
    "B": ("blue", 5),       # #a0c0e0 sky-blue paper sheet
    "b": ("blue", 4),       # #6c98cc mid sky-blue cylinder
    "v": ("blue", 2),       # #2c4c90 shaded sky-blue cylinder underside
    # Red ribbon spool & silver florist shears (right)
    "E": ("cream", 6),      # #faf3dc spool top circular flange & spiral paper edge
    "e": ("cream", 4),      # #e4d6a8 shaded spool flange
    "R": ("red", 4),        # #d86a44 bright red satin ribbon highlight
    "r": ("red", 3),        # #b84434 crimson ribbon barrel & trailing tail
    "a": ("red", 2),        # #8e2a30 deep crimson ribbon shade
    "H": ("steel", 6),      # #cdd2d0 silver scissor blades
    "h": ("steel", 3),      # #646874 scissor pivot / drawer pulls
}

SH_PAPER_TABLE_ROWS = [
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOK.",  # 00 top outline
    ".OCcccccccccmccccccccccmnnnnccK.",  # 01 3/4 natural wood top + spool top outline nnnn
    ".OcEPPPPPPPcmccccccccccnEEeencK.",  # 02 Pink roll top (left) + crisp circular spool top flange!
    ".OcEDppppppcmEIIIIIIcHHnEDeencK.",  # 03 Pink roll core D | Sky roll top | shears HH | spool spindle D
    ".OcEqqqqqqqcmEDbbbbbcchnRRrancK.",  # 04 Pink cylinder shade | Sky roll core D | 4px red ribbon cylinder!
    ".OcnpPPPPppnmuEvvvvvcRrnRRrancK.",  # 05 Unrolled pink sheet | Sky cylinder shade | ribbon unwinding off spool!
    ".OcccppppppncmmBBBBBBrrnEeennmK.",  # 06 Pink paper flap | Unrolled sky-blue sheet | spool bottom flange!
    ".OccccccccccmmmBBBBBBnrrcmnnnmK.",  # 07 Sky-blue paper flap + curly red ribbon tail rr + spool shadow
    ".OcmccccccccccccccccccrrmccccmK.",  # 08 Foreground 3/4 wooden tabletop grain + ribbon tip rr
    ".OCCCCCCCCCCCCCCCCCCCCCCCCCCCCK.",  # 09 1px bright cedar workbench front lip
    ".ODDDDDDDDDDDDDDDDDDDDDDDDDDDDK.",  # 10 1px under-lip cast shadow
    ".OcuuuuuuhhuuuuuunmuuuuuhhuuunK.",  # 11 Workbench wooden front apron w/ twin drawer pulls hh
    ".OcnnnnnnnnnnnnnnnmnnnnnnnnnnnK.",  # 12 Workbench front apron lower rail
    ".OcuuudkkkkkkkddddnuudddddduunKS",  # 13 Sturdy legs + lower shelf holding spare kraft roll kkkkkkk
    ".OcuunKKKKKKKKKKKKnuuKKKKKKuunKS",  # 14 Grounded workbench legs (left, center, right)
    "..KKKK............KKK......KKKSS",  # 15 Leg floor shadows
]


SPRITES: dict[str, tuple[tuple[int, int], dict[str, tuple[str, int]], list[str]]] = {
    "jp-in-sh-bookshelf": ((16, 32), SH_BOOKSHELF_LEGEND, SH_BOOKSHELF_ROWS),
    "jp-in-sh-crate-stack": ((16, 32), SH_CRATE_STACK_LEGEND, SH_CRATE_STACK_ROWS),
    "jp-in-sh-drug-shelf": ((16, 32), SH_DRUG_SHELF_LEGEND, SH_DRUG_SHELF_ROWS),
    "jp-in-sh-flower-cooler": ((16, 32), SH_FLOWER_COOLER_LEGEND, SH_FLOWER_COOLER_ROWS),
    "jp-in-sh-pass-window": ((16, 32), SH_PASS_WINDOW_LEGEND, SH_PASS_WINDOW_ROWS),
    "jp-in-sh-register": ((16, 32), SH_REGISTER_LEGEND, SH_REGISTER_ROWS),
    "jp-in-sh-book-table": ((32, 16), SH_BOOK_TABLE_LEGEND, SH_BOOK_TABLE_ROWS),
    "jp-in-sh-bread-table": ((32, 16), SH_BREAD_TABLE_LEGEND, SH_BREAD_TABLE_ROWS),
    "jp-in-sh-dispense-counter": ((32, 16), SH_DISPENSE_COUNTER_LEGEND, SH_DISPENSE_COUNTER_ROWS),
    "jp-in-sh-paper-table": ((32, 16), SH_PAPER_TABLE_LEGEND, SH_PAPER_TABLE_ROWS),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = {it["id"]: it for it in spec["items"]}
    if set(spec_items.keys()) != set(SPRITES.keys()):
        missing = set(spec_items.keys()) - set(SPRITES.keys())
        extra = set(SPRITES.keys()) - set(spec_items.keys())
        raise RuntimeError(f"Spec mismatch: missing={missing}, extra={extra}")

    for item in spec["items"]:
        sid = item["id"]
        expected = (item["w"] * 16, item["h"] * 16)
        size, legend, rows = SPRITES[sid]
        if size != expected:
            raise ValueError(f"{sid}: size {size} != spec {expected}")
        img = render_grid(rows, legend, ramps, expected, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected[0]}x{expected[1]})")


if __name__ == "__main__":
    main()
