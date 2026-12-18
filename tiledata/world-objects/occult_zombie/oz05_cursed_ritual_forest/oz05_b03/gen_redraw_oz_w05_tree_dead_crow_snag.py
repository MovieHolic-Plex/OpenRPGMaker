#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art generator for oz-w05-tree-dead-crow-snag (48x64).

Sculpts a gnarly 3/4 ash-grey deadwood snag tree with:
- Strong 45-deg top-left cylindrical lighting & diagonal furrowed 2-5px bark ridges
- Crooked organic deadwood limbs (no straight ruler diagonals), broken 3/4 heartwood snag top & dark hollow
- Curved 3/4 flaring root buttresses gripping a mossy stone with a 2px grounded contact shadow
- Crisp curved 3/4 hemp/paper cord & cinnabar-red paper talismans wrapped around mid-trunk
- High-contrast 3/4 woven straw-tan twig bowl nest in the upper-right fork holding two pale cream eggs
All colors 100% locked to occult-zombie.json (zero #000000, binary alpha).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

W, H = 48, 64

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_PATH = SCRIPT_DIR / "pieces" / "oz-w05-tree-dead-crow-snag.png"
REPO_ROOT = SCRIPT_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# Palette colors strictly from occult-zombie.json
INK0 = hex_rgba("#0f1723")      # ink[0] - 2px grounded base contact shadow

# Deadwood bark ramp (darkwood + cedar ash-taupe deadwood)
DW0 = hex_rgba("#120d13")       # darkwood[0] - deepest underside shadow & hollow core
DW1 = hex_rgba("#1f161d")       # darkwood[1] - shaded right/bottom sel-out & deep fissure
DW2 = hex_rgba("#2d2127")       # darkwood[2] - dark right cylinder shadow bark
ASH_SHD = hex_rgba("#4f3f45")   # cedar[1] - top-left open sel-out & bark furrow shadow
ASH_MID = hex_rgba("#6b5959")   # cedar[2] - core midtone ash bark
ASH_LIT = hex_rgba("#887570")   # cedar[3] - sunlit left-center bark plates
ASH_HI = hex_rgba("#a4938b")    # cedar[4] - bright 45-deg top-left sunlit bark plane
ASH_TOP = hex_rgba("#bfb0a7")   # cedar[5] - crisp 3/4 snapped snag heartwood bevel

# Mossy boulder at root base (stone + moss)
ST_DRK = hex_rgba("#202831")    # stone[0]
ST_SHD = hex_rgba("#3a424b")    # stone[1]
ST_MID = hex_rgba("#5f6770")    # stone[2]
ST_LIT = hex_rgba("#818992")    # stone[3]
ST_HI = hex_rgba("#979fa7")     # stone[4]

MS_DRK = hex_rgba("#1e2a2b")    # moss[0]
MS_SHD = hex_rgba("#32453f")    # moss[1]
MS_MID = hex_rgba("#4a6458")    # moss[2]
MS_LIT = hex_rgba("#688674")    # moss[3]
MS_HI = hex_rgba("#88a893")     # moss[4]

# Paper talisman & binding rope (yellow + red)
PPR_SHD = hex_rgba("#93866e")   # yellow[2]
PPR_MID = hex_rgba("#bdb091")   # yellow[3]
PPR_LIT = hex_rgba("#d9d1b1")   # yellow[4]
PPR_HI = hex_rgba("#eeebd4")    # yellow[5]

RED_DRK = hex_rgba("#8c274c")   # red[2]
RED_MID = hex_rgba("#b34361")   # red[3]
RED_HI = hex_rgba("#d06b7c")    # red[4]

# Woven straw-tan twig bowl nest (cha) & pale cream eggs (cream + white)
NST_OUT = hex_rgba("#3d1f30")   # cha[1] - under-nest contour & interior pocket shadow
NST_DRK = hex_rgba("#5a2e33")   # cha[2] - shaded bottom-right weave & inner bowl wall
NST_SHD = hex_rgba("#77423a")   # cha[3] - top-left nest sel-out & shadow twig bands
NST_MID = hex_rgba("#95593f")   # cha[4] - warm straw-tan midtone weave
NST_LIT = hex_rgba("#b47a4c")   # cha[5] - sunlit golden-tan woven twigs
NST_HI = hex_rgba("#d0a068")    # cha[6] - bright upper-left woven rim
NST_TIP = hex_rgba("#e8c890")   # cha[7] - dry straw rim highlight

EGG_SHD = hex_rgba("#969da4")   # cream[2]
EGG_MID = hex_rgba("#d1d7dd")   # cream[4]
EGG_LIT = hex_rgba("#eff4f7")   # cream[6]
EGG_HI = hex_rgba("#f6fbff")    # white[6]


LEGEND: dict[str, tuple[int, int, int, int] | None] = {
    ".": None,
    "k": INK0,
    "0": DW0,
    "1": DW1,
    "2": DW2,
    "s": ASH_SHD,
    "m": ASH_MID,
    "l": ASH_LIT,
    "h": ASH_HI,
    "t": ASH_TOP,
    # Stone
    "D": ST_DRK,
    "S": ST_SHD,
    "M": ST_MID,
    "L": ST_LIT,
    "H": ST_HI,
    # Moss
    "g": MS_DRK,
    "f": MS_SHD,
    "e": MS_MID,
    "d": MS_LIT,
    "c": MS_HI,
    # Paper & Talisman Red
    "p": PPR_SHD,
    "q": PPR_MID,
    "w": PPR_LIT,
    "W": PPR_HI,
    "r": RED_DRK,
    "R": RED_MID,
    "z": RED_HI,
    # Straw Nest & Cream Eggs
    "u": NST_OUT,
    "n": NST_DRK,
    "b": NST_SHD,
    "a": NST_MID,
    "o": NST_LIT,
    "y": NST_HI,
    "Y": NST_TIP,
    "x": EGG_SHD,
    "v": EGG_MID,
    "E": EGG_LIT,
    "Q": EGG_HI,
}

ROWS: list[str] = [
    # 0         1         2         3         4
    # 012345678901234567890123456789012345678901234567
    "................................................",  # 00
    "................................................",  # 01
    "................................................",  # 02
    "...............ss...............................",  # 03  snapped 3/4 main snag crown
    "..............stts..............................",  # 04  3/4 heartwood top cross-section
    "..............shtms.............................",  # 05
    ".............shhlm21..........ss................",  # 06  crooked back-right dead spire
    ".............shhsmm21........sths...............",  # 07  3/4 snapped prong top
    "......ss.....shhlmm21........shl21..............",  # 08
    ".....shls...shhllsm221......shlm21..............",  # 09  crooked left claw twig
    "....shhls...shhlmmm221......shmm21..............",  # 10
    "....shhlss..shhsmm221.......shl21bbbyyybb.......",  # 11  nest top-back straw rim begins!
    ".....shhhls.shhllmm21......shlm1byYYyyooaabb....",  # 12  sunlit 3/4 woven straw rim
    "......smmmlsshhllsm221....shhl2bboQEunaaaanobb..",  # 13  left pale cream egg + dark inner bowl
    "...ss..211mhhhllmmm221...shhlm1byuQEvuEEvunaaob.",  # 14  TWO pale cream eggs in recessed dark bowl
    "..shlss..21shhsmmm2221...shlm21bbyvxuuvxvunnaab.",  # 15  1px dark shadow pocket separates the 2 eggs
    "..shhhls...shhllmm2221..shhlm21.boYYyooaaooannu.",  # 16  front 3/4 woven straw lip wraps BEFORE eggs
    "...smmmlss.shhllsm2221..shllm1..bbooaaabbaannuh1",  # 17  interwoven twig clusters + right fork tip
    "....211mhhsshhsmmm2221.shhlmm1...bbaannaaunuu2l1",  # 18  woven straw underside bands
    ".......211mhhhllmm222sshhllmm21...bbnnuuu00hhml1",  # 19  2px contact shadow inside crooked fork cradle
    "..........shhhllsm22sshhhllsm21..sshhlllmmmm221.",  # 20  gnarly horizontal-stepped bough elbow!
    "...........shhllmm22shhhsmmm221.shhhllmmss2221..",  # 21  crooked bough dip + diagonal bark furrow
    "............shhsmm2sshhllmm222sshhhllmm221100...",  # 22
    "............shhllmmshhhllsm22sshhhsmmm22100.....",  # 23  organic horizontal bough shoulder
    ".............shhllmmhhhsmmm22shhhllmm2210.......",  # 24
    "..............shhllshhllmm222shhllsm2210........",  # 25  diagonal furrowed bark plates join trunk
    "..............shhllshhllsm22sshhllmm221.........",  # 26
    "...............shhlmhhsmm222shhllmm221..........",  # 27
    "...............shhllhhllmm22s0001mm221..........",  # 28  sunken 3/4 dark hollow opens
    "...............shhsmhhlsm22200001sm221..........",  # 29  deep hollow core
    "...............shhllhhlmm2220001hlm221..........",  # 30  3/4 bottom-right bark rim catchlight (hl)
    "...........ss..shhllhhsmm222111hhsm221..........",  # 31
    "..........sths.shhsmhllmm222ssllmm2221..........",  # 32  gnarled broken 3/4 left stub
    "..........shllsshhllhhlsm222smmmm2221...........",  # 33
    "...........211mmhhllhhmm222smmm222221...........",  # 34  diagonal bark ridges twist down cylinder
    "..............21shhsmhlm222smmm222221...........",  # 35
    "...............sWWwwwllm22smm22qqpp21...........",  # 36  curved 3/4 sacred binding cord
    "...............pWWwwwwqqqqqqqqqqpp11............",  # 37  3/4 front downward dip of binding cord
    "...............s1WWzzw11qqpp1wRRq111............",  # 38  two crisp paper talismans + 1px cord shadow
    "...............shWWzRw1mm2221wRrq121............",  # 39  cinnabar red sigils (2-4px connected strokes)
    "...............shwWRRw1sm2221qrrp121............",  # 40
    "...............shwwzRw1mm2221qrrp121............",  # 41
    "...............shlwRRq1smm221qqpp121............",  # 42
    "...............shlwqqq1mmm2211111221............",  # 43  talisman drop shadow onto furrowed bark
    "...............shhl1111smmm22smm2221............",  # 44
    "..............shhhllmm22smmm2smmm2221...........",  # 45  trunk flares into gnarly root collar
    "..............shhsmmms222smm22smm2221...........",  # 46  diagonal bark fissures split toward roots
    ".............shhhlllmm2222smm22mm22221..........",  # 47
    "............shhhllsmm222ssllmmmmmm2221..........",  # 48
    "...........shhhllmm2221shhhllmmmm222221.........",  # 49  steep upper root flare
    ".........sshhhllms2221.shhhllms2ffddcc21........",  # 50  root knee curves out + moss cap on boulder
    "........shhhhllmm2210..shhllmm2ffddccddS1.......",  # 51
    "......sshhhllms22110...shhsmm2feecdccHLMSss.....",  # 52  sweeping curved left root + right root toe
    ".....shhhhllmm2210.....shhlm21feedeHHLLMSshls...",  # 53  3/4 top-lit slate boulder gripped by roots
    "....shhhlllms2210......shhlm21ggfeeHLLMMS2shls..",  # 54
    "...shhhllmmm210........shhlm21DggfeLLMMSDD1mml1.",  # 55  flattening gnarled root toes on forest floor
    "..shhhllmmm210.........shhl210DDggMMMMSSDD01m221",  # 56
    "..smmmmmmm210..........smmm210DDDDSSSSSDDD001221",  # 57
    "..00kkkkkk00...........00kk000kkkkkkkkkkkk000kk0",  # 58  2px opaque grounded contact shadow (row 1)
    "...0kkkkkk0.............0kk00.0kkkkkkkkkkk0..0k0",  # 59  2px opaque grounded contact shadow (row 2)
    "................................................",  # 60
    "................................................",  # 61
    "................................................",  # 62
    "................................................",  # 63
]


def load_allowed_colors() -> set[tuple[int, int, int, int]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int, int]] = set()
    for ramp in data["ramps"].values():
        for h in ramp:
            allowed.add(hex_rgba(h))
    return allowed


def build_image() -> Image.Image:
    assert len(ROWS) == H, f"Expected {H} rows, got {len(ROWS)}"
    allowed = load_allowed_colors()
    for key, rgba in LEGEND.items():
        if rgba is not None:
            assert rgba in allowed, f"Legend key {key!r} color {rgba} not in occult-zombie.json!"
            assert rgba[:3] != (0, 0, 0), f"Pure black forbidden: {key!r}"

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(ROWS):
        assert len(row) == W, f"Row {y} has length {len(row)}, expected {W}: {row!r}"
        for x, ch in enumerate(row):
            if ch not in LEGEND:
                raise ValueError(f"Unknown char {ch!r} at ({x}, {y})")
            rgba = LEGEND[ch]
            if rgba is not None:
                px[x, y] = rgba
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_image()
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
