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
    ALLOWED_RGB.add(hex_to_rgba(c)[:3])


def draw_oyster_shucking_block():
  # Map character tokens to exact palette colors:
  # Salt-bleached block top uses pale cream/kinari/cedar grain
  # Rough bark/side front uses cedar & wood
  # Ridged violet oyster uses pavement/pink/white
  # Stubby shucking knife uses steel & floorwood/rooftile handle
  cmap = {
      ".": (0, 0, 0, 0),
      # Contact shadow
      "s": hex_to_rgba(PALETTE["ink"][0]),
      "S": hex_to_rgba(PALETTE["pavement"][0]),
      # Wood / block outline & front bark/split
      "w": hex_to_rgba(PALETTE["wood"][0]),  # #1e1420 darkest wood outline
      "W": hex_to_rgba(PALETTE["wood"][1]),  # #33202a dark split/bark shadow
      "c": hex_to_rgba(PALETTE["cedar"][1]),  # #5a3b38 dark front wood
      "C": hex_to_rgba(PALETTE["cedar"][2]),  # #7a543e mid-dark front wood
      "d": hex_to_rgba(PALETTE["cedar"][3]),  # #9a7048 mid front wood
      "D": hex_to_rgba(PALETTE["cedar"][4]),  # #b88e5c warm wood grain
      # Salt-bleached top plane (5-6 rows deep, grainy ring/bleached tones)
      "b": hex_to_rgba(
          PALETTE["cream"][1]
      ),  # #857466 carved hollow shadow / top edge
      "B": hex_to_rgba(
          PALETTE["cream"][2]
      ),  # #ab9a78 hollow rim / weathered grain
      "p": hex_to_rgba(PALETTE["cream"][3]),  # #cdbd92 bleached wood mid
      "P": hex_to_rgba(PALETTE["cream"][4]),  # #e4d6a8 bleached wood light
      "L": hex_to_rgba(
          PALETTE["cream"][5]
      ),  # #f2e8c4 salt-bleached top highlight
      "K": hex_to_rgba(PALETTE["faf3dc" if False else "cream"][6]),  # #faf3dc
      # Ridged violet oyster shell sitting in top hollow (left-center)
      "o": hex_to_rgba(PALETTE["pavement"][0]),  # #2a2640 dark violet outline
      "v": hex_to_rgba(
          PALETTE["pavement"][1]
      ),  # #403a56 deep violet shell trough
      "V": hex_to_rgba(PALETTE["pink"][1]),  # #6a3050 plum-violet shell ridge
      "m": hex_to_rgba(PALETTE["pink"][2]),  # #984c6a mid violet-pink ridge
      "M": hex_to_rgba(
          PALETTE["white"][2]
      ),  # #b4b0be pale lilac-grey ridge highlight
      "H": hex_to_rgba(
          PALETTE["white"][5]
      ),  # #f2eeea pearly white shell lip / chip
      # Stubby oyster knife beside the oyster on the right side of the top plane
      "k": hex_to_rgba(PALETTE["steel"][0]),  # #1c1c2c knife blade outline
      "g": hex_to_rgba(PALETTE["steel"][4]),  # #848a92 blade mid
      "G": hex_to_rgba(PALETTE["steel"][6]),  # #cdd2d0 stubby blade highlight
      "r": hex_to_rgba(PALETTE["brick"][1]),  # #4a2236 handle outline/shadow
      "R": hex_to_rgba(
          PALETTE["rooftile"][3]
      ),  # #a04a38 stubby wooden/reddish handle
      "y": hex_to_rgba(
          PALETTE["rooftile"][5]
      ),  # #e0a04c handle highlight bolster
  }

  # 16x16 pixel grid:
  # - Low wide rough round/octagonal wooden chopping block in 3/4 view
  # - Rows 1..7: Pale salt-bleached grainy top face (6 rows tall interior)
  #   - Left-center (x=3..8, y=2..6): Carved hollow holding a ridged violet oyster shell
  #   - Right side (x=9..14, y=2..6): Stubby shucking knife lying diagonally across the top
  # - Rows 8..13: Darker vertical bark/wood front face with a V-split crack at x=7..8
  #   catching bright pearly shell chips ('H', 'M')
  # - Row 14: Rounded block bottom + soft opaque contact shadow
  grid = [
      "................",  # 0: top margin
      "...wwwwwwwwww...",  # 1: top back rim of rough round log block
      "..wLPpBbbBpPLw..",  # 2: salt-bleached top row 1 + top of carved hollow
      ".wKPoovVvvoBrrw.",  # 3: top row 2: oyster shell outline in hollow + knife handle top
      ".wLPvVmMmHvBkyRw",  # 4: top row 3: ridged violet shell (v/V/m/M/H) + bolster/handle
      ".wPpboVmMvoGgkr.",  # 5: top row 4: violet ribs & white lip + stubby steel blade (G/g)
      ".wBppbooooBkkpBw",  # 6: top row 5: dark hollow rim under oyster + blade tip
      "..wLPPpBHBpPLBw.",  # 7: top row 6: front bleached rim + stray shell chip (H) near split
      ".wDDdCcWHWCcCcw.",  # 8: front face top edge + shell chip caught in upper front V-split
      ".wDdCcCWMWcCcCcw",  # 9: front vertical grain + lilac chip (M) wedged in split
      ".wDCcCcWwwcCcCww",  # 10: front face mid + dark wood split narrowing
      ".wCcCcCcwWcCccw.",  # 11: front face lower grain (lit left D/d, shaded right c/W)
      ".wWccCcCwWcccWw.",  # 12: front face base shading
      "..wWWcCcWcccWwS.",  # 13: curved bottom log edge + right contact shadow
      "...swwwwwwwwss..",  # 14: bottom outline + soft contact shadow
      "................",  # 15: bottom margin
  ]

  img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
  px = img.load()
  for y, row in enumerate(grid):
    for x, ch in enumerate(row):
      px[x, y] = cmap[ch]
  return img


def verify_sprite(img, name):
  if img.mode != "RGBA":
    raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
  if img.size != (16, 16):
    raise ValueError(f"{name}: size must be (16, 16), got {img.size}")
  px = img.load()
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{name}: color {(r, g, b)} at ({x},{y}) not in palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-oyster-shucking-block": draw_oyster_shucking_block(),
  }

  for sprite_id, img in sprites.items():
    verify_sprite(img, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()