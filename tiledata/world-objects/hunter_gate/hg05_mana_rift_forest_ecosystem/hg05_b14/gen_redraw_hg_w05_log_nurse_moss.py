#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-cluster redraw for hg-w05-log-nurse-moss (48x32).

Draws a 3/4 diagonal decaying nurse log cylinder with:
- Clear sunlit 3/4 top bark plane + 1px bevel/lip + longitudinally furrowed front bark face
- Shattered left root-butt flare with angled mana-rift cyan crystal prisms in the root hollow
- Recessed foreshortened 3/4 right wood-ring end-grain cross-section with stepped ring arcs & radial split
- Irregular asymmetric stepped 2-4px moss tuft clusters + distinct nurse-log sapling & fern shoots
- Tiered 3/4 bracket shelf fungi with bright flat top shelves, scalloped fan lips, and dark gill undersides
- Open top-left material sel-out and 2px opaque grounded contact shadow, 100% locked to hunter-gate.json
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

W, H = 48, 32

# Locked palette colors from harness/object-gen-v2/palettes/hunter-gate.json (zero #000000)
PAL = {
    ".": None,
    # Grounded 2px contact shadow (ink / asphalt)
    "s": "#0e1724",  # ink[0] core contact shadow
    "z": "#161d27",  # asphalt[0] outer contact shadow
    # Bark & decaying wood cylinder (darkwood / wood / cedar)
    "0": "#120d14",  # darkwood[0] deep hollow / bottom-right bark sel-out
    "1": "#1b1520",  # wood[0] bark underside / deep furrow
    "2": "#2e222d",  # wood[1] front bark shadow & longitudinal furrow
    "3": "#413138",  # wood[2] front bark mid-dark plate
    "4": "#564346",  # wood[3] front lit bark ridge / top-left bark sel-out
    "5": "#6e5a58",  # wood[4] 1px lip / weathered top bark mid
    "6": "#89746f",  # wood[5] sunlit top bark plate
    "7": "#a5918a",  # wood[6] bright top-left bark bevel
    "8": "#beb0a8",  # cedar[5] sun-bleached dry top bark highlight sliver
    # Right 3/4 end-grain heartwood & sapwood rings (floorwood)
    "w": "#33232c",  # floorwood[0] radial crack & recessed inner bark shadow
    "d": "#4d373a",  # floorwood[1] dark heartwood pith / inner ring shadow
    "e": "#6b514d",  # floorwood[2] mid-dark growth ring arc
    "f": "#8b6f69",  # floorwood[3] mid sapwood end-grain
    "g": "#ab9188",  # floorwood[4] lit sapwood ring arc
    "h": "#c5b5aa",  # floorwood[5] bright sapwood outer ring highlight
    # Stepped 2-4px emerald moss tufts & nurse sprouts (foliage)
    "k": "#0c2027",  # foliage[0] moss-cast shadow on bark / bottom-right sel-out
    "m": "#0c3431",  # foliage[1] deep inter-tuft crevice
    "n": "#094d3f",  # foliage[2] dark moss tuft base
    "p": "#0c6b52",  # foliage[3] mid-dark moss & open top-left sel-out
    "q": "#278e67",  # foliage[4] vibrant mid moss cluster
    "r": "#4abb81",  # foliage[5] sunlit moss tuft top
    "t": "#88d7a2",  # foliage[6] crisp top-left moss crest / sprout leaf tip
    # Secondary sage-lichen moss tufts for botanical variation (moss)
    "u": "#31453d",  # moss[1] sage shadow pocket
    "v": "#496554",  # moss[2] sage mid-dark tuft
    "x": "#66876f",  # moss[3] sage mid-lit tuft
    "y": "#86a98d",  # moss[4] sage sunlit tuft
    "A": "#acc9b0",  # moss[5] pale lichen crest highlight
    # Tiered 3/4 bracket shelf fungi (cha / aka)
    "B": "#24142a",  # cha[0] under-shelf cast shadow / bottom sel-out
    "G": "#3d1f30",  # cha[1] recessed dark gill underside
    "H": "#5a2e33",  # cha[2] gill margin / shadowed shelf base
    "J": "#8e3c38",  # aka[3] warm russet attachment band on bark
    "K": "#ac5640",  # aka[4] amber-russet inner shelf ring
    "L": "#d0a068",  # cha[6] sunlit ochre flat 3/4 top shelf
    "M": "#e8c890",  # cha[7] bright cream-gold 3/4 shelf rim
    "N": "#f0cc9c",  # aka[7] crisp ivory front fan lip
    # Mana-rift cyan crystal shards in decaying root pocket (glass)
    "C": "#162a4a",  # glass[1] crystal base shadow
    "D": "#224868",  # glass[2] dark sapphire facet
    "E": "#346a86",  # glass[3] mid cyan-blue facet
    "F": "#5490a8",  # glass[4] lit cyan facet
    "P": "#86b8c8",  # glass[5] bright crystal bevel
    "Q": "#c4e0e4",  # glass[6] crisp crystal tip highlight
}


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


# Hand-sculpted 48x32 pixel grid (32 rows x 48 columns).
GRID: list[str] = [
    # 0         1         2         3         4
    # 012345678901234567890123456789012345678901234567
    "................................................",  # 00
    "................................................",  # 01
    "................................................",  # 02
    "............pt..................................",  # 03 tall young nurse-log sapling tip
    ".........pt.rq..................................",  # 04 asymmetric left leaf + main leaf
    "........prq.2p.pt...............................",  # 05 sapling stem + lower right leaf
    "..........qp2.prq.........ptp...................",  # 06 sapling base + low unfurling fern curl
    "........pq.2n.qp........pqrtnp..................",  # 07 sapling roots into moss; fern curl right
    "......pqrttprqnp......pqrtqpqn..................",  # 08 stepped moss tuft crests (open sel-out)
    "...456pttrqnmrrqp4675pttrqnmxyAp................",  # 09 left bark spur + sunlit top bark + moss
    "..4787qrrqpnpttrq7887qrqnpqrtAyxp654............",  # 10 sunlit top bark plane & stepped moss tufts
    "..5654pnqnmpqrqn56765pnmpqrqnxyxvp78754.........",  # 11 longitudinal top bark strips between moss
    "...321kmpqrqnmqnp78764pqnmqrtqnvxnp678764.......",  # 12 top bark bevel + moss fissure runner
    ".....10wkmpqnmpnk567765kmnpqnmpxyAxp5678764.....",  # 13 hollow root split + broad sunlit top right bark
    "...467631kmnJKLp44556544kmnqrpnvxnp4556677654...",  # 14 1px top-to-front lip + Bracket A attachment
    "..4765320w2LMNNML43344554kmqnmpqnp43445456wdde3.",  # 15 Bracket A flat 3/4 top shelf + end-grain collar
    "..354210012BNMMGH223344321kmpkmnk334JKLL4wdfhge3",  # 16 Bracket A dark gill + furrowed bark + Bracket D
    "...210PQ2321kBGGHB11223431k34432122LMNNML3dghghe",  # 17 diagonal crystal tip + bark furrow + Bracket D
    "....1PQF1431BJKLLK20012211223343212BNMMGH3ew0fgf",  # 18 angled shard + rot cavity + Bracket B back ring
    "...46PFE231JKLLMNNML01344321122JKLLkBGGHB2df0efh",  # 19 root toe + Bracket B wide sunlit 3/4 top shelf
    "..475FEDPE2MLMNMMNNMM223343212LMNNML2kBB12egwdgh",  # 20 second crystal shard + Bracket C & B fan lips
    "..343EDCFE0BGGHBGGGGHB11223212BNMMGH321212dfghgf",  # 21 dark recessed gill undersides + stepped wood ring
    "...21kCDDC00BB0kBBBBBk23431101kBGGHB332123dehhgd",  # 22 crystal base + shelf cast shadows + bright ring
    "..pqrp10C0123321211234322123432kBBBk1232123deed2",  # 23 left root moss tuft + furrowed lower cylinder
    ".pttrqnp1121122pqrttp11012211221011pqrp211234321",  # 24 asymmetric stepped ground moss tufts
    ".nqpnrrqp10010pttrqnp1001100110001pttrqp10012210",  # 25 jagged moss toes + lower cylinder core shadow
    ".kmnkmnqmk0ssskmnqnmk00ssssssssssskmnppmk000ssss",  # 26 grounded shadow tucking under log & cross-section
    "..zssskkksssssssssssssssssssssssssssskkksssssssz",  # 27 solid 2px opaque grounded contact shadow
    "....zzzzzsssssssssssssssssssssssssssssssssssssz.",  # 28 2px grounded shadow lower band
    "..........zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz...",  # 29 grounded shadow taper
    "................................................",  # 30
    "................................................",  # 31
]


def build_image() -> Image.Image:
    assert len(GRID) == H, f"Expected {H} rows, got {len(GRID)}"
    rgba_map = {k: hex_to_rgba(v) for k, v in PAL.items() if v is not None}
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == W, f"Row {y} length {len(row)} != {W}: {row!r}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = rgba_map[ch]
    return img


def main() -> None:
    out_path = Path(__file__).resolve().parent / "pieces" / "hg-w05-log-nurse-moss.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = build_image()
    img.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
