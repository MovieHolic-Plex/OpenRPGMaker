#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator: jp_city-b09 (10 items)
Pipeline: object-gen-v2 (Carbon Medium)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every single sprite is hand-authored via explicit pixel grids (zero box34/framed_rect templates),
following Form-Class Physical-Depth 3/4 orthographic perspective, top-left specular lighting,
hospital/hotel/kitchen/karaoke material authenticity, seamless tiling where specified, and grounded shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = (HERE / "../../../../..").resolve()
SPEC_PATH = HERE / "jp_city-b09.json"
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b09_out"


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
# 1. jp-in-hs-vitals-monitor (16x48, w=1, h=3, block=[[0,2]])
# Wheeled hospital patient vitals monitor stand:
# - Deep 5px 3/4 white monitor top plane (y=5..9) with cyan/green alarm beacon & 1px front lip,
#   followed by a crisp shaded front bezel step (y=10) for unmistakable 3/4 box volume
# - Recessed dark medical screen (y=11..19) with green ECG QRS spike wave,
#   sky-blue SpO2 pleth curve, and yellow/sky/green color blocks (zero digits)
# - Lower bezel softkeys + rotary trim knob, coiled grey sensor cable on right
# - Slender chrome pole with mid-pole wire cuff basket (rolled navy BP cuff)
# - Clean 5-star caster wheel spider base in 3/4 perspective on tile (0,2)
# =============================================================================
VITALS_MONITOR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline & deep screen background
    "k": ("kuro", 1),       # #201e30 dark screen inner shadow / caster wheel tire
    "z": ("kuro", 2),       # #2f2e42 subtle caster wheel hub
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Clinical white & coolwhite monitor housing
    "W": ("white", 6),      # #fcfaf4 bright top-left specular bevel lip
    "w": ("coolwhite", 5),  # #eef2f2 lit 3/4 top housing plane
    "c": ("coolwhite", 4),  # #dde2e8 mid-light top housing plane
    "u": ("coolwhite", 3),  # #c4cad6 front bezel left/mid
    "v": ("coolwhite", 2),  # #a4acbe front upper step & right bezel shade
    "q": ("coolwhite", 1),  # #8088a0 deep lower housing chin
    # Brushed steel pole, wire basket, coiled cable & 5-star base
    "M": ("steel", 6),      # #cdd2d0 bright chrome pole / knob / leg highlight
    "s": ("steel", 5),      # #a8aeb0 lit steel leg / basket wire
    "g": ("steel", 4),      # #848a92 mid steel cable / pole shade
    "d": ("steel", 3),      # #646874 shaded leg / cable loop
    "t": ("steel", 2),      # #484a58 inner leg underside / collar
    "m": ("steel", 1),      # #30303f dark metal joint
    # Multi-channel vital waveforms & color blocks (NO digits)
    "E": ("green", 5),      # #a0dca0 peak ECG spike & alarm beacon highlight
    "G": ("green", 4),      # #68bc74 bright green ECG wave & block
    "e": ("green", 2),      # #247048 dim ECG baseline trail
    "C": ("glass", 6),      # #c4e0e4 bright sky-cyan SpO2 wave peak
    "B": ("glass", 5),      # #86b8c8 sky-blue SpO2 pleth block
    "b": ("glass", 3),      # #346a86 dim cyan baseline
    "Y": ("yellow", 5),     # #f8eca0 bright yellow vital block highlight
    "y": ("yellow", 4),     # #ecd060 warm yellow vital block
    "n": ("orange", 4),     # #e8a448 amber status indicator
    # Rolled navy blood-pressure cuff inside mid-pole utility basket
    "N": ("navy", 4),       # #5a68a8 lit BP cuff fabric
    "p": ("navy", 2),       # #262e6c shaded BP cuff fold
}

VITALS_MONITOR_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    ".....KKKKKK.....",  # 03 top alarm lamp bar outline
    "...KKKEGGBKKK...",  # 04 glowing green/sky top alarm beacon
    "..KWWWwwwwwwcK..",  # 05 3/4 monitor top face back row
    "..KWwwwwwwwwcK..",  # 06 3/4 monitor top face
    "..KWwwwwwwwccK..",  # 07 3/4 monitor top face
    "..KWccccccccuK..",  # 08 3/4 monitor top face front taper
    "..KWWWWWWWWWuK..",  # 09 1px bright front bevel lip!
    "..KvvvvvvvvvqK..",  # 10 crisp 1px front overhang shadow step!
    "..KuKKKKKKKKqK..",  # 11 recessed dark screen top border
    "..KuKKKEKKKGKqK.",  # 12 ECG QRS peak + green block (no digits)
    "..KuKeeGGeKGGKqK",  # 13 ECG green trace + green color block
    "..KuKKKkKKKkkKdK",  # 14 channel gap + side sensor cable clip
    "..KuKKCCKKBBKqdK",  # 15 SpO2 sky wave crest + sky block
    "..KuKbKKbbBBKq.K",  # 16 SpO2 sky trough + sky block + open cable loop
    "..KuKKKKKKKkKqgK",  # 17 channel gap + coiled sensor cable
    "..KuKKyyKKYYKqdK",  # 18 yellow/amber block trace (no digits)
    "..KuKKGKBKnyKqK.",  # 19 bottom status dots + sensor cable tuck
    "..KuGuBuuucMqK..",  # 20 softkey buttons + chrome rotary trim knob
    "..KvvvvvvvvqqK..",  # 21 lower monitor chin
    "...KKKKKKKKKK...",  # 22 bottom monitor housing outline
    "......KtdK......",  # 23 neck swivel mount
    "......KMsK......",  # 24 upper chrome stand pole
    "....KKKKKKKK....",  # 25 utility wire basket top rim
    "...KsNNNNpMsK...",  # 26 rolled navy BP cuff in wire basket
    "...KsNppNpggK...",  # 27 basket grid + cuff + coiled tube
    "...KdsgMgsgdK...",  # 28 wire basket bottom mesh
    "....KKKKKKKK....",  # 29 basket lower outline
    "......KMsK......",  # 30 chrome stand pole
    "......KMsK......",  # 31 chrome stand pole
    "......KMsK......",  # 32 chrome stand pole (enters tile (0,2))
    "......KdtK......",  # 33 height-adjustment locking collar
    "......KMgK......",  # 34 lower stand column
    "......KMgK......",  # 35 lower stand column
    "......KMgK......",  # 36 lower stand column
    "......KgdK......",  # 37 base hub collar
    "...KKKsMgsKKK...",  # 38 clean 5-star base hub & back-left/back-right arms
    "..KMMsmMgtdsgdK.",  # 39 radial 3/4 spider arms spreading cleanly
    ".KkzK.sMgd.KzkK.",  # 40 back-left & back-right caster wheels (#1, #2)
    ".KKSKMsWMgsdKSK.",  # 41 front-left, center-front & front-right spider arms
    "..SSKdtKMgtdgKS.",  # 42 3 front prong tips + grounded shadow
    "..KkzK.KtkK.KzkK",  # 43 front-left & front-right caster wheels (#3, #4)
    "..KKKK.KkzK.KKKS",  # 44 center-front 5th caster wheel (#5)
    "...SSS.KKKK.SSSS",  # 45 grounded caster shadow ellipse
    ".......SSSS.....",  # 46 center-front wheel floor shadow
    "................",  # 47
]


# =============================================================================
# 2. jp-in-hs-call-display (32x32, w=2, h=2, kind="hang", place="roof")
# Ceiling-suspended hospital outpatient call board:
# - Two brushed-steel ceiling mounting plates & vertical chrome rods (x=6..9, x=22..25)
# - Bright 4px 3/4 top aluminum bezel ("위 테 밝게") with dark rod mounting grommets
#   and crisp front overhang bevel
# - Unified deep-black anti-glare LED matrix divided subtly into 3 clinic columns:
#   colored header bars (teal/blue/green) + rows of glowing orange & green dot-blocks
#   (strictly color clusters, ZERO numerals!)
# - Shaded lower frame & dark underside ("아래 그늘"), crisp floating hang silhouette
# =============================================================================
CALL_DISPLAY_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline & deep black LED pitch
    "k": ("kuro", 1),       # #201e30 subtle dark LED grid divider & lower shade
    "z": ("kuro", 2),       # #2f2e42 unlit standby LED slot
    "a": ("asphalt", 1),    # #2a2838 underside frame shadow
    # Brushed aluminum top housing, suspension flanges & rods
    "W": ("white", 6),      # #fcfaf4 sharpest top-left bezel glint
    "w": ("coolwhite", 5),  # #eef2f2 bright lit upper frame top
    "M": ("steel", 6),      # #cdd2d0 bright brushed aluminum top & rod highlight
    "s": ("steel", 5),      # #a8aeb0 mid-light aluminum top plane
    "g": ("steel", 4),      # #848a92 mid steel rod / side bezel
    "d": ("steel", 3),      # #646874 shaded right bezel & flange
    "t": ("steel", 2),      # #484a58 front overhang step & rod collar
    "m": ("steel", 1),      # #30303f deep underside metallic rim
    # Clinic zone header bars & illuminated orange/green dot-blocks (NO numerals)
    "T": ("teal", 5),       # #a4dcc0 bright teal clinic header glint
    "c": ("teal", 4),       # #6cbca0 teal clinic header bar
    "B": ("blue", 5),       # #a0c0e0 bright blue clinic header glint
    "b": ("blue", 4),       # #6c98cc blue clinic header bar
    "E": ("green", 5),      # #a0dca0 bright emerald LED dot core
    "G": ("green", 4),      # #68bc74 lit green LED dot block
    "e": ("green", 3),      # #3c9858 warm green LED edge
    "Y": ("yellow", 5),     # #f8eca0 bright amber-orange LED core
    "O": ("orange", 5),     # #f6cc7c glowing light orange LED dot
    "o": ("orange", 4),     # #e8a448 rich orange LED block
    "r": ("orange", 3),     # #d07a2c deep orange LED edge
}

CALL_DISPLAY_ROWS = [
    ".....KKKKKK..........KKKKKK.....",  # 00 ceiling anchor flange outlines
    ".....KMMssK..........KMMsdK.....",  # 01 3/4 brushed-steel ceiling escutcheons
    ".....KttttK..........KttttK.....",  # 02 ceiling plate underside shadow
    "......KMsK............KMsK......",  # 03 twin vertical steel suspension rods
    "......KMsK............KMsK......",  # 04
    "......KMsK............KMsK......",  # 05
    "......KMsK............KMsK......",  # 06
    "......KMsK............KMsK......",  # 07
    "..KKKKKMsKKKKKKKKKKKKKKMsKKKKK..",  # 08 suspended display housing back edge
    ".KWWwwwktkwwwwwwwwwwwwktkssMMdK.",  # 09 bright 3/4 top bezel + rod grommets
    ".KWwwwwMMMwwwwwwwwwwwwMMMssssdK.",  # 10 bright top plane ("위 테 밝게")
    ".KWWMMMMMMMMMMMMMMMMMMMMMMMMssK.",  # 11 1px bright specular upper front lip!
    ".KtttttttttttttttttttttttttttmK.",  # 12 crisp overhang shadow step under top lip
    ".KgdKKKKKKKKKKKKKKKKKKKKKKKKdmK.",  # 13 deep upper screen recess border
    ".KgKKTTccckKKBBbbbbkKKEEGGGKKdK.",  # 14 3 clinic department color header strips
    ".KgKKKKKKKKkKKKKKKKKkKKKKKKKKdK.",  # 15 dark LED matrix gap
    ".KgKKEKOYoKkKGKEGGeKkKOKYOoKKdK.",  # 16 Row 1 glowing orange & green dot-blocks
    ".KgKKGKoorKkKEKGeeeKkKGKoorKKdK.",  # 17 Row 1 lower pixel cluster (no digits!)
    ".KgKKkkkkkKkKkkkkkkKkKkkkkkKKdK.",  # 18 subtle dark matrix row divider
    ".KgKKOKEGGKkKOKYOorKkKEKEGGKKdK.",  # 19 Row 2 lit green & orange dot-blocks
    ".KgKKoKeeeKkKGKoorrKkKzKzzzKKdK.",  # 20 Row 2 lower cluster + 1 unlit standby slot
    ".KgKKkkkkkKkKkkkkkkKkKkkkkkKKdK.",  # 21 subtle dark matrix row divider
    ".KgKKEKYOoKkKzKzzzzKkKOKOYoKKdK.",  # 22 Row 3 lit orange blocks + unlit mid cell
    ".KgKKeKoorKkKzKzzzzKkKoKrorKKdK.",  # 23 Row 3 lower cluster
    ".KgKKKKKKKKkKKKKKKKKkKKKKKKKKdK.",  # 24 bottom dark LED screen margin
    ".KdtkkkkkkkkkkkkkkkkkkkkkkkkmmK.",  # 25 inner lower bezel recess
    ".KtmtttttttttttttttttttttttEGmK.",  # 26 shaded lower aluminum chin + power LED
    ".KmmmmmmmmmmmmmmmmmmmmmmmmmaaaK.",  # 27 dark shaded underside ("아래 그늘")
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",  # 28 crisp bottom housing outline
    "................................",  # 29
    "................................",  # 30
    "................................",  # 31
]


# =============================================================================
# 3. jp-in-hs-dispense-table (32x32, w=2, h=2, block=[[0,1],[1,1]])
# Wide white hospital pharmacy dispensing table:
# - Expansive clinical white 3/4 tabletop (y=8..18) with 1px front lip & shadow
# - Left: automatic sachet packaging machine (회색 상자·종이 롤) with 3/4 top lid,
#   hopper glass window, white cylindrical paper/cellophane roll spool, and a crisp
#   cellophane-bordered perforated medicine sachet strip emerging onto the counter!
# - Center: compact electronic precision scale with steel pan & teal LCD (soft contact contour)
# - Center-Right: blue pharmacy pill-counting tray (deep navy rim, no heavy black inner box)
#   dotted with colorful pills/capsules
# - Back-Right: amber-brown glass medicine bottles + white jar with colored cap
# - Front: 3x2 clinical drawers with recessed steel pulls & color index tags
# =============================================================================
DISPENSE_TABLE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer silhouette outline
    "k": ("kuro", 1),       # #201e30 dark plinth & scale LCD window
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Clinical white tabletop, drawers, sachet roll & white bottle
    "W": ("white", 6),      # #fcfaf4 brightest white highlight / paper roll sheen
    "w": ("white", 5),      # #f2eeea lit clinical white countertop
    "f": ("coolwhite", 4),  # #dde2e8 mid-light drawer & tabletop plane
    "u": ("coolwhite", 3),  # #c4cad6 tabletop ambient shadow / drawer shade
    "v": ("coolwhite", 2),  # #a4acbe sachet cellophane border & drawer seam
    "q": ("coolwhite", 1),  # #8088a0 soft tabletop prop contour & overhang shadow
    # Grey sachet packaging machine (약포지 분포 기계) & steel scale pan
    "C": ("concrete", 6),   # #e6e2d0 bright top bevel of grey machine
    "c": ("concrete", 5),   # #cdc8ba lit grey machine 3/4 lid
    "m": ("concrete", 4),   # #b0aaa6 mid grey machine front housing
    "p": ("concrete", 3),   # #908a94 shaded grey machine side
    "M": ("steel", 6),      # #cdd2d0 gleaming stainless weighing pan / pull highlight
    "s": ("steel", 4),      # #848a92 steel drawer pull / roll spindle
    "d": ("steel", 2),      # #484a58 recessed pull slot / machine chute
    # Hopper window, cellophane tint & LCD
    "g": ("glass", 5),      # #86b8c8 translucent sachet cellophane glint
    "j": ("glass", 2),      # #224868 dark hopper inspection window
    "T": ("teal", 5),       # #a4dcc0 glowing scale LCD & green LED
    # Blue pill-counting tray (알약 트레이) & bottle cap
    "B": ("blue", 5),       # #a0c0e0 lit blue tray rim
    "b": ("blue", 4),       # #6c98cc mid blue pill tray bed
    "n": ("blue", 2),       # #2c4c90 deep blue tray channel
    "N": ("blue", 0),       # #101a40 crisp dark-blue plastic tray contour on white top
    # Amber-brown medicine bottles (갈색 약병) & colorful pills
    "A": ("cha", 5),        # #b47a4c amber glass highlight
    "a": ("cha", 3),        # #77423a rich brown medicine glass
    "h": ("cha", 1),        # #3d1f30 deep dark brown glass contour
    "Y": ("yellow", 5),     # #f8eca0 yellow capsule dot
    "P": ("pink", 4),       # #e09aa8 pink tablet dot / bottle band
    "O": ("orange", 4),     # #e8a448 orange sachet pill / drawer tag
}

DISPENSE_TABLE_ROWS = [
    "................................",  # 00
    "................................",  # 01
    "........KKKK........KKK.........",  # 02 paper roll top & tall amber bottle cap
    "...KKKKKKWWsK.......KWWKKK..KKK.",  # 03 sachet machine back + white caps + blue cap
    "..KCCCCCcWWfK.......KaaKWWK.KbbK",  # 04 machine 3/4 lid + paper roll + bottle caps
    "..KCcjgjcKWuK.......KAahAahKKWwK",  # 05 hopper window + paper spool + amber bottles
    "..KCCCCCCKuuK.......KWWKWWaKWPPK",  # 06 machine front lip + white bottle labels
    "..KmmTmmspKKKKKKKKKKKAahAAhKWwwK",  # 07 machine controls + back counter rim + bottles
    ".KKmmmmmmpppwwwwwwwwhahhhhhqWfuK",  # 08 tabletop starts + soft bottle bases
    ".KWmddddmmpqwwwwwwwwuqqquqquqquK",  # 09 sachet chute slot + soft bottle cast shadows
    ".KWmvWWgvmpqwwwwwwwwwwwwwwwwwwfK",  # 10 cellophane sachet strip emerging from chute!
    ".KWmvWOgvmpuqqqqqqwwwwwwwwwwwwfK",  # 11 pill #1 in sachet + scale top contour
    ".KWpvWWgvppuqMMMMsqwwNNNNNNNwwfK",  # 12 perforation + steel scale pan + blue tray
    ".KwwvWYgvwwwwMMMMsqwwNBBBBBNwwfK",  # 13 pill #2 in sachet on counter + scale + tray
    ".KwwvvgvvuuuuWWWWfqwwNBbYWbNwwfK",  # 14 sachet end + white scale body + pills in tray
    ".KwwwwuuuwwwwkTTkfqwwNBnPbWNwwfK",  # 15 sachet shadow + scale teal LCD + pills
    ".KwwwwwwwwwwwqqqqqqwwNBBnnBNuwfK",  # 16 scale base shadow + blue counting spout
    ".KffffffffffffuuuuwwwwNNNNNuuufK",  # 17 broad white pharmacy worktop front zone
    ".KWWWWWWWWWWWWWWWWWWWWWWWWWWWWfK",  # 18 1px crisp white counter bullnose lip
    ".KqqqqqqqqqqqqqqqqqqqqqqqqqqqqvK",  # 19 1px under-counter overhang shadow
    ".KKffffffffqvffffffffqvfffffffKK",  # 20 3 columns of upper pharmacy drawers
    "..KfssMMssfqvfssMMssfqvfssMMssvK",  # 21 recessed stainless drawer pulls
    "..KfddffdTfqvfddffdbBqvfddffdOvK",  # 22 color-coded pharmacy drawer index tags
    "..KuuuuuuuuqvuuuuuuuuqvuuuuuuuvK",  # 23 upper drawer bottom bevel
    "..KvvvvvvvvqvvvvvvvvvqvvvvvvvvvK",  # 24 horizontal drawer seam
    "..KffffffffqvffffffffqvfffffffvK",  # 25 3 columns of lower pharmacy drawers
    "..KfssMMssfqvfssMMssfqvfssMMssvK",  # 26 lower recessed stainless pulls
    "..KffffffffqvffffffffqvfffffffvK",  # 27 lower drawer faces
    "..KuuuuuuuuqvuuuuuuuuqvuuuuuuuvK",  # 28 cabinet bottom rail
    "..KkkkkkkkkkkkkkkkkkkkkkkkkkkkkK",  # 29 recessed dark kickplate plinth
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 30 crisp base outline + right shadow
    "...SSSSSSSSSSSSSSSSSSSSSSSSSSSSS",  # 31 grounded bottom-right floor shadow
]


# =============================================================================
# 4. jp-in-ht-lobby-sofa-e (16x48, w=1, h=3, block=[[0,2]])
# Reddish-brown oxblood leather 2-seater hotel lobby sofa facing EAST (right):
# - Tall diamond-tufted leather backrest running along the West side (x=1..6):
#   clearly distinguishes the bright rounded backrest top rim (x=2..3) from the
#   East-facing tufted inner backrest slope (x=4..5) with 5 crisp sunken buttons!
# - Smooth, supple 2-cushion East-facing oxblood leather seat top (x=7..14, y=15..33)
# - Prominent 3/4 South foreground armrest (y=35..43) with 4px padded top + walnut/brass trim
# - Sturdy dark-walnut block feet & grounded bottom-right cast shadow
# =============================================================================
LOBBY_SOFA_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outer outline
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Reddish-brown oxblood / mahogany leather (brick + maple)
    "H": ("brick", 6),      # #dc9c74 bright specular oxblood leather glint
    "L": ("brick", 5),      # #c47452 lit reddish-brown leather crown/top
    "R": ("brick", 4),      # #a8503e rich mid-light reddish-brown leather
    "r": ("brick", 3),      # #893437 core oxblood leather tone
    "m": ("brick", 2),      # #6b2c2b shaded oxblood leather roll
    "d": ("maple", 2),      # #701c2c deep burgundy-brown crease shade
    "c": ("maple", 1),      # #4c1428 deep button dimple & cushion seam
    "x": ("maple", 0),      # #2c1024 deepest upholstery shadow tuck
    # Dark walnut wood frame, legs & antique brass nailhead trim
    "W": ("wood", 5),       # #9b6f44 lit walnut wood trim
    "w": ("darkwood", 5),   # #744e3c mid walnut wood frame/foot
    "n": ("darkwood", 3),   # #462a28 shaded walnut base/foot
    "b": ("darkwood", 1),   # #22141c deep walnut recess
    "Y": ("yellow", 4),     # #ecd060 antique brass tack highlight
}

LOBBY_SOFA_E_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    "..KKKKK.........",  # 07 tall West backrest top outline
    ".KHLLLRK........",  # 08 3/4 leather backrest top crown
    ".KHLLrdmKKKKK...",  # 09 backrest top + North armrest back outline
    ".KHLrdcxLLLLRK..",  # 10 backrest meets North leather armrest top
    ".KHLrrmxLRRRRmK.",  # 11 North armrest 3/4 padded top
    ".KHLrxmxRRRRrmK.",  # 12 diamond-tuft button #1 on backrest + North arm
    ".KHLrHrxmmmmmmdK",  # 13 button lower catch-light + North arm roll
    ".KHLrrdxccccccxK",  # 14 North armrest shadow onto North seat cushion
    ".KHLrrdxLLRRRRLK",  # 15 North seat cushion top (supple oxblood leather!)
    ".KHLrrmxdRRRRRLK",  # 16 smooth leather seat top + lit East knee roll
    ".KHLrxmxdRRRRRLK",  # 17 diamond-tuft button #2 on West backrest
    ".KHLrHrxdRRRrrLK",  # 18 soft leather contour on North cushion
    ".KHLrrdxdRRRrrLK",  # 19
    ".KHLrrdxdRRRRRmK",  # 20
    ".KHLrrmxdRRRRrmK",  # 21
    ".KHLrxmxddrrrrmK",  # 22 diamond-tuft button #3 + cushion taper
    ".KHLrHrxccccccxK",  # 23 deep horizontal seam between 2 cushions!
    ".KHLrrdxLLLLLLRK",  # 24 South seat cushion top-lit leading seam!
    ".KHLrrdxdRRRRRLK",  # 25 South seat cushion broad smooth leather top
    ".KHLrrmxdRRRRRLK",  # 26
    ".KHLrxmxdRRRRRLK",  # 27 diamond-tuft button #4 on West backrest
    ".KHLrHrxdRRRrrLK",  # 28 soft leather contour on South cushion
    ".KHLrrdxdRRRrrLK",  # 29
    ".KHLrrdxdRRRRRLK",  # 30
    ".KHLrrmxdRRRRrmK",  # 31
    ".KHLrxmxddrrrrmK",  # 32 diamond-tuft button #5 near lower lumbar
    ".KHLrHrxdrrrrrmK",  # 33 South seat meets South armrest
    ".KLmmmcxKKKKKKK.",  # 34 South foreground armrest back outline
    ".KHLLLLLLLLLLRK.",  # 35 South armrest 4px 3/4 leather top (row 1)
    ".KLLRRRRRRRRRrmK",  # 36 South armrest 3/4 leather top (row 2)
    ".KLRRRRRRRRRRrmK",  # 37 South armrest 3/4 leather top (row 3)
    ".KLLLLLLLLLLLrmK",  # 38 South armrest 1px front leather roll lip
    ".KmmmmmmmmmmmddK",  # 39 South armrest vertical leather fascia
    ".KcrYrcrcrcrYcdK",  # 40 oxblood fascia + antique brass nailheads
    ".KccccccccccccxK",  # 41 lower leather apron shadow
    ".KWwwwwwwwwwwwnK",  # 42 dark walnut base rail
    ".KKKKKKKKKKKKKKS",  # 43 frame bottom outline
    "..KwnK.....KwnKS",  # 44 sturdy dark-walnut block feet
    "..KnbKSSSSSKnbKS",  # 45 walnut feet bases + under-sofa shadow
    "...KKKSSSSSSKKKS",  # 46 grounded bottom-right floor cast shadow
    "................",  # 47
]


# =============================================================================
# 5. jp-in-ht-lobby-sofa-w (16x48, w=1, h=3, block=[[0,2]])
# Reddish-brown oxblood leather 2-seater hotel lobby sofa facing WEST (left):
# - Re-lit specifically for top-left room light:
#   - Tall diamond-tufted backrest runs along the East side (x=9..14): West-facing
#     inner tufted slope (x=10..11) has 5 sunken diamond-tuft buttons, rounded top
#     ridge at x=12, shaded East outer back at x=13
#   - Smooth 2-cushion West-facing seat top (x=1..8, y=15..33) with lit West knee roll
#   - 3/4 North & South padded leather armrests, walnut trim, brass tacks, walnut feet
# =============================================================================
LOBBY_SOFA_W_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "................",  # 06
    ".........KKKKK..",  # 07 tall East backrest top outline
    "........KHLLLRK.",  # 08 3/4 leather backrest top crown (lit top-left!)
    "...KKKKKLRRLLmK.",  # 09 North armrest back + East backrest top
    "..KHLLLLxdRRLmK.",  # 10 North armrest 3/4 top + backrest inner seam
    ".KLLRRRRxrRRLmK.",  # 11 North armrest padded top
    ".KLRRRrmxxrRLmK.",  # 12 North arm front + diamond-tuft button #1
    "KmmmmmmmxHrRLmK.",  # 13 North arm front roll + button catch-light
    "KccccccxxrRRLmK.",  # 14 North armrest shadow onto North seat cushion
    "KHLRRRRLdxRRLmK.",  # 15 North seat cushion (lit West front roll!)
    "KLRRRRRRdxRRLmK.",  # 16 smooth West-facing oxblood leather seat plane
    "KLRRRRRRdxxrLmK.",  # 17 diamond-tuft button #2 on East backrest
    "KLRrrRRRdHrRLmK.",  # 18 soft cushion contour + button catch-light
    "KLRrrRRRdxRRLmK.",  # 19 North seat cushion mid
    "KLRRRRRRdxRRLdK.",  # 20
    "KmRRRRRrdxRRLdK.",  # 21
    "KmrrrrddxxxrLdK.",  # 22 cushion taper + diamond-tuft button #3
    "KccccccxxHrRLdK.",  # 23 deep horizontal seam between 2 cushions!
    "KHLLLLLRdxRRLdK.",  # 24 South seat cushion top-lit leading seam!
    "KLRRRRRRdxRRLmK.",  # 25 South seat cushion broad smooth leather top
    "KLRRRRRRdxRRLmK.",  # 26
    "KLRRRRRRdxxrLmK.",  # 27 diamond-tuft button #4 on East backrest
    "KLRrrRRRdHrRLmK.",  # 28 soft cushion contour + button catch-light
    "KLRrrRRRdxRRLmK.",  # 29
    "KLRRRRRRdxRRLdK.",  # 30
    "KmRRRRRrdxRRLdK.",  # 31
    "KmrrrrddxxxrLdK.",  # 32 South seat taper + diamond-tuft button #5
    "KmrrrrrdxHrRLdK.",  # 33 South seat meets South armrest
    ".KKKKKKKxcmmmK..",  # 34 South foreground armrest back outline
    ".KHLLLLLLLLLLRK.",  # 35 South armrest 4px 3/4 leather top (lit left!)
    "KLLRRRRRRRRRRrmK",  # 36 South armrest 3/4 leather top (row 2)
    "KLRRRRRRRRRRRrmK",  # 37 South armrest 3/4 leather top (row 3)
    "KLLLLLLLLLLLLrmK",  # 38 South armrest 1px front leather roll lip
    "KmmmmmmmmmmmmddK",  # 39 South armrest vertical leather fascia
    "KcrYrcrcrcrYccdK",  # 40 oxblood fascia + antique brass nailheads
    "KcccccccccccccxK",  # 41 lower leather apron shadow
    "KWwwwwwwwwwwwwnK",  # 42 dark walnut base rail
    "KKKKKKKKKKKKKKKS",  # 43 frame bottom outline
    ".KwnK.....KwnKSS",  # 44 sturdy dark-walnut block feet
    ".KnbKSSSSSKnbKSS",  # 45 walnut feet bases + under-sofa shadow
    "..KKKSSSSSSKKKSS",  # 46 grounded bottom-right floor cast shadow
    "................",  # 47
]


# =============================================================================
# 6. jp-in-ht-desk-tv (32x32, w=2, h=2, kind="wall", block=[[0,1],[1,1]])
# Japanese business-hotel narrow light-oak desk & wall-mounted flat-screen TV:
# - Upper center: sleek black flat-screen wall TV with 1px 3/4 top bezel depth,
#   wall standoff shadow, diagonal sky-glass reflection, and red standby LED
# - Left desktop: warm pleated cream desk lamp casting golden glow onto light wood
# - Right desktop: crisp 3/4 white hotel electric kettle (dark flip-lid, water gauge,
#   black curved handle) + navy guest directory binder + glazed ceramic green-tea cup!
# - Under-desk left: slim stationery drawer + open recessed knee bay + small wastebasket
# - Under-desk right: built-in white mini-fridge with recessed top handle & vent grille
# =============================================================================
DESK_TV_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deep TV bezel
    "k": ("kuro", 1),       # #201e30 TV frame, kettle handle & fridge handle pocket
    "z": ("kuro", 2),       # #2f2e42 TV chin & cable conduit shade
    "S": ("asphalt", 0),    # #1c1a2c deep under-desk floor shadow
    "a": ("asphalt", 1),    # #2a2838 under-desk back wall recess
    "b": ("asphalt", 2),    # #3a3848 under-desk upper back wall gradient
    # Wall TV glossy screen & reflection
    "g": ("glass", 0),      # #0e1630 deep dark TV screen glass
    "j": ("glass", 2),      # #224868 subtle screen reflection
    "c": ("glass", 4),      # #5490a8 bright diagonal screen reflection & kettle gauge
    "R": ("red", 4),        # #d86a44 tiny TV standby LED
    # Brushed steel TV top rim, drawer pull & lamp stem
    "M": ("steel", 6),      # #cdd2d0 bright metal highlight
    "s": ("steel", 4),      # #848a92 slim 3/4 TV top edge & pull
    "d": ("steel", 2),      # #484a58 shaded metal / wastebasket rim
    # Light-oak / birch narrow hotel desk (cedar + cream)
    "H": ("cream", 6),      # #faf3dc bright lamp shade top & ceramic teacup
    "L": ("cream", 5),      # #f2e8c4 warm lamp shade & sunlit wood highlight
    "Y": ("yellow", 5),     # #f8eca0 warm lamp bulb glow
    "y": ("yellow", 4),     # #ecd060 golden light pool / brass lamp base
    "O": ("cedar", 6),      # #e6c898 bright light-oak desktop & front lip
    "o": ("cedar", 5),      # #d2ac78 main natural light-oak wood grain
    "e": ("cedar", 4),      # #b88e5c mid oak wood drawer / side panel
    "w": ("cedar", 3),      # #9a7048 shaded oak wood grain / divider
    "u": ("cedar", 2),      # #7a543e under-lip wood shadow, cup contour & wastebasket
    # White mini-fridge & electric kettle (white + coolwhite)
    "W": ("white", 6),      # #fcfaf4 crisp white fridge/kettle specular
    "f": ("white", 5),      # #f2eeea lit white mini-fridge door
    "v": ("coolwhite", 4),  # #dde2e8 mid-white fridge face
    "q": ("coolwhite", 3),  # #c4cad6 shaded fridge edge & vent
    "p": ("coolwhite", 2),  # #a4acbe fridge grille slots
    # Navy guest binder & green tea
    "N": ("navy", 3),       # #3a468c hotel guest guide binder
    "n": ("navy", 2),       # #262e6c binder spine
    "T": ("midori", 5),     # #7ea67e bright green tea in yunomi cup
}

DESK_TV_ROWS = [
    "................................",  # 00
    ".........KKKKKKKKKKKKKKK........",  # 01 wall-mounted flat TV top outline
    ".........KMMssssssssssdKS.......",  # 02 1px 3/4 top edge + wall drop shadow
    ".........KkggggjcgggggkKS.......",  # 03 dark screen + diagonal glass sheen
    ".........KkgggjccgggggkKS.......",  # 04
    ".........KkggjccjgggggkKS.......",  # 05
    ".........KkgjccjggggggkKS.......",  # 06
    "...KKKK..KkjccjgggggggkKS.......",  # 07 desk lamp top + TV screen
    "..KHYYLK.KkccjggggggggkKS.......",  # 08 warm glowing lamp top opening + TV
    "..KHLLyK.KkzggggggggggkKS.......",  # 09 pleated cream lampshade + TV
    "..KLLyyK.KzzzzzzzzzzzRkKS.KKKK..",  # 10 lampshade flare + red LED + kettle top
    "..KKKKKK..KKKKKKKKKKKKKSSKkMMkK.",  # 11 lamp bottom + TV shadow + kettle flip-lid
    "....KyK........KszK......KWWfqkK",  # 12 brass lamp stem + cable cover + kettle spout/handle
    ".KKKLyLKKKKKKKKKszKKKKKKKKWWcfkK",  # 13 low oak desk splash rail + kettle water gauge
    ".KOOyyyOOOOOOOOOwwOOOOOOOuWWfqkK",  # 14 3/4 light-oak desktop + kettle body & handle
    ".KOOuyyOOOOOOOOOOOOnNNNOOuWffqK.",  # 15 lamp base + navy hotel folder + kettle base
    ".KOOOOOOOOOOOOOOOOOnNNNOuHTHuuoK",  # 16 oak grain + folder + crisp green-tea cup!
    ".KOOOOoOOOOoOOOOOOOOOOOOouuuOOeK",  # 17 subtle oak grain & teacup shadow
    ".KLLLLOOOOOOOOOOOOOOOOOOOOOOOOeK",  # 18 1px bright chamfered oak front lip!
    ".KuuuuuuuuuuuuuuuuuuuuuuuuuuuuwK",  # 19 1px under-top overhang shadow
    ".KoeKKKKKKKKKKKKKwKKKKKKKKKKKewK",  # 20 left stationery drawer & right fridge bay
    ".KoeeeeeeeeeeeeeewWfffffffffqewK",  # 21 drawer face + crisp white mini-fridge top
    ".KoeeeeesMMseeeeewWfkkkkkfffqewK",  # 22 silver drawer pull + recessed fridge handle
    ".KoeKKKKKKKKKKKKKwWfffffffffqewK",  # 23 drawer bottom + white fridge door
    ".KoebbbKddKbbbbbbwWvvvvvvvvvqewK",  # 24 recessed under-desk wall + small wastebasket
    ".KoeaaaKuuKaaaaaawWvvvvvvvvvqewK",  # 25 wastebasket under desk + wall depth gradient
    ".KoeSSSKuuKSSSSSSwWvvvvvvvvvqewK",  # 26 deep open knee floor clearance
    ".KoeSSSKKKKSSSSSSwWvvvvvvvvvqewK",  # 27 wastebasket base + fridge lower door
    ".KoeSSSSSSSSSSSSSwWqpqpqpqpqqewK",  # 28 open floor shadow + mini-fridge vent grille
    ".KowKKKKKKKKKKKKKwKKKKKKKKKKKKwK",  # 29 desk side leg feet & fridge base outline
    ".KKKSSSSSSSSSSSSSKKKKKKKKKKKKKKS",  # 30 grounded shadow under legs & fridge
    "..................SSSSSSSSSSSSSS",  # 31 bottom-right floor cast shadow
]


# =============================================================================
# 7. jp-in-ht-elevator (32x48, w=2, h=3, block=[[0,2],[1,2]])
# Luxury/business hotel elevator portal:
# - Deep dark-walnut architectural surround (x=1..30, y=2..46) with 4px 3/4 top cornice,
#   projecting molding lip, fluted walnut pilasters, and 3/4 inner doorway reveal depth!
# - Recessed dark obsidian header band (y=8..13) with glowing amber floor indicator
#   dots & directional light (strictly NO numerals!)
# - Closed twin champagne-gold brushed satin metal doors (x=7..15 & x=17..25) with
#   razor-sharp 1px center parting seam (x=16) and sweeping diagonal champagne lustre
# - Brushed brass hall call-button plate on right walnut jamb (x=27..29, y=26..32)
# - Projecting 3/4 grooved silver stainless-steel threshold sill at bottom (y=44..47)
# =============================================================================
ELEVATOR_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & center door parting seam
    "k": ("kuro", 1),       # #201e30 dark transom indicator glass fascia
    "z": ("kuro", 2),       # #2f2e42 transom glass highlight
    "S": ("asphalt", 0),    # #1c1a2c floor contact & right edge cast shadow
    # Rich dark-walnut architectural casing (darkwood + wood)
    "T": ("wood", 6),       # #b88c5c bright top-left walnut cornice gleam
    "t": ("wood", 5),       # #9b6f44 lit 3/4 walnut cornice top & right inner reveal
    "W": ("wood", 4),       # #7e5536 warm walnut molding highlight
    "w": ("darkwood", 5),   # #744e3c lit walnut pilaster grain
    "n": ("darkwood", 4),   # #5c3a30 main dark walnut frame
    "u": ("darkwood", 3),   # #462a28 fluted walnut pilaster groove
    "d": ("darkwood", 2),   # #331e22 shaded walnut outer edge & soffit
    "b": ("darkwood", 1),   # #22141c deep inner left jamb reveal shadow
    # Champagne-gold brushed satin twin doors (cream + yellow + straw)
    "H": ("cream", 6),      # #faf3dc bright specular champagne door glint
    "C": ("cream", 5),      # #f2e8c4 luminous champagne gold sheen
    "Y": ("yellow", 5),     # #f8eca0 warm golden champagne lustre
    "c": ("cream", 4),      # #e4d6a8 satin champagne gold body
    "g": ("cream", 3),      # #cdbd92 mid brushed champagne bronze-gold
    "m": ("cream", 2),      # #ab9a78 shaded lower-right champagne gold
    "q": ("cream", 1),      # #857466 soffit-shaded champagne top
    "y": ("yellow", 3),     # #d4ac38 brass transom trim & call plate
    # Glowing amber floor indicator & hall call button (NO numerals)
    "A": ("orange", 5),     # #f6cc7c bright amber indicator core
    "a": ("orange", 4),     # #e8a448 warm amber indicator glow
    "o": ("orange", 3),     # #d07a2c deep amber indicator halo
    # Grooved silver stainless-steel threshold sill
    "M": ("steel", 6),      # #cdd2d0 bright silver sill top highlight
    "s": ("steel", 5),      # #a8aeb0 brushed silver threshold plate
    "p": ("steel", 3),      # #646874 threshold door-track groove & front edge
    "r": ("steel", 2),      # #484a58 shaded threshold riser
}

ELEVATOR_ROWS = [
    "................................",  # 00
    "................................",  # 01
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 02 walnut cornice back outline
    ".KTTTttttttttttttttttttttttttWK.",  # 03 3/4 walnut cornice top ledge (row 1)
    ".KTttttttttttttttttttttttttWWnK.",  # 04 3/4 walnut cornice top ledge (row 2)
    ".KTTTTTTTTTTTTTTTTTTTTTTTTWWWnKS",  # 05 1px projecting walnut cornice lip
    ".KdddddddddddddddddddddddddddbKS",  # 06 deep cornice underside shadow
    "..KwnuwnKbbbbbbbbbbbbbbbKwnuwnKS",  # 07 walnut pilasters + recessed portal top
    "..KwnuwnKbkkkkkkkkkkkkkzKtwnunKS",  # 08 dark transom fascia starts
    "..KwnuwnKbkzzkkoAAokkzzkKtwnunKS",  # 09 glowing amber floor indicator (no digits!)
    "..KwnuwnKbkkkkAYYYYAkkkkKtwnunKS",  # 10 warm amber/gold dot & arrow glow
    "..KwnuwnKbkkkkkoaaokkkkkKtwnunKS",  # 11 lower amber halo in dark band
    "..KwnuwnKbyyyyyyyyyyyyyyKtwnunKS",  # 12 slim brushed-brass transom trim bar
    "..KwnuwnKbKKKKKKKKKKKKKKKtwnunKS",  # 13 door header track recess
    "..KwnuwnKbqqqqqqKqqqqqqqKtwnunKS",  # 14 top soffit shadow on champagne doors
    "..KwnuwnKbCHccggKHccggmmKtwnunKS",  # 15 twin champagne-gold doors + center seam x=16
    "..KwnuwnKbcCHYccKHCHYcgmKtwnunKS",  # 16 sweeping diagonal champagne lustre
    "..KwnuwnKbccCHYcKHHCHYcgKtwnunKS",  # 17
    "..KwnuwnKbcccCHYKHccCHYcKtwnunKS",  # 18
    "..KwnuwnKbgcccCHKHcccCHYKtwnunKS",  # 19
    "..KwnuwnKbgccccCKHccccCHKtwnunKS",  # 20
    "..KwnuwnKbggccccKHcccccCKtwnunKS",  # 21
    "..KwnuwnKbggcccgKHccggccKtwnunKS",  # 22 satin vertical + diagonal brushed gold
    "..KwnuwnKbCHcccgKHcCHcccKtwnunKS",  # 23 secondary soft sheen wave
    "..KwnuwnKbcCHccgKHccCHccKtwnunKS",  # 24
    "..KwnuwnKbccCHcgKHcccCHcKtwKKKKS",  # 25 call plate top outline on right jamb
    "..KwnuwnKbcccCHgKHccccCHKtKCyKKS",  # 26 brushed brass hall call faceplate
    "..KwnuwnKbgcccCHKHcccccCKtKcAKKS",  # 27 lit amber UP call button dot!
    "..KwnuwnKbgccccgKHccccggKtKcyKKS",  # 28
    "..KwnuwnKbggcccgKHcccggmKtKcpKKS",  # 29 unlit silver DOWN button dot
    "..KwnuwnKbggcccgKHccggmmKtKyyKKS",  # 30 call plate bottom bevel
    "..KwnuwnKbmggccgKHcggmmmKtwKKKKS",  # 31 call plate shadow on walnut jamb
    "..KwnuwnKbmggccgKHggmmmmKtwnunKS",  # 32
    "..KwnuwnKbmmggcgKHgmmmgmKtwnunKS",  # 33
    "..KwnuwnKbmmggcgKHmmmgmmKtwnunKS",  # 34
    "..KwnuwnKbmmggcgKHmmgmmmKtwnunKS",  # 35
    "..KwnuwnKbmmmgggKHmgmmmmKtwnunKS",  # 36
    "..KwnuwnKbmmmgggKHggggmmKtwnunKS",  # 37
    "..KwnuwnKbmmmgggKHgmmmmmKtwnunKS",  # 38
    "..KwnuwnKbmmmmggKHmmmmmmKtwnunKS",  # 39
    "..KwnuwnKbmmmmmgKHmmmmqmKtwnunKS",  # 40
    "..KwnuwnKbmmmmmmKHmmmqmmKtwnunKS",  # 41 smooth satin bronze-gold lower sheen
    "..KwnuwnKbqmmmmmKqmmmmqqKtwnunKS",  # 42 gentle lower brushed kick reflection
    "..KwnuwnKKKKKKKKKKKKKKKKKtwnunKS",  # 43 bottom door gap above silver sill
    "..KwndddKMMMMMMMssssssssKdddunKS",  # 44 silver stainless threshold sill top
    "..KuuuuuKpppppppppppppppKuuuunKS",  # 45 grooved silver door-guide track!
    "..KddddbKMMMMMMMMsssssssKbdddnKS",  # 46 projecting silver sill front step
    "..KKKKKKKrrrrrrrrrrrrrrrKKKKKKKS",  # 47 flush floor contact & steel sill edge
]


# =============================================================================
# 8. jp-in-kitchen-stove (16x48, w=1, h=3, block=[[0,2]])
# Built-in 2-burner kitchen gas range with wall-mounted range hood & chimney:
# - Upper chimney duct (x=5..10, y=0..7) & 3/4 sloped stainless hood canopy (y=7..15)
#   with front push-button controls & warm task-lamp underside glow
# - Clean transparent wall gap (y=16..22) so any kitchen wall tile shows naturally behind
# - Built-in stove (y=23..47): 8px deep 3/4 cooktop featuring TWO foreshortened
#   5x3 horizontal elliptical 3/4 gas burners (cast-iron trivets, brass caps, cyan gas ring!)
# - Slanted control strip with 3 rotary ignition dials + tempered-glass oven door
# =============================================================================
KITCHEN_STOVE_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, cast-iron trivet & oven glass
    "k": ("kuro", 1),       # #201e30 dark cooktop burner well & hood underside
    "z": ("kuro", 2),       # #2f2e42 enameled dark cooktop plane
    "S": ("asphalt", 0),    # #1c1a2c floor cast shadow
    # Brushed stainless steel duct, hood canopy, stove body & handles
    "W": ("white", 6),      # #fcfaf4 sharpest specular glint & dial highlight
    "w": ("coolwhite", 5),  # #eef2f2 bright lit stainless hood/counter lip
    "M": ("steel", 6),      # #cdd2d0 lit brushed steel plane
    "s": ("steel", 5),      # #a8aeb0 mid-light stainless steel
    "g": ("steel", 4),      # #848a92 mid stainless steel fascia
    "d": ("steel", 3),      # #646874 shaded steel side / duct right
    "t": ("steel", 2),      # #484a58 hood filter recess / lower trim
    "m": ("steel", 1),      # #30303f deep dark steel recess
    # Gas burners, pilot flames, hood light & oven window
    "Y": ("yellow", 5),     # #f8eca0 warm under-hood task light core
    "y": ("yellow", 4),     # #ecd060 brass burner cap & warm light
    "O": ("orange", 4),     # #e8a448 orange status indicator
    "C": ("glass", 6),      # #c4e0e4 bright blue-cyan gas flame ring glint
    "c": ("glass", 4),      # #5490a8 oven glass diagonal reflection
    "j": ("glass", 1),      # #162a4a dark tempered oven window glass
    "G": ("green", 4),      # #68bc74 tiny hood fan power LED
    "a": ("cha", 3),        # #77423a warm interior oven grill rack glimpse
}

KITCHEN_STOVE_ROWS = [
    ".....KKKKKK.....",  # 00 stainless chimney exhaust duct top
    ".....KWMssK.....",  # 01 vertical chimney column
    ".....KWMssK.....",  # 02
    ".....KWMssK.....",  # 03
    ".....KWMgdK.....",  # 04
    ".....KWMgdK.....",  # 05
    "....KKttddKK....",  # 06 chimney-to-hood mounting collar
    "...KWWMMMMssK...",  # 07 3/4 sloped stainless hood top (upper tier)
    "..KWMMMMMMMMdK..",  # 08 3/4 hood top widening
    ".KWWMMMMMMMMsdK.",  # 09 3/4 hood top lower canopy plane
    ".KWMMMMMMMMMsdK.",  # 10 3/4 hood top front apron
    ".KWWWWWWWWWWMsK.",  # 11 1px bright stainless hood visor lip
    ".KssGkzkssssgdK.",  # 12 front hood visor + green fan LED & push buttons
    ".KggggggggggddK.",  # 13 hood front lower rim
    ".KktmtYYymtmtkK.",  # 14 recessed underside grease filters + warm hood lamp!
    "..KKKKKKKKKKKK..",  # 15 hood rear underside outline
    "................",  # 16 transparent wall gap (shows map wall tile!)
    "................",  # 17
    "................",  # 18
    "................",  # 19
    "................",  # 20
    "................",  # 21
    "................",  # 22
    ".KKKKKKKKKKKKKK.",  # 23 built-in stove rear splashback outline
    ".KWWMMMMMMMMssK.",  # 24 low stainless splash guard
    ".KMszzzzzzzzgdK.",  # 25 3/4 dark enameled cooktop back plane
    ".KMzzzzzzzzzgdK.",  # 26 cooktop rear margin
    ".KMzKkKzzKkKzdK.",  # 27 2 foreshortened 3/4 burners (5x3): back trivet & ring
    ".KMKCyKzzKCyKdK.",  # 28 wide horizontal cross trivets + brass cap + cyan flame!
    ".KMzKkKzzKkKzdK.",  # 29 front trivet prongs
    ".KMzzzzzzzzzgdK.",  # 30 cooktop front margin
    ".KMsssssssssgdK.",  # 31 stainless cooktop front bezel
    ".KWWWWWWWWWWMsK.",  # 32 1px bright stainless cooktop front lip!
    ".KggWkWgOggWgdK.",  # 33 control fascia: 3 rotary dials + orange lamp!
    ".KddtkdtdddtdtK.",  # 34 dial shadows & control panel bevel
    ".KKKKKKKKKKKKKK.",  # 35 oven door top seam
    ".KssWWWWWWWWgdK.",  # 36 gleaming chrome oven door bar handle
    ".KggttttttttddK.",  # 37 handle cast shadow on oven door
    ".KsgKKKKKKKKgdK.",  # 38 tempered-glass oven window top frame
    ".KsgKjjcjjakgdK.",  # 39 dark oven window + diagonal glass reflection
    ".KsgKjcjaaaKgdK.",  # 40 glass reflection + warm oven rack inside
    ".KsgKcjkkkkKgdK.",  # 41 lower oven window
    ".KsgKKKKKKKKgdK.",  # 42 oven window bottom frame
    ".KggggggggggddK.",  # 43 stainless lower oven door panel
    ".KddddddddddttK.",  # 44 cabinet bottom bevel
    ".KkkkkkkkkkkkkK.",  # 45 recessed dark kitchen toe-kick plinth
    ".KKKKKKKKKKKKKKS",  # 46 crisp base outline
    "..SSSSSSSSSSSSSS",  # 47 grounded floor shadow
]


# =============================================================================
# 9. jp-in-kr-sofa-e (16x16, w=1, h=1, block=[[0,0]])
# Red vinyl karaoke booth sofa segment facing EAST (right — West wall row):
# - Continuous sleek Japanese karaoke booth red vinyl bench (NO boxy 2x2 grid split!):
#   - West elevated plump backrest bolster (x=1..5) with bright top-left glossy vinyl
#     specular crown (x=2..3) so it visibly rises higher than the seat
#   - Deep backrest-to-seat upholstery shadow tuck (x=6)
#   - Broad, slightly lower/deeper crimson vinyl seat cushion (x=7..13) with a plump
#     rolled East front knee-bolster edge (x=12..13), subtle 16px-period soft upholstery
#     stitch line (y=15) for 100% seamless vertical tiling, dark booth base (x=14),
#     and 1px East floor cast shadow (x=15)
# =============================================================================
KARAOKE_SOFA_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp plinth / outer outline
    "k": ("kuro", 1),       # #201e30 dark vinyl booth kickbase
    "z": ("kuro", 2),       # #2f2e42 subtle kickbase sheen
    "S": ("asphalt", 0),    # #1c1a2c 1px grounded floor shadow
    # Glossy crimson-red karaoke booth vinyl (red + maple + pink glint)
    "P": ("pink", 4),       # #e09aa8 sharp glossy vinyl specular highlight
    "H": ("red", 5),        # #ee9a6a bright glossy vinyl crown highlight
    "R": ("red", 4),        # #d86a44 lit crimson vinyl bolster
    "r": ("red", 3),        # #b84434 core karaoke red vinyl
    "d": ("red", 2),        # #8e2a30 shaded red vinyl curve
    "m": ("maple", 3),      # #942c30 rich crimson-burgundy vinyl seat tone
    "u": ("maple", 2),      # #701c2c soft upholstery stitch seam & lower roll
    "c": ("maple", 1),      # #4c1428 shaded South backrest rear / deep roll
    "x": ("maple", 0),      # #2c1024 deepest backrest-to-seat shadow tuck
}

KR_SOFA_E_ROWS = [
    "KuHRdxudmrrrRdKS",  # 00 top edge right below soft 16px stitch seam
    "KmPHRxdmmrrrHRKS",  # 01 narrow 4px elevated West backrest + wide 8px East seat!
    "KmPHRxdmrrrrHRKS",  # 02 glossy vinyl crown on backrest (x=2..3) & East knee roll
    "KmHHRxdmrrRrHRKS",  # 03 supple crimson vinyl seat top plane
    "KmHHRxdmrrRrHRKS",  # 04
    "KmHRRxdmrrrrRRKS",  # 05
    "KmHRRxdmrrrrRRKS",  # 06
    "KmHRrxdmmrrrRmKS",  # 07 gentle mid-cushion vinyl contour
    "KmHRRxdmrrrrRRKS",  # 08
    "KmHHRxdmrrRrHRKS",  # 09
    "KmPHRxdmrrRrHRKS",  # 10 secondary soft vinyl lustre
    "KmPHRxdmrrrrHRKS",  # 11
    "KmHHRxdmrrrrHRKS",  # 12
    "KmHRRxdmrrrrRRKS",  # 13
    "KmHRdxdmmmmmrdKS",  # 14 gentle cushion roll toward 16px modular seam
    "KuRmuxuuuuuuudKS",  # 15 soft 16px vinyl stitch seam -> tiles seamlessly to row 00!
]


# =============================================================================
# 10. jp-in-kr-sofa-n (16x16, w=1, h=1, block=[[0,0]])
# Red vinyl karaoke booth sofa segment facing NORTH (up — South wall row):
# - Continuous sleek North-facing karaoke booth bench (100% seamless horizontally,
#   NO boxy split or eye-dots!):
#   - Upper zone (y=0..6): North-facing crimson vinyl seat cushion top ("위에 좌판 윗면")
#     with plump rolled North front lip (y=1) and deep dark shadow crease (y=6) tucked
#     behind the elevated South backrest
#   - Middle zone (y=7..10): Elevated low backrest top rim ("남쪽에 낮은 등받이 윗날")
#     catching a continuous bright glossy vinyl highlight band across the crown!
#   - Lower zone (y=11..15): Shaded South-facing backrest rear vertical vinyl panel &
#     recessed black booth plinth ("등받이 뒷면") + 1px South floor cast shadow (y=15)
# =============================================================================
KR_SOFA_N_ROWS = [
    "KKKKKKKKKKKKKKKK",  # 00 crisp North seat front outline (seamless horizontally)
    "uRHHHHHHHHHHHHRd",  # 01 plump rolled North knee-bolster front lip (16px cushion)
    "dRRRRRRRRRRRRRrm",  # 02 crimson vinyl seat top plane
    "mrrrrrrrrrrrrrmu",  # 03 broad glossy red vinyl seat surface
    "mrrrrrrrrrrrrrmu",  # 04
    "ummmmmmmmmmmmmdu",  # 05 seat cushion sloping into backrest tuck
    "xxxxxxxxxxxxxxxx",  # 06 deep dark tuck crease behind elevated South backrest!
    "dRHHHHHHHHHHHHRR",  # 07 elevated low backrest top leading edge rising above seat
    "rHPPPPPPPPPPPPHR",  # 08 continuous glossy vinyl specular crown on backrest top!
    "mRHHHHHHHHHHHHRr",  # 09 3/4 backrest top thickness
    "dRRRRRRRRRRRRRRd",  # 10 1px South upper bevel lip of backrest
    "cuuuuuuuuuuuuuuc",  # 11 shaded South-facing backrest rear vertical vinyl
    "xccccccccccccccx",  # 12 lower shaded burgundy vinyl rear panel
    "kzzzzzzzzzzzzzzk",  # 13 recessed dark karaoke booth vinyl kickbase plinth
    "KKKKKKKKKKKKKKKK",  # 14 crisp South plinth bottom outline
    "SSSSSSSSSSSSSSSS",  # 15 1px grounded South floor shadow (seamless horizontally)
]


SPRITES = [
    ("jp-in-hs-vitals-monitor", (16, 48), VITALS_MONITOR_ROWS, VITALS_MONITOR_LEGEND),
    ("jp-in-hs-call-display", (32, 32), CALL_DISPLAY_ROWS, CALL_DISPLAY_LEGEND),
    ("jp-in-hs-dispense-table", (32, 32), DISPENSE_TABLE_ROWS, DISPENSE_TABLE_LEGEND),
    ("jp-in-ht-lobby-sofa-e", (16, 48), LOBBY_SOFA_E_ROWS, LOBBY_SOFA_LEGEND),
    ("jp-in-ht-lobby-sofa-w", (16, 48), LOBBY_SOFA_W_ROWS, LOBBY_SOFA_LEGEND),
    ("jp-in-ht-desk-tv", (32, 32), DESK_TV_ROWS, DESK_TV_LEGEND),
    ("jp-in-ht-elevator", (32, 48), ELEVATOR_ROWS, ELEVATOR_LEGEND),
    ("jp-in-kitchen-stove", (16, 48), KITCHEN_STOVE_ROWS, KITCHEN_STOVE_LEGEND),
    ("jp-in-kr-sofa-e", (16, 16), KR_SOFA_E_ROWS, KARAOKE_SOFA_LEGEND),
    ("jp-in-kr-sofa-n", (16, 16), KR_SOFA_N_ROWS, KARAOKE_SOFA_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    expected = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    authored = {sid: sz for sid, sz, _, _ in SPRITES}
    if expected != authored:
        raise AssertionError(f"Spec mismatch!\nExpected: {expected}\nAuthored: {authored}")

    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sid, sz, rows, legend in SPRITES:
        img = render_grid(rows, legend, ramps, sz, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({sz[0]}x{sz[1]})")


if __name__ == "__main__":
    main()
