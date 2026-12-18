import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
    "ink":["#1a1226","#2b203f","#3d2f52"],
    "concrete":["#3a3452","#544c68","#706a80","#908a94","#b0aaa6","#cdc8ba","#e6e2d0"],
    "pavement":["#2a2640","#403a56","#5a546c","#767084","#948e98","#b2aca8","#cec8bc"],
    "asphalt":["#1c1a2c","#2a2838","#3a3848","#4c4a5a","#615f6e","#787684"],
    "steel":["#1c1c2c","#30303f","#484a58","#646874","#848a92","#a8aeb0","#cdd2d0"],
    "tile":["#1e2440","#2c3858","#3e5070","#546a88","#7088a0","#92a8b8","#b8c8d0"],
    "glass":["#0e1630","#162a4a","#224868","#346a86","#5490a8","#86b8c8","#c4e0e4"],
    "white":["#6e6a84","#9490a4","#b4b0be","#d0ccd4","#e4e0e2","#f2eeea","#fcfaf4"],
    "coolwhite":["#5c6480","#8088a0","#a4acbe","#c4cad6","#dde2e8","#eef2f2"],
    "cream":["#5e4f5c","#857466","#ab9a78","#cdbd92","#e4d6a8","#f2e8c4","#faf3dc"],
    "kinari":["#6e5a6a","#94808a","#b8a49e","#d6c4b4","#ecd6c6","#f6ead8"],
    "stone":["#2b203f","#4a3a52","#6d6363","#928484","#aa9a94","#c4b8ac","#dcd4c4"],
    "flagstone":["#2a2a30","#44443e","#605f52","#7e7c68","#9c9a82","#bab8a0"],
    "wood":["#1e1420","#33202a","#4a2e2c","#633f2e","#7e5536","#9b6f44","#b88c5c"],
    "cedar":["#3b2634","#5a3b38","#7a543e","#9a7048","#b88e5c","#d2ac78","#e6c898"],
    "darkwood":["#140c14","#22141c","#331e22","#462a28","#5c3a30","#744e3c"],
    "floorwood":["#3c1e24","#5c3020","#804818","#a4662c","#c48a48","#dcb070"],
    "rooftile":["#2b203f","#562945","#7a3440","#a04a38","#c67832","#e0a04c","#ecdb95"],
    "brick":["#2e1830","#4a2236","#6b2c2b","#893437","#a8503e","#c47452","#dc9c74"],
    "soil":["#2a1a24","#44282a","#604034","#7e5c44","#9c7a5a","#b89a78"],
    "straw":["#3c3020","#5f5230","#857644","#aa9c5c","#cabe7c","#e4dca4"],
    "foliage":["#0e2024","#163428","#204c2c","#2f6a36","#4b8c3c","#73b83e","#a4d468"],
    "moss":["#232a1c","#3a4526","#566432","#768644","#98a85e","#bcc884"],
    "red":["#3a1030","#641a30","#8e2a30","#b84434","#d86a44","#ee9a6a"],
    "orange":["#4a2028","#783420","#a85420","#d07a2c","#e8a448","#f6cc7c"],
    "yellow":["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"],
    "green":["#0e2a2c","#164838","#247048","#3c9858","#68bc74","#a0dca0"],
    "blue":["#101a40","#1c3068","#2c4c90","#4470b0","#6c98cc","#a0c0e0"],
    "navy":["#0e1030","#181c4c","#262e6c","#3a468c","#5a68a8","#8690c4"],
    "teal":["#0c2a34","#144a50","#20706c","#3c9888","#6cbca0","#a4dcc0"],
    "pink":["#3c1c38","#6a3050","#984c6a","#c47088","#e09aa8","#f4c8cc"],
    "maple":["#2c1024","#4c1428","#701c2c","#942c30","#b44c3c","#d07850"],
    "lawn":["#163428","#2f6a36","#3d7b39","#4b8c3c","#5c9c3d","#73b83e"],
    "earth":["#604034","#7e5c44","#8d6b4f","#9c7a5a","#a98866","#b89a78"],
    "tarmac":["#2a2838","#3a3848","#434151","#4c4a5a","#565464","#615f6e"],
    "lane":["#6f6a7c","#7c7786","#85808d","#8d8894","#969199","#a09ba1"],
    "kawara":["#1b1a33","#2a2c4a","#3b4263","#51597c","#6a7592","#8a94a8","#adb3ba","#d2d2cc"],
    "ibushi":["#1f1c2e","#302e42","#464558","#5f5f70","#7c7d88","#9c9ca0","#bdbcb6","#dcd9cc"],
    "kuro":["#14121f","#201e30","#2f2e42","#414257","#575a6c","#727685","#949aa2","#b9bdbc"],
    "cha":["#24142a","#3d1f30","#5a2e33","#77423a","#95593f","#b47a4c","#d0a068","#e8c890"],
    "midori":["#12222c","#1c3638","#2a4e48","#3d6a5a","#588868","#7ea67e","#a8c49a","#d0dcb8"],
    "aka":["#2b1430","#4a1c34","#6e2a36","#8e3c38","#ac5640","#c87850","#e0a070","#f0cc9c"]
}

def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE_RAW.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect_fill(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def validate_image(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Color {(r, g, b)} not in palette at ({x}, {y})")


def draw_hammerhead_coal_scuttle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    K = PAL["kuro"]      # Black iron body [0..7]
    C = PAL["orange"]    # Copper handle & rivets [0..5]
    A = PAL["asphalt"]   # Coal lumps & shadow [0..5]
    I = PAL["ink"]       # Contact shadow

    # 1. Ground contact shadow (3/4 top-down footprint under flared base & hammerhead)
    d.polygon([(3, 27), (29, 27), (30, 29), (27, 30), (5, 30), (2, 29)], fill=I[0])
    hline(img, 6, 26, 30, I[0])

    # 2. Pedestal base foot under the main body (dwarven stepped iron foot)
    rect_fill(img, 8, 26, 22, 28, K[0])
    rect_fill(img, 9, 26, 21, 27, K[2])
    hline(img, 9, 15, 26, K[3])
    hline(img, 16, 21, 27, K[1])

    # 3. Hammerhead Rear Butt (left side block: poll of the hammerhead, x=2..8)
    # Top plane of hammerhead poll: y=11..15
    # Front face of hammerhead poll: y=16..26
    rect_fill(img, 2, 11, 9, 26, K[0])
    # Poll top facet (3/4 view clearly showing flat iron poll top)
    rect_fill(img, 3, 12, 8, 15, K[3])
    hline(img, 3, 8, 12, K[5])   # Top-left bright edge highlight
    vline(img, 3, 12, 15, K[4])
    hline(img, 3, 8, 15, K[4])   # Front bevel edge
    # Poll front face (y=16..25)
    rect_fill(img, 3, 16, 8, 25, K[2])
    rect_fill(img, 3, 16, 5, 24, K[3])   # Left-lit volume on poll face
    vline(img, 3, 16, 23, K[4])          # Specular left vertical bevel
    rect_fill(img, 7, 17, 8, 25, K[1])   # Core shadow before neck step
    hline(img, 3, 8, 25, K[1])

    # 4. Hammerhead Neck Waist (connects poll to main chamber, x=8..11)
    rect_fill(img, 8, 13, 11, 25, K[0])
    rect_fill(img, 9, 14, 11, 16, K[2])  # Recessed top neck plane
    hline(img, 9, 11, 14, K[4])
    rect_fill(img, 9, 17, 11, 24, K[1])  # Recessed front neck shadow
    vline(img, 10, 17, 23, K[2])

    # 5. Main Hammerhead Chamber + Open Hopper & Flared Square Pouring Mouth (x=11..29)
    # Main body block x=11..23, flaring into square pouring mouth x=22..30
    # Outer silhouette of main chamber + flared mouth
    d.polygon([
        (11, 10), (22, 10), (29, 8), (30, 9),
        (30, 24), (23, 26), (11, 26)
    ], fill=K[0])

    # Top plane of main chamber & flared square mouth (y=9..16) - ~38% of body height
    # Left/back rim of open top
    d.polygon([(12, 11), (22, 11), (29, 9), (29, 15), (22, 16), (12, 16)], fill=K[3])
    hline(img, 12, 22, 11, K[5])         # Back rim top-left highlight
    d.line([(22, 11), (28, 9)], fill=K[5])

    # Open Hopper Interior & Flared Square Chute Interior (recessed dark pit filled with coal)
    d.polygon([(13, 12), (22, 12), (28, 10), (28, 14), (22, 15), (13, 15)], fill=K[0])
    # Inner back wall of square chute (showing square corner geometry)
    hline(img, 14, 21, 12, K[1])
    d.line([(22, 12), (27, 10)], fill=K[2])
    vline(img, 28, 11, 14, K[2])         # Inside right wall of square mouth catching top-left light

    # Coal chunks heaped inside the open top & square mouth
    coal_pts_dark = [
        (14, 14), (15, 13), (16, 14), (17, 13), (18, 14), (19, 13),
        (20, 14), (21, 13), (22, 14), (23, 13), (24, 13), (25, 12), (26, 13)
    ]
    for cx, cy in coal_pts_dark:
        px(img, cx, cy, A[1])
    # Faceted anthracite coal glints
    for cx, cy in [(15, 13), (18, 13), (21, 12), (24, 12), (16, 14), (20, 13), (26, 12)]:
        px(img, cx, cy, K[3])
    for cx, cy in [(15, 12), (19, 12), (23, 12)]:
        px(img, cx, cy, K[4])

    # Front rim bevel of open chamber and square pouring lip
    hline(img, 12, 22, 16, K[5])
    d.line([(22, 16), (29, 15)], fill=K[4])
    px(img, 12, 16, K[6])                # Specular glint on front-left hammer corner

    # Front vertical face of Main Chamber (x=12..22, y=17..25)
    rect_fill(img, 12, 17, 22, 25, K[2])
    rect_fill(img, 12, 17, 16, 24, K[3]) # Lit left half of chamber front
    vline(img, 12, 17, 24, K[4])         # Bright edge crease
    hline(img, 12, 22, 25, K[1])         # Bottom shadow turn

    # Dwarven hammered horizontal iron band + copper rivets across front face
    hline(img, 4, 7, 20, K[1])
    hline(img, 4, 7, 21, K[3])
    hline(img, 12, 22, 20, K[1])
    hline(img, 12, 22, 21, K[3])
    for rx in (5, 14, 18, 21):
        px(img, rx, 20, C[3])
        px(img, rx, 21, C[1])

    # Flared Square Pouring Mouth Front/Right Cheek & Lip (x=23..29, y=15..25)
    d.polygon([(23, 16), (29, 15), (29, 23), (23, 25)], fill=K[1])
    # Square mouth vertical corner edge at x=23 and lip thickness at x=29
    vline(img, 23, 16, 25, K[3])
    d.line([(24, 16), (29, 15)], fill=K[4])  # Top edge of front pouring wall
    vline(img, 29, 10, 23, K[2])             # Right square corner edge
    d.line([(23, 25), (29, 23)], fill=K[0])  # Bottom outline of flared spout
    # Subtle riveted reinforcing plate on flared cheek
    px(img, 25, 19, C[2])
    px(img, 27, 18, C[2])

    # Rear Grip Handle (small iron D-handle on left poll for tipping, x=1..2, y=16..22)
    px(img, 1, 16, K[0])
    px(img, 1, 22, K[0])
    vline(img, 0, 17, 21, K[0])
    vline(img, 1, 17, 21, K[3])
    px(img, 1, 17, K[5])

    # 6. Broad Copper Loop Handle Spanning the Open Top (archs over chamber y=3..15)
    # Mounting brackets on back rim (x=15, y=10..11) and front rim (x=19, y=15..17)
    # Back copper mount
    rect_fill(img, 14, 9, 16, 11, C[0])
    px(img, 15, 10, C[3])
    # Arching copper strap handle spanning from back-left to front-right across the open coal bed,
    # or spanning longitudinally from rear poll/chamber (x=11) to front behind mouth (x=23)
    # Let's make a bold dwarven copper loop handle spanning longitudinally across the open top (x=11..23, y=3..16)
    # Clear old small test mount at 14..16,9..10 and restore rim
    hline(img, 14, 16, 9, (0, 0, 0, 0))
    hline(img, 14, 16, 10, K[0])
    hline(img, 14, 16, 11, K[5])

    # Longitudinal copper loop handle: mounts at rear of open top (x=12, y=13) and front-right of open top (x=23, y=14)
    # Outer dark copper outline (C[0])
    # Left pillar
    rect_fill(img, 11, 6, 13, 13, C[0])
    # Top arch beam (dwarven faceted arch)
    rect_fill(img, 13, 3, 22, 6, C[0])
    px(img, 12, 4, C[0])
    px(img, 12, 5, C[0])
    px(img, 23, 4, C[0])
    px(img, 23, 5, C[0])
    # Right pillar coming down onto front-right rim
    rect_fill(img, 22, 6, 24, 15, C[0])

    # Cut out inner hole of the loop so coal & back rim show underneath!
    rect_fill(img, 14, 7, 21, 10, (0, 0, 0, 0))
    # Restore rim pixels at y=10..13 inside the arch opening (x=14..21)
    hline(img, 14, 21, 10, K[0])
    hline(img, 14, 21, 11, K[5])
    hline(img, 14, 21, 12, K[1])
    for cx in range(14, 22):
        if cx in (15, 18, 21):
            px(img, cx, 12, K[4] if cx != 18 else A[1])

    # Copper shading on the loop handle (3-5 shades: C[1]..C[5])
    # Left vertical post
    vline(img, 12, 6, 12, C[3])
    px(img, 12, 6, C[4])
    px(img, 12, 5, C[4])
    # Top horizontal bar of copper handle (3/4 top face + front edge)
    hline(img, 13, 21, 4, C[5])          # Bright top-left lit copper ridge
    px(img, 14, 4, C[5])
    px(img, 22, 4, C[4])
    hline(img, 13, 22, 5, C[3])          # Mid copper front face of handle bar
    hline(img, 18, 22, 5, C[2])          # Slight gradient toward right
    # Right vertical post
    vline(img, 23, 5, 14, C[2])
    vline(img, 22, 7, 13, C[1])          # Inner shadow of right handle post
    px(img, 23, 6, C[3])
    # Riveted copper handle brackets at bases (x=12, y=13..14 and x=23, y=14..15)
    rect_fill(img, 11, 13, 13, 15, C[0])
    px(img, 12, 13, C[4])
    px(img, 12, 14, C[2])
    rect_fill(img, 22, 14, 24, 16, C[0])
    px(img, 23, 14, C[3])
    px(img, 23, 15, C[1])

    return img


def draw_hexagonal_bass_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    C = PAL["orange"]    # Copper drum shell [0..5]
    R = PAL["rooftile"]  # Warm dark copper undertones [1..5]
    H = PAL["cream"]     # Cream hide drumhead [0..6]
    S = PAL["steel"]     # Iron feet & tuning lugs [0..6]
    I = PAL["ink"]       # Contact shadow

    # 1. Ground contact shadow under drum & iron feet
    d.polygon([(4, 28), (27, 28), (29, 29), (26, 30), (5, 30), (2, 29)], fill=I[0])
    hline(img, 6, 25, 27, I[0])

    # 2. Two Heavy Dwarven Iron Feet (left at x=5..10, right at x=21..26, y=25..29)
    # Left iron claw/anvil foot
    rect_fill(img, 5, 25, 10, 29, S[0])
    rect_fill(img, 6, 26, 9, 28, S[3])
    hline(img, 6, 8, 26, S[5])           # Top-left highlight on left iron foot
    vline(img, 9, 26, 28, S[1])
    px(img, 5, 28, S[2])                 # Flared toe

    # Right iron claw/anvil foot (shaded slightly darker on right side)
    rect_fill(img, 21, 25, 26, 29, S[0])
    rect_fill(img, 22, 26, 25, 28, S[2])
    hline(img, 22, 23, 26, S[4])
    vline(img, 25, 26, 28, S[1])
    px(img, 26, 28, S[1])

    # 3. Squat Six-Sided (Hexagonal) Copper Bass Drum Body
    # In 3/4 top-down view, the hexagonal drum lies horizontally so its hexagonal cream hide
    # faces forward! Above the front hexagonal face, we see the broad flat top copper facet
    # PLUS the two angled upper-left and upper-right copper facets receding back.
    # Let's verify geometry:
    # Front hexagon vertices (cream hide + copper rim):
    #   Top-left: (9, 10), Top-right: (22, 10)  -> flat horizontal top edge!
    #   Mid-left: (3, 18), Mid-right: (28, 18)  -> widest points of squat hexagon
    #   Bot-left: (9, 26), Bot-right: (22, 26)  -> flat bottom edge resting on the two iron feet
    # Receding 3/4 depth back-upwards (dy = -7 px, slight perspective convergence):
    #   Back Top-left: (10, 3), Back Top-right: (21, 3)
    #   Back Mid-left: (4, 11), Back Mid-right: (27, 11)
    # Top visible copper planes occupy y=3..10 (8 px), while front hexagon is y=10..26 (17 px):
    # 8 / 25 = 32% top plane visibility — right in the sweet spot of 25-45%!

    # Back/Upper Copper Shell Silhouette (all 3 visible top/side facets)
    d.polygon([
        (10, 3), (21, 3),
        (27, 10), (28, 18),
        (22, 26), (9, 26),
        (3, 18), (4, 10)
    ], fill=C[0])

    # Upper-Left Angled Copper Facet: quad (4,10)-(10,3)-(9,10)-(3,18)
    # Catches direct top-left light -> brightest copper facet!
    d.polygon([(5, 10), (10, 4), (9, 10), (4, 17)], fill=C[4])
    d.line([(5, 10), (10, 4)], fill=C[5])   # Bright back-left rim highlight
    d.line([(6, 10), (9, 6)], fill=C[5])

    # Broad Flat Top Copper Facet: quad (10,3)-(21,3)-(22,10)-(9,10)
    d.polygon([(10, 4), (21, 4), (22, 9), (9, 9)], fill=C[3])
    hline(img, 10, 19, 4, C[5])             # Specular top-back copper edge
    hline(img, 10, 16, 5, C[4])             # Smooth metallic sheen gradient
    hline(img, 17, 21, 8, C[2])
    hline(img, 10, 21, 9, C[4])             # Crease highlight right before front rim

    # Upper-Right Angled Copper Facet: quad (21,3)-(27,10)-(28,18)-(22,10)
    # Turned away from top-left light -> rich dark copper/rooftile shadow
    d.polygon([(22, 4), (26, 10), (27, 17), (23, 10)], fill=C[1])
    d.line([(22, 5), (25, 10)], fill=C[2])
    d.line([(25, 11), (27, 17)], fill=R[2])

    # Facet seam lines & dwarven riveted copper straps running front-to-back on shell
    d.line([(10, 3), (9, 10)], fill=C[0])   # Left facet seam
    d.line([(21, 3), (22, 10)], fill=C[0])  # Right facet seam
    # Center decorative riveted band & iron carry ring on broad flat top facet
    vline(img, 15, 4, 9, C[2])
    vline(img, 16, 4, 9, C[1])
    rect_fill(img, 14, 5, 17, 7, S[1])      # Small iron emblem/mount plate on top facet
    px(img, 15, 5, S[4])
    px(img, 16, 6, S[2])

    # Iron tension rods / lugs spanning across the copper shell facets
    # Top facet tension rods (2 rods)
    vline(img, 12, 4, 9, S[3])
    vline(img, 19, 4, 9, S[2])
    # Left facet tension rod
    d.line([(6, 12), (7, 8)], fill=S[4])
    # Right facet tension rod
    d.line([(25, 12), (24, 8)], fill=S[1])

    # 4. Front Hexagonal Copper Hoop / Counter-hoop Rim
    front_hex_outer = [(9, 10), (22, 10), (28, 18), (22, 26), (9, 26), (3, 18)]
    d.polygon(front_hex_outer, fill=C[0])

    # Colored copper bevel of the hexagonal hoop (2px thick rim)
    front_hex_mid = [(9, 11), (22, 11), (27, 18), (22, 25), (9, 25), (4, 18)]
    d.polygon(front_hex_mid, fill=C[2])
    # Light top and top-left rim edges, shade bottom and bottom-right rim edges
    hline(img, 9, 21, 11, C[4])
    hline(img, 10, 16, 11, C[5])
    d.line([(4, 18), (9, 11)], fill=C[5])   # Bright upper-left rim bevel
    d.line([(4, 18), (9, 25)], fill=C[3])   # Lower-left rim bevel
    d.line([(22, 11), (27, 18)], fill=C[2]) # Upper-right rim bevel
    d.line([(27, 18), (22, 25)], fill=C[1]) # Lower-right rim bevel
    hline(img, 9, 22, 25, C[1])             # Bottom rim shadow

    # Dark inner recess outline separating copper rim from cream hide
    hide_outline = [(10, 12), (21, 12), (26, 18), (21, 24), (10, 24), (5, 18)]
    d.polygon(hide_outline, fill=H[0])

    # 5. Cream Hide Drumhead Facing Forward (hexagonal stretched rawhide)
    hide_inner = [(10, 13), (21, 13), (25, 18), (21, 23), (10, 23), (6, 18)]
    d.polygon(hide_inner, fill=H[4])

    # Subtle Drumhead Volume & Recessed Rim Cast Shadow (top-left hoop casts thin shadow onto hide!)
    hline(img, 10, 21, 13, H[2])            # Top hoop shadow on hide
    d.line([(6, 18), (10, 13)], fill=H[2])  # Upper-left hoop shadow on hide
    # Broad warm cream highlight across upper-center/center-left of taut skin
    d.polygon([(11, 14), (19, 14), (21, 17), (17, 21), (10, 20), (8, 17)], fill=H[5])
    d.polygon([(11, 15), (16, 15), (17, 18), (12, 19), (9, 17)], fill=H[6])
    # Lower-right subtle shading on taut drumhead
    d.line([(20, 23), (24, 18)], fill=H[3])
    hline(img, 12, 20, 23, H[3])

    # Center beater strike patch / dwarven concentric hide ring texture
    d.polygon([(14, 16), (17, 16), (18, 18), (17, 20), (14, 20), (13, 18)], outline=H[3], fill=H[4])
    rect_fill(img, 15, 17, 16, 19, H[5])
    px(img, 15, 17, H[6])

    # 6. Iron Claws / Tuning Brackets at all 6 Hexagonal Corners gripping the copper hoop
    corners = [
        (9, 10, True),   # Top-left
        (22, 10, False), # Top-right
        (28, 18, False), # Mid-right
        (22, 26, False), # Bot-right
        (9, 26, True),   # Bot-left
        (3, 18, True),   # Mid-left
    ]
    for cx, cy, is_lit in corners:
        rect_fill(img, cx - 1, cy - 1, cx, cy, S[0])
        px(img, cx - 1, cy - 1, S[4] if is_lit else S[3])
        px(img, cx, cy, S[2] if is_lit else S[1])

    return img


def draw_geared_bread_slicer():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    W = PAL["wood"]       # Low oak slicing bench [0..6]
    CW = PAL["cedar"]     # Lighter oak bevel highlights & rye crumb [0..6]
    DW = PAL["darkwood"]  # Dark rye crust [0..5]
    E = PAL["earth"]      # Rye crumb midtones [0..5]
    C = PAL["orange"]     # Broad copper handwheel [0..5]
    S = PAL["steel"]      # Gear teeth, axle, rotary slicing blade [0..6]
    I = PAL["ink"]        # Contact shadow

    # Layout (48x32, strict 3/4 top-down):
    # - Left end (x=2..14): Broad copper handwheel (3/4 foreshortened circular wheel on left end)
    #   meshing via steel pinion/spur gear into rotary steel blade housing at x=13..17.
    # - Center-left to right (x=8..44): Low oak slicing bench with open U-channel trough on top
    #   (top plane y=9..17, front apron & stout oak legs y=18..28).
    # - Inside the open channel on the right/center side of blade (x=17..33): Uncut dark rye loaf
    #   feeding leftward (or feeding rightward!). Wait:
    #   "with a broad copper handwheel at one end and thick slices leaning out the other.."
    #   Let's put the broad copper handwheel at the LEFT end (x=2..14), the geared blade bridge
    #   around x=28..31 (or x=15..18? Wait: if handwheel is at left end x=2..14 and slices lean out
    #   the RIGHT end x=34..45, then either a long drive shaft / gear train runs to the blade at x=31,
    #   OR the loaf sits in the middle x=14..30, Wait: in a classic geared bread slicer like a
    #   Raadvad/dwarven bench slicer, the handwheel & gear & blade are at one end, OR the loaf feeds
    #   through the blade and slices lean out the discharge end! Wait: if handwheel is at left end
    #   and thick slices lean out the right end, how does the loaf get sliced?
    #   A gear-driven shaft or spur gear train along the back rail drives the blade near x=30, OR
    #   even simpler and unmistakably readable:
    #   Left end (x=2..13): Broad copper handwheel + visible meshed steel gears driving a long
    #   geared feed/slicing mechanism, OR handwheel at LEFT end (x=2..12) driving gear train to
    #   center-right blade, OR wait: what if the handwheel is at the RIGHT or LEFT end and the
    #   blade is next to the slices? Let's check: if a long geared drive rod / cog train runs from
    #   the left copper handwheel (x=3..12) -> meshed steel gears (x=12..16) -> loaf in open channel
    #   (x=16..31) -> wait if blade is at x=15, slices would be on the left near the wheel.
    #   Instead, put the geared slicing bridge at x=31..33 driven by a visible steel gear-shaft /
    #   spur gears from the left handwheel, OR put the handwheel + geared blade assembly on the
    #   LEFT (x=3..16), the uncut loaf in the middle channel (x=17..32), and already-cut thick slices
    #   stacked/leaning out the RIGHT open end of the oak bench (x=33..45) ready to serve!
    #   Even better: connect the left copper handwheel via a visible meshed steel gear pair AND a
    #   steel drive rod along the back rail to a circular steel blade right at x=32, between the
    #   dark rye loaf (x=16..31) and the thick slices leaning out the right end (x=33..45)!
    #   That makes mechanical 100% dwarven engineering sense AND visually tells the exact story:
    #   [Copper Handwheel + Gears] ---> [Dark Rye Loaf in Oak Channel] ---> [Blade] ---> [Thick Slices Leaning Out]!

    # 1. Ground contact shadow across the 48px bench footprint
    d.polygon([(3, 28), (45, 28), (46, 29), (43, 30), (5, 30), (2, 29)], fill=I[0])
    hline(img, 7, 42, 27, I[0])

    # 2. Stout Low Oak Bench Legs (front + back legs visible in 3/4 view)
    # Left leg block (x=10..15, y=22..29)
    rect_fill(img, 10, 22, 15, 29, W[0])
    rect_fill(img, 11, 23, 14, 28, W[3])
    vline(img, 11, 23, 28, W[5])
    vline(img, 14, 23, 28, W[2])

    # Right leg block (x=37..42, y=22..29)
    rect_fill(img, 37, 22, 42, 29, W[0])
    rect_fill(img, 38, 23, 41, 28, W[3])
    vline(img, 38, 23, 28, W[4])
    vline(img, 41, 23, 28, W[1])

    # Low oak stretcher bar connecting legs underneath (x=15..37, y=25..27)
    rect_fill(img, 15, 25, 37, 27, W[0])
    hline(img, 16, 36, 26, W[2])

    # 3. Low Oak Slicing Bench Body & Open U-Channel Trough (x=9..44, y=9..23)
    # Back oak rail of the open channel (x=9..43, y=9..13)
    rect_fill(img, 9, 9, 43, 14, W[0])
    rect_fill(img, 10, 10, 42, 11, W[5])     # Top plane of back oak rail
    hline(img, 10, 38, 10, CW[4])            # Bright top-left lit oak edge
    rect_fill(img, 10, 12, 42, 13, W[2])     # Inner front wall of back rail

    # Channel floor bed (x=10..44, y=13..18) - visible oak trough bed where loaf & slices rest
    rect_fill(img, 10, 13, 44, 19, W[0])
    rect_fill(img, 11, 14, 43, 18, W[3])
    hline(img, 11, 43, 14, W[2])             # Cast shadow from back rail onto trough floor
    hline(img, 35, 43, 17, W[4])             # Lit right discharge bed lip
    vline(img, 43, 14, 18, W[2])             # Open end right edge

    # Steel drive shaft & spur gear train along back rail (x=11..32, y=7..10)
    # Meshed steel drive gears on left side next to copper handwheel (x=11..16, y=8..15)
    rect_fill(img, 11, 7, 32, 9, S[0])
    hline(img, 12, 31, 8, S[4])              # Gleaming steel drive shaft along back rail
    # Spur gear teeth at left gear box (x=11..15, y=8..15)
    rect_fill(img, 11, 8, 15, 15, S[0])
    rect_fill(img, 12, 9, 14, 14, S[3])
    for gy in (8, 10, 12, 14):
        px(img, 11, gy, S[4])                # Gear tooth notches
        px(img, 15, gy, S[2])
    px(img, 13, 11, S[5])

    # 4. Dark Rye Loaf Sitting in the Open Channel (x=16..31, y=7..18)
    # Plump, crusty oblong artisanal dwarven dark rye loaf nested inside the trough!
    # Top crust (3/4 rounded dome y=7..13) + side crust inside channel (y=14..17)
    d.polygon([
        (18, 7), (29, 7), (31, 9),
        (31, 17), (16, 17), (16, 10)
    ], fill=DW[0])

    # Rounded dark rye loaf volume
    d.polygon([(18, 8), (29, 8), (30, 10), (30, 16), (17, 16), (17, 10)], fill=DW[3])
    # Top-left lit baked rye crust plane (y=8..12)
    rect_fill(img, 18, 8, 29, 11, DW[4])
    hline(img, 19, 28, 8, DW[5])             # Warm roasted rye top highlight
    hline(img, 18, 26, 9, DW[5])
    px(img, 17, 10, DW[4])
    # Lower front side of loaf curving into shadow inside the oak channel
    rect_fill(img, 17, 13, 30, 15, DW[2])
    hline(img, 17, 30, 16, DW[1])

    # Traditional diagonal flour-dusted baker scores across the dark rye top!
    for sx in (20, 24, 28):
        px(img, sx, 8, E[3])
        px(img, sx - 1, 9, E[4])
        px(img, sx - 2, 10, E[2])
        px(img, sx, 9, DW[2])                # Score crease shadow

    # 5. Geared Rotary Steel Slicing Blade & Brass/Iron Guide Arch at x=31..33
    # Slices right through the right end of the dark rye loaf!
    # Steel circular slicing disc visible in 3/4 view (x=31..33, y=5..18)
    rect_fill(img, 31, 5, 33, 18, S[0])
    vline(img, 32, 6, 17, S[5])              # Razor-bright steel blade edge
    px(img, 32, 6, S[6])                     # Specular blade top glint
    px(img, 32, 7, S[6])
    vline(img, 31, 7, 16, S[3])
    # Bevel gear housing on back rail driving the blade (x=30..33, y=6..10)
    rect_fill(img, 30, 6, 33, 9, S[1])
    px(img, 31, 7, S[4])
    px(img, 32, 8, C[3])                     # Copper axle bushing

    # 6. Thick Rye Bread Slices Leaning Out the Right End (x=33..46, y=8..19)
    # 3 distinct thick slices domino-leaning rightward out past the open end of the bench!
    # Each slice shows dark rye crust border (DW[0..4]) and lighter speckled rye crumb face (E[1..4], CW[3])
    # Slice 1 (closest to blade, leaning slightly right: x=33..37, y=8..17)
    d.polygon([(33, 8), (36, 8), (37, 11), (37, 17), (34, 17), (33, 11)], fill=DW[0])
    hline(img, 34, 35, 9, DW[4])             # Slice 1 top crust thickness
    rect_fill(img, 35, 10, 36, 16, E[2])     # Crumb face
    vline(img, 35, 10, 15, E[3])

    # Slice 2 (middle leaning slice: x=36..41, y=9..18)
    d.polygon([(36, 9), (39, 9), (41, 12), (41, 18), (37, 18), (36, 12)], fill=DW[0])
    hline(img, 37, 39, 10, DW[5])            # Crust rim
    d.polygon([(38, 11), (40, 12), (40, 17), (38, 17)], fill=E[3])
    px(img, 39, 13, E[1])                    # Rye crumb pore texture

    # Slice 3 (outermost thick slice leaning out over the right bench lip! x=39..46, y=10..20)
    # Clearly displays the full 3/4 oval crumb face + thick dark rye crust!
    d.polygon([
        (40, 10), (44, 11), (46, 14),
        (45, 20), (41, 20), (39, 16), (39, 12)
    ], fill=DW[0])
    # Thick dark rye crust along top-left edge of leaning slice
    d.line([(40, 11), (44, 12)], fill=DW[5])
    vline(img, 40, 12, 16, DW[3])
    # Warm textured rye crumb face of the front leaning slice
    d.polygon([(41, 12), (44, 13), (45, 15), (44, 19), (41, 19), (41, 14)], fill=E[3])
    d.polygon([(41, 12), (43, 13), (43, 17), (41, 17)], fill=E[4])
    px(img, 42, 13, CW[4])                   # Soft crumb highlight
    px(img, 43, 15, E[1])                    # Rye seed/pore speck
    px(img, 42, 17, E[2])

    # 7. Front Oak Rail & Low Bench Apron (drawn in front of loaf lower edge so loaf sits IN channel!
    #    Notice open right end at x=42..43 so thick slices visibly spill/lean out the end!)
    rect_fill(img, 9, 16, 42, 23, W[0])
    # Top bevel of front oak channel wall (y=16..17)
    hline(img, 10, 41, 16, CW[4])            # Crisp lit top plane of front channel wall
    hline(img, 10, 35, 17, W[5])
    hline(img, 36, 41, 17, W[4])
    # Vertical front oak apron face (y=18..22)
    rect_fill(img, 10, 18, 41, 22, W[3])
    hline(img, 10, 41, 18, W[4])             # Upper front lit wood grain
    # Subtle horizontal oak wood grain & dwarven iron corner bolts
    hline(img, 15, 24, 20, W[2])
    hline(img, 27, 38, 21, W[2])
    hline(img, 10, 41, 22, W[1])             # Bottom shadow of oak apron
    for bx in (12, 26, 39):
        px(img, bx, 19, S[4])
        px(img, bx, 20, S[1])

    # Re-stamp Slice 3 overhanging corner in front of the right end of front rail (x=40..46)
    # so it unmistakably leans out the open right channel end!
    d.polygon([
        (40, 10), (44, 11), (46, 14),
        (45, 20), (41, 20), (39, 16), (39, 12)
    ], fill=DW[0])
    d.line([(40, 11), (44, 12)], fill=DW[5])
    vline(img, 40, 12, 16, DW[3])
    d.polygon([(41, 12), (44, 13), (45, 15), (44, 19), (41, 19), (41, 14)], fill=E[3])
    d.polygon([(41, 12), (43, 13), (43, 17), (41, 17)], fill=E[4])
    px(img, 42, 13, CW[4])
    px(img, 43, 15, E[1])
    px(img, 42, 17, E[2])

    # 8. Broad Copper Handwheel at the Left End (x=2..12, y=6..24)
    # Large dwarven spoked copper flywheel seen in 3/4 perspective on the left end of the bench
    # (ellipse ~10px wide x 18px tall, with rim thickness, 4 spokes, central steel hub, & crank knob)
    # Steel axle connecting handwheel hub (x=7, y=15) into left bench gear box (x=12, y=14)
    rect_fill(img, 7, 13, 12, 16, S[0])
    hline(img, 8, 11, 14, S[4])
    hline(img, 8, 11, 15, S[2])

    # Outer copper rim of broad handwheel (center=(7, 15), rx=4.5, ry=8.5 -> x=2..11, y=6..24)
    for y in range(6, 25):
        for x in range(2, 12):
            dx = (x - 6.5) / 4.6
            dy = (y - 15.0) / 8.8
            dist = math.hypot(dx, dy)
            if 0.60 <= dist <= 1.02:
                # Rim pixel
                if dist >= 0.87 or dist <= 0.68:
                    px(img, x, y, C[0])
                else:
                    # Lit on top-left, shaded on bottom-right
                    if x + y < 20:
                        px(img, x, y, C[5] if x <= 5 and y <= 11 else C[4])
                    elif x + y < 25:
                        px(img, x, y, C[3])
                    else:
                        px(img, x, y, C[2] if y < 22 else C[1])

    # Ensure crisp outer & inner copper rim outline continuity (no stray isolated pixels, clean pixel wheel)
    # Add 3D right-side rim thickness (x+1 shift in C[1]/C[0]) so the wheel has solid dwarven depth
    for y in range(8, 23):
        for x in range(7, 12):
            if img.getpixel((x, y)) == C[0] and img.getpixel((x + 1, y))[3] == 0:
                px(img, x + 1, y, C[0])
                px(img, x, y, C[2] if y < 15 else C[1])

    # 4 Copper Spokes radiating from central hub (6..7, 15) inside the wheel
    # Vertical spoke
    vline(img, 6, 9, 21, C[0])
    vline(img, 7, 9, 21, C[3])
    vline(img, 7, 9, 13, C[4])
    # Horizontal spoke
    hline(img, 4, 9, 15, C[4])
    hline(img, 4, 9, 16, C[1])

    # Central iron/copper hub boss (x=5..8, y=13..17)
    rect_fill(img, 5, 13, 8, 17, S[0])
    rect_fill(img, 6, 14, 7, 16, S[4])
    px(img, 6, 14, S[6])

    # Wooden crank handle knob sticking leftward from lower-left rim of copper handwheel (x=0..3, y=17..19)
    rect_fill(img, 1, 17, 4, 19, W[0])
    hline(img, 2, 3, 18, CW[4])
    px(img, 1, 18, W[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-hammerhead-coal-scuttle": (32, 32, draw_hammerhead_coal_scuttle),
        "fa-dwarven-hexagonal-bass-drum": (32, 32, draw_hexagonal_bass_drum),
        "fa-dwarven-geared-bread-slicer": (48, 32, draw_geared_bread_slicer),
    }

    for sprite_id, (expected_w, expected_h, draw_fn) in sprites.items():
        img = draw_fn()
        if img.mode != "RGBA" or img.size != (expected_w, expected_h):
            raise ValueError(f"{sprite_id}: Expected RGBA {(expected_w, expected_h)}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()