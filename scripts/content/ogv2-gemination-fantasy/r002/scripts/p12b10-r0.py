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
  for rgba in RAMP[r_name]:
    ALLOWED_RGB.add(rgba[:3])


def draw_prayer_wheel():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  px = img.load()

  R = RAMP["red"]  # Vermilion drum (6 shades: 0..5)
  Y = RAMP["yellow"]  # Brass knob & embossed motifs (6 shades: 0..5)
  W = RAMP["wood"]  # Short wooden axle (7 shades: 0..6)
  S = RAMP["stone"]  # Weighted stone foot (7 shades: 0..6)
  A = RAMP["asphalt"]  # Contact shadow (6 shades: 0..5)

  def put(x, y, col):
    if 0 <= x < 16 and 0 <= y < 32:
      px[x, y] = col

  def hline(x1, x2, y, cols):
    for i, x in enumerate(range(x1, x2 + 1)):
      put(x, y, cols[i])

  # =========================================================================
  # 1. ELLIPTICAL TOP CAP OF THE CYLINDER (Rows 2..8 -> 7 rows deep)
  #    True 3/4 top-down cylindrical ellipse (14px wide x 7px tall)
  #    with brass top knob centered inside the flat elliptical plane.
  # =========================================================================

  # Row 2: Back arc of the elliptical top rim + top finial tip of brass knob
  hline(4, 11, 2, [R[0], R[0], R[0], Y[0], Y[0], R[0], R[0], R[0]])

  # Row 3: Upper elliptical top plane + raised brass knob cap
  hline(
      2,
      13,
      3,
      [
          R[0],
          R[3],
          R[4],
          R[4],
          Y[0],
          Y[5],
          Y[4],
          Y[0],
          R[3],
          R[2],
          R[1],
          R[0],
      ],
  )

  # Row 4: Mid-upper elliptical top plane + brass knob middle body
  hline(
      1,
      14,
      4,
      [
          R[0],
          R[4],
          R[5],
          R[4],
          R[3],
          Y[0],
          Y[4],
          Y[3],
          Y[1],
          Y[0],
          R[3],
          R[2],
          R[2],
          R[0],
      ],
  )

  # Row 5: Center row of the elliptical top cap + brass knob seated base ring
  hline(
      1,
      14,
      5,
      [
          R[0],
          R[4],
          R[5],
          R[4],
          Y[1],
          Y[4],
          Y[3],
          Y[2],
          Y[1],
          Y[0],
          R[3],
          R[3],
          R[2],
          R[0],
      ],
  )

  # Row 6: Lower half of the elliptical top cap (inner recess & warm vermilion plane)
  hline(
      1,
      14,
      6,
      [
          R[0],
          R[3],
          R[4],
          R[4],
          R[4],
          R[3],
          R[2],
          R[2],
          R[3],
          R[3],
          R[3],
          R[2],
          R[1],
          R[0],
      ],
  )

  # Row 7: Front lip highlight of the elliptical top cap (curves inward at x=2..13)
  hline(
      1,
      14,
      7,
      [
          R[0],
          R[2],
          R[4],
          R[5],
          R[5],
          R[5],
          R[4],
          R[4],
          R[3],
          R[3],
          R[2],
          R[2],
          R[1],
          R[0],
      ],
  )

  # Row 8: Front elliptical rim molding separating top cap from vertical drum wall
  hline(
      1,
      14,
      8,
      [
          R[0],
          R[3],
          R[0],
          R[1],
          R[4],
          R[5],
          R[4],
          R[3],
          R[3],
          R[2],
          R[1],
          R[0],
          R[1],
          R[0],
      ],
  )

  # =========================================================================
  # 2. CYLINDER FRONT BODY (Rows 9..20 -> 12 rows tall, constant 14px width x=1..14)
  #    Straight vertical sidewalls keep the true cylinder silhouette (not lantern).
  #    Left-lit cylindrical shading + gold prayer band + raised lotus petals around front.
  # =========================================================================

  # Row 9: Upper cylinder wall right below top rim shadow
  hline(
      1,
      14,
      9,
      [
          R[0],
          R[3],
          R[4],
          R[2],
          R[1],
          R[1],
          R[1],
          R[1],
          R[1],
          R[1],
          R[1],
          R[1],
          R[1],
          R[0],
      ],
  )

  # Row 10: Upper brass/gold trim ring curving around the cylinder
  hline(
      1,
      14,
      10,
      [
          R[0],
          Y[2],
          Y[4],
          Y[5],
          Y[4],
          Y[4],
          Y[3],
          Y[3],
          Y[2],
          Y[2],
          Y[1],
          Y[1],
          Y[0],
          R[0],
      ],
  )

  # Row 11: Smooth vermilion drum body with strong left cylinder highlight
  hline(
      1,
      14,
      11,
      [
          R[0],
          R[3],
          R[4],
          R[5],
          R[4],
          R[3],
          R[3],
          R[3],
          R[2],
          R[2],
          R[2],
          R[1],
          R[1],
          R[0],
      ],
  )

  # Row 12: Vermilion drum with incised mantra band accents
  hline(
      1,
      14,
      12,
      [
          R[0],
          R[3],
          R[4],
          R[5],
          Y[4],
          R[3],
          Y[3],
          R[3],
          Y[3],
          R[2],
          Y[2],
          R[1],
          R[1],
          R[0],
      ],
  )

  # Row 13: Smooth vermilion drum above the lotus petals
  hline(
      1,
      14,
      13,
      [
          R[0],
          R[3],
          R[4],
          R[5],
          R[4],
          R[3],
          R[3],
          R[3],
          R[2],
          R[2],
          R[2],
          R[1],
          R[1],
          R[0],
      ],
  )

  # Row 14: Tips of 3 raised lotus petals wrapping around the cylinder front
  #         Left petal peak at x=3..4, Center petal peak at x=7..8, Right petal peak at x=11..12
  hline(
      1,
      14,
      14,
      [
          R[0],
          R[2],
          Y[4],
          Y[5],
          R[2],
          R[2],
          Y[4],
          Y[3],
          R[1],
          R[1],
          Y[2],
          Y[1],
          R[1],
          R[0],
      ],
  )

  # Row 15: Upper body of raised lotus petals (gilded relief arches with bright vermilion cores)
  hline(
      1,
      14,
      15,
      [
          R[0],
          Y[3],
          R[5],
          R[4],
          Y[3],
          Y[4],
          R[5],
          R[4],
          Y[2],
          Y[3],
          R[3],
          R[2],
          Y[1],
          R[0],
      ],
  )

  # Row 16: Full belly of raised lotus petals (3 distinct sculptural petals across front)
  hline(
      1,
      14,
      16,
      [
          R[0],
          Y[3],
          R[5],
          R[4],
          Y[2],
          Y[4],
          R[4],
          R[3],
          Y[2],
          Y[2],
          R[3],
          R[2],
          Y[1],
          R[0],
      ],
  )

  # Row 17: Overlapping lower petal bases & golden lotus calyx ring
  hline(
      1,
      14,
      17,
      [
          R[0],
          Y[2],
          Y[4],
          Y[3],
          Y[2],
          Y[3],
          Y[4],
          Y[3],
          Y[2],
          Y[2],
          Y[2],
          Y[1],
          Y[0],
          R[0],
      ],
  )

  # Row 18: Lower vermilion cylinder wall below the lotus petal relief
  hline(
      1,
      14,
      18,
      [
          R[0],
          R[2],
          R[3],
          R[4],
          R[3],
          R[3],
          R[2],
          R[2],
          R[2],
          R[1],
          R[1],
          R[1],
          R[0],
          R[0],
      ],
  )

  # Row 19: Bottom elliptical curve of the cylinder body (outer edges step in by 1px)
  hline(
      2,
      13,
      19,
      [
          R[0],
          R[2],
          R[3],
          R[3],
          R[2],
          R[2],
          R[2],
          R[1],
          R[1],
          R[1],
          R[0],
          R[0],
      ],
  )

  # Row 20: Bottom elliptical rim of the vermilion drum
  hline(4, 11, 20, [R[0], R[0], R[1], R[1], R[1], R[0], R[0], R[0]])

  # =========================================================================
  # 3. SHORT WOODEN AXLE (Rows 21..23 -> 3 rows visible between drum & foot)
  # =========================================================================

  # Row 21: Upper axle with wooden collar under the drum
  hline(5, 10, 21, [W[0], W[4], W[5], W[3], W[2], W[0]])

  # Row 22: Short cylindrical wooden spindle (left highlight, right shadow)
  hline(6, 9, 22, [W[0], W[6], W[4], W[0]])

  # Row 23: Lower axle entering the socket of the weighted foot
  hline(6, 9, 23, [W[0], W[5], W[3], W[0]])

  # =========================================================================
  # 4. WEIGHTED FOOT & CONTACT SHADOW (Rows 23..30)
  #    Heavy tiered stone/iron pedestal with visible 3/4 elliptical top face.
  # =========================================================================

  # Row 23: Back curve of weighted foot's top elliptical platform wrapping around the axle
  put(4, 23, S[0])
  put(5, 23, S[3])
  put(10, 23, S[2])
  put(11, 23, S[0])

  # Row 24: Top plane of the weighted foot with wooden axle seated in its center socket
  hline(
      3,
      12,
      24,
      [
          S[0],
          S[4],
          S[5],
          W[0],
          W[4],
          W[2],
          W[0],
          S[3],
          S[2],
          S[0],
      ],
  )

  # Row 25: Front lip of the foot's upper tier (bright top-left light, dark right edge)
  hline(
      2,
      13,
      25,
      [
          S[0],
          S[4],
          S[5],
          S[6],
          S[5],
          S[4],
          S[4],
          S[3],
          S[3],
          S[2],
          S[1],
          S[0],
      ],
  )

  # Row 26: Sloped shoulder molding of the weighted foot
  hline(
      1,
      14,
      26,
      [
          S[0],
          S[3],
          S[4],
          S[5],
          S[4],
          S[3],
          S[3],
          S[2],
          S[2],
          S[2],
          S[1],
          S[1],
          S[1],
          S[0],
      ],
  )

  # Row 27: Heavy vertical plinth face of the weighted foot with carved relief facets
  hline(
      1,
      14,
      27,
      [
          S[0],
          S[3],
          S[4],
          S[4],
          S[3],
          S[4],
          S[3],
          S[2],
          S[3],
          S[2],
          S[1],
          S[1],
          S[1],
          S[0],
      ],
  )

  # Row 28: Lower weighted base flange
  hline(
      1,
      14,
      28,
      [
          S[0],
          S[2],
          S[3],
          S[3],
          S[2],
          S[2],
          S[2],
          S[1],
          S[1],
          S[1],
          S[1],
          S[0],
          S[0],
          A[0],
      ],
  )

  # Row 29: Bottom rim of the weighted foot + right/bottom contact shadow
  hline(
      1,
      14,
      29,
      [
          A[1],
          S[0],
          S[0],
          S[1],
          S[1],
          S[1],
          S[0],
          S[0],
          S[0],
          S[0],
          S[0],
          S[0],
          A[0],
          A[1],
      ],
  )

  # Row 30: Soft opaque contact shadow beneath the weighted foot
  hline(
      2,
      13,
      30,
      [
          A[1],
          A[0],
          A[0],
          A[0],
          A[0],
          A[0],
          A[0],
          A[0],
          A[0],
          A[0],
          A[1],
          A[2],
      ],
  )

  return img


def verify_sprite(img, sprite_id):
  if img.size != (16, 32):
    raise ValueError(f"{sprite_id}: unexpected size {img.size}, expected 16x32")
  px = img.load()
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = px[x, y]
      if a not in (0, 255):
        raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
      if a == 255 and (r, g, b) not in ALLOWED_RGB:
        raise ValueError(
            f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in"
            " palette"
        )


def main():
  if len(sys.argv) < 2:
    raise RuntimeError("Usage: python script.py <output_dir>")
  out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-prayer-wheel": draw_prayer_wheel(),
  }

  for sprite_id, img in sprites.items():
    verify_sprite(img, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")


if __name__ == "__main__":
  main()