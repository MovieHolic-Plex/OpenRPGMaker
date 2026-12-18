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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = set()
for ramp in P.values():
  for r, g, b, _ in ramp:
    ALLOWED_RGB.add((r, g, b))


def verify_sprite(img, expected_size, name):
  if img.size != expected_size:
    raise ValueError(
        f"{name}: Expected size {expected_size}, got {img.size}"
    )
  if img.mode != "RGBA":
    raise ValueError(f"{name}: Expected RGBA mode, got {img.mode}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: Color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
        )


def put(px, w, h, x, y, color):
  if 0 <= x < w and 0 <= y < h:
    px[x, y] = color


def draw_heart_flower(px, w, h, cx, cy, is_lit_side=True):
  """Draws a detailed 3/4 hanging heart-shaped bleeding-heart flower (5x6 px)

  with pink heart lobes and white protruding inner petals at bottom.
  """
  pk = P["pink"]
  wh = P["white"]
  mp = P["maple"]

  # Stem attachment / pedicel (1px above top notch)
  put(px, w, h, cx, cy - 1, mp[2])

  # Row 0 (top shoulder lobes with central cleft)
  put(px, w, h, cx - 2, cy, pk[0])
  put(px, w, h, cx - 1, cy, pk[5] if is_lit_side else pk[4])
  put(px, w, h, cx, cy, pk[1])  # central top cleft
  put(px, w, h, cx + 1, cy, pk[3] if is_lit_side else pk[2])
  put(px, w, h, cx + 2, cy, pk[0])

  # Row 1 (widest upper heart body - 3/4 top plane highlight on left lobe)
  put(px, w, h, cx - 2, cy + 1, pk[0])
  put(px, w, h, cx - 1, cy + 1, pk[5])
  put(px, w, h, cx, cy + 1, pk[4] if is_lit_side else pk[3])
  put(px, w, h, cx + 1, cy + 1, pk[2])
  put(px, w, h, cx + 2, cy + 1, pk[0])

  # Row 2 (lower heart body)
  put(px, w, h, cx - 2, cy + 2, pk[0])
  put(px, w, h, cx - 1, cy + 2, pk[4])
  put(px, w, h, cx, cy + 2, pk[3])
  put(px, w, h, cx + 1, cy + 2, pk[1])
  put(px, w, h, cx + 2, cy + 2, pk[0])

  # Row 3 (narrowing lower lobes where white inner petals emerge)
  put(px, w, h, cx - 1, cy + 3, pk[1])
  put(px, w, h, cx, cy + 3, wh[6])  # bright white inner petal core
  put(px, w, h, cx + 1, cy + 3, pk[0])

  # Row 4 (hanging white droplet tip)
  put(px, w, h, cx - 1, cy + 4, wh[1])
  put(px, w, h, cx, cy + 4, wh[6])
  put(px, w, h, cx + 1, cy + 4, wh[0])

  # Row 5 (bottom point of droplet)
  put(px, w, h, cx, cy + 5, wh[2])


def make_bleeding_heart():
  """id 'fa-bleeding-heart': 32x32 px.

  Two bent red stems carry rows of hanging pink heart-shaped flowers with white
  tips above a low mound of blue-green divided leaves.
  """
  w, h = 32, 32
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  tl = P["teal"]
  md = P["midori"]
  mp = P["maple"]
  rd = P["red"]
  ink = P["ink"]
  sl = P["soil"]

  # 1. Soft opaque contact shadow under the low mound (y=27..30, x=4..27)
  for y in range(27, 31):
    for x in range(4, 28):
      dx = (x - 15.5) / 12.0
      dy = (y - 28.0) / 2.5
      d = dx * dx + dy * dy
      if d <= 1.0:
        if d > 0.72:
          put(px, w, h, x, y, sl[0])
        else:
          put(px, w, h, x, y, ink[0])

  # 2. Low mound of blue-green divided leaves (y=16..29, x=3..28)
  # Represented as overlapping fern-like divided leaflets in 3/4 view:
  # Top plane of mound: y=16..22 (brighter teal/midori top surfaces)
  # Front face of mound: y=23..28 (deeper shaded leaflets and crevices)
  leaf_clusters = [
      # Back/top-plane clusters (y=17..22)
      (11, 18, 4, 3, True),
      (16, 17, 5, 3, True),
      (21, 18, 4, 3, False),
      (7, 20, 4, 3, True),
      (13, 20, 5, 3, True),
      (19, 20, 5, 3, False),
      (24, 20, 4, 3, False),
      # Mid/front-plane divided leaf clusters (y=22..26)
      (5, 23, 4, 3, True),
      (10, 23, 5, 4, True),
      (16, 23, 5, 4, True),
      (21, 23, 5, 4, False),
      (26, 23, 3, 3, False),
      # Lower front fringe leaflets (y=25..28)
      (7, 26, 4, 3, True),
      (13, 26, 5, 3, True),
      (19, 26, 5, 3, False),
      (24, 26, 4, 2, False),
  ]

  # Base fill of leaf mound so there are no unintended holes
  for y in range(17, 29):
    for x in range(3, 29):
      dx = (x - 15.5) / 13.0
      dy = (y - 23.0) / 6.0
      if dx * dx + dy * dy <= 0.95:
        put(px, w, h, x, y, tl[0])

  # Draw divided compound leaflets (3-pronged finger shapes per cluster)
  for cx, cy, rx, ry, is_left in leaf_clusters:
    for dy in range(-ry, ry + 1):
      for dx in range(-rx, rx + 1):
        x, y = cx + dx, cy + dy
        dist = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
        if dist <= 1.05:
          # notched edges to give divided compound leaf look
          if (dx + dy) % 3 == 0 and dist > 0.65:
            put(px, w, h, x, y, tl[0])
            continue
          if dist > 0.80:
            put(px, w, h, x, y, tl[0])
          else:
            # Top-left lighting + 3/4 top-plane vs front-face shading
            is_top_plane = y <= 22
            if dx < 0 and dy < 0:
              c = tl[4] if is_top_plane and is_left else tl[3]
            elif dx <= 0 and dy <= 1:
              c = tl[3] if is_top_plane else md[4]
            elif dy >= 1 or dx > 1:
              c = tl[1] if not is_top_plane else tl[2]
            else:
              c = md[3]
            put(px, w, h, x, y, c)

  # Crisp leaflet vein highlights & serrated tips on the blue-green foliage
  top_leaf_highlights = [
      # Left-top bright divided leaf fingers
      (6, 20, tl[4]),
      (7, 19, tl[5]),
      (8, 20, tl[4]),
      (5, 22, tl[4]),
      (6, 22, tl[5]),
      (10, 17, tl[4]),
      (11, 17, tl[5]),
      (12, 18, tl[4]),
      (9, 19, tl[4]),
      (15, 16, tl[4]),
      (16, 16, tl[5]),
      (17, 17, tl[4]),
      (12, 20, tl[4]),
      (13, 19, tl[5]),
      (14, 20, tl[4]),
      (8, 23, tl[3]),
      (9, 22, tl[4]),
      (10, 23, tl[3]),
      (14, 22, tl[4]),
      (15, 21, tl[5]),
      (16, 22, tl[3]),
      # Right side cooler midori/teal divided leaflets
      (19, 18, md[5]),
      (20, 17, tl[4]),
      (21, 18, md[4]),
      (23, 19, md[4]),
      (24, 19, tl[3]),
      (25, 20, md[3]),
      (19, 21, md[4]),
      (20, 21, tl[3]),
      (21, 22, md[3]),
      (23, 22, md[4]),
      (24, 23, md[3]),
      (25, 23, tl[2]),
      # Front face divided leaf tips & dark crevices
      (7, 25, tl[3]),
      (8, 26, tl[2]),
      (11, 25, tl[1]),
      (12, 25, tl[3]),
      (13, 26, tl[2]),
      (15, 25, tl[1]),
      (17, 25, md[3]),
      (18, 26, tl[2]),
      (20, 25, tl[1]),
      (22, 25, md[2]),
      (23, 26, tl[1]),
  ]
  for x, y, c in top_leaf_highlights:
    put(px, w, h, x, y, c)

  # Deep crevices between divided leaves inside mound
  crevices = [
      (9, 21),
      (14, 19),
      (18, 19),
      (22, 20),
      (8, 24),
      (12, 23),
      (17, 23),
      (21, 24),
      (25, 24),
      (10, 26),
      (16, 26),
      (21, 26),
  ]
  for x, y in crevices:
    put(px, w, h, x, y, tl[0])

  # 3. Two gracefully arching red stems rising from center of leaf mound
  # Left stem arches up-left from (15, 19) to peak around (8, 3) then out to (2, 6)
  left_stem_pts = [
      (15, 20),
      (15, 18),
      (14, 16),
      (14, 14),
      (13, 12),
      (13, 10),
      (12, 8),
      (11, 6),
      (10, 5),
      (9, 4),
      (8, 3),
      (7, 3),
      (6, 3),
      (5, 4),
      (4, 4),
      (3, 5),
      (2, 6),
  ]
  # Right stem arches up-right from (17, 20) to peak around (23, 5) then out to (29, 8)
  right_stem_pts = [
      (17, 21),
      (17, 19),
      (17, 17),
      (18, 15),
      (18, 13),
      (19, 11),
      (20, 9),
      (21, 7),
      (22, 6),
      (23, 5),
      (24, 5),
      (25, 5),
      (26, 6),
      (27, 6),
      (28, 7),
      (29, 8),
  ]

  # Draw stem outlines first (maple[0]), then lit red/maple cores
  for stem_pts, is_left_stem in [(left_stem_pts, True), (right_stem_pts, False)]:
    for sx, sy in stem_pts:
      for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        put(px, w, h, sx + ox, sy + oy, mp[0])
    for i, (sx, sy) in enumerate(stem_pts):
      # Top/left edge gets bright red highlight, underside gets deep maple
      if is_left_stem:
        c_core = rd[4] if sy <= 8 else rd[3]
        put(px, w, h, sx, sy, c_core)
        if sy <= 6:
          put(px, w, h, sx, sy - 1, rd[4])
          put(px, w, h, sx, sy - 2, mp[0])
      else:
        c_core = rd[3] if sy <= 9 else mp[3]
        put(px, w, h, sx, sy, c_core)

  # Small red-pink terminal bud at the outer tip of each arching stem
  # Left terminal bud at (1, 7)..(2, 8)
  put(px, w, h, 1, 6, mp[0])
  put(px, w, h, 1, 7, P["pink"][3])
  put(px, w, h, 2, 7, P["pink"][2])
  put(px, w, h, 1, 8, P["white"][5])
  put(px, w, h, 2, 8, mp[0])

  # Right terminal bud at (30, 9)..(30, 10)
  put(px, w, h, 30, 8, mp[0])
  put(px, w, h, 29, 9, P["pink"][2])
  put(px, w, h, 30, 9, P["pink"][3])
  put(px, w, h, 30, 10, P["white"][4])
  put(px, w, h, 29, 10, mp[0])

  # 4. Rows of hanging pink heart-shaped flowers with white tips along both stems
  # Left stem carries 3 distinct hanging hearts in an ascending row:
  draw_heart_flower(px, w, h, cx=4, cy=6, is_lit_side=True)
  draw_heart_flower(px, w, h, cx=8, cy=5, is_lit_side=True)
  draw_heart_flower(px, w, h, cx=12, cy=9, is_lit_side=True)

  # Right stem carries 3 distinct hanging hearts in a descending row:
  draw_heart_flower(px, w, h, cx=20, cy=10, is_lit_side=False)
  draw_heart_flower(px, w, h, cx=24, cy=7, is_lit_side=False)
  draw_heart_flower(px, w, h, cx=28, cy=9, is_lit_side=False)

  return img


def make_fiddlehead_crown():
  """id 'fa-fiddlehead-crown': 16x16 px.

  Three bright green fiddleheads rise from a russet crown, with their tight
  spiral tips turned forward and papery brown scales around the stem bases.
  """
  w, h = 16, 16
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()

  ink = P["ink"]
  sl = P["soil"]
  ch = P["cha"]
  bk = P["brick"]
  fl = P["foliage"]
  gn = P["green"]
  st = P["straw"]

  # 1. Opaque contact shadow under the russet crown (y=13..15, x=2..13)
  for x in range(3, 13):
    put(px, w, h, x, 14, sl[0])
  for x in range(4, 12):
    put(px, w, h, x, 15, ink[0])
  put(px, w, h, 2, 13, sl[0])
  put(px, w, h, 13, 13, sl[0])

  # 2. Russet crown base (y=10..14, x=2..13) in 3/4 view with papery brown scales
  # Dark outline of crown (cha[0])
  crown_outline = [
      (3, 11),
      (2, 12),
      (2, 13),
      (3, 14),
      (4, 14),
      (5, 14),
      (6, 14),
      (7, 14),
      (8, 14),
      (9, 14),
      (10, 14),
      (11, 14),
      (12, 14),
      (13, 13),
      (13, 12),
      (12, 11),
  ]
  for x, y in crown_outline:
    put(px, w, h, x, y, ch[0])

  # Russet crown body & fibrous texture (brick + cha shades)
  crown_pixels = [
      # Row 11 (top rim of russet crown + papery scales around stem bases)
      (4, 11, st[4]),
      (5, 11, ch[5]),
      (6, 11, bk[4]),
      (7, 11, st[3]),
      (8, 11, ch[4]),
      (9, 11, bk[3]),
      (10, 11, st[2]),
      (11, 11, ch[2]),
      # Row 12 (mid crown with overlapping russet & papery brown scales)
      (3, 12, ch[4]),
      (4, 12, bk[5]),
      (5, 12, st[3]),
      (6, 12, bk[4]),
      (7, 12, ch[3]),
      (8, 12, st[2]),
      (9, 12, bk[3]),
      (10, 12, ch[3]),
      (11, 12, bk[2]),
      (12, 12, ch[1]),
      # Row 13 (lower shaded front face of russet crown)
      (3, 13, ch[2]),
      (4, 13, bk[3]),
      (5, 13, ch[3]),
      (6, 13, bk[2]),
      (7, 13, ch[2]),
      (8, 13, bk[2]),
      (9, 13, ch[1]),
      (10, 13, bk[1]),
      (11, 13, ch[1]),
      (12, 13, ch[0]),
  ]
  for x, y, c in crown_pixels:
    put(px, w, h, x, y, c)

  # 3. Three bright green fiddleheads rising from the crown, tight spiral tips turned forward
  # Fiddlehead 1: Left frond (x=1..5, y=3..10), stem at x=4, spiral curled forward/right
  left_frond = [
      # Dark outline (foliage[0])
      (2, 3, fl[0]),
      (3, 3, fl[0]),
      (4, 3, fl[0]),
      (1, 4, fl[0]),
      (5, 4, fl[0]),
      (1, 5, fl[0]),
      (5, 5, fl[0]),
      (1, 6, fl[0]),
      (5, 6, fl[0]),
      (2, 7, fl[0]),
      (3, 8, fl[0]),
      (3, 9, fl[0]),
      (3, 10, fl[0]),
      # Bright top-plane of spiral crozier (y=4..6)
      (2, 4, fl[6]),
      (3, 4, fl[6]),
      (4, 4, fl[5]),
      (2, 5, fl[5]),
      (3, 5, fl[1]),  # tight inner spiral hole
      (4, 5, fl[6]),  # forward-turned spiral tip highlight
      (2, 6, fl[4]),
      (3, 6, fl[5]),
      (4, 6, fl[3]),
      # Stem rising from crown (y=7..10) + papery brown scale at base
      (3, 7, fl[5]),
      (4, 7, fl[4]),
      (4, 8, fl[5]),
      (5, 8, fl[2]),
      (4, 9, fl[4]),
      (5, 9, ch[5]),  # papery scale clinging to lower stem
      (4, 10, ch[6]),  # papery brown scale at stem base
      (5, 10, fl[3]),
  ]
  for x, y, c in left_frond:
    put(px, w, h, x, y, c)

  # Fiddlehead 2: Center tall frond (x=5..10, y=1..10), tight spiral facing forward in 3/4 view
  center_frond = [
      # Dark outline (foliage[0])
      (6, 1, fl[0]),
      (7, 1, fl[0]),
      (8, 1, fl[0]),
      (9, 1, fl[0]),
      (5, 2, fl[0]),
      (10, 2, fl[0]),
      (5, 3, fl[0]),
      (10, 3, fl[0]),
      (5, 4, fl[0]),
      (10, 4, fl[0]),
      (6, 5, fl[0]),
      (9, 5, fl[0]),
      (6, 6, fl[0]),
      (9, 6, fl[0]),
      (6, 7, fl[0]),
      (9, 7, fl[0]),
      (6, 8, fl[0]),
      (9, 8, fl[0]),
      (6, 9, fl[0]),
      (9, 9, fl[0]),
      # Top plane of forward-turned spiral head (y=2..5)
      (6, 2, fl[6]),
      (7, 2, gn[5]),
      (8, 2, fl[6]),
      (9, 2, fl[5]),
      (6, 3, fl[6]),
      (7, 3, fl[1]),  # spiral shadow cleft
      (8, 3, gn[5]),  # tightly coiled central tip facing viewer
      (9, 3, fl[4]),
      (6, 4, fl[5]),
      (7, 4, fl[6]),
      (8, 4, fl[4]),
      (9, 4, fl[2]),
      (7, 5, fl[4]),
      (8, 5, fl[3]),
      # Sturdy stem (y=6..10) + papery brown scales at base
      (7, 6, fl[5]),
      (8, 6, fl[3]),
      (7, 7, fl[5]),
      (8, 7, fl[3]),
      (7, 8, fl[4]),
      (8, 8, ch[5]),  # papery scale on stem
      (7, 9, st[4]),  # papery brown scale highlight
      (8, 9, fl[3]),
      (6, 10, ch[4]),
      (7, 10, fl[4]),
      (8, 10, ch[5]),
      (9, 10, ch[2]),
  ]
  for x, y, c in center_frond:
    put(px, w, h, x, y, c)

  # Fiddlehead 3: Right frond (x=10..14, y=3..10), spiral turned forward/left
  right_frond = [
      # Dark outline (foliage[0])
      (11, 3, fl[0]),
      (12, 3, fl[0]),
      (13, 3, fl[0]),
      (10, 4, fl[0]),
      (14, 4, fl[0]),
      (10, 5, fl[0]),
      (14, 5, fl[0]),
      (10, 6, fl[0]),
      (14, 6, fl[0]),
      (13, 7, fl[0]),
      (12, 8, fl[0]),
      (12, 9, fl[0]),
      (12, 10, fl[0]),
      # Top plane & forward spiral curl (y=4..6)
      (11, 4, fl[6]),
      (12, 4, fl[5]),
      (13, 4, fl[4]),
      (11, 5, fl[6]),  # inner tip facing forward
      (12, 5, fl[1]),  # spiral eye
      (13, 5, fl[4]),
      (11, 6, fl[4]),
      (12, 6, fl[5]),
      (13, 6, fl[2]),
      # Right stem (y=7..10) + papery brown scales at base
      (11, 7, fl[5]),
      (12, 7, fl[3]),
      (10, 8, fl[4]),
      (11, 8, fl[3]),
      (10, 9, ch[5]),  # papery scale
      (11, 9, fl[3]),
      (10, 10, fl[2]),
      (11, 10, ch[4]),  # papery scale at base
  ]
  for x, y, c in right_frond:
    put(px, w, h, x, y, c)

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise RuntimeError("Output directory argument required in sys.argv[1]")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-bleeding-heart", (32, 32), make_bleeding_heart()),
      ("fa-fiddlehead-crown", (16, 16), make_fiddlehead_crown()),
  ]

  for sprite_id, expected_size, img in sprites:
    verify_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()