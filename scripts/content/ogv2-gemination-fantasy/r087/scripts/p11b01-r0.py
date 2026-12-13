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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}

ALLOWED_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def pset(
    img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]
) -> None:
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def ellipse_dist(
    x: float, y: float, cx: float, cy: float, rx: float, ry: float
) -> float:
  return math.hypot((x - cx) / rx, (y - cy) / ry)


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGBS:
        raise ValueError(
            f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette"
        )


def draw_cookbook_lid() -> Image.Image:
  """32x32: Round black cast-iron pot lid lying flat in 3/4 top-down view

  with an open cream cookbook resting on top of it.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  kuro = PAL["kuro"]
  cream = PAL["cream"]
  brick = PAL["brick"]
  red = PAL["red"]
  orange = PAL["orange"]
  foliage = PAL["foliage"]
  ink = PAL["ink"]
  pavement = PAL["pavement"]

  # Flat round cast-iron pot lid geometry in 3/4 view
  cx, cy = 14.5, 15.0
  rx, ry = 13.5, 9.5
  skirt_h = 3.0

  # 1. Opaque grounded contact shadow beneath the lid (shifted bottom-right)
  for y in range(32):
    for x in range(32):
      sd = ellipse_dist(x, y, cx + 0.9, cy + skirt_h + 1.0, rx + 0.2, ry - 0.1)
      if sd <= 1.0:
        pset(img, x, y, ink[0] if sd <= 0.90 else pavement[0])

  def in_top(px: int, py: int) -> bool:
    return ellipse_dist(px, py, cx, cy, rx, ry) <= 1.0

  def in_lid_body(px: int, py: int) -> bool:
    if in_top(px, py):
      return True
    if cy <= py <= cy + skirt_h and abs(px - cx) <= rx:
      return True
    return ellipse_dist(px, py, cx, cy + skirt_h, rx, ry) <= 1.0

  # 2. Render flat cast-iron pot lid (front vertical skirt + flanged top plane)
  for y in range(32):
    for x in range(32):
      if not in_lid_body(x, y):
        continue

      is_outer = any(
          not in_lid_body(x + dx, y + dy)
          for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
      )
      if is_outer:
        pset(img, x, y, kuro[0])
        continue

      nx = (x - cx) / rx
      ny = (y - cy) / ry

      if not in_top(x, y):
        # Front vertical rim skirt showing cast-iron depth
        if nx < -0.72:
          col = kuro[3]
        elif nx < -0.42:
          col = kuro[4]
        elif nx < -0.05:
          col = kuro[3]
        elif nx < 0.38:
          col = kuro[2]
        else:
          col = kuro[1]
        pset(img, x, y, col)
      else:
        d = ellipse_dist(x, y, cx, cy, rx, ry)
        dot = -0.68 * nx - 0.73 * ny
        is_front_bevel = y > cy and not in_top(x, y + 1)

        if is_front_bevel:
          if nx < -0.35:
            col = kuro[5]
          elif nx < 0.15:
            col = kuro[4]
          elif nx < 0.55:
            col = kuro[3]
          else:
            col = kuro[2]
        elif d >= 0.80:
          # Raised outer Dutch-oven lid lip
          if dot > 0.56:
            col = kuro[6]
          elif dot > 0.22:
            col = kuro[5]
          elif dot > -0.18:
            col = kuro[4]
          elif dot > -0.55:
            col = kuro[3]
          else:
            col = kuro[2]
        elif d >= 0.68:
          # Recessed circular groove inside the outer lip
          if dot > 0.18:
            col = kuro[1]
          elif dot > -0.25:
            col = kuro[2]
          else:
            col = kuro[3]
        else:
          # Slightly domed inner cast-iron top surface
          hd = math.hypot((x - (cx - 3.2)) / 8.0, (y - (cy - 2.2)) / 5.5)
          if hd < 0.38:
            col = kuro[5]
          elif hd < 0.82:
            col = kuro[4]
          elif hd < 1.28:
            col = kuro[3]
          else:
            col = kuro[2]
        pset(img, x, y, col)

  # Subtle cast-iron surface pits on exposed left/upper lid surface
  for tx, ty, tc in (
      (5, 14, kuro[3]),
      (4, 16, kuro[2]),
      (6, 19, kuro[2]),
      (7, 17, kuro[3]),
      (16, 8, kuro[4]),
      (19, 9, kuro[3]),
  ):
    pset(img, tx, ty, tc)

  # 3. Low-profile cast-iron bridge handle mounted at lid center (partially behind book)
  draw.rectangle([10, 12, 15, 13], fill=kuro[1])
  for hx, hy, hc in (
      (9, 11, kuro[0]),
      (9, 12, kuro[0]),
      (10, 13, kuro[0]),
      (10, 12, kuro[4]),
      (10, 10, kuro[0]),
      (11, 9, kuro[0]),
      (12, 8, kuro[0]),
      (13, 8, kuro[0]),
      (14, 8, kuro[0]),
      (15, 9, kuro[0]),
      (10, 11, kuro[5]),
      (11, 10, kuro[6]),
      (12, 9, kuro[6]),
      (13, 9, kuro[5]),
      (14, 9, kuro[5]),
      (15, 10, kuro[4]),
      (11, 11, kuro[3]),
      (12, 10, kuro[3]),
      (13, 10, kuro[3]),
      (14, 10, kuro[2]),
      (12, 11, kuro[0]),
      (13, 11, kuro[0]),
  ):
    pset(img, hx, hy, hc)

  # 4. Open cream cookbook resting flat on top of the lower-right/center of the lid
  def arch_left(px: int) -> int:
    return -1 if 12 <= px <= 16 else 0

  def arch_right(px: int) -> int:
    return -1 if 21 <= px <= 25 else 0

  # Cast shadow from cookbook onto the black iron lid surface
  for x in range(10, 29):
    y_base = (23 + arch_left(x)) if x <= 18 else (24 + arch_right(min(x, 27)))
    for sy in (y_base + 1, y_base + 2):
      if in_top(x, sy):
        pset(img, x, sy, kuro[0] if sy == y_base + 1 else kuro[1])
  for sy in range(14, 25):
    if in_top(29, sy):
      pset(img, 29, sy, kuro[1])

  # Hardcover boards border (burgundy/brown camp cookbook binding)
  for y in range(11, 23):
    pset(img, 9, y, brick[0])
  for y in range(13, 25):
    pset(img, 28, y, brick[0])

  # Left page & front page-block stack (x = 10..18)
  for x in range(10, 19):
    ao = arch_left(x)
    y_top = 11 + ao
    y_bot = 19 + ao

    pset(img, x, y_top, cream[0])
    for y in range(y_top + 1, y_bot):
      if x == 10:
        col = cream[4]
      elif x <= 15:
        col = cream[6]
      elif x == 16:
        col = cream[5]
      elif x == 17:
        col = cream[4]
      else:
        col = cream[2]
      pset(img, x, y, col)

    # Lower page lip + 2px stacked cream page block + hardcover bottom edge
    pset(img, x, y_bot, cream[5] if x < 17 else cream[3])
    pset(img, x, y_bot + 1, cream[3] if x < 17 else cream[2])
    pset(img, x, y_bot + 2, cream[1])
    pset(img, x, y_bot + 3, brick[2] if x < 18 else brick[1])
    pset(img, x, y_bot + 4, brick[0])

  # Right page & front page-block stack (x = 19..27), angled 1px lower in 3/4 space
  for x in range(19, 28):
    ao = arch_right(x)
    y_top = 12 + ao
    y_bot = 20 + ao

    pset(img, x, y_top, cream[0])
    for y in range(y_top + 1, y_bot):
      if x == 19:
        col = cream[1]
      elif x == 20:
        col = cream[3]
      elif x <= 23:
        col = cream[5]
      elif x <= 26:
        col = cream[4]
      else:
        col = cream[2]
      pset(img, x, y, col)

    pset(img, x, y_bot, cream[4] if x < 26 else cream[3])
    pset(img, x, y_bot + 1, cream[2])
    pset(img, x, y_bot + 2, cream[1] if x < 26 else cream[0])
    pset(img, x, y_bot + 3, brick[2] if x < 25 else brick[1])
    pset(img, x, y_bot + 4, brick[0])

  # Crisp recipe details on open spread pages
  # Left page: rubricated header + 3 broken text lines
  for rx_p in (12, 13, 14):
    pset(img, rx_p, 12, brick[3])
  for rx_p in (11, 12, 14, 15, 16):
    pset(img, rx_p, 14, cream[1])
  for rx_p in (11, 13, 14, 15):
    pset(img, rx_p, 16, cream[1])
  for rx_p in (11, 12, 13, 15, 16):
    pset(img, rx_p, 18, cream[2])

  # Right page: tiny camp vegetable/stew sketch + 2 recipe lines
  pset(img, 21, 14, orange[3])
  pset(img, 22, 14, orange[4])
  pset(img, 22, 13, foliage[4])
  pset(img, 23, 13, foliage[3])
  pset(img, 24, 14, brick[4])
  for rx_p in (21, 22, 24, 25):
    pset(img, rx_p, 16, cream[1])
  for rx_p in (21, 23, 24, 25):
    pset(img, rx_p, 18, cream[2])

  # Small red bookmark ribbon draping from the central spine onto the lid
  for bx, by, bc in (
      (18, 22, red[2]),
      (18, 23, red[3]),
      (17, 24, red[3]),
      (18, 24, red[1]),
      (17, 25, red[0]),
  ):
    pset(img, bx, by, bc)

  return img


def draw_ember_tongs_basket() -> Image.Image:
  """32x32: Open-top iron wire basket brimming with glowing orange coals

  and a long pair of steel fire tongs leaning against its right side.
  """
  rng = random.Random(2026)
  _ = rng.randint(0, 1)

  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

  kuro = PAL["kuro"]
  steel = PAL["steel"]
  orange = PAL["orange"]
  yellow = PAL["yellow"]
  red = PAL["red"]
  ink = PAL["ink"]
  pavement = PAL["pavement"]

  # Wire basket 3/4 tapered cylinder parameters
  cx = 12.2
  cy_top, rx_top, ry_top = 11.5, 9.8, 4.3
  cy_bot, rx_bot, ry_bot = 24.5, 7.4, 2.8

  def basket_radii(py: float) -> tuple[float, float]:
    t = max(0.0, min(1.0, (py - cy_top) / (cy_bot - cy_top)))
    return (
        rx_top + t * (rx_bot - rx_top),
        ry_top + t * (ry_bot - ry_top),
    )

  # 1. Opaque grounded contact shadow under wire basket & leaning tong claws
  for y in range(32):
    for x in range(32):
      sd = ellipse_dist(x, y, cx + 0.8, cy_bot + 1.8, rx_bot + 0.8, ry_bot + 0.3)
      if sd <= 1.0:
        pset(img, x, y, ink[0] if sd <= 0.86 else pavement[0])
  for sx, sy, sc in (
      (25, 29, ink[0]),
      (26, 29, ink[0]),
      (27, 29, ink[0]),
      (28, 29, ink[0]),
      (29, 29, pavement[0]),
      (24, 29, pavement[0]),
      (29, 28, ink[0]),
      (30, 28, pavement[0]),
  ):
    pset(img, sx, sy, sc)

  # 2. Back half of the open iron wire top rim (y <= 11)
  for y in range(6, 13):
    for x in range(2, 24):
      d = ellipse_dist(x, y, cx, cy_top, rx_top, ry_top)
      if y <= 11 and 0.78 <= d <= 1.05:
        if d >= 0.92 or ellipse_dist(x, y - 1, cx, cy_top, rx_top, ry_top) > 1.05:
          pset(img, x, y, kuro[0])
        else:
          if x < 10:
            pset(img, x, y, kuro[4])
          elif x < 15:
            pset(img, x, y, kuro[3])
          else:
            pset(img, x, y, kuro[2])

  # 3. Asymmetric lumpy glowing orange/yellow/red coal bed (open top + wire interior, zero dark blocks)
  coal_centers = [
      # Open top heaped coals
      (5.8, 11.2, 1.00),
      (8.8, 9.3, 1.15),
      (12.6, 8.8, 1.15),
      (16.2, 9.5, 1.05),
      (19.0, 11.3, 0.95),
      (7.6, 13.0, 1.10),
      (11.3, 11.9, 1.25),
      (14.9, 12.6, 1.15),
      (17.9, 13.4, 0.95),
      (10.8, 14.3, 1.05),
      # Lower embers visible behind the front wire mesh
      (7.2, 17.3, 1.00),
      (10.9, 17.6, 1.20),
      (14.8, 17.1, 1.10),
      (17.6, 17.9, 0.95),
      (8.0, 21.6, 1.00),
      (11.8, 21.4, 1.25),
      (15.4, 21.1, 1.10),
      (12.6, 24.1, 1.05),
  ]

  def in_coal_volume(px: int, py: int) -> bool:
    if ellipse_dist(px, py, cx, cy_top + 0.1, rx_top - 0.8, ry_top - 0.5) <= 1.0:
      return True
    # Heaped coal bumps peaking slightly in the open top
    if py == 8 and px in (8, 9, 10, 12, 13, 14):
      return True
    if cy_top <= py <= cy_bot:
      rx_y, _ = basket_radii(py)
      if abs(px - cx) <= rx_y - 0.7:
        return True
    return ellipse_dist(px, py, cx, cy_bot, rx_bot - 0.6, ry_bot - 0.4) <= 1.0

  for y in range(7, 28):
    for x in range(2, 23):
      if not in_coal_volume(x, y):
        continue

      dists = []
      for idx, (lx, ly, w) in enumerate(coal_centers):
        d = math.hypot(x - lx, (y - ly) * 1.15) / w
        dists.append((d, idx, lx, ly))
      dists.sort(key=lambda item: item[0])

      d1, idx1, lx1, ly1 = dists[0]
      d2 = dists[1][0]
      crevice = (d2 - d1) < 0.42
      core_heat = math.hypot((x - cx) / 7.5, (y - 16.5) / 7.5)

      if crevice:
        if core_heat < 0.52:
          col = orange[4]
        elif core_heat < 0.85:
          col = orange[2]
        else:
          col = red[2] if (x + y) % 2 == 0 else orange[1]
      else:
        # Individual lumpy coal facet lit from inner heat & top-left
        facet_light = -0.55 * (x - lx1) - 0.65 * (y - ly1)
        if d1 < 0.85 and core_heat < 0.68:
          col = yellow[4] if idx1 % 3 == 0 else orange[5]
        elif facet_light > 0.35 or d1 < 1.15:
          col = orange[4] if core_heat < 0.92 else orange[3]
        elif facet_light > -0.35:
          col = orange[3] if (idx1 + x) % 2 == 0 else red[4]
        else:
          col = orange[2] if core_heat < 0.85 else red[3]
      pset(img, x, y, col)

  # Curated asymmetric white-hot ember sparks inside the glowing coals
  for hx, hy, hc in (
      (8, 10, yellow[5]),
      (11, 11, yellow[5]),
      (12, 9, yellow[4]),
      (15, 12, yellow[5]),
      (17, 11, orange[5]),
      (7, 13, orange[5]),
      (10, 18, yellow[5]),
      (14, 19, yellow[4]),
      (11, 22, orange[5]),
      (8, 8, orange[2]),
      (14, 8, orange[2]),
  ):
    pset(img, hx, hy, hc)

  # 4. Wrought-iron wire basket cage (posts, 5 vertical ribs, mid-hoop, base ring, front rim)
  # Left & right outer wire frame posts
  for step in range(28):
    py = cy_top + (step / 27.0) * (cy_bot - cy_top)
    rx_y, _ = basket_radii(py)
    iy = round(py)
    xl = round(cx - rx_y)
    xr = round(cx + rx_y)
    pset(img, xl, iy, kuro[0])
    pset(img, xl + 1, iy, kuro[4] if iy <= 18 else kuro[3])
    pset(img, xr - 1, iy, kuro[2] if iy <= 18 else kuro[1])
    pset(img, xr, iy, kuro[0])

  # 5 interior curved vertical iron wire bars (odd count = 6 glowing ember windows, zero face symmetry)
  for u in (-0.66, -0.33, 0.0, 0.33, 0.66):
    theta = u * (math.pi * 0.44)
    for step in range(26):
      s = step / 25.0
      cy_s = cy_top + s * (cy_bot - cy_top)
      rx_s = rx_top + s * (rx_bot - rx_top)
      ry_s = ry_top + s * (ry_bot - ry_top)
      wx = round(cx + math.sin(theta) * rx_s)
      wy = round(cy_s + math.cos(theta) * ry_s)
      if u < -0.1:
        wcol = kuro[4] if s < 0.4 else kuro[3]
      elif abs(u) <= 0.1:
        wcol = kuro[3] if s < 0.5 else kuro[2]
      else:
        wcol = kuro[2] if s < 0.35 else kuro[1]
      pset(img, wx, wy, wcol)

  # Curved horizontal mid-hoop wire
  s_mid = 0.52
  cy_mid = cy_top + s_mid * (cy_bot - cy_top)
  rx_mid = rx_top + s_mid * (rx_bot - rx_top)
  ry_mid = ry_top + s_mid * (ry_bot - ry_top)
  for a_step in range(41):
    theta = -math.pi * 0.48 + (a_step / 40.0) * (math.pi * 0.96)
    wx = round(cx + math.sin(theta) * rx_mid)
    wy = round(cy_mid + math.cos(theta) * ry_mid)
    if wx <= 7:
      hcol = kuro[4]
    elif wx <= 12:
      hcol = kuro[3]
    elif wx <= 16:
      hcol = kuro[2]
    else:
      hcol = kuro[1]
    pset(img, wx, wy, hcol)

  # Bottom iron base ring + 3 short iron standoffs
  for a_step in range(41):
    theta = -math.pi * 0.50 + (a_step / 40.0) * math.pi
    wx = round(cx + math.sin(theta) * rx_bot)
    wy = round(cy_bot + math.cos(theta) * ry_bot)
    if wx <= 9:
      bcol = kuro[3]
    elif wx <= 15:
      bcol = kuro[2]
    else:
      bcol = kuro[1]
    pset(img, wx, wy, bcol)
    pset(img, wx, wy + 1, kuro[0])

  for fx, fy, fc in (
      (6, 27, kuro[2]),
      (5, 27, kuro[0]),
      (7, 27, kuro[0]),
      (6, 28, kuro[0]),
      (12, 28, kuro[2]),
      (11, 28, kuro[0]),
      (13, 28, kuro[0]),
      (12, 29, kuro[0]),
      (18, 27, kuro[1]),
      (17, 27, kuro[0]),
      (19, 27, kuro[0]),
      (18, 28, kuro[0]),
  ):
    pset(img, fx, fy, fc)

  # Continuous front arc of the top iron wire rim
  for a_step in range(45):
    theta = -math.pi * 0.50 + (a_step / 44.0) * math.pi
    wx = round(cx + math.sin(theta) * (rx_top - 0.3))
    wy = round(cy_top + math.cos(theta) * (ry_top - 0.2))
    if wx <= 8:
      rcol = kuro[6] if wx <= 5 else kuro[5]
    elif wx <= 14:
      rcol = kuro[4]
    elif wx <= 18:
      rcol = kuro[3]
    else:
      rcol = kuro[2]
    pset(img, wx, wy, rcol)
    pset(img, wx, wy + 1, kuro[0])
  pset(img, 2, 11, kuro[0])
  pset(img, 2, 12, kuro[0])
  pset(img, 22, 11, kuro[0])
  pset(img, 22, 12, kuro[0])

  # 5. Long pair of steel fire tongs leaning diagonally against the right side of the basket
  tongs_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}

  # Spring-bow loop handle rising above the basket's upper-right rim (leaves (21, 4) open hole)
  loop_pixels = [
      (20, 2, steel[6]),
      (21, 2, steel[5]),
      (22, 2, steel[4]),
      (19, 3, steel[6]),
      (23, 3, steel[4]),
      (19, 4, steel[5]),
      (23, 4, steel[3]),
      (20, 5, steel[5]),
      (22, 5, steel[3]),
      # Pivot collar with bright rivet
      (21, 6, steel[4]),
      (22, 6, steel[3]),
      (21, 7, steel[5]),
      (22, 7, steel[6]),
      (23, 7, steel[3]),
      (22, 8, steel[4]),
      (23, 8, steel[3]),
  ]
  for tx, ty, tc in loop_pixels:
    tongs_core[(tx, ty)] = tc

  # Twin separated diagonal steel tong shafts (y = 9..25), leaning on basket rim at y = 11..12
  shaft_rows = [
      (9, 22, steel[5], 24, steel[4]),
      (10, 22, steel[5], 24, steel[4]),
      (11, 22, orange[4], 25, steel[5]),
      (12, 23, orange[3], 25, steel[4]),
      (13, 23, steel[5], 26, steel[4]),
      (14, 23, steel[5], 26, steel[4]),
      (15, 23, steel[5], 26, steel[5]),
      (16, 24, steel[5], 27, steel[4]),
      (17, 24, steel[5], 27, steel[4]),
      (18, 24, steel[5], 28, steel[4]),
      (19, 24, steel[4], 28, steel[4]),
      (20, 25, steel[5], 28, steel[3]),
      (21, 25, steel[5], 29, steel[4]),
      (22, 25, steel[4], 29, steel[4]),
      (23, 25, steel[4], 29, steel[3]),
      (24, 25, steel[5], 29, steel[4]),
      (25, 25, steel[4], 29, steel[3]),
  ]
  for ty, lx, lc, rx_t, rc in shaft_rows:
    tongs_core[(lx, ty)] = lc
    tongs_core[(rx_t, ty)] = rc

  # Curved inward coal-gripping pincer claws resting on the ground at bottom-right
  claw_pixels = [
      (25, 26, steel[5]),
      (26, 26, steel[3]),
      (26, 27, steel[4]),
      (29, 26, steel[4]),
      (28, 27, steel[4]),
      (29, 27, steel[2]),
  ]
  for tx, ty, tc in claw_pixels:
    tongs_core[(tx, ty)] = tc

  # Composite 4-connected dark steel[0] outline around tongs, then metallic core pixels
  for tx, ty in list(tongs_core.keys()):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      nx_p, ny_p = tx + dx, ty + dy
      if (nx_p, ny_p) not in tongs_core:
        pset(img, nx_p, ny_p, steel[0])

  for (tx, ty), tc in tongs_core.items():
    pset(img, tx, ty, tc)

  return img


def main() -> None:
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_directory>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-camp-cookbook-lid": draw_cookbook_lid(),
      "fa-camp-ember-tongs-basket": draw_ember_tongs_basket(),
  }

  for sprite_id, sprite_img in sprites.items():
    validate_sprite(sprite_img, (32, 32), sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()