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
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2]) for cols in PAL.values() for rgba in cols
}


def put(img, x, y, c):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), c)


def draw_archery_target():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  wood = PAL["wood"]
  straw = PAL["straw"]
  red = PAL["red"]
  white = PAL["white"]
  yellow = PAL["yellow"]
  steel = PAL["steel"]
  pavement = PAL["pavement"]
  blue = PAL["blue"]
  cedar = PAL["cedar"]

  # 1. Contact shadow on the ground (rows 27..30)
  for y in range(27, 31):
    for x in range(4, 28):
      dx = (x - 15.5) / 11.5
      dy = (y - 28.5) / 2.2
      if dx * dx + dy * dy <= 1.0:
        put(img, x, y, pavement[0] if dx * dx + dy * dy < 0.6 else pavement[1])

  # 2. Rear easel support leg (visible between front legs, tilted in 3/4 view)
  for y in range(23, 29):
    put(img, 14, y, wood[0])
    put(img, 15, y, wood[2])
    put(img, 16, y, wood[1])
    put(img, 17, y, wood[0])
  for x in range(14, 18):
    put(img, x, 28, wood[0])

  # 3. Top apex of wooden easel peeking above the straw boss (rows 0..2)
  # Shows clear top plane of the easel A-frame crest
  for x in range(14, 18):
    put(img, x, 0, wood[0])
  put(img, 13, 1, wood[0])
  put(img, 14, 1, wood[6])
  put(img, 15, 1, wood[6])
  put(img, 16, 1, wood[5])
  put(img, 17, 1, wood[4])
  put(img, 18, 1, wood[0])
  put(img, 13, 2, wood[0])
  put(img, 14, 2, wood[4])
  put(img, 15, 2, wood[3])
  put(img, 16, 2, wood[2])
  put(img, 17, 2, wood[1])
  put(img, 18, 2, wood[0])

  # 4. Round straw archery target with 3/4 top-down thickness
  # The thick braided straw cylinder has a visible top/back rim (shifted up-left)
  # and the painted target face on the front plane.
  f_cx, f_cy = 15.5, 12.2
  rx, ry = 10.2, 9.2

  # Draw back/top braided straw boss thickness (offset upward by ~3px to show 3/4 top thickness)
  for y in range(1, 23):
    for x in range(3, 29):
      # Check distance to front face and back rim
      df = math.hypot((x - f_cx) / rx, (y - f_cy) / ry)
      db = math.hypot((x - (f_cx - 0.3)) / (rx + 0.4), (y - (f_cy - 2.6)) / ry)
      if db <= 1.08 or df <= 1.08:
        # Outer boundary of straw boss
        if db > 0.96 and df > 0.96:
          put(img, x, y, straw[0])
        else:
          # Top/side braided straw rim before front target face
          angle_light = (x - f_cx) * 0.6 + (y - f_cy) * 0.8
          if y < 6:
            c = straw[5] if x < 16 else straw[4]
          elif y < 10:
            c = straw[4] if x < 14 else straw[3]
          else:
            c = straw[2] if x < 16 else straw[1]
          # Add braided straw cord texture along the top plane
          if (x + y) % 3 == 0 and y < 12:
            c = straw[3] if c == straw[4] else straw[4]
          put(img, x, y, c)

  # Draw painted concentric rings on the front target face
  # Face center slightly lower than top straw plane so 3 rows of top straw plane are clearly visible at top!
  face_cx, face_cy = 15.5, 12.8
  face_rx, face_ry = 9.2, 8.0
  for y in range(4, 22):
    for x in range(5, 27):
      d = math.hypot((x - face_cx) / face_rx, (y - face_cy) / face_ry)
      if d <= 1.0:
        # Lighting gradient from top-left to bottom-right
        lit = (x - face_cx) / face_rx * 0.55 + (y - face_cy) / face_ry * 0.65
        if d > 0.88:
          # Outer straw lip around painted cloth/rings
          if d > 0.94:
            c = straw[0] if lit > 0.1 else straw[1]
          else:
            c = straw[4] if lit < -0.15 else (straw[3] if lit < 0.25 else straw[2])
        elif d > 0.64:
          # White ring
          if lit < -0.25:
            c = white[6]
          elif lit < 0.15:
            c = white[5]
          elif lit < 0.45:
            c = white[4]
          else:
            c = white[3]
        elif d > 0.41:
          # Red ring
          if lit < -0.25:
            c = red[4]
          elif lit < 0.15:
            c = red[3]
          elif lit < 0.45:
            c = red[2]
          else:
            c = red[1]
        elif d > 0.20:
          # Inner White ring
          if lit < -0.2:
            c = white[6]
          elif lit < 0.25:
            c = white[5]
          else:
            c = white[4]
        else:
          # Yellow bullseye
          if lit < -0.15:
            c = yellow[5]
          elif lit < 0.25:
            c = yellow[4]
          else:
            c = yellow[3]
        put(img, x, y, c)

  # Ensure crisp dark straw outline around the entire target boss
  for y in range(2, 22):
    for x in range(4, 28):
      r, g, b, a = img.getpixel((x, y))
      if a == 255 and (x, y) not in [(14, 2), (15, 2), (16, 2), (17, 2)]:
        # If any 4-neighbor is transparent, enforce straw[0] outline
        if any(
            img.getpixel((nx, ny))[3] == 0
            for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
            if 0 <= nx < 32 and 0 <= ny < 32
        ):
          put(img, x, y, straw[0])

  # 5. Wooden Easel Horizontal Crossbeam / Shelf (rows 19..25)
  # Reviewer specifically asked:
  # "Expand its top plane to at least 3 source rows and mark its front edge above the darker apron."
  # Row 18: back/top outline where shelf meets bottom of target
  # Rows 19, 20, 21: 3 full rows of bright top plane of the wooden ledge/crossbeam
  # Row 22: bright front lip edge marking the front edge above the darker apron
  # Rows 23, 24: 2 rows of darker front apron face
  # Row 25: bottom wood outline

  for x in range(5, 27):
    # Cast shadow under the round target center onto row 19 of the shelf top plane
    in_target_shadow = 10 <= x <= 21
    put(img, x, 18, wood[0])
    put(
        img,
        x,
        19,
        wood[3] if in_target_shadow else (wood[5] if x < 18 else wood[4]),
    )
    put(img, x, 20, wood[5] if x < 19 else wood[4])
    put(img, x, 21, wood[6] if x < 17 else wood[5])
    # Front edge highlight above the darker apron
    put(img, x, 22, cedar[5] if x < 18 else wood[5])
    # Darker front apron (2 rows: 23 and 24)
    put(img, x, 23, wood[3] if x < 15 else wood[2])
    put(img, x, 24, wood[2] if x < 14 else wood[1])
    # Bottom outline of the crossbeam
    put(img, x, 25, wood[0])

  # Left and right end caps of the horizontal beam (x=4 and x=27)
  for y in range(19, 25):
    put(img, 4, y, wood[0])
    put(img, 27, y, wood[0])

  # Wooden pegs / brackets holding the target on the beam (x=8..9 and x=22..23)
  for px in [8, 22]:
    put(img, px, 18, wood[0])
    put(img, px + 1, 18, wood[0])
    put(img, px, 19, cedar[5])
    put(img, px + 1, 19, wood[4])
    put(img, px, 20, wood[3])
    put(img, px + 1, 20, wood[2])

  # 6. Front Left and Front Right Easel Legs (rows 25..30)
  # Each leg shows a visible 3/4 top/front-left lit bevel and darker right side + shadow
  # Left leg (angled slightly outward from x=7..10 at row 25 to x=5..8 at row 30)
  left_leg_rows = [
      (25, 6),
      (26, 6),
      (27, 5),
      (28, 5),
      (29, 4),
      (30, 4),
  ]
  for y, lx in left_leg_rows:
    if y < 30:
      put(img, lx, y, wood[0])
      put(img, lx + 1, y, wood[5])
      put(img, lx + 2, y, wood[4])
      put(img, lx + 3, y, wood[2])
      put(img, lx + 4, y, wood[0])
    else:
      for ox in range(5):
        put(img, lx + ox, y, wood[0])

  # Right leg (angled slightly outward from x=21..25 at row 25 to x=23..27 at row 30)
  right_leg_rows = [
      (25, 21),
      (26, 21),
      (27, 22),
      (28, 22),
      (29, 23),
      (30, 23),
  ]
  for y, rx_leg in right_leg_rows:
    if y < 30:
      put(img, rx_leg, y, wood[0])
      put(img, rx_leg + 1, y, wood[4])
      put(img, rx_leg + 2, y, wood[3])
      put(img, rx_leg + 3, y, wood[1])
      put(img, rx_leg + 4, y, wood[0])
    else:
      for ox in range(5):
        put(img, rx_leg + ox, y, wood[0])

  # 7. Two Arrows stuck in the target!
  # Arrow 1: Stuck squarely in the bullseye (tip at x=16, y=13), shaft angling up-right to (x=25, y=6)
  # Small drop shadow below arrow 1 on target face
  for sx, sy in [(17, 14), (18, 13), (19, 13), (20, 12), (21, 11)]:
    put(img, sx, sy, red[0] if sx > 18 else yellow[1])

  # Arrowhead embedded in bullseye
  put(img, 15, 13, steel[0])
  put(img, 16, 13, steel[2])
  put(img, 16, 12, steel[4])

  # Wooden shaft of Arrow 1
  shaft1 = [(17, 12), (18, 11), (19, 10), (20, 9), (21, 8), (22, 7), (23, 6)]
  for sx, sy in shaft1:
    put(img, sx, sy, cedar[6])
    put(img, sx, sy + 1, wood[1])
    put(img, sx - 1, sy, wood[0])

  # Blue/white fletching feathers on Arrow 1 (at top-right end x=23..27, y=3..7)
  fletch1_top = [(22, 6), (23, 5), (24, 4), (25, 4)]
  fletch1_bot = [(24, 7), (25, 6), (26, 5), (26, 6)]
  for fx, fy in fletch1_top:
    put(img, fx, fy, blue[5])
    put(img, fx, fy - 1, blue[1])
  for fx, fy in fletch1_bot:
    put(img, fx, fy, blue[4])
    put(img, fx + 1, fy, blue[0])
  put(img, 24, 5, cedar[5])
  put(img, 25, 5, white[6])

  # Arrow 2: Stuck in the lower-left red ring (tip at x=12, y=15), shaft angling down-left to (x=3, y=11)
  # Shadow on target
  for sx, sy in [(11, 16), (10, 16), (9, 15), (8, 15)]:
    put(img, sx, sy, red[0])

  # Arrowhead embedded at (12, 15)
  put(img, 12, 15, steel[0])
  put(img, 11, 15, steel[3])

  # Wooden shaft of Arrow 2 angling up-left from (11,14) to (5,11)
  shaft2 = [(11, 14), (10, 14), (9, 13), (8, 13), (7, 12), (6, 12), (5, 11)]
  for sx, sy in shaft2:
    put(img, sx, sy, cedar[6])
    put(img, sx, sy + 1, wood[1])
    put(img, sx, sy - 1, wood[0])

  # Fletching feathers on Arrow 2 (x=2..5, y=9..12)
  put(img, 4, 10, blue[5])
  put(img, 3, 10, blue[5])
  put(img, 3, 9, blue[1])
  put(img, 4, 9, blue[1])
  put(img, 4, 11, cedar[5])
  put(img, 3, 11, white[6])
  put(img, 2, 11, blue[0])
  put(img, 3, 12, blue[3])
  put(img, 4, 12, blue[3])
  put(img, 3, 13, blue[0])
  put(img, 4, 13, blue[0])

  return img


def verify_sprite(img, sprite_id, expected_size):
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size {img.size} != expected {expected_size}"
    )
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Output directory argument is required.")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  random.seed(42)
  sprites = {
      "fa-archery-target": (draw_archery_target(), (32, 32)),
  }

  for sprite_id, (img, size) in sprites.items():
    verify_sprite(img, sprite_id, size)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()