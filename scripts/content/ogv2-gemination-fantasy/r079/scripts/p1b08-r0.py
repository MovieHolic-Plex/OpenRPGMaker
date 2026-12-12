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
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def px(img, x, y, col):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
  draw = ImageDraw.Draw(img)
  draw.rectangle([x0, y0, x1, y1], fill=col)


def hline(img, x0, x1, y, col):
  for x in range(x0, x1 + 1):
    px(img, x, y, col)


def vline(img, x, y0, y1, col):
  for y in range(y0, y1 + 1):
    px(img, x, y, col)


def draw_keel_rocking_crib():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  W = PAL["wood"]
  K = PAL["kuro"]
  B = PAL["blue"]
  CW = PAL["coolwhite"]
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["pavement"][0]

  # Contact shadow beneath both runners
  hline(img, 5, 42, 28, SH1)
  hline(img, 7, 40, 29, SH1)
  hline(img, 12, 35, 30, SH1)
  hline(img, 11, 36, 29, SH0)
  hline(img, 15, 32, 28, SH0)

  def runner_offset(x):
    dx = abs(x - 23.5)
    if dx < 7.0:
      return 0
    if dx < 12.0:
      return -1
    if dx < 16.0:
      return -2
    if dx < 19.0:
      return -3
    if dx < 21.0:
      return -4
    return -5

  # Rear curved tar-black runner (peeking at left/right ends and under crib gap)
  for x in range(3, 45):
    ry = 21 + runner_offset(x)
    px(img, x, ry, K[0])
    px(img, x, ry + 1, K[3] if x < 24 else K[2])
    px(img, x, ry + 2, K[2] if x < 24 else K[1])
    px(img, x, ry + 3, K[1])
    px(img, x, ry + 4, K[0])
  vline(img, 3, 16, 20, K[0])
  vline(img, 44, 16, 20, K[0])
  px(img, 4, 15, K[0])
  px(img, 43, 15, K[0])

  # Rear stanchion blocks peeking underneath
  rect(img, 9, 23, 11, 24, K[1])
  rect(img, 36, 23, 38, 24, K[1])

  # Back top rail of teak crib (x=10..37, y=2..4)
  hline(img, 10, 37, 2, W[0])
  hline(img, 10, 25, 3, W[6])
  hline(img, 26, 37, 3, W[5])
  hline(img, 10, 37, 4, W[3])

  # Inner face of far crib wall visible above mattress (y=5..6)
  for x in range(11, 37):
    seam = (x - 11) % 6 == 0
    px(img, x, 5, W[1] if seam else W[3])
    px(img, x, 6, W[1] if seam else W[2])

  # Striped blue mattress - top plane (x=11..36, y=7..12)
  for x in range(11, 37):
    phase = (x - 11) % 4
    in_head_shadow = x <= 12
    for y in range(7, 13):
      if phase in (0, 1):
        if y == 7 or y == 12:
          c = B[1]
        elif in_head_shadow:
          c = B[2]
        elif y in (8, 9) and phase == 0 and x < 28:
          c = B[5]
        elif y <= 10:
          c = B[4]
        else:
          c = B[3]
      else:
        if y == 7 or y == 12:
          c = CW[1]
        elif in_head_shadow:
          c = CW[2]
        elif y in (8, 9, 10) and phase == 2 and x < 28:
          c = CW[5]
        elif y <= 10:
          c = CW[4]
        else:
          c = CW[3]
      px(img, x, y, c)

  # Small plump bolster pillow on left side of mattress (x=12..16, y=8..11)
  for y in range(8, 12):
    for x in range(12, 17):
      if (y - 8) % 2 == 0:
        c = CW[5] if y <= 10 and x <= 15 else CW[3]
      else:
        c = B[4] if y <= 10 and x <= 15 else B[3]
      px(img, x, y, c)
    px(img, 17, y, B[1] if (y % 2) else CW[1])
  hline(img, 12, 16, 7, B[1])

  # Crib interior and mattress front edge visible through near-side slat gaps (y=15..20)
  for x in range(11, 37):
    phase = (x - 11) % 4
    px(img, x, 15, W[0])
    px(img, x, 16, B[0])
    if phase in (0, 1):
      px(img, x, 17, B[3])
      px(img, x, 18, B[2])
      px(img, x, 19, B[1])
    else:
      px(img, x, 17, CW[3])
      px(img, x, 18, CW[2])
      px(img, x, 19, CW[1])
    px(img, x, 20, W[0])

  # Square-ended left headboard (x=6..10, y=2..23)
  rect(img, 6, 2, 10, 23, W[0])
  for y in range(3, 13):
    px(img, 7, y, W[6] if y < 10 else W[5])
    px(img, 8, y, W[5])
    px(img, 9, y, W[4])
  hline(img, 7, 9, 12, W[6])
  for y in range(13, 23):
    px(img, 7, y, W[5])
    px(img, 8, y, W[4])
    px(img, 9, y, W[3])
  px(img, 8, 14, W[2])
  px(img, 8, 21, W[2])

  # Square-ended right footboard (x=37..41, y=2..23)
  rect(img, 37, 2, 41, 23, W[0])
  for y in range(3, 13):
    px(img, 38, y, W[5])
    px(img, 39, y, W[4])
    px(img, 40, y, W[2])
  hline(img, 38, 39, 12, W[5])
  for y in range(13, 23):
    px(img, 38, y, W[4])
    px(img, 39, y, W[3])
    px(img, 40, y, W[1] if y > 17 else W[2])
  px(img, 39, 14, W[1])
  px(img, 39, 21, W[1])

  # Near top teak rail (x=7..40, y=12..14)
  hline(img, 10, 37, 12, W[0])
  hline(img, 7, 26, 13, W[6])
  hline(img, 27, 39, 13, W[5])
  hline(img, 7, 24, 14, W[4])
  hline(img, 25, 39, 14, W[3])

  # Near bottom teak rail (x=7..40, y=21..23)
  hline(img, 7, 26, 21, W[4])
  hline(img, 27, 39, 21, W[3])
  hline(img, 7, 25, 22, W[3])
  hline(img, 26, 39, 22, W[2])
  hline(img, 12, 18, 22, W[4])
  hline(img, 22, 27, 22, W[4])
  hline(img, 6, 41, 23, W[0])

  # Three broad vertical teak slats across near side (6px wide each)
  for sx in (13, 21, 29):
    for y in range(15, 21):
      px(img, sx, y, W[0])
      px(img, sx + 1, y, W[5] if y < 20 else W[4])
      px(img, sx + 2, y, W[5] if y in (16, 17) else W[4])
      px(img, sx + 3, y, W[4] if y < 19 else W[3])
      px(img, sx + 4, y, W[3] if y < 20 else W[2])
      px(img, sx + 5, y, W[0])

  # Front rocker blocks joining crib corners to front curved runner
  for bx in (7, 37):
    rect(img, bx, 23, bx + 3, 25, W[0])
    px(img, bx + 1, 24, W[3])
    px(img, bx + 2, 24, W[2])

  # Front curved tar-black keel runner (x=2..45)
  for x in range(2, 46):
    fy = 25 + runner_offset(x)
    px(img, x, fy, K[0])
    px(img, x, fy + 1, K[4] if x < 26 else K[3])
    px(img, x, fy + 2, K[2] if x < 30 else K[1])
    px(img, x, fy + 3, K[1])
    px(img, x, fy + 4, K[0])
  vline(img, 2, 20, 24, K[0])
  vline(img, 45, 20, 24, K[0])
  px(img, 3, 19, K[0])
  px(img, 44, 19, K[0])
  px(img, 3, 20, K[3])
  px(img, 44, 20, K[2])

  return img


def draw_rum_jug_bookends():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  W = PAL["wood"]
  G = PAL["green"]
  R = PAL["red"]
  CR = PAL["cream"]
  ST = PAL["straw"]
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["pavement"][0]

  # Contact shadow under teak footboard
  hline(img, 2, 29, 29, SH1)
  hline(img, 4, 27, 30, SH1)
  hline(img, 4, 27, 29, SH0)

  # Teak footboard (3/4 top-down plank: top plane y=18..24, front face y=25..28)
  hline(img, 2, 29, 18, W[0])
  hline(img, 2, 29, 28, W[0])
  vline(img, 1, 19, 27, W[0])
  vline(img, 30, 19, 27, W[0])

  for y in range(19, 24):
    for x in range(2, 30):
      c = W[5] if x < 19 else W[4]
      if y == 20 and 3 <= x <= 8:
        c = W[6]
      elif y == 21 and 20 <= x <= 27:
        c = W[3]
      px(img, x, y, c)
    px(img, 29, y, W[3])

  # Front bevel of footboard top plane
  hline(img, 2, 21, 24, W[6])
  hline(img, 22, 28, 24, W[5])
  px(img, 29, 24, W[3])

  # Front thickness of footboard (y=25..27)
  hline(img, 2, 21, 25, W[4])
  hline(img, 22, 28, 25, W[3])
  px(img, 29, 25, W[2])

  hline(img, 2, 19, 26, W[3])
  hline(img, 20, 28, 26, W[2])
  hline(img, 4, 9, 26, W[4])
  hline(img, 14, 18, 26, W[4])
  px(img, 29, 26, W[1])

  hline(img, 2, 17, 27, W[2])
  hline(img, 18, 29, 27, W[1])

  # Contact shadow on top of footboard directly under jugs & books
  hline(img, 3, 28, 23, W[2])
  hline(img, 9, 23, 24, W[3])

  # Three leaning red books with uneven tops (y=10, y=8, y=11), leaning 1px right
  books = [
      # (y_top, x_top, lean_y, band_y1, band_y2)
      (10, 9, 14, 15, 20),
      (8, 13, 13, 13, 19),
      (11, 17, 15, 16, 21),
  ]
  occupied_books = set()
  book_pixels = {}

  for idx, (y_top, x_top, lean_y, by1, by2) in enumerate(books):
    for y in range(y_top, 24):
      x0 = x_top if y < lean_y else x_top + 1
      for dx in range(4):
        x = x0 + dx
        occupied_books.add((x, y))
        if y == y_top or y == 23 or dx == 3:
          col = R[0]
        elif y in (y_top + 1, y_top + 2):
          # 3/4 top plane showing recessed cream page block
          if dx == 0:
            col = R[3]
          elif dx == 1:
            col = CR[6] if y == y_top + 1 else CR[5]
          else:
            col = CR[4] if y == y_top + 1 else CR[3]
        elif y == y_top + 3:
          # Top front spine lip
          col = R[5] if dx == 1 else R[4]
        else:
          # Curved spine shading + gold/cream book ribs
          if y in (by1, by2):
            col = CR[5] if dx == 0 else (CR[4] if dx == 1 else CR[2])
          else:
            col = R[4] if dx == 0 else (R[3] if dx == 1 else R[2])
        book_pixels[(x, y)] = col

  for (x, y), col in book_pixels.items():
    # Ensure left exposed edge of any book has its dark red ramp outline
    if (x - 1, y) not in occupied_books:
      col = R[0]
    px(img, x, y, col)

  # Helper to draw a squat green rum jug (9px wide belly, cork rising to y=4)
  def draw_jug(x_left, handle_side):
    cx = x_left + 4  # center column (x=5 for left jug, x=26 for right jug)

    # Mushroom-headed cork rising well above tallest book (y=4..7 vs book y=8)
    hline(img, cx - 1, cx + 1, 4, ST[0])
    px(img, cx - 2, 5, ST[0])
    px(img, cx - 1, 5, ST[5])
    px(img, cx, 5, ST[5])
    px(img, cx + 1, 5, ST[4])
    px(img, cx + 2, 5, ST[0])

    px(img, cx - 2, 6, ST[0])
    px(img, cx - 1, 6, ST[4])
    px(img, cx, 6, ST[3])
    px(img, cx + 1, 6, ST[2])
    px(img, cx + 2, 6, ST[0])

    px(img, cx - 1, 7, ST[0])
    px(img, cx, 7, ST[3])
    px(img, cx + 1, 7, ST[0])

    # Small glass jug loop handle on outer shoulder (y=9..13)
    if handle_side == "left":
      px(img, x_left + 1, 9, G[0])
      px(img, x_left, 10, G[0])
      px(img, x_left + 1, 10, G[4])
      px(img, x_left, 11, G[0])
      px(img, x_left + 1, 11, G[3])
      px(img, x_left, 12, G[0])
      px(img, x_left + 1, 12, G[2])
    else:
      xr = x_left + 8
      px(img, xr - 1, 9, G[0])
      px(img, xr, 10, G[0])
      px(img, xr - 1, 10, G[3])
      px(img, xr, 11, G[0])
      px(img, xr - 1, 11, G[2])
      px(img, xr, 12, G[0])
      px(img, xr - 1, 12, G[1])

    # Flared glass neck & lip (y=8..9)
    px(img, cx - 2, 8, G[0])
    px(img, cx - 1, 8, G[4])
    px(img, cx, 8, G[5])
    px(img, cx + 1, 8, G[3])
    px(img, cx + 2, 8, G[0])

    px(img, cx - 2, 9, G[0])
    px(img, cx - 1, 9, G[3])
    px(img, cx, 9, G[2])
    px(img, cx + 1, 9, G[1])
    px(img, cx + 2, 9, G[0])

    # Squat bulbous green glass body (y=10..23, 9px wide)
    spans = {
        10: (cx - 2, cx + 2),
        11: (cx - 3, cx + 3),
        12: (cx - 4, cx + 4),
        13: (cx - 4, cx + 4),
        14: (cx - 4, cx + 4),
        15: (cx - 4, cx + 4),
        16: (cx - 4, cx + 4),
        17: (cx - 4, cx + 4),
        18: (cx - 4, cx + 4),
        19: (cx - 4, cx + 4),
        20: (cx - 4, cx + 4),
        21: (cx - 3, cx + 3),
        22: (cx - 3, cx + 3),
        23: (cx - 2, cx + 2),
    }
    for y, (xa, xb) in spans.items():
      for x in range(xa, xb + 1):
        if y == 23 or x == xa or x == xb:
          px(img, x, y, G[0])
          continue
        if y == 10 and (x == xa or x == xb):
          px(img, x, y, G[0])
          continue

        # Consistent top-left lighting on 3/4 shoulder dome (y=10..15) and lower belly
        dx = x - cx
        if y <= 15:
          # Upper 3/4 shoulder plane
          if (dx in (-2, -1) and y in (12, 13)) or (dx == 0 and y == 12):
            col = G[5]
          elif dx <= 1 and y <= 14:
            col = G[4]
          elif dx <= 2:
            col = G[3]
          else:
            col = G[2]
        else:
          # Front squat belly
          if y >= 21 and dx >= -1:
            col = G[1]
          elif dx == 2 and y in (19, 20):
            col = G[2]  # subtle glass bounce reflection
          elif dx >= 2 or y == 22:
            col = G[1]
          elif dx <= -2 and y <= 19:
            col = G[4] if (dx == -3 and y <= 17) else G[3]
          elif dx <= 0 and y <= 19:
            col = G[3]
          else:
            col = G[2]
        px(img, x, y, col)

    # Re-establish top shoulder curve outlines where width steps out
    px(img, cx - 3, 11, G[0])
    px(img, cx + 3, 11, G[0])
    px(img, cx - 4, 12, G[0])
    px(img, cx + 4, 12, G[0])
    px(img, cx - 3, 22, G[0])
    px(img, cx + 3, 22, G[0])

  draw_jug(1, "left")
  draw_jug(22, "right")

  return img


def draw_sailcloth_laundry_barrow():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  W = PAL["wood"]
  B = PAL["blue"]
  ST = PAL["steel"]
  WH = PAL["white"]
  CW = PAL["coolwhite"]
  R = PAL["red"]
  SH0 = PAL["asphalt"][0]
  SH1 = PAL["pavement"][0]

  # Contact shadow beneath stand legs, sling bulge, and front broad wheel
  hline(img, 11, 18, 28, SH1)
  hline(img, 12, 17, 29, SH1)
  hline(img, 13, 16, 28, SH0)
  hline(img, 19, 32, 28, SH1)
  hline(img, 34, 44, 28, SH1)
  hline(img, 35, 43, 29, SH1)
  hline(img, 37, 41, 30, SH1)
  hline(img, 36, 42, 29, SH0)

  # Far wooden rear stand leg peeking behind left side of sling
  rect(img, 15, 18, 17, 26, W[0])
  vline(img, 16, 19, 25, W[2])

  # Far wooden handle grip (left: x=4..12, y=5..7) and far converging nose fork (right: x=34..44)
  hline(img, 5, 13, 5, W[0])
  hline(img, 5, 13, 6, W[6])
  px(img, 10, 6, W[4])
  hline(img, 5, 13, 7, W[0])
  px(img, 4, 6, W[0])

  for x in range(34, 44):
    fy = 6 + (x - 34) // 2
    px(img, x, fy, W[0])
    px(img, x, fy + 1, W[5])
    px(img, x, fy + 2, W[3])
    px(img, x, fy + 3, W[0])

  # One broad wheel beneath its nose (x=34..44, y=16..28)
  # 3-4px wide iron-shod cylindrical barrel tread + circular wooden wheel face
  wheel_pixels = {}
  for y in range(16, 29):
    for x in range(34, 45):
      dy = (y - 22.5) / 5.6
      if abs(dy) > 1.0:
        continue
      span_back = 3.2 * math.sqrt(max(0.0, 1.0 - dy * dy))
      span_front = 3.6 * math.sqrt(max(0.0, 1.0 - dy * dy))
      x_left = int(round(37.2 - span_back))
      x_face_left = int(round(40.2 - span_front))
      x_right = int(round(40.2 + span_front))
      if x_left <= x <= x_right:
        wheel_pixels[(x, y)] = (x_left, x_face_left, x_right, dy)

  for (x, y), (x_left, x_face_left, x_right, dy) in wheel_pixels.items():
    is_border = any(
        (x + dx, y + dy2) not in wheel_pixels
        for dx, dy2 in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    if is_border:
      px(img, x, y, ST[0])
    elif x <= x_face_left:
      # Broad iron rolling tread
      if y <= 19:
        c = ST[5] if x < x_face_left else ST[4]
      elif y <= 22:
        c = ST[4] if (y % 2 == 0) else ST[3]
      elif y <= 25:
        c = ST[2]
      else:
        c = ST[1]
      px(img, x, y, c)
    else:
      # Side wheel face: outer iron rim + inner wooden disk + central axle hub
      dist_face = math.hypot((x - 40.2) / 3.6, (y - 22.5) / 5.6)
      if dist_face > 0.74:
        px(img, x, y, ST[3] if y < 22 else ST[1])
      elif abs(x - 40) <= 1 and abs(y - 22.5) <= 1.0:
        px(img, x, y, ST[5] if (x == 40 and y == 22) else ST[2])
      else:
        if x == 40 or y == 22:
          px(img, x, y, W[1])  # spoke seam
        elif y < 22 and x <= 40:
          px(img, x, y, W[4])
        elif y <= 24:
          px(img, x, y, W[3])
        else:
          px(img, x, y, W[2])

  # Wooden axle fork descending from nose to wheel hub
  vline(img, 39, 15, 21, W[0])
  vline(img, 40, 15, 21, W[4])
  vline(img, 41, 15, 21, W[0])
  px(img, 40, 22, ST[5])

  # Deep blue canvas sling - top plane opening (x=12..35, y=5..12)
  for x in range(12, 35):
    # Far rail canvas lashing loops alternating with wood pole glimpses
    if x in (13, 19, 25, 31):
      px(img, x, 5, W[0])
      px(img, x, 6, W[5])
      px(img, x, 7, B[0])
    else:
      px(img, x, 5, B[0])
      px(img, x, 6, B[4] if x < 27 else B[3])
      px(img, x, 7, B[2])

    for y in range(8, 13):
      if x <= 13 or y == 8:
        c = B[1]
      elif y <= 10:
        c = B[2]
      else:
        c = B[3]
      px(img, x, y, c)
  vline(img, 12, 6, 12, B[0])
  vline(img, 35, 7, 12, B[0])

  # Folded pale sailcloth laundry mound nestled inside left-center of sling cavity
  for y in range(9, 13):
    for x in range(15, 23):
      if (x == 15 and y == 9) or (x == 22 and y == 9):
        continue
      if y == 9:
        c = CW[4]
      elif y == 10 and x <= 19:
        c = CW[5]
      elif (x + y) % 4 == 0:
        c = CW[2]
      else:
        c = CW[3]
      px(img, x, y, c)

  # Deep blue canvas sling - heavy bulging belly between handles (x=13..34, y=15..26)
  def belly_bottom(x):
    if x <= 13 or x >= 34:
      return 19
    if x == 14 or x == 33:
      return 21
    if x == 15 or x == 32:
      return 23
    if x <= 17 or x >= 30:
      return 25
    return 26

  sling_belly = set()
  for x in range(13, 35):
    yb = belly_bottom(x)
    for y in range(15, yb + 1):
      sling_belly.add((x, y))

  for x, y in sling_belly:
    yb = belly_bottom(x)
    is_edge = (
        x == 13
        or x == 34
        or y == yb
        or (x - 1, y) not in sling_belly
        or (x + 1, y) not in sling_belly
    )
    if is_edge:
      px(img, x, y, B[0])
      continue

    u = (x - 19.0) / 10.5
    v = (y - 17.5) / 6.2
    d = math.hypot(u, v)
    if y >= yb - 1:
      c = B[1]
    elif (x in (16, 17, 18) and y == 17) or (x in (15, 16) and y == 18):
      c = B[5]
    elif d < 0.55:
      c = B[4]
    elif d < 1.15:
      c = B[3]
    elif d < 1.60:
      c = B[2]
    else:
      c = B[1]

    # Subtle diagonal canvas gather folds toward corners
    if x - y == -2 and 14 <= x <= 17:
      c = B[4]
    elif x + y == 49 and 29 <= x <= 32:
      c = B[1]
    px(img, x, y, c)

  # Near wooden rear stand leg & short brace (x=12..14, y=15..27)
  rect(img, 12, 15, 14, 27, W[0])
  for y in range(16, 27):
    px(img, 13, y, W[5] if y < 22 else W[4])
  px(img, 15, 22, W[0])
  px(img, 15, 21, W[3])
  px(img, 16, 20, W[3])
  px(img, 16, 21, W[0])

  # Near wooden handle grip, near sling rim rail, and converging nose cap (x=2..45)
  hline(img, 3, 36, 12, W[0])
  hline(img, 3, 26, 13, W[6])
  hline(img, 27, 36, 13, W[5])
  hline(img, 3, 25, 14, W[4])
  hline(img, 26, 36, 14, W[3])
  hline(img, 3, 36, 15, W[0])
  vline(img, 2, 13, 14, W[0])
  px(img, 9, 13, W[4])
  px(img, 9, 14, W[2])

  # Wooden nose bracket converging above the broad wheel (x=36..45, y=11..15)
  rect(img, 36, 12, 44, 15, W[0])
  hline(img, 36, 43, 11, W[0])
  hline(img, 36, 41, 12, W[5])
  hline(img, 42, 44, 12, W[6])
  hline(img, 36, 41, 13, W[4])
  hline(img, 42, 44, 13, W[4])
  hline(img, 36, 44, 14, W[2])
  vline(img, 45, 12, 14, W[0])
  # Iron nose reinforcement band
  vline(img, 43, 12, 14, ST[4])
  px(img, 43, 14, ST[2])

  # Striped shirt draped over the near rim (x=19..28, y=10..22)
  shirt_shape = {}
  for y in range(10, 23):
    if y == 10:
      xs = range(20, 26)
    elif y == 11:
      xs = range(19, 27)
    elif y in (12, 13, 14):
      xs = range(19, 28)
    elif y in (15, 16, 17):
      xs = range(19, 29)
    elif y in (18, 19):
      xs = range(19, 29)
    elif y == 20:
      xs = range(19, 25)
    elif y == 21:
      xs = range(19, 25)
    else:
      xs = range(20, 24)

    for x in xs:
      # Gap notch between hanging shirt body (x<=24) and angled right sleeve (x>=25) at y>=19
      if y == 19 and x == 25:
        continue
      is_red_stripe = y in (12, 15, 18, 21)
      ramp_name = "red" if is_red_stripe else "white"
      shirt_shape[(x, y)] = ramp_name

  # Cast shadow from draped shirt onto the blue canvas sling (1px right & below)
  for x, y in shirt_shape:
    for sx, sy in ((x + 1, y + 1), (x, y + 1)):
      if (sx, sy) not in shirt_shape and (sx, sy) in sling_belly:
        yb = belly_bottom(sx)
        if sy < yb and 14 < sx < 34:
          px(img, sx, sy, B[1])

  # Render striped shirt with ramp-locked outlines and top-left fold shading
  for (x, y), ramp_name in shirt_shape.items():
    ramp = R if ramp_name == "red" else WH
    is_outline = any(
        (x + dx, y + dy) not in shirt_shape
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    if is_outline:
      px(img, x, y, ramp[0])
      continue

    in_sleeve = x >= 25 and y >= 15
    is_fold_seam = x == 24 and 16 <= y <= 18

    if ramp_name == "red":
      if is_fold_seam:
        c = R[1]
      elif y <= 13:
        c = R[5] if x <= 23 else R[4]
      elif in_sleeve:
        c = R[2]
      else:
        c = R[4] if x <= 22 else R[3]
    else:
      if is_fold_seam:
        c = WH[2]
      elif y <= 13:
        c = WH[6]
      elif y == 14:
        c = WH[5]
      elif in_sleeve:
        c = WH[4] if y <= 16 else WH[3]
      else:
        c = WH[5] if x <= 22 else WH[4]
    px(img, x, y, c)

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
  w, h = img.size
  pixels = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
        )


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")
  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-keel-rocking-crib", (48, 32), draw_keel_rocking_crib),
      ("fa-rum-jug-bookends", (32, 32), draw_rum_jug_bookends),
      ("fa-sailcloth-laundry-barrow", (48, 32), draw_sailcloth_laundry_barrow),
  ]

  for sprite_id, size, builder in sprites:
    img = builder()
    validate_sprite(img, size, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
  main()