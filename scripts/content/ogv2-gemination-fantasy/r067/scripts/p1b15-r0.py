import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(h, alpha=255):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMP = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGBS = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def put(img, x, y, rgba):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), rgba)


def is_border_4(mask, x, y, w, h):
  if not mask[y][x]:
    return False
  for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    nx, ny = x + dx, y + dy
    if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
      return True
  return False


def dist_to_segment(px, py, x0, y0, x1, y1):
  vx, vy = x1 - x0, y1 - y0
  wx, wy = px - x0, py - y0
  l2 = vx * vx + vy * vy
  if l2 <= 1e-9:
    return math.hypot(px - x0, py - y0), 0.0, x0, y0
  t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
  cx, cy = x0 + t * vx, y0 + t * vy
  return math.hypot(px - cx, py - cy), t, cx, cy


def make_temple_flame_screen():
  """48x32 px: Three hinged copper panels in a shallow zigzag on blunt feet,

  pointed upper edges forming one tall central flame between two shorter ones.
  """
  w, h = 48, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  rng = random.Random(101)

  cop = RAMP["orange"]  # 6 shades: #4a2028 .. #f6cc7c
  brz = RAMP["cha"]  # 8 shades: #24142a .. #e8c890
  pat = RAMP["midori"]  # antique verdigris accents
  gld = RAMP["yellow"]  # warm flame glint
  ink = RAMP["ink"]  # opaque contact shadow

  y_bot = {}
  y_front = {}

  # Panel 1 (left, x=4..16): faces front-left, recedes from y=26 to y=22
  p1_front = [16, 15, 13, 14, 12, 9, 7, 9, 11, 12, 13, 13, 13]
  for i, x in enumerate(range(4, 17)):
    y_bot[x] = round(26 - 4 * (x - 4) / 12.0)
    y_front[x] = p1_front[i]

  # Panel 2 (center, x=16..31): faces front-right, advances from y=22 to y=26
  p2_front = [13, 13, 11, 12, 10, 8, 6, 4, 5, 7, 9, 11, 13, 12, 14, 15]
  for i, x in enumerate(range(16, 32)):
    y_bot[x] = round(22 + 4 * (x - 16) / 15.0)
    y_front[x] = p2_front[i]

  # Panel 3 (right, x=31..43): faces front-left, recedes from y=26 to y=22
  p3_front = [15, 15, 14, 12, 11, 9, 7, 9, 11, 13, 12, 13, 14]
  for i, x in enumerate(range(31, 44)):
    y_bot[x] = round(26 - 4 * (x - 31) / 12.0)
    y_front[x] = p3_front[i]

  # 3/4 top-down panel thickness: 4px deep top plane (3px at sharp flame tips)
  y_back = {}
  for x in range(4, 44):
    if x in (10, 23, 37):
      y_back[x] = y_front[x] - 3
    else:
      y_back[x] = y_front[x] - 4

  # 1. Soft opaque contact shadow on floor following zigzag footprint & feet
  foot_centers = (5, 16, 31, 42)
  for x in range(2, 46):
    cx = min(max(x, 4), 43)
    yb = y_bot[cx]
    near_foot = min(abs(x - fc) for fc in foot_centers) <= 3
    sy0 = yb if near_foot else yb + 1
    sy1 = min(30, yb + 4 if near_foot else yb + 3)
    for y in range(sy0, sy1 + 1):
      is_edge = (y == sy1) or (x <= 3) or (x >= 44) or (y == sy0 and near_foot)
      put(img, x, y, ink[1] if is_edge else ink[0])

  # 2. Rear heel blocks of blunt feet peeking slightly behind recessed posts
  for fc in (16, 42):
    yb = y_bot[fc]
    for fx in range(fc - 1, fc + 2):
      put(img, fx, yb - 2, brz[0])
      put(img, fx, yb - 1, brz[3])

  # 3. Right-end thickness face of Panel 3 (x=44..45) for crisp 3D slab volume
  for y in range(y_back[43] + 1, y_bot[43] + 1):
    if y == y_back[43] + 1 or y == y_bot[43]:
      put(img, 44, y, cop[0])
    else:
      put(img, 44, y, cop[1])
  for y in range(y_back[43] + 2, y_bot[43]):
    put(img, 45, y, cop[0])

  # 4. Copper panels: top beveled planes + front faces + moldings + flame reliefs
  for x in range(4, 44):
    ybk = y_back[x]
    yfr = y_front[x]
    ybt = y_bot[x]

    if x < 16:
      panel = 0
    elif x < 31:
      panel = 1
    else:
      panel = 2

    slope = y_front[min(43, x + 1)] - y_front[max(4, x - 1)]
    prev_ybk = y_back[x - 1] if x > 4 else ybt
    next_ybk = y_back[x + 1] if x < 43 else y_back[43] + 1

    # Top plane of copper panels and pointed flames
    for y in range(ybk, yfr + 1):
      if y == ybk or y < prev_ybk or (x < 43 and y < next_ybk) or x == 4:
        if y < yfr:
          put(img, x, y, cop[0])
          continue
      if x == 4:
        put(img, x, y, cop[0])
        continue
      if y == yfr:
        # Front-top rim highlight separating top plane from front face
        if slope <= 0 and panel != 1:
          put(img, x, y, cop[5])
        elif slope < 0:
          put(img, x, y, cop[5])
        else:
          put(img, x, y, cop[4])
      else:
        # Interior of visible top thickness surface
        if slope < 0:
          put(img, x, y, cop[5] if y == yfr - 1 else cop[4])
        elif slope == 0:
          put(img, x, y, cop[4] if panel != 1 else cop[3])
        else:
          put(img, x, y, cop[4] if y == yfr - 1 else cop[3])

    # Front vertical face of copper panels
    y_waist = ybt - 7
    for y in range(yfr + 1, ybt + 1):
      if y == ybt or x == 4 or x == 43:
        put(img, x, y, cop[0])
        continue

      # Base hammered copper tone determined by 3/4 panel angle
      if panel in (0, 2):
        # Facing front-left toward top-left light
        base_idx = 4 if (y - yfr < 4 and slope <= 0) else 3
        if panel == 2 and x in (32, 33):
          base_idx = 2  # Cast shadow from center panel fold
        if rng.random() < 0.14 and base_idx == 3:
          base_idx = 4
      else:
        # Center panel angled front-right
        base_idx = 3 if (x < 23 and y < y_waist) else 2
        if x > 27 and y > y_waist:
          base_idx = 1
        if rng.random() < 0.12 and base_idx == 2:
          base_idx = 3

      col = cop[base_idx]

      # Horizontal stepped temple waist-rail molding with top ledge
      if y == y_waist - 1:
        col = cop[1]
      elif y == y_waist:
        col = cop[5] if panel in (0, 2) else cop[4]
      elif y == y_waist + 1:
        col = cop[1]

      # Recessed lower copper box with visible bottom inner ledge
      in_p0 = panel == 0 and 6 <= x <= 14
      in_p1 = panel == 1 and 18 <= x <= 29
      in_p2 = panel == 2 and 33 <= x <= 41
      if (in_p0 or in_p1 or in_p2) and (y_waist + 2 <= y <= ybt - 2):
        lx0 = 6 if in_p0 else (18 if in_p1 else 33)
        lx1 = 14 if in_p0 else (29 if in_p1 else 41)
        if y == y_waist + 2 or x == lx0:
          col = cop[1]
        elif y == ybt - 2:
          col = cop[4] if panel in (0, 2) else cop[3]
        elif x == lx1:
          col = cop[3] if panel in (0, 2) else cop[2]
        else:
          col = cop[2] if panel in (0, 2) else cop[1]
          # Subtle verdigris patina in deep plaque corners
          if y == ybt - 3 and x in (lx0 + 1, lx1 - 1):
            col = pat[3] if panel in (0, 2) else pat[2]

      put(img, x, y, col)

  # 5. Embossed inner sacred flame reliefs on upper front faces
  # Left flame relief (centered around x=10)
  for y in range(11, 16):
    put(img, 9, y, cop[5] if y < 14 else cop[4])
    put(img, 10, y - 1, gld[4] if y == 12 else cop[4])
    put(img, 11, y, cop[1])

  # Tall central flame relief (centered around x=23..24)
  for y in range(7, 16):
    put(img, 23, y, cop[5] if y < 12 else cop[4])
    put(img, 24, y + 1 if y < 15 else 15, cop[3] if y < 12 else cop[2])
    put(img, 25, min(15, y + 1), cop[1])
  for dx, dy, c in (
      (-2, 12, cop[4]),
      (-2, 13, cop[5]),
      (-1, 11, gld[4]),
      (-1, 12, cop[5]),
      (-1, 13, cop[4]),
      (2, 13, cop[3]),
      (2, 14, cop[1]),
  ):
    put(img, 23 + dx, dy, c)

  # Right flame relief (centered around x=37)
  for y in range(11, 16):
    put(img, 36, y, cop[5] if y < 14 else cop[4])
    put(img, 37, y - 1, gld[4] if y == 12 else cop[4])
    put(img, 38, y, cop[1])

  # 6. Zigzag vertical hinge seams & heavy bronze hinge clasps (x=16, x=31)
  for y in range(y_front[16] + 1, y_bot[16]):
    put(img, 16, y, cop[1])  # Recessed valley fold
  for y in range(y_front[31] + 1, y_bot[31]):
    put(img, 31, y, cop[4])  # Protruding ridge fold

  for hx in (16, 31):
    yb = y_bot[hx]
    for hy in (yb - 9, yb - 4):
      put(img, hx - 1, hy, brz[5])
      put(img, hx, hy, brz[6])
      put(img, hx + 1, hy, brz[2])
      put(img, hx - 1, hy + 1, brz[3])
      put(img, hx, hy + 1, brz[4])
      put(img, hx + 1, hy + 1, brz[0])

  # 7. Four chunky blunt feet protruding forward with clear 3/4 top planes
  for fc in foot_centers:
    yb = y_bot[fc]
    x0, x1 = fc - 2, fc + 1
    y0, y1 = yb - 1, yb + 3
    for fx in range(x0, x1 + 1):
      for fy in range(y0, y1 + 1):
        if fx in (x0, x1) or fy in (y0, y1):
          put(img, fx, fy, brz[0])
        elif fy == y0 + 1:
          # Visible top plane of protruding blunt foot
          put(img, fx, fy, brz[6] if fx == x0 + 1 else brz[5])
        else:
          # Front face of blunt foot
          put(img, fx, fy, brz[4] if fx == x0 + 1 else brz[2])

  return img


def make_ribbon_dancer_statue():
  """32x48 px: A white marble dancer stands on a low round base, with one

  raised arm pulling a broad carved ribbon into a loop that meets her flared
  skirt.
  """
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  mrb = RAMP["white"]  # 7 shades: #6e6a84 .. #fcfaf4
  stn = RAMP["concrete"]  # 7 shades: #3a3452 .. #e6e2d0
  ink = RAMP["ink"]

  # 1. Soft opaque contact shadow under the low round base
  for y in range(37, 47):
    for x in range(3, 29):
      dx = (x - 15.6) / 12.0
      dy = (y - 41.8) / 4.2
      d2 = dx * dx + dy * dy
      if d2 <= 1.0:
        put(img, x, y, ink[1] if d2 > 0.74 else ink[0])

  # 2. Low round stone base in 3/4 top-down perspective (8px visible top ellipse + 4px front rim)
  base_mask = [[False] * w for _ in range(h)]
  top_mask = [[False] * w for _ in range(h)]
  for y in range(33, 46):
    for x in range(3, 28):
      dx = (x - 15.0) / 11.0
      dy_top = (y - 37.5) / 3.8
      dy_bot = (y - 40.5) / 3.8
      in_top = (dx * dx + dy_top * dy_top) <= 1.0
      in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0
      in_mid = abs(dx) <= 1.0 and 37.5 <= y <= 40.5
      if in_top or in_bot or in_mid:
        base_mask[y][x] = True
      if (dx * dx) / 0.86 + ((y - 37.4) / 3.2) ** 2 <= 1.0:
        top_mask[y][x] = True

  for y in range(33, 46):
    for x in range(3, 28):
      if not base_mask[y][x]:
        continue
      if is_border_4(base_mask, x, y, w, h):
        put(img, x, y, stn[0])
      elif top_mask[y][x]:
        # Visible circular top plane of the low round base
        sdx = (x - 14.3) / 6.8
        sdy = (y - 37.6) / 2.2
        if sdx * sdx + sdy * sdy <= 1.0:
          put(img, x, y, stn[2] if x < 15 else stn[1])
        elif x < 14 and y < 38:
          put(img, x, y, stn[6])
        elif x < 19:
          put(img, x, y, stn[5])
        else:
          put(img, x, y, stn[4])
      else:
        # Front cylindrical wall of the low round base
        dy_rim = abs(y - (37.5 + 3.4 * math.sqrt(max(0.0, 1.0 - ((x - 15.0) / 11.0) ** 2))))
        if dy_rim < 0.85 and y >= 38 and 6 <= x <= 22:
          put(img, x, y, stn[6] if x < 14 else stn[5])
        elif x < 10:
          put(img, x, y, stn[4])
        elif x < 16:
          put(img, x, y, stn[3])
        elif x < 21:
          put(img, x, y, stn[2])
        else:
          put(img, x, y, stn[1])

  # 3. Build 3D volumetric masks for the white marble dancer & broad ribbon
  marble = [[False] * w for _ in range(h)]
  part_tag = [[""] * w for _ in range(h)]
  rib_offset = [[0.0] * w for _ in range(h)]

  def mark(x, y, tag):
    if 0 <= x < w and 0 <= y < h:
      marble[y][x] = True
      part_tag[y][x] = tag

  # Petite marble feet on top of base
  for fx, fy in ((11, 36), (12, 36), (11, 37), (12, 37), (15, 36), (16, 36), (15, 37), (16, 37)):
    mark(fx, fy, "foot")

  # Flared conical skirt (3/4 top-down union of ellipses from waist to wavy circular hem)
  for step in range(45):
    s = step / 44.0
    flare = s ** 1.18
    cx = 13.0 + 0.4 * flare
    cy = 22.3 + 9.2 * s
    rx = 2.2 + 6.3 * flare
    ry = 1.0 + 3.4 * flare
    for y in range(21, 38):
      for x in range(4, 24):
        ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
        wave = 1.0 + (0.06 * math.cos(5.0 * ang) if s > 0.65 else 0.0)
        ndx = (x - cx) / (rx * wave)
        ndy = (y - cy) / (ry * wave)
        if ndx * ndx + ndy * ndy <= 1.0:
          mark(x, y, "skirt")

  # Torso and shoulder top plane
  for step in range(20):
    s = step / 19.0
    cx = 12.9
    cy = 22.0 - 5.6 * s
    rx = 2.2 + 1.2 * (s ** 1.3)
    ry = 1.1 + 0.4 * s
    for y in range(14, 24):
      for x in range(8, 18):
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
          mark(x, y, "torso")

  # Outstretched left arm for graceful dance balance
  left_arm_pts = [(10.2, 16.8), (7.2, 17.7), (4.6, 18.8)]
  for y in range(14, 22):
    for x in range(3, 12):
      dmin = min(
          dist_to_segment(x, y, left_arm_pts[i][0], left_arm_pts[i][1], left_arm_pts[i + 1][0], left_arm_pts[i + 1][1])[0]
          for i in range(len(left_arm_pts) - 1)
      )
      if dmin <= 1.55:
        mark(x, y, "l_arm")

  # Raised right arm reaching overhead to pull the ribbon
  right_arm_pts = [(15.6, 16.4), (16.9, 11.8), (16.1, 5.5)]
  for y in range(4, 18):
    for x in range(14, 20):
      dmin = min(
          dist_to_segment(x, y, right_arm_pts[i][0], right_arm_pts[i][1], right_arm_pts[i + 1][0], right_arm_pts[i + 1][1])[0]
          for i in range(len(right_arm_pts) - 1)
      )
      if dmin <= 1.55:
        mark(x, y, "r_arm")

  # Sculpted head and classical top hair bun (clearly distinct from raised arm)
  for y in range(8, 17):
    for x in range(8, 16):
      in_head = ((x - 12.1) / 2.3) ** 2 + ((y - 12.6) / 2.6) ** 2 <= 1.0
      in_bun = ((x - 10.6) / 1.7) ** 2 + ((y - 9.7) / 1.5) ** 2 <= 1.0
      in_neck = ((x - 12.5) / 1.5) ** 2 + ((y - 15.2) / 1.1) ** 2 <= 1.0
      if in_bun:
        mark(x, y, "bun")
      elif in_head:
        mark(x, y, "head")
      elif in_neck:
        mark(x, y, "torso")

  # Broad carved ribbon forming an overhead arch & wide right loop meeting flared skirt
  ribbon_pts = [
      (9.5, 4.3, 1.35),
      (12.8, 3.6, 1.75),
      (16.2, 4.3, 2.05),
      (20.6, 3.7, 2.20),
      (24.8, 6.2, 2.20),
      (27.3, 12.2, 2.20),
      (27.5, 19.8, 2.20),
      (25.7, 26.5, 2.15),
      (22.6, 30.2, 2.10),
      (19.8, 31.2, 2.00),
  ]

  for y in range(1, 35):
    for x in range(7, 31):
      best_norm = 999.0
      best_off = 0.0
      for i in range(len(ribbon_pts) - 1):
        x0, y0, r0 = ribbon_pts[i]
        x1, y1, r1 = ribbon_pts[i + 1]
        d, t, cx, cy = dist_to_segment(x, y, x0, y0, x1, y1)
        rad = r0 + (r1 - r0) * t
        nd = d / rad
        if nd < best_norm:
          best_norm = nd
          best_off = (0.65 * (y - cy) + 0.58 * (x - cx)) / rad
      if best_norm <= 1.0:
        mark(x, y, "ribbon")
        rib_offset[y][x] = best_off

  # 4. Render white marble outline & 3D top-left shading
  for y in range(h):
    for x in range(w):
      if not marble[y][x]:
        continue
      if is_border_4(marble, x, y, w, h):
        put(img, x, y, mrb[0])
        continue

      tag = part_tag[y][x]
      col = mrb[4]

      if tag == "ribbon":
        off = rib_offset[y][x]
        # Broad ribbon top plane (upper-left) vs carved thickness edge (lower-right)
        if off < -0.32:
          col = mrb[6]
        elif off < 0.08:
          col = mrb[5]
        elif off < 0.42:
          col = mrb[4]
        elif off < 0.72:
          col = mrb[2]
        else:
          col = mrb[1]
        # Sculpted fold crease where ribbon loop meets the right side of skirt
        if 19 <= x <= 21 and 29 <= y <= 32:
          col = mrb[2] if y < 31 else mrb[1]

      elif tag == "bun":
        col = mrb[6] if (x <= 11 and y <= 10) else mrb[4]

      elif tag == "head":
        if y <= 11:
          col = mrb[6] if x <= 12 else mrb[5]  # Visible top crown of head
        elif y <= 13:
          col = mrb[5] if x <= 12 else mrb[4]
        else:
          col = mrb[4] if x <= 11 else (mrb[3] if x <= 12 else mrb[2])

      elif tag == "l_arm":
        col = mrb[6] if not marble[y - 1][x] or y <= 17 else mrb[3]

      elif tag == "r_arm":
        if y <= 6:
          col = mrb[6]  # Raised hand catching overhead light
        else:
          col = mrb[5] if x <= 16 else mrb[3]

      elif tag == "torso":
        if y <= 17:
          col = mrb[6] if x <= 13 else mrb[5]  # Top plane of shoulders
        elif y >= 22:
          # Carved waist sash curving downward in 3/4 view
          col = mrb[5] if x <= 13 else mrb[3]
        else:
          col = mrb[5] if x <= 12 else (mrb[4] if x <= 13 else mrb[2])

      elif tag == "skirt":
        # 3/4 conical flared skirt with carved radial pleats
        dx = x - 13.2
        dy = y - 22.5
        ang = math.atan2(dy, dx)
        pleat = math.sin(ang * 5.5)
        if dx < -3.0:
          idx = 6 if pleat > 0.25 else 5
        elif dx < 0.5:
          idx = 5 if pleat > 0.15 else 4
        elif dx < 3.8:
          idx = 4 if pleat > 0.2 else (2 if pleat < -0.45 else 3)
        else:
          idx = 3 if y < 29 else (1 if pleat < -0.2 else 2)
        if y == 23 and 11 <= x <= 15:
          idx = 2  # Soft crease directly beneath waist sash
        col = mrb[idx]

      elif tag == "foot":
        col = mrb[4] if x in (11, 15) else mrb[2]

      put(img, x, y, col)

  # Subtle internal separation crease between head and raised arm if touching
  for y in range(11, 15):
    if marble[y][14] and marble[y][15]:
      put(img, 14, y, mrb[0] if y < 14 else mrb[1])

  return img


def draw_paddle_on_canvas(img, sock_x, sock_y, tilt_deg, total_len, blade_start, max_hw, neck_hw):
  """Draws one ceremonial wooden rice paddle (shamoji) standing blade-up in 3/4 view."""
  w, h = img.size
  ced = RAMP["cedar"]  # 7 shades: #3b2634 .. #e6c898

  rad = math.radians(tilt_deg)
  sin_a = math.sin(rad)
  cos_a = math.cos(rad)
  blade_len = total_len - blade_start

  mask = [[False] * w for _ in range(h)]
  coords_uv = [[(0.0, 0.0, 0.0)] * w for _ in range(h)]

  for y in range(h):
    for x in range(w):
      # Transform pixel relative to socket anchor pointing upward along tilted paddle axis
      rx = x - sock_x
      ry = sock_y - y
      d = ry * cos_a + rx * sin_a
      u = rx * cos_a - ry * sin_a

      if d < -0.6 or d > total_len:
        continue

      if d < blade_start:
        hw = neck_hw
        s = 0.0
      else:
        s = (d - blade_start) / blade_len
        if s <= 0.56:
          t = s / 0.56
          hw = neck_hw + (max_hw - neck_hw) * (0.5 - 0.5 * math.cos(math.pi * t))
        else:
          t = (s - 0.56) / 0.44
          hw = max_hw * (max(0.0, 1.0 - (t ** 2.15)) ** 0.5)

      if abs(u) <= hw:
        mask[y][x] = True
        coords_uv[y][x] = (d, u, s)

  for y in range(h):
    for x in range(w):
      if not mask[y][x]:
        continue
      if is_border_4(mask, x, y, w, h):
        put(img, x, y, ced[0])
        continue

      d, u, s = coords_uv[y][x]

      if d < blade_start:
        # Sturdy wooden handle
        if y >= int(sock_y):
          col = ced[1]
        elif u < -0.2:
          col = ced[5]
        elif u < 0.5:
          col = ced[4]
        else:
          col = ced[2]
        put(img, x, y, col)
        continue

      # Broad oval blade in 3/4 top-down view:
      # Check top 2px rim (visible upper thickness plane of tilted paddle)
      near_top_1 = (y - 1 < 0) or (not mask[y - 1][x]) or is_border_4(mask, x, y - 1, w, h)
      near_top_2 = (y - 2 < 0) or (not mask[y - 2][x]) or is_border_4(mask, x, y - 2, w, h)
      near_right = (x + 1 >= w) or (not mask[y][x + 1]) or is_border_4(mask, x + 1, y, w, h)

      if s > 0.52 and (near_top_1 or near_top_2):
        # Bright 3/4 top rim plane
        col = ced[6] if u <= 1.2 else ced[5]
      elif u > 1.2 and near_right:
        # Shaded right-side thickness bevel
        col = ced[1] if s < 0.55 else ced[2]
      elif s > 0.50 and ((y - 3 < 0) or is_border_4(mask, x, max(0, y - 3), w, h)):
        # Subtle inner lip crease showing shallow concave paddle scoop
        col = ced[3] if u < 1.5 else ced[2]
      else:
        # Scooped ceremonial hinoki/cedar blade face with subtle diagonal wood grain
        grain = (x * 2 + y) % 8
        if u < -1.5:
          idx = 5 if grain != 0 else 4
        elif u < 1.6:
          idx = 5 if (s < 0.62 and grain in (2, 3)) else 4
          if 0.35 <= s <= 0.58 and -0.8 <= u <= 1.0 and grain in (1, 2, 3):
            idx = 6  # Soft sheen inside concave scoop bowl
        else:
          idx = 3 if grain != 0 else 2

        # Small ceremonial burnt-wood brand seal near lower blade center
        if 0.18 <= s <= 0.31 and abs(u) <= 0.9:
          if (int(round(d)) + int(round(u))) % 2 == 0:
            idx = 1
          else:
            idx = 2

        col = ced[idx]

      put(img, x, y, col)


def make_festival_rice_paddle_rack():
  """32x48 px: Three ceremonial wooden rice paddles stand blade-up in a red floor

  block, their broad oval blades forming a fan above the gold front rail.
  """
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  red = RAMP["red"]  # 6 shades: #3a1030 .. #ee9a6a
  gld = RAMP["yellow"]  # 6 shades: #4a3020 .. #f8eca0
  ced = RAMP["cedar"]
  ink = RAMP["ink"]

  # 1. Soft opaque contact shadow under the red floor block
  for y in range(39, 47):
    for x in range(3, 29):
      if (x in (3, 28)) and (y in (39, 46)):
        continue
      is_edge = (x in (3, 28)) or (y in (39, 46))
      put(img, x, y, ink[1] if is_edge else ink[0])

  # 2. Red floor block in 3/4 top-down view:
  # Large visible top plane (y=29..37) + sculpted front face with low corner feet (y=38..44)
  for y in range(29, 38):
    t = (y - 29) / 8.0
    xl = round(5.4 - 1.4 * t)
    xr = round(25.6 + 1.4 * t)
    for x in range(xl, xr + 1):
      if y == 29 or x == xl or x == xr:
        put(img, x, y, red[0])
      elif y == 37:
        # Front-top lacquer bevel highlight
        put(img, x, y, red[5] if x <= 18 else red[4])
      else:
        if x + y <= 43:
          put(img, x, y, red[5] if (y == 30 and x <= 12) else red[4])
        elif x <= 21:
          put(img, x, y, red[4] if y <= 33 else red[3])
        else:
          put(img, x, y, red[3])

  # Three dark handle sockets carved into the top plane of the red floor block
  for sx0, sx1 in ((9, 12), (14, 17), (19, 22)):
    for sy in range(32, 35):
      for sx in range(sx0, sx1 + 1):
        put(img, sx, sy, red[1] if sy == 34 else red[0])

  # Front vertical face of red floor block (y=38..44)
  for y in range(38, 45):
    for x in range(4, 28):
      # Low central foot cutout arch at y=44
      if y == 44 and 10 <= x <= 21:
        continue
      if x in (4, 27) or (y == 44) or (y == 43 and 10 <= x <= 21) or (y == 44 and x in (9, 22)):
        put(img, x, y, red[0])
      elif y == 40 and 7 <= x <= 24:
        put(img, x, y, red[1])  # Recessed lacquer groove shadow
      elif y == 41 and 7 <= x <= 24:
        put(img, x, y, red[4] if x <= 15 else red[3])  # Groove lower catchlight
      else:
        if x <= 12:
          put(img, x, y, red[3])
        elif x <= 23:
          put(img, x, y, red[2])
        else:
          put(img, x, y, red[1])

  # 3. Three ceremonial wooden rice paddles fanning out blade-up from the sockets
  # Side paddles first, then central tall paddle slightly forward in the fan
  draw_paddle_on_canvas(
      img, sock_x=11.0, sock_y=33.0, tilt_deg=-14.0, total_len=28.2, blade_start=12.4, max_hw=4.65, neck_hw=1.65
  )
  draw_paddle_on_canvas(
      img, sock_x=20.0, sock_y=33.0, tilt_deg=14.0, total_len=28.2, blade_start=12.4, max_hw=4.65, neck_hw=1.65
  )
  draw_paddle_on_canvas(
      img, sock_x=15.5, sock_y=33.0, tilt_deg=0.0, total_len=31.0, blade_start=13.0, max_hw=5.55, neck_hw=1.75
  )

  # 1px cast shadow from gold front rail onto the wooden handles at y=29
  for hx in range(7, 25):
    r, g, b, a = img.getpixel((hx, 29))
    if a == 255 and (r, g, b) in {(c[0], c[1], c[2]) for c in ced[2:]}:
      put(img, hx, 29, ced[1])

  # 4. Short front red side posts holding up the gold front rail (x=4..6, x=25..27)
  for px0 in (4, 25):
    for y in range(28, 36):
      put(img, px0, y, red[0])
      put(img, px0 + 1, y, red[4] if px0 == 4 else red[3])
      put(img, px0 + 2, y, red[0] if px0 == 25 else red[2])
      if px0 == 4:
        put(img, px0 + 2, y, red[0] if y < 30 else red[2])
    put(img, px0 + 1, 36, red[2])

  # 5. Gleaming Gold Front Rail crossing in front of the three paddle necks (y=24..28)
  for x in range(3, 29):
    # Top outline
    put(img, x, 24, gld[0])
    # Visible 3/4 top plane of the gold rail
    if x in (3, 28):
      put(img, x, 25, gld[0])
    else:
      put(img, x, 25, gld[5] if x <= 18 else gld[4])

    # Upper front metallic face
    if x in (3, 28):
      put(img, x, 26, gld[0])
      put(img, x, 27, gld[0])
    else:
      if 10 <= x <= 13:
        c26 = gld[5]
      elif x <= 19:
        c26 = gld[4]
      elif x <= 24:
        c26 = gld[3]
      else:
        c26 = gld[2]
      c27 = gld[3] if x <= 13 else (gld[2] if x <= 21 else gld[1])
      put(img, x, 26, c26)
      put(img, x, 27, c27)

    # Bottom outline
    put(img, x, 28, gld[0])

  # Ornate gold end-cap finials above the two front posts (x=4..6 and x=25..27)
  for fx0, bright in ((4, True), (25, False)):
    for fx in range(fx0, fx0 + 3):
      put(img, fx, 23, gld[0])
    put(img, fx0, 24, gld[0])
    put(img, fx0 + 1, 24, gld[5] if bright else gld[4])
    put(img, fx0 + 2, 24, gld[0])
    put(img, fx0 + 1, 25, gld[5])

  # Gold finial nubs at x=3 and x=28
  put(img, 3, 25, gld[0])
  put(img, 3, 26, gld[4])
  put(img, 28, 26, gld[2])
  put(img, 2, 26, gld[0])
  put(img, 29, 26, gld[0])
  put(img, 2, 25, gld[0])
  put(img, 2, 27, gld[0])
  put(img, 29, 25, gld[0])
  put(img, 29, 27, gld[0])

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
  w = img.width
  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      x, y = idx % w, idx // w
      raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
    if a == 255 and (r, g, b) not in ALLOWED_RGBS:
      x, y = idx % w, idx // w
      raise ValueError(
          f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
      )


def main():
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python generate_sprites.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  random.seed(2026)

  sprites = [
      ("fa-temple-flame-screen", (48, 32), make_temple_flame_screen()),
      ("fa-ribbon-dancer-statue", (32, 48), make_ribbon_dancer_statue()),
      ("fa-festival-rice-paddle-rack", (32, 48), make_festival_rice_paddle_rack()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()