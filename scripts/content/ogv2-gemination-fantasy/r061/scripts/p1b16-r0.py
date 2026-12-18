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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put_px(
    img: Image.Image,
    x: int,
    y: int,
    color: tuple[int, int, int, int],
) -> None:
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), color)


def composite_over(dst: Image.Image, src: Image.Image) -> None:
  w, h = dst.size
  sp = src.load()
  dp = dst.load()
  for y in range(h):
    for x in range(w):
      if sp[x, y][3] == 255:
        dp[x, y] = sp[x, y]


def apply_material_outline(
    img: Image.Image,
    mat_map: dict[tuple[int, int], str],
) -> None:
  w, h = img.size
  px = img.load()
  to_outline: list[tuple[int, int, tuple[int, int, int, int]]] = []
  for (x, y), ramp_name in mat_map.items():
    if px[x, y][3] == 0:
      continue
    on_edge = False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
      if nx < 0 or nx >= w or ny < 0 or ny >= h or px[nx, ny][3] == 0:
        on_edge = True
        break
    if on_edge:
      to_outline.append((x, y, PAL[ramp_name][0]))
  for x, y, col in to_outline:
    px[x, y] = col


def build_single_inkcap(
    size: tuple[int, int],
    cap_spans: list[tuple[int, int, int]],
    crown_spans: list[tuple[int, int, int]],
    ink_cols: dict[int, tuple[int, int]],
    stem_spans: list[tuple[int, int, int]],
    scales: list[tuple[int, int, bool]],
    ink_highlights: list[tuple[int, int]],
) -> Image.Image:
  w, h = size
  mush = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # 1. Draw stem layer first
  stem_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  stem_draw = ImageDraw.Draw(stem_img)
  stem_mat: dict[tuple[int, int], str] = {}
  y_stem_min = min(y for y, _, _ in stem_spans)
  for y, x0, x1 in stem_spans:
    stem_draw.line([(x0, y), (x1, y)], fill=PAL["white"][3])
    span_w = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
      t = (x - x0) / span_w
      if y <= y_stem_min + 2:
        col = PAL["white"][2] if t < 0.45 else PAL["white"][1]
      else:
        if t < 0.35:
          col = PAL["white"][5]
        elif t < 0.65:
          col = PAL["white"][4]
        elif t < 0.85:
          col = PAL["white"][3]
        else:
          col = PAL["white"][2]
      put_px(stem_img, x, y, col)
      stem_mat[(x, y)] = "white"
  apply_material_outline(stem_img, stem_mat)
  composite_over(mush, stem_img)

  # 2. Draw bell cap layer over stem
  cap_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  cap_draw = ImageDraw.Draw(cap_img)
  cap_mat: dict[tuple[int, int], str] = {}

  y_cap_min = min(y for y, _, _ in cap_spans)
  y_cap_max = max(y for y, _, _ in cap_spans)
  cap_h = max(1, y_cap_max - y_cap_min)

  for y, x0, x1 in cap_spans:
    cap_draw.line([(x0, y), (x1, y)], fill=PAL["white"][4])
    span_w = max(1, x1 - x0)
    vy = (y - y_cap_min) / cap_h
    for x in range(x0, x1 + 1):
      t = (x - x0) / span_w
      if t < 0.22:
        col = PAL["white"][5]
      elif t < 0.46:
        col = PAL["white"][6] if vy < 0.72 else PAL["white"][5]
      elif t < 0.68:
        col = PAL["white"][4]
      elif t < 0.84:
        col = PAL["white"][3]
      else:
        col = PAL["white"][2] if vy < 0.65 else PAL["white"][1]
      put_px(cap_img, x, y, col)
      cap_mat[(x, y)] = "white"

  # 3/4 rounded ochre-cream crown disc at apex
  y_cr_max = max(y for y, _, _ in crown_spans)
  for y, x0, x1 in crown_spans:
    span_w = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
      if y == y_cr_max and (x - x0) % 2 == 1:
        continue
      t = (x - x0) / span_w
      if t < 0.35:
        col = PAL["cream"][5]
      elif t < 0.65:
        col = PAL["cream"][4]
      elif t < 0.85:
        col = PAL["cream"][3]
      else:
        col = PAL["cream"][2]
      put_px(cap_img, x, y, col)
      cap_mat[(x, y)] = "cream"

  # Shaggy lifted scale tufts on white bell face
  for sx, sy, warm in scales:
    if (sx, sy) in cap_mat:
      put_px(
          cap_img,
          sx,
          sy,
          PAL["cream"][5] if warm else PAL["white"][6],
      )
    if (sx, sy + 1) in cap_mat:
      put_px(cap_img, sx, sy + 1, PAL["white"][2])

  # Thick black scallops along lower rim
  for x, (yi0, yi1) in ink_cols.items():
    if (x, yi0 - 1) in cap_mat:
      put_px(cap_img, x, yi0 - 1, PAL["white"][1])
    if (x, yi0 - 2) in cap_mat and (yi1 - yi0) >= 4:
      put_px(cap_img, x, yi0 - 2, PAL["white"][2])
    for y in range(yi0, yi1 + 1):
      if y == yi0:
        col = PAL["kuro"][2]
      elif y == yi1:
        col = PAL["kuro"][0]
      else:
        col = PAL["kuro"][1] if (x % 3 != 0) else PAL["ink"][1]
      put_px(cap_img, x, y, col)
      cap_mat[(x, y)] = "kuro"

  for hx, hy in ink_highlights:
    if cap_mat.get((hx, hy)) == "kuro":
      put_px(cap_img, hx, hy, PAL["kuro"][3])

  apply_material_outline(cap_img, cap_mat)
  composite_over(mush, cap_img)
  return mush


def make_shaggy_inkcaps() -> Image.Image:
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # Soft opaque contact shadow cluster underneath all three stems
  shadow_outer = [
      (27, 9, 22),
      (28, 4, 28),
      (29, 3, 29),
      (30, 5, 27),
  ]
  for y, x0, x1 in shadow_outer:
    draw.line([(x0, y), (x1, y)], fill=PAL["stone"][1])
  shadow_inner = [
      (27, 11, 19),
      (28, 5, 27),
      (29, 5, 26),
  ]
  for y, x0, x1 in shadow_inner:
    draw.line([(x0, y), (x1, y)], fill=PAL["stone"][0])

  # 1. Tallest mushroom (back-center, cx = 15, top y = 1)
  tall_cap = [
      (1, 13, 17),
      (2, 12, 18),
      (3, 11, 19),
      (4, 11, 19),
      (5, 10, 20),
      (6, 10, 20),
      (7, 10, 20),
      (8, 10, 20),
      (9, 9, 21),
      (10, 9, 21),
      (11, 9, 21),
      (12, 9, 21),
      (13, 8, 22),
      (14, 8, 22),
      (15, 8, 22),
  ]
  tall_crown = [
      (1, 13, 17),
      (2, 12, 18),
      (3, 12, 18),
      (4, 12, 18),
      (5, 13, 17),
  ]
  tall_ink = {
      8: (13, 16),
      9: (13, 17),
      10: (14, 17),
      11: (15, 16),
      12: (14, 18),
      13: (14, 19),
      14: (15, 18),
      15: (15, 17),
      16: (15, 18),
      17: (14, 19),
      18: (14, 18),
      19: (15, 16),
      20: (14, 17),
      21: (13, 17),
      22: (13, 16),
  }
  tall_stem = [
      (18, 13, 17),
      (19, 13, 17),
      (20, 13, 17),
      (21, 13, 17),
      (22, 13, 17),
      (23, 13, 17),
      (24, 13, 17),
      (25, 12, 18),
      (26, 12, 18),
      (27, 13, 17),
  ]
  tall_scales = [
      (12, 6, True),
      (16, 7, False),
      (11, 9, False),
      (15, 10, False),
      (18, 9, False),
      (13, 12, False),
      (17, 12, False),
  ]
  tall_hl = [(9, 14), (13, 15), (17, 15)]
  composite_over(
      img,
      build_single_inkcap(
          (32, 32),
          tall_cap,
          tall_crown,
          tall_ink,
          tall_stem,
          tall_scales,
          tall_hl,
      ),
  )

  # 2. Medium mushroom (front-left, cx = 7, top y = 7)
  med_cap = [
      (7, 5, 9),
      (8, 4, 10),
      (9, 3, 11),
      (10, 3, 11),
      (11, 3, 11),
      (12, 3, 11),
      (13, 3, 11),
      (14, 3, 11),
      (15, 2, 12),
      (16, 2, 12),
      (17, 2, 12),
      (18, 2, 12),
  ]
  med_crown = [
      (7, 5, 9),
      (8, 4, 10),
      (9, 4, 10),
      (10, 5, 9),
  ]
  med_ink = {
      2: (17, 20),
      3: (17, 21),
      4: (18, 20),
      5: (19, 20),
      6: (18, 22),
      7: (17, 22),
      8: (18, 22),
      9: (19, 20),
      10: (18, 20),
      11: (17, 21),
      12: (17, 20),
  }
  med_stem = [
      (21, 5, 9),
      (22, 5, 9),
      (23, 5, 9),
      (24, 5, 9),
      (25, 5, 9),
      (26, 5, 9),
      (27, 4, 9),
      (28, 5, 8),
  ]
  med_scales = [
      (5, 11, True),
      (8, 12, False),
      (4, 14, False),
      (7, 15, False),
      (9, 15, False),
  ]
  med_hl = [(3, 18), (6, 19), (7, 18)]
  composite_over(
      img,
      build_single_inkcap(
          (32, 32),
          med_cap,
          med_crown,
          med_ink,
          med_stem,
          med_scales,
          med_hl,
      ),
  )

  # 3. Shortest mushroom (front-right, cx = 24, top y = 11)
  short_cap = [
      (11, 22, 26),
      (12, 21, 27),
      (13, 20, 28),
      (14, 20, 28),
      (15, 20, 28),
      (16, 20, 28),
      (17, 19, 29),
      (18, 19, 29),
      (19, 19, 29),
      (20, 19, 29),
  ]
  short_crown = [
      (11, 22, 26),
      (12, 21, 27),
      (13, 21, 27),
      (14, 22, 26),
  ]
  short_ink = {
      19: (19, 22),
      20: (19, 23),
      21: (20, 22),
      22: (21, 22),
      23: (20, 24),
      24: (19, 24),
      25: (20, 24),
      26: (21, 22),
      27: (20, 22),
      28: (19, 23),
      29: (19, 22),
  }
  short_stem = [
      (23, 22, 26),
      (24, 22, 26),
      (25, 22, 26),
      (26, 22, 26),
      (27, 22, 26),
      (28, 22, 27),
      (29, 23, 26),
  ]
  short_scales = [
      (22, 15, True),
      (25, 15, False),
      (21, 17, False),
      (24, 17, False),
      (26, 18, False),
  ]
  short_hl = [(20, 20), (23, 21), (24, 20)]
  composite_over(
      img,
      build_single_inkcap(
          (32, 32),
          short_cap,
          short_crown,
          short_ink,
          short_stem,
          short_scales,
          short_hl,
      ),
  )

  return img


def make_yellow_fallen_leaf_curl() -> Image.Image:
  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # Map tokens to exact palette shades
  tok = {
      "O": PAL["yellow"][0],
      "1": PAL["yellow"][1],
      "2": PAL["yellow"][2],
      "3": PAL["yellow"][3],
      "4": PAL["yellow"][4],
      "5": PAL["yellow"][5],
      "s": PAL["orange"][0],
      "r": PAL["orange"][1],
      "v": PAL["orange"][2],
      "C": PAL["orange"][3],
      "H": PAL["orange"][4],
      "S": PAL["soil"][0],
      "w": PAL["soil"][1],
  }

  # 1. Soft contact shadow in the hollow arch beneath the curled leaf
  draw.rectangle([4, 11, 11, 12], fill=PAL["soil"][0])
  draw.line([(2, 12), (4, 12)], fill=PAL["soil"][0])
  draw.line([(4, 13), (10, 13)], fill=PAL["soil"][1])

  # 2. Five-pointed vaulted ochre maple leaf + curled front edges + raised copper-orange ridge
  rows = [
      ".......OOO......",
      "..OOO.O4C3O.....",
      ".O343O44Cr3O.OO.",
      ".O45444CHr32O32O",
      "..O3443vCr3v332O",
      "...OO44Cr32232O.",
      ".OO3443Cr222OO..",
      "O34543Cr22v332O.",
      "O34433Cr2223321O",
      "O2232Cr21122321O",
      "O112OsCrOOOO211O",
      ".OOOSsCrSSSSO11O",
      "..wSSsCrSSSSOOOO",
      "....wsCsSSww....",
      ".....ssw........",
      "................",
  ]
  px = img.load()
  for y, row in enumerate(rows):
    for x, ch in enumerate(row):
      if ch == ".":
        px[x, y] = (0, 0, 0, 0)
      else:
        px[x, y] = tok[ch]

  return img


def make_sandstone_balanced_disc() -> Image.Image:
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  # 1. Soft ground contact shadow under boulder and slight rightward cantilever hint
  shadow_outer = [
      (27, 4, 20),
      (28, 2, 23),
      (29, 3, 24),
      (30, 6, 19),
  ]
  for y, x0, x1 in shadow_outer:
    draw.line([(x0, y), (x1, y)], fill=PAL["pavement"][1])
  shadow_inner = [
      (27, 6, 18),
      (28, 4, 19),
      (29, 6, 18),
  ]
  for y, x0, x1 in shadow_inner:
    draw.line([(x0, y), (x1, y)], fill=PAL["pavement"][0])

  # 2. Squat dark boulder (anchored left-of-center: x=2..19, y=15..29)
  boulder = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  b_draw = ImageDraw.Draw(boulder)
  b_mat: dict[tuple[int, int], str] = {}
  boulder_spans = [
      (15, 7, 15),
      (16, 5, 17),
      (17, 4, 18),
      (18, 3, 19),
      (19, 3, 19),
      (20, 2, 19),
      (21, 2, 19),
      (22, 2, 19),
      (23, 2, 19),
      (24, 2, 19),
      (25, 2, 19),
      (26, 2, 18),
      (27, 3, 17),
      (28, 5, 16),
      (29, 7, 14),
  ]
  for y, x0, x1 in boulder_spans:
    b_draw.line([(x0, y), (x1, y)], fill=PAL["kuro"][2])
    for x in range(x0, x1 + 1):
      b_mat[(x, y)] = "kuro"
      if y <= 19:
        # 3/4 boulder top plane: lit left shoulder vs cast shadow under disc
        if x <= 8:
          col = PAL["kuro"][5] if (y >= 18 and x <= 6) else PAL["kuro"][4]
        elif x <= 10 and y == 19:
          col = PAL["kuro"][3]
        else:
          col = PAL["kuro"][0] if y <= 18 else PAL["kuro"][1]
      else:
        # Chunky faceted front face of squat dark boulder
        if y >= 27:
          col = PAL["kuro"][1]
        elif x <= 8:
          col = PAL["kuro"][4] if (y <= 22 and x <= 5) else PAL["kuro"][3]
        elif x <= 14:
          col = PAL["kuro"][2]
        else:
          col = PAL["kuro"][1]
      put_px(boulder, x, y, col)

  # Rock fissure and facet catch-lights on squat boulder
  fissure = [(10, 21), (10, 22), (11, 23), (11, 24), (11, 25), (10, 26)]
  for fx, fy in fissure:
    put_px(boulder, fx, fy, PAL["kuro"][0])
  for hx, hy in [(4, 19), (5, 19), (6, 19), (7, 20), (9, 22), (10, 24)]:
    put_px(boulder, hx, hy, PAL["kuro"][4] if hy >= 20 else PAL["kuro"][5])

  apply_material_outline(boulder, b_mat)
  composite_over(img, boulder)

  # 3. Tilted red sandstone disk resting off-center (x=3..29, y=2..18)
  # Left end dips low onto boulder; right end tilts up exposing thick pale underside
  disc = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  d_mat: dict[tuple[int, int], str] = {}
  d_region: dict[tuple[int, int], str] = {}

  theta = math.radians(21.0)
  ca = math.cos(theta)
  sa = math.sin(theta)
  cx, cy = 16.2, 8.7
  a, b = 13.5, 4.5

  def ellipse_uv(px: float, py: float) -> tuple[float, float]:
    dx = px - cx
    dy = py - cy
    u = dx * ca - dy * sa
    v = dx * sa + dy * ca
    return u, v

  def in_top(px: float, py: float) -> bool:
    u, v = ellipse_uv(px, py)
    return (u / a) ** 2 + (v / b) ** 2 <= 1.0

  def in_under(px: float, py: float) -> bool:
    u, v = ellipse_uv(px, py)
    return (u / (a - 0.35)) ** 2 + (v / (b - 0.15)) ** 2 <= 1.0

  pale_depth_map: dict[tuple[int, int], float] = {}

  for y in range(32):
    for x in range(32):
      u, v = ellipse_uv(x, y)
      u_norm = u / a
      if in_top(x, y):
        d_region[(x, y)] = "top"
        d_mat[(x, y)] = "brick"
        continue

      # Check red sandstone upper rim (thickness ~2.2 px below top plane)
      hit_rim = False
      for step in range(1, 7):
        t = 0.38 * step
        if in_top(x - 0.22 * t, y - t):
          hit_rim = True
          break
      if hit_rim:
        d_region[(x, y)] = "rim"
        d_mat[(x, y)] = "brick"
        continue

      # Check thick pale underside exposed at the raised right end
      if u_norm > -0.20:
        ramp = min(1.0, (u_norm + 0.20) / 0.50)
        ramp_smooth = ramp * ramp * (3.0 - 2.0 * ramp)
        tip_taper = (
            1.0
            if u_norm < 0.86
            else max(0.55, 1.0 - (u_norm - 0.86) * 2.2)
        )
        max_pale = 5.2 * ramp_smooth * tip_taper
        if max_pale > 0.45:
          best_t = None
          t = 2.3
          while t <= 2.28 + max_pale + 1e-6:
            if in_under(x - 0.16 * t, y - t):
              best_t = t
              break
            t += 0.35
          if best_t is not None:
            d_region[(x, y)] = "pale"
            d_mat[(x, y)] = "cream"
            pale_depth_map[(x, y)] = (best_t - 2.28) / max(0.5, max_pale)

  # Prune any single-neighbor spike pixel for clean pixel-art curves
  to_prune = [
      (x, y)
      for (x, y) in d_region
      if sum(
          1
          for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
          if (nx, ny) in d_region
      )
      <= 1
  ]
  for pt in to_prune:
    d_region.pop(pt, None)
    d_mat.pop(pt, None)
    pale_depth_map.pop(pt, None)

  # Shade the three regions of the tilted sandstone disc
  for (x, y), reg in d_region.items():
    u, v = ellipse_uv(x, y)
    u_norm = u / a
    v_norm = v / b

    if reg == "top":
      # Front rim bevel highlight separating top plane from front rim
      if d_region.get((x, y + 1)) == "rim":
        col = PAL["brick"][5] if u_norm < 0.35 else PAL["brick"][4]
      else:
        strata = 0.16 * math.sin(v * 2.1 + 0.25 * u)
        score = -0.52 * v_norm - 0.24 * u_norm + strata
        if score > 0.42:
          col = PAL["brick"][6]
        elif score > 0.10:
          col = PAL["brick"][5]
        elif score > -0.24:
          col = PAL["brick"][4]
        else:
          col = PAL["brick"][3]
      put_px(disc, x, y, col)

    elif reg == "rim":
      if u_norm < -0.25:
        col = PAL["brick"][3]
      elif u_norm < 0.45:
        col = PAL["brick"][2]
      else:
        col = PAL["brick"][1]
      put_px(disc, x, y, col)

    elif reg == "pale":
      d = pale_depth_map.get((x, y), 0.5)
      bedding = abs(d - 0.50) < 0.11 and ((x + y) % 4 != 0)
      if d < 0.24 and 0.0 <= u_norm <= 0.48:
        col = PAL["cream"][5]
      elif d < 0.38:
        col = PAL["cream"][4] if u_norm < 0.68 else PAL["cream"][3]
      elif bedding:
        col = PAL["cream"][2]
      elif d < 0.72:
        col = PAL["cream"][3] if u_norm < 0.62 else PAL["cream"][2]
      else:
        col = PAL["cream"][2] if u_norm < 0.30 else PAL["cream"][1]
      put_px(disc, x, y, col)

  # Subtle weathered pit detail on red sandstone top plane
  if d_region.get((14, 8)) == "top" and d_region.get((15, 8)) == "top":
    put_px(disc, 14, 8, PAL["brick"][2])
    put_px(disc, 15, 8, PAL["brick"][6])
  if d_region.get((21, 6)) == "top" and d_region.get((22, 6)) == "top":
    put_px(disc, 21, 6, PAL["brick"][3])
    put_px(disc, 22, 6, PAL["brick"][5])

  apply_material_outline(disc, d_mat)
  composite_over(img, disc)
  return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"Expected RGBA image, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"Expected size {expected_size}, got {img.size}")
  for idx, (r, g, b, a) in enumerate(img.getdata()):
    if a not in (0, 255):
      raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
    if a == 255 and (r, g, b) not in ALLOWED_RGBS:
      raise ValueError(
          f"Color #{r:02x}{g:02x}{b:02x} at index {idx} is not in palette"
      )


def main() -> None:
  random.seed(2026)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python script.py <output_dir>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-shaggy-inkcaps", (32, 32), make_shaggy_inkcaps()),
      ("fa-yellow-fallen-leaf-curl", (16, 16), make_yellow_fallen_leaf_curl()),
      ("fa-sandstone-balanced-disc", (32, 32), make_sandstone_balanced_disc()),
  ]

  for sprite_id, expected_size, sprite_img in sprites:
    validate_sprite(sprite_img, expected_size)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()