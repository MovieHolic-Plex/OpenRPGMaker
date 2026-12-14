#!/usr/bin/env python3
"""
Standalone blank-slate 48x48 pixel-art generator for `bd-eco-tree-bloom-canopy`.
Chipset: beodeul_city (palette_oak_ecosystem_24.json, binary alpha 0|255, zero #000000).

Sculpture architecture (45-deg top-left lighting, 3/4 RPG top-down):
- 6 distinct overlapping domed/serrated Keyaki & Beodeul-oak leaf-tuft canopy shelves (y=04..31),
  built exclusively from chunky jagged stepped 2-5px leaf-tuft clusters (zero smooth blobs/ellipses,
  zero diagonal banana ribbons, zero internal sky pinholes).
- Open top-left sel-out on sunlit upper-left leaf tufts (#94b353 / #587937); crisp dark
  forest crevice pockets (#254d2c / #133120 / #071d1b) separating overlapping 3/4 bough cushions;
  darkest ink (#071d1b) restricted to bottom-right overhangs, deep shelf-overlap pockets,
  and 2px grounded contact shadow.
- 5 distinct, organically varied 3-5px woodland blossom clusters (cream #fff0c0 + warm ivory
  #d9d2be petals over soft lavender #7a92c0 shadow base) integrated into sunlit upper-left
  canopy ledges (zero symmetric eye-like dots, zero identical rubber-stamped cones).
- Graceful curved cylindrical 3/4 bark trunk (y=29..45, 7-8px waist flaring at y=39..45 into
  3 splayed 3/4 root toes, zero stray pixels!) with 45-deg top-left furrowed bark shading,
  low horizontal 3/4 mossy root pads, 2 flat fallen petal clusters, and 2px grounded shadow.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PALETTE_PATH = HERE.parent / "palette_oak_ecosystem_24.json"
OUT_PATH = HERE / "pieces" / "bd-eco-tree-bloom-canopy.png"

W, H = 48, 48

# Locked 24-color palette tokens (palette_oak_ecosystem_24.json)
T = "."  # transparent

# Foliage & moss ramp (darkest -> brightest)
F0 = "0"  # #071d1b deepest ink shadow (overhangs, deep crevices, 2px foot shadow)
F1 = "1"  # #133120 deep pine underside
F2 = "2"  # #254d2c cool forest shade
F3 = "3"  # #366324 woodland mid-green core
F4 = "4"  # #587937 warm olive upper-mid / open top-left sel-out
F5 = "5"  # #94b353 sunlit lime-olive leaf tufts

# Bark ramp (darkest -> brightest)
B0 = "b"  # #2e2016 darkest bark shadow
B1 = "c"  # #4c3620 shaded brown bark
B2 = "d"  # #70502e mid warm brown bark
B3 = "e"  # #967042 sunlit tan bark ridge

# Blossom petals & calyx shadow
P0 = "l"  # #7a92c0 soft lavender petal/calyx shadow base
P1 = "i"  # #d9d2be warm ivory mid-petal transition
P2 = "w"  # #fff0c0 sunlit cream petals

TOKEN_HEX = {
    F0: "#071d1b",
    F1: "#133120",
    F2: "#254d2c",
    F3: "#366324",
    F4: "#587937",
    F5: "#94b353",
    B0: "#2e2016",
    B1: "#4c3620",
    B2: "#70502e",
    B3: "#967042",
    P0: "#7a92c0",
    P1: "#d9d2be",
    P2: "#fff0c0",
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


GRID_48: list[str] = [
    # 0         1         2         3         4
    # 012345678901234567890123456789012345678901234567
    "................................................",  # y=00
    "................................................",  # y=01
    "................................................",  # y=02
    "................................................",  # y=03
    "................4555554..454....................",  # y=04  Top crown cushion (x=14..31, y=04..13)
    "..............4555ww5554455544..................",  # y=05  Blossom #1: stepped 2-floret apex spray
    ".............4555wwwiw555444334.................",  # y=06
    ".............55544ll4l4434333321................",  # y=07
    "........454..45443334433333222210..4554.........",  # y=08  Upper-left & upper-right cushions emerge
    "......445554444333222332221112110.4555544.......",  # y=09
    ".....455ww555443322110011001245554555ww434......",  # y=10  Blossom #2 (left cup) + Blossom #3 (right trefoil)
    "....4555wli5554432110445544124555544wwi3321.....",  # y=11  Crisp dark overlap pocket under top crown
    "....55554ll45443322134555554334544334ll32211....",  # y=12
    "...455444334433322224555555544333333332222110...",  # y=13  Center-front hero dome rises at x=19..30
    "...454333333332221104555ww5554332222222111100...",  # y=14  Blossom #5: central sunlit trefoil spray
    "....4333222221110002555wwwi544332211001110001...",  # y=15
    "....32221100001124445544ll44333321100445543210..",  # y=16  Lower-left & lower-right boughs step out cleanly
    "...44555444433455544444333433322211045555543210.",  # y=17
    "..455555554555554433333333332222110245554433221.",  # y=18  Broad chunky sunlit tufts on lower-left bough
    "..555ww5w554454433332223332222111003454433322110",  # y=19  Blossom #4: cascading 5px lower-left spray
    ".4555wwiw443333333222223222211110023343332221110",  # y=20
    ".45444lll333332222211112221111000123333222211100",  # y=21  Deep curved crevice separates front & right boughs
    "..4433333322222211100012211110000123322221111000",  # y=22
    "..333322222111111000dc11111000122122221111dc1000",  # y=23  2 small natural bark branch peeks (dc)
    "...3322221111100001dcb0111000011212221111dcb0100",  # y=24  deep inner-crown foliage bridges behind boughs
    "...2221111100000..1cbb00110000111112111100bb0100",  # y=25
    "....2211110000....1bb0000000..0011111100011000..",  # y=26  Jagged dripping foliage clumps (zero flat edge!)
    "....11100000.......dcb0000.....dcb011100001000..",  # y=27  Right supporting bough connects into right lobe
    ".....0000.00.......dccbb00....ddcbb0000.0000....",  # y=28  Upper trunk & right limb under canopy cast shadow
    "...................edcccbb...ddccb..............",  # y=29  Trunk emerges at y=29 under canopy cast shadow
    "...................eedcccbb.ddccb...............",  # y=30
    "...................eeedccccddcbb................",  # y=31  Right supporting bough joins trunk waist cleanly
    "....................eedddccccbb.................",  # y=32
    "....................eeedddccbb..................",  # y=33  Curved cylindrical trunk waist with diagonal bark
    "....................deedddcccbb.................",  # y=34
    "....................deeeddccdbb.................",  # y=35  45-deg top-left furrowed bark plates (no vertical pole)
    "...................ddeeedddcccbb................",  # y=36
    "...................deeeddddccbbb................",  # y=37
    "..................ddeeedddccccbb................",  # y=38
    ".................dddeeeddddccccbb...............",  # y=39  3/4 root flare begins smoothly at y=39
    ".................dddeeeedddddccccbbb............",  # y=40
    "................dddeeedddccdddccccbbb...........",  # y=41
    "............4554ddeeeddccbbdddccccbbbb..........",  # y=42  Low horizontal 3/4 mossy root cushion on left
    "...........34wwl3deeeddccbb0bbcccccbbbb443......",  # y=43  Fallen Petal #1 lying flat on moss; right moss pad
    "..........2233l32ddeeddccbb000bbcccbbb3wwl2.....",  # y=44  Fallen Petal #2 lying flat on right moss pad
    "..........1000001dddeeddccbb000000000122l210....",  # y=45  Front root knee grounds at y=45 + 2px shadow
    "...........00000000000000000.........0000000....",  # y=46  Undulating 2px grounded contact shadow
    "................................................",  # y=47
]


def verify_internal_grid(grid: list[str], allowed_hex: set[str]) -> None:
    assert len(grid) == H, f"Expected {H} rows, got {len(grid)}"
    for y, row in enumerate(grid):
        assert len(row) == W, f"Row y={y} has width {len(row)} != {W}"
        for x, ch in enumerate(row):
            assert ch == T or ch in TOKEN_HEX, f"Unknown token {ch!r} at ({x},{y})"

    for tok, hx in TOKEN_HEX.items():
        assert hx.lower() in allowed_hex, f"Token {tok} -> {hx} not in palette!"

    # Ensure zero isolated 1px stray opaque pixels (every opaque pixel has >=2 8-neighbors)
    for y in range(H):
        for x in range(W):
            if grid[y][x] == T:
                continue
            nbrs = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and grid[ny][nx] != T:
                        nbrs += 1
            assert nbrs >= 2, f"Stray/thin pixel at ({x},{y}) with only {nbrs} neighbors!"


def main() -> None:
    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed_hex = {c.lower() for c in pal_data["colors"]}
    verify_internal_grid(GRID_48, allowed_hex)

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    rgba_map = {tok: hex_to_rgba(hx) for tok, hx in TOKEN_HEX.items()}

    for y, row in enumerate(GRID_48):
        for x, ch in enumerate(row):
            if ch != T:
                px[x, y] = rgba_map[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({W}x{H})")


if __name__ == "__main__":
    main()
