import os
import sys
from PIL import Image

PALETTE_HEX = {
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


def draw_foghorn():
  # 32x16 sprite of a brass foghorn on two oak feet, seen from 3/4 top-down (45 deg).
  # Left side: domed air chamber at the back, with a brass pressure gauge & valve on top.
  # Middle: long brass cone flaring from left (back) to right (viewer/front), resting on two oak saddle blocks.
  # Right side: large elliptical flaring bell mouth facing forward-right with deep dark interior cavity.

  # Legend for pixel matrix:
  # '.' = transparent
  # 's' = contact shadow (asphalt[0])
  # 'S' = softer contact shadow (asphalt[1])
  # Brass (yellow + orange accents for rich warm metallic look):
  # '0' = yellow[0] (darkest brass outline #4a3020)
  # '1' = yellow[1] (dark brass shadow #7a5420)
  # '2' = yellow[2] (mid-dark brass #aa8024)
  # '3' = yellow[3] (mid-bright brass #d4ac38)
  # '4' = yellow[4] (bright brass highlight #ecd060)
  # '5' = yellow[5] (specular gleam #f8eca0)
  # 'b' = orange[1] (warm bronze-brass core shadow #783420)
  # 'B' = orange[2] (warm copper-brass mid-shadow #a85420)
  # Oak wood feet (wood ramp):
  # 'w' = wood[0] (darkest wood outline #1e1420)
  # 'W' = wood[1] (deep wood shadow #33202a)
  # 'o' = wood[2] (wood front face shadow #4a2e2c)
  # 'O' = wood[3] (wood front mid #633f2e)
  # 'k' = wood[4] (wood top/lit plane #7e5536)
  # 'K' = wood[5] (wood highlight #9b6f44)
  # Dark bell interior cavity & iron fittings:
  # 'd' = kuro[0] (deepest acoustic throat shadow #14121f)
  # 'D' = kuro[1] (inner bell wall shadow #201e30)
  # 'm' = steel[0] (dark metal rim/fitting #1c1c2c)
  # 'M' = steel[3] (gauge casing / bolts #646874)
  # 'g' = white[5] (pressure gauge dial face #f2eeea)
  # 'r' = red[3] (valve wheel / gauge needle accent #b84434)

  grid = [
      "......000...........000000......",  # y=0: top valve & upper rim of flaring bell
      ".....0r430........0034554300....",  # y=1: valve wheel on air chamber, top lip of bell
      "...00012100.....0034543211230...",  # y=2: domed air chamber top, bell flaring top
      "..013443210000002344310ddddd30..",  # y=3: air chamber dome & neck joining cone, top of dark ellipse mouth
      ".013455432024443345420ddddddd40.",  # y=4: specular ridge along 3/4 top plane of dome & cone, wide dark mouth
      ".013454321024555554310ddddddd50.",  # y=5: continuous top-left lit highlight running into flared bell rim
      ".01233321B01344443320dddddddd50.",  # y=6: upper-mid body of horn cone, deep acoustic throat inside bell
      ".0b12221bB01233332210dddddddD40.",  # y=7: equator of air chamber and flaring cone, deep cavity
      ".0bb111bb00B1222221B0ddddddDD30.",  # y=8: lower-mid shaded front face of horn, lower interior wall
      "..0bb1bb0wW0B11111B0w0ddddDD230.",  # y=9: bottom of dome, oak cradle brackets gripping horn
      "...00000wKkw0BB11BB0Kk0DD11230..",  # y=10: top plane of left & right oak feet (k/K) visible at 3/4 angle
      "......sSwOoww00BB00wKkw023320...",  # y=11: front face of left foot, lower lip of brass bell on right
      ".....ssSwO6oWww00wwWO6ow0000....",  # y=12: sturdy oak feet front faces with brass boltheads ('6'->yellow[3])
      ".....ssSwwOowWssssWwO6owSss.....",  # y=13: oak feet bases resting on ground with contact shadow
      "......ssSwwwwsssssswwwwSss......",  # y=14: bottom outline of oak feet + contact shadow
      "........ssssssssssssssss........",  # y=15: soft contact shadow under horn
  ]

  color_map = {
      ".": (0, 0, 0, 0),
      "s": P["asphalt"][1],
      "S": P["asphalt"][2],
      "0": P["yellow"][0],
      "1": P["yellow"][1],
      "2": P["yellow"][2],
      "3": P["yellow"][3],
      "4": P["yellow"][4],
      "5": P["yellow"][5],
      "6": P["yellow"][3],
      "b": P["orange"][1],
      "B": P["orange"][2],
      "w": P["wood"][0],
      "W": P["wood"][1],
      "o": P["wood"][2],
      "O": P["wood"][3],
      "k": P["wood"][4],
      "K": P["wood"][5],
      "d": P["kuro"][0],
      "D": P["kuro"][1],
      "m": P["steel"][0],
      "M": P["steel"][3],
      "g": P["white"][5],
      "r": P["red"][3],
  }

  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    assert len(row) == 32, f"Row {y} has length {len(row)}"
    for x, ch in enumerate(row):
      px[x, y] = color_map[ch]

  return img


def verify_sprite(img, sprite_id, expected_size):
  if img.size != expected_size:
    raise ValueError(
        f"{sprite_id}: expected size {expected_size}, got {img.size}"
    )
  if img.mode != "RGBA":
    raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
  w, h = img.size
  px = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-foghorn": (draw_foghorn(), (32, 16)),
  }

  for sprite_id, (img, size) in sprites.items():
    verify_sprite(img, sprite_id, size)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
  main()