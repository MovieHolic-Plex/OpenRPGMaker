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


PAL = {
    name: [hex_to_rgb(c) + (255,) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades
}
CLEAR = (0, 0, 0, 0)


def px(img, x, y, color):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
  for x in range(x0, x1 + 1):
    px(img, x, y, color)


def vline(img, x, y0, y1, color):
  for y in range(y0, y1 + 1):
    px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
  draw = ImageDraw.Draw(img)
  draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})"
        )


def draw_sledgehead_bin():
  img = Image.new("RGBA", (32, 32), CLEAR)
  steel = PAL["steel"]
  kuro = PAL["kuro"]
  asphalt = PAL["asphalt"]
  cha = PAL["cha"]
  aka = PAL["aka"]

  # Soft opaque contact shadow under the oak bin (offset slightly right/down for top-left light)
  hline(img, 3, 29, 29, kuro[0])
  hline(img, 2, 30, 30, asphalt[0])
  px(img, 2, 29, asphalt[0])
  px(img, 30, 29, kuro[0])
  px(img, 30, 28, asphalt[0])

  # Red oak bin back wall & deep interior cavity (3/4 top-down back rim)
  hline(img, 2, 29, 7, cha[0])
  px(img, 1, 8, cha[0])
  px(img, 30, 8, cha[0])
  hline(img, 2, 15, 8, aka[5])
  hline(img, 16, 29, 8, aka[4])
  px(img, 5, 8, cha[5])
  px(img, 12, 8, cha[5])
  px(img, 22, 8, cha[4])
  hline(img, 3, 28, 9, cha[0])

  # Dark interior cavity behind sledgehammer heads
  rect(img, 4, 10, 27, 22, cha[0])
  rect(img, 4, 12, 27, 21, aka[0])
  vline(img, 11, 10, 21, cha[0])
  vline(img, 19, 10, 21, cha[0])

  # Left and right side walls in 3/4 top-down perspective (top thickness visible y=8..15)
  vline(img, 1, 8, 28, cha[0])
  vline(img, 2, 8, 15, aka[5])
  px(img, 2, 9, aka[6])
  px(img, 2, 10, aka[6])
  px(img, 2, 13, cha[5])
  vline(img, 3, 9, 15, cha[0])

  vline(img, 30, 8, 28, cha[0])
  vline(img, 29, 8, 15, aka[4])
  px(img, 29, 11, cha[4])
  px(img, 29, 14, aka[3])
  vline(img, 28, 9, 15, cha[0])

  # Helper to draw one heavy forged steel sledgehammer head standing nose-up
  def draw_sledgehead(x0, yt, right_neighbor_top=None):
    # Square striking end (top plane in 3/4 perspective, chamfered forged corners)
    hline(img, x0 + 1, x0 + 6, yt, steel[0])
    for dy in range(1, 5):
      y = yt + dy
      px(img, x0, y, steel[0])
      right_edge_col = (
          steel[1]
          if (right_neighbor_top is not None and y > right_neighbor_top)
          else steel[0]
      )
      px(img, x0 + 7, y, right_edge_col)

    # Top plane shading of the square striking face (lit from top-left)
    hline(img, x0 + 1, x0 + 4, yt + 1, steel[6])
    px(img, x0 + 5, yt + 1, steel[5])
    px(img, x0 + 6, yt + 1, steel[4])

    px(img, x0 + 1, yt + 2, steel[6])
    hline(img, x0 + 2, x0 + 4, yt + 2, steel[5])
    hline(img, x0 + 5, x0 + 6, yt + 2, steel[4])

    px(img, x0 + 1, yt + 3, steel[5])
    hline(img, x0 + 2, x0 + 4, yt + 3, steel[4])
    hline(img, x0 + 5, x0 + 6, yt + 3, steel[3])

    # Crisp front ridge of the square striking face
    hline(img, x0 + 1, x0 + 3, yt + 4, steel[6])
    hline(img, x0 + 4, x0 + 5, yt + 4, steel[5])
    px(img, x0 + 6, yt + 4, steel[3])

    # Lower chamfer under striking poll (yt + 5) & 1px forged neck pinch (yt + 6)
    px(img, x0, yt + 5, steel[0])
    px(img, x0 + 1, yt + 5, steel[3])
    hline(img, x0 + 2, x0 + 4, yt + 5, steel[2])
    hline(img, x0 + 5, x0 + 6, yt + 5, steel[1])
    px(
        img,
        x0 + 7,
        yt + 5,
        steel[1]
        if (right_neighbor_top is not None and yt + 5 > right_neighbor_top)
        else steel[0],
    )

    px(img, x0 + 1, yt + 6, steel[0])
    hline(img, x0 + 2, x0 + 3, yt + 6, steel[3])
    hline(img, x0 + 4, x0 + 5, yt + 6, steel[2])
    px(img, x0 + 6, yt + 6, steel[0])

    # Flared octagonal shoulder (yt + 7) catching top-left light
    px(img, x0, yt + 7, steel[0])
    hline(img, x0 + 1, x0 + 3, yt + 7, steel[5])
    hline(img, x0 + 4, x0 + 5, yt + 7, steel[4])
    px(img, x0 + 6, yt + 7, steel[2])
    px(
        img,
        x0 + 7,
        yt + 7,
        steel[1] if right_neighbor_top is not None else steel[0],
    )

    # Heavy vertical steel barrel descending into the bin
    for y in range(yt + 8, 22):
      px(img, x0, y, steel[0])
      px(img, x0 + 1, y, steel[5])
      px(img, x0 + 2, y, steel[4])
      px(img, x0 + 3, y, steel[4])
      px(img, x0 + 4, y, steel[3])
      px(img, x0 + 5, y, steel[2])
      px(img, x0 + 6, y, steel[1])
      px(
          img,
          x0 + 7,
          y,
          steel[1] if right_neighbor_top is not None else steel[0],
      )

    # Subtle forged surface texture
    px(img, x0 + 1, yt + 8, steel[6])
    px(img, x0 + 1, yt + 9, steel[6])
    px(img, x0 + 5, yt + 14, steel[1])

    # Dark oval handle socket on the front face (rising well above y=20 cutaway front)
    ys = yt + 8
    hline(img, x0 + 3, x0 + 4, ys, steel[1])
    px(img, x0 + 2, ys + 1, steel[1])
    hline(img, x0 + 3, x0 + 4, ys + 1, kuro[0])
    px(img, x0 + 5, ys + 1, steel[1])

    px(img, x0 + 2, ys + 2, steel[0])
    hline(img, x0 + 3, x0 + 4, ys + 2, kuro[0])
    px(img, x0 + 5, ys + 2, steel[0])

    px(img, x0 + 2, ys + 3, steel[2])
    hline(img, x0 + 3, x0 + 4, ys + 3, kuro[0])
    px(img, x0 + 5, ys + 3, steel[1])

    # Lit lower inner rim of the handle socket
    px(img, x0 + 3, ys + 4, steel[6])
    px(img, x0 + 4, ys + 4, steel[5])

  # Draw the three nose-up steel sledgehammer heads (center head sits 1px prouder)
  draw_sledgehead(4, 4, right_neighbor_top=3)
  draw_sledgehead(12, 3, right_neighbor_top=4)
  draw_sledgehead(20, 4, right_neighbor_top=None)

  # Cutaway front wall of the low red oak bin (y=15 on outer wings, dipping to y=20 across center)
  def cutaway_top_y(x):
    if x <= 6 or x >= 25:
      return 15
    if x in (7, 24):
      return 17
    if x in (8, 23):
      return 19
    return 20

  for x in range(2, 30):
    ty = cutaway_top_y(x)
    # Dark wood outline along cutaway rim
    px(img, x, ty, cha[0])
    if x in (7, 8, 23, 24):
      px(img, x, ty - 1, cha[0])

    # Exposed top plank thickness of cutaway rim
    if x < 9:
      rim_lit = aka[6] if x <= 6 else aka[4]
    elif x <= 22:
      rim_lit = aka[5] if x <= 16 else aka[4]
    else:
      rim_lit = aka[6] if x <= 24 else aka[4]
    px(img, x, ty + 1, rim_lit)

    # Red oak front planks below rim down to y=27
    for y in range(ty + 2, 28):
      if x <= 9:
        base = aka[4]
      elif x <= 18:
        base = aka[3]
      elif x <= 24:
        base = cha[3]
      else:
        base = aka[2]
      px(img, x, y, base)

  # Horizontal oak plank joint at y=24 with lit lower plank edge at y=25
  hline(img, 2, 29, 24, cha[1])
  hline(img, 2, 12, 25, aka[5])
  hline(img, 13, 22, 25, aka[4])
  hline(img, 23, 29, 25, aka[3])

  # Red oak grain streaks
  for gx, gy, gc in [
      (4, 21, aka[5]),
      (5, 21, aka[5]),
      (11, 22, aka[4]),
      (12, 22, aka[4]),
      (13, 22, aka[4]),
      (17, 26, aka[2]),
      (18, 26, aka[2]),
      (26, 20, aka[1]),
      (27, 20, aka[1]),
      (8, 26, cha[4]),
      (9, 26, cha[4]),
      (21, 23, aka[2]),
      (22, 23, aka[2]),
  ]:
    px(img, gx, gy, gc)

  # Dark forged iron corner straps & rivets reinforcing the heavy oak bin
  for sy in (18, 25):
    px(img, 2, sy, steel[1])
    px(img, 3, sy, steel[2])
    px(img, 4, sy, steel[4])
    px(img, 2, sy + 1, steel[0])
    px(img, 3, sy + 1, steel[1])
    px(img, 4, sy + 1, steel[0])

    px(img, 27, sy, steel[2])
    px(img, 28, sy, steel[1])
    px(img, 29, sy, steel[0])
    px(img, 27, sy + 1, steel[0])
    px(img, 28, sy + 1, steel[0])
    px(img, 29, sy + 1, steel[0])

  # Bin bottom outline & low corner runner skids
  hline(img, 1, 30, 28, cha[0])
  hline(img, 2, 5, 28, aka[2])
  hline(img, 2, 5, 29, cha[0])
  hline(img, 26, 29, 28, aka[1])
  hline(img, 26, 29, 29, cha[0])

  return img


def draw_kettle_repair_bench():
  img = Image.new("RGBA", (48, 32), CLEAR)
  darkwood = PAL["darkwood"]
  kuro = PAL["kuro"]
  asphalt = PAL["asphalt"]
  orange = PAL["orange"]
  brick = PAL["brick"]
  concrete = PAL["concrete"]
  white = PAL["white"]

  # Contact shadows under left/right bench legs and center cauldron overhang
  hline(img, 6, 15, 29, kuro[0])
  hline(img, 7, 15, 30, asphalt[0])
  hline(img, 32, 41, 29, kuro[0])
  hline(img, 33, 41, 30, asphalt[0])
  hline(img, 16, 31, 29, asphalt[0])
  hline(img, 18, 30, 28, asphalt[0])

  # --- Low Blackened Bench (x=7..40, y=16..29) ---
  # Recessed back legs for 3/4 depth
  rect(img, 12, 22, 14, 27, darkwood[0])
  vline(img, 13, 22, 26, darkwood[1])
  rect(img, 33, 22, 35, 27, darkwood[0])
  vline(img, 34, 22, 26, darkwood[1])

  # Low horizontal stretcher rail connecting the legs underneath the cauldron
  hline(img, 10, 37, 25, darkwood[0])
  hline(img, 11, 16, 26, kuro[2])
  hline(img, 17, 30, 26, darkwood[1])
  hline(img, 31, 36, 26, darkwood[2])
  hline(img, 10, 37, 27, darkwood[0])

  # Bench top plane (visible clearly at both ends x=7..12 and x=35..40)
  hline(img, 8, 39, 16, darkwood[0])
  vline(img, 7, 17, 21, darkwood[0])
  vline(img, 40, 17, 21, darkwood[0])

  for y in range(17, 20):
    for x in range(8, 40):
      if x <= 11:
        col = kuro[3] if (x + y) % 3 != 0 else darkwood[3]
      elif x >= 36:
        col = kuro[2] if (x + y) % 3 != 0 else darkwood[2]
      else:
        col = darkwood[1]
      px(img, x, y, col)
  # Charred highlight on left bench top corner & cast shadows near cauldron
  hline(img, 8, 10, 17, kuro[4])
  px(img, 11, 18, darkwood[1])
  px(img, 36, 18, darkwood[1])

  # Bench front plank apron (y=20..22)
  hline(img, 8, 12, 20, darkwood[4])
  hline(img, 35, 39, 20, darkwood[3])
  hline(img, 8, 12, 21, kuro[1])
  px(img, 9, 21, darkwood[2])
  hline(img, 35, 39, 21, darkwood[1])
  px(img, 37, 21, darkwood[2])
  hline(img, 7, 40, 22, darkwood[0])

  # Front sturdy bench legs (left x=8..11, right x=36..39)
  rect(img, 8, 22, 11, 29, darkwood[0])
  vline(img, 9, 22, 28, kuro[2])
  px(img, 9, 24, darkwood[3])
  px(img, 9, 25, darkwood[3])
  vline(img, 10, 22, 28, darkwood[1])

  rect(img, 36, 22, 39, 29, darkwood[0])
  vline(img, 37, 22, 28, darkwood[2])
  px(img, 37, 25, kuro[2])
  vline(img, 38, 22, 28, darkwood[1])

  # --- Overturned Copper Cauldron Straddling the Bench (x=11..36, y=2..24) ---
  cx = 23.5

  def cauldron_hw(y):
    table = {
        2: 6,
        3: 8,
        4: 10,
        5: 11,
        6: 12,
        7: 12,
        8: 13,
        9: 13,
        10: 13,
        11: 13,
        12: 13,
        13: 13,
        14: 13,
        15: 13,
        16: 13,
        17: 12,
        18: 12,
        19: 13,
        20: 13,
        21: 13,
        22: 13,
        23: 13,
        24: 13,
    }
    return table.get(y, 13)

  def rim_bottom_y(x):
    u = (x - cx) / 13.0
    if abs(u) > 1.0:
      return 19
    return int(round(19.5 + 4.5 * math.sqrt(max(0.0, 1.0 - u * u))))

  # Paint main overturned copper cauldron body & rolled mouth rim
  lx, ly, lz = -0.58, -0.56, 0.59
  for y in range(2, 25):
    hw = cauldron_hw(y)
    xl = int(24 - hw)
    xr = int(23 + hw)
    for x in range(xl, xr + 1):
      rb = rim_bottom_y(x)
      if y > rb:
        continue

      # Outer silhouette check
      is_outline = False
      if y == 2 or y == rb or x == xl or x == xr:
        is_outline = True
      else:
        prev_hw = cauldron_hw(y - 1)
        prev_xl = int(24 - prev_hw)
        prev_xr = int(23 + prev_hw)
        if x < prev_xl or x > prev_xr:
          is_outline = True

      if is_outline:
        px(img, x, y, orange[0])
        continue

      # Rolled mouth rim at the bottom straddling the bench
      if y == rb - 1:
        if x <= 18:
          col = orange[5]
        elif x <= 25:
          col = orange[4]
        elif x <= 30:
          col = orange[3]
        elif x <= 33:
          col = orange[2]
        else:
          col = orange[1]
        px(img, x, y, col)
        continue
      if y == rb - 2:
        px(img, x, y, orange[1] if x >= 19 else orange[2])
        continue

      # 3D spherical/cylindrical copper shading
      nx = (x - cx) / max(1.0, float(hw))
      ny = (y - 12.0) / 10.5
      nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + 0.55 * ny * ny)))
      dot = nx * lx + ny * ly + nz * lz

      if dot > 0.78:
        col = orange[5]
      elif dot > 0.52:
        col = orange[4]
      elif dot > 0.20:
        col = orange[3]
      elif dot > -0.14:
        col = orange[2]
      else:
        col = orange[1]

      # Warm metallic rim bounce just inside right outline
      if x == xr - 1 and 9 <= y <= 16:
        col = orange[2]

      px(img, x, y, col)

  # Distinct overturned flat circular base on TOP (3/4 top plane ellipse y=3..9, x=15..32)
  for y in range(3, 10):
    for x in range(14, 34):
      dx = (x - cx) / 8.8
      dy = (y - 5.6) / 3.1
      d2 = dx * dx + dy * dy
      if d2 <= 1.05:
        if d2 >= 0.68:
          # Raised foot-ring around the upturned cauldron bottom
          if y >= 7:
            px(img, x, y, orange[5] if x <= 24 else orange[4])
          elif x <= 22:
            px(img, x, y, orange[5])
          else:
            px(img, x, y, orange[3])
        else:
          # Flat upturned bottom disc with slight fire-use patina
          if x + y * 2 < 29:
            px(img, x, y, orange[4])
          elif x + y * 2 < 36:
            px(img, x, y, orange[3])
          else:
            px(img, x, y, orange[2])
      elif 1.05 < d2 <= 1.38 and y >= 7:
        # Subtle shadow crease right under the front edge of the upturned base ring
        px(img, x, y, orange[2] if x <= 21 else orange[1])

  # Subtle fire-patina flecks on the upturned base center
  px(img, 23, 5, brick[3])
  px(img, 24, 6, orange[2])
  px(img, 25, 5, orange[2])

  # --- Two Heavy Cauldron Ears Jutting Past Each End of the Bench (bench ends: x=7 and x=40) ---
  # Left ear: juts left out to x=2 (5px past left bench end x=7), y=10..15
  hline(img, 3, 10, 10, orange[0])
  hline(img, 3, 10, 15, orange[0])
  vline(img, 2, 11, 14, orange[0])
  hline(img, 3, 9, 11, orange[5])
  px(img, 10, 11, orange[4])
  px(img, 3, 12, orange[4])
  px(img, 4, 12, orange[3])
  hline(img, 5, 8, 12, orange[0])
  hline(img, 9, 10, 12, orange[3])
  px(img, 3, 13, orange[4])
  px(img, 4, 13, orange[0])
  for hx in range(5, 9):
    px(img, hx, 13, CLEAR)
  px(img, 9, 13, orange[0])
  px(img, 10, 13, orange[3])
  px(img, 3, 14, orange[3])
  hline(img, 4, 8, 14, orange[4])
  hline(img, 9, 10, 14, orange[2])
  # Left ear riveted mounting plate on cauldron wall
  vline(img, 11, 10, 15, orange[3])
  px(img, 12, 11, orange[5])
  px(img, 12, 14, orange[5])

  # Right ear: juts right out to x=45 (5px past right bench end x=40), y=10..15
  hline(img, 37, 44, 10, orange[0])
  hline(img, 37, 44, 15, orange[0])
  vline(img, 45, 11, 14, orange[0])
  hline(img, 37, 41, 11, orange[4])
  hline(img, 42, 44, 11, orange[3])
  hline(img, 37, 38, 12, orange[2])
  hline(img, 39, 42, 12, orange[0])
  hline(img, 43, 44, 12, orange[3])
  px(img, 37, 13, orange[2])
  px(img, 38, 13, orange[0])
  for hx in range(39, 43):
    px(img, hx, 13, CLEAR)
  px(img, 43, 13, orange[0])
  px(img, 44, 13, orange[2])
  hline(img, 37, 38, 14, orange[1])
  hline(img, 39, 43, 14, orange[2])
  px(img, 44, 14, orange[1])
  # Right ear riveted mounting plate
  vline(img, 36, 10, 15, orange[1])
  px(img, 35, 11, orange[4])
  px(img, 35, 14, orange[3])

  # --- Broad Pale Repair Patch on the Cauldron's Near Side (x=17..30, y=11..19) ---
  for x in range(17, 31):
    cdy = 1 if 20 <= x <= 27 else 0
    py0 = 11 + cdy
    py1 = 18 + cdy

    # 1px cast shadow under the raised metal patch on the copper belly
    px(img, x + 1, py1 + 1, orange[1])

    for y in range(py0, py1 + 1):
      # Rounded corners of the hammered sheet-metal patch
      if (x in (17, 30)) and (y in (py0, py1)):
        continue
      is_border = (
          (x == 17)
          or (x == 30)
          or (y == py0)
          or (y == py1)
          or (x == 18 and y in (py0, py1))
          or (x == 29 and y in (py0, py1))
      )
      if is_border and (
          x in (17, 30) or y in (py0, py1)
      ):
        px(img, x, y, concrete[0])
      else:
        # Pale hammered tin/pewter metal fill lit from top-left
        if x <= 21 and y <= py0 + 3:
          col = concrete[6]
        elif x <= 25:
          col = concrete[6] if y == py0 + 1 else concrete[5]
        elif x <= 27:
          col = concrete[4]
        else:
          col = concrete[3]
        px(img, x, y, col)

  # Extra bright gleam on top-left of pale repair patch
  px(img, 19, 12, white[5])
  px(img, 20, 13, white[5])
  px(img, 21, 13, white[5])
  px(img, 19, 13, white[5])

  # Right-edge shadow of raised patch onto copper belly
  vline(img, 31, 12, 18, orange[1])

  # Rivets fastening the broad pale repair patch around its perimeter
  rivets = [
      (19, 12),
      (22, 13),
      (25, 13),
      (28, 12),
      (19, 15),
      (28, 15),
      (19, 17),
      (22, 18),
      (25, 18),
      (28, 17),
  ]
  for rx, ry in rivets:
    px(img, rx, ry, concrete[2] if rx <= 23 else concrete[1])

  return img


def draw_giants_thimble():
  img = Image.new("RGBA", (32, 32), CLEAR)
  steel = PAL["steel"]
  yellow = PAL["yellow"]
  kuro = PAL["kuro"]
  asphalt = PAL["asphalt"]

  cx = 15.5

  # Elliptical contact shadow beneath the flaring mouth-down brass rim
  for y in range(24, 31):
    for x in range(2, 31):
      dx = (x - 16.0) / 13.8
      dy = (y - 26.8) / 3.9
      d2 = dx * dx + dy * dy
      if d2 <= 0.72:
        px(img, x, y, kuro[0])
      elif d2 <= 1.0:
        px(img, x, y, asphalt[0])

  # --- Bucket-Sized Iron Thimble Crown & Tapered Upper Body (y=1..24) ---
  def iron_hw(y):
    table = {
        1: 4,
        2: 6,
        3: 7,
        4: 8,
        5: 9,
        6: 9,
        7: 10,
        8: 10,
        9: 10,
        10: 10,
        11: 10,
        12: 10,
        13: 10,
        14: 10,
        15: 10,
        16: 11,
        17: 11,
        18: 11,
        19: 11,
        20: 11,
        21: 11,
        22: 11,
        23: 11,
        24: 11,
    }
    return table.get(y, 11)

  def brass_top_y(x):
    u = (x - cx) / 11.5
    if abs(u) > 1.0:
      return 21
    return int(round(21.0 + 3.0 * math.sqrt(max(0.0, 1.0 - u * u))))

  lx, ly, lz = -0.55, -0.60, 0.58
  base_idx_map = {}

  for y in range(1, 25):
    hw = iron_hw(y)
    xl = int(16 - hw)
    xr = int(15 + hw)
    for x in range(xl, xr + 1):
      if y > brass_top_y(x):
        continue

      is_outline = False
      if y == 1 or x == xl or x == xr:
        is_outline = True
      else:
        prev_hw = iron_hw(y - 1)
        if x < int(16 - prev_hw) or x > int(15 + prev_hw):
          is_outline = True

      if is_outline:
        px(img, x, y, steel[0])
        base_idx_map[(x, y)] = 0
        continue

      nx = (x - cx) / max(1.0, float(hw))
      if y <= 10:
        ny = (y - 10.5) / 9.5
      else:
        ny = -0.14
      nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + 0.60 * ny * ny)))
      dot = nx * lx + ny * ly + nz * lz

      if dot > 0.83:
        idx = 6
      elif dot > 0.62:
        idx = 5
      elif dot > 0.36:
        idx = 4
      elif dot > 0.08:
        idx = 3
      elif dot > -0.22:
        idx = 2
      else:
        idx = 1

      # Subtle cylindrical bounce light inside the right shadow outline
      if x == xr - 1 and y >= 8:
        idx = 2

      base_idx_map[(x, y)] = idx
      px(img, x, y, steel[idx])

  # Broad curved rows of 2x2 concave dimples across the rounded crown and iron walls
  dimple_rows = [
      # Crown top ring
      [(11, 4), (15, 5), (19, 4)],
      # Broad row 1 (upper rounded crown)
      [(9, 7), (13, 8), (17, 8), (21, 7)],
      # Broad row 2 (crown shoulder)
      [(8, 10), (11, 11), (15, 12), (19, 11), (22, 10)],
      # Broad row 3 (mid iron wall)
      [(8, 14), (11, 15), (15, 16), (19, 15), (22, 14)],
      # Broad row 4 (lower iron wall above brass collar)
      [(7, 18), (11, 19), (15, 20), (19, 19), (23, 18)],
  ]

  for row in dimple_rows:
    for dx, dy in row:
      b00 = base_idx_map.get((dx, dy), 3)
      b10 = base_idx_map.get((dx + 1, dy), 3)
      b01 = base_idx_map.get((dx, dy + 1), 3)
      b11 = base_idx_map.get((dx + 1, dy + 1), 3)

      # Concave pit shading: top-left casts inner shadow; bottom-right inner wall catches top-left light
      px(img, dx, dy, steel[max(0, b00 - 2)])
      px(img, dx + 1, dy, steel[max(1, b10 - 1)])
      px(img, dx, dy + 1, steel[max(1, b01 - 1)])
      px(img, dx + 1, dy + 1, steel[min(6, b11 + 1)])

  # --- Smooth Flaring Brass Rim Standing Mouth-Down (y=21..29, x=3..28) ---
  def brass_hw(y):
    if y <= 21:
      return 11
    if y <= 23:
      return 12
    return 13

  def brass_bot_y(x):
    u = (x - cx) / 13.0
    if abs(u) > 1.0:
      return 25
    return int(round(25.0 + 4.0 * math.sqrt(max(0.0, 1.0 - u * u))))

  for y in range(21, 30):
    hw = brass_hw(y)
    xl = int(16 - hw)
    xr = int(15 + hw)
    for x in range(xl, xr + 1):
      yt = brass_top_y(x)
      yb = brass_bot_y(x)
      if y < yt or y > yb:
        continue

      # Dark antique-brass outline & top collar crease
      if x == xl or x == xr or y == yb:
        px(img, x, y, yellow[0])
        continue
      if y == yt:
        px(img, x, y, yellow[1] if 7 <= x <= 14 else yellow[0])
        continue

      # Smooth metallic cylindrical flare reflection bands (no dimples)
      fx = (x - cx) / float(hw)
      if fx < -0.72:
        b_idx = 3
      elif fx < -0.52:
        b_idx = 4
      elif fx < -0.22:
        b_idx = 5
      elif fx < 0.10:
        b_idx = 4
      elif fx < 0.44:
        b_idx = 3
      elif fx < 0.74:
        b_idx = 2
      elif fx < 0.88:
        b_idx = 1
      else:
        b_idx = 2

      # Crisp catchlight along the flared upper bevel and rolled bottom lip
      if y == yt + 1 and -0.60 <= fx <= 0.15:
        b_idx = min(5, b_idx + 1)
      if y == yb - 1 and -0.65 <= fx <= 0.20:
        b_idx = min(5, b_idx + 1)

      px(img, x, y, yellow[b_idx])

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-sledgehead-bin", (32, 32), draw_sledgehead_bin()),
      ("fa-kettle-repair-bench", (48, 32), draw_kettle_repair_bench()),
      ("fa-giants-thimble", (32, 32), draw_giants_thimble()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
  main()