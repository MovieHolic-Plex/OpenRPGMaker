#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b10.

10 seasonal Japanese nature & vignette micro-props (all 32x16 px, 2x1, Class C),
strictly locked to harness/object-gen-v2/palettes/fable-city.json
(pv=0, av=0, #000000=0px, binary alpha 0/255, 100% unmanned).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

W, H = 32, 16


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int]] = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


def render_grid(
    rows: Sequence[str],
    legend: Mapping[str, tuple[str, int]],
    ramps: Mapping[str, Sequence[tuple[int, int, int]]],
) -> Image.Image:
    assert len(rows) == H, f"Expected {H} rows, got {len(rows)}"
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        assert len(row) == W, f"Row {y} width={len(row)} != {W}: {row!r}"
        for x, ch in enumerate(row):
            if ch in (".", " "):
                continue
            if ch not in legend:
                raise KeyError(f"Unmapped pixel token {ch!r} at ({x}, {y})")
            ramp_name, idx = legend[ch]
            r, g, b = ramps[ramp_name][idx]
            arr[y, x] = (r, g, b, 255)
    return Image.fromarray(arr, mode="RGBA")


def make_dango_matcha(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-dango-matcha-s: Spring tricolor hanami dango skewers on cedar dish + steaming matcha bowl."""
    legend = {
        "s": ("ink", 0),
        "o": ("wood", 0),
        "k": ("kuro", 0),
        # Cedar wooden dish
        "c": ("cedar", 2),
        "C": ("cedar", 4),
        "D": ("cedar", 5),
        "E": ("cedar", 6),
        "w": ("wood", 2),
        # Bamboo skewer stick
        "b": ("straw", 3),
        "B": ("straw", 5),
        # Pink dango ball
        "p": ("pink", 2),
        "P": ("pink", 4),
        "Q": ("pink", 5),
        # White dango ball
        "u": ("coolwhite", 3),
        "v": ("white", 4),
        "V": ("white", 6),
        # Matcha-green dango ball & frothy tea
        "g": ("foliage", 2),
        "G": ("foliage", 4),
        "M": ("foliage", 5),
        "L": ("foliage", 6),
        "f": ("green", 5),
        # Raku dark ceramic chawan bowl
        "r": ("kuro", 1),
        "R": ("kuro", 2),
        "T": ("kuro", 3),
        "H": ("stone", 4),
        "a": ("cha", 2),
        "A": ("cha", 4),
        # Steam wisps
        "~": ("white", 6),
        "^": ("coolwhite", 4),
    }
    rows = [
        "................................",
        ".......................~..^.....",
        "........................^..~....",
        ".......................~........",
        "....QP..VV..LM.........kHHRTk...",
        "..oQPPpVVVvLMMGo......kRMLfMGk..",
        ".oEDppCCuuCCggBBo....kTMMLLGMTr.",
        ".oCDCEQPCCVVCCLMCo...kRGGGGMGTr.",
        ".oCDQPPpVVVvLMMGDCo..kTHHRRRRTk.",
        ".oCCQPPpVVuvMGGgBBo...kRTAarRrk.",
        ".oCCCCppCCuuCCggCCCo..kRTaArRrk.",
        ".owcccccccccccccccwo...krRRRrk..",
        "..ooooooooooooooooo.....kkrkk...",
        "...sssssssssssssssss....kssskk..",
        ".........................sssss..",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_furin_strip(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-furin-strip-s: Painted glass Japanese summer wind chime resting beside red-bordered tanzaku strip."""
    legend = {
        "s": ("ink", 0),
        "n": ("navy", 0),
        "k": ("kuro", 0),
        # Glass bell body
        "g": ("glass", 1),
        "G": ("glass", 3),
        "B": ("glass", 4),
        "C": ("glass", 5),
        "H": ("glass", 6),
        "W": ("white", 6),
        "c": ("coolwhite", 4),
        # Red cord, painted goldfish & tanzaku red border
        "r": ("red", 1),
        "R": ("red", 3),
        "F": ("red", 4),
        "O": ("orange", 4),
        "Y": ("yellow", 4),
        # Wooden clapper bead & string
        "w": ("wood", 3),
        "t": ("straw", 4),
        "T": ("straw", 2),
        # Washi paper tanzaku & indigo calligraphy
        "p": ("cream", 4),
        "P": ("cream", 6),
        "V": ("white", 5),
        "i": ("navy", 2),
        "I": ("blue", 4),
    }
    rows = [
        "................................",
        ".......rF.......................",
        "......kRk.......................",
        ".....nCHHBn.....................",
        "....nHWWCCBGn...................",
        "...nHWCBBBBBGn...rrrrrrrrrrrr...",
        "...nHCBBFOOBGn..rFVVVVPPPPPPFr..",
        "...nCBBFFOYBGn..rVPPIPViPViPPr..",
        "...nGBBRFBBBGn..rFtPPPiPPIIPPr..",
        "...nGcBBBBBBgn.ttrVPPPViPViPPr..",
        "....nHcCCCCgntT..rPPPPPPPPPPpr..",
        "....ngHHccHgtT....rrrrrrrrrrrr..",
        ".....nnkwwknt.....ssssssssssss..",
        "......sssssss...................",
        "................................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_watermelon_slc(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-watermelon-slc: Two crisp red summer watermelon wedges on ceramic plate + tiny salt shaker."""
    legend = {
        "s": ("ink", 0),
        "k": ("kuro", 0),
        # Ceramic plate with sometsuke blue rim accents
        "c": ("coolwhite", 1),
        "C": ("coolwhite", 3),
        "P": ("coolwhite", 5),
        "W": ("white", 6),
        "b": ("blue", 3),
        # Watermelon flesh & seeds
        "m": ("maple", 2),
        "r": ("red", 2),
        "R": ("red", 3),
        "F": ("red", 4),
        "L": ("pink", 4),
        # Watermelon rind
        "y": ("cream", 5),
        "g": ("foliage", 1),
        "G": ("foliage", 3),
        "E": ("foliage", 4),
        # Salt shaker (silver cap, glass body, salt, red band)
        "t": ("steel", 1),
        "T": ("steel", 4),
        "S": ("steel", 6),
        "a": ("glass", 2),
        "A": ("glass", 5),
    }
    rows = [
        "................................",
        "........mr......................",
        ".......mFLr.....................",
        "......mFFkRr..mr................",
        ".....mFRFFRrmFLFr.......tSSt....",
        "...cCbFFkRRmFFkFRrCc...tSTTTt...",
        "..cWPPFRRRmFFRFFFRPWc..aAaaAa...",
        ".cWPyFFRRmFFkFFRkFRPWc.aAWWWa...",
        ".cWGyyRRmyFFFFFFFFRyWc.aRRRRa...",
        ".cPbEGyyymyyyyyyyyyPbc.aAWPCa...",
        "..cCCgGEGggGEGEGEGCCc..aAWCCa...",
        "...cccggggggggggggccc..tCCCCt...",
        ".....cccccccccccccc.....tttt....",
        "......ssssssssssssss....sssss...",
        "................................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_bug_cage_mini(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-bug-cage-mini: Classic green-lidded kid's summer insect cage and tiny red-ribboned straw hat."""
    legend = {
        "s": ("ink", 0),
        "f": ("foliage", 0),
        "w": ("wood", 0),
        # Green lid & base of insect cage
        "g": ("foliage", 2),
        "G": ("foliage", 4),
        "L": ("foliage", 5),
        "e": ("green", 4),
        # Clear flip-window & lattice cage body
        "W": ("white", 6),
        "c": ("glass", 2),
        "C": ("glass", 4),
        "A": ("glass", 5),
        "H": ("glass", 6),
        # Orange carrying strap & tiny twig inside
        "o": ("orange", 3),
        "O": ("orange", 5),
        "b": ("wood", 4),
        # Straw hat & red ribbon
        "t": ("straw", 1),
        "T": ("straw", 3),
        "S": ("straw", 4),
        "Y": ("straw", 5),
        "K": ("cream", 5),
        "r": ("red", 1),
        "R": ("red", 3),
        "F": ("red", 4),
    }
    rows = [
        "................................",
        ".....oOOOOo.....................",
        "....o......o....................",
        "...fOLLeeLLOf.......tYYSt.......",
        "..fGLLeWWeLLGf.....tKYYYSTt.....",
        "..fggggggggggf.....tYYYYSTt.....",
        "..fHAcCAcCAcCf.....tSYYSTTt.....",
        "..fHAcCAbCAcCfo...trFFRRRRrt....",
        "..fcAcCbccAccfo.tTSYYSSTTRFrTt..",
        "..fcAccbcCAccfo.tKYYYSSSSSRFTt..",
        "..fGLLLLLLLLGf..tTSSSSTTTTTTrTt.",
        "...ffffffffff....twtttttttttwt..",
        "....ssssssssss....wwwwwwwwwww...",
        "...................sssssssssss..",
        "................................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_maple_chestnut(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-maple-chestnut: Glossy brown autumn chestnuts and scarlet maple leaves in a woven bamboo tray."""
    legend = {
        "s": ("ink", 0),
        "w": ("darkwood", 0),
        # Woven bamboo zaru tray
        "z": ("cedar", 1),
        "Z": ("cedar", 3),
        "t": ("straw", 2),
        "T": ("straw", 3),
        "S": ("straw", 4),
        "Y": ("straw", 5),
        # Glossy brown chestnuts (kuri)
        "d": ("darkwood", 2),
        "D": ("darkwood", 4),
        "b": ("wood", 3),
        "B": ("wood", 5),
        "W": ("cream", 6),
        "c": ("cedar", 5),
        # Scarlet, crimson & amber momiji maple leaves
        "m": ("maple", 1),
        "M": ("maple", 3),
        "R": ("red", 3),
        "F": ("red", 4),
        "o": ("orange", 2),
        "O": ("orange", 4),
        "G": ("yellow", 4),
    }
    rows = [
        "................................",
        "..................F...F.........",
        ".......w.........mFRMFRm........",
        "....zYSwSYSTTTTTmMFFFRFMmTZz....",
        "...zYSwWDdwTwDdwTmFRRFFMmOGZz...",
        "..zYStwBBDdwWBBdwTtmMRmMoGGOZz..",
        "..zTtwdcccdwdBBcdwtmFFRMoOOoZz..",
        "..zTtwwwwwwdWBBdwwtFRFFRmooTZz..",
        "..zSTtTSTTwddccdwwtmmFRmTtTSZz..",
        "...zYSSTTTTwwwwwwTTTmMmTTTSZz...",
        "....zzYYYYSSSSSSSSYYYYYYYSzz....",
        ".....zzzzzZZZZZZZZZZZZzzzzz.mFm.",
        ".......wwwwwwwwwwwwwwwwww...mRm.",
        "........ssssssssssssssssss...ss.",
        "................................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_yakiimo_bag(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-yakiimo-bag-s: Steaming golden roasted sweet potato split in brown paper bag + warm coffee can."""
    legend = {
        "s": ("ink", 0),
        "w": ("darkwood", 0),
        "k": ("steel", 0),
        # Steam wisps
        "~": ("white", 6),
        "^": ("coolwhite", 4),
        # Brown kraft paper bag + red print accent
        "p": ("earth", 0),
        "P": ("cedar", 3),
        "B": ("cedar", 4),
        "L": ("cedar", 5),
        "E": ("cedar", 6),
        "r": ("red", 2),
        "R": ("red", 3),
        "F": ("red", 4),
        # Roasted purple-crimson yakiimo skin & golden flesh
        "m": ("maple", 0),
        "M": ("maple", 2),
        "K": ("brick", 2),
        "o": ("orange", 3),
        "O": ("orange", 4),
        "Y": ("yellow", 4),
        "G": ("yellow", 5),
        # Warm canned coffee
        "a": ("steel", 2),
        "A": ("steel", 4),
        "S": ("steel", 6),
        "c": ("darkwood", 2),
        "C": ("cedar", 2),
    }
    rows = [
        "................................",
        "..............~..^..............",
        "...............^..~.............",
        "..............~........kSSAk....",
        ".......................kSAaSk...",
        "...pppppppppp.mMMMm....wCCccw...",
        "..pELLLLLLLpEpMYYGKMm..wYGYYw...",
        ".pELBBrrBBLpEMOGGGGOMm.wOYOow...",
        ".pEBBRFFRBBpEMOGGYGKMmmwBCCcw...",
        ".pELBBrrBBLpEpMKOOOKMm.wCCccw...",
        ".pEBBBBBBBBpEpmMMMMMm..wFRRrw...",
        "..pPPPPPPPPpp..mmmmm...wFRRrw...",
        "...ppppppppp...sssss...kAAAAk...",
        "....ssssssssss..........kkkk....",
        "........................sssss...",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_mittens_cocoa(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-mittens-cocoa: Cozy red knit winter mittens laid beside a steaming ceramic mug of hot cocoa."""
    legend = {
        "s": ("ink", 0),
        "r": ("red", 0),
        "n": ("navy", 0),
        # Steam & marshmallows
        "~": ("white", 6),
        "^": ("coolwhite", 4),
        # Fluffy cream knit cuffs
        "c": ("cream", 2),
        "C": ("cream", 4),
        "K": ("cream", 6),
        # Red knit mittens
        "m": ("maple", 2),
        "R": ("red", 2),
        "F": ("red", 3),
        "L": ("red", 4),
        # Ceramic mug & rich hot cocoa
        "w": ("coolwhite", 2),
        "W": ("coolwhite", 5),
        "b": ("blue", 2),
        "B": ("blue", 4),
        "H": ("blue", 5),
        "d": ("darkwood", 2),
        "D": ("wood", 3),
    }
    rows = [
        "................................",
        "......................~..^......",
        ".......................^..~.....",
        "......................~.........",
        "...cKKKc.............nWWWWWWn...",
        "..cKCKCKc..cKKKc....nWdd~dDdWn..",
        "..rLLLLLr.cKCKCKc...nWWdDD~dWn..",
        "..rLF~FLrr.rLLLLLr..nHWWWWWWwnWn",
        "..rLL~LLFLrRLLLLLr..nHBHBBbn..Wn",
        "..rFFLFFFLrmRL~LLr..nKKKKKCcn.Wn",
        "..rmFFFRrrrmL~LFFr..nHBBBBbn.wWn",
        "...rrrrr..rRFFFFmr..nHBBBBbn.nn.",
        "....sssss..rmmmmr....nwwwwwn....",
        "............rrrr......nnnnn.....",
        "............sssss.....ssssss....",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_yukiusagi_mini(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-yukiusagi-mini: Tiny white snow-rabbit with red berry eyes on leaf platter + crimson camellia."""
    legend = {
        "s": ("ink", 0),
        "f": ("foliage", 0),
        # Evergreen bamboo/camellia leaf platter & ears
        "g": ("foliage", 1),
        "G": ("foliage", 3),
        "L": ("foliage", 4),
        "E": ("green", 4),
        # Snow rabbit body (yukiusagi)
        "n": ("coolwhite", 0),
        "c": ("coolwhite", 2),
        "C": ("coolwhite", 4),
        "w": ("white", 4),
        "W": ("white", 6),
        # Red berry eyes & crimson camellia blossom
        "m": ("maple", 0),
        "M": ("maple", 2),
        "r": ("red", 2),
        "R": ("red", 3),
        "F": ("red", 4),
        "P": ("pink", 4),
        # Golden camellia stamens
        "O": ("orange", 4),
        "Y": ("yellow", 5),
    }
    rows = [
        "................................",
        "................................",
        "..........fELf........mFFm......",
        "........nWWELGf.....mFPFFRMm....",
        "......nWWWWEEWWn...fMFFRFFFMf...",
        ".....nWWWWWWWWWWn.fLmFRYYRFmLf..",
        "....nWWWWWWWWWWWCnfgMFRYOYRMgf..",
        "...fGWFWWWFWWWWWCCggmFFRFFRMm...",
        "..fGLLWWWWWWWWCCCWcgmMRFFRMmgf..",
        ".fGLLLcwWWWWCCCCCcnGgmmRRmmGLGf.",
        "..fGGGccnnnnnnnnnGGGGgGGGGgGGf..",
        "...fffggGGGGGGGGGGGGGGggggfff...",
        ".....ffffffffffffffffffffff.....",
        "......sssssssssssssssssssss.....",
        "................................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


def make_kagamimochi(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-kagamimochi-s: Traditional New Year two-tier white kagami-mochi with tangerine + festive mikan."""
    legend = {
        "s": ("ink", 0),
        "w": ("wood", 0),
        "n": ("coolwhite", 0),
        # Daidai & mikan tangerines + citrus leaf
        "o": ("orange", 1),
        "O": ("orange", 3),
        "T": ("orange", 4),
        "Y": ("yellow", 4),
        "G": ("foliage", 4),
        "L": ("foliage", 5),
        "g": ("foliage", 2),
        # Two-tier white mochi
        "c": ("coolwhite", 2),
        "C": ("coolwhite", 4),
        "v": ("white", 4),
        "W": ("white", 6),
        # Shihobeni red-white paper & hinoki cypress sanbo stand
        "r": ("red", 1),
        "R": ("red", 3),
        "F": ("red", 4),
        "h": ("cedar", 3),
        "H": ("cedar", 5),
        "K": ("cedar", 6),
        "M": ("yellow", 5),
    }
    rows = [
        "................................",
        "..........oTYoLL................",
        ".........oYTTOoG................",
        "..........oOOo..................",
        "........nWWWWWWn................",
        ".......nWWWWWWWWn...............",
        ".......ncCCCCCCcn...rFMFr.......",
        ".....nWWWWWWWWWWWWn.rFMRr..oGo..",
        "....nWWWWWWWWWWWWWWn.rMr.oYTTOo.",
        "....ncWWWWvvvWWWWWcn..M..oTTTOo.",
        "...gGLccccccccccccLGg....oOOOo..",
        "....wFRWWWWWWWWWWFRw......ooo...",
        ".....wKHHHHHHHHHHKw.......ssss..",
        "......wHHhwwwwhHHw..............",
        "......wwwwwwwwwwww..............",
        ".......sssssssssss..............",
    ]
    return render_grid(rows, legend, ramps)


def make_pressed_book(ramps: Mapping[str, Sequence[tuple[int, int, int]]]) -> Image.Image:
    """jp-j20-pressed-book-s: Open botanical nature notebook pressing pink sakura flower + pinecone & acorn."""
    legend = {
        "s": ("ink", 0),
        "d": ("darkwood", 0),
        # Book cover & cream pages
        "b": ("darkwood", 2),
        "B": ("wood", 3),
        "c": ("cream", 2),
        "C": ("cream", 4),
        "P": ("cream", 5),
        "W": ("cream", 6),
        "t": ("stone", 2),
        # Red ribbon bookmark
        "r": ("red", 2),
        "R": ("red", 4),
        # Pressed pink sakura flower & golden leaf
        "p": ("pink", 2),
        "F": ("pink", 4),
        "Q": ("pink", 5),
        "g": ("foliage", 3),
        "Y": ("yellow", 4),
        "O": ("orange", 4),
        # Pinecone & acorns
        "k": ("darkwood", 1),
        "K": ("darkwood", 3),
        "w": ("wood", 2),
        "A": ("cedar", 4),
        "H": ("cedar", 5),
        "L": ("cream", 5),
    }
    rows = [
        "................................",
        "................................",
        "......................dkd.......",
        "..dddddddd.dddddddd..dKAKd......",
        ".dBWWWWWWPcPWWWWWWBd.dHAHkd.....",
        ".dBWPFQFPWcPWtttWWBddAKAKAd.....",
        ".dBWPQFQPWcPWWYOttBddKHAHKd.d...",
        ".dBWPFpFPWcPWtOYWWBd.dAKAd.dkKd.",
        ".dBWWPgPWWcPWtttWWBd.dKHKddkKkKd",
        ".dBWWWPgWWcPWWWWWWBd..ddd.dLAHHd",
        ".dBCCCCCCCcCCCCCCCBd..sss.dAHHAd",
        ".dbccccccccrccccccbd......dAAwd.",
        "..ddddddddrRddddddd........ddd..",
        "...sssssssrRssssssss.......sss..",
        "..........s.....................",
        "................................",
    ]
    return render_grid(rows, legend, ramps)


SPECS: list[tuple[str, object]] = [
    ("jp-j20-dango-matcha-s", make_dango_matcha),
    ("jp-j20-furin-strip-s", make_furin_strip),
    ("jp-j20-watermelon-slc", make_watermelon_slc),
    ("jp-j20-bug-cage-mini", make_bug_cage_mini),
    ("jp-j20-maple-chestnut", make_maple_chestnut),
    ("jp-j20-yakiimo-bag-s", make_yakiimo_bag),
    ("jp-j20-mittens-cocoa", make_mittens_cocoa),
    ("jp-j20-yukiusagi-mini", make_yukiusagi_mini),
    ("jp-j20-kagamimochi-s", make_kagamimochi),
    ("jp-j20-pressed-book-s", make_pressed_book),
]


def add_1x_insets_to_sheet(sheet_src: Path, sprites: Sequence[Path], out_path: Path, cols: int = 5, cell_size: int = 220) -> None:
    """Overlay crisp 1x pixel-art inset boxes onto the 4x QA contact sheet generated by objectgen_v2.cli sheet."""
    canvas = Image.open(sheet_src).convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    for i, sp in enumerate(sprites):
        c, r = i % cols, i // cols
        x0, y0 = c * cell_size, r * cell_size
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        pad = 6
        box_w, box_h = w + pad * 2, h + pad * 2
        bx1 = x0 + cell_size - 12
        bx0 = bx1 - box_w
        by0 = y0 + 28
        by1 = by0 + box_h
        draw.rectangle([bx0, by0, bx1, by1], fill=(24, 28, 36, 255), outline=(88, 98, 120, 255))
        canvas.alpha_composite(im, (bx0 + pad, by0 + pad))
    canvas.save(out_path)


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, builder in SPECS:
        img = builder(ramps)
        assert img.size == (W, H), f"{item_id}: bad size {img.size}"
        out = PIECES_DIR / f"{item_id}.png"
        img.save(out)
        print(f"Generated {out.relative_to(REPO_ROOT)} ({W}x{H})")

    qa_sheet = BATCH_DIR / "qa-sheet-1.png"
    if qa_sheet.exists():
        sprites = sorted(p for p in PIECES_DIR.glob("*.png") if not p.stem.endswith("-x4"))
        add_1x_insets_to_sheet(qa_sheet, sprites, PREVIEW_PATH)
        qa_sheet.unlink()
        print(f"Updated {PREVIEW_PATH.relative_to(REPO_ROOT)} (4x + 1x inset)")


if __name__ == "__main__":
    main()
