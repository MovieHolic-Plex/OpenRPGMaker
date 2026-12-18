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
for ramp_colors in PALETTE.values():
  for hex_c in ramp_colors:
    rgba = hex_to_rgba(hex_c)
    ALLOWED_RGB.add(rgba[:3])


def get_color(ramp, idx):
  return hex_to_rgba(PALETTE[ramp][idx])


def validate_image(img, name):
  w, h = img.size
  pixels = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(
            f"[{name}] Invalid alpha {a} at ({x}, {y}); must be 0 or 255."
        )
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"[{name}] Color ({r}, {g}, {b}) at ({x}, {y}) is not in the locked"
            " palette."
        )


def grid_to_image(grid, legend):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    if len(row) != w:
      raise ValueError(f"Row {y} length {len(row)} != {w}")
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = legend[ch]
  return img


def make_wheelbarrow():
  # 32x16 sprite: Curled beech leaf holding three yellow pollen pellets
  # between twig handles, with a blue four-hole button front wheel.
  legend = {
      # Contact shadow (asphalt)
      "s": get_color("asphalt", 0),
      "z": get_color("asphalt", 1),
      # Twig frame & handles (wood)
      "w": get_color("wood", 0),
      "W": get_color("wood", 1),
      "d": get_color("wood", 2),
      "D": get_color("wood", 4),
      "l": get_color("wood", 5),
      "L": get_color("wood", 6),
      # Curled beech leaf body (foliage)
      "f": get_color("foliage", 0),
      "F": get_color("foliage", 1),
      "g": get_color("foliage", 2),
      "G": get_color("foliage", 3),
      "m": get_color("foliage", 4),
      "M": get_color("foliage", 5),
      "H": get_color("foliage", 6),
      # Three yellow pollen pellets (yellow)
      "y": get_color("yellow", 0),
      "Y": get_color("yellow", 1),
      "o": get_color("yellow", 2),
      "O": get_color("yellow", 3),
      "p": get_color("yellow", 4),
      "P": get_color("yellow", 5),
      # Blue 4-hole button front wheel (blue)
      "b": get_color("blue", 0),
      "B": get_color("blue", 1),
      "u": get_color("blue", 2),
      "U": get_color("blue", 3),
      "c": get_color("blue", 4),
      "C": get_color("blue", 5),
  }

  grid = [
      "................................",
      "...........ffffff...............",
      "...wwww...fMHHHHMf..............",
      "..wLLDdw.fMHmmmmyyf.............",
      "..wwwwddwfMmyyyYPPyf............",
      "......wddfmYPPpOYOyyff..........",
      "....wwwwdfgYPpOyyYPpOyff...bbbb.",
      "...wLLDddfgOyyYPPpOOYFHMf.bCCcUb",
      "...wwwwddFFyyyYPpOyyFFmMfbuCbBub",
      ".......wfMHHHHMmyyFFggGFwbuccUub",
      "........fFMMMMmmGGGGggGFbLLcbuUb",
      ".........fFFggggGGGgGFFwbwwubBub",
      "..........ffFFFFgGGFFfwWbBbuUUb.",
      ".........wDWfffffFFFffwDWszbbbb.",
      ".........wDwsszzzzzzsswDwsszzzz.",
      ".........www..........www.......",
  ]
  return grid_to_image(grid, legend)


def make_lotus_shower():
  # 16x16 sprite: Hollow green gourd with oval filling hole on top
  # and tilted lotus seed head at the end of its spout with dark spray holes.
  legend = {
      # Contact shadow (asphalt)
      "s": get_color("asphalt", 0),
      "z": get_color("asphalt", 1),
      # Hollow green gourd body & spout (green)
      "g": get_color("green", 0),
      "G": get_color("green", 1),
      "m": get_color("green", 2),
      "M": get_color("green", 3),
      "l": get_color("green", 4),
      "L": get_color("green", 5),
      # Dried stem / rim accent (wood)
      "w": get_color("wood", 0),
      "W": get_color("wood", 2),
      "d": get_color("wood", 4),
      # Tilted lotus seed head (moss + dark spray holes)
      "k": get_color("moss", 0),
      "K": get_color("moss", 1),
      "n": get_color("moss", 2),
      "N": get_color("moss", 3),
      "p": get_color("moss", 4),
      "P": get_color("moss", 5),
      "h": get_color("ink", 0),
  }

  grid = [
      ".....ww.........",
      "....wddw........",
      "...ggWWgg.......",
      "..gLMggggMg.....",
      ".gLLgGGGGgMgkk..",
      ".gLMgGggggMkpPk.",
      "..gLMMllllkPphNk",
      "..gGMMMMmgkphnNk",
      ".gLLMmmmggkPphNk",
      "gLLMMMMMmg.kKhnk",
      "gLMMMMMMmgg.kkk.",
      "gLMMMMMmmMg.....",
      "gGMMMMmmmMg.....",
      ".gGMMMmmGgs.....",
      "..gGGGGggszz....",
      "...ggggggss.....",
  ]
  return grid_to_image(grid, legend)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-fairy-button-wheelbarrow": (make_wheelbarrow(), (32, 16)),
      "fa-fairy-lotus-shower": (make_lotus_shower(), (16, 16)),
  }

  for sprite_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"[{sprite_id}] Expected size {expected_size}, got {img.size}"
      )
    validate_image(img, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()