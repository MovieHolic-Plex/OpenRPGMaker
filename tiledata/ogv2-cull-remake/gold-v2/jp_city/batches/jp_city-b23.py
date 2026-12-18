#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b23 (10 items)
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
SPEC_PATH = HERE / "jp_city-b23.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b23_out"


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
# 1. jp-in-wh-rolling-door (48x32, w=3, h=2)
# Closed 3-tile industrial steel warehouse rolling shutter:
# - 6px deep 3/4 top housing roof (y=1..5 flat steel hood + y=6 specular front lip)
# - Bolted 3-bay hood front face (y=7..9) + deep under-hood cast shadow (y=10)
# - Heavy vertical steel guide tracks (x=1..4, x=42..45) anchored in concrete bollards
# - 5 rhythmic 3px corrugated horizontal steel slats (y=11..24) with weather streaks
#   and dual slide-latch handles on slat 4
# - Protruding bottom bumper rail (y=25) + diagonal yellow-and-dark hazard band (y=26..28),
#   heavy rubber weather-seal (y=29) & concrete loading-dock threshold sill (y=30)
# =============================================================================
WH_ROLLING_DOOR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & hazard dark stripe
    "A": ("asphalt", 0),    # #1c1a2c cast shadow & rubber astragal seal
    "O": ("steel", 0),      # #1c1c2c top-left steel outline
    "D": ("steel", 1),      # #30303f deep under-hood & slat crease shadow
    "d": ("steel", 2),      # #484a58 shaded steel track & groove
    "m": ("steel", 3),      # #646874 mid-dark steel body
    "s": ("steel", 4),      # #848a92 mid steel plane
    "S": ("steel", 5),      # #a8aeb0 lit steel top & slat ridge
    "H": ("steel", 6),      # #cdd2d0 bright steel specular lip & bolts
    "W": ("coolwhite", 5),  # #eef2f2 pinpoint specular glint
    "r": ("cedar", 2),      # #7a543e subtle industrial rust/weathering fleck
    "w": ("stone", 3),      # #928484 weathered dust streak on steel
    "R": ("red", 3),        # #b84434 small warning placard accent (no text)
    "E": ("white", 5),      # #f2eeea warning placard border dot
    "Y": ("yellow", 5),     # #f8eca0 bright hazard yellow highlight
    "y": ("yellow", 4),     # #ecd060 hazard yellow stripe
    "z": ("yellow", 3),     # #d4ac38 shaded hazard yellow right side
    "u": ("yellow", 2),     # #aa8024 deep hazard yellow edge
    "C": ("concrete", 5),   # #cdc8ba lit concrete bollard cap & sill highlight
    "c": ("concrete", 3),   # #908a94 mid concrete dock threshold
    "p": ("concrete", 1),   # #544c68 shaded concrete threshold base
}

WH_ROLLING_DOOR_ROWS = [
    ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOK.",  # 00 chamfered hood top outline
    "OHHHHHHHHHHHHHHHdHHHHHHHHHHHHHHdHHHHHHHHHHHHssKA",  # 01 3/4 hood roof back highlight + 2 bay seams
    "OSSSSSSSSSSSSSSSdSSSSSSSSSSSSSSdSSSSSSSSSSSSssKA",  # 02 3/4 hood roof lit steel plane
    "OSsSSSSSSSSSwSSSdSSSSSSSSSSwSSSdSSSSSSSSSSSSsmKA",  # 03 3/4 hood roof subtle weather grain
    "OSSSSSSSSSSSSSSSdSSSSSSSSSSSSSSdSSSSSSSSSSsssmKA",  # 04 3/4 hood roof
    "OHSSSHSSSSSSSSSHdSSSSSHSSSSSSSHdSSSSSHSSSSSSsSKA",  # 05 3/4 hood roof front rivets
    "OWWWWWWWWWWWWWWWHHHHHHHHHHHHHHHHHHHHHHHHHHHHHSKA",  # 06 1px bright specular hood front lip (6px top!)
    "OSssmsEREsmsssssdsssssmssssssmsdsssssmssssmdmdKA",  # 07 hood front face + small safety placard
    "OHssmsRRRsmssssHdHssssmssssssmsdHssssmssssmdmdKA",  # 08 hood front face + corner bolts
    "OdmmmmmmmmmmmmmmdmmmmmmmmmmmmmmdmmmmmmmmmmmmddKA",  # 09 hood bottom rim
    "ODDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDKA",  # 10 deep overhang shadow cast by hood box
    "OSsdDHHHHHHHHHHHHHHHSSSSSSSSSSSSSwSSSSSSSSdmsdKA",  # 11 Slat 1: bright top ridge + guide tracks
    "OHsdDsssssssswsssssssssssssmsssssssssmssssdmsdKA",  # 12 Slat 1: mid corrugated belly + track bolt
    "OSsdDdddddddddddddddddddddddddddddddddddddDmsdKA",  # 13 Slat 1: dark recessed groove
    "OSsdDHHHHHHHHHHHHSSSSSSSSSSSSwSSSSSSSSSSSSdmsdKA",  # 14 Slat 2: bright top ridge
    "OSsdDssssssssssssssswssssssssssssmssssssmsdmsdKA",  # 15 Slat 2: mid belly
    "OHsdDdddddddddddddrdddddddddddddddddddddddDmsdKA",  # 16 Slat 2: groove with tiny rust speck
    "OSsdDHHHHHHHHHHSSSSSSSSSSSSSSSSSSSSSSSSSSSdmsdKA",  # 17 Slat 3: bright top ridge
    "OSsdDssssswsssssssssssssmssssssssssswsssssdmsdKA",  # 18 Slat 3: mid belly
    "OSsdDddddddddddddddddddddddddddrddddddddddDmsdKA",  # 19 Slat 3: recessed groove
    "OHsdDHHHHHHHHSSSSSSSSSSSHHHSSSSSSSHHHSSSSSdmsdKA",  # 20 Slat 4: ridge + dual latch plates
    "OSsdDssssssssssOWHHKsssssOWHHKsssssmssssssdmsdKA",  # 21 Slat 4: dual slide-latch handles!
    "OSsdDddddddddddODDDKdddddODDDKddddddddddddDmsdKA",  # 22 Slat 4: latch shadow & groove
    "OSsdDHHHHHHHHSSSSSSSSSSSSSSSSwSSSSSSSSSSSSdmsdKA",  # 23 Slat 5: lower slat ridge
    "OHsdDssssssssssswsssssssssmsssssssssssmsssdmsdKA",  # 24 Slat 5: lower slat mid belly
    "OSsdDHHHHHHHHHHHHHHHHHHHHHSSSSSSSSSSSSSSSSdmsdKA",  # 25 Steel bumper channel top bevel above hazard!
    "OSsdDYyyKKKYyyKKKYyyKKKYyyKKKyyyKKKzzzKKKzdmsdKA",  # 26 Hazard bar row 1: crisp 3+3 diagonal
    "OSsdDKYyyKKKYyyKKKYyyKKKYyyKKKyyyKKKzzzKKKdmsdKA",  # 27 Hazard bar row 2: shifted +1px right
    "OCCcDKKYyyKKKYyyKKKYyyKKKYyyKKKzzzKKKuuuKKDCccKA",  # 28 Hazard bar row 3 + 3/4 concrete jamb caps
    "OCccKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAKccpKA",  # 29 Heavy rubber weather-seal + jamb bollards
    "OcpppCCCCCCCCCCCCcccccccccccccccccccppppppppppKA",  # 30 Concrete loading-dock threshold sill
    ".KAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAK.",  # 31 Grounded contact shadow
]


# =============================================================================
# 2, 3, 4. Legless Japanese floor chairs (座椅子: zaisu-e, zaisu-n, zaisu-w, 16x16)
# True 3/4 orthographic depth (zero side-elevation flatness!):
# - Matching warm lacquered floorwood/cedar bentwood frame + crimson brocade cushion
# - zaisu-e: backrest spans North-to-South along the West side (4px 3/4 wood/pad top
#   band y=2..5 + angled crimson inner cushion face x=4..6, y=3..10 + foreground South
#   bentwood stile x=2..4, y=6..13) meeting a 6px-deep 3/4 East seat cushion (y=6..11)
# - zaisu-n: full-width 3/4 North seat cushion + side rails (x=2..13, y=2..6) seamlessly
#   tucked behind the foreground arched wood backrest (3px 3/4 wood top y=6..8 + carved
#   slatted back panel y=9..13)
# - zaisu-w: 6px-deep 3/4 West seat cushion (y=6..11) meeting the North-to-South East
#   backrest (top-left light hitting its West-facing inner crimson pad x=9..11!)
# =============================================================================
ZAISU_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark wood outline
    "D": ("darkwood", 1),   # #22141c deep wood shadow
    "S": ("pavement", 0),   # #2a2640 grounded floor contact shadow
    "O": ("wood", 1),       # #33202a top-left wood outline
    "W": ("cedar", 6),      # #e6c898 bright bentwood top lip highlight
    "L": ("floorwood", 5),  # #dcb070 lit lacquered wood top/rail
    "l": ("floorwood", 4),  # #c48a48 mid-lit lacquered wood
    "f": ("floorwood", 3),  # #a4662c warm mid floorwood
    "w": ("floorwood", 2),  # #804818 shaded wood grain
    "n": ("floorwood", 1),  # #5c3020 deep wood base rail
    "H": ("aka", 6),        # #e0a070 bright coral-crimson cushion highlight
    "R": ("red", 4),        # #d86a44 lit crimson zabuton fabric
    "r": ("red", 3),        # #b84434 mid crimson zabuton fabric
    "a": ("aka", 3),        # #8e3c38 shaded crimson cushion crease
    "m": ("aka", 2),        # #6e2a36 deep cushion side/underside
    "E": ("cream", 5),      # #f2e8c4 warm cream center tuft stitch
    "e": ("cream", 3),      # #cdbd92 shaded tuft stitch
}

ZAISU_E_ROWS = [
    "................",  # 00
    "..OOOOO.........",  # 01 North-West backrest top outline
    ".OWLLHHK........",  # 02 3/4 backrest wood + pad top plane (North end)
    ".OWllHRRK.......",  # 03 3/4 backrest top plane continuing South
    ".OWllHRrK.......",  # 04 3/4 backrest top plane + East-facing inner pad
    ".OWWLrRrOOOOO...",  # 05 Backrest South top lip + seat back outline!
    ".OLfmrRaHHHHRO..",  # 06 Seat 3/4 top row 1 + inner backrest crease
    "..OfmrRaHRRRRrK.",  # 07 Seat 3/4 top row 2
    "..OfwrRmRRRRrrK.",  # 08 Seat 3/4 top row 3
    "..OfwmamRRERrrK.",  # 09 Seat 3/4 top row 4 (cream center tuft!)
    "...OwfmmrrerrrK.",  # 10 Seat 3/4 top row 5
    "...OwfHHRRRRraK.",  # 11 Seat 1px front cushion lip (6px deep seat top!)
    "...OLllllllllfKS",  # 12 Continuous curved lacquered bentwood sled rail
    "...KnnnnnnnnnnKS",  # 13 Shaded bottom wood runner + cast shadow
    "....SSSSSSSSSSS.",  # 14 Grounded floor contact shadow
    "................",  # 15
]

ZAISU_N_ROWS = [
    "................",  # 00
    "..OOOOOOOOOOOO..",  # 01 Full-width North seat outline
    ".OLHHHHHHRRRRlK.",  # 02 Seat 3/4 top row 1 + bentwood side rails
    ".OlHRRRRRRRRrfK.",  # 03 Seat 3/4 top row 2
    ".OlRRRRERRrrrfK.",  # 04 Seat 3/4 top row 3 (cream tuft visible!)
    ".OfrrrrerrrrrfK.",  # 05 Seat 3/4 top row 4 tucked against backrest
    ".OWLLLLLLLLLLlK.",  # 06 Arched backrest 3/4 flat wood top plane
    ".OWWWWWWWWWWWLK.",  # 07 Backrest 1px bright specular front lip!
    ".OLfnnnnnnnnfwK.",  # 08 Backrest upper cross-rail shadow
    ".OLnllwLLwllnwK.",  # 09 Backrest recessed frame + carved center splat
    ".OlnlwfllfwlnwK.",  # 10 Backrest central wood grain
    ".OlnlwwffwwlnnKS",  # 11 Backrest lower recessed panel
    ".OfnnnnnnnnnnwKS",  # 12 Backrest lower cross-rail
    ".KLllffffffnnwKS",  # 13 Curved bottom wood base sled
    "..KSSSSSSSSSSSS.",  # 14 Grounded floor contact shadow
    "................",  # 15
]

ZAISU_W_ROWS = [
    "................",  # 00
    ".........OOOOO..",  # 01 North-East backrest top outline
    "........OHHLLWK.",  # 02 3/4 backrest pad + wood top plane (North end)
    ".......ORRHllfK.",  # 03 3/4 backrest top plane + lit West-facing pad!
    ".......ORrRllwK.",  # 04 3/4 backrest top plane + inner crimson cushion
    "...OOOOOHRrLWWK.",  # 05 Seat back outline + backrest South top lip!
    "..OHHHHHHRrfLwK.",  # 06 Seat 3/4 top row 1 (bright top-left!)
    ".OHRRRRRRrafwnK.",  # 07 Seat 3/4 top row 2
    ".OHRRRRRRrmfwnK.",  # 08 Seat 3/4 top row 3
    ".OHRRERRRrmfwnK.",  # 09 Seat 3/4 top row 4 (cream center tuft!)
    ".ORrrerrrmmfnnKS",  # 10 Seat 3/4 top row 5
    ".OHRRRRRramfwnKS",  # 11 Seat 1px front cushion lip (6px deep seat top!)
    ".OLllllllffnwwKS",  # 12 Continuous curved lacquered bentwood sled rail
    ".KnnnnnnnnnnnKSS",  # 13 Shaded bottom wood runner + cast shadow
    "..SSSSSSSSSSSSS.",  # 14 Grounded floor contact shadow
    "................",  # 15
]


# =============================================================================
# 5. jp-inaka-bicycle-parked (32x32, w=2, h=2)
# Parked Japanese mamachari (ママチャリ) utility bicycle facing East in 3/4 view:
# - Both round spoked wheels rest cleanly on one ground line (y=28) with rear
#   double-leg steel kickstand locked behind the rear wheel
# - Continuous chrome seatpost connecting the 3/4 brown leather saddle (y=11..14)
#   to the sky-to-cobalt blue curved step-through frame & enclosed chain case
# - 3px 3/4 horizontal rear luggage carrier top grid (x=2..10, y=14..16)
# - Swept-back chrome handlebars with 3/4 depth-offset grips & brass bell (y=5..10)
# - 4px 3/4 open wire-mesh front basket mouth (x=22..30, y=8..11) + mesh body (y=12..15)
# =============================================================================
BICYCLE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f dark tire rubber & crisp bottom-right outline
    "T": ("kuro", 1),       # #201e30 upper tire tread & grip rubber
    "t": ("kuro", 2),       # #2f2e42 lit rubber tire top shoulder
    "G": ("pavement", 0),   # #2a2640 grounded road shadow
    "O": ("steel", 1),      # #30303f dark metal outline
    "d": ("steel", 2),      # #484a58 basket hollow & dark kickstand/stay
    "m": ("steel", 3),      # #646874 mid steel mesh, kickstand & hub shadow
    "s": ("steel", 4),      # #848a92 silver spoke & rack bar
    "S": ("steel", 5),      # #a8aeb0 bright chrome fender/stem/seatpost/rim
    "W": ("coolwhite", 5),  # #eef2f2 specular chrome & front basket rim
    "c": ("coolwhite", 3),  # #c4cad6 two-tone chain guard panel
    "B": ("blue", 5),       # #a0c0e0 bright sky-blue frame/fender highlight
    "b": ("blue", 4),       # #6c98cc glossy mamachari blue frame
    "u": ("blue", 3),       # #4470b0 mid cobalt frame tube
    "n": ("blue", 1),       # #1c3068 deep blue frame underside outline
    "L": ("cedar", 5),      # #d2ac78 saddle leather top-left highlight
    "l": ("wood", 5),       # #9b6f44 mid brown leather saddle top
    "w": ("wood", 3),       # #633f2e shaded saddle skirt
    "D": ("darkwood", 1),   # #22141c saddle underside
    "Y": ("yellow", 5),     # #f8eca0 headlamp lens & bell glint
    "y": ("yellow", 3),     # #d4ac38 brass bell & rear reflector
    "R": ("red", 4),        # #d86a44 tiny rear fender tail reflector
}

BICYCLE_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "................................",  # 03
    "................................",  # 04
    ".................TTWW...........",  # 05 far/left handlebar rubber grip & bar
    ".................TTsSW..........",  # 06 swept-back far chrome horn
    "....................SW..........",  # 07 upper handlebar stem neck
    "................TTySW.OWWWWWWWK.",  # 08 near grip + brass bell + basket back rim
    "................TTWW..OWdmdmdWK.",  # 09 near handlebar + 3/4 open basket mouth!
    "..........OOOO......SWOWmdmdmWK.",  # 10 saddle outline + stem + open basket interior
    ".........OLLLLK.....uBOWWWWWWWK.",  # 11 3/4 leather saddle top + bright basket front rim!
    ".........OLlllWK....ubKWsmsmsWK.",  # 12 3/4 saddle top plane + wire-mesh basket row 1
    ".........OwwwwDK....unKOmsmsmsK.",  # 13 saddle skirt + head tube + basket row 2
    "..OOOOOOOOmsSWO.....ubKOsmsmsmK.",  # 14 rear carrier rack back rail + chrome seatpost!
    ".OWsWsWsWssSubO....BubKOdWWWWdK.",  # 15 3/4 rear rack grid top + seat cluster + basket base
    ".OWWWWWWWWSubO....BbunKYYSO.....",  # 16 rear rack 1px front lip + curved tubes + headlamp
    "..OOBBBBBOSubO...BbubnOBBBBBO...",  # 17 rear blue fender 3/4 top + step-through + front fender
    "..RBbuuubBOubO..BbubnOBbuuuubO..",  # 18 rear reflector & fender + curved down-tubes + fender
    "..BKTttttTKBubO.BbubnBKTttttTKB.",  # 19 both round tires start on matching horizontal level
    "..TKsSWWsSKunbOBbubn.TKsSWWsSKu.",  # 20 upper wheel rims & spokes + low step-through curve
    ".TKsSmddmSsKnbububn.TKsSmddmSsK.",  # 21 clean round wheels + frame convergence
    ".TKsmOWSOmsKubbbbn..TKsmOWSOmsK.",  # 22 wheel hubs + two-tone enclosed chain case top
    ".TKsdWSSWdsKBccccbO.TKsdWSSWdsK.",  # 23 Rear axle + chain guard + Front axle/fork tip
    ".TKsmOmKOmsKbuccKTb.TKsmOKKOmsK.",  # 24 kickstand pivot at hub + chain guard + crank
    "..TKsOmdmSsKnnnnKTK..TKsSmddSsK.",  # 25 clean rear wheel + pedal + front spokes
    "..KTsOmWsSK.....TTK..KTsSWWsSK..",  # 26 kickstand angling down + pedal + lower rims
    "...KTOmttTK...........KTttttTK..",  # 27 clean lower tire arcs + kickstand leg
    "...KOmmKKKK............KKKKKK...",  # 28 ONE shared ground contact line for both tires!
    "...GGGGGGGGGG.........GGGGGGGGG.",  # 29 grounded tire & kickstand contact shadows
    "....GGGGGGGG...........GGGGGGG..",  # 30 soft ambient shadow footprint
    "................................",  # 31
]


# =============================================================================
# 6. jp-inaka-hydrangea-hedge (48x32, w=3, h=2)
# 3-tile Japanese ajisai (紫陽花) hydrangea hedge with low fieldstone curb:
# - Organic 3-mound billowing green leaf canopy (y=0..24) with serrated leaf clusters
# - 9 spherical 3D hydrangea flower globes built from clustered 4-sepal florets in
#   sky-cobalt blue, periwinkle-indigo, and rosy-violet
# - Low rustic stone curb border (y=22..29) with 3px 3/4 mossy stone top ledge
#   and 6 chiseled ashlar stone front blocks
# =============================================================================
HYDRANGEA_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("ink", 0),        # #1a1226 crisp bottom-right stone/hedge outline
    "G": ("pavement", 0),   # #2a2640 damp roadside contact shadow
    "F": ("foliage", 0),    # #0e2024 deep leaf hollow & top-left foliage outline
    "D": ("foliage", 1),    # #163428 dark shaded lower canopy foliage
    "d": ("foliage", 2),    # #204c2c deep emerald leaf shadow
    "g": ("foliage", 3),    # #2f6a36 rich mid-dark hydrangea leaf
    "l": ("foliage", 4),    # #4b8c3c mid sunlit leaf
    "L": ("foliage", 5),    # #73b83e bright sunlit leaf cluster
    "A": ("foliage", 6),    # #a4d468 top-left sun-kissed leaf tip
    "e": ("green", 2),      # #247048 cool blue-green leaf accent
    # Sky-blue to cobalt hydrangea florets
    "W": ("coolwhite", 5),  # #eef2f2 crisp pale floret highlight
    "B": ("blue", 5),       # #a0c0e0 bright sky-blue petal cluster
    "b": ("blue", 4),       # #6c98cc mid sky-cerulean floret
    "u": ("blue", 3),       # #4470b0 cobalt shaded floret
    "c": ("blue", 2),       # #2c4c90 deep cobalt underside
    # Periwinkle-indigo & rosy-violet hydrangea florets
    "V": ("navy", 5),       # #8690c4 bright periwinkle-lavender floret
    "v": ("navy", 4),       # #5a68a8 mid indigo-violet floret
    "n": ("navy", 3),       # #3a468c shaded violet floret
    "i": ("navy", 2),       # #262e6c deep indigo floret base
    "P": ("pink", 5),       # #f4c8cc pale lilac-pink top floret
    "p": ("pink", 4),       # #e09aa8 rosy-lavender floret
    "r": ("pink", 3),       # #c47088 mid rose-violet floret
    "a": ("pink", 2),       # #984c6a deep magenta-plum floret shade
    # Low stone curb + moss
    "S": ("stone", 6),      # #dcd4c4 bright 3/4 stone curb top highlight
    "s": ("stone", 5),      # #c4b8ac lit stone curb top ledge
    "t": ("stone", 4),      # #aa9a94 mid dressed stone face
    "q": ("stone", 3),      # #928484 shaded stone face
    "o": ("stone", 1),      # #4a3a52 stone mortar joint & dark bevel
    "f": ("flagstone", 3),  # #7e7c68 warm grey fieldstone variation
    "M": ("moss", 4),       # #98a85e bright damp moss on stone top
    "m": ("moss", 2),       # #566432 shaded moss in stone joints
}

HYDRANGEA_ROWS = [
    "...................FFFFFFFF.....................",  # 00 center bush crown top
    "......FFFFFFF....FFAALLLLlFFF.....FFFFFFFF......",  # 01 3 organic billowing bush crowns
    "....FFAALLLLlFFFFALLLBBBBLLlFFFFFAALLLLLlFFF....",  # 02 sunlit top-left leaf clusters
    "...FALLlLgLLLllFALLLBWBBBbLLlgFFALLLgLPPLllFF...",  # 03 crown hydrangea globes emerging
    "..FALLLBBWBBLLlgllLBbBbbubuLllgALLLgPPpPpVllFF..",  # 04 Globe 1 (blue), Globe 4 (sky), Globe 7 (lilac)
    ".FALLlBWBbBbuLllgglBbububucLgggLLBBWBVpPpvnllF..",  # 05 mosaic of 4-sepal floret clusters!
    ".FALglBbBbbucLlggdglbuccucclgddLBWBbBbpvrnillgF.",  # 06 spherical 3D shading on upper globes
    ".FLgglbuubucclgPPVpglucccclgddgLBbBbbubrrailggF.",  # 07 Globe 3 (lilac) & Globe 6 (blue) start
    "FALgdlgucccclgPPpPVvgllllggddegLbuubuccglllgggDF",  # 08 lush serrated leaves wrapping flowers
    "FLLgddglllllgPpPpvrnggLLlggdeggdgucccclgLLlggdDF",  # 09 mid canopy foliage depth
    "FLlgdVVVllLlgpvrranigALLLlggggddggllllgLVVVlgdDF",  # 10 Globe 2 (indigo) & Globe 9 (violet) start
    "FLgdVVWVvLllgpraniiigLLVVPVlgggdgLLLLlgVWVVvgdDF",  # 11 Globe 5 (periwinkle) starts in center
    "FlgdVvBvvnlgggiaaiiggLVpWPVvlgddLBBWBBgVvBvngdDF",  # 12 Globe 8 (sky-cobalt) starts on right
    "FgddvvnnnilgddggggddgLVvppvnggdLBWBbBbuvvnnigdDF",  # 13 dense layered ajisai blooms
    "FgddgnniiigddgLLLLgddgvvvrnngddLBbBbbubgnniigdDF",  # 14 rich mid-lower flower volume
    "FDdddgiiigdddLAlLLlgddgnnnnigddLbuubuccdgiigddDF",  # 15 sunlit lower leaf clumps between blooms
    "FDddddgggddddLlggglgdddgiiigdddggucccclddggdddDF",  # 16 deep green leaf hollows
    "FDDdddlllgdddggggggddddgggggddddggllllgddllgddDF",  # 17 lower billowing leaf skirt
    ".FDDdgLLlgdddeeeddddddddllllddddeeggggddgLlgdDDF",  # 18
    ".FDDdglggddddededdddlllgLLLlgdddeddddddddggddDF.",  # 19
    ".FFDDddddddddddddddgLLlglllggdddddddddddddddDFF.",  # 20 deep undercut canopy shadow
    "..FFDDDDDddddDDDDddgglggddddDDDDddddDDDDddDDFF..",  # 21 scalloped foliage overhanging stone curb
    "..FoSSsMMsFFFFFFosSsFFFFFFFFosSMMsFFFFFFosSsFK..",  # 22 3/4 stone curb top peeking between leaves
    ".FoSSsssssMsFFFoSSsssMsFFFFoSSssssMsFFFoSSsssK..",  # 23 3/4 stone curb top ledge + moss patches
    ".FoSSSSSSSSsMMsSSSSSSSSsMMsSSSSSSSSsMMsSSSSSsKG.",  # 24 continuous 1px lit stone curb front lip!
    ".FotttttqotttttttottttmmotttttttottttqotttttqKG.",  # 25 6 dressed stone blocks w/ mortar joints
    ".FotttffqotttqqqtotttfmqotttffftotttqqotttffqKG.",  # 26 chiseled ashlar grain & mossy seams
    ".FoqqqffqoqqqffffoqqqmmqoqqqfffqoqqqqqoqqqffoKG.",  # 27 shaded lower stone face
    ".FoooooooooooooooooooooooooooooooooooooooooooKG.",  # 28 dark stone curb base bevel
    "..KGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGK..",  # 29 damp road contact shadow
    "................................................",  # 30
    "................................................",  # 31
]


# =============================================================================
# 7. jp-inaka-retro-postbox-vending (32x32, w=2, h=2)
# Nostalgic rural Japanese roadside pair:
# - Left (x=1..11, y=8..30): Showa round red cast-iron postbox (丸ポスト) with
#   6px 3/4 elliptical domed cap (y=8..13), mail slot, schedule plate, waist bands
# - Right (x=12..30, y=2..30): Retro white-and-blue beverage vending machine with
#   7px 3/4 roof plane (y=2..8, recessed ventilation louver slots + bright front lip),
#   2-tier illuminated drink display packed with 2px-wide miniature drink cans,
#   selection button strips, coin panel & recessed pickup flap
# =============================================================================
POSTBOX_VENDING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & deep slot recess
    "G": ("pavement", 0),   # #2a2640 grounded road shadow
    # Showa round red postbox
    "M": ("red", 0),        # #3a1030 dark crimson postbox outline
    "o": ("red", 1),        # #641a30 postbox hatch seam
    "m": ("red", 1),        # #641a30 deep right cylinder shadow
    "a": ("red", 2),        # #8e2a30 right cylinder shade
    "r": ("red", 3),        # #b84434 mid vermilion-red cast iron
    "R": ("red", 4),        # #d86a44 lit left cylinder & dome
    "P": ("red", 5),        # #ee9a6a bright top-left dome specular
    # Retro vending machine cabinet & trim
    "O": ("steel", 1),      # #30303f cabinet outline & vent louver shadow
    "d": ("steel", 2),      # #484a58 pickup flap recess & vent slat
    "s": ("steel", 4),      # #848a92 coin panel & metal trim
    "W": ("white", 6),      # #fcfaf4 crisp specular roof lip & can cap
    "E": ("coolwhite", 5),  # #eef2f2 3/4 enameled white roof top
    "e": ("coolwhite", 4),  # #dde2e8 mid white cabinet face
    "c": ("coolwhite", 3),  # #c4cad6 shaded right white cabinet edge
    "q": ("coolwhite", 1),  # #8088a0 cabinet seam bevel & shelf divider
    "B": ("blue", 4),       # #6c98cc lit retro blue brand stripe
    "b": ("blue", 3),       # #4470b0 mid cobalt brand stripe & can
    "n": ("blue", 1),       # #1c3068 dark blue trim edge
    # Illuminated drink window & 2px-wide miniature cans
    "L": ("cream", 6),      # #faf3dc warm backlit display window glow
    "C": ("glass", 6),      # #c4e0e4 glass reflection highlight
    "T": ("green", 4),      # #68bc74 green tea bottle/can
    "t": ("green", 2),      # #247048 dark green bottle base
    "Y": ("yellow", 4),     # #ecd060 lemon/coffee can & glowing button
    "Z": ("orange", 3),     # #d07a2c amber drink can
    "S": ("blue", 5),       # #a0c0e0 light-blue soda can
    "H": ("pink", 4),       # #e09aa8 peach drink can
    "p": ("concrete", 4),   # #b0aaa6 concrete postbox pad top
    "x": ("concrete", 2),   # #706a80 concrete postbox pad front
}

POSTBOX_VENDING_ROWS = [
    "................................",  # 00
    "................................",  # 01
    ".............OOOOOOOOOOOOOOOOO..",  # 02 vending machine roof back outline
    "............OWEEEEEEEEEEEEEEEcK.",  # 03 3/4 wide roof top row 1
    "............OWEOdOdOEEEOdOdOEcK.",  # 04 3/4 roof top row 2 (recessed vent louvers!)
    "............OWEOsOsOEEEOsOsOEcK.",  # 05 3/4 roof top row 3 (vent louver slats!)
    "............OWEEEEEEEEEEEEEEecK.",  # 06 3/4 roof top row 4
    "............OWEEEEEEEEEEEEEeccK.",  # 07 3/4 roof top row 5
    ".....MM.....OWWWWWWWWWWWWWWWWEK.",  # 08 1px bright specular roof front lip (7px top!) + finial
    "...MMPPrMM..OBBBBBBBBBBbbbbRRnKG",  # 09 Postbox 3/4 dome top + retro blue/red header band
    "..MPPRRRraM.ObbbbbbbbbbbbbbRRnKG",  # 10 Postbox 3/4 elliptical dome + header band
    ".MPPRRRRRaaMOWOCCCCLLLLLLLLLLcKG",  # 11 Postbox 3/4 dome + backlit glass display top
    ".MPRRRRRraaMOWOTTLRrLSbLZYLLHcKG",  # 12 Postbox dome + Tier 1 2px-wide drink cans!
    ".MRRRRRRaaamOWOTtLraLbbLZZLLrcKG",  # 13 Postbox overhanging cap brim + Tier 1 cans
    "..MmmmmmmmmMOWOqqqqqqqqqqqqqqcKG",  # 14 Postbox under-brim shadow + shelf plate
    "..MRKKKKKaaMOWOdYYdYYdYYdYYdqcKG",  # 15 Postbox dark mail slot + Tier 1 selection buttons
    "..MPRRRRRaaMOWOCCLLLLLLLLLLLLcKG",  # 16 Postbox upper cylinder + Tier 2 display glow
    ".MPRRRRRRaaamWOSbLYZLTTLRrLTHcKG",  # 17 Postbox protruding upper iron band + Tier 2 cans
    "..MRWWRRRaaMOWObbLZZLttLraLtrcKG",  # 18 Postbox white schedule plate + Tier 2 cans
    "..MRWWRWRaaMOWOdYYdYYdYYdYYdqcKG",  # 19
    "..MPRRRPRaaMOWeeeeeeeeeeOOssOcKG",  # 20 Postbox cylinder + white body & coin bezel top
    "..MPRRRPRaaMOWBBBBBBbbbbORsWOcKG",  # 21 Postbox 〒 motif + blue accent band + LED & coin slot
    "..MPRRRRRaaMOWbbbbbbbbbbOssYOcKG",  # 22 Postbox cylinder + blue band + coin return lever
    ".MPRRRRRRaaamWeeeeeeeeeeOOOOOcKG",  # 23 Postbox lower molded iron waist band
    "..MPRoooaamMOWeeOOOOOOOOOeeeecKG",  # 24 Postbox lower hatch seam + pickup flap frame
    "..MPRRrraamMOWeeOKKKKKKKOeeeecKG",  # 25 Postbox cylinder + deep recessed pickup flap
    "..MPRRrraamMOWeeOddddddddqeeecKG",  # 26 Postbox cylinder + pickup flap lower lip
    ".MPPRRRRraamOWeeeeeeeeeeeeeeccKG",  # 27 Postbox flared cast-iron base collar
    ".MRRRRRRaaamOWqqqqqqqqqqqqqqccKG",  # 28 Postbox base plinth + vending lower skirt
    ".MpppppppppmOKKKGGGGGGGGGGKKKoKG",  # 29 Concrete postbox pad + sturdy machine feet
    ".KxxxxxxxxxKKGGGGGGGGGGGGGGGGGK.",  # 30 Concrete pad front + grounded shadow
    "..GGGGGGGGGG..GGGGGGGGGGGGGGGG..",  # 31 Soft ambient ground shadow
]


# =============================================================================
# 8. jp-inaka-rice-rack-hasagi (48x32, w=3, h=2)
# Traditional Japanese harvest rice-drying rack (はさ掛け, 3x2):
# - Front/back scissor-splayed A-frame cedar/bamboo trestles on left & right + center post
# - Round horizontal bamboo/cedar ridge pole with bright top cylindrical highlight (y=5..7)
# - Two staggered, fibrous hanging tiers of golden rice sheaves (upper y=5..16, lower y=17..27):
#   5px sunlit 3/4 curved sheaf-shoulders draped over the pole, natural straw-twine waist ties,
#   staggered bundle seams & fanning golden grain panicles (zero boxy grid!)
# =============================================================================
HASAGI_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark outer pole/sheaf outline
    "G": ("pavement", 0),   # #2a2640 paddy earth cast shadow
    "O": ("wood", 1),       # #33202a top-left wood/straw outline
    "D": ("straw", 0),      # #3c3020 deep under-tier overhang shadow
    "d": ("straw", 1),      # #5f5230 soft inter-sheaf straw shadow
    "s": ("straw", 2),      # #857644 mid-dark straw stalk grain & twine
    "a": ("straw", 3),      # #aa9c5c mid golden harvest straw
    "S": ("straw", 4),      # #cabe7c lit golden sheaf shoulder
    "H": ("straw", 5),      # #e4dca4 bright sunlit sheaf-shoulder top!
    "E": ("cream", 5),      # #f2e8c4 rope lashing knot & top crown highlight
    "Y": ("yellow", 4),     # #ecd060 ripe golden rice grain highlight
    "y": ("yellow", 3),     # #d4ac38 warm golden rice grain tassel
    "z": ("yellow", 2),     # #aa8024 shaded rice grain fringe
    "P": ("cedar", 6),      # #e6c898 bright round ridge-pole top highlight!
    "p": ("cedar", 4),      # #b88e5c mid round cedar/bamboo pole & twine knot
    "c": ("cedar", 2),      # #7a543e shaded underside of pole & rear A-frame leg
    "w": ("wood", 3),       # #633f2e dark rear A-frame leg
    "M": ("moss", 4),       # #98a85e subtle green stubble accent at foot
}

HASAGI_ROWS = [
    "................................................",  # 00
    "................................................",  # 01
    "....OO..OO............................OO..OO....",  # 02 crossed A-frame pole tips outline
    "...OPcOOPcO..........................OPcOOPcO...",  # 03 crossed cedar/bamboo pole tips above ridge
    "OOOOppOOppOOOOOOOOOOOOOOOOOOOOOOOOOOOOppOOppOOOO",  # 04 horizontal ridge pole + sheaf top outline
    "OPPPPEEPPHHHHSHdHHHHSHdHHHPEPHHHHSHdHHHHSHPEPPPK",  # 05 Round pole top light + knots + 5 sheaf crowns!
    "OppppEEppHSSSSsdHSSSSsdHSSpEpHSSSSsdHSSSSspEpppK",  # 06 3/4 sunlit curved sheaf shoulders over pole
    "OccccppccSSaSSsdSSaSSsdSSapcpSSaSSsdSSaSSscppccK",  # 07 Pole underside + plump 3/4 sheaf shoulders
    "...OPpOwKSSaaSsdSSaaSsdSSaSdSHSaaSsdSSaaSsOwKpPK",  # 08 Front & rear A-legs splay + 5px sheaf top!
    "...OpcdwKSaaassdSaaassdSaaadsHSaaasdSaaassdwKpcK",  # 09 Fibrous straw stalks tapering slightly
    "...OPcOwKsppppsdsppppsdspppddsppppsdsppppsOwKpPK",  # 10 Warm straw-twine waist bindings (not black bars!)
    "..OPpK.OwSYyYSadSYyYSadSYyYsdSYyYSadSYyYSdwO.KpK",  # 11 Upper tier fanning golden rice-ear skirts
    "..OpcK.OwSyYyysdSyYyysdSyYyydSyYyysdSyYyydwO.KpK",  # 12 Fibrous diagonal straw & grain texture
    "..OpK..OwSayyysdSayyysdSayyzdSayyysdSayyzdwO.KpK",  # 13 Rich golden harvest grain clusters
    ".OPpK...KaszyzsdaszyzsdaszyzdaszyzsdaszyzdK..KpK",  # 14 Feathered hanging rice heads
    ".OpcOOOOOdsDdzsddsDdzsddsDdzddsDdzsddsDdzdOOOpcK",  # 15 Jagged organic upper panicle tips + lower pole
    ".OPpEPPPDDDDdDDDDDDdDDDDDDpcpDDDDdDDDDDDdDPPEpPK",  # 16 Deep tier overhang shadow + lower crossbar
    ".OpcEpppKHHHSHdHHHHSHsdHHHpEpHHHHSHdHHHHSHppEcpK",  # 17 Staggered lower tier 3/4 sheaf shoulders!
    ".OPpKccwKHSSSSdHSSSSssdHSSsDSHSSSSsdHSSSSswccKpK",  # 18 Staggered seams (never aligned with upper!)
    ".OpcK..wKSaaasdSaaasssdSaasDSSaaassdSaaassw..KpK",  # 19 Lower tier fibrous golden stalks
    ".OPK...OwsppppdsppppssdspppddsppppsdsppppswO.KpK",  # 20 Lower tier straw-twine ties
    ".OPpK..OwSYyYSdSYyYSYsdSYyYsdSYyYSadSYyYSdwOKpPK",  # 21 Lower tier fanning grain skirts
    ".OpcK..OwSyYyydSyYyyyzdSyYyydSyYyysdSyYyydwOKpcK",  # 22 Lush golden grain texture
    ".OpK....KwayyzdSayyyzsdSaypcpayyysdSayyyzdwK.KpK",  # 23 Center support post glimpsed in lower gap
    "OPpK...OpcaszzdaszyzdsdaszpcpaszzsdaszyzddcpOKpK",  # 24 Rear A-frame legs emerging behind sheaves!
    "OpcK...OK.dzDd.dsDdzddsdsDpcpdzDdzddsDdzd..KOpPK",  # 25 Jagged feathered lower grain panicles
    "OpK...OK...d....dD..d..dD.pcp.d..d..dD.d....KpcK",  # 26 Rear scissor legs plant higher in 3/4 depth!
    "OpK...KGG.................pcp...............GKpK",  # 27 Front A-frame legs reach down to earth!
    "KKM....GGGGGGGGGGGGGGGGGGMKpKMGGGGGGGGGGGGGGGMKK",  # 28 Grounded front leg feet + paddy shadow band
    ".GGG.....GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG.GGG",  # 29 Soft harvest-field ground shadow
    "................................................",  # 30
    "................................................",  # 31
]


# =============================================================================
# 9. jp-inaka-roadside-mirror (16x32, w=1, h=2)
# Rural Japanese convex traffic mirror (カーブミラー, 1x2):
# - Overhanging 5px-deep 3/4 curved orange weather hood visor (x=2..13, y=1..5)
#   jutting 1px wider than the upper mirror neck so the hood & round mirror separate!
# - Crisp foreshortened round convex mirror (x=2..13, y=6..15) with glossy sky-arc
#   reflection, curved green hillside & dark curving road inside vivid orange rim
# - Cylindrical orange steel post (x=6..9, y=16..28) with white reflective band
#   centered in a 3/4 elliptical concrete base collar + bottom-right cast shadow
# =============================================================================
MIRROR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("ink", 0),        # #1a1226 crisp bottom-right dark outline
    "G": ("pavement", 0),   # #2a2640 grounded road cast shadow
    "M": ("orange", 0),     # #4a2028 dark orange outline & under-hood shadow
    "m": ("orange", 1),     # #783420 deep shaded orange pole/rim right side
    "a": ("orange", 2),     # #a85420 shaded orange rim
    "o": ("orange", 3),     # #d07a2c mid vivid traffic-orange
    "O": ("orange", 4),     # #e8a448 lit safety-orange hood & left pole highlight
    "P": ("orange", 5),     # #f6cc7c bright top-left orange specular
    "S": ("steel", 5),      # #a8aeb0 lit galvanized rear bracket
    "s": ("steel", 3),      # #646874 mid steel clamp
    "d": ("steel", 1),      # #30303f dark bracket outline
    "W": ("white", 6),      # #fcfaf4 mirror specular glint & reflective pole collar
    "e": ("coolwhite", 3),  # #c4cad6 shaded reflective pole collar
    "C": ("glass", 6),      # #c4e0e4 bright convex sky reflection
    "B": ("glass", 5),      # #86b8c8 upper convex sky reflection
    "b": ("glass", 4),      # #5490a8 mid blue reflection & lower rim bounce light
    "u": ("glass", 2),      # #224868 curved road reflection in mirror
    "n": ("glass", 1),      # #162a4a deep convex road reflection
    "L": ("foliage", 4),    # #4b8c3c miniature green summer hill reflection
    "g": ("foliage", 2),    # #204c2c shaded hill reflection
    "T": ("concrete", 5),   # #cdc8ba lit 3/4 concrete footing top
    "t": ("concrete", 3),   # #908a94 mid concrete footing
    "p": ("concrete", 1),   # #544c68 shaded concrete footing front
}

MIRROR_ROWS = [
    "....MMMMMMMM....",  # 00 curved weather hood top outline
    "..MMPPPPOOOOSd..",  # 01 3/4 hood top row 1 + rear steel post cap
    ".MPPOOOOOOOOoaK.",  # 02 3/4 hood top row 2 (broad curved visor surface!)
    ".MPOOOOOOOOOoaK.",  # 03 3/4 hood top row 3
    "MPOOOOOOOOOoomaK",  # 04 3/4 overhanging visor wings (jutting 1px out!)
    "MOOooooooooooomK",  # 05 1px front visor lip wrapping over mirror!
    ".KMMMMMMMmmmmmK.",  # 06 pinched neck under visor -> round mirror separates!
    "..MOWCCBBBBbomK.",  # 07 Round convex mirror top curve + bright sky arc
    ".MOWCCBBBBbbbBSK",  # 08 Round mirror widens + rear steel bracket tab
    ".MOCBBBbbLLgbosK",  # 09 Convex glass: sky meeting miniature green hills
    ".MOBBbbLLLggnmdK",  # 10 Convex glass: curved horizon distortion
    ".MOBbLLggnnnumK.",  # 11 Convex glass: miniature dark curving road
    ".MObbggnnuuubmK.",  # 12 Convex glass: road curve + lower bounce light
    "..MOOnnuuubbomK.",  # 13 Round mirror lower curve
    "...MMoooooooamK.",  # 14 Safety-orange round lower bezel rim
    "....dKSssssKd...",  # 15 Steel neck clamp under round mirror
    "......MPomK.....",  # 16 Safety-orange cylindrical pole
    "......MOomK.....",  # 17
    "......MOomK.....",  # 18
    "......MOomK.....",  # 19
    "......MOomK.....",  # 20
    "......MWeeK.....",  # 21 White reflective municipal collar band
    "......MWeeK.....",  # 22
    "......MOomK.....",  # 23
    "......MOomK.....",  # 24
    "......MOomK.....",  # 25
    "......MOomK.....",  # 26
    ".....dMOomKd....",  # 27 Base flange bolts
    "....MTTMOomtK...",  # 28 Centered 3/4 elliptical concrete base collar top
    "....MTTTTtttKGG.",  # 29 3/4 concrete collar front lip + cast shadow
    "....KpppppppKGGG",  # 30 Concrete footing front face + cast shadow
    ".....KKKKKKKKGG.",  # 31 Grounded contact shadow
]


# =============================================================================
# 10. jp-inaka-scarecrow-pair (32x32, w=2, h=2)
# Pair of rural Japanese paddy scarecrows (案山子, 2x2):
# - Left (x=0..16, y=1..30): Taller indigo kasuri-kimono kakashi with crisp 7px 3/4
#   conical sugegasa sedge hat (y=1..7), localized under-brim brow shadow (y=8),
#   cloth sack head, straight horizontal bamboo arm stick with wide rectangular
#   hanging tamoto sleeves & straw hands, red obi, bamboo post
# - Right (x=16..31, y=5..31): Smaller companion persimmon-red kimono kakashi with
#   7px 3/4 conical sugegasa hat (y=5..11), under-brim brow shadow, hanging tamoto
#   sleeves & straw hands, mustard-yellow obi, bamboo post
# - Both anchored in 3/4 rounded paddy-soil mounds with green shoots & cast shadows
# =============================================================================
SCARECROW_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark outline & eye dots
    "D": ("darkwood", 1),   # #22141c deep under-brim brow shadow & sleeve cuff opening
    "G": ("pavement", 0),   # #2a2640 grounded cast shadow
    "O": ("wood", 1),       # #33202a top-left straw/cloth outline
    # Sugegasa conical sedge hat & straw tufts
    "E": ("cream", 6),      # #faf3dc bright hat apex knot & inner collar V
    "H": ("straw", 5),      # #e4dca4 sunlit left sugegasa cone slope & straw hands
    "S": ("straw", 4),      # #cabe7c mid-lit woven sedge straw
    "s": ("straw", 3),      # #aa9c5c shaded right cone slope
    "d": ("straw", 2),      # #857644 deep woven sedge rib
    "w": ("straw", 1),      # #5f5230 dark brim edge & straw fringe shade
    # Cloth sack face
    "F": ("kinari", 5),     # #f6ead8 lit unbleached cloth head
    "f": ("kinari", 3),     # #d6c4b4 mid cloth head
    "q": ("kinari", 1),     # #94808a shaded cloth under brim
    # Left scarecrow: indigo kasuri kimono + red obi
    "W": ("coolwhite", 4),  # #dde2e8 kasuri splash fleck & collar
    "B": ("navy", 5),       # #8690c4 lit indigo shoulder highlight
    "b": ("navy", 4),       # #5a68a8 mid indigo kimono fabric
    "n": ("navy", 3),       # #3a468c deep indigo kimono fold
    "i": ("navy", 1),       # #181c4c dark indigo kimono shade
    # Right scarecrow: persimmon-red kimono + yellow/green obi
    "P": ("aka", 6),        # #e0a070 lit persimmon kimono shoulder
    "R": ("red", 4),        # #d86a44 bright vermilion kimono & left obi
    "r": ("red", 3),        # #b84434 mid crimson kimono
    "a": ("aka", 3),        # #8e3c38 shaded red kimono fold
    "m": ("aka", 1),        # #4a1c34 deep red sleeve shadow
    "Y": ("yellow", 4),     # #ecd060 mustard-yellow obi sash
    "y": ("yellow", 2),     # #aa8024 shaded yellow obi knot
    # Bamboo poles & 3/4 earth mounds
    "L": ("foliage", 5),    # #73b83e bright grass shoot on soil mound
    "g": ("moss", 3),       # #768644 bamboo pole highlight
    "c": ("moss", 1),       # #3a4526 bamboo node & shaded side
    "T": ("soil", 5),       # #b89a78 lit 3/4 earth mound top
    "t": ("soil", 3),       # #7e5c44 mid paddy earth mound
    "u": ("soil", 1),       # #44282a dark damp earth mound base
}

SCARECROW_ROWS = [
    "................................",  # 00
    ".......OOO......................",  # 01 Left sugegasa apex outline
    "......OEHSO.....................",  # 02 apex woven straw knot
    ".....OHHSSsO....................",  # 03 3/4 conical sedge hat upper slope
    "....OHHSHSsdO...................",  # 04 3/4 conical hat radial woven ribs
    "...OHHSSHSSsdO........OOO.......",  # 05 3/4 conical hat flaring + Right apex
    "..OHHSSSHSSssdO......OEHSO......",  # 06 Left wide cone + Right hat knot
    ".OHHHSSSSsssddwK....OHHSSsO.....",  # 07 Left crisp 3/4 front brim (7px cone!)
    "..OOOODDDDDqKKK....OHHSHSsdO....",  # 08 Clean brim underside + localized brow shadow!
    ".....OqFfFqK......OHHSSHSSsdO...",  # 09 Cloth sack head under brim shadow + Right cone
    ".....OFKFKqK.....OHHSSSSssddwK..",  # 10 Expressive pixel face + Right 7px cone brim!
    ".....OHfRfqK......OOOODDDDqKKK..",  # 11 Cheek tie + Right localized under-brim shadow!
    "..OOOOOOOOOOOOOO.....OqFfFqK....",  # 12 Straight horizontal shoulder/bamboo line + Right head
    "OHSOBBbWEbbniBOSHO...OFKFKqK....",  # 13 Straw hands + continuous kimono arms & collar V!
    ".KKOBWbniWniibOKK....OHfYfqK....",  # 14 Wide kimono sleeves + torso
    "...OBbKObbnKOiK...OOOOOOOOOOOOO.",  # 15 Left & right hanging tamoto sleeves separate cleanly!
    "...ObDKObWnKOiK..OHSOPPrEramPSHO",  # 16 Hanging sleeve cuffs + Right continuous kimono arms!
    "...ObDKORRRrKiK...KKOPRrPraamOKK",  # 17 Left hanging tamoto sleeves + red obi sash!
    "...KKKKORrRrKKK.....OPrmKOrKmmK.",  # 18 Left tamoto bottoms + Right hanging tamoto sleeves!
    ".......OBbWbnK......OPDKOramKmK.",  # 19 Left indigo skirt + Right drooping sleeves
    ".......ObnbniK......OmDKOYYYYKK.",  # 20 Left kasuri folds + Right mustard-yellow obi!
    ".......ObnWniK......KKKKOYLyyK..",  # 21 Left lower kimono + Right obi knot
    ".......OHsSsdK..........OPRrraK.",  # 22 Left tattered straw hem fringe + Right skirt
    "........KOgcK...........OPrPraK.",  # 23 Left bamboo pole emerges below hem
    "........KOgcK...........OHsSsdK.",  # 24 Bamboo shaft + Right tattered straw hem fringe
    "........KOccK............KOgcK..",  # 25 Bamboo node ring + Right bamboo pole
    ".....OOOLKOcKLO..........KOccK..",  # 26 Left grass shoots & 3/4 earth mound top
    "....OTTTTtgcKtTO......OOOLKOcKLO",  # 27 Left 3/4 soil mound + Right grass & mound
    "...OTTTtttttttutK....OTTTTtgcKtK",  # 28 Both 3/4 rounded paddy earth mounds
    "...KuuuuuuuuuuuuKG..OTTTttttttuK",  # 29 Shaded damp soil base + cast shadow
    "....GGGGGGGGGGGGGG..KuuuuuuuuuuK",  # 30 Grounded cast shadows
    ".....................GGGGGGGGGGG",  # 31 Right scarecrow grounded shadow
]


SPRITES: dict[str, tuple[tuple[int, int], list[str], dict[str, tuple[str, int]]]] = {
    "jp-in-wh-rolling-door": ((48, 32), WH_ROLLING_DOOR_ROWS, WH_ROLLING_DOOR_LEGEND),
    "jp-in-zaisu-e": ((16, 16), ZAISU_E_ROWS, ZAISU_LEGEND),
    "jp-in-zaisu-n": ((16, 16), ZAISU_N_ROWS, ZAISU_LEGEND),
    "jp-in-zaisu-w": ((16, 16), ZAISU_W_ROWS, ZAISU_LEGEND),
    "jp-inaka-bicycle-parked": ((32, 32), BICYCLE_ROWS, BICYCLE_LEGEND),
    "jp-inaka-hydrangea-hedge": ((48, 32), HYDRANGEA_ROWS, HYDRANGEA_LEGEND),
    "jp-inaka-retro-postbox-vending": ((32, 32), POSTBOX_VENDING_ROWS, POSTBOX_VENDING_LEGEND),
    "jp-inaka-rice-rack-hasagi": ((48, 32), HASAGI_ROWS, HASAGI_LEGEND),
    "jp-inaka-roadside-mirror": ((16, 32), MIRROR_ROWS, MIRROR_LEGEND),
    "jp-inaka-scarecrow-pair": ((32, 32), SCARECROW_ROWS, SCARECROW_LEGEND),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = spec["items"]
    assert len(spec_items) == 10, f"Expected 10 items, got {len(spec_items)}"

    for item in spec_items:
        sid = item["id"]
        expected = (item["w"] * 16, item["h"] * 16)
        if sid not in SPRITES:
            raise KeyError(f"Missing sprite definition for {sid}")
        size, rows, legend = SPRITES[sid]
        assert size == expected, f"{sid}: size mismatch {size} != {expected}"
        img = render_grid(rows, legend, ramps, expected, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected[0]}x{expected[1]})")


if __name__ == "__main__":
    main()
