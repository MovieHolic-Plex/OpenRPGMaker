#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b20 (10 underground / subway tunnel / sewer maintenance items)
Palette: harness/object-gen-v2/palettes/fable-city.json (locked, pv=0, av=0, pure_black=0)

Every sprite is individually hand-authored via explicit pixel grids (zero box34 /
framed_rect templates), enforcing Form-Class Physical-Depth 3/4 orthographic perspective,
top-left specular highlights -> weathered underground textures -> bottom-right shadow volume.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "jp_city-b20.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b20_out"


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
# 1. jp-in-ug-hatch-down (16x16, w=1, h=1)
# Floor maintenance shaft hatch descending via iron ladder:
# - Raised 3/4 square steel/concrete curb coaming with crisp diagonal yellow &
#   charcoal hazard stripes around the perimeter
# - Visible 2px 3/4 north concrete/steel inner shaft liner dropping sharply into
#   an unmistakable abyssal dark pit
# - Twin vertical steel ladder rails (x=5, 10) + 3 horizontal rungs (y=5, 7, 9)
#   stepping down from bright near the rim into dim metallic shadow in the abyss
# - 2px front steel coaming riser + grounded floor shadow
# =============================================================================
UG_HATCH_DOWN_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("kuro", 1),       # #201e30 top-left outer steel rim outline
    "K": ("kuro", 0),       # #14121f abyssal pit darkness & bottom-right outline
    "p": ("ink", 0),        # #1a1226 deep shaft interior shadow
    "S": ("asphalt", 0),    # #1c1a2c floor contact shadow
    # Diagonal hazard rim (yellow & kuro)
    "Y": ("yellow", 5),     # #f8eca0 specular yellow hazard stripe highlight
    "y": ("yellow", 4),     # #ecd060 bright yellow hazard paint
    "z": ("yellow", 2),     # #aa8024 weathered/scuffed yellow bevel
    "k": ("kuro", 2),       # #2f2e42 charcoal hazard stripe
    "b": ("kuro", 3),       # #414257 lit charcoal stripe top
    # Steel shaft coaming, inner north shaft wall & descending iron ladder
    "H": ("steel", 6),      # #cdd2d0 bright top rung & front steel inner lip
    "s": ("steel", 5),      # #a8aeb0 lit ladder rail & top corner bolts
    "m": ("steel", 4),      # #848a92 mid ladder rung / steel coaming front
    "d": ("steel", 3),      # #646874 inner north shaft liner & deeper rail
    "w": ("steel", 2),      # #484a58 shaded shaft liner & lower rung
    "v": ("steel", 1),      # #30303f deepest fading rung in abyss
    "r": ("cha", 3),        # #77423a subtle rust scuff on front steel riser
}

UG_HATCH_DOWN_ROWS = [
    ".OOOOOOOOOOOOOK.",  # 00 outer curb back outline
    ".OsYybkYybkYybsK",  # 01 3/4 back hazard rim + corner bolts s
    ".OybkYybkYybkYyK",  # 02 diagonal yellow/black hazard rim
    ".OkdddddddddddkK",  # 03 3/4 north inner shaft concrete/steel liner top
    ".OYwdwsppppdwdbK",  # 04 3/4 north shaft wall receding into dark pit
    ".OywKsHHHHmsKkyK",  # 05 dark abyss + top bright iron ladder rung!
    ".ObkKsKKKKdsKYyK",  # 06 deep abyssal darkness around ladder rails
    ".OYyKsmmmmwsKbkK",  # 07 2nd iron ladder rung stepping down into pit
    ".OybKdKKKKwdKYyK",  # 08 deep dark shaft abyss
    ".OkYKwvvvvvwKkyK",  # 09 3rd dim iron rung disappearing into darkness!
    ".OYyKKKKKKKKKbkK",  # 10 pure dark shaft bottom opening
    ".OybHHHHHHHHHkyK",  # 11 1px bright steel south inner rim lip
    ".OkybkyybkyybzyK",  # 12 3/4 south hazard rim top
    ".OszzzzzzzzzzzsK",  # 13 front hazard bevel edge + corner bolts
    ".OwwwrwmmwrwwwwK",  # 14 3/4 vertical front steel curb riser w/ rust
    "..KKKKKKKKKKKKSS",  # 15 grounded outline & floor shadow
]


# =============================================================================
# 2. jp-in-ug-emergency-phone (16x32, w=1, h=2, kind=hang, place=roof)
# Wall-mounted tunnel emergency telephone cabinet:
# - Rigid galvanized steel conduit pipe descending from ceiling with wall clamp
#   and clean flange entry on the 3/4 cabinet roof
# - Rich crimson-red glowing emergency beacon dome on top-right of cabinet
# - Class A projecting 4px+1px 3/4 weathered cream steel cabinet top
# - Bold red emergency stripe across upper housing
# - Recessed glass-window door revealing a distinct charcoal telephone handset
#   (earpiece cup, grip, mouthpiece cup + coiled cord) + silver door handle
# =============================================================================
UG_EMERGENCY_PHONE_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("kuro", 2),       # #2f2e42 top-left steel/cabinet outline
    "K": ("kuro", 0),       # #14121f crisp bottom-right outline
    "S": ("asphalt", 1),    # #2a2838 tunnel wall drop shadow
    # Conduit pipe & silver hardware
    "H": ("steel", 6),      # #cdd2d0 bright pipe highlight & door handle
    "s": ("steel", 4),      # #848a92 mid galvanized conduit pipe
    "d": ("steel", 2),      # #484a58 shaded conduit pipe / beacon base collar
    # Glowing red beacon lamp & red emergency band
    "W": ("yellow", 5),     # #f8eca0 hot glowing beacon center spark
    "R": ("red", 4),        # #d86a44 bright glowing red beacon & stripe glint
    "r": ("red", 3),        # #b84434 vivid crimson emergency stripe & beacon dome
    "a": ("red", 2),        # #8e2a30 deep crimson stripe midtone / dome shade
    "q": ("red", 1),        # #641a30 dark crimson bevel
    # Faded/weathered cream cabinet body
    "C": ("cream", 6),      # #faf3dc bright 3/4 front overhang lip
    "c": ("cream", 5),      # #f2e8c4 lit cream 3/4 top & left door stile
    "e": ("cream", 4),      # #e4d6a8 faded cream enamel front & top
    "m": ("cream", 3),      # #cdbd92 weathered cream shade & warm beacon glow on top
    "u": ("cream", 2),      # #ab9a78 recessed door bevel & grime
    "n": ("cha", 4),        # #95593f tiny rust/weathering fleck
    # Interior recess window & dark telephone handset silhouette
    "G": ("glass", 6),      # #c4e0e4 glass window corner glint
    "g": ("glass", 4),      # #5490a8 tinted window interior background
    "i": ("glass", 3),      # #346a86 shaded interior recess behind handset
    "k": ("kuro", 1),       # #201e30 dark telephone handset mass & cord
    "b": ("kuro", 3),       # #414257 subtle handset plastic specular edge
}

UG_EMERGENCY_PHONE_ROWS = [
    "....OHsdK.......",  # 00 ceiling steel conduit pipe descending
    "....OHsdK.......",  # 01 conduit pipe
    "...OsHsdKs......",  # 02 bolted wall clamp strap securing pipe
    "....OHsdK.OO....",  # 03 pipe + red emergency beacon dome top outline
    "....OHsdKOrraK..",  # 04 crimson beacon dome upper curve
    "....OHsdKrRWrK..",  # 05 glowing red emergency beacon lamp (ON!)
    "....OHsdKddddK..",  # 06 pipe + steel beacon base collar
    "..OOOHsdKddOOOK.",  # 07 cabinet back outline joined cleanly by pipe & lamp
    "..OccssdkeeeecK.",  # 08 3/4 cream cabinet top plane w/ pipe gland
    "..OcccccccccmcK.",  # 09 3/4 cream cabinet top plane (clean flat surface!)
    "..OceeeeeeeeemK.",  # 10 3/4 top plane front
    "..OCCCCCCCCCCmK.",  # 11 1px bright cream front lip (4px+1px 3/4 top)
    "..OuuuuuuuuuunK.",  # 12 1px under-lip eave shadow + rust speck
    "..ORrrrrrrrrraK.",  # 13 bold red emergency header band (lit top)
    "..OraaaaaaaaaqK.",  # 14 bold red emergency header band
    "..OceuuuuuuuueK.",  # 15 recessed cabinet door top seam
    "..OcuGGggggiumK.",  # 16 glass inspection window w/ top-left glint GG
    "..OcuGgbkkbiumK.",  # 17 handset upper earpiece cup inside window!
    "..OcuggkkkkiumK.",  # 18 chunky dark earpiece mass
    "..OcuggiibkiumK.",  # 19 curved handset grip handle
    "..OcuggiibkiHmK.",  # 20 handset grip + bright silver door handle H
    "..OcuggkkkkkHmK.",  # 21 handset lower mouthpiece cup + handle H
    "..OcuggbkkbidmK.",  # 22 handset mouthpiece base + handle shadow d
    "..OcuigikikiimK.",  # 23 coiled black handset cord hanging below!
    "..OcuuuuuuuuunK.",  # 24 lower door recess bevel + weathered rust speck
    "..OceeeeeememmK.",  # 25 lower faded cream cabinet apron
    "..ORraaaaaaaaqK.",  # 26 narrow lower red emergency stripe
    "..OmmmmmmmmmmnK.",  # 27 weathered bottom cabinet edge
    "..KKKKKKKKKKKKKS",  # 28 crisp bottom cabinet outline + wall shadow
    "...SSdKSSSSdKSS.",  # 29 twin lower wall mounting tabs & drop shadow
    "....SSSSSSSSSS..",  # 30 soft wall cast shadow
    "................",  # 31
]


# =============================================================================
# 3. jp-in-ug-grate (16x32, w=1, h=2)
# Rusty iron bar grate footbridge spanning a dark underground water channel:
# - Heavy riveted & rusted side steel curb plates along West (x=1..2) & East (x=13..14)
# - North & South threshold steel end-plates with worn specular steel bolts and
#   3/4 vertical front girder thickness at the South abutment (y=28..30)
# - Three crisp longitudinal North-South rusty iron bars (x=5, 8, 11) separated by
#   wide 2px dark sewer water channels (x=3..4, 6..7, 9..10, 12) with subtle cyan
#   water current ripples glinting underneath!
# =============================================================================
UG_GRATE_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("kuro", 1),       # #201e30 outer steel girder outline
    "K": ("kuro", 0),       # #14121f deep shadow under cross-bars & bottom outline
    # Rusty iron & steel girders / bars
    "W": ("steel", 6),      # #cdd2d0 specular worn-metal glint on bolts & front lip
    "H": ("steel", 5),      # #a8aeb0 lit steel tread & N-S bar highlight
    "s": ("steel", 4),      # #848a92 mid iron bar & side curb plate
    "d": ("steel", 2),      # #484a58 shaded steel bar & cross-rod
    "v": ("steel", 1),      # #30303f dark steel bearing pad underside
    "R": ("cha", 5),        # #b47a4c lit orange-brown rust patch on top surface
    "r": ("cha", 4),        # #95593f mid rust corrosion on iron bars & side plates
    "n": ("cha", 3),        # #77423a deep rust pitting & front girder face
    "b": ("cha", 2),        # #5a2e33 dark wet rust near water
    # Dark sewer channel water visible between N-S bars
    "w": ("glass", 0),      # #0e1630 deep dark channel water
    "t": ("teal", 0),       # #0c2a34 dark murky sewer water tone
    "g": ("teal", 1),       # #144a50 subtle dark water current ripple
    "i": ("teal", 3),       # #3c9888 crisp tiny sewer water glint between iron bars!
}

UG_GRATE_ROWS = [
    ".OOOOOOOOOOOOOO.",  # 00 north threshold abutment edge
    ".OWssRssssWssrO.",  # 01 north steel landing plate w/ bright rivets W & rust R
    ".OdrddddddddnbK.",  # 02 north threshold inner drop bevel
    ".OHKKsKKrKKsKsnK",  # 03 1px under-lip shadow over water + 3 N-S bars (x=5,8,11)
    ".OsdwwswwrwtwrnK",  # 04 2px dark water channels between N-S bars (x=5,8,11)!
    ".OrdwtHwgswwwsnK",  # 05 rusty side curb plates + dark murky water g
    ".OWdwiswwswtwrdK",  # 06 water glint i shining through left water gap!
    ".OsdwwrwwswtgsnK",  # 07 N-S iron bars spanning dark water channel
    ".OsddsHsRsHsdrdK",  # 08 transverse iron cross-bearer tying N-S bars
    ".OrdKKsKKrKKsKrnK"[0:16],  # placeholder replaced cleanly below
    ".OHdwwswwswtwsnK",  # 10 N-S bars + wide 2px dark water gaps
    ".OsdwtrwwswiwrdK",  # 11 water glint i shining through right water gap!
    ".OrdgtswgswtwsnK",  # 12 murky current g between bars
    ".OsdwwHwwrwwwrnK",  # 13 N-S rusty bars
    ".OWdwwswwswtwsdK",  # 14 side plate rivet W + N-S bars
    ".OrddsRsHsRsdsdK",  # 15 center transverse iron cross-bearer
    ".OsdKKrKKsKKrKsnK"[0:16],  # placeholder replaced cleanly below
    ".OsdwtswwswgwrnK",  # 17 N-S bars + dark water below
    ".OHdwwswwiwtwsdK",  # 18 water glint i in center water channel!
    ".OrdwtrwwswtwrnK",  # 19 N-S rusty bars
    ".OsdwwswwswgwsnK",  # 20 N-S bars
    ".OWdwtswwrwwwrdK",  # 21 side plate rivet W + N-S bars
    ".OsddsHsRsHsdrdK",  # 22 lower transverse cross-bearer
    ".OrdKKsKKrKKsKrnK"[0:16],  # placeholder replaced cleanly below
    ".OHdwwrwwswiwrdK",  # 24 N-S bars + water glint i
    ".OsdgtswwrwtwsnK",  # 25 N-S bars approaching south sill
    ".OrdwwswwswwwrnK",  # 26 N-S bars meeting south end-plate
    ".OHssRssssHrsrO.",  # 27 south steel landing plate top (3/4 plane)
    ".OWWHssRssWHsrK.",  # 28 1px bright worn steel front edge lip
    ".OdnnbddddbnnbK.",  # 29 3/4 vertical front steel girder thickness w/ rust
    ".OvvKvvvvvvKvvK.",  # 30 abutment bearing pads & under-bridge shadow
    ".KKKKKKKKKKKKKK.",  # 31 grounded south abutment base
]
UG_GRATE_ROWS[9] =  ".OrdKKsKKrKKsrnK"
UG_GRATE_ROWS[16] = ".OsdKKrKKsKKrsnK"
UG_GRATE_ROWS[23] = ".OrdKKsKKrKKsrnK"


# =============================================================================
# 4. jp-in-ug-panel (16x32, w=1, h=2)
# Industrial grey steel electrical distribution cabinet (1.8m):
# - 5px flat 3/4 steel top plane (y=1..5) + 1px bright front overhang lip (y=6)
#   + 1px crisp under-eave shadow (y=7)
# - Recessed front door featuring glowing RED (ON) and GREEN indicator lamps,
#   crisp yellow warning triangle (lightning hazard, zero text), silver latch
#   handle, and 3 lower ventilation louver slots
# - Heavily rusted steel plinth base at bottom
# =============================================================================
UG_PANEL_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("steel", 1),      # #30303f top-left steel cabinet outline
    "K": ("kuro", 0),       # #14121f crisp bottom-right dark outline
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Grey steel cabinet body
    "H": ("steel", 6),      # #cdd2d0 bright 1px front lip & silver handle
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 steel top & left cabinet bevel
    "m": ("steel", 4),      # #848a92 mid grey steel cabinet & door face
    "d": ("steel", 3),      # #646874 shaded steel right stile & top panel seam
    "w": ("steel", 2),      # #484a58 recessed door groove & louver bevel
    "v": ("kuro", 1),       # #201e30 deep under-eave shadow & vent slots
    # Indicator lamps (Red ON, Green indicator) & Yellow warning triangle
    "L": ("orange", 5),     # #f6cc7c glowing red indicator hot center
    "R": ("red", 4),        # #d86a44 glowing red indicator ring
    "r": ("red", 2),        # #8e2a30 subtle red glow halo on steel door
    "G": ("green", 4),      # #68bc74 crisp green indicator lamp
    "g": ("green", 2),      # #247048 green lamp bezel
    "Y": ("yellow", 5),     # #f8eca0 bright yellow hazard triangle peak
    "y": ("yellow", 4),     # #ecd060 yellow warning triangle fill
    "z": ("yellow", 2),     # #aa8024 triangle border
    # Rust corrosion along bottom plinth
    "c": ("cha", 4),        # #95593f orange-brown rust patch
    "n": ("cha", 3),        # #77423a crusty rust corrosion at base
    "b": ("cha", 2),        # #5a2e33 dark damp rust along bottom seam
}

UG_PANEL_ROWS = [
    ".OOOOOOOOOOOOOK.",  # 00 top back outline
    ".OsssssssssssmK.",  # 01 3/4 steel top plane (back highlight)
    ".OsmdmmmmmdmmsK.",  # 02 3/4 steel top w/ conduit knockout caps d
    ".OsmmmmmmmmmmsK.",  # 03 3/4 steel top plane mid
    ".OmmmmmmmmmmmdK.",  # 04 3/4 steel top plane
    ".OsssssssssssmK.",  # 05 3/4 steel top near front edge
    ".OHHHHHHHHHHHmK.",  # 06 1px bright front overhang lip!
    ".OvvvvvvvvvvvvK.",  # 07 1px crisp under-eave shadow!
    ".OsmmmmmmmmmmdK.",  # 08 upper cabinet header frame
    ".OswwwwwwwwwwdK.",  # 09 recessed door top groove
    ".OswrRmGgmwwwdK.",  # 10 recessed door: red glow halo + green lamp bezel
    ".OswRLRGGmvvmdK.",  # 11 bright RED (ON) lamp + GREEN lamp + breaker slot
    ".OswrRmmmmvvmdK.",  # 12 red glow lower halo + breaker window
    ".OswmmmmmmmmmdK.",  # 13 clean steel door face
    ".OswmmmYmmmmmdK.",  # 14 yellow warning triangle tip (1px)
    ".OswmmYyYmmmmdK.",  # 15 yellow warning triangle (3px)
    ".OswmmYvyYmmHdK.",  # 16 yellow warning triangle w/ lightning mark + handle H
    ".OswmYyyvyYmHdK.",  # 17 yellow warning triangle wide base (5px) + handle H
    ".OswmzzzzzzmwdK.",  # 18 crisp triangle bottom bevel + handle latch shadow
    ".OswmmmmmmmmmdK.",  # 19 mid steel door face
    ".OswmmmmmmmmmdK.",  # 20 door face above vents
    ".OswvvvvvvvvmdK.",  # 21 ventilation louver slot 1
    ".OswssssssssmdK.",  # 22 lit louver fin 1
    ".OswvvvvvvvvmdK.",  # 23 ventilation louver slot 2
    ".OswssssssssmdK.",  # 24 lit louver fin 2
    ".OswvvvvvvvvmdK.",  # 25 ventilation louver slot 3
    ".OswmmmmmcmmcdK.",  # 26 lower door edge w/ creeping rust flecks c
    ".OswwwwwwnwwndK.",  # 27 recessed door bottom seam w/ rust
    ".OdcmmncnmmncnKS",  # 28 lower cabinet plinth w/ mottled rust corrosion!
    ".OnbnbbnnbbnbbKS",  # 29 heavily rusted steel base skirt ("밑동 녹")
    ".OKKKKKKKKKKKKSS",  # 30 grounded dark cabinet base outline
    "..SSSSSSSSSSSS..",  # 31 soft floor cast shadow
]


# =============================================================================
# 5. jp-in-ug-signal (16x32, w=1, h=2, kind=floor)
# Railway tunnel signal mast (1.6m) on concrete pedestal:
# - Rounded dark charcoal-black target housing with 3/4 top depth hood
# - Upper aspect: projecting curved black sun/tunnel visor over a brightly
#   glowing RED signal light (ON)
# - Lower aspect: projecting curved black visor over an UNLIT dark green lens (OFF)
# - Sturdy steel post with side cable junction box & hazard band
# - Chunky 3/4 concrete pedestal block base with anchor bolts & floor shadow
# =============================================================================
UG_SIGNAL_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f deep visor underside & crisp outline
    "k": ("kuro", 1),       # #201e30 dark signal backing plate
    "b": ("kuro", 2),       # #2f2e42 charcoal signal housing body
    "a": ("kuro", 3),       # #414257 3/4 housing top & curved visor midtone
    "l": ("kuro", 4),       # #575a6c specular bevel on curved black visors & top
    "S": ("asphalt", 0),    # #1c1a2c grounded floor cast shadow
    # Top RED signal aspect (ON)
    "W": ("yellow", 5),     # #f8eca0 intense incandescent center core
    "L": ("orange", 5),     # #f6cc7c hot orange-red inner glow
    "R": ("red", 4),        # #d86a44 vivid glowing red lens
    "r": ("red", 3),        # #b84434 crimson lens rim
    "q": ("red", 1),        # #641a30 warm red spill on dark target plate
    # Bottom GREEN signal aspect (OFF / unlit dark glass)
    "g": ("green", 2),      # #247048 subtle dull glass glint on unlit green lens
    "f": ("green", 1),      # #164838 dark unlit green signal glass
    "e": ("foliage", 0),    # #0e2024 deep unlit lens shadow
    # Steel post, junction box & 3/4 concrete pedestal
    "H": ("steel", 6),      # #cdd2d0 bright steel post highlight & anchor bolts
    "s": ("steel", 4),      # #848a92 mid steel post & side junction box
    "d": ("steel", 2),      # #484a58 shaded post right side
    "y": ("yellow", 4),     # #ecd060 small caution band on post collar
    "C": ("concrete", 6),   # #e6e2d0 bright 1px concrete pedestal front lip
    "c": ("concrete", 5),   # #cdc8ba lit 3/4 concrete pedestal top plane
    "m": ("concrete", 3),   # #908a94 concrete pedestal vertical front face
    "u": ("concrete", 2),   # #706a80 shaded concrete bevel & damp stain
    "p": ("concrete", 1),   # #544c68 concrete base shadow
}

UG_SIGNAL_ROWS = [
    "................",  # 00
    ".....KKKKKK.....",  # 01 rounded signal head back outline
    "....KlaaaaalK...",  # 02 3/4 top hood thickness of black signal head
    "...Klabbbbbak...",  # 03 3/4 signal housing upper bevel
    "...KkblllllbkK..",  # 04 Upper curved black visor hood top ("검은 차양")
    "...KkbaKKKbakK..",  # 05 Upper visor overhang shadow
    "...KkbqRRRqbkK..",  # 06 RED signal lens ON (top glow)
    "...KkbRLWLRbkK..",  # 07 RED signal lens ON (hot bright core!)
    "...KkbqRrRqbkK..",  # 08 RED signal lens ON (lower crimson rim)
    "...KkbbqqqbbkK..",  # 09 warm red light spill on dark backing plate
    "...KkblllllbkK..",  # 10 Lower curved black visor hood top ("검은 차양")
    "...KkbaKKKbakK..",  # 11 Lower visor overhang shadow
    "...KkbbfffbbkK..",  # 12 GREEN signal lens OFF (dark unlit green glass)
    "...KkbfgfffbkK..",  # 13 GREEN signal lens OFF (tiny dull glass glint g)
    "...KkbbeffbbkK..",  # 14 GREEN signal lens OFF (deep unlit base)
    "...KkbbbbbbbkK..",  # 15 lower black target plate margin
    "....KkkkkkkkK...",  # 16 rounded signal head bottom bezel
    ".....KKHsddKK...",  # 17 signal neck collar mounted on steel post
    "......KHsdKssK..",  # 18 steel post + side cable junction box
    "......KHsdKsdK..",  # 19 steel post + junction box
    "......KysdKKK...",  # 20 yellow caution collar band on post
    "......KHsdK.....",  # 21 steel post
    "......KHsdK.....",  # 22 steel post
    "......KHsdK.....",  # 23 steel post
    "...KKKKKKKKKKK..",  # 24 concrete pedestal back outline around post
    "..KccHccccHcccK.",  # 25 3/4 concrete pedestal top plane + anchor bolts H
    "..KccccsddccccK.",  # 26 3/4 concrete top plane surrounding post base
    "..KCCCCCCCCCCmK.",  # 27 1px bright concrete pedestal front lip
    "..KmmmmmmummmuKS",  # 28 vertical weathered concrete pedestal front face
    "..KmuuummuuuppKS",  # 29 damp concrete base weathering + right shadow
    "..KKKKKKKKKKKKSS",  # 30 crisp grounded pedestal base outline
    "...SSSSSSSSSSSS.",  # 31 grounded floor cast shadow
]


# =============================================================================
# 6. jp-in-ug-track-crossing (16x32, w=1, h=2)
# Maintenance worker timber track-crossing boards laid over East-West rails:
# - North (y=1..2) and South (y=27..28) ends marked with crisp diagonal yellow &
#   charcoal-black hazard safety strips
# - Two full-width East-West steel railway rails (x=0..15 at y=8..9 and y=21..22)
#   continuing cleanly between the timber planks with dark flangeway grooves and
#   steel tie-plate clips at outer edges
# - Rugged bolted timber planks laid across the gauge (y=11..20) and approaches
#   (y=4..7, y=24..26), with 3/4 vertical front plank & sleeper thickness at bottom
# =============================================================================
UG_TRACK_CROSSING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f dark wheel-flange gap & grounded outline
    "k": ("kuro", 1),       # #201e30 charcoal hazard stripe & plank seam
    "b": ("kuro", 2),       # #2f2e42 lit charcoal stripe top
    "S": ("asphalt", 1),    # #2a2838 crushed gravel ballast shadow at edges
    "a": ("asphalt", 3),    # #4c4a5a track ballast stone shoulder
    # Yellow-and-black hazard end strips
    "Y": ("yellow", 5),     # #f8eca0 bright yellow hazard edge glint
    "y": ("yellow", 4),     # #ecd060 yellow safety marking paint
    "z": ("yellow", 2),     # #aa8024 scuffed yellow front riser
    # Continuous East-West steel rails & spike bolts
    "H": ("steel", 6),      # #cdd2d0 gleaming steel rail-head running surface
    "s": ("steel", 4),      # #848a92 rail gauge bevel & iron lag-bolt heads
    "d": ("steel", 2),      # #484a58 shaded rail clip / tie plate
    # Heavy creosote/cedar crossing planks
    "C": ("cedar", 5),      # #d2ac78 lit plank top bevel edge
    "c": ("cedar", 4),      # #b88e5c weathered timber plank face
    "m": ("cedar", 3),      # #9a7048 mid timber grain
    "u": ("wood", 4),       # #7e5536 seasoned plank grain
    "n": ("wood", 3),       # #633f2e dark creosote wood grain & front thickness
    "w": ("wood", 2),       # #4a2e2c deep plank gap & underside bevel
}

UG_TRACK_CROSSING_ROWS = [
    ".KKKKKKKKKKKKKK.",  # 00 north step-on outline
    ".KYybkYybkYybkK.",  # 01 North yellow-and-black hazard threshold strip!
    ".KybkYybkYybkYK.",  # 02 North diagonal hazard strip
    ".KwwwwwwwwwwwwK.",  # 03 seam between hazard curb and north plank
    ".KCccccccccccmK.",  # 04 North approach timber plank 1 (lit top edge)
    ".KcsummmmmmmscK.",  # 05 North plank 1 w/ iron bolt heads s
    ".KCmmmmuccccmmK.",  # 06 North approach timber plank 2
    "dKnnnnnnnnnnnnKd",  # 07 steel rail clips d + plank bevel dropping to upper rail
    "HHHHHHHHHHHHHHHH",  # 08 Upper East-West steel rail head (full 16px width!)
    "ssssssssssssssss",  # 09 Upper steel rail inner bevel
    "dKKKKKKKKKKKKKKd",  # 10 dark wheel-flangeway channel + outer rail clips d!
    ".KCccccmcccccCK.",  # 11 Center gauge plank 1 (lit bevel right behind rail)
    ".KcsummmmuccscK.",  # 12 Center plank 1 w/ recessed lag bolts s
    ".KwwwwwwwwwwwwK.",  # 13 crisp horizontal plank seam
    ".KCcccmmccccccK.",  # 14 Center gauge plank 2
    ".KcmummmmmmmcmK.",  # 15 Center plank 2 weathered wood grain
    ".KwwwwwwwwwwwwK.",  # 16 crisp horizontal plank seam
    ".KCccccccmccccK.",  # 17 Center gauge plank 3
    ".KcsmmmuccmmscK.",  # 18 Center plank 3 w/ lag bolts s
    ".KCmmmmccccccmK.",  # 19 Center gauge plank 4
    "dKnnnnnnnnnnnnKd",  # 20 steel rail clips d + plank bevel meeting lower rail
    "HHHHHHHHHHHHHHHH",  # 21 Lower East-West steel rail head (full 16px width!)
    "ssssssssssssssss",  # 22 Lower steel rail inner bevel
    "dKKKKKKKKKKKKKKd",  # 23 dark wheel-flangeway channel + outer rail clips d!
    ".KCccccccmcccmK.",  # 24 South approach timber plank 1
    ".KcsmmmmucccsnK.",  # 25 South plank 1 w/ iron bolts s
    ".KwwwwwwwwwwwwK.",  # 26 seam before south hazard edge
    ".KYybkYybkYybkK.",  # 27 South yellow-and-black hazard threshold strip!
    ".KybkYybkYybkYK.",  # 28 South diagonal hazard strip + bright front lip
    ".KzzkzzzkzzzkzK.",  # 29 3/4 vertical front thickness of hazard end-plank!
    "aKwnnwwnnnwwnnKa",  # 30 heavy timber sleeper base & ballast stones a
    "SSKKKKKKKKKKKKSS",  # 31 grounded trackbed shadow
]


# =============================================================================
# 7. jp-in-ug-trash-pile (16x32, w=1, h=2)
# Washed-up sewer / tunnel drift trash pile:
# - Chunky slanted weathered wooden plank jutting up diagonally on upper-left
#   with visible 3/4 board thickness edge, grain, and rusty nail
# - Plump tied dark blue-black vinyl garbage bag (center-left) with crisp tied
#   bunny-ear knot and glossy specular crinkle highlights
# - Tied grey vinyl garbage bag (center-right) slumped forward with taut folds
# - Dented red-and-silver soda can (front-left) + broken plank scrap + crumpled
#   tin can (front-right) grounded in damp floor shadow
# =============================================================================
UG_TRASH_PILE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline & deep bag separation crease
    "S": ("asphalt", 0),    # #1c1a2c damp grounded floor cast shadow
    # Slanted wooden board ("비스듬한 나무 판")
    "C": ("cedar", 6),      # #e6c898 bright 3/4 wood plank thickness edge
    "c": ("cedar", 5),      # #d2ac78 lit wood board face
    "m": ("cedar", 3),      # #9a7048 mid weathered wood grain
    "w": ("wood", 3),       # #633f2e damp dark wood end & nail dot
    "u": ("wood", 1),       # #33202a wood outline / shadow
    # Dark blue-black plastic bag ("검푸른 비닐 봉지")
    "I": ("tile", 5),       # #92a8b8 glossy plastic specular highlight on blue-black bag
    "B": ("navy", 4),       # #5a68a8 lit dark-blue vinyl fold
    "b": ("navy", 2),       # #262e6c deep blue-black plastic bag body
    "n": ("navy", 1),       # #181c4c dark blue-black bag crease
    "v": ("navy", 0),       # #0e1030 deepest blue-black plastic shadow
    # Grey plastic bag ("회색 비닐 봉지")
    "W": ("coolwhite", 5),  # #eef2f2 glossy highlight on grey vinyl bag & can rim
    "g": ("concrete", 4),   # #b0aaa6 lit grey vinyl bag surface
    "a": ("concrete", 3),   # #908a94 mid grey plastic bag body
    "d": ("concrete", 1),   # #544c68 shaded grey plastic fold
    "p": ("concrete", 0),   # #3a3452 deep grey bag underside
    # Crushed cans ("찌그러진 깡통")
    "H": ("steel", 6),      # #cdd2d0 bright aluminum can rim glint
    "s": ("steel", 4),      # #848a92 dented tin can body
    "R": ("red", 4),        # #d86a44 crushed red soda can highlight
    "r": ("red", 2),        # #8e2a30 crushed red can shadow
    "y": ("yellow", 4),     # #ecd060 label glint on crumpled front-right can
}

UG_TRASH_PILE_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..uuuu..........",  # 04 slanted wooden plank top outline
    ".uCccmu.........",  # 05 3/4 bright plank edge C + weathered wood face
    ".uCcwmcu........",  # 06 rusty nail w in wooden plank
    "..uCccmcu.KK.KK.",  # 07 diagonal plank + blue-black bag bunny-ear knot!
    "..uCccmcmuKBKIK.",  # 08 diagonal plank + tied bunny-ear flaps
    "...uCccmcuKBIbK.",  # 09 plank leaning behind tied bag neck
    "...uCccmcKbnbK..",  # 10 tight cinch neck of blue-black bag
    "....uCccmKIBbbK.",  # 11 plank tucked into plump dark-blue bag!
    "....uCcwKBbbbnK.",  # 12 glossy blue-black vinyl bulge
    "...KBIcuKbbnbbK.",  # 13 dark-blue bag bulging around board!
    "..KBIIbbbnbbvK..",  # 14 crisp plastic crinkle highlight II on dark-blue bag
    "..KBbbbbbbvKKgK.",  # 15 grey vinyl bag knot emerging on right!
    ".KBIbbnbbbvKWagK",  # 16 dark-blue bag left + tied grey bag neck right
    ".KBbbnbbbbKWWgaK",  # 17 glossy crinkle WW on grey vinyl bag!
    ".KBbbbbvbbKgaadK",  # 18 crisp K crease separating blue-black & grey bags!
    ".KnbbbvbbKgaaadK",  # 19 plump overlapping trash bags
    ".KnbbvbbvKgdaadK",  # 20 taut plastic folds on both bags
    "..KnbvvvKWgaadpK",  # 21 grey bag lower belly highlight W
    "..KKvvvvKgaaddpK",  # 22 deep shadow pocket before crushed cans
    ".KHHKvvvKaaadppK",  # 23 crushed red-and-silver can top rim HH on left!
    ".KHRrKKKKdadpppK",  # 24 dented red soda can body + grey bag base
    ".KrRrsKKKppppKHs",  # 25 crushed red can crease + 2nd tin can rim right!
    ".KsrHHKmcwKKKysK",  # 26 can bottom rim + broken wood scrap + crumpled tin can!
    "..KKKKucmmcuKsdK",  # 27 wet broken board splinter protruding front-center
    "..SSSSSuwwwuKKKS",  # 28 damp sludge & grounded debris shadow
    "...SSSSSKKKSSSSS",  # 29 floor cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 8. jp-in-ug-valve (16x32, w=1, h=2)
# Tunnel wall iron pipe with red 4-spoke handwheel valve & white pressure gauge:
# - Cylindrical vertical steel pipe (x=5..9) with heavy bolted pipe flanges
# - Symmetrical 11x9 circular RED valve handwheel (x=1..11, y=10..18) with
#   crystal-clear 4-spoke `+` cross geometry, gleaming center nut (6,14), and
#   4 open quadrant windows showing dark shaded metal behind!
# - Small round WHITE pressure gauge branching right (x=11..15, y=6..10) with
#   crisp white dial face and red indicator needle
# - Orange-brown rusty water streaks dripping down the lower pipe & base flange
# =============================================================================
UG_VALVE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & open gaps between wheel spokes
    "S": ("asphalt", 0),    # #1c1a2c wall/floor cast shadow
    # Cylindrical iron pipe & valve bonnet
    "H": ("steel", 6),      # #cdd2d0 bright pipe specular highlight & wheel hub nut
    "s": ("steel", 5),      # #a8aeb0 lit steel pipe / flange top
    "m": ("steel", 4),      # #848a92 mid iron pipe & pressure gauge bezel
    "d": ("steel", 2),      # #484a58 shaded pipe right side & valve body
    "v": ("steel", 1),      # #30303f deep pipe shadow visible inside wheel quadrants
    # Red 4-spoke circular handwheel ("빨간 둥근 손잡이(살 넷)")
    "L": ("red", 5),        # #ee9a6a specular highlight on top-left red wheel rim
    "R": ("red", 4),        # #d86a44 bright red handwheel rim & lit spokes
    "r": ("red", 3),        # #b84434 crimson handwheel body & lower/right spokes
    "q": ("red", 2),        # #8e2a30 shaded bottom-right red wheel rim
    # Right small white pressure gauge ("오른쪽 작은 흰 압력계")
    "W": ("white", 6),      # #fcfaf4 crisp white pressure gauge dial face
    "w": ("coolwhite", 4),  # #dde2e8 shaded edge of white gauge dial
    "y": ("yellow", 4),     # #ecd060 brass gauge stem fitting
    # Rust streaks & dripping rusty water ("아래로 녹물")
    "C": ("cha", 5),        # #b47a4c wet orange rust highlight
    "c": ("cha", 4),        # #95593f rust streak trickling down pipe
    "n": ("cha", 3),        # #77423a dark rust stain around packing & base
    "b": ("cha", 2),        # #5a2e33 wet rusty puddle stain at bottom
}

UG_VALVE_ROWS = [
    "....KHsmdK......",  # 00 vertical iron pipe descending from ceiling
    "....KHsmdK......",  # 01 cylindrical left-lit steel pipe
    "...KsHsmdKs.....",  # 02 upper wall pipe clamp
    "....KHsmdK......",  # 03 steel pipe
    "...KssssssdK....",  # 04 3/4 upper pipe flange top
    "...KmmmmmmvK....",  # 05 upper pipe flange bolts & seam
    "....KHsmdK.KmmK.",  # 06 pipe + round pressure gauge top bezel on right!
    "....KHsmdKKmWWmK",  # 07 small white pressure gauge dial face WW!
    "....KHsmdKymWrwK",  # 08 brass stem y + white dial w/ tiny red needle r!
    "....KHsmdKKmwwmK",  # 09 pipe neck + white dial lower edge
    "....KKKKKK.KmmK.",  # 10 red handwheel top outline + gauge bottom bezel
    "..KKLLRRRKK.....",  # 11 Red handwheel top circular rim!
    ".KLRKvRKvrrK....",  # 12 Upper rim + top vertical spoke R + open gaps!
    ".KLKvvRvvKrK....",  # 13 4 open quadrant windows vv around top spoke R!
    ".KRRRRHRrrqK....",  # 14 Horizontal left & right spokes + center silver nut H!
    ".KRKvvRvvKqK....",  # 15 Open lower quadrant windows vv around bottom spoke R!
    ".KRqKvrKvqqK....",  # 16 Lower rim + bottom vertical spoke r + open gaps!
    "..KKrrrrqKK.....",  # 17 Rounded bottom crimson rim of handwheel!
    "....KKKKKKSS....",  # 18 Handwheel bottom outline + cast shadow
    "....KdnccndS....",  # 19 Valve bonnet base & rusty packing drip starting!
    "...KssCcnssdK...",  # 20 Lower valve flange stained w/ orange-brown rust
    "...KmmncnmmvK...",  # 21 Lower flange bolts & rust drip
    "....KHcndK......",  # 22 Rust water streak trickling down steel pipe!
    "....KHcnmK......",  # 23 Rust streak ("아래로 녹물")
    "....KHscdK......",  # 24 Rust drip thinning along pipe cylinder
    "....KHsndK......",  # 25 Damp rust stain
    "....KHsbdK......",  # 26 Dark wet rust near floor
    "....KHnbdK......",  # 27 Rust pooling into floor collar
    "...KssncnsdK....",  # 28 3/4 floor pipe flange top w/ rust stain
    "...KmmnbnbvKS...",  # 29 Rusted floor flange base
    "...KKKKKKKKSS...",  # 30 Grounded flange outline
    "....SSSSSSSS....",  # 31 Soft floor shadow
]


# =============================================================================
# 9. jp-in-ug-door-steel (16x48, w=1, h=3)
# Open heavy rusted steel machine-room bulkhead door (1x3, 16x48):
# - 4px+1px 3/4 steel bulkhead lintel top (y=1..5)
# - Crisp diagonal yellow-and-black hazard stripe header above doorway (y=7..9)
# - Center-right walkable dark doorway portal into machine room (x=7..12) framed
#   by thick riveted & rusted right steel door jamb (x=13..15)
# - Heavy rusty steel door leaf swung open and folded back against the West (left)
#   side of the frame (x=0..6, y=11..45), featuring recessed upper inspection/vent
#   panel, lower stamped armor panel, visible 2px steel edge, lever handle & bolt!
# - Raised diamond-tread steel threshold sill ("철 문턱") across floor (y=43..46)
# =============================================================================
UG_DOOR_STEEL_LEGEND: dict[str, tuple[str, int]] = {
    "O": ("steel", 1),      # #30303f top-left steel frame outline
    "K": ("kuro", 0),       # #14121f crisp outline & deepest doorway shadow
    "p": ("ink", 0),        # #1a1226 deep machine-room interior ceiling/portal darkness
    "f": ("asphalt", 0),    # #1c1a2c interior doorway lower shadow
    "S": ("asphalt", 1),    # #2a2838 interior floor & threshold shadow
    # Yellow-and-black hazard header band ("문틀 위 노랑·검정 띠")
    "Y": ("yellow", 5),     # #f8eca0 bright yellow hazard header highlight
    "y": ("yellow", 4),     # #ecd060 yellow hazard stripe
    "z": ("yellow", 2),     # #aa8024 weathered yellow edge
    "k": ("kuro", 1),       # #201e30 black/charcoal hazard stripe & door vent slots
    "b": ("kuro", 2),       # #2f2e42 lit charcoal stripe
    # Steel door frame, swung-open west steel door & iron threshold
    "H": ("steel", 6),      # #cdd2d0 bright lintel lip, door top edge, handle & threshold lip
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 steel lintel, door armor rim & threshold tread
    "m": ("steel", 4),      # #848a92 mid steel plate & right door jamb
    "d": ("steel", 3),      # #646874 shaded steel door panel & jamb bevel
    "w": ("steel", 2),      # #484a58 dark steel panel recess & threshold riser
    # Rust corrosion on thick steel door & jamb ("녹슨 두꺼운 철문")
    "R": ("cha", 5),        # #b47a4c lit orange-brown rust highlight on door edge
    "r": ("cha", 4),        # #95593f mottled rust patch on open steel door
    "n": ("cha", 3),        # #77423a crusty rust corrosion
    "c": ("cha", 2),        # #5a2e33 deep damp rust near bottom of door & jamb
}

UG_DOOR_STEEL_ROWS = [
    ".OOOOOOOOOOOOOOK",  # 00 top bulkhead frame outline
    ".OssssssssssssmK",  # 01 3/4 steel lintel top plane (row 1)
    ".OsmmsmmmmmsmmmK",  # 02 3/4 steel lintel top w/ rivets
    ".OmmmmmmmmmmmmdK",  # 03 3/4 steel lintel top plane
    ".OssssssssssssmK",  # 04 3/4 steel lintel near edge
    ".OHHHHHHHHHHHHmK",  # 05 1px bright steel lintel overhang lip!
    ".OwwwwwwwwwwwwwK",  # 06 upper steel frame molding
    ".OYybkYybkYybkzK",  # 07 Yellow & black diagonal hazard header band!
    ".OybkYybkYybkYyK",  # 08 Yellow & black diagonal hazard header band!
    ".ObkYybkYybkYybK",  # 09 Yellow & black diagonal hazard header band!
    ".OKKKKKKKKKKKKKK",  # 10 deep under-lintel doorway soffit shadow
    "OOssssKppppppwmK",  # 11 3/4 top plate of swung-open West steel door!
    "OHHHHRKppppppwmK",  # 12 bright 2px-thick armor top lip of swung-open door!
    "OmmmrsKppppppwrK",  # 13 West open door upper rail + thick edge s + right jamb
    "OmwwwsKppppppwmK",  # 14 Upper recessed door panel top bevel
    "OHwkdsKppppppwdK",  # 15 Upper hinge H + recessed door vent/peep slot k
    "OHwddsKppppppwmK",  # 16 Upper hinge H + recessed door panel
    "OmwkdsKppppppwnK",  # 17 2nd door vent slot k + rusted right jamb n
    "OmwrdsKppppppwmK",  # 18 rust patch r inside upper door panel
    "OmwddsKppppppwdK",  # 19 upper door panel
    "OmssmsKppppppwmK",  # 20 lit bottom bevel of upper door panel
    "OmrnmsKppppppwmK",  # 21 door center lock-rail w/ rust patch rn
    "OmddmRKppppppwrK",  # 22 rust highlight R on thick open door edge
    "OmddmsKppppppwmK",  # 23 door center lock-rail
    "OmddmsKppppppwdK",  # 24 door center lock-rail
    "OmddHsKHfffffwHK",  # 25 Lever handle H + protruding deadbolt H + strike plate H!
    "OmddHwKffffffwwK",  # 26 Handle shadow + latch mortise on right jamb
    "OmrnmsKffffffwmK",  # 27 rust patch below handle
    "OmwwwsKffffffwdK",  # 28 Lower recessed armor panel top bevel
    "OmwddsKffffffwmK",  # 29 Lower recessed door panel
    "OmwrnsKffffffwnK",  # 30 mottled rust inside lower panel
    "OmwddsKffffffwmK",  # 31 lower recessed door panel
    "OmwdnsKffffffwdK",  # 32 lower door panel
    "OmwrnsKffffffwmK",  # 33 heavier rust corrosion toward bottom
    "OHwnnsKSSSSSSwrK",  # 34 Lower barrel hinge H + interior floor shadow S
    "OHwccsKSSSSSSwmK",  # 35 Lower hinge barrel + damp rust
    "OmssnsKSSSSSSwnK",  # 36 lit bottom bevel of lower door panel
    "OmnncsKSSSSSSwcK",  # 37 rusted lower door rail & right jamb
    "OmcnnsKSSSSSSwcK",  # 38 damp rust near floor
    "OmcccsKSSSSSSwcK",  # 39 heavy bottom rust on open door
    "OmcnnsKSSSSSSmcK",  # 40 open door projecting forward of doorway plane
    "OmnccRKSSSSSSncK",  # 41 rust edge highlight R on thick door plate
    "OmcccsKKKKKKKKcK",  # 42 inner edge of iron threshold sill
    "OmccrsHssHssHsmK",  # 43 Iron threshold sill ("철 문턱") 3/4 diamond-tread top!
    "OnccnssHssHssHmK",  # 44 Iron threshold sill diamond-tread surface
    "OHHHHRHHHHHHHHmK",  # 45 Bright 1px front bevel of open door & steel threshold!
    "KKKKKKwwwwnwwwwK",  # 46 Swung-open door grounded base + threshold front riser!
    ".SSSSSKKKKKKKKKK",  # 47 Grounded threshold outline & cast shadow
]


# =============================================================================
# 10. jp-in-ug-ladder-up (16x48, w=1, h=3)
# Vertical tunnel escape wall ladder ascending into dark upper shaft (1x3, 16x48):
# - Top tile (y=0..11): Concrete & steel overhead vertical shaft entrance with
#   thick 3/4 front collar rim surrounding abyssal dark chimney going up
# - Full-height iron wall ladder (rails x=5 & x=10, rungs every 4px) mounted off
#   the tunnel wall with stand-off brackets and cast wall shadows
# - Mid section (y=12..30): 4 clean 3/4 elliptical steel safety back-cage hoops
#   ("등 보호 고리") connected by outer side straps (x=2 & x=13) bowing forward
#    cleanly IN FRONT OF the ladder rungs without obscuring the ladder rails!
# - Bottom foot (y=42..47): Crisp 3/4 yellow-and-black hazard safety floor pad!
# =============================================================================
UG_LADDER_UP_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f abyssal upper shaft darkness & crisp outline
    "p": ("ink", 0),        # #1a1226 deep shaft interior & wall shadow behind ladder
    "S": ("asphalt", 1),    # #2a2838 tunnel wall & floor cast shadow
    # Overhead concrete/steel shaft collar
    "C": ("concrete", 5),   # #cdc8ba lit 3/4 concrete shaft collar rim
    "c": ("concrete", 3),   # #908a94 mid concrete shaft frame
    "u": ("concrete", 1),   # #544c68 shaded inner concrete shaft liner
    # Iron ladder & 3/4 curved safety cage hoops ("쇠 사다리와 등 보호 고리")
    "H": ("steel", 6),      # #cdd2d0 bright front arc of safety cage hoops & top of rungs
    "s": ("steel", 5),      # #a8aeb0 lit ladder rails & outer safety cage straps
    "m": ("steel", 4),      # #848a92 mid steel ladder rail / rung / hoop curve
    "d": ("steel", 2),      # #484a58 shaded steel bracket & inner back hoop mount
    "w": ("steel", 1),      # #30303f dark steel underside & wall standoff
    "r": ("cha", 3),        # #77423a subtle rust fleck on lower wall brackets
    # Yellow-and-black floor safety pad ("발밑에 노랑·검정 표시")
    "Y": ("yellow", 5),     # #f8eca0 bright yellow floor pad front lip
    "y": ("yellow", 4),     # #ecd060 yellow hazard floor stripe
    "z": ("yellow", 2),     # #aa8024 yellow pad front riser
    "k": ("kuro", 1),       # #201e30 black hazard floor stripe
    "b": ("kuro", 2),       # #2f2e42 lit charcoal stripe
}

UG_LADDER_UP_ROWS = [
    ".KKKKKKKKKKKKKK.",  # 00 overhead vertical shaft collar top outline
    ".KCCCCCCCCCCCCcK",  # 01 3/4 concrete shaft collar top rim
    ".KCcuuuuuuuuuccK",  # 02 concrete soffit bevel around dark vertical shaft
    ".KCuKKKKKKKKKKcK",  # 03 centered 10px dark vertical shaft opening (x=3..12)!
    ".KCuKKsKKKKsKKcK",  # 04 centered iron ladder rails (x=5, 10) inside dark shaft!
    ".KCuKKsKKKKsKKcK",  # 05 deep dark shaft mouth
    ".KCuKKsmmmmsKKcK",  # 06 upper rung fading inside dark shaft mouth
    ".KCuKKsKKKKsKKcK",  # 07 shaft side walls enclosing ladder
    ".KCuKKsKKKKsKKcK",  # 08 shaft opening
    ".KCuKwsHHHHsmKcK",  # 09 ladder emerging from dark shaft + bright rung
    ".KccuKsKppKsKccK",  # 10 lower concrete shaft collar lip around rails (x=5,10)
    "..KKKKsKKKKsKKKS",  # 11 under-collar shadow
    "..KddmsKppKsmdK.",  # 12 Safety Cage Hoop #1 back wall/rail mounts
    ".KmHKssmmmmssKmK",  # 13 Hoop #1 curving forward + rung behind
    ".KsKssHHHHHHssKS",  # 14 Hoop #1 bright 3/4 front ring bowing forward!
    ".KsKKsKppppKsKsS",  # 15 Outer cage straps (x=2,13) + ladder rails (x=5,10)!
    ".KsKwsddddddsmKS",  # 16 Shaded ladder rung clearly visible inside cage!
    ".KsKKsKppppKsKsS",  # 17 Open cage window showing dark wall behind ladder
    ".KsmmsppppppdmKS",  # 18 Safety Cage Hoop #2 curving forward
    ".KsKssHHHHHHssKS",  # 19 Hoop #2 bright 3/4 front ring bowing forward!
    ".KsKwsddddddsmKS",  # 20 Ladder rung behind Hoop #2
    ".KsKKsKppppKsKsS",  # 21 Clean 2-rail ladder inside outer cage straps
    ".KsKKsKppppKsKsS",  # 22 Clear vertical climbing channel
    ".KsmmsppppppdmKS",  # 23 Safety Cage Hoop #3 curving forward
    ".KsKssHHHHHHssKS",  # 24 Hoop #3 bright 3/4 front ring + rung behind
    ".KsKKsKppppKsKsS",  # 25 Outer cage straps + ladder rails
    ".KsKKsKppppKsKsS",  # 26 Outer cage straps + ladder rails
    ".KsKwsddddddsmKS",  # 27 Shaded ladder rung inside cage
    ".KsmmsppppppdmKS",  # 28 Safety Cage Hoop #4 (bottom entry hoop) side curve
    ".KsKssHHHHHHssKS",  # 29 Hoop #4 bright 3/4 front entry ring!
    "..KdKsKppppKsKdS",  # 30 Bottom of safety cage (climber steps in below!)
    "...dwsHHHHHHsmdS",  # 31 Exposed lower iron ladder rung + wall brackets d
    "....KsKppppKsKS.",  # 32 Exposed lower ladder rails (x=5,10) + wall shadow
    "....KsKppppKsKS.",  # 33 Ladder rails
    "....KsHHHHHHsKS.",  # 34 Exposed bright iron ladder rung
    "...rwsKppppKsmdS",  # 35 Rusted lower wall standoff bracket r
    "....KsKppppKsKS.",  # 36 Ladder rails
    "....KsKppppKsKS.",  # 37 Ladder rails
    "....KsHHHHHHsKS.",  # 38 Lower iron ladder rung
    "....KsKppppKsKS.",  # 39 Ladder rails descending to floor pad
    "....KsKppppKsKS.",  # 40 Ladder rails
    "...rwsHHHHHHsmdS",  # 41 Bottom step rung + rusted anchor bracket
    ".KKKKsKKKKKKsKK.",  # 42 Ladder foot plates bolted onto floor hazard pad!
    ".KYyssYybkYyssK.",  # 43 3/4 yellow-and-black floor marking ("발밑에 노랑·검정 표시")
    ".KybkYybkYybkYK.",  # 44 Crisp diagonal yellow & black safety pad surface
    ".KbkYybkYybkYYK.",  # 45 1px bright yellow-and-black front pad lip
    ".KkkzzkkzzkkzzKS",  # 46 3/4 front curb thickness of hazard floor pad
    "..KKKKKKKKKKKKSS",  # 47 Grounded base outline & floor shadow
]


SPRITES = [
    ("jp-in-ug-hatch-down", (16, 16), UG_HATCH_DOWN_ROWS, UG_HATCH_DOWN_LEGEND),
    ("jp-in-ug-emergency-phone", (16, 32), UG_EMERGENCY_PHONE_ROWS, UG_EMERGENCY_PHONE_LEGEND),
    ("jp-in-ug-grate", (16, 32), UG_GRATE_ROWS, UG_GRATE_LEGEND),
    ("jp-in-ug-panel", (16, 32), UG_PANEL_ROWS, UG_PANEL_LEGEND),
    ("jp-in-ug-signal", (16, 32), UG_SIGNAL_ROWS, UG_SIGNAL_LEGEND),
    ("jp-in-ug-track-crossing", (16, 32), UG_TRACK_CROSSING_ROWS, UG_TRACK_CROSSING_LEGEND),
    ("jp-in-ug-trash-pile", (16, 32), UG_TRASH_PILE_ROWS, UG_TRASH_PILE_LEGEND),
    ("jp-in-ug-valve", (16, 32), UG_VALVE_ROWS, UG_VALVE_LEGEND),
    ("jp-in-ug-door-steel", (16, 48), UG_DOOR_STEEL_ROWS, UG_DOOR_STEEL_LEGEND),
    ("jp-in-ug-ladder-up", (16, 48), UG_LADDER_UP_ROWS, UG_LADDER_UP_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    spec_items = {it["id"]: it for it in spec["items"]}
    assert len(SPRITES) == len(spec_items) == 10, "Expected exactly 10 sprites"

    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for sprite_id, expected_size, rows, legend in SPRITES:
        assert sprite_id in spec_items, f"Unknown sprite id: {sprite_id}"
        it = spec_items[sprite_id]
        spec_px = (it["w"] * 16, it["h"] * 16)
        assert expected_size == spec_px, (
            f"{sprite_id}: size mismatch {expected_size} vs spec {spec_px}"
        )
        img = render_grid(rows, legend, ramps, expected_size, sprite_id)
        out_path = OUT_DIR / f"{sprite_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected_size[0]}x{expected_size[1]})")


if __name__ == "__main__":
    main()
