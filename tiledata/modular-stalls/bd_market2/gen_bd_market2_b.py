#!/usr/bin/env python3
"""Generate 5 modular parts for bd-market2 (4 upper vendor overlays + 1 courtyard barrel-table snap).

Strictly writes only inside the scratch wave2b_draw/bd_market2 folder and verifies every PNG
against farm-valley.json via building_gen.palette.verify_part_image (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping

import numpy as np
from PIL import Image

REPO_HARNESS = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/harness/building-gen"
)
if str(REPO_HARNESS) not in sys.path:
    sys.path.insert(0, str(REPO_HARNESS))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image

PALETTE_PATH = REPO_HARNESS / "palettes" / "farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent
PARTS_DIR = OUT_DIR / "parts"


def build_color_tokens(pal: LoadedPalette) -> dict[str, tuple[int, int, int, int]]:
    """Map single ASCII characters to exact RGBA colors from farm-valley.json."""
    r = pal.ramps

    def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
        rgb = r[ramp][idx]
        return (rgb[0], rgb[1], rgb[2], 255)

    return {
        ".": (0, 0, 0, 0),
        # Shadows & dark outlines (no #000000, non-dark0 to keep interior_dark0_ratio ~ 0)
        "s": c("pavement", 0),   # #232b36 deep cool ground shadow umbra
        "z": c("pavement", 1),   # #383f4a soft outer ground shadow penumbra
        "k": c("floorwood", 0),  # #35222a warm oak contact shadow / deep wood crease
        "d": c("wood", 1),       # #30222b dark wood outline
        "w": c("wood", 2),       # #443135 shaded wood
        "W": c("wood", 3),       # #594242 mid-dark wood
        # Oak / Cedar / Floorwood
        "o": c("floorwood", 1),  # #4f3637 dark oak
        "O": c("floorwood", 2),  # #6e5048 mid oak
        "p": c("floorwood", 3),  # #8f6e62 warm lit oak
        "P": c("floorwood", 4),  # #ae9181 bright oak
        "Q": c("floorwood", 5),  # #c8b4a3 oak specular rim
        "e": c("cedar", 4),      # #a79286 cedar mid-light
        "E": c("cedar", 5),      # #c1afa2 cedar highlight
        # Cha (golden crust, amber honey, brass frame, rich stave)
        "c": c("cha", 2),        # #5a2e33 deep crust / dark amber
        "C": c("cha", 3),        # #77423a toasted crust / amber shade
        "a": c("cha", 4),        # #95593f rich golden-brown
        "A": c("cha", 5),        # #b47a4c warm brass / baked crust
        "g": c("cha", 6),        # #d0a068 bright golden crust / honey
        "G": c("cha", 7),        # #e8c890 pale golden highlight
        # Aka / Orange (terracotta, carrots, sourdough blush)
        "t": c("aka", 2),        # #6e2a36 deep terracotta shadow
        "T": c("aka", 3),        # #8e3c38 terracotta dark
        "n": c("aka", 4),        # #ac5640 terracotta mid / carrot shade
        "N": c("aka", 5),        # #c87850 terracotta lit / bright carrot
        "u": c("aka", 6),        # #e0a070 terracotta rim / carrot highlight
        "U": c("orange", 4),     # #d9a980 warm lantern glow / apricot
        # Yellow (cheese wheel, lantern flame, yellow blossoms, brass highlight)
        "y": c("yellow", 1),     # #6d5844 dark antique brass
        "Y": c("yellow", 2),     # #9a8461 mid brass / aged wax
        "l": c("yellow", 3),     # #c2b080 warm cheese shade
        "L": c("yellow", 4),     # #ddd2a0 golden cheese / blossom
        "F": c("yellow", 5),     # #efecc8 lantern flame core / pale cheese paste
        # Straw / Burlap / Wicker
        "b": c("straw", 1),      # #585347 burlap dark shade
        "B": c("straw", 2),      # #7c7764 burlap mid-dark
        "h": c("straw", 3),      # #a09c84 burlap mid
        "H": c("straw", 4),      # #c0bea4 burlap lit
        "J": c("straw", 5),      # #dcdbc5 burlap bright highlight
        # Steel / Iron (hoops, chains, scale, rivets)
        "i": c("steel", 1),      # #30303f dark wrought iron
        "I": c("steel", 2),      # #484a58 mid-dark iron
        "m": c("steel", 3),      # #646874 mid steel
        "M": c("steel", 4),      # #848a92 lit iron hoop
        "S": c("steel", 5),      # #a8aeb0 steel highlight / rivet
        # Whites / Creams (ale foam, ceramic dish, jar cloth, flour dust)
        "q": c("cream", 2),      # #989ca2 ceramic shade
        "v": c("cream", 4),      # #d3d6da ceramic mid / foam shade
        "V": c("white", 5),      # #eaeff6 bright cloth / foam
        "X": c("white", 6),      # #f7faff pure white specular / ale froth
        # Reds / Pinks (apples, berry pie, red & rose blossoms)
        "r": c("maple", 2),      # #701c2c deep berry / apple shadow
        "R": c("red", 2),        # #8c2847 rich crimson
        "x": c("red", 3),        # #b3445b bright apple / red petal
        "Z": c("red", 4),        # #d16b74 red highlight
        "p_pink": c("pink", 3),  # unused single-char guard
        "K": c("pink", 3),       # #c47088 rose / lavender-pink
        "D": c("pink", 4),       # #e09aa8 soft pink petal
        # Greens / Foliage / Sage Herbs
        "f": c("foliage", 2),    # #014d41 deep leaf shadow
        "1": c("green", 2),      # #247048 dark leaf green
        "2": c("green", 3),      # #3c9858 vibrant leaf green
        "3": c("green", 4),      # #68bc74 bright leaf highlight
        "4": c("green", 5),      # #a0dca0 tender shoot highlight
        "5": c("midori", 3),     # #3d6a5a dried sage herb dark
        "6": c("midori", 4),     # #588868 dried sage herb mid
        "7": c("midori", 5),     # #7ea67e dried sage herb light
        # Blues / Lavender (lavender bundles, blue blossoms)
        "8": c("navy", 3),       # #3a468c deep lavender-indigo
        "9": c("navy", 4),       # #5a68a8 mid lavender
        "0": c("navy", 5),       # #8690c4 bright lavender tip
        "j": c("blue", 3),       # #4470b0 cobalt blue blossom
        "~": c("blue", 4),       # #6c98cc sky blue petal
        "^": c("blue", 5),       # #a0c0e0 pale blue blossom highlight
    }


def render_grid(
    rows: list[str],
    tokens: Mapping[str, tuple[int, int, int, int]],
    expected_w: int,
    expected_h: int,
) -> Image.Image:
    if len(rows) != expected_h:
        raise ValueError(f"Expected {expected_h} rows, got {len(rows)}")
    arr = np.zeros((expected_h, expected_w, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        if len(row) != expected_w:
            raise ValueError(f"Row {y} length {len(row)} != {expected_w}: {row!r}")
        for x, ch in enumerate(row):
            if ch not in tokens:
                raise KeyError(f"Unknown token {ch!r} at ({x}, {y})")
            arr[y, x] = tokens[ch]
    return Image.fromarray(arr, mode="RGBA")


def assert_overlay_zones(name: str, im: Image.Image) -> None:
    """Enforce shared bay-m alignment coordinates on 16x32 transparent upper overlays."""
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    assert arr.shape == (32, 16, 4), f"{name}: bad shape {arr.shape}"
    # Horizontal safe zone x=1..14 (x=0 and x=15 transparent)
    assert alpha[:, 0].sum() == 0, f"{name}: x=0 must be transparent"
    assert alpha[:, 15].sum() == 0, f"{name}: x=15 must be transparent"
    # Leave y=0..1 empty
    assert alpha[0:2, :].sum() == 0, f"{name}: y=0..1 must be empty"
    # Gap at y=9 between hanging prop (y=2..8) and counter goods (y=10..17)
    assert alpha[9, :].sum() == 0, f"{name}: y=9 gap must be empty"
    # Leave y=18 bright front lip (and y=18..22 fascia) empty
    assert alpha[18:23, :].sum() == 0, f"{name}: y=18..22 must be empty so oak lip shows"
    # Bottom margin y=31 empty
    assert alpha[31, :].sum() == 0, f"{name}: y=31 must be empty"


def assert_seat_zones(name: str, im: Image.Image) -> None:
    """Enforce x=3..28, y=5..28 safe zone on 32x32 courtyard barrel seat snap."""
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    assert arr.shape == (32, 32, 4), f"{name}: bad shape {arr.shape}"
    assert alpha[:, 0:3].sum() == 0, f"{name}: x=0..2 must be transparent"
    assert alpha[:, 29:32].sum() == 0, f"{name}: x=29..31 must be transparent"
    assert alpha[0:5, :].sum() == 0, f"{name}: y=0..4 must be transparent"
    assert alpha[29:32, :].sum() == 0, f"{name}: y=29..31 must be transparent"


# ---------------------------------------------------------------------------
# 1. parts/bd-market2-ov-bakery.png (16x32)
#    Hanging warm brass lantern (y=3..7), crusty golden sourdough loaves &
#    lattice fruit pie on wooden board on counter (y=10..17, contact shadow y=17),
#    tied burlap flour sack on ground (y=23..30).
# ---------------------------------------------------------------------------
OV_BAKERY: list[str] = [
    "................",  # y=00 (empty)
    "................",  # y=01 (empty)
    "................",  # y=02
    ".......SM.......",  # y=03 iron hanging ring (readable against dark interior)
    "......LAAL......",  # y=04 warm brass lantern hood
    "......gFFa......",  # y=05 glowing lantern flame glass
    "......AGUC......",  # y=06 warm amber lower glass
    ".......AC.......",  # y=07 brass lantern finial base
    "................",  # y=08
    "................",  # y=09
    "...GFg..........",  # y=10 tall sourdough boule crown + flour score
    "..GggaC...LGL...",  # y=11 boule upper + golden pie back crust
    "..gaFugC.gRxZLg.",  # y=12 front scored loaf + ruby berry lattice pie
    ".gCaNGaC.LZRGLx.",  # y=13 crusty golden loaves + crisscrossed pie lattice
    ".PpaACaO.gLxZLg.",  # y=14 loaves on oak board + crimped pie front crust
    ".PQPPPPO..Vvqv..",  # y=15 oak cutting board lit top + ceramic pie dish
    ".ooOOOOd..qvvqd.",  # y=16 oak board front edge + pie dish base
    "..kkkkkk...kkk..",  # y=17 1px contact shadow on counter (y=18 left clear!)
    "................",  # y=18 (bright counter lip clear)
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "....JFh.........",  # y=23 flared burlap sack top ears + white flour peek
    "....uNT.........",  # y=24 tied red twine cord around sack neck
    "...HJJhB........",  # y=25 sack upper shoulder
    "..HJVHhBb.......",  # y=26 plump burlap belly + flour dust patch
    "..HJhHhBb.......",  # y=27 woven burlap texture
    "..HhBhhbd.......",  # y=28 lower sack curve
    "...Bbbbd........",  # y=29 sack base
    "...dkkkd........",  # y=30 warm dark contact shadow at stall foot
    "................",  # y=31
]

# ---------------------------------------------------------------------------
# 2. parts/bd-market2-ov-cheese.png (16x32)
#    Hanging wooden cheese-sign plaque (y=3..6), large golden wax-rind cheese
#    wheel (wedge cut) + amber honey jars on counter (y=10..17), small wooden
#    keg in front (y=23..30).
# ---------------------------------------------------------------------------
OV_CHEESE: list[str] = [
    "................",  # y=00
    "................",  # y=01
    "................",  # y=02
    ".....M....m.....",  # y=03 twin iron sign chains (visible on dark stall bg)
    "....PQPPPPPo....",  # y=04 lit carved oak plaque top frame
    "....pkFLGLko....",  # y=05 bright golden cheese-wedge emblem on dark carved recess
    "....oOOOOOOd....",  # y=06 oak plaque bottom frame
    "................",  # y=07
    "................",  # y=08
    "................",  # y=09
    "...LLLLl..VX....",  # y=10 golden wax cheese wheel top + tall jar cloth lid
    "..LFFFFLl.aa....",  # y=11 creamy lit wax top + twine neck
    "..LLLLkFC.XGgVX.",  # y=12 wedge cutout shadow + honey jar 1 & jar 2 cloth lid
    "..gAAkFLC.gGacc.",  # y=13 golden rind + inner cut cheese paste + honey jars
    "..gAAAFlFLgaGug.",  # y=14 thick wax wheel + cut wedge + glowing amber honey
    ".PpCCCgLFCAcNac.",  # y=15 oak cheese board + cut wedge + deep amber jar bases
    ".ooOOOOCCd.cccd.",  # y=16 board front edge + jar bases
    "..kkkkkkkk.kkkk.",  # y=17 1px contact shadow on oak counter
    "................",  # y=18
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    ".........PQPo...",  # y=23 small oak keg 3/4 oval top rim
    "........PpkPOo..",  # y=24 keg lid + dark bung plug
    "........SMMMIi..",  # y=25 upper iron barrel hoop
    "........PpAOOw..",  # y=26 curved wooden staves
    "........PpFLOw..",  # y=27 bright brass spigot tap on front stave
    "........MMmMIi..",  # y=28 lower iron barrel hoop
    ".........pOOwd..",  # y=29 tapered keg chime base
    ".........dkkkd..",  # y=30 warm dark contact shadow at stall foot
    "................",  # y=31
]

# ---------------------------------------------------------------------------
# 3. parts/bd-market2-ov-flowers.png (16x32)
#    Hanging tied lavender/green dried herb bundles (y=2..8), terracotta flower
#    pots with vibrant red/yellow/blue blossoms on counter (y=10..17), rustic
#    wooden flower bucket on ground (y=23..30).
# ---------------------------------------------------------------------------
OV_FLOWERS: list[str] = [
    "................",  # y=00
    "................",  # y=01
    "....g.....g.....",  # y=02 twine hanging knots under canopy
    "....J.....J.....",  # y=03 raffia bundle ties
    "...765...765....",  # y=04 dried sage & herb stems fanning out
    "...695...635....",  # y=05 herb foliage + upper spikes
    "..0989..73F25...",  # y=06 fragrant lavender spikes & chamomile buds
    "..09K8...FL3....",  # y=07 purple-pink lavender & yellow dried blooms
    "...08...........",  # y=08 trailing lavender tip
    "................",  # y=09
    "......FLF.......",  # y=10 tall sunny yellow marigold crown (center pot)
    "..Zx.LFFUL..^~..",  # y=11 red geraniums | golden marigolds | sky-blue hydrangea
    ".ZxRx.3L31.^~^j.",  # y=12 rounded blossom clusters & cobalt bluebells
    ".321f.232f.321f.",  # y=13 lush green leaf collars above pots
    ".uNnt.uuNt.uNnt.",  # y=14 flared terracotta clay pot rims
    "..Nnt..NNt..Nnt.",  # y=15 tapered terracotta pot bodies
    "..ntd..nTd..ntd.",  # y=16 pot bases
    "..kkk..kkk..kkk.",  # y=17 1px contact shadow under each pot
    "................",  # y=18
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    "....DZ.LF.......",  # y=23 fresh cut flower bouquet crown
    "...KDx3FL~2.....",  # y=24 pink/red roses, yellow & sky-blue blooms
    "...3213212f.....",  # y=25 overflowing green stems & leaves
    "....PQPPPOd.....",  # y=26 rustic cedar stave bucket rim
    "....SMMMMIi.....",  # y=27 wrought-iron bucket hoop
    "....PpPOOOw.....",  # y=28 tapered wooden staves
    ".....pOOwd......",  # y=29 bucket bottom
    ".....dkkkd......",  # y=30 warm dark contact shadow at stall foot
    "................",  # y=31
]

# ---------------------------------------------------------------------------
# 4. parts/bd-market2-ov-produce.png (16x32)
#    Hanging iron scale (y=3..7), woven wicker baskets brimming with shiny red
#    apples, orange carrots & leafy greens on counter (y=10..17), wooden produce
#    crate on ground (y=23..30).
# ---------------------------------------------------------------------------
OV_PRODUCE: list[str] = [
    "................",  # y=00
    "................",  # y=01
    "................",  # y=02
    ".......SM.......",  # y=03 central iron scale swivel hook
    ".....SMMMMi.....",  # y=04 wrought-iron balance beam
    ".....m....m.....",  # y=05 scale chains upper (visible against dark bg)
    "....m.I..m.I....",  # y=06 dual suspension chains
    "....LAC..LAC....",  # y=07 twin gleaming brass weighing pans
    "................",  # y=08
    "................",  # y=09
    "...Zx3.....43...",  # y=10 shiny red apple top + leaf | crisp lettuce crown
    "..XZrZx..uN432..",  # y=11 specular apples | orange carrot tip + cabbage
    ".ZxRZXx.uNN3421.",  # y=12 brimming red apples | tapered carrots & greens
    ".xRrZxR.NnT231f.",  # y=13 deep apple mound | carrot bundle & dark foliage
    ".HgHhHB.HgHhHBd.",  # y=14 woven wicker basket rims
    ".gAhCaB.gAhCaBd.",  # y=15 checkerboard wicker weave body
    "..aCCbd..aCCbd..",  # y=16 tapered wicker basket bases
    "..kkkkk..kkkkk..",  # y=17 1px contact shadow on counter
    "................",  # y=18
    "................",  # y=19
    "................",  # y=20
    "................",  # y=21
    "................",  # y=22
    ".......43.Zx....",  # y=23 leafy greens & apples heaped in ground crate
    "......342xZRuN..",  # y=24 cabbage, shiny red apple & orange carrots
    "......PEEEEEPod.",  # y=25 sturdy slatted wooden crate top rail
    "......PpPPPPOow.",  # y=26 upper wooden crate slat + shaded right side
    "......PkkkkkOow.",  # y=27 dark shadow gap between horizontal crate slats
    "......PpPPPPOow.",  # y=28 lower wooden crate slat
    "......oOOOOOowd.",  # y=29 crate bottom rail
    ".......dkkkkkkd.",  # y=30 warm dark contact shadow at stall foot
    "................",  # y=31
]

# ---------------------------------------------------------------------------
# 5. parts/bd-market2-seat-barrel.png (32x32, lower courtyard snap)
#    3/4 orthographic fantasy market outdoor standing/seating barrel table
#    (sturdy hooped oak barrel center with 2 foamy wooden ale mugs & bread plate
#    on top) flanked by 2 rustic wooden three-legged stools (x=3..28, y=5..28),
#    with soft dark ground shadow (NO #000000).
# ---------------------------------------------------------------------------
SEAT_BARREL: list[str] = [
    "................................",  # y=00
    "................................",  # y=01
    "................................",  # y=02
    "................................",  # y=03
    "................................",  # y=04
    "............XX..................",  # y=05 Mug 1 frothy white ale head
    "...........XVVkQQPPP............",  # y=06 Mug 1 foam + barrel top oak chime
    "..........mGAgkppOpPPVX.........",  # y=07 Mug 1 handle & body + tabletop + Mug 2 froth
    "..........mGACpppOppXVVk........",  # y=08 Mug 1 tankard + planked top + Mug 2 foam
    "...........kkkeFGppOGAgm........",  # y=09 Mug 1 contact + golden bread + Mug 2 handle
    "...........PppVgaVpOACwm........",  # y=10 ceramic plate & crusty roll + Mug 2 tankard
    "...........Pppvqvvppkkd.........",  # y=11 plate front rim + Mug 2 contact shadow
    "...........oPPppppPPPOd.........",  # y=12 barrel top front oak chime lip
    "............dooOOOOood.EQQPP....",  # y=13 under-chime shadow | Right stool oval top
    "...........PppApOOOwWdPEeeePO...",  # y=14 barrel upper staves | Right stool wooden seat
    "....EQQPP.SMMSSMMMmMIiPPpppOO...",  # y=15 Left stool oval top | upper iron hoop | R seat
    "...PEeeePO.MSSMMMmMIii.oOOOOd...",  # y=16 Left stool seat | curved iron hoop + rivets | R rim
    "...PPpppOOdPpgApOwOWwd.po.k.o...",  # y=17 Left stool seat | lit oak staves | R 3 legs top
    "....oOOOOddPpgApOwOWwd.pO.w.w...",  # y=18 Left stool thick rim | barrel belly | R 3 legs
    "....po.k.o.PpgApOwOWwd.pO.w.w...",  # y=19 L stool 3 legs | vertical stave seams | R 3 legs
    "...pO..w.OwPpgApOwOWwd.po.d.d...",  # y=20 L 3 splayed legs | oak barrel belly | R leg tips
    "...pO..w.OwSMMSSMMMmMIizssssz...",  # y=21 L 3 splayed legs | lower iron hoop | R shadow
    "...po..d.od.MSSMMMmMIii.zzzzz...",  # y=22 L leg tips | curved lower hoop | R penumbra
    "...zssssssz.pgApOwOWwd..........",  # y=23 L stool shadow | lower tapered staves
    "....zzzzzzz.ppApOOOwWd..........",  # y=24 L penumbra | barrel base staves
    "............doOOOOOwdz..........",  # y=25 barrel bottom chime
    "............zsssssssszz.........",  # y=26 barrel deep ground shadow umbra (NO #000000)
    ".............zzzzzzzzzz.........",  # y=27 soft outer ground shadow penumbra
    "..............zzzzzzzz..........",  # y=28 tapered shadow tail (within y=5..28)
    "................................",  # y=29
    "................................",  # y=30
    "................................",  # y=31
]


def make_mock_counter_bay(pal: LoadedPalette) -> Image.Image:
    """Create a 16x32 mock bay-m oak counter backdrop matching bd-market2-bay-m coordinates."""
    real_bay = PARTS_DIR / "bd-market2-bay-m.png"
    if real_bay.exists():
        return Image.open(real_bay).convert("RGBA")

    r = pal.ramps
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    def fill_rows(y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        arr[y0:y1, :, :3] = rgb
        arr[y0:y1, :, 3] = 255

    fill_rows(0, 2, r["darkwood"][1])
    fill_rows(2, 14, r["darkwood"][2])
    fill_rows(14, 15, r["cha"][4])
    fill_rows(15, 16, r["cha"][6])
    fill_rows(16, 17, r["cha"][5])
    fill_rows(17, 18, r["orange"][4])
    # Bright front lip at y=18
    fill_rows(18, 19, r["cha"][7])
    # Oak counter front panelled fascia y=19..31
    fill_rows(19, 31, r["cha"][4])
    arr[19, :, :3] = r["cha"][2]
    arr[23, :, :3] = r["cha"][5]
    arr[24:26, :, :3] = r["cha"][3]
    arr[30, :, :3] = r["cha"][2]
    arr[31, :, :3] = r["darkwood"][1]
    return Image.fromarray(arr, mode="RGBA")


def make_courtyard_tile(pal: LoadedPalette, w: int, h: int) -> Image.Image:
    r = pal.ramps
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, :3] = r["stone"][3]
    arr[:, :, 3] = 255
    for y in range(h):
        for x in range(w):
            if (x + y) % 8 == 0:
                arr[y, x, :3] = r["stone"][2]
            elif (x * 3 + y * 5) % 11 == 0:
                arr[y, x, :3] = r["stone"][4]
    return Image.fromarray(arr, mode="RGBA")


def make_checker(w: int, h: int) -> Image.Image:
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    c1 = (46, 52, 64, 255)
    c2 = (60, 68, 82, 255)
    for y in range(h):
        for x in range(w):
            arr[y, x] = c1 if ((x // 4) + (y // 4)) % 2 == 0 else c2
    return Image.fromarray(arr, mode="RGBA")


def build_preview_4x(
    pal: LoadedPalette,
    overlays: list[tuple[str, Image.Image]],
    seat_im: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite preview showing mock counter + raw checker + barrel seat."""
    # Canvas at 1x: width = 128, height = 76
    cw, ch = 132, 76
    canvas = Image.new("RGBA", (cw, ch), (28, 32, 40, 255))
    bay_bg = make_mock_counter_bay(pal)

    # Left-top: 4 continuous mock counter bays (x=4..68, y=4..36) + spaced bays
    for idx, (_, ov_im) in enumerate(overlays):
        bx = 4 + idx * 18
        by = 4
        comp = bay_bg.copy()
        comp.alpha_composite(ov_im)
        canvas.paste(comp, (bx, by))

        # Left-bottom: raw overlay on 4px checkerboard (y=40..72)
        chk = make_checker(16, 32)
        chk.alpha_composite(ov_im)
        canvas.paste(chk, (bx, 40))

    # Right-top: bd-market2-seat-barrel on courtyard stone backdrop (x=84..116, y=4..36)
    court_bg = make_courtyard_tile(pal, 40, 34)
    court_bg.alpha_composite(seat_im, (4, 1))
    canvas.paste(court_bg, (84, 4))

    # Right-bottom: bd-market2-seat-barrel on checkerboard (x=84..124, y=40..74)
    chk_seat = make_checker(40, 34)
    chk_seat.alpha_composite(seat_im, (4, 1))
    canvas.paste(chk_seat, (84, 40))

    preview_4x = canvas.resize((cw * 4, ch * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    tokens = build_color_tokens(pal)

    overlay_specs = [
        ("bd-market2-ov-bakery.png", OV_BAKERY),
        ("bd-market2-ov-cheese.png", OV_CHEESE),
        ("bd-market2-ov-flowers.png", OV_FLOWERS),
        ("bd-market2-ov-produce.png", OV_PRODUCE),
    ]

    rendered_overlays: list[tuple[str, Image.Image]] = []
    all_paths: list[Path] = []

    for fname, grid in overlay_specs:
        im = render_grid(grid, tokens, 16, 32)
        assert_overlay_zones(fname, im)
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rendered_overlays.append((fname, im))
        all_paths.append(out_p)

    seat_im = render_grid(SEAT_BARREL, tokens, 32, 32)
    assert_seat_zones("bd-market2-seat-barrel.png", seat_im)
    seat_path = PARTS_DIR / "bd-market2-seat-barrel.png"
    seat_im.save(seat_path)
    all_paths.append(seat_path)

    print(f"Loaded palette '{pal.name}' ({len(pal.allowed_rgb)} allowed colors)")
    all_ok = True
    for p in all_paths:
        rep = verify_part_image(p, pal)
        sha = pixel_sha256(Image.open(p))[:16]
        print(
            f"VERIFY {p.name:28s} | ok={rep.ok} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:3d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | "
            f"sha256={sha} | errors={list(rep.errors)}"
        )
        if not rep.ok:
            all_ok = False

    preview_path = OUT_DIR / "preview_b_4x.png"
    build_preview_4x(pal, rendered_overlays, seat_im, preview_path)
    print(f"PREVIEW {preview_path} ({preview_path.stat().st_size} bytes)")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
