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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, c):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put(img, x, y, c)


def validate_and_save(img, out_dir, sprite_id):
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: Invalid alpha {a} at ({x},{y})"
        )
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"{sprite_id}: Invalid RGB {(r,g,b)} at ({x},{y})"
        )
  os.makedirs(out_dir, exist_ok=True)
  img.save(os.path.join(out_dir, f"{sprite_id}.png"))


def draw_spiral_end(img, cx, cy, b, y):
  """Draws a 7x7 front-facing rolled tapestry spiral centered at (cx, cy)."""
  # Outer ring (outline)
  for dy in range(-3, 4):
    for dx in range(-3, 4):
      if abs(dx) + abs(dy) <= 4:
        put(img, cx + dx, cy + dy, b[0])
  # Inner fill
  for dy in range(-2, 3):
    for dx in range(-2, 3):
      if abs(dx) + abs(dy) <= 3:
        put(img, cx + dx, cy + dy, b[2])
  # Spiral gold and dark blue coils
  spiral_pts = [
      (-1, -2, y[4]),
      (0, -2, y[4]),
      (1, -2, y[3]),
      (2, -1, y[3]),
      (2, 0, y[2]),
      (1, 1, y[2]),
      (0, 2, y[1]),
      (-1, 2, y[1]),
      (-2, 1, y[2]),
      (-2, 0, y[3]),
      (-1, -1, b[0]),
      (0, -1, b[1]),
      (1, 0, b[0]),
      (0, 1, b[0]),
      (-1, 0, y[3]),
      (0, 0, y[5]),
  ]
  for dx, dy, col in spiral_pts:
    put(img, cx + dx, cy + dy, col)


def draw_cylinder(img, x0, y0, length, b, y):
  """Draws a horizontal tapestry cylinder extending back-left from spiral end."""
  # Length runs from x0 to x0 + length - 1, height 7 (y0 - 3 to y0 + 3)
  for x in range(x0, x0 + length):
    put(img, x, y0 - 3, b[0])  # top outline
    put(img, x, y0 - 2, b[4])  # top highlight plane
    put(img, x, y0 - 1, b[3])  # upper mid
    put(img, x, y0, b[2])  # mid
    put(img, x, y0 + 1, b[1])  # lower shadow
    put(img, x, y0 + 2, b[1])  # bottom shadow
    put(img, x, y0 + 3, b[0])  # bottom outline

    # Gold brocade woven band motifs along the roll body
    rel_x = x - x0
    if rel_x % 5 == 2:
      put(img, x, y0 - 2, y[5])
      put(img, x, y0 - 1, y[4])
      put(img, x, y0, y[3])
      put(img, x, y0 + 1, y[2])
      put(img, x, y0 + 2, y[1])
    elif rel_x % 5 == 3:
      put(img, x, y0 - 1, y[4])
      put(img, x, y0, y[3])
  # Left end cap outline
  for dy in range(-2, 3):
    put(img, x0, y0 + dy, b[0])
  put(img, x0 + 1, y0 - 2, b[0])
  put(img, x0 + 1, y0 + 2, b[0])


def make_tapestry_rolls():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  b = P["blue"]
  y = P["yellow"]
  ink = P["ink"]

  # Contact shadow at base (y=13..15)
  rect(img, 2, 14, 29, 15, ink[0])
  rect(img, 1, 13, 28, 14, ink[1])
  put(img, 30, 14, ink[0])

  # 1. Bottom-right roll (lies deeper to the right)
  draw_cylinder(img, 11, 10, 16, b, y)
  draw_spiral_end(img, 27, 10, b, y)

  # 2. Bottom-left roll (lies to the front-left)
  draw_cylinder(img, 1, 11, 16, b, y)
  draw_spiral_end(img, 16, 11, b, y)

  # 3. Top roll resting in the valley between bottom two rolls
  draw_cylinder(img, 5, 5, 17, b, y)
  draw_spiral_end(img, 21, 5, b, y)

  # 4. Broad fringed flap spilling forward over the top roll and down across the front
  # Top portion on the cylinder top (x=8..16, y=2..5)
  for x in range(8, 17):
    put(img, x, 2, b[0])
    put(img, x, 3, y[4] if x in (8, 16) else b[4])
    put(img, x, 4, y[3] if x in (8, 16) else b[3])
  # Golden diamond emblem in middle of flap top
  put(img, 12, 3, y[5])
  put(img, 11, 4, y[4])
  put(img, 12, 4, y[5])
  put(img, 13, 4, y[4])

  # Vertical draped front of the flap (x=8..16, y=5..12)
  for py in range(5, 12):
    for px in range(8, 17):
      if px == 8 or px == 16:
        put(img, px, py, y[0] if py > 9 else y[1])
      elif px == 9 or px == 15:
        put(img, px, py, y[4] if py < 8 else y[3])
      else:
        shade = b[3] if py < 7 else (b[2] if py < 10 else b[1])
        put(img, px, py, shade)

  # Rich gold crest pattern woven on the hanging flap face
  crest = [
      (12, 5, y[5]),
      (11, 6, y[4]),
      (12, 6, y[5]),
      (13, 6, y[4]),
      (10, 7, y[3]),
      (11, 7, y[4]),
      (12, 7, y[2]),
      (13, 7, y[4]),
      (14, 7, y[3]),
      (11, 8, y[3]),
      (12, 8, y[4]),
      (13, 8, y[3]),
      (12, 9, y[3]),
  ]
  for cx, cy, col in crest:
    put(img, cx, cy, col)

  # Bottom gold border bar above fringe (y=11..12)
  for px in range(8, 17):
    put(img, px, 11, y[3] if 8 < px < 16 else y[0])
    put(img, px, 12, y[4] if px % 2 == 0 else y[2])
  put(img, 7, 11, b[0])
  put(img, 17, 11, b[0])

  # Golden fringe tassels spilling down at y=13..14
  for px in range(8, 17):
    if px % 2 == 0:
      put(img, px, 13, y[4])
      put(img, px, 14, y[2])
    else:
      put(img, px, 13, y[1])
      put(img, px, 14, y[0])

  return img


def make_royal_bath():
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  cop = P["floorwood"]  # Rich burnished copper ramp (6 shades)
  rooft = P["rooftile"]  # Extra copper highlights
  wat = P["glass"]  # Pale aqua water ramp
  gld = P["yellow"]  # Gilded claw feet ramp
  blu = P["blue"]  # Folded blue towel ramp
  ink = P["ink"]

  # 1. Soft oval contact shadow under bathtub (y=24..30)
  for y in range(23, 31):
    for x in range(4, 44):
      dx = (x - 23.5) / 19.5
      dy = (y - 26.5) / 3.8
      d = dx * dx + dy * dy
      if d <= 1.0:
        put(img, x, y, ink[0] if d < 0.75 else ink[1])

  # 2. Back gilded claw feet peeking out at left/right rear corners
  # Back-left foot (x=4..7, y=19..23)
  rect(img, 4, 20, 6, 22, gld[0])
  put(img, 5, 20, gld[3])
  put(img, 5, 21, gld[2])
  put(img, 4, 22, gld[3])
  # Back-right foot (x=40..43, y=19..23)
  rect(img, 41, 20, 43, 22, gld[0])
  put(img, 42, 20, gld[2])
  put(img, 42, 21, gld[1])
  put(img, 43, 22, gld[2])

  # 3. Copper tub exterior body (3/4 top-down curved basin beneath rim)
  # For each column x in 3..44, compute top rim edge and bottom base curve
  for x in range(3, 45):
    nx = (x - 23.5) / 20.5  # -1.0 to 1.0
    if abs(nx) > 1.0:
      continue
    # Bottom profile of the copper basin
    y_bot = int(round(26.5 - 4.5 * (1.0 - math.sqrt(max(0.0, 1.0 - nx * nx)))))
    # Top start of front wall (just under the rim ellipse)
    y_top = int(round(9.5 + 5.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    for y in range(10, y_bot + 1):
      # Horizontal cylinder lighting (light from top-left)
      if x == 3 or x == 44 or y == y_bot:
        col = cop[0]
      elif y == y_bot - 1:
        col = cop[1]
      else:
        if nx < -0.65:
          col = cop[2]
        elif nx < -0.25:
          col = cop[5]  # specular copper sheen on front-left curve
        elif nx < 0.15:
          col = cop[4]
        elif nx < 0.55:
          col = cop[3]
        elif nx < 0.82:
          col = cop[2]
        else:
          col = cop[1]
        # Vertical metallic gradient and cast shadow directly under rolled rim
        if y == y_top + 1:
          col = cop[1]
        elif y == y_top + 2 and col in (cop[4], cop[5]):
          col = cop[3]
        elif y > y_bot - 3 and col in (cop[4], cop[5]):
          col = cop[3]
      put(img, x, y, col)

  # Decorative hammered copper waist band across front wall
  for x in range(5, 43):
    nx = (x - 23.5) / 20.5
    y_band = int(round(19.0 + 3.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
    put(img, x, y_band, cop[1])
    put(
        img,
        x,
        y_band + 1,
        rooft[6] if -0.55 < nx < -0.15 else (cop[4] if nx < 0.3 else cop[2]),
    )
    if x % 3 == 0:
      put(img, x, y_band + 1, cop[0])

  # 4. High Rolled Rim & Pale Water Interior (Top Plane: y=2..17, height=16px = 50% of tub)
  cx, cy = 23.5, 9.5
  rx_out, ry_out = 21.5, 7.5
  rx_in, ry_in = 17.5, 4.8

  for y in range(1, 19):
    for x in range(1, 47):
      dx = x - cx
      dy = y - cy
      d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
      d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2

      if d_out <= 1.0:
        if d_in <= 1.0:
          # Inside the tub: inner copper wall at top, pale water below
          # Shift water plane 2px down from inner rim back edge to show inner copper wall
          dx_w = x - cx
          dy_w = y - (cy + 1.2)
          d_wat = (dx_w / 17.0) ** 2 + (dy_w / 4.2) ** 2
          if d_wat <= 1.0:
            # Pale water surface
            if d_wat > 0.82 and dy_w < 0:
              put(img, x, y, wat[3])  # darker water edge against back copper wall
            elif d_wat > 0.85:
              put(img, x, y, wat[6])  # bright meniscus foam edge
            else:
              # Water gradient (lighter top-left to deeper bottom-right)
              w_shade = wat[5] if (dx + dy * 2) < 4 else wat[4]
              put(img, x, y, w_shade)
          else:
            # Inner copper back wall above water line
            if dx < -3:
              put(img, x, y, cop[2])
            elif dx < 5:
              put(img, x, y, cop[3])
            else:
              put(img, x, y, cop[4])
        else:
          # High Rolled Copper Rim (ring between d_in and d_out)
          if d_out > 0.86:
            put(img, x, y, cop[0])  # outer rim outline
          elif d_in < 1.22:
            put(img, x, y, cop[0] if dy < 0 else cop[1])  # inner rim lip
          else:
            # Rounded tube cross-section of the rolled rim
            mid_d = (math.sqrt(d_out) - math.sqrt(d_in)) / (1.0 - math.sqrt(d_in / d_out))
            # Top-left highlight on rim roll
            if dy < 0 and dx < 8:
              col = rooft[6] if -0.45 < (dx / rx_out) < 0.1 else cop[5]
            elif dy >= 0 and dx < 4:
              col = cop[5] if mid_d < 0.65 else cop[3]
            elif dx >= 8:
              col = cop[3] if mid_d < 0.6 else cop[2]
            else:
              col = cop[4]
            put(img, x, y, col)

  # Crisp water surface ripples and specular sparkles
  ripples = [
      (13, 9, wat[6]),
      (14, 9, wat[6]),
      (15, 9, wat[6]),
      (16, 9, wat[6]),
      (17, 9, wat[6]),
      (19, 8, wat[6]),
      (20, 8, wat[6]),
      (21, 8, wat[6]),
      (25, 11, wat[6]),
      (26, 11, wat[6]),
      (27, 11, wat[6]),
      (28, 11, wat[6]),
      (29, 11, wat[6]),
      (16, 12, wat[6]),
      (17, 12, wat[6]),
      (18, 12, wat[6]),
      (31, 9, wat[3]),
      (32, 9, wat[3]),
      (33, 9, wat[3]),
  ]
  for rx, ry, rcol in ripples:
    put(img, rx, ry, rcol)

  # 5. Folded Blue Towel draped over the near side (front-left rim, x=11..21, y=12..24)
  # Top plane of towel curving over the rolled rim (y=12..15)
  for y in range(12, 16):
    for x in range(11, 22):
      if x == 11 or x == 21 or y == 12:
        put(img, x, y, blu[0])
      elif y == 13:
        put(img, x, y, blu[5] if x < 18 else blu[4])
      elif y == 14:
        put(img, x, y, blu[4] if x < 19 else blu[3])
      else:
        put(img, x, y, blu[3])

  # Front vertical drape of folded towel hanging down exterior wall (y=16..23)
  for y in range(16, 24):
    for x in range(11, 22):
      if x == 11 or x == 21 or y == 23:
        put(img, x, y, blu[0])
      elif x == 19:
        # Step-in crease showing two thick folded towel layers
        put(img, x, y, blu[1])
      elif x == 20:
        put(img, x, y, blu[3] if y < 21 else blu[2])
      elif y == 21:
        # Decorative woven stripe near bottom hem of towel
        put(img, x, y, P["coolwhite"][4] if x < 17 else P["coolwhite"][2])
      else:
        shade = blu[4] if x < 15 and y < 19 else (blu[3] if x < 17 else blu[2])
        if y == 22:
          shade = blu[1]
        put(img, x, y, shade)

  # Cast shadow from towel onto copper tub wall along right & bottom edge of towel
  for y in range(16, 24):
    put(img, 22, y, cop[0] if y < 20 else cop[1])
  for x in range(12, 22):
    put(img, x, 24, cop[0])

  # 6. Two ornate Gilded Claw Feet on the near side (front-left and front-right)
  def draw_claw_foot(fx, fy, is_left):
    # Ornamental upper bracket gripping tub wall
    for dy in range(-3, 2):
      for dx in range(-2, 3):
        if abs(dx) + abs(dy) <= 3:
          put(img, fx + dx, fy + dy, gld[0])
    put(img, fx - 1, fy - 2, gld[4])
    put(img, fx, fy - 2, gld[5])
    put(img, fx + 1, fy - 2, gld[3])
    put(img, fx - 1, fy - 1, gld[4])
    put(img, fx, fy - 1, gld[4])
    put(img, fx + 1, fy - 1, gld[2])
    put(img, fx, fy, gld[3])
    # Three talons gripping a golden ball at base (fy+1..fy+3)
    for dx in range(-3, 4):
      put(img, fx + dx, fy + 1, gld[0])
      put(img, fx + dx, fy + 2, gld[0])
    put(img, fx - 2, fy + 1, gld[4])
    put(img, fx, fy + 1, gld[5])
    put(img, fx + 2, fy + 1, gld[3])
    put(img, fx - 2, fy + 2, gld[3])
    put(img, fx, fy + 2, gld[4])
    put(img, fx + 2, fy + 2, gld[2])
    # Bottom outline under claws
    for dx in range(-2, 3):
      put(img, fx + dx, fy + 3, gld[0])

  draw_claw_foot(9, 25, True)
  draw_claw_foot(38, 25, False)

  return img


def make_linen_press():
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  oak = P["wood"]  # Warm oak frame ramp (7 shades)
  ced = P["cedar"]  # Lighter wood for turned screw & highlights
  lin = P["white"]  # Folded white linen stack ramp (7 shades)
  brs = P["yellow"]  # Brass drawer pulls ramp
  ink = P["ink"]

  # 1. Soft contact shadow at base (y=44..47)
  rect(img, 2, 45, 29, 46, ink[0])
  rect(img, 1, 44, 30, 45, ink[1])
  rect(img, 3, 46, 28, 47, ink[0])

  # 2. Lower Oak Cabinet Box & Legs (y=26..45)
  # Left & right sturdy corner feet (y=42..45)
  rect(img, 2, 42, 6, 45, oak[0])
  rect(img, 3, 42, 5, 44, oak[3])
  put(img, 3, 42, oak[4])
  rect(img, 25, 42, 29, 45, oak[0])
  rect(img, 26, 42, 28, 44, oak[2])

  # Cabinet body outline (x=2..29, y=27..42)
  rect(img, 2, 27, 29, 42, oak[0])
  # Cabinet front face interior (x=3..28, y=28..41)
  for y in range(28, 42):
    for x in range(3, 29):
      col = oak[4] if x < 10 else (oak[3] if x < 23 else oak[2])
      if y == 28:
        col = oak[2]  # shadow under press table lip
      elif y == 41:
        col = oak[1]
      put(img, x, y, col)

  # Bottom Drawer Inset Frame (x=5..26, y=31..39)
  rect(img, 5, 31, 26, 39, oak[0])
  for y in range(32, 39):
    for x in range(6, 26):
      if y == 32:
        col = oak[5] if x < 18 else oak[4]
      elif y == 38:
        col = oak[1]
      elif x == 6:
        col = oak[5]
      elif x == 25:
        col = oak[2]
      else:
        col = oak[4] if x < 16 else oak[3]
        # subtle horizontal wood grain
        if (x + y * 3) % 7 == 0:
          col = oak[3] if col == oak[4] else oak[2]
      put(img, x, y, col)

  # Two Brass Pulls on the bottom drawer (left pull around x=9..12, right pull around x=19..22)
  for px in (9, 19):
    # Backplate shadow/outline
    rect(img, px - 1, 34, px + 3, 37, brs[0])
    # Gleaming brass backplate and drop bail handle
    put(img, px, 34, brs[5])
    put(img, px + 1, 34, brs[4])
    put(img, px + 2, 34, brs[3])
    put(img, px, 35, brs[4])
    put(img, px + 1, 35, brs[1])  # hollow under handle
    put(img, px + 2, 35, brs[3])
    put(img, px, 36, brs[4])
    put(img, px + 1, 36, brs[5])  # bottom of drop ring
    put(img, px + 2, 36, brs[3])

  # 3. Lower Fixed Jaw / Press Table Top Plane (y=24..28)
  # Overhangs the cabinet slightly (x=1..30)
  rect(img, 1, 24, 30, 28, oak[0])
  for x in range(2, 30):
    put(img, x, 25, oak[6] if x < 18 else oak[5])  # top plane highlight
    put(img, x, 26, oak[5] if x < 20 else oak[4])  # top plane mid
    put(img, x, 27, oak[3] if x < 18 else oak[2])  # front edge thickness

  # 4. Left & Right Vertical Frame Uprights (Behind/Beside Jaws, y=7..26)
  # Left upright post (x=2..5, y=7..26)
  for y in range(7, 26):
    put(img, 2, y, oak[0])
    put(img, 3, y, oak[5] if y % 5 != 0 else oak[4])
    put(img, 4, y, oak[4])
    put(img, 5, y, oak[0])

  # Right upright post (x=26..29, y=7..26)
  for y in range(7, 26):
    put(img, 26, y, oak[0])
    put(img, 27, y, oak[3])
    put(img, 28, y, oak[2] if y % 5 != 0 else oak[1])
    put(img, 29, y, oak[0])

  # Back backboard shadow behind the screw and linen stack (x=6..25, y=9..24)
  for y in range(9, 25):
    for x in range(6, 26):
      put(img, x, y, P["darkwood"][1] if x > 18 else P["darkwood"][2])

  # 5. Stack of Folded White Linen Between the Jaws (x=6..25, y=18..25)
  # 3 distinct folded layers compressed between upper pressing jaw and lower table
  rect(img, 6, 18, 25, 25, lin[0])
  for layer_idx, ly in enumerate((19, 21, 23)):
    for x in range(7, 25):
      # Rounded folded edges on left and right of each cloth layer
      if x == 7:
        put(img, x, ly, lin[5])
        put(img, x, ly + 1, lin[3])
      elif x == 24:
        put(img, x, ly, lin[3])
        put(img, x, ly + 1, lin[1])
      else:
        # Top half of folded sheet is bright white, crease line below is shaded
        top_c = lin[6] if x < 17 else lin[5]
        bot_c = lin[3] if x < 17 else lin[2]
        # Center fold pleat detail
        if x == 15:
          top_c = lin[4]
        elif x == 16:
          top_c = lin[6]
        put(img, x, ly, top_c)
        put(img, x, ly + 1, bot_c)

  # 6. Upper Moving Pressing Jaw / Platen (x=5..26, y=14..18)
  # Visible 3/4 top plane (y=14..16) and sturdy front face (y=17..18)
  rect(img, 5, 14, 26, 18, oak[0])
  for x in range(6, 26):
    put(img, x, 15, oak[6] if x < 16 else oak[5])  # top plane of upper jaw
    put(img, x, 16, oak[5] if x < 18 else oak[4])  # top plane front lip
    put(img, x, 17, oak[3] if x < 16 else oak[2])  # front edge of upper jaw

  # Wooden thrust block collar where screw meets upper jaw (x=11..20, y=13..15)
  rect(img, 11, 13, 20, 15, oak[0])
  for x in range(12, 20):
    put(img, x, 14, oak[5] if x < 16 else oak[3])

  # 7. Broad Wooden Screw Under Upper Crossbeam (x=11..20, y=7..14)
  # Thick threaded wooden spindle with diagonal spiral ridges
  for y in range(7, 14):
    put(img, 11, y, ced[0])
    put(img, 20, y, ced[0])
    is_ridge = (y % 2 == 1)
    for x in range(12, 20):
      if is_ridge:
        # Protruding screw thread ridge
        col = (
            ced[6]
            if x in (13, 14)
            else (ced[5] if x in (12, 15, 16) else (ced[4] if x == 17 else ced[2]))
        )
      else:
        # Root groove between threads
        col = (
            ced[4]
            if x in (13, 14)
            else (ced[3] if x in (12, 15, 16) else (ced[2] if x == 17 else ced[1]))
        )
      put(img, x, y, col)
    # Extending thread profile by 1px on alternating sides for unmistakable spiral tooth silhouette
    if is_ridge:
      put(img, 10, y, ced[0])
      put(img, 11, y, ced[5])
      put(img, 20, y, ced[2])
      put(img, 21, y, ced[0])

  # Turned wooden handle/lever bar passing through the screw collar above the platen (y=12..13)
  rect(img, 7, 12, 24, 13, ced[0])
  for x in range(8, 24):
    if 11 <= x <= 20:
      # Hub collar with central socket hole
      put(img, x, 12, ced[5] if x < 16 else ced[3])
      put(img, x, 13, ced[3] if x < 16 else ced[2])
    else:
      # Handle lever arms sticking out left and right
      put(img, x, 12, ced[6] if x < 11 else ced[4])
  put(img, 15, 12, ced[0])
  put(img, 16, 12, ced[1])

  # 8. Heavy Upper Crossbeam & 3/4 Top Plane (x=1..30, y=1..8)
  # Top plane occupies y=1..5, front beam face occupies y=6..8
  rect(img, 1, 2, 30, 8, oak[0])
  rect(img, 2, 1, 29, 2, oak[0])

  # Top surface of the upper crossbeam (y=2..5)
  for y in range(2, 6):
    for x in range(2, 30):
      if y == 2:
        col = oak[6] if x < 22 else oak[5]
      elif y == 5:
        col = oak[6] if x < 18 else oak[5]  # bright front edge of top plane
      else:
        col = oak[5] if x < 20 else oak[4]
        if (x + y * 2) % 6 == 0:
          col = oak[4]
      put(img, x, y, col)

  # Top wooden nut cap and screw finial protruding from center of upper crossbeam (x=11..20, y=0..4)
  rect(img, 11, 1, 20, 4, oak[0])
  for x in range(12, 20):
    put(img, x, 2, ced[6] if x < 16 else ced[4])
    put(img, x, 3, ced[4] if x < 16 else ced[3])
  # Screw top knob emerging at y=0..1
  rect(img, 13, 0, 18, 1, ced[0])
  put(img, 14, 1, ced[6])
  put(img, 15, 1, ced[5])
  put(img, 16, 1, ced[4])
  put(img, 17, 1, ced[3])

  # Front face of upper crossbeam (y=6..7) with pegged mortise tenon joints at corners
  for y in range(6, 8):
    for x in range(2, 30):
      col = oak[4] if x < 12 else (oak[3] if x < 23 else oak[2])
      if y == 7:
        col = oak[2] if x < 20 else oak[1]
      put(img, x, y, col)
  # Wooden joint dowels on crossbeam ends
  put(img, 4, 6, ced[5])
  put(img, 27, 6, ced[3])

  return img


def main():
  random.seed(42)
  out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
  pathlib.Path(out_dir).mkdir(parents=True, exist_ok=True)

  sprites = [
      ("fa-tapestry-rolls", (32, 16), make_tapestry_rolls()),
      ("fa-royal-bath", (48, 32), make_royal_bath()),
      ("fa-linen-press", (32, 48), make_linen_press()),
  ]

  for sprite_id, expected_size, img in sprites:
    if img.size != expected_size:
      raise ValueError(
          f"{sprite_id}: Expected size {expected_size}, got {img.size}"
      )
    validate_and_save(img, out_dir, sprite_id)


if __name__ == "__main__":
  main()