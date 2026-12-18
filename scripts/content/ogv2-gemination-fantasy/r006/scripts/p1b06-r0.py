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


P = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_HEX.items()
}
VALID_RGB = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def put_grid(img, rows, cmap, x0=0, y0=0):
  pix = img.load()
  w, h = img.size
  for dy, row in enumerate(rows):
    y = y0 + dy
    if not (0 <= y < h):
      continue
    for dx, ch in enumerate(row):
      x = x0 + dx
      if not (0 <= x < w) or ch == ".":
        continue
      pix[x, y] = cmap[ch]


def verify_and_save(img, out_dir, sprite_id):
  w, h = img.size
  pix = img.load()
  for y in range(h):
    for x in range(w):
      r, g, b, a = pix[x, y]
      if a not in (0, 255):
        raise ValueError(
            f"Invalid alpha {a} at ({x},{y}) in {sprite_id}"
        )
      if a == 255 and (r, g, b) not in VALID_RGB:
        raise ValueError(
            f"Invalid color {(r,g,b)} at ({x},{y}) in {sprite_id}"
        )
  os.makedirs(out_dir, exist_ok=True)
  img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


def make_grave_urn():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  k = P["kuro"]
  cr = P["cream"]
  pv = P["pavement"]
  cmap = {
      "0": k[0],
      "1": k[1],
      "2": k[2],
      "3": k[3],
      "4": k[4],
      "5": k[5],
      "6": k[6],
      "b": cr[0],
      "c": cr[1],
      "d": cr[2],
      "e": cr[3],
      "f": cr[4],
      "g": cr[5],
      "s": pv[0],
      "t": pv[1],
  }
  # 16x32 pixel grid: 3/4 top-down black ceramic funerary urn with bone knob,
  # wide top lid plane & rim ellipse, two lug handles, vertical ribbed belly, flared foot
  rows = [
      "................",  # 0
      "................",  # 1
      "......bbbb......",  # 2  bone knob top
      ".....bggfeb.....",  # 3  bone knob lit top-left
      ".....bfedcb.....",  # 4  bone knob front/base
      "....00bbbb00....",  # 5  domed lid upper curve
      "...0345432100...",  # 6  domed lid top plane (lit top-left)
      "..035654432210..",  # 7  domed lid top plane widest
      "..024433221100..",  # 8  lid lower edge sitting in mouth
      "..034554433210..",  # 9  urn mouth rim front lip (3/4 ellipse)
      "...0123221100...",  # 10 constricted neck under rim
      "..002343322100..",  # 11 upper shoulder transition
      ".02035654432100.",  # 12 shoulder + top of left/right lug handles
      "0340466544321020",  # 13 upper belly + lug handle loops
      "0410345433211030",  # 14 horizontal rib groove + handle hole shadow
      "0320456434231020",  # 15 vertical fluted ribs on belly + handle bottom
      ".00045643423100.",  # 16 widest ribbed belly (3 fluted ridges)
      "..0345643423110.",  # 17 widest ribbed belly
      "..0345543422110.",  # 18 mid ribbed belly
      "..0234532322100.",  # 19 lower ribbed belly
      "..0023432211000.",  # 20 lower belly tapering
      "...01233221100..",  # 21 lower bowl taper
      "....012321100...",  # 22 narrow stem above foot
      "....023432110...",  # 23 stem collar ring
      "...02345432110..",  # 24 flared foot top plane (3/4 ellipse)
      "..0245544322110.",  # 25 flared foot front face
      "..0123322111000.",  # 26 flared foot base rim
      "..s00111110000s.",  # 27 bottom edge + contact shadow
      "..stsssssssssts.",  # 28 soft opaque contact shadow
      "...ttttttttttt..",  # 29 soft opaque contact shadow
      "................",  # 30
      "................",  # 31
  ]
  put_grid(img, rows, cmap)
  return img


def make_leech_jar():
  img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
  md = P["midori"]
  gr = P["green"]
  tl = P["teal"]
  cd = P["cedar"]
  kr = P["kuro"]
  ak = P["aka"]
  pv = P["pavement"]
  cmap = {
      # Cork ramp (cedar)
      "c": cd[0],
      "d": cd[1],
      "e": cd[2],
      "f": cd[3],
      "g": cd[4],
      "h": cd[5],
      "i": cd[6],
      # Green glass outline & body shades (midori + green + teal)
      "0": md[0],
      "1": md[1],
      "2": md[2],
      "3": md[3],
      "4": md[4],
      "5": md[5],
      "6": md[6],
      "7": md[7],
      "G": gr[2],
      "H": gr[3],
      "I": gr[4],
      "T": tl[2],
      "U": tl[3],
      # Thick black leech (kuro + aka sucker detail)
      "k": kr[0],
      "l": kr[1],
      "m": kr[2],
      "n": kr[3],
      "r": ak[2],
      # Contact shadow
      "s": pv[0],
      "t": pv[1],
  }
  # 16x32 pixel grid: 3/4 top-down fat green glass jar, broad cork in neck,
  # thick black leech curled against front glass
  rows = [
      "................",  # 0
      "................",  # 1
      "....cccccccc....",  # 2  broad cork top back edge
      "...cghiiiihgc...",  # 3  cork top plane (3/4 ellipse, lit top-left)
      "...chigfghgfec..",  # 4  cork top plane with pore texture
      "...cfedffeddc...",  # 5  cork front cylindrical face above rim
      "..00cddddddcc00.",  # 6  glass neck back rim wrapping cork
      "..056cddddcc420.",  # 7  thick glass lip & cork seated inside neck
      "..0467655443310.",  # 8  front glass neck rim ellipse
      "...02454433210..",  # 9  short constricted neck (cork bottom visible through glass)
      "..0356765443210.",  # 10 jar shoulder top plane sloping out
      ".046776554433210",  # 11 broad 3/4 glass shoulder (bright top-left specular)
      "0367754443332210",  # 12 shoulder-to-belly curve
      "0477543kkll32210",  # 13 upper belly + leech head/anterior sucker start
      "047643klrnmk2210",  # 14 leech anterior sucker (aka[2] oral ring) on glass
      "046543kmnmlk3210",  # 15 leech upper body curving left
      "03653klmnmk33210",  # 16 leech body segmented highlight
      "03653kmnmlk3T210",  # 17 leech thick mid-body curving down
      "03653klmnmkTT210",  # 18 leech mid-body + liquid meniscus line inside jar
      "03554kmnmnlkT210",  # 19 leech curving toward bottom-right
      "035543klmnmnk210",  # 20 leech lower curve
      "0256433klnmnlk10",  # 21 leech lower loop + rear sucker
      "02465433kllmlk10",  # 22 leech posterior sucker pressed on front glass
      "023565433kkkk110",  # 23 lower belly + shadow under leech
      "0124565443322110",  # 24 thick green glass base ring (3/4 inner ellipse)
      ".01235654432210.",  # 25 flattened glass base outer wall
      "..001234332100..",  # 26 flattened bottom resting edge
      "..ss00000000ss..",  # 27 contact shadow hugging base
      "...stssssssst...",  # 28 soft opaque contact shadow
      "....tttttttt....",  # 29
      "................",  # 30
      "................",  # 31
  ]
  put_grid(img, rows, cmap)
  return img


def make_bone_wheel():
  img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
  pix = img.load()

  k = P["kuro"]  # Black wooden wheel ramp (8 shades)
  st = P["stone"]  # Stone chocks ramp (7 shades)
  cr = P["cream"]  # Pale thighbones & skull ramp (7 shades)
  ch = P["cha"]  # Leather lashings ramp
  pv = P["pavement"]  # Contact shadow ramp

  # 1. Ground contact shadow under wheel and stone chocks (y=25..30)
  for y in range(25, 31):
    for x in range(2, 30):
      dx = (x - 15.5) / 13.5
      dy = (y - 27.5) / 3.0
      d = dx * dx + dy * dy
      if d <= 1.0:
        pix[x, y] = pv[0] if d < 0.65 else pv[1]

  # 2. Back half of stone chocks cradle (behind wheel lower rim)
  # Left chock back part & Right chock back part
  for y in range(21, 27):
    for x in range(3, 11):
      pix[x, y] = st[0] if (x == 3 or y == 21 or y == 26) else st[2]
    for x in range(21, 29):
      pix[x, y] = st[0] if (x == 28 or y == 21 or y == 26) else st[1]

  # 3. Black wooden wheel in 3/4 top-down view (leaning back slightly)
  # Top/back rim thickness visible at top-left/top, deep inner rim wall visible inside bottom-right,
  # wide front face of wooden felloe (rim) with wood grain segments & iron-rivet accents.
  cx, cy_front = 15.5, 15.5
  cy_back = 13.5  # shifted up 2px to expose broad 3/4 top plane of wheel rim & spokes

  # Draw back/top extruded thickness of wooden wheel first
  for y in range(1, 28):
    for x in range(2, 30):
      dx = (x - cx) / 13.0
      dy = (y - cy_back) / 11.5
      r = math.sqrt(dx * dx + dy * dy)
      if 0.66 <= r <= 1.02:
        if r >= 0.94 or r <= 0.72:
          pix[x, y] = k[0]
        else:
          # Top-left of top thickness gets bright top plane light!
          if y < 10 and x < 20:
            pix[x, y] = k[5] if (x + y) % 3 != 0 else k[4]
          elif y < 14:
            pix[x, y] = k[4] if x < 16 else k[3]
          else:
            pix[x, y] = k[2] if x < 16 else k[1]

  # Connect top plane to front plane along outer & inner cylinders
  for y in range(3, 28):
    for x in range(2, 30):
      dx = (x - cx) / 13.0
      dy_f = (y - cy_front) / 11.5
      r_f = math.sqrt(dx * dx + dy_f * dy_f)
      if 0.65 <= r_f <= 1.02:
        # Outer border of front face or inner border of front face
        if r_f >= 0.94:
          # Top outer edge blends with top plane; bottom outer edge is k[0] outline
          pix[x, y] = k[0] if y > 13 else k[2]
        elif r_f <= 0.71:
          pix[x, y] = k[0]
        else:
          # Front face of black wooden wheel rim
          angle = math.atan2(y - cy_front, x - cx)
          # Lit from top-left (-2.35 rad)
          light = math.cos(angle + 2.3)
          # Wood plank joints every ~45 degrees
          joint = any(
              abs(((angle - a + math.pi) % (2 * math.pi)) - math.pi) < 0.07
              for a in (-2.35, -0.78, 0.78, 2.35)
          )
          if joint:
            pix[x, y] = k[1]
          elif light > 0.55:
            pix[x, y] = k[4] if r_f > 0.82 else k[3]
          elif light > -0.15:
            pix[x, y] = k[3] if r_f > 0.80 else k[2]
          else:
            pix[x, y] = k[2] if r_f < 0.82 else k[1]

  # Reinforce crisp outer silhouette of wheel in k[0]
  for y in range(1, 29):
    for x in range(1, 31):
      if pix[x, y][3] == 0:
        continue
      # Check if pixel belongs to wheel (kuro colors) and touches transparent
      if pix[x, y] in k:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
          if not (0 <= nx < 32 and 0 <= ny < 32) or pix[nx, ny][3] == 0:
            pix[x, y] = k[0]
            break

  # Highlight the 3/4 top edge of the wheel rim (y=2..6) so top plane is unmistakably readable
  for x in range(10, 22):
    for y in range(2, 5):
      if pix[x, y] in k and pix[x, y] != k[0]:
        pix[x, y] = k[6] if (y == 2 and 12 <= x <= 18) else k[5]

  # 4. Pale thighbones (femurs) lashed across the rim as X-spokes + vertical/horizontal crossbars
  def draw_bone_spoke(x0, y0, x1, y1):
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
    pts = []
    for i in range(steps + 1):
      t = i / float(steps)
      px = int(round(x0 + (x1 - x0) * t))
      py = int(round(y0 + (y1 - y0) * t))
      pts.append((px, py))

    # Draw bone outline (cr[0]) with thick epiphysis knuckles (condyles) at ends
    for i, (px, py) in enumerate(pts):
      t = i / float(len(pts) - 1)
      is_end = t < 0.18 or t > 0.82
      rad = 2 if is_end else 1
      for oy in range(-rad, rad + 1):
        for ox in range(-rad, rad + 1):
          if abs(ox) + abs(oy) <= rad + (1 if is_end else 0):
            bx, by = px + ox, py + oy
            if 0 <= bx < 32 and 0 <= by < 32:
              pix[bx, by] = cr[0]

    # Fill bone core (3/4 top-left lit: top-left edge cr[5]/cr[6], center cr[4], bottom-right cr[2])
    for i, (px, py) in enumerate(pts):
      t = i / float(len(pts) - 1)
      is_end = t < 0.18 or t > 0.82
      pix[px, py] = cr[5] if (px + py) < 30 else cr[4]
      if 0 <= py - 1 < 32:
        pix[px, py - 1] = cr[5] if is_end else cr[4]
      if 0 <= px - 1 < 32:
        pix[px - 1, py] = cr[5] if is_end else cr[4]
      if is_end:
        # Condyle dual-knuckle bumps
        for ox, oy, col in ((-1, -1, cr[6]), (1, -1, cr[4]), (-1, 1, cr[3]), (1, 1, cr[2])):
          if 0 <= px + ox < 32 and 0 <= py + oy < 32:
            pix[px + ox, py + oy] = col
      else:
        if 0 <= py + 1 < 32 and pix[px, py + 1] != cr[0]:
          pix[px, py + 1] = cr[2]

  # Four long thighbones lashed across the wheel rim in X and + formation
  draw_bone_spoke(6, 6, 25, 23)    # Top-left to bottom-right diagonal femur
  draw_bone_spoke(25, 6, 6, 23)    # Top-right to bottom-left diagonal femur
  draw_bone_spoke(15, 4, 16, 24)   # Vertical femur spoke

  # 5. Leather lashings (cha ramp) binding the thighbone ends across the black wooden rim
  lashing_centers = [
      (6, 6),
      (25, 6),
      (6, 22),
      (25, 22),
      (15, 4),
      (16, 24),
  ]
  for lx, ly in lashing_centers:
    for oy in range(-1, 2):
      for ox in range(-2, 3):
        bx, by = lx + ox, ly + oy
        if 0 <= bx < 32 and 0 <= by < 32:
          if abs(ox) == 2 or abs(oy) == 1:
            pix[bx, by] = ch[0]
          else:
            pix[bx, by] = ch[4] if ox <= 0 else ch[2]

  # 6. Heavy stone chocks wedged under left and right lower sides of wheel (3/4 top-down)
  # Each chock has a flat angled top plane (lit st[5]/st[4]) and darker front/side faces (st[3]/st[2]/st[1])
  left_chock = [
      "........0000....",  # y=19
      ".......056540...",  # y=20 top plane of left wedge chock
      "......05665420..",  # y=21 top plane
      ".....045543210..",  # y=22 top bevel to front face
      "....0443322110..",  # y=23 front & inner sloped face gripping wheel
      "....0333221110..",  # y=24 front face
      "....0222111100..",  # y=25 lower base
      ".....00000000...",  # y=26 bottom outline
  ]
  right_chock = [
      "....0000........",  # y=19
      "...045540.......",  # y=20 top plane of right wedge chock
      "..03455430......",  # y=21 top plane
      "..023443210.....",  # y=22 top bevel
      "..0123322110....",  # y=23 front & outer face
      "..0122211110....",  # y=24 front face
      "..0011111000....",  # y=25 lower base
      "...00000000.....",  # y=26 bottom outline
  ]
  st_map = {str(i): st[i] for i in range(7)}
  put_grid(img, left_chock, st_map, x0=1, y0=19)
  put_grid(img, right_chock, st_map, x0=19, y0=19)

  # 7. Single skull covering the front hub (centered around x=11..20, y=10..20)
  # 3/4 top-down cranium dome on top, dark eye sockets, nasal cavity, cheekbones & teeth
  skull_rows = [
      "...bbbbbb...",  # 10 top outline of cranium
      "..bffffffb..",  # 11 broad top plane of skull dome (brightest cr[5]/cr[6])
      ".bfggggffeb.",  # 12 cranium dome top-left highlight
      ".bffeeeeddb.",  # 13 forehead brow ridge
      ".be00ee00db.",  # 14 dark eye sockets (kuro[0]) under brow
      ".bd00ec00cb.",  # 15 deep orbits + nasal bridge
      "..bded0ddcb.",  # 16 zygomatic cheekbones + nasal cavity (0)
      "...bdeddcb..",  # 17 upper jaw maxilla
      "...bcbbbcb..",  # 18 tooth row divisions
      "....bdedb...",  # 19 mandible / lower jaw
      ".....bbb....",  # 20 chin outline
  ]
  skull_map = {
      "0": k[0],
      "b": cr[0],
      "c": cr[1],
      "d": cr[2],
      "e": cr[3],
      "f": cr[5],
      "g": cr[6],
  }
  put_grid(img, skull_rows, skull_map, x0=10, y0=10)

  return img


def main():
  random.seed(42)
  if len(sys.argv) < 2:
    out_dir = "."
  else:
    out_dir = str(pathlib.Path(sys.argv[1]))

  sprites = {
      "fa-grave-urn": make_grave_urn(),
      "fa-bone-wheel": make_bone_wheel(),
      "fa-leech-jar": make_leech_jar(),
  }

  for sprite_id, img in sprites.items():
    verify_and_save(img, out_dir, sprite_id)


if __name__ == "__main__":
  main()