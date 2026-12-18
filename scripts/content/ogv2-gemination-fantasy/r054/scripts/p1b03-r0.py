import math
import os
from pathlib import Path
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def hline(
    img: Image.Image,
    x1: int,
    x2: int,
    y: int,
    color: tuple[int, int, int, int],
):
  if x1 > x2:
    x1, x2 = x2, x1
  for x in range(x1, x2 + 1):
    put(img, x, y, color)


def vline(
    img: Image.Image,
    x: int,
    y1: int,
    y2: int,
    color: tuple[int, int, int, int],
):
  if y1 > y2:
    y1, y2 = y2, y1
  for y in range(y1, y2 + 1):
    put(img, x, y, color)


def fill_rect(
    img: Image.Image,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    color: tuple[int, int, int, int],
):
  for y in range(y1, y2 + 1):
    hline(img, x1, x2, y, color)


def draw_oval_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    outer_col: tuple[int, int, int, int],
    inner_col: tuple[int, int, int, int],
):
  for y in range(int(cy - ry - 1), int(cy + ry + 2)):
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
      d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
      if d <= 0.55:
        put(img, x, y, inner_col)
      elif d <= 1.0:
        put(img, x, y, outer_col)


def draw_scarf_stand() -> Image.Image:
  """fa-desert-dune-scarf-stand: 32x48 px.

  A long indigo headscarf loops around a forked acacia stand, with a heavy fold
  across the top and two wide tails nearly reaching the splayed feet.
  """
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)
  wood = PAL["wood"]
  navy = PAL["navy"]
  cream = PAL["cream"]
  blue = PAL["blue"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft opaque contact shadows under splayed feet and hanging scarf tails
  draw_oval_shadow(img, 16.0, 43.0, 9.5, 2.6, pave[0], asph[0])
  draw_oval_shadow(img, 7.5, 44.5, 4.2, 1.8, pave[0], asph[0])
  draw_oval_shadow(img, 24.5, 44.5, 4.2, 1.8, pave[0], asph[0])

  # 2. Acacia stand: back stabilizing legs (3/4 perspective higher ground plane)
  # Back-left foot
  back_left_rows = [
      (37, 11, 14),
      (38, 8, 12),
      (39, 5, 10),
      (40, 4, 8),
  ]
  for y, x1, x2 in back_left_rows:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y in (37, 40):
        put(img, x, y, wood[0])
      elif y == 38:
        put(img, x, y, wood[4])
      else:
        put(img, x, y, wood[2])
  put(img, 6, 39, wood[4])
  put(img, 9, 38, wood[4])

  # Back-right foot
  back_right_rows = [
      (37, 17, 20),
      (38, 19, 23),
      (39, 21, 26),
      (40, 23, 27),
  ]
  for y, x1, x2 in back_right_rows:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y in (37, 40):
        put(img, x, y, wood[0])
      elif x == x1 + 1:
        put(img, x, y, wood[3])
      else:
        put(img, x, y, wood[1])

  # 3. Central acacia trunk and lower Y-crotch (visible between and below tails)
  for y in range(17, 39):
    put(img, 14, y, wood[0])
    put(img, 15, y, wood[4] if y > 22 else wood[2])
    put(img, 16, y, wood[3] if y > 23 else wood[1])
    put(img, 17, y, wood[0])
  # Subtle bark grain on trunk
  for gy in (25, 29, 33):
    put(img, 15, gy, wood[5])
    put(img, 16, gy + 1, wood[2])

  # Carved joinery collar where splayed feet meet trunk
  for y in range(36, 40):
    hline(img, 12, 19, y, wood[0])
  hline(img, 13, 18, 36, wood[0])
  hline(img, 13, 18, 37, wood[5])
  put(img, 17, 37, wood[3])
  put(img, 18, 37, wood[2])
  hline(img, 13, 18, 38, wood[3])
  put(img, 13, 38, wood[4])
  put(img, 18, 38, wood[1])

  # Front-left splayed acacia leg (extending forward-left to y=45)
  fl_rows = [
      (39, 11, 15),
      (40, 9, 14),
      (41, 8, 12),
      (42, 6, 11),
      (43, 5, 9),
      (44, 4, 8),
      (45, 5, 7),
  ]
  for y, x1, x2 in fl_rows:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y == 45:
        put(img, x, y, wood[0])
      elif x == x1 + 1:
        put(img, x, y, wood[6] if y <= 42 else wood[5])
      elif x == x1 + 2:
        put(img, x, y, wood[4])
      else:
        put(img, x, y, wood[2])
  put(img, 5, 44, wood[5])
  put(img, 6, 44, wood[4])
  put(img, 7, 44, wood[2])

  # Front-right splayed acacia leg (extending forward-right to y=45)
  fr_rows = [
      (39, 16, 20),
      (40, 17, 22),
      (41, 19, 23),
      (42, 20, 25),
      (43, 22, 26),
      (44, 23, 27),
      (45, 24, 26),
  ]
  for y, x1, x2 in fr_rows:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y == 45:
        put(img, x, y, wood[0])
      elif x == x1 + 1:
        put(img, x, y, wood[4])
      elif x == x1 + 2:
        put(img, x, y, wood[3])
      else:
        put(img, x, y, wood[1])
  put(img, 24, 44, wood[3])
  put(img, 25, 44, wood[2])
  put(img, 26, 44, wood[1])

  # 4. Upper forked acacia branches (Y-fork arms before scarf drapes over them)
  # Left fork arm curving from (14,19) up-left to (5,2)
  left_fork = [
      (2, 5, 8),
      (3, 4, 9),
      (4, 4, 9),
      (5, 5, 9),
      (6, 5, 10),
      (7, 6, 10),
      (8, 6, 11),
      (9, 7, 12),
      (17, 11, 15),
      (18, 12, 16),
      (19, 13, 16),
  ]
  for y, x1, x2 in left_fork:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y == 2:
        put(img, x, y, wood[0])
      elif y == 3:
        # 3/4 flat oval cut top plane of left fork horn
        put(img, x, y, wood[6] if x <= 7 else wood[5])
      elif y == 4 and x in (5, 6, 7):
        put(img, x, y, wood[0])  # front rim of cut top plane
      elif x == x1 + 1:
        put(img, x, y, wood[5])
      elif x == x1 + 2:
        put(img, x, y, wood[4])
      else:
        put(img, x, y, wood[2])

  # Right fork arm curving from (17,19) up-right to (26,2)
  right_fork = [
      (2, 23, 26),
      (3, 22, 27),
      (4, 22, 27),
      (5, 22, 26),
      (6, 21, 26),
      (7, 21, 25),
      (8, 20, 25),
      (9, 19, 24),
      (17, 16, 20),
      (18, 15, 19),
      (19, 15, 18),
  ]
  for y, x1, x2 in right_fork:
    for x in range(x1, x2 + 1):
      if x in (x1, x2) or y == 2:
        put(img, x, y, wood[0])
      elif y == 3:
        # 3/4 flat oval cut top plane of right fork horn
        put(img, x, y, wood[5] if x <= 24 else wood[4])
      elif y == 4 and x in (24, 25, 26):
        put(img, x, y, wood[0])
      elif x == x1 + 1:
        put(img, x, y, wood[4])
      elif x == x1 + 2:
        put(img, x, y, wood[3])
      else:
        put(img, x, y, wood[1])

  # 5. Two wide indigo headscarf tails hanging nearly to the splayed feet
  # Left wide tail (x: 5..14, y: 15..41, stopping just above left foot y=43..45)
  for y in range(15, 41):
    x1 = 6 if y < 24 else 5
    x2 = 14
    for x in range(x1, x2 + 1):
      if x in (x1, x2):
        put(img, x, y, navy[0])
        continue
      # Vertical pleats and folds lit from top-left
      rel = x - x1
      if rel in (1, 2):
        shade = 4 if y > 20 else 2
        if rel == 1 and 21 <= y <= 31:
          shade = 5
      elif rel == 3:
        shade = 2 if y > 19 else 1
      elif rel in (4, 5, 6):
        shade = 4 if (rel == 4 and y > 21) else 3
        if y <= 19:
          shade = 1
      elif rel == 7:
        shade = 1
      else:
        shade = 2 if y > 20 else 1
      put(img, x, y, navy[shade])

    # Woven indigo/cream desert border stripes near bottom of left tail
    if y == 37:
      for x in range(x1 + 1, x2):
        put(img, x, y, cream[4] if (x % 2 == 0) else cream[2])
    elif y == 38:
      for x in range(x1 + 1, x2):
        put(img, x, y, blue[4] if (x % 2 == 1) else navy[2])

  # rippled bottom outline + tiny fringe tassels on left tail (y=40..41)
  hline(img, 5, 14, 40, navy[0])
  put(img, 7, 40, navy[3])
  put(img, 8, 40, navy[3])
  put(img, 11, 40, navy[2])
  for fx in (6, 8, 10, 12, 13):
    put(img, fx, 41, navy[0] if fx % 2 == 1 else cream[2])

  # Right wide tail (x: 17..26, y: 15..40, stopping just above right foot y=43..45)
  for y in range(15, 40):
    x1 = 17
    x2 = 25 if y < 25 else 26
    for x in range(x1, x2 + 1):
      if x in (x1, x2):
        put(img, x, y, navy[0])
        continue
      rel = x - x1
      if rel in (1, 2):
        shade = 3 if y > 20 else 1
        if rel == 1 and 22 <= y <= 30:
          shade = 4
      elif rel == 3:
        shade = 1
      elif rel in (4, 5):
        shade = 3 if (rel == 4 and y > 21) else 2
        if y <= 19:
          shade = 1
      else:
        shade = 1
      put(img, x, y, navy[shade])

    if y == 36:
      for x in range(x1 + 1, x2):
        put(img, x, y, cream[3] if (x % 2 == 0) else cream[1])
    elif y == 37:
      for x in range(x1 + 1, x2):
        put(img, x, y, blue[3] if (x % 2 == 1) else navy[1])

  hline(img, 17, 26, 39, navy[0])
  put(img, 19, 39, navy[2])
  put(img, 20, 39, navy[2])
  put(img, 23, 39, navy[1])
  for fx in (18, 20, 22, 24, 25):
    put(img, fx, 40, navy[0] if fx % 2 == 0 else cream[1])

  # 6. Heavy looped top fold & wrapped collar across the forked stand (y: 4..18)
  # Back/top plane of thick folded headscarf bundle (3/4 top surface y: 4..12)
  top_bundle_bounds = {
      4: (10, 21),
      5: (8, 23),
      6: (4, 27),
      7: (3, 28),
      8: (3, 28),
      9: (4, 27),
      10: (4, 27),
      11: (5, 26),
      12: (5, 26),
      13: (5, 26),
      14: (6, 25),
      15: (6, 25),
      16: (7, 24),
      17: (9, 22),
      18: (11, 20),
  }
  for y, (x1, x2) in top_bundle_bounds.items():
    for x in range(x1, x2 + 1):
      # Keep upper tips of left and right acacia fork horns visible peeking out of the loop!
      if y <= 7 and 5 <= x <= 8:
        continue
      if y <= 7 and 23 <= x <= 26:
        continue

      # Outer silhouette outline of top bundle
      is_edge = (
          x in (x1, x2)
          or (y - 1 not in top_bundle_bounds)
          or (
              x < top_bundle_bounds[y - 1][0] or x > top_bundle_bounds[y - 1][1]
          )
          or (y + 1 not in top_bundle_bounds)
          or (
              x < top_bundle_bounds[y + 1][0] or x > top_bundle_bounds[y + 1][1]
          )
      )
      # Outline around where the fork horns emerge from the wrapped loop
      if y == 8 and (5 <= x <= 8 or 23 <= x <= 26):
        put(img, x, y, navy[0])
        continue
      if y <= 7 and x in (4, 9, 22, 27):
        put(img, x, y, navy[0])
        continue

      if is_edge:
        put(img, x, y, navy[0])
        continue

      # 3/4 Top plane of the heavy folded scarf (y: 5..11) vs front draped swag (y: 11..17)
      if y <= 10:
        # Layered diagonal cloth folds across the wide top plane
        wave = (x + y * 2) % 6
        if x < 19:
          shade = 5 if wave in (0, 1) else (4 if wave in (2, 3, 4) else 2)
        else:
          shade = 4 if wave == 0 else (3 if wave in (1, 2, 3) else 2)
        put(img, x, y, navy[shade])
      else:
        # Front heavy draped cowl / loop swag with deep curved folds
        sag = int(2.2 * math.sin(((x - 6) / 19.0) * math.pi))
        rel_y = y - sag
        if rel_y == 10:
          shade = 2  # crease separating top plane from front heavy fold
        elif rel_y in (11, 12):
          shade = 5 if x <= 16 else 4  # bright top lip of front heavy fold
        elif rel_y == 13:
          shade = 4 if x <= 17 else 3
        elif rel_y == 14:
          shade = 2  # mid-swag fold crease
        elif rel_y == 15:
          shade = 3 if x <= 18 else 2  # second lower roll of heavy drape
        else:
          shade = 1  # underside shadow of heavy fold
        put(img, x, y, navy[shade])

  # Extra crisp fold definition lines on the looped cuffs around the fork arms
  draw.line([(5, 9), (9, 11)], fill=navy[4])
  draw.line([(5, 10), (9, 12)], fill=navy[1])
  draw.line([(26, 9), (22, 11)], fill=navy[3])
  draw.line([(26, 10), (22, 12)], fill=navy[1])

  return img


def draw_single_sesame_ring(
    img: Image.Image,
    cx: float,
    cy: float,
    rx_out: float,
    ry_out: float,
    cx_in: float,
    cy_in: float,
    rx_in: float,
    ry_in: float,
    rng: random.Random,
):
  """Draws one thick upright baked sesame bread ring with 3D crust shading and clear open center."""
  bread = PAL["floorwood"]
  cream = PAL["cream"]

  mask = [[False] * img.width for _ in range(img.height)]
  in_hole = [[False] * img.width for _ in range(img.height)]

  for y in range(img.height):
    for x in range(img.width):
      d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
      d_in = ((x - cx_in) / rx_in) ** 2 + ((y - cy_in) / ry_in) ** 2
      if d_in < 1.0:
        in_hole[y][x] = True
      elif d_out <= 1.0:
        mask[y][x] = True

  # Cast a 1px overlap shadow on any previously drawn bread ring right behind the left/bottom edge
  for y in range(img.height):
    for x in range(img.width):
      if mask[y][x]:
        for sx, sy in ((x - 1, y), (x + 1, y)):
          if 0 <= sx < img.width and not mask[sy][sx] and not in_hole[sy][sx]:
            prev = img.getpixel((sx, sy))
            if prev in bread and prev != bread[0]:
              put(img, sx, sy, bread[1])

  dough_interior = []
  for y in range(img.height):
    for x in range(img.width):
      if not mask[y][x]:
        continue
      is_outline = False
      touches_hole = False
      for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if not (0 <= nx < img.width and 0 <= ny < img.height):
          is_outline = True
        elif not mask[ny][nx]:
          is_outline = True
          if in_hole[ny][nx]:
            touches_hole = True

      if is_outline:
        put(img, x, y, bread[0])
      else:
        # Normal-like 3D torus lighting from top-left + 3D side rim thickness on right
        nx_val = (x - cx) / rx_out
        ny_val = (y - cy) / ry_out
        # Check distance to hole for torus curvature
        hd = math.sqrt(((x - cx_in) / rx_in) ** 2 + ((y - cy_in) / ry_in) ** 2)

        if nx_val > 0.58:
          # Right-hand 3D side thickness of upright plate-like ring
          col = bread[1] if ny_val > 0.0 else bread[2]
        elif hd < 1.45:
          # Inner bevel around the hole: shaded on bottom-right, lit on bottom-right inner wall?
          # Light from top-left hits the bottom-right inner curve of the torus!
          if (x > cx_in and y >= cy_in - 1) or y > cy_in + 1:
            col = bread[4]
          else:
            col = bread[2]
        else:
          light = -0.65 * nx_val - 0.75 * ny_val
          if light > 0.42:
            col = bread[5]
          elif light > 0.08:
            col = bread[4]
          elif light > -0.28:
            col = bread[3]
          elif light > -0.58:
            col = bread[2]
          else:
            col = bread[1]
        put(img, x, y, col)
        if not touches_hole and y < cy + 4:
          dough_interior.append((x, y, col))

  # Sprinkle crisp sesame seeds across the upper/front baked crust
  rng.shuffle(dough_interior)
  placed = []
  for sx, sy, base_col in dough_interior:
    if any(abs(sx - px) + abs(sy - py) < 2 for px, py in placed):
      continue
    seed_col = cream[5] if base_col in (bread[4], bread[5]) else cream[3]
    put(img, sx, sy, seed_col)
    placed.append((sx, sy))
    if len(placed) >= 8:
      break


def draw_sesame_ring_basket() -> Image.Image:
  """fa-desert-sesame-ring-basket: 32x32 px.

  A shallow palm basket holds three thick sesame bread rings upright like
  plates, with their open centers visible above the low front rim.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  rng = random.Random(4207)
  straw = PAL["straw"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft opaque contact shadow under shallow palm basket
  draw_oval_shadow(img, 15.5, 28.0, 11.5, 2.4, pave[0], asph[0])

  # 2. Shallow palm basket: back rim & shaded woven interior (y: 12..21, x: 2..29)
  cx_b, cy_b = 15.5, 16.8
  rx_b, ry_b = 13.5, 4.6
  for y in range(12, 22):
    for x in range(2, 30):
      d = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
      if d <= 1.0:
        if d >= 0.76 and y <= 17:
          # Back braided palm rim outline & lit top edge
          if y == 12 or d >= 0.90:
            put(img, x, y, straw[0])
          else:
            put(img, x, y, straw[4] if x < 16 else straw[2])
        else:
          # Shaded basket interior visible behind and through lower ring holes
          weave = (x + y) % 3 == 0
          put(img, x, y, straw[2] if weave else straw[1])

  # 3. Three thick upright sesame bread rings with unobstructed open centers above front rim
  # Ring 1 (center-back, nestled slightly higher): open hole at x: 14..17, y: 7..12
  draw_single_sesame_ring(img, 15.5, 10.2, 5.8, 7.6, 15.5, 9.6, 2.15, 3.1, rng)
  # Ring 2 (front-left, upright angled plate): open hole at x: 7..9, y: 10..14
  draw_single_sesame_ring(img, 8.0, 12.5, 5.2, 7.5, 8.0, 12.0, 1.85, 2.85, rng)
  # Ring 3 (front-right, upright angled plate): open hole at x: 22..24, y: 10..14
  draw_single_sesame_ring(
      img, 23.0, 12.5, 5.2, 7.5, 23.0, 12.0, 1.85, 2.85, rng
  )

  # 4. Shallow palm basket: low front rim & shallow woven front bowl (y: 17..28)
  def front_rim_y(x: int) -> int:
    # Low front rim curving from y=17 at sides (x=2,29) down to y=20 across center (x=10..21)
    norm = abs(x - 15.5) / 13.5
    return int(round(20.3 - 3.2 * (norm**2)))

  def bottom_bowl_y(x: int) -> int:
    # Shallow curved bowl bottom reaching y=28 at center (x=10..21)
    norm = abs(x - 15.5) / 13.5
    if norm > 1.0:
      return 16
    return int(round(28.4 - 9.5 * (norm**2.2)))

  for x in range(2, 30):
    ry_top = front_rim_y(x)
    by_bot = bottom_bowl_y(x)
    if by_bot < ry_top:
      continue

    # Top inner outline of low front rim (tucking bread bottoms neatly inside basket)
    put(img, x, ry_top, straw[0])

    # Thick braided palm coil rim (2 px tall)
    if ry_top + 1 <= by_bot:
      if x in (2, 29):
        put(img, x, ry_top + 1, straw[0])
      else:
        braid_hi = (x % 2) == 0
        if x < 14:
          col = straw[5] if braid_hi else straw[4]
        elif x < 22:
          col = straw[4] if braid_hi else straw[3]
        else:
          col = straw[3] if braid_hi else straw[2]
        put(img, x, ry_top + 1, col)

    if ry_top + 2 <= by_bot:
      if x in (2, 29):
        put(img, x, ry_top + 2, straw[0])
      else:
        # Rim underside crease
        put(img, x, ry_top + 2, straw[2] if x < 16 else straw[1])

    # Shallow woven palm wall below the rim
    for y in range(ry_top + 3, by_bot + 1):
      is_bottom_edge = (
          (y == by_bot)
          or (x == 2)
          or (x == 29)
          or (y > bottom_bowl_y(x - 1))
          or (y > bottom_bowl_y(x + 1))
      )
      if is_bottom_edge:
        put(img, x, y, straw[0])
      else:
        # Diagonal/checker woven palm frond strips shaded from top-left to bottom-right
        brick = ((x // 2) + y) % 2 == 0
        if y >= by_bot - 1:
          col = straw[2] if (x < 15 and brick) else straw[1]
        elif x < 12:
          col = straw[4] if brick else straw[3]
        elif x < 20:
          col = straw[3] if brick else straw[2]
        else:
          col = straw[2] if brick else straw[1]
        put(img, x, y, col)

  # Small braided palm side ear-handles at x=1..2 and x=29..30
  for hy, hc in ((17, straw[0]), (18, straw[5]), (19, straw[3]), (20, straw[0])):
    put(img, 1, hy, straw[0] if hy in (17, 20) else hc)
  put(img, 0, 18, straw[0])
  put(img, 0, 19, straw[0])

  for hy, hc in ((17, straw[0]), (18, straw[3]), (19, straw[1]), (20, straw[0])):
    put(img, 30, hy, straw[0] if hy in (17, 20) else hc)
  put(img, 31, 18, straw[0])
  put(img, 31, 19, straw[0])

  return img


def draw_blue_tile_stool() -> Image.Image:
  """fa-desert-blue-tile-stool: 32x32 px.

  A glazed turquoise garden stool has a flat octagonal seat, a pinched waist and
  a broad diamond cut through the cream front panel.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  teal = PAL["teal"]
  glass = PAL["glass"]
  cream = PAL["cream"]
  ink = PAL["ink"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft opaque contact shadow shifted slightly down-right
  draw_oval_shadow(img, 15.8, 28.0, 10.5, 2.5, pave[0], asph[0])

  # 2. Pinched-waist hourglass body & flared octagonal base (y: 12..28, centered at cx=15)
  body_spans = {
      12: (5, 25),
      13: (6, 24),
      14: (6, 24),
      15: (6, 24),
      16: (7, 23),
      17: (7, 23),
      18: (8, 22),  # pinched waist
      19: (8, 22),  # deepest pinched waist
      20: (8, 22),  # deepest pinched waist
      21: (7, 23),
      22: (7, 23),
      23: (6, 24),
      24: (5, 25),  # flared lower drum
      25: (5, 25),  # flared turquoise base molding
      26: (6, 24),  # octagonal base chamfer
      27: (8, 22),  # octagonal base chamfer
      28: (10, 20),  # octagonal base front horizontal edge
  }

  # Cream front panel bounds inside the glazed turquoise side frame (y: 15..24)
  cream_spans = {
      15: (9, 21),
      16: (9, 21),
      17: (9, 21),
      18: (10, 20),
      19: (10, 20),
      20: (10, 20),
      21: (9, 21),
      22: (9, 21),
      23: (9, 21),
      24: (9, 21),
  }

  for y, (x1, x2) in body_spans.items():
    for x in range(x1, x2 + 1):
      is_outer = (
          x in (x1, x2)
          or (y == 28)
          or (y + 1 in body_spans and (x < body_spans[y + 1][0] or x > body_spans[y + 1][1]))
          or (y - 1 in body_spans and (x < body_spans[y - 1][0] or x > body_spans[y - 1][1]))
      )
      if is_outer:
        put(img, x, y, teal[0])
        continue

      # Check if pixel is inside the cream front panel
      if y in cream_spans and cream_spans[y][0] <= x <= cream_spans[y][1]:
        cx1, cx2 = cream_spans[y]
        # Broad diamond cut-out centered at (15, 20): |x - 15| + |y - 20| <= 4
        md = abs(x - 15) + abs(y - 20)
        if md == 4:
          # Dark outline of the cream ceramic diamond cut-out
          put(img, x, y, cream[0])
        elif md <= 3:
          # Inside the broad diamond cut-out: 1px bottom-right ceramic wall thickness + dark hollow interior
          if (x - 15) + (y - 20) == 3 and x >= 15 and y >= 19:
            put(img, x, y, cream[2] if y < 22 else cream[1])
          else:
            put(img, x, y, ink[0] if (x + y <= 34) else teal[0])
        else:
          # Cream front panel surface shading & crisp seam against turquoise frame
          if x == cx1 or y == 15:
            put(img, x, y, cream[2] if y == 15 else cream[3])
          elif x == cx2 or y == 24:
            put(img, x, y, cream[1])
          else:
            # Smooth 3/4 pinched curvature lighting on cream ceramic
            if y <= 17 and x <= 14:
              col = cream[6] if (x <= 12 and y == 16) else cream[5]
            elif x <= 15 and y <= 21:
              col = cream[4]
            elif x <= 18 and y <= 22:
              col = cream[3]
            else:
              col = cream[2]
            put(img, x, y, col)
      else:
        # Glazed turquoise body frame & flared octagonal base molding
        if y == 25:
          # Raised glazed base ring catch-light
          if x <= 11:
            col = teal[5] if x in (7, 8) else teal[4]
          elif x <= 19:
            col = teal[3]
          else:
            col = teal[2]
        elif y >= 26:
          # Lower octagonal base facets
          if x < 10:
            col = teal[3]
          elif x <= 20:
            col = teal[2]
          else:
            col = teal[1]
        else:
          # Left & right pinched hourglass turquoise side columns
          if x < 11:
            col = teal[4] if (x == x1 + 1 and 16 <= y <= 23) else teal[3]
            if y <= 15:
              col = teal[2]  # cast shadow under seat overhang
          else:
            col = teal[1] if x >= x2 - 1 else teal[2]
        put(img, x, y, col)

  # 3. Flat Octagonal Seat Top Plane (y: 2..12, ~40% of stool height) & Overhanging Lip (y: 9..14)
  top_oct = {
      2: (10, 20),
      3: (8, 22),
      4: (7, 23),
      5: (5, 25),
      6: (4, 26),
      7: (4, 26),
      8: (4, 26),
      9: (5, 25),
      10: (7, 23),
      11: (8, 22),
      12: (10, 20),
  }

  # Draw 2-px thick overhanging octagonal seat rim below the front three facets (y=8..12)
  front_contour = {}
  for y in range(8, 13):
    x1, x2 = top_oct[y]
    for x in range(x1, x2 + 1):
      front_contour[x] = max(front_contour.get(x, 0), y)

  for x, fy in front_contour.items():
    # Vertical thickness of octagonal seat lip: fy+1 (glazed facet) and fy+2 (dark bottom lip outline)
    if x in (4, 26):
      put(img, x, fy + 1, teal[0])
      put(img, x, fy + 2, teal[0])
    else:
      if x < 10:
        # Front-left chamfer facet (facing light)
        lip_col = teal[4] if x > 5 else teal[3]
      elif x <= 20:
        # Front center horizontal facet
        lip_col = teal[3] if x <= 16 else teal[2]
      else:
        # Front-right chamfer facet (shaded)
        lip_col = teal[1]
      put(img, x, fy + 1, lip_col)
      put(img, x, fy + 2, teal[0])
      # Cast shadow pixel immediately below front seat overhang onto top of body
      if fy + 3 == 15 and 9 <= x <= 21:
        put(img, x, 15, cream[1] if 10 <= x <= 20 else teal[1])

  # Draw flat octagonal glazed turquoise top plane (y: 2..12)
  for y, (x1, x2) in top_oct.items():
    for x in range(x1, x2 + 1):
      is_back_or_side_outline = (
          (y == 2)
          or (x in (x1, x2) and y <= 8)
          or (y < 8 and (x < top_oct[y - 1][0] or x > top_oct[y - 1][1]))
      )
      is_front_bevel = (y == front_contour.get(x, -1)) and (4 < x < 26)

      if is_back_or_side_outline:
        put(img, x, y, teal[0])
      elif is_front_bevel:
        # Crisp bright glazed ceramic bevel catch-light separating flat top plane from vertical rim
        if x < 10:
          put(img, x, y, teal[5])
        elif x <= 19:
          put(img, x, y, teal[4])
        else:
          put(img, x, y, teal[3])
      else:
        # Flat glazed tile top plane shading + inset octagonal tile pattern
        diag = x + y * 1.4
        if diag < 16.5:
          col = teal[4]
        elif diag < 26.5:
          col = teal[3]
        else:
          col = teal[2]

        # Subtle glazed tile inset border & specular ceramic highlights
        if (y == 4 and 10 <= x <= 20) or (y == 10 and 10 <= x <= 20):
          col = teal[2] if y == 4 else teal[4]
        elif x in (7, 23) and 5 <= y <= 9:
          col = teal[2] if x == 7 else teal[3]

        put(img, x, y, col)

  # High-gloss turquoise ceramic glaze highlights & central tile motif on flat seat
  for gx, gy in ((9, 4), (10, 4), (8, 5), (9, 5), (7, 6)):
    put(img, gx, gy, teal[5])
  put(img, 9, 4, glass[6])
  put(img, 8, 5, glass[6])

  # Delicate inlaid cream/teal tile star rosette in center of octagonal seat (cx=15, cy=7)
  put(img, 15, 7, cream[5])
  for rx, ry in ((14, 7), (16, 7), (15, 6), (15, 8)):
    put(img, rx, ry, teal[5] if rx + ry <= 22 else teal[2])

  return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
        )


def main():
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-desert-dune-scarf-stand", (32, 48), draw_scarf_stand()),
      ("fa-desert-sesame-ring-basket", (32, 32), draw_sesame_ring_basket()),
      ("fa-desert-blue-tile-stool", (32, 32), draw_blue_tile_stool()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, sprite_id, expected_size)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()