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


ALLOWED_RGB = set()
R = {}
for k, v in PALETTE.items():
  R[k] = [hex_to_rgba(c) for c in v]
  for c in v:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def validate_image(img, name):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: Invalid RGB {(r,g,b)} (#{r:02x}{g:02x}{b:02x}) at"
            f" ({x},{y})"
        )


def make_necklace():
  # 16x16 grid:
  # Large dark violet leaf lying flat (with 3/4 front lip depth and veins),
  # clear ring of bright pale-blue dew beads, gold thorn clasp at back,
  # large teardrop pendant at front.
  cmap = {
      ".": (0, 0, 0, 0),
      "s": R["kuro"][0],  # contact shadow #14121f
      "o": R["ink"][0],  # leaf outline / deepest edge #1a1226
      "d": R["ink"][1],  # leaf lower/right shadow #2b203f
      "m": R["ink"][2],  # leaf main body #3d2f52
      "l": R["concrete"][1],  # leaf upper-left lit plane #544c68
      "h": R["concrete"][2],  # leaf ridge/vein highlight #706a80
      "y": R["yellow"][1],  # gold thorn clasp shadow #7a5420
      "g": R["yellow"][3],  # gold thorn clasp mid #d4ac38
      "G": R["yellow"][5],  # gold thorn clasp bright tip #f8eca0
      "b": R["glass"][1],  # bead shadow #162a4a
      "B": R["glass"][3],  # bead mid-dark #346a86
      "c": R["glass"][4],  # bead mid-bright #5490a8
      "C": R["glass"][5],  # bead bright pale blue #86b8c8
      "W": R["glass"][6],  # bead specular highlight #c4e0e4
      "F": R["white"][6],  # teardrop top glint #fcfaf4
  }

  grid = [
      "......oooo......",
      "....oolhyGdo....",
      "..oolllgGygmdo..",
      ".ollhWCbmmbCWdo.",
      ".olhCWbmmmmbWCdo",
      "olllBbmlhmlmbBdo",
      "ollCWbmmhmmmmWCd",
      "olhWbmlmhmmdmbWd",
      "ollBbmmmhmdmmbBd",
      ".olCWbmmhmmmbWCd",
      ".odlBbmmFmmmbBdo",
      "..odmCWbWWbWCdo.",
      "...oddmWCCWmdos.",
      "....osodCCdosss.",
      "......sobbos....",
      ".......ssss.....",
  ]

  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      px[x, y] = cmap[ch]
  return img


def make_quilt():
  # 32x16 grid:
  # Rectangular quilt lying flat in 3/4 top-down view (rows 1..11 top plane,
  # rows 12..14 front thickness & contact shadow).
  # 4x2 grid of rose (pink) and lilac (pavement/concrete violet) petal patches,
  # stitched with pale grass (straw/moss), with bottom-right corner folded back
  # to expose a soft white lining and showing the folded flap on top.
  cmap = {
      ".": (0, 0, 0, 0),
      "s": R["ink"][0],  # contact shadow #1a1226
      "o": R["pink"][0],  # rose dark outline #3c1c38
      "r": R["pink"][1],  # rose front edge / deep shadow #6a3050
      "R": R["pink"][2],  # rose body dark #984c6a
      "p": R["pink"][3],  # rose body mid #c47088
      "P": R["pink"][4],  # rose highlight #e09aa8
      "F": R["pink"][5],  # rose specular #f4c8cc
      "u": R["pavement"][0],  # lilac dark outline #2a2640
      "v": R["pavement"][1],  # lilac front edge / deep shadow #403a56
      "V": R["pavement"][2],  # lilac body dark #5a546c
      "l": R["pavement"][3],  # lilac body mid #767084
      "L": R["pavement"][4],  # lilac highlight #948e98
      "M": R["pavement"][5],  # lilac bright highlight #b2aca8
      "t": R["straw"][2],  # pale grass stitch shadow #857644
      "T": R["straw"][4],  # pale grass stitch mid #cabe7c
      "S": R["straw"][5],  # pale grass stitch bright #e4dca4
      "w": R["white"][1],  # white lining outline/shadow #9490a4
      "d": R["white"][3],  # white lining mid #d0ccd4
      "W": R["white"][5],  # white lining soft bright #f2eeea
      "B": R["white"][6],  # white lining peak highlight #fcfaf4
  }

  grid = [
      "................................",
      "..oooooouuuuuuoooooouuuuuuoooo..",
      ".oFPPPPosMLLLuFPPPPosMLLLuFPPPo.",
      ".oPpppRtVlllVuPpppRtVlllVuPppRo.",
      ".oPppRRoVllVVuPppRRoVllVVuPppRo.",
      ".orRRrrotVVvvorRRrrotVVvvorRRro.",
      ".uStStStStStStStStStStStStStStu.",
      ".uMLLLVtFPPPPosMLLLuFPPPPwBWWBo.",
      ".uLlllVuPpppRtVlllVuPpppRwWWddo.",
      ".uLllVVuPppRRoVllVVuPppRwWdddo..",
      ".uvVVvvotRRrrotVVvvorRRwWdddo...",
      ".uuuuuuooooooouuuuuuooowdddo....",
      ".svvvvvTrrrrrTvvvvvvTrrrddos....",
      "..svvvvtrrrrrtvvvvvvtrrrdos.....",
      "...sssssssssssssssssssssss......",
      "................................",
  ]

  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      px[x, y] = cmap[ch]
  return img


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-fairy-dew-necklace": (make_necklace(), (16, 16)),
      "fa-fairy-petal-quilt": (make_quilt(), (32, 16)),
  }

  for name, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"{name}: Expected size {expected_size}, got {img.size}"
      )
    validate_image(img, name)
    img.save(os.path.join(out_dir, f"{name}.png"), "PNG")


if __name__ == "__main__":
  main()