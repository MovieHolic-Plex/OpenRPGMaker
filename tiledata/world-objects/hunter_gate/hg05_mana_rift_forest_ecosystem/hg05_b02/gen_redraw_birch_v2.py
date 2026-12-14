"""Standalone blank-slate generator for 32x64 hunter_gate sprite:
hg-w05-tree-mana-birch.png

Craft rules enforced:
- Locked strictly to harness/object-gen-v2/palettes/hunter-gate.json (pv=0, av=0, #000000=0).
- Canopy (rows 03..32) sculpted exclusively from irregular jagged horizontal/tiered
  2-5px leaf-tuft clusters overlapping dark-teal occlusion pockets underneath
  (ZERO radial distance formulas or concentric tone rings).
- Staggered 3/4 twin silver-white birch trunks with smooth natural V-divergence,
  under-canopy cast shadow, and dark navy horizontal bark lenticel marks (one trunk
  forward-left, one recessed-right).
- Anchored on a beveled 3/4 mossy stone & angled cyan-mana-crystal base with 2px contact shadow.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
OUT_PNG = Path(__file__).resolve().parent / "pieces" / "hg-w05-tree-mana-birch.png"

# Explicit (ramp_name, stop_index) bindings into hunter-gate.json
SYMBOL_BINDINGS: dict[str, tuple[str, int]] = {
    # Canopy foliage & seafoam-teal leaf-tuft ramps (darkest occlusion -> sunlit mint crest)
    "0": ("foliage", 0),   # #0c2027 deepest under-bough occlusion & lower sel-out
    "1": ("teal", 0),      # #0c2a34 deep dark-teal occlusion pocket
    "2": ("foliage", 1),   # #0c3431 dark forest-teal inter-tuft crevice
    "3": ("teal", 1),      # #144a50 shaded dark-teal tuft base
    "4": ("foliage", 2),   # #094d3f deep emerald shaded tuft
    "5": ("teal", 2),      # #20706c mid-dark teal leaf / sunlit top-left sel-out
    "6": ("foliage", 3),   # #0c6b52 rich emerald-teal mid-shadow tuft
    "7": ("teal", 3),      # #3c9888 mid seafoam-teal leaf body
    "8": ("foliage", 4),   # #278e67 mid-bright emerald tuft
    "9": ("foliage", 5),   # #4abb81 bright mint-emerald sunlit tuft
    "a": ("teal", 4),      # #6cbca0 lit seafoam-mint upper tuft
    "b": ("foliage", 6),   # #88d7a2 sunlit pale mint tuft crest
    "c": ("teal", 5),      # #a4dcc0 peak sunlit seafoam-mint tuft highlight

    # Twin silver-white birch trunks & dark navy horizontal bark lenticels
    "W": ("white", 6),     # #f7faff peak specular white glint
    "w": ("coolwhite", 5), # #eaf2fb sunlit silver-white birch bark highlight
    "u": ("coolwhite", 4), # #d9e3ed lit silver-white birch bark
    "v": ("coolwhite", 3), # #c1cbd7 mid-lit silver bark
    "s": ("white", 2),     # #aab3bf cool mid-silver bark
    "g": ("coolwhite", 1), # #7e8a99 shaded silver bark / sunlit trunk left sel-out
    "h": ("coolwhite", 0), # #5a6676 under-canopy trunk cast shadow
    "j": ("tile", 2),      # #3e5070 slate-navy trunk cast-shadow rim
    "k": ("tile", 1),      # #2c3858 dark slate-navy right trunk border
    "m": ("navy", 2),      # #262e6c mid-dark navy lenticel tail
    "n": ("navy", 1),      # #181c4c dark navy horizontal bark lenticel mark
    "N": ("navy", 0),      # #0e1030 deepest navy bark scar & basal fissure

    # Beveled 3/4 stone boulders & plinth
    "P": ("stone", 6),     # #ced6df sunlit 3/4 stone bevel highlight ridge
    "p": ("stone", 5),     # #b4bbc5 lit 3/4 stone top plane
    "q": ("stone", 4),     # #979fa9 mid 3/4 stone top plane
    "r": ("stone", 3),     # #808994 upper front vertical stone face
    "t": ("stone", 2),     # #5e6672 mid front vertical stone face
    "d": ("stone", 1),     # #3a424d lower shaded front stone face / slab joint
    "D": ("stone", 0),     # #202733 deep stone crevice & rock base border

    # 3/4 moss cushions draped over top stone ledges
    "M": ("moss", 5),      # #acc9b0 sunlit moss tuft top
    "l": ("moss", 4),      # #86a98d lit moss cluster
    "o": ("moss", 3),      # #66876f mid moss cushion
    "f": ("moss", 2),      # #496554 shaded overhanging moss lip
    "e": ("moss", 1),      # #31453d dark moss crease

    # Faceted cyan mana crystals
    "C": ("glass", 6),     # #c4e0e4 bright cyan crystal top bevel & mana glint
    "y": ("glass", 5),     # #86b8c8 lit cyan crystal left/upper facet
    "z": ("glass", 4),     # #5490a8 mid cyan crystal facet
    "x": ("glass", 3),     # #346a86 shaded blue-cyan lower/right crystal facet
    "X": ("glass", 2),     # #224868 deep sapphire-cyan crystal shadow edge
    "Z": ("glass", 1),     # #162a4a darkest sapphire crystal base border

    # 2px ground contact shadow
    "I": ("ink", 1),       # #1e2736 outer stepped contact shadow
    "K": ("ink", 0),       # #0e1724 core 2px contact shadow
}

# 32x64 hand-authored pixel grid (rows 00..63, cols 00..31).
# Canopy (rows 03..32): 3 overlapping horizontal/winged bough tiers tiled strictly with
# staggered 2-5px jagged leaf-tuft shingles over horizontal dark-teal occlusion pockets.
GRID_32X64: tuple[str, ...] = (
    # 00..02: clean sky margin
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    # 03..12: Tier 1 Apex Crown + Upper Winged Boughs (4 distinct tones: c/9 highlight, 8 mid, 4 shade, 0 crevice in 3-5px flat clusters!)
    ".........5cccc8.5cc98...........",  # 03  two crisp 4-5px flat-clustered apex tufts
    ".......5cccccc885ccc9884........",  # 04  bold 3-6px sunlit mint shelf clusters (no 1px gradient!)
    "......5ccc888884488888844.......",  # 05  distinct value step: lit mint -> mid emerald
    "....5cccc88844400488884440......",  # 06  crisp under-shelf occlusion notch (00)
    "...5cccc88844005cccc884444884...",  # 07  stepped upper-left & center sunlit leaf pads
    "..5ccc888844005ccccc888405cc884.",  # 08  three distinct overlapping bough shelves
    ".5ccc8884440005ccc88884405cc8840",  # 09  4-5px flat tone clusters, zero concentric rings
    "..58884440000048888444000488440.",  # 10  clean shaded underside of Tier 1 crown
    "...44440005cccc80044005ccc8440..",  # 11  deep horizontal occlusion pocket + Tier 2 crests
    "....00005cccccc884005ccccc884...",  # 12  Tier 2 broad sunlit bough pads step forward!
    # 13..21: Tier 2 Broad Shingled Bough Pads (3-6px contiguous flat clusters, 4 distinct steps!)
    "..5cccc85cccc8888445cccc888884..",  # 13  three bold overlapping sunlit mint shelves
    ".5ccccc8888888844405ccc88884440.",  # 14  wide 5-7px mid-emerald leaf body (no pillow balls!)
    ".5ccc88884444444000488888444400.",  # 15  crisp horizontal shelf shadow break
    "..5888444005cccc88400444405cc84.",  # 16  right & center lower bough pads emerge
    ".5cccc88405cccccc88400005cccc884",  # 17  asymmetric left/center/right stepped leaf shelves
    ".5ccc888405ccc8888844005cccc8884",  # 18  bold 4-5px flat value steps
    "..588844404888884444000488888440",  # 19  clean mid -> dark emerald step
    "...444400004444440005cc84444440.",  # 20  deep bough recess + low hanging front pad
    "...5ccc884000000005cccc8840000..",  # 21  Tier 3 hanging front birch bough clusters
    # 22..32: Tier 3 Stepped Lower Birch Boughs + Deep Under-Canopy Vault
    "..5cccc888405ccc845ccc888440....",  # 22  three staggered flat-clustered lower leaf pads
    "..5cc88844405cc8844888844405cc8.",  # 23  right drooping birch leaf cluster (5cc8)
    "...488844000488844044444005ccc84",  # 24  distinct lit-top / dark-bottom shelf geometry
    "....4444000004444000000000488840",  # 25  crisp stepped underside (zero radial puffs!)
    ".....00000000000000000000004440.",  # 26  clean dark under-canopy occlusion vault
    "......000jhg004884000jhk000000..",  # 27  twin birch forks enter dark canopy vault
    "........jhsg004440..jhsgk0484...",  # 28  trunk cast shadow + chunky 3px hanging tuft
    "........jhuvk0000...jhuvsk440...",  # 29  clean trunk separation under vault
    "........ghuvsk......ghuvsk.00...",  # 30  cool cast-shadow transition onto silver bark
    "........gsuvsk......ghuvnmk.....",  # 31  crisp silver bark + right navy lenticel
    "........gwuvvk......gsuuvsk.....",  # 32  sunlight catches left rim below canopy shadow
    # 33..44: Smooth V-diverging twin 3/4 silver-white birch trunks + horizontal navy lenticels
    "........gwuvvk.....gsuuvsk......",  # 33  sunlight catches left rim below canopy shadow
    "........gwuuvk.....gwuuvsk......",  # 34  5px sky gap between twin silver-white trunks
    ".........gwnnmk....gwuvvsk......",  # 35  crisp horizontal dark-navy lenticel (nnm)
    ".........gwuuvk....gwuuvk.......",  # 36  smooth right-edge taper step (x=24 -> x=23)
    ".........gwuvsk....gwunmk.......",  # 37  staggered navy lenticel (nm) on right trunk
    ".........gwuunmk...gwuuvk.......",  # 38  horizontal lenticel (nm) on forward trunk
    ".........gwuvvsk..gNnvvsk.......",  # 39  smooth step-in + birch branch-scar knot (Nn)
    "..........gNnvvsk.gwuuvsk.......",  # 40  dark navy eye scar (Nn) on forward-left trunk
    "..........gwuuvsk.gwuvnmk.......",  # 41  horizontal lenticel (nm) on recessed trunk
    "..........gwuvnmk.gwuuvsk.......",  # 42  horizontal lenticel (nm) on forward trunk
    "..........gwuuvsk.gwuvsk........",  # 43  smooth right-edge taper step (x=23 -> x=22)
    "..........gwnnvsk.gwnnmk...WC...",  # 44  lenticels + right diagonal cyan crystal tip!
    # 45..59: 3/4 staggered root flare + solid mossy boulders + faceted cyan/seafoam crystals
    "....WC....gwuuvsk.gwuuvk.WCyzX..",  # 45  left & right diagonal cyan crystal prisms
    "...WCyX...gwuvnmk.gwuvskWCyzxX..",  # 46  bold right crystal spire (like reference oak)
    "...CyzxX..gwuuvskMlwuNskCyzzxX..",  # 47  moss cushion behind recessed-right trunk
    "....CyzxX.gNnvvsklofNuvkxyzzX...",  # 48  recessed-right trunk enters upper 3/4 shelf
    "....yzzxX.gwuuvskofWCgNkxyzX....",  # 49  central cyan mana rift crystal (WC) in cleft
    ".....yzxX.gwuNnmkpCyyDNNkWCyX...",  # 50  recessed-right trunk rooted at y=50 (3/4 depth!)
    ".....acbzxgwuvvskCyzxMpPqCyzxX..",  # 51  front-left seafoam prism (acb) & right shard
    "....Mac96XgwuvNskxzZMoflqCyzxX..",  # 52  3/4 mossy stone shelf + faceted front shards
    "...Mlof86ZgwuNNshzZPPpofpqyzxMo.",  # 53  forward-left trunk extends 6px lower than right
    "..Mloep84ZghNuvNskDPpqefqrtxMlo.",  # 54  3 interlocking 3/4 mossy boulders (zero holes!)
    "..pPqrtd6DgwNNvNNkpPqrtddDpPqrt.",  # 55  lit top-left stone bevels (pPq) on boulders
    "..qrttddDDNkgNgNNDqrrttdDDqrttd.",  # 56  birch root toes grip ground around center stone
    "...tdddDDDNkdtdNNDtrrdddDDdtddd.",  # 57  solid shaded rock & root-cleft belly (no holes)
    "...DDDDDDDNNDDDNNDDdDDDDDDDddDD.",  # 58  grounded rock & root toes resting on shadow
    "....DDDDDDDDDDDDDDDDDDDDDDDDDD..",  # 59  stepped stone base foot
    # 60..61: exact 2px ground contact shadow + 62..63 clean bottom margin
    "....IKKKKKKKKKKKKKKKKKKKKKKKI...",  # 60  contact shadow row 1
    "......IKKKKKKKKKKKKKKKKKKKI.....",  # 61  contact shadow row 2 (exact 2px thickness)
    "................................",  # 62
    "................................",  # 63
)


def load_ramp_colors(palette_path: Path) -> dict[str, tuple[int, int, int]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = raw["ramps"]
    cmap: dict[str, tuple[int, int, int]] = {}
    for sym, (ramp_name, idx) in SYMBOL_BINDINGS.items():
        hx = ramps[ramp_name][idx].lstrip("#")
        cmap[sym] = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
    return cmap


def build_sprite() -> Image.Image:
    if len(GRID_32X64) != 64:
        raise ValueError(f"Expected 64 rows, got {len(GRID_32X64)}")
    cmap = load_ramp_colors(PALETTE_PATH)
    im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(GRID_32X64):
        if len(row) != 32:
            raise ValueError(f"Row {y:02d} has length {len(row)} != 32: {row!r}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise KeyError(f"Unknown symbol {ch!r} at ({x}, {y})")
            r, g, b = cmap[ch]
            px[x, y] = (r, g, b, 255)
    return im


def main() -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    im = build_sprite()
    im.save(OUT_PNG)
    print(f"Wrote {OUT_PNG} ({im.width}x{im.height})")


if __name__ == "__main__":
    main()
