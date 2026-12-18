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


def hex_to_rgb(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {k: [hex_to_rgb(x) for x in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in RAMPS.values() for rgb in shades}


def col(ramp, idx):
  shades = RAMPS[ramp]
  i = max(0, min(len(shades) - 1, int(idx)))
  r, g, b = shades[i]
  return (r, g, b, 255)


def put_px(img, x, y, rgba):
  ix, iy = int(x), int(y)
  if 0 <= ix < img.width and 0 <= iy < img.height:
    img.putpixel((ix, iy), rgba)


def smin(a, b, k=0.22):
  h = max(k - abs(a - b), 0.0) / k
  return min(a, b) - h * h * k * 0.25


def catmull_rom_1d(p0, p1, p2, p3, t):
  return 0.5 * (
      (2.0 * p1)
      + (-p0 + p2) * t
      + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * (t * t)
      + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * (t * t * t)
  )


def sample_spline(ctrl, steps_per_seg=28):
  n = len(ctrl)
  if n == 1:
    return list(ctrl)
  pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
  out = []
  for i in range(n - 1):
    p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
    steps = steps_per_seg if i < n - 2 else steps_per_seg + 1
    for s in range(steps):
      t = s / float(steps_per_seg)
      sx = catmull_rom_1d(p0[0], p1[0], p2[0], p3[0], t)
      sy = catmull_rom_1d(p0[1], p1[1], p2[1], p3[1], t)
      sr = max(0.45, catmull_rom_1d(p0[2], p1[2], p2[2], p3[2], t))
      out.append((sx, sy, sr))
  return out


def closest_tube(x, y, samples):
  best_nd = 999.0
  best_s = samples[0]
  best_idx = 0
  for idx, s in enumerate(samples):
    sx, sy, sr = s
    nd = math.hypot(x - sx, y - sy) / sr
    if nd < best_nd:
      best_nd = nd
      best_s = s
      best_idx = idx
  sx, sy, sr = best_s
  nx = (x - sx) / sr
  ny = (y - sy) / sr
  nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
  u_along = best_idx / float(max(1, len(samples) - 1))
  return best_nd, (nx, ny, nz), u_along, best_s


def ellipsoid_field(x, y, cx, cy, rx, ry, angle_deg=0.0):
  dx = x - cx
  dy = y - cy
  if angle_deg != 0.0:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    rx_d = dx * ca + dy * sa
    ry_d = -dx * sa + dy * ca
    ex = rx_d / rx
    ey = ry_d / ry
    nd = math.hypot(ex, ey)
    nz = math.sqrt(max(0.0, 1.0 - nd * nd))
    nx = ex * ca - ey * sa
    ny = ex * sa + ey * ca
    return nd, (nx, ny, nz)
  ex = dx / rx
  ey = dy / ry
  nd = math.hypot(ex, ey)
  nz = math.sqrt(max(0.0, 1.0 - nd * nd))
  return nd, (ex, ey, nz)


def is_mask_outline(mask, x, y, w, h):
  if not mask[y][x]:
    return False
  for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    nx, ny = x + dx, y + dy
    if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
      return True
  return False


def light_score(normal, lx=-0.56, ly=-0.64, lz=0.52):
  nx, ny, nz = normal
  mag = math.hypot(nx, math.hypot(ny, nz))
  if mag > 1e-6:
    nx, ny, nz = nx / mag, ny / mag, nz / mag
  return nx * lx + ny * ly + nz * lz


def draw_leaf_blade(
    img, ctrl, shade_bias=0, draw_vein=True, cast_shadow_ramp=None
):
  w, h = img.size
  samples = sample_spline(ctrl, steps_per_seg=24)
  mask = [[False] * w for _ in range(h)]
  info = [[None] * w for _ in range(h)]

  for y in range(h):
    for x in range(w):
      nd, nrm, u, s = closest_tube(x, y, samples)
      scallop = 0.08 * math.sin(u * math.pi * 5.0) if 0.15 < u < 0.92 else 0.0
      if nd <= 1.0 + scallop:
        mask[y][x] = True
        info[y][x] = (nd, nrm, u, s)

  if cast_shadow_ramp is not None:
    for y in range(h - 1):
      for x in range(w):
        if mask[y][x] and not mask[y + 1][x]:
          cur = img.getpixel((x, y + 1))
          if cur[3] == 255:
            put_px(img, x, y + 1, col(cast_shadow_ramp, 0))

  for y in range(h):
    for x in range(w):
      if not mask[y][x]:
        continue
      if is_mask_outline(mask, x, y, w, h):
        put_px(img, x, y, col("foliage", 0))
        continue
      nd, nrm, u, _ = info[y][x]
      lval = light_score(nrm, -0.55, -0.68, 0.48)
      idx = int(round(2.4 + lval * 2.8)) + shade_bias
      if u < 0.22:
        idx = max(idx, 4)
      idx = max(1, min(6, idx))
      if draw_vein and nd < 0.26 and 0.05 < u < 0.88:
        idx = min(6, max(idx + 1, 5))
      put_px(img, x, y, col("foliage", idx))


def draw_umbel_head(img, cx, cy, radius):
  w, h = img.size
  mask = [[False] * w for _ in range(h)]
  for y in range(h):
    for x in range(w):
      dx = x - cx
      dy = y - cy
      dist = math.hypot(dx, dy)
      ang = math.atan2(dy, dx)
      r_eff = (
          radius + 0.42 * math.cos(9.0 * ang) + 0.20 * math.sin(5.0 * ang + 1.0)
      )
      if dist <= r_eff:
        mask[y][x] = True

  for y in range(h):
    for x in range(w):
      if not mask[y][x]:
        continue
      dx = x - cx
      dy = y - cy
      if is_mask_outline(mask, x, y, w, h):
        if dy > radius * 0.68 and abs(dx) <= 1.8:
          put_px(img, x, y, col("foliage", 0))
        else:
          put_px(img, x, y, col("cream", 0))
        continue

      if dy > radius * 0.56 and abs(dx) <= 1.6:
        b_idx = 4 if dx < 0 else 2
        put_px(img, x, y, col("foliage", b_idx))
        continue

      nx = dx / (radius + 0.4)
      ny = dy / (radius + 0.4)
      nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
      lval = light_score((nx, ny, nz), -0.58, -0.64, 0.50)

      floret_bump = 0
      if ((x * 3 + y * 5) % 4) == 0:
        floret_bump = 1
      elif ((x * 5 - y * 3) % 5) == 0:
        floret_bump = -1

      idx = int(round(3.3 + lval * 2.9)) + floret_bump
      idx = max(1, min(6, idx))

      if lval > 0.62 and ((x + y * 2) % 3 == 0):
        put_px(img, x, y, col("white", 6))
      else:
        put_px(img, x, y, col("cream", idx))


def draw_leek_flower_vase():
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # 1. Soft opaque contact shadow under ceramic boot heel and forward-pointing toe
  for y in range(41, 47):
    for x in range(5, 29):
      d_heel, _ = ellipsoid_field(x, y, 10.6, 43.4, 4.3, 1.8)
      d_toe, _ = ellipsoid_field(x, y, 20.2, 44.2, 7.2, 2.2)
      d = min(d_heel, d_toe)
      if d <= 0.76:
        put_px(img, x, y, col("ink", 0))
      elif d <= 1.0:
        put_px(img, x, y, col("ink", 1))

  # 2. Cobalt ceramic boot body (3/4 top-down shaft, heel, arch notch, forward glazed toe)
  shaft_samples = sample_spline(
      [
          (13.8, 27.2, 5.7),
          (13.6, 31.8, 5.2),
          (13.4, 36.0, 4.8),
          (12.2, 40.2, 4.5),
      ],
      steps_per_seg=20,
  )
  vamp_samples = sample_spline(
      [
          (13.6, 36.5, 4.6),
          (17.2, 38.6, 4.7),
          (20.6, 40.4, 4.4),
      ],
      steps_per_seg=20,
  )

  boot_mask = [[False] * w for _ in range(h)]
  boot_nrm = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

  for y in range(26, 46):
    for x in range(6, 28):
      d_s, n_s, _, _ = closest_tube(x, y, shaft_samples)
      d_v, n_v, _, _ = closest_tube(x, y, vamp_samples)
      d_h, n_h = ellipsoid_field(x, y, 10.6, 41.2, 3.3, 2.4)
      d_t, n_t = ellipsoid_field(x, y, 20.8, 40.5, 5.7, 3.9, angle_deg=6.0)

      d_upper = smin(d_s, d_v, 0.22)
      d_all = smin(smin(d_upper, d_t, 0.24), d_h, 0.18)

      # Sculpt crisp boot arch cutout under instep between heel and forward sole
      if 13.3 <= x <= 15.6 and y >= 43:
        d_all = max(d_all, 1.05)

      if d_all <= 1.0:
        boot_mask[y][x] = True
        ws = 1.0 / max(0.08, d_s * d_s)
        wv = 1.0 / max(0.08, d_v * d_v)
        wt = 1.4 / max(0.08, d_t * d_t)
        wh = 0.8 / max(0.08, d_h * d_h)
        nx = n_s[0] * ws + n_v[0] * wv + n_t[0] * wt + n_h[0] * wh
        ny = n_s[1] * ws + n_v[1] * wv + n_t[1] * wt + n_h[1] * wh
        nz = n_s[2] * ws + n_v[2] * wv + n_t[2] * wt + n_h[2] * wh
        boot_nrm[y][x] = (nx, ny, nz)

  for y in range(26, 46):
    for x in range(6, 28):
      if not boot_mask[y][x]:
        continue
      is_bottom_sole = y >= 41 and (y + 2 >= h or not boot_mask[y + 2][x])
      if is_mask_outline(boot_mask, x, y, w, h):
        if y >= 42:
          put_px(img, x, y, col("navy", 0))
        else:
          put_px(img, x, y, col("blue", 0))
        continue

      if is_bottom_sole:
        s_idx = 2 if x < 18 else 1
        put_px(img, x, y, col("navy", s_idx))
        continue

      lval = light_score(boot_nrm[y][x], -0.58, -0.60, 0.55)
      b_idx = int(round(2.4 + lval * 2.4))
      b_idx = max(1, min(5, b_idx))

      # Ceramic ankle fold accent
      if y == 35 and 12 <= x <= 17:
        b_idx = max(1, b_idx - 1)
      elif y == 36 and 13 <= x <= 18:
        b_idx = min(5, b_idx + 1)

      # Vertical glossy highlight on left side of cobalt shaft
      if 10 <= x <= 11 and 30 <= y <= 36:
        b_idx = 5

      put_px(img, x, y, col("blue", b_idx))

  # Specular ceramic glaze reflections on shaft and forward-pointing toe dome
  put_px(img, 10, 32, col("coolwhite", 5))
  for gx, gy in ((17, 38), (18, 37), (19, 37), (20, 38), (21, 38), (18, 39)):
    if boot_mask[gy][gx]:
      put_px(img, gx, gy, col("blue", 5))
  put_px(img, 18, 38, col("coolwhite", 5))
  put_px(img, 19, 38, col("coolwhite", 5))

  # 3. Open oval cuff top plane (back rim + dark ceramic opening + potting soil)
  cuff_cx, cuff_cy = 13.8, 26.8
  for y in range(23, 31):
    for x in range(6, 22):
      d_out, n_out = ellipsoid_field(x, y, cuff_cx, cuff_cy, 6.7, 3.2)
      d_in, _ = ellipsoid_field(x, y, cuff_cx, cuff_cy - 0.1, 4.7, 1.9)
      if d_out <= 1.0:
        if d_in <= 1.0:
          if y <= 25:
            put_px(img, x, y, col("navy", 0))
          else:
            s_shade = 3 if (x + y) % 3 == 0 and x < 14 else (2 if x < 15 else 1)
            if d_in > 0.82:
              s_shade = 0
            put_px(img, x, y, col("soil", s_shade))
        else:
          if d_out > 0.83 or (d_in <= 1.24 and y <= 26):
            put_px(img, x, y, col("blue", 0))
          else:
            c_idx = (
                5 if (x < 13 and y <= 26) else (4 if x < 16 else 2)
            )
            put_px(img, x, y, col("blue", c_idx))

  # 4. Clasping back/left leek leaves + two thick leek stems rising from inside cuff
  draw_leaf_blade(
      img,
      [(13.8, 26.2, 1.5), (14.3, 22.0, 1.3), (14.8, 18.2, 0.6)],
      shade_bias=-1,
      draw_vein=False,
  )
  draw_leaf_blade(
      img,
      [(11.5, 23.2, 1.9), (7.2, 20.4, 1.7), (3.8, 23.8, 0.7)],
      shade_bias=0,
      draw_vein=True,
  )

  def draw_leek_stem(ctrl):
    samples = sample_spline(ctrl, steps_per_seg=28)
    smask = [[False] * w for _ in range(h)]
    sinfo = [[None] * w for _ in range(h)]
    for y in range(7, 29):
      for x in range(4, 28):
        nd, nrm, u, s = closest_tube(x, y, samples)
        if nd <= 1.0:
          smask[y][x] = True
          sinfo[y][x] = (nd, nrm, u, s)

    for y in range(7, 29):
      for x in range(4, 28):
        if not smask[y][x]:
          continue
        if is_mask_outline(smask, x, y, w, h):
          if y >= 27:
            put_px(img, x, y, col("soil", 0))
          else:
            put_px(img, x, y, col("foliage", 0))
          continue
        _, nrm, u, _ = sinfo[y][x]
        cross = nrm[0]
        if u < 0.16:
          # Classic pale celadon-white leek sheath emerging from cuff
          m_idx = 7 if cross < -0.15 else (6 if cross < 0.35 else 5)
          put_px(img, x, y, col("midori", m_idx))
        elif u < 0.28:
          m_idx = 6 if cross < -0.1 else (5 if cross < 0.35 else 4)
          put_px(img, x, y, col("midori", m_idx))
        else:
          f_idx = 5 if cross < -0.2 else (4 if cross < 0.25 else 3)
          if cross > 0.55:
            f_idx = 2
          # Subtle V-shaped leek leaf-sheath rings
          if y in (19, 22) and abs(cross) < 0.45:
            f_idx = min(6, f_idx + 1)
          put_px(img, x, y, col("foliage", f_idx))

  draw_leek_stem([(12.0, 27.6, 2.2), (11.0, 18.5, 2.1), (10.2, 9.5, 1.9)])
  draw_leek_stem([(15.8, 27.8, 2.1), (18.6, 21.0, 2.0), (21.3, 14.5, 1.9)])

  # 5. Re-draw front rolled ceramic cuff lip IN FRONT of stem bases for 3/4 depth
  for y in range(27, 31):
    for x in range(7, 22):
      d_out, _ = ellipsoid_field(x, y, cuff_cx, cuff_cy, 6.7, 3.2)
      d_in, _ = ellipsoid_field(x, y, cuff_cx, cuff_cy - 0.1, 4.7, 1.9)
      if d_out <= 1.0 and d_in > 1.0:
        if d_in <= 1.26 and y <= 28:
          put_px(img, x, y, col("blue", 0))
        elif d_out > 0.84:
          put_px(img, x, y, col("blue", 0 if (x <= 8 or x >= 19) else 1))
        else:
          c_idx = (
              5 if x <= 13 else (4 if x <= 15 else (3 if x <= 17 else 2))
          )
          put_px(img, x, y, col("blue", c_idx))
  put_px(img, 11, 28, col("coolwhite", 5))

  # Right clasping leek leaf draping out over right edge of boot cuff
  draw_leaf_blade(
      img,
      [(17.4, 23.4, 1.9), (22.8, 21.6, 1.7), (26.8, 26.2, 0.7)],
      shade_bias=0,
      draw_vein=True,
  )

  # 6. Two round cream flower heads (allium/leek umbels) crowning the stems
  draw_umbel_head(img, 10.2, 7.2, 5.7)
  draw_umbel_head(img, 21.5, 12.2, 5.3)

  # Crisp decorative glaze stitch dots on boot collar
  draw.point([(9, 30), (19, 30)], fill=col("blue", 1))

  return img


def draw_pink_radish(img, cx, cy, rx, ry, tail_pts=None):
  w, h = img.size
  mask = [[False] * w for _ in range(h)]
  for y in range(h):
    for x in range(w):
      nd, _ = ellipsoid_field(x, y, cx, cy, rx, ry, angle_deg=-12.0)
      if nd <= 1.0:
        mask[y][x] = True

  if tail_pts:
    tsamples = sample_spline(tail_pts, steps_per_seg=12)
    for y in range(h):
      for x in range(w):
        nd, _, _, _ = closest_tube(x, y, tsamples)
        if nd <= 1.0:
          mask[y][x] = True

  for y in range(h):
    for x in range(w):
      if not mask[y][x]:
        continue
      if is_mask_outline(mask, x, y, w, h):
        put_px(img, x, y, col("pink", 0))
        continue

      nd, nrm = ellipsoid_field(x, y, cx, cy, rx, ry, angle_deg=-12.0)
      if nd > 1.05:
        put_px(img, x, y, col("white", 5))
        continue

      lval = light_score(nrm, -0.58, -0.64, 0.50)
      p_idx = int(round(2.6 + lval * 2.6))
      p_idx = max(1, min(5, p_idx))

      # Pale rosy-white gradient near root base and wet washed specular highlight
      if (x - cx) < -rx * 0.45 and (y - cy) > 0:
        p_idx = min(5, p_idx + 1)
      if lval > 0.76:
        put_px(img, x, y, col("white", 6))
      else:
        put_px(img, x, y, col("pink", p_idx))


def draw_pink_radish_washer():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # 1. Ground contact shadow under basket and around its two low feet
  for y in range(25, 31):
    for x in range(3, 27):
      d_main, _ = ellipsoid_field(x, y, 14.0, 28.0, 10.2, 2.2)
      d_fl, _ = ellipsoid_field(x, y, 8.2, 28.8, 2.8, 1.3)
      d_fr, _ = ellipsoid_field(x, y, 19.8, 28.8, 2.8, 1.3)
      d = min(d_main, d_fl, d_fr)
      if d <= 0.75:
        put_px(img, x, y, col("ink", 0))
      elif d <= 1.0:
        put_px(img, x, y, col("ink", 1))

  # 2. Copper wire ear handles on left and right + back interior mesh + back copper rim
  for hx, side in ((1, -1), (25, 1)):
    for dy in range(13, 18):
      for dx in range(3):
        px = hx + dx
        is_hole = dx == 1 and dy in (14, 15)
        if is_hole:
          continue
        if dx in (0, 2) and dy in (13, 17):
          continue
        if dy in (13, 17) or (side == -1 and dx == 0) or (side == 1 and dx == 2):
          put_px(img, px, dy, col("orange", 0))
        else:
          put_px(img, px, dy, col("orange", 4 if side == -1 else 2))

  bcx, bcy = 14.0, 14.8
  for y in range(10, 18):
    for x in range(3, 26):
      d_out, _ = ellipsoid_field(x, y, bcx, bcy, 11.2, 4.5)
      d_in, _ = ellipsoid_field(x, y, bcx, bcy + 0.1, 9.3, 3.0)
      if d_out <= 1.0:
        if d_in <= 1.0:
          if (x + y) % 2 == 0:
            put_px(img, x, y, col("orange", 1))
          else:
            put_px(img, x, y, col("cha", 0))
        elif y <= 15:
          if d_out > 0.84 or d_in <= 1.20:
            put_px(img, x, y, col("orange", 0))
          else:
            r_idx = 4 if x < 14 else (3 if x < 19 else 2)
            put_px(img, x, y, col("orange", r_idx))

  # Small green leaf tuft behind top-left radish
  draw_leaf_blade(
      img,
      [(10.5, 8.5, 1.3), (7.6, 6.2, 1.9), (5.5, 6.8, 0.8)],
      shade_bias=-1,
      draw_vein=False,
  )

  # 3. Three plump pink radishes heaped above the basket's lip
  draw_pink_radish(img, 13.2, 8.2, 4.5, 4.2)
  draw_pink_radish(
      img,
      8.4,
      12.6,
      4.4,
      4.1,
      tail_pts=[(5.2, 12.2, 1.3), (3.6, 11.2, 0.8)],
  )
  draw_pink_radish(img, 15.2, 13.3, 4.5, 4.1)

  # Small green crown dimples where leaf petioles sprout on right of each radish
  for cx_p, cy_p in ((16, 7), (17, 7), (11, 11), (18, 12), (18, 13)):
    put_px(img, cx_p, cy_p, col("foliage", 3))

  # 4. Two low copper feet under the basket
  for fcx, light_bias in ((8.2, 1), (19.8, 0)):
    fmask = [[False] * w for _ in range(h)]
    for y in range(24, 30):
      for x in range(4, 24):
        df, _ = ellipsoid_field(x, y, fcx, 26.8, 2.3, 2.3)
        if df <= 1.0:
          fmask[y][x] = True
    for y in range(24, 30):
      for x in range(4, 24):
        if not fmask[y][x]:
          continue
        if is_mask_outline(fmask, x, y, w, h):
          put_px(img, x, y, col("orange", 0))
        else:
          f_idx = (3 + light_bias) if x < fcx else (1 + light_bias)
          put_px(img, x, y, col("orange", f_idx))

  # 5. Front copper mesh bowl wall + solid copper bottom band + front rolled copper lip
  def front_rim_y(px):
    u = max(-1.0, min(1.0, (px - bcx) / 11.0))
    return bcy + 3.7 * math.sqrt(max(0.0, 1.0 - u * u))

  bowl_mask = [[False] * w for _ in range(h)]
  for y in range(15, 27):
    t = (y - bcy) / 11.5
    if 0.0 <= t <= 1.0:
      rx_y = 11.0 * math.sqrt(max(0.0, 1.0 - (t ** 2.25)))
      for x in range(3, 26):
        if abs(x - bcx) <= rx_y and y >= front_rim_y(x) - 0.3:
          bowl_mask[y][x] = True

  for y in range(15, 27):
    for x in range(3, 26):
      if not bowl_mask[y][x]:
        continue
      if is_mask_outline(bowl_mask, x, y, w, h):
        put_px(img, x, y, col("orange", 0))
        continue

      # Solid copper bottom base ring just above bottom outline
      is_base_ring = y >= 23 and (y + 2 >= h or not bowl_mask[y + 2][x])
      if is_base_ring:
        b_idx = 4 if x < 12 else (3 if x < 17 else 2)
        put_px(img, x, y, col("orange", b_idx))
        continue

      # Woven copper diamond wire mesh with radish pink hinting through upper apertures
      if (x + y) % 2 == 0:
        w_idx = (
            5
            if 7 <= x <= 10 and y <= 21
            else (4 if x < 12 else (3 if x < 17 else (2 if x < 21 else 1)))
        )
        put_px(img, x, y, col("orange", w_idx))
      else:
        if y <= 21 and 7 <= x <= 18:
          put_px(img, x, y, col("pink", 1 if x < 14 else 0))
        else:
          put_px(img, x, y, col("cha", 0))

  # Rolled metallic copper front lip passing in front of the radish bases
  for x in range(3, 26):
    ry_c = front_rim_y(x)
    for y in range(14, 21):
      dist_lip = abs(y - ry_c)
      if dist_lip <= 1.38 and abs(x - bcx) <= 11.2:
        if dist_lip > 0.72 or x in (3, 25):
          put_px(img, x, y, col("orange", 0))
        else:
          l_idx = (
              5
              if 7 <= x <= 13
              else (4 if x <= 17 else (3 if x <= 21 else 2))
          )
          put_px(img, x, y, col("orange", l_idx))

  # 6. Broad green radish leaves bundled and flopping heavily over the right side
  draw_leaf_blade(
      img,
      [
          (17.2, 7.8, 1.4),
          (22.2, 5.8, 2.9),
          (27.2, 7.4, 2.6),
          (29.4, 9.0, 1.2),
      ],
      shade_bias=0,
      draw_vein=True,
  )
  draw_leaf_blade(
      img,
      [
          (18.4, 14.0, 1.4),
          (21.4, 17.4, 2.8),
          (23.2, 21.4, 2.5),
          (23.6, 23.8, 1.2),
      ],
      shade_bias=-1,
      draw_vein=True,
      cast_shadow_ramp="orange",
  )
  draw_leaf_blade(
      img,
      [
          (18.0, 11.0, 1.5),
          (22.8, 12.0, 3.2),
          (27.0, 15.6, 3.1),
          (29.4, 18.4, 1.4),
      ],
      shade_bias=1,
      draw_vein=True,
      cast_shadow_ramp="orange",
  )

  return img


def render_gourd(
    img,
    belly_params,
    neck_ctrl,
    blossom_xy,
    stem_xy,
    cast_occlusion=False,
    crossed_under_xy=None,
):
  w, h = img.size
  bcx, bcy, brx, bry, bang = belly_params
  nsamples = sample_spline(neck_ctrl, steps_per_seg=26)

  mask = [[False] * w for _ in range(h)]
  normals = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

  for y in range(h):
    for x in range(w):
      db, nb = ellipsoid_field(x, y, bcx, bcy, brx, bry, angle_deg=bang)
      dn, nn, _, _ = closest_tube(x, y, nsamples)
      d = smin(db, dn, 0.22)
      if d <= 1.0:
        mask[y][x] = True
        wb = 1.0 / max(0.06, db * db)
        wn = 1.0 / max(0.06, dn * dn)
        normals[y][x] = (
            nb[0] * wb + nn[0] * wn,
            nb[1] * wb + nn[1] * wn,
            nb[2] * wb + nn[2] * wn,
        )

  # Subtle contact occlusion shadow onto background gourd & soil
  if cast_occlusion:
    for y in range(h):
      for x in range(w):
        if mask[y][x]:
          continue
        near = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
          nx, ny = x + dx, y + dy
          if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
            near = True
            break
        if near:
          cur = img.getpixel((x, y))
          if cur[3] == 255 and (cur[0], cur[1], cur[2]) in RAMPS["cream"][2:]:
            put_px(img, x, y, col("cream", 1))

  for y in range(h):
    for x in range(w):
      if not mask[y][x]:
        continue
      if is_mask_outline(mask, x, y, w, h):
        put_px(img, x, y, col("cream", 0))
        continue

      lval = light_score(normals[y][x], -0.58, -0.62, 0.53)
      c_idx = int(round(3.3 + lval * 3.0))

      # Subtle organic longitudinal gourd rib shading on the rounded belly
      ang_b = math.atan2(y - bcy, x - bcx)
      if math.hypot((x - bcx) / brx, (y - bcy) / bry) < 0.92:
        if math.sin(ang_b * 5.0) > 0.72:
          c_idx += 1

      if crossed_under_xy is not None:
        ux, uy = crossed_under_xy
        if math.hypot(x - ux, y - uy) < 3.6:
          c_idx -= 1

      c_idx = max(1, min(6, c_idx))
      put_px(img, x, y, col("cream", c_idx))

  # Woody blossom-end dimple on outer rounded belly
  bx, by = blossom_xy
  put_px(img, bx, by, col("cream", 0))
  put_px(img, bx - 1 if bx > 16 else bx + 1, by, col("cream", 2))

  # Tiny woody peduncle nub at hooked neck tip
  sx, sy = stem_xy
  put_px(img, sx, sy, col("wood", 0))
  put_px(img, sx, sy + 1, col("wood", 3))


def draw_gourd_knot():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  rng = random.Random(107)

  # 1. Grounded contact shadow & organic 3/4 top-down garden soil mound
  soil_mask = [[False] * w for _ in range(h)]
  for y in range(16, 31):
    for x in range(1, 31):
      dx = (x - 15.5) / 13.8
      dy = (y - 23.6) / 6.0
      ang = math.atan2(dy, dx)
      dist = math.hypot(dx, dy)
      clod_wave = (
          1.0
          + 0.06 * math.sin(7.0 * ang + 0.5)
          + 0.04 * math.cos(11.0 * ang)
      )
      if dist <= clod_wave:
        soil_mask[y][x] = True
      elif dist <= clod_wave + 0.14 and y >= 25:
        put_px(img, x, y, col("ink", 0))

  for y in range(16, 31):
    for x in range(1, 31):
      if not soil_mask[y][x]:
        continue
      if is_mask_outline(soil_mask, x, y, w, h):
        put_px(img, x, y, col("soil", 0))
        continue

      # Dark cast shadow directly under the two gourd bellies
      d_g1, _ = ellipsoid_field(x, y, 10.0, 23.4, 6.2, 4.4)
      d_g2, _ = ellipsoid_field(x, y, 21.0, 23.4, 6.2, 4.4)
      if min(d_g1, d_g2) <= 1.05:
        put_px(img, x, y, col("soil", 0 if min(d_g1, d_g2) < 0.85 else 1))
        continue

      _, snrm = ellipsoid_field(x, y, 15.5, 23.6, 13.8, 6.0)
      lval = light_score(snrm, -0.55, -0.65, 0.52)
      crumb = rng.choice((-1, 0, 0, 1))
      s_idx = max(1, min(5, int(round(2.3 + lval * 2.2)) + crumb))
      put_px(img, x, y, col("soil", s_idx))

  # 2. Gourd B (right rounded belly + thick neck crossing behind to left hook)
  render_gourd(
      img,
      belly_params=(21.2, 22.2, 6.0, 4.9, 10.0),
      neck_ctrl=[
          (20.2, 19.6, 3.1),
          (18.2, 16.0, 2.2),
          (15.5, 13.6, 2.1),
          (11.8, 10.7, 2.0),
          (8.0, 10.1, 1.9),
          (5.8, 12.0, 1.8),
          (7.3, 14.2, 1.5),
      ],
      blossom_xy=(25, 23),
      stem_xy=(8, 14),
      cast_occlusion=False,
      crossed_under_xy=(15.5, 13.6),
  )

  # 3. Gourd A (left rounded belly pressed belly-to-belly + thick neck crossing OVER to right hook)
  render_gourd(
      img,
      belly_params=(9.8, 22.2, 6.0, 4.9, -10.0),
      neck_ctrl=[
          (10.8, 19.6, 3.1),
          (12.8, 16.0, 2.2),
          (15.5, 13.6, 2.15),
          (19.2, 10.7, 2.0),
          (23.0, 10.1, 1.9),
          (25.2, 12.0, 1.8),
          (23.7, 14.2, 1.5),
      ],
      blossom_xy=(6, 23),
      stem_xy=(23, 14),
      cast_occlusion=True,
      crossed_under_xy=None,
  )

  # 4. One broad green palmate gourd leaf sheltering the crossed necks from above
  leaf_mask = [[False] * w for _ in range(h)]
  leaf_nrm = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

  for y in range(1, 11):
    for x in range(7, 25):
      d_c, n_c = ellipsoid_field(x, y, 15.5, 5.4, 5.2, 3.8)
      d_l, n_l = ellipsoid_field(x, y, 11.6, 5.0, 4.0, 2.9, angle_deg=-15.0)
      d_r, n_r = ellipsoid_field(x, y, 19.4, 5.0, 4.0, 2.9, angle_deg=15.0)
      d_leaf = smin(smin(d_c, d_l, 0.25), d_r, 0.25)

      # Stem attachment notch + short top petiole
      is_stem = x in (15, 16) and y in (1, 2)
      if d_leaf <= 1.0 or is_stem:
        leaf_mask[y][x] = True
        leaf_nrm[y][x] = (
            (n_c[0] + n_l[0] * 0.7 + n_r[0] * 0.7),
            (n_c[1] + n_l[1] * 0.7 + n_r[1] * 0.7),
            (n_c[2] + n_l[2] * 0.7 + n_r[2] * 0.7),
        )

  # Subtle cast shade from broad leaf onto upper arch of gourd necks
  for y in range(2, 11):
    for x in range(7, 25):
      if leaf_mask[y][x] and y + 1 < h and not leaf_mask[y + 1][x]:
        cur = img.getpixel((x, y + 1))
        if cur[3] == 255 and (cur[0], cur[1], cur[2]) in RAMPS["cream"][2:]:
          put_px(img, x, y + 1, col("cream", 1))

  for y in range(1, 11):
    for x in range(7, 25):
      if not leaf_mask[y][x]:
        continue
      if is_mask_outline(leaf_mask, x, y, w, h):
        put_px(img, x, y, col("foliage", 0))
        continue

      lval = light_score(leaf_nrm[y][x], -0.52, -0.68, 0.51)
      f_idx = max(2, min(5, int(round(2.8 + lval * 2.4))))
      put_px(img, x, y, col("foliage", f_idx))

  # Crisp radiating palmate leaf veins across the broad 3/4 upper leaf surface
  vein_coords_bright = [
      (15, 2),
      (15, 3),
      (15, 4),
      (15, 5),
      (15, 6),
      (15, 7),
      (13, 4),
      (12, 5),
      (10, 5),
  ]
  vein_coords_mid = [(17, 4), (18, 5), (20, 5), (14, 6), (17, 6)]
  for vx, vy in vein_coords_bright:
    if leaf_mask[vy][vx] and not is_mask_outline(leaf_mask, vx, vy, w, h):
      put_px(img, vx, vy, col("foliage", 6))
  for vx, vy in vein_coords_mid:
    if leaf_mask[vy][vx] and not is_mask_outline(leaf_mask, vx, vy, w, h):
      put_px(img, vx, vy, col("foliage", 5))

  return img


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
        )
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at"
            f" ({x}, {y})"
        )


def main():
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  random.seed(42)
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-garden-leek-flower-vase", (32, 48), draw_leek_flower_vase()),
      ("fa-garden-pink-radish-washer", (32, 32), draw_pink_radish_washer()),
      ("fa-garden-gourd-knot", (32, 32), draw_gourd_knot()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()