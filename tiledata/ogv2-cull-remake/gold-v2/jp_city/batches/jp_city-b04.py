#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b04 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is hand-authored via explicit pixel grids (zero box34/framed_rect templates),
following Form-Class Physical-Depth 3/4 orthographic perspective, top-left specular lighting,
rich stocked konbini/supermarket merchandise details, diagonal glass reflections, and grounded shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = (HERE / "../../../../..").resolve()
SPEC_PATH = HERE / "jp_city-b04.json"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for hx in hexes:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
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
            raise ValueError(f"{sprite_id} row {y}: expected width {w}, got {len(row)} ({row!r})")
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
# 1. jp-in-cs-shaft-hole (32x48, w=2, h=3)
# Construction-site open 2x2 elevator shaft pit surrounded by yellow-and-black
# diagonal-striped single-pipe (tankan) safety barricades & galvanized clamps:
# - North guardrail (y=2..12): 2 horizontal 45-deg diagonal hazard-striped pipes
#   + 3 galvanized steel posts bolted to raw concrete slab rim.
# - Deep 3/4 shaft pit (x=4..27, y=14..42): North inner concrete shaft wall
#   descending from lit formwork concrete -> shaded tie-rod courses -> pitch-dark
#   abyss, featuring TWO vertical machined-steel T-section elevator guide rails
#   (x=8..9, x=22..23) with wall anchor brackets and THREE taut hoist wire cables
#   continuing visibly behind the open South foreground barricade!
# - Side orthographic hazard rails (x=2..3, x=28..29) & South foreground hazard
#   guardrail (y=33..43) with red/white "立入禁止/!" danger placard clipped center!
# =============================================================================
SHAFT_HOLE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & bottomless shaft abyss
    "k": ("kuro", 1),       # #201e30 dark hazard stripe & deep shaft fade
    "I": ("ink", 0),        # #1a1226 deep abyss shadow nuance
    "S": ("asphalt", 0),    # #1c1a2c outer ground shadow & lower shaft wall
    "a": ("asphalt", 1),    # #2a2838 deep fading concrete shaft course
    "b": ("asphalt", 2),    # #3a3848 lower-mid concrete shaft course
    # Concrete floor slab rim & North inner shaft wall
    "C": ("concrete", 6),   # #e6e2d0 bright top-left chipped concrete edge
    "c": ("concrete", 5),   # #cdc8ba lit raw concrete floor curb
    "m": ("concrete", 4),   # #b0aaa6 mid-light concrete slab top
    "p": ("concrete", 3),   # #908a94 upper inner North shaft wall concrete
    "q": ("concrete", 2),   # #706a80 mid inner North shaft wall concrete
    "v": ("pavement", 2),   # #5a546c mid-lower shaft wall & formwork seam
    "u": ("pavement", 1),   # #403a56 dark concrete tie-rod hole / seam
    # Galvanized steel pipe posts, clamps, T-guide rails & hoist wires
    "M": ("steel", 6),      # #cdd2d0 bright steel pipe cap / clamp glint
    "s": ("steel", 5),      # #a8aeb0 lit elevator T-guide rail flange
    "g": ("steel", 4),      # #848a92 mid steel guide rail / taut wire top
    "d": ("steel", 3),      # #646874 shaded steel rail / wire mid
    "z": ("steel", 2),      # #484a58 deep fading steel rail / bracket
    "t": ("steel", 1),      # #30303f abyss-fading guide rail & cable tail
    # Diagonal yellow-and-black hazard single-pipe rails
    "Y": ("yellow", 5),     # #f8eca0 bright specular yellow pipe top
    "y": ("yellow", 4),     # #ecd060 vibrant hazard yellow pipe
    "n": ("yellow", 3),     # #d4ac38 shaded yellow pipe underside
    # Warning placard on South foreground guardrail
    "W": ("white", 6),      # #fcfaf4 crisp white danger sign board
    "w": ("coolwhite", 4),  # #dde2e8 shaded sign board bottom
    "R": ("red", 4),        # #d86a44 bright red danger header / exclamation mark
}

SHAFT_HOLE_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..KK...........KK...........KK..",  # 02 3 North vertical pipe post caps
    ".KMMK.........KMMK.........KMMK.",  # 03 gleaming galvanized steel pipe caps
    ".KMsKKKKKKKKKKKMsKKKKKKKKKKKMsK.",  # 04 top pipe upper outline + clamps
    ".KMMYYkkYYkkYYKMMKYYkkYYkkYYMMK.",  # 05 North top pipe (45-deg diagonal stripes!)
    ".KgdkknnkknnkKKgdkknnkknnkKKgdK.",  # 06 1px shifted underside -> diagonal hazard look!
    "..KMK..........KMK..........KMK.",  # 07 open gap between top & mid rail
    "..KgK..........KgK..........KgK.",  # 08 vertical galvanized steel posts
    ".KMMKKKKKKKKKKKMMKKKKKKKKKKKMMK.",  # 09 mid pipe upper outline + clamps
    ".KMsyykkyykkyyKMskykkyykkyyKMsK.",  # 10 North middle hazard pipe
    ".KgdkknnkknnkkKgdkknnkknnkkngdK.",  # 11 diagonal-shifted mid pipe underside
    ".KmzKcccccccccKmzKcccccccccKzmK.",  # 12 steel post baseplates bolted on North concrete lip
    "KCzzmmmmmmmmmmCzzmmmmmmmmmmzzmcK",  # 13 jagged raw concrete slab rim around shaft opening
    "KCmKKKKKKKKKKKKKKKKKKKKKKKKKKmcK",  # 14 sharp concrete drop-off edge into shaft!
    "KYyKppppgsgppppgpdpgppppgsgppKyK",  # 15 North inner wall: T-rails (gs) + 3 cables (g,d,g)!
    "KkkKpupppspppupdpgpdppuppsppuKkK",  # 16 formwork tie-rod dimples (u) + gleaming T-rails
    "KYyKpppzsszppppgpdpgpppzsszppKyK",  # 17 horizontal steel rail-mounting wall brackets (zssz)!
    "KkkKvvvvgsvvvvvdpdvdvvvvgsvvvKkK",  # 18 horizontal concrete formwork joint seam
    "KYyKqqqqgsqqqqqdptpdqqqqgsqqqKyK",  # 19 mid concrete course descending into shadow
    "KkkKquqqgsqqquqdpzpdquqqgsqquKkK",  # 20 tie-rod holes + taut vertical hoist wires
    "KYyKqqqzdszqqqqdzpzdqqqzdszqqKyK",  # 21 2nd set of steel guide-rail wall brackets
    "KkkKuuuuuduuuuuztutzuuuuuduuuKkK",  # 22 deeper formwork joint seam
    "KYyKvvvvzdvvvvvztptzvvvvzdvvvKyK",  # 23 lower-mid shaded shaft wall
    "KkkKvvuvzdvvuvvztktzvvuvzdvvuKkK",  # 24 tie-rod dimples fading into gloom
    "KYyKbbbbzdbbbbbtkpktbbbbzdbbbKyK",  # 25 deep asphalt-toned shaft wall
    "KkkKbuubtzbuubbtkIktbuubtzbuuKkK",  # 26 guide rails & cables dimming into abyss
    "KYyKaaaatztaaaatkKktaaaatztaaKyK",  # 27 3rd faint bracket set deep in the shaft
    "KkkKaaaaazaaaaakkKkkaaaaazaaaKkK",  # 28 deep gloom
    "KYyKSSSSStSSSSSkKKKkSSSSStSSSKyK",  # 29 near-black abyss + faint steel rail glints (t)
    "KkkKSSSSStSSSSSkKKKkSSSSStSSSKkK",  # 30 abyss depth
    "KYyKIIIIItIIIIIKKKKKIIIIItIIIKyK",  # 31 pitch-dark shaft void
    "KkkKIIIIIkIIIIIKKKKKIIIIIkIIIKkK",  # 32 pitch-dark shaft void
    "KMMKKKKKKKKKKKKKKKKKKKKKKKKKKMMK",  # 33 South foreground top pipe + corner clamps!
    "KMMYYkkYYkkYYKKKKKKYYkkYYkkYYMMK",  # 34 South top diagonal hazard rail + sign clips
    "KgdkknnkknnkkKRRRRKkknnkknnkkgdK",  # 35 diagonal underside + red danger sign header!
    "KgKIIIIItIIIIKRWWRKIIIIItIIIIKgK",  # 36 guide rails (t) visible behind open South rail!
    "KdKIIIIkIIIIIKRYYRKIIIIIkIIIIddK",  # 37 danger placard with yellow/red warning mark!
    "KMMKKKKKKKKKKKwwwwKKKKKKKKKKKMMK",  # 38 South middle pipe upper outline + sign bottom
    "KMsyykkyykkyykKKKKkyykkyykkyyMsK",  # 39 South middle diagonal hazard rail
    "KgdkknnkknnkknkkkkkknnkknnkKngdK",  # 40 diagonal-shifted mid rail underside
    "KgKKKKKKKKtKKKKtKtKKKKtKKKKKKgdK",  # 41 dark shaft drop-off gap visible under mid rail!
    "KMzKmmmmmmmmmmmmmmmmmmmmmmmmKzMK",  # 42 corner steel baseplates bolted to South concrete curb!
    "KCzzcccccccccccccccccccccccczzqK",  # 43 flush 2px raw concrete floor rim around pit
    "KmmmmmmmmmmmmmmmmmmmmmmmmmmmmquK",  # 44 concrete slab bevel edge
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 45 crisp grounded outer slab outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 46 subtle floor contact shadow
    "................................",  # 47
]


# =============================================================================
# 2. jp-in-cv-cooler (16x32, w=1, h=2)
# Wall-lining konbini glass-door beverage chiller (tiles seamlessly L-R across
# x=0..15 along North walls!):
# - 5px 3/4 steel roof plane (y=1..5) with recessed condenser vent bar
# - 3px glowing konbini mint/green/white drink fascia band (y=6..8) + eave shadow
# - Tall silver-framed glass door (y=10..26) with vertical chrome pull handle
#   (x=13, y=15..20), continuous 45-deg diagonal glass specular sheen, and
#   4 stocked shelves of colorful Japanese PET teas, blue sport drinks, red colas,
#   canned coffees & 2L bottles!
# - Dark lower compressor grille with 2 horizontal louver slots & green LED.
# =============================================================================
COOLER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp top/bottom outline & louver slot
    "k": ("kuro", 1),       # #201e30 side mullion seam (seamless L-R pairing)
    "N": ("navy", 0),       # #0e1030 deep chilled fridge interior shadow
    "n": ("glass", 1),      # #162a4a chilled dark blue glass interior
    # Cabinet roof, door frame & chrome handle
    "W": ("white", 6),      # #fcfaf4 bright LED fascia, milk carton & handle glint
    "w": ("coolwhite", 5),  # #eef2f2 bright cool-white roof lip & shelf price rail
    "c": ("coolwhite", 4),  # #dde2e8 3/4 cooler roof surface & aluminum door stile
    "a": ("coolwhite", 3),  # #c4cad6 mid cool-white roof & right stile
    "s": ("steel", 5),      # #a8aeb0 silver door trim & handle body
    "m": ("steel", 3),      # #646874 top condenser vent & lower grille slat
    "d": ("steel", 2),      # #484a58 recessed vent duct & door gasket
    "z": ("steel", 1),      # #30303f dark compressor kickplate body
    # Glass specular & Konbini header fascia
    "G": ("glass", 6),      # #c4e0e4 diagonal glass door specular highlight
    "g": ("glass", 4),      # #5490a8 soft glass reflection & 2L water bottle
    "T": ("teal", 4),       # #6cbca0 bright konbini beverage header teal-green
    "t": ("green", 4),      # #68bc74 lit green tea bottle & fascia accent
    "e": ("green", 3),      # #3c9858 rich green tea PET body / power LED
    # Stocked PET bottles, cans & cartons
    "O": ("orange", 4),     # #e8a448 orange bottle cap & hot/vitamin drink
    "B": ("blue", 4),       # #4470b0 Pocari / mineral water blue PET label
    "b": ("blue", 5),       # #6c98cc light blue sport drink highlight
    "R": ("red", 4),        # #d86a44 red cola bottle / berry drink
    "r": ("red", 3),        # #b84434 deep red cola body
    "Y": ("yellow", 4),     # #ecd060 lemon vitamin bottle / gold coffee can
    "y": ("yellow", 3),     # #d4ac38 shaded lemon bottle / gold coffee can
    "P": ("pink", 4),       # #e09aa8 peach tea bottle
    "p": ("pink", 3),       # #c47088 shaded peach tea bottle
    "F": ("floorwood", 3),  # #a4662c amber oolong / barley tea PET bottle
    "C": ("cedar", 5),      # #d2ac78 cafe-au-lait canned coffee
}

COOLER_ROWS = [
    "KKKKKKKKKKKKKKKK",  # 00 top back outline
    "kcccccccccccccak",  # 01 3/4 chiller roof back edge (y=1..5 = 5px roof!)
    "kcddddmmmmddddak",  # 02 recessed top condenser duct seam
    "kcccccccccaaaaak",  # 03 flat 3/4 steel roof mid plane
    "kcccccccccaaaaak",  # 04 flat 3/4 steel roof front zone
    "kwwwwwwwwwwwwwck",  # 05 crisp 3/4 roof front overhang lip
    "kTTTTTTTTTTTTTTk",  # 06 glowing konbini drink fascia top catchlight
    "ktWWtBWWWWOWWttk",  # 07 backlit white fascia with colorful drink icon dots!
    "kteeeeeeeeeeeetk",  # 08 konbini green header bottom band
    "kNNNNNNNNNNNNNNk",  # 09 1px deep overhang shadow under header canopy
    "kcssssssssssssak",  # 10 upper brushed-aluminum glass door frame
    "kcOkGkYkBkWnNnak",  # 11 Shelf 1 caps + diagonal glass glint start (G at x=4)!
    "kcttGbGFnWWnNnak",  # 12 Green tea, diagonal glint (G at x=4..5), Oolong, Milk!
    "kceebGGFnWWnNnak",  # 13 diagonal glass sheen (GG) sweeping across chilled bottles!
    "kcwwwwwwwwwwwwak",  # 14 crisp white Shelf 1 price rail
    "kcnWnOnGgNnNnsWk",  # 15 Shelf 2 caps + diagonal sheen continuing (Gg) + handle (W)!
    "kcRrNYyNGpNTnsWk",  # 16 Red cola, CC Lemon, diagonal glint, Peach, Teal + handle!
    "kcrrNYYNPPGTnsWk",  # 17 vibrant chilled bottles + gleaming vertical chrome handle
    "kcwwwwwwwwwwwwWk",  # 18 Shelf 2 price rail + handle continuing cleanly
    "kcNnNnNnNnNGnsWk",  # 19 Shelf 3 canned coffee tops + upper right glint + handle
    "kcYYNbbNCCNRGsWk",  # 20 Gold Boss can, Blue can, Cafe-au-lait, Red coffee + handle
    "kcyyNBBnCCnrrsak",  # 21 compact canned coffee row
    "kcwwwwwwwwwwwwak",  # 22 Shelf 3 price rail
    "kcOnWnOnBnNnNnak",  # 23 Shelf 4 tall 2L bottle caps
    "kceegGgFFBBnNnak",  # 24 Tall 2L green tea, water (gGg), mugicha (FF), sport PET!
    "kceegggFFBBngGak",  # 25 2L bottle lower bodies + bottom glass corner glint
    "kcddddddddddddak",  # 26 lower aluminum door frame & dark rubber gasket
    "kzzzzzzzzzzzzzzk",  # 27 dark steel compressor kickplate top
    "kzKKKKKKKKKKKKzk",  # 28 upper compressor ventilation louver slot
    "kzeKmmmmmmmmmmzk",  # 29 glowing green power LED (e) + steel grille louver
    "kzKKKKKKKKKKKKzk",  # 30 lower ventilation louver slot
    "KKKKKKKKKKKKKKKK",  # 31 grounded bottom outline
]


# =============================================================================
# 3. jp-in-cv-gondola-end (16x32, w=1, h=2)
# Freestanding 1x1 konbini aisle-end promotional display rack (x=1..14):
# - Unmistakable 4px 3/4 cream-white steel top plane (y=2..6) with top-left
#   specular lip (zero striped ambiguity!)
# - Bold 3px crimson/vermilion "特売/SALE" header banner (y=7..9) with crisp
#   yellow & white promotional price badges!
# - 3 lively stacked promotional merchandise tiers (pyramid-stacked cup ramen,
#   crinkly puffed chip bags of varied heights, and bulk multipack cartons)
#   with hanging yellow SALE tags & grounded bottom-right cast shadow!
# =============================================================================
GONDOLA_END_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & floor shadow
    "k": ("kuro", 1),       # #201e30 deep shelf cavity shadow & plinth
    "S": ("asphalt", 0),    # #1c1a2c soft floor cast shadow tail
    # Cream-white gondola steel structure
    "W": ("white", 6),      # #fcfaf4 crisp white cup noodle / SALE text / price tag
    "w": ("coolwhite", 5),  # #eef2f2 bright gondola top lip & shelf rail
    "c": ("coolwhite", 4),  # #dde2e8 3/4 gondola top surface
    "a": ("coolwhite", 3),  # #c4cad6 shaded gondola top & right upright
    "d": ("steel", 3),      # #646874 top rear seam & gondola base trim
    "z": ("steel", 1),      # #30303f dark recessed base kickplate
    # Red SALE fascia & red packaging
    "R": ("red", 5),        # #ee9a6a bright red fascia top catchlight
    "r": ("red", 4),        # #d86a44 vibrant red SALE banner & snack box
    "e": ("red", 3),        # #b84434 mid crimson SALE fascia & carton
    # Colorful stocked promotional merchandise
    "Y": ("yellow", 5),     # #f8eca0 bright yellow SALE burst & chip highlight
    "y": ("yellow", 4),     # #ecd060 golden chip bag & sale price tag
    "m": ("yellow", 3),     # #d4ac38 shaded yellow carton
    "O": ("orange", 4),     # #e8a448 orange consomme chip bag
    "o": ("orange", 3),     # #d07a2c rich orange snack box
    "G": ("green", 4),      # #68bc74 nori-salt green chip bag / tea box
    "g": ("green", 3),      # #3c9858 shaded green carton
    "B": ("blue", 4),       # #4470b0 blue cookie / soda multipack
    "b": ("blue", 5),       # #6c98cc light blue package highlight
    "C": ("cream", 5),      # #f2e8c4 warm biscuit carton label
}

GONDOLA_END_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKKK..",  # 02 chamfered top back outline (x=2..13)
    ".KcaaaaaaaaaaaK.",  # 03 3/4 gondola endcap top plane back (y=3..6 = 4px top!)
    ".KccddddddcccaK.",  # 04 top pegboard mounting groove on 3/4 top surface
    ".KcccccccccaaaK.",  # 05 clean flat 3/4 cream-steel top plane
    ".KWWWWwwwwwwwcK.",  # 06 gleaming 1px overhanging 3/4 front top lip!
    ".KRRRRrrrrrrreK.",  # 07 Bold Red SALE Banner top catchlight!
    ".KrYWYWrWWrYYeK.",  # 08 crisp yellow/white "特売 / SALE" pixel banner!
    ".KeeeeeeeeeeenK"[:15] + ".",  # placeholder -> explicit 16-char string below!
    ".KckWrWkkGGkkaK.",  # 10 Tier 1: staggered pyramid top cup ramen & matcha box!
    ".KcWrWWkGGWkYaK.",  # 11 stacked cup noodle tubs & golden curry pack
    ".KcrWrrkgggkyaK.",  # 12 rich red/green/gold package bands
    ".KcwwwYYwwwWWaK.",  # 13 Tier 1 cream shelf rail + bright yellow SALE tag!
    ".KkkkkkkkkkkkkK.",  # 14 overhang shadow under Tier 1 shelf
    ".KcOYkkYYkbBkaK.",  # 15 Tier 2: varied-height crinkly chip bags (organic tops!)
    ".KcOOkYYykBBGaK.",  # 16 orange consomme, golden butter, blue salt & nori chips!
    ".KcookymmkBBgaK.",  # 17 puffed chip bag bellies with dark gaps
    ".KcwwWWwwwYYwaK.",  # 18 Tier 2 cream shelf rail + white & yellow SALE tags!
    ".KkkkkkkkkkkkkK.",  # 19 overhang shadow under Tier 2 shelf
    ".KckrrkkmmkGGaK.",  # 20 Tier 3: stacked bulk multipack cartons in deep base bin
    ".KcrrrkmmmkGGaK.",  # 21 vibrant red, amber & green promotional cartons
    ".KcrWekyCmkGWaK.",  # 22 crisp white/cream brand labels on cartons
    ".KceeekmmmkggaK.",  # 23 lower carton bodies
    ".KceeekBBBkggaK.",  # 24 heavy bottom carton layer
    ".KcwwwwYYwwwwaK.",  # 25 sturdy lower bin retaining rail + yellow price tag
    ".KccccccccccaaK.",  # 26 cream steel lower apron
    ".KddddddddddddK.",  # 27 steel bumper trim
    ".KzzzzzzzzzzzzK.",  # 28 dark recessed base plinth
    ".KKKKKKKKKKKKKKS",  # 29 grounded bottom outline + right shadow start
    "..KKKKKKKKKKKKKS",  # 30 crisp floor cast shadow
    "................",  # 31
]
GONDOLA_END_ROWS[9] = ".KkkkkkkkkkkkkK."


# =============================================================================
# 4. jp-in-cv-register (16x32, w=1, h=2)
# Modern Japanese Konbini POS Register Counter (middle of counter line, x=0..15
# lower counter body for seamless counter rows):
# - Dual-screen customer-facing LCD POS monitor (x=2..10, y=2..8) showing white/cyan
#   itemized screen, glowing green total bar & yellow Pay button!
# - Contactless IC-card / smartphone QR tap terminal (x=11..14, y=4..9) with
#   glowing cyan-blue tap ring + curling white paper receipt!
# - Automatic coin/bill changer drawer (y=9..13) with green ready LED & lock.
# - 5px 3/4 white melamine countertop (y=14..18) with blue customer coin tray
#   (left) & handheld yellow/dark barcode scanner cradle (right)!
# - Iconic Konbini tri-color brand ribbon (orange + white + green + blue) across
#   shaded paneled counter body + dark recessed toe-kick!
# =============================================================================
CV_REGISTER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & cash feed slots
    "k": ("kuro", 1),       # #201e30 sleek dark POS LCD bezel & toe-kick
    "q": ("kuro", 3),       # #414257 slim 3/4 top edge of modern POS LCD bezel
    # Backlit POS customer screen & IC tap reader
    "W": ("white", 6),      # #fcfaf4 bright receipt paper, bullnose highlight & UI
    "w": ("white", 5),      # #f2eeea lit melamine countertop surface
    "c": ("coolwhite", 4),  # #dde2e8 POS housing & counter front panel
    "a": ("coolwhite", 3),  # #c4cad6 shaded counter panel & right bevel
    "p": ("coolwhite", 2),  # #a4acbe panel seam & bullnose underside
    "u": ("coolwhite", 1),  # #8088a0 subtle counter panel shadow groove
    "G": ("glass", 6),      # #c4e0e4 glowing LCD screen & IC tap pad highlight
    "g": ("glass", 4),      # #5490a8 LCD screen UI rows
    "E": ("green", 5),      # #a0dca0 glowing green total bar & ready LED
    "e": ("green", 3),      # #3c9858 konbini green brand ribbon stripe
    "B": ("blue", 5),       # #6c98cc glowing IC reader pad & blue coin tray rim
    "b": ("blue", 4),       # #4470b0 blue coin tray well & konbini blue stripe
    "O": ("orange", 4),     # #e8a448 konbini orange brand ribbon stripe
    "Y": ("yellow", 4),     # #ecd060 yellow touch button & handheld scanner accent
    "M": ("steel", 6),      # #cdd2d0 chrome drawer keylock glint
    "s": ("steel", 3),      # #646874 cash slot & metal trim
    "z": ("steel", 1),      # #30303f dark recessed plinth & under-counter shadow
}

CV_REGISTER_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKK.....",  # 02 top outline of customer-facing POS LCD screen (x=2..10)
    "..KqqqqqqqK.....",  # 03 slim 3/4 top bezel of flat LCD monitor (Class B!)
    "..KkWWWWgkKKKK..",  # 04 bright customer display + IC card reader top (x=10..13)
    "..KkWggWgkKBBkK.",  # 05 itemized text rows + tilted blue IC/QR tap pad (BB)!
    "..KkEEEEYkKbGkK.",  # 06 glowing green total bar + yellow button + cyan tap LED!
    "..KkkkkkkkKWWkK.",  # 07 lower LCD bezel + crisp white receipt curling out (WW)!
    "..KcccskccKWWaK.",  # 08 monitor neck on 3/4 POS cash-changer top + receipt!
    ".KcccckkkkcccaK.",  # 09 3/4 top surface of automatic coin/bill changer housing
    ".KwwwwccccccccK.",  # 10 crisp 3/4 front knuckle edge of POS cash drawer
    ".KcEcssKsKKMcaK.",  # 11 green ready LED (E), coin/bill slots & chrome lock (M)
    ".KcaaaaaaaaaapK.",  # 12 lower cash drawer bevel
    "KKKKKKKKKKKKKKKK",  # 13 POS unit resting on full-width 16px konbini counter!
    "kwzzzzzzzzzzzzak",  # 14 dark contact shadow of POS on 3/4 white countertop
    "kwBBbwccccccYkak",  # 15 3/4 countertop: blue coin tray (BBb) + barcode gun (Yk)!
    "kwbbbwwwwwwwkkck",  # 16 coin tray front + scanner grip on clean melamine top
    "kWWWWWWWWWWWWWwk",  # 17 gleaming overhanging counter bullnose front edge!
    "kpppppppppppppuk",  # 18 counter bullnose lower thickness
    "kzzzzzzzzzzzzzzk",  # 19 1px deep overhang shadow under countertop
    "kOOOOOOOOOOOOOOk",  # 20 Konbini signature brand stripe 1: vibrant orange!
    "kWWWWWWWWWWWWWWk",  # 21 Konbini brand stripe separator: crisp white!
    "keeeeeeeeeeeeeek",  # 22 Konbini signature brand stripe 2: emerald green!
    "kbbbbbbbbbbbbbbk",  # 23 Konbini signature brand stripe 3: cobalt blue!
    "kpppppppppppppuk",  # 24 subtle shadow crease below ribbon band
    "kccccpccccpcccak",  # 25 clean laminated cool-white counter front panels
    "kccccpccccpcccak",  # 26 modular vertical panel grooves
    "kccccpccccpcccak",  # 27 clean counter front
    "kaaaapaaaapaaauk",  # 28 lower panel bevel
    "kzzzzzzzzzzzzzzk",  # 29 recessed dark charcoal toe-kick plinth
    "kKKKKKKKKKKKKKKk",  # 30 grounded base plinth seam
    "KKKKKKKKKKKKKKKK",  # 31 grounded bottom outline
]


# =============================================================================
# 5. jp-in-cv-trash (16x32, w=1, h=2)
# 3-Compartment Konbini Recycling Bin (x=1..14):
# - 3 exact 4px-wide sculpted sorting stations side-by-side:
#   Left (x=2..5): Blue (PET Bottles) with round drop hole
#   Center (x=6..9): Green (Cans) with twin/oval drop slot
#   Right (x=10..13): Orange (General/Burnable) with deeper rectangular flap slot
# - Low backboard header (y=4..7) + 7px deep 3/4 beveled sorting lids (y=8..14)
# - Clean off-white commercial steel cabinet doors (y=16..28) with matching
#   color-coded recycling stickers & recessed bag-door pulls + grounded shadow!
# =============================================================================
CV_TRASH_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, dark drop holes & floor shadow
    "k": ("kuro", 1),       # #201e30 lid overhang shadow & recessed plinth
    "S": ("asphalt", 0),    # #1c1a2c soft floor shadow edge
    # Cool-white commercial steel cabinet body
    "W": ("white", 6),      # #fcfaf4 crisp white pictogram icons & top highlight
    "w": ("coolwhite", 5),  # #eef2f2 bright backboard rim & cabinet highlight
    "c": ("coolwhite", 4),  # #dde2e8 clean off-white cabinet door front
    "a": ("coolwhite", 3),  # #c4cad6 mid-shaded right door & door seams
    "p": ("coolwhite", 2),  # #a4acbe vertical compartment divider groove
    "d": ("steel", 3),      # #646874 recessed pull handle & base trim
    "z": ("steel", 1),      # #30303f dark steel kickplate
    # Left compartment: Blue (PET bottles)
    "B": ("blue", 5),       # #6c98cc bright blue lid highlight
    "b": ("blue", 4),       # #4470b0 mid blue PET lid & sticker
    "u": ("blue", 3),       # #2c4c90 shaded blue lid rim
    # Center compartment: Green (Cans)
    "G": ("green", 5),      # #a0dca0 bright green lid highlight
    "g": ("green", 4),      # #68bc74 mid green Can lid & sticker
    "e": ("green", 3),      # #3c9858 shaded green lid rim
    # Right compartment: Orange (General trash)
    "O": ("orange", 5),     # #f6cc7c bright orange lid highlight
    "o": ("orange", 4),     # #e8a448 mid orange General lid & sticker
    "r": ("orange", 3),     # #d07a2c shaded orange lid rim
}

CV_TRASH_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..KKKKKKKKKKKK..",  # 04 low sorting backboard top outline (x=2..13)
    ".KWWWWwwwwwwwwK.",  # 05 bright cool-white backboard top bevel (x=1..14)
    ".KwbWbpgWgpoWoK.",  # 06 3 color-coded sorting header tabs on backboard!
    ".KpuuupeeepoorK.",  # 07 recessed seam where backboard meets 3/4 lids
    ".KBBbbGGggOOooK.",  # 08 3/4 lid back plane (each lid sculpted L-bright -> R-mid!)
    ".KBbbuGggeOoorK.",  # 09 3/4 lid upper slope (y=8..14 = 7px deep 3/4 lid!)
    ".KbKKugKKeeKKrK.",  # 10 distinct dark drop holes (PET circle, Can slot, Flap)!
    ".KbKKugKKeeKKrK.",  # 11 pitch-dark sorting drop openings inside each lid!
    ".KBbbuGggeOKKrK.",  # 12 Orange general-trash slot is 1px deeper rectangular flap!
    ".KbbbuGggeOoorK.",  # 13 lower 3/4 lid apron before front lip
    ".KBBBBGGGGOOOoK.",  # 14 crisp 1px front lip catchlight across all 3 lids!
    ".KkkkkkkkkkkkkK.",  # 15 1px overhang shadow under sorting lids
    ".KcccpcccapaaaK.",  # 16 3-door steel cabinet upper frame (seams + right shading)
    ".KcbbpcggpcoraK.",  # 17 color-coded front recycling decal headers
    ".KcbWpcgWpcoWaK.",  # 18 crisp white PET / Can / Trash icons on front stickers!
    ".KcuupceepcrraK.",  # 19 sticker lower edges
    ".KcccpcccapaaaK.",  # 20 clean white steel doors with subtle L->R volume
    ".KcddpcddpcddaK.",  # 21 recessed horizontal bag-door pull handles
    ".KcccpcccapaaaK.",  # 22 lower cabinet door panels
    ".KcccpcccapaaaK.",  # 23 lower cabinet door panels
    ".KcccpcccapaaaK.",  # 24 lower cabinet door panels
    ".KcccpcccapaaaK.",  # 25 lower cabinet door panels
    ".KaaapaaapppppK.",  # 26 lower cabinet bevel
    ".KddddddddddddK.",  # 27 steel base trim
    ".KzzzzzzzzzzzzK.",  # 28 recessed dark steel plinth
    ".KKKKKKKKKKKKKKS",  # 29 grounded bottom outline
    "..KKKKKKKKKKKKKS",  # 30 crisp floor cast shadow
    "................",  # 31
]


# =============================================================================
# 6. jp-in-cv-gondola-v (16x48, w=1, h=3)
# North-South Oriented Vertical Double-Sided Aisle Gondola (x=1..14, y=4..47):
# - Long 3/4 Top Plane (y=4..25, 22px long!):
#   - Cream-white/silver central pegboard spine cap running ALL the way N-S
#     (x=7..8, y=5..24) right into the South endcap header!
#   - Colorful striped merchandise tops peeking along BOTH West (x=2..6) and
#     East (x=9..13) flanks of the top plane!
# - South End Front Elevation (y=26..45, 20px tall!):
#   - Crisp South endcap header POP strip (red/yellow, y=26..28) + 3 stocked
#     endcap shelves packed with colorful snacks & bottles + price tag rails!
# =============================================================================
GONDOLA_V_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & floor shadow
    "k": ("kuro", 1),       # #201e30 deep shelf cavity shadow & plinth
    "S": ("asphalt", 0),    # #1c1a2c soft floor cast shadow edge
    # Gondola cream-white & steel frame
    "W": ("white", 6),      # #fcfaf4 bright spine highlight, cup lid & price tag
    "w": ("coolwhite", 5),  # #eef2f2 cream-white canopy & shelf price rail
    "c": ("coolwhite", 4),  # #dde2e8 3/4 canopy top & left upright
    "a": ("coolwhite", 3),  # #c4cad6 shaded right canopy & right upright
    "s": ("steel", 4),      # #848a92 central double-sided spine seam
    "d": ("steel", 3),      # #646874 shelf divider & lower trim
    "z": ("steel", 1),      # #30303f recessed dark steel kickplate
    # Vibrant merchandise along left/right flanks & South endcap shelves
    "R": ("red", 4),        # #d86a44 bright red Pocky / POP header / cola
    "r": ("red", 3),        # #b84434 deep red snack carton
    "Y": ("yellow", 5),     # #f8eca0 bright yellow SALE tag & chip highlight
    "y": ("yellow", 4),     # #ecd060 golden snack box / curry pack
    "O": ("orange", 4),     # #e8a448 orange chip bag
    "o": ("orange", 3),     # #d07a2c shaded orange carton
    "G": ("green", 4),      # #68bc74 green tea / nori snack box
    "g": ("green", 3),      # #3c9858 deep green bottle / carton
    "B": ("blue", 4),       # #4470b0 blue biscuit / sport drink pack
    "b": ("blue", 5),       # #6c98cc light blue box top
    "P": ("pink", 4),       # #e09aa8 strawberry snack box
    "T": ("teal", 4),       # #6cbca0 mint / chilled drink carton
    "C": ("cream", 5),      # #f2e8c4 warm cracker box
}

GONDOLA_V_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "..KKKKKKKKKKKK..",  # 04 chamfered North end top outline (x=2..13)
    ".KcRRRcwsaTTTaK.",  # 05 3/4 top start: red boxes West | spine (ws) | teal East!
    ".KcrrrcwsaTTTaK.",  # 06 striped product tops peeking along both sides of spine!
    ".KcYYYcwsaPPPaK.",  # 07 yellow snack tops West | spine | pink strawberry East!
    ".KcyyycwsaCCCaK.",  # 08 golden curry boxes West | spine | cream boxes East
    ".KcGGGcwsabBBaK.",  # 09 green matcha boxes West | spine | blue boxes East!
    ".KcgggcwsaBBBaK.",  # 10 green box stripe | spine | blue box stripe
    ".KcWWWcwsaOOOaK.",  # 11 white cup lids West | spine | orange chips East!
    ".KcCrWcwsaOOoaK.",  # 12 cup noodle rim stripe | spine | orange stripe
    ".KcBBBcwsayYYaK.",  # 13 blue cartons West | spine | golden boxes East!
    ".KcwwwwsdwwwwaK.",  # 14 mid-bay structural cross-brace dividing N & S bays!
    ".KcOOOcwsaGGGaK.",  # 15 South bay top: orange chips West | spine | green East!
    ".KcooocwsagggaK.",  # 16 orange stripe | spine | green stripe
    ".KcPPPcwsarRRaK.",  # 17 pink snack tops West | spine | red boxes East!
    ".KcCCCcwsaRRraK.",  # 18 cream biscuit boxes West | spine | red stripe East
    ".KcGGGcwsaWWWaK.",  # 19 green snack boxes West | spine | white cup lids East!
    ".KcgggcwsaCCCaK.",  # 20 green stripe | spine | cream boxes
    ".KcYYYcwsabBBaK.",  # 21 yellow chip bags West | spine | blue boxes East!
    ".KcyyycwsaBBBaK.",  # 22 yellow stripe | spine | blue stripe
    ".KcRRRcwsaoOOaK.",  # 23 red snack boxes West | spine | orange boxes East!
    ".KcccccwsaaaaaK.",  # 24 spine (ws) connects directly into South endcap top!
    ".KWWWWwwwwwwwcK.",  # 25 crisp 3/4 South front canopy lip (21px long top plane!)
    ".KRRRRRRRRRRRrK.",  # 26 South endcap red POP header band!
    ".KrYYrWWWWWrYYK.",  # 27 yellow & white endcap POP sign badges
    ".KkkkkkkkkkkkkK.",  # 28 overhang shadow above South endcap shelves
    ".KcWrkGGkkYYBaK.",  # 29 South End Shelf 1: varied-height cup ramen, tea & boxes!
    ".KcWWkGGkYYYBaK.",  # 30 colorful endcap packages
    ".KcrWkggkyyybaK.",  # 31 package lower bands
    ".KcwwwYYwwwWWaK.",  # 32 End Shelf 1 cream rail + yellow SALE tag!
    ".KkkkkkkkkkkkkK.",  # 33 shadow under End Shelf 1
    ".KcOOkPPkkTTRaK.",  # 34 South End Shelf 2: puffed orange chips, pink, teal, red!
    ".KcOOkPPkTTTRaK.",  # 35 vibrant snack packs
    ".KcookCCkgggraK.",  # 36 snack pack bases
    ".KcwwWWwwwYYwaK.",  # 37 End Shelf 2 cream rail + white & yellow tags!
    ".KkkkkkkkkkkkkK.",  # 38 shadow under End Shelf 2
    ".KcrrkBBkCCkgaK.",  # 39 South End Shelf 3: bulk red, blue, cream, green cartons!
    ".KcrWkBWkyykgaK.",  # 40 crisp white/yellow package labels
    ".KcrrkBBkCCkgaK.",  # 41 lower carton bodies
    ".KcwwwwYYwwwwaK.",  # 42 sturdy lower endcap shelf deck + yellow tag
    ".KccccccccccaaK.",  # 43 cream lower base apron
    ".KddddddddddddK.",  # 44 steel bumper trim
    ".KzzzzzzzzzzzzK.",  # 45 dark recessed base kickplate
    ".KKKKKKKKKKKKKKS",  # 46 grounded bottom outline
    "..KKKKKKKKKKKKKS",  # 47 crisp floor cast shadow
]


# =============================================================================
# 7. jp-in-cv-gondola (32x32, w=2, h=2)
# Horizontal Double-Sided Store Aisle Gondola (x=0..31 seamless or standalone):
# - North-side merchandise tips peeking 1px behind back edge (y=3)
# - 6px 3/4 sculpted cream-steel top canopy plane (y=4..9) with crisp central
#   double-sided spine seam (y=6) & miniature POP aisle sign cards!
# - 2-bay (Left x=1..14, Center post x=15..16, Right x=17..30) x 3-tier shelves
#   packed with varied-height snack boxes, cup ramen pyramids, crinkly puffed
#   chip bags, and bulk cartons + yellow/white price tags along every shelf lip!
# =============================================================================
GONDOLA_H_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & floor shadow
    "k": ("kuro", 1),       # #201e30 deep shelf cavity shadow & upright seam
    "S": ("asphalt", 0),    # #1c1a2c grounded shadow strip
    # Gondola cream-white & steel structure
    "W": ("white", 6),      # #fcfaf4 bright front lip, cup ramen, POP card & tags
    "w": ("coolwhite", 5),  # #eef2f2 lit 3/4 canopy lip & shelf price rails
    "c": ("coolwhite", 4),  # #dde2e8 3/4 South canopy surface & uprights
    "a": ("coolwhite", 3),  # #c4cad6 3/4 North canopy half & shaded uprights
    "p": ("coolwhite", 2),  # #a4acbe subtle canopy bevel
    "s": ("steel", 4),      # #848a92 central horizontal spine cap & center post
    "d": ("steel", 2),      # #484a58 lower bumper trim & spine groove
    "z": ("steel", 1),      # #30303f recessed dark steel kickplate
    # Rich stocked konbini snacks, chips & cartons
    "R": ("red", 4),        # #d86a44 red Pocky / cup noodle / POP sign
    "r": ("red", 3),        # #b84434 deep red cracker carton
    "e": ("red", 2),        # #8e2a30 shaded red lower carton
    "Y": ("yellow", 5),     # #f8eca0 bright yellow SALE tag & chip crinkle glint
    "y": ("yellow", 4),     # #ecd060 golden curry / cheese snack box
    "m": ("yellow", 3),     # #d4ac38 amber carton
    "O": ("orange", 4),     # #e8a448 orange consomme chip bag
    "o": ("orange", 3),     # #d07a2c rich orange box
    "G": ("green", 4),      # #68bc74 matcha / nori-salt green pack
    "g": ("green", 3),      # #3c9858 deep green tea carton
    "B": ("blue", 4),       # #4470b0 blue cookie / soda pack
    "b": ("blue", 5),       # #6c98cc sky-blue milk/snack box
    "P": ("pink", 4),       # #e09aa8 strawberry Pocky / gummy pouch
    "T": ("teal", 4),       # #6cbca0 mint / ramune pack
    "C": ("cream", 5),      # #f2e8c4 biscuit / cereal box
    "F": ("cedar", 4),      # #b88e5c chocolate / soy bottle carton
}

GONDOLA_H_ROWS = [
    "................................",  # 00
    "................................",  # 01
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 02 North peeking merchandise outline
    "KKRRkYYkGGkBBkOOOOkkPPkTTkRRkYYK",  # 03 North-side product tops peeking behind!
    "KpaaaaaaaaaaaapppaaaaaaaaaaaaapK",  # 04 3/4 top canopy North half (y=4..9 = 6px!)
    "KcaaaaaRWRaaaacssaaaaaaGWGaacacK",  # 05 two mini POP aisle signs mounted on spine!
    "KsddddddddddddksskddddddddddddsK",  # 06 central double-sided spine seam (가운데 이음선)!
    "KccccccccccccccsscccccccccccccaK",  # 07 3/4 top canopy South half
    "KccccccccccccccsscccccccccccccaK",  # 08 clean metallic-cream canopy surface
    "KWWWWWWWWwwwwwwsswwwwwwwwwwwwwwK",  # 09 crisp 1px overhanging canopy front edge!
    "KkkkkkkkkkkkkkksskkkkkkkkkkkkkkK",  # 10 under-canopy shadow + center steel post (ss)
    "KckWrkkYYkGGkPksskbBkkOOkCCkRRaK",  # 11 Shelf 1: varied-height tops (organic headroom!)
    "KcWWwkYYYkGWkPksskBBkOWWkCWkRWaK",  # 12 cup ramen, curry, matcha, Pocky, cereal boxes!
    "KcrWwkmmmkggkrksskBBkoookCCkrraK",  # 13 rich colorful box bands across Left & Right bays
    "KcwwwYYwwwwWWwwsswwwWWwwwwYYwwaK",  # 14 Shelf 1 cream price rail + yellow SALE tags!
    "KkkkkkkkkkkkkkksskkkkkkkkkkkkkkK",  # 15 shadow under Shelf 1
    "KcOYkkYykGGkkRksskbBkTTkkFFkPPaK",  # 16 Shelf 2: puffed chip bag peaks & dark gaps!
    "KcOOkYYykGGkRRksskBBkTTkFFFkPPaK",  # 17 Calbee chip bags, mint pouches & chocolate packs
    "KcookymmkggkrrksskbbkggkFFmkCCaK",  # 18 crinkly bag shading & individual pack separation
    "KcookmmmkggkrrksskBBkggkFFmkCCaK",  # 19 bag bases sitting cleanly on shelf
    "KcwwWWwwwYYwwwwsswwYYwwwwWWwwwaK",  # 20 Shelf 2 cream price rail + tags!
    "KkkkkkkkkkkkkkksskkkkkkkkkkkkkkK",  # 21 shadow under Shelf 2
    "KcrrrkFFkmmmkgksskWWBkPPPkoookaK",  # 22 Shelf 3: bulk cartons, bottles & tissue packs
    "KcrWekFFkyCmkgksskWWBkPWPkoWokaK",  # 23 brand labels on bulk lower-shelf boxes
    "KceeekFFkmmmkgksskBBBkPPPkoookaK",  # 24 sturdy lower cartons
    "KceeekFFkmmmkgksskBBBkCCCkoookaK",  # 25 lower carton bases
    "KcwwwwYYwwwwwwwsswwwwwwwYYwwwwaK",  # 26 thick lower base shelf lip + yellow tags
    "KccccccccccccccsscccccccccccccaK",  # 27 cream lower base apron
    "KddddddddddddddddddddddddddddddK",  # 28 dark steel bumper rail
    "KzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzK",  # 29 recessed dark steel kickplate
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",  # 30 crisp grounded bottom outline
    ".SSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 grounded floor shadow strip
]


# =============================================================================
# 8. jp-in-cv-meat-case (32x32, w=2, h=2)
# Supermarket Fresh Meat & Deli Open Multi-Deck Refrigerated Showcase (x=0..31
# seamless wall-lining 2x1 cooler):
# - 6px 3/4 cool-white/silver top hood plane (y=1..6) with condenser vent bar
# - 3px bold crimson/vermilion Butchery Fascia Sign Band ("精肉", y=7..9) +
#   gleaming LED light diffuser trim (y=10)
# - Open stepped 3-tier chilled display (y=11..23) showcasing LUSH PINK & RED
#   marbled Wagyu steaks, sliced pork belly, minced beef & chicken tenders
#   (2px rich meat surface over 1px sleek white/black foam tray lips so the
#   juicy pink/red meat pops unmistakably!), accented with fresh green shiso
#   baran dividers & yellow discount tags behind a clear glass cold-air guard!
# - Cool-white lower apron with bold RED horizontal stripe (y=26..27) & grille!
# =============================================================================
MEAT_CASE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp top/bottom outline, black Wagyu tray & grille
    "k": ("kuro", 1),       # #201e30 side seam & black premium tray rim
    "x": ("aka", 0),        # #2b1430 dark chilled butcher showcase backdrop
    # Chiller cabinet top, lower apron & stainless bumper
    "W": ("white", 6),      # #fcfaf4 white foam tray lip, fat marbling & sign text
    "w": ("coolwhite", 5),  # #eef2f2 bright roof edge, LED bar & tray rim shading
    "c": ("coolwhite", 4),  # #dde2e8 3/4 roof surface & lower white cabinet panel
    "a": ("coolwhite", 3),  # #c4cad6 mid roof & right cabinet shading
    "s": ("steel", 6),      # #cdd2d0 gleaming stainless cart bumper rail
    "m": ("steel", 4),      # #848a92 bumper underside & top duct trim
    "d": ("steel", 2),      # #484a58 top condenser bar, shelf lip & lower louvers
    "z": ("steel", 1),      # #30303f dark compressor kickplate
    # Bold Red Butchery Fascia & Juicy Marbled Meat Cuts
    "R": ("red", 5),        # #ee9a6a red fascia top catchlight & bright meat highlight
    "r": ("red", 4),        # #d86a44 crimson fascia band & fresh lean beef cut
    "e": ("red", 3),        # #b84434 deep red Wagyu steak & lower red apron stripe
    "n": ("red", 2),        # #8e2a30 shaded red meat cut & stripe bevel
    "P": ("pink", 5),       # #f4c8cc delicate pale pink Wagyu marbling & pork fat
    "p": ("pink", 4),       # #e09aa8 fresh pink pork loin / sliced belly
    "q": ("pink", 3),       # #c47088 rich pink meat midtone
    "C": ("cream", 5),      # #f2e8c4 creamy fat ribbon / chicken breast fillet
    # Garnish, price tags & front glass sneeze/cold guard
    "F": ("foliage", 5),    # #73b83e fresh green shiso leaf / baran grass divider
    "Y": ("yellow", 4),     # #ecd060 yellow "国産/半額" price-discount sticker
    "G": ("glass", 6),      # #c4e0e4 diagonal clear glass cold-guard glint
    "g": ("glass", 4),      # #5490a8 cold-air glass lip tint
}

MEAT_CASE_ROWS = [
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",  # 00 top back outline
    "kcccccccccccccccccccccccccccccak",  # 01 3/4 chiller roof back edge (y=1..6 = 6px!)
    "kcddddddmmmmmmmmmmmmmmmmddddddak",  # 02 top refrigeration pipe/condenser seam
    "kcccccccccccccccccccccccccaaaaak",  # 03 flat 3/4 steel roof mid plane
    "kcccccccccccccccccccccccccaaaaak",  # 04 flat 3/4 steel roof front plane
    "kcccccccccccccccccccccccccaaaaak",  # 05 spacious 3/4 top canopy depth
    "kwwwwwwwwwwwwwwwwwwwwwwwwwwwwwck",  # 06 crisp 3/4 canopy front overhang lip
    "kRRRRRRRRRRRRRRRRRRRRRRRRRRRRRrk",  # 07 Red Butchery Fascia top catchlight
    "krrcWWWrWWrrrrYWWYrrrrWWWrWWrrrk",  # 08 "精肉 / FRESH MEAT" crisp sign badges on red!
    "keeeeeeeeeeeeeeeeeeeeeeeeeeeeenk",  # 09 crimson fascia lower edge
    "kWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwk",  # 10 bright showcase LED light diffuser bar
    "kcrrPexppCpxFxeePrxppqpxFrPrrxak",  # 11 Tier 1 meat tops: juicy red beef & pink pork!
    "kcrePYxpqqYxFxerPexpCCpxFrrPexak",  # 12 marbled Wagyu & pork slices + yellow labels (Y)!
    "kcWWWWxWWWWxFxWWWWxWWWWxFWWWWxak",  # 13 sleek 1px white foam tray rims + green baran (F)!
    "kcddddWWddddYYddddddWWddddWWddak",  # 14 Tier 1 dark shelf rail + price tags!
    "kcePrpxpPpCxrePexFpqqpxePrPxppak",  # 15 Tier 2 meat tops: thick Wagyu & pork belly packs!
    "kcerPYxpqqYxeePYxFpCCYxrrPexqpak",  # 16 vivid pink/red marbling streaks + yellow stickers!
    "kckkkkxWWWWxkkkkxFWWWWxkkkkxWWak",  # 17 alternating black premium Wagyu & white foam trays!
    "kcdddWWddddWWdddYYddddWWddddWWak",  # 18 Tier 2 stepped shelf rail + price tags
    "kcrPppxeePrxppqpxFrPprxpCCpxrrak",  # 19 Tier 3 (deep front well): family meat packs!
    "kcppqYxrePYxpqpYxFeePYxpqqYxreak",  # 20 lush pink pork & crimson beef trays
    "kcWWWWxkkkkxWWWWxFkkkkxWWWWxWWak",  # 21 front tray rims nestled behind glass lip
    "kcgGgggggGgggggggggGggggggGgggak",  # 22 low clear front glass cold-air guard + glints (G)!
    "kcGGgggggGgggggggggGggggggGgggak",  # 23 diagonal glass speculars across cold-air lip
    "ksssssssssssssssssssssssssssssmk",  # 24 gleaming stainless-steel cart bumper rail!
    "kcccccccccccccccccccccccccccccak",  # 25 clean cool-white lower cabinet apron
    "keeeeeeeeeeeeeeeeeeeeeeeeeeeeenk",  # 26 bold supermarket RED horizontal front stripe!
    "knnnnnnnnnnnnnnnnnnnnnnnnnnnnnnk",  # 27 red stripe lower bevel
    "kcccccccccccccccccccccccccccccak",  # 28 lower white cabinet trim
    "kzKKKKKKKKKKKKKzzKKKKKKKKKKKKKzk",  # 29 dark recessed return-air louver grille slot 1
    "kzdddddddddddddzzdddddddddddddzk",  # 30 dark steel grille slats
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",  # 31 grounded bottom outline
]


# =============================================================================
# 9. jp-in-cv-open-case (32x32, w=2, h=2)
# Konbini Chilled Bento, Onigiri & Sandwich Open Multi-Deck Case (x=0..31
# seamless wall/end-of-cooler-row showcase):
# - 6px 3/4 cool-white/silver top hood plane (y=1..6) matching jp-in-cv-cooler!
# - 3px vibrant Konbini Blue Header Sign Band (y=7..9) + bright LED light bar!
# - Generously stocked edge-to-edge open 3-tier chilled cavity (y=11..23):
#   - Tier 1 (y=11..14): 7 distinct triangular white-rice & dark-nori Onigiri
#     (삼각김밥) evenly filling the shelf with red ume, orange salmon, green
#     kombu & blue tuna-mayo center seals!
#   - Tier 2 (y=15..18): 7 angled white-bread triangular Sandwiches (샌드위치)
#     showing golden egg, pink ham + green lettuce, tonkatsu & strawberry-cream!
#   - Tier 3 (y=19..22): 4 detailed black & red-lacquer Bento Boxes (도시락)
#     with white hinomaru rice, golden karaage, omelet & green broccoli!
# - Low glass cold-air lip (y=22..23), chrome bumper (y=24) & BLUE front stripe!
# =============================================================================
OPEN_CASE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, bento tray & dark grille slot
    "k": ("kuro", 1),       # #201e30 side seam & black bento box divider
    "N": ("navy", 0),       # #0e1030 deep chilled navy showcase cavity
    "m": ("midori", 0),     # #12222c crisp dark roasted nori seaweed on onigiri!
    # Chiller cabinet roof, apron & chrome bumper
    "W": ("white", 6),      # #fcfaf4 fluffy white rice, sandwich bread & LED bar
    "w": ("coolwhite", 5),  # #eef2f2 bright roof lip & shelf price rails
    "c": ("coolwhite", 4),  # #dde2e8 3/4 roof surface & lower white cabinet front
    "a": ("coolwhite", 3),  # #c4cad6 mid roof & right cabinet shading
    "s": ("steel", 6),      # #cdd2d0 gleaming chrome bumper rail
    "d": ("steel", 2),      # #484a58 top condenser bar, shelf lip & lower louvers
    "z": ("steel", 1),      # #30303f dark compressor kickplate
    # Blue Konbini Header Band & Front Blue Stripe
    "B": ("blue", 5),       # #6c98cc blue fascia top catchlight & cyan badge
    "b": ("blue", 4),       # #4470b0 vibrant konbini blue fascia & front stripe
    "u": ("blue", 3),       # #2c4c90 shaded blue fascia & stripe bevel
    # Onigiri, Sandwiches & Bento fillings
    "R": ("red", 4),        # #d86a44 red umeboshi dot, strawberry & red bento tray
    "r": ("aka", 2),        # #6e2a36 dark red lacquer bento tray rim
    "O": ("orange", 4),     # #e8a448 salmon onigiri dot & golden fried karaage
    "Y": ("yellow", 4),     # #ecd060 tamago egg sandwich filling & bento omelet
    "P": ("pink", 4),       # #e09aa8 pink ham slice & sausage garnish
    "F": ("foliage", 5),    # #73b83e crisp green lettuce & bento broccoli
    "e": ("green", 4),      # #68bc74 green kombu onigiri sticker
    "C": ("cream", 5),      # #f2e8c4 sandwich crust & clear pack edge
    "T": ("cedar", 3),      # #9a7048 tonkatsu cutlet sandwich & hamburg steak
    "G": ("glass", 6),      # #c4e0e4 diagonal glass cold-guard glint
    "g": ("glass", 4),      # #5490a8 front clear cold-air glass lip
}

OPEN_CASE_ROWS = [
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",  # 00 top back outline
    "kcccccccccccccccccccccccccccccak",  # 01 3/4 chiller roof back edge (y=1..6 = 6px!)
    "kcddddddzzzzzzzzzzzzzzzzddddddak",  # 02 top condenser vent bar
    "kcccccccccccccccccccccccccaaaaak",  # 03 flat 3/4 steel roof mid plane
    "kcccccccccccccccccccccccccaaaaak",  # 04 flat 3/4 steel roof front plane
    "kcccccccccccccccccccccccccaaaaak",  # 05 spacious 3/4 top canopy depth
    "kwwwwwwwwwwwwwwwwwwwwwwwwwwwwwck",  # 06 crisp 3/4 canopy front overhang lip
    "kBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBk",  # 07 Blue Konbini Fascia top catchlight
    "kbbWWbWWWWbbbBWWBbbbWWWWbWWbbbbk",  # 08 "おにぎり・弁当" crisp white/cyan sign badges!
    "kuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuk",  # 09 cobalt blue fascia lower edge
    "kWWWWWWWWWWWWWWWWWWWWWWWWWWWWWwk",  # 10 bright LED under-canopy light diffuser
    "kcNwNNNwNNNwNNNwNNNwNNNwNNNwNNak",  # 11 Tier 1: 7 triangular Onigiri white rice peaks!
    "kcWmWNWmWNWmWNWmWNWmWNWmWNWmWNak",  # 12 7 crisp triangular rice shoulders + dark nori!
    "kcmRmmmOmmmebmmBmmmRmmmOmmmebmak",  # 13 nori bases + red/orange/green/blue filling seals!
    "kcwwwwWWwwwwYYwwwwWWwwwwWWwwwwak",  # 14 Tier 1 white shelf rail + price tags!
    "kcWCYNWCPNWCTNWCRNWCYNWCPNWCTNak",  # 15 Tier 2: 7 angled white-bread Sandwiches!
    "kcWYWNWPFNWTWNWRFNWYWNWPFNWTWNak",  # 16 egg (Y), ham+lettuce (PF), katsu (T), berry (RF)!
    "kcWCWNWCWNWCWNWCWNWCWNWCWNWCWNak",  # 17 crisp triangular sandwich bread corners
    "kcwwwwWWwwwwwwYYwwwwWWwwwwWWwwak",  # 18 Tier 2 white shelf rail + yellow tag!
    "kcKWWkOOKrWWkTFKrWWkPYKKWWkOFrak",  # 19 Tier 3: 4 rich Bento boxes (white rice + okazu)!
    "kcKWRkOYKrWRkTYKrWWkFFKKWRkTYrak",  # 20 hinomaru umeboshi rice (WR) + karaage/egg/greens!
    "kcKKKKKKKrrrrrrrrrrrrrrKKKKKKKak",  # 21 black & red-lacquer konbini bento trays
    "kcgGgggggGgggggggggGggggggGgggak",  # 22 low clear glass cold-air lip + specular glints!
    "kcGGgggggGgggggggggGggggggGgggak",  # 23 diagonal cyan-white glass reflection
    "ksssssssssssssssssssssssssssssak",  # 24 gleaming brushed-chrome bumper rail
    "kcccccccccccccccccccccccccccccak",  # 25 clean cool-white lower cabinet apron
    "kbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbk",  # 26 signature Konbini BLUE horizontal front stripe!
    "kuuuuuuuuuuuuuuuuuuuuuuuuuuuuuuk",  # 27 blue stripe lower bevel
    "kcccccccccccccccccccccccccccccak",  # 28 lower white cabinet trim
    "kzKKKKKKKKKKKKKzzKKKKKKKKKKKKKzk",  # 29 dark recessed compressor louver slot
    "kzdddddddddddddzzdddddddddddddzk",  # 30 dark steel grille slats
    "KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK",  # 31 grounded bottom outline
]


# =============================================================================
# 10. jp-in-desk-chair-e (16x16, w=1, h=1)
# Home Study / Bedroom Desk Chair Facing EAST (Right) in True 3/4 Top-Down View:
# - Backrest stands on the WEST (left) side (x=2..6, y=1..8) facing East:
#   shows crisp 2px 3/4 warm honey-cedar top rail (y=2..3) + visible East-facing
#   upholstered navy cushion face (x=4..5, y=3..6) framed between wooden stiles!
# - Full 5px-deep 3/4 Seat Assembly (x=4..13, y=6..10): plump stitched navy-blue
#   fabric cushion top plane (y=6..9) + warm cedar wooden seat apron (y=10),
#   strictly horizontal/vertical orthographic edges (ZERO isometric skew!).
# - 4 Distinct Wooden Legs with strict 3/4 N/S depth separation (y=11..14):
#   near (South) legs at x=3..4 and x=11..12 reaching y=14, plus shaded far
#   (North) legs tucked cleanly under the North seat edge at x=6 and x=9
#   ending 2px higher at y=12 + grounded floor cast shadow!
# =============================================================================
CHAIR_E_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & contact shadow
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow connecting near/far legs
    # Warm honey-cedar & oak wooden frame / legs
    "H": ("cedar", 6),      # #e6c898 bright top-left specular wood rail highlight
    "L": ("cedar", 5),      # #d2ac78 lit 3/4 wooden backrest cap & seat rim
    "l": ("cedar", 4),      # #b88e5c warm cedar foreground leg highlight
    "u": ("wood", 4),       # #7e5536 midtone oak seat apron & leg shading
    "d": ("wood", 3),       # #633f2e shaded wooden apron corner
    "v": ("wood", 2),       # #4a2e2c recessed far (North) wooden legs
    # Upholstered navy-blue desk chair cushion (backrest & 3/4 seat top)
    "B": ("blue", 5),       # #6c98cc cushion top-left fabric highlight
    "b": ("blue", 4),       # #4470b0 lit 3/4 navy seat & inner backrest cushion
    "n": ("blue", 3),       # #2c4c90 mid-shaded navy cushion front/east edge
    "x": ("blue", 1),       # #1c3068 deep crease where backrest meets seat
}

CHAIR_E_ROWS = [
    "................",  # 00
    "..KKKKK.........",  # 01 chamfered top outline of West backrest (x=2..6)
    ".KHLLLlK........",  # 02 2px 3/4 wooden top rail of backrest (facing East!)
    ".KLlBbbK........",  # 03 East-facing inner navy backrest cushion catching light!
    ".KLlbbnK........",  # 04 contoured East-facing backrest cushion + wood stiles
    ".KLlbnxKKKKKKK..",  # 05 backrest meeting North edge of 3/4 seat cushion!
    ".KLlxBBBBbbbbnK.",  # 06 Seat Top Row 1: bright 3/4 horizontal navy cushion!
    ".KLuxBbbbbbbbnK.",  # 07 Seat Top Row 2: plump upholstered 3/4 seat plane
    ".KLuxbbbbbbbbnK.",  # 08 Seat Top Row 3: wide comfortable study seat top
    "..KLubnnnnnnnnK.",  # 09 Seat Top Row 4: cushion front roll bevel
    "..KLLlllluuuudK.",  # 10 Seat Row 5: warm cedar wooden seat frame apron!
    "..KluKvKKvKluK..",  # 11 4 legs! Near SW (lu), Far NW (v), Far NE (v), Near SE (lu)!
    "..KluKKSKKKluKS.",  # 12 far North legs ground at y=12; near legs continue down!
    "..KluKSSSSKluKS.",  # 13 near South legs extend cleanly to y=13..14 (zero iso skew!)
    "..KKKKSSSSKKKKSS",  # 14 grounded feet of near legs + connected floor shadow
    "...SSSSSSSSSSSS.",  # 15 soft grounded floor shadow footprint
]


SPRITES: list[tuple[str, tuple[int, int], list[str], dict[str, tuple[str, int]]]] = [
    ("jp-in-cs-shaft-hole", (32, 48), SHAFT_HOLE_ROWS, SHAFT_HOLE_LEGEND),
    ("jp-in-cv-cooler", (16, 32), COOLER_ROWS, COOLER_LEGEND),
    ("jp-in-cv-gondola-end", (16, 32), GONDOLA_END_ROWS, GONDOLA_END_LEGEND),
    ("jp-in-cv-register", (16, 32), CV_REGISTER_ROWS, CV_REGISTER_LEGEND),
    ("jp-in-cv-trash", (16, 32), CV_TRASH_ROWS, CV_TRASH_LEGEND),
    ("jp-in-cv-gondola-v", (16, 48), GONDOLA_V_ROWS, GONDOLA_V_LEGEND),
    ("jp-in-cv-gondola", (32, 32), GONDOLA_H_ROWS, GONDOLA_H_LEGEND),
    ("jp-in-cv-meat-case", (32, 32), MEAT_CASE_ROWS, MEAT_CASE_LEGEND),
    ("jp-in-cv-open-case", (32, 32), OPEN_CASE_ROWS, OPEN_CASE_LEGEND),
    ("jp-in-desk-chair-e", (16, 16), CHAIR_E_ROWS, CHAIR_E_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    expected_map = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    generated_ids = []
    for sprite_id, size, rows, legend in SPRITES:
        if sprite_id not in expected_map:
            raise KeyError(f"Unexpected sprite id {sprite_id}")
        if expected_map[sprite_id] != size:
            raise ValueError(f"{sprite_id}: spec expects {expected_map[sprite_id]}, got {size}")
        img = render_grid(rows, legend, ramps, size, sprite_id)
        out_path = OUT_DIR / f"{sprite_id}.png"
        img.save(out_path, format="PNG")
        generated_ids.append(sprite_id)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({size[0]}x{size[1]})")

    missing = set(expected_map.keys()) - set(generated_ids)
    if missing:
        raise RuntimeError(f"Missing sprites from spec: {sorted(missing)}")
    print(f"Done: {len(generated_ids)}/{len(expected_map)} sprites generated.")


if __name__ == "__main__":
    main()
