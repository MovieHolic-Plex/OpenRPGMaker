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
  return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp
}


def put(px, w, h, x, y, color):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = color


def validate_sprite(img, expected_size):
  if img.mode != "RGBA":
    raise ValueError(f"Expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"Expected size {expected_size}, got {img.size}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"Palette violation {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at"
            f" ({x}, {y})"
        )


def draw_maple_seed_floor_fan():
  w, h = 32, 48
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)
  px = img.load()

  steel = PAL["steel"]
  yellow = PAL["yellow"]
  orange = PAL["orange"]
  fwood = PAL["floorwood"]
  asphalt = PAL["asphalt"]
  red = PAL["red"]

  cx = 15.5

  # 1. Soft opaque contact shadow under the weighted round base
  for y in range(38, 47):
    for x in range(4, 29):
      dx = (x - 16.3) / 11.4
      dy = (y - 42.6) / 3.9
      d2 = dx * dx + dy * dy
      if d2 <= 1.0:
        put(px, w, h, x, y, asphalt[0] if d2 < 0.78 else asphalt[1])

  # 2. Round weighted metal base in 3/4 top-down perspective
  base_rx = 10.5
  top_cy = 38.6
  top_ry = 4.0
  bot_cy = 41.4
  bot_ry = 4.0

  base_mask = set()
  top_mask = set()
  for y in range(33, 47):
    for x in range(4, 28):
      dx = (x - cx) / base_rx
      in_top = (dx * dx + ((y - top_cy) / top_ry) ** 2) <= 1.0
      in_bot = (dx * dx + ((y - bot_cy) / bot_ry) ** 2) <= 1.0
      in_mid = (abs(x - cx) <= base_rx) and (top_cy <= y <= bot_cy)
      if in_top or in_bot or in_mid:
        base_mask.add((x, y))
      if in_top:
        top_mask.add((x, y))

  for x, y in base_mask:
    is_edge = any(
        (nx, ny) not in base_mask
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    )
    if is_edge:
      put(px, w, h, x, y, steel[0])
      continue

    nx_rel = (x - cx) / base_rx
    if (x, y) in top_mask:
      ny_rel = (y - top_cy) / top_ry
      r2 = nx_rel * nx_rel + ny_rel * ny_rel
      # Check if on front rim bevel of top plane
      is_front_rim = (x, y + 1) not in top_mask and y >= top_cy
      if is_front_rim:
        if nx_rel < -0.15:
          col = steel[6]
        elif nx_rel < 0.35:
          col = steel[5]
        else:
          col = steel[3]
      else:
        # 3/4 top plane lit from top-left, with recessed weight ring detail
        light = -0.6 * nx_rel - 0.55 * ny_rel
        ring = 0.45 <= r2 <= 0.62
        if light > 0.42:
          col = steel[5] if ring else steel[6]
        elif light > 0.12:
          col = steel[4] if ring else steel[5]
        elif light > -0.22:
          col = steel[3] if ring else steel[4]
        else:
          col = steel[2] if ring else steel[3]
      put(px, w, h, x, y, col)
    else:
      # Front vertical cylindrical wall of weighted base
      if nx_rel < -0.55:
        col = steel[3]
      elif nx_rel < -0.15:
        col = steel[5]
      elif nx_rel < 0.25:
        col = steel[4]
      elif nx_rel < 0.62:
        col = steel[2]
      else:
        col = steel[1]
      put(px, w, h, x, y, col)

  # Raised central pole socket collar on top of weighted base
  for y in range(36, 41):
    for x in range(11, 21):
      dx = (x - cx) / 4.0
      dy = (y - 38.2) / 1.9
      d2 = dx * dx + dy * dy
      if d2 <= 1.0:
        if d2 > 0.68:
          put(px, w, h, x, y, steel[1] if y < 39 else steel[0])
        else:
          put(px, w, h, x, y, steel[6] if dx < -0.15 else (steel[4] if dx < 0.3 else steel[2]))

  # Tiny speed control buttons on front-left of weighted base top plane
  put(px, w, h, 8, 39, red[0])
  put(px, w, h, 9, 38, red[5])
  put(px, w, h, 9, 39, red[3])
  put(px, w, h, 10, 40, yellow[0])
  put(px, w, h, 11, 39, yellow[5])
  put(px, w, h, 11, 40, yellow[3])

  # 3. Short straight vertical metal pole (x = 14..17, y = 18..38)
  draw.rectangle([14, 18, 17, 38], fill=steel[0])
  for y in range(18, 38):
    in_upper_shadow = y < 23
    put(px, w, h, 14, y, steel[0])
    put(px, w, h, 15, y, steel[3] if in_upper_shadow else (steel[6] if y < 31 else steel[5]))
    put(px, w, h, 16, y, steel[2] if in_upper_shadow else (steel[4] if y < 31 else steel[3]))
    put(px, w, h, 17, y, steel[0])
  # Base of pole join highlight
  put(px, w, h, 15, 38, steel[4])
  put(px, w, h, 16, 38, steel[2])

  # Brass height-adjustment collar ring on straight pole
  for y in (29, 30):
    put(px, w, h, 13, y, yellow[0])
    put(px, w, h, 14, y, yellow[4] if y == 29 else yellow[3])
    put(px, w, h, 15, y, yellow[5] if y == 29 else yellow[4])
    put(px, w, h, 16, y, yellow[3] if y == 29 else yellow[2])
    put(px, w, h, 17, y, yellow[1])
    put(px, w, h, 18, y, yellow[0])

  # 4. 3/4 Top-down cylindrical steel motor housing behind the hub
  motor_mask = set()
  for y in range(7, 17):
    for x in range(11, 21):
      dx = (x - cx) / 4.4
      in_back = (dx * dx + ((y - 9.8) / 2.2) ** 2) <= 1.0
      in_front = (dx * dx + ((y - 13.5) / 2.4) ** 2) <= 1.0
      in_barrel = (abs(x - cx) <= 4.4) and (9.8 <= y <= 13.5)
      if in_back or in_front or in_barrel:
        motor_mask.add((x, y))

  for x, y in motor_mask:
    is_edge = any(
        (nx, ny) not in motor_mask
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    )
    if is_edge:
      put(px, w, h, x, y, steel[0])
    else:
      nx_rel = (x - cx) / 4.4
      if y <= 12:
        # Visible 3/4 top plane of motor cylinder
        col = steel[6] if nx_rel < -0.2 else (steel[5] if nx_rel < 0.25 else steel[3])
      else:
        col = steel[4] if nx_rel < 0.0 else steel[2]
      put(px, w, h, x, y, col)

  # Cooling vent slots on top of motor housing
  for vx in (14, 15, 16, 17):
    put(px, w, h, vx, 10, steel[1] if vx >= 16 else steel[2])
    put(px, w, h, vx, 12, steel[1] if vx >= 16 else steel[2])

  # 5. Four winged maple seed blades around central hub (X layout: 45, 135, 225, 315 deg)
  hub_cy = 14.5
  foreshorten_y = 0.86
  blade_angles = [
      math.radians(225.0),
      math.radians(315.0),
      math.radians(45.0),
      math.radians(135.0),
  ]

  for ang in blade_angles:
    dir_x = math.cos(ang)
    dir_y = math.sin(ang)
    # Clockwise perpendicular for stiff leading spine (-v), CCW for broad wing (+v)
    ccw_x = math.sin(ang)
    ccw_y = -math.cos(ang)

    raw_blade = {}
    for y in range(1, 31):
      for x in range(1, 31):
        # Un-foreshorten into rotor plane around (cx, hub_cy)
        rx = x - cx
        ry = (y - hub_cy) / foreshorten_y
        u = rx * dir_x + ry * dir_y
        v = rx * ccw_x + ry * ccw_y

        if u < 2.0 or u > 17.8:
          continue
        t = (u - 2.0) / 15.8

        # Stiff leading spine edge (v_lead) and broad rounded samara wing edge (v_trail)
        v_lead = -1.15 - 0.65 * math.sin(math.pi * min(1.0, t * 0.92))
        if t < 0.20:
          # Plump seed nutlet near hub pinching slightly into wing waist
          nut_bulge = math.sin((t / 0.20) * math.pi)
          v_trail = 1.25 + 0.35 * nut_bulge
        else:
          tw = (t - 0.20) / 0.80
          # Classic samara wing swell peaking around 65% out, rounding at tip
          swell = math.sin(math.pi * (tw ** 0.78))
          v_trail = 1.15 + 3.05 * swell * (1.0 - 0.15 * tw)
          if tw > 0.86:
            tip_k = (1.0 - tw) / 0.14
            v_trail = v_lead + (v_trail - v_lead) * max(0.0, tip_k ** 0.55)

        if v_lead <= v <= v_trail:
          raw_blade[(x, y)] = (u, v, t, v_lead, v_trail)

    # Fill tiny pinholes
    filled_set = set(raw_blade.keys())
    for y in range(1, 31):
      for x in range(1, 31):
        if (x, y) not in filled_set:
          nbrs = [
              (nx, ny)
              for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
              if (nx, ny) in raw_blade
          ]
          if len(nbrs) >= 3:
            filled_set.add((x, y))
            raw_blade[(x, y)] = raw_blade[nbrs[0]]

    # Prune 1-pixel isolated spurs
    for _ in range(2):
      to_remove = []
      for x, y in filled_set:
        n_cnt = sum(
            1
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if (nx, ny) in filled_set
        )
        if n_cnt <= 1:
          to_remove.append((x, y))
      for pt in to_remove:
        filled_set.remove(pt)

    # Render blade pixels with material-ramp dark outlines and venation
    for x, y in filled_set:
      u, v, t, v_lead, v_trail = raw_blade[(x, y)]
      is_nutlet = t < 0.23
      dist_hub = math.hypot(x - cx, (y - hub_cy) / foreshorten_y)
      is_outline = dist_hub > 2.6 and any(
          (nx, ny) not in filled_set
          for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
      )

      if is_outline:
        put(px, w, h, x, y, fwood[0] if is_nutlet else orange[0])
        continue

      # Global top-left directional light
      glit = -0.52 * ((x - cx) / 13.0) - 0.62 * ((y - hub_cy) / 12.0)

      if is_nutlet:
        # Plump chestnut/russet seed case attached to hub
        if glit > 0.15 or v < 0.0:
          col = fwood[4] if glit > 0.35 else fwood[3]
        elif glit > -0.15:
          col = fwood[2]
        else:
          col = fwood[1]
        put(px, w, h, x, y, col)
      else:
        span = max(0.2, v_trail - v_lead)
        v_frac = (v - v_lead) / span
        if v_frac < 0.26:
          # Thick rigid leading spine ridge of the maple seed
          if glit > 0.22:
            col = yellow[4]
          elif glit > -0.15:
            col = orange[5]
          else:
            col = orange[4]
        else:
          # Broad papery amber wing membrane
          if glit > 0.38:
            idx = 5
          elif glit > 0.08:
            idx = 4
          elif glit > -0.25:
            idx = 3
          else:
            idx = 2

          # Two delicate curved diagonal samara veins branching from spine
          vein1 = 0.34 + 0.30 * v_frac
          vein2 = 0.58 + 0.28 * v_frac
          if 0.26 <= v_frac <= 0.86 and (
              abs(t - vein1) < 0.036 or abs(t - vein2) < 0.036
          ):
            idx = max(1, idx - 1)

          col = orange[idx]
        put(px, w, h, x, y, col)

  # 6. Central brass hub clamping the 4 maple-seed roots (3/4 top-down cap)
  hub_mask = set()
  for y in range(11, 19):
    for x in range(12, 20):
      dx = (x - cx) / 3.6
      dy = (y - (hub_cy + 0.3)) / 3.3
      if dx * dx + dy * dy <= 1.0:
        hub_mask.add((x, y))

  for x, y in hub_mask:
    is_edge = any(
        (nx, ny) not in hub_mask
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    )
    if is_edge:
      put(px, w, h, x, y, yellow[0])
      continue

    dx = (x - cx) / 3.0
    dy = (y - (hub_cy + 0.3)) / 2.8
    r2 = dx * dx + dy * dy
    light = -0.65 * dx - 0.65 * dy
    if r2 <= 0.48:
      # Raised central brass spinner nose cap
      if light > 0.35:
        col = yellow[5]
      elif light > -0.05:
        col = yellow[4]
      else:
        col = yellow[3]
    else:
      # Clamping brass flange collar
      if light > 0.45:
        col = yellow[4]
      elif light > 0.0:
        col = yellow[3]
      elif light > -0.4:
        col = yellow[2]
      else:
        col = yellow[1]
    put(px, w, h, x, y, col)

  return img


def draw_coin_7x5(px, w, h, ox, oy, ramp6, shadow_col):
  # Crisp 7x5 3/4 top-down coin with 1px front rim thickness & ground shadow
  shadow_pts = [(ox + 2, oy + 5), (ox + 3, oy + 5), (ox + 4, oy + 5), (ox + 5, oy + 5), (ox + 6, oy + 4)]
  for sx, sy in shadow_pts:
    put(px, w, h, sx, sy, shadow_col)

  rows = [
      [-1, 0, 0, 0, 0, 0, -1],
      [0, 5, 5, 4, 3, 2, 0],
      [0, 4, 5, 2, 3, 1, 0],
      [0, 2, 3, 3, 2, 1, 0],
      [-1, 0, 0, 0, 0, 0, -1],
  ]
  for dy, row in enumerate(rows):
    for dx, idx in enumerate(row):
      if idx >= 0:
        put(px, w, h, ox + dx, oy + dy, ramp6[idx])


def draw_snap_pea_zip_purse():
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  fol = PAL["foliage"]
  moss = PAL["moss"]
  yellow = PAL["yellow"]
  steel = PAL["steel"]
  asphalt = PAL["asphalt"]

  # 1. Compute plump sideways curved snap-pea pod silhouette (x = 5..29)
  col_bounds = {}
  col_mid = {}
  col_half = {}
  for x in range(5, 28):
    s = (x - 4.0) / 25.0
    arch = 4.0 * s * (1.0 - s)
    y_mid = 12.2 * (1.0 - s) + 10.0 * s + 3.7 * arch
    env = math.sin(math.pi * (0.08 + 0.90 * s)) ** 0.62
    # Gentle organic swell ripples from 4 peas inside
    pea_ripple = 0.28 * math.cos((x - 9.0) * (2.0 * math.pi / 4.5)) if 7 <= x <= 24 else 0.0
    taper = 0.78 if s > 0.88 else 1.0
    half_h = 8.4 * env * taper + pea_ripple
    yt = int(round(y_mid - half_h))
    yb = int(round(y_mid + half_h))
    col_bounds[x] = (yt, yb)
    col_mid[x] = y_mid
    col_half[x] = half_h

  # Upturned tapered snap-pea beak tip on the right (x = 28..29)
  yt27, yb27 = col_bounds[27]
  col_bounds[28] = (yt27, max(yt27 + 2, yb27 - 2))
  col_mid[28] = 0.5 * (col_bounds[28][0] + col_bounds[28][1])
  col_half[28] = 0.5 * (col_bounds[28][1] - col_bounds[28][0])

  col_bounds[29] = (yt27, max(yt27 + 1, yb27 - 4))
  col_mid[29] = 0.5 * (col_bounds[29][0] + col_bounds[29][1])
  col_half[29] = 0.5 * (col_bounds[29][1] - col_bounds[29][0])

  # 2. Opaque contact shadow underneath the plump pod
  for x in range(6, 27):
    _, yb = col_bounds[x]
    put(px, w, h, x + 1, yb + 1, asphalt[0])
    if 8 <= x <= 21:
      put(px, w, h, x + 1, yb + 2, asphalt[1])

  # 3. Build watertight pod mask & shade 3/4 top plane + rounded front belly
  pod_set = set()
  for x, (yt, yb) in col_bounds.items():
    for y in range(yt, yb + 1):
      pod_set.add((x, y))

  pea_centers_x = [9.0, 13.5, 18.0, 22.5]

  for x, y in pod_set:
    is_outline = any(
        (nx, ny) not in pod_set
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
    )
    if is_outline:
      put(px, w, h, x, y, fol[0])
      continue

    yt, yb = col_bounds[x]
    span = max(1.0, float(yb - yt))
    v_rel = (y - yt) / span  # 0.0 = back-top edge, 1.0 = front-bottom edge
    horiz_light = -0.22 * ((x - 15.0) / 12.0)

    # Top plane occupies ~42% of height (v_rel in [0.0, 0.42]); shoulder at ~0.42
    if v_rel <= 0.44:
      # 3/4 top surface of closed pea-pod purse
      shoulder_boost = 0.22 if 0.34 <= v_rel <= 0.44 else 0.0
      top_val = 0.62 + horiz_light + shoulder_boost - 0.15 * abs(v_rel - 0.36)
      if top_val > 0.78:
        col = fol[6]
      elif top_val > 0.52:
        col = fol[5]
      else:
        col = fol[4]
      put(px, w, h, x, y, col)
    else:
      # Rounded 3D front face with 4 plump internal pea bulges
      f_rel = (v_rel - 0.44) / 0.56  # 0.0 at top-front shoulder, 1.0 at bottom outline
      pea_bump = 0.0
      pea_cy = yt + 0.62 * span
      for pcx in pea_centers_x:
        dx_p = (x - pcx) / 2.35
        dy_p = (y - pea_cy) / (0.28 * span + 0.8)
        d2 = dx_p * dx_p + dy_p * dy_p
        if d2 < 1.25:
          # Spherical top-left specular normal contribution per pea bulge
          bump = (1.25 - d2) * (-0.32 * dx_p - 0.35 * dy_p + 0.22)
          if bump > pea_bump:
            pea_bump = bump

      # Subtle crease darkening between adjacent peas
      valley = 0.0
      for vcx in (11.25, 15.75, 20.25):
        if abs(x - vcx) < 0.85 and 0.15 < f_rel < 0.80:
          valley = 0.14

      lit = (1.0 - f_rel) * 0.78 + horiz_light + pea_bump - valley
      if f_rel > 0.86:
        # Lower pod suture / tailored bottom seam shadow
        col = fol[1] if (x % 2 == 0 or f_rel > 0.92) else fol[2]
      elif lit > 0.84:
        col = fol[6]
      elif lit > 0.58:
        col = fol[5]
      elif lit > 0.34:
        col = fol[4]
      elif lit > 0.14:
        col = fol[3]
      else:
        col = fol[2]
      put(px, w, h, x, y, col)

  # 4. Brass zipper running lengthwise along the curved 3/4 top seam (x = 7..26)
  zip_y_map = {}
  for x in range(7, 27):
    yt, yb = col_bounds[x]
    zy = int(round(yt + 0.21 * (yb - yt)))
    zip_y_map[x] = zy

    # Dark green tailored zipper tape / stitch piping bordering the brass teeth
    if (x, zy - 1) in pod_set and zy - 1 > yt:
      put(px, w, h, x, zy - 1, fol[1] if x % 2 == 0 else fol[2])
    if (x, zy + 2) in pod_set and zy + 2 < yb:
      put(px, w, h, x, zy + 2, fol[1] if x % 2 == 1 else fol[2])

    # Brass end-stops at x=7 and x=26; staggered interlocked brass teeth between
    if x in (7, 26):
      put(px, w, h, x, zy, yellow[0])
      if zy + 1 < yb:
        put(px, w, h, x, zy + 1, yellow[0])
    else:
      bright_tooth = yellow[5] if x < 17 else yellow[4]
      mid_tooth = yellow[4] if x < 19 else yellow[3]
      if x % 2 == 0:
        put(px, w, h, x, zy, bright_tooth)
        put(px, w, h, x, zy + 1, yellow[1])
      else:
        put(px, w, h, x, zy, yellow[1])
        put(px, w, h, x, zy + 1, mid_tooth)

  # 5. Leafy green snap-pea calyx cap & curled vine stem at left end (x = 1..7)
  calyx_pixels = {
      # Pointed sepals gripping left end of pod
      (4, 9): moss[0], (5, 9): moss[0], (6, 9): moss[0],
      (3, 10): moss[0], (4, 10): moss[5], (5, 10): moss[4], (6, 10): moss[5], (7, 10): moss[0],
      (3, 11): moss[4], (4, 11): moss[4], (5, 11): moss[3], (6, 11): moss[0],
      (3, 12): moss[0], (4, 12): moss[3], (5, 12): moss[4], (6, 12): moss[3], (7, 12): moss[0],
      (3, 13): moss[0], (4, 13): moss[2], (5, 13): moss[3], (6, 13): moss[0],
      (4, 14): moss[0], (5, 14): moss[2], (6, 14): moss[2], (7, 14): moss[0],
      (5, 15): moss[0], (6, 15): moss[0],
      # Curled snap-pea stem arching up-left
      (3, 5): moss[0], (4, 5): moss[0],
      (2, 6): moss[0], (3, 6): moss[5], (4, 6): moss[4], (5, 6): moss[0],
      (1, 7): moss[0], (2, 7): moss[5], (3, 7): moss[3], (4, 7): moss[0],
      (1, 8): moss[0], (2, 8): moss[4], (3, 8): moss[0],
      (1, 9): moss[0], (2, 9): moss[4], (3, 9): moss[3],
      (2, 10): moss[0],
  }
  for (cx_p, cy_p), col in calyx_pixels.items():
    put(px, w, h, cx_p, cy_p, col)

  # 6. Brass zipper slider (pulled closed near left end) + small angled pull tab
  sx = 9
  sy = zip_y_map[10]
  # Cast shadow from dangling pull tab onto green pod front-top shoulder
  for shx, shy in ((sx + 4, sy + 4), (sx + 4, sy + 5), (sx + 4, sy + 6), (sx + 2, sy + 7), (sx + 3, sy + 7)):
    if (shx, shy) in pod_set:
      put(px, w, h, shx, shy, fol[1])

  # 3x3 brass zipper slider carriage
  slider_pts = {
      (sx, sy - 1): yellow[0], (sx + 1, sy - 1): yellow[5], (sx + 2, sy - 1): yellow[0],
      (sx, sy): yellow[4], (sx + 1, sy): yellow[5], (sx + 2, sy): yellow[3],
      (sx, sy + 1): yellow[0], (sx + 1, sy + 1): yellow[3], (sx + 2, sy + 1): yellow[0],
  }
  for (px_x, px_y), col in slider_pts.items():
    put(px, w, h, px_x, px_y, col)

  # Small dangling brass pull tab with tiny keyhole
  tab_pts = {
      (sx + 1, sy + 2): yellow[4], (sx + 2, sy + 2): yellow[0],
      (sx, sy + 3): yellow[0], (sx + 1, sy + 3): yellow[5], (sx + 2, sy + 3): yellow[4], (sx + 3, sy + 3): yellow[0],
      (sx, sy + 4): yellow[0], (sx + 1, sy + 4): yellow[4], (sx + 2, sy + 4): yellow[1], (sx + 3, sy + 4): yellow[0],
      (sx, sy + 5): yellow[0], (sx + 1, sy + 5): yellow[3], (sx + 2, sy + 5): yellow[2], (sx + 3, sy + 5): yellow[0],
      (sx + 1, sy + 6): yellow[0], (sx + 2, sy + 6): yellow[0],
  }
  for (px_x, px_y), col in tab_pts.items():
    put(px, w, h, px_x, px_y, col)

  # 7. A few coins beside the purse in 3/4 top-down view (2 brass/gold, 1 silver)
  gold_ramp = [yellow[0], yellow[1], yellow[2], yellow[3], yellow[4], yellow[5]]
  silver_ramp = [steel[0], steel[2], steel[3], steel[4], steel[5], steel[6]]

  # Back-right gold coin tucked under the upturned pod tip
  draw_coin_7x5(px, w, h, 23, 19, gold_ramp, asphalt[0])
  # Front-right gold coin slightly overlapping foreground
  draw_coin_7x5(px, w, h, 18, 24, gold_ramp, asphalt[0])
  # Front-middle silver coin beside it
  draw_coin_7x5(px, w, h, 10, 25, silver_ramp, asphalt[0])

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-fairy-maple-seed-ceiling-fan", (32, 48), draw_maple_seed_floor_fan()),
      ("fa-fairy-snap-pea-zip-purse", (32, 32), draw_snap_pea_zip_purse()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()