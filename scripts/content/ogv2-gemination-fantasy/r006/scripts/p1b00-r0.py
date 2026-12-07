import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def validate_image(img, expected_size, name):
  if img.size != expected_size:
    raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
  if img.mode != "RGBA":
    raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def put(px, w, h, x, y, color):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put(px, w, h, x, y, color)


def fill_ellipse(px, w, h, cx, cy, rx, ry, color):
  for y in range(int(cy - ry - 1), int(cy + ry + 2)):
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
      if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
        put(px, w, h, x, y, color)


def draw_harp():
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  gold = P["yellow"]
  blue = P["blue"]
  cedar = P["cedar"]
  wood = P["wood"]
  cream = P["cream"]
  shd = P["ink"]

  # 1. Ground contact shadow (3/4 footprint at bottom)
  fill_ellipse(px, w, h, 16, 44, 11, 2.5, shd[0])
  fill_ellipse(px, w, h, 16, 44, 9, 1.8, shd[1])

  # 2. Broad blue foot (pedestal base in 3/4 view: wide top plane + front bevel)
  # Outline and dark bottom rim
  for y in range(38, 45):
    span = 10 if y in (40, 41, 42) else (9 if y in (39, 43) else 7)
    for x in range(16 - span, 16 + span + 1):
      put(px, w, h, x, y, blue[0])

  # Top plane of broad blue foot (y=38..41) - clearly visible 3/4 top surface
  for y in range(39, 42):
    span = 9 if y in (40, 41) else 8
    for x in range(16 - span, 16 + span + 1):
      if x < 14 and y == 39:
        c = blue[5]
      elif x < 17 and y <= 40:
        c = blue[4]
      elif x < 20:
        c = blue[3]
      else:
        c = blue[2]
      put(px, w, h, x, y, c)

  # Front face of blue foot (y=42..43)
  for y in range(42, 44):
    span = 9 if y == 42 else 8
    for x in range(16 - span, 16 + span + 1):
      c = blue[2] if x < 15 else blue[1]
      if y == 43:
        c = blue[1] if x < 14 else blue[0]
      put(px, w, h, x, y, c)

  # Gilded claw feet & gold trim on blue pedestal corners
  for fx, is_left in [(7, True), (15, True), (24, False)]:
    put(px, w, h, fx, 43, gold[4] if is_left else gold[2])
    put(px, w, h, fx + 1, 43, gold[3] if is_left else gold[1])
    put(px, w, h, fx, 44, gold[0])
    put(px, w, h, fx + 1, 44, gold[0])
  # Gold molding band along front edge of blue foot
  for x in range(9, 24):
    put(px, w, h, x, 41, gold[4] if x < 16 else gold[3])

  # 3. Triangular String Opening (draw strings first so frame overlaps cleanly)
  for sx in range(10, 21, 2):
    top_y = 9 + (sx - 10) // 2
    bot_y = 36 - (20 - sx) // 2
    for sy in range(top_y, bot_y + 1):
      if sx % 4 == 2:
        sc = cream[5] if sy < (top_y + bot_y) // 2 else cream[3]
      else:
        sc = gold[4] if sy < (top_y + bot_y) // 2 else gold[2]
      put(px, w, h, sx, sy, sc)

  # 4. Soundbox (Right diagonal body with 3/4 top soundboard + front face + carved rose)
  # The soundbox widens from top-right (x=21..25, y=12) down to base (x=14..23, y=38)
  for y in range(12, 39):
    t = (y - 12) / 26.0
    # Left edge of soundboard (top face facing up-left)
    x_left = int(round(20 - 7 * t))
    # Ridge between top soundboard plane and front/right carved side face
    x_mid = int(round(23 - 4 * t))
    # Right outer edge of soundbox
    x_right = int(round(26 - 2 * t))

    for x in range(x_left - 1, x_right + 2):
      if x == x_left - 1 or x == x_right + 1 or y == 12 or y == 38:
        put(px, w, h, x, y, wood[0])
      elif x < x_mid:
        # 3/4 top-left soundboard plane (light cedar wood with sound holes)
        if x == x_left:
          put(px, w, h, x, y, gold[4])  # Gilded edge trim along soundboard
        else:
          put(px, w, h, x, y, cedar[5] if x == x_left + 1 else cedar[4])
      elif x == x_mid:
        # Gilded ridge separating top plane and front/side box
        put(px, w, h, x, y, gold[3] if y < 28 else gold[2])
      else:
        # Front/right face of soundbox (rich warm wood + gold borders)
        if x == x_right:
          put(px, w, h, x, y, gold[2])
        else:
          put(px, w, h, x, y, wood[4] if y < 26 else wood[3])

  # Carved Rose on the front soundbox (centered around x=19..22, y=23..28)
  rose_cx, rose_cy = 20, 25
  for dy in range(-3, 4):
    for dx in range(-3, 4):
      dist = abs(dx) + abs(dy)
      rx, ry = rose_cx + dx, rose_cy + dy
      if dist == 3:
        put(px, w, h, rx, ry, wood[1])
      elif dist == 2:
        # Outer gilded/carved petals
        if (dx + dy) % 2 == 0:
          put(px, w, h, rx, ry, gold[4] if dx <= 0 and dy <= 0 else gold[3])
        else:
          put(px, w, h, rx, ry, cedar[5] if dx <= 0 else cedar[3])
      elif dist == 1:
        put(px, w, h, rx, ry, gold[5] if dx <= 0 and dy <= 0 else gold[3])
      elif dist == 0:
        put(px, w, h, rx, ry, wood[0])  # Hollow acoustic center of rose

  # Soundboard string bridge bar & small acoustic holes on top plane
  for y in range(15, 36, 2):
    t = (y - 12) / 26.0
    bx = int(round(21 - 6 * t))
    put(px, w, h, bx, y, wood[2])
    if y % 4 == 1:
      put(px, w, h, bx + 1, y, wood[0])

  # 5. Gilded Forepillar (Left vertical/slightly angled column with 3/4 top cap & fluting)
  for y in range(6, 39):
    # Pillar sits at x=6..10
    px_left = 6 if y < 26 else 7
    px_right = px_left + 4
    for x in range(px_left, px_right + 1):
      if x == px_left or x == px_right:
        put(px, w, h, x, y, gold[0])
      elif x == px_left + 1:
        put(px, w, h, x, y, gold[5] if y % 4 != 0 else gold[4])
      elif x == px_left + 2:
        put(px, w, h, x, y, gold[3] if y % 3 != 0 else gold[4])
      else:
        put(px, w, h, x, y, gold[2] if y < 25 else gold[1])

  # Carved scroll capital at top of forepillar (x=5..11, y=4..9)
  fill_rect(px, w, h, 5, 5, 11, 9, gold[0])
  fill_rect(px, w, h, 6, 5, 10, 6, gold[5])  # 3/4 top plane of pillar crown
  fill_rect(px, w, h, 6, 7, 10, 8, gold[3])
  put(px, w, h, 6, 5, cream[6])
  put(px, w, h, 7, 5, gold[5])
  put(px, w, h, 9, 8, gold[1])
  put(px, w, h, 10, 8, gold[1])

  # Gilded base collar connecting forepillar & soundbox to blue foot
  fill_rect(px, w, h, 7, 37, 22, 39, gold[0])
  for x in range(8, 22):
    put(px, w, h, x, 37, gold[4] if x < 15 else gold[3])
    put(px, w, h, x, 38, gold[3] if x < 15 else gold[2])

  # 6. Swan-Neck Curve above the triangular opening (y=3..14, x=8..27)
  # Graceful S-curve arch with wide 3/4 top golden surface and shaded underside
  neck_pts = [
      (8, 6),
      (9, 5),
      (10, 4),
      (11, 4),
      (12, 4),
      (13, 4),
      (14, 5),
      (15, 6),
      (16, 7),
      (17, 8),
      (18, 9),
      (19, 10),
      (20, 10),
      (21, 10),
      (22, 10),
      (23, 9),
      (24, 8),
      (25, 8),
      (26, 9),
  ]
  # Outline first
  for nx, ny in neck_pts:
    for dy in range(-1, 6):
      for dx in range(-1, 2):
        put(px, w, h, nx + dx, ny + dy, gold[0])

  # Fill 3/4 top plane of swan-neck (2px thick bright gold) + front face (2px mid/dark gold)
  for nx, ny in neck_pts:
    # Top plane highlight
    put(px, w, h, nx, ny, cream[6] if nx in (10, 11, 12, 23, 24) else gold[5])
    put(px, w, h, nx, ny + 1, gold[4])
    # Front face of arch
    put(px, w, h, nx, ny + 2, gold[3])
    put(px, w, h, nx, ny + 3, gold[2] if nx < 18 else gold[1])
    # Tuning pegs along the front face
    if nx % 2 == 1 and 11 <= nx <= 21:
      put(px, w, h, nx, ny + 2, cream[5])

  # Carved swan head scroll at right tip of neck (x=24..27, y=7..12)
  put(px, w, h, 25, 7, gold[0])
  put(px, w, h, 26, 7, gold[0])
  put(px, w, h, 25, 8, gold[5])
  put(px, w, h, 26, 8, gold[4])
  put(px, w, h, 27, 9, gold[0])
  put(px, w, h, 26, 9, gold[3])
  put(px, w, h, 26, 10, gold[1])
  put(px, w, h, 27, 10, gold[0])

  return img


def draw_tilting_saddle():
  w, h = 48, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  chestnut = P["floorwood"]
  wood = P["wood"]
  darkwood = P["darkwood"]
  red = P["red"]
  gold = P["yellow"]
  kuro = P["kuro"]
  steel = P["steel"]
  shd = P["ink"]

  # 1. Ground contact shadow under rockers
  fill_ellipse(px, w, h, 24, 29, 19, 2.2, shd[0])
  fill_ellipse(px, w, h, 24, 29, 15, 1.4, shd[1])

  # Helper to draw a curved rocker at vertical offset dy_off
  def draw_rocker(dy_off, is_far):
    ramp = darkwood if is_far else wood
    for x in range(4, 44):
      # Parabolic upward curve at ends
      dist = abs(x - 24)
      curve = int((dist * dist) / 48)
      ry = 26 - curve + dy_off
      # Outline
      for y in range(ry - 1, ry + 4):
        put(px, w, h, x, y, ramp[0])
      # 3/4 top edge of rocker blade
      put(
          px,
          w,
          h,
          x,
          ry,
          ramp[5] if (not is_far and x < 30) else ramp[4 if not is_far else 3],
      )
      # Front face of rocker blade
      put(px, w, h, x, ry + 1, ramp[3 if not is_far else 2])
      put(px, w, h, x, ry + 2, ramp[2 if not is_far else 1])
    # Rounded scroll tips of rocker
    for tip_x in (3, 44):
      ty = 26 - int((20 * 20) / 48) + dy_off
      fill_rect(px, w, h, tip_x - 1, ty - 2, tip_x + 1, ty + 1, ramp[0])
      put(px, w, h, tip_x, ty - 1, ramp[4])
      put(px, w, h, tip_x, ty, ramp[2])

  # 2. Far rocker (shifted up for 3/4 depth)
  draw_rocker(-4, is_far=True)

  # Transverse stretcher bars connecting far rocker and near rocker in 3/4 perspective
  for bx in (12, 35):
    for step in range(5):
      sx = bx + step // 2
      sy = 22 + step
      fill_rect(px, w, h, sx - 2, sy - 1, sx + 2, sy + 1, wood[0])
      put(px, w, h, sx - 1, sy, wood[4])
      put(px, w, h, sx, sy, wood[5])
      put(px, w, h, sx + 1, sy, wood[3])

  # 3. Angled wooden legs (4 legs: 2 far, 2 near)
  # Far legs
  for lx, top_x in [(13, 16), (35, 32)]:
    for i in range(8):
      t = i / 7.0
      cx = int(round(lx + (top_x - lx) * t))
      cy = 22 - i
      fill_rect(px, w, h, cx - 2, cy, cx + 2, cy, darkwood[0])
      put(px, w, h, cx - 1, cy, darkwood[3])
      put(px, w, h, cx, cy, darkwood[2])
      put(px, w, h, cx + 1, cy, darkwood[1])

  # 4. Carved Chestnut Practice Horse Body (3/4 top-down barrel torso + neck + head)
  # Horse faces left: head at x=6..15, y=3..13; neck at x=12..20, y=6..18; torso at x=14..39, y=10..21
  # Draw dark outline shell first
  # Torso barrel
  for y in range(10, 22):
    for x in range(13, 40):
      # Rounded barrel corner cuts
      if (y == 10 or y == 21) and (x < 16 or x > 37):
        continue
      if (y == 11 or y == 20) and (x < 14 or x > 38):
        continue
      put(px, w, h, x, y, chestnut[0])

  # Torso interior: 3/4 top plane (y=11..15) and front face (y=16..20)
  for y in range(11, 21):
    for x in range(14, 39):
      if (y == 11 or y == 20) and (x < 16 or x > 37):
        continue
      if y <= 12:
        c = chestnut[5] if x < 33 else chestnut[4]
      elif y <= 15:
        # Broad 3/4 top back plane
        c = chestnut[4] if x < 34 else chestnut[3]
      elif y == 16:
        # Highlighted shoulder/flank ridge
        c = chestnut[4] if x < 24 else chestnut[3]
      elif y <= 18:
        # Front vertical flank face with carved wood grain
        c = chestnut[3] if (x + y) % 5 != 0 else chestnut[2]
      else:
        # Lower belly underside shade
        c = chestnut[1] if x > 18 else chestnut[2]
      put(px, w, h, x, y, c)

  # Carved wooden tail block on right (x=38..44, y=11..20)
  for y in range(11, 21):
    t = (y - 11) // 2
    x0 = 38 + t // 2
    x1 = 42 + min(2, t)
    for x in range(x0, x1 + 1):
      if x == x0 or x == x1 or y == 11 or y == 20:
        put(px, w, h, x, y, darkwood[0])
      elif y <= 14:
        put(px, w, h, x, y, darkwood[5] if x == x0 + 1 else darkwood[4])
      else:
        put(px, w, h, x, y, darkwood[3] if x < x1 - 1 else darkwood[2])

  # Near legs (overlapping lower torso and connecting down to near rocker)
  for lx, top_x in [(14, 17), (36, 33)]:
    for i in range(9):
      t = i / 8.0
      cx = int(round(lx + (top_x - lx) * t))
      cy = 26 - i
      fill_rect(px, w, h, cx - 2, cy, cx + 2, cy, chestnut[0])
      put(px, w, h, cx - 1, cy, chestnut[4])
      put(px, w, h, cx, cy, chestnut[3])
      put(px, w, h, cx + 1, cy, chestnut[2])
    # Iron bracket bolts at leg top
    put(px, w, h, top_x, 18, steel[4])
    put(px, w, h, top_x, 19, steel[1])

  # Near rocker (in front of legs)
  draw_rocker(0, is_far=False)

  # 5. Carved Chestnut Neck & Angular Wooden Head (left side, x=5..20, y=2..17)
  # Neck rises from x=13..20, y=16 up to x=9..16, y=5
  for y in range(5, 18):
    t = (y - 5) / 12.0
    nx0 = int(round(9 + 3 * t))
    nx1 = int(round(16 + 4 * t))
    for x in range(nx0, nx1 + 1):
      if x == nx0 or x == nx1 or y == 5:
        put(px, w, h, x, y, chestnut[0])
      elif x <= nx0 + 2:
        # 3/4 top-left crest plane of neck
        put(px, w, h, x, y, chestnut[5] if x == nx0 + 1 else chestnut[4])
      elif x < nx1 - 1:
        put(px, w, h, x, y, chestnut[3])
      else:
        put(px, w, h, x, y, chestnut[2])

  # Carved Head (x=5..15, y=3..11) with 3/4 top forehead bridge & snout
  for y in range(4, 12):
    hx0 = 5 if y >= 6 else (7 if y == 5 else 9)
    hx1 = 15 if y <= 9 else 13
    for x in range(hx0, hx1 + 1):
      if x == hx0 or x == hx1 or y == 4 or y == 11:
        put(px, w, h, x, y, chestnut[0])
      elif y <= 6 or x <= hx0 + 2:
        # Top bridge of nose & forehead (3/4 top light)
        put(px, w, h, x, y, chestnut[5] if y == 5 else chestnut[4])
      elif y <= 9:
        put(px, w, h, x, y, chestnut[3])
      else:
        put(px, w, h, x, y, chestnut[1])

  # Carved wooden ears (x=11..15, y=1..4)
  fill_rect(px, w, h, 11, 2, 12, 4, chestnut[0])
  put(px, w, h, 11, 3, chestnut[4])
  fill_rect(px, w, h, 14, 1, 15, 4, chestnut[0])
  put(px, w, h, 14, 2, chestnut[5])
  put(px, w, h, 14, 3, chestnut[3])

  # Painted eye & bridle strap + brass bit on head
  put(px, w, h, 10, 7, kuro[0])
  put(px, w, h, 10, 6, gold[4])
  # Red leather headstall strap
  for y in range(5, 10):
    put(px, w, h, 8, y, red[3])
    put(px, w, h, 12, y, red[2])
  for x in range(8, 13):
    put(px, w, h, x, 8, red[3])
  put(px, w, h, 7, 9, gold[4])  # Brass bit ring

  # 6. Stepped Black Mane down its near shoulder (distinctive pixel-stepped blocks from poll down neck & across near shoulder)
  # Steps progress from (13, 3) down-right to (21, 19) across the near shoulder
  mane_steps = [
      (13, 3, 3, 2),
      (14, 5, 3, 2),
      (15, 7, 3, 2),
      (16, 9, 3, 2),
      (17, 11, 3, 2),
      (18, 13, 3, 3),
      (19, 15, 3, 3),
      (20, 17, 3, 3),
  ]
  for mx, my, mw, mh in mane_steps:
    fill_rect(px, w, h, mx - 1, my - 1, mx + mw, my + mh, kuro[0])
    for yy in range(my, my + mh):
      for xx in range(mx, mx + mw):
        if yy == my:
          # Top step edge highlight (3/4 top plane of each carved mane step)
          put(px, w, h, xx, yy, kuro[4] if xx < mx + mw - 1 else kuro[3])
        elif xx == mx:
          put(px, w, h, xx, yy, kuro[3])
        else:
          put(px, w, h, xx, yy, kuro[1] if yy == my + mh - 1 else kuro[2])

  # 7. Red Tilting Saddle on its back (high pommel & cantle, 3/4 top seat + draped near skirt + stirrup)
  # Saddle spans x=21..34, y=7..19
  # High front pommel (x=21..24, y=7..14) and high rear cantle (x=31..34, y=7..14)
  # Draw dark red outline
  for y in range(8, 19):
    for x in range(21, 35):
      if y == 8 and (24 < x < 31):
        continue
      if y == 9 and (25 < x < 30):
        continue
      if y >= 17 and (x < 23 or x > 32):
        continue
      put(px, w, h, x, y, red[0])

  # Saddle interior: 3/4 top seat plane (y=9..13) + side skirt (y=14..17)
  for y in range(9, 18):
    for x in range(22, 34):
      if y == 9 and (24 < x < 31):
        continue
      if y >= 17 and (x < 24 or x > 31):
        continue
      if x in (22, 23) and y <= 13:
        # Raised front pommel guard
        c = red[5] if y <= 10 else red[4]
      elif x in (32, 33) and y <= 13:
        # Raised rear tilting cantle
        c = red[4] if y <= 10 else red[3]
      elif y <= 13:
        # Deep 3/4 top seat cushion
        c = red[4] if y <= 11 else red[3]
      elif y <= 15:
        # Near saddle flap/skirt
        c = red[3] if x < 29 else red[2]
      else:
        c = red[2] if x < 28 else red[1]
      put(px, w, h, x, y, c)

  # Gold trim along saddle rim & girth strap + steel stirrup on near side
  for x in range(23, 33):
    put(px, w, h, x, 17, gold[4] if x < 28 else gold[3])
  put(px, w, h, 22, 9, gold[4])
  put(px, w, h, 33, 9, gold[3])

  # Leather girth & stirrup leather hanging down at x=26..28, y=15..22
  for y in range(14, 21):
    put(px, w, h, 27, y, darkwood[1])
  # Steel stirrup iron
  fill_rect(px, w, h, 26, 20, 28, 22, steel[0])
  put(px, w, h, 26, 20, steel[5])
  put(px, w, h, 27, 21, steel[4])
  put(px, w, h, 28, 21, steel[3])

  return img


def draw_cradle():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  walnut = P["wood"]
  dark = P["darkwood"]
  cedar = P["cedar"]
  cream = P["cream"]
  gold = P["yellow"]
  shd = P["ink"]

  # 1. Ground contact shadow under rockers
  fill_ellipse(px, w, h, 16, 29, 13, 2.2, shd[0])
  fill_ellipse(px, w, h, 16, 29, 10, 1.4, shd[1])

  # 2. Crescent Rockers (two rockers at left/head and right/foot, curving up into scrolled tips)
  # In 3/4 view, the cradle runs left-to-right; the crescent rockers span front-to-back or along the base with upturned crescent horns at ends (x=2..29, y=23..29)
  for rx0, rx1, y_off, is_far in [(4, 27, -3, True), (2, 29, 0, False)]:
    ramp = dark if is_far else walnut
    for x in range(rx0, rx1 + 1):
      dist = abs(x - 15.5)
      curve = int((dist * dist) / 36)
      ry = 27 - curve + y_off
      for y in range(ry - 1, ry + 3):
        put(px, w, h, x, y, ramp[0])
      # 3/4 top edge of crescent rocker
      put(px, w, h, x, ry, ramp[5 if not is_far else 3])
      # Front face of crescent rocker
      put(px, w, h, x, ry + 1, ramp[3 if not is_far else 2])
    # Upturned crescent moon tips at ends of near rocker
    if not is_far:
      for tx, d_sign in [(2, -1), (29, 1)]:
        fill_rect(px, w, h, tx - 1, 21, tx + 1, 24, walnut[0])
        put(px, w, h, tx, 21, gold[4])  # Gilt tip finial
        put(px, w, h, tx, 22, walnut[5])
        put(px, w, h, tx, 23, walnut[3])

  # Rocker support posts connecting cradle bottom to near rocker (at x=8..10 and x=21..23)
  for px0 in (8, 21):
    fill_rect(px, w, h, px0, 23, px0 + 3, 27, walnut[0])
    fill_rect(px, w, h, px0 + 1, 24, px0 + 2, 26, walnut[3])
    put(px, w, h, px0 + 1, 24, walnut[4])

  # 3. Walnut Cradle Body in 3/4 Top-Down View
  # High scalloped headboard on left (x=3..12, y=3..23)
  # Open interior bedding & cream bolster visible from above (x=7..26, y=8..16)
  # Near side panel in front (x=5..27, y=15..24) with a gilt crescent moon emblem
  # Footboard on right (x=24..28, y=9..23)

  # 3a. Far back wall of cradle (behind bedding, x=8..26, y=7..13)
  fill_rect(px, w, h, 8, 7, 26, 13, walnut[0])
  for y in range(8, 13):
    for x in range(9, 26):
      if y == 8:
        put(px, w, h, x, y, walnut[5])  # Top rim of far wall
      else:
        put(px, w, h, x, y, dark[3] if y == 9 else dark[2])

  # 3b. Interior mattress / quilt (3/4 top plane inside the cradle: x=8..25, y=10..17)
  for y in range(10, 17):
    for x in range(8, 26):
      if y == 10:
        c = cream[2]
      elif y <= 13:
        c = cream[4] if (x + y) % 3 != 0 else cream[3]
      else:
        c = cream[5] if x < 21 else cream[4]
      put(px, w, h, x, y, c)

  # 3c. Cream Bolster tucked beneath the high scalloped headboard (x=8..15, y=9..16)
  # Plump cylindrical pillow in 3/4 perspective
  fill_rect(px, w, h, 8, 9, 15, 16, cream[0])
  for y in range(10, 16):
    for x in range(9, 15):
      if y == 10 and x in (9, 14):
        put(px, w, h, x, y, cream[1])
      elif y <= 12:
        # Bright top surface of bolster catching top-left light
        put(px, w, h, x, y, cream[6] if x <= 12 else cream[5])
      elif y <= 14:
        put(px, w, h, x, y, cream[5] if x <= 11 else cream[4])
      else:
        put(px, w, h, x, y, cream[3] if x <= 11 else cream[2])
  # Gilt/embroidered tassel button at near end of bolster
  put(px, w, h, 11, 14, gold[4])
  put(px, w, h, 12, 14, gold[3])

  # 3d. High Scalloped Headboard / Hood on Left (x=3..12, y=2..22)
  # Three scalloped arches along the top rim (3/4 top canopy hood + carved side wall)
  for y in range(3, 23):
    # Scalloped top profile across x=3..12
    for x in range(3, 13):
      top_y = 3
      if x in (3, 12):
        top_y = 6
      elif x in (4, 8, 11):
        top_y = 4
      else:
        top_y = 3
      # Arched cutaway on right side of hood (x >= 9 and y >= 10) so bolster is clearly visible tucked underneath
      if x >= 10 and y >= 9:
        continue
      if x == 9 and y >= 11:
        continue
      if y < top_y:
        continue

      if (
          y == top_y
          or x == 3
          or (x == 12 and y < 9)
          or (x == 9 and y >= 9)
          or (y == 9 and x >= 9)
          or y == 22
      ):
        put(px, w, h, x, y, walnut[0])
      elif y <= top_y + 2:
        # 3/4 top plane of scalloped hood with carved wave scallops
        put(px, w, h, x, y, walnut[6] if y == top_y + 1 else walnut[5])
      elif y == top_y + 3:
        put(px, w, h, x, y, cedar[4])  # Scallop trim molding
      else:
        # Front/left carved walnut face of headboard
        if x in (5, 7) and 9 <= y <= 19:
          put(px, w, h, x, y, walnut[2])  # Recessed panel fluting
        else:
          put(px, w, h, x, y, walnut[4] if x < 7 else walnut[3])

  # Gold finial bead on the center scallop peak
  put(px, w, h, 6, 2, gold[0])
  put(px, w, h, 7, 2, gold[0])
  put(px, w, h, 6, 3, gold[5])
  put(px, w, h, 7, 3, gold[4])

  # 3e. Right Footboard (x=24..28, y=9..23) in 3/4 view
  for y in range(9, 24):
    for x in range(24, 29):
      if y == 9 and x in (24, 28):
        continue
      if (
          y == 9
          or (y == 10 and x in (24, 28))
          or x == 24
          or x == 28
          or y == 23
      ):
        put(px, w, h, x, y, walnut[0])
      elif y <= 11:
        put(px, w, h, x, y, walnut[5])  # 3/4 top rim of footboard
      else:
        put(px, w, h, x, y, walnut[3] if x < 27 else walnut[2])

  # 3f. Near Side Wall of Walnut Cradle (x=5..26, y=14..24)
  for y in range(14, 25):
    for x in range(5, 27):
      # Slightly curved top rail dipping in center (y=14 at ends, y=15 in middle)
      rail_y = 14 if (x < 9 or x > 22) else 15
      if y < rail_y:
        continue
      if y == rail_y or y == 24 or x == 5 or x == 26:
        put(px, w, h, x, y, walnut[0])
      elif y == rail_y + 1:
        # 3/4 top bevel of near rail
        put(px, w, h, x, y, walnut[6] if x < 18 else walnut[5])
      elif y == 23:
        # Bottom base molding
        put(px, w, h, x, y, walnut[2] if x < 16 else walnut[1])
      else:
        # Recessed walnut side panel
        if 8 <= x <= 23 and rail_y + 2 <= y <= 22:
          if x == 8 or y == rail_y + 2:
            put(px, w, h, x, y, walnut[1])  # Inner shadow of recessed panel
          elif x == 23 or y == 22:
            put(px, w, h, x, y, walnut[4])  # Bottom/right lip highlight
          else:
            put(px, w, h, x, y, walnut[3] if x < 18 else walnut[2])
        else:
          put(px, w, h, x, y, walnut[4] if x < 16 else walnut[3])

  # 4. Gilt Moon on the near side (crescent moon emblem centered at x=15..19, y=17..22)
  moon_pixels = [
      (16, 17, gold[5]),
      (17, 17, gold[4]),
      (15, 18, gold[5]),
      (16, 18, gold[4]),
      (14, 19, gold[5]),
      (15, 19, gold[4]),
      (14, 20, gold[4]),
      (15, 20, gold[3]),
      (15, 21, gold[4]),
      (16, 21, gold[3]),
      (16, 22, gold[3]),
      (17, 22, gold[2]),
      (18, 21, gold[4]),
  ]
  # Dark outline around gilt moon inside the walnut panel
  for mx, my, _ in moon_pixels:
    for dy in (-1, 0, 1):
      for dx in (-1, 0, 1):
        if 9 <= mx + dx <= 22 and 17 <= my + dy <= 22:
          put(px, w, h, mx + dx, my + dy, walnut[0])
  for mx, my, mc in moon_pixels:
    put(px, w, h, mx, my, mc)

  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-court-harp", (32, 48), draw_harp()),
      ("fa-tilting-saddle", (48, 32), draw_tilting_saddle()),
      ("fa-court-cradle", (32, 32), draw_cradle()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_image(img, expected_size, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
  main()