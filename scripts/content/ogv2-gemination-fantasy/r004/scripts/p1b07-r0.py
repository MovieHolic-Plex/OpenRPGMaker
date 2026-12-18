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


def render_grid(grid, cmap, expected_w, expected_h):
  assert (
      len(grid) == expected_h
  ), f"Height mismatch: {len(grid)} != {expected_h}"
  img = Image.new("RGBA", (expected_w, expected_h), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    assert (
        len(row) == expected_w
    ), f"Row {y} width mismatch: {len(row)} != {expected_w}"
    for x, ch in enumerate(row):
      if ch == ".":
        px[x, y] = (0, 0, 0, 0)
      else:
        px[x, y] = hex_to_rgba(cmap[ch])
  return img


def validate_image(img, name):
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def build_sea_sponge():
  cmap = {
      "Y": PALETTE["yellow"][0],  # #4a3020 (sponge outline / deep cavity)
      "1": PALETTE["yellow"][1],  # #7a5420 (sponge deep shadow / bottom)
      "2": PALETTE["yellow"][2],  # #aa8024 (sponge mid-shadow)
      "3": PALETTE["yellow"][3],  # #d4ac38 (sponge mustard midtone)
      "4": PALETTE["yellow"][4],  # #ecd060 (sponge top plane / light)
      "5": PALETTE["yellow"][5],  # #f8eca0 (sponge top rim highlight)
      "o": PALETTE["orange"][1],  # #783420 (coarse deep orange pore / mouth)
      "p": PALETTE["orange"][2],  # #a85420 (coarse mid orange pore)
      "q": PALETTE["orange"][3],  # #d07a2c (warm orange pore edge)
      "A": PALETTE["asphalt"][0],  # #1c1a2c (wet shingle outline & shadow)
      "a": PALETTE["asphalt"][1],  # #2a2838 (wet shingle dark pebble)
      "b": PALETTE["asphalt"][2],  # #3a3848 (wet shingle mid pebble)
      "c": PALETTE["asphalt"][3],  # #4c4a5a (wet shingle light pebble)
      "d": PALETTE["asphalt"][4],  # #615f6e (wet shingle specular glint)
      "s": PALETTE["stone"][2],  # #6d6363 (warm brownish pebble)
      "t": PALETTE["stone"][3],  # #928484 (warm pebble highlight)
      "m": PALETTE["moss"][1],  # #3a4526 (damp seaweed fleck dark)
      "n": PALETTE["moss"][2],  # #566432 (damp seaweed fleck mid)
  }

  # 32x16 grid: three mustard-yellow sea sponges rising from wet shingle
  grid = [
      "............YYYYYYYY............",  # 0: Center sponge top outline
      "..........YY55444432YY..........",  # 1: Center rim top-left lit
      ".........Y54YoYYYY1Y32Y.........",  # 2: Center deep oval mouth
      "....YYYYY.Y44YYYYoo332Y.........",  # 3: Left sponge starts, center mouth base
      "..YY55432Y.YY54443322Y.YYYYYY...",  # 4: Left rim, center rim front, right top
      ".Y54YoYY22Y.Y43p33q21YY554432Y..",  # 5: Left mouth, center upper body, right rim
      ".Y44YYoY321Y.Y333o221Y54YoYY32Y.",  # 6: Left mouth base, center pores, right mouth
      ".YY54433221Y.Y4p332p1Y44YYoY321Y",  # 7: Left front rim, center pores, right rim
      "..Y43p33o21Y.Y33q2211YY54433221Y",  # 8: All 3 sponge fronts with orange pores
      ".AY33q32211YAY3o32p11Y.Y43p3o21Y",  # 9: Shingle starts behind sponges
      "AabY4p32o11YcdY32211YAbY3q32211Y",  # 10: Sponges rooted into wet pebbles
      "AbcaY32211YabA1YYYY1AccaY32o211Y",  # 11: Center sponge base + contact shadow
      "Acdba1YYYY1AtsbAAAAAbmna1YYYY1aA",  # 12: Left & right sponge bases + wet shingle
      ".AabAAbccdAAstAAbcdAAmnAAabcaAA.",  # 13: Shingle pebbles front face with glints
      "..AA..AAAA..AA..AAA..AA..AAAA...",  # 14: Lower shingle edge & contact shadows
      "................................",  # 15: Bottom margin
  ]
  return render_grid(grid, cmap, 32, 16)


def build_tide_pool():
  cmap = {
      "K": PALETTE["kuro"][0],  # #14121f (dark rock outline / contact shadow)
      "1": PALETTE["kuro"][1],  # #201e30 (rock deep shadow / front lip)
      "2": PALETTE["kuro"][2],  # #2f2e42 (rock dark face)
      "3": PALETTE["kuro"][3],  # #414257 (rock midtone)
      "4": PALETTE["kuro"][4],  # #575a6c (rock top plane light)
      "5": PALETTE["kuro"][5],  # #727685 (rock top highlight)
      "6": PALETTE["kuro"][6],  # #949aa2 (wet rock specular edge)
      "T": PALETTE["teal"][0],  # #0c2a34 (deep pool edge under overhang)
      "t": PALETTE["teal"][1],  # #144a50 (submerged rock step / starfish shadow)
      "u": PALETTE["teal"][2],  # #20706c (mid-depth turquoise water)
      "v": PALETTE["teal"][3],  # #3c9888 (main shallow turquoise water)
      "w": PALETTE["teal"][4],  # #6cbca0 (bright shallow water)
      "x": PALETTE["teal"][5],  # #a4dcc0 (water surface caustic / ripple)
      "g": PALETTE["glass"][6],  # #c4e0e4 (bright surface glint)
      "R": PALETTE["red"][1],  # #641a30 (starfish outline)
      "r": PALETTE["red"][2],  # #8e2a30 (starfish shaded side)
      "s": PALETTE["red"][3],  # #b84434 (starfish vermilion midtone)
      "v": PALETTE["teal"][3],  # #3c9888
      "S": PALETTE["red"][4],  # #d86a44 (starfish bright vermilion top)
      "h": PALETTE["red"][5],  # #ee9a6a (starfish central tubercles/papillae)
      "C": PALETTE["cream"][0],  # #5e4f5c (limpet shell dark outline)
      "c": PALETTE["cream"][1],  # #857466 (limpet shell shadow side)
      "d": PALETTE["cream"][3],  # #cdbd92 (limpet shell ribbed midtone)
      "e": PALETTE["cream"][5],  # #f2e8c4 (limpet shell apex highlight)
      "M": PALETTE["moss"][0],  # #232a1c (wet moss/algae outline)
      "m": PALETTE["moss"][1],  # #3a4526 (dark rockweed)
      "n": PALETTE["moss"][2],  # #566432 (mid green moss)
      "o": PALETTE["moss"][3],  # #768644 (lit moss highlight)
  }

  # 32x32 grid: 3/4 top-down tide pool with submerged vermilion starfish and limpets on front dark rock lip
  grid = [
      ".........KKKKKKKKKKKKKK.........",  # 0
      "......KKK55544444433322KKK......",  # 1
      "....KK55665544433344433221KK....",  # 2
      "...K566554433221112233433211K...",  # 3
      "..K565443211TTTTTTTT112333221K..",  # 4
      ".K5654321TTTTtttttttTTT1233221K.",  # 5
      ".K55431TTTtttuuuuuuutttTT123211K",  # 6
      "K55431TTttuuuvvvvvvvuuuttT13321K",  # 7
      "K54321Tttuuvvvxgggxvvvvutt12321K",  # 8
      "K4431TTtuuvvxxgvvvgxRRvvutT1321K",  # 9
      "K4321TttuvvxvvvRRvvRShRvvut1221K",  # 10
      "K4321TtuuvvvvRRSSRRSShRvwut1221K",  # 11
      "K3321TtuuvvvRSShShhShRtvwut1221K",  # 12
      "K3221TtuuvvvRRSShShhSRtvwut1211K",  # 13
      "K3211TtuuvwxvvRShhSSRttvwut1211K",  # 14
      "K3211TtuuvxgxRRSShSRRRtvwut1211K",  # 15
      "K4321TttuuvvvRShSRrSShRvwut1221K",  # 16
      "K4321TTtuuvvvRSrRttRrsRvwuT1221K",  # 17
      "K44321TttuuvvRRttttrRRvwut12321K",  # 18
      "K443311TTtuuvvvvwxxwvvvutT13321K",  # 19
      "K3444321TTttuvvvwwwwvvutT123321K",  # 20
      ".K23454321TTTtuuuuuuutTT1244321K",  # 21
      ".K12345543211TTTTTTTTT123454311K",  # 22
      ".K1123445544322111112234554321K.",  # 23
      "..K1122CCdc34455555544CCdc2211K.",  # 24: Limpets on top-front dark rock lip
      "..K112CedcC2233444332CedcC111K..",  # 25: Limpet cones with apex highlights
      "...K11CCcC1122CCdc2111CCcC111K..",  # 26: Center-front limpet on dark lip
      "...KK11111221CedcC1121111111KK..",  # 27: Steep rock front face
      "....KK11122111CCcC1111Mm111KK...",  # 28: Dark lip base + damp moss
      ".....KKK1111111111111MnokKKK....",  # 29
      ".......KKKKKK11111111KKKKK......",  # 30: Opaque dark contact shadow
      "............KKKKKKKKKK..........",  # 31
  ]
  # Fix lowercase 'k' typo on row 29 if present
  grid[29] = ".....KKK1111111111111MnoKKKK...."
  return render_grid(grid, cmap, 32, 32)


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-pirate-sea-sponge": build_sea_sponge(),
      "fa-pirate-tide-pool": build_tide_pool(),
  }

  for sprite_id, img in sprites.items():
    validate_image(img, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()