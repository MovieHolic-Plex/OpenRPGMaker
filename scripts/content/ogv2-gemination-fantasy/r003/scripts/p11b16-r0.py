import os
import pathlib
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


ALLOWED_RGB = set()
C = {}
for ramp_name, hex_list in PALETTE.items():
  C[ramp_name] = [hex_to_rgba(h) for h in hex_list]
  for rgba in C[ramp_name]:
    ALLOWED_RGB.add(rgba[:3])


def draw_cork_fender(px, x0, y0):
  """Draws an elongated ochre cork fender with dark diamond netting

  hanging vertically, in 3/4 top-down perspective.
  """
  y = C["yellow"]
  c = C["cream"]
  dw = C["darkwood"]

  # Top rope splice / collar (3 rows)
  for dx, col in enumerate([c[0], c[3], c[4], c[2], c[0]]):
    px[x0 + 1 + dx, y0] = col
  for dx, col in enumerate([c[0], c[2], c[3], c[1], c[0]]):
    px[x0 + 1 + dx, y0 + 1] = col
  for dx, col in enumerate([dw[0], dw[3], dw[2], dw[1], dw[0]]):
    px[x0 + 1 + dx, y0 + 2] = col

  # Fender cylindrical body (15 rows: y0+3 .. y0+17, width 7: x0 .. x0+6)
  body_rows = [
      # Rounded shoulder & 3/4 top-facing plane of the cork cylinder
      [None, y[0], y[3], y[4], y[3], y[0], None],
      [y[0], y[4], y[5], y[5], y[4], y[2], y[0]],
      [y[0], y[3], y[4], y[4], y[3], y[2], y[0]],
      # Upper netting ring collar
      [dw[0], dw[3], dw[2], dw[3], dw[2], dw[1], dw[0]],
      # Diamond-netted ochre cork body (front face with volume & dark netting)
      [y[0], y[3], dw[2], y[4], dw[1], y[2], y[0]],
      [y[0], dw[2], y[4], dw[2], y[3], dw[1], y[0]],
      [y[0], y[3], dw[2], y[4], dw[1], y[2], y[0]],
      [y[0], y[4], y[4], dw[2], y[3], y[2], y[0]],
      [y[0], y[3], dw[2], y[3], dw[1], y[1], y[0]],
      [y[0], dw[2], y[3], dw[1], y[2], dw[1], y[0]],
      [y[0], y[2], dw[1], y[3], dw[1], y[1], y[0]],
      [y[0], dw[1], y[3], dw[1], y[2], y[1], y[0]],
      # Lower netting ring collar
      [dw[0], dw[2], dw[1], dw[2], dw[1], dw[0], dw[0]],
      # Rounded bottom cap
      [y[0], y[2], y[3], y[2], y[1], y[1], y[0]],
      [None, y[0], y[1], y[1], y[0], y[0], None],
  ]

  for dy, row in enumerate(body_rows):
    for dx, col in enumerate(row):
      if col is not None:
        px[x0 + dx, y0 + 3 + dy] = col

  # Bottom rope tassel / knot (2 rows)
  for dx, col in enumerate([c[0], c[3], c[1], c[0]]):
    px[x0 + 1 + dx, y0 + 18] = col
  px[x0 + 2, y0 + 19] = c[0]
  px[x0 + 3, y0 + 19] = c[0]


def make_fa_cork_fenders():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  px = img.load()

  w = C["wood"]
  dw = C["darkwood"]
  s = C["steel"]
  c = C["cream"]
  p = C["pavement"]
  a = C["asphalt"]

  # 1. Ground contact shadow & heavy timber base pedestal (y = 22..30)
  # Soft opaque contact shadow on the ground around the base
  for x in range(2, 15):
    px[x, 30] = a[0]
  px[1, 28] = a[0]
  px[1, 29] = a[0]
  px[14, 27] = a[0]
  px[14, 28] = a[0]
  px[14, 29] = a[0]
  for x in range(2, 14):
    px[x, 29] = w[0]

  # Base top plane (3/4 top-down view, y = 23..25)
  for x in range(3, 13):
    px[x, 22] = w[0]
  for x in range(2, 14):
    px[x, 23] = w[0] if x in (2, 13) else (w[5] if x < 9 else w[4])
    px[x, 24] = w[0] if x in (2, 13) else (w[4] if x < 10 else w[3])
    px[x, 25] = w[0] if x in (2, 13) else w[2]

  # Base front face (y = 26..28) showing wood plank thickness & iron bolts
  for x in range(2, 14):
    px[x, 26] = w[0] if x in (2, 13) else (w[3] if x < 8 else w[2])
    px[x, 27] = w[0] if x in (2, 13) else (w[2] if x < 8 else w[1])
    px[x, 28] = w[0] if x in (2, 13) else w[1]
  px[3, 27] = s[2]
  px[12, 27] = s[1]

  # 2. Sturdy central mooring post rising from base (x = 5..10, y = 1..24)
  # Post top outline (y = 1)
  for x in range(6, 10):
    px[x, 1] = w[0]

  # Post 3/4 top flat face (y = 2..3) - light from top-left
  for x, col in zip(range(5, 11), [w[0], w[6], w[6], w[5], w[4], w[0]]):
    px[x, 2] = col
  for x, col in zip(range(5, 11), [w[0], w[5], w[5], w[4], w[3], w[0]]):
    px[x, 3] = col
  for x, col in zip(range(5, 11), [w[0], w[2], w[3], w[2], w[1], w[0]]):
    px[x, 4] = col

  # Post vertical shaft (y = 5..24) visible between and behind the fenders
  for y_pos in range(5, 25):
    px[5, y_pos] = w[0]
    px[6, y_pos] = w[4]
    px[7, y_pos] = w[3]
    px[8, y_pos] = w[2]
    px[9, y_pos] = w[1]
    px[10, y_pos] = w[0]

  # Post base collar shadow on the pedestal top plane
  for x in range(5, 11):
    px[x, 24] = w[0] if x in (5, 10) else w[1]

  # 3. Heavy iron ringplate & shared rope eye bolted to upper post (y = 4..7)
  px[6, 4] = s[1]
  px[7, 4] = s[4]
  px[8, 4] = s[3]
  px[9, 4] = s[0]
  px[6, 5] = s[4]
  px[7, 5] = s[6]
  px[8, 5] = s[2]
  px[9, 5] = s[0]

  # Shared thick rope eye looped through the iron ring (y = 5..7)
  px[6, 6] = c[0]
  px[7, 6] = c[5]
  px[8, 6] = c[4]
  px[9, 6] = c[0]
  px[6, 7] = c[4]
  px[7, 7] = c[3]
  px[8, 7] = c[2]
  px[9, 7] = c[1]

  # Diagonal rope lines branching from the shared rope eye to uneven heights
  # Left rope (shorter, leads to higher left fender at y = 7)
  px[4, 6] = c[0]
  px[5, 6] = c[4]
  px[5, 7] = c[2]

  # Right rope (longer, leads down to lower right fender at y = 10)
  px[9, 8] = c[3]
  px[10, 8] = c[0]
  px[10, 9] = c[3]
  px[11, 9] = c[0]
  px[11, 10] = c[2]

  # Cast shadows from the hanging fenders onto the wooden post & base
  for y_pos in range(8, 25):
    px[7, y_pos] = w[2]
    px[8, y_pos] = w[1]
  for x in range(3, 8):
    px[x, 26] = w[1]
  for x in range(8, 13):
    px[x, 28] = w[0]

  # 4. Two elongated ochre cork fenders hanging at uneven heights
  # Left fender: x = 1..7, y = 7..26 (higher)
  draw_cork_fender(px, 1, 7)

  # Right fender: x = 8..14, y = 10..29 (lower, resting just above base edge)
  draw_cork_fender(px, 8, 10)

  return img


def verify_sprite(img, sprite_id, expected_size):
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in"
            " palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-cork-fenders": (make_fa_cork_fenders(), (16, 32)),
  }

  for sprite_id, (img, size) in sprites.items():
    verify_sprite(img, sprite_id, size)
    img.save(out_dir / f"{sprite_id}.png", "PNG")


if __name__ == "__main__":
  main()