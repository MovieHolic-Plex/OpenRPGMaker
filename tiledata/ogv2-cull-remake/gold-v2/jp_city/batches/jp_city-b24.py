#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b24 (10 items)
Palette: harness/object-gen-v2/palettes/fable-city.json (locked, pv=0, av=0, pure_black=0)

Every sprite is individually hand-authored via explicit pixel grids and dedicated
per-sprite pixel craftsmanship (zero generic box34 / framed_rect templates),
enforcing Form-Class Physical-Depth 3/4 orthographic perspective (zero 1-point
trapezoids, zero isometric side walls), top-left sun specular highlights ->
textured material midtones -> bottom-right bevel & cast shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "jp_city-b24.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b24_out"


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


def stamp_grid(
    px,
    x0: int,
    y0: int,
    rows: list[str],
    legend: dict[str, tuple[str, int]],
    ramps: dict[str, list[tuple[int, int, int, int]]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            rname, idx = legend[ch]
            px[x0 + dx, y0 + dy] = ramps[rname][idx]


# =============================================================================
# 1. jp-prop-cat-wood (16x16, w=1, h=1)
# Carved keyaki/cedar wooden cat ornament on eave/ledge (처마 위 목각 고양이 · wood):
# - Sharp triangular cat ears closer together, rounded 3/4 skull & tapered cat neck
# - Sleek seated feline chest/haunches with chisel-faceted warm wood grain highlights
# - Vermilion collar + shiny brass bell, high-curled wooden cat tail, carved base pad
# =============================================================================
CAT_WOOD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark wood outline
    "O": ("wood", 1),       # #33202a warm top-left dark wood outline
    "D": ("darkwood", 2),   # #331e22 carved slit eye / deep chisel groove
    "H": ("cedar", 6),      # #e6c898 bright top-left wood specular highlight
    "L": ("floorwood", 5),  # #dcb070 sun-lit carved keyaki wood
    "M": ("floorwood", 4),  # #c48a48 warm mid carved wood
    "W": ("floorwood", 3),  # #a4662c deeper wood grain / shaded flank
    "S": ("floorwood", 2),  # #804818 rich shadow wood facet
    "E": ("brick", 5),      # #c47452 inner ear / tiny nose notch
    "R": ("red", 4),        # #d86a44 vermilion collar highlight
    "r": ("red", 2),        # #8e2a30 vermilion collar shade
    "Y": ("yellow", 5),     # #f8eca0 brass bell glint
    "y": ("yellow", 3),     # #d4ac38 brass bell body
    "P": ("cedar", 4),      # #b88e5c carved wooden base lip
    "p": ("wood", 2),       # #4a2e2c carved wooden base front
    "s": ("asphalt", 1),    # #2a2838 grounded contact shadow
}

CAT_WOOD_ROWS = [
    "................",  # 00
    "...O.....O......",  # 01 sharp pointed triangular cat ear tips!
    "..OHLO..OLK.....",  # 02 triangular cat ears
    "..OELOOOOEMK....",  # 03 ear hollows + 3/4 cat crown
    "..OHHLLLLMMK....",  # 04 rounded 3/4 carved feline forehead
    "..OLDMLLDMwK...." .replace("w", "W"),  # 05 serene carved cat eyes
    "...OLLELLWK.OO..",  # 06 whiskered cat muzzle + upright curled tail tip!
    "....ORRRYrKOLWK.",  # 07 tapered cat neck + red collar/bell + tail curve
    "...OHLLMyMWKMWK.",  # 08 lit 3/4 shoulder + bell + upright wooden tail
    "..OHLLMLLMWKWSK.",  # 09 arched seated cat back & wood grain + tail
    "..OLMWLMWWSKWSK.",  # 10 tucked front legs & haunch + tail join
    "..OLMWMWWSSWWSK.",  # 11 plump seated haunches & curled tail base
    "..OMLMWMWSSWSK..",  # 12 neat carved wooden front paws
    "..OPPPPPPPPPPK..",  # 13 1px 3/4 carved wood plinth top lip
    "..KppppppppppKs.",  # 14 plinth vertical edge + cast shadow
    "...Kssssssssss..",  # 15 grounded shadow
]


# =============================================================================
# 2. jp-prop-post-box (16x32, w=1, h=2)
# Classic Japanese twin-slot red street postbox (郵便差出箱):
# - 6px deep 3/4 vermilion-red top surface (y=4..9) with top-left specular sheen & lip
# - Twin mail slots (left regular silver hood, right express blue-accent hood)
# - Razor-sharp centered 5px-wide white '〒' Japanese postal mark + timetable sticker
# - Central brushed-steel support pillar + bolted concrete base pad + drop shadow
# =============================================================================
POST_BOX_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline
    "O": ("red", 0),        # #3a1030 deep maroon-red top-left outline
    "H": ("red", 5),        # #ee9a6a bright coral-red top-left highlight & lip
    "R": ("red", 4),        # #d86a44 lit vermilion top & left bevel
    "M": ("red", 3),        # #b84434 main postbox red body
    "D": ("red", 2),        # #8e2a30 shaded right red bevel
    "S": ("red", 1),        # #641a30 under-lip & deep cabinet shadow
    "W": ("white", 6),      # #fcfaf4 crisp white 〒 emblem & timetable card
    "w": ("coolwhite", 4),  # #dde2e8 silver-white mail hood top
    "g": ("coolwhite", 2),  # #a4acbe shaded silver mail hood
    "B": ("blue", 4),       # #6c98cc express slot blue accent tab
    "P": ("steel", 5),      # #a8aeb0 steel pillar highlight
    "p": ("steel", 3),      # #646874 steel pillar midtone
    "q": ("steel", 1),      # #30303f steel pillar shadow
    "C": ("concrete", 5),   # #cdc8ba concrete base 3/4 top
    "c": ("concrete", 3),   # #908a94 concrete base front
    "x": ("concrete", 1),   # #544c68 concrete base dark edge
    "s": ("asphalt", 1),    # #2a2838 grounded cast shadow
}

POST_BOX_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..OOOOOOOOOOOK..",  # 03 top back outline
    ".OHRRRRRRRRRMK..",  # 04 3/4 red top plane (row 1: back highlight)
    ".ORMMMMMMMMMDK..",  # 05 3/4 red top plane (row 2)
    ".ORMMMRRRMMMDK..",  # 06 3/4 red top plane (row 3: subtle lid seam)
    ".ORMMMMMMMMMDK..",  # 07 3/4 red top plane (row 4)
    ".ORMMMMMMMMMDK..",  # 08 3/4 red top plane (row 5)
    ".OHHHHHHHHHHRK..",  # 09 3/4 red top plane (row 6: bright front overhang lip)
    ".OSSSSSSSSSSSK..",  # 10 under-brow shadow
    ".ORwwwwMwwBBgK..",  # 11 twin mail slot hoods (left silver, right blue-tab)
    ".ORKKKKMKKKKgK..",  # 12 recessed dark twin mail insertion slots
    ".ORggggMRRRRDK..",  # 13 lower slot sill bevel
    ".ORMMMMMMMMMDK..",  # 14 upper front red cabinet
    ".ORMMWWWWWMMDK..",  # 15 〒 top horizontal bar (centered x=5..9)
    ".ORMMMMMMMMMDK..",  # 16 〒 gap row
    ".ORMMWWWWWMMDK..",  # 17 〒 second horizontal bar
    ".ORMMMMWMMMMDK..",  # 18 〒 vertical center stem
    ".ORWwMMWMMMMDK..",  # 19 〒 stem + left white collection schedule card
    ".ORWwMMMMMMMDK..",  # 20 schedule card lower half
    ".ORMMMMMMMMMDK..",  # 21 lower red cabinet body
    ".ODDDDDDDDDSSK..",  # 22 bottom cabinet bevel
    "..KKKKKKKKKKKK..",  # 23 cabinet bottom overhang outline
    ".....KPPpqK.....",  # 24 central steel pedestal post
    ".....KPPpqK.....",  # 25 cylindrical steel post
    ".....KPPpqK.....",  # 26 cylindrical steel post
    ".....KPPpqK.....",  # 27 cylindrical steel post
    "...OCCCCCCCCK...",  # 28 3/4 concrete base pad top plane
    "...OCpCCCCcCKss.",  # 29 3/4 concrete base flange + cast shadow
    "...KccccccccxKss",  # 30 concrete base vertical front + cast shadow
    "....KKKKKKKKKss.",  # 31 grounded base outline
]


# =============================================================================
# 3. jp-inaka-wooden-pole-transformer (16x48, w=1, h=3)
# Rural wooden utility pole & pole-mounted cylindrical transformer:
# - 5px elliptical 3/4 rounded cedar pole top cap (view34-guide "column: ellipse cap 5")
# - Two broad crossarms (腕木) each showing a 3px 3/4 top face + 3 porcelain insulators
# - Cylindrical grey transformer (変圧器) with distinct brown/white ceramic HV bushings
#   protruding cleanly from a 5px elliptical 3/4 steel lid
# - Creosote-cedar pole column, steel step bolts, curved yellow/dark hazard wrap band
# =============================================================================
WOOD_POLE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark outline
    "O": ("wood", 1),       # #33202a warm dark wood outline
    "C": ("cedar", 6),      # #e6c898 bright sun-lit pole cap rim
    "c": ("cedar", 5),      # #d2ac78 pole cap wood cross-section
    "m": ("cedar", 4),      # #b88e5c lit left cedar column & crossarm top
    "w": ("wood", 4),       # #7e5536 mid creosote-cedar grain
    "u": ("wood", 3),       # #633f2e shaded right cedar pole
    "d": ("wood", 2),       # #4a2e2c deep pole core shadow
    "W": ("white", 6),      # #fcfaf4 white porcelain insulator highlight
    "i": ("coolwhite", 4),  # #dde2e8 porcelain insulator body
    "g": ("coolwhite", 2),  # #a4acbe shaded porcelain base
    "B": ("brick", 3),      # #893437 brown glazed HV ceramic bushing skirt!
    "A": ("cedar", 5),      # #d2ac78 crossarm 3/4 top plane highlight
    "a": ("cedar", 3),      # #9a7048 crossarm 3/4 top plane mid
    "b": ("wood", 2),       # #4a2e2c crossarm front face
    "T": ("coolwhite", 5),  # #eef2f2 transformer elliptical lid rim highlight
    "t": ("steel", 6),      # #cdd2d0 transformer lid / left cylinder sheen
    "S": ("steel", 5),      # #a8aeb0 transformer steel light-mid
    "s": ("steel", 4),      # #848a92 transformer steel midtone
    "n": ("steel", 3),      # #646874 transformer cooling rib / brace
    "q": ("steel", 2),      # #484a58 transformer cylinder right shade
    "z": ("steel", 1),      # #30303f deep steel shadow
    "Y": ("yellow", 5),     # #f8eca0 bright hazard reflector highlight
    "y": ("yellow", 3),     # #d4ac38 yellow hazard band
    "k": ("kuro", 1),       # #201e30 dark stripe on hazard band
    "E": ("moss", 3),       # #768644 rural moss/grass tuft at pole base
    "e": ("soil", 2),       # #604034 packed earth collar
    "x": ("asphalt", 1),    # #2a2838 grounded cast shadow
}

WOOD_POLE_ROWS = [
    "................",  # 00
    "......OOOO......",  # 01 elliptical pole top back rim
    ".....OCcccK.....",  # 02 5px elliptical 3/4 wood cross-section cap
    ".....OcmmCK.....",  # 03 concentric growth-ring highlight
    ".....OCCCCK.....",  # 04 bright front ellipse rim of pole cap
    "..OO.OmwwuK.OO..",  # 05 insulator tips + pole neck
    ".OWiOOmwwuKOWiK.",  # 06 3 white porcelain pin insulators (upper)
    ".OggAAAWiAAAggK.",  # 07 upper crossarm 3/4 top plane (row 1) + center insulator
    ".OAAAAAggAAAAaK.",  # 08 upper crossarm 3/4 top plane (row 2: broad top!)
    ".OaaaaaaaaaaaaK.",  # 09 upper crossarm 3/4 top front lip
    ".KbbbbbbbbbbbbK.",  # 10 upper crossarm vertical front face
    "..OO.OmwwuK.OO..",  # 11 lower insulator tips + pole shaft
    ".OWiOOmwwuKOWiK.",  # 12 3 porcelain insulators (lower)
    ".OggAAAWiAAAggK.",  # 13 lower crossarm 3/4 top plane (row 1)
    ".OAAAAAggAAAAaK.",  # 14 lower crossarm 3/4 top plane (row 2)
    ".OaaaaaaaaaaaaK.",  # 15 lower crossarm 3/4 top front lip
    ".KbbbbbbbbbbbbK.",  # 16 lower crossarm front face
    "...KWOmWwuKnK...",  # 17 twin white HV bushing tips + steel V-brace
    "...KBKKBKuKdK...",  # 18 glazed brown ceramic HV bushings rising off lid!
    "..OtBKssKBsOK...",  # 19 5px elliptical 3/4 transformer lid (row 1 + bushing bases)
    "..OTtSSSSsSqK...",  # 20 elliptical 3/4 transformer lid (row 2)
    "..OTTttttSSqK...",  # 21 elliptical 3/4 transformer lid bright front rim
    "..KzzzzzzzzzK...",  # 22 transformer lid overhang shadow
    "..KStSnSnSqzK...",  # 23 cylindrical transformer body + cooling fins
    "..KStsssssqzKK..",  # 24 cylindrical steel sheen + mounting strap on pole
    "..KStSnSnSqzdK..",  # 25 cooling fin ribs
    "..KStsWWssqzdK..",  # 26 spec nameplate on transformer cylinder
    "..KStSnSnSqzdK..",  # 27 cooling fin ribs
    "..KStsssssqzKK..",  # 28 lower cylinder + bottom mounting strap
    "..KqzssssqzKdK..",  # 29 curved lower cylinder shading
    "...KzzzzzzKudK..",  # 30 elliptical bottom of transformer + cast shadow on pole
    ".....OmwwudK....",  # 31 wooden pole column below transformer
    ".....OmwwudK....",  # 32 wooden pole column
    "...SSOmwwudK....",  # 33 left steel climbing step bolt
    ".....OmwwudK....",  # 34 wooden pole column
    ".....OYYykdK....",  # 35 curved yellow/black hazard reflector wrap
    ".....OykYYyKSS..",  # 36 diagonal hazard stripe + right step bolt
    ".....OyYYykK....",  # 37 diagonal hazard stripe
    ".....OkkYYyK....",  # 38 diagonal hazard stripe
    "...SSOYykkyK....",  # 39 left step bolt + lower hazard band
    ".....OmwwudK....",  # 40 weathered lower cedar trunk
    ".....OmwnsdK....",  # 41 vertical ground-wire steel molding strip
    ".....OmwnsdKSS..",  # 42 right step bolt
    ".....OmwnsdK....",  # 43 lower pole trunk
    "....EOmwnsdKE...",  # 44 moss/grass tufts hugging pole base
    "...eeOwuuddKee..",  # 45 packed soil base collar
    "...KKKeeeeeKKxxx",  # 46 grounded base + right cast shadow
    ".....xxxxxxxx...",  # 47 soft cast shadow tail
]


# =============================================================================
# 4. jp-prop-catenary-pole (16x48, w=1, h=3)
# Japanese railway overhead catenary H-beam steel mast (철도 가선 H형 기둥):
# - 4px deep 3/4 H-section top cap showing front/back steel flanges & recessed web
# - Crisp straight-diagonal triangular cantilever truss arm (可動ブラケット) with
#   ribbed white long-rod porcelain insulators & bronze contact-wire steady arm
# - Vertical galvanized H-beam with bolted web stiffener gussets + yellow ID plate
# - 4px deep 3/4 beveled concrete foundation plinth with anchor bolts & cast shadow
# =============================================================================
CATENARY_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark steel outline
    "k": ("kuro", 2),       # #2f2e42 dark H-web interior shadow
    "H": ("coolwhite", 5),  # #eef2f2 bright galvanized steel highlight
    "S": ("steel", 6),      # #cdd2d0 lit H-flange top & left edge
    "s": ("steel", 5),      # #a8aeb0 mid-bright galvanized steel
    "m": ("steel", 4),      # #848a92 mid steel flange / bracket tube
    "n": ("steel", 3),      # #646874 recessed H-web steel
    "d": ("steel", 2),      # #484a58 shaded steel flange / web shadow
    "z": ("steel", 1),      # #30303f deep steel underside
    "W": ("white", 6),      # #fcfaf4 white ribbed porcelain insulator shed
    "i": ("coolwhite", 3),  # #c4cad6 porcelain insulator groove
    "Y": ("yellow", 4),     # #ecd060 yellow railway mast ID plate
    "y": ("yellow", 2),     # #aa8024 shaded yellow plate edge
    "r": ("orange", 3),     # #d07a2c copper/bronze contact wire clamp
    "C": ("concrete", 6),   # #e6e2d0 concrete plinth 3/4 top highlight
    "c": ("concrete", 5),   # #cdc8ba concrete plinth 3/4 top plane
    "p": ("concrete", 3),   # #908a94 concrete plinth vertical front
    "q": ("concrete", 1),   # #544c68 concrete plinth right shadow
    "x": ("asphalt", 1),    # #2a2838 grounded cast shadow
}

CATENARY_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKK.......",  # 02 H-beam top back flange outline
    "..KSSSSsK.......",  # 03 3/4 H-beam top plane (back flange)
    "..KSnnksK.......",  # 04 3/4 H-beam top plane (recessed central web)
    "..KHHHHsK.......",  # 05 3/4 H-beam top plane (bright front flange lip)
    ".WKSkdsmKK......",  # 06 feeder pin insulator tip + mast neck
    "WiKSkdsmKWiK....",  # 07 left feeder insulator + upper porcelain insulator
    "KKsSSSSmKWWiK...",  # 08 bolted gusset collar + ribbed porcelain sheds
    "..KSkdsmKKsK....",  # 09 straight diagonal tension stay rod (step 1)
    "..KSkdsmK.KssK..",  # 10 straight diagonal tension stay rod (step 2)
    "..KSsssmK..KssK.",  # 11 web stiffener + straight diagonal stay rod (step 3)
    "..KSkdsmK...KssK",  # 12 straight diagonal tension stay rod (step 4)
    "..KSkdsmKKK..Kss",  # 13 lower cantilever collar + diagonal truss apex!
    "..KsSSSSmWWiKHss",  # 14 horizontal cantilever support tube + porcelain insulator
    "..KSkdsmKWWissss",  # 15 galvanized horizontal cantilever tube
    "..KSkdsmKKKKzzzz",  # 16 dark underside of horizontal cantilever tube
    "..KSsssmK.Ksm...",  # 17 web stiffener + angled steady-arm drop tube
    "..KSkdsmK..Ksm..",  # 18 angled registration tube
    "..KSkdsmK...Ksr.",  # 19 steady-arm reaching contact wire centerline
    "..KSkdsmK....Krr",  # 20 bronze contact-wire clamp
    "..KSkdsmK.......",  # 21 H-beam column (left flange S, web kd, right flange sm)
    "..KSkdsmK.......",  # 22 H-beam column
    "..KSsssmK.......",  # 23 bolted horizontal web stiffener plate
    "..KSkdsmK.......",  # 24 H-beam column
    "..KSkdsmK.......",  # 25 H-beam column
    "..KSYYymK.......",  # 26 yellow railway kilometer / mast ID sign
    "..KSYkYmK.......",  # 27 crisp dark marker dot on yellow plate
    "..KSYYymK.......",  # 28 yellow plate lower half
    "..KSsssmK.......",  # 29 bolted web stiffener plate
    "..KSkdsmK.......",  # 30 H-beam column
    "..KSkdsmK.......",  # 31 H-beam column
    "..KSkdsmK.......",  # 32 H-beam column
    "..KSkdsmK.......",  # 33 H-beam column
    "..KSsssmK.......",  # 34 bolted web stiffener plate
    "..KSkdsmK.......",  # 35 H-beam column
    "..KSkdsmK.......",  # 36 H-beam column
    "..KSkdsmK.......",  # 37 H-beam column
    "..KsSSSmK.......",  # 38 welded base flange collar
    ".KKzmmmdKK......",  # 39 steel anchor baseplate with corner bolts
    ".KCcKKKKcCK.....",  # 40 4px 3/4 concrete foundation top plane (row 1)
    ".KCccccccCK.....",  # 41 3/4 concrete foundation top plane (row 2)
    ".KCCCCCCCcK.....",  # 42 3/4 concrete foundation bright front lip
    ".KpppppppqK.....",  # 43 vertical concrete plinth front face
    ".KpppppppqKxx...",  # 44 vertical concrete plinth + cast shadow
    ".KqqqqqqqqKxxxx.",  # 45 dark plinth base + cast shadow
    "..KKKKKKKKKxxx..",  # 46 grounded outline
    "................",  # 47
]


# =============================================================================
# 5. jp-prop-smoking-area (32x32, w=2, h=2)
# Japanese outdoor designated smoking booth (指定喫煙所):
# - Orthographic 3/4 dark-steel & frosted blue-glass back partition (4px deep top rail)
# - Blue '喫煙所' pictogram sign plaque (white cigarette + glowing orange tip + smoke)
# - Cleanly symmetric foreground stainless standing ashtray (6px cylinder, 4px elliptical
#   ash bowl with glowing ember dot, side butt hole, 8px elliptical heavy base)
# - Matching stainless waste box on right + clean 4x2 grooved pavement slabs & yellow curb
# =============================================================================
SMOKING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark steel outline
    "k": ("kuro", 2),       # #2f2e42 dark steel mullion / frame front
    "m": ("kuro", 4),       # #575a6c steel frame midtone
    "H": ("white", 6),      # #fcfaf4 pure specular glint / sign icon
    "S": ("coolwhite", 5),  # #eef2f2 brushed stainless highlight / top rail lip
    "s": ("steel", 5),      # #a8aeb0 steel top plane / cylinder light
    "a": ("steel", 4),      # #848a92 brushed steel midtone
    "d": ("steel", 2),      # #484a58 shaded steel cylinder
    "z": ("steel", 1),      # #30303f deep steel shadow
    "G": ("glass", 6),      # #c4e0e4 frosted glass diagonal sheen
    "g": ("glass", 5),      # #86b8c8 frosted translucent cyan-blue glass
    "f": ("glass", 4),      # #5490a8 deeper glass tint
    "c": ("coolwhite", 4),  # #dde2e8 etched horizontal privacy frost band
    "B": ("blue", 3),       # #4470b0 smoking sign blue background
    "b": ("blue", 1),       # #1c3068 smoking sign dark border
    "O": ("orange", 4),     # #e8a448 glowing cigarette tip / ashtray ember
    "T": ("teal", 3),       # #3c9888 eco green-teal band on disposal bin
    "P": ("pavement", 5),   # #b2aca8 smoking zone slab highlight
    "p": ("pavement", 4),   # #948e98 smoking zone slab body
    "n": ("pavement", 3),   # #767084 slab groove seam
    "q": ("pavement", 2),   # #5a546c shaded tile under partition
    "Y": ("yellow", 4),     # #ecd060 yellow smoking-area boundary line
    "y": ("yellow", 2),     # #aa8024 shaded yellow line
    "x": ("asphalt", 1),    # #2a2838 grounded drop shadow
}

SMOKING_ROWS = [
    "................................",  # 00
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 01 partition top back outline
    "..KSsssssssssssssssssssssssssK..",  # 02 4px 3/4 steel roof rail top (row 1)
    "..KsmsmmmmmmmmmsmmmmmmmmmsmsmK..",  # 03 3/4 top frame seam & post caps (row 2)
    "..KSSSSSSSSSSSSSSSSSSSSSSSSSSK..",  # 04 3/4 steel header bright front lip
    "..KkkkkkkkkkkkkkkkkkkkkkkkkkkK..",  # 05 header underside shadow
    "..KmGggggggfkggggggggfkGggggmK..",  # 06 frosted glass bays (3 panels)
    "..KmgGgggggfkggGgggggfkggGggmK..",  # 07 diagonal glass reflection
    "..KmgbbbbbbbkgggGggggfkgggGgmK..",  # 08 smoking sign top border
    "..KmgbBBBBHbkggggGgggfkggggGmK..",  # 09 blue sign + curling white smoke pixel
    "..KmgbBHHHObkccccccccfkcccccGK..",  # 10 white cigarette + orange tip + frost band
    "..KmgbBBBBBbkgKKKKKKgfkcccccmK..",  # 11 sign + symmetric 6px ashtray ellipse back!
    "..KmgbbbbbbbkKSHsssSKfkgggggmK..",  # 12 ashtray 4px elliptical silver bowl rim
    "..KmcccccccckKSzkkOSKfkcccccmK..",  # 13 dark recessed ash bed + glowing ember dot!
    "..KmcccccccgkKSSSSSSKKSSSSSSKK..",  # 14 ashtray bowl front lip + right bin 3/4 top
    "..KmgggggGggkgKSHadKKSssKKssSK..",  # 15 sleek stainless column + bin disposal hole
    "..KmggggggGgkgKSHadKKSssssssSK..",  # 16 ashtray column + right bin bright front lip
    "..KmcccccccckcKSHadKKTTTTTTTTK..",  # 17 etched frost band + green-teal bin collar
    "..KmggggggggkgKSHadKKSSaaadzkK..",  # 18 brushed stainless column + waste bin body
    "..KmgGggggggkgKSKKdKKSSaaadzkK..",  # 19 side butt-disposal slot on column
    "..KmggGgggggkgKSHadKKSSaaadzkK..",  # 20 stainless sheen
    "..KmffffffffkfKSHadKKSSaaadzkK..",  # 21 lower tinted glass skirt
    "..KkkkkkkkkkkkKSHadKKSSaaadzkK..",  # 22 bottom steel partition rail
    "..KmkqqqqqqqqqKSHadKKSSaaadzkK..",  # 23 paved pad in deep partition shadow
    "..KmkPppnPppnPKSHadKKSSaaadzkK..",  # 24 clean 4x2 grooved pavement slabs
    "..KmkpppnpppnppSHadKKSSaaadzkK..",  # 25 grooved pavement slabs
    "..KKKnnnnnnnnnKSHadKKSSaaadzkKx.",  # 26 horizontal slab mortar seam + post base
    "..xxKPppnPppnKSSaadzkKKKKKKKKKxx",  # 27 heavy 8px elliptical ashtray base + bin base
    "...xKpppnpppnKKKKKKKKxxxxxxxxx..",  # 28 ashtray base rim + cast shadows on pad
    "...xKYYYYYYYYYYYYYYYYYYYYYYYYKxx",  # 29 yellow smoking-zone demarcation strip
    "....KyyyyyyyyyyyyyyyyyyyyyyyyKxx",  # 30 1px front curb edge of smoking zone
    ".....xxxxxxxxxxxxxxxxxxxxxxxxx..",  # 31 grounded shadow
]


# =============================================================================
# 6. jp-inaka-unmanned-veg-stand (32x48, w=2, h=3)
# Rural unmanned vegetable stand (無人販売所):
# - 15px deep 3/4 slanted weathered-cedar plank roof (片流れ) with sun-to-eave pitch
#   shading, wood knots, plank seams, iron nail heads & moss patch
# - Hanging wooden '100円' price plaque under left eave
# - 10px deep 3/4 wooden display counter with woven bamboo baskets of ripe tomatoes,
#   cucumbers, leafy white daikon, glossy purple nasu + green/steel honesty box (料金箱)
# - Open cedar legs + lower slatted shelf with kabocha pumpkin, orange persimmons & crate
# =============================================================================
VEG_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("darkwood", 0),   # #140c14 crisp dark wood outline
    "O": ("wood", 1),       # #33202a top-left dark wood outline
    "C": ("cedar", 6),      # #e6c898 bright sun-lit roof eave & counter lip
    "c": ("cedar", 5),      # #d2ac78 sun-lit upper cedar roof plank
    "m": ("cedar", 4),      # #b88e5c mid cedar roof plank
    "u": ("cedar", 3),      # #9a7048 lower/right weathered cedar plank
    "a": ("cedar", 2),      # #7a543e wood grain knot / deep weathered streak
    "w": ("wood", 3),       # #633f2e plank seam / shaded post
    "d": ("wood", 2),       # #4a2e2c under-eave & under-shelf deep shadow
    "n": ("steel", 2),      # #484a58 iron nail head
    "M": ("moss", 4),       # #98a85e bright moss spot on roof
    "g": ("moss", 2),       # #566432 shaded moss on weathered plank
    # Hanging plaque & honesty coin box
    "E": ("cream", 6),      # #faf3dc bright wooden price sign / coin-box sticker
    "e": ("cream", 4),      # #e4d6a8 warm cream wood tag
    "T": ("coolwhite", 5),  # #eef2f2 galvanized coin-box lid highlight
    "t": ("steel", 5),      # #a8aeb0 galvanized coin-box body
    "q": ("steel", 3),      # #646874 galvanized coin-box right shade
    "Y": ("yellow", 4),     # #ecd060 brass padlock / sweet corn
    # Baskets & fresh summer produce
    "B": ("straw", 4),      # #cabe7c woven bamboo basket highlight
    "b": ("straw", 2),      # #857644 woven bamboo basket weave
    "R": ("red", 4),        # #d86a44 ripe tomato bright red / red coin-box band
    "r": ("red", 2),        # #8e2a30 tomato shade / price stamp
    "H": ("white", 6),      # #fcfaf4 crisp daikon radish / tomato gloss dot
    "h": ("white", 4),      # #e4e0e2 shaded daikon root
    "G": ("foliage", 5),    # #73b83e fresh daikon greens / cucumber highlight
    "f": ("foliage", 3),    # #2f6a36 deep cucumber / kabocha pumpkin rind
    "v": ("foliage", 1),    # #163428 dark pumpkin rib / leafy shadow
    "N": ("navy", 3),       # #3a468c glossy purple eggplant highlight
    "p": ("navy", 1),       # #181c4c deep eggplant body
    "A": ("orange", 4),     # #e8a448 ripe persimmons / carrots
    "o": ("orange", 2),     # #a85420 shaded persimmon/carrot
    "L": ("floorwood", 4),  # #c48a48 warm counter plank top
    "l": ("floorwood", 3),  # #a4662c counter plank grain
    "s": ("asphalt", 1),    # #2a2838 grounded rural shadow
}

VEG_STAND_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..OOOOOOOOOOOOOOOOOOOOOOOOOOOK..",  # 02 slanted plank roof top ridge outline
    ".OCcccnwccccnwccccnwccccnwMGgK..",  # 03 upper ridge batten + iron nails + moss corner
    ".OccccmwcccmnwccmmnwccmmuwgmgK..",  # 04 3/4 cedar roof planks (6 vertical boards)
    ".OcccmcwccmmmwccmmmwccmmuwmmgK..",  # 05 sun-lit upper slope
    ".OccmamwccmmmwccmamwccmmuwmuuK..",  # 06 subtle cedar wood knots ('a')
    ".OcmmmmwccmmmwccmmmwccmuuwuuuK..",  # 07 mid roof slope
    ".OcmmmmwccmmuwccmmuwccmuuwuuuK..",  # 08 mid roof slope
    ".OcmmmuwccmuuwccmuuwccmuuwuauK..",  # 09 wood grain knot on right plank
    ".OcmmuuwccmuuwccmuuwccuuuwuuuK..",  # 10 pitch shading deepening toward eave
    ".OcmuuuwcmuuuwcmuuuwccuuuwuuuK..",  # 11 lower roof slope
    ".OcuauuwcuuuuwcuuuuwcuuuuwuuuK..",  # 12 lower roof slope
    ".OcuuuuwcuuuuwcuuauwcuuuuwuauK..",  # 13 lower roof slope approaching front eave
    ".OcnmmnwcnmmnwcnmmnwcnmmnwmnuK..",  # 14 front eave horizontal batten + nail heads
    ".OCCCCCCCCCCCCCCCCCCCCCCCCCCCK..",  # 15 bright 1px front eave lip (14px deep roof!)
    ".KdddddddddddddddddddddddddddK..",  # 16 deep under-eave shadow
    "...KmdKddOOOOOOOOdddddKdKmuK....",  # 17 front/back cedar posts + hanging sign cord
    "...KcmK.OEEEEEEEEK....KdwKcuK...",  # 18 hanging wooden '100円' sign plaque
    "...KcmK.OErEEeeEeK....KdwKcuK...",  # 19 red stamp mark + price strokes on plaque
    "...KcmK.OEEEEEEEEK...KKKKKKuK...",  # 20 plaque bottom + coin-box back outline
    "...KcmK..KKKKKKKK....KTTTTqKK...",  # 21 coin-box 4px 3/4 galvanized top lid (row 1)
    "...KcmKOOOO..OOOOOOOOKTKKKqKK...",  # 22 basket back rims + dark coin slot in lid!
    "...KcmORHROlOGGHHhGOKKTTTTqKK...",  # 23 tomatoes, daikon & greens + coin-box front lip!
    "...KcObRHRfBGGHHHhNpKKRRRRqKK...",  # 24 glossy tomatoes+cucumber, daikon+eggplant, red band
    "...KcOBfRRfBbBHHhHNpKKEEEYqKK...",  # 25 woven baskets + honesty box sticker & brass lock
    "...KcLlBbBbBLbBppAAbKKtttqqKK...",  # 26 basket bases + carrots + galvanized box lower
    "...KcLLlLLlLLlLbBbBLLKtttqqKK...",  # 27 exposed front strip of 10px 3/4 tabletop
    "...KcLLLLlLLLLlLLLLlLKKKKKKuK...",  # 28 3/4 wooden counter front plank grain
    "...KcCCCCCCCCCCCCCCCCCCCCCCuK...",  # 29 1px bright cedar counter front lip
    "...KcmmmmmmmmmmmmmmmmmmmmmmuK...",  # 30 counter front apron board
    "...KddddddddddddddddddddddddK...",  # 31 under-counter shadow
    "...KcmKdwK............KdwKcuK...",  # 32 four sturdy cedar legs (front + shaded back)
    "...KcmKdwK............KdwKcuK...",  # 33 open timber frame
    "...KcmKdwK..OOOO......KdwKcuK...",  # 34 kabocha pumpkin top on lower shelf
    "...KcmKdwK.OfGfGKOOOOOOdwKcuK...",  # 35 ribbed green kabocha + harvest crate of persimmons
    "...KcmKdwK.OfvAfKOAAoAKdwKcuK...",  # 36 pumpkin + bright orange persimmons in crate!
    "...KcmKLLLLOfvfvKOBBBBKLLKcuK...",  # 37 lower 3/4 slatted storage shelf + woven crate
    "...KcmKllllKffffKKbbbbKllKcuK...",  # 38 pumpkin & crate resting on lower slats
    "...KcmKCCCCCCCCCCCCCCCCCCKcuK...",  # 39 lower shelf front lip
    "...KcmKddddddddddddddddddKcuK...",  # 40 lower shelf shadow
    "...KcmKdwK............KdwKcuK...",  # 41 lower leg posts
    "...KcmKdwK............KdwKcuK...",  # 42 lower leg posts
    "...KcmKKK..............KKKcuKss.",  # 43 back legs grounded
    "...KcmK..................KcuKsss",  # 44 front legs grounded
    "...KKKKssssssssssssssssssKKKKss.",  # 45 crisp grounded contact shadow
    "....ssssssssssssssssssssssssss..",  # 46 rural cast shadow
    "................................",  # 47
]


# =============================================================================
# 7 & 8. jp-prop-vend-pair (64x32) & jp-prop-vend-trio (80x32)
# Explicit hand-authored vending machine & twin-aperture recycling bin pixel grids!
# - Unified crisp dark outline ('K') across all machine roofs so adjacent heights align
#   to the exact pixel!
# - Clean full-width Twin-Hole PET/Can Recycling Bin (no grey left-stripe artifact,
#   crisp 5px 3/4 blue hood + twin dark circular apertures + translucent fill windows)
# =============================================================================
VEND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline
    "k": ("kuro", 1),       # #201e30 dark pickup chute / recessed display frame
    "z": ("kuro", 3),       # #414257 pickup flap acrylic / dark control bezel
    # Red machine ramp
    "H": ("red", 5),        # #ee9a6a bright coral-red roof lip & left highlight
    "R": ("red", 4),        # #d86a44 lit red roof plane
    "M": ("red", 3),        # #b84434 main red cabinet
    "D": ("red", 2),        # #8e2a30 shaded right red bevel
    "S": ("red", 1),        # #641a30 red under-lip shadow
    # Cool-white / sky-blue machine ramp
    "W": ("white", 6),      # #fcfaf4 crisp white specular lip & drink highlight
    "w": ("coolwhite", 5),  # #eef2f2 cool-white 3/4 roof & front cabinet
    "c": ("coolwhite", 4),  # #dde2e8 cool-white roof hatch / mid
    "a": ("coolwhite", 3),  # #c4cad6 shaded white right bevel
    "q": ("coolwhite", 1),  # #8088a0 cool-white under-lip shadow
    "B": ("blue", 4),       # #6c98cc sky-blue graphic stripe / cold-drink bar
    "b": ("blue", 3),       # #4470b0 cobalt blue accent / bottle
    "v": ("blue", 1),       # #1c3068 deep blue shadow
    # Forest-green / warm-cream tea & coffee machine ramp
    "L": ("green", 5),      # #a0dca0 mint-green roof lip highlight
    "G": ("green", 4),      # #68bc74 lit green 3/4 roof plane
    "g": ("green", 3),      # #3c9858 main forest-green tea cabinet
    "f": ("green", 2),      # #247048 shaded green right bevel
    "u": ("green", 1),      # #164838 green under-lip shadow
    "E": ("cream", 5),      # #f2e8c4 warm cream tea-machine stripe / milk tea
    "e": ("cream", 3),      # #cdbd92 shaded cream accent
    # Showcase interior & miniature drink cans/bottles + controls
    "n": ("glass", 1),      # #162a4a dark illuminated showcase back
    "i": ("glass", 6),      # #c4e0e4 showcase ceiling glow / glass sheen
    "Y": ("yellow", 4),     # #ecd060 lemon/corn soup can / coin return glint
    "o": ("orange", 4),     # #e8a448 orange bottle / warm hot-shelf glow
    "P": ("pink", 4),       # #e09aa8 peach tea bottle
    "T": ("teal", 4),       # #6cbca0 green-tea PET bottle / eco bin badge
    "m": ("steel", 5),      # #a8aeb0 brushed steel coin/bill panel
    "d": ("steel", 3),      # #646874 shaded steel trim / levelling foot
    "x": ("asphalt", 1),    # #2a2838 grounded drop shadow
}

VEND_RED_22_ROWS = [
    "KKKKKKKKKKKKKKKKKKKKKK",  # y=01 unified crisp top outline
    "KHRRRRRRRRRRRRRRRRRRMK",  # y=02 6px 3/4 red top face (row 1: back highlight)
    "KRMMDDDDDDDDDDDDDDMMDK",  # y=03 3/4 top face (row 2: service hatch groove)
    "KRMDMMMMMMMMMMMMMMDMDK",  # y=04 3/4 top face (row 3)
    "KRMDMMMMMMMMMMMMMMDMDK",  # y=05 3/4 top face (row 4)
    "KRMMMMMMMMMMMMMMMMMMDK",  # y=06 3/4 top face (row 5)
    "KHHHHHHHHHHHHHHHHHHHRK",  # y=07 3/4 top face (row 6: 1px bright front roof lip!)
    "KSSSSSSSSSSSSSSSSSSSSK",  # y=08 1px under-lip brow shadow
    "KRkkkkkkkkkkkkkkkkkkDK",  # y=09 showcase top frame
    "KRkiiiiiiiiiiiikmmmmDK",  # y=10 glowing display ceiling + steel control header
    "KRknRnWnTnYnPnBkmkLkDK",  # y=11 Shelf 1 bottle tops + green LED price display
    "KRkMRMWMTMYMPMBkmkWmDK",  # y=12 Shelf 1 colorful cans/bottles + bill slot
    "KRkBBBBBBBBRRRRkmYmmDK",  # y=13 blue COLD / red HOT selection button strip
    "KRknTnbnRnWnongkmmmmDK",  # y=14 Shelf 2 bottle caps
    "KRkiTibiRiWioigkmkkkDK",  # y=15 Shelf 2 bottles with glass sheen + coin return
    "KRkBBBBBBBBBBBBkmmmmDK",  # y=16 lower selection button bar
    "KRkkkkkkkkkkkkkkkkkkDK",  # y=17 showcase bottom sill
    "KRMMMMMMMMWWWWWMMMMMDK",  # y=18 red body + sweeping white brand wave (no text)
    "KRMMMMMWWWWWWWWWWMMMDK",  # y=19 white wave graphic across red front
    "KRMMWWWWWWMMMMWWWWMMDK",  # y=20 white wave graphic
    "KRMMMMMMMMMMMMMMMMMMDK",  # y=21 mid red body
    "KRkkkkkkkkkkkkkkkkkkDK",  # y=22 recessed pickup chute top lintel
    "KRkzzzzzzzziizzzzzzkDK",  # y=23 smoke-acrylic pickup flap with specular glint
    "KRkzzzzzzzzzzzzzzzzkDK",  # y=24 deep pickup chute opening
    "KRddddddddddddddddddDK",  # y=25 brushed steel chute bottom sill
    "KRMMMMMMMMMMMMMMMMMMDK",  # y=26 lower red skirt
    "KDDDDDDDDDDDDDDDDDDDSK",  # y=27 bottom cabinet chamfer
    "KKKKKKKKKKKKKKKKKKKKKK",  # y=28 bottom cabinet outline
    ".KddK............KddK.",  # y=29 sturdy corner levelling feet
]

VEND_WHITE_22_ROWS = [
    "KKKKKKKKKKKKKKKKKKKKKK",  # y=01 top back outline
    "KWwwwwwwwwwwwwwwwwwwcK",  # y=02 6px 3/4 cool-white top face (row 1)
    "KwcqqqqqqqqqqqqqqqqcaK",  # y=03 3/4 top face (row 2: service hatch seam)
    "KwqccccccccccccccccqaK",  # y=04 3/4 top face (row 3)
    "KwqccccccccccccccccqaK",  # y=05 3/4 top face (row 4)
    "KwwwwwwwwwwwwwwwwwwwaK",  # y=06 3/4 top face (row 5)
    "KWWWWWWWWWWWWWWWWWWWwK",  # y=07 3/4 top face (row 6: crisp white front lip!)
    "KqqqqqqqqqqqqqqqqqqqqK",  # y=08 1px under-lip brow shadow
    "KwkkkkkkkkkkkkkkkkkkaK",  # y=09 showcase top frame
    "KwkiiiiiiiiiiiikmmmmaK",  # y=10 icy-bright display glow + control header
    "KwknBnbnWnTnPnYkmkLkBK",  # y=11 Shelf 1 sports/water bottles + LED display
    "KwkBBBbBWBTBPBYkmkWmBK",  # y=12 Shelf 1 bottles + bill validator
    "KwkBBBBBBBBBBBBkmYmmBK",  # y=13 all-cold icy blue selection button bar
    "KwknWnBnTnRnYnbkmmmmBK",  # y=14 Shelf 2 mineral water & soda cans
    "KwkiWiBiTiRiYibkmkkkBK",  # y=15 Shelf 2 bottles with glass reflection
    "KwkBBBBBBBBBRRRkmmmmBK",  # y=16 lower cold/hot button bar
    "KwkkkkkkkkkkkkkkkkkkaK",  # y=17 showcase bottom sill
    "KwwwwwwwwBBBBBBwwwwwaK",  # y=18 cool-white body + sky-blue refresh ribbon
    "KwwwwBBBBBBBBBBBBwwwaK",  # y=19 sky-blue ribbon wave
    "KwwBBBBbbwwwwBBBBBBwaK",  # y=20 two-tone cobalt/sky wave
    "KwwwwwwwwwwwwwwwwwwwaK",  # y=21 crisp white lower panel
    "KwkkkkkkkkkkkkkkkkkkaK",  # y=22 recessed pickup chute lintel
    "KwkzzzzzzzziizzzzzzkaK",  # y=23 acrylic pickup flap
    "KwkzzzzzzzzzzzzzzzzkaK",  # y=24 pickup chute interior
    "KwddddddddddddddddddaK",  # y=25 steel chute sill
    "KwwwwwwwwwwwwwwwwwwwaK",  # y=26 lower white skirt
    "KaaaaaaaaaaaaaaaaaaaqK",  # y=27 bottom cabinet chamfer
    "KKKKKKKKKKKKKKKKKKKKKK",  # y=28 bottom outline
    ".KddK............KddK.",  # y=29 corner levelling feet
]

VEND_RED_20_ROWS = [
    "KKKKKKKKKKKKKKKKKKKK",  # y=01
    "KHRRRRRRRRRRRRRRRRMK",  # y=02 6px 3/4 red top face
    "KRMMDDDDDDDDDDDDMMDK",  # y=03
    "KRMDMMMMMMMMMMMMDMDK",  # y=04
    "KRMDMMMMMMMMMMMMDMDK",  # y=05
    "KRMMMMMMMMMMMMMMMMDK",  # y=06
    "KHHHHHHHHHHHHHHHHHRK",  # y=07 bright front lip
    "KSSSSSSSSSSSSSSSSSSK",  # y=08 brow shadow
    "KRkkkkkkkkkkkkkkkkDK",  # y=09
    "KRkiiiiiiiiiikmmmmDK",  # y=10
    "KRknRnWnTnYnBkmkLkDK",  # y=11
    "KRkMRMWMTMYMBkmkWmDK",  # y=12
    "KRkBBBBBBRRRRkmYmmDK",  # y=13
    "KRknTnbnRnWnokmmmmDK",  # y=14
    "KRkiTibiRiWiokmkkkDK",  # y=15
    "KRkBBBBBBBBBBkmmmmDK",  # y=16
    "KRkkkkkkkkkkkkkkkkDK",  # y=17
    "KRMMMMMMWWWWWMMMMMDK",  # y=18
    "KRMMMWWWWWWWWWWMMMDK",  # y=19
    "KRMWWWWWMMMMWWWWMMDK",  # y=20
    "KRMMMMMMMMMMMMMMMMDK",  # y=21
    "KRkkkkkkkkkkkkkkkkDK",  # y=22
    "KRkzzzzzziizzzzzzkDK",  # y=23
    "KRkzzzzzzzzzzzzzzkDK",  # y=24
    "KRddddddddddddddddDK",  # y=25
    "KRMMMMMMMMMMMMMMMMDK",  # y=26
    "KDDDDDDDDDDDDDDDDDSK",  # y=27
    "KKKKKKKKKKKKKKKKKKKK",  # y=28
    ".KddK..........KddK.",  # y=29
]

VEND_WHITE_20_ROWS = [
    "KKKKKKKKKKKKKKKKKKKK",  # y=01
    "KWwwwwwwwwwwwwwwwwcK",  # y=02 6px 3/4 cool-white top face
    "KwcqqqqqqqqqqqqqqcaK",  # y=03
    "KwqccccccccccccccqaK",  # y=04
    "KwqccccccccccccccqaK",  # y=05
    "KwwwwwwwwwwwwwwwwwaK",  # y=06
    "KWWWWWWWWWWWWWWWWWwK",  # y=07 bright white front lip
    "KqqqqqqqqqqqqqqqqqqK",  # y=08 brow shadow
    "KwkkkkkkkkkkkkkkkkaK",  # y=09
    "KwkiiiiiiiiiikmmmmaK",  # y=10
    "KwknBnbnWnTnPkmkLkBK",  # y=11
    "KwkBBBbBWBTBPkmkWmBK",  # y=12
    "KwkBBBBBBBBBBkmYmmBK",  # y=13
    "KwknWnBnTnRnYkmmmmBK",  # y=14
    "KwkiWiBiTiRiYkmkkkBK",  # y=15
    "KwkBBBBBBBRRRkmmmmBK",  # y=16
    "KwkkkkkkkkkkkkkkkkaK",  # y=17
    "KwwwwwwBBBBBBwwwwwaK",  # y=18
    "KwwwBBBBBBBBBBBBwwaK",  # y=19
    "KwwBBBBbbwwwBBBBBwaK",  # y=20
    "KwwwwwwwwwwwwwwwwwaK",  # y=21
    "KwkkkkkkkkkkkkkkkkaK",  # y=22
    "KwkzzzzzziizzzzzzkaK",  # y=23
    "KwkzzzzzzzzzzzzzzkaK",  # y=24
    "KwddddddddddddddddaK",  # y=25
    "KwwwwwwwwwwwwwwwwwaK",  # y=26
    "KaaaaaaaaaaaaaaaaaqK",  # y=27
    "KKKKKKKKKKKKKKKKKKKK",  # y=28
    ".KddK..........KddK.",  # y=29
]

VEND_GREEN_20_ROWS = [
    "KKKKKKKKKKKKKKKKKKKK",  # y=01
    "KLGGGGGGGGGGGGGGGGgK",  # y=02 6px 3/4 forest-green tea machine top face
    "KGgffffffffffffffgfK",  # y=03 service hatch groove
    "KGfggggggggggggggffK",  # y=04
    "KGfggggggggggggggffK",  # y=05
    "KGggggggggggggggggfK",  # y=06
    "KLLLLLLLLLLLLLLLLLGK",  # y=07 1px bright mint-green front lip
    "KuuuuuuuuuuuuuuuuuuK",  # y=08 brow shadow
    "KgkkkkkkkkkkkkkkkkfK",  # y=09
    "KgkiiiiiiiiiikmmmmfK",  # y=10
    "KgknTnGnEnonRkmkLkfK",  # y=11 green tea PETs + warm canned coffee
    "KgkgTgGgEgoMRkmkWmfK",  # y=12 bottles + hot coffee cans
    "KgkBBBBBRRRRRkmYmmfK",  # y=13 half cold (blue) / half hot (red) shelves!
    "KgknGnTnEnYnRkmmmmfK",  # y=14 matcha, oolong, milk-tea & boss coffee cans
    "KgkiGiTiEiYiRkmkkkfK",  # y=15 glass reflection across tea bottles
    "KgkBBBBBRRRRRkmmmmfK",  # y=16 lower cold/hot button strip
    "KgkkkkkkkkkkkkkkkkfK",  # y=17
    "KggggEEEEEggggggggfK",  # y=18 warm cream Japanese tea stripe motif
    "KggEEEEEEEEEELggggfK",  # y=19 cream & leaf-green accent band
    "KggggEEeeeeLLLLgggfK",  # y=20 layered leaf band
    "KgggggggggggggggggfK",  # y=21
    "KgkkkkkkkkkkkkkkkkfK",  # y=22 recessed pickup chute
    "KgkzzzzzziizzzzzzkfK",  # y=23 acrylic pickup flap
    "KgkzzzzzzzzzzzzzzkfK",  # y=24
    "KgddddddddddddddddfK",  # y=25
    "KgggggggggggggggggfK",  # y=26
    "KfffffffffffffffffuK",  # y=27
    "KKKKKKKKKKKKKKKKKKKK",  # y=28
    ".KddK..........KddK.",  # y=29
]

RECYCLE_BIN_15_ROWS = [
    "KKKKKKKKKKKKKKK",  # y=09 bin hood back outline
    "KbBBBBBBBBBBBbK",  # y=10 5px 3/4 blue hood top (1px subtle left contact shade)
    "KbbbbbbbbbbbbvK",  # y=11 3/4 hood top
    "KbBbbbbbbbbbBvK",  # y=12 3/4 hood top mold line
    "KbBBBBBBBBBBBbK",  # y=13 3/4 hood front shoulder
    "KBWWWWWWWWWWWBK",  # y=14 bright white/blue hood front lip
    "KbWWWWwbWWWWwbK",  # y=15 twin white circular collar rings
    "KbWKKKwbWKKKwbK",  # y=16 twin dark round PET/can insertion holes!
    "KbWKKKwbWKKKwbK",  # y=17 twin dark round insertion holes!
    "KbaaaawbaaaawbK",  # y=18 collar lower bevel
    "KcwwwwwwwwwwwaK",  # y=19 crisp cool-white lower recycling cabinet
    "KcwTTTwwwTTTwaK",  # y=20 twin green-teal eco recycling badges
    "KcwkbBwwwkMRwaK",  # y=21 vertical translucent fill-level windows (cans inside)
    "KcwkTTwwwkYYwaK",  # y=22 colorful recycled PET bottles visible inside
    "KcwkWWwwwkbBwaK",  # y=23 fill window lower
    "KcwwwwwwwwwwwaK",  # y=24 clean lower cabinet
    "KcBBBBBBBBBBBaK",  # y=25 blue base stripe
    "KcaaaaaaaaaaaqK",  # y=26 bottom bevel
    "KKKKKKKKKKKKKKK",  # y=27 bin bottom outline
    ".KddK.....KddK.",  # y=28 bin feet
]


def build_vend_pair(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    px = img.load()
    sh = ramps["asphalt"][1]
    for x in range(3, 63):
        px[x, 30] = sh
    for y in range(11, 30):
        px[61, y] = sh
        if y >= 27:
            px[62, y] = sh
    stamp_grid(px, 2, 1, VEND_RED_22_ROWS, VEND_LEGEND, ramps)
    stamp_grid(px, 24, 1, VEND_WHITE_22_ROWS, VEND_LEGEND, ramps)
    stamp_grid(px, 46, 9, RECYCLE_BIN_15_ROWS, VEND_LEGEND, ramps)
    return img


def build_vend_trio(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (80, 32), (0, 0, 0, 0))
    px = img.load()
    sh = ramps["asphalt"][1]
    for x in range(3, 79):
        px[x, 30] = sh
    for y in range(11, 30):
        px[77, y] = sh
        if y >= 27:
            px[78, y] = sh
    stamp_grid(px, 2, 1, VEND_RED_20_ROWS, VEND_LEGEND, ramps)
    stamp_grid(px, 22, 1, VEND_WHITE_20_ROWS, VEND_LEGEND, ramps)
    stamp_grid(px, 42, 1, VEND_GREEN_20_ROWS, VEND_LEGEND, ramps)
    stamp_grid(px, 62, 9, RECYCLE_BIN_15_ROWS, VEND_LEGEND, ramps)
    return img


# =============================================================================
# 9. jp-prop-chozuya (96x64, w=6, h=4)
# Traditional Shinto Shrine Water Ablution Pavilion (手水舎 / 오미즈야):
# - Strictly orthographic parallel-sided 3/4 Hongawara (本瓦葺き) silver-grey tiled roof
#   (ZERO 1-point trapezoid flare! Vertical parallel bargeboards xl=6, xr=89 from ridge
#   down to eave, ornate Onigawara finials with golden crests, 17px-deep 3/4 tile courses,
#   weathered moss flecks, round Nokimarugawara eave medallions & exposed cedar rafters!)
# - Hinoki cypress tie-beams, golden Rokusuyo hardware, twisted Shimenawa straw rope
#   with 4 crisp white zigzag Shide (紙垂) sacred paper streamers
# - 4 chamfered Hinoki pillars (2 recessed back + 2 foreground with black/bronze Nemaki
#   collars on carved granite foundation pads)
# - Natural irregular flagstone & cobblestone apron + wet pebble drainage channel
# - Carved 3/4 granite Chozubachi trough with shimmering turquoise water, bamboo Kakei
#   water spout pouring sparkling water into ripples, twin bamboo bars & 4 wooden ladles!
# =============================================================================
def build_chozuya(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    W, H = 96, 64
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    K = ramps["kuro"][0]
    k1 = ramps["kuro"][1]
    k2 = ramps["kuro"][2]
    sh = ramps["asphalt"][1]

    st = ramps["stone"]
    fl = ramps["flagstone"]
    pv = ramps["pavement"]
    ms = ramps["moss"]

    # --- 1. Stepped Cut-Granite & Irregular Flagstone Apron Base (y=47..62, x=8..87) ---
    for x in range(10, 91):
        px[x, 62] = sh
    for y in range(50, 62):
        px[88, y] = sh
        px[89, y] = sh

    for y in range(47, 62):
        for x in range(8, 88):
            if y == 47 or y == 61 or x == 8 or x == 87:
                px[x, y] = K
            elif y == 60:
                px[x, y] = st[1] if x > 68 else st[2]
            elif y == 59:
                px[x, y] = st[5] if x < 70 else st[4]  # bright 1px granite front curb lip
            elif y == 48 or x in (9, 10, 85, 86):
                px[x, y] = st[6] if (x + y) % 11 != 0 and x < 55 else st[5]
            else:
                # Varied ashlar flagstone courses (staggered stone widths 6px / 4px)
                row_band = (y - 49) // 3
                period = 6 if row_band % 2 == 0 else 5
                lx = (x - 11 + row_band * 3) % period
                if lx == 0 or (y - 49) % 3 == 0:
                    px[x, y] = fl[1]
                elif lx == 1 and (y - 49) % 3 == 1:
                    px[x, y] = fl[5] if (x + row_band) % 2 == 0 else pv[5]
                else:
                    px[x, y] = fl[3] if (x // period + row_band) % 2 == 0 else pv[3]

    # Sunken wet pebble drainage basin (洗い場水切り, x=25..70, y=54..58)
    for y in range(54, 59):
        for x in range(25, 71):
            if y == 54 or y == 58 or x == 25 or x == 70:
                px[x, y] = fl[1]
            else:
                v = (x * 7 + y * 13) % 7
                if v == 0:
                    px[x, y] = ramps["glass"][4]
                elif v in (1, 2):
                    px[x, y] = pv[2]
                else:
                    px[x, y] = pv[1]

    # --- 2. Recessed Back Hinoki Pillars (x=21..25 and x=70..74, y=28..51) ---
    cd = ramps["cedar"]
    wd = ramps["wood"]
    for px0 in (21, 70):
        for dx in range(-1, 6):
            px[px0 + dx, 50] = st[4]
            px[px0 + dx, 51] = st[2]
        for y in range(28, 50):
            px[px0, y] = K
            px[px0 + 1, y] = cd[4] if y > 31 else wd[2]
            px[px0 + 2, y] = cd[3] if y > 31 else wd[2]
            px[px0 + 3, y] = wd[2]
            px[px0 + 4, y] = K
        for y in range(47, 50):
            px[px0 + 1, y] = k2
            px[px0 + 2, y] = k1
            px[px0 + 3, y] = K

    # --- 3. Centerpiece Carved Granite Water Trough (手水鉢, x=27..68, y=38..55) ---
    gl = ramps["glass"]
    tl = ramps["teal"]
    wh = ramps["white"]

    for y in range(41, 57):
        px[69, y] = pv[1]
        px[70, y] = pv[1]

    for y in range(38, 48):
        for x in range(27, 69):
            if y == 38 or y == 47 or x == 27 or x == 68:
                px[x, y] = K
            elif y == 39:
                px[x, y] = st[6] if x < 52 else st[5]
            elif y == 46:
                px[x, y] = st[6] if x < 56 else st[5]
            elif x in (28, 29):
                px[x, y] = st[6] if x == 28 else st[4]
            elif x in (66, 67):
                px[x, y] = st[4] if x == 66 else st[3]
            elif y == 40:
                px[x, y] = tl[1] if 30 <= x <= 65 else st[3]
            else:
                dist = abs(x - 48) + abs(y - 43) * 2
                if dist in (2, 3):
                    px[x, y] = wh[6]
                elif dist in (5, 6, 9):
                    px[x, y] = gl[6]
                elif (x + y * 2) % 7 == 0:
                    px[x, y] = gl[5]
                elif y >= 44:
                    px[x, y] = tl[3]
                else:
                    px[x, y] = gl[3]

    for y in range(48, 56):
        for x in range(27, 69):
            if y == 55 or x == 27 or x == 68:
                px[x, y] = K
            elif x == 28:
                px[x, y] = st[5]
            elif x == 67:
                px[x, y] = st[1]
            elif y == 48:
                px[x, y] = st[2]
            elif y == 54:
                px[x, y] = st[1]
            else:
                in_panel = (31 <= x <= 40 or 43 <= x <= 52 or 55 <= x <= 64) and (50 <= y <= 53)
                if in_panel:
                    if y == 50 or x in (31, 43, 55):
                        px[x, y] = st[2]
                    elif y == 53 or x in (40, 52, 64):
                        px[x, y] = st[4]
                    else:
                        px[x, y] = st[3]
                else:
                    px[x, y] = st[4] if x < 52 else st[3]

    for mx, my, mi in [
        (28, 53, 3), (29, 53, 4), (28, 54, 2), (29, 54, 3), (30, 54, 3),
        (65, 53, 3), (66, 53, 2), (64, 54, 3), (65, 54, 2), (66, 54, 1),
        (46, 54, 2), (47, 54, 3),
    ]:
        px[mx, my] = ms[mi]

    fo = ramps["foliage"]
    for x in range(29, 67):
        node = (x % 9 == 0)
        px[x, 42] = ms[5] if node else fo[5]
        px[x, 44] = ms[4] if node else fo[4]

    for y in range(32, 40):
        px[47, y] = K
        px[48, y] = fo[5] if y != 35 else ms[5]
        px[49, y] = fo[3] if y != 35 else ms[3]
        px[50, y] = K
    for y in range(35, 39):
        px[47, y] = ms[5]
        px[48, y] = fo[4]
    for y in range(38, 44):
        px[47, y] = wh[6] if y % 2 == 0 else gl[6]
        px[48, y] = gl[6] if y % 2 == 0 else gl[5]

    for lx in (33, 40, 54, 61):
        px[lx, 41] = cd[6]
        px[lx + 1, 41] = cd[5]
        px[lx + 2, 41] = cd[4]
        px[lx, 42] = cd[5]
        px[lx + 1, 42] = wd[1]
        px[lx + 2, 42] = cd[3]
        px[lx, 43] = cd[6]
        px[lx + 1, 43] = cd[5]
        px[lx + 2, 43] = wd[2]
        for hy in range(44, 50):
            px[lx + 1, hy] = cd[6] if hy < 48 else cd[4]
            if hy == 48:
                px[lx + 2, hy] = st[2]

    # --- 4. Foreground Hinoki Cypress Pillars (x=12..17 and x=78..83, y=26..60) ---
    for px0 in (12, 78):
        for dx in range(-1, 7):
            px[px0 + dx, 57] = K
            px[px0 + dx, 58] = st[6] if dx < 4 else st[4]
            px[px0 + dx, 59] = st[3] if dx < 4 else st[1]
            px[px0 + dx, 60] = K
        for y in range(26, 57):
            px[px0, y] = K
            if y < 29:
                px[px0 + 1, y] = wd[2]
                px[px0 + 2, y] = wd[2]
                px[px0 + 3, y] = wd[1]
                px[px0 + 4, y] = wd[1]
            elif y >= 53:
                px[px0 + 1, y] = ramps["kuro"][5] if y == 53 else k2
                px[px0 + 2, y] = ramps["yellow"][4] if y == 54 else k2
                px[px0 + 3, y] = k1
                px[px0 + 4, y] = K
            else:
                px[px0 + 1, y] = cd[6] if y % 11 != 0 else cd[5]
                px[px0 + 2, y] = cd[5]
                px[px0 + 3, y] = cd[4]
                px[px0 + 4, y] = wd[3]
            px[px0 + 5, y] = K

    # --- 5. Exposed Cedar Rafter Tails (垂木), Tie-Beam & Shimenawa + Shide (y=25..33) ---
    for x in range(8, 88):
        # Exposed eave rafter tails directly under roof tiles at y=25..26!
        rafter = ((x - 10) % 4 == 0)
        px[x, 25] = cd[4] if rafter else K
        if 12 <= x <= 83:
            px[x, 26] = cd[5] if rafter else wd[2]
            px[x, 27] = cd[5] if x < 55 else cd[4]
            px[x, 28] = cd[3] if x < 55 else wd[3]
            px[x, 29] = K

    yl = ramps["yellow"]
    for gx in (15, 47, 48, 80):
        px[gx, 27] = yl[5]
        px[gx, 28] = yl[3]

    sw = ramps["straw"]
    for x in range(18, 78):
        twist = (x // 2) % 2
        px[x, 29] = sw[4] if twist == 0 else sw[2]
        if (x % 4) in (1, 2):
            px[x, 30] = sw[3]

    cw = ramps["coolwhite"]
    for sx in (26, 38, 57, 69):
        px[sx, 30] = wh[6]
        px[sx + 1, 30] = cw[4]
        px[sx - 1, 31] = wh[6]
        px[sx, 31] = wh[6]
        px[sx, 32] = wh[6]
        px[sx + 1, 32] = cw[5]
        px[sx - 1, 33] = cw[4]
        px[sx, 33] = wh[6]

    # --- 6. Strictly Orthographic Parallel-Sided 3/4 Hongawara Kawara Roof (y=1..24, x=6..89) ---
    ib = ramps["ibushi"]
    kw = ramps["kawara"]

    xl, xr = 6, 89  # pure parallel vertical bargeboard edges (ZERO trapezoid!)
    for y in range(7, 24):
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px[x, y] = K
                continue
            # Hinoki/ibushi gable bargeboard trim on outer 2px edges (x=7..8, x=87..88)
            if x in (xl + 1, xl + 2):
                px[x, y] = ib[6] if x == xl + 1 else kw[2]
                continue
            if x in (xr - 2, xr - 1):
                px[x, y] = kw[2] if x == xr - 2 else ib[3]
                continue
            # Hongawara vertical tile ribs every 4px across x=9..86
            phase = (x - 10) % 4
            sun_bias = 1 if x < 46 else (0 if x < 68 else -1)
            course_line = (y in (10, 14, 18, 21))
            if phase == 0:
                idx = min(7, max(3, 6 + sun_bias - (1 if course_line else 0)))
                px[x, y] = ib[idx]
            elif phase == 1:
                px[x, y] = kw[1] if course_line else kw[2]
            else:
                base_idx = 4 if not course_line else 2
                idx = min(6, max(1, base_idx + sun_bias))
                px[x, y] = kw[idx]

    for mx, my in [(66, 10), (67, 10), (70, 14), (71, 14), (23, 18), (74, 18), (75, 19)]:
        px[mx, my] = ms[3] if mx < 72 else ms[2]

    # Eave row (軒先, y=24, x=5..90): 1px decorative eave end-cap overhang with round medallions
    px[5, 23] = K
    px[90, 23] = K
    px[5, 24] = K
    px[90, 24] = K
    for x in range(6, 90):
        phase = (x - 10) % 4
        if phase == 0:
            px[x, 24] = ib[7] if x < 60 else ib[6]
        elif phase == 1:
            px[x, 24] = kw[2]
        else:
            px[x, 24] = kw[0]

    # Stacked Main Ridge (大棟, y=2..6, x=9..86) + Ornate Onigawara Finials (x=5..9 & 86..90)
    for x in range(9, 87):
        px[x, 2] = K
        px[x, 3] = ib[7] if x < 58 else ib[6]
        px[x, 4] = kw[3]
        px[x, 5] = ib[5] if x < 58 else ib[4]
        px[x, 6] = kw[1]

    oni_stamp = [
        ".KKK.",
        "KSSsK",
        "KSYsK",
        "KSssK",
        "KsssK",
        "KdddK",
        ".KKK.",
    ]
    oni_leg = {
        "K": ("kuro", 0),
        "S": ("ibushi", 7),
        "s": ("ibushi", 5),
        "d": ("kawara", 2),
        "Y": ("yellow", 4),
    }
    stamp_grid(px, 5, 1, oni_stamp, oni_leg, ramps)
    stamp_grid(px, 86, 1, oni_stamp, oni_leg, ramps)

    return img


# =============================================================================
# 10. jp-inaka-single-car-train (128x48, w=8, h=3)
# JNR KiHa 40 Single-Car Double-Cab Diesel Railcar (キハ40 国鉄一般色 ツートン):
# - Barrel-vaulted 12px-deep 3/4 grey roof plane (y=3..14) with AU75 AC pod,
#   elevated water tank, 4 Garland ventilators, soot-weathered exhaust stack & antennas
# - Cream No.4 + Vermilion No.4 JNR two-tone livery, twin cab-brow headlamps,
#   crew doors, TWO bi-folding passenger doors (折戸), frosted toilet window +
#   5 clear two-tier passenger windows with blue plush box seats, sabo & louvers
# - Round 6x6 flanged steel wheelsets in twin DT22 bogies + DMF15HSA underfloor engine
# =============================================================================
def build_kiha40_train(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    W, H = 128, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    K = ramps["kuro"][0]
    k1 = ramps["kuro"][1]
    k2 = ramps["kuro"][2]
    st = ramps["steel"]
    ib = ramps["ibushi"]
    cw = ramps["coolwhite"]
    wh = ramps["white"]
    cr = ramps["cream"]
    rd = ramps["red"]
    gl = ramps["glass"]
    yl = ramps["yellow"]
    bl = ramps["blue"]
    sh = ramps["asphalt"][1]

    # --- 1. Grounded Contact Shadow directly under wheels & underframe (y=45..46) ---
    for x in range(6, 122):
        px[x, 46] = sh
    for x in range(14, 38):
        px[x, 45] = sh
    for x in range(90, 114):
        px[x, 45] = sh

    # --- 2. Underframe Equipment, Couplers, Snowplows & DT22 Bogies (y=38..45) ---
    for side in ("left", "right"):
        if side == "left":
            for x in range(1, 5):
                px[x, 38] = K
                px[x, 39] = st[4] if x < 3 else st[3]
                px[x, 40] = st[1]
                px[x, 41] = K
            for y in range(38, 44):
                x_front = 4 + (y - 38) // 2
                for x in range(x_front, 10):
                    px[x, y] = K if (x == x_front or y == 43) else (st[2] if y < 41 else k1)
        else:
            for x in range(123, 127):
                px[x, 38] = K
                px[x, 39] = st[3]
                px[x, 40] = st[1]
                px[x, 41] = K
            for y in range(38, 44):
                x_front = 123 - (y - 38) // 2
                for x in range(118, x_front + 1):
                    px[x, y] = K if (x == x_front or y == 43) else (st[1] if y < 41 else k1)

    # Twin DT22 Bogies with true circular 6x6 flanged steel wheels & central coil springs!
    bogie_rows = [
        "KKKKKKKKKKKKKKKKKKKKKKKKKK",  # y=38 under-chassis shadow
        "..KKKKKK..KKKKKK..KKKKKK..",  # y=39 top of circular wheel tires & bolster mount
        ".KsWWWWsKKSmmmmSKKsWWWWsK.",  # y=40 cast-steel side frame + upper wheel flange
        "KsWsmmsWsKmKSSKmKsWsmmsWsK",  # y=41 circular wheel disc + helical coil spring!
        "KdWsHHsWdKmKssKmKdWsHHsWdK",  # y=42 shiny axle journal cap + bolster spring!
        ".KsWWWWsK.KKKKKK.KsWWWWsK.",  # y=43 curved lower steel wheel flange!
        "..KKKKKK..........KKKKKK..",  # y=44 rounded wheel tread bottom contact!
    ]
    bogie_leg = {
        "K": ("kuro", 0),
        "H": ("white", 6),
        "W": ("steel", 6),
        "S": ("steel", 5),
        "s": ("steel", 4),
        "m": ("steel", 2),
        "d": ("steel", 1),
    }
    stamp_grid(px, 13, 38, bogie_rows, bogie_leg, ramps)
    stamp_grid(px, 89, 38, bogie_rows, bogie_leg, ramps)

    # Center Underfloor DMF15HSA Horizontal Diesel Engine, Fuel Tank & Air Reservoirs
    for x in range(40, 88):
        px[x, 38] = K
    for y in range(39, 44):
        for x in range(41, 52):
            if y == 43 or x in (41, 51):
                px[x, y] = K
            elif y == 39:
                px[x, y] = st[3]
            else:
                px[x, y] = st[2] if x not in (44, 48) else k1
    for y in range(39, 44):
        for x in range(53, 71):
            if y == 43 or x in (53, 70):
                px[x, y] = K
            elif x < 62:
                px[x, y] = st[5] if (x + y) % 2 == 0 and y < 42 else st[3]
            else:
                px[x, y] = k2 if x % 2 == 0 else st[4]
    for y in range(39, 43):
        for x in range(72, 87):
            if y == 42 or x in (72, 79, 86):
                px[x, y] = K
            elif y == 40 and x in (74, 75, 81, 82):
                px[x, y] = cw[4]
            else:
                px[x, y] = st[3] if y == 39 else st[2]

    # --- 3. Main Carbody Silhouette: Vaulted 3/4 Roof (y=3..14) + Two-Tone Body (y=15..37) ---
    for y in range(3, 38):
        if y == 3:
            xl, xr = 6, 121
        elif y in (4, 5):
            xl, xr = 5, 122
        elif y in (6, 7, 37):
            xl, xr = 4, 123
        else:
            xl, xr = 3, 124

        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 3 or y == 37:
                px[x, y] = K
                continue

            # A) Vaulted 3/4 Insulated Grey Roof Plane (y=4..14, 12px total roof!)
            if 4 <= y <= 14:
                seam = (x in (26, 48, 78, 104))
                soot = (93 <= x <= 104 and 5 <= y <= 11)
                if soot and (x + y) % 2 == 0:
                    px[x, y] = ib[3]
                elif y in (4, 5):
                    px[x, y] = cw[4] if not seam else st[4]
                elif y in (6, 7, 8, 9):
                    grain = ((x * 5 + y * 3) % 9 == 0)
                    px[x, y] = ib[4] if (seam or grain) else st[5]
                elif y in (10, 11, 12):
                    px[x, y] = ib[4] if seam else ib[5]
                elif y == 13:
                    px[x, y] = st[5] if seam else st[6]
                else:  # y == 14: crisp 1px bright roof front shoulder lip!
                    px[x, y] = cw[5]

            # B) Vermilion Roof Brow / Rain Gutter (雨樋, y=15)
            elif y == 15:
                px[x, y] = rd[4] if x < 95 else rd[3]

            # C) JNR Cream No.4 Upper Window Band (y=16..27)
            elif 16 <= y <= 27:
                if y == 16:
                    px[x, y] = cr[6]
                elif y <= 25:
                    px[x, y] = cr[5] if x < 108 else cr[4]
                else:
                    px[x, y] = cr[4] if y == 26 else cr[3]

            # D) JNR Vermilion No.4 Lower Waist-to-Skirt Band (y=28..36)
            else:
                if y == 28:
                    px[x, y] = rd[5] if x < 90 else rd[4]
                elif y <= 34:
                    px[x, y] = rd[3] if x < 110 else rd[2]
                elif y == 35:
                    px[x, y] = rd[2]
                else:
                    px[x, y] = rd[1]

    # --- 4. Roof Equipment sitting in 3D relief ON the 3/4 Roof Plane ---
    au75_rows = [
        ".KKKKKKKKKKKKKKKKKKKKKK.",  # y=01
        "KWWWWWWWWWWWWWWWWWWWWWWK",  # y=02
        "KWccKKKKccwwwwccKKKKccwK",  # y=03
        "KWcKkkkkKcwwwwcKkkkkKcwK",  # y=04
        "KWcKksskkcwwwwckksskkcwK",  # y=05
        "KWcKkkkkKcwwwwcKkkkkKcwK",  # y=06
        "KWccKKKKccwwwwccKKKKccwK",  # y=07
        "KWWWWWWWWWWWWWWWWWWWWWWK",  # y=08
        "KsmsmsmsmsmsmsmsmsmsmsdK",  # y=09
        "KKKKKKKKKKKKKKKKKKKKKKKK",  # y=10
        "..ddddddddddddddddddddddd",  # y=11
    ]
    au75_leg = {
        "K": ("kuro", 0),
        "k": ("kuro", 1),
        "W": ("white", 6),
        "w": ("coolwhite", 5),
        "c": ("coolwhite", 4),
        "s": ("steel", 5),
        "m": ("steel", 3),
        "d": ("steel", 2),
    }
    stamp_grid(px, 52, 1, au75_rows, au75_leg, ramps)

    wtank_rows = [
        ".KKKKKKKKKKKK.",  # y=02
        "KWWWWWWWWWWWWK",  # y=03
        "KWccccccssccwK",  # y=04
        "KWccccccssccwK",  # y=05
        "KWccccccccccwK",  # y=06
        "KWWWWWWWWWWWWK",  # y=07
        "KsssssssssssmK",  # y=08
        "KKKKKKKKKKKKKK",  # y=09
        "..ddddddddddddd",  # y=10
    ]
    stamp_grid(px, 18, 2, wtank_rows, au75_leg, ramps)

    vent_rows = [
        "KKKKKK",  # y=04
        "KWccwK",  # y=05
        "KWWWWK",  # y=06
        "KsmmmK",  # y=07
        "KKKKKK",  # y=08
        ".ddddd",  # y=09
    ]
    for vx in (35, 43, 79, 87):
        stamp_grid(px, vx, 4, vent_rows, au75_leg, ramps)

    exh_rows = [
        ".KKKKK.",  # y=03
        "KssKKsK",  # y=04
        "KsKkkKK",  # y=05
        "KsssssK",  # y=06
        "KmmmmmK",  # y=07
        "KKKKKKK",  # y=08
        ".kkkkkk",  # y=09
    ]
    stamp_grid(px, 96, 3, exh_rows, au75_leg, ramps)

    for ax in (10, 115):
        px[ax, 2] = K
        px[ax, 3] = wh[6]
        px[ax, 4] = st[4]
        px[ax + 1, 4] = st[2]

    # --- 5. Double-Cab Headlamps, Windshields, Crew Doors, Folding Doors & Windows ---
    for hx in (4, 121):
        px[hx, 14] = st[5]
        px[hx + 1, 14] = wh[6]
        px[hx + 2, 14] = yl[5]
        px[hx, 15] = st[4]
        px[hx + 1, 15] = yl[5]
        px[hx + 2, 15] = rd[4]

    for wx0 in (4, 121):
        for y in range(18, 25):
            for dx in range(3):
                if y in (18, 24):
                    px[wx0 + dx, y] = st[3]
                else:
                    px[wx0 + dx, y] = gl[6] if (dx == 1 and y in (19, 20)) else gl[2]
        px[wx0 + 1, 32] = st[6]
        px[wx0 + 2, 32] = rd[5]
        px[wx0 + 1, 33] = rd[2]

    for cx0 in (8, 114):
        for y in range(17, 37):
            px[cx0, y] = cr[2] if y < 28 else rd[1]
            px[cx0 + 5, y] = cr[2] if y < 28 else rd[1]
        for y in range(19, 25):
            for dx in range(1, 5):
                if y in (19, 24):
                    px[cx0 + dx, y] = st[4]
                else:
                    px[cx0 + dx, y] = gl[5] if (dx == 2 and y == 20) else gl[1]
        for y in range(26, 35):
            px[cx0 + 4, y] = cw[5]
        for dx in range(1, 5):
            px[cx0 + dx, 36] = st[5]

    for dx0 in (16, 102):
        for x in range(dx0, dx0 + 10):
            px[x, 17] = cr[2]
            px[x, 35] = st[5]
            px[x, 36] = k1
        for y in range(18, 35):
            px[dx0, y] = cr[2] if y < 28 else rd[1]
            px[dx0 + 9, y] = cr[3] if y < 28 else rd[2]
            px[dx0 + 4, y] = k1
            px[dx0 + 5, y] = cr[3] if y < 28 else rd[2]
        for leaf_x in (dx0 + 1, dx0 + 6):
            for y in range(19, 27):
                for wx in range(leaf_x, leaf_x + 3):
                    if y in (19, 26):
                        px[wx, y] = st[4]
                    else:
                        sheen = (wx == leaf_x + 1 and y in (20, 21))
                        px[wx, y] = gl[6] if sheen else gl[1]

    for y in range(18, 26):
        for x in range(28, 35):
            if y in (18, 25) or x in (28, 34):
                px[x, y] = st[4]
            elif y == 20:
                px[x, y] = st[5]
            else:
                px[x, y] = cw[5] if (x + y) % 3 == 0 else cw[4]

    for wx0 in [37, 50, 63, 76, 89]:
        for y in range(18, 26):
            for dx in range(11):
                x = wx0 + dx
                if y in (18, 25) or dx in (0, 10):
                    px[x, y] = st[5] if (y == 18 or dx == 0) else st[3]
                elif y == 21:
                    px[x, y] = st[5]
                elif y in (23, 24) and dx in (2, 3, 7, 8):
                    px[x, y] = wh[6] if y == 23 else bl[3]
                else:
                    sheen = (dx + y - wx0) in (21, 22)
                    px[x, y] = gl[6] if sheen else (gl[2] if y < 21 else gl[0])

    # --- 6. Sabo Plaque, Number Dots & Cooling Louvers on Vermilion Skirt ---
    for x in range(65, 72):
        px[x, 29] = wh[6]
        px[x, 30] = bl[3] if x in (66, 68, 70) else wh[6]
        px[x, 31] = st[3]

    for x in (52, 54, 55, 57, 59, 60):
        px[x, 32] = cr[6]

    for y in range(30, 35):
        for x in range(40, 48):
            if x in (40, 47):
                px[x, y] = rd[2]
            else:
                px[x, y] = k1 if y % 2 == 1 else rd[4]

    return img


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "jp-prop-cat-wood": lambda: render_grid(
            CAT_WOOD_ROWS, CAT_WOOD_LEGEND, ramps, (16, 16), "jp-prop-cat-wood"
        ),
        "jp-prop-post-box": lambda: render_grid(
            POST_BOX_ROWS, POST_BOX_LEGEND, ramps, (16, 32), "jp-prop-post-box"
        ),
        "jp-inaka-wooden-pole-transformer": lambda: render_grid(
            WOOD_POLE_ROWS, WOOD_POLE_LEGEND, ramps, (16, 48), "jp-inaka-wooden-pole-transformer"
        ),
        "jp-prop-catenary-pole": lambda: render_grid(
            CATENARY_ROWS, CATENARY_LEGEND, ramps, (16, 48), "jp-prop-catenary-pole"
        ),
        "jp-prop-smoking-area": lambda: render_grid(
            SMOKING_ROWS, SMOKING_LEGEND, ramps, (32, 32), "jp-prop-smoking-area"
        ),
        "jp-inaka-unmanned-veg-stand": lambda: render_grid(
            VEG_STAND_ROWS, VEG_STAND_LEGEND, ramps, (32, 48), "jp-inaka-unmanned-veg-stand"
        ),
        "jp-prop-vend-pair": lambda: build_vend_pair(ramps),
        "jp-prop-vend-trio": lambda: build_vend_trio(ramps),
        "jp-prop-chozuya": lambda: build_chozuya(ramps),
        "jp-inaka-single-car-train": lambda: build_kiha40_train(ramps),
    }

    for item in spec["items"]:
        sid = item["id"]
        ew, eh = item["w"] * 16, item["h"] * 16
        img = builders[sid]()
        if img.size != (ew, eh):
            raise AssertionError(f"{sid}: size {img.size} != expected {(ew, eh)}")
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, "PNG")
        print(f"Wrote {out_path.name} ({ew}x{eh})")


if __name__ == "__main__":
    main()
