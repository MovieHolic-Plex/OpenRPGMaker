#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for snow_north-b06 (10 items).

Every item is individually hand-crafted for Nordic winter / snow_north 3/4 top-down
orthographic perspective using ONLY locked palette colors from snow-north.json,
binary alpha (0 or 255), and zero pure black (#000000). No generic box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b06_out"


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
            px[x, y] = legend[ch]
    return img


def put(px, w: int, h: int, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c


def hline(px, w: int, h: int, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, c)


def vline(px, w: int, h: int, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, c)


# ---------------------------------------------------------------------------
# 1. sn-ski-rack (16x32) — 스키 통(나무 통에 꽂아 세운 스키 셋)
# Three fanned Nordic wooden skis (pale birch left, crimson-painted center,
# honey spruce right) + slender ash ski pole with round snow-basket standing
# inside a plump curved stave barrel with elliptical 3/4 mouth & iron hoops.
# ---------------------------------------------------------------------------
def make_ski_rack(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d deep wood outline
        "o": R["kuro"][1],       # #162132 iron/cavity outline
        "c": R["darkwood"][0],   # #120d14 deep barrel interior
        "d": R["cha"][1],        # #3d1f30 barrel shadow stave
        "w": R["cha"][2],        # #5a2e33 dark wood / leather strap
        "m": R["cha"][3],        # #77423a mid-dark wood
        "W": R["cha"][4],        # #95593f mid spruce
        "l": R["cha"][5],        # #b47a4c lit spruce
        "h": R["cha"][6],        # #d0a068 bright spruce rim
        "b": R["yellow"][3],     # #c0b088 birch ski mid
        "B": R["yellow"][4],     # #dbd2a8 birch ski lit
        "F": R["yellow"][5],     # #edecce ski tip highlight
        "r": R["red"][2],        # #8e2a30 crimson ski shade
        "R": R["red"][3],        # #b84434 crimson ski mid
        "P": R["red"][4],        # #d86a44 crimson ski highlight
        "i": R["steel"][1],      # #263343 iron hoop dark
        "I": R["steel"][3],      # #5c6a7a iron hoop mid
        "M": R["steel"][5],      # #a1aebe iron hoop highlight/rivet
        "n": R["coolwhite"][2],  # #9daec1 snow shadow
        "N": R["white"][4],      # #d8e3f0 snow mid
        "S": R["white"][6],      # #f7fbff snow bright
        "s": R["ink"][1],        # #1a273b cast ground shadow
    }
    rows = [
        "......kFFk......",
        "......kPRk......",
        "..kFk.kRPk......",
        ".kFBk.kRRk..kFk.",
        ".kBbk.kPRk.khlk.",
        "..kBbk.RRk.klWk.",
        "..kBbk.PRk.klWk.",
        "..kbBk.RRk.kWwk.",
        "..kBbk.wwk.lWk.k",
        "..kwwk.PRkkwWkmk",
        "...kBk.RRklWk.wk",
        "...kbBkPRklWk.mk",
        "...kBbkRRklWkwmk",
        "...kbBkPRkWlkmwk",
        "...kkBbkRklWkwk.",
        "..kSNBbkRklWcck.",
        ".kSSNnccRclWccko",
        ".kNnnhhlhhWWddo.",
        "..klhWlWWWWmmdo.",
        ".oklhWlWWWWmmdoo",
        ".oMMIIIIIIIIiioo",
        ".oklWWlWWmWmmdoo",
        ".oklWWlWWmWmmdoo",
        ".oklWWlWWmWmmdoo",
        ".oklWWlWWmWmmdoo",
        ".oMMIIIIIIIIiioo",
        "..kSNWlWWmWmmdo.",
        ".kSSNnWWWWmmddo.",
        ".knnnkwmmmmddos.",
        "..ssskoooooooss.",
        ".....sssssssss..",
        "................",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 2. sn-sled (32x16) — 짐 썰매(나무 바닥·상자와 자루 짐)
# Nordic cargo runner sled facing left: smooth curved twin swan-neck runner
# prows rising from the bottom steel runner with coiled hemp tow-rope, slatted
# deck on open vertical struts, iron-bound wooden crate with snow & crimson
# strap, plump symmetric tied burlap grain sack, and spiral-end teal bedroll.
# ---------------------------------------------------------------------------
def make_sled(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d wood/cargo outline
        "o": R["kuro"][1],       # #162132 steel/runner outline
        "d": R["cha"][1],        # #3d1f30 deep wood shadow
        "w": R["cha"][2],        # #5a2e33 dark wood
        "m": R["cha"][3],        # #77423a mid-dark wood
        "W": R["cha"][4],        # #95593f mid spruce
        "l": R["cha"][5],        # #b47a4c lit spruce
        "h": R["cha"][6],        # #d0a068 bright wood bevel
        "r": R["red"][2],        # #8e2a30 strap dark
        "R": R["red"][3],        # #b84434 strap mid
        "P": R["red"][4],        # #d86a44 strap lit
        "a": R["straw"][1],      # #56534d burlap deep shade
        "b": R["straw"][2],      # #79776c burlap shade
        "B": R["straw"][3],      # #9d9c8d burlap mid
        "Y": R["yellow"][3],     # #c0b088 warm sack/rope tan
        "F": R["yellow"][4],     # #dbd2a8 sack/rope highlight
        "E": R["yellow"][5],     # #edecce rope/spiral highlight
        "t": R["teal"][1],       # #144a50 bedroll dark teal
        "T": R["teal"][2],       # #20706c bedroll mid teal
        "C": R["teal"][3],       # #3c9888 bedroll lit teal
        "A": R["teal"][4],       # #6cbca0 bedroll highlight
        "i": R["steel"][1],      # #263343 dark iron
        "I": R["steel"][3],      # #5c6a7a mid steel
        "M": R["steel"][5],      # #a1aebe bright steel runner gleam
        "n": R["coolwhite"][2],  # #9daec1 snow shadow
        "N": R["white"][4],      # #d8e3f0 snow mid
        "S": R["white"][6],      # #f7fbff snow bright
        "s": R["ink"][1],        # #1a273b cast ground shadow
    }
    rows = [
        "..................kkFEkk........",
        ".....kkkkkkkkkkk.kFFYYBbk.......",
        ".....kSSNNllPlhk..kPRRrk........",
        ".....kSNnlllRlhk.kFFYYBBk.......",
        ".....kllllllRlhk.kFFYYBBbkkkkk..",
        "..kk.khhhhhhPhhk.kFYBYBBakAYACk.",
        ".khlkoImWWWWWRWMo.kYBYBBakCYCTtk",
        "khlFFoWWWWWWWRWWo.kBBYBBbkCEETtk",
        "kwlYFoImWWWWWRWMo.kbBBBBakTEttok",
        ".kwlFkhhllllRllhhkkabbbbaktttok.",
        "..kMllWWWWWWWWWWWWWWWWWWWWWddk..",
        "..oSNokmwksssssskwmksssskwmkok..",
        "...kSSnoWdossssssoWdossssoWdo...",
        "...onnMMMMIIIIIIIMMMIIIIIMMo....",
        ".....ssooooooooooooooooooooosss.",
        ".......sssssssssssssssssssssss..",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 3. sn-sled-wood (32x16) — 장작 실은 썰매
# Heavy forestry bobsled facing right: sweeping twin curved steel-shod runner
# horns on the right, upright timber stakes left & right, deep 3/4 receding
# bark log cylinders topped with drifted snow & a wedged woodcutter's axe, and
# two staggered tiers of crisp pale heartwood cut log ends on the south face.
# ---------------------------------------------------------------------------
def make_sled_wood(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d bark/wood outline
        "o": R["kuro"][1],       # #162132 iron/runner outline
        "x": R["darkwood"][2],   # #2d2128 deep spruce bark
        "d": R["cha"][1],        # #3d1f30 dark bark/wood shadow
        "w": R["cha"][2],        # #5a2e33 dark spruce bark
        "m": R["cha"][3],        # #77423a mid wood
        "W": R["cha"][4],        # #95593f warm wood
        "l": R["cha"][5],        # #b47a4c lit cut wood / handle
        "h": R["cha"][6],        # #d0a068 bright cut ring
        "Y": R["yellow"][3],     # #c0b088 heartwood mid
        "F": R["yellow"][4],     # #dbd2a8 heartwood bright
        "E": R["yellow"][5],     # #edecce pale heartwood highlight
        "c": R["cream"][3],      # #b5bfca birch bark mid
        "C": R["cream"][5],      # #e0e9f2 birch bark lit
        "i": R["steel"][1],      # #263343 iron dark
        "I": R["steel"][3],      # #5c6a7a steel mid
        "M": R["steel"][5],      # #a1aebe steel blade/runner highlight
        "G": R["steel"][6],      # #c5d2e1 axe edge glint
        "n": R["coolwhite"][2],  # #9daec1 snow shadow
        "N": R["white"][4],      # #d8e3f0 snow mid
        "S": R["white"][6],      # #f7fbff snow bright
        "s": R["ink"][1],        # #1a273b cast ground shadow
    }
    rows = [
        "..................ooMG..........",
        "......kkkkkSSNNkkoIIMGk.........",
        ".....kSSSSNSNnnlhllIIGkk........",
        "...kk.kNNnwwwwxxCCccIMwxkkk.....",
        "...khkwwmwwxCCccwwmxwwmwwhwk....",
        "...klwkFEhkFEhkFEhkFEhkwklwk.oo.",
        "...klwkYFmkYFmkYFmkYFmkxklwkoMIo",
        "...klwkkkkxkkkkkkkxkkkkFElwkIMo.",
        "...klwkFEhkFEhkFEhkFEhkYFlwIMIo.",
        "...klwkYFmkYFmkYFmkYFmkkklwkMIo.",
        "..khlWWWWWWWWWWWWWWWWWWWWWlhkMo.",
        "..kwwmmmmmmmmmmmmmmmmmmmmmddIMo.",
        "...sskwmksssssskwmksssskwmkoMMo.",
        "...ooMMMMIIIIIIIMMMIIIIIMMMMMSNo",
        "...ssooooooooooooooooooooooonSSn",
        ".....sssssssssssssssssssssssnnss",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 4. sn-stall-fish (48x32) — 생선 노점(얼음 위 생선, 줄무늬 천막)
# Bespoke 3/4 Nordic harbor fishmonger stall: parallel harbor-blue & canvas-white
# striped pitched awning dusted with snow, hanging smoked/dried cod & brass scale
# under the eave, smooth glacier-ice trough displaying crisp silver cod, pink
# marbled salmon fillet & cleaver, dripping icicles, crate & salt-herring barrel.
# ---------------------------------------------------------------------------
def make_stall_fish(R: dict) -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k = R["darkwood"][1]   # #1e161d wood outline
    o = R["kuro"][1]       # #162132 dark outline
    cav = R["ink"][0]      # #0b1729 deep shaded stall interior
    sh = R["ink"][1]       # #1a273b cast ground shadow

    wd0, wd1, wd2, wd3, wd4, wd5 = (
        R["cha"][1], R["cha"][2], R["cha"][3], R["cha"][4], R["cha"][5], R["cha"][6]
    )
    bl0, bl1, bl2, bl3, bl4 = (
        R["navy"][1], R["blue"][1], R["blue"][2], R["blue"][3], R["blue"][4]
    )
    cw0, cw1, cw2, cw3 = R["coolwhite"][1], R["coolwhite"][2], R["coolwhite"][4], R["white"][5]
    sn_s, sn_m, sn_b = R["coolwhite"][2], R["white"][4], R["white"][6]

    ic0, ic1, ic2, ic3 = R["glass"][2], R["glass"][4], R["glass"][5], R["glass"][6]
    st0, st1, st2, st3 = R["steel"][1], R["steel"][3], R["steel"][5], R["steel"][6]
    sal0, sal1, sal2 = R["aka"][3], R["aka"][5], R["aka"][6]
    gld0, gld1, gld2 = R["orange"][2], R["orange"][4], R["yellow"][5]

    # 1. Grounded contact shadow (y=29..31)
    hline(px, w, h, 2, 46, 30, sh)
    hline(px, w, h, 4, 45, 31, sh)
    hline(px, w, h, 3, 46, 29, sh)

    # 2. Shaded interior backdrop between posts (x=5..41, y=13..17)
    for y in range(13, 18):
        hline(px, w, h, 5, 41, y, cav)
    for x in (7, 39):
        vline(px, w, h, x, 13, 17, wd0)

    # 3. 3/4 Sloped Striped Awning Roof (x=3..43, y=1..13) — strict parallel vertical edges
    hline(px, w, h, 2, 44, 1, k)
    hline(px, w, h, 3, 43, 2, wd4)
    put(px, w, h, 2, 2, wd3)
    put(px, w, h, 44, 2, wd1)

    for y in range(2, 11):
        put(px, w, h, 3, y, o)
        put(px, w, h, 43, y, o)
        for x in range(4, 43):
            stripe = ((x - 4) // 4) % 2
            edge_in_stripe = (x - 4) % 4
            lit = (y <= 5 and x < 30) or (y <= 3)
            dark = (y >= 9) or (x >= 38)
            if stripe == 0:
                if dark:
                    c = bl1
                elif lit:
                    c = bl4 if edge_in_stripe == 1 else bl3
                else:
                    c = bl2 if edge_in_stripe == 3 else bl3
            else:
                if dark:
                    c = cw1
                elif lit:
                    c = sn_b if edge_in_stripe == 1 else cw3
                else:
                    c = cw1 if edge_in_stripe == 3 else cw2
            put(px, w, h, x, y, c)

    for x in range(4, 43):
        stripe = ((x - 4) // 4) % 2
        put(px, w, h, x, 10, bl4 if stripe == 0 else sn_b)

    # Scalloped front valance (y=11..13)
    for x in range(3, 44):
        if x in (3, 43):
            put(px, w, h, x, 11, o)
            put(px, w, h, x, 12, o)
            continue
        stripe = ((x - 4) // 4) % 2
        pos = (x - 4) % 4
        c_val = bl2 if stripe == 0 else cw1
        c_bot = bl0 if stripe == 0 else cw0
        put(px, w, h, x, 11, c_val)
        if pos in (1, 2):
            put(px, w, h, x, 12, c_bot)
            put(px, w, h, x, 13, o)
        else:
            put(px, w, h, x, 12, o)

    # Snow drifts on upper-left ridge & lower-left awning corner
    for x, y, c in [
        (4, 1, sn_b), (5, 1, sn_b), (6, 1, sn_b), (7, 1, sn_b), (8, 1, sn_m), (9, 1, sn_b),
        (10, 1, sn_b), (11, 1, sn_m), (12, 1, sn_s),
        (4, 2, sn_b), (5, 2, sn_b), (6, 2, sn_b), (7, 2, sn_m), (8, 2, sn_s), (9, 2, sn_m), (10, 2, sn_s),
        (4, 3, sn_b), (5, 3, sn_m), (6, 3, sn_s),
        (35, 1, sn_b), (36, 1, sn_b), (37, 1, sn_m), (38, 1, sn_m), (39, 1, sn_s),
        (36, 2, sn_m), (37, 2, sn_s),
        (4, 8, sn_b), (5, 8, sn_m), (4, 9, sn_b), (5, 9, sn_b), (6, 9, sn_m), (7, 9, sn_s),
    ]:
        put(px, w, h, x, y, c)

    # 4. Front Wooden Corner Posts (x=4..5 and x=41..42, y=13..28)
    for y in range(13, 28):
        put(px, w, h, 3, y, k)
        put(px, w, h, 4, y, wd4 if y > 14 else wd1)
        put(px, w, h, 5, y, wd2 if y > 14 else wd0)
        put(px, w, h, 6, y, k)

        put(px, w, h, 40, y, k)
        put(px, w, h, 41, y, wd3 if y > 14 else wd1)
        put(px, w, h, 42, y, wd1 if y > 14 else wd0)

    # Hanging smoked/dried fish rack (x=9..23, y=13..16) + hanging brass scale (x=33..37)
    hline(px, w, h, 8, 25, 13, wd2)
    for fx, c_body, c_hi in [(10, sal0, sal1), (15, wd3, wd5), (20, sal0, sal2)]:
        put(px, w, h, fx, 13, gld2)
        put(px, w, h, fx, 14, c_hi)
        put(px, w, h, fx + 1, 14, c_body)
        put(px, w, h, fx, 15, c_hi)
        put(px, w, h, fx + 1, 15, c_body)
        put(px, w, h, fx, 16, cw1)
    put(px, w, h, 35, 13, gld1)
    hline(px, w, h, 33, 37, 14, gld2)
    put(px, w, h, 33, 15, gld0)
    put(px, w, h, 37, 15, gld0)
    hline(px, w, h, 32, 34, 16, gld1)
    hline(px, w, h, 36, 38, 16, gld1)

    # 5. Deep 3/4 Crushed-Ice Fish Trough Counter (x=4..41, y=17..29)
    hline(px, w, h, 4, 41, 17, k)
    for y in range(18, 23):
        put(px, w, h, 4, y, k)
        put(px, w, h, 5, y, wd4)
        put(px, w, h, 40, y, wd2)
        put(px, w, h, 41, y, k)

    # Calm cohesive glacier-ice bed (x=6..39, y=18..22) so fish silhouettes pop!
    for y in range(18, 23):
        for x in range(6, 40):
            if y == 18:
                c = ic0 if x > 28 else ic1
            elif (x // 3 + y) % 3 == 0:
                c = ic3
            else:
                c = ic2
            put(px, w, h, x, y, c)
    # Soft snow/ice mounds at trough corners
    for ix, iy in [(6, 18), (7, 18), (6, 19), (17, 22), (28, 18), (39, 22)]:
        put(px, w, h, ix, iy, sn_b)

    # Fish 1 & 2: Two crisp silver-blue Arctic cod laid diagonally on left (x=7..17)
    for ox, oy in [(7, 19), (13, 19)]:
        put(px, w, h, ox, oy + 1, bl1)         # forked tail fin
        put(px, w, h, ox, oy + 2, bl2)
        put(px, w, h, ox + 1, oy + 1, o)       # dark dorsal contour
        put(px, w, h, ox + 1, oy + 2, st3)     # bright silver flank
        put(px, w, h, ox + 2, oy, o)
        put(px, w, h, ox + 2, oy + 1, bl2)
        put(px, w, h, ox + 2, oy + 2, sn_b)    # gleaming white belly
        put(px, w, h, ox + 3, oy, o)
        put(px, w, h, ox + 3, oy + 1, st3)
        put(px, w, h, ox + 4, oy, st1)         # head/snout
        put(px, w, h, ox + 4, oy + 1, st2)

    # Fish 3: Crisp dark-backed Nordic salmon fillet in center (x=19..28)
    hline(px, w, h, 20, 26, 18, o)             # dark salmon skin back
    hline(px, w, h, 19, 26, 19, sal1)
    hline(px, w, h, 19, 26, 20, sal2)
    hline(px, w, h, 20, 26, 21, sal0)
    for sx in (21, 23, 25):
        put(px, w, h, sx, 19, sn_b)            # white fat marbling
        put(px, w, h, sx - 1, 20, sal1)
    put(px, w, h, 27, 19, st2)                 # silver head
    put(px, w, h, 27, 20, o)

    # Fish 4: Herring + spruce cutting board & steel cleaver on right (x=29..39)
    put(px, w, h, 29, 21, bl1)
    put(px, w, h, 30, 20, o)
    put(px, w, h, 30, 21, sn_b)
    put(px, w, h, 31, 19, o)
    put(px, w, h, 31, 20, st3)
    put(px, w, h, 32, 19, st2)

    for bx in range(34, 39):
        put(px, w, h, bx, 20, wd5)
        put(px, w, h, bx, 21, wd4)
        put(px, w, h, bx, 22, wd2)
    # Steel cleaver resting on board
    hline(px, w, h, 35, 37, 19, st3)
    hline(px, w, h, 35, 37, 20, st1)
    put(px, w, h, 38, 19, k)

    # Front wooden lip of ice trough (y=23) + eave shadow (y=24)
    hline(px, w, h, 4, 41, 23, wd5)
    put(px, w, h, 4, 23, k)
    put(px, w, h, 41, 23, k)
    hline(px, w, h, 5, 40, 24, wd0)

    # Front vertical plank apron (y=25..29)
    for y in range(25, 29):
        put(px, w, h, 4, y, k)
        put(px, w, h, 41, y, k)
        for x in range(5, 41):
            if x % 4 == 0:
                c = wd0
            elif x < 22:
                c = wd3 if (x % 4 == 1) else wd2
            else:
                c = wd2 if (x % 4 == 1) else wd1
            put(px, w, h, x, y, c)
    hline(px, w, h, 5, 40, 27, st0)
    for rx in range(7, 40, 6):
        put(px, w, h, rx, 27, st2)
    hline(px, w, h, 4, 41, 29, k)

    # Sparkling icicles dripping over front wooden lip
    for ix, ilen in [(9, 2), (10, 1), (21, 3), (22, 1), (31, 2)]:
        put(px, w, h, ix, 23, sn_b)
        for dy in range(1, ilen + 1):
            put(px, w, h, ix, 23 + dy, ic3 if dy < ilen else ic2)

    # 6. Side Props: Wooden fish crate left (x=1..4, y=22..29) & salt-herring barrel right
    for x in range(1, 5):
        put(px, w, h, x, 22, k)
        put(px, w, h, x, 23, sn_b if x < 3 else wd5)
        put(px, w, h, x, 24, sn_m if x < 3 else wd4)
        for y in range(25, 29):
            put(px, w, h, x, y, k if x == 1 else (wd3 if y != 27 else wd1))
        put(px, w, h, x, 29, k)

    hline(px, w, h, 41, 45, 19, k)
    hline(px, w, h, 41, 45, 20, ic3)
    put(px, w, h, 42, 18, bl2)
    put(px, w, h, 43, 19, st3)
    put(px, w, h, 44, 18, st2)
    hline(px, w, h, 40, 46, 21, wd4)
    put(px, w, h, 40, 21, k)
    put(px, w, h, 46, 21, k)
    for y in range(22, 29):
        put(px, w, h, 40, y, k)
        put(px, w, h, 46, y, k)
        if y in (23, 27):
            hline(px, w, h, 41, 45, y, st1)
            put(px, w, h, 42, y, st2)
        else:
            put(px, w, h, 41, y, wd4)
            put(px, w, h, 42, y, wd3)
            put(px, w, h, 43, y, wd2)
            put(px, w, h, 44, y, wd1)
            put(px, w, h, 45, y, wd0)
    hline(px, w, h, 41, 45, 29, k)

    return img


# ---------------------------------------------------------------------------
# 5. sn-stall-fur (48x32) — 모피 노점(모피 더미, 붉은 천막)
# Bespoke 3/4 Nordic fur-trader stall: carved horn-tipped log frame with heavy
# crimson felt canopy & golden geometric trim under drifted snow, back pelt
# hanging rack, thick split-log counter piled with folded wolf hides, organic
# shaggy bear pelt with hanging paws, and russet fox / cream sheepskin fleeces.
# ---------------------------------------------------------------------------
def make_stall_fur(R: dict) -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k = R["darkwood"][1]
    cav = R["darkwood"][0]
    sh = R["ink"][1]

    wd0, wd1, wd2, wd3, wd4, wd5 = (
        R["cha"][1], R["cha"][2], R["cha"][3], R["cha"][4], R["cha"][5], R["cha"][6]
    )
    rd0, rd1, rd2, rd3, rd4 = (
        R["maple"][1], R["maple"][2], R["red"][2], R["red"][3], R["red"][4]
    )
    gd0, gd1, gd2 = R["orange"][2], R["orange"][4], R["yellow"][5]
    sn_s, sn_m, sn_b = R["coolwhite"][2], R["white"][4], R["white"][6]

    wf0, wf1, wf2, wf3 = R["stone"][1], R["stone"][3], R["stone"][5], R["coolwhite"][4]
    br0, br1, br2, br3, br4 = (
        R["darkwood"][2], R["wood"][2], R["wood"][3], R["wood"][5], R["cedar"][5]
    )
    fx0, fx1, fx2, fx3 = R["orange"][1], R["orange"][3], R["orange"][4], R["yellow"][4]
    sh0, sh1, sh2 = R["straw"][2], R["straw"][4], R["straw"][5]

    # 1. Grounded contact shadow
    hline(px, w, h, 2, 46, 30, sh)
    hline(px, w, h, 4, 45, 31, sh)
    hline(px, w, h, 3, 46, 29, sh)

    # 2. Shaded interior + hanging fox & sable pelts (y=13..17)
    for y in range(13, 18):
        hline(px, w, h, 6, 41, y, cav)
    for hx, c0, c1, tip in [(11, fx0, fx2, sn_b), (16, br1, br3, br2), (31, wf0, wf2, wf3), (36, fx0, fx1, sn_b)]:
        put(px, w, h, hx, 13, c1)
        put(px, w, h, hx + 1, 13, c0)
        put(px, w, h, hx, 14, c1)
        put(px, w, h, hx + 1, 14, c0)
        put(px, w, h, hx, 15, tip)
        put(px, w, h, hx + 1, 15, c1)

    # 3. Carved Log-Ridge & Crimson Felt Canopy (x=3..44, y=1..13)
    for x, y, c in [
        (1, 1, k), (2, 1, gd2), (1, 2, gd1), (2, 2, wd4), (3, 2, wd3),
        (45, 1, gd2), (46, 1, k), (44, 2, wd2), (45, 2, gd1), (46, 2, k),
    ]:
        put(px, w, h, x, y, c)
    hline(px, w, h, 3, 44, 1, k)

    for y in range(2, 11):
        put(px, w, h, 3, y, k)
        put(px, w, h, 44, y, k)
        for x in range(4, 44):
            if (x - 4) % 9 == 0 and x > 4:
                c = rd1 if y >= 6 else rd2
            elif y <= 4 and x < 30:
                c = rd4 if (x + y) % 3 != 0 else rd3
            elif y <= 8 and x < 38:
                c = rd3 if (x - 4) % 9 < 5 else rd2
            else:
                c = rd1 if x >= 39 else rd2
            put(px, w, h, x, y, c)

    # Woven Nordic gold-ochre geometric band (y=9..10) & tasseled valance (y=11..13)
    for x in range(4, 44):
        put(px, w, h, x, 9, gd1 if x % 2 == 0 else rd1)
        put(px, w, h, x, 10, gd2 if (x % 4 == 1) else (gd1 if x % 2 == 1 else rd2))
    hline(px, w, h, 3, 44, 11, rd1)
    put(px, w, h, 3, 11, k)
    put(px, w, h, 44, 11, k)
    for x in range(4, 44):
        if x % 3 == 0:
            put(px, w, h, x, 12, gd1)
            put(px, w, h, x, 13, k)
        else:
            put(px, w, h, x, 12, rd0)
            put(px, w, h, x, 13, cav)

    # Heavy winter snow drift across upper-left & top-right of crimson roof
    for x, y, c in [
        (4, 1, sn_b), (5, 1, sn_b), (6, 1, sn_b), (7, 1, sn_b), (8, 1, sn_b),
        (9, 1, sn_b), (10, 1, sn_b), (11, 1, sn_b), (12, 1, sn_m), (13, 1, sn_m), (14, 1, sn_s),
        (4, 2, sn_b), (5, 2, sn_b), (6, 2, sn_b), (7, 2, sn_b), (8, 2, sn_b),
        (9, 2, sn_m), (10, 2, sn_m), (11, 2, sn_m), (12, 2, sn_s), (13, 2, sn_s),
        (4, 3, sn_b), (5, 3, sn_b), (6, 3, sn_m), (7, 3, sn_m), (8, 3, sn_s), (9, 3, sn_s),
        (4, 4, sn_m), (5, 4, sn_s),
        (37, 1, sn_b), (38, 1, sn_b), (39, 1, sn_b), (40, 1, sn_m), (41, 1, sn_m), (42, 1, sn_s),
        (38, 2, sn_b), (39, 2, sn_m), (40, 2, sn_s), (41, 2, sn_s),
    ]:
        put(px, w, h, x, y, c)

    # 4. Heavy Hewn Timber Corner Posts (x=4..6 and x=41..43, y=12..28)
    for y in range(12, 28):
        put(px, w, h, 4, y, k)
        put(px, w, h, 5, y, wd4 if y > 14 else wd1)
        put(px, w, h, 6, y, wd2 if y > 14 else wd0)
        put(px, w, h, 41, y, wd2 if y > 14 else wd0)
        put(px, w, h, 42, y, wd1 if y > 14 else wd0)
        put(px, w, h, 43, y, k)

    # 5. Split-Log Counter Base (x=5..42, y=17..29)
    for y in range(17, 23):
        hline(px, w, h, 6, 41, y, wd4 if y < 20 else wd3)
    hline(px, w, h, 5, 42, 23, wd5)
    hline(px, w, h, 6, 41, 24, wd1)
    for y in range(25, 29):
        for lx in (6, 7, 23, 24, 40, 41):
            put(px, w, h, lx, y, wd3 if lx % 2 == 0 else wd1)
        for ux in range(9, 17):
            put(px, w, h, ux, y, sh1 if y == 26 else (sh0 if y == 27 else br0))
        for ux in range(30, 39):
            put(px, w, h, ux, y, wf2 if y == 26 else (wf1 if y == 27 else br0))
    hline(px, w, h, 5, 42, 28, wd2)
    hline(px, w, h, 5, 42, 29, k)

    # 6. Lush Layered Fur Piles & Organic Shaggy Draped Bear Pelt!
    # Left stack: Thick horizontal folded layers of silver-wolf & arctic pelts (x=7..15, y=15..24)
    hline(px, w, h, 8, 15, 15, k)
    wolf_rows = [
        "SSSWWWww.",  # y=16 top arctic pelt fold
        "SWWWwwdd.",  # y=17
        "wwwwdddd.",  # y=18 fold crease
        "SSSWWWww.",  # y=19 lower wolf pelt fold
        "SWWWwwdd.",  # y=20
        "WWwwwwdd.",  # y=21
        "wwwwdddd.",  # y=22
    ]
    wmap = {"S": sn_b, "W": wf3, "w": wf2, "d": wf1}
    for dy, rstr in enumerate(wolf_rows):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                put(px, w, h, 7 + dx, 16 + dy, wmap[ch])
    vline(px, w, h, 11, 16, 22, rd1)  # crimson leather binding thong
    hline(px, w, h, 8, 14, 23, wf3)
    hline(px, w, h, 9, 13, 24, wf1)
    hline(px, w, h, 10, 12, 25, k)

    # Centerpiece: Hand-sculpted organic shaggy bear hide with vertical fur locks & hanging paws (x=16..30, y=16..28)
    bear_rows = [
        "..kkkkkkkkkkk..",  # y=16
        ".kHHLLMLMLLMMk.",  # y=17 3/4 tabletop fur back
        "kHHLMMdMMLMMddk",  # y=18 vertical shaggy fur locks
        "kHLMMdHLMMdMMdk",  # y=19
        "kHMMdHLLMdHMMdk",  # y=20
        "kHLLMHLMdHLMddk",  # y=21
        "kHHLLHLLMHLLMdk",  # y=22 front brink crest of pelt
        "kLMdMLMdMLMdMdk",  # y=23 draping down front of table
        "kMdMMdMMdMMddxk",  # y=24
        "kMdkLMdMLMdkdxk",  # y=25 left & right paw flaps + center tail/head drape!
        ".kk.kMMdMdk.kk.",  # y=26
        "....kMdddxk....",  # y=27
        ".....kkkkk.....",  # y=28
    ]
    bmap = {"k": k, "H": br4, "L": br3, "M": br2, "d": br1, "x": br0}
    for dy, rstr in enumerate(bear_rows):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                put(px, w, h, 16 + dx, 16 + dy, bmap[ch])

    # Right stack: Warm russet fox pelt with fluffy white tail + cream sheepskin fleece (x=31..40, y=15..24)
    hline(px, w, h, 32, 39, 15, k)
    fox_rows = [
        "FFFMMMmm..",  # y=16 sunlit russet fox top
        "FFMMMmmdd.",  # y=17
        "mmmmddddSS",  # y=18 fox tail curling right
        "CCCCccccSS",  # y=19 cream sheepskin fleece underneath + white tail tip
        "CCCCCcccSm",  # y=20
        "CCCccccc..",  # y=21
        "ccccssss..",  # y=22
        ".ccssss...",  # y=23 fluffy fleece overhang
    ]
    fmap = {"F": fx3, "M": fx2, "m": fx1, "d": fx0, "S": sn_b, "C": sh2, "c": sh1, "s": sh0}
    for dy, rstr in enumerate(fox_rows):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                put(px, w, h, 31 + dx, 16 + dy, fmap[ch])
    hline(px, w, h, 32, 38, 24, k)

    # 7. Side Props: Brass-clasped leather chest left (x=1..4, y=22..29) + rolled fur right (x=42..46)
    hline(px, w, h, 1, 5, 22, k)
    hline(px, w, h, 1, 4, 23, sn_b)
    put(px, w, h, 4, 23, wd4)
    hline(px, w, h, 1, 4, 24, wd5)
    for y in range(25, 29):
        put(px, w, h, 0, y, k)
        put(px, w, h, 1, y, wd3)
        put(px, w, h, 2, y, gd1 if y == 26 else wd2)
        put(px, w, h, 3, y, wd2)
        put(px, w, h, 4, y, wd1)
    hline(px, w, h, 1, 4, 29, k)

    hline(px, w, h, 43, 45, 18, k)
    put(px, w, h, 43, 19, sh2)
    put(px, w, h, 44, 19, br2)
    put(px, w, h, 45, 19, sh1)
    for y in range(20, 29):
        put(px, w, h, 42, y, k)
        put(px, w, h, 46, y, k)
        if y in (22, 26):
            hline(px, w, h, 43, 45, y, rd2)
            put(px, w, h, 43, y, rd3)
        else:
            put(px, w, h, 43, y, sh2)
            put(px, w, h, 44, y, sh1)
            put(px, w, h, 45, y, sh0)
    hline(px, w, h, 43, 45, 29, k)

    return img


# ---------------------------------------------------------------------------
# 6. sn-stall-wares (48x32) — 살림 노점(그릇·쇠붙이·천, 청록 천막)
# Bespoke 3/4 Nordic general-wares stall: ribbed pine-teal & seafoam canvas
# awning with snow cap, iron kettle trade sign left & glowing amber lantern
# right, 3/4 wooden display counter stocked with glazed clay bowls, forged iron
# stew pot & brassware, stacked horizontal cloth bolts, wicker basket & keg.
# ---------------------------------------------------------------------------
def make_stall_wares(R: dict) -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k = R["darkwood"][1]
    o = R["kuro"][1]
    cav = R["ink"][0]
    sh = R["ink"][1]

    wd0, wd1, wd2, wd3, wd4, wd5 = (
        R["cha"][1], R["cha"][2], R["cha"][3], R["cha"][4], R["cha"][5], R["cha"][6]
    )
    tl1, tl2, tl3, tl4 = R["teal"][1], R["teal"][2], R["teal"][3], R["teal"][4]
    fl1, fl2, fl3 = R["foliage"][1], R["foliage"][3], R["foliage"][4]
    sn_s, sn_m, sn_b = R["coolwhite"][2], R["white"][4], R["white"][6]

    st0, st1, st2, st3 = R["steel"][1], R["steel"][2], R["steel"][4], R["steel"][6]
    brs0, brs1, brs2 = R["orange"][2], R["orange"][4], R["yellow"][5]
    cly0, cly1, cly2 = R["brick"][2], R["brick"][4], R["brick"][6]
    crm0, crm1, crm2 = R["cream"][2], R["cream"][4], R["cream"][6]
    rd1, rd2, rd3 = R["red"][2], R["red"][3], R["red"][4]
    bl1, bl2, bl3 = R["blue"][2], R["blue"][3], R["blue"][4]
    yl1, yl2, yl3 = R["yellow"][2], R["yellow"][3], R["yellow"][5]

    # 1. Grounded contact shadow
    hline(px, w, h, 2, 46, 30, sh)
    hline(px, w, h, 4, 45, 31, sh)
    hline(px, w, h, 3, 46, 29, sh)

    # 2. Shaded interior + hanging copper/iron pans (y=13..17)
    for y in range(13, 18):
        hline(px, w, h, 6, 41, y, cav)
    for px_x, c_rim, c_in in [(12, cly1, cly2), (18, st2, st1), (25, brs1, brs0)]:
        put(px, w, h, px_x, 13, st2)
        put(px, w, h, px_x - 1, 14, c_rim)
        put(px, w, h, px_x, 14, c_in)
        put(px, w, h, px_x + 1, 14, c_rim)
        put(px, w, h, px_x, 15, c_rim)

    # 3. Ribbed Pine-Teal 3/4 Canvas Awning (x=4..43, y=1..13)
    hline(px, w, h, 4, 43, 1, o)
    for y in range(2, 11):
        put(px, w, h, 4, y, o)
        put(px, w, h, 43, y, o)
        for x in range(5, 43):
            if x in (14, 24, 33):
                c = tl4 if y <= 6 else tl3
            elif y == 2:
                c = tl4 if x < 32 else tl3
            elif y <= 5 and x < 30:
                c = tl3 if (x + y) % 3 != 0 else fl3
            elif y <= 8 and x < 37:
                c = tl2 if (x % 2 == 0) else fl2
            else:
                c = tl1 if x < 38 else fl1
            put(px, w, h, x, y, c)

    for x in range(5, 43):
        put(px, w, h, x, 10, crm2 if x in (14, 24, 33) else tl4)
        put(px, w, h, x, 11, tl2 if (x % 4 != 0) else crm1)
        if x % 4 != 0:
            put(px, w, h, x, 12, tl1)
            put(px, w, h, x, 13, o)
        else:
            put(px, w, h, x, 12, o)

    for x, y, c in [
        (5, 1, sn_b), (6, 1, sn_b), (7, 1, sn_b), (8, 1, sn_b), (9, 1, sn_b),
        (10, 1, sn_m), (11, 1, sn_m), (12, 1, sn_s),
        (5, 2, sn_b), (6, 2, sn_b), (7, 2, sn_b), (8, 2, sn_m), (9, 2, sn_m), (10, 2, sn_s),
        (5, 3, sn_b), (6, 3, sn_m), (7, 3, sn_s),
        (33, 1, sn_b), (34, 1, sn_b), (35, 1, sn_b), (36, 1, sn_b), (37, 1, sn_m), (38, 1, sn_s),
        (34, 2, sn_b), (35, 2, sn_m), (36, 2, sn_s),
    ]:
        put(px, w, h, x, y, c)

    # 4. Corner Posts + Hanging Kettle Sign (left) + Glowing Amber Lantern (right)
    for y in range(12, 28):
        put(px, w, h, 4, y, k)
        put(px, w, h, 5, y, wd4 if y > 14 else wd1)
        put(px, w, h, 6, y, wd2 if y > 14 else wd0)
        put(px, w, h, 41, y, wd3 if y > 14 else wd1)
        put(px, w, h, 42, y, brs1 if 14 <= y <= 18 else (wd1 if y > 14 else wd0))
        put(px, w, h, 43, y, k)

    hline(px, w, h, 1, 3, 13, o)
    put(px, w, h, 2, 14, st2)
    hline(px, w, h, 1, 3, 15, st3)
    hline(px, w, h, 1, 3, 16, st1)
    put(px, w, h, 2, 17, o)

    hline(px, w, h, 44, 46, 13, o)
    put(px, w, h, 45, 14, st1)
    for ly in (15, 16):
        put(px, w, h, 44, ly, brs1)
        put(px, w, h, 45, ly, brs2)
        put(px, w, h, 46, ly, brs1)
    hline(px, w, h, 44, 46, 17, brs0)
    put(px, w, h, 45, 18, o)

    # 5. Deep 3/4 Display Countertop (x=5..42, y=17..22)
    hline(px, w, h, 5, 42, 17, k)
    for y in range(18, 23):
        put(px, w, h, 4, y, k)
        put(px, w, h, 43, y, k)
        for x in range(5, 43):
            c = wd4 if (y < 21 and x < 34) else wd3
            if y == 20:
                c = wd2
            put(px, w, h, x, y, c)

    # Merchandise Zone A (left, x=6..17): Terracotta pitcher + stacked ceramic bowls
    put(px, w, h, 8, 15, cly2)
    hline(px, w, h, 7, 9, 16, cly1)
    for py in range(17, 21):
        put(px, w, h, 7, py, cly2)
        put(px, w, h, 8, py, cly1)
        put(px, w, h, 9, py, cly0)
    hline(px, w, h, 11, 14, 18, crm2)
    put(px, w, h, 12, 19, crm0)
    put(px, w, h, 13, 19, crm0)
    hline(px, w, h, 11, 14, 20, crm1)
    hline(px, w, h, 14, 17, 19, cly2)
    hline(px, w, h, 14, 17, 21, cly1)

    # Merchandise Zone B (center, x=19..28): Cast-iron lidded cauldron + brass kettle
    hline(px, w, h, 20, 23, 16, st3)
    put(px, w, h, 21, 15, brs2)
    hline(px, w, h, 19, 24, 17, st2)
    for iy in range(18, 21):
        put(px, w, h, 19, iy, st2)
        hline(px, w, h, 20, 22, iy, st1)
        put(px, w, h, 23, iy, st0)
        put(px, w, h, 24, iy, o)
    hline(px, w, h, 20, 23, 21, o)
    put(px, w, h, 26, 17, brs2)
    hline(px, w, h, 25, 27, 18, brs1)
    hline(px, w, h, 25, 27, 19, brs0)
    put(px, w, h, 28, 19, st3)
    put(px, w, h, 28, 20, wd1)

    # Merchandise Zone C (right, x=30..40): Stacked & folded 3/4 bolts of dyed Nordic cloth!
    # Bottom left bolt (blue wool, x=30..35, y=18..21) + Bottom right bolt (gold linen, x=36..40, y=18..21)
    # Top stacked bolt (crimson wool, x=32..38, y=15..18) with white paper belly-band!
    # Blue bolt (x=30..35, y=18..21)
    hline(px, w, h, 30, 35, 18, bl3)
    hline(px, w, h, 30, 35, 19, bl2)
    put(px, w, h, 33, 18, crm2)
    put(px, w, h, 33, 19, crm1)
    hline(px, w, h, 30, 35, 20, bl1)
    put(px, w, h, 30, 20, crm2)  # spiral rolled end
    put(px, w, h, 31, 20, bl3)
    hline(px, w, h, 30, 35, 21, o)

    # Gold/ochre bolt (x=36..40, y=18..21)
    hline(px, w, h, 36, 40, 18, yl3)
    hline(px, w, h, 36, 40, 19, yl2)
    hline(px, w, h, 36, 40, 20, yl1)
    put(px, w, h, 36, 20, crm2)  # spiral rolled end
    put(px, w, h, 37, 20, yl3)
    hline(px, w, h, 36, 40, 21, k)

    # Top stacked crimson bolt (x=32..38, y=15..17)
    hline(px, w, h, 32, 38, 15, k)
    hline(px, w, h, 32, 38, 16, rd3)
    hline(px, w, h, 32, 38, 17, rd2)
    put(px, w, h, 35, 16, crm2)  # merchant wrap band
    put(px, w, h, 35, 17, crm1)
    put(px, w, h, 32, 17, crm2)  # spiral rolled end

    # 6. Carved Nordic Diamond-Relief Front Counter Apron (y=23..29)
    hline(px, w, h, 4, 43, 23, wd5)
    put(px, w, h, 4, 23, k)
    put(px, w, h, 43, 23, k)
    hline(px, w, h, 5, 42, 24, wd0)
    for y in range(25, 29):
        put(px, w, h, 4, y, k)
        put(px, w, h, 43, y, k)
        for x in range(5, 43):
            if x in (5, 17, 30, 42):
                c = wd3 if x < 35 else wd2
            elif y == 25:
                c = wd1
            elif y == 28:
                c = wd4 if x < 35 else wd3
            else:
                c = wd2
            put(px, w, h, x, y, c)
    for dx in (11, 23, 36):
        put(px, w, h, dx, 25, brs1)
        put(px, w, h, dx - 1, 26, brs1)
        put(px, w, h, dx, 26, brs2)
        put(px, w, h, dx + 1, 26, brs0)
        put(px, w, h, dx, 27, brs0)
    hline(px, w, h, 4, 43, 29, k)

    # 7. Side Props: Woven wicker basket left (x=1..4) + copper-banded wooden keg right (x=43..46)
    for x in range(1, 4):
        put(px, w, h, x, 23, R["straw"][5])
        for y in range(24, 29):
            put(px, w, h, x, y, R["straw"][4] if (x + y) % 2 == 0 else R["straw"][2])
        put(px, w, h, x, 29, k)
    vline(px, w, h, 0, 24, 28, k)

    hline(px, w, h, 44, 45, 22, k)
    put(px, w, h, 44, 23, sn_b)
    put(px, w, h, 45, 23, wd4)
    put(px, w, h, 46, 23, k)
    for y in range(24, 29):
        put(px, w, h, 47, y, k)
        if y in (25, 27):
            put(px, w, h, 44, y, brs1)
            put(px, w, h, 45, y, brs0)
            put(px, w, h, 46, y, k)
        else:
            put(px, w, h, 44, y, wd4)
            put(px, w, h, 45, y, wd2)
            put(px, w, h, 46, y, wd1)
    hline(px, w, h, 44, 46, 29, k)

    return img


# ---------------------------------------------------------------------------
# 7. sn-stool (16x16) — 그루터기 걸상(나이테 윗면)
# Indoor debarked spruce log stool: crisp 6px elliptical cut-wood top showing
# concentric pale sapwood & warm amber heartwood rings, smooth chamfered log
# body with riveted iron hoop, and sturdy carved arch-cut feet on shadow.
# ---------------------------------------------------------------------------
def make_stool(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d wood outline
        "o": R["kuro"][1],       # #162132 iron outline
        "d": R["cha"][1],        # #3d1f30 deep wood shadow
        "w": R["cha"][2],        # #5a2e33 dark wood
        "m": R["cha"][3],        # #77423a mid-dark wood / pith
        "W": R["cha"][4],        # #95593f mid spruce
        "l": R["cha"][5],        # #b47a4c lit spruce / ring
        "h": R["cha"][6],        # #d0a068 bright ring bevel
        "Y": R["yellow"][3],     # #c0b088 sapwood mid
        "F": R["yellow"][4],     # #dbd2a8 sapwood bright
        "E": R["yellow"][5],     # #edecce sunlit rim highlight
        "i": R["steel"][1],      # #263343 iron band dark
        "I": R["steel"][3],      # #5c6a7a iron band mid
        "M": R["steel"][5],      # #a1aebe iron rivet glint
        "s": R["ink"][1],        # #1a273b indoor cast shadow
    }
    rows = [
        "................",
        "....kkkkkkkk....",
        "...kEEFFFFYYk...",
        "..kEFhllllYFYk..",
        "..kEFlhmmWlFYk..",
        "..kEFhllllYFYk..",
        "...kFFYYYYFFk...",
        "...kwllllllwk...",
        "...klhWWWWmdk...",
        "...oMIIIIiiio...",
        "...klhWlWWmdk...",
        "...klWWlWWmdk...",
        "...klWksskwdk...",
        "...klWksskwdks..",
        "....kksssskkss..",
        ".....ssssssss...",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 8. sn-stump (16x16) — 눈 덮인 그루터기
# Outdoor gnarled evergreen stump: wide root-flared base anchored in snowdrifts,
# rugged deeply fissured dark bark, and a thick puffy snow cushion blanketing
# upper-left of the elliptical top while exposing curved golden cut-wood rings.
# ---------------------------------------------------------------------------
def make_stump(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d deep bark outline
        "x": R["darkwood"][2],   # #2d2128 bark fissure dark
        "b": R["wood"][2],       # #403239 rough bark mid-dark
        "B": R["wood"][4],       # #6d5a5a lit bark ridge
        "w": R["cha"][2],        # #5a2e33 warm bark undertone
        "W": R["cha"][4],        # #95593f exposed cut heartwood
        "l": R["cha"][5],        # #b47a4c cut wood ring
        "F": R["yellow"][4],     # #dbd2a8 pale sapwood edge
        "c": R["coolwhite"][1],  # #798b9f deep snow shade
        "n": R["coolwhite"][2],  # #9daec1 snow shadow rim
        "N": R["white"][4],      # #d8e3f0 snow mid
        "P": R["white"][5],      # #e6f0fc snow bright mid
        "S": R["white"][6],      # #f7fbff sunlit snow peak
        "s": R["ink"][1],        # #1a273b cast ground shadow
    }
    rows = [
        "................",
        "....kkkkkk......",
        "...kSSSSPPkkk...",
        "..kSSSSPPNFllk..",
        "..kSSPPNNnlWFk..",
        "..kSPNNnccllFk..",
        "..knnnkBxwwkkk..",
        "...kBbxBxbwxxk..",
        "...kBbxBxbwxxk..",
        "..kkBbxBxbwxxkk.",
        ".kSNBbxBxbwxxNnk",
        ".kSSnbbBxbwxxSNk",
        "kSSnnBbkBbwxxnnk",
        "knnkkksskkskkkss",
        ".ssssss.sssssss.",
        "................",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 9. sn-tent (32x48) — 원뿔 가죽 천막(장대 끝 + 연기 구멍)
# Sámi/Nordic conical reindeer-hide lavvu tent: clean fanning lodgepole crown
# & curling smoke wisps rising from an elliptical 3/4 smoke vent collar,
# stitched multi-pelt conical hide panels with upper-left snow patches, curved
# red-ochre Nordic tribal band, tied-back fur door flap revealing warm hearth
# glow, and a curved 3D snow-banked circular base skirt.
# ---------------------------------------------------------------------------
def make_tent(R: dict) -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k = R["darkwood"][1]      # #1e161d outline
    cav = R["darkwood"][0]    # #120d14 deep vent hole
    sh = R["ink"][1]          # #1a273b cast shadow

    pl_d, pl_m, pl_l, pl_h = R["cha"][2], R["cha"][4], R["yellow"][3], R["yellow"][5]
    hd0, hd1, hd2, hd3, hd4, hd5 = (
        R["wood"][1], R["soil"][1], R["earth"][1], R["earth"][3], R["earth"][5], R["straw"][4]
    )
    seam = R["darkwood"][2]
    rd0, rd1, rd2, rd3 = R["maple"][1], R["red"][2], R["red"][3], R["red"][4]
    gl0, gl1, gl2, gl3 = R["red"][1], R["orange"][2], R["orange"][4], R["yellow"][5]
    fur0, fur1, fur2 = R["cedar"][2], R["straw"][3], R["straw"][5]
    sn_d, sn_s, sn_m, sn_b = R["coolwhite"][1], R["coolwhite"][2], R["white"][4], R["white"][6]
    smk0, smk1 = R["coolwhite"][3], R["white"][5]

    # 1. Curved grounded shadow following circular conical footprint (y=42..47)
    for x in range(2, 31):
        nx = (x - 16.0) / 14.0
        base_y = int(round(41.5 + 3.0 * max(0.0, 1.0 - nx * nx)))
        for sy in range(base_y, min(h, base_y + 3)):
            put(px, w, h, x, sy, sh)

    # 2. Clean 5-pole spruce lodgepole crown & rising smoke wisps (y=1..8)
    poles = [
        [(11, 2), (12, 3), (13, 4), (14, 5), (15, 6), (15, 7)],
        [(13, 1), (14, 2), (14, 3), (15, 4), (15, 5), (15, 6)],
        [(16, 1), (16, 2), (16, 3), (16, 4), (16, 5), (16, 6)],
        [(19, 1), (18, 2), (18, 3), (17, 4), (17, 5), (17, 6)],
        [(20, 2), (19, 3), (18, 4), (18, 5), (17, 6), (17, 7)],
    ]
    for idx, pts in enumerate(poles):
        for px_x, px_y in pts:
            c = pl_h if idx < 2 else (pl_l if idx == 2 else pl_m)
            put(px, w, h, px_x, px_y, c)
    # Soft smoke wisps above vent
    for sx, sy, sc in [(15, 0, smk0), (14, 1, smk1), (15, 2, smk1), (17, 1, smk0), (17, 3, smk1)]:
        put(px, w, h, sx, sy, sc)

    # 3. Conical Hide Body (y=8..44) with curved circular base hem!
    for y in range(8, 45):
        t = min(1.0, (y - 8) / 33.0)
        half_w = 3.6 + t * 10.4
        cx = 15.5
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))

        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(half_w, 1.0)
            # Circular 3/4 base curve: sides terminate at y~41, center front curves down to y=44!
            hem_y = int(round(41.0 + 3.0 * max(0.0, 1.0 - nx * nx)))
            if y > hem_y:
                continue
            if x in (x0, x1) or y == hem_y:
                put(px, w, h, x, y, k)
                continue

            curve_y = y - int(round(2.5 * (1.0 - nx * nx)))

            # Elliptical 3/4 smoke hole & soot-stained hide collar (y=8..12)
            if y <= 11 and abs(x - cx) <= (2.5 if y in (9, 10) else 1.8):
                put(px, w, h, x, y, cav if y in (9, 10) else hd0)
                continue
            if y <= 13:
                c = hd1 if nx > 0.2 else (hd2 if nx > -0.3 else hd3)
                put(px, w, h, x, y, c)
                continue

            # Snow-banked skirt along bottom 3px above curved hem_y!
            if y >= hem_y - 3 and not (12 <= x <= 19):
                dy_hem = hem_y - y
                if dy_hem == 3:
                    c = sn_b if nx < 0.25 else sn_m
                elif dy_hem == 2:
                    c = sn_b if nx < -0.1 else sn_m
                else:
                    c = sn_s if nx < 0.2 else sn_d
                put(px, w, h, x, y, c)
                continue

            # Curved Nordic red-ochre geometric band around lower cone (curve_y in 30..34)
            if 30 <= curve_y <= 34:
                if curve_y in (30, 34):
                    c = seam if nx > 0.4 else pl_l
                elif curve_y == 32:
                    zig = (x + curve_y) % 4 == 0
                    c = (pl_h if nx < 0.2 else pl_l) if zig else (rd3 if nx < -0.2 else (rd2 if nx < 0.35 else rd0))
                else:
                    c = rd3 if nx < -0.25 else (rd2 if nx < 0.3 else rd1 if nx < 0.65 else rd0)
                put(px, w, h, x, y, c)
                continue

            # Horizontal hide panel tier seam at curve_y == 21
            if curve_y == 21:
                c = pl_l if (x % 3 == 0 and nx < 0.4) else seam
                put(px, w, h, x, y, c)
                continue

            # Radial diagonal rib seams radiating from apex
            rib1 = int(round(cx - half_w * 0.48))
            rib2 = int(round(cx + half_w * 0.45))
            if x in (rib1, rib2):
                c = pl_h if (y % 4 == 0 and x == rib1) else seam
                put(px, w, h, x, y, c)
                continue

            patch_alt = (1 if curve_y < 21 else 0) ^ (1 if x > rib1 else 0)
            if nx < -0.45:
                c = hd5 if (y < 26 and not patch_alt) else hd4
            elif nx < -0.05:
                c = hd4 if patch_alt else hd3
            elif nx < 0.35:
                c = hd3 if patch_alt else hd2
            elif nx < 0.68:
                c = hd1
            else:
                c = hd0
            put(px, w, h, x, y, c)

    # Clinging snow patches on upper-left hide slope
    for sx, sy, sc in [
        (11, 12, sn_b), (12, 12, sn_m), (10, 13, sn_b), (11, 13, sn_m), (10, 14, sn_s),
        (8, 18, sn_b), (9, 18, sn_b), (8, 19, sn_b), (9, 19, sn_m), (10, 19, sn_s),
        (7, 20, sn_m), (8, 20, sn_s),
        (6, 26, sn_b), (7, 26, sn_m), (5, 27, sn_b), (6, 27, sn_b), (7, 27, sn_s),
        (5, 28, sn_m), (6, 28, sn_s),
    ]:
        put(px, w, h, sx, sy, sc)

    # 4. South Entrance Flap (x=10..21, y=25..44): tied-back fur flap & warm hearth glow
    for y in range(25, 44):
        t_door = (y - 25) / 18.0
        half_d = int(round(0.8 + t_door * 3.1))
        dx0 = int(round(15.5 - half_d))
        dx1 = int(round(16.0 + half_d))

        put(px, w, h, dx0 - 2, y, k)
        put(px, w, h, dx0 - 1, y, fur2 if y % 2 == 0 else fur1)
        put(px, w, h, dx0, y, fur1 if y % 2 == 0 else fur0)
        put(px, w, h, dx1, y, seam)
        put(px, w, h, dx1 + 1, y, hd2 if y < 41 else sn_s)

        for x in range(dx0 + 1, dx1):
            if y < 32:
                c = cav
            elif y < 36:
                c = gl0
            elif y < 39:
                c = gl1 if abs(x - 16) <= 1 else gl0
            elif y < 42:
                c = gl2 if abs(x - 16) <= 1 else gl1
            else:
                c = gl3 if x == 16 else (fur2 if x < 16 else fur1)
            put(px, w, h, x, y, c)
    hline(px, w, h, 12, 19, 44, k)
    put(px, w, h, 10, 33, rd3)
    put(px, w, h, 11, 33, pl_h)

    # Angled wooden guy-pegs at outer edges (x=1 and x=30)
    for px_x, c_stake in [(1, pl_l), (30, pl_m)]:
        put(px, w, h, px_x, 38, k)
        put(px, w, h, px_x, 39, c_stake)
        put(px, w, h, px_x, 40, pl_d)
        put(px, w, h, px_x, 41, k)

    return img


# ---------------------------------------------------------------------------
# 10. sn-trough (32x16) — 언 여물통(위에서 들여다본 얼음 물)
# Heavy hollowed-spruce livestock watering trough in crisp 3/4 view: wide 7px
# top plane framing a recessed frozen glacier-blue ice sheet with clean crystal
# fracture veins, snow drift & dripping icicles on the upper-left rim, 2px wide
# riveted forged-iron binding straps, and notched cross-timber cradle feet.
# ---------------------------------------------------------------------------
def make_trough(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d wood outline
        "o": R["kuro"][1],       # #162132 iron outline
        "d": R["cha"][1],        # #3d1f30 deep wood shadow
        "w": R["cha"][2],        # #5a2e33 dark wood
        "m": R["cha"][3],        # #77423a mid-dark wood
        "W": R["cha"][4],        # #95593f mid spruce
        "l": R["cha"][5],        # #b47a4c lit spruce rim
        "h": R["cha"][6],        # #d0a068 bright front lip
        "g": R["glass"][2],      # #224868 recessed inner-wall ice shadow
        "c": R["glass"][3],      # #346a86 deep glacier ice
        "C": R["glass"][4],      # #5490a8 mid glacier ice
        "I": R["glass"][5],      # #86b8c8 bright ice
        "G": R["glass"][6],      # #c4e0e4 ice specular sheen
        "a": R["steel"][1],      # #263343 iron strap dark
        "A": R["steel"][3],      # #5c6a7a iron strap mid
        "M": R["steel"][5],      # #a1aebe iron rivet highlight
        "n": R["coolwhite"][2],  # #9daec1 snow shadow
        "N": R["white"][4],      # #d8e3f0 snow mid
        "S": R["white"][6],      # #f7fbff snow / frost crack bright
        "s": R["ink"][1],        # #1a273b cast ground shadow
    }
    rows = [
        "................................",
        "...kkkkSSSNNkkkkkkkkkkkkkkkkk...",
        "..kSSSSSSNnnlllllllllllllllWWk..",
        "..kSSNNnnlwggggggggggggggcggWk..",
        "..kNnllggggcCIISGCCCCCIISGCCwk..",
        "..kllWgcCCISGIIICCCISGIICCCcwk..",
        "..kllWcCISCCCCIIGSGCCCCIIGCcwk..",
        "..khhhhSShoMllllllllllMohllhwk..",
        "..kwmWWISWoMAWWWWWWWWMAoWWWWdk..",
        "..kwwWWGWWoAaWWWWWWWWaAoWWWWdk..",
        "..kddmmmmmoMamooommmmoMamdddk...",
        "...kokkkmmkookkkkkkkkkookmkk....",
        "..kSNlWWdkssssssssssssssklWdk...",
        ".kSSnkwmdksssssssssssssskwmdSNk.",
        "..nnsskkksssssssssssssssskkknnss",
        ".......ssssssssssssssssssssss...",
    ]
    return render_grid(rows, L)


GENERATORS = [
    ("sn-ski-rack", 16, 32, make_ski_rack),
    ("sn-sled", 32, 16, make_sled),
    ("sn-sled-wood", 32, 16, make_sled_wood),
    ("sn-stall-fish", 48, 32, make_stall_fish),
    ("sn-stall-fur", 48, 32, make_stall_fur),
    ("sn-stall-wares", 48, 32, make_stall_wares),
    ("sn-stool", 16, 16, make_stool),
    ("sn-stump", 16, 16, make_stump),
    ("sn-tent", 32, 48, make_tent),
    ("sn-trough", 32, 16, make_trough),
]


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, exp_w, exp_h, fn in GENERATORS:
        img = fn(ramps)
        if img.size != (exp_w, exp_h):
            raise AssertionError(f"{item_id}: expected {(exp_w, exp_h)}, got {img.size}")
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
