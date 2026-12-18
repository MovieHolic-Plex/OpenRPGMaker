import os
import sys
from PIL import Image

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


PAL = {
    name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_RAW.items()
}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def validate_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in palette")
  img.save(path, "PNG")


def draw_rivet_header():
  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  px = img.load()

  S = PAL["steel"]
  O = PAL["orange"]
  I = PAL["ink"]

  # 1. Soft opaque contact shadow below & right of the iron plate
  for x in range(3, 14):
    px[x, 14] = I[0]
  px[2, 13] = I[0]
  px[14, 13] = I[0]
  for y in range(4, 13):
    px[14, y] = I[1]

  # 2. Thick square iron plate in 3/4 view (x=1..13, y=2..13)
  # Outline (steel[0]) with clipped corners for chunky forged iron look
  for x in range(2, 13):
    px[x, 2] = S[0]
    px[x, 13] = S[0]
  for y in range(3, 13):
    px[1, y] = S[0]
    px[13, y] = S[0]

  # Top plane (y=3..7, 5px tall out of 12px height ~ 41%)
  for y in range(3, 8):
    for x in range(2, 13):
      if y == 3:
        px[x, y] = S[5] if x < 10 else S[4]
      elif y in (4, 5):
        px[x, y] = S[4] if x < 11 else S[3]
      else:
        px[x, y] = S[3] if x < 11 else S[2]
  # Top-left specular highlight
  px[2, 3] = S[6]
  px[3, 3] = S[6]
  px[2, 4] = S[5]

  # Battered front edge ridge (y=8) - bright bevel with nicks & hammer dents
  bevel = [S[4], S[5], S[6], S[2], S[5], S[5], S[5], S[1], S[5], S[3], S[4]]
  for i, col in enumerate(bevel):
    px[2 + i, 8] = col

  # Thick front face (y=9..12) showing depth, heavy vertical shading and wear
  for y in range(9, 13):
    for x in range(2, 13):
      if y == 9:
        px[x, y] = S[3] if x < 8 else S[2]
      elif y in (10, 11):
        px[x, y] = S[2] if x < 10 else S[1]
      else:
        px[x, y] = S[1]

  # Battered chips/scars on the front face
  px[4, 9] = S[1]  # deep chip under edge dent
  px[5, 9] = S[4]  # catch-light below chip
  px[9, 9] = S[1]  # second edge gouge
  px[9, 10] = S[3]  # catch-light inside gouge
  px[3, 11] = S[3]  # hammer mark on left front
  px[11, 13] = I[0]  # deep notch on bottom-right rim

  # 3. Three round holes of increasing size across the top plane
  # Hole 1 (Left, small 1x1 bore with sunken rim)
  px[3, 5] = S[0]
  px[3, 4] = S[2]
  px[3, 6] = S[4]

  # Hole 2 (Center-left, medium 2x2 bore with inner shadow & catch-light)
  px[5, 4] = S[1]
  px[6, 4] = S[1]
  px[5, 5] = S[0]
  px[6, 5] = S[0]
  px[5, 6] = S[4]
  px[6, 6] = S[5]

  # Hole 3 (Right, large 3x3 rounded bore)
  for hy in range(4, 7):
    for hx in range(9, 12):
      px[hx, hy] = S[0]
  px[9, 4] = S[2]
  px[10, 4] = S[1]
  px[11, 4] = S[2]
  px[9, 6] = S[3]
  px[10, 6] = S[5]  # lit bottom inner wall of large hole
  px[11, 6] = S[2]

  # 4. One bright copper rivet head sitting above the battered front edge (x=6..8, y=6..8)
  # Dark copper outline & seat
  px[6, 6] = O[0]
  px[7, 6] = O[1]
  px[8, 6] = O[0]
  px[5, 7] = O[0]
  px[9, 7] = O[0]
  px[6, 8] = O[0]
  px[7, 8] = O[0]
  px[8, 8] = O[0]
  # Domed bright copper cap (top-left highlight to bottom-right shade)
  px[6, 7] = O[5]  # bright specular peak
  px[7, 7] = O[4]  # warm mid-bright copper
  px[8, 7] = O[3]  # shaded right side of dome
  px[7, 6] = O[4]  # top dome edge
  # Cast shadow from rivet onto front edge
  px[8, 8] = O[0]
  px[9, 8] = S[1]
  px[7, 9] = S[1]

  return img


def draw_folding_depth_rule():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  px = img.load()

  Y = PAL["yellow"]
  S = PAL["steel"]
  I = PAL["ink"]

  # 4 brass strips in a shallow zigzag across 32x16:
  # Strip 1 (x=2..8): slopes down-right (y_top 4 -> 6)
  # Strip 2 (x=9..15): slopes up-right (y_top 6 -> 4)
  # Strip 3 (x=16..22): slopes down-right (y_top 4 -> 6)
  # Strip 4 (x=23..29): slopes up-right (y_top 6 -> 4)
  def get_y_top(x):
    if 2 <= x <= 8:
      return 4 + (x - 2) // 3
    elif 9 <= x <= 15:
      return 6 - (x - 9) // 3
    elif 16 <= x <= 22:
      return 4 + (x - 16) // 3
    elif 23 <= x <= 29:
      return 6 - (x - 23) // 3
    return None

  # Evenly spaced shallow notches along the near edge (every 2 pixels inside each strip)
  notch_xs = {4, 6, 11, 13, 18, 20, 25, 27}

  # 1. Soft contact shadow underneath the zigzag rule
  for x in range(2, 31):
    yt = get_y_top(min(max(x, 2), 29))
    yb = yt + 7
    if yb + 1 < 16:
      px[x, yb + 1] = I[0]
  px[30, 10] = I[0]
  px[30, 11] = I[0]

  # 2. Draw the four brass measuring strips (top plane 3px, near front face 3px + outlines)
  for x in range(2, 30):
    yt = get_y_top(x)
    # Determine slope direction for lighting (down-right faces top-left light more directly)
    faces_light = (2 <= x <= 8) or (16 <= x <= 22)

    # Top outline (yellow[0])
    px[x, yt] = Y[0]

    # Top plane (3px tall: yt+1, yt+2, yt+3)
    if faces_light:
      px[x, yt + 1] = Y[5] if (x % 2 == 0) else Y[4]
      px[x, yt + 2] = Y[4]
      px[x, yt + 3] = Y[5]  # bright front rim highlight
    else:
      px[x, yt + 1] = Y[4]
      px[x, yt + 2] = Y[3]
      px[x, yt + 3] = Y[4]  # front rim highlight

    # Graduated depth measurement ticks engraved on top plane
    if x in notch_xs:
      px[x, yt + 2] = Y[2]

    # Near front face (3px tall: yt+4, yt+5, yt+6) + bottom outline (yt+7)
    is_notch = x in notch_xs
    if is_notch:
      # Evenly spaced shallow notch carved into the near edge & bottom lip
      px[x, yt + 4] = Y[1]  # notch shadow at top of front face
      px[x, yt + 5] = Y[2]
      px[x, yt + 6] = Y[0]  # recessed bottom outline (1px higher than normal)
      px[x, yt + 7] = I[0]  # shadow visible in the shallow notch gap
    else:
      px[x, yt + 4] = Y[3] if faces_light else Y[2]
      px[x, yt + 5] = Y[2] if faces_light else Y[1]
      px[x, yt + 6] = Y[1]
      px[x, yt + 7] = Y[0]  # bottom outline

  # Left and right end caps of the brass rule (x=1 and x=30)
  for y in range(4, 12):
    px[1, y] = Y[0]
    px[30, y] = Y[0]
  # Subtle bevel inside left end
  px[2, 5] = Y[5]
  px[2, 6] = Y[5]

  # Fold crease accents where strips meet between pivots
  for jx in (8, 15, 22):
    yt = get_y_top(jx)
    px[jx, yt + 5] = Y[0]
    px[jx, yt + 6] = Y[0]

  # 3. Round steel pivots on top at the 3 hinge joints + 2 end caps
  # Main hinge pivots at x=8..9 (low joint y=6), x=15..16 (high joint y=4), x=22..23 (low joint y=6)
  hinge_centers = [
      (8, 6),  # Joint 1 (front valley)
      (15, 4),  # Joint 2 (back peak)
      (22, 6),  # Joint 3 (front valley)
  ]
  for cx, cy in hinge_centers:
    # 4x4 round steel pivot (clipped corners: outline steel[0], bright steel dome inside)
    # Top & bottom edges of circle
    px[cx, cy] = S[0]
    px[cx + 1, cy] = S[0]
    px[cx, cy + 3] = S[0]
    px[cx + 1, cy + 3] = S[0]
    # Left & right edges of circle
    px[cx - 1, cy + 1] = S[0]
    px[cx - 1, cy + 2] = S[0]
    px[cx + 2, cy + 1] = S[0]
    px[cx + 2, cy + 2] = S[0]
    # 2x2 inner steel pivot cap with top-left specular highlight
    px[cx, cy + 1] = S[6]
    px[cx + 1, cy + 1] = S[4]
    px[cx, cy + 2] = S[4]
    px[cx + 1, cy + 2] = S[2]
    # Cast shadow on front brass face directly under the steel pivot
    px[cx, cy + 4] = Y[1]
    px[cx + 1, cy + 4] = Y[1]

  # Small steel end-rivets at the tips of strip 1 (x=3, y=5) and strip 4 (x=28, y=5)
  for ex, ey in ((3, 5), (28, 5)):
    px[ex, ey] = S[6]
    px[ex + 1, ey] = S[3]
    px[ex, ey + 1] = S[2]
    px[ex + 1, ey + 1] = S[0]

  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  s1 = draw_rivet_header()
  validate_and_save(s1, os.path.join(out_dir, "fa-rivet-header.png"))

  s2 = draw_folding_depth_rule()
  validate_and_save(s2, os.path.join(out_dir, "fa-folding-depth-rule.png"))


if __name__ == "__main__":
  main()