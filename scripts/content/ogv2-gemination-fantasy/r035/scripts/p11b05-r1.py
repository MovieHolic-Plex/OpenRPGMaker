import math
import os
import pathlib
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
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def set_px(px, x, y, col, w=32, h=32):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = col


def draw_ellipse_shadow(px, cx, cy, rx, ry, col_inner, col_outer):
  for y in range(32):
    for x in range(32):
      dx = (x + 0.5 - cx) / rx
      dy = (y + 0.5 - cy) / ry
      d2 = dx * dx + dy * dy
      if d2 <= 0.58:
        px[x, y] = col_inner
      elif d2 <= 1.0:
        if px[x, y][3] == 0:
          px[x, y] = col_outer


def draw_curved_sausage(px, p0, p1, p2, radius, add_shadow_on_crock=False, crock_mask=None):
  samples = []
  steps = 28
  for i in range(steps + 1):
    t = i / steps
    mt = 1.0 - t
    bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
    by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
    taper = 0.82 + 0.18 * math.sin(math.pi * t)
    samples.append((bx, by, radius * taper))

  inside = {}
  for y in range(32):
    for x in range(32):
      px_c = x + 0.5
      py_c = y + 0.5
      best_norm = 999.0
      best_vec = (0.0, 0.0, 1.0)
      for bx, by, loc_r in samples:
        dx = px_c - bx
        dy = py_c - by
        dist = math.hypot(dx, dy)
        norm = dist / loc_r
        if norm < best_norm:
          best_norm = norm
          best_vec = (dx, dy, loc_r)
      if best_norm <= 1.0:
        inside[(x, y)] = best_vec

  if add_shadow_on_crock and crock_mask is not None:
    for (x, y) in inside:
      for sx, sy in ((x - 1, y + 1), (x - 2, y + 1), (x - 1, y + 2)):
        if (sx, sy) in crock_mask and (sx, sy) not in inside:
          set_px(px, sx, sy, PAL["cha"][1])

  maple = PAL["maple"]
  red = PAL["red"]
  kinari = PAL["kinari"]

  gleam_candidates = []
  for (x, y), (dx, dy, loc_r) in inside.items():
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in inside:
        is_edge = True
        break
    if is_edge:
      px[x, y] = maple[0]
    else:
      denom = max(loc_r - 0.7, 0.8)
      light = (-0.65 * dx - 0.76 * dy) / denom
      if light > 0.48:
        px[x, y] = red[5]
        gleam_candidates.append((light, x, y))
      elif light > 0.14:
        px[x, y] = red[4]
      elif light > -0.22:
        px[x, y] = red[3]
      elif light > -0.55:
        px[x, y] = maple[2]
      else:
        px[x, y] = maple[1]

  if gleam_candidates:
    gleam_candidates.sort(reverse=True)
    _, gx, gy = gleam_candidates[0]
    px[gx, gy] = kinari[4]


def draw_twine_knot(px, cx, cy, horizontal=True):
  cream = PAL["cream"]
  ix, iy = int(round(cx)), int(round(cy))
  if horizontal:
    set_px(px, ix - 1, iy, cream[2])
    set_px(px, ix, iy, cream[6])
    set_px(px, ix + 1, iy, cream[4])
    set_px(px, ix, iy - 1, cream[3])
  else:
    set_px(px, ix, iy - 1, cream[6])
    set_px(px, ix, iy, cream[4])
    set_px(px, ix + 1, iy, cream[2])


def make_sausage_link_crock():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  px = img.load()
  cha = PAL["cha"]
  asphalt = PAL["asphalt"]
  cream = PAL["cream"]

  # Contact shadows on floor under crock and trailing sausage link
  draw_ellipse_shadow(px, 12.5, 28.0, 8.8, 2.3, asphalt[0], asphalt[1])
  draw_ellipse_shadow(px, 25.8, 27.8, 4.4, 1.8, asphalt[0], asphalt[1])

  # Tall brown clay stoneware crock centered at cx = 12.5
  cx = 12.5
  crock_body = {}
  for y in range(9, 29):
    if y <= 11:
      rx = 7.4
    elif y == 12:
      rx = 8.1
    elif y <= 21:
      rx = 8.5
    elif y <= 23:
      rx = 8.0
    elif y <= 25:
      rx = 8.2
    else:
      rx = 7.8

    for x in range(3, 23):
      u = (x + 0.5 - cx) / rx
      if abs(u) <= 1.0:
        bot_curve = 25.7 + 2.3 * math.sqrt(max(0.0, 1.0 - u * u))
        if y + 0.5 <= bot_curve:
          crock_body[(x, y)] = u

  # Left clay lug handle (ear) at x = 2..4, y = 12..17
  left_ear = [
      (3, 12, cha[0]), (4, 12, cha[0]),
      (2, 13, cha[0]), (3, 13, cha[6]), (4, 13, cha[5]),
      (2, 14, cha[0]), (3, 14, cha[5]), (4, 14, cha[1]),
      (2, 15, cha[0]), (3, 15, cha[4]), (4, 15, cha[1]),
      (2, 16, cha[0]), (3, 16, cha[3]), (4, 16, cha[2]),
      (3, 17, cha[0]), (4, 17, cha[0]),
  ]
  for x, y, col in left_ear:
    set_px(px, x, y, col)

  # Right clay lug handle (ear) peeking out at x = 21..23, y = 12..17
  right_ear = [
      (21, 12, cha[0]), (22, 12, cha[0]),
      (21, 13, cha[3]), (22, 13, cha[4]), (23, 13, cha[0]),
      (21, 14, cha[1]), (22, 14, cha[3]), (23, 14, cha[0]),
      (21, 15, cha[1]), (22, 15, cha[2]), (23, 15, cha[0]),
      (21, 16, cha[2]), (22, 16, cha[1]), (23, 16, cha[0]),
      (21, 17, cha[0]), (22, 17, cha[0]),
  ]
  for x, y, col in right_ear:
    set_px(px, x, y, col)

  # Shade tall brown clay crock body with 3/4 cylindrical bands & glaze shine
  for (x, y), u in crock_body.items():
    is_outline = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
      if (nx, ny) not in crock_body:
        is_outline = True
        break
    if is_outline:
      px[x, y] = cha[0]
      continue

    arc_drop = int(round(1.5 * math.sqrt(max(0.0, 1.0 - u * u))))
    # Base cylindrical tone (light from top-left)
    if u < -0.72:
      idx = 4
    elif u < -0.40:
      idx = 6
    elif u < -0.05:
      idx = 5
    elif u < 0.30:
      idx = 4
    elif u < 0.62:
      idx = 3
    elif u < 0.84:
      idx = 2
    else:
      idx = 1

    # Lower vertical falloff
    if y >= 22 and idx > 1:
      idx -= 1

    # Undercut collar shadow directly below rolled rim
    if y == 10 + (1 if abs(u) < 0.55 else 0):
      idx = max(1, idx - 2)
    # Turned potter's shoulder groove & lit bead ridge
    elif y == 13 + arc_drop:
      idx = max(1, idx - 2)
    elif y == 14 + arc_drop:
      idx = min(7, idx + 1)
    # Lower stoneware foot groove & molded base ring
    elif y == 23 + arc_drop:
      idx = max(1, idx - 2)
    elif y == 24 + arc_drop:
      idx = min(6, idx + 1)

    col = cha[idx]
    # Vertical stoneware glaze specular gleam on upper-left belly
    if -0.58 <= u <= -0.46 and 15 <= y <= 19:
      col = cha[7]

    px[x, y] = col

  # Rolled top rim (back half + dark crock opening) centered at (12.5, 7.0)
  rim_cx, rim_cy = 12.5, 7.0
  outer_rx, outer_ry = 8.4, 3.2
  inner_rx, inner_ry = 6.1, 2.0

  for y in range(3, 12):
    for x in range(3, 23):
      dx_o = (x + 0.5 - rim_cx) / outer_rx
      dy_o = (y + 0.5 - rim_cy) / outer_ry
      d_outer = dx_o * dx_o + dy_o * dy_o

      dx_i = (x + 0.5 - rim_cx) / inner_rx
      dy_i = (y + 0.5 - (rim_cy - 0.1)) / inner_ry
      d_inner = dx_i * dx_i + dy_i * dy_i

      if d_inner <= 1.0:
        # Deep brown interior of crock
        px[x, y] = cha[0] if x < 15 else cha[1]
      elif d_outer <= 1.0 and y <= 7:
        # Back half of rolled rim
        is_top_edge = (((x + 0.5 - rim_cx) / outer_rx) ** 2 + ((y - 0.5 - rim_cy) / outer_ry) ** 2) > 1.0
        if is_top_edge or abs(x + 0.5 - rim_cx) > outer_rx - 0.9:
          px[x, y] = cha[0]
        else:
          px[x, y] = cha[6] if x < 12 else (cha[4] if x < 16 else cha[3])

  # Mounded russet sausages heaped up inside the crock mouth (asymmetric pile)
  draw_curved_sausage(px, (8.6, 5.2), (10.4, 3.2), (12.6, 5.4), 2.15)
  draw_twine_knot(px, 8.0, 4.8, horizontal=False)
  draw_curved_sausage(px, (12.4, 4.4), (14.4, 3.4), (16.2, 5.6), 2.1)
  draw_curved_sausage(px, (8.5, 7.2), (11.2, 6.8), (13.8, 7.6), 2.0)

  # Front half of rolled stoneware rim (overlaps bottom of inner sausages)
  front_rim = {}
  for y in range(7, 12):
    for x in range(3, 22):
      dx_i = (x + 0.5 - rim_cx) / inner_rx
      dy_i = (y + 0.5 - (rim_cy - 0.1)) / inner_ry
      if dx_i * dx_i + dy_i * dy_i <= 1.0 and y <= 8:
        continue

      # Thick rolled collar front band between top ellipse and +1.5px lip thickness
      dx_o = (x + 0.5 - rim_cx) / outer_rx
      if abs(dx_o) <= 1.0:
        y_top_lip = rim_cy + inner_ry * math.sqrt(max(0.0, 1.0 - min(1.0, abs((x + 0.5 - rim_cx) / inner_rx)) ** 2))
        if abs(x + 0.5 - rim_cx) > inner_rx:
          y_top_lip = rim_cy
        y_bot_lip = (rim_cy + 1.1) + outer_ry * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))
        if y_top_lip - 0.4 <= y + 0.5 <= y_bot_lip:
          front_rim[(x, y)] = (dx_o, y + 0.5 - y_top_lip, y_bot_lip - (y + 0.5))

  for (x, y), (u, from_top, from_bot) in front_rim.items():
    if abs(u) > 0.89 or from_bot < 0.85:
      px[x, y] = cha[0]
    elif from_top < 0.95:
      if u < -0.15:
        px[x, y] = cha[7] if -0.55 <= u <= -0.30 else cha[6]
      elif u < 0.35:
        px[x, y] = cha[5]
      else:
        px[x, y] = cha[3]
    else:
      if u < -0.20:
        px[x, y] = cha[5]
      elif u < 0.30:
        px[x, y] = cha[4]
      elif u < 0.68:
        px[x, y] = cha[3]
      else:
        px[x, y] = cha[2]

  all_crock_mask = set(crock_body.keys()) | set(front_rim.keys())

  # Chain of 4 plump russet sausage links draping out over right rim & down side
  # Link 1: loops up from inside crock over the front-right rim
  draw_curved_sausage(
      px, (15.4, 5.8), (18.4, 6.4), (20.4, 9.6), 2.15,
      add_shadow_on_crock=True, crock_mask=all_crock_mask,
  )
  # Link 2: hangs down upper-right side of crock
  draw_curved_sausage(
      px, (21.2, 11.6), (22.4, 14.2), (21.4, 16.8), 2.25,
      add_shadow_on_crock=True, crock_mask=all_crock_mask,
  )
  # Link 3: hangs down lower-right side of crock
  draw_curved_sausage(
      px, (21.0, 18.8), (20.4, 21.4), (22.0, 24.0), 2.25,
      add_shadow_on_crock=True, crock_mask=all_crock_mask,
  )
  # Link 4: trails onto the floor at bottom-right beside crock base
  draw_curved_sausage(
      px, (23.6, 25.6), (26.0, 26.8), (28.0, 26.3), 2.05,
      add_shadow_on_crock=False,
  )

  # Crisp cream butcher's twine knots pinching the links together
  draw_twine_knot(px, 14.5, 5.5, horizontal=False)
  draw_twine_knot(px, 20.8, 10.6, horizontal=True)
  draw_twine_knot(px, 21.2, 17.8, horizontal=True)
  draw_twine_knot(px, 22.8, 24.8, horizontal=True)
  set_px(px, 29, 26, cream[5])
  set_px(px, 29, 25, cream[2])

  return img


def draw_line_clipped(px, x0, y0, x1, y1, allowed_dict):
  steps = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1.0) * 2))
  straw = PAL["straw"]
  floorwood = PAL["floorwood"]
  drawn = set()
  for i in range(steps + 1):
    s = i / steps
    fx = x0 + (x1 - x0) * s
    fy = y0 + (y1 - y0) * s
    ix, iy = int(round(fx)), int(round(fy))
    if (ix, iy) in drawn:
      continue
    drawn.add((ix, iy))
    if (ix, iy) in allowed_dict:
      theta = allowed_dict[(ix, iy)]
      if theta < -1.55:
        col = straw[5]
      elif theta < -0.75:
        col = straw[4]
      elif theta < -0.05:
        col = straw[3]
      else:
        col = straw[2]
      set_px(px, ix, iy, col)
      if (ix, iy + 1) in allowed_dict and (ix, iy + 1) not in drawn:
        set_px(px, ix, iy + 1, floorwood[1])


def draw_box_with_outline(px, mask_coords, shade_fn, outline_col):
  mask = {(x, y) for (x, y) in mask_coords if 0 <= x < 32 and 0 <= y < 32}
  for (x, y) in mask:
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in mask:
        is_edge = True
        break
    if is_edge:
      px[x, y] = outline_col
    else:
      px[x, y] = shade_fn(x, y)


def make_tavern_mallet_drum():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  px = img.load()

  asphalt = PAL["asphalt"]
  wood = PAL["wood"]
  darkwood = PAL["darkwood"]
  floorwood = PAL["floorwood"]
  steel = PAL["steel"]
  cream = PAL["cream"]
  straw = PAL["straw"]
  cedar = PAL["cedar"]
  white = PAL["white"]
  kinari = PAL["kinari"]
  red = PAL["red"]

  # 0. Contact shadows on floor under wooden stand legs and mallet tip
  draw_ellipse_shadow(px, 11.5, 28.0, 8.6, 2.2, asphalt[0], asphalt[1])
  draw_ellipse_shadow(px, 23.2, 22.0, 3.6, 1.7, asphalt[0], asphalt[1])
  draw_ellipse_shadow(px, 27.5, 28.2, 2.8, 1.4, asphalt[0], asphalt[1])

  # 1. Rear oak cradle leg & side rail (tucked under/behind rear-right of barrel)
  rear_stand = set()
  for y in range(16, 23):
    for x in range(21, 26):
      if y == 22 and (x == 21 or x == 25):
        continue
      rear_stand.add((x, y))
  # Diagonal oak rail linking front-right cradle leg to rear-right leg
  for step in range(20):
    s = step / 19.0
    rx = int(round(17.0 + 5.5 * s))
    ry = int(round(25.5 - 5.0 * s))
    for dy in (-1, 0, 1):
      for dx in (-1, 0):
        rear_stand.add((rx + dx, ry + dy))

  def shade_rear_stand(x, y):
    if y <= 19:
      return darkwood[5] if x <= 23 else darkwood[3]
    return darkwood[4] if x <= 22 else darkwood[2]

  draw_box_with_outline(px, rear_stand, shade_rear_stand, darkwood[0])

  # 2. 3D Sideways Barrel Drum Shell (receding from front-left to back-right)
  cx_f, cy_f = 11.5, 18.0
  cx_b, cy_b = 18.5, 10.5

  def barrel_slice(t):
    swell = 1.0 + 0.13 * math.sin(math.pi * t)
    cx = cx_f + (cx_b - cx_f) * t
    cy = cy_f + (cy_b - cy_f) * t
    rx = (7.2 * (1.0 - t) + 6.0 * t) * swell
    ry = (7.5 * (1.0 - t) + 6.2 * t) * swell
    return cx, cy, rx, ry

  barrel_pixels = {}
  n_slices = 48
  for i in range(n_slices, 2, -1):
    t = i / n_slices
    cx, cy, rx, ry = barrel_slice(t)
    for y in range(2, 28):
      for x in range(3, 28):
        dx = (x + 0.5 - cx) / rx
        dy = (y + 0.5 - cy) / ry
        if dx * dx + dy * dy <= 1.0:
          theta = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
          barrel_pixels[(x, y)] = (t, theta)

  rope_allowed = {}
  for (x, y), (t, theta) in barrel_pixels.items():
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in barrel_pixels:
        is_edge = True
        break

    is_back_hoop = t >= 0.84
    if is_edge:
      px[x, y] = steel[0] if is_back_hoop else floorwood[0]
      continue

    if is_back_hoop:
      if -2.5 <= theta <= -1.3:
        px[x, y] = steel[4]
      elif -1.3 < theta <= -0.3:
        px[x, y] = steel[3]
      elif -0.3 < theta <= 0.4:
        px[x, y] = steel[2]
      else:
        px[x, y] = steel[1]
    else:
      if 0.12 <= t <= 0.82:
        rope_allowed[(x, y)] = theta

      # Wooden barrel staves & seams
      stave_phase = (theta + math.pi) / 0.42
      is_seam = abs(stave_phase - round(stave_phase)) < 0.11

      if -2.45 <= theta <= -1.45:
        idx = 5
      elif (-2.85 <= theta < -2.45) or (-1.45 < theta <= -0.75):
        idx = 4
      elif -0.75 < theta <= -0.05:
        idx = 3
      elif -0.05 < theta <= 0.55:
        idx = 2
      else:
        idx = 1

      if is_seam:
        idx = max(0, idx - 2)
      px[x, y] = floorwood[idx]

  # Zig-zag V-laced drum tension ropes across visible top & side staves
  anchor_angles = [-2.42, -1.92, -1.42, -0.92, -0.42, 0.08, 0.52]
  cx0, cy0, rx0, ry0 = barrel_slice(0.14)
  cx1, cy1, rx1, ry1 = barrel_slice(0.82)
  for k in range(len(anchor_angles) - 1):
    a0 = anchor_angles[k]
    a1 = anchor_angles[k + 1]
    if k % 2 == 0:
      p_start = (cx0 + (rx0 - 0.6) * math.cos(a0), cy0 + (ry0 - 0.6) * math.sin(a0))
      p_end = (cx1 + (rx1 - 0.6) * math.cos(a1), cy1 + (ry1 - 0.6) * math.sin(a1))
    else:
      p_start = (cx1 + (rx1 - 0.6) * math.cos(a0), cy1 + (ry1 - 0.6) * math.sin(a0))
      p_end = (cx0 + (rx0 - 0.6) * math.cos(a1), cy0 + (ry0 - 0.6) * math.sin(a1))
    draw_line_clipped(px, p_start[0], p_start[1], p_end[0], p_end[1], rope_allowed)

  # 3. Front Counter-Hoop & Pale Cream Hide Head facing the viewer (NO hands/ticks!)
  hoop_rx, hoop_ry = 7.3, 7.6
  hide_rx, hide_ry = 5.4, 5.7
  front_mask = {}
  for y in range(9, 27):
    for x in range(3, 21):
      dx = (x + 0.5 - cx_f) / hoop_rx
      dy = (y + 0.5 - cy_f) / hoop_ry
      d_hoop = math.hypot(dx, dy)
      if d_hoop <= 1.0:
        hx = (x + 0.5 - cx_f) / hide_rx
        hy = (y + 0.5 - cy_f) / hide_ry
        d_hide = math.hypot(hx, hy)
        front_mask[(x, y)] = (d_hoop, d_hide, hx, hy)

  for (x, y), (d_hoop, d_hide, hx, hy) in front_mask.items():
    is_outer_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in front_mask:
        is_outer_edge = True
        break

    theta = math.atan2(y + 0.5 - cy_f, x + 0.5 - cx_f)
    if is_outer_edge:
      px[x, y] = wood[0]
    elif d_hide > 1.0:
      # Wooden counter-hoop framing the pale hide
      if -2.55 <= theta <= -1.25:
        px[x, y] = wood[6] if d_hide > 1.12 else wood[5]
      elif (-3.0 <= theta < -2.55) or (-1.25 < theta <= -0.35):
        px[x, y] = wood[4]
      elif -0.35 < theta <= 0.55:
        px[x, y] = wood[2]
      else:
        px[x, y] = wood[1]
    elif d_hide > 0.84:
      # Inner bevel recess where hide tucks under hoop
      if hx + hy < -0.15:
        px[x, y] = cream[2]
      else:
        px[x, y] = cream[3] if hx + hy < 0.5 else cream[1]
    else:
      # Clean, open pale cream hide drumhead
      shade_val = -0.62 * hx - 0.68 * hy
      if shade_val > 0.25:
        px[x, y] = cream[6]
      elif shade_val > -0.12:
        px[x, y] = cream[5]
      elif shade_val > -0.45:
        px[x, y] = cream[4]
      else:
        px[x, y] = cream[3]

  # Small rope-ear knots on outer hoop perimeter where tension cords anchor
  for ang in (-2.2, -1.45, -0.7, 0.05):
    kx = int(round(cx_f + (hoop_rx - 0.7) * math.cos(ang)))
    ky = int(round(cy_f + (hoop_ry - 0.7) * math.sin(ang)))
    set_px(px, kx, ky, straw[4])

  # 4. Front Oak Cradle Stand (notched wooden horns, sturdy feet & broad base plank)
  front_stand = set()
  # Left cradle horn & left block foot
  for y in range(20, 25):
    for x in range(3, 6):
      if y == 20 and x == 5:
        continue
      front_stand.add((x, y))
  for y in range(24, 29):
    for x in range(4, 8):
      front_stand.add((x, y))

  # Right front cradle horn & front-right block foot
  for y in range(22, 26):
    for x in range(16, 19):
      front_stand.add((x, y))
  for y in range(24, 30):
    for x in range(15, 19):
      front_stand.add((x, y))

  # Low broad oak stretcher / treadle footboard connecting front legs
  for y in range(26, 29):
    for x in range(7, 16):
      front_stand.add((x, y))

  def shade_front_stand(x, y):
    # Top surfaces lit in warm oak
    if (x, y - 1) not in front_stand or (y == 26 and 7 <= x <= 15):
      return wood[6] if x < 12 else wood[5]
    if x <= 6:
      return wood[5] if y <= 25 else wood[4]
    if 7 <= x <= 14:
      return wood[4] if y == 27 else wood[3]
    return wood[3] if x <= 16 else wood[2]

  draw_box_with_outline(px, front_stand, shade_front_stand, darkwood[0])
  # Crisp top-plane highlight along oak footboard
  for x in range(8, 15):
    set_px(px, x, 26, wood[6] if x < 12 else wood[5])

  # 5. Leaning Wooden Mallet on front-right (padded head against rim, shaft to floor)
  # Subtle contact shadow from padded mallet head onto right edge of drum
  for sx, sy in ((14, 15), (14, 16), (15, 17), (16, 18), (17, 19)):
    if (sx, sy) in front_mask:
      _, d_hide, _, _ = front_mask[(sx, sy)]
      px[sx, sy] = cream[2] if d_hide <= 1.0 else wood[1]

  # Turned wooden mallet shaft from (18.8, 16.5) down-right to (27.8, 27.8)
  hx0, hy0 = 18.8, 16.5
  hx1, hy1 = 27.8, 27.8
  shaft_mask = {}
  vx, vy = hx1 - hx0, hy1 - hy0
  vlen2 = vx * vx + vy * vy
  for y in range(15, 30):
    for x in range(17, 31):
      px_c, py_c = x + 0.5, y + 0.5
      t_proj = max(0.0, min(1.0, ((px_c - hx0) * vx + (py_c - hy0) * vy) / vlen2))
      cx_s = hx0 + vx * t_proj
      cy_s = hy0 + vy * t_proj
      rad = 1.65 if t_proj < 0.88 else 1.85
      dist = math.hypot(px_c - cx_s, py_c - cy_s)
      if dist <= rad:
        # Cross-product sign for top-right vs bottom-left side of shaft
        side = ((px_c - cx_s) * 0.72 - (py_c - cy_s) * 0.69)
        shaft_mask[(x, y)] = side

  for (x, y), side in shaft_mask.items():
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in shaft_mask:
        is_edge = True
        break
    if is_edge:
      px[x, y] = cedar[0]
    else:
      if side > 0.25:
        px[x, y] = cedar[6]
      elif side > -0.25:
        px[x, y] = cedar[5]
      else:
        px[x, y] = cedar[3]

  # Padded wool/felt beater head at (17.8, 14.8) resting against drum's right rim
  mcx, mcy = 17.8, 14.8
  mrx, mry = 2.9, 2.7
  head_mask = {}
  for y in range(11, 19):
    for x in range(14, 22):
      dx = (x + 0.5 - mcx) / mrx
      dy = (y + 0.5 - mcy) / mry
      if dx * dx + dy * dy <= 1.0:
        head_mask[(x, y)] = (dx, dy)

  for (x, y), (dx, dy) in head_mask.items():
    is_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in head_mask:
        is_edge = True
        break
    if is_edge:
      px[x, y] = kinari[0] if dx + dy < 0.4 else cedar[0]
    else:
      light = -0.65 * dx - 0.75 * dy
      if light > 0.32:
        px[x, y] = white[6]
      elif light > 0.0:
        px[x, y] = white[5]
      elif light > -0.35:
        px[x, y] = kinari[4]
      else:
        px[x, y] = kinari[2]

  # Crimson binding cord collar where wooden handle meets padded head
  set_px(px, 19, 16, red[4])
  set_px(px, 19, 17, red[3])
  set_px(px, 20, 16, red[2])

  return img


def validate_sprite(img, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != (32, 32):
    raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

  px = img.load()
  opaque_count = 0
  for y in range(32):
    for x in range(32):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255:
        opaque_count += 1
        if (r, g, b) not in ALLOWED_RGB:
          raise ValueError(
              f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
          )
  if opaque_count == 0:
    raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: script.py <output_directory>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-sausage-link-crock": make_sausage_link_crock(),
      "fa-tavern-mallet-drum": make_tavern_mallet_drum(),
  }

  for sprite_id, img in sprites.items():
    validate_sprite(img, sprite_id)
    img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
  main()