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
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2]) for cols in PAL.values() for rgba in cols
}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def hline(
    img: Image.Image,
    x0: int,
    x1: int,
    y: int,
    color: tuple[int, int, int, int],
):
  for x in range(x0, x1 + 1):
    put(img, x, y, color)


def draw_knit_cable_bolster() -> Image.Image:
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  red = PAL["red"]
  maple = PAL["maple"]
  cream = PAL["cream"]
  yellow = PAL["yellow"]
  ink = PAL["ink"]
  pave = PAL["pavement"]

  # 1. Soft opaque contact shadow on the floor
  draw.line([(8, 14), (23, 14)], fill=ink[0])
  put(img, 6, 14, pave[0])
  put(img, 7, 14, pave[0])
  put(img, 24, 14, pave[0])
  put(img, 25, 14, pave[0])
  hline(img, 2, 6, 13, pave[0])
  hline(img, 25, 29, 13, pave[0])

  # 2. Main cylindrical red wool body with thick 3D cream cable braid on crown (x=8..23)
  for x in range(8, 24):
    p = (x - 8) % 4
    rs = 1 if x >= 18 else 0

    # Top plane (y=1..6): raised interlocking S-twist cream cable braid along crown
    if x == 23:
      # Taper neatly into right shoulder
      put(img, x, 2, cream[0])
      put(img, x, 3, cream[4])
      put(img, x, 4, cream[3])
      put(img, x, 5, cream[1])
      put(img, x, 6, cream[0])
    elif p == 0:
      put(img, x, 2, cream[0])
      put(img, x, 3, cream[4 - rs])
      put(img, x, 4, cream[5 - rs])
      put(img, x, 5, cream[2])
      put(img, x, 6, cream[0])
    elif p == 1:
      put(img, x, 1, cream[0])
      put(img, x, 2, cream[6] if rs == 0 else cream[5])
      put(img, x, 3, cream[5 - rs])
      put(img, x, 4, cream[1])
      put(img, x, 5, cream[4 - rs])
      put(img, x, 6, cream[1])
    elif p == 2:
      put(img, x, 1, cream[0])
      put(img, x, 2, cream[5 - rs])
      put(img, x, 3, cream[1])
      put(img, x, 4, cream[6 - rs])
      put(img, x, 5, cream[3 - rs])
      put(img, x, 6, cream[0])
    else:  # p == 3
      put(img, x, 1, cream[0])
      put(img, x, 2, cream[4 - rs])
      put(img, x, 3, cream[5 - rs])
      put(img, x, 4, cream[3 - rs])
      put(img, x, 5, cream[1])
      put(img, x, 6, cream[0])

    # Front cylindrical face (y=7..13): rich crimson wool with raised knit cable ribs
    knit_alt = (x % 2) == 0
    if x < 16:
      put(img, x, 7, red[5] if knit_alt else red[4])
      put(img, x, 8, red[4] if knit_alt else red[5])
    elif x < 21:
      put(img, x, 7, red[4] if knit_alt else red[3])
      put(img, x, 8, red[3] if knit_alt else red[4])
    else:
      put(img, x, 7, red[3] if knit_alt else red[2])
      put(img, x, 8, red[2] if knit_alt else red[3])

    # Mid-front raised red cable-knit twist rib (y=9..10) + cylindrical shadow curve (y=11..13)
    rib_p = (x - 8) % 3
    if x < 17:
      if rib_p == 0:
        put(img, x, 9, red[5])
        put(img, x, 10, red[3])
      elif rib_p == 1:
        put(img, x, 9, red[4])
        put(img, x, 10, red[4])
      else:
        put(img, x, 9, red[3])
        put(img, x, 10, red[2])
      put(img, x, 11, red[2] if rib_p == 1 else red[1])
      put(img, x, 12, red[1])
      put(img, x, 13, red[0])
    else:
      if rib_p == 0:
        put(img, x, 9, red[4])
        put(img, x, 10, red[2])
      elif rib_p == 1:
        put(img, x, 9, red[3])
        put(img, x, 10, red[3])
      else:
        put(img, x, 9, red[2])
        put(img, x, 10, red[1])
      put(img, x, 11, red[1] if rib_p == 1 else maple[1])
      put(img, x, 12, maple[1] if x < 20 else red[0])
      put(img, x, 13, maple[0])

  # 3. Rounded bolster cylinder shoulders tapering into gathered ends (x=7 and x=24)
  put(img, 7, 3, red[0])
  put(img, 7, 4, cream[5])
  put(img, 7, 5, cream[6])
  put(img, 7, 6, cream[3])
  put(img, 7, 7, red[4])
  put(img, 7, 8, red[5])
  put(img, 7, 9, red[4])
  put(img, 7, 10, red[3])
  put(img, 7, 11, red[1])
  put(img, 7, 12, red[0])

  put(img, 24, 3, red[0])
  put(img, 24, 4, cream[3])
  put(img, 24, 5, cream[4])
  put(img, 24, 6, cream[1])
  put(img, 24, 7, red[3])
  put(img, 24, 8, red[2])
  put(img, 24, 9, red[3])
  put(img, 24, 10, red[1])
  put(img, 24, 11, maple[1])
  put(img, 24, 12, maple[0])

  # 4. Gathered fabric pleat necks (x=6 and x=25)
  left_gather = [
      red[0],
      cream[4],
      red[4],
      red[2],
      red[4],
      red[1],
      red[2],
      red[0],
  ]
  right_gather = [
      red[0],
      cream[3],
      red[3],
      red[1],
      red[3],
      red[1],
      maple[1],
      maple[0],
  ]
  for i, col in enumerate(left_gather):
    put(img, 6, 4 + i, col)
  for i, col in enumerate(right_gather):
    put(img, 25, 4 + i, col)

  # 5. Tied ribbon cinches with top knot & bottom tail (x=5 and x=26)
  left_ribbon = [
      yellow[0],
      yellow[5],
      yellow[4],
      yellow[5],
      yellow[3],
      yellow[4],
      yellow[2],
      yellow[1],
      yellow[2],
      yellow[0],
  ]
  right_ribbon = [
      yellow[0],
      yellow[4],
      yellow[3],
      yellow[4],
      yellow[2],
      yellow[3],
      yellow[1],
      yellow[1],
      yellow[1],
      yellow[0],
  ]
  for i, col in enumerate(left_ribbon):
    put(img, 5, 3 + i, col)
  for i, col in enumerate(right_ribbon):
    put(img, 26, 3 + i, col)

  # 6. Fanned 3-tuft gathered cream wool tassels at both ends (x=1..4 and x=27..30)
  # Left tassel (top-left lit)
  left_tassel = {
      # Column 4 (emerging from ribbon)
      (4, 4): cream[0],
      (4, 5): cream[5],
      (4, 6): cream[4],
      (4, 7): cream[1],
      (4, 8): cream[5],
      (4, 9): cream[1],
      (4, 10): cream[3],
      (4, 11): cream[0],
      # Column 3 (flaring into 3 tufts)
      (3, 3): cream[0],
      (3, 4): cream[6],
      (3, 5): cream[4],
      (3, 6): cream[1],
      (3, 7): cream[6],
      (3, 8): cream[4],
      (3, 9): cream[1],
      (3, 10): cream[4],
      (3, 11): cream[2],
      (3, 12): cream[0],
      # Column 2 (separated tufts)
      (2, 3): cream[0],
      (2, 4): cream[5],
      (2, 5): cream[0],
      (2, 6): cream[0],
      (2, 7): cream[5],
      (2, 8): cream[3],
      (2, 9): cream[0],
      (2, 10): cream[0],
      (2, 11): cream[3],
      (2, 12): cream[0],
      # Column 1 (fringed tips with transparent notches at y=5 and y=9..10)
      (1, 4): cream[0],
      (1, 7): cream[0],
      (1, 8): cream[0],
      (1, 11): cream[0],
  }
  for (tx, ty), col in left_tassel.items():
    put(img, tx, ty, col)

  # Right tassel (shaded slightly darker on right)
  shade_map = {
      cream[6]: cream[5],
      cream[5]: cream[4],
      cream[4]: cream[3],
      cream[3]: cream[2],
      cream[2]: cream[1],
      cream[1]: cream[1],
      cream[0]: cream[0],
  }
  for (tx, ty), col in left_tassel.items():
    put(img, 31 - tx, ty, shade_map[col])

  return img


def draw_snowdrop_bellows() -> Image.Image:
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

  cw = PAL["coolwhite"]
  white = PAL["white"]
  stone = PAL["stone"]
  wood = PAL["wood"]
  blue = PAL["blue"]
  orange = PAL["orange"]
  yellow = PAL["yellow"]
  foliage = PAL["foliage"]
  green = PAL["green"]
  midori = PAL["midori"]
  ink = PAL["ink"]
  pave = PAL["pavement"]

  # 1. Floor contact shadow (opaque dark ramp shades)
  put(img, 3, 13, pave[0])
  put(img, 4, 13, pave[0])
  hline(img, 5, 8, 13, ink[0])
  put(img, 9, 14, ink[0])
  hline(img, 10, 15, 15, ink[0])
  hline(img, 16, 18, 14, ink[0])
  hline(img, 19, 21, 13, pave[0])
  hline(img, 22, 23, 12, pave[0])
  hline(img, 25, 26, 12, pave[0])

  # 2. Left double wooden handles (splayed in 3/4 view with transparent gap between paddles)
  # Upper handle (x=1..6, attached to top white wooden cheek)
  for x in (2, 3, 4):
    put(img, x, 2, cw[0])
    put(img, x, 3, cw[5] if x < 4 else cw[4])
    put(img, x, 4, cw[4])
    put(img, x, 5, cw[3])
    put(img, x, 6, cw[0])
  put(img, 3, 4, wood[1])  # Carved hanging peg/eyelet
  for y in (3, 4, 5):
    put(img, 1, y, cw[0])
  for x in (5, 6):
    put(img, x, 3, cw[0])
    put(img, x, 4, cw[5])
    put(img, x, 5, cw[4] if x == 5 else cw[3])
    put(img, x, 6, cw[0])

  # Folded blue leather hinge tucked deep between the two handles (x=6, y=7..8)
  put(img, 6, 7, blue[0])
  put(img, 6, 8, blue[0])

  # Lower handle (x=2..6, attached to bottom white wooden cheek, shaded below upper handle)
  put(img, 2, 10, cw[0])
  put(img, 2, 11, cw[0])
  for x in (3, 4, 5, 6):
    put(img, x, 9, cw[0])
    put(img, x, 10, cw[4] if x == 3 else cw[3])
    put(img, x, 11, cw[2])
    put(img, x, 12, stone[0])

  # Throat transition at x=7
  put(img, 7, 3, cw[0])
  put(img, 7, 4, cw[5])
  put(img, 7, 5, cw[3])
  put(img, 7, 6, cw[1])
  put(img, 7, 7, blue[2])
  put(img, 7, 8, blue[1])
  put(img, 7, 9, cw[2])
  put(img, 7, 10, cw[3])
  put(img, 7, 11, cw[2])
  put(img, 7, 12, stone[0])

  # 3. Broad pear-shaped body (x=8..24): top white board, blue accordion pleats, bottom white board
  # (x -> (y_top, y_rim, y_bot_wood, y_bot_out))
  pear_cols = {
      8: (2, 7, 11, 12),
      9: (1, 7, 12, 13),
      10: (1, 8, 13, 14),
      11: (1, 8, 13, 14),
      12: (1, 8, 13, 14),
      13: (1, 8, 13, 14),
      14: (1, 8, 13, 14),
      15: (1, 8, 13, 14),
      16: (2, 8, 12, 13),
      17: (2, 8, 12, 13),
      18: (3, 8, 12, 13),
      19: (3, 8, 11, 12),
      20: (4, 8, 11, 12),
      21: (4, 7, 11, 12),
      22: (5, 7, 10, 11),
      23: (5, 7, 10, 11),
      24: (6, 7, None, 10),
  }

  for x, (y_top, y_rim, y_bwood, y_bout) in pear_cols.items():
    # Top white wooden cheek
    put(img, x, y_top, cw[0])
    for y in range(y_top + 1, y_rim):
      if x <= 12 and y <= y_top + 2:
        col = cw[5] if (y == y_top + 1 and x <= 11) else cw[4]
      elif x <= 17:
        col = cw[4] if y <= 4 else cw[3]
      else:
        col = cw[3] if y <= 5 else cw[2]
      put(img, x, y, col)

    # Front rim of top wooden board with antique brass tacks every 3px
    if x in (9, 12, 15, 18, 21):
      put(img, x, y_rim, yellow[4] if x <= 15 else orange[4])
    else:
      put(img, x, y_rim, cw[1] if x >= 17 else cw[2])

    # Blue pleated leather accordion gusset between top and bottom wooden cheeks
    p_start = y_rim + 1
    p_end = (y_bwood - 1) if y_bwood is not None else (y_bout - 1)
    p_h = p_end - p_start + 1

    if p_h == 4:
      # 4px tall: under-rim crease, upper lit pleat ridge, deep middle accordion V-groove, lower pleat ridge
      put(img, x, p_start, blue[0] if (x % 2 == 0) else blue[1])
      if x in (11, 14):
        put(img, x, p_start + 1, blue[2])
      else:
        put(
            img,
            x,
            p_start + 1,
            blue[5] if x in (10, 12) else (blue[4] if x <= 13 else blue[3]),
        )
      put(img, x, p_start + 2, blue[0] if (x % 2 == 1) else blue[1])
      if x in (12, 15):
        put(img, x, p_start + 3, blue[1])
      else:
        put(img, x, p_start + 3, blue[4] if x <= 12 else blue[3])
    elif p_h == 3:
      put(img, x, p_start, blue[0] if x >= 17 else blue[1])
      if x in (17, 21):
        put(img, x, p_start + 1, blue[2])
      else:
        put(img, x, p_start + 1, blue[4] if x <= 10 else blue[3])
      put(img, x, p_start + 2, blue[0] if (x % 2 == 0) else blue[1])
    elif p_h == 2:
      put(
          img,
          x,
          p_start,
          blue[3] if (x < 22 and x % 2 == 0) else blue[2],
      )
      put(img, x, p_start + 1, blue[0] if (x % 2 == 1) else blue[1])

    # Bottom white wooden cheek edge + dark wood/stone bottom outline
    if y_bwood is not None:
      put(img, x, y_bwood, cw[2] if x <= 15 else cw[1])
    put(img, x, y_bout, stone[0])

  # 4. Painted white snowdrop flowers & green arched stems on the top wooden board (x=9..18, y=2..6)
  # Soft shaded sage/dove backdrop accents so pure white snowdrop bells pop crisply
  put(img, 14, 4, foliage[3])
  put(img, 14, 5, cw[2])
  put(img, 16, 6, cw[2])
  put(img, 18, 4, cw[2])

  # Arched green stems & slender snowdrop leaves
  stems = {
      (9, 5): foliage[2],
      (9, 6): foliage[3],
      (10, 5): foliage[3],
      (10, 4): foliage[2],
      (11, 3): foliage[3],
      (12, 3): foliage[1],  # Calyx cap of snowdrop #1
      (13, 3): foliage[3],
      (14, 3): foliage[3],
      (15, 3): foliage[2],
      (16, 3): foliage[1],  # Calyx cap of snowdrop #2
      (11, 6): foliage[3],
      (12, 6): foliage[2],
      (14, 6): foliage[3],
      (15, 6): foliage[4],
      (17, 5): foliage[3],
  }
  for (sx, sy), col in stems.items():
    put(img, sx, sy, col)

  # Drooping pure-white snowdrop blossoms (#fcfaf4 / #f2eeea with pale green inner tip)
  blossoms = {
      # Snowdrop bell #1
      (11, 4): white[6],
      (12, 4): white[6],
      (13, 4): white[5],
      (11, 5): white[6],
      (12, 5): green[4],
      (13, 5): white[6],
      # Snowdrop bell #2
      (15, 4): white[6],
      (16, 4): white[6],
      (17, 4): white[5],
      (15, 5): white[6],
      (16, 5): white[5],
  }
  for (bx, by), col in blossoms.items():
    put(img, bx, by, col)

  # 5. Blunt stepped copper/brass nozzle at narrow right end (x=25..30)
  # Raised flared ferrule collar ring (x=25..26, y=5..11)
  for x in (25, 26):
    put(img, x, 5, orange[0])
    put(img, x, 6, orange[5] if x == 25 else orange[4])
    put(img, x, 7, orange[4] if x == 25 else orange[3])
    put(img, x, 8, orange[3] if x == 25 else orange[2])
    put(img, x, 9, orange[2] if x == 25 else orange[1])
    put(img, x, 10, orange[1])
    put(img, x, 11, orange[0])

  # Conical copper barrel (x=27..28, y=6..10)
  for x in (27, 28):
    put(img, x, 6, orange[0])
    put(img, x, 7, orange[5] if x == 27 else orange[4])
    put(img, x, 8, orange[3])
    put(img, x, 9, orange[1])
    put(img, x, 10, orange[0])

  # Blunt flat-cut copper muzzle tip with dark bore opening (x=29..30, y=7..10)
  put(img, 29, 7, orange[0])
  put(img, 29, 8, orange[4])
  put(img, 29, 9, orange[2])
  put(img, 29, 10, orange[0])

  put(img, 30, 7, orange[0])
  put(img, 30, 8, ink[0])  # Blunt nozzle bore hole
  put(img, 30, 9, orange[0])
  put(img, 30, 10, orange[0])

  return img


def validate_sprite(
    img: Image.Image, sprite_id: str, expected_size: tuple[int, int]
):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at"
            f" ({x}, {y})"
        )


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-knit-cable-bolster": (draw_knit_cable_bolster(), (32, 16)),
      "fa-snowdrop-bellows": (draw_snowdrop_bellows(), (32, 16)),
  }

  for sprite_id, (img, expected_size) in sprites.items():
    validate_sprite(img, sprite_id, expected_size)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()