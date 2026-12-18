#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b07 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is hand-authored via explicit pixel grids (zero box34/framed_rect templates),
following Form-Class Physical-Depth 3/4 orthographic perspective (strict parallel projection,
zero 1-point trapezoid or isometric distortion), top-left specular lighting, rich hospital &
kindergarten storytelling details, material weathering/rust, and grounded shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = (HERE / "../../../../..").resolve()
SPEC_PATH = HERE / "jp_city-b07.json"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b07_out"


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
# 1. jp-in-gy-drawing-board (32x32, w=2, h=2)
# Kindergarten freestanding wooden-framed cork bulletin board on parallel T-feet:
# - 3/4 wooden top frame header (y=2..5): 2px lit cedar top plane + 1px crisp
#   front eave lip + deep recessed overhang shadow cast onto warm corkboard.
# - Textured warm cork interior (x=4..27, y=6..20) displaying 5 colorful kids'
#   construction-paper artworks pinned with colored pushpins (NO people, NO text):
#   (1) Upper-left white sheet: bright golden sun & radiating orange rays (red pin)
#   (2) Upper-center sky sheet: pink 4-petal blossom + yellow core + green stem (yellow pin)
#   (3) Upper-right cream sheet: overlapping red, blue & green circles (blue pin)
#   (4) Lower-left mint sheet: red tulip blossom & green leaves (green pin)
#   (5) Lower-right yellow & cream sheets: concentric color rings & circles (red/blue pins)
# - Protruding 3/4 wooden crayon tray ledge (y=21..24) holding colorful crayons,
#   supported by twin wide, sturdy parallel 3/4 wooden T-stand feet (y=25..30).
# =============================================================================
DRAWING_BOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp dark outline
    "D": ("darkwood", 1),    # #22141c deep frame recess / overhang shadow
    "S": ("asphalt", 0),     # #1c1a2c grounded floor shadow
    # Cedar / warm wood frame & parallel 3/4 T-legs
    "E": ("cedar", 6),       # #e6c898 bright top-left specular wood bevel
    "C": ("cedar", 5),       # #d2ac78 lit 3/4 top wood plane
    "c": ("cedar", 4),       # #b88e5c mid-light cedar frame
    "w": ("cedar", 3),       # #9a7048 mid cedar post / tray lip
    "u": ("cedar", 2),       # #7a543e shaded right wood frame & legs
    "v": ("cedar", 1),       # #5a3b38 deep wood bevel / underside
    # Warm speckled corkboard surface
    "f": ("floorwood", 4),   # #c48a48 lit cork speckle
    "b": ("floorwood", 3),   # #a4662c mid warm corkboard base
    "n": ("soil", 3),        # #7e5c44 darker cork grain / paper drop shadow
    "m": ("straw", 3),       # #aa9c5c warm tan cork fleck
    # Construction paper sheets
    "W": ("white", 6),       # #fcfaf4 crisp white drawing paper
    "q": ("white", 4),       # #e4e0e2 shaded white paper edge
    "Q": ("cream", 6),       # #faf3dc warm cream paper
    "L": ("blue", 5),        # #a0c0e0 pale sky-blue construction paper
    "A": ("teal", 5),        # #a4dcc0 pale mint construction paper
    # Kids' drawings & pushpins (sun, flowers, color circles - zero people/letters)
    "R": ("red", 4),         # #d86a44 bright red pushpin / tulip / circle
    "r": ("red", 3),         # #b84434 deep red petal / circle
    "O": ("orange", 4),      # #e8a448 orange sun rays / ring
    "o": ("orange", 3),      # #d07a2c warm orange sun rim
    "Y": ("yellow", 5),      # #f8eca0 bright yellow pushpin / flower core
    "y": ("yellow", 4),      # #ecd060 golden sun disc / yellow paper
    "G": ("foliage", 5),     # #73b83e bright green leaf / circle
    "g": ("green", 3),       # #3c9858 rich green stem / pushpin
    "B": ("blue", 4),        # #6c98cc bright blue pushpin / circle
    "l": ("blue", 3),        # #4470b0 deep blue circle arc
    "P": ("pink", 4),        # #e09aa8 bright pink flower petal
    "k": ("pink", 3),        # #c47088 deep pink flower petal
}

DRAWING_BOARD_ROWS = [
    "................................",  # 00
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 01 chamfered top wooden frame back edge
    ".KEEEEEEEEECCCCCCCCCCCCCCCCCcuK.",  # 02 3/4 top wood header plane row 1
    ".KCCCCCCCcccccccccccccccccwwuuK.",  # 03 3/4 top wood header plane row 2
    ".KwwwwwwwwwwwwwwwwwwwwwwwwuuuvK.",  # 04 crisp front vertical lip of top frame!
    ".KcwDDDDDDDDDDDDDDDDDDDDDDDDuuK.",  # 05 deep overhang shadow cast onto cork!
    ".KcwDbfmbbfbmfbfbmfbmfbfbmfbuuK.",  # 06 upper cork grain
    ".KcwDbWWWRWWwbLLLBYLLfbQQBQQnuK.",  # 07 3 upper sheets pinned with R, Y, B pins!
    ".KcwDbWWOyOWwnLLLPPLLnQQRrWWnuK.",  # 08 sun top ray | pink flower top | red circle
    ".KcwDbWOyyyOWnLLPYkPLnQRRllWnuK.",  # 09 golden sun disc | flower core | red+blue circles
    ".KcwDbWwoyowWnLLLPPLLnQWllGGnuK.",  # 10 sun rays | lower petals | blue+green circles
    ".KcwDbWWqOqqWnLLLgGLlnQWWGGqnuK.",  # 11 sun bottom ray | stem+leaf | green circle
    ".KcwDbnnnnnnnfnnnnnnnnfnnnnnnuK.",  # 12 crisp 1px paper drop shadows on cork
    ".KcwDbfbmfbmfbfbmfYRmfbmfbfbuuK.",  # 13 mid cork + pushpin top for lower sheet
    ".KcwDbAAgAAAfbmfbYYYYYfbQBOQnuK.",  # 14 lower-left mint sheet | yellow & cream sheets
    ".KcwDbAARrRAwnbfbYOOOYnbQOOQnuK.",  # 15 red tulip | orange circle ring | orange dot
    ".KcwDbAARrrAwnfmbYOyOYnbQGBQnuK.",  # 16 tulip blossom | concentric color ring | dots
    ".KcwDbAAGgGAwnbfbYOOOYnbQBBQnuK.",  # 17 tulip leaves | lower ring | blue circle
    ".KcwDbAAAggAwnmfbYYYYYnbqqqqnuK.",  # 18 tulip stem | yellow sheet bottom
    ".KcwDbnnnnnnnfbfnnnnnnfbmfbfuuK.",  # 19 paper drop shadows on cork
    ".KcwDbfmbbfbmfbfbmfbmfbfbmfbuuK.",  # 20 lower cork margin
    ".KcwEEEEEEEECCCCCCCCCCCCCCccuuK.",  # 21 protruding 3/4 crayon tray top back edge
    ".KEECCRRYCCCCGGCCBBCCCCOOccwuuK.",  # 22 3/4 tray top plane with colorful crayons!
    ".KwwwwwwwwwwwwwwwwwwwwwwwwuuuvK.",  # 23 tray front vertical lip
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 24 lower frame underside outline
    "..KCuK..KCCuK......KCCuK..KCuK..",  # 25 rear stabilizer pads + upright leg posts
    "..KwuKKKKcwuK......KcwuKKKKwuK..",  # 26 3/4 horizontal T-base bar connecting front-back
    "..KEEECCCcwuK......KEEECCCcwuK..",  # 27 wide sturdy 3/4 wooden T-foot top planes!
    "..KwwwwwwuuvK......KwwwwwwuuvK..",  # 28 wooden T-foot front vertical lips
    "..KKKKKKKKKKKSSSSSSKKKKKKKKKKK..",  # 29 grounded foot outlines + under-board shadow
    "...SSSSSSSSSSSSSSSSSSSSSSSSSS...",  # 30 soft grounded shadow
    "................................",  # 31
]


# =============================================================================
# 2. jp-in-h2-railing (16x16, w=1, h=1)
# Modern Japanese mansion balcony railing (concrete base curb + tempered glass):
# - Seamlessly tileable horizontally (x=0..15) so a single row closes a balcony!
# - Brushed aluminum/steel top handrail (y=1..3): 2px 3/4 top face + front lip.
# - Translucent blue-teal tempered glass panel (y=4..8): diagonal sky specular
#   streaks, framed by vertical steel mullion edges (x=0, x=15) & bottom channel.
# - Continuous 3/4 concrete parapet curb (y=9..15): 3px lit 3/4 top sill + front
#   chamfer lip + 3px weathered vertical concrete face (seamless across tiles!).
# =============================================================================
RAILING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp dark outline / base seam
    "k": ("kuro", 2),        # #2f2e42 dark glass-channel rubber gasket
    # Brushed steel handrail & side mullions
    "M": ("steel", 6),       # #cdd2d0 bright top handrail specular glint
    "s": ("steel", 5),       # #a8aeb0 lit brushed aluminum handrail top
    "g": ("steel", 4),       # #848a92 mid steel handrail lip / mullion
    "d": ("steel", 3),       # #646874 shaded steel mullion edge
    "z": ("steel", 2),       # #484a58 dark steel post underside
    # Tempered architectural balcony glass
    "G": ("glass", 6),       # #c4e0e4 bright diagonal sky reflection streak
    "h": ("glass", 5),       # #86b8c8 soft diagonal glass sheen
    "b": ("glass", 4),       # #5490a8 mid translucent balcony glass
    "t": ("glass", 3),       # #346a86 deeper teal-blue tempered glass
    "n": ("glass", 2),       # #224868 shaded lower glass near curb
    # Concrete base parapet curb (continuous 3/4 top sill + vertical front face)
    "C": ("concrete", 6),    # #e6e2d0 bright concrete sill front lip highlight
    "c": ("concrete", 5),    # #cdc8ba lit 3/4 concrete curb top plane
    "m": ("concrete", 4),    # #b0aaa6 mid concrete front face
    "p": ("concrete", 3),    # #908a94 weathered lower concrete face
    "q": ("concrete", 2),    # #706a80 subtle concrete joint / lower bevel
    "v": ("pavement", 1),    # #403a56 dark concrete base chamfer
}

RAILING_ROWS = [
    "................",  # 00
    "KKKKKKKKKKKKKKKK",  # 01 continuous top handrail back outline
    "gMMMMssssssMMssd",  # 02 3/4 brushed aluminum top rail plane
    "zggggggggggggddz",  # 03 handrail front lip & underside bevel
    "gtbbGhbbbbtbbGhd",  # 04 tempered glass upper band + diagonal glints
    "gbbhGbbbbbbbhGbd",  # 05 diagonal glass sky reflections
    "gbbGhbbtbbbbGhbd",  # 06 mid translucent glass panel
    "gbhGbbbtbbbhGbbd",  # 07 diagonal reflection continuation
    "gGhbttnnttGhbnnd",  # 08 lower glass shading toward sill
    "cccccccccccccccm",  # 09 3/4 concrete curb back sill behind glass shoe
    "czkkskkkkkkkskkm",  # 10 glass clamping channel recessed in 3/4 concrete top!
    "CCCCCCCCCCCCCCcc",  # 11 crisp continuous sunlit front lip of concrete curb!
    "mmmmpmmmmmmpmmmq",  # 12 vertical concrete front face (seamless + 1px joint q)
    "pppppqppppppppqq",  # 13 vertical concrete front face (weathered grain)
    "vvvvvvvvvvvvvvvv",  # 14 continuous concrete base shadow chamfer
    "KKKKKKKKKKKKKKKK",  # 15 grounded balcony slab seam
]


# =============================================================================
# 3. jp-in-hp-curtain-torn (16x32, w=1, h=2)
# Abandoned hospital mobile privacy curtain screen (half-torn, impassable):
# - Rusted tubular steel rolling frame (x=2..13, y=2..29): top rail with metal
#   curtain rings; right side (x=9..12) stripped bare except one distinct torn
#   shred dangling from a ring at x=9..10, cleanly separated from the bare
#   rusted right vertical pole (x=12..13)!
# - Left half (x=2..8, y=5..21): yellowed, faded pale-green hospital curtain
#   hanging in pleated folds, punctured by dark torn holes, brownish stains,
#   and splitting into uneven ragged strips at the bottom.
# - Twin strictly parallel 3/4 front-to-back T-feet on small caster wheels.
# =============================================================================
CURTAIN_TORN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & torn hole shadow
    "S": ("asphalt", 0),     # #1c1a2c grounded caster shadow
    "w": ("asphalt", 2),     # #3a3848 dark rubber caster wheel
    # Rusted steel frame & curtain rings
    "M": ("steel", 6),       # #cdd2d0 bright steel rail highlight / ring glint
    "s": ("steel", 4),       # #848a92 mid steel tubing
    "d": ("steel", 3),       # #646874 shaded steel pole
    "z": ("steel", 2),       # #484a58 dark steel frame underside
    "R": ("cha", 4),         # #95593f orange-brown rust patch on frame
    "r": ("cha", 3),         # #77423a dark rust corrosion on steel
    # Yellowed, faded hospital pale-green curtain fabric + stains
    "G": ("midori", 7),      # #d0dcb8 pale faded green pleat highlight
    "g": ("midori", 6),      # #a8c49a faded hospital green mid-light
    "m": ("midori", 5),      # #7ea67e shaded hospital green fold valley
    "f": ("midori", 4),      # #588868 deep pleat crease
    "e": ("midori", 3),      # #3d6a5a dark inner fold / tattered edge
    "Y": ("straw", 5),       # #e4dca4 yellowed sun-bleached fabric patch
    "y": ("straw", 4),       # #cabe7c dingy yellowed stain on curtain
    "u": ("straw", 3),       # #aa9c5c aged brownish-yellow grime
    "b": ("soil", 3),        # #7e5c44 dark dried stain spot
}

CURTAIN_TORN_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKKK..",  # 02 top rail upper outline
    ".KMMsMRssMsMssK.",  # 03 rusted steel top bar + curtain ring glints
    ".KzKMKMKMKMKzdK.",  # 04 curtain rings along rail (rightmost ring empty!)
    "..KGYgYmKgyK.dK.",  # 05 gathered left curtain | small torn shred on ring | pole
    "..KGmgYmKyeK.dK.",  # 06 pleated folds | tattered scrap clinging to ring | gap + pole
    "..KGmgybKKK.KdK.",  # 07 dark grime stain left | scrap outline ends | bare pole
    "..KYmfGgmfK.KRK.",  # 08 yellowed fold + vertical pleats | rust on right pole
    "..KymKggyeK.KdK.",  # 09 small torn hole (K) in curtain
    "..KGmKKmbuK.KdK.",  # 10 wider jagged hole + dark stain edge
    "..KGmgYgmfK.KrK.",  # 11 pleated folds continuing below hole
    "..KYmgygmeK.KdK.",  # 12 yellowed sun-bleached fabric
    "..KGmfGgmfK.KsK.",  # 13 crisp vertical hospital curtain pleats
    "..KgmbugmeK.KdK.",  # 14 lower stain spot
    "..KGmgyKmfK.KRK.",  # 15 lower snag tear (K)
    "..KYmfGKyeK.KdK.",  # 16 split tear widening near bottom
    "..KGmgYKefK.KdK.",  # 17 curtain splitting into two ragged tongues!
    "..KgmeK.KeK.KrK.",  # 18 gap between two hanging fabric strips
    "..KGmfK.KK..KdK.",  # 19 right tattered tongue ends; left strip hangs lower
    "..KYeK......KdK.",  # 20 loose tattered tail on left
    "..KdK.......KdK.",  # 21 left frame pole emerges below torn curtain
    "..KRKKKKKKKKKRK.",  # 22 lower stabilizer crossbar upper outline
    "..KssRssssRssdK.",  # 23 lower rusted steel crossbar
    ".KMsK.......KMsK",  # 24 parallel 3/4 T-foot rear ends
    ".KwdK.......KwdK",  # 25 rear caster wheels (higher y = further back)
    ".KsRK.......KsRK",  # 26 3/4 front-to-back steel foot bars
    ".KMsK.......KMsK",  # 27 front end of parallel T-feet
    ".KwdK.......KwdK",  # 28 front caster wheels (lower y = closer forward)
    ".KKKKSSSSSSSKKKK",  # 29 grounded wheel outlines + frame shadow
    "..SSSSSSSSSSSS..",  # 30 soft grounded shadow
    "................",  # 31
]


# =============================================================================
# 4. jp-in-hp-debris (16x32, w=1, h=2)
# Abandoned hospital collapsed concrete, ceiling-board & rusted rebar pile:
# - Modeled directly on user-approved pilot gold `jp-in-as-debris (16x32)`!
# - Twisted rusted orange-brown steel rebar rods jutting upward (y=2..9) & left.
# - Organic asymmetrical mound silhouette (wider base, narrower top) of layered
#   3/4 broken concrete chunks & perforated white hospital ceiling tile slabs!
# =============================================================================
DEBRIS_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & deep rubble crevices
    "S": ("asphalt", 0),     # #1c1a2c grounded shadow
    "a": ("asphalt", 1),     # #2a2838 deep shadowed rubble underside
    # Rusted twisted rebar rods
    "R": ("rooftile", 5),    # #e0a04c bright orange-rust highlight on rebar
    "r": ("rooftile", 4),    # #c67832 mid rust steel rebar
    "b": ("brick", 3),       # #893437 dark oxidized red-brown rebar
    "u": ("cha", 2),         # #5a2e33 deep rust shadow
    # Broken white/coolwhite perforated hospital ceiling board fragments
    "W": ("white", 6),       # #fcfaf4 bright top edge of broken ceiling tile
    "w": ("coolwhite", 4),   # #dde2e8 lit 3/4 top plane of ceiling tile
    "l": ("coolwhite", 3),   # #c4cad6 mid ceiling tile + acoustic dot texture
    "i": ("coolwhite", 1),   # #8088a0 fractured thickness of ceiling board
    # Chunky broken concrete blocks (3/4 top plane + craggy vertical front face)
    "C": ("concrete", 6),    # #e6e2d0 bright chipped concrete top edge
    "c": ("concrete", 5),    # #cdc8ba lit 3/4 concrete chunk top face
    "m": ("concrete", 4),    # #b0aaa6 mid concrete slab top
    "p": ("concrete", 3),    # #908a94 vertical fractured concrete face
    "q": ("concrete", 2),    # #706a80 shaded concrete fracture
    "v": ("pavement", 2),    # #5a546c dark concrete block side bevel
    "x": ("pavement", 1),    # #403a56 deep concrete crevice face
}

DEBRIS_ROWS = [
    "................",  # 00
    "................",  # 01
    "....KK..........",  # 02 bent rebar tip jutting up-left
    "...KRrK....KK...",  # 03 rusted rebar rod + second shorter rod tip
    "...KrbK...KRbK..",  # 04 twin twisted rebar rods
    "....KrbK..KbuK..",  # 05 angled rebar descending into rubble
    "...KKruKKKKbKK..",  # 06 upper concrete chunk outline around rebar
    "..KCCcmmKKWwwlK.",  # 07 upper-left concrete top | tilted ceiling tile top
    "..KcmppqKKwlwlK.",  # 08 concrete thickness | perforated acoustic ceiling tile
    "..KpqvxKKKKiiqK.",  # 09 craggy underside + ceiling board snap edge
    "..KKxxKCCCCKKK..",  # 10 staggered inward neck before central slab
    ".KWWwlKCCccmmmK.",  # 11 broken ceiling tile left | wide 3/4 concrete top face
    ".KwlwlKCcmppppK.",  # 12 acoustic dots | thick concrete front lip
    ".KiiixKKpqvvxxK.",  # 13 snapped tile edge | fractured concrete face
    "..KKKCCCmmmmKK..",  # 14 organic notch between tiers
    "KKRRKCCccccmmqK.",  # 15 bent rust rebar poking left + wide 3/4 slab top
    "KrrbuKmmmmpppqK.",  # 16 rebar shadow + sunlit slab chamfer
    ".KKKKpqvvvxxxqK.",  # 17 deep craggy concrete front thickness
    "..KKWWwwwwlKKK..",  # 18 lower broken hospital ceiling panel wedged in pile
    "..KCKwlwlwKCCmK.",  # 19 asymmetrical rubble contour
    ".KCCmKiiiiKCcmK.",  # 20 wider base boulders emerging left & right
    ".KmpqKKKKKKmpvK.",  # 21 deep rubble crevices separating chunks
    ".KvxKCCCCCCKvxKK",  # 22 foreground heavy concrete chunk + right rubble spur
    "..KKKCCccmmKKCmK",  # 23 foreground chunk lit top + loose right stone
    ".KCCKmmpppvKKpvK",  # 24 scattered left pebble + foreground block + right stone
    ".KcpKpqvxxxKaaKK",  # 25 thick vertical fractured front faces
    ".KvxKKaaaaaKKSS.",  # 26 dark recessed base crevices
    "..KKKKKKKKKKSS..",  # 27 grounded organic rubble base outline
    "...SSSSSSSSSS...",  # 28 cast floor shadow
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 5. jp-in-hp-item-keybox (16x32, w=1, h=2, kind="hang", place="roof")
# Wall-mounted open steel nurse-station key cabinet (treasure/clue spot):
# - Steel cabinet box (x=1..10, y=5..24): top mounting tabs, 3px 3/4 steel top
#   plane + rust spot + recessed dark interior with TWO horizontal hook rails.
# - Upper rail: red-tagged steel key & blue-tagged steel key.
# - Lower rail: green-tagged key & a GLEAMING BRASS KEY (classic round bow with
#   dark eyelet + bright gold shaft + toothed bit!) that gleams clearly!
# - Hinged steel door (x=11..14, y=7..26) swung open forward-right in smooth
#   3/4 profile with inner cream index card & lock latch!
# =============================================================================
KEYBOX_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & deep cabinet interior shadow
    "k": ("kuro", 1),        # #201e30 recessed cabinet backplate
    "S": ("asphalt", 1),     # #2a2838 wall cast shadow under cabinet & open door
    # Painted / rusted hospital steel cabinet & open door
    "M": ("steel", 6),       # #cdd2d0 bright steel top-left edge & hook glint
    "s": ("steel", 5),       # #a8aeb0 lit 3/4 cabinet top plane & silver key
    "g": ("steel", 4),       # #848a92 mid steel cabinet bezel & open door inner face
    "d": ("steel", 3),       # #646874 shaded steel side & hook bar
    "n": ("cha", 4),         # #95593f rust corrosion spot on steel cabinet
    # Colored plastic key tags inside cabinet
    "R": ("red", 4),         # #d86a44 red plastic key tag
    "B": ("blue", 4),        # #6c98cc blue plastic key tag
    "T": ("teal", 4),        # #6cbca0 mint/green plastic key tag
    # Gleaming brass key (focal treasure highlight!)
    "Y": ("yellow", 5),      # #f8eca0 specular brass key glint
    "y": ("yellow", 4),      # #ecd060 bright golden brass key bow & teeth
    "o": ("yellow", 3),      # #d4ac38 rich brass key shaft
    # Inner door index card
    "W": ("cream", 5),       # #f2e8c4 aged paper index label inside open door
    "p": ("cream", 3),       # #cdbd92 ruled line hint on door label (no text)
}

KEYBOX_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "..KK......KK....",  # 05 top wall-mounting bracket tabs
    ".KMMMMMMMMssK...",  # 06 3/4 cabinet top plane back edge
    ".KMsssssssnssKK.",  # 07 3/4 cabinet top face (3px deep!) + door hinge top
    ".KggggggggddKMsK",  # 08 cabinet top front lip | open door 3/4 top edge
    ".KgKKKKKKKKdKgdK",  # 09 recessed interior top shadow | open door upper inner
    ".KgKkkkkkkkKMWdK",  # 10 dark interior cavity | hinge + inner door index card
    ".KgKddddddkKgpdK",  # 11 upper horizontal metal hook bar | door card
    ".KgKdRkdBdkKgWdK",  # 12 red key tag & blue key tag hanging on hooks
    ".KgKksKksKkKgpdK",  # 13 small steel keys dangling from tags
    ".KgKksKksKkKggdK",  # 14 key shafts & teeth
    ".KgKkkkkkkkKggnK",  # 15 gap between upper and lower key tiers + door rust
    ".KgKddddddkKgMdK",  # 16 lower horizontal hook bar + inner door lock latch (M)
    ".KgKdTkYYYYKggdK",  # 17 teal key tag left | gleaming brass key bow top!
    ".KgKksKYkkYKgWdK",  # 18 steel key left | round gold key bow with dark eyelet!
    ".KgKkkKkYYoKgpdK",  # 19 brass key collar & gleaming shaft
    ".KgKkkkkkYyKggdK",  # 20 brass key shaft + upper bit tooth!
    ".KgKkkkkkYoKggdK",  # 21 brass key tip + lower bit tooth!
    ".KgKKKKKKKKKggdK",  # 22 bottom inner cabinet sill
    ".KggggnggggddgdK",  # 23 cabinet lower front bezel with rust spot
    ".KKKKKKKKKKKggdK",  # 24 cabinet bottom outline | open door extends lower in 3/4
    "..SSSSSSSSSKddK.",  # 25 wall shadow under cabinet | open door bottom corner
    "...........KKK..",  # 26 open door bottom outline
    "............SS..",  # 27 door wall cast shadow
    "................",  # 28
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 6. jp-in-hp-item-records (16x32, w=1, h=2)
# Open corrugated cardboard archive box packed front-to-back with yellowed
# medical record folders & color-tabbed chart binders (zero text):
# - Distinct rectangular/tilted file folders stacked in 3 layered 3/4 depth
#   rows inside the box throat (y=7..15): raised back cardboard flap behind,
#   stepped red/blue/teal index tabs, crisp dark separation lines between files,
#   and two angled cream folders jutting up on left-center & right!
# - Outward-folded left & right side flaps (x=1..2, x=13..14) + front cardboard
#   flap folded forward-down (y=16..18) casting a dark shadow onto the box front!
# - Kraft cardboard front face with dark oval carry-handle hole & damp stains.
# =============================================================================
RECORDS_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & hand-grip cutout cavity
    "D": ("darkwood", 1),    # #22141c deep shadow between folders & under front flap
    "S": ("asphalt", 0),     # #1c1a2c grounded floor shadow
    # Corrugated kraft cardboard box & 4 open flaps
    "E": ("cedar", 6),       # #e6c898 bright cardboard flap top-left highlight
    "C": ("cedar", 5),       # #d2ac78 lit kraft cardboard flap / front face
    "c": ("cedar", 4),       # #b88e5c mid kraft cardboard
    "w": ("cedar", 3),       # #9a7048 shaded cardboard right bevel / inner back flap
    "u": ("cedar", 2),       # #7a543e dark damp stain / corrugated shadow
    "v": ("wood", 2),        # #4a2e2c deep box crease / damp corner
    # Yellowed medical record folders & color-coded binder spines (no text)
    "W": ("cream", 6),       # #faf3dc bright top edge of jutting clue folder
    "Q": ("cream", 5),       # #f2e8c4 yellowed manila record folder face
    "p": ("cream", 4),       # #e4d6a8 aged cream folder midtone
    "m": ("straw", 4),       # #cabe7c darker aged manila divider
    "B": ("blue", 4),        # #6c98cc faded blue medical binder spine
    "b": ("blue", 3),        # #4470b0 shaded blue binder
    "R": ("red", 4),         # #d86a44 red urgent-record index tab
    "G": ("teal", 4),        # #6cbca0 hospital green chart index tab
    "T": ("straw", 5),       # #e4dca4 pale packing-tape strip on box
}

RECORDS_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "........KKKKK...",  # 06 tall angled clue folder top edge (right-center)
    "....KKKKWWWWpK..",  # 07 2nd jutting folder left + bright clue folder right!
    "..KKQQQRKQQppK..",  # 08 red index tab on left folder | crisp vertical divider K
    "..KwKQQpKWWppKK.",  # 09 raised back cardboard flap (w) + twin jutting folders
    ".KKwDDDDKDDDDwK.",  # 10 dark horizontal divider separating mid file row!
    "KECwKBBWWWWGmwKK",  # 11 left open flap | blue binder + white chart + green tab
    "KCcDKbbQQppGmmCK",  # 12 packed mid-row medical folders | right open side flap
    "KcwDDDDDDDDDDcwK",  # 13 dark divider separating foreground file row!
    ".KKwKWWWWmRQQDK.",  # 14 foreground row of folders + red tab inside box throat
    "..KKKKKKKKKKKK..",  # 15 front box rim crease where front flap folds forward
    ".KEEEEEEECCCCcK.",  # 16 front cardboard flap folded forward & downward
    ".KCCCCcccccwwwK.",  # 17 lit surface of overhanging front flap
    ".KccccccccwwwwK.",  # 18 lower lip of overhanging front flap
    "..KDDDDDDDDDDuK.",  # 19 crisp dark cast shadow under folded front flap!
    "..KCccccTcccwuK.",  # 20 box front face + torn vertical tape strip (T)
    "..KCccKKKKccwuK.",  # 21 dark oval carry-handle cutout top
    "..KCcKDDDDKcwvK.",  # 22 deep carry-handle hole showing dark interior
    "..KCccKKKKccwuK.",  # 23 carry-handle cutout bottom rim
    "..KCccccccccwuK.",  # 24 corrugated kraft front panel
    "..KCcccucuuuwvK.",  # 25 damp water-stained lower cardboard texture
    "..KccuuuuuuvvvK.",  # 26 weathered damp bottom edge + right 2px bevel
    "..KKKKKKKKKKKK..",  # 27 grounded box base outline
    "...SSSSSSSSSSSS.",  # 28 grounded floor shadow
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 7. jp-in-hp-iv-stand (16x32, w=1, h=2)
# Rusted metal hospital IV drip stand:
# - Symmetrical twin curved ram's-horn hooks at top (y=2..5, x=3..12).
# - Shriveled, crumpled empty IV fluid bag (x=2..6, y=5..12) hanging on the left
#   hook (pinched waist + translucent plastic sheen + aged yellow tint) with a
#   dangling drip chamber & loose looping IV tube (y=13..20)!
# - Central telescopic steel pole (x=7..9, y=4..25) with rust patches & locking
#   collar knob at y=14..15.
# - 5-caster star base rendered in 3/4 elliptical depth (y=24..29, 5px deep).
# =============================================================================
IV_STAND_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp dark outline
    "S": ("asphalt", 0),     # #1c1a2c grounded shadow under 5-star base
    "w": ("asphalt", 2),     # #3a3848 small dark caster wheel
    # Rusted stainless steel pole, twin hooks & 5-leg star base
    "M": ("steel", 6),       # #cdd2d0 bright steel specular highlight
    "s": ("steel", 5),       # #a8aeb0 lit steel pole / leg top
    "g": ("steel", 4),       # #848a92 mid steel tubing
    "d": ("steel", 3),       # #646874 shaded steel pole / rear leg
    "z": ("steel", 2),       # #484a58 dark steel collar / caster yoke
    "R": ("cha", 4),         # #95593f orange-brown rust corrosion on pole/base
    "r": ("cha", 3),         # #77423a darker rust fleck
    # Shriveled empty translucent IV bag & dangling flexible tubing
    "W": ("white", 6),       # #fcfaf4 crisp plastic bag specular crinkle glint
    "c": ("coolwhite", 4),   # #dde2e8 translucent empty plastic bag highlight
    "b": ("glass", 5),       # #86b8c8 cool plastic sheen / IV tube glint
    "t": ("glass", 3),       # #346a86 shaded crumpled bag crease / tubing
    "y": ("cream", 4),       # #e4d6a8 aged yellowed residue tint in empty bag
}

IV_STAND_ROWS = [
    "................",  # 00
    "................",  # 01
    "...KKKKKKKKKK...",  # 02 twin curved top hook bar outline
    "..KMMsKMMsMMsK..",  # 03 gleaming ram's-horn IV hooks branching left & right
    "..KdKKKMsKKKdK..",  # 04 left hook tip | central pole cap | right empty hook tip
    "..KWKKKgdK..KK..",  # 05 shriveled IV bag eyelet hung on left hook
    "..KWcbKKRK......",  # 06 upper crumpled plastic IV bag shoulder | rusted pole
    "..KctyKKsdK.....",  # 07 pinched inward waist of deflated empty bag
    "...KcbKKgdK.....",  # 08 shriveled narrow middle crease of empty bag
    "..KWcyKKsdK.....",  # 09 lower crinkled pouch of empty IV bag
    "..KctbKKRdK.....",  # 10 translucent crinkle + yellowed corner | rust on pole
    "...KtyKKgdK.....",  # 11 tapered drip port at bottom of empty bag
    "...KMK.KsdK.....",  # 12 tiny drip chamber below bag
    "...KbK.KgdK.....",  # 13 dangling translucent IV tube descending
    "...KtKKKMRKK....",  # 14 tube | height-adjustment locking collar knob
    "....KbKzddzK....",  # 15 flexible tube curving toward pole collar
    "....KtKKMsK.....",  # 16 thicker lower telescopic pole section
    ".....KbKsdK.....",  # 17 IV tube looping loosely across front of pole
    ".....KtbRrK.....",  # 18 tube loop + rust patch on lower pole
    "......KMKgdK....",  # 19 dangling loose IV connector tip
    "......KKKsdK....",  # 20 tube end finishes; bare pole continues
    "........KRdK....",  # 21 rusted lower pole shaft
    "........KsdK....",  # 22 steel lower pole
    "........KgdK....",  # 23 base hub junction
    "...KK..KKMRKK...",  # 24 rear-left & rear-right star legs branching back
    "..KwdKKsddddsKK.",  # 25 2 rear casters (y=25) + 3/4 star hub
    ".KMsdRssKMsKssRK",  # 26 2 wide side legs extending to x=1..15 with rust
    ".KwdKKKKKsdKKwdK",  # 27 2 side casters (y=27) + 1 front leg projecting south
    "..KK.SSSKwdKSSKK",  # 28 foreground 5th caster wheel at (x=8..10, y=28)!
    ".....SSSSKKKKSS.",  # 29 grounded 3/4 elliptical shadow under 5-star base
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 8. jp-in-hp-med-cart (16x32, w=1, h=2)
# Rusted hospital rolling medication cart:
# - 3/4 recessed stainless-steel top tray (y=5..11, 7px deep!) with raised 1px
#   guard rim, left side push-handle bar (x=0..1, y=7..10), and TWO toppled
#   medicine bottles lying inside the tray (amber bottle + teal-capped vial)!
# - Clean vertical right edge (x=14) with 2px shaded right bevel (x=12..13).
# - 3-drawer painted hospital steel front body (y=12..24):
#   * Top drawer (y=13..15): closed, recessed pull handle + red med-drawer badge.
#   * Middle drawer (y=16..19): MISSING! Deep dark cavity with inner metal rails!
#   * Bottom drawer (y=20..23): closed, rusted bottom-right corner & pull handle.
# - 4 rusted swivel caster wheels (y=26..28) + grounded undercarriage shadow.
# =============================================================================
MED_CART_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & pitch-dark missing-drawer cavity
    "k": ("kuro", 1),        # #201e30 deep interior shadow inside missing drawer
    "S": ("asphalt", 0),     # #1c1a2c grounded undercarriage shadow
    "w": ("asphalt", 2),     # #3a3848 dark caster wheel tire
    # Stainless steel top tray rim, handles & inner drawer rails
    "M": ("steel", 6),       # #cdd2d0 bright steel rim specular glint
    "s": ("steel", 5),       # #a8aeb0 lit steel tray rim / drawer handle
    "g": ("steel", 4),       # #848a92 mid steel tray floor / rail
    "d": ("steel", 3),       # #646874 shaded steel tray wall / inner side wall
    "z": ("steel", 2),       # #484a58 dark steel slide rail inside cavity
    # Faded hospital cream-white enamel cabinet body + rust corrosion
    "W": ("white", 6),       # #fcfaf4 crisp bottle cap / specular cabinet lip
    "C": ("coolwhite", 5),   # #eef2f2 bright front lip / lit drawer top edge
    "c": ("coolwhite", 4),   # #dde2e8 hospital enamel drawer front mid-light
    "l": ("coolwhite", 3),   # #c4cad6 shaded enamel panel
    "i": ("coolwhite", 2),   # #a4acbe right 2px cabinet side bevel
    "q": ("coolwhite", 1),   # #8088a0 deep cabinet bevel / drawer seam
    "R": ("cha", 4),         # #95593f orange-brown rust stain on cart & wheels
    "r": ("cha", 3),         # #77423a dark rust streak
    # Two toppled medicine bottles on top tray + red badge
    "A": ("orange", 4),      # #e8a448 amber medicine bottle specular glint
    "B": ("floorwood", 3),   # #a4662c brown glass medicine bottle body
    "T": ("teal", 4),        # #6cbca0 clinical vial teal cap
    "b": ("glass", 5),       # #86b8c8 clear glass vial body glint
    "E": ("red", 3),         # #b84434 red emergency medication strip on drawer 1
}

MED_CART_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "..KKKKKKKKKKKK..",  # 05 top tray back guardrail outline (x=2..13)
    "..KMMMMssssssdK.",  # 06 raised stainless top tray back rim (x=2..14)
    "KKMdggggggggRddK",  # 07 push-handle left + recessed 3/4 tray floor + rust
    "KMdWAAgggggggddK",  # 08 toppled amber bottle (white cap W + amber glass AA)
    "KMdgBBggggbTWddK",  # 09 amber bottle base + 2nd toppled teal-cap vial (bTW)
    "KKMdgggRggbbgddK",  # 10 push-handle return + tray rust spot + vial glint
    "..KMMMMMMMMssddK",  # 11 3/4 top tray front guardrail lip (7px deep top!)
    "..KCCCCCCCCCliqK",  # 12 cabinet upper chassis front lip + 2px right bevel
    "..KcEEccccccliqK",  # 13 Drawer 1 (closed): red med label + enamel face
    "..KcccKssKccRiqK",  # 14 Drawer 1 recessed handle + rust streak
    "..KqqqqqqqqqriqK",  # 15 Drawer 1 bottom seam
    "..KcKKKKKKKKKiqK",  # 16 Drawer 2 MISSING: sharp open cavity top edge
    "..KcKdkkkkkzKiqK",  # 17 pitch-dark hollow interior + inner slide rails (d/z)
    "..KcKzkkkkkgKiqK",  # 18 deep dark empty drawer slot + right steel runner glint
    "..KcKKKKKKKKKrqK",  # 19 cavity bottom sill + rust on right frame
    "..KCCCCCCCCCliqK",  # 20 Drawer 3 (closed): sunlit top edge of lower drawer
    "..KcccKssKccliqK",  # 21 Drawer 3 recessed handle
    "..KccccccccRriqK",  # 22 rust corrosion spreading at bottom-right corner
    "..KllllllllrrqqK",  # 23 lower drawer shaded edge
    "..KdddddddddRzzK",  # 24 steel lower bumper skirt with rust
    "..KKKKKKKKKKKKK.",  # 25 cart body bottom outline
    "..KRsK.....KRsK.",  # 26 rusted swivel caster yokes
    "..KwdK.....KwdK.",  # 27 dark rubber caster wheels
    "..KKKKSSSSSKKKK.",  # 28 wheel bottom outlines + undercarriage shadow
    "...SSSSSSSSSSS..",  # 29 soft grounded shadow
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 9. jp-in-hp-monitor-cart (16x32, w=1, h=2)
# Abandoned hospital vital-signs monitor on rolling stand cart:
# - Crisp uniform monitor casing width (x=2..13, y=3..14) with a 4px deep 3/4
#   top plane (molded carry handle recess) + 2px shaded right housing bevel!
# - Powered-off dark glass screen (x=4..10, y=7..12): pitch-dark glass crossed
#   by a thin diagonal glass fracture glint AND a faint ghostly green horizontal
#   flatline trace across y=10!
# - Rolling cart stand (x=1..14, y=15..28): 3/4 top shelf platform, loose dark
#   ECG sensor cable dangling down over the front-left edge (y=14..22), lower
#   3/4 equipment shelf holding a dusty module box, and rusted caster wheels!
# =============================================================================
MONITOR_CART_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & powered-off screen void
    "k": ("kuro", 1),        # #201e30 dark CRT glass & dangling cable wire
    "S": ("asphalt", 0),     # #1c1a2c grounded shadow
    "w": ("asphalt", 2),     # #3a3848 caster wheel & cable midtone
    # Medical monitor beige/cool-gray housing & cart shelves
    "C": ("coolwhite", 5),   # #eef2f2 bright top-left monitor bevel / shelf lip
    "c": ("coolwhite", 4),   # #dde2e8 lit 3/4 monitor top housing plane
    "l": ("coolwhite", 3),   # #c4cad6 mid monitor bezel & shelf top
    "i": ("coolwhite", 2),   # #a4acbe shaded monitor right bevel
    "q": ("coolwhite", 1),   # #8088a0 dark bezel seam / handle recess
    # Steel cart legs & rust
    "s": ("steel", 5),       # #a8aeb0 lit steel stand leg
    "d": ("steel", 3),       # #646874 shaded steel leg / shelf rim
    "R": ("cha", 4),         # #95593f orange-brown rust on stand & casters
    "r": ("cha", 3),         # #77423a dark rust spot
    # Cracked dark screen glass & faint green trace + lead plug
    "G": ("glass", 6),       # #c4e0e4 sharp diagonal crack specular glint
    "h": ("glass", 4),       # #5490a8 secondary crack refraction
    "n": ("glass", 0),       # #0e1630 deep dark monitor glass tint
    "E": ("green", 4),       # #68bc74 faint residual green ECG blip dot
    "e": ("green", 2),       # #247048 dim ghostly green horizontal line on dark glass
    "T": ("teal", 3),        # #3c9888 dangling ECG sensor clip plug
}

MONITOR_CART_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "...KKKKKKKKKK...",  # 03 monitor 3/4 top housing back edge (x=3..12)
    "..KCCCCCCccciK..",  # 04 lit 3/4 top plane of chunky monitor (x=2..13)
    "..KccqqqqcciiK..",  # 05 molded top handle recess on 3/4 top plane
    "..KCCCCCCCCiqK..",  # 06 monitor front upper brow lip (4px deep top!)
    "..KlqqqqqqqiqK..",  # 07 recessed screen bezel top
    "..KlnnnnnGhiqK..",  # 08 dark screen + diagonal crack starting top-right
    "..KlnnnnGhniqK..",  # 09 razor-sharp diagonal crack across dark glass
    "..KleeEGeeniqK..",  # 10 faint green horizontal trace crossed by crack!
    "..KlnGhnnnniqK..",  # 11 diagonal crack reaching lower-left of screen
    "..KlKKKKKKKiqK..",  # 12 recessed screen bottom sill
    "..KllkwkklsiqK..",  # 13 control panel bezel: rotary knob (s) & dark buttons
    "..KwkKKKKKKKKK..",  # 14 ECG sensor cord emerges from front-left port
    ".KwkCCCCCCCllqK.",  # 15 3/4 upper cart platform shelf + cord looping over edge
    ".KCCCCCCCCdsddK.",  # 16 platform front lip
    ".KkKsdKKKKKKRdK.",  # 17 dangling wire left (x=2) | twin vertical cart legs
    ".KwKsdK....KsdK.",  # 18 loose wire hanging beside left steel leg
    "..KkRdK....KRdK.",  # 19 cable curving inward + rust on both cart legs
    "..KwkdK....KsdK.",  # 20 dangling wire loop
    "...KTsKCCCCKsdK.",  # 21 teal ECG sensor clip dangling | lower 3/4 shelf back
    "...KKKCClllcRdK.",  # 22 lower 3/4 shelf top surface with dusty module box
    "....KsddddddrqK.",  # 23 lower shelf front lip + rust
    "....KKKKKKKKKK..",  # 24 lower shelf underside outline
    "...KRsK....KRsK.",  # 25 rusted swivel caster forks
    "...KwdK....KwdK.",  # 26 dark rubber caster wheels
    "...KKKKSSSSKKKK.",  # 27 wheel outlines + undercarriage shadow
    "....SSSSSSSSSS..",  # 28 soft grounded shadow
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 10. jp-in-hp-wheelchair (16x32, w=1, h=2)
# Abandoned dusty hospital wheelchair (facing SOUTH in 3/4 orthographic view):
# - Rear push handles & chrome uprights peeking at y=5..7 (x=3..4, x=11..12).
# - Dusty navy-blue vinyl backrest (x=4..11, y=8..13) with 2px lit top rim and
#   an off-center diagonal slash tear exposing frayed backing.
# - Twin 3/4 foreshortened padded armrests (x=1..3 and x=12..14, y=13..14).
# - 5px deep 3/4 horizontal seat cushion (x=4..11, y=14..18, `view34` compliant!)
#   with dust patch, small diagonal rip, and front cushion lip.
# - Twin curved large side wheels bowing outward (x=0..3 and x=12..15, y=15..24)
#   seen foreshortened from front-south, with dark tires & orange-rusted rims!
# - Airy tubular steel folding X-brace visible in the open space under the seat
#   (y=20..22), twin center flip-down metal footplates (y=24..25), and twin
#   small front swivel caster wheels (x=3..4, x=11..12, y=25..27) + shadow!
# =============================================================================
WHEELCHAIR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),        # #14121f crisp outline & tear/under-seat void
    "k": ("kuro", 2),        # #2f2e42 rubber push grips & dark tire tread
    "S": ("asphalt", 0),     # #1c1a2c grounded shadow
    "w": ("asphalt", 2),     # #3a3848 tire rubber midtone & small front casters
    # Chrome / rusted steel frame, X-brace, hand-rims & footplates
    "M": ("steel", 6),       # #cdd2d0 bright chrome frame glint
    "s": ("steel", 5),       # #a8aeb0 lit steel X-brace / footplate top
    "g": ("steel", 4),       # #848a92 mid steel hand-rim / spoke hint
    "d": ("steel", 3),       # #646874 shaded steel frame / footplate lip
    "R": ("cha", 4),         # #95593f orange-brown rust on big wheel hand-rims
    "r": ("cha", 3),         # #77423a dark rust on wheel rim & axle
    # Dusty navy-blue vinyl upholstery (backrest & 5px 3/4 seat)
    "N": ("navy", 5),        # #8690c4 dusty lit top rim of navy vinyl
    "n": ("navy", 4),        # #5a68a8 lit dusty navy vinyl surface
    "b": ("navy", 3),        # #3a468c mid navy vinyl upholstery
    "v": ("navy", 2),        # #262e6c shaded navy vinyl crease
    "u": ("navy", 1),        # #181c4c deep navy seat front lip
    "p": ("concrete", 4),    # #b0aaa6 grey hospital dust patch settled on vinyl
    # Exposed frayed foam/backing along diagonal vinyl rips
    "y": ("straw", 4),       # #cabe7c aged foam edge along slash tear
}

WHEELCHAIR_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "...KK......KK...",  # 05 twin rear rubber push-handles at top
    "..KkkK....KkkK..",  # 06 push-handle grips
    "...KMKKKKKKMK...",  # 07 chrome uprights + backrest upper outline
    "...KNNNppNNnK...",  # 08 dusty lit top rim of navy backrest
    "...KnnKypbbbK...",  # 09 off-center diagonal slash tear top-left!
    "...KnnbKybbbK...",  # 10 diagonal slash tear stepping down-right
    "...KnbbbKvvvK...",  # 11 slash tear tail + shaded lower backrest
    "..KKnpbbbbvvKK..",  # 12 armrest rear joints + dusty backrest base
    ".KkkKNNnnnnKkkK.",  # 13 twin padded 3/4 armrests extending forward
    ".KMsKnnnnppKMsK.",  # 14 chrome armrest supports + 3/4 SEAT TOP row 1!
    "KwRKnnnnKybnKRwK",  # 15 curved big side wheels start + 3/4 SEAT TOP row 2!
    "KwgKbbbbbbvvKgwK",  # 16 big side wheels + hand-rims + 3/4 SEAT TOP row 3
    "KwRKvvvvvvvvKRwK",  # 17 rusted wheel rims + 3/4 SEAT TOP row 4
    "KwkKuuuuuuuuKkwK",  # 18 dark tires + 3/4 SEAT FRONT LIP row 5 (5px seat!)
    "KwRdKKKKKKKKdRwK",  # 19 under-seat frame bar + widest curve of big wheels
    "KwrgKsK..KsKgrwK",  # 20 rusty wheel hubs + upper arms of folding X-brace!
    "KwRdK.KssK.KdRwK",  # 21 X-brace center crossing under open seat!
    "KwkdKsK..KsKdkwK",  # 22 lower X-brace tubes + front frame hangers
    ".KwRKdK..KdKRwK.",  # 23 big side wheels taper inward at bottom!
    "..KKKssKKssKKK..",  # 24 big wheel bottoms + twin center flip-down footplates!
    "...KRsddddsRK...",  # 25 rusted front caster forks + footplate front lip
    "...KwkKKKKkwK...",  # 26 twin small front swivel caster wheels
    "...KKKK..KKKK...",  # 27 grounded small front caster outlines
    "..SSSSSSSSSSSS..",  # 28 grounded wheelchair cast shadow
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


SPRITES: list[tuple[str, tuple[int, int], list[str], dict[str, tuple[str, int]]]] = [
    ("jp-in-gy-drawing-board", (32, 32), DRAWING_BOARD_ROWS, DRAWING_BOARD_LEGEND),
    ("jp-in-h2-railing", (16, 16), RAILING_ROWS, RAILING_LEGEND),
    ("jp-in-hp-curtain-torn", (16, 32), CURTAIN_TORN_ROWS, CURTAIN_TORN_LEGEND),
    ("jp-in-hp-debris", (16, 32), DEBRIS_ROWS, DEBRIS_LEGEND),
    ("jp-in-hp-item-keybox", (16, 32), KEYBOX_ROWS, KEYBOX_LEGEND),
    ("jp-in-hp-item-records", (16, 32), RECORDS_ROWS, RECORDS_LEGEND),
    ("jp-in-hp-iv-stand", (16, 32), IV_STAND_ROWS, IV_STAND_LEGEND),
    ("jp-in-hp-med-cart", (16, 32), MED_CART_ROWS, MED_CART_LEGEND),
    ("jp-in-hp-monitor-cart", (16, 32), MONITOR_CART_ROWS, MONITOR_CART_LEGEND),
    ("jp-in-hp-wheelchair", (16, 32), WHEELCHAIR_ROWS, WHEELCHAIR_LEGEND),
]


def main() -> None:
    ramps = load_ramps()
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    spec_items = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in spec["items"]}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated = []
    for sprite_id, size, rows, legend in SPRITES:
        assert sprite_id in spec_items, f"Unknown sprite id {sprite_id}"
        assert spec_items[sprite_id] == size, (
            f"Size mismatch for {sprite_id}: spec={spec_items[sprite_id]} vs code={size}"
        )
        img = render_grid(rows, legend, ramps, size, sprite_id)
        out_path = OUT_DIR / f"{sprite_id}.png"
        img.save(out_path)
        generated.append(sprite_id)

    assert set(generated) == set(spec_items.keys()), (
        f"Missing items: {set(spec_items.keys()) - set(generated)}"
    )
    print(f"Generated {len(generated)}/{len(spec_items)} gold sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
