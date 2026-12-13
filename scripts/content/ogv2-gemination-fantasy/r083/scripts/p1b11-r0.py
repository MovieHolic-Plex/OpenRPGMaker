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


PAL = {
    name: [hex_to_rgb(h) + (255,) for h in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
  shades = PAL[ramp]
  return shades[max(0, min(len(shades) - 1, idx))]


def put(px, w: int, h: int, x: int, y: int, rgba: tuple[int, int, int, int]):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = rgba


def is_outline(mask: list[list[bool]], w: int, h: int, x: int, y: int) -> bool:
  if not mask[y][x]:
    return False
  for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    nx, ny = x + dx, y + dy
    if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
      return True
  return False


def interp_polyline(pts: list[tuple[float, ...]], steps_per_seg: int = 16):
  out = []
  for i in range(len(pts) - 1):
    a, b = pts[i], pts[i + 1]
    for s in range(steps_per_seg):
      t = s / steps_per_seg
      out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(len(a))))
  out.append(pts[-1])
  return out


def draw_white_radish_planter() -> Image.Image:
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  # 1. Soft ground contact shadow under leaning radish belly and curled root tip
  for y in range(25, 31):
    for x in range(4, 30):
      d1 = ((x - 13.8) / 9.0) ** 2 + ((y - 28.0) / 2.1) ** 2
      d2 = ((x - 24.0) / 4.8) ** 2 + ((y - 28.2) / 1.7) ** 2
      d = min(d1, d2)
      if d <= 0.55:
        put(px, w, h, x, y, col("asphalt", 0))
      elif d <= 1.0:
        put(px, w, h, x, y, col("asphalt", 1))

  # 2. Fat leaning white glazed radish body + curled root tip
  spine_ctrl = [
      (12.6, 8.8, 8.6, 3.3),
      (13.0, 12.2, 10.3, 4.0),
      (13.6, 16.2, 10.8, 4.5),
      (14.6, 20.0, 9.5, 4.1),
      (16.4, 23.4, 7.2, 3.6),
      (18.8, 25.4, 4.7, 2.7),
      (21.2, 26.5, 3.0, 2.2),
      (23.8, 26.8, 2.3, 1.9),
      (26.1, 26.0, 1.9, 1.8),
      (27.7, 24.3, 1.65, 1.65),
      (28.2, 22.3, 1.4, 1.4),
      (27.2, 20.5, 1.2, 1.2),
      (25.5, 20.2, 1.0, 1.0),
  ]
  spine = interp_polyline(spine_ctrl, 14)

  def field_val(fx: float, fy: float) -> float:
    best = -999.0
    for cx, cy, rx, ry in spine:
      val = 1.0 - (((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2)
      if val > best:
        best = val
    return best

  body_mask = [
      [field_val(x, y) >= 0.0 for x in range(w)] for y in range(h)
  ]

  for y in range(h):
    for x in range(w):
      if not body_mask[y][x]:
        continue
      if is_outline(body_mask, w, h, x, y):
        put(px, w, h, x, y, col("white", 0))
        continue

      # Compute smooth 3D surface normal from field gradient
      gx = field_val(x - 0.6, y) - field_val(x + 0.6, y)
      gy = field_val(x, y - 0.6) - field_val(x, y + 0.6)
      nx = -gx * 2.2
      ny = -gy * 2.2
      mag_xy = math.hypot(nx, ny)
      if mag_xy > 0.95:
        nx = nx / mag_xy * 0.95
        ny = ny / mag_xy * 0.95
      nz = math.sqrt(max(0.05, 1.0 - nx * nx - ny * ny))

      # Top-left directional light
      light = nx * (-0.62) + ny * (-0.62) + nz * 0.48
      if light > 0.56:
        shade = 5
      elif light > 0.28:
        shade = 4
      elif light > 0.0:
        shade = 3
      elif light > -0.26:
        shade = 2
      else:
        shade = 1

      # Subtle bounce light on lower-right curve just inside outline
      if shade == 1 and field_val(x, y) < 0.16 and y < 26 and x < 24:
        shade = 2

      # Subtle green radish-shoulder ceramic glaze transition right below rim
      neck_y = 12.2 + 0.13 * (x - 12.8)
      if y <= neck_y:
        if shade >= 4:
          put(px, w, h, x, y, col("midori", 7))
        elif shade == 3:
          put(px, w, h, x, y, col("midori", 6))
        else:
          put(px, w, h, x, y, col("midori", 5))
      else:
        put(px, w, h, x, y, col("white", shade))

  # Crisp glazed ceramic specular highlights & radish root dimples
  glaze_highlights = [
      (6, 14),
      (6, 15),
      (6, 16),
      (6, 17),
      (7, 13),
      (7, 14),
      (7, 15),
      (8, 12),
      (8, 13),
      (7, 19),
      (27, 22),
      (27, 23),
      (23, 26),
      (26, 20),
  ]
  for hx, hy in glaze_highlights:
    if (
        0 <= hx < w
        and 0 <= hy < h
        and body_mask[hy][hx]
        and not is_outline(body_mask, w, h, hx, hy)
    ):
      put(px, w, h, hx, hy, col("white", 6))

  # Sculpted radish dimple grooves + overlap crease where root curls
  dimples = [
      (9, 20, col("white", 2)),
      (10, 20, col("white", 2)),
      (9, 21, col("white", 5)),
      (15, 17, col("white", 2)),
      (16, 17, col("white", 2)),
      (17, 17, col("white", 1)),
      (15, 18, col("white", 5)),
      (13, 23, col("white", 1)),
      (14, 23, col("white", 2)),
      (21, 24, col("white", 1)),
      (22, 24, col("white", 0)),
      (22, 25, col("white", 1)),
  ]
  for dx, dy, rgba in dimples:
    if 0 <= dx < w and 0 <= dy < h and body_mask[dy][dx]:
      put(px, w, h, dx, dy, rgba)

  # 3. Open sculpted green glazed rim (tilted slightly to match leaning radish)
  rim_mask = [[False] * w for _ in range(h)]
  for y in range(2, 15):
    for x in range(2, 25):
      dx = x - 12.7
      yt = 7.3 + 0.13 * dx
      dy = y - yt
      ang = math.atan2(dy * 2.1, dx)
      scallop = 0.42 * math.cos(5.0 * ang + 0.4)
      rx_o = 9.5 + scallop
      ry_o = 4.2 + 0.2 * math.cos(5.0 * ang + 0.4)
      d_top = (dx / rx_o) ** 2 + (dy / ry_o) ** 2
      # Extra collar depth on front face of rim
      dy_c = dy - 1.3 if dy > 0 else dy
      d_col = (dx / (rx_o - 0.15)) ** 2 + (dy_c / ry_o) ** 2
      if d_top <= 1.0 or (dy > 0 and d_col <= 1.0):
        rim_mask[y][x] = True

  soil_mask = [[False] * w for _ in range(h)]
  for y in range(3, 12):
    for x in range(5, 21):
      dx = x - 12.7
      yt = 7.1 + 0.13 * dx
      dy = y - yt
      if (dx / 6.7) ** 2 + (dy / 2.65) ** 2 <= 1.0:
        soil_mask[y][x] = True

  for y in range(h):
    for x in range(w):
      if not rim_mask[y][x] or soil_mask[y][x]:
        continue
      # Outline outer perimeter and inner rim boundary against soil
      touch_soil = any(
          0 <= x + ox < w and 0 <= y + oy < h and soil_mask[y + oy][x + ox]
          for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
      )
      if is_outline(rim_mask, w, h, x, y) or touch_soil:
        put(px, w, h, x, y, col("foliage", 0))
        continue

      dx = x - 12.7
      yt = 7.3 + 0.13 * dx
      dy = y - yt
      # Top-left bright glazed green rim, bottom-right shaded collar
      l_rim = (-dx / 9.5) * 0.55 + (-dy / 4.5) * 0.65
      if dy > 2.2:
        l_rim -= 0.35
      if l_rim > 0.38:
        put(px, w, h, x, y, col("foliage", 6))
      elif l_rim > 0.12:
        put(px, w, h, x, y, col("foliage", 5))
      elif l_rim > -0.15:
        put(px, w, h, x, y, col("foliage", 4))
      elif l_rim > -0.40:
        put(px, w, h, x, y, col("foliage", 3))
      else:
        put(px, w, h, x, y, col("foliage", 2))

  # 4. Dark potting soil visible inside the open green rim
  rng = random.Random(101)
  for y in range(h):
    for x in range(w):
      if not soil_mask[y][x]:
        continue
      dx = x - 12.7
      yt = 7.1 + 0.13 * dx
      dy = y - yt
      # Inner green rim wall visible at top-back of opening
      if dy < -1.55:
        put(px, w, h, x, y, col("foliage", 1))
        continue
      # Deep inner rim shadow on top-left of soil, textured clods toward center-right
      dist_wall = (dx / 6.7) ** 2 + (dy / 2.65) ** 2
      n_val = rng.random()
      if dy < -0.7 or dx < -3.8 or dist_wall > 0.82:
        shade = 0 if n_val < 0.7 else 1
      elif n_val < 0.32:
        shade = 1
      elif n_val < 0.72:
        shade = 2
      elif n_val < 0.93:
        shade = 3
      else:
        shade = 4
      put(px, w, h, x, y, col("soil", shade))

  return img


def draw_potted_crown_strawberry() -> Image.Image:
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  rng = random.Random(202)

  # 1. Soft ground contact shadow
  for y in range(26, 31):
    for x in range(6, 26):
      d = ((x - 15.5) / 9.2) ** 2 + ((y - 28.6) / 1.8) ** 2
      if d <= 0.55:
        put(px, w, h, x, y, col("asphalt", 0))
      elif d <= 1.0:
        put(px, w, h, x, y, col("asphalt", 1))

  # 2. Back/side crown points & inner potting soil cavity
  for side_x, peak_x in ((4, 4), (27, 27)):
    for y in range(11, 18):
      half = (y - 10) // 2
      for x in range(peak_x - half, peak_x + half + 1):
        if 3 <= x <= 28:
          is_edge = (
              y == 11
              or x == peak_x - half
              or x == peak_x + half
              or x in (3, 28)
          )
          put(
              px,
              w,
              h,
              x,
              y,
              col("yellow", 0 if is_edge else (3 if side_x < 16 else 1)),
          )

  # Dark potting soil filling upper interior behind front crown gaps
  for y in range(12, 22):
    for x in range(6, 26):
      d = ((x - 15.5) / 9.5) ** 2 + ((y - 16.5) / 4.2) ** 2
      if d <= 1.0:
        r_s = rng.random()
        s_idx = 0 if (y < 15 or r_s < 0.45) else (1 if r_s < 0.8 else 2)
        put(px, w, h, x, y, col("soil", s_idx))

  # 3. Spreading strawberry plant foliage rosette (3/4 top-down canopy)
  def draw_leaflet(
      cx: float,
      cy: float,
      rx: float,
      ry: float,
      angle_deg: float,
      bright_bias: int,
  ):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    lmask = [[False] * w for _ in range(h)]
    for y in range(1, 21):
      for x in range(1, 31):
        dx = x - cx
        dy = y - cy
        ux = (dx * ca + dy * sa) / rx
        uy = (-dx * sa + dy * ca) / ry
        r = math.hypot(ux, uy)
        ang = math.atan2(uy, ux)
        serr = 1.0 + 0.11 * math.cos(7.0 * ang)
        if r <= serr:
          lmask[y][x] = True

    for y in range(1, 21):
      for x in range(1, 31):
        if not lmask[y][x]:
          continue
        if is_outline(lmask, w, h, x, y):
          put(px, w, h, x, y, col("foliage", 0))
          continue
        dx = x - cx
        dy = y - cy
        uy = -dx * sa + dy * ca
        # Top-left illumination + leaf midrib highlight
        lit = (-dx / rx) * 0.45 + (-dy / ry) * 0.55 + bright_bias * 0.18
        on_vein = abs(uy) < 0.45 and abs(dx * ca + dy * sa) < rx * 0.65
        if on_vein and lit > -0.1:
          idx = 6 if bright_bias >= 1 else 5
        elif lit > 0.35:
          idx = 5 + (1 if bright_bias > 0 and y < 7 else 0)
        elif lit > 0.05:
          idx = 4
        elif lit > -0.25:
          idx = 3
        else:
          idx = 2 if bright_bias >= 0 else 1
        put(px, w, h, x, y, col("foliage", idx))

  leaflets = [
      (15.5, 5.5, 4.6, 3.2, -90, 1),
      (10.0, 6.2, 4.8, 3.1, -145, 1),
      (21.0, 6.2, 4.8, 3.1, -35, 0),
      (5.8, 9.2, 4.4, 2.8, 175, 1),
      (25.2, 9.2, 4.4, 2.8, 5, -1),
      (12.2, 8.8, 4.5, 3.0, -115, 1),
      (18.8, 8.8, 4.5, 3.0, -65, 0),
      (10.5, 13.0, 4.2, 2.9, 130, 0),
      (20.5, 13.0, 4.2, 2.9, 50, -1),
      (15.5, 10.2, 3.8, 2.7, 90, 1),
  ]
  for lf in leaflets:
    draw_leaflet(*lf)

  # Two tiny white strawberry blossoms on the top canopy
  for bx, by in ((11, 6), (20, 7)):
    put(px, w, h, bx, by, col("yellow", 4))
    put(px, w, h, bx - 1, by, col("white", 6))
    put(px, w, h, bx, by - 1, col("white", 6))
    put(px, w, h, bx + 1, by, col("white", 4))
    put(px, w, h, bx, by + 1, col("white", 4))

  # 4. Yellow crown-shaped pot front face with 3 front points & 2 wide U-gaps
  # Explicit top contour y_top[x] defining Left Point (x=6), Wide Gap 1 (x=8..13),
  # Center Point (x=15..16), Wide Gap 2 (x=18..23), Right Point (x=25)
  y_top_map = {
      5: 15,
      6: 13,
      7: 15,
      8: 18,
      9: 20,
      10: 21,
      11: 21,
      12: 20,
      13: 18,
      14: 16,
      15: 13,
      16: 13,
      17: 16,
      18: 18,
      19: 20,
      20: 21,
      21: 21,
      22: 20,
      23: 18,
      24: 15,
      25: 13,
      26: 15,
  }

  pot_mask = [[False] * w for _ in range(h)]
  for y in range(12, 30):
    # Tapering pot walls from top (y=13) down to elliptical base (y=27..28)
    t_wall = max(0.0, min(1.0, (27.0 - y) / 14.0))
    half_w = 7.8 + 3.0 * t_wall
    for x in range(4, 28):
      if abs(x - 15.5) > half_w:
        continue
      y_bot = 27.0 + 1.7 * math.sqrt(
          max(0.0, 1.0 - ((x - 15.5) / 8.2) ** 2)
      )
      yt = y_top_map.get(x, 16)
      if yt <= y <= int(round(y_bot)):
        pot_mask[y][x] = True

  for y in range(h):
    for x in range(w):
      if not pot_mask[y][x]:
        continue
      if is_outline(pot_mask, w, h, x, y):
        put(px, w, h, x, y, col("yellow", 0))
        continue

      # Cylindrical 3/4 golden-yellow pot shading + beveled central crown point
      nx = (x - 15.5) / 10.5
      if nx < -0.52:
        shade = 4
      elif nx < -0.15:
        shade = 5 if y < 25 else 4
      elif nx < 0.0:
        shade = 4
      elif nx < 0.35:
        shade = 3
      elif nx < 0.68:
        shade = 2
      else:
        shade = 1

      # Crisp beveled highlight on left facet of center spire and left point
      if x == 15 and y <= 23:
        shade = 5
      elif x == 16 and y <= 23:
        shade = 3
      elif x == 6 and y <= 20:
        shade = 5
      elif x == 25 and y <= 16:
        shade = 3

      # Royal base molding groove & lower rim band
      y_bot_i = int(
          round(
              27.0
              + 1.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.2) ** 2))
          )
      )
      if y == y_bot_i - 2:
        shade = max(1, shade - 2)
      elif y == y_bot_i - 1:
        shade = min(5, shade + 1) if nx < 0.25 else shade

      put(px, w, h, x, y, col("yellow", shade))

  # 5. Two plump red berries dipping forward through the two wide crown gaps
  def draw_dipping_berry(cx: float, top_y: int):
    # Cast shadow onto yellow pot right below the dipping berry
    for sy in range(top_y + 6, top_y + 9):
      for sx in range(int(cx - 2.5), int(cx + 3.5)):
        if (
            0 <= sx < w
            and 0 <= sy < h
            and pot_mask[sy][sx]
            and not is_outline(pot_mask, w, h, sx, sy)
        ):
          if ((sx - (cx + 0.4)) / 2.6) ** 2 + ((sy - (top_y + 7.0)) / 1.5) ** 2 <= 1.0:
            put(px, w, h, sx, sy, col("yellow", 1))

    # Berry mask: heart/conical plump shape (6px wide at shoulders, tapering to 2px rounded tip)
    bmask = [[False] * w for _ in range(h)]
    row_half_widths = [2.2, 2.9, 3.0, 2.9, 2.5, 2.0, 1.4, 0.8]
    for dy, hw in enumerate(row_half_widths):
      y = top_y + dy
      for x in range(int(cx - 4), int(cx + 5)):
        if abs(x - cx) <= hw:
          bmask[y][x] = True

    for dy in range(len(row_half_widths)):
      y = top_y + dy
      for x in range(int(cx - 4), int(cx + 5)):
        if not bmask[y][x]:
          continue
        if is_outline(bmask, w, h, x, y):
          put(px, w, h, x, y, col("red", 0))
          continue
        dx = x - cx
        lit = (-dx / 2.6) * 0.55 + (-(dy - 3.0) / 4.0) * 0.45
        if lit > 0.35:
          r_idx = 5
        elif lit > 0.08:
          r_idx = 4
        elif lit > -0.22:
          r_idx = 3
        else:
          r_idx = 2 if dy < 6 else 1
        put(px, w, h, x, y, col("red", r_idx))

    # Tiny achene seed specks on the berry
    ix = int(cx - 0.5)
    put(px, w, h, ix, top_y + 3, col("yellow", 4))
    put(px, w, h, ix + 1, top_y + 5, col("cream", 4))
    put(px, w, h, ix + 2, top_y + 2, col("yellow", 3))

    # Arching green stem & 3-pointed leafy calyx cap connecting berry to plant
    sx0 = int(cx)
    put(px, w, h, sx0, top_y - 3, col("foliage", 3))
    put(px, w, h, sx0, top_y - 2, col("foliage", 4))
    calyx_pts = [
        (sx0 - 2, top_y, col("foliage", 0)),
        (sx0 - 1, top_y - 1, col("foliage", 0)),
        (sx0, top_y - 1, col("foliage", 5)),
        (sx0 + 1, top_y - 1, col("foliage", 4)),
        (sx0 + 2, top_y, col("foliage", 0)),
        (sx0 - 1, top_y, col("foliage", 5)),
        (sx0, top_y, col("foliage", 4)),
        (sx0 + 1, top_y, col("foliage", 3)),
        (sx0, top_y + 1, col("foliage", 2)),
    ]
    for qx, qy, qc in calyx_pts:
      put(px, w, h, qx, qy, qc)

  # Left gap center x=10.5, Right gap center x=20.5; berries dip across y=17..24
  draw_dipping_berry(10.5, 17)
  draw_dipping_berry(20.5, 17)

  return img


def draw_sunflower_seed_bin() -> Image.Image:
  w, h = 32, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  rng = random.Random(303)

  # 1. Soft ground contact shadow under wooden tub base & jutting pouring lip
  for y in range(12, 16):
    for x in range(4, 28):
      d_tub = ((x - 15.5) / 11.2) ** 2 + ((y - 13.8) / 1.7) ** 2
      d_lip = ((x - 15.5) / 4.4) ** 2 + ((y - 14.5) / 1.2) ** 2
      d = min(d_tub, d_lip)
      if d <= 0.58:
        put(px, w, h, x, y, col("asphalt", 0))
      elif d <= 1.0:
        put(px, w, h, x, y, col("asphalt", 1))

  # 2. Shallow wooden bin tub base (visible beneath the front/side yellow petals)
  tub_mask = [[False] * w for _ in range(h)]
  for y in range(7, 15):
    for x in range(5, 27):
      d_up = ((x - 15.5) / 10.6) ** 2 + ((y - 7.4) / 4.8) ** 2
      d_lo = ((x - 15.5) / 9.8) ** 2 + ((y - 9.4) / 4.8) ** 2
      if d_up <= 1.0 or (y >= 8 and d_lo <= 1.0):
        tub_mask[y][x] = True

  for y in range(h):
    for x in range(w):
      if not tub_mask[y][x]:
        continue
      if is_outline(tub_mask, w, h, x, y):
        put(px, w, h, x, y, col("wood", 0))
        continue
      nx = (x - 15.5) / 10.2
      # Vertical wooden stave shading with subtle plank seams
      if x in (9, 13, 18, 22):
        shade = 1 if nx > 0 else 2
      elif nx < -0.45:
        shade = 5
      elif nx < 0.0:
        shade = 4
      elif nx < 0.45:
        shade = 3
      else:
        shade = 2
      put(px, w, h, x, y, col("wood", shade))

  # 3. Seven elevated broad yellow petal boards (all sectors except k=2 front lip)
  cx_bin, cy_bin, fy_scale = 15.5, 6.6, 2.02
  petal_owner = [[-1] * w for _ in range(h)]

  for y in range(0, 14):
    for x in range(1, 31):
      dx = x - cx_bin
      dy = (y - cy_bin) * fy_scale
      r = math.hypot(dx, dy)
      if r < 7.8:
        continue
      ang = math.degrees(math.atan2(dy, dx))
      # Sector index k in 0..7 centered at k * 45 deg
      k = int(round(ang / 45.0)) % 8
      if k == 2:
        # Reserved for the stepped-down low pouring lip
        continue
      ang_k = k * 45.0
      if ang_k > 180.0:
        ang_k -= 360.0
      d_ang = abs(((ang - ang_k + 180.0) % 360.0) - 180.0)
      if d_ang > 22.5:
        continue

      # Slightly tighter reach at 12:00 so top outline sits cleanly on y=0
      max_r = 13.5 if k == 6 else (14.4 if k in (1, 3, 5, 7) else 14.8)
      r_out = max_r - 4.3 * ((d_ang / 22.5) ** 1.75)
      if r <= r_out:
        petal_owner[y][x] = k

  # 1px front/bottom board thickness under side & front-angled petals (k in 0,1,3,4)
  for y in range(1, 14):
    for x in range(1, 31):
      if petal_owner[y][x] == -1 and petal_owner[y - 1][x] in (0, 1, 3, 4):
        k_up = petal_owner[y - 1][x]
        is_side_end = (
            x == 1
            or x == 30
            or petal_owner[y - 1][x - 1] != k_up
            or petal_owner[y - 1][x + 1] != k_up
        )
        put(px, w, h, x, y, col("yellow", 0 if is_side_end else 1))

  for y in range(0, 14):
    for x in range(1, 31):
      k = petal_owner[y][x]
      if k == -1:
        continue
      # Outline outer board edges and seams between adjacent petals
      edge = False
      for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx_i, ny_i = x + ox, y + oy
        if nx_i < 0 or nx_i >= w or ny_i < 0 or ny_i >= h:
          edge = True
          break
        if petal_owner[ny_i][nx_i] != k:
          edge = True
          break
      if edge:
        put(px, w, h, x, y, col("yellow", 0))
        continue

      # Directional top-left lighting + subtle wood-board grain per petal
      dx = x - cx_bin
      dy = y - cy_bin
      lit = (-dx / 14.5) * 0.55 + (-dy / 7.0) * 0.55
      grain = ((x + y) % 3 == 0) * 0.08
      score = lit + grain
      if score > 0.35:
        y_idx = 5
      elif score > 0.08:
        y_idx = 4
      elif score > -0.22:
        y_idx = 3
      else:
        y_idx = 2
      put(px, w, h, x, y, col("yellow", y_idx))

  # 4. Wooden inner rim collar framing the oval seed basin
  rim_mask = [[False] * w for _ in range(h)]
  for y in range(2, 12):
    for x in range(6, 26):
      d = ((x - 15.5) / 8.5) ** 2 + ((y - 6.6) / 4.2) ** 2
      if d <= 1.0:
        rim_mask[y][x] = True

  for y in range(2, 12):
    for x in range(6, 26):
      if not rim_mask[y][x]:
        continue
      if is_outline(rim_mask, w, h, x, y):
        put(px, w, h, x, y, col("wood", 0))
      else:
        lit_w = (-(x - 15.5) / 8.5) * 0.5 + (-(y - 6.6) / 4.2) * 0.5
        w_idx = 5 if lit_w > 0.25 else (4 if lit_w > -0.05 else (3 if lit_w > -0.3 else 2))
        put(px, w, h, x, y, col("wood", w_idx))

  # 5. Dark oval heap of sunflower seeds mounded inside the wooden rim
  seed_mask = [[False] * w for _ in range(h)]
  for y in range(3, 11):
    for x in range(8, 24):
      d_base = ((x - 15.5) / 7.3) ** 2 + ((y - 6.6) / 3.4) ** 2
      d_heap = ((x - 15.3) / 6.1) ** 2 + ((y - 5.8) / 2.8) ** 2
      if d_base <= 1.0 or d_heap <= 1.0:
        seed_mask[y][x] = True

  for y in range(3, 11):
    for x in range(8, 24):
      if not seed_mask[y][x]:
        continue
      if is_outline(seed_mask, w, h, x, y):
        put(px, w, h, x, y, col("darkwood", 0))
        continue
      # 3D mound shading + individual dark/striped sunflower seed texture
      lit_s = (-(x - 15.2) / 7.0) * 0.55 + (-(y - 5.8) / 3.2) * 0.55
      rv = rng.random()
      if lit_s > 0.22:
        if rv < 0.22:
          rgba = col("stone", 4)
        elif rv < 0.55:
          rgba = col("asphalt", 4)
        else:
          rgba = col("darkwood", 3)
      elif lit_s > -0.12:
        if rv < 0.25:
          rgba = col("soil", 2)
        elif rv < 0.62:
          rgba = col("asphalt", 2)
        else:
          rgba = col("darkwood", 2)
      else:
        if rv < 0.35:
          rgba = col("asphalt", 1)
        elif rv < 0.72:
          rgba = col("darkwood", 1)
        else:
          rgba = col("darkwood", 0)
      put(px, w, h, x, y, rgba)

  # 6. Stepped-down 8th low front petal forming a concave pouring lip (x=12..19, y=9..14)
  # Vertical dark step-down walls at x=12 and x=19 separating low lip from higher adjacent petals
  for y in range(10, 14):
    put(px, w, h, 12, y, col("yellow", 0))
    put(px, w, h, 19, y, col("yellow", 0))
    # Raised side rails of the pouring lip trough (x=13 lit left rail, x=18 shaded right rail)
    put(px, w, h, 13, y, col("yellow", 5 if y <= 11 else 4))
    put(px, w, h, 18, y, col("yellow", 3 if y <= 11 else 2))

  # Bottom rounded front edge outline & thickness of the low pouring lip
  for x in range(13, 19):
    put(px, w, h, x, 14, col("yellow", 0))

  # Recessed center pouring channel (x=14..17, y=9..13) with seeds spilling into its throat
  throat_seeds = [
      (14, 9, col("darkwood", 1)),
      (15, 9, col("asphalt", 3)),
      (16, 9, col("darkwood", 2)),
      (17, 9, col("darkwood", 0)),
      (13, 9, col("wood", 2)),
      (18, 9, col("wood", 1)),
      (14, 10, col("darkwood", 0)),
      (15, 10, col("stone", 3)),
      (16, 10, col("darkwood", 1)),
      (17, 10, col("soil", 1)),
  ]
  for sx, sy, sc in throat_seeds:
    put(px, w, h, sx, sy, sc)

  # Concave yellow spout floor sloping down from seeds (y=11..13, x=14..17)
  put(px, w, h, 14, 11, col("yellow", 2))
  put(px, w, h, 15, 11, col("darkwood", 0))  # Stray seed poised on lip
  put(px, w, h, 16, 11, col("yellow", 2))
  put(px, w, h, 17, 11, col("yellow", 1))

  put(px, w, h, 14, 12, col("yellow", 3))
  put(px, w, h, 15, 12, col("yellow", 3))
  put(px, w, h, 16, 12, col("yellow", 2))
  put(px, w, h, 17, 12, col("yellow", 2))

  # Front lip tip catchlight & thickness at y=13
  put(px, w, h, 14, 13, col("yellow", 4))
  put(px, w, h, 15, 13, col("yellow", 4))
  put(px, w, h, 16, 13, col("yellow", 3))
  put(px, w, h, 17, 13, col("yellow", 2))

  return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: invalid alpha {a} at ({x}, {y}); must be 0 or 255"
        )
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x},"
            f" {y})"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_directory>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-white-radish-planter", (32, 32), draw_white_radish_planter()),
      ("fa-potted-crown-strawberry", (32, 32), draw_potted_crown_strawberry()),
      ("fa-sunflower-seed-bin", (32, 16), draw_sunflower_seed_bin()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()