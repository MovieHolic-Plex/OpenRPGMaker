#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Fallen Star P2 Wave 5:
Dungeon & Royal-Town Outdoor Props (6 sprites, 1x RGBA PNGs).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Constraints:
  - Exact pixel dimensions
  - palette_violations == 0
  - alpha_violations == 0 (alpha in {0, 255} only)
  - pure_black (#000000) == 0
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def load_palette(path: Path) -> set[tuple[int, int, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    for colors in data["ramps"].values():
        for hex_str in colors:
            h = hex_str.lstrip("#")
            allowed.add((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
    return allowed


def hex_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# Locked tokens from fable-city.json
PAL: dict[str, tuple[int, int, int, int] | None] = {
    "..": None,
    # kuro & ink & asphalt
    "K0": hex_rgba("#14121f"),
    "K1": hex_rgba("#201e30"),
    "K2": hex_rgba("#2f2e42"),
    "K3": hex_rgba("#414257"),
    "I0": hex_rgba("#1a1226"),
    "I1": hex_rgba("#2b203f"),
    "A0": hex_rgba("#1c1a2c"),
    "A1": hex_rgba("#2a2838"),
    "N0": hex_rgba("#0e1030"),
    # steel & coolwhite & white
    "S0": hex_rgba("#1c1c2c"),
    "S1": hex_rgba("#30303f"),
    "S2": hex_rgba("#484a58"),
    "S3": hex_rgba("#646874"),
    "S4": hex_rgba("#848a92"),
    "S5": hex_rgba("#a8aeb0"),
    "S6": hex_rgba("#cdd2d0"),
    "W4": hex_rgba("#dde2e8"),
    "W5": hex_rgba("#eef2f2"),
    "W6": hex_rgba("#fcfaf4"),
    # yellow (gold / brass / lantern core) & orange
    "Y1": hex_rgba("#7a5420"),
    "Y2": hex_rgba("#aa8024"),
    "Y3": hex_rgba("#d4ac38"),
    "Y4": hex_rgba("#ecd060"),
    "Y5": hex_rgba("#f8eca0"),
    "O1": hex_rgba("#783420"),
    "O2": hex_rgba("#a85420"),
    "O3": hex_rgba("#d07a2c"),
    "O4": hex_rgba("#e8a448"),
    "O5": hex_rgba("#f6cc7c"),
    # red & maple (crimson tabard / cape)
    "R0": hex_rgba("#3a1030"),
    "R1": hex_rgba("#641a30"),
    "R2": hex_rgba("#8e2a30"),
    "R3": hex_rgba("#b84434"),
    "R4": hex_rgba("#d86a44"),
    "M1": hex_rgba("#4c1428"),
    "M2": hex_rgba("#701c2c"),
    # wood, cedar, darkwood
    "D0": hex_rgba("#140c14"),
    "D1": hex_rgba("#22141c"),
    "D2": hex_rgba("#331e22"),
    "U0": hex_rgba("#1e1420"),
    "U1": hex_rgba("#33202a"),
    "U2": hex_rgba("#4a2e2c"),
    "U3": hex_rgba("#633f2e"),
    "U4": hex_rgba("#7e5536"),
    "U5": hex_rgba("#9b6f44"),
    "U6": hex_rgba("#b88c5c"),
    "C3": hex_rgba("#9a7048"),
    "C4": hex_rgba("#b88e5c"),
    "C5": hex_rgba("#d2ac78"),
    "C6": hex_rgba("#e6c898"),
    # pavement, concrete, ibushi, flagstone
    "P0": hex_rgba("#2a2640"),
    "P1": hex_rgba("#403a56"),
    "P2": hex_rgba("#5a546c"),
    "P3": hex_rgba("#767084"),
    "P4": hex_rgba("#948e98"),
    "P5": hex_rgba("#b2aca8"),
    "P6": hex_rgba("#cec8bc"),
    "N3": hex_rgba("#908a94"),
    "N4": hex_rgba("#b0aaa6"),
    "N5": hex_rgba("#cdc8ba"),
    "N6": hex_rgba("#e6e2d0"),
    "B2": hex_rgba("#464558"),
    "B3": hex_rgba("#5f5f70"),
    "B4": hex_rgba("#7c7d88"),
    "B5": hex_rgba("#9c9ca0"),
    "B6": hex_rgba("#bdbcb6"),
    "B7": hex_rgba("#dcd9cc"),
    "F2": hex_rgba("#605f52"),
    "F3": hex_rgba("#7e7c68"),
    "F4": hex_rgba("#9c9a82"),
    # moss & foliage
    "G0": hex_rgba("#232a1c"),
    "G1": hex_rgba("#3a4526"),
    "G2": hex_rgba("#566432"),
    "G3": hex_rgba("#768644"),
    "G4": hex_rgba("#98a85e"),
    "G5": hex_rgba("#bcc884"),
    # teal & glass (waystone runes)
    "T0": hex_rgba("#0c2a34"),
    "T1": hex_rgba("#144a50"),
    "T2": hex_rgba("#20706c"),
    "T3": hex_rgba("#3c9888"),
    "T4": hex_rgba("#6cbca0"),
    "T5": hex_rgba("#a4dcc0"),
    "L4": hex_rgba("#86b8c8"),
    "L5": hex_rgba("#c4e0e4"),
}


def render_grid(rows: list[str], expected_size: tuple[int, int]) -> Image.Image:
    w, h = expected_size
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, line in enumerate(rows):
        tokens = line.split()
        assert len(tokens) == w, f"Row {y}: expected {w} tokens, got {len(tokens)} ({line})"
        for x, tok in enumerate(tokens):
            assert tok in PAL, f"Unknown token {tok!r} at ({x}, {y})"
            val = PAL[tok]
            if val is not None:
                px[x, y] = val
    return im


def build_armor_stand() -> Image.Image:
    """1. fs-p2-bd-dungeon-theme-armor-stand.png (16x32)
    Noble medieval steel plate armor stand: crested visored close-helm,
    broad pauldrons & peascod breastplate with gold trim & crimson tabard/cape edge,
    mounted on a sturdy 3/4 oak plinth stand.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. K0 R3 R2 K0 .. .. .. .. .. ..",  # 01 crimson crest plume + steel comb
        ".. .. .. .. .. K0 W5 S6 R2 R1 K0 .. .. .. .. ..",  # 02 helm crest & plume tail
        ".. .. .. .. K0 S5 W5 S6 S4 S2 R1 K0 .. .. .. ..",  # 03 helm skull 3/4 dome
        ".. .. .. .. K0 S6 S5 S6 S4 S3 S1 K0 .. .. .. ..",  # 04 visor brow
        ".. .. .. .. K0 S3 K0 S6 K0 K0 S1 K0 .. .. .. ..",  # 05 stepped knight visor slits + nasal ridge
        ".. .. .. .. K0 S5 S6 W4 S4 S2 S1 K0 .. .. .. ..",  # 06 pointed steel bevor
        ".. .. .. .. .. K0 S5 S6 S3 S2 K0 .. .. .. .. ..",  # 07 chin guard taper
        ".. .. .. .. K0 Y3 Y4 Y5 Y3 Y2 Y1 K0 .. .. .. ..",  # 08 gold-trimmed gorget collar
        ".. .. K0 K0 Y4 S6 S5 Y4 Y3 S4 S3 Y2 K0 K0 .. ..",  # 09 broad pauldrons + gold chest rim
        ".. K0 W5 S6 S5 S4 S6 W4 S4 S3 S4 S3 S2 K0 .. ..",  # 10 layered pauldrons & upper cuirass
        ".. K0 S6 S4 S2 S5 S5 W4 S4 S2 S1 S3 S1 K0 .. ..",  # 11 pauldron lames + peascod ridge
        ".. K0 Y4 Y3 K0 S5 S6 S6 S3 S2 K0 Y3 Y2 K0 .. ..",  # 12 gold pauldron rims + sculpted chest
        ".. K0 R2 M1 K0 S4 S5 S6 S4 S2 K0 M1 R1 K0 .. ..",  # 13 crimson cape edges + lower cuirass
        ".. .. K0 S5 S3 K0 S4 S5 S3 K0 S3 S1 K0 .. .. ..",  # 14 steel vambraces + waist taper
        ".. .. K0 S4 S2 R2 Y3 Y4 Y3 R1 S2 S1 K0 .. .. ..",  # 15 gold waist belt + cape peek
        ".. .. K0 Y3 K0 Y2 Y4 Y5 Y3 Y1 K0 Y2 K0 .. .. ..",  # 16 ornate belt buckle & gauntlet cuffs
        ".. .. K0 R2 K0 S5 S4 R3 R2 S3 S2 K0 R1 K0 .. ..",  # 17 upper steel tassets + crimson tabard
        ".. .. .. K0 S6 S4 R3 Y4 R2 R1 S4 S2 K0 .. .. ..",  # 18 fluted tassets + heraldic gold line
        ".. .. .. K0 S5 S3 R3 Y3 R2 R1 S3 S1 K0 .. .. ..",  # 19 tasset lames + crimson tabard
        ".. .. .. K0 Y3 S2 R2 Y3 R2 R1 S2 Y2 K0 .. .. ..",  # 20 gold-edged tasset tips
        ".. .. .. .. K0 K0 R2 Y4 Y3 R1 K0 K0 .. .. .. ..",  # 21 crimson tabard lower banner
        ".. .. .. .. .. K0 Y3 Y4 Y3 Y2 K0 .. .. .. .. ..",  # 22 gold tabard hem
        ".. .. .. .. .. K0 U0 C5 U4 U2 K0 .. .. .. .. ..",  # 23 turned oak stand post
        ".. .. .. .. .. K0 U0 C5 U5 U2 K0 .. .. .. .. ..",  # 24 oak post shaft
        ".. .. .. .. K0 S2 S4 S5 S3 S2 S1 K0 .. .. .. ..",  # 25 iron post mounting flange
        ".. .. K0 U0 C6 C6 C5 C5 C4 U5 U4 U3 U0 K0 .. ..",  # 26 3/4 oak plinth top plane (back)
        ".. .. K0 C6 C5 C5 C4 C4 U5 U5 U4 U3 U2 K0 .. ..",  # 27 3/4 oak plinth top plane (front bevel)
        ".. .. K0 U4 Y3 U3 U4 U4 U3 U3 U2 Y2 U1 K0 A0 ..",  # 28 carved oak plinth face + brass studs
        ".. .. K0 U4 U3 U2 U3 U3 U2 U2 U1 U1 D1 K0 A0 ..",  # 29 oak plinth lower molding
        ".. K0 D0 U3 U2 U2 U2 U2 U1 U1 D1 D1 D0 D0 A0 ..",  # 30 stepped oak footing
        ".. K0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 A0 A0 ..",  # 31 grounded base & cast shadow
    ]
    return render_grid(rows, (16, 32))


def build_waystone() -> Image.Image:
    """2. fs-p2-bd-dungeon-theme-waystone.png (16x32)
    Weathered forest waystone monolith: carved grey granite obelisk with mossy
    shoulders, faintly glowing teal/gold directional rune emblem, stepped mossy base.
    """
    rows = [
        ".. .. .. .. .. .. .. K1 K1 .. .. .. .. .. .. ..",  # 00 apex tip
        ".. .. .. .. .. .. K0 N6 B6 K0 .. .. .. .. .. ..",  # 01 granite pyramidion
        ".. .. .. .. .. K0 N6 B6 B5 B4 K0 .. .. .. .. ..",  # 02 3/4 lit left & shaded right
        ".. .. .. .. K0 N6 N5 B6 B5 B3 B2 K0 .. .. .. ..",  # 03 obelisk upper bevel
        ".. .. .. .. K0 N5 B6 B5 B4 B3 B2 K0 .. .. .. ..",  # 04 obelisk cap base
        ".. .. .. K0 G4 G5 N5 B5 B4 B3 G3 G2 K0 .. .. ..",  # 05 mossy upper shoulder ledge
        ".. .. K0 G4 G5 G4 G3 B6 B5 G4 G3 G2 G1 K0 .. ..",  # 06 thick forest moss on shoulders
        ".. .. K0 G3 G4 G3 G2 P4 P3 B3 G2 G1 B2 K0 .. ..",  # 07 overhanging moss cushions
        ".. .. .. K0 G2 G1 P2 P1 P1 P1 B2 K2 K0 .. .. ..",  # 08 carved neck groove under shoulders
        ".. .. .. K0 B7 B6 B5 B5 B4 B3 B2 K2 K0 .. .. ..",  # 09 upper monolith shaft bevel
        ".. .. .. K0 B6 B5 P3 T0 T0 P3 B3 B2 K0 .. .. ..",  # 10 rune recess top
        ".. .. .. K0 B6 P4 T0 T4 Y4 T0 B3 B2 K0 .. .. ..",  # 11 north directional gold/teal point
        ".. .. .. K0 B6 T0 T4 Y5 Y5 T4 T0 B2 K0 .. .. ..",  # 12 glowing compass-star upper
        ".. .. .. K0 B6 T0 T5 Y4 Y5 Y4 T3 B2 K0 .. .. ..",  # 13 directional east-pointing gold chevron
        ".. .. .. K0 B6 P4 T0 T4 Y4 T5 T0 B2 K0 .. .. ..",  # 14 compass rune center-right pointer
        ".. .. .. K0 B6 B5 T2 T0 T4 T0 B3 B2 K0 .. .. ..",  # 15 rune stem upper
        ".. .. .. K0 B6 P4 T0 L5 T5 T0 B3 B2 K0 .. .. ..",  # 16 secondary wayfinder glyph
        ".. .. .. K0 B6 B5 T3 T4 L4 P3 B3 B2 K0 .. .. ..",  # 17 glyph lower glow
        ".. .. .. K0 B6 B5 P3 T0 T2 P3 B3 B2 K0 .. .. ..",  # 18 carved rune tail
        ".. .. .. K0 B6 B5 B4 P3 P3 B4 B3 B2 K0 .. .. ..",  # 19 weathered granite face
        ".. .. .. K0 B6 P2 P1 B5 B4 B3 B2 K2 K0 .. .. ..",  # 20 horizontal age crack
        ".. .. .. K0 B6 B6 B5 B4 B4 B3 B2 K2 K0 .. .. ..",  # 21 lower granite shaft
        ".. .. .. K0 G4 B5 B5 B4 B3 G3 B2 K2 K0 .. .. ..",  # 22 lichen & creeping moss
        ".. .. .. K0 G3 G2 B5 B4 G4 G2 B2 K2 K0 .. .. ..",  # 23 moss meeting upper plinth
        ".. .. K0 N5 G4 G3 N5 B6 B5 G3 G2 B3 B2 K0 .. ..",  # 24 stepped plinth 3/4 top ledge
        ".. .. K0 G3 G2 G1 B5 B4 B4 B3 G2 G1 P1 K0 .. ..",  # 25 stepped plinth face
        ".. .. K0 G2 P3 P3 P3 P3 P2 P2 P1 P1 K2 K0 .. ..",  # 26 plinth masonry joint
        ".. K0 G4 G5 G3 N5 N4 B5 B4 F4 G4 G3 P2 P1 K0 ..",  # 27 wide mossy base slab 3/4 top
        ".. K0 G3 G4 G2 F4 F3 F3 F3 F2 G3 G2 P1 K2 K0 A0",  # 28 base slab mossy bevel
        ".. K0 G1 G2 F3 F3 F2 K1 F2 F2 G1 P1 K1 K1 K0 A0",  # 29 carved stone blocks & moss
        ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 A0 A0",  # 30 grounded base & cast shadow
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 31 bottom alignment margin
    ]
    return render_grid(rows, (16, 32))


def build_cracked_floor() -> Image.Image:
    """3. fs-p2-bd-dungeon-theme-cracked-floor.png (32x32)
    Cracked stone floor pitfall trap: flat 3/4 fractured dungeon stone slabs
    splitting outward radially around a jagged dark abyssal fissure with crisp
    broken bevel edges and visible north inner slab thickness.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. K2 P3 P2 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. K2 P4 P3 K0 P5 P3 P2 K2 .. .. .. .. .. K2 P3 P2 .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. K2 P4 P3 P3 P2 P3 P3 P3 K0 P4 P3 P3 P3 P3 P2 K2 .. K2 P4 K0 P4 P2 .. .. .. .. .. ..",  # 02
        ".. .. .. K2 P4 K0 P5 P3 P3 P3 B3 P2 P3 K0 P4 B3 P3 P3 P3 P3 P2 P3 K0 P5 P3 P2 K2 .. .. .. .. ..",  # 03
        ".. .. K2 P4 P3 P3 K0 P4 B3 B3 P3 K2 P3 K0 P4 P3 B3 B3 P3 P3 P2 K0 P4 B3 P3 P3 P2 K2 .. .. .. ..",  # 04
        ".. .. P3 P3 B3 P3 P3 K0 P4 P3 P2 P3 P3 P2 K0 P4 P3 P3 K2 P3 K0 P5 P3 P3 B3 P3 P3 P2 .. .. .. ..",  # 05
        ".. K2 P4 B3 P3 P3 P2 P3 K0 P4 P3 P3 K1 K0 K0 K0 P3 K0 K0 K0 P4 P3 B3 P3 P3 P2 P1 K2 K2 .. .. ..",  # 06
        ".. P3 P3 K1 K1 P3 P3 P3 K0 K0 K0 K0 P2 P1 P1 K0 K0 P2 P1 P2 K0 K0 P4 P3 P2 K0 P5 P4 P3 K2 .. ..",  # 07
        "K2 P4 P3 P4 P4 K1 K1 K0 P2 P1 P1 P1 P0 I0 I0 P0 P1 P0 I0 P1 P1 K0 K0 K0 K0 P4 P3 B3 P3 P2 .. ..",  # 08
        "P3 B3 P3 P3 B3 P4 K0 P2 P1 P0 I0 I0 K0 K0 N0 K0 I0 I0 K0 P0 P1 P1 P2 P1 K0 P5 P3 P3 P3 P2 K2 ..",  # 09
        "P2 P3 B3 P3 P2 K0 P2 P1 P0 P3 P4 P2 K0 N0 N0 N0 K0 K0 P3 P4 P1 P0 I0 P0 P1 K0 P4 B3 P3 P2 P1 ..",  # 10
        ".. K2 P2 P1 K0 K0 P1 P0 I0 P2 P3 P1 K0 N0 K0 N0 N0 K0 P2 P3 P0 I0 K0 I0 P0 K0 K0 K0 P4 P3 P2 ..",  # 11
        ".. .. K2 P4 P5 K0 P0 I0 K0 P1 P1 I0 K0 K0 K0 K0 N0 K0 I0 P0 K0 K0 N0 K0 I0 P1 P0 K0 K0 K0 P2 K2",  # 12
        ".. K2 P4 B3 P3 K0 I0 K0 N0 K0 I0 K0 N0 N0 K0 N0 K0 K0 K0 K0 N0 N0 K0 N0 K0 I0 P0 P1 K0 P5 P4 P2",  # 13
        "K2 P4 K0 K0 K0 K0 K0 N0 N0 N0 K0 N0 K0 K0 K0 K0 K0 N0 N0 K0 K0 K0 K0 K0 N0 K0 I0 K0 P5 P4 P3 P1",  # 14
        "P3 P5 P4 P3 P4 K0 N0 K0 K0 K0 K0 K0 K0 N0 N0 K0 K0 K0 K0 K0 N0 N0 K0 N0 K0 K0 K0 P5 N5 P3 B3 P2",  # 15
        "P2 P3 B3 P3 P2 K0 K0 N0 K0 K0 N0 K0 K0 K0 K0 K0 N0 K0 K0 N0 K0 K0 K0 K0 K0 P5 N5 P4 P3 P2 K1 K2",  # 16
        ".. K2 P3 P3 P3 P2 K0 K0 K0 N0 N0 K0 N0 K0 K0 N0 K0 K0 N0 K0 K0 K0 P5 N5 P4 P3 B3 P3 P2 K0 P4 P2",  # 17
        ".. K2 P4 B3 P3 P3 K0 P5 K0 K0 K0 K0 K0 K0 N0 K0 K0 K0 K0 K0 P5 N5 P4 P3 P3 K2 P3 P3 P2 K0 P3 P1",  # 18
        ".. P3 P3 P3 P2 K0 P5 N5 P5 K0 K0 N0 K0 K0 K0 K0 K0 P5 N5 P5 P4 B3 P3 P3 P2 P3 B3 P3 P3 P2 K0 K2",  # 19
        ".. P2 P3 P2 K0 P5 P4 P3 P4 N5 P5 K0 K0 K0 K0 P5 N5 P4 P3 P3 B3 P3 P2 K0 P5 P4 P3 B3 P3 P2 .. ..",  # 20
        ".. K2 P3 K0 P5 P3 B3 P3 P3 P4 N5 N5 P5 K0 N5 P4 P3 P3 B3 P3 P3 P3 P2 P3 K0 P4 P3 P3 P2 K2 .. ..",  # 21
        ".. .. K0 P5 P3 P3 P3 P2 K2 P3 P3 P4 P3 K0 P5 P3 B3 P3 P3 P2 K2 P3 P3 P3 P2 K0 P5 P3 P1 .. .. ..",  # 22
        ".. K2 P4 P3 B3 P2 K1 K1 P4 P3 B3 P3 P3 P2 K0 P4 P3 P3 P3 P3 P3 P2 P3 B3 P3 P2 K0 P4 K2 .. .. ..",  # 23
        ".. P2 P3 P3 P2 K2 .. K2 P3 P3 P3 P2 P3 P3 K0 P5 B3 B3 P3 P3 B3 P3 P3 P3 P2 K2 .. K0 K2 .. .. ..",  # 24
        ".. .. K2 P2 K2 .. .. .. K2 P3 P2 K2 P3 P2 P3 K0 P4 P3 P3 P2 P3 P3 P2 K2 K2 .. .. .. .. .. .. ..",  # 25
        ".. .. .. .. .. .. .. .. .. K2 K2 .. K2 P3 P3 K0 P4 P3 P2 K2 K2 P2 K2 .. .. .. .. .. .. .. .. ..",  # 26
        ".. .. .. .. .. .. .. .. .. .. .. .. .. K2 P3 P2 K0 P4 K2 .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 27
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. K2 P2 K0 P2 .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 28
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. K2 K2 .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 29
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 30
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 31
    ]
    return render_grid(rows, (32, 32))


def build_anvil_table() -> Image.Image:
    """4. fs-p2-bd-castle-catacombs-anvil-table.png (32x32)
    Blacksmith anvil & tool bench: heavy scarred 3/4 oak forge table topped
    unmistakably with a heavy cast-iron horn anvil in center-left, forging hammer
    & iron tongs resting beside it, reinforced timber legs.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
        ".. .. .. .. .. .. .. .. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 03 anvil face top outline
        ".. .. .. .. .. .. .. K0 W4 W4 S6 S6 S6 S6 S5 S5 S5 S4 K0 .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 04 polished steel 3/4 face
        ".. .. .. .. .. K0 K0 K0 S6 S6 S5 S5 S5 S5 K0 S5 S2 S4 S3 K0 .. .. .. .. .. .. .. .. .. .. .. ..",  # 05 hardy & pritchel holes + step
        ".. .. .. K0 K0 S5 S6 S4 S6 S6 S6 S5 S5 S5 S5 S4 S4 S3 S2 K0 .. .. .. .. .. .. .. .. .. .. .. ..",  # 06 tapered horn upper + face front bevel
        ".. .. K0 S6 W4 S6 S5 S3 S3 S3 S2 S2 S2 S2 S2 S1 S1 S1 K0 .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 07 horn highlight + steel face thickness
        ".. .. .. K0 S3 S2 S1 S1 K0 S3 S3 S2 S2 S1 S1 K0 K0 K0 .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 08 horn underside + anvil neck
        ".. .. .. .. .. K0 K0 S1 S2 S4 S3 S2 S2 S1 K0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 09 concave cast-iron waist
        ".. .. .. .. .. .. .. K0 K0 S4 S3 S2 S1 S1 K0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 10 anvil waist middle
        ".. K0 U0 U0 U0 U0 U0 U0 K0 S4 S3 S2 S2 S1 K0 U0 U0 U0 U0 U0 U0 U0 U0 U0 U0 U0 U0 U0 U0 K0 .. ..",  # 11 oak tabletop back edge
        ".. K0 S4 S5 K0 C5 C5 U6 K0 S3 S4 S3 S2 S2 S1 K0 U5 U5 U5 K0 S5 S4 K0 U5 U5 U4 K0 S4 S3 K0 .. ..",  # 12 iron corners + anvil flare + tongs jaw
        ".. K0 S3 K0 C5 C4 U5 D2 K0 S5 S4 S2 S1 S3 S2 K0 D2 U5 U4 K0 S3 K0 Y3 S4 S3 K0 U4 K0 S2 K0 .. ..",  # 13 anvil base + tongs pivot & handles
        ".. K0 U5 C5 U5 U5 U2 U2 K0 S4 S2 K0 K0 S3 S1 K0 D1 U2 U2 U2 K0 S4 S2 K0 S4 S3 S2 K0 U4 K0 .. ..",  # 14 plank seam + anvil feet + tongs reins
        ".. K0 U5 C4 U5 U4 D2 D1 K0 K0 K0 D1 D1 K0 K0 K0 D1 D1 U5 U4 U4 D1 K0 K0 D1 D1 D1 U4 U3 K0 .. ..",  # 15 anvil cast shadow + tongs shadow
        ".. K0 U5 U5 C4 U5 U5 D2 D1 D1 D1 D2 U4 U5 U5 C4 U5 U5 K0 W4 S6 S4 K0 U5 U5 U4 U4 U4 U3 K0 .. ..",  # 16 scarred oak + forging hammer head
        ".. K0 U4 U4 U3 U3 U3 U2 U2 U2 U2 U2 U3 U3 U3 U2 U2 U2 K0 S5 S4 S2 C6 C5 U4 U2 U2 U3 U2 K0 .. ..",  # 17 lower plank seam + hammer handle
        ".. K0 S4 S3 K0 C5 C5 C4 U5 U5 C4 C4 U5 U5 U5 U5 U4 U4 K0 K0 K0 U4 C6 C5 C4 U4 K0 S3 S2 K0 .. ..",  # 18 front iron corners + hammer handle
        ".. K0 S2 K0 C6 C6 C5 C5 C5 C4 C4 C4 U6 U6 U5 U5 U5 U5 U5 U4 U4 D1 D1 C5 U4 U4 K0 S2 S1 K0 .. ..",  # 19 bright 3/4 front tabletop bevel
        ".. K0 U0 U2 U3 S4 U3 U3 U3 U3 S3 U3 U3 U2 U2 U2 U2 S3 U2 U2 U2 U2 U2 U2 S3 U2 U2 U1 U0 K0 .. ..",  # 20 heavy oak front apron + bolt heads
        ".. K0 U0 U2 U2 K0 U2 U2 U2 U2 K0 U2 U2 U2 U2 U1 U1 K0 U1 U1 U1 U1 U1 U1 K0 U1 U1 D2 U0 K0 .. ..",  # 21 apron lower face
        ".. K0 U0 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 D1 U0 K0 .. ..",  # 22 apron underside shadow
        ".. K0 U0 U5 U4 U2 D1 U2 U1 D0 .. .. .. .. .. .. .. .. .. .. .. D0 U2 U1 D0 U4 U3 U2 U0 K0 .. ..",  # 23 sturdy front & back timber legs
        ".. K0 U0 U5 U4 U2 D0 U2 U1 D0 .. .. .. .. .. .. .. .. .. .. .. D0 U2 U1 D0 U4 U3 U1 U0 K0 .. ..",  # 24 timber legs upper
        ".. K0 U0 U5 U4 U2 U0 U4 U4 U4 U4 U3 U3 U3 U3 U3 U3 U3 U3 U2 U2 U2 U2 U2 U0 U4 U3 U1 U0 K0 .. ..",  # 25 heavy horizontal stretcher beam
        ".. K0 U0 U5 U3 U2 U0 U2 U2 U2 U2 U2 U2 U1 U1 U1 U1 U1 U1 U1 U1 D2 D2 D2 U0 U4 U2 U1 U0 K0 .. ..",  # 26 stretcher beam front face
        ".. K0 U0 U4 U3 U2 D0 D1 D0 K0 .. .. .. .. .. .. .. .. .. .. .. K0 D1 D0 D0 U3 U2 U1 U0 K0 A0 ..",  # 27 back legs grounded
        ".. K0 S2 S4 S3 S2 K0 A0 A0 .. .. .. .. .. .. .. .. .. .. .. .. .. A0 A0 K0 S3 S2 S1 S0 K0 A0 ..",  # 28 iron leg shoes + floor shadow
        ".. K0 D0 D1 D1 D0 K0 A0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. K0 D0 D1 D0 D0 K0 A0 ..",  # 29 front leg feet
        ".. .. K0 K0 K0 K0 A0 A0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. K0 K0 K0 K0 A0 A0 ..",  # 30 grounded shadow
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 31
    ]
    return render_grid(rows, (32, 32))


def build_bench_wood() -> Image.Image:
    """5. fs-p2-bd-prop-bench-wood.png (32x16)
    Royal-town Astel outdoor oak park bench: clear 3/4 plank seat & slatted
    backrest with wrought-iron scroll armrests & sturdy grounded legs.
    """
    rows = [
        ".. .. .. .. K0 Y3 .. .. .. .. .. .. .. .. .. K0 Y3 .. .. .. .. .. .. .. .. .. Y3 K0 .. .. .. ..",  # 00 brass finials on iron stanchions
        ".. .. .. K0 S4 S2 C6 C6 C5 C5 C5 C5 C4 C4 C4 S4 S2 C5 C5 C4 C4 U6 U6 U5 U5 U5 S3 S1 K0 .. .. ..",  # 01 upper backrest slat top bevel
        ".. .. .. K0 S3 S1 C5 C4 U5 U5 U5 C4 U5 U5 U4 S3 S1 U5 U5 U4 U4 U5 U4 U4 U3 U3 S2 S1 K0 .. .. ..",  # 02 upper oak slat grain
        ".. .. .. K0 S2 K0 U2 U2 U2 U2 U2 U2 U2 U2 U1 S2 K0 U2 U2 U2 U1 U1 U1 U1 U1 U1 S1 K0 .. .. .. ..",  # 03 upper slat underside
        ".. .. .. K0 S3 K0 .. .. .. .. .. .. .. .. .. S3 K0 .. .. .. .. .. .. .. .. .. S2 K0 .. .. .. ..",  # 04 slatted open gap + iron stanchions
        ".. .. K0 S5 S4 K0 C5 C5 C4 C4 U6 U6 U5 U5 U5 S3 K0 U5 U5 U5 U4 U4 U4 U4 U3 U3 K0 S4 S3 K0 .. ..",  # 05 lower oak slat + scroll arm tops
        ".. K0 S5 S3 K0 U2 U3 U3 U3 U2 U2 U2 U2 U2 U1 S2 K0 U2 U2 U2 U2 U1 U1 U1 U1 D2 K0 S2 S4 S3 K0 ..",  # 06 scroll arms sweeping forward
        ".. K0 S4 K0 S4 C4 U5 U5 U5 U5 U4 U4 U4 U4 U3 U2 U2 U4 U4 U4 U4 U4 U3 U3 U3 U3 S3 K0 S2 S4 K0 ..",  # 07 3/4 oak seat back plank + scroll curls
        ".. K0 S3 S5 K0 U3 U3 U2 U2 U3 U3 U2 U2 U3 U3 U2 U2 U3 U3 U2 U2 U3 U3 U2 U2 U2 K0 S4 S2 K0 .. ..",  # 08 plank seam + curled front volutes
        ".. .. K0 S3 S2 C6 C6 C5 C5 C5 C5 C4 C4 C4 C4 U6 U6 U6 C4 U5 U5 U5 U5 U4 U4 U4 S3 S2 K0 .. .. ..",  # 09 sunlit front 3/4 oak seat plank
        ".. .. K0 S2 K0 U4 U4 U4 U3 U3 U3 U3 U3 U3 U2 U2 U2 U2 U2 U2 U2 U2 U2 U1 U1 U1 K0 S1 K0 .. .. ..",  # 10 bullnose seat front edge
        ".. .. K0 S3 S2 U0 D1 S3 S2 D1 D1 D1 D1 S3 S4 S4 S3 S2 D1 D1 D1 D1 S2 S1 D1 U0 S2 S1 K0 .. .. ..",  # 11 dark apron + wrought-iron arch brackets
        ".. .. K0 S4 S2 K0 K0 S2 S1 K0 .. .. .. K0 S2 K0 K0 S1 K0 .. .. .. K0 S1 K0 K0 S3 S1 K0 .. .. ..",  # 12 sturdy front & recessed back iron legs
        ".. .. K0 S4 S2 K0 K0 S1 K0 A0 .. .. .. .. .. .. .. .. .. .. .. .. K0 S1 K0 K0 S3 S1 K0 A0 .. ..",  # 13 back feet grounded + front legs
        ".. K0 S5 S4 S3 S2 K0 A0 A0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. A0 A0 K0 S4 S3 S2 S1 K0 A0",  # 14 flanged wrought-iron feet
        ".. .. K0 K0 K0 K0 A0 A0 .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. K0 K0 K0 K0 A0 A0",  # 15 crisp ground contact & cast shadows
    ]
    return render_grid(rows, (32, 16))


def build_lamp_crook() -> Image.Image:
    """6. fs-p2-bd-prop-lamp-crook.png (16x48)
    Royal-town Astel crook streetlamp (snow-free warm-weather counterpart to
    fs-p1-snowfield-lamp.png): carved stone plinth, wrought-iron lamp post with
    graceful curved neck & glowing warm amber glass lantern.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
        ".. .. .. .. .. .. .. .. K0 Y3 K0 .. .. .. .. ..",  # 03 royal brass crook crest finial
        ".. .. .. .. .. .. .. K0 S4 S5 S3 K0 .. .. .. ..",  # 04 graceful curved iron crook apex
        ".. .. .. .. .. .. K0 S4 K2 K0 K1 S3 K0 .. .. ..",  # 05 crook arch
        ".. .. .. .. .. K0 S4 K1 K0 .. K0 S3 K0 .. .. ..",  # 06 rising neck & hanger drop
        ".. .. .. .. K0 Y3 S3 K0 .. .. .. K0 Y3 K0 .. ..",  # 07 post finial knob + lantern hanger ring
        ".. .. .. .. K0 S3 S4 K0 .. .. K0 S4 S3 K0 .. ..",  # 08 upper post + snow-free iron hood cap
        ".. .. .. .. K0 K2 S3 K1 K0 K0 S4 S3 K2 K1 K0 ..",  # 09 sloped wrought-iron lantern roof
        ".. .. .. .. K0 K2 S3 K1 K0 S4 S3 K2 K2 K1 K0 ..",  # 10 lantern roof lower slope (snow-free!)
        ".. .. .. .. K0 K2 S3 K1 Y2 Y4 Y3 Y2 Y2 Y1 Y1 K0",  # 11 burnished brass lantern eaves
        ".. .. .. .. K0 K2 S3 K1 K0 Y1 Y2 Y1 Y1 Y1 K0 K0",  # 12 brass bezel underside
        ".. .. .. .. K0 K2 S3 K1 S3 K1 O3 O4 O1 O3 K0 ..",  # 13 scroll bracket + upper amber glass
        ".. .. .. .. K0 K2 S3 K1 S2 K1 Y4 Y5 Y2 O4 K0 ..",  # 14 iron bracket + warm lantern glow
        ".. .. .. S2 S4 S5 Y3 S2 K0 K1 Y5 W6 Y5 O4 K0 ..",  # 15 upper post brass/iron collar + hot core
        ".. .. .. K0 K2 K0 K0 K0 K0 K1 Y4 Y5 Y5 O4 K0 ..",  # 16 collar shadow + radiant amber glass
        ".. .. .. .. K0 K2 S3 K1 .. K1 O4 Y4 O4 O4 K0 ..",  # 17 warm amber lantern body
        ".. .. .. .. K0 K2 S3 K1 .. K1 O4 Y4 Y2 O3 K0 ..",  # 18 lower lantern glow
        ".. .. .. .. K0 K2 S3 K1 .. K1 O3 O3 O1 O2 K0 ..",  # 19 warm glass bottom mullion
        ".. .. .. .. K0 K2 S3 K1 .. Y2 Y4 Y3 Y2 Y1 K0 ..",  # 20 brass lantern bottom rim
        ".. .. .. .. K0 K2 S3 K1 .. .. K1 Y2 K1 K0 .. ..",  # 21 tapered iron under-cap
        ".. .. .. .. K0 K2 S3 K1 .. .. .. K0 K0 .. .. ..",  # 22 drop finial
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 23 wrought-iron post shaft
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 24 post shaft
        ".. .. .. S2 S4 S5 Y3 S2 K0 .. .. .. .. .. .. ..",  # 25 middle moulded iron/brass collar
        ".. .. .. K0 K2 K0 K0 K0 K0 .. .. .. .. .. .. ..",  # 26 collar underside shadow
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 27 lower post shaft
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 28
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 29
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 30
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 31
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 32
        ".. .. .. .. K0 K2 S3 K1 .. .. .. .. .. .. .. ..",  # 33
        ".. .. .. .. K0 K0 K0 K0 .. .. .. .. .. .. .. ..",  # 34 base collar seam
        ".. .. .. K2 S4 S5 Y3 S2 K0 .. .. .. .. .. .. ..",  # 35 flanged iron/brass base collar
        ".. .. .. K1 S3 S2 K1 K1 K0 .. .. .. .. .. .. ..",  # 36 iron base shoe
        ".. .. K0 N6 N6 N5 P5 P4 P3 K0 .. .. .. .. .. ..",  # 37 snow-free 3/4 carved stone plinth top
        ".. .. K0 N5 P5 P4 P4 P3 P2 K0 .. .. .. .. .. ..",  # 38 stone plinth front top bevel
        ".. .. K0 P4 P2 P1 P1 P1 P1 K0 .. .. .. .. .. ..",  # 39 recessed carved stone dado top
        ".. .. K0 P4 P3 P3 P2 P2 P1 K0 .. .. .. .. .. ..",  # 40 carved stone plinth face
        ".. .. K0 P4 P3 P3 P2 P2 P1 K0 .. .. .. .. .. ..",  # 41 carved stone plinth lower face
        ".. .. K0 P3 P1 P1 P1 P1 P0 K0 .. .. .. .. .. ..",  # 42 dado bottom molding
        ".. K0 N4 P5 P4 P4 P3 P3 P2 P1 K0 .. .. .. .. ..",  # 43 stepped stone footing 3/4 bevel
        ".. K0 P3 P2 P2 P2 P1 P1 P1 P0 K0 A0 .. .. .. ..",  # 44 stone footing front face
        ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 A0 A0 .. .. ..",  # 45 grounded plinth bottom + cast shadow
        ".. .. A0 A0 A0 A0 A0 A0 A0 A0 A0 A0 .. .. .. ..",  # 46 crisp ground contact shadow
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 47
    ]
    return render_grid(rows, (16, 48))


def verify_sprite(
    im: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]
) -> dict[str, int]:
    assert im.mode == "RGBA", f"Expected RGBA, got {im.mode}"
    assert im.size == expected_size, f"Expected size {expected_size}, got {im.size}"
    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    return {
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p2-bd-dungeon-theme-armor-stand.png", (16, 32), build_armor_stand()),
        ("fs-p2-bd-dungeon-theme-waystone.png", (16, 32), build_waystone()),
        ("fs-p2-bd-dungeon-theme-cracked-floor.png", (32, 32), build_cracked_floor()),
        ("fs-p2-bd-castle-catacombs-anvil-table.png", (32, 32), build_anvil_table()),
        ("fs-p2-bd-prop-bench-wood.png", (32, 16), build_bench_wood()),
        ("fs-p2-bd-prop-lamp-crook.png", (16, 48), build_lamp_crook()),
    ]

    for filename, expected_size, im in specs:
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        reloaded = Image.open(out_path).convert("RGBA")
        stats = verify_sprite(reloaded, expected_size, allowed_rgb)
        print(
            f"{filename} size={reloaded.size} "
            f"opaque={stats['opaque_pixels']} "
            f"pv={stats['palette_violations']} "
            f"av={stats['alpha_violations']} "
            f"pure_black={stats['pure_black']}"
        )
        assert stats["palette_violations"] == 0, f"Palette violation in {filename}"
        assert stats["alpha_violations"] == 0, f"Alpha violation in {filename}"
        assert stats["pure_black"] == 0, f"Pure black pixel in {filename}"


if __name__ == "__main__":
    main()
