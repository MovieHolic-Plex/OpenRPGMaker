import os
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


def hex_to_rgb(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


VALID_RGBS = set()
for ramp in PALETTE.values():
  for c in ramp:
    VALID_RGBS.add(hex_to_rgb(c))


def c(ramp_name, idx):
  return hex_to_rgb(PALETTE[ramp_name][idx]) + (255,)


def validate_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
  img.save(path, "PNG")


def draw_slit_gong():
  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  T = (0, 0, 0, 0)

  # Warm blonde/maple wood ramp (cedar) for unmistakable warm wooden mokugyo contrast against crimson red cushion
  W0 = c("cedar", 0)  # Darkest wood outline & deep groove
  W1 = c("cedar", 1)  # Deep shadow wood
  W2 = c("cedar", 2)  # Mid-dark wood
  W3 = c("cedar", 3)  # Mid wood
  W4 = c("cedar", 4)  # Light-mid wood
  W5 = c("cedar", 5)  # Bright top plane wood
  W6 = c("cedar", 6)  # Specular top-left highlight wood

  # Deep hollow interior of the crescent slit mouth
  M0 = c("darkwood", 0)
  M1 = c("darkwood", 1)

  # Rich crimson red cushion ramp (red) with gold/yellow corner tassels (yellow)
  R0 = c("red", 0)  # Cushion dark outline
  R1 = c("red", 1)  # Cushion front shadow / side
  R2 = c("red", 2)  # Cushion mid-dark front
  R3 = c("red", 3)  # Cushion mid top plane
  R4 = c("red", 4)  # Cushion bright top-left plane
  Y3 = c("yellow", 3)  # Gold brocade corner trim
  Y4 = c("yellow", 4)  # Bright gold brocade highlight

  # White/cream padded striker head & dark wood handle
  K0 = c("kinari", 0)  # Striker pad outline
  K2 = c("kinari", 2)  # Striker pad shaded underside
  K4 = c("kinari", 4)  # Striker pad mid-light
  K5 = c("kinari", 5)  # Striker pad top highlight

  # Soft contact shadow under cushion and striker
  S0 = c("ink", 0)
  S1 = c("ink", 1)

  # 16x16 pixel grid for "fa-temple-slit-gong"
  # Top-down 3/4 view:
  # - Rows 1-2: Carved dragon/scale loop handle across the top back of the wooden gong
  # - Rows 2-6: Broad, rounded wooden top dome of the slit gong (clearly lit from top-left)
  # - Rows 6-8: Front face with deep dark horizontal crescent slit mouth and central carved bridge/ball
  # - Rows 7-12: Flat square/octagonal red temple cushion ("zabuton") visibly extending around the base
  #              with clear top plane on left/right/front and shaded thickness below
  # - Rows 12-15: Padded wooden striker (mallet) resting diagonally in front beside the crescent mouth
  grid = [
      # y=0: transparent top margin
      [T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T],
      # y=1: Carved loop crest on top of the gong
      [T, T, T, T, T, W0, W0, W0, W0, W0, T, T, T, T, T, T],
      # y=2: Carved loop detail + upper edge of round wooden gong dome
      [T, T, T, W0, W0, W4, W5, W2, W4, W3, W0, W0, T, T, T, T],
      # y=3: Broad top plane of round maple gong (top-left specular highlight)
      [T, T, W0, W5, W6, W6, W5, W4, W5, W4, W3, W2, W0, T, T, T],
      # y=4: Full rounded wooden dome top plane with carved scale texture hints
      [T, T, W0, W5, W6, W5, W5, W4, W4, W3, W3, W2, W0, T, T, T],
      # y=5: Lower part of top plane transitioning to front belly + red cushion back corners peeking out
      [T, R0, W0, W4, W5, W4, W4, W4, W3, W3, W2, W1, W0, R0, T, T],
      # y=6: Upper lip of front face + red cushion top plane visible on left and right sides of the gong
      [T, R0, R4, W0, W3, W2, W0, W3, W0, W2, W1, W0, R3, R2, R0, T],
      # y=7: Dark crescent slit mouth across the front face (wider at ends, central resonance ball) + cushion top plane
      [T, R0, R4, R3, W0, M0, M0, M1, M0, M0, W0, R3, R3, R2, R0, T],
      # y=8: Lower jaw/belly of the wooden gong resting deep in the red pad + wide cushion top plane
      [T, Y3, R3, R3, W0, W2, W3, W2, W2, W1, W0, R3, R2, R1, Y3, T],
      # y=9: Base outline of wooden gong sitting inside the flat red cushion top plane
      [T, R0, R4, R4, R3, W0, W0, W0, W0, W0, R3, R2, R2, R1, R0, T],
      # y=10: Front top plane of the red cushion around the gong base + gold corner accents
      [T, S1, R0, R3, R3, R3, R3, R2, R2, R2, R2, R1, R1, R0, S0, T],
      # y=11: Shaded front vertical thickness/bolster of the flat red cushion
      [T, T, S1, R0, R1, R2, R2, R1, R1, R1, R1, R0, R0, S0, T, T],
      # y=12: Contact shadow under cushion + padded striker head (left) & wooden handle (right) in front
      [T, T, T, S0, R0, K0, K0, R0, R0, R0, R0, S0, S0, T, T, T],
      # y=13: White/kinari padded striker head beside the mouth + maple wood handle shaft
      [T, T, T, T, K0, K5, K4, K0, W0, W4, W3, W0, T, T, T, T],
      # y=14: Lower edge of padded striker head + angled wooden handle extending right
      [T, T, T, T, K0, K4, K2, K0, S0, W0, W3, W2, W0, T, T, T],
      # y=15: Soft contact shadow under striker
      [T, T, T, T, T, S1, S0, T, T, T, S0, S0, T, T, T, T],
  ]

  px = img.load()
  for y in range(16):
    for x in range(16):
      px[x, y] = grid[y][x]

  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  img = draw_slit_gong()
  out_path = os.path.join(out_dir, "fa-temple-slit-gong.png")
  validate_and_save(img, out_path)


if __name__ == "__main__":
  main()