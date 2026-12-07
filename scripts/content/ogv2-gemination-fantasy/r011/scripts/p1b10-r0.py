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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_HEX.items()
}
VALID_RGB = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def put(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put(img, x, y, color)


def hline(img, x0, x1, y, color):
  for x in range(x0, x1 + 1):
    put(img, x, y, color)


def vline(img, x, y0, y1, color):
  for y in range(y0, y1 + 1):
    put(img, x, y, color)


def draw_box_34(
    img, x0, y0, w, top_h, front_h, ramp, right_w=0, has_highlight=True
):
  """Draws a 3/4 top-down box with top plane, front plane, and optional right side bevel."""
  x1 = x0 + w - 1
  y_mid = y0 + top_h
  y1 = y_mid + front_h - 1

  # Outlines in ramp[0]
  rect(img, x0, y0, x1, y1, ramp[0])

  # Top face interior (ramp[4] base, ramp[5] top/left highlight, ramp[3] right/bottom edge)
  if w > 2 and top_h > 1:
    rect(img, x0 + 1, y0 + 1, x1 - 1, y_mid - 1, ramp[4])
    if has_highlight:
      hline(img, x0 + 1, x1 - 1, y0 + 1, ramp[5])
      vline(img, x0 + 1, y0 + 1, y_mid - 1, ramp[5])
    if top_h > 2:
      hline(img, x0 + 1, x1 - 1, y_mid - 1, ramp[3])

  # Ridge line between top and front face
  if w > 2:
    hline(img, x0 + 1, x1 - 1, y_mid, ramp[5] if has_highlight else ramp[4])
    put(img, x1 - 1, y_mid, ramp[3])

  # Front face interior
  if w > 2 and front_h > 1:
    rect(img, x0 + 1, y_mid + 1, x1 - 1, y1 - 1, ramp[2])
    if front_h > 2:
      hline(img, x0 + 1, x1 - 1, y_mid + 1, ramp[3])
      hline(img, x0 + 1, x1 - 1, y1 - 1, ramp[1])
    vline(img, x0 + 1, y_mid + 1, y1 - 1, ramp[3])
    if right_w > 0:
      for rx in range(x1 - right_w, x1):
        vline(img, rx, y0 + 1, y_mid - 1, ramp[3])
        vline(img, rx, y_mid + 1, y1 - 1, ramp[1])


def make_tilt_hammer():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  ink = P["ink"]
  wood = P["wood"]
  cedar = P["cedar"]
  steel = P["steel"]
  kuro = P["kuro"]
  stone = P["stone"]
  yellow = P["yellow"]

  # 1. Soft opaque contact shadows on ground
  rect(img, 2, 27, 45, 29, ink[0])
  rect(img, 3, 26, 44, 30, ink[0])
  hline(img, 4, 18, 30, ink[1])
  hline(img, 21, 43, 30, ink[1])

  # 2. Heavy timber foundation sleepers along bottom right & center (x=18..45, y=22..29)
  draw_box_34(img, 18, 22, 28, 3, 5, wood, right_w=2)
  # Wood grain on sleeper
  hline(img, 20, 42, 23, wood[3])
  hline(img, 22, 43, 26, wood[1])
  put(img, 25, 26, wood[3])
  put(img, 36, 27, wood[1])

  # 3. Squat striking block (anvil base + iron block) under the hammer head on left (x=3..17)
  # Stone/timber base block (x=3..17, y=20..29)
  draw_box_34(img, 3, 20, 15, 3, 7, stone, right_w=2)
  # Chiseled texture on stone base
  put(img, 5, 24, stone[3])
  put(img, 6, 24, stone[3])
  put(img, 11, 25, stone[1])
  put(img, 12, 25, stone[1])
  hline(img, 4, 15, 22, stone[4])

  # Squat iron striking anvil block resting on stone base (x=5..15, y=15..21)
  draw_box_34(img, 5, 15, 11, 3, 4, kuro, right_w=2)
  # Specular wear on striking face
  hline(img, 6, 13, 16, steel[5])
  hline(img, 7, 12, 17, steel[4])

  # 4. Far upright cheek post of pivot stand (x=23..30, y=5..22)
  draw_box_34(img, 23, 5, 8, 3, 14, wood, right_w=2, has_highlight=False)

  # 5. Drive wheel / cam mechanism at far right end of beam (x=36..44, y=10..24)
  draw_box_34(img, 37, 11, 7, 4, 9, wood, right_w=2)
  # Iron reinforcement ring & cams on wheel
  vline(img, 38, 12, 22, kuro[2])
  vline(img, 39, 12, 22, kuro[4])
  put(img, 36, 15, kuro[3])
  put(img, 36, 16, kuro[1])
  put(img, 36, 20, kuro[2])

  # 6. Heavy Oak Beam dipping slightly toward the left hammer head
  # We draw it in 3 segments stepping down by 1px to the left for a natural dip
  # Right segment of beam (x=28..41, y=10..17)
  draw_box_34(img, 28, 10, 14, 3, 5, cedar, right_w=2)
  # Middle segment of beam (x=17..29, y=10..17)
  draw_box_34(img, 17, 10, 13, 3, 5, cedar, right_w=1)
  # Left segment dipping down 1px into head (x=11..18, y=11..18)
  draw_box_34(img, 11, 11, 8, 3, 5, cedar, right_w=1)

  # Clean continuous join along the oak beam & add oak wood grain
  for x in range(12, 40):
    y_off = 1 if x < 18 else 0
    put(img, x, 10 + y_off, cedar[0])
    put(img, x, 11 + y_off, cedar[5])
    put(img, x, 12 + y_off, cedar[4])
    put(img, x, 13 + y_off, cedar[6] if x % 5 != 0 else cedar[4])
    put(img, x, 14 + y_off, cedar[3])
    put(img, x, 15 + y_off, cedar[2])
    put(img, x, 16 + y_off, cedar[1])
    put(img, x, 17 + y_off, cedar[0])

  # Iron clamping bands strapping the oak beam
  for bx in [15, 16, 33, 34]:
    y_off = 1 if bx < 18 else 0
    put(img, bx, 10 + y_off, steel[0])
    put(img, bx, 11 + y_off, steel[5])
    put(img, bx, 12 + y_off, steel[4])
    put(img, bx, 13 + y_off, steel[5])
    put(img, bx, 14 + y_off, steel[3])
    put(img, bx, 15 + y_off, steel[2])
    put(img, bx, 16 + y_off, steel[1])
    put(img, bx, 17 + y_off, steel[0])

  # 7. Heavy Square Iron Head dipping from the left end of the oak beam (x=4..14, y=6..17)
  draw_box_34(img, 4, 6, 11, 4, 7, steel, right_w=2)
  # Extra bevels, rivets, and heavy iron mass details on hammer head
  rect(img, 5, 7, 12, 9, steel[4])
  hline(img, 5, 12, 7, steel[6])
  vline(img, 5, 7, 9, steel[5])
  hline(img, 5, 12, 10, steel[6])
  rect(img, 5, 11, 11, 15, steel[3])
  rect(img, 12, 11, 13, 15, steel[1])
  hline(img, 5, 12, 15, steel[1])
  # Top oak tenon wedged inside iron hammer collar
  rect(img, 7, 7, 10, 8, cedar[3])
  put(img, 8, 7, steel[4])  # iron wedge pin
  put(img, 9, 7, steel[4])
  # Lower tapered striking nose just above the anvil block (y=16..17)
  hline(img, 6, 12, 16, steel[1])
  hline(img, 6, 12, 17, steel[0])
  put(img, 7, 16, steel[3])
  put(img, 8, 16, steel[4])

  # 8. Near upright cheek post (x=21..28, y=8..25)
  draw_box_34(img, 21, 8, 8, 3, 14, wood, right_w=2)
  # Vertical wood grain on near cheek post
  vline(img, 23, 12, 23, wood[4])
  vline(img, 25, 12, 23, wood[1])

  # 9. Brass Pivot bearing & trunnion plate on the near cheek (x=21..28, y=12..18)
  # Brass mounting flange plate
  rect(img, 21, 12, 27, 18, yellow[0])
  rect(img, 22, 13, 26, 17, yellow[2])
  hline(img, 22, 26, 13, yellow[4])
  vline(img, 22, 13, 17, yellow[3])
  # Corner bolts on brass plate
  put(img, 22, 13, yellow[5])
  put(img, 26, 13, yellow[3])
  put(img, 22, 17, yellow[3])
  put(img, 26, 17, yellow[1])
  # Protruding cylindrical brass trunnion pin & cap in center
  rect(img, 23, 14, 25, 16, yellow[4])
  put(img, 23, 14, yellow[5])
  put(img, 24, 14, yellow[5])
  put(img, 25, 16, yellow[1])
  put(img, 24, 16, yellow[2])

  return img


def make_crucible_cradle():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  ink = P["ink"]
  kuro = P["kuro"]
  steel = P["steel"]
  orange = P["orange"]
  yellow = P["yellow"]
  red = P["red"]

  # 1. Soft opaque contact shadow under cradle and crucible
  rect(img, 3, 26, 28, 29, ink[0])
  rect(img, 5, 25, 26, 30, ink[0])
  hline(img, 7, 24, 30, ink[1])

  # 2. Low Iron Cradle back frame & side rails
  # Left side rail of cradle (x=3..6, y=14..27)
  draw_box_34(img, 3, 14, 4, 3, 10, steel, right_w=1)
  # Right side rail of cradle (x=25..28, y=14..27)
  draw_box_34(img, 25, 14, 4, 3, 10, steel, right_w=1)
  # Side trunnion handles sticking out left and right (x=1..3 and x=28..30, y=17..20)
  rect(img, 1, 17, 3, 20, steel[0])
  hline(img, 2, 3, 18, steel[4])
  hline(img, 2, 3, 19, steel[2])
  rect(img, 28, 17, 30, 20, steel[0])
  hline(img, 28, 29, 18, steel[3])
  hline(img, 28, 29, 19, steel[1])

  # Cradle feet pads at bottom (x=3..7, x=24..28, y=26..28)
  rect(img, 2, 26, 7, 28, steel[0])
  hline(img, 3, 6, 27, steel[3])
  rect(img, 24, 26, 29, 28, steel[0])
  hline(img, 25, 28, 27, steel[2])

  # Back crossbar of cradle (behind crucible, y=13..16)
  rect(img, 6, 13, 25, 16, steel[0])
  hline(img, 7, 24, 14, steel[3])
  hline(img, 7, 24, 15, steel[1])

  # 3. Thick Black Clay Crucible Body (x=6..25, y=3..27)
  # Draw rounded heavy barrel tapering slightly toward bottom
  for y in range(4, 27):
    if y < 7:
      dx = 7 - y
    elif y > 22:
      dx = y - 21
    else:
      dx = 0
    x_left = 6 + dx
    x_right = 25 - dx
    put(img, x_left, y, kuro[0])
    put(img, x_right, y, kuro[0])
    for x in range(x_left + 1, x_right):
      if y == 4:
        put(img, x, y, kuro[0])
      elif x < x_left + 4:
        put(img, x, y, kuro[3])
      elif x < x_left + 8:
        put(img, x, y, kuro[4] if (x + y) % 3 != 0 else kuro[3])
      elif x < x_right - 4:
        put(img, x, y, kuro[2])
      else:
        put(img, x, y, kuro[1])

  # Bottom outline of crucible belly
  hline(img, 10, 21, 26, kuro[0])
  # Warm orange under-glow reflected on crucible belly just below the pouring lip
  hline(img, 13, 18, 17, orange[1])
  hline(img, 14, 17, 18, orange[0])

  # 4. Top-down 3/4 Oval Mouth of Thick Black Clay Crucible (tilted forward, y=3..15, x=6..25)
  cx, cy = 15.5, 9.0
  rx_out, ry_out = 9.5, 5.8
  rx_in, ry_in = 6.8, 3.8

  for y in range(2, 17):
    for x in range(5, 27):
      dist_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
      dist_in = ((x - cx) / rx_in) ** 2 + ((y - (cy + 0.3)) / ry_in) ** 2
      if dist_out <= 1.0:
        if dist_out > 0.82:
          # Outer rim outline
          put(img, x, y, kuro[0])
        elif dist_in > 1.0:
          # Thick black clay rim wall
          if y < cy and x < cx:
            put(img, x, y, kuro[5])
          elif y < cy or x < cx:
            put(img, x, y, kuro[4])
          else:
            put(img, x, y, kuro[3])
        else:
          # Inside mouth: inner clay wall at very top edge, glowing orange pool below
          if y <= 6:
            put(img, x, y, orange[1] if y == 6 else kuro[1])
          else:
            # Molten orange pool inside oval mouth
            pool_d = ((x - cx) / 5.5) ** 2 + ((y - (cy + 1.0)) / 2.8) ** 2
            if pool_d < 0.25:
              put(img, x, y, yellow[5])
            elif pool_d < 0.55:
              put(img, x, y, orange[5])
            elif pool_d < 0.85:
              put(img, x, y, orange[4])
            else:
              put(img, x, y, orange[3])

  # 5. Low Iron Cradle Front Crossbar (x=5..26, y=18..22)
  draw_box_34(img, 5, 18, 22, 2, 3, steel, right_w=2)
  # Heavy rivets joining front crossbar to side rails
  put(img, 6, 20, steel[5])
  put(img, 25, 20, steel[4])

  # 6. Deep Pouring Lip projecting forward from front rim over the front crossbar (x=12..19, y=12..20)
  for y in range(12, 21):
    half_w = 4 if y < 16 else (3 if y < 19 else 2)
    x_l = 16 - half_w
    x_r = 15 + half_w
    put(img, x_l, y, kuro[0])
    put(img, x_r, y, kuro[0])
    # Clay side cheeks of the deep pouring spout
    put(img, x_l + 1, y, kuro[5] if y < 17 else kuro[4])
    put(img, x_r - 1, y, kuro[3] if y < 17 else kuro[2])
    # Deep molten channel inside the pouring lip
    for x in range(x_l + 2, x_r - 1):
      if y < 18:
        put(img, x, y, orange[5] if x == 15 else orange[4])
      elif y == 18:
        put(img, x, y, orange[3])
      elif y == 19:
        put(img, x, y, kuro[4])
      else:
        put(img, x, y, kuro[0])
  hline(img, 14, 17, 20, kuro[0])
  # Bright molten trickle highlight in the spout channel
  put(img, 15, 14, yellow[5])
  put(img, 15, 15, yellow[4])
  put(img, 15, 16, orange[5])

  return img


def draw_single_mold_box(img, x0, y0, is_right_half=False):
  """Draws one 21x24 iron molding flask (x0..x0+20, y0..y0+23) with thick ochre sand"""

  # Top face: y0..y0+14 (15px tall ~ 62% with perspective, or y0..y0+13 top face + y0+14..y0+22 front face)
  # Let's make top plane y0..y0+12 (13px = 42% of total sprite height) and front face y0+13..y0+22 (10px)
  kuro = P["kuro"]
  steel = P["steel"]
  yellow = P["yellow"]
  orange = P["orange"]

  w = 21
  x1 = x0 + w - 1
  y_top = y0
  y_mid = y0 + 13
  y_bot = y0 + 22

  # 1. Black Iron Flask Box (top rim + front face)
  rect(img, x0, y_top, x1, y_bot, kuro[0])

  # Outer iron flask walls around top plane
  rect(img, x0 + 1, y_top + 1, x1 - 1, y_mid - 1, kuro[3])
  hline(img, x0 + 1, x1 - 1, y_top + 1, kuro[5])
  vline(img, x0 + 1, y_top + 1, y_mid - 1, kuro[4])

  # 2. Thick Ochre Sand Mold filling the top plane (x0+2..x1-2, y_top+2..y_mid-1)
  sx0, sy0 = x0 + 2, y_top + 2
  sx1, sy1 = x1 - 2, y_mid - 1
  rect(img, sx0, sy0, sx1, sy1, yellow[3])
  # Top-left bright sand edge and bottom-right shaded sand edge
  hline(img, sx0, sx1, sy0, yellow[4])
  vline(img, sx0, sy0, sy1, yellow[4])
  hline(img, sx0, sx1, sy1, yellow[2])
  vline(img, sx1, sy0, sy1, yellow[2])

  # Granular ochre sand speckles
  for sy in range(sy0 + 1, sy1):
    for sx in range(sx0 + 1, sx1):
      if (sx * 3 + sy * 5) % 7 == 0:
        put(img, sx, sy, yellow[4])
      elif (sx * 7 + sy * 3) % 11 == 0:
        put(img, sx, sy, yellow[2])

  # Corner alignment pins/holes on iron flask rim
  put(img, x0 + 1, y_top + 1, steel[6])
  put(img, x1 - 1, y_top + 1, kuro[1])
  put(img, x0 + 1, y_mid - 1, steel[5])
  put(img, x1 - 1, y_mid - 1, kuro[1])

  # 3. Gear-shaped hollow impressed into the upper ochre sand face
  # Center of gear cavity:
  gcx = x0 + 10
  gcy = y_top + 7

  # Gear outer teeth (8 cardinal + diagonal teeth around radius)
  teeth_coords = [
      # Top tooth
      (gcx, gcy - 4),
      (gcx - 1, gcy - 4),
      (gcx + 1, gcy - 4),
      # Bottom tooth
      (gcx, gcy + 4),
      (gcx - 1, gcy + 4),
      (gcx + 1, gcy + 4),
      # Left tooth
      (gcx - 6, gcy),
      (gcx - 5, gcy - 1),
      (gcx - 5, gcy),
      (gcx - 5, gcy + 1),
      # Right tooth
      (gcx + 6, gcy),
      (gcx + 5, gcy - 1),
      (gcx + 5, gcy),
      (gcx + 5, gcy + 1),
      # 4 Diagonal teeth
      (gcx - 4, gcy - 3),
      (gcx - 3, gcy - 3),
      (gcx + 4, gcy - 3),
      (gcx + 3, gcy - 3),
      (gcx - 4, gcy + 3),
      (gcx - 3, gcy + 3),
      (gcx + 4, gcy + 3),
      (gcx + 3, gcy + 3),
  ]

  # Core circular disc of gear cavity
  for dy in range(-3, 4):
    for dx in range(-4, 5):
      if (dx / 4.2) ** 2 + (dy / 3.2) ** 2 <= 1.0:
        teeth_coords.append((gcx + dx, gcy + dy))

  cavity_set = set(teeth_coords)
  for px, py in cavity_set:
    # Light comes from top-left, so top/left inner walls of cavity are in shadow (yellow[0]/orange[1]),
    # while bottom/right inner walls catch light (yellow[2]/orange[3]).
    is_top_wall = (px, py - 1) not in cavity_set
    is_left_wall = (px - 1, py) not in cavity_set
    is_bot_wall = (px, py + 1) not in cavity_set
    is_right_wall = (px + 1, py) not in cavity_set

    if is_top_wall or is_left_wall:
      put(img, px, py, yellow[0])
    elif is_bot_wall or is_right_wall:
      put(img, px, py, orange[2])
    else:
      put(img, px, py, yellow[1])

    # Crisp highlight along bottom-right sand lip outside the cavity
    if is_bot_wall and (px, py + 1) not in cavity_set and py + 1 <= sy1:
      put(img, px, py + 1, yellow[5])

  # Central raised sand hub core pin inside gear cavity
  rect(img, gcx - 1, gcy - 1, gcx + 1, gcy + 1, yellow[3])
  put(img, gcx - 1, gcy - 1, yellow[5])
  put(img, gcx, gcy, yellow[0])  # axle hole in center of core

  # Pouring runner gate channel connecting inner side rim to gear cavity
  if not is_right_half:
    hline(img, gcx + 6, sx1, gcy, yellow[1])
    hline(img, gcx + 6, sx1, gcy - 1, yellow[0])
  else:
    hline(img, sx0, gcx - 6, gcy, yellow[1])
    hline(img, sx0, gcx - 6, gcy - 1, yellow[0])

  # 4. Near iron rim ridge (y = y_mid)
  hline(img, x0 + 1, x1 - 1, y_mid, kuro[5])
  put(img, x1 - 1, y_mid, kuro[3])

  # 5. Black Iron Box Front Face (y_mid+1 .. y_bot-1)
  rect(img, x0 + 1, y_mid + 1, x1 - 1, y_bot - 1, kuro[2])
  hline(img, x0 + 1, x1 - 1, y_mid + 1, kuro[3])
  hline(img, x0 + 1, x1 - 1, y_bot - 1, kuro[1])
  vline(img, x0 + 1, y_mid + 1, y_bot - 1, kuro[3])
  vline(img, x1 - 1, y_mid + 1, y_bot - 1, kuro[1])
  vline(img, x1 - 2, y_mid + 1, y_bot - 1, kuro[1])

  # Recessed iron panel & rivets on front face
  rect(img, x0 + 3, y_mid + 2, x1 - 3, y_bot - 2, kuro[1])
  put(img, x0 + 2, y_mid + 2, kuro[4])
  put(img, x1 - 2, y_mid + 2, kuro[3])

  # 6. Broad Lifting Lugs protruding forward from the near iron rim (x0+5..x0+15, y_mid..y_mid+6)
  lx0, lx1 = x0 + 5, x0 + 15
  ly0, ly1 = y_mid, y_mid + 6
  rect(img, lx0, ly0, lx1, ly1, kuro[0])
  # Top plane of broad lifting lug
  hline(img, lx0 + 1, lx1 - 1, ly0 + 1, steel[5])
  hline(img, lx0 + 1, lx1 - 1, ly0 + 2, kuro[4])
  # Slotted handle grip opening inside the broad lug
  hline(img, lx0 + 3, lx1 - 3, ly0 + 2, kuro[0])
  # Front thick edge of lifting lug
  hline(img, lx0 + 1, lx1 - 1, ly0 + 3, kuro[3])
  hline(img, lx0 + 1, lx1 - 1, ly0 + 4, kuro[2])
  hline(img, lx0 + 1, lx1 - 1, ly0 + 5, kuro[1])
  # Shadow cast by broad lug onto iron box front below it
  hline(img, lx0 + 1, lx1 - 1, ly1 + 1, kuro[0])


def make_split_gear_mold():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  ink = P["ink"]
  kuro = P["kuro"]

  # 1. Soft opaque contact shadows under both side-by-side mold boxes
  rect(img, 1, 25, 46, 29, ink[0])
  rect(img, 2, 24, 23, 30, ink[0])
  rect(img, 24, 24, 45, 30, ink[0])
  hline(img, 4, 21, 30, ink[1])
  hline(img, 26, 43, 30, ink[1])

  # 2. Left open sand mold box (x=2..22, y=4..26)
  draw_single_mold_box(img, 2, 4, is_right_half=False)

  # 3. Right open sand mold box (x=25..45, y=4..26)
  draw_single_mold_box(img, 25, 4, is_right_half=True)

  # 4. Heavy iron hinges/latches joining the two split mold boxes in the middle gap (x=22..25)
  for hy in [7, 14]:
    rect(img, 22, hy, 25, hy + 3, kuro[0])
    hline(img, 22, 25, hy + 1, kuro[4])
    hline(img, 22, 25, hy + 2, kuro[2])

  return img


def verify_sprite(img, expected_size, name):
  if img.mode != "RGBA":
    raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{name}: size must be {expected_size}, got {img.size}"
    )

  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(
            f"{name}: pixel ({x},{y}) has non-binary alpha {a}"
        )
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"{name}: pixel ({x},{y}) RGB {(r,g,b)} not in locked palette"
        )


def main():
  random.seed(42)
  out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-tilt-hammer", (48, 32), make_tilt_hammer()),
      ("fa-crucible-cradle", (32, 32), make_crucible_cradle()),
      ("fa-split-gear-mold", (48, 32), make_split_gear_mold()),
  ]

  for sprite_id, size, img in sprites:
    verify_sprite(img, size, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
  main()