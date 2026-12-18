#!/usr/bin/env python3
"""
Gold-Standard Micro-Batch Generator for object-gen-v2 (Carbon Medium)
Batch: jp_city-b02 (10 items)
Palette: harness/object-gen-v2/palettes/fable-city.json (locked, pv=0, av=0, pure_black=0)

Every sprite is individually hand-crafted via explicit pixel grids (zero box34 /
framed_rect templates), enforcing Form-Class Physical-Depth 3/4 perspective,
top-left specular highlights -> textured midtones -> bottom-right bevel & cast shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / "jp_city-b02.json"
REPO_ROOT = (HERE / "../../../../..").resolve()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = HERE / "jp_city-b02_out"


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
# 1. jp-in-as-door-locked (16x48, w=1, h=3)
# Abandoned school wooden sliding door (hikido) wrapped in X-crossed rusted iron
# chains with a heavy tarnished brass padlock at the center.
# - 4px 3/4 wooden top lintel ledge + 1px front lip + deep overhang shadow
# - Door pushed slightly ajar (1px dark gap on left stile x=3) blocked by chains
# - Grimy upper transom glass panes with crack, lower vertical wood planks
# - Rusted iron chains bulging 1px around outer jambs in bold X-cross, converging
#   on a gleaming brass padlock with dark keyhole
# - Loose rusted chain tail draping down onto the bottom sliding track rail
# =============================================================================
DOOR_LOCKED_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline, ajar gap & keyhole
    "I": ("darkwood", 0),   # #140c14 deep lintel overhang & inner recess shadow
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Weathered cedar / school wood frame & panels
    "W": ("cedar", 5),      # #d2ac78 top-left wooden lintel front lip highlight
    "w": ("cedar", 4),      # #b88e5c lit 3/4 wooden top & stile catchlight
    "c": ("cedar", 3),      # #9a7048 mid warm cedar wood
    "u": ("wood", 4),       # #7e5536 aged wooden door plank midtone
    "d": ("wood", 3),       # #633f2e shaded wooden plank / grain
    "v": ("wood", 2),       # #4a2e2c dark recessed panel border / damp base
    "z": ("darkwood", 2),   # #331e22 deep dark wood groove / rail slot
    "p": ("stone", 3),      # #928484 dust layer on top lintel & threshold
    # Dirty frosted classroom transom glass
    "g": ("glass", 0),      # #0e1630 deep dark interior behind glass
    "G": ("glass", 1),      # #162a4a dark school window glass
    "t": ("glass", 2),      # #224868 dusty mid glass tone
    "T": ("glass", 3),      # #346a86 diagonal glass grime sheen
    "q": ("glass", 5),      # #86b8c8 hairline glass crack glint
    # Rusted iron chains (steel + rust corrosion)
    "M": ("steel", 5),      # #a8aeb0 metallic chain link specular glint & shackle
    "m": ("steel", 4),      # #848a92 dull iron chain link
    "s": ("steel", 2),      # #484a58 dark iron chain underside
    "R": ("rooftile", 4),   # #c67832 bright orange-rust crust on chain link
    "r": ("rooftile", 3),   # #a04a38 mid rust red-brown link
    "b": ("brick", 2),      # #6b2c2b deep dark rust link shadow
    # Tarnished brass padlock
    "Y": ("yellow", 5),     # #f8eca0 bright brass padlock top-left gleam
    "y": ("yellow", 4),     # #ecd060 lit brass padlock face
    "a": ("yellow", 3),     # #d4ac38 mid tarnished brass
    "o": ("yellow", 2),     # #aa8024 shaded brass right/bottom bevel
    "n": ("yellow", 1),     # #7a5420 dark brass outline inner edge
}

DOOR_LOCKED_ROWS = [
    "................",  # 00
    "................",  # 01
    "..KKKKKKKKKKKK..",  # 02 chamfered back edge of 3/4 wooden door lintel
    ".KwwcpcccppccdK.",  # 03 4px 3/4 top wooden lintel with dust (p)
    ".KwccccpccccddK.",  # 04
    ".KwcccccccuuddK.",  # 05
    ".KWWWWwwwwcccuK.",  # 06 1px bright front lip of lintel
    ".KIIIIIIIIIIIIK.",  # 07 deep lintel shadow & upper sliding groove
    ".KwcKwwwwwwwwdK.",  # 08 ajar gap at x=3 (K); sliding door frame x=4..13
    ".KwcKwGGGwGGtdK.",  # 09 upper glass panes (x=5..8, mullion x=9, x=10..12)
    ".KwcKwGtGwGTqdK.",  # 10 dirty glass sheen & crack (q)
    ".KwcKwGGgwGqGdK.",  # 11 crack across right glass pane
    "KKmRKwGtgwGGGdKK",  # 12 upper chain wrap collars around outer jambs
    "KMRsKmRGGwGGMRsK",  # 13 protruding chain wrap links at x=0 & x=15
    ".KbsKwMRGwGmRbK.",  # 14 bold upper X-chain arms crossing glass!
    ".KwcKwKmRwMRGdK.",  # 15 iron+rust links angling inward over dark glass
    ".KwcKwGKMRmKGdK.",  # 16 X-arms meeting above center rail
    ".KwcKwGtKmRKtdK.",  # 17 central chain knot
    ".KwcKwGGKMRKgdK.",  # 18 chain link dropping to padlock shackle
    ".KwcKwwwwrbwwwK.",  # 19 wooden mid-rail of sliding door
    ".KwcKcuuKMMKudK.",  # 20 steel padlock shackle (MM) clamping X-chain center!
    ".KwcKczuKmsKudK.",  # 21 shackle legs + recessed door pull (z) at x=6
    ".KwcKczKYYYYKdK.",  # 22 gleaming brass padlock top bevel!
    ".KwcKcuKYyyaKdK.",  # 23 tarnished brass padlock body
    ".KwcKcuKyaKaKdK.",  # 24 dark keyhole upper slot (K at x=10)
    ".KwcKcuKyoKoKdK.",  # 25 dark keyhole lower pin (K at x=10)
    ".KwcKcuKnoooKdK.",  # 26 shaded brass padlock bottom bevel
    ".KwcKwKmRKKmRwK.",  # 27 lower X-chain arms diverging outward from padlock!
    ".KwcKwMRKuwKmRK.",  # 28 lower wooden vertical panels (x=5..8, stile x=9, x=10..12)
    ".KwcKmRsKudKRsK.",  # 29 rusted chain links angling toward lower jambs
    ".KwcKRsKKudKKMRK",  # 30
    "KKmRKRbwKudKbRsK",  # 31 lower chain wrap around left & right jambs!
    "KMRsKbwvKudKvmRK",  # 32 1px chain bulge at x=0 & x=15
    ".KbsKcwvKdvKRbsK",  # 33 lower-right chain end continues downward as loose tail!
    ".KwcKcuvKdvKmbdK",  # 34 vertical plank grain in lower door panels
    ".KwcKcuvKdvKRsK.",  # 35 dangling rusted chain tail at x=12..13
    ".KwcKcdvKdvKmRK.",  # 36 chain tail hanging down right side
    ".KwcKcdvKdvKbsK.",  # 37
    ".KwcKdvvKvzKmRK.",  # 38 weathered damp dark wood near bottom of door
    ".KwcKvvzKvzKRsK.",  # 39
    ".KwcKzzzzzzKmRK.",  # 40 door bottom rail + dangling chain link
    ".KwpcppppppmRsK.",  # 41 3/4 dusty threshold track top surface
    ".KczzzzzmRMRbsK.",  # 42 sliding groove (z) with chain tail resting on rail!
    ".KWWwwwwcmRcuuKS",  # 43 1px front lip of wooden threshold with chain tip
    ".KvvvvvvvKbvvvKS",  # 44 threshold base riser
    ".KKKKKKKKKKKKKKS",  # 45 crisp dark grounded outline
    "..SSSSSSSSSSSSS.",  # 46 soft floor contact shadow
    "................",  # 47
]


# =============================================================================
# 2. jp-in-as-lab-bench-dusty (32x16, w=2, h=1, kind=floor)
# Abandoned 2-tile science room lab workbench:
# - Rusted swan-neck lab faucet (x=24..27, y=0..3) arching over recessed dark
#   square sink basin (x=21..28, y=3..6)
# - 6px parallel 3/4 black acid-resistant slate tabletop (y=2..7) + 1px front lip (y=8):
#   patchy grey dust, dried yellow-green/teal chemical stain (left), tipped broken
#   glass beaker & sparkling glass shards (center)
# - Weathered wooden double-cabinet base (y=9..14) with recessed handles & damp streaks
# =============================================================================
LAB_BENCH_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline, under-lip shadow & deep sink
    "I": ("darkwood", 0),   # #140c14 cabinet shadow & sink drain hole
    "S": ("asphalt", 0),    # #1c1a2c grounded floor shadow
    # Black slate / ebonite lab tabletop (NO #000000!)
    "b": ("kuro", 1),       # #201e30 deep charcoal slate shadow
    "t": ("kuro", 2),       # #2f2e42 dark slate tabletop base
    "T": ("kuro", 3),       # #414257 lit slate top-left & front lip midtone
    "L": ("kuro", 4),       # #575a6c slate front lip specular edge
    # Dust patches on black tabletop
    "p": ("concrete", 2),   # #706a80 settled grey dust layer
    "P": ("concrete", 3),   # #908a94 thicker pale dust patch
    # Dried chemical stains (acid green-ocher & oxidized teal)
    "m": ("moss", 2),       # #566432 dried dark chemical ring
    "M": ("moss", 4),       # #98a85e crusty yellow-green chemical residue
    "e": ("teal", 2),       # #20706c dried copper-sulfate teal stain
    "E": ("teal", 3),       # #3c9888 bright chemical crust edge
    # Sparkling broken glass beaker & shards
    "W": ("coolwhite", 5),  # #eef2f2 sharp glass shard specular sparkle!
    "G": ("glass", 6),      # #c4e0e4 bright broken beaker rim & shard edge
    "g": ("glass", 4),      # #5490a8 translucent cyan-blue beaker glass
    "q": ("glass", 2),      # #224868 dark glass refraction shadow
    # Rusted gooseneck lab faucet & sink rim
    "F": ("steel", 5),      # #a8aeb0 dull chrome highlight on faucet pipe
    "f": ("steel", 3),      # #646874 tarnished metal faucet / sink rim
    "s": ("steel", 2),      # #484a58 dark metal sink inner wall
    "R": ("rooftile", 4),   # #c67832 bright orange rust on faucet neck
    "r": ("rooftile", 3),   # #a04a38 mid red-brown rust crust
    "x": ("brick", 2),      # #6b2c2b dark rust drip stain in sink
    # Weathered wooden science cabinet base
    "C": ("cedar", 4),      # #b88e5c lit wood cabinet stile catchlight
    "c": ("cedar", 3),      # #9a7048 warm aged wood frame
    "u": ("wood", 4),       # #7e5536 mid wood cabinet door panel
    "d": ("wood", 3),       # #633f2e shaded wood grain / water streak
    "v": ("wood", 2),       # #4a2e2c dark recessed cabinet groove / damp stain
}

LAB_BENCH_ROWS = [
    "........................KKKK....",  # 00 top arch of rusted gooseneck lab faucet!
    "............KK.........KFFRrK...",  # 01 tipped broken beaker top (x=12..13) + curved faucet neck
    ".KKKKKKKKKKKKGKTTTTTTTTKrfKRKKKK",  # 02 back outline + beaker rim + faucet spout over sink!
    "KTTppTTTTTTKWgqKTTTpTTssKKKrRfKK",  # 03 3/4 black slate top: dust, broken beaker, sink + valve
    "KTpPptmMMemKGGqTTTppTTsIIIxKfrtK",  # 04 dried chemical stain (mMMe), beaker body, deep sink!
    "KTtttmMeEemtTTTWgTTTTTsIIKxKsptK",  # 05 chemical spill crust + scattered glass shard (Wg)
    "KTtttmmemmmtWgTTqTTWGTTssssstptK",  # 06 sparkling glass shards across dark dusty slate
    "KTTpTTTTTTTTtTTTTTTtTTTpTTTTpptK",  # 07 front margin of 6px 3/4 slate tabletop
    "KLLLLLLLpLLLLTLLLLLLLLLLpLLLLTTK",  # 08 crisp 1px overhanging slate front lip (x=0..31)!
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",  # 09 deep 1px overhang cast shadow under tabletop lip
    ".KCcccccccccucKCKccccccccdvcccK.",  # 10 wooden double cabinet upper rail + damp streak (dv)
    ".KcuuuuuudduuuKCKcuuuuuudvvduuK.",  # 11 left & right double cabinet doors
    ".KcuvvvvvKduKvKCKKvudvvvdvvduvK.",  # 12 recessed panels + central tarnished pulls (K at 12,17)
    ".KcuuuuuudduuuKCKcuuuuuudvvduvK.",  # 13 wood grain + water/rust stain below sink
    ".KdvvvvvvvvvvvKIKdvvvvvvvvvvvvKS",  # 14 lower cabinet rail bevel
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKSS",  # 15 dark recessed toe-kick & grounded floor shadow
]


# =============================================================================
# 3. jp-in-as-staff-desk-dusty (32x16, w=2, h=1, kind=floor)
# Abandoned Japanese staffroom 2-tile grey steel teacher's desk:
# - Powered-off yellowed-grey office monitor angled on back-left (x=3..10, y=0..5)
#   with dark dead glass screen & dull diagonal reflection
# - 6px parallel 3/4 grey steel/laminate desktop (y=2..7) + 1px steel lip (y=8):
#   dusty faded green desk blotter mat (center), scattered yellowed papers (right,
#   with one crooked corner overhanging the front lip!)
# - Classic steel kneehole legroom recess on left-center (y=10..14) + rusted 3-drawer
#   steel pedestal on right with chrome handles & orange-brown corrosion patches
# =============================================================================
STAFF_DESK_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, dead monitor screen & kneehole void
    "N": ("navy", 0),       # #0e1030 deep powered-off CRT/LCD glass tone
    "g": ("tile", 2),       # #3e5070 faint diagonal reflection on dead monitor screen
    "S": ("asphalt", 0),    # #1c1a2c kneehole inner shadow & floor contact shadow
    "a": ("asphalt", 2),    # #3a3848 recessed back panel inside kneehole legroom
    # Industrial grey steel desk body & desktop
    "H": ("steel", 6),      # #cdd2d0 bright chrome drawer pull / top-left bevel glint
    "L": ("steel", 5),      # #a8aeb0 lit steel desktop lip & monitor top edge
    "M": ("ibushi", 5),     # #9c9ca0 lit grey steel desktop surface
    "m": ("ibushi", 4),     # #7c7d88 mid steel grey desktop & drawer front
    "s": ("ibushi", 3),     # #5f5f70 shaded steel surface / drawer seam
    "d": ("ibushi", 2),     # #464558 dark steel shadow bevel / tubular leg shade
    # Settled dust & yellowed monitor plastic
    "p": ("stone", 3),      # #928484 settled staffroom dust patches
    "b": ("concrete", 4),   # #b0aaa6 yellowed-grey monitor bezel
    # Dusty faded green desk blotter mat
    "G": ("midori", 4),     # #588868 dusty faded green desk mat highlight
    "f": ("midori", 3),     # #3d6a5a faded green desk mat body
    "e": ("midori", 2),     # #2a4e48 shaded edge of desk blotter mat
    # Scattered yellowed documents / papers
    "Y": ("cream", 5),      # #f2e8c4 bright yellowed paper sheet highlight
    "y": ("cream", 4),      # #e4d6a8 yellowed document body
    "c": ("cream", 3),      # #cdbd92 older tan paper sheet / text scribble line
    "w": ("cream", 2),      # #ab9a78 paper shadow edge / aged folder
    # Rust corrosion on steel drawer pedestal
    "R": ("rooftile", 4),   # #c67832 bright orange rust patch
    "r": ("rooftile", 3),   # #a04a38 mid red-brown rust streak
    "x": ("brick", 2),      # #6b2c2b deep dark rust pit
}

STAFF_DESK_ROWS = [
    "...KKKKKKKK.....................",  # 00 top outline of powered-off office monitor
    "..KLbbbbbbmK....................",  # 01 3/4 top bezel of yellowed-grey monitor
    ".KKbKNNgNNbKKKKKKKKKKKKKKKKKKKK.",  # 02 dead screen (KNNgNN) + back edge of 2-tile steel desk
    "KMMbKNgNNNbKMppppMMMMMMpMYYycyMK",  # 03 monitor screen + dusty steel top + right document!
    "KMmbKNNNNxbKMGfffffpffMMMwyycwMK",  # 04 off LED (x) + dusty green blotter mat + sheet edge (w)
    "KMppbbbbbbbpMGffpfffYYycMMsYYYpK",  # 05 monitor lower bezel/stand + distinct overlapping sheets
    "KMMpddKKKKdpMGeffffYyycwMMMycyyK",  # 06 monitor stand shadow + angled document over mat
    "KMMMmmmmppmmmeeeeeeeYyywMMMwwwwK",  # 07 front margin of 6px 3/4 desktop + overhanging page!
    "KLLLLLLLLLpLLLLLLLLLLyywLLLrLLmK",  # 08 crisp 1px steel front lip + paper corner (yy) & rust!
    ".KKKKKKKKKKKKKKKKKKKKKKwKKKKKKK.",  # 09 1px overhang shadow under desktop lip
    ".KmsKmmmmmmHHmmmmmmKmmsmmHHmrRK.",  # 10 left leg + shallow lap drawer + top right drawer (rust!)
    ".KmsKddddddddddddddKssssssssrxK.",  # 11 lap drawer bottom seam + drawer divider
    ".KmsKSaaaaaaaaaaaaSKmmrmmHHmmrK.",  # 12 deep dark kneehole legroom recess + middle drawer!
    ".KmsKSaaSSSSSSSSaaSKssssssssxrK.",  # 13 kneehole cavity depth + rusted lower seam
    ".KmdKSKK........KKSKmmrxRHHrxrKS",  # 14 left leg + inner back legs + heavily rusted bottom drawer!
    "..KKKS...........KK.KKKKKKKKKKSS",  # 15 grounded contact shadows under legs & drawer pedestal
]


# =============================================================================
# 4. jp-in-as-window-broken (32x32, w=2, h=2)
# Broken old 2-tile wooden sliding classroom window:
# - 3/4 wooden top window header casing (y=1..5) with dust & creeping ivy tendril
# - Twin wooden sliding sashes (left x=4..15, right x=16..27) with horizontal muntins:
#   jagged shattered glass holes opening onto deep dark night sky (#0e1030),
#   grimy cracked remaining glass shards clinging to sash bars,
#   creeping ivy vines & leaves winding through the broken upper-right pane and
#   curling around the center/right wooden stiles down to the sill!
# - Deep 4px 3/4 projecting wooden window sill (y=24..28) covered in grey dust
#   and sparkling broken glass shards + apron molding & cast wall shadow
# =============================================================================
WINDOW_BROKEN_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline & deep frame shadow crevices
    "N": ("navy", 0),       # #0e1030 deep dark night sky beyond shattered holes!
    "n": ("navy", 1),       # #181c4c subtle night sky upper gradient
    "z": ("navy", 4),       # #5a68a8 tiny faint distant starlight in night sky
    "S": ("asphalt", 0),    # #1c1a2c cast wall shadow under projecting sill
    # Weathered old wooden window frame, sashes & 3/4 sill
    "W": ("cedar", 5),      # #d2ac78 bright 3/4 sill & lintel front lip highlight
    "w": ("cedar", 4),      # #b88e5c lit wooden sash & top sill catchlight
    "c": ("cedar", 3),      # #9a7048 mid weathered cedar wood
    "u": ("wood", 4),       # #7e5536 aged wooden jamb / muntin bar
    "d": ("wood", 3),       # #633f2e shaded wooden frame
    "v": ("wood", 2),       # #4a2e2c dark damp wood under-apron & corner
    "I": ("darkwood", 0),   # #140c14 deep recessed sliding track groove
    # Dust & grime on sill and old glass
    "P": ("concrete", 4),   # #b0aaa6 thick pale dust clump on sill
    "p": ("stone", 3),      # #928484 grey dust blanket on sill & header
    "m": ("stone", 1),      # #4a3a52 grimy dirt film on old remaining glass
    # Remaining dirty cracked glass & sparkling broken shards
    "B": ("coolwhite", 5),  # #eef2f2 razor-sharp glass shard sparkle!
    "G": ("glass", 6),      # #c4e0e4 bright jagged fracture edge / crack line
    "g": ("glass", 5),      # #86b8c8 pale jagged glass tooth
    "t": ("glass", 3),      # #346a86 dirty classroom glass midtone
    "T": ("glass", 2),      # #224868 dark dirty glass corner
    "q": ("glass", 1),      # #162a4a deep grimy glass shade
    # Creeping ivy vines & leaves (foliage ramp)
    "L": ("foliage", 5),    # #73b83e bright moonlight-kissed ivy leaf tip
    "l": ("foliage", 4),    # #4b8c3c mid green ivy leaf
    "f": ("foliage", 3),    # #2f6a36 shaded ivy leaf cluster
    "e": ("foliage", 2),    # #204c2c dark ivy vine stem wrapping frame
    "o": ("foliage", 1),    # #163428 deep night-shaded ivy leaf
    "R": ("rooftile", 3),   # #a04a38 tiny rusted sash crescent lock at center
}

WINDOW_BROKEN_ROWS = [
    "................................",  # 00
    "..KKKKKKKKKKKKKKKKKKKeflKKKKKK..",  # 01 top header outline + ivy creeping over top-right!
    ".KwwcpccccppccccccccflLlfccccdK.",  # 02 3/4 lit top surface of window lintel + ivy leaf cluster
    ".KwccccccccccccpccccoefeLlfccdK.",  # 03 3/4 lintel top + branching ivy leaf
    ".KWWWWwwwwccccccccccccefofcccuK.",  # 04 1px bright front lip of window header + vine tendril
    ".KIIIIIIIIIIIIIIIIIIIIeIIIIIIIK.",  # 05 deep overhang shadow & upper sliding sash track
    ".KwcKwwwwwwwwwwwKwwwwelLwwwKudK.",  # 06 twin wooden sliding sash top rails + clasping leaf!
    ".KwcKwTTttGttmTwKtgNNflfNnnKudK.",  # 07 UL dirty cracked glass | UR shattered to night sky + ivy!
    ".KwcKwtmtGttqmTwKgNNNeNNlLfKudK.",  # 08 slender vine stem (e) + distinct 3px ivy leaf cluster!
    ".KwcKwttGTttGgmwKNNzNefNfoNKudK.",  # 09 distant night speck (z) + hanging ivy leaves in void
    ".KwcKwmGtqtttGNwKNNNNlLeNNNKudK.",  # 10 left-pointing ivy leaf cluster (lL) off dark stem
    ".KwcKwtqtmmgGNNwKNNNNfoeflNKudK.",  # 11 jagged glass teeth (gG) + alternating ivy leaves!
    ".KwcKwqmttgNNNNwKgNNNNNeLfGKudK.",  # 12 vine stem curling down toward center muntin
    ".KwcKwttmGNNNNgwKTgGNNefNgTKudK.",  # 13 jagged lower shards in upper panes
    ".KwcKwwwwwwwwwwRKwwwwlLfwwwwudK.",  # 14 horizontal muntin bars + rusty lock (R) + leaf cluster!
    ".KwcKuuuuuuuuuKRKuuuufeflLfuudK.",  # 15 ivy leaves clasping wooden muntin junction!
    ".KwcKwTTgGNNNNtwKtgNNeNoefNTudK.",  # 16 LL & LR lower panes: wide jagged holes to night sky!
    ".KwcKwtgNNNNNNgwKGNlLeNNNNgKudK.",  # 17 slender stem winding down center-right stile + leaf
    ".KwcKwGNNNNNNNgwKNNfoeflNNNKudK.",  # 18 moonlit ivy leaf (fl) inside broken LR pane
    ".KwcKwNNNNNNNNtwKNNNeLfNNgTKudK.",  # 19 dark night sky through shattered school window
    ".KwcKwgNNNNNgGmwKflfeNNNNttKudK.",  # 20 vine wrapping onto center meeting stile (x=17..20)
    ".KwcKwtgGNNgttmwKoeNNgGGtmtKudK.",  # 21 grimy cracked glass shards clinging to bottom corners
    ".KwcKwmttGGtmmqwKelLgttmmqqKudK.",  # 22 lower ivy leaf resting near bottom sash rail
    ".KwcKuuuuuuuuuuuKefouuuuuuuuudK.",  # 23 lower wooden sliding sash bottom rails + trailing vine
    "KKwpcppBGppPpppppflLppBGpppPppKK",  # 24 4px 3/4 projecting sill top: dust, ivy leaf & shards!
    "KwccppGgtppppBgppefpppGgtpppppuK",  # 25 sparkling glass fragments (BGg) on dusty sill
    "KwccccppppPpppppppppppppPppBgcuK",  # 26 thick dust (pP) & shard glint (Bg) on sill surface
    "KwccccccppppppppppppppppppppcuuK",  # 27 front margin of 4px 3/4 sill top plane
    "KWWWWWWwwwwcccccccccccccccccuudK",  # 28 crisp 1px projecting bullnose front lip of window sill!
    ".KvvvvvvvvvvvvvvvvvvvvvvvvvvvvdK",  # 29 wooden under-sill apron molding
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 30 crisp dark bottom outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 soft cast wall shadow below sill
]


# =============================================================================
# 5. jp-in-as-blackboard-cracked (64x32, w=4, h=2, kind=hang, place=roof)
# Cracked 4-tile abandoned classroom blackboard with broken-off upper-right corner:
# - Upper-right corner (x=53..62, y=2..12) snapped & broken away, exposing old
#   splintered dark wood backing slats & jagged green slate fracture!
# - Lower-left wooden frame corner chipped & mold-eaten (moss mildew patches)
# - Faded dark-green slate (midori ramp) with deep branching dark cracks + pale
#   chip catchlights, and half-erased sweeping circular chalk smudges & smears
#   (STRICTLY swirls/smudges ONLY — zero letters, numbers, or characters!)
# - 3/4 projecting chalk tray (y=25..28) coated only in grey dust & mold (no chalk!)
# =============================================================================
BLACKBOARD_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp outline, deep slate cracks & backing gaps
    "I": ("darkwood", 0),   # #140c14 deep frame overhang shadow & splinter void
    "S": ("asphalt", 0),    # #1c1a2c cast wall shadow under chalk tray
    # Weathered & moldy wooden blackboard frame + exposed backing slats
    "W": ("cedar", 5),      # #d2ac78 raw splintered wood catchlight & frame lip glint
    "w": ("cedar", 4),      # #b88e5c lit 3/4 top edge of wooden frame
    "c": ("cedar", 3),      # #9a7048 warm aged wood frame
    "u": ("wood", 4),       # #7e5536 mid wood molding & backing plank
    "d": ("wood", 3),       # #633f2e shaded wooden frame / backing slat
    "v": ("wood", 2),       # #4a2e2c dark old wood backing / tray underside
    # Mold / mildew growing on damp wooden frame & slate corners
    "M": ("moss", 3),       # #768644 bright olive mold patch on wood frame
    "m": ("moss", 2),       # #566432 damp green mildew growth
    "o": ("moss", 1),       # #3a4526 dark damp moss stain on slate/wood
    # Faded dark-green blackboard slate & half-erased chalk swirls (NO TEXT!)
    "z": ("midori", 0),     # #12222c deep dark damp slate shadow
    "b": ("midori", 1),     # #1c3638 dark slate green base
    "g": ("midori", 2),     # #2a4e48 faded classroom green slate midtone
    "G": ("midori", 3),     # #3d6a5a sun-faded slate / outer chalk cloud
    "s": ("midori", 4),     # #588868 soft half-erased chalk smear
    "C": ("midori", 5),     # #7ea67e chalk swirl arc & crack edge chip highlight
    "A": ("midori", 6),     # #a8c49a denser smudged chalk swirl peak (non-text!)
    # Powdery dust in empty chalkless tray
    "p": ("stone", 2),      # #6d6363 dark grey dust in chalk tray channel
    "P": ("stone", 3),      # #928484 settled grey dust pile (zero chalk sticks!)
    "D": ("concrete", 4),   # #b0aaa6 pale powdery dust speck in tray
}

BLACKBOARD_ROWS = [
    "................................................................",  # 00
    "................................................................",  # 01
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.........",  # 02 frame top (right corner missing!)
    ".KwwwwwmMmwwwwwwwwwwwwwwwwwwwwwwmMwwwwwwwwwwwwwwwwccWKKK........",  # 03 3/4 lit top frame + mold + snap!
    ".KWccccmmmccccccccccccccccccccccmmccccccccccccccccuWKdduKKKK....",  # 04 front top molding + exposed backing!
    ".KwcIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIKWKdvvddduKK..",  # 05 inner overhang shadow + broken slats
    ".KwmIzzbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbzzzzKWKIIIIIIIIduK.",  # 06 slate top + jagged right break!
    ".KMmIzbbbbgggGGGGGGGggggggggbbbbbbgggggggggggbzbzKKCKdduuuuuddK.",  # 07 crack starts from broken corner
    ".KcmIzbbgggGGssssssGGGGggggggbbbbggggGGGGgggggbbzKCGKvvvvvvvvdK.",  # 08 diagonal duster smear upper-left!
    ".KwcIzbgggGsssCAACssssGGGgggggbbbggGGssssGGGgggbKCgKIIIIIIIIIdK.",  # 09 sweeping diagonal eraser stroke
    ".KwcIzbggGGssCCggssCCsssGGgggKbbbgGGssCCAsssGGgKCggKKduuuuuuudK.",  # 10 organic half-wiped chalk cloud
    ".KwcIzbgggGGssssgggssCAssGgKCbbggGGsssssCCssGgKCgggWKCKvvvvvcuK.",  # 11 fork in major right crack!
    ".KwcIzbbgggGGGGgggggssCCsGKCgbbgggGGGggggssGGKCgggggKCKzzbbKKdK.",  # 12 jagged slate step rejoining right frame
    ".KwcIzbbbgggggggggGGssssKCGgbbbgggggggggGGGGKCgKCgggbbKzbgggIdK.",  # 13 branching crack + mid-left fracture
    ".KwcIzzbbbggggggGGsssCCKCggbbbbgggGGGGgggggKCggbKCgggbKgggggIdK.",  # 14 dual cracks across green slate
    ".KwcmIzzbbbggggGGssCAKCgggbbbbbggGGssssGGGKCgggbKCgggbKggggbImK.",  # 15 wispy lower-right chalk smudge
    ".KmMmIoKbbbbgggGGsssKCggggbbbbbgGGssCCAssKCggggbbKggbbKgggbImdK.",  # 16 moldy left frame + faint smudge
    ".KmmmIoKCbbbggggGGGKCggggbbbbbbggGGssssCCsGGgbbbbKCbbbKggbbIcuK.",  # 17 lower faint chalk duster sweep
    ".KwcIIoKbKCbbggggggKgggggbbbbbbbgggGGGGssGGGbbbbbKbbbbKgbbbIcdK.",  # 18 cloudy non-text chalk residue
    ".KwcIzooKbKCbbbggggggggggbbbbbbbbgggggGGGGgbbbbbbbbbbbKbbbbIcdK.",  # 19 damp dark stain lower-left (zoo)
    ".KwcIzzooKbKbbbbggggggggbbbbbbbbbbggggggggbbbbbbbbbbzzbbbzoIcdK.",  # 20 crack tips fading into slate
    "..KKIzzzooKbbbbbbggggggbbbbbbbbbbbbggggggbbbbbbbbbbzzzzzzzoImdK.",  # 21 chipped notch in lower-left frame!
    "..KWIozzzoobbbbbbbbgggbbbbbbbbbbbbbbggggbbbbbbbbbbbzzzzzoooImMK.",  # 22 splintered lower-left notch (KW)
    ".KwmIoozzzzzbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbzzzzooooIcdK.",  # 23 damp moldy bottom slate margin
    ".KmmIoooozzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzooooImdK.",  # 24 bottom slate corner mildew
    "KKwmpPPpDpppppPPppppppppPPPpppppppppPPpDpppppppPPpppppppppPmmdKK",  # 25 3/4 projecting chalk tray channel (dust only!)
    "KwmmppPPPpppppppPDppppppppppppPppppppppppppPPpppppppPDpppppmmuuK",  # 26 powdery grey dust clumps (zero chalk!)
    "KwcmppppppppPppppppppppPPppppppppppPppppppppppppPppppppppppmmduK",  # 27 3px deep dusty tray surface
    "KWWwwmmmcccccccccccmMmccccccccccccccccccccmMmcccccccccccccmmduuK",  # 28 crisp 1px front lip of moldy chalk tray
    ".KvvvvmmvvvvvvvvvvvvmmvvvvvvvvvvvvvvvvvvvvvmmvvvvvvvvvvvvvvvvdKS",  # 29 under-tray shadow bevel
    ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKS",  # 30 crisp dark bottom outline
    "..SSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSS.",  # 31 cast shadow on classroom wall
]


# =============================================================================
# 6. jp-in-bookshelf (16x32, w=1, h=2)
# Living room / study wooden bookcase (modeled directly on view34-pairs.png
# "bookshelf RIGHT" + exact spec: "위 윗면 4px, 앞면은 안으로 들어가고 선반 4칸에 색색 책등"):
# - Exact 4px flat 3/4 wooden top surface (y=1..4) + 1px bright cornice lip (y=5)
# - Recessed dark back interior (y=6,12,18,24) behind protruding side stiles (x=2,13)
# - 4 distinct wooden shelves holding varied, jewel-like colorful book spines
#   (crimson, cobalt, sage, ocher, cream, burgundy, teal, leather folios) with bands!
# =============================================================================
BOOKSHELF_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f outer dark outline & deep recessed shelf cavity
    "I": ("darkwood", 0),   # #140c14 deep inner book shadow
    "S": ("asphalt", 0),    # #1c1a2c right-bottom grounded floor shadow
    # Warm cedar / oak bookcase frame & 4px 3/4 top
    "W": ("cedar", 6),      # #e6c898 top front cornice catchlight
    "w": ("cedar", 5),      # #d2ac78 lit 3/4 top wood & shelf front lip
    "c": ("cedar", 4),      # #b88e5c warm cedar top plane & left stile
    "u": ("cedar", 3),      # #9a7048 mid wood grain & right shelf end
    "d": ("wood", 4),       # #7e5536 shaded right wooden stile & wood knot
    "v": ("wood", 2),       # #4a2e2c dark bottom kickboard plinth
    # Colorful book spines across 4 shelves
    "R": ("red", 4),        # #d86a44 bright vermilion book spine highlight
    "r": ("red", 3),        # #b84434 rich red hardcover spine
    "a": ("red", 1),        # #641a30 dark crimson book spine edge
    "B": ("blue", 4),       # #6c98cc sky-cobalt book spine highlight
    "b": ("blue", 3),       # #4470b0 cobalt blue hardcover spine
    "n": ("navy", 2),       # #262e6c deep navy encyclopedia spine
    "G": ("green", 4),      # #68bc74 bright emerald book spine
    "g": ("midori", 4),     # #588868 sage green book spine
    "m": ("midori", 2),     # #2a4e48 dark green tome shadow
    "Y": ("yellow", 4),     # #ecd060 gold spine band / yellow book highlight
    "y": ("yellow", 3),     # #d4ac38 ocher book spine
    "C": ("cream", 5),      # #f2e8c4 cream paperback / book page top glimpse
    "k": ("kinari", 3),     # #d6c4b4 warm beige book spine
    "P": ("maple", 4),      # #b44c3c burgundy / wine book spine
    "T": ("teal", 3),       # #3c9888 teal reference volume
    "M": ("kawara", 5),     # #8a94a8 slate-grey binder spine
}

BOOKSHELF_ROWS = [
    ".KKKKKKKKKKKKKK.",  # 00 top back outline of bookcase (x=1..14)
    ".KwwccccuccccuK.",  # 01 4px 3/4 wooden top surface (row 1/4)
    ".KwccccdccccudK.",  # 02 4px 3/4 wooden top surface (row 2/4, subtle grain d)
    ".KwccccccuccudK.",  # 03 4px 3/4 wooden top surface (row 3/4)
    ".KwcccccuuuuudK.",  # 04 4px 3/4 wooden top surface (row 4/4)
    ".KWWWwwwwcccuuK.",  # 05 1px bright front cornice lip of top board!
    ".KcKKKKKKKKKKdK.",  # 06 Shelf 1 deep recessed overhang shadow ("앞면은 안으로 들어가고")
    ".KcICkIrRKbBIdK.",  # 07 Shelf 1 book tops (varied heights + dark gap I)
    ".KcIYkRYrKBbydK.",  # 08 Shelf 1 colorful spines with gold bands (Y)
    ".KcICkRraKBbydK.",  # 09 Shelf 1 spines (cream, red pair, blue pair, ocher)
    ".KcICkRraKbnydK.",  # 10 Shelf 1 lower book bases
    ".KcwwwwccccuudK.",  # 11 Shelf 1 horizontal wooden plank
    ".KcKKKKCCKKKKdK.",  # 12 Shelf 2 recessed shadow + tall cream book top peeking
    ".KcIGgmCkIPyIdK.",  # 13 Shelf 2 varied book heights (green, cream, burgundy, ocher)
    ".KcIGgmCkYPyaDK.".replace("D", "d"),  # 14 Shelf 2 spine labels & bands
    ".KcIgmmCkPPyrdk.".replace("k", "K"),  # 15 slightly leaning red paperback on right
    ".KcIgmmCkPParDK.".replace("D", "d"),  # 16 Shelf 2 book bases
    ".KcwwwwccccuudK.",  # 17 Shelf 2 horizontal wooden plank
    ".KcKKKKKKKKKKdK.",  # 18 Shelf 3 recessed interior shadow
    ".KcInbnITKCkRdK.",  # 19 Shelf 3 navy encyclopedias, teal, cream, red books
    ".KcIYCYITKCkRdK.",  # 20 matching gold/cream volume bands across encyclopedia set!
    ".KcInbnITICkrdK.",  # 21 Shelf 3 mid spines
    ".KcInnnmTICkadK.",  # 22 Shelf 3 lower spines
    ".KcwwwwccccuudK.",  # 23 Shelf 3 horizontal wooden plank
    ".KcKKMMKKggKKdK.",  # 24 Shelf 4 tall heavy binders & folios reaching higher!
    ".KcIMMMrRgguudK.",  # 25 Shelf 4 grey binders (M), crimson folio (rR), sage & leather (u)
    ".KcIMCMrYggCudK.",  # 26 binder finger-holes/labels (C, Y)
    ".KcIMMMraggmudK.",  # 27 thick heavy lower-shelf volumes
    ".KcIMMMraggmudK.",  # 28 Shelf 4 folio bases
    ".KcwwwwccccuudK.",  # 29 Shelf 4 bottom wooden plank
    ".KvvvvvvvvvvvdKS",  # 30 recessed dark wood kickboard plinth
    ".KKKKKKKKKKKKKSS",  # 31 crisp grounded bottom outline & subtle floor shadow
]


# =============================================================================
# 7, 8, 9. Matched 3/4 Dining Chair Trio (16x32 each, w=1, h=2)
# Harmonized pixel-for-pixel in scale (y=05..30), warm cedar/oak frame, ladder-back
# slats, and soft sage-green (midori) padded seat cushion with jp-c-in-chair-dining.png!
# - True 3/4 physical depth: 4-5px visible 3/4 padded seat top, staggered front vs
#   back backrest posts & 4 distinct legs with back/front vertical depth offset!
# - Consistently lit from top-left across all 3 orientations (E, N, W).
# =============================================================================
CHAIR_DINING_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp dark outline & deep leg contact shadow
    "I": ("darkwood", 1),   # #22141c inner wood joint / back-leg shadow
    "S": ("asphalt", 0),    # #1c1a2c soft grounded floor shadow
    # Warm cedar / oak dining chair frame
    "W": ("cedar", 6),      # #e6c898 bright top-left wood crest & post catchlight
    "w": ("cedar", 5),      # #d2ac78 lit cedar post / apron highlight
    "c": ("cedar", 4),      # #b88e5c warm cedar wood midtone
    "u": ("cedar", 3),      # #9a7048 shaded cedar slat / right leg
    "d": ("wood", 4),       # #7e5536 deeper shaded back leg / under-apron
    "v": ("wood", 2),       # #4a2e2c dark wood back-leg inner shadow
    # Soft sage-green upholstered seat cushion (matches jp-c-in-chair-dining!)
    "G": ("midori", 6),     # #a8c49a plush top-left sage cushion highlight
    "g": ("midori", 5),     # #7ea67e lit 3/4 sage cushion top surface
    "m": ("midori", 4),     # #588868 mid sage-green upholstery
    "e": ("midori", 3),     # #3d6a5a cushion front/right upholstery bevel
    "z": ("midori", 2),     # #2a4e48 deep cushion seam shadow
}

# 7. jp-in-chair-dining-e (16x32): East-facing (L-profile in 3/4 view, backrest on West)
# Back-west post at x=2..3 (y=05..26), front-west post staggered +2px right & +2px lower
# at x=4..5 (y=07..30) so the ladder-back shows true 3/4 open slats!
# Full 5px 3/4 sage-green padded cushion top at x=5..13, y=16..20 + 4 depth-offset legs!
CHAIR_DINING_E_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "..KKK...........",  # 05 back-west post finial
    ".KWcKK..........",  # 06 3/4 angled top crest rail
    ".KwcWWK.........",  # 07 front-west post finial (+2px right, +2px down)
    ".KudKwcK........",  # 08 open gap between back & front backrest posts!
    ".KuwcwcK........",  # 09 upper 3/4 ladder-back horizontal slat
    ".KudKwcK........",  # 10 open ladder-back window 1
    ".KudKwcK........",  # 11
    ".KuwcwcK........",  # 12 lower 3/4 ladder-back horizontal slat
    ".KudKwcK........",  # 13 open ladder-back window 2
    ".KudKwcK........",  # 14
    ".KudKwcKKKKKKK..",  # 15 sage-green cushion back edge (seat projects East!)
    ".KudKwGGGGgggmK.",  # 16 5px 3/4 padded seat cushion top (row 1)
    ".KudKwGGgggggmK.",  # 17 5px 3/4 padded seat cushion top (row 2)
    ".KudKwgggggmmeK.",  # 18 5px 3/4 padded seat cushion top (row 3)
    ".KudKwgmmmmeeeK.",  # 19 5px 3/4 padded seat cushion top (row 4)
    ".KudKweeeeeeezk.".replace("k", "K"),  # 20 front cushion upholstery lip (row 5)
    ".KudKwwwwccccuK.",  # 21 cedar wooden seat apron
    ".KvdKcuuuuuuudK.",  # 22 apron lower bevel
    ".KvdKwcK.KvKcuK.",  # 23 4 distinct legs: back-W(2..3), front-W(5..6), back-E(10), front-E(12..13)!
    ".KvdKwcKKKvKcuK.",  # 24 wooden side stretcher rail
    ".KvdKwccuuvKcuK.",  # 25 stretcher + shaded back-east leg behind
    "..KKKwcK..KKcuK.",  # 26 back legs (x=2..3, x=10) end higher at y=26!
    "..SSKwcK..SScuK.",  # 27 back-leg floor shadows; front legs continue to y=30
    "....KwcK...KcuK.",  # 28 foreground front-west & front-east legs
    "....KudK...KudK.",  # 29 tapered wooden front feet
    "....KKKS...KKKS.",  # 30 crisp dark foot outlines & grounded shadows
    "................",  # 31
]

# 8. jp-in-chair-dining-n (16x32): North-facing (back of ladder-backrest faces viewer!)
# Foreground wooden backrest at x=3..12, y=07..22 with 2px 3/4 lit top crest rail,
# sage-green seat cushion peeking 1px wider on left/right (x=2, x=13 at y=15..20) AND
# showing through the lower backrest slat gaps! Far (north) legs end at y=26 at x=2,13;
# near (south) backrest legs extend down to y=30 at x=3..5 and x=10..12!
CHAIR_DINING_N_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "................",  # 05
    "...KKK....KKK...",  # 06 twin wooden backrest post finials (x=3..5, x=10..12)
    "...KWWKKKKWWK...",  # 07 3/4 lit top caps of backrest posts
    "...KwwccccwuK...",  # 08 2px 3/4 top surface of arched wooden crest rail
    "...KccccccccK...",  # 09 back face of top crest rail
    "...KwcKKKKcuK...",  # 10 open upper ladder-back window
    "...KwccccccuK...",  # 11 middle horizontal ladder-back slat (back view)
    "...KwcddddcuK...",  # 12 slat underside bevel
    "...KwcKKKKcuK...",  # 13 second open ladder-back window
    "..KKwccccccuKK..",  # 14 lower horizontal slat + North seat cushion corners peeking!
    ".KGgwKggggKcuGK.",  # 15 sage-green cushion peeking through gap & 1px left/right!
    ".KgmwKmmmmKcumK.",  # 16 sage cushion visible around & through backrest
    ".KmewccccccuueK.",  # 17 lower backrest rail framing seat
    ".KezwKzzzzKcueK.",  # 18 deep cushion recess peek
    ".KduwwwwwwwwudK.",  # 19 continuous wooden rear seat frame rail
    ".KvdccccccccdvK.",  # 20 rear seat apron back face
    ".KvdduuuuuuddvK.",  # 21 apron lower edge; far North legs flank outer x=1..2 & 13..14!
    ".KvdwcKKKKcuvdK.",  # 22 far-NW(2), near-SW(3..4), near-SE(11..12), far-NE(13)
    ".KvdwcK..KcuvdK.",  # 23 4 legs clearly separated in 3/4 perspective
    ".KvdwcKKKKcuvdK.",  # 24 rear wooden stretcher rung between near legs
    ".KvdwccuudcuvdK.",  # 25 sturdy rear stretcher
    "..KKwcK..KcuKK..",  # 26 far North legs (x=2, x=13) end higher at y=26!
    "..SSwcK..KcuSS..",  # 27 far-leg shadows; near South legs continue to y=30
    "...KwcK..KcuK...",  # 28 foreground rear legs
    "...KudK..KudK...",  # 29 tapered wooden feet
    "...KKKS..KKKS...",  # 30 crisp dark foot outlines & floor shadows
    "................",  # 31
]

# 9. jp-in-chair-dining-w (16x32): West-facing (L-profile in 3/4 view, backrest on East)
# Structural mirror of chair-dining-e, RE-LIT from top-left (bright highlights on the
# left/front edges of cushion & posts, deeper shade on right/back edges, shadow right)!
CHAIR_DINING_W_ROWS = [
    "................",  # 00
    "................",  # 01
    "................",  # 02
    "................",  # 03
    "................",  # 04
    "...........KKK..",  # 05 back-east post finial (x=11..13)
    "..........KKwWK.",  # 06 3/4 angled top crest rail (lit on top-left!)
    ".........KWWcuK.",  # 07 front-east post finial at x=9..11
    "........KwcKduK.",  # 08 open 3/4 gap between front-east (wc) & back-east (du) posts!
    "........KwcwcuK.",  # 09 upper 3/4 horizontal ladder-back slat
    "........KwcKduK.",  # 10 open ladder-back window 1
    "........KwcKduK.",  # 11
    "........KwcwcuK.",  # 12 lower 3/4 horizontal ladder-back slat
    "........KwcKduK.",  # 13 open ladder-back window 2
    "........KwcKduK.",  # 14
    "..KKKKKKKwcKduK.",  # 15 sage-green cushion back outline projecting West (x=2..9)
    ".KGGGGgggwcKduK.",  # 16 5px 3/4 padded seat cushion top (bright top-left G!)
    ".KGGgggggwcKduK.",  # 17 5px 3/4 padded seat cushion top (row 2)
    ".KgggggmmwcKduK.",  # 18 5px 3/4 padded seat cushion top (row 3)
    ".KgmmmmeewcKduK.",  # 19 5px 3/4 padded seat cushion top (row 4)
    ".KeeeeeeezcKduK.",  # 20 front cushion upholstery bevel (row 5)
    ".KwwwwccccuKduK.",  # 21 cedar wooden seat apron (lit left -> shaded right)
    ".KcuuuuuuudKdvK.",  # 22 apron underside bevel
    ".KwcKvK.KcuKdvK.",  # 23 4 separated legs: front-W(2..3), back-W(5), front-E(9..10), back-E(12..13)!
    ".KwcKvKKKcuKdvK.",  # 24 wooden side stretcher rail
    ".KwcKvucccuKdvK.",  # 25 stretcher + shaded back legs
    ".KwcKK..KcuKKK..",  # 26 back legs (x=5, x=12..13) end higher at y=26!
    ".KwcSS..KcuKSS..",  # 27 back-leg shadows; front legs continue to y=30
    ".KwcK...KcuK....",  # 28 foreground front-west & front-east legs
    ".KudK...KudK....",  # 29 tapered wooden front feet
    ".KKKS...KKKS....",  # 30 crisp dark foot outlines & bottom-right shadows
    "................",  # 31
]


# =============================================================================
# 10. jp-in-cs-debris (16x16, w=1, h=1, kind=flat, place=ground)
# Walkable construction-site / dungeon floor debris scatter:
# - Crumpled architectural blueprint / floorplan paper sheet (center, x=4..11, y=4..10)
#   with creased folds, dog-ear corner, and crisp blue schematic lines
# - Chunky fractured concrete rubble pieces (top-left & bottom-right) with 3/4
#   fracture planes and 1px thickness
# - Sparkling broken glass shards catching top-left light — organic walkable scatter!
# =============================================================================
CS_DEBRIS_LEGEND: dict[str, tuple[str, int]] = {
    "K": ("kuro", 0),       # #14121f crisp contact crevice under paper & concrete chunks
    "S": ("asphalt", 0),    # #1c1a2c soft ground contact shadow
    # Broken concrete chunks & crumbs
    "P": ("concrete", 6),   # #e6e2d0 fresh top-left concrete fracture catchlight
    "p": ("concrete", 5),   # #cdc8ba lit concrete chunk top face
    "c": ("concrete", 3),   # #908a94 rough grey aggregate midtone
    "d": ("concrete", 1),   # #544c68 1px concrete vertical step face
    # Crumpled blueprint / technical drawing paper sheet
    "W": ("coolwhite", 5),  # #eef2f2 bright crumpled paper ridge & glass glint
    "w": ("coolwhite", 4),  # #dde2e8 lit technical drawing paper surface
    "m": ("coolwhite", 3),  # #c4cad6 creased paper valley plane
    "s": ("coolwhite", 1),  # #8088a0 folded dog-ear shadow & crease line
    "B": ("blue", 4),       # #6c98cc light blueprint schematic grid line
    "b": ("blue", 3),       # #4470b0 crisp blue floorplan diagram line on paper!
    # Sparkling broken glass shards
    "G": ("glass", 6),      # #c4e0e4 bright broken glass shard edge
    "g": ("glass", 4),      # #5490a8 translucent cyan glass shard body
    "t": ("glass", 2),      # #224868 dark glass shard refraction edge
}

CS_DEBRIS_ROWS = [
    "................",  # 00
    "..KKKK..........",  # 01 upper-left angular concrete chunk
    ".KPppcK.....KK..",  # 02 lit 3/4 concrete fracture + upper-right glass shard
    ".KppccdK...KWGK.",  # 03 concrete step face (d) + razor-sharp glass triangle (WG)
    "..KddddKKKKKgtK.",  # 04 concrete underside + tilted blueprint paper top edge!
    "...SSS.KWwBwwsK.",  # 05 crisp tilted blueprint paper corner + dog-ear fold (s)!
    "......KWwbbmbwWK",  # 06 blue architectural floorplan lines (b, B) on creased sheet!
    "......KwmbsbbmwK",  # 07 sharp paper crease valley (s) + schematic grid
    ".....KWwBwwBwmK.",  # 08 lower-left angular paper corner!
    "..KK.KKKKKKKKK..",  # 09 lower-left glass shard + crisp contact crevice under sheet
    ".KWGK....KKPPpK.",  # 10 sparkling broken glass shard + lower-right concrete chunk!
    ".KggtK..KPPpccK.",  # 11 cyan glass refraction (gg) + rough aggregate concrete
    "..KKKS..KpccddK.",  # 12 concrete 3/4 fracture + 1px vertical step face
    "........KdddddKS",  # 13 grounded concrete chunk base
    ".........KKKKKSS",  # 14 crisp bottom outline & ground contact shadow
    "................",  # 15
]


SPRITES: list[tuple[str, tuple[int, int], list[str], dict[str, tuple[str, int]]]] = [
    ("jp-in-as-door-locked", (16, 48), DOOR_LOCKED_ROWS, DOOR_LOCKED_LEGEND),
    ("jp-in-as-lab-bench-dusty", (32, 16), LAB_BENCH_ROWS, LAB_BENCH_LEGEND),
    ("jp-in-as-staff-desk-dusty", (32, 16), STAFF_DESK_ROWS, STAFF_DESK_LEGEND),
    ("jp-in-as-window-broken", (32, 32), WINDOW_BROKEN_ROWS, WINDOW_BROKEN_LEGEND),
    ("jp-in-as-blackboard-cracked", (64, 32), BLACKBOARD_ROWS, BLACKBOARD_LEGEND),
    ("jp-in-bookshelf", (16, 32), BOOKSHELF_ROWS, BOOKSHELF_LEGEND),
    ("jp-in-chair-dining-e", (16, 32), CHAIR_DINING_E_ROWS, CHAIR_DINING_LEGEND),
    ("jp-in-chair-dining-n", (16, 32), CHAIR_DINING_N_ROWS, CHAIR_DINING_LEGEND),
    ("jp-in-chair-dining-w", (16, 32), CHAIR_DINING_W_ROWS, CHAIR_DINING_LEGEND),
    ("jp-in-cs-debris", (16, 16), CS_DEBRIS_ROWS, CS_DEBRIS_LEGEND),
]


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    spec_map = {item["id"]: (item["w"] * 16, item["h"] * 16) for item in spec["items"]}
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    sprite_ids = {sid for sid, _, _, _ in SPRITES}
    if set(spec_map.keys()) != sprite_ids:
        missing = set(spec_map.keys()) - sprite_ids
        extra = sprite_ids - set(spec_map.keys())
        raise RuntimeError(f"Sprite ID mismatch! missing={missing}, extra={extra}")

    for sid, size, rows, legend in SPRITES:
        if spec_map[sid] != size:
            raise ValueError(f"{sid}: spec size {spec_map[sid]} != grid size {size}")
        img = render_grid(rows, legend, ramps, size, sid)
        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
