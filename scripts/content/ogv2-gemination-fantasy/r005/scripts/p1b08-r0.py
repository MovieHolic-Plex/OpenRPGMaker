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
for r_name, hex_list in PALETTE.items():
  RAMP[r_name] = [hex_to_rgba(h) for h in hex_list]
  for h in hex_list:
    rgba = hex_to_rgba(h)
    ALLOWED_RGB.add(rgba[:3])


def render_grid(grid, char_map):
  h = len(grid)
  w = len(grid[0])
  img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    if len(row) != w:
      raise ValueError(f"Row {y} length {len(row)} != {w}")
    for x, ch in enumerate(row):
      if ch != ".":
        px[x, y] = char_map[ch]
  return img


def make_seven_league_boots():
  # 32x32 px: Two oversized plum boots stand heel to heel,
  # broad folded cuffs open at top (clear 3/4 top opening plane),
  # gold upturned toes pointing left and right.
  c_map = {
      "S": RAMP["ink"][0],  # contact shadow dark
      "s": RAMP["ink"][1],  # contact shadow soft
      "P": RAMP["pink"][0],  # plum dark outline
      "p": RAMP["pink"][1],  # plum deep shadow / inner pit
      "m": RAMP["pink"][2],  # plum mid-tone leather
      "l": RAMP["pink"][3],  # plum lit leather
      "h": RAMP["pink"][4],  # plum top highlight
      "f": RAMP["pink"][5],  # plum bright rim
      "G": RAMP["yellow"][0],  # gold outline
      "g": RAMP["yellow"][1],  # gold dark shade
      "y": RAMP["yellow"][2],  # gold mid
      "Y": RAMP["yellow"][3],  # gold bright
      "E": RAMP["yellow"][4],  # gold highlight
      "W": RAMP["yellow"][5],  # gold specular tip
      "D": RAMP["darkwood"][0],  # sole outline
      "d": RAMP["darkwood"][2],  # sole dark
      "w": RAMP["darkwood"][4],  # sole mid
  }
  grid = [
      "................................",
      "................................",
      "......PPPPPPPP....PPPPPPPP......",
      ".....PllhhhhllP..PllhhhhllP.....",
      "....PlfPPPPPPmP..PlfPPPPPPmP....",
      "....PhPppppppPP..PhPppppppPP....",
      "....PlPppppppP....PlPppppppP....",
      "....PmPPPPPPPP....PmPPPPPPPP....",
      "....PllllllllP....PllllmmmmP....",
      "....PlfffffflP....PlffllllmP....",
      "....PllllllllP....PllllmmmmP....",
      "....PmmmmmmmmP....PmmmmppppP....",
      "....GGGGGGGGGG....GGGGGGGGGG....",
      ".....PEYYYYYgP....PEYYYYYgP.....",
      ".....PppppppmP....PpppppppP.....",
      ".....PllmmmmPP....PllmmpppP.....",
      "..GG.PllmmmmP......PllmmppP.GG..",
      ".GYYGPlllmmmP......PllmmmpPGYYG.",
      ".GWWYPllllmmP......PllmmmpPYWWG.",
      ".GEYYGllllmmP......PllmmmpPYYEG.",
      ".GGyYGllllmmP......PllmmmpPYyGG.",
      "..GyyGlllmmmP......PllmmmpPyyG..",
      "..GygGllmmmmP......PllmmmppgyG..",
      "...GggmmmmmmP......PmmmmpppggG..",
      "....GGGGmmmmP......PmmmppppGG...",
      ".....DDDDDDDD......DDDDDDDD.....",
      ".....Dwwddddd......dddddwwD.....",
      "....sDDDDDDDDssssssDDDDDDDDs....",
      "...sSSSSSSSSSSSSSSSSSSSSSSSSs...",
      "....ssssssssssssssssssssssss....",
      "................................",
      "................................",
  ]
  return render_grid(grid, c_map)


def make_sleeping_carpet_roll():
  # 32x16 px: A teal flying carpet curled like a sleeping cat in 3/4 view,
  # left end tucked into the spiral roll, right end forming a thick gold-tasseled tail on the floor.
  c_map = {
      "S": RAMP["ink"][0],  # contact shadow dark
      "s": RAMP["ink"][1],  # contact shadow soft
      "T": RAMP["teal"][0],  # teal dark outline
      "t": RAMP["teal"][1],  # teal deep shadow / spiral crease
      "m": RAMP["teal"][2],  # teal mid
      "l": RAMP["teal"][3],  # teal lit top
      "h": RAMP["teal"][4],  # teal bright highlight
      "f": RAMP["teal"][5],  # teal specular
      "G": RAMP["yellow"][0],  # gold outline
      "g": RAMP["yellow"][1],  # gold shadow
      "y": RAMP["yellow"][2],  # gold mid
      "Y": RAMP["yellow"][3],  # gold bright
      "E": RAMP["yellow"][4],  # gold highlight
      "W": RAMP["yellow"][5],  # gold specular
      "R": RAMP["red"][1],  # crimson weave accent shadow
      "r": RAMP["red"][3],  # crimson weave accent lit
  }
  grid = [
      "................................",
      "......TTTTTTTTTTTT..............",
      "....TTlhhhhhhhhhllTT............",
      "...TlhffffhhhhhhhlllT...........",
      "..TlhffEyyyyEhhhhhllmT..........",
      "..TlhfYTTTTTTyhhhhllmmT.........",
      ".TlhhYTrrrrrrTyhhhllmmtT........",
      ".TlhETrmmmmmmrTyyhllmmtT..GGGG..",
      ".TlmYTmTTTTTTmrRRtllmmtTTGYYYYG.",
      ".TlmmTmtlllltmTTTmmlmmtTGYWWWWYG",
      "..TmmTmlhhhhllmmmmmmmtTGGYEEEEYG",
      "..TttTmllGGGGGGGGGGGGGGGgYYYYyGG",
      "...TTtmmmGYYYYYYYYYYYYYygGGGGGG.",
      "...sTTTTTGGGGGGGGGGGGGGGGSSSSs..",
      "....sSSSSSSSSSSSSSSSSSSSSSSss...",
      "......ssssssssssssssssssss......",
  ]
  return render_grid(grid, c_map)


def make_walking_broom():
  # 16x32 px: A crooked chestnut broom balancing on two squat red boots
  # protruding from its flared straw skirt, wide red binding across the front,
  # 3/4 top-down perspective showing top planes of knob, straw crown, binding & boot toes.
  c_map = {
      "S": RAMP["ink"][0],  # contact shadow dark
      "s": RAMP["ink"][1],  # contact shadow soft
      "W": RAMP["wood"][0],  # chestnut wood outline
      "w": RAMP["wood"][2],  # chestnut wood dark
      "c": RAMP["wood"][3],  # chestnut wood mid
      "C": RAMP["wood"][4],  # chestnut wood lit
      "H": RAMP["wood"][5],  # chestnut wood highlight
      "K": RAMP["wood"][6],  # chestnut top plane highlight
      "B": RAMP["straw"][0],  # straw outline
      "b": RAMP["straw"][1],  # straw dark
      "n": RAMP["straw"][2],  # straw mid
      "N": RAMP["straw"][3],  # straw lit
      "A": RAMP["straw"][4],  # straw bright
      "L": RAMP["straw"][5],  # straw top specular
      "R": RAMP["red"][0],  # red outline (binding & boots)
      "r": RAMP["red"][1],  # red dark shade
      "d": RAMP["red"][2],  # red mid
      "D": RAMP["red"][3],  # red bright
      "P": RAMP["red"][4],  # red highlight
      "F": RAMP["red"][5],  # red top specular
      "G": RAMP["yellow"][0],  # gold clasp outline
      "Y": RAMP["yellow"][3],  # gold clasp lit
      "E": RAMP["yellow"][4],  # gold clasp highlight
  }
  grid = [
      "......WWWW......",
      ".....WHKKHW.....",
      ".....WHCCcW.....",
      "......WCcW......",
      ".......WCcW.....",
      ".......WHCwW....",
      "........WCcW....",
      ".......WHCcW....",
      "......WHCcwW....",
      ".....WHCcwW.....",
      ".....WCcwW......",
      "....BBBBBBBB....",
      "...BLLAANNNbB...",
      "..BLAANNNNNnbB..",
      "..BNNNNnnnbbBB..",
      "..RRRRRRRRRRRR..",
      ".RFFPPDDDDdddrR.",
      ".RPPDDDGGEDDdrR.",
      ".RDDDddGYYGddrR.",
      "..RRRRRRRRRRRR..",
      "..BLAANnNnnnbB..",
      ".BLAAbNnbNnnnbB.",
      ".BAANnNnbNnbnbB.",
      "BBLANnNnbNnbnbBB",
      "BAnNnbNnbNnbnbbB",
      "BBBBBBBBBBBBBBBB",
      ".RRddRR..RRddRR.",
      "RFPDDdR..RFPDDdR",
      "RFFPDrR..RFFPDrR",
      "RDDDDdR..RDDDDdR",
      "sRRRRRRssRRRRRRs",
      ".sSSSSSSSSSSSSs.",
  ]
  return render_grid(grid, c_map)


def verify_sprite(img, expected_size, name):
  if img.size != expected_size:
    raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
  if img.mode != "RGBA":
    raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-seven-league-boots": (make_seven_league_boots(), (32, 32)),
      "fa-sleeping-carpet-roll": (make_sleeping_carpet_roll(), (32, 16)),
      "fa-walking-broom": (make_walking_broom(), (16, 32)),
  }

  for sp_id, (img, size) in sprites.items():
    verify_sprite(img, size, sp_id)
    out_path = os.path.join(out_dir, f"{sp_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()