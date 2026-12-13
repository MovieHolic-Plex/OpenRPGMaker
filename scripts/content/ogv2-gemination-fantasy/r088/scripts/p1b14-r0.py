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
VALID_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img, x, y, color):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), color)


def dist_to_segment(px_x, px_y, x1, y1, x2, y2):
  dx = x2 - x1
  dy = y2 - y1
  if dx == 0 and dy == 0:
    return math.hypot(px_x - x1, px_y - y1)
  t = ((px_x - x1) * dx + (px_y - y1) * dy) / (dx * dx + dy * dy)
  t = max(0.0, min(1.0, t))
  proj_x = x1 + t * dx
  proj_y = y1 + t * dy
  return math.hypot(px_x - proj_x, px_y - proj_y)


def validate_sprite(img, expected_size, sprite_id):
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size must be {expected_size}, got {img.size}"
    )
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
      if a == 255:
        if (r, g, b) == (0, 0, 0) or (r, g, b) not in VALID_RGBS:
          raise ValueError(
              f"{sprite_id}: invalid RGB {(r, g, b)} at ({x},{y})"
          )


def draw_lunch_basket():
  """fa-harbor-dockers-lunch-basket: 32x32 px.

  Two deep wicker lunch baskets share one high rope handle, with a round loaf in
  the open left basket and a blue cloth folded over the right rim.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  straw = PAL["straw"]
  wood = PAL["wood"]
  bread = PAL["floorwood"]
  cream = PAL["cream"]
  blue = PAL["blue"]
  cwhite = PAL["coolwhite"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft stepped contact shadow under twin baskets
  for y in range(26, 31):
    for x in range(2, 30):
      dl = math.hypot((x - 8.5) / 6.8, (y - 28.0) / 2.6)
      dr = math.hypot((x - 22.5) / 6.8, (y - 28.0) / 2.6)
      bridge = 12 <= x <= 19 and 27 <= y <= 29
      d = min(dl, dr)
      if d <= 1.0 or bridge:
        px(img, x, y, pave[1])
      if d <= 0.76 or (13 <= x <= 18 and y == 28):
        px(img, x, y, asph[0])

  # 2. Deep wicker basket bodies (left: x=2..15, right: x=16..29)
  def basket_bounds(side, y):
    if side == "left":
      if y <= 20:
        return 2, 15
      if y <= 24:
        return 3, 15
      if y == 25:
        return 3, 14
      if y == 26:
        return 4, 13
      if y == 27:
        return 5, 12
      return 7, 10
    else:
      if y <= 20:
        return 16, 29
      if y <= 24:
        return 16, 28
      if y == 25:
        return 17, 28
      if y == 26:
        return 18, 27
      if y == 27:
        return 19, 26
      return 21, 24

  for side in ("left", "right"):
    x_ref = 2.0 if side == "left" else 16.0
    for y in range(12, 29):
      lx, rx = basket_bounds(side, y)
      nlx, nrx = basket_bounds(side, y + 1) if y < 28 else (99, -1)
      for x in range(lx, rx + 1):
        is_outline = (
            x == lx or x == rx or y == 28 or x < nlx or x > nrx
        )
        if is_outline:
          px(img, x, y, straw[0])
          continue

        u = (x - x_ref) / 13.0
        if u < 0.24:
          base = 4
        elif u < 0.52:
          base = 3
        elif u < 0.78:
          base = 2
        else:
          base = 1

        if y >= 25:
          base = max(1, base - 1)

        if y == 26:
          # Braided bottom foot ring
          shade = min(5, base + 1) if (x + y) % 2 == 0 else max(1, base - 1)
        else:
          # Woven horizontal splints + staggered warp tucks
          course = (y - 13) // 2
          sub_y = (y - 13) % 2
          phase = (x + course * 2) % 4
          if phase == 0:
            shade = max(1, base - 1)
          elif sub_y == 0 and phase in (1, 2):
            shade = min(5, base + 1) if u < 0.72 else base
          elif sub_y == 1 and phase == 3:
            shade = max(1, base - 1)
          else:
            shade = base
        px(img, x, y, straw[shade])

  # Center wicker clasp bands joining the two baskets
  for by in (17, 18, 22, 23):
    px(img, 14, by, wood[0])
    px(img, 15, by, wood[4] if by in (17, 22) else wood[3])
    px(img, 16, by, wood[3] if by in (17, 22) else wood[2])
    px(img, 17, by, wood[0])
  for tx in (14, 15, 16, 17):
    px(img, tx, 16, wood[0])
    px(img, tx, 19, wood[0])
    px(img, tx, 21, wood[0])
    px(img, tx, 24, wood[0])

  # 3. Top plane: 3/4 rim ellipses & dark open interiors (y=8..16, ~40% of basket height)
  def draw_rim_and_cavity(cx, cy, front_only=False):
    for y in range(8, 17):
      if front_only and y < 13:
        continue
      for x in range(int(cx - 7), int(cx + 8)):
        d_out = math.hypot((x - cx) / 6.7, (y - cy) / 4.1)
        d_in = math.hypot((x - cx) / 4.7, (y - (cy + 0.2)) / 2.4)
        if d_out <= 1.0:
          if not front_only and d_in < 0.88:
            # Deep basket interior
            shade = wood[0] if (y < 12 or x < cx) else straw[0]
            px(img, x, y, shade)
          elif d_in >= 0.88 or front_only:
            if front_only and d_in < 0.88:
              continue
            # Rolled wicker rim
            if d_out > 0.86 or (0.88 <= d_in <= 1.03):
              px(img, x, y, straw[0])
            else:
              twist = (x + y) % 2
              if x < cx - 1:
                s = 5 if twist == 0 else 4
              elif x < cx + 2:
                s = 4 if twist == 0 else 3
              else:
                s = 3 if twist == 0 else 2
              px(img, x, y, straw[s])

  draw_rim_and_cavity(8.5, 12.0, front_only=False)
  draw_rim_and_cavity(22.5, 12.0, front_only=False)

  # 4. Round loaf nestled inside the open left basket (peaking at y=7..14)
  lcx, lcy = 8.8, 10.7
  for y in range(7, 15):
    for x in range(5, 14):
      d = math.hypot((x - lcx) / 4.3, (y - lcy) / 3.7)
      if d <= 1.0:
        if d > 0.80 and y <= 13:
          px(img, x, y, bread[0])
        else:
          ld = math.hypot((x - 7.3) / 4.2, (y - 8.8) / 3.5)
          if ld < 0.36:
            c = bread[5]
          elif ld < 0.65:
            c = bread[4]
          elif ld < 0.92:
            c = bread[3]
          elif ld < 1.18:
            c = bread[2]
          else:
            c = bread[1]
          px(img, x, y, c)

  # Floury baker's score slash across the top of the round loaf
  for sx, sy, sc in (
      (7, 9, cream[5]),
      (8, 9, cream[5]),
      (9, 10, cream[4]),
      (10, 10, cream[3]),
      (7, 10, bread[5]),
      (8, 10, bread[5]),
  ):
    px(img, sx, sy, sc)

  # Redraw front rolled rim of left basket over loaf base so loaf sits inside
  draw_rim_and_cavity(8.5, 12.0, front_only=True)

  # 5. Blue cloth tucked in right basket and folded over the right rim (x=18..29, y=9..23)
  # Interior mound of folded blue cloth inside right basket
  for y in range(9, 14):
    for x in range(18, 28):
      d_in = math.hypot((x - 22.7) / 4.5, (y - 11.8) / 2.3)
      if d_in <= 0.96:
        if x < 21:
          c = blue[3] if y > 10 else blue[2]
        elif x < 25:
          c = blue[4] if y <= 11 else blue[3]
        else:
          c = blue[2]
        if (x + y) % 4 == 0 and 20 <= x <= 24:
          c = blue[5]
        px(img, x, y, c)

  # Redraw front-left snippet of right basket rim (x=16..20) uncovered by cloth
  for y in range(13, 17):
    for x in range(16, 21):
      d_out = math.hypot((x - 22.5) / 6.7, (y - 12.0) / 4.1)
      d_in = math.hypot((x - 22.5) / 4.7, (y - 12.2) / 2.4)
      if d_out <= 1.0 and d_in >= 0.88:
        if d_out > 0.86 or d_in <= 1.03:
          px(img, x, y, straw[0])
        else:
          px(img, x, y, straw[4] if (x + y) % 2 == 0 else straw[3])

  # Cast shadow from overhanging blue cloth onto right wicker face
  cloth_bot = {
      20: 20,
      21: 21,
      22: 22,
      23: 22,
      24: 23,
      25: 23,
      26: 22,
      27: 21,
      28: 20,
      29: 18,
  }
  for cx_c, yb in cloth_bot.items():
    if cx_c <= 28:
      px(img, cx_c, yb + 1, straw[0] if cx_c >= 25 else straw[1])
  for sy in range(15, 21):
    px(img, 19, sy, straw[1])

  # Draped cloth folding over front-right & right rim
  cloth_top = {
      20: 13,
      21: 12,
      22: 12,
      23: 12,
      24: 11,
      25: 11,
      26: 11,
      27: 11,
      28: 11,
      29: 12,
  }
  for x in range(20, 30):
    yt = cloth_top[x]
    yb = cloth_bot[x]
    for y in range(yt, yb + 1):
      is_border = (
          x == 20
          or x == 29
          or y == yb
          or (y == yt and x in (20, 28, 29))
          or (x > 20 and y > cloth_bot.get(x - 1, 99))
          or (x < 29 and y > cloth_bot.get(x + 1, 99))
      )
      if is_border:
        px(img, x, y, blue[0])
        continue

      # Rim fold crest highlight + vertical pleat shading + woven stripe near hem
      if y <= yt + 2:
        shade = 5 if x <= 25 else 4
      else:
        if x in (21, 22):
          shade = 4
        elif x == 23:
          shade = 2
        elif x in (24, 25):
          shade = 4 if y < 19 else 3
        elif x == 26:
          shade = 3
        elif x == 27:
          shade = 2
        else:
          shade = 1

      # Light border stripe 2px above hem
      if y == yb - 2:
        color = cwhite[4] if shade >= 4 else blue[min(5, shade + 1)]
      else:
        color = blue[shade]
      px(img, x, y, color)

  # 6. Shared high braided rope handle arching from (4, 10.5) over y=2.5 to (27, 10.5)
  arch_pts = []
  steps = 120
  for i in range(steps + 1):
    t = math.pi * i / steps
    ax = 15.5 - 11.5 * math.cos(t)
    ay = 10.5 - 8.0 * math.sin(t)
    arch_pts.append((ax, ay))

  for y in range(0, 13):
    for x in range(2, 30):
      best_d = 99.0
      best_ay = y
      for ax, ay in arch_pts:
        d = math.hypot(x - ax, y - ay)
        if d < best_d:
          best_d = d
          best_ay = ay
      if best_d <= 1.05:
        twist = (x + y) % 3
        if y < best_ay - 0.15:
          c = cream[6] if twist != 0 else cream[4]
        elif twist == 0:
          c = cream[2]
        else:
          c = cream[4] if x < 18 else cream[3]
        px(img, x, y, c)
      elif best_d <= 1.95:
        # Don't overwrite inner cloth highlight below y=11 on right knot interior
        if not (y >= 11 and 21 <= x <= 25):
          px(img, x, y, cream[0])

  # Bound rope knots on outer left & right basket rims
  for kx_base in (3, 26):
    for ky in range(9, 12):
      for kx in range(kx_base, kx_base + 3):
        if kx == kx_base or kx == kx_base + 2 or ky == 11:
          px(img, kx, ky, cream[0])
        else:
          px(img, kx, ky, cream[5] if ky == 9 else cream[3])

  return img


def draw_barrel_organ():
  """fa-harbor-helm-backed-barrel-organ: 48x32 px.

  A waist-high teal organ rides on two solid wheels, with a ship's wheel rising
  behind its flat top and five broad brass pipes across the front.
  """
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  teal = PAL["teal"]
  brass = PAL["yellow"]
  wood = PAL["wood"]
  dwood = PAL["darkwood"]
  steel = PAL["steel"]
  ink = PAL["ink"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft stepped contact shadow under wheels and organ body
  for y in range(27, 31):
    for x in range(2, 46):
      wl = 2 <= x <= 9 and 28 <= y <= 30
      wr = 38 <= x <= 45 and 28 <= y <= 30
      mid = 8 <= x <= 39 and 27 <= y <= 29
      if wl or wr or mid:
        if y == 30 and (x in (2, 9, 38, 45)):
          continue
        px(img, x, y, pave[1])
      core_l = 3 <= x <= 8 and 28 <= y <= 29
      core_r = 39 <= x <= 44 and 28 <= y <= 29
      core_m = 10 <= x <= 37 and y == 28
      if core_l or core_r or core_m:
        px(img, x, y, asph[0])

  # 2. Ship's wheel (helm) rising behind the flat top (cx=23.5, cy=11.0, y=0..11)
  hcx, hcy = 23.5, 11.0
  spoke_angles = [
      math.pi,
      0.75 * math.pi,
      0.5 * math.pi,
      0.25 * math.pi,
      0.0,
  ]

  # 2a. Outer turned wooden handle pegs (outside the wheel ring: r = 7.4..10.3)
  for ang in spoke_angles:
    x1 = hcx + 7.2 * math.cos(ang)
    y1 = hcy - 7.2 * math.sin(ang)
    x2 = hcx + 9.8 * math.cos(ang)
    y2 = hcy - 9.8 * math.sin(ang)
    for y in range(0, 12):
      for x in range(12, 36):
        d = dist_to_segment(x, y, x1, y1, x2, y2)
        r = math.hypot(x - hcx, y - hcy)
        if r >= 7.2 and d <= 1.75:
          if d > 0.92:
            px(img, x, y, wood[0])
          else:
            c = wood[5] if (x <= hcx or y < 4) else wood[3]
            px(img, x, y, c)

  # 2b. Crisp inner spokes preserving 4 open transparent windows inside the wheel
  for wy in range(6, 9):
    px(img, 23, wy, wood[5])
    px(img, 24, wy, wood[0])
  for sx, sy in ((19, 6), (20, 7), (21, 8)):
    px(img, sx, sy, wood[5])
    px(img, sx, sy + 1, wood[0])
  for sx, sy in ((28, 6), (27, 7), (26, 8)):
    px(img, sx, sy, wood[3])
    px(img, sx, sy + 1, wood[0])
  for sx in range(18, 22):
    px(img, sx, 10, wood[4])
    px(img, sx, 11, wood[0])
  for sx in range(26, 30):
    px(img, sx, 10, wood[3])
    px(img, sx, 11, wood[0])

  # 2c. Curved wooden helm ring (r = 5.0..7.7) with brass joinery pins
  for y in range(3, 12):
    for x in range(15, 33):
      r = math.hypot(x - hcx, y - hcy)
      if 5.0 <= r <= 7.7:
        if r < 5.85 or r > 6.95:
          px(img, x, y, wood[0])
        else:
          if x < 21 and y < 8:
            c = wood[6]
          elif x < 25:
            c = wood[5]
          elif x < 28:
            c = wood[4]
          else:
            c = wood[2]
          px(img, x, y, c)

  for bx, by in ((23, 4), (24, 4), (18, 6), (29, 6), (17, 10), (30, 10)):
    px(img, bx, by, brass[4])

  # 2d. Central brass helm hub rising at back center (y=8..11)
  for y in range(8, 12):
    for x in range(21, 27):
      r = math.hypot(x - 23.5, y - 10.5)
      if r <= 2.4:
        if r > 1.55:
          px(img, x, y, brass[0])
        else:
          c = brass[5] if (x <= 23 and y <= 10) else brass[3]
          px(img, x, y, c)

  # 3. Undercarriage axle beam (x=8..39, y=27..28)
  for x in range(8, 40):
    px(img, x, 27, dwood[0])
    px(img, x, 28, dwood[2] if x < 24 else dwood[1])

  # 4. Waist-high teal organ cabinet (x=9..38, y=11..27)
  # 4a. Flat top plane (y=11..16 -> 6px of 17px cabinet height = 35%)
  for x in range(10, 38):
    px(img, x, 11, teal[0])

  for y in range(12, 16):
    px(img, 9, y, teal[0])
    px(img, 38, y, teal[0])
    for x in range(10, 38):
      if y == 12 and x < 29:
        c = teal[4]
      elif x < 16 and y <= 14:
        c = teal[4]
      elif x < 31:
        c = teal[3]
      else:
        c = teal[2]

      # Recessed flat-top panel bevel
      if y == 13 and 13 <= x <= 34:
        c = teal[2]
      elif y == 14 and 13 <= x <= 34:
        c = teal[4] if x < 28 else teal[3]
      px(img, x, y, c)

  # Brass corner studs on the flat top
  for sx, sy in ((11, 12), (36, 12), (11, 15), (36, 15)):
    px(img, sx, sy, brass[4] if sx < 24 else brass[3])

  # Crisp front highlight edge of the flat top at y=16
  px(img, 9, 16, teal[0])
  px(img, 38, 16, teal[0])
  for x in range(10, 38):
    if x < 27:
      px(img, x, 16, teal[5])
    elif x < 35:
      px(img, x, 16, teal[4])
    else:
      px(img, x, 16, teal[3])

  # 4b. Organ front face (y=17..27, x=9..38)
  for y in range(17, 28):
    for x in range(9, 39):
      if x in (9, 38) or y == 27:
        px(img, x, y, teal[0])
      elif y == 17:
        # Overhang shadow under flat top lip
        px(img, x, y, teal[3] if x == 10 else teal[1])
      elif x == 10:
        px(img, x, y, teal[4] if y <= 21 else teal[3])
      elif x == 37:
        px(img, x, y, teal[2] if y <= 19 else teal[1])
      elif y == 26:
        # Teal lower windchest plinth
        px(img, x, y, teal[3] if x < 22 else teal[2])
      else:
        # Dark recessed pipe niche (x=11..36, y=18..25)
        px(img, x, y, ink[0] if y <= 19 else teal[0])

  # Brass corner brackets on cabinet base
  px(img, 10, 26, brass[4])
  px(img, 11, 26, brass[3])
  px(img, 36, 26, brass[2])
  px(img, 37, 26, brass[2])

  # 5. Five broad brass pipes across the front (each 4px wide + 1px dark brass divider)
  # Columns: Pipe 1 (12..15), Pipe 2 (17..20), Pipe 3 (22..25), Pipe 4 (27..30), Pipe 5 (32..35)
  pipe_specs = [
      (12, 19),
      (17, 18),
      (22, 17),
      (27, 18),
      (32, 19),
  ]

  for idx, (x0, y_cap) in enumerate(pipe_specs):
    # Dark brass outline around top and side walls of each pipe
    for bx in range(x0 - 1, x0 + 5):
      if y_cap >= 17:
        px(img, bx, y_cap, brass[0])
    for y in range(y_cap + 1, 26):
      px(img, x0 - 1, y, brass[0])
      px(img, x0 + 4, y, brass[0])

      is_right_side = idx >= 3
      if y == y_cap + 1:
        # Gleaming upper rim of pipe
        row_cols = [brass[4], brass[5], brass[4], brass[2]]
      elif y == 22:
        # Bright upper lip above organ pipe labium mouth
        row_cols = [brass[4], brass[5], brass[5], brass[2]]
      elif y == 23:
        # Dark horizontal organ pipe mouth cutout
        row_cols = [brass[2], brass[0], brass[0], brass[1]]
      elif y == 25:
        # Conical pipe foot seated on windchest
        row_cols = [brass[2], brass[4], brass[3], brass[1]]
      else:
        # Broad cylindrical brass tube body
        if is_right_side:
          row_cols = [brass[3], brass[4], brass[3], brass[1]]
        else:
          row_cols = [brass[3], brass[5], brass[4], brass[2]]

      for dx in range(4):
        px(img, x0 + dx, y, row_cols[dx])

  # 6. Two solid wheels (foreshortened solid oak discs with iron tires & axle hubs)
  # Left solid wheel: x=2..8, y=17..29
  for y in range(17, 30):
    if y in (17, 29):
      lx, rx = 4, 7
    else:
      lx, rx = 3, 8
    for x in range(lx, rx + 1):
      is_edge = (
          x == lx
          or x == rx
          or y in (17, 29)
          or (y in (18, 28) and x in (3, 8))
      )
      if is_edge:
        px(img, x, y, steel[0])
      elif x == 7 or y in (18, 28):
        # Thick iron tire rim
        px(img, x, y, steel[4] if y < 23 else steel[2])
      else:
        # Solid turned wooden wheel disc (no spoke cutouts)
        if y <= 20:
          wc = wood[5] if x == 4 else wood[4]
        elif y <= 24:
          wc = wood[4] if x == 4 else wood[3]
        else:
          wc = wood[3] if x == 4 else wood[2]
        px(img, x, y, wc)

  # Left wheel protruding axle hub cap (x=2..5, y=22..24)
  for hy in range(22, 25):
    px(img, 2, hy, steel[0])
  px(img, 3, 22, steel[0])
  px(img, 4, 22, steel[0])
  px(img, 3, 24, steel[0])
  px(img, 4, 24, steel[0])
  px(img, 3, 23, brass[5])
  px(img, 4, 23, brass[3])
  px(img, 5, 23, steel[1])

  # Right solid wheel: x=39..45, y=17..29
  for y in range(17, 30):
    if y in (17, 29):
      lx, rx = 40, 43
    else:
      lx, rx = 39, 44
    for x in range(lx, rx + 1):
      is_edge = (
          x == lx
          or x == rx
          or y in (17, 29)
          or (y in (18, 28) and x in (39, 44))
      )
      if is_edge:
        px(img, x, y, steel[0])
      elif x == 40 or y in (18, 28):
        # Inner iron tire wall
        px(img, x, y, steel[3] if y < 23 else steel[1])
      else:
        # Solid wooden disc shaded darker on right side
        if y <= 20:
          wc = wood[4] if x == 41 else wood[3]
        elif y <= 24:
          wc = wood[3] if x == 41 else wood[2]
        else:
          wc = wood[2] if x == 41 else wood[1]
        px(img, x, y, wc)

  # Right wheel protruding axle hub cap (x=42..45, y=22..24)
  for hy in range(22, 25):
    px(img, 45, hy, steel[0])
  px(img, 43, 22, steel[0])
  px(img, 44, 22, steel[0])
  px(img, 43, 24, steel[0])
  px(img, 44, 24, steel[0])
  px(img, 44, 23, brass[4])
  px(img, 43, 23, brass[2])
  px(img, 42, 23, steel[1])

  return img


def draw_split_pitch_keg():
  """fa-harbor-split-pitch-keg: 32x32 px.

  An oak pitch keg leans on a loose hoop, with its lid cocked sideways and a
  thick glossy tongue of black pitch spreading from the split front stave.
  """
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  wood = PAL["wood"]
  cedar = PAL["cedar"]
  steel = PAL["steel"]
  kuro = PAL["kuro"]
  cwhite = PAL["coolwhite"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft stepped contact shadow under leaning keg, loose hoop, and pitch tongue
  for y in range(24, 31):
    for x in range(2, 29):
      d_keg = math.hypot((x - 15.8) / 8.5, (y - 25.8) / 2.6)
      d_hoop = math.hypot((x - 8.0) / 6.2, (y - 25.2) / 1.9)
      d_pitch = math.hypot((x - 19.0) / 8.2, (y - 27.8) / 2.8)
      if min(d_keg, d_hoop, d_pitch) <= 1.0:
        px(img, x, y, pave[1])
      if min(d_keg, d_pitch) <= 0.76:
        px(img, x, y, asph[0])

  # Loose tilted iron hoop helper: slips wide left (x=2..8) and props up right bilge (x=24..27)
  def draw_loose_hoop(front_half):
    hcx, hcy = 14.5, 22.4
    tilt = -0.17
    for y in range(17, 28):
      for x in range(1, 29):
        dx = x - hcx
        dy = (y - (hcy + tilt * dx))
        if front_half and dy < -0.4:
          continue
        if not front_half and dy > 0.6:
          continue
        r = math.hypot(dx / 12.2, dy / 3.3)
        if 0.80 <= r <= 1.07:
          if r < 0.87 or r > 1.00:
            px(img, x, y, steel[0])
          else:
            if x < 10:
              c = steel[5] if front_half else steel[3]
            elif x < 19:
              c = steel[4] if front_half else steel[2]
            else:
              c = steel[2]
            px(img, x, y, c)

  # 2. Back half of the loose iron hoop (behind the leaning barrel)
  draw_loose_hoop(front_half=False)

  # 3. Leaning oak keg body (tilting right from top cx=13.2 to base cx=16.2)
  keg_mask = set()
  for y in range(6, 27):
    t = max(0.0, min(1.0, (y - 8.5) / 16.0))
    cx = 13.2 + 3.0 * t
    rx = 7.3 + 1.85 * math.sin(math.pi * t)
    for x in range(4, 27):
      dx = x - cx
      # Check middle barrel wall + tilted top ellipse + curved bottom base
      top_y = 8.6 + 0.15 * (x - 13.2) - 3.1 * math.sqrt(
          max(0.0, 1.0 - (x - 13.2) ** 2 / (7.4 ** 2))
      )
      bot_y = 23.8 + 0.10 * (x - 16.2) + 2.5 * math.sqrt(
          max(0.0, 1.0 - (x - 16.2) ** 2 / (7.5 ** 2))
      )
      if abs(dx) <= rx and top_y <= y <= bot_y:
        keg_mask.add((x, y))

  for x, y in keg_mask:
    is_outline = any(
        (x + ox, y + oy) not in keg_mask
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    if is_outline:
      px(img, x, y, wood[0])
      continue

    t = max(0.0, min(1.0, (y - 8.5) / 16.0))
    cx = 13.2 + 3.0 * t
    rx = 7.3 + 1.85 * math.sin(math.pi * t)
    u = (x - cx) / rx

    if u < -0.76:
      shade = 4
    elif u < -0.28:
      shade = 6 if y < 17 else 5
    elif u < 0.18:
      shade = 4
    elif u < 0.58:
      shade = 3 if y < 19 else 2
    else:
      shade = 2 if y < 16 else 1

    # Curved oak stave seams following the leaning bilge
    for seam_u in (-0.60, -0.18, 0.24, 0.64):
      if abs(u - seam_u) < 0.065:
        shade = max(1, shade - 2)
      elif 0.065 <= (u - seam_u) < 0.13 and u < 0.4:
        shade = min(6, shade + 1)

    px(img, x, y, wood[shade])

  # 4. Upper iron hoop (snug around upper quarter, snapped open at the front split!)
  for x in range(6, 24):
    t_h = 0.28
    cx_h = 13.2 + 3.0 * t_h
    dx = x - cx_h
    if abs(dx) <= 8.4:
      # Parted gap at the split front stave (x=15..18)
      if 15 <= x <= 18:
        continue
      hy_mid = 12.6 + 0.14 * dx + 1.4 * math.sqrt(
          max(0.0, 1.0 - (dx / 8.5) ** 2)
      )
      y0 = int(round(hy_mid)) - 1
      for dy_i, s_role in enumerate(("top", "mid", "bot")):
        yy = y0 + dy_i
        if (x, yy) in keg_mask:
          if s_role in ("top", "bot") or x in (14, 19):
            px(img, x, yy, steel[0])
          else:
            sc = steel[5] if dx < -2 else (steel[3] if dx < 3 else steel[2])
            px(img, x, yy, sc)
  # Rivet on upper left hoop
  px(img, 10, 14, steel[6])

  # 5. Open tilted barrel top rim & brimming black pitch pool (y=5..12)
  for y in range(5, 13):
    for x in range(5, 22):
      dx = x - 13.2
      dy = y - (8.6 + 0.15 * dx)
      d_out = math.hypot(dx / 7.4, dy / 3.1)
      d_in = math.hypot(dx / 5.7, (dy - 0.15) / 2.1)
      if d_out <= 1.02:
        if d_in <= 0.92:
          # Glossy dark pitch brimming inside open keg mouth
          c = kuro[1] if (dx > 0 and dy < 0.4) else kuro[0]
          px(img, x, y, c)
        elif d_out > 0.86 or d_in <= 1.04:
          px(img, x, y, wood[0])
        else:
          px(img, x, y, cedar[5] if dx < 1 else wood[4])

  # Specular wet sheen on pitch pool inside open right half of mouth
  px(img, 15, 8, kuro[5])
  px(img, 16, 8, kuro[7])
  px(img, 17, 9, kuro[4])

  # 6. Round oak lid cocked sideways (wedged in left rim, tilted ~38 deg up to y=2..10)
  ang = math.radians(-38.0)
  ca, sa = math.cos(ang), math.sin(ang)
  lid_cx, lid_cy = 9.5, 6.2
  lid_mask = {}
  for y in range(1, 12):
    for x in range(3, 16):
      dx = x - lid_cx
      dy = y - lid_cy
      u = dx * ca + dy * sa
      v = -dx * sa + dy * ca
      # Main tilted wooden disc face + 1.3px lower-right plank thickness
      d_face = math.hypot(u / 5.3, v / 2.5)
      d_edge = math.hypot((u - 0.3) / 5.3, (v - 1.1) / 2.5)
      if d_face <= 1.0:
        lid_mask[(x, y)] = ("face", u, v)
      elif d_edge <= 1.0 and v > 0:
        lid_mask[(x, y)] = ("edge", u, v)

  for (x, y), (kind, u, v) in lid_mask.items():
    is_border = any(
        (x + ox, y + oy) not in lid_mask
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    if is_border:
      # Submerged bottom-right edge coated in black pitch
      if x >= 11 and y >= 8:
        px(img, x, y, kuro[0])
      else:
        px(img, x, y, cedar[0])
      continue

    if kind == "edge":
      px(img, x, y, cedar[2] if u < 1.0 else cedar[1])
    else:
      # Warm oak lid planks with top-left light and plank seams
      if u < -1.2:
        s = 6 if v < 0 else 5
      elif u < 1.5:
        s = 5 if v < 0.3 else 4
      else:
        s = 4 if v < 0 else 3

      # Two plank seams across the cocked lid
      if abs(v + 0.7) < 0.38 or abs(v - 0.8) < 0.38:
        s = max(2, s - 2)

      # Pitch smudge where lower edge dips into the keg
      if x >= 11 and y >= 8:
        px(img, x, y, kuro[1])
      else:
        px(img, x, y, cedar[s])

  # Re-tuck front-left barrel chine lip (x=8..12, y=10..11) in front of lid corner
  for x in range(8, 13):
    dx = x - 13.2
    y_rim = int(round(8.6 + 0.15 * dx + 2.6 * math.sqrt(1.0 - (dx / 7.4) ** 2)))
    px(img, x, y_rim, cedar[4])
    px(img, x, y_rim + 1, wood[0])

  # 7. Front half of the loose iron hoop (slipped onto ground left, tilted up right)
  draw_loose_hoop(front_half=True)
  px(img, 8, 25, steel[6])  # Iron rivet on front-left loose hoop

  # 8. Split front stave (splintered oak edges around x=14..19, y=11..24)
  for y in range(11, 24):
    widen = 2 if 14 <= y <= 21 else 1
    cx_split = 15 + (y - 11) // 5
    # Splintered raw wood highlights flanking the split
    px(img, cx_split - widen - 1, y, wood[0])
    px(img, cx_split - widen, y, cedar[4] if y < 19 else wood[3])
    px(img, cx_split + widen, y, cedar[6] if y < 18 else cedar[5])
    px(img, cx_split + widen + 1, y, wood[0])

  # 9. Thick glossy tongue of black pitch oozing down split & spreading forward
  pitch_mask = set()

  # Vertical viscous ooze bulging out of the split front stave (y=11..24)
  for y in range(11, 25):
    cx_p = 15.2 + 0.16 * (y - 11)
    hw = 0.9 if y < 13 else (2.1 if y >= 15 else 1.5)
    if y >= 22:
      hw = 2.7  # Bulges thickly over the loose front hoop
    for x in range(12, 23):
      if abs(x - cx_p) <= hw:
        pitch_mask.add((x, y))

  # Broad rounded tongue spreading across the ground (y=23..30, x=11..27)
  tongue_lobes = [
      (17.5, 26.5, 5.8, 2.7),
      (20.5, 27.6, 5.6, 2.5),
      (15.2, 26.8, 4.2, 2.2),
  ]
  for y in range(23, 31):
    for x in range(10, 28):
      for lcx_t, lcy_t, lrx_t, lry_t in tongue_lobes:
        if math.hypot((x - lcx_t) / lrx_t, (y - lcy_t) / lry_t) <= 1.0:
          pitch_mask.add((x, y))
          break

  # Shade pitch volume using kuro ramp (kuro[0] outline, kuro[1..3] cushion volume)
  for x, y in pitch_mask:
    is_edge = any(
        (x + ox, y + oy) not in pitch_mask
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    if is_edge:
      px(img, x, y, kuro[0])
      continue

    if y <= 23:
      cx_p = 15.2 + 0.16 * (y - 11)
      if x < cx_p - 0.2:
        c = kuro[2]
      elif x <= cx_p + 0.8:
        c = kuro[1]
      else:
        c = kuro[0]
    else:
      # Plump rounded 3D tongue cushion on the ground
      d_top = math.hypot((x - 17.5) / 5.5, (y - 26.2) / 2.2)
      if d_top < 0.55:
        c = kuro[2]
      elif d_top < 0.85:
        c = kuro[1]
      else:
        c = kuro[0]
    px(img, x, y, c)

  # Razor-sharp curved glossy tar specular highlights (top-left wet sheen)
  gloss_pixels = [
      # Vertical stream wet ridge
      (15, 13, kuro[4]),
      (15, 14, kuro[6]),
      (15, 15, cwhite[4]),
      (15, 16, kuro[6]),
      (15, 17, kuro[4]),
      (16, 19, kuro[5]),
      (16, 20, cwhite[4]),
      (16, 21, kuro[6]),
      # Thick fold draping over the loose hoop
      (15, 23, kuro[5]),
      (16, 23, kuro[7]),
      (17, 23, kuro[6]),
      (18, 23, kuro[4]),
      # Rounded front-left lip of the spreading pitch tongue
      (12, 26, kuro[4]),
      (13, 26, kuro[7]),
      (14, 26, cwhite[4]),
      (14, 27, kuro[6]),
      (15, 27, kuro[5]),
      (16, 28, kuro[6]),
      (17, 28, cwhite[4]),
      (18, 28, kuro[7]),
      (19, 28, kuro[5]),
      (20, 29, kuro[4]),
      (21, 29, kuro[5]),
      (22, 29, kuro[3]),
      # Secondary glossy ripple on upper right lobe
      (20, 26, kuro[4]),
      (21, 26, kuro[6]),
      (22, 26, kuro[5]),
      (23, 27, kuro[4]),
  ]
  for gx, gy, gc in gloss_pixels:
    if (gx, gy) in pitch_mask:
      px(img, gx, gy, gc)

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python generate_sprites.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-harbor-dockers-lunch-basket", (32, 32), draw_lunch_basket),
      ("fa-harbor-helm-backed-barrel-organ", (48, 32), draw_barrel_organ),
      ("fa-harbor-split-pitch-keg", (32, 32), draw_split_pitch_keg),
  ]

  for sprite_id, expected_size, builder in sprites:
    img = builder()
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()