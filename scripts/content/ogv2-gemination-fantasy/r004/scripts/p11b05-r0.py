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


def hex_to_rgba(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp in PALETTE.values():
  for c in ramp:
    rgba = hex_to_rgba(c)
    ALLOWED_RGB.add(rgba[:3])


def render_grid(grid, cmap):
  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = hex_to_rgba(cmap[ch])
  return img


def validate_image(img, name):
  if img.size != (16, 16):
    raise ValueError(f"{name}: invalid size {img.size}")
  px = img.load()
  for y in range(16):
    for x in range(16):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_sailmakers_palm():
  # Wide tan leather palm strap lying flat in 3/4 view with an obvious open thumb hole on the left,
  # a round dimpled dark iron disc mounted on the right face, and a long sail needle with cream thread tucked across the front.
  cmap = {
      "s": PALETTE["ink"][0],  # contact shadow
      "0": PALETTE["cedar"][0],  # leather outline (#3b2634)
      "1": PALETTE["cedar"][1],  # leather deep shadow / inner rim (#5a3b38)
      "2": PALETTE["cedar"][2],  # leather front face shadow (#7a543e)
      "3": PALETTE["cedar"][3],  # leather midtone (#9a7048)
      "4": PALETTE["cedar"][4],  # leather upper plane (#b88e5c)
      "5": PALETTE["cedar"][5],  # leather top-left highlight (#d2ac78)
      "6": PALETTE["cedar"][6],  # leather stitching accent (#e6c898)
      "i": PALETTE["kuro"][0],  # iron disc outline & deep dimple (#14121f)
      "j": PALETTE["kuro"][1],  # iron dark (#201e30)
      "k": PALETTE["kuro"][2],  # iron mid-dark (#2f2e42)
      "l": PALETTE["kuro"][4],  # iron mid-light (#575a6c)
      "m": PALETTE["kuro"][5],  # iron rim light (#727685)
      "n": PALETTE["steel"][0],  # needle outline (#1c1c2c)
      "o": PALETTE["steel"][3],  # needle shaft dark (#646874)
      "p": PALETTE["steel"][5],  # needle shaft bright (#a8aeb0)
      "q": PALETTE["steel"][6],  # needle specular tip (#cdd2d0)
      "t": PALETTE["cream"][1],  # thread shadow (#857466)
      "u": PALETTE["cream"][4],  # thread mid (#e4d6a8)
      "v": PALETTE["cream"][6],  # thread highlight (#faf3dc)
  }
  grid = [
      "................",
      "...000000000....",
      "..05554444430...",
      ".05500044iiiii0.",
      ".0501110iimlkji0",
      ".040...04ilkiki0",
      ".040...04ikjkji0",
      ".04300044iiiii30",
      ".033633344333320",
      "..0222622222210.",
      ".nn0111111110s..",
      "nqpppooonnnnss..",
      ".nnnnnnnnnuvut..",
      "..ssssssss.tuut.",
      "............tt..",
      "................",
  ]
  return render_grid(grid, cmap)


def draw_lead_line():
  # Loose concentric coil of cream rope lying flat in 3/4 view with inner hole,
  # a long tapered grey octagonal sounding lead lying diagonally across it with a hollow tallow dimple at the near end,
  # and two red bunting depth tags tied along the upper rope loops.
  cmap = {
      "s": PALETTE["ink"][0],  # contact shadow (#1a1226)
      "0": PALETTE["cream"][0],  # rope outline (#5e4f5c)
      "1": PALETTE["cream"][1],  # rope underside / inner groove (#857466)
      "2": PALETTE["cream"][2],  # rope shadow (#ab9a78)
      "3": PALETTE["cream"][3],  # rope midtone (#cdbd92)
      "4": PALETTE["cream"][4],  # rope lit loop (#e4d6a8)
      "5": PALETTE["cream"][5],  # rope bright top (#f2e8c4)
      "6": PALETTE["cream"][6],  # rope peak highlight (#faf3dc)
      "r": PALETTE["red"][0],  # red tag outline (#3a1030)
      "R": PALETTE["red"][2],  # red tag shadow (#8e2a30)
      "M": PALETTE["red"][3],  # red tag mid (#b84434)
      "L": PALETTE["red"][4],  # red tag highlight (#d86a44)
      "a": PALETTE["steel"][0],  # lead weight outline & hollow dimple (#1c1c2c)
      "b": PALETTE["steel"][1],  # lead dark bottom face (#30303f)
      "c": PALETTE["steel"][2],  # lead shadow face (#484a58)
      "d": PALETTE["steel"][3],  # lead mid face (#646874)
      "e": PALETTE["steel"][4],  # lead top face (#848a92)
      "f": PALETTE["steel"][5],  # lead ridge highlight (#a8aeb0)
      "g": PALETTE["steel"][6],  # lead bright bevel (#cdd2d0)
  }
  grid = [
      "................",
      "...rr...000rr...",
      "..rLMr00554rLMr.",
      "..rR05651144rR0.",
      "..0551104431430.",
      ".054144300143130",
      ".051430a11013120",
      ".04130afda013120",
      ".04123afeda32120",
      ".031214afedba110",
      "..02231aafedba0.",
      "...01123aafecba.",
      "....00122aafbcaa",
      "......0000abcaas",
      "..........sssss.",
      "................",
  ]
  return render_grid(grid, cmap)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-pirate-sailmakers-palm": draw_sailmakers_palm(),
      "fa-pirate-lead-line": draw_lead_line(),
  }

  for sprite_id, img in sprites.items():
    validate_image(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
  main()