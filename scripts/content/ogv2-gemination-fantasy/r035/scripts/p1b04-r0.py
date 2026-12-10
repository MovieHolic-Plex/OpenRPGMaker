import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def validate_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_sunken_treasure_scoop():
    """32x16: Heavy bronze crown tilted in a low drift of sand, 3 blunt points breaking ridge, square green gem on front band."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    sand = P["cream"]       # 0..6: #5e4f5c .. #faf3dc
    straw = P["straw"]      # 0..5: warm sand shadows
    bronze = P["floorwood"] # 0..5: #3c1e24, #5c3020, #804818, #a4662c, #c48a48, #dcb070
    patina = P["midori"]    # subtle bronze tarnish / dark shadows
    gem = P["green"]        # 0..5: #0e2a2c .. #a0dca0

    # --- Soft contact shadow under sand drift ---
    hline(img, 3, 28, 15, sand[0])
    hline(img, 2, 29, 14, sand[0])

    # --- Background sand drift (behind tilted crown) ---
    sand_back = [
        (7, 23, 6, sand[4]),
        (5, 25, 7, sand[4]),
        (3, 27, 8, sand[3]),
        (2, 29, 9, sand[3]),
        (1, 30, 10, sand[2]),
        (1, 30, 11, sand[2]),
        (1, 30, 12, sand[1]),
        (2, 29, 13, sand[1]),
    ]
    for x1, x2, y, c in sand_back:
        hline(img, x1, x2, y, c)

    # Top sand ridge light plane (top-left lit 3/4 view)
    hline(img, 8, 17, 6, sand[5])
    hline(img, 6, 15, 7, sand[6])
    hline(img, 4, 11, 8, sand[5])
    hline(img, 3, 8, 9, sand[4])
    hline(img, 22, 26, 8, sand[3])
    hline(img, 24, 28, 9, sand[2])

    # Outline back sand mound with sand[0] / straw[0]
    for x in range(7, 24):
        put(img, x, 5, sand[0])
    for x in (5, 6):
        put(img, x, 6, sand[0])
    for x in (24, 25):
        put(img, x, 6, sand[0])
    for x in (3, 4):
        put(img, x, 7, sand[0])
    for x in (26, 27):
        put(img, x, 7, sand[0])
    put(img, 2, 8, sand[0])
    for x in (28, 29):
        put(img, x, 8, sand[0])
    put(img, 1, 9, sand[0])
    put(img, 30, 9, sand[0])
    vline(img, 0, 10, 12, sand[0])
    vline(img, 31, 10, 12, sand[0])
    put(img, 1, 13, sand[0])
    put(img, 30, 13, sand[0])

    # --- Heavy Bronze Crown (tilted down to the right, 3/4 view showing interior hollow & thick rims) ---
    # Back inner rim of crown (visible because 3/4 top-down view looks into the tilted circlet)
    hline(img, 10, 20, 3, bronze[0])
    hline(img, 9, 21, 4, bronze[1])
    hline(img, 9, 21, 5, bronze[1])
    hline(img, 10, 20, 6, bronze[0])
    # Interior hollow shading (left inner wall catches dark shadow, right inner wall catches top-left light)
    hline(img, 10, 14, 4, bronze[0])
    hline(img, 15, 20, 4, bronze[2])
    hline(img, 17, 20, 5, bronze[3])

    # Three blunt points breaking the ridge (Left: high, Center: highest/front, Right: tilted lower)
    # Left blunt point (x=8..11, y=1..6)
    rect(img, 8, 2, 11, 7, bronze[3])
    hline(img, 8, 11, 1, bronze[0])     # top outline
    vline(img, 7, 2, 8, bronze[0])      # left outline
    vline(img, 12, 2, 5, bronze[0])     # right outline of point
    hline(img, 8, 10, 2, bronze[5])     # blunt top plane highlight
    vline(img, 8, 3, 7, bronze[4])      # left lit bevel
    vline(img, 11, 3, 6, bronze[2])     # right shaded bevel

    # Center blunt point (x=14..17, y=0..7)
    rect(img, 14, 1, 17, 8, bronze[3])
    hline(img, 14, 17, 0, bronze[0])    # top outline
    vline(img, 13, 1, 6, bronze[0])     # left outline
    vline(img, 18, 1, 6, bronze[0])     # right outline
    hline(img, 14, 16, 1, bronze[5])    # blunt top plane highlight
    put(img, 17, 1, bronze[4])
    vline(img, 14, 2, 7, bronze[4])     # lit left face
    vline(img, 17, 2, 7, bronze[2])     # shaded right face

    # Right blunt point (tilted lower: x=20..23, y=2..9)
    rect(img, 20, 3, 23, 9, bronze[2])
    hline(img, 20, 23, 2, bronze[0])    # top outline
    vline(img, 19, 3, 6, bronze[0])     # left outline
    vline(img, 24, 3, 9, bronze[0])     # right outline
    hline(img, 20, 22, 3, bronze[4])    # blunt top plane
    vline(img, 20, 4, 8, bronze[3])
    vline(img, 23, 4, 9, bronze[1])

    # Front heavy crown band (tilted: left around y=6..10, center y=6..11, right y=7..11)
    for x in range(8, 24):
        tilt = (x - 8) // 5  # 0 on left, 1 mid, 2-3 right
        y_top = 5 + (1 if x >= 19 else 0)
        y_bot = 10 + (1 if x >= 13 else 0)
        for y in range(y_top, y_bot + 1):
            if x < 12:
                c = bronze[4] if y <= y_top + 1 else bronze[3]
            elif x < 19:
                c = bronze[3] if y <= y_top + 1 else bronze[2]
            else:
                c = bronze[2] if y <= y_top + 1 else bronze[1]
            put(img, x, y, c)

    # Top bevel ridge along the front band between points
    hline(img, 11, 13, 5, bronze[5])
    hline(img, 18, 20, 6, bronze[4])
    # Heavy lower rim highlight & groove before dipping into sand
    hline(img, 8, 12, 9, bronze[4])
    hline(img, 9, 13, 8, bronze[2])
    hline(img, 18, 22, 9, bronze[1])
    # Subtle verdigris tarnish pixel on shaded right bronze
    put(img, 21, 8, patina[2])
    put(img, 22, 9, patina[1])

    # Crown side outlines
    vline(img, 7, 2, 10, bronze[0])
    vline(img, 24, 3, 10, bronze[0])

    # --- Square Green Gem exposed on the front band (x=13..17, y=6..10) ---
    rect(img, 13, 6, 17, 10, gem[0])     # dark gem bezel/outline
    rect(img, 14, 7, 16, 9, gem[3])      # square green gem body (3x3 core inside 5x5 setting)
    put(img, 14, 7, gem[5])              # top-left bright specular facet
    put(img, 15, 7, gem[4])
    put(img, 14, 8, gem[4])
    put(img, 16, 8, gem[2])              # right shaded facet
    put(img, 15, 9, gem[2])
    put(img, 16, 9, gem[1])              # bottom-right deep emerald shade
    # Gold/bronze prongs at corners of setting
    put(img, 13, 6, bronze[5])
    put(img, 17, 6, bronze[3])
    put(img, 13, 10, bronze[2])

    # --- Foreground overlapping sand drift (scoop/crest burying the tilted base of the crown) ---
    # Left sand overlap burying lower-left edge of crown
    hline(img, 4, 11, 10, sand[5])
    hline(img, 3, 12, 11, sand[4])
    hline(img, 2, 14, 12, sand[3])
    # Dip in sand in front of the gem so the square green gem is clearly exposed!
    hline(img, 13, 17, 11, straw[1])     # shadow cast by crown onto sand scoop
    hline(img, 12, 18, 12, sand[3])
    # Right sand swell burying the tilted right side of the crown deeply
    hline(img, 19, 25, 10, sand[4])
    hline(img, 18, 27, 11, sand[3])
    hline(img, 15, 29, 12, sand[2])
    hline(img, 3, 28, 13, sand[2])
    hline(img, 5, 26, 13, straw[2])

    # Foreground sand ridge crisp highlights & grain texture
    hline(img, 5, 10, 10, sand[6])
    put(img, 7, 11, sand[5])
    put(img, 19, 10, sand[5])
    put(img, 20, 10, sand[5])
    put(img, 15, 12, sand[4])
    put(img, 23, 11, straw[3])
    put(img, 26, 12, sand[1])
    put(img, 9, 12, straw[3])
    put(img, 4, 12, sand[2])

    # Cast shadow of crown onto right sand drift
    put(img, 25, 9, straw[1])
    put(img, 25, 10, straw[1])
    put(img, 24, 10, bronze[0])

    return img


def draw_bat_roost_statue():
    """32x32: Seated black basalt bat statue wraps heavy folded wings around body, 2 pointed ears above shoulders, square chiseled plinth below."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    basalt = P["kuro"]      # 0..7: #14121f, #201e30, #2f2e42, #414257, #575a6c, #727685, #949aa2, #b9bdbc
    plinth = P["ibushi"]    # 0..7: slightly warmer dark carved basalt/stone for plinth distinction
    asph = P["asphalt"]     # 0..5: contact shadow & subtle stone variation

    # --- Opaque ground contact shadow ---
    hline(img, 5, 26, 31, basalt[0])
    hline(img, 3, 28, 30, basalt[0])
    hline(img, 3, 28, 29, asph[0])

    # --- Square Chiseled Plinth (x=4..27, y=20..30) in strict 3/4 top-down view ---
    # Top flat plane of square plinth: y=20..24 (5px deep top plane above 6px front face -> clear 3/4 view)
    rect(img, 4, 20, 27, 29, plinth[0])  # outer dark outline

    # Top plane surface (x=5..26, y=21..23)
    rect(img, 5, 21, 26, 23, plinth[4])
    hline(img, 5, 25, 21, plinth[5])     # back-top lit edge
    vline(img, 5, 21, 23, plinth[5])     # left lit edge of top plane
    hline(img, 6, 20, 23, plinth[5])     # front bevel highlight of top slab
    hline(img, 21, 26, 23, plinth[4])

    # Front chiseled face of plinth (y=24..29)
    # Upper overhanging cornice band (y=24..25)
    hline(img, 5, 26, 24, plinth[3])
    hline(img, 5, 14, 24, plinth[4])     # left side catches top-left light
    hline(img, 22, 26, 24, plinth[2])    # right side shaded
    hline(img, 5, 26, 25, plinth[1])     # undercut shadow groove below cornice

    # Recessed chiseled middle dado panel & flared base (y=26..29)
    rect(img, 5, 26, 26, 28, plinth[2])
    rect(img, 6, 26, 14, 28, plinth[3])  # lit left face
    rect(img, 20, 26, 26, 28, plinth[1]) # shaded right face
    # Chiseled inset rectangular relief on front face
    hline(img, 8, 23, 26, plinth[1])
    hline(img, 8, 22, 28, plinth[4])     # bottom inner bevel catches upward/top-left light
    hline(img, 18, 23, 28, plinth[2])
    vline(img, 8, 26, 28, plinth[1])
    vline(img, 23, 26, 28, plinth[3])
    # Chisel chips/notches for weathered carved stone feel
    put(img, 12, 24, plinth[5])
    put(img, 13, 25, plinth[0])
    put(img, 19, 23, plinth[2])
    put(img, 19, 24, plinth[1])
    put(img, 7, 29, plinth[2])
    hline(img, 5, 26, 29, plinth[1])
    hline(img, 5, 12, 29, plinth[2])
    hline(img, 4, 27, 30, plinth[0])

    # Contact shadow of seated bat on top plane of plinth
    hline(img, 7, 24, 22, basalt[0])
    hline(img, 8, 24, 21, basalt[1])

    # --- Seated Black Basalt Bat Statue (x=6..25, y=1..22) ---
    # Two pointed ears rising prominently above the shoulders (Left ear: x=9..13, y=1..7; Right ear: x=18..22, y=1..7)
    # Left ear
    put(img, 10, 1, basalt[0])
    hline(img, 9, 11, 2, basalt[0])
    put(img, 10, 2, basalt[5])
    hline(img, 9, 12, 3, basalt[0])
    put(img, 10, 3, basalt[5])
    put(img, 11, 3, basalt[3])
    hline(img, 9, 12, 4, basalt[0])
    put(img, 10, 4, basalt[4])
    put(img, 11, 4, basalt[1])           # inner ear hollow
    hline(img, 9, 13, 5, basalt[0])
    put(img, 10, 5, basalt[4])
    put(img, 11, 5, basalt[1])
    put(img, 12, 5, basalt[2])
    hline(img, 9, 13, 6, basalt[3])
    put(img, 9, 6, basalt[0])
    put(img, 11, 6, basalt[1])

    # Right ear
    put(img, 21, 1, basalt[0])
    hline(img, 20, 22, 2, basalt[0])
    put(img, 21, 2, basalt[4])
    hline(img, 19, 22, 3, basalt[0])
    put(img, 20, 3, basalt[3])
    put(img, 21, 3, basalt[2])
    hline(img, 19, 22, 4, basalt[0])
    put(img, 20, 4, basalt[1])           # inner ear hollow
    put(img, 21, 4, basalt[2])
    hline(img, 18, 22, 5, basalt[0])
    put(img, 19, 5, basalt[2])
    put(img, 20, 5, basalt[1])
    put(img, 21, 5, basalt[2])
    hline(img, 18, 22, 6, basalt[2])
    put(img, 22, 6, basalt[0])
    put(img, 20, 6, basalt[1])

    # Top of head & brow plane (3/4 top-down crown of bat head: y=5..8, x=12..19)
    hline(img, 13, 18, 5, basalt[0])
    hline(img, 12, 19, 6, basalt[4])
    hline(img, 13, 16, 6, basalt[5])     # top-left lit skull crown
    hline(img, 12, 19, 7, basalt[4])
    hline(img, 13, 16, 7, basalt[5])
    hline(img, 17, 19, 7, basalt[3])

    # Heavy hunched wing-shoulders (top 3/4 planes on left & right of head, y=7..11)
    # Left shoulder & thumb-claw ridge (strongly lit from top-left)
    for y, (x1, x2) in enumerate([(7, 11), (6, 11), (6, 11), (6, 11)], start=7):
        hline(img, x1, x2, y, basalt[4])
        put(img, x1, y, basalt[0])       # outer outline
    put(img, 8, 6, basalt[0])
    put(img, 7, 7, basalt[0])
    hline(img, 8, 10, 7, basalt[5])      # top plane of left folded wing shoulder
    hline(img, 7, 10, 8, basalt[6])      # bright basalt specular on thumb joint
    hline(img, 7, 9, 9, basalt[5])

    # Right shoulder & thumb-claw ridge (shaded side, still shows 3/4 top plane)
    for y, (x1, x2) in enumerate([(20, 24), (20, 25), (20, 25), (20, 25)], start=7):
        hline(img, x1, x2, y, basalt[2])
        put(img, x2, y, basalt[0])       # outer outline
    put(img, 23, 6, basalt[0])
    put(img, 24, 7, basalt[0])
    hline(img, 21, 23, 7, basalt[4])     # top plane of right wing shoulder
    hline(img, 21, 24, 8, basalt[3])
    hline(img, 22, 24, 9, basalt[2])

    # Bat Face / Snout (x=12..19, y=8..11) carved in stone
    rect(img, 12, 8, 19, 11, basalt[3])
    # Sculpted brow ridge
    hline(img, 12, 14, 8, basalt[5])
    hline(img, 17, 19, 8, basalt[4])
    # Deep carved stone eye sockets
    hline(img, 12, 13, 9, basalt[0])
    hline(img, 18, 19, 9, basalt[0])
    put(img, 13, 9, basalt[1])
    put(img, 18, 9, basalt[1])
    # Broad bat nose leaf / snout bridge
    rect(img, 15, 8, 16, 10, basalt[4])
    put(img, 15, 8, basalt[5])
    put(img, 15, 10, basalt[1])          # left nostril slit
    put(img, 16, 10, basalt[0])          # right nostril slit
    hline(img, 13, 18, 11, basalt[1])    # shadow under chin/jaw

    # --- Heavy Folded Wings Wrapping Around Body (y=10..21, x=6..25) ---
    for y in range(10, 22):
        if y <= 16:
            xl, xr = 6, 25
        elif y <= 19:
            xl, xr = 7, 24
        else:
            xl, xr = 8, 23
        hline(img, xl, xr, y, basalt[2])
        put(img, xl, y, basalt[0])
        put(img, xr, y, basalt[0])

    # Left wing heavy folded cloak planes wrapping diagonally across chest (top-left lit)
    # Outer left wing ridge (arm bone)
    vline(img, 7, 10, 16, basalt[5])
    vline(img, 8, 10, 18, basalt[4])
    vline(img, 8, 17, 19, basalt[4])
    # Diagonal wing membrane folds & finger-bone ridges wrapping left-to-center
    for step in range(8):
        # Upper diagonal ridge
        put(img, 9 + step, 11 + step // 2, basalt[5])
        put(img, 9 + step, 12 + step // 2, basalt[4])
        put(img, 9 + step, 13 + step // 2, basalt[3])
        # Deep fold crease under upper wing wrap
        put(img, 9 + step, 14 + step // 2, basalt[1])
        # Second lower wing pleat
        put(img, 9 + step, 15 + step // 2, basalt[4])
        put(img, 9 + step, 16 + step // 2, basalt[3])
        put(img, 9 + step, 17 + step // 2, basalt[1])

    # Right wing wrapping under/over the right side (darker basalt shades for 3D cylindrical volume)
    vline(img, 24, 10, 16, basalt[1])
    vline(img, 23, 10, 18, basalt[2])
    for step in range(7):
        rx = 22 - step
        put(img, rx, 12 + step // 2, basalt[3])
        put(img, rx, 13 + step // 2, basalt[2])
        put(img, rx, 14 + step // 2, basalt[1])
        put(img, rx, 16 + step // 2, basalt[2])
        put(img, rx, 17 + step // 2, basalt[1])
        put(img, rx, 18 + step // 2, basalt[0])

    # Overlapping wing seam in center chest (left wing overlaps right wing cleanly)
    for y in range(12, 20):
        sx = 15 + (y - 12) // 3
        put(img, sx, y, basalt[4])       # lit edge of overlapping wing
        put(img, sx + 1, y, basalt[0])   # deep carved shadow crease

    # Carved stone claws/feet gripping the front edge of the plinth top (y=20..22)
    # Left stone clawed foot (x=10..13)
    rect(img, 10, 20, 13, 22, basalt[3])
    put(img, 10, 20, basalt[5])
    put(img, 12, 20, basalt[4])
    put(img, 11, 21, basalt[0])          # toe divider
    put(img, 13, 21, basalt[0])
    hline(img, 10, 13, 22, basalt[0])
    # Right stone clawed foot (x=18..21)
    rect(img, 18, 20, 21, 22, basalt[2])
    put(img, 18, 20, basalt[3])
    put(img, 20, 20, basalt[3])
    put(img, 19, 21, basalt[0])          # toe divider
    put(img, 21, 21, basalt[0])
    hline(img, 18, 21, 22, basalt[0])

    # Crisp weathered stone highlights on thumb claws & brow
    put(img, 8, 8, basalt[7])
    put(img, 10, 2, basalt[6])
    put(img, 13, 6, basalt[6])

    return img


def draw_dented_helmet_planter():
    """32x32: Overturned iron helmet resting on its dented crown, 2 green fern fronds fanning from opening, broad nose guard projecting to the left."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron = P["steel"]       # 0..6: #1c1c2c, #30303f, #484a58, #646874, #848a92, #a8aeb0, #cdd2d0
    soil = P["soil"]        # 0..5: #2a1a24 .. #b89a78
    fern = P["foliage"]     # 0..6: #0e2024, #163428, #204c2c, #2f6a36, #4b8c3c, #73b83e, #a4d468
    moss = P["moss"]        # 0..5: accent fern/rim moss highlights
    brass = P["straw"]      # subtle aged rivet accents if needed, or keep pure iron

    # --- Ground Contact Shadow (opaque dark pixels under dented crown base) ---
    hline(img, 10, 25, 30, iron[0])
    hline(img, 8, 27, 29, iron[0])
    hline(img, 9, 26, 28, P["asphalt"][0])

    # --- Overturned Iron Helmet Bowl (x=7..28, y=11..29) ---
    # Back rim of upturned helmet opening (elliptical top plane y=11..18, giving ~38% top plane height)
    # Draw outer helmet bowl silhouette first
    bowl_rows = [
        (11, 12, 24),
        (12, 10, 26),
        (13,  9, 27),
        (14,  8, 28),
        (15,  8, 28),
        (16,  8, 28),
        (17,  8, 28),
        (18,  8, 28),
        (19,  8, 28),
        (20,  8, 28),
        (21,  8, 28),
        (22,  9, 27),
        (23,  9, 27),
        (24, 10, 26),
        (25, 11, 25),
        (26, 12, 24),
        (27, 13, 23),
        (28, 14, 22),
    ]
    for y, x1, x2 in bowl_rows:
        hline(img, x1, x2, y, iron[0])

    # Fill exterior front/side face of overturned iron bowl (y=15..27)
    for y, x1, x2 in bowl_rows:
        if y >= 15 and y <= 27:
            for x in range(x1 + 1, x2):
                # Spherical/cylindrical lighting from top-left
                nx = (x - 18.0) / 10.0
                ny = (y - 18.0) / 10.0
                if nx < -0.45:
                    c = iron[4] if ny < 0.3 else iron[3]
                elif nx < 0.05:
                    c = iron[5] if ny < 0.1 else (iron[4] if ny < 0.5 else iron[3])
                elif nx < 0.45:
                    c = iron[3] if ny < 0.35 else iron[2]
                else:
                    c = iron[2] if ny < 0.2 else iron[1]
                put(img, x, y, c)

    # Specular highlight on upper-left rounded cheek of helmet bowl
    hline(img, 10, 14, 19, iron[5])
    hline(img, 11, 13, 20, iron[6])
    put(img, 10, 20, iron[5])
    hline(img, 11, 14, 21, iron[5])

    # --- Prominent Battle Dent on the lower-front/crown of the overturned helmet ---
    # Flattened/caved-in crown base at bottom (y=26..28) + big diagonal battle dent on front-right bowl (x=16..22, y=21..25)
    # 1) Caved-in dented bottom crown (makes it sit stably like a planter!)
    hline(img, 15, 20, 28, iron[0])      # slight inward buckle at bottom resting crown
    hline(img, 15, 20, 27, iron[1])
    hline(img, 16, 19, 26, iron[2])
    put(img, 14, 27, iron[4])            # bright lip left of crown dent

    # 2) Crisp battle dent crease on front bowl (x=16..22, y=21..25):
    # Top-left wall of dent is in shadow (facing away from top-left light), bottom-right inner wall catches reflected light!
    hline(img, 17, 20, 21, iron[1])      # dark upper-left dent cliff
    hline(img, 16, 21, 22, iron[0])      # deep dent gouge line
    put(img, 16, 23, iron[1])
    hline(img, 17, 20, 23, iron[2])      # sunken plane
    hline(img, 18, 21, 24, iron[4])      # lower-right opposite wall of dent catching top-left light!
    put(img, 19, 24, iron[5])
    hline(img, 17, 20, 25, iron[3])

    # Reinforced iron rim band & rivets around helmet opening (front rim drops y=17..19)
    # Interior potting soil filling the upturned helmet opening (elliptical top plane x=10..26, y=12..17)
    soil_rows = [
        (12, 13, 23),
        (13, 11, 25),
        (14, 10, 26),
        (15, 10, 26),
        (16, 11, 25),
        (17, 13, 23),
    ]
    for y, x1, x2 in soil_rows:
        for x in range(x1, x2 + 1):
            # Soil mounded inside helmet, lit on top-left, shaded under fern base
            c = soil[3] if (x + y) % 3 != 0 else soil[2]
            if y <= 13 and x <= 18:
                c = soil[4]
            if x >= 22 or y >= 16:
                c = soil[1]
            put(img, x, y, c)
    # Dark inner helmet wall visible behind back rim (y=12)
    hline(img, 13, 23, 12, iron[1])
    hline(img, 19, 24, 13, iron[2])      # inner right wall catches top-left light

    # Thick rolled iron rim of the upturned opening (3/4 ellipse)
    # Back rim arc
    hline(img, 12, 24, 11, iron[0])
    hline(img, 13, 21, 12, iron[4])
    hline(img, 10, 12, 12, iron[0])
    hline(img, 24, 26, 12, iron[0])
    put(img, 11, 13, iron[5])
    put(img, 25, 13, iron[3])
    # Front rim arc (thick 2px rolled steel lip at y=17..19)
    hline(img, 10, 12, 16, iron[5])
    hline(img, 24, 26, 16, iron[3])
    hline(img, 11, 25, 17, iron[5])
    hline(img, 14, 21, 17, iron[6])      # bright upturned rim highlight
    hline(img, 22, 25, 17, iron[4])
    hline(img, 10, 26, 18, iron[3])
    hline(img, 12, 24, 18, iron[2])      # underside shadow of rolled rim
    # Iron rivets below the rim band
    for rx in (11, 15, 20, 25):
        ry = 19 if rx in (11, 25) else 20
        put(img, rx, ry, iron[6] if rx < 18 else iron[4])
        put(img, rx, ry + 1, iron[1])

    # --- Broad Nose Guard Projecting to the Left (x=1..10, y=13..20) ---
    # Since the helmet is overturned, the nasal bar projects upward and markedly to the LEFT from the left-front rim!
    # Broad flat spatulate nasal plate in 3/4 view: clearly shows bright top thickness plane & shaded front-bottom edge
    nasal_poly_rows = [
        (14, 3,  9),
        (15, 1, 10),
        (16, 1, 10),
        (17, 1, 10),
        (18, 2,  9),
        (19, 3,  8),
    ]
    # Outline around projecting broad nose guard
    hline(img, 3, 9, 13, iron[0])
    put(img, 2, 14, iron[0])
    put(img, 1, 14, iron[0])
    vline(img, 0, 15, 17, iron[0])
    put(img, 1, 18, iron[0])
    put(img, 2, 19, iron[0])
    hline(img, 3, 7, 20, iron[0])

    # Top plane of broad nose guard (brightly lit from top-left)
    hline(img, 3, 9, 14, iron[5])
    hline(img, 2, 9, 15, iron[6])        # crisp gleaming top plane
    put(img, 1, 15, iron[5])
    hline(img, 1, 10, 16, iron[5])
    put(img, 9, 16, iron[6])             # bridge join rivet/boss
    # Front/side thickness face of the broad nose guard (y=17..19) showing hefty forged iron plate depth
    hline(img, 1, 9, 17, iron[3])
    hline(img, 2, 9, 18, iron[2])
    hline(img, 3, 7, 19, iron[1])
    # Rivet attaching nasal guard to helmet brow band
    put(img, 8, 16, iron[6])
    put(img, 8, 17, iron[1])

    # --- Two Lush Green Fern Fronds Fanning from the Opening ---
    # Soil shadow around stems
    hline(img, 15, 20, 15, soil[0])
    hline(img, 16, 19, 14, soil[1])

    # Frond 1: Sweeping Left & Upward (x=3..17, y=2..15), arching gracefully above the nasal guard
    left_rachis = [
        (16, 15), (16, 14), (15, 13), (15, 12), (14, 11), (13, 10),
        (12,  9), (11,  8), (10,  7), ( 9,  6), ( 7,  6), ( 6,  7), ( 5,  8)
    ]
    # Draw dark foliage[0] outline & pinnae (leaflets) along the arching left frond
    left_pinnae = [
        # Upper/outer leaflets (brightly lit by top-left sun)
        [(15, 10), (15, 9)],
        [(13,  8), (14, 7), (14, 8)],
        [(11,  6), (12, 5), (12, 6)],
        [( 9,  4), (10, 3), (10, 4)],
        [( 7,  4), ( 8, 3), ( 8, 4)],
        [( 5,  5), ( 6, 4), ( 6, 5)],
        [( 4,  6), ( 4, 7)],
        # Lower/inner leaflets (hanging beneath arch)
        [(14, 13), (13, 13)],
        [(12, 11), (11, 12), (12, 12)],
        [(10,  9), ( 9, 10), (10, 10)],
        [( 8,  8), ( 7,  9), ( 8,  9)],
        [( 6,  9), ( 5, 10)],
        [( 3,  8), ( 4,  9)],
    ]

    # Frond 2: Sweeping Right & Upward (x=18..29, y=1..15), taller & fanning wide to the right
    right_rachis = [
        (18, 15), (18, 14), (19, 13), (19, 12), (20, 11), (21, 10),
        (22,  9), (23,  8), (24,  7), (25,  6), (26,  5), (27,  5), (28,  6)
    ]
    right_pinnae = [
        # Upper/left-facing leaflets
        [(18, 11), (18, 10)],
        [(19,  9), (19,  8), (20,  8)],
        [(20,  6), (20,  7), (21,  7)],
        [(22,  5), (21,  4), (22,  6)],
        [(23,  4), (23,  3), (24,  4)],
        [(25,  3), (25,  2), (26,  3)],
        [(27,  3), (28,  4)],
        # Lower/right-hanging leaflets
        [(21, 13), (22, 13)],
        [(22, 11), (23, 11), (23, 12)],
        [(24,  9), (25,  9), (25, 10)],
        [(26,  7), (27,  8), (26,  8)],
        [(28,  7), (29,  7), (28,  8)],
        [(29,  5), (30,  6)],
    ]

    # Collect all fern pixels so we can outline cleanly in foliage[0] without clobbering stem/leaf highlights
    fern_pixels = {}

    # Populate pinnae first
    for idx, group in enumerate(left_pinnae):
        is_upper = idx < 7
        for j, (px, py) in enumerate(group):
            if is_upper:
                fern_pixels[(px, py)] = fern[6] if j == 1 else fern[5]
            else:
                fern_pixels[(px, py)] = fern[4] if j == 0 else fern[3]

    for idx, group in enumerate(right_pinnae):
        is_upper = idx < 7
        for j, (px, py) in enumerate(group):
            if is_upper:
                fern_pixels[(px, py)] = fern[5] if j == 1 else fern[4]
            else:
                fern_pixels[(px, py)] = fern[3] if j == 0 else fern[2]

    # Populate central stems (rachis)
    for i, (rx, ry) in enumerate(left_rachis):
        fern_pixels[(rx, ry)] = fern[6] if i > 4 else fern[4]
    for i, (rx, ry) in enumerate(right_rachis):
        fern_pixels[(rx, ry)] = fern[5] if i > 4 else fern[3]

    # Base cluster / fiddlehead shoot between the two fanning fronds for lushness (still clearly 2 main fanning fronds)
    fern_pixels[(17, 14)] = fern[2]
    fern_pixels[(17, 13)] = fern[3]
    fern_pixels[(17, 12)] = fern[4]

    # Draw 4-neighbor dark outline (fern[0]) around the two fronds
    for (fx, fy) in list(fern_pixels.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in fern_pixels and 0 <= nx < 32 and 0 <= ny < 32:
                # Keep interior soil/rim readable below y=15 unless immediately bordering stem base
                if ny <= 14 or (15 <= nx <= 20 and ny == 15):
                    put(img, nx, ny, fern[0])

    # Paint fern pixels on top
    for (fx, fy), col in fern_pixels.items():
        put(img, fx, fy, col)

    # Tiny touch of moss weathering on left outer helmet rim below soil
    put(img, 12, 18, moss[2])
    put(img, 13, 18, moss[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sunken-treasure-scoop": (draw_sunken_treasure_scoop(), (32, 16)),
        "fa-bat-roost-statue": (draw_bat_roost_statue(), (32, 32)),
        "fa-dented-helmet-planter": (draw_dented_helmet_planter(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()