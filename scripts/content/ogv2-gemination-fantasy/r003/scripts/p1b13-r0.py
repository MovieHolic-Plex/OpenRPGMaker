import os
import pathlib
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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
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


def hex_to_rgba(hex_str):
  h = hex_str.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp in PALETTE.values():
  for c in ramp:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def get_color(code):
  if code == ".." or code == "  ":
    return (0, 0, 0, 0)
  prefix = code[0]
  idx = int(code[1])
  ramp_map = {
      "B": "brick",
      "C": "cream",
      "P": "pink",
      "S": "soil",
      "I": "ink",
      "F": "foliage",
      "A": "asphalt",
      "K": "kuro",
      "Y": "yellow",
  }
  return hex_to_rgba(PALETTE[ramp_map[prefix]][idx])


def grid_to_image(grid_lines):
  h = len(grid_lines)
  w = len(grid_lines[0]) // 2
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, line in enumerate(grid_lines):
    for x in range(w):
      code = line[x * 2 : x * 2 + 2]
      px[x, y] = get_color(code)
  return img


def verify_image(img, expected_size, name):
  if img.size != expected_size:
    raise ValueError(
        f"{name}: Expected size {expected_size}, got {img.size}"
    )
  px = img.load()
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: Color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
        )


def make_rhubarb_forcer():
  # 16x32 strict 3/4 top-down view
  # C = cream (knobbed lid), B = brick (terracotta bell & raised ribs),
  # P = pink (curled rhubarb stalk), Y = yellow/foliage leaf tip,
  # S = soil (dark cavity & chip interior), I = ink (contact shadow)
  grid = [
      "............C0C0C0C0............",  # 0: Knob top outline
      "..........C0C6C5C4C2C0..........",  # 1: Knob top highlight
      "..........C0C5C4C3C1C0..........",  # 2: Knob base
      "........C0C0C3C2C2C1C0C0........",  # 3: Lid upper rim
      "......C0C6C6C5C5C4C3C2C1C0......",  # 4: Lid top plane (lit top-left)
      "....C0C6C6C5C5C4C4C3C3C2C1C0....",  # 5: Lid top plane widest
      "....C0C5C5C4C4C3C3C2C2C1C1C0....",  # 6: Lid top plane lower
      "....B0C0C3C3C2C2C2C1C1C1C0B0....",  # 7: Lid front rim sitting in collar
      "..B0B5B0C0C0C0C0C0C0C0C0B0B2B0..",  # 8: Terracotta top collar rim
      "..B0B6B5B4B4B3B3B3B2B2B2B1B1B0..",  # 9: Terracotta upper shoulder (3/4 plane)
      "..B0B5B5B4B4B4B3B3B3B2B2B2B1B0..",  # 10: Shoulder sloping into body
      "B0B5B5B4B4B4B3B3B3B2B2B2B1B1B1B0",  # 11: Upper belly
      "B0B5B4B4B4B3B3B3B2B2B2B2B1B1B1B0",  # 12: Upper belly shading
      "B0B6B6B6B5B5B5B4B4B4B3B3B2B2B1B0",  # 13: Raised rib 1 (top highlight)
      "B0B3B3B2B2B2B2B1B1B1B1B1B0B0B0B0",  # 14: Raised rib 1 (bottom shadow underscore)
      "B0B5B5B4B4B4B3B3B3B2B2B2B1B1B1B0",  # 15: Mid belly between ribs
      "B0B5B4B4B4B3B3B3B2B2B2B2B1B1B1B0",  # 16: Mid belly
      "B0B5B4B4B3B3B3B3B2B2B2B1B1B1B1B0",  # 17: Mid belly
      "B0B6B6B6B5B5B5B4B4B4B3B3B2B2B1B0",  # 18: Raised rib 2 (top highlight)
      "B0B3B3B2B2B2B2B1B1B1B1B1B0B0B0B0",  # 19: Raised rib 2 (bottom shadow underscore)
      "B0B5B5B4B4B4B3B3B3B2B2B2B1B1B1B0",  # 20: Lower belly
      "B0B5B4B4B4B3B3B3B2B2B2B2B1B1B1B0",  # 21: Lower belly
      "B0B5B4B4B3B3B3B2B2B2B2B1B1B1B1B0",  # 22: Lower belly
      "B0B5B4B4B3B0B0B0B0B2B2B1B1B1B1B0",  # 23: Top arch of chip in front skirt
      "B0B5B4B4B0S0S0P0P0B0B2B1B1B1B1B0",  # 24: Chipped opening + dark cavity
      "B0B6B5B5B0S0P0P4P3P0B0B3B2B2B1B0",  # 25: Flared skirt rim + pink stalk emerging
      "B0B4B3B3B0P0P5P4P3P2P0B2B2B1B1B0",  # 26: Stalk curving out from chipped gap
      "I0B0B0B0P0P5P4P2P0P3P2P0B0B0B0I0",  # 27: Skirt bottom outline + curled stalk
      "..I0I0I0P0P4P3P0Y0Y4P1P0I0I0I0..",  # 28: Curled pink stalk + yellow forced leaf bud
      "........I0P0P0P0Y0Y3Y0I0........",  # 29: Stalk bottom outline & curled tip
      "..........I0I0I0I0I0I0..........",  # 30: Soft contact shadow
      "................................",  # 31: Bottom margin
  ]
  return grid_to_image(grid)


def make_seedling_plug_tray():
  # 32x16 strict 3/4 top-down view
  # K = kuro (charcoal clay tray), S = soil (square soil plugs),
  # F = foliage (lime-green paired seed leaves in back row, plus 3 front plugs),
  # I = ink (contact shadow)
  grid = [
      "......F0F0..........F0F0..........F0F0..........F0F0............",  # 0: Back leaf tips
      "....F0F6F5F0..F0F0F0F6F5F0..F0F0F0F6F5F0..F0F0F0F6F5F0..F0F0....",  # 1: Paired lime leaves (back row)
      "..K0F0F5F4F0F0F6F5F0F5F4F0F0F6F5F0F5F4F0F0F6F5F0F5F4F0F0F6F5F0..",  # 2: Tray back rim + paired leaves
      "..K0K5K0F3F2F0F4F3F0K0F3F2F0F4F3F0K0F3F2F0F4F3F0K0F3F2F0F4F3F0..",  # 3: Leaf stems entering back row plugs
      "K0K5K4S0S3S2F0S2S1S0K4S3S2F0S2S1S0K4S3S2F0S2S1S0K4S3S2F0S2S1S0K0",  # 4: Back row square soil plugs (4 cells)
      "K0K5K3S0S2S2S1S1S1S0K3S2S2S1S1S1S0K3S2S2S1S1S1S0K3S2S2S1S1S1S0K0",  # 5: Back row soil plugs lower half
      "K0K5K4K4K4K4K4K4K3K3K4K4K4K4K4K3K3K4K4K4K4K4K3K3K4K4K4K4K4K3K2K0",  # 6: Horizontal charcoal clay divider wall
      "K0K5K3S0S3S2F0F6F5F0K3S0S0S0S0S0S0K3S3S2F0F6F5F0K3S3S2F0F6F5F0K0",  # 7: Front row: Cell 1, Cell 2 (EMPTY), Cell 3, Cell 4
      "K0K4K2S0F6F5F4F4F3S0K2S0K0K0K0K1S0K2F6F5F4F4F3S0K2F6F5F4F4F3S0K0",  # 8: Front row sprouts + deep empty cell cavity
      "K0K4K2S0S2F3S1S1S1S0K2S0K0K1K1K2S0K2S2F3S1S1S1S0K2S2F3S1S1S1S0K0",  # 9: Front row soil plugs & empty cell floor
      "K0K5K5K5K4K4K4K4K4K4K4K4K4K3K3K3K3K3K3K3K3K3K2K2K2K2K2K2K2K2K1K0",  # 10: Tray front lip top edge (lit)
      "K0K3K4K3K3K3K3K3K3K2K3K3K2K2K2K2K2K2K2K2K2K1K2K1K1K1K1K1K1K1K1K0",  # 11: Tray front vertical face upper
      "K0K2K3K2K2K2K2K2K2K1K2K2K2K2K1K2K2K1K1K1K1K1K1K1K1K1K1K1K1K0K0K0",  # 12: Tray front vertical face mid
      "..K0K1K2K1K1K1K1K1K1K1K1K1K1K1K1K1K1K1K1K0K0K0K1K0K0K0K0K0K0K0..",  # 13: Tray tapered base
      "..I0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0K0I0..",  # 14: Tray bottom outline + shadow edge
      "....I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0I0....",  # 15: Soft contact shadow
  ]
  return grid_to_image(grid)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-rhubarb-forcer": (make_rhubarb_forcer(), (16, 32)),
      "fa-seedling-plug-tray": (make_seedling_plug_tray(), (32, 16)),
  }

  for sprite_id, (img, expected_size) in sprites.items():
    verify_image(img, expected_size, sprite_id)
    img.save(out_dir / f"{sprite_id}.png", "PNG")


if __name__ == "__main__":
  main()