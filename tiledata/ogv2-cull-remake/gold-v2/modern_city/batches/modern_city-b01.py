#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for modern_city-b01 (10 items).

Every sprite is authored as an explicit pixel-by-pixel character grid using
locked colors from harness/object-gen-v2/palettes/hunter-gate.json.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255),
and strict 3/4 orthographic physical depth.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b01_out"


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
        # Steel / chrome / dark housings
        "0": c("steel", 0),      # #151f2a deep visor recess
        "1": c("steel", 1),      # #29333e dark anthracite housing
        "2": c("steel", 2),      # #424c58 dark-mid steel
        "3": c("steel", 3),      # #5f6a75 mid steel
        "4": c("steel", 4),      # #808b96 lit steel top
        "5": c("steel", 5),      # #a3aeba bright steel bevel
        "6": c("steel", 6),      # #c7d2dd chrome highlight
        # Whites / marble / clinical body
        "W": c("white", 6),      # #f7faff pure specular gleam
        "w": c("coolwhite", 5),  # #eaf2fb bright cool white
        "v": c("coolwhite", 4),  # #d9e3ed light cool white
        "u": c("coolwhite", 3),  # #c1cbd7 mid cool white
        "q": c("coolwhite", 2),  # #a2adbb marble vein / shade
        "m": c("coolwhite", 1),  # #7e8a99 clinical side shade
        "n": c("coolwhite", 0),  # #5a6676 clinical dark edge
        # Red signal & dusty-rose velvet cushion
        "r": c("red", 0),        # #3d0e2d unlit red recess
        "R": c("red", 1),        # #641739 deep crimson / rose shadow
        "a": c("red", 2),        # #8c2848 mid crimson
        "A": c("red", 3),        # #b3445c lit red / rose bolster
        "p": c("red", 4),        # #d06b76 coral-red glow
        "P": c("red", 5),        # #e49b99 hot red core
        "f": c("pink", 2),       # #984c6a dusty rose stitch
        "F": c("pink", 3),       # #c47088 dusty rose top
        "i": c("pink", 4),       # #e09aa8 plush rose highlight
        "I": c("pink", 5),       # #f4c8cc rose velvet specular
        # Amber signal / yellow tactile block / brass & warm wood highlight
        "o": c("orange", 0),     # #4a2028 unlit amber recess
        "O": c("orange", 1),     # #783420 deep amber shadow
        "y": c("orange", 2),     # #a85420 amber front bevel
        "Y": c("orange", 3),     # #d07a2c golden tactile mid
        "g": c("orange", 4),     # #e8a448 bright tactile yellow
        "G": c("orange", 5),     # #f6cc7c yellow dome specular
        "c": c("cha", 5),        # #b47a4c warm brass / honey wood
        "C": c("cha", 6),        # #d0a068 warm gold highlight
        "H": c("cha", 7),        # #e8c890 pale gold wood gleam
        # Emerald green signal
        "e": c("foliage", 1),    # #0c3431 unlit green recess
        "E": c("foliage", 2),    # #094d3f dim green glass
        "l": c("foliage", 4),    # #278e67 lit green rim
        "L": c("foliage", 5),    # #4abb81 bright signal green
        "M": c("foliage", 6),    # #88d7a2 glowing green core
        "J": c("green", 5),      # #a0dca0 hot green LED specular
        # Medical teal, saline glass, sapphire blue
        "t": c("teal", 1),       # #144a50 deep teal
        "T": c("teal", 2),       # #20706c teal shade
        "h": c("teal", 3),       # #3c9888 medical teal face
        "S": c("teal", 4),       # #6cbca0 medical teal bevel
        "x": c("glass", 2),      # #224868 deep glass
        "X": c("glass", 3),      # #346a86 mid saline glass
        "Z": c("glass", 4),      # #5490a8 lit saline glass
        "Q": c("glass", 5),      # #86b8c8 pale cyan glass
        "U": c("glass", 6),      # #c4e0e4 glass gleam
        "b": c("blue", 2),       # #2c4c90 sapphire shade
        "B": c("blue", 3),       # #4470b0 sapphire mid
        "N": c("blue", 4),       # #6c98cc sapphire bevel
        "V": c("blue", 5),       # #a0c0e0 pale blue accent
        # Café walnut wood
        "D": c("darkwood", 0),   # #120d14 crisp dark wood outline
        "7": c("floorwood", 0),  # #33232c rear leg dark wood
        "8": c("floorwood", 1),  # #4d373a shaded wood apron
        "9": c("floorwood", 2),  # #6b514d mid-dark walnut
        "$": c("floorwood", 3),  # #8b6f69 warm walnut mid
        "%": c("floorwood", 4),  # #ab9188 lit wooden seat top
        "^": c("floorwood", 5),  # #c5b5aa sunlit wood chamfer
    }


SPRITES: dict[str, list[str]] = {
    # 1. mc-anim-ped-signal-ew (16x48): EW Pedestrian Signal (side-cantilevered 3/4 housing, crisp green walking figure)
    "mc-anim-ped-signal-ew": [
        "................",
        "..........KKK...",
        ".........K653K..",
        ".........K542K..",
        "..KKKKKKK.K41K..",
        ".K4555432KK52K..",
        ".K54443321K62K..",
        ".K66555432K51K..",
        ".K00000001K62K..",
        "K00rrRrr01562K..",
        "K0rrRaRrr1451K..",
        ".K0rrRrr01K62K..",
        ".K0rrRrr01K51K..",
        ".K0rRrRr01K62K..",
        ".K22211122K51K..",
        ".K00000001K62K..",
        "K00eeJee01562K..",
        "K0elLMLle1451K..",
        ".K0elMLee1K62K..",
        ".K0eeLMle1K51K..",
        ".K0el0eLe1K62K..",
        ".K0le00el1K51K..",
        ".K12222211K62K..",
        "..KKKKKKKKK51K..",
        "..........K62K..",
        "..........K51K..",
        ".........KK62K..",
        "........KGG52K..",
        "........KgYw3K..",
        "........KYYB3K..",
        "........KgRp2K..",
        "........KyyO1K..",
        ".........KK51K..",
        "..........K62K..",
        "..........K51K..",
        ".........KK65KK.",
        ".........K5432K.",
        "..........K62K..",
        "..........K51K..",
        "..........K62K..",
        ".........KK53KK.",
        "........K565431K",
        ".......K6w65432K",
        ".......K2443211K",
        ".......KK1221KKs",
        "........KKKKKKss",
        ".........zzzzss.",
        "................",
    ],
    # 2. mc-anim-ped-signal-ns (16x48): NS Pedestrian Signal (front 3/4 housing, crisp red standing figure)
    "mc-anim-ped-signal-ns": [
        "................",
        "......KKKK......",
        ".....K6542K.....",
        "...KKK5431KKK...",
        "..K4555443321K..",
        "..K5443334432K..",
        "..K6665555443K..",
        "..K1000000001K..",
        "..K10rrPPrr01K..",
        "..K10rApppAr1K..",
        "..K10rApppAr1K..",
        "..K10rrppprr1K..",
        "..K10rrApArr1K..",
        "..K10rrArArr1K..",
        "..K2332222211K..",
        "..K1000000001K..",
        "..K10eeeeee01K..",
        "..K10eeEEee01K..",
        "..K10eEEEEe01K..",
        "..K10eeEEee01K..",
        "..K10eE00Ee01K..",
        "..K10eeeeee01K..",
        "..K1222222211K..",
        "...KKKK64KKKK...",
        "......K531K.....",
        "......K642K.....",
        ".....KK531KK....",
        "....Kwwuuq31K...",
        "....KwBBBw21K...",
        "....KvuGGu21K...",
        "....KugRgu21K...",
        "....Kmqyym11K...",
        ".....KK111KK....",
        "......K642K.....",
        "......K531K.....",
        ".....KK654KK....",
        ".....K54321K....",
        "......K642K.....",
        "......K531K.....",
        "......K642K.....",
        ".....KK543KK....",
        "....K5665431K...",
        "...K6ww654321K..",
        "...K244332211Ksz",
        "...KK1222211KKss",
        "....KKKKKKKKKssz",
        "......zzzzssss..",
        "................",
    ],
    # 3. mc-anim-signal-ew (16x48): EW Vehicle 3-Lamp Signal (cantilevered horizontal 3-aspect + truss & road plaque)
    "mc-anim-signal-ew": [
        "................",
        "...........KKK..",
        "..........K652K.",
        "..........K541K.",
        ".KKKKKKKKKK642K.",
        "K4555554433541K.",
        "K5444443332642K.",
        "K6666555443531K.",
        "K0000100010002K.",
        "K0Rar1oOo1JMM2K.",
        "K0aRr1OyO1MLl2K.",
        "K0rrr1ooo1lle1K.",
        "K1222212212221K.",
        ".KKKKKKKKK6531K.",
        "...KKKKKK43K42K.",
        "..KVVNNNBK5431K.",
        "..KNwwwwBK.K42K.",
        "..KBBwwBBK.K31K.",
        "...KKKKKKK5432K.",
        ".........K4321K.",
        "..........K642K.",
        "..........K531K.",
        "..........K642K.",
        ".........KK531K.",
        "........K56542K.",
        ".......K5443321K",
        ".......K6432431K",
        ".......K5432Gg1K",
        ".......K5432Yy1K",
        ".......K5412321K",
        ".......K5432321K",
        ".......K2322211K",
        "........KKK111K.",
        "..........K642K.",
        "..........K531K.",
        ".........KK653KK",
        ".........K54321K",
        "..........K642K.",
        "..........K531K.",
        "..........K642K.",
        ".........KK543KK",
        "........K566542K",
        ".......K6ww6532K",
        ".......K2443211K",
        ".......KK1221KKs",
        "........KKKKKKss",
        ".........zzzzss.",
        "................",
    ],
    # 4. mc-anim-signal-ns (16x48): NS Vehicle 3-Lamp Signal (vertical 3-aspect 3/4 housing + controller box)
    "mc-anim-signal-ns": [
        "................",
        "......KKKK......",
        "....KK6542KK....",
        "...K45555432K...",
        "...K54434432K...",
        "...K66655543K...",
        "...K10000001K...",
        "..K00rPppAr00K..",
        "..K01pPPpAa10K..",
        "...K1aAppaR1K...",
        "...K21rrrr12K...",
        "...K10000001K...",
        "..K00ooOOoo00K..",
        "..K01oOyyOo10K..",
        "...K1oOyyOo1K...",
        "...K21oooo12K...",
        "...K10000001K...",
        "..K00eeEEee00K..",
        "..K01eEEEEe10K..",
        "...K1eEEEEe1K...",
        "...K21eeee12K...",
        "...K12222221K...",
        "....KKK64KKK....",
        "......K531K.....",
        "......K642K.....",
        "....KKK531KKK...",
        "...K566554432K..",
        "...K644332431K..",
        "...K543332Gg1K..",
        "...K541332Yy1K..",
        "...K543332321K..",
        "...K233222211K..",
        "....KKK111KKK...",
        "......K642K.....",
        "......K531K.....",
        ".....KK654KK....",
        ".....K54321K....",
        "......K642K.....",
        "......K531K.....",
        "......K642K.....",
        ".....KK543KK....",
        "....K5665431K...",
        "...K6ww654321K..",
        "...K244332211Ksz",
        "...KK1222211KKss",
        "....KKKKKKKKKssz",
        "......zzzzssss..",
        "................",
    ],
    # 5. mc-in-mci-tactile (16x16): Yellow Tactile Paving Block (16 crisp separated 3D blister domes + 2px 3/4 front bevel)
    "mc-in-mci-tactile": [
        "kddddddddddddddk",
        "kGGGGGGGGGggggyK",
        "kGGgGGgGGgGGgYyK",
        "kGgOGgOGgOGgOYyK",
        "kggggggggYYYYYyK",
        "kGGgGGgGGgGGgYyK",
        "kGgOGgOGgOGgOYyK",
        "kgggggggYYYYYYyK",
        "kGGgGGgGGgGGgYyK",
        "kGgOGgOGgOGgOYyK",
        "kggggggYYYYYYYyK",
        "kGGgGGgGGgGGgYyK",
        "kGgOGgOGgOGgOYyK",
        "kggggYYYYYYYYyyK",
        "kyyyyyyyyOOOOOOK",
        "KKKKKKKKKKKKKKKK",
    ],
    # 6. mc-in-mci-bar-stool (16x32): Tall Rose-Velvet Bar Stool (plush dome cushion + brass studs + 3/4 ring + chrome base)
    "mc-in-mci-bar-stool": [
        "................",
        "................",
        "................",
        "....KKKKKKKK....",
        "..KKIIIiiFFFKK..",
        ".KIIIiiiFFFFppK.",
        ".KIIiiFFfpFFppK.",
        ".KiFFFFippppppK.",
        "..KiiFFFpppppAK.",
        "..KAAAAaaaaaaRK.",
        "..KaCaAaCaAaCRK.",
        "...KRRRRRRRRRK..",
        "....KK10001KK...",
        "......K653K.....",
        "......Kw52K.....",
        "......Kw52K.....",
        "......K642K.....",
        "....KK36422KK...",
        "...K54Kw52K31K..",
        "...K65ww65542K..",
        "....KKK141KKK...",
        "......Kw52K.....",
        "......Kw52K.....",
        "......K642K.....",
        ".....KK542KK....",
        "...KK5ww6542KK..",
        "..K6www6543211K.",
        "..K23443322111Ks",
        "...KKKKKKKKKKKss",
        ".....zzzzzsssss.",
        "................",
        "................",
    ],
    # 7. mc-in-mci-cafe-chair-w (16x32): West-Facing Café Chair (5px 3/4 wood seat + 2-post East backrest + 4 distinct staggered legs)
    "mc-in-mci-cafe-chair-w": [
        "................",
        "................",
        "................",
        "........DDDD....",
        ".......DH^^%DD..",
        ".......D^%%$H^D.",
        ".......D%$99%$9D",
        ".......D$8DD$$8D",
        ".......D$8D.D$8D",
        ".......DH^%DD$8D",
        ".......D^%$9^$8D",
        ".......D%$99$$8D",
        ".......D98DDD$8D",
        "...DDDDD$8D..$8D",
        "..DH^^^^%9D.D$8D",
        ".DH^^%%%%$9DD$8D",
        ".D^^%%%$$%$98$8D",
        ".D^%%%$$$$$98$8D",
        ".DH^^%%%%$$$998D",
        ".D$$$$$$9999887D",
        ".D9998888887777D",
        ".D%$DD87D..D8$8D",
        ".D$9DD87D..D7$8D",
        ".D$98887D..D7$8D",
        ".D$9DD87D..D797D",
        ".D$9DDDDz..DD97D",
        ".D$8D.zzzzzzD97D",
        ".D97D..zzzzsD87D",
        "..DDDssszzzzDDDs",
        "...zzzz......sss",
        "................",
        "................",
    ],
    # 8. mc-in-mci-cafe-table (16x32): Café Round Carrara Marble Bistro Table (true elliptical 3/4 veined marble slab + pedestal)
    "mc-in-mci-cafe-table": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "....KKKKKKKK....",
        "..KKWWWWwwwwKK..",
        ".KWWWWwqwvvvvvK.",
        "KWWwwwwvqvvquuuK",
        "KWWwwqwwvvqmvuuK",
        "KWwwwwqvvvvuqumK",
        ".KwwvvvqvvuuumK.",
        ".KuuuuqqqmmmmnK.",
        "..KmmmmnnnnnnK..",
        "...KKKKKKKKKK...",
        ".....K1001K.....",
        "......K542K.....",
        "......K642K.....",
        "......K542K.....",
        ".....KK653KK....",
        ".....K56432K....",
        "......K542K.....",
        "......K642K.....",
        ".....KK542KK....",
        "...KK56w6542KK..",
        "..K56ww6543211K.",
        "..K23432123211Ks",
        "...KKK11111KKKss",
        ".....KKKKKKKsssz",
        ".......zzzzsss..",
        "................",
        "................",
    ],
    # 9. mc-in-mci-iv-stand (16x32): Hospital IV Drip Stand (saline bag + drip chamber + secondary bottle + pump + 5-star casters)
    "mc-in-mci-iv-stand": [
        "................",
        "...KKK....KKK...",
        "..K6w5KKKK5w6K..",
        "..K5K566654K4K..",
        "..KK.KKw4KK.KK..",
        "..KUK.Kw4K.KUK..",
        ".KUwUKKw4KKQvQK.",
        ".KUZZKKw4KKQZQK.",
        ".KWBBKK64KKXXXK.",
        ".KWWZKKw4K.KppK.",
        ".KZZXKK64K..KK..",
        ".KXXXK.Kw4K.....",
        "..KZXK.K64K.....",
        "...KUK.Kw4K.....",
        "...KZK.TSThK....",
        "....KQQThTTK....",
        ".....KKwvv6K....",
        ".....Kw0J0uK....",
        ".....KvuuumK....",
        "......KKKKK.....",
        ".......Kw4K.....",
        ".......K64K.....",
        ".......Kw4K.....",
        ".......K64K.....",
        "......KK53KK....",
        "...KKK565432KKK.",
        "..K521K4542K125K",
        ".K64KK.K53K.KK3K",
        ".K10K..K10K..K10",
        "..KKss..KKss..KK",
        "....zzzz..zzzz..",
        "................",
    ],
    # 10. mc-in-mci-med-cart (16x32): Hospital Medication Cart (recessed 3/4 bottle tray + 4 color drawers + clean 4-wheel clearance)
    "mc-in-mci-med-cart": [
        "................",
        ".......KK.......",
        "..KKKKKWWKKKKK..",
        ".K6555KZZK5543K.",
        ".K6qqWKgZUqpAqK.",
        ".K6qggWZXWWvvmK.",
        "KK6qYWKXXmWvqmK.",
        "K5KqOOqummqqqmK.",
        "K6KvvvuuuuqqmmK.",
        "K5KWWWWWwwwww6K.",
        "K2K21111111112K.",
        ".KKwppwwwwppAmK.",
        "..KwAWp333AAamK.",
        "..KvaaaaaaaaRnK.",
        "..Kw111111111nK.",
        "..KwggwwwwggYmK.",
        "..KwYWg333YYymK.",
        "..KvyyyyyyyyOnK.",
        "..Kw111111111nK.",
        "..KwSSwwwwSShmK.",
        "..KwhWS333hhTmK.",
        "..KvTTTTTTTTtnK.",
        "..Kw111111111nK.",
        "..KwNNwwwwNNBmK.",
        "..KwBWN333BBbmK.",
        "..Kvbbbbbbbb1nK.",
        "..K56655444332K.",
        "..K52K10..10K42K",
        "..K10Kss..ssK10K",
        "...KKzzzzzzzzKKs",
        "....sssssssssss.",
        "................",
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
