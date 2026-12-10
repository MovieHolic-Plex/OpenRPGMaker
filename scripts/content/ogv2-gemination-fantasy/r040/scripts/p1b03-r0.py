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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in RAMP.values() for c in shades
}


def set_px(
    img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]
) -> None:
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def hspan(
    img: Image.Image,
    x0: int,
    x1: int,
    y: int,
    color: tuple[int, int, int, int],
) -> None:
  for x in range(x0, x1 + 1):
    set_px(img, x, y, color)


def hrow(
    img: Image.Image,
    x0: int,
    y: int,
    colors: list[tuple[int, int, int, int]],
) -> None:
  for i, c in enumerate(colors):
    set_px(img, x0 + i, y, c)


def draw_spiral_end(
    img: Image.Image,
    x0: int,
    y0: int,
    backed_left: int,
    backed_right: int,
) -> None:
  """Draws a 12x7 rounded poultice cloth spiral end facing forward."""
  cr = RAMP["cream"]
  yl = RAMP["yellow"]
  ms = RAMP["moss"]

  # dy = 0: top rim separating front spiral face from receding cylinder top plane
  for dx in range(2, 10):
    if backed_left <= dx <= backed_right:
      c = cr[2] if dx <= 6 else cr[1]
    else:
      c = cr[0]
    set_px(img, x0 + dx, y0 + 0, c)

  # dy = 1: bright top outer cloth wrap
  hrow(
      img,
      x0 + 1,
      y0 + 1,
      [
          cr[0],
          cr[5],
          cr[6],
          cr[6],
          cr[5],
          cr[5],
          cr[5],
          cr[4],
          cr[3],
          cr[0],
      ],
  )

  # dy = 2: upper spiral seam (dx = 3..8) + chamomile fleck
  hrow(
      img,
      x0 + 0,
      y0 + 2,
      [
          cr[0],
          cr[5],
          cr[5],
          cr[1],
          cr[1],
          cr[1],
          cr[1],
          cr[1],
          cr[1],
          cr[4],
          cr[3],
          cr[0],
      ],
  )

  # dy = 3: inner core cloth + golden chamomile flecks + left/right spiral walls
  hrow(
      img,
      x0 + 0,
      y0 + 3,
      [
          cr[0],
          cr[5],
          cr[1],
          cr[5],
          cr[6],
          yl[4],
          ms[3],
          cr[4],
          cr[4],
          cr[1],
          cr[3],
          cr[0],
      ],
  )

  # dy = 4: inner lower spiral turn (dx = 3..6) + outer right spiral turn (dx = 9)
  hrow(
      img,
      x0 + 0,
      y0 + 4,
      [
          cr[0],
          cr[4],
          cr[4],
          cr[1],
          cr[1],
          cr[2],
          cr[2],
          yl[3],
          cr[3],
          cr[1],
          cr[2],
          cr[0],
      ],
  )

  # dy = 5: shaded lower cloth wrap + outer spiral tail at dx = 8
  hrow(
      img,
      x0 + 1,
      y0 + 5,
      [
          cr[0],
          cr[3],
          cr[3],
          cr[3],
          cr[3],
          cr[2],
          cr[2],
          cr[1],
          cr[2],
          cr[0],
      ],
  )

  # dy = 6: bottom outline
  hspan(img, x0 + 2, x0 + 9, y0 + 6, cr[0])


def draw_chamomile_poultice_rolls() -> Image.Image:
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  cr = RAMP["cream"]
  gr = RAMP["green"]
  asp = RAMP["asphalt"]

  # 1. Opaque contact shadow beneath the bundle
  hspan(img, 5, 26, 15, asp[1])
  hspan(img, 6, 13, 15, asp[0])
  hspan(img, 18, 25, 15, asp[0])
  hrow(img, 3, 14, [asp[1], asp[0], asp[0]])
  hspan(img, 15, 16, 14, asp[0])
  hrow(img, 26, 14, [asp[0], asp[0], asp[1]])

  # 2. Central bundle core fill (prevents any pinhole gaps between the 3 rolls)
  for y in range(6, 12):
    hspan(img, 10, 21, y, cr[1])

  # 3. Receding 3/4 cylindrical top/side planes of bottom-left and bottom-right rolls
  # Bottom-left roll back & top plane (x = 4..10, y = 3..8)
  hspan(img, 7, 10, 3, cr[0])
  hrow(img, 6, 4, [cr[0], cr[5], cr[5], cr[4], cr[3]])
  hrow(img, 5, 5, [cr[0], cr[4], cr[5], cr[5], cr[4], cr[3]])
  hrow(img, 4, 6, [cr[0], cr[4], cr[5], cr[5], cr[4], cr[3], cr[2]])
  hrow(img, 4, 7, [cr[0], cr[4], cr[5], cr[6], cr[5], cr[4], cr[3], cr[2]])
  hrow(img, 4, 8, [cr[0], cr[4]])

  # Bottom-right roll back & top plane (x = 21..27, y = 3..8)
  hspan(img, 21, 24, 3, cr[0])
  hrow(img, 21, 4, [cr[2], cr[4], cr[4], cr[3], cr[0]])
  hrow(img, 21, 5, [cr[2], cr[3], cr[4], cr[3], cr[2], cr[0]])
  hrow(img, 21, 6, [cr[1], cr[3], cr[4], cr[3], cr[2], cr[2], cr[0]])
  hrow(img, 20, 7, [cr[1], cr[2], cr[4], cr[4], cr[3], cr[2], cr[2], cr[0]])
  hrow(img, 26, 8, [cr[2], cr[0]])

  # 4. Green strap wrapping down left and right flanks of the lower rolls
  # Left flank strap
  hrow(img, 5, 5, [gr[0], gr[3], gr[4], gr[4], gr[3], gr[2]])
  hrow(img, 4, 6, [gr[0], gr[2], gr[3], gr[4], gr[3], gr[2], gr[1]])
  hrow(img, 3, 7, [gr[0], gr[3], gr[2], cr[3], cr[4], cr[3], cr[2]])
  hrow(img, 3, 8, [gr[0], gr[2]])
  hrow(img, 3, 9, [gr[0], gr[1]])
  set_px(img, 3, 10, gr[0])

  # Right flank strap
  hrow(img, 21, 5, [gr[1], gr[2], gr[3], gr[2], gr[1], gr[0]])
  hrow(img, 21, 6, [gr[1], gr[1], gr[2], gr[2], gr[1], gr[1], gr[0]])
  hrow(img, 22, 7, [cr[1], cr[2], cr[3], cr[2], gr[2], gr[1], gr[0]])
  hrow(img, 27, 8, [gr[1], gr[0]])
  hrow(img, 27, 9, [gr[1], gr[0]])
  set_px(img, 28, 10, gr[0])

  # 5. Front spiral cloth faces of bottom-left (x0=4, y0=8) and bottom-right (x0=16, y0=8) rolls
  draw_spiral_end(img, 4, 8, backed_left=2, backed_right=9)
  draw_spiral_end(img, 16, 8, backed_left=2, backed_right=9)

  # Soft cast shadow from the top roll onto the inner shoulders of the bottom two rolls
  bright_cloth = {cr[4], cr[5], cr[6]}
  for sx, sy in [
      (11, 11),
      (12, 12),
      (13, 12),
      (14, 12),
      (20, 11),
      (17, 12),
      (18, 12),
      (19, 12),
  ]:
    if img.getpixel((sx, sy)) in bright_cloth:
      set_px(img, sx, sy, cr[2])

  # 6. Top-center roll receding 3/4 top plane (x = 10..21, y = 0..4)
  hspan(img, 12, 19, 0, cr[0])
  hrow(
      img,
      11,
      1,
      [
          cr[0],
          cr[5],
          cr[6],
          cr[6],
          cr[5],
          cr[5],
          cr[4],
          cr[4],
          cr[3],
          cr[0],
      ],
  )
  # Front top plane of top roll visible in front of the green strap at y = 4
  hrow(
      img,
      10,
      4,
      [
          cr[0],
          cr[4],
          cr[5],
          cr[6],
          cr[6],
          cr[5],
          cr[5],
          cr[4],
          cr[4],
          cr[3],
          cr[2],
          cr[0],
      ],
  )

  # 7. Continuous green strap crossing over the top roll (y = 2..3) & bridging into flanks (y = 4)
  hrow(
      img,
      10,
      2,
      [
          gr[0],
          gr[3],
          gr[4],
          gr[4],
          gr[5],
          gr[4],
          gr[2],
          gr[3],
          gr[3],
          gr[2],
          gr[1],
          gr[0],
      ],
  )
  hrow(
      img,
      10,
      3,
      [
          gr[0],
          gr[2],
          gr[3],
          gr[3],
          gr[4],
          gr[3],
          gr[1],
          gr[2],
          gr[2],
          gr[1],
          gr[1],
          gr[0],
      ],
  )
  # Tucked knot / overlap detail on the top strap
  hrow(img, 14, 1, [gr[0], gr[0]])
  set_px(img, 16, 2, gr[1])
  set_px(img, 16, 3, gr[0])
  # Diagonal strap bridge across the saddles at y = 4
  hrow(img, 7, 4, [gr[0], gr[3], gr[2]])
  hrow(img, 22, 4, [gr[2], gr[1], gr[0]])

  # 8. Top-center roll front spiral cloth face (x0=10, y0=5)
  draw_spiral_end(img, 10, 5, backed_left=2, backed_right=9)

  return img


def draw_bay_laurel_cone() -> Image.Image:
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  pav = RAMP["pavement"]
  yl = RAMP["yellow"]
  sl = RAMP["soil"]
  wd = RAMP["wood"]
  fl = RAMP["foliage"]

  # 1. Opaque contact shadow under the pot base
  hspan(img, 8, 24, 44, pav[1])
  hspan(img, 6, 26, 45, pav[1])
  hspan(img, 8, 24, 45, pav[0])
  hspan(img, 8, 24, 46, pav[1])
  hspan(img, 10, 22, 46, pav[0])

  # 2. Tapered yellow pot body (y = 39..45)
  for y in range(39, 46):
    if y <= 41:
      x_left, x_right = 8, 23
    else:
      x_left, x_right = 9, 22

    if y == 45:
      hspan(img, x_left, x_right, y, yl[0])
      continue

    for x in range(x_left, x_right + 1):
      if x == x_left or x == x_right:
        c = yl[0]
      elif y == 39:
        # Overhang cast shadow directly beneath the thick square rim
        c = yl[1] if x <= 20 else yl[0]
      else:
        rel = x - x_left
        span = x_right - x_left
        if rel == 1:
          c = yl[4]
        elif rel == 2:
          c = yl[4] if y <= 42 else yl[3]
        elif rel <= span - 5:
          c = yl[3]
        elif rel <= span - 3:
          c = yl[2]
        else:
          c = yl[1]
        # Subtle base molding ridge at y = 43..44
        if y == 43 and 2 <= rel <= span - 5:
          c = yl[4]
        elif y == 44 and 1 <= rel <= span - 3:
          c = yl[2] if rel <= span - 5 else yl[1]
      set_px(img, x, y, c)

  # 3. Thick square rim in strict 3/4 view (top plane y = 30..35, front slab y = 36..38)
  # Back outline of square rim top plane
  hspan(img, 7, 24, 30, yl[0])

  # y = 31: back flat ledge of rim top
  set_px(img, 7, 31, yl[0])
  hspan(img, 8, 17, 31, yl[4])
  hspan(img, 18, 23, 31, yl[3])
  set_px(img, 24, 31, yl[0])

  # y = 32..34: rim side ledges + dark potting soil bed inside (x = 10..21)
  for y in range(32, 35):
    xl, xr = (7, 24) if y == 32 else (6, 25)
    set_px(img, xl, y, yl[0])
    set_px(img, xr, y, yl[0])
    # Left top ledge of square rim
    for x in range(xl + 1, 9):
      set_px(img, x, y, yl[5] if x == xl + 1 else yl[4])
    # Inner left rim wall
    set_px(img, 9, y, yl[2])
    # Potting soil bed
    for x in range(10, 22):
      if y == 32:
        sc = sl[0] if x >= 15 else sl[1]
      elif y == 33:
        sc = sl[2] if x in (11, 12, 14) else (sl[0] if x >= 18 else sl[1])
      else:
        sc = (
            sl[3]
            if x in (11, 15)
            else (sl[2] if x <= 17 else (sl[1] if x <= 19 else sl[0]))
        )
      set_px(img, x, y, sc)
    # Inner right rim wall catching top-left light
    set_px(img, 22, y, yl[3])
    # Right top ledge of square rim
    for x in range(23, xr):
      set_px(img, x, y, yl[3] if x == 23 else yl[2])

  # y = 35: crisp front-top flat surface & bevel highlight of the thick square rim
  set_px(img, 6, 35, yl[0])
  hspan(img, 7, 17, 35, yl[5])
  hspan(img, 18, 22, 35, yl[4])
  hspan(img, 23, 24, 35, yl[3])
  set_px(img, 25, 35, yl[0])

  # y = 36..38: thick vertical front face of the square rim
  for y in range(36, 39):
    set_px(img, 6, y, yl[0])
    set_px(img, 25, y, yl[0])
    if y == 38:
      # Crisp bottom lip of the overhanging thick rim
      hspan(img, 7, 8, 38, yl[0])
      hspan(img, 9, 17, 38, yl[1])
      hspan(img, 18, 24, 38, yl[0])
    else:
      hspan(img, 7, 9, y, yl[4])
      hspan(img, 10, 17, y, yl[3])
      hspan(img, 18, 22, y, yl[2])
      hspan(img, 23, 24, y, yl[1])

  # 4. Short bare wooden trunk rising from the center of the soil (y = 27..33, x = 13..18)
  # Root flare in soil at y = 33
  hrow(img, 12, 33, [wd[0], wd[4], wd[4], wd[3], wd[2], wd[1], wd[0], sl[0]])
  for y in range(27, 33):
    if y <= 28:
      # Cast shadow directly under the laurel cone skirt
      hrow(img, 13, y, [wd[0], wd[2], wd[1], wd[1], wd[0], wd[0]])
    else:
      b_left = wd[5] if y in (30, 31) else wd[4]
      b_mid = wd[4] if y == 30 else wd[3]
      hrow(img, 13, y, [wd[0], b_left, b_mid, wd[2], wd[1], wd[0]])

  # 5. Clipped cone of dark laurel leaves (y = 2..27) with curved 3/4 elliptical skirt
  mask = [[False] * 32 for _ in range(48)]
  half_widths: dict[int, float] = {}

  for y in range(2, 28):
    if y <= 23:
      hw = 1.3 + (y - 2) * (9.8 / 21.0)
      # Subtle 1px clipped-leaf silhouette notches
      if y in (9, 15, 20):
        hw -= 0.35
    else:
      # 3/4 elliptical bottom skirt curving down to y = 27 in front
      dy_skirt = (y - 23.0) / 4.3
      hw = 11.1 * math.sqrt(max(0.0, 1.0 - dy_skirt * dy_skirt))
    half_widths[y] = max(1.2, hw)
    for x in range(32):
      if abs(x - 15.5) <= hw:
        mask[y][x] = True

  for y in range(2, 28):
    hw = half_widths[y]
    for x in range(32):
      if not mask[y][x]:
        continue
      # Watertight 4-connected outline using darkest foliage shade
      is_outline = False
      for nx_off, ny_off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        qx, qy = x + nx_off, y + ny_off
        if not (0 <= qx < 32 and 0 <= qy < 48) or not mask[qy][qx]:
          is_outline = True
          break
      if is_outline:
        set_px(img, x, y, fl[0])
        continue

      nx = (x - 15.5) / hw
      nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
      # Smooth 3D conical top-left lighting
      illum = -0.58 * nx + 0.36 * nz - 0.24 * ((y - 2.0) / 25.0)
      if y >= 24:
        illum -= 0.16 * (y - 23)

      # Curved 3/4 tiers of overlapping pointed laurel leaves
      lat = (y - 2.0) - 2.1 * (1.0 - min(1.0, nx * nx))
      tier = int(math.floor(lat / 3.0))
      f_tier = (lat / 3.0) - tier
      lx = (x + (1.5 if (tier % 2) else 0.0)) / 3.0
      f_leaf = lx - math.floor(lx)

      leaf_delta = 0.0
      if f_tier < 0.45 and 0.20 <= f_leaf <= 0.72:
        leaf_delta = 0.24
      elif f_tier > 0.74 and (f_leaf < 0.28 or f_leaf > 0.72):
        leaf_delta = -0.28

      score = illum + leaf_delta
      if score < -0.34:
        shade = 0
      elif score < -0.06:
        shade = 1
      elif score < 0.26:
        shade = 2
      elif score < 0.54:
        shade = 3
      else:
        shade = 4

      # Sparse glossy specular leaf glints on top-left lit laurel leaves
      if (
          shade == 4
          and 5 <= y <= 17
          and -0.62 <= nx <= -0.15
          and f_tier < 0.30
          and 0.32 <= f_leaf <= 0.58
      ):
        shade = 5

      set_px(img, x, y, fl[shade])

  return img


def draw_resin_drip_tin() -> Image.Image:
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  pav = RAMP["pavement"]
  st = RAMP["steel"]
  ink = RAMP["ink"]
  dw = RAMP["darkwood"]
  org = RAMP["orange"]

  # 1. Opaque contact shadow beneath the tin pail and ground resin tongue
  for y in range(18, 28):
    for x in range(4, 29):
      d = ((x - 16.0) / 11.2) ** 2 + ((y - 21.8) / 4.6) ** 2
      if d <= 1.0:
        set_px(img, x, y, pav[0] if d <= 0.74 else pav[1])

  for y in range(26, 31):
    for x in range(9, 25):
      d = ((x - 16.8) / 7.2) ** 2 + ((y - 28.0) / 2.5) ** 2
      if d <= 1.0:
        if d <= 0.68:
          set_px(img, x, y, pav[0])
        elif img.getpixel((x, y))[3] == 0:
          set_px(img, x, y, pav[1])

  # 2. Rear wire bail handle resting behind back rim + riveted side handle lugs
  for x in range(4, 28):
    t_arch = abs(x - 15.5) / 11.5
    yw = int(round(3.0 + 5.2 * (t_arch**2.2)))
    wire_c = st[5] if x <= 12 else (st[4] if x <= 18 else st[3])
    set_px(img, x, yw - 1, st[0])
    set_px(img, x, yw, wire_c)
    set_px(img, x, yw + 1, st[0])

  # Left handle lug (x = 2..4, y = 8..11)
  for y in range(8, 12):
    for x in range(2, 5):
      if x == 2 or y in (8, 11):
        set_px(img, x, y, st[0])
      else:
        set_px(img, x, y, st[5] if y == 9 else st[3])

  # Right handle lug (x = 27..29, y = 8..11)
  for y in range(8, 12):
    for x in range(27, 30):
      if x == 29 or y in (8, 11):
        set_px(img, x, y, st[0])
      else:
        set_px(img, x, y, st[3] if y == 9 else st[1])

  # 3. Low tapered tin pail body (union of 3/4 cross-section ellipses from top to base)
  pail_mask = [[False] * 32 for _ in range(32)]
  steps = 48
  for i in range(steps + 1):
    t = i / steps
    cy = 9.0 + 11.5 * t
    rx = 11.5 - 2.0 * t
    ry = 4.6 - 0.6 * t
    for y in range(4, 27):
      dy = (y - cy) / ry
      if abs(dy) > 1.0:
        continue
      max_dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
      for x in range(4, 28):
        if abs(x - 15.5) <= max_dx:
          pail_mask[y][x] = True

  # Precompute horizontal bounds per row for cylindrical normal calculation
  row_bounds: dict[int, tuple[int, int]] = {}
  for y in range(4, 27):
    xs = [x for x in range(32) if pail_mask[y][x]]
    if xs:
      row_bounds[y] = (min(xs), max(xs))

  for y in range(4, 27):
    if y not in row_bounds:
      continue
    xl, xr = row_bounds[y]
    hw = max(1.0, (xr - xl) / 2.0)
    cx_row = (xl + xr) / 2.0
    for x in range(xl, xr + 1):
      if not pail_mask[y][x]:
        continue
      is_outline = False
      for dx_o, dy_o in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        qx, qy = x + dx_o, y + dy_o
        if not (0 <= qx < 32 and 0 <= qy < 32) or not pail_mask[qy][qx]:
          is_outline = True
          break
      if is_outline:
        set_px(img, x, y, st[0])
        continue

      nx = (x - cx_row) / hw
      if nx < -0.80:
        idx = 3
      elif nx < -0.60:
        idx = 5
      elif nx < -0.32:
        idx = 6
      elif nx < -0.04:
        idx = 5
      elif nx < 0.26:
        idx = 4
      elif nx < 0.56:
        idx = 3
      elif nx < 0.80:
        idx = 2
      elif nx < 0.92:
        idx = 1
      else:
        idx = 2

      # Stamped horizontal tin rib around mid-body front arc
      nx_rib = (x - 15.5) / 10.5
      if abs(nx_rib) <= 0.96:
        y_rib = int(
            round(14.8 + 4.3 * math.sqrt(max(0.0, 1.0 - nx_rib * nx_rib)))
        )
        if y == y_rib - 1:
          idx = max(1, idx - 1)
        elif y == y_rib:
          idx = min(6, idx + 1)

      set_px(img, x, y, st[idx])

  # 4. Rolled metallic top rim & dark open top (center = 15.5, 9.0)
  rim_outer = [[False] * 32 for _ in range(32)]
  rim_inner = [[False] * 32 for _ in range(32)]
  for y in range(3, 16):
    for x in range(3, 29):
      d_out = ((x - 15.5) / 11.8) ** 2 + ((y - 9.0) / 4.8) ** 2
      d_in = ((x - 15.5) / 10.0) ** 2 + ((y - 9.0) / 3.5) ** 2
      if d_out <= 1.0:
        rim_outer[y][x] = True
      if d_in <= 1.0:
        rim_inner[y][x] = True

  # Cast shadow directly underneath the rolled front rim
  for y in range(10, 16):
    for x in range(4, 28):
      if (
          pail_mask[y][x]
          and not rim_outer[y][x]
          and y - 1 >= 0
          and rim_outer[y - 1][x]
      ):
        if img.getpixel((x, y)) != st[0]:
          set_px(img, x, y, st[1] if x >= 13 else st[2])

  # Draw rolled rim ring & dark open top interior
  for y in range(3, 16):
    for x in range(3, 29):
      if not rim_outer[y][x]:
        continue
      if not rim_inner[y][x]:
        # Outer boundary of rolled rim
        out_edge = False
        for dx_o, dy_o in ((-1, 0), (1, 0), (0, -1), (0, 1)):
          qx, qy = x + dx_o, y + dy_o
          if not (0 <= qx < 32 and 0 <= qy < 32) or not rim_outer[qy][qx]:
            out_edge = True
            break
        if out_edge and (y <= 9 or not pail_mask[y][x]):
          set_px(img, x, y, st[0])
        elif out_edge and y > 9:
          # Front lower edge of rolled rim
          set_px(img, x, y, st[2] if x <= 16 else st[1])
        else:
          nx = (x - 15.5) / 11.5
          if y <= 8:
            c = st[5] if nx < -0.1 else (st[4] if nx < 0.45 else st[3])
          else:
            c = (
                st[6]
                if -0.75 <= nx <= -0.10
                else (st[5] if nx < 0.35 else (st[4] if nx < 0.70 else st[2]))
            )
          set_px(img, x, y, c)
      else:
        # Dark open top interior
        if y - 1 >= 0 and not rim_inner[y - 1][x]:
          # Crisp dark inner lip below rear rim
          set_px(img, x, y, st[0])
        elif y <= 8:
          # Shaded inner tin wall (oblique bounce on far right)
          if x >= 22:
            set_px(img, x, y, st[2] if y == 8 else st[1])
          elif x >= 19:
            set_px(img, x, y, st[1])
          elif x >= 15:
            set_px(img, x, y, st[0])
          else:
            set_px(img, x, y, ink[0])
        else:
          # Deep dark interior & dark amber subsurface swell near front lip
          if 11 <= x <= 19 and y >= 10:
            set_px(img, x, y, org[0] if y >= 11 and 12 <= x <= 18 else dw[1])
          else:
            set_px(img, x, y, dw[0] if x <= 19 else ink[0])

  # 5. Cast shadow of the hanging resin drip onto the front steel wall
  for y in range(14, 25):
    for x in (19, 20, 21):
      if pail_mask[y][x] and img.getpixel((x, y)) != st[0]:
        set_px(img, x, y, st[0] if x <= 20 else st[1])

  # 6. Thick amber tongue of hardened resin curling over front rim onto the ground
  o0, o1, o2, o3, o4, o5 = org[0], org[1], org[2], org[3], org[4], org[5]
  resin_rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
      # Welling up from dark interior and cresting thickly over the front rim
      (13, 11, [o0, o0, o0, o0, o0]),
      (12, 12, [o0, o2, o3, o3, o2, o1, o0]),
      (11, 13, [o0, o4, o5, o5, o4, o4, o3, o2, o0]),
      (11, 14, [o0, o4, o5, o4, o4, o3, o3, o1, o0]),
      (11, 15, [o0, o3, o4, o4, o3, o3, o2, o1, o0]),
      # Vertical hardened stream with slow-flow ropy ripples down the pail front
      (12, 16, [o0, o2, o3, o3, o2, o2, o1, o0]),
      (12, 17, [o0, o4, o5, o4, o3, o2, o1, o0]),
      (12, 18, [o0, o3, o4, o3, o3, o2, o1, o0]),
      (12, 19, [o0, o2, o3, o2, o2, o1, o0]),
      (12, 20, [o0, o4, o4, o4, o3, o2, o1, o0]),
      (12, 21, [o0, o3, o4, o3, o2, o2, o1, o0]),
      (12, 22, [o0, o2, o3, o3, o2, o1, o1, o0]),
      # Concave bend & thick curled tongue spreading forward/right onto the ground
      (11, 23, [o0, o2, o2, o1, o1, o2, o3, o2, o1, o0]),
      (10, 24, [o0, o3, o4, o4, o3, o3, o4, o4, o3, o2, o1, o0, o0]),
      (10, 25, [o0, o4, o5, o5, o4, o4, o4, o5, o4, o2, o1, o3, o2, o0]),
      (10, 26, [o0, o3, o4, o5, o5, o4, o4, o3, o2, o1, o3, o4, o2, o0]),
      (10, 27, [o0, o2, o3, o3, o3, o3, o2, o2, o2, o2, o2, o2, o1, o0]),
      (11, 28, [o0, o0, o1, o2, o2, o1, o1, o1, o1, o1, o1, o0]),
      (13, 29, [o0, o0, o0, o0, o0, o0, o0, o0, o0]),
  ]

  for x_start, y, cols in resin_rows:
    hrow(img, x_start, y, cols)

  return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
        )
      if a == 255 and (r, g, b) not in ALLOWED_RGBS:
        raise ValueError(
            f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
        )


def main() -> None:
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  # Ensure ImageDraw is referenced cleanly per allowed imports
  _ = ImageDraw

  sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
      (
          "fa-chamomile-poultice-rolls",
          (32, 16),
          draw_chamomile_poultice_rolls(),
      ),
      ("fa-bay-laurel-cone", (32, 48), draw_bay_laurel_cone()),
      ("fa-resin-drip-tin", (32, 32), draw_resin_drip_tin()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()