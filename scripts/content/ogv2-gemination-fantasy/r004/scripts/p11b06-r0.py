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


def hex_to_rgb(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB_PALETTE = {
    name: [hex_to_rgb(c) for c in colors] for name, colors in PALETTE.items()
}
VALID_RGBS = {rgb for colors in RGB_PALETTE.values() for rgb in colors}


def verify_and_save(img, path):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y})")
  img.save(path, "PNG")


def draw_tide_pool():
  # Palette Legend for 32x32 pixel map:
  # '.' = transparent
  # 's' = ink[0] (soft opaque contact shadow around base)
  #
  # Rock Rim (kuro ramp - dark coastal basalt/rock, uneven organic clusters):
  # '0' = kuro[0] (darkest outline & deep crevices)
  # '1' = kuro[1] (deep shadow front face / wet base lip)
  # '2' = kuro[2] (lower front face / shaded rock side)
  # '3' = kuro[3] (mid-dark rock plane)
  # '4' = kuro[4] (mid rock top plane)
  # '5' = kuro[5] (lit top rock plane)
  # '6' = kuro[6] (bright top-left rock specular highlight)
  #
  # Moss / Algae patches on wet rock rim:
  # 'm' = moss[1] (dark wet moss)
  # 'M' = moss[2] (mid moss)
  # 'L' = moss[3] (lit moss highlight)
  #
  # Turquoise Tide Pool Water (teal + glass ramps):
  # 'w' = teal[0] (deep water edge under inner overhanging north rock lip)
  # 'T' = teal[1] (deep turquoise shelf)
  # 't' = teal[2] (mid-deep turquoise water)
  # 'u' = teal[3] (shallow bright turquoise water)
  # 'U' = teal[4] (sunlit shallow turquoise water)
  # 'B' = teal[5] (bright turquoise caustic / ripple highlight)
  # 'G' = glass[6] (sparkling water surface glint)
  #
  # Submerged Pebbles on pool bed:
  # 'p' = stone[1] (shaded pebble)
  # 'P' = stone[2] (lit pebble)
  # 'q' = tile[2]  (cool wet blue-grey pebble)
  #
  # Vermilion Starfish beneath the water surface (red + orange ramps):
  # 'r' = red[1] (dark submerged edge/shadow of starfish)
  # 'R' = red[3] (vermilion body base)
  # 'V' = red[4] (bright vermilion upper arms)
  # 'O' = orange[4] (warm sunlit center & raised arm nodes)
  #
  # Clinging Limpets on dark front rock lip & side boulders (cream + cha ramps):
  # 'c' = cha[1] (dark limpet base ring)
  # 'C' = cream[2] (shaded conical shell slope)
  # 'k' = cream[4] (mid conical shell)
  # 'K' = cream[6] (bright shell apex highlight)

  C = {
      ".": (0, 0, 0, 0),
      "s": RGB_PALETTE["ink"][0] + (255,),
      "0": RGB_PALETTE["kuro"][0] + (255,),
      "1": RGB_PALETTE["kuro"][1] + (255,),
      "2": RGB_PALETTE["kuro"][2] + (255,),
      "3": RGB_PALETTE["kuro"][3] + (255,),
      "4": RGB_PALETTE["kuro"][4] + (255,),
      "5": RGB_PALETTE["kuro"][5] + (255,),
      "6": RGB_PALETTE["kuro"][6] + (255,),
      "m": RGB_PALETTE["moss"][1] + (255,),
      "M": RGB_PALETTE["moss"][2] + (255,),
      "L": RGB_PALETTE["moss"][3] + (255,),
      "w": RGB_PALETTE["teal"][0] + (255,),
      "T": RGB_PALETTE["teal"][1] + (255,),
      "t": RGB_PALETTE["teal"][2] + (255,),
      "u": RGB_PALETTE["teal"][3] + (255,),
      "U": RGB_PALETTE["teal"][4] + (255,),
      "B": RGB_PALETTE["teal"][5] + (255,),
      "G": RGB_PALETTE["glass"][6] + (255,),
      "p": RGB_PALETTE["stone"][1] + (255,),
      "P": RGB_PALETTE["stone"][2] + (255,),
      "q": RGB_PALETTE["tile"][2] + (255,),
      "r": RGB_PALETTE["red"][1] + (255,),
      "R": RGB_PALETTE["red"][3] + (255,),
      "V": RGB_PALETTE["red"][4] + (255,),
      "O": RGB_PALETTE["orange"][4] + (255,),
      "c": RGB_PALETTE["cha"][1] + (255,),
      "C": RGB_PALETTE["cream"][2] + (255,),
      "k": RGB_PALETTE["cream"][4] + (255,),
      "K": RGB_PALETTE["cream"][6] + (255,),
  }

  # 32x32 grid: Lumpy, multi-lobed organic coastal rock rim (no straight edges or rectangular frame)
  # surrounding an irregular scalloped turquoise pool with a 5-armed vermilion starfish, submerged
  # pebbles, and conical limpets clinging to the dark front rock lip.
  grid = [
      "...........0000...00000.........",  # 00
      ".........0056650004554300.......",  # 01
      ".......00566554304565432100.....",  # 02
      ".....00565543210034432112320....",  # 03
      "....05665432110wT011100245420...",  # 04
      "...05654323431wTTT00wTw0344310..",  # 05
      "..05654320453wTTTTTwTTTw1232100.",  # 06
      "..0554310w231TTTTtuutTTTw0112320",  # 07
      ".0454320wTw00TTtuuUUuutTTw024430",  # 08
      ".034320wTTtTtuuUUUUBUuuutTw03430",  # 09
      "0455420TTtPpuuUUBGGGBUUuutTw1220",  # 10
      "056541wTtppuuUUUUBBBUVruutTT0110",  # 11
      "055431wTtuuuUUUUVruuVRrquutT0ML0",  # 12
      "034320wTtuuUUBUUVRRVROruuutT0mM0",  # 13
      "022110TTtuuUBGUuuROOORRuutTT0120",  # 14
      ".01230TTtuuUUUUuVRROOORVutTw0340",  # 15
      ".03540wTtuuqpUUUVRrrRVrruut02430",  # 16
      "0465410TTtupppUUUUruuVRuutT03420",  # 17
      "0554320wTTtuuUUUUUuuuRruut012210",  # 18
      "04432100wTTtuuUBBBUuuutttT024430",  # 19
      "033210440wTTtuuuUUUuuuqtTw035430",  # 20
      ".0210455400wTTtuuuuuppptT0244320",  # 21
      ".011034432100wTTTTttttTT01343210",  # 22
      "..0012332123200wTTTTTTw01343210s",  # 23
      "...02443213443100wwww0024432110s",  # 24
      "...0343210234321100001234321cC0.",  # 25
      "....0221cK01221123321122211cKC0s",  # 26
      "....s011cC01112344321111cKkcC10s",  # 27
      ".....s00002321233211cKk1cCCc10s.",  # 28
      "........s01221111111cCC101110ss.",  # 29
      ".........ss0011211001100s000ss..",  # 30
      "............ss0000ssssss........",  # 31
  ]

  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      px[x, y] = C[ch]
  return img


def main():
  if len(sys.argv) < 2:
    raise ValueError("Output directory argument required")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  img = draw_tide_pool()
  out_path = os.path.join(out_dir, "fa-pirate-tide-pool.png")
  verify_and_save(img, out_path)


if __name__ == "__main__":
  main()