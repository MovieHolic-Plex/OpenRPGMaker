import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_DICT = {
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def put(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put(img, x, y, color)


def validate_and_save(img, out_path):
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {out_path}")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y}) in {out_path}")
  img.save(out_path, "PNG")


def draw_cheese_wheel_block():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  dw = P["darkwood"]
  yw = P["yellow"]
  or_ = P["orange"]
  ink = P["ink"]

  # Contact shadow under block
  for x in range(3, 29):
    put(img, x, 15, ink[0])
  put(img, 2, 14, ink[0])
  put(img, 29, 14, ink[0])

  # Low dark chopping block (3/4 top-down)
  # Block bounds: x in 2..29, y in 6..14
  # Top plane of block: y in 6..10, Front face of block: y in 11..14
  block_top_bounds = {
      6: (6, 25),
      7: (4, 27),
      8: (3, 28),
      9: (3, 28),
      10: (4, 27),
  }
  for y, (x0, x1) in block_top_bounds.items():
    for x in range(x0, x1 + 1):
      if x == x0 or x == x1 or y == 6:
        put(img, x, y, dw[0])
      elif y == 7:
        put(img, x, y, dw[5] if x < 16 else dw[4])
      elif y == 10:
        put(img, x, y, dw[3])
      else:
        put(img, x, y, dw[4] if (x + y) % 5 != 0 else dw[3])

  # Wood grain and knife marks on visible block top
  put(img, 5, 8, dw[5])
  put(img, 6, 8, dw[5])
  put(img, 24, 9, dw[3])
  put(img, 25, 9, dw[3])

  # Block front face (y in 11..14)
  block_front_bounds = {
      11: (3, 28),
      12: (3, 28),
      13: (4, 27),
      14: (6, 25),
  }
  for y, (x0, x1) in block_front_bounds.items():
    for x in range(x0, x1 + 1):
      if x == x0 or x == x1 or y == 14:
        put(img, x, y, dw[0])
      elif y == 11 and x in (4, 5, 26, 27):
        put(img, x, y, dw[3])  # rim edge highlight
      else:
        # Vertical end-grain shading, darker on right
        if x < 10:
          c = dw[3] if x % 2 == 0 else dw[2]
        elif x < 21:
          c = dw[2] if x % 3 != 0 else dw[1]
        else:
          c = dw[1]
        if y == 13:
          c = dw[1] if x >= 10 else dw[2]
        put(img, x, y, c)

  # Iron handle/bracket on left & right of chopping block
  put(img, 2, 10, P["steel"][0])
  put(img, 2, 11, P["steel"][2])
  put(img, 29, 10, P["steel"][0])
  put(img, 29, 11, P["steel"][1])

  # Contact shadow of cheese wheel on the chopping block top
  for x in range(7, 25):
    put(img, x, 10, dw[1])
  for x in range(11, 21):
    put(img, x, 9, dw[1])
    put(img, x, 11, dw[0])

  # Golden cheese wheel with broad wedge missing from the front
  # Cheese center is at (15, 5) on top plane
  # Top face of cheese wheel: y in 1..6 (with wedge notch cut out of y=4..6, x=12..19)
  cheese_top_spans = {
      1: (10, 21),
      2: (8, 23),
      3: (7, 24),
      4: (7, 24),
      5: (7, 24),
      6: (8, 23),
  }
  # Wedge cut in top plane: apex at (15, 3), widens down to y=6 (x=11..20)
  wedge_cut = {
      4: (14, 16),
      5: (13, 18),
      6: (11, 20),
  }

  for y, (x0, x1) in cheese_top_spans.items():
    for x in range(x0, x1 + 1):
      if y in wedge_cut and wedge_cut[y][0] <= x <= wedge_cut[y][1]:
        continue
      # Outline on outer perimeter
      is_outer = (
          (y == 1)
          or (x == x0)
          or (x == x1)
          or (y == 6 and (x < 11 or x > 20))
      )
      is_cut_edge = False
      if y == 3 and x in (14, 15, 16):
        is_cut_edge = True
      if y in wedge_cut:
        if x == wedge_cut[y][0] - 1 or x == wedge_cut[y][1] + 1:
          is_cut_edge = True

      if is_outer:
        put(img, x, y, yw[0])
      elif is_cut_edge:
        put(img, x, y, yw[5])  # bright cream edge along the fresh cut
      else:
        # Waxed golden top surface, brighter top-left
        if y == 2 and x < 18:
          put(img, x, y, yw[5])
        elif x + y < 18:
          put(img, x, y, yw[4])
        else:
          put(img, x, y, yw[3])

  # Front outer curved rind (left side x=7..10 and right side x=21..24, y=6..10)
  for y in range(6, 11):
    # Left rind face
    lx0 = 8 if y == 10 else 7
    for x in range(lx0, 11):
      if x == lx0 or y == 10:
        put(img, x, y, yw[0])
      elif x == 10:
        put(img, x, y, yw[1])  # vertical rind corner before cut face
      elif y == 6:
        put(img, x, y, yw[4])
      else:
        put(img, x, y, or_[4] if x == 8 else or_[3])

    # Right rind face
    rx1 = 23 if y == 10 else 24
    for x in range(21, rx1 + 1):
      if x == rx1 or y == 10:
        put(img, x, y, yw[0])
      elif x == 21:
        put(img, x, y, yw[1])  # vertical rind corner after cut face
      elif y == 6:
        put(img, x, y, yw[3])
      else:
        put(img, x, y, or_[2] if x == 22 else or_[1])

  # Exposed inner cut faces inside the missing front wedge
  # Center vertical spine is at x = 15, from y = 4..8
  # Left cut face: x = 11..14 (angled back from (11,6..10) to (15,4..8)) -> faces Front-Right (shaded mid-warm)
  # Right cut face: x = 16..20 (angled from (15,4..8) to (20,6..10)) -> faces Front-Left (catches top-left light, brighter!)
  for x in range(11, 15):
    # Top and bottom y of this column on the left inner cut face
    y_top = 6 - (x - 11) // 2
    y_bot = y_top + 4
    for y in range(y_top, y_bot + 1):
      if y == y_bot:
        put(img, x, y, yw[0])
      elif y == y_top:
        put(img, x, y, yw[4])
      else:
        put(img, x, y, yw[2])

  # Center interior crease (x = 15, y = 4..8)
  for y in range(4, 9):
    put(img, 15, y, yw[1] if y < 8 else yw[0])

  for x in range(16, 21):
    # Top and bottom y of this column on the right inner cut face (facing top-left light)
    y_top = 4 + (x - 15) // 2
    y_bot = y_top + 4
    for y in range(y_top, y_bot + 1):
      if y == y_bot:
        put(img, x, y, yw[0])
      elif y == y_top:
        put(img, x, y, yw[5])
      else:
        put(img, x, y, yw[4] if y < y_bot - 1 else yw[3])

  # Round cheese holes exposed on BOTH cut faces + top surface
  # Left cut face holes (dark center with warm rim)
  put(img, 12, 7, or_[2])
  put(img, 13, 7, or_[1])
  put(img, 12, 8, or_[3])
  put(img, 14, 6, or_[1])

  # Right cut face holes (distinct round holes with bottom-right highlight)
  put(img, 17, 6, or_[2])
  put(img, 18, 6, or_[2])
  put(img, 17, 7, or_[3])
  put(img, 18, 7, yw[5])
  put(img, 19, 8, or_[2])

  # Small dimples/eyes on top rind
  put(img, 10, 3, or_[3])
  put(img, 20, 3, or_[3])
  put(img, 18, 2, yw[3])

  # Little cheese crumbs on the dark chopping block in front of the wedge
  put(img, 14, 10, yw[4])
  put(img, 16, 10, yw[5])
  put(img, 17, 10, yw[3])

  return img


def draw_butter_dash_churn():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  cr = P["cream"]
  wd = P["wood"]
  st = P["steel"]
  ink = P["ink"]
  wh = P["white"]

  # Contact shadow at base (y = 29..31)
  for x in range(3, 13):
    put(img, x, 31, ink[0])
  for x in range(2, 14):
    put(img, x, 30, ink[0])
  put(img, 1, 29, ink[0])
  put(img, 14, 29, ink[0])

  # Tapered cream-colored churn body (y = 10..29)
  # Base is broad (x = 2..13 at bottom), tapering narrower toward lid (x = 4..11 at y=10)
  def churn_span(y):
    if y <= 13:
      return (4, 11)
    elif y <= 21:
      return (3, 12)
    else:
      return (2, 13)

  # Draw main staved barrel front from y = 13..29
  for y in range(13, 30):
    x0, x1 = churn_span(y)
    # Curve bottom edge at y = 28..29
    if y == 28:
      x0, x1 = 3, 12
    elif y == 29:
      x0, x1 = 4, 11

    for x in range(x0, x1 + 1):
      # Outline
      if x == x0 or x == x1 or y == 29 or (y == 28 and x in (3, 12)):
        put(img, x, y, cr[0])
        continue

      # Stave joints (vertical seams at x=5, 8, 11)
      is_seam = x in (5, 8) or (x == 11 and x1 > 11)
      if is_seam:
        if x == 5:
          c = cr[3]
        elif x == 8:
          c = cr[2]
        else:
          c = cr[1]
      else:
        # Cylindrical shading across the cream wood staves (top-left lit)
        if x <= 4:
          c = cr[5]
        elif x <= 7:
          c = cr[6] if y < 22 else cr[5]
        elif x <= 10:
          c = cr[4]
        else:
          c = cr[2]

      # Bottom shadow near base
      if y == 28 or (y == 27 and x >= 9):
        c = cr[1] if x >= 8 else cr[2]

      put(img, x, y, c)

  # Two dark hoops crossing its staved front
  # Upper hoop around y = 16..17 (curved 3/4 perspective: slightly lower in center)
  for x in range(3, 13):
    hy = 16 if x in (3, 4, 11, 12) else 17
    if x in (3, 12):
      put(img, x, hy, st[0])
      put(img, x, hy + 1, st[0])
    else:
      # Main dark iron band
      c_top = st[3] if x in (5, 6) else (st[2] if x < 9 else st[1])
      c_bot = st[1] if x < 9 else st[0]
      put(img, x, hy, c_top)
      put(img, x, hy + 1, c_bot)
      # Shadow directly under hoop on the cream staves
      put(img, x, hy + 2, cr[2] if x < 8 else cr[1])
  # Rivet on upper hoop
  put(img, 7, 17, st[4])

  # Lower hoop around y = 23..24 (broader span x = 2..13)
  for x in range(2, 14):
    hy = 23 if x in (2, 3, 12, 13) else 24
    if x in (2, 13):
      put(img, x, hy, st[0])
      put(img, x, hy + 1, st[0])
    else:
      c_top = st[3] if x in (4, 5, 6) else (st[2] if x < 9 else st[1])
      c_bot = st[1] if x < 9 else st[0]
      put(img, x, hy, c_top)
      put(img, x, hy + 1, c_bot)
      # Shadow under hoop
      if hy + 2 < 28:
        put(img, x, hy + 2, cr[2] if x < 8 else cr[1])
  # Rivet on lower hoop
  put(img, 9, 24, st[4])

  # 3/4 Top plane: Churn rim and sunken lid with dasher collar (y = 9..14)
  # Outer rim ellipse at y = 9..14, x = 4..11
  rim_spans = {
      9: (5, 10),
      10: (4, 11),
      11: (4, 11),
      12: (4, 11),
      13: (4, 11),
      14: (5, 10),
  }
  for y, (x0, x1) in rim_spans.items():
    for x in range(x0, x1 + 1):
      if y == 9 or (y == 10 and x in (4, 11)):
        put(img, x, y, cr[0])
      elif y == 14:
        put(img, x, y, cr[1])  # front lip shadow of rim
      elif y == 13 and x not in (4, 11):
        put(img, x, y, cr[6] if x < 9 else cr[4])  # front lip highlight
      elif x in (4, 11):
        put(img, x, y, cr[0])
      else:
        # Recessed wooden lid inside the churn top
        if y == 10:
          put(img, x, y, cr[2])  # inner back wall shadow
        elif y == 11:
          put(img, x, y, cr[4] if x < 8 else cr[3])
        else:
          put(img, x, y, cr[5] if x < 8 else cr[4])

  # Raised wooden collar/funnel in center of lid (x = 6..9, y = 10..12) + splash of fresh cream/butter
  put(img, 6, 11, wd[4])
  put(img, 9, 11, wd[1])
  put(img, 6, 12, wd[3])
  put(img, 7, 12, wh[6])  # rich butter/cream dollop around the dasher hole
  put(img, 8, 12, cr[6])
  put(img, 9, 12, wd[2])

  # Thick wooden dasher rising vertically through the lid (y = 1..11, x = 6..9)
  # T-handle / turned knob at top (y = 1..3, x = 5..10)
  for x in range(6, 10):
    put(img, x, 1, wd[0])
  for x in range(5, 11):
    if x in (5, 10):
      put(img, x, 2, wd[0])
      put(img, x, 3, wd[0])
    else:
      put(img, x, 2, wd[6] if x <= 7 else wd[4])
      put(img, x, 3, wd[4] if x <= 7 else wd[2])

  # Thick wooden dasher pole (x = 6..9, y = 4..11)
  # 4px wide (outline at x=6 and x=9, lit wood core at x=7 and x=8)
  for y in range(4, 12):
    put(img, 6, y, wd[0] if y < 10 else wd[1])
    put(img, 7, y, wd[6] if y < 9 else wd[5])
    put(img, 8, y, wd[4] if y < 9 else wd[3])
    put(img, 9, y, wd[0] if y < 10 else wd[1])

  # Turned decorative ring on dasher pole at y = 6
  put(img, 7, 6, wd[5])
  put(img, 8, 6, wd[2])

  return img


def draw_tavern_skittles():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  yw = P["yellow"]
  or_ = P["orange"]
  rd = P["red"]
  dw = P["darkwood"]
  ink = P["ink"]

  # Contact shadow under the staggered skittle cluster and bowling ball
  shadow_pts = [
      (3, 13),
      (4, 13),
      (5, 13),
      (6, 13),
      (7, 13),
      (8, 13),
      (22, 13),
      (23, 13),
      (24, 13),
      (25, 13),
      (26, 13),
      (27, 13),
      (28, 13),
      (6, 14),
      (7, 14),
      (8, 14),
      (9, 14),
      (10, 14),
      (11, 14),
      (12, 14),
      (13, 14),
      (14, 14),
      (15, 14),
      (16, 14),
      (17, 14),
      (18, 14),
      (19, 14),
      (20, 14),
      (21, 14),
      (22, 14),
      (23, 14),
      (24, 14),
      (25, 14),
      (9, 15),
      (10, 15),
      (11, 15),
      (12, 15),
      (13, 15),
      (14, 15),
      (15, 15),
      (16, 15),
      (17, 15),
      (18, 15),
      (19, 15),
      (20, 15),
  ]
  for sx, sy in shadow_pts:
    put(img, sx, sy, ink[0])

  def draw_skittle(cx, top_y, is_back=False):
    """Draws a chunky 3/4 top-down ochre skittle (6px wide, 11px tall) with a red neck band."""
    # Height is 11 rows: dy = 0..10
    # dy=0..2: rounded top knob (3/4 top plane clearly visible)
    # dy=3..4: narrow neck with red painted band
    # dy=5..9: chunky bulging ochre belly (width 6: cx-2..cx+3)
    # dy=10: tapered base resting on floor
    for dy in range(11):
      y = top_y + dy
      if dy in (0, 10):
        x0, x1 = cx - 1, cx + 2
      elif dy in (1, 2, 3, 4):
        x0, x1 = cx - 1, cx + 2
      else:
        x0, x1 = cx - 2, cx + 3

      for x in range(x0, x1 + 1):
        # Outer outline
        is_outline = (
            (dy == 0)
            or (dy == 10)
            or (x == x0)
            or (x == x1)
            or (dy == 5 and x in (x0, x1))
            or (dy == 9 and x in (x0, x1))
        )

        # Red neck band on dy = 3, 4
        if dy in (3, 4):
          if x == x0 or x == x1:
            put(img, x, y, rd[0])
          elif x == cx - 1:
            put(img, x, y, rd[4])
          elif x == cx:
            put(img, x, y, rd[4] if dy == 3 else rd[3])
          else:
            put(img, x, y, rd[2] if dy == 3 else rd[1])
          continue

        if is_outline:
          put(img, x, y, yw[0])
          continue

        # Top knob plane (dy = 1, 2)
        if dy == 1:
          put(img, x, y, yw[5] if x <= cx else yw[4])
        elif dy == 2:
          put(img, x, y, yw[4] if x <= cx else yw[3])
        else:
          # Chunky ochre belly (dy = 5..9)
          dx = x - cx
          if dx == -1:
            c = yw[5] if dy in (5, 6) else yw[4]
          elif dx == 0:
            c = yw[4] if dy < 8 else yw[3]
          elif dx == 1:
            c = yw[3] if dy < 8 else or_[2]
          else:
            c = yw[2] if dy < 7 else yw[1]

          if is_back and c == yw[5]:
            c = yw[4]
          put(img, x, y, c)

  # Staggered cluster of 5 chunky skittles (drawn back-to-front for proper overlap)
  # 1. Back-left skittle
  draw_skittle(cx=5, top_y=2, is_back=True)
  # 2. Back-right skittle
  draw_skittle(cx=25, top_y=2, is_back=True)
  # 3. Mid-left skittle
  draw_skittle(cx=10, top_y=3, is_back=False)
  # 4. Mid-right skittle
  draw_skittle(cx=20, top_y=3, is_back=False)
  # 5. Front-center kingpin skittle
  draw_skittle(cx=15, top_y=4, is_back=False)

  # Dark wooden bowling ball (cheese/lignum-vitae sphere, 7x7 px) nestled against the front pin
  # Positioned at x = 9..15, y = 8..14 (overlapping front-left of the kingpin)
  ball_spans = {
      8: (11, 13),
      9: (10, 14),
      10: (9, 15),
      11: (9, 15),
      12: (9, 15),
      13: (10, 14),
      14: (11, 13),
  }
  # Shadow cast by the ball onto the front pin to its right
  for sy in range(9, 14):
    put(img, 16, sy, yw[0])

  for y, (x0, x1) in ball_spans.items():
    for x in range(x0, x1 + 1):
      if y in (8, 14) or x in (x0, x1):
        put(img, x, y, dw[0])
      else:
        # Spherical shading with top-left specular highlight
        dist_sq = (x - 11) ** 2 + (y - 10) ** 2
        if dist_sq <= 1:
          put(img, x, y, dw[5])
        elif dist_sq <= 3:
          put(img, x, y, dw[4])
        elif dist_sq <= 6:
          put(img, x, y, dw[3])
        elif dist_sq <= 10:
          put(img, x, y, dw[2])
        else:
          put(img, x, y, dw[1])

  # Two finger holes on the top-right face of the bowling ball
  put(img, 13, 10, dw[0])
  put(img, 12, 11, dw[0])

  return img


def main():
  random.seed(42)
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-cheese-wheel-block": draw_cheese_wheel_block(),
      "fa-butter-dash-churn": draw_butter_dash_churn(),
      "fa-tavern-skittles": draw_tavern_skittles(),
  }

  for sprite_id, img in sprites.items():
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    validate_and_save(img, out_path)


if __name__ == "__main__":
  main()