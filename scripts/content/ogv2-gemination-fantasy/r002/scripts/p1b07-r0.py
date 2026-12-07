import os
import sys
from PIL import Image

PALETTE = {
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


C = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def fill_rect(img, x0, y0, x1, y1, color):
  px = img.load()
  w, h = img.size
  for y in range(max(0, y0), min(h, y1 + 1)):
    for x in range(max(0, x0), min(w, x1 + 1)):
      px[x, y] = color


def set_px(img, x, y, color):
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), color)


def validate_image(img, name):
  px = img.load()
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_card_catalogue():
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  w = C["wood"]
  y_b = C["yellow"]
  cr = C["cream"]
  asph = C["asphalt"]

  # 1. Soft opaque contact shadow on floor
  fill_rect(img, 2, 43, 29, 46, asph[1])
  fill_rect(img, 3, 44, 28, 45, asph[0])
  set_px(img, 2, 43, (0, 0, 0, 0))
  set_px(img, 29, 43, (0, 0, 0, 0))
  set_px(img, 2, 46, (0, 0, 0, 0))
  set_px(img, 29, 46, (0, 0, 0, 0))

  # 2. Stepped top tier (y=2..8, x=4..27)
  fill_rect(img, 4, 2, 27, 8, w[0])
  # Top surface of upper step
  fill_rect(img, 5, 3, 26, 5, w[5])
  fill_rect(img, 5, 3, 25, 3, w[6])
  fill_rect(img, 5, 3, 5, 5, w[6])
  fill_rect(img, 26, 3, 26, 5, w[4])
  # Front edge of upper step
  fill_rect(img, 5, 6, 26, 6, w[1])
  fill_rect(img, 5, 7, 26, 8, w[3])
  fill_rect(img, 5, 7, 14, 7, w[4])

  # 3. Lower broader top tier (y=8..14, x=2..29) - total top plane is y=2..14 (13px ~30% height)
  fill_rect(img, 2, 8, 29, 14, w[0])
  # Top surface of lower step
  fill_rect(img, 3, 9, 28, 12, w[4])
  fill_rect(img, 3, 9, 27, 9, w[5])
  fill_rect(img, 3, 9, 4, 12, w[5])
  fill_rect(img, 27, 9, 28, 12, w[3])
  # Wood grain on lower step top
  fill_rect(img, 7, 10, 13, 10, w[5])
  fill_rect(img, 18, 11, 24, 11, w[3])
  # Front edge / molding lip of lower step
  fill_rect(img, 3, 13, 28, 13, w[6])
  set_px(img, 28, 13, w[4])
  fill_rect(img, 3, 14, 28, 14, w[0])

  # 4. Main Cabinet Body (y=15..41, x=3..28)
  fill_rect(img, 3, 15, 28, 41, w[0])
  fill_rect(img, 4, 15, 27, 40, w[1])  # dark cavity recesses between drawers

  # Left frame pillar (lit from top-left)
  fill_rect(img, 4, 15, 4, 40, w[4])
  fill_rect(img, 4, 15, 4, 26, w[5])
  # Right frame pillar (shaded)
  fill_rect(img, 27, 15, 27, 40, w[2])
  fill_rect(img, 27, 28, 27, 40, w[1])

  # Vertical dividers between drawer columns
  fill_rect(img, 11, 15, 11, 40, w[2])
  fill_rect(img, 12, 15, 12, 40, w[3])
  fill_rect(img, 19, 15, 19, 40, w[2])
  fill_rect(img, 20, 15, 20, 40, w[3])

  # Horizontal rail dividers between drawer rows
  for ry in (15, 23, 24, 31, 32, 39, 40):
    fill_rect(img, 5, ry, 26, ry, w[2] if ry % 2 == 1 else w[3])

  # 5. Drawers (3x3 grid = 9 brass-knobbed drawers)
  col_x = [(5, 10), (13, 18), (21, 26)]
  row_y = [(16, 22), (25, 30), (33, 38)]

  for r_idx, (y0, y1) in enumerate(row_y):
    for c_idx, (x0, x1) in enumerate(col_x):
      if r_idx == 1 and c_idx == 1:
        # Center drawer is pulled forward; draw dark interior recess behind it first
        fill_rect(img, x0, y0, x1, y1, w[0])
        continue

      # Closed drawer face
      base_c = w[3] if c_idx < 2 else w[2]
      hi_c = w[5] if c_idx == 0 else w[4]
      sh_c = w[1]

      fill_rect(img, x0, y0, x1, y1, base_c)
      fill_rect(img, x0, y0, x1, y0, hi_c)  # top bevel highlight
      fill_rect(img, x0, y0, x0, y1, hi_c)  # left bevel highlight
      fill_rect(img, x0, y1, x1, y1, sh_c)  # bottom shadow
      fill_rect(img, x1, y0, x1, y1, sh_c)  # right shadow

      # Brass label frame & knob in center of drawer
      kx = x0 + 2
      ky = y0 + 2
      # Small cream label card inside brass holder above/behind knob
      fill_rect(img, kx, ky - 1, kx + 1, ky - 1, cr[5])
      # Brass knob & plate
      set_px(img, kx, ky, y_b[5])
      set_px(img, kx + 1, ky, y_b[3])
      set_px(img, kx, ky + 1, y_b[2])
      set_px(img, kx + 1, ky + 1, y_b[0])

  # 6. Pulled-forward center drawer (row 1, col 1: x=13..18, pulled down/forward by 4px)
  # Cast shadow under and to the right of the pulled-out drawer
  fill_rect(img, 13, 35, 19, 36, w[0])
  fill_rect(img, 19, 27, 19, 35, w[0])

  # Drawer box side walls & open top showing blank cream cards
  fill_rect(img, 12, 24, 19, 34, w[0])
  # Left & right wooden drawer rails
  fill_rect(img, 13, 24, 13, 28, w[5])
  fill_rect(img, 18, 24, 18, 28, w[2])

  # Tightly packed row of blank cream catalogue cards visible from 3/4 top view
  # Back card edge
  fill_rect(img, 14, 23, 17, 23, cr[0])
  # Card #1 (back)
  fill_rect(img, 14, 24, 17, 24, cr[6])
  fill_rect(img, 14, 25, 17, 25, cr[3])  # shadow crease between cards
  # Card #2 (middle)
  fill_rect(img, 14, 26, 17, 26, cr[6])
  fill_rect(img, 14, 27, 17, 27, cr[4])
  # Card #3 (front visible card top edge + face peaking above drawer front)
  fill_rect(img, 14, 28, 17, 28, cr[6])

  # Pulled drawer front face (shifted down to y=29..34)
  fill_rect(img, 13, 29, 18, 34, w[4])
  fill_rect(img, 13, 29, 18, 29, w[6])  # bright top rim of pulled drawer front
  fill_rect(img, 13, 29, 13, 34, w[5])  # lit left rim
  fill_rect(img, 18, 29, 18, 34, w[2])  # shaded right rim
  fill_rect(img, 13, 34, 18, 34, w[1])  # shaded bottom rim

  # Brass knob & label on pulled drawer front
  fill_rect(img, 15, 30, 16, 30, cr[5])
  set_px(img, 15, 31, y_b[5])
  set_px(img, 16, 31, y_b[3])
  set_px(img, 15, 32, y_b[2])
  set_px(img, 16, 32, y_b[0])

  # 7. Cabinet Base Molding & Feet (y=41..44)
  fill_rect(img, 2, 41, 29, 42, w[0])
  fill_rect(img, 3, 41, 28, 41, w[4])
  fill_rect(img, 3, 41, 14, 41, w[5])
  fill_rect(img, 3, 42, 28, 42, w[2])

  # Left wooden foot (x=3..7, y=42..44)
  fill_rect(img, 3, 42, 7, 44, w[0])
  fill_rect(img, 4, 42, 6, 43, w[3])
  fill_rect(img, 4, 42, 4, 43, w[4])

  # Right wooden foot (x=24..28, y=42..44)
  fill_rect(img, 24, 42, 28, 44, w[0])
  fill_rect(img, 25, 42, 27, 43, w[2])
  fill_rect(img, 25, 42, 25, 43, w[3])

  return img


def draw_return_chute_box():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  tl = C["teal"]
  rd = C["red"]
  cr = C["cream"]
  yb = C["yellow"]
  asph = C["asphalt"]

  # 1. Soft opaque contact shadow on floor (y=27..30)
  fill_rect(img, 3, 27, 28, 30, asph[1])
  fill_rect(img, 4, 28, 27, 29, asph[0])
  set_px(img, 3, 27, (0, 0, 0, 0))
  set_px(img, 28, 27, (0, 0, 0, 0))
  set_px(img, 3, 30, (0, 0, 0, 0))
  set_px(img, 28, 30, (0, 0, 0, 0))

  # 2. Freestanding Teal Return Box Outer Silhouette (x=4..27, y=2..28)
  fill_rect(img, 4, 3, 27, 28, tl[0])
  fill_rect(img, 5, 2, 26, 2, tl[0])

  # 3. Sloping Top Plane (y=3..12 -> 10px of 26px height = ~38% top plane)
  # Back flat upper hood rim (y=3..4)
  fill_rect(img, 5, 3, 26, 4, tl[4])
  fill_rect(img, 5, 3, 25, 3, tl[5])  # top-left bright specular highlight
  fill_rect(img, 26, 3, 26, 4, tl[3])

  # Forward-sloping chute ramp (y=5..11)
  fill_rect(img, 5, 5, 26, 7, tl[4])
  fill_rect(img, 5, 8, 26, 10, tl[3])
  fill_rect(img, 5, 11, 26, 11, tl[2])

  # Raised side walls flanking the sloping top (x=5..6 on left, x=25..26 on right)
  fill_rect(img, 5, 4, 6, 11, tl[4])
  fill_rect(img, 5, 4, 5, 11, tl[5])  # lit outer-left edge
  fill_rect(img, 6, 5, 6, 11, tl[2])  # inner shadow of left side cheek
  fill_rect(img, 25, 4, 26, 11, tl[2])
  fill_rect(img, 25, 5, 25, 11, tl[4])  # lit inner-left face of right cheek
  fill_rect(img, 26, 4, 26, 11, tl[1])  # shaded outer-right edge

  # Front horizontal ridge where sloping top meets vertical front face (y=12)
  fill_rect(img, 5, 12, 26, 12, tl[5])
  fill_rect(img, 24, 12, 26, 12, tl[4])
  fill_rect(img, 5, 13, 26, 13, tl[0])  # crisp seam under top overhang

  # 4. Wide Return Slot on the Sloping Top (x=8..23, y=7..10)
  fill_rect(img, 8, 7, 23, 10, tl[0])  # dark open chute mouth
  fill_rect(img, 8, 6, 23, 6, tl[1])  # recessed upper bezel of slot
  fill_rect(img, 8, 11, 23, 11, tl[5])  # bright metallic lower lip of slot

  # 5. Red Book Being Swallowed by the Wide Slot (angled slightly, sticking out y=4..9, x=11..20)
  # Outline of the red book in darkest red ramp shade rd[0]
  fill_rect(img, 11, 4, 20, 9, rd[0])
  # Red front cover facing top-left light
  fill_rect(img, 12, 5, 18, 8, rd[3])
  fill_rect(img, 12, 5, 17, 5, rd[5])  # top edge highlight on book spine/cover
  fill_rect(img, 12, 5, 12, 8, rd[4])  # left edge highlight
  fill_rect(img, 13, 6, 17, 7, rd[4])  # book cover center sheen
  # Gold foil decoration dot on book cover
  set_px(img, 15, 6, yb[4])
  set_px(img, 14, 6, yb[5])
  # Cream page block visible along the right/top edge of the book
  fill_rect(img, 19, 5, 19, 8, cr[5])
  set_px(img, 19, 5, cr[6])
  set_px(img, 19, 8, cr[3])
  # Shadow where the book disappears down into the slot at y=9
  fill_rect(img, 12, 8, 18, 8, rd[2])
  fill_rect(img, 11, 9, 20, 9, rd[1])
  # Re-enforce the lower slot rim overlapping the bottom of the swallowed book
  fill_rect(img, 8, 10, 10, 10, tl[0])
  fill_rect(img, 21, 10, 23, 10, tl[0])
  fill_rect(img, 8, 10, 23, 10, tl[1])
  fill_rect(img, 11, 10, 20, 10, tl[0])  # sharp lip cut across the book

  # 6. Vertical Front Face of Return Box (y=14..26, x=5..26)
  fill_rect(img, 5, 14, 26, 26, tl[2])
  # Top-left lighting gradient across front body
  fill_rect(img, 5, 14, 7, 26, tl[3])
  fill_rect(img, 5, 14, 5, 25, tl[4])
  # Right side shadow
  fill_rect(img, 24, 14, 26, 26, tl[1])
  fill_rect(img, 26, 14, 26, 26, tl[0])

  # 7. Brass-Hinged Collection Flap on the Front (x=8..23, y=15..24)
  # Dark recessed seam around the collection door
  fill_rect(img, 8, 16, 23, 24, tl[0])
  # Flap door panel
  fill_rect(img, 9, 17, 22, 23, tl[3])
  fill_rect(img, 9, 17, 21, 17, tl[4])  # top bevel highlight
  fill_rect(img, 9, 17, 9, 22, tl[4])  # left bevel highlight
  fill_rect(img, 21, 17, 22, 23, tl[1])  # right shadow on flap
  fill_rect(img, 9, 23, 22, 23, tl[1])  # bottom shadow on flap

  # Prominent Horizontal Brass Hinge Bar & Knuckles along top of flap (y=15..17)
  # Left brass hinge plate (x=9..13, y=15..17)
  fill_rect(img, 9, 15, 13, 17, yb[0])
  fill_rect(img, 10, 15, 12, 16, yb[4])
  set_px(img, 10, 15, yb[5])
  set_px(img, 12, 16, yb[2])

  # Right brass hinge plate (x=18..22, y=15..17)
  fill_rect(img, 18, 15, 22, 17, yb[0])
  fill_rect(img, 19, 15, 21, 16, yb[4])
  set_px(img, 19, 15, yb[5])
  set_px(img, 21, 16, yb[2])

  # Center brass hinge rod connecting the knuckles (x=14..17, y=16)
  fill_rect(img, 14, 15, 17, 16, yb[0])
  fill_rect(img, 14, 16, 17, 16, yb[3])
  set_px(img, 14, 16, yb[5])

  # Brass pull handle & keyhole at bottom center of the collection flap (x=14..17, y=20..22)
  fill_rect(img, 14, 20, 17, 22, yb[0])
  fill_rect(img, 15, 20, 16, 21, yb[4])
  set_px(img, 15, 20, yb[5])
  set_px(img, 16, 21, yb[2])

  # 8. Heavy Plinth Base at Bottom of Return Box (y=25..28, x=4..27)
  fill_rect(img, 4, 25, 27, 28, tl[0])
  fill_rect(img, 5, 25, 26, 25, tl[4])
  fill_rect(img, 5, 25, 14, 25, tl[5])
  fill_rect(img, 5, 26, 26, 27, tl[1])
  fill_rect(img, 5, 26, 9, 27, tl[2])
  fill_rect(img, 24, 26, 26, 27, tl[0])

  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-card-catalogue": draw_card_catalogue(),
      "fa-return-chute-box": draw_return_chute_box(),
  }

  for name, img in sprites.items():
    validate_image(img, name)
    img.save(os.path.join(out_dir, f"{name}.png"), "PNG")


if __name__ == "__main__":
  main()