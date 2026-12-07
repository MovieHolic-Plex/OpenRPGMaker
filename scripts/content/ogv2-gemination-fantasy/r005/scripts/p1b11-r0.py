import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def apply_rows(img, row_strings, cmap):
  assert len(row_strings) == img.height, f"Expected {img.height} rows"
  for y, row in enumerate(row_strings):
    assert len(row) == img.width, f"Row {y} len {len(row)} != {img.width}"
    for x, ch in enumerate(row):
      if ch != ".":
        img.putpixel((x, y), cmap[ch])


def verify_sprite(img, name):
  if img.mode != "RGBA":
    raise ValueError(f"{name}: Mode is {img.mode}, expected RGBA")
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(f"{name}: Invalid color {(r, g, b)} at ({x}, {y})")


def build_echo_fork():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  cmap = {
      # Steel ramp (prongs & stem)
      "0": P["steel"][0],
      "1": P["steel"][1],
      "2": P["steel"][2],
      "3": P["steel"][3],
      "4": P["steel"][4],
      "5": P["steel"][5],
      "6": P["steel"][6],
      # Blue ramp (resonator box)
      "b": P["blue"][0],
      "c": P["blue"][1],
      "d": P["blue"][2],
      "e": P["blue"][3],
      "f": P["blue"][4],
      "g": P["blue"][5],
      # Yellow ramp (brass mounting grommet)
      "y": P["yellow"][0],
      "z": P["yellow"][2],
      "Y": P["yellow"][4],
      # Ink / shadow & acoustic cavity
      "i": P["ink"][0],
      "j": P["ink"][1],
  }
  rows = [
      "................",  # 0
      "..0000....0000..",  # 1: Blunt prong tips top edge
      "..0650....0540..",  # 2: Top plane of blunt silver prongs (3/4 view)
      "..0540....0430..",  # 3: Prong upper shaft
      "..0650....0530..",  # 4: Specular gleam
      "..0540....0430..",  # 5
      "..0540....0420..",  # 6
      "..0540....0420..",  # 7
      "..0540....0420..",  # 8
      "..0530....0420..",  # 9
      "..05300..00420..",  # 10: Inner throat curving together
      "..054300004320..",  # 11: U-bridge top plane visible in 3/4 view
      "...05544433210..",  # 12: U-shoulder front face
      "....005443100...",  # 13: Taper into single stem
      "......05310.....",  # 14: Single stem
      "......05310.....",  # 15: Single stem
      "..bbbb05310bbb..",  # 16: Squat blue resonator box back rim
      ".bffff05310edcb.",  # 17: Box 3/4 top plane + stem emerging
      ".bfffyY531zyecb.",  # 18: Box 3/4 top plane + brass collar around stem
      ".bffeezyyyzddcb.",  # 19: Box 3/4 top plane front-ward
      ".bggggffffeedcb.",  # 20: Bright top-front bevel edge of blue box
      ".bfeeedddddcccb.",  # 21: Upper front face of resonator box
      ".bfedbbbbbbdccb.",  # 22: Sound hole upper rim
      ".bfedbjiiijbccb.",  # 23: Sound hole interior top
      ".bfedbiijiibccb.",  # 24: Sound hole deep cavity
      ".bfecbiiiiidccb.",  # 25: Sound hole lower interior
      ".bfecbiiffidccb.",  # 26: Sound hole bottom thickness catches light
      ".bfedcbfffdccbb.",  # 27: Lower front bezel of sound hole
      ".beeddcccccccbb.",  # 28: Box lower front face
      ".bddddccccccbbb.",  # 29: Box base molding
      ".ibbbbbbbbbbbbi.",  # 30: Box bottom outline + contact shadow corners
      "..iiiiiiiiiiii..",  # 31: Soft contact shadow
  ]
  apply_rows(img, rows, cmap)
  return img


def build_palmistry_hand():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  cmap = {
      # Violet ceramic ramp (pavement & ink/navy accents)
      "p": P["pavement"][0],
      "q": P["pavement"][1],
      "r": P["pavement"][2],
      "s": P["pavement"][3],
      "t": P["pavement"][4],
      "u": P["pavement"][5],
      "v": P["pavement"][6],
      # Navy/purple glaze mystical accents & iris
      "n": P["navy"][0],
      "m": P["navy"][1],
      "N": P["navy"][2],
      "M": P["navy"][3],
      "L": P["navy"][4],
      "K": P["navy"][5],
      # Cream ramp (large palm eye & mystic markings)
      "c": P["cream"][0],
      "d": P["cream"][1],
      "e": P["cream"][2],
      "f": P["cream"][3],
      "g": P["cream"][4],
      "h": P["cream"][5],
      "j": P["cream"][6],
      # Gold / yellow detail
      "y": P["yellow"][3],
      "Y": P["yellow"][5],
      # Contact shadow
      "i": P["ink"][0],
  }
  rows = [
      "................",  # 0
      "......ppp.......",  # 1: Middle fingertip outline
      "....ppuvtpp.....",  # 2: Middle finger 3/4 top cap + index/ring outlines
      "...puvtsrqvtpp..",  # 3: Index & ring finger 3/4 top caps
      "...ptsrtsqtsqp..",  # 4: Stepped finger shafts + pinky outline on right
      "...ptsrtsqtsuvp.",  # 5: Pinky finger 3/4 top cap (4th stepped fingertip)
      "...ptsrtsqtsrtp.",  # 6: Four distinct stepped fingers with grooves
      "...ptsrtsqtsrqp.",  # 7: Finger joints / palmistry ring lines
      "...ptyrtsqtyrqp.",  # 8: Mystic gold rings / creases across fingers
      "...ptsrtsqtsrqp.",  # 9: Finger bases merging into palm
      ".ppptsrtsqtsrqpp",  # 10: Outstretched thumb outline left + palm upper shelf
      "puvptttttssssrqp",  # 11: Thumb 3/4 top cap + palm top bevel
      "ptspuuutttsssrqp",  # 12: Thumb upper shaft + palm face
      "ptsrutcccccssrqp",  # 13: Thumb joins palm + upper eyelid crease
      "ptsrutcfggfcsrqp",  # 14: Upper cream eyelid rim
      "pqqrutghMLfdcrqp",  # 15: Cream sclera + indigo/violet iris top
      ".pprutchYnMfcrqp",  # 16: Bright highlight + deep pupil in palm eye
      "..prutcghNfdcrqp",  # 17: Lower sclera & iris of the large cream eye
      "...putccfgfccrqp",  # 18: Lower eyelid border filling the palm
      "...putscccccsrqp",  # 19: Lower palm swell under eye
      "...puttssssrrqqp",  # 20: Palm base & life-line curve
      "....putsssrrqqp.",  # 21: Narrowing into wrist
      "....puyYyyrrqqp.",  # 22: Gold ceramic wrist band
      "....putssrrqqpp.",  # 23: Wrist neck
      "...puuvvttssrqpp",  # 24: Flared wrist pedestal 3/4 top plane
      "..puvvvtttssrrqp",  # 25: Wide flared ceramic base top rim
      "..putttssssrrqqp",  # 26: Flared pedestal front face upper
      "..ptdyYyyedyrrqp",  # 27: Carved palmistry band around flared base
      "..ptssssrrrqqqpp",  # 28: Flared pedestal lower molding
      "..pqqrrrrqqqqqpp",  # 29: Base bottom rim
      "..ippppppppppppi",  # 30: Outline + corner contact shadow
      "...iiiiiiiiiiii.",  # 31: Soft contact shadow
  ]
  apply_rows(img, rows, cmap)
  return img


def build_moon_moth_cocoon():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  cmap = {
      # Pearl-white cocoon ramp (white + coolwhite)
      "w": P["white"][0],
      "x": P["white"][1],
      "a": P["white"][2],
      "b": P["white"][3],
      "c": P["white"][4],
      "d": P["white"][5],
      "e": P["white"][6],
      # Broad indigo leaves (navy + blue highlight)
      "n": P["navy"][0],
      "m": P["navy"][1],
      "o": P["navy"][2],
      "p": P["navy"][3],
      "q": P["navy"][4],
      "r": P["navy"][5],
      "B": P["blue"][4],
      # Gold silk inside crescent split (yellow ramp)
      "y": P["yellow"][0],
      "z": P["yellow"][1],
      "u": P["yellow"][2],
      "v": P["yellow"][3],
      "g": P["yellow"][4],
      "h": P["yellow"][5],
      # Contact shadow
      "i": P["ink"][0],
  }
  rows = [
      "................",  # 0
      ".....wwwwww.....",  # 1: Cocoon crown outline
      "...wwedddcbww...",  # 2: Plump pearl-white cocoon 3/4 top dome
      "..wweeddddcbbw..",  # 3: Top plane catching top-left light
      ".nnwedeeedccbw..",  # 4: Left indigo leaf tip + cocoon top plane
      "nrqnwddeddcbawnn",  # 5: Left & right leaf tips + cocoon upper ribbed cap
      "nqponwccccbawpqn",  # 6: Cocoon 3/4 top plane transition to front face
      "nqpponwddddbwpon",  # 7: Broad indigo leaves cupping upper cocoon
      "nqBponwdcccbwpon",  # 8: Leaf midrib highlight + pearl cocoon body
      "nqpponedcgybwpon",  # 9: Top tip of crescent-shaped split
      "nqppoedcyhgubpon",  # 10: Crescent split curving left, exposing gold silk
      "nqppondcghgvawon",  # 11: Luminous gold silk threads inside split
      "nqBpondcyhgvawmn",  # 12: Widest part of crescent split with gold core
      "nqppondcghguawon",  # 13: Gold silk gleaming inside pearl shell
      "nqppoedcghzubpon",  # 14: Lower curve of crescent split
      "nqpponedcyzbwpon",  # 15: Bottom tip of crescent split
      "nqBponwdcccbwpon",  # 16: Plump lower cocoon belly
      "nqpponwdbbbawpon",  # 17: Silk ribbing on cocoon front face
      "nqppqnwccbaxwpqn",  # 18: Indigo leaves wrapping inward from sides
      "nmqpqponbaxwpoqn",  # 19: Broad indigo leaf blades folding frontward
      "nmqppqponxwpopmn",  # 20: Overlapping indigo leaf tips cradling cocoon base
      ".nmqppqponpopmn.",  # 21: Leaf veins & 3/4 top bevels on lower leaves
      ".nmqBppqponopmn.",  # 22: Left leaf bright vein + right leaf shaded body
      "..nmqpppqnppmn..",  # 23: Leaves tapering toward stem base
      "..nmqqppqnopmn..",  # 24: Cupped leaf base
      "...nmmqppnomn...",  # 25: Stem collar
      "....nmmqponn....",  # 26: Short woody/indigo pedicel stem
      "...nnmqppponn...",  # 27: Flared leaf-node base 3/4 top plane
      "...nmqpppopmn...",  # 28: Base node front face
      "...nmmmmmmmmn...",  # 29: Base bottom edge
      "...innnnnnnnni..",  # 30: Dark outline + contact shadow
      "....iiiiiiiii...",  # 31: Soft contact shadow
  ]
  apply_rows(img, rows, cmap)
  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = pathlib.Path(sys.argv[1])
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-echo-fork": build_echo_fork(),
      "fa-palmistry-hand": build_palmistry_hand(),
      "fa-moon-moth-cocoon": build_moon_moth_cocoon(),
  }

  for sprite_id, img in sprites.items():
    if img.size != (16, 32):
      raise ValueError(f"{sprite_id}: Invalid size {img.size}")
    verify_sprite(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
  main()