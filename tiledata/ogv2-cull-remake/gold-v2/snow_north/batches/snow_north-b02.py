#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for snow_north-b02 (10 items).

Every sprite is individually hand-crafted for Nordic winter / snow_north 3/4 top-down
orthographic perspective using ONLY locked palette colors from snow-north.json,
binary alpha (0 or 255), and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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
            px[x, y] = legend[ch]
    return img


def put(px, w: int, h: int, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c


def hline(px, w: int, h: int, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, c)


# ---------------------------------------------------------------------------
# 1. sn-birch-s (16x48) — 어린 자작(가는 줄기 둘)
# Balanced twin-stemmed young silver birch sapling (16x48):
# Two slender white-bark stems emerge from a centered snow-banked root crown
# (y=41..45) and diverge in a graceful natural V — taller left stem arching
# slightly left-then-up (peaking y=2), shorter right stem leaning gently right
# (branching y=8..24) — with airy winter twigs on both left & right sides,
# dark horizontal birch lenticel ticks, and sleek snow ribbons in branch forks.
# ---------------------------------------------------------------------------
def make_birch_s(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d dark birch lenticel scar / contour
        "r": R["wood"][1],       # #2d232d rear dark twig
        "t": R["wood"][2],       # #403239 mid winter twig
        "w": R["cha"][2],        # #5a2e33 reddish-brown birch twig
        "l": R["cha"][3],        # #77423a sunlit birch twig
        "B": R["white"][6],      # #f7fbff sunlit white birch bark
        "b": R["kinari"][5],     # #e6edf3 creamy white birch bark
        "m": R["kinari"][3],     # #c0c9d2 mid birch cylinder
        "g": R["kinari"][1],     # #7e8893 shaded right birch bark
        "e": R["stone"][1],      # #374251 dark right bark contour
        "S": R["white"][6],      # #f7fbff fresh snow crest
        "W": R["white"][4],      # #d8e3f0 snow mid
        "C": R["coolwhite"][3],  # #bcccdd cool snow shade
        "c": R["coolwhite"][1],  # #798b9f shaded snow edge
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................",  # 0
        "......t.........",  # 1
        "....t.lw.t......",  # 2
        "...tw..lwtw.....",  # 3
        "....lw.Swt..t...",  # 4
        "..t..Swlw..tw...",  # 5
        ".tw..rlBwr.Swt..",  # 6
        "..Swr.Bme..Cw.t.",  # 7
        "...CwSkge..t.tw.",  # 8
        "....twBmw.Swtw..",  # 9
        "..t..rBge..wSCt.",  # 10
        ".twS.kme..r.bwt.",  # 11
        "..SwtBge.Swrbge.",  # 12
        "...CwBme..Cwbge.",  # 13
        "..r.rkge...rkme.",  # 14
        ".SwS.Bme..t.bge.",  # 15
        "..CwSBge..Swbge.",  # 16
        "...twkme...Cbge.",  # 17
        "....rBge...rkgew",  # 18
        "..t..Bme..t.bSCw",  # 19
        ".SwS.kge..Swbwt.",  # 20
        "..CwtBme...Cbge.",  # 21
        "....rBge...kge..",  # 22
        "....kBme..kbge..",  # 23
        ".....Bge..Sbge..",  # 24
        ".....kme..Cbge..",  # 25
        ".....Bge..kge...",  # 26
        ".....Bme..bge...",  # 27
        ".....kge.kbge...",  # 28
        ".....Bme.bge....",  # 29
        ".....Bge.kge....",  # 30
        ".....kme.bge....",  # 31
        ".....Bgekbge....",  # 32
        ".....Bme.kge....",  # 33
        ".....kge.bge....",  # 34
        "......Bmege.....",  # 35
        "......Bkbge.....",  # 36
        "......kmkge.....",  # 37
        "......Bgbge.....",  # 38
        "......Bmkge.....",  # 39
        ".....kBgbge.....",  # 40
        "....SSBmkSWc....",  # 41
        "...cSSSSWWWCCc..",  # 42
        "..cSSWWWWCCCCcc.",  # 43
        "..ccCCCCcccczzzs",  # 44
        "...zzzzzzzzzzzss",  # 45
        "....szzzzzzzzss.",  # 46
        "................",  # 47
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 2. sn-boat (48x16) — 뒤집어 둔 나무배(배 밑이 위로, 눈 덮임)
# Overturned Nordic clinker-built wooden skiff resting upside-down on shore
# timber skids (48x16). Crisp upturned Viking/Nordic pointed stemposts at bow
# & stern, raised horizontal central keel spine peeking through a thick snow
# drift blanket, overlapping lapstrake planks with iron rivets, and skids.
# ---------------------------------------------------------------------------
def make_boat(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d tarred wood / clinker seam outline
        "r": R["darkwood"][2],   # #2d2128 deep hull shadow
        "d": R["cha"][2],        # #5a2e33 dark weathered spruce plank
        "m": R["cha"][3],        # #77423a mid spruce clinker plank
        "w": R["cha"][4],        # #95593f warm spruce hull plank
        "l": R["cha"][5],        # #b47a4c lit upper plank / keel bevel
        "h": R["cha"][6],        # #d0a068 sunlit wood highlight / keel spine
        "i": R["steel"][3],      # #5c6a7a iron clinker rivet / stem band
        "S": R["white"][6],      # #f7fbff sunlit snow drift crest
        "W": R["white"][4],      # #d8e3f0 mid snow blanket
        "C": R["coolwhite"][3],  # #bcccdd cool shaded snow slope
        "c": R["coolwhite"][1],  # #798b9f snow underside contour
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................................................",  # 0
        "..............cSSSSSSSSSSSSSSSSc................",  # 1
        "..........ccSSSSSSSSSSSSSSSSSSSSWWcc............",  # 2
        ".......kkcSSSSSWWWWWWWWWWWWWWWSSSSWWCckkk.......",  # 3
        "..kk.khlwSSSSWWWWCCCCCCCCCCCWWWWSSSSWWCwmddk.kk.",  # 4
        ".khlkhhlllcSSWWCCchhhhhhllllccCCWWWSSSWCllhhmkdk",  # 5
        ".kikhlhhllkcSSWWCckmmmmwwwwwkccCCWWSSWWcllwwmdik",  # 6
        ".kikkllllwwkcSSWCcwwwwmmmmmmwwccCCWWWCcllwwwmrik",  # 7
        "..kdkkmmwwwwkccCCccmmmmmmmmwwwwccccccwwmmmmmdrk.",  # 8
        "...krdkkmmmmwwkkkkkimmmwwwwwmmmmkkkkkmmmmdddrk..",  # 9
        "....krddkkmmmmwwwwmmddddimmmmddddimmmmddddkrk...",  # 10
        "....czrddkkkkmmmmddddddmmmmmmddddddddkkkkrrzs...",  # 11
        "..cSSWWkrddddkkkkkkkkkkkkkkkkkkkkkkkkddrkrzzs...",  # 12
        ".cSSWWCCczzzkhlmkzzzzzzzzzzzzzzzzzzkhlmkzzzzss..",  # 13
        "..ccCCCCzzzzkkkkzzzzzzzzzzzzzzzzzzzkkkkzzzzss...",  # 14
        "....szzzzzzzzzssssssssssssssssssssssszzzzss.....",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 3. sn-bonfire (32x32) — 모닥불(돌 고리 속 타는 장작)
# Roaring Nordic camp bonfire inside a 3/4 elliptical ring of frost-dusted
# fjord stones (32x32). Multi-tongued dancing blaze with white-hot heart,
# golden-amber & crimson outer tongues, rising sparks, chunky 3D crossed split
# spruce logs jutting out with glowing ember cracks, and firelit inner stones.
# ---------------------------------------------------------------------------
def make_bonfire(R: dict) -> Image.Image:
    L = {
        "Y": R["white"][6],      # #f7fbff white-hot flame heart
        "y": R["yellow"][5],     # #edecce pale ivory-yellow inner flame
        "G": R["orange"][5],     # #f6cc7c bright golden flame
        "O": R["orange"][4],     # #e8a448 vivid amber-orange flame / spark
        "o": R["orange"][3],     # #d07a2c deep orange flame / warm stone glow
        "R": R["red"][4],        # #d86a44 bright red-orange ember / tongue
        "r": R["red"][3],        # #b84434 crimson outer flame
        "a": R["red"][2],        # #8e2a30 dark ember / deep coal
        "k": R["darkwood"][1],   # #1e161d charred wood outline
        "x": R["darkwood"][2],   # #2d2128 burnt charcoal log
        "d": R["cha"][2],        # #5a2e33 dark spruce log
        "w": R["cha"][4],        # #95593f warm firelit log
        "l": R["cha"][5],        # #b47a4c bright firelit log bevel / end-grain
        "K": R["kuro"][1],       # #162132 stone dark outline
        "1": R["stone"][1],      # #374251 stone deep shadow
        "2": R["stone"][2],      # #5b6776 stone mid-dark
        "3": R["stone"][3],      # #7d8998 stone mid
        "4": R["stone"][4],      # #949fad stone lit top
        "S": R["white"][6],      # #f7fbff snow highlight on outer stones
        "W": R["white"][4],      # #d8e3f0 snow mid
        "C": R["coolwhite"][3],  # #bcccdd cool snow shade
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "...............O................",  # 0
        "...........R...r....o...........",  # 1
        "...........r...rO...............",  # 2
        "..........rO..rGO...r...........",  # 3
        "..........rO..rGOr..rO...R......",  # 4
        ".......r..rGO.rGGr.rOO..........",  # 5
        "......rO..rGOrOGGOrOGOr.........",  # 6
        "......rGO.rGGOGyyGOGGOr.........",  # 7
        ".....rOGOrOGGyyyyyGGGOr..r......",  # 8
        ".....rOGGOGGyyYYYyyGGOr.rO......",  # 9
        ".....rOGGGGGyYYYYYyGGGOrrOr.....",  # 10
        "....rOOGGyyGyYYYYYyyGGGOOOr.....",  # 11
        "....rOGGyyyyYYYYYYYyyGGGGOrr....",  # 12
        "....rOGGyyYYYYYYYYYyyyGGGOOr....",  # 13
        "...KrOOGyyYYYYYYYYYYyyGGGOOrK...",  # 14
        "..KSWroOGyyYYYYYYYYyyGGGOorWSK..",  # 15
        ".KSW3oOOGGyyyYYYYyyyGGGOOoo3CWK.",  # 16
        ".KWC2kllwOGGyyyyyyGGGOwllwk2CWK.",  # 17
        "KSW3kdlwwOORGGGGGGROOwwlddk33SWK",  # 18
        "KWC21kddlwROROOOOORORwlddk122CWK",  # 19
        "K321kxRRkllwwRRRRRwwllkRRxk122CK",  # 20
        "KSW2kxddwkllwwOROwwllkwddxk2SWCK",  # 21
        "KWC31kkllwwkRkwlwkRkwwllkk12CW2K",  # 22
        ".K21KKkllddkRRwdwRRkddllkK121K..",  # 23
        ".KSWW3KkkxkkxRRRRRxkkxkkK3SWCK..",  # 24
        "..KCC21KKo34KoooooK43oKK122CC1K.",  # 25
        "..K211KKSSW43KoooK34WSKK11211Kz.",  # 26
        "...KKKKSWW321K343K123WWSKKKKKzzs",  # 27
        "....zzK32211KK221KK11221Kzzzzss.",  # 28
        ".....zzKKKKKzzKKKzzKKKKKzzzzss..",  # 29
        ".......szzzzzzzzzzzzzzzzzzss....",  # 30
        ".........ssssssssssssssss.......",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 4. sn-boulder-l (32x32) — 눈 덮인 큰 바위
# Massive craggy Nordic fjord granite boulder (32x32) with stepped angular
# peak silhouette (left-center high crag + stepped ridge + lower right granite
# shoulder), wind-sculpted 3/4 snow blanket overhanging deep rock fissures,
# exposed diagonal granite ridge, crisp faceted cliff planes, and snow drift.
# ---------------------------------------------------------------------------
def make_boulder_l(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][1],       # #162132 deep rock outline / fissure
        "0": R["stone"][0],      # #1d2836 darkest granite crack
        "1": R["stone"][1],      # #374251 deep shaded right cliff face
        "2": R["stone"][2],      # #5b6776 mid-dark granite facet
        "3": R["stone"][3],      # #7d8998 mid slate-granite plane
        "4": R["stone"][4],      # #949fad sunlit left granite facet
        "5": R["stone"][5],      # #b1bbc9 bright granite ridge highlight
        "i": R["ibushi"][3],     # #576270 secondary cool rock plane
        "S": R["white"][6],      # #f7fbff sunlit fresh snow crest
        "s": R["white"][5],      # #e6f0fc bright snow upper slope
        "W": R["white"][4],      # #d8e3f0 mid snow blanket
        "C": R["coolwhite"][3],  # #bcccdd cool shaded snow
        "c": R["coolwhite"][1],  # #798b9f snow overhang underside
        "z": R["ink"][0],        # #0b1729 contact shadow
        "x": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................................",  # 0
        ".........ccSSSSSc...............",  # 1
        ".......ccSSSSSSSSScc............",  # 2
        ".....ccSSSSSSSSSSSssWccc........",  # 3
        "....cSSSSSSSSSSSsssWWWWWCc......",  # 4
        "...cSSSSSSSSSSsssWWWWWWWCCCc....",  # 5
        "..cSSSSSSSSssWWWW543WWWWCCCc....",  # 6
        "..cSSSSSSssWWWW55432cWWWWCCCc...",  # 7
        ".cSSSSSssWWWWc544320cWWWWCCcc...",  # 8
        ".cSSSSsWWWWCCc443320kcWWcSSSSSc.",  # 9
        ".cSSSWWWWCCCck4332201kccSSSSSSWc",  # 10
        ".kccWWWCCCcc5443320112cSSSSsWWWc",  # 11
        ".k54ccCCcc554433220122cSSsWWWWCc",  # 12
        "k55443ccc5444332201123ccWWWWCCCc",  # 13
        "k5444333444333220112344cccCCCcck",  # 14
        "k4443333333322201112443332cccc1k",  # 15
        "k44333ii33222201112343322211111k",  # 16
        "k4333iii22220011103333222111011k",  # 17
        "k333iii222003431023322221110111k",  # 18
        "k33222222045443202222211110111kk",  # 19
        "k32222220444332202221111101111k.",  # 20
        "k22221104433322101211110011111k.",  # 21
        ".k221104433222110111110111111kz.",  # 22
        ".k21110333222111011110111111kzzx",  # 23
        ".cSW1103322211100111111111kkzzzx",  # 24
        "cSSWWc022211110k00111111kkzzzzxx",  # 25
        "cSWWCCck111110kzzkkkkkkkzzzzzxx.",  # 26
        ".ccCCCcckkkkkkzzzzzzzzzzzzzzxx..",  # 27
        "...czzzzzzzzzzzzzzzzzzzzzzxxx...",  # 28
        ".....xxxxxxxxxxxxxxxxxxxxxx.....",  # 29
        "................................",  # 30
        "................................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 5. sn-boulder-s (16x16) — 눈 덮인 바위(작음)
# Angular fractured fjord boulder (16x16) with asymmetric stepped rock peak
# (high left granite crown + lower right stone shelf), 4-5px 3/4 snow blanket,
# crisp diagonal fissure, sunlit/shaded stone facets, and grounded shadow.
# ---------------------------------------------------------------------------
def make_boulder_s(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][1],       # #162132 rock outline
        "0": R["stone"][0],      # #1d2836 rock crack
        "1": R["stone"][1],      # #374251 dark right rock face
        "2": R["stone"][2],      # #5b6776 mid-dark granite
        "3": R["stone"][3],      # #7d8998 mid granite
        "4": R["stone"][4],      # #949fad sunlit left granite
        "5": R["stone"][5],      # #b1bbc9 granite ridge highlight
        "S": R["white"][6],      # #f7fbff sunlit snow crest
        "W": R["white"][4],      # #d8e3f0 snow mid
        "C": R["coolwhite"][3],  # #bcccdd cool snow shade
        "c": R["coolwhite"][1],  # #798b9f snow overhang edge
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................",  # 0
        "...ccSSSSc......",  # 1
        "..cSSSSSSSWc....",  # 2
        ".cSSSSSWWWWCcc..",  # 3
        ".cSSSWWWCCcSSSWc",  # 4
        ".kccCCCc54cSWWCc",  # 5
        "k554ccc4430cCCck",  # 6
        "k54433333202321k",  # 7
        "k44332222012211k",  # 8
        "k43322210112111k",  # 9
        "k3222110111111kz",  # 10
        ".k22111011111kzs",  # 11
        "cSW1110k111kkzzs",  # 12
        "cWCCckkkkkkzzzzs",  # 13
        ".cczzzzzzzzzzss.",  # 14
        "...ssssssssss...",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 6. sn-brazier (16x32) — 쇠 화로(타오름)
# Standing forged-iron Nordic plaza brazier (16x32) with vivid multi-tongued
# flame & sparks, 3/4 elliptical iron fire-basket rim cradling glowing coals,
# vertical wrought-iron cage ribs with hot ember light shining between bars,
# brass-studded iron collar, and airy open tripod iron legs with 3/4 depth.
# ---------------------------------------------------------------------------
def make_brazier(R: dict) -> Image.Image:
    L = {
        "Y": R["white"][6],      # #f7fbff white-hot flame core
        "y": R["yellow"][5],     # #edecce pale yellow inner flame
        "G": R["orange"][5],     # #f6cc7c bright golden flame
        "O": R["orange"][4],     # #e8a448 amber flame / brass stud
        "R": R["red"][4],        # #d86a44 red-orange coal glow
        "r": R["red"][3],        # #b84434 crimson outer flame
        "k": R["kuro"][1],       # #162132 forged iron outline
        "d": R["steel"][1],      # #263343 dark iron / rear leg
        "m": R["steel"][2],      # #3f4c5c mid-dark iron
        "i": R["steel"][3],      # #5c6a7a mid steel rib
        "l": R["steel"][4],      # #7d8b9b sunlit iron rim / left leg
        "h": R["steel"][5],      # #a1aebe bright iron highlight
        "W": R["white"][4],      # #d8e3f0 frost / snow touch on foot
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft shadow
    }
    rows = [
        "........O.......",  # 0
        ".....r..r.......",  # 1
        ".....rO..O......",  # 2
        ".....rGO..r.....",  # 3
        "....rOGOr.rO....",  # 4
        "....rOGGOrGOr...",  # 5
        "...rOGGyyGGOr...",  # 6
        "...rOGyyYyyGOr..",  # 7
        "...rOGyYYYyyOr..",  # 8
        "...rOGyYYYYGOr..",  # 9
        "..krOGyyYYyGOrk.",  # 10
        ".khlRGGyyyyGGRmk",  # 11
        ".khROOOGGGGOOORk",  # 12
        ".khlRRRRRRRRRRmk",  # 13
        ".kkhlliiiiiimmkk",  # 14
        "..khRkOikRikRm..",  # 15
        "..klRkOikRikdm..",  # 16
        "..klmkOikRikdk..",  # 17
        "...klkRikrikdk..",  # 18
        "...khllmmmmmdk..",  # 19
        "....khlOiiOmdk..",  # 20
        "....kkkkddkkkk..",  # 21
        "...khlk.kd.kimk.",  # 22
        "...klk..kd..kmk.",  # 23
        "..khlk..kd..kimk",  # 24
        "..klk...zz...kmk",  # 25
        ".khlk........kdk",  # 26
        ".kWlk........kdk",  # 27
        ".kkkzzzz..zzzkkk",  # 28
        "..zzzzzzzzzzzzss",  # 29
        "...ssssssssssss.",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 7. sn-bunk-bed (32x48) — 이층 침대(통나무 기둥, 위아래 모피)
# Two-tier Nordic longhouse spruce-log bunk bed (32x48):
# - Rear headboard log posts (y=1..12), recessed upper-bunk side rails (y=10..18)
#   giving crisp 3/4 step-out into tall continuous front two-story log posts
#   (y=17..44) that frame both upper and lower berths.
# - Upper bunk (y=1..25): arched carved spruce headboard with brass boss,
#   twin plump linen pillows, crimson-and-gold cuff, shaggy wolf/bear fur pelt,
#   and upper spruce guardrail.
# - Lower bunk (y=26..43): shadowed berth recess, bright twin lower pillows &
#   crimson-gold trim, second plush shaggy fur pelt, and lower carved footboard.
# - Pegged 4-rung spruce bunk ladder hooked onto the right-front side (x=17..25).
# ---------------------------------------------------------------------------
def make_bunk_bed(R: dict) -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k_wood = R["darkwood"][1]   # #1e161d wood outline
    k_deep = R["darkwood"][0]   # #120d14 deep recess shadow
    w_shd = R["darkwood"][2]    # #2d2128 dark timber shadow
    w_dark = R["cha"][2]        # #5a2e33 dark spruce
    w_mid = R["cha"][3]         # #77423a mid spruce
    w_warm = R["cha"][4]        # #95593f warm spruce
    w_lit = R["cha"][5]         # #b47a4c sunlit spruce
    w_hi = R["cha"][6]          # #d0a068 bright wood bevel
    w_cap = R["cha"][7]         # #e8c890 log end-grain highlight

    gold_h = R["orange"][5]     # #f6cc7c brass highlight
    gold_m = R["orange"][4]     # #e8a448 brass mid
    gold_d = R["orange"][2]     # #a85420 brass shadow

    red_l = R["red"][4]         # #d86a44 crimson woven blanket cuff
    red_m = R["red"][3]         # #b84434 mid crimson
    red_d = R["red"][2]         # #8e2a30 shaded crimson

    pil_h = R["white"][6]       # #f7fbff sunlit pillow
    pil_b = R["white"][5]       # #e6f0fc bright lower pillow
    pil_l = R["white"][4]       # #d8e3f0 mid-lit pillow
    pil_m = R["coolwhite"][3]   # #bcccdd pillow shade
    pil_s = R["coolwhite"][1]   # #798b9f pillow seam / contour

    fur = [
        R["cedar"][0],          # 0: #352934 deep fur crevice
        R["cedar"][1],          # 1: #4f3f46 dark pelt undercoat
        R["cedar"][2],          # 2: #6a595b mid-dark fur
        R["cedar"][3],          # 3: #867573 mid grizzled fur
        R["cedar"][4],          # 4: #a3938e warm silver-taupe fur
        R["cedar"][5],          # 5: #bdb0aa lit fur tuft
        R["cedar"][6],          # 6: #d4cbc6 frost-tipped highlight tuft
    ]

    shd_0 = R["ink"][0]         # #0b1729 contact shadow
    shd_1 = R["ink"][1]         # #1a273b soft outer shadow

    # 1. Grounded floor contact shadow (y=44..46)
    hline(px, w, h, 3, 29, 45, shd_0)
    hline(px, w, h, 4, 30, 46, shd_1)
    for sy in range(19, 46):
        put(px, w, h, 29, sy, shd_1 if sy < 35 else shd_0)
        if sy >= 35:
            put(px, w, h, 30, sy, shd_1)

    def draw_log_post(x0: int, y_top: int, y_bot: int) -> None:
        hline(px, w, h, x0 + 1, x0 + 3, y_top, k_wood)
        put(px, w, h, x0, y_top + 1, k_wood)
        put(px, w, h, x0 + 1, y_top + 1, w_cap)
        put(px, w, h, x0 + 2, y_top + 1, w_hi)
        put(px, w, h, x0 + 3, y_top + 1, w_lit)
        put(px, w, h, x0 + 4, y_top + 1, k_wood)
        put(px, w, h, x0, y_top + 2, k_wood)
        put(px, w, h, x0 + 1, y_top + 2, w_hi)
        put(px, w, h, x0 + 2, y_top + 2, w_lit)
        put(px, w, h, x0 + 3, y_top + 2, w_warm)
        put(px, w, h, x0 + 4, y_top + 2, k_wood)
        for y in range(y_top + 3, y_bot):
            put(px, w, h, x0, y, k_wood)
            if y == y_top + 3:
                put(px, w, h, x0 + 1, y, w_dark)
                put(px, w, h, x0 + 2, y, w_shd)
                put(px, w, h, x0 + 3, y, k_deep)
            else:
                put(px, w, h, x0 + 1, y, w_hi)
                put(px, w, h, x0 + 2, y, w_lit)
                put(px, w, h, x0 + 3, y, w_mid)
            put(px, w, h, x0 + 4, y, k_wood)
        hline(px, w, h, x0 + 1, x0 + 3, y_bot, k_wood)

    # 2. Upper Bunk Arched Carved Headboard (x=7..24, y=1..10)
    for x in range(7, 25):
        top_y = 1 if 11 <= x <= 20 else (2 if 9 <= x <= 22 else 3)
        put(px, w, h, x, top_y, k_wood)
        put(px, w, h, x, top_y + 1, w_hi if x < 20 else w_lit)
        put(px, w, h, x, top_y + 2, w_lit if x < 20 else w_warm)
        for y in range(top_y + 3, 10):
            c = w_warm if (y % 2 == 1) else w_mid
            if x in (7, 24):
                c = w_dark
            put(px, w, h, x, y, c)
    hline(px, w, h, 15, 16, 5, gold_h)
    hline(px, w, h, 14, 17, 6, gold_m)
    put(px, w, h, 15, 6, gold_h)
    hline(px, w, h, 15, 16, 7, gold_d)

    # Upper bunk side rails (x=3..6 and x=25..28 for y=10..21 — indented 1px from outer posts!)
    for y in range(10, 22):
        put(px, w, h, 3, y, k_wood)
        put(px, w, h, 4, y, w_hi)
        put(px, w, h, 5, y, w_warm)
        put(px, w, h, 26, y, w_warm)
        put(px, w, h, 27, y, w_dark)
        put(px, w, h, 28, y, k_wood)

    # Rear headboard log posts (y=1..12, stepping cleanly into side rails at y=13..16!)
    draw_log_post(2, 1, 12)
    draw_log_post(25, 1, 12)

    # 3. Upper Bunk Pillows (y=6..11) + Nordic Crimson/Gold Blanket Cuff (y=12..13)
    for px0, px1 in ((7, 15), (16, 24)):
        hline(px, w, h, px0 + 1, px1 - 1, 6, pil_s)
        for py in range(7, 11):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    c = pil_s
                elif py == 7:
                    c = pil_h if x < px1 - 1 else pil_l
                elif py in (8, 9):
                    c = pil_h if x < px0 + 5 else pil_l
                else:
                    c = pil_l if x < px0 + 4 else pil_m
                put(px, w, h, x, py, c)
        hline(px, w, h, px0 + 1, px1 - 1, 11, pil_s)

    for x in range(6, 26):
        put(px, w, h, x, 12, red_l if x < 22 else red_m)
        if x % 4 == 1:
            put(px, w, h, x, 13, gold_h)
        elif x % 4 in (0, 2):
            put(px, w, h, x, 13, gold_m)
        else:
            put(px, w, h, x, 13, red_d)

    # 4. Upper Bunk Shaggy Fur Pelt (y=14..21, x=6..25)
    upper_fur_rows = [
        "13566543456543345542",  # y=14
        "24565433455432345431",  # y=15
        "13455432344333454321",  # y=16
        "24565433456544543220",  # y=17
        "13455432345543343321",  # y=18
        "12345432234432234320",  # y=19
        "02344322233432223210",  # y=20
        "01233211122321112100",  # y=21
    ]
    for dy, frow in enumerate(upper_fur_rows):
        y = 14 + dy
        for dx, ch in enumerate(frow):
            put(px, w, h, 6 + dx, y, fur[int(ch)])

    # Upper Bunk Front Guardrail & Timber Apron (x=7..24, y=21..25)
    hline(px, w, h, 7, 24, 21, k_wood)
    hline(px, w, h, 7, 24, 22, w_hi)
    hline(px, w, h, 7, 24, 23, w_warm)
    hline(px, w, h, 7, 24, 24, w_dark)
    hline(px, w, h, 7, 24, 25, k_wood)
    for sx in (10, 14):
        put(px, w, h, sx, 23, gold_h)
        put(px, w, h, sx, 24, gold_d)

    # 5. Lower Bunk Berth (x=7..24, y=26..43)
    hline(px, w, h, 7, 24, 26, k_deep)

    # Lower bunk pillows (y=27..29) + lower crimson-gold cuff (y=30..31)
    for px0, px1 in ((8, 15), (16, 23)):
        hline(px, w, h, px0 + 1, px1 - 1, 27, pil_s)
        for x in range(px0, px1 + 1):
            if x in (px0, px1):
                put(px, w, h, x, 28, pil_s)
                put(px, w, h, x, 29, pil_s)
            else:
                put(px, w, h, x, 28, pil_b if x < px0 + 5 else pil_l)
                put(px, w, h, x, 29, pil_l if x < px0 + 4 else pil_m)
    for x in range(7, 25):
        put(px, w, h, x, 30, red_l if x < 18 else red_m)
        put(px, w, h, x, 31, gold_h if x % 4 == 1 else (gold_m if x % 4 in (0, 2) else red_d))

    # Lower Bunk Shaggy Fur Pelt (y=32..38, x=7..24)
    lower_fur_rows = [
        "124554323455432343",  # y=32
        "245654334565433453",  # y=33
        "135654323455444542",  # y=34
        "134554333444333431",  # y=35
        "123443222343322321",  # y=36
        "012332111223211210",  # y=37
        "011221100112110100",  # y=38
    ]
    for dy, frow in enumerate(lower_fur_rows):
        y = 32 + dy
        for dx, ch in enumerate(frow):
            put(px, w, h, 7 + dx, y, fur[int(ch)])

    # Lower Bunk Timber Footboard & Apron (x=7..24, y=39..43) + under-bed shadow (y=44)
    hline(px, w, h, 7, 24, 39, k_wood)
    hline(px, w, h, 7, 24, 40, w_hi)
    hline(px, w, h, 7, 24, 41, w_warm)
    hline(px, w, h, 7, 24, 42, w_dark)
    hline(px, w, h, 7, 24, 43, k_wood)
    for sx in (10, 14):
        put(px, w, h, sx, 41, gold_h)
        put(px, w, h, sx, 42, gold_d)
    hline(px, w, h, 7, 24, 44, shd_0)

    # 6. Tall Continuous Front Two-Story Log Posts (y=17..44 at x=2..6 & x=25..29)
    draw_log_post(2, 17, 44)
    draw_log_post(25, 17, 44)

    # 7. Pegged Spruce Bunk Ladder mounted on right-front (x=17..24, y=20..44)
    for ly in range(20, 45):
        put(px, w, h, 17, ly, k_wood)
        put(px, w, h, 18, ly, w_hi if ly > 20 else w_cap)
        put(px, w, h, 19, ly, k_wood)
        put(px, w, h, 23, ly, k_wood)
        put(px, w, h, 24, ly, w_lit if ly > 20 else w_cap)
        put(px, w, h, 25, ly, k_wood)
    hline(px, w, h, 17, 19, 19, k_wood)
    hline(px, w, h, 23, 25, 19, k_wood)
    for ry in (24, 29, 34, 39):
        hline(px, w, h, 19, 23, ry - 1, k_wood)
        hline(px, w, h, 19, 23, ry, w_cap)
        hline(px, w, h, 19, 23, ry + 1, w_dark)
        hline(px, w, h, 19, 23, ry + 2, k_deep)

    return img


# ---------------------------------------------------------------------------
# 8. sn-bush (16x16) — 눈 덮인 덤불
# Wide multi-lobed Nordic evergreen berry shrub (16x16) with asymmetric leafy
# side tufts (distinct silhouette from sn-boulder-s!), scalloped three-lobe
# snow blanket on top, rich spruce/pine needle clusters, 4 vivid crimson winter
# berries, and glimpsed woody base twigs + contact shadow.
# ---------------------------------------------------------------------------
def make_bush(R: dict) -> Image.Image:
    L = {
        "k": R["foliage"][0],    # #09202a deepest evergreen shadow / contour
        "f": R["foliage"][1],    # #043438 dark pine needle pocket
        "g": R["midori"][2],     # #2a4e48 mid-dark spruce foliage
        "G": R["midori"][3],     # #3d6a5a mid evergreen cluster
        "L": R["midori"][4],     # #588868 sunlit pine needle tip
        "H": R["midori"][5],     # #7ea67e bright frost-kissed needle highlight
        "R": R["red"][4],        # #d86a44 bright winter berry
        "r": R["red"][2],        # #8e2a30 shaded berry
        "w": R["darkwood"][1],   # #1e161d woody stem base
        "t": R["cha"][3],        # #77423a glimpsed twig
        "S": R["white"][6],      # #f7fbff sunlit snow crest
        "W": R["white"][4],      # #d8e3f0 mid snow
        "C": R["coolwhite"][3],  # #bcccdd cool snow shade
        "c": R["coolwhite"][1],  # #798b9f snow drip contour
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................",  # 0
        ".....ccSSSSc....",  # 1
        "....cSSSSSSSWc..",  # 2
        "..ccSSSSSWWWWCc.",  # 3
        ".cSSSSWWWWcSSSWc",  # 4
        ".cSWWWCCccSWWWCc",  # 5
        "kccCCccHLgcCCCck",  # 6
        "kHLggkHLLgfkLLgk",  # 7
        "kLGgRfLGggfRGgfk",  # 8
        ".kgGgfHLGgfrggk.",  # 9
        "kLggffkGgRffgfgk",  # 10
        "kgfffkkggfffkffk",  # 11
        ".kkfSWkwtwffwkk.",  # 12
        "..cSWCckwtkwkzzs",  # 13
        "...ccCzzzzzzzzss",  # 14
        ".....sssssssss..",  # 15
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 9. sn-cairn (16x32) — 돌무더기 이정표(눈 얹힘)
# Hand-stacked Nordic trail cairn waymarker (16x32): 5 balanced tiers of
# distinct flat & rounded fjord stones tapering upward from a multi-boulder
# base to a snow-crowned capstone, with snow pockets perched on projecting
# left/right stone shoulders and a weathered crimson trail ribbon knot.
# ---------------------------------------------------------------------------
def make_cairn(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][1],       # #162132 stone outline / seam
        "0": R["stone"][0],      # #1d2836 deep crevice between stacked stones
        "1": R["stone"][1],      # #374251 shaded right stone
        "2": R["stone"][2],      # #5b6776 mid-dark granite
        "3": R["stone"][3],      # #7d8998 mid granite
        "4": R["stone"][4],      # #949fad sunlit left granite
        "5": R["stone"][5],      # #b1bbc9 bright stone top bevel
        "a": R["flagstone"][2],  # #555f6c alternate slate slab mid-dark
        "b": R["flagstone"][4],  # #909aa6 alternate slate slab lit
        "R": R["red"][4],        # #d86a44 weathered trail-marker cloth knot
        "r": R["red"][2],        # #8e2a30 shaded trail ribbon tail
        "S": R["white"][6],      # #f7fbff sunlit snow cap
        "W": R["white"][4],      # #d8e3f0 mid snow
        "C": R["coolwhite"][3],  # #bcccdd cool snow shade
        "c": R["coolwhite"][1],  # #798b9f snow contour
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................",  # 0
        "................",  # 1
        "......cSSSc.....",  # 2
        ".....cSSSSWc....",  # 3
        ".....cSWWCCc....",  # 4
        ".....k54321k....",  # 5: capstone
        ".....k43321k....",  # 6
        "....cSk000kk....",  # 7
        "...cSWcbbba1k...",  # 8: tier 2 slab + snow shoulder left
        "...kccbaaaa1k...",  # 9
        "...kbaa2211kkR..",  # 10: crimson trail ribbon knot right
        "...kk000000kRr..",  # 11
        "..cSW5443321kr..",  # 12: tier 3 thick granite slab + snow left
        "..kcc44433221k..",  # 13
        "..k4433222111k..",  # 14
        "..kk32211110kk..",  # 15
        ".cSWk000000kSCc.",  # 16: snow pockets on tier 4 shoulders
        ".cWCkbb4k543cCk.",  # 17: tier 4 twin wedged stones
        ".kccbaa2k43221k.",  # 18
        ".kbaa221k32211k.",  # 19
        "..kk2110k2110kk.",  # 20
        "..cSk000k000k...",  # 21
        ".cSW443k54321k..",  # 22: tier 5 heavy foundation boulders
        ".kcc432k433211k.",  # 23
        ".k43321k332211k.",  # 24
        ".k332110222111k.",  # 25
        "cSW2110k22111kkz",  # 26
        "cSSWCckkk111kzzs",  # 27
        ".cCCCczzkkkkzzzs",  # 28
        "..czzzzzzzzzzss.",  # 29
        "....sssssssss...",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 10. sn-cauldron (16x32) — 삼발이 가마솥(위에서 보이는 국물, 김 오름)
# Outdoor camp tripod cast-iron cooking cauldron (16x32):
# - Wide splayed rustic spruce timber tripod poles (cha ramp, splaying cleanly
#   out to x=0..1 and x=14..15 with open air around the suspended pot!) lashed
#   at top apex (y=3..5) with iron suspension chain (y=6..10).
# - Airy curling white steam wisps rising from the pot past the chain (y=0..10).
# - Plump round-bellied dark cast-iron cauldron (y=11..21) with a wide 5px
#   3/4 elliptical open mouth revealing hot bubbling golden-amber stew & herbs!
# - Crackling small campfire & charred logs beneath the pot (y=22..28) + shadow.
# ---------------------------------------------------------------------------
def make_cauldron(R: dict) -> Image.Image:
    L = {
        "S": R["white"][6],      # #f7fbff bright curling steam / snow touch
        "W": R["coolwhite"][4],  # #d5e3f3 mid steam wisp
        "c": R["coolwhite"][2],  # #9daec1 soft steam curl
        "p": R["cha"][5],        # #b47a4c sunlit wooden tripod pole
        "w": R["cha"][3],        # #77423a mid spruce tripod pole / firewood
        "n": R["cha"][2],        # #5a2e33 shaded wooden tripod pole
        "x": R["darkwood"][1],   # #1e161d wood / tripod dark outline
        "k": R["kuro"][1],       # #162132 cast-iron cauldron outline
        "0": R["kuro"][0],       # #091424 deepest soot-iron belly
        "d": R["steel"][1],      # #263343 dark cast iron
        "m": R["steel"][2],      # #3f4c5c mid-dark iron
        "i": R["steel"][3],      # #5c6a7a mid steel / chain
        "l": R["steel"][4],      # #7d8b9b sunlit iron rim / belly sheen
        "h": R["steel"][5],      # #a1aebe specular iron rim highlight
        "Y": R["yellow"][5],     # #edecce stew bubble / flame core
        "G": R["orange"][5],     # #f6cc7c bright golden broth / flame
        "O": R["orange"][4],     # #e8a448 rich amber stew
        "o": R["orange"][3],     # #d07a2c deep simmering broth
        "u": R["orange"][2],     # #a85420 fire under-glow on pot bottom
        "R": R["red"][4],        # #d86a44 red-orange coal / flame
        "r": R["red"][3],        # #b84434 crimson outer flame
        "g": R["midori"][4],     # #588868 herb fleck in stew
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        ".......SW.......",  # 0: curling steam wisp above tripod
        "......SWc.c.....",  # 1
        ".....x..c.x.....",  # 2: splayed spruce tripod pole tips
        ".....xpwwnx.....",  # 3: lashed wooden tripod apex
        ".....xpkikx.....",  # 4: forged iron suspension collar
        "....xp..i.nx....",  # 5: symmetrical tripod poles + iron chain
        "....pw.SWcwn....",  # 6: rising white steam wisp
        "...xp.SWi..nx...",  # 7
        "...pw..WcSWwn...",  # 8: airy curling steam plumes
        "..xp..S.i.c.nx..",  # 9
        "..pw.kl...mkwn..",  # 10: iron bail handle arch
        ".xp.khhlllimknx.",  # 11: flared 3/4 elliptical cauldron rim top
        ".pw.khGOYYOGmkwn",  # 12: hot bubbling golden stew inside open mouth
        "xp.klGgOOYGmk.nx",  # 13: golden stew + herb fleck, air gap x=2 & x=13
        "pw.klhOOOOimk.wn",  # 14: front elliptical cauldron lip
        "xp..kklmmmdkk.nx",  # 15: neck waist under flared lip
        "pw.khllmmmd0k.wn",  # 16: plump round cast-iron belly, air gap x=2 & x=13
        "xp.khllmmdd0k.nx",  # 17
        "pw.kllmmmdd0k.wn",  # 18
        "xp..klmmddd0k.nx",  # 19: lower belly rounding inward
        "pw...kmuuuuk..wn",  # 20: warm orange firelight under-glow on pot base
        "xp....kkkkk...nx",  # 21
        "pw...rOGYYOr..wn",  # 22: crackling campfire flames centered under pot
        "xp..rOGYYYYGOrnx",  # 23
        "pw..xRGGGGGGROwn",  # 24
        "xp.xwwRRRRRRwwnx",  # 25: crossed burning logs
        "xS..kxwROORwxk.n",  # 26: snow-dusted left tripod foot + embers + right foot
        "xxzzzzkkxxxkkzxx",  # 27: grounded tripod feet & firepit contact shadow
        ".zzzzzzzzzzzzzzs",  # 28
        "..szzzzzzzzzzzss",  # 29
        "....ssssssssss..",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()

    builders = {
        "sn-birch-s": (16, 48, make_birch_s),
        "sn-boat": (48, 16, make_boat),
        "sn-bonfire": (32, 32, make_bonfire),
        "sn-boulder-l": (32, 32, make_boulder_l),
        "sn-boulder-s": (16, 16, make_boulder_s),
        "sn-brazier": (16, 32, make_brazier),
        "sn-bunk-bed": (32, 48, make_bunk_bed),
        "sn-bush": (16, 16, make_bush),
        "sn-cairn": (16, 32, make_cairn),
        "sn-cauldron": (16, 32, make_cauldron),
    }

    for item_id, (exp_w, exp_h, fn) in builders.items():
        img = fn(ramps)
        assert img.size == (exp_w, exp_h), f"{item_id}: size {img.size} != {(exp_w, exp_h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    main()
