#!/usr/bin/env python3
"""
Gold-Standard 8-Item Pilot Generator for object-gen-v2 (Carbon Medium)
Pack: ogv2-cull-remake-pilot-8-jp
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)

Every sprite is authored pixel-by-pixel via explicit hand-crafted pixel grids
(no box34 / framed_rect templates), following strict 3/4 perspective, top-left
specular lighting -> textured midtone -> bottom-right bevel & cast shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "spec.json"
PALETTE_PATH = (HERE / "../../../harness/object-gen-v2/palettes/fable-city.json").resolve()
OUT_DIR = HERE / "pieces"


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
# 1. jp-in-fd-beer-crates (16x32)
# 2-tier staggered Japanese izakaya plastic beer bottle crates (modeled on
# bd-c-recyc-crate-tower.png & bd-c-sewer-crate-stack.png):
# - Upper crate (x=1..13, y=2..16): warm golden-yellow molded plastic, shifted 1px LEFT.
#   Crisp open 3/4 top rim framing a deep dark crate interior where 4 upright
#   amber-brown & emerald-green glass beer bottles stand out with gleaming
#   crown caps & glass specular glints! Front face has an arched hand-grip cutout,
#   molded vertical plastic ribs, brewery badge, and 2px right shadow bevel.
# - Lower crate (x=2..14, y=17..29): deep vermilion-red molded plastic, shifted 1px RIGHT!
#   Peeking lit top-right rim at x=13..14, deep overhang cast shadow from upper crate,
#   arched dark hand-grip slot, crisp vertical ribs with bottle glints, and cast shadow.
# =============================================================================
BEER_CRATES_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & deep crate interior cavity
    "D": ("darkwood", 1),   # #22141c recessed interior / hand-grip cavity
    "S": ("asphalt", 0),    # #1c1a2c ground shadow soft edge
    # Golden-yellow upper plastic crate
    "Y": ("yellow", 5),     # #f8eca0 top-left specular yellow rim
    "y": ("yellow", 4),     # #ecd060 bright yellow plastic face / rib ridge
    "m": ("yellow", 3),     # #d4ac38 mid golden yellow plastic
    "d": ("yellow", 2),     # #aa8024 shaded yellow right bevel
    "u": ("yellow", 1),     # #7a5420 deep yellow vertical rib groove
    "o": ("yellow", 0),     # #4a3020 dark yellow cell divider inside rim
    # Vermilion-red lower plastic crate
    "R": ("red", 5),        # #ee9a6a top-left red catchlight
    "r": ("red", 4),        # #d86a44 bright vermilion rib highlight
    "e": ("red", 3),        # #b84434 rich red midtone plastic
    "a": ("red", 2),        # #8e2a30 shaded red right bevel
    "n": ("red", 1),        # #641a30 deep red vertical rib groove
    "x": ("red", 0),        # #3a1030 dark overhang & inner red shadow
    # Peeking glass beer bottles & metallic crown caps
    "C": ("cream", 6),      # #faf3dc gleaming metallic crown cap highlight
    "c": ("steel", 5),      # #a8aeb0 silver bottle cap edge
    "A": ("orange", 4),     # #e8a448 amber beer bottle glass glint
    "B": ("floorwood", 3),  # #a4662c warm brown beer bottle glass
    "b": ("floorwood", 1),  # #5c3020 deep brown bottle glass shadow
    "G": ("green", 5),      # #a0dca0 emerald glass specular glint
    "g": ("green", 3),      # #3c9858 emerald green beer bottle body
    "f": ("green", 1),      # #164838 dark emerald bottle glass
    "W": ("white", 5),      # #f2eeea tiny crate brewery sticker accent
}

BEER_CRATES_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKK...",  # 02 chamfered upper crate back outline (x=2..12)
    ".KYYYYyyyyymmdK.",  # 03 bright 3/4 inner back rim of yellow crate (x=1..14 -> keep x=1..13!)
    ".KyCKGCKCAKCGdK.",  # 04 4 distinct bottle caps/tips standing in dark pockets!
    ".KyABKggKABKgfdK",  # 05 -> normalize width cleanly below to x=1..13!
    ".KyBbogfoBbodK..",  # 06
    ".KYYyyyyyyymmdK.",  # 07
    ".KymmmmmmmmduK..",  # 08
    ".KymuKKKKumduK..",  # 09
    ".KymKDDDDKymduK.",  # 10
    ".KymyYYYYmymduK.",  # 11
    ".KyuyymuyyWmduK.",  # 12
    ".KyuyymuyyemduK.",  # 13
    ".KyuyymuyymuduK.",  # 14
    ".KymmmmmmmmduK..",  # 15
    ".KKKKKKKKKKKK...",  # 16
    "..KxxxxxxxxrRK..",  # 17
    "..KRrrreeeeaanK.",  # 18
    "..KrenKKKKneanK.",  # 19
    "..KreKDDDDKeanK.",  # 20
    "..KrerRRRRreanK.",  # 21
    "..KrnreneeneanK.",  # 22
    "..KrnreneeneanK.",  # 23
    "..KrbreneGbeanK.",  # 24
    "..KrnreneeneanK.",  # 25
    "..KrnreneeneanK.",  # 26
    "..KreeeeeeeaanK.",  # 27
    "..KnaaaaaaaannKS",  # 28
    "..KKKKKKKKKKKKKS",  # 29
    "...KKKKKKKKKKKS.",  # 30
    "................",  # 31
]
# Clean exact x=1..13 upper crate (13px wide) + x=2..14 lower crate (13px wide, +1px right stagger):
BEER_CRATES_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKK...",  # 02 chamfered top-back edge of yellow crate (x=2..12)
    ".KYYYYyyyyymdK..",  # 03 gleaming 3/4 inner back rim (x=1..13)
    ".KyCKCKCKCKmdK..",  # 04 4 metallic bottle crown caps poking up inside dark cavity!
    ".KyAKgKAKgKmdK..",  # 05 alternating amber (A) & emerald (g) bottle necks with glints!
    ".KybBfgbBfdudK..",  # 06 4 bottle shoulders separated by dark plastic dividers (o/f/b)
    ".KYYyyyyyymmdK..",  # 07 crisp 3/4 front top lip of golden-yellow crate!
    ".KymmmdddmmduK..",  # 08 beveled under-lip molding
    ".KymuKKKKumduK..",  # 09 upper arch of dark recessed hand-grip slot
    ".KymKbDDfKymduK.",  # 10 -> keep x=1..13!
    ".KymyYYYYmymduK.",  # 11
    ".KyuyymuyyWmduK.",  # 12
    ".KyuyymuyyemduK.",  # 13
    ".KyuyymuyymuduK.",  # 14
    ".KymmmmmmmmduK..",  # 15
    ".KKKKKKKKKKKKKK.",  # 16 seam + lower red crate's right rim peeking out at x=13..14!
    "..KxxxxxxxxxRrK.",  # 17 deep overhang shadow from upper crate + lit right red rim!
    "..KRrrrreeeeaanK",  # 18 lower red crate 3/4 front top lip (x=2..15 -> keep x=2..14!)
    "..KeeeKKKKeeaanK",  # 19
    "..KreKDDDDKeaanK",  # 20
    "..KrerRRRRreeanK",  # 21
    "..KrnreneeneaanK",  # 22
    "..KrnreneeneaanK",  # 23
    "..KrbreneGbeaanK",  # 24
    "..KrnreneeneaanK",  # 25
    "..KrnreneeneaanK",  # 26
    "..KreeeeeeeeaanK",  # 27
    "..KnaaaaaaaannKS",  # 28
    "...KKKKKKKKKKKKS",  # 29
    "....KKKKKKKKKKS.",  # 30
    "................",  # 31
]
# Precision-align every row of upper crate (x=1..13) and lower crate (x=2..14):
BEER_CRATES_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKK...",  # 02 upper crate back rim (x=2..12)
    ".KYYYYyyyyymdK..",  # 03 bright inner back rim (x=1..13)
    ".KyCcKCcKCcmdK..",  # 04 3 gleaming 2px crown caps centered on each bottle in dark cavity!
    ".KyABKGgKABmdK..",  # 05 3 distinct bottles (amber AB, emerald Gg, amber AB) + dark gaps!
    ".KybBogfobBduK..",  # 06 rich glass bottle shoulders + dark molded cell dividers (o)
    ".KYYyyyyyymduK..",  # 07 crisp 3/4 front top lip of upper yellow crate!
    ".KymmmdddmmduK..",  # 08 front lip under-bevel
    ".KymKKKKKKmduK..",  # 09 recessed dark hand-grip slot top
    ".KymKbDKgKmduK..",  # 10 dark hand-grip slot showing bottle glass inside!
    ".KymyYYYYmmduK..",  # 11 bright lower catchlight edge of grip cutout
    ".KyuyymuyWmduK..",  # 12 vertical molded ribs + white/red brewery label (W)
    ".KyuyymuyemduK..",  # 13 vertical molded ribs + red accent on badge (e)
    ".KyuyymuymuduK..",  # 14 vertical molded plastic ribs
    ".KymmmmmmmmduK..",  # 15 sturdy bottom rim of upper yellow crate
    ".KKKKKKKKKKKKK..",  # 16 seam between crates (x=1..13)
    "..KxxxxxxxxxrRK.",  # 17 upper-crate overhang cast shadow + lit red right rim (x=2..14)!
    "..KRRrrreeeeanK.",  # 18 lower red crate beveled front top rim (x=2..14)
    "..KreeKKKKeeanK.",  # 19 upper arch around lower hand-grip cutout
    "..KreKDDDDKeanK.",  # 20 recessed dark hand-grip cutout on lower red crate
    "..KrerRRRRreanK.",  # 21 bright bottom lip of lower hand-grip cutout
    "..KrnreneeneanK.",  # 22 molded vertical plastic ribs & deep grooves
    "..KrnreneeneanK.",  # 23 molded vertical plastic ribs
    "..KrbreneGbeanK.",  # 24 amber & green bottle bellies glinting inside vent slots!
    "..KrnreneeneanK.",  # 25 molded vertical plastic ribs
    "..KrnreneeneanK.",  # 26 molded vertical plastic ribs
    "..KreeeeeeeaanK.",  # 27 thick molded base flange
    "..KnaaaaaaannnKS",  # 28 heavy skid base + right drop shadow
    "..KKKKKKKKKKKKKS",  # 29 grounded bottom outline (x=2..14)
    "...KKKKKKKKKKKS.",  # 30 crisp floor cast shadow
    "................",  # 31
]


# =============================================================================
# 2. jp-in-as-item-toolbox (16x16)
# Vintage Japanese barn-roof red steel toolbox (modeled on fs-p0-crate.png):
# - True 3/4 top plane (y=2..6): red lid wraps BEHIND and IN FRONT of the central
#   chrome/steel carry handle (y=1..4, x=5..10), giving unmistakable 3D depth!
# - Bright top-left specular crease on the pitched lid front edge (y=6), chipped
#   grey steel & warm orange-brown rust mottling on lid & lower corner
# - Dark overhang seam (y=7..8) with 2 gleaming brass toggle latches (x=4, x=11)
# - Embossed front stiffening rib, chamfered corners & grounded shadow (y=15).
# =============================================================================
TOOLBOX_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & cast shadow
    "D": ("darkwood", 0),   # #140c14 deepest under-lid shadow
    "S": ("asphalt", 0),    # #1c1a2c soft shadow tail
    # Steel handle & chipped bare metal
    "H": ("steel", 6),      # #cdd2d0 bright chrome/steel handle glint
    "h": ("steel", 4),      # #848a92 mid steel handle post / corner rivet
    "s": ("steel", 3),      # #646874 exposed bare metal chip
    "g": ("steel", 1),      # #30303f dark steel bracket
    # Red painted steel body
    "R": ("red", 5),        # #ee9a6a bright top-left specular red paint
    "r": ("red", 4),        # #d86a44 lit red paint
    "e": ("red", 3),        # #b84434 midtone red steel
    "a": ("red", 2),        # #8e2a30 shaded red slope / right bevel
    "n": ("red", 1),        # #641a30 dark red shadow bevel
    "x": ("red", 0),        # #3a1030 deep lid recess / handle cast shadow
    # Brass toggle latches
    "B": ("yellow", 5),     # #f8eca0 brass latch specular glint
    "b": ("yellow", 3),     # #d4ac38 warm brass latch body
    "c": ("yellow", 1),     # #7a5420 dark brass latch clasp
    # Rust & weathered mottling
    "u": ("floorwood", 2),  # #804818 warm orange-brown rust
    "w": ("wood", 3),       # #633f2e dark flaky rust patch
    "m": ("wood", 2),       # #4a2e2c deep rusted corner grime
}

TOOLBOX_ROWS = [
    "................",  # 00
    ".....KKKKKK.....",  # 01 top outline of central steel D-handle rising above lid
    "..KKKhHHHHgKKK..",  # 02 chamfered back lid edge + gleaming chrome handle bar!
    ".KRRrKxxxxKreaK.",  # 03 3/4 red lid behind/beside handle + dark gap under handle!
    ".KRrrgxxxxguwaK.",  # 04 handle mount brackets (g) + rust spot (uw) on right lid
    ".KRRRRrrrrreanK.",  # 05 bright 3/4 pitched front ridge of red steel lid!
    ".KrrrsweeaaaanK.",  # 06 lower lid bevel with chipped steel + rust (sw)
    ".KxxxBxxxxBxxxK.",  # 07 lid overhang seam + upper gleam of 2 brass latches!
    ".KDDDbDDDDbDDDK.",  # 08 deep lid split shadow + brass toggle latch bodies
    ".KreecreeeceaaK.",  # 09 upper front wall + lower brass latch clasps (c)
    ".KrRRRRrrreeanK.",  # 10 embossed horizontal stiffening rib across front face
    ".KreeeeewueaanK.",  # 11 lower front wall with weathered rust patch (wu)
    ".KhaaaanwmmaanK.",  # 12 left steel corner scuff (h) + rusted right corner (wmm)
    ".KnnnnnnnnnmngK.",  # 13 dark bottom steel flange & corner bumper
    "..KKKKKKKKKKKKK.",  # 14 chamfered bottom outline
    "...KKKKKKKKKKKS.",  # 15 crisp floor cast shadow
]


# =============================================================================
# 3. jp-in-as-item-photo-box (16x16)
# Vintage navy-blue embossed biscuit tin with slightly askew lid & peeking photo:
# - Clean, smooth metallic navy 3/4 lid (x=1..13, y=2..7, shifted 1px LEFT) with
#   diagonal top-left metallic sheen & subtle antique gold border line
# - Under the propped-ajar right front corner of the lid (y=6..10, x=9..14), a
#   crisp angled white-bordered photograph corner juts out cleanly over the dark
#   interior gap (kuro[0]) and casts a 1px shadow onto the navy tin body!
# =============================================================================
PHOTO_BOX_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & dark ajar gap inside tin
    "S": ("asphalt", 0),    # #1c1a2c soft ground shadow tail
    # Metallic navy-blue tin
    "L": ("blue", 5),       # #a0c0e0 bright metallic specular sheen on navy tin
    "l": ("navy", 5),       # #8690c4 soft metallic navy highlight
    "N": ("navy", 4),       # #5a68a8 lit navy tin
    "n": ("navy", 3),       # #3a468c midtone navy tin
    "d": ("navy", 2),       # #262e6c shaded navy tin
    "v": ("navy", 1),       # #181c4c dark navy right bevel
    "z": ("navy", 0),       # #0e1030 deep lid-overhang & photo drop shadow
    # Subtle embossed vintage gold pinstripe on tin
    "G": ("cream", 4),      # #e4d6a8 pale gold lid pinstripe glint
    "g": ("yellow", 2),     # #aa8024 muted vintage gold trim
    "t": ("straw", 1),      # #5f5230 shaded antique gold stripe
    # Peeking glossy photograph corner (crisp angled rectangle corner)
    "W": ("white", 6),      # #fcfaf4 crisp white photo border
    "w": ("coolwhite", 4),  # #dde2e8 shaded white photo border edge
    "P": ("tile", 4),       # #7088a0 faded sky/portrait tone inside photo corner
    "p": ("cha", 3),        # #77423a warm sepia figure/roof inside photo corner
}

PHOTO_BOX_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKK...",  # 02 chamfered askew upper lid (shifted 1px left: x=1..13)
    ".KLLllNNNNnndK..",  # 03 smooth diagonal metallic sheen on 3/4 navy lid
    ".KlNnGGGGggndK..",  # 04 subtle embossed gold pinstripe along inner lid
    ".KlLNnnnnngndKK.",  # 05 smooth navy lid top + lower box right edge peeking (x=14)
    ".KlllNNNNdKWWwK.",  # 06 rolled lid lip on left + ajar gap (K) + white photo corner!
    ".KKKKKKKKKWPPwK.",  # 07 lid front overhang + angled glossy photo jutting over rim!
    "..KzzzzzzKWpWwK.",  # 08 deep lid shadow + tilted photo corner overlapping front!
    "..KznnnnnnWWzvvK",  # 09 -> keep x=2..14 cleanly!
    "..KNnnnnnnzzdvK.",  # 10
    "..KNggggggtttvK.",  # 11
    "..KndddddddvvvK.",  # 12
    "..KvvvvvvvvvvvK.",  # 13
    "...KKKKKKKKKKKK.",  # 14
    "....KKKKKKKKKKS.",  # 15
]
PHOTO_BOX_ROWS[9] = "..KznnnnnnWWzvK."
PHOTO_BOX_ROWS[10] = "..KNnnnnnnzzdvK."


# =============================================================================
# 4. jp-in-fd-lantern (16x16, place: "roof")
# Izakaya red paper chochin lantern:
# - Authentic tall vertical barrel-oval chochin proportion (10-12px wide x 12px tall
#   paper body, NOT a squat sphere!)
# - Top iron hanging hook (y=0) + black-lacquered wood upper/lower collars (y=1, y=14)
# - Traditional white decorative collar band with black crest marks at top shoulder
# - Bold, saturated izakaya vermilion-crimson body with curved horizontal bamboo ribs,
#   a focused incandescent amber-gold inner candle core, and a crisp vertical
#   brush-ink kanji column down the glowing front!
# =============================================================================
LANTERN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & lacquered rim
    "M": ("maple", 0),      # #2c1024 deep crimson-black contour
    # Hanging hook & wooden collars
    "H": ("steel", 5),      # #a8aeb0 iron eave hook glint
    "h": ("kuro", 2),       # #2f2e42 dark iron / lacquer sheen
    "W": ("wood", 3),       # #633f2e warm lacquered wood collar highlight
    "w": ("darkwood", 2),   # #331e22 dark lacquered wood collar
    # Glowing red chochin paper & bamboo ribs
    "Y": ("yellow", 5),     # #f8eca0 focused incandescent inner bulb/candle pinpoint
    "O": ("orange", 5),     # #f6cc7c bright warm amber center glow
    "o": ("orange", 4),     # #e8a448 warm glowing orange-red transition
    "R": ("red", 4),        # #d86a44 bright lit vermilion paper
    "r": ("red", 3),        # #b84434 saturated classic izakaya red paper
    "a": ("red", 2),        # #8e2a30 crimson bamboo rib crease / right curve
    "n": ("red", 1),        # #641a30 deep crimson right/bottom shadow
    "x": ("red", 0),        # #3a1030 deepest crimson edge
    # Traditional white decorative shoulder band & kanji ink
    "C": ("cream", 6),      # #faf3dc glowing warm-white shoulder stripe
    "c": ("cream", 4),      # #e4d6a8 shaded warm-white stripe on right curve
    "I": ("darkwood", 1),   # #22141c bold brush kanji ink stroke
    "T": ("yellow", 3),     # #d4ac38 golden bottom cord / tassel accent
}

LANTERN_ROWS = [
    ".......KH.......",  # 00 iron eave hanging hook
    ".....KKWWwKK....",  # 01 3/4 upper black-lacquered wood rim
    "....KCCICcKcK...",  # 02 traditional white shoulder band with dark crest marks
    "...KMRRoOoraMK..",  # 03 upper red paper taper
    "..KMRaaaooaanMK.",  # 04 horizontal bamboo rib #1 (curved crimson crease)
    "..KMRRoOIOoranM.",  # 05 upper-mid red pleat + glowing core + top kanji stroke (I)
    "..KMRoOYIYOraanM",  # 06 -> keep symmetric width x=2..13 (12px wide tall barrel!):
    "..KMRaaIoOaanMK.",  # 07
    "..KMRRoOIOoranM.",  # 08
    "..KMRroOOOraanM.",  # 09
    "..KMRaaarraanMK.",  # 10
    "...KMRrrrraanMK.",  # 11
    "...KMraaaannxMK.",  # 12
    "....KMrCCccaMK..",  # 13 lower white trim stripe at base of paper
    ".....KKWwwKK....",  # 14 3/4 lower black-lacquered wood cap
    ".......KTn......",  # 15 small golden-red hanging cord & tassel tip
]
# Symmetric 12px-wide (x=2..13) tall barrel chochin with subtle pleated ribs:
LANTERN_ROWS = [
    ".......KH.......",  # 00 iron hanging hook
    ".....KKWWwKK....",  # 01 3/4 upper black-lacquered wood collar (x=5..11)
    "....KMCICccaMK..",  # 02 white upper shoulder band with crest mark (x=4..13)
    "...KMRRoOoraaMK.",  # 03 upper crimson paper curve (x=3..14)
    "..KMRaaaooaaanMK",  # 04 bamboo rib #1 crease
    "..KMRRoOIOoranMK",  # 05 full red body + warm glow + upper kanji brush stroke (I)
    "..KMRoOYIYOraanK",  # 06 incandescent center heart + middle kanji stroke
    "..KMRaaaoIaaanMK",  # 07 bamboo rib #2 crease + kanji flick
    "..KMRRoOIOoranMK",  # 08 lower kanji character stroke (I) in warm glow
    "..KMRroOOOraanMK",  # 09 warm lower glow transitioning to rich red
    "..KMRaaarraaanMK",  # 10 bamboo rib #3 crease
    "...KMRrrrraanMK.",  # 11 lower crimson paper taper (x=3..14)
    "....KMrCCccaMK..",  # 12 lower white trim band (x=4..13)
    ".....KKWwwKK....",  # 13 3/4 lower black-lacquered wood collar (x=5..11)
    "......KKKKK.....",  # 14 bottom ring cap
    ".......KT.......",  # 15 golden tassel tip
]


# =============================================================================
# 5. jp-in-fr-counter-stool (16x16)
# Retro Showa gyudon/ramen shop swivel counter stool:
# - Plush 12px-wide round oxblood-chestnut vinyl cushion (y=1..7, x=2..13)
#   with 4px 3/4 elliptical top, glossy vinyl crescent glare, center tuft dimple,
#   pale retro piping seam (y=5), and 2px thick cushioned drum wall (y=6..7)
# - Gleaming chrome center post (x=7..8) cleanly separated from the 3/4 circular
#   tubular chrome footrest ring (y=10..11, x=4..11) & conical chrome floor base!
# =============================================================================
STOOL_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & floor shadow
    "k": ("kuro", 1),       # #201e30 dark metal contour separating ring & post
    "S": ("asphalt", 0),    # #1c1a2c soft floor shadow edge
    # Oxblood / chestnut vinyl-leather padded seat
    "H": ("cedar", 6),      # #e6c898 glossy vinyl top-left specular crescent
    "L": ("floorwood", 5),  # #dcb070 bright lit warm leather
    "l": ("floorwood", 3),  # #a4662c supple midtone chestnut vinyl
    "c": ("brick", 3),      # #893437 rich Showa oxblood-brown vinyl mid-shadow
    "m": ("cha", 3),        # #77423a shaded leather / center button dimple
    "d": ("brick", 2),      # #6b2c2b deep oxblood leather side drum
    "w": ("cha", 1),        # #3d1f30 dark leather right side shadow
    "p": ("cedar", 5),      # #d2ac78 retro pale vinyl piping seam highlight
    # Chrome post, footrest ring & weighted base
    "W": ("coolwhite", 5),  # #eef2f2 mirror-chrome specular highlight
    "C": ("steel", 6),      # #cdd2d0 bright chrome metal
    "s": ("steel", 5),      # #a8aeb0 mid-bright steel
    "g": ("steel", 3),      # #646874 shaded steel cylinder right side
    "z": ("steel", 1),      # #30303f dark steel base shadow
}

STOOL_ROWS = [
    "................",  # 00
    "....KKKKKKKK....",  # 01 wide rounded top contour of 3/4 circular seat
    "..KKHHHLLLllKK..",  # 02 glossy top-left vinyl crescent glare
    ".KHHllllmmcccmK.",  # 03 plush 3/4 elliptical leather top + subtle tuft dimple (mm)
    ".KLlllllccccmwK.",  # 04 smooth supple vinyl top plane shading right
    ".KppppppccccmwK.",  # 05 pale retro vinyl piping along front rim of cushion
    ".KddddddmmmmwwK.",  # 06 thick 2px padded cushion drum wall (upper row)
    "..KKddddmmwwKK..",  # 07 padded cushion drum wall (lower row curving in)
    ".....kKWCgKk....",  # 08 under-seat swivel flange
    "......kWCgk.....",  # 09 upper chrome center post
    "....ksKWCgKzk...",  # 10 back arc of footrest ring tucking behind chrome post
    "...kCCWWWWssgk..",  # 11 gleaming front tubular chrome footrest ring!
    "......kWCgk.....",  # 12 lower chrome center post below ring
    "....kKCWWsgzKk..",  # 13 conical chrome weighted base upper slope
    "...KCCssggzzzK..",  # 14 weighted circular steel base rim on floor
    "....KKKKKKKKKKS.",  # 15 crisp elliptical floor cast shadow
]


# =============================================================================
# 6. jp-in-fd-register (16x32)
# Izakaya wooden checkout podium & retro Showa electronic cash register:
# - Upper (y=2..14): Retro cream-beige cash register with crisp dark tear-bar
#   separating the white receipt paper roll (left) from the cream body!
#   - Glowing green 7-segment LED turret (y=2..5)
#   - Sloped 3/4 keypad deck with dark key-well grid framing tactile white
#     number keys + teal subtotal & red total keys (y=7..11)
#   - Steel-slotted cash drawer with keylock (y=12..14)
# - Middle (y=14..18): Warm cedar/hinoki 3/4 counter top overhang + bullnose lip
# - Lower (y=19..30): Recessed vertical cedar wood-slat front panel with rich
#   wood grain, deep overhang shadow, dark toe-kick & floor cast shadow (y=31).
# =============================================================================
REGISTER_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & floor shadow
    "k": ("kuro", 1),       # #201e30 dark display bezel & receipt printer slot
    "S": ("asphalt", 0),    # #1c1a2c soft floor shadow edge
    # LED display & receipt roll
    "G": ("green", 5),      # #a0dca0 bright glowing green LED digit
    "g": ("green", 3),      # #3c9858 mid green LED glow
    "e": ("green", 0),      # #0e2a2c dark recessed LED screen glass
    "W": ("white", 6),      # #fcfaf4 crisp white receipt paper highlight
    "w": ("coolwhite", 4),  # #dde2e8 shaded receipt roll / crisp white keycaps
    "q": ("concrete", 2),   # #706a80 printed receipt text lines / key shadow
    # Retro cream-beige register body & colored keys
    "C": ("cream", 6),      # #faf3dc bright cream plastic specular ridge
    "c": ("cream", 5),      # #f2e8c4 lit cream register housing
    "m": ("cream", 3),      # #cdbd92 warm midtone retro beige housing
    "a": ("cream", 2),      # #ab9a78 shaded beige side bevel
    "n": ("cream", 1),      # #857466 dark beige key-well recess & right bevel
    "R": ("red", 4),        # #d86a44 red TOTAL key cap
    "T": ("teal", 4),       # #6cbca0 teal SUBTOTAL key cap
    "M": ("steel", 6),      # #cdd2d0 gleaming silver cash drawer lock glint
    "s": ("steel", 2),      # #484a58 dark metal drawer slot / tear bar
    # Warm cedar / hinoki wooden counter podium
    "H": ("cedar", 6),      # #e6c898 bright cedar counter bullnose highlight
    "L": ("cedar", 5),      # #d2ac78 lit cedar counter top surface
    "l": ("cedar", 4),      # #b88e5c mid-bright cedar wood
    "u": ("wood", 5),       # #9b6f44 warm wood plank midtone
    "b": ("wood", 4),       # #7e5536 wood grain & slat recessed groove
    "d": ("wood", 3),       # #633f2e shaded wood right stile
    "v": ("wood", 2),       # #4a2e2c deep wood shadow groove
    "z": ("darkwood", 1),   # #22141c deep counter under-lip shadow & toe-kick
}

REGISTER_ROWS = [
    "................",  # 00
    "................",  # 01
    ".....KKKKKKKK...",  # 02 top outline of clerk/customer LED display turret
    "....KkeeGGegkK..",  # 03 glowing green LED price digits in dark screen!
    "...KKkeGeGegkK..",  # 04 receipt tip starting left + lower LED digits
    "..KWWwKssssskK..",  # 05 crisp white receipt paper curling out of dark slot!
    "..KWqwKccmmmaK..",  # 06 printed receipt paper framed cleanly by dark bezel (K)!
    "..KkkkKnnnnnaK..",  # 07 dark printer tear-bar + recessed top of keypad well!
    "..KcmnWwWwnTaK..",  # 08 sloped 3/4 keypad row 1 (crisp white keys + teal key T)
    "..KcmnwqwqnTaK..",  # 09 keycap fronts + dark key-well separation
    "..KcmnWwWwnRRK..",  # 10 -> keep right outline at x=13: '..KcmnWwWwRRaK..'
    "..KCCCCccccmaK..",  # 11 crisp front knuckle ridge of sloped register console
    "..KnnnnnnnnnaK..",  # 12 recessed horizontal seam above cash drawer
    "..KccmsssmMmaK..",  # 13 cash drawer front with coin/bill seam (sss) & lock (M)
    ".KLKKKKKKKKKKlK.",  # 14 register base sitting on wider 3/4 cedar counter top!
    ".KHLzzzzzzzzllK.",  # 15 dark contact shadow of register on wood counter top
    ".KHLLLLLLLLlldK.",  # 16 visible 3/4 cedar wood counter top surface
    ".KHHHHHLLLLlldK.",  # 17 overhanging cedar bullnose front lip (bright top edge)
    ".KllllluuuuudvK.",  # 18 bullnose lip lower thickness
    "..KzzzzzzzzzzK..",  # 19 deep overhang eave shadow under counter top!
    "..KluubluubldvK.",  # 20 framed cedar front with vertical tongue-and-groove slats
    "..KluubluubldvK.",  # 21 warm cedar wood grain
    "..KlubbluubldvK.",  # 22 organic wood knot/grain detail (bb)
    "..KluubluubldvK.",  # 23 vertical slats
    "..KluublubbldvK.",  # 24 subtle grain variation on right slat
    "..KluubluubldvK.",  # 25 lower slat section
    "..KluubluubldvK.",  # 26 lower slat section
    "..KluuuuuuuddvK.",  # 27 sturdy bottom wooden frame rail
    "..KddddddddvvvK.",  # 28 lower rail bevel
    "..KzzzzzzzzzzK..",  # 29 recessed dark wooden toe-kick plinth
    "..KKKKKKKKKKKKK.",  # 30 grounded base outline
    "...KKKKKKKKKKKS.",  # 31 crisp floor cast shadow
]
REGISTER_ROWS[10] = "..KcmnWwWwRRaK.."


# =============================================================================
# 7. jp-in-fd-stockpot (16x32)
# Commercial ramen broth stainless zundou stockpot on heavy-duty gas stove:
# - Soft grey-white rising steam curls (y=0..2, 100% binary alpha=255)
# - Hooked stainless soup ladle resting diagonally out of the right rim (y=1..5)
# - Hefty 14px-wide commercial zundou cylinder (x=1..14) with riveted loop
#   handles (x=0, x=15 at y=10..12) and 6px 3/4 elliptical open top (y=3..8)
#   filled with bubbling creamy tonkotsu broth, golden oil droplets & green negi!
# - Full vertical cylindrical studio-metal specular reflection across pot wall
# - Cast-iron burner trivet + glowing cyan-blue & orange gas flames (y=19..20)
# - Stainless commercial gas gonro (y=21..30) with 2 red-dotted rotary knobs!
# =============================================================================
STOCKPOT_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, cast-iron grate & floor shadow
    "k": ("kuro", 1),       # #201e30 dark metal / knob dial
    "S": ("asphalt", 0),    # #1c1a2c soft floor shadow edge
    "i": ("asphalt", 2),    # #3a3848 cast-iron grate highlight
    # Steam & Stainless Steel cylinder ramp
    "p": ("coolwhite", 4),  # #dde2e8 soft bright steam curl
    "q": ("coolwhite", 3),  # #c4cad6 airy mid-grey steam wisp
    "W": ("coolwhite", 5),  # #eef2f2 mirror stainless vertical specular band
    "C": ("steel", 6),      # #cdd2d0 bright brushed stainless steel
    "s": ("steel", 5),      # #a8aeb0 mid-bright stainless steel
    "m": ("steel", 4),      # #848a92 midtone stainless steel
    "g": ("steel", 3),      # #646874 core shadow / reflected bounce steel
    "d": ("steel", 2),      # #484a58 deep steel cylinder shadow & stove recess
    "z": ("steel", 1),      # #30303f darkest steel edge
    # Simmering creamy ramen tonkotsu broth
    "B": ("cream", 6),      # #faf3dc bubbling broth foam highlight
    "b": ("cream", 5),      # #f2e8c4 creamy milky tonkotsu broth surface
    "t": ("cream", 4),      # #e4d6a8 shaded broth near inner pot wall
    "Y": ("yellow", 4),     # #ecd060 golden aromatic fat droplet on broth
    "N": ("foliage", 5),    # #73b83e floating green negi / leek fleck in broth
    # Gas burner flames & stove indicator accents
    "F": ("glass", 6),      # #c4e0e4 hot cyan-white inner gas flame core
    "f": ("blue", 5),       # #a0c0e0 blue gas burner flame tongue
    "O": ("orange", 4),     # #e8a448 orange flame tip lick
    "R": ("red", 4),        # #d86a44 red flame-on indicator dot on rotary gas knob
}

STOCKPOT_ROWS = [
    ".....q....q.....",  # 00 airy rising steam tips
    "....pq...pq.KCK.",  # 01 soft steam curls + hooked tip of stainless soup ladle!
    ".....q.....KCK..",  # 02 ladle shaft angling down into pot
    "..KKKKKKKKKWCmK.",  # 03 3/4 elliptical pot back rim + ladle shaft
    ".KCWWssssmmWCgK.",  # 04 gleaming inner back stainless rim + ladle entering broth
    ".KWtBBbbYbbCWgK.",  # 05 simmering creamy tonkotsu broth + golden fat + ladle bowl
    ".KWbbBYbbNbtmgK.",  # 06 bubbling broth + green negi fleck (N) in deep 6px ellipse!
    ".KCWtttbbbttsgK.",  # 07 front broth meniscus curving against pot wall
    "..KCCWWWsssmgzK.",  # 08 gleaming 3/4 front rolled stainless lip of stockpot!
    ".KmWWCssmmgdgzK.",  # 09 upper pot shoulder below rolled rim (14px wide: x=1..14)
    "KKmWWCssmmgdgzKK",  # 10 riveted loop handles poking out (x=0, x=15) + steel sheen!
    "KCmWWCssmmgdgzgK",  # 11 sturdy side handles + mirror-bright vertical specular band
    "KKgWWWssssmdgzKK",  # 12 spun-metal horizontal crease + handle lower rivets
    ".KmWWCssmmgdgzK.",  # 13 hefty cylindrical brushed-stainless zundou body
    ".KmWWCssmmgdgzK.",  # 14 cylindrical stainless body (left bright -> core shadow -> bounce)
    ".KmWWCssmmgdgzK.",  # 15 cylindrical stainless body
    ".KgWWWssssmdgzK.",  # 16 lower spun-metal ring line
    ".KmWWCssmmgdgzK.",  # 17 lower pot wall
    "..KmWWCssmmgzK..",  # 18 curved bottom of stockpot resting in cast-iron trivet
    ".KiKifFOFfFfKiK.",  # 19 cast-iron burner prongs + glowing blue/orange gas flames!
    ".KiiKkfFFfOkiiK.",  # 20 heavy cast-iron burner deck cradling flames
    ".KCCCWWssssmgzK.",  # 21 commercial stainless stove 3/4 front bullnose lip
    ".KssddddddddgzK.",  # 22 recessed dark control panel top bevel
    ".KsdRkmsdRkmgzK.",  # 23 two chunky rotary gas knobs with red ON dots (Rk)!
    ".KsdkkdsdkkdgzK.",  # 24 lower half of rotary knobs
    ".KssddddddddgzK.",  # 25 recessed control bezel bottom
    ".KCCssssssssmzK.",  # 26 sturdy stainless lower stove apron
    ".KmmggggggggdzK.",  # 27 lower stove chassis bevel
    ".KKKKKKKKKKKKKK.",  # 28 bottom chassis outline of commercial gonro
    "..KCsK......KgzK",  # 29 heavy tubular stainless legs
    "..KKKKKKKK..KKKK",  # 30 grounded feet + deep under-stove shadow
    "...KKKKKKKKKKKS.",  # 31 crisp floor cast shadow
]


# =============================================================================
# 8. jp-in-as-debris (16x32)
# Collapsed abandoned-school ceiling plasterboard & splintered timber wreckage:
# - Cohesive pyramidal/diagonal collapsed rubble heap (wide, grounded 16px base
#   tapering up to jagged snapped cedar ceiling joists at y=5..15 — NEVER boxy!)
# - Diagonal fractured cedar joist jutting up-left with pale raw wood splinters
#   & bent nail, crossed by a second dark snapped timber lath on the right
# - Heavy overlapping fractured white/grey gypsum & acoustic-pinhole ceiling slabs
#   pinned together with chalky white snapped thickness edges & deep dark crevices
# - Detached plaster rubble shards settled on the floor + multi-lobed cast shadow.
# =============================================================================
DEBRIS_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, deep void crevices & cast shadow
    "I": ("ink", 0),        # #1a1226 deep ambient occlusion under tilted slabs
    "S": ("asphalt", 0),    # #1c1a2c outer ground shadow edge
    # Broken gypsum plasterboard & acoustic ceiling tile slabs
    "W": ("white", 5),      # #f2eeea chalky white freshly-snapped gypsum edge!
    "P": ("concrete", 6),   # #e6e2d0 bright lit plasterboard top face
    "p": ("concrete", 5),   # #cdc8ba dusty plasterboard midtone
    "c": ("concrete", 4),   # #b0aaa6 shaded acoustic tile / pinhole surface
    "g": ("concrete", 2),   # #706a80 acoustic tile pinhole / grey mortar side
    "d": ("concrete", 1),   # #544c68 dark tilted underside of concrete/plaster
    "z": ("concrete", 0),   # #3a3452 deep rubble shadow face
    # Splintered wooden ceiling joists & laths
    "F": ("cream", 5),      # #f2e8c4 pale raw splintered wood fibers at snap!
    "H": ("cedar", 6),      # #e6c898 bright splintered cedar edge
    "L": ("cedar", 4),      # #b88e5c lit 3/4 face of snapped wooden beam
    "u": ("wood", 5),       # #9b6f44 warm timber midtone
    "b": ("wood", 3),       # #633f2e shaded timber side face
    "v": ("wood", 2),       # #4a2e2c dark aged lath wood
    "w": ("darkwood", 1),   # #22141c deep crevice wood shadow
    "N": ("steel", 4),      # #848a92 bent rusty nail glinting in beam
}

DEBRIS_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "...KK.K.........",  # 05 jagged splintered tips of snapped ceiling joist!
    "..KFHKK.........",  # 06 raw pale wood fibers (FH) at broken beam tip
    "..KHLuK....KK...",  # 07 diagonal cedar joist + second snapped lath tip right
    "...KLubK..KFHKK.",  # 08 3/4 lit face & shaded side of joist + right lath
    "...KLNubK.KLubK.",  # 09 bent nail (N) glinting in beam + crossing right lath
    "....KLLubKKLbvK.",  # 10 beams converging into upper plaster heap
    "..KKKwLubKWWpKK.",  # 11 upper broken gypsum slab corner wedged against beam
    ".KWWpKLubKWPPpcK",  # 12 chalky white snapped gypsum edges flanking timber!
    ".KWPPpKbuKppcgpK",  # 13 dusty acoustic ceiling tile surfaces with pinholes (g)
    "..KWppcwKKpcgddK",  # 14 stepped fracture line across upper-right slab
    "..KddggIIIIggdzK",  # 15 deep dark overhang crevice (IIII) under upper slab!
    ".KKWWPPPpppKKdzK",  # 16 large tilted center-left gypsum slab overlapping mound
    "KWPPPPgppppcKvwK",  # 17 bright chalky top-left fracture + dusty acoustic tile
    "KWPpgppcgppcdLbK",  # 18 wide cohesive rubble mass + pinned wood lath end right!
    ".KWWppppccggdubK",  # 19 stepped chalky white thickness edge of tilted slab
    ".KddggggddzzKbvK",  # 20 thick broken slab cross-section & shadow pocket
    ".KHLuKKWWWWPPpcK",  # 21 lower-left snapped timber end + lower-right gypsum slab!
    "KHLubKWPppgppcgK",  # 22 splintered wood chunk pinned under right plaster slab
    "KLubwKWWpppccgdK",  # 23 wood grain + stepped white gypsum edge
    ".KbwzKIddggggdzK",  # 24 deep mortar & rubble underside shadow
    "..KIIKIIIzzzzzK.",  # 25 dark settled base crevices of main wreckage mound
    ".KKpK.KWWppccK..",  # 26 cleanly separated left plaster crumb + foreground slab
    "KWpcK.KWppcgdzK.",  # 27 detached left rubble chunk + foreground fractured slab
    "KgdK...KddggdzK.",  # 28 grounded slab thickness
    ".KKS...KKKKKKKK.",  # 29 main mound grounded bottom + left chunk shadow
    "........KKKKKKKS",  # 30 crisp floor cast shadow under foreground slab
    "................",  # 31
]


SPRITES: list[tuple[str, tuple[int, int], list[str], dict[str, tuple[str, int]]]] = [
    ("jp-in-fd-beer-crates", (16, 32), BEER_CRATES_ROWS, BEER_CRATES_LEGEND),
    ("jp-in-as-item-toolbox", (16, 16), TOOLBOX_ROWS, TOOLBOX_LEGEND),
    ("jp-in-as-item-photo-box", (16, 16), PHOTO_BOX_ROWS, PHOTO_BOX_LEGEND),
    ("jp-in-fd-lantern", (16, 16), LANTERN_ROWS, LANTERN_LEGEND),
    ("jp-in-fr-counter-stool", (16, 16), STOOL_ROWS, STOOL_LEGEND),
    ("jp-in-fd-register", (16, 32), REGISTER_ROWS, REGISTER_LEGEND),
    ("jp-in-fd-stockpot", (16, 32), STOCKPOT_ROWS, STOCKPOT_LEGEND),
    ("jp-in-as-debris", (16, 32), DEBRIS_ROWS, DEBRIS_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    spec_map = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if set(spec_map.keys()) != {sid for sid, _, _, _ in SPRITES}:
        raise RuntimeError("Sprite ID mismatch against spec.json!")

    for sid, size, rows, legend in SPRITES:
        if spec_map[sid] != size:
            raise ValueError(f"{sid}: spec size {spec_map[sid]} != grid size {size}")
        img = render_grid(rows, legend, ramps, size, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(HERE)} ({size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
