#!/usr/bin/env python3
"""Blank-slate fresh redraw of hg-w05-tree-mana-birch (32x64 px = 2x4 tiles).

3/4 RPG Mana Silver Birch for hunter_gate (hg05_mana_rift_forest_ecosystem):
- Asymmetric 3/4 staggered twin silver-birch trunks diverging naturally outward
  on a full-width 3/4 mossy slate & crystal root mound:
  * Foreground trunk rooted lower-left (x=9..15, y=26..57) on the front mossy
    stone terrace, leaning gently up-left into the front/left canopy tiers,
    with horizontal birch lenticels and a glowing seafoam/cyan mana rift vein
  * Background trunk rooted higher-right in 3/4 depth (x=17..23, y=24..52) on
    the upper-right mossy shelf, shaded cooler silver-steel and leaning gently
    up-right into the back-right canopy boughs (natural outward Y-divergence)
- 4 overlapping 3/4 bough tiers sculpted from jagged stepped 2-5px seafoam,
  teal, and emerald leaf-tuft clusters (zero smooth circles, zero radial blob()
  rings, zero ImageDraw.ellipse, zero pillow-shading, zero internal pinholes)
- Faceted 3/4 cyan/seafoam mana crystal shards embedded on lower-left and
  higher-right of the mossy slate mound + solid 2px opaque base contact shadow
- 100% locked to hunter-gate.json palette (pv=0, av=0, #000000=0)
"""

from pathlib import Path
from PIL import Image

W, H = 32, 64

# Exact hex colors locked to harness/object-gen-v2/palettes/hunter-gate.json
PAL = {
    ".": None,
    # Ink & grounding shadow (zero #000000)
    "S": "#0e1724",  # ink[0] - deepest grounded shadow / dark crease
    "s": "#161d27",  # asphalt[0] - outer grounded shadow
    "I": "#1e2736",  # ink[1] - bark & stone dark sel-out

    # Silver birch bark (coolwhite + steel ramps)
    "K": "#29333e",  # steel[1] - dark birch lenticel / right bark sel-out
    "k": "#424c58",  # steel[2] - deep bark shadow
    "b": "#5a6676",  # coolwhite[0] - right-side bark shade
    "m": "#7e8a99",  # coolwhite[1] - back-trunk midtone
    "M": "#a2adbb",  # coolwhite[2] - front-trunk core mid
    "w": "#c1cbd7",  # coolwhite[3] - lit silver bark
    "W": "#d9e3ed",  # coolwhite[4] - bright silver highlight
    "H": "#eaf2fb",  # coolwhite[5] - top-left crisp birch specular

    # Slate stone & root mound (stone ramp)
    "R": "#202733",  # stone[0]
    "r": "#3a424d",  # stone[1]
    "g": "#5e6672",  # stone[2]
    "G": "#808994",  # stone[3]
    "P": "#979fa9",  # stone[4]

    # Moss & lichen on 3/4 root mound (moss ramp)
    "n": "#31453d",  # moss[1]
    "N": "#496554",  # moss[2]
    "y": "#66876f",  # moss[3]
    "Y": "#86a98d",  # moss[4]

    # Mana-birch canopy (teal + foliage ramps: seafoam / emerald / deep teal)
    "0": "#0c2027",  # foliage[0] - bottom/right leaf sel-out & deepest trench
    "1": "#0c2a34",  # teal[0] - deep canopy crevice
    "2": "#0c3431",  # foliage[1] - dark underside cluster
    "3": "#144a50",  # teal[1] - cool teal shadow plane
    "4": "#094d3f",  # foliage[2] - rich emerald shadow plane
    "5": "#20706c",  # teal[2] - mid-dark seafoam-teal
    "6": "#0c6b52",  # foliage[3] - mid-dark emerald (open top-left edge)
    "7": "#3c9888",  # teal[3] - core seafoam midtone
    "8": "#278e67",  # foliage[4] - vibrant mana-leaf midtone
    "9": "#6cbca0",  # teal[4] - top-left lit seafoam plane
    "A": "#4abb81",  # foliage[5] - bright emerald-jade highlight
    "B": "#88d7a2",  # foliage[6] - pale mint highlight cluster
    "C": "#a4dcc0",  # teal[5] - crisp top-left seafoam crown highlight

    # Mana crystals & glowing bark rift (glass ramp)
    "d": "#0e1630",  # glass[0]
    "e": "#162a4a",  # glass[1]
    "u": "#224868",  # glass[2]
    "U": "#346a86",  # glass[3]
    "c": "#5490a8",  # glass[4]
    "V": "#86b8c8",  # glass[5]
    "X": "#c4e0e4",  # glass[6]
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RGBA = {k: hex_to_rgba(v) for k, v in PAL.items() if v is not None}

GRID: list[str] = [
    "................................",  # 00
    "............6C9..69.............",  # 01  jagged stepped birch crown teeth
    "..........6CCCB96CC95...........",  # 02
    "........69CCBB99CCB9753.........",  # 03
    ".......6CCCB9AA89B987753........",  # 04
    ".....69CCB99A8868A8787533.......",  # 05  jagged 2-4px leaf fingers (no smooth dome)
    "....6CCB998A8646887755331.......",  # 06
    "...69CB988686424675331105973....",  # 07  outer notch before upper-right bough
    "...59B9886464212453100159CB973..",  # 08  deep bough trench (zero transparent pinholes)
    "..6998864422116973100379CBB9753.",  # 09
    ".6CC9864215976CCB951359CB9897531",  # 10  stepped central leaf tufts + right bough
    "6CCB998646CCB99BB985379B98787531",  # 11
    "6CCBB98889CB98A99A87558987675310",  # 12
    "59CB98A8689B988A887643677555310.",  # 13
    ".69B98764689866876542145533310..",  # 14  silhouette notch between right boughs
    ".5898765424776446532101331105973",  # 15  ragged diagonal trench + lower-right bough
    "..67764320255421332100011037CB97",  # 16
    ".69854210697421011105973159CBB97",  # 17  lower-left overhanging bough + mid-low tuft
    "6CCB97546CCB97530069CCB9779B9875",  # 18
    "6CCBB9889CB99A85316CCB9887898753",  # 19
    "59CB98A889B988874259B98766787531",  # 20  jagged stepped fingers break roundness
    "589B9876689876764247987544576431",  # 21
    ".6898765457765543125775432455310",  # 22
    ".3677543236643321013554211243210",  # 23
    "..4564321144321100.234210012210.",  # 24
    "..2343110022100.....1210wmK110..",  # 25  back-right birch trunk enters right bough!
    "...122100.000..HWb..00.KwmbK0...",  # 26  front-left fork & back-right trunk diverge!
    "....000.......HWWbK...KwmmbK....",  # 27  natural outward Y-divergence (\   /)
    ".........HWb..HWWmK...wmKmbK....",  # 28
    ".........HWWbHWWmbK..KwmmbK.....",  # 29
    "..........HWWWWMbK...wmKkbK.....",  # 30  crisp airy 3px gap between twin trunks!
    "..........HKkWWMbK...wmmbK......",  # 31  horizontal birch lenticel scars
    "..........HWWX9MbK..KwmmbK......",  # 32  glowing mana rift vein on front trunk
    "..........HWWC7mbK..wmKKbK......",  # 33
    "..........HW9KkbK...wmmbK.......",  # 34
    "..........HWkMWmbK.KwmmbK.......",  # 35
    "..........HWWWC7bK.wmKmbK.......",  # 36
    "..........HWWX9MmK.wmbKbK.......",  # 37
    "..........HWW9MmbK.KKwmbK.......",  # 38
    "..........HWKKwmbK.wmmmbK.......",  # 39
    "..........HWWWC7bK.wmKkbK.......",  # 40
    "..........HWW9MmbK.wmmbK........",  # 41
    "..........HWWWMmbK.wmbkbK.......",  # 42
    ".........HHWKKWmbKKwmmmbK.......",  # 43
    ".........HWWWC7mbKwmKKmbK.......",  # 44
    ".........HWWW9MmbKwmmmbK........",  # 45
    ".........HWWWMwmbKwmbkbK.XV.....",  # 46  right mana crystal higher in 3/4 depth!
    ".........HWWMKkbKKwmmbK.XVVc....",  # 47
    "........HWWWWMmbKwmKmbKC9VcUd...",  # 48
    "........HWWwMWwmKKmbKbkC97cUed..",  # 49  back-right trunk roots into upper shelf
    ".....XV.HWWwKwmKrmbKYyy975ued...",  # 50  left foreground crystal + front roots
    "....XVVcHWWmbwmKrKNNYYy853ed....",  # 51
    "....XVcUWMmK.wmKNNYyyGPg30rR....",  # 52  flared 3/4 front silver roots grip mound
    ".....VcUwmK.nKmbKYYyPPGgggrRS...",  # 53
    ".....UedbkC9NYKbkNyPPGGgggrRSS..",  # 54  full-width 3/4 mossy slate mound under all
    ".....rdddC97yYYyNyPGGGggggrRSS..",  # 55
    ".....rPPg753nYYyPPGGGggggrrrSS..",  # 56
    ".....rGPPG10nPPGGGGgggggrrrrSSS.",  # 57
    "......rGGGGGGGGggggggggrrrrSSSS.",  # 58
    "......rrrggggggggggggrrrrrSSSSs.",  # 59  solid 2px grounded contact shadow
    ".......rrrrrrrrrrrrgrrrrrSSSSs..",  # 60
    "........SSSSSSSSSSSSSSSSSSSSs...",  # 61
    "..........sssssssssssssssss.....",  # 62
    "................................",  # 63
]


def build_image() -> Image.Image:
    assert len(GRID) == H, f"Expected {H} rows, got {len(GRID)}"
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pix = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == W, f"Row {y} width {len(row)} != {W}: {row!r}"
        for x, ch in enumerate(row):
            if ch != ".":
                pix[x, y] = RGBA[ch]
    return img


def main() -> None:
    out_path = (
        Path(__file__).resolve().parent / "pieces" / "hg-w05-tree-mana-birch.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    build_image().save(out_path)
    print(f"Wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
