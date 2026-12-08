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


ALLOWED_COLORS = set()
for ramp in PALETTE.values():
  for c in ramp:
    ALLOWED_COLORS.add(hex_to_rgba(c)[:3])


def draw_carrion_bloom():
  # Legend mapping single characters to palette colors:
  # . : transparent
  # s, S, e, E : soil[0], soil[1], soil[2], soil[3] (soil patch and contact shadow)
  # m, M, L : moss[1], moss[2], moss[3] (small decay moss tendrils around soil)
  # 0, 1, 2, 3, 4, 5 : maple[0..5] (liver-red fleshy petals, outline to bright highlight)
  # b, B : brick[3], brick[4] (warm fleshy ridges / torn wound interior)
  # c, C, w, W : cream[2], cream[3], cream[4], cream[5] (broad cream blotches & warts)
  # k, K, g, G, h : kuro[0..4] (raised black throat chimney & interior depth)
  # y, Y : yellow[3], yellow[4] (carrion inner spadix nodules inside throat)

  COLOR_MAP = {
      ".": (0, 0, 0, 0),
      "s": hex_to_rgba(PALETTE["soil"][0]),
      "S": hex_to_rgba(PALETTE["soil"][1]),
      "e": hex_to_rgba(PALETTE["soil"][2]),
      "E": hex_to_rgba(PALETTE["soil"][3]),
      "m": hex_to_rgba(PALETTE["moss"][1]),
      "M": hex_to_rgba(PALETTE["moss"][2]),
      "L": hex_to_rgba(PALETTE["moss"][3]),
      "0": hex_to_rgba(PALETTE["maple"][0]),
      "1": hex_to_rgba(PALETTE["maple"][1]),
      "2": hex_to_rgba(PALETTE["maple"][2]),
      "3": hex_to_rgba(PALETTE["maple"][3]),
      "4": hex_to_rgba(PALETTE["maple"][4]),
      "5": hex_to_rgba(PALETTE["maple"][5]),
      "b": hex_to_rgba(PALETTE["brick"][3]),
      "B": hex_to_rgba(PALETTE["brick"][4]),
      "c": hex_to_rgba(PALETTE["cream"][2]),
      "C": hex_to_rgba(PALETTE["cream"][3]),
      "w": hex_to_rgba(PALETTE["cream"][4]),
      "W": hex_to_rgba(PALETTE["cream"][5]),
      "k": hex_to_rgba(PALETTE["kuro"][0]),
      "K": hex_to_rgba(PALETTE["kuro"][1]),
      "g": hex_to_rgba(PALETTE["kuro"][2]),
      "G": hex_to_rgba(PALETTE["kuro"][3]),
      "h": hex_to_rgba(PALETTE["kuro"][4]),
      "y": hex_to_rgba(PALETTE["yellow"][3]),
      "Y": hex_to_rgba(PALETTE["yellow"][4]),
  }

  # 32x32 strict pixel grid
  GRID = [
      "............00000000............",  # 00: Top petal tip
      ".........00034454332000.........",  # 01: Top petal upper highlight
      "........0344wWWw433Ccc20........",  # 02: Top petal cream blotches
      ".......034wWWWWw33CwwwC20.......",  # 03
      "....sS.034wWWCw322CwWWc20.Ss....",  # 04
      "..sSe000233CCc32112CCC211000es..",  # 05: Side upper petals emerge
      ".sSe0344022332211112221103320Ss.",  # 06
      ".Se03454301221kKKKKk1110343210s.",  # 07: Raised black throat top rim
      "sE034wWW43011kghGGgkK1023Cww310s",  # 08: Throat rim highlight (top-left lit)
      "Se04wWWWW420kghkknnkkK02CwwwC20S",  # 09: Deep black throat opening
      "e034wWWCW32kghkkkkYykKk12CwWc210",  # 10: Inner carrion spadix glints
      "e033cCCc321kgkkkkYyykkK122cCc210",  # 11: Deep black throat well
      "S0233223321kKkkkkkykkkK112222210",  # 12
      "s023Cwwc2211kghGGgggKKk122Cwc210",  # 13: Lower lip of throat rim
      "s012CwwC2111kKggGGGgKKk12Cwww210",  # 14: Front wall of raised throat
      ".s012cc211011kKKKKKKKk1012CCc10s",  # 15: Throat vertical ribbed wall
      ".s001111103211kkKKKKk1120111100s",  # 16: Throat base sits in petal folds
      ".sSe0000034321100000112320000eS.",  # 17: Mid-section petal junctions
      "sSe034432344320233320233212320Es",  # 18: Lower-left & front petals
      "Se034wWW4334303445432023212C210S",  # 19: Left & nearest front petal tops
      "e034wWWWW3232034wWWw3201211cC10s",  # 20: Cream blotches on front petals
      "e023cWWWC212103wWWWWc2101112210s",  # 21
      "S0122CCC2111023wWWWC3211011110s.",  # 22
      "s00112221100023cCCC322bB20000s..",  # 23: Nearest petal with flesh ridge
      ".ss0011100sS023322232bBB310sSs..",  # 24: Left petal thick front edge
      "..ssS000sSeE012Cwwc21bB20120es..",  # 25: Torn fleshy notch on nearest petal
      "...sssssSeEm012CwwC2100s01b10s..",  # 26: Jagged tear gap exposing soil
      "........sSeM0112cc210sS.s0110s..",  # 27: Severed right fleshy lobe
      ".........sSe001122110Ss..s000s..",  # 28: Thick 3/4 front fleshy rim
      "..........sSe00011000s....sss...",  # 29: Bottom-most outline & shadow
      "...........sSeeS00Sss...........",  # 30: Soil & contact shadow base
      ".............ssssss.............",  # 31
  ]

  # Fix character 'n' in row 09 to 'k' (kuro[0])
  GRID[9] = "Se04wWWWW420kghkkkkkkK02CwwwC20S"

  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  pixels = img.load()

  for y in range(32):
    row = GRID[y]
    assert len(row) == 32, f"Row {y} has length {len(row)}"
    for x in range(32):
      ch = row[x]
      pixels[x, y] = COLOR_MAP[ch]

  return img


def verify_sprite(img, sprite_id):
  if img.size != (32, 32):
    raise ValueError(f"{sprite_id}: Expected 32x32, got {img.size}")
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")

  pixels = img.load()
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = pixels[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_COLORS:
        raise ValueError(
            f"{sprite_id}: Color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprite_id = "fa-carrion-bloom"
  img = draw_carrion_bloom()
  verify_sprite(img, sprite_id)
  img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
  main()