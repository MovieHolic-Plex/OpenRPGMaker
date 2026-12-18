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


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2]) for colors in PAL.values() for rgba in colors
}


def put_px(img, x, y, rgba):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), rgba)


def is_mask_edge(mask, x, y, w, h):
  for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
    if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
      return True
  return False


def quad_bezier_dist(px, py, p0, p1, p2, steps=40):
  best_d = 1e9
  best_t = 0.0
  best_pt = p0
  for i in range(steps + 1):
    t = i / steps
    mt = 1.0 - t
    bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
    by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
    d = math.hypot(px - bx, py - by)
    if d < best_d:
      best_d = d
      best_t = t
      best_pt = (bx, by)
  return best_d, best_t, best_pt


def validate_sprite(img, expected_w, expected_h, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != (expected_w, expected_h):
    raise ValueError(
        f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}"
    )
  for y in range(expected_h):
    for x in range(expected_w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
        )


def draw_cherry_loveseat():
  w, h = 48, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # 1. Soft opaque contact shadow under the two flat-cut cherry bases
  for y in range(26, 31):
    for x in range(3, 45):
      d_left = ((x - 13.0) / 10.2) ** 2 + ((y - 28.4) / 2.2) ** 2
      d_right = ((x - 34.0) / 10.2) ** 2 + ((y - 28.4) / 2.2) ** 2
      bridge = (18 <= x <= 29) and (27.2 <= y <= 29.5)
      if d_left <= 1.0 or d_right <= 1.0 or bridge:
        if (
            d_left <= 0.62
            or d_right <= 0.62
            or (20 <= x <= 27 and 28 <= y <= 29)
        ):
          put_px(img, x, y, PAL["asphalt"][0])
        else:
          put_px(img, x, y, PAL["pavement"][1])

  # 2. Shared forked green stem rising behind the two cherries
  stem_mask = [[False] * w for _ in range(h)]
  stem_info = {}
  p_top = (22.2, 2.0)
  p_join = (23.5, 5.0)
  p_left_end = (13.0, 11.5)
  p_right_end = (34.0, 11.5)

  for y in range(1, 15):
    for x in range(10, 38):
      d_stem, t_stem, pt_s = quad_bezier_dist(
          x, y, p_top, (22.6, 3.4), p_join, 20
      )
      r_stem = 2.05 if t_stem < 0.35 else 1.75

      d_left, _, pt_l = quad_bezier_dist(
          x, y, p_join, (17.0, 4.6), p_left_end, 32
      )
      d_right, _, pt_r = quad_bezier_dist(
          x, y, p_join, (30.0, 4.6), p_right_end, 32
      )

      in_top = d_stem <= r_stem
      in_l = d_left <= 1.75
      in_r = d_right <= 1.75
      if in_top or in_l or in_r:
        stem_mask[y][x] = True
        best = min(
            (d_stem, pt_s),
            (d_left, pt_l),
            (d_right, pt_r),
            key=lambda item: item[0],
        )
        stem_info[(x, y)] = best[1]

  for y in range(h):
    for x in range(w):
      if not stem_mask[y][x]:
        continue
      if is_mask_edge(stem_mask, x, y, w, h):
        put_px(img, x, y, PAL["foliage"][0])
      else:
        bx, by = stem_info[(x, y)]
        light = -(x - bx) * 0.6 - (y - by) * 0.8
        if y <= 3 and x <= 23:
          put_px(img, x, y, PAL["foliage"][6])
        elif light > 0.35:
          put_px(img, x, y, PAL["foliage"][5])
        elif light > -0.15:
          put_px(img, x, y, PAL["foliage"][4])
        elif light > -0.6:
          put_px(img, x, y, PAL["foliage"][3])
        else:
          put_px(img, x, y, PAL["foliage"][2])

  # 3. Two hollow red cherries side by side as scoop seats with flat cut bases
  def render_cherry_seat(cx, is_right_seat):
    c_mask = [[False] * w for _ in range(h)]
    for y in range(8, 29):
      for x in range(max(0, cx - 11), min(w, cx + 12)):
        dx = x - cx
        # Subtle cherry top cleft around dx=0, plump lobes around |dx|=4..5
        top_y = 8.4 + 1.1 * math.exp(-(dx * dx) / 6.5) + 0.032 * (dx * dx)
        if y < top_y:
          continue
        # Plump cherry side width tapering to a flat cut base at y=27..28
        if y <= 18:
          t = (y - 8.4) / 9.6
          half_w = 5.4 + 5.0 * math.sin(min(1.0, max(0.0, t)) * (math.pi / 2.0))
        else:
          t = (y - 18.0) / 10.0
          half_w = 10.4 - 3.0 * (t**1.35)
        # Flat cut base plane at the bottom
        max_y = 28 if abs(dx) <= 5.8 else (27 if abs(dx) <= 7.6 else 26.4)
        if abs(dx) <= half_w and y <= max_y:
          c_mask[y][x] = True

    for y in range(8, 29):
      for x in range(max(0, cx - 11), min(w, cx + 12)):
        if not c_mask[y][x]:
          continue
        dx = x - cx
        if is_mask_edge(c_mask, x, y, w, h):
          put_px(img, x, y, PAL["red"][0])
          continue

        # 3/4 top-plane scoop rim and hollowed concave seat bowl
        rim_d = (dx / 8.5) ** 2 + ((y - 14.5) / 4.6) ** 2
        bowl_d = (dx / 7.0) ** 2 + ((y - 14.9) / 3.5) ** 2

        if bowl_d <= 1.0:
          # Concave scoop interior: back-left wall shaded by overhang, lower-right cushion lit
          if bowl_d > 0.78 and (dx < 2 and y < 16):
            put_px(img, x, y, PAL["red"][1])
          elif y <= 12 or (dx <= -3 and y <= 14):
            put_px(img, x, y, PAL["aka"][2])
          elif abs(dx) <= 1 and y == 16:
            # Subtle scooped-pit center dimple
            put_px(img, x, y, PAL["red"][1])
          elif dx >= 1 and y >= 15:
            put_px(img, x, y, PAL["pink"][4] if bowl_d < 0.55 else PAL["aka"][5])
          elif y >= 15 or dx >= 2:
            put_px(img, x, y, PAL["aka"][4])
          else:
            put_px(img, x, y, PAL["red"][2])
        elif rim_d <= 1.02 and y >= 10:
          # Crisp cut cherry flesh rim framing the scoop seat
          if dx <= 2 and (y >= 17 or dx <= -5 or y <= 11):
            put_px(img, x, y, PAL["pink"][4])
          elif dx <= 5:
            put_px(img, x, y, PAL["red"][5])
          else:
            put_px(img, x, y, PAL["red"][4])
        else:
          # Flat cut base bevel right above bottom outline
          is_bottom_bevel = (y == 27 and abs(dx) <= 5.8) or (
              y == 26 and 5.5 < abs(dx) <= 7.4
          )
          if is_bottom_bevel:
            put_px(img, x, y, PAL["red"][2] if dx < -1 else PAL["red"][1])
            continue

          # Convex glossy outer cherry shell lit from top-left
          nx = dx / 10.4
          ny = (y - 17.5) / 10.0
          shade = -nx * 0.68 - ny * 0.45
          if is_right_seat and dx <= -8:
            shade -= 0.22  # Ambient occlusion between snuggled cherries

          if (-8 <= dx <= -6 and 13 <= y <= 15) or (dx == -7 and y == 19):
            put_px(img, x, y, PAL["pink"][5])
          elif shade > 0.42:
            put_px(img, x, y, PAL["red"][5])
          elif shade > 0.12:
            put_px(img, x, y, PAL["red"][4])
          elif shade > -0.18:
            put_px(img, x, y, PAL["red"][3])
          elif shade > -0.46:
            put_px(img, x, y, PAL["red"][2])
          else:
            # Subtle 1px rim bounce on far right
            if dx >= 8 and 18 <= y <= 22:
              put_px(img, x, y, PAL["red"][2])
            else:
              put_px(img, x, y, PAL["red"][1])

    # Small green calyx attachment pad in the back-top stem dimple
    put_px(img, cx - 1, 9, PAL["foliage"][0])
    put_px(img, cx, 9, PAL["foliage"][4])
    put_px(img, cx + 1, 9, PAL["foliage"][0])
    put_px(img, cx - 1, 10, PAL["foliage"][5])
    put_px(img, cx, 10, PAL["foliage"][3])
    put_px(img, cx + 1, 10, PAL["foliage"][1])

  render_cherry_seat(13, False)
  render_cherry_seat(34, True)

  # Ensure draw reference is cleanly used for crisp stem pedicel highlight dot
  draw.point((22, 2), fill=PAL["foliage"][6])
  return img


def draw_lily_of_valley_lamp():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # 1. Soft opaque contact shadow under the flat bronze leaf
  for y in range(27, 31):
    for x in range(4, 29):
      t = (x - 4.0) / 24.0
      cy = 28.6 + 0.5 * math.sin(t * math.pi)
      ry = 2.0 * math.sin(max(0.05, min(0.98, t)) * math.pi) ** 0.55
      if abs(y - cy) <= ry:
        if abs(y - cy) <= ry * 0.55 and 6 <= x <= 25:
          put_px(img, x, y, PAL["asphalt"][0])
        else:
          put_px(img, x, y, PAL["asphalt"][1])

  # 2. Flat bronze leaf base in 3/4 top-down perspective (y = 22..29, x = 3..28)
  leaf_mask = [[False] * w for _ in range(h)]
  for x in range(3, 29):
    t = (x - 3.0) / 25.0
    mid_y = 25.4 + 0.6 * (t - 0.4)
    # Broad ovate lily-of-the-valley leaf tapering to a pointed tip on the right
    half_h = (
        3.5 * (math.sin(math.pi * (t**0.72))) * (1.05 - 0.25 * t) + 0.35
    )
    for y in range(21, 30):
      if mid_y - half_h <= y <= mid_y + half_h + 0.55:
        leaf_mask[y][x] = True

  for y in range(21, 30):
    for x in range(3, 29):
      if not leaf_mask[y][x]:
        continue
      if is_mask_edge(leaf_mask, x, y, w, h):
        put_px(img, x, y, PAL["cha"][0])
        continue

      t = (x - 3.0) / 25.0
      mid_y = 25.4 + 0.6 * (t - 0.4)
      dy = y - mid_y

      # Front 1px bronze rim thickness along lower contour
      if not leaf_mask[y + 1][x] or (
          y + 2 < h and not leaf_mask[y + 2][x] and dy > 1.8
      ):
        put_px(img, x, y, PAL["cha"][2] if x < 16 else PAL["cha"][1])
        continue

      # Stem root contact shadow around (8..11, 24..26)
      if 7 <= x <= 12 and 24 <= y <= 26:
        put_px(img, x, y, PAL["cha"][2])
        continue

      # Central and parallel curved bronze leaf veins + warm lamp light pool below bell
      in_lamp_pool = ((x - 20.5) / 4.5) ** 2 + ((y - 25.0) / 2.2) ** 2 <= 1.0
      if abs(dy - 0.1) < 0.48 and 5 <= x <= 26:
        put_px(img, x, y, PAL["cha"][3] if not in_lamp_pool else PAL["cha"][5])
      elif abs(dy + 0.65) < 0.48 and 6 <= x <= 25:
        put_px(img, x, y, PAL["cha"][7] if in_lamp_pool else PAL["cha"][6])
      elif abs(abs(dy) - 1.9) < 0.38 and 9 <= x <= 22:
        put_px(img, x, y, PAL["floorwood"][3])
      elif in_lamp_pool:
        put_px(img, x, y, PAL["cha"][7] if x <= 21 else PAL["cha"][6])
      else:
        if dy < -0.6 and x < 18:
          put_px(img, x, y, PAL["cha"][6])
        elif dy < 0.8:
          put_px(img, x, y, PAL["cha"][5])
        else:
          put_px(img, x, y, PAL["cha"][4])

  # 3. Stout green stem rooted in the bronze leaf and arching over
  stem_pts = [
      (8.5, 25.0),
      (7.0, 20.0),
      (6.5, 14.0),
      (7.2, 8.0),
      (10.0, 4.0),
      (14.5, 2.8),
      (18.0, 4.2),
      (19.0, 6.2),
  ]
  stem_mask = [[False] * w for _ in range(h)]
  stem_near = {}

  # Sample dense polyline along smooth stem curve
  dense_pts = []
  for idx in range(len(stem_pts) - 1):
    p0 = stem_pts[idx]
    p2 = stem_pts[idx + 1]
    for s in range(12):
      f = s / 12.0
      dense_pts.append(
          (p0[0] * (1.0 - f) + p2[0] * f, p0[1] * (1.0 - f) + p2[1] * f)
      )
  dense_pts.append(stem_pts[-1])

  for y in range(1, 27):
    for x in range(3, 23):
      best_d = 1e9
      best_i = 0
      for i, (sx, sy) in enumerate(dense_pts):
        d = math.hypot(x - sx, y - sy)
        if d < best_d:
          best_d = d
          best_i = i
      frac = best_i / max(1, len(dense_pts) - 1)
      rad = 2.15 - 0.4 * frac
      # Flared root collar on the bronze leaf
      if y >= 24 and ((x - 8.5) / 3.2) ** 2 + ((y - 25.0) / 1.6) ** 2 <= 1.0:
        stem_mask[y][x] = True
        stem_near[(x, y)] = (8.5, 25.0)
      elif best_d <= rad:
        stem_mask[y][x] = True
        stem_near[(x, y)] = dense_pts[best_i]

  for y in range(1, 27):
    for x in range(3, 23):
      if not stem_mask[y][x]:
        continue
      if is_mask_edge(stem_mask, x, y, w, h):
        put_px(img, x, y, PAL["foliage"][0])
      else:
        bx, by = stem_near[(x, y)]
        light = -(x - bx) * 0.65 - (y - by) * 0.75
        if light > 0.45:
          put_px(img, x, y, PAL["foliage"][6] if y <= 9 else PAL["foliage"][5])
        elif light > -0.1:
          put_px(img, x, y, PAL["foliage"][4])
        elif light > -0.65:
          put_px(img, x, y, PAL["foliage"][3])
        else:
          put_px(img, x, y, PAL["foliage"][2])

  # 4. Broad ivory bell flower bending over like a reading shade (y = 6..19, x = 11..29)
  ax_x, ax_y = 18.8, 6.2
  ang = math.radians(13.0)
  sin_a, cos_a = math.sin(ang), math.cos(ang)

  bell_mask = [[False] * w for _ in range(h)]
  bell_uv = {}

  for y in range(5, 21):
    for x in range(10, 31):
      dx = x - ax_x
      dy = y - ax_y
      v = -dx * sin_a + dy * cos_a
      u = dx * cos_a + dy * sin_a
      if v < -0.2 or v > 13.0:
        continue
      if v <= 4.5:
        rad = 6.9 * (max(0.0, (v + 0.3) / 4.8) ** 0.48)
      elif v <= 7.2:
        rad = 6.9 - 0.15 * math.sin(((v - 4.5) / 2.7) * math.pi)
      else:
        flare_t = min(1.0, (v - 7.2) / 4.2)
        rad = 6.8 + 1.7 * (flare_t**0.85)

      v_back = 10.7 + 1.55 * math.sqrt(max(0.0, 1.0 - (u / 8.0) ** 2))
      if abs(u) <= rad and v <= v_back and y <= 19:
        bell_mask[y][x] = True
        bell_uv[(x, y)] = (u, v)

  for y in range(5, 21):
    for x in range(10, 31):
      if not bell_mask[y][x]:
        continue
      if is_mask_edge(bell_mask, x, y, w, h):
        put_px(img, x, y, PAL["cream"][0])
        continue

      u, v = bell_uv[(x, y)]
      # Scalloped front skirt edge vs warm glowing angled bell mouth underneath
      v_front = (
          9.4
          + 0.75 * max(0.0, 1.0 - (u / 8.5) ** 2)
          + 0.72 * math.cos(u * 1.48)
      )

      if v > v_front + 0.55:
        # Angled inner reading-shade opening with glowing golden stamens
        if abs(u) <= 1.8 and v <= v_front + 2.0:
          put_px(img, x, y, PAL["yellow"][5])
        elif abs(u) <= 3.3:
          put_px(
              img, x, y, PAL["yellow"][4] if u < 1.5 else PAL["orange"][4]
          )
        else:
          put_px(img, x, y, PAL["cream"][4] if u < 0 else PAL["yellow"][3])
      elif v > v_front - 0.45:
        # 1px crisp shadow crease under scalloped front petal rim
        put_px(img, x, y, PAL["cream"][2] if u < 2.0 else PAL["cream"][1])
      else:
        # Broad 3/4 top dome & ribbed scalloped petals lit from top-left
        rib_notch = (abs(abs(u) - 2.15) < 0.48 or abs(abs(u) - 6.3) < 0.48) and (
            4.2 <= v <= v_front - 0.8
        )
        light = -(u / 8.2) * 0.72 - ((v - 5.0) / 7.5) * 0.38
        if rib_notch:
          light -= 0.24
        if v > v_front - 1.35:
          light += 0.20  # Upward-curled scalloped petal tip catchlight

        if -5.0 <= u <= -1.8 and 1.2 <= v <= 4.4 and not rib_notch:
          put_px(img, x, y, PAL["white"][6])
        elif light > 0.34:
          put_px(img, x, y, PAL["cream"][6])
        elif light > 0.08:
          put_px(img, x, y, PAL["cream"][5])
        elif light > -0.18:
          put_px(img, x, y, PAL["cream"][4])
        elif light > -0.44:
          put_px(img, x, y, PAL["cream"][3])
        else:
          put_px(img, x, y, PAL["cream"][2])

  # Neat green calyx cap clasping the top of the ivory bell shade
  calyx_coords = [
      (17, 5, 0),
      (18, 5, 4),
      (19, 5, 3),
      (20, 5, 0),
      (16, 6, 0),
      (17, 6, 5),
      (18, 6, 4),
      (19, 6, 3),
      (20, 6, 2),
      (21, 6, 0),
      (16, 7, 0),
      (17, 7, 0),
      (18, 7, 3),
      (19, 7, 0),
      (20, 7, 2),
      (21, 7, 0),
  ]
  for cx_p, cy_p, idx in calyx_coords:
    put_px(img, cx_p, cy_p, PAL["foliage"][idx])

  draw.point((11, 3), fill=PAL["foliage"][6])
  return img


def draw_blueberry_inkwell():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # 1. Soft opaque contact shadow under the low twig ring
  for y in range(27, 31):
    for x in range(2, 25):
      d = ((x - 12.5) / 11.0) ** 2 + ((y - 28.6) / 2.1) ** 2
      if d <= 1.0:
        put_px(
            img, x, y, PAL["asphalt"][0] if d <= 0.6 else PAL["asphalt"][1]
        )

  # 2. Back rim of the low twig ring peeking around the berry's lower flanks
  back_twig = [[False] * w for _ in range(h)]
  for y in range(19, 26):
    for x in range(1, 25):
      d_outer = ((x - 12.5) / 11.2) ** 2 + ((y - 23.5) / 4.2) ** 2
      d_inner = ((x - 12.5) / 8.2) ** 2 + ((y - 23.2) / 2.6) ** 2
      if d_outer <= 1.0 and d_inner >= 0.85 and y <= 24:
        back_twig[y][x] = True

  for y in range(19, 26):
    for x in range(1, 25):
      if back_twig[y][x]:
        if is_mask_edge(back_twig, x, y, w, h):
          put_px(img, x, y, PAL["wood"][0])
        else:
          put_px(img, x, y, PAL["wood"][4] if x < 12 else PAL["wood"][2])

  # 3. Plump hollow blue berry sitting in the twig ring (x = 2..23, y = 9..26)
  berry_mask = [[False] * w for _ in range(h)]
  for y in range(9, 27):
    for x in range(2, 24):
      dx = x - 12.5
      dy = y - 18.0
      # Oblate plump blueberry silhouette with 3/4 flattened crown top
      ry = 8.8 if dy < 0 else 8.2
      d = (dx / 10.6) ** 2 + (dy / ry) ** 2
      crown_flare = (9 <= y <= 13) and (abs(dx) <= 6.8 - (11 - y) * 0.9)
      if d <= 1.0 or crown_flare:
        berry_mask[y][x] = True

  for y in range(9, 27):
    for x in range(2, 24):
      if not berry_mask[y][x]:
        continue
      if is_mask_edge(berry_mask, x, y, w, h):
        put_px(img, x, y, PAL["blue"][0])
        continue

      dx = x - 12.5
      dy = y - 17.5
      light = -(dx / 10.5) * 0.68 - (dy / 8.5) * 0.52

      # Frosted blueberry bloom highlight on upper-left cheek
      if (-8.5 <= dx <= -4.5 and 14 <= y <= 18) and ((x + y) % 2 == 0 or dx < -6.5):
        put_px(img, x, y, PAL["blue"][5])
      elif light > 0.36:
        put_px(img, x, y, PAL["blue"][4])
      elif light > 0.04:
        put_px(img, x, y, PAL["blue"][3])
      elif light > -0.28:
        put_px(img, x, y, PAL["blue"][2])
      else:
        if dx >= 7.5 and 17 <= y <= 21:
          put_px(img, x, y, PAL["blue"][2])
        else:
          put_px(img, x, y, PAL["blue"][1])

  # 4. Front woven low twig ring cradling the base of the blueberry
  front_twig = [[False] * w for _ in range(h)]
  for y in range(21, 30):
    for x in range(1, 26):
      dx = x - 12.5
      # Curved front cradle band + two small protruding cut twig ends
      arc_y = 26.5 - 3.6 * ((dx / 10.8) ** 2)
      in_band = abs(dx) <= 11.2 and (arc_y - 1.9 <= y <= arc_y + 2.1)
      left_stub = (1 <= x <= 3) and (24 <= y <= 25)
      right_stub = (23 <= x <= 25) and (23 <= y <= 24)
      if in_band or left_stub or right_stub:
        front_twig[y][x] = True

  for y in range(21, 30):
    for x in range(1, 26):
      if not front_twig[y][x]:
        continue
      if is_mask_edge(front_twig, x, y, w, h):
        # Cut twig end cross-section dots
        if (x == 1 and y == 24) or (x == 25 and y == 23):
          put_px(img, x, y, PAL["wood"][0])
        else:
          put_px(img, x, y, PAL["wood"][0])
        continue

      # Interlaced diagonal twig strands & bark crevices
      strand_groove = ((x + 2 * y) % 7 == 0)
      if x == 2 and y == 24:
        put_px(img, x, y, PAL["wood"][6])
      elif x == 24 and y == 23:
        put_px(img, x, y, PAL["wood"][5])
      elif strand_groove:
        put_px(img, x, y, PAL["wood"][1])
      elif not front_twig[y - 1][x]:
        put_px(img, x, y, PAL["wood"][5] if x < 14 else PAL["wood"][4])
      elif x < 9:
        put_px(img, x, y, PAL["wood"][5] if (x + y) % 2 == 0 else PAL["wood"][4])
      elif x < 17:
        put_px(img, x, y, PAL["wood"][4] if y <= 26 else PAL["wood"][3])
      else:
        put_px(img, x, y, PAL["wood"][3] if y <= 25 else PAL["wood"][2])

  # 5. Star-shaped blueberry crown opening full of glossy violet ink (x = 5..20, y = 9..18)
  star_rows = [
      "......BBBB......",
      ".....BBkkBB.....",
      ".BB..Bk11kB..BB.",
      "BkkBBk1221kBBkkB",
      ".Bkk12hmmvv1kkB.",
      "..BBk2mppvvkBB..",
      ".BBkvpmppvvvkBB.",
      ".BkvppkBBkvvpkB.",
      "..BBkkB..BkkBB..",
      "...BBd....BBB...",
  ]
  for r_idx, row_str in enumerate(star_rows):
    py = 9 + r_idx
    for c_idx, ch in enumerate(row_str):
      if ch == ".":
        continue
      px = 5 + c_idx
      if ch == "B":
        # Ensure raised star crown flap stays outlined in blue[0] if touching empty canvas
        touches_empty = any(
            img.getpixel((nx, ny))[3] == 0
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1))
            if 0 <= nx < w and 0 <= ny < h
        )
        if touches_empty:
          put_px(img, px, py, PAL["blue"][0])
        else:
          put_px(
              img,
              px,
              py,
              PAL["blue"][5] if (c_idx <= 8 or r_idx >= 6) else PAL["blue"][4],
          )
      elif ch == "k":
        put_px(img, px, py, PAL["ink"][0])
      elif ch == "1":
        put_px(img, px, py, PAL["ink"][1])
      elif ch == "2":
        put_px(img, px, py, PAL["ink"][2])
      elif ch == "v":
        put_px(img, px, py, PAL["rooftile"][1])
      elif ch == "p":
        put_px(img, px, py, PAL["pink"][1])
      elif ch == "m":
        put_px(img, px, py, PAL["pink"][2])
      elif ch == "h":
        put_px(img, px, py, PAL["white"][5])
      elif ch == "d":
        put_px(img, px, py, PAL["pink"][2])
        put_px(img, px, py + 1, PAL["rooftile"][1])

  # 6. One broad white feather leaning out of the violet ink toward top-right
  x0, y0 = 14.6, 13.6
  x1, y1 = 29.4, 1.8
  vx, vy = x1 - x0, y1 - y0
  length = math.hypot(vx, vy)
  ux, uy = vx / length, vy / length
  nx, ny = -uy, ux  # Points up-left toward light source

  feather_mask = [[False] * w for _ in range(h)]
  feather_sd = {}

  for y in range(1, 16):
    for x in range(13, 31):
      rx, ry = x - x0, y - y0
      s = (rx * ux + ry * uy) / length
      d = rx * nx + ry * ny
      if s < -0.02 or s > 1.04:
        continue
      if s < 0.17:
        half_w = 0.85
      else:
        t = min(1.0, (s - 0.17) / 0.87)
        half_w = 4.35 * math.sin(math.pi * (t**0.56))
        # Crisp diagonal feather barb notches on both sides of the broad vane
        barb_coord = t - 0.045 * abs(d)
        if d > 0 and (abs(barb_coord - 0.42) < 0.042 or abs(barb_coord - 0.73) < 0.042):
          half_w -= 1.55
        if d < 0 and (abs(barb_coord - 0.33) < 0.042 or abs(barb_coord - 0.65) < 0.042):
          half_w -= 1.55

      if abs(d) <= half_w:
        feather_mask[y][x] = True
        feather_sd[(x, y)] = (s, d)

  for y in range(1, 16):
    for x in range(13, 31):
      if not feather_mask[y][x]:
        continue
      s, d = feather_sd[(x, y)]
      # Submerged quill tip inside the violet ink pool
      if s < 0.08:
        put_px(img, x, y, PAL["pink"][2] if d >= 0 else PAL["rooftile"][1])
        continue
      if is_mask_edge(feather_mask, x, y, w, h):
        put_px(img, x, y, PAL["white"][0])
        continue

      # Central quill rachis (spine) + broad top-left lit and bottom-right shaded vanes
      barb_stripe = ((x - y) % 3 == 0)
      if abs(d) <= 0.55 and s < 0.92:
        put_px(img, x, y, PAL["white"][6])
      elif -1.3 <= d < -0.55 and 0.20 < s < 0.88:
        put_px(img, x, y, PAL["white"][2])
      elif d > 0.55:
        if d > 2.1 or not barb_stripe:
          put_px(img, x, y, PAL["white"][6])
        else:
          put_px(img, x, y, PAL["white"][5])
      else:
        if d < -2.6:
          put_px(img, x, y, PAL["white"][2])
        elif barb_stripe:
          put_px(img, x, y, PAL["white"][3])
        else:
          put_px(img, x, y, PAL["white"][4])

  # Tiny violet ink meniscus ring around the dipped quill shaft
  draw.point((14, 14), fill=PAL["pink"][3])
  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-fairy-cherry-loveseat", 48, 32, draw_cherry_loveseat()),
      ("fa-fairy-lily-of-valley-lamp", 32, 32, draw_lily_of_valley_lamp()),
      ("fa-fairy-blueberry-inkwell", 32, 32, draw_blueberry_inkwell()),
  ]

  for sprite_id, exp_w, exp_h, sprite_img in sprites:
    validate_sprite(sprite_img, exp_w, exp_h, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()