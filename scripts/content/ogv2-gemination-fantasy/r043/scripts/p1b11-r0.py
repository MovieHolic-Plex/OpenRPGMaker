import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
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
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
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


def hex_to_rgba(hex_str):
  h = hex_str.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades
}


def put_px(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def stamp(img, ox, oy, rows, cmap):
  expected_w = len(rows[0].split())
  for dy, row in enumerate(rows):
    tokens = row.split()
    if len(tokens) != expected_w:
      raise ValueError(f"Row {dy} token count mismatch: {len(tokens)}")
    for dx, tok in enumerate(tokens):
      if tok != ".":
        put_px(img, ox + dx, oy + dy, cmap[tok])


def validate_image(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size must be {expected_size}, got {img.size}"
    )
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})"
        )


def draw_sweet_potato_vine():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  s0, s1, s2, s3 = PAL["soil"][0], PAL["soil"][1], PAL["soil"][2], PAL["soil"][3]
  f0 = PAL["foliage"][0]
  m0, m1, m2, m3, m4 = (
      PAL["moss"][0],
      PAL["moss"][1],
      PAL["moss"][2],
      PAL["moss"][3],
      PAL["moss"][4],
  )

  # Soft opaque contact shadow under trailing vine leaves and front tubers
  draw.polygon([(8, 12), (26, 9), (27, 15), (17, 19), (7, 17)], fill=f0)
  draw.polygon([(4, 24), (13, 23), (12, 26), (3, 25)], fill=s0)
  draw.polygon([(19, 23), (28, 23), (29, 25), (20, 26)], fill=s0)
  draw.rectangle([9, 27, 22, 29], fill=s0)
  draw.rectangle([11, 29, 20, 30], fill=s1)
  for px_x, px_y, col in [
      (4, 26, s1),
      (5, 26, s0),
      (6, 26, s2),
      (25, 26, s0),
      (26, 26, s1),
      (27, 26, s2),
      (9, 29, s1),
      (10, 29, s0),
      (21, 29, s0),
      (22, 29, s1),
  ]:
    put_px(img, px_x, px_y, col)

  # Trailing vine stems connecting heart-shaped leaves back to lifted root crown
  vine_pixels = [
      # Far-right curly vine tendril
      (27, 1, m0),
      (28, 1, m0),
      (29, 2, m0),
      (28, 2, m3),
      (27, 2, m2),
      (29, 3, m1),
      (28, 3, m0),
      # Main trailing runner from crown (15,17) up-right to (22,6)
      (15, 16, m0),
      (16, 16, m2),
      (17, 16, m1),
      (16, 15, m3),
      (17, 15, m2),
      (18, 15, m0),
      (17, 14, m4),
      (18, 14, m2),
      (19, 13, m3),
      (20, 12, m3),
      (21, 11, m2),
      (22, 7, m2),
      (21, 6, m3),
      (22, 6, m4),
      # Center stem up to top heart leaf
      (15, 9, m3),
      (15, 8, m4),
      (14, 8, m1),
      # Left vine branch out to left heart leaf
      (13, 16, m1),
      (12, 15, m2),
      (11, 14, m3),
      (10, 9, m2),
      (9, 8, m4),
      (10, 8, m3),
  ]
  for vx, vy, vc in vine_pixels:
    put_px(img, vx, vy, vc)

  leaf_map = {
      "O": PAL["foliage"][0],
      "1": PAL["foliage"][1],
      "2": PAL["foliage"][2],
      "3": PAL["foliage"][3],
      "4": PAL["foliage"][4],
      "5": PAL["foliage"][5],
      "6": PAL["foliage"][6],
  }

  leaf_right = [
      ". O O O . . . . .",
      "O 5 6 4 O O . . .",
      "O 5 4 4 4 3 O . .",
      ". O 4 4 3 3 2 O .",
      ". . O 5 5 4 3 2 O",
      ". O 3 3 3 2 2 O .",
      "O 3 3 2 2 1 O . .",
      "O 2 1 1 O O . . .",
      ". O O O . . . . .",
  ]
  leaf_up = [
      ". . . . O . . . .",
      ". . . O 5 O . . .",
      ". . O 5 6 4 O . .",
      ". O 5 5 5 4 3 O .",
      "O 5 4 4 5 3 3 2 O",
      "O 4 4 3 5 3 2 1 O",
      "O 4 3 O . O 2 1 O",
      ". O O . . . O O .",
  ]
  leaf_left = [
      ". . . . . O O O .",
      ". . . O O 5 6 5 O",
      ". . O 5 5 4 4 4 O",
      ". O 5 4 4 4 3 O .",
      "O 4 4 5 5 5 O . .",
      ". O 3 3 3 3 2 O .",
      ". . O 2 3 2 2 1 O",
      ". . . O O 2 1 1 O",
      ". . . . . O O O .",
  ]
  leaf_down = [
      ". O O O . O O O .",
      "O 5 6 4 O 4 3 2 O",
      "O 5 4 4 5 3 3 2 O",
      "O 4 4 3 5 3 2 1 O",
      ". O 4 3 5 2 1 O .",
      ". . O 3 4 2 O . .",
      ". . . O 1 O . . .",
      ". . . . O . . . .",
  ]

  # Stamp 5 distinct heart-shaped leaves back-to-front along the trailing vine
  stamp(img, 21, 2, leaf_right, leaf_map)
  stamp(img, 11, 1, leaf_up, leaf_map)
  stamp(img, 2, 4, leaf_left, leaf_map)
  stamp(img, 17, 8, leaf_down, leaf_map)
  stamp(img, 7, 9, leaf_down, leaf_map)

  # Freshly lifted root crown stems & clinging garden soil clods behind tubers
  crown_pixels = [
      (13, 16, s1),
      (14, 16, m2),
      (15, 16, m3),
      (16, 16, PAL["pink"][1]),
      (17, 16, s0),
      (13, 17, PAL["pink"][1]),
      (14, 17, PAL["pink"][2]),
      (15, 17, s2),
      (16, 17, PAL["pink"][1]),
      (17, 17, s1),
      (13, 18, s0),
      (14, 18, s3),
      (15, 18, s1),
      (16, 18, PAL["rooftile"][1]),
      (17, 18, s0),
      (14, 19, s1),
      (15, 19, PAL["pink"][1]),
      (16, 19, s2),
  ]
  for cx, cy, cc in crown_pixels:
    put_px(img, cx, cy, cc)

  tuber_map = {
      "P": PAL["pink"][0],
      "M": PAL["rooftile"][1],
      "1": PAL["pink"][1],
      "2": PAL["pink"][2],
      "3": PAL["pink"][3],
      "4": PAL["pink"][4],
      "r": PAL["cedar"][4],
      "c": PAL["cedar"][2],
  }

  tuber_left = [
      ". . . . . . P P P P P . .",
      ". . . . P P 3 4 4 3 2 P P",
      ". . . P 3 4 4 3 3 2 2 2 P",
      ". . P 3 3 3 2 2 M 3 2 1 P",
      ". . P 2 2 2 2 1 1 1 1 M P",
      ". P 2 2 1 1 1 1 M M M P .",
      "P r 1 1 1 M M M M P P . .",
      "c P P M M M P P P . . . .",
      ". . . P P P . . . . . . .",
  ]
  tuber_right = [
      ". . P P P P P . . . . . .",
      "P P 3 3 4 3 2 P P . . . .",
      "P 2 3 4 3 3 2 2 2 P . . .",
      "P 2 2 3 2 2 M 3 2 1 P . .",
      "P 1 1 2 2 1 1 1 1 1 P . .",
      ". P 1 1 1 1 M M 1 1 M P .",
      ". . P P M M M M M 1 r P .",
      ". . . . P P P M M M P P c",
      ". . . . . . . P P P . . .",
  ]
  tuber_center = [
      ". . . . P P P P P P P P . . . .",
      ". . P P 3 4 4 4 3 3 3 2 P P . .",
      ". P 3 4 4 4 3 3 3 2 2 2 2 1 P .",
      "P r 3 3 3 2 M 3 2 2 2 1 1 1 2 P",
      "c P 2 2 2 2 2 2 1 1 M 2 1 1 M P",
      ". P 1 1 2 1 1 1 1 M M M 1 M P .",
      ". . P 1 1 1 M M M M M M M P . .",
      ". . . P P M M M M M M P P . . .",
      ". . . . . P P P P P P . . . . .",
  ]

  # Three stout purple tubers heaped at the front
  stamp(img, 2, 16, tuber_left, tuber_map)
  stamp(img, 17, 16, tuber_right, tuber_map)
  stamp(img, 8, 20, tuber_center, tuber_map)

  # Small clinging soil specks on freshly lifted tubers
  for sx, sy, scol in [
      (11, 19, s2),
      (12, 19, s1),
      (19, 19, s1),
      (15, 26, s1),
      (16, 26, s2),
  ]:
    put_px(img, sx, sy, scol)

  return img


def draw_spilled_tulip_basket():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  s0, s1 = PAL["soil"][0], PAL["soil"][1]
  st0 = PAL["straw"][0]

  # Grounded opaque contact shadow beneath overturned basket and 4 bulbs
  draw.rectangle([4, 13, 13, 14], fill=st0)
  draw.rectangle([8, 13, 22, 14], fill=s0)
  draw.rectangle([24, 12, 29, 13], fill=s0)
  for px_x, px_y, col in [
      (5, 14, s0),
      (10, 14, s1),
      (14, 14, s1),
      (17, 14, s1),
      (21, 14, s1),
      (25, 13, s1),
      (28, 13, s1),
      (15, 8, s0),
      (19, 8, s0),
  ]:
    put_px(img, px_x, px_y, col)

  basket_map = {
      "O": PAL["straw"][0],
      "1": PAL["straw"][1],
      "2": PAL["straw"][2],
      "3": PAL["straw"][3],
      "4": PAL["straw"][4],
      "5": PAL["straw"][5],
      "K": PAL["darkwood"][0],
      "D": PAL["darkwood"][1],
      "R": PAL["wood"][1],
  }

  basket_rows = [
      ". . . . O O O O O O O O . . . .",
      ". . . O 4 5 4 5 4 3 4 3 O . . .",
      ". . O 5 3 4 3 4 3 2 3 2 1 O . .",
      ". . O 4 5 O O O O O O 3 2 1 O .",
      ". O O 3 O 5 4 5 4 3 4 O O 2 O O",
      "O 4 O O 5 O K K K K O 3 2 O 3 O",
      "O 5 O 4 3 K K K D K D O 2 O 2 O",
      "O 3 O 5 K K D R D R D D 3 O O .",
      ". O O 3 K D D D R D R D 2 O . .",
      ". . O 4 K D R D D D D 2 1 O . .",
      ". . O 2 O D D D D D 1 2 O . . .",
      ". . . O 2 3 2 1 2 1 2 O . . . .",
      ". . . . O O O O O O O . . . . .",
  ]
  stamp(img, 1, 1, basket_rows, basket_map)

  bulb_map = {
      "O": PAL["orange"][0],
      "1": PAL["orange"][1],
      "2": PAL["orange"][2],
      "3": PAL["orange"][3],
      "4": PAL["orange"][4],
      "5": PAL["orange"][5],
  }

  # Four large copper-colored tulip bulbs in pointed teardrop shapes
  bulb_1 = [
      ". . . . . . O O",
      ". . O O O O 5 O",
      ". O 4 4 3 3 4 O",
      "O 4 5 4 3 2 2 O",
      "O 3 3 2 2 1 O .",
      "O 2 2 1 1 O . .",
      ". O O O O . . .",
  ]
  bulb_4 = [
      ". . . . . O . .",
      ". . . . O 5 O .",
      ". . . O 4 3 O .",
      ". . O 4 4 3 2 O",
      ". O 4 5 3 3 2 O",
      "O 3 4 3 2 2 1 O",
      "O 3 2 2 2 1 1 O",
      ". O 2 1 1 1 O .",
      ". . O O O O . .",
  ]
  bulb_2 = [
      ". . . O O O O .",
      ". . O 4 4 3 2 O",
      ". O 4 5 3 3 2 O",
      "O 5 3 3 2 2 1 O",
      ". O O 2 1 1 1 O",
      ". . . O O O O .",
  ]
  bulb_3 = [
      ". O O O O O . . .",
      "O 4 5 4 3 3 O . .",
      "O 4 4 3 3 2 4 O .",
      "O 3 3 2 2 1 5 5 O",
      "O 2 1 1 1 O O O .",
      ". O O O O . . . .",
  ]

  stamp(img, 14, 2, bulb_1, bulb_map)
  stamp(img, 23, 4, bulb_4, bulb_map)
  stamp(img, 7, 8, bulb_2, bulb_map)
  stamp(img, 15, 8, bulb_3, bulb_map)

  return img


def draw_rain_chain_bowl():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

  bowl_map = {
      "s": PAL["soil"][0],
      "d": PAL["soil"][1],
      "e": PAL["soil"][2],
      "f": PAL["soil"][3],
      "g": PAL["soil"][4],
      "O": PAL["maple"][0],
      "1": PAL["maple"][1],
      "2": PAL["maple"][2],
      "3": PAL["maple"][3],
      "4": PAL["maple"][4],
      "5": PAL["maple"][5],
      "6": PAL["brick"][6],
      "w": PAL["glass"][1],
      "x": PAL["glass"][2],
      "y": PAL["glass"][3],
      "z": PAL["glass"][4],
      "A": PAL["glass"][5],
      "B": PAL["glass"][6],
  }

  # Shallow rhubarb-red terracotta 6-petaled bowl on soil with front pouring notch
  bowl_rows = [
      ". . . . . . . . . . . . . . O O O O . . . . . . . . . . . . . .",
      ". . . . . O O O . . . . O O 5 6 5 4 O O . . . . O O O . . . . .",
      ". . . . O 5 6 5 O O . O 5 5 4 4 4 4 3 3 O . O O 4 4 3 O . . . .",
      ". . . . O 5 5 4 4 4 O 4 4 2 2 2 2 3 3 4 3 O 4 4 4 3 2 O . . . .",
      ". . . . . O 5 4 3 2 2 2 w w x x x y y 3 3 3 3 4 3 2 O . . . . .",
      ". . . . . . O 4 3 2 w w x y A B A y z y 3 3 4 3 2 O . . . . . .",
      ". . . . O O 5 4 3 w x y z y y y y z A z y 3 4 4 3 2 O O . . . .",
      ". . . O 5 6 5 4 x x y y y z A z z B z y y x 3 4 3 2 2 1 O . . .",
      ". . s O 4 5 4 3 3 y y z z y y z A y y z y 3 3 3 3 2 1 1 O s . .",
      ". s e O 3 3 2 2 4 4 3 4 5 5 1 z A 5 4 4 3 2 3 2 2 1 1 1 O d s .",
      ". s g O 2 2 1 1 2 2 1 4 5 4 1 A B 5 4 3 2 1 1 1 1 1 1 1 O e s .",
      ". s e f O O 1 1 1 1 1 3 3 2 1 y A 4 2 2 1 1 1 1 1 1 O O d e s .",
      ". s d e f d O O O O 1 O 3 2 2 2 3 2 2 1 O 1 O O O O s d e d s .",
      ". . s d e f e d s s s s O 2 1 1 1 1 1 O s s s s d e e d d s . .",
      ". . . s s d e g f e d s s O O O O O O s s d e f e d s s s . . .",
      ". . . . . . s s s s d d s s s y z s s s d d s s s s . . . . . .",
  ]
  stamp(img, 0, 0, bowl_rows, bowl_map)

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-heaped-sweet-potato-vine", (32, 32), draw_sweet_potato_vine()),
      ("fa-spilled-tulip-basket", (32, 16), draw_spilled_tulip_basket()),
      ("fa-rhubarb-red-rain-chain-bowl", (32, 16), draw_rain_chain_bowl()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_image(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()