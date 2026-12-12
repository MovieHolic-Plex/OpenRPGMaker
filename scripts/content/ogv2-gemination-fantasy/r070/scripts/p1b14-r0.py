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
  return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((int(x), int(y)), color)


def hspan(img, x0, x1, y, color):
  for x in range(int(x0), int(x1) + 1):
    px(img, x, y, color)


def vspan(img, x, y0, y1, color):
  for y in range(int(y0), int(y1) + 1):
    px(img, x, y, color)


def dist_to_segment(px_x, px_y, ax, ay, bx, by):
  vx, vy = bx - ax, by - ay
  wx, wy = px_x - ax, px_y - ay
  c1 = vx * wx + vy * wy
  if c1 <= 0:
    return math.hypot(px_x - ax, px_y - ay), 0.0
  c2 = vx * vx + vy * vy
  if c2 <= c1:
    return math.hypot(px_x - bx, px_y - by), 1.0
  t = c1 / c2
  proj_x = ax + t * vx
  proj_y = ay + t * vy
  return math.hypot(px_x - proj_x, px_y - proj_y), t


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size must be {expected_size}, got {img.size}"
    )
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
        )


def build_split_loaf_salt_caddy():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  ink = PAL["ink"]
  wood = PAL["wood"]
  cha = PAL["cha"]
  cream = PAL["cream"]
  white = PAL["white"]

  # 1. Soft opaque contact shadow under shared base
  hspan(img, 3, 28, 15, ink[0])
  px(img, 2, 15, ink[1])
  px(img, 29, 15, ink[1])
  px(img, 1, 14, ink[1])
  px(img, 30, 14, ink[1])

  # 2. Shared flat brown stoneware base (x=1..30, y=10..14)
  hspan(img, 3, 28, 10, wood[0])
  px(img, 2, 11, wood[0])
  px(img, 29, 11, wood[0])
  for x in range(3, 29):
    if x < 12:
      px(img, x, 11, wood[5])
    elif x < 21:
      px(img, x, 11, wood[4])
    else:
      px(img, x, 11, wood[3])

  # Front rim highlight & 3D thickness of flat base
  px(img, 1, 12, wood[0])
  px(img, 30, 12, wood[0])
  for x in range(2, 30):
    if x < 9:
      px(img, x, 12, wood[6])
    elif x < 18:
      px(img, x, 12, wood[5])
    elif x < 25:
      px(img, x, 12, wood[4])
    else:
      px(img, x, 12, wood[3])

  px(img, 1, 13, wood[0])
  px(img, 30, 13, wood[0])
  for x in range(2, 30):
    if x < 9:
      px(img, x, 13, wood[3])
    elif x < 21:
      px(img, x, 13, wood[2])
    else:
      px(img, x, 13, wood[1])

  hspan(img, 2, 29, 14, wood[0])

  # 3. Left Half: Chunky hollow brown ceramic loaf half full of white salt (x=2..15, y=2..12)
  # Front ceramic crust body (y=7..12)
  hspan(img, 4, 13, 12, cha[0])
  px(img, 3, 11, cha[0])
  px(img, 14, 11, cha[0])
  for y in range(8, 12):
    px(img, 3, y, cha[0])
    px(img, 14, y, cha[0])
    for x in range(4, 14):
      if y == 11:
        col = cha[3] if x < 8 else (cha[2] if x < 11 else cha[1])
      else:
        if x == 4:
          col = cha[4]
        elif x in (5, 6):
          col = cha[6]
        elif x in (7, 8):
          col = cha[5]
        elif x == 9:
          # Subtle sculpted loaf crease
          col = cha[3] if y >= 9 else cha[5]
        elif x in (10, 11):
          col = cha[4]
        elif x == 12:
          col = cha[3]
        else:
          col = cha[2]
      px(img, x, y, col)

  # Glossy ceramic highlight on left loaf front
  px(img, 5, 8, cha[7])
  px(img, 6, 8, cha[7])
  px(img, 5, 9, cha[7])

  # Top 3/4 cut-loaf biscuit ceramic rim (x=2..15, y=4..7) with loaf-ear overhang
  hspan(img, 3, 14, 4, cha[0])
  for y in (5, 6):
    px(img, 2, y, cha[0])
    px(img, 15, y, cha[0])
    px(img, 3, y, cream[4])
    px(img, 14, y, cream[2])
  px(img, 3, 7, cha[0])
  px(img, 14, 7, cha[0])
  for x in range(4, 14):
    if x < 9:
      px(img, x, 7, cream[5])
    elif x < 12:
      px(img, x, 7, cream[4])
    else:
      px(img, x, 7, cream[2])
  # Transition bevel under front ceramic rim
  for x in range(4, 14):
    if x < 7:
      px(img, x, 8, cha[6])
    elif x < 11:
      px(img, x, 8, cha[5])
    else:
      px(img, x, 8, cha[3])

  # Heaped crystalline white salt mound inside the hollow left loaf (y=2..6, x=4..13)
  hspan(img, 7, 10, 2, white[0])
  px(img, 5, 3, white[0])
  px(img, 6, 3, white[0])
  px(img, 7, 3, white[6])
  px(img, 8, 3, white[6])
  px(img, 9, 3, white[5])
  px(img, 10, 3, white[4])
  px(img, 11, 3, white[0])
  px(img, 12, 3, white[0])

  salt_rows = {
      4: [
          (4, cream[3]),
          (5, white[5]),
          (6, white[6]),
          (7, white[6]),
          (8, white[4]),
          (9, white[6]),
          (10, white[5]),
          (11, white[4]),
          (12, white[2]),
          (13, cream[2]),
      ],
      5: [
          (4, white[3]),
          (5, white[6]),
          (6, white[5]),
          (7, white[6]),
          (8, white[5]),
          (9, white[4]),
          (10, white[3]),
          (11, white[6]),
          (12, white[3]),
          (13, white[2]),
      ],
      6: [
          (4, cream[4]),
          (5, white[4]),
          (6, white[5]),
          (7, white[5]),
          (8, white[4]),
          (9, white[5]),
          (10, white[4]),
          (11, white[3]),
          (12, white[2]),
          (13, cream[2]),
      ],
  }
  for y, entries in salt_rows.items():
    for x, c in entries:
      px(img, x, y, c)

  # 4. Right Half: Chunky brown ceramic loaf half tipped back to show its ridged crust (x=16..29, y=1..12)
  # Resting base contact & angled biscuit-ceramic underside cut rim (y=10..12)
  hspan(img, 18, 27, 12, cha[0])
  px(img, 17, 11, cha[0])
  px(img, 28, 11, cha[0])
  for x in range(18, 28):
    if x < 22:
      px(img, x, 11, cream[4])
    elif x < 25:
      px(img, x, 11, cream[3])
    else:
      px(img, x, 11, cream[1])
  px(img, 17, 10, cha[0])
  px(img, 28, 10, cha[0])
  for x in range(18, 28):
    if x < 22:
      px(img, x, 10, cream[5])
    elif x < 25:
      px(img, x, 10, cream[4])
    else:
      px(img, x, 10, cream[2])

  # Domed back crust with 4 puffed loaf segments and 3 curved transverse ridges (y=1..9)
  # Arch curve lifts center columns (x=20..25) by 1px for true 3D rounded loaf volume
  for x in range(16, 30):
    arch = -1 if 20 <= x <= 25 else 0
    # Horizontal cylindrical shading from top-left light (x=17..28)
    if x <= 18:
      c_hi, c_mid, c_groove = cha[5], cha[4], cha[2]
    elif x <= 21:
      c_hi, c_mid, c_groove = cha[7], cha[6], cha[2]
    elif x <= 24:
      c_hi, c_mid, c_groove = cha[6], cha[5], cha[1]
    elif x <= 26:
      c_hi, c_mid, c_groove = cha[4], cha[3], cha[1]
    else:
      c_hi, c_mid, c_groove = cha[3], cha[2], cha[1]

    if 18 <= x <= 27:
      # Top crown ridge 1
      y_top = 2 + arch
      px(img, x, y_top - 1, cha[0])
      px(img, x, y_top, c_hi if x not in (18, 27) else cha[0])
      # Groove 1
      px(img, x, 3 + arch, c_groove)
      # Puff ridge 2
      px(img, x, 4 + arch, c_hi)
      px(img, x, 5 + arch, c_mid)
      # Groove 2
      px(img, x, 6 + arch, c_groove)
      # Puff ridge 3
      px(img, x, 7 + arch, c_hi)
      px(img, x, 8 + arch, c_mid)
      # Groove 3 & front brow above cut rim
      if arch == -1:
        px(img, x, 8, c_groove)
        px(img, x, 9, c_hi)
      else:
        px(img, x, 9, c_mid)

  # Scalloped outer side silhouette of the ridged loaf (x=16..17 on left, x=28..29 on right)
  for y in (2, 3, 6, 9):
    px(img, 17, y, cha[0])
    px(img, 28, y, cha[0])
  for y in (4, 5, 7, 8):
    px(img, 16, y, cha[0])
    px(img, 17, y, cha[5] if y in (4, 7) else cha[4])
    px(img, 28, y, cha[2] if y in (4, 7) else cha[1])
    px(img, 29, y, cha[0])

  # Clean top outline continuity where arch transitions at x=19/20 and x=25/26
  px(img, 19, 1, cha[0])
  px(img, 26, 1, cha[0])

  return img


def build_bards_lyre_case():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  ink = PAL["ink"]
  yellow = PAL["yellow"]
  maple = PAL["maple"]
  red = PAL["red"]
  aka = PAL["aka"]
  cedar = PAL["cedar"]
  wood = PAL["wood"]
  darkwood = PAL["darkwood"]
  cream = PAL["cream"]

  # 1. Soft opaque contact shadow on floor
  hspan(img, 4, 27, 30, ink[0])
  px(img, 3, 30, ink[1])
  px(img, 28, 30, ink[1])
  px(img, 2, 29, ink[1])
  px(img, 29, 29, ink[1])

  # 2. Open Brass-Edged Case Lid (y=8..15, x=3..28)
  hspan(img, 5, 26, 8, yellow[0])
  px(img, 4, 9, yellow[0])
  px(img, 27, 9, yellow[0])
  vspan(img, 3, 10, 15, yellow[0])
  vspan(img, 28, 10, 15, yellow[0])

  # Gleaming brass edge binding around the lid
  for x in range(5, 27):
    col = yellow[5] if x < 13 else (yellow[4] if x < 21 else yellow[3])
    px(img, x, 9, col)
  vspan(img, 4, 10, 14, yellow[4])
  vspan(img, 27, 10, 14, yellow[2])
  px(img, 4, 15, yellow[2])
  px(img, 27, 15, yellow[1])

  # Wine-red fitted velvet lid interior (x=5..26, y=10..14)
  for y in range(10, 15):
    for x in range(5, 27):
      if y == 10 or x == 5:
        col = maple[3] if x < 18 else maple[2]
      else:
        col = maple[2] if x < 17 else maple[1]
      # Fitted lid recess matching lyre contour
      if 9 <= x <= 22 and 11 <= y <= 14:
        if y == 11 or x == 9:
          col = maple[0]
        elif y == 14:
          col = maple[2]
        else:
          col = maple[1]
      px(img, x, y, col)

  # Hinge strip & brass hinges at y=15
  hspan(img, 5, 26, 15, maple[0])
  for hx in (6, 7, 24, 25):
    px(img, hx, 15, yellow[3])

  # 3. Open Wine-Red Fitted Case Base on Floor (x=2..29, y=15..29)
  # Top plane (y=15..23)
  px(img, 3, 15, darkwood[0])
  px(img, 28, 15, darkwood[0])
  vspan(img, 2, 16, 23, darkwood[0])
  vspan(img, 29, 16, 23, darkwood[0])

  # Brass side & front rim around lower case top plane
  vspan(img, 3, 16, 22, yellow[3])
  vspan(img, 28, 16, 22, yellow[1])
  for x in range(3, 29):
    col = yellow[4] if x < 14 else (yellow[3] if x < 22 else yellow[2])
    px(img, x, 23, col)

  # Plush wine-red fitted velvet base interior (x=4..27, y=16..22)
  for y in range(16, 23):
    for x in range(4, 28):
      # Rich wine-red velvet with top-left illumination
      if x < 11:
        col = red[2] if y < 19 else maple[3]
      elif x < 20:
        col = maple[2]
      else:
        col = maple[2] if y < 19 else maple[1]
      # Soft highlight along plush front-left cushion roll
      if y == 22 and 4 <= x <= 10:
        col = maple[4]
      # Deep custom-fitted U-recess around the lyre body
      if 7 <= x <= 24 and 16 <= y <= 22:
        if (x in (7, 8, 23, 24) and y <= 20) or (y == 22 and 9 <= x <= 22):
          col = maple[0]
      px(img, x, y, col)

  # Front vertical face of floor case (y=24..29, x=2..29)
  vspan(img, 2, 24, 28, darkwood[0])
  vspan(img, 29, 24, 28, darkwood[0])
  hspan(img, 3, 28, 29, darkwood[0])
  hspan(img, 3, 28, 24, darkwood[1])

  for y in range(25, 29):
    for x in range(3, 29):
      if y == 25 and 5 <= x <= 13:
        col = aka[2]
      elif x < 16:
        col = maple[1]
      else:
        col = maple[0]
      px(img, x, y, col)

  # Brass corner guards on front face
  for y in range(24, 29):
    px(img, 3, y, yellow[4] if y < 27 else yellow[3])
    px(img, 4, y, yellow[3] if y < 27 else yellow[2])
    px(img, 27, y, yellow[2] if y < 27 else yellow[1])
    px(img, 28, y, yellow[1])

  # Two brass clasps
  for lx in (8, 22):
    px(img, lx, 24, yellow[5])
    px(img, lx + 1, 24, yellow[4])
    px(img, lx, 25, yellow[4])
    px(img, lx + 1, 25, yellow[3])
    px(img, lx, 26, yellow[1])
    px(img, lx + 1, 26, yellow[0])

  # Centered carry handle on front face
  px(img, 13, 26, yellow[3])
  px(img, 18, 26, yellow[2])
  hspan(img, 14, 17, 26, darkwood[0])
  for hx in range(14, 18):
    px(img, hx, 27, wood[4] if hx < 16 else wood[3])
  hspan(img, 14, 17, 28, darkwood[0])

  # Cast shadow from upright lyre arms onto lid interior
  vspan(img, 11, 10, 14, maple[0])
  vspan(img, 25, 10, 14, maple[0])

  # 4. U-Shaped Wooden Lyre (x=5..26, y=1..22)
  # Broad twin arms stand high and completely clear above the y=8 brass-edged lid!
  # Lower rounded U-soundbox nestled in fitted velvet recess (x=8..23, y=15..22)
  soundbox_rows = {
      15: (8, 23),
      16: (8, 23),
      17: (8, 23),
      18: (8, 23),
      19: (8, 23),
      20: (9, 22),
      21: (10, 21),
      22: (12, 19),
  }
  for y, (x0, x1) in soundbox_rows.items():
    for x in range(x0, x1 + 1):
      if x in (x0, x1) or y == 22:
        col = cedar[0]
      elif y == 21:
        # 3D bottom/front thickness of wooden soundbox
        col = cedar[2] if x < 16 else cedar[1]
      elif y == 15 and 11 <= x <= 20:
        # Top concave U-rim bevel of soundbox
        col = cedar[0] if y == 15 and 12 <= x <= 19 else cedar[5]
      else:
        if x <= 11:
          col = cedar[5]
        elif x <= 16:
          col = cedar[4]
        elif x <= 20:
          col = cedar[3]
        else:
          col = cedar[2]
      px(img, x, y, col)
  # Bright wood highlight on top-left soundbox curve
  hspan(img, 11, 15, 16, cedar[5])
  px(img, 10, 16, cedar[6])
  px(img, 9, 17, cedar[6])

  # Broad Twin Arms (5px wide each, curving gracefully from y=16 up to scroll tips at y=1)
  # Left arm x-span by y, Right arm mirrored across x=31
  arm_left_spans = {
      1: (5, 8),
      2: (5, 9),
      3: (6, 10),
      4: (6, 10),
      5: (6, 10),
      6: (6, 10),
      7: (6, 10),
      8: (6, 10),
      9: (6, 10),
      10: (6, 10),
      11: (6, 10),
      12: (6, 10),
      13: (7, 11),
      14: (7, 11),
      15: (7, 11),
      16: (8, 11),
  }
  for y, (lx0, lx1) in arm_left_spans.items():
    # Left broad arm
    for x in range(lx0, lx1 + 1):
      if y == 1 or (y == 2 and x == 5):
        col = cedar[0]
      elif x == lx0:
        col = cedar[0]
      elif x == lx1 and y <= 14:
        col = cedar[0]
      elif x == lx0 + 1:
        col = cedar[6] if y <= 10 else cedar[5]
      elif x == lx0 + 2:
        col = cedar[4]
      else:
        col = cedar[2]
      px(img, x, y, col)

    # Right broad arm (mirrored: rx = 31 - x)
    rx0, rx1 = 31 - lx1, 31 - lx0
    for x in range(rx0, rx1 + 1):
      if y == 1 or (y == 2 and x == 26):
        col = cedar[0]
      elif x == rx1:
        col = cedar[0]
      elif x == rx0 and y <= 14:
        col = cedar[0]
      elif x == rx0 + 1:
        col = cedar[5] if y <= 10 else cedar[4]
      elif x == rx0 + 2:
        col = cedar[3]
      else:
        col = cedar[1]
      px(img, x, y, col)

  # Outward scroll curl accent on top of twin arms
  px(img, 6, 2, cedar[6])
  px(img, 7, 2, cedar[5])
  px(img, 24, 2, cedar[4])
  px(img, 25, 2, cedar[2])

  # Carved Wooden Crossbar / Yoke spanning twin arms at y=3..5 (clear above y=8 lid!)
  hspan(img, 10, 21, 3, cedar[0])
  for x in range(9, 23):
    col = cedar[5] if x < 15 else (cedar[4] if x < 19 else cedar[3])
    px(img, x, 4, col)
  hspan(img, 10, 21, 5, cedar[0])

  # Four brass tuning pegs on yoke (y=2..3)
  for sx in (12, 14, 17, 19):
    px(img, sx, 2, yellow[4])
    px(img, sx, 3, yellow[2])

  # Soundhole, wooden bridge & brass tailpiece on soundbox
  for sy in (17, 18):
    for sx in range(14, 18):
      px(img, sx, sy, darkwood[0])
  px(img, 14, 17, cedar[2])
  px(img, 17, 18, cedar[5])

  # Strings running from yoke (y=5) across open gap & lid front down to bridge (y=19)
  for sx in (12, 14, 17, 19):
    scol = cream[5] if sx <= 14 else cream[3]
    for sy in range(5, 20):
      px(img, sx, sy, scol)

  # Bridge & tailpiece drawn crisp at string anchor
  px(img, 12, 19, wood[1])
  hspan(img, 13, 18, 19, cedar[6])
  px(img, 19, 19, wood[1])
  hspan(img, 13, 18, 20, wood[1])
  px(img, 15, 20, yellow[4])
  px(img, 16, 20, yellow[3])
  px(img, 15, 21, yellow[2])
  px(img, 16, 21, yellow[1])

  return img


def shade_ochre_cushion(x, y, yellow, orange):
  # Top-left directional 3/4 shading for plump ochre pretzel fabric
  light = (15.5 - x) * 0.45 + (11.0 - y) * 0.65
  if y <= 2 and x < 23:
    return yellow[5] if x in (7, 8, 9, 19, 20) else yellow[4]
  if light > 5.2:
    return yellow[4]
  if light > 0.8:
    return yellow[3]
  if light > -3.2:
    return orange[3]
  if light > -6.8:
    return yellow[2]
  return yellow[1]


def build_pretzel_cushion_hamper():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  ink = PAL["ink"]
  wood = PAL["wood"]
  cedar = PAL["cedar"]
  cream = PAL["cream"]
  yellow = PAL["yellow"]
  orange = PAL["orange"]

  # 1. Soft opaque oval contact shadow under hamper
  hspan(img, 7, 24, 30, ink[0])
  px(img, 5, 30, ink[1])
  px(img, 6, 30, ink[1])
  px(img, 25, 30, ink[1])
  px(img, 26, 30, ink[1])
  hspan(img, 4, 6, 29, ink[0])
  hspan(img, 25, 27, 29, ink[0])

  # 2. Back Rim & Cloth-Lined Interior of Low Oval Wicker Hamper (x=2..29, y=13..20)
  for y in range(13, 21):
    for x in range(2, 30):
      dx = (x - 15.5) / 13.5
      dy = (y - 17.0) / 3.8
      d = dx * dx + dy * dy
      if d <= 1.05:
        if d >= 0.78 and y <= 17:
          # Back braided wicker rim
          if y == 13 or d >= 0.93:
            px(img, x, y, wood[0])
          else:
            px(img, x, y, wood[4] if x < 16 else wood[2])
        elif y >= 15:
          # Soft linen hamper liner visible at oval left/right corners
          px(img, x, y, cream[3] if x < 16 else cream[1])

  # 3. Oversized Ochre Pretzel Cushion — Upper Body & Two Open Loops (y=1..18)
  # Two clean transparent holes (y=5..10, x=7..11 and x=20..24) sit completely above the wicker rim!
  loop_mask = set()
  for y in range(1, 19):
    for x in range(3, 29):
      # Left loop outer & inner ellipse
      dl_out = ((x - 9.5) / 6.6) ** 2 + ((y - 8.0) / 7.1) ** 2
      dl_in = ((x - 9.1) / 2.55) ** 2 + ((y - 7.7) / 2.95) ** 2
      in_left = dl_out <= 1.0 and dl_in >= 1.0

      # Right loop outer & inner ellipse
      dr_out = ((x - 21.5) / 6.6) ** 2 + ((y - 8.0) / 7.1) ** 2
      dr_in = ((x - 21.9) / 2.55) ** 2 + ((y - 7.7) / 2.95) ** 2
      in_right = dr_out <= 1.0 and dr_in >= 1.0

      # Lower cushion base nestled down inside hamper cavity (strictly below y=13 so holes stay open!)
      in_base = 14 <= y <= 18 and 6 <= x <= 25

      if in_left or in_right or in_base:
        loop_mask.add((x, y))

  for x, y in loop_mask:
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in loop_mask:
        is_edge = True
        break
    if is_edge:
      px(img, x, y, yellow[0])
    else:
      # Center vertical seam crease where the two pretzel arches press together
      if x in (15, 16) and 3 <= y <= 12:
        col = yellow[1] if x == 16 else yellow[2]
      else:
        col = shade_ochre_cushion(x, y, yellow, orange)
      px(img, x, y, col)

  # 4. Low Oval Wicker Hamper — Front Rolled Rim & Woven Front Wall (x=2..29, y=16..29)
  for x in range(2, 30):
    dx_rim = (x - 15.5) / 13.8
    if abs(dx_rim) > 1.0:
      continue
    y_rim = int(round(16.6 + 3.4 * math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim))))

    dx_bot = (x - 15.5) / 12.6
    if abs(dx_bot) <= 1.0:
      y_bot = int(
          round(25.8 + 3.2 * math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot)))
      )
    else:
      y_bot = y_rim + 2

    # Rolled braided front wicker rim (3px thick)
    px(img, x, y_rim - 1, wood[0])
    braid_knot = (x + y_rim) % 3 == 0
    if x in (2, 29):
      rim_col = wood[0]
    elif x < 11:
      rim_col = wood[5] if braid_knot else wood[6]
    elif x < 21:
      rim_col = wood[4] if braid_knot else wood[5]
    else:
      rim_col = wood[2] if braid_knot else wood[3]
    px(img, x, y_rim, rim_col)
    px(img, x, y_rim + 1, wood[0] if x in (2, 29) else wood[1])

    # Woven wicker front wall below rim
    for y in range(y_rim + 2, y_bot + 1):
      # Gentle basket taper inward toward bottom
      taper = (y - y_rim) * 0.16
      if x < 2.2 + taper or x > 28.8 - taper:
        continue
      if (
          y == y_bot
          or x <= int(2.6 + taper)
          or x >= int(28.4 - taper)
      ):
        px(img, x, y, wood[0])
      else:
        # Checkerboard rattan basketweave shaded from top-left to bottom-right
        weave = ((x // 2) + y) % 2 == 0
        if x < 11:
          col = cedar[4] if weave else wood[4]
        elif x < 20:
          col = wood[4] if weave else wood[3]
        else:
          col = wood[3] if weave else wood[1]
        if y >= y_bot - 1:
          col = wood[1]
        px(img, x, y, col)

  # Braided wicker side handles on hamper
  for hx, c_hi, c_lo in ((3, wood[5], wood[2]), (27, wood[3], wood[1])):
    px(img, hx, 19, wood[0])
    px(img, hx + 1, 19, c_hi)
    px(img, hx, 20, c_hi)
    px(img, hx + 1, 20, c_lo)
    px(img, hx, 21, wood[0])
    px(img, hx + 1, 21, wood[0])

  # 5. Central Pretzel Twist & Crossed Ends Slumping Forward over Wicker Rim (y=11..25)
  # Soft drop shadow cast by the two slumping crossed ends onto the front wicker rim & wall
  for sy in range(20, 26):
    for sx in range(8, 24):
      if (8 <= sx <= 14 or 17 <= sx <= 23) and img.getpixel((sx, sy))[3] == 255:
        curr = img.getpixel((sx, sy))
        if curr != wood[0]:
          px(img, sx, sy, wood[1] if sy < 23 else wood[0])

  # Helper to draw a plump pretzel strand along a 2-segment polyline (twist -> rim knee -> slumped tip)
  def draw_slumped_strand(pts, radius, is_over):
    strand_mask = set()
    for y in range(10, 26):
      for x in range(7, 25):
        d1, _ = dist_to_segment(x, y, pts[0][0], pts[0][1], pts[1][0], pts[1][1])
        d2, _ = dist_to_segment(x, y, pts[1][0], pts[1][1], pts[2][0], pts[2][1])
        if min(d1, d2) <= radius:
          strand_mask.add((x, y))

    for x, y in strand_mask:
      is_edge = False
      for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in strand_mask:
          is_edge = True
          break

      # Blend seamlessly into upper loop tubes at y <= 12 while outlining the twist & slumped ends cleanly
      if is_edge and not (y <= 12 and (x, y) in loop_mask):
        px(img, x, y, yellow[0])
      else:
        # Highlight the plush bend where each crossed end slumps over the front wicker rim (y=18..20)
        if 18 <= y <= 20 and (
            (not is_over and x <= 11) or (is_over and x <= 20)
        ):
          col = yellow[5] if y == 18 else yellow[4]
        elif y >= 22:
          col = yellow[2] if x < (11 if not is_over else 20) else yellow[1]
        elif not is_over and 14 <= y <= 17 and 13 <= x <= 17:
          # Tucked-under crease shadow at the twist crossing
          col = yellow[1]
        else:
          col = shade_ochre_cushion(x, y, yellow, orange)
        px(img, x, y, col)

  # Under-strand: from right-center loop down-left under the twist, slumping forward-left over rim
  draw_slumped_strand(
      pts=[(17.8, 11.2), (11.5, 18.8), (10.6, 22.4)],
      radius=2.35,
      is_over=False,
  )

  # Over-strand: from left-center loop down-right OVER the twist, slumping forward-right over rim
  draw_slumped_strand(
      pts=[(13.2, 11.2), (19.5, 18.8), (20.4, 22.4)],
      radius=2.35,
      is_over=True,
  )

  # Cute gathered cushion seam dimples at both slumped dough-ends
  px(img, 10, 22, yellow[0])
  px(img, 11, 22, yellow[1])
  px(img, 20, 22, yellow[1])
  px(img, 21, 22, yellow[0])

  # Embroidered coarse-salt cream tufts on the ochre pretzel cushion
  salt_tufts = [(6, 3), (12, 4), (4, 9), (20, 3), (26, 8), (11, 20), (19, 20)]
  for tx, ty in salt_tufts:
    px(img, tx, ty, cream[6])
    px(img, tx + 1, ty, cream[3])

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  # Touch ImageDraw to confirm standard PIL availability without anti-aliasing
  _ = ImageDraw

  sprites = [
      (
          "fa-split-loaf-salt-caddy",
          (32, 16),
          build_split_loaf_salt_caddy(),
      ),
      (
          "fa-bards-lyre-case",
          (32, 32),
          build_bards_lyre_case(),
      ),
      (
          "fa-pretzel-cushion-hamper",
          (32, 32),
          build_pretzel_cushion_hamper(),
      ),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
  main()