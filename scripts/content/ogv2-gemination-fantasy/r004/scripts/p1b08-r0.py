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


def validate_image(img, name):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: Invalid color #{r:02x}{g:02x}{b:02x} at ({x},{y})"
        )


def make_grid_image(grid_str, legend):
  lines = [line.strip() for line in grid_str.strip().split("\n")]
  h = len(lines)
  w = len(lines[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, line in enumerate(lines):
    if len(line) != w:
      raise ValueError(f"Row {y} width {len(line)} != {w}")
    for x, ch in enumerate(line):
      if ch != ".":
        px[x, y] = legend[ch]
  return img


def build_snowshoes():
  # 32x16 px. Two willow snowshoes overlapping on snow, open diamond webbing across tops,
  # dark red toe bindings raised along the near edge, 3/4 top-down view with front depth.
  legend = {
      # Snow cushion / soft contact shadow under snowshoes
      "s": get_c("coolwhite", 0),  # shadow dark coolwhite
      "S": get_c("coolwhite", 1),  # shadow mid coolwhite
      "N": get_c("coolwhite", 3),  # snow mid
      "M": get_c("coolwhite", 4),  # snow light
      "K": get_c("coolwhite", 5),  # snow highlight
      # Willow wood frame (cedar & wood ramps)
      "0": get_c("wood", 0),  # darkest wood outline
      "1": get_c("wood", 1),  # dark wood front-face shadow
      "2": get_c("wood", 2),  # front-face mid-dark
      "3": get_c("cedar", 2),  # wood mid
      "4": get_c("cedar", 4),  # wood top plane light
      "5": get_c("cedar", 5),  # wood top plane highlight
      "6": get_c("cedar", 6),  # wood top-left specular
      # Open diamond webbing (straw / cream twine + snow visible through holes)
      "w": get_c("straw", 1),  # webbing dark shadow/knot
      "W": get_c("straw", 3),  # webbing mid cord
      "Y": get_c("straw", 5),  # webbing bright diamond strand
      "h": get_c("coolwhite", 2),  # open hole showing shaded snow beneath
      # Dark red toe bindings raised along near edge
      "r": get_c("maple", 0),  # dark red binding outline
      "R": get_c("maple", 1),  # dark red binding shadow / front face
      "A": get_c("maple", 2),  # rich dark red binding mid
      "B": get_c("maple", 3),  # dark red binding top highlight
      "C": get_c("maple", 4),  # raised strap top glint
  }

  # Left/back snowshoe runs from (x=1, y=1) to tail at (x=19, y=9)
  # Right/front overlapping snowshoe runs from tail at (x=11, y=6) to wide rounded toe at (x=30, y=13)
  grid = """
    ....00000000....................
    ..0056655443000.................
    .056WwhwWwhwW4300...............
    05YwWrrRArWwhw43200.............
    04whrBCACBrWwhw310sS............
    032RRAAARR23400000000000........
    .0122rRRR22005666555444300......
    ..s0011120056YwhwYwhwWwh4300....
    ...sS000056YwhwYwhwYwhwWwh4300..
    .....sSS05YwWrrrAAArWwhwWwh4320.
    .......s04whrBCACACBrWwhwW43210.
    ........0322rRAAAAARr223332110s.
    .........01122rRRRRr222111100sS.
    ..........s0001122111000000ssSM.
    ...........ssS0000000ssssSSNNMK.
    ..............ssssssssSSSNNMMK..
    """
  return make_grid_image(grid, legend)


def build_ice_skates():
  # 16x16 px. Two short wooden skate soles side by side, russet foot straps on top,
  # curled steel runners glinting beneath their toes, strict 3/4 top-down perspective.
  legend = {
      # Contact shadow on ice/ground
      "s": get_c("coolwhite", 0),
      "S": get_c("coolwhite", 1),
      # Wooden skate soles (wood / floorwood)
      "0": get_c("wood", 0),  # wood dark outline
      "1": get_c("wood", 1),  # wood front/side thickness shadow
      "2": get_c("wood", 3),  # wood front face mid
      "3": get_c("wood", 4),  # wood top plane dark
      "4": get_c("wood", 5),  # wood top plane mid-light
      "5": get_c("wood", 6),  # wood top plane highlight
      # Russet foot straps (brick / aka / orange-brown russet leather)
      "r": get_c("brick", 0),  # strap dark outline/crease
      "R": get_c("brick", 2),  # russet shadow
      "A": get_c("brick", 3),  # russet mid
      "B": get_c("brick", 4),  # russet top highlight
      "C": get_c("brick", 5),  # russet bright edge
      "G": get_c("yellow", 4),  # tiny brass buckle glint
      # Curled steel runners beneath toes
      "m": get_c("steel", 0),  # steel darkest outline
      "M": get_c("steel", 2),  # steel dark shaded runner
      "L": get_c("steel", 4),  # steel mid blade
      "H": get_c("steel", 5),  # steel bright runner edge
      "W": get_c("steel", 6),  # steel toe curl specular glint
  }

  # Left skate: x=1..7, y=2..14
  # Right skate: x=8..14, y=3..15
  # Both angled slightly forward-left so curled toe runners glint at front-left/bottom-left of each sole.
  grid = """
    ................
    ...0000.........
    ..055430..0000..
    .05CBAR30055430.
    .04BGAR205CBAR30
    .054334204BGAR20
    .04CBAR105433420
    .m0RAAR104CBAR10
    mWM03321m0RAAR10
    mHm01210WM03321.
    .mML110mHm01210.
    ..mHLMm.mML110s.
    ...mmmS..mHLMms.
    ...ssSS...mmmSs.
    ...........ssSS.
    ................
    """
  return make_grid_image(grid, legend)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Output directory required in sys.argv[1]")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-winter-snowshoes": (build_snowshoes(), (32, 16)),
      "fa-winter-ice-skates": (build_ice_skates(), (16, 16)),
  }

  for sp_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"{sp_id}: Expected size {expected_size}, got {img.size}"
      )
    validate_image(img, sp_id)
    img.save(os.path.join(out_dir, f"{sp_id}.png"), "PNG")


if __name__ == "__main__":
  main()