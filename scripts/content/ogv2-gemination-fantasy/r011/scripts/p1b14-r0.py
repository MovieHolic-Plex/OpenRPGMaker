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
RAMP = {}
for r_name, cols in PALETTE.items():
  RAMP[r_name] = [hex_to_rgba(c) for c in cols]
  for c in cols:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def render_grid(grid, cmap):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    if len(row) != w:
      raise ValueError(f"Row {y} length {len(row)} != {w}")
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = cmap[ch]
  return img


def validate_image(img, name):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"{name}: Invalid color {(r,g,b)} at ({x},{y})")


def build_antler_shed():
  cmap = {
      "S": RAMP["foliage"][0],
      "g": RAMP["foliage"][1],
      "G": RAMP["foliage"][2],
      "l": RAMP["foliage"][3],
      "L": RAMP["foliage"][4],
      "M": RAMP["foliage"][5],
      "c": RAMP["cream"][0],
      "d": RAMP["cream"][1],
      "m": RAMP["cream"][2],
      "a": RAMP["cream"][3],
      "A": RAMP["cream"][4],
      "h": RAMP["cream"][5],
      "H": RAMP["cream"][6],
      "w": RAMP["wood"][0],
      "1": RAMP["wood"][1],
      "2": RAMP["wood"][2],
      "3": RAMP["wood"][3],
      "4": RAMP["wood"][4],
      "5": RAMP["wood"][5],
  }
  grid = [
      "........cc....cc....cc..........",
      ".......cHHc..cHHc..cHHc...cc....",
      "....cc.cHHhc.cHHhc.cHHhc.cHHc...",
      "...cHHccHHHcccHHHcccHHHcccHHhc..",
      "...cHHhHHHHHHHHhHHHHHHHHhHHHac..",
      "..ccHHHHHHHHhAAAAAhAAAAhHHHHac..",
      ".cHHhHHHHAAAAAAAAaAaaAAAAHHAdc..",
      ".cHAAHAAAAaAaaammmmmmmaaAAAmd...",
      ".cdAAaaaaammmddddddddddmmmadc...",
      "..cddddddddddcww45432ccddddc....",
      "...gLccccccccw45543321wccccgG...",
      "..gLGSSSSSSSSw45432321wSSSSGLg..",
      "...gSSSSSSSSSw33212111wSSSSSg...",
      "......gGSSSSSSw211111wSSSSGg....",
      "........gLGSSSSwwwwwwSSSLg......",
      "...........gGSSSSSSSSGg.........",
  ]
  return render_grid(grid, cmap)


def build_split_seedpod():
  cmap = {
      "s": RAMP["soil"][0],
      "y": RAMP["yellow"][0],
      "1": RAMP["yellow"][1],
      "2": RAMP["yellow"][2],
      "3": RAMP["yellow"][3],
      "4": RAMP["yellow"][4],
      "5": RAMP["yellow"][5],
      "t": RAMP["straw"][1],
      "T": RAMP["straw"][3],
      "f": RAMP["straw"][4],
      "F": RAMP["straw"][5],
      "r": RAMP["brick"][0],
      "b": RAMP["brick"][1],
      "B": RAMP["brick"][2],
      "c": RAMP["brick"][3],
      "C": RAMP["brick"][4],
      "p": RAMP["brick"][5],
      "P": RAMP["white"][6],
  }
  grid = [
      "........yyyyyyyyyyyyyyyy........",
      ".....yyy4445555555544433yyy.....",
      "...yy3444433322222233333322yy...",
      "..y344322111tttttttt111222211y..",
      ".y34321ttrrrtrrrrrrtrrrtt11211y.",
      "y3421trrCPccrrcCPccrrcCPcrrt111y",
      "y431trcPPccBrcPPccBrcPPccBcrt11y",
      "y321trccccBbrccccBbrccccBbbrt11y",
      ".y22trrbbbrTTrbbbrTTrbbbrrrt22y.",
      "..y33FFffffFFffffffFFffffFF22y..",
      "..sy344554433445544334443321ys..",
      "...sy2333332223333222222211ys...",
      "....syy222222112221111111yys....",
      ".....ssyyy111111111111yyss......",
      ".......sssyyyyyyyyyyyysss.......",
      "..........ssssssssssss..........",
  ]
  return render_grid(grid, cmap)


def build_windthrown_rootball():
  cmap = {
      "f": RAMP["foliage"][0],
      "g": RAMP["foliage"][1],
      "G": RAMP["foliage"][2],
      "l": RAMP["foliage"][3],
      "L": RAMP["foliage"][4],
      "M": RAMP["foliage"][5],
      "H": RAMP["foliage"][6],
      "w": RAMP["wood"][0],
      "1": RAMP["wood"][1],
      "2": RAMP["wood"][2],
      "3": RAMP["wood"][3],
      "4": RAMP["wood"][4],
      "5": RAMP["wood"][5],
      "6": RAMP["wood"][6],
      "s": RAMP["soil"][0],
      "d": RAMP["soil"][1],
      "D": RAMP["soil"][2],
      "e": RAMP["soil"][3],
      "E": RAMP["soil"][4],
  }
  grid = [
      "............ffffffffffffffff....................",
      ".........fffLLMHHHHHHHHHHMLLfff.................",
      ".......ffLMHHHHHHHHHHHHHHHHHHMLff...............",
      ".....ffLHHHHHHHMLLLLLLLLLMHHHHHHLff.............",
      "....fLHHHHMLLLLllllllllllLLLLLMHHHLf............",
      "...fLHHMLLllllGGGGGGGGGGGGllllLLMHHLLf..........",
      "...fHMLLllGGGGggggggggggggGGGGllLLMHHLf.........",
      "..fLMLllGGggggffffffffffffggggGGllLMHLf.........",
      "..fGLlGGggffww565wwssww564wwffggGGlLGgf.........",
      "..fGggffwwww45654wsddsw45543wwwwffggGgf.........",
      "..ffww56543w4554wseddesw4543w344wwffff..........",
      "...w5654321w3443wdeEEedw3432w23321w.............",
      "...w45432w1w343wsdeEEedsw332w1w2321wwwwwwwwww...",
      "..w4543wddww232wdddeeeddw231wwdww21w455555543ww.",
      "..w343wdEEedw232wsddddsw232wdeEdw21w56666665543w",
      "..w332wdeeedw3432wwwwww2343wdeedw21w45554444443w",
      ".w4432wsdddsw45543344334554wsddsw22w34433333332w",
      ".w3321wwwwwww34555555555432wwwwww21w23332222221w",
      ".w221wdeEdw32w234455544321w23wdeEdw1w2221111112w",
      "..wwwdeEEedw33w1233443211w33wdeEEedww111111111w.",
      "...swdeeeedw443w11222211w344wdeeeedwsssssssswww.",
      "...sswddddsw4543wwwwwwww3454wsddddwss...........",
      "..sw44wwwwww34543wdeedw34543wwwwww33ws..........",
      "..w55432wdeedw343wddddw343wdeedw23443w..........",
      ".w45431wsddddsw332wwww233wsddddsw13432w.........",
      ".w3321wsswwwwww3432ss2343wwwwwwssw1221w.........",
      "..wwwsssss..w45432ssss23454w..ssssswww..........",
      "....ssss...w45431wssssw13454w...ssss............",
      "...........w3321wssssssw1233w...................",
      "............wwwwsssssssswwww....................",
      "..............ssssssssssss......................",
      "................................................",
  ]
  return render_grid(grid, cmap)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-antler-shed": (build_antler_shed(), (32, 16)),
      "fa-split-seedpod": (build_split_seedpod(), (32, 16)),
      "fa-windthrown-rootball": (build_windthrown_rootball(), (48, 32)),
  }

  for s_id, (img, expected_size) in sprites.items():
    if img.size != expected_size:
      raise ValueError(
          f"{s_id}: size {img.size} != expected {expected_size}"
      )
    validate_image(img, s_id)
    out_path = os.path.join(out_dir, f"{s_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()