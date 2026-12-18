import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_HEX = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

PAL = {}
VALID_RGBS = set()
for k, hex_list in PALETTE_HEX.items():
    PAL[k] = []
    for h in hex_list:
        h = h.lstrip('#')
        rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        PAL[k].append(rgb + (255,))
        VALID_RGBS.add(rgb)

def px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)

def rect(img, x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), c)

def hline(img, x0, x1, y, c):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), c)

def vline(img, x, y0, y1, c):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), c)

def verify_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette in {path}")
    img.save(path, "PNG")

def draw_cheese_wheel_sled():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w = PAL["wood"]
    o = PAL["orange"]
    y = PAL["yellow"]
    st = PAL["steel"]
    ink = PAL["ink"]

    # Soft contact shadow under sled
    hline(img, 2, 29, 15, ink[0])
    hline(img, 1, 30, 14, ink[0])

    # Sled side runners (front runner visible at y=13..14, curved tips at x=1 and x=30)
    px(img, 1, 12, w[0])
    px(img, 1, 13, w[2])
    px(img, 30, 12, w[0])
    px(img, 30, 13, w[1])
    hline(img, 2, 29, 14, w[0])
    hline(img, 2, 29, 13, w[2])

    # Low slatted board (top plane y=8..11, front edge y=12)
    rect(img, 2, 8, 29, 11, w[4])
    hline(img, 2, 29, 7, w[0])
    vline(img, 1, 8, 12, w[0])
    vline(img, 30, 8, 12, w[0])
    hline(img, 2, 29, 12, w[1])
    
    # Board top-left highlight & slat gaps
    hline(img, 2, 28, 8, w[5])
    for sx in (7, 13, 19, 25):
        vline(img, sx, 8, 11, w[1])
        px(img, sx, 12, w[0])
        vline(img, sx + 1, 8, 11, w[5])

    # Iron binding bolts on sled corners
    px(img, 3, 9, st[2])
    px(img, 28, 9, st[1])
    px(img, 3, 11, st[2])
    px(img, 28, 11, st[1])

    # Broad orange cheese wheel (centered at x=12, 18px wide: x=3..20)
    # 3/4 top-down: top ellipse y=1..6, vertical cylinder front y=7..11
    top_spans = {
        1: (7, 16),
        2: (5, 18),
        3: (4, 19),
        4: (3, 20),
        5: (4, 19),
        6: (5, 18),
    }
    # Fill cylinder body first
    for cy in range(5, 11):
        x0, x1 = 3, 20
        if cy == 10:
            x0, x1 = 4, 19
        if cy == 11:
            x0, x1 = 6, 17
        hline(img, x0, x1, cy, o[2])

    # Cylinder front shading (orange rind)
    for cy in range(5, 12):
        for cx in range(3, 21):
            if img.getpixel((cx, cy))[3] != 0 and cy >= 5:
                if cx < 6:
                    px(img, cx, cy, o[3])
                elif cx < 13:
                    px(img, cx, cy, o[2])
                else:
                    px(img, cx, cy, o[1])

    # Cylinder bottom outline
    hline(img, 6, 17, 11, o[0])
    px(img, 4, 10, o[0]); px(img, 5, 10, o[0])
    px(img, 18, 10, o[0]); px(img, 19, 10, o[0])
    vline(img, 3, 4, 9, o[0])
    vline(img, 20, 4, 9, o[0])

    # Draw cheese wheel top plane (orange rind)
    for ty, (x0, x1) in top_spans.items():
        for tx in range(x0, x1 + 1):
            if ty == 1 or tx == x0 or tx == x1:
                px(img, tx, ty, o[0])
            elif ty == 2 and (tx == x0 + 1 or tx == x1 - 1):
                px(img, tx, ty, o[5])
            elif ty <= 3 and tx <= 13:
                px(img, tx, ty, o[4])
            else:
                px(img, tx, ty, o[3])
    hline(img, 7, 16, 1, o[0])
    hline(img, 7, 14, 2, o[5])

    # Front rim highlight separating top plane from front cylinder
    hline(img, 5, 12, 6, o[4])
    hline(img, 13, 18, 6, o[2])

    # Carve out wedge cavity on front-right of wheel (x=12..19, y=4..10)
    # Exposes First Cut Face (facing front-right: x=11..16, y=4..10)
    # and Second Cut Face (facing left/front: x=16..19, y=3..9)
    # Clear the wedge corner first to board/cut interior
    for cy in range(4, 11):
        for cx in range(12, 21):
            if cx + cy >= 17:
                # Re-expose board where wheel is cut away at bottom right
                if cy >= 8:
                    px(img, cx, cy, w[3] if cx % 6 != 1 else w[1])
                else:
                    px(img, cx, cy, (0, 0, 0, 0))

    # Cut face 1: interior wall of wheel running from center (11,4) to front-bottom (15,10)
    for dy in range(0, 5):
        # Vertical interior slice facing right-front
        for sy in range(4, 9):
            px(img, 11, sy, y[3])
            px(img, 12, sy + 1, y[4])
            px(img, 13, sy + 1, y[4])
            px(img, 14, sy + 2 if sy < 8 else 9, y[3])
    # Clean outline & buttery yellow fill for left cut face inside wheel (x=11..15, y=4..10)
    rect(img, 11, 4, 15, 9, y[4])
    vline(img, 11, 4, 9, o[1])  # inner rind edge at center cut
    hline(img, 11, 15, 4, o[2]) # top rind crust edge
    hline(img, 11, 15, 10, y[0]) # bottom edge on board

    # Cut face 2: interior wall of wheel running from center (12,4) out to right edge (19,4..8)
    rect(img, 15, 4, 19, 8, y[2])
    hline(img, 15, 19, 3, o[0])
    hline(img, 15, 18, 4, o[3])
    vline(img, 19, 4, 8, o[0])
    hline(img, 15, 19, 9, y[0])
    vline(img, 15, 4, 9, y[1]) # inner corner crease between the two faces

    # Large cheese holes ("eyes") on the wheel's two cut faces
    # Hole 1 on brighter left cut face (x=12..13, y=6..7)
    px(img, 12, 6, y[1]); px(img, 13, 6, y[2])
    px(img, 12, 7, y[2]); px(img, 13, 7, y[5])
    # Hole 2 on left cut face (x=14, y=8)
    px(img, 14, 8, y[1])
    # Hole 3 (large 2x2) on shaded right cut face (x=16..17, y=5..6)
    px(img, 16, 5, y[0]); px(img, 17, 5, y[1])
    px(img, 16, 6, y[1]); px(img, 17, 6, y[3])
    # Hole 4 on right cut face (x=18, y=7)
    px(img, 18, 7, y[0])

    # Pulled-forward cheese wedge resting on the right side of the sled board (x=20..28, y=5..12)
    # 3/4 view: top triangular orange rind (y=5..7), left cut yellow face (x=20..25, y=7..11), right curved orange rind (x=26..28, y=6..11)
    # Wedge contact shadow on sled board
    hline(img, 20, 28, 12, w[0])

    # Top plane of pulled wedge (orange rind triangle pointing left-up toward x=20, y=6)
    hline(img, 21, 26, 5, o[0])
    hline(img, 21, 26, 6, o[4])
    hline(img, 20, 27, 7, o[3])
    px(img, 20, 6, o[0])
    px(img, 27, 6, o[0])

    # Exposed buttery yellow cut face on the front-left of the pulled wedge (x=20..25, y=8..11)
    rect(img, 20, 8, 25, 11, y[4])
    vline(img, 19, 7, 11, y[0])
    hline(img, 20, 25, 11, y[0])
    # Buttery highlight along top cut edge
    hline(img, 20, 24, 8, y[5])
    # Large holes on the pulled wedge's cut face
    px(img, 21, 9, y[1]); px(img, 22, 9, y[2])
    px(img, 21, 10, y[2]); px(img, 22, 10, y[5])
    px(img, 24, 9, y[1])

    # Outer curved orange rind on the right side of the pulled wedge (x=26..28, y=7..11)
    rect(img, 26, 7, 27, 10, o[2])
    vline(img, 26, 7, 10, o[1])
    vline(img, 28, 7, 10, o[0])
    hline(img, 26, 27, 11, o[0])

    return img

def draw_butter_churn():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    wd = PAL["wood"]
    st = PAL["steel"]
    dw = PAL["darkwood"]
    wh = PAL["white"]
    ink = PAL["ink"]

    # Contact shadow under broad base (y=29..31, x=1..14)
    hline(img, 3, 12, 31, ink[0])
    hline(img, 2, 13, 30, ink[0])
    hline(img, 1, 14, 29, ink[0])

    # Tapered cream-staved churn body from y=10 (top lid rim, width 10: x=3..12)
    # down to y=29 (broad base, width 14: x=1..14)
    for y in range(12, 30):
        if y < 16:
            x0, x1 = 3, 12
        elif y < 22:
            x0, x1 = 2, 13
        else:
            x0, x1 = 1, 14

        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, cr[0])
            else:
                # Cylindrical shading across cream staves (light from top-left)
                rel = (x - x0) / float(x1 - x0)
                if rel < 0.22:
                    c = cr[4]
                elif rel < 0.45:
                    c = cr[6]
                elif rel < 0.72:
                    c = cr[5]
                elif rel < 0.88:
                    c = cr[3]
                else:
                    c = cr[2]
                px(img, x, y, c)

        # Vertical stave seams
        if y < 16:
            seams = (5, 8, 10)
        elif y < 22:
            seams = (4, 7, 10)
        else:
            seams = (4, 7, 11)
        for sx in seams:
            px(img, sx, y, cr[2] if sx < 8 else cr[1])

    # Rounded bottom contour of broad base at y=28..30
    hline(img, 1, 14, 28, cr[1])
    px(img, 1, 28, cr[0]); px(img, 14, 28, cr[0])
    hline(img, 2, 13, 29, cr[0])
    hline(img, 4, 11, 29, cr[1])
    hline(img, 4, 11, 30, cr[0])

    # Two dark metal/iron hoops across the front (curved slightly down in 3/4 view)
    # Upper hoop around y=16..17 (x=2..13)
    for x in range(2, 14):
        hy = 16 if (x in (2, 13)) else 17
        if x in (2, 13):
            px(img, x, hy, st[0])
            px(img, x, hy + 1, st[0])
        elif x in (3, 4):
            px(img, x, hy, st[2])
            px(img, x, hy + 1, st[1])
        elif x in (5, 6):
            px(img, x, hy, st[3])
            px(img, x, hy + 1, st[1])
        elif x < 10:
            px(img, x, hy, st[1])
            px(img, x, hy + 1, st[0])
        else:
            px(img, x, hy, st[0])
            px(img, x, hy + 1, st[0])
    # Rivet on upper hoop
    px(img, 6, 17, st[4])

    # Lower hoop around y=24..25 (x=1..14)
    for x in range(1, 15):
        hy = 24 if (x in (1, 14)) else 25
        if x in (1, 14):
            px(img, x, hy, st[0])
            px(img, x, hy + 1, st[0])
        elif x in (2, 3, 4):
            px(img, x, hy, st[2])
            px(img, x, hy + 1, st[1])
        elif x in (5, 6, 7):
            px(img, x, hy, st[3])
            px(img, x, hy + 1, st[1])
        elif x < 11:
            px(img, x, hy, st[1])
            px(img, x, hy + 1, st[0])
        else:
            px(img, x, hy, st[0])
            px(img, x, hy + 1, st[0])
    # Rivet on lower hoop
    px(img, 5, 25, st[4])

    # 3/4 Top-down churn lid & recessed wooden rim (y=9..14, x=3..12)
    # Outer cream stave lip at top plane
    hline(img, 4, 11, 9, cr[0])
    px(img, 3, 10, cr[0]); px(img, 12, 10, cr[0])
    hline(img, 4, 11, 10, cr[5])
    px(img, 3, 11, cr[0]); px(img, 12, 11, cr[0])
    px(img, 3, 12, cr[0]); px(img, 12, 12, cr[0])
    # Recessed lid plane inside rim (y=11..12, x=4..11)
    hline(img, 4, 11, 11, cr[4])
    hline(img, 4, 11, 12, cr[5])
    # Front lip of top rim at y=13
    hline(img, 4, 8, 13, cr[6])
    hline(img, 9, 11, 13, cr[3])
    hline(img, 4, 11, 14, cr[1])

    # Raised center collar / butter splash around dasher hole (x=6..9, y=10..12)
    rect(img, 6, 10, 9, 12, cr[2])
    px(img, 6, 11, wh[6])
    px(img, 7, 12, wh[5])
    px(img, 8, 11, cr[1])

    # Thick vertical dasher pole going through the lid (x=6..9, y=3..11)
    for y in range(4, 12):
        px(img, 6, y, wd[0])
        px(img, 7, y, wd[6])
        px(img, 8, y, wd[4])
        px(img, 9, y, wd[0])

    # Thick T-handle at top of dasher (x=3..12, y=1..4)
    hline(img, 4, 11, 1, wd[0])
    hline(img, 4, 11, 2, wd[6])
    px(img, 3, 2, wd[0]); px(img, 12, 2, wd[0])
    hline(img, 4, 11, 3, wd[4])
    px(img, 3, 3, wd[0]); px(img, 12, 3, wd[0])
    px(img, 10, 2, wd[5]); px(img, 11, 2, wd[3])
    px(img, 10, 3, wd[2]); px(img, 11, 3, wd[1])
    hline(img, 4, 6, 4, wd[0])
    hline(img, 9, 11, 4, wd[0])

    return img

def draw_snug_settle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    tl = PAL["tile"]
    ink = PAL["ink"]

    # Contact shadow under entire settle (x=2..45, y=29..31)
    hline(img, 3, 44, 31, ink[0])
    hline(img, 2, 45, 30, ink[0])

    # 1. Tall solid honey-oak back (x=5..42, y=1..18)
    # Top thickness plane of backrest in 3/4 view (y=1..3, x=5..42)
    hline(img, 5, 42, 1, fw[0])
    hline(img, 5, 42, 2, cd[6])
    hline(img, 5, 42, 3, fw[5])
    px(img, 4, 2, fw[0]); px(img, 4, 3, fw[0])
    px(img, 43, 2, fw[0]); px(img, 43, 3, fw[0])
    hline(img, 5, 42, 4, fw[2]) # front crease under top rail crown

    # Front face of tall solid paneled backrest (y=5..16, x=6..41)
    rect(img, 6, 5, 41, 16, fw[4])
    # Upper rail (y=5..6) and lower rail (y=14..15)
    hline(img, 6, 41, 5, fw[5])
    hline(img, 6, 41, 6, fw[3])
    hline(img, 6, 41, 14, fw[3])

    # Four vertical sunken fielded honey-oak panels across the back
    panel_spans = [(8, 14), (16, 22), (25, 31), (33, 39)]
    for px0, px1 in panel_spans:
        # Panel recessed border
        hline(img, px0, px1, 7, fw[1])
        vline(img, px0, 7, 13, fw[1])
        hline(img, px0 + 1, px1, 13, fw[5])
        vline(img, px1, 8, 13, fw[5])
        # Fielded panel center with top-left honey-oak highlight
        rect(img, px0 + 1, 8, px1 - 1, 12, fw[4])
        hline(img, px0 + 1, px1 - 2, 8, fw[5])
        vline(img, px0 + 1, 8, 11, fw[5])
        vline(img, px1 - 1, 9, 12, fw[3])
        hline(img, px0 + 2, px1 - 1, 12, fw[3])

    # Vertical stile highlights between panels
    for sx in (15, 23, 24, 32):
        vline(img, sx, 7, 13, fw[4] if sx != 23 else fw[5])

    # 2. Broad winglike end panels (left wing x=2..8, right wing x=39..45, y=2..29)
    # Left wing has a broad top-facing beveled plane (x=2..7, y=2..14) + outer side + wide front face
    # Left wing top bevel & curved shoulder (y=2..7)
    rect(img, 3, 3, 7, 6, cd[6])
    hline(img, 3, 7, 2, fw[0])
    vline(img, 2, 3, 29, fw[0])
    vline(img, 8, 3, 18, fw[0])
    # Sweeping armrest step-down at y=7..18 (broad wing profile in 3/4 view)
    rect(img, 3, 7, 7, 12, fw[5])
    hline(img, 3, 7, 13, cd[6]) # horizontal armrest top surface
    hline(img, 3, 8, 14, cd[6])
    hline(img, 3, 8, 15, fw[5])
    vline(img, 9, 14, 29, fw[0])
    # Left wing front-facing wide timber slab below armrest (x=3..8, y=16..29)
    rect(img, 3, 16, 8, 29, fw[4])
    vline(img, 3, 4, 28, fw[5]) # left edge highlight
    vline(img, 4, 16, 28, fw[5])
    vline(img, 8, 16, 28, fw[2])
    hline(img, 2, 9, 29, fw[0])
    # Decorative wing inner shadow line
    vline(img, 7, 4, 12, fw[3])

    # Right wing (x=39..45, y=2..29) - shows broad inner face (x=39..41) and top/front face (x=42..44)
    hline(img, 40, 44, 2, fw[0])
    vline(img, 45, 3, 29, fw[0])
    # Inner face of right wing (visible in 3/4 view, shaded slightly)
    rect(img, 40, 3, 41, 17, fw[2])
    vline(img, 39, 3, 16, fw[1])
    # Top plane & front face of right wing
    rect(img, 42, 3, 44, 6, fw[5])
    rect(img, 42, 7, 44, 12, fw[4])
    hline(img, 39, 44, 13, cd[5]) # armrest top surface
    hline(img, 39, 44, 14, fw[5])
    hline(img, 39, 44, 15, fw[4])
    vline(img, 38, 14, 29, fw[0])
    rect(img, 39, 16, 44, 29, fw[3])
    vline(img, 39, 16, 28, fw[4])
    vline(img, 44, 4, 28, fw[1])
    hline(img, 38, 45, 29, fw[0])

    # 3. Faded blue seat cushion (x=9..38, y=14..20)
    # 3/4 top-down: deep visible top plane (y=14..18) + plump front bullnose edge (y=19..20)
    hline(img, 9, 38, 14, tl[0]) # rear seam against backrest
    rect(img, 9, 15, 38, 17, tl[4]) # faded blue top plane
    hline(img, 10, 36, 15, tl[5])   # top-left light on cushion
    hline(img, 10, 28, 16, tl[5])
    # Tufted buttons / dimples on cushion top plane
    for tx in (14, 21, 26, 33):
        px(img, tx, 16, tl[2])
        px(img, tx, 17, tl[6])
    # Front roll of cushion (y=18..20)
    hline(img, 9, 38, 18, tl[6]) # bright upper piping highlight
    hline(img, 9, 38, 19, tl[3]) # front face of cushion
    hline(img, 9, 38, 20, tl[1]) # shaded underside of cushion
    # Right side cushion shadow from right wing
    vline(img, 37, 15, 19, tl[2])
    vline(img, 38, 15, 19, tl[1])

    # 4. Oak seat frame and two open boot cubbies below (x=9..38, y=21..29)
    # Seat rail directly under cushion (y=21)
    hline(img, 9, 38, 21, fw[0])
    hline(img, 9, 38, 22, fw[4])
    hline(img, 9, 24, 22, fw[5])

    # Bottom plinth rail (y=28..29)
    hline(img, 9, 38, 28, fw[4])
    hline(img, 9, 38, 29, fw[0])

    # Center vertical divider between the two boot cubbies (x=23..24, y=22..28)
    vline(img, 22, 23, 27, fw[0])
    vline(img, 23, 22, 28, fw[5])
    vline(img, 24, 22, 28, fw[3])
    vline(img, 25, 23, 27, fw[0])

    # Left open boot cubby (x=10..21, y=23..27)
    rect(img, 10, 23, 21, 25, dw[0]) # deep dark interior top
    rect(img, 10, 26, 21, 27, wd[2]) # visible interior wooden floor plane in 3/4 view
    hline(img, 10, 21, 27, fw[3])    # front lip of cubby floor
    vline(img, 10, 23, 27, dw[1])

    # Pair of leather boots tucked inside left cubby (x=13..18, y=24..27)
    rect(img, 13, 24, 14, 26, wd[4])
    px(img, 14, 26, wd[5]); px(img, 15, 26, wd[5])
    rect(img, 17, 24, 18, 26, wd[3])
    px(img, 18, 26, wd[4]); px(img, 19, 26, wd[4])

    # Right open boot cubby (x=26..37, y=23..27)
    rect(img, 26, 23, 37, 25, dw[0]) # deep dark interior top
    rect(img, 26, 26, 37, 27, wd[2]) # visible interior floor plane
    hline(img, 26, 37, 27, fw[2])    # front lip of cubby floor
    vline(img, 26, 23, 26, wd[3])    # inner left wall of right cubby lit from top-left

    # Boot / wooden shoe visible in right cubby (x=30..34, y=24..26)
    rect(img, 30, 24, 31, 26, cd[3])
    px(img, 32, 26, cd[4])

    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-cheese-wheel-sled": draw_cheese_wheel_sled(),
        "fa-butter-churn": draw_butter_churn(),
        "fa-snug-settle": draw_snug_settle(),
    }

    for sprite_id, img in sprites.items():
        verify_and_save(img, out_dir / f"{sprite_id}.png")

if __name__ == "__main__":
    main()