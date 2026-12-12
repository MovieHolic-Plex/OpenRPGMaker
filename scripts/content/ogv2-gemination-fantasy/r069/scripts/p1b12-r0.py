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
    "straw": [
        "#3c3020",
        "#5f5230",
        "#857644",
        "#aa9c5c",
        "#cabe7c",
        "#e4dca4",
    ],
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def put_px(
    img: Image.Image,
    x: int,
    y: int,
    color: tuple[int, int, int, int] | None,
) -> None:
  if 0 <= x < img.width and 0 <= y < img.height:
    if color is None:
      img.putpixel((x, y), (0, 0, 0, 0))
    else:
      img.putpixel((x, y), color)


def hline(
    img: Image.Image,
    x0: int,
    x1: int,
    y: int,
    color: tuple[int, int, int, int] | None,
) -> None:
  if x0 > x1:
    x0, x1 = x1, x0
  for x in range(x0, x1 + 1):
    put_px(img, x, y, color)


def vline(
    img: Image.Image,
    x: int,
    y0: int,
    y1: int,
    color: tuple[int, int, int, int] | None,
) -> None:
  if y0 > y1:
    y0, y1 = y1, y0
  for y in range(y0, y1 + 1):
    put_px(img, x, y, color)


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int] | None,
) -> None:
  if x0 > x1:
    x0, x1 = x1, x0
  if y0 > y1:
    y0, y1 = y1, y0
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      put_px(img, x, y, color)


def draw_line(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int] | None,
) -> None:
  dx = abs(x1 - x0)
  sx = 1 if x0 < x1 else -1
  dy = -abs(y1 - y0)
  sy = 1 if y0 < y1 else -1
  err = dx + dy
  x, y = x0, y0
  while True:
    put_px(img, x, y, color)
    if x == x1 and y == y1:
      break
    e2 = 2 * err
    if e2 >= dy:
      err += dy
      x += sx
    if e2 <= dx:
      err += dx
      y += sy


def outline_inside(
    layer: Image.Image, outline_color: tuple[int, int, int, int]
) -> None:
  w, h = layer.size
  to_outline = []
  for y in range(h):
    for x in range(w):
      if layer.getpixel((x, y))[3] == 255:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
          if not (0 <= nx < w and 0 <= ny < h) or (
              layer.getpixel((nx, ny))[3] == 0
          ):
            to_outline.append((x, y))
            break
  for x, y in to_outline:
    layer.putpixel((x, y), outline_color)


def outline_outside(
    layer: Image.Image, outline_color: tuple[int, int, int, int]
) -> None:
  w, h = layer.size
  to_add = []
  for y in range(h):
    for x in range(w):
      if layer.getpixel((x, y))[3] == 0:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
          if 0 <= nx < w and 0 <= ny < h and layer.getpixel((nx, ny))[3] == 255:
            to_add.append((x, y))
            break
  for x, y in to_add:
    layer.putpixel((x, y), outline_color)


def composite(dst: Image.Image, src: Image.Image) -> None:
  w, h = dst.size
  for y in range(h):
    for x in range(w):
      px = src.getpixel((x, y))
      if px[3] == 255:
        dst.putpixel((x, y), px)


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: size must be {expected_size}, got {img.size}"
    )
  w, h = img.size
  for y in range(h):
    for x in range(w):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(
            f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
        )
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in"
            " palette"
        )


def make_snowbound_park_bicycle() -> Image.Image:
  """32x48: Red unicycle leaning in a snowbank, black saddle above large wheel, lower rim buried in snow."""
  w, h = 32, 48
  canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  pave = PAL["pavement"]
  white = PAL["white"]
  cwhite = PAL["coolwhite"]
  kuro = PAL["kuro"]
  steel = PAL["steel"]
  red = PAL["red"]

  # 1. Contact shadow beneath the snowbank
  hline(canvas, 4, 27, 45, pave[0])
  put_px(canvas, 3, 45, pave[1])
  put_px(canvas, 28, 45, pave[1])
  hline(canvas, 7, 24, 46, pave[1])

  # 2. Snowbank (3/4 top-down mound with broad lit top plane + shaded front bank)
  snow_back = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  for x in range(2, 30):
    dx_top = (x - 12.0) / 17.5
    top_y = int(round(28.3 + 5.5 * (dx_top * dx_top)))
    dx_bot = (x - 15.5) / 14.5
    bot_y = int(round(44.3 - 4.8 * (dx_bot ** 4)))
    ridge_y = int(round(38.2 - 2.4 * ((x - 15.0) / 15.0) ** 2))

    for y in range(top_y, bot_y + 1):
      if y <= ridge_y:
        # Broad 3/4 top snow surface lit from top-left
        if x <= 14 and y <= ridge_y - 2:
          col = white[6]
        elif x <= 20 and y <= ridge_y - 1:
          col = white[5]
        elif x <= 24:
          col = white[4]
        else:
          col = cwhite[4]
        # Subtle drift contour
        if y == top_y + 1 and x < 18:
          col = white[6]
      else:
        # Front vertical face of snowbank
        depth = y - ridge_y
        if depth == 1:
          col = cwhite[3] if x < 21 else cwhite[2]
        elif depth <= 3 and x < 19:
          col = cwhite[2]
        else:
          col = cwhite[1]
      put_px(snow_back, x, y, col)

  outline_inside(snow_back, cwhite[0])
  # Soften internal top-left snow highlight right inside the outline
  for x in range(5, 17):
    for y in range(29, 35):
      if (
          snow_back.getpixel((x, y))[3] == 255
          and snow_back.getpixel((x, y)) != cwhite[0]
      ):
        if x + y < 46:
          put_px(snow_back, x, y, white[6])
  composite(canvas, snow_back)

  # 3. Rear pedal & rear red fork blade (behind wheel)
  rear_pedal = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  draw_line(rear_pedal, 16, 27, 21, 25, steel[2])
  rect(rear_pedal, 21, 23, 25, 25, kuro[2])
  hline(rear_pedal, 22, 24, 23, kuro[4])
  outline_inside(rear_pedal, kuro[0])
  put_px(rear_pedal, 22, 24, kuro[3])
  put_px(rear_pedal, 23, 24, kuro[2])
  composite(canvas, rear_pedal)

  rear_fork = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  for y in range(15, 27):
    fx = int(round(17.5 - (y - 15) * 0.12))
    put_px(rear_fork, fx, y, red[0])
    put_px(rear_fork, fx + 1, y, red[2] if y < 21 else red[1])
    put_px(rear_fork, fx + 2, y, red[0])
  composite(canvas, rear_fork)

  # 4. Large unicycle wheel (3/4 view with tire tread depth, steel rim & spokes)
  cx, cy = 15.0, 27.5
  # Spokes inside open wheel (above buried rim)
  spoke_angles = [20, 62, 112, 155, 202, 248, 295, 338]
  for ang in spoke_angles:
    rad = math.radians(ang)
    ex = int(round(cx + 5.3 * math.cos(rad)))
    ey = int(round(cy + 6.7 * math.sin(rad)))
    col = steel[4] if ey < cy else steel[3]
    # Clip spokes to y <= 34 so lower rim stays cleanly buried
    dx = abs(ex - int(cx))
    sx = 1 if int(cx) < ex else -1
    dy = -abs(ey - int(cy))
    sy = 1 if int(cy) < ey else -1
    err = dx + dy
    px_x, px_y = int(cx), int(cy)
    while True:
      if px_y <= 34:
        put_px(canvas, px_x, px_y, col)
      if px_x == ex and px_y == ey:
        break
      e2 = 2 * err
      if e2 >= dy:
        err += dy
        px_x += sx
      if e2 <= dx:
        err += dx
        px_y += sy

  wheel = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  # 3/4 cylindrical tire tread thickness shifted (-1.8, -0.7)
  tcx, tcy = cx - 1.8, cy - 0.7
  for y in range(15, 37):
    for x in range(4, 25):
      d_tread = ((x - tcx) / 8.3) ** 2 + ((y - tcy) / 10.3) ** 2
      d_tread_in = ((x - tcx) / 6.1) ** 2 + ((y - tcy) / 7.7) ** 2
      if d_tread <= 1.0 and d_tread_in >= 0.95:
        if d_tread >= 0.82:
          put_px(wheel, x, y, kuro[0])
        else:
          # Lit top-left rubber tread plane with subtle tread ribs
          if x + y < 38:
            col = kuro[4] if (x + y) % 3 != 0 else kuro[3]
          elif y < 29:
            col = kuro[3] if y % 2 == 0 else kuro[2]
          else:
            col = kuro[1]
          put_px(wheel, x, y, col)

  # Front steel rim & front tire sidewall ring
  for y in range(16, 37):
    for x in range(5, 25):
      d_out = ((x - cx) / 8.2) ** 2 + ((y - cy) / 10.2) ** 2
      d_mid = ((x - cx) / 6.3) ** 2 + ((y - cy) / 7.9) ** 2
      d_rim_in = ((x - cx) / 5.0) ** 2 + ((y - cy) / 6.3) ** 2

      if d_out <= 1.0 and d_mid > 1.0:
        # Front rubber sidewall
        if d_out >= 0.83 or d_mid <= 1.18:
          col = kuro[0]
        elif (x - cx) + (y - cy) < -3.0:
          col = kuro[3]
        elif (x - cx) + (y - cy) < 4.0:
          col = kuro[2]
        else:
          col = kuro[1]
        put_px(wheel, x, y, col)
      elif d_mid <= 1.0 and d_rim_in >= 1.0:
        # Metallic wheel rim
        if d_rim_in <= 1.18:
          col = steel[1]
        elif (x - cx) + (y - cy) < -2.0 or (x > cx + 2 and y > cy):
          col = steel[6] if y < cy - 3 else steel[5]
        else:
          col = steel[3]
        put_px(wheel, x, y, col)

  composite(canvas, wheel)

  # 5. Foreground snowbank overlap burying the lower rim (y >= 33) + cast shadow
  # Cast shadow of wheel/unicycle onto right snowbank top plane
  for y in range(32, 38):
    for x in range(19, 27):
      if y - 32 <= (x - 18) // 2 + 2:
        cur = canvas.getpixel((x, y))
        if cur in (white[6], white[5], white[4], cwhite[4]):
          put_px(canvas, x, y, cwhite[2] if y <= 34 else cwhite[3])

  # Furrow crease & heaped snow crest burying the lower tire rim
  for x in range(6, 24):
    furrow_y = 32 if x in (7, 8, 9, 20, 21) else 33
    put_px(canvas, x, furrow_y, cwhite[1] if x >= 14 else cwhite[2])
    put_px(canvas, x, furrow_y + 1, white[6] if x < 16 else white[5])
    put_px(canvas, x, furrow_y + 2, white[6] if x < 15 else white[4])
    put_px(canvas, x, furrow_y + 3, white[5] if x < 17 else cwhite[4])
    for sy in range(furrow_y + 4, 39):
      if sy <= 37:
        put_px(canvas, x, sy, white[5] if x < 14 else cwhite[3])
      else:
        put_px(canvas, x, sy, cwhite[3] if x < 17 else cwhite[2])

  # Extra snowy clump clinging to left buried tire edge
  put_px(canvas, 6, 32, cwhite[0])
  put_px(canvas, 7, 31, cwhite[2])
  put_px(canvas, 8, 32, white[6])
  put_px(canvas, 21, 32, white[5])
  put_px(canvas, 22, 32, cwhite[2])

  # 6. Hub, front crank & front black pedal
  rect(canvas, 14, 27, 16, 29, steel[1])
  put_px(canvas, 14, 27, steel[6])
  put_px(canvas, 15, 27, steel[5])
  put_px(canvas, 14, 28, steel[4])
  put_px(canvas, 15, 28, steel[3])

  # Crank arm sloping down-left to front pedal
  draw_line(canvas, 14, 28, 11, 31, steel[5])
  draw_line(canvas, 14, 29, 11, 32, steel[1])
  # 3/4 black pedal block
  rect(canvas, 8, 30, 12, 33, kuro[0])
  hline(canvas, 9, 11, 31, kuro[4])
  put_px(canvas, 9, 31, kuro[5])
  hline(canvas, 9, 11, 32, kuro[1])

  # 7. Red unicycle frame & front fork blade leaning right toward saddle
  frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  # Front-left fork blade curving over tire tread down to hub
  fork_pts = [
      (17, 15),
      (16, 15),
      (15, 16),
      (14, 17),
      (13, 18),
      (13, 19),
      (13, 20),
      (13, 21),
      (13, 22),
      (13, 23),
      (14, 24),
      (14, 25),
      (14, 26),
      (14, 27),
  ]
  for fx, fy in fork_pts:
    put_px(frame, fx, fy, red[4] if fy < 21 else red[3])
    put_px(frame, fx + 1, fy, red[3] if fy < 20 else red[2])
  # Fork crown & upper frame tube leaning right (x=17..19, y=11..16)
  rect(frame, 15, 14, 19, 16, red[3])
  hline(frame, 15, 18, 14, red[5])
  rect(frame, 17, 11, 19, 14, red[3])
  vline(frame, 17, 11, 14, red[4])
  vline(frame, 19, 12, 16, red[1])
  outline_outside(frame, red[0])
  # Re-brighten core pixels so red reads rich and vivid
  for fx, fy in fork_pts:
    put_px(frame, fx, fy, red[5] if fy < 18 else red[4])
    put_px(frame, fx + 1, fy, red[3] if fy < 22 else red[2])
  hline(frame, 16, 18, 14, red[5])
  put_px(frame, 17, 15, red[4])
  put_px(frame, 18, 15, red[3])
  put_px(frame, 17, 12, red[4])
  put_px(frame, 18, 12, red[3])
  put_px(frame, 17, 13, red[4])
  put_px(frame, 18, 13, red[2])
  composite(canvas, frame)

  # Silver seatpost clamp & upper post under saddle
  hline(canvas, 16, 20, 11, steel[0])
  hline(canvas, 16, 20, 10, steel[1])
  put_px(canvas, 17, 10, steel[6])
  put_px(canvas, 18, 10, steel[4])
  put_px(canvas, 19, 10, steel[2])
  # Upper post into saddle
  put_px(canvas, 17, 9, steel[1])
  put_px(canvas, 18, 9, steel[5])
  put_px(canvas, 19, 9, steel[2])
  put_px(canvas, 20, 9, steel[0])

  # 8. Black curved unicycle saddle in 3/4 top-down view (y=2..9, x=11..26)
  saddle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  # Column-by-column curved banana saddle: top plane + front side thickness
  saddle_cols = {
      11: (4, 6, 7),
      12: (3, 6, 8),
      13: (3, 6, 8),
      14: (3, 6, 8),
      15: (4, 7, 8),
      16: (4, 7, 9),
      17: (4, 7, 9),
      18: (4, 7, 9),
      19: (4, 7, 9),
      20: (3, 6, 8),
      21: (3, 6, 8),
      22: (2, 5, 8),
      23: (2, 5, 7),
      24: (2, 5, 7),
      25: (3, 5, 7),
      26: (3, 5, 6),
  }
  for sx, (ty0, ty_top_end, ty1) in saddle_cols.items():
    for sy in range(ty0, ty1 + 1):
      if sy <= ty_top_end:
        # Visible 3/4 top plane of black leather saddle
        if sy == ty0 + 1 and sx in (12, 13, 14, 21, 22, 23):
          col = kuro[5]
        elif sx < 20 and sy <= ty_top_end - 1:
          col = kuro[4]
        else:
          col = kuro[3]
      else:
        # Shaded front skirt & front/rear plastic bumpers
        col = kuro[2] if sx < 17 else kuro[1]
      put_px(saddle, sx, sy, col)

  outline_inside(saddle, kuro[0])
  # Restore crisp leather sheen highlights inside outline
  put_px(saddle, 13, 4, kuro[5])
  put_px(saddle, 14, 4, kuro[5])
  put_px(saddle, 15, 5, kuro[4])
  put_px(saddle, 16, 5, kuro[4])
  put_px(saddle, 17, 5, kuro[4])
  put_px(saddle, 18, 5, kuro[4])
  put_px(saddle, 22, 3, kuro[5])
  put_px(saddle, 23, 3, kuro[5])
  put_px(saddle, 24, 4, kuro[4])
  # Bumper guard seam accents
  put_px(saddle, 12, 6, kuro[2])
  put_px(saddle, 13, 7, kuro[2])
  put_px(saddle, 24, 6, kuro[1])
  composite(canvas, saddle)

  return canvas


def make_ice_ribbon_harp() -> Image.Image:
  """32x48: Broad pale blue ice ribbon curled into a triangular harp on a flat frozen foot, 4 dark strings."""
  w, h = 32, 48
  canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  glass = PAL["glass"]
  cwhite = PAL["coolwhite"]
  tile = PAL["tile"]
  ink = PAL["ink"]

  # 1. Contact shadow under flat frozen foot
  hline(canvas, 5, 26, 44, tile[0])
  put_px(canvas, 4, 44, tile[1])
  put_px(canvas, 27, 44, tile[1])
  hline(canvas, 8, 23, 45, tile[1])

  # 2. Flat frozen foot (3/4 top-down ice pedestal slab, y=35..43, x=3..28)
  foot = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  for y in range(35, 44):
    for x in range(3, 29):
      # Rounded slab footprint
      if y <= 40:
        d = ((x - 15.5) / 12.6) ** 2 + ((y - 38.0) / 3.4) ** 2
        if d <= 1.0:
          if x + (y - 35) * 2 < 17:
            col = glass[6]
          elif x < 22:
            col = glass[5]
          else:
            col = glass[4]
          put_px(foot, x, y, col)
      else:
        # Extruded vertical front face of the flat frozen foot
        d_top = ((x - 15.5) / 12.6) ** 2
        if d_top <= 0.96:
          max_y = 43 if 7 <= x <= 24 else 42
          if y <= max_y:
            if y == 41 and x < 20:
              col = glass[4]
            elif x < 16:
              col = glass[3]
            else:
              col = glass[2]
            put_px(foot, x, y, col)

  outline_inside(foot, glass[0])
  # Refractive front rim highlight separating top plane (y=36..39) from front cliff (y=41..42)
  for x in range(6, 26):
    if foot.getpixel((x, 40))[3] == 255 and foot.getpixel((x, 40)) != glass[0]:
      put_px(foot, x, 40, cwhite[5] if x < 15 else glass[6])
  # Crystalline frost facets on flat top plane
  hline(foot, 7, 11, 37, cwhite[5])
  hline(foot, 9, 14, 38, cwhite[4])
  put_px(foot, 21, 38, glass[6])
  put_px(foot, 22, 38, glass[6])
  composite(canvas, foot)

  # 3. Four dark strings crossing the open triangular center (x = 11, 14, 17, 20)
  # Open window will span x=10..22 between the three broad ice ribbon limbs
  string_specs = [
      (11, 10, 33),
      (14, 10, 29),
      (17, 11, 25),
      (20, 12, 20),
  ]
  for sx, sy0, sy1 in string_specs:
    for sy in range(sy0, sy1 + 1):
      # Subtle top-left sheen on dark strings, crisp binary alpha
      if sy <= sy0 + 3:
        col = ink[2]
      elif sy <= (sy0 + sy1) // 2:
        col = ink[1]
      else:
        col = ink[0]
      put_px(canvas, sx, sy, col)

  # 4. Broad ribbon of pale blue ice curling into a triangular harp
  ribbon = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # (A) Top harmonic neck ribbon (x=8..26): broad 4px top plane + 2-3px front thickness
  for x in range(8, 27):
    # Gentle S-curve harmonic arch
    arch = int(round(3.2 + 4.8 * ((x - 8) / 18.0) + 0.8 * math.sin((x - 8) * 0.3)))
    top_h = 4 if x < 23 else 3
    front_h = 2
    for dy in range(top_h + front_h):
      y = arch + dy
      if dy < top_h:
        # Broad 3/4 upper ribbon face
        if dy == 1 and x < 20:
          col = cwhite[5]
        elif dy <= 2:
          col = glass[6]
        else:
          col = glass[5]
      else:
        # Shaded front vertical thickness of the ribbon
        col = glass[3] if x < 18 else glass[2]
      put_px(ribbon, x, y, col)

  # (B) Left vertical pillar ribbon (y=7..37, x=3..9): broad 3/4 left/top face + inner thickness
  for y in range(7, 38):
    curve_x = 3 if 11 <= y <= 32 else 4
    right_x = 9 if y < 34 else 10
    for x in range(curve_x, right_x + 1):
      if x <= curve_x + 1:
        col = glass[6] if y < 26 else glass[5]
      elif x <= right_x - 2:
        col = glass[5] if y < 30 else glass[4]
      else:
        # Inner right thickness face of left pillar
        col = glass[3] if y < 22 else glass[2]
      put_px(ribbon, x, y, col)

  # (C) Lower-right diagonal ribbon sweeping from right apex (x=27, y=10) down to foot (x=10, y=36)
  for x in range(9, 29):
    # Inner upper-left boundary leaves open triangular center around strings x=11,14,17,20
    if x <= 23:
      y_inner = int(round(35.0 - 1.52 * (x - 10)))
    else:
      y_inner = int(round(15.2 - 1.0 * (x - 23)))
    # Ribbon width ~6-7px: 4px upward-facing ribbon top bevel + 2-3px shaded front/lower edge
    band_h = 6 if 11 <= x <= 25 else 5
    for dy in range(band_h + 1):
      y = y_inner + dy
      if y > 37:
        continue
      if dy <= 3:
        # Broad upward-facing plane of the diagonal ribbon
        if dy == 1 and 12 <= x <= 24:
          col = cwhite[5] if x < 20 else glass[6]
        elif dy <= 2:
          col = glass[6]
        else:
          col = glass[5]
      else:
        # Shaded front/bottom edge of the ribbon
        col = glass[3] if x < 19 else glass[2]
      put_px(ribbon, x, y, col)

  # Right apex smooth rounded ribbon fold (x=24..29, y=9..17)
  for y in range(9, 18):
    for x in range(23, 29):
      d_turn = ((x - 25.0) / 3.6) ** 2 + ((y - 13.0) / 4.2) ** 2
      if d_turn <= 1.0:
        if y <= 13 and x <= 27:
          col = glass[6] if y <= 11 else glass[5]
        elif y <= 15:
          col = glass[4]
        else:
          col = glass[2]
        put_px(ribbon, x, y, col)

  # (D) Top-left broad ribbon scroll curl (x=2..11, y=2..10)
  for y in range(2, 11):
    for x in range(2, 12):
      d_scroll = ((x - 6.5) / 4.8) ** 2 + ((y - 6.0) / 4.3) ** 2
      if d_scroll <= 1.0:
        if y <= 5:
          col = cwhite[5] if (y == 3 and 4 <= x <= 8) else glass[6]
        elif x <= 5:
          col = glass[5]
        else:
          col = glass[4]
        put_px(ribbon, x, y, col)

  # Base ribbon tail curling gracefully onto the flat frozen foot (x=9..21, y=34..38)
  for y in range(34, 39):
    for x in range(8, 22):
      if (y == 34 and 8 <= x <= 14) or (
          y == 35 and 7 <= x <= 18
      ) or (y == 36 and 6 <= x <= 20) or (
          y == 37 and 7 <= x <= 21
      ) or (y == 38 and 12 <= x <= 20):
        if y <= 36:
          col = glass[6] if x < 16 else glass[5]
        else:
          col = glass[3] if x < 16 else glass[2]
        put_px(ribbon, x, y, col)

  # Carve clean open triangular center window so strings have full breathing room
  for x in range(10, 23):
    win_top = 10 if x <= 15 else (11 if x <= 18 else 12)
    win_bot = int(round(34.2 - 1.52 * (x - 10)))
    for y in range(win_top, win_bot + 1):
      put_px(ribbon, x, y, None)

  # Outline entire continuous ice ribbon with darkest ice shade glass[0]
  outline_inside(ribbon, glass[0])

  # Internal spiral curl definition at top-left scroll (shows broad coiled ribbon band!)
  put_px(ribbon, 6, 5, glass[1])
  put_px(ribbon, 7, 5, glass[1])
  put_px(ribbon, 8, 6, glass[1])
  put_px(ribbon, 8, 7, glass[2])
  put_px(ribbon, 7, 8, glass[1])
  put_px(ribbon, 6, 8, glass[1])
  put_px(ribbon, 5, 7, glass[2])
  put_px(ribbon, 6, 6, glass[4])
  put_px(ribbon, 7, 6, glass[5])
  put_px(ribbon, 6, 7, glass[6])
  # Top scroll specular ice glint
  hline(ribbon, 5, 8, 3, cwhite[5])
  put_px(ribbon, 4, 4, cwhite[5])

  # Internal bevel ridge along top harmonic ribbon & diagonal sweep + frost glints
  for x in range(10, 24):
    arch_y = int(
        round(3.2 + 4.8 * ((x - 8) / 18.0) + 0.8 * math.sin((x - 8) * 0.3))
    )
    if ribbon.getpixel((x, arch_y + 1))[3] == 255:
      put_px(ribbon, x, arch_y + 1, cwhite[5] if x < 19 else glass[6])
    if ribbon.getpixel((x, arch_y + 2))[3] == 255:
      put_px(ribbon, x, arch_y + 2, glass[6] if x < 21 else glass[5])

  # Left pillar specular ice highlight & 3/4 inner edge line
  vline(ribbon, 5, 9, 31, cwhite[5])
  vline(ribbon, 6, 10, 33, glass[6])
  vline(ribbon, 8, 11, 33, glass[3])

  # Right fold & bottom tail scroll details
  put_px(ribbon, 26, 12, cwhite[5])
  put_px(ribbon, 26, 13, glass[6])
  put_px(ribbon, 25, 14, glass[1])
  put_px(ribbon, 24, 15, glass[3])
  # Bottom curl spiral detail on the frozen foot
  hline(ribbon, 14, 18, 36, cwhite[5])
  put_px(ribbon, 19, 36, glass[6])
  put_px(ribbon, 18, 37, glass[1])
  put_px(ribbon, 19, 37, glass[2])

  # String anchor tuning pins along upper & lower ribbon inner bevels
  for sx, sy0, sy1 in string_specs:
    put_px(ribbon, sx, sy0 - 1, ink[0])
    put_px(ribbon, sx, sy0 - 2, cwhite[4])
    put_px(ribbon, sx, sy1 + 1, ink[0])

  composite(canvas, ribbon)
  return canvas


def make_frozen_trouser_planter() -> Image.Image:
  """32x32: Stiff blue wool trousers upright on two snow-packed cuffs, wide open waistband, square knee patch."""
  w, h = 32, 32
  canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  blue = PAL["blue"]
  navy = PAL["navy"]
  cedar = PAL["cedar"]
  white = PAL["white"]
  cwhite = PAL["coolwhite"]
  steel = PAL["steel"]
  pave = PAL["pavement"]

  # 1. Soft opaque contact shadow beneath the two snow-packed cuffs
  hline(canvas, 4, 14, 29, pave[0])
  hline(canvas, 17, 27, 29, pave[0])
  put_px(canvas, 15, 29, pave[1])
  put_px(canvas, 16, 29, pave[1])
  hline(canvas, 5, 13, 30, pave[1])
  hline(canvas, 18, 26, 30, pave[1])

  # 2. Stiff blue wool trousers body + wide open 3/4 waistband (y=1..25, x=5..26)
  trousers = Image.new("RGBA", (w, h), (0, 0, 0, 0))

  # (A) Hip/pelvis block (y=7..16, x=5..26) and two distinct upright legs (y=16..25)
  for y in range(6, 17):
    for x in range(5, 27):
      if y == 6 and (x < 6 or x > 25):
        continue
      # Cylindrical shading lit from top-left + subtle wool weave texture
      if x <= 8:
        col = blue[4] if (x + y) % 3 != 0 else blue[3]
      elif x <= 14:
        col = blue[3] if (x + y) % 4 != 0 else blue[4]
      elif x <= 20:
        col = blue[2] if (x + y) % 3 != 0 else blue[3]
      else:
        col = blue[1] if (x + y) % 3 != 0 else blue[2]
      put_px(trousers, x, y, col)

  # Viewer's left leg (x=5..14, y=17..25) and right leg (x=17..26, y=17..25) with 2px gap x=15..16
  for y in range(17, 26):
    # Left leg cylinder
    for x in range(5, 15):
      if x <= 7:
        col = blue[4]
      elif x <= 11:
        col = blue[3]
      elif x == 12:
        col = blue[2]
      else:
        col = blue[1]
      put_px(trousers, x, y, col)

    # Right leg cylinder
    for x in range(17, 27):
      if x <= 19:
        col = blue[3] if y % 2 == 0 else blue[4]
      elif x <= 22:
        col = blue[2]
      else:
        col = blue[1]
      put_px(trousers, x, y, col)

  # (B) Wide open elliptical waistband top plane (y=1..9, x=5..26) — ~30% of sprite height
  wcx, wcy = 15.5, 5.0
  for y in range(1, 10):
    for x in range(5, 27):
      d_outer = ((x - wcx) / 10.6) ** 2 + ((y - wcy) / 4.2) ** 2
      if d_outer <= 1.0:
        # Stiff frosted wool waistband rim
        col = blue[5] if x < 17 else blue[4]
        put_px(trousers, x, y, col)

  # Outline the entire blue wool trouser silhouette in blue[0]
  outline_inside(trousers, blue[0])

  # Carve & shade the wide open hollow waistband interior (x=7..24, y=2..7)
  for y in range(2, 8):
    for x in range(7, 25):
      d_inner = ((x - wcx) / 8.7) ** 2 + ((y - 4.7) / 2.7) ** 2
      if d_inner <= 1.0:
        # Hollow interior back wall: shadow under front-left lip, diagonal light on far-right inner wall
        if x == 16 and y <= 6:
          col = navy[0]  # Center-back vertical inner seam
        elif x < 13 or y >= 7:
          col = navy[0] if x < 10 else blue[0]
        elif x < 19:
          col = navy[1] if y <= 4 else blue[0]
        else:
          col = blue[2] if (y in (4, 5) and x >= 21) else blue[1]
        put_px(trousers, x, y, col)

  # Crisp inner & outer rim highlights around the wide open mouth (stiff frozen wool + frost glints)
  for x in range(7, 25):
    for y in range(1, 10):
      d_in = ((x - wcx) / 8.7) ** 2 + ((y - 4.7) / 2.7) ** 2
      d_out = ((x - wcx) / 10.6) ** 2 + ((y - wcy) / 4.2) ** 2
      if 1.0 < d_in <= 1.48 and d_out < 0.86:
        if y >= 6:
          # Front upward-facing waistband rim
          put_px(trousers, x, y, blue[5] if x < 18 else blue[4])
        else:
          put_px(trousers, x, y, blue[4] if x < 15 else blue[3])

  # Frost flecks on stiff upper rim
  put_px(trousers, 9, 2, cwhite[4])
  put_px(trousers, 12, 2, blue[5])
  put_px(trousers, 10, 8, cwhite[4])
  put_px(trousers, 11, 8, blue[5])
  put_px(trousers, 14, 8, cwhite[4])
  put_px(trousers, 22, 7, blue[5])

  # Curved lower waistband exterior seam, belt loops & metal fly button
  for x in range(6, 26):
    seam_y = 11 if 10 <= x <= 21 else 10
    put_px(trousers, x, seam_y, blue[1] if x < 19 else blue[0])

  # Belt loops across the front curved waistband
  for lx in (8, 12, 19, 23):
    ly = 9 if lx in (12, 19) else 8
    put_px(trousers, lx, ly, blue[5] if lx < 18 else blue[4])
    put_px(trousers, lx, ly + 1, blue[4] if lx < 18 else blue[3])
    put_px(trousers, lx, ly + 2, blue[0])

  # Metal button & J-fly seam
  put_px(trousers, 15, 10, steel[5])
  put_px(trousers, 16, 10, steel[2])
  vline(trousers, 15, 11, 15, blue[1])
  vline(trousers, 16, 11, 14, blue[4])
  vline(trousers, 17, 12, 14, blue[1])
  put_px(trousers, 16, 15, blue[1])

  # Curved front side pocket seams & stiff frozen creases
  put_px(trousers, 6, 13, blue[1])
  put_px(trousers, 7, 13, blue[1])
  put_px(trousers, 8, 12, blue[1])
  put_px(trousers, 7, 14, blue[5])
  put_px(trousers, 8, 13, blue[5])

  put_px(trousers, 25, 13, blue[0])
  put_px(trousers, 24, 13, blue[0])
  put_px(trousers, 23, 12, blue[0])
  put_px(trousers, 24, 14, blue[3])

  # Stiff frozen knee crease on right (unpatched) knee
  hline(trousers, 19, 23, 19, blue[4])
  put_px(trousers, 20, 19, blue[5])
  hline(trousers, 19, 24, 20, blue[1])

  # Frost highlights down left outer stiff leg crease
  put_px(trousers, 6, 16, blue[5])
  put_px(trousers, 6, 17, cwhite[3])
  put_px(trousers, 6, 22, blue[5])

  # 3. One square patch on the front knee (viewer's left knee: x=7..12, y=17..22)
  # Subtle cast shadow below/right of the sewn patch
  hline(trousers, 8, 12, 23, blue[1])
  vline(trousers, 13, 18, 22, blue[1])

  patch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  for py in range(17, 23):
    for px_x in range(7, 13):
      if px_x in (7, 12) or py in (17, 22):
        col = cedar[0]
      elif px_x + py <= 27:
        col = cedar[5]
      elif px_x + py <= 29:
        col = cedar[4]
      elif px_x + py <= 31:
        col = cedar[3]
      else:
        col = cedar[2]
      put_px(patch, px_x, py, col)

  # Softer top-left cloth corner outline + 4 bright corner stitch tacks
  put_px(patch, 7, 17, cedar[1])
  for sx, sy in ((8, 17), (11, 17), (8, 22), (11, 22), (7, 18), (12, 21)):
    put_px(patch, sx, sy, cedar[6])
  composite(trousers, patch)

  composite(canvas, trousers)

  # 4. Two snow-packed cuffs at the base of the upright legs (y=24..29)
  def draw_snow_cuff(x0: int, x1: int, is_left: bool) -> Image.Image:
    cuff = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(24, 30):
      for x in range(x0, x1 + 1):
        # Rounded snow-packed cuff base
        if y == 24 and (x <= x0 + 1 or x >= x1 - 1):
          continue
        if y == 29 and (x <= x0 + 1 or x >= x1 - 1):
          continue
        if y <= 26:
          # Top plane of snow packed onto and overflowing the rolled cuff
          col = white[6] if (x - x0) <= 5 else (white[5] if (x - x0) <= 8 else cwhite[4])
        elif y == 27:
          col = white[5] if (x - x0) <= 4 else cwhite[3]
        else:
          col = cwhite[2] if (x - x0) <= 5 else cwhite[1]
        put_px(cuff, x, y, col)

    outline_inside(cuff, cwhite[0])
    # Rolled stiff blue wool cuff peeking through the packed snow
    cuff_mid = (x0 + x1) // 2
    put_px(cuff, cuff_mid - 2, 25, blue[4] if is_left else blue[3])
    put_px(cuff, cuff_mid - 1, 25, blue[3])
    put_px(cuff, cuff_mid + 2, 26, blue[2])
    put_px(cuff, cuff_mid + 3, 26, blue[1])
    # Bright snow mounds packed on top & front lip
    put_px(cuff, x0 + 2, 25, white[6])
    put_px(cuff, x0 + 3, 25, white[6])
    put_px(cuff, cuff_mid, 25, white[6])
    put_px(cuff, cuff_mid + 1, 25, white[6])
    put_px(cuff, x0 + 3, 26, white[6])
    put_px(cuff, cuff_mid - 1, 26, white[6])
    put_px(cuff, cuff_mid, 26, white[5])
    return cuff

  left_cuff = draw_snow_cuff(3, 15, True)
  right_cuff = draw_snow_cuff(16, 28, False)
  composite(canvas, left_cuff)
  composite(canvas, right_cuff)

  return canvas


def main() -> None:
  random.seed(2026)
  if len(sys.argv) < 2:
    raise SystemExit("Usage: python generate_sprites.py <output_directory>")

  out_dir = Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  # Touch ImageDraw to confirm standard Pillow availability if needed
  _ = ImageDraw

  sprites = [
      ("fa-snowbound-park-bicycle", (32, 48), make_snowbound_park_bicycle()),
      ("fa-ice-ribbon-harp", (32, 48), make_ice_ribbon_harp()),
      ("fa-frozen-trouser-planter", (32, 32), make_frozen_trouser_planter()),
  ]

  for sprite_id, expected_size, img in sprites:
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
  main()