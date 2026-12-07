import os
import pathlib
import sys
from PIL import Image

PALETTE_RAW = {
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
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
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


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_RAW.items()
}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2]) for colors in PAL.values() for rgba in colors
}


def validate_and_save(img, filepath):
  w, h = img.size
  pixels = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"Invalid RGB ({r}, {g}, {b}) at ({x}, {y})")
  img.save(filepath, "PNG")


def make_pottery_nest():
  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  px = img.load()

  b = PAL["brick"]
  t = PAL["teal"]
  cr = PAL["cream"]
  sh = PAL["pavement"][0]

  grid = [
      # y=0: transparent top margin
      [None] * 16,
      # y=1: Top Bowl 1 back terracotta rim
      [
          None,
          None,
          None,
          None,
          b[0],
          b[4],
          b[6],
          b[5],
          b[5],
          b[4],
          b[3],
          b[0],
          None,
          None,
          None,
          None,
      ],
      # y=2: Top Bowl 1 rim edge + turquoise glaze interior top
      [
          None,
          None,
          b[0],
          b[4],
          b[5],
          t[1],
          t[2],
          t[2],
          t[3],
          t[3],
          t[2],
          b[4],
          b[2],
          b[0],
          None,
          None,
      ],
      # y=3: Wide turquoise interior cavity (lit on bottom-right inner wall)
      [
          None,
          b[0],
          b[5],
          t[1],
          t[2],
          t[2],
          t[3],
          t[3],
          t[4],
          t[4],
          t[5],
          t[3],
          t[1],
          b[3],
          b[0],
          None,
      ],
      # y=4: Turquoise floor + inner bottom highlight
      [
          None,
          b[0],
          b[4],
          t[0],
          t[1],
          t[3],
          t[4],
          t[5],
          t[5],
          t[4],
          t[3],
          t[2],
          t[0],
          b[2],
          b[0],
          None,
      ],
      # y=5: Bowl 2 outer rim cradling Bowl 1's front lip
      [
          None,
          b[0],
          b[3],
          b[5],
          b[6],
          b[5],
          b[5],
          b[4],
          b[4],
          b[3],
          b[3],
          b[2],
          b[2],
          b[1],
          b[0],
          None,
      ],
      # y=6: Bowl 1 front belly with pale cream/turquoise glaze accent band
      [
          None,
          b[0],
          t[1],
          b[2],
          cr[4],
          cr[6],
          cr[5],
          cr[5],
          cr[4],
          cr[3],
          cr[2],
          b[1],
          t[0],
          b[1],
          b[0],
          None,
      ],
      # y=7: Bowl 2 front lip & terracotta clay band
      [
          None,
          b[0],
          b[4],
          b[5],
          b[6],
          b[5],
          b[4],
          b[4],
          b[4],
          b[3],
          b[3],
          b[2],
          b[1],
          b[1],
          b[0],
          None,
      ],
      # y=8: Bowl 2 front turquoise glaze band + Bowl 3 outer rim peeking at sides
      [
          None,
          b[0],
          b[3],
          t[2],
          t[4],
          t[5],
          t[4],
          t[3],
          t[3],
          t[2],
          t[2],
          t[1],
          t[0],
          b[2],
          b[0],
          None,
      ],
      # y=9: Bowl 3 front terracotta rim wrapping under Bowl 2
      [
          None,
          b[0],
          b[4],
          b[5],
          b[6],
          b[5],
          b[4],
          b[4],
          b[4],
          b[3],
          b[2],
          b[2],
          b[1],
          b[1],
          b[0],
          None,
      ],
      # y=10: Bowl 3 front cream & turquoise glaze band
      [
          None,
          b[0],
          b[2],
          cr[3],
          cr[5],
          cr[6],
          t[4],
          t[3],
          cr[4],
          cr[3],
          cr[2],
          cr[1],
          b[1],
          b[0],
          None,
          None,
      ],
      # y=11: Bowl 4 (base bowl) sturdy terracotta rim wrapping under Bowl 3
      [
          None,
          None,
          b[0],
          b[4],
          b[5],
          b[6],
          b[5],
          b[4],
          b[4],
          b[3],
          b[3],
          b[2],
          b[1],
          b[0],
          None,
          None,
      ],
      # y=12: Bowl 4 lower turquoise glaze stripe
      [
          None,
          None,
          b[0],
          t[1],
          t[3],
          t[4],
          t[4],
          t[3],
          t[3],
          t[2],
          t[1],
          t[0],
          b[1],
          b[0],
          None,
          None,
      ],
      # y=13: Bowl 4 tapered terracotta foot base
      [
          None,
          None,
          None,
          b[0],
          b[3],
          b[5],
          b[4],
          b[4],
          b[3],
          b[2],
          b[2],
          b[1],
          b[0],
          None,
          None,
          None,
      ],
      # y=14: Bowl 4 bottom outline resting on shadow
      [
          None,
          None,
          None,
          sh,
          b[0],
          b[0],
          b[0],
          b[0],
          b[0],
          b[0],
          b[0],
          b[0],
          sh,
          sh,
          None,
          None,
      ],
      # y=15: Soft opaque contact shadow
      [
          None,
          None,
          None,
          None,
          sh,
          sh,
          sh,
          sh,
          sh,
          sh,
          sh,
          sh,
          sh,
          None,
          None,
          None,
      ],
  ]

  for y in range(16):
    for x in range(16):
      if grid[y][x] is not None:
        px[x, y] = grid[y][x]

  return img


def make_market_yardstick():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  px = img.load()

  o = PAL["orange"]  # Copper cap
  cr = PAL["cream"]  # Boxwood stick
  w = PAL["wood"]  # Squat slotted wooden foot + dark notches
  sh = PAL["pavement"][0]  # Contact shadow

  # 1. Copper cap at top (y=1..5, x=5..10)
  cap_rows = {
      1: [o[0], o[3], o[4], o[4], o[3], o[0]],  # Top back edge
      2: [o[0], o[4], o[5], o[5], o[4], o[0]],  # Top flat plane (3/4 view)
      3: [o[0], o[3], o[5], o[4], o[2], o[0]],  # Front bevel highlight
      4: [o[0], o[2], o[4], o[3], o[1], o[0]],  # Front copper sleeve + rivet
      5: [o[0], o[1], o[2], o[2], o[1], o[0]],  # Bottom collar transition
  }
  for y, row in cap_rows.items():
    for idx, col in enumerate(row):
      px[5 + idx, y] = col

  # 2. Boxwood measuring stick shaft (y=6..23, x=5..10)
  # Left/front face (x=6,7,8), right receding side face (x=9), outlines at x=5 and x=10
  for y in range(6, 24):
    rel = y - 6
    px[5, y] = cr[0]  # Boxwood dark outline left
    px[10, y] = cr[0]  # Boxwood dark outline right

    if rel % 4 == 1:
      # Major dark notch burned into front edge
      px[6, y] = w[1]
      px[7, y] = w[2]
      px[8, y] = cr[4]
      px[9, y] = cr[2]
    elif rel % 4 == 3:
      # Pale notch along front edge
      px[6, y] = cr[6]
      px[7, y] = cr[6]
      px[8, y] = cr[4]
      px[9, y] = cr[2]
    else:
      # Smooth boxwood grain
      px[6, y] = cr[5]
      px[7, y] = cr[4]
      px[8, y] = cr[3]
      px[9, y] = cr[2]

  # 3. Squat slotted wooden foot (y=21..30) in 3/4 top-down perspective
  # Top plane of the foot (y=21..25) is clearly visible around the stick
  foot_rows = {
      # y=21: Back top edge of wooden foot behind the stick
      21: (
          3,
          [
              w[0],
              w[0],
              cr[0],
              px[6, 21],
              px[7, 21],
              px[8, 21],
              px[9, 21],
              cr[0],
              w[0],
              w[0],
          ],
      ),
      # y=22: Lit top plane wings flanking the boxwood stick
      22: (
          2,
          [
              w[0],
              w[5],
              w[6],
              cr[0],
              px[6, 22],
              px[7, 22],
              px[8, 22],
              px[9, 22],
              cr[0],
              w[5],
              w[4],
              w[0],
          ],
      ),
      # y=23: Slotted channel gripping the base of the stick (w[0]/w[1] slot gap)
      23: (
          2,
          [
              w[0],
              w[6],
              w[5],
              w[0],
              px[6, 23],
              px[7, 23],
              px[8, 23],
              px[9, 23],
              w[0],
              w[5],
              w[4],
              w[0],
          ],
      ),
      # y=24: Front half of top plane with center slot cut through the front lip
      24: (
          2,
          [
              w[0],
              w[5],
              w[6],
              w[5],
              w[0],
              w[1],
              w[1],
              w[0],
              w[5],
              w[4],
              w[3],
              w[0],
          ],
      ),
      # y=25: Front bevel edge of the squat slotted block (slot visible in center)
      25: (
          2,
          [
              w[0],
              w[6],
              w[6],
              w[5],
              w[0],
              w[1],
              w[1],
              w[0],
              w[5],
              w[4],
              w[3],
              w[0],
          ],
      ),
      # y=26: Upper front vertical face of the squat foot (slot jaw & wood grain)
      26: (
          2,
          [
              w[0],
              w[4],
              w[5],
              w[4],
              w[0],
              w[2],
              w[2],
              w[0],
              w[4],
              w[3],
              w[2],
              w[0],
          ],
      ),
      # y=27: Mid front face with brass/wood dowel pins holding the slot tenon
      27: (
          2,
          [
              w[0],
              w[4],
              w[5],
              o[4],
              w[4],
              w[3],
              w[3],
              w[3],
              o[3],
              w[2],
              w[1],
              w[0],
          ],
      ),
      # y=28: Lower front face flaring slightly into base molding
      28: (
          1,
          [
              w[0],
              w[4],
              w[5],
              w[4],
              w[4],
              w[3],
              w[3],
              w[3],
              w[2],
              w[2],
              w[2],
              w[1],
              w[1],
              w[0],
          ],
      ),
      # y=29: Heavy bottom plinth face of the foot
      29: (
          1,
          [
              w[0],
              w[3],
              w[4],
              w[3],
              w[3],
              w[2],
              w[2],
              w[2],
              w[2],
              w[1],
              w[1],
              w[1],
              w[1],
              w[0],
          ],
      ),
      # y=30: Foot bottom outline + right-side contact shadow
      30: (
          1,
          [
              sh,
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              w[0],
              sh,
              sh,
          ],
      ),
      # y=31: Ground contact shadow
      31: (2, [sh, sh, sh, sh, sh, sh, sh, sh, sh, sh, sh, sh, sh]),
  }

  for y, (start_x, row) in foot_rows.items():
    for idx, col in enumerate(row):
      px[start_x + idx, y] = col

  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  pottery = make_pottery_nest()
  validate_and_save(pottery, os.path.join(out_dir, "fa-pottery-nest.png"))

  yardstick = make_market_yardstick()
  validate_and_save(yardstick, os.path.join(out_dir, "fa-market-yardstick.png"))


if __name__ == "__main__":
  main()