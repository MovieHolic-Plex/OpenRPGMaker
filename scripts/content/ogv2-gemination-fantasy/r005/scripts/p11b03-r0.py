import os
import sys
from PIL import Image

PALETTE = {
    "ink": [
        "#1a1226",
        "#2b203f",
        "#3d2f52",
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
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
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
}


def hex_to_rgba(hex_str):
  hex_str = hex_str.lstrip("#")
  return (
      int(hex_str[0:2], 16),
      int(hex_str[2:4], 16),
      int(hex_str[4:6], 16),
      255,
  )


# Map exact symbols to palette RGBA tuples
COLOR_MAP = {
    ".": (0, 0, 0, 0),
    # Contact shadow & deep void
    "s": hex_to_rgba(PALETTE["kuro"][0]),  # #14121f
    "0": hex_to_rgba(PALETTE["ink"][0]),  # #1a1226
    # Steel / Iron ramp
    "1": hex_to_rgba(PALETTE["steel"][0]),  # #1c1c2c - iron outline
    "2": hex_to_rgba(PALETTE["steel"][1]),  # #30303f - dark iron shadow
    "3": hex_to_rgba(PALETTE["steel"][2]),  # #484a58 - mid-dark iron
    "4": hex_to_rgba(PALETTE["steel"][3]),  # #646874 - mid iron
    "5": hex_to_rgba(PALETTE["steel"][4]),  # #848a92 - light iron
    "6": hex_to_rgba(PALETTE["steel"][5]),  # #a8aeb0 - bright highlight
    # Rust / Oxidized iron patches
    "r": hex_to_rgba(PALETTE["brick"][1]),  # #4a2236 - dark rust outline/crevice
    "R": hex_to_rgba(PALETTE["brick"][2]),  # #6b2c2b - mid-dark rust
    "o": hex_to_rgba(PALETTE["brick"][4]),  # #a8503e - bright rust
    "w": hex_to_rgba(PALETTE["wood"][2]),  # #4a2e2c - dirty brown rust
    "W": hex_to_rgba(PALETTE["wood"][3]),  # #633f2e - warm oxidized stain
}

# 16x16 grid for "fa-cracked-oubliette-bucket"
# 3/4 top-down view:
# - Rows 0-2: Thick iron bail handle arching over the open mouth
# - Rows 2-7: 6-row tall elliptical open mouth clearly showing dark hollow interior
# - Rows 7-14: Crooked, dented, tapered iron body with a triangular split down the front (cols 7-9)
# - Rows 13-15: Buckled crooked bottom sitting on an opaque contact shadow
GRID = [
    ".....156541.....",  # 0: Bail arch top
    "...1461..1431...",  # 1: Bail sides sloping down
    "..152443321321..",  # 2: Bail meeting back rim of elliptical mouth
    ".15400000022421.",  # 3: Open mouth interior (deep dark left, shaded inner wall right)
    ".160000000R2342.",  # 4: Open mouth interior (wide hollow ellipse + inner rust patch)
    ".250000002r0152.",  # 5: Open mouth interior + right lug attachment
    "..154300234211..",  # 6: Front rim of elliptical mouth starts closing
    "..1456541r4321..",  # 7: Front lip highlight + top of triangular front split
    "..1454R400r321..",  # 8: Upper body + triangular split widening + rust
    "..134rW400R221..",  # 9: Dented body + wide dark split in center-front
    "...134oR000r21..",  # 10: Tapered dented sides + triangular split base
    "...124R3r0R321..",  # 11: Split tip + rusty lower body
    "...123432w221s..",  # 12: Lower iron hoop / buckled dent on left & right
    "...s113433211ss.",  # 13: Crooked buckled base (left side higher, right side sagging)
    "....ss111111ss..",  # 14: Bottom rim resting on dark ground shadow
    "......ssssss....",  # 15: Soft opaque contact shadow
]


def verify_and_save(img, out_path):
  if img.size != (16, 16):
    raise ValueError(f"Expected 16x16 image, got {img.size}")

  valid_rgbs = set()
  for ramp in PALETTE.values():
    for h in ramp:
      rgba = hex_to_rgba(h)
      valid_rgbs.add(rgba[:3])

  pixels = img.load()
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in valid_rgbs:
        raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")

  os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
  img.save(out_path, "PNG")


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]

  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  pixels = img.load()

  if len(GRID) != 16:
    raise ValueError("Grid must have exactly 16 rows")

  for y, row in enumerate(GRID):
    if len(row) != 16:
      raise ValueError(f"Row {y} must have 16 columns, got {len(row)}")
    for x, ch in enumerate(row):
      pixels[x, y] = COLOR_MAP[ch]

  out_path = os.path.join(out_dir, "fa-cracked-oubliette-bucket.png")
  verify_and_save(img, out_path)


if __name__ == "__main__":
  main()