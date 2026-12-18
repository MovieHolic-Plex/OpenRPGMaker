#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for modern_city-b05 (10 items).

Every sprite is individually hand-crafted as an explicit 32x32 pixel character
grid using locked colors from harness/object-gen-v2/palettes/hunter-gate.json.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255),
distinct non-boxy silhouettes, and authentic 3/4 orthographic physical depth.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b05_out"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    if h.lower() == "000000":
        raise ValueError("Pure black #000000 is forbidden")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def make_base_symbols(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    def c(name: str, idx: int) -> tuple[int, int, int, int]:
        return hex_to_rgba(ramps[name][idx])

    return {
        ".": (0, 0, 0, 0),
        # Outlines & grounded shadows
        "K": c("kuro", 0),       # #0e141e deepest cool outline
        "k": c("kuro", 1),       # #1a212b dark housing / shadow
        "d": c("kuro", 2),       # #2a313c dark charcoal
        "s": c("asphalt", 0),    # #161d27 core contact shadow
        "z": c("pavement", 0),   # #222b37 soft outer contact shadow
        "I": c("ink", 0),        # #0e1724 deep ink recess
        "i": c("ink", 1),        # #1e2736 dark slate interior
        # Brushed steel / chrome
        "0": c("steel", 0),      # #151f2a
        "1": c("steel", 1),      # #29333e
        "2": c("steel", 2),      # #424c58
        "3": c("steel", 3),      # #5f6a75
        "4": c("steel", 4),      # #808b96
        "5": c("steel", 5),      # #a3aeba
        "6": c("steel", 6),      # #c7d2dd
        # Crisp whites & creams
        "W": c("white", 6),      # #f7faff pure specular white
        "w": c("white", 5),      # #e9eff8 bright white
        "v": c("white", 4),      # #dbe2ec light white
        "u": c("white", 3),      # #c7cfda mid white
        "q": c("white", 2),      # #aab3bf shaded white
        "m": c("white", 1),      # #8a94a1 side shaded white
        # Warm woods & brass/gold (cha + darkwood + orange)
        "D": c("darkwood", 0),   # #120d14 deepest wood outline
        "e": c("darkwood", 1),   # #1e161e deep wood eave shadow
        "c": c("cha", 2),        # #5a2e33 dark mahogany
        "C": c("cha", 3),        # #77423a mid-dark walnut
        "h": c("cha", 4),        # #95593f warm walnut
        "H": c("cha", 5),        # #b47a4c lit oak / warm wood
        "A": c("cha", 6),        # #d0a068 bright honey oak / brass
        "L": c("cha", 7),        # #e8c890 wood front lip / champagne gold
        # Gold / amber / sunset orange
        "o": c("orange", 2),     # #a85420 antique bronze
        "O": c("orange", 3),     # #d07a2c rich gold
        "g": c("orange", 4),     # #e8a448 bright gold
        "G": c("orange", 5),     # #f6cc7c gleaming yellow-gold
        # Reds / crimson / coats
        "r": c("red", 1),        # #641739 deep crimson
        "R": c("red", 2),        # #8c2848 rich crimson
        "M": c("red", 3),        # #b3445c bright rose-red
        "f": c("red", 4),        # #d06b76 light coral-red
        # Pinks
        "p": c("pink", 1),       # #6a3050 deep berry pink
        "P": c("pink", 2),       # #984c6a mid rose pink
        "x": c("pink", 3),       # #c47088 bright pastel pink
        "X": c("pink", 4),       # #e09aa8 soft pink top
        "Y": c("pink", 5),       # #f4c8cc pink highlight lip
        # Blues & navies
        "n": c("navy", 0),       # #0e1030 deepest navy
        "N": c("navy", 2),       # #262e6c rich royal navy
        "b": c("blue", 2),       # #2c4c90 deep sapphire
        "B": c("blue", 3),       # #4470b0 mid sapphire
        "j": c("blue", 4),       # #6c98cc lit sky-sapphire
        "J": c("blue", 5),       # #a0c0e0 blue highlight
        # Glass & cyan/teal
        "t": c("teal", 2),       # #20706c dark teal
        "T": c("teal", 4),       # #6cbca0 glowing arcade cyan-mint
        "E": c("teal", 5),       # #a4dcc0 bright neon mint
        "l": c("glass", 3),      # #346a86 deep mirror glass
        "S": c("glass", 5),      # #86b8c8 bright mirror glass
        "Q": c("glass", 6),      # #c4e0e4 glass reflection glint
    }


def get_sprites(ramps: dict[str, list[str]]) -> dict[str, tuple[dict[str, tuple[int, int, int, int]], list[str]]]:
    def c(name: str, idx: int) -> tuple[int, int, int, int]:
        return hex_to_rgba(ramps[name][idx])

    base = make_base_symbols(ramps)

    def sym_with(overrides: dict[str, tuple[int, int, int, int]]) -> dict[str, tuple[int, int, int, int]]:
        merged = dict(base)
        merged.update(overrides)
        return merged

    sprites: dict[str, tuple[dict[str, tuple[int, int, int, int]], list[str]]] = {}

    # 1. mc-in-opus-arcade-purikura: 분홍 커튼 스티커 사진 부스 (32x32)
    # Rounded pop heart marquee crown, smooth 5px 3/4 white+pink booth roof with crisp front lip,
    # left camera/touchscreen/photo-strip unit, right gold-ring pleated pink curtain parted in center.
    sprites["mc-in-opus-arcade-purikura"] = (
        sym_with({
            "a": c("pink", 0),       # #3c1c38 deepest pink outline/crease
        }),
        [
            "................................",
            "......KKKKKKKKKKKKKKKK..........",
            "....KKYYYYYYYYYYYYYYYYKK........",
            "...KYYWWfMfWWEEWWfMfWWYYKKKKK...",
            "..KYYWWwfMfwWWWWwfMfwWWYYYYXXK..",
            "..KWWwwwwwwwwwwPYYYYXXXXXXXXxK..",
            "..KWvvvvvvvvvvvPXXXXXXXXXXXXxK..",
            "..KWuuuuuuuuuuuPxxxxxxxxxxxxPK..",
            "..KWWWWWWWWWWWWPYYYYYYYYYYYYXK..",
            "..KmmmmmmmmmmmmaPPPPPPPPPPPPaK..",
            "..KvwvvvvvvvquKpGpxGpxGpxGpxpK..",
            "..KvwvKKKKKvquKpXxpXxpXxpXxpaK..",
            "..KvwKWWQWWKquKpYxPYxPIxPYxPaK..",
            "..KvwKWQSQWKquKpXxpXxpIxpXxpaK..",
            "..KvwKWWWWWmquKpXxpXxpIxpXxpaK..",
            "..KvwvuuuuuuquKpYxPYxpIxpYxPaK..",
            "..KvwKKKKKKKquKpXxpXxpIxpXxpaK..",
            "..KvwKTEWXYKquKpXxpXxIIxpXxpaK..",
            "..KvwKTpWkPKquKpYxPYxIIxPYxPaK..",
            "..KvwKTEEEYKquKpXxpXxIIxpXxpaK..",
            "..KvwKKKKKKKquKpXxpXxIIxpXxpaK..",
            "..KvxxxxxxxxquKpYxPYxIIxPYxPaK..",
            "..KvxxxxxxxxquKpXxpXxIIxpXxpaK..",
            "..KvxxKKgKxxquKpXxpXxIIxpXxpaK..",
            "..KvxxKWYKxxquKpYxPYIIIIPYxPaK..",
            "..KvvxKWXKxxquKpXxpXIIIIpXxpaK..",
            "..KuuummmmmmquKpxPpxIIIIpxPpaK..",
            "..KPPPxxxxxxPPKaapaaXvvXaapaKKs.",
            "..KaaaaaaaaaaaKKKiiuuuuuuiiKKss.",
            "...KKKKKKKKKKKKsssssssssssssss..",
            "....sssssssssssssssssssssssss...",
            "................................",
        ],
    )

    # 2. mc-in-opus-arcade-rhythm: 빛나는 화면, 스피커, 색 버튼 리듬게임 기체 (32x32)
    # Framed neon marquee arch + angled stereo speaker wings, distinct 5px 3/4 gunmetal top hood,
    # recessed widescreen rhythm display with 5 glowing note lanes, jutting 5px 3/4 button deck,
    # lower cabinet with LED strips, twin illuminated woofers & coin box.
    sprites["mc-in-opus-arcade-rhythm"] = (
        sym_with({
            "V": c("green", 4),      # #68bc74 neon green note/button
        }),
        [
            "................................",
            ".......KKKKKKKKKKKKKKKKKK.......",
            "......K2WWEEYYYYYYEEWW531K......",
            "...KKKK1EEGxTWWWWWTxGEE21KKKK...",
            "..K565K1KKKKKKKKKKKKKKKK1K564K..",
            "..K410K456655444444555432K410K..",
            "..K40TK34k1k45555554k1k32K40xK..",
            "..K322K334444444444444321K321K..",
            "..K565K566666666666666654K564K..",
            "...KKKK000000000000000000KKKK...",
            "....K32KKKKKKKKKKKKKKKKKK21K....",
            "....K3EKnnXnnTnnGnnVnnjnnKPK....",
            "....K2TKnXYnnTEngnnVnnjJnKMK....",
            "....K3EKnnnbnTnnbnnVnnbnnKPK....",
            "....K2TKnXnnnnbnGGnbnnnJnKMK....",
            "....K3EKWWWWWWWWWWWWWWWWWKPK....",
            "....K21KKKKKKKKKKKKKKKKKK21K....",
            "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",
            ".K5666666666666666666666666542K.",
            ".K5WW55fMf5GVG5ETE5jBj5XYX5WW3K.",
            ".K45544RRR4OOO4ttt4bbb4PPP4552K.",
            ".K6WWWWWWWWWWWWWWWWWWWWWWWWW64K.",
            "..KKKK00000000000000000000KKKK..",
            "....K3E222222222222222222P1K....",
            "....K3T2KKKKK22KKKK22KKKKx1K....",
            "....K2E2K1T1K22K1gK22K1x1K1K....",
            "....K2T2KTEEK22K1RK22KpxXK1K....",
            "....K1E2K1T1K22K11K22K1x1K1K....",
            "....K1212222222222222222210Kss..",
            "....KKddKKKKKKKKKKKKKKKKddKKsss.",
            ".....sssssssssssssssssssssssss..",
            "................................",
        ],
    )

    # 3. mc-in-opus-book-shelf: 색색 책등 꽂힌 나무 서가 (32x32)
    # Bookstore genre sign plaque with pixel lettering on top, overhanging 6px 3/4 oak roof board,
    # two deep shelves with staggered colorful book spines, face-out cover, horizontal stack & feet.
    sprites["mc-in-opus-book-shelf"] = (
        sym_with({
            "Z": c("cream", 5),      # #e1e9f1 cream book/card
            "z": c("cream", 3),      # #b6bfca shaded page/spine
            "y": c("green", 2),      # #247048 emerald book shadow
            "V": c("green", 4),      # #68bc74 emerald book highlight
            "a": c("brick", 3),      # #81394c plum book
            "U": c("brick", 5),      # #b7787a light plum book
        }),
        [
            "................................",
            ".....DDDDDDDDDDD................",
            "....DZZcZcZZcZZZD...............",
            "..DDgLAZZZZZZZALgDDDDDDDDDDDDD..",
            ".DLLLAAHHHHHAAAHHHHHAAHHHHHHHAD.",
            ".DLAAHHHHHHHHAAHHHHHHAAHHHHHHCD.",
            ".DAHHHHCHHHHHHAAHHHHHCHHHHHHCCD.",
            ".DHHHHHHHHHHHHAAHHHHHHHHHHHHCCD.",
            ".DLLLLLLLLLLLLLLLLLLLLLLLLLLLAD.",
            "..DDDDeeeeeeeeeeeeeeeeeeeeDDDD..",
            "..DLHDIIIIIIIIIIIIIIDIIIIIDHCD..",
            "..DHCDIIfRIIgOIIZzwIDIIIIIDHCD..",
            "..DHCDjBMRyVOGaaZzwIDjBIIIDHCD..",
            "..DHCDWWfRWzGGUaZzwIDjBZZWDHCD..",
            "..DHCDjBMRyVGGaaZzwIDbBZBGDHCD..",
            "..DHCDjBMRWWOGaaZzwIDbBZzZDHCD..",
            "..DHCDbBRRyVOGaaZzwIDNNZZZDHCD..",
            "..DHCLLLLLLLLLLLLLLLDLLLLLLHCD..",
            "..DHCHHHHHHHHHHHHHHHHHHHHHCCCD..",
            "..DHCDeeeeeeeeeeeeeeDeeeeeDHCD..",
            "..DHCDIIIIWwIIgOIIIIDIIIIIDHCD..",
            "..DHCDMRaUWzTNOGjyVIDZZZZIDHCD..",
            "..DHCDWWaUWzETWWbyVIDffffIDHCD..",
            "..DHCDMRWWWzTNgOjyVIDMRRRIDHCD..",
            "..DHCDMRaUWzTNOGjyVIDAHHHCDHCD..",
            "..DHCDrRaUzzttOGbyVIDjBBBbDHCD..",
            "..DHCLLLLLLLLLLLLLLLDLLLLLLHCD..",
            "..DLHHHHHHHHHHHHHHHHHHHHHHHCCD..",
            "..DCCCCCCCCCCCCCCCCCCCCCCCCcDDs.",
            "..DDHCDDDDDDDDDDDDDDDDDDDCHDDss.",
            "...DDDsssssssssssssssssssDDDss..",
            "................................",
        ],
    )

    # 4. mc-in-opus-cinema-poster: 검은 틀 라이트박스 속 노을과 주인공 실루엣, 노란 제목 띠의 영화 포스터 (32x32)
    # Sleek black-anodized gunmetal cinema lightbox stand: 5px 3/4 dark brushed-metal top housing
    # with crisp specular bevel, backlit sunset gradient + setting sun + windswept hero silhouette +
    # bold golden-yellow title strip, resting on a stepped black-anodized kiosk base.
    sprites["mc-in-opus-cinema-poster"] = (
        sym_with({
            "a": c("brick", 2),      # #64303d twilight upper sky
            "U": c("maple", 4),      # #b44c3c fiery crimson-orange sky
            "F": c("aka", 5),        # #c87850 warm sunset coral
            "y": c("aka", 7),        # #f0cc9c pale horizon glow
        }),
        [
            "................................",
            ".........KKKKKKKKKKKKKK.........",
            ".....KKKK23332222222211KKKK.....",
            "....K3443333333333333332211K....",
            "....K2332222222222222221110K....",
            "....K1222222222222222221100K....",
            "....K4555444444444444443332K....",
            "....K00000000KfGMMK00000000K....",
            "....K10KKKKKKKKKKKKKKKKKK0KK....",
            "....K10KWQaaaaaaaaaaaaaaK0kK....",
            "....K10KQWrrrrRRRRRRRRrrK0kK....",
            "....K10KaQRRRRUUUUUUUURRK0kK....",
            "....K10KRRUUUUFFFFFFFFUUK0kK....",
            "....K10KUUFFFFOOOgKKGFFFK0kK....",
            "....K10KFFOOOOgggKIIKOOOK0kK....",
            "....K10KOOggGWWGgGIIKggOK0kK....",
            "....K10KggGGWWWWgKIIIgggK0kK....",
            "....K10KGGGGyWWyKIIIIIGGK0kK....",
            "....K10KyyyyyyKKIIIIIkyyK0kK....",
            "....K10KikikkkIIIIkIIkikK0kK....",
            "....K10KOOOOOOIIIIIOOOOOK0kK....",
            "....K10KGGGGGGGGGGGGGGGGK0kK....",
            "....K10KGGIKIGIKIGIKIGGGK0kK....",
            "....K10KggggggggggggggggK0kK....",
            "....K10KOOOOOOOOOOOOOOOOk0kK....",
            "....K10KKKKKKKKKKKKKKKKKK0KK....",
            "....K1111111111111111111100K....",
            "..KKK3443333333333333333221KKK..",
            "..K23332222222222222222211100Ks.",
            "..K01111111111111111111100000Kss",
            "...KKKKKKKKKKKKKKKKKKKKKKKKKKss.",
            ".....sssssssssssssssssssssssss..",
        ],
    )

    # 5. mc-in-opus-council-trophy-case: 트로피와 상패가 든 유리 진열장 (32x32)
    # Sculpted brass school crest pediment atop overhanging 6px 3/4 walnut cornice roof,
    # twin glass vitrine doors with diagonal specular glints, gleaming gold championship cup,
    # silver spire trophy, shield plaques & ribbon medals, walnut drawer base & corner legs.
    sprites["mc-in-opus-council-trophy-case"] = (
        sym_with({}),
        [
            "............DDDDDDDD............",
            "..........DDLLGGGGLLDD..........",
            "..DDDDDDDDLLAAgWWgAALLDDDDDDDD..",
            ".DLLLAAHHHHHHHHOOOHHHHHHHAAHHAD.",
            ".DLgAHHHHHCHHHHHAAHHHHCHHHHHCgD.",
            ".DAHHHHHHHHHHHHHHAAHHHHHHHHHCCD.",
            ".DHHHHHHHHHHHHHHHHAAHHHHHHHHCCD.",
            ".DLLLLLLLLLLLLLLLLLLLLLLLLLLLAD.",
            "..DDDDeeeeeeeeeeeeeeeeeeeeDDDD..",
            "..DLHDnnnnnnnnDDnnnnnnnnnnDHCD..",
            "..DHCDQWGWGnn6DDQWnnLAAnW6DHCD..",
            "..DHCDQgGGGg5WDDnQngGGGAn5DHCD..",
            "..DHCDnngGgnnSDDnnhAgMGAWWDHCD..",
            "..DHCDnnnOnnMfDDnnnhAGAAn5DHCD..",
            "..DHCDnnGOOnnRDDnnnnLAAnn4DHCD..",
            "..DHCDnnCCCn55DDnnnnnnnn66DHCD..",
            "..DHCDSQQQQQQSDDSQQQQQQQQSDHCD..",
            "..DHCDnnnnnnnnDDnnnnnnnnnnDHCD..",
            "..DHCDnQwwwwnnDDnnGWGnnjJnDHCD..",
            "..DHCDnwwgGwwnDDnngGgnnbBnDHCD..",
            "..DHCDnwwoffHAADnnnOnnnGGGnHCD..",
            "..DHCDnwwwwnLAADnnGOOnnnGnnHCD..",
            "..DHCDnnnnnnnnDDnnCCCnnnnnDHCD..",
            "..DHCLLLLLLLLLDDLLLLLLLLLLLHCD..",
            "..DHCHHHHHHHHHHHHHHHHHHHHHCCCD..",
            "..DHCDccccccccDDccccccccccDHCD..",
            "..DHCCHHHGgHHHccHHHGgHHHHHCCCD..",
            "..DCCCCCCCCCCCccCCCCCCCCCCCcDD..",
            "..DDHCDDDDDDDDDDDDDDDDDDDCHDDss.",
            "..DDHCDssssssssssssssssssDHCDss.",
            "...DDD....................DDD...",
            "................................",
        ],
    )

    # 6. mc-in-opus-court-emblem: 저울 문양 금빛 휘장 (32x32)
    # Sculpted high-relief golden courtroom crest & heraldic laurel medallion with 4px 3/4 top bevel,
    # royal navy enamel interior, crisp golden Scales of Justice (crossbar, delicate suspension cords,
    # twin crescent weighing pans, central pillar), resting on a 4px-deep 3/4 walnut console pedestal.
    sprites["mc-in-opus-court-emblem"] = (
        sym_with({
            "a": c("navy", 1),       # #181c4c soft navy inner shading
        }),
        [
            "................................",
            "..........DDDDDDDDDDDD..........",
            "........DDGGGGGGGGGGLLDD........",
            "......DDGGWWWWGGGGGGGGggDD......",
            ".....DGgOOOOOOOOOOOOOOOOooD.....",
            "....DGGgOOeeDDDDDDDDeeOOgOoD....",
            "...DGWGODDDDnnnnnnnnDDDDOgOoD...",
            "..DGWgODnaGGnaaaaGGaaanGGDOoOD..",
            "..DGgODnGgaaaaaWGgaaaaaagGDnoD..",
            ".DGWgODGgaaaaaaOGgaaaaaaagDOoOD.",
            ".DGgODnGaaWWWWGGGGGGGGaaaGDnoOD.",
            ".DGOODGGaGGOOOOWGGOOOOGGaGDOoOD.",
            ".DGgODnGaOnaaaaGGaaaanaOaGDnoOD.",
            ".DGgODGGaOnaaaaGGaaaanaOaGDOoOD.",
            "..DGODnGaOnaaaaGGaaaanaOaGDooD..",
            "..DGoDGGaOnaaaaGGaaaanaOaGDoOD..",
            "..DGoDnGWGGGGWaaGGaaWGGGGWDooD..",
            "...DGODaOOOOOOaaGGaaOOOOOODoD...",
            "...DGoDGaOOOOaaaGGaaaOOOOGDoD...",
            "....DGoDGaaaaaaWGGgOaaaaGDoD....",
            ".....DGoDGGaaaGGGGGGaaGGDoD.....",
            "......DGoDDGGGGOOOOGGGDDoD......",
            ".......DDooDDDDGGGGDDDDooD......",
            ".....DDDDLLGGGGGGGGGGGGLLDDD....",
            "....DLLAAHHHOOOOOOOOOOHHHAAHD...",
            "....DLAAHHHHHHHHHHHHHHHHHHACD...",
            "....DLLLLLLLLLLLLLLLLLLLLLLAD...",
            "....DHHHHHHHHHHHHHHHHHHHHHCCDs..",
            "....DCCCCCCCCCCCCCCCCCCCCCcDDss.",
            ".....DDDDDDDDDDDDDDDDDDDDDDDss..",
            ".......sssssssssssssssssssss....",
            "................................",
        ],
    )

    # 7. mc-in-opus-court-witness-stand: 마이크 달린 나무 증인석 (32x32)
    # U-shaped courtroom timber witness enclosure: sleek chrome gooseneck mic with red LED,
    # 7px deep polished oak counter with white oath sheet & water cup, overhanging lip,
    # fluted vertical pilasters, recessed wainscot panels with brass studs, and stepped plinth.
    sprites["mc-in-opus-court-witness-stand"] = (
        sym_with({
            "Z": c("soil", 3),       # #7e5c44 recessed oak panel mid
            "y": c("soil", 4),       # #9c7a5a recessed oak panel lit
            "U": c("soil", 2),       # #604034 recessed oak panel shade
        }),
        [
            "................................",
            ".................KKKK...........",
            "................Kfdd5KK.........",
            ".................KKK465K........",
            "...DDDDDD...........K46DDDDDD...",
            "..DLLLLLADDDDDDDDDDDK46ALLLLAD..",
            "..DLAAHHHHHHHHHAAHHHK65HHHHACD..",
            "..DAHHWQSAAWWWWWWAAHK42KHHHCCD..",
            "..DHHHlSSAAW3333WAAHK1kKHHHCCD..",
            "..DHHHHHHAAWWWWWWAAHKKKKHHHCCD..",
            "..DHHHHHHHHHHHHAAHHHHHHHHHHCCD..",
            "..DLLLLLLLLLLLLLLLLLLLLLLLLLAD..",
            "...DDDDeeeeeeeeeeeeeeeeeeDDDD...",
            "...DecccccccccccccccccccccceD...",
            "...DLADDDDDDDDDADDDDDDDDDDAHD...",
            "...DAHDyyyyyyyDADyyyyyyyUDAHD...",
            "...DAHDyZZZZZUDADyZZZZZZUDAHD...",
            "...DAHDyZHHHZUDADyZHHHHZUDAHD...",
            "...DAHDyZHGgZUDGDyZHGgHZUDAHD...",
            "...DAHDyZHHHZUDADyZHHHHZUDAHD...",
            "...DAHDyZZZZZUDADyZZZZZZUDAHD...",
            "...DAHDyZZZZZUDADyZZZZZZUDAHD...",
            "...DAHDyUUUUUUDADyUUUUUUUDAHD...",
            "...DAHDccccccccADccccccccDAHD...",
            "...DLAAHHHHHHHHAAHHHHHHHHAAHD...",
            "...DCCCCCCCCCCCCCCCCCCCCCCCcD...",
            "..DDLLLLLLLLLLLLLLLLLLLLLLLAD...",
            "..DAHHHHHHHHHHHHHHHHHHHHHHCCDs..",
            "..DCCCCCCCCCCCCCCCCCCCCCCCCcDss.",
            "..DDDDDDDDDDDDDDDDDDDDDDDDDDDss.",
            "....ssssssssssssssssssssssssss..",
            "................................",
        ],
    )

    # 8. mc-in-opus-dept-clothing-rack: 크롬 T자 레일에 걸린 색색 셔츠·재킷 (32x32)
    # Boutique chrome T-bar rack with red SALE sign topper, visible wire hanger hooks,
    # overlapping 3/4-draped shirts, cardigan, teal jacket, and frontmost tailored navy blazer
    # (showing natural fabric-shaded overlaps, lapels, buttons, sleeve cuff & staggered hems),
    # above open chrome uprights and a 3/4 H-frame caster-wheel base.
    sprites["mc-in-opus-dept-clothing-rack"] = (
        sym_with({
            "Z": c("cream", 5),      # #e1e9f1 cream trench lit
            "z": c("cream", 3),      # #b6bfca cream trench mid
            "y": c("cream", 1),      # #6f7984 cream trench overlap shadow
            "F": c("navy", 4),       # #5a68a8 lit navy blazer
            "U": c("navy", 3),       # #3a468c mid navy blazer
            "a": c("navy", 1),       # #181c4c deep navy blazer crease
        }),
        [
            "................................",
            "............KKKKKKKK............",
            "...........KWWWWWWWWK...........",
            "...........KWfMRRMfWK...........",
            "..KKKKKKKKKK45666654KKKKKKKKKK..",
            ".K6WWWW6WW6WW6WW6WW6WW6WW6WWW5K.",
            "..KKKKk5kK5kK5kK5kK5kKK5kKKKKK..",
            "...KWWZZffMMAALjjTEEEKFFFFFK....",
            "...KWZZzfMMRAHHjBTTttKFUUFFUK...",
            "...KZzzyMMRraCHBBtttaFUUWUFUUK..",
            "...KZzzyMRraHHWBBtEtaUUWWUFUUK..",
            "...KZzzyMMRaCHWbbTEtaUUaWUFaUK..",
            "...KZzzyMRraHHKbbtEtaUUUUUUaUK..",
            "...KZzzyMMRaCHKbbTEtaUUFgUUaUK..",
            "...KZzzyMRraHHKbbtEtaUUUUUUaUK..",
            "...KZzzyMMRaCHKbbTEtaUUFgUUaUK..",
            "...KZzzyMRraHHKbbtEtaUUUUUUaUK..",
            "...KZzzyMMRaCHKbbtEtaUUaaUUaUK..",
            "...KZzzyMRraHHKbbtEtaUUaaUUaaK..",
            "...KZzzyRRRRHHKKKKttaUUaaUUUK...",
            "...KZzzyKKKKHHCK45KtaUUaaUUK....",
            "...KyyyyK24KCCCK45KKKNNNNNNK....",
            "...KKKKKK24KKKKK45K.KKKKKKKK....",
            "........K24K...K45K...K24K......",
            "........K24K...K45K...K24K......",
            "......KK355KKKK355KKKK353KK.....",
            ".....K466422222465222224654K....",
            "....K564KKssssKK56KssssKK565Ks..",
            "...KKk1Kss....sKk1Ks....sKk1Kss.",
            "...sKKKss......sKKKs.....sKKKss.",
            "................................",
            "................................",
        ],
    )

    # 9. mc-in-opus-dept-fitting-booth: 나무 지붕 탈의실. 왼쪽 전신 거울, 오른쪽 금 고리 레일에 걸린 자주 커튼 (32x32)
    # Stepped wooden cornice crown + 6px 3/4 warm wood roof canopy, wide wood-framed full-length
    # mirror on left with diagonal glass glints, center post with brass room tag, gold ring rail &
    # pleated burgundy-purple (자주) velvet curtain on right parted to show dark booth interior & wood floor.
    sprites["mc-in-opus-dept-fitting-booth"] = (
        sym_with({
            "a": c("brick", 0),      # #2e192b deepest burgundy-plum crease
            "u": c("brick", 1),      # #482437 deep burgundy-purple fold
            "V": c("brick", 2),      # #64303d mid-dark burgundy
            "F": c("brick", 3),      # #81394c rich burgundy-purple (자주)
            "Z": c("brick", 4),      # #9d555f lit burgundy pleat crest
            "U": c("brick", 5),      # #b7787a top highlight on pleat
            "y": c("floorwood", 4),  # #ab9188 booth wood floorboard
        }),
        [
            "................................",
            ".....DDDDDDDDDDDDDDDDDDDDDD.....",
            "..DDDLLAAHHHHHHHHHHHHHHAALLDDD..",
            ".DLLLAAHHHHHHHHAAHHHHHHHHAAHHAD.",
            ".DLAAHHHHHCHHHHHAAHHHHCHHHHHHCD.",
            ".DAHHHHHHHHHHHHHHAAHHHHHHHHHCCD.",
            ".DHHHHHHHHHHHHHHHHAAHHHHHHHHCCD.",
            ".DLLLLLLLLLLLLLLLLLLLLLLLLLLLAD.",
            "..DDDDeeeeeeeeeeeeeeeeeeeeDDDD..",
            "..DLHDCCCCCCCCADGGGGGGGGGGGGGD..",
            "..DHCDCDDDDDDCADGoGooGooGooGoD..",
            "..DHCDCDSQQWllADZUuZUuZUuZUIIcD.",
            "..DHCDCDQSWlllGLZFuZFuZFuZFIIcD.",
            "..DHCDCDSSWlllADZFuZFuZFuZFIIcD.",
            "..DHCDCDlSQlllADZFuZFuZFuZFIIcD.",
            "..DHCDCDllSSQlADUVuUVuUVuZFIIcD.",
            "..DHCDCDlllSSQADZFuZFuZFuZFIIcD.",
            "..DHCDCDllllSSADZFuZFuZFuZFIIcD.",
            "..DHCDCDQllllSADZFuZFuZFuZFIIcD.",
            "..DHCDCDWQllllADUVuUVuUVuZFIIcD.",
            "..DHCDCDSWQlllADZFuZFuZFuZFIIcD.",
            "..DHCDCDlSWQllADZFuZFuZFuZFIIcD.",
            "..DHCDCDllSWQlADZFuZFuZFuZFIIcD.",
            "..DHCDCDlllSWQADZFuZFuZFuZFIIcD.",
            "..DHCDCDllllSWADZFuZFuZFuZFIIcD.",
            "..DHCDCDDDDDDCADFVauVauVauVIIcD.",
            "..DHCDCHLLLLHCADauaaauaaauIIIcD.",
            "..DHCLLLLLLLLLADeyyyyyyyyyyeeCD.",
            "..DLHHHHHHHHHHAAyyyyyyyyyyyyHCDs",
            "..DDDDDDDDDDDDDDDDDDDDDDDDDDDDss",
            "....sssssssssssssssssssssssssss.",
            "................................",
        ],
    )

    # 10. mc-in-opus-dept-mannequin-podium: 나무 단상 위 빨간 코트·파란 드레스 토르소 마네킹 둘 (32x32)
    # Left torso mannequin in tailored double-breasted red coat with open V-lapels, white shirt,
    # gold buckle belt & defined sleeves; Right torso mannequin in fitted sapphire-blue dress with
    # white ribbon sash & flared pleated skirt; standing on chrome poles atop a chamfered 6px 3/4 wood podium.
    sprites["mc-in-opus-dept-mannequin-podium"] = (
        sym_with({
            "U": c("maple", 4),      # #b44c3c bright scarlet coat shoulder
            "a": c("maple", 2),      # #701c2c deep coat crease
            "Z": c("cream", 5),      # #e1e9f1 cream mannequin neckline
            "F": c("floorwood", 2),  # #6b514d podium top cast shadow
        }),
        [
            "................................",
            "........KK......................",
            ".......KGgK.........KK..........",
            ".......KddK........KGgK.........",
            ".....KKfWWfKK......KZZK.........",
            "....KfUUWWURRK...KKJZZJKK.......",
            "...KfUUfWWfMRrK.KJJjZZBBbK......",
            "...KUUaMMMMaRrK.KJjBBBBBbK......",
            "...KUaMgMMgMaRK..KjBBBBbK.......",
            "...KaaMMMMMMaaK..KjBBBBbK.......",
            "....KKrrggrrKK...KWWWWWWK.......",
            ".....KMMMMMMK...KJjBBBBbK.......",
            "....KfMMRRMRrK.KJJjBbBBjbK......",
            "....KUMMRaMRrKKJjBBbBBjBbK......",
            "....KUMRaaMRaKKjBBnbBnjBBbK.....",
            "....KMRRaaRRaKJjBBnbBnjBBbK.....",
            "....KKKKaaKKKKjBBnbbBnjBBbK.....",
            ".......K64K..KbbBnbbBnjbBbK.....",
            ".......K64K..KKKKnKKKnKKKK......",
            ".......K64K......K64K...........",
            "...DDDDK64DDDDDDDK64DDDDDDDD....",
            "..DLAAHK64HHHHHAAK64HHHHHHAAD...",
            ".DLAAHK5654KHHAAHK64HHHHHHAAHD..",
            ".DAHHFKKKKKFFAAHK5654KHHHHHCCD..",
            ".DHHHHHHHHHHHHAAKKKKKFFHHHHCCD..",
            ".DLLLLLLLLLLLLLLLLLLLLLLLLLLAD..",
            ".DHHHHHHHHHHHHHHHHHHHHHHHHHCCD..",
            ".DCCCGGGGGGGGGGGGGGGGGGGGGCCcD..",
            ".DCCCCCCCCCCCCCCCCCCCCCCCCccDDs.",
            "..DDDDeeeeeeeeeeeeeeeeeeeeDDDDss",
            "....ssssssssssssssssssssssssss..",
            "................................",
        ],
    )

    return sprites


def render_all() -> None:
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        ramps = json.load(f)["ramps"]
    with open(SPEC_PATH, "r", encoding="utf-8") as f:
        spec = json.load(f)

    sprites = get_sprites(ramps)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = {item["id"]: item for item in spec["items"]}
    if set(spec_items.keys()) != set(sprites.keys()):
        missing = set(spec_items.keys()) - set(sprites.keys())
        extra = set(sprites.keys()) - set(spec_items.keys())
        raise RuntimeError(f"Sprite ID mismatch! missing={missing}, extra={extra}")

    for item in spec["items"]:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        sym, rows = sprites[item_id]
        if len(rows) != exp_h:
            raise ValueError(f"{item_id}: expected {exp_h} rows, got {len(rows)}")

        img = Image.new("RGBA", (exp_w, exp_h), (0, 0, 0, 0))
        px = img.load()
        for y, row in enumerate(rows):
            if len(row) != exp_w:
                raise ValueError(
                    f"{item_id} row {y}: expected width {exp_w}, got {len(row)} ({row!r})"
                )
            for x, ch in enumerate(row):
                if ch not in sym:
                    raise KeyError(f"{item_id} ({x},{y}): unknown symbol {ch!r}")
                px[x, y] = sym[ch]

        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    render_all()
