import math
import os
import pathlib
import random
import sys
from PIL import Image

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
    "straw": [
        "#3c3020",
        "#5f5230",
        "#857644",
        "#aa9c5c",
        "#cabe7c",
        "#e4dca4",
    ],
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


def hex_to_rgb(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE.items()
}
ALLOWED_RGBS = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def C(ramp, idx):
  return RAMP_RGBA[ramp][idx]


def set_px(img, x, y, rgba):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), rgba)


def is_border4(mask, x, y):
  return (
      (x - 1, y) not in mask
      or (x + 1, y) not in mask
      or (x, y - 1) not in mask
      or (x, y + 1) not in mask
  )


def point_in_poly(px, py, poly):
  inside = False
  n = len(poly)
  j = n - 1
  for i in range(n):
    xi, yi = poly[i]
    xj, yj = poly[j]
    if (yi > py) != (yj > py):
      x_int = (xj - xi) * (py - yi) / (yj - yi) + xi
      if px < x_int:
        inside = not inside
    j = i
  return inside


def draw_moonbeam_mousetrap():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # 1. Soft opaque contact shadow on the ground plane
  shadow_mask = set()
  for y in range(20, 31):
    for x in range(2, 30):
      px, py = x + 0.5, y + 0.5
      d1 = ((px - 12.2) / 10.2) ** 2 + ((py - 24.0) / 4.2) ** 2
      d2 = ((px - 20.0) / 9.8) ** 2 + ((py - 24.8) / 5.2) ** 2
      if min(d1, d2) <= 1.0:
        shadow_mask.add((x, y))

  for x, y in shadow_mask:
    if is_border4(shadow_mask, x, y):
      set_px(img, x, y, C("asphalt", 2))
    elif (
        (x - 2, y) not in shadow_mask
        or (x + 2, y) not in shadow_mask
        or (x, y + 2) not in shadow_mask
    ):
      set_px(img, x, y, C("asphalt", 1))
    else:
      set_px(img, x, y, C("asphalt", 0))

  # 2. Dark opening beneath the tilted dome rim
  bx, by = 12.6, 18.2
  theta = math.radians(-23.0)
  cos_t, sin_t = math.cos(theta), math.sin(theta)

  opening_mask = set()
  for y in range(14, 26):
    for x in range(3, 23):
      px, py = x + 0.5, y + 0.5
      dx, dy = px - bx, py - by
      u = dx * cos_t + dy * sin_t
      v = dx * sin_t - dy * cos_t
      if abs(u) <= 9.8:
        v_top = -1.8 * math.sqrt(max(0.0, 1.0 - (u / 10.2) ** 2)) + 0.4
        floor_y = 22.8 + 2.4 * math.sqrt(max(0.0, 1.0 - ((px - 12.8) / 9.8) ** 2))
        if u > 2.0:
          floor_y -= (u - 2.0) * 0.25
        if v <= v_top and py <= floor_y:
          opening_mask.add((x, y))

  for x, y in opening_mask:
    px, py = x + 0.5, y + 0.5
    if (x, y + 1) not in opening_mask:
      set_px(img, x, y, C("ink", 1))
    elif px > 17.5 and py > 20.5:
      set_px(img, x, y, C("ink", 1))
    else:
      set_px(img, x, y, C("ink", 0))

  # 3. Thick golden crescent biscuit (3/4 top plane + 3D vertical baked crust)
  spine_pts = []
  num_samples = 90
  a_start = math.radians(-74.0)
  a_end = math.radians(104.0)
  for i in range(num_samples + 1):
    t = i / num_samples
    a = a_start + (a_end - a_start) * t
    sx = 17.5 + 8.1 * math.cos(a)
    sy = 19.3 + 5.4 * math.sin(a)
    rad = 1.55 + 2.15 * (math.sin(math.pi * t) ** 0.68)
    spine_pts.append((sx, sy, rad, t))

  biscuit_top = set()
  biscuit_t = {}
  for y in range(12, 28):
    for x in range(12, 30):
      px, py = x + 0.5, y + 0.5
      best_ratio = 999.0
      best_t = 0.5
      for sx, sy, rad, t in spine_pts:
        dist = math.hypot(px - sx, (py - sy) / 0.72)
        ratio = dist / rad
        if ratio < best_ratio:
          best_ratio = ratio
          best_t = t
      if best_ratio <= 1.0:
        biscuit_top.add((x, y))
        biscuit_t[(x, y)] = (best_ratio, best_t)

  biscuit_side = set()
  for x, y in biscuit_top:
    for dy_ext in range(1, 5):
      ny = y + dy_ext
      if ny <= 29 and (x, ny) not in biscuit_top:
        biscuit_side.add((x, ny))

  biscuit_all = biscuit_top | biscuit_side

  for x, y in biscuit_side:
    if is_border4(biscuit_all, x, y):
      set_px(img, x, y, C("yellow", 0))
    else:
      depth = 0
      while (x, y - depth) in biscuit_side:
        depth += 1
      if x < 18:
        col = C("orange", 4) if depth == 1 else C("orange", 3)
      elif x < 24:
        col = C("orange", 3) if (x + y) % 3 != 0 else C("yellow", 2)
      else:
        col = C("orange", 2) if depth <= 2 else C("orange", 1)
      set_px(img, x, y, col)

  for x, y in biscuit_top:
    if is_border4(biscuit_all, x, y):
      set_px(img, x, y, C("yellow", 0))
    elif (x, y + 1) in biscuit_side:
      # Crisp front-top crust rim highlight separating top plane from side face
      set_px(img, x, y, C("yellow", 5) if x < 24 else C("yellow", 4))
    else:
      ratio, _ = biscuit_t[(x, y)]
      # Cast shadow under the resting right edge of the violet dome
      if y <= 17 and x <= 24:
        set_px(img, x, y, C("orange", 2) if y <= 16 else C("yellow", 2))
      elif ratio > 0.72 and x >= 25:
        set_px(img, x, y, C("yellow", 3))
      elif (x < 24 and y < 22) or ratio < 0.38:
        set_px(img, x, y, C("yellow", 5) if x < 23 else C("yellow", 4))
      else:
        set_px(img, x, y, C("yellow", 4) if y < 24 else C("orange", 4))

  # Baked biscuit docker dimples on top plane
  for dx_h, dy_h in [(24, 18), (26, 20), (24, 22), (20, 24), (17, 24)]:
    if (dx_h, dy_h) in biscuit_top and not is_border4(biscuit_all, dx_h, dy_h):
      set_px(img, dx_h, dy_h, C("orange", 2))
      if (dx_h + 1, dy_h) in biscuit_top and not is_border4(
          biscuit_all, dx_h + 1, dy_h
      ):
        set_px(img, dx_h + 1, dy_h, C("yellow", 5))

  # 4. Tipped violet serving dome (cloche)
  dome_bell = set()
  dome_rim = set()
  for y in range(6, 24):
    for x in range(2, 25):
      px, py = x + 0.5, y + 0.5
      dx, dy = px - bx, py - by
      u = dx * cos_t + dy * sin_t
      v = dx * sin_t - dy * cos_t

      if abs(u) <= 10.5:
        v_front = -1.85 * math.sqrt(max(0.0, 1.0 - (u / 10.5) ** 2))
        if v_front <= v <= v_front + 2.15:
          dome_rim.add((x, y))

      if abs(u) <= 9.5:
        v_front_b = -1.7 * math.sqrt(max(0.0, 1.0 - (u / 9.5) ** 2))
        ell = (u / 9.4) ** 2 + ((v - 0.1) / 8.7) ** 2
        if ell <= 1.0 and v >= v_front_b + 1.2:
          dome_bell.add((x, y))

  dome_all = dome_bell | dome_rim
  violet_ramp = [
      C("ink", 0),
      C("ink", 1),
      C("ink", 2),
      C("concrete", 1),
      C("white", 0),
      C("white", 1),
      C("white", 2),
      C("white", 5),
  ]

  for x, y in dome_all:
    if is_border4(dome_all, x, y):
      set_px(img, x, y, violet_ramp[0])
      continue

    px, py = x + 0.5, y + 0.5
    dx, dy = px - bx, py - by
    u = dx * cos_t + dy * sin_t
    v = dx * sin_t - dy * cos_t

    if (x, y) in dome_rim and (x, y) not in dome_bell:
      # Flared cloche rim flange
      if u < -2.0:
        set_px(img, x, y, violet_ramp[6])
      elif u < 4.5:
        set_px(img, x, y, violet_ramp[5])
      elif u < 8.0:
        set_px(img, x, y, violet_ramp[4])
      else:
        set_px(img, x, y, violet_ramp[2])
    else:
      nx_l = u / 9.4
      ny_l = (v - 0.1) / 8.7
      nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx_l * nx_l + ny_l * ny_l)))
      # Rotate normal back to screen space for top-left light source
      sx_n = nx_l * cos_t + ny_l * sin_t
      sy_n = nx_l * sin_t - ny_l * cos_t
      light = -0.56 * sx_n - 0.62 * sy_n + 0.55 * nz

      if light > 0.84:
        col = violet_ramp[6]
      elif light > 0.66:
        col = violet_ramp[5]
      elif light > 0.45:
        col = violet_ramp[4]
      elif light > 0.24:
        col = violet_ramp[3]
      elif light > 0.05:
        col = violet_ramp[2]
      else:
        col = violet_ramp[1]

      # Subtle warm plum bounce from the golden biscuit on lower-right bell
      if u > 5.0 and v < 3.5 and light <= 0.30:
        col = C("rooftile", 1)
      set_px(img, x, y, col)

  # Crisp moonbeam specular sheen on upper-left violet dome
  for sx_h, sy_h in [(7, 12), (8, 11), (9, 11), (7, 13)]:
    if (sx_h, sy_h) in dome_bell and not is_border4(dome_all, sx_h, sy_h):
      set_px(img, sx_h, sy_h, violet_ramp[7])

  # Dark crease separating dome bell from flared rim bead
  for x, y in dome_rim:
    if (x, y - 1) in dome_bell and not is_border4(dome_all, x, y):
      px = x + 0.5
      set_px(img, x, y, violet_ramp[3] if px < 14 else violet_ramp[2])

  # 5. Star-shaped golden knob perched at tilted dome apex
  star_rows = [
      (1, 5, "....0...."),
      (2, 5, "...050..."),
      (3, 5, "000554000"),
      (4, 5, "055443430"),
      (5, 5, ".0043300."),
      (6, 5, ".0442330."),
      (7, 5, ".0303020."),
      (8, 5, "..00420.."),
      (9, 5, "...000..."),
  ]
  for ry, sx_start, pattern in star_rows:
    for idx, ch in enumerate(pattern):
      if ch != ".":
        set_px(img, sx_start + idx, ry, C("yellow", int(ch)))

  return img


def draw_wizards_cape_chair():
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # 1. Soft opaque contact shadow under feet, chair underside, and pointed hems
  shadow_mask = set()
  for y in range(38, 47):
    for x in range(1, 31):
      px, py = x + 0.5, y + 0.5
      d_left = ((px - 5.2) / 4.6) ** 2 + ((py - 43.2) / 2.2) ** 2
      d_mid = ((px - 15.5) / 9.2) ** 2 + ((py - 41.8) / 3.0) ** 2
      d_right = ((px - 25.8) / 4.6) ** 2 + ((py - 43.2) / 2.2) ** 2
      if min(d_left, d_mid, d_right) <= 1.0:
        shadow_mask.add((x, y))

  for x, y in shadow_mask:
    if is_border4(shadow_mask, x, y):
      set_px(img, x, y, C("asphalt", 2))
    elif (x, y + 2) not in shadow_mask:
      set_px(img, x, y, C("asphalt", 1))
    else:
      set_px(img, x, y, C("asphalt", 0))

  # 2. Carved wooden front feet peeking beneath front corners of seat skirt
  left_foot = [
      (38, 9, "0430"),
      (39, 9, "0540"),
      (40, 9, "06530"),
      (41, 9, "06420"),
      (42, 9, "04310"),
      (43, 10, "000"),
  ]
  for ry, sx, pat in left_foot:
    for i, ch in enumerate(pat):
      set_px(img, sx + i, ry, C("wood", int(ch)))

  right_foot = [
      (38, 19, "0320"),
      (39, 19, "0530"),
      (40, 18, "05420"),
      (41, 18, "05320"),
      (42, 18, "03210"),
      (43, 19, "000"),
  ]
  for ry, sx, pat in right_foot:
    for i, ch in enumerate(pat):
      set_px(img, sx + i, ry, C("wood", int(ch)))

  # 3. Core chair backrest, deep 3/4 horizontal seat plane, and front skirt
  core_mask = set()
  for y in range(13, 39):
    for x in range(7, 25):
      if y < 22:
        hw = 7.6 + (y - 13) * 0.12
        if abs((x + 0.5) - 15.5) <= hw:
          core_mask.add((x, y))
      elif y <= 31:
        if 7 <= x <= 24:
          core_mask.add((x, y))
      else:
        if 8 <= x <= 23:
          if y < 38 or (y == 38 and 13 <= x <= 18):
            core_mask.add((x, y))

  for x, y in core_mask:
    if is_border4(core_mask, x, y):
      set_px(img, x, y, C("navy", 0))
    elif y <= 21:
      # High backrest inner curves & stiff pleats
      if x <= 10:
        col = C("navy", 2)
      elif x == 12 or x == 18:
        col = C("navy", 2)
      elif x in (13, 14, 19, 20):
        col = C("navy", 4)
      else:
        col = C("navy", 3)
      set_px(img, x, y, col)
    elif y == 22:
      # Crease where vertical backrest meets horizontal seat
      set_px(img, x, y, C("navy", 1))
    elif y <= 29:
      # Deep horizontal 3/4 seat top plane (bright top-left light)
      if x >= 20 and y <= 25:
        col = C("navy", 3)
      elif x <= 16 and y >= 25:
        col = C("navy", 5) if (x + y) % 5 != 0 else C("navy", 4)
      else:
        col = C("navy", 4)
      if y == 26 and x in (12, 19):
        col = C("navy", 3)
      set_px(img, x, y, col)
    elif y == 30:
      # Front rolled lip of seat cushion
      set_px(img, x, y, C("navy", 5) if x <= 17 else C("navy", 4))
    elif y == 31:
      # Shadow crease beneath front seat edge
      set_px(img, x, y, C("navy", 1))
    else:
      # Vertical front skirt/apron showing depth
      if x in (10, 11, 15):
        col = C("navy", 3)
      elif x >= 20 or y >= 36:
        col = C("navy", 1)
      else:
        col = C("navy", 2)
      set_px(img, x, y, col)

  # 4. Draped cape armrests sweeping down into two pointed hems beside front feet
  # Left armrest & vertical side drape (x=4..8, y=18..39) + resting pointed hem
  for y in range(18, 40):
    xs = range(6, 9) if y == 18 else range(4, 9)
    for x in xs:
      if y == 18 or x == 4 or x == 8:
        set_px(img, x, y, C("navy", 0))
      elif y <= 27:
        # Top plane of left rolled cape armrest
        if x == 5:
          set_px(img, x, y, C("navy", 5))
        elif x == 6:
          set_px(img, x, y, C("navy", 5) if y >= 22 else C("navy", 4))
        else:
          set_px(img, x, y, C("navy", 4))
      elif y == 28:
        set_px(img, x, y, C("navy", 5) if x <= 6 else C("navy", 4))
      else:
        # Stiff front-left cape drape panel
        if x == 5:
          set_px(img, x, y, C("navy", 4))
        elif x == 6:
          set_px(img, x, y, C("navy", 3))
        else:
          set_px(img, x, y, C("navy", 2))

  left_hem_rows = [
      (39, 3, "044320"),
      (40, 2, "0454320"),
      (41, 2, "0554320"),
      (42, 1, "0454320"),
      (43, 1, "054310"),
      (44, 1, "0000"),
  ]
  for ry, sx, pat in left_hem_rows:
    for i, ch in enumerate(pat):
      set_px(img, sx + i, ry, C("navy", int(ch)))

  # Right armrest & vertical side drape (x=23..27, y=18..39) + resting pointed hem
  for y in range(18, 40):
    xs = range(23, 26) if y == 18 else range(23, 28)
    for x in xs:
      if y == 18 or x == 23 or x == 27:
        set_px(img, x, y, C("navy", 0))
      elif y <= 27:
        # Top plane of right rolled cape armrest
        if x == 24:
          set_px(img, x, y, C("navy", 5) if y >= 23 else C("navy", 4))
        elif x == 25:
          set_px(img, x, y, C("navy", 4))
        else:
          set_px(img, x, y, C("navy", 3))
      elif y == 28:
        set_px(img, x, y, C("navy", 4) if x <= 25 else C("navy", 3))
      else:
        if x == 24:
          set_px(img, x, y, C("navy", 3))
        elif x == 25:
          set_px(img, x, y, C("navy", 2))
        else:
          set_px(img, x, y, C("navy", 1))

  right_hem_rows = [
      (39, 23, "023320"),
      (40, 23, "0234320"),
      (41, 23, "0244320"),
      (42, 24, "0343320"),
      (43, 25, "023330"),
      (44, 27, "0000"),
  ]
  for ry, sx, pat in right_hem_rows:
    for i, ch in enumerate(pat):
      set_px(img, sx + i, ry, C("navy", int(ch)))

  # 5. Flared stiff indigo collar rising above the seat & high back
  collar_poly = [
      (10, 2),
      (21, 2),
      (24, 3),
      (29, 7),
      (29, 8),
      (19, 15),
      (12, 15),
      (2, 8),
      (2, 7),
      (7, 3),
  ]
  collar_mask = set()
  for y in range(2, 16):
    for x in range(2, 30):
      if point_in_poly(x + 0.5, y + 0.5, collar_poly):
        collar_mask.add((x, y))

  for x, y in collar_mask:
    if is_border4(collar_mask, x, y):
      set_px(img, x, y, C("navy", 0))
      continue

    left_ridge = 8.0 + (y - 4.0) * 0.62
    right_ridge = 23.0 - (y - 4.0) * 0.62

    if y <= 4 and 8 <= x <= 23:
      # Top 3/4 rolled rim of standing collar
      set_px(img, x, y, C("navy", 5) if x <= 17 else C("navy", 4))
    elif y <= 13 and left_ridge < x < right_ridge:
      # Open 3/4 concave inner neck bowl of collar
      if y == 13:
        set_px(img, x, y, C("navy", 0))
      elif x < 13:
        set_px(img, x, y, C("navy", 1))
      elif x < 17:
        set_px(img, x, y, C("navy", 2))
      else:
        set_px(img, x, y, C("navy", 3))
    elif x <= left_ridge:
      # Broad flared left collar wing facing top-left light
      if abs(x - left_ridge) <= 1.0 or y <= 7:
        set_px(img, x, y, C("navy", 5))
      elif y >= 12 and x >= 9:
        set_px(img, x, y, C("navy", 3))
      else:
        set_px(img, x, y, C("navy", 4))
    else:
      # Broad flared right collar wing
      if abs(x - right_ridge) <= 1.0 or y <= 6:
        set_px(img, x, y, C("navy", 4))
      elif x >= 25 and y >= 8:
        set_px(img, x, y, C("navy", 2))
      else:
        set_px(img, x, y, C("navy", 3))

  # Golden wizard throat clasp pinning the cape collar above the backrest
  clasp_rows = [
      (13, 14, ".00."),
      (14, 13, "0540"),
      (15, 13, "0430"),
      (16, 14, ".00."),
  ]
  for ry, sx, pat in clasp_rows:
    for i, ch in enumerate(pat):
      if ch != ".":
        set_px(img, sx + i, ry, C("yellow", int(ch)))

  return img


def draw_giant_pencil(img, bx, by, tx, ty, ramp_name, clip_fn):
  w, h = img.size
  dx_a, dy_a = tx - bx, ty - by
  length = math.hypot(dx_a, dy_a)
  ux, uy = dx_a / length, dy_a / length
  px_u, py_u = -uy, ux

  r_shaft = 3.65
  r_wood_top = 2.35
  r_tip = 1.85
  lead_len = 4.2
  wood_len = 5.2

  pencil_mask = set()
  pixel_info = {}

  for y in range(1, h - 1):
    for x in range(1, w - 1):
      px, py = x + 0.5, y + 0.5
      if not clip_fn(px, py):
        continue

      s = (px - bx) * ux + (py - by) * uy
      across = (px - bx) * px_u + (py - by) * py_u

      if s < -1.0 or s > length + 1.4:
        continue

      # 1. Blunt tip 3/4 elliptical top plane cap
      cap_ds = (s - (length - 0.15)) / 1.15
      cap_dw = across / (r_tip + 0.1)
      if cap_ds * cap_ds + cap_dw * cap_dw <= 1.0:
        pencil_mask.add((x, y))
        pixel_info[(x, y)] = ("cap", s, across, r_tip)
        continue

      if s > length:
        continue

      # Determine radius along shaft, shaved wood cone, and blunt lead frustum
      if s >= length - lead_len:
        t_lead = (s - (length - lead_len)) / lead_len
        r_here = r_wood_top + (r_tip - r_wood_top) * t_lead
      elif s >= length - lead_len - wood_len:
        t_wood = (s - (length - lead_len - wood_len)) / wood_len
        r_here = r_shaft + (r_wood_top - r_shaft) * t_wood
      else:
        r_here = r_shaft

      if abs(across) <= r_here:
        wn = across / max(0.1, r_here)
        # 3/4 downward perspective curve for zone collars
        curve_34 = 0.85 * math.sqrt(max(0.0, 1.0 - wn * wn))
        scallop = 0.35 * math.cos(wn * 3.0 * math.pi)

        if s + curve_34 >= length - lead_len:
          zone = "lead"
        elif s + curve_34 + scallop >= length - lead_len - wood_len:
          zone = "wood"
        else:
          zone = "shaft"

        pencil_mask.add((x, y))
        pixel_info[(x, y)] = (zone, s, across, r_here)

  for x, y in pencil_mask:
    zone, _, across, r_here = pixel_info[(x, y)]
    wn = across / max(0.1, r_here)

    if is_border4(pencil_mask, x, y):
      # Material-matched dark outline
      out_col = C("cedar", 0) if zone == "wood" else C(ramp_name, 0)
      set_px(img, x, y, out_col)
      continue

    if zone == "cap":
      # Visible 3/4 top plane of the blunt colored lead
      set_px(img, x, y, C(ramp_name, 5) if wn <= 0.25 else C(ramp_name, 4))
    elif zone == "lead":
      if wn < -0.25:
        set_px(img, x, y, C(ramp_name, 5) if wn < -0.55 else C(ramp_name, 4))
      elif wn <= 0.30:
        set_px(img, x, y, C(ramp_name, 3))
      else:
        set_px(img, x, y, C(ramp_name, 2) if wn < 0.68 else C(ramp_name, 1))
    elif zone == "wood":
      # Shaved wooden cone
      if wn < -0.30:
        set_px(img, x, y, C("cream", 5))
      elif wn <= 0.15:
        set_px(img, x, y, C("cream", 4))
      elif wn <= 0.52:
        set_px(img, x, y, C("cedar", 5))
      else:
        set_px(img, x, y, C("cedar", 3))
    else:
      # Giant 3-faceted hexagonal painted pencil barrel
      if wn < -0.30:
        col = C(ramp_name, 5) if -0.48 <= wn <= -0.30 else C(ramp_name, 4)
      elif wn <= 0.28:
        col = C(ramp_name, 3)
      else:
        col = C(ramp_name, 2) if wn < 0.68 else C(ramp_name, 1)
      set_px(img, x, y, col)


def draw_pencil_rocket_pot():
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # 1. Soft opaque contact shadow beneath hexagonal crock
  shadow_mask = set()
  for y in range(38, 47):
    for x in range(4, 28):
      px, py = x + 0.5, y + 0.5
      d = ((px - 15.5) / 11.5) ** 2 + ((py - 42.2) / 3.8) ** 2
      if d <= 1.0:
        shadow_mask.add((x, y))

  for x, y in shadow_mask:
    if is_border4(shadow_mask, x, y):
      set_px(img, x, y, C("asphalt", 2))
    elif (x, y + 2) not in shadow_mask:
      set_px(img, x, y, C("asphalt", 1))
    else:
      set_px(img, x, y, C("asphalt", 0))

  # 2. Low hexagonal ink-blue crock — back top rim & dark hollow interior
  outer_top = [(10, 25), (21, 25), (26, 29), (21, 33), (10, 33), (5, 29)]
  inner_top = [(11, 27), (20, 27), (23, 29), (20, 31), (11, 31), (8, 29)]

  top_mask = set()
  hollow_mask = set()
  for y in range(24, 35):
    for x in range(4, 28):
      px, py = x + 0.5, y + 0.5
      if point_in_poly(px, py, outer_top):
        top_mask.add((x, y))
      if point_in_poly(px, py, inner_top):
        hollow_mask.add((x, y))

  for x, y in top_mask:
    if is_border4(top_mask, x, y):
      set_px(img, x, y, C("blue", 0))
    elif (x, y) in hollow_mask:
      if x >= 19 and y <= 29:
        set_px(img, x, y, C("blue", 1))
      else:
        set_px(img, x, y, C("ink", 0))
    else:
      set_px(img, x, y, C("blue", 5) if x <= 14 else C("blue", 4))

  # 3. Three giant colored pencils splaying with stepped blunt red, yellow, green tips
  def front_lip_clip(px, py):
    if px < 8.0:
      lim = 28.8
    elif px < 11.0:
      lim = 28.8 + (px - 8.0) / 3.0 * 2.4
    elif px <= 20.0:
      lim = 31.2
    elif px <= 23.0:
      lim = 31.2 - (px - 20.0) / 3.0 * 2.4
    else:
      lim = 28.8
    return py <= lim

  # Stepped outline heights: Red top ~ y=2, Yellow top ~ y=8, Green top ~ y=14
  draw_giant_pencil(img, 10.6, 30.8, 5.6, 3.2, "red", front_lip_clip)
  draw_giant_pencil(img, 20.6, 30.6, 25.8, 15.2, "green", front_lip_clip)
  draw_giant_pencil(img, 15.6, 31.2, 15.9, 9.2, "yellow", front_lip_clip)

  # 4. Front half of hexagonal crock rim + three vertical hexagonal ceramic facets
  left_facet = [(5, 29), (10, 33), (10, 44), (5, 39)]
  mid_facet = [(10, 33), (21, 33), (21, 44), (10, 44)]
  right_facet = [(21, 33), (26, 29), (26, 39), (21, 44)]
  front_rim_poly = [
      (5, 29),
      (8, 29),
      (11, 31),
      (20, 31),
      (23, 29),
      (26, 29),
      (21, 33),
      (10, 33),
  ]

  crock_front = set()
  facet_map = {}
  for y in range(28, 46):
    for x in range(4, 28):
      px, py = x + 0.5, y + 0.5
      if point_in_poly(px, py, front_rim_poly):
        crock_front.add((x, y))
        facet_map[(x, y)] = "rim"
      elif point_in_poly(px, py, left_facet):
        crock_front.add((x, y))
        facet_map[(x, y)] = "left"
      elif point_in_poly(px, py, mid_facet):
        crock_front.add((x, y))
        facet_map[(x, y)] = "mid"
      elif point_in_poly(px, py, right_facet):
        crock_front.add((x, y))
        facet_map[(x, y)] = "right"

  full_crock = crock_front | top_mask

  for x, y in crock_front:
    part = facet_map[(x, y)]
    # Outer crock silhouette or inner mouth front seam gets darkest blue[0]
    if is_border4(full_crock, x, y):
      set_px(img, x, y, C("blue", 0))
      continue
    if part == "rim" and (x, y - 1) not in crock_front:
      set_px(img, x, y, C("blue", 0))
      continue

    if part == "rim":
      if x <= 14:
        set_px(img, x, y, C("blue", 5))
      elif x <= 21:
        set_px(img, x, y, C("blue", 4))
      else:
        set_px(img, x, y, C("blue", 3))
    elif part == "left":
      # Lit left angled facet of hexagonal crock
      rel_y = y - (29 + (x - 5) * 0.8)
      if x == 6 or x == 9:
        col = C("blue", 5) if rel_y < 7 else C("blue", 4)
      elif int(round(rel_y)) == 4:
        col = C("blue", 5)
      elif int(round(rel_y)) == 5:
        col = C("blue", 3)
      else:
        col = C("blue", 4)
      set_px(img, x, y, col)
    elif part == "mid":
      # Flat front facet of hexagonal crock with moulded rocket-pot band
      if x == 10:
        col = C("blue", 4)
      elif y == 34:
        col = C("blue", 2)
      elif y == 36:
        col = C("blue", 4) if x <= 17 else C("blue", 3)
      elif y == 37:
        col = C("blue", 2)
      elif y == 42:
        col = C("blue", 4) if x <= 15 else C("blue", 3)
      elif y >= 41 or x >= 19:
        col = C("blue", 2)
      else:
        col = C("blue", 3)
      set_px(img, x, y, col)
    else:
      # Shaded right angled facet of hexagonal crock
      rel_y = y - (33 - (x - 21) * 0.8)
      if x == 21:
        col = C("blue", 2)
      elif int(round(rel_y)) == 3:
        col = C("blue", 2)
      else:
        col = C("blue", 1)
      set_px(img, x, y, col)

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size must be {expected_size}, got {img.size}"
    )

  w, h = expected_size
  px_access = img.load()
  opaque_count = 0
  for y in range(h):
    for x in range(w):
      r, g, b, a = px_access[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255:
        opaque_count += 1
        if (r, g, b) not in ALLOWED_RGBS:
          raise ValueError(
              f"{sprite_id}: disallowed color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
          )

  if opaque_count == 0:
    raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      (
          "fa-moonbeam-mousetrap-cheese-safe",
          (32, 32),
          draw_moonbeam_mousetrap(),
      ),
      (
          "fa-wizards-cape-chair",
          (32, 48),
          draw_wizards_cape_chair(),
      ),
      (
          "fa-pencil-rocket-pencil-pot",
          (32, 48),
          draw_pencil_rocket_pot(),
      ),
  ]

  for sprite_id, size, img in sprites:
    validate_sprite(img, size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()