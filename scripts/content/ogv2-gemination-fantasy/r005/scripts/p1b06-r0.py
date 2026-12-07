import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def validate_image(img, name):
  w, h = img.size
  pix = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pix[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(
            f"{name}: Invalid RGB {(r, g, b)} at ({x},{y})"
        )


def put(pix, w, h, x, y, color):
  if 0 <= x < w and 0 <= y < h:
    pix[x, y] = color


def fill_ellipse(pix, w, h, cx, cy, rx, ry, color):
  for y in range(int(cy - ry - 1), int(cy + ry + 2)):
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
      if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
        put(pix, w, h, x, y, color)


def draw_cave_clam():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  pix = img.load()

  sl = PAL["kawara"]
  orng = PAL["orange"]
  crm = PAL["cream"]
  ink = PAL["ink"]

  # 1. Soft opaque contact shadow on cave floor
  for y in range(21, 31):
    for x in range(3, 29):
      d = ((x - 16) / 12.5) ** 2 + ((y - 25.5) / 4.8) ** 2
      if d <= 1.0:
        put(pix, w, h, x, y, ink[0] if d < 0.72 else ink[1])

  # 2. Upright ribbed top valve (back lid framing interior)
  # Fanning out from bottom-hinge (16, 17) up to y=2..17
  hinge_x, hinge_y = 16.0, 17.5
  for y in range(2, 19):
    for x in range(3, 29):
      dx = x - hinge_x
      dy = hinge_y - y
      if dy < 0:
        continue
      angle = math.atan2(dy, dx)  # 0 to pi
      dist = math.hypot(dx / 1.05, dy * 1.05)
      # Fan rib modulation along arc
      rib_wave = math.cos(angle * 7.0)
      max_r = 14.5 + 0.9 * rib_wave - 0.15 * abs(dx)
      if dist <= max_r and 0.12 <= angle <= math.pi - 0.12:
        # Border check
        if dist >= max_r - 1.15 or y == 2 or angle < 0.22 or angle > math.pi - 0.22:
          put(pix, w, h, x, y, sl[0])
        elif dist >= max_r - 2.3:
          # Upper outer shell thickness rim (lit on top-left)
          if x < 15:
            put(pix, w, h, x, y, sl[5] if rib_wave > 0 else sl[4])
          elif x < 21:
            put(pix, w, h, x, y, sl[4] if rib_wave > 0 else sl[3])
          else:
            put(pix, w, h, x, y, sl[2])
        else:
          # Concave ribbed inner face of upright lid
          lightbias = -dx * 0.08 + (dy - 7) * 0.06
          val = rib_wave * 0.65 + lightbias
          if dist < 5.5:
            c = sl[1]  # deep hinge shadow
          elif val > 0.55:
            c = sl[4]
          elif val > 0.05:
            c = sl[3]
          elif val > -0.45:
            c = sl[2]
          else:
            c = sl[1]
          put(pix, w, h, x, y, c)

  # 3. Lower heavy shell exterior bowl (front face y=17..29)
  for y in range(16, 30):
    for x in range(3, 29):
      nx = (x - 16.0) / 12.2
      ny = (y - 21.0) / 7.5
      d = nx * nx + ny * ny
      if y >= 17 and d <= 1.0:
        if d >= 0.84 or y == 29:
          put(pix, w, h, x, y, sl[0])
        else:
          # Ribbed exterior vertical flutes on lower shell
          rib = math.sin((x - 16.0) * 0.85)
          shade = -nx * 0.9 - (ny - 0.2) * 0.7 + rib * 0.35
          if shade > 0.55:
            c = sl[5]
          elif shade > 0.15:
            c = sl[4]
          elif shade > -0.25:
            c = sl[3]
          elif shade > -0.65:
            c = sl[2]
          else:
            c = sl[1]
          put(pix, w, h, x, y, c)

  # 4. Thick chipped lower lip & inner nacre rim (3/4 top plane of lower valve)
  for y in range(14, 24):
    for x in range(4, 28):
      nx = (x - 16.0) / 11.5
      ny = (y - 18.2) / 4.5
      d = nx * nx + ny * ny
      if 0.58 <= d <= 1.05 and y >= 16:
        # Chip notches at x in (11,12) and (20,21) on front lip
        is_chip1 = (x in (10, 11)) and (y in (21, 22))
        is_chip2 = (x in (21, 22)) and (y in (20, 21, 22))
        if is_chip1 or is_chip2:
          put(pix, w, h, x, y, sl[1] if y == 22 else sl[2])
        elif d >= 0.90:
          put(pix, w, h, x, y, sl[0])
        else:
          # Thick pale slate/cream lip top plane
          if x < 14 and y < 21:
            put(pix, w, h, x, y, sl[6])
          elif x < 20:
            put(pix, w, h, x, y, sl[5])
          else:
            put(pix, w, h, x, y, sl[3])

  # 5. Fleshy orange interior (top plane mantle + plump visceral mass)
  for y in range(13, 21):
    for x in range(6, 26):
      nx = (x - 16.0) / 9.2
      ny = (y - 17.0) / 3.4
      d = nx * nx + ny * ny
      if d <= 1.0:
        if d >= 0.82:
          # Ruffled outer mantle edge
          ruffle = (x + y) % 2 == 0
          if y >= 18:
            put(pix, w, h, x, y, orng[0])
          else:
            put(pix, w, h, x, y, orng[2] if ruffle else orng[1])
        else:
          # Plump inner cushion lit from top-left
          bdist = ((x - 14.2) / 6.5) ** 2 + ((y - 16.0) / 2.3) ** 2
          if bdist < 0.18:
            put(pix, w, h, x, y, orng[5])
          elif bdist < 0.45:
            put(pix, w, h, x, y, orng[4])
          elif bdist < 0.80:
            put(pix, w, h, x, y, orng[3])
          else:
            put(pix, w, h, x, y, orng[2] if x < 18 else orng[1])

  # Add fleshy siphon / fold detail & specular highlights inside flesh
  put(pix, w, h, 12, 15, orng[5])
  put(pix, w, h, 13, 15, orng[5])
  put(pix, w, h, 11, 16, orng[4])
  put(pix, w, h, 15, 17, orng[1])
  put(pix, w, h, 16, 17, orng[1])
  put(pix, w, h, 17, 17, orng[0])
  put(pix, w, h, 18, 16, orng[2])
  # Small pearl-like pale nodule / creamy adductor muscle accent on inner side
  put(pix, w, h, 9, 16, crm[5])
  put(pix, w, h, 9, 17, crm[3])
  put(pix, w, h, 10, 16, crm[6])

  # Reinforce crisp chipped lip details on front rim
  put(pix, w, h, 10, 21, sl[0])
  put(pix, w, h, 11, 21, sl[2])
  put(pix, w, h, 11, 22, sl[0])
  put(pix, w, h, 21, 20, sl[0])
  put(pix, w, h, 21, 21, sl[1])
  put(pix, w, h, 22, 21, sl[0])

  return img


def draw_broken_cartwheel():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  pix = img.load()

  wd = PAL["wood"]
  ced = PAL["cedar"]
  st = PAL["steel"]
  ink = PAL["ink"]

  # 1. Contact shadow under axle stub and leaning wheel base
  fill_ellipse(pix, w, h, 16.0, 26.0, 12.0, 4.2, ink[1])
  fill_ellipse(pix, w, h, 16.5, 26.0, 9.8, 3.2, ink[0])

  # 2. Detached axle stub standing/resting behind-right of the leaning wheel
  # Drawn at (18..28, 16..26) as a sturdy dark wood & iron-banded cylinder stub
  for y in range(15, 26):
    for x in range(19, 28):
      if y >= 17:
        if x == 19 or x == 27 or y == 25:
          put(pix, w, h, x, y, wd[0])
        elif y in (19, 20):
          # Iron axle band
          put(pix, w, h, x, y, st[0] if x == 26 else (st[3] if x < 23 else st[1]))
        else:
          put(pix, w, h, x, y, wd[3] if x < 23 else (wd[2] if x < 25 else wd[1]))
  # Top face of detached axle stub (ellipse around center 23, 16)
  for y in range(14, 19):
    for x in range(19, 28):
      d = ((x - 23.0) / 4.2) ** 2 + ((y - 16.2) / 2.2) ** 2
      if d <= 1.0:
        if d >= 0.72:
          put(pix, w, h, x, y, wd[0])
        elif d <= 0.22:
          put(pix, w, h, x, y, st[1])  # axle bore hole
        else:
          put(pix, w, h, x, y, ced[4] if x < 23 else ced[3])

  # 3. Leaning splintered oak wheel in 3/4 view
  # Wheel center in 3/4 plane: (14.5, 14.5), rx=11.5, ry=8.5, plus 3px front thickness
  cx, cy = 14.5, 14.0
  rx, ry = 11.2, 8.2

  def in_missing_wedge(ang_deg):
    # Missing top-right / lower-right quarter: -55 deg to +38 deg
    return -58.0 <= ang_deg <= 36.0

  # Spokes first (so rim and hub overlap cleanly)
  # 8 spokes at 45-degree intervals; 2 spokes (-45 and 0 deg) are inside the missing rim break
  spoke_angles = [-135, -90, -45, 0, 45, 90, 135, 180]
  for deg in spoke_angles:
    rad = math.radians(deg)
    is_jutting = in_missing_wedge(deg)
    max_len = 0.96 if not is_jutting else (1.05 if deg == -45 else 0.98)
    steps = 28
    for s in range(4, steps + 1):
      t = (s / steps) * max_len
      sx = cx + math.cos(rad) * rx * t
      sy = cy + math.sin(rad) * ry * t
      ix, iy = int(round(sx)), int(round(sy))
      # Spoke thickness & 3/4 vertical drop
      put(pix, w, h, ix, iy + 2, wd[0])
      put(pix, w, h, ix, iy + 1, wd[2] if deg < 0 else wd[1])
      if is_jutting and t > 0.78:
        # Jagged bare splinter tip jutting past break
        put(pix, w, h, ix, iy, ced[5] if s % 2 == 0 else ced[4])
        if s == steps:
          put(pix, w, h, ix + 1, iy, wd[0])
      else:
        put(pix, w, h, ix, iy, wd[5] if (deg < 45 and t < 0.75) else wd[4])
        put(pix, w, h, ix, iy - 1, wd[0])

  # 4. Wheel Rim: 3/4 front depth face (shifted down 1..3 px) + top wood plane + iron tire edge
  # First draw lower depth thickness of intact rim
  for depth_y in (3, 2, 1):
    for y in range(3, 28):
      for x in range(2, 28):
        dx = (x - cx) / rx
        dy = ((y - depth_y) - cy) / ry
        r = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(y - depth_y - cy, x - cx))
        if 0.72 <= r <= 1.04 and not in_missing_wedge(ang):
          if depth_y == 3 or r >= 0.96 or r <= 0.75:
            put(pix, w, h, x, y, st[0] if r >= 0.94 else wd[0])
          else:
            # Front thickness of wooden fellow & iron tire
            if r >= 0.89:
              put(pix, w, h, x, y, st[2] if x < 14 else st[1])
            else:
              put(pix, w, h, x, y, wd[2] if x < 15 else wd[1])

  # Now draw top face of wooden wheel rim
  for y in range(3, 26):
    for x in range(2, 28):
      dx = (x - cx) / rx
      dy = (y - cy) / ry
      r = math.hypot(dx, dy)
      ang = math.degrees(math.atan2(y - cy, x - cx))
      if 0.70 <= r <= 1.04 and not in_missing_wedge(ang):
        # Jagged splinter ends right at the break boundaries
        near_break = (-68.0 <= ang <= -55.0) or (26.0 <= ang <= 48.0)
        if near_break and ((x + y) % 2 == 0) and r > 0.86:
          put(pix, w, h, x, y, wd[0])
          continue
        if r >= 0.96:
          # Outer iron tire rim
          put(pix, w, h, x, y, st[0] if (x > 16 or y > 16) else st[3])
        elif r <= 0.75:
          put(pix, w, h, x, y, wd[0])
        elif near_break:
          put(pix, w, h, x, y, ced[5] if (x + y) % 2 == 1 else wd[4])
        else:
          # Oak top face shading (top-left lit)
          light = -(x - cx) * 0.08 - (y - cy) * 0.1
          if light > 0.45:
            c = wd[6]
          elif light > 0.0:
            c = wd[5]
          elif light > -0.45:
            c = wd[4]
          else:
            c = wd[3]
          put(pix, w, h, x, y, c)

  # Add sharp splinter teeth on the two broken rim ends
  # Top break around (19..22, 6..8)
  put(pix, w, h, 20, 6, wd[0])
  put(pix, w, h, 20, 7, ced[5])
  put(pix, w, h, 21, 7, wd[0])
  put(pix, w, h, 19, 8, ced[4])
  put(pix, w, h, 20, 8, wd[0])
  # Bottom-right break around (21..24, 18..20)
  put(pix, w, h, 23, 18, wd[0])
  put(pix, w, h, 22, 18, ced[5])
  put(pix, w, h, 23, 19, ced[4])
  put(pix, w, h, 24, 19, wd[0])
  put(pix, w, h, 21, 19, ced[3])

  # 5. Central wooden wheel hub (nave) with iron ring & hollow center
  for y in range(10, 19):
    for x in range(10, 19):
      d_base = ((x - 14.5) / 3.6) ** 2 + ((y - 14.5) / 2.9) ** 2
      d_top = ((x - 14.2) / 3.2) ** 2 + ((y - 13.3) / 2.4) ** 2
      if d_top <= 1.0:
        if d_top <= 0.22:
          put(pix, w, h, x, y, wd[0])  # empty axle socket
        elif d_top <= 0.45:
          put(pix, w, h, x, y, st[3] if x < 14 else st[1])  # iron hub collar
        elif d_top >= 0.76:
          put(pix, w, h, x, y, wd[0])
        else:
          put(pix, w, h, x, y, wd[6] if (x <= 14 and y <= 13) else wd[4])
      elif d_base <= 1.0 and y >= 14:
        if d_base >= 0.76:
          put(pix, w, h, x, y, wd[0])
        else:
          put(pix, w, h, x, y, wd[2] if x < 15 else wd[1])

  return img


def draw_boot_scraper():
  w, h = 16, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  pix = img.load()

  kr = PAL["kuro"]      # Black iron ramp
  br = PAL["rooftile"]  # Rust-colored bristle ramp
  sl = PAL["soil"]      # Muddy groove ramp
  ink = PAL["ink"]

  # 1. Contact shadow beneath the heavy iron footplate (y=13..15, x=1..14)
  for x in range(2, 14):
    put(pix, w, h, x, 14, ink[0])
  put(pix, w, h, 1, 13, ink[1])
  put(pix, w, h, 14, 13, ink[1])
  put(pix, w, h, 2, 15, ink[1])
  put(pix, w, h, 13, 15, ink[1])

  # 2. Black iron footplate base (y=6..13, x=1..14)
  for y in range(6, 14):
    for x in range(1, 15):
      if x == 1 or x == 14 or y == 6 or y == 13:
        put(pix, w, h, x, y, kr[0])
      else:
        put(pix, w, h, x, y, kr[2] if x < 8 else kr[1])

  # 3. Muddy boot-width center groove (x=6..9, y=5..11)
  # Sits between the two dense bristle blocks with caked brown mud on the iron channel
  for y in range(5, 11):
    for x in range(6, 10):
      if y == 5:
        put(pix, w, h, x, y, kr[0])
      elif (x + y) % 3 == 0:
        put(pix, w, h, x, y, sl[3])  # Lighter dried mud clump
      elif (x * y) % 2 == 0:
        put(pix, w, h, x, y, sl[2])  # Mid wet mud
      else:
        put(pix, w, h, x, y, sl[1])  # Dark soil in groove
  # Extra mud specks spilled near front lip
  put(pix, w, h, 7, 10, sl[4])
  put(pix, w, h, 8, 9, sl[3])
  put(pix, w, h, 6, 8, sl[0])

  # 4. Two dense blocks of rust-colored bristles flanking the groove
  # Left block: x=1..5, y=2..10; Right block: x=10..14, y=2..10
  # Top plane of bristles: y=2..6 (45% of brush height), Front face: y=7..10
  for block_x0 in (1, 10):
    block_x1 = block_x0 + 4
    for y in range(2, 11):
      for x in range(block_x0, block_x1 + 1):
        is_border = (
            x == block_x0
            or x == block_x1
            or y == 2
            or y == 10
        )
        if is_border:
          # Darkest shade of bristle ramp for outline, with bristle tips poking on top
          if y == 2 and x in (block_x0 + 1, block_x0 + 3):
            put(pix, w, h, x, y, br[2])
          else:
            put(pix, w, h, x, y, br[0])
        elif y <= 6:
          # Top plane of dense bristle tuft: stippled coarse tips lit from top-left
          if (x + y) % 2 == 0:
            c = br[5] if (x <= block_x0 + 2 and y <= 4) else br[4]
          else:
            c = br[3] if y <= 5 else br[2]
          put(pix, w, h, x, y, c)
        else:
          # Front vertical face of dense bristles (y=7..9) showing vertical fiber rows
          if y == 7:
            c = br[4] if (x % 2 == 0) else br[3]
          elif y == 8:
            c = br[3] if (x % 2 == 0) else br[2]
          else:
            c = br[2] if (x % 2 == 0) else br[1]
          put(pix, w, h, x, y, c)

    # Iron clamp bar holding base of bristle blocks at y=10
    for x in range(block_x0 + 1, block_x1):
      put(pix, w, h, x, 10, kr[2] if x == block_x0 + 1 else kr[1])

  # 5. Raised black iron front scraping lip across the front edge (x=2..13, y=10..13)
  # The raised lip bridges across the front of the footplate, especially prominent across the boot groove
  for x in range(2, 14):
    # Top edge of the raised front scraper blade at y=11 (and y=10 in center scraper bar)
    if 5 <= x <= 10:
      put(pix, w, h, x, 10, kr[0] if x in (5, 10) else (kr[5] if x <= 7 else kr[4]))
      put(pix, w, h, x, 11, kr[3] if x <= 7 else kr[2])
      put(pix, w, h, x, 12, kr[1])
      put(pix, w, h, x, 13, kr[0])
    else:
      put(pix, w, h, x, 11, kr[4] if x < 6 else kr[3])
      put(pix, w, h, x, 12, kr[2] if x < 6 else kr[1])
      put(pix, w, h, x, 13, kr[0])

  # Subtle mud scrape smear on the raised iron front lip blade
  put(pix, w, h, 7, 11, sl[2])
  put(pix, w, h, 8, 10, sl[3])

  return img


def main():
  random.seed(42)
  out_dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-cave-clam": (draw_cave_clam(), (32, 32)),
      "fa-broken-cartwheel": (draw_broken_cartwheel(), (32, 32)),
      "fa-jailers-boot-scraper": (draw_boot_scraper(), (16, 16)),
  }

  for sprite_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"{sprite_id}: Expected size {expected_size}, got {img.size}"
      )
    validate_image(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
  main()