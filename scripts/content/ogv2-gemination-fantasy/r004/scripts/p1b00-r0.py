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
for ramp in PALETTE.values():
  for c in ramp:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def get_c(ramp_name, idx):
  return hex_to_rgba(PALETTE[ramp_name][idx])


def validate_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in palette")
  img.save(path, "PNG")


def draw_grid(grid, cmap):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = cmap[ch]
  return img


def make_hare_tracks():
  cmap = {
      "0": get_c("coolwhite", 0),  # Darkest snow outline (#5c6480)
      "1": get_c("coolwhite", 1),  # Deep snow shadow (#8088a0)
      "2": get_c("coolwhite", 2),  # Mid snow shadow (#a4acbe)
      "3": get_c("coolwhite", 3),  # Light snow shadow (#c4cad6)
      "4": get_c("coolwhite", 4),  # Base snow (#dde2e8)
      "5": get_c("coolwhite", 5),  # Bright snow (#eef2f2)
      "W": get_c("white", 6),  # Sunlit peak snow (#fcfaf4)
      "B": get_c("blue", 1),  # Deep pit blue shadow (#1c3068)
      "b": get_c("blue", 2),  # Mid pit blue shadow (#2c4c90)
      "c": get_c("blue", 3),  # Soft blue inner slope (#4470b0)
      "l": get_c("blue", 4),  # Light blue snow tint (#6c98cc)
      "s": get_c("blue", 5),  # Rim frost blue (#a0c0e0)
  }
  grid = [
      "..000000000.....",
      ".05WWWW55440....",
      "05WWs445W5430...",
      "0W5Bbc45s44320..",
      "0W5bc34Bbc4420..",
      "054csl4bc34320..",
      "044l5W4csl4310..",
      "04445s4l5W4210..",
      "045s4444543210..",
      "05Bbc44443320...",
      "05cl445s43210...",
      "04lW54Bbc3210...",
      "044544cl4320....",
      "034444lW4310....",
      ".022334432100...",
      "..001122211440..",
      "...045WWWW55430.",
      "..05WW5s445W5420",
      "..0W54Bbc45s4320",
      "..0W54bc34Bbc320",
      "..0544csl4bc3310",
      "..0444l5W4csl210",
      "..045445s4l5W210",
      "..05s44444454210",
      "..0Bbc445s43320.",
      "..0cl444Bbc3210.",
      "..0lW544cl43210.",
      "..045434lW4320..",
      "..033322343210..",
      "...02211222110..",
      "....011001110...",
      ".....00..000....",
  ]
  return draw_grid(grid, cmap)


def make_ice_saw():
  cmap = {
      # Beech wood handle (cedar ramp)
      "c": get_c("cedar", 0),  # Darkest wood outline (#3b2634)
      "d": get_c("cedar", 1),  # Deep wood shadow (#5a3b38)
      "e": get_c("cedar", 2),  # Mid-dark wood (#7a543e)
      "f": get_c("cedar", 3),  # Mid wood (#9a7048)
      "g": get_c("cedar", 4),  # Light wood (#b88e5c)
      "h": get_c("cedar", 5),  # Highlight wood (#d2ac78)
      "i": get_c("cedar", 6),  # Specular top bevel (#e6c898)
      # Blue-steel blade & mount (tile + steel ramps)
      "t": get_c("tile", 0),  # Darkest blue-steel outline (#1e2440)
      "u": get_c("tile", 1),  # Deep blue-steel shadow (#2c3858)
      "v": get_c("tile", 2),  # Mid-dark blue-steel (#3e5070)
      "w": get_c("tile", 3),  # Mid blue-steel (#546a88)
      "x": get_c("tile", 4),  # Light blue-steel (#7088a0)
      "y": get_c("tile", 5),  # Highlight blue-steel (#92a8b8)
      "z": get_c("tile", 6),  # Bright tooth tip / bevel (#b8c8d0)
      "S": get_c("steel", 6),  # Specular steel glint (#cdd2d0)
      # Packed snow mound (coolwhite + white + blue shadow)
      "0": get_c("coolwhite", 0),  # Snow outline (#5c6480)
      "1": get_c("coolwhite", 1),  # Snow dark shadow (#8088a0)
      "2": get_c("coolwhite", 2),  # Snow mid shadow (#a4acbe)
      "3": get_c("coolwhite", 3),  # Snow light shadow (#c4cad6)
      "4": get_c("coolwhite", 4),  # Snow base (#dde2e8)
      "5": get_c("coolwhite", 5),  # Snow bright (#eef2f2)
      "W": get_c("white", 6),  # Snow peak highlight (#fcfaf4)
      "B": get_c("blue", 1),  # Deep cut crevice in snow (#1c3068)
      "b": get_c("blue", 2),  # Blue contact shadow (#2c4c90)
      "l": get_c("blue", 4),  # Ice blue tint (#6c98cc)
  }
  grid = [
      "...cccccccccc...",
      "..chiiiiiiiigc..",
      ".ciihggggggfgec.",
      ".cihfcccccceddc.",
      ".chfc..cc..cedc.",
      ".chfc.cggc.cedc.",
      ".cgfchiiiihec4c.",
      "..cgefgffedc43c.",
      "...ccedddcc320..",
      ".....cttttc20...",
      ".....tSyyxt0....",
      ".....tyxwwt.....",
      "....ttzxxvt.....",
      "...tSzyxwvut....",
      "....ttxwvvut....",
      "...tSzyxwvut....",
      "....ttxwvvut....",
      "...tSzyxwvut....",
      "....ttxwvvut....",
      "...tSzyxwvut....",
      "....ttxwvvut....",
      "...tSzyxwvut0...",
      "..04ttxwvvut40..",
      ".05W4tSzyxvt540.",
      "05WW54ttxwvbl430",
      "0WW554BbbtBb3320",
      "0W54444lbbbl3210",
      "0544333344332210",
      "0433222222221110",
      ".02211111111110.",
      "..001111111100..",
      "....00000000....",
  ]
  return draw_grid(grid, cmap)


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  tracks_img = make_hare_tracks()
  validate_and_save(
      tracks_img, os.path.join(out_dir, "fa-winter-hare-tracks.png")
  )

  saw_img = make_ice_saw()
  validate_and_save(saw_img, os.path.join(out_dir, "fa-winter-ice-saw.png"))


if __name__ == "__main__":
  main()