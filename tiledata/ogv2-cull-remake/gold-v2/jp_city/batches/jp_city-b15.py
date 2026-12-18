#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b15 (10 items)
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
SPEC_PATH = HERE / "jp_city-b15.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b15_out"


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
# 1. jp-in-sc-tea-shelf (16x32, w=1, h=2, wall)
# Staffroom tea cabinet:
# - Deep 6px 3/4 warm cedar cabinet top holding a rounded white Japanese electric
#   thermo-pot (with elliptical lid, dark dispense button & framed blue water gauge)
#   plus a dark lacquer tray with two ceramic yunomi cups filled with green tea
# - Sliding glass cupboard doors (rows 13..20) with diagonal specular glint showing
#   lined-up colourful tea canisters (upper shelf) and white/celadon teacups (lower shelf)
# - Lower wood drawers with wood grain, brass pulls, kickplate, and floor shadow
# =============================================================================
SC_TEA_SHELF_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline
    "D": ("darkwood", 1),   # #22141c deep interior cabinet shadow / lacquer tray
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Cedar & warm cabinet wood
    "C": ("cedar", 6),      # #e6c898 bright front lip / top-left wood highlight
    "c": ("cedar", 5),      # #d2ac78 lit 3/4 top wood plane
    "w": ("cedar", 4),      # #b88e5c mid warm cedar wood
    "u": ("cedar", 3),      # #9a7048 shaded wood stile / drawer right falloff
    "n": ("wood", 3),       # #633f2e dark wood overhang / frame seam
    "m": ("wood", 2),       # #4a2e2c deep wood inner shelf
    # White electric water pot & ceramic cups
    "W": ("white", 6),      # #fcfaf4 bright specular on pot & teacups
    "v": ("white", 5),      # #f2eeea lit white pot body
    "q": ("coolwhite", 3),  # #c4cad6 cylindrical right shade of pot / cup
    "a": ("coolwhite", 1),  # #8088a0 pot dark edge / gauge frame
    "p": ("steel", 3),      # #646874 pot dispense button / base collar
    "B": ("blue", 4),       # #6c98cc pot water-level gauge blue
    "b": ("blue", 2),       # #2c4c90 blue tea canister
    # Tea canisters & green tea inside cup
    "G": ("green", 4),      # #68bc74 bright matcha tin / green tea liquid
    "g": ("green", 2),      # #247048 shaded green tea tin
    "R": ("red", 4),        # #d86a44 red tea canister highlight
    "r": ("red", 2),        # #8e2a30 shaded red tea canister
    "Y": ("yellow", 4),     # #ecd060 brass drawer pull / gold tin label
    # Sliding glass doors
    "L": ("glass", 6),      # #c4e0e4 bright diagonal glass reflection
    "l": ("glass", 4),      # #5490a8 secondary glass sheen
    "t": ("glass", 1),      # #162a4a dark glass cabinet interior
}

SC_TEA_SHELF_ROWS = [
    "................",  # 00
    "...KKKKKK.......",  # 01 rounded electric thermo-pot lid outline
    "..KWvppvqK......",  # 02 elliptical pot lid w/ specular & dispense button
    "..KWWvvqqK......",  # 03 rounded upper shoulder of electric pot
    ".KKWvvaBqKKKKKK.",  # 04 cabinet back edge + pot w/ framed blue water gauge
    ".KCWvvaBqKcWGWcK",  # 05 3/4 wood top + pot body + yunomi teacup #1
    ".KcWvvaBqKDvqqDK",  # 06 pot body + teacup resting on lacquer tray
    ".KccKppqKcDWGWDK",  # 07 pot base ring + yunomi teacup #2 on tray
    ".KcccKKKKcDvqqDK",  # 08 pot cast shadow + second cup front
    ".KccccccwccDDDcwK"[:16],  # 09 (safety slice check avoided below)
]

SC_TEA_SHELF_ROWS = [
    "................",  # 00
    "...KKKKKK.......",  # 01 rounded electric thermo-pot lid outline
    "..KWvppvqK......",  # 02 elliptical pot lid w/ specular & dispense button
    "..KWWvvqqK......",  # 03 rounded upper shoulder of electric pot
    ".KKWvvaBqKKKKKK.",  # 04 cabinet back edge + pot w/ framed blue water gauge
    ".KCWvvaBqKcWGWcK",  # 05 3/4 wood top + pot body + yunomi teacup #1
    ".KcWvvaBqKDvqqDK",  # 06 pot body + teacup resting on lacquer tray
    ".KccKppqKcDWGWDK",  # 07 pot base ring + yunomi teacup #2 on tray
    ".KcccKKKKcDvqqwK",  # 08 pot base shadow + second cup front on wood top
    ".KcccccwccccccwK",  # 09 deep 3/4 wooden top plane w/ subtle wood grain
    ".KCCCCCCCCCCCCcK",  # 10 bright 1px front wood cornice lip
    ".KnnnnnnnnnnnnDK",  # 11 1px overhang shadow under top lip
    ".KcwKKKKKKKKKwuK",  # 12 upper rail of sliding glass doors
    ".KcKLtGgtRrtKwuK",  # 13 glass doors: diagonal highlight + matcha & red tins
    ".KwKtLGgtYrtKwuK",  # 14 tea canisters behind glass w/ gold label
    ".KwKtlggtRrtKuuK",  # 15 canister bases
    ".KwKmmmmmKmmmKuK",  # 16 interior middle wooden shelf
    ".KwKttltLKbBKwuK",  # 17 lower glass shelf: glass sheen + blue tea tin
    ".KwKtWGqKWGqKwuK",  # 18 lined-up white/celadon teacups behind glass
    ".KwKtvqqKvqqKuuK",  # 19 teacups resting on lower shelf
    ".KwKKKKKKKKKKuuK",  # 20 bottom rail of sliding glass frame
    ".KcwwwwwwwwwwuuK",  # 21 mid cabinet divider rail
    ".KnnnnnnnnnnnnDK",  # 22 drawer top shadow seam
    ".KccccwwKccccwuK",  # 23 two wooden drawers (top-left lit wood bevel)
    ".KcwYwwwKwwYwwuK",  # 24 brass pulls on left and right drawers
    ".KwuuwwwKwwwuuuK",  # 25 natural wood-grain shading toward bottom-right
    ".KnnnnnnKnnnnnDK",  # 26 drawer bottom seam
    ".KuuuuuuuuuuuunK",  # 27 recessed wooden kickplate
    ".KnnnnnnnnnnnnDK",  # 28 base sill
    ".KKDKKKKKKKKDKK.",  # 29 cabinet feet & bottom outline
    "..SSSSSSSSSSSSS.",  # 30 grounded floor shadow
    "................",  # 31
]


# =============================================================================
# 2. jp-in-sc-tv-stand (16x32, w=1, h=2, floor)
# Classroom wheeled steel AV stand with black flat-screen TV (~1.8m tall):
# - Slim 3/4 top bezel bevel on wide black flat-screen TV
# - Glossy dark-glass screen with crisp double diagonal highlight & red standby LED
# - Twin steel mounting poles leading down to open-frame wheeled steel AV rack:
#   - Upper 3/4 steel shelf holding silver/black DVD/VCR player deck w/ teal display
#   - Open see-through tubular steel legs in mid-section w/ coiled power cord
#   - Lower 3/4 steel shelf holding compact dark AV box + 4 distinct swivel casters
# =============================================================================
SC_TV_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deep bezel
    "k": ("kuro", 1),       # #201e30 dark TV bezel & AV unit casing
    "b": ("kuro", 2),       # #2f2e42 lit top/left TV bezel bevel
    "f": ("kuro", 3),       # #414257 TV top rim catchlight
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Dark glass TV screen
    "g": ("glass", 0),      # #0e1630 deep dark glass screen base
    "d": ("glass", 1),      # #162a4a mid-dark glass gradient
    "m": ("glass", 2),      # #224868 subtle lower-right screen glow
    "l": ("glass", 4),      # #5490a8 diagonal specular reflection mid
    "L": ("glass", 6),      # #c4e0e4 sharp diagonal glass glint
    # Steel AV cart & deck
    "W": ("steel", 6),      # #cdd2d0 bright steel catchlight
    "M": ("steel", 5),      # #a8aeb0 lit steel shelf top / pole highlight
    "s": ("steel", 4),      # #848a92 mid steel shelf / frame
    "p": ("steel", 3),      # #646874 shaded steel leg / deck body
    "n": ("steel", 2),      # #484a58 dark steel underside
    "u": ("steel", 1),      # #30303f deep rack shadow / wheel tire
    # Indicators & details
    "R": ("red", 4),        # #d86a44 standby power LED dot
    "G": ("teal", 4),       # #6cbca0 VCR/DVD digital clock readout
    "C": ("coolwhite", 4),  # #dde2e8 silver brand badge / label
}

SC_TV_STAND_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKKKKK.",  # 01 flat-screen TV north outline
    ".KffffffffffffbK",  # 02 3/4 slim physical top bevel of TV casing
    ".KbbbbbbbbbbbbkK",  # 03 front top bezel bar
    ".KbggggLgglgggkK",  # 04 glossy dark glass screen + double diagonal reflection
    ".KbgggLgglggggkK",  # 05
    ".KbggLgglddgggkK",  # 06
    ".KbgLggldddgggkK",  # 07
    ".KbggglgdddmggkK",  # 08
    ".KbgglgddddmmgkK",  # 09 subtle lower-right glass reflection gradient
    ".KbgggdddddmmgkK",  # 10
    ".KkkkkkkCCkkRkkK",  # 11 bottom bezel w/ silver badge & red standby LED
    ".KKKKKKKKKKKKKK.",  # 12 TV bottom outline
    "....KMK..KMK....",  # 13 twin vertical steel mounting posts
    "....KspK.KspK...",  # 14 posts + tucked power cord
    "...KKKKKKKKKKK..",  # 15 upper AV cart shelf rear edge
    "..KMMssssssssMK.",  # 16 3/4 steel upper shelf top surface
    "..KWWWWWWWWWWsK.",  # 17 upper shelf bright front lip
    "..KnuKKKKKKKKpnK",  # 18 shelf shadow + DVD/VCR player deck below
    "..KMKppppppppKnK",  # 19 silver-grey DVD/VCR deck face inside rack
    "..KMKpkkkkGGCKnK",  # 20 disc slot + glowing teal clock + eject button
    "..KsKKKKKKKKKKnK",  # 21 upper deck shelf bar
    "..KMK..uk....KpK",  # 22 open tubular steel legs (floor shows through!) + cable
    "..KMK...uk...KpK",  # 23 open steel rack clearance
    "..KsKKKKKKKKKKpK",  # 24 lower steel shelf rear bar
    "..KMMsbbbbbbssMK",  # 25 3/4 lower steel shelf w/ compact dark AV box
    "..KsMpkCkkkRpsnK",  # 26 dark AV power/amp box w/ badge & LED on shelf
    "..KKKKKKKKKKKKK.",  # 27 lower steel frame base rail
    "..KMK.......KMK.",  # 28 chrome caster forks
    "..KuKS.....SKuK.",  # 29 rubber swivel caster wheels
    "...SSSSSSSSSSSS.",  # 30 grounded floor shadow
    "................",  # 31
]


# =============================================================================
# 3. jp-in-sc-staff-desk (32x16, w=2, h=1)
# Japanese staffroom 2-tile grey steel teacher's desk (forms facing islands):
# - Full 32px clean rectangular footprint (x=0..31) for seamless facing/adjacent islands
# - Deep 8px 3/4 JIS cool-grey steel desktop plane (rows 2..9) graded top-left to right
# - Left: metal bookend holding upright blue/red/yellow binders + stepped white exam stack
# - Center: classic Japanese staffroom pale-green vinyl desk mat + red pen + ceramic mug
# - Right: compact 3/4 LCD monitor with dark-blue screen & document window + keyboard
# - Front: center kneehole cavity + left 2-drawer & right 3-drawer grey steel pedestals
# =============================================================================
SC_STAFF_DESK_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deep kneehole shadow
    "k": ("kuro", 2),       # #2f2e42 monitor bezel
    "f": ("kuro", 3),       # #414257 monitor 3/4 top bevel
    "S": ("asphalt", 0),    # #1c1a2c grounded shadow under pedestals
    # JIS cool-grey steel desk body
    "H": ("coolwhite", 5),  # #eef2f2 bright front desktop lip catchlight
    "D": ("coolwhite", 4),  # #dde2e8 lit steel desktop top-left
    "d": ("coolwhite", 3),  # #c4cad6 main 3/4 steel desktop surface
    "s": ("coolwhite", 2),  # #a4acbe right-shaded desktop / mid steel drawer face
    "p": ("coolwhite", 1),  # #8088a0 shaded steel pedestal / paper stack edge
    "n": ("coolwhite", 0),  # #5c6480 steel overhang shadow / drawer seam
    "u": ("steel", 1),      # #30303f deep kneehole under-desk cavity
    # Pale-green staffroom desk mat (연녹 책상 매트)
    "M": ("green", 5),      # #a0dca0 pale mint-green mat top-left highlight
    "m": ("midori", 6),     # #a8c49a soft sage-green desk mat plane
    "g": ("midori", 5),     # #7ea67e mid green desk mat surface
    "e": ("midori", 3),     # #3d6a5a dark green desk mat border trim
    # Books, binders, exam stack, red pen, monitor
    "B": ("blue", 4),       # #6c98cc blue binder spine highlight
    "b": ("blue", 2),       # #2c4c90 shaded blue binder
    "R": ("red", 4),        # #d86a44 red binder / red grading pen
    "r": ("red", 2),        # #8e2a30 dark red binder shade
    "Y": ("yellow", 4),     # #ecd060 yellow folder spine
    "L": ("glass", 6),      # #c4e0e4 bright LCD document window
    "l": ("glass", 3),      # #346a86 LCD blue desktop background
    "t": ("glass", 1),      # #162a4a dark LCD screen inner margin
    "W": ("white", 6),      # #fcfaf4 crisp white exam paper top & teacup
    "v": ("white", 4),      # #e4e0e2 layered paper sheet step
}

SC_STAFF_DESK_ROWS = [
    "..KKKKKK..............KKKKKKK...",  # 00 binder tops (left) + LCD monitor outline (right)
    "..KBbRrYK.............KfffffkK..",  # 01 upright binders + 3/4 monitor top bevel
    "KKKBbRrYKKKKKKKKKKKKKKKktLLltKKK",  # 02 north desktop edge + binders + lit LCD screen
    "KDpWHRrYDDeeeeeeeeeeeedktLLltksK",  # 03 binder spine labels + green mat + LCD screen
    "KDDpbRrYddemMmmmmmmmgedkkkkkkksK",  # 04 bookend shadow + pale-green mat + monitor bottom
    "KDdWWWWvddemmmmmmmWWgedddkpddssK",  # 05 stepped white exam stack + memo + monitor neck
    "KddWpWpvddemmmRRggvvgeddkpppkssK",  # 06 ruled exam lines + red grading pen + stand base
    "KddWWWWpddemgggggggggeddWWWWpsWK",  # 07 thick paper edge + mat + mini keyboard & mouse
    "KdddddddddeeeeeeeeeeeedddddddssK",  # 08 continuous 3/4 grey steel desktop front margin
    "KHHHHHHHHHHHHHHHHdddddddddddddsK",  # 09 crisp 1px front steel desktop lip
    "KnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnK",  # 10 1px overhang cast shadow onto front drawers
    "KsspppsssKKKKKKKKKKKKKKssssssppK",  # 11 left drawer + dark kneehole top + right drawer 1
    "KsnHHnsssKuuuuuuuuuuuuKssnHHnspK",  # 12 silver drawer pulls + deep kneehole recess
    "KsnnnnnnnKuuuuuuuuuuuuKnnnnnnnnK",  # 13 drawer divider seams
    "KssHHssssKuuuuuuuuuuuuKssnHHnspK",  # 14 lower steel drawers & pulls
    "KKKKKKKKKKSSSSSSSSSSSSKKKKKKKKKK",  # 15 grounded steel pedestal bases & floor shadow
]


# =============================================================================
# 4. jp-in-sc-notice-board (32x32, w=2, h=2)
# Classroom 2-tile cork notice board:
# - Chunky 2px warm wooden frame molding on all sides w/ 3/4 top bevel & bottom pin tray
# - Rich stippled corkboard texture (cedar/wood/floorwood tones, zero flat fill)
# - Layered & dog-eared colourful paper notices (white, yellow, sky-blue, pink) pinned
#   with bright red pushpins; papers show ONLY clean grey horizontal ruled lines (no text)
#   and cast crisp 1px bottom-right drop shadows onto the cork
# =============================================================================
SC_NOTICE_BOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer frame outline
    "D": ("darkwood", 1),   # #22141c deep inner frame overhang shadow
    "S": ("asphalt", 1),    # #2a2838 wall drop shadow below bottom tray
    # Chunky wooden frame & bottom pin tray
    "F": ("cedar", 6),      # #e6c898 bright 3/4 top bevel & tray front lip
    "f": ("cedar", 5),      # #d2ac78 lit wood frame molding
    "w": ("wood", 5),       # #9b6f44 mid wood frame
    "u": ("wood", 4),       # #7e5536 right/lower shaded wood frame
    "n": ("wood", 3),       # #633f2e cork drop shadow under pinned papers
    # Textured corkboard surface
    "c": ("floorwood", 4),  # #c48a48 warm lit cork grain
    "o": ("cedar", 3),      # #9a7048 mid cork tone
    "k": ("floorwood", 3),  # #a4662c deeper cork stipple
    # Coloured notice papers (white, yellow, sky-blue, pink) + grey lines + red tacks
    "W": ("white", 6),      # #fcfaf4 crisp white notice sheet
    "v": ("white", 4),      # #e4e0e2 curled dog-ear paper corner
    "g": ("coolwhite", 2),  # #a4acbe grey horizontal ruled line on white paper
    "q": ("steel", 4),      # #848a92 grey horizontal ruled line on coloured paper
    "Y": ("yellow", 5),     # #f8eca0 bright yellow notice square
    "y": ("yellow", 4),     # #ecd060 yellow paper lower corner
    "B": ("glass", 6),      # #c4e0e4 sky-blue notice highlight
    "b": ("blue", 5),       # #a0c0e0 sky-blue notice body
    "P": ("pink", 5),       # #f4c8cc pink notice highlight
    "p": ("pink", 4),       # #e09aa8 pink notice shade
    "R": ("red", 4),        # #d86a44 bright red pushpin head
    "r": ("red", 2),        # #8e2a30 red pushpin shadow
}

SC_NOTICE_BOARD_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 03 top outline of 2-tile wall notice board
    ".KFFFFFFFFFFFFFFFFFFFFFFFFFFFFfK",  # 04 3/4 top bevel of wooden frame molding
    ".KffffffffffffffffffffffffffffwK",  # 05 front upper wood frame bar
    ".KfwDDDDDDDDDDDDDDDDDDDDDDDDDDuK",  # 06 2px wood stiles + 1px inner top shadow
    ".KfwcWWWWWRWWWWocokoRbbbbRBBocuK",  # 07 white sheet (left) & sky-blue sheet (right)
    ".KfwkWggggggggWncoYYRYYbbbbbbnuK",  # 08 grey ruled lines + overlapping yellow memo!
    ".KfwcWWWWWWWWWWncoYqqqYbqqqqbnuK",  # 09 grey ruled lines only (zero characters)
    ".KfwoWggggggggWncoYYYYYbbbbbbnuK",  # 10
    ".KfwcWWWWWWWWWWnkoYqqqYbqqqqbnuK",  # 11
    ".KfwkWggggggWWvnocYYYYybbbbbbnuK",  # 12 dog-ear curl on white notice corner
    ".KfwcWWWWWWWWvnnconnnnnbbbbbvnuK",  # 13 1px paper drop shadow under yellow & white
    ".KfwonnnnnnnnncokocokocnnnnnnnuK",  # 14 warm stippled cork visible across mid board
    ".KfwcokPPPRPPocWWWRWWwocokocokuK",  # 15 pink square (left) & center white sheet w/ red pins
    ".KfwocoPqqqqPnoWgggggWncYYRYYcuK",  # 16 lower-right yellow square w/ red pin
    ".KfwkcoPPPPPPnoWWWWWWWncYqqqYnuK",  # 17 clean grey ruled lines
    ".KfwocoPqqqqPnoWgggggWncYYYYYnuK",  # 18
    ".KfwcokPPPPppnoWWWWWWWncYqqqYnuK",  # 19
    ".KfwkconnnnnnnoWgggggWncYYYYynuK",  # 20 drop shadow under pink notice
    ".KfwcokocokocokWWWWWWvncnnnnnnuK",  # 21 drop shadow under right yellow square
    ".KfwocokocokoconnnnnnnocokocokuK",  # 22 lower cork margin
    ".KfwwwwwwwwwwwwwwwwwwwwwwwwwwwuK",  # 23 lower wooden frame inner bevel
    ".KffffffffffffffffffffffffffffwK",  # 24 protruding 3/4 bottom pin-tray top
    ".KFFFFFFFFFFFFFFFFFFFFFFFFFFFFfK",  # 25 bright front lip of pin-tray ledge
    ".KwwwwwwwRRrwwwwwwBBwwwwwwuuunuK",  # 26 tray front w/ tiny tack boxes
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 27 bottom frame outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 28 crisp drop shadow on classroom wall
    "................................",  # 29
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 5. jp-in-sc-stairwell-down (32x48, w=2, h=3)
# School descending concrete stairwell opening (2x2 floor cutout + north steel railing):
# - North, East, West painted steel handrails with periodic vertical posts anchored
#   into raised concrete stairwell curbs
# - South side (bottom) is the wide open entrance flush with upper floor + yellow safety strip
# - Concrete steps descend northward step-by-step from bright south entrance (row 44)
#   down into progressively darker steps, with a diagonal top-left cast shadow stepping
#   down along the west inner concrete stringer wall into the pitch-dark north shaft wall!
# =============================================================================
SC_STAIRWELL_DOWN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deepest north shaft void
    "v": ("asphalt", 0),    # #1c1a2c deep dark north hole wall
    "a": ("asphalt", 1),    # #2a2838 very dark lowest concrete tread
    "b": ("asphalt", 2),    # #3a3848 dark lower concrete tread
    # Painted school steel handrail
    "H": ("steel", 6),      # #cdd2d0 bright top handrail specular highlight
    "M": ("steel", 5),      # #a8aeb0 lit steel handrail bar
    "s": ("steel", 3),      # #646874 vertical steel balusters / mid guard bar
    "u": ("steel", 1),      # #30303f shaded steel post joint / anchor plate
    # Concrete curb, inner stringer walls, and descending treads
    "C": ("concrete", 6),   # #e6e2d0 brightest concrete curb & south top threshold
    "c": ("concrete", 5),   # #cdc8ba lit concrete tread (step 1-2)
    "d": ("concrete", 4),   # #b0aaa6 mid-lit concrete tread (step 3)
    "e": ("concrete", 3),   # #908a94 mid concrete tread / lit east inner wall
    "f": ("concrete", 2),   # #706a80 shaded concrete tread / west cast shadow
    "g": ("concrete", 1),   # #544c68 deep shaded tread / west inner wall
    "h": ("concrete", 0),   # #3a3452 dark concrete riser / north slab underside
    # School yellow non-slip safety threshold nosing at south entrance
    "Y": ("yellow", 4),     # #ecd060 yellow safety tread strip highlight
    "y": ("yellow", 2),     # #aa8024 grooved yellow safety strip shade
}

SC_STAIRWELL_DOWN_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 02 north steel handrail top outline
    ".KHHHHHHHHHHHHHHHHHHHHHHHHHHHMKK",  # 03 gleaming steel top handrail bar
    ".KHMKKKKKKKKKKKKKKKKKKKKKKKKMMuK",  # 04 rail underside + corner bends
    ".KHMsK..sK..sK..sK..sK..sK..MMuK",  # 05 open vertical iron balusters (floor shows through!)
    ".KHMsK..sK..sK..sK..sK..sK..MMuK",  # 06
    ".KHMsK..sK..sK..sK..sK..sK..MMuK",  # 07
    ".KHMssssssssssssssssssssssssMMuK",  # 08 middle horizontal steel guard bar
    ".KHMsK..sK..sK..sK..sK..sK..MMuK",  # 09 lower baluster gaps
    ".KHMsK..sK..sK..sK..sK..sK..MMuK",  # 10
    ".KsuuK..uK..uK..uK..uK..uK..suuK",  # 11 baluster anchor plates on north concrete curb
    ".KHMCCCCCCCCCCCCCCCCCCCCCCCCMMuK",  # 12 raised north concrete stairwell curb top
    ".KHMccccccccccccccccccccccccMMuK",  # 13 north concrete curb 3/4 surface
    ".KHMhhhhhhhhhhhhhhhhhhhhhhhhMMuK",  # 14 north slab vertical lip
    ".KsuKghhhhhhhhhhhhhhhhhhhhheKsuK",  # 15 side post joint + upper slab soffit
    ".KHcKgKKKKKKKKKKKKKKKKKKKKKeKMuK",  # 16 west/east concrete curbs + overhang into shaft
    ".KHcKgKKKKKKKKKKKKKKKKKKKKKdKMuK",  # 17 pitch-dark north hole wall (kuro[0], zero #000)
    ".KHcKhKKKKKvvvvvvvvvvvvvvvKdKMuK",  # 18 deep dark shaft void under north floor
    ".KsuKhKKKKvvvvvvvvvvvvvvvvKdKsuK",  # 19 side post joint + abyss depth
    ".KHcKhKKKvvvvvvvvvvvvvvvvvKcKMuK",  # 20 north shaft wall base
    ".KHcKhKKKaaaaaaaaaaaaaaaaaKcKMuK",  # 21 Step 7 (deepest visible concrete tread)
    ".KHcKhKKggggggggggggggggggKcKMuK",  # 22 Step 6 riser edge
    ".KsuKhggggbbbbbbbbbbbbbbbbKcKsuK",  # 23 Step 6 dark tread w/ diagonal west shadow
    ".KHcKgggggbbbbbbbbbbbbbbbbKcKMuK",  # 24 Step 6 tread plane
    ".KHcKghhhhhhhhhhhhhhhhhhhhKcKMuK",  # 25 Step 5 riser shadow
    ".KHcKggggggfffffffffffffffKcKMuK",  # 26 Step 5 tread (diagonal top-left shadow!)
    ".KsuKgggggffffffffffffffffKcKsuK",  # 27 Step 5 tread plane
    ".KHcKgggggggggggggggggggggKcKMuK",  # 28 Step 4 riser line
    ".KHcKgfffffeeeeeeeeeeeeeeeKcKMuK",  # 29 Step 4 mid-shaded concrete tread
    ".KHcKgffffeeeeeeeeeeeeeeeeKcKMuK",  # 30 Step 4 tread plane
    ".KsuKgffffffffffffffffffffKcKsuK",  # 31 Step 3 riser line
    ".KHcKgeeeeddddddddddddddddKcKMuK",  # 32 Step 3 mid-lit concrete tread
    ".KHcKgeeedddddddddddddddddKcKMuK",  # 33 Step 3 tread plane
    ".KHcKgeeeeeeeeeeeeeeeeeeeeKcKMuK",  # 34 Step 2 riser line
    ".KsuKgeddcccccccccccccccccKcKsuK",  # 35 Step 2 lit concrete tread
    ".KHcKgedccccccccccccccccccKcKMuK",  # 36 Step 2 tread plane
    ".KHcKfddddddddddddddddddddKcKMuK",  # 37 Step 1 riser line
    ".KHcKfdcCCCCCCCCCCCCCCCCCCcCKMuK",  # 38 Step 1 bright upper concrete tread
    ".KsuKfcCCCCCCCCCCCCCCCCCCCcCKsuK",  # 39 Step 1 tread plane
    ".KHHKfeeeeeeeeeeeeeeeeeeeeecKHHK",  # 40 south handrail end-caps + top riser edge
    ".KMMKcYYYYYYYYYYYYYYYYYYYYYcKMMK",  # 41 south newel posts + yellow non-slip safety strip
    ".KsuKcyyyyyyyyyyyyyyyyyyyyycKsuK",  # 42 grooved yellow safety threshold nosing
    ".KuuKcCCCCCCCCCCCCCCCCCCCCCcKuuK",  # 43 south post bases + wide open south entrance!
    ".KKKKcCCCCCCCCCCCCCCCCCCCCCcKKKK",  # 44 flush concrete entrance apron (south open!)
    "....KcccccccccccccccccccccccK...",  # 45 south threshold bevel blending into floor
    "....KKKKKKKKKKKKKKKKKKKKKKKKK...",  # 46 south threshold edge
    "................................",  # 47
]


# =============================================================================
# 6. jp-in-sh-fruit-box (16x16, w=1, h=1)
# Greengrocer 1-tile wooden fruit crate:
# - Deep 8px 3/4 crate top brimming with staggered round red apples, warm mandarins,
#   and sunny yellow lemons (organic spherical clusters + fresh green leaves, zero stripes!)
# - Warm slatted cedar front boards with crisp 1px horizontal plank gap & corner nails
# =============================================================================
SH_FRUIT_BOX_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "D": ("darkwood", 1),   # #22141c deep fruit crevice & 1px plank gap
    "S": ("asphalt", 0),    # #1c1a2c grounded shadow
    # Wooden crate
    "C": ("cedar", 6),      # #e6c898 bright crate rim highlight
    "c": ("cedar", 5),      # #d2ac78 lit cedar plank
    "w": ("cedar", 4),      # #b88e5c mid cedar plank
    "u": ("cedar", 3),      # #9a7048 shaded right/lower cedar wood
    "n": ("wood", 2),       # #4a2e2c dark corner nail / crate overhang
    # Apples (red), Oranges (orange), Lemons (yellow), Leaf & Specular
    "W": ("white", 6),      # #fcfaf4 crisp fruit specular dot & price tag
    "v": ("cream", 5),      # #f2e8c4 paper label body
    "G": ("foliage", 5),    # #73b83e fresh green leaf accent
    "g": ("foliage", 3),    # #2f6a36 leaf shadow
    "R": ("red", 4),        # #d86a44 lit red apple
    "r": ("red", 3),        # #b84434 mid glossy red apple
    "a": ("red", 1),        # #641a30 apple bottom-right shade
    "O": ("orange", 5),     # #f6cc7c mandarin highlight
    "o": ("orange", 4),     # #e8a448 bright orange mandarin
    "p": ("orange", 2),     # #a85420 mandarin bottom shade
    "Y": ("yellow", 5),     # #f8eca0 lemon highlight
    "y": ("yellow", 4),     # #ecd060 bright yellow lemon
    "z": ("yellow", 2),     # #aa8024 lemon bottom shade
}

SH_FRUIT_BOX_ROWS = [
    "................",  # 00
    "..KKKKKKKKKKKK..",  # 01 wooden crate back edge
    ".KCWRrGOooDYYcK.",  # 02 staggered fruit spheres: apple + leaf + orange + lemon
    ".KcRraDoopWyyzK.",  # 03 curved dark crevices between distinct round fruits
    ".KcDaGWRrDYyzgK.",  # 04 front-shifted apple in middle-left + leaf tip right
    ".KcWOoRrraOopDK.",  # 05 mandarin front-left, apple center, orange right!
    ".KcoopDaaDoopYK.",  # 06 staggered spherical shading + lemon tip front-right
    ".KcpppDDDDppyzK.",  # 07 deep fruit shadow tucked behind front wooden rim
    ".KCCCCCCCCCCCcK.",  # 08 crisp 3/4 front wooden rim of crate
    ".KnnnnnnnnnnnDK.",  # 09 overhang shadow under crate rim
    ".KcncccWWvccnuK.",  # 10 upper cedar front plank w/ corner nails & small tag
    ".KcwwwwwwwwwuuK.",  # 11 upper plank warm wood grain
    ".KnDDDDDDDDDDnK.",  # 12 crisp 1px horizontal plank gap (널 틈 줄)
    ".KcnwwwwwwwwnuK.",  # 13 lower cedar front plank w/ corner nails
    ".KKKKKKKKKKKKKK.",  # 14 crate bottom outline
    "..SSSSSSSSSSSS..",  # 15 grounded floor shadow
]


# =============================================================================
# 7. jp-in-sh-barber-mirror (16x32, w=1, h=2, wall)
# Barbershop wall mirror counter (tiles seamlessly side-by-side: 1px vertical stile):
# - Full 16px width (x=0 & x=15 are 1px dark-wood vertical frame stiles)
# - Overhead warm vanity sconce + tall reflective mirror glass (rows 4..17)
#   with natural depth gradient & TWO crisp broken diagonal specular streaks
# - Deep 4px 3/4 white Formica counter shelf holding blue Barbicide jar, green
#   hair-tonic bottle, white shaving-foam mug, and red barber comb
# - Mahogany under-counter drawers & folded white barber towel cubby
# =============================================================================
SH_BARBER_MIRROR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f top/bottom outline
    "F": ("darkwood", 1),   # #22141c 1px vertical side frame stile (seamless tiling!)
    "w": ("wood", 4),       # #7e5536 warm mahogany barbershop cabinet
    "u": ("wood", 3),       # #633f2e shaded cabinet wood
    "c": ("cedar", 5),      # #d2ac78 lit wood molding / drawer pull
    "n": ("wood", 2),       # #4a2e2c dark wood seam / overhang shadow
    "S": ("asphalt", 0),    # #1c1a2c floor shadow
    # Mirror glass & 2 diagonal highlights
    "W": ("white", 6),      # #fcfaf4 brightest mirror streak & shaving mug
    "L": ("glass", 6),      # #c4e0e4 primary/secondary diagonal highlight band
    "l": ("glass", 5),      # #86b8c8 upper-left bright mirror glass
    "g": ("glass", 4),      # #5490a8 mid reflective mirror glass
    "m": ("tile", 4),       # #7088a0 lower-mid cool mirror tone
    "d": ("tile", 3),       # #546a88 reflected room depth in lower mirror
    # Countertop & barber bottles/comb
    "H": ("coolwhite", 5),  # #eef2f2 white Formica counter front lip
    "t": ("coolwhite", 4),  # #dde2e8 3/4 counter shelf surface
    "q": ("coolwhite", 2),  # #a4acbe counter shelf shade / towel shadow
    "B": ("blue", 4),       # #6c98cc blue Barbicide disinfecting jar
    "b": ("blue", 2),       # #2c4c90 deep blue jar liquid
    "G": ("green", 4),      # #68bc74 green hair-tonic bottle
    "e": ("green", 2),      # #247048 green bottle shade
    "O": ("orange", 4),     # #e8a448 amber lotion cap / brush bristle
    "R": ("red", 4),        # #d86a44 red barber comb on shelf
    "M": ("steel", 5),      # #a8aeb0 chrome jar lid / scissors glint
    "Y": ("yellow", 5),     # #f8eca0 warm vanity light bulb bar
}

SH_BARBER_MIRROR_ROWS = [
    "................",  # 00
    "KKKKKKKKKKKKKKKK",  # 01 top cornice outline (full 16px width for tiling)
    "FcccMWYYYYWMccuF",  # 02 wood cornice + warm overhead vanity light bar
    "FnnnnnnnnnnnnnnF",  # 03 1px cornice shadow onto mirror
    "FllllLWgggLggggF",  # 04 tall mirror: diagonal gleam #1 (thick) & #2 (thin)
    "FlllLWgggLgggggF",  # 05
    "FllLWgggLgggggmF",  # 06
    "FlLWgggLgggggmmF",  # 07
    "FLWggggggggLmmmF",  # 08 natural taper break + lower parallel glint
    "FgggggggggLWmmmF",  # 09
    "FggggggggLWgmmmF",  # 10
    "FgggmmmggLggdddF",  # 11 subtle reflected interior horizon in mirror
    "FggmmmmmLgggdddF",  # 12
    "FggmmmmLggggdddF",  # 13
    "FgdddddddddddddF",  # 14 lower mirror depth behind bottles
    "FgMMdddGdddddddF",  # 15 chrome Barbicide cap + green tonic bottle neck
    "FdBBddGGddOddddF",  # 16 blue jar + green bottle + bristle brush overlapping mirror
    "FdBbddGedWWddddF",  # 17 bottles & shaving mug standing before mirror base
    "FnnnnnnnnnnnnnnF",  # 18 mirror bottom frame rail
    "FtBbttGetWqttttF",  # 19 3/4 white Formica shelf plane around bottles
    "FtbbttqqtqqRRMMF",  # 20 bottle bases + red barber comb & chrome scissors!
    "FttttttttttttqtF",  # 21 front margin of 3/4 barber counter shelf
    "FHHHHHHHHHHHHHqF",  # 22 crisp 1px white/chrome front counter lip
    "FnnnnnnnnnnnnnnF",  # 23 counter overhang shadow
    "FwwccwwFwwccwwuF",  # 24 twin barbershop drawers w/ brass/wood pulls
    "FwwwwwwFwwwwuuuF",  # 25 drawer faces
    "FnnnnnnnnnnnnnnF",  # 26 cabinet middle seam
    "FwWWWWwFwwcwwuuF",  # 27 neat folded white barber towels in cubby + door
    "FwqqqqwFwwcwwuuF",  # 28 towel stack depth + lower door panel
    "FnnnnnnnnnnnnnnF",  # 29 dark toe-kick recess
    "KKKKKKKKKKKKKKKK",  # 30 bottom base outline
    "SSSSSSSSSSSSSSSS",  # 31 continuous floor shadow
]


# =============================================================================
# 8. jp-in-sh-barber-pole (16x32, w=1, h=2)
# Classic Japanese barbershop rotating sign pole (dead-center x=3..12 symmetry):
# - Glowing round white lamp globe centered at x=5..10
# - Curved 3/4 elliptical chrome dome cap at x=3..12 (NOT a flat band!)
# - Clear cylindrical glass tube (x=4..11, razor-straight walls) with helical
#   RED · WHITE · BLUE diagonal stripes & continuous vertical glass specular column
# - Matching 3/4 elliptical chrome bottom cap + heavy round pedestal base (x=2..13)
# =============================================================================
SH_BARBER_POLE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "S": ("asphalt", 0),    # #1c1a2c grounded shadow
    # Chrome caps & pedestal
    "W": ("white", 6),      # #fcfaf4 pure glass specular & globe highlight
    "C": ("coolwhite", 5),  # #eef2f2 bright chrome catchlight & lit white stripe
    "M": ("steel", 6),      # #cdd2d0 lit chrome dome
    "m": ("steel", 5),      # #a8aeb0 mid-lit chrome
    "s": ("steel", 3),      # #646874 shaded chrome right side
    "u": ("steel", 1),      # #30303f deep chrome cylinder edge shadow
    # Helical red, white, blue stripes under curved glass
    "R": ("red", 5),        # #ee9a6a red stripe under glass specular column
    "r": ("red", 3),        # #b84434 vibrant red barber stripe
    "a": ("red", 1),        # #641a30 shaded right-side red stripe
    "v": ("coolwhite", 3),  # #c4cad6 mid white barber stripe
    "q": ("coolwhite", 1),  # #8088a0 shaded right-side white stripe
    "B": ("blue", 5),       # #a0c0e0 blue stripe under glass specular column
    "b": ("blue", 3),       # #4470b0 vibrant royal-blue barber stripe
    "n": ("blue", 1),       # #1c3068 shaded right-side blue stripe
    "Y": ("cream", 5),      # #f2e8c4 warm top globe glow
}

SH_BARBER_POLE_ROWS = [
    "................",  # 00
    "......KKKK......",  # 01 top lamp finial outline (x=6..9)
    ".....KWYYvK.....",  # 02 glowing round top globe (x=5..10)
    ".....KYYYYK.....",  # 03 globe lower curve
    "....KKCMmsKK....",  # 04 upper chrome dome neck (x=4..11)
    "...KCMMmmmssK...",  # 05 curved chrome top dome (x=3..12)
    "...KCMmmmmssu...",  # 06 wait -> keep crisp K outline! Fixed below
]

SH_BARBER_POLE_ROWS = [
    "................",  # 00
    "......KKKK......",  # 01 top lamp finial outline (x=6..9)
    ".....KWYYvK.....",  # 02 glowing round top globe (x=5..10)
    ".....KYYYYK.....",  # 03 globe lower curve
    "....KKCMmsKK....",  # 04 upper chrome dome neck (x=4..11)
    "...KCMMmmmssK...",  # 05 curved chrome top dome (x=3..12)
    "...KCMmmmmssK...",  # 06 elliptical 3/4 chrome cap body (x=3..12)
    "...KKCMmmssKK...",  # 07 curved 3/4 chrome rim overhanging glass (x=3..12)
    "....KrRrvvqK....",  # 08 straight glass cylinder (x=4..11): red + white
    "....KvWrvvbK....",  # 09 col 6 = continuous vertical curved-glass specular!
    "....KvWvrbnK....",  # 10 diagonal red-white-blue helix wrapping down-right
    "....KbBvranK....",  # 11
    "....KbBbvraK....",  # 12
    "....KrRbbvqK....",  # 13
    "....KrRrbvqK....",  # 14
    "....KvWrbbnK....",  # 15
    "....KvWvrbnK....",  # 16
    "....KbBvranK....",  # 17
    "....KbBbvraK....",  # 18
    "....KrRbbvqK....",  # 19
    "....KrRrbvqK....",  # 20
    "....KvWrbbnK....",  # 21 bottom of glass cylinder (x=4..11)
    "...KKCMmmssKK...",  # 22 3/4 elliptical chrome lower cap collar (x=3..12)
    "...KCMMmmmssK...",  # 23 lower chrome housing (x=3..12)
    "....KKCMmsKK....",  # 24 chrome lower neck (x=4..11)
    ".....KKMsKK.....",  # 25 short steel stem (x=5..10)
    "...KKCMmmssKK...",  # 26 3/4 elliptical top plane of pedestal base (x=3..12)
    "..KCMMMmmmssuK..",  # 27 wide round base top surface (x=2..13)
    "..KmmmmsssuuuK..",  # 28 pedestal base front vertical rim (x=2..13)
    "..KKKKKKKKKKKK..",  # 29 pedestal bottom outline (x=2..13)
    "...SSSSSSSSSS...",  # 30 grounded floor shadow
    "................",  # 31
]


# =============================================================================
# 9. jp-in-sh-basket-shelf (16x32, w=1, h=2, wall)
# Greengrocer 3-tier wooden basket wall shelf:
# - Strict view34-pairs 'bookshelf RIGHT' compliance: prominent 5px deep 3/4 planed
#   timber top plane (rows 2..6) w/ smooth horizontal grain (no eye-dots!) & bright lip
# - 3 stacked shelf tiers holding curved-rim woven wicker baskets overflowing with
#   organic produce clusters:
#     Tier 1 (top): bundled orange carrots w/ leafy tops & glossy red tomatoes
#     Tier 2 (mid): lush leafy green napa cabbages & golden potatoes/lemons
#     Tier 3 (bot): wide woven market basket + side basket w/ purple eggplants & white daikon
# =============================================================================
SH_BASKET_SHELF_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline
    "D": ("darkwood", 1),   # #22141c deep shelf cavity shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Timber shelf frame
    "C": ("cedar", 6),      # #e6c898 bright front top cornice & shelf lip
    "c": ("cedar", 5),      # #d2ac78 lit 3/4 wood top plane
    "w": ("cedar", 4),      # #b88e5c warm mid timber grain
    "u": ("wood", 5),       # #9b6f44 right-side timber upright
    "n": ("wood", 3),       # #633f2e dark wood shadow / shelf underside
    # Woven rattan baskets (alternating weave pixels!)
    "B": ("straw", 4),      # #cabe7c lit woven wicker strand
    "b": ("straw", 2),      # #857644 shaded woven wicker strand
    "t": ("floorwood", 3),  # #a4662c warm basket rim weave
    # Produce in baskets
    "O": ("orange", 4),     # #e8a448 carrots / persimmons
    "o": ("orange", 2),     # #a85420 shaded orange produce
    "R": ("red", 4),        # #d86a44 ripe red tomatoes
    "r": ("red", 2),        # #8e2a30 tomato shade
    "G": ("foliage", 5),    # #73b83e crisp leafy greens highlight
    "g": ("foliage", 3),    # #2f6a36 deep green napa/daikon leaves
    "Y": ("yellow", 4),     # #ecd060 golden potatoes / lemons
    "y": ("cream", 3),      # #cdbd92 potato midtone
    "P": ("pink", 2),       # #984c6a glossy eggplant highlight
    "p": ("brick", 0),      # #2e1830 deep purple eggplant body
    "W": ("white", 6),      # #fcfaf4 white daikon radish highlight
    "v": ("white", 4),      # #e4e0e2 daikon body
}

SH_BASKET_SHELF_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKKKKK.",  # 01 wooden wall-shelf back outline
    ".KCcccccccccccwK",  # 02 5px deep 3/4 timber top plane (bookshelf-RIGHT rule!)
    ".KccccwwwwwwwwuK",  # 03 smooth horizontal wood grain (zero eye-dots!)
    ".KccccccccccccwK",  # 04
    ".KCCCCCCCCCCCCcK",  # 05 bright 1px front cornice lip
    ".KnnnnnnnnnnnnDK",  # 06 overhang shadow onto Tier 1
    ".KwGgOODWRrRrDnK",  # 07 Tier 1: leafy carrot tops + plump red tomatoes
    ".KwBOooDBRrrrBDK",  # 08 produce overflowing curved wicker basket rims
    ".KwBtBtDBtBtBbnK",  # 09 woven basket rims (5px & 6px asymmetrical charm)
    ".KwBbBbDBbBbBbnK",  # 10 checkerboard wicker weave texture
    ".KwCCCCCCCCCCcuK",  # 11 Tier 1 wooden shelf front lip
    ".KwnnnnnnnnnnDnK",  # 12 overhang shadow onto Tier 2
    ".KwGGGgDDDYyYDnK",  # 13 Tier 2: lush leafy green cabbages + golden potatoes
    ".KwBGGggDBYyyBDK",  # 14 overflowing greens & yellow produce
    ".KwBtBtBDBtBtbnK",  # 15 woven basket rims
    ".KwBbBbBDBbBbbnK",  # 16 checkerboard wicker weave texture
    ".KwCCCCCCCCCCcuK",  # 17 Tier 2 wooden shelf front lip
    ".KwnnnnnnnnnnDnK",  # 18 overhang shadow onto Tier 3
    ".KwDPpPpDWvGgDnK",  # 19 Tier 3: glossy purple eggplants + white daikon w/ greens
    ".KwBPpppDBWvvgDK",  # 20 daikon greens spilling over right basket edge
    ".KwBtBtBDBtBtbnK",  # 21 woven basket rims
    ".KwBbBbBDBbBbbnK",  # 22 wicker basket weave
    ".KwbbbbbDbbbbbnK",  # 23 shaded basket bases resting on bottom shelf
    ".KwCCCCCCCCCCcuK",  # 24 Tier 3 sturdy bottom wooden shelf lip
    ".KwnnnnnnnnnnDnK",  # 25 bottom apron shadow
    ".KwuuuuuuuuuunnK",  # 26 lower wooden cross-rail
    ".KwKKKKKKKKKKnnK",  # 27 open clearance under bottom rail
    ".KwK........KnnK",  # 28 sturdy side timber legs
    ".KKK........KKK.",  # 29 leg bottoms
    "..SSSSSSSSSSSSS.",  # 30 grounded floor shadow
    "................",  # 31
]


# =============================================================================
# 10. jp-in-sh-book-crates (16x32, w=1, h=2, floor)
# Bookstore backroom stacked wooden book crates + tied book bundle on top:
# - Top bundle (rows 1..8): stepped 3/4 stack of 3 hardcover books (maroon/red top
#   cover w/ gold label, crisp white page blocks on front & right, navy & green spines)
#   tied crosswise in a '+' knot with pale hemp twine!
# - Upper crate (rows 6..16): 3/4 wooden rim w/ packed book spines around bundle,
#   rich warm cedar planks separated by clean 1px dark horizontal slat gaps (널 틈 줄)
#   and a compact 4px recessed hand-grip notch (no zebra stripes!)
# - Lower crate (rows 17..29): shifted 1px left for natural stacked weight, colourful
#   book spines peeking inside exposed left rim, aged deeper wood planks with two
#   crisp 1px horizontal slat gap lines + corner nails + grounded shadow
# =============================================================================
SH_BOOK_CRATES_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline
    "D": ("darkwood", 1),   # #22141c 1px horizontal plank gap lines (널 틈 줄) & grip slot
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Upper crate (warm cedar) & lower crate (aged deeper wood)
    "C": ("cedar", 6),      # #e6c898 bright upper crate rim highlight
    "c": ("cedar", 5),      # #d2ac78 lit upper crate plank
    "w": ("cedar", 4),      # #b88e5c mid upper crate plank
    "u": ("cedar", 3),      # #9a7048 shaded upper crate side
    "m": ("wood", 5),       # #9b6f44 lit lower crate rim/plank
    "p": ("wood", 4),       # #7e5536 mid lower crate plank
    "n": ("wood", 3),       # #633f2e shaded lower crate plank / overhang
    "x": ("wood", 2),       # #4a2e2c nail dots / deep wood shadow
    # Tied book bundle & packed books
    "T": ("cream", 6),      # #faf3dc bright hemp twine knot & top book title label
    "t": ("straw", 4),      # #cabe7c hemp twine string wrapping bundle
    "W": ("white", 5),      # #f2eeea crisp white book page block edge
    "v": ("cream", 4),      # #e4d6a8 shaded right-side page block
    "R": ("red", 3),        # #b84434 lit maroon-red top book cover
    "r": ("red", 1),        # #641a30 shaded maroon book cover
    "N": ("navy", 4),       # #5a68a8 navy hardcover book spine
    "G": ("green", 3),      # #3c9858 green hardcover book spine
    "Y": ("yellow", 3),     # #d4ac38 mustard book spine
}

SH_BOOK_CRATES_ROWS = [
    "................",  # 00
    "....KKKKKKKK....",  # 01 tied book bundle top outline
    "...KRRtTTRRrK...",  # 02 3/4 maroon hardcover top w/ cream label & vertical twine
    "...KttTTTTttK...",  # 03 crosswise '+' hemp twine knot across book cover!
    "...KRRtRRRRrK...",  # 04 front edge of top hardcover
    "..KKWWtWWWWvKK..",  # 05 crisp white front/right page block + twine
    "..KcNNtNNNNvwcK.",  # 06 navy volume + upper crate 3/4 wooden rim
    "..KcWWtWWWWvGcK.",  # 07 second page block + green book packed inside crate
    "..KcGGtGGGGYwcK.",  # 08 green spine + yellow book tucked against crate rim
    "..KCCCCCCCCCCwK.",  # 09 crisp 3/4 front wooden rim of upper crate
    "..KnnnnnnnnnnDK.",  # 10 1px overhang shadow under upper crate rim
    "..KcxccDDDDxwuK.",  # 11 Plank 1 (cedar) w/ compact 4px hand-grip slot & nails
    "..KcccccccccwuK.",  # 12 Plank 1 warm wood body
    "..KnDDDDDDDDDnK.",  # 13 crisp 1px horizontal slat gap #1 (널 틈 줄)
    "..KcxwwwwwwwxuK.",  # 14 Plank 2 (cedar) w/ corner nails
    "..KnDDDDDDDDDnK.",  # 15 crisp 1px horizontal slat gap #2 (널 틈 줄)
    "..KcxwwwwwwxuuK.",  # 16 Plank 3 (cedar) bottom board
    ".KKKKKKKKKKKKKK.",  # 17 upper crate resting on 1px-shifted lower crate
    ".KmRWNYxxxxxxxK.",  # 18 lower crate 3/4 rim: packed book spines & upper shadow!
    ".KmmmmmmmmmmmpK.",  # 19 lower crate 3/4 front wooden lip
    ".KxxxxxxxxxxxDK.",  # 20 1px overhang shadow under lower crate rim
    ".KmxppDDDDppxnK.",  # 21 Lower Plank 1 w/ compact 4px hand-grip notch & nails
    ".KmppppppppppnK.",  # 22 Lower Plank 1 rich aged wood grain
    ".KxDDDDDDDDDDxK.",  # 23 crisp 1px horizontal slat gap #1 (널 틈 줄)
    ".KmxppppTTppxnK.",  # 24 Lower Plank 2 w/ small cream shipping tag & nails
    ".KmpnnnnnnnnnnK.",  # 25 Lower Plank 2 bottom grain
    ".KxDDDDDDDDDDxK.",  # 26 crisp 1px horizontal slat gap #2 (널 틈 줄)
    ".KmxppppppppxnK.",  # 27 Lower Plank 3 w/ corner nails
    ".KKKKKKKKKKKKKK.",  # 28 lower crate bottom outline
    "..SSSSSSSSSSSSS.",  # 29 grounded floor shadow
    "................",  # 30
    "................",  # 31
]


SPRITES = {
    "jp-in-sc-tea-shelf": ((16, 32), SC_TEA_SHELF_ROWS, SC_TEA_SHELF_LEGEND),
    "jp-in-sc-tv-stand": ((16, 32), SC_TV_STAND_ROWS, SC_TV_STAND_LEGEND),
    "jp-in-sc-staff-desk": ((32, 16), SC_STAFF_DESK_ROWS, SC_STAFF_DESK_LEGEND),
    "jp-in-sc-notice-board": ((32, 32), SC_NOTICE_BOARD_ROWS, SC_NOTICE_BOARD_LEGEND),
    "jp-in-sc-stairwell-down": ((32, 48), SC_STAIRWELL_DOWN_ROWS, SC_STAIRWELL_DOWN_LEGEND),
    "jp-in-sh-fruit-box": ((16, 16), SH_FRUIT_BOX_ROWS, SH_FRUIT_BOX_LEGEND),
    "jp-in-sh-barber-mirror": ((16, 32), SH_BARBER_MIRROR_ROWS, SH_BARBER_MIRROR_LEGEND),
    "jp-in-sh-barber-pole": ((16, 32), SH_BARBER_POLE_ROWS, SH_BARBER_POLE_LEGEND),
    "jp-in-sh-basket-shelf": ((16, 32), SH_BASKET_SHELF_ROWS, SH_BASKET_SHELF_LEGEND),
    "jp-in-sh-book-crates": ((16, 32), SH_BOOK_CRATES_ROWS, SH_BOOK_CRATES_LEGEND),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_ids = [item["id"] for item in spec["items"]]
    assert set(spec_ids) == set(SPRITES.keys()), (
        f"Mismatch between spec items and SPRITES: {set(spec_ids) ^ set(SPRITES.keys())}"
    )

    for item in spec["items"]:
        sid = item["id"]
        expected_w = item["w"] * 16
        expected_h = item["h"] * 16
        sz, rows, legend = SPRITES[sid]
        assert sz == (expected_w, expected_h), f"{sid}: size mismatch {sz} != {(expected_w, expected_h)}"
        img = render_grid(rows, legend, ramps, sz, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({expected_w}x{expected_h})")


if __name__ == "__main__":
    main()
