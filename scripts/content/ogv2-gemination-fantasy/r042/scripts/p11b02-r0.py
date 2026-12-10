import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(color) for ramp in PALETTE.values() for color in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
  r, g, b = hex_to_rgb(PALETTE[ramp][idx])
  return (r, g, b, 255)


def put(
    px,
    w: int,
    h: int,
    x: int,
    y: int,
    rgba: tuple[int, int, int, int],
) -> None:
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = rgba


def hline(
    px,
    w: int,
    h: int,
    x0: int,
    x1: int,
    y: int,
    rgba: tuple[int, int, int, int],
) -> None:
  for x in range(x0, x1 + 1):
    put(px, w, h, x, y, rgba)


def draw_line_pts(
    x0: int, y0: int, x1: int, y1: int
) -> list[tuple[int, int]]:
  pts: list[tuple[int, int]] = []
  dx = abs(x1 - x0)
  dy = -abs(y1 - y0)
  sx = 1 if x0 < x1 else -1
  sy = 1 if y0 < y1 else -1
  err = dx + dy
  x, y = x0, y0
  while True:
    pts.append((x, y))
    if x == x1 and y == y1:
      break
    e2 = 2 * err
    if e2 >= dy:
      err += dy
      x += sx
    if e2 <= dx:
      err += dx
      y += sy
  return pts


def draw_fan_pages() -> Image.Image:
  """Draw 'fa-library-fan-pages' at exact 32x16 px in strict 3/4 top-down view."""
  w, h = 32, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  # Soft opaque contact shadow along the bottom resting plane
  hline(px, w, h, 2, 29, 15, c("asphalt", 1))
  hline(px, w, h, 4, 27, 15, c("asphalt", 0))

  # Left splayed dark leather hardcover board in 3/4 depth (y=7..14, x=1..13)
  hline(px, w, h, 4, 5, 7, c("darkwood", 0))
  put(px, w, h, 3, 8, c("darkwood", 0))
  put(px, w, h, 4, 8, c("yellow", 3))  # rear brass corner protector
  put(px, w, h, 5, 8, c("wood", 3))

  put(px, w, h, 2, 9, c("darkwood", 0))
  hline(px, w, h, 3, 5, 9, c("wood", 3))

  put(px, w, h, 2, 10, c("darkwood", 0))
  hline(px, w, h, 3, 5, 10, c("wood", 4))

  put(px, w, h, 1, 11, c("darkwood", 0))
  put(px, w, h, 2, 11, c("wood", 5))
  hline(px, w, h, 3, 5, 11, c("wood", 4))

  put(px, w, h, 1, 12, c("darkwood", 0))
  put(px, w, h, 2, 12, c("yellow", 4))  # front brass corner top glint
  hline(px, w, h, 3, 5, 12, c("wood", 4))

  put(px, w, h, 1, 13, c("darkwood", 0))
  put(px, w, h, 2, 13, c("yellow", 3))
  put(px, w, h, 3, 13, c("yellow", 2))
  hline(px, w, h, 4, 12, 13, c("wood", 2))
  put(px, w, h, 13, 13, c("darkwood", 2))
  hline(px, w, h, 1, 13, 14, c("darkwood", 0))

  # Right splayed dark leather hardcover board in 3/4 depth (y=7..14, x=18..30)
  hline(px, w, h, 26, 27, 7, c("darkwood", 0))
  put(px, w, h, 26, 8, c("wood", 1))
  put(px, w, h, 27, 8, c("yellow", 1))
  put(px, w, h, 28, 8, c("darkwood", 0))

  hline(px, w, h, 26, 28, 9, c("wood", 1))
  put(px, w, h, 29, 9, c("darkwood", 0))

  hline(px, w, h, 26, 28, 10, c("wood", 2))
  put(px, w, h, 29, 10, c("darkwood", 0))

  hline(px, w, h, 26, 28, 11, c("wood", 2))
  put(px, w, h, 29, 11, c("wood", 1))
  put(px, w, h, 30, 11, c("darkwood", 0))

  hline(px, w, h, 26, 28, 12, c("wood", 2))
  put(px, w, h, 29, 12, c("yellow", 2))
  put(px, w, h, 30, 12, c("darkwood", 0))

  put(px, w, h, 18, 13, c("darkwood", 1))
  hline(px, w, h, 19, 27, 13, c("darkwood", 2))
  put(px, w, h, 28, 13, c("yellow", 2))
  put(px, w, h, 29, 13, c("yellow", 1))
  put(px, w, h, 30, 13, c("darkwood", 0))
  hline(px, w, h, 18, 30, 14, c("darkwood", 0))

  # Central dark leather spine hub on the desk (x=13..18, y=12..14)
  hline(px, w, h, 13, 18, 14, c("darkwood", 0))
  put(px, w, h, 14, 13, c("wood", 2))
  put(px, w, h, 15, 13, c("darkwood", 0))  # open spine hollow
  put(px, w, h, 16, 13, c("darkwood", 0))
  put(px, w, h, 17, 13, c("darkwood", 2))

  # Semicircular fanned page block: explicit per-column top arc & front 3/4 rim
  # Crown peaks cleanly at center x=15..16 (y_top=1, y_rim=5) with subtle sheaf steps
  y_top_map = {
      5: 8,
      6: 6,
      7: 5,
      8: 4,
      9: 3,
      10: 3,
      11: 2,
      12: 2,
      13: 1,
      14: 1,
      15: 1,
      16: 1,
      17: 1,
      18: 1,
      19: 2,
      20: 2,
      21: 3,
      22: 3,
      23: 4,
      24: 5,
      25: 6,
      26: 8,
  }
  y_rim_map = {
      5: 11,
      6: 10,
      7: 9,
      8: 8,
      9: 7,
      10: 7,
      11: 6,
      12: 6,
      13: 5,
      14: 5,
      15: 5,
      16: 5,
      17: 5,
      18: 5,
      19: 6,
      20: 6,
      21: 7,
      22: 7,
      23: 8,
      24: 9,
      25: 10,
      26: 11,
  }

  # Fill 3/4 top curved surface of the fanned page block + front cross-section face
  for x in range(5, 27):
    yt = y_top_map[x]
    yr = y_rim_map[x]

    # Top plane shading (lit from top-left)
    if x <= 12:
      top_col = c("white", 6)
    elif x <= 17:
      top_col = c("cream", 6)
    elif x <= 21:
      top_col = c("cream", 5)
    elif x <= 24:
      top_col = c("cream", 4)
    else:
      top_col = c("cream", 3)

    for y in range(yt + 1, yr):
      put(px, w, h, x, y, top_col)

    # Front semicircular rim highlight separating top plane from front face
    if x <= 15:
      rim_col = c("white", 6)
    elif x <= 21:
      rim_col = c("cream", 5)
    else:
      rim_col = c("cream", 4)
    put(px, w, h, x, yr, rim_col)

    # Front fanned cross-section base shading
    if x <= 12:
      face_col = c("cream", 5)
    elif x <= 18:
      face_col = c("cream", 4)
    elif x <= 23:
      face_col = c("cream", 3)
    else:
      face_col = c("cream", 2)

    for y in range(yr + 1, 13):
      put(px, w, h, x, y, face_col)

  # Outer lowermost fanned sheaf edges resting on left and right covers at y=12
  put(px, w, h, 4, 11, c("cream", 0))
  put(px, w, h, 4, 12, c("cream", 3))
  hline(px, w, h, 5, 13, 12, c("cream", 3))
  hline(px, w, h, 18, 26, 12, c("cream", 2))
  put(px, w, h, 27, 11, c("cream", 0))
  put(px, w, h, 27, 12, c("cream", 2))

  # Paper block material outline (cream[0]) along the exposed top semicircle
  for x in range(5, 27):
    yt = y_top_map[x]
    put(px, w, h, x, yt, c("cream", 0))
    # Fill vertical steps in the outline so there are no diagonal corner leaks
    if x > 5 and y_top_map[x - 1] > yt:
      for y_step in range(yt, y_top_map[x - 1]):
        put(px, w, h, x, y_step, c("cream", 0))
    if x < 26 and y_top_map[x + 1] > yt:
      for y_step in range(yt, y_top_map[x + 1]):
        put(px, w, h, x, y_step, c("cream", 0))
  put(px, w, h, 5, 9, c("cream", 0))
  put(px, w, h, 5, 10, c("cream", 0))
  put(px, w, h, 26, 9, c("cream", 0))
  put(px, w, h, 26, 10, c("cream", 0))

  # Front-to-back sheaf creases across the 3/4 top surface of the page block
  top_creases = [
      (8, c("cream", 4)),
      (11, c("cream", 4)),
      (15, c("cream", 4)),
      (20, c("cream", 3)),
      (23, c("cream", 2)),
  ]
  for cx_line, col in top_creases:
    for y in range(y_top_map[cx_line] + 1, y_rim_map[cx_line]):
      put(px, w, h, cx_line, y, col)

  # Crisp thin radial page lines fanning outward from the bottom-center spine
  spokes = [
      ((6, 10), (12, 12), c("cream", 2)),
      ((8, 8), (13, 11), c("cream", 2)),
      ((11, 6), (14, 10), c("cream", 2)),
      ((15, 6), (15, 9), c("cream", 2)),
      ((20, 6), (17, 10), c("cream", 2)),
      ((23, 8), (18, 11), c("cream", 1)),
      ((25, 10), (19, 12), c("cream", 1)),
  ]
  for (x0, y0), (x1, y1), col in spokes:
    for lx, ly in draw_line_pts(x0, y0, x1, y1):
      put(px, w, h, lx, ly, col)

  # Spine binding notch & endband where radial sheaves meet the leather spine
  put(px, w, h, 14, 12, c("wood", 2))
  put(px, w, h, 15, 11, c("cream", 1))
  put(px, w, h, 16, 11, c("cream", 1))
  put(px, w, h, 15, 12, c("wood", 1))
  put(px, w, h, 16, 12, c("wood", 0))
  put(px, w, h, 17, 12, c("wood", 1))

  return img


def draw_flap_case() -> Image.Image:
  """Draw 'fa-library-flap-case' at exact 32x32 px in strict 3/4 top-down view."""
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  draw = ImageDraw.Draw(img)

  # Soft opaque contact shadow underneath the rectangular leather case
  hline(px, w, h, 3, 28, 29, c("asphalt", 1))
  hline(px, w, h, 4, 27, 29, c("asphalt", 0))
  hline(px, w, h, 5, 26, 30, c("asphalt", 1))

  # Main rectangular leather case silhouette (x=3..28, y=6..28) - NO side wings
  hline(px, w, h, 4, 27, 6, c("wood", 0))
  hline(px, w, h, 4, 27, 28, c("wood", 0))
  for y in range(7, 28):
    put(px, w, h, 3, y, c("wood", 0))
    put(px, w, h, 28, y, c("wood", 0))

  # 3/4 Top Plane of the rectangular leather case (y=7..13, ~35% of case height)
  hline(px, w, h, 4, 16, 7, c("cedar", 5))
  hline(px, w, h, 17, 27, 7, c("cedar", 4))
  for y in range(7, 14):
    put(px, w, h, 4, y, c("cedar", 5) if y <= 11 else c("cedar", 4))
    put(px, w, h, 5, y, c("cedar", 4))
    put(px, w, h, 26, y, c("cedar", 3))
    put(px, w, h, 27, y, c("cedar", 2))

  # Recessed top manuscript slot (y=8..9, x=6..25) behind the front flap hinge
  hline(px, w, h, 6, 25, 8, c("wood", 1))
  hline(px, w, h, 6, 25, 9, c("wood", 0))

  # Papers peeking out of the top slot (y=2..8, strictly inside case width x=6..25)
  # Sheet 3: right lower page corner
  hline(px, w, h, 20, 24, 4, c("cream", 0))
  for y in range(5, 8):
    put(px, w, h, 25, y, c("cream", 0))
    for x in range(20, 25):
      put(px, w, h, x, y, c("cream", 4) if y == 5 else c("cream", 3))
  hline(px, w, h, 20, 24, 8, c("cream", 2))

  # Sheet 2: middle-right staggered manuscript page
  hline(px, w, h, 14, 21, 3, c("cream", 0))
  for y in range(4, 9):
    put(px, w, h, 22, y, c("cream", 0) if y < 6 else c("cream", 1))
    for x in range(14, 22):
      put(px, w, h, x, y, c("cream", 5) if y <= 5 else c("cream", 4))
  # Subtle ink script dashes on Sheet 2
  hline(px, w, h, 19, 20, 5, c("cream", 2))
  hline(px, w, h, 19, 20, 7, c("cream", 2))

  # Sheet 1: front-left crisp manuscript page with dog-ear corner at top-right
  hline(px, w, h, 7, 16, 2, c("cream", 0))
  put(px, w, h, 17, 3, c("cream", 0))
  put(px, w, h, 18, 4, c("cream", 0))
  for y in range(3, 9):
    put(px, w, h, 6, y, c("cream", 0))
  for y in range(5, 9):
    put(px, w, h, 18, y, c("cream", 1))
    put(px, w, h, 19, y, c("cream", 3))  # 1px overlap shadow on Sheet 2

  for y in range(3, 9):
    max_x = 15 if y == 3 else (16 if y == 4 else 17)
    for x in range(7, max_x + 1):
      if y == 3 or x == 7:
        col = c("white", 6)
      elif x + y <= 18:
        col = c("cream", 6)
      else:
        col = c("cream", 5)
      put(px, w, h, x, y, col)

  # Dog-ear folded corner detail on Sheet 1
  put(px, w, h, 16, 3, c("cream", 3))
  put(px, w, h, 16, 4, c("cream", 2))
  put(px, w, h, 17, 4, c("cream", 4))

  # Subtle manuscript ink text lines on Sheet 1
  hline(px, w, h, 9, 11, 5, c("cream", 2))
  hline(px, w, h, 13, 14, 5, c("cream", 2))
  hline(px, w, h, 9, 10, 7, c("cream", 2))
  hline(px, w, h, 12, 14, 7, c("cream", 2))

  # Lower front face of the leather case body (y=14..27, x=4..27)
  draw.rectangle([4, 14, 27, 27], fill=c("cedar", 2))
  for y in range(14, 28):
    for x in range(4, 28):
      if x == 4:
        col = c("cedar", 3) if y <= 21 else c("cedar", 2)
      elif x == 27:
        col = c("cedar", 1) if y <= 21 else c("wood", 1)
      elif y == 27:
        col = c("wood", 1)
      elif x >= 16:
        col = c("cedar", 1)
      else:
        col = c("cedar", 2)
      put(px, w, h, x, y, col)

  # Subtle bottom leather welt stitching along lower case body (y=26)
  for sx in range(6, 26, 2):
    if sx in (14, 15, 16, 17):
      continue
    put(px, w, h, sx, 26, c("cedar", 3) if sx < 15 else c("cedar", 2))

  # Single big leather flap: top fold surface (y=9..13, x=5..26)
  hline(px, w, h, 6, 25, 9, c("cedar", 1))  # top hinge seam in front of slot
  put(px, w, h, 5, 9, c("cedar", 0))
  put(px, w, h, 26, 9, c("cedar", 0))

  for y in range(10, 13):
    put(px, w, h, 5, y, c("cedar", 1))
    put(px, w, h, 26, y, c("cedar", 1))
    for x in range(6, 26):
      put(px, w, h, x, y, c("cedar", 5) if x <= 17 else c("cedar", 4))

  # Rounded 3/4 top-front fold ridge catching top-left light (y=13, x=5..26)
  put(px, w, h, 5, 13, c("cedar", 0))
  put(px, w, h, 26, 13, c("cedar", 0))
  hline(px, w, h, 6, 18, 13, c("cedar", 6))
  hline(px, w, h, 19, 25, 13, c("cedar", 5))

  # Cast shadow on the lower front case wall directly under the big flap
  hline(px, w, h, 7, 24, 23, c("wood", 1))
  put(px, w, h, 5, 21, c("wood", 1))
  put(px, w, h, 6, 22, c("wood", 1))
  put(px, w, h, 26, 21, c("wood", 1))
  put(px, w, h, 25, 22, c("wood", 1))

  # Single big front flap hanging over the front face (y=14..22, x=5..26)
  for y in range(14, 21):
    put(px, w, h, 5, y, c("cedar", 0))
    put(px, w, h, 26, y, c("wood", 0))
  put(px, w, h, 6, 21, c("cedar", 0))
  put(px, w, h, 25, 21, c("wood", 0))
  hline(px, w, h, 7, 24, 22, c("wood", 0))

  for y in range(14, 22):
    x_min = 6 if y <= 20 else 7
    x_max = 25 if y <= 20 else 24
    for x in range(x_min, x_max + 1):
      val = (x - 6) * 0.55 + (y - 14) * 0.9
      if val < 4.5:
        col = c("cedar", 5)
      elif val < 10.2:
        col = c("cedar", 4)
      elif val < 15.0:
        col = c("cedar", 3)
      else:
        col = c("cedar", 2)
      put(px, w, h, x, y, col)

  # Fine saddle-stitching inset along the perimeter of the big leather flap
  for sy in (15, 17, 19):
    put(px, w, h, 7, sy, c("cedar", 6))
    put(px, w, h, 24, sy, c("cedar", 4))
  for sx in (9, 11):
    put(px, w, h, sx, 20, c("cedar", 5))
  for sx in (20, 22):
    put(px, w, h, sx, 20, c("cedar", 4))

  # Central dark-leather vertical buckle strap (x=14..17, y=17..27)
  hline(px, w, h, 14, 17, 17, c("wood", 1))
  for y in range(18, 20):
    put(px, w, h, 14, y, c("wood", 1))
    put(px, w, h, 15, y, c("wood", 4))
    put(px, w, h, 16, y, c("wood", 3))
    put(px, w, h, 17, y, c("wood", 0))

  # Lower strap tail below buckle
  for y in (25, 26):
    put(px, w, h, 14, y, c("wood", 0))
    put(px, w, h, 15, y, c("wood", 3))
    put(px, w, h, 16, y, c("wood", 2))
    put(px, w, h, 17, y, c("wood", 0))
  put(px, w, h, 15, 25, c("wood", 0))  # punched strap hole
  hline(px, w, h, 15, 16, 27, c("wood", 0))

  # Central brass rectangular buckle frame + center prong (x=13..18, y=20..24)
  put(px, w, h, 13, 20, c("yellow", 0))
  put(px, w, h, 14, 20, c("yellow", 5))
  put(px, w, h, 15, 20, c("yellow", 5))
  put(px, w, h, 16, 20, c("yellow", 4))
  put(px, w, h, 17, 20, c("yellow", 3))
  put(px, w, h, 18, 20, c("yellow", 0))

  put(px, w, h, 13, 21, c("yellow", 4))
  put(px, w, h, 14, 21, c("wood", 1))
  put(px, w, h, 15, 21, c("yellow", 5))
  put(px, w, h, 16, 21, c("yellow", 3))
  put(px, w, h, 17, 21, c("wood", 1))
  put(px, w, h, 18, 21, c("yellow", 2))

  put(px, w, h, 13, 22, c("yellow", 4))
  put(px, w, h, 14, 22, c("wood", 2))
  put(px, w, h, 15, 22, c("yellow", 4))
  put(px, w, h, 16, 22, c("wood", 1))
  put(px, w, h, 17, 22, c("wood", 1))
  put(px, w, h, 18, 22, c("yellow", 2))

  put(px, w, h, 13, 23, c("yellow", 3))
  put(px, w, h, 14, 23, c("yellow", 4))
  put(px, w, h, 15, 23, c("yellow", 4))
  put(px, w, h, 16, 23, c("yellow", 3))
  put(px, w, h, 17, 23, c("yellow", 2))
  put(px, w, h, 18, 23, c("yellow", 1))

  hline(px, w, h, 13, 18, 24, c("yellow", 0))

  return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )

  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      x = idx % expected_size[0]
      y = idx // expected_size[0]
      raise ValueError(
          f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
      )
    if a == 255 and (r, g, b) not in ALLOWED_RGBS:
      x = idx % expected_size[0]
      y = idx // expected_size[0]
      raise ValueError(
          f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
      )


def main() -> None:
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-library-fan-pages", (32, 16), draw_fan_pages()),
      ("fa-library-flap-case", (32, 32), draw_flap_case()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()