#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b11 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is hand-authored via explicit pixel grids (zero box34/framed_rect templates),
following Form-Class Physical-Depth 3/4 orthographic perspective, top-left specular lighting,
rich Japanese mansion, kitchen, shopping mall, and multiplex cinema details, and grounded shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = (HERE / "../../../../..").resolve()
SPEC_PATH = HERE / "jp_city-b11.json"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b11_out"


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
# 1. jp-in-mc-notice-board (32x32, w=2, h=2)
# Mansion elevator-hall silver-framed cork management notice board:
# - Class B shallow wall cabinet with 3px 3/4 brushed-aluminum top casing ledge
#   (y=4..6), front top bezel (y=7), overhang shadow (y=8), and projecting lower
#   pin/marker tray ledge (y=25..26) + soft wall cast shadow (y=27..28).
# - Textured warm cork interior speckled with natural grain.
# - Organically staggered pinned flyers (NO text characters, crisp grey rules):
#   * Left white notice sheet with vivid red pushpin, blue header & grey lines
#   * Center-top yellow schedule sheet (1px lower) with green pin & table grid
#   * Center-lower pale cream/pink memo slip with blue pushpin
#   * Right sky-blue water/maintenance notice with red pushpin & ruled lines
# =============================================================================
NOTICE_BOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outer frame contour
    "S": ("pavement", 1),   # #403a56 soft wall drop shadow below board
    # Brushed aluminum frame & top 3/4 housing ledge
    "M": ("steel", 6),      # #cdd2d0 bright top-left silver frame specular
    "s": ("steel", 5),      # #a8aeb0 lit brushed silver top/left bezel
    "g": ("steel", 4),      # #848a92 mid aluminum frame
    "d": ("steel", 3),      # #646874 shaded right/bottom silver bezel
    "z": ("steel", 2),      # #484a58 deep aluminum housing side/underside
    # Warm textured corkboard surface
    "c": ("cedar", 5),      # #d2ac78 bright warm cork fleck
    "C": ("cedar", 4),      # #b88e5c lit main cork surface
    "o": ("cedar", 3),      # #9a7048 mid cork grain speck
    "n": ("cedar", 2),      # #7a543e cork cast shadow under flyers & top bezel
    "u": ("wood", 2),       # #4a2e2c deep inner top-overhang shadow on cork
    # Pinned flyers & pushpins (no text, clean grey rule lines)
    "W": ("white", 6),      # #fcfaf4 crisp white notice paper
    "w": ("white", 4),      # #e4e0e2 shaded paper bottom edge
    "l": ("white", 2),      # #b4b0be grey horizontal rule line on flyers
    "Y": ("yellow", 5),     # #f8eca0 pale yellow flyer paper
    "y": ("yellow", 4),     # #ecd060 vibrant yellow flyer header
    "B": ("glass", 6),      # #c4e0e4 sky-blue notice paper
    "b": ("glass", 4),      # #5490a8 sky-blue header stripe
    "t": ("glass", 5),      # #86b8c8 sky-blue bottom bevel
    "h": ("blue", 4),       # #6c98cc blue header stripe / blue pushpin
    "P": ("pink", 5),       # #f4c8cc small pale pink memo note
    "p": ("pink", 3),       # #c47088 pink memo rule
    "R": ("red", 3),        # #b84434 vivid red pushpin head (high contrast!)
    "G": ("green", 3),      # #3c9858 vivid green pushpin head
}

NOTICE_BOARD_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "................................",  # 03
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 04 top back edge of 3/4 aluminum housing
    ".KMMMMMMMMMMMMMMMMMMMMMMMMMMMsK.",  # 05 3/4 silver top plane (specular gleam)
    ".KsssssssssssssssssssssssssssgzK",  # 06 3/4 silver top plane + right side depth
    ".KgggggggggggggggggggggggggggdzK",  # 07 front silver upper bezel
    ".KsuuuuuuuuuuuuuuuuuuuuuuuuuudzK",  # 08 recessed overhang shadow onto corkboard
    ".KsCcoCCoCcCCoCCcCoCCoCcCCoCCdzK",  # 09 speckled natural cork top margin
    ".KsCCWWWRWWWnCoCCcCoCCBBBRBBBdzK",  # 10 white & sky-blue flyers with vivid red pins!
    ".KsCCWhhhhhWnCYYGYYYoCBbbbbbBdzK",  # 11 yellow flyer staggered 1px lower w/ green pin!
    ".KsCCWWWWWWWnCyyyyyynCBBBBBBBdzK",  # 12 crisp flyer sheets + 1px right cork shadow (n)
    ".KsCCWlllllWnCYYYYYYnCBlllllBdzK",  # 13 neat grey rule lines (zero text glyphs)
    ".KsCCWWWWWWWnCYlYYlYnCBBBBBBBdzK",  # 14 ruled schedule table on yellow flyer
    ".KsCCWllllWWnCYYYYYYnCBlllllBdzK",  # 15
    ".KsCCWWWWWWWnCYlYYlYnCBBBBBBBdzK",  # 16
    ".KsCCWlllllWnCYYYYYYnCBllBllBdzK",  # 17 diagram/rule lines on sky-blue notice
    ".KsCCWWWWWWWnCnnnnnnnCBBBBBBBdzK",  # 18 cast shadow below yellow top flyer
    ".KsCCWlllWWWnCCPhPPoCCBllllBBdzK",  # 19 small memo slip w/ blue pin (h) below yellow
    ".KsCCwwwwwwwnCCPpPPnCCBBBBBBBdzK",  # 20 white flyer bottom bevel
    ".KsCCnnnnnnnnCCPPPPnCCtttttttdzK",  # 21 drop shadow under white flyer; blue bevel
    ".KsCcCCoCCcCoCCnnnnnCCnnnnnnndzK",  # 22 drop shadows under memo & sky-blue flyers
    ".KsCCoCcCCoCCcCCoCCcCoCCoCcCCdzK",  # 23 lower warm cork grain margin
    ".KsnoCnoCnoCnoCnoCnoCnoCnoCnodzK",  # 24 cork bottom crease above silver tray
    ".KMMMMMMMMMMMMMMMMMMMMMMMMMMsgzK",  # 25 projecting lower silver pin/marker tray top!
    ".KddddddddddddddddddddddddzzzzKK",  # 26 lower silver tray front lip
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKSS",  # 27 crisp bottom frame outline + right shadow
    "...SSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 28 soft wall drop shadow beneath board
    "................................",  # 29
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 2. jp-in-mc-elevator (32x48, w=2, h=3)
# Mansion residential 2-tile elevator doorway:
# - Deep dark-brown walnut/bronze architectural portal frame ("짙은 갈색 문 테")
#   with a true 4px 3/4 top lintel shelf (y=3..6), warm chamfered outer/inner
#   pilaster moldings, front header fascia (y=7..11) housing a dark display bar
#   with ONE glowing amber floor lamp ("위 층 표시등(불 하나)"), and 2px recessed
#   inner jamb reveal!
# - Twin brushed stainless-steel sliding doors ("은색 두 짝 문, 가운데 이음")
#   recessed inside the portal (x=6..15 & x=16..25, y=14..43) with crisp center
#   parting seam, narrow vertical wired-glass vision windows ("작은 세로 창"),
#   smooth diagonal satin-steel sheen, and grooved steel threshold track.
# - Right dark-brown jamb call-button plate with glowing call dot ("오른쪽 테에 호출 버튼 점").
# =============================================================================
ELEVATOR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & center door parting seam
    "k": ("kuro", 1),       # #201e30 indicator screen housing & track groove
    "S": ("asphalt", 0),    # #1c1a2c grounded floor threshold shadow
    # Dark brown elevator portal frame ("짙은 갈색 문 테")
    "E": ("cha", 5),        # #b47a4c top-left warm bronze-brown lintel highlight
    "B": ("cha", 4),        # #95593f lit 3/4 top plane of dark-brown portal
    "b": ("wood", 3),       # #633f2e warm walnut outer chamfer highlight
    "w": ("wood", 2),       # #4a2e2c rich dark walnut portal jamb face
    "d": ("darkwood", 3),   # #462a28 shaded right portal jamb
    "D": ("darkwood", 2),   # #331e22 deep recessed inner jamb / eave soffit
    "u": ("darkwood", 1),   # #22141c darkest inner frame shadow
    # Twin brushed silver elevator doors ("은색 두 짝 문")
    "W": ("coolwhite", 5),  # #eef2f2 bright diagonal satin-steel specular glint
    "M": ("steel", 6),      # #cdd2d0 lit brushed stainless door surface
    "s": ("steel", 5),      # #a8aeb0 main satin silver door tone
    "g": ("steel", 4),      # #848a92 mid-shaded brushed steel lower/right
    "m": ("steel", 3),      # #646874 recessed steel door edge & sill groove
    "z": ("steel", 2),      # #484a58 top lintel shadow cast onto silver doors
    # Small vertical vision windows ("작은 세로 창")
    "G": ("glass", 5),      # #86b8c8 bright diagonal window reflection
    "c": ("glass", 3),      # #346a86 cool elevator cab glass midtone
    "n": ("glass", 1),      # #162a4a dark cab interior behind narrow window
    # Floor indicator lamp ("불 하나") & right jamb call button ("호출 버튼 점")
    "Y": ("yellow", 5),     # #f8eca0 bright glowing floor indicator light
    "O": ("orange", 4),     # #e8a448 warm amber halo / lit call button dot
}

ELEVATOR_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 03 portal top rear outline
    ".KEEEEEEEEEEEEEEEEEEEEEEEEEEEBK.",  # 04 3/4 portal lintel top plane (front-left gleam)
    ".KBBBBBBBBBBBBBBBBBBBBBBBBBBBBdK",  # 05 3/4 portal lintel top plane (4px physical depth)
    ".KbbbbbbbbbbbbbbbbbbbbbbbbbbbbdK",  # 06 lintel front bevel lip
    ".KbwwwwwwwwwwwwwwwwwwwwwwwwwwwdK",  # 07 upper dark-brown transceiver fascia
    ".KbwwwwwwwKKKKKKKKKKKKwwwwwwwwdK",  # 08 overhead floor-indicator bezel top
    ".KbwwwwwwwKkkkYOkkkkkKwwwwwwwwdK",  # 09 floor indicator: ONE glowing amber lamp (YO)!
    ".KbwwwwwwwKkkkkkkkkkkKwwwwwwwwdK",  # 10 recessed dark display window bottom
    ".KbwwwwwwwwwwwwwwwwwwwwwwwwwwwdK",  # 11 lower dark-brown header fascia
    ".KbwwwDDDDDDDDDDDDDDDDDDDDwwwwdK",  # 12 deep soffit underside of recessed doorway!
    ".KbwwDuuuuuuuuuuuuuuuuuuuuDwwwdK",  # 13 recessed lintel shadow before silver doors
    ".KbwwDuzzzzzzzzKKzzzzzzzzmDwwwdK",  # 14 top shadow cast onto twin silver doors
    ".KbwwDuMMssssssKKMMssssssmDwwwdK",  # 15 twin brushed silver doors + center seam KK
    ".KbwwDuWMMsssssKKWMMsssssmDwwwdK",  # 16 top-left brushed stainless gleam
    ".KbwwDusWMMssssKKsWMMssssmDwwwdK",  # 17 diagonal satin metallic sheen
    ".KbwwDussWMMsssKKssWMMsssmDwwwdK",  # 18
    ".KbwwDusssKKKKsKKsKKKKsssmDwwwdK",  # 19 narrow vertical window gaskets top
    ".KbwwDusssKGGKsKKsKGGKsssmDwwwdK",  # 20 small vertical windows ("작은 세로 창")
    ".KbwwDusssKGcKsKKsKGcKsssmDwwwdK",  # 21 glass reflection + cab interior depth
    ".KbwwDusssKcnKsKKsKcnKsssmDwwwdK",  # 22
    ".KbwwDusssKcnKsKKsKcnKsssgDwwwdK",  # 23
    ".KbwwDusssKncKsKKsKncKsssgDwwwdK",  # 24 subtle cab light reflection inside glass
    ".KbwwDusssKnnKsKKsKnnKsssgDwgsdK",  # 25 right jamb brushed-steel call plate top (gs)
    ".KbwwDusssKnnKsKKsKnnKsssgDwMOdK",  # 26 call button plate + glowing call button dot (O)!
    ".KbwwDusssKKKKsKKsKKKKsssgDwmkdK",  # 27 vertical windows bottom + lower button dot (k)
    ".KbwwDusssssWMMKKssssWMMsgDwggdK",  # 28 smooth diagonal satin sheen continuing below windows
    ".KbwwDussssssWMKKsssssWMMgDwwwdK",  # 29
    ".KbwwDusssssssMKKssssssWMgDwwwdK",  # 30 smooth diagonal taper to door edges
    ".KbwwDussssssssKKsssssssMgDwwwdK",  # 31
    ".KbwwDusssssssgKKssssssgggDwwwdK",  # 32 subtle vertical satin gradient toward bottom
    ".KbwwDusssssgggKKsssssggggDwwwdK",  # 33
    ".KbwwDussssggggKKssssgggggDwwwdK",  # 34
    ".KbwwDusssgggggKKsssgggggmDwwwdK",  # 35
    ".KbwwDussggggggKKssggggggmDwwwdK",  # 36
    ".KbwwDusgggggggKKsgggggggmDwwwdK",  # 37
    ".KbwwDuggggggggKKggggggggmDwwwdK",  # 38
    ".KbwwDuggggggggKKggggggggmDwwwdK",  # 39
    ".KbwwDugggggggmKKggggggggmDwwwdK",  # 40
    ".KbwwDuggggggmmKKgggggggmmDwwwdK",  # 41 lower door kick zone shading
    ".KbwwDumggggmmmKKmgggggmmmDwwwdK",  # 42
    ".KbwwDummmmmmmmKKmmmmmmmmmDwwwdK",  # 43 door bottom edge meeting sill track
    ".KbwwDKMMMMMMMMMMMMMMMMMMKDwwwdK",  # 44 stainless steel grooved door sill track top!
    ".KbbbbKmkmmmmmmmmmmmmmmkmKddddKK",  # 45 jamb plinth bases + grooved threshold front lip
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKSS",  # 46 grounded outer bottom contour
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 47 crisp floor contact shadow
]


# =============================================================================
# 3. jp-in-microwave-rack (16x48, w=1, h=3)
# Tall Japanese steel kitchen microwave & appliance rack ("철제 레인지 선반"):
# - Continuous symmetric left (x=1..2) & right (x=13..14) steel corner posts!
# - Top tier (y=3..16): Cream-white Japanese microwave oven squarely aligned
#   (x=1..14) with 5px 3/4 top plane (stamped vent louvers), dark glass window
#   with warm interior glint & diagonal reflection, green LED clock, rotary dial
#   & silver pull handle, resting on top steel shelf.
# - Middle slide-out tier (y=18..28): Plump rounded white/silver rice cooker
#   ("밥솥") on left (x=3..8) with 3/4 domed lid + silver steam vent + orange
#   keep-warm LED, beside a neat dry-goods box ("상자", x=9..12) between posts!
# - Bottom tier (y=31..43): Woven rattan storage basket ("바구니", x=3..12)
#   framed symmetrically between both left and right chrome posts, with 3/4
#   braided rim, peeking kitchen towels & recessed oval handgrip!
# =============================================================================
MICROWAVE_RACK_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & microwave glass cavity
    "k": ("kuro", 1),       # #201e30 dark appliance trim / rubber feet
    "S": ("asphalt", 0),    # #1c1a2c grounded floor contact shadow
    # Steel rack posts & shelves
    "M": ("steel", 6),      # #cdd2d0 bright chrome post/handle glint
    "s": ("steel", 5),      # #a8aeb0 lit steel shelf rail / left post
    "g": ("steel", 4),      # #848a92 mid steel rack frame / right post
    "d": ("steel", 3),      # #646874 shaded steel rack rear/right bar
    "z": ("steel", 2),      # #484a58 deep under-shelf shadow steel
    # Cream-white microwave & rice cooker bodies
    "W": ("white", 6),      # #fcfaf4 bright top-left enamel highlight
    "w": ("white", 5),      # #f2eeea lit 3/4 microwave/cooker top plane
    "e": ("white", 4),      # #e4e0e2 front appliance enamel face
    "v": ("white", 3),      # #d0ccd4 shaded appliance side/vent slot
    "q": ("white", 1),      # #9490a4 deep shadow crease on white appliance
    # Microwave glass window, LEDs & box/basket
    "G": ("glass", 5),      # #86b8c8 diagonal microwave glass reflection
    "n": ("glass", 1),      # #162a4a dark tempered oven window glass
    "L": ("green", 5),      # #a0dca0 tiny digital microwave clock LED
    "O": ("orange", 4),     # #e8a448 warm oven glow / rice cooker keep-warm LED
    # Cardboard box ("상자") & woven basket ("바구니")
    "B": ("cream", 5),      # #f2e8c4 lit storage box top / folded cloth in basket
    "b": ("cream", 3),      # #cdbd92 storage box front
    "R": ("red", 3),        # #b84434 crisp label stripe on kitchen pantry box
    "C": ("cedar", 5),      # #d2ac78 bright 3/4 woven basket top rim
    "c": ("cedar", 4),      # #b88e5c lit woven rattan basket weave
    "a": ("cedar", 3),      # #9a7048 mid rattan weave checker
    "t": ("cedar", 2),      # #7a543e shaded rattan weave & basket side
    "u": ("wood", 2),       # #4a2e2c dark basket handgrip cutout
}

MICROWAVE_RACK_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKKK..",  # 03 microwave 3/4 top back outline
    ".KWWWWWWWWWWWwK.",  # 04 microwave 3/4 top plane (row 1: specular front-left)
    ".KwwvvvwwvvvwwK.",  # 05 microwave 3/4 top plane (row 2: stamped heat vents)
    ".KwwwwwwwwwwwvK.",  # 06 microwave 3/4 top plane (row 3)
    ".KeeeeeeeeeeevK.",  # 07 microwave 3/4 top plane (row 4: front bevel)
    ".KqqqqqqqqqqqvK.",  # 08 top seam above microwave door & control panel
    ".KeKKKKKKMeLLvK.",  # 09 oven window top + chrome handle M + green LED clock!
    ".KeKGGnnKMeqqvK.",  # 10 diagonal glass reflection + dark oven cavity
    ".KeKGnOnKMeWwvK.",  # 11 warm interior oven dish hint (O) + rotary dial (Ww)
    ".KeKnnnnKMeeevK.",  # 12 tempered glass window + start button
    ".KeKKKKKKMeqqvK.",  # 13 oven door bottom bezel
    ".KvvvvvvvvvvvqK.",  # 14 microwave base skirt
    ".KMssssssssssgK.",  # 15 upper steel rack shelf 3/4 front bar!
    ".KszKKKKKKKKKgd.",  # 16 upper shelf underside + symmetric post joints
    ".KsKzzzzzzzzKgK.",  # 17 open rack back frame shadow under top shelf
    ".KsK.KKKKK..KgK.",  # 18 middle tier: rounded rice cooker ("밥솥") lid back
    ".KsKKWWsWwK.KgK.",  # 19 rice cooker 3/4 domed lid + silver steam vent (s)!
    ".KsKKMMMMMKKBgK.",  # 20 cooker silver rim + 3/4 pantry box tucked inside post!
    ".KsKKeeeeeKRRgK.",  # 21 cooker upper body + red-labeled box + right post (gK)
    ".KsKKeKOKeKbbgK.",  # 22 rice cooker LCD badge w/ orange LED + box + post
    ".KsKKeeeevKbbgK.",  # 23 plump rice cooker front bowl + box + continuous post!
    ".KsKKvvvvqKqbgK.",  # 24 cooker curved lower base + box base + continuous post
    ".KsKddddddddKgK.",  # 25 3/4 rear steel deck of middle slide-out shelf
    ".KMssssssssssgK.",  # 26 middle steel shelf front rail
    ".KszKKKKKKKKKgd.",  # 27 middle shelf underside shadow
    ".KsKzzzzzzzzKgK.",  # 28 open clearance above bottom basket
    ".KsK.BBwwBB.KgK.",  # 29 folded kitchen linens peeking inside bottom basket
    ".KsKKKKKKKKKKgK.",  # 30 woven storage basket ("바구니") 3/4 back rim
    ".KsKCCCCCCCCKgK.",  # 31 basket 3/4 top braided rim between steel posts!
    ".KsKcacBBcatKgK.",  # 32 3/4 inner basket depth + visible stored cloth
    ".KsKCCCCCCCCKgK.",  # 33 basket front top braided lip!
    ".KsKcacacactKgK.",  # 34 woven rattan checker texture row 1
    ".KsKacaKKcatKgK.",  # 35 woven rattan + recessed oval handgrip slot (KK)!
    ".KsKcacuuactKgK.",  # 36 handgrip shadow pocket (uu)
    ".KsKacacacatKgK.",  # 37 rich alternating rattan weave
    ".KsKtcacacttKgK.",  # 38 lower basket weave shading
    ".KsKtatatattKgK.",  # 39 basket bottom weave bevel
    ".KsKddddddddKgK.",  # 40 bottom steel wire shelf 3/4 deck
    ".KMssssssssssgK.",  # 41 bottom steel shelf front bar
    ".KszKKKKKKKKKgd.",  # 42 bottom shelf shadow
    ".KsK........KgK.",  # 43 symmetric steel rack legs clearance above floor
    ".KkkK......KkkKS",  # 44 black rubber leveling feet + cast right shadow
    "..SSS......SSSS.",  # 45 grounded leg contact shadows
    "................",  # 46
    "................",  # 47
]


# =============================================================================
# 4. jp-in-ml-aisle-light (16x16, w=1, h=1, kind="flat", place="ground")
# Cinema theater walkable aisle step-nosing footlight ("통로 발밑 등(밟는 무늬)"):
# - Upper dark rubber anti-slip textured tread ("밟는 무늬", y=2..4) with
#   tactile alternating grip studs!
# - Sleek brushed-silver step nosing trim bar ("단 띠의 은색 테", y=5..6)
# - Directly beneath both ends of the silver bar (x=2..4 & x=11..13, y=7):
#   twin recessed glowing warm amber LED footlights ("바로 아래 양끝에 작은 호박색 등")
# - Warm amber light cones diffusing naturally across deep burgundy-wine theater
#   aisle carpet ("카펫으로 빛이 번진다", y=8..13)!
# =============================================================================
AISLE_LIGHT_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f flush rubber border & tread groove
    "k": ("kuro", 1),       # #201e30 dark anti-slip rubber rib valley
    "a": ("asphalt", 2),    # #3a3848 mid rubber anti-slip tread rib
    "p": ("asphalt", 4),    # #615f6e raised tactile anti-slip tread stud ("밟는 무늬")
    # Silver step nosing strip ("단 띠의 은색 테")
    "W": ("coolwhite", 5),  # #eef2f2 bright silver nosing specular edge
    "M": ("steel", 6),      # #cdd2d0 brushed silver nosing bar
    "s": ("steel", 4),      # #848a92 silver nosing lower bevel
    "z": ("steel", 2),      # #484a58 recessed LED bezel rim under nosing
    # Twin amber footlights ("양끝에 작은 호박색 등")
    "Y": ("yellow", 5),     # #f8eca0 intense amber-white LED core
    "O": ("orange", 5),     # #f6cc7c glowing amber LED lens
    "o": ("orange", 4),     # #e8a448 bright amber light spill near fixture
    # Warm light diffusing across dark theater burgundy carpet ("카펫으로 빛이 번진다")
    "r": ("rooftile", 4),   # #c67832 warm amber-lit carpet glow
    "b": ("brick", 3),      # #893437 soft amber-warmed burgundy carpet
    "m": ("maple", 2),      # #701c2c mid theater crimson-burgundy carpet
    "c": ("maple", 1),      # #4c1428 shaded deep wine cinema carpet weave
    "d": ("maple", 0),      # #2c1024 dark unlit cinema aisle carpet
}

AISLE_LIGHT_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKKKKK.",  # 01 flush step-pad top rubber edge
    ".KpapapapapapaK.",  # 02 wait -> exact 16 chars! Let's check width = 16!
]
AISLE_LIGHT_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKKKKK.",  # 01 flush step-pad top rubber edge
    ".KpapkpkpapkpkaK",  # 02 tactile anti-slip rubber studs ("밟는 무늬" row 1)
    ".KkkkkkkkkkkkkkK",  # 03 anti-slip tread drainage groove
    ".KapapkpkapapkaK",  # 04 staggered tactile anti-slip studs (row 2)
    ".KWWWWWWWWWWWWMK",  # 05 silver step-nosing trim ("단 띠의 은색 테")
    ".KssssssssssssgK".replace("g", "s"),  # 06 silver nosing lower lip
    ".KzOYOzddddzOYOK",  # 07 twin recessed amber LEDs right under silver ends!
    ".KrooorcddcroooK",  # 08 glowing amber light cones spilling onto carpet
    ".KorrrbmddmbrroK",  # 09 warm amber glow fanning across burgundy carpet!
    ".KbrrbbmcddmbbrK",  # 10 soft dithered amber-on-carpet falloff
    ".KmbmmmcddcmbbmK",  # 11 smooth warm carpet light fade
    ".KcmcdddcddcdcmK",  # 12 deep wine theater carpet weave
    ".KdddddcddcdddcK",  # 13 dark cinema carpet margin
    ".KKKKKKKKKKKKKK.",  # 14 crisp flush step-pad bottom edge
    "................",  # 15
]


# =============================================================================
# 5. jp-in-ml-info-board (16x32, w=1, h=2)
# Freestanding shopping-mall floor directory kiosk ("몰 안내판 1×1"):
# - 3px 3/4 brushed-silver top housing plane (y=3..5) + navy mall header strip
# - Backlit directory map inside silver frame (y=8..20): crisp white concourse
#   walkways dividing asymmetric color-coded shop blocks — Pink ("분홍"),
#   Green ("초록"), Blue ("파랑"), Yellow ("노랑") — plus a vivid RED
#   "You Are Here" pin dot ("현재 위치 빨간 점", zero text!) and glass sheen.
# - Twin brushed-steel pylon legs descending to a heavy 3/4 pedestal base
#   ("아래 받침", y=25..29) with floor contact shadow.
# =============================================================================
INFO_BOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer contour
    "k": ("kuro", 1),       # #201e30 dark bezel inner rim & base bumper
    "S": ("asphalt", 0),    # #1c1a2c grounded pedestal shadow
    # Brushed silver housing, side thickness & pedestal base
    "M": ("steel", 6),      # #cdd2d0 bright top-left silver cap highlight
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 top cap & pedestal top deck
    "g": ("steel", 4),      # #848a92 silver bezel & support legs
    "d": ("steel", 3),      # #646874 shaded silver right frame / base front
    "z": ("steel", 2),      # #484a58 3/4 right side housing depth
    # Header & backlit map background
    "N": ("navy", 2),       # #262e6c mall directory navy header band
    "n": ("glass", 5),      # #86b8c8 tiny directory header compass/map stripe
    "C": ("glass", 6),      # #c4e0e4 subtle backlit glass reflection sheen
    "W": ("white", 6),      # #fcfaf4 bright white map concourse walkway
    "w": ("coolwhite", 4),  # #dde2e8 map border & minor aisle
    # Color-coded shop zones (Pink, Green, Blue, Yellow) + Red "You Are Here" dot
    "P": ("pink", 4),       # #e09aa8 pink shop zone light
    "p": ("pink", 3),       # #c47088 pink shop zone mid
    "G": ("green", 4),      # #68bc74 green shop zone light
    "e": ("green", 3),      # #3c9858 green shop zone mid
    "B": ("blue", 4),       # #6c98cc blue shop zone light
    "b": ("blue", 3),       # #4470b0 blue shop zone mid
    "Y": ("yellow", 4),     # #ecd060 yellow shop zone light
    "y": ("yellow", 3),     # #d4ac38 yellow shop zone mid
    "R": ("red", 3),        # #b84434 vivid red "You Are Here" location dot!
    "r": ("red", 4),        # #d86a44 bright red dot highlight
}

INFO_BOARD_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKK...",  # 03 kiosk top back edge
    ".KMMMMMMMMMMsK..",  # 04 3/4 silver housing top plane (row 1: bright glint)
    ".KssssssssssgzK.",  # 05 3/4 silver housing top plane (row 2 + right depth z)
    ".KgNNnnNNNNNdzK.",  # 06 navy mall header band + subtle cyan accent bar
    ".KgkkkkkkkkkdzK.",  # 07 inner screen upper gasket
    ".KgCPPPWGGGGdzK.",  # 08 backlit map: Pink (PPP) & Green (GGGG) shop blocks!
    ".KgwPpPWGGeeWdzK"[0:15] + ".",  # wait: keep exact 16 chars!
]
INFO_BOARD_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKK...",  # 03 kiosk top back edge
    ".KMMMMMMMMMMsK..",  # 04 3/4 silver housing top plane (row 1: bright glint)
    ".KssssssssssgzK.",  # 05 3/4 silver housing top plane (row 2 + right depth z)
    ".KgNNnnNNNNNdzK.",  # 06 navy mall header band + cyan badge accent
    ".KgkkkkkkkkkdzK.",  # 07 inner screen upper gasket
    ".KgCPPPWGGGGdzK.",  # 08 backlit map: Pink (PPP) & Green (GGGG) shop zones!
    ".KgwPpPWGeeeWzK.".replace("Wz", "dz"),  # 09 white concourse aisle (W) between zones
    ".KgwppPWeeeeWzK.".replace("Wz", "dz"),  # 10
    ".KgWWWWCWWWWdzK.",  # 11 central horizontal mall concourse + glass glint (C)
    ".KgWWWRrWWWWdzK.",  # 12 vivid RED "You Are Here" dot (Rr) in main atrium!
    ".KgWWWWWWYYYdzK.",  # 13 L-shaped Yellow food-court wing starting right
    ".KgwBBBBWYyyWzK.".replace("Wz", "dz"),  # 14 Blue anchor store (BBBB) & Yellow zone!
    ".KgwBbbbWyyyWzK.".replace("Wz", "dz"),  # 15 crisp white north-south corridor
    ".KgwbbbbWWWWdzK.",  # 16 blue anchor store + south cross-aisle
    ".KgwWWWWWGeeWzK.".replace("Wz", "dz"),  # 17 south entrance walkway + green corner shop
    ".KgwPPwBBeeeWzK.".replace("Wz", "dz"),  # 18 small pink & blue boutique cells at bottom
    ".KgwwwwwwwwwdzK.",  # 19 backlit map lower margin
    ".KgkkkkkkkkkdzK.",  # 20 inner screen bottom bezel
    ".KddddddddddzzK.",  # 21 lower silver sign frame chin
    "..KKgK...KdKKK..",  # 22 twin brushed-steel support legs emerging under frame
    "...KgK...KdK....",  # 23 open space between kiosk legs
    "...KgK...KdK....",  # 24 twin steel legs meeting 3/4 pedestal base
    "..KKgKKKKKdKK...",  # 25 heavy pedestal base back edge
    ".KMMsssssssdsK..",  # 26 3/4 pedestal top plane (row 1: lit brushed steel)
    ".KssssssssssdzK.",  # 27 3/4 pedestal top plane (row 2: physical depth!)
    ".KggggggggggdzK.",  # 28 pedestal front vertical bevel face
    ".KkkkkkkkkkkzzK.",  # 29 dark rubberized base bumper trim
    "..KKKKKKKKKKKKSS",  # 30 grounded base contour + right shadow
    "...SSSSSSSSSSSS.",  # 31 crisp floor contact shadow
]


# =============================================================================
# 6. jp-in-ml-poster (16x32, w=1, h=2, kind="hang", place="roof")
# Cinema lobby backlit LED poster lightbox — Sunset Mountain ("노을 산"):
# - Cohesive 3/4 gunmetal-silver LED lightbox casing (3px top housing plane
#   y=3..5, 1px right side housing depth x=13, wall cast shadow y=28).
# - Backlit poster art (y=7..19): glowing golden sun setting behind layered
#   crimson-violet mountain ridges under a fiery sunset gradient sky (zero
#   people, zero text!).
# - Dark lower cinema billing band ("아래 어두운 띠", y=20..24) with authentic
#   single centered muted credit strip (zero readable letters).
# =============================================================================
POSTER_SUNSET_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp lightbox outer outline
    "k": ("kuro", 1),       # #201e30 dark lower billing band & inner bezel
    "S": ("pavement", 1),   # #403a56 soft wall cast shadow below lightbox
    # Brushed gunmetal-silver LED lightbox frame
    "M": ("steel", 6),      # #cdd2d0 bright top-left aluminum frame specular
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 top lightbox casing plane
    "g": ("steel", 4),      # #848a92 front silver frame mullion
    "d": ("steel", 3),      # #646874 right shaded silver mullion
    "z": ("steel", 2),      # #484a58 3/4 right housing side wall
    # Sunset sky & glowing sun
    "r": ("red", 2),        # #8e2a30 high dusk crimson sky
    "R": ("red", 4),        # #d86a44 warm coral-red sunset sky
    "o": ("orange", 3),     # #d07a2c rich tangerine sky band
    "O": ("orange", 4),     # #e8a448 glowing golden-orange horizon
    "Y": ("yellow", 5),     # #f8eca0 radiant setting sun disc & glass glint
    "y": ("orange", 5),     # #f6cc7c warm sun halo
    # Layered mountain ridges ("산 능선")
    "p": ("brick", 1),      # #4a2236 distant plum-purple mountain ridge
    "m": ("ink", 2),        # #3d2f52 mid violet mountain slope
    "i": ("ink", 1),        # #2b203f dark foreground mountain silhouette
    "I": ("ink", 0),        # #1a1226 deepest mountain valley
    # Subtle muted billing block on lower dark strip (zero letters)
    "b": ("pavement", 3),   # #767084 subtle centered abstract billing bar
    "a": ("pavement", 2),   # #5a546c dim secondary credit line
}

POSTER_SUNSET_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKK...",  # 03 lightbox top back edge
    ".KMMMMMMMMMMsK..",  # 04 3/4 aluminum lightbox top plane (bright gleam)
    ".KssssssssssgzK.",  # 05 3/4 top plane + right housing side depth (z)
    ".KgkkkkkkkkkdzK.",  # 06 inner dark LED bezel top
    ".KgYrrrrrrrrdzK.",  # 07 high crimson dusk sky + top-left acrylic glint (Y)
    ".KgrRRRRRRRRdzK.",  # 08 warm coral-crimson sky
    ".KgRRRRooRRRdzK.",  # 09 sunset cloud band
    ".KgooooooooodzK.",  # 10 rich tangerine-orange sunset sky
    ".KgooOyyyOOodzK.",  # 11 golden sun halo glowing over horizon
    ".KgOOyYYYyOOdzK.",  # 12 bright setting sun disc (YYY)!
    ".KgOpmYYYmpOdzK.",  # 13 distant plum peaks framing the sun
    ".KgpmmmYmmmpdzK.",  # 14 sun dipping into jagged mountain pass
    ".KgpmmimmmppdzK.",  # 15 layered violet mountain ridges ("산 능선")
    ".KgmiiiimmiidzK.",  # 16 foreground ridge crest
    ".KgiiiiiiIiidzK.",  # 17 dark silhouetted mountain slopes
    ".KgiiIIIIIiIdzK.",  # 18 deep twilight foothills
    ".KgIIIIIIIIIdzK.",  # 19 dark base of mountain range
    ".KgKKKKKKKKKdzK.",  # 20 crisp divider into lower dark billing strip
    ".KgkkkkkkkkkdzK.",  # 21 lower dark band ("아래 어두운 띠")
    ".KgkkbbbbbkkdzK.",  # 22 single subtle centered billing bar (no eye-dots!)
    ".KgkkaaaaakkdzK.",  # 23 dim lower credit rule (zero letters)
    ".KgkkkkkkkkkdzK.",  # 24 inner bottom bezel
    ".KggggggggggdzK.",  # 25 silver lightbox bottom frame bar
    ".KddddddddddzzK.",  # 26 lightbox lower bevel
    "..KKKKKKKKKKKKSS",  # 27 crisp bottom contour + cast wall shadow
    "...SSSSSSSSSSSS.",  # 28 soft wall shadow beneath hanging lightbox
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 7. jp-in-ml-poster-b (16x32, w=1, h=2, kind="hang", place="roof")
# Cinema lobby backlit LED poster lightbox — Space & Ringed Planet ("우주"):
# - Matching 3/4 gunmetal-silver LED lightbox frame for cohesive lobby rows.
# - Backlit poster art (y=7..19): deep cosmos starfield with twinkling stars,
#   soft teal nebula glow, and an illuminated golden-teal ringed planet
#   ("별과 고리 행성", zero people, zero text!) with a crisp diagonal ring.
# - Dark lower cinema billing band ("아래 어두운 띠", y=20..24).
# =============================================================================
POSTER_SPACE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f outer lightbox contour & deep space void
    "k": ("kuro", 1),       # #201e30 dark lower billing band & inner bezel
    "S": ("pavement", 1),   # #403a56 wall cast shadow below lightbox
    # Matching 3/4 silver LED lightbox frame
    "M": ("steel", 6),      # #cdd2d0 top-left aluminum frame specular
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 top casing plane
    "g": ("steel", 4),      # #848a92 front silver frame mullion
    "d": ("steel", 3),      # #646874 right shaded silver mullion
    "z": ("steel", 2),      # #484a58 3/4 right housing side wall
    # Deep cosmos, nebula & stars ("별")
    "N": ("navy", 0),       # #0e1030 deep midnight cosmos
    "n": ("navy", 1),       # #181c4c subtle cosmic blue nebula
    "t": ("glass", 1),      # #162a4a faint teal space nebula wisp
    "W": ("white", 6),      # #fcfaf4 bright twinkling star & ring specular
    "C": ("glass", 6),      # #c4e0e4 icy blue star / acrylic sheen
    # Ringed gas-giant planet ("고리 행성")
    "Y": ("yellow", 5),     # #f8eca0 sunlit planet crescent & bright front ring
    "y": ("cream", 4),      # #e4d6a8 pale golden planetary ring & cloud band
    "o": ("orange", 3),     # #d07a2c warm ochre gas-giant band
    "c": ("teal", 3),       # #3c9888 cool cyan-teal planetary hemisphere
    "u": ("navy", 3),       # #3a468c shaded night-side of planet
    # Subtle muted billing block on dark lower strip
    "b": ("tile", 4),       # #7088a0 subtle centered abstract billing bar
    "a": ("tile", 2),       # #3e5070 dim secondary credit rule
}

POSTER_SPACE_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKK...",  # 03 lightbox top back edge
    ".KMMMMMMMMMMsK..",  # 04 3/4 aluminum lightbox top plane
    ".KssssssssssgzK.",  # 05 3/4 top plane + right housing side depth (z)
    ".KgkkkkkkkkkdzK.",  # 06 inner dark LED bezel top
    ".KgCNNNNNWNNdzK.",  # 07 deep space + top-left glint (C) + bright star (W)
    ".KgNNnNNNNNNdzK.",  # 08 dark cosmos
    ".KgNCnnNNNNydzK.",  # 09 star (C) + upper-right tip of planetary ring (y)
    ".KgNNNNYYooYdzK.",  # 10 sunlit planet top pole (YYoo) + outer ring tip (Y)!
    ".KgNNNYYYYoodzK.",  # 11 top-left lit gas-giant cloud bands
    ".KgNNyYcccoNdzK.",  # 12 ring crossing front + teal/ochre planet bands
    ".KgNyYWyycuNdzK.",  # 13 luminous diagonal ring (yYWyy) sweeping across planet!
    ".KgNWyNcuuuNdzK.",  # 14 lower-left bright ring loop + shaded planet hemisphere
    ".KgNyNNuuuNNdzK.",  # 15 ring tip (y) + crescent shadow of ringed planet
    ".KgNNNNtNNNNdzK.",  # 16 faint teal nebula below planet
    ".KgNNWNNttCNdzK.",  # 17 twinkling lower starfield (W, C)
    ".KgNNNNtNNNNdzK.",  # 18 deep space expanse
    ".KgNNNNNNWNNdzK.",  # 19 distant star above lower band
    ".KgKKKKKKKKKdzK.",  # 20 crisp divider into lower dark billing strip
    ".KgkkkkkkkkkdzK.",  # 21 lower dark band ("아래 어두운 띠")
    ".KgkkbbbbbkkdzK.",  # 22 single subtle centered billing bar
    ".KgkkaaaaakkdzK.",  # 23 dim lower credit rule (zero letters)
    ".KgkkkkkkkkkdzK.",  # 24 inner bottom bezel
    ".KggggggggggdzK.",  # 25 silver lightbox bottom frame bar
    ".KddddddddddzzK.",  # 26 lightbox lower bevel
    "..KKKKKKKKKKKKSS",  # 27 crisp bottom contour + cast wall shadow
    "...SSSSSSSSSSSS.",  # 28 soft wall shadow beneath hanging lightbox
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 8. jp-in-ml-poster-c (16x32, w=1, h=2, kind="hang", place="roof")
# Cinema lobby backlit LED poster lightbox — Ocean Waves & Sailboat ("바다"):
# - Matching 3/4 gunmetal-silver LED lightbox frame.
# - Backlit poster art (y=7..19): bright azure sea sky with soft clouds, crisp
#   white-sailed wooden sailboat ("돛배") heeled on rolling sapphire & teal
#   ocean waves with foaming whitecaps ("파도", zero people, zero text!).
# - Dark lower cinema billing band ("아래 어두운 띠", y=20..24).
# =============================================================================
POSTER_SEA_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f outer lightbox contour
    "k": ("kuro", 1),       # #201e30 dark lower billing band & inner bezel
    "S": ("pavement", 1),   # #403a56 wall cast shadow below lightbox
    # Matching 3/4 silver LED lightbox frame
    "M": ("steel", 6),      # #cdd2d0 top-left aluminum frame specular
    "s": ("steel", 5),      # #a8aeb0 lit 3/4 top casing plane
    "g": ("steel", 4),      # #848a92 front silver frame mullion
    "d": ("steel", 3),      # #646874 right shaded silver mullion
    "z": ("steel", 2),      # #484a58 3/4 right housing side wall
    # Sky, clouds, sailboat ("돛배") & rolling ocean waves ("파도")
    "C": ("glass", 6),      # #c4e0e4 bright sky horizon & acrylic glint
    "c": ("glass", 5),      # #86b8c8 clear azure sea sky
    "W": ("white", 6),      # #fcfaf4 sunlit white sail & foaming wave crest!
    "w": ("cream", 5),      # #f2e8c4 warm sunlit canvas sail shading
    "h": ("wood", 4),       # #7e5536 wooden sailboat hull & mast
    "u": ("wood", 2),       # #4a2e2c dark hull waterline shadow
    "T": ("teal", 4),       # #6cbca0 bright turquoise wave crest
    "t": ("glass", 3),      # #346a86 mid ocean swell
    "B": ("blue", 3),       # #4470b0 rolling sapphire sea
    "b": ("blue", 2),       # #2c4c90 deep ocean wave trough
    "N": ("blue", 1),       # #1c3068 dark abyssal foreground sea
    # Subtle muted billing block on dark lower strip
    "l": ("tile", 4),       # #7088a0 subtle centered abstract billing bar
    "a": ("tile", 2),       # #3e5070 dim lower credit rule
}

POSTER_SEA_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "..KKKKKKKKKKK...",  # 03 lightbox top back edge
    ".KMMMMMMMMMMsK..",  # 04 3/4 aluminum lightbox top plane
    ".KssssssssssgzK.",  # 05 3/4 top plane + right housing side depth (z)
    ".KgkkkkkkkkkdzK.",  # 06 inner dark LED bezel top
    ".KgCccccccccdzK.",  # 07 bright azure sky + top-left glint (C)
    ".KgccWWchcccdzK.",  # 08 airy cloud + wooden masthead tip (h)
    ".KgccccWhWccdzK.",  # 09 tall triangular mainsail & mast ("돛배")
    ".KgccccWhWWcdzK.",  # 10 billowing white mainsail + forward jib
    ".KgCCCwWhWWwdzK.",  # 11 sunlit twin sails catching sea breeze!
    ".KgCCCwwhWWwdzK.",  # 12 full sails above sparkling horizon
    ".KgttthhhhhhdzK.",  # 13 wooden boat hull (hhhhhh) slicing through sea
    ".KgTWuuuuuuWdzK.",  # 14 bow & stern whitecap spray around dark hull!
    ".KgWWTTTTttBdzK.",  # 15 foaming turquoise wave crest ("파도") rolling left
    ".KgttBBBBbbBdzK.",  # 16 deep sapphire wave swell
    ".KgbbbBTWWTTdzK.",  # 17 second foreground foaming whitecap wave (TWWTT)!
    ".KgbbbbBBBBbdzK.",  # 18 rolling blue foreground sea
    ".KgNNNNbNNNNdzK.",  # 19 deep ocean trough at bottom of artwork
    ".KgKKKKKKKKKdzK.",  # 20 crisp divider into lower dark billing strip
    ".KgkkkkkkkkkdzK.",  # 21 lower dark band ("아래 어두운 띠")
    ".KgkklllllkkdzK.",  # 22 single subtle centered billing bar
    ".KgkkaaaaakkdzK.",  # 23 dim lower credit rule (zero letters)
    ".KgkkkkkkkkkdzK.",  # 24 inner bottom bezel
    ".KggggggggggdzK.",  # 25 silver lightbox bottom frame bar
    ".KddddddddddzzK.",  # 26 lightbox lower bevel
    "..KKKKKKKKKKKKSS",  # 27 crisp bottom contour + cast wall shadow
    "...SSSSSSSSSSSS.",  # 28 soft wall shadow beneath hanging lightbox
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 9. jp-in-ml-cinema-entrance (32x32, w=2, h=2)
# 2-tile-wide open shopping-mall -> multiplex cinema entrance portal ("문짝 없음"):
# - Projecting 3/4 marquee canopy ("위에 전구가 줄지어 켜진 차양 띠", y=1..10):
#   5px physical 3/4 dark-gunmetal marquee roof deck + gold-trimmed burgundy
#   front marquee fascia studded with a continuous row of glowing warm bulbs!
# - Flanked by dark-steel portal piers (x=1..3, x=28..30) with 3/4 plinths and
#   plush pleated crimson velvet theater curtains ("양옆에 붉은 막", x=4..9 &
#   x=22..27) cinched mid-height with golden braided tieback cords!
# - Wide open doorway ("열린 통로, 문짝 없음", x=10..21): darkened cinema foyer
#   interior with a continuous warm amber ceiling cove-light strip & dark rear
#   corridor wall, while the gold-bordered red carpet runner ("붉은 카펫이 어두운
#   로비 안쪽으로 이어지고") emerges smoothly out of the deep lobby darkness into
#   the bright mall foreground without any door leaves or hard box edges!
# =============================================================================
CINEMA_ENTRANCE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & pitch-dark cinema foyer abyss
    "k": ("kuro", 1),       # #201e30 dark lobby wall depth & marquee bulb socket
    "I": ("ink", 0),        # #1a1226 deep darkened cinema corridor wall
    "i": ("ink", 1),        # #2b203f mid-dark foyer wall wainscoting trim
    "S": ("asphalt", 0),    # #1c1a2c grounded pier plinth shadow
    # 3/4 Marquee roof deck & dark-steel portal piers
    "M": ("steel", 5),      # #a8aeb0 bright front-left marquee roof edge
    "s": ("steel", 4),      # #848a92 lit 3/4 marquee canopy top deck
    "g": ("steel", 3),      # #646874 mid gunmetal marquee deck & pier highlight
    "d": ("steel", 2),      # #484a58 dark steel portal pier face
    "z": ("steel", 1),      # #30303f shaded steel pier & soffit shadow
    # Glowing marquee bulbs & brass/gold trim ("전구가 줄지어 켜진 차양 띠")
    "Y": ("yellow", 5),     # #f8eca0 dazzling incandescent marquee bulb core!
    "O": ("orange", 4),     # #e8a448 warm amber bulb glow & gold curtain tieback
    "y": ("yellow", 3),     # #d4ac38 brushed gold marquee trim & carpet border
    "a": ("yellow", 2),     # #aa8024 dim gold carpet border receding into dark lobby
    "n": ("yellow", 1),     # #7a5420 deep shadowed gold cove light / far carpet trim
    "w": ("yellow", 0),     # #4a3020 faintest gold carpet edge fading into darkness
    # Crimson velvet curtains ("양옆에 붉은 막") & receding red carpet ("붉은 카펫")
    "R": ("red", 4),        # #d86a44 bright velvet curtain pleat ridge
    "r": ("red", 3),        # #b84434 lit crimson curtain & foreground red carpet!
    "m": ("maple", 3),      # #942c30 rich mid-crimson carpet & curtain fold
    "c": ("maple", 2),      # #701c2c shaded velvet fold & mid-depth lobby carpet
    "v": ("maple", 1),      # #4c1428 deep shadow curtain valley & receding carpet
    "u": ("maple", 0),      # #2c1024 furthest dark-lit red carpet fading into foyer
}

CINEMA_ENTRANCE_ROWS = [
    "................................",  # 00
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 01 marquee canopy rear 3/4 outline
    "KMMMMMMMMMMMMMMMMMMMMMMMMMMMMMsK",  # 02 3/4 marquee roof plane (row 1: front-left gleam)
    "KsssssssssssssssssssssssssssssgK",  # 03 3/4 marquee roof plane (row 2)
    "KssggggggggggggggggggggggggggsgK",  # 04 3/4 marquee roof plane (row 3: recessed panel)
    "KgggggggggggggggggggggggggggggdK",  # 05 3/4 marquee roof plane (row 4: 5px deep!)
    "KyyyyyyyyyyyyyyyyyyyyyyyyyyyyyaK",  # 06 upper brushed-brass marquee cornice molding
    "KkYkOkYkOkYkOkYkOkYkOkYkOkYkOkkK",  # 07 ROW OF GLOWING MARQUEE BULBS ("전구가 줄지어 켜진")!
    "KcvvvvvvvvvvvvvvvvvvvvvvvvvvvvcK",  # 08 burgundy marquee fascia band
    "KyyyyyyyyyyyyyyyyyyyyyyyyyyyyyaK",  # 09 lower brass marquee lip
    ".KzzzzzzzzzzzzzzzzzzzzzzzzzzzzK.",  # 10 deep marquee overhang soffit shadow
    ".KgdKrcRcvrKKKKKKKKKKrvcRcrKdzK.",  # 11 side piers + red curtains + pitch-dark foyer void
    ".KgdKrcRcvrKKKKKKKKKKrvcRcrKdzK.",  # 12 deep dark open cinema foyer beyond marquee
    ".KgdKrcRcvrKIIIIIIIIKrvcRcrKdzK.",  # 13 dark foyer depth
    ".KgdKrcRcvvIIuuuuuuIIvvcRcrKdzK.",  # 14 red carpet emerging out of deep foyer darkness!
    ".KgdKmcRcvIIwuuuuuuwIIvcRcmKdzK.",  # 15 faint gold carpet borders appearing in shadow
    ".KgdKmcRcvIIwuvvvvuwIIvcRcmKdzK.",  # 16 smooth continuous carpet runner receding inward
    ".KgdKvcRcmIInuvvvvunIIcmRcvKdzK.",  # 17 curtains curving gently inward toward tiebacks
    ".KgdKvcRcmIInvvvvvvnIImcRcvKdzK.",  # 18 carpet brightening smoothly toward lobby portal
    ".KgdKkOOOOyKnuvvvvunKyOOOOkKdzK.",  # 19 GOLDEN ROPE TIEBACKS (OOOOy) cinching curtains!
    ".KgdKvcRcmKKavvvvvvaKKmcRcvKdzK.",  # 20 carpet brightening smoothly toward portal
    ".KgdKrcRcvrKavcvvcvaKrvcRcrKdzK.",  # 21 flaring lower velvet curtain skirts
    ".KgdKrcRcvrKaccccccaKrvcRcrKdzK.",  # 22 gold-trimmed red carpet runner
    ".KgdKrcRcvrKyccccccyKrvcRcrKdzK.",  # 23 wide open corridor (zero door leaves!)
    ".KgdKrcRcvrKymmmmmmyKrvcRcrKdzK.",  # 24 rich crimson carpet emerging into mall light
    ".KgdKmcRcvcKymmmmmmyKcvcRcmKdzK.",  # 25
    ".KgdKmcRcvcKyrrrrrryKcvcRcmKdzK.",  # 26 vibrant red carpet crossing open threshold!
    ".KgdKvcvmvcKyrrrrrryKcmvmcvKdzK.",  # 27 weighted velvet curtain hems brushing floor
    ".KssKKKKKKKKyrrrrrryKKKKKKKKgdK.",  # 28 3/4 pier base plinths + continuous open carpet!
    ".KggggdSKKKKyrrrrrryKKKKKdzggzK.",  # 29 pier bases + wide open red carpet threshold
    ".KKKKKKS...KymmmmmmyK....KKKKKSS",  # 30 flush carpet threshold lip + pier shadows
    "............KKKKKKKK............",  # 31 crisp carpet runner front edge
]


# =============================================================================
# 10. jp-in-ml-clothes-rack (32x32, w=2, h=2, kind="floor")
# Boutique / mall 2-tile chrome garment rack ("크롬 봉 행거 2×1"):
# - Horizontal chrome top rail (y=4..5) supported by vertical chrome side uprights
#   (x=3..4 & x=27..28) with silver end-caps and curved wire hanger hooks!
# - Dense row of 7 tailored colorful shirts & jackets ("색색 셔츠·재킷이 옷걸이에
#   촘촘히 걸려 있고", x=5..26, y=6..21) showing TRUE 3/4 4px top shoulder
#   thickness (y=6..9), collar/lapel notches, sleeve seams, pocket accents, and
#   a visible 3/4 draped sleeve & lapel on the end navy blazer so the whole row
#   has rich sculptural volume rather than flat vertical stripes!
# - Open lower chrome frame ("아래 바퀴 달린 받침 틀", y=23..30): 3/4 rectangular
#   chrome base stretcher + 4 dark rubber swivel caster wheels + floor shadow.
# =============================================================================
CLOTHES_RACK_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & rubber caster wheels
    "k": ("kuro", 1),       # #201e30 deep garment fold shadow & wheel core
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow under rack & clothes
    # Chrome rack bars, uprights & wire hanger hooks ("크롬 봉")
    "W": ("coolwhite", 5),  # #eef2f2 bright chrome specular bar highlight
    "M": ("steel", 6),      # #cdd2d0 lit chrome rail & hanger hooks
    "s": ("steel", 5),      # #a8aeb0 mid chrome upright & base bar
    "g": ("steel", 4),      # #848a92 shaded rear chrome stretcher bar
    "d": ("steel", 3),      # #646874 dark chrome joint / caster fork
    # 1. Cream trench cardigan ("흰/크림")
    "C": ("cream", 6),      # #faf3dc bright cream shoulder top
    "c": ("cream", 4),      # #e4d6a8 mid cream sleeve/front
    "q": ("cream", 2),      # #ab9a78 shaded cream fold & cuff
    # 2. Coral-red bomber jacket ("빨강")
    "R": ("red", 5),        # #ee9a6a bright coral-red shoulder top
    "r": ("red", 3),        # #b84434 vibrant red jacket body
    "m": ("maple", 2),      # #701c2c deep red crease & rib hem
    # 3. Sky-blue Oxford shirt ("하늘/파랑")
    "B": ("blue", 5),       # #a0c0e0 bright sky-blue shoulder top & collar
    "b": ("blue", 4),       # #6c98cc mid blue shirt body
    "u": ("blue", 2),       # #2c4c90 shaded blue pleat
    # 4. Mustard-yellow hoodie/knit ("노랑")
    "Y": ("yellow", 5),     # #f8eca0 bright yellow hood/shoulder top
    "y": ("yellow", 4),     # #ecd060 warm yellow knit body
    "o": ("orange", 3),     # #d07a2c shaded amber-ochre pocket/fold
    # 5. Sage-green utility parka ("초록")
    "G": ("midori", 6),     # #a8c49a bright sage shoulder top
    "e": ("midori", 4),     # #588868 mid sage-green parka body
    "f": ("midori", 2),     # #2a4e48 shaded forest-green pocket & seam
    # 6. Rose-pink blouse ("분홍")
    "P": ("pink", 5),       # #f4c8cc bright blush-pink shoulder top
    "p": ("pink", 3),       # #c47088 mid rose-pink blouse
    "v": ("pink", 2),       # #984c6a shaded pink fold
    # 7. Navy tailored blazer on right end (shows 3/4 sleeve, lapel & brass button!)
    "N": ("navy", 4),       # #5a68a8 lit navy blazer shoulder & sleeve ridge
    "n": ("navy", 3),       # #3a468c mid navy blazer front panel
    "i": ("navy", 1),       # #181c4c shaded navy under-sleeve & hem
}

CLOTHES_RACK_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "..KKK......................KKK..",  # 03 chrome side upright top caps
    "..KWKKKKKKKKKKKKKKKKKKKKKKKKWK..",  # 04 horizontal chrome bar upper contour
    "..KWMWMWMWMWMWMWMWMWMWMWMWMWMK..",  # 05 gleaming chrome rail + wire hanger hooks!
    "..KMsCCCRRRBBBYYYGGGPPPNNNNsMK..",  # 06 3/4 garment shoulders row 1 (lit top ridge!)
    "..KsKCcCRrRBbBYyYGeGPpPNnNNKsK..",  # 07 3/4 shoulders row 2 (collar & hanger curvature)
    "..KsKCCcRRrBBbYYyGGePPpNNniKsK..",  # 08 3/4 shoulders row 3 (4px thick top volume!)
    "..KsKccqRrmBbuyYoGefPpvNCniKsK..",  # 09 shoulder bevel + navy blazer white shirt V-lapel (C)!
    "..KsKccqrrmbbuyyoeeffpvNnniKsK..",  # 10 upper sleeves & tailored lapel notch
    "..KsKcqcrrmbBuyyoeeffpvNnniKsK..",  # 11 subtle sleeve drape & Oxford shirt placket glint (B)
    "..KsKccqrmmbbuyyoeGffpvNnYiKsK..",  # 12 parka flap glint (G) + blazer gold button (Y)!
    "..KsKccqrrmbbuyooeeffpvNninKsK..",  # 13 natural diagonal fabric folds & blazer sleeve seam
    "..KsKcqqrrmbuuyyoeeffpvNninKsK..",  # 14 mid-torso tailored hang
    "..KsKccqrmmbBuyooefeffvNninKsK..",  # 15 parka cargo pocket (fef) & shirt button dot
    "..KsKcqqrmmbbuyooeeffpvNnikKsK..",  # 16 lower sleeve taper
    "..KsKcqkmmkbuyyooeffpvvkniKksK..",  # 17 red bomber ribbed cuff/hem (mm) + blazer sleeve cuff!
    "..KsKcqkKKkbuyooeffkpvvkniKksK..",  # 18 red bomber jacket ends cleanly at waist length
    "..KsKqqk..kbukoeffk.KKvkniiKsK..",  # 19 pink blouse ends; cardigan, shirt, parka, blazer hang lower
    "..KsKKKK..KKK.KffKK...KkniiKsK..",  # 20 staggered boutique hems (parka & blazer longest)
    "..KsK.........KKKK....KKKKKksK..",  # 21 crisp tailored hem silhouettes
    "..KsK......................KsK..",  # 22 open clearance beneath hanging garments
    "..KsKKKKKKKKKKKKKKKKKKKKKKKKsK..",  # 23 3/4 rear chrome base stretcher bar!
    ".KMsggggggggggggggggggggggggsMK.",  # 24 rear chrome base rail + 3/4 angled side foot bars
    ".KMK..KK................KK..KMK.",  # 25 rear swivel caster wheels + chrome side bars
    ".KMsKKKKKKKKKKKKKKKKKKKKKKKKsMK.",  # 26 front chrome base stretcher bar outline
    ".KWWWWWWWWWWWWWWWWWWWWWWWWWWWMK.",  # 27 gleaming front 3/4 chrome base bar!
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 28 front base bar lower contour
    "..KdK.SS................SS.KdK..",  # 29 front caster silver forks (d) + rear wheel shadows
    "..KKKSSSSSSSSSSSSSSSSSSSSSSKKKS.",  # 30 front rubber caster wheels (KKK) + rack floor shadow
    "...SSS....................SSSS..",  # 31 crisp caster wheel contact shadows
]


SPRITES = [
    ("jp-in-mc-notice-board", (32, 32), NOTICE_BOARD_ROWS, NOTICE_BOARD_LEGEND),
    ("jp-in-mc-elevator", (32, 48), ELEVATOR_ROWS, ELEVATOR_LEGEND),
    ("jp-in-microwave-rack", (16, 48), MICROWAVE_RACK_ROWS, MICROWAVE_RACK_LEGEND),
    ("jp-in-ml-aisle-light", (16, 16), AISLE_LIGHT_ROWS, AISLE_LIGHT_LEGEND),
    ("jp-in-ml-info-board", (16, 32), INFO_BOARD_ROWS, INFO_BOARD_LEGEND),
    ("jp-in-ml-poster", (16, 32), POSTER_SUNSET_ROWS, POSTER_SUNSET_LEGEND),
    ("jp-in-ml-poster-b", (16, 32), POSTER_SPACE_ROWS, POSTER_SPACE_LEGEND),
    ("jp-in-ml-poster-c", (16, 32), POSTER_SEA_ROWS, POSTER_SEA_LEGEND),
    ("jp-in-ml-cinema-entrance", (32, 32), CINEMA_ENTRANCE_ROWS, CINEMA_ENTRANCE_LEGEND),
    ("jp-in-ml-clothes-rack", (32, 32), CLOTHES_RACK_ROWS, CLOTHES_RACK_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    expected = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rendered_ids = []
    for sprite_id, size, rows, legend in SPRITES:
        if sprite_id not in expected:
            raise KeyError(f"Unexpected sprite id {sprite_id}")
        if expected[sprite_id] != size:
            raise ValueError(f"{sprite_id}: spec size {expected[sprite_id]} != {size}")
        img = render_grid(rows, legend, ramps, size, sprite_id)
        out_path = OUT_DIR / f"{sprite_id}.png"
        img.save(out_path, format="PNG")
        rendered_ids.append(sprite_id)
        print(f"Wrote {out_path} ({size[0]}x{size[1]})")

    missing = set(expected.keys()) - set(rendered_ids)
    if missing:
        raise RuntimeError(f"Missing sprites from spec: {sorted(missing)}")
    print(f"Successfully generated {len(rendered_ids)}/{len(expected)} sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
