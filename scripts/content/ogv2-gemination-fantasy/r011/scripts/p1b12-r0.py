import os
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def verify_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"Invalid color {(r,g,b)} at ({x},{y}) in {path}"
        )
  img.save(path, "PNG")


def put(px, w, h, x, y, col):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = col


def rect(px, w, h, x0, y0, x1, y1, col):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put(px, w, h, x, y, col)


def make_swage_block():
  w, h = 16, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  st = P["steel"]
  ku = P["kuro"]
  ink = P["ink"]

  # Contact shadow at base (y=13..14)
  rect(px, w, h, 2, 13, 14, 14, ink[0])
  put(px, w, h, 1, 13, ink[0])
  put(px, w, h, 15, 13, ink[0])
  put(px, w, h, 2, 14, (0, 0, 0, 0))

  # Main squat gunmetal block silhouette (x=1..14, y=2..13)
  # Top face: y=2..7, Front face: y=8..13
  rect(px, w, h, 1, 2, 14, 13, st[0])
  # Round corner top pixels
  put(px, w, h, 1, 2, (0, 0, 0, 0))
  put(px, w, h, 14, 2, (0, 0, 0, 0))
  put(px, w, h, 1, 13, (0, 0, 0, 0))
  put(px, w, h, 14, 13, (0, 0, 0, 0))

  # Bright upper face fill (x=2..13, y=3..7)
  rect(px, w, h, 2, 3, 13, 7, st[4])
  # Top-left bright light hit on upper face
  rect(px, w, h, 2, 3, 12, 3, st[5])
  rect(px, w, h, 2, 4, 4, 6, st[5])
  put(px, w, h, 13, 6, st[3])
  put(px, w, h, 13, 7, st[3])

  # Deep semicircular notches cut into the front edge (y=7..8)
  # Left notch at x=3..5, Right notch at x=10..12
  # Front bevel highlight (y=8) interrupted by the two semicircular notches
  for x in range(2, 14):
    put(px, w, h, x, 8, st[6] if x < 10 else st[5])

  # Carve Left Semicircular Notch (centered at x=4, front edge y=7..9)
  put(px, w, h, 3, 7, st[2])
  put(px, w, h, 4, 6, st[1])
  put(px, w, h, 5, 7, st[3])
  rect(px, w, h, 3, 8, 5, 9, ku[1])
  put(px, w, h, 4, 7, ku[0])
  put(px, w, h, 4, 9, ku[2])  # inner swage groove depth
  put(px, w, h, 5, 8, st[4])  # right inner wall catches top-left light
  put(px, w, h, 3, 10, st[2])
  put(px, w, h, 4, 10, st[1])
  put(px, w, h, 5, 10, st[3])

  # Carve Right Semicircular Notch (centered at x=11, front edge y=7..9)
  put(px, w, h, 10, 7, st[2])
  put(px, w, h, 11, 6, st[1])
  put(px, w, h, 12, 7, st[3])
  rect(px, w, h, 10, 8, 12, 9, ku[1])
  put(px, w, h, 11, 7, ku[0])
  put(px, w, h, 11, 9, ku[2])
  put(px, w, h, 12, 8, st[4])  # inner light catch
  put(px, w, h, 10, 10, st[1])
  put(px, w, h, 11, 10, st[1])
  put(px, w, h, 12, 10, st[2])

  # Center bridge between notches on front edge (x=6..9, y=8)
  rect(px, w, h, 6, 8, 9, 8, st[6])

  # Square hole on left-upper face (x=3..5, y=3..5)
  rect(px, w, h, 3, 3, 5, 5, ku[0])
  put(px, w, h, 3, 3, st[1])  # inner shadow rim
  put(px, w, h, 4, 3, st[1])
  put(px, w, h, 3, 4, st[1])
  put(px, w, h, 5, 5, st[5])  # bottom-right rim highlight

  # Round hole on right-upper face (x=9..12, y=3..6)
  put(px, w, h, 10, 3, st[1])
  put(px, w, h, 11, 3, st[1])
  put(px, w, h, 9, 4, st[1])
  put(px, w, h, 10, 4, ku[0])
  put(px, w, h, 11, 4, ku[0])
  put(px, w, h, 12, 4, ku[1])
  put(px, w, h, 9, 5, ku[0])
  put(px, w, h, 10, 5, ku[0])
  put(px, w, h, 11, 5, ku[1])
  put(px, w, h, 12, 5, st[5])
  put(px, w, h, 10, 6, st[5])
  put(px, w, h, 11, 6, st[6])

  # Front face depth & shading (y=9..12)
  for y in range(9, 13):
    for x in range(2, 14):
      if (x in (3, 4, 5) or x in (10, 11, 12)) and y <= 10:
        continue
      if y == 9:
        col = st[3] if x < 10 else st[2]
      elif y == 10:
        col = st[2] if x < 11 else st[1]
      elif y == 11:
        col = st[2] if x < 8 else st[1]
      else:
        col = st[1]
      put(px, w, h, x, y, col)

  # Side semicircular grooves running down the front face under the notches
  for y in range(10, 13):
    put(px, w, h, 3, y, st[1])
    put(px, w, h, 4, y, ku[1])
    put(px, w, h, 5, y, st[3])
    put(px, w, h, 10, y, st[1])
    put(px, w, h, 11, y, ku[1])
    put(px, w, h, 12, y, st[2])

  # Bottom arch recess / side swage indent
  put(px, w, h, 7, 11, ku[1])
  put(px, w, h, 8, 11, ku[1])
  put(px, w, h, 7, 12, ku[0])
  put(px, w, h, 8, 12, ku[0])

  return img


def draw_tyre(px, w, h, cx, cy, rx, ry, band_w, st, ku):
  # Draws an elliptical iron tyre in 3/4 view with top rim breadth (band_w) and hollow center
  for y in range(max(0, cy - ry - 2), min(h, cy + ry + 3)):
    for x in range(max(0, cx - rx - 2), min(w, cx + rx + 3)):
      # Check outer ellipse and inner ellipse for front face of tyre
      dx = x - cx
      dy = y - cy
      d_outer = (dx * dx) / float(rx * rx) + (dy * dy) / float(ry * ry)

      # Offset back edge of the tyre band (shifted up-left by band_w)
      dx_b = x - (cx - 2)
      dy_b = y - (cy - band_w)
      d_back = (dx_b * dx_b) / float(rx * rx) + (dy_b * dy_b) / float(
          ry * ry
      )

      in_front_outer = d_outer <= 1.0
      in_back_outer = d_back <= 1.0

      # Inner hole of the tyre (open center)
      irx = rx - 3
      iry = ry - 3
      d_inner_front = (dx * dx) / float(irx * irx) + (dy * dy) / float(
          iry * iry
      )
      d_inner_back = (dx_b * dx_b) / float(irx * irx) + (
          dy_b * dy_b
      ) / float(iry * iry)

      # A pixel is part of the tyre if:
      # 1) On the front ring: inside front outer and outside front inner
      # 2) On the outer cylindrical top/left tread: between back outer and front outer (where x <= cx+4 or y <= cy+2)
      # 3) On the inner cylindrical bottom/right wall visible through the hole: inside front inner but outside back inner
      on_front_ring = in_front_outer and (d_inner_front > 0.92)
      on_outer_tread = (
          in_back_outer
          and not in_front_outer
          and (dx <= rx - 2 and dy <= ry - 2)
      )
      on_inner_tread = (
          (d_inner_front <= 0.92)
          and (d_inner_back > 0.95)
          and (dx > -irx + 1 and dy > -iry + 1)
      )

      if on_front_ring or on_outer_tread or on_inner_tread:
        # Determine outline vs shaded iron surface
        if on_outer_tread:
          if d_back > 0.86:
            col = st[0]
          else:
            # Top-left bright metallic tread plane
            if dy < -ry * 0.4:
              col = st[6] if dx < 2 else st[5]
            elif dx < -rx * 0.3:
              col = st[5]
            else:
              col = st[4]
        elif on_front_ring:
          if d_outer > 0.87 or d_inner_front < 1.08:
            # Outline or inner bevel edge
            if d_outer > 0.87:
              col = st[0]
            else:
              # Inner edge highlight on top-left or dark edge on bottom-right
              col = st[5] if (dx < 0 and dy < 0) else st[1]
          else:
            # Front ring face shading
            if dx < 0 and dy < 0:
              col = st[4]
            elif dx > 2 and dy > 2:
              col = st[1]
            else:
              col = st[3] if dy < 0 else st[2]
        else:
          # Inner visible barrel wall through the center hole
          if d_inner_back < 1.12:
            col = st[0]
          else:
            col = ku[3] if (dx > 0 and dy > 0) else ku[2]
        put(px, w, h, x, y, col)


def make_wheel_tyres():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  st = P["steel"]
  ku = P["kuro"]
  wd = P["wood"]
  rt = P["rooftile"]
  ink = P["ink"]

  # Contact shadow underneath oak shoe (y=28..30, x=3..28)
  rect(px, w, h, 4, 29, 27, 30, ink[0])
  rect(px, w, h, 3, 28, 28, 29, ink[0])
  put(px, w, h, 3, 30, (0, 0, 0, 0))
  put(px, w, h, 28, 30, (0, 0, 0, 0))

  # Draw 3 offset iron wheel tyres from back-left to front-right
  # Tyre 1 (back-left, highest/leftmost): center=(12, 13)
  draw_tyre(px, w, h, 12, 13, 9, 11, 2, ku, st)

  # Tyre 2 (middle, slightly lower and right): center=(16, 15)
  draw_tyre(px, w, h, 16, 15, 9, 11, 2, st, ku)

  # Tyre 3 (front-right, lowest and rightmost): center=(20, 16)
  draw_tyre(px, w, h, 20, 16, 9, 11, 2, st, ku)

  # Add crisp top-left specular gleam on each tyre's upper rim so their offset centers read clearly
  for cx, cy in ((12, 13), (16, 15), (20, 16)):
    put(px, w, h, cx - 3, cy - 11, st[6])
    put(px, w, h, cx - 2, cy - 11, st[6])
    put(px, w, h, cx - 1, cy - 11, st[5])
    put(px, w, h, cx - 5, cy - 10, st[5])

  # Low oak shoe (trough/cradle at the bottom holding the three tyres: x=4..27, y=22..28)
  # Back lip of oak shoe visible behind/around tyres at y=21..22
  rect(px, w, h, 5, 21, 26, 22, wd[0])
  rect(px, w, h, 6, 22, 25, 22, wd[3])

  # Top plank edge of front wall of oak shoe (y=23..24)
  rect(px, w, h, 4, 23, 27, 28, wd[0])
  rect(px, w, h, 5, 23, 26, 24, wd[5])
  for x in range(5, 26):
    if x % 4 == 0:
      put(px, w, h, x, 23, wd[4])
    elif x < 16:
      put(px, w, h, x, 23, wd[6])

  # Sloped/chiseled cradle notch in the middle of the oak shoe top face
  rect(px, w, h, 8, 23, 23, 23, wd[2])
  rect(px, w, h, 9, 24, 22, 24, wd[5])

  # Front vertical face of the oak shoe (y=25..27)
  for y in range(25, 28):
    for x in range(5, 27):
      if y == 25:
        col = wd[4] if x < 18 else wd[3]
      elif y == 26:
        col = wd[3] if x < 16 else wd[2]
      else:
        col = wd[2] if x < 14 else wd[1]
      put(px, w, h, x, y, col)

  # Oak wood grain & heavy iron corner bolts on the shoe
  put(px, w, h, 6, 26, ku[1])
  put(px, w, h, 25, 26, ku[1])
  rect(px, w, h, 10, 26, 13, 26, wd[2])
  rect(px, w, h, 18, 25, 21, 25, wd[2])

  # Rusty strap clasping the three rims together near the floor (around y=19..22, x=7..25)
  # Left side of strap wrapping the three front rims (x=7..15, y=19..22)
  rect(px, w, h, 7, 19, 16, 22, rt[0])
  rect(px, w, h, 8, 19, 15, 19, rt[5])  # top edge highlight of rusty strap
  rect(px, w, h, 8, 20, 15, 20, rt[4])  # rusty orange-brown body
  rect(px, w, h, 8, 21, 15, 21, rt[3])  # lower shaded strap
  # Buckle / rivet in middle of strap
  put(px, w, h, 11, 20, rt[6])
  put(px, w, h, 12, 20, rt[2])
  put(px, w, h, 14, 20, rt[5])

  # Right side of strap clasping the back/right side of the rims near the shoe (x=21..27, y=20..22)
  rect(px, w, h, 21, 20, 27, 22, rt[0])
  rect(px, w, h, 22, 20, 26, 20, rt[4])
  rect(px, w, h, 22, 21, 26, 21, rt[2])

  return img


def draw_pipe_segment(px, w, h, bx, by, length, dx_step, dy_step, r, st, ku, ink):
  # Draws one cast-iron cylinder extending from back-right to front-left (bx, by)
  # Vector from front-left bore (bx, by) to back-right end is (+1, -0.5)
  for s in range(length, -1, -1):
    cx = int(round(bx + s * dx_step))
    cy = int(round(by + s * dy_step))
    is_back_cap = s >= length - 1
    for dy in range(-r, r + 1):
      for dx in range(-r, r + 1):
        dist2 = dx * dx + dy * dy
        if dist2 <= r * r + 1:
          x, y = cx + dx, cy + dy
          # Outer outline on edge of cylinder
          if dist2 >= (r - 1) * (r - 1) + 1 or is_back_cap:
            put(px, w, h, x, y, ku[0])
          else:
            # Cylindrical shading across the top-left to bottom-right cross-section
            shade_val = dx + dy * 1.3
            if shade_val < -2.2:
              col = ku[5]
            elif shade_val < -0.8:
              col = ku[6]  # specular ridge along top-left of pipe
            elif shade_val < 0.8:
              col = ku[4]
            elif shade_val < 2.2:
              col = ku[3]
            else:
              col = ku[1]
            put(px, w, h, x, y, col)


def draw_pipe_bore(px, w, h, bx, by, r, st, ku, ink):
  # Flanged cast-iron mouth and deep black bore at (bx, by)
  for dy in range(-r, r + 1):
    for dx in range(-r, r + 1):
      dist2 = dx * dx + dy * dy
      x, y = bx + dx, by + dy
      if dist2 <= r * r + 1:
        if dist2 >= (r - 1) * (r - 1) + 1:
          # Outer dark outline of pipe flange
          put(px, w, h, x, y, ku[0])
        elif dist2 >= (r - 2) * (r - 2):
          # Cast-iron wall thickness ring around the bore
          if dx + dy < 0:
            put(px, w, h, x, y, st[5])
          elif dx + dy > 1:
            put(px, w, h, x, y, st[2])
          else:
            put(px, w, h, x, y, st[4])
        else:
          # Deep black bore interior
          if dx > 0 and dy > 0 and dist2 >= (r - 3) * (r - 3):
            put(px, w, h, x, y, ku[1])  # subtle inner rim catch
          else:
            put(px, w, h, x, y, ink[0])


def make_pipe_bundle():
  w, h = 48, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  st = P["steel"]
  ku = P["kuro"]
  wd = P["wood"]
  fw = P["floorwood"]
  rt = P["rooftile"]
  ink = P["ink"]

  # Contact shadow under timber skids and pipe bundle
  rect(px, w, h, 4, 26, 38, 29, ink[0])
  rect(px, w, h, 12, 24, 44, 27, ink[0])
  rect(px, w, h, 6, 28, 34, 30, ink[0])

  # Back timber skid (under the rear of the pipe bundle: x=17..45, y=19..24)
  rect(px, w, h, 18, 19, 44, 23, wd[0])
  rect(px, w, h, 19, 19, 43, 20, wd[5])
  rect(px, w, h, 19, 21, 43, 22, wd[3])
  # Right-hand end grain of back timber skid (x=41..44, y=20..22)
  rect(px, w, h, 41, 20, 43, 22, fw[4])
  put(px, w, h, 42, 21, fw[2])

  # Front timber skid (under the front bores: x=5..35, y=24..29)
  rect(px, w, h, 5, 24, 35, 29, wd[0])
  rect(px, w, h, 6, 24, 34, 25, wd[6])  # bright top plane of timber skid
  rect(px, w, h, 6, 25, 34, 25, wd[5])
  rect(px, w, h, 6, 26, 34, 27, wd[3])  # front vertical face of skid
  rect(px, w, h, 6, 28, 34, 28, wd[2])
  # Left-front chiseled end of front skid (x=6..9, y=25..28)
  rect(px, w, h, 6, 25, 8, 28, wd[4])
  # Right-front end grain of front skid (x=31..34, y=25..28)
  rect(px, w, h, 31, 25, 34, 28, fw[4])
  put(px, w, h, 32, 26, fw[2])
  put(px, w, h, 33, 27, fw[3])

  # Six short cast-iron pipes arranged in a 3-2-1 triangular bundle
  # Bores face front-left; pipes recede toward back-right (+1.0, -0.45)
  # Draw order: back-right / bottom-right pipes first, top & front-left pipes last
  r = 4
  length = 21
  dx_s = 1.0
  dy_s = -0.42

  # Bottom row (3 pipes): from right to left so overlapping works cleanly, or left to right?
  # Since pipes go up-right (+x, -y), a pipe to the right has its body further right.
  # Wait: light & view is from top-left, and bores are on the front-left!
  # Because bores face front-left, the FRONT faces are at the left/bottom, and bodies go back-right.
  # Thus a pipe on the left is in front of or beside a pipe on the right. Let's check:
  # If bores are aligned in a plane facing front-left, that plane goes from left (x=9, y=19) to right (x=25, y=23).
  # In that front-left plane, a pipe at (25, 23) is closer to the bottom-front than (9, 19), while its body at x=25+s covers the right side.
  # Let's draw back-to-front by sorting pipes from lowest y-front to highest y-front within each tier, and bottom tier before upper tiers.

  bottom_row = [
      (9, 19),   # bottom-left pipe
      (17, 21),  # bottom-middle pipe
      (25, 23),  # bottom-right pipe
  ]
  middle_row = [
      (13, 13),  # mid-left pipe
      (21, 15),  # mid-right pipe
  ]
  top_row = [
      (17, 7),   # top-apex pipe
  ]

  # Draw bottom row bodies and bores
  for bx, by in bottom_row:
    draw_pipe_segment(px, w, h, bx, by, length, dx_s, dy_s, r, st, ku, ink)
    draw_pipe_bore(px, w, h, bx, by, r, st, ku, ink)

  # Draw middle row bodies and bores
  for bx, by in middle_row:
    draw_pipe_segment(px, w, h, bx, by, length, dx_s, dy_s, r, st, ku, ink)
    draw_pipe_bore(px, w, h, bx, by, r, st, ku, ink)

  # Draw top apex pipe body and bore
  for bx, by in top_row:
    draw_pipe_segment(px, w, h, bx, by, length, dx_s, dy_s, r, st, ku, ink)
    draw_pipe_bore(px, w, h, bx, by, r, st, ku, ink)

  # Re-stamp all 6 front-left bores cleanly so every bore and iron rim is 100% crisp and unobstructed
  for bx, by in bottom_row + middle_row + top_row:
    draw_pipe_bore(px, w, h, bx, by, r, st, ku, ink)

  # Broad copper strap over the top of the triangular pipe bundle (mid-way along the pipes, s=8..13)
  # Follows the triangular contour: up the left slope from bottom-left pipe to top pipe, across top pipe, and down the right side of the bundle
  strap_s_start = 7
  strap_s_end = 12
  for s in range(strap_s_start, strap_s_end + 1):
    is_edge = s == strap_s_start or s == strap_s_end
    # 1. Left sloped face of bundle: from bottom-left pipe (9,19) up to top pipe (17,7)
    for t in range(0, 15):
      frac = t / 14.0
      cx = (9 * (1 - frac) + 17 * frac) + s * dx_s - 2
      cy = (19 * (1 - frac) + 7 * frac) + s * dy_s - 2
      x, y = int(round(cx)), int(round(cy))
      if is_edge:
        put(px, w, h, x, y, rt[0])
      else:
        col = rt[6] if frac > 0.5 else rt[5]
        put(px, w, h, x, y, col)

    # 2. Top arch over the apex pipe (17,7)
    for dx_top in range(-2, 4):
      cx = 17 + s * dx_s + dx_top
      cy = 7 + s * dy_s - 4 + abs(dx_top) // 2
      x, y = int(round(cx)), int(round(cy))
      if is_edge:
        put(px, w, h, x, y, rt[0])
      else:
        put(px, w, h, x, y, rt[6] if dx_top <= 0 else rt[5])

    # 3. Right sloped face of bundle: from top pipe (17,7) down-right to bottom-right pipe (25,23) and down to the skid
    for t in range(0, 21):
      frac = t / 20.0
      cx = (17 * (1 - frac) + 25 * frac) + s * dx_s + 3
      cy = (7 * (1 - frac) + 23 * frac) + s * dy_s - 1
      x, y = int(round(cx)), int(round(cy))
      if is_edge:
        put(px, w, h, x, y, rt[0])
      else:
        if frac < 0.35:
          col = rt[5]
        elif frac < 0.75:
          col = rt[4]
        else:
          col = rt[3]
        put(px, w, h, x, y, col)

  # Copper buckle / clasp detail on the right slope of the broad strap
  rect(px, w, h, 31, 12, 33, 14, rt[1])
  put(px, w, h, 32, 12, rt[6])
  put(px, w, h, 32, 13, rt[5])

  return img


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-swage-block": make_swage_block(),
      "fa-wheel-tyres": make_wheel_tyres(),
      "fa-pipe-bundle": make_pipe_bundle(),
  }

  for name, img in sprites.items():
    out_path = os.path.join(out_dir, f"{name}.png")
    verify_and_save(img, out_path)


if __name__ == "__main__":
  main()