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


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()
}
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def verify_sprite(img, name):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")


def put_col(px, w, h, x, y0, y1, color):
  if 0 <= x < w:
    for y in range(max(0, y0), min(h - 1, y1) + 1):
      px[x, y] = color


def put_px(px, w, h, x, y, color):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = color


def draw_single_ski(px, w, h, y_base, is_front):
  W = PAL["white"]
  K = PAL["kinari"]
  M = PAL["moss"]
  A = PAL["asphalt"]
  P = PAL["pavement"]
  S = PAL["steel"]

  # Contact shadow underneath ski and curling tip
  for x in range(3, 47):
    if x < 39:
      put_px(px, w, h, x, y_base + 5, A[0])
      if 6 <= x <= 37:
        put_px(px, w, h, x, y_base + 6, P[0])
    elif x < 44:
      put_px(px, w, h, x, y_base + 5, P[0])
    else:
      put_px(px, w, h, x, y_base + 4, P[1])

  # 1. Left Tail (x = 1..5): slightly raised leaf-notched birch tail
  put_col(px, w, h, 1, y_base, y_base + 1, W[0])
  put_px(px, w, h, 2, y_base - 1, W[0])
  put_px(px, w, h, 2, y_base, W[5])
  put_px(px, w, h, 2, y_base + 1, K[3])
  put_px(px, w, h, 2, y_base + 2, W[0])

  for x in (3, 4, 5):
    put_px(px, w, h, x, y_base - 1, W[0])
    put_px(px, w, h, x, y_base, W[6] if x == 4 else W[5])
    put_px(px, w, h, x, y_base + 1, W[4])
    put_px(px, w, h, x, y_base + 2, K[2])
    put_px(px, w, h, x, y_base + 3, K[1])
    put_px(px, w, h, x, y_base + 4, W[0])

  # 2. Main Ski Body (x = 6..36): 3/4 view with 2px pale top plane + 2px front side thickness
  birch_lenticels_top = {9, 14, 18, 28, 33, 35} if not is_front else {
      8,
      12,
      17,
      27,
      31,
      34,
  }
  birch_knots_side = {11, 16, 25, 30} if not is_front else {10, 15, 20, 29, 35}

  for x in range(6, 37):
    # Top outline (darkest white ramp shade)
    put_px(px, w, h, x, y_base, W[0])

    # Top face row 1 (brightest birch highlight + central groove shadow / bark flecks)
    if x in birch_lenticels_top:
      put_px(px, w, h, x, y_base + 1, W[3])
    elif x % 5 == 0:
      put_px(px, w, h, x, y_base + 1, W[5])
    else:
      put_px(px, w, h, x, y_base + 1, W[6])

    # Top face row 2 (pale silver-birch face + subtle center groove line)
    if 8 <= x <= 18 or 26 <= x <= 34:
      put_px(px, w, h, x, y_base + 2, W[4] if x not in birch_lenticels_top else W[2])
    else:
      put_px(px, w, h, x, y_base + 2, W[5])

    # Front vertical edge (3/4 thickness showing warm birch wood core and bark lenticels)
    if x in birch_knots_side:
      put_px(px, w, h, x, y_base + 3, K[1])
    else:
      put_px(px, w, h, x, y_base + 3, K[3] if x < 30 else K[2])

    # Bottom outline of front face
    put_px(px, w, h, x, y_base + 4, W[0])

  # 3. Right Leaf-Shaped Tip Curling Upward (x = 37..46)
  # Widens into a birch-leaf blade while rising up 3 pixels with visible underside curve
  tip_cols = [
      # (x, top_out, top_rows, side_rows, bot_out)
      (37, y_base - 1, [y_base, y_base + 1, y_base + 2], [y_base + 3], y_base + 4),
      (38, y_base - 1, [y_base, y_base + 1, y_base + 2], [y_base + 3], y_base + 4),
      (39, y_base - 2, [y_base - 1, y_base, y_base + 1], [y_base + 2, y_base + 3], y_base + 4),
      (40, y_base - 2, [y_base - 1, y_base, y_base + 1], [y_base + 2], y_base + 3),
      (41, y_base - 3, [y_base - 2, y_base - 1, y_base], [y_base + 1, y_base + 2], y_base + 3),
      (42, y_base - 3, [y_base - 2, y_base - 1, y_base], [y_base + 1], y_base + 2),
      (43, y_base - 3, [y_base - 2, y_base - 1], [y_base], y_base + 1),
      (44, y_base - 3, [y_base - 2], [y_base - 1], y_base),
      (45, y_base - 3, [y_base - 2], [], y_base - 1),
      (46, y_base - 2, [], [], y_base - 2),
  ]

  for x, t_out, t_rows, s_rows, b_out in tip_cols:
    put_px(px, w, h, x, t_out, W[0])
    for idx, ty in enumerate(t_rows):
      if idx == 0:
        put_px(px, w, h, x, ty, W[6] if x < 44 else W[5])
      elif idx == 1:
        # Leaf vein detail in center of curling tip
        put_px(px, w, h, x, ty, W[3] if x in (39, 41, 43) else W[5])
      else:
        put_px(px, w, h, x, ty, W[4])
    for idx, sy in enumerate(s_rows):
      put_px(px, w, h, x, sy, K[2] if idx == 0 else K[1])
    put_px(px, w, h, x, b_out, W[0])

  # Extra leaf-serration pixel on top edge of curling tip
  put_px(px, w, h, 40, y_base - 3, W[0])
  put_px(px, w, h, 40, y_base - 2, W[6])

  # 4. Moss-Green Foot Strap Arching Over the Top Face (x = 19..25)
  # Binding base plate on the ski flanks
  put_px(px, w, h, 18, y_base + 2, S[2])
  put_px(px, w, h, 18, y_base + 3, S[1])
  put_px(px, w, h, 26, y_base + 2, S[2])
  put_px(px, w, h, 26, y_base + 3, S[1])

  # Arching moss strap rises 2px above the ski's top plane (y_base - 2 to y_base + 4)
  for x in range(19, 26):
    if x in (19, 25):
      # Left and right shoulders of the arch
      put_px(px, w, h, x, y_base - 1, M[0])
      put_px(px, w, h, x, y_base, M[4] if x == 19 else M[2])
      put_px(px, w, h, x, y_base + 1, M[3] if x == 19 else M[1])
      put_px(px, w, h, x, y_base + 2, M[2] if x == 19 else M[1])
      put_px(px, w, h, x, y_base + 3, M[1])
      put_px(px, w, h, x, y_base + 4, M[0])
    else:
      # High central arch of the moss-green foot strap
      put_px(px, w, h, x, y_base - 2, M[0])
      # Top highlight of strap (brighter on top-left)
      if x in (20, 21):
        put_px(px, w, h, x, y_base - 1, M[5])
        put_px(px, w, h, x, y_base, M[4])
      elif x == 22:
        put_px(px, w, h, x, y_base - 1, M[4])
        put_px(px, w, h, x, y_base, M[3])
      else:
        put_px(px, w, h, x, y_base - 1, M[3])
        put_px(px, w, h, x, y_base, M[2])

      # Hollow shadow or inner arch darkness under the strap loop at x=21..23
      if x in (21, 22, 23):
        put_px(px, w, h, x, y_base + 1, M[0])
        put_px(px, w, h, x, y_base + 2, W[2])  # darkened ski top visible under arch
      else:
        put_px(px, w, h, x, y_base + 1, M[3] if x == 20 else M[2])
        put_px(px, w, h, x, y_base + 2, M[2] if x == 20 else M[1])

      # Front mounting wrap where strap clamps the front edge of the ski
      put_px(px, w, h, x, y_base + 3, M[2] if x < 22 else M[1])
      put_px(px, w, h, x, y_base + 4, M[0])


def make_silver_birch_skis():
  w, h = 48, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  # Back ski (top) at y_base = 3
  draw_single_ski(px, w, h, y_base=3, is_front=False)

  # Front ski (bottom) at y_base = 9, side by side with clear 1px separation & contact shadow
  draw_single_ski(px, w, h, y_base=9, is_front=True)

  return img


def make_lilypad_parasol():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  G = PAL["green"]
  M = PAL["midori"]
  F = PAL["foliage"]
  R = PAL["red"]
  MP = PAL["maple"]
  AK = PAL["aka"]
  W = PAL["wood"]
  CW = PAL["coolwhite"]
  WH = PAL["white"]
  A = PAL["asphalt"]
  P = PAL["pavement"]

  # 1. Soft opaque contact shadow on the ground around the cane tip and under the canopy
  shadow_pts = [
      (12, 29, P[1]), (13, 29, P[0]), (14, 29, A[0]), (15, 29, A[0]), (16, 29, A[0]), (17, 29, P[0]), (18, 29, P[1]),
      (10, 30, P[1]), (11, 30, P[0]), (12, 30, A[0]), (13, 30, A[0]), (14, 30, A[0]), (15, 30, A[0]), (16, 30, A[0]), (17, 30, A[0]), (18, 30, P[0]), (19, 30, P[1]),
      (12, 31, P[1]), (13, 31, P[0]), (14, 31, P[0]), (15, 31, P[0]), (16, 31, P[1]),
  ]
  for sx, sy, scol in shadow_pts:
    put_px(px, w, h, sx, sy, scol)

  # 2. Slender Curved Cane Handle (below the raised front edge, y = 18..30)
  # Curves gracefully from under the wine-red hub (x=15, y=18) down to a J-hook handle (y=26..29)
  cane_pixels = [
      # Vertical upper shaft exiting the underside ribs
      (14, 18, W[0]), (15, 18, W[3]), (16, 18, W[1]), (17, 18, W[0]),
      (14, 19, W[0]), (15, 19, W[4]), (16, 19, W[2]), (17, 19, W[0]),
      (14, 20, W[0]), (15, 20, W[5]), (16, 20, W[2]), (17, 20, W[0]),
      (14, 21, W[0]), (15, 21, W[5]), (16, 21, W[3]), (17, 21, W[0]),
      # Gentle S-bend to the right
      (15, 22, W[0]), (16, 22, W[5]), (17, 22, W[3]), (18, 22, W[0]),
      (15, 23, W[0]), (16, 23, W[5]), (17, 23, W[3]), (18, 23, W[0]),
      (16, 24, W[0]), (17, 24, W[5]), (18, 24, W[3]), (19, 24, W[0]),
      (16, 25, W[0]), (17, 25, W[5]), (18, 25, W[2]), (19, 25, W[0]),
      # Bottom curve of J-hook handle (curving left to x=11..18)
      (11, 26, W[0]), (12, 26, W[0]), (16, 26, W[0]), (17, 26, W[4]), (18, 26, W[2]), (19, 26, W[0]),
      (10, 27, W[0]), (11, 27, W[5]), (12, 27, W[4]), (13, 27, W[0]), (15, 27, W[0]), (16, 27, W[4]), (17, 27, W[2]), (18, 27, W[0]),
      (10, 28, W[0]), (11, 28, W[4]), (12, 28, W[5]), (13, 28, W[5]), (14, 28, W[4]), (15, 28, W[3]), (16, 28, W[2]), (17, 28, W[0]),
      (11, 29, W[0]), (12, 29, W[2]), (13, 29, W[2]), (14, 29, W[1]), (15, 29, W[1]), (16, 29, W[0]),
  ]
  for cx, cy, ccol in cane_pixels:
    put_px(px, w, h, cx, cy, ccol)

  # 3. Broad Jade Lily Pad Canopy + Raised Front Edge with Wine-Red Ribs
  # Center of tilted canopy ellipse: (15.5, 10.5), rx = 13.8, ry = 8.2
  # Classic lily-pad V-notch on the upper-right rim around angle -25 deg
  top_mask = {}
  for y in range(2, 21):
    for x in range(1, 31):
      dx = (x - 15.5) / 13.8
      dy = (y - 10.2) / 7.8
      dist = math.sqrt(dx * dx + dy * dy)

      # Create a clean botanical V-cleft on the right side (x > 21, y around 7..10)
      in_notch = False
      if x >= 22 and 6 <= y <= 11:
        if abs((y - 8.5) - (x - 22) * 0.15) < (x - 21.2) * 0.42:
          in_notch = True

      # Slight organic lobing along the raised front rim
      angle = math.atan2(y - 10.2, x - 15.5)
      lobe = 0.03 * math.cos(angle * 6)
      if dist <= 1.0 + lobe and not in_notch:
        top_mask[(x, y)] = dist

  # Determine underside cavity (wine-red ribs visible beneath the raised front edge)
  # Because the lilypad parasol is tilted back-left in 3/4 view, its front edge (y=12..17)
  # is raised, exposing a 4-5px crescent of wine-red ribbed underside from y=13..20.
  underside_mask = set()
  for x in range(3, 29):
    # Find lowest y of top_mask in this column
    col_ys = [y for (cx, y) in top_mask if cx == x]
    if not col_ys:
      continue
    y_front = max(col_ys)
    # Thickness of visible underside beneath the raised front lip
    norm_x = abs(x - 15.5) / 13.5
    depth = int(round(4.6 * (1.0 - 0.62 * (norm_x ** 1.6))))
    if x >= 23 and y_front <= 10:
      depth = 1
    for y in range(y_front + 1, y_front + depth + 1):
      if y < 22:
        underside_mask.add((x, y))

  # Draw Wine-Red Underside & Radiating Ribs first
  # Hub of ribs sits at (15, 16) just behind the raised lip
  rib_angles = [-2.65, -2.25, -1.88, -1.57, -1.25, -0.88, -0.48]
  for (x, y) in sorted(underside_mask):
    # Check if pixel is on outer edge of underside
    is_bottom_border = (x, y + 1) not in underside_mask
    is_left_border = (x - 1, y) not in underside_mask and (x - 1, y) not in top_mask
    is_right_border = (x + 1, y) not in underside_mask and (x + 1, y) not in top_mask

    if is_bottom_border or is_left_border or is_right_border:
      put_px(px, w, h, x, y, R[0])  # Darkest wine-red outline
      continue

    # Check distance to radiating ribs from hub (15.5, 14.5)
    ang = math.atan2(-(y - 13.5), x - 15.5)
    min_diff = min(abs(ang - ra) for ra in rib_angles)
    is_rib = min_diff < 0.13 or x in (7, 11, 15, 19, 23)

    # Shade underside cavity (darker right behind the lip, bright ribs catching light)
    if (x, y - 1) in top_mask:
      # Immediate shadow under the raised jade rim
      put_px(px, w, h, x, y, R[2] if is_rib else R[0])
    elif is_rib:
      # Wine-red structural umbrella ribs
      put_px(px, w, h, x, y, R[4] if x < 18 else R[3])
    else:
      # Deep wine membrane between ribs
      put_px(px, w, h, x, y, MP[2] if x < 16 else R[1])

  # Central ferrule/runner hub under the canopy where ribs meet the wood cane
  put_px(px, w, h, 14, 17, R[1])
  put_px(px, w, h, 15, 17, R[4])
  put_px(px, w, h, 16, 17, R[3])
  put_px(px, w, h, 17, 17, R[1])

  # Draw Broad Jade Lily Pad Top Plane (3/4 view, ~40% of total height)
  # Radial veins emanate from center stem crown at (15, 10)
  for (x, y), dist in top_mask.items():
    is_top_edge = (x, y - 1) not in top_mask
    is_bot_edge = (x, y + 1) not in top_mask
    is_left_edge = (x - 1, y) not in top_mask
    is_right_edge = (x + 1, y) not in top_mask

    # Outer outline of the jade lily pad uses darkest green ramp shade G[0]
    if is_top_edge or is_left_edge or is_right_edge:
      put_px(px, w, h, x, y, G[0])
      continue

    # Raised front lip (the bottom border of the top plane, sitting above the wine-red underside)
    if is_bot_edge:
      if (x, y + 1) in underside_mask:
        # Crisp illuminated jade rim ridge separating top face from wine-red ribs below
        put_px(px, w, h, x, y, G[4] if x < 16 else G[3])
      else:
        put_px(px, w, h, x, y, G[0])
      continue

    # Second row above front lip: dark jade bevel to accentuate upturned rim
    if (x, y + 2) not in top_mask and (x, y + 2) in underside_mask:
      put_px(px, w, h, x, y, G[1] if x > 17 else G[2])
      continue

    # Directional lighting from top-left across the curved jade leaf surface
    light_val = ((15.5 - x) * 0.045) + ((10.2 - y) * 0.085)

    # Botanical radiating veins from center (15, 10)
    vx = x - 15
    vy = y - 10
    v_dist = math.sqrt(vx * vx + vy * vy)
    is_vein = False
    if v_dist > 2.2:
      # 8 radial leaf veins
      if (abs(vx) == abs(vy) and v_dist < 8.5) or (vy == 0 and abs(vx) < 10) or (vx == 0 and abs(vy) < 6):
        is_vein = True
      elif abs(vx - 2 * vy) <= 0 and v_dist < 10:
        is_vein = True
      elif abs(vx + 2 * vy) <= 0 and v_dist < 10:
        is_vein = True

    if v_dist <= 1.5:
      # Central lily-pad crown dimple
      put_px(px, w, h, x, y, M[2] if (x == 15 and y == 10) else G[2])
    elif is_vein:
      # Lighter jade-celadon veins
      put_px(px, w, h, x, y, G[5] if light_val > -0.05 else G[4])
    else:
      if light_val > 0.35:
        put_px(px, w, h, x, y, G[4])
      elif light_val > -0.05:
        put_px(px, w, h, x, y, G[3])
      elif light_val > -0.35:
        put_px(px, w, h, x, y, G[2])
      else:
        put_px(px, w, h, x, y, G[1])

  # 4. Pearl Dew Bead on Top of the Jade Lily Pad (around x=10..13, y=6..9)
  # Cast shadow of the dew bead to its bottom-right on the jade leaf
  put_px(px, w, h, 14, 8, G[1])
  put_px(px, w, h, 14, 9, G[1])
  put_px(px, w, h, 12, 10, G[1])
  put_px(px, w, h, 13, 10, G[1])

  # 4x4 rounded pearl droplet with coolwhite/white ramp outline and specular glint
  dew_pixels = [
      (11, 6, CW[0]), (12, 6, CW[0]),
      (10, 7, CW[0]), (11, 7, WH[6]), (12, 7, CW[4]), (13, 7, CW[0]),
      (10, 8, CW[0]), (11, 8, CW[4]), (12, 8, CW[3]), (13, 8, CW[0]),
      (11, 9, CW[0]), (12, 9, CW[1]),
  ]
  for dx, dy, dcol in dew_pixels:
    put_px(px, w, h, dx, dy, dcol)

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-silver-birch-skis": (make_silver_birch_skis(), (48, 16)),
      "fa-lilypad-parasol": (make_lilypad_parasol(), (32, 32)),
  }

  for sp_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(f"{sp_id}: Expected size {expected_size}, got {img.size}")
    verify_sprite(img, sp_id)
    img.save(os.path.join(out_dir, f"{sp_id}.png"), format="PNG")


if __name__ == "__main__":
  main()