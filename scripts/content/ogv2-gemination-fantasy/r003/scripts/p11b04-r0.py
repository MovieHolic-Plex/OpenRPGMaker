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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGBS = {c[:3] for ramp in RAMPS.values() for c in ramp}


def draw_drill():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  px = img.load()

  S = RAMPS["steel"]
  Y = RAMPS["yellow"]
  R = RAMPS["red"]
  W = RAMPS["wood"]
  A = RAMPS["asphalt"]

  # Char map for exact 16x32 pixel layout
  # Hand-cranked chest drill lying diagonally from top-left (broad chest pad)
  # through center (elliptical brass gear wheel + side crank arm with red knob)
  # to bottom-right (steel chuck and spiral twist drill bit).
  # Includes 3/4 top-down top faces, front/bottom depth faces, and floor contact shadow.
  cmap = {
      ".": (0, 0, 0, 0),
      "a": A[0],
      "b": A[1],
      # Iron/Steel ramp (pad, shaft, crank arm, chuck, spiral bit)
      "s": S[0],
      "1": S[1],
      "2": S[2],
      "3": S[3],
      "4": S[4],
      "5": S[5],
      "6": S[6],
      # Brass/Yellow ramp (bevel gear wheel & pinion)
      "y": Y[0],
      "B": Y[1],
      "C": Y[2],
      "D": Y[3],
      "E": Y[4],
      "F": Y[5],
      # Red ramp (crank handle knob)
      "r": R[0],
      "M": R[1],
      "N": R[2],
      "O": R[3],
      "P": R[4],
      "Q": R[5],
      # Wood ramp (side stabilizer handle on left)
      "w": W[0],
      "u": W[2],
      "v": W[4],
      "x": W[5],
  }

  grid = [
      "................",  # 0
      "..ssssss........",  # 1: Broad curved iron chest pad (top-left)
      ".s456543s.......",  # 2: Pad top plane (lit from top-left)
      ".s3454321s......",  # 3: Pad top plane & curve
      ".s12321ss1s.....",  # 4: Pad front thickness & neck collar
      "..assss2431s....",  # 5: Pad shadow + diagonal main iron shaft
      "...aa.s1342s....",  # 6: Shaft angling down-right
      ".......s1341s...",  # 7: Shaft enters gear frame
      ".....yyyy342yy..",  # 8: Elliptical brass gear wheel (top edge)
      "....yEFFE23DCBy.",  # 9: Brass gear top plane (bright left, shaded right)
      "...yDFssE43CByBy",  # 10: Gear spokes + center boss
      "...yE354sD2BssCy",  # 11: Center axle cap + gear teeth
      "..wvu132sEDB354s",  # 12: Left wood side-grip + gear + crank arm jutting right
      ".wvxu1yDCBC1s23s",  # 13: Wood grip + gear lower rim + crank arm extending
      ".wuuwys43BBya14s",  # 14: Grip shadow + lower bevel pinion + vertical crank drop
      "..aa..yB132yaMrN",  # 15: Pinion gear + top of red crank knob on right
      ".......ys21s1OPN",  # 16: Lower shaft collar + red knob body (3/4 top-down)
      ".......as243rQOM",  # 17: Shaft + red knob highlight & front face
      "........s1431rMr",  # 18: Main shaft continues down-right + knob base
      "........as254sra",  # 19: Chuck upper collar + knob contact shadow
      ".........s1453s.",  # 20: Heavy 3-jaw drill chuck (top face)
      ".........s12431s",  # 21: Chuck body (front/side shading)
      ".........as1231s",  # 22: Chuck nose cone
      "..........ass43s",  # 23: Spiral bit emerges from chuck
      "...........as25s",  # 24: Spiral twist flute 1 (bright crest)
      "............s13s",  # 25: Spiral flute groove (dark recess)
      "............s46s",  # 26: Spiral twist flute 2 (bright crest)
      "............as1s",  # 27: Spiral flute groove
      ".............s5s",  # 28: Spiral twist flute 3
      ".............s2s",  # 29: Bit tip taper
      ".............ass",  # 30: Sharp bit point + floor contact shadow
      "................",  # 31
  ]

  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      px[x, y] = cmap[ch]

  return img


def verify_sprite(img, name):
  w, h = img.size
  if (w, h) != (16, 32):
    raise ValueError(f"{name}: expected 16x32, got {w}x{h}")
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(
            f"{name}: color {(r,g,b)} at ({x},{y}) not in locked palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprite_id = "fa-hand-cranked-drill"
  img = draw_drill()
  verify_sprite(img, sprite_id)
  img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
  main()