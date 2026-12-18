#!/usr/bin/env python3
"""Bespoke Gold-Standard Pixel Art Generator for snow_north-b01 (10 items).

Every item is individually hand-crafted for Nordic winter / snow_north 3/4 top-down
orthographic perspective using ONLY locked palette colors from snow-north.json,
binary alpha (0 or 255), and zero pure black (#000000).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b01_out"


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
# 1. sn-antler-mount (16x16) — 벽 사슴뿔 걸이(나무 판, 머리 없음)
# Broad carved spruce shield plaque on wall (visible 2px 3/4 top wood thickness,
# chamfered spruce face & brass studs) with a flat bleached bone skull-plate
# (no taxidermy head/snout) and sweeping multi-tined stag antlers left & right.
# ---------------------------------------------------------------------------
def make_antler_mount(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d deep wood/horn outline
        "d": R["cha"][1],        # #3d1f30 plaque deep shadow
        "w": R["cha"][2],        # #5a2e33 plaque dark wood
        "W": R["cha"][4],        # #95593f plaque mid spruce
        "l": R["cha"][5],        # #b47a4c plaque lit top/bevel
        "h": R["cha"][6],        # #d0a068 plaque highlight
        "g": R["orange"][4],     # #e8a448 brass boss/stud
        "b": R["yellow"][2],     # #978567 antler/bone shadow
        "B": R["yellow"][3],     # #c0b088 antler mid bone
        "I": R["yellow"][4],     # #dbd2a8 antler sunlit ivory
        "F": R["yellow"][5],     # #edecce antler tine tip highlight
        "c": R["coolwhite"][2],  # #9daec1 skull plate suture shade
        "S": R["white"][5],      # #e6f0fc bleached skull cap top
        "s": R["ink"][1],        # #1a273b wall cast shadow
    }
    rows = [
        "..F..........F..",
        ".FI..F....F..IF.",
        ".IB.FIkkkkIF.BI.",
        ".kIBkhhhhllkBIk.",
        "F.kIkwWWWWwkIk.F",
        "FIbBkwgSSgwkBbIF",
        ".kbBFIISSIFFbBk.",
        "..kkwBBccBBwkk..",
        "...kWWWWWWWWk...",
        "...kWlWWWWdWk...",
        "...kwWgWWgWwk...",
        "....kwWWWWwk....",
        "....kwwWWdwks...",
        ".....kwddwks....",
        "......kkkks.....",
        ".......sss......",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 2. sn-anvil (16x16) — 모루(그루터기 받침)
# Heavy forged steel blacksmith anvil (tapered horn left, 4px deep flat 3/4
# working face with hardy hole & crisp bevel, waisted iron body, heel right)
# bolted onto a wide cross-cut spruce stump with visible cut wood top rim,
# forged iron hoop, bark ribs, and subtle frost-snow nestled around the roots.
# ---------------------------------------------------------------------------
def make_anvil(R: dict) -> Image.Image:
    L = {
        "o": R["kuro"][1],       # #162132 forged iron outline
        "d": R["steel"][1],      # #263343 dark iron body
        "m": R["steel"][2],      # #3f4c5c mid-dark iron waist
        "S": R["steel"][3],      # #5c6a7a steel mid face
        "L": R["steel"][4],      # #7d8b9b steel 3/4 top plane
        "H": R["steel"][5],      # #a1aebe steel front bevel
        "P": R["steel"][6],      # #c5d2e1 specular steel highlight
        "k": R["darkwood"][1],   # #1e161d bark dark outline
        "b": R["cha"][2],        # #5a2e33 bark shadow
        "B": R["cha"][3],        # #77423a bark mid
        "c": R["cha"][4],        # #95593f bark lit
        "t": R["cha"][5],        # #b47a4c cut stump wood rim
        "T": R["cha"][6],        # #d0a068 cut stump wood lit
        "W": R["white"][6],      # #f7fbff snow highlight
        "n": R["coolwhite"][3],  # #bcccdd snow mid-shadow
        "u": R["coolwhite"][1],  # #798b9f snow underside
        "s": R["ink"][0],        # #0b1729 contact shadow
    }
    rows = [
        "................",
        "....oooooooooo..",
        "..ooPPLLLLLLLPo.",
        ".oPPLLLLLLLdLLo.",
        ".ooSHHHHHHHHHHo.",
        "...oodmmmmmmoo..",
        "....oommSmmoo...",
        "...kTToddddoTTk.",
        "..kTTToSSdSoTTtk",
        "..kcBcoooooocbBk",
        "..kcBcBbbBcbBbBk",
        "..koooIIIIoooook"[:0] + "..kooodddddooook",
        "..kcBcBbbBcbBbBk",
        "..kWWcBkbkbcBbk.",
        "..unnnkkkkkkbkss",
        "...ssssssssssss.",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 3. sn-banner-aurora (16x32) — 벽걸이 오로라 깃발(청록·보라 물결)
# Carved spruce wall crossbar dusted with snow + brass finials, hanging a deep
# midnight-navy festival banner embroidered with sweeping teal-emerald -> violet
# aurora curtains, snowflake star emblem, 1px golden hem border, and swallowtail
# twin points with dangling gold tassels.
# ---------------------------------------------------------------------------
def make_banner_aurora_a(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d timber outline
        "w": R["cha"][3],        # #77423a crossbar wood mid
        "W": R["cha"][5],        # #b47a4c crossbar wood lit
        "S": R["white"][6],      # #f7fbff snow cap highlight
        "s": R["coolwhite"][3],  # #bcccdd snow cap mid
        "c": R["coolwhite"][1],  # #798b9f snow cap contour
        "g": R["orange"][3],     # #d07a2c gold trim mid
        "G": R["orange"][5],     # #f6cc7c gold finial/star bright
        "r": R["orange"][1],     # #783420 gold dark shadow
        "n": R["navy"][0],       # #0e1030 banner deep night outline
        "N": R["navy"][1],       # #181c4c night sky ground
        "B": R["navy"][2],       # #262e6c upper twilight indigo
        "v": R["pink"][1],       # #6a3050 deep violet aurora
        "V": R["pink"][2],       # #984c6a mid magenta-violet aurora
        "P": R["pink"][3],       # #c47088 bright rose-violet aurora
        "u": R["navy"][4],       # #5a68a8 periwinkle aurora transition
        "t": R["foliage"][3],    # #006a5f deep emerald aurora
        "T": R["foliage"][4],    # #008e79 mid teal aurora
        "A": R["foliage"][5],    # #28bc99 bright aurora cyan-green
        "C": R["foliage"][6],    # #78d7ba luminous aurora crest
        "I": R["white"][5],      # #e6f0fc starlight pixel
        "z": R["ink"][1],        # #1a273b wall drop shadow
    }
    rows = [
        "................",
        "..G.cSSSSsSSc.G.",
        ".gGkWWWWWWWWWkGg",
        ".rgkwwwwwwwwwkgr",
        "..n.g.g.g.g.g.n.",
        "..ngGGGGGGGGGGn.",
        "..ngNNNNBBNINgnz",
        "..ngNAATBBNNNgnz",
        "..ngCCAATtBNNgnz",
        "..ngTCCAATtBNgnz",
        "..ngttACCATtNgnz",
        "..ngNttACCATtgnz",
        "..ngNNttACCATgnz",
        "..ngINBttACCAgnz",
        "..ngNNBuutACCgnz",
        "..ngNVPPuutATgnz",
        "..ngVPPVvuuutgnz",
        "..ngPPVvNNuuuNnz",
        "..ngPVvNIGNNNgnz",
        "..ngvvNBGIGBNgnz",
        "..ngNNNBNGNBNgnz",
        "..ngNNTtBBvvNgnz",
        "..ngNTCCATvPPgnz",
        "..ngTCCATuvPVgnz",
        "..ngATtNNNvNNgnz",
        "..ngNNNNINNNNgnz",
        "..ngNNNgggNNNgnz",
        "..ngNNgznzgNNgnz",
        "..ngNgz...zgNgnz",
        "..nggz.....zggnz",
        "..nGz.......zGnz",
        "...r.........rz.",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 4. sn-banner-aurora-b (16x32) — 벽걸이 오로라 깃발(보라·청록 물결, 반대 무늬)
# Companion banner with iron-and-spruce frost crossbar, inverted S-curve flow
# (upper right-to-left rose/violet aurora ribbon above, sweeping glacier-teal
# wave below), and a tailored dark-cloth pointed chevron tail framed by a crisp
# 1px gold hem border & single central golden tassel.
# ---------------------------------------------------------------------------
def make_banner_aurora_b(R: dict) -> Image.Image:
    L = {
        "k": R["kuro"][1],       # #162132 wrought iron outline
        "i": R["steel"][3],      # #5c6a7a iron bar mid
        "I": R["steel"][5],      # #a1aebe iron bar lit
        "w": R["cha"][3],        # #77423a wood bracket
        "W": R["cha"][5],        # #b47a4c wood lit
        "S": R["white"][6],      # #f7fbff snow cap bright
        "s": R["coolwhite"][3],  # #bcccdd snow cap shadow
        "c": R["coolwhite"][1],  # #798b9f snow cap contour
        "g": R["orange"][3],     # #d07a2c gold trim mid
        "G": R["orange"][5],     # #f6cc7c gold highlight
        "r": R["orange"][1],     # #783420 bronze shadow
        "n": R["navy"][0],       # #0e1030 deep indigo outline
        "N": R["navy"][1],       # #181c4c midnight cloth
        "B": R["navy"][2],       # #262e6c twilight cloth
        "b": R["navy"][3],       # #3a468c indigo aurora transition
        "u": R["navy"][4],       # #5a68a8 violet-blue glow
        "U": R["navy"][5],       # #8690c4 lavender crest
        "v": R["pink"][1],       # #6a3050 dark plum aurora
        "V": R["pink"][2],       # #984c6a magenta aurora
        "P": R["pink"][3],       # #c47088 rose aurora
        "Q": R["pink"][4],       # #e09aa8 bright pink-aurora crest
        "t": R["foliage"][3],    # #006a5f deep pine-teal
        "T": R["foliage"][4],    # #008e79 mid aurora teal
        "A": R["foliage"][5],    # #28bc99 bright cyan-green
        "C": R["foliage"][6],    # #78d7ba luminous glacier crest
        "F": R["white"][5],      # #e6f0fc starlight sparkle
        "z": R["ink"][1],        # #1a273b wall cast shadow
    }
    rows = [
        "................",
        ".I..cSSSsSSSc..I",
        "kIkWWiiiIiiiWWkI",
        ".kkwwiiiiiiiwwkk",
        "..n.g.g.g.g.g.n.",
        "..ngGGGGGGGGGGn.",
        "..ngNFNNBBNNVPnz",
        "..ngNNNBbuVVPQnz",
        "..ngNNBbuVPQQVnz",
        "..ngNBbuVPQVVvnz",
        "..ngNbuVPQVVvNnz",
        "..ngbuVPQVVvNNnz",
        "..ngUVPQVVvNFNnz",
        "..ngPPQVVvNNNNnz",
        "..ngVQVVvuutTNnz",
        "..ngvvNuuutTACnz",
        "..ngNNNttTACCCnz",
        "..ngNFNtTACCAtnz",
        "..ngNBtTACCAtNnz",
        "..ngBtTACCAtNNnz",
        "..ngTTACCAtBGNnz",
        "..ngACCAtnBGFGnz",
        "..ngCCAtNNNBGNnz",
        "..ngCAtNBvVPNNnz",
        "..ngttNBVPQPVNnz",
        "..ngNNNNNvvFNNnz",
        "...ngNNNNNNNNgnz",
        "....ngNNBNNNgnz.",
        ".....ngNGNNgnz..",
        "......ngGGgnz...",
        ".......nGGnz....",
        ".......zGrz.....",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 5. sn-bar-counter (64x32) — 선술집 바(통나무 상판 + 잔·뿔잔·꼭지)
# Massive 4x2 Nordic mead-hall log bar counter:
# - Deep 10px 3/4 hewn-plank spruce countertop (y=5..14) with 1px bright lip
#   (y=15) and 2px eave shadow (y=16..17) over recessed half-log front panels,
#   4 notched vertical log posts, carved diamond reliefs, iron corner straps,
#   and a forged iron/brass foot-rail along the bottom.
# - Rich tavern props on top:
#   * Left (x=5..17): 3/4 horizontal wooden ale keg on dark cradle with brass
#     spigot/tap (꼭지) jutting forward over a slate drip tray.
#   * Center-left (x=24..30): Frothy oak ale mug/tankard (잔) with handle & foam.
#   * Center-right (x=35..47): Unmistakable crescent-curved Viking drinking horn
#     (뿔잔) with tilted gold-banded mouth on upper-right sweeping down to an
#     upturned ivory horn tip on lower-left, resting in a wrought-iron stand!
#   * Right (x=50..58): Carved wooden mead cup + warm glowing amber candle.
# ---------------------------------------------------------------------------
def make_bar_counter(R: dict) -> Image.Image:
    w, h = 64, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k_wood = R["darkwood"][1]   # #1e161d
    k_deep = R["darkwood"][2]   # #2d2128
    w_shd = R["cha"][1]         # #3d1f30
    w_dark = R["cha"][2]        # #5a2e33
    w_mid = R["cha"][3]         # #77423a
    w_warm = R["cha"][4]        # #95593f
    w_lit = R["cha"][5]         # #b47a4c
    w_hi = R["cha"][6]          # #d0a068
    w_spec = R["cha"][7]        # #e8c890

    iron_k = R["kuro"][1]       # #162132
    iron_d = R["steel"][1]      # #263343
    iron_m = R["steel"][3]      # #5c6a7a
    iron_l = R["steel"][5]      # #a1aebe

    gold_d = R["orange"][1]     # #783420
    gold_m = R["orange"][3]     # #d07a2c
    gold_l = R["orange"][4]     # #e8a448
    gold_h = R["orange"][5]     # #f6cc7c

    foam_h = R["white"][6]      # #f7fbff
    foam_m = R["coolwhite"][4]  # #d5e3f3
    foam_s = R["coolwhite"][2]  # #9daec1

    horn_d = R["yellow"][1]     # #6b5949
    horn_m = R["yellow"][3]     # #c0b088
    horn_l = R["yellow"][4]     # #dbd2a8
    horn_h = R["yellow"][5]     # #edecce

    shd_ground = R["ink"][0]    # #0b1729
    shd_soft = R["ink"][1]      # #1a273b

    # 1. Grounded contact shadow
    hline(px, w, h, 3, 62, 29, shd_ground)
    hline(px, w, h, 4, 63, 30, shd_ground)
    hline(px, w, h, 6, 62, 31, shd_soft)
    put(px, w, h, 62, 27, shd_soft)
    put(px, w, h, 62, 28, shd_ground)
    put(px, w, h, 63, 28, shd_soft)
    put(px, w, h, 63, 29, shd_ground)

    # 2. Countertop (Class A thick 3/4 slab: y=5..15)
    hline(px, w, h, 2, 61, 5, k_wood)
    for y in range(6, 15):
        base = w_lit if y < 9 else (w_warm if y < 12 else w_lit)
        for x in range(2, 62):
            c = base
            if y in (9, 12):
                c = w_mid if (x % 17 != 0) else w_dark
            elif (x + y * 3) % 13 == 0:
                c = w_hi
            elif (x * 5 + y) % 19 == 0:
                c = w_mid
            put(px, w, h, x, y, c)
        put(px, w, h, 1, y, k_wood)
        put(px, w, h, 2, y, w_hi if y not in (9, 12) else w_warm)
        put(px, w, h, 61, y, w_mid if y not in (9, 12) else w_dark)
        put(px, w, h, 62, y, k_wood)

    hline(px, w, h, 2, 61, 15, w_hi)
    hline(px, w, h, 3, 40, 15, w_spec)
    put(px, w, h, 1, 15, k_wood)
    put(px, w, h, 62, 15, k_wood)

    hline(px, w, h, 2, 61, 16, w_warm)
    put(px, w, h, 1, 16, k_wood)
    put(px, w, h, 62, 16, k_wood)
    for cx in (2, 3, 60, 61):
        put(px, w, h, cx, 6, iron_m)
        put(px, w, h, cx, 15, iron_l if cx < 10 else iron_m)
        put(px, w, h, cx, 16, iron_d)

    # 3. Counter Front Vertical Face (y=17..28)
    for y in range(17, 29):
        for x in range(3, 61):
            if y == 17:
                c = k_deep
            elif y == 18:
                c = w_shd
            elif y == 28:
                c = k_wood
            else:
                course = (y - 19) % 3
                c = w_warm if course == 0 else (w_mid if course == 1 else w_dark)
            put(px, w, h, x, y, c)
        put(px, w, h, 2, y, k_wood)
        put(px, w, h, 61, y, k_wood)

    for px0 in (3, 21, 40, 58):
        for y in range(17, 29):
            if y == 17:
                put(px, w, h, px0, y, w_shd)
                put(px, w, h, px0 + 1, y, w_dark)
                put(px, w, h, px0 + 2, y, k_deep)
            elif y == 28:
                hline(px, w, h, px0, px0 + 2, y, k_wood)
            else:
                put(px, w, h, px0, y, w_lit)
                put(px, w, h, px0 + 1, y, w_warm)
                put(px, w, h, px0 + 2, y, w_dark)
                if y in (20, 25):
                    put(px, w, h, px0, y, w_warm)
                    put(px, w, h, px0 + 1, y, w_mid)
                    put(px, w, h, px0 + 2, y, w_shd)
            if px0 + 3 < 60 and y in range(18, 28):
                put(px, w, h, px0 + 3, y, w_shd)

    for bay_cx in (12, 31, 49):
        put(px, w, h, bay_cx, 20, w_hi)
        hline(px, w, h, bay_cx - 1, bay_cx + 1, 21, w_lit)
        put(px, w, h, bay_cx, 21, gold_l)
        hline(px, w, h, bay_cx - 2, bay_cx + 2, 22, w_lit)
        put(px, w, h, bay_cx - 1, 22, gold_m)
        put(px, w, h, bay_cx, 22, gold_h)
        put(px, w, h, bay_cx + 1, 22, gold_d)
        hline(px, w, h, bay_cx - 1, bay_cx + 1, 23, w_warm)
        put(px, w, h, bay_cx, 23, gold_m)
        put(px, w, h, bay_cx, 24, w_shd)

    hline(px, w, h, 5, 58, 26, gold_l)
    hline(px, w, h, 5, 58, 27, gold_d)
    for bx in (7, 22, 41, 56):
        put(px, w, h, bx, 25, iron_d)
        put(px, w, h, bx, 26, gold_h)
        put(px, w, h, bx, 28, iron_k)

    # --- TOP PROPS ---
    # Prop A (Left, x=5..17): Horizontal Ale Keg + Brass Spigot/Tap (꼭지)
    hline(px, w, h, 6, 18, 11, w_dark)
    hline(px, w, h, 7, 18, 12, w_mid)
    hline(px, w, h, 7, 15, 1, k_wood)
    hline(px, w, h, 6, 16, 2, w_hi)
    hline(px, w, h, 5, 17, 3, w_spec)
    hline(px, w, h, 5, 17, 4, w_lit)
    hline(px, w, h, 5, 17, 5, w_warm)
    hline(px, w, h, 5, 17, 6, w_mid)
    hline(px, w, h, 5, 17, 7, w_dark)
    hline(px, w, h, 6, 16, 8, w_shd)
    hline(px, w, h, 7, 15, 9, k_wood)
    for ky in range(2, 9):
        put(px, w, h, 5 if 3 <= ky <= 7 else 6, ky, k_wood)
        put(px, w, h, 17 if 3 <= ky <= 7 else 16, ky, k_wood)
    for hx in (8, 13):
        put(px, w, h, hx, 2, iron_l)
        put(px, w, h, hx, 3, iron_l)
        put(px, w, h, hx, 4, iron_m)
        put(px, w, h, hx, 5, iron_m)
        put(px, w, h, hx, 6, iron_d)
        put(px, w, h, hx, 7, iron_d)
        put(px, w, h, hx, 8, iron_k)
    for cx in (7, 14):
        put(px, w, h, cx, 9, k_deep)
        put(px, w, h, cx, 10, w_dark)
        put(px, w, h, cx + 1, 10, k_wood)
    hline(px, w, h, 9, 13, 12, iron_d)
    hline(px, w, h, 10, 12, 13, iron_m)
    put(px, w, h, 11, 7, gold_d)
    put(px, w, h, 11, 8, gold_l)
    put(px, w, h, 10, 8, gold_h)
    put(px, w, h, 12, 8, gold_m)
    put(px, w, h, 11, 9, gold_h)
    put(px, w, h, 11, 10, gold_m)
    put(px, w, h, 11, 11, foam_h)

    # Prop B (Mid-left, x=24..30): Frothy Wooden Ale Tankard (잔)
    hline(px, w, h, 25, 30, 13, w_dark)
    hline(px, w, h, 25, 28, 5, foam_h)
    hline(px, w, h, 24, 29, 6, foam_h)
    put(px, w, h, 28, 6, foam_m)
    put(px, w, h, 29, 6, foam_s)
    hline(px, w, h, 25, 28, 7, foam_m)
    put(px, w, h, 26, 8, foam_h)
    for my in range(7, 13):
        put(px, w, h, 24, my, k_wood)
        put(px, w, h, 29, my, k_wood)
    for my in (8, 10, 11):
        put(px, w, h, 25, my, w_hi)
        put(px, w, h, 26, my, w_lit if my != 8 else foam_h)
        put(px, w, h, 27, my, w_warm)
        put(px, w, h, 28, my, w_dark)
    hline(px, w, h, 25, 28, 9, iron_l)
    put(px, w, h, 28, 9, iron_d)
    hline(px, w, h, 25, 28, 12, iron_m)
    put(px, w, h, 30, 8, gold_l)
    put(px, w, h, 30, 9, gold_m)
    put(px, w, h, 30, 10, gold_m)
    put(px, w, h, 30, 11, gold_d)

    # Prop C (Mid-right, x=35..47, y=6..13): Viking Ox-Horn Drinking Horn (뿔잔)
    # Resting horizontally in a low dark-wood saddle block (no stick-legs!),
    # wide brass-rimmed dark elliptical opening on the left (x=35..38, y=6..10)
    # tapering into a sleek amber-tipped ox-horn curve to the right (x=39..47).
    hline(px, w, h, 36, 47, 12, w_dark)
    horn_grid = [
        ".kGGk........",  # y=6: wide flared brass rim top
        "kGkkGk.......",  # y=7: dark hollow mouth + brass collar
        "kGkkGLLmmk...",  # y=8: upper horn wall sweeping right
        "kGkkGHLLLLmk.",  # y=9: lit ivory-amber horn body
        ".kGGkmmLLmmHk",  # y=10: brass rim base + tapered horn tip right
        "....kddWWddk.",  # y=11: low carved dark-wood cradle block (no legs!)
    ]
    hmap = {
        "k": k_wood,
        "G": gold_h,
        "H": horn_h,
        "L": horn_l,
        "m": horn_m,
        "d": k_deep,
        "W": w_dark,
    }
    for dy, hrow in enumerate(horn_grid):
        for dx, ch in enumerate(hrow):
            if ch != ".":
                put(px, w, h, 35 + dx, 6 + dy, hmap[ch])

    # Prop D (Right, x=50..58): Carved Mead Cup + Glowing Tallow Candle
    put(px, w, h, 56, 3, foam_h)
    put(px, w, h, 56, 4, gold_h)
    put(px, w, h, 57, 4, gold_l)
    put(px, w, h, 56, 5, horn_h)
    put(px, w, h, 57, 5, horn_l)
    put(px, w, h, 56, 6, horn_l)
    put(px, w, h, 57, 6, horn_m)
    put(px, w, h, 56, 7, horn_l)
    put(px, w, h, 57, 7, horn_d)
    hline(px, w, h, 55, 58, 8, iron_l)
    hline(px, w, h, 55, 58, 9, iron_k)

    hline(px, w, h, 50, 53, 8, gold_l)
    put(px, w, h, 51, 8, w_shd)
    put(px, w, h, 52, 8, gold_d)
    for cy in (9, 10, 11):
        put(px, w, h, 50, cy, w_lit)
        put(px, w, h, 51, cy, w_warm)
        put(px, w, h, 52, cy, w_mid)
        put(px, w, h, 53, cy, k_wood)
    hline(px, w, h, 50, 53, 12, k_wood)
    hline(px, w, h, 51, 54, 13, w_dark)

    return img


# ---------------------------------------------------------------------------
# 6. sn-barrel (16x16) — 나무 통(눈 뚜껑)
# Rounded oak/spruce stave barrel with a soft, pillowy cap of fresh snow
# (outlined in cool snow-blue rather than dark wood so it sits naturally ON
# TOP of the 5px 3/4 elliptical lid!), overhanging the wooden chime slightly,
# with curved forged-iron hoops, vertical stave shading, and grounded shadow.
# ---------------------------------------------------------------------------
def make_barrel(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d wood/stave dark outline
        "d": R["cha"][2],        # #5a2e33 stave deep shadow right
        "m": R["cha"][3],        # #77423a stave mid-dark
        "w": R["cha"][4],        # #95593f stave warm mid
        "l": R["cha"][5],        # #b47a4c stave sunlit left
        "h": R["cha"][6],        # #d0a068 stave bright highlight
        "i": R["kuro"][1],       # #162132 iron hoop dark right
        "I": R["steel"][2],      # #3f4c5c iron hoop mid
        "M": R["steel"][4],      # #7d8b9b iron hoop lit left
        "S": R["white"][6],      # #f7fbff fresh snow highlight
        "W": R["white"][4],      # #d8e3f0 snow mid
        "C": R["coolwhite"][3],  # #bcccdd snow cool shade
        "c": R["coolwhite"][1],  # #798b9f snow contour/underside
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft outer shadow
    }
    rows = [
        "................",
        "....cSSSSSSc....",
        "...cSSSSSSSSc...",
        "..cSSWWWWWWWCc..",
        "..cSSWWCCCccdk..",
        "..kccCcwwmmddk..",
        ".kMMIIIIIiiiiik.",
        ".khllkwwkmmkddk.",
        ".khllkwwkmmkddk.",
        ".khllkwwkmmkddk.",
        ".kMMIIIIIiiiiik.",
        "..khlkwwkmmddk..",
        "..kllwwmmddddkz.",
        "...kkwmmddddkzzs",
        "....kkkkkkkkzzs.",
        ".....szzzzzzss..",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 7. sn-barrels (32x16) — 통 두 개와 상자
# Solidly grounded 3-piece outdoor storage cluster (32x16):
# - Left-front (x=1..12, y=2..14): Stout spruce barrel with pillowy snow lid.
# - Center-rear (x=10..20, y=1..13): Second weathered barrel resting firmly on
#   the ground 1px further north (zero floating gap!), partially tucked behind
#   both foreground pieces with continuous contact shadow.
# - Right-front (x=18..30, y=3..14): Heavy nailed Nordic cargo crate in crisp
#   Class A 3/4 view (5px flat planked top with snow drift + X-braced front).
# ---------------------------------------------------------------------------
def make_barrels_and_crate(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d outline
        "d": R["cha"][2],        # #5a2e33 wood shadow
        "m": R["cha"][3],        # #77423a wood mid-dark
        "w": R["cha"][4],        # #95593f wood warm
        "l": R["cha"][5],        # #b47a4c wood lit
        "h": R["cha"][6],        # #d0a068 wood highlight
        "e": R["cha"][7],        # #e8c890 crate top 1px bevel
        "D": R["wood"][2],       # #403239 rear barrel aged wood dark
        "U": R["wood"][3],       # #554447 rear barrel aged wood mid
        "V": R["wood"][4],       # #6d5a5a rear barrel aged wood lit
        "i": R["kuro"][1],       # #162132 iron dark
        "I": R["steel"][2],      # #3f4c5c iron mid
        "M": R["steel"][4],      # #7d8b9b iron lit
        "S": R["white"][6],      # #f7fbff snow bright
        "W": R["white"][4],      # #d8e3f0 snow mid
        "C": R["coolwhite"][3],  # #bcccdd snow cool
        "c": R["coolwhite"][1],  # #798b9f snow contour
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft shadow
    }
    rows = [
        "............cSSSSSc.............",
        "...cSSSSSc.cSSSSSSSc............",
        "..cSSSSSSScSSWWWWWWCc...........",
        ".cSSWWWWWCcVSWWWCCcDk.cSSSSc....",
        ".cSSWWCCcdkkccCcUUDDkcSSSSSSkk..",
        ".kccCcwmmddkMMIIIIiikSWWWCClhhk.",
        "kMMIIIIiiiikVVkUUkDDkWWCccllwhk.",
        "khllkwkmdddkVVkUUkDDkccllwlwwhk.",
        "khllkwkmdddkVVkUUkDDkeeeeeeeeek.",
        "khllkwkmdddkMMIIIIiikmddddddddk.",
        "kMMIIIIiiiikVVkUUkDDklwllwmmwmk.",
        ".khlkwkmdddkVVUUDDDdklmlhwmmhlk.",
        ".kllwmdddddkkUUDDDDdkmmwhwmhwmkz",
        "..kkwmddddkzzkkkkkkzklwmmlwwlmkz",
        "...kkkkkkkkzzzzzzzzzzkkkkkkkkkkz",
        "....szzzzzzzzzzzzsssszzzzzzzzzzs",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 8. sn-bed-fur (32x48) — 통나무 침대(모피 이불, 머리판 북쪽)
# Luxury cozy Nordic cabin double log bed (32x48):
# - North Headboard (y=2..14): Twin round peeled-log corner posts with 3/4
#   circular wood end-caps framing an arched carved spruce headboard with 3px
#   3/4 top edge + Nordic golden sun-diamond relief.
# - Plump Twin Linen/Wool Pillows (y=11..17).
# - Woven Crimson & Gold Nordic Fold-Back Blanket Cuff (y=18..20).
# - Organic, Non-Repetitive Shaggy Bear/Wolf Pelt Quilt (y=21..34): natural
#   sweeping diagonal fur grain with sunlit upper-left fur crest, grizzled
#   center spine ridge, and warm deep folds toward lower-right, plus irregular
#   shaggy pelt edges draping over the side log rails!
# - South Footboard (y=33..45) with round log corner posts & floor shadow.
# ---------------------------------------------------------------------------
def make_bed_fur(R: dict) -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k_wood = R["darkwood"][1]   # #1e161d
    k_deep = R["darkwood"][2]   # #2d2128
    w_shd = R["cha"][1]         # #3d1f30
    w_dark = R["cha"][2]        # #5a2e33
    w_mid = R["cha"][3]         # #77423a
    w_warm = R["cha"][4]        # #95593f
    w_lit = R["cha"][5]         # #b47a4c
    w_hi = R["cha"][6]          # #d0a068
    w_cap = R["cha"][7]         # #e8c890

    pil_s = R["kinari"][1]      # #7e8893
    pil_m = R["kinari"][3]      # #c0c9d2
    pil_l = R["kinari"][5]      # #e6edf3
    pil_h = R["white"][6]       # #f7fbff

    red_d = R["red"][1]         # #641a30
    red_m = R["red"][2]         # #8e2a30
    red_l = R["red"][3]         # #b84434
    gold_m = R["orange"][3]     # #d07a2c
    gold_h = R["orange"][5]     # #f6cc7c

    fur_0 = R["cedar"][0]       # #352934 deep fur crevice
    fur_1 = R["cedar"][1]       # #4f3f46 dark pelt undercoat
    fur_2 = R["cedar"][2]       # #6a595b mid-dark fur
    fur_3 = R["cedar"][3]       # #867573 mid grizzled fur
    fur_4 = R["cedar"][4]       # #a3938e warm silver-taupe fur
    fur_5 = R["cedar"][5]       # #bdb0aa lit fur tuft
    fur_6 = R["cedar"][6]       # #d4cbc6 frost-tipped highlight tuft

    shd_0 = R["ink"][0]         # #0b1729
    shd_1 = R["ink"][1]         # #1a273b

    hline(px, w, h, 4, 29, 45, shd_0)
    hline(px, w, h, 5, 29, 46, shd_1)
    for sy in range(14, 46):
        put(px, w, h, 29, sy, shd_1 if sy < 36 else shd_0)
        if sy >= 36:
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
            put(px, w, h, x0 + 1, y, w_hi if y != y_top + 3 else w_dark)
            put(px, w, h, x0 + 2, y, w_lit if y != y_top + 3 else w_shd)
            put(px, w, h, x0 + 3, y, w_mid if y != y_top + 3 else k_deep)
            put(px, w, h, x0 + 4, y, k_wood)
        hline(px, w, h, x0 + 1, x0 + 3, y_bot, k_wood)

    for x in range(7, 25):
        top_y = 2 if 11 <= x <= 20 else (3 if 9 <= x <= 22 else 4)
        put(px, w, h, x, top_y, k_wood)
        put(px, w, h, x, top_y + 1, w_hi if x < 20 else w_lit)
        put(px, w, h, x, top_y + 2, w_lit if x < 20 else w_warm)
        put(px, w, h, x, top_y + 3, w_cap if 11 <= x <= 19 else w_hi)
        for y in range(top_y + 4, 14):
            c = w_warm if (y % 3 != 0) else w_mid
            if x in (7, 24):
                c = w_dark
            put(px, w, h, x, y, c)

    hline(px, w, h, 14, 17, 8, gold_m)
    hline(px, w, h, 15, 16, 7, gold_h)
    hline(px, w, h, 15, 16, 8, gold_h)
    hline(px, w, h, 15, 16, 9, gold_m)
    hline(px, w, h, 11, 12, 9, w_hi)
    hline(px, w, h, 19, 20, 9, w_hi)

    draw_log_post(3, 2, 16)
    draw_log_post(24, 2, 16)

    for y in range(14, 37):
        put(px, w, h, 4, y, k_wood)
        put(px, w, h, 5, y, w_lit)
        put(px, w, h, 6, y, w_mid)
        put(px, w, h, 25, y, w_mid)
        put(px, w, h, 26, y, w_dark)
        put(px, w, h, 27, y, k_wood)

    for y in range(11, 19):
        hline(px, w, h, 6, 25, y, w_shd if y < 13 else fur_1)

    for px0, px1 in ((7, 15), (16, 24)):
        hline(px, w, h, px0 + 1, px1 - 1, 11, pil_s)
        for py in range(12, 17):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    c = pil_s
                elif py == 12:
                    c = pil_h if x < px1 - 1 else pil_l
                elif py in (13, 14):
                    c = pil_h if x < px0 + 5 else pil_l
                elif py == 15:
                    c = pil_l if x < px0 + 4 else pil_m
                else:
                    c = pil_m if x < px0 + 3 else pil_s
                put(px, w, h, x, py, c)
        hline(px, w, h, px0 + 1, px1 - 1, 17, pil_s)

    hline(px, w, h, 5, 26, 17, k_deep)
    for x in range(5, 27):
        put(px, w, h, x, 18, red_l if x < 23 else red_m)
        if x % 4 == 1:
            put(px, w, h, x, 19, gold_h)
        elif x % 4 in (0, 2):
            put(px, w, h, x, 19, gold_m)
        else:
            put(px, w, h, x, 19, red_m)
        put(px, w, h, x, 20, red_d)

    # Organic Continuous Shaggy Bear/Wolf Fur Pelt (unified single plush quilt
    # with diagonal layered fur tufts sweeping smoothly across the bed!)
    fur_rows = [
        "024565543445544334433210",  # y=21
        "135665434565543345432210",  # y=22
        "245654434554323455432110",  # y=23
        "134554323443334544332100",  # y=24
        "134565433455445543222100",  # y=25
        "245654323456544433233210",  # y=26
        "134554334555433344332100",  # y=27
        "123454323444322344322100",  # y=28
        "023455433343333443221110",  # y=29
        "134554322344433433211210",  # y=30
        "134544323344322332211100",  # y=31
        "023443222333222332110100",  # y=32
        "012333211223211222100000",  # y=33
        ".012221111221111211000..",  # y=34
    ]
    fur_map = {
        "0": fur_0,
        "1": fur_1,
        "2": fur_2,
        "3": fur_3,
        "4": fur_4,
        "5": fur_5,
        "6": fur_6,
    }
    for dy, frow in enumerate(fur_rows):
        y = 21 + dy
        for dx, ch in enumerate(frow):
            if ch != ".":
                put(px, w, h, 4 + dx, y, fur_map[ch])
        if dy in (1, 2, 3, 5, 6, 7, 9, 10):
            put(px, w, h, 3, y, fur_0)
            put(px, w, h, 4, y, fur_3 if dy < 7 else fur_2)
            put(px, w, h, 27, y, fur_1)
            put(px, w, h, 28, y, fur_0)

    hline(px, w, h, 8, 23, 35, k_wood)
    hline(px, w, h, 8, 23, 36, w_hi)
    hline(px, w, h, 8, 23, 37, w_lit)
    hline(px, w, h, 8, 23, 38, w_cap)
    hline(px, w, h, 8, 23, 39, w_warm)
    hline(px, w, h, 8, 23, 40, w_mid)
    hline(px, w, h, 8, 23, 41, w_dark)
    hline(px, w, h, 8, 23, 42, k_wood)
    for sx in (11, 16, 20):
        put(px, w, h, sx, 39, gold_h)
        put(px, w, h, sx, 40, gold_m)
    hline(px, w, h, 8, 23, 43, shd_0)
    hline(px, w, h, 8, 23, 44, shd_0)

    draw_log_post(3, 33, 44)
    draw_log_post(24, 33, 44)

    return img


# ---------------------------------------------------------------------------
# 9. sn-bench (32x16) — 긴 의자(통나무 판 + 모피 깔개)
# Rustic Nordic mead-hall split-log bench (32x16):
# - 5px deep parallel 3/4 hewn-spruce seat top plane (y=3..7), 1px bright front
#   bevel (y=8), 2px split-log bark apron (y=9..10) with rounded log ends.
# - Organic asymmetrical wolf/reindeer pelt thrown across the center (x=9..22),
#   with feathered furry side locks overlapping the wood plank and uneven
#   tufted fur tails hanging over the front edge!
# - 4 splayed log trestle legs with clear 3/4 depth offset + contact shadow.
# ---------------------------------------------------------------------------
def make_bench(R: dict) -> Image.Image:
    L = {
        "k": R["darkwood"][1],   # #1e161d wood outline
        "r": R["darkwood"][2],   # #2d2128 rear leg deep shadow
        "d": R["cha"][2],        # #5a2e33 dark wood apron/leg shade
        "m": R["cha"][3],        # #77423a mid wood
        "w": R["cha"][4],        # #95593f warm top wood
        "l": R["cha"][5],        # #b47a4c lit top plank
        "h": R["cha"][6],        # #d0a068 top grain highlight
        "e": R["cha"][7],        # #e8c890 crisp 1px front lip bevel
        "0": R["cedar"][0],      # #352934 pelt dark outline
        "1": R["cedar"][1],      # #4f3f46 pelt shadow
        "2": R["cedar"][3],      # #867573 pelt mid fur
        "3": R["cedar"][4],      # #a3938e pelt warm fur
        "4": R["cedar"][5],      # #bdb0aa pelt lit tuft
        "5": R["cedar"][6],      # #d4cbc6 pelt bright frost tip
        "z": R["ink"][0],        # #0b1729 contact shadow
        "s": R["ink"][1],        # #1a273b soft shadow
    }
    rows = [
        "................................",
        "................................",
        "...kkkkkkk03455434420kkkkkkkk...",
        "..khhllll035544543321wllllllwk..",
        ".khlllwl02454334543210lhlllllwk.",
        ".khlwwll1355432344321wlllwwllwk.",
        ".khllllh0245432344320llllhlllwk.",
        ".keellee0245322343210eeleelleek.",
        ".kmmwmmm.02431123320.wmmmmmmmwk.",
        "..kddddd..013101220..dddddddk...",
        "...kkkmmdkr010rr00rrkmmkkkkk....",
        "....khlmkrrk.0..0..krkhlmk......",
        "....khlmkzk.........kzkhlmk.....",
        "...khlmkzzs.........szkhlmkz....",
        "...kkkkzzzzssssssssszzzkkkkzs...",
        "....szzzzz...........szzzzzss...",
    ]
    return render_grid(rows, L)


# ---------------------------------------------------------------------------
# 10. sn-birch (32x48) — 잎 진 자작(눈 얹힌 잔가지)
# Leafless Nordic winter silver birch tree (32x48):
# - Graceful forked white-bark silver birch trunk (y=18..44) with sunlit white
#   left bark, cool grey right cylinder shade, signature horizontal dark birch
#   lenticel scars, and snow-drifted root flare + 2-tone grounded shadow.
# - Multi-tiered bare winter boughs & fine twigs with SLEEK 1-2px natural snow
#   crusts resting organically along the upper surfaces of angled limbs & forks
#   (zero puffy floating cotton-balls!).
# ---------------------------------------------------------------------------
def make_birch(R: dict) -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    k_bark = R["darkwood"][1]   # #1e161d lenticel scar / dark contour
    t_dark = R["wood"][1]       # #2d232d rear twig dark
    t_mid = R["wood"][2]        # #403239 mid winter birch twig
    t_warm = R["cha"][2]        # #5a2e33 foreground reddish-brown birch twig
    t_lit = R["cha"][3]         # #77423a lit twig

    b_hi = R["white"][6]        # #f7fbff sunlit white birch bark
    b_lit = R["kinari"][5]      # #e6edf3 creamy white birch bark
    b_mid = R["kinari"][3]      # #c0c9d2 mid birch cylinder
    b_shd = R["kinari"][1]      # #7e8893 right cylinder shadow
    b_edge = R["stone"][1]      # #374251 dark bark right contour

    sn_hi = R["white"][6]       # #f7fbff sunlit snow crest
    sn_mid = R["white"][4]      # #d8e3f0 snow mid
    sn_shd = R["coolwhite"][3]  # #bcccdd snow cool underside
    sn_deep = R["coolwhite"][1] # #798b9f shaded snow edge

    shd_0 = R["ink"][0]         # #0b1729
    shd_1 = R["ink"][1]         # #1a273b

    def line(x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> list[tuple[int, int]]:
        pts: list[tuple[int, int]] = []
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            put(px, w, h, x, y, c)
            pts.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
        return pts

    # 1. Grounded snow mound & 2-tone tree shadow at base (y=41..46)
    for x in range(8, 26):
        put(px, w, h, x, 45, shd_0)
    for x in range(10, 28):
        put(px, w, h, x, 46, shd_1)
    hline(px, w, h, 7, 25, 44, shd_0)
    hline(px, w, h, 21, 27, 43, shd_1)

    # 2. Rear depth twigs
    rear_branches = [
        (14, 25, 8, 18), (8, 18, 4, 15), (8, 18, 7, 11),
        (17, 24, 23, 16), (23, 16, 28, 13), (23, 16, 24, 10),
        (14, 18, 11, 10), (11, 10, 8, 5), (11, 10, 13, 4),
        (16, 17, 19, 9), (19, 9, 22, 4), (19, 9, 17, 3),
        (13, 27, 6, 23), (6, 23, 3, 22),
        (18, 26, 25, 22), (25, 22, 29, 20),
    ]
    for x0, y0, x1, y1 in rear_branches:
        line(x0, y0, x1, y1, t_dark)

    # 3. Main Silver Birch Trunk (y=29..43)
    trunk_rows = [
        (43, 11, 9), (42, 12, 7), (41, 13, 6), (40, 13, 5),
        (39, 13, 5), (38, 14, 4), (37, 14, 4), (36, 14, 4),
        (35, 14, 4), (34, 14, 4), (33, 14, 4), (32, 14, 4),
        (31, 13, 5), (30, 13, 5), (29, 13, 5),
    ]
    for ty, xl, tw in trunk_rows:
        put(px, w, h, xl - 1, ty, k_bark)
        for dx in range(tw):
            c = b_hi if dx == 0 else (b_lit if dx == 1 else (b_mid if dx < tw - 1 else b_shd))
            put(px, w, h, xl + dx, ty, c)
        put(px, w, h, xl + tw, ty, b_edge)

    for lx, ly in ((14, 39), (15, 39), (16, 36), (14, 34), (16, 32), (17, 32), (14, 30), (15, 41), (16, 42)):
        put(px, w, h, lx, ly, k_bark)
    put(px, w, h, 15, 43, k_bark)
    put(px, w, h, 16, 43, t_dark)

    # Forked white-bark upper limbs
    left_limb = [(13, 28), (13, 27), (12, 26), (12, 25), (11, 24), (11, 23), (10, 22), (10, 21), (10, 20), (9, 19)]
    for lx, ly in left_limb:
        put(px, w, h, lx - 1, ly, t_dark)
        put(px, w, h, lx, ly, b_hi)
        put(px, w, h, lx + 1, ly, b_mid)
        put(px, w, h, lx + 2, ly, b_edge)
    put(px, w, h, 11, 24, k_bark)
    put(px, w, h, 10, 21, k_bark)

    right_limb = [(16, 28), (16, 27), (17, 26), (17, 25), (18, 24), (18, 23), (19, 22), (19, 21), (19, 20), (20, 19), (20, 18)]
    for rx, ry in right_limb:
        put(px, w, h, rx - 1, ry, t_dark)
        put(px, w, h, rx, ry, b_lit)
        put(px, w, h, rx + 1, ry, b_shd)
        put(px, w, h, rx + 2, ry, b_edge)
    put(px, w, h, 17, 26, k_bark)
    put(px, w, h, 19, 22, k_bark)

    for cy in range(15, 28):
        cx = 15 if cy > 20 else 14
        put(px, w, h, cx, cy, b_lit)
        put(px, w, h, cx + 1, cy, b_shd)
    put(px, w, h, 15, 23, k_bark)
    put(px, w, h, 14, 18, k_bark)

    # 4. Foreground Crisp Birch Boughs & Slender Winter Twigs
    snow_boughs = [
        # Major angled boughs that collect sleek ribbons of snow along their upper side!
        (11, 23, 5, 20),
        (5, 20, 2, 19),
        (9, 19, 4, 15),
        (4, 15, 2, 14),
        (10, 19, 9, 12),
        (9, 12, 5, 9),
        (14, 15, 11, 8),
        (11, 8, 8, 5),
        (14, 14, 16, 7),
        (16, 7, 19, 4),
        (18, 23, 24, 20),
        (24, 20, 28, 19),
        (20, 18, 25, 14),
        (25, 14, 29, 12),
        (19, 18, 21, 11),
        (21, 11, 25, 8),
        (12, 26, 6, 26),
        (18, 25, 24, 25),
    ]
    fine_twigs = [
        (5, 20, 4, 17),
        (9, 12, 11, 6),
        (11, 8, 13, 3),
        (16, 7, 15, 2),
        (21, 11, 21, 5),
        (25, 8, 27, 5),
        (6, 26, 3, 28),
        (24, 25, 27, 27),
    ]
    for x0, y0, x1, y1 in fine_twigs:
        line(x0, y0, x1, y1, t_mid)

    # Draw major boughs and lay a sleek 1-2px snow ribbon hugging the top of each bough!
    for x0, y0, x1, y1 in snow_boughs:
        pts = line(x0, y0, x1, y1, t_warm)
        for px0, py0 in pts:
            put(px, w, h, px0, min(h - 1, py0 + 1), t_mid)
        # Dust upper surface of gently-sloped segments with crisp snow ribbon
        for i, (px0, py0) in enumerate(pts):
            if i == 0:
                continue
            # 1px bright snow crest right on top of the bough
            put(px, w, h, px0, py0 - 1, sn_hi if px0 < 22 else sn_mid)
            # In thicker fork pockets (near start/middle of bough), add 1px cool snow shade transition
            if 1 <= i <= len(pts) - 2 and abs(y1 - y0) <= abs(x1 - x0):
                put(px, w, h, px0, py0, sn_shd if px0 < 20 else sn_deep)

    # Extra cozy snow pocket settled in the main trunk Y-crotch (x=13..16, y=27..28)
    hline(px, w, h, 14, 16, 27, sn_hi)
    hline(px, w, h, 13, 16, 28, sn_shd)
    put(px, w, h, 14, 28, sn_mid)

    # Fresh snow drift banked around the birch roots (y=41..43, x=7..24)
    hline(px, w, h, 10, 14, 41, sn_hi)
    hline(px, w, h, 17, 20, 42, sn_hi)
    hline(px, w, h, 8, 22, 42, sn_mid)
    hline(px, w, h, 9, 15, 42, sn_hi)
    hline(px, w, h, 7, 24, 43, sn_shd)
    hline(px, w, h, 8, 14, 43, sn_mid)
    hline(px, w, h, 19, 24, 43, sn_deep)

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()

    builders = {
        "sn-antler-mount": (16, 16, make_antler_mount),
        "sn-anvil": (16, 16, make_anvil),
        "sn-banner-aurora": (16, 32, make_banner_aurora_a),
        "sn-banner-aurora-b": (16, 32, make_banner_aurora_b),
        "sn-bar-counter": (64, 32, make_bar_counter),
        "sn-barrel": (16, 16, make_barrel),
        "sn-barrels": (32, 16, make_barrels_and_crate),
        "sn-bed-fur": (32, 48, make_bed_fur),
        "sn-bench": (32, 16, make_bench),
        "sn-birch": (32, 48, make_birch),
    }

    for item_id, (exp_w, exp_h, fn) in builders.items():
        img = fn(ramps)
        assert img.size == (exp_w, exp_h), f"{item_id}: size {img.size} != {(exp_w, exp_h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    main()
