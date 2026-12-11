#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b01 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is authored pixel-by-pixel via dedicated hand-crafted pixel grids
(zero generic box34/framed_rect templates), adhering strictly to Form-Class Physical-Depth
3/4 orthographic perspective, top-left specular lighting -> rich textured midtones ->
bottom-right shadow volume & grounded cast shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
BATCH_SPEC_PATH = HERE / "jp_city-b01.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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
# 1. jp-hokora-jizo (32x32, 2x2)
# Wayside Shitamachi Jizo Shrine (지장보살 감실):
# - Orthogonal 3/4 kawara ceramic tiled roof (8px deep top plane y=2..9) with
#   silver-slate munegawara ridge cap, ornamental onigawara end-caps, vertical
#   kawara tile ribs, round nokimaru eave tiles, cedar fascia & eave shadow.
# - Aged cedar wooden shrine alcove housing TWO serene stone Jizo Bosatsu statues
#   side-by-side (gentle closed eyes, bright vermilion-red bibs / yodarekake).
# - Front offering ledge with celadon vase + pink/yellow flowers & leaves (left)
#   and white porcelain offering teacup with green tea + brass coin (center/right).
# - Weathered mossy ashlar stone pedestal plinth & bottom-right cast shadow.
# =============================================================================
HOKORA_JIZO_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp deepest outline & sanctuary depth
    "S": ("asphalt", 0),    # #1c1a2c cast shadow on alley ground
    # Kawara slate-grey ceramic roof tiles
    "7": ("kawara", 7),     # #d2d2cc bright ridge & nokimaru tile glint
    "6": ("kawara", 6),     # #adb3ba lit kawara ridge / eave dot
    "5": ("kawara", 5),     # #8a94a8 sunlit kawara tile roll
    "4": ("kawara", 4),     # #6a7592 mid-light kawara tile
    "3": ("kawara", 3),     # #51597c mid kawara tile
    "2": ("kawara", 2),     # #3b4263 kawara channel groove / right slope
    "1": ("kawara", 1),     # #2a2c4a deep kawara tile shadow
    "0": ("kawara", 0),     # #1b1a33 roof outline & under-eave crease
    # Cedar & darkwood shrine carpentry
    "C": ("cedar", 6),      # #e6c898 sunlit cedar rafter catchlight
    "c": ("cedar", 5),      # #d2ac78 bright cedar wood pillar/fascia
    "w": ("cedar", 4),      # #b88e5c warm mid cedar timber
    "u": ("cedar", 3),      # #9a7048 aged cedar mid-dark
    "n": ("wood", 3),       # #633f2e shaded timber pillar
    "d": ("wood", 2),       # #4a2e2c dark wood molding
    "x": ("darkwood", 1),   # #22141c recessed wooden shrine interior
    "z": ("darkwood", 2),   # #331e22 vertical plank back-wall grain
    # Stone Jizo statues & stone pedestal base
    "J": ("stone", 6),      # #dcd4c4 bright sunlit Jizo head & stone lip
    "j": ("stone", 5),      # #c4b8ac smooth pale Jizo stone
    "s": ("stone", 4),      # #aa9a94 mid stone statue & plinth top
    "g": ("stone", 3),      # #928484 shaded Jizo robe & ashlar block
    "q": ("stone", 2),      # #6d6363 gentle closed Jizo eyes & mortar
    "p": ("stone", 1),      # #4a3a52 deep stone joint
    "f": ("flagstone", 2),  # #605f52 weathered lower flagstone block
    "e": ("flagstone", 1),  # #44443e dark lower plinth shadow
    # Vermilion-red Jizo bibs (yodarekake)
    "R": ("red", 5),        # #ee9a6a bright top-left red bib highlight
    "r": ("red", 4),        # #d86a44 vivid vermilion red bib
    "a": ("red", 3),        # #b84434 rich crimson bib fold
    "b": ("red", 2),        # #8e2a30 shaded right bib fold
    # Offering flowers, celadon vase, porcelain teacup & alley moss
    "P": ("pink", 5),       # #f4c8cc bright pink offering flower petal
    "k": ("pink", 3),       # #c47088 deep pink blossom center
    "Y": ("yellow", 5),     # #f8eca0 bright yellow flower / brass coin glint
    "y": ("yellow", 3),     # #d4ac38 warm gold offering accent
    "L": ("foliage", 5),    # #73b83e fresh flower leaf
    "l": ("foliage", 3),    # #2f6a36 shaded leaf stem
    "T": ("teal", 4),       # #6cbca0 celadon flower vase highlight
    "t": ("teal", 2),       # #20706c celadon vase body
    "W": ("white", 6),      # #fcfaf4 white porcelain offering cup rim
    "v": ("white", 4),      # #e4e0e2 shaded porcelain cup side
    "G": ("green", 4),      # #68bc74 green tea inside offering cup
    "M": ("moss", 3),       # #768644 green moss on damp stone base
    "m": ("moss", 1),       # #3a4526 dark damp moss shadow
}

HOKORA_JIZO_ROWS = [
    "................................",  # 00
    "...00000000000000000000000000...",  # 01 orthogonal roof ridge back edge (x=3..28)
    "..0767766665555554444443333460..",  # 02 gleaming munegawara ridge cap + onigawara ends
    "..0543333332222222222221111240..",  # 03 ridge cap lower step & mortar seam
    "..0652542542542432432321321340..",  # 04 parallel 3/4 kawara tiled roof plane (x=2..29)
    "..0542542542542432432321321230..",  # 05 vertical kawara rolls & deep channels
    "..0542542432432432321321211230..",  # 06 3/4 kawara tiled slope
    "..0431431431431321321211210120..",  # 07 lower tile courses
    ".076366366355255244144133033140.",  # 08 1px flared eave with round nokimaru tile caps!
    ".021121121111111111011011011010.",  # 09 crisp dark kawara eave lip
    "..KCCcwwcwwcwwuuuuuunnnndddndK..",  # 10 warm cedar eave fascia & exposed rafter ends
    "....KddddKKKKKKKKKKKKKKddddK....",  # 11 deep eave overhang cast shadow onto shrine box
    "....KcwwunKxzxzxzxzxzxKunddK....",  # 12 carved cedar lintel beam & upper sanctuary shadow
    "....KcwwnKxzzxzzzzxzxzxKnudK....",  # 13 wooden back wall plank grain inside dark alcove
    "....KcwuKxzzJjjxzzxJjgzxKndK....",  # 14 TWO round stone Jizo heads inside sanctuary!
    "....KcwuKxzJjjjgxzzJjsgzKndK....",  # 15 smooth pale stone Jizo foreheads
    "....KcwuKxzjqjqgxzzjqjgzKndK....",  # 16 soft serene closed eyes (q) on both Jizo statues!
    "....KcwuKxzRrrabxzzRrabzKndK....",  # 17 bright vermilion-red yodarekake bibs tied on necks!
    "....KcwuKxzrrrabxzzrrabzKndK....",  # 18 vivid red bibs draped across Jizo chests
    "....KcwuKxsgraagsxsgabgsKndK....",  # 19 lower red bib tips over stone shoulders
    "....KcwPLKsgjjggsxsgsggsKndK....",  # 20 flower buds (P,L) left + Jizo folded stone hands!
    "....KcYPkLKssggqxxxsggqKnudK....",  # 21 pink/yellow offering flowers + lower Jizo robes
    "...KcwLlTtusqqqWWGWqqqquuundK...",  # 22 celadon vase (Tt) + white porcelain tea cup (WWGW)!
    "...KCCcwtwwwwuuWvvWyyuuuuundK...",  # 23 cedar offering sill + teacup base + brass coin (yy)
    "...KddddddddddddddddddddddddK...",  # 24 crisp shadow seam under wooden shrine box
    "..KJjjssssssggggggggqqqqqqqqpK..",  # 25 3/4 stone pedestal top ledge (x=2..29)
    "..KJJjjssssssggggggqqqqqqqqppK..",  # 26 bright 1px front stone lip of plinth
    "...KssggqqpsssggqpsssgqqppfeK...",  # 27 carved ashlar stone blocks with vertical joints
    "...KMmsgqqpffggqqpfffqqppfemKS..",  # 28 weathered stone base with damp green alley moss (Mm)
    "...KmmffeeefffeeefffffeeeeemKS..",  # 29 lower mossy stone footing + right cast shadow
    "....KKKKKKKKKKKKKKKKKKKKKKKKSS..",  # 30 grounded base outline + bottom-right shadow
    ".....SSSSSSSSSSSSSSSSSSSSSSSS...",  # 31 soft alley ground shadow lip
]


# =============================================================================
# 2. jp-in-am-neon-sign (16x32, 1x2, hang)
# Game Center Hanging Neon Decoration (네온 장식 — 별·번개):
# - Dark vertical metal-framed acrylic backing board with top hanging brackets
#   and 2px 3/4 top edge thickness.
# - Upper motif: Glowing pink neon tube 5-point star with lower-step pink halo
#   bleed onto the dark board.
# - Lower motif: Razor-sharp zig-zag cyan/teal neon lightning bolt with
#   lower-step teal halo bleed onto the dark board.
# - Crisp yellow twinkle/sparkle dots, zero letters or logos.
# =============================================================================
AM_NEON_SIGN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f dark backing board edge & shadow
    "D": ("kuro", 1),       # #201e30 matte dark charcoal board surface
    "N": ("navy", 0),       # #0e1030 deep midnight inner board tone
    "S": ("asphalt", 0),    # #1c1a2c wall drop shadow
    # Brushed dark steel frame & hanging brackets
    "M": ("steel", 5),      # #a8aeb0 bright top-left metal bracket glint
    "m": ("steel", 3),      # #646874 lit top bevel & left metal bezel
    "f": ("steel", 2),      # #484a58 mid dark metal frame
    "e": ("steel", 1),      # #30303f shaded right/bottom metal frame
    # Pink neon tube star + lower-step board glow
    "W": ("white", 6),      # #fcfaf4 hot neon core apex glint
    "P": ("pink", 5),       # #f4c8cc bright glowing pink neon tube core
    "p": ("pink", 4),       # #e09aa8 vivid pink neon glass tube
    "k": ("pink", 3),       # #c47088 mid pink neon curve
    "h": ("pink", 1),       # #6a3050 soft pink neon halo glow on board
    "g": ("pink", 0),       # #3c1c38 subtle outer pink board falloff
    # Cyan / teal neon tube lightning bolt + lower-step board glow
    "C": ("glass", 6),      # #c4e0e4 hot cyan-white neon bolt core
    "T": ("teal", 5),       # #a4dcc0 bright cyan-mint neon tube
    "t": ("teal", 4),       # #6cbca0 vibrant teal neon tube
    "c": ("teal", 3),       # #3c9888 mid cyan-teal neon bend
    "b": ("teal", 1),       # #144a50 lower-step teal neon glow on board
    "a": ("teal", 0),       # #0c2a34 outer dark teal board falloff
    # Yellow sparkle / twinkle dots
    "Y": ("yellow", 5),     # #f8eca0 bright yellow sparkle dot
    "y": ("yellow", 3),     # #d4ac38 warm golden twinkle ray
}

AM_NEON_SIGN_ROWS = [
    "................",  # 00
    "....Mf....fe....",  # 01 steel wall/ceiling hanger brackets
    "..KKKKKKKKKKKK..",  # 02 top outline (x=2..13)
    "..KMMmmmmfffeeK.",  # 03 3/4 top metal frame thickness
    "..KmDDDDDDDDDeKS",  # 04 matte dark board top
    "..KmDYgghhggDeKS",  # 05 yellow sparkle (Y) + pink star outer glow
    "..KmDygghPhgDeKS",  # 06 pink neon star top point
    "..KmDghhPWPhgeKS",  # 07 hot neon core at star upper center
    "..KmDhPPPPPPheKS",  # 08 wide glowing pink neon star arms
    "..KmDghpkkphgeKS",  # 09 star waist
    "..KmDghPkghPkeKS",  # 10 star lower legs diverging
    "..KmDgPhggghPeKS",  # 11 crisp 5-point star lower tips
    "..KmDghgggggheKS",  # 12 lower-step pink halo bleed
    "..KmDNNNgggyYeKS",  # 13 yellow sparkle dot (Y) on right
    "..KmDNNNNNNaaeKS",  # 14 dark midnight board center
    "..KmDNNNNabbbeKS",  # 15 teal neon outer halo at bolt crown
    "..KmDNNNabCTbeKS",  # 16 sharp top-right crown of cyan lightning bolt!
    "..KmDYyabCTTbeKS",  # 17 yellow sparkle (Y) + steep diagonal upper bolt slash
    "..KmDNabCTtbaeKS",  # 18 bolt slashing sharply down-left
    "..KmDabCTTbaNeKS",  # 19 sharp left elbow jutting left at x=6!
    "..KmDabCCCCCbeKS",  # 20 razor-crisp horizontal zig-zag crossbar (x=6..10)!
    "..KmDNabbbCTbeKS",  # 21 sharp right knee at x=9..10!
    "..KmDNNabbCTbeKS",  # 22 lower bolt cutting diagonally down-left
    "..KmDNabbCTbaeKS",  # 23 bright cyan lower bolt stroke
    "..KmDNabTTbNaeKS",  # 24 tapering lightning tip
    "..KmDNabTbaNYeKS",  # 25 sharp 1px cyan lightning point (T) + yellow sparkle (Y)!
    "..KmDNaabaNNyeKS",  # 26 lower-step teal halo bleed + golden ray
    "..KmDNNNNNNNDeKS",  # 27 dark lower panel margin
    "..KfeeeeeeeeeeKS",  # 28 bottom dark steel frame bezel
    "..KKKKKKKKKKKKKS",  # 29 crisp bottom outline
    "...SSSSSSSSSSSS.",  # 30 drop shadow
    "................",  # 31
]


# =============================================================================
# 3. jp-in-am-register (16x32, 1x2, floor)
# Pachinko / Game Center Prize Counter Register (경품 카운터 계산기):
# - Black electronic POS register on top of a crystal-blue glass showcase counter:
#   - North/customer-facing glowing cyan VFD display bar (no digits),
#     3/4 black top face with white receipt roll slot, sloped keypad with
#     colorful button dots (red, yellow, green, white), and cash drawer base.
#   - Distinct dark-rimmed gleaming silver coin tray resting in front on the glass!
# - Deep 6px 3/4 tempered-glass showcase counter top with cool specular sheen,
#   gold front molding lip, lit glass prize vitrine strip, and deep crimson-red
#   lacquered front panel inlaid with crisp gold trim stripes!
# =============================================================================
AM_REGISTER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & black POS seam
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Black POS cash register housing
    "B": ("kuro", 4),       # #575a6c top-left catchlight on black register
    "b": ("kuro", 3),       # #414257 lit 3/4 top face of black register
    "d": ("kuro", 2),       # #2f2e42 mid charcoal register body
    "k": ("kuro", 1),       # #201e30 shaded right side & recessed keypad
    # Customer-facing cyan display, receipt paper & colored keycap dots
    "C": ("glass", 6),      # #c4e0e4 bright cyan VFD glow & glass highlight
    "T": ("teal", 5),       # #a4dcc0 glowing cyan display bar (no numbers)
    "t": ("teal", 3),       # #3c9888 cyan display edge / prize box inside glass
    "W": ("white", 6),      # #fcfaf4 receipt paper roll & white key dot
    "w": ("white", 4),      # #e4e0e2 shaded paper roll edge
    "P": ("red", 4),        # #d86a44 red POS button dot
    "E": ("green", 4),      # #68bc74 green POS button dot
    # Silver coin tray (은빛 동전 받침)
    "M": ("steel", 6),      # #cdd2d0 gleaming silver coin tray rim
    "m": ("steel", 5),      # #a8aeb0 bright silver tray edge
    "s": ("steel", 3),      # #646874 recessed silver coin dish hollow
    "e": ("steel", 1),      # #30303f crisp dark rim separating coin tray from glass!
    # Tempered glass showcase top & vitrine strip
    "G": ("glass", 5),      # #86b8c8 bright tempered glass top sheen
    "g": ("glass", 4),      # #5490a8 mid-light glass counter surface
    "v": ("glass", 3),      # #346a86 deep glass counter top
    "u": ("glass", 1),      # #162a4a dark interior behind showcase glass
    "Q": ("pink", 4),       # #e09aa8 tiny pink prize box inside vitrine
    # Crimson-red counter front panel & gold trim stripes
    "Y": ("yellow", 5),     # #f8eca0 bright gold trim highlight
    "y": ("yellow", 4),     # #ecd060 rich gold stripe & brass corner
    "o": ("yellow", 3),     # #d4ac38 mid gold trim bar
    "z": ("yellow", 2),     # #aa8024 shaded right gold trim
    "R": ("red", 3),        # #b84434 top-left crimson panel highlight
    "r": ("red", 2),        # #8e2a30 deep red lacquered front panel
    "a": ("red", 1),        # #641a30 rich dark crimson lacquer mid-shadow
    "x": ("maple", 1),      # #4c1428 deep burgundy-red right shadow
}

AM_REGISTER_ROWS = [
    "................",  # 00
    "....KKKKKKKK....",  # 01 customer-facing display turret top (x=4..11)
    "...KBCTTTTTtK...",  # 02 glowing cyan customer display (no numbers!)
    "...KddddddddK...",  # 03 display turret base neck
    "..KKKKKKKKKKKK..",  # 04 back outline of black POS register (x=2..13)
    "..KBBbbbbbbddK..",  # 05 3/4 flat top face of black register
    "..KbWWwbbbbddK..",  # 06 receipt roll paper peek (WWw) on 3/4 top!
    "..KBBbbbbbbddK..",  # 07 crisp front lip of register top housing
    "..KdkWYkEPkdkK..",  # 08 sloped keypad with colored button dots (W,Y,E,P)
    "..KdkWkEWkPdkK..",  # 09 second row of colored keycap dots
    ".KKKKKKKKKKKKKK.",  # 10 glass counter back rim + register drawer seam
    ".KCGKddddddkvvK.",  # 11 cool blue-teal 3/4 tempered glass top flanking drawer
    ".KGCgKKKKKKvvgK.",  # 12 glass counter top depth + register base shadow
    ".KgvveMMMMevvgK.",  # 13 crisp dark-rimmed SILVER COIN TRAY (eMMMMe) on glass!
    ".KvvgeMssmevvgK.",  # 14 concave silver coin dish (eMssme) gleaming on glass!
    ".KYYYYyyyyooozK.",  # 15 crisp 3/4 front gold molding lip of glass counter!
    ".KyuCGuvQvuutzK.",  # 16 lit glass showcase band (prizes Q, t behind glass!)
    ".KyuuGCuuuuTuzK.",  # 17 diagonal specular reflection on vitrine glass
    ".KYYYYyyyyooozK.",  # 18 upper horizontal gold stripe on front panel!
    ".KyRrrrrrraaazK.",  # 19 deep crimson-red lacquered front panel
    ".KyRryyyyyoozxzK"[0:15] + ".",  # placeholder replaced below with clean literal
]
AM_REGISTER_ROWS = [
    "................",  # 00
    "....KKKKKKKK....",  # 01 customer-facing display turret top (x=4..11)
    "...KBCTTTTTtK...",  # 02 glowing cyan customer display (no numbers!)
    "...KddddddddK...",  # 03 display turret base neck
    "..KKKKKKKKKKKK..",  # 04 back outline of black POS register (x=2..13)
    "..KBBbbbbbbddK..",  # 05 3/4 flat top face of black register
    "..KbWWwbbbbddK..",  # 06 receipt roll paper peek (WWw) on 3/4 top!
    "..KBBbbbbbbddK..",  # 07 crisp front lip of register top housing
    "..KdkWYkEPkdkK..",  # 08 sloped keypad with colored button dots (W,Y,E,P)
    "..KdkWkEWkPdkK..",  # 09 second row of colored keycap dots
    ".KKKKKKKKKKKKKK.",  # 10 glass counter back rim + register drawer seam
    ".KCGKddddddkvvK.",  # 11 cool crystal-blue 3/4 tempered glass counter top
    ".KGCgKKKKKKvvgK.",  # 12 glass counter top depth + register base shadow
    ".KgvveMMMMevvgK.",  # 13 crisp SILVER COIN TRAY (eMMMMe) resting on glass!
    ".KvvgeMssmevvgK.",  # 14 concave silver coin dish (eMssme) below register!
    ".KYYYYyyyyooozK.",  # 15 crisp 3/4 front gold molding lip of glass counter!
    ".KyuCGuvQvuutzK.",  # 16 lit glass vitrine band (prizes Q, t behind glass!)
    ".KyuuGCuuuuTuzK.",  # 17 diagonal specular reflection across vitrine glass
    ".KYYYYyyyyooozK.",  # 18 upper horizontal gold stripe on front panel!
    ".KyRrrrrrraaazK.",  # 19 deep crimson-red lacquered front panel
    ".KyRryyyyyoozxK.",  # 20 inlaid inner gold frame top stripe
    ".KyRryRrrraazxK.",  # 21 deep red lacquer inside double gold trim lines
    ".KyRryRrrraazxK.",  # 22 rich crimson sheen & right burgundy shade
    ".KyRryrrrraazxK.",  # 23 deep red lacquer front
    ".KyRryoooozzzxK.",  # 24 inlaid inner gold frame bottom stripe
    ".KyrrraaaaaaaxK.",  # 25 lower crimson-red lacquer band
    ".KyyyyoooozzzzK.",  # 26 lower horizontal gold trim bar!
    ".KKKKKKKKKKKKKKS",  # 27 counter body bottom seam
    "..KddddkkkkkkKS.",  # 28 recessed dark kickplate plinth (x=2..12)
    "..KKKKKKKKKKKKS.",  # 29 grounded base outline
    "...SSSSSSSSSSS..",  # 30 crisp bottom-right floor cast shadow
    "................",  # 31
]


# =============================================================================
# 4. jp-in-am-racing (16x48, 1x3)
# Arcade Sit-Down Racing Game Cabinet (레이싱 게임 좌석):
# - North arcade cabinet:
#   - Deep 5px 3/4 red & brushed-steel canopy hood with checkered racing trim.
#   - Recessed monitor showing blue sky + distant green hills above a grey
#     asphalt road with green grass verges and an unmistakable CENTER WHITE
#     DASHED LINE (가운데 흰 점선의 회색 길, zero text/letters!).
#   - 3/4 dashboard with glowing gauges, red ball gear shifter, round black
#     steering wheel, and silver foot pedals below.
# - South cockpit platform:
#   - Low dark-steel base platform connecting cabinet to seat.
#   - Sculpted red racing bucket seat seen from behind (outlined cleanly with
#     3/4 headrest thickness, twin harness slots, flared red shoulder bolsters).
# =============================================================================
AM_RACING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, wheel tire-black grip & slots
    "k": ("kuro", 1),       # #201e30 dark cockpit footwell & bezel
    "d": ("kuro", 2),       # #2f2e42 charcoal dashboard & base deck
    "b": ("kuro", 3),       # #414257 lit black steering wheel rim & dash plane
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Asphalt road & low metal cockpit platform
    "p": ("pavement", 3),   # #767084 lit grey road asphalt
    "a": ("asphalt", 3),    # #4c4a5a mid grey racing road / platform surface
    "u": ("asphalt", 2),    # #3a3848 road edge / platform edge
    # Brushed steel canopy, wheel spokes, pedals & platform rails
    "M": ("steel", 6),      # #cdd2d0 bright chrome/steel highlight
    "m": ("steel", 4),      # #848a92 brushed silver steel trim & pedals
    "s": ("steel", 2),      # #484a58 shaded steel side rail
    # Red canopy wings, shifter & sculpted rear-view red bucket seat
    "R": ("red", 5),        # #ee9a6a bright top-left red bucket seat highlight
    "r": ("red", 4),        # #d86a44 vivid racing red seat & hood
    "e": ("red", 3),        # #b84434 rich mid red bucket backrest
    "n": ("red", 2),        # #8e2a30 shaded right red bolster & spine contour
    "x": ("red", 1),        # #641a30 deep crimson seat underside shadow
    # Screen sky, horizon hills, road center white dash & dashboard gauges
    "W": ("white", 6),      # #fcfaf4 crisp center white dashed road line!
    "w": ("coolwhite", 4),  # #dde2e8 horizon cloud highlight
    "C": ("glass", 5),      # #86b8c8 bright horizon sky
    "B": ("blue", 5),       # #a0c0e0 upper sky highlight
    "l": ("blue", 4),       # #6c98cc vivid arcade blue sky
    "G": ("foliage", 4),    # #4b8c3c green roadside grass verge & hills
    "g": ("foliage", 2),    # #204c2c shaded green roadside grass edge
    "T": ("teal", 5),       # #a4dcc0 glowing cyan dash speedometer dot
    "Y": ("yellow", 4),     # #ecd060 amber dash gauge / platform hazard dot
    "y": ("orange", 4),     # #e8a448 warm orange tachometer gauge dot
}

AM_RACING_ROWS = [
    "................",  # 00
    "..KKKKKKKKKKKK..",  # 01 north back edge of arcade cabinet hood (x=2..13)
    ".KRRrMMmmmmrenK.",  # 02 3/4 canopy top plane (5px deep! red wings + silver roof)
    ".KRrrMmmmmmmenK.",  # 03 3/4 canopy top plane
    ".KrreMmmmmmsnnK.",  # 04 3/4 canopy top plane
    ".KrremssssssnnK.",  # 05 3/4 canopy top plane
    ".KrWrWrWrWrWnnK.",  # 06 red/white checkered front marquee lip (no letters!)
    ".KKKKKKKKKKKKKK.",  # 07 deep hood overhang shadow above recessed screen
    ".KrKBBllllllKnK.",  # 08 screen top: bright arcade blue sky!
    ".KrKBwllllCwKnK.",  # 09 sky with crisp pixel cloud puffs (w)
    ".KrKCCCCCCCCKnK.",  # 10 bright horizon sky band
    ".KrKGGGppGGGKnK.",  # 11 green horizon hills + grey road vanishing point!
    ".KrKGGpWWpGGKnK.",  # 12 grey road + CENTER WHITE DASH #1 (WW at x=7..8)!
    ".KrKGppppppgKnK.",  # 13 grey road widening (clean dark-grey gap between dashes!)
    ".KrKgppWWppgKnK.",  # 14 grey road + CENTER WHITE DASH #2 (WW at x=7..8)!
    ".KrKuppWWppuKnK.",  # 15 grey road + CENTER WHITE DASH #2 lower pixel!
    ".KrKuppppppuKnK.",  # 16 wide foreground grey asphalt road before bezel
    ".KrKKKKKKKKKKnK.",  # 17 lower monitor bezel
    ".KrrddddddddnnK.",  # 18 3/4 angled dashboard top shelf
    ".KredTYkdRydnxK.",  # 19 glowing dashboard gauges (T, Y, R, y) — zero text!
    ".KredkKbbKddnxK.",  # 20 top rim of round black steering wheel (bb) + dash!
    ".KrekKbmmbKrnxK.",  # 21 steering wheel upper ring + silver hub + red shifter (r)!
    ".KrekKmKKmKmnxK.",  # 22 wheel 3-spoke silver crossbar + chrome shifter shaft (m)
    ".KrekKbKkbKknxK.",  # 23 lower steering wheel grip ring
    ".KnskkKbbKkkxnK.",  # 24 bottom of round black steering wheel!
    "..KskkkkkkkksK..",  # 25 recessed dark footwell under dashboard
    "..KmukmkkmuumK..",  # 26 silver gas & brake pedals (m) inside dark footwell!
    "..KmuKKKKKKuuKS.",  # 27 dark separation outline behind bucket seat headrest!
    "..KYuKRRRRKduKS.",  # 28 bright 3/4 top of red bucket seat headrest (RRRR)!
    "..KmuKRrrrnKuKS.",  # 29 sculpted red headrest thickness
    "..KudKrKKrKduKS.",  # 30 twin dark racing harness slots (KK) in headrest!
    "..KdKRRreeeKuKS.",  # 31 bucket seat neck flaring into shoulder bolsters
    ".KKRRrrreeeenKK.",  # 32 wide flared red racing bucket shoulder wings!
    ".KRrrreneeennxKS",  # 33 contoured backrest shell with center spine groove
    ".KRrrreneeennxKS",  # 34 rich top-left red sheen -> deep right bolster shade
    ".KKrreneeeennKKS",  # 35 crisp lower corner of wide shoulder wings
    "..KKreennennKKS.",  # 36 bucket waist outlined cleanly against low platform!
    "..KmKreennnKmuS.",  # 37 lower red bucket shell over steel platform rail
    "..KmKrnnnnxKmuS.",  # 38 deep red lower seat pan
    "..KmKKKKKKKKmuS.",  # 39 crisp bottom outline of red bucket seat!
    "..KmudKmmKduuKS.",  # 40 sturdy silver/black steel seat pedestal mount!
    "..KmudKmsKduuKS.",  # 41 seat mounting column bolted to low platform
    "..KmudddddduuKS.",  # 42 exposed south deck of low base platform
    "..KYudaaaaauYKS.",  # 43 platform rear deck with yellow corner markers (Y)
    "..KMMmmmmmmssKS.",  # 44 crisp 3/4 silver steel rear lip of low base platform
    "..KKKKKKKKKKKKS.",  # 45 grounded platform base outline
    "...SSSSSSSSSSSS.",  # 46 floor cast shadow
    "................",  # 47
]


# =============================================================================
# 5. jp-in-am-rhythm (16x48, 1x3)
# Taiko Drum Rhythm Arcade Game (리듬 게임 — 북):
# - Chamfered festival red & gold arch hood with 5px 3/4 top plane (zero text).
# - Dark-bezel widescreen monitor showing a high-contrast dark-grey horizontal
#   note track with a bright circular judgment ring on the left and distinct
#   white-rimmed RED & BLUE circular drum notes streaming right-to-left!
# - Large 3/4 Taiko drum below screen: prominent 7px elliptical cream rawhide
#   top drumhead, plump barrel-curved vermilion-red body studded with gleaming
#   gold byou tacks, flanked by holstered wooden bachi drumsticks!
# - Sturdy timber cradle & arcade coin-box pedestal stand below.
# =============================================================================
AM_RHYTHM_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & speaker cavity
    "k": ("kuro", 1),       # #201e30 dark monitor bezel & coin-box front
    "d": ("kuro", 2),       # #2f2e42 charcoal cabinet housing & inner ring
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Dark-grey note lane & chrome coin slot
    "p": ("asphalt", 3),    # #4c4a5a crisp mid-dark grey horizontal note lane!
    "a": ("asphalt", 1),    # #2a2838 darker hollow inside left judgment ring
    "M": ("steel", 5),      # #a8aeb0 bright silver lane border & coin slot
    "s": ("steel", 2),      # #484a58 speaker grille & metal base trim
    # Festival red cabinet hood, red notes & vermilion Taiko drum barrel
    "R": ("red", 5),        # #ee9a6a bright vermilion highlight on drum & hood
    "r": ("red", 4),        # #d86a44 vivid festival red drum stave & red note!
    "e": ("red", 3),        # #b84434 rich mid red drum body
    "n": ("red", 2),        # #8e2a30 shaded right drum stave
    "x": ("red", 1),        # #641a30 deep crimson drum shadow & tack band
    # Gold tacks (금 징), gold arch trim & screen festival border
    "Y": ("yellow", 5),     # #f8eca0 gleaming gold byou tack & judgment ring!
    "y": ("yellow", 4),     # #ecd060 rich gold trim & tack
    "o": ("yellow", 2),     # #aa8024 shaded right gold trim
    "O": ("orange", 4),     # #e8a448 warm festival upper screen backdrop
    # Cream rawhide drumhead (크림색 가죽 윗면) & white note rims
    "W": ("white", 6),      # #fcfaf4 crisp white note rim & hood stripe
    "C": ("cream", 6),      # #faf3dc bright sunlit cream leather drumhead
    "c": ("cream", 5),      # #f2e8c4 smooth cream rawhide top face
    "v": ("cream", 4),      # #e4d6a8 center drumhead skin tone
    "q": ("cream", 3),      # #cdbd92 lower-right drumhead curve & rim seam
    # Blue drum note & festival teal wave accent
    "B": ("blue", 5),       # #a0c0e0 bright blue note highlight!
    "l": ("blue", 3),       # #2c4c90 rich blue circular drum note!
    "T": ("teal", 4),       # #6cbca0 vibrant cyan-blue note core / lower wave
    # Wooden bachi drumsticks & heavy timber drum cradle stand
    "H": ("cedar", 5),      # #d2ac78 wooden bachi drumstick & lit cradle leg
    "h": ("cedar", 3),      # #9a7048 mid warm wood drum stand
    "w": ("wood", 2),       # #4a2e2c shaded timber cradle leg
}

AM_RHYTHM_ROWS = [
    "................",  # 00
    "...KKKKKKKKKK...",  # 01 chamfered festival arch crown (x=3..12)
    "..KYYRRWWrrryK..",  # 02 3/4 festival hood top face (row 1/5)
    ".KYYRrrWWrreenK.",  # 03 3/4 festival hood top face (row 2/5, flared eaves!)
    ".KYrreeWWeennxK.",  # 04 3/4 festival hood top face (row 3/5)
    ".KyreeeeeeennxK.",  # 05 3/4 festival hood top face (row 4/5)
    ".KYYYYyyyyooooK.",  # 06 gleaming gold front arch molding lip (row 5/5)!
    "..KKKKKKKKKKKK..",  # 07 deep hood overhang shadow above recessed screen
    "..KkOOOOOOOOok..",  # 08 warm festival upper screen backdrop (zero text!)
    "..KkMMMMMMMMsk..",  # 09 crisp top border of horizontal note track
    "..Kkpppppppppk..",  # 10 grey note track upper lane margin
    "..KkYYpWWppWWk..",  # 11 left judgment ring (YY) + white-rimmed note tops!
    "..KkYaYrrpWTlk..",  # 12 hollow ring (YaY) + RED circle (rr) + BLUE circle (Tl)!
    "..KkYYpWWppWWk..",  # 13 ring bottom + crisp round white-rimmed note bottoms!
    "..Kkpppppppppk..",  # 14 grey note track lower lane margin
    "..KkMMMMMMMMsk..",  # 15 crisp bottom border of note track
    "..KkTTTTTTTTsk..",  # 16 festival teal wave lower screen strip
    "..KKKKKKKKKKKK..",  # 17 lower monitor bezel
    "..KksKsKKsKskK..",  # 18 recessed stereo speaker grilles below screen
    "...KddddddddK...",  # 19 recessed cabinet neck behind Taiko drum
    "....KKKKKKKK....",  # 20 back rim of tilted 3/4 Taiko drumhead (x=4..11)
    "..KKCCCcccqqKK..",  # 21 upper curve of elliptical cream rawhide drumhead!
    ".KCCccccvvvqqqK.",  # 22 wide sunlit cream leather drumhead (7px tall ellipse!)
    "KHCcccvvvvvvqqHK",  # 23 holstered wooden bachi sticks (H) + cream drumhead!
    "KHcccvvvvvqqqqHK",  # 24 smooth cream leather top face with center strike tone
    "KHcqqqqqqqqqqqHK",  # 25 lower front curve of cream rawhide drumhead
    "KHKxYxYxYxYxYKHK",  # 26 upper drum collar studded with gleaming gold tacks (Y)!
    "KsKRrrreeeennKsK",  # 27 bachi holster cups (s) + plump red barrel drum body!
    "..KRrrreYeennK..",  # 28 barrel-curved vermilion wood staves + gold side ring (Y)
    "..KRrreYkyennK..",  # 29 central black/gold iron drum ring handle (Yky)!
    "..KrreeeYeennK..",  # 30 rich red wooden barrel staves with cylindrical shading
    "..KrreeeeeennK..",  # 31 lower curved red drum body
    "..KxxYxYxYxYxK..",  # 32 lower drum collar studded with gleaming gold tacks (Y)!
    "...KKKKKKKKKK...",  # 33 crisp curved bottom seam of Taiko drum
    "..KHhddddddhwK..",  # 34 heavy timber cradle arms (Hh / hw) supporting the drum!
    "..KHhdKMMKdhwKS.",  # 35 wooden stand legs + chrome coin-mech bezel (MM)
    "..KHhdkMrkdhwKS.",  # 36 coin slot + glowing red coin-return dot (r)!
    "..KHhdkkkkdhwKS.",  # 37 dark steel coin box recessed between timber legs
    "..KHhhddddhhwKS.",  # 38 timber cradle cross-brace
    "..KhhwrrrrwhwKS.",  # 39 festive red lower cabinet panel between wooden legs
    "..KhwreeeenwwKS.",  # 40 red lower panel with top-left highlight & right shade
    "..KhwreeeenwwKS.",  # 41 sturdy lower stand body
    "..KhwxnnnnxwwKS.",  # 42 lower bevel of stand panel
    "..KssssssssssKS.",  # 43 steel base kickplate molding
    "..KKKKKKKKKKKKS.",  # 44 grounded arcade base outline
    "...SSSSSSSSSSSS.",  # 45 crisp bottom-right floor cast shadow
    "................",  # 46
    "................",  # 47
]


# =============================================================================
# 6. jp-in-as-desk-dusty-n (16x16, 1x1)
# Dusty Abandoned Student Desk & Chair, North-Facing (먼지 쌓인 학생 책상·의자 북향):
# - Centered 14px-wide north student desk (x=1..14, y=1..10):
#   - 4px flat horizontal cream laminate top (y=2..5) + 1px front lip (y=6) =
#     5px 3/4 desktop slab (ready for items to be placed on top!), thickly
#     dusted with grey dust mounds and a dark diagonal crack.
#   - Dark steel under-desk book cubby & rusted tubular steel legs at x=2, 13.
# - Centered 8px-wide student chair tucked in facing north (x=4..11, y=8..14):
#   - Dusty wood seat peek, curved plywood backrest slat with rusted steel
#     back-posts, and two rusted iron rear legs with open floor space & shadow.
# =============================================================================
AS_DESK_DUSTY_N_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & rubber leg tips
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Cracked, dust-covered cream laminate desktop
    "C": ("cream", 5),      # #f2e8c4 sunlit cream desktop corner
    "c": ("cream", 4),      # #e4d6a8 aged cream laminate top
    "v": ("cream", 3),      # #cdbd92 yellowed cream midtone
    "q": ("cream", 2),      # #ab9a78 desktop front thickness lip
    "D": ("concrete", 4),   # #b0aaa6 thick pale grey settled dust patch
    "d": ("stone", 3),      # #928484 dusty film on desktop & chair rim
    "x": ("wood", 1),       # #33202a dark crack across desktop laminate!
    # Under-desk book box & rusted tubular steel legs
    "s": ("steel", 3),      # #646874 dull grey steel tube leg
    "m": ("steel", 1),      # #30303f dark recessed under-desk book shelf
    "R": ("floorwood", 2),  # #804818 orange-brown rust corrosion on steel leg!
    "r": ("brick", 2),      # #6b2c2b deep flaky rust on iron frame
    # Weathered plywood chair seat & north-facing backrest (seen from behind)
    "W": ("cedar", 4),      # #b88e5c dusty top rim of wooden backrest
    "w": ("cedar", 3),      # #9a7048 weathered brown plywood backrest
    "u": ("wood", 3),       # #633f2e shaded backrest & tucked seat peek
    "n": ("wood", 2),       # #4a2e2c dark wood grain & under-seat shadow
}

AS_DESK_DUSTY_N_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKKKKK.",  # 01 centered north edge of student desktop (x=1..14)
    ".KCCcDDDcvxvvvK.",  # 02 flat dusty cream desktop (1/4) + dust + crack (x)
    ".KCcDDDDccvxddK.",  # 03 flat dusty cream desktop (2/4) + thick dust mound
    ".KcccvvvvcvdxdK.",  # 04 flat dusty cream desktop (3/4) + diagonal crack
    ".KcvvvvvvvddddK.",  # 05 flat dusty cream desktop (4/4)
    ".KqqqqqqqqqdddK.",  # 06 1px front laminate lip (5px deep 3/4 desktop!)
    "..KsKmmmmmmmKrK.",  # 07 under-desk metal book box (m) + tubular steel legs
    "..KRKuuuuuuuKRK.",  # 08 rusted desk legs (x=2,13) + chair wood seat (x=4..11)
    "..KrKWdWWWddKrKS",  # 09 desk legs + dusty top rim of chair backrest!
    "..KKKwrwwwruKKKS",  # 10 desk rubber feet + backrest with rusty frame posts (r)!
    "....KwwuuuunKS..",  # 11 lower edge of north-facing plywood chair backrest
    "....KrKKKKKrKS..",  # 12 chair frame underside + two rusted rear legs (x=4, 11)
    "....KRS...SrKS..",  # 13 open floor space between rusted rear chair legs!
    "....KKS...SKKS..",  # 14 chair rubber feet + grounded bottom-right shadow
    "................",  # 15
]


# =============================================================================
# 7. jp-in-as-leaves (16x16, 1x1)
# Wind-Blown Dried Autumn Leaves & Twig (낙엽):
# - Walkable transparent floor scatter (zero heavy black bounding outline!):
#   5 crisp curled dried leaves (orange, golden yellow, russet, earth-ochre)
#   and a continuous forked dry twig blown across the floor, each accented with
#   soft 1px dark-earth bottom-right contact shadow.
# =============================================================================
AS_LEAVES_LEGEND: dict[str, tuple[str, int]] = {
    "s": ("soil", 0),       # #2a1a24 soft 1px floor contact shadow (no black box!)
    "w": ("wood", 1),       # #33202a dark dry twig bark underside
    "t": ("wood", 3),       # #633f2e mid dry twig wood
    "T": ("wood", 5),       # #9b6f44 lit dry snapped twig highlight
    # Dried orange & russet leaves
    "O": ("orange", 4),     # #e8a448 sunlit curled orange leaf edge
    "o": ("orange", 3),     # #d07a2c dried autumn orange leaf blade
    "a": ("orange", 2),     # #a85420 deep burnt orange leaf vein
    "R": ("rooftile", 4),   # #c67832 warm russet-amber leaf
    "r": ("rooftile", 2),   # #7a3440 dried reddish-brown maple leaf shadow
    # Golden-yellow & earth-brown withered leaves
    "Y": ("yellow", 4),     # #ecd060 bright dried golden ginkgo leaf
    "y": ("yellow", 3),     # #d4ac38 ochre-yellow leaf blade
    "H": ("straw", 4),      # #cabe7c pale withered straw-tan leaf edge
    "h": ("straw", 2),      # #857644 muted khaki-earth dried leaf
    "e": ("soil", 2),       # #604034 dark earth-brown curled leaf base
}

AS_LEAVES_ROWS = [
    "................",  # 00
    "...OO...........",  # 01 curled tip of upper-left dried orange leaf
    "..OOoa....YYy...",  # 02 orange leaf blade + upper-right golden ginkgo fan leaf
    "..oars.....yys..",  # 03 leaf vein & soft contact shadow
    "...ss.......s...",  # 04 subtle contact shadow on floorboards
    "........tT......",  # 05 upper fork #1 of snapped dry twig
    "......tTTtws....",  # 06 continuous forked dry twig lying diagonally!
    ".....tTwsRR.....",  # 07 twig branch crossing beside russet-brown maple leaf
    "....tws.RRoos...",  # 08 russet-orange overlapping maple leaf in center
    "...tws..oorrs...",  # 09 twig lower tip + autumn leaf mid-shadow
    "..HHh....rss....",  # 10 lower-left withered straw-ochre leaf + center leaf tip
    ".HHhes....OOY...",  # 11 earth-ochre leaf (left) + curled orange-gold leaf (right)
    "..ees....OOyas..",  # 12 curled dry leaf blades
    "..........aars..",  # 13 pointed maple leaf tip & contact shadow
    "...........ss...",  # 14 soft bottom-right contact shadow
    "................",  # 15
]


# =============================================================================
# 8. jp-in-as-item-key-hook (16x32, 1x2, hang)
# Dusty Faculty-Room Wooden Key Hook Board (열쇠 고리판):
# - Mounted wooden key board with 2px dust-coated 3/4 top ledge & walnut frame.
# - Exactly SIX individual metal J-hooks arranged cleanly in 2 rows of 3
#   (x=4, 8, 11) against warm dusty wood grain (no cluttered paper strips!).
# - FIVE hooks (#1, #2, #3 top row; #4 left & #6 right bottom row) are visibly
#   EMPTY with subtle dust-free dark wood ghost marks underneath.
# - ONE hook (#5, bottom-center x=8) holds a gleaming notched BRASS KEY paired
#   with a dangling bright RED KEY TAG (zero text), framed cleanly against dark
#   wood on all sides!
# =============================================================================
AS_KEY_HOOK_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & J-hook shadow
    "S": ("asphalt", 0),    # #1c1a2c wall drop shadow
    # Dust buildup on top ledge & corners
    "D": ("concrete", 4),   # #b0aaa6 pale grey settled dust on top ledge
    "d": ("stone", 3),      # #928484 thinner dust film on upper wood
    # Aged walnut / cedar wooden board
    "W": ("cedar", 4),      # #b88e5c lit left wood frame molding
    "w": ("cedar", 3),      # #9a7048 warm wooden backboard midtone
    "u": ("wood", 3),       # #633f2e aged wood grain & ghost mark under empty hooks
    "n": ("wood", 2),       # #4a2e2c shaded right/bottom frame molding
    "x": ("darkwood", 1),   # #22141c deep inner frame crease
    # Metal hooks, gleaming brass clue key & bright red key tag
    "M": ("steel", 5),      # #a8aeb0 metal J-hook tip glint
    "m": ("steel", 2),      # #484a58 iron J-hook screw base
    "Y": ("yellow", 5),     # #f8eca0 bright gleaming brass key highlight!
    "y": ("yellow", 3),     # #d4ac38 brass key shaft & mounting ring
    "o": ("yellow", 1),     # #7a5420 tarnished brass shadow
    "R": ("red", 5),        # #ee9a6a bright red key-tag highlight
    "r": ("red", 4),        # #d86a44 vivid red plastic key tag!
    "a": ("red", 2),        # #8e2a30 shaded red tag edge
    "G": ("white", 5),      # #f2eeea tiny key-ring eyelet dot on red tag
}

AS_KEY_HOOK_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "...yo......yo...",  # 04 two tarnished brass wall-mounting rings (x=3..4, 11..12)
    ".KKKKKKKKKKKKK..",  # 05 top back edge of wooden key board (x=1..13)
    ".KDDDDDDDDddddK.",  # 06 thick layer of pale dust settled along 3/4 top ledge!
    ".KWWwwwwwwwwnnKS",  # 07 upper molded wood frame lip
    ".KWxdddwwdddxnKS",  # 08 dusty recessed backboard top corners
    ".KWw.m..m..mwnKS",  # 09 Row 1 hook bases (#1 at x=5, #2 at x=8, #3 at x=11)
    ".KWw.M..M..MwnKS",  # 10 Row 1 curved J-hook tips — ALL 3 EMPTY!
    ".KWw.K..K..KwnKS",  # 11 crisp 1px hook drop shadows
    ".KWwuwwuwwuwwnKS",  # 12 faint dust-free wood ghost marks under empty hooks
    ".KWwuuuuuuuuwnKS",  # 13 horizontal walnut wood plank seam
    ".KWwwwwwwwwwwnKS",  # 14 clean warm wood backboard space
    ".KWw.m..m..mwnKS",  # 15 Row 2 hook bases (#4 at x=5, #5 at x=8, #6 at x=11)
    ".KWw.M..Y..MwnKS",  # 16 Hooks #4 & #6 EMPTY; Hook #5 (x=8) holds brass ring (Y)!
    ".KWw.K.GRYyKwnKS",  # 17 RED TAG (GR at x=7..8) + BRASS KEY BOW (Yy at x=9..10)!
    ".KWwuwwrraYywnKS",  # 18 vivid red key tag (rra) + brass key ring framed by wood!
    ".KWwwwwrraYwwnKS",  # 19 red plastic tag body (no text!) + gleaming brass shaft!
    ".KWwwwwraaYYwnKS",  # 20 red tag lower corner + brass key bit tooth #1 (YY)!
    ".KWwwwwwaaYwwnKS",  # 21 red tag shadow + slender brass key stem
    ".KWwwwwwwwYYonKS",  # 22 notched brass key teeth (YYo) standing out on dark wood!
    ".KWwwwwwwwwownKS",  # 23 key tip shadow on wood board
    ".KWxuuuuuuuuxnKS",  # 24 lower inner wood frame crease
    ".KwnnnnnnnnnnnKS",  # 25 shaded bottom wood molding
    ".KKKKKKKKKKKKKKS",  # 26 crisp bottom board outline
    "..SSSSSSSSSSSSS.",  # 27 wall drop shadow
    "................",  # 28
    "................",  # 29
    "................",  # 30
    "................",  # 31
]


# =============================================================================
# 9. jp-in-as-locker-open (16x32, 1x2, wall)
# Rusted Grey Steel School Locker with Open Door (문 열린 녹슨 사물함):
# - Strict Class A 3/4 steel locker body (x=1..11, y=1..28) with a 5px deep
#   parallel top face (y=2..6) dusted & rust-spotted on the corner.
# - Wide-open dark gloomy interior (x=3..9, y=7..27) revealing ONE dusty metal
#   upper shelf (y=12..13, covered in grey dust only) and empty dark cavity.
# - Swung-open grey steel door leaf projecting SOUTH-FORWARD (x=10..14,
#   stepping diagonally down from y=6 at hinge x=10..11 to y=7 at outer edge
#   x=12..14, and bottom stepping from y=29 to y=30!), featuring 3 horizontal
#   ventilation louver slits, orange-brown rust streaks weeping down below the
#   vents, recessed chrome latch, and angled floor cast shadow!
# =============================================================================
AS_LOCKER_OPEN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, deep dark cavity & louver slits
    "k": ("kuro", 1),       # #201e30 gloomy inner locker shadow
    "a": ("asphalt", 1),    # #2a2838 inner side-wall depth inside dark cavity
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Painted grey steel locker body & swung-open door
    "M": ("steel", 5),      # #a8aeb0 bright steel catchlight (top lip, louvers, latch)
    "m": ("steel", 4),      # #848a92 lit 3/4 steel top & left frame post
    "s": ("steel", 3),      # #646874 mid grey painted steel door & body
    "g": ("steel", 2),      # #484a58 shaded steel frame & shelf edge
    "e": ("steel", 1),      # #30303f dark steel inner hinge bevel & plinth
    # Settled grey dust on top & on the single interior shelf
    "D": ("concrete", 4),   # #b0aaa6 thick pale dust on top & inner shelf
    "d": ("stone", 3),      # #928484 dusty grey film on shelf & locker bottom
    # Rust corrosion & rust-water streaks dripping below ventilation louvers!
    "R": ("floorwood", 3),  # #a4662c bright orange-ochre rust streak
    "r": ("floorwood", 2),  # #804818 rich brown-orange weeping rust water
    "b": ("brick", 2),      # #6b2c2b dark reddish-iron rust stain
    "x": ("darkwood", 2),   # #331e22 dried dark rust stain tail
}

AS_LOCKER_OPEN_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKK....",  # 01 north back edge of 1.8m steel locker (x=1..11)
    ".KMMmmDDmmssK...",  # 02 -> keep cabinet strictly orthogonal x=1..11!
]
AS_LOCKER_OPEN_ROWS = [
    "................",  # 00
    ".KKKKKKKKKKK....",  # 01 orthogonal north back edge of steel locker (x=1..11)
    ".KMMmmDDmmsK....",  # 02 3/4 parallel top face (row 1/4) + dust patch (DD)
    ".KMmmmDDDmrK....",  # 03 3/4 parallel top face (row 2/4) + dust & rust spot
    ".KmmmmsssrRK....",  # 04 3/4 parallel top face (row 3/4) + corner rust!
    ".KssssssggbK....",  # 05 3/4 parallel top face (row 4/4)
    ".KMMmmmmssgKKK..",  # 06 1px front steel lintel + open door hinge top step!
    ".KmKkkkkkkKMMmK.",  # 07 dark open cavity + forward-angled open door top lip!
    ".KmKakkkaaKsssK.",  # 08 gloomy upper interior + open door upper face (x=10..14)
    ".KmKakkkkaKsMMK.",  # 09 dark interior + lit steel hood above louver #1
    ".KmKakkkkaKsKKK.",  # 10 louver slit #1 (KK) on swung-open door!
    ".KmKakkkkaKsMMK.",  # 11 lit steel hood above louver #2
    ".KmKdDDDddKsKKK.",  # 12 SINGLE DUSTY SHELF inside (dDDDdd) + louver slit #2!
    ".KmKggggggKsMMK.",  # 13 metal shelf front lip + lit hood above louver #3
    ".KmKakkkaaKsKKK.",  # 14 dark lower cavity + louver slit #3!
    ".KmKakkmkaKsRrK.",  # 15 empty inner hook (m) + RUST WATER dripping below vents!
    ".KmKakkkkaKsrRK.",  # 16 weeping orange-brown rust streaks (rR) down door face!
    ".KmKakkkkaKsbRK.",  # 17 rust streaks flowing down painted grey steel
    ".KmKakkkkaKMrbK.",  # 18 chrome door latch (M at x=11) + rust drip (rb)!
    ".KmKakkkkaKksxK.",  # 19 recessed latch pocket (k) + dried rust trail (x)
    ".KmKkkkkkkKssxK.",  # 20 deep dark empty locker cavity + rust tail
    ".KmKkkkkkkKssgK.",  # 21 tall steel locker interior & open door panel
    ".KmKkkkkkkKssgK.",  # 22
    ".KmKkkkkkkKsKKK.",  # 23 lower vent slit on open door
    ".KmKkkkkkkKsrbK.",  # 24 rust corrosion weeping under lower vent!
    ".KmKkkkkkkKsgbK.",  # 25 lower rust stain on door corner
    ".KrKdddddrKssgK.",  # 26 rusted left post + dusty/rusty locker floor (dddddr)!
    ".KbKggggggKssgKS",  # 27 cabinet bottom sill + open door extending further south!
    ".KKKKKKKKKKssgKS",  # 28 cabinet base grounded at y=28 while open door projects!
    "..SSSSSSSSKKggKS",  # 29 cabinet shadow + stepped bottom hinge of open door!
    "...........KKKK.",  # 30 outer tip of swung-open door projecting 2px south!
    "...........SSSS.",  # 31 angled floor shadow cast by the open door!
]


# =============================================================================
# 10. jp-in-as-vines (16x32, 1x2)
# Hanging Wall Ivy Vines (늘어진 담쟁이덩굴 — 벽):
# - Organic irregular top silhouette spilling through a broken window onto a wall.
# - Dense multi-layered upper ivy canopy (y=1..12) with 2-4px heart/3-lobed leaf
#   clusters (top-left sun-kissed greens, aged olive-moss leaves, lush mid-greens,
#   deep under-leaf crevices & creeping woody stems).
# - Thins asymmetrically down the wall (y=13..30) into 3 organic hanging vine
#   runners of unequal lengths and curling tendrils with 1px wall relief shadows.
# =============================================================================
AS_VINES_LEGEND: dict[str, tuple[str, int]] = {
    "k": ("foliage", 0),    # #0e2024 deepest under-leaf pocket & wall relief shadow
    "d": ("foliage", 1),    # #163428 deep forest leaf shadow
    "f": ("foliage", 2),    # #204c2c shaded ivy leaf & green stem
    "g": ("foliage", 3),    # #2f6a36 rich mid-green ivy blade
    "G": ("foliage", 4),    # #4b8c3c vibrant green ivy cluster
    "L": ("foliage", 5),    # #73b83e sunlit upper-left ivy leaf
    "H": ("foliage", 6),    # #a4d468 bright sun-kissed leaf tip highlight
    # Aged olive-moss leaves & woody creeping stems for abandoned-school realism
    "M": ("moss", 4),       # #98a85e pale olive-yellow aged ivy leaf
    "m": ("moss", 2),       # #566432 muted mossy olive leaf
    "w": ("wood", 2),       # #4a2e2c creeping woody vine stem
    "W": ("wood", 4),       # #7e5536 sunlit woody vine branch
}

AS_VINES_ROWS = [
    "...HLg...MMg....",  # 00 organic ragged top ivy crown (not flat-cut!)
    ".dHLGGw.dMmGGd..",  # 01 dense sun-kissed leaf clusters spilling over window sill
    ".HLGGfdWLLGmmGk.",  # 02 woody stem (W) weaving through lush & olive ivy
    "dLGGfkgGGfkdHLgk",  # 03 deep under-canopy pockets (k, d) separating clusters!
    "kGGfkwfdMMGLLGfk",  # 04 multi-layered 3x3 heart-shaped ivy leaf clusters
    ".HLGGfdkgMmGgfdk",  # 05 sunlit left cluster + aged olive center leaf (Mm)
    ".kGGfkwGgfdkHLGk",  # 06 rich canopy volume & bottom-right leaf relief
    "..dfkHLGGfkdGGfk",  # 07 lower tier of dense upper foliage mass
    "..wGdLGGfkwgGfk.",  # 08 woody runner splitting beneath dense canopy
    "..LLgfdfk.HLGdk.",  # 09 foliage beginning to separate into asymmetrical strands
    "..gGfk.wk..gGf..",  # 10 three main vine stems emerging (x=3, x=7..8, x=12)
    "...fw..wLG..fw..",  # 11 middle stem sprouting a bright side leaf (LG)
    "..HLg..kGGk..HL.",  # 12 irregular leaf clusters along hanging runners
    "..gGfk..wf...gfk",  # 13 1px wall relief shadows (k) behind each leaf!
    "...df....w....w.",  # 14 slender creeping woody stems
    "...w...MMgd..Lf.",  # 15 olive leaf cluster on center runner + small right leaf
    "..LGd..mGfk..gfk",  # 16 crisp mid-wall ivy leaves
    "..gfk...wf....k.",  # 17 right runner ending naturally at y=17!
    "...w....fd......",  # 18 asymmetric stem gap on center vine
    "..HLg....w......",  # 19 bright leaf cluster lower on left vine
    "..gGfk..HLg.....",  # 20 staggered leaf cluster on center vine
    "...wf...gGfk....",  # 21 natural staggered cadence (no ladder rungs!)
    "...fw....wf.....",  # 22 winding woody-green runners
    "..Lf......w.....",  # 23 small leaf near tip of left runner
    "..gfk....MLg....",  # 24 olive-green young sprout on longest center strand
    "...f.....gGfk...",  # 25 left strand tapering to delicate tendril
    "...k......wf....",  # 26 left strand finishes cleanly at y=26
    "..........f.....",  # 27 single slender vine stem meandering down
    ".........HL.....",  # 28 final tiny young sprout near tip
    ".........gfk....",  # 29 sprout shadow
    "..........k.....",  # 30 delicate curling tendril tip at y=30
    "................",  # 31
]


SPRITES = [
    ("jp-hokora-jizo", (32, 32), HOKORA_JIZO_ROWS, HOKORA_JIZO_LEGEND),
    ("jp-in-am-neon-sign", (16, 32), AM_NEON_SIGN_ROWS, AM_NEON_SIGN_LEGEND),
    ("jp-in-am-register", (16, 32), AM_REGISTER_ROWS, AM_REGISTER_LEGEND),
    ("jp-in-am-racing", (16, 48), AM_RACING_ROWS, AM_RACING_LEGEND),
    ("jp-in-am-rhythm", (16, 48), AM_RHYTHM_ROWS, AM_RHYTHM_LEGEND),
    ("jp-in-as-desk-dusty-n", (16, 16), AS_DESK_DUSTY_N_ROWS, AS_DESK_DUSTY_N_LEGEND),
    ("jp-in-as-leaves", (16, 16), AS_LEAVES_ROWS, AS_LEAVES_LEGEND),
    ("jp-in-as-item-key-hook", (16, 32), AS_KEY_HOOK_ROWS, AS_KEY_HOOK_LEGEND),
    ("jp-in-as-locker-open", (16, 32), AS_LOCKER_OPEN_ROWS, AS_LOCKER_OPEN_LEGEND),
    ("jp-in-as-vines", (16, 32), AS_VINES_ROWS, AS_VINES_LEGEND),
]


def main() -> None:
    ramps = load_ramps()
    spec = json.loads(BATCH_SPEC_PATH.read_text(encoding="utf-8"))
    spec_map = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in spec["items"]}

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generated_ids: set[str] = set()

    for sid, size, rows, legend in SPRITES:
        if sid not in spec_map:
            raise KeyError(f"{sid} not found in {BATCH_SPEC_PATH.name}")
        if spec_map[sid] != size:
            raise ValueError(f"{sid}: spec expects {spec_map[sid]}, script has {size}")
        img = render_grid(rows, legend, ramps, size, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, "PNG")
        generated_ids.add(sid)
        print(f"Saved {out_path.relative_to(REPO_ROOT)} ({size[0]}x{size[1]})")

    missing = set(spec_map.keys()) - generated_ids
    if missing:
        raise RuntimeError(f"Missing items from batch spec: {sorted(missing)}")
    print(f"Generated all {len(generated_ids)}/{len(spec_map)} sprites into {OUT_DIR.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
