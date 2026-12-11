#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for gothic_manor-b01 (10 items).

Every item is individually hand-crafted for Gothic Victorian manor / haunted estate
3/4 top-down orthographic perspective using ONLY locked palette colors from
gothic-manor.json, binary alpha (0 or 255), and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/gothic-manor.json"
OUT_DIR = Path(__file__).resolve().parent / "gothic_manor-b01_out"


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
# 1. gm-armor (16x32) — 갑옷 한 벌(받침대·미늘창)
# Full Gothic fluted steel plate armor mounted on a circular walnut pedestal:
# bright moonlit helmet crown & segmented shoulder pauldron top planes, dark
# visor slit, crimson velvet tabard skirt under tassets, gilded brass rivets,
# gripping a tall Gothic crescent halberd (spear spike + inward crescent axe +
# rear fluke) on the viewer's right.
# ---------------------------------------------------------------------------
def make_armor(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][0],       # #0e1420 deepest iron outline / visor slit
        "d": R["steel"][1],      # #29323f deep steel shadow
        "m": R["steel"][2],      # #434c58 dark steel shade
        "s": R["steel"][3],      # #606976 mid steel plate
        "S": R["steel"][4],      # #818a97 lit steel
        "L": R["steel"][5],      # #a5aeba bright upper-left top plane
        "H": R["steel"][6],      # #c9d2dd specular crown / pauldron / blade gleam
        "g": R["orange"][3],     # #d07a2c antique brass trim
        "G": R["orange"][4],     # #e8a448 bright brass rivet / halberd collar
        "r": R["red"][1],        # #64143f deep crimson velvet skirt/plume
        "R": R["red"][2],        # #8b2753 lit crimson tabard/plume
        "w": R["darkwood"][1],   # #1f151e dark wood base outline
        "p": R["cha"][2],        # #5a2e33 walnut pedestal front rim / shaft shade
        "P": R["cha"][3],        # #77423a walnut pedestal mid / halberd shaft
        "T": R["cha"][4],        # #95593f walnut pedestal 3/4 top ellipse
        "U": R["cha"][5],        # #b47a4c walnut pedestal lit front bevel
        "z": R["ink"][0],        # #101625 grounded floor shadow
    }
    rows = [
        ".............H..",
        "............kHk.",
        "....rRk....kHLk.",
        "...rRkkk..kHLLsk",
        "..kkHHLSkkHLSSmk",
        "..kHHLLLmkHLSk..",
        "..kSkkkkdk.kGk..",
        "..kmSLHSmk..kPk.",
        "...kdmGmdk..kPk.",
        ".kkHLLsSLkk.kPk.",
        "kHHLLSgSLSmkkPk.",
        "kHLsmHLSLsdmkPk.",
        "kmskHLLSsmdkkPk.",
        ".kdkSLgSsdmk.Pk.",
        ".kmkkmGmmkmkkLk.",
        ".kLsSgRgsdkkSLk.",
        ".kmsSLRSmkk.kPk.",
        "..kkHsrSmk..kPk.",
        "..kHLrRrLsk.kPk.",
        "..ksmkrkSdk.kPk.",
        "..kHLk.kLsk.kPk.",
        "..kLsk.kSmk.kPk.",
        "..kHLk.kLdk.kPk.",
        "..kLsk.kSmk.kPk.",
        ".wkLskwkSmkwkPkw",
        "wUTkskTTkdkTTTPw",
        "wUUTkkTTTkkTTppw",
        "wUUUUUUUUUTTTppw",
        "wpppppppppppddww",
        ".wwwwwwwwwwwwwwz",
        "..zzzzzzzzzzzzzz",
        "....zzzzzzzzzz..",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 2. gm-barrel (16x16) — 참나무 술통
# Cellar aged oak wine/ale cask with deep 5-row elliptical 3/4 top lid inside
# a raised wooden chime rim, wooden bung stopper, smoothly bowed vertical oak
# staves with dark plank seams, two riveted iron hoops, cellar moss, & shadow.
# ---------------------------------------------------------------------------
def make_barrel(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep oak outline
        "w": R["darkwood"][2],   # #2e2029 deep stave shadow / plank seam
        "d": R["cha"][2],        # #5a2e33 dark aged oak stave
        "m": R["cha"][3],        # #77423a mid oak stave
        "o": R["cha"][4],        # #95593f lit oak stave / lid plank
        "l": R["cha"][5],        # #b47a4c sunlit upper-left rim & lid
        "h": R["cha"][6],        # #d0a068 bright chime bevel / bung highlight
        "i": R["kuro"][1],       # #1a212d iron hoop dark
        "I": R["kuro"][3],       # #3d4451 iron hoop mid
        "S": R["kuro"][5],       # #6f7784 iron hoop left glint / rivet
        "v": R["moss"][1],       # #334443 damp cellar moss touch
        "z": R["ink"][0],        # #101625 floor contact shadow
    }
    rows = [
        "....kkkkkkkk....",
        "..kkhllllllokk..",
        ".khloowddwooomk.",
        ".klomoohdmooodk.",
        ".klhoowooowoomk.",
        ".kklhhlllloomkk.",
        ".kSSIISIIISIiik.",
        ".klowooowomodwk.",
        ".klomooowmoodwk.",
        ".klowooowomodwk.",
        ".kSSIISIIISIiik.",
        ".kdowomowmodvwk.",
        "..kdomwomwdvwk..",
        "..kkddmmddwwkkz.",
        "....kkkkkkkkzzz.",
        ".....zzzzzzzzz..",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 3. gm-bed (32x48) — 사주식 침대(찢긴 휘장)
# Grand Gothic 4-poster canopy bed: carved dark mahogany upper tester frame
# enclosing a stretched crimson brocade canopy top (clear 10-row 3/4 top plane)
# with 4 gilded brass finials, ragged torn blood-crimson velvet curtains draped
# along the corner posts over a full-width mattress, high Gothic headboard,
# two plump moonlit white pillows, diagonally rumpled white linen sheet folded
# back over quilted crimson bedding, and carved Gothic trefoil footboard.
# ---------------------------------------------------------------------------
def make_bed(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deepest ebony/mahogany outline
        "w": R["darkwood"][2],   # #2e2029 dark mahogany shadow
        "d": R["wood"][2],       # #41313a mahogany mid-dark
        "m": R["wood"][3],       # #56434a mahogany carved mid
        "M": R["wood"][4],       # #6e595e mahogany lit top plane
        "L": R["wood"][5],       # #887376 mahogany bright bevel
        "g": R["orange"][3],     # #d07a2c antique brass accent
        "G": R["orange"][4],     # #e8a448 bright gilded finial
        "F": R["orange"][5],     # #f6cc7c finial tip gleam
        "r": R["maple"][0],      # #2e0e25 deepest velvet fold/outline
        "c": R["maple"][1],      # #4c1032 dark blood crimson curtain/canopy
        "C": R["red"][1],        # #64143f rich crimson velvet mid
        "R": R["red"][2],        # #8b2753 lit crimson drape fold
        "V": R["red"][3],        # #b1436b bright crimson highlight
        "s": R["coolwhite"][0],  # #5b6677 deep sheet crease shadow
        "p": R["coolwhite"][1],  # #7f8a9a pillow/sheet shadow fold
        "P": R["coolwhite"][2],  # #a2adbc mid cool linen
        "W": R["coolwhite"][3],  # #c1cbd9 lit linen plane
        "E": R["white"][4],      # #dce2ed bright pillow/sheet top
        "H": R["white"][6],      # #f7faff moonlit linen highlight
        "z": R["ink"][0],        # #101625 grounded floor shadow
    }
    rows = [
        "..kFk......................kFk..",
        "..kGk.kkkkkkkkkkkkkkkkkkkk.kGk..",
        "..kgkkLLLLLLLLLLLLLLLLLLMMkkGk..",
        "..kMLMMMMMMMMMMMMMMMMMMMMMMdMk..",
        "..kLMkddddddddddddddddddddddMk..",
        "..kLMkcRRRRCCRRRRCCRRRRCCccrMk..",
        "..kLMkcRVVRCcRVVRCcRRRRCCccrMk..",
        "..kLMkcRRRRCcRRRRCcRCCCCCccrMk..",
        "..kLMkccCCCrcCCCCrcCCCCCCrrrMk..",
        "..kFkkcRRRRCCRRRRCCRRRRCCcckFk..",
        "..kGkkLLLLLLLLLLLLLLLLLLLLMMGk..",
        "..kgkLMMMMMMMMMMMMMMMMMMMMMMMgk.",
        "..kMLddddddddddddddddddddddddwk.",
        "..kMwRCVRcRCrr.rr.rrCRcRCVRCrwk.",
        "..kMwRCRcrCcrkLLLLkrCcrCRCccrwk.",
        "..kMwrCRr.rrkMMggMMkrr.rCRrcrwk.",
        "..kMwrcCr.kkmdmGGmdmkk.rCcrcrwk.",
        "..kMwrVRckMMdmmmmmmddMkCRVrcrwk.",
        "..kMwRCRckddddddddddddkcRCRcrwk.",
        "..kMwrCRckpHHHHHpHHHHHpkRCrcrwk.",
        "..kMwrCcrkEHHHHHsHHHHHEkCcrcrwk.",
        "..kMwrcCrkWEEEEEpEEEEEWkcCrcrwk.",
        "..kMwrCRrkpWWWWWsWWWWWpkRCrdrwk.",
        "..kMwRCRrkkpppppkpppppkRCRrdwwk.",
        "..kMwrCcrWEHHHHEEWWWppCRCrkdwwk.",
        "..kMwrCrkHEHHHHWWEEWWpCCrkddwwk.",
        "..kMwrrkWEHHHWWpWHHHEWpCrkddwwk.",
        "..kMwrkWHEEWWpsWHEEEWWpCckddwwk.",
        "..kMwkWHEHHWpsWHEEEWWppCRckdwwk.",
        "..kMwkHEEEWpsWHEEEWWpCcRCRckwwk.",
        "..kMwkEEWWspWHEEEWWpCcrCRCckwwk.",
        "..kMwkWWpspWHEEEWWpCcrcRCRckwwk.",
        "..kMwkpsppWHEHHWWppCcrcRCRckwwk.",
        "..kMwkpppWEHHWWWppCcrccRCRckwwk.",
        "..kMwkppCcRCRWWppCcrcCCrRCckwwk.",
        "..kMwkpCcrCRVRppCcrCRVRcCCckwwk.",
        "..kMwkCcrCRVRCRccrCRVRCRcCckwwk.",
        "..kFFkkkkkkkkkkkkkkkkkkkkkkkkFFk",
        "..kGGLLLLLLLLLLLLLLLLLLLLLLLLGGk",
        "..kMLMMMMMMMMMMMMMMMMMMMMMMMMMwk",
        "..kMwdddddddddddddddddddddddddwk",
        "..kMwdMMwmmmmwMMggMMwmmmmwMMddwk",
        "..kMwdMdwmkkdwMdGGdMwdkkwmMdwdwk",
        "..kMwdMMwmkkdwMMddMMwdkkwmMMddwk",
        "..kMwdddddddddddddddddddddddddwk",
        "..kMwkzzzzzzzzzzzzzzzzzzzzzzkwkz",
        "..kkkkzzzzzzzzzzzzzzzzzzzzzzkkkz",
        "...zzzzzzzzzzzzzzzzzzzzzzzzzzzz.",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 4. gm-bench (32x16) — 돌 벤치(쇠 다리)
# Weathered manor courtyard stone bench with chamfered 5-row 3/4 limestone
# seat top plane (carved border, age fracture, damp moss), 2-row sculpted
# front slab face + dark under-lip, and two continuous S-scroll wrought-iron
# leg supports with rear-leg depth offset.
# ---------------------------------------------------------------------------
def make_bench(R: dict) -> Image.Image:
    L = {
        "k": R["stone"][0],      # #202734 deep stone outline
        "d": R["stone"][1],      # #3a424f stone slab underside / crack
        "s": R["stone"][2],      # #5e6673 stone front face shade
        "m": R["stone"][3],      # #808895 stone front face / mid top
        "S": R["stone"][4],      # #979faa stone top plane main
        "L": R["stone"][5],      # #b3bbc6 stone top lit bevel
        "H": R["stone"][6],      # #ced6e0 moonlit stone front-left edge
        "v": R["moss"][1],       # #334443 deep moss crevice
        "V": R["moss"][3],       # #69857a courtyard moss cluster
        "i": R["kuro"][0],       # #0e1420 wrought iron outline
        "I": R["kuro"][2],       # #2a313d wrought iron rear/dark bar
        "F": R["kuro"][4],       # #545c68 wrought iron mid scroll
        "G": R["steel"][5],      # #a5aeba moonlit iron scroll highlight
        "z": R["ink"][0],        # #101625 grounded contact shadow
    }
    rows = [
        "................................",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
        ".kHLLLLLLLLLLLLLLLLLLLLvVLLLLSk.",
        ".kLSSSSSSSSmSSSSSSSSSSvvVVSSSSk.",
        ".kLSSSSSSSdSSSSSSSSSSSSSvSSSSmk.",
        ".kLSSSSSSdSSSSSSSSSSSSSSSSSSSmk.",
        ".kHHHHHHHHLLLLLLLLLLLLLLvLLLLLk.",
        ".kmmmmmmmmmmmmmmmsssssssvssssdk.",
        ".kssssssssssssssddddddddvdddddk.",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
        "....iGGFiiiIIiiiiiiiiIIiiiFGGi..",
        "...iGFi.iGFIi........iIFGi.iFGi.",
        "...iGFiiFGii..........iiGFiiFGi.",
        "...iiGFFGii............iiGFFGii.",
        "..zziiiiiizzzzzzzzzzzzzziiiiiizz",
        "...zzzzzzzzzzzzzzzzzzzzzzzzzzzz.",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 5. gm-bld-well (32x48) — 돌 우물(박공 지붕틀·도르래)
# Haunted courtyard round stone well: pitched slate-shingle wooden gable canopy
# supported by two heavy timber posts, horizontal oak windlass axle with central
# iron pulley block & side hand-crank, taut rope & suspended iron-hooped bucket
# over a wide carved masonry rim with a 5-row abyssal dark water ellipse inside,
# and smoothly shaded cylindrical stone courses with creeping moss.
# ---------------------------------------------------------------------------
def make_bld_well(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][0],       # #0e1420 deep outline
        "r": R["kawara"][1],     # #242f44 slate shingle deep shadow
        "t": R["kawara"][2],     # #394559 slate shingle dark
        "T": R["kawara"][3],     # #505c70 slate shingle mid
        "R": R["kawara"][5],     # #8895a7 slate shingle moonlit ridge/tile
        "H": R["kawara"][6],     # #a7b3c5 ridge cap highlight
        "w": R["darkwood"][1],   # #1f151e dark timber outline
        "d": R["wood"][2],       # #41313a timber post shadow
        "m": R["wood"][3],       # #56434a timber mid
        "W": R["wood"][4],       # #6e595e timber lit face
        "L": R["cha"][5],        # #b47a4c rope / bucket lit oak
        "p": R["cha"][3],        # #77423a rope / bucket mid oak
        "i": R["kuro"][2],       # #2a313d iron pulley/crank dark
        "I": R["steel"][4],      # #818a97 iron pulley/band lit
        "q": R["stone"][0],      # #202734 stone outline / deep joint
        "s": R["stone"][1],      # #3a424f masonry mortar / right cylinder shadow
        "M": R["stone"][2],      # #5e6673 mid-dark stone block
        "S": R["stone"][3],      # #808895 mid stone block
        "C": R["stone"][4],      # #979faa lit stone rim & left stone block
        "E": R["stone"][5],      # #b3bbc6 bright upper-left stone coping
        "v": R["moss"][1],       # #334443 dark damp moss
        "V": R["moss"][3],       # #69857a lit moss patch
        "a": R["navy"][0],       # #0e1030 abyssal dark well water
        "b": R["glass"][0],      # #0e1630 deep water tone
        "B": R["glass"][2],      # #224868 faint moonlit water ripple
        "z": R["ink"][0],        # #101625 floor contact shadow
    }
    rows = [
        "...............kk...............",
        "....k..........kIk.........k....",
        "....kkkkkkkkkkkkikkkkkkkkkkk....",
        "...kHHHHHHHHHHHHHRRRRRRRRRRRk...",
        "..kRRRRTTTTRRRRTTTTvVRRTTTTRRk..",
        ".kRRTTTrrTTTTRrrTTTvvTTTrrTTTtk.",
        ".kTTTTTTTTRTTTTTTRTTTTRTTTTTTtk.",
        "kRRTrrTTTTRrrTTTTRrrTTTrrTTTTtrk",
        "kTTTTTTRTTTTTTRTTTTTTvVTTTTTTtrk",
        "krrrrrrrrrrrrrrrrrrrrvvrrrrrrrrk",
        ".kwwwwwwwwwwwwwwwwwwwwwwwwwwwwk.",
        "..kwWWmddddddddkkddddddddmWWwk..",
        "....kWdw......kIIk......kWdw....",
        "....kWdw......kIik......kWdw....",
        "....kWdwwwwwwwkIIkwwwwwwwWdwkk..",
        "....kWdwWWWWmmkLLkmmmmddwWdwiIk.",
        "....kWdwwwwwwwkppkwwwwwwwWdwkIk.",
        "....kWdw.......kLk......kWdwkLk.",
        "....kWdw......kkpkk.....kWdw.kk.",
        "....kWdw.....kIIIIik....kWdw....",
        "....kWdw.....kLLppwk....kWdw....",
        "....kWdw.....kIIIIik....kWdw....",
        "....kWdw.....kLLppwk....kWdw....",
        "....kWdw..qqqqkkkkkqqq..kWdw....",
        "...qkWdwqqEEEEECCCCCCSqqwWdwqq..",
        "..qEEWdwECCsMMMMMMMMssCCwWdwSMq.",
        ".qEECCCCsssqqqqqqqqqqsssCCCCCSMq",
        ".qECCssqqssaaaaaaaaaassqqssCCSMq",
        ".qECSsqsaaaaBBaaaaabaaaasqssCSMq",
        ".qECSsqaaaaaaaabBaaaaaaaaqssCSMq",
        ".qECCsqsaaaaaaaaabaaaaaaaqsCCSMq",
        ".qEECCsqssaaaaaaaaaaaaassqsCCSMq",
        "..qEEECCssqqqqqqqqqqqqqsssCCSMq.",
        "..qEEEECCCCCCCCCCCCCCCCCCCSSMMq.",
        "...qqssCCCCCCCCSSSSSSMMvVMMMsqq.",
        "...qECsCCCCCCCCsSSSSMMvvMMMMssq.",
        "...qECSCCCCCCCCsSSSSMMvMMMMsssq.",
        "...qsssmmmmmmmmsssssssssssssssq.",
        "...qECCCsCCCCCCSSsSSSSMMMsMMssq.",
        "...qECSSsCCCCCCSSsSSSSMMMvMMssq.",
        "...qsssssmmmmmmmmssssssssvvsssq.",
        "...qVvvCCsCCCCCCSsSSSSMMvvVMssq.",
        "...qvVVCCsCCCCCCSsSSSSMMMvMMssq.",
        "..qEECCCCSmmmmmmmssssssssssssssq",
        "..qECCSSSSSSSSSMMMMMMMMMsssssssq",
        "...qqqqSSSSSSSSMMMMMMMMssszzzzzq",
        "....zzzqqqqqqqqqqqqqqqqqzzzzzzz.",
        "......zzzzzzzzzzzzzzzzzzzzzz....",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 6. gm-bones (16x16) — 흩어진 뼈와 해골
# Crypt floor scatter: one anatomical 3/4 weathered human skull (smooth pale
# cranium dome, brow ridge, hollow angled eye sockets, nasal cavity, cheekbone
# & maxilla teeth) resting beside two crossed knobbed femur long-bones.
# ---------------------------------------------------------------------------
def make_bones(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][0],       # #0e1420 deep hollow eye socket / nasal void
        "z": R["ink"][0],        # #101625 floor contact shadow
        "d": R["cream"][0],      # #4f5560 deep bone outline / fracture
        "s": R["cream"][1],      # #727883 shaded bone underside
        "m": R["cream"][2],      # #979ca7 mid weathered bone
        "B": R["cream"][4],      # #d1d6df lit bone shaft & skull
        "H": R["cream"][5],      # #e3e8f0 bright skull crown / joint condyle
        "W": R["cream"][6],      # #eff3fa moonlit bone highlight
    }
    rows = [
        "..........dddd..",
        ".........dWHBsd.",
        "...ddddd..dHBdz.",
        "..dWHHHBdd.dBsz.",
        ".dWHHHdHBd.dBsz.",
        ".dWHHHHHBmdHBsz.",
        ".dBkkBHkBsdHBdz.",
        "..dBHBkBmsdBWHBd",
        "..ddBmBmszdBmszd",
        ".ddzdsdszzddzzzz",
        "dWHBddddBHWHBd..",
        "dWHBBBBBBBmHmsd.",
        "ddsmmmmmmsddzzz.",
        ".zzzzzzzzz..zzz.",
        "................",
        "................",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 7. gm-bramble (32x16) — 가시 덤불(마른 넝쿨·붉은 열매)
# Organic, asymmetrical cemetery thorny bramble thicket: deep shadowy hollow
# beneath sweeping gnarled woody vines armed with pale sharp thorns, sparse
# withered blue-sage leaves, and clusters of glistening blood-crimson berries.
# ---------------------------------------------------------------------------
def make_bramble(R: dict) -> Image.Image:
    L = {
        "z": R["ink"][0],        # #101625 deep interior void & ground shadow
        "k": R["darkwood"][0],   # #120d14 deep thorny vine shadow
        "w": R["darkwood"][2],   # #2e2029 dark inner vine
        "d": R["wood"][2],       # #41313a mid-dark vine
        "m": R["wood"][4],       # #6e595e lit upper vine branch
        "L": R["cedar"][4],      # #a39293 bright dry upper vine
        "T": R["cedar"][6],      # #d3caca sharp pale thorn spike
        "v": R["moss"][0],       # #1e292d dark dead foliage shadow
        "V": R["moss"][2],       # #4c635d muted dead leaf
        "r": R["maple"][1],      # #4c1032 dark blood berry shade
        "R": R["red"][2],        # #8b2753 rich crimson berry
        "B": R["red"][4],        # #cd6a88 berry glint
    }
    rows = [
        "........T.....T.................",
        ".....TmLLm...mLm......T.........",
        "...TmLmdwdk.kdwLmm..mLLm........",
        "..mLmdkzzwdkmzwzdmLmdkwLmk..T...",
        ".kdwzkzBRzkmLLmdkzwzkzBRwdmLLmk.",
        ".mzkzwRrzkmLmdwdmLmkzrRwzkzmdwk.",
        "TmLmdkwzkmLmkzzzkdmLmkzwmLLmdk..",
        "kdwzVvmLLmdkzkBRkzzkdmLmdkzwmLmT",
        "kmzvvmdkzzkwzrRrzwkzzkdwVvzkzwdk",
        ".kdmdkzzBRzwdmLLmdwzkzzkdmLmdwk.",
        ".kLmkzkwrrzkdzzzzdkzBRwkzzkdwzk.",
        "TmdwzkVmdwzkzkBRkzkzrRwdmVkzmdwk",
        ".kwzkmLmkzzwdmrrdmwzzkdmLmkzwdmk",
        "..kzzkdwzzzzkzzzzkzzzzkwdkzzkzkz",
        "...zzzzzzzzzzzzzzzzzzzzzzzzzzzz.",
        ".....zzzzzzzzzzzzzzzzzzzzzzzz...",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 8. gm-bush-dead (16x16) — 마른 관목
# Gnarled dead courtyard shrub: crooked spreading dry branches fanning out
# from a twisted split trunk, distinct moonlit upper-left twigs vs dark inner
# forks, and 4 clinging withered russet/sage leaves.
# ---------------------------------------------------------------------------
def make_bush_dead(R: dict) -> Image.Image:
    L = {
        "z": R["ink"][0],        # #101625 grounded root shadow
        "k": R["darkwood"][0],   # #120d14 deep bark shadow
        "w": R["darkwood"][2],   # #2e2029 dark inner twig
        "d": R["wood"][2],       # #41313a mid-dark branch
        "m": R["wood"][4],       # #6e595e lit twig
        "L": R["cedar"][4],      # #a39293 bright upper twig tip
        "c": R["cha"][3],        # #77423a withered dry copper leaf
        "C": R["cha"][5],        # #b47a4c lit dry leaf tip
        "v": R["moss"][2],       # #4c635d dusky dead leaf
    }
    rows = [
        "...L....L...L...",
        "..mLk..mLk.kmL..",
        ".LkmdkLdwk.kmdL.",
        ".mLkwmLmdkcCmwk.",
        "L.kmdkwmdkmdwkL.",
        "mLkwcCmdkwmLdwk.",
        ".kmdkwmLmdkwmdk.",
        "..kdwkwmdkwmLvk.",
        "...kwmLdkwmdwk..",
        "....kmdwwmdwk...",
        ".....kwmmdwk....",
        ".....kdmwwdk....",
        "....kdwkzkwdwk..",
        "...kdwzzzzzwdkz.",
        "...kkzzzzzzzkkz.",
        ".....zzzzzzzzz..",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 9. gm-bust-plinth (16x32) — 대리석 흉상 받침
# Classical sculpted pale Carrara marble portrait bust (wavy hair crown, 3/4
# brow/nose/jaw profile, slender neck, draped shoulders & narrow turned socle)
# resting toward the rear of a wide square stone museum pedestal whose 8-row
# flat top surface (y=11..18) is clearly exposed around and in front of the
# bust, above a fluted stone column with gilded brass plaque.
# ---------------------------------------------------------------------------
def make_bust_plinth(R: dict) -> Image.Image:
    L = {
        "k": R["stone"][0],      # #202734 deep marble/plinth outline
        "d": R["stone"][1],      # #3a424f deep stone shadow / cornice under-shadow
        "s": R["stone"][2],      # #5e6673 plinth dark flute / front shade
        "m": R["stone"][3],      # #808895 plinth mid stone
        "P": R["stone"][4],      # #979faa plinth 8-row top slab main
        "T": R["stone"][5],      # #b3bbc6 plinth top slab lit bevel
        "E": R["stone"][6],      # #ced6e0 plinth front-top edge highlight
        "b": R["coolwhite"][0],  # #5b6677 marble bust deep shadow
        "c": R["coolwhite"][1],  # #7f8a9a marble bust mid-shade
        "M": R["coolwhite"][3],  # #c1cbd9 marble bust lit plane
        "W": R["white"][5],      # #eaeff9 bright Carrara marble
        "H": R["white"][6],      # #f7faff moonlit marble crown/brow/shoulder
        "g": R["orange"][3],     # #d07a2c antique brass museum plaque
        "G": R["orange"][4],     # #e8a448 brass plaque glint
        "z": R["ink"][0],        # #101625 grounded floor shadow
    }
    rows = [
        ".....kkkkkk.....",
        "....kHHWWMbk....",
        "....kHHWWMMk....",
        "....kHWcWHbk....",
        "....kMWWWMck....",
        ".....kMWcbk.....",
        ".....kcWMbk.....",
        "...kkkHWMckkk...",
        "..kHHWWMMMcMbk..",
        "..kHWMWMMccbbk..",
        "..kkcMMccbbkkk..",
        ".kTTkkcMMbkkTPk.",
        ".kTPPkkMMkkPPPk.",
        ".kTPPPkkkkPPPPk.",
        ".kTPPPPddPPPPmk.",
        ".kTPPPPPPPPPPmk.",
        ".kTPPPPPPPPPPmk.",
        ".kTPPPPPPPPPPmk.",
        ".kEEEEEEEEEEETk.",
        ".kddddddddddddk.",
        "..kTmmmmmmmmsdk.",
        "..kTmGGggmmsddk.",
        "..kTmsddddmsddk.",
        "..kTmmsmsmsdddk.",
        "..kTmmsmsmsdddk.",
        "..kTmmsmsmsdddk.",
        "..kTmmsmsmsdddk.",
        ".kETTTTTTTTTmmk.",
        ".kmmmmmmmmsssdk.",
        ".kssssssssddddkz",
        ".kkkkkkkkkkkkkkz",
        "..zzzzzzzzzzzzzz",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 10. gm-cart (32x32) — 버려진 나무 손수레
# Abandoned graveyard caretaker's wooden handcart / wheelbarrow: deep open-top
# oak plank box filled with damp dark soil & creeping moss, an iron spade
# shovel half-buried diagonally with its D-handle resting over the rim, one
# large 11x11 iron-tyred spoked wooden wheel held by front-left axle struts,
# two wooden push handles on the right (3/4 depth offset), and V-braced legs.
# ---------------------------------------------------------------------------
def make_cart(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][0],   # #120d14 deep wood/wheel outline
        "w": R["darkwood"][2],   # #2e2029 deep plank/interior shadow
        "d": R["wood"][2],       # #41313a dark weathered plank
        "m": R["wood"][3],       # #56434a mid oak plank
        "W": R["wood"][4],       # #6e595e lit oak rim & plank
        "L": R["wood"][5],       # #887376 bright upper-left rim bevel
        "h": R["cha"][3],        # #77423a shovel shaft / wheel spoke
        "H": R["cha"][5],        # #b47a4c shovel handle / lit wheel rim
        "U": R["cha"][6],        # #d0a068 shovel D-grip highlight
        "e": R["soil"][0],       # #251d25 deep damp grave dirt
        "s": R["soil"][1],       # #3a2c35 dark soil mound
        "S": R["soil"][2],       # #52454a mid soil clump
        "E": R["soil"][3],       # #6e6064 lit dirt clod / pebble
        "v": R["moss"][2],       # #4c635d creeping moss in dirt
        "i": R["kuro"][1],       # #1a212d iron tyre / bracket dark
        "I": R["steel"][3],      # #606976 iron spade / tyre mid
        "M": R["steel"][5],      # #a5aeba moonlit spade blade / hub gleam
        "z": R["ink"][0],        # #101625 grounded contact shadow
    }
    rows = [
        "................................",
        "................................",
        "................................",
        "..........................kkk...",
        ".........................kUHk...",
        "........................kHhkUk..",
        ".........kkkkkkkkkkkkkkkHhkUk...",
        "........kLLLLLLLLLLLLLLHhkzk....",
        "........kLWwwwwwwwwwwwHhkWk.....",
        "........kLwssEESssseeeHhkWk.....",
        "........kLwsESSSsMMIIhsswWk.....",
        "........kLwseSSsMIIIssvswWkkkkkk",
        "........kLwseesMIIssvvsewWdddddk",
        "..kkkkk.kLwssessssseeeeswWkkkkkk",
        ".kIIIIIk.kLLLLLLLLLLLLLLLWk.....",
        "kIHHhHHIkkWWWWWWWWWWWWWWWLkkkkkk",
        "kIhkhhkHikkddddddddddddddIWLLLLk",
        "kIkhMMkhHLLWWWWWWWWWWWWWWIWddddk",
        "kIkhMMkhhddmmmmmmmmmmmmmmmwkkkkk",
        "kIhkhhkHikkddddddddddddddmwk....",
        "kIHHhHHIk.kmmmmmmmmmmmmmmIwk....",
        ".kIIIIIk..kddddddddddddddIwk....",
        "..kkkkk...kkkkkkkkkkkkkkkkkk....",
        "..zzzzzzz.........kwdk..kLmk....",
        ".zzzzzzzzzzzzzzzzzkwdk..kLmk....",
        "..zzzzzzz........zkkkz..kWmk....",
        ".................zzzzzz.kmdk....",
        ".......................zkmmkzz..",
        ".......................zkkkkzz..",
        "........................zzzzz...",
        "................................",
        "................................",
    ]
    return render_grid(rows, L)


GENERATORS = [
    ("gm-armor", (16, 32), make_armor),
    ("gm-barrel", (16, 16), make_barrel),
    ("gm-bed", (32, 48), make_bed),
    ("gm-bench", (32, 16), make_bench),
    ("gm-bld-well", (32, 48), make_bld_well),
    ("gm-bones", (16, 16), make_bones),
    ("gm-bramble", (32, 16), make_bramble),
    ("gm-bush-dead", (16, 16), make_bush_dead),
    ("gm-bust-plinth", (16, 32), make_bust_plinth),
    ("gm-cart", (32, 32), make_cart),
]


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, expected_size, fn in GENERATORS:
        img = fn(ramps)
        if img.size != expected_size:
            raise AssertionError(f"{item_id}: size {img.size} != {expected_size}")
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
