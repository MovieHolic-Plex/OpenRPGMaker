#!/usr/bin/env python3
"""Gold-Standard Carbon Medium 1-Pass sprite generator for modern_city-b02 (10 items).

Every sprite is hand-crafted via dedicated pixel grids locked strictly to
`harness/object-gen-v2/palettes/hunter-gate.json` with binary alpha, zero #000000,
and Form-Class Physical-Depth 3/4 orthographic perspective.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            v = h.lstrip("#")
            cols.append((int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255))
        ramps[name] = cols
    return ramps


def render_grid(rows: list[str], legend: dict[str, tuple[int, int, int, int] | None]) -> Image.Image:
    h = len(rows)
    w = len(rows[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != expected {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            col = legend.get(ch)
            if col is None:
                raise KeyError(f"Unmapped symbol {ch!r} at ({x}, {y})")
            px[x, y] = col
    return img


def make_pallet(R: dict) -> Image.Image:
    """1. mc-in-mci-pallet (16x32) — 나무 팔레트 위 상자 셋 (Class A stacked boxes on wood pallet)."""
    L = {
        "s": R["kuro"][0],      # grounded shadow darkest
        "S": R["kuro"][1],      # grounded shadow soft
        "o": R["darkwood"][0],  # dark wood / crease outline
        "d": R["darkwood"][1],  # pallet fork hollow / deep crease
        "w": R["cha"][1],       # box dark outline
        "W": R["cha"][2],       # wood dark shade
        "c": R["cha"][3],       # cardboard mid-dark
        "C": R["cha"][4],       # cardboard mid
        "k": R["cha"][5],       # cardboard lit
        "K": R["cha"][6],       # cardboard top bright
        "H": R["cha"][7],       # cardboard 1px front lip specular
        "t": R["cream"][4],     # packing tape mid
        "T": R["cream"][6],     # packing tape bright
        "e": R["soil"][2],      # lower-left box dark
        "E": R["soil"][3],      # lower-left box mid
        "f": R["soil"][4],      # lower-left box lit
        "F": R["soil"][5],      # lower-left box bright lip
        "b": R["blue"][0],      # lower-right logistics crate dark outline
        "B": R["blue"][2],      # lower-right crate front shade
        "u": R["blue"][3],      # lower-right crate front mid
        "U": R["blue"][4],      # lower-right crate top lit
        "V": R["blue"][5],      # lower-right crate front lip highlight
        "r": R["red"][2],       # fragile sticker red
        "R": R["red"][4],       # fragile sticker bright
        "p": R["white"][5],     # shipping label white
        "g": R["steel"][3],     # barcode grey ink
        "P": R["aka"][5],       # pine pallet slat lit
        "Q": R["aka"][6],       # pine pallet slat bright lip
    }
    rows = [
        "................",  # 0
        "................",  # 1
        "...wwwwwwwwww...",  # 2  top parcel carton back contour
        "..wKKKKttKKKKw..",  # 3  top box 5px 3/4 top face (y=3..7) w/ centered packing tape
        "..wKKKKttKKkKw..",  # 4
        "..wkkkTTtkkkkw..",  # 5  center flap seam + tape
        "..wKKKKttKkkkw..",  # 6
        "..wHHHHTTHHHHw..",  # 7  top box 1px bright front lip
        "..wccccTTccccw..",  # 8  under-lip shadow + overhanging tape tab
        "..wCCCCtTCrRcw..",  # 9  front face + tape end + red fragile badge
        "..wCCpgCCCcccw..",  # 10 white shipping barcode label
        "..wCCCCCCCCccw..",  # 11
        ".wwwwwwwwwwww...",  # 12 top box base + lower-left carton back contour
        ".wFFFFwwwwwwwbb.",  # 13 lower-left carton 4px 3/4 top + cast shadow + right crate
        ".wFfffffwUUUUUb.",  # 14 lower-left kraft top | lower-right blue crate 4px 3/4 top
        ".wffffffbUUUUUb.",  # 15
        ".wFFtFFFbUUuUUb.",  # 16 lower-left bright front lip w/ tape
        ".weeteeebVVVVVb.",  # 17 lower-left eave shadow | right crate bright front lip
        ".wEEtEEEbBBBBBb.",  # 18 right crate eave shadow
        ".wEEEPgEbBuuuBb.",  # 19 shipping tag | blue crate front
        ".wEEEgpEbBudduB.",  # 20 right crate recessed hand-grip slot
        ".wEEEEEebBuuuuB.",  # 21
        ".wEEEEEebBuppuB.",  # 22 right crate inventory sticker
        ".weeeeeebBBBBBB.",  # 23
        "owwwwwwwwbbbbbb.",  # 24 cartons seated on wooden Euro-pallet
        "oQQQQQQQQQQQQQWo",  # 25 pallet 3/4 protruding front slat lip
        "oPPPPPPPPPPPPWWo",  # 26 pallet upper deck plank
        "oWPPddWPPddWPPWo",  # 27 3 sturdy timber blocks + 2 dark forklift slots
        "oWCCddWCCddWCCWo",  # 28 lower pallet runner blocks
        "oooooooooooooooS",  # 29 pallet bottom skid + cast shadow
        "..sssssssssssssS",  # 30 grounded shadow
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_toilet(R: dict) -> Image.Image:
    """2. mc-in-mci-toilet (16x32) — 양변기 (벽에 붙은 물탱크와 위에서 보이는 변기, Class A)."""
    L = {
        "s": R["kuro"][0],       # crisp dark contour & cast shadow
        "S": R["kuro"][1],       # soft cast shadow
        "o": R["steel"][0],      # dark porcelain outer contour (#151f2a)
        "d": R["coolwhite"][0],  # deep porcelain shade
        "m": R["coolwhite"][1],  # porcelain shadow
        "c": R["coolwhite"][2],  # porcelain mid-shade
        "C": R["coolwhite"][3],  # porcelain mid-lit
        "u": R["coolwhite"][4],  # cistern top plane cool-white
        "w": R["white"][4],      # porcelain bright
        "W": R["white"][5],      # porcelain very bright
        "H": R["white"][6],      # specular porcelain front lip highlight
        "g": R["steel"][3],      # chrome flush button dark
        "G": R["steel"][5],      # chrome flush button/lever bright
        "b": R["glass"][2],      # deep bowl water shadow
        "B": R["glass"][4],      # bowl water cyan-blue
        "A": R["glass"][6],      # water specular glint
    }
    rows = [
        "................",  # 0
        "................",  # 1
        "...oooooooooo...",  # 2  cistern back dark contour
        "..oWWWWWWWWWWo..",  # 3  cistern lid 5px 3/4 top surface (y=3..7)
        "..oWuuuuuuuuwo..",  # 4  subtle cool-white top plane tone
        "..oWuugGGuuuwo..",  # 5  chrome dual-flush oval button in center of top
        "..oWuuuuuuuuCo..",  # 6
        "..oHHHHHHHHWHo..",  # 7  cistern lid 1px bright specular front lip
        ".oommmmmmmmmco..",  # 8  under-lid recessed shadow groove
        "oGGoWWWWWWWWco..",  # 9  outlined chrome side flush lever + cistern front
        ".oooHWWWWWWcco..",  # 10
        "...oWWWWWWccdo..",  # 11
        "...oWWWWWcccdo..",  # 12
        "...oommmmmmmoo..",  # 13 tank-to-bowl neck joint
        "...oCCgWWgCCo...",  # 14 seat hinge deck w/ twin chrome hinge pins
        "..ooHHHHHHHHoo..",  # 15 oval toilet seat back rim
        ".ooHWWWWWWWWWHo.",  # 16 broad 3/4 oval seat ring viewed from above (y=15..22)
        ".oHWWmmmmmmWWCo.",  # 17 inner bowl rim drop
        ".oHWmbbBBAbmWCo.",  # 18 recessed water pool w/ cyan glint
        ".oHWmbBBBBbmWco.",  # 19
        ".oHWWCmbbmCWWco.",  # 20
        ".oHWWWWWWWWWWco.",  # 21 front breadth of oval seat ring
        "..oHHHHHHHHWco..",  # 22 front seat lip highlight
        "..omccccccccdo..",  # 23 under-seat overhang shadow
        "...oHWWWWccdo...",  # 24 sculpted curved porcelain bowl apron
        "...oCWWWWccdo...",  # 25
        "....oCWWWcdoS...",  # 26 tapered porcelain pedestal foot
        "....oCWHWcdoSS..",  # 27 bolt cap highlight + right cast shadow
        "....ooooooooSS..",  # 28 porcelain foot contour
        ".....ssssssss...",  # 29 grounded shadow
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_hosp_bed(R: dict) -> Image.Image:
    """3. mc-in-mci-hosp-bed (16x48) — 병원 침대 (회색 머리판, 흰 매트, 연녹 담요, 옆 난간)."""
    L = {
        "s": R["kuro"][0],       # floor shadow
        "S": R["kuro"][1],       # floor shadow soft
        "k": R["kuro"][2],       # wheel rubber
        "o": R["steel"][0],      # dark steel frame contour (#151f2a)
        "d": R["steel"][1],      # steel dark
        "g": R["steel"][2],      # grey steel shade
        "G": R["steel"][4],      # grey headboard mid-lit
        "L": R["steel"][5],      # rail / headboard bright
        "M": R["steel"][6],      # chrome rail specular
        "u": R["tile"][3],       # hospital slate-blue bumper dark
        "U": R["tile"][5],       # hospital slate-blue trim lit
        "c": R["coolwhite"][1],  # mattress deep crease
        "C": R["coolwhite"][3],  # mattress side/fold shade
        "w": R["white"][4],      # white sheet mid
        "W": R["white"][5],      # white sheet lit
        "H": R["white"][6],      # pillow / folded sheet specular white
        "n": R["midori"][2],     # blanket dark tuck
        "m": R["midori"][4],     # sage-green blanket shade
        "e": R["midori"][5],     # light-green blanket mid
        "E": R["midori"][6],     # light-green blanket lit
        "F": R["midori"][7],     # light-green blanket bright highlight
        "b": R["blue"][3],       # medical chart header blue
    }
    rows = [
        "................",  # 0
        "..oooooooooooo..",  # 1  grey headboard top contour
        ".ouLLLLLLLLLLuo.",  # 2  headboard 4px 3/4 top cap (y=2..5) w/ corner bumpers
        ".oGLLLLLLLLLLGo.",  # 3
        ".oGGGGGGGGGGGgo.",  # 4
        ".oMMMMMMMMMMMGo.",  # 5  headboard 1px bright front lip
        ".oggggggggggggo.",  # 6  under-lip groove
        ".oGUUUUUUUUUUgo.",  # 7  headboard front slate-blue medical strip
        ".oGGGGGGGGGGGgo.",  # 8
        ".oGGooooooooGgo.",  # 9  headboard meets mattress
        "..ooWWWWWWWWoo..",  # 10 white mattress head edge
        "..oWWWHHHHWWCo..",  # 11 plump rounded white pillow (x=4..11, y=11..15)
        "..oWWHHHHHHWCo..",  # 12
        ".ooWWHHHHHWWCoo.",  # 13 side safety rail mounts
        "oMoWWWHHHHWWCoLo",  # 14 outlined chrome side safety rails (옆 난간)
        "oMoWWWccccWWCoLo",  # 15 pillow bottom shadow crease
        "oMoWWWWWWWWWCoLo",  # 16 exposed white mattress sheet (흰 매트)
        "oGdHHHHHHHHHWdGo",  # 17 rail stanchion + crisp white top-sheet turn-down collar
        "oMoCCCCCCCCCCoLo",  # 18 sheet fold shadow over blanket
        "oMoFFFFFFFFEEoLo",  # 19 light-green blanket begins (연녹 담요)
        "oMoFFFFFFEEEeoLo",  # 20
        "oGdFFEEEEEeeedGo",  # 21 rail stanchion joint
        "oMoFFFEEEEeeeoLo",  # 22
        "oMoFFFEEEEeeemLo",  # 23
        "oMoFFmmmmmmmmeLo",  # 24 subtle horizontal blanket drape fold
        "oMoFFFFFEEEEemLo",  # 25
        "oGdFFFFEEEEeedGo",  # 26 rail stanchion joint
        "oMoFFFEEEEeeemLo",  # 27
        "oMoFFFEEEEeeemLo",  # 28
        "oMoFFmmmmmmmmeLo",  # 29 second gentle blanket fold
        "oMoFFFFEEEEeemLo",  # 30
        "oGdFFFEEEEeeedGo",  # 31 lower rail mount
        ".oonEEEEEeemnoo.",  # 32 rails terminate cleanly into bed frame
        "..onEEEEEEEEmno.",  # 33 blanket corners above footboard
        "..onmmmmmmmmmno.",  # 34 blanket foot tuck
        ".oooooooooooooo.",  # 35 footboard back contour
        ".ouLLLLLLLLLLuo.",  # 36 grey footboard 3/4 top rail (y=36..37)
        ".oGMMMMMMMMMMGo.",  # 37 footboard 1px bright front lip
        ".oggggbbbbggggo.",  # 38 footboard front + medical chart clip (x=6..9)
        ".oGGGGbHHbGGGgo.",  # 39 hanging white patient chart w/ text lines
        ".oGGGGbggbGGGgo.",  # 40
        ".oGGGGbHHbGGGgo.",  # 41
        ".oggggggggggggo.",  # 42 lower steel bed chassis
        "..ooooooooooooo.",  # 43 frame bottom contour
        "..okLko....okLko",  # 44 twin locking hospital caster wheels
        "..ooooSSSSSSoooo",  # 45 wheel bottoms + grounded under-bed shadow
        "...ssssssssssssS",  # 46 floor shadow
        "................",  # 47
    ]
    return render_grid(rows, L)


def make_tv_stand(R: dict) -> Image.Image:
    """4. mc-in-mci-tv-stand (32x32) — 낮은 나무 장 위 평면 TV와 작은 화분 (Class B composite)."""
    L = {
        "s": R["kuro"][0],       # crisp dark contour & floor shadow
        "S": R["kuro"][1],       # soft floor shadow
        "k": R["kuro"][2],       # TV slim bezel dark
        "K": R["kuro"][3],       # TV bezel mid
        "b": R["kuro"][4],       # TV 1px top bezel highlight
        "g": R["glass"][0],      # OLED deep screen
        "G": R["glass"][1],      # OLED dark navy-teal
        "c": R["glass"][2],      # OLED mid-dark
        "C": R["glass"][4],      # OLED cyan reflection
        "A": R["glass"][6],      # OLED bright sky glint
        "u": R["blue"][3],       # screen broadcast graphic blue
        "y": R["orange"][4],     # warm broadcast accent / brass handle
        "l": R["foliage"][5],    # standby green LED / bright leaf
        "m": R["steel"][2],      # TV stand dark steel
        "M": R["steel"][4],      # TV stand brushed steel
        "N": R["steel"][6],      # TV stand highlight
        "o": R["darkwood"][0],   # cabinet outline / AV bay hollow
        "d": R["darkwood"][1],   # cabinet deep recess / contact shadow / pot soil
        "w": R["cha"][2],        # walnut wood dark shade
        "W": R["cha"][3],        # walnut wood front panel
        "e": R["cha"][4],        # walnut wood top mid
        "E": R["cha"][5],        # walnut wood top lit
        "F": R["cha"][6],        # walnut wood top bright
        "H": R["cha"][7],        # walnut wood 1px front bevel lip
        "f": R["foliage"][0],    # plant leaf dark contour
        "p": R["foliage"][3],    # plant leaf mid-dark
        "P": R["foliage"][4],    # plant leaf mid
        "L": R["foliage"][6],    # plant leaf top-left highlight
        "t": R["aka"][2],        # terracotta pot dark
        "T": R["aka"][4],        # terracotta pot mid
        "Q": R["aka"][6],        # terracotta pot lit rim
    }
    rows = [
        "................................",  # 0
        "................................",  # 1
        "...sssssssssssssssssss..........",  # 2  slim Class B flat-screen TV top contour
        "...sbbbbbbbbbbbbbbbbbKs.........",  # 3  1px slim top bezel edge (thin OLED panel!)
        "...skggggGCCggggggggkKs.........",  # 4  16:9 glossy OLED panel (y=4..13)
        "...skgggGCAACgggggggkKs.........",  # 5  diagonal glass reflection
        "...skggGCAccggggggggkKs.........",  # 6
        "...skgGCAccgggguugggkKs.........",  # 7
        "...skGCAccgggguuuyggkKs..ffff...",  # 8  screen broadcast motif | plant crown
        "...skCcccgggguuuuuggkKs.fLLPlff.",  # 9  lush potted houseplant foliage cluster
        "...skccgggggggggggggkKsfLLPPlppf",  # 10
        "...skgggggggggggggggkKsfLlPPPppf",  # 11
        "...skggggCCCCCCCCgggkKs.fpPPpppf",  # 12 subtle bottom ticker bar | lower leaves
        "...skkkkkkkkkkkkkkkklKs..ffppff.",  # 13 bottom bezel + green standby LED
        "..ooooooooooooooooooooooooffff..",  # 14 console back contour + pot neck
        ".oFFFFFFFFmNMmFFFFFFFFFFFtQddQto",  # 15 6px 3/4 wood top (y=15..19) + pot rim w/ soil
        ".oFFFFFeeemNMmFFFFFeeeFFEtQTTtto",  # 16 woodgrain top + terracotta pot
        ".oFFFeeeMMNNNNMMFFFFFFEEEtQTTtto",  # 17 flat brushed-steel TV pedestal on wood top
        ".oFFFeeeddddddddFFFFFEEEEEttttdo",  # 18 1px contact shadows of TV stand & pot
        ".oEEEEEEEFFFFFFEEEEEEEFFFFEEddo.",  # 19 front reach of 6px 3/4 wood top slab
        ".oHHHHHHHHHHHHHHHHHHHHHHHHHHFFo.",  # 20 1px bright chamfered front wood lip
        ".owwwwwwwwwwwwwwwwwwwwwwwwwwwwo.",  # 21 1px under-lip eave shadow
        ".oWeeeeeeeWoooddddoooWeeeeeeeWo.",  # 22 3-bay front: left door | dark AV bay | right door
        ".oWeWWWWWeWodkkkkkkdoWeWWWWWeWo.",  # 23 AV set-top console inside center shelf
        ".oWeWyyWWeWodkCAAkkdoWeWyyWWeWo.",  # 24 brass handles + glowing cyan display on AV deck
        ".oWeWWWWWeWoodddddddoWeWWWWWeWo.",  # 25
        ".oWeWWWWWeWoeeeeeeeeoWeWWWWWeWo.",  # 26 center bay lower wood shelf
        ".oWwwwwwwwWowwwwwwwwoWwwwwwwwWo.",  # 27 cabinet lower frame rail
        ".oooooooooooooooooooooooooooooo.",  # 28 cabinet bottom contour
        "..oWWoSSSSSSSSSSSSSSSSSSSSSoWwoS",  # 29 tapered wooden legs + under-console shadow
        "..ooooSSSSSSSSSSSSSSSSSSSSSooooS",  # 30 grounded shadow
        "....sssssssssssssssssssssssssss.",  # 31
    ]
    return render_grid(rows, L)


def make_aud_lectern(R: dict) -> Image.Image:
    """5. mc-in-opus-aud-lectern (16x32) — 금빛 문장과 쌍 마이크 연설대 (Class A auditorium lectern)."""
    L = {
        "s": R["kuro"][0],       # dark mic contour & floor shadow
        "S": R["kuro"][1],       # floor shadow soft
        "k": R["kuro"][2],       # mic stem
        "m": R["steel"][4],      # mic capsule mid
        "M": R["steel"][6],      # mic capsule silver glint
        "o": R["darkwood"][0],   # dark mahogany contour
        "d": R["darkwood"][1],   # deep mahogany under-lip shadow
        "w": R["cha"][1],        # dark mahogany recess
        "W": R["cha"][2],        # mahogany pilaster shade
        "c": R["cha"][3],        # mahogany body mid
        "C": R["cha"][4],        # mahogany top / trim lit
        "E": R["cha"][5],        # mahogany desk bevel lit
        "H": R["cha"][6],        # mahogany front book-stop lip highlight
        "p": R["white"][4],      # manuscript page shade
        "P": R["white"][6],      # manuscript page bright white
        "t": R["steel"][3],      # speech text ink lines
        "r": R["red"][3],        # red ribbon bookmark
        "g": R["orange"][1],     # bronze crest shadow
        "G": R["orange"][3],     # gold crest mid
        "Y": R["orange"][4],     # gold crest bright
        "Z": R["orange"][5],     # gold crest specular gleam
    }
    rows = [
        "....ss....ss....",  # 0  twin microphone capsule contours
        "...sMms..smMs...",  # 1  twin silver condenser capsules (쌍 마이크)
        "...sks....sks...",  # 2  curved twin gooseneck stems
        "...sk......ks...",  # 3
        "..ookooooooook..",  # 4  lectern head back rail w/ mic mounts
        "..oEEEEEEEEECo..",  # 5  deep 3/4 slanted reading table (7px: y=5..11)
        "..oEPPPPPPPpCo..",  # 6  open white speech manuscript on desk
        "..oEPttPttPpCo..",  # 7  printed speech lines
        "..oEPPPPPPppCo..",  # 8
        "..oEPttPtrPpCo..",  # 9  speech lines + red bookmark ribbon
        "..oECCCCCrrCCo..",  # 10 lower reading deck + ribbon tail
        "..oHHHHHHHHrCo..",  # 11 1px raised book-stop front lip + ribbon tip
        "..oddddddddddo..",  # 12 1px overhang shadow beneath reading desk
        "...oCWccccWWo...",  # 13 formal mahogany column upper molding
        "...oCWcZZcWWo...",  # 14 gleaming symmetrical Golden Crest crown (금빛 문장)
        "...oCWZYYZWWo...",  # 15 golden shield & wings
        "...oCWYYYYGWo...",  # 16
        "...oCWGYYGGWo...",  # 17
        "...oCWcGGcWWo...",  # 18 crest lower point
        "...oCWccccWWo...",  # 19 fluted pilasters + recessed walnut panel
        "...oCWccccWWo...",  # 20
        "...oCWccccWWo...",  # 21
        "...oCWwwwwWWo...",  # 22
        "...oCCCCCCCCo...",  # 23 column base molding
        "..ooHHHHHHHHoo..",  # 24 stepped plinth 3/4 top ledge (y=24..25)
        "..oEEEEEEEECCo..",  # 25
        "..oCCCCCCCCWWo..",  # 26 plinth vertical front face
        "..oWWWWWWWWddoS.",  # 27 plinth lower shadow + floor cast shadow
        "..ooooooooooooSS",  # 28 plinth base contour
        "...ssssssssssss.",  # 29 grounded shadow
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_dept_sign_pillar(R: dict) -> Image.Image:
    """6. mc-in-opus-dept-sign-pillar (16x32) — 금속 기둥에 엇갈려 달린 남색·와인색 화살표 안내판 세 장."""
    L = {
        "s": R["kuro"][0],       # floor shadow & dark contour
        "S": R["kuro"][1],       # floor shadow soft
        "o": R["steel"][0],      # dark metal outline (#151f2a)
        "d": R["steel"][1],      # dark steel shade
        "m": R["steel"][2],      # steel pole right shade
        "M": R["steel"][4],      # steel mid-lit
        "L": R["steel"][5],      # brushed steel pole lit
        "H": R["steel"][6],      # steel cap / extruded top rim specular
        "n": R["navy"][0],       # navy sign outline
        "N": R["navy"][2],       # navy sign face
        "B": R["navy"][4],       # navy sign top bevel
        "r": R["red"][0],        # wine sign outline
        "R": R["red"][2],        # wine/burgundy sign face
        "K": R["red"][4],        # wine sign top bevel
        "W": R["white"][6],      # crisp white arrow & floor text
        "Y": R["orange"][4],     # gold floor badge
        "C": R["glass"][5],      # cyan category dot
    }
    rows = [
        "................",  # 0
        "......oooo......",  # 1  domed cylindrical metal post finial
        ".....oHMMMo.....",  # 2  3/4 ellipse cap on brushed steel pillar
        ".....oLMMmo.....",  # 3
        ".nnnnnnLMmo.....",  # 4  Blade 1 (Navy, pointing LEFT) top contour
        "nBBBBBHLMmo.....",  # 5  extruded 1px top thickness rim
        "nNNWNNNLMmo.....",  # 6  crisp left-pointing arrow (<--)
        "nNWWWNYLMmo.....",  # 7  arrow shaft + gold floor badge
        "nNNWNNNLMmo.....",  # 8
        ".nnnnnnLMmorrrr.",  # 9  Blade 1 bottom | Blade 2 (Wine, pointing RIGHT) top
        "......oLMmHKKKKr",  # 10 extruded 1px wine-red top thickness rim
        "......oLMmRRRWWr",  # 11 crisp right-pointing arrow (-->)
        "......oLMmRYWWWr",  # 12 gold floor badge + arrow head
        "......oLMmRRRWWr",  # 13
        "......oLMmorrrr.",  # 14 Blade 2 bottom contour
        ".nnnnnnLMmo.....",  # 15 Blade 3 (Navy, pointing LEFT) top contour
        "nBBBBBHLMmo.....",  # 16 extruded 1px top thickness rim
        "nNNWNNNLMmo.....",  # 17 crisp left-pointing arrow (<--)
        "nNWWWCNLMmo.....",  # 18 arrow shaft + cyan dept badge
        "nNNWNNNLMmo.....",  # 19
        ".nnnnnnLMmo.....",  # 20 Blade 3 bottom contour
        "......oLMmo.....",  # 21 lower brushed metal pillar shaft
        "......oLMmo.....",  # 22
        "......oLMmo.....",  # 23
        ".....ooLMmoo....",  # 24 pillar collar flange
        "....oHHLMmMMo...",  # 25 heavy 3/4 elliptical steel base plate (4px: y=25..28)
        "...oHMMMMMMMmo..",  # 26
        "...oMMMMMMMMdoS.",  # 27 base plate front thickness lip
        "....ooooooooooSS",  # 28 base contour + cast shadow
        ".....sssssssssS.",  # 29 grounded shadow
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_beer_server(R: dict) -> Image.Image:
    """7. mc-in-opus-izakaya-beer-server (16x32) — 생맥주 서버와 거품 낸 잔 (Class A appliance + mug)."""
    L = {
        "s": R["kuro"][0],       # crisp dark contour & floor shadow
        "S": R["kuro"][1],       # soft shadow
        "k": R["kuro"][2],       # black tap lever grip
        "K": R["kuro"][4],       # black tap lever highlight
        "o": R["steel"][0],      # dark steel contour (#151f2a)
        "d": R["steel"][1],      # drip grate slots / deep steel
        "m": R["steel"][2],      # stainless right shade
        "M": R["steel"][3],      # stainless mid
        "u": R["steel"][4],      # stainless top plane mid-lit
        "L": R["steel"][5],      # stainless brushed lit
        "H": R["steel"][6],      # stainless 1px front bevel & spout highlight
        "g": R["orange"][2],     # amber beer deep
        "G": R["orange"][3],     # golden draft beer mid
        "Y": R["orange"][4],     # golden beer lit / brass ferrule
        "Z": R["orange"][5],     # golden beer bright / brass gleam
        "r": R["red"][2],        # izakaya medallion crimson
        "W": R["white"][6],      # snowy creamy beer foam head
        "w": R["coolwhite"][4],  # foam soft right shade
        "c": R["glass"][5],      # glass mug rim & handle highlight
    }
    rows = [
        "....ss..ss......",  # 0  twin tap handle top contours
        "...sKks.sZs.....",  # 1  black draft handle + gold foam tap handle
        "...sKks.sYs.....",  # 2
        "...sYos.sYos....",  # 3  brass tap ferrules
        "..ooooooooooo...",  # 4  chiller unit back contour
        ".oLLLLLLLLLLMo..",  # 5  5px deep 3/4 stainless top deck (y=5..9)
        ".oLudududuLLMo..",  # 6  top cooling vent louvers
        ".oLuuuuuuuuMMo..",  # 7  brushed stainless top plane
        ".oLuuuuuuuuMMo..",  # 8
        ".oHHHHHHHHHHLo..",  # 9  1px bright stainless front bevel
        ".ommmmmmmmmmmo..",  # 10 under-bevel seam shadow
        ".oHLLLrZYLLLmo..",  # 11 red & gold izakaya draft medallion on front
        ".oHLLLrYrLLLmo..",  # 12
        ".oHLLLoHooYoMo..",  # 13 twin chrome & brass tap shanks
        ".oHLLLHZ..GYmo..",  # 14 projecting draft nozzle spouts
        ".oHLLLYo.oWWWo..",  # 15 brass spout tip | frothy white foam dome!
        ".oHLLLLMoWWWWwo.",  # 16 overflowing snowy beer foam head (거품 낸 잔)
        ".oHLLLLMoWWWWwco",  # 17 thick foam collar + glass mug rim
        ".oHLLLLMoZZYGgco",  # 18 glowing golden draft beer + mug handle top
        ".oHLLLLMoZYYGgoc",  # 19 glass handle loop (x=14..15)
        ".oHLLLLMoZYYGgoc",  # 20
        ".oHLLLLMoZYYGgco",  # 21
        ".oMMMMMMoGGGggo.",  # 22 chiller lower body + lower golden beer
        ".oHLdLdLoWWWWwo.",  # 23 projecting 3/4 perforated drip tray + heavy mug base
        ".oHLdLdLdLoooo..",  # 24 drip tray drain grate (y=23..25)
        ".oHHHHHHHHHHMo..",  # 25 drip tray 1px front stainless lip
        ".oMMMMMMMMMMmoS.",  # 26 drip tray front skirt
        ".oooooooooooooSS",  # 27 rubber base contour
        "..ssssssssssssS.",  # 28 grounded shadow
        "................",  # 29
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_izakaya_lantern(R: dict) -> Image.Image:
    """8. mc-in-opus-izakaya-lantern (16x32) — 벽에 건 붉은 종이 제등 (Class C wall bracket chochin)."""
    L = {
        "s": R["kuro"][0],       # crisp dark lacquer/bracket contour
        "S": R["kuro"][1],       # soft wall shadow
        "k": R["kuro"][2],       # black-lacquered chochin collar
        "K": R["kuro"][4],       # lacquer collar highlight
        "o": R["darkwood"][0],   # dark timber bracket contour & calligraphy ink
        "w": R["cha"][2],        # timber bracket dark
        "W": R["cha"][4],        # timber bracket mid
        "E": R["cha"][6],        # timber bracket 3/4 top edge lit
        "m": R["steel"][5],      # iron hanging hook ring
        "r": R["maple"][0],      # lantern dark crimson contour
        "d": R["maple"][1],      # lantern deep right shade
        "q": R["maple"][2],      # outer rib crease
        "R": R["maple"][3],      # rich crimson paper mid-dark & lit rib
        "M": R["maple"][4],      # vermilion-red paper mid & warm center rib
        "A": R["aka"][5],        # warm internal glow vermilion-amber
        "G": R["orange"][4],     # bright candle core glow & gold fittings/tassel knot
        "Z": R["orange"][5],     # brightest inner lantern glow
        "t": R["red"][2],        # silk tassel crimson fringe
        "T": R["red"][3],        # silk tassel lit fringe
    }
    rows = [
        "................",  # 0
        "....oooooooo....",  # 1  wall-mounted wooden bracket backplate
        "....oEEEEEEo....",  # 2  wooden bracket arm 3/4 top face
        "....oWWWWWWoS...",  # 3  bracket arm front lip
        "....owwmmwwoS...",  # 4  iron hanging eye-bolt under arm
        ".....oommooSS...",  # 5  wall mount base + iron hook
        ".....ssssssS....",  # 6  upper lacquer cap contour
        "....sKkkkkGks...",  # 7  3/4 elliptical black-lacquered top cap + gold trim
        "....skkkkkkks...",  # 8
        "...rRMMMMMMRRr..",  # 9  lantern upper shoulder
        "..rRMAAGGGAMRRr.",  # 10 glowing red washi paper body expands
        "..rRMAGoZoGAMdrS",  # 11 warm candle core glow + dark kanji stroke
        "..rqRMMoMoMMqdrS",  # 12 warm-lit bamboo rib #1 (glows through center!)
        "..rRMAGoooGAMdrS",  # 13 bold vertical izakaya kanji stroke
        "..rRMAAGoGAAMdrS",  # 14
        "..rqRMMoMoMMqdrS",  # 15 warm-lit bamboo rib #2
        "..rRMAGoooGAMdrS",  # 16 second kanji character
        "..rRMAGoZoGAMdrS",  # 17 warm candle core gleam
        "..rqRMMoMoMMqdrS",  # 18 warm-lit bamboo rib #3
        "..rRMAAGoGAAMdrS",  # 19
        "..rRMMAAAAAMMdrS",  # 20
        "...rqRMMMMMRqdrS",  # 21 lower bamboo rib #4
        "...rRMMMMMMMRrS.",  # 22 lantern lower taper
        "....sKkkkkGksS..",  # 23 black-lacquered bottom collar + gold trim
        "....sssssssss...",  # 24 bottom collar contour
        "......sGZs......",  # 25 golden braided silk knot
        "......rTtr......",  # 26 hanging red silk tassel
        "......rTtrS.....",  # 27
        "......rt.rS.....",  # 28 split tassel fringe tips
        "................",  # 29
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_konbini_atm(R: dict) -> Image.Image:
    """9. mc-in-opus-konbini-atm (16x32) — 파란 띠 ATM (Class A convenience store ATM kiosk)."""
    L = {
        "s": R["kuro"][0],       # floor shadow
        "S": R["kuro"][1],       # dark kickplate / soft shadow
        "k": R["kuro"][2],       # dark card/cash slot recess
        "o": R["steel"][0],      # outer cabinet dark contour (#151f2a)
        "d": R["coolwhite"][0],  # cabinet deep right shade
        "c": R["coolwhite"][1],  # cabinet side shade
        "C": R["coolwhite"][3],  # cabinet off-white mid
        "w": R["coolwhite"][4],  # cabinet top plane cool-white
        "W": R["white"][5],      # cabinet front bright white
        "H": R["white"][6],      # specular 1px front bevel / ATM logo text
        "b": R["blue"][1],       # blue stripe dark shade
        "B": R["blue"][2],       # blue stripe mid-dark
        "u": R["blue"][3],       # iconic konbini blue stripe
        "U": R["blue"][4],       # illuminated blue fascia lit
        "V": R["blue"][5],       # blue fascia top highlight
        "g": R["glass"][2],      # touchscreen deep cyan
        "G": R["glass"][4],      # touchscreen mid cyan
        "A": R["glass"][6],      # touchscreen UI button glint
        "l": R["foliage"][5],    # green card-slot LED
        "m": R["steel"][3],      # cash shutter / keypad grey
        "M": R["steel"][5],      # metallic keypad lit
    }
    rows = [
        "................",  # 0
        "..oooooooooooo..",  # 1  ATM crown back contour
        ".oWWWWWWWWWWWwo.",  # 2  5px deep 3/4 top hood (y=2..6)
        ".oWwwwwwwwwwwCo.",  # 3  distinct cool-white top hood plane
        ".oWwwwwwwwwwwCo.",  # 4
        ".oHHHHHHHHHHHWo.",  # 5  1px bright specular hood front lip
        ".oVVVVVVVVVVVUo.",  # 6  illuminated BLUE brand header stripe (파란 띠 #1)
        ".oUUHUUHUHUUUUo.",  # 7  crisp white ATM pixel lettering on blue fascia
        ".obbbbbbbbbbbbo.",  # 8  under-header recess shadow
        ".oWWooooooooCco.",  # 9  side privacy wings frame recessed terminal bay
        ".oWWogGAAAGkoCo.",  # 10 glowing cyan touchscreen + card reader bay
        ".oWWogGAAGgloCo.",  # 11 touchscreen UI + glowing green card-slot LED
        ".oWWogGGGGgkoCo.",  # 12
        ".oWWogGAAGmmoCo.",  # 13 touchscreen + receipt dispenser slot
        ".oWWooooooooCco.",  # 14 screen bezel bottom
        ".oWWwMMMMMMwCCo.",  # 15 projecting 3/4 PIN-pad shelf (3px: y=15..17)
        ".oWWwMMmmMMwCCo.",  # 16 metallic PIN keypad + side palm rest
        ".oHHHHHHHHHHWCo.",  # 17 keypad shelf 1px bright nose lip
        ".oUUUUUUUUUUUBo.",  # 18 wrap-around BLUE console belt stripe (파란 띠 #2)
        ".ouuuuuuuuuuuBo.",  # 19
        ".oddddddddddddo.",  # 20 under-ledge overhang shadow
        ".oWWWWWWWWWWCco.",  # 21 lower steel cash-safe body
        ".oWWokkkkkkoCco.",  # 22 recessed cash dispenser shutter
        ".oWWommmmmmoCco.",  # 23
        ".oWWWWWWWWWWCco.",  # 24
        ".oWWWWWWWWWWCdo.",  # 25
        ".oUUUUUUUUUUUBo.",  # 26 lower BLUE accent band (파란 띠 #3)
        ".oCCCCCCCCCCcdoS",  # 27 lower steel trim
        ".oSSSSSSSSSSSdoS",  # 28 dark recessed kickplate
        "..ooooooooooooSS",  # 29 base contour
        "...ssssssssssss.",  # 30 grounded shadow
        "................",  # 31
    ]
    return render_grid(rows, L)


def make_lecture_podium(R: dict) -> Image.Image:
    """10. mc-in-opus-lecture-podium (16x32) — 마이크와 모니터가 달린 나무 교탁, 금빛 학교 문장."""
    L = {
        "s": R["kuro"][0],       # crisp dark contour & floor shadow
        "S": R["kuro"][1],       # dark kickbase / soft shadow
        "k": R["kuro"][2],       # slim LCD monitor bezel & mic stem
        "K": R["kuro"][4],       # slim monitor 1px top bezel highlight
        "g": R["glass"][2],      # instructor monitor screen dark
        "G": R["glass"][4],      # instructor monitor cyan mid
        "A": R["glass"][6],      # instructor monitor bright UI glint
        "m": R["steel"][5],      # microphone capsule silver
        "o": R["soil"][0],       # warm oak dark contour
        "d": R["soil"][1],       # under-desk overhang shadow / louver slot
        "w": R["soil"][2],       # oak side/recess shade
        "W": R["soil"][3],       # warm honey-oak front mid
        "e": R["soil"][4],       # warm oak lit panel
        "E": R["soil"][5],       # warm oak 3/4 desktop lit
        "H": R["cha"][7],        # bright oak 1px front desk lip
        "P": R["white"][6],      # lecture notes pad on right of desk
        "t": R["steel"][3],      # notes text tick
        "n": R["navy"][2],       # university seal navy core
        "y": R["orange"][2],     # gold seal bronze shade
        "Y": R["orange"][4],     # gold university crest bright
        "Z": R["orange"][5],     # gold university crest specular gleam
    }
    rows = [
        "..........sss...",  # 0  gooseneck mic head contour
        "..ssssssssmkss..",  # 1  slim Class B instructor LCD monitor + mic capsule
        ".sKKKKKKKKs.sks.",  # 2  1px slim monitor top bezel
        ".skgGAAAGks.sks.",  # 3  tilted glowing cyan instructor screen (모니터)
        ".skgGGGGgks..ks.",  # 4
        ".oosssssssoooko.",  # 5  wide multimedia podium back contour
        ".oEEEEkkEEEEkEo.",  # 6  6px deep 3/4 honey-oak desktop (y=6..11) + monitor neck
        ".oEEssssssEPPwo.",  # 7  monitor base on wood top + white lecture notes
        ".oEEEEEEEEEPtwo.",  # 8
        ".oEEEEEEEEEPPwo.",  # 9
        ".oEEEEEEEEEeewo.",  # 10
        ".oHHHHHHHHHHHeo.",  # 11 1px bright oak front lip
        ".oddddddddddddo.",  # 12 1px overhang shadow under desktop
        ".oWeWWWWWWWWeWo.",  # 13 wide boxy oak smart-podium body (x=1..14)
        ".oWeeWWWWWeeWWo.",  # 14 framed wood front panel
        ".oWeWWYZYWWeWWo.",  # 15 Golden University Crest (금빛 학교 문장)
        ".oWeWYZnnZYeWWo.",  # 16 gold wreath around academic navy shield core
        ".oWeWYnnnnYeWWo.",  # 17
        ".oWeWWYyyYWeWWo.",  # 18
        ".oWeWWWyyWWeWWo.",  # 19 seal bottom point
        ".oWeeWWWWWWeeWo.",  # 20
        ".oWeWWWWWWWWeWo.",  # 21
        ".oWeddddddddeWo.",  # 22 PC/AV cooling louver slot #1
        ".oWeWWWWWWWWeWo.",  # 23
        ".oWeddddddddeWo.",  # 24 PC/AV cooling louver slot #2
        ".oWeWWWWWWWWeWo.",  # 25
        ".oWwwwwwwwwwwWo.",  # 26 lower oak trim rail
        ".oSSSSSSSSSSSwos",  # 27 recessed dark plinth kickbase
        ".oooooooooooooos",  # 28 base contour
        "..sssssssssssss.",  # 29 grounded shadow
        "................",  # 30
        "................",  # 31
    ]
    return render_grid(rows, L)


BUILDERS = {
    "mc-in-mci-pallet": (16, 32, make_pallet),
    "mc-in-mci-toilet": (16, 32, make_toilet),
    "mc-in-mci-hosp-bed": (16, 48, make_hosp_bed),
    "mc-in-mci-tv-stand": (32, 32, make_tv_stand),
    "mc-in-opus-aud-lectern": (16, 32, make_aud_lectern),
    "mc-in-opus-dept-sign-pillar": (16, 32, make_dept_sign_pillar),
    "mc-in-opus-izakaya-beer-server": (16, 32, make_beer_server),
    "mc-in-opus-izakaya-lantern": (16, 32, make_izakaya_lantern),
    "mc-in-opus-konbini-atm": (16, 32, make_konbini_atm),
    "mc-in-opus-lecture-podium": (16, 32, make_lecture_podium),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    for item_id, (w, h, fn) in BUILDERS.items():
        img = fn(ramps)
        if img.size != (w, h):
            raise AssertionError(f"{item_id}: size {img.size} != ({w}, {h})")
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, "PNG")
        print(f"Wrote {out_path} ({w}x{h})")


if __name__ == "__main__":
    main()
