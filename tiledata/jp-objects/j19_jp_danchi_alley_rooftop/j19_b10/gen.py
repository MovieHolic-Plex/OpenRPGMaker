#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b10.

Generates 10 Japanese residential / danchi / alley / rooftop micro-props
(all 32x16 px, 2x1 tiles, Class C) locked 100% to fable-city.json with
binary alpha (0 or 255) and zero #000000 pixels.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden")
    return (r, g, b, 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, colors in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in colors]
    return ramps


def render_grid(
    rows: Sequence[str],
    cmap: Mapping[str, tuple[int, int, int, int]],
    name: str,
) -> Image.Image:
    if len(rows) != 16:
        raise ValueError(f"{name}: expected 16 rows, got {len(rows)}")
    arr = np.zeros((16, 32, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        if len(row) != 32:
            raise ValueError(f"{name} row {y}: expected 32 cols, got {len(row)} ({row!r})")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise KeyError(f"{name} ({x},{y}): unmapped symbol {ch!r}")
            arr[y, x] = cmap[ch]
    return Image.fromarray(arr, mode="RGBA")


def build_sprites(ramps: Mapping[str, Sequence[tuple[int, int, int, int]]]) -> dict[str, Image.Image]:
    sprites: dict[str, Image.Image] = {}

    # 1. jp-j19-watering-can: 초록 물뿌리개와 작은 꽃삽
    cmap_1 = {
        "s": ramps["asphalt"][1],
        "G": ramps["green"][0],
        "g": ramps["green"][2],
        "m": ramps["green"][3],
        "l": ramps["green"][4],
        "h": ramps["green"][5],
        "t": ramps["teal"][0],
        "w": ramps["glass"][5],
        "B": ramps["yellow"][1],
        "b": ramps["yellow"][3],
        "y": ramps["cream"][5],
        "S": ramps["steel"][1],
        "a": ramps["steel"][3],
        "c": ramps["steel"][5],
        "C": ramps["steel"][6],
        "W": ramps["wood"][1],
        "u": ramps["cedar"][3],
        "U": ramps["cedar"][5],
        "e": ramps["soil"][1],
        "E": ramps["soil"][3],
    }
    #         01234567890123456789012345678901
    rows_1 = [
        "................................",  # 0
        "............GGGGGG..............",  # 1
        "..BBB......GhlmmmlG.............",  # 2
        ".BybyB....GhG....GlG............",  # 3
        ".BbByGG..GGGGGGGG.GlG...........",  # 4
        "..BBGhlGGhllllmmlG.GlG.....WWW..",  # 5
        "....GhlmGhlttwtllG.GlG....WUUuW.",  # 6
        ".....GhlmGhllllmmG.GlG...WUUuW..",  # 7
        "......GhlmGGGGGGGGGlG...SWBuW...",  # 8
        ".......GhlllmmmmgggG...SCCcaS...",  # 9
        ".......GhhlllmmmmgG...SCccaaS...",  # 10
        ".......GhllllmmmmgG..SCcaaaS.eE.",  # 11
        "........GhlllmmmgG...SSaaaS.eEe.",  # 12
        "........sGGGGGGGGss..ssSSSSssess",  # 13
        ".........sssssssss.....sssss....",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-watering-can"] = render_grid(rows_1, cmap_1, "jp-j19-watering-can")

    # 2. jp-j19-cat-bowls-pr: 길고양이 사료·물 도자기 그릇 쌍
    cmap_2 = {
        "s": ramps["pavement"][0],
        "M": ramps["stone"][1],
        "d": ramps["cream"][1],
        "n": ramps["stone"][3],
        "p": ramps["cream"][5],
        "P": ramps["white"][5],
        "t": ramps["concrete"][2],
        "R": ramps["brick"][1],
        "r": ramps["pink"][3],
        "k": ramps["pink"][4],
        "W": ramps["white"][6],
        "w": ramps["white"][4],
        "v": ramps["white"][2],
        "K": ramps["wood"][2],
        "f": ramps["cha"][4],
        "F": ramps["orange"][4],
        "B": ramps["tile"][1],
        "b": ramps["blue"][3],
        "c": ramps["blue"][4],
        "q": ramps["coolwhite"][2],
        "Q": ramps["coolwhite"][5],
        "a": ramps["glass"][3],
        "A": ramps["glass"][5],
        "g": ramps["glass"][6],
    }
    #         01234567890123456789012345678901
    rows_2 = [
        "................................",  # 0
        "................................",  # 1
        "......RRRRRR.......BBBBBB.......",  # 2
        ".....RWwFfKwR.....BQqAAaaB......",  # 3
        "....RWKfFKfKwR...BQgWgAAaaB.....",  # 4
        "...MRWfKFfFKvRMMMBQAggAAaqBM....",  # 5
        "..MPPRwKfFKwvRPtPBQqaAAaaqBPnM..",  # 6
        "..MPtRRRRRRRRRPpPPBBBBBBBBBpPM..",  # 7
        "..MPpRWwrrkrvRPpPBQqcbbbcqBpPM..",  # 8
        "..MPtRwwkrrkvRPtPBQqccbbcqBtPM..",  # 9
        "..MPppRWwwwwvddpPpBQQqqqqBdpPM..",  # 10
        "..MPptdRRRRRRddpPtdBBBBBBdddPM..",  # 11
        "..MPpppddddddpPpPppdddddddppPM..",  # 12
        "...MnnnnnnnnnnnnnnnnnnnnnnnnM...",  # 13
        "....ssssssssssssssssssssssssss..",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-cat-bowls-pr"] = render_grid(rows_2, cmap_2, "jp-j19-cat-bowls-pr")

    # 3. jp-j19-laundry-bsk-p: 빨래바구니와 알록달록 빨래집게
    cmap_3 = {
        "s": ramps["asphalt"][1],
        "B": ramps["blue"][0],
        "D": ramps["blue"][1],
        "b": ramps["blue"][3],
        "c": ramps["blue"][4],
        "C": ramps["blue"][5],
        "h": ramps["navy"][1],
        "T": ramps["stone"][1],
        "W": ramps["white"][6],
        "w": ramps["white"][4],
        "v": ramps["white"][2],
        "k": ramps["pink"][4],
        "K": ramps["pink"][5],
        "r": ramps["red"][4],
        "R": ramps["red"][1],
        "y": ramps["yellow"][4],
        "Y": ramps["yellow"][1],
        "g": ramps["green"][4],
        "G": ramps["green"][1],
        "S": ramps["steel"][6],
        "q": ramps["coolwhite"][3],
    }
    #         01234567890123456789012345678901
    rows_3 = [
        "................................",  # 0
        "......TTTTTTTTT.................",  # 1
        ".....TWWWWWWwwvT................",  # 2
        "....TWwwwwvvvvvTT...............",  # 3
        "..BBTTKKKKkkkkkRrYBB............",  # 4
        ".BCcBTKkkkkkkkwRrYbCB.RR.YY.GG..",  # 5
        ".BCDBCCCCCCCCCCrSyBCDBRrRYyYGgG.",  # 6
        "..BBCCCCCCCCCCCCccBB..RSRYSYGSG.",  # 7
        "...BCcbbbbbbbbbbcDB...TTTTTTTT..",  # 8
        "...BCbhbhbhbhbhbcDB...TWWwwwqT..",  # 9
        "...BCbhbhbhbhbhbcDB...TWwhwhqT..",  # 10
        "....BbbbbbbbbbbbDB....TwwqqqqT..",  # 11
        "....BCcccccccccCDB.....TTTTTT...",  # 12
        "....sBBBBBBBBBBBBss....sssssss..",  # 13
        ".....sssssssssssss..............",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-laundry-bsk-p"] = render_grid(rows_3, cmap_3, "jp-j19-laundry-bsk-p")

    # 4. jp-j19-milk-carrier: 빨간 철제 바구니 유리 우유병 3개
    cmap_4 = {
        "s": ramps["asphalt"][1],
        "R": ramps["red"][0],
        "d": ramps["red"][2],
        "r": ramps["red"][3],
        "l": ramps["red"][4],
        "L": ramps["red"][5],
        "S": ramps["steel"][2],
        "m": ramps["steel"][5],
        "G": ramps["glass"][2],
        "g": ramps["glass"][5],
        "a": ramps["glass"][6],
        "W": ramps["white"][6],
        "w": ramps["white"][5],
        "q": ramps["coolwhite"][3],
        "B": ramps["blue"][1],
        "b": ramps["blue"][4],
        "C": ramps["blue"][5],
        "P": ramps["pink"][1],
        "p": ramps["pink"][4],
        "K": ramps["pink"][5],
        "Y": ramps["yellow"][1],
        "y": ramps["yellow"][4],
        "E": ramps["yellow"][5],
        "c": ramps["cream"][4],
        "n": ramps["cedar"][5],
    }
    #         01234567890123456789012345678901
    rows_4 = [
        "................................",  # 0
        ".......SmmmmmmLLLLmmmmmmS.......",  # 1
        "......SmBBBS..PPPP..SYYYYm......",  # 2
        ".....SmBCbbB..PKKpP.YEEyYmS.....",  # 3
        ".....S.BbbbB..PpppP.YyyyY.S.....",  # 4
        ".....R.GaagG..GaagG.GaagG.R.....",  # 5
        ".....RlGagGG..GagGG.GagGGdR.....",  # 6
        ".....RlGWwqG..GWwqG.GWcnGdR.....",  # 7
        ".....RLLLLLrrrLLLLrrLLLLLrR.....",  # 8
        ".....RlGWwwqRRGWwwqRGWccnGR.....",  # 9
        ".....RlGWwwqRRGWwwqRGWccnGR.....",  # 10
        ".....RdGWwqGRRGWwqGRGWcnGdR.....",  # 11
        ".....RrrrrrrdrrrrrrdrrrrrdR.....",  # 12
        ".....sRRRRRRRRRRRRRRRRRRRRss....",  # 13
        "......sssssssssssssssssssss.....",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-milk-carrier"] = render_grid(rows_4, cmap_4, "jp-j19-milk-carrier")

    # 5. jp-j19-futon-beater: 등나무 이불털이개(후톤타타키)·슬리퍼
    cmap_5 = {
        "s": ramps["asphalt"][1],
        "W": ramps["wood"][1],
        "w": ramps["cedar"][3],
        "c": ramps["cedar"][5],
        "C": ramps["straw"][5],
        "r": ramps["red"][3],
        "R": ramps["red"][1],
        "T": ramps["teal"][0],
        "d": ramps["teal"][1],
        "t": ramps["teal"][2],
        "m": ramps["teal"][3],
        "l": ramps["teal"][4],
        "L": ramps["teal"][5],
    }
    #         01234567890123456789012345678901
    rows_5 = [
        "................................",  # 0
        "................................",  # 1
        ".....WWWW.......................",  # 2
        "....WCccwW......................",  # 3
        "..WWWC..wWWW.............TTTT...",  # 4
        ".WCcwW..WCcwW......TTTT.TLLlmT..",  # 5
        ".WC..WccW..wW.....TLLlmTTLllmmT.",  # 6
        ".WwccW..WccwW....TLllmmTTdddddT.",  # 7
        "..WWWWccWWWW.....TdddddTTdmmmtT.",  # 8
        "....WC..rRW......TdmmmtTTtmtttT.",  # 9
        ".....WwwrRcwW....TtmtttTTttttT..",  # 10
        "......WWsWCcwW...TttttTT.TTTTss.",  # 11
        "..........WWCcwW..TTTTss..ssss..",  # 12
        "...........sWWWWs..ssss.........",  # 13
        ".............ssss...............",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-futon-beater"] = render_grid(rows_5, cmap_5, "jp-j19-futon-beater")

    # 6. jp-j19-paper-bundle: 끈으로 십자 묶은 신문지·골판지 묶음
    cmap_6 = {
        "s": ramps["asphalt"][1],
        "N": ramps["stone"][1],
        "g": ramps["concrete"][3],
        "b": ramps["blue"][3],
        "o": ramps["orange"][4],
        "p": ramps["pink"][4],
        "w": ramps["white"][3],
        "l": ramps["white"][4],
        "L": ramps["white"][5],
        "W": ramps["white"][6],
        "q": ramps["white"][1],
        "K": ramps["wood"][1],
        "k": ramps["wood"][2],
        "c": ramps["cedar"][3],
        "C": ramps["cedar"][4],
        "e": ramps["cedar"][5],
        "E": ramps["cedar"][6],
        "t": ramps["cream"][4],
        "r": ramps["red"][3],
    }
    #         01234567890123456789012345678901
    rows_6 = [
        "................................",  # 0
        "................................",  # 1
        "..NNNNNNNNNNNNNN................",  # 2
        "..NLLbbgggWLLlgN................",  # 3
        "..NLllgLgWWWLllN..KKKKKKKKKKKK..",  # 4
        "..NWWWWWWqWWWWWN..KEeeCeWttCeK..",  # 5
        "..NLllgLgWWWLlpN..KeCkkkWCrCeK..",  # 6
        "..NLLLLLLLWLLLLN..KWWWWqWWWWWK..",  # 7
        "..NNNNNNNNWNNNNN..KeCCCCWCcCcK..",  # 8
        "..NlllllllWllllN..KKKKKKKKKKKK..",  # 9
        "..NgggggggWgoooN..KeCeCeWCeCeK..",  # 10
        "..NwwwwwwwWlwwwN..KkCkCkWCkCkK..",  # 11
        "..NgggggggWggggN..KcCcCcWCcCcK..",  # 12
        "..NNNNNNNNNNNNNNs.KKKKKKKKKKKKs.",  # 13
        "...ssssssssssssss..ssssssssssss.",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-paper-bundle"] = render_grid(rows_6, cmap_6, "jp-j19-paper-bundle")

    # 7. jp-j19-katori-buta-s: 도자기 돼지 모기향(카토리부타)·부채
    cmap_7 = {
        "s": ramps["asphalt"][1],
        "S": ramps["steel"][2],
        "m": ramps["steel"][5],
        "P": ramps["stone"][1],
        "W": ramps["white"][6],
        "w": ramps["white"][5],
        "l": ramps["white"][3],
        "v": ramps["white"][2],
        "b": ramps["blue"][3],
        "B": ramps["blue"][4],
        "H": ramps["foliage"][0],
        "g": ramps["foliage"][4],
        "G": ramps["foliage"][5],
        "o": ramps["orange"][5],
        "r": ramps["red"][3],
        "R": ramps["red"][4],
        "q": ramps["coolwhite"][4],
        "Q": ramps["coolwhite"][5],
        "t": ramps["teal"][4],
        "K": ramps["wood"][2],
        "c": ramps["straw"][3],
        "C": ramps["straw"][5],
    }
    #         01234567890123456789012345678901
    rows_7 = [
        "................................",  # 0
        ".......SSmmS....................",  # 1
        "......S..PPWS.PP................",  # 2
        ".....PPPPWWlPPWlP.Q.............",  # 3
        "....PWWWBbWWWWwlP..q.PPPPPP.....",  # 4
        "...PWWWWbBbWWWWWWPP.PWWWRrWP....",  # 5
        "...PWWWbbWWWWWWWWlP.PWWRrrWWP...",  # 6
        "...PWWWWWWWWWWHHHwPPWWttRttWP...",  # 7
        "...PWWwwwwwwwWHGgHwPWWtWWWcWP...",  # 8
        "...PWwwwwllllwHGoHwPWWWcCcWWP...",  # 9
        "....PllllvvvvvwHgglP.PWcccWKK...",  # 10
        "....PPvvvvvvvPPPPPs..PPPPPKCcK..",  # 11
        ".....PPPsPPPss........ssss.KCcK.",  # 12
        ".....ssssssss...............KKs.",  # 13
        "................................",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-katori-buta-s"] = render_grid(rows_7, cmap_7, "jp-j19-katori-buta-s")

    # 8. jp-j19-roof-padlock: 옥상 쇠자물쇠·열쇠고리·분필
    cmap_8 = {
        "s": ramps["asphalt"][1],
        "S": ramps["steel"][1],
        "a": ramps["steel"][3],
        "m": ramps["steel"][5],
        "M": ramps["steel"][6],
        "Y": ramps["yellow"][0],
        "d": ramps["yellow"][2],
        "y": ramps["yellow"][3],
        "l": ramps["yellow"][4],
        "L": ramps["yellow"][5],
        "C": ramps["white"][0],
        "q": ramps["coolwhite"][2],
        "W": ramps["white"][6],
        "w": ramps["white"][5],
        "B": ramps["blue"][1],
        "b": ramps["blue"][4],
        "k": ramps["blue"][5],
        "R": ramps["red"][0],
        "r": ramps["red"][2],
        "e": ramps["red"][3],
        "E": ramps["red"][4],
        "h": ramps["red"][5],
    }
    #         01234567890123456789012345678901
    rows_8 = [
        "................................",  # 0
        "................................",  # 1
        "....SSSSSS............SSSSSS....",  # 2
        "...SMMmmmaS..SSmmS...SMmSSmaS...",  # 3
        "...SMaSSamS.SMa..mS..SMmmmmMS...",  # 4
        "...SMa..amS.SMa..mSS.RSMMMMSR...",  # 5
        "..YYYYYYYYYY.SSmmSMMSRhEEeeerR..",  # 6
        "..YLLlllllyY.BBkBSMaSRhEWWeerR..",  # 7
        "..YyyyyyyydY.BkbBSmMSRhEeWWerR..",  # 8
        "..YlllYYllyY.BBBB.SSsRhEEeWWrR..",  # 9
        "..YyyyYYyydY..sss....RhEEeeerR..",  # 10
        "..YlllyyyydY.CCCCCCC.RhEEeeerR..",  # 11
        "..YdddddddyY.CWWWWWqCRSMmmmMSR..",  # 12
        "..sYYYYYYYYssCCCCCCCssRRRRRRRss.",  # 13
        "...sssssssss..sssssss..ssssssss.",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-roof-padlock"] = render_grid(rows_8, cmap_8, "jp-j19-roof-padlock")

    # 9. jp-j19-cactus-pot-s: 창틀 미니 선인장·나팔꽃 화분 쌍
    cmap_9 = {
        "s": ramps["asphalt"][1],
        "P": ramps["pink"][2],
        "p": ramps["pink"][4],
        "K": ramps["pink"][5],
        "y": ramps["yellow"][5],
        "W": ramps["white"][6],
        "F": ramps["foliage"][0],
        "d": ramps["foliage"][2],
        "g": ramps["foliage"][4],
        "G": ramps["foliage"][5],
        "h": ramps["foliage"][6],
        "c": ramps["cream"][5],
        "E": ramps["soil"][1],
        "e": ramps["soil"][2],
        "R": ramps["brick"][0],
        "a": ramps["brick"][2],
        "r": ramps["brick"][3],
        "t": ramps["brick"][4],
        "T": ramps["brick"][5],
        "l": ramps["brick"][6],
        "B": ramps["blue"][0],
        "u": ramps["blue"][2],
        "b": ramps["blue"][3],
        "m": ramps["blue"][4],
        "M": ramps["blue"][5],
        "q": ramps["coolwhite"][4],
        "n": ramps["green"][3],
        "N": ramps["green"][4],
    }
    #         01234567890123456789012345678901
    rows_9 = [
        "................................",  # 0
        ".......PKpP........BBmB.........",  # 1
        "......FFyGFF......BmWWmB.PPpP...",  # 2
        ".....FGhcGdGF....FBmMmmBFpKWKp..",  # 3
        ".....FGgGGdGF...FNNnBBnNGFpKpP..",  # 4
        "....RFGgcdgGFR..FNnNggNNnGFnF...",  # 5
        "...RllFGgdGFtrR..FngFFgnnGF.....",  # 6
        "..RTllEeGdeEttrR..BMmNFnFMB.....",  # 7
        "...RTtteEEettrR..BMmEeNneEmB....",  # 8
        "...RRRRRRRRRRRR..BMMmmmmmmmB....",  # 9
        "....RTtttttrrR....BMqqqqqquB....",  # 10
        "....RTtttttrrR....BMmmbbbbuB....",  # 11
        "...RRTttrrrrrRR...BMmmbbbbuB....",  # 12
        "...RaaaaaaaaaaRs...BBBBBBBBs....",  # 13
        "....sssssssssss.....ssssssss....",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-cactus-pot-s"] = render_grid(rows_9, cmap_9, "jp-j19-cactus-pot-s")

    # 10. jp-j19-meter-wrench: 배관 스패너·절연테이프·손전등
    cmap_10 = {
        "s": ramps["asphalt"][1],
        "S": ramps["steel"][0],
        "d": ramps["steel"][2],
        "a": ramps["steel"][3],
        "m": ramps["steel"][5],
        "M": ramps["steel"][6],
        "R": ramps["red"][0],
        "r": ramps["red"][2],
        "e": ramps["red"][3],
        "E": ramps["red"][4],
        "h": ramps["red"][5],
        "K": ramps["kuro"][0],
        "k": ramps["kuro"][1],
        "v": ramps["kuro"][2],
        "V": ramps["kuro"][3],
        "n": ramps["kuro"][5],
        "c": ramps["cream"][4],
        "C": ramps["cream"][5],
        "Y": ramps["yellow"][0],
        "u": ramps["yellow"][2],
        "y": ramps["yellow"][3],
        "l": ramps["yellow"][4],
        "L": ramps["yellow"][5],
        "g": ramps["glass"][5],
        "G": ramps["glass"][6],
        "W": ramps["white"][6],
    }
    #         01234567890123456789012345678901
    rows_10 = [
        "................................",  # 0
        "................................",  # 1
        "..SSSSS..................SSSS...",  # 2
        ".SMMMmaS...........YYYYYSMmgGS..",  # 3
        ".SS..amSS.........YLLLLlSaGWWgS.",  # 4
        ".SS..SdMRRR.......YLvvllSaGWWgS.",  # 5
        ".SMmmadmhEERRR....YlllluSdGggdS.",  # 6
        "..SSSSS.REEEhERR..YyyuuuSddgdS..",  # 7
        ".........RrrEEemR..YYYYYYSSSSs..",  # 8
        "..........ssRrrrR.KKKKKKKssss...",  # 9
        "............sRRRsKnVVcccVK......",  # 10
        ".................KVVcsscvK......",  # 11
        ".................KkvVVVvkK......",  # 12
        "..................KKKKKKKs......",  # 13
        "...................sssssss......",  # 14
        "................................",  # 15
    ]
    sprites["jp-j19-meter-wrench"] = render_grid(rows_10, cmap_10, "jp-j19-meter-wrench")

    return sprites


def build_preview_4x_with_insets(sprites_order: Sequence[Path], out_path: Path) -> None:
    """Enhance contact sheet with 4x nearest-neighbor + 1x top-right inset box."""
    cols = 5
    cell_size = 220
    scale = 4
    rows = (len(sprites_order) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * cell_size, rows * cell_size), (28, 32, 42, 255))
    draw = ImageDraw.Draw(canvas)

    for i, sp in enumerate(sprites_order):
        c, r = i % cols, i // cols
        x0, y0 = c * cell_size, r * cell_size
        bx0, by0, bx1, by1 = x0 + 6, y0 + 22, x0 + cell_size - 6, y0 + cell_size - 6

        # Subtle checkerboard cell background
        tile_sz = 12
        for cy in range(by0, by1, tile_sz):
            for cx in range(bx0, bx1, tile_sz):
                even = ((cx - bx0) // tile_sz + (cy - by0) // tile_sz) % 2 == 0
                fill = (40, 45, 58, 255) if even else (46, 52, 66, 255)
                draw.rectangle(
                    [cx, cy, min(cx + tile_sz - 1, bx1), min(cy + tile_sz - 1, by1)],
                    fill=fill,
                )
        draw.rectangle([bx0, by0, bx1, by1], outline=(70, 78, 96, 255))

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        label = f"{i + 1}. {sp.stem} ({w}x{h})"
        draw.text((x0 + 8, y0 + 5), label[:30], fill=(230, 235, 245, 255))

        # 4x centered sprite
        im_scaled = im.resize((w * scale, h * scale), Image.NEAREST)
        px = x0 + (cell_size - im_scaled.width) // 2
        py = y0 + 28 + ((cell_size - 34) - im_scaled.height) // 2
        canvas.alpha_composite(im_scaled, (px, py))

        # 1x inset box in top-right corner of cell
        pad = 6
        iw, ih = w + pad * 2, h + pad * 2
        ix1 = bx1 - 6
        iy0 = by0 + 6
        ix0 = ix1 - iw
        iy1 = iy0 + ih
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(24, 28, 36, 255), outline=(92, 102, 124, 255))
        canvas.alpha_composite(im, (ix0 + pad, iy0 + pad))

    canvas.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate j19_b10 32x16 micro-props")
    parser.add_argument("--with-preview", action="store_true", help="Also write preview_4x.png with 1x insets")
    args = parser.parse_args()

    ramps = load_ramps()
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    sprites = build_sprites(ramps)

    for item_id, img in sprites.items():
        if img.size != (32, 16):
            raise ValueError(f"{item_id}: unexpected size {img.size}")
        out_file = PIECES_DIR / f"{item_id}.png"
        img.save(out_file)
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({img.width}x{img.height})")

    if args.with_preview:
        sorted_pngs = sorted(PIECES_DIR.glob("*.png"))
        preview_path = BATCH_DIR / "preview_4x.png"
        build_preview_4x_with_insets(sorted_pngs, preview_path)
        print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
