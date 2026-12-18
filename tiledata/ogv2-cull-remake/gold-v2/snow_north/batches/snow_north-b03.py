#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for snow_north-b03 (10 items).

Every item is individually hand-crafted for Nordic winter / snow_north 3/4 top-down
orthographic perspective using ONLY locked palette colors from snow-north.json,
binary alpha (0 or 255), and zero pure black (#000000).
Zero generic box templates — every sprite has unique pixel geometry and silhouette.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b03_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black found in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def render_grid(rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Missing legend key {ch!r} at ({x}, {y})")
            px[x, y] = legend[ch]
    return img


# ---------------------------------------------------------------------------
# 1. sn-cauldron-in (16x32) — 걸린 무쇠 솥(사슬 + 작은 불)
# Indoor cabin kitchen forged ceiling bracket & wrought-iron chain suspending
# an arched bail handle and plump round-bellied cast-iron cauldron (flared lip,
# side ring ears, 5px 3/4 oval mouth of bubbling golden stew + herb flecks +
# soft rising steam) over a wide circular stone hearth ring with crossed
# burning logs and a lively small cooking flame. (No snow indoors.)
# ---------------------------------------------------------------------------
def make_cauldron_in(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][0],       # #091424 deep forged iron outline
        "o": R["kuro"][1],       # #162132 dark iron shadow
        "d": R["steel"][1],      # #263343 cast-iron shadow belly
        "m": R["steel"][2],      # #3f4c5c cast-iron mid
        "S": R["steel"][3],      # #5c6a7a cast-iron lit upper-left
        "l": R["steel"][4],      # #7d8b9b forged rim highlight
        "H": R["steel"][5],      # #a1aebe specular iron link/rim glint
        "w": R["cream"][3],      # #b5bfca soft rising steam wisp
        "W": R["white"][5],      # #e6f0fc bright steam curl
        "b": R["orange"][2],     # #a85420 stew deep amber / pot underglow
        "B": R["orange"][3],     # #d07a2c stew rich broth / fire mid
        "G": R["orange"][4],     # #e8a448 bubbling golden broth / bright flame
        "Y": R["orange"][5],     # #f6cc7c hot flame core / broth highlight
        "F": R["yellow"][5],     # #edecce white-hot ember heart
        "r": R["red"][2],        # #8e2a30 deep ember coal / pot warm reflection
        "R": R["red"][3],        # #b84434 crimson flame lick
        "g": R["midori"][4],     # #588868 floating stew herb fleck
        "c": R["darkwood"][2],   # #2d2128 charred firewood log
        "C": R["cha"][3],        # #77423a lit firewood end
        "t": R["stone"][1],      # #374251 hearth stone dark
        "T": R["stone"][2],      # #5b6776 hearth stone mid
        "P": R["stone"][4],      # #949fad hearth stone lit top
        "s": R["ink"][0],        # #0b1729 floor contact shadow
    }
    rows = [
        ".....kkkkkk.....",  # 0 ceiling iron mount top edge
        "....kHllllmk....",  # 1 3/4 ceiling bracket bevel
        "....koSHmSok....",  # 2 riveted bracket plate
        "......kHmk......",  # 3 top swivel ring
        "......koSk......",  # 4 chain link 1
        "......kmHk......",  # 5 chain link 2
        "......kSok......",  # 6 chain link 3
        ".....kSHmok.....",  # 7 hook ring splitting to bail
        "....kH.ww.mk....",  # 8 arched iron bail + gentle steam curl
        "...kS..Ww..mk...",  # 9 bail arch + rising steam wisp
        "..kH..wW.w..mk..",  # 10 bail sides + broth steam
        ".kHkk.kkkk.kkok.",  # 11 side iron lug ears + back rim
        ".kSHllSSSSllmmk.",  # 12 cauldron flared rolled rim upper arc
        "..klBBGYYGBBlmk.",  # 13 3/4 oval mouth: bubbling golden stew
        "..klBgGYFGBgBmk.",  # 14 stew herbs & simmering highlight
        "..kHllSSSSllmok.",  # 15 front rolled iron lip (5px oval!)
        "..koSSmmmmmmdok.",  # 16 neck waist under flared lip
        ".kSHSmmmmmmddok.",  # 17 plump cast-iron belly swells outward!
        ".kSSmmmmmmmdddok",  # 18 widest round cauldron belly (15px)
        ".koSSmmmmmddddok",  # 19 specular cheek + deep shadow side
        "..koSmmmmdddrdok",  # 20 warm hearth glow begins on belly
        "..kooddbBBrddok.",  # 21 glowing orange under-reflection
        "...kookrBBrkok..",  # 22 rounded pot bottom
        ".....R.GYYG.R...",  # 23 lively cooking flames licking pot base
        "..tttRBGFFGBRtt.",  # 24 wider circular stone hearth ring back
        ".tPPTcRGYFGRcTtt",  # 25 hearth stones + burning logs & hot core
        "tPPTccrBYYBrccTt",  # 26 16px wide hearth curb + crossed logs
        "tPTtcCrRBBrrCctt",  # 27 glowing coals + cut stone ring
        ".tPPTTtTTTTtPTts",  # 28 3/4 front hearth curb blocks
        ".stttttsssssttts",  # 29 stone front face + shadow
        "..sssssssssssss.",  # 30 grounded floor contact shadow
        "................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 2. sn-chest (16x16) — 쇠띠 두른 나무 궤짝
# Heavy grounded Nordic oak/spruce chest bound with forged iron straps,
# chamfered top corners, 5px deep 3/4 planked lid, overhanging front lip &
# eave shadow, protruding side iron grab-rings, golden-brass shield lockplate,
# and sturdy low iron-shod corner plinth shoes.
# ---------------------------------------------------------------------------
def make_chest(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep wood/iron outline
        "o": R["kuro"][1],       # #162132 forged iron dark edge
        "i": R["steel"][1],      # #263343 iron strap shadow
        "I": R["steel"][3],      # #5c6a7a iron strap mid
        "L": R["steel"][4],      # #7d8b9b iron strap top plane
        "H": R["steel"][5],      # #a1aebe iron rivet / side ring glint
        "d": R["cha"][1],        # #3d1f30 eave & deep wood shadow
        "w": R["cha"][2],        # #5a2e33 dark spruce recessed front
        "W": R["cha"][3],        # #77423a mid-dark spruce plank
        "p": R["cha"][4],        # #95593f warm spruce top mid
        "P": R["cha"][5],        # #b47a4c lit spruce lid top
        "T": R["cha"][6],        # #d0a068 lid front bevel highlight
        "b": R["orange"][2],     # #a85420 brass lock shadow
        "g": R["orange"][4],     # #e8a448 brass shield lockplate
        "G": R["yellow"][5],     # #edecce brass specular glint
        "s": R["ink"][0],        # #0b1729 floor contact shadow
    }
    rows = [
        "................",  # 0
        "..oooooooooooo..",  # 1 chamfered chest back edge
        ".oLHPPPPPPPPLIo.",  # 2 lid top row 1 (lit spruce + 2 iron straps)
        ".oLPPPPpPPPPPLo.",  # 3 lid top row 2
        ".oLHwwwdwwwwLIo.",  # 4 lid plank seam + strap rivets
        ".oLPPPPPPPPPPLo.",  # 5 lid top row 4
        ".oHTTTTTTTTTTHo.",  # 6 lid front edge bevel highlight (5px top!)
        ".oddddddddddddo.",  # 7 overhanging lid lip eave shadow
        ".oIWwWgbGWwWIIo.",  # 8 front upper panel + brass shield hasp
        "ooHWwwgkGwwwHIoo",  # 9 protruding iron side grab-rings + keyhole!
        "oHIWwWWbbWWwIIio",  # 10 side grab-rings + lockplate tip
        ".oIwwwwdwwwwwIo.",  # 11 lower front plank seam
        ".oHWWwwwwwwWHIo.",  # 12 forged corner brackets & rivets
        ".oIIkkkkkkkkIIos",  # 13 heavy grounded base rail + iron corner shoes
        ".ooossssssssooos",  # 14 low plinth clearance & contact shadow
        "....sssssssssss.",  # 15 grounded shadow
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 3. sn-crates (32x32) — 나무 상자 더미
# Outdoor asymmetric 3-crate market/wharf cluster (no repeated template):
# - Back-left tall pine crate with clean diagonal cross-batten & thick snow cap
# - Back-right wide weathered dark-cedar slatted crate with crisp 5px 3/4 top,
#   snow drift on its left shoulder, and forged iron corner clasps
# - Foreground warm golden-spruce supply crate nestled forward with coiled rope,
#   brass clasp, and snow tufts around the base.
# ---------------------------------------------------------------------------
def make_crates(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep wood outline
        "o": R["kuro"][1],       # #162132 iron/cool snow shadow outline
        # Snow & frost
        "S": R["white"][6],      # #f7fbff sunlit fresh snow peak
        "W": R["white"][5],      # #e6f0fc bright snow top
        "N": R["white"][4],      # #d8e3f0 mid snow plane
        "n": R["coolwhite"][3],  # #bcccdd shaded snow bevel
        "c": R["coolwhite"][1],  # #798b9f deep snow lip shadow
        # Crate 1 (Back-left warm pine)
        "T": R["cha"][6],        # #d0a068 pine top highlight
        "P": R["cha"][5],        # #b47a4c pine top mid / lit frame
        "p": R["cha"][4],        # #95593f pine front frame / diagonal brace
        "w": R["cha"][3],        # #77423a pine recessed plank
        "d": R["cha"][2],        # #5a2e33 pine plank groove / eave
        "D": R["cha"][1],        # #3d1f30 deep pine shadow
        # Crate 2 (Back-right weathered dark cedar contrast)
        "E": R["cedar"][5],      # #bdb0aa cedar top lit edge
        "C": R["cedar"][4],      # #a3938e cedar top mid
        "M": R["cedar"][3],      # #867573 cedar front frame
        "m": R["cedar"][2],      # #6a595b cedar front slat
        "u": R["cedar"][1],      # #4f3f46 cedar slat gap
        "U": R["cedar"][0],      # #352934 cedar deep eave shadow
        # Forged iron clasps + coiled hemp rope + brass latch
        "I": R["steel"][4],      # #7d8b9b iron corner clasp lit
        "i": R["steel"][2],      # #3f4c5c iron clasp dark
        "R": R["yellow"][4],     # #dbd2a8 coiled hemp rope highlight
        "r": R["yellow"][2],     # #978567 coiled hemp rope shade
        "g": R["orange"][4],     # #e8a448 brass stencil/latch
        "b": R["orange"][2],     # #a85420 brass latch shade
        # Ground shadow
        "s": R["pavement"][0],   # #1f2b3b outdoor ground shadow
        "z": R["ink"][0],        # #0b1729 deep crevice contact shadow
    }
    rows = [
        "................................",  # 0
        "................................",  # 1
        "....oooooooo....................",  # 2 snow drift crown on tall crate
        "...oSSWWWWWWoo..................",  # 3
        "..oSSWWWWWWWWNooo...............",  # 4
        "..oSWWWWWWWWNNPPTk..............",  # 5 6px 3/4 top of tall left crate
        "..oSWWWWWWNNnPdPPk..............",  # 6 snow pillow + exposed pine slats
        "..oNWWWWNNnncPPPPk.oooooo.......",  # 7 crate 2 snow cap begins cleanly
        "..onNNNnnccTTTPTTkoSSWWWWokkkkk.",  # 8 tall crate front bevel + crate 2 back edge
        "..kccTTcDDDDDDDDDkoSWWWWNNCCCCk.",  # 9 tall crate eave + crate 2 5px 3/4 top
        "..kppcnppwwwwwwppkoNWWNNncCCCCk.",  # 10 crate 2 top row 2
        "..kpIpppwwdwwwdppkonNnccCuCCCCk.",  # 11 diagonal brace + crate 2 plank seam
        "..kppwppwwdwwdwwwkkncCEEEEEEEEk.",  # 12 crate 2 front bevel highlight!
        "..kppdwppwwdwwdwwkkIcUUUUUUUUik.",  # 13 crate 2 eave shadow & iron corners
        "..kppwwdppwwdwwdwkkmMmmmmmmmmMk.",  # 14 crate 2 front upper slats
        "..kppwwddkkkkkkkkkkkkMuummuumMk.",  # 15 foreground crate 3 top back edge
        "..kppwdwkSSWWNPPTPPPTkmmmmmmmMk.",  # 16 crate 3 5px 3/4 top (snow + rope)
        "..kppdwpkSWWNnPdPRRRPkMuummumMk.",  # 17 coiled hemp rope on crate 3 lid
        "..kppwpwkNnnccPPprrRPkmmmmmmmMk.",  # 18 crate 3 top planks
        "..kpIppwkcTTTTTTTrrTTkMuummumMk.",  # 19 crate 3 front lid bevel
        "..kpppppkDDDDDDDDDDDDkmmmmmmmMk.",  # 20 crate 3 eave shadow
        "..kkDDDDkIpwwwwgbwwpIkmMMMMMMik.",  # 21 crate 3 front face + brass latch
        ".oSWoo..kppwdwwggwwppkUUUUUUUks.",  # 22 snow tuft at left base + crate 2 base
        "oSSWWNo.kppwwwwddwwppkkkkkkkkss.",  # 23 crate 2 grounded shadow
        "oNWWWNnckppwdwwwwdwppkzzssssss..",  # 24
        ".onnnncckIpwwwwwwwwpIkss........",  # 25 crate 3 lower iron corners
        "..sssssskppppppppppppkss........",  # 26 crate 3 bottom frame rail
        "........kkkkkkkkkkkkkkss........",  # 27 crate 3 base outline
        "........szsssssssssssss.........",  # 28 stepped contact shadow
        ".........ssssssssssss...........",  # 29
        "................................",  # 30
        "................................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 4. sn-drift (32x16) — 눈더미(바람에 쌓인 둔덕)
# Authentic wind-sculpted Nordic snowbank with wide outward-flaring feathery
# snow skirts anchored on the ground (no curled bean shape!), sweeping S-curve
# windward upper-left slope, sharp overhanging wind cornice crest, glacial-blue
# leeward hollow undercut, and secondary wind-ripple tail on the right.
# ---------------------------------------------------------------------------
def make_drift(R: dict) -> Image.Image:
    L = {
        "o": R["concrete"][2],   # #626f7f soft upper snow-crest edge
        "k": R["pavement"][1],   # #33404f grounded snowbank base edge
        "S": R["white"][6],      # #f7fbff sunlit cornice ridge highlight
        "W": R["white"][5],      # #e6f0fc bright windward snow slope
        "N": R["white"][4],      # #d8e3f0 mid-bright upper snow
        "M": R["coolwhite"][3],  # #bcccdd leeward upper frost shade
        "C": R["coolwhite"][2],  # #9daec1 leeward mid shadow
        "B": R["glass"][5],      # #86b8c8 subtle glacial blue core hollow
        "D": R["coolwhite"][1],  # #798b9f deep leeward base shadow
        "d": R["white"][0],      # #626f80 lower snow skirt shade
        "s": R["pavement"][0],   # #1f2b3b grounded contact shadow
    }
    rows = [
        "................................",  # 0
        "...........ooooooooo............",  # 1 wind-sculpted main crest
        "........oooSSSSSSSSSooo.........",  # 2 sunlit peak
        "......ooSSWWWWWWWWWWSSSoo.......",  # 3 broad 3/4 windward snow slope
        ".....oSSWWWWWWWWWWWWWWWSSoo.....",  # 4
        "....oSWWWWWWWWWNWWWWWWWWWSSoo...",  # 5
        "...oSWWWWWWWWNNSSSSSSSSSSSSWNo..",  # 6 crisp S-curve cornice ridge lip!
        "..oSWWWWWWSSSSSMMCCCCCCCCSSSWNo.",  # 7 leeward hollow undercut begins
        ".oSWWWSSSSMMCBBBBBBCCCCCCMMWWWNo",  # 8 glacial blue core shadow + right lobe
        ".oSWSSMMCCCCCBBBBBBCCCCCMMMMWWNo",  # 9 wind-carved hollow face
        "oSWSMMCCCCDDDDDDDDDDCCCMMCCCMMNo",  # 10 wide flaring snow skirts left/right!
        "oNMMCCDDDDddddddDDDDDCCCCDDDDDMo",  # 11 anchored wide dune footprint
        "okddddkkkk......kkkkdddddDDDDdko",  # 12 natural undulating ground contact
        ".sssss..............kkkkkddddkss",  # 13 split leeward shadow
        ".........................kkkkss.",  # 14
        "..........................ssss..",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 5. sn-drying-herbs (32x16) — 말리는 약초 다발(벽 막대)
# Indoor cabin kitchen wall-mounted peeled spruce drying pole held on two
# projecting forged-iron brackets (visible 3/4 bracket projection & wall shadow)
# with 5 organic botanical bundles tied upside-down with hemp twine:
# 1) splayed silvery sage leaves, 2) branched crimson rowanberry cluster,
# 3) plump braided white garlic cloves, 4) feathery rosemary needles,
# 5) multi-blossom golden dried chamomile/yarrow sprigs.
# ---------------------------------------------------------------------------
def make_drying_herbs(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep wood/stem outline
        "o": R["kuro"][1],       # #162132 iron bracket dark
        "I": R["steel"][3],      # #5c6a7a iron wall bracket mid
        "H": R["steel"][5],      # #a1aebe iron bracket top highlight
        "P": R["cha"][6],        # #d0a068 spruce drying pole top lit
        "p": R["cha"][4],        # #95593f spruce pole mid
        "w": R["cha"][2],        # #5a2e33 spruce pole underside
        "t": R["yellow"][4],     # #dbd2a8 hemp twine tie highlight
        "T": R["yellow"][2],     # #978567 hemp twine knot shade
        # Bundle 1: silvery Nordic sage leaves
        "a": R["moss"][2],       # #45655f sage dark
        "A": R["moss"][4],       # #81a99c sage mid-lit
        "S": R["moss"][5],       # #a7c9be sage silvery tip
        # Bundle 2: branched crimson rowanberries
        "e": R["midori"][2],     # #2a4e48 dried herb stem
        "r": R["maple"][2],      # #701c2c berry deep crimson
        "R": R["red"][3],        # #b84434 berry bright red
        "B": R["red"][4],        # #d86a44 berry highlight
        # Bundle 3: braided plump white garlic bulbs
        "g": R["cream"][2],      # #939da9 garlic husk shadow
        "G": R["cream"][5],      # #e0e9f2 garlic clove lit
        "W": R["white"][6],      # #f7fbff garlic specular
        # Bundle 4: feathery evergreen rosemary
        "m": R["midori"][1],     # #1c3638 deep pine-herb shade
        "M": R["midori"][4],     # #588868 rosemary mid green
        "L": R["midori"][5],     # #7ea67e rosemary lit needle
        # Bundle 5: clustered golden chamomile / yarrow blossoms
        "y": R["orange"][3],     # #d07a2c flower amber calyx
        "Y": R["orange"][4],     # #e8a448 golden petals
        "F": R["yellow"][5],     # #edecce pale yellow flower center
        # Wall cast shadow
        "s": R["ink"][1],        # #1a273b subtle wall drop shadow
    }
    rows = [
        "................................",  # 0
        "....oo...................oo.....",  # 1 iron wall mount plates
        "..kkHIkkkkkkkkkkkkkkkkkkkHIkk...",  # 2 3/4 bracket top + pole back
        ".kPPPPtPPPPtPPPPtPPPPtPPPPtPPk..",  # 3 lit spruce rod + 5 twine loops
        ".kwwwwTwwwwTwwwwTwwwwTwwwwTwwks.",  # 4 rod underside + knots
        "...ssskas..kek..skTks.kmk..keks.",  # 5 pinched stems below knots
        ".....kAAak.keek.kWGgk.kMm..keek.",  # 6 splayed stems & top garlic bulb
        "....kSAaAk.eRBe.kgWGk.MLMm.eeyee",  # 7 fanning leaves & round cloves
        "...kSAa.aAkrBRRkkWGgkkLMLMkyFYey",  # 8 splayed sage + berry clusters + blossom 1
        "...kaS..kSkrR.RBkgWGk.MLmLM.y.yF",  # 9 separated sprigs + 2nd blossom!
        "....ks..ks.BR.rRkWGgk.mL.Lm.yFYy",  # 10 staggered flower heads (not a carrot!)
        "...........rr..skgWGk.ms..s..FY.",  # 11 lower garlic bulb & chamomile head
        "............s....kGgs........yy.",  # 12
        "..................ks..........s.",  # 13 longest braided garlic tip
        "...................s............",  # 14
        "................................",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 6. sn-firepit (32x32) — 회관 가운데 화덕(돌 둘레 + 장작불)
# Grand indoor Viking longhouse / mead-hall central hearth (NO snow indoors!):
# Cohesive octagonal 3/4 dressed granite & slate masonry ring where the curved
# 4px flat stone coping rim sits directly atop matching stepped outer corner &
# front dressed stone blocks (zero inward pinch!), twin wrought-iron andirons,
# crisscrossed split birch/spruce logs over glowing coals & wood ash, and a
# roaring multi-tongued golden hearth fire lighting the inner stonework.
# ---------------------------------------------------------------------------
def make_firepit(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][0],       # #091424 deep masonry / iron outline
        "o": R["stone"][0],      # #1d2836 dark slate joint / mortar
        "d": R["stone"][1],      # #374251 shaded stone front block
        "S": R["stone"][2],      # #5b6776 mid granite block
        "P": R["stone"][3],      # #7d8998 3/4 stone coping top mid
        "L": R["stone"][4],      # #949fad lit upper-left stone coping
        "H": R["stone"][5],      # #b1bbc9 stone coping bevel highlight
        # Warm inner stone firelight reflection
        "w": R["cha"][3],        # #77423a warm stone inner rim shade
        "W": R["brick"][5],      # #c47452 fire-lit inner stone bevel
        # Forged iron fire-dogs (andirons)
        "i": R["kuro"][2],       # #253142 wrought iron dark
        "I": R["steel"][3],      # #5c6a7a wrought iron lit scroll
        # Ash bed, charred logs & glowing coals
        "a": R["pavement"][1],   # #33404f dark hearth ash pit
        "A": R["pavement"][2],   # #4d5969 grey wood ash
        "c": R["darkwood"][1],   # #1e161d charred split log bark
        "C": R["cha"][2],        # #5a2e33 dark roasting timber
        "b": R["cha"][4],        # #95593f warm lit birch/spruce log
        # Roaring fire & ember ramp
        "m": R["maple"][2],      # #701c2c deep coal bed
        "r": R["red"][2],        # #8e2a30 dark red ember / outer flame
        "R": R["red"][3],        # #b84434 crimson flame tongue
        "e": R["red"][4],        # #d86a44 coral flame transition
        "O": R["orange"][3],     # #d07a2c rich amber flame
        "G": R["orange"][4],     # #e8a448 bright golden flame
        "Y": R["orange"][5],     # #f6cc7c hot yellow-gold core
        "F": R["yellow"][5],     # #edecce white-hot hearth heart
        # Floor contact shadow
        "s": R["ink"][0],        # #0b1729 mead-hall floor shadow
    }
    rows = [
        "................................",  # 0
        "...............R................",  # 1 high dancing spark/tip
        "............R..O..e.............",  # 2
        "............OR.G..R.............",  # 3 multi-tongued central flame
        "..........R.OG.YG.OR............",  # 4
        ".........RO.GGYFYGOR.R..........",  # 5
        "........oROGYYFFFYGGRo..........",  # 6 back stone rim begins behind fire
        "......ooLLeGYYFFFFYGGePPoo......",  # 7 back stone coping top
        "....ooHLLLwOGYFFFFYGOwPPLPoo....",  # 8 inner coping lit by fire
        "...oHLLLPooWOGFFFFGOWooPPLPPo...",  # 9
        "..oHLLPooaaRWGYFFYGWRaaooPPLPo..",  # 10 pit interior + ash + roaring core
        "..oHLPoaaamRROYYYYORRmAaaoPLPo..",  # 11
        ".oHLPo.kikmccbGFFGbccmkik.oPLPo.",  # 12 wrought-iron andirons + logs
        ".oLPoo.kIicCbbYFFYbbCcIik.ooPPo.",  # 13 split logs crossing hot heart
        ".oHPoaakiiRccGYYYYGccRiikaaoPPo.",  # 14
        ".oLPoaamrROGGbYFFYbGGORrmAaoSPo.",  # 15 glowing log embers
        ".oLPWamrRccbbRGGGGbbccRrmAWoSPo.",  # 16 warm firelight on side coping
        ".oHLWmmrcCbbrROOOORrbbCcrAAWSPo.",  # 17
        ".oSLPWmrccRrrmRRRRmrRccrmAAWSPo.",  # 18 outer wall vertical drop begins at x=1,30!
        ".oSHLPWmmmmrAAmmmmAArrmmAAWPPdo.",  # 19 seamless octagonal outer wall!
        ".odHLLPPPooPPPPPPPPooPPPLLPPddo.",  # 20 wide 3/4 front stone coping top
        "..odHHLLLPPPPooPPPPPPPLLHHHddos.",  # 21 coping front bevel + side masonry
        "..oddooooooooooooooooooooooddos.",  # 22 continuous front coping lip (no pinch!)
        "..oSSdoSSSSddoSSSSddoSSSSdddoos.",  # 23 curved/octagonal dressed masonry course 1
        "..oSSdoSSSSddoSSSSddoSSSSdddoos.",  # 24 individual cut granite blocks
        "...oddoSSddddoSSddddoSSddddoos..",  # 25 stepped octagonal corner blocks
        "...ookooooooookooooookooooookss.",  # 26 horizontal mortar course
        "....odddoSSSSddoSSSSddoSSSddos..",  # 27 grounded granite plinth course
        ".....kkkkkkkkkkkkkkkkkkkkkkkkss.",  # 28 octagonal base outline
        "......ssssssssssssssssssssssss..",  # 29 mead-hall floor contact shadow
        "........ssssssssssssssssssss....",  # 30
        "................................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 7. sn-fish-rack (32x32) — 생선 말리는 덕장(대구 줄줄이, 작은 박공 지붕)
# Outdoor Nordic fjord stockfish drying rack:
# Small pitched gable timber canopy roof (`작은 박공 지붕` — gentle central peak
# at y=1 sloping down to eaves at y=4 with deep 6px 3/4 snow-covered roof planes,
# exposed weathered spruce shingle eaves, and corner icicles), sturdy A-frame
# spruce posts with front/back leg depth offset, and 5 staggered hand-hung split
# Arctic cod (`대구 줄줄이`) with distinct V-forked tails, side fins, silver
# dorsal skin, and cured amber stockfish bellies!
# ---------------------------------------------------------------------------
def make_fish_rack(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep timber outline
        "o": R["kuro"][1],       # #162132 cool snow/fish dark outline
        # Snow & icicles on small pitched gable roof
        "S": R["white"][6],      # #f7fbff sunlit gable ridge snow / icicle glint
        "W": R["white"][5],      # #e6f0fc bright snow cap
        "N": R["white"][4],      # #d8e3f0 mid snow slope
        "n": R["coolwhite"][3],  # #bcccdd shaded right-pitch snow slope
        "c": R["coolwhite"][1],  # #798b9f snow eave underside lip
        "I": R["glass"][6],      # #c4e0e4 icicle highlight
        "i": R["glass"][4],      # #5490a8 icicle cyan body
        # Weathered spruce roof & timber frame
        "T": R["cha"][5],        # #b47a4c lit spruce gable fascia / post bevel
        "P": R["cha"][4],        # #95593f mid spruce post / beam
        "p": R["cha"][3],        # #77423a roof shingle plank
        "w": R["cha"][2],        # #5a2e33 shaded timber / back leg
        "d": R["cha"][1],        # #3d1f30 deep roof eave shadow
        # Hemp twine & hanging Arctic stockfish (대구)
        "t": R["yellow"][3],     # #c0b088 twine tie
        "F": R["kinari"][5],     # #e6edf3 pale silver belly highlight
        "f": R["kinari"][3],     # #c0c9d2 cured cod silver-grey skin
        "g": R["steel"][3],      # #5c6a7a slate dorsal back & fin
        "a": R["cha"][6],        # #d0a068 cured amber cod split flesh
        # Ground shadow
        "s": R["pavement"][0],   # #1f2b3b outdoor ground cast shadow
        "z": R["ink"][0],        # #0b1729 deep post contact shadow
    }
    rows = [
        ".............oooooo.............",  # 0 subtle gable ridge peak!
        ".........ooooSSSSSSoooo.........",  # 1 pitched snow-draped ridge crest
        ".....ooooSSWWWWWWWWWWNNoooo.....",  # 2 left pitch lit (W), right pitch shaded (N)
        "...ooSSWWWWWWWWWWWWWNNNNNNNoo...",  # 3 unmistakable 작은 박공 지붕 + 3/4 depth!
        "..oSSWWWWWWWWWWTTWWNNNNNNNNNno..",  # 4 front gable apex timber trim peeking
        "..oNWWWWWWNNccTTTTccnnNNNNNNnk..",  # 5 pitched front gable bargeboards (T)
        "..onnNNNnnccppdwwdppccnnnnnnck..",  # 6 exposed spruce shingles under gable
        "..kccTTcdddddkPPPPkdddddcTTcck..",  # 7 eave shadow + kingpost tie-beam
        "..kIdddkPPPPPPPPPPPPPPPPkdddIk..",  # 8 main horizontal drying beam + icicles!
        "...i..kPwddddddddddddddwPk..i...",  # 9 knee braces + icicle tips
        ".....kPPk.t...t...t...t..tkPPk..",  # 10 5 twine ties along drying pole
        ".....kPwkfkf.oko.fkf.oko.fkfPk..",  # 11 V-forked cod tails tied at top!
        ".....kPwk.o...o...o...o...o.Pk..",  # 12 narrow tail stalks (unmistakable fish!)
        ".....kPwkofg.kfa.ofg.kFa.ofgPk..",  # 13 bodies flare out (alternating skin/flesh)
        ".....kPwkkFaokfagkFaokfagkFaPk..",  # 14 plump cod bodies + side pectoral fins!
        ".....kPwkkfa.kFa.kfa.kfa.kFaPk..",  # 15 staggered mid-bellies
        ".....kPwkofg.ofg.kFg.ofg.kfaPk..",  # 16 dorsal sheen & cured amber split flesh
        ".....kPwk.fa.kfa.ofa..fa.ofgPk..",  # 17 tapering V-cut headless collar
        ".....kPwk.o..ko...fa..o..kfkPk..",  # 18 staggered cod lengths (organic, not stamped!)
        ".....kPwk.........o.......o.Pk..",  # 19 clean air space beneath hanging cod
        "....kTPwkk..................kTPk",  # 20 back leg offset begins (Class C 3/4!)
        "...kTPk.kwk................kwkPk",  # 21 front post forward + darker back leg
        "...kPPk.kkk................kkkPk",  # 22 back skid feet touch ground higher
        "...kPPk..ss..ss..ss..ss..ss..kPk",  # 23 ground shadow cast by hanging cod
        "..oSWPPk....................kPSo",  # 24 snow tufts piled against front posts
        ".oSSWWNPk..................kPWSo",  # 25 front timber feet grounded lower
        ".oNWWnnckk................kkcnNo",  # 26
        "..oocckkkzss............sszkkcoo",  # 27 post bases + snow mounds
        "....sssssss..............sssssss",  # 28 grounded contact shadow
        "................................",  # 29
        "................................",  # 30
        "................................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 8. sn-fishing-spot (32x16) — 얼음 낚시 자리(구멍·낚싯대·통 의자·물고기)
# Complete 32x16 frozen-lake ice-fishing vignette with all 4 named props:
# 1) Left: coopered wooden barrel stool (4px 3/4 oval top + iron hoops)
# 2) Center-up: angled spruce jigging rod over the hole + taut line + red bobber
# 3) Center-low: chiselled 3/4 oval ice hole showing snowy rim, 2px cyan cut-ice
#    wall thickness on north inner arc, and deep dark Arctic lake water
# 4) Right: unmistakable sleek freshly caught Arctic char / trout lying whole on
#    the ice (pointed head + dark eye + arched silver-teal back + rosy salmon
#    belly + dorsal fin + crisp V-forked tail fin!).
# ---------------------------------------------------------------------------
def make_fishing_spot(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 dark wood/fish eye outline
        "o": R["kuro"][1],       # #162132 crisp prop outline
        # Barrel stool (left)
        "T": R["cha"][6],        # #d0a068 stool 3/4 oval seat highlight
        "P": R["cha"][5],        # #b47a4c stool top mid / rod wood
        "p": R["cha"][4],        # #95593f barrel stave lit
        "w": R["cha"][2],        # #5a2e33 barrel stave dark
        "I": R["steel"][3],      # #5c6a7a barrel iron hoop
        "i": R["steel"][1],      # #263343 barrel iron hoop shadow
        # Snow & chiselled ice hole (center)
        "S": R["white"][6],      # #f7fbff fresh snow chip highlight / bobber top
        "W": R["white"][5],      # #e6f0fc snow rim around hole
        "N": R["coolwhite"][3],  # #bcccdd shaded snow rim
        "n": R["coolwhite"][1],  # #798b9f deep snow rim shade
        "C": R["glass"][6],      # #c4e0e4 inner cut ice wall highlight
        "c": R["glass"][4],      # #5490a8 inner 2px vertical ice thickness
        "u": R["glass"][2],      # #224868 water ripple ring
        "D": R["navy"][1],       # #181c4c deep Arctic water
        "d": R["navy"][0],       # #0e1030 abyssal water core
        # Fishing line, bobber & freshly caught Arctic char (right)
        "L": R["coolwhite"][4],  # #d5e3f3 taut vertical fishing line
        "R": R["red"][3],        # #b84434 red bobber & char salmon belly
        "r": R["orange"][4],     # #e8a448 rod wrap & warm belly highlight
        "F": R["white"][6],      # #f7fbff fish bright silver belly glint
        "f": R["steel"][5],      # #a1aebe fish silver flank
        "g": R["teal"][2],       # #20706c Arctic char teal-slate dorsal back
        "G": R["teal"][4],       # #6cbca0 dorsal fin highlight
        "s": R["pavement"][0],   # #1f2b3b grounded contact shadow on ice
    }
    rows = [
        "............kk..................",  # 0 arched rod tip
        "..........kkPPk.................",  # 1 flexible spruce jigging rod
        ".........kPPk..L................",  # 2 taut fishing line drops from tip
        "..kkkkk.kPk....L................",  # 3 barrel stool back + rod shaft
        ".kTTPPPkrk.....L................",  # 4 stool 4px 3/4 oval top + reel wrap
        ".kTPPPPpk....ooLoooo............",  # 5 stool top + snowy ice-hole back rim
        ".kTTTTTpk..ooSWLWWWWoo..........",  # 6 stool front bevel + chipped snow rim
        ".kIIIIIik.oSWCCLCcCCWWo.........",  # 7 iron hoop + 2px cyan cut ice wall
        ".kpwpwpwk.oWccuSRucccWo..ooo....",  # 8 bobber in water + snow tuft behind fish
        ".kpwpwpwk.oWcduuuuddcWooSWNooo..",  # 9 deep water ripple + dorsal fin (G)
        ".kIIIIIik.oWddddddddWWoonggGGoo.",  # 10 arched teal-slate char back + tail fin top
        "oSWpwpwk..oNWddddddWWNooFgkffffo",  # 11 pointed fish head (eye k), silver flank, tail!
        "oNWWkkkss..ooWWWWWWNoo.oFFRrrf.o",  # 12 rosy-salmon belly + forked V-tail notch!
        ".oNNoosss....ooooooo....ooooooos",  # 13 grounded fish belly & lower tail fin on ice
        "..sss.........sssss......ssssss.",  # 14 clean grounded shadows
        "................................",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 9. sn-frozen-chest (16x16) — 얼음에 갇힌 궤짝
# Clear 3/4 Nordic banded treasure chest (continuous 5px 3/4 lid + overhang
# eave + front face + glowing gold shield lockplate) diagonally encased in
# jagged translucent glacier crystal spires: exposed warm spruce & gold clasp
# emerging on the lower-left/center while faceted cyan-blue glacier crystal
# spikes wrap diagonally over the top-right lid and base!
# ---------------------------------------------------------------------------
def make_frozen_chest(R: dict) -> Image.Image:
    L = {
        "o": R["glass"][0],      # #0e1630 deep abyssal ice-cavern outline
        "k": R["darkwood"][0],   # #120d14 exposed chest dark edge
        "S": R["white"][6],      # #f7fbff sharp crystal facet specular edge
        "W": R["glass"][6],      # #c4e0e4 pale glacier table top
        "C": R["glass"][5],      # #86b8c8 bright cyan glacier facet
        "B": R["glass"][4],      # #5490a8 mid translucent ice
        "b": R["glass"][3],      # #346a86 deep refracted ice over chest
        "d": R["glass"][2],      # #224868 dark ice base facet
        "N": R["blue"][4],       # #6c98cc refracted iron strap inside ice
        "n": R["blue"][2],       # #2c4c90 refracted chest wood inside ice
        "T": R["cha"][6],        # #d0a068 exposed chest lid front bevel
        "P": R["cha"][5],        # #b47a4c exposed warm spruce lid top
        "w": R["cha"][3],        # #77423a exposed chest front timber
        "D": R["cha"][1],        # #3d1f30 exposed lid eave shadow
        "I": R["steel"][4],      # #7d8b9b exposed left iron strap
        "G": R["yellow"][5],     # #edecce glinting treasure gold lock highlight
        "g": R["orange"][4],     # #e8a448 golden lockplate & trim
        "s": R["ink"][0],        # #0b1729 cavern floor shadow
    }
    rows = [
        ".........ooo....",  # 0 jagged glacier crystal crown jutting top-right
        "..oooooooSWCoo..",  # 1 frost-glazed back rim + sharp crystal spire
        ".oSWWPPPSWWWCSo.",  # 2 frost rime left + exposed spruce lid + crystal table
        ".oSCIPPPPSWCCBo.",  # 3 5px 3/4 chest lid fused under creeping frost!
        "..kIIPPPWSCCBno.",  # 4 diagonal ice facet veiling right lid & iron strap
        "..kIITTTWSCBNNBo",  # 5 continuous lid front bevel (T -> W -> N refracted!)
        ".ooDDDDDSCbbddBo",  # 6 continuous overhanging lid eave across wood & ice!
        "oSWIwWgGgCbnnNbo",  # 7 left ice shard + glinting gold shield lockplate!
        "oSCBwwgkGSCbnNbo",  # 8 half-frozen brass keyhole + refracted right strap
        ".oCBwwwggBCbnnbo",  # 9 warm spruce front center + translucent cyan ice
        "..kIwwwwwSCbbdbo",  # 10 creeping frost teeth gripping lower chest front
        ".oSWIwwwSWWCddo.",  # 11 basal ice shards erupting around chest corners
        ".oSCCkkkSWCCdSo.",  # 12 frozen crystal skirt locking chest to cavern floor
        "..ooodddooooddos",  # 13 jagged crystalline footprint
        "...sssssssssssss",  # 14 grounded cavern shadow
        ".........ssssss.",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 10. sn-hay (16x16) — 건초 더미(눈 모자)
# Grounded bell-mound Nordic farmstead haystack (flaring wide at the base with
# splayed shaggy straw wisps so it never looks like an acorn/ball), wooden
# center-pole finial tip peeking through a plump scalloped 3/4 winter snow
# bonnet, layered golden-amber thatch, and a small snow drift at left base.
# ---------------------------------------------------------------------------
def make_hay(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d deep hay/wood base outline
        "o": R["concrete"][1],   # #455363 soft snow cap outline
        "p": R["cha"][3],        # #77423a wooden hay-pole finial shade
        "P": R["cha"][5],        # #b47a4c lit wooden pole tip
        "S": R["white"][6],      # #f7fbff sunlit snow bonnet peak
        "W": R["white"][5],      # #e6f0fc bright snow cap
        "N": R["white"][4],      # #d8e3f0 mid snow dome
        "n": R["coolwhite"][3],  # #bcccdd shaded snow skirt
        "c": R["coolwhite"][1],  # #798b9f snow overhang lip shade
        "Y": R["yellow"][5],     # #edecce bright sunlit straw wisp
        "H": R["yellow"][4],     # #dbd2a8 golden hay highlight
        "h": R["yellow"][3],     # #c0b088 mid dry hay
        "g": R["orange"][4],     # #e8a448 warm amber straw lock
        "m": R["yellow"][2],     # #978567 shaded hay thatch
        "d": R["yellow"][1],     # #6b5949 deep hay under-thatch shadow
        "s": R["pavement"][0],   # #1f2b3b outdoor ground shadow
    }
    rows = [
        ".......kk.......",  # 0 central Nordic hay-pole finial
        "......kPpk......",  # 1 wooden pole tip peeking through snow
        "....ooSSWWSoo...",  # 2 plump rounded snow bonnet crown
        "...oSSWWWWWWNo..",  # 3 3/4 sunlit snow dome
        "..oSSWWWWWWWWNo.",  # 4
        "..oSWWWWWNNNNnno",  # 5 thick snow cap wrapping dome
        ".oSWWNNnncNNNnco",  # 6 scalloped dripping snow skirt
        ".onNnccddccnncck",  # 7 snow overhang shadow onto hay
        ".kcYHghHHhgdmmhk",  # 8 golden-amber straw locks emerging
        ".kHYghYHhhghmmhk",  # 9 haystack flaring outward toward base!
        "kHYhghHghmhhmdmk",  # 10 wide shaggy straw thatch (16px wide)
        "khHghmhhmmhmdmdk",  # 11 full grounded bell-shaped skirt
        "oSWkhghmmmmddmdk",  # 12 small snow tuft at left + splayed right straw
        "oSSWnhddmmddddks",  # 13 grounded flat base skirt (no inward pinch!)
        "oNNnckkkkkkkkkss",  # 14 broad anchored haystack footprint
        ".ooosssssssssss.",  # 15 contact shadow
    ]
    return render_grid(rows, L)


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    generators = {
        "sn-cauldron-in": (16, 32, make_cauldron_in),
        "sn-chest": (16, 16, make_chest),
        "sn-crates": (32, 32, make_crates),
        "sn-drift": (32, 16, make_drift),
        "sn-drying-herbs": (32, 16, make_drying_herbs),
        "sn-firepit": (32, 32, make_firepit),
        "sn-fish-rack": (32, 32, make_fish_rack),
        "sn-fishing-spot": (32, 16, make_fishing_spot),
        "sn-frozen-chest": (16, 16, make_frozen_chest),
        "sn-hay": (16, 16, make_hay),
    }

    for item_id, (ew, eh, fn) in generators.items():
        img = fn(ramps)
        assert img.size == (ew, eh), f"{item_id}: size {img.size} != {(ew, eh)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, "PNG")
        print(f"Wrote {out_path} ({ew}x{eh})")


if __name__ == "__main__":
    main()
