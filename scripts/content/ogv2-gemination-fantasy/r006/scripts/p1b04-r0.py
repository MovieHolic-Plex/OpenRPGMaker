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


def hex_to_rgb(h):
  h = h.lstrip("#")
  return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = {
    name: [hex_to_rgb(c) for c in colors] for name, colors in PALETTE.items()
}
VALID_RGBS = {rgb for colors in PALETTE_RGB.values() for rgb in colors}


def set_px(img, x, y, rgb):
  if 0 <= x < img.width and 0 <= y < img.height:
    img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def fill_rect(img, x0, y0, x1, y1, rgb):
  for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
      set_px(img, x, y, rgb)


def fill_ellipse(img, cx, cy, rx, ry, rgb):
  for y in range(int(cy - ry - 1), int(cy + ry + 2)):
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
      if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
        set_px(img, x, y, rgb)


def validate_and_save(img, path):
  for y in range(img.height):
    for x in range(img.width):
      r, g, b, a = img.getpixel((x, y))
      if a not in (0, 255):
        raise ValueError(f"Invalid alpha {a} at ({x}, {y}) in {path}")
      if a == 255 and (r, g, b) not in VALID_RGBS:
        raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y}) in {path}")
  img.save(path, "PNG")


def make_iron_maiden():
  img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
  kuro = PALETTE_RGB["kuro"]
  steel = PALETTE_RGB["steel"]
  cha = PALETTE_RGB["cha"]
  cream = PALETTE_RGB["cream"]
  aka = PALETTE_RGB["aka"]
  ink = PALETTE_RGB["ink"]

  # 1. Contact shadow at bottom
  fill_ellipse(img, 15, 44, 13, 3, ink[0])
  fill_ellipse(img, 22, 45, 7, 2, ink[0])

  # 2. Plinth / heavy stone-iron base (y=38..44)
  fill_rect(img, 3, 39, 24, 44, kuro[0])
  fill_rect(img, 4, 39, 23, 41, kuro[2])
  fill_rect(img, 4, 39, 18, 39, kuro[3])
  fill_rect(img, 4, 42, 23, 43, kuro[1])

  # 3. Main Sarcophagus Body + Hooded Crown (x=4..22, y=2..41)
  for y in range(2, 42):
    if y == 2:
      x0, x1 = 9, 17
    elif y == 3:
      x0, x1 = 7, 19
    elif y == 4:
      x0, x1 = 6, 20
    elif y in (5, 6):
      x0, x1 = 5, 21
    elif y < 16:
      x0, x1 = 4, 22
    elif y < 32:
      x0, x1 = 4, 22
    elif y < 38:
      x0, x1 = 5, 21
    else:
      x0, x1 = 6, 20

    for x in range(x0, x1 + 1):
      if x == x0 or x == x1 or y == 2 or y == 41:
        set_px(img, x, y, kuro[0])
      else:
        # 3/4 Top plane on the hood & shoulders (y=3..12)
        if y <= 7:
          if x < 12:
            set_px(img, x, y, kuro[4])
          elif x < 17:
            set_px(img, x, y, kuro[3])
          else:
            set_px(img, x, y, kuro[2])
        else:
          # Exterior side/back casing
          if x < 9:
            set_px(img, x, y, kuro[3])
          elif x < 17:
            set_px(img, x, y, kuro[2])
          else:
            set_px(img, x, y, kuro[1])

  # Specular highlight along top-left crown edge
  for x in range(8, 15):
    set_px(img, x, 3, kuro[5])
  for y in range(4, 14):
    set_px(img, 5, y, kuro[5] if y < 9 else kuro[4])

  # 4. Hooded Bronze Face at Crown (y=5..14, x=7..19)
  # Outer hood rim around face
  for y in range(4, 16):
    for x in range(6, 21):
      if (y == 4 and 8 <= x <= 18) or (y == 15 and 8 <= x <= 18):
        set_px(img, x, y, kuro[0])
      elif 5 <= y <= 14 and (x == 6 or x == 20):
        set_px(img, x, y, kuro[0])
      elif 5 <= y <= 14 and (x == 7 or x == 19):
        set_px(img, x, y, kuro[3] if x == 7 else kuro[1])

  # Recessed dark hood cavity
  fill_rect(img, 8, 5, 18, 14, cha[0])

  # Bronze Mask inside hood (x=9..17, y=6..14)
  for y in range(6, 15):
    for x in range(9, 18):
      if (y == 6 or y == 14) and (x == 9 or x == 17):
        continue
      if x == 9 or y == 6:
        c = cha[5]
      elif x <= 12 and y <= 10:
        c = cha[6]  # Top-left forehead highlight
      elif x <= 13:
        c = cha[4]
      elif x <= 15:
        c = cha[3]
      else:
        c = cha[2]
      set_px(img, x, y, c)

  # Mask features: brow, hollow eye slits, nose bridge, solemn mouth
  fill_rect(img, 10, 7, 16, 7, cha[6])  # Brow ridge
  set_px(img, 10, 9, cha[0])
  set_px(img, 11, 9, cha[0])  # Left eye slit
  set_px(img, 15, 9, cha[0])
  set_px(img, 16, 9, cha[0])  # Right eye slit
  for y in range(8, 12):
    set_px(img, 13, y, cha[6])  # Nose bridge highlight
    set_px(img, 14, y, cha[2])  # Nose shadow
  fill_rect(img, 11, 13, 15, 13, cha[1])  # Mouth slit

  # 5. Open Interior Cavity (y=16..39, x=6..20)
  for y in range(16, 40):
    x0 = 6 if y < 35 else 7
    x1 = 20 if y < 35 else 19
    for x in range(x0, x1 + 1):
      if x == x0 or x == x1 or y == 16 or y == 39:
        set_px(img, x, y, kuro[0])
      else:
        # Deep shadowed chamber interior with blood/rust tint at bottom
        if y > 34 and 10 <= x <= 15:
          set_px(img, x, y, aka[1])
        elif x < 10 or y < 19:
          set_px(img, x, y, kuro[0])
        elif x < 16:
          set_px(img, x, y, kuro[1])
        else:
          set_px(img, x, y, kuro[2])

  # Thick iron rim on left closed half (x=5..7, y=16..38)
  for y in range(16, 38):
    set_px(img, 5, y, kuro[4])
    set_px(img, 6, y, kuro[2])
    if y % 5 == 2:
      set_px(img, 5, y, steel[5])  # Rivets along closed shell edge

  # 6. Rows of Pale Inward Spikes inside the Main Cavity
  spike_rows = [18, 22, 26, 30, 34]
  for ry in spike_rows:
    # Left inner wall spikes pointing right-downward
    set_px(img, 7, ry, cream[2])
    set_px(img, 8, ry, cream[4])
    set_px(img, 9, ry, cream[6])
    set_px(img, 8, ry + 1, cream[1])

    # Back wall spikes (2 columns) pointing forward-outward
    set_px(img, 11, ry + 1, cream[1])
    set_px(img, 11, ry, cream[4])
    set_px(img, 12, ry, cream[6])

    set_px(img, 15, ry + 1, cream[1])
    set_px(img, 15, ry, cream[4])
    set_px(img, 16, ry, cream[6])

  # 7. Swung-Forward Right Shell Half (Door) at x=19..30, y=14..42
  for x in range(19, 30):
    shift = (x - 19) // 2
    y_top = 15 + shift
    y_bot = 39 + shift
    for y in range(y_top, y_bot + 1):
      if y == y_top or y == y_bot or x == 19 or x == 29:
        set_px(img, x, y, kuro[0])
      elif y == y_top + 1:
        # 3/4 Top thickness ledge of the swung door
        set_px(img, x, y, kuro[5])
      elif y == y_top + 2:
        set_px(img, x, y, kuro[4])
      elif x >= 27:
        # Thick outer front edge of the heavy shell door
        set_px(img, x, y, kuro[4] if x == 27 else kuro[3])
      else:
        # Concave inner face of the open door
        set_px(img, x, y, kuro[1] if (x + y) % 2 == 0 else kuro[2])

  # Iron hinges connecting door to body at x=18..20
  for hy in (18, 27, 35):
    fill_rect(img, 18, hy, 20, hy + 1, steel[2])
    set_px(img, 19, hy, steel[4])

  # Inward pale spikes mounted on the open door pointing left into the maiden
  door_spike_rows = [19, 23, 27, 31, 35]
  for idx, ry in enumerate(door_spike_rows):
    # Outer column on door
    sy1 = ry + 2
    set_px(img, 26, sy1, cream[1])
    set_px(img, 25, sy1, cream[3])
    set_px(img, 24, sy1, cream[5])
    set_px(img, 23, sy1, cream[6])
    # Inner column on door
    sy2 = ry
    set_px(img, 22, sy2, cream[2])
    set_px(img, 21, sy2, cream[4])
    set_px(img, 20, sy2, cream[6])

  return img


def make_drowned_idol():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  midori = PALETTE_RGB["midori"]
  foliage = PALETTE_RGB["foliage"]
  moss = PALETTE_RGB["moss"]
  kuro = PALETTE_RGB["kuro"]
  ink = PALETTE_RGB["ink"]

  # 1. Contact shadow beneath idol
  fill_ellipse(img, 15.5, 28.0, 14.5, 3.2, ink[0])

  # 2. Squat Toad Stone Body (x=3..28, y=6..28)
  for y in range(6, 29):
    for x in range(2, 30):
      # Upper cranial/back dome + wide lower belly
      d_top = ((x - 15.5) / 12.2) ** 2 + ((y - 14.0) / 8.5) ** 2
      d_bot = ((x - 15.5) / 13.5) ** 2 + ((y - 20.5) / 7.8) ** 2
      if d_top <= 1.0 or d_bot <= 1.0:
        # Check 1px outline boundary
        d_top_n = min(
            ((x + dx - 15.5) / 12.2) ** 2 + ((y + dy - 14.0) / 8.5) ** 2
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Simpler boundary check: if any 4-neighbor is outside both ellipses
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
          nx, ny = x + dx, y + dy
          nt = ((nx - 15.5) / 12.2) ** 2 + ((ny - 14.0) / 8.5) ** 2
          nb = ((nx - 15.5) / 13.5) ** 2 + ((ny - 20.5) / 7.8) ** 2
          if nt > 1.0 and nb > 1.0:
            is_edge = True
            break

        if is_edge:
          set_px(img, x, y, midori[0])
        else:
          # 3/4 Top plane (y <= 15) vs Front face (y > 15)
          if y <= 14:
            if x < 13 and y < 11:
              c = midori[5]  # Top-left lit stone plane
            elif x < 19 and y < 13:
              c = midori[4]
            elif x < 23:
              c = midori[3]
            else:
              c = midori[2]
          elif y <= 18:
            # Brow / upper snout ridge
            if x < 11:
              c = midori[4]
            elif x < 21:
              c = midori[3]
            else:
              c = midori[2]
          else:
            # Lower front face & heavy jaw
            if y > 25:
              c = midori[1]
            elif x < 10:
              c = midori[3]
            elif x < 21:
              c = midori[2]
            else:
              c = midori[1]
          set_px(img, x, y, c)

  # 3. Moss & Warty Stone Texture on Top Back Plane
  moss_patches = [
      (11, 8, moss[2]),
      (12, 8, moss[3]),
      (13, 8, moss[2]),
      (14, 9, moss[2]),
      (15, 9, moss[3]),
      (12, 9, moss[1]),
      (18, 9, midori[5]),
      (19, 10, midori[4]),
      (8, 11, midori[6]),
      (9, 11, midori[5]),
      (22, 12, midori[3]),
      (23, 13, midori[1]),
      (7, 15, midori[5]),
      (24, 16, midori[1]),
  ]
  for mx, my, mc in moss_patches:
    set_px(img, mx, my, mc)

  # 4. Two Raised Eye Knobs Above (Left knob: cx=9, cy=6; Right knob: cx=22, cy=6)
  for cx, is_left in ((9.0, True), (22.0, False)):
    cy = 6.5
    rx, ry = 4.2, 3.8
    for y in range(2, 11):
      for x in range(int(cx - 5), int(cx + 6)):
        d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
        if d <= 1.0:
          is_edge = False
          for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (((x + dx) - cx) / rx) ** 2 + (((y + dy) - cy) / ry) ** 2 > 1.0:
              is_edge = True
              break
          if is_edge:
            if y >= 9:
              set_px(img, x, y, midori[1])  # Blend base into head
            else:
              set_px(img, x, y, midori[0])
          else:
            if x < cx - 0.5 and y < cy:
              set_px(img, x, y, midori[6] if is_left else midori[5])
            elif x < cx + 1.0 and y < cy + 1.0:
              set_px(img, x, y, midori[4])
            else:
              set_px(img, x, y, midori[2])
    # Horizontal amphibian pupil slit on front of eye knob
    ix = int(cx)
    set_px(img, ix - 1, 7, kuro[0])
    set_px(img, ix, 7, kuro[0])
    set_px(img, ix + 1, 7, kuro[0])
    set_px(img, ix - 1, 6, midori[6])  # Upper eyelid glint

  # 5. Deep Rectangular Offering Slot in Mouth (x=7..24, y=16..23)
  # Carved stone lip bevel around the slot
  fill_rect(img, 6, 15, 25, 15, midori[1])  # Upper lip shadow
  fill_rect(img, 6, 16, 25, 23, midori[0])  # Outer slot frame
  fill_rect(img, 7, 16, 24, 16, midori[1])  # Top inner bevel
  fill_rect(img, 7, 17, 7, 22, midori[2])  # Left inner thickness (lit from right/top-left)
  fill_rect(img, 24, 17, 24, 22, midori[1])  # Right inner wall

  # Deep rectangular void inside mouth
  fill_rect(img, 8, 17, 23, 21, kuro[0])
  fill_rect(img, 8, 22, 23, 22, midori[2])  # Inner lower stone ledge of the slot
  fill_rect(img, 7, 23, 24, 23, midori[5])  # Bright top-lit lower lip rim!
  set_px(img, 7, 23, midori[4])
  set_px(img, 24, 23, midori[3])

  # Subtle mossy water drip from offering slot corner
  set_px(img, 10, 24, moss[2])
  set_px(img, 10, 25, foliage[1])
  set_px(img, 20, 24, moss[1])

  # 6. Broad Webbed Feet (Left foot: x=1..11, y=24..30; Right foot: x=20..30, y=24..30)
  # Left webbed foot
  fill_rect(img, 2, 25, 10, 29, midori[0])
  fill_rect(img, 3, 25, 9, 28, midori[3])
  # Three distinct toes with webbing on left foot
  for tx in (2, 5, 8):
    fill_rect(img, tx, 26, tx + 2, 29, midori[0])
    fill_rect(img, tx + 1, 26, tx + 1, 28, midori[5])
    set_px(img, tx + 1, 29, midori[3])
  # Webbing between toes
  set_px(img, 4, 27, midori[2])
  set_px(img, 4, 28, midori[1])
  set_px(img, 7, 27, midori[2])
  set_px(img, 7, 28, midori[1])

  # Right webbed foot (shaded slightly darker due to top-left light)
  fill_rect(img, 21, 25, 29, 29, midori[0])
  fill_rect(img, 22, 25, 28, 28, midori[2])
  for tx in (21, 24, 27):
    fill_rect(img, tx, 26, tx + 2, 29, midori[0])
    fill_rect(img, tx + 1, 26, tx + 1, 28, midori[4])
    set_px(img, tx + 1, 29, midori[2])
  set_px(img, 23, 27, midori[1])
  set_px(img, 23, 28, midori[1])
  set_px(img, 26, 27, midori[1])
  set_px(img, 26, 28, midori[1])

  return img


def make_grave_shroud():
  img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
  pavement = PALETTE_RGB["pavement"]
  concrete = PALETTE_RGB["concrete"]
  kuro = PALETTE_RGB["kuro"]
  ink = PALETTE_RGB["ink"]

  # Bindings x-positions (three black bindings pinching the folds)
  bindings = [10, 17, 24]

  # 1. Contact shadow beneath bundle (y=12..14)
  for x in range(2, 30):
    set_px(img, x, 13, ink[0])
    if 3 <= x <= 28:
      set_px(img, x, 14, ink[0])

  # 2. Body-length bundle of ash-gray linen (x=1..30)
  for x in range(1, 31):
    # Profile of the wrapped corpse: rounded head at left (x=2..9), pinched at bindings
    if x == 1:
      y0, y1 = 6, 10
    elif x == 2:
      y0, y1 = 4, 11
    elif 3 <= x <= 8:
      y0, y1 = 2, 12  # Rounded head
    elif x == 9:
      y0, y1 = 3, 12  # Neck taper
    elif x in (10, 11):
      y0, y1 = 4, 11  # Binding 1 pinch (neck)
    elif 12 <= x <= 16:
      y0, y1 = 2, 12  # Torso/chest bulge
    elif x in (17, 18):
      y0, y1 = 3, 11  # Binding 2 pinch (waist)
    elif 19 <= x <= 23:
      y0, y1 = 3, 12  # Hip/thigh bulge
    elif x in (24, 25):
      y0, y1 = 4, 11  # Binding 3 pinch (ankles)
    elif 26 <= x <= 28:
      y0, y1 = 3, 11  # Wrapped feet bundle
    elif x == 29:
      y0, y1 = 4, 10
    else:
      y0, y1 = 5, 9

    for y in range(y0, y1 + 1):
      if y == y0 or y == y1 or x == 1 or x == 30:
        set_px(img, x, y, pavement[0])
      else:
        # 3/4 Top plane (upper 40% of height) vs Near Front Face (lower 60%)
        mid_y = y0 + (y1 - y0) * 0.42
        if y <= mid_y:
          # Top plane lit from top-left
          if y == y0 + 1 and x < 24:
            set_px(img, x, y, pavement[6])
          else:
            set_px(img, x, y, pavement[5])
        elif y <= mid_y + 2:
          # Upper near side
          set_px(img, x, y, pavement[4])
        elif y < y1 - 1:
          # Lower near side
          set_px(img, x, y, pavement[3])
        else:
          # Underside fold near ground
          set_px(img, x, y, pavement[1])

  # 3. Rounded Head Shading & Facial Contours Under Linen (x=3..8, y=3..11)
  fill_rect(img, 4, 3, 7, 4, concrete[6])  # Bright forehead crown highlight
  set_px(img, 5, 5, concrete[6])  # Nose bump under cloth
  set_px(img, 6, 6, pavement[2])  # Eye socket / cheek hollow shadow
  set_px(img, 8, 5, pavement[2])  # Neck crease shadow
  set_px(img, 8, 6, pavement[1])
  set_px(img, 9, 7, pavement[1])

  # 4. Longitudinal Tension Folds Pinched Across the Near Side Between Bindings
  # Torso folds (x=11..16)
  for x in range(11, 17):
    set_px(img, x, 5, concrete[5])  # Upper ridge highlight
    set_px(img, x, 6, pavement[2])  # Deep crease shadow
    set_px(img, x, 8, pavement[5])  # Near-side fold highlight
    set_px(img, x, 9, pavement[1])  # Near-side lower crease

  # Legs folds (x=18..23)
  for x in range(18, 24):
    set_px(img, x, 5, concrete[5])
    set_px(img, x, 7, pavement[2])
    set_px(img, x, 8, pavement[4])
    set_px(img, x, 10, pavement[1])

  # Feet bundle folds (x=25..28)
  for x in range(25, 29):
    set_px(img, x, 5, concrete[5])
    set_px(img, x, 7, pavement[2])
    set_px(img, x, 8, pavement[4])

  # 5. Three Black Bindings Pinching the Folds Across Its Near Side
  # Binding 1 (x=10..11), Binding 2 (x=17..18), Binding 3 (x=24..25)
  binding_specs = [
      (10, 4, 11),
      (17, 3, 11),
      (24, 4, 11),
  ]
  for bx, by0, by1 in binding_specs:
    # Subtle dark pinch shadow immediately adjacent to the binding
    for py in range(by0 + 1, by1):
      set_px(img, bx - 1, py, pavement[1])
      set_px(img, bx + 2, py, pavement[1])

    # Draw the 2px wide black binding strap wrapping top-to-bottom
    for y in range(by0, by1 + 1):
      if y == by0 or y == by1:
        set_px(img, bx, y, kuro[0])
        set_px(img, bx + 1, y, kuro[0])
      elif y == by0 + 1:
        # Top plane of black strap catches light
        set_px(img, bx, y, kuro[3])
        set_px(img, bx + 1, y, kuro[2])
      elif y < by1 - 2:
        # Near-side vertical strap + knot bulge
        set_px(img, bx, y, kuro[2])
        set_px(img, bx + 1, y, kuro[1])
      else:
        # Bottom shadow of strap
        set_px(img, bx, y, kuro[0])
        set_px(img, bx + 1, y, kuro[0])

    # Distinct knot pinching the folds on the near side (around y=8..9)
    ky = by0 + (by1 - by0) // 2 + 1
    set_px(img, bx, ky, kuro[4])  # Knot top-left highlight
    set_px(img, bx + 1, ky, kuro[2])
    set_px(img, bx, ky + 1, kuro[0])  # Knot under-shadow
    set_px(img, bx - 1, ky, pavement[5])  # Pinched linen highlight next to knot
    set_px(img, bx + 2, ky, pavement[5])

  return img


def main():
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = sys.argv[1]
  os.makedirs(out_dir, exist_ok=True)

  sprites = {
      "fa-iron-maiden": make_iron_maiden(),
      "fa-drowned-idol": make_drowned_idol(),
      "fa-grave-shroud": make_grave_shroud(),
  }

  for sprite_id, img in sprites.items():
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    validate_and_save(img, out_path)


if __name__ == "__main__":
  main()