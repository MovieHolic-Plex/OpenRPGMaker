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
    "straw": [
        "#3c3020",
        "#5f5230",
        "#857644",
        "#aa9c5c",
        "#cabe7c",
        "#e4dca4",
    ],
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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp
}


def set_px(img, x, y, color):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
  if x1 > x2:
    x1, x2 = x2, x1
  for x in range(x1, x2 + 1):
    set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
  if y1 > y2:
    y1, y2 = y2, y1
  for y in range(y1, y2 + 1):
    set_px(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
  draw = ImageDraw.Draw(img)
  draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  opaque_count = 0
  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      x = idx % expected_size[0]
      y = idx // expected_size[0]
      raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
    if a == 255:
      opaque_count += 1
      if (r, g, b) not in VALID_RGBS:
        x = idx % expected_size[0]
        y = idx // expected_size[0]
        raise ValueError(
            f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
        )
  if opaque_count == 0:
    raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_copper_bath_chair():
  """fa-copper-bath-chair: 32x32 px.

  A single hammered copper sheet curves from a low bath seat into a scalloped
  back, with two broad sled feet visible underneath.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  C = PAL["orange"]  # 0..5 hammered copper ramp
  W = PAL["wood"]  # 0..6 dark wood broad sled runners
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["asphalt"][1]

  # 1. Soft opaque contact shadow under the two broad sleds and low seat
  hline(img, 5, 27, 27, SH1)
  hline(img, 6, 26, 26, SH0)
  rect_fill(img, 5, 28, 12, 29, SH1)
  hline(img, 6, 11, 30, SH1)
  rect_fill(img, 6, 28, 11, 29, SH0)

  rect_fill(img, 20, 28, 27, 29, SH1)
  hline(img, 21, 26, 30, SH1)
  rect_fill(img, 21, 28, 26, 29, SH0)

  hline(img, 12, 19, 27, SH0)
  hline(img, 12, 19, 28, SH1)

  # 2. Rear/side glimpses of broad sled runners beneath the low seat sides
  vline(img, 3, 21, 24, W[0])
  vline(img, 4, 22, 25, W[2])
  vline(img, 28, 21, 24, W[0])
  vline(img, 27, 22, 25, W[1])

  # 3. Two broad sled feet visible underneath (left x=5..11, right x=20..26, y=25..29)
  # Recessed cross-stretcher shadow between sleds
  hline(img, 12, 19, 25, W[0])
  hline(img, 12, 19, 26, SH0)

  # Left broad sled foot (7 px wide, upturned curved sled toe)
  left_sled = {
      25: [W[0], W[2], W[2], W[2], W[1], W[1], W[0]],
      26: [W[0], W[5], W[4], W[4], W[3], W[3], W[0]],
      27: [W[0], W[6], W[5], W[5], W[4], W[3], W[0]],
      28: [W[0], W[3], W[3], W[2], W[2], W[1], W[0]],
  }
  for y, row in left_sled.items():
    for dx, col in enumerate(row):
      set_px(img, 5 + dx, y, col)
  hline(img, 6, 10, 29, W[0])

  # Right broad sled foot (7 px wide, shaded slightly darker on right)
  right_sled = {
      25: [W[0], W[1], W[1], W[1], W[1], W[1], W[0]],
      26: [W[0], W[4], W[4], W[3], W[3], W[2], W[0]],
      27: [W[0], W[5], W[5], W[4], W[3], W[2], W[0]],
      28: [W[0], W[2], W[2], W[2], W[1], W[1], W[0]],
  }
  for y, row in right_sled.items():
    for dx, col in enumerate(row):
      set_px(img, 20 + dx, y, col)
  hline(img, 21, 25, 29, W[0])

  # 4. Single hammered copper sheet: scalloped back (y=2..12)
  # 3 symmetric rounded scallops across x=5..26
  y_top = {
      5: 5,
      6: 4,
      7: 3,
      8: 3,
      9: 3,
      10: 4,
      11: 5,
      12: 4,
      13: 3,
      14: 2,
      15: 2,
      16: 2,
      17: 2,
      18: 3,
      19: 4,
      20: 5,
      21: 4,
      22: 3,
      23: 3,
      24: 3,
      25: 4,
      26: 5,
  }

  for x in range(5, 27):
    yt = y_top[x]
    set_px(img, x, yt, C[0])
    if x in (5, 26):
      vline(img, x, yt, 12, C[0])
      continue

    # Rolled top edge of the scalloped copper sheet (3/4 top thickness)
    if x in (6, 7, 8, 9, 12, 13, 14, 15, 16, 21, 22, 23):
      set_px(img, x, yt + 1, C[5])
    else:
      set_px(img, x, yt + 1, C[4])

    # Backrest front face base gradient before hammered facets
    for y in range(yt + 2, 13):
      if x == 6:
        col = C[5] if y <= 9 else C[4]
      elif x == 25:
        col = C[2] if y <= 8 else C[1]
      elif x < 11:
        col = C[4] if y <= 9 else C[3]
      elif x == 11:
        # Scallop valley flute crease
        col = C[2] if y >= 7 else C[3]
      elif x == 12:
        col = C[4] if y <= 10 else C[3]
      elif x < 20:
        col = C[3] if (x + y < 25) else C[2]
      elif x == 20:
        # Right scallop valley flute crease
        col = C[1] if y >= 8 else C[2]
      else:
        col = C[3] if (x == 21 and y <= 9) else C[2]
      set_px(img, x, y, col)

  # Hammered planishing dimples on backrest
  back_dimples = [
      (7, 6, C[5]),
      (8, 6, C[5]),
      (9, 7, C[3]),
      (8, 9, C[3]),
      (9, 10, C[4]),
      (7, 11, C[4]),
      (14, 4, C[5]),
      (15, 4, C[5]),
      (13, 6, C[4]),
      (14, 6, C[4]),
      (16, 6, C[4]),
      (17, 7, C[2]),
      (14, 8, C[4]),
      (15, 9, C[2]),
      (17, 9, C[3]),
      (13, 10, C[3]),
      (16, 11, C[3]),
      (18, 10, C[2]),
      (22, 6, C[4]),
      (23, 6, C[3]),
      (22, 8, C[3]),
      (24, 8, C[1]),
      (23, 10, C[3]),
      (24, 11, C[1]),
  ]
  for x, y, col in back_dimples:
    set_px(img, x, y, col)

  # 5. Smooth continuous cove bend (y=13..14, flaring smoothly to x=4..27)
  for y in (13, 14):
    set_px(img, 4, y, C[0])
    set_px(img, 27, y, C[0])
    set_px(img, 5, y, C[4] if y == 13 else C[5])
    set_px(img, 26, y, C[1])

  # Cove inner shadow showing smooth curve of one continuous metal sheet
  for x in range(6, 26):
    c13 = C[2] if x < 15 else C[1]
    if x in (8, 9, 14, 15):
      c13 = C[3] if x < 12 else C[2]
    set_px(img, x, 13, c13)

    c14 = C[3] if x < 16 else C[2]
    if x in (7, 8, 12, 13):
      c14 = C[4]
    elif x in (21, 22):
      c14 = C[1]
    set_px(img, x, 14, c14)

  # 6. Low bath seat top plane (y=15..20, x=4..27 — clear 3/4 top plane)
  for y in range(15, 21):
    set_px(img, 4, y, C[0])
    set_px(img, 27, y, C[0])
    set_px(img, 5, y, C[5])
    set_px(img, 26, y, C[2])
    for x in range(6, 26):
      # Shallow ergonomic dish in seat center + top-left lighting
      in_dish = 11 <= x <= 20 and 16 <= y <= 19
      if x <= 11:
        base = C[4]
      elif x <= 19:
        base = C[3] if in_dish else C[4]
      else:
        base = C[3] if y >= 18 else C[2]
      set_px(img, x, y, base)

  # Staggered hammered copper facets across the horizontal seat plane
  seat_facets = [
      (6, 15, C[5]),
      (7, 15, C[5]),
      (10, 15, C[5]),
      (11, 15, C[4]),
      (15, 15, C[4]),
      (19, 15, C[3]),
      (8, 16, C[5]),
      (9, 16, C[5]),
      (13, 16, C[4]),
      (14, 16, C[4]),
      (17, 16, C[2]),
      (22, 16, C[3]),
      (6, 17, C[5]),
      (10, 17, C[3]),
      (12, 17, C[3]),
      (15, 17, C[4]),
      (16, 17, C[4]),
      (20, 17, C[2]),
      (24, 17, C[3]),
      (7, 18, C[5]),
      (8, 18, C[5]),
      (11, 18, C[4]),
      (14, 18, C[2]),
      (18, 18, C[3]),
      (21, 18, C[3]),
      (22, 18, C[3]),
      (6, 19, C[5]),
      (9, 19, C[4]),
      (12, 19, C[4]),
      (13, 19, C[4]),
      (17, 19, C[4]),
      (20, 19, C[2]),
      (24, 19, C[2]),
      (7, 20, C[5]),
      (8, 20, C[5]),
      (11, 20, C[5]),
      (15, 20, C[4]),
      (16, 20, C[4]),
      (19, 20, C[3]),
      (23, 20, C[3]),
  ]
  for x, y, col in seat_facets:
    set_px(img, x, y, col)

  # 7. Waterfall front curved apron / lip of the copper sheet (y=21..24)
  # y=21: bright specular front knuckle
  set_px(img, 4, 21, C[0])
  set_px(img, 27, 21, C[0])
  for x in range(5, 26):
    if x <= 17:
      col = C[4] if x in (10, 15) else C[5]
    else:
      col = C[3] if x == 22 else C[4]
    set_px(img, x, 21, col)
  set_px(img, 26, 21, C[2])

  # y=22: upper front curved apron
  set_px(img, 4, 22, C[0])
  set_px(img, 27, 22, C[0])
  for x in range(5, 26):
    if x <= 14:
      col = C[4] if x in (6, 7, 11, 12) else C[3]
    else:
      col = C[3] if x in (16, 17, 21) else C[2]
    set_px(img, x, 22, col)
  set_px(img, 26, 22, C[1])

  # y=23: lower curved copper lip
  set_px(img, 4, 23, C[0])
  set_px(img, 27, 23, C[0])
  for x in range(5, 27):
    col = C[2] if x <= 13 else C[1]
    if x in (7, 11):
      col = C[3]
    set_px(img, x, 23, col)

  # y=24: crisp dark copper bottom outline sitting over the sled runners
  hline(img, 5, 26, 24, C[0])

  return img


def draw_iron_frying_pan_stack():
  """fa-iron-frying-pan-stack: 32x16 px.

  Three wide black skillets nest on the floor with their thick handles fanned to
  one side and a bright worn rim around the upper pan.
  """
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  K = PAL["kuro"]  # 0..7 black cast iron to bright worn silver-iron rim
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["asphalt"][1]

  # 1. Soft opaque contact shadow on the floor under bottom pan and lowest handle
  hline(img, 3, 19, 13, SH1)
  hline(img, 4, 18, 14, SH1)
  hline(img, 7, 15, 15, SH1)
  hline(img, 5, 17, 13, SH0)
  hline(img, 6, 16, 14, SH0)

  hline(img, 20, 28, 14, SH0)
  hline(img, 23, 29, 15, SH1)

  # 2. Bottom Skillet (Pan 1) + Bottom Fanned Handle (angled down-right)
  # Bottom handle (x=18..29, y=10..14)
  for x in range(18, 22):
    set_px(img, x, 10, K[0])
    set_px(img, x, 11, K[4])
    set_px(img, x, 12, K[2])
    set_px(img, x, 13, K[0])
  for x in range(22, 26):
    set_px(img, x, 11, K[0])
    set_px(img, x, 12, K[4] if x <= 23 else K[3])
    set_px(img, x, 13, K[1])
    set_px(img, x, 14, K[0])
  for x in range(26, 29):
    set_px(img, x, 11, K[0])
    set_px(img, x, 12, K[0] if x == 27 else K[3])  # hanging eye at x=27
    set_px(img, x, 13, K[2])
    set_px(img, x, 14, K[0])
  vline(img, 29, 12, 13, K[0])

  # Bottom skillet bowl wall (x=2..19, y=10..14)
  hline(img, 6, 15, 14, K[0])
  hline(img, 4, 5, 13, K[0])
  hline(img, 16, 17, 13, K[0])
  hline(img, 6, 9, 13, K[2])
  hline(img, 10, 15, 13, K[1])

  hline(img, 2, 3, 12, K[0])
  hline(img, 18, 19, 12, K[0])
  hline(img, 4, 7, 12, K[3])
  hline(img, 8, 12, 12, K[2])
  hline(img, 13, 17, 12, K[1])

  set_px(img, 2, 11, K[0])
  hline(img, 3, 6, 11, K[4])  # Pan 1 rim glint
  hline(img, 7, 17, 11, K[2])
  set_px(img, 18, 11, K[3])
  set_px(img, 19, 11, K[4])

  # 3. Middle Skillet (Pan 2) + Middle Fanned Handle (straight right)
  # Middle handle (x=19..30, y=6..9) - separated from bottom handle at y=10
  for x in range(19, 30):
    set_px(img, x, 6, K[0])
    if x == 28:
      set_px(img, x, 7, K[0])  # hanging eye
    else:
      set_px(img, x, 7, K[5] if x <= 23 else K[4])
    set_px(img, x, 8, K[2] if x != 27 else K[1])
    set_px(img, x, 9, K[0])
  vline(img, 30, 7, 8, K[0])

  # Middle skillet bowl wall (x=2..19, y=8..11)
  hline(img, 6, 15, 11, K[0])
  hline(img, 4, 5, 10, K[0])
  hline(img, 16, 17, 10, K[0])
  hline(img, 6, 9, 10, K[3])
  hline(img, 10, 13, 10, K[2])
  hline(img, 14, 15, 10, K[1])

  hline(img, 2, 3, 9, K[0])
  hline(img, 18, 19, 9, K[0])
  hline(img, 4, 7, 9, K[4])
  hline(img, 8, 12, 9, K[3])
  hline(img, 13, 17, 9, K[1])

  set_px(img, 2, 8, K[0])
  hline(img, 3, 6, 8, K[5])  # Pan 2 rim glint
  hline(img, 7, 17, 8, K[2])
  set_px(img, 18, 8, K[3])
  set_px(img, 19, 8, K[4])

  # 4. Upper Skillet (Pan 3) + Top Fanned Handle (angled up-right)
  # Top handle (x=18..29, y=1..5) - separated from middle handle at y=5
  for x in range(19, 22):
    set_px(img, x, 2, K[0])
    set_px(img, x, 3, K[6] if x <= 20 else K[5])
    set_px(img, x, 4, K[2])
    set_px(img, x, 5, K[0])
  for x in range(22, 26):
    if x == 22:
      set_px(img, 22, 2, K[0])
      set_px(img, 22, 3, K[5])
      set_px(img, 22, 4, K[2])
      set_px(img, 22, 5, K[0])
    else:
      set_px(img, x, 1, K[0])
      set_px(img, x, 2, K[5])
      set_px(img, x, 3, K[3])
      set_px(img, x, 4, K[0])
  for x in range(26, 29):
    set_px(img, x, 1, K[0])
    set_px(img, x, 2, K[0] if x == 27 else K[4])  # hanging eye
    set_px(img, x, 3, K[2])
    set_px(img, x, 4, K[0])
  vline(img, 29, 2, 3, K[0])

  # Upper skillet exterior wall overlapping Pan 2 (x=2..19, y=1..9)
  hline(img, 6, 15, 9, K[0])
  hline(img, 4, 5, 8, K[0])
  hline(img, 16, 17, 8, K[0])
  hline(img, 6, 9, 8, K[3])
  hline(img, 10, 13, 8, K[2])
  hline(img, 14, 15, 8, K[1])

  hline(img, 2, 3, 7, K[0])
  set_px(img, 18, 7, K[0])
  hline(img, 4, 5, 7, K[4])
  hline(img, 16, 17, 7, K[1])

  set_px(img, 2, 6, K[0])
  set_px(img, 3, 6, K[4])
  set_px(img, 18, 6, K[1])
  set_px(img, 19, 6, K[0])

  # Upper skillet top/side outer outline
  hline(img, 6, 15, 1, K[0])
  hline(img, 4, 5, 2, K[0])
  hline(img, 16, 17, 2, K[0])
  hline(img, 2, 3, 3, K[0])
  set_px(img, 18, 3, K[0])
  vline(img, 2, 4, 5, K[0])
  set_px(img, 19, 4, K[3])
  set_px(img, 19, 5, K[1])

  # Bright worn metallic rim encircling the upper pan (x=3..18, y=2..7)
  hline(img, 6, 10, 2, K[7])
  hline(img, 11, 15, 2, K[6])
  hline(img, 4, 5, 3, K[7])
  hline(img, 16, 17, 3, K[6])
  set_px(img, 3, 4, K[7])
  set_px(img, 18, 4, K[6])
  set_px(img, 3, 5, K[7])
  set_px(img, 18, 5, K[5])
  hline(img, 4, 5, 6, K[7])
  hline(img, 16, 17, 6, K[5])
  hline(img, 6, 9, 7, K[7])
  hline(img, 10, 13, 7, K[6])
  hline(img, 14, 15, 7, K[5])

  # Seasoned dark cast-iron interior bowl of the upper pan (x=4..17, y=3..6)
  hline(img, 6, 11, 3, K[0])
  hline(img, 12, 15, 3, K[1])

  hline(img, 4, 5, 4, K[0])
  hline(img, 6, 8, 4, K[1])
  hline(img, 9, 14, 4, K[2])
  hline(img, 15, 17, 4, K[3])

  hline(img, 4, 5, 5, K[1])
  hline(img, 6, 10, 5, K[2])
  hline(img, 11, 14, 5, K[3])
  hline(img, 15, 17, 5, K[4])

  hline(img, 6, 9, 6, K[1])
  hline(img, 10, 13, 6, K[2])
  hline(img, 14, 15, 6, K[3])

  return img


def _draw_kettle_helmet(img, cx, variant):
  """Draws one brim-down open-faced iron kettle helmet centered at cx (width 13px)

  with a prominent raised center ridge catching a narrow silver highlight.
  """
  S = PAL["steel"]  # 0..6 forged iron to bright narrow silver highlight
  W = PAL["wood"]

  # Cast shadow from brim onto wooden rack slats underneath/bottom-right
  shadow_pts = [
      (-1, 22),
      (0, 22),
      (1, 22),
      (2, 22),
      (3, 22),
      (3, 21),
      (4, 21),
      (5, 21),
      (5, 20),
      (6, 20),
      (6, 19),
  ]
  for dx, sy in shadow_pts:
    cur = img.getpixel((cx + dx, sy))
    if cur in (W[3], W[4], W[5], W[6]):
      set_px(img, cx + dx, sy, W[2] if cur in (W[5], W[6]) else W[1])

  # 1. Wide downward-sloping flared kettle brim (dx=-6..+6, y=14..21)
  # y=14: back arc peeking behind dome
  set_px(img, cx - 5, 14, S[0])
  set_px(img, cx + 5, 14, S[0])

  # y=15
  set_px(img, cx - 6, 15, S[0])
  set_px(img, cx - 5, 15, S[5])
  set_px(img, cx + 5, 15, S[2])
  set_px(img, cx + 6, 15, S[0])

  # y=16
  set_px(img, cx - 6, 16, S[0])
  set_px(img, cx - 5, 16, S[5])
  set_px(img, cx - 4, 16, S[4])
  set_px(img, cx + 4, 16, S[2])
  set_px(img, cx + 5, 16, S[1])
  set_px(img, cx + 6, 16, S[0])

  # y=17
  row17 = [
      S[0],
      S[5] if variant == 0 else S[4],
      S[4],
      S[4],
      S[3],
      S[3],
      S[5],
      S[1],
      S[2],
      S[2],
      S[1] if variant == 2 else S[2],
      S[1],
      S[0],
  ]
  for i, col in enumerate(row17):
    set_px(img, cx - 6 + i, 17, col)

  # y=18 (front slope of brim with center ridge spine catching silver highlight)
  row18 = [
      S[0],
      S[5],
      S[4],
      S[4],
      S[3],
      S[3],
      S[6],
      S[1],
      S[2],
      S[2],
      S[1] if variant == 2 else S[2],
      S[1],
      S[0],
  ]
  for i, col in enumerate(row18):
    set_px(img, cx - 6 + i, 18, col)

  # y=19
  row19 = [
      S[0],
      S[5],
      S[4],
      S[4],
      S[3],
      S[6],
      S[1],
      S[2],
      S[2],
      S[3],
      S[0],
  ]
  for i, col in enumerate(row19):
    set_px(img, cx - 5 + i, 19, col)

  # y=20
  row20 = [S[0], S[0], S[5], S[4], S[5], S[2], S[3], S[0], S[0]]
  for i, col in enumerate(row20):
    set_px(img, cx - 4 + i, 20, col)

  # y=21: front brim outline resting brim-down on rack
  hline(img, cx - 2, cx + 2, 21, S[0])

  # 2. Forged iron skull dome + raised center ridge (dx=-4..+4, y=4..16)
  # y=4: raised ridge crown outline protruding 1px at peak
  hline(img, cx - 1, cx + 1, 4, S[0])

  # y=5
  for dx, col in [
      (-2, S[0]),
      (-1, S[4]),
      (0, S[5]),
      (1, S[1]),
      (2, S[0]),
  ]:
    set_px(img, cx + dx, 5, col)

  # y=6
  for dx, col in [
      (-3, S[0]),
      (-2, S[4]),
      (-1, S[4]),
      (0, S[6]),
      (1, S[1]),
      (2, S[2]),
      (3, S[0]),
  ]:
    set_px(img, cx + dx, 6, col)

  # y=7..13: dome walls + narrow 1px silver highlight (S[6]) along dx=0
  for y in range(7, 14):
    set_px(img, cx - 4, y, S[0])
    set_px(img, cx + 4, y, S[0])

    # Left lit half of dome (dx=-3..-1), keeping dx=-1 at S[4]/S[3] so S[6] ridge stays razor-narrow
    if y in (7, 8):
      c_m3 = S[4]
      c_m2 = S[5] if (y == 7 or variant == 0) else S[4]
      c_m1 = S[4]
    elif y in (9, 10):
      c_m3 = S[4]
      c_m2 = S[4]
      c_m1 = S[4] if y == 9 else S[3]
    else:
      c_m3 = S[4] if y == 11 else S[3]
      c_m2 = S[2] if (variant == 1 and y == 12) else S[3]
      c_m1 = S[3]

    set_px(img, cx - 3, y, c_m3)
    set_px(img, cx - 2, y, c_m2)
    set_px(img, cx - 1, y, c_m1)

    # Raised center ridge catching narrow silver highlight + right ridge shadow
    set_px(img, cx, y, S[6])
    set_px(img, cx + 1, y, S[1])

    # Right shaded half of dome (dx=+2..+3)
    c_p2 = S[2] if y <= 12 else S[1]
    c_p3 = S[2] if y == 12 else S[1]
    set_px(img, cx + 2, y, c_p2)
    set_px(img, cx + 3, y, c_p3)

  # y=14: dome base band with forged rivets at dx=-3 and dx=+2
  dome14 = [S[2], S[5], S[3], S[3], S[6], S[1], S[4], S[1], S[1]]
  for i, col in enumerate(dome14):
    set_px(img, cx - 4 + i, 14, col)

  # y=15: recessed dome-to-brim junction crease
  dome15 = [S[2], S[2], S[2], S[6], S[1], S[1], S[1]]
  for i, col in enumerate(dome15):
    set_px(img, cx - 3 + i, 15, col)

  # y=16: front brow crease bridging ridge onto front brim
  dome16 = [S[2], S[2], S[5], S[1], S[1]]
  for i, col in enumerate(dome16):
    set_px(img, cx - 2 + i, 16, col)


def draw_helmet_cooling_rack():
  """fa-helmet-cooling-rack: 48x32 px.

  Three open-faced iron kettle helmets sit brim-down on a low slatted rack,
  their raised center ridges catching narrow silver highlights.
  """
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  W = PAL["wood"]  # 0..6 low slatted timber cooling rack
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["asphalt"][1]

  # 1. Soft opaque contact shadow under the low rack and its three leg pairs
  rect_fill(img, 3, 27, 46, 29, SH1)
  hline(img, 4, 45, 27, SH0)

  for lx in (3, 22, 41):
    rect_fill(img, lx, 28, lx + 5, 29, SH0)
    hline(img, lx + 1, lx + 4, 30, SH1)
    hline(img, lx + 1, lx + 3, 29, SH0)

  # 2. Low slatted wooden rack (x=2..46, y=13..29)
  # Back & side frame outlines
  hline(img, 3, 45, 13, W[0])
  vline(img, 2, 14, 28, W[0])
  vline(img, 46, 14, 28, W[0])

  # 4 horizontal lengthwise slats with 1px dark open slots between them
  # Slat 1 (y=14..15)
  for x in range(3, 46):
    set_px(img, x, 14, W[5] if x <= 26 else W[4])
    set_px(img, x, 15, W[4] if x <= 26 else W[3])
  hline(img, 4, 8, 14, W[6])

  # Slot 1 (y=16) - dark gap with cross-bearers peeking underneath
  hline(img, 3, 45, 16, W[0])
  for bx in (3, 4, 23, 24, 25, 44, 45):
    set_px(img, bx, 16, W[2])

  # Slat 2 (y=17..18)
  for x in range(3, 46):
    set_px(img, x, 17, W[5] if x <= 28 else W[4])
    set_px(img, x, 18, W[4] if x <= 28 else W[3])

  # Slot 2 (y=19)
  hline(img, 3, 45, 19, W[0])
  for bx in (3, 4, 23, 24, 25, 44, 45):
    set_px(img, bx, 19, W[2])

  # Slat 3 (y=20..21)
  for x in range(3, 46):
    set_px(img, x, 20, W[5] if x <= 30 else W[4])
    set_px(img, x, 21, W[4] if x <= 30 else W[3])
  hline(img, 3, 7, 20, W[6])

  # Slot 3 (y=22)
  hline(img, 3, 45, 22, W[0])
  for bx in (3, 4, 23, 24, 25, 44, 45):
    set_px(img, bx, 22, W[2])

  # Slat 4 (front slat top at y=23 + front rail thickness at y=24..26)
  for x in range(3, 46):
    if x <= 16:
      c23 = W[6]
    elif x <= 35:
      c23 = W[5]
    else:
      c23 = W[4]
    set_px(img, x, 23, c23)
    set_px(img, x, 24, W[3] if x <= 25 else W[2])
    set_px(img, x, 25, W[2] if x <= 20 else W[1])
  hline(img, 3, 45, 26, W[0])

  # Subtle wood grain & joinery pegs along the visible slats and front rail
  for px_x in (4, 24, 44):
    set_px(img, px_x, 24, W[5])
  for gx, gy, gc in [
      (16, 23, W[4]),
      (17, 23, W[6]),
      (31, 23, W[4]),
      (10, 24, W[2]),
      (11, 24, W[2]),
      (33, 24, W[1]),
      (34, 24, W[1]),
  ]:
    set_px(img, gx, gy, gc)

  # Three short sturdy legs under the cross-bearers (left, center, right)
  leg_specs = [
      (2, [W[0], W[4], W[3], W[2], W[0]]),
      (22, [W[0], W[3], W[3], W[1], W[0]]),
      (42, [W[0], W[3], W[2], W[1], W[0]]),
  ]
  for lx, cols in leg_specs:
    for y in (27, 28):
      for i, col in enumerate(cols):
        set_px(img, lx + i, y, col)
    hline(img, lx + 1, lx + 3, 29, W[0])

  # 3. Three open-faced iron kettle helmets sitting brim-down at cx = 10, 24, 38
  for idx, cx in enumerate((10, 24, 38)):
    _draw_kettle_helmet(img, cx, variant=idx)

  return img


def main():
  random.seed(2026)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-copper-bath-chair", (32, 32), draw_copper_bath_chair()),
      ("fa-iron-frying-pan-stack", (32, 16), draw_iron_frying_pan_stack()),
      ("fa-helmet-cooling-rack", (48, 32), draw_helmet_cooling_rack()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()