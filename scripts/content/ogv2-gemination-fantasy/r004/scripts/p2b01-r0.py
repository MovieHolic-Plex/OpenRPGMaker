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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = set()
for ramp in P.values():
  for c in ramp:
    VALID_RGBS.add(c[:3])


def validate_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y}) in {path}")
  img.save(path, "PNG")


def render_grid(grid, cmap):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    if len(row) != w:
      raise ValueError(f"Row {y} length mismatch: {len(row)} != {w}")
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = cmap[ch]
  return img


def make_scrimshaw_tooth():
  # Curved ivory whale tooth resting on its flat cut base (bottom),
  # curved and tapering up-right to an amber tip at top-right.
  # 3/4 top-down view shows top-facing curved shoulder plane of the tooth,
  # and a broad polished front face with a black scrimshaw diving whale & waves.
  cmap = {
      # Ivory (cream ramp)
      "c": P["cream"][0],  # #5e4f5c outline
      "d": P["cream"][1],  # #857466 deep shadow / base edge
      "m": P["cream"][2],  # #ab9a78 mid shadow
      "n": P["cream"][3],  # #cdbd92 midtone
      "l": P["cream"][4],  # #e4d6a8 light polished face
      "h": P["cream"][5],  # #f2e8c4 top-left highlight plane
      "s": P["cream"][6],  # #faf3dc specular highlight
      # Amber tip (orange / yellow ramp)
      "o": P["orange"][0],  # #4a2028 amber dark outline
      "a": P["orange"][2],  # #a85420 dark amber
      "A": P["orange"][3],  # #d07a2c mid amber
      "y": P["orange"][4],  # #e8a448 bright amber
      "Y": P["orange"][5],  # #f6cc7c amber highlight
      # Scrimshaw black ink engraving & contact shadow
      "k": P["ink"][0],  # #1a1226 deep black scrimshaw ink
      "i": P["ink"][1],  # #2b203f subtle etched line / contact shadow
      "p": P["pavement"][0],  # #2a2640 soft outer contact shadow
  }

  # 16x16 grid:
  # Top-right curved amber tip (y=1..4), curving down to wide flat cut base at y=13..14 (x=3..11).
  # Top/left arched shoulder (3/4 top plane) is brightly lit ('s', 'h'),
  # front face ('l', 'n', 'm') shows a diving sperm whale (fluke at top-left, arched body,
  # blunt head diving down toward bottom-right wave lines).
  grid = [
      "................",  # 0
      ".........ooo....",  # 1: Amber tip start
      ".......ooYyAo...",  # 2: Amber tip curved horn point
      "......oYyaAao...",  # 3: Amber tip transition
      ".....chsyAao....",  # 4: Ivory shoulder meets amber tip
      "....chshlno.....",  # 5: Top-left lit plane + upper ivory
      "...chsshlmc.....",  # 6: Bright top-left ridge
      "..chshkklnc.....",  # 7: Whale tail flukes ('kk') at top of engraving
      "..chshlkllm.....",  # 8: Tail stock curving down
      "..chhlkkklnmc...",  # 9: Arched whale back ('kkk')
      "..chllkkkklnmc..",  # 10: Blunt sperm-whale head diving right ('kkkk')
      "..chlkkklklnmc..",  # 11: Whale head + lower jaw & eye detail
      "..chnlillilmdc..",  # 12: Scrimshaw ocean wave lines ('i') near base
      "..cdmllnnmmdcc..",  # 13: Flat cut root base rim (elliptical 3/4 base)
      "...pccccccccip..",  # 14: Base bottom outline + contact shadow
      "....ppppppppp...",  # 15: Soft ground contact shadow
  ]
  return render_grid(grid, cmap)


def make_biscuit_tin():
  # 16x16 open square tin holding two ochre ship biscuits (hardtack) with punched holes,
  # and its blue square lid leaning against the rust-speckled front/right.
  # 3/4 top-down view:
  # - Upper half (y=1..8): open top plane of the square metal tin with steel rim,
  #   dark interior, and two overlapping golden-ochre square/round ship biscuits
  #   with dark dock holes punched in them.
  # - Lower half (y=7..14): tin's front metal wall speckled with rust, with the
  #   blue painted square lid leaning against the front-right of the tin.
  cmap = {
      # Steel tin body
      "S": P["steel"][0],  # #1c1c2c steel outline
      "s": P["steel"][1],  # #30303f dark interior / deep shadow
      "d": P["steel"][2],  # #484a58 shadowed steel wall
      "m": P["steel"][3],  # #646874 mid steel wall
      "l": P["steel"][4],  # #848a92 light steel
      "h": P["steel"][5],  # #a8aeb0 bright steel rim
      "w": P["steel"][6],  # #cdd2d0 specular rim corner
      # Rust speckles (brick / floorwood / orange)
      "r": P["floorwood"][1],  # #5c3020 dark rust spot
      "R": P["floorwood"][2],  # #804818 warm rust speckle
      "o": P["orange"][2],  # #a85420 bright rust accent
      # Ochre ship biscuits (yellow / floorwood / cha)
      "b": P["yellow"][0],  # #4a3020 biscuit hole / dark edge
      "B": P["yellow"][1],  # #7a5420 biscuit crust shadow
      "c": P["yellow"][2],  # #aa8024 ochre midtone
      "C": P["yellow"][3],  # #d4ac38 golden ochre top
      "Y": P["yellow"][4],  # #ecd060 biscuit highlight
      # Blue painted lid leaning against front
      "N": P["blue"][0],  # #101a40 blue lid outline
      "u": P["blue"][1],  # #1c3068 dark blue lid shade
      "U": P["blue"][2],  # #2c4c90 mid blue lid face
      "L": P["blue"][3],  # #4470b0 lit blue lid face
      "H": P["blue"][4],  # #6c98cc blue lid top edge highlight
      "P": P["blue"][5],  # #a0c0e0 blue lid specular corner
      # Contact shadow
      "p": P["pavement"][0],  # #2a2640 contact shadow
  }

  # 16x16 grid:
  # y=1..7: Top opening of square tin (x=1..13) showing steel rim and two ochre biscuits inside:
  #   - Left biscuit (x=3..7, y=2..6) with punched dock holes ('b')
  #   - Right biscuit (x=8..11, y=3..6) with punched dock holes ('b')
  # y=7..13: Front face of tin (x=1..13) with rust speckles ('r', 'R', 'o') on left/top,
  #   and the blue lid (x=5..14, y=7..14) leaning at an angle against the front face.
  grid = [
      "................",  # 0
      ".SwhhhhhhhhlS...",  # 1: Back steel rim of open tin (top-left lit)
      ".SwsYYCcbssslS..",  # 2: Tin interior + top of left ochre biscuit
      ".ShsYbCcbCYcslS.",  # 3: Left biscuit (with holes 'b') + right biscuit top
      ".ShsCCbBcCbCslS.",  # 4: Two distinct ochre biscuits side-by-side with punched holes
      ".ShsBcccBcBbslS.",  # 5: Lower edge of biscuits inside tin
      ".SwhhhhhNPHHHHN.",  # 6: Front tin rim + top tilted edge of leaning blue lid
      ".SlmrRmmNPLLLLuN",  # 7: Rust-speckled tin front + blue lid top face
      ".SmRomdrNLLLLUuN",  # 8: Rust spots on tin left + blue lid with embossed center
      ".SmdmrddNLUuLUuN",  # 9: Tin front wall + blue lid handle/ridge detail
      ".SdrdddsNLUuuuUN",  # 10: Lower rust-speckled tin + leaning blue lid
      ".SssddssNuuuuuUN",  # 11: Tin bottom corner shadow + lower blue lid
      "..SSSSSSNuuuuuN.",  # 12: Tin bottom outline + blue lid bottom edge
      "...pppppNNNNNNp.",  # 13: Blue lid resting on ground + contact shadow
      "........ppppppp.",  # 14: Soft contact shadow under leaning lid
      "................",  # 15
  ]
  return render_grid(grid, cmap)


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-pirate-scrimshaw-tooth": make_scrimshaw_tooth(),
      "fa-pirate-biscuit-tin": make_biscuit_tin(),
  }

  for sprite_id, img in sprites.items():
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    validate_and_save(img, out_path)


if __name__ == "__main__":
  main()