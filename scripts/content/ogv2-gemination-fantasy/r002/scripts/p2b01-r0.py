import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def verify_and_save(img, out_path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {out_path}")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"Color {(r,g,b)} at ({x},{y}) not in palette in {out_path}"
        )
  img.save(out_path, "PNG")


def put(px, x, y, col):
  if 0 <= x < 32 and 0 <= y < 16:
    px[x, y] = col


def hspan(px, x0, x1, y, col):
  for x in range(x0, x1 + 1):
    put(px, x, y, col)


def draw_cheese_wheel():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  px = img.load()

  ink = PAL["ink"]
  cedar = PAL["cedar"]
  red = PAL["red"]
  yellow = PAL["yellow"]

  # 1. Soft opaque contact shadow under the beech board
  shadow_rows = [
      (11, 2, 29, ink[1]),
      (12, 1, 30, ink[1]),
      (13, 2, 29, ink[1]),
      (14, 4, 27, ink[0]),
      (15, 8, 23, ink[1]),
  ]
  for y, x0, x1, col in shadow_rows:
    hspan(px, x0, x1, y, col)

  # 2. Round beech board (top plane y=6..12, front thickness y=11..14)
  board_spans = {
      6: (7, 24),
      7: (4, 27),
      8: (2, 29),
      9: (1, 30),
      10: (1, 30),
      11: (2, 29),
      12: (4, 27),
      13: (6, 25),
      14: (10, 21),
  }

  # Fill front thickness / lower rim first
  for y in range(10, 15):
    x0, x1 = board_spans[y]
    for x in range(x0, x1 + 1):
      if y == 14 or x == x0 or x == x1:
        put(px, x, y, cedar[0])
      elif y == 13:
        put(
            px,
            x,
            y,
            cedar[0]
            if (x <= x0 + 2 or x >= x1 - 2)
            else (cedar[2] if x < 16 else cedar[1]),
        )
      else:
        put(px, x, y, cedar[2] if x < 16 else cedar[1])

  # Top surface of the beech board (y=6..12)
  top_spans = {
      6: (7, 24),
      7: (4, 27),
      8: (2, 29),
      9: (1, 30),
      10: (2, 29),
      11: (5, 26),
      12: (9, 22),
  }
  for y, (x0, x1) in top_spans.items():
    for x in range(x0, x1 + 1):
      is_edge = (
          (y == 6)
          or (x == x0)
          or (x == x1)
          or (y == 7 and (x <= 6 or x >= 25))
          or (y == 8 and (x <= 3 or x >= 28))
      )
      is_front_lip = (
          (y == 12)
          or (y == 11 and (x <= 8 or x >= 23))
          or (y == 10 and (x <= 4 or x >= 27))
      )
      if is_edge:
        put(px, x, y, cedar[0])
      elif is_front_lip:
        put(px, x, y, cedar[3] if x < 16 else cedar[2])
      else:
        # Beech wood grain and top-left highlight
        if x + y < 18:
          c = cedar[6] if (y % 2 == 0 and x % 3 != 0) else cedar[5]
        elif x < 20:
          c = cedar[5] if (y % 2 == 1) else cedar[4]
        else:
          c = cedar[4] if (y % 2 == 0) else cedar[3]
        put(px, x, y, c)

  # Cast shadow from cheese wheel onto right/bottom of board
  for y in range(8, 12):
    for x in range(23, 28):
      if (y, x) in [
          (8, 26),
          (9, 26),
          (9, 27),
          (10, 25),
          (10, 26),
          (10, 27),
          (11, 23),
          (11, 24),
          (11, 25),
      ]:
        put(px, x, y, cedar[1])
  for x in range(10, 24):
    if y == 11:
      put(px, x, 11, cedar[2])

  # 3. Squat Red-Rind Cheese Wheel
  # Top ellipse: center (15.5, 4.5), rx=10.5, ry=3.5 -> y=1..8, x=5..26
  # Front cylinder height: 4 px -> bottom extends to y=11
  # Missing wedge in front-right: center at (15, 5), cut walls going to front-left (11, 8) and front-right (21, 7)

  top_wheel = {
      1: (10, 21),
      2: (7, 24),
      3: (6, 25),
      4: (5, 26),
      5: (5, 26),
      6: (6, 25),
      7: (7, 24),
      8: (10, 21),
  }

  def in_wedge_notch(x, y):
    # Wedge vertex at (15, 5), opening towards front-right (x from 12..21 at front)
    if y <= 5:
      return False
    dy = y - 5
    left_cut = 15 - dy  # y=6->14, y=7->13, y=8->12
    right_cut = 15 + dy * 2  # y=6->17, y=7->19, y=8->21
    return left_cut < x < right_cut

  # Draw outer red rind front face first (for non-notched parts: left side x=5..12, right side x=21..26)
  wheel_bottom = {
      5: 8,
      6: 9,
      7: 10,
      8: 10,
      9: 11,
      10: 11,
      11: 11,
      12: 11,
      21: 10,
      22: 10,
      23: 10,
      24: 9,
      25: 9,
      26: 8,
  }
  for x, y_bot in wheel_bottom.items():
    # Find where top surface ends at this x
    y_top_front = max(
        y
        for y, (x0, x1) in top_wheel.items()
        if x0 <= x <= x1 and not in_wedge_notch(x, y)
    )
    for y in range(y_top_front, y_bot + 1):
      if y == y_bot or x in (5, 26):
        put(px, x, y, red[0])
      elif x == 12 or x == 21:
        put(px, x, y, red[0])  # vertical rind edge next to cut
      else:
        if x < 9:
          c = red[3] if y < y_bot - 1 else red[2]
        elif x < 12:
          c = red[4] if y == y_top_front else red[3]
        elif x >= 24:
          c = red[1]
        else:
          c = red[2]
        put(px, x, y, c)

  # Draw top red rind plane (y=1..8, excluding wedge notch)
  for y, (x0, x1) in top_wheel.items():
    for x in range(x0, x1 + 1):
      if in_wedge_notch(x, y):
        continue
      # Check if outline pixel on top outer contour
      is_outer = (
          (y == 1)
          or (x == x0)
          or (x == x1)
          or (y == 2 and (x <= 9 or x >= 22))
          or (y == 3 and (x == 6 or x == 25))
      )
      # Front rim of top plane
      is_front_rim = (
          (y == 8 and (x <= 12 or x >= 21))
          or (y == 7 and (x <= 8 or x >= 23))
          or (y == 6 and (x == 6 or x == 25))
      )
      # Cut edge on top plane
      dy = y - 5
      is_cut_rim = y >= 5 and (
          (x == 15 and y == 5)
          or (y > 5 and (x == 15 - dy or x == 15 + dy * 2))
      )
      if is_outer:
        put(px, x, y, red[0])
      elif is_cut_rim:
        put(px, x, y, red[2] if x <= 15 else red[1])
      elif is_front_rim:
        put(px, x, y, red[5] if x < 13 else red[3])
      else:
        # Smooth wax shine on top-left of cheese wheel
        if x + y <= 13:
          c = red[5]
        elif x + y <= 20:
          c = red[4]
        elif x < 21:
          c = red[3]
        else:
          c = red[2]
        put(px, x, y, c)

  # Extra spec highlight on red wax top-left
  put(px, 10, 2, red[5])
  put(px, 11, 2, red[5])
  put(px, 8, 3, red[5])
  put(px, 9, 3, red[5])

  # 4. Exposed Buttery Yellow Cheese Interior inside the V-shaped notch
  # Left cut face: runs from front-left (x=12, y=8..11) to center vertex (x=15, y=5..9)
  # Facing towards right/front-right (moderately lit / mid-bright yellow)
  left_face_cols = {
      12: (8, 11),
      13: (7, 10),
      14: (6, 9),
      15: (5, 9),
  }
  for x, (yt, yb) in left_face_cols.items():
    for y in range(yt, yb + 1):
      if y == yb:
        put(px, x, y, yellow[0])  # bottom dark outline against board
      elif x == 15:
        put(px, x, y, yellow[1])  # inner vertical crease of the wedge cut
      elif y == yt:
        put(px, x, y, yellow[4])  # bright top cut edge under red wax
      else:
        put(px, x, y, yellow[3] if x <= 13 else yellow[2])

  # Right cut face: runs from center vertex (x=16, y=6..9) out to front-right (x=21, y=8..10)
  # Facing towards front-left (directly catching top-left light -> brightest buttery yellow)
  right_face_cols = {
      16: (6, 9),
      17: (6, 9),
      18: (7, 10),
      19: (7, 10),
      20: (8, 10),
      21: (8, 10),
  }
  for x, (yt, yb) in right_face_cols.items():
    for y in range(yt, yb + 1):
      if y == yb:
        put(px, x, y, yellow[0])  # bottom outline
      elif x == 21:
        put(px, x, y, red[1])  # thin red wax rind edge on the right cut corner
      elif y == yt:
        put(px, x, y, yellow[5])  # creamy highlight along upper cut edge
      else:
        put(px, x, y, yellow[4] if y == yt + 1 else yellow[3])

  # Cheese holes (eyes) dotted across the buttery yellow faces
  # Hole 1 on left cut face: (13, 8)
  put(px, 13, 8, yellow[1])
  put(px, 13, 9, yellow[4])  # lower rim highlight of hole
  # Hole 2 on right cut face (upper): (17, 7) and (18, 7)
  put(px, 17, 7, yellow[1])
  put(px, 18, 7, yellow[2])
  put(px, 17, 8, yellow[5])
  # Hole 3 on right cut face (lower right): (19, 8)
  put(px, 19, 8, yellow[1])
  put(px, 19, 9, yellow[4])

  # Crumbs of yellow cheese sitting on the beech board in front of the notch
  put(px, 14, 11, yellow[4])
  put(px, 15, 11, yellow[2])
  put(px, 18, 11, yellow[5])
  put(px, 19, 11, yellow[3])
  put(px, 16, 12, yellow[3])

  return img


def draw_spice_cones():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  px = img.load()

  ink = PAL["ink"]
  floorwood = PAL["floorwood"]  # Rich hammered copper ramp
  yellow = PAL["yellow"]  # Saffron gold
  orange = PAL["orange"]  # Saffron threads / warm spice transition
  red = PAL["red"]  # Paprika rich red
  kuro = PAL["kuro"]  # Black pepper coarse dark gray/black
  cream = PAL["cream"]  # Bone scoop

  # Helper to draw a shallow copper dish + conical spice mound
  def draw_dish_and_cone(cx, cy_dish, rx, spice_type):
    # 1. Opaque contact shadow beneath dish
    hspan(px, cx - rx, cx + rx, cy_dish + 2, ink[1])
    hspan(px, cx - rx + 1, cx + rx - 1, cy_dish + 3, ink[0])

    # 2. Shallow copper dish (3/4 top-down visible rim and curved lower bowl)
    # Dish spans vertically from cy_dish - 2 (back rim) to cy_dish + 2 (bottom base)
    dish_rows = [
        (cy_dish - 1, rx - 1),
        (cy_dish, rx),
        (cy_dish + 1, rx - 1),
        (cy_dish + 2, rx - 3),
    ]
    for y, r in dish_rows:
      x0, x1 = cx - r, cx + r
      for x in range(x0, x1 + 1):
        if y == cy_dish + 2 or x == x0 or x == x1:
          put(px, x, y, floorwood[0])  # dark copper outline
        elif y == cy_dish + 1:
          # Lower copper belly with specular reflection on left
          if x < cx - 2:
            c = floorwood[3]
          elif x <= cx:
            c = floorwood[4]
          elif x < cx + 3:
            c = floorwood[2]
          else:
            c = floorwood[1]
          put(px, x, y, c)
        elif y == cy_dish:
          # Front copper rim catching light on top-left
          if x < cx - 2:
            c = floorwood[5]
          elif x <= cx + 1:
            c = floorwood[4]
          elif x < cx + 4:
            c = floorwood[3]
          else:
            c = floorwood[2]
          put(px, x, y, c)
        else:
          put(px, x, y, floorwood[1])

    # 3. Spice Cone rising from inside the dish (base at y = cy_dish, peak at cy_dish - 6)
    # Cone width narrows by ~1 px per step up
    cone_layers = [
        (cy_dish, rx - 1),
        (cy_dish - 1, rx - 1),
        (cy_dish - 2, rx - 2),
        (cy_dish - 3, rx - 3),
        (cy_dish - 4, rx - 4),
        (cy_dish - 5, 2),
        (cy_dish - 6, 1),
    ]

    for y, r in cone_layers:
      if r < 0:
        continue
      x0, x1 = cx - r, cx + r
      for x in range(x0, x1 + 1):
        is_outline = (
            (x == x0)
            or (x == x1)
            or (y == cy_dish - 6)
            or (y == cy_dish and (x <= x0 + 1 or x >= x1 - 1))
        )
        # Bottom edge where spice meets front copper dish rim
        is_base = (y == cy_dish) and (x0 < x < x1)

        if spice_type == "saffron":
          if is_outline:
            c = orange[1] if x < cx else yellow[0]
          elif is_base:
            c = yellow[2] if x < cx else yellow[1]
          else:
            # Top-left bright saffron gold, right side deeper orange-gold with thread texture
            if x < cx - 1:
              c = yellow[5] if (x + y) % 2 == 0 else yellow[4]
            elif x <= cx + 1:
              c = yellow[4] if (x + y) % 3 != 0 else orange[4]
            else:
              c = yellow[3] if (x + y) % 2 == 0 else orange[3]
          put(px, x, y, c)

        elif spice_type == "pepper":
          if is_outline:
            c = kuro[0]
          elif is_base:
            c = kuro[1]
          else:
            # Granular black pepper texture using kuro shades
            if x < cx - 1:
              c = kuro[5] if (x * 3 + y) % 3 == 0 else kuro[4]
            elif x <= cx + 1:
              c = kuro[4] if (x + y) % 2 == 0 else kuro[2]
            else:
              c = kuro[2] if (x + y) % 3 == 0 else kuro[1]
          put(px, x, y, c)

        elif spice_type == "paprika":
          if is_outline:
            c = red[0]
          elif is_base:
            c = red[2] if x < cx else red[1]
          else:
            if x < cx - 1:
              c = red[5] if (x + y) % 3 == 0 else red[4]
            elif x <= cx + 1:
              c = red[4] if (x + y) % 2 == 0 else red[3]
            else:
              c = red[2] if (x + y) % 2 == 0 else red[1]
          put(px, x, y, c)

    # Re-establish front copper dish lip in front of the cone base for 3/4 depth
    for x in range(cx - rx + 2, cx + rx - 1):
      if x < cx - 1:
        c = floorwood[5]
      elif x <= cx + 2:
        c = floorwood[4]
      else:
        c = floorwood[2]
      put(px, x, cy_dish + 1, c)
    hspan(px, cx - rx + 3, cx + rx - 3, cy_dish + 2, floorwood[0])

  # Draw back-left dish: Saffron (cx=7, cy_dish=8, rx=6)
  draw_dish_and_cone(7, 8, 6, "saffron")
  # Add a few distinct red-orange saffron threads on the golden mound
  put(px, 6, 4, orange[3])
  put(px, 8, 5, orange[2])
  put(px, 5, 6, orange[3])
  put(px, 9, 7, orange[2])

  # Draw back-right dish: Black Pepper (cx=24, cy_dish=8, rx=6)
  draw_dish_and_cone(24, 8, 6, "pepper")
  # Extra cracked peppercorn highlights
  put(px, 22, 4, kuro[6])
  put(px, 24, 5, kuro[5])
  put(px, 21, 6, kuro[6])
  put(px, 25, 7, kuro[4])

  # Draw front-center dish: Paprika (cx=15, cy_dish=12, rx=7)
  draw_dish_and_cone(15, 12, 7, "paprika")

  # Carve a distinct scooped notch in the front-right of the red paprika mound
  # Notch at x=15..19, y=7..10 exposing deeper shaded red hollow before placing bone scoop
  put(px, 15, 7, red[1])
  put(px, 16, 7, red[1])
  put(px, 15, 8, red[1])
  put(px, 16, 8, red[2])
  put(px, 17, 8, red[1])
  put(px, 15, 9, red[2])
  put(px, 16, 9, red[1])

  # Draw Bone Scoop cutting into the front red paprika mound (angled from front-right up-left into the notch)
  # Scoop bowl buried partially in paprika at (15..19, 8..11), handle extending out to (20..23, 11..13)
  scoop_pixels = [
      # Inner hollow / outline of bone scoop bowl inside the notch
      (16, 8, cream[0]),
      (17, 8, cream[0]),
      (18, 8, cream[0]),
      (16, 9, cream[5]),
      (17, 9, cream[3]),
      (18, 9, cream[4]),
      (19, 9, cream[0]),
      # Red paprika grains sitting inside the bone scoop bowl
      (17, 9, red[4]),
      # Lower rim of the scoop bowl
      (16, 10, cream[0]),
      (17, 10, cream[6]),
      (18, 10, cream[5]),
      (19, 10, cream[4]),
      (20, 10, cream[0]),
      # Bone handle extending down-right over the copper dish rim
      (18, 11, cream[0]),
      (19, 11, cream[6]),
      (20, 11, cream[5]),
      (21, 11, cream[0]),
      (19, 12, cream[0]),
      (20, 12, cream[5]),
      (21, 12, cream[4]),
      (22, 12, cream[0]),
      (21, 13, cream[0]),
      (22, 13, cream[3]),
      (23, 13, cream[0]),
  ]
  for x, y, col in scoop_pixels:
    put(px, x, y, col)

  return img


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  random.seed(42)

  sprites = {
      "fa-cheese-wheel": draw_cheese_wheel(),
      "fa-spice-cones": draw_spice_cones(),
  }

  for sprite_id, img in sprites.items():
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    verify_and_save(img, out_path)


if __name__ == "__main__":
  main()