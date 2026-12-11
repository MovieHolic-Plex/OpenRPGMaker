#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for modern_city-b04 (10 items).

Every sprite is authored as an explicit pixel-by-pixel character grid using
locked colors from harness/object-gen-v2/palettes/hunter-gate.json.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255),
and strict Form-Class Physical-Depth 3/4 orthographic perspective.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b04_out"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    if h.lower() == "000000":
        raise ValueError("Pure black #000000 is forbidden")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_symbol_table(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    def c(name: str, idx: int) -> tuple[int, int, int, int]:
        return hex_to_rgba(ramps[name][idx])

    return {
        ".": (0, 0, 0, 0),
        # Outlines & grounded cast shadows
        "K": c("ink", 0),        # #0e1724 deepest cool ink outline
        "k": c("ink", 1),        # #1e2736 soft dark outline
        "d": c("ink", 2),        # #2d3848 slate seam
        "s": c("asphalt", 0),    # #161d27 core ground shadow
        "z": c("pavement", 0),   # #222b37 outer ground shadow
        # Kuro / Steel / Chrome / Dark Tolex & Camera housings
        "0": c("kuro", 0),       # #0e141e deepest recess
        "1": c("kuro", 1),       # #1a212b black hazard stripe / dark Tolex shadow
        "2": c("kuro", 2),       # #2a313c dark Tolex / camera body mid-dark
        "3": c("steel", 2),      # #424c58 dark-mid steel / Tolex lit top
        "4": c("steel", 3),      # #5f6a75 mid steel
        "5": c("steel", 4),      # #808b96 lit steel
        "6": c("steel", 5),      # #a3aeba bright brushed steel
        "7": c("steel", 6),      # #c7d2dd chrome highlight
        # Concrete & Carved Granite Stone
        "c": c("stone", 1),      # #3a424d deep carved stone recess
        "C": c("stone", 2),      # #5e6672 shaded stone side
        "g": c("concrete", 3),   # #848e99 mid concrete / granite
        "G": c("concrete", 4),   # #a3acb8 lit concrete face
        "q": c("concrete", 5),   # #c0c9d4 bright concrete top
        "Q": c("concrete", 6),   # #dae3ed concrete top chamfer highlight
        # Whites / Subway Ceramic Tile / Specular
        "W": c("white", 6),      # #f7faff pure specular gleam
        "w": c("coolwhite", 5),  # #eaf2fb bright white tile
        "v": c("coolwhite", 4),  # #d9e3ed light cool white tile
        "u": c("coolwhite", 3),  # #c1cbd7 mid cool white
        "m": c("coolwhite", 2),  # #a2adbb tile mortar grout seam
        "n": c("coolwhite", 1),  # #7e8a99 shaded white side
        "N": c("coolwhite", 0),  # #5a6676 dark white edge
        # Sapphire Blue (pay machine, zone sign, plushie)
        "b": c("blue", 0),       # #101a40 deepest blue recess
        "B": c("blue", 1),       # #1c3068 dark sapphire side/shadow
        "j": c("blue", 2),       # #2c4c90 sapphire lower/shade
        "J": c("blue", 3),       # #4470b0 sapphire front mid
        "h": c("blue", 4),       # #6c98cc sapphire top face
        "H": c("blue", 5),       # #a0c0e0 sapphire top-left lip specular
        # Navy Upholstery (3-seater sofas)
        "@": c("navy", 0),       # #0e1030 deep navy outline / tuft crease
        "#": c("navy", 1),       # #181c4c navy deep shadow / bolster crease
        "$": c("navy", 2),       # #262e6c navy shaded upholstery
        "%": c("navy", 3),       # #3a468c navy mid upholstery
        "^": c("navy", 4),       # #5a68a8 navy lit seat/armrest top
        "&": c("navy", 5),       # #8690c4 navy plush crown highlight
        # Cyan Glass / LCD Screen / Camera Lens
        "x": c("glass", 1),      # #162a4a deep tinted glass interior
        "X": c("glass", 2),      # #224868 shaded glass
        "i": c("glass", 3),      # #346a86 mid cyan glass
        "I": c("glass", 4),      # #5490a8 lit cyan LCD/glass
        "U": c("glass", 5),      # #86b8c8 bright glass streak
        "V": c("glass", 6),      # #c4e0e4 glass specular gleam
        # Orange / Hazard Yellow / Lantern Flame / Brass Amp Faceplate
        "o": c("orange", 1),     # #783420 deep amber shadow
        "O": c("orange", 2),     # #a85420 rich orange shade
        "y": c("orange", 3),     # #d07a2c vibrant orange band / yellow-gold shade
        "Y": c("orange", 4),     # #e8a448 bright hazard yellow / strap / flame mid
        "*": c("orange", 5),     # #f6cc7c hot flame core / yellow strap highlight
        "a": c("cha", 4),        # #95593f aged leather / brass shade
        "A": c("cha", 6),        # #d0a068 brushed gold faceplate mid
        "+": c("cha", 7),        # #e8c890 pale gold brass gleam
        # Pink / Neon Magenta / Red Tally & LEDs
        "p": c("pink", 0),       # #3c1c38 deep magenta recess
        "P": c("pink", 1),       # #6a3050 dark pink cabinet shadow
        "f": c("pink", 2),       # #984c6a mid-dark rose pink
        "F": c("pink", 3),       # #c47088 vibrant arcade pink mid
        "M": c("pink", 4),       # #e09aa8 lit pastel neon pink top
        "!": c("pink", 5),       # #f4c8cc neon pink specular lip
        "r": c("red", 1),        # #641739 deep crimson
        "R": c("red", 3),        # #b3445c bright red tally / button
        "?": c("red", 5),        # #e49b99 hot red LED core
        # Emerald Green (subway line circle, plushie) & Moss (stone lantern)
        "e": c("foliage", 1),    # #0c3431 dark green recess
        "E": c("foliage", 3),    # #0c6b52 deep subway emerald
        "l": c("foliage", 4),    # #278e67 mid subway green
        "L": c("foliage", 5),    # #4abb81 bright subway line green
        "=": c("foliage", 6),    # #88d7a2 mint green highlight
        "t": c("moss", 2),       # #496554 dark moss on granite
        "T": c("moss", 4),       # #86a98d lit moss fleck on granite
        # Walnut Wood (sofa block legs)
        "D": c("darkwood", 0),   # #120d14 dark wood outline
        "8": c("floorwood", 1),  # #4d373a shaded walnut leg
        "9": c("floorwood", 3),  # #8b6f69 lit walnut leg
        "~": c("floorwood", 5),  # #c5b5aa warm beige accent
    }


SPRITES: dict[str, list[str]] = {
    # 1. mc-in-opus-music-amp (16x32): Stepped Guitar Amp Stack (12px head w/ wide strap + gold knobs on 14px 4x12 cab)
    "mc-in-opus-music-amp": [
        "................",
        "..KKKKKKKKKKKK..",
        "..K7433233236K..",
        "..K43K71117K3K..",
        "..K322ssss222K..",
        "..K3233223221K..",
        "..K7554444336K..",
        "..K1000000001K..",
        "..K1?+k+k+kArK..",
        "..K1A+A+A+AA1K..",
        "..K121uvWu121K..",
        "..K6111111115K..",
        ".KKKKKKKKKKKKKK.",
        ".K741000000016K.",
        ".K755444433326K.",
        ".K2vvvvuuuuun1K.",
        ".K2u10011001N1K.",
        ".K2u03200230N1K.",
        ".K2u1451w341N1K.",
        ".K2u02100120N1K.",
        ".K2u10022001N1K.",
        ".K2u03200230N1K.",
        ".K2u14510341N1K.",
        ".K2u02100120N1K.",
        ".K2u10011001N1K.",
        ".K2mnnnnnnnnN1K.",
        ".K722211111116K.",
        ".K521111111104K.",
        ".KKKKssssssKKKK.",
        "..K31KssssK20Ks.",
        "..zKKssssssKKsz.",
        "...zzzzzzzzzzz..",
    ],

    # 2. mc-in-opus-park-pay-machine (16x32): Blue Parking Pay Kiosk (6px 3/4 blue top, crisp 'P' badge, LCD, IC pad, receipt)
    "mc-in-opus-park-pay-machine": [
        "................",
        "...KKKKKKKKKK...",
        "..KHhhhhhhhhhK..",
        ".KHHhhJBBJhhhJK.",
        ".KHhhhhhhhhhhJK.",
        ".KHhhhhJJJJhhjK.",
        ".KWHHHHhhhhJJjK.",
        ".KBbbbbbbbbbbBK.",
        ".KHJWWWBBuvvJBK.",
        ".KHJWjWBBnnnJBK.",
        ".KHJWWWBBjjjJBK.",
        ".KHJWjjBBjjjJBK.",
        ".KHJkkkkkkkkjBK.",
        ".KHJkVVU66LrkBK.",
        ".KHJkVIi5500kBK.",
        ".KHJkIIx54YYkBK.",
        ".KHJk66000yOkBK.",
        ".KHJkWw54332kBK.",
        ".KHJJJJjjjjjjBK.",
        ".KHJjKKKKKKjjBK.",
        ".KHJjK0110KjjBK.",
        ".KHJjK3552KjjBK.",
        ".KHJJjjjjjjjjBK.",
        ".KHJjjbbbbbbjBK.",
        ".KHJjbJjjj7jbbK.",
        ".KHJjbJjjj4jbbK.",
        ".KBjjbbbbbbbbBK.",
        ".K677655443321K.",
        ".K433322221110K.",
        ".KKKKKKKKKKKKKs.",
        "..ssssssssssssz.",
        "...zzzzzzzzzzz..",
    ],

    # 3. mc-in-opus-park-pillar (16x32): Parking Concrete Pillar (6px 3/4 concrete top, closed-loop 'B2' band, 45-deg hazard guard)
    "mc-in-opus-park-pillar": [
        "................",
        "..KKKKKKKKKKKK..",
        "..KQQqqqqqqGGK..",
        "..KQqGGGGggGCK..",
        "..KQqGGgGGGgCK..",
        "..KQqqGGGGggCK..",
        "..KWQQqqqqGGCK..",
        "..KQGggggggCCK..",
        "..KGgggggggCCK..",
        "..K3BBBBBBBB1K..",
        "..KHWWWjjWWWBK..",
        "..KHWjjWjjjWBK..",
        "..KHWWWjjWWWBK..",
        "..KHWjjWjWjjBK..",
        "..KHWWWjjWWWBK..",
        "..K2bbbbbbbb1K..",
        "..KQGggggggCCK..",
        "..KGggggccgCCK..",
        ".KKKKKKKKKKKKKK.",
        ".K*YY111*YY112K.",
        ".KYY111*YY111yK.",
        ".KY111*YY111yOK.",
        ".K111*YY111*yOK.",
        ".K11*YY111*Yy1K.",
        ".K1*YY111*YY11K.",
        ".K*YY111*YY110K.",
        ".Koy111oyy1100K.",
        ".KqqGGGGggggCCK.",
        ".KGgggggCCCCccK.",
        ".KKKKKKKKKKKKKs.",
        "..ssssssssssssz.",
        "...zzzzzzzzzzz..",
    ],

    # 4. mc-in-opus-shrine-stone-lantern (16x32): Lit Granite Shrine Toro Lantern (3/4 pagoda roof, moss, glowing fire chamber)
    "mc-in-opus-shrine-stone-lantern": [
        ".......KK.......",
        "......KQqK......",
        ".....KKgCKK.....",
        "....KQQqqGGK....",
        "...KQQqqGGGCK...",
        "..KQqqTtGGGGCK..",
        ".KWQqqqGGGGgCCK.",
        ".KQqGGGGggggcCK.",
        ".K6qqqGGGGggCcK.",
        "..KKccccccccKK..",
        "...KGGGGgggCK...",
        "...KGkY**YkCK...",
        "...KGk*WW*kCK...",
        "...KGky**ykCK...",
        "...KGkoYYokCK...",
        "..KQqGyYYyGgCK..",
        "..KGggggggggCK..",
        "...KKccccccKK...",
        "....KQGggCCK....",
        "....KQGggCCK....",
        "....KQqGGcCK....",
        "....KGgggCcK....",
        "....KQGggCCK....",
        "....KQGTtCCK....",
        "....KGgggCCK....",
        "...KQQqqGGGCK...",
        "..KWQqqGGGGgCK..",
        "..KGgggggggCCK..",
        "..KGgCKKKKCcCK..",
        "..KKKKssssKKKKs.",
        "...sssssssssssz.",
        "....zzzzzzzzzz..",
    ],

    # 5. mc-in-opus-studio-camera (16x32): Directional Broadcast Studio Camera (flared front-left matte box, ON-AIR tally, 3D tripod)
    "mc-in-opus-studio-camera": [
        "................",
        "......KKKKK.....",
        ".....K?R654K....",
        "....KK21K32KK...",
        ".KKKKK7665543K..",
        "K5432K6554432KK.",
        "K3001K7766543K2K",
        "K2VUiK4554?21K1K",
        "K2UIxK3663221K2K",
        "K1000K3443210KK.",
        ".KKKKK2332110K..",
        ".....K655432KK..",
        ".....K43321K.K6K",
        ".....K32210K..KK",
        "....KK65432KK...",
        "...K52K31K42K...",
        "...K41K31K41K...",
        "..K52KK31KK42K..",
        "..K41KK21KK31K..",
        "..K63KKKKKK52K..",
        "..K5443543343K..",
        ".K52K.K31K.K42K.",
        ".K41K.K21K.K31K.",
        ".K52K.K31K.K42K.",
        ".K41K.K21K.K31K.",
        ".K62K.K20K.K51K.",
        ".K41K.KKKK.K31K.",
        ".K20K.zssz.K20K.",
        "KKKKKzzzzzzKKKKK",
        ".sssszzzzzzssssz",
        "..zzzzzzzzzzzz..",
        "................",
    ],

    # 6. mc-in-opus-subway-pillar-sign (16x32): White-Tiled Subway Pillar with Clean Emerald Line Ring & Orange Exit Band
    "mc-in-opus-subway-pillar-sign": [
        "................",
        "..KKKKKKKKKKKK..",
        "..KWWwwwwwwvnK..",
        "..KWwvuuuuumnK..",
        "..KWwvummmumnK..",
        "..KWwvvvvvvunK..",
        "..KWWWWwwwwvnK..",
        "..KwvvummuvunK..",
        "..KummmmmmmnNK..",
        "..KdkkkkkkkkNK..",
        "..Kwww=LLwwvnK..",
        "..Kww=WWWEwvnK..",
        "..KwwLWlWEwvnK..",
        "..KwwLWWWEwvnK..",
        "..KwwwELEwwvnK..",
        "..KwwwwwwwwvnK..",
        "..Kww22w32wvnK..",
        "..Kw*YYYYYYyOK..",
        "..Kw**yWWWyOOK..",
        "..KwyYYYYyyoOK..",
        "..KdkkkkkkkkNK..",
        "..KWWwvwwvwunK..",
        "..KwvvvwvvvunK..",
        "..KummmmmmmnNK..",
        "..KWWwvvwwvunK..",
        "..KwvvvwwvvunK..",
        "..KummmmmmmnNK..",
        "..K7655443321K..",
        "..K4332222110K..",
        "..KKKKKKKKKKKks.",
        "...sssssssssssz.",
        "....zzzzzzzzzz..",
    ],

    # 7. mc-in-opus-train-pole (16x32): Stainless Stanchion Pole & Two Tapered Triangular Yellow Tsurikawa Straps
    "mc-in-opus-train-pole": [
        "....KKKKKKKK....",
        "...K77665432K...",
        "...K54W75321K...",
        "....KKW643KK....",
        "......KW5K......",
        "......K74K......",
        ".KKKKKKKKKKKKKK.",
        ".K7654KW5K6543K.",
        "..K2K.K74K.K2K..",
        "..K7K.KW5K.K7K..",
        ".K**K.K74K.K**K.",
        "K*kkYKKW5KK*kkYK",
        "K*..YKK74KK*..YK",
        "KY..yKKW5KKY..yK",
        "K*YYyKK74KK*YYyK",
        ".KKKK.KW5K.KKKK.",
        "......K74K......",
        ".....KKW5KK.....",
        "....K765443K....",
        "....KW5KK63K....",
        "....K74KK53K....",
        "....KW5KK63K....",
        "....K654432K....",
        ".....KK74KK.....",
        "......KW5K......",
        "......K74K......",
        ".....KKW5KK.....",
        "...KK76W643KK...",
        "...K65443321K...",
        "...KKKKKKKKKKs..",
        "....sssssssssz..",
        ".....zzzzzzzz...",
    ],

    # 8. mc-in-opus-mci-sofa-e (16x64): Sculpted 3-Seater Navy Sofa Facing East (L-stepped backrest, throw pillow, 3 scalloped seats)
    "mc-in-opus-mci-sofa-e": [
        "................",
        "..@@@@@.........",
        ".@H&&&^@........",
        ".@&&^^%@........",
        ".@&^^^%@@@@@@...",
        ".@&^^%H&&^^^%K..",
        ".@&^^%&&&^^^^%K.",
        ".@&^^%^^^^^^$%K.",
        ".@&^^%H&&&&^^%K.",
        ".@&^^$%%%%%%%#K.",
        ".@&^%########@..",
        ".@&^%$Hwvv%^^%K.",
        ".@&^%^wWWwv&&%K.",
        ".@&^%^vwwvu&&^K.",
        ".@&^%$Hvvuh&&^K.",
        ".@&^%#$hhh^&&^K.",
        ".@&^%^^&&&^^^$K.",
        ".@&^%^^$%&^^^$K.",
        ".@&^%^^^^^^^%$K.",
        ".@&^$%%%%%%%$#K.",
        ".@&^$%%%%%%$$K..",
        ".@^^########@...",
        ".@%#$%%%%%%%$K..",
        ".@&^%^&&&&^^%$K.",
        ".@&^%^&&&&&^^$K.",
        ".@&^%^^&&&&^^$K.",
        ".@&^%^^$%&^^^$K.",
        ".@&^%^^^&&^^^$K.",
        ".@&^%^^^^^^^%$K.",
        ".@&^%^^^^^^%%#K.",
        ".@&^$%%%%%%%$#K.",
        ".@&^$%%%%%%$$K..",
        ".@^^########@...",
        ".@%#$%%%%%%%$K..",
        ".@&^%^&&&&^^%$K.",
        ".@&^%^&&&&&^^$K.",
        ".@&^%^^&&&&^^$K.",
        ".@&^%^^$%&^^^$K.",
        ".@&^%^^^&&^^^$K.",
        ".@&^%^^^^^^^%$K.",
        ".@&^%^^^^^^%%#K.",
        ".@&^$%%%%%%%$#K.",
        ".@&^$%%%%%%$$K..",
        ".@&^%#######@...",
        ".@&&^%@@@@@@@...",
        ".@&&^%H&&^^^^K..",
        ".@H&&&^^^^^^^%K.",
        ".@&&&&&^^^^^^%K.",
        ".@^&&&&&&^^^%%K.",
        ".@^^^^^^^^^%%%K.",
        ".@H&&&&&&&^^^%K.",
        ".@%%%%%%%%%%%$K.",
        ".@%$$$$$$$$$$#K.",
        ".@$$^^^^^^^^$$K.",
        ".@$$%%%%%%%%%#K.",
        ".@$$$$$$$$$$$#K.",
        ".@###########0K.",
        ".KDDDDDDDDDDDDK.",
        ".D98DssssssD8DKs",
        ".D98DssssssD8DKs",
        ".KDDKssssssKDDsz",
        "..zsssssssssszz.",
        "...zzzzzzzzzzz..",
        "................",
    ],

    # 9. mc-in-opus-mci-sofa-w (16x64): Sculpted 3-Seater Navy Sofa Facing West (east L-stepped backrest, throw pillow, top-left lit)
    "mc-in-opus-mci-sofa-w": [
        "................",
        ".........@@@@@..",
        "........@H&&^%@.",
        "........@&^^%%@.",
        "...@@@@@@&^^%%@.",
        "..KH&&^^^%^^%%K.",
        ".KH&&&^^^^^^%%K.",
        ".K^&&^^^^^^^$%K.",
        ".KH&&&&&&^^^$%K.",
        ".K%%%%%%%%$$$#K.",
        "..@#########&%K.",
        ".K^&&%Hwvv#$^%K.",
        ".K^&&vwWWwu$^%K.",
        ".K^&&uvwwvn$^%K.",
        ".K^^%huvvnh$^%K.",
        ".K^^&&^hhh#$^%K.",
        ".K^^&&&^^^#$^%K.",
        ".K^^^$%&^^#$^%K.",
        ".K^^^^^^^%#$^%K.",
        ".K$%%%%%%$#$^%K.",
        "..K$%%%%%$#$^%K.",
        "...@########^%K.",
        "..K$%%%%%%#$%$K.",
        ".K^&&&&&^^#$^%K.",
        ".K^&&&&&&^#$^%K.",
        ".K^^&&&&^^#$^%K.",
        ".K^^^$%&^^#$^%K.",
        ".K^^^&&^^^#$^%K.",
        ".K^^^^^^^%#$^%K.",
        ".K%^^^^^%%#$^%K.",
        ".K$%%%%%%$#$^%K.",
        "..K$%%%%%$#$^%K.",
        "...@########^%K.",
        "..K$%%%%%%#$%$K.",
        ".K^&&&&&^^#$^%K.",
        ".K^&&&&&&^#$^%K.",
        ".K^^&&&&^^#$^%K.",
        ".K^^^$%&^^#$^%K.",
        ".K^^^&&^^^#$^%K.",
        ".K^^^^^^^%#$^%K.",
        ".K%^^^^^%%#$^%K.",
        ".K$%%%%%%$#$^%K.",
        "..K$%%%%%$#$^%K.",
        "...@#######$^%K.",
        "...@@@@@@@&^^%K.",
        "..KH&&^^^^&^^%K.",
        ".KH&&&^^^^^^^%K.",
        ".K&&&&&^^^^^^%K.",
        ".K^&&&&&&^^^%%K.",
        ".K^^^^^^^^^%%%K.",
        ".KH&&&&&&&^^^%K.",
        ".K%%%%%%%%%%%$K.",
        ".K%$$$$$$$$$$#K.",
        ".K$$^^^^^^^^$$K.",
        ".K$$%%%%%%%%%#K.",
        ".K$$$$$$$$$$$#K.",
        ".K###########0K.",
        ".KDDDDDDDDDDDDK.",
        ".D98DssssssD8DKs",
        ".D98DssssssD8DKs",
        ".KDDKssssssKDDsz",
        "..zsssssssssszz.",
        "...zzzzzzzzzzz..",
        "................",
    ],

    # 10. mc-in-opus-arcade-claw-machine (32x32): Symmetric Pink Neon UFO Catcher (2px marquee, 3D joystick, UFO claw, 4 plushies)
    "mc-in-opus-arcade-claw-machine": [
        "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",
        ".K!!MMMMMMMMMMMMFFFFFFFFFFFFPPK.",
        ".K!MMMwwwwwwwwwwwwwwwwwwFFFFFPK.",
        ".K!MMwvvvvvvvvuuuuuuuuuuvFFFFPK.",
        ".K!MMwvvummmmmmmmmmmmmuuvFFFFPK.",
        ".K!MMMwwwwwwwwwwwwwwwwwwFFFFFPK.",
        ".KW!!!!MMMMMMMMMMMMMFFFFFFFFpPK.",
        ".KPpFF!!FFVVVVFF****FFVVVVFFpPK.",
        ".KPpF*WW*FVwwVF*WWWW*FVwwVFFpPK.",
        ".KKKKKKKKKKKKKKKKKKKKKKKKKKKKKK.",
        "..K!MVVVVVVVV776677VVVVVVVVfpK..",
        "..K!MxxVUxxxxK!MMFKxxxxxxxifpK..",
        "..K!MxVUxxxxxK7654KxxxxxxxifpK..",
        "..K!MVUxxxxxxxK75KxxxxxxxxifpK..",
        "..K!Mx!x!xxxxK7KK5KxxxxxxxifpK..",
        "..K!MxMFMxxxxK6xx4KxxxxxxxifpK..",
        "..K!M!!MMFxxxx*xx*xx===LxxifpK..",
        "..K!M!kMkFxxx**YY*x=WWLLHHHfpK..",
        "..K!MMMwMFxx*kYYk*x=kWLkHkJfpK..",
        "..K!MFwWwFxx*R**R*xxLLLLhwhfpK..",
        "..K!MFFFF?!yyYYYYyyyllllJJJfpK..",
        ".KWwwwwww72wwwww*YwwVUwwwwwvnpK.",
        ".K!MMMMwwdkwwwwwyOwwiIwwwwwFFPK.",
        ".KW!!!!MMMMMFFFFFFFFffffffffpPK.",
        "..KPPPPPPPPPPPPppppppppppppppKs.",
        "..K!MFwwwwwwwwFFMwwwwwwwwwwfpKs.",
        "..K!MwKKKKKKKKwFMwK7654K?RwfpKs.",
        "..K!MwK001100KwFMwK5050KFFwfpKs.",
        "..K!MwK244431KwFMwK4332KvvufpKs.",
        "..KFFfmmmmmmmmffPpmmmmmmmmmppKs.",
        "..KK631KKKKKK520KKKKKK520KK31Ks.",
        "...zssssssssssssssssssssssssszz.",
    ],
}


def render_all() -> None:
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        ramps = json.load(f)["ramps"]
    with open(SPEC_PATH, "r", encoding="utf-8") as f:
        spec = json.load(f)

    sym = build_symbol_table(ramps)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = {item["id"]: item for item in spec["items"]}
    if set(spec_items.keys()) != set(SPRITES.keys()):
        missing = set(spec_items.keys()) - set(SPRITES.keys())
        extra = set(SPRITES.keys()) - set(spec_items.keys())
        raise RuntimeError(f"Sprite ID mismatch! missing={missing}, extra={extra}")

    for item in spec["items"]:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        rows = SPRITES[item_id]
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
