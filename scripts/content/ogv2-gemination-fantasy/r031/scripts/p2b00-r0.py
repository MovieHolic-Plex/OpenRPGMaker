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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2]) for shades in C.values() for rgba in shades
}


def put(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def stamp_grid(img, x0, y0, rows, cmap):
  for dy, row in enumerate(rows):
    for dx, ch in enumerate(row):
      if ch != "." and ch in cmap:
        put(img, x0 + dx, y0 + dy, cmap[ch])


def is_boundary(mask, x, y, w, h):
  for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
    if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
      return True
  return False


def closest_on_bezier(px, py, p0, p1, p2, steps=80):
  best_d2 = 1e9
  best_t = 0.0
  best_v = 0.0
  prev_x, prev_y = p0
  for i in range(1, steps + 1):
    t = i / steps
    mt = 1.0 - t
    bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    sx = bx - prev_x
    sy = by - prev_y
    seg_l2 = sx * sx + sy * sy
    if seg_l2 > 1e-9:
      u = max(0.0, min(1.0, ((px - prev_x) * sx + (py - prev_y) * sy) / seg_l2))
      cx = prev_x + u * sx
      cy = prev_y + u * sy
      dx = px - cx
      dy = py - cy
      d2 = dx * dx + dy * dy
      if d2 < best_d2:
        best_d2 = d2
        best_t = (i - 1 + u) / steps
        seg_l = math.sqrt(seg_l2)
        # Normal pointing down/front relative to travel direction
        nx = -sy / seg_l
        ny = sx / seg_l
        best_v = dx * nx + dy * ny
    prev_x, prev_y = bx, by
  return best_t, best_v, math.sqrt(best_d2)


# ---------------------------------------------------------------------------
# Sprite 1: fa-cushion-of-primroses (32x16)
# ---------------------------------------------------------------------------
def draw_primrose_leaf(
    img, x0, y0, x1, y1, half_w, is_front=False, light_bias=0.0
):
  w, h = img.size
  vx = x1 - x0
  vy = y1 - y0
  length = math.hypot(vx, vy)
  if length < 1e-6:
    return set()
  ux, uy = vx / length, vy / length
  px, py = -uy, ux

  mask = {}
  for y in range(h):
    for x in range(w):
      dx = (x + 0.5) - x0
      dy = (y + 0.5) - y0
      t = (dx * ux + dy * uy) / length
      if -0.05 <= t <= 1.02:
        tc = max(0.0, min(1.0, t))
        v = dx * px + dy * py
        # Spatulate primrose leaf shape wider toward outer half + crinkled margin
        swell = (math.sin((tc**0.72) * math.pi)) ** 0.58
        base_pad = 0.30 * (1.0 - tc)
        crinkle = 0.28 * math.sin(tc * 15.0 + 0.7)
        loc_w = half_w * (swell + base_pad) + crinkle * (0.3 + 0.7 * tc)
        if abs(v) <= loc_w:
          mask[(x, y)] = (tc, v, loc_w)

  fol = C["foliage"]
  moss = C["moss"]
  for (x, y), (tc, v, loc_w) in mask.items():
    if is_boundary(mask, x, y, w, h):
      put(img, x, y, fol[0])
      continue

    # 3/4 front thickness lip on lower front-facing leaves
    if is_front and ((x, y + 1) not in mask or is_boundary(mask, x, y + 1, w, h)):
      put(img, x, y, fol[1] if x > 16 else fol[2])
      continue

    # Sunken central midrib vein
    if abs(v) < 0.55 and tc < 0.84:
      put(img, x, y, fol[1] if tc < 0.4 else fol[2])
      continue

    # Lateral V-veins and bullate/crinkled ridges between veins
    vein_wave = math.sin((tc * length - abs(v) * 0.65) * 2.35)
    # Top-left directional lighting
    top_left = ((16.0 - x) * 0.035 + (7.5 - y) * 0.07) + light_bias
    shade_val = 3.6 + top_left + 0.95 * vein_wave
    if v * py > 0.5:
      shade_val -= 0.45

    if shade_val >= 5.25:
      col = fol[6] if (x + y) % 3 != 0 else moss[5]
    elif shade_val >= 4.35:
      col = fol[5]
    elif shade_val >= 3.35:
      col = fol[4]
    elif shade_val >= 2.45:
      col = fol[3]
    else:
      col = fol[2]
    put(img, x, y, col)

  return set(mask.keys())


def build_cushion_of_primroses():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  fol = C["foliage"]
  yel = C["yellow"]
  org = C["orange"]

  # Draw overlapping crinkled rosette leaves from back to front
  leaves_spec = [
      (15.5, 7.5, 15.5, 0.4, 3.1, False, 0.25),
      (14.5, 7.5, 6.2, 1.0, 3.1, False, 0.45),
      (16.5, 7.5, 25.0, 1.0, 3.1, False, -0.05),
      (14.0, 7.8, 1.2, 3.8, 3.2, False, 0.55),
      (17.0, 7.8, 30.2, 4.0, 3.2, False, -0.20),
      (13.5, 8.2, 0.4, 8.6, 3.5, True, 0.35),
      (17.5, 8.2, 31.2, 8.8, 3.5, True, -0.35),
      (13.8, 8.5, 2.8, 13.0, 3.3, True, 0.10),
      (17.2, 8.5, 28.8, 13.0, 3.3, True, -0.45),
      (14.5, 8.2, 9.2, 14.2, 3.4, True, 0.0),
      (16.5, 8.2, 22.2, 14.2, 3.4, True, -0.30),
      (15.5, 8.0, 15.5, 14.5, 3.9, True, -0.05),
  ]

  rosette_canvas = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  all_leaf_pixels = set()
  for spec in leaves_spec:
    pts = draw_primrose_leaf(rosette_canvas, *spec)
    all_leaf_pixels |= pts

  # Opaque soft contact shadow beneath lower-right edge of the cushion
  for x, y in all_leaf_pixels:
    if y >= 10:
      for sx, sy, scol in (
          (x + 1, y + 1, C["ink"][0]),
          (x, y + 1, C["ink"][0]),
          (x + 1, y + 2, C["soil"][0]),
      ):
        if 0 <= sx < 32 and 0 <= sy < 16 and (sx, sy) not in all_leaf_pixels:
          if img.getpixel((sx, sy))[3] == 0 or scol == C["ink"][0]:
            put(img, sx, sy, scol)

  # Composite rosette leaves onto main canvas
  for y in range(16):
    for x in range(32):
      px_col = rosette_canvas.getpixel((x, y))
      if px_col[3] == 255:
        put(img, x, y, px_col)

  # Extra crisp crinkle highlights on front-center & left leaves
  for hx, hy, hcol in [
      (2, 7, fol[6]),
      (3, 8, fol[5]),
      (2, 9, fol[4]),
      (14, 10, fol[5]),
      (17, 10, fol[5]),
      (13, 11, fol[5]),
      (15, 11, fol[1]),
      (15, 12, fol[1]),
      (17, 11, fol[4]),
      (14, 12, fol[4]),
      (28, 8, fol[4]),
      (29, 8, fol[3]),
  ]:
    if (hx, hy) in all_leaf_pixels and not is_boundary(
        all_leaf_pixels, hx, hy, 32, 16
    ):
      put(img, hx, hy, hcol)

  # Three broad 5-petal yellow primrose flowers with clearly notched petals (11x8 each)
  flower_top = [
      "....O.O....",
      ".OOO5O5OOO.",
      "O552554244O",
      ".O54crc43O.",
      "O5424c4233O",
      ".O4432333O.",
      ".O4O3O3O3O.",
      "..O.O.O.O..",
  ]
  flower_left = [
      "....O.O....",
      ".OOO5O5OOO.",
      "O552544244O",
      ".O55crc43O.",
      "O5424c4233O",
      ".O4442333O.",
      ".O4O4O3O3O.",
      "..O.O.O.O..",
  ]
  flower_right = [
      "....O.O....",
      ".OOO5O4OOO.",
      "O542443233O",
      ".O44crc33O.",
      "O4424c3232O",
      ".O4332332O.",
      ".O3O3O3O2O.",
      "..O.O.O.O..",
  ]

  fmap = {
      "O": yel[0],
      "2": yel[2],
      "3": yel[3],
      "4": yel[4],
      "5": yel[5],
      "c": org[4],
      "r": org[2],
  }

  flowers = [
      (10, 1, flower_top),
      (3, 5, flower_left),
      (18, 5, flower_right),
  ]

  # Subtle foliage nestling shadow on leaves right/below each flower
  for fx, fy, grid in flowers:
    for dy, row in enumerate(grid):
      for dx, ch in enumerate(row):
        if ch != ".":
          sx, sy = fx + dx + 1, fy + dy + 1
          if (sx, sy) in all_leaf_pixels and not is_boundary(
              all_leaf_pixels, sx, sy, 32, 16
          ):
            put(img, sx, sy, fol[1])
    stamp_grid(img, fx, fy, grid, fmap)

  return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-young-baobab (32x48)
# ---------------------------------------------------------------------------
def draw_canopy_crown(img, puffs, light_x_shift=0.0):
  w, h = img.size
  fol = C["foliage"]
  mask = set()
  for cx, cy, rx, ry in puffs:
    for y in range(h):
      for x in range(w):
        nx = ((x + 0.5) - cx) / rx
        ny = ((y + 0.5) - cy) / ry
        if nx * nx + ny * ny <= 1.0:
          mask.add((x, y))

  if not mask:
    return

  ys = [p[1] for p in mask]
  xs = [p[0] for p in mask]
  min_y, max_y = min(ys), max(ys)
  min_x, max_x = min(xs), max(xs)
  h_span = max(1.0, float(max_y - min_y))
  w_span = max(1.0, float(max_x - min_x))

  for x, y in mask:
    if is_boundary(mask, x, y, w, h):
      put(img, x, y, fol[0])
      continue

    rel_y = (y - min_y) / h_span  # 0..0.42 = 3/4 top plane, 0.42..1 = front face
    rel_x = (x - min_x) / w_span

    # Sub-cluster leaf puff modulation for leafy texture
    clump = 0.55 * math.sin(x * 1.4 + y * 0.9) + 0.35 * math.cos(
        x * 0.8 - y * 1.5
    )

    if rel_y < 0.40:
      # Distinct brightly lit 3/4 top plane
      val = 5.3 - rel_x * 1.35 - rel_y * 1.1 + light_x_shift + 0.45 * clump
    else:
      # Front face showing depth & lower leaf clusters
      val = (
          4.1
          - rel_x * 1.25
          - (rel_y - 0.40) * 3.6
          + light_x_shift
          + 0.55 * clump
      )

    if (x, y + 1) not in mask or is_boundary(mask, x, y + 1, w, h):
      val = min(val, 1.8)

    if val >= 5.15:
      col = fol[6]
    elif val >= 4.2:
      col = fol[5]
    elif val >= 3.2:
      col = fol[4]
    elif val >= 2.25:
      col = fol[3]
    elif val >= 1.45:
      col = fol[2]
    else:
      col = fol[1]
    put(img, x, y, col)

  # Internal dark leaf-pocket accents to break front face into crisp foliage puffs
  cx_mid = int(round((min_x + max_x) * 0.5))
  cy_mid = int(round(min_y + h_span * 0.52))
  for ox, oy, ocol in [
      (-2, 0, fol[2]),
      (-1, 1, fol[2]),
      (1, 0, fol[2]),
      (2, 1, fol[1]),
      (-2, -1, fol[5]),
      (-1, -2, fol[6]),
      (1, -1, fol[4]),
  ]:
    px, py = cx_mid + ox, cy_mid + oy
    if (px, py) in mask and not is_boundary(mask, px, py, w, h):
      put(img, px, py, ocol)


def build_young_baobab():
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  cha = C["cha"]
  brick = C["brick"]
  roof = C["rooftile"]

  # 1. Opaque ground contact shadow under roots
  for y in range(42, 47):
    for x in range(5, 27):
      nx = ((x + 0.5) - 16.0) / 10.2
      ny = ((y + 0.5) - 44.5) / 2.0
      d2 = nx * nx + ny * ny
      if d2 <= 0.55:
        put(img, x, y, C["ink"][0])
      elif d2 <= 1.0:
        put(img, x, y, C["soil"][0])

  # 2. Swollen copper-brown trunk + abrupt narrowing + 3 short branches + roots
  wood_mask = set()

  # Swollen pachycaul bottle trunk narrowing abruptly at y=21..23
  trunk_spans = {
      21: (12, 19),
      22: (10, 21),
      23: (9, 22),
      24: (8, 23),
      25: (8, 23),
      26: (7, 24),
      27: (7, 24),
      28: (7, 24),
      29: (6, 24),
      30: (6, 24),
      31: (6, 25),
      32: (6, 25),
      33: (6, 25),
      34: (6, 24),
      35: (7, 24),
      36: (7, 24),
      37: (7, 24),
      38: (8, 23),
      39: (8, 23),
      40: (8, 23),
      41: (7, 24),
  }
  for y, (xl, xr) in trunk_spans.items():
    for x in range(xl, xr + 1):
      wood_mask.add((x, y))

  # Three short root buttresses at base (y=42..44)
  root_spans = [
      (42, 6, 11),
      (43, 6, 10),  # left root
      (42, 12, 18),
      (43, 12, 18),
      (44, 13, 17),  # front-center 3/4 root
      (42, 19, 25),
      (43, 20, 25),  # right root
  ]
  for y, xl, xr in root_spans:
    for x in range(xl, xr + 1):
      wood_mask.add((x, y))

  # Three short diverging branches above the abrupt narrow neck (y=10..20)
  left_branch = [
      (20, 10, 13),
      (19, 9, 12),
      (18, 7, 10),
      (17, 6, 9),
      (16, 5, 8),
  ]
  center_branch = [
      (20, 14, 17),
      (19, 14, 17),
      (18, 14, 17),
      (17, 14, 17),
      (16, 14, 17),
      (15, 14, 17),
      (14, 14, 17),
      (13, 15, 17),
      (12, 15, 17),
      (11, 15, 17),
      (10, 15, 16),
  ]
  right_branch = [
      (20, 18, 21),
      (19, 19, 22),
      (18, 21, 24),
      (17, 22, 25),
      (16, 23, 26),
  ]
  for branch in (left_branch, center_branch, right_branch):
    for y, xl, xr in branch:
      for x in range(xl, xr + 1):
        wood_mask.add((x, y))

  # Shade copper-brown bark with 3/4 top-shoulder highlight & cylindrical depth
  for x, y in wood_mask:
    if is_boundary(wood_mask, x, y, 32, 48):
      put(img, x, y, cha[0])
      continue

    if y <= 20:
      # Branch shading based on which branch it belongs to
      if x <= 12:
        # Left branch: top-right/left edge lit
        put(img, x, y, cha[5] if (x + y) % 3 == 0 else cha[4])
        if (x + 1, y + 1) not in wood_mask or is_boundary(
            wood_mask, x, y + 1, 32, 48
        ):
          put(img, x, y, cha[2])
      elif x <= 17:
        # Center branch: left lit, right shaded
        if x == 15:
          put(img, x, y, cha[5])
        elif x == 16 and y < 14:
          put(img, x, y, cha[2])
        elif x == 16:
          put(img, x, y, cha[3])
        else:
          put(img, x, y, cha[4])
      else:
        # Right branch: top-left lit, bottom-right dark
        if is_boundary(wood_mask, x, y - 1, 32, 48):
          put(img, x, y, cha[4])
        else:
          put(img, x, y, cha[2])
      continue

    # Trunk & root cylindrical + 3/4 top-shoulder shading
    xl, xr = trunk_spans.get(y, (7, 24))
    u = (x - xl) / max(1.0, float(xr - xl))  # 0.0 left -> 1.0 right

    # 3/4 rounded shoulder top plane at y=22..27 catches extra top-left light
    shoulder_boost = max(0.0, (27.5 - y) * 0.18) * (1.1 - u)
    lower_belly_shade = max(0.0, (y - 36.0) * 0.16)

    # Reflected bounce on far-left pixel, peak specular at u ~ 0.24
    cyl = math.exp(-(((u - 0.24) / 0.30) ** 2)) * 3.1 + (1.0 - u) * 1.4
    val = 1.3 + cyl + shoulder_boost - lower_belly_shade

    # Subtle horizontal baobab bark folds
    if y in (28, 33, 37) and 0.15 < u < 0.85:
      val -= 0.55
    elif y in (29, 34, 38) and 0.15 < u < 0.72:
      val += 0.35

    if val >= 4.75:
      col = cha[6]
    elif val >= 3.95:
      col = cha[5]
    elif val >= 3.15:
      # Warm copper-reddish bark variation in midtone transition
      col = (
          brick[4]
          if (x + y) % 4 == 0
          else (roof[3] if (x * 3 + y) % 7 == 0 else cha[4])
      )
    elif val >= 2.35:
      col = cha[3]
    elif val >= 1.65:
      col = cha[2]
    else:
      col = cha[1]
    put(img, x, y, col)

  # Bark creases at abrupt branch fork (y=20..22) and between root buttresses (y=40..43)
  for cx, cy, ccol in [
      (13, 20, cha[0]),
      (13, 21, cha[2]),
      (18, 20, cha[0]),
      (18, 21, cha[1]),
      (14, 21, cha[3]),
      (17, 21, cha[2]),
      (11, 41, cha[2]),
      (11, 42, cha[0]),
      (19, 40, cha[2]),
      (19, 41, cha[1]),
      (19, 42, cha[0]),
  ]:
    if (cx, cy) in wood_mask:
      put(img, cx, cy, ccol)

  # 3. Three completely separate green crowns in 3/4 top-down perspective
  top_crown_puffs = [
      (15.5, 5.4, 4.6, 4.3),
      (12.2, 5.2, 3.2, 3.0),
      (18.8, 5.5, 3.2, 3.0),
      (15.5, 8.0, 3.4, 2.7),
  ]
  left_crown_puffs = [
      (4.2, 13.8, 3.2, 3.1),
      (6.3, 12.9, 3.1, 2.9),
      (8.4, 14.2, 2.6, 2.7),
  ]
  right_crown_puffs = [
      (26.8, 13.8, 3.2, 3.1),
      (24.7, 12.9, 3.1, 2.9),
      (22.6, 14.2, 2.6, 2.7),
  ]

  draw_canopy_crown(img, top_crown_puffs, light_x_shift=0.15)
  draw_canopy_crown(img, left_crown_puffs, light_x_shift=0.25)
  draw_canopy_crown(img, right_crown_puffs, light_x_shift=-0.20)

  return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-split-coconut-sprout (32x32)
# ---------------------------------------------------------------------------
def draw_pleated_leaf(img, p0, p1, p2, max_half_w, is_right=False):
  w, h = img.size
  fol = C["foliage"]
  mask = {}

  for y in range(h):
    for x in range(w):
      t, v, _ = closest_on_bezier(x + 0.5, y + 0.5, p0, p1, p2, steps=80)
      if 0.0 <= t <= 1.0:
        # Broad pleated lanceolate coconut-seedling leaf profile
        if t < 0.15:
          prof = 0.28 + 0.72 * (t / 0.15) ** 0.75
        else:
          prof = math.sin(((1.0 - t) / 0.85) * (math.pi * 0.5)) ** 0.72
        # Slight accordion zigzag edge along outer pleats
        pleat_edge = 0.22 * math.cos(v * math.pi) * (0.3 + 0.7 * prof)
        loc_w = max_half_w * prof + pleat_edge
        if t > 0.94:
          loc_w = min(loc_w, 0.75)
        if abs(v) <= loc_w:
          mask[(x, y)] = (t, v, loc_w)

  for (x, y), (t, v, loc_w) in mask.items():
    if is_boundary(mask, x, y, w, h):
      put(img, x, y, fol[0])
      continue

    # Longitudinal accordion pleats: alternating even ridges and odd valleys
    rib = int(round(v * 1.15))
    is_ridge = rib % 2 == 0

    # Top-left directional light across arching blade
    light = (1.0 - t * 0.35) if not is_right else (0.85 - t * 0.45)
    if v > 0:
      light -= 0.18 * v

    if is_ridge:
      if light >= 0.72 and rib <= 0:
        col = fol[6]
      elif light >= 0.42:
        col = fol[5]
      else:
        col = fol[4]
    else:
      # Crisp dark accordion valley crease
      if light >= 0.68 and rib < 0:
        col = fol[3]
      elif v > 1.3 or (is_right and t > 0.65):
        col = fol[1]
      else:
        col = fol[2]

    # Underside thickness shading along lower margin
    if (x, y + 1) not in mask or is_boundary(mask, x, y + 1, w, h):
      if v > 0.5:
        col = fol[1] if is_right else fol[2]

    put(img, x, y, col)

  return set(mask.keys())


def build_split_coconut_sprout():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  wood = C["wood"]
  cedar = C["cedar"]
  straw = C["straw"]
  fol = C["foliage"]
  moss = C["moss"]

  # 1. Opaque ground contact shadow under coconut
  for y in range(26, 31):
    for x in range(4, 28):
      nx = ((x + 0.5) - 15.8) / 11.2
      ny = ((y + 0.5) - 28.5) / 2.0
      d2 = nx * nx + ny * ny
      if d2 <= 0.55:
        put(img, x, y, C["ink"][0])
      elif d2 <= 1.0:
        put(img, x, y, C["soil"][0])

  # 2. Fibrous brown coconut lying horizontally on its side (x=3..26, y=16..28)
  coco_mask = set()
  for y in range(15, 29):
    for x in range(3, 27):
      u = (x - 3.0) / 23.0  # 0.0 left pointed end -> 1.0 right split upper end
      # Slightly asymmetric 3-ridged coconut husk profile
      cy = 22.3 - 0.6 * math.sin(u * math.pi) - 0.5 * u
      if u < 0.25:
        ry = 1.3 + 4.7 * ((u / 0.25) ** 0.72)
      elif u <= 0.80:
        ry = 6.0 + 0.3 * math.sin((u - 0.25) / 0.55 * math.pi)
      else:
        ry = 6.0 * (1.0 - ((u - 0.80) / 0.22) ** 1.55)
        ry = max(1.2, ry)

      # Upper-right split V-indent at the husk end
      if x >= 22 and y <= 19:
        if (x - 21) + (19 - y) >= 4:
          continue

      if abs((y + 0.5) - cy) <= ry:
        coco_mask.add((x, y))

  # Raise back split husk flap slightly behind shoot (x=16..23, y=15..17)
  for fx, fy in [
      (17, 15),
      (18, 15),
      (19, 15),
      (20, 15),
      (21, 15),
      (16, 16),
      (17, 16),
      (18, 16),
      (19, 16),
      (20, 16),
      (21, 16),
      (22, 16),
  ]:
    coco_mask.add((fx, fy))

  for x, y in coco_mask:
    if is_boundary(coco_mask, x, y, 32, 32):
      put(img, x, y, wood[0])
      continue

    # 3/4 top plane (y <= 21) with longitudinal husk ridge + front curved belly (y > 21)
    ridge_y = 18.8 + 0.08 * abs(x - 13)
    dist_from_ridge = y - ridge_y

    # Longitudinal fibrous coir striation texture
    fiber = math.sin((y - 0.12 * (x - 13) ** 2 * 0.08) * 2.6 + x * 0.55)

    if y <= 20:
      # Top plane lit from top-left
      val = 5.1 - (x - 5) * 0.07 - abs(dist_from_ridge) * 0.45 + 0.55 * fiber
    else:
      # Front face showing depth & coir fiber strands
      val = 4.2 - (y - 20) * 0.56 - (x - 6) * 0.04 + 0.65 * fiber

    if (x, y + 1) not in coco_mask or is_boundary(coco_mask, x, y + 1, 32, 32):
      val = min(val, 1.3)

    if val >= 5.25:
      col = cedar[5]
    elif val >= 4.45:
      col = wood[6]
    elif val >= 3.65:
      col = wood[5] if (x + y) % 2 == 0 else cedar[3]
    elif val >= 2.80:
      col = wood[4]
    elif val >= 1.95:
      col = wood[3]
    elif val >= 1.25:
      col = wood[2]
    else:
      col = wood[1]
    put(img, x, y, col)

  # Longitudinal coconut husk ridge seam highlight along top-left 3/4 plane
  for rx, ry, rcol in [
      (6, 20, wood[6]),
      (7, 19, cedar[5]),
      (8, 19, cedar[5]),
      (9, 18, cedar[5]),
      (10, 18, wood[6]),
      (11, 18, cedar[5]),
      (12, 18, wood[6]),
      (13, 18, wood[5]),
      (8, 22, wood[5]),
      (9, 22, wood[5]),
      (12, 23, wood[4]),
      (13, 23, wood[4]),
      (10, 24, wood[2]),
      (11, 24, wood[2]),
      (15, 24, wood[2]),
      (16, 24, wood[2]),
  ]:
    if (rx, ry) in coco_mask and not is_boundary(coco_mask, rx, ry, 32, 32):
      put(img, rx, ry, rcol)

  # Dark split cleft & frayed back fibers on upper-right end of coconut (before shoot)
  for sx, sy, scol in [
      (17, 16, cedar[6]),
      (18, 16, straw[4]),
      (20, 16, cedar[5]),
      (21, 16, cedar[6]),
      (15, 18, wood[0]),
      (16, 18, wood[1]),
      (21, 18, wood[1]),
      (22, 18, wood[0]),
      (23, 18, cedar[5]),
      (24, 18, wood[0]),
      (15, 19, wood[0]),
      (21, 19, wood[0]),
      (22, 19, wood[1]),
      (23, 19, cedar[6]),
  ]:
    put(img, sx, sy, scol)

  # 3. Two broad pleated leaves arching left and right from the shoot apex
  draw_pleated_leaf(
      img,
      p0=(16.5, 11.2),
      p1=(9.5, 2.6),
      p2=(1.3, 6.2),
      max_half_w=4.3,
      is_right=False,
  )
  draw_pleated_leaf(
      img,
      p0=(18.6, 11.5),
      p1=(24.4, 3.0),
      p2=(30.2, 8.5),
      max_half_w=3.8,
      is_right=True,
  )

  # 4. Thick green shoot emerging from the split upper end (x=15..20, y=10..19)
  shoot_rows = [
      (10, [fol[0], fol[5], fol[4], fol[0]], 16),
      (11, [fol[0], fol[6], fol[5], fol[3], fol[0]], 15),
      (12, [fol[0], fol[6], fol[5], fol[4], fol[2], fol[0]], 15),
      (13, [fol[0], fol[6], fol[5], fol[4], fol[2], fol[0]], 15),
      (14, [fol[0], fol[5], fol[5], fol[4], fol[2], fol[0]], 15),
      (15, [fol[0], fol[6], fol[5], fol[3], fol[2], fol[0]], 15),
      (16, [fol[0], moss[5], fol[6], fol[4], fol[2], fol[0]], 15),
      (17, [fol[0], moss[5], moss[5], fol[5], moss[3], fol[0]], 15),
      (18, [fol[0], straw[5], moss[5], moss[4], moss[2], fol[0]], 15),
      (19, [wood[0], straw[4], moss[5], moss[4], wood[1], wood[0]], 15),
  ]
  for y, cols, x_start in shoot_rows:
    for dx, col in enumerate(cols):
      put(img, x_start + dx, y, col)

  # Overlapping sheath scale crease on thick shoot + leaf junction V-crease
  put(img, 17, 10, fol[1])
  put(img, 18, 11, fol[2])
  put(img, 16, 15, fol[3])
  put(img, 17, 16, fol[3])
  put(img, 18, 17, fol[2])

  # 5. Front torn fibrous coconut lip overlapping the very base of the emerging shoot
  front_split_pixels = [
      (14, 19, cedar[5]),
      (15, 20, wood[0]),
      (16, 20, cedar[6]),
      (17, 20, straw[4]),
      (18, 20, cedar[5]),
      (19, 20, cedar[6]),
      (20, 20, cedar[4]),
      (21, 20, cedar[5]),
      (22, 20, wood[5]),
      (15, 21, wood[5]),
      (16, 21, wood[4]),
      (17, 21, cedar[4]),
      (18, 21, wood[3]),
      (19, 21, wood[4]),
      (20, 21, wood[2]),
      (21, 21, wood[3]),
      (24, 17, wood[0]),
      (25, 17, cedar[5]),
      (26, 17, wood[0]),
  ]
  for px, py, pcol in front_split_pixels:
    put(img, px, py, pcol)

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

  opaque_count = 0
  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      x = idx % img.width
      y = idx // img.width
      raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
    if a == 255:
      opaque_count += 1
      if (r, g, b) not in ALLOWED_RGBS:
        x = idx % img.width
        y = idx // img.width
        raise ValueError(
            f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
        )

  if opaque_count == 0:
    raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise ValueError("Expected output directory path in sys.argv[1]")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  # Touch ImageDraw to confirm Pillow drawing support without anti-aliasing
  _ = ImageDraw

  sprites = [
      ("fa-cushion-of-primroses", (32, 16), build_cushion_of_primroses()),
      ("fa-young-baobab", (32, 48), build_young_baobab()),
      ("fa-split-coconut-sprout", (32, 32), build_split_coconut_sprout()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()