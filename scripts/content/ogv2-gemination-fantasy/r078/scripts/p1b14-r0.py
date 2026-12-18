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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB: set[tuple[int, int, int]] = set()
C: dict[str, list[tuple[int, int, int, int]]] = {}
for ramp_name, shades in PALETTE.items():
  rgba_list = []
  for hx in shades:
    rgb = hex_to_rgb(hx)
    ALLOWED_RGB.add(rgb)
    rgba_list.append((rgb[0], rgb[1], rgb[2], 255))
  C[ramp_name] = rgba_list


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), rgba)


def hline(
    img: Image.Image,
    x1: int,
    x2: int,
    y: int,
    rgba: tuple[int, int, int, int],
):
  for x in range(min(x1, x2), max(x1, x2) + 1):
    put(img, x, y, rgba)


def vline(
    img: Image.Image,
    x: int,
    y1: int,
    y2: int,
    rgba: tuple[int, int, int, int],
):
  for y in range(min(y1, y2), max(y1, y2) + 1):
    put(img, x, y, rgba)


def fill_rect(
    img: Image.Image,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    rgba: tuple[int, int, int, int],
):
  for y in range(min(y1, y2), max(y1, y2) + 1):
    for x in range(min(x1, x2), max(x1, x2) + 1):
      put(img, x, y, rgba)


def draw_pattern(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
):
  for dy, row in enumerate(rows):
    for dx, ch in enumerate(row):
      if ch != "." and ch != " ":
        put(img, ox + dx, oy + dy, legend[ch])


def build_bottle_cradle() -> Image.Image:
  """fa-launch-day-bottle-cradle (32x32):

  A dark green festival bottle rests diagonally in two wooden forks,
  with a wide scarlet bow tied around its raised neck.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  wood = C["wood"]
  green = C["green"]
  fol = C["foliage"]
  red = C["red"]
  yel = C["yellow"]
  cream = C["cream"]
  straw = C["straw"]
  steel = C["steel"]
  asph = C["asphalt"]
  glass = C["glass"]

  # 1. Soft opaque contact shadow under the wooden cradle plinth
  hline(img, 5, 26, 26, asph[1])
  fill_rect(img, 3, 27, 28, 29, asph[1])
  fill_rect(img, 5, 28, 26, 29, asph[0])
  hline(img, 5, 26, 30, asph[1])
  hline(img, 7, 24, 30, asph[0])

  # 2. Wooden cradle base plinth in 3/4 view (top plane y=23..25, front face y=26..28)
  hline(img, 5, 26, 22, wood[0])
  hline(img, 5, 26, 29, wood[0])
  vline(img, 4, 23, 28, wood[0])
  vline(img, 27, 23, 28, wood[0])

  # Plinth top plane (3px deep)
  hline(img, 5, 26, 23, wood[6])
  hline(img, 21, 26, 23, wood[5])
  hline(img, 5, 26, 24, wood[5])
  hline(img, 7, 10, 24, wood[4])
  hline(img, 16, 20, 24, wood[4])
  hline(img, 23, 26, 24, wood[4])
  hline(img, 5, 26, 25, wood[4])
  hline(img, 6, 9, 25, wood[5])
  hline(img, 14, 17, 25, wood[5])
  # Cast shadows on plinth top under bottle & forks
  fill_rect(img, 9, 23, 14, 25, wood[3])
  fill_rect(img, 18, 23, 22, 25, wood[3])

  # Plinth front vertical face (3px tall)
  hline(img, 5, 26, 26, wood[3])
  hline(img, 21, 26, 26, wood[2])
  hline(img, 5, 26, 27, wood[2])
  hline(img, 6, 11, 27, wood[3])
  hline(img, 15, 18, 27, wood[3])
  hline(img, 22, 26, 27, wood[1])
  hline(img, 5, 26, 28, wood[1])

  # End-grain bevel shading on right edge of plinth
  vline(img, 26, 24, 28, wood[1])
  put(img, 26, 23, wood[4])

  # 3. Back prongs & tall rear support of the two wooden Y-forks (behind bottle)
  # Left fork back prong (x=7..10, y=10..16)
  draw_pattern(
      img,
      7,
      10,
      [
          ".00.",
          "0650",
          "0540",
          "0430",
          ".030",
          ".020",
      ],
      {
          "0": wood[0],
          "2": wood[2],
          "3": wood[3],
          "4": wood[4],
          "5": wood[5],
          "6": wood[6],
      },
  )

  # Right fork back prong & tall post (x=16..21, y=5..24)
  draw_pattern(
      img,
      16,
      5,
      [
          ".00...",
          "0650..",
          "0540..",
          "0430..",
          ".0320.",
          "..0320",
      ],
      {
          "0": wood[0],
          "2": wood[2],
          "3": wood[3],
          "4": wood[4],
          "5": wood[5],
          "6": wood[6],
      },
  )
  # Right fork vertical post down to plinth
  for y in range(11, 25):
    put(img, 18, y, wood[0])
    put(img, 19, y, wood[5] if y < 21 else wood[4])
    put(img, 20, y, wood[3] if y < 19 else wood[2])
    put(img, 21, y, wood[1])
    put(img, 22, y, wood[0])

  # 4. Dark green festival bottle resting diagonally from bottom-left to upper-right
  p0x, p0y = 5.4, 18.2
  p1x, p1y = 27.6, 4.0
  dx, dy = p1x - p0x, p1y - p0y
  length = math.hypot(dx, dy)
  ux, uy = dx / length, dy / length
  nx, ny = -uy, ux  # points down-right

  def bottle_radius(s: float) -> float:
    if s < -0.7 or s > 26.2:
      return -1.0
    if s < 1.2:
      t = (s + 0.7) / 1.9
      return 3.5 + 1.15 * math.sin(t * math.pi * 0.5)
    if s < 11.2:
      return 4.65
    if s < 16.4:
      t = (s - 11.2) / 5.2
      return 2.25 + 2.40 * 0.5 * (1.0 + math.cos(t * math.pi))
    if s < 22.8:
      return 2.25
    if s < 24.3:
      return 2.65
    return 2.05

  for y in range(1, 25):
    for x in range(1, 31):
      vx = x - p0x
      vy = y - p0y
      s = vx * ux + vy * uy
      d = vx * nx + vy * ny
      r = bottle_radius(s)
      if r <= 0:
        continue
      if abs(d) > r:
        continue

      # 3/4 elliptical bottom punt visible on lower-left end
      e_punt = ((s - 0.35) / 1.35) ** 2 + (d / 4.25) ** 2
      if s < 1.75 and e_punt <= 1.05:
        if abs(d) > r - 0.95 or s < 0.05:
          put(img, x, y, green[0])
        elif e_punt > 0.58:
          put(img, x, y, green[2] if d < 0 else green[1])
        else:
          put(img, x, y, fol[0] if d > -0.6 else green[1])
        continue

      # Cork & gold foil mouth on raised upper-right end
      if s >= 24.3:
        if abs(d) > r - 0.85 or s > 25.35:
          put(img, x, y, straw[0])
        elif d < -0.3:
          put(img, x, y, straw[5])
        elif d < 0.5:
          put(img, x, y, straw[4])
        else:
          put(img, x, y, straw[2])
        continue

      if s >= 21.8:
        if abs(d) > r - 0.92:
          put(img, x, y, yel[0])
        else:
          nd = d / r
          if nd < -0.45:
            put(img, x, y, yel[4])
          elif nd < -0.1:
            put(img, x, y, yel[5])
          elif nd < 0.35:
            put(img, x, y, yel[3])
          else:
            put(img, x, y, yel[2] if nd < 0.68 else yel[1])
        continue

      # Bottle outer material-matched outline
      if abs(d) > r - 0.96:
        put(img, x, y, green[0])
        continue

      nd = d / r

      # Festive cream & gold label wrapped across upper-front of bottle body
      if 4.3 <= s <= 9.8 and -0.58 <= nd <= 0.52:
        is_border = s < 5.1 or s > 9.0 or nd < -0.44 or nd > 0.38
        if is_border:
          put(img, x, y, yel[4] if nd < 0 else yel[2])
        else:
          # Small scarlet diamond crest in center of label
          if abs(s - 7.05) + abs(nd + 0.02) * 3.8 < 1.35:
            put(img, x, y, red[3] if nd < 0 else red[2])
          else:
            put(
                img,
                x,
                y,
                cream[6]
                if nd < -0.15
                else (cream[5] if nd < 0.18 else cream[3]),
            )
        continue

      # Glossy dark green glass cylinder shading with top-left specular ridge
      if nd < -0.62:
        put(img, x, y, green[3])
      elif nd < -0.30:
        if (2.2 <= s <= 3.8 or 10.2 <= s <= 14.8) and -0.48 <= nd <= -0.34:
          put(img, x, y, glass[6])
        else:
          put(img, x, y, green[5] if nd < -0.40 else green[4])
      elif nd < 0.15:
        put(img, x, y, green[2])
      elif nd < 0.62:
        put(img, x, y, green[1])
      else:
        put(img, x, y, fol[1])

  # 5. Front prongs & stems of the two wooden forks wrapping in front of bottle
  # Left fork stem + front prong overlapping bottle belly
  draw_pattern(
      img,
      9,
      15,
      [
          "...000.",
          "..06540",
          ".054320",
          "054320.",
          "054310.",
          "054310.",
          "054210.",
          "043210.",
          "0S31S0.",
          ".0000..",
      ],
      {
          "0": wood[0],
          "1": wood[1],
          "2": wood[2],
          "3": wood[3],
          "4": wood[4],
          "5": wood[5],
          "6": wood[6],
          "S": steel[4],
      },
  )
  # Steel bracket accent on left fork foot
  put(img, 10, 23, steel[5])
  put(img, 11, 23, steel[3])
  put(img, 12, 23, steel[1])

  # Right fork front prong cradling raised neck + steel foot bracket
  draw_pattern(
      img,
      18,
      9,
      [
          "...000",
          "..0650",
          ".05430",
          "054310",
          "053210",
      ],
      {
          "0": wood[0],
          "1": wood[1],
          "2": wood[2],
          "3": wood[3],
          "4": wood[4],
          "5": wood[5],
          "6": wood[6],
      },
  )
  put(img, 19, 23, steel[5])
  put(img, 20, 23, steel[3])
  put(img, 21, 23, steel[1])
  hline(img, 19, 21, 24, wood[0])

  # 6. Wide scarlet bow tied around the bottle's raised neck (centered near x=22, y=7)
  bow_legend = {
      "0": red[0],
      "1": red[1],
      "2": red[2],
      "3": red[3],
      "4": red[4],
      "5": red[5],
  }
  # Upper-left wide ribbon loop + neck knot + lower-right wide ribbon loop + twin notched tails
  draw_pattern(
      img,
      14,
      1,
      [
          ".00000..........",
          "0455540.........",
          "05411450........",
          "04312340........",
          ".033443000......",
          "..000045540000..",
          "......0543045540",
          "......0323451140",
          ".......043043130",
          ".......043024430",
          ".......032003320",
          ".......03200320.",
          ".......0310.0320",
          ".......0210.0310",
          ".......0200.0210",
          ".......00.0.0200",
          "............00.0",
      ],
      bow_legend,
  )

  return img


def build_ferrymans_abacus() -> Image.Image:
  """fa-ferrymans-toll-abacus (32x32):

  A floor-standing blue abacus tilts back on wedge feet, with three rows
  of chunky ivory and tar-black counters visible from above.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

  blue = C["blue"]
  cream = C["cream"]
  kuro = C["kuro"]
  steel = C["steel"]
  yel = C["yellow"]
  asph = C["asphalt"]
  pave = C["pavement"]
  ink = C["ink"]

  # 1. Floor contact shadow beneath both wedge feet and suspended lower crossbar
  fill_rect(img, 2, 28, 10, 30, asph[1])
  fill_rect(img, 4, 29, 9, 30, asph[0])
  fill_rect(img, 21, 28, 30, 30, asph[1])
  fill_rect(img, 23, 29, 28, 30, asph[0])
  fill_rect(img, 10, 28, 21, 29, asph[1])
  hline(img, 11, 20, 28, asph[0])

  # 2. Rear heel spurs of wedge feet (peeking behind the tilted frame)
  draw_pattern(
      img,
      2,
      22,
      [
          ".00",
          "043",
          "021",
          "011",
          ".00",
      ],
      {
          "0": blue[0],
          "1": blue[1],
          "2": blue[2],
          "3": blue[3],
          "4": blue[4],
      },
  )

  # 3. Tilted blue wooden frame: wide 3/4 top header plane + side stiles + right depth wall
  # Top header beam (y=2..8, x=4..27): 4px deep top surface + 2px front lip
  hline(img, 5, 26, 2, blue[0])
  fill_rect(img, 5, 3, 26, 5, blue[4])
  hline(img, 6, 22, 3, blue[5])
  hline(img, 6, 15, 4, blue[5])
  hline(img, 22, 26, 5, blue[3])
  # Front bevel & lip of top header
  hline(img, 5, 26, 6, blue[3])
  hline(img, 6, 17, 6, blue[4])
  hline(img, 5, 26, 7, blue[2])
  hline(img, 5, 14, 7, blue[3])
  hline(img, 8, 23, 8, blue[0])

  # Brass corner brackets & ferryman toll medallion on top plane
  for bx in (5, 25):
    put(img, bx, 3, yel[5])
    put(img, bx + 1, 3, yel[4])
    put(img, bx, 4, yel[3])
    put(img, bx + 1, 4, yel[2])
  put(img, 15, 4, yel[5])
  put(img, 16, 4, yel[4])
  put(img, 15, 5, yel[3])
  put(img, 16, 5, yel[1])

  # Left & right vertical stiles (tilted back: front face lit, right depth wall visible)
  vline(img, 4, 3, 25, blue[0])
  for y in range(4, 25):
    # Left stile front sloped face
    put(img, 5, y, blue[5] if y < 16 else blue[4])
    put(img, 6, y, blue[4] if y < 18 else blue[3])
    if 8 <= y <= 24:
      put(img, 7, y, blue[0])
      # Inner 3D side wall of left stile visible inside window
      if y <= 23:
        put(img, 8, y, blue[1])

    # Right stile front sloped face + shaded right side-depth wall
    if 8 <= y <= 24:
      put(img, 24, y, blue[0])
    put(img, 25, y, blue[4] if y < 15 else blue[3])
    put(img, 26, y, blue[3] if y < 16 else blue[2])
    put(img, 27, y, blue[1])
    put(img, 28, y, blue[0])
  put(img, 27, 3, blue[0])

  # 4. Recessed interior cavity & lower crossbeam 3/4 top sill + front apron
  fill_rect(img, 9, 9, 23, 22, pave[0])
  hline(img, 9, 23, 9, ink[0])
  hline(img, 9, 23, 13, ink[1])
  hline(img, 9, 23, 18, ink[1])

  # Lower crossbeam top shelf surface (y=23..24) + front vertical face (y=25..27)
  hline(img, 8, 23, 23, blue[4])
  hline(img, 18, 23, 23, blue[3])
  hline(img, 8, 23, 24, blue[3])
  hline(img, 5, 26, 25, blue[3])
  hline(img, 6, 15, 25, blue[4])
  hline(img, 9, 22, 26, blue[2])
  hline(img, 17, 22, 26, blue[1])
  hline(img, 9, 22, 27, blue[0])

  # 5. Three horizontal metal counting rods + chunky ivory and tar-black counters
  rod_ys = [10, 15, 20]
  for ry in rod_ys:
    hline(img, 9, 23, ry, steel[5])
    hline(img, 9, 23, ry + 1, steel[2])
    put(img, 9, ry, steel[3])
    put(img, 9, ry + 1, steel[1])

  def draw_counter(x0: int, y0: int, kind: str):
    if kind == "ivory":
      # 3px wide x 4px tall chunky ivory counter with top plane & front belly
      put(img, x0, y0, cream[3])
      put(img, x0 + 1, y0, cream[5])
      put(img, x0 + 2, y0, cream[0])

      put(img, x0, y0 + 1, cream[5])
      put(img, x0 + 1, y0 + 1, cream[6])
      put(img, x0 + 2, y0 + 1, cream[1])

      put(img, x0, y0 + 2, cream[3])
      put(img, x0 + 1, y0 + 2, cream[4])
      put(img, x0 + 2, y0 + 2, cream[0])

      hline(img, x0, x0 + 2, y0 + 3, cream[0])
    else:
      # 3px wide x 4px tall chunky tar-black counter with glossy top glint
      put(img, x0, y0, kuro[2])
      put(img, x0 + 1, y0, kuro[4])
      put(img, x0 + 2, y0, kuro[0])

      put(img, x0, y0 + 1, kuro[4])
      put(img, x0 + 1, y0 + 1, kuro[5])
      put(img, x0 + 2, y0 + 1, kuro[1])

      put(img, x0, y0 + 2, kuro[1])
      put(img, x0 + 1, y0 + 2, kuro[2])
      put(img, x0 + 2, y0 + 2, kuro[0])

      hline(img, x0, x0 + 2, y0 + 3, kuro[0])

  # Row 1 (y=9..12): 2 ivory left, 3px rod gap, 2 tar-black right
  draw_counter(9, 9, "ivory")
  draw_counter(12, 9, "ivory")
  draw_counter(18, 9, "black")
  draw_counter(21, 9, "black")

  # Row 2 (y=14..17): 1 tar-black + 2 ivory left, 3px rod gap, 1 tar-black right
  draw_counter(9, 14, "black")
  draw_counter(12, 14, "ivory")
  draw_counter(15, 14, "ivory")
  draw_counter(21, 14, "black")

  # Row 3 (y=19..22): 1 ivory left, 3px rod gap, 2 tar-black + 1 ivory right
  draw_counter(9, 19, "ivory")
  draw_counter(15, 19, "black")
  draw_counter(18, 19, "black")
  draw_counter(21, 19, "ivory")
  # Subtle counter shadows cast onto top sill at y=23
  hline(img, 9, 11, 23, blue[2])
  hline(img, 15, 23, 23, blue[2])

  # 6. Chunky forward-bracing blue wedge feet (left x=3..9, right x=22..29, y=24..30)
  foot_legend = {
      "0": blue[0],
      "1": blue[1],
      "2": blue[2],
      "3": blue[3],
      "4": blue[4],
      "5": blue[5],
  }
  # Left wedge foot: sloped top wedge plane (y=25..27) + blunt front toe (y=28..29)
  draw_pattern(
      img,
      3,
      24,
      [
          ".00000.",
          "0555540",
          "0444431",
          "0333321",
          "0222110",
          "0221110",
          ".00000.",
      ],
      foot_legend,
  )
  vline(img, 9, 25, 28, blue[0])

  # Right wedge foot: sloped top wedge plane + shaded right cheek + blunt front toe
  draw_pattern(
      img,
      22,
      24,
      [
          ".00000..",
          "04444310",
          "04443310",
          "03333210",
          "02221110",
          "02211110",
          ".000000.",
      ],
      foot_legend,
  )

  return img


def build_coiled_fire_hose() -> Image.Image:
  """fa-coiled-canvas-fire-hose (32x16):

  A flattened ochre canvas hose lies in three broad accordion folds,
  with its flared copper nozzle resting across the front fold.
  """
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

  yel = C["yellow"]
  straw = C["straw"]
  brick = C["brick"]
  org = C["orange"]
  steel = C["steel"]
  asph = C["asphalt"]
  ink = C["ink"]

  # 1. Ground contact shadow beneath the flattened hose folds
  hline(img, 3, 28, 15, asph[1])
  hline(img, 5, 26, 15, asph[0])
  put(img, 2, 13, asph[1])
  put(img, 2, 14, asph[1])
  put(img, 3, 14, asph[0])
  put(img, 28, 14, asph[0])
  put(img, 29, 14, asph[1])
  put(img, 30, 13, asph[1])

  # 2. Fold 1 (Back broad accordion fold, y=1..4, x=3..28) + brass/steel tail ring
  # Tail coupling on back-left (x=3..4, y=1..4)
  hline(img, 3, 4, 1, steel[0])
  put(img, 3, 2, steel[5])
  put(img, 4, 2, steel[4])
  put(img, 3, 3, steel[3])
  put(img, 4, 3, steel[2])
  hline(img, 3, 4, 4, steel[0])
  vline(img, 2, 2, 3, steel[0])

  # Fold 1 ochre canvas band
  hline(img, 5, 27, 1, yel[0])
  for x in range(5, 28):
    put(img, x, 2, yel[3] if x % 4 == 0 else yel[4])
    put(img, x, 3, straw[4] if x % 3 == 1 else yel[3])
    put(img, x, 4, yel[2])

  # Right 180-degree accordion U-bend (Fold 1 -> Fold 2, x=26..30, y=1..8)
  draw_pattern(
      img,
      26,
      1,
      [
          "000..",
          "4430.",
          "34320",
          "02320",
          "00320",
          "44320",
          "33210",
          "2110.",
      ],
      {
          "0": yel[0],
          "1": yel[1],
          "2": yel[2],
          "3": yel[3],
          "4": yel[4],
      },
  )

  # 3. Fold 2 (Middle broad accordion fold, y=5..8, x=2..26)
  hline(img, 4, 25, 5, yel[0])
  for x in range(4, 26):
    if x in (6, 7, 11, 12):
      put(img, x, 6, yel[5])
    else:
      put(img, x, 6, yel[3] if x % 4 == 2 else yel[4])
    put(img, x, 7, straw[4] if x % 3 == 0 else yel[3])
    put(img, x, 8, yel[1] if x > 21 else yel[2])

  # Left 180-degree accordion U-bend (Fold 2 -> Fold 3, x=1..5, y=6..13)
  draw_pattern(
      img,
      1,
      6,
      [
          ".000.",
          "0554.",
          "0440.",
          "04330",
          "03444",
          "02333",
          ".0222",
          "..000",
      ],
      {
          "0": yel[0],
          "2": yel[2],
          "3": yel[3],
          "4": yel[4],
          "5": yel[5],
      },
  )

  # 4. Fold 3 (Front broad accordion fold, y=9..14, x=4..29)
  # Shows 2px broad flat top plane (y=10..11) + 2px thick flattened front edge (y=12..13)
  hline(img, 5, 26, 9, yel[0])
  for x in range(4, 28):
    if x in (5, 6, 7, 8):
      put(img, x, 10, yel[5])
    else:
      put(img, x, 10, yel[3] if x % 4 == 1 else yel[4])
    put(img, x, 11, straw[4] if x % 3 == 2 else yel[3])
    # Stitched front seam texture along y=12
    put(img, x, 12, yel[1] if x % 3 == 0 else yel[2])
    put(img, x, 13, yel[1])
    put(img, x, 14, yel[0])

  # Right-front hose turn gathering into nozzle clamp collar (x=24..30, y=7..13)
  draw_pattern(
      img,
      24,
      7,
      [
          "S000...",
          "S44300.",
          "S333320",
          "S223320",
          "S033210",
          "..22110",
          "..1100.",
      ],
      {
          "0": yel[0],
          "1": yel[1],
          "2": yel[2],
          "3": yel[3],
          "4": yel[4],
          "S": steel[0],
      },
  )
  # Steel cinch clamp at x=24, y=7..11
  put(img, 24, 7, steel[0])
  put(img, 24, 8, steel[5])
  put(img, 24, 9, steel[4])
  put(img, 24, 10, steel[2])
  put(img, 24, 11, steel[0])

  # Cast contact shadow from the copper nozzle onto Fold 3 canvas
  hline(img, 10, 23, 13, yel[0])
  hline(img, 16, 23, 12, yel[1])

  # 5. Flared copper nozzle resting across the front fold (x=9..23, y=6..13)
  nozzle_legend = {
      "0": brick[0],
      "1": brick[1],
      "2": brick[2],
      "3": brick[3],
      "4": brick[4],
      "5": brick[5],
      "6": brick[6],
      "H": org[5],
      "K": ink[0],
  }
  draw_pattern(
      img,
      9,
      6,
      [
          "..0000.........",
          ".045H600...0000",
          "03215H660000646",
          "04KK255HHHH5535",
          "03KK14444444323",
          "022122232220000",
          ".03431000000...",
          "..0000.........",
      ],
      nozzle_legend,
  )

  return img


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != (expected_w, expected_h):
    raise ValueError(
        f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}"
    )
  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      x, y = idx % expected_w, idx // expected_w
      raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
    if a == 255 and (r, g, b) not in ALLOWED_RGB:
      x, y = idx % expected_w, idx // expected_w
      raise ValueError(
          f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
      )


def main():
  random.seed(1632)
  if len(sys.argv) < 2:
    raise ValueError("Expected output directory path in sys.argv[1]")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-launch-day-bottle-cradle", 32, 32, build_bottle_cradle()),
      ("fa-ferrymans-toll-abacus", 32, 32, build_ferrymans_abacus()),
      ("fa-coiled-canvas-fire-hose", 32, 16, build_coiled_fire_hose()),
  ]

  for sprite_id, w, h, sprite_img in sprites:
    validate_sprite(sprite_img, w, h, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()