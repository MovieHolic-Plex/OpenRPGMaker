#!/usr/bin/env python3
"""Bespoke 1-Pass Gold-Standard Pixel Generator for pirate_isles-b04 (10 items).

Every item is individually hand-authored with custom pixel maps / bespoke pixel
routines — zero generic box templates, strict pirate-isles.json locked palette,
binary alpha (0 or 255), and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
BATCH_JSON = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def render_grid(
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
    w: int,
    h: int,
) -> Image.Image:
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} width {len(row)} != {w}: {row!r}"
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            assert ch in cmap, f"Unmapped char {ch!r} at ({x}, {y})"
            px[x, y] = cmap[ch]
    return img


# ---------------------------------------------------------------------------
# 1. pi-coconuts (16x16) — Plump cluster of 3 fallen coconuts + 1 cracked white-meat half
# ---------------------------------------------------------------------------
def make_pi_coconuts(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["darkwood"][0],  # grounded contact shadow
        "o": R["wood"][0],      # dark husk outline & 3 coconut eyes
        "d": R["cha"][1],       # deep brown husk shadow
        "b": R["cha"][3],       # rich brown fibrous shell
        "m": R["cha"][4],       # mid warm brown shell
        "l": R["cha"][5],       # sunlit brown husk
        "h": R["cha"][6],       # bright husk highlight
        "y": R["yellow"][4],    # dry golden calyx / husk fiber tuft
        "g": R["midori"][1],    # deep green husk outline/shadow
        "n": R["midori"][3],    # dark green young coconut
        "G": R["midori"][4],    # mid green-gold coconut
        "Y": R["midori"][5],    # sunlit young coconut
        "Z": R["midori"][6],    # bright specular on green coconut
        "c": R["cream"][2],     # inner cavity shadow of cracked half
        "w": R["cream"][4],     # shaded coconut meat
        "W": R["cream"][6],     # bright white coconut flesh
    }
    rows = [
        "................",
        "....ggy.........",
        "..ggZYYGg.......",
        ".gZZYYGGngoo....",
        ".gYYGGGnblhhmo..",
        ".gnGGGnghlhlmbo.",
        "..goooomomlmbdo.",
        ".olhhmlbdobmbdo.",
        ".ohllmmbdoooWWo.",
        ".omlmbobdWWwcwWo",
        ".obmbdddoWwcwWdo",
        "..oddddsodwwwdos",
        "...ssss..odddoss",
        "..........ssss..",
        "................",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 2. pi-coral (16x16) — Pink staghorn & 3/4 orange pipe/tubular coral heads in foamy water
# ---------------------------------------------------------------------------
def make_pi_coral(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "0": R["teal"][0],      # deep water contact rim
        "1": R["teal"][1],      # shallow water dark teal
        "2": R["teal"][3],      # turquoise reef water
        "3": R["glass"][5],     # aqua shimmer
        "f": R["glass"][6],     # soft seafoam
        "F": R["white"][6],     # bright white seafoam crest
        "p": R["red"][0],       # dark coral outline
        "P": R["red"][2],       # shaded crimson coral
        "k": R["red"][3],       # vibrant coral pink midtone
        "K": R["pink"][4],      # sunlit pink branch
        "H": R["pink"][5],      # bright pink branch tip
        "r": R["orange"][0],    # dark tube mouth / crevice
        "o": R["orange"][2],    # shaded orange tube wall
        "O": R["orange"][3],    # vibrant orange coral
        "a": R["orange"][4],    # sunlit golden-orange tube
        "A": R["orange"][5],    # bright 3/4 tube polyp rim
    }
    rows = [
        "................",
        "....Hp...Hp.....",
        "...HKk..HKkp....",
        "..HpKkp.KkPp....",
        "..HKkKkpKP.ArA..",
        "..pKkKKkPp.aOa..",
        "...pPkKkP.ArAoAr",
        "...HpKkPp.aOaAaO",
        "...pKkKPpArAoOoO",
        "..2fPKkPpaOaoOor",
        ".1fFpPKPpoOooOr2",
        ".02FFfpPprroorFf",
        "..012fFFffFFfF31",
        "...0123ff33ff210",
        ".....001222110..",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 3. pi-coral-purple (16x16) — Scalloped purple sea-fan & turquoise brain coral in shallow water
# ---------------------------------------------------------------------------
def make_pi_coral_purple(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "0": R["teal"][0],      # deep reef base
        "1": R["teal"][1],      # dark teal water / brain coral groove
        "2": R["teal"][2],      # shaded teal brain groove
        "3": R["teal"][3],      # mid turquoise brain coral
        "4": R["teal"][4],      # lit seafoam-teal brain ridge
        "5": R["teal"][5],      # bright brain coral dome ridge
        "w": R["glass"][5],     # water ripple
        "f": R["glass"][6],     # soft seafoam
        "F": R["white"][6],     # bright foam sparkle
        "v": R["rooftile"][0],  # dark violet stalk/outline
        "V": R["rooftile"][1],  # deep plum fan branch
        "m": R["pink"][1],      # rich magenta-purple fan mesh
        "M": R["pink"][2],      # orchid fan highlight
        "u": R["navy"][2],      # deep indigo shade
        "U": R["navy"][4],      # periwinkle fan rib
        "L": R["navy"][5],      # lavender fan tip
    }
    rows = [
        "................",
        ".....LL..ML.....",
        "...LLUMvULmLv...",
        "..LUM.UMvMmUMv..",
        ".LUMmUMmVMv.Umv.",
        ".vMm.mVmVmvMuv..",
        "..vVmVMvVmuv453.",
        "...vVmVVmv145242",
        "....vvVvv1524513",
        "...2fvvv14251423",
        "..1fFvVv15142512",
        ".02FFfvv12451421",
        ".012fFFfF12332f2",
        "..0012wffFFfFw10",
        ".....0012www210.",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 4. pi-crab (16x16) — Small red beach crab seen from 3/4 above, claws raised open
# ---------------------------------------------------------------------------
def make_pi_crab(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["cha"][0],       # sand contact shadow
        "k": R["ink"][0],       # glossy dark eye stalk
        "w": R["white"][6],     # tiny specular eye glint
        "d": R["red"][0],       # dark crimson outline
        "r": R["red"][1],       # deep red joint/underside
        "R": R["red"][2],       # shaded red leg & shell back
        "c": R["red"][3],       # vibrant red midtone
        "o": R["aka"][4],       # scarlet-orange carapace
        "O": R["orange"][3],    # bright orange-red shell & claw
        "H": R["orange"][4],    # sunlit carapace highlight
        "C": R["orange"][5],    # cream-gold pincer tip
    }
    rows = [
        "................",
        "..CH.......HC...",
        ".CHOd.....dOHC..",
        ".HOd.C...C.dOH..",
        ".OcdOd...dOdcO..",
        "..dRdwd.dwdRd...",
        "...drkOOOkrd....",
        ".dOdoHHHHHcdOd..",
        "dOddoOOoOOcddOd.",
        "s.dRdocccRRdRds.",
        ".dOddrRRRrdddOd.",
        ".s.dR.ddd.Rd..s.",
        "...s.......s....",
        "................",
        "................",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 5. pi-crate (16x16) — 3/4 Wooden cargo crate with 5px planked top, iron corners & bold cross-brace
# ---------------------------------------------------------------------------
def make_pi_crate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["darkwood"][0],  # grounded contact shadow
        "o": R["wood"][0],      # dark timber outline
        "d": R["cha"][1],       # deep recess / under-eave shadow
        "w": R["cha"][2],       # dark recessed plank seam
        "m": R["cha"][3],       # mid-dark recessed horizontal wood slat
        "c": R["cha"][4],       # warm frame timber
        "l": R["cha"][5],       # sunlit top plank & diagonal brace
        "h": R["cha"][6],       # bright front top rim & brace highlight
        "H": R["cha"][7],       # crisp upper-left corner gleam
        "i": R["steel"][1],     # dark forged iron corner bracket
        "I": R["steel"][3],     # mid iron bracket / nail head
        "M": R["steel"][5],     # iron rivet highlight
    }
    rows = [
        "................",
        "..iIooooooooIi..",
        ".iMHHHHHHHHhlMi.",
        ".oHllllccllllco.",
        ".occccccccccmmo.",
        ".olllllllccclco.",
        ".iIhhhhhhhhhcIi.",
        ".oddddddddddddo.",
        ".ohcIhlmmmmmlco.",
        ".oclwlhlmmmmcmo.",
        ".ocmmwlhlmmmcco.",
        ".ocwwwmhlmmwcmo.",
        ".ocmmmmwhlhIcmo.",
        ".iIccccccccccIi.",
        "..oooooooooooos.",
        "...ssssssssssss.",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 6. pi-cutlass-rack (16x16) — Two curved pirate cutlasses with brass D-guards on mahogany shield
# ---------------------------------------------------------------------------
def make_pi_cutlass_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["darkwood"][0],  # wall drop shadow
        "o": R["wood"][0],      # plaque & hilt dark outline
        "p": R["wood"][1],      # mahogany plaque deep shade
        "P": R["wood"][2],      # rich mahogany plaque face
        "w": R["wood"][3],      # warm mahogany wood highlight
        "t": R["cha"][4],       # 3/4 plaque top rim bevel
        "T": R["cha"][5],       # sunlit plaque top rim
        "k": R["steel"][0],     # dark blade spine outline
        "d": R["steel"][2],     # shaded steel blade
        "m": R["steel"][4],     # mid steel fuller
        "b": R["steel"][5],     # bright steel blade
        "B": R["coolwhite"][5], # razor edge gleam
        "g": R["orange"][1],    # dark brass guard shadow
        "G": R["orange"][3],    # mid brass D-guard
        "Y": R["orange"][4],    # bright gold knuckle-bow
        "Z": R["rooftile"][6],  # specular brass highlight
    }
    rows = [
        "................",
        "..kB........Bk..",
        ".kBboootTtooobk.",
        ".kBbowwPPPpwBbk.",
        "..kBbwPPwPPBbk..",
        "..opBbkPPPBbko..",
        "..opwBbkPBbkPos.",
        "..opPPBbbBkPPos.",
        "..opPBbkBbbPPos.",
        "..ggBbkPPkBbggs.",
        ".gZYGkoPPPkoYZg.",
        ".gGYgGoPPPoGgYG.",
        ".gGZg..ooo..gZG.",
        "..gg...sss...gg.",
        "................",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 7. pi-dartboard (16x16) — Round tavern dartboard (red/cream wedges, bullseye, 2 feathered darts)
# ---------------------------------------------------------------------------
def make_pi_dartboard(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["darkwood"][0],  # wall drop shadow
        "o": R["wood"][0],      # outer dark wood frame outline
        "w": R["wood"][2],      # dark oak frame ring
        "t": R["cha"][4],       # 3/4 top rim bevel
        "T": R["cha"][5],       # sunlit top rim highlight
        "g": R["foliage"][2],   # tavern green bull-ring divider
        "r": R["red"][1],       # shaded crimson wedge
        "R": R["red"][3],       # bright crimson wedge & bullseye
        "c": R["cream"][3],     # shaded cream wedge
        "C": R["cream"][5],     # bright cream wedge
        "B": R["orange"][5],    # golden center bullseye
        "n": R["coolwhite"][5], # bright steel dart shaft
        "k": R["ink"][0],       # dart cast shadow on board
        "a": R["teal"][3],      # cyan dart flight shade
        "A": R["teal"][5],      # bright cyan dart flight
        "y": R["orange"][3],    # gold dart flight shade
        "Y": R["rooftile"][6],  # bright yellow-gold dart flight
    }
    rows = [
        "................",
        "....ootTTtoo....",
        "...owtCRRCtwo...",
        "..owCCrRRrCAao..",
        ".owCCCrRRrnAAa..",
        ".owrrCcRRnkaAos.",
        ".owRRRgRRgRRRws.",
        ".owRRRgBRnRRRws.",
        ".owcccgRRgknYYy.",
        ".owCCcrRRrCCyYys",
        ".owCCrRRRRrCCws.",
        "..owCrRRRRrCwos.",
        "...owcCRRCcwos..",
        "....oowwwwoos...",
        "......ssssss....",
        "................",
    ]
    return render_grid(rows, cmap, 16, 16)


# ---------------------------------------------------------------------------
# 8. pi-driftwood (32x16) — Gnarled sun-bleached driftwood tree trunk with 3/4 cut ring end,
#                           upward branch stub, split barkless grain & coastal moss
# ---------------------------------------------------------------------------
def make_pi_driftwood(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cmap = {
        "s": R["darkwood"][0],  # sand contact shadow
        "o": R["wood"][0],      # dark timber outline & deep crack
        "h": R["darkwood"][2],  # dark heartwood center ring / split crevice
        "c": R["cha"][3],       # warm inner growth ring
        "r": R["cha"][5],       # pale outer growth ring
        "d": R["wood"][2],      # damp shaded log underside
        "w": R["cedar"][2],     # weathered grain furrow
        "m": R["straw"][2],     # gray-tan weathered wood mid-dark
        "l": R["straw"][3],     # bleached driftwood midtone
        "L": R["straw"][4],     # sunlit bleached driftwood
        "B": R["cream"][5],     # bone-white sun-bleached top ridge
        "g": R["moss"][1],      # dark damp sea-moss
        "G": R["moss"][3],      # coastal sea-moss cluster
        "M": R["moss"][4],      # sunlit sea-moss speck
    }
    rows = [
        "................................",
        "....................oo..........",
        "...................oBBo.........",
        "..................oBLmo.........",
        "...oooo..........oBLmmo.........",
        "..orBBBLoooooooooBLLmoo.........",
        ".orcLLBBBLLLLBBBBBLLllBoooo.....",
        ".ohcrLLLLwwwllllLLLmmmmLLBBoo...",
        ".ohcrlllmmmmmwwllLLwdddoohLBo...",
        "..ocrmmwwddddwwmmmwwddoo..ooo...",
        "...ooddddooooddmmmgMGddoBBo.....",
        "....ssssloBBoooddwgGGgdddoos....",
        "........oBLmdossssooggdoosss....",
        ".........ooodss....ssssss.......",
        "..........ssss..................",
        "................................",
    ]
    return render_grid(rows, cmap, 32, 16)


# ---------------------------------------------------------------------------
# 9. pi-crates (32x32) — Stack of 3 bespoke harbor cargo crates + coiled hemp rope
# ---------------------------------------------------------------------------
def make_pi_crates(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                put(xx, yy, col)

    SHAD = R["darkwood"][0]
    OUT = R["wood"][0]

    # Grounded staggered contact shadows
    rect(2, 28, 15, 29, SHAD)
    rect(15, 30, 30, 31, SHAD)
    put(16, 29, SHAD)
    put(30, 29, SHAD)

    # --- A. LOWER-LEFT CRATE (x=1..15, y=13..28) — Aged warm rum-teak crate ---
    t_dark = R["wood"][1]
    t_mid = R["wood"][3]
    t_lit = R["wood"][5]
    t_hi = R["cedar"][4]
    rect(1, 13, 15, 28, OUT)
    # 5px 3/4 top plane (y=14..18), right side shadowed by upper crate (x>=7)
    for yy in range(14, 19):
        for xx in range(2, 15):
            in_shad = xx >= 7
            if yy == 14:
                c = t_mid if in_shad else t_hi
            elif yy == 16:
                c = t_dark if in_shad else R["wood"][3]  # subtle plank seam
            elif yy == 18:
                c = t_mid if in_shad else t_hi  # crisp 1px front lip
            else:
                c = R["wood"][2] if in_shad else t_lit
            put(xx, yy, c)
    # Under-lip shadow (y=19)
    rect(2, 19, 14, 19, t_dark)
    # Front face (y=20..27): vertical recessed slats + frame stiles + red rum diamond stencil
    rect(2, 20, 3, 27, t_lit)           # left stile
    rect(13, 20, 14, 27, t_mid)         # right stile
    rect(2, 27, 14, 27, t_mid)          # bottom rail
    for xx in range(4, 13):
        col = R["wood"][2] if xx in (6, 9) else t_mid
        for yy in range(20, 27):
            put(xx, yy, col)
    # Diagonal cleat & painted red rum diamond stencil
    for i in range(6):
        put(4 + i, 21 + i, R["wood"][4])
        put(5 + i, 21 + i, t_lit)
    put(9, 22, R["red"][3])
    put(8, 23, R["red"][3])
    put(9, 23, R["cream"][5])
    put(10, 23, R["red"][2])
    put(9, 24, R["red"][2])
    # Forged iron corner brackets
    for bx, by in [(1, 13), (2, 13), (1, 14), (1, 18), (2, 18), (1, 27), (2, 27)]:
        put(bx, by, R["steel"][2])
    put(2, 14, R["steel"][4])
    put(2, 18, R["steel"][4])
    put(2, 27, R["steel"][3])

    # --- B. LOWER-RIGHT CRATE (x=15..29, y=15..30) — Warm ochre pine X-braced crate ---
    p_sh = R["cha"][1]
    p_dk = R["cha"][2]
    p_md = R["cha"][4]
    p_lt = R["cha"][5]
    p_hi = R["cha"][6]
    p_rim = R["cha"][7]
    rect(15, 15, 29, 30, OUT)
    # 5px 3/4 top plane (y=16..20), left portion shadowed by upper crate (x=16..22)
    for yy in range(16, 21):
        for xx in range(16, 29):
            in_shad = xx <= 22 and yy <= 18
            if yy == 16:
                c = p_md if in_shad else p_rim
            elif yy == 18:
                c = p_dk if in_shad else p_md  # plank seam
            elif yy == 20:
                c = p_lt if xx <= 18 else p_rim  # crisp 1px front edge
            else:
                c = p_dk if in_shad else p_hi
            put(xx, yy, c)
    put(27, 17, R["steel"][2])
    put(27, 19, R["steel"][2])
    # 1px eave shadow (y=21)
    rect(16, 21, 28, 21, p_sh)
    # Front face (y=22..29)
    rect(16, 22, 17, 29, p_lt)   # left stile
    rect(27, 22, 28, 29, p_md)   # right stile
    rect(16, 29, 28, 29, p_md)   # bottom sill
    for yy in range(22, 29):
        c = p_dk if yy in (24, 27) else R["cha"][3]
        for xx in range(18, 27):
            put(xx, yy, c)
    # X-cross brace across front panel (x=18..26, y=22..28)
    for i in range(7):
        put(18 + i, 22 + i, p_hi)
        if 18 + i + 1 <= 26:
            put(18 + i + 1, 22 + i, p_lt)
        put(26 - i, 22 + i, p_lt)
        if 26 - i - 1 >= 18:
            put(26 - i - 1, 22 + i, p_md)
    # Iron corner clasps on lower-right crate
    for cx, cy in [(15, 20), (16, 20), (28, 20), (29, 20), (28, 16), (29, 16), (15, 29), (16, 29)]:
        put(cx, cy, R["steel"][2])
    put(16, 20, R["steel"][4])
    put(28, 20, R["steel"][4])

    # --- C. UPPER CRATE (x=7..22, y=3..17) — Iron-strapped captain's supply crate ---
    rect(7, 3, 22, 17, OUT)
    # 5px 3/4 planked top plane (y=4..8) + 1px front rim (y=8)
    for yy in range(4, 9):
        for xx in range(8, 22):
            if yy == 4:
                c = p_rim
            elif yy == 6:
                c = p_md  # plank gap
            elif yy == 8:
                c = p_rim  # bright front edge
            else:
                c = p_hi if xx < 19 else p_lt
            put(xx, yy, c)
    # Two fore-aft top battens
    for yy in range(4, 9):
        put(10, yy, p_rim if yy in (4, 8) else R["rooftile"][6])
        put(19, yy, p_hi if yy in (4, 8) else p_lt)
    # Under-rim shadow (y=9)
    rect(8, 9, 21, 9, p_sh)
    # Front face (y=10..16)
    rect(8, 10, 9, 16, p_hi)     # lit left stile
    rect(20, 10, 21, 16, p_md)   # right stile
    rect(8, 16, 21, 16, p_md)    # bottom rail
    for yy in range(10, 16):
        c = p_dk if yy in (12, 14) else R["cha"][3]
        for xx in range(10, 20):
            put(xx, yy, c)
    # Clean bold diagonal brace
    for i in range(6):
        xx = 10 + int(i * 1.5)
        put(xx, 10 + i, p_hi)
        put(min(19, xx + 1), 10 + i, p_lt)
    # Forged iron corner straps & central brass padlock clasp
    for ix in (7, 8, 21, 22):
        put(ix, 3, R["steel"][1])
        put(ix, 4, R["steel"][4] if ix in (8, 21) else R["steel"][2])
        put(ix, 8, R["steel"][5] if ix == 8 else R["steel"][3])
        put(ix, 16, R["steel"][3] if ix in (8, 21) else R["steel"][1])
    put(14, 8, R["steel"][4])
    put(15, 8, R["steel"][5])
    put(14, 9, R["steel"][2])
    put(15, 9, R["steel"][3])
    put(14, 10, R["orange"][4])  # brass padlock
    put(15, 10, R["rooftile"][6])
    put(14, 11, R["orange"][2])
    put(15, 11, R["orange"][3])
    # Contact shadow cast by upper crate onto lower two crates
    rect(7, 18, 14, 18, t_dark)
    rect(16, 18, 22, 18, p_sh)

    # --- D. COILED HEMP ROPE at front-right corner (x=22..30, y=25..30) ---
    r_out = R["yellow"][0]
    r_sh = R["yellow"][1]
    r_md = R["yellow"][3]
    r_hi = R["yellow"][4]
    r_br = R["yellow"][5]
    rope_rows = [
        "..ooooo..",  # 25
        ".oBBhhmo.",  # 26
        "oBhmomhmo",  # 27
        "ohBhhhmso",  # 28
        ".osmhmso.",  # 29
        "..ooooo..",  # 30
    ]
    rcmap = {"o": r_out, "s": r_sh, "m": r_md, "h": r_hi, "B": r_br}
    for dy, rrow in enumerate(rope_rows):
        for dx, ch in enumerate(rrow):
            if ch != ".":
                put(22 + dx, 25 + dy, rcmap[ch])

    return img


# ---------------------------------------------------------------------------
# 10. pi-dock-crane (32x48) — Harbor crane house (staggered plank roof seen from above),
#                             prominent 3/4 treadwheel projecting in front, angled boom,
#                             iron pulley, rope & suspended cargo crate
# ---------------------------------------------------------------------------
def make_pi_dock_crane(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 48:
            px[x, y] = col

    def rect(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                put(xx, yy, col)

    def line(x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    SHAD = R["kuro"][0]
    OUT = R["wood"][0]
    DK = R["darkwood"][1]

    # --- 1. GROUNDED HARBOR SHADOWS & DETACHED CRATE DROP-SHADOW ---
    rect(2, 44, 21, 46, SHAD)
    rect(4, 46, 17, 47, SHAD)
    # Detached shadow on dock under hovering suspended crate (x=22..30, y=43..45)
    rect(23, 44, 29, 45, SHAD)
    rect(24, 43, 28, 43, R["ink"][1])

    # --- 2. HEAVY QUAY TIMBER BASE & STEPPED SILL (x=1..21, y=38..44) ---
    rect(1, 39, 20, 44, OUT)
    rect(2, 40, 19, 40, R["cedar"][4])  # 3/4 top face of timber sill
    rect(2, 41, 19, 41, R["cha"][4])
    rect(2, 42, 19, 42, R["wood"][3])   # front face of sill
    rect(2, 43, 19, 43, R["wood"][2])
    for bx in (3, 18):
        put(bx, 41, R["steel"][4])
        put(bx, 42, R["steel"][2])

    # --- 3. CRANE HOUSE TIMBER HOUSING (x=2..19, y=19..39) ---
    rect(2, 19, 19, 39, OUT)
    rect(4, 21, 17, 38, DK)
    # Horizontal weathered plank siding inside back housing
    for yy in range(21, 35):
        c = R["wood"][2] if yy % 3 != 0 else R["darkwood"][2]
        rect(4, yy, 17, yy, c)
    # Heavy corner timber posts (left x=2..4, right x=17..19)
    rect(3, 20, 3, 39, R["cha"][5])
    rect(4, 20, 4, 39, R["cha"][3])
    rect(17, 20, 17, 39, R["cha"][4])
    rect(18, 20, 18, 39, R["wood"][3])
    # Under-eave cast shadow below overhanging roof (y=20..21)
    rect(3, 20, 18, 20, R["darkwood"][0])
    rect(4, 21, 17, 21, R["darkwood"][1])

    # --- 4. ANGLED TIMBER BOOM ARM (JIB), IRON STAY CHAIN & PULLEY (x=18..30, y=2..26) ---
    # Lower timber knee brace from right post (19, 26) to boom (25, 10)
    line(19, 26, 25, 10, OUT)
    line(19, 25, 25, 9, R["cha"][3])
    line(19, 24, 24, 9, R["cha"][5])
    # Main squared timber crane boom from upper turret (18, 15) to tip (28, 4)
    for off, col in [
        (-2, OUT),
        (-1, R["cha"][6]),
        (0, R["cha"][4]),
        (1, R["wood"][3]),
        (2, OUT),
    ]:
        line(18, 15 + off, 28, 4 + off, col)
    # Upper forged-iron tension stay chain from roof ridge (18, 9) to boom tip (26, 3)
    line(18, 9, 26, 3, R["steel"][1])
    for cx, cy in [(19, 8), (21, 7), (23, 5), (25, 4)]:
        put(cx, cy, R["steel"][5])
        put(cx + 1, cy, R["steel"][3])
    # Iron pulley block & grooved sheave wheel at boom tip (x=26..30, y=3..8)
    rect(26, 3, 30, 7, R["steel"][0])
    rect(27, 3, 29, 3, R["steel"][5])
    rect(27, 4, 29, 6, R["steel"][3])
    put(28, 5, R["steel"][6])
    put(30, 4, R["steel"][4])
    put(30, 5, R["steel"][4])

    # --- 5. OVERHANGING PLANK ROOF SEEN FROM ABOVE (x=1..20, y=7..19, 13px deep!) ---
    # Stepped gable silhouette (1px narrower at top row y=7 for non-boxy roof profile)
    rect(2, 7, 19, 7, OUT)
    rect(1, 8, 20, 19, OUT)
    # Upper sunlit roof slope (y=8..12) — staggered horizontal ship-lap planks (NO checkerboard!)
    for yy in range(8, 13):
        for xx in range(2, 20):
            if yy == 8:
                c = R["cedar"][6] if xx < 16 else R["cedar"][5]
            elif yy == 10:
                c = R["cedar"][3]  # horizontal plank seam
            else:
                c = R["cedar"][5] if xx < 14 else R["cha"][5]
            put(xx, yy, c)
    # Staggered vertical plank butt-joints on upper slope
    for xx in (7, 15):
        put(xx, 8, R["cedar"][3])
        put(xx, 9, R["cedar"][3])
    for xx in (5, 11, 17):
        put(xx, 11, R["cedar"][3])
        put(xx, 12, R["cedar"][3])

    # Heavy timber & iron ridge beam (y=13)
    rect(2, 13, 19, 13, R["wood"][2])
    rect(2, 12, 19, 12, R["cha"][6])
    for rx in (3, 9, 14, 18):
        put(rx, 13, R["steel"][5])
        put(rx + 1, 13, R["steel"][2])

    # Frontward sloping plank roof plane (y=14..17) + bright 1px front eave lip (y=18)
    for yy in range(14, 19):
        for xx in range(2, 20):
            if yy == 16:
                c = R["cha"][3]  # horizontal plank lap seam
            elif yy == 18:
                c = R["cha"][7] if xx < 15 else R["cha"][6]  # bright front eave edge
            elif yy == 14:
                c = R["cha"][6]
            else:
                c = R["cha"][5] if xx < 15 else R["cha"][4]
            put(xx, yy, c)
    # Staggered plank butt-joints & nail dots on front roof slope
    for xx in (6, 13):
        put(xx, 14, R["cha"][3])
        put(xx, 15, R["cha"][3])
        put(xx + 1, 15, R["steel"][2])
    for xx in (4, 10, 16):
        put(xx, 17, R["cha"][3])
        put(xx + 1, 17, R["steel"][2])

    # --- 6. BIG 3/4 WOODEN TREADWHEEL PROJECTING IN FRONT (x=3..18, y=23..42) ---
    # Front circular spoked rim (x=3..15) + 3px deep 3/4 cylindrical tread drum (x=14..18)
    wheel_rows = [
        # x=3..18 (16 cols), y=23..42 (20 rows)
        ".....ooooooo....",  # 23
        "...ooHHHHHHHooo.",  # 24
        "..oHHmmmmmmmLddo",  # 25
        ".oHHmd..s..dmLdo",  # 26
        ".oHmd.s.s.s.dLdo",  # 27
        "oHHm..ss.ss..Ldo",  # 28
        "oHmd...sss...dLo",  # 29
        "oHm....III...mLo",  # 30
        "oHmsssIMMIIssmLo",  # 31
        "oHmsssIMMIIssmLo",  # 32
        "oHm....III...mLo",  # 33
        "oHmd...sss...dLo",  # 34
        "oHLm..ss.ss..Ldo",  # 35
        ".oHmd.s.s.s.dLdo",  # 36
        ".oHLmd..s..dmLdo",  # 37
        "..oHLmmmmmmmLddo",  # 38
        "...ooLLLLLLLdoo.",  # 39
        ".....ooooooood..",  # 40
    ]
    wcmap = {
        "o": OUT,
        "H": R["cha"][7],      # bright sunlit front wooden wheel rim
        "L": R["cha"][5],      # mid-lit outer wheel rim
        "m": R["cha"][3],      # inner wheel rim bevel
        "d": R["wood"][2],     # 3/4 cylindrical inner tread-drum slats
        "s": R["cha"][5],      # radial wooden spokes
        "I": R["steel"][2],    # forged iron central axle hub
        "M": R["steel"][5],    # bright iron hub pin
    }
    for dy, wrow in enumerate(wheel_rows):
        yy = 23 + dy
        for dx, ch in enumerate(wrow):
            if ch != ".":
                put(3 + dx, yy, wcmap[ch])
    # Horizontal slat lines across the 3/4 inner drum face (x=14..16)
    for sy in (27, 30, 33, 36):
        put(15, sy, R["cha"][3])
        put(16, sy, R["wood"][1])
    # Sturdy front A-frame axle bearing post anchoring the wheel hub (x=8..10, y=33..42)
    rect(8, 34, 9, 42, OUT)
    for yy in range(34, 42):
        put(8, yy, R["cha"][5])
        put(9, yy, R["wood"][3])
    put(8, 32, R["steel"][6])

    # --- 7. HEMP HOIST ROPE, HOOK & SUSPENDED CARGO CRATE (x=22..30, y=7..38) ---
    for yy in range(8, 25):
        put(27, yy, R["yellow"][4] if yy % 2 == 0 else R["yellow"][3])
        put(28, yy, R["yellow"][1])
    line(26, 7, 20, 15, R["yellow"][2])
    # Forged iron swivel hook (y=25..26)
    put(27, 25, R["steel"][5])
    put(26, 26, R["steel"][4])
    put(27, 26, R["steel"][2])
    # Rope sling fanning out to crate corners (y=27..28)
    put(25, 27, R["yellow"][4])
    put(28, 27, R["yellow"][3])
    put(24, 28, R["yellow"][4])
    put(29, 28, R["yellow"][3])

    # Suspended 3/4 cargo crate (x=22..30, y=28..38) — hovering 5px above dock!
    rect(22, 28, 30, 38, OUT)
    rect(23, 29, 29, 29, R["cha"][7])
    rect(23, 30, 29, 30, R["cha"][6])
    rect(23, 31, 29, 31, R["cha"][5])
    rect(23, 32, 29, 32, R["cha"][7])  # crisp 1px front top edge
    rect(23, 33, 29, 33, R["cha"][1])  # under-lid shadow
    rect(23, 34, 29, 37, R["cha"][3])
    for i in range(4):
        put(23 + i, 34 + i, R["cha"][5])
        put(24 + i, 34 + i, R["cha"][6])
    # Hemp rope cross-binding around suspended crate
    for yy in range(29, 38):
        put(26, yy, R["yellow"][5] if yy <= 32 else R["yellow"][4])
        put(27, yy, R["yellow"][2])

    return img


def main() -> None:
    ramps = load_ramps()
    spec = json.loads(BATCH_JSON.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "pi-coconuts": make_pi_coconuts,
        "pi-coral": make_pi_coral,
        "pi-coral-purple": make_pi_coral_purple,
        "pi-crab": make_pi_crab,
        "pi-crate": make_pi_crate,
        "pi-crates": make_pi_crates,
        "pi-cutlass-rack": make_pi_cutlass_rack,
        "pi-dartboard": make_pi_dartboard,
        "pi-dock-crane": make_pi_dock_crane,
        "pi-driftwood": make_pi_driftwood,
    }

    for item in spec["items"]:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        img = builders[item_id](ramps)
        assert img.size == (exp_w, exp_h), (
            f"{item_id}: size {img.size} != ({exp_w}, {exp_h})"
        )
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, "PNG")
        print(f"Wrote {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    main()
