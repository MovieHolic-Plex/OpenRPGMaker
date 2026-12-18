#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b19 (10 items)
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
SPEC_PATH = HERE / "jp_city-b19.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b19_out"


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
# 1. jp-in-sx-extinguisher (16x32, w=1, h=2)
# Red school corridor fire extinguisher on small steel base tray:
# - Black squeeze lever & valve head at top with silver pull-pin ring & gold gauge
# - 5px 3/4 rounded red cylinder shoulder dome (y=9..13) with bright top-left gleam
# - Cylindrical red body (y=14..25) with crisp white/cream instruction label
# - Black rubber hose curving down left flank to flared nozzle horn
# - 5px 3/4 circular steel floor stand saucer (y=25..29) + cast shadow
# =============================================================================
SX_EXTINGUISHER_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "K": ("kuro", 0),       # deepest dark metal/hose outline
    "k": ("kuro", 1),       # dark black rubber hose / lever
    "h": ("kuro", 3),       # lit rubber hose ridge / lever highlight
    "M": ("steel", 6),      # bright silver pin / chrome highlight
    "m": ("steel", 4),      # mid steel tray rim
    "s": ("steel", 2),      # shaded steel tray lip
    "d": ("steel", 1),      # dark recessed steel tray well
    "Y": ("yellow", 4),     # brass valve / pressure gauge dot
    "O": ("red", 0),        # deep crimson ramp outline
    "n": ("red", 1),        # core crimson cylinder shadow
    "r": ("red", 2),        # shaded red cylinder right
    "R": ("red", 3),        # rich mid red body
    "P": ("red", 4),        # lit red shoulder / left highlight
    "H": ("red", 5),        # bright specular red dome gleam
    "W": ("white", 6),      # bright white label highlight
    "w": ("cream", 5),      # cream label mid
    "u": ("white", 3),      # shaded right side of curved label
    "B": ("blue", 3),       # tiny blue diagram accent on label
}

SX_EXTINGUISHER_ROWS: list[str] = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    "................",  # 3
    "......khkK......",  # 4  top squeeze lever
    ".....khkMkk.....",  # 5  lever hinge + silver safety pin ring
    "......kKYkK.....",  # 6  valve stem + brass gauge
    "....khkYmk......",  # 7  hose elbow + brass neck collar
    "...kh.OPRPO.....",  # 8  3/4 rounded shoulder top edge
    "..kh.OPHHPRO....",  # 9  shoulder specular dome
    "..kK.PHPPrrO....",  # 10 rounded 3/4 shoulder volume
    "..kh.PPRRrnO....",  # 11 lower shoulder curve
    "..kK.PRRRrnO....",  # 12 upper tank cylinder
    "..kh.PWWwuuO....",  # 13 white instruction label top
    "..kK.PRRruuO....",  # 14 red header stripe on label
    "..kh.PWWBwuO....",  # 15 label text/icon row
    "..kK.PWwwuuO....",  # 16 label body
    "..kh.PWWwuuO....",  # 17 label bottom
    "..kK.PPRRrnO....",  # 18 lower red cylinder + hose clip
    "..khkPPRRrnO....",  # 19 hose bracket strap
    "..khKPPRRrnO....",  # 20 nozzle horn top
    ".khk.PPRRrnO....",  # 21 flared black horn nozzle
    ".kKK.PPRRrnO....",  # 22 flared horn mouth + cylinder
    ".....PPRRrnO....",  # 23 lower red tank
    "...ssOPRRrnOss..",  # 24 steel tray back rim outline behind tank base
    "..smMdORRnOdmsK.",  # 25 3/4 steel saucer top rim + recessed well
    "..smdOOOOOOddsk.",  # 26 tank seated in recessed steel tray
    "..KsmmmsssssdKS.",  # 27 front steel tray lip
    "...KKssssssKSSS.",  # 28 steel tray bottom edge
    "....SSSSSSSSSS..",  # 29 grounded cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 2. jp-in-sx-mop-bucket (16x32, w=1, h=2)
# Blue plastic school cleaning bucket with soapy water & leaning wooden mop:
# - Diagonal cedar wood handle rising from inside bucket (8,17) to top-right (13,2)
#   with teal hanging cap at tip
# - 6px 3/4 elliptical blue bucket opening (y=14..19) showing soapy grey-blue
#   water and bunched cotton mop strands + green mop clamp collar
# - Molded blue plastic tapered bucket body (y=20..28) with curved silver wire
#   bail handle & white grip across front
# =============================================================================
SX_MOP_BUCKET_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "O": ("navy", 0),       # deep navy outline for blue bucket
    "n": ("blue", 1),       # dark blue bucket shadow
    "d": ("blue", 2),       # right shaded blue plastic
    "b": ("blue", 3),       # mid blue plastic body
    "B": ("blue", 4),       # lit left blue plastic
    "H": ("blue", 5),       # bright blue rim specular highlight
    "T": ("teal", 4),       # lit teal handle cap
    "t": ("teal", 2),       # shaded teal handle cap
    "W": ("wood", 1),       # dark wood handle outline
    "w": ("cedar", 3),      # shaded cedar shaft
    "c": ("cedar", 5),      # lit cedar wooden mop handle
    "C": ("cedar", 6),      # bright cedar handle highlight
    "E": ("green", 4),      # lit green mop head clamp
    "e": ("green", 2),      # shaded green mop head clamp
    "M": ("white", 5),      # clean wet cotton mop strand highlight
    "m": ("stone", 5),      # damp grey-white mop yarn mid
    "z": ("stone", 3),      # submerged mop yarn shadow
    "G": ("coolwhite", 4),  # soapy water ripple highlight
    "g": ("coolwhite", 2),  # grey soapy water surface
    "u": ("tile", 3),       # deeper water shadow inside rim
    "A": ("steel", 6),      # bright wire bail handle
    "a": ("steel", 4),      # mid steel wire lug / bail
    "K": ("steel", 1),      # dark wire shadow
    "P": ("white", 6),      # white plastic bail grip sleeve
}

SX_MOP_BUCKET_ROWS: list[str] = [
    "................",  # 0
    "............Tt..",  # 1  mop handle hanging cap
    "...........TTt..",  # 2  teal cap collar
    "...........CcW..",  # 3  diagonal wooden handle upper
    "..........Ccw...",  # 4
    "..........CcW...",  # 5
    ".........Ccw....",  # 6
    ".........CcW....",  # 7
    "........Ccw.....",  # 8
    "........CcW.....",  # 9
    ".......Ccw......",  # 10
    ".......CcW......",  # 11
    "......Ccw.......",  # 12
    "....OBBCcwbBO...",  # 13 3/4 bucket back rim + handle entering
    "...OHBgCcwguBO..",  # 14 bucket inner water + handle
    "..OHGgMmEeGguBO.",  # 15 soapy water + green mop clamp + strands
    "..OBgMMmzmGguunO",  # 16 bunched cotton mop yarn submerged in water
    "..aaHBbmzmgbbdaK",  # 17 front inner rim + side wire ear lugs
    "..OAOHHBBBBbdnAO",  # 18 bright 3/4 front plastic rim collar + wire
    "..OABBBbbbbddnAO",  # 19 upper molded bucket rib + wire bail
    "...OABBbbbbddAO.",  # 20 wire bail curving down front
    "...OBBAPPPaAdnO.",  # 21 wire bail + white plastic center grip
    "...OBBBbbbbddnO.",  # 22 tapered blue bucket body
    "...OBBBbbbbddnO.",  # 23 cylindrical plastic volume
    "...OBBBbbbbddnO.",  # 24
    "...OBBBbbbbddnO.",  # 25
    "....OBBbbbbdnO..",  # 26 lower bucket taper
    "....OnbbbbbnnOS.",  # 27 molded bottom foot ring
    ".....OOOOOOOOSS.",  # 28 dark navy bottom outline
    "......SSSSSSSS..",  # 29 grounded cast shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 3. jp-in-sx-art-display (32x32, w=2, h=2, kind="wall")
# Low 2-bay wooden art display shelf in school corridor / art room:
# - 8px parallel 3/4 cedar wood top shelf surface (y=9..16) + 1px front lip (y=17)
# - Student sculptures on top:
#   * Left (x=3..9): terracotta brown clay jar with elliptical mouth & handles
#   * Center (x=13..18): glossy sky-blue glazed flower vase
#   * Right (x=21..27): stacked abstract multi-clay totem sculpture
#   * Blank white name cards (2x2 / 3x2) placed neatly in front of each piece
# - Open 2-bay lower shelf (y=18..29) displaying painted ceramic art plates
# =============================================================================
SX_ART_DISPLAY_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "O": ("darkwood", 0),   # deep wood outer outline
    "D": ("darkwood", 1),   # deep recessed shelf cavity shadow
    "d": ("darkwood", 2),   # recessed wooden backboard
    "w": ("wood", 3),       # shaded wood upright / contact shadow
    "m": ("cedar", 3),      # mid-dark cedar wood trim
    "c": ("cedar", 4),      # warm cedar top surface mid
    "C": ("cedar", 5),      # lit cedar plank grain
    "L": ("cedar", 6),      # bright cedar front lip & top-left highlight
    # White name cards & ceramic highlights
    "W": ("white", 6),      # pure bright white card / specular dot
    "v": ("white", 4),      # shaded edge of white card / plate
    # Left artwork: brown terracotta clay jar
    "j": ("brick", 1),      # dark clay mouth hollow / outline
    "J": ("brick", 3),      # shaded terracotta belly
    "b": ("brick", 4),      # mid terracotta clay
    "B": ("brick", 5),      # lit terracotta shoulder
    "q": ("brick", 6),      # terracotta specular rim
    # Center artwork: sky-blue glazed flower vase
    "g": ("glass", 1),      # dark blue glaze outline
    "G": ("glass", 3),      # deep sky-blue glaze shadow
    "a": ("glass", 4),      # mid sky-blue ceramic glaze
    "A": ("glass", 5),      # bright sky-blue glaze
    "z": ("glass", 6),      # pale ice-blue glaze rim
    # Right artwork: stacked abstract clay sculpture + lower dishes
    "r": ("rooftile", 2),   # ochre/terracotta abstract shadow
    "R": ("rooftile", 4),   # mid ochre clay block
    "y": ("rooftile", 5),   # lit ochre clay
    "Y": ("cream", 5),      # cream sculptural ring lit
    "k": ("cream", 3),      # cream sculptural ring mid
    "K": ("cream", 1),      # cream clay outline
    "M": ("midori", 5),     # celadon green glaze lit
    "n": ("midori", 3),     # celadon green glaze mid
    "N": ("midori", 1),     # celadon dark outline
    "U": ("blue", 4),       # cobalt blue plate brushwork
    "P": ("red", 4),        # coral red plate motif
}

SX_ART_DISPLAY_ROWS: list[str] = [
    "................................",  # 0
    "................................",  # 1
    "..............gzAg..............",  # 2  sky-blue vase flared mouth
    "..............gAAg.....rRy......",  # 3  vase rim + abstract top fin
    "....jBBqj......aGg....rRyyN.....",  # 4  clay jar rim + vase neck + fin
    "...jBjjqBj.....aAg....KYYMnN....",  # 5  3/4 open jar mouth + abstract
    "..jBqBBbJjj...gWAAg..KYYkKMN....",  # 6  jar handles + vase gleam + ring
    "...jBBbbJj...gWAaAGg.KYK.kKN....",  # 7  jar belly + bulbous vase + aperture
    "...jBBbbJj...gAAaaGg..KYYkK.....",  # 8  sculptures above shelf back edge
    ".OOjBBbbJjOOOgAAaaGgOOryyRROOOO.",  # 9  shelf back edge behind sculptures
    ".OLCCbbbJCCCCCaAaaGCCCryyRRCCmO.",  # 10 top wood plane + sculpture bases
    ".OLcCCwwCCcCCCGGGGCCcCCrrrCCcmO.",  # 11 contact shadows on wood top
    ".OLCCCCCCCCcCCCCcCCCCcCCCCCCCmO.",  # 12 parallel wood grain on 8px top
    ".OLcCcCWWvCCCCcCCWWvCCCcCCWWvmO.",  # 13 3 blank white student name cards!
    ".OLCCCCWvvcCCcCCCWvvcCCcCCWvvmO.",  # 14 name cards resting on wood top
    ".OLcCCCCCCCcCCCCCCCCCcCCCCCCCmO.",  # 15 front expanse of 8px top shelf
    ".OLLLLLLLLLLLLLLLLLLLLLLLLLLLmO.",  # 16 crisp 1px bright cedar front lip
    ".OmmmmmmmmmmmmmmmmmmmmmmmmmmmmO.",  # 17 1px front fascia step
    ".OLmDDDDDDDDDDDDOODDDDDDDDDDDmO.",  # 18 under-lip cast shadow inside stiles
    ".OLmddddWUvdddddOOddddnMMndddmO.",  # 19 open bays + art plates top rims
    ".OLmdddWUPWvddddOOdddnMWMMnddmO.",  # 20 cobalt/coral plate & jade plate
    ".OLmdddWUWWvddddOOdddnMMMMnddmO.",  # 21 decorative plates on easel stands
    ".OLmddddWvvbyyddOOddddnMMnryymO.",  # 22 smaller clay bowls beside plates
    ".OLmddddwwwbrrddOOddddwwwwrRRmO.",  # 23 plate stand feet & bowl bases
    ".OLmCCCCCCCCCCCCOOCCCCCCCCCCCmO.",  # 24 lower shelf 3/4 wooden floor back
    ".OLmCcCCCCCCcCCCOOCCcCCCCCCcCmO.",  # 25 lower shelf 3/4 floor depth
    ".OLmLLLLLLLLLLLLOOLLLLLLLLLLLmO.",  # 26 lower shelf front lip inside stiles
    ".OLmmmmmmmmmmmmmOOmmmmmmmmmmmmO.",  # 27 wooden plinth kickboard
    ".OwwwwwwwwwwwwwwOOwwwwwwwwwwwwO.",  # 28 dark base trim
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 29 bottom wood outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 30 grounded cast shadow
    "................................",  # 31
]


# =============================================================================
# 4. jp-in-sx-drum-kit (32x32, w=2, h=2)
# South-facing school light-music club (keion) drum kit:
# - Back round black padded drum throne (x=13..18, y=1..5)
# - Center large red bass drum (x=10..21, y=13..28) with white front resonant
#   head, dark acoustic port hole, and chrome spurs
# - Two mounted rack toms above bass drum (x=9..15 & x=16..22, y=6..13) with
#   white elliptical top batter heads & glossy red shells
# - Viewer's left: golden hi-hat cymbals on tripod stand + snare drum (white
#   elliptical top head)
# - Viewer's right: large red floor tom (white elliptical top head) + gleaming
#   golden ride/crash cymbal on chrome boom stand
# =============================================================================
SX_DRUM_KIT_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "K": ("kuro", 0),       # deep outline / bass drum port hole
    "k": ("kuro", 1),       # black throne rim / rubber feet
    "t": ("kuro", 3),       # padded black throne seat mid
    "T": ("kuro", 4),       # padded throne top-left sheen
    # Chrome hardware, rims & stands
    "c": ("steel", 1),      # dark steel hardware outline
    "s": ("steel", 3),      # shaded steel stand / hoop
    "m": ("steel", 4),      # mid chrome rim / lug
    "M": ("steel", 5),      # bright chrome hoop / stand pole
    "C": ("steel", 6),      # specular chrome glint
    # Drumheads (crisp white ellipses)
    "W": ("white", 6),      # bright white drumhead center
    "w": ("white", 5),      # off-white drumhead mid
    "v": ("white", 3),      # shaded drumhead edge near rim
    "g": ("coolwhite", 2),  # subtle logo mark / head shading
    # Red lacquer drum shells
    "O": ("red", 0),        # deep wine-red shell outline
    "n": ("red", 1),        # dark red shell shadow
    "r": ("red", 2),        # shaded red shell
    "R": ("red", 3),        # rich red shell mid
    "P": ("red", 4),        # lit red shell
    "H": ("red", 5),        # glossy red lacquer highlight
    # Golden brass cymbals (hi-hat & crash/ride)
    "b": ("yellow", 1),     # dark bronze cymbal edge/underside
    "y": ("yellow", 2),     # shaded brass cymbal
    "Y": ("yellow", 3),     # rich gold cymbal body
    "G": ("yellow", 4),     # bright gold cymbal sheen
    "F": ("yellow", 5),     # gleaming gold cymbal specular / bell
}

SX_DRUM_KIT_ROWS: list[str] = [
    "................................",  # 0
    ".............kTTtk..............",  # 1  back round drum throne top
    "............kTTTttk.............",  # 2  3/4 elliptical padded seat
    "............ktttttk.............",  # 3  throne seat front rim
    ".............kkkkk.........sC...",  # 4  throne underside + boom tip
    "...............Ms.......bGGFGb..",  # 5  throne post + golden cymbal top
    "..........mCCmm..mCCmm.bGFGGYYb.",  # 6  twin rack tom rims + ride cymbal
    ".........mWWWWwmMWWWWwmbyYYYYyb.",  # 7  2 white elliptical tom heads!
    "...sC....mWwwwvmMWwwwvm.bbyybb..",  # 8  hi-hat clutch + tom heads + cymbal
    ".bGGCGb...mCCmm..mCCmm.....Ms...",  # 9  golden hi-hat ellipse + tom rims
    "bGFGGYYb.OHPRrnOOHPRrnO....Ms...",  # 10 hi-hat + red rack tom shells
    "bkkYYkkb.OPCMrnOOPCMrnO....Ms...",  # 11 hi-hat seam + chrome tom lugs
    ".bbyybb..OOnrrnOOOnrrnO....Ms...",  # 12 lower rack toms
    "...Ms.....OOOOmmCMOOOO.mCCCCmm..",  # 13 tom mount + floor tom back rim
    "...Ms.mCCCmmOHPPRRrnO.mWWWWWWwm.",  # 14 snare head top + bass shell + floor tom
    "...MsmWWWWwwmOPCMRrnO.mWWwwwwvm.",  # 15 white snare ellipse + bass top + floor tom
    "...MsmWWwwwvmmmCCCCmm.mWwwwwwvm.",  # 16 snare head + bass front hoop + floor tom
    "...Ms.mCCCCmm.mWWWWWWm.mCCCCCmm.",  # 17 snare rim + rounded bass white head
    "...Ms.sMCMs..mWWggggWwmOHPPRRrnO",  # 18 shallow chrome snare + bass logo + floor tom
    "...Ms.ssMss..mWWWWWWWwmOPCRRMsnO",  # 19 snare basket + bass front head + vertical lugs
    "...Ms...Ms...mWWWWWWWwmOPCRRMsnO",  # 20 stand stems + bass head + vertical chrome lugs
    "...Ms...Ms...mWWWWKKWwmOPCRRMsnO",  # 21 bass drum black acoustic port hole + lugs
    "...Ms...Ms...mWWWWKKWwmOPCRRMsnO",  # 22 port hole + vertical floor tom lugs
    "...Ms...Ms...mWWwwwwvvmOOnrrrnOO",  # 23 lower bass head + floor tom bottom hoop
    "..sMMs.sMMs...mWWWWwvm.sOOOOOOOs",  # 24 tripod joints + rounded bass rim + legs
    "..s.MsMs.Ms..smCCCCms..Ms..Ms.Ms",  # 25 chrome tripod legs + bass hoop
    ".ks.Mks..MskMssOOOOssMkMs..Ms.Mk",  # 26 bass drum chrome spurs + stand legs
    ".k..kMsk..kks..SSSS..skk...k..kS",  # 27 hi-hat pedal + rubber tripod feet
    "..SSSSSS..SSSSS....SSSSS..SSSSS.",  # 28 grounded cast shadows
    "...........SSSSSSSSSSSS.........",  # 29 bass drum center ground shadow
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 5. jp-in-sx-hall-bench (32x32, w=2, h=2, kind="floor")
# Backless 2-tile wooden school corridor bench:
# - 8px deep parallel 3/4 wooden seat top (y=12..19) divided into THREE distinct
#   warm cedar planks (y=12..13, 15..16, 18..19) with dark 1px plank gaps (y=14, 17),
#   subtle wood grain & wooden dowel pegs near both ends
# - 1px front bevel edge (y=20) + 1px shaded wooden apron bar (y=21)
# - Sturdy thick wooden front legs (y=21..28) + recessed rear legs (y=21..25)
#   connected by a long horizontal wooden stretcher crossbar (y=24..25)
# =============================================================================
SX_HALL_BENCH_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded floor cast shadow
    "O": ("wood", 0),       # deep warm wood outline
    "D": ("wood", 1),       # dark plank gap / recessed back leg shadow
    "d": ("wood", 2),       # shaded under-apron / back leg mid
    "w": ("wood", 3),       # front leg shaded bevel / dowel peg
    "m": ("cedar", 3),      # warm mid-dark cedar front bevel
    "c": ("cedar", 4),      # warm cedar plank body
    "C": ("cedar", 5),      # lit cedar plank grain
    "L": ("cedar", 6),      # bright top-left & front-lip cedar highlight
    "f": ("floorwood", 4),  # golden wood grain accent streak
}

SX_HALL_BENCH_ROWS: list[str] = [
    "................................",  # 0
    "................................",  # 1
    "................................",  # 2
    "................................",  # 3
    "................................",  # 4
    "................................",  # 5
    "................................",  # 6
    "................................",  # 7
    "................................",  # 8
    "................................",  # 9
    "................................",  # 10
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOO..",  # 11 back outline of bench top
    ".OLCCCCCCCCfCCCCCCCCfCCCCCCCCmO.",  # 12 Plank 1 upper lit grain
    ".OLCcCwCCCCccCCCCCCccCCCCwCCcmO.",  # 13 Plank 1 lower + end dowel pegs
    "..ODDDDDDDDDDDDDDDDDDDDDDDDDDO..",  # 14 Gap 1 (notched 1px at ends!)
    ".OLCCCCfCCCCCCCCfCCCCCCCCfCCCmO.",  # 15 Plank 2 upper lit grain
    ".OLCccwCCCCCCccCCCCCCccCCwCCcmO.",  # 16 Plank 2 lower + end dowel pegs
    "..ODDDDDDDDDDDDDDDDDDDDDDDDDDO..",  # 17 Gap 2 (notched 1px at ends!)
    ".OLCCCCCCCCfCCCCCCCCfCCCCCCCCmO.",  # 18 Plank 3 upper lit grain
    ".OLLLLwLLLLLLLLLLLLLLLLLLwLLLmO.",  # 19 Plank 3 crisp bright front top edge
    ".OmmmmmmmmmmmmmmmmmmmmmmmmmmmmO.",  # 20 1px vertical plank front thickness
    "..OOmmwOddOOOOOOOOOOOOddOOmmwO..",  # 21 under-seat apron + separated front/rear legs
    "..OCCCwOddO....OO....OddOOCCwO..",  # 22 front legs + distinct recessed rear legs
    "..OCccwOddO....OO....OddOOCcwO..",  # 23 3/4 depth offset between front & back legs
    "..OCccwOmmmmmmmccmmmmmmmOOCcwO..",  # 24 long horizontal wooden crossbar lit top
    "..OCccwOddddddddddddddddOOCcwO..",  # 25 crossbar shaded bottom + rear leg feet
    "..OCccwOSSS..........SSSOOCcwO..",  # 26 rear leg ground shadows
    "..OCccwO..SSSSSSSSSSSS..OOCcwO..",  # 27 front legs extending lower in 3/4
    "..OOOOOO................OOOOOO..",  # 28 sturdy front leg bottoms
    "...SSSSSS................SSSSSS.",  # 29 front leg grounded cast shadows
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 6. jp-in-sx-roof-bench (32x32, w=2, h=2, kind="floor")
# Weathered outdoor school rooftop bench (faded grey-brown slats + rusted iron):
# - Raised rusted tubular-iron loop armrests at both ends (x=1..4, x=27..30, y=8..28)
# - 11px deep parallel 3/4 seat top (y=11..21) built from FOUR weathered
#   grey-taupe wooden slats (y=11..12, 14..15, 17..18, 20..21) with 1px dark
#   gaps (y=13, 16, 19), rain stains, sun-bleached patches, and carriage bolts
# - Rusted iron legs & central iron under-brace + grounded cast shadow
# =============================================================================
SX_ROOF_BENCH_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "K": ("kuro", 0),       # deep dark iron/slat outline
    "k": ("kuro", 1),       # dark gap between weathered slats
    # Rusted iron frame, armrests & legs
    "i": ("steel", 1),      # dark iron shadow
    "I": ("steel", 2),      # mid-dark iron bar
    "s": ("steel", 3),      # lit iron armrest pipe
    "M": ("steel", 4),      # dull metallic iron highlight
    "r": ("brick", 2),      # dark rust pit
    "R": ("brick", 4),      # orange-red rust patch on iron
    "c": ("cha", 4),        # warm rust oxidation streak
    # Sun-bleached & rain-stained grey-brown wooden slats
    "g": ("flagstone", 1),  # dark rain-stain blotch / damp edge
    "f": ("flagstone", 2),  # dark weathered wood shadow
    "w": ("flagstone", 3),  # mid weathered grey-brown wood
    "W": ("flagstone", 4),  # sun-faded taupe wood
    "L": ("stone", 5),      # sun-bleached pale grey wood highlight
    "p": ("soil", 3),       # brownish weathered wood streak
    "m": ("moss", 2),       # tiny rooftop lichen/moss fleck
}

SX_ROOF_BENCH_ROWS: list[str] = [
    "................................",  # 0
    "................................",  # 1
    "................................",  # 2
    "................................",  # 3
    "................................",  # 4
    "................................",  # 5
    "................................",  # 6
    "................................",  # 7
    "..KMsRK..................KsMRK..",  # 8  raised rusted iron armrest tops!
    ".KMsIiIK................KMRiIiK.",  # 9  3/4 loop armrest front & rear bends
    ".KMRKiiKKKKKKKKKKKKKKKKKKiiKsMK.",  # 10 armrest posts + seat back outline
    ".KsIKiWLWWpWWWWggWWWWLWWWiKMRK..",  # 11 Slat 1 upper weathered grey-brown
    ".KRIKiwfwwwpwwwgfwwwwWwfwiKsIK..",  # 12 Slat 1 lower + rain stain + bolts
    ".KsIKikkkkkkkkkkkkkkkkkkkiKiiK..",  # 13 Slat Gap 1
    ".KMsKiWWLLWWWWpWWWWggWWLWiKMsK..",  # 14 Slat 2 upper sun-bleached grain
    ".KiIKiwfwmwwwwpfwwwgfwwfwiKRIK..",  # 15 Slat 2 lower + lichen fleck
    ".KRIKikkkkkkkkkkkkkkkkkkkiKsIK..",  # 16 Slat Gap 2
    ".KsIKiWLWWggWWWWpWWWWLLWWiKMsK..",  # 17 Slat 3 upper
    ".KiIKiwfwwgfwwwwpwwwwWwfwiKiIK..",  # 18 Slat 3 lower + damp rain stain
    ".KsIKikkkkkkkkkkkkkkkkkkkiKRIK..",  # 19 Slat Gap 3
    ".KMsKiLLLLpLLLLWWLLLLgLLLiKsIK..",  # 20 Slat 4 front lit bleached edge
    ".KRIKiffffgffffffffffgfffiKMsK..",  # 21 Slat 4 front vertical bevel
    "..KRIiriiiiiiiiRRiiiiiiiirIRK...",  # 22 rusted iron under-seat frame bar
    "..KsIKiKiiiiiiiIriiiiiiiKiKsK...",  # 23 connected rusted iron cross-truss rail
    "..KRIKri..KKK..Ri..KKK..irKRK...",  # 24 rusted iron leg posts + truss brackets
    "..KsIKKK.......KK.......KKKsK...",  # 25 rear iron legs grounded + center bracket
    "..KiIKSSS..............SSSKRK...",  # 26 rear leg cast shadows
    ".KMsrIK..SSSSSSSSSSSSSS..KIsMK..",  # 27 front iron legs bolted flange feet
    ".KKKKKK..................KKKKKK.",  # 28 iron baseplate outline
    "..SSSSSS..................SSSSSS",  # 29 grounded cast shadows
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 7. jp-in-sx-umbrella-rack (32x32, w=2, h=2, kind="floor")
# School entrance (shokou-guchi) long metal 2x7 grid umbrella rack:
# - 8px deep 3/4 rectangular steel top grid (x=2..30, y=11..18) divided cleanly
#   into 2 rows x 7 square holes (3px wide each: x=3..5,7..9,11..13,15..17,
#   19..21,23..25,27..29; 1px dividers at x=6,10,14,18,22,26)
# - 4 folded umbrellas rising above with curved J-handles and extending down
#   through the open steel frame into the bottom water drip pan:
#   * Slot (R1,C1 x=3..5): Navy umbrella
#   * Slot (R2,C2 x=7..9): Red umbrella
#   * Slot (R1,C4 x=15..17): Clear vinyl umbrella (white plastic J-handle)
#   * Slot (R2,C6 x=23..25): Green umbrella (wood J-handle)
# - 10 remaining grid cells stay dark empty holes so the 2x7 grid reads clearly!
# =============================================================================
SX_UMBRELLA_RACK_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "K": ("kuro", 0),       # deep dark empty grid hole / outline
    "k": ("kuro", 1),       # grid hole inner wall shadow
    # Painted institutional steel grid & drip pan
    "i": ("steel", 1),      # dark steel frame outline
    "d": ("steel", 2),      # shaded steel leg / drip pan wall
    "s": ("steel", 3),      # mid steel fascia
    "m": ("steel", 4),      # lit grid divider bar
    "M": ("steel", 5),      # bright top steel grid frame
    "C": ("steel", 6),      # specular steel corner highlight
    "p": ("tile", 2),       # damp puddle sheen inside drip tray
    "L": ("cream", 5),      # tiny institutional front label plate
    # Umbrella 1: Navy (x=3..5)
    "N": ("navy", 4),       # lit navy umbrella fabric
    "n": ("navy", 2),       # shaded navy fabric / handle
    # Umbrella 2: Red (x=7..9)
    "R": ("red", 4),        # bright red umbrella fabric
    "r": ("red", 2),        # shaded red umbrella fold
    "H": ("red", 5),        # red handle/fabric highlight
    # Umbrella 3: Clear vinyl (x=15..17)
    "W": ("white", 6),      # white plastic J-handle / vinyl specular
    "v": ("coolwhite", 4),  # translucent-look vinyl fold
    "g": ("glass", 5),      # sky-tint clear vinyl sheen
    # Umbrella 4: Green (x=23..25) + wood handle
    "G": ("green", 4),      # lit emerald green umbrella fabric
    "e": ("green", 2),      # shaded green umbrella fold
    "c": ("cedar", 5),      # wooden J-handle lit
    "w": ("wood", 3),       # wooden J-handle shaded
}

SX_UMBRELLA_RACK_ROWS: list[str] = [
    "................................",  # 0
    "................................",  # 1
    "................................",  # 2
    "...............WWW..............",  # 3  clear vinyl umbrella white J-handle
    "..nnn..........W.W..............",  # 4  navy umbrella J-handle
    "..n.n...HHH....W.........ccw....",  # 5  red & green J-handles
    "....n...H.r....W.........c.w....",  # 6  curved J-hook tips
    "....n...H......W.........c......",  # 7  umbrella stems
    "...NnN..r.....WgW........c......",  # 8  navy & vinyl canopy collars
    "...NnN.RRr....Wvg.......GGe.....",  # 9  folded umbrella collars above rack
    "..iNnNmRRrmMMMWvgmMMMmMMGGemMMi.",  # 10 steel grid back rim (x=2..30)
    "..iNnNmRRrmKKKWvgmKKKmKKGGemKKi.",  # 11 Row 1: 7 cells (C1 navy, C4 vinyl; R2 rising in front)
    "..iNnNmRRrmkkkWvgmkkkmkkGGemkki.",  # 12 Row 1 lower holes
    "..iMMMmRRrmMMMMMMmMMMmMMGGemMMi.",  # 13 Middle horizontal grid divider bar!
    "..iKKKmRRrmKKKKKKmKKKmKKGGemKKi.",  # 14 Row 2: 7 cells (C2 red, C6 green; 5 empty dark holes!)
    "..ikkkmnRrmkkkkkkmkkkmkkGeemkki.",  # 15 Row 2 lower holes
    "..iCCCCCCCCCCCCCCCCCCCCCCCCCCMi.",  # 16 crisp bright front steel grid lip
    "..isssssssssssLLLLsssssssssssdi.",  # 17 front steel fascia + tiny label plate
    "..iiidiiiiiiiiiiiiiiiiiiiiidiii.",  # 18 under-frame shadow edge
    "..iMdiNnN.RRr..idvgi...GGe.iMdi.",  # 19 open lower space: umbrella shafts!
    "..iMdi.nN.RRr..idvgi...GGe.iMdi.",  # 20 folded tips passing down through rack
    "..iMdi.nN..Rr..id.gi....Ge.iMdi.",  # 21 open tubular steel legs + center post
    "..iMdi.n...Rr..id.g.....Ge.iMdi.",  # 22 tapered umbrella ferrule tips
    "..iMdmMMMMMRrMMmdMgMMMMMGeMMmdi.",  # 23 drip pan back 3/4 rim
    "..iMdsdpdpdRrpdpdpgdpdpdGepdsdi.",  # 24 recessed wet steel drip pan interior
    "..iMdsddddddddddddddddddddddsi..",  # 25 drip pan front lip
    "..iMdiiiiiiiiiiiiiiiiiiiiiiidi..",  # 26 drip pan underside
    "..iMdiS...................SiMdi.",  # 27 steel corner legs + rubber feet
    "..iiiiS...................Siiii.",  # 28 grounded leg bases
    "...SSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 29 grounded cast shadow
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 8. jp-in-sx-trophy-case (32x48, w=2, h=3, kind="wall")
# School club trophy glass showcase cabinet (2 tiles wide, 3 tiles tall):
# - 8px deep parallel 3/4 dark walnut wood top (y=2..9) + cornice lip (y=10..11)
# - Double glass showcase (y=13..34, left pane x=3..14, center frame x=15..16,
#   right pane x=17..28) with 2 display tiers:
#   * Upper tier (y=14..22): Gold championship cup + wooden shield plaque (left);
#     tall Silver cup with red/white ribbon + gold framed plaque (right)
#   * Lower tier (y=25..33): Medal stand with gold/silver V-ribbon medals +
#     brass bowl trophy (left); crimson banner shield + silver star column (right)
#   * Crisp diagonal glass reflections across both panes
# - Lower paneled dark-wood base cabinet doors (y=35..45) with brass handles
# =============================================================================
SX_TROPHY_CASE_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "O": ("darkwood", 0),   # deepest walnut outline
    "D": ("darkwood", 1),   # dark showcase shadow / cornice under-shadow
    "d": ("darkwood", 2),   # dark walnut door panel recess
    "w": ("darkwood", 4),   # mid walnut frame & top wood
    "W": ("darkwood", 5),   # lit walnut top & door bevel
    "c": ("wood", 5),       # warm mahogany highlight grain
    "L": ("cedar", 5),      # bright cornice edge highlight
    # Velvet glass interior & diagonal glass reflections
    "B": ("navy", 0),       # deep velvet-navy cabinet backdrop
    "b": ("navy", 1),       # subtle interior depth tone
    "g": ("glass", 4),      # glass shelf edge / soft reflection
    "G": ("glass", 6),      # crisp diagonal glass reflection streak!
    # Gold & Bronze trophies, plaques, medals, brass knobs
    "y": ("yellow", 2),     # shaded gold / bronze
    "Y": ("yellow", 3),     # rich gold trophy body
    "F": ("yellow", 4),     # bright gold trophy highlight
    "Q": ("yellow", 5),     # gleaming gold specular
    "o": ("orange", 3),     # warm bronze / copper plaque tone
    # Silver trophies & white highlights
    "P": ("white", 6),      # pure specular gleam / white ribbon
    "A": ("coolwhite", 5),  # bright silver cup body
    "a": ("coolwhite", 3),  # mid silver trophy shading
    "s": ("steel", 3),      # dark silver stem / lock hardware
    # Ribbons & banners
    "R": ("red", 4),        # crimson victory ribbon / banner
    "r": ("red", 2),        # shaded crimson banner
    "U": ("blue", 4),       # blue medal V-ribbon
}

SX_TROPHY_CASE_ROWS: list[str] = [
    "................................",  # 0
    "................................",  # 1
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 2  top back outline
    ".OLccccccccccccccccccccccccccwO.",  # 3  8px 3/4 dark walnut top outer frame
    ".OWwWWWWcWWWWWWcWWWWWWcWWWWWdDO.",  # 4  inset walnut wood panel top
    ".OWwdwwwwWwwwwwwWwwwwwwWwwwwdDO.",  # 5  cabinetmaker bevel & wood grain
    ".OWwdWWWWWcWWWWWWWWcWWWWWWWWdDO.",  # 6
    ".OWwdwwwwwwwwWwwwwwwwwWwwwwwdDO.",  # 7
    ".OWwdddddddddddddddddddddddddDO.",  # 8  inset panel front bevel
    ".OLLLLLLLLLLLLLLLLLLLLLLLLLLLwO.",  # 9  front edge of 8px top plane
    ".OcccccccccccccccccccccccccccwO.",  # 10 moulded cornice lip
    ".OwwwwwwwwwwwwwwwwwwwwwwwwwwwDO.",  # 11 lower cornice fascia
    ".ODDDDDDDDDDDDDDDDDDDDDDDDDDDDO.",  # 12 deep cornice overhang shadow
    ".OWwBBBBGGBBBBBWwBBBBGGBBBBBwWO.",  # 13 glass panes top + diagonal reflections
    ".OWwBBGGQFQGyBBWwBBGGPAaRBBBwWO.",  # 14 gold cup rim (L) + silver cup & ribbon (R)
    ".OWwBGByQFQYyBBWwBGBaPAaRPBBwWO.",  # 15 trophy handles & victory ribbon
    ".OWwGByYQFQYyBBWwGBBbPAaBbBBwWO.",  # 16 gleaming gold & silver chalices
    ".OWwBBBByFyBcccWwBBBBaAaBYYYwWO.",  # 17 stems + wooden shield & gold plaque
    ".OWwBBBBBYBBcFcWwBBBBBaBBYPYwWO.",  # 18 trophy stems + plaque emblems
    ".OWwBBBBFYFBcYcWwBBBBaAaBYYYwWO.",  # 19 flared trophy pedestals + plaques
    ".OWwBBBBwwwBcccWwBBBBwwwBwwwWWO.",  # 20 wooden trophy plinth bases
    ".OWwBBBBFQFBBBBWwBBBBPAPBBBBwWO.",  # 21 tiny gold/silver base nameplates
    ".OWwgggggggggggWwgggggggggggwWO.",  # 22 glass middle shelf plank!
    ".OWwDDDDDDDDDDsFsDDDDDDDDDDDwWO.",  # 23 shelf shadow + brass sliding-glass lock
    ".OWwBBBBBBBBBBsFsBBBBBBBBBBBwWO.",  # 24 Tier 2 top + center lock catch
    ".OWwBddddBBBBBBWwBBBBBBBQFQBwWO.",  # 25 medal board top + star figure top
    ".OWwBdRBUdByFQYWwBRRRRBByYyBwWO.",  # 26 V-ribbon medals + bowl + banner + column
    ".OWwBdFBPdBBFQYWwBRFQRBBaAaBwWO.",  # 27 gold & silver medals + banner crest
    ".OWwBdUBRdBBByBWwBRFYRBBaAaGGWO.",  # 28 second medal pair + glass reflection
    ".OWwBdPBFdBByYyWwBRrRrGBaAaGwWO.",  # 29 lower medals + reflection streak
    ".OWwBdddddBGwwwWwBBrBrBBwwwBwWO.",  # 30 velvet stand + banner fringe + base
    ".OWwBBBBBBGBBBBWwBBBBBBBBBBBwWO.",  # 31 glass reflection near bottom corner
    ".OWwcccccccccccWwcccccccccccwWO.",  # 32 showcase interior wooden deck
    ".OWwwwwwwwwwwwwWwwwwwwwwwwwwwWO.",  # 33 glass frame lower rail
    ".ODDDDDDDDDDDDDDDDDDDDDDDDDDDDO.",  # 34 shadow groove above base cabinet
    ".OWWWWWWWWWWWWWOOwwwwwwwwwwwwWO.",  # 35 base cabinet top stile
    ".OWwcccccccccwWOOwcccccccccwwWO.",  # 36 recessed wooden cabinet doors top
    ".OWwcdddddddwwWOOwcdddddddwwwWO.",  # 37 paneled dark walnut doors
    ".OWwcddddddFwwWOOwcFddddddwwwWO.",  # 38 brass door handles near center!
    ".OWwcddddddywwWOOwcyddddddwwwWO.",  # 39 brass handle lower lugs
    ".OWwcdddddddwwWOOwcdddddddwwwWO.",  # 40
    ".OWwcdddddddwwWOOwcdddddddwwwWO.",  # 41
    ".OWwwwwwwwwwwwWOOwwwwwwwwwwwwWO.",  # 42 door bottom rails
    ".ODDDDDDDDDDDDDOODDDDDDDDDDDDDO.",  # 43 plinth recess groove
    ".OWwwwwwwwwwwwwwwwwwwwwwwwwwwDO.",  # 44 wooden kickboard plinth
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",  # 45 bottom dark wood outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 46 grounded cast shadow
    "................................",  # 47
]


# =============================================================================
# 9. jp-in-tokonoma (32x48, w=2, h=3, kind="wall")
# Traditional washitsu Tokonoma alcove (full 2-tile wall width 32x48):
# - 7px 3/4 cedar architectural header top plane (y=1..7) + upper plaster
#   header & cedar otoshigake lintel beam (y=8..11)
# - Natural gnarled dark-wood Tokobashira trunk pillar on left (x=0..3, y=7..45)
#   and clean cedar post on right (x=29..31)
# - Recessed warm juraku earthen plaster wall (x=4..28, y=12..35) with inner
#   left/top alcove depth shadow
# - Hanging kakejiku scroll (x=8..17, y=13..32): hanging cord & wooden rod,
#   celadon silk brocade mounting, white washi center with sumi-e round Enso
#   ink circle & red hanko seal; plus slender bamboo yahazu hanging rod (x=27)
# - 8px deep 3/4 raised polished wooden dais (y=36..43) + lacquered dark
#   tokogamachi front beam (y=44..45)
# - Cobalt-blue ceramic flower vase & blooming plum branch on dais (x=19..26)
# =============================================================================
JP_TOKONOMA_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded floor shadow
    "O": ("darkwood", 0),   # deepest wood/lacquer outline
    "D": ("darkwood", 1),   # dark lacquer tokogamachi & Tokobashira shadow
    "d": ("darkwood", 3),   # mid-dark gnarled Tokobashira bark
    "p": ("darkwood", 5),   # lit Tokobashira natural grain knot
    # Cedar header, right post & lintel (otoshigake)
    "c": ("cedar", 3),      # shaded cedar post/beam
    "C": ("cedar", 4),      # mid cedar architectural wood
    "L": ("cedar", 5),      # lit cedar beam / top plane
    "H": ("cedar", 6),      # bright cedar front lip
    # Juraku earthen plaster alcove wall
    "e": ("straw", 0),      # deep alcove corner shadow on earth wall
    "s": ("straw", 1),      # shaded juraku earthen plaster
    "E": ("straw", 2),      # main warm olive-ochre earthen wall
    "q": ("straw", 3),      # subtle mineral plaster fleck / bamboo rod
    "Q": ("straw", 5),      # lit bamboo yahazu hanging pole
    # Hanging scroll (kakejiku)
    "k": ("kuro", 1),       # black hanging cord / roller tip / dark sumi ink
    "i": ("kuro", 3),       # mid sumi ink brushstroke
    "g": ("kuro", 5),       # dry-brush light sumi ink transition
    "m": ("midori", 3),     # shaded celadon silk scroll mounting
    "M": ("midori", 5),     # lit celadon silk brocade
    "W": ("white", 6),      # bright white washi paper / blossom highlight
    "w": ("cream", 5),      # warm washi paper tone
    "R": ("red", 3),        # vermilion hanko artist seal
    # Raised alcove floor dais & lacquered tokogamachi
    "f": ("floorwood", 1),  # dais inner depth shadow
    "F": ("floorwood", 3),  # warm polished keyaki dais board
    "A": ("floorwood", 4),  # lit polished wooden dais surface
    "T": ("wood", 5),       # specular gleam on lacquered front beam
    # Cobalt-blue vase & flowering Ikebana branch
    "N": ("navy", 1),       # deep cobalt vase outline/shadow
    "b": ("blue", 2),       # shaded blue ceramic vase
    "B": ("blue", 4),       # rich cobalt blue glaze
    "Z": ("blue", 5),       # bright blue ceramic highlight
    "v": ("foliage", 2),    # dark leaf / twig accent
    "V": ("foliage", 4),    # fresh green Ikebana leaf
    "P": ("pink", 4),       # pink plum blossom
}

JP_TOKONOMA_ROWS: list[str] = [
    "................................",  # 0
    "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",  # 1  top ceiling beam back outline
    "OLLLLLLLLCLLLLLLLLLLCLLLLLLLLLcO",  # 2  7px 3/4 cedar architectural top
    "OLCCCCCCCCCCCCCCCCCCCCCCCCCCCCcO",  # 3
    "OLLLLLLLLLLLLLCLLLLLLLLLLLLLLLcO",  # 4
    "OLCCCCCCCLLLLLLLLLLLLCCCCCCCCCcO",  # 5
    "OLLLLLLLLCCCCCCCCCCCCLLLLLLLLLcO",  # 6
    "OHHHHHHHHHHHHHHHHHHHHHHHHHHHHHcO",  # 7  front lip of 7px top header
    "ODpdOEsEEqEEEEEEEsEEEEEEqEEOOLcO",  # 8  Tokobashira top + small plaster header
    "ODdpOEEsEEEEEEEEEEEsEEEEEEEOOLcO",  # 9  juraku upper header wall (kokabe)
    "ODpdOLLLLLLLLLLLLLLLLLLLLLLOOLcO",  # 10 cedar otoshigake lintel beam
    "ODdpOccccccccccccccccccccccOOLcO",  # 11 lintel lower edge
    "ODpdOeeeeeeeeeeeeeeeeeeeeeeOOLcO",  # 12 deep shadow cast by lintel into alcove!
    "ODpdOesEEEEekkeEEEEEEEEEEEEOOLcO",  # 13 alcove wall + scroll hanging cord peak
    "ODdpOesEEEekEEkeEEqEEEEEEEEOOLcO",  # 14 triangular hanging cord
    "ODpdOesEkkLLLLLLkkEEEEEEEEEOOLcO",  # 15 top wooden scroll rod
    "ODppOesEEEMMMMMMMMEEEqEEEEEOOLcO",  # 16 celadon silk scroll top
    "ODddOekEEEMwwwwwwMEEEEEEEsEOOLcO",  # 17 yahazu forked hook + scroll trim
    "ODpdOeQEEEMWWWWWWMEEEsEEEEEOOLcO",  # 18 bamboo hanging rod + white washi
    "ODdpOeQEEEMWWkikWMEEEEEEEEEOOLcO",  # 19 Enso round ink circle top arc!
    "ODpdOeQEEEMWkWWWiMEEEqEEEEEOOLcO",  # 20 sumi-e Enso left & right arcs
    "ODdpOeQEEEMWkWWWiMEEEEEEEEEOOLcO",  # 21 Enso circle open brush loop
    "ODpdOeQEEEMWWiggWMEEEPPEEEEOOLcO",  # 22 Enso dry-brush close + plum blossom!
    "ODppOeQEEEMWWWWWWMEEVPddVEEOOLcO",  # 23 Ikebana branch arching with blossom
    "ODddOeQEEEMWRWWWWMEsEEddPWEOOLcO",  # 24 red hanko seal + branch & white bloom
    "ODpdOeQEEEMWRWWWWMEEEVPddEEOOLcO",  # 25 hanko seal + leaves & twig
    "ODdpOeQEEEMWwwwwWMEEEsEddVEOOLcO",  # 26 lower washi paper + woody stem
    "ODpdOeQEEEMMMMMMMMEEEEVddEEOOLcO",  # 27 lower celadon silk brocade
    "ODdpOeQEEEMMMMMMMMEEEsEddEEOOLcO",  # 28 silk bottom margin + stem
    "ODpdOeQEkkCCCCCCCCkkEEvddEEOOLcO",  # 29 scroll bottom wooden roller & black knobs!
    "ODppOeQEEEEEEEEEEqEEEEvddEEOOLcO",  # 30 earthen wall below scroll + stems
    "ODddOeQEEqEEEEEEEEEEENZBZNEOOLcO",  # 31 3/4 elliptical blue ceramic vase rim!
    "ODpdOeQEEEEEEEEEsEEEENbBbNEOOLcO",  # 32 blue vase slender neck
    "ODdpOeQEEEEEqEEEEEEEENBWBbNOOLcO",  # 33 cobalt vase shoulder + white glaze gleam
    "ODpdOeQEEEEEEEEEEsEENZBZBbNOOLcO",  # 34 bamboo rod lower shaft + cobalt belly
    "ODdpOfkfffffffffffffNZBBbbNOOLcO",  # 35 rod end ferrule + wall base + vase belly
    "ODpdOfAAAAAAAAAAAAAAAZBBbbNOOLcO",  # 36 8px 3/4 raised wooden dais top plane
    "ODppOfAAFFFFFFFFAAAAANBBBNOOOLcO",  # 37 polished keyaki dais + vase lower curve
    "ODddOfAAAAAAAAAAAAAAAAfNNfAOOLcO",  # 38 vase base + contact shadow on dais!
    "ODpdOfAAAAFFFFFFFFAAAAAAAAAOOLcO",  # 39 lustrous horizontal dais wood grain
    "ODdpOfAAAAAAAAAAAAAAAAAAAAAOOLcO",  # 40
    "ODpdOfAAFFFFFFFFFFFFAAAAAAAOOLcO",  # 41
    "ODdpOfAAAAAAAAAAAAAAAAAAAAAOOLcO",  # 42 front expanse of 8px alcove dais
    "ODpdOTTTTTTTTTTTTTTTTTTTTTTOOLcO",  # 43 glossy top edge of lacquered tokogamachi
    "ODppODDDDDDDDDDDDDDDDDDDDDDOOLcO",  # 44 dark lacquered front beam (tokogamachi)
    "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",  # 45 bottom architectural base outline
    ".SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 46 grounded floor shadow
    "................................",  # 47
]


# =============================================================================
# 10. jp-in-trash-bins (16x16, w=1, h=1, kind="floor")
# Three compact kitchen recycling bins side-by-side (blue, green, yellow lids):
# - Three distinct notched silhouettes across x=0..14 (5px per bin + x=15 shadow)
# - Each bin has a full 4px 3/4 colored flip-lid top plane (y=2..5: Blue left,
#   Green center, Yellow right) with push-flap slot at y=3 & bright lip at y=5
# - Clean off-white/cool-grey plastic bin bodies (y=7..13) with vertical seam
#   separation and matching color-coded 2x2 recycling sticker badges (y=9..10)
# - Individual notched base feet (y=14) + grounded bottom-right shadow (y=15)
# =============================================================================
JP_TRASH_BINS_LEGEND: dict[str, tuple[str, int]] = {
    "S": ("asphalt", 0),    # grounded cast shadow
    "K": ("steel", 1),      # dark bin base / separation crevice
    "s": ("coolwhite", 1),  # shaded plastic bin side wall
    "g": ("coolwhite", 3),  # mid off-white bin body
    "W": ("white", 5),      # lit off-white bin left-front face
    # Blue lid & sticker (Bin 1: x=0..4)
    "b": ("blue", 1),       # dark blue lid outline / overhang
    "u": ("blue", 2),       # blue lid push-flap groove
    "B": ("blue", 4),       # mid-lit blue lid & badge
    "H": ("blue", 5),       # bright blue lid top highlight
    # Green lid & sticker (Bin 2: x=5..9)
    "e": ("green", 1),      # dark green lid outline / overhang
    "n": ("green", 2),      # green lid push-flap groove
    "G": ("green", 4),      # mid-lit green lid & badge
    "E": ("green", 5),      # bright green lid top highlight
    # Yellow lid & sticker (Bin 3: x=10..14)
    "o": ("yellow", 1),     # dark yellow lid outline / overhang
    "y": ("yellow", 2),     # yellow lid push-flap groove
    "Y": ("yellow", 4),     # mid-lit yellow lid & badge
    "F": ("yellow", 5),     # bright yellow lid top highlight
}

JP_TRASH_BINS_ROWS: list[str] = [
    "................",  # 0
    ".bbb..eee..ooo..",  # 1  3 distinct notched bin lid back edges!
    "bHHHBeeEEGoFFFY.",  # 2  Row 1 of 4px 3/4 lid tops (Blue, Green, Yellow)
    "bBuuBeGnnGoYyyY.",  # 3  Row 2 of 4px lid tops: flip-flap slots
    "bBBBBeGGGGoYYYY.",  # 4  Row 3 of 4px lid tops
    "bHHHBeeEEGoFFFY.",  # 5  Row 4 of 4px lid tops: bright front lid lips
    "bbbbbKeeeeKooooS",  # 6  overhanging lid collar shadows
    "KWWgsKWWgsKWWgsS",  # 7  off-white plastic bin bodies below lids
    "KWWgsKWWgsKWWgsS",  # 8  clean vertical walls + 3-bin crevice seams
    "KWBBsKWGGsKWYYsS",  # 9  matching blue/green/yellow recycling stickers!
    "KWbusKWensKWyosS",  # 10 lower half of recycling category badges
    "KWWgsKWWgsKWWgsS",  # 11 lower bin bodies
    "KWWgsKWWgsKWWgsS",  # 12
    "KWgssKWgssKWgssS",  # 13 tapered bottom plastic shading
    ".KKK..KKK..KKK.S",  # 14 3 separate bin base feet!
    "..SSSSSSSSSSSSS.",  # 15 grounded cast shadow
]


SPRITES: dict[str, tuple[tuple[int, int], dict[str, tuple[str, int]], list[str]]] = {
    "jp-in-sx-extinguisher": ((16, 32), SX_EXTINGUISHER_LEGEND, SX_EXTINGUISHER_ROWS),
    "jp-in-sx-mop-bucket": ((16, 32), SX_MOP_BUCKET_LEGEND, SX_MOP_BUCKET_ROWS),
    "jp-in-sx-art-display": ((32, 32), SX_ART_DISPLAY_LEGEND, SX_ART_DISPLAY_ROWS),
    "jp-in-sx-drum-kit": ((32, 32), SX_DRUM_KIT_LEGEND, SX_DRUM_KIT_ROWS),
    "jp-in-sx-hall-bench": ((32, 32), SX_HALL_BENCH_LEGEND, SX_HALL_BENCH_ROWS),
    "jp-in-sx-roof-bench": ((32, 32), SX_ROOF_BENCH_LEGEND, SX_ROOF_BENCH_ROWS),
    "jp-in-sx-umbrella-rack": ((32, 32), SX_UMBRELLA_RACK_LEGEND, SX_UMBRELLA_RACK_ROWS),
    "jp-in-sx-trophy-case": ((32, 48), SX_TROPHY_CASE_LEGEND, SX_TROPHY_CASE_ROWS),
    "jp-in-tokonoma": ((32, 48), JP_TOKONOMA_LEGEND, JP_TOKONOMA_ROWS),
    "jp-in-trash-bins": ((16, 16), JP_TRASH_BINS_LEGEND, JP_TRASH_BINS_ROWS),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = {it["id"]: it for it in spec["items"]}
    assert set(spec_items.keys()) == set(SPRITES.keys()), (
        f"Spec mismatch: {set(spec_items.keys()) ^ set(SPRITES.keys())}"
    )

    for item in spec["items"]:
        sid = item["id"]
        expected_px = (item["w"] * 16, item["h"] * 16)
        size, legend, rows = SPRITES[sid]
        assert size == expected_px, f"{sid}: size {size} != spec {expected_px}"
        img = render_grid(rows, legend, ramps, expected_px, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected_px[0]}x{expected_px[1]})")


if __name__ == "__main__":
    main()
