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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def put_px(
    img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]
) -> None:
  w, h = img.size
  if 0 <= x < w and 0 <= y < h:
    img.putpixel((x, y), color)


def fill_rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
  draw.rectangle([x0, y0, x1, y1], fill=color)


def blit_ramp_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    ramp: list[tuple[int, int, int, int]],
    shadow_Lookup: (
        dict[tuple[int, int, int, int], tuple[int, int, int, int]] | None
    ) = None,
) -> None:
  for dy, row in enumerate(rows):
    for dx, ch in enumerate(row):
      if ch == ".":
        continue
      px_x, px_y = x0 + dx, y0 + dy
      if ch == "s":
        if shadow_Lookup is not None and 0 <= px_x < img.width and 0 <= px_y < img.height:
          cur = img.getpixel((px_x, px_y))
          if cur in shadow_Lookup:
            img.putpixel((px_x, px_y), shadow_Lookup[cur])
        continue
      idx = int(ch)
      put_px(img, px_x, px_y, ramp[idx])


def build_shadow_map(*ramps: list[tuple[int, int, int, int]]) -> dict[
    tuple[int, int, int, int], tuple[int, int, int, int]
]:
  mapping: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {}
  for r in ramps:
    for i, c in enumerate(r):
      if i == 0:
        mapping[c] = r[0]
      elif i == 1:
        mapping[c] = r[1]
      else:
        mapping[c] = r[max(1, i - 2)]
  return mapping


def draw_braided_ficus_planter() -> Image.Image:
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  conc = PAL["concrete"]
  soil = PAL["soil"]
  cream = PAL["cream"]
  green = PAL["green"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft opaque contact shadow
  fill_rect(draw, 6, 44, 25, 46, pave[0])
  fill_rect(draw, 8, 45, 23, 46, asph[0])
  put_px(img, 5, 45, pave[1])
  put_px(img, 26, 45, pave[1])
  put_px(img, 6, 46, pave[1])
  put_px(img, 25, 46, pave[1])

  # 2. Low square planter in 3/4 view (top plane y=33..38, front face y=39..45)
  # Upper rim & top plane (x=6..25, y=33..39)
  fill_rect(draw, 6, 33, 25, 39, conc[0])
  fill_rect(draw, 7, 34, 23, 34, conc[5])
  put_px(img, 24, 34, conc[4])

  # Left & right top rims around recessed soil bed
  fill_rect(draw, 7, 35, 7, 37, conc[5])
  fill_rect(draw, 8, 35, 8, 37, conc[2])
  fill_rect(draw, 23, 35, 23, 37, conc[4])
  fill_rect(draw, 24, 35, 24, 37, conc[3])

  # Soil bed (x=9..22, y=35..37)
  fill_rect(draw, 9, 35, 22, 37, soil[1])
  fill_rect(draw, 9, 35, 22, 35, soil[0])
  for sx, sy, si in [
      (9, 36, 2),
      (10, 37, 3),
      (12, 37, 2),
      (15, 37, 2),
      (18, 37, 3),
      (21, 36, 2),
      (22, 37, 1),
  ]:
    put_px(img, sx, sy, soil[si])

  # Front top rim highlight & front lip face
  fill_rect(draw, 7, 38, 20, 38, conc[6])
  fill_rect(draw, 21, 38, 24, 38, conc[4])
  fill_rect(draw, 7, 39, 18, 39, conc[4])
  fill_rect(draw, 19, 39, 24, 39, conc[3])
  put_px(img, 24, 39, conc[2])

  # Slightly inset lower planter body (x=7..24, y=40..45)
  fill_rect(draw, 7, 40, 24, 45, conc[0])
  fill_rect(draw, 8, 40, 23, 40, conc[1])
  fill_rect(draw, 8, 41, 17, 44, conc[3])
  fill_rect(draw, 8, 41, 8, 44, conc[4])
  fill_rect(draw, 18, 41, 22, 44, conc[2])
  fill_rect(draw, 23, 41, 23, 44, conc[1])

  # Recessed architectural front panel (x=10..21, y=41..43)
  fill_rect(draw, 10, 41, 21, 41, conc[1])
  fill_rect(draw, 10, 42, 10, 43, conc[1])
  fill_rect(draw, 11, 42, 16, 43, conc[3])
  fill_rect(draw, 17, 42, 20, 43, conc[2])
  fill_rect(draw, 21, 42, 21, 43, conc[4])
  put_px(img, 12, 42, conc[4])

  # 3. Three pale fig trunks braiding into one thick stem (x=9..22, y=20..37)
  braid_rows = [
      "....012110....",
      "....023210....",
      "....045420....",
      "....045420....",
      "...03453210...",
      "...04541320...",
      "..0454144310..",
      "..0331454210..",
      "..0214541320..",
      ".034543144310.",
      ".045413454210.",
      ".034454144310.",
      ".021455314420.",
      ".034145414530.",
      ".0453045304520",
      ".0452004300420",
      ".0320.0310.020",
      "..00...00...0.",
  ]
  blit_ramp_grid(img, 9, 20, braid_rows, cream)

  # Restore front top rim at y=38 so roots sit cleanly inside soil bed
  fill_rect(draw, 7, 38, 20, 38, conc[6])
  fill_rect(draw, 21, 38, 24, 38, conc[4])

  # 4. Single clipped dome of dark leaves (x=3..28, y=2..19)
  dome_rows = [
      "........0000000000........",
      "......00333433322200......",
      "....003344433332222100....",
      "...03344333443322221110...",
      "..0334433233433223221110..",
      ".033332233443322232121110.",
      ".023333333332233222111110.",
      "02334332233222322112111110",
      "02333223332212222112111110",
      "02232223322112221111111110",
      "02222122222122111211111110",
      "01222222122112111111111110",
      "01221221112211112111111110",
      ".012211122111121111111110.",
      "..0112111112111111011110..",
      "...00111111111101111100...",
      ".....0001111111111000.....",
      "........0000000000........",
  ]
  blit_ramp_grid(img, 3, 2, dome_rows, green)

  return img


def draw_pea_shelling_bench() -> Image.Image:
  img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  wood = PAL["wood"]
  green = PAL["green"]
  white = PAL["white"]
  fol = PAL["foliage"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Ground contact shadow under legs & low bench
  fill_rect(draw, 4, 27, 43, 28, pave[1])
  fill_rect(draw, 5, 27, 42, 27, pave[0])
  fill_rect(draw, 4, 27, 12, 29, pave[0])
  fill_rect(draw, 5, 28, 10, 29, asph[0])
  put_px(img, 4, 29, pave[1])
  put_px(img, 12, 29, pave[1])

  fill_rect(draw, 35, 27, 43, 29, pave[0])
  fill_rect(draw, 37, 28, 42, 29, asph[0])
  put_px(img, 35, 29, pave[1])
  put_px(img, 43, 29, pave[1])

  # 2. Protruding underside of inset bowl beneath bench apron
  fill_rect(draw, 30, 22, 37, 23, white[0])
  fill_rect(draw, 31, 22, 36, 22, white[1])
  fill_rect(draw, 31, 23, 36, 23, white[0])
  fill_rect(draw, 32, 23, 35, 23, white[2])
  fill_rect(draw, 32, 24, 35, 24, white[0])

  # 3. Recessed stretcher apron & sturdy 3/4 trestle legs
  fill_rect(draw, 11, 20, 36, 22, wood[0])
  fill_rect(draw, 12, 20, 35, 20, wood[1])
  fill_rect(draw, 12, 21, 35, 21, wood[2])

  # Left leg (front face x=5..9, inner side depth x=10..11)
  fill_rect(draw, 5, 20, 9, 28, wood[0])
  fill_rect(draw, 6, 20, 8, 20, wood[1])
  fill_rect(draw, 6, 21, 6, 27, wood[4])
  fill_rect(draw, 7, 21, 8, 27, wood[3])
  fill_rect(draw, 10, 20, 11, 27, wood[0])
  fill_rect(draw, 10, 21, 10, 26, wood[1])
  put_px(img, 7, 23, wood[4])
  put_px(img, 7, 24, wood[4])

  # Right leg (inner side depth x=36..37, front face x=38..42)
  fill_rect(draw, 36, 20, 37, 27, wood[0])
  fill_rect(draw, 37, 21, 37, 26, wood[1])
  fill_rect(draw, 38, 20, 42, 28, wood[0])
  fill_rect(draw, 39, 20, 41, 20, wood[1])
  fill_rect(draw, 39, 21, 39, 27, wood[3])
  fill_rect(draw, 40, 21, 41, 27, wood[2])

  # 4. Low plank bench top plane (y=8..16) & thick front slab (y=17..19)
  fill_rect(draw, 3, 8, 44, 8, wood[0])
  fill_rect(draw, 2, 9, 45, 18, wood[0])
  fill_rect(draw, 3, 19, 44, 19, wood[0])

  # Back plank (y=9..11)
  fill_rect(draw, 3, 9, 40, 9, wood[5])
  fill_rect(draw, 41, 9, 44, 9, wood[4])
  fill_rect(draw, 3, 10, 44, 11, wood[4])
  for gx0, gx1, gy, gi in [
      (19, 25, 10, 5),
      (22, 27, 11, 3),
      (40, 43, 11, 3),
  ]:
    fill_rect(draw, gx0, gy, gx1, gy, wood[gi])
  put_px(img, 43, 10, wood[1])

  # Horizontal plank seam (y=12)
  fill_rect(draw, 3, 12, 44, 12, wood[2])
  for sx in range(6, 43, 7):
    put_px(img, sx, 12, wood[1])

  # Front plank (y=13..16)
  fill_rect(draw, 3, 13, 39, 13, wood[5])
  fill_rect(draw, 40, 13, 44, 13, wood[4])
  fill_rect(draw, 3, 14, 44, 15, wood[4])
  for gx0, gx1, gy, gi in [
      (21, 26, 14, 5),
      (20, 25, 15, 3),
      (41, 44, 15, 3),
  ]:
    fill_rect(draw, gx0, gy, gx1, gy, wood[gi])
  put_px(img, 43, 14, wood[1])
  fill_rect(draw, 3, 16, 37, 16, wood[6])
  fill_rect(draw, 38, 16, 44, 16, wood[5])

  # Plank slab front face (y=17..18)
  fill_rect(draw, 3, 17, 34, 17, wood[4])
  fill_rect(draw, 35, 17, 44, 17, wood[3])
  fill_rect(draw, 3, 18, 28, 18, wood[3])
  fill_rect(draw, 29, 18, 44, 18, wood[2])
  # Subtle end-plank join notch on front edge
  put_px(img, 24, 17, wood[2])
  put_px(img, 24, 18, wood[1])

  # 5. Scalloped green seat on left half of bench (x=4..20, y=7..19)
  shadow_map = build_shadow_map(wood, white)
  seat_rows = [
      ".000.000.000.000.",
      "04540454044304320",
      "05444444444333320",
      "04443344333333220",
      ".043333333333220.",
      "04433133333133220",
      "04433343333343220",
      "04333333333332210",
      ".044434443443330.",
      "04554354434433320",
      "03320332032202210",
      "02210221022102110",
      "0000s000s000s000s",
  ]
  blit_ramp_grid(img, 4, 7, seat_rows, green, shadow_map)
  for sy in range(9, 19):
    cur = img.getpixel((21, sy))
    if cur in shadow_map:
      put_px(img, 21, sy, shadow_map[cur])

  # 6. Round inset bowl on right half of bench (x=25..42, y=7..17)
  cx, cy = 33.5, 12.0
  rx_out, ry_out = 8.6, 5.2
  rx_in, ry_in = 6.3, 3.5

  # Soft rim contact shadow on wood plank
  for y in range(8, 19):
    for x in range(25, 44):
      d_sh = ((x - (cx + 0.7)) / rx_out) ** 2 + ((y - (cy + 0.6)) / ry_out) ** 2
      d_ou = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
      if d_sh <= 1.0 and d_ou > 1.0:
        cur = img.getpixel((x, y))
        if cur in shadow_map:
          put_px(img, x, y, shadow_map[cur])

  bowl_mask: set[tuple[int, int]] = set()
  inner_mask: set[tuple[int, int]] = set()
  for y in range(6, 19):
    for x in range(24, 44):
      if ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2 <= 1.0:
        bowl_mask.add((x, y))
      if ((x - cx) / rx_in) ** 2 + ((y - (cy + 0.2)) / ry_in) ** 2 <= 1.0:
        inner_mask.add((x, y))

  for x, y in bowl_mask:
    is_outer_edge = any(
        (x + dx, y + dy) not in bowl_mask
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
    )
    if is_outer_edge:
      put_px(img, x, y, white[0])
    elif (x, y) not in inner_mask:
      # Raised ceramic lip shaded from top-left
      light = (cx - x) * 0.6 + (cy - y) * 1.1
      if light > 3.5:
        put_px(img, x, y, white[6])
      elif light > -1.0:
        put_px(img, x, y, white[5])
      elif light > -4.5:
        put_px(img, x, y, white[4])
      else:
        put_px(img, x, y, white[3])
    else:
      # Concave recessed bowl interior (shaded upper-left wall, lit lower-right floor)
      is_inner_edge = any(
          (x + dx, y + dy) not in inner_mask
          for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
      )
      depth_light = (x - cx) * 0.55 + (y - cy) * 1.25
      if is_inner_edge and y <= 11:
        put_px(img, x, y, white[1])
      elif depth_light < -2.2:
        put_px(img, x, y, white[1])
      elif depth_light < 0.0:
        put_px(img, x, y, white[2])
      elif depth_light < 2.2:
        put_px(img, x, y, white[3])
      else:
        put_px(img, x, y, white[4])

  # Small shelled green peas already inside the bowl bottom
  for px_pea, py_pea in [(30, 12), (33, 11), (35, 12), (32, 13)]:
    put_px(img, px_pea, py_pea, fol[6])
    put_px(img, px_pea + 1, py_pea, fol[4])
    put_px(img, px_pea, py_pea + 1, fol[4])
    put_px(img, px_pea + 1, py_pea + 1, fol[2])

  # 7. Two broad split pea pods resting across the bowl's lip (x=22..45, y=5..18)
  pod_rows = [
      "..0000..................",
      "0044444000..............",
      ".031651444000...........",
      "..0355165144300.........",
      "..s0331551651300........",
      "...s00332155220.........",
      ".....s00000000s.........",
      ".........ssss..0000000..",
      "...........000044444430.",
      ".........003416516516530",
      ".........032115515515520",
      "..........0033333333220.",
      "...........s0000000000s.",
      "............ssssssssss..",
  ]
  blit_ramp_grid(img, 22, 5, pod_rows, fol, shadow_map)

  return img


def draw_heart_topiary() -> Image.Image:
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  draw = ImageDraw.Draw(img)

  brick = PAL["brick"]
  soil = PAL["soil"]
  wood = PAL["wood"]
  fol = PAL["foliage"]
  pave = PAL["pavement"]
  asph = PAL["asphalt"]

  # 1. Soft opaque contact shadow
  fill_rect(draw, 9, 29, 22, 31, pave[0])
  fill_rect(draw, 10, 30, 21, 31, asph[0])
  put_px(img, 8, 30, pave[1])
  put_px(img, 23, 30, pave[1])
  put_px(img, 9, 31, pave[1])
  put_px(img, 22, 31, pave[1])

  # 2. Square clay pot in 3/4 view (top plane y=20..24, front collar & tapered body y=25..30)
  fill_rect(draw, 9, 20, 22, 26, brick[0])
  fill_rect(draw, 10, 21, 20, 21, brick[5])
  put_px(img, 21, 21, brick[4])

  # Left & right clay rims around soil
  fill_rect(draw, 10, 22, 10, 23, brick[5])
  fill_rect(draw, 21, 22, 21, 23, brick[3])

  # Potting soil bed (x=11..20, y=22..23)
  fill_rect(draw, 11, 22, 20, 23, soil[1])
  fill_rect(draw, 11, 22, 20, 22, soil[0])
  for sx, sy, si in [(11, 23, 2), (13, 23, 3), (18, 23, 2), (19, 22, 2), (20, 23, 1)]:
    put_px(img, sx, sy, soil[si])

  # Front top rim & thick terracotta pot collar
  fill_rect(draw, 10, 24, 18, 24, brick[6])
  fill_rect(draw, 19, 24, 21, 24, brick[4])
  fill_rect(draw, 10, 25, 16, 25, brick[5])
  fill_rect(draw, 17, 25, 20, 25, brick[4])
  put_px(img, 21, 25, brick[2])
  fill_rect(draw, 10, 26, 15, 26, brick[3])
  fill_rect(draw, 16, 26, 20, 26, brick[2])
  put_px(img, 21, 26, brick[1])

  # Lower square clay pot body (x=10..21, y=27..30)
  fill_rect(draw, 10, 27, 21, 30, brick[0])
  fill_rect(draw, 11, 27, 20, 27, brick[1])
  fill_rect(draw, 11, 28, 14, 29, brick[4])
  fill_rect(draw, 15, 28, 18, 28, brick[3])
  fill_rect(draw, 19, 28, 20, 28, brick[2])
  fill_rect(draw, 14, 29, 17, 29, brick[3])
  fill_rect(draw, 18, 29, 20, 29, brick[1])
  put_px(img, 11, 28, brick[5])

  # 3. Single short woody trunk emerging from center of soil bed (x=14..17, y=18..22)
  trunk_rows = [
      "0210",
      "0420",
      "0530",
      "0430",
      "0320",
  ]
  blit_ramp_grid(img, 14, 18, trunk_rows, wood)
  fill_rect(draw, 14, 23, 17, 23, soil[0])

  # 4. Clipped 3/4 green heart with deep upper notch & top bevel plane (x=3..28, y=1..17)
  heart_rows = [
      "....00000........00000....",
      "..00455430......04544300..",
      ".0456655420....0455544320.",
      "045665544210..045544433210",
      "056554554210..055443432210",
      "05544566532100355444433210",
      "04455665432112455543332210",
      "03444554332112344433232110",
      ".034434433221234333222110.",
      ".033443343322333323221110.",
      "..0034333333332222211100..",
      "....003343333323221100....",
      "......00333332221100......",
      "........0033322100........",
      ".........03322210.........",
      "..........003200..........",
      "............00............",
  ]
  blit_ramp_grid(img, 3, 1, heart_rows, fol)

  return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
  w, h = img.size
  pixels = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
        )


def main() -> None:
  if len(sys.argv) < 2:
    raise ValueError("Expected output directory path in sys.argv[1]")
  random.seed(16034)
  _ = math.pi

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = [
      ("fa-braided-ficus-planter", (32, 48), draw_braided_ficus_planter()),
      ("fa-pea-shelling-bench", (48, 32), draw_pea_shelling_bench()),
      ("fa-heart-topiary", (32, 32), draw_heart_topiary()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()