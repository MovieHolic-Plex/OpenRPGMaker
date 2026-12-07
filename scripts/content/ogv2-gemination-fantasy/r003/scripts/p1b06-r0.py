import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp in PALETTE.values():
  for c in ramp:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def get_c(ramp, idx):
  return hex_to_rgba(PALETTE[ramp][idx])


def validate_and_save(img, path):
  w, h = img.size
  pixels = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x}, {y}) in {path}")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y}) in {path}")
  img.save(path, "PNG")


def render_grid(grid, cmap):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    if len(row) != w:
      raise ValueError(f"Row {y} length {len(row)} != {w}")
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = cmap[ch]
  return img


def make_willow_knee_harp():
  cmap = {
      # Honey-colored willow wood (floorwood + yellow highlight)
      "W": get_c("floorwood", 0),
      "w": get_c("floorwood", 1),
      "1": get_c("floorwood", 2),
      "2": get_c("floorwood", 3),
      "3": get_c("floorwood", 4),
      "4": get_c("floorwood", 5),
      "5": get_c("yellow", 4),
      # Leaf crown (foliage)
      "F": get_c("foliage", 0),
      "f": get_c("foliage", 1),
      "l": get_c("foliage", 3),
      "L": get_c("foliage", 4),
      "v": get_c("foliage", 5),
      "V": get_c("foliage", 6),
      # Deep green soundbox (green)
      "G": get_c("green", 0),
      "g": get_c("green", 1),
      "s": get_c("green", 2),
      "S": get_c("green", 3),
      "b": get_c("green", 4),
      "B": get_c("green", 5),
      # Pale strings & bridges (cream)
      "C": get_c("cream", 1),
      "c": get_c("cream", 3),
      "t": get_c("cream", 5),
      "T": get_c("cream", 6),
      # Contact shadow (ink)
      "K": get_c("ink", 0),
      "k": get_c("ink", 1),
  }

  # 16x32 pixel grid: 3/4 top-down willow knee harp
  # Top crown leaf (rows 1-6), curved neck top-plane & tuning pegs (rows 5-9),
  # curved left pillar & fanning pale strings (rows 8-19),
  # deep green 3/4 top-down soundbox facing forward (rows 17-29), contact shadow (row 30)
  grid = [
      "................",  # 0
      ".......FF.......",  # 1: leaf tip
      ".....FFVVFF.....",  # 2: leaf upper blade
      "....FVVvvLlF....",  # 3: leaf mid blade + bright top plane
      "...FW45vVLlfF...",  # 4: willow stem transitioning into leaf vein
      "..FW4543FFlf....",  # 5: honey willow crown arch top plane
      ".FW454321WF.....",  # 6: arch sweeping left + inner shadow
      ".FW432WWTCtW....",  # 7: left pillar curve + tuning pegs under arch
      ".FW43W.T.c.t....",  # 8: pillar + 3 strings dropping from crown
      ".FW42W.T.c.t.t..",  # 9: pillar + 4th string joining
      ".FW42W.T.c.t.c..",  # 10: strings fanning slightly toward soundbox
      ".FW42W.T.c.t.c..",  # 11
      ".FW42W.T.c.t.c..",  # 12
      "..FW32WT.c.t.c..",  # 13: pillar curving inward toward soundbox knee
      "..FW431T.c.t.c..",  # 14
      "...FW42T.c.t.c..",  # 15
      "...GGW3T.c.t.cG.",  # 16: back rim of deep green soundbox
      "..GbbGGTcctttcG.",  # 17: 3/4 top plane of soundbox + string bridge
      ".GbBBbsCCCCCCCCG",  # 18: soundbox top deck (bright top-left) + bridge bar
      ".GbBSssGGGGGGGGG",  # 19: front lip separating top plane from front face
      ".GbSssgGbbSssgG.",  # 20: soundbox front face + left side plane
      ".GSssgGGbSGgssG.",  # 21: front face with carved soundhole top
      ".GSsgGGGbsGGgsG.",  # 22: dark resonant soundhole center
      ".GSsgGGGbSGggsG.",  # 23: soundhole bottom rim
      ".GsggGGW4321ggG.",  # 24: lower tailpiece in honey willow
      ".GsggGGGWWWWggG.",  # 25: tailpiece shadow
      "..GgggGGGGgggG..",  # 26: lower soundbox taper
      "..WW321GG21wWW..",  # 27: honey willow base molding & feet
      "..KW4321121wWK..",  # 28: base resting on ground + shadow corners
      "..KKWWWWWWWWKK..",  # 29: base bottom outline + contact shadow
      "...KKKKKKKKKK...",  # 30: opaque soft contact shadow
      "................",  # 31
  ]
  return render_grid(grid, cmap)


def make_moonleaf_coracle():
  cmap = {
      # Silver-green moonleaf (midori)
      "M": get_c("midori", 0),
      "m": get_c("midori", 1),
      "1": get_c("midori", 2),
      "2": get_c("midori", 3),
      "3": get_c("midori", 4),
      "4": get_c("midori", 5),
      "5": get_c("midori", 6),
      "6": get_c("midori", 7),
      # Lavender down bedding inside cradle (pavement + white + ink)
      "L": get_c("ink", 1),
      "l": get_c("pavement", 2),
      "p": get_c("pavement", 3),
      "P": get_c("pavement", 4),
      "v": get_c("pavement", 5),
      "V": get_c("white", 4),
      # Birch rockers (cream + cedar)
      "B": get_c("cedar", 0),
      "b": get_c("cream", 1),
      "c": get_c("cream", 3),
      "C": get_c("cream", 5),
      "W": get_c("cream", 6),
      # Contact shadow (ink)
      "K": get_c("ink", 0),
  }

  # 32x16 pixel grid: 3/4 top-down moonleaf coracle cradle
  # Rows 1-7: curled silver-green leaf canopy hood (left) & open top plane showing
  #           plump lavender down cushions & pillow ( about 40% height ).
  # Rows 7-12: high front leaf lip curving up with silver-green branching veins.
  # Rows 12-14: two curved pale birch wood rockers with bark notches + contact shadow.
  grid = [
      "................................",  # 0
      "....MMMMMM......................",  # 1: curled leaf hood top crest
      "..MM665544MMMM..................",  # 2: hood highlight + upper back rim
      ".M665432115544MMMMMMMMMMMMM.....",  # 3: hood curve + back rim of coracle
      ".M65421LLpvVvp3344444332216MM...",  # 4: interior lavender pillow + back rim
      "M65431LpVVvPvpLlppPPvvVp21566M..",  # 5: plush lavender down bedding (top plane)
      "M65432LpVvPplLpPvVVvPpll124566M.",  # 6: tufted down folds inside leaf bowl
      "M65443MMpPplLppvVVpPplMM334455M.",  # 7: high front lip rising over bedding
      ".M655432MMMMMMMpplMMMM33554332M.",  # 8: high curved front lip top edge
      ".M456654332234MMMMMMMM43365321M.",  # 9: front lip face + upper vein branches
      "..M23456666543345666543245321M..",  # 10: central bright midrib vein across lip
      "...MM12334325422334325423211M...",  # 11: lower side veins + bottom leaf hull
      "...BBcMMMMMMMMm11111mMMMMMMMMcBB",  # 12: hull base + birch rocker tips curling up
      "..BCWcbB..BccBBBBBBBBccB..BbcWCB",  # 13: two birch rockers under left & right
      "...BBBBK.BWCccbB..BbccCWB.KBBBB.",  # 14: birch rocker runners + contact shadow
      ".........KKKKKKK..KKKKKKK.......",  # 15: ground contact shadow under rockers
  ]
  return render_grid(grid, cmap)


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  harp = make_willow_knee_harp()
  validate_and_save(harp, os.path.join(out_dir, "fa-willow-knee-harp.png"))

  coracle = make_moonleaf_coracle()
  validate_and_save(coracle, os.path.join(out_dir, "fa-moonleaf-coracle.png"))


if __name__ == "__main__":
  main()