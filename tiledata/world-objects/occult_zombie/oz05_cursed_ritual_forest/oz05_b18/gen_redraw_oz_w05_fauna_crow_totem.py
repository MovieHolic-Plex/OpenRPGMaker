#!/usr/bin/env python3
"""Standalone blank-slate 3/4 redraw for oz-w05-fauna-crow-totem (32x32).

Sculpture:
- Chunky 3/4 cursed forest ritual altar-totem on a beveled 3/4 mossy granite
  plinth slab (bright 3/4 top plane + 1px front bevel + shaded front face +
  2px grounded contact shadow).
- Central 3/4 weathered wooden totem post with a clear 3/4 flat top cut ellipse,
  wrapped in braided straw shimenawa rope lashing a 3/4 wooden left cross-peg.
- Crisp cream-and-red paper talisman banner (ofuda) + bound straw effigy
  hanging cleanly on the left.
- Melted white ritual candle with warm glowing flame + vivid crimson mushroom
  cleanly separated on the right 3/4 stone ledge.
- 100% locked to occult-zombie.json, binary alpha, zero #000000.
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "oz-w05-fauna-crow-totem.png"
)

# Exact hex colors locked to harness/object-gen-v2/palettes/occult-zombie.json
PAL = {
    ".": None,  # transparent
    # Grounded 2px base shadow (ink)
    "k": "#0f1723",  # ink[0]
    "K": "#1e2835",  # ink[1]
    # Granite plinth (stone)
    "s": "#202831",  # stone[0] bottom/right dark contour
    "S": "#3a424b",  # stone[1] front deep shadow / joint
    "g": "#5f6770",  # stone[2] front face mid-dark / open top-left sel-out
    "G": "#818992",  # stone[3] front lit block / top cast shadow
    "a": "#979fa7",  # stone[4] 3/4 top plane mid granite
    "A": "#b4bbc3",  # stone[5] 3/4 top plane bright granite
    "B": "#cfd6dd",  # stone[6] 1px front top bevel highlight
    # Moss clusters (moss)
    "m": "#1e2a2b",  # moss[0] dark moss contour
    "M": "#32453f",  # moss[1] front moss shadow
    "n": "#4a6458",  # moss[2] mid moss
    "N": "#688674",  # moss[3] lit 3/4 moss top
    "L": "#88a893",  # moss[4] bright moss highlight
    # Weathered 3/4 timber post & cross-arm (darkwood + floorwood + cedar)
    "d": "#120d13",  # darkwood[0] deepest right wood contour
    "D": "#1f161d",  # darkwood[1] dark right wood contour
    "w": "#33232b",  # floorwood[0] core shadow / carved hollow
    "W": "#4d3739",  # floorwood[1] shaded right-mid & open top-left wood sel-out
    "u": "#6b514c",  # floorwood[2] mid timber bark
    "U": "#8c6f68",  # floorwood[3] lit left-front timber
    "v": "#ab9187",  # floorwood[4] timber highlight & top heartwood ring
    "V": "#c6b5a9",  # floorwood[5] 3/4 flat top cut lit plane
    "C": "#d5cac2",  # cedar[6] 3/4 flat top cut front-left bevel highlight
    # Braided shimenawa rope & bound straw effigy (yellow straw ramp)
    "y": "#3d3531",  # yellow[0] straw dark tinted sel-out
    "Y": "#675a4d",  # yellow[1] straw shadow / braid crease
    "t": "#93866e",  # yellow[2] straw mid
    "T": "#bdb091",  # yellow[3] straw lit twist
    "e": "#d9d1b1",  # yellow[4] straw bright highlight
    "E": "#eeebd4",  # yellow[5] straw peak / inner flame glow
    # Paper talisman & melted white candle (white)
    "p": "#656f7b",  # white[0] cool shadow contour
    "P": "#8b94a0",  # white[1] candle right shade
    "q": "#abb4bf",  # white[2] wax/paper mid-shade & open left edge
    "Q": "#c6cfd9",  # white[3] mid-lit wax
    "h": "#dbe2eb",  # white[4] lower lit paper / wax drip
    "H": "#e9f0f7",  # white[5] bright talisman paper / lit left wax
    "I": "#f6fbff",  # white[6] top wax rim & flame white-hot core
    # Candle flame (aka)
    "f": "#ac5640",  # aka[4] outer flame base
    "F": "#c87850",  # aka[5] mid orange flame
    "o": "#e0a070",  # aka[6] warm amber flame
    "O": "#f0cc9c",  # aka[7] bright yellow-amber flame
    # Crimson mushroom & talisman cinnabar seal (red)
    "r": "#3d0d2d",  # red[0] dark crimson sel-out
    "R": "#65153b",  # red[1] deep crimson underside/shadow
    "c": "#8c274c",  # red[2] mid-dark crimson / rune stroke
    "X": "#b34361",  # red[3] rich crimson cap & talisman seal
    "z": "#d06b7c",  # red[4] top-left crimson dome lit cluster
    "Z": "#e39b9f",  # red[5] crimson cap bright highlight
}

# 32x32 pixel grid (exact 32 chars per row, 32 rows)
GRID = [
    "................................",  # 00
    ".............WWWWww.............",  # 01  open top-left wood sel-out of 3/4 post top
    "............WCCCVVVw............",  # 02  bright 3/4 flat top cut ellipse (back arc)
    "...........WCCvvvvVVD...........",  # 03  3/4 flat top cut weathered heartwood ring
    "...........WVVCCCCvvD...........",  # 04  3/4 flat top cut front lit plane
    "...........WUCCCCCCvD...........",  # 05  curved 1px front bevel of 3/4 log top cut
    "...........WUwwwwwwWD...........",  # 06  1px shadow undercut below curved top rim
    "...........WUUuuuwWWD...........",  # 07  vertical weathered timber above shimenawa
    "....uuuuuuYeETtyYTeYyd..........",  # 08  lashed left cross-arm top + upper shimenawa
    "...WvvVVVVYEEeTTyyTEey..........",  # 09  left cross-arm 3/4 top + thick braided rope
    "...wWWWWWWytEEtTETTtyy.FF.......",  # 10  left cross-arm front + 3/4 rope dip + flame
    "....YEetY.qHHHwuuwWWD..FOo......",  # 11  effigy head + talisman top + post + flame
    "....YtTty.qXXHduUUwWD.fIOo......",  # 12  effigy head + red seal + post + flame core
    "..YYeEXXtyqXXHduuUwWD..IE.......",  # 13  effigy arms/red knot + red seal + wick
    "..yyttccYyqHcHduwwWWD.qIIP......",  # 14  effigy arms/red wrap + rune + candle 3/4 rim
    "....YTeYy.qHcHduwwWWD.qIHP......",  # 15  effigy torso + rune + carved notch + wax
    "...YTeTty.pHHhduUUwWD.qIQpccRR..",  # 16  effigy legs + talisman + candle + cap top
    "...YTyyty.ppppduuUwWD.qIQpczZXXr",  # 17  effigy legs + paper edge + candle + 3/4 cap
    "...yy..yy..WUUuuuwWWD.qHQpRzXXcr",  # 18  effigy feet + post + candle + crimson cap
    "......gggggWUUuuuwWWDgqHQprccRRr",  # 19  3/4 granite back + post + candle + cap rim
    ".....gLLNNAAUUuuuwwWDAHHQpnHqS..",  # 20  mossy corner + post + wax + gap + stem
    "....MNLLLNAABUUuuuwWGGqHQNnnhqS.",  # 21  3/4 moss + seated post + wax drip + stem
    "....MNNnAAAAAAaaaaGGGGaaaaNNnMS.",  # 22  wide 3/4 granite top plane + post shadow
    "....gnnAAAAAAAAaaaaaAAAAAAnnMs..",  # 23  bright 3/4 granite top plane
    "....SNNNBBBBBBBBBaaBBBBBBBnnMs..",  # 24  1px bright front stone bevel + draping moss
    "....SnnnGGGGGGGGGSSgggggggMMs...",  # 25  1px front stone lip + moss overhang + joint
    "....SMMggGGGGGGggSSgggggggSSs...",  # 26  shaded front vertical granite face
    "....sSSSSggggggSSSSSSgggggSSs...",  # 27  lower front granite face shade
    ".....sssssssssssssssssssssss....",  # 28  chamfered bottom stone contour
    ".....KkkkkkkkkkkkkkkkkkkkkkK....",  # 29  2px grounded opaque contact shadow (row 1)
    "......KKkkkkkkkkkkkkkkkkkKK.....",  # 30  2px grounded opaque contact shadow (row 2)
    "................................",  # 31
]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def main() -> None:
    assert len(GRID) == 32, f"Expected 32 rows, got {len(GRID)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    for y, row in enumerate(GRID):
        assert len(row) == 32, f"Row {y} has length {len(row)} != 32: {row!r}"
        for x, ch in enumerate(row):
            col = PAL[ch]
            if col is not None:
                px[x, y] = hex_to_rgba(col)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
