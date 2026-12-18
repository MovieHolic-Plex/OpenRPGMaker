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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, c):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
  for y in range(max(0, y0), min(img.height, y1 + 1)):
    for x in range(max(0, x0), min(img.width, x1 + 1)):
      img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
  if 0 <= y < img.height:
    for x in range(max(0, x0), min(img.width, x1 + 1)):
      img.putpixel((x, y), c)


def vline(img, x, y0, y1, c):
  if 0 <= x < img.width:
    for y in range(max(0, y0), min(img.height, y1 + 1)):
      img.putpixel((x, y), c)


def ellipse_fill(img, cx, cy, rx, ry, c):
  for y in range(int(cy - ry - 1), int(cy + ry + 2)):
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
      if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
        put(img, x, y, c)


def validate_image(img, name):
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")


def draw_trip_hammer():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  st = P["steel"]
  wd = P["wood"]
  cd = P["cedar"]
  dw = P["darkwood"]
  st_stone = P["stone"]
  yw = P["yellow"]
  asph = P["asphalt"]

  # Contact shadow across ground
  ellipse_fill(img, 24, 28, 22, 3, asph[0])
  hline(img, 3, 44, 29, asph[0])
  hline(img, 5, 42, 30, asph[1])

  # Base stone/timber foundation platform (3/4 top-down)
  # Stone anvil bed on left (x: 2..15, y: 18..29)
  rect(img, 2, 18, 15, 28, st_stone[0])
  # Top plane of anvil stone bed (y: 19..22)
  rect(img, 3, 19, 14, 22, st_stone[4])
  hline(img, 3, 14, 19, st_stone[5])
  hline(img, 3, 14, 22, st_stone[3])
  # Front face of stone bed (y: 23..27)
  rect(img, 3, 23, 14, 27, st_stone[2])
  hline(img, 3, 14, 23, st_stone[3])
  hline(img, 3, 14, 27, st_stone[1])
  vline(img, 14, 23, 27, st_stone[1])

  # Heavy timber base sill connecting fulcrum and wheel (x: 15..45, y: 22..28)
  rect(img, 15, 22, 45, 28, dw[0])
  rect(img, 16, 23, 44, 24, dw[4])  # top plane
  hline(img, 16, 44, 23, dw[5])
  rect(img, 16, 25, 44, 27, dw[2])  # front face
  hline(img, 16, 44, 27, dw[1])

  # Iron Anvil sitting on stone bed (x: 4..12, y: 14..21)
  rect(img, 4, 14, 12, 21, st[0])
  rect(img, 5, 15, 11, 17, st[4])  # top plane
  hline(img, 5, 11, 15, st[5])
  rect(img, 5, 18, 11, 20, st[2])  # front face
  hline(img, 5, 11, 20, st[1])

  # Far-side wooden upright cheek behind beam (x: 20..25, y: 6..22)
  rect(img, 20, 6, 25, 22, wd[0])
  rect(img, 21, 7, 24, 9, wd[4])  # top plane
  rect(img, 21, 10, 24, 21, wd[2])  # front face

  # Lobed drive wheel at right end (x: 34..46, y: 5..25)
  # 3/4 view heavy wooden & iron cam wheel with 4 distinct projecting lobes
  # Drum thickness (3/4 top-down cylinder facing viewer, showing left side rim & top curve)
  # Lobes sticking out at N, S, E, W and diagonals
  lobes = [
      (39, 3, 42, 6),  # top lobe
      (39, 22, 42, 25),  # bottom lobe
      (31, 12, 35, 16),  # left lobe (engaging beam tail!)
      (44, 12, 47, 16),  # right lobe
      (33, 6, 36, 9),  # top-left lobe
      (43, 6, 46, 9),  # top-right lobe
      (33, 19, 36, 22),  # bottom-left lobe
      (43, 19, 46, 22),  # bottom-right lobe
  ]
  for lx0, ly0, lx1, ly1 in lobes:
    rect(img, lx0, ly0, lx1, ly1, st[0])
    rect(img, lx0 + 1, ly0 + 1, lx1 - 1, ly1 - 1, st[3])
    put(img, lx0 + 1, ly0 + 1, st[5])

  # Main wheel body (back depth + front face)
  ellipse_fill(img, 40, 14, 6, 8, wd[0])
  ellipse_fill(img, 39, 14, 6, 8, wd[0])
  # Top/left rim depth of wheel
  ellipse_fill(img, 39, 14, 5, 7, wd[4])
  # Front face of wheel
  ellipse_fill(img, 40, 14, 5, 7, wd[3])
  ellipse_fill(img, 40, 14, 4, 5, wd[2])
  # Iron rim band on wheel
  for a in range(0, 360, 10):
    rad = math.radians(a)
    rx = int(round(40 + 5 * math.cos(rad)))
    ry = int(round(14 + 7 * math.sin(rad)))
    put(img, rx, ry, st[2] if a < 180 else st[4])
  # Wheel iron axle hub
  rect(img, 38, 12, 42, 16, st[0])
  rect(img, 39, 13, 41, 14, st[5])
  rect(img, 39, 15, 41, 15, st[3])

  # Thick Oak Beam (x: 11..36, y: 8..17)
  # Outline
  rect(img, 11, 8, 36, 17, wd[0])
  # Top plane of oak beam (y: 9..12 - 4px out of 8px interior = 50% top plane)
  rect(img, 12, 9, 35, 12, cd[4])
  hline(img, 12, 35, 9, cd[6])  # bright top-left edge highlight
  hline(img, 12, 35, 10, cd[5])
  # Wood grain on top plane
  hline(img, 15, 22, 11, cd[3])
  hline(img, 26, 33, 11, cd[3])
  hline(img, 12, 35, 12, cd[3])  # ridge line between top and front planes
  # Front face of oak beam (y: 13..16)
  rect(img, 12, 13, 35, 16, wd[4])
  hline(img, 12, 35, 13, wd[5])
  hline(img, 14, 20, 14, wd[3])
  hline(img, 25, 34, 15, wd[3])
  hline(img, 12, 35, 16, wd[2])

  # Iron wear-plate on right tail of beam (where cam lobes strike)
  rect(img, 32, 8, 36, 17, st[0])
  rect(img, 33, 9, 35, 12, st[4])
  hline(img, 33, 35, 9, st[6])
  rect(img, 33, 13, 35, 16, st[2])

  # Square Iron Hammerhead tipping the left end of the oak beam (x: 3..13, y: 5..19)
  # Heavy block in 3/4 view with iron collar clamping the beam
  rect(img, 3, 5, 13, 19, st[0])
  # Top plane of square hammerhead (y: 6..10)
  rect(img, 4, 6, 12, 10, st[4])
  hline(img, 4, 12, 6, st[6])  # top-left highlight
  vline(img, 4, 6, 10, st[6])
  rect(img, 5, 7, 11, 9, st[5])
  hline(img, 4, 12, 10, st[3])
  # Front face of square hammerhead (y: 11..18)
  rect(img, 4, 11, 12, 18, st[3])
  hline(img, 4, 12, 11, st[5])  # front bevel catchlight
  vline(img, 4, 11, 17, st[4])
  rect(img, 5, 12, 11, 16, st[2])
  vline(img, 12, 11, 18, st[1])  # dark right shade
  hline(img, 4, 12, 18, st[1])  # dark bottom bevel
  # Rivets / clamping strap details on hammerhead
  put(img, 6, 8, st[6])
  put(img, 10, 8, st[6])
  put(img, 6, 14, st[4])
  put(img, 10, 14, st[4])

  # Iron collar band just right of hammerhead (x: 13..15, y: 7..18)
  rect(img, 13, 7, 15, 18, st[0])
  vline(img, 14, 8, 12, st[5])
  put(img, 14, 8, st[6])
  vline(img, 14, 13, 17, st[2])

  # Near-side wooden cheek (fulcrum post) in foreground (x: 21..28, y: 11..27)
  rect(img, 21, 11, 28, 27, wd[0])
  # Top plane of near cheek (y: 12..15)
  rect(img, 22, 12, 27, 15, cd[5])
  hline(img, 22, 27, 12, cd[6])
  hline(img, 22, 27, 15, cd[4])
  # Front face of near cheek (y: 16..26)
  rect(img, 22, 16, 27, 26, wd[4])
  vline(img, 22, 16, 25, wd[5])
  vline(img, 27, 16, 26, wd[2])
  hline(img, 22, 27, 26, wd[2])

  # Prominent Brass Pivot bearing plate & trunnion pin on the near cheek (x: 22..27, y: 13..20)
  rect(img, 22, 13, 27, 20, yw[0])
  # Brass top bevel
  hline(img, 23, 26, 14, yw[5])
  # Brass plate body
  rect(img, 23, 15, 26, 19, yw[3])
  # Protruding central brass pivot boss
  rect(img, 23, 15, 25, 17, yw[4])
  put(img, 23, 15, yw[5])
  put(img, 26, 18, yw[1])
  hline(img, 23, 26, 19, yw[1])

  return img


def draw_wire_coil():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  cp = P["orange"]
  br = P["brick"]
  fl = P["floorwood"]
  asph = P["asphalt"]

  # Contact shadow underneath squat coil
  ellipse_fill(img, 16, 12, 13, 3, asph[0])
  hline(img, 4, 27, 14, asph[0])
  hline(img, 7, 25, 15, asph[1])

  # Main squat copper coil outer body (x: 2..29, y: 1..14)
  # Draw dark copper outline cylinder (3/4 view: top ellipse y: 1..9, front ribbed wall y: 6..14)
  for y in range(1, 15):
    for x in range(2, 30):
      # Check if inside top ellipse (cx=15.5, cy=5.5, rx=13.5, ry=4.5)
      # or bottom ellipse (cx=15.5, cy=9.5, rx=13.5, ry=4.5)
      in_top = ((x - 15.5) / 13.5) ** 2 + ((y - 5.5) / 4.5) ** 2 <= 1.0
      in_bot = ((x - 15.5) / 13.5) ** 2 + ((y - 9.5) / 4.5) ** 2 <= 1.0
      in_mid = (2 <= x <= 29) and (5.5 <= y <= 9.5)
      if in_top or in_bot or in_mid:
        put(img, x, y, cp[0])

  # Fill interior of coil (inset by 1px for outline)
  for y in range(2, 14):
    for x in range(3, 29):
      in_top = ((x - 15.5) / 12.5) ** 2 + ((y - 5.5) / 3.6) ** 2 <= 1.0
      in_bot = ((x - 15.5) / 12.5) ** 2 + ((y - 9.5) / 3.6) ** 2 <= 1.0
      in_mid = (3 <= x <= 28) and (5.5 <= y <= 9.5)
      if in_top or in_bot or in_mid:
        # Determine if on top plane (inside top ellipse) or front ribbed face
        if in_top:
          # Concentric wire rings on top plane
          dist = math.sqrt(((x - 15.5) / 12.5) ** 2 + ((y - 5.5) / 3.6) ** 2)
          ring = int(dist * 7) % 2
          # Top-left lighting gradient
          light = (15.5 - x) * 0.08 + (5.5 - y) * 0.25
          if ring == 0:
            col = cp[5] if light > 0.3 else (cp[4] if light > -0.4 else cp[3])
          else:
            col = cp[3] if light > 0.2 else (cp[2] if light > -0.5 else cp[1])
          put(img, x, y, col)
        else:
          # Front face of squat coil: horizontal/diagonal ribbed wire strands!
          # Create clear horizontal wire ribs along y, combined with horizontal cylinder shading
          rib = (y + (1 if 9 <= x <= 22 else 0)) % 2
          if x < 7:
            col = cp[4] if rib == 0 else cp[2]
          elif x < 14:
            col = cp[5] if rib == 0 else cp[3]
          elif x < 22:
            col = cp[4] if rib == 0 else cp[2]
          else:
            col = cp[2] if rib == 0 else cp[1]
          put(img, x, y, col)

  # Accentuate front wire ribs and bright top-front rim highlight
  for x in range(4, 28):
    # Bottom of top ellipse rim
    rim_y = int(round(5.5 + 3.5 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.5) ** 2))))
    if 6 <= rim_y <= 9:
      put(img, x, rim_y, cp[5] if x < 20 else cp[4])
      if rim_y + 1 < 13:
        put(img, x, rim_y + 1, cp[1])

  # Wide oval hole on top (cx=15.5, cy=5.5, rx=6.5, ry=2.2)
  for y in range(3, 9):
    for x in range(9, 23):
      d = ((x - 15.5) / 6.5) ** 2 + ((y - 5.5) / 2.3) ** 2
      if d <= 1.0:
        if d > 0.72:
          put(img, x, y, cp[0])  # inner rim outline
        else:
          # Inside the hole: visible inner back wall of copper windings at top, dark ground shadow at bottom
          if y <= 5:
            put(img, x, y, cp[1] if (y + x) % 2 == 0 else br[1])
          else:
            put(img, x, y, asph[0])

  # One blunt loose end curling across its ribbed front (from left-front x=6,y=10 curving down-right to x=22,y=12)
  loose_path = [
      (6, 9),
      (7, 10),
      (8, 10),
      (9, 11),
      (10, 11),
      (11, 12),
      (12, 12),
      (13, 12),
      (14, 12),
      (15, 12),
      (16, 11),
      (17, 11),
      (18, 10),
      (19, 10),
      (20, 10),
      (21, 10),
  ]
  # Dark outline around the curling loose wire end so it pops unmistakably from the ribbed front
  for lx, ly in loose_path:
    put(img, lx, ly - 1, cp[0])
    put(img, lx, ly + 2, cp[0])
  put(img, 22, 9, cp[0])
  put(img, 22, 10, cp[0])
  put(img, 22, 11, cp[0])
  put(img, 22, 12, cp[0])

  # Draw the 2px thick curling copper strand
  for i, (lx, ly) in enumerate(loose_path):
    put(img, lx, ly, cp[5] if i < 12 else cp[4])
    put(img, lx, ly + 1, cp[3] if i < 12 else cp[2])

  # Blunt cut cross-section at the tip of the loose end (x=21, y=10..11)
  put(img, 21, 10, cp[5])
  put(img, 21, 11, fl[5])

  return img


def draw_bell_casting_mold():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  br = P["brick"]
  ak = P["aka"]
  ch = P["cha"]
  st = P["stone"]
  asph = P["asphalt"]

  # Contact shadow under the two flared mold halves
  ellipse_fill(img, 9, 28, 8, 2, asph[0])
  ellipse_fill(img, 22, 28, 8, 2, asph[0])
  hline(img, 2, 29, 29, asph[0])
  hline(img, 4, 27, 30, asph[1])

  def draw_mold_half(ox, oy, is_right):
    # Each mold half is 14px wide (x: ox..ox+13), 24px tall (y: oy..oy+23)
    # Shape profile:
    # - Clipped crown top plane (y: oy..oy+5): octagonal/clipped-corner flat top plane
    # - Upper shoulder & waist (y: oy+6..oy+17): russet clay body
    # - Broad flared rim at bottom (y: oy+18..oy+23): flares out 2px wider on each side
    for dy in range(24):
      y = oy + dy
      if dy == 0:
        x0, x1 = ox + 4, ox + 9  # clipped back edge of crown
      elif dy == 1:
        x0, x1 = ox + 3, ox + 10
      elif dy <= 5:
        x0, x1 = ox + 2, ox + 11  # clipped crown top & shoulder
      elif dy <= 13:
        x0, x1 = ox + 2, ox + 11  # upper clay body
      elif dy <= 17:
        x0, x1 = ox + 1, ox + 12  # flaring lower body
      elif dy <= 21:
        x0, x1 = ox + 0, ox + 13  # broad flared base rim
      elif dy == 22:
        x0, x1 = ox + 1, ox + 12  # curved bottom front edge of broad rim
      else:
        x0, x1 = ox + 3, ox + 10

      for x in range(x0, x1 + 1):
        # Outline on border
        if (
            x == x0
            or x == x1
            or dy == 0
            or dy == 23
            or (dy == 1 and (x == x0 or x == x1))
            or (dy == 22 and (x <= ox + 2 or x >= ox + 11))
        ):
          put(img, x, y, br[0])
        else:
          # Top plane of clipped crown (dy 1..5)
          if dy <= 5:
            if dy == 5:
              put(img, x, y, br[3])  # front lip of clipped crown top plane
            else:
              put(img, x, y, ak[6] if x < ox + 8 else ak[5])
          # Broad bottom rim top ledge (dy == 18)
          elif dy == 18 and (x <= ox + 2 or x >= ox + 11):
            put(img, x, y, ak[5])
          else:
            # Front/side russet clay face (mating flat face on front + curved outer shell on sides)
            if x <= ox + 2:
              put(img, x, y, ak[5])  # left highlight edge
            elif x >= ox + 11:
              put(img, x, y, br[2])  # right shaded edge
            else:
              # Flat parting face of the russet clay mold facing forward
              put(img, x, y, ak[4] if dy < 16 else br[4])

    # Clipped crown vent hole / Alignment core indent on top plane
    rect(img, ox + 5, oy + 2, ox + 8, oy + 3, br[1])
    hline(img, ox + 5, ox + 8, oy + 4, ak[6])

    # Deep bell-shaped hollow facing forward on the flat front face (dy: 6..21)
    for dy in range(6, 22):
      y = oy + dy
      if dy == 6:
        hx0, hx1 = ox + 5, ox + 8  # top of bell crown hollow (shackle neck)
      elif dy <= 8:
        hx0, hx1 = ox + 4, ox + 9  # bell shoulder
      elif dy <= 14:
        hx0, hx1 = ox + 4, ox + 9  # bell waist
      elif dy <= 17:
        hx0, hx1 = ox + 3, ox + 10  # bell soundbow flare
      else:
        hx0, hx1 = ox + 2, ox + 11  # wide flared bell mouth at base rim

      for x in range(hx0, hx1 + 1):
        # Outline of bell cavity
        if x == hx0 or x == hx1 or dy == 6:
          put(img, x, y, br[0])
        else:
          # Inside the deep bell-shaped hollow:
          # Top-left light casts deep shadow on the left & top inside the cavity,
          # while right inner wall catches warm russet/baked-clay light!
          rel_x = x - hx0
          width = hx1 - hx0
          if dy <= 8 or rel_x == 1:
            col = br[0]  # deepest shadow under overhang
          elif rel_x == 2:
            col = br[1]
          elif rel_x < width - 1:
            # Molded decorative horizontal ring grooves inside the bell hollow
            if dy in (10, 15, 19):
              col = br[1]
            else:
              col = br[2] if rel_x == 3 else br[3]
          else:
            col = ak[4] if dy not in (10, 15, 19) else br[2]
          put(img, x, y, col)

    # Highlight on the right lip of the bell hollow and registration dowel pins on the parting face
    vline(img, ox + 10, oy + 8, oy + 14, ak[5])
    # Clay alignment lug/dowel on parting wall
    put(img, ox + 2, oy + 11, ak[6])
    put(img, ox + 11, oy + 11, br[1])

  # Left mold half (slightly further back/left: ox=1, oy=4)
  draw_mold_half(1, 4, False)
  # Right mold half (next to it, resting on its broad rim: ox=16, oy=5)
  draw_mold_half(16, 5, True)

  return img


def main():
  if len(sys.argv) < 2:
    out_dir = pathlib.Path(".")
  else:
    out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-trip-hammer": (draw_trip_hammer(), (48, 32)),
      "fa-wire-coil": (draw_wire_coil(), (32, 16)),
      "fa-bell-casting-mold": (draw_bell_casting_mold(), (32, 32)),
  }

  for sp_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"{sp_id}: Expected size {expected_size}, got {img.size}"
      )
    validate_image(img, sp_id)
    img.save(os.path.join(out_dir, f"{sp_id}.png"), "PNG")


if __name__ == "__main__":
  main()