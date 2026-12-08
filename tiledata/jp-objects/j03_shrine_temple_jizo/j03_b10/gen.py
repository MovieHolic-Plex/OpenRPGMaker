#!/usr/bin/env python3
"""
J03 (j03_shrine_temple_jizo) — Final Batch j03_b10
신사·절 경내 스토리텔링 마이크로 소품 10종 (1-Pass Carbon Medium object-gen-v2)

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Pure black #000000 = 0px (uses material darks: kuro[0], darkwood[0], ink[0], wood[0], etc.)
- Crisp 3/4 top-down RPG perspective (Form-Class C micro-vignettes, clear top planes + front thickness + contact shadows)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 is forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_rgba(c) for c in colors] for ramp, colors in RAW_PAL.items()
}
ALLOWED_RGBA = {c for cols in PAL.values() for c in cols}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert col in ALLOWED_RGBA, f"Color {col} not in fable-city.json"
            self.px[x, y] = col

    def grid(self, ox: int, oy: int, rows: list[str], key: dict[str, tuple[int, int, int, int]]) -> None:
        assert len(rows) <= self.h, f"Too many rows: {len(rows)}"
        for dy, row in enumerate(rows):
            assert len(row) == self.w, f"Row {dy} width {len(row)} != {self.w}: {row!r}"
            for dx, ch in enumerate(row):
                if ch != ".":
                    self.set(ox + dx, oy + dy, key[ch])

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-dropped-omikuji", 2, 1, "C"),
    ("jp-j03-inari-offering-tray", 2, 1, "C"),
    ("jp-j03-shrine-broom-leaves", 2, 1, "C"),
    ("jp-j03-omamori-bell-set", 2, 1, "C"),
    ("jp-j03-stone-cairns-3", 2, 1, "C"),
    ("jp-j03-senbazuru-cranes", 1, 2, "C"),
    ("jp-j03-water-bucket-ladle", 2, 1, "C"),
    ("jp-j03-shrine-cat-path", 2, 1, "C"),
    ("jp-j03-petal-stone-bowl", 2, 1, "C"),
    ("jp-j03-tea-dango-cushion", 2, 1, "C"),
]


# ---------------------------------------------------------------------------
# 1. jp-j03-dropped-omikuji (32x16, 2x1, Class C)
# Fallen wooden ema wish plaque with crimson cord, folded white omikuji slip,
# and gleaming brass 5-yen coin on scattered shrine gravel pebbles.
# ---------------------------------------------------------------------------
def gen_dropped_omikuji() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # crisp ground contact shadow
        "g": c("ibushi", 2),     # dark pebble edge
        "G": c("ibushi", 4),     # mid gravel pebble
        "p": c("stone", 5),      # light shrine pebble
        "P": c("stone", 6),      # pebble highlight
        # Wooden ema plaque
        "o": c("darkwood", 0),   # ema dark outline
        "d": c("wood", 1),       # ema front 3/4 thickness shadow
        "w": c("wood", 3),       # ema front wood edge
        "c": c("cedar", 4),      # ema lower/shaded wood face
        "C": c("cedar", 5),      # ema main wood face
        "L": c("cedar", 6),      # ema sunlit top wood face
        "H": c("cream", 5),      # ema top-left highlight bevel
        "i": c("wood", 1),       # calligraphy ink stroke on ema
        # Crimson ema hanging cord & painted motif
        "r": c("red", 1),        # cord dark
        "R": c("red", 3),        # cord mid vermilion
        "F": c("red", 4),        # cord / motif highlight
        # Folded white omikuji slip (crisply knotted paper strip)
        "b": c("coolwhite", 0),  # paper outline / shadow crease
        "m": c("white", 2),      # paper fold shadow
        "M": c("white", 4),      # paper mid plane
        "W": c("white", 5),      # paper lit face
        "U": c("white", 6),      # paper brightest ridge
        # Gleaming 5-yen brass coin (go-en with central hole)
        "y": c("yellow", 0),     # coin dark rim / thickness
        "a": c("yellow", 2),     # coin bronze shade
        "A": c("yellow", 3),     # coin mid gold
        "Y": c("yellow", 4),     # coin bright gold
        "Z": c("yellow", 5),     # coin specular glint
    }
    rows = [
        "................................",
        "................................",
        "......rr..oo...........gp.......",
        ".....rFRooHLo......GP..gS.......",
        "...gp.rRoHLLLo....bbb...........",
        "...gS..ooLLFLLo..bUWWbb.........",
        "......oHCLLRiLo..bWRWUmb.yyyy...",
        ".....oHCCCFRiCo...bbUWWbyZYAAy..",
        ".....oCCCCiCCCo..bUWWmbyYSSYy..",
        ".....owwwwwwwwo..bMWmbb.yaAYAay.",
        "..GP..oddddddoS...bbbS...yyyyyS.",
        "..gS...SSSSSSS....SSS.....SSSS..",
        "............gp..Gp......pP......",
        "............gS..gS......gS......",
        "................................",
        "................................",
    ]
    # Ensure exact row length 32
    rows[8] = ".....oCCCCiCCCo..bUWWmb.yYSSYy.."
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-dropped-omikuji")


# ---------------------------------------------------------------------------
# 2. jp-j03-inari-offering-tray (32x16, 2x1, Class C)
# Authentic hinoki sanbo offering stand with arched base cutouts holding:
# pair of continuous white porcelain omiki sake flasks, golden aburaage fried
# tofu stack, and pure white morishio conical salt mound on a celadon saucer.
# ---------------------------------------------------------------------------
def gen_inari_offering_tray() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow & deep cutout
        "K": c("darkwood", 1),   # inner stand shadow
        # Hinoki cypress sanbo tray
        "o": c("wood", 0),       # wood dark outline
        "d": c("wood", 2),       # wood shaded base
        "w": c("cedar", 2),      # wood mid-dark apron
        "c": c("cedar", 4),      # wood lit rim / leg
        "C": c("cedar", 5),      # hinoki warm top lip
        "H": c("cream", 5),      # hinoki bright front bevel
        # White porcelain omiki flasks & salt mound
        "b": c("coolwhite", 0),  # porcelain dark contour
        "q": c("coolwhite", 2),  # porcelain shadow side
        "Q": c("coolwhite", 4),  # porcelain mid-light
        "W": c("white", 5),      # white porcelain / paper
        "U": c("white", 6),      # pure white highlight / salt peak
        # Gold stopper (mikiguchi) & golden fried tofu (aburaage)
        "t": c("orange", 2),     # fried tofu deep golden brown
        "T": c("orange", 3),     # fried tofu mid amber
        "G": c("orange", 4),     # fried tofu bright golden
        "Y": c("yellow", 4),     # gold paper / sesame highlight
        "Z": c("yellow", 5),     # gold glint
        "R": c("red", 3),        # red cord tie on flask neck
        # Celadon saucer under morishio salt mound
        "e": c("teal", 1),       # saucer dark rim
        "E": c("teal", 4),       # celadon glaze
        "A": c("teal", 5),       # celadon highlight
        # Small dark lacquer tofu dish
        "l": c("darkwood", 0),
    }
    rows = [
        "................................",
        "......ZY...ZY...................",
        ".....bRRb.bRRb..................",
        ".....bUWb.bUWb..................",
        "...oobUWbobUWboooooooooooooo....",
        "..oCCbUWqbbUWqbCCCCCCbbCCCCCo...",
        "..oCbUWWWbUWWWbCllTTlbUQbCCCo...",
        "..oCbUWWqbUWWqblGZTGTbUUQbeCo...",
        "..oCbQWWqbQWWqblTGZGTebUUQeoC...",
        "..oCWbbbbWbbbbWWlllllleAAEeeo...",
        "..oHHHHHHHHHHHHHHHHHHHHHHHHHo...",
        "..owwwwwwwwwwwwwwwwwwwwwwwwwo...",
        "...odcKSSKdcwccSSccwdcKSSKdo....",
        "...odcKSSKdcoooSSooodcKSSKdo....",
        "...ooooooooooooooooooooooooo....",
        "....SSSSSSSSSSSSSSSSSSSSSSS.....",
    ]
    rows[8] = "..oCbQWWqbQWWqblTGZGTebUUQeo...."
    rows[6] = "..oCbUWWWbUWWWbCllTTlbUQbCCo...."
    rows[5] = "..oCCbUWqbbUWqbCCCCCCbbCCCCo...."
    rows[4] = "...oobUWbobUWbooooooooooooo....."
    rows[9] = "..oCWbbbbWbbbbWWlllllleAAEeo...."
    rows[10] = "..oHHHHHHHHHHHHHHHHHHHHHHHHo...."
    rows[11] = "..owwwwwwwwwwwwwwwwwwwwwwwwo...."
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-inari-offering-tray")


# ---------------------------------------------------------------------------
# 3. jp-j03-shrine-broom-leaves (32x16, 2x1, Class C)
# Long rustic bamboo twig broom leaning diagonally beside a vibrant 3D mound
# of scarlet momiji maple and golden ginkgo leaves.
# ---------------------------------------------------------------------------
def gen_shrine_broom_leaves() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow
        # Bamboo broom handle & binding
        "o": c("darkwood", 0),   # dark outline
        "n": c("straw", 1),      # bamboo node / underside
        "h": c("straw", 3),      # bamboo mid shaft
        "H": c("straw", 5),      # bamboo sunlit shaft
        "k": c("kuro", 2),       # black twine binding
        "R": c("red", 3),        # red cord tie on broom neck
        # Rustic bamboo twig brush head
        "b": c("wood", 1),       # deep twig gap
        "t": c("wood", 3),       # dark brown twig
        "c": c("cedar", 4),      # warm bamboo twig
        "C": c("straw", 3),      # dry golden-brown twig
        "T": c("straw", 5),      # lit bamboo twig highlight
        # Autumn leaf mound: scarlet maple + golden ginkgo
        "m": c("maple", 1),      # deep leaf crevice
        "M": c("maple", 3),      # crimson maple leaf
        "A": c("maple", 4),      # bright scarlet maple
        "F": c("red", 4),        # vermilion leaf tip
        "g": c("orange", 2),     # burnt orange leaf shade
        "O": c("orange", 4),     # bright orange leaf
        "y": c("yellow", 2),     # dark gold ginkgo
        "Y": c("yellow", 4),     # golden ginkgo fan
        "Z": c("yellow", 5),     # sunlit ginkgo tip
    }
    rows = [
        "................................",
        "................................",
        ".oo...................mFA.......",
        ".oHho................mAFYmY.....",
        "..oHhno.............mMAFOZYo....",
        "...ooHhho..........mFMgYZZOYm...",
        "....SooHhko.......mAFAMYOYFMAm..",
        "......SooRkbo....mMAOYgMFFAYZYo.",
        "........SokTCcbo.mFOZZYAFMmOYZo.",
        ".........obTcTCcbmYZYOMFAmgYFAm.",
        ".........obCTcCtTbmOFAmYZYmMAmo.",
        ".....FA...obtcTcTCbmMAmgOYmFmoS.",
        ".....mS....obTbCtboSmmmmmmmmoS..",
        "........ZY..SoobooS..SSSSSSSS...",
        "........yS....SSSS.........FA...",
        "...........................mS...",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-shrine-broom-leaves")


# ---------------------------------------------------------------------------
# 4. jp-j03-omamori-bell-set (32x16, 2x1, Class C)
# Wooden keepsake display tray holding crimson brocade omamori, indigo brocade
# omamori, and gleaming golden suzu bell with red-and-white braided cord.
# ---------------------------------------------------------------------------
def gen_omamori_bell_set() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow / bell slit
        # Dark lacquered cedar keepsake tray (3/4 top + front thickness)
        "o": c("darkwood", 0),   # tray dark outline
        "D": c("darkwood", 2),   # tray interior bed
        "w": c("wood", 2),       # tray front 3/4 vertical edge
        "W": c("wood", 4),       # tray side & back rim
        "C": c("cedar", 5),      # tray sunlit top rim
        "H": c("cedar", 6),      # tray front lip highlight
        # Crimson omamori charm
        "r": c("red", 0),        # crimson outline
        "a": c("red", 2),        # crimson silk deep
        "R": c("red", 3),        # crimson silk mid
        "F": c("red", 4),        # crimson silk bright
        # Indigo omamori charm
        "n": c("navy", 0),       # indigo outline
        "b": c("navy", 2),       # indigo silk deep
        "B": c("navy", 3),       # indigo silk mid
        "I": c("blue", 4),       # indigo brocade highlight
        # Gold brocade / golden suzu bell
        "g": c("yellow", 1),     # dark brass underside
        "G": c("yellow", 3),     # mid gold
        "Y": c("yellow", 4),     # bright gold
        "Z": c("yellow", 5),     # specular gold shine
        "O": c("orange", 3),     # warm brass equator
        # White paper tag & braided cord
        "P": c("white", 5),      # white silk cord / label
        "U": c("white", 6),      # pure white knot highlight
    }
    rows = [
        "................................",
        ".......ZU......FP...............",
        "......rGYr....nRUn..............",
        "...oooRFFRoonnIUUInnooooooooo...",
        "..oCCrFUPFrrnBIPUBbnCCCCCCCCCo..",
        "..oWDrFRPFarnBGPBBbnDDooYYooDWo.",
        "..oWDrFUPFarnBIUPBbnDoYZZYGYoWo.",
        "..oWDrFYGFarnBbYPBbnDoYZYSSOoWo.",
        "..oWDrFRRFarnBIIBBbnDoYGOSGgoFU.",
        "..oWDrrrrrrDDnnnnnnDDooGGGGoRPr.",
        "..oWDDDDDDDDDDDDDDDDDDDooooDRWo.",
        "..oHHHHHHHHHHHHHHHHHHHHHHHHHHo..",
        "..owwwwwwwwwwwwwwwwwwwwwwwwwwo..",
        "..oooooooooooooooooooooooooooo..",
        "...SSSSSSSSSSSSSSSSSSSSSSSSSS...",
        "................................",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-omamori-bell-set")


# ---------------------------------------------------------------------------
# 5. jp-j03-stone-cairns-3 (32x16, 2x1, Class C)
# Three delicately balanced stacks of rounded pale-grey river pebbles
# (tsumiishi) with staggered oval silhouettes resting on mossy shrine ground.
# ---------------------------------------------------------------------------
def gen_stone_cairns_3() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow
        # Mossy ground bed
        "m": c("moss", 0),       # deep moss shadow
        "M": c("moss", 2),       # mid shrine moss
        "G": c("moss", 3),       # lit moss cushion
        "L": c("moss", 4),       # bright moss sprout
        # Smooth pale-grey river pebbles (tsumiishi)
        "k": c("kuro", 1),       # dark stone contact crease
        "d": c("ibushi", 2),     # shaded pebble underside
        "s": c("ibushi", 4),     # cool river stone midtone
        "A": c("ibushi", 5),     # smooth pale grey upper face
        "B": c("ibushi", 6),     # sunlit pale pebble dome
        "W": c("ibushi", 7),     # brightest river pebble top
        # Warm stone variation & tiny blossom fleck
        "t": c("stone", 3),
        "T": c("stone", 5),
        "U": c("stone", 6),
        "p": c("pink", 4),       # tiny fallen petal accent
    }
    rows = [
        "................................",
        "...............kk...............",
        "..............kWBk..............",
        "..............kssd..............",
        ".....kkk.....kUTTtk.............",
        "....kUTTk....kttttk.....kkk.....",
        "....kttdk...kWBBBBsk...kWBAs....",
        "...kWBBBsk..kAssssdk...kdssd....",
        "...kAsssdk.kUTTTTTTtk.kUTTTtk...",
        "..kUTTTTTk.kAttttttdk.kAtttdk...",
        ".mkAtttttdkWBBBBBBBBsmkWBBBBBsk.",
        "mGMkddddddkAssssssssdkkAsssssdk.",
        "mGLMmMMMMmGkdddddddddkmdddddddM.",
        ".SmMMpGMMmLGMMMMMMMMGLMmMGMMGmS.",
        "..SSSSSSSSSmSSSSSSSSSSSmSSSSSS..",
        "................................",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-stone-cairns-3")


# ---------------------------------------------------------------------------
# 6. jp-j03-senbazuru-cranes (16x32, 1x2, Class C)
# Vibrant hanging cascade of rainbow folded-paper origami cranes (senbazuru)
# suspended cleanly from a dark wooden post & braced cross-arm.
# ---------------------------------------------------------------------------
def gen_senbazuru_cranes() -> None:
    cv = Canvas(16, 32)
    k = {
        "S": c("kuro", 0),       # ground shadow
        # Dark wooden shrine post & horizontal arm
        "o": c("darkwood", 0),   # dark wood outline
        "d": c("darkwood", 2),   # post deep shadow
        "w": c("darkwood", 4),   # post mid wood
        "W": c("wood", 4),       # lit wood edge
        "C": c("cedar", 5),      # 3/4 top wood cap
        "H": c("cedar", 6),      # wood cap highlight
        # Stone plinth base
        "k": c("ibushi", 1),
        "s": c("stone", 3),
        "T": c("stone", 5),
        # Brass hook / header bell & bottom tassels
        "g": c("yellow", 2),
        "Y": c("yellow", 4),
        "Z": c("yellow", 5),
        # Rainbow folded origami cranes
        "r": c("red", 2),
        "R": c("red", 4),
        "F": c("red", 5),
        "a": c("orange", 2),
        "O": c("orange", 4),
        "Q": c("orange", 5),
        "e": c("green", 2),
        "E": c("green", 4),
        "L": c("green", 5),
        "t": c("teal", 3),
        "A": c("teal", 5),
        "b": c("blue", 2),
        "B": c("blue", 4),
        "I": c("blue", 5),
        "p": c("pink", 3),
        "P": c("pink", 4),
        "M": c("pink", 5),
        "U": c("white", 6),
    }
    rows = [
        "................",
        ".oooo...........",
        ".oHCo...........",
        ".oWWooooooooooo.",
        ".oWwCCCCCCCCCCo.",
        ".oWwWddddgZZgo..",
        ".oWwdwo..rFRr...",
        ".oWwdo..rFRFFRr.",
        ".oWwd....rRrFR..",
        ".oWwo...aQOaQOa.",
        ".oWwd....QOaQO..",
        ".oWwo...gZYgZYg.",
        ".oWwd....ZYgZY..",
        ".oWwo...eLEeLEe.",
        ".oWwd....LEeLE..",
        ".oWwo...tAAtAAt.",
        ".oWwd....AAtAA..",
        ".oWwo...bIBbIBb.",
        ".oWwd....IBbIB..",
        ".oWwo...pMPpMPp.",
        ".oWwd....MPpMP..",
        ".oWwo...pUUpUUp.",
        ".oWwd....R.Y.B..",
        ".oWwo....F.Z.I..",
        ".oWwd....r.g.b..",
        ".oWwo....Y.R.Y..",
        ".oWwd....g.r.g..",
        ".kTTko..........",
        "kTTTTk..........",
        "kssssk..SSSSSS..",
        "kkkkkk...SSSS...",
        ".SSSS...........",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-senbazuru-cranes")


# ---------------------------------------------------------------------------
# 7. jp-j03-water-bucket-ladle (32x16, 2x1, Class C)
# Classic Japanese temple cedar wooden water pail (teoke) with tall crossbar
# handle, elliptical brimming water, bamboo ladle, and tied fresh bouquet.
# ---------------------------------------------------------------------------
def gen_water_bucket_ladle() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow
        # Cedar wooden teoke pail & iron hoops
        "o": c("darkwood", 0),   # dark wood outline
        "h": c("kuro", 2),       # iron hoop dark
        "H": c("kuro", 4),       # iron hoop highlight
        "d": c("wood", 2),       # shaded right stave
        "w": c("cedar", 3),      # mid cedar stave
        "C": c("cedar", 4),      # warm cedar stave
        "L": c("cedar", 5),      # sunlit left cedar stave
        "T": c("cedar", 6),      # top rim / handle highlight
        # Clear water inside elliptical bucket top
        "b": c("glass", 3),      # deep inner water
        "B": c("glass", 5),      # clear azure water
        "W": c("glass", 6),      # water surface shimmer
        "U": c("white", 6),      # water glint / white flower / paper wrap
        # Bamboo ladle (hishaku)
        "s": c("straw", 2),      # bamboo handle shade
        "A": c("straw", 4),      # bamboo handle lit
        "K": c("cream", 5),      # ladle cup highlight
        # Tied fresh temple flower bouquet (chrysanthemums & glossy shikimi leaves)
        "f": c("foliage", 0),    # deep foliage outline
        "g": c("foliage", 2),    # dark glossy leaf
        "G": c("foliage", 4),    # mid green leaf
        "E": c("foliage", 5),    # bright leaf tip
        "Y": c("yellow", 4),     # golden chrysanthemum
        "Z": c("yellow", 5),     # bright yellow petal
        "P": c("pink", 4),       # pink/aster bloom
        "M": c("pink", 5),       # light pink petal
        "Q": c("white", 4),      # paper wrap shade
        "R": c("red", 3),        # red mizuhiki tie cord
    }
    rows = [
        "................................",
        ".....oo.........oo...oAo........",
        ".....oToooooooooTo..oAs.........",
        ".....oLCCCCCCCCwdo.oAs..........",
        ".....oLoTTTTTTToowoAoS..........",
        ".....oLobWWUWWbBoKKAo..fGf......",
        ".....oLoBBBBBBBBooKo..fGZYfGf...",
        ".....oLooTTTTTTooodo.fEZZYPMgf..",
        ".....ohHHHHHHHHhhho..fGEgUUgf...",
        ".....oTLCCwLCwwddo...fgEGUQgGf..",
        ".....oTLCCwLCwwddo....fgGQUQgf..",
        ".....oTLCCwLCwwddo.....fQURUQoo.",
        ".....ohHHHHHHHHhhho.....oQUUQGAo",
        "......oLCCwLCwwdoS.......oQQoGfo",
        ".......oooooooooS.........SSSSS.",
        "........SSSSSSSS................",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-water-bucket-ladle")


# ---------------------------------------------------------------------------
# 8. jp-j03-shrine-cat-path (32x16, 2x1, Class C)
# Plump calico shrine cat (mike-neko) wearing a red collar & tiny gold bell,
# sitting regally on a warm flat paving stone beside fallen sakura blossoms.
# ---------------------------------------------------------------------------
def gen_shrine_cat_path() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow & cat dark eyes
        # Warm flat shrine paving stone (3/4 top + 2px chiseled front face)
        "k": c("stone", 0),      # stone dark outline
        "d": c("stone", 2),      # stone front chiseled shadow
        "s": c("stone", 3),      # stone front lit / contact shadow on slab
        "A": c("stone", 4),      # stone top shaded
        "B": c("stone", 5),      # stone top main warm surface
        "T": c("stone", 6),      # stone top sunlit bevel
        # Moss accents around paving stone
        "m": c("moss", 1),
        "M": c("moss", 3),
        "G": c("moss", 4),
        # Calico cat (white + ginger orange + dark charcoal brown)
        "o": c("darkwood", 0),   # cat crisp outline
        "c": c("darkwood", 2),   # dark brown/charcoal calico patch
        "C": c("darkwood", 3),   # warm brown patch highlight
        "O": c("orange", 4),     # bright ginger calico patch
        "q": c("cream", 3),      # white fur shadow
        "W": c("white", 5),      # cream-white fur
        "U": c("white", 6),      # pure white chest/paws
        "R": c("red", 3),        # red shrine collar
        "F": c("red", 4),        # collar highlight
        "Y": c("yellow", 5),     # tiny gold collar bell
        # Sakura blossoms & pink ears/nose
        "p": c("pink", 2),
        "P": c("pink", 4),
        "L": c("pink", 5),
    }
    rows = [
        "................................",
        "...........oo....oo.............",
        "..........oOPo..oPCo............",
        "..........oOOooooCCo............",
        "..........oOWUUUUCCo............",
        "..........oWSUUPUSWo............",
        "...........oFRYRRRo.............",
        "..........oWUUUUUWWo..oo........",
        ".....kkkkkoOOUUUUWcookOCo.......",
        "....kTTTTToOOqUUqWccooOckkk.....",
        "...mGBTBBBoqWUUUUWWccooTTTAk.LP.",
        "..mGMBBBBBsoUWoUUoqoooBBBBAk.pS.",
        "..mMkTTTTTsssoooosssTTTTTTAkm...",
        "...SSkddddsssddddsssddddddkmG...",
        "..LP..kkkkkkkkkkkkkkkkkkkkSS....",
        "..pS...SSSSSSSSSSSSSSSSSS.......",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-shrine-cat-path")


# ---------------------------------------------------------------------------
# 9. jp-j03-petal-stone-bowl (32x16, 2x1, Class C)
# Mossy carved granite water bowl (tsukubai) brimming with clear azure water
# dotted with floating pastel-pink cherry petals.
# ---------------------------------------------------------------------------
def gen_petal_stone_bowl() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # contact shadow
        # Carved granite stone water bowl (wide 3/4 ellipse rim + belly)
        "k": c("ibushi", 0),     # dark stone outline
        "d": c("ibushi", 2),     # stone deep underside shadow
        "s": c("ibushi", 3),     # stone front shaded chiseled face
        "A": c("ibushi", 4),     # stone mid grey
        "B": c("ibushi", 5),     # stone rim upper face
        "T": c("ibushi", 6),     # stone sunlit left rim
        "H": c("ibushi", 7),     # rim specular stone highlight
        # Velvety green moss & damp base pebbles
        "m": c("moss", 0),       # deep moss shadow
        "M": c("moss", 2),       # mid green moss
        "G": c("moss", 3),       # rich moss cluster
        "L": c("moss", 4),       # bright sunlit moss
        "f": c("flagstone", 2),  # wet base stone
        "F": c("flagstone", 4),  # lit base pebble
        # Clear blue brimming water inside bowl
        "w": c("glass", 2),      # inner back wall water shadow
        "b": c("glass", 4),      # clear mid blue water
        "C": c("glass", 5),      # bright azure water
        "W": c("glass", 6),      # sparkling water ripple
        # Floating & fallen pastel-pink sakura petals
        "p": c("pink", 3),       # petal shade
        "P": c("pink", 4),       # sakura pink petal
        "E": c("pink", 5),       # pastel pink highlight
    }
    rows = [
        "................................",
        ".........kkkkkkkkkkkkkk.........",
        ".......kkLGMHTTTTTBBBBskk.......",
        "......kLGMHwwwwwwwwwwwwBAk......",
        ".....kGMMTwwbCCEPCCbwwwBBAk.....",
        ".....kGMTwbCCWCCCCCCEPwbBAk.....",
        ".....kTHBbCEPCbCCWCCCbwbBAk.....",
        ".....kTBBbCCCCCCCPECCBbBBAk.....",
        "......kTHBBBBBBBBBBBBBBAAk......",
        "......ksTTBBAAssssAAAsdddk......",
        ".....mGksTTBAssGMssAsdddkfm.....",
        "...mGLMksAAAssGLLMssddddkFfm....",
        "..mGPEmkkssssGMmmMssdddkkFffm...",
        "...SmmS..kkkkkkkkkkkkkkEPmfmS...",
        "....EP....SSSSSSSSSSSSSpSSfm....",
        "....pS..........................",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-petal-stone-bowl")


# ---------------------------------------------------------------------------
# 10. jp-j03-tea-dango-cushion (32x16, 2x1, Class C)
# Plump crimson shrine-teahouse cushion (zabuton) beside a vermilion-rimmed
# lacquer tray holding pink-white-green hanami dango skewers and celadon teacup.
# ---------------------------------------------------------------------------
def gen_tea_dango_cushion() -> None:
    cv = Canvas(32, 16)
    k = {
        "S": c("kuro", 0),       # ground shadow
        # Plump crimson zabuton cushion (left)
        "r": c("red", 0),        # dark crimson outline / underside
        "a": c("red", 1),        # front cushion shaded thickness
        "R": c("red", 2),        # cushion lower/side red
        "F": c("red", 3),        # cushion main crimson top
        "H": c("red", 4),        # cushion sunlit upper dome
        "Y": c("yellow", 4),     # gold corner tassels & center tuft
        "Z": c("yellow", 5),     # bright gold stitch
        # Black & vermilion lacquer serving tray (right)
        "o": c("darkwood", 0),   # lacquer tray outline
        "l": c("kuro", 1),       # glossy black lacquer tray bed
        # Ceramic dango plate & tri-color Hanami Dango (pink-white-green)
        "q": c("cream", 3),      # plate rim shade
        "Q": c("cream", 5),      # plate warm rim
        "P": c("pink", 4),       # sakura pink dango
        "E": c("pink", 5),       # pink dango highlight
        "W": c("white", 5),      # white dango
        "U": c("white", 6),      # white dango highlight / steam wisp
        "g": c("moss", 3),       # matcha green dango
        "G": c("moss", 4),       # matcha dango highlight
        "s": c("straw", 4),      # bamboo skewer tip
        # Celadon teacup (yunomi) with green tea & wooden coaster
        "c": c("darkwood", 3),   # wooden coaster
        "t": c("midori", 2),     # celadon cup shadow
        "T": c("midori", 4),     # celadon glaze mid
        "A": c("midori", 6),     # celadon sunlit porcelain
        "M": c("green", 3),      # warm green tea inside cup
    }
    rows = [
        "................................",
        "..........................U.....",
        ".........................U......",
        "................................",
        "...rrrrrrrr.......oooooooooooooo",
        ".rrYHHHHHHYrr....oFFFFFFFFFFFFFo",
        ".rHHHHHHHHHHr...oFlQQQQQltAMMAto",
        ".rHHFFZZFFHHr...oFqEPWUgltATTATo",
        ".rHHFFFFFFHHr...oFqPEUWGsctTTTto",
        ".rRFFFFFFFFRr...oFqEPWUglcctttco",
        ".rrYRRRRRRYrr...oFlqqqqqsllllllo",
        "..raaaaaaaar....oFFFFFFFFFFFFFFo",
        "..rrrrrrrrrr....orrrrrrrrrrrrrro",
        "...SSSSSSSS.....oooooooooooooooo",
        ".................SSSSSSSSSSSSSS.",
        "................................",
    ]
    cv.grid(0, 0, rows, k)
    cv.save("jp-j03-tea-dango-cushion")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (matching j03 batch standard)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 260
    stage_box_h = 172
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Final Batch j03_b10 - Shrine Storytelling Micro-Props 10x 4x QA Sheet (fable-city)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (58, 78, 56, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (50, 68, 49, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 114, 78, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 114, 78, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 14
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 30),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_dropped_omikuji()
    gen_inari_offering_tray()
    gen_shrine_broom_leaves()
    gen_omamori_bell_set()
    gen_stone_cairns_3()
    gen_senbazuru_cranes()
    gen_water_bucket_ladle()
    gen_shrine_cat_path()
    gen_petal_stone_bowl()
    gen_tea_dango_cushion()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
