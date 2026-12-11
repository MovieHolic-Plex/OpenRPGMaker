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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
  v = h.lstrip("#")
  return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PAL: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgb for shades in PAL.values() for rgb in shades
}


def put(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def is_border_pixel(
    mask: set[tuple[int, int]], x: int, y: int, w: int, h: int
) -> bool:
  for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
    if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
      return True
  return False


def bone_sdf(
    px: float,
    py: float,
    bx: float,
    by: float,
    angle_deg: float,
    half_len: float,
) -> float:
  rad = math.radians(angle_deg)
  ca, sa = math.cos(rad), math.sin(rad)
  dx, dy = px - bx, py - by
  u = dx * ca + dy * sa
  v = -dx * sa + dy * ca

  du = max(abs(u) - half_len, 0.0)
  d_bar = math.hypot(du, v) - 1.25

  d_lobes = 999.0
  for su in (-half_len, half_len):
    for sv in (-0.95, 0.95):
      dl = math.hypot(u - su, v - sv) - 1.45
      if dl < d_lobes:
        d_lobes = dl
  return min(d_bar, d_lobes)


def draw_bone_biscuit(
    img: Image.Image,
    bx: float,
    by: float,
    angle_deg: float,
    half_len: float,
    front_clip_cx: float,
    front_clip_cy: float,
    front_clip_rx: float,
    front_clip_ry: float,
) -> None:
  w, h = img.size
  top_mask: set[tuple[int, int]] = set()
  side_mask: set[tuple[int, int]] = set()

  for y in range(max(0, int(by - 8)), min(h, int(by + 9))):
    for x in range(max(0, int(bx - 8)), min(w, int(bx + 9))):
      if y > front_clip_cy:
        norm_x = (x - front_clip_cx) / front_clip_rx
        if abs(norm_x) >= 1.0:
          continue
        y_limit = (
            front_clip_cy
            + front_clip_ry * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
            + 0.7
        )
        if y > y_limit:
          continue
      if bone_sdf(x, y, bx, by, angle_deg, half_len) <= 0.0:
        top_mask.add((x, y))
      elif bone_sdf(x, y - 1.0, bx, by, angle_deg, half_len) <= 0.0:
        side_mask.add((x, y))

  full_mask = top_mask | side_mask
  yel = PAL["yellow"]
  org = PAL["orange"]

  for x, y in full_mask:
    if is_border_pixel(full_mask, x, y, w, h):
      put(img, x, y, yel[0])
    elif (x, y) in side_mask:
      if x < bx:
        put(img, x, y, yel[2])
      else:
        put(img, x, y, yel[1])
    else:
      light = -(x - bx) * 0.55 - (y - by) * 0.85
      if light > 1.7:
        put(img, x, y, yel[5])
      elif light > -0.6:
        put(img, x, y, yel[4])
      elif light > -2.1:
        put(img, x, y, yel[3])
      else:
        put(img, x, y, org[3])

  rad = math.radians(angle_deg)
  ca, sa = math.cos(rad), math.sin(rad)
  for off in (-0.9, 0.9):
    px = int(round(bx + off * ca))
    py = int(round(by + off * sa))
    if (px, py) in top_mask and not is_border_pixel(full_mask, px, py, w, h):
      put(img, px, py, yel[2])


def draw_hound_biscuit_tub() -> Image.Image:
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  kuro = PAL["kuro"]
  blue = PAL["blue"]
  steel = PAL["steel"]
  wood = PAL["wood"]

  # 1. Opaque contact shadow under tub and leaning lid
  for y in range(h):
    for x in range(w):
      d_tub = ((x - 13.5) / 12.0) ** 2 + ((y - 23.4) / 5.3) ** 2
      d_lid = ((x - 21.4) / 8.0) ** 2 + ((y - 27.6) / 2.6) ** 2
      d = min(d_tub, d_lid)
      if d <= 0.72:
        put(img, x, y, kuro[0])
      elif d <= 1.0:
        put(img, x, y, kuro[1])

  # 2. Low blue wooden tub geometry (3/4 top-down tapered frustum)
  cx = 13.5
  cy_top, rx_top, ry_top = 10.6, 11.4, 5.2
  cy_bot, rx_bot, ry_bot = 21.2, 10.2, 4.7

  tub_mask: set[tuple[int, int]] = set()
  top_outer_mask: set[tuple[int, int]] = set()
  top_inner_mask: set[tuple[int, int]] = set()

  for y in range(h):
    for x in range(w):
      if ((x - cx) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2 <= 1.0:
        top_outer_mask.add((x, y))
      if ((x - cx) / 9.3) ** 2 + ((y - 10.9) / 3.8) ** 2 <= 1.0:
        top_inner_mask.add((x, y))
      for step in range(36):
        s = step / 35.0
        cy_s = cy_top + s * (cy_bot - cy_top)
        rx_s = rx_top + s * (rx_bot - rx_top)
        ry_s = ry_top + s * (ry_bot - ry_top)
        if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
          tub_mask.add((x, y))
          break

  # Paint tub front staves and hoops
  for x, y in tub_mask:
    if (x, y) in top_outer_mask:
      continue
    if is_border_pixel(tub_mask, x, y, w, h):
      put(img, x, y, blue[0])
      continue

    t_vert = min(1.0, max(0.0, (y - cy_top) / (cy_bot + ry_bot - cy_top)))
    rx_here = rx_top + t_vert * (rx_bot - rx_top)
    nx = (x - cx) / rx_here

    norm_top_x = min(0.999, max(-0.999, (x - cx) / rx_top))
    y_front_rim = cy_top + ry_top * math.sqrt(
        max(0.0, 1.0 - norm_top_x * norm_top_x)
    )
    dy_rim = y - y_front_rim

    # Two horizontal iron/steel hoops
    in_upper_hoop = 2.0 <= dy_rim < 3.9
    in_lower_hoop = 6.4 <= dy_rim < 8.3
    if in_upper_hoop or in_lower_hoop:
      hoop_top = (2.0 <= dy_rim < 3.0) or (6.4 <= dy_rim < 7.4)
      if abs(nx) > 0.88:
        put(img, x, y, steel[0])
      elif hoop_top:
        if x in (7, 13, 19):
          put(img, x, y, steel[6] if nx < 0.25 else steel[4])
        elif nx < -0.15:
          put(img, x, y, steel[5])
        elif nx < 0.35:
          put(img, x, y, steel[4])
        else:
          put(img, x, y, steel[2])
      else:
        if nx < -0.1:
          put(img, x, y, steel[3])
        elif nx < 0.45:
          put(img, x, y, steel[2])
        else:
          put(img, x, y, steel[1])
      continue

    # Blue painted wooden staves
    if nx < -0.55:
      shade = 3
    elif nx < -0.10:
      shade = 4 if dy_rim < 5.2 else 3
    elif nx < 0.35:
      shade = 3 if dy_rim < 4.5 else 2
    elif nx < 0.72:
      shade = 2
    else:
      shade = 1

    # Vertical stave plank seams
    for seam in (-0.66, -0.33, 0.0, 0.33, 0.66):
      if abs(nx - seam) < 0.048:
        shade = max(1, shade - 1)
        break
      if 0.048 <= (nx - seam) < 0.10 and nx < 0.2:
        shade = min(5, shade + 1)
        break

    put(img, x, y, blue[shade])

  # Fix outer outline pixels on steel hoops to steel[0]
  for x, y in tub_mask:
    if (x, y) not in top_outer_mask and is_border_pixel(tub_mask, x, y, w, h):
      norm_top_x = min(0.999, max(-0.999, (x - cx) / rx_top))
      y_front_rim = cy_top + ry_top * math.sqrt(
          max(0.0, 1.0 - norm_top_x * norm_top_x)
      )
      dy_rim = y - y_front_rim
      if (2.0 <= dy_rim < 3.9) or (6.4 <= dy_rim < 8.3):
        put(img, x, y, steel[0])

  # 3. Tub top rim and open interior cavity
  rim_mask = top_outer_mask - top_inner_mask
  for x, y in rim_mask:
    if is_border_pixel(tub_mask | top_outer_mask, x, y, w, h):
      put(img, x, y, blue[0])
    elif is_border_pixel(rim_mask, x, y, w, h) and y < cy_top + 1.0:
      put(img, x, y, blue[2])
    else:
      if x <= 13 and y <= 11:
        put(img, x, y, blue[5])
      elif x <= 19:
        put(img, x, y, blue[4])
      else:
        put(img, x, y, blue[3])

  for x, y in top_inner_mask:
    if y < 9:
      put(img, x, y, blue[0])
    elif x < 12:
      put(img, x, y, blue[1])
    else:
      put(img, x, y, blue[0] if x > 18 else blue[1])

  # 4. Heap of thick golden dog biscuits mounded inside and above back rim
  biscuits = [
      (9.0, 10.4, -18.0, 2.5),
      (18.0, 10.5, 22.0, 2.5),
      (13.5, 7.3, 6.0, 2.6),
      (9.6, 8.3, 26.0, 2.5),
      (17.2, 8.5, -24.0, 2.5),
      (13.4, 11.4, -10.0, 2.6),
      (11.4, 6.0, -16.0, 2.4),
      (14.8, 5.7, 18.0, 2.5),
  ]
  for bx, by, ang, hlen in biscuits:
    draw_bone_biscuit(img, bx, by, ang, hlen, cx, 10.9, 9.3, 3.8)

  # Restore 1px crisp front rim lip where biscuits touch the front edge
  for x in range(4, 24):
    norm_x = (x - cx) / 9.3
    if abs(norm_x) < 0.96:
      y_lip = int(round(10.9 + 3.8 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
      if (x, y_lip + 1) in rim_mask:
        put(img, x, y_lip + 1, blue[4] if x < 16 else blue[3])

  # 5. Round blue wooden lid tipped against the front-right of the tub
  # Shadow cast by lid onto tub wall
  for x, y in tub_mask:
    if ((x - 19.6) / 7.2) ** 2 + ((y - 21.3) / 6.3) ** 2 <= 1.0:
      put(img, x, y, blue[0])

  bevel_mask: set[tuple[int, int]] = set()
  face_mask: set[tuple[int, int]] = set()
  for y in range(13, 31):
    for x in range(12, 31):
      if ((x - 20.6) / 7.1) ** 2 + ((y - 21.6) / 6.4) ** 2 <= 1.0:
        bevel_mask.add((x, y))
      if ((x - 21.3) / 6.8) ** 2 + ((y - 22.2) / 6.1) ** 2 <= 1.0:
        face_mask.add((x, y))

  lid_mask = bevel_mask | face_mask
  for x, y in lid_mask:
    if is_border_pixel(lid_mask, x, y, w, h):
      put(img, x, y, blue[0])
    elif (x, y) not in face_mask:
      put(img, x, y, blue[5] if (x + y) < 42 else blue[4])
    else:
      light = -(x - 21.3) * 0.65 - (y - 22.2) * 0.75
      if light > 3.2:
        shade = 5
      elif light > 0.8:
        shade = 4
      elif light > -2.0:
        shade = 3
      elif light > -4.2:
        shade = 2
      else:
        shade = 1

      # Angled wooden plank seams across round lid
      plank_coord = (x - 21.3) + 0.32 * (y - 22.2)
      for seam in (-3.3, 0.0, 3.3):
        if abs(plank_coord - seam) < 0.44:
          shade = max(1, shade - 1)
          break
        if 0.44 <= (plank_coord - seam) < 0.95 and light > -1.0:
          shade = min(5, shade + 1)
          break
      put(img, x, y, blue[shade])

  # Wooden grab-batten bar across center of the tipped lid
  batten_pts = [(17, 21), (25, 23)]
  draw.line(batten_pts, fill=(wood[4][0], wood[4][1], wood[4][2], 255), width=1)
  batten_mask: set[tuple[int, int]] = set()
  for y in range(19, 26):
    for x in range(16, 27):
      u = (x - 21.3) * 0.96 + (y - 22.2) * 0.26
      v = -(x - 21.3) * 0.26 + (y - 22.2) * 0.96
      if abs(u) <= 4.6 and abs(v) <= 1.45 and (x, y) in face_mask:
        batten_mask.add((x, y))

  for x, y in batten_mask:
    if is_border_pixel(batten_mask, x, y, w, h):
      put(img, x, y, wood[0])
    else:
      v = -(x - 21.3) * 0.26 + (y - 22.2) * 0.96
      if v < -0.15:
        put(img, x, y, wood[6] if x < 21 else wood[5])
      else:
        put(img, x, y, wood[4] if x < 22 else wood[3])

  # Small steel rivets on lid batten
  put(img, 18, 21, steel[5])
  put(img, 24, 23, steel[4])

  return img


def draw_flat_blade(
    img: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    brightness: int,
) -> None:
  w, h = img.size
  fol = PAL["foliage"]
  moss = PAL["moss"]

  dx, dy = x1 - x0, y1 - y0
  seg_len = math.hypot(dx, dy)
  ux, uy = dx / seg_len, dy / seg_len
  vx, vy = -uy, ux

  blade_mask: set[tuple[int, int]] = set()
  coords: dict[tuple[int, int], tuple[float, float]] = {}

  for y in range(h):
    for x in range(16, w):
      px, py = x - x0, y - y0
      t = (px * ux + py * uy) / seg_len
      s = px * vx + py * vy
      if -0.04 <= t <= 1.0:
        taper = 1.0 if t < 0.72 else max(0.28, 1.0 - (t - 0.72) * 2.4)
        if abs(s) <= half_w * taper:
          blade_mask.add((x, y))
          coords[(x, y)] = (t, s)

  for x, y in blade_mask:
    t, s = coords[(x, y)]
    on_top_edge = (x, y - 1) not in blade_mask
    on_bot_edge = (x, y + 1) not in blade_mask
    on_right_tip = (x + 1, y) not in blade_mask and t > 0.85

    if on_bot_edge or on_right_tip:
      put(img, x, y, fol[0] if t > 0.22 else moss[0])
    elif on_top_edge:
      if brightness >= 2:
        put(img, x, y, moss[3] if t < 0.25 else fol[2])
      else:
        put(img, x, y, fol[1])
    else:
      # Transition from warm olive-moss near cinch to flattened green rush blade
      if t < 0.24:
        idx = min(5, max(2, 2 + brightness + (1 if s < 0 else 0)))
        put(img, x, y, moss[idx])
      else:
        idx = min(
            6,
            max(
                1,
                2
                + brightness
                + (1 if s < -0.15 else 0)
                - (1 if t > 0.82 else 0),
            ),
        )
        put(img, x, y, fol[idx])


def draw_cattail_seat_rushes() -> Image.Image:
  w, h = 32, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  kuro = PAL["kuro"]
  straw = PAL["straw"]
  cream = PAL["cream"]
  wood = PAL["wood"]

  # 1. Ground contact shadow under bundle, waist, and fanned blades
  for x in range(2, 29):
    if 3 <= x <= 12:
      put(img, x, 13, kuro[0])
      if 4 <= x <= 11:
        put(img, x, 14, kuro[1])
    elif 13 <= x <= 16:
      put(img, x, 12, kuro[0])
      put(img, x, 13, kuro[1])
    elif 17 <= x <= 28:
      put(img, x, 13, kuro[0] if x <= 25 else kuro[1])
      if 19 <= x <= 26:
        put(img, x, 14, kuro[1])

  # 2. Right side: 6 overlapping flattened green blades fanning out
  blades = [
      (16.0, 5.0, 28.2, 2.0, 1.55, 2),
      (16.0, 10.2, 27.2, 12.3, 1.55, 0),
      (16.0, 8.8, 29.4, 10.2, 1.65, 1),
      (16.0, 5.6, 30.2, 4.3, 1.65, 3),
      (16.0, 7.5, 30.2, 7.6, 1.65, 2),
      (16.0, 6.4, 26.8, 5.9, 1.50, 3),
  ]
  for x0, y0, x1, y1, hw, br in blades:
    draw_flat_blade(img, x0, y0, x1, y1, hw, br)

  # 3. Left side: bundled dried rush stalks converging to middle cinch
  left_mask: set[tuple[int, int]] = set()
  stalk_rows = [
      (3, 13, 2.3, 3.8),
      (2, 13, 3.6, 4.6),
      (1, 13, 5.4, 5.8),
      (2, 13, 7.3, 7.2),
      (1, 13, 9.2, 8.6),
      (3, 13, 11.1, 10.2),
  ]
  for x_start, x_end, y_left, y_right in stalk_rows:
    for x in range(x_start, x_end + 1):
      t = (x - x_start) / max(1.0, float(x_end - x_start))
      yc = y_left + t * (y_right - y_left)
      for y in (int(math.floor(yc - 0.6)), int(math.ceil(yc + 0.6))):
        if 1 <= y <= 13:
          left_mask.add((x, y))

  # Fill interior gaps of the dried rush sheaf
  for x in range(3, 14):
    ys = [y for (px, y) in left_mask if px == x]
    if ys:
      for y in range(min(ys), max(ys) + 1):
        left_mask.add((x, y))

  for x, y in left_mask:
    if is_border_pixel(left_mask, x, y, w, h) and x < 13:
      put(img, x, y, straw[0])
      continue

    # 3/4 top-plane vs front-face shading + individual stalk ridges
    if y <= 4:
      shade = 5 if (y + x // 3) % 2 == 0 else 4
    elif y <= 7:
      shade = 4 if y % 2 == 1 else 3
    elif y <= 9:
      shade = 3 if y % 2 == 0 else 2
    else:
      shade = 2 if y == 10 else 1

    # Pinch shadow right beside the middle cinch
    if x == 12:
      shade = max(1, shade - 1)

    put(img, x, y, straw[shade])

  # Distinct pale cut ends on the left side (3/4 oval pith faces + rind rings)
  cut_ends = [
      (3, 3, cream[6], cream[4]),
      (2, 4, cream[6], cream[5]),
      (2, 6, cream[6], cream[5]),
      (4, 5, cream[5], cream[3]),
      (3, 8, cream[5], cream[4]),
      (2, 9, cream[5], cream[3]),
      (4, 10, cream[4], cream[2]),
      (3, 11, cream[4], cream[3]),
  ]
  for cx_end, cy_end, pith_hi, pith_lo in cut_ends:
    put(img, cx_end, cy_end, pith_hi)
    if (cx_end + 1, cy_end) in left_mask:
      put(img, cx_end + 1, cy_end, pith_lo)
    if (cx_end + 2, cy_end) in left_mask:
      put(img, cx_end + 2, cy_end, cream[2])
    if (cx_end - 1, cy_end) in left_mask:
      put(img, cx_end - 1, cy_end, straw[0])

  # Ensure crisp outer outline around pale cut ends
  for x, y in list(left_mask):
    if x <= 4 and is_border_pixel(left_mask, x, y, w, h):
      put(img, x, y, straw[0])

  # 4. Middle cinch binding (x = 13..16, y = 4..11)
  for x in range(13, 17):
    put(img, x, 4, wood[0])
    put(img, x, 11, wood[0])
    put(img, x, 5, wood[6] if x in (13, 15) else wood[5])
    put(img, x, 6, wood[5] if x in (13, 15) else wood[3])
    put(img, x, 7, wood[4] if x in (13, 15) else wood[2])
    put(img, x, 8, wood[4] if x == 13 else (wood[2] if x == 14 else wood[3]))
    put(img, x, 9, wood[3] if x in (13, 15) else wood[2])
    put(img, x, 10, wood[2] if x == 13 else wood[1])

  # Raised knot on top-front of cinch + hanging cord tail
  put(img, 14, 6, wood[6])
  put(img, 15, 6, wood[5])
  put(img, 14, 7, wood[4])
  put(img, 15, 7, wood[1])
  put(img, 15, 9, wood[4])
  put(img, 15, 10, wood[0])

  return img


def draw_carved_scale(
    img: Image.Image,
    body_mask: set[tuple[int, int]],
    sx: int,
    sy: int,
    half_w: int,
    height: int,
    top_dome: bool,
) -> None:
  cha = PAL["cha"]
  lx = (sx - 15.5) / 12.0

  for dy in range(height + 1):
    if dy == 0:
      row_hw = max(1, half_w - 1)
    elif dy <= 2:
      row_hw = half_w
    elif dy == height - 1:
      row_hw = max(1, half_w - 1)
    elif dy == height:
      row_hw = max(1, half_w - 2)
    else:
      row_hw = half_w

    py = sy + dy
    for dx in range(-row_hw, row_hw + 1):
      px = sx + dx
      if 0 <= px < img.size[0] and 0 <= py < img.size[1]:
        body_mask.add((px, py))

        # Top-left lighting + individual 3D scale bevels
        base = 5 if lx < -0.25 else (4 if lx < 0.28 else 3)
        if top_dome:
          base = min(6, base + 1)

        if dy == 0:
          shade = max(1, base - 2) if not top_dome else min(7, base + 1)
        elif dy == 1:
          # Protruding upper shelf of scale catches top light
          shade = min(7, base + (2 if dx <= 0 else 1))
        elif dy == height:
          # Lower carved bract tip ridge
          shade = min(6, base + 1) if dx <= 0 else max(2, base - 1)
        else:
          if dx < 0:
            shade = min(6, base + 1)
          elif dx == 0:
            shade = min(7, base + (1 if top_dome else 0))
          else:
            shade = max(2, base - 1)

        # Deep undercut shadow directly beneath previous overlapping row
        if abs(dx) == row_hw and dx > 0:
          shade = max(1, shade - 1)

        put(img, px, py, cha[shade])

  # Cast 1px carved overhang shadow immediately below the scale tip
  shadow_y = sy + height + 1
  for dx in range(-max(1, half_w - 1), max(1, half_w - 1) + 1):
    px = sx + dx
    if (px, shadow_y) in body_mask:
      put(img, px, shadow_y, cha[1] if dx <= 0 else cha[0])


def draw_pinecone_clock_case() -> Image.Image:
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  kuro = PAL["kuro"]
  wood = PAL["wood"]
  cha = PAL["cha"]
  yel = PAL["yellow"]
  ink = PAL["ink"]

  # 1. Opaque contact shadow on floor under splayed feet and clock case
  for y in range(39, 47):
    for x in range(4, 28):
      d_center = ((x - 15.5) / 9.2) ** 2 + ((y - 42.5) / 2.6) ** 2
      d_lf = ((x - 8.2) / 4.0) ** 2 + ((y - 44.3) / 2.0) ** 2
      d_rf = ((x - 22.8) / 4.0) ** 2 + ((y - 44.3) / 2.0) ** 2
      d_back = ((x - 15.5) / 11.2) ** 2 + ((y - 40.6) / 2.3) ** 2
      d = min(d_center, d_lf, d_rf, d_back)
      if d <= 0.68:
        put(img, x, y, kuro[0])
      elif d <= 1.0:
        put(img, x, y, kuro[1])

  # 2. Splayed back wooden feet (3/4 depth behind sides)
  feet_back_mask: set[tuple[int, int]] = set()
  for dy, (lx0, lx1) in enumerate([(6, 9), (5, 9), (5, 8), (5, 7)]):
    y = 37 + dy
    for x in range(lx0, lx1 + 1):
      feet_back_mask.add((x, y))
      feet_back_mask.add((31 - x, y))

  for x, y in feet_back_mask:
    if is_border_pixel(feet_back_mask, x, y, w, h):
      put(img, x, y, wood[0])
    elif x < 16:
      put(img, x, y, wood[4] if y <= 38 else wood[3])
    else:
      put(img, x, y, wood[2] if y <= 38 else wood[1])

  # 3. Carved base pedestal apron + splayed front wooden feet
  front_feet_mask: set[tuple[int, int]] = set()
  # Curved 3/4 lower collar apron
  for x in range(9, 23):
    y_apron = 40 + (1 if 13 <= x <= 18 else 0)
    for y in range(37, y_apron + 1):
      front_feet_mask.add((x, y))

  # Splayed front-left and front-right wooden feet
  splay_rows = [
      (39, 9, 13),
      (40, 8, 13),
      (41, 7, 12),
      (42, 6, 11),
      (43, 6, 10),
      (44, 6, 10),
      (45, 7, 9),
  ]
  for y, lx0, lx1 in splay_rows:
    for x in range(lx0, lx1 + 1):
      front_feet_mask.add((x, y))
      front_feet_mask.add((31 - x, y))

  for x, y in front_feet_mask:
    if is_border_pixel(front_feet_mask, x, y, w, h):
      put(img, x, y, wood[0])
      continue
    if x < 13:
      # Left splayed foot: bright top-left bevel
      if (x - 1, y) not in front_feet_mask or (x, y - 1) not in front_feet_mask:
        put(img, x, y, wood[6] if y <= 42 else wood[5])
      elif x <= 9:
        put(img, x, y, wood[5])
      else:
        put(img, x, y, wood[3])
    elif x > 18:
      # Right splayed foot: inner-left slope lit, outer-right shaded
      if (x - 1, y) not in front_feet_mask and y >= 41:
        put(img, x, y, wood[4])
      elif x <= 21:
        put(img, x, y, wood[3])
      else:
        put(img, x, y, wood[2] if y <= 42 else wood[1])
    else:
      # Center curved apron
      put(img, x, y, wood[4] if x <= 15 else wood[2])

  # 4. Pinecone wooden body core + imbricated carved scales (bottom-up + 3/4 top dome)
  body_mask: set[tuple[int, int]] = set()
  for y in range(3, 39):
    if y < 16:
      # Rounded 3/4 top dome contour
      t = (16.0 - y) / 13.5
      hw = 11.2 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
    elif y <= 26:
      hw = 11.4 + 0.4 * math.sin((y - 16) * 0.3)
    else:
      # Graceful taper down into wooden base collar
      t = (y - 26.0) / 12.5
      hw = 11.2 - 4.4 * (t**1.25)

    x_lo = int(round(15.5 - hw))
    x_hi = int(round(15.5 + hw))
    for x in range(x_lo, x_hi + 1):
      body_mask.add((x, y))
      nx = (x - 15.5) / max(1.0, hw)
      put(img, x, y, cha[4 if nx < -0.2 else (3 if nx < 0.3 else 2)])

  # Draw overlapping carved pinecone scales from lower front body up to front brow
  front_scale_tiers = [
      (34, [10, 16, 21], 3, 4, False),
      (30, [8, 13, 18, 23], 3, 4, False),
      (26, [6, 11, 16, 21, 25], 3, 4, False),
      (22, [5, 10, 16, 21, 26], 3, 4, False),
      (18, [5, 10, 16, 21, 26], 3, 4, False),
      (14, [6, 11, 16, 20, 25], 3, 4, True),
  ]
  for sy, xs, hw, sh, is_dome in front_scale_tiers:
    for sx in xs:
      draw_carved_scale(img, body_mask, sx, sy, hw, sh, is_dome)

  # Draw 3/4 top-down pinecone crown dome scales (y = 2..14) radiating around apex (16, 6)
  dome_scale_tiers = [
      (2, [12, 16, 19], 2, 3, True),
      (4, [9, 14, 18, 22], 2, 3, True),
      (10, [7, 11, 16, 20, 24], 3, 4, True),
      (7, [8, 13, 18, 23], 3, 3, True),
  ]
  for sy, xs, hw, sh, is_dome in dome_scale_tiers:
    for sx in xs:
      draw_carved_scale(img, body_mask, sx, sy, hw, sh, is_dome)

  # Sculpted apical spiral rosette bud at (15..16, 5..7) on the 3/4 top plane
  rosette = [
      (15, 5, cha[7]),
      (16, 5, cha[6]),
      (14, 6, cha[7]),
      (15, 6, cha[6]),
      (16, 6, cha[5]),
      (17, 6, cha[4]),
      (15, 7, cha[2]),
      (16, 7, cha[1]),
      (13, 5, cha[2]),
      (18, 5, cha[1]),
  ]
  for rx, ry, col in rosette:
    body_mask.add((rx, ry))
    put(img, rx, ry, col)

  # Material-matched outline around the bumpy carved pinecone case silhouette
  for x, y in list(body_mask):
    if is_border_pixel(body_mask, x, y, w, h):
      # Blend bottom edge smoothly into base pedestal collar
      if y >= 38 and 9 <= x <= 22:
        put(img, x, y, cha[0])
      else:
        put(img, x, y, cha[0])

  # 5. Round brass dial bearing two dark hands (centered at cx=16, cy=23)
  dcx, dcy = 16, 23
  socket_mask: set[tuple[int, int]] = set()
  bezel_fill: set[tuple[int, int]] = set()
  dial_inner: set[tuple[int, int]] = set()

  for y in range(15, 32):
    for x in range(8, 25):
      r2 = (x - dcx) ** 2 + (y - dcy) ** 2
      if r2 <= 54:
        socket_mask.add((x, y))
      if r2 <= 42:
        bezel_fill.add((x, y))
      if r2 <= 26:
        dial_inner.add((x, y))

  # Carved dark wood recess around the brass bezel
  for x, y in socket_mask:
    if (x, y) not in bezel_fill:
      put(img, x, y, cha[0] if (x + y) >= 38 else cha[1])

  # 1px crisp yellow[0] brass bezel outline around bezel_fill
  bezel_total = set(bezel_fill)
  for x, y in bezel_fill:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if (nx, ny) not in bezel_fill:
        bezel_total.add((nx, ny))
        put(img, nx, ny, yel[0])

  # Metallic brass bezel ring
  for x, y in bezel_fill - dial_inner:
    light = -(x - dcx) * 0.7 - (y - dcy) * 0.7
    if light > 2.8:
      put(img, x, y, yel[5])
    elif light > 0.6:
      put(img, x, y, yel[4])
    elif light > -1.8:
      put(img, x, y, yel[3])
    elif light > -3.5:
      put(img, x, y, yel[2])
    else:
      put(img, x, y, yel[1])

  # Brushed golden brass dial face with 3/4 top-left inner recess rim
  for x, y in dial_inner:
    near_bezel = any(
        (nx, ny) not in dial_inner
        for nx, ny in ((x - 1, y), (x, y - 1))
    )
    if near_bezel and (x + y) <= 39:
      put(img, x, y, yel[2])
    elif (x, y) in ((14, 20), (13, 21), (14, 21), (19, 26)):
      put(img, x, y, yel[5])
    elif (x + y) <= 40:
      put(img, x, y, yel[4])
    else:
      put(img, x, y, yel[3])

  # Cardinal brass hour pips (12, 3, 6, 9)
  for px, py in ((16, 18), (21, 23), (16, 28), (11, 23)):
    put(img, px, py, yel[1])

  # Two dark clock hands + center arbor pin
  # Minute hand pointing up (12 o'clock)
  for py in (22, 21, 20, 19):
    put(img, 16, py, ink[0])
  # Hour hand pointing down-right (4 o'clock)
  put(img, 17, 23, ink[1])
  put(img, 17, 24, ink[0])
  put(img, 18, 25, ink[0])
  put(img, 19, 25, ink[0])
  # Center arbor hub
  put(img, 16, 23, ink[0])

  return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )

  opaque_pixels = 0
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
        )
      if a == 255:
        opaque_pixels += 1
        if (r, g, b) not in ALLOWED_RGB:
          raise ValueError(
              f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
          )

  if opaque_pixels == 0:
    raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  random.seed(1634)
  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-lodge-hound-biscuit-tub", (32, 32), draw_hound_biscuit_tub()),
      ("fa-lodge-cattail-seat-rushes", (32, 16), draw_cattail_seat_rushes()),
      ("fa-lodge-pinecone-clock-case", (32, 48), draw_pinecone_clock_case()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()