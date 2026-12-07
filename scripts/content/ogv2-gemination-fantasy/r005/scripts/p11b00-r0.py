import os
import sys
from PIL import Image

PALETTE = {
    "ink": [
        "#1a1226",
        "#2b203f",
        "#3d2f52",
    ],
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
    "soil": [
        "#2a1a24",
        "#44282a",
        "#604034",
        "#7e5c44",
        "#9c7a5a",
        "#b89a78",
    ],
    "straw": [
        "#3c3020",
        "#5f5230",
        "#857644",
        "#aa9c5c",
        "#cabe7c",
        "#e4dca4",
    ],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": [
        "#232a1c",
        "#3a4526",
        "#566432",
        "#768644",
        "#98a85e",
        "#bcc884",
    ],
    "red": [
        "#3a1030",
        "#641a30",
        "#8e2a30",
        "#b84434",
        "#d86a44",
        "#ee9a6a",
    ],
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
    "blue": [
        "#101a40",
        "#1c3068",
        "#2c4c90",
        "#4470b0",
        "#6c98cc",
        "#a0c0e0",
    ],
    "navy": [
        "#0e1030",
        "#181c4c",
        "#262e6c",
        "#3a468c",
        "#5a68a8",
        "#8690c4",
    ],
    "teal": [
        "#0c2a34",
        "#144a50",
        "#20706c",
        "#3c9888",
        "#6cbca0",
        "#a4dcc0",
    ],
    "pink": [
        "#3c1c38",
        "#6a3050",
        "#984c6a",
        "#c47088",
        "#e09aa8",
        "#f4c8cc",
    ],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": [
        "#163428",
        "#2f6a36",
        "#3d7b39",
        "#4b8c3c",
        "#5c9c3d",
        "#73b83e",
    ],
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
    "lane": [
        "#6f6a7c",
        "#7c7786",
        "#85808d",
        "#8d8894",
        "#969199",
        "#a09ba1",
    ],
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
C = {}
for ramp_name, hex_list in PALETTE.items():
  C[ramp_name] = [hex_to_rgba(h) for h in hex_list]
  for rgba in C[ramp_name]:
    ALLOWED_COLORS.add(rgba[:3])


def draw_oracle_conch():
  # Legend mapping single chars to exact palette colors
  # . : transparent
  # S, s : contact shadow (asphalt[0], asphalt[1])
  # b, B, y, Y, w : brass feet & mounts (yellow[0..4])
  # 0..6 : ivory conch shell body & spiral ridges (cream[0..6])
  # p, P, m, M, l, L : flared pink/violet mouth & interior (pink[0..5])

  char_map = {
      ".": (0, 0, 0, 0),
      "S": C["asphalt"][0],
      "s": C["asphalt"][1],
      "b": C["yellow"][0],
      "B": C["yellow"][1],
      "y": C["yellow"][2],
      "Y": C["yellow"][3],
      "w": C["yellow"][4],
      "0": C["cream"][0],
      "1": C["cream"][1],
      "2": C["cream"][2],
      "3": C["cream"][3],
      "4": C["cream"][4],
      "5": C["cream"][5],
      "6": C["cream"][6],
      "p": C["pink"][0],
      "P": C["pink"][1],
      "m": C["pink"][2],
      "M": C["pink"][3],
      "l": C["pink"][4],
      "L": C["pink"][5],
  }

  # 32x32 pixel grid:
  # Horizontal giant spiral conch lying on its side on 3 stubby brass feet.
  # Left side (x=1..14): stepped conical spire tapering to a sharp point at left,
  #   with vertical/curved spiral whorl suture ridges and pointy dorsal tubercles.
  # Right-front side (x=14..30): wide body whorl flaring open toward the viewer
  #   into a large glossy pink/violet aperture lip with deep throat & parietal callus,
  #   tapering to a siphonal canal beak on the far right (x=28..30).
  # Bottom (y=23..29): 3 ornate clawed brass pedestal feet resting on a soft shadow.
  grid = [
      "................................",  # 0
      "................................",  # 1
      "................................",  # 2
      "..................00............",  # 3  top spire tubercle
      ".............00..0650...00......",  # 4  stepped tubercles
      "............0650056540.0650.....",  # 5
      ".........00.0543145430056540....",  # 6
      "........06500432145543155430....",  # 7
      ".....00.054314431466542554320...",  # 8
      "....05400432145424666535654320..",  # 9
      "..00043214431454246654256654pp0.",  # 10 spire tip begins left, lip top right
      ".05414431454245424554324554pLlP.",  # 11
      "05642454245423431355431443pLlmlP",  # 12 sharp left apex point (x=0..1)
      "0432134313431343134432133pLlmMmP",  # 13
      ".00112321232123212343213pLlmMPp0",  # 14
      "...001221232123212332123pLmMPp54",  # 15
      ".....011122102210123212pLmMPp454",  # 16
      "......00011001100122112pLmMPp343",  # 17iphonal canal beak at right
      "........0bB00110bB02112pLmMPp230",  # 18 brass mountings + flared pink opening
      "........bYyB000bYyB0112pLmMPp10.",  # 19
      ".......bYwyyB.bYwyyB012pLmMPp0..",  # 20
      ".......bYyyBb.bYyyBb001pLmMmP...",  # 21
      ".......sbbbbss.bbbbss00pLlmMP...",  # 22 left & mid brass feet
      "......sSSSSSSSSSSSSbB0.pLlmMP...",  # 23
      ".....sSSSSSSSSSSSSbYyB..pLmMP...",  # 24 right brass foot under lip
      "......sSSSSSSSSSSbYwyyB..ppPp...",  # 25
      "........sSSSSSSSSbYyyBb...pp....",  # 26
      "..........sSSSSSSSbbbbss........",  # 27
      "............sSSSSSSSSSs.........",  # 28
      "................................",  # 29
      "................................",  # 30
      "................................",  # 31
  ]

  # Refine the grid to ensure the conch doesn't look sparse on the left and the spiral whorls + flared lip are super bold, clear, and unmistakably a horizontal spiral conch shell on 3 brass feet.
  grid = [
      "................................",  # 0
      "................................",  # 1
      "..................00............",  # 2  tall dorsal spire knob
      ".............00..0650...00......",  # 3  stepped spire knobs
      "............0650056650.0650.....",  # 4
      ".........00.0554156654056650....",  # 5
      "........065004431456542566540...",  # 6
      ".....00.0543145424666535665430..",  # 7
      "....065004431465346665356654pp0.",  # 8
      "..0005431454246534665435654pLlP.",  # 9
      ".0541454246534653456542554pLlmlP",  # 10
      "0565246534653454245543244pLlmMmP",  # 11 left pointed spire tip
      "0443135424542343134543133pLmMPpP",  # 12
      ".01212431343134313443212pLmMPpP4",  # 13
      "..0011321232123212343212pLmMPp65",  # 14 siphonal canal tip on right (x=29..31)
      "....00221232123212332122pLmMPp43",  # 15
      ".....0110122112211232112pLmMPp20",  # 16
      "......0bB011012101221112pLmMPp0.",  # 17
      "......bYyB00001001221bB0pLmMmP..",  # 18
      ".....bYwyyB..0000110bYyBpLlmMP..",  # 19
      ".....bYyyBb...bB000bYwyyBpLmMP..",  # 20
      ".....sbbbbss.bYyB..bYyyBbpLlMP..",  # 21
      ".....sSSSSSSbYwyyB.sbbbbsspLmP..",  # 22
      "....sSSSSSSSbYyyBbSSSSSSSSppPp..",  # 23
      ".....sSSSSSSSbbbbSSSSSSSSSSpp...",  # 24
      "......sSSSSSSSSSSSSSSSSSSSSs....",  # 25
      "........sSSSSSSSSSSSSSSSSs......",  # 26
      "................................",  # 27
      "................................",  # 28
      "................................",  # 29
      "................................",  # 30
      "................................",  # 31
  ]

  # Let's make it fill even more vertical space (rows 2..28) and ensure the flared pink lip is wide, ribbed, and clearly shows the conch opening turned toward the viewer without any skull-like roundness.
  grid = [
      "................................",  # 0
      "................................",  # 1
      "..................00............",  # 2
      ".............00..0650....00.....",  # 3
      "............0650056650..0650....",  # 4
      ".........00.05541566540056650...",  # 5
      "........0650044314666531566540..",  # 6
      ".....00.05431454246665425654pp0.",  # 7
      "....06500443146534666542554pLlP.",  # 8
      "..000543145424653466543254pLlmlP",  # 9
      ".065145424653465345654214pLlmMmP",  # 10
      "0565246534653454245543213pLmMPmP",  # 11
      "0443135424542343134543122pLmMPpP",  # 12
      ".012124313431343134432122pLmMPp5",  # 13
      "..00113212321232123432122pLmMPp6",  # 14
      "....002212321232123321222pLmMPp4",  # 15
      ".....01101221122112321122pLmMPp2",  # 16
      ".....0bB00110121012211123pLmMmP0",  # 17
      ".....bYyB.00001001221012pLlmMmP.",  # 18
      "....bYwyyB...00001121bB0pLlmMP..",  # 19
      "....bYyyBb....bB0011bYyBpLlmMP..",  # 20
      "....bYyyBb...bYyB.0bYwyyBpLmMP..",  # 21
      "....sbbbbss.bYwyyB.bYyyBbpLlMP..",  # 22
      "....sSSSSSSSbYyyBb.bYyyBb.pLmP..",  # 23
      "...sSSSSSSSSbYyyBb.sbbbbss.pp...",  # 24
      "....sSSSSSSSSbbbbSSSSSSSSSs.....",  # 25
      ".....sSSSSSSSSSSSSSSSSSSSs......",  # 26
      ".......sSSSSSSSSSSSSSSSs........",  # 27
      "................................",  # 28
      "................................",  # 29
      "................................",  # 30
      "................................",  # 31
  ]

  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    assert len(row) == 32, f"Row {y} has length {len(row)}"
    for x, ch in enumerate(row):
      px[x, y] = char_map[ch]
  return img


def verify_sprite(img, sprite_id):
  assert img.mode == "RGBA", f"{sprite_id}: mode must be RGBA"
  assert img.size == (32, 32), f"{sprite_id}: size must be 32x32"
  px = img.load()
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_COLORS:
        raise ValueError(
            f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette"
        )


def main():
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)
  sprites = {
      "fa-oracle-conch": draw_oracle_conch(),
  }
  for sprite_id, img in sprites.items():
    verify_sprite(img, sprite_id)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
  main()