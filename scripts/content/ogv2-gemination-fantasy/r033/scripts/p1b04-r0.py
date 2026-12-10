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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, rgba):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), rgba)


def fill_rect(img, x0, y0, x1, y1, rgba):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      set_px(img, x, y, rgba)


def fill_ellipse(img, cx, cy, rx, ry, rgba):
  w, h = img.size
  for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
    for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
      dx = (x - cx) / rx
      dy = (y - cy) / ry
      if dx * dx + dy * dy <= 1.0:
        img.putpixel((x, y), rgba)


def expand_scanlines(scanlines):
  pts = set()
  for y, spans in scanlines.items():
    for x0, x1 in spans:
      for x in range(x0, x1 + 1):
        pts.add((x, y))
  return pts


def is_perimeter(pt, mask_set):
  x, y = pt
  return (
      (x - 1, y) not in mask_set
      or (x + 1, y) not in mask_set
      or (x, y - 1) not in mask_set
      or (x, y + 1) not in mask_set
  )


def draw_masked_shape(img, mask_set, shade_fn, outline_rgba):
  for x, y in sorted(mask_set, key=lambda p: (p[1], p[0])):
    if is_perimeter((x, y), mask_set):
      set_px(img, x, y, outline_rgba)
    else:
      set_px(img, x, y, shade_fn(x, y))


def draw_outlined_core(img, core_map, outline_rgba):
  core_set = set(core_map.keys())
  for x, y in core_set:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in core_set:
        set_px(img, nx, ny, outline_rgba)
  for (x, y), col in core_map.items():
    set_px(img, x, y, col)


def draw_line_pixels(img, x0, y0, x1, y1, rgba):
  draw = ImageDraw.Draw(img)
  draw.line([(x0, y0), (x1, y1)], fill=rgba, width=1)


def build_lily_valet():
  """id 'fa-elven-lily-valet': 32x48 px.

  Pale ash stand forks into two sweeping shoulders beneath a pointed green
  cloak, its three root feet visible below the hem.
  """
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  ash = PAL["cedar"]
  cloak = PAL["foliage"]
  gold = PAL["yellow"]
  sh_out = PAL["pavement"][0]
  sh_in = PAL["ink"][0]

  # 1. Opaque ground contact shadow
  fill_ellipse(img, 15.5, 44.0, 10.2, 2.3, sh_out)
  fill_ellipse(img, 7.0, 43.8, 3.6, 1.5, sh_out)
  fill_ellipse(img, 24.0, 43.8, 3.6, 1.5, sh_out)
  fill_ellipse(img, 15.5, 45.2, 3.3, 1.4, sh_out)

  fill_ellipse(img, 7.0, 43.8, 2.3, 1.0, sh_in)
  fill_ellipse(img, 24.0, 43.8, 2.3, 1.0, sh_in)
  fill_ellipse(img, 15.5, 44.3, 5.2, 1.4, sh_in)

  # 2. Lower pale ash trunk and three splayed 3/4 root feet
  feet_core = {}
  for y in range(34, 40):
    under_hem = y <= 36
    feet_core[(14, y)] = ash[3] if under_hem else ash[6]
    feet_core[(15, y)] = ash[3] if under_hem else ash[5]
    feet_core[(16, y)] = ash[2] if under_hem else ash[4]
    feet_core[(17, y)] = ash[2]

  # Left sweeping root foot
  left_root = [
      (13, 38, 5),
      (12, 39, 5),
      (13, 39, 4),
      (10, 40, 6),
      (11, 40, 5),
      (12, 40, 3),
      (8, 41, 6),
      (9, 41, 5),
      (10, 41, 4),
      (11, 41, 2),
      (5, 42, 6),
      (6, 42, 6),
      (7, 42, 5),
      (8, 42, 4),
      (9, 42, 2),
      (6, 43, 4),
      (7, 43, 4),
      (8, 43, 2),
  ]
  for x, y, s in left_root:
    feet_core[(x, y)] = ash[s]

  # Right sweeping root foot
  right_root = [
      (18, 38, 3),
      (18, 39, 4),
      (19, 39, 3),
      (19, 40, 2),
      (20, 40, 4),
      (21, 40, 5),
      (20, 41, 2),
      (21, 41, 3),
      (22, 41, 4),
      (23, 41, 5),
      (22, 42, 2),
      (23, 42, 3),
      (24, 42, 4),
      (25, 42, 5),
      (26, 42, 4),
      (23, 43, 2),
      (24, 43, 3),
      (25, 43, 2),
  ]
  for x, y, s in right_root:
    feet_core[(x, y)] = ash[s]

  # Center-front root foot projecting forward in 3/4 view
  front_root = [
      (15, 40, 6),
      (16, 40, 4),
      (15, 41, 6),
      (16, 41, 4),
      (14, 42, 5),
      (15, 42, 6),
      (16, 42, 4),
      (17, 42, 2),
      (14, 43, 5),
      (15, 43, 6),
      (16, 43, 4),
      (17, 43, 2),
      (15, 44, 5),
      (16, 44, 3),
  ]
  for x, y, s in front_root:
    feet_core[(x, y)] = ash[s]

  draw_outlined_core(img, feet_core, ash[0])

  # 3. Back interior lining of the 3/4 cloak collar bowl
  collar_back = {
      8: [(9, 22)],
      9: [(8, 23)],
      10: [(8, 23)],
      11: [(8, 23)],
      12: [(8, 23)],
      13: [(9, 22)],
  }
  collar_mask = expand_scanlines(collar_back)
  draw_masked_shape(
      img,
      collar_mask,
      lambda x, y: cloak[1] if x >= 15 else cloak[0],
      cloak[0],
  )

  # 4. Upper pale ash lily finial and Y-fork sweeping into two shoulders
  upper_ash = {}
  finial_pts = [
      (15, 2, 6),
      (16, 2, 5),
      (15, 3, 6),
      (16, 3, 5),
      (13, 4, 6),
      (14, 4, 6),
      (15, 4, 5),
      (16, 4, 4),
      (17, 4, 3),
      (18, 4, 4),
      (13, 5, 5),
      (15, 5, 5),
      (16, 5, 4),
      (18, 5, 3),
      (15, 6, 5),
      (16, 6, 4),
      (14, 7, 6),
      (15, 7, 5),
      (16, 7, 4),
      (17, 7, 2),
      (15, 8, 5),
      (16, 8, 4),
      (15, 9, 4),
      (16, 9, 3),
      (15, 10, 4),
      (16, 10, 2),
      (15, 11, 3),
      (16, 11, 2),
  ]
  for x, y, s in finial_pts:
    upper_ash[(x, y)] = ash[s]

  # Left sweeping shoulder arm (visible inside collar & emerging tip on left)
  left_arm = [
      (13, 8, 6),
      (14, 8, 5),
      (11, 9, 6),
      (12, 9, 5),
      (13, 9, 4),
      (14, 9, 4),
      (9, 9, 6),
      (10, 9, 5),
      (10, 10, 4),
      (11, 10, 3),
      (12, 10, 3),
      (7, 10, 6),
      (8, 10, 5),
      (9, 10, 4),
      (5, 10, 5),
      (6, 10, 5),
      (2, 9, 6),
      (3, 9, 6),
      (2, 10, 5),
      (3, 10, 5),
      (4, 10, 4),
      (3, 11, 3),
      (4, 11, 3),
  ]
  for x, y, s in left_arm:
    upper_ash[(x, y)] = ash[s]

  # Right sweeping shoulder arm (visible inside collar & emerging tip on right)
  right_arm = [
      (17, 8, 4),
      (18, 8, 5),
      (17, 9, 3),
      (18, 9, 4),
      (19, 9, 5),
      (20, 9, 5),
      (21, 9, 5),
      (22, 9, 4),
      (19, 10, 2),
      (20, 10, 3),
      (21, 10, 3),
      (22, 10, 3),
      (23, 10, 4),
      (24, 10, 4),
      (25, 10, 4),
      (26, 10, 4),
      (28, 9, 5),
      (29, 9, 5),
      (27, 10, 3),
      (28, 10, 4),
      (29, 10, 4),
      (27, 11, 2),
      (28, 11, 2),
  ]
  for x, y, s in right_arm:
    upper_ash[(x, y)] = ash[s]

  draw_outlined_core(img, upper_ash, ash[0])

  # 5. Pointed green cloak draped over the sweeping shoulders
  cloak_scanlines = {
      9: [(6, 8), (23, 25)],
      10: [(5, 9), (22, 26)],
      11: [(5, 9), (22, 26)],
      12: [(4, 10), (21, 27)],
      13: [(4, 13), (18, 27)],
      14: [(4, 27)],
      15: [(4, 27)],
      16: [(4, 27)],
      17: [(4, 27)],
      18: [(5, 26)],
      19: [(5, 26)],
      20: [(5, 26)],
      21: [(5, 26)],
      22: [(5, 26)],
      23: [(5, 26)],
      24: [(5, 26)],
      25: [(4, 27)],
      26: [(4, 27)],
      27: [(4, 27)],
      28: [(4, 27)],
      29: [(4, 27)],
      30: [(4, 9), (11, 20), (22, 27)],
      31: [(5, 9), (11, 20), (22, 26)],
      32: [(5, 8), (12, 19), (23, 26)],
      33: [(6, 7), (12, 19), (24, 25)],
      34: [(13, 18)],
      35: [(14, 17)],
      36: [(15, 16)],
  }
  cloak_mask = expand_scanlines(cloak_scanlines)

  def shade_cloak(x, y):
    # 3/4 top shoulder plane (y=10..16)
    if y <= 16:
      if x <= 11:
        if y <= 12 and x <= 8:
          return cloak[6]
        return cloak[5]
      if x <= 19:
        return cloak[4] if x <= 15 else cloak[3]
      if y <= 13 and x <= 25:
        return cloak[4]
      return cloak[3] if x <= 24 else cloak[2]

    # Pointed petal-capelet mantle seam across upper chest (V-point to y=22)
    mantle_y = 17 + max(0, 5 - abs(x - 15))
    if y == mantle_y and 8 <= x <= 23:
      return cloak[5] if x <= 16 else cloak[4]
    if y == mantle_y + 1 and 8 <= x <= 23:
      return cloak[1]

    # Sculptural tubular vertical folds along the front drape
    if x <= 8:
      return cloak[5] if x <= 6 else cloak[4]
    if x in (9, 10):
      return cloak[1] if x == 10 else cloak[2]
    if 11 <= x <= 15:
      if x in (12, 13):
        return cloak[5] if y <= 29 else cloak[4]
      if x == 11:
        return cloak[3]
      return cloak[4] if x == 14 else cloak[3]
    if x == 16:
      return cloak[2]
    if 17 <= x <= 20:
      if x == 17:
        return cloak[4]
      if x == 18:
        return cloak[3]
      return cloak[2] if x == 19 else cloak[1]
    if x == 21:
      return cloak[1]
    if x == 22:
      return cloak[3]
    if x in (23, 24):
      return cloak[2]
    return cloak[1]

  draw_masked_shape(img, cloak_mask, shade_cloak, cloak[0])

  # Subtle pale leaf-trim highlight along front collar roll & central pointed hem
  for x, y in ((10, 13), (11, 13), (12, 14), (14, 34), (15, 35)):
    set_px(img, x, y, cloak[5])
  for x, y in ((19, 14), (20, 13), (21, 13)):
    set_px(img, x, y, cloak[4])

  # 6. Golden elven leaf clasp at collar throat
  clasp_core = {
      (14, 13): gold[5],
      (15, 13): gold[5],
      (16, 13): gold[4],
      (17, 13): gold[3],
      (15, 14): gold[4],
      (16, 14): gold[2],
  }
  draw_outlined_core(img, clasp_core, gold[0])

  return img


def build_petal_sewing_box():
  """id 'fa-elven-petal-sewing-box': 32x32 px.

  Cherrywood sewing box opens sideways into two petal-shaped trays, with a plum
  pincushion raised in the middle and a low drawer facing front.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  cherry = PAL["aka"]
  plum = PAL["pink"]
  gold = PAL["yellow"]
  steel = PAL["steel"]
  white = PAL["white"]
  teal = PAL["teal"]
  blue = PAL["blue"]
  cream = PAL["cream"]
  sh_out = PAL["pavement"][0]
  sh_in = PAL["ink"][0]

  # 1. Opaque ground contact shadow
  fill_ellipse(img, 15.5, 28.5, 9.8, 1.8, sh_out)
  fill_ellipse(img, 15.5, 28.4, 7.2, 1.2, sh_in)

  # 2. Central cherrywood sewing box body with 3/4 open top well & front low drawer
  box_scanlines = {
      11: [(9, 22)],
      12: [(8, 23)],
      13: [(8, 23)],
      14: [(7, 24)],
      15: [(7, 24)],
      16: [(7, 24)],
      17: [(7, 24)],
      18: [(7, 24)],
      19: [(7, 24)],
      20: [(7, 24)],
      21: [(7, 24)],
      22: [(7, 24)],
      23: [(7, 24)],
      24: [(7, 24)],
      25: [(7, 24)],
      26: [(7, 24)],
      27: [(7, 10), (21, 24)],
      28: [(8, 10), (21, 23)],
  }
  box_mask = expand_scanlines(box_scanlines)

  def shade_main_box(x, y):
    # 3/4 Top rim & open recessed side compartments
    if y == 12:
      return cherry[5] if x <= 15 else cherry[4]
    if 13 <= y <= 15:
      if x == 8:
        return cherry[5]
      if x == 23:
        return cherry[3]
      return cherry[1] if y == 13 else cherry[0]
    if y == 16:
      return cherry[6] if x <= 14 else (cherry[5] if x <= 19 else cherry[4])
    if y == 17:
      return cherry[2] if x <= 16 else cherry[1]

    # Front face corner stiles & upper rail
    if x == 8:
      return cherry[5] if y <= 23 else cherry[4]
    if x == 23:
      return cherry[2] if y <= 21 else cherry[1]
    if y in (18, 19):
      return cherry[4] if x <= 14 else (cherry[3] if x <= 19 else cherry[2])

    # Low drawer facing front (x=9..22, y=20..25)
    if 9 <= x <= 22 and 20 <= y <= 25:
      if y == 20 or x == 9:
        return cherry[0]
      if y == 25 or x == 22:
        return cherry[1]
      if y == 21:
        return cherry[5] if x <= 15 else cherry[4]
      if y == 24:
        return cherry[2] if x <= 17 else cherry[1]
      return cherry[4] if x <= 14 else (cherry[3] if x <= 18 else cherry[2])

    # Lower apron & elven bracket feet
    if x <= 10:
      return cherry[4]
    return cherry[2]

  draw_masked_shape(img, box_mask, shade_main_box, cherry[0])

  # Golden pull on the front low drawer
  set_px(img, 14, 22, gold[2])
  set_px(img, 15, 22, gold[5])
  set_px(img, 16, 22, gold[4])
  set_px(img, 17, 22, gold[2])
  set_px(img, 15, 23, gold[1])
  set_px(img, 16, 23, gold[0])

  # 3. Brass cantilever hinge struts connecting open sideways trays to box
  for x, y, col in (
      (5, 17, gold[3]),
      (6, 18, gold[4]),
      (7, 19, gold[2]),
      (5, 18, cherry[0]),
      (6, 19, cherry[0]),
      (26, 17, gold[2]),
      (25, 18, gold[3]),
      (24, 19, gold[1]),
      (26, 18, cherry[0]),
      (25, 19, cherry[0]),
  ):
    set_px(img, x, y, col)

  # 4. Left & right sideways petal-shaped trays (top cavity + 3/4 front wall)
  left_tray_scanlines = {
      7: [(6, 9)],
      8: [(4, 10)],
      9: [(3, 11)],
      10: [(2, 11)],
      11: [(1, 11)],
      12: [(2, 11)],
      13: [(2, 11)],
      14: [(3, 11)],
      15: [(3, 10)],
      16: [(5, 10)],
      17: [(6, 9)],
  }
  left_tray_mask = expand_scanlines(left_tray_scanlines)
  right_tray_mask = {(31 - x, y) for (x, y) in left_tray_mask}

  def front_lip_y_left(x):
    if x <= 2:
      return 12
    if x <= 4:
      return 13
    if x <= 10:
      return 14
    return 13

  def shade_left_tray(x, y):
    lip_y = front_lip_y_left(x)
    if y == lip_y:
      return cherry[6] if x <= 7 else cherry[5]
    if y > lip_y:
      return cherry[4] if x <= 6 else (cherry[3] if x <= 8 else cherry[2])
    # Top rim vs recessed petal interior
    if y == 8 or (y == 9 and x in (3, 4, 10)):
      return cherry[5] if x <= 7 else cherry[4]
    if x == 2:
      return cherry[5]
    return cherry[1] if y <= 11 else cherry[0]

  def shade_right_tray(x, y):
    mx = 31 - x
    lip_y = front_lip_y_left(mx)
    if y == lip_y:
      return cherry[5] if x <= 24 else cherry[4]
    if y > lip_y:
      return cherry[3] if x <= 24 else (cherry[2] if x <= 26 else cherry[1])
    if y == 8 or (y == 9 and mx in (3, 4, 10)):
      return cherry[4] if x <= 25 else cherry[3]
    if mx == 2:
      return cherry[3]
    return cherry[1] if y <= 11 else cherry[0]

  draw_masked_shape(img, left_tray_mask, shade_left_tray, cherry[0])
  draw_masked_shape(img, right_tray_mask, shade_right_tray, cherry[0])

  # Tiny sewing spools & embroidery scissors nestled inside the open petal trays
  # Left tray: teal spool & golden-straw thread spool
  for x, y, col in (
      (4, 10, cream[4]),
      (4, 11, teal[4]),
      (5, 11, teal[3]),
      (5, 10, teal[4]),
      (4, 12, teal[2]),
      (5, 12, cream[2]),
      (7, 10, gold[5]),
      (8, 10, gold[4]),
      (7, 11, gold[4]),
      (8, 11, gold[3]),
      (9, 11, gold[2]),
      (8, 12, gold[2]),
  ):
    set_px(img, x, y, col)

  # Right tray: blue spool & silver notions/scissors
  for x, y, col in (
      (22, 10, blue[5]),
      (23, 10, blue[4]),
      (22, 11, blue[4]),
      (23, 11, blue[3]),
      (24, 11, blue[2]),
      (23, 12, cream[3]),
      (26, 10, steel[6]),
      (26, 11, steel[5]),
      (27, 11, steel[4]),
      (26, 12, steel[3]),
      (27, 12, steel[2]),
  ):
    set_px(img, x, y, col)

  # 5. Raised central cherrywood pedestal cup & plump plum pincushion
  cup_scanlines = {
      12: [(11, 20)],
      13: [(11, 20)],
      14: [(12, 19)],
      15: [(13, 18)],
  }
  cup_mask = expand_scanlines(cup_scanlines)
  draw_masked_shape(
      img,
      cup_mask,
      lambda x, y: cherry[5]
      if x <= 14
      else (cherry[4] if x <= 16 else cherry[2]),
      cherry[0],
  )

  cushion_scanlines = {
      6: [(14, 17)],
      7: [(12, 19)],
      8: [(11, 20)],
      9: [(11, 20)],
      10: [(11, 20)],
      11: [(11, 20)],
      12: [(12, 19)],
      13: [(13, 18)],
  }
  cushion_mask = expand_scanlines(cushion_scanlines)

  def shade_cushion(x, y):
    if (x, y) == (13, 8):
      return plum[5]
    if x <= 15 and y <= 9:
      return plum[4] if (x + y) <= 21 else plum[3]
    if (x, y) in ((15, 10), (16, 10)):
      return plum[1]
    if x >= 18 or y >= 11:
      return plum[1]
    return plum[3] if x <= 14 else plum[2]

  draw_masked_shape(img, cushion_mask, shade_cushion, plum[0])

  # Two angled sewing pins (left pearl pinhead, right gold pinhead)
  for x, y, col in (
      (12, 5, steel[0]),
      (14, 5, steel[0]),
      (13, 5, steel[5]),
      (13, 6, steel[3]),
      (17, 5, steel[0]),
      (19, 5, steel[0]),
      (18, 5, steel[4]),
      (18, 6, steel[2]),
  ):
    set_px(img, x, y, col)

  draw_outlined_core(img, {(11, 3): white[6], (12, 3): white[4]}, white[0])
  set_px(img, 12, 4, steel[5])

  draw_outlined_core(img, {(19, 3): gold[5], (20, 3): gold[3]}, gold[0])
  set_px(img, 19, 4, steel[4])

  return img


def build_sycamore_music_stand():
  """id 'fa-elven-sycamore-music-stand': 32x48 px.

  Broad five-lobed maple leaf carved from amber wood tilts above a forked foot,
  with a raised lower lip supporting a closed cream score.
  """
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  amber = PAL["floorwood"]
  score = PAL["cream"]
  sh_out = PAL["pavement"][0]
  sh_in = PAL["ink"][0]

  # 1. Opaque ground contact shadow
  fill_ellipse(img, 7.5, 44.2, 4.2, 1.7, sh_out)
  fill_ellipse(img, 23.5, 44.2, 4.2, 1.7, sh_out)
  fill_ellipse(img, 15.5, 43.8, 8.2, 1.6, sh_out)
  fill_ellipse(img, 7.5, 44.3, 2.7, 1.0, sh_in)
  fill_ellipse(img, 23.5, 44.3, 2.7, 1.0, sh_in)

  # 2. Turned amber-wood column & two-pronged forked foot
  stand_core = {}
  for y in range(25, 36):
    if y <= 27:
      row_cols = [amber[2], amber[2], amber[1], amber[1]]
    else:
      row_cols = [amber[5], amber[4], amber[3], amber[1]]
    for idx, x in enumerate(range(14, 18)):
      stand_core[(x, y)] = row_cols[idx]

  # Turned decorative collar ring (y=30..32)
  for idx, x in enumerate(range(13, 19)):
    stand_core[(x, 30)] = [
        amber[5],
        amber[5],
        amber[4],
        amber[4],
        amber[3],
        amber[2],
    ][idx]
    stand_core[(x, 31)] = [
        amber[4],
        amber[4],
        amber[3],
        amber[2],
        amber[2],
        amber[1],
    ][idx]

  # Fork crown & splayed 3/4 left and right forked prongs
  fork_pts = [
      (13, 36, 5),
      (14, 36, 5),
      (15, 36, 4),
      (16, 36, 3),
      (17, 36, 3),
      (18, 36, 2),
      # Left prong
      (11, 37, 5),
      (12, 37, 5),
      (13, 37, 4),
      (14, 37, 3),
      (10, 38, 5),
      (11, 38, 5),
      (12, 38, 4),
      (13, 38, 2),
      (9, 39, 5),
      (10, 39, 4),
      (11, 39, 3),
      (12, 39, 2),
      (8, 40, 5),
      (9, 40, 4),
      (10, 40, 2),
      (7, 41, 5),
      (8, 41, 4),
      (9, 41, 2),
      (5, 42, 5),
      (6, 42, 5),
      (7, 42, 4),
      (8, 42, 3),
      (9, 42, 2),
      (5, 43, 4),
      (6, 43, 3),
      (7, 43, 3),
      (8, 43, 2),
      # Right prong
      (17, 37, 2),
      (18, 37, 3),
      (19, 37, 4),
      (20, 37, 3),
      (18, 38, 1),
      (19, 38, 3),
      (20, 38, 4),
      (21, 38, 4),
      (19, 39, 1),
      (20, 39, 2),
      (21, 39, 4),
      (22, 39, 3),
      (21, 40, 1),
      (22, 40, 3),
      (23, 40, 4),
      (22, 41, 1),
      (23, 41, 3),
      (24, 41, 4),
      (22, 42, 1),
      (23, 42, 2),
      (24, 42, 3),
      (25, 42, 4),
      (26, 42, 4),
      (23, 43, 1),
      (24, 43, 2),
      (25, 43, 2),
      (26, 43, 1),
  ]
  for x, y, s in fork_pts:
    stand_core[(x, y)] = amber[s]

  draw_outlined_core(img, stand_core, amber[0])

  # 3. Broad five-lobed maple leaf desk carved from amber wood (tilted in 3/4 view)
  leaf_face_scanlines = {
      1: [(15, 16)],
      2: [(14, 17)],
      3: [(13, 18)],
      4: [(12, 19)],
      5: [(3, 4), (11, 20), (27, 28)],
      6: [(2, 6), (11, 20), (25, 29)],
      7: [(2, 8), (11, 20), (23, 29)],
      8: [(3, 9), (11, 20), (22, 28)],
      9: [(3, 28)],
      10: [(4, 27)],
      11: [(5, 26)],
      12: [(7, 24)],
      13: [(2, 4), (6, 25), (27, 29)],
      14: [(1, 30)],
      15: [(1, 30)],
      16: [(2, 29)],
      17: [(3, 28)],
      18: [(5, 26)],
      19: [(6, 25)],
      20: [(7, 24)],
      21: [(8, 23)],
  }
  leaf_face = expand_scanlines(leaf_face_scanlines)
  leaf_slab = leaf_face | {(x, y + 1) for (x, y) in leaf_face}

  def shade_leaf(x, y):
    # Underside 3D carved wood board thickness
    if (x, y) not in leaf_face:
      return amber[2] if x <= 13 else amber[1]
    # Top-left carved bevel highlight along upper/left edges
    if (x - 1, y) not in leaf_face or (x, y - 1) not in leaf_face:
      if x <= 20 and y <= 17:
        return amber[5]
      if x <= 26 and y <= 10:
        return amber[4]
    # Directional top-left wood illumination across the 5 lobes
    light_val = (x - 15.5) * 0.7 + (y - 11.0) * 0.65
    if light_val < -5.5:
      return amber[5]
    if light_val < 1.5:
      return amber[4]
    if light_val < 7.5:
      return amber[3]
    return amber[2]

  draw_masked_shape(img, leaf_slab, shade_leaf, amber[0])

  # Carved radiating palmate leaf veins out to all 5 lobes
  draw_line_pixels(img, 15, 9, 15, 3, amber[2])
  draw_line_pixels(img, 16, 9, 16, 4, amber[5])

  draw_line_pixels(img, 9, 11, 4, 7, amber[2])
  draw_line_pixels(img, 9, 10, 5, 7, amber[5])

  draw_line_pixels(img, 22, 11, 27, 7, amber[2])
  draw_line_pixels(img, 22, 10, 26, 7, amber[4])

  draw_line_pixels(img, 9, 17, 3, 15, amber[2])
  draw_line_pixels(img, 9, 16, 4, 14, amber[5])

  draw_line_pixels(img, 22, 17, 28, 15, amber[1])
  draw_line_pixels(img, 22, 16, 27, 14, amber[3])

  # 4. Closed cream score resting on the desk (with cast shadow on right)
  for y in range(11, 22):
    if (22, y) in leaf_face and not is_perimeter((22, y), leaf_slab):
      set_px(img, 22, y, amber[1])

  # Score outline and 3/4 closed book planes (x=10..21, y=10..22)
  for x in range(10, 21):
    set_px(img, x, 10, score[0])
  for y in range(10, 23):
    set_px(img, 10, y, score[0])
  for y in range(11, 23):
    set_px(img, 21, y, score[0])

  # Top 3/4 closed page-block thickness
  for x in range(11, 21):
    set_px(img, x, 11, score[6] if x <= 18 else score[4])

  # Left spine, front cover, and right closed page-block fore-edge
  for y in range(12, 23):
    set_px(img, 11, y, score[6] if y <= 16 else score[5])
    set_px(img, 20, y, score[3] if y % 2 == 0 else score[2])
    for x in range(12, 20):
      if y == 22:
        col = score[2] if x <= 16 else score[1]
      elif x == 19:
        col = score[5] if y <= 16 else score[4]
      elif x + y <= 28:
        col = score[6] if (x <= 14 and y == 12) else score[5]
      else:
        col = score[4] if (x + y <= 37) else score[3]
      set_px(img, x, y, col)

  # Stitched binding bands on spine & eighth-note motif on front cover
  for y in (14, 19):
    set_px(img, 11, y, score[2])
    set_px(img, 12, y, score[3])

  note_pixels = [
      (14, 18, score[1]),
      (15, 18, score[1]),
      (14, 19, score[1]),
      (15, 19, score[2]),
      (15, 14, score[1]),
      (15, 15, score[1]),
      (15, 16, score[1]),
      (15, 17, score[1]),
      (16, 14, score[1]),
      (17, 15, score[1]),
      (17, 16, score[2]),
  ]
  for x, y, col in note_pixels:
    set_px(img, x, y, col)

  # 5. Raised lower lip supporting the bottom of the closed cream score
  lip_scanlines = {
      21: [(6, 9), (22, 25)],
      22: [(5, 9), (22, 26)],
      23: [(5, 26)],
      24: [(5, 26)],
      25: [(6, 25)],
  }
  lip_mask = expand_scanlines(lip_scanlines)

  def shade_lip(x, y):
    if y in (21, 22):
      return amber[5] if x <= 10 else amber[4]
    if y == 23:
      return amber[5] if x <= 16 else (amber[4] if x <= 22 else amber[3])
    return amber[3] if x <= 13 else (amber[2] if x <= 20 else amber[1])

  draw_masked_shape(img, lip_mask, shade_lip, amber[0])
  # Ensure top ridge of raised front lip gleams cleanly in front of the score
  for x in range(7, 25):
    set_px(img, x, 23, amber[5] if x <= 16 else (amber[4] if x <= 21 else amber[3]))

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: unauthorized RGB {(r, g, b)} at ({x}, {y})"
        )


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise ValueError("Expected output directory path in sys.argv[1]")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-elven-lily-valet", (32, 48), build_lily_valet()),
      ("fa-elven-petal-sewing-box", (32, 32), build_petal_sewing_box()),
      ("fa-elven-sycamore-music-stand", (32, 48), build_sycamore_music_stand()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()