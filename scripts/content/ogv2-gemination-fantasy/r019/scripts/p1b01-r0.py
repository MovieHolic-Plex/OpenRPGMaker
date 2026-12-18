import math
import os
from pathlib import Path
import random
import sys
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    if x0 > x1 or y0 > y1:
        return
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def hline(img, x0, x1, y, color):
    rect(img, x0, y, x1, y, color)


def vline(img, x, y0, y1, color):
    rect(img, x, y0, x, y1, color)


def draw_salt_slab():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    wh = PAL["white"]
    nv = PAL["navy"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # Ground contact shadows (opaque dark ramp shades)
    hline(img, 6, 45, 15, ink[0])
    px(img, 5, 15, pv[0])
    px(img, 46, 15, pv[0])
    px(img, 46, 14, pv[0])
    hline(img, 2, 4, 12, pv[0])

    # --- SLAB 1: Bottom slab (x=5..46, y=7..14), sticking out right & front ---
    rect(img, 5, 7, 46, 14, cr[0])
    # Top plane (visible on far right x=41..45)
    rect(img, 6, 8, 45, 10, cr[4])
    rect(img, 44, 8, 45, 10, cr[3])
    rect(img, 42, 8, 43, 10, cr[2])  # shadow cast by middle slab
    hline(img, 43, 44, 10, cr[5])
    # Front face (y=11..13)
    hline(img, 6, 28, 11, cr[4])
    hline(img, 29, 43, 11, cr[3])
    hline(img, 44, 45, 11, cr[2])
    hline(img, 6, 25, 12, cr[3])
    hline(img, 26, 42, 12, cr[2])
    hline(img, 43, 45, 12, cr[1])
    hline(img, 6, 20, 13, cr[2])
    hline(img, 21, 45, 13, cr[1])
    # Salt grain fractures on bottom slab
    px(img, 8, 12, cr[1])
    px(img, 8, 13, cr[1])
    px(img, 9, 12, cr[5])
    px(img, 38, 12, cr[1])
    px(img, 39, 13, cr[0])
    px(img, 39, 11, cr[4])

    # --- SLAB 2: Middle staggered slab (x=1..42, y=4..11), sticking out left ---
    rect(img, 1, 4, 42, 11, cr[0])
    # Soften part of horizontal seam between Slab 2 and Slab 1
    hline(img, 6, 26, 11, cr[1])
    # Top plane (visible left x=2..6 and right x=35..41)
    rect(img, 2, 5, 41, 7, cr[5])
    hline(img, 2, 5, 5, cr[6])
    vline(img, 2, 5, 7, cr[6])
    vline(img, 5, 5, 7, cr[3])  # shadow cast by top slab on left terrace
    rect(img, 35, 5, 41, 7, cr[4])
    rect(img, 40, 5, 41, 7, cr[3])
    rect(img, 35, 5, 38, 7, cr[2])  # shadow under chipped corner
    # Small loose salt crystal crumb on right terrace
    px(img, 40, 6, cr[6])
    px(img, 41, 6, cr[2])
    # Front face of Slab 2 (y=8..10)
    hline(img, 2, 8, 8, cr[5])
    hline(img, 9, 34, 8, cr[4])
    hline(img, 35, 41, 8, cr[3])
    hline(img, 2, 7, 9, cr[4])
    hline(img, 8, 33, 9, cr[3])
    hline(img, 34, 41, 9, cr[2])
    hline(img, 2, 26, 10, cr[2])
    hline(img, 27, 41, 10, cr[1])
    # Crystalline cracks on Slab 2
    px(img, 4, 9, cr[1])
    px(img, 4, 10, cr[1])
    px(img, 3, 8, cr[6])
    px(img, 38, 8, cr[2])
    px(img, 38, 9, cr[1])

    # --- SLAB 3: Top slab (x=6..39, y=1..8) with CHIPPED CORNER at front-right ---
    # Base outline & shape excluding broken front-right corner
    hline(img, 6, 38, 1, cr[0])
    for y in range(2, 8):
        px(img, 6, y, cr[0])
    hline(img, 6, 34, 8, cr[1])
    hline(img, 26, 34, 8, cr[0])

    # Top plane of Slab 3 (y=2..5)
    rect(img, 7, 2, 38, 5, cr[5])
    hline(img, 7, 29, 2, cr[6])
    vline(img, 7, 2, 5, cr[6])
    hline(img, 7, 33, 5, cr[6])
    # Mineral salt veins & crystal sparkles on top plane
    hline(img, 10, 11, 3, cr[4])
    hline(img, 22, 24, 4, cr[4])
    hline(img, 31, 32, 3, cr[4])
    px(img, 9, 5, wh[6])
    px(img, 18, 3, wh[6])
    px(img, 26, 5, wh[6])

    # Front face of Slab 3 left of chip (x=7..33, y=6..7)
    hline(img, 7, 19, 6, cr[4])
    hline(img, 20, 33, 6, cr[3])
    hline(img, 7, 17, 7, cr[3])
    hline(img, 18, 33, 7, cr[2])
    px(img, 10, 6, cr[2])
    px(img, 10, 7, cr[1])

    # Carve & shade the CHIPPED CORNER on top-right/front-right (x=34..39, y=2..7)
    # Restore Slab 2 terrace pixels beyond the jagged break
    px(img, 39, 2, cr[0])
    px(img, 39, 3, cr[0])
    px(img, 39, 4, cr[0])
    px(img, 39, 5, cr[3])
    px(img, 38, 5, cr[2])
    px(img, 38, 6, cr[0])
    px(img, 37, 6, cr[2])
    px(img, 37, 7, cr[0])
    px(img, 36, 7, cr[0])
    px(img, 35, 7, cr[0])
    px(img, 34, 8, cr[0])

    # Jagged sharp crystalline break ridge on top slab
    ridge = [(34, 5), (35, 4), (36, 4), (37, 3), (38, 2)]
    for rx, ry in ridge:
        px(img, rx, ry, cr[6])
    px(img, 35, 4, wh[6])
    px(img, 37, 3, wh[6])

    # Stepped rough fracture facet inside the chipped corner
    px(img, 34, 6, cr[3])
    px(img, 34, 7, cr[2])
    px(img, 35, 5, cr[3])
    px(img, 35, 6, cr[2])
    px(img, 36, 5, cr[2])
    px(img, 36, 6, cr[1])
    px(img, 37, 4, cr[3])
    px(img, 37, 5, cr[1])
    px(img, 38, 3, cr[2])
    px(img, 38, 4, cr[1])

    # --- INDIGO CARRYING STRAP & BRASS BUCKLE ---
    # Vertical binding bands wrapping over the stack (x=12..15 and x=28..31)
    for sx, lit in [(12, True), (28, False)]:
        # Cast shadow 1px to the right on the ivory slabs
        for sy in [2, 3, 4, 5]:
            px(img, sx + 4, sy, cr[3])
        for sy in [6, 7, 12, 13]:
            px(img, sx + 4, sy, cr[1])

        # Over top plane (y=1..5)
        hline(img, sx, sx + 3, 1, nv[0])
        for sy in range(2, 6):
            px(img, sx, sy, nv[0])
            px(img, sx + 1, sy, nv[4] if lit else nv[3])
            px(img, sx + 2, sy, nv[3] if lit else nv[2])
            px(img, sx + 3, sy, nv[0])
        px(img, sx + 1, 2, nv[5] if lit else nv[4])
        px(img, sx + 1, 5, nv[5] if lit else nv[4])

        # Down upper front & lower front (y=6..7 and y=12..14)
        for sy in [6, 7, 12, 13]:
            px(img, sx, sy, nv[0])
            px(img, sx + 1, sy, nv[3] if (lit and sy < 10) else nv[2])
            px(img, sx + 2, sy, nv[2] if sy < 10 else nv[1])
            px(img, sx + 3, sy, nv[0])
        hline(img, sx, sx + 3, 14, nv[0])

    # Broad horizontal indigo carrying strap across the front (x=8..35, y=8..11)
    rect(img, 8, 8, 35, 11, nv[0])
    hline(img, 9, 25, 9, nv[4])
    hline(img, 26, 34, 9, nv[3])
    hline(img, 9, 23, 10, nv[3])
    hline(img, 24, 34, 10, nv[2])
    # Stitch highlights & rivets where front strap meets vertical wraps
    for rx in [10, 14, 29, 33]:
        px(img, rx, 9, nv[5])
    # Punched eyelet holes on right side of strap
    px(img, 26, 10, nv[0])
    px(img, 31, 10, nv[0])
    # Cast shadow directly under broad front strap onto bottom slab
    hline(img, 9, 35, 12, cr[1])
    for sx in [12, 28]:
        px(img, sx, 12, nv[0])
        px(img, sx + 1, 12, nv[2])
        px(img, sx + 2, 12, nv[1])
        px(img, sx + 3, 12, nv[0])

    # Brass buckle across the front center (x=19..23, y=7..12)
    rect(img, 19, 7, 23, 12, yl[0])
    # Lit brass frame
    hline(img, 19, 22, 7, yl[4])
    px(img, 19, 7, yl[5])
    px(img, 20, 7, yl[5])
    vline(img, 19, 8, 11, yl[4])
    hline(img, 20, 22, 11, yl[3])
    vline(img, 22, 8, 11, yl[2])
    # Inner buckle window & tongue pin
    rect(img, 20, 8, 21, 10, nv[1])
    px(img, 20, 9, yl[5])
    px(img, 21, 9, yl[3])
    # Overlapping tucked strap tongue to the right of buckle
    px(img, 24, 9, nv[4])
    px(img, 25, 9, nv[4])
    px(img, 24, 10, nv[2])
    px(img, 25, 10, nv[1])

    return img


SPIRAL_END_TEMPLATE = [
    "____OOOOOO____",
    "__OORRRRRROO__",
    "_OR..IIII..RO_",
    "OR..II..III.RO",
    "OR.II.....IIRO",
    "OR.I..III..IRO",
    "OR.I.II.II.IRO",
    "OR.I....II.IRO",
    "OR.II..II.IIRO",
    "OR..IIII..I.RO",
    "_OR......IIRO_",
    "__OORRRRRROO__",
    "____OOOOOO____",
]


def stamp_carpet_end(img, x0, y0, rug_ramp, flip_x=False, flip_y=False):
    cr = PAL["cream"]
    nv = PAL["navy"]
    for dy in range(13):
        sy = 12 - dy if flip_y else dy
        row = SPIRAL_END_TEMPLATE[sy]
        for dx in range(14):
            sx = 13 - dx if flip_x else dx
            ch = row[sx]
            if ch == "_":
                continue
            # Directional top-left lighting factor across the 14x13 end face
            light = (13 - dx) + (12 - dy)  # 0 (bottom-right) .. 25 (top-left)
            if ch == "O":
                col = rug_ramp[0]
            elif ch == "R":
                if light >= 17:
                    col = rug_ramp[4]
                elif light >= 11:
                    col = rug_ramp[3]
                else:
                    col = rug_ramp[2]
            elif ch == ".":
                if light >= 18:
                    col = cr[6]
                elif light >= 12:
                    col = cr[5]
                elif light >= 7:
                    col = cr[4]
                else:
                    col = cr[3]
            elif ch == "I":
                if light >= 18:
                    col = nv[3]
                elif light >= 10:
                    col = nv[2]
                elif light >= 5:
                    col = nv[1]
                else:
                    col = nv[0]
            px(img, x0 + dx, y0 + dy, col)


def draw_carpet_rolls():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    tl = PAL["teal"]
    ch = PAL["cha"]
    yl = PAL["yellow"]
    nv = PAL["navy"]
    cr = PAL["cream"]
    st = PAL["steel"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # Ground contact shadow under the triangular bundle
    hline(img, 4, 13, 30, ink[0])
    hline(img, 18, 27, 30, ink[0])
    px(img, 3, 30, pv[0])
    px(img, 28, 30, pv[0])
    hline(img, 12, 19, 29, ink[0])

    # Deep central crevice between the two lower rolls
    rect(img, 14, 17, 17, 27, ink[0])

    # --- 1. BOTTOM-LEFT CARPET ROLL (Teal wool) ---
    # Receding cylindrical top/flank (x=1..14, y=10..20)
    hline(img, 5, 11, 10, tl[0])
    hline(img, 3, 13, 11, tl[0])
    hline(img, 5, 9, 11, tl[4])
    hline(img, 10, 12, 11, tl[2])
    for y in range(12, 21):
        px(img, 1, y, tl[0])
        px(img, 2, y, tl[3])
        px(img, 3, y, tl[4])
        px(img, 4, y, tl[4])
        px(img, 5, y, tl[3])
        px(img, 6, y, tl[3])
        px(img, 7, y, tl[2])
        px(img, 8, y, tl[1])
        px(img, 9, y, tl[0])
    # Woven cream/gold band on teal cylinder
    px(img, 2, 15, cr[4])
    px(img, 3, 14, cr[5])
    px(img, 4, 14, cr[5])
    px(img, 5, 14, cr[4])
    px(img, 6, 15, cr[3])

    # --- 2. BOTTOM-RIGHT CARPET ROLL (Warm Cha/Kilim wool) ---
    # Receding cylindrical top/flank (x=17..30, y=10..20)
    hline(img, 20, 26, 10, ch[0])
    hline(img, 18, 28, 11, ch[0])
    hline(img, 20, 24, 11, ch[4])
    hline(img, 25, 27, 11, ch[3])
    for y in range(12, 21):
        px(img, 22, y, ch[0])
        px(img, 23, y, ch[1])
        px(img, 24, y, ch[3])
        px(img, 25, y, ch[4])
        px(img, 26, y, ch[5])
        px(img, 27, y, ch[4])
        px(img, 28, y, ch[3])
        px(img, 29, y, ch[2])
        px(img, 30, y, ch[0])
    # Woven indigo/cream band on right cylinder
    px(img, 25, 14, nv[2])
    px(img, 26, 14, cr[4])
    px(img, 27, 14, nv[2])
    px(img, 28, 15, cr[3])
    px(img, 29, 15, nv[1])

    # --- Ocher binding strap wrapping outer flanks & bottom notch ---
    # Left flank wrap (sloping up-right from x=1,y=14 to x=9,y=6)
    for step in range(8):
        sx = 1 + step
        sy = 12 - (step // 2)
        px(img, sx, sy - 1, yl[0])
        px(img, sx, sy, yl[4] if step < 5 else yl[3])
        px(img, sx, sy + 1, yl[3] if step < 5 else yl[2])
        px(img, sx, sy + 2, yl[0])
    # Right flank wrap (sloping down-right from x=22,y=6 to x=30,y=14)
    for step in range(8):
        sx = 30 - step
        sy = 12 - (step // 2)
        px(img, sx, sy - 1, yl[0])
        px(img, sx, sy, yl[3] if step > 3 else yl[2])
        px(img, sx, sy + 1, yl[2] if step > 3 else yl[1])
        px(img, sx, sy + 2, yl[0])
    # Bottom tucked strap peeking in central gap under the rolls
    rect(img, 14, 26, 17, 28, yl[0])
    hline(img, 15, 16, 26, yl[2])
    hline(img, 15, 16, 27, yl[1])

    # Stamp near circular ends of bottom-left and bottom-right rolls (14x13)
    stamp_carpet_end(img, 1, 17, tl, flip_x=False, flip_y=False)
    stamp_carpet_end(img, 17, 17, ch, flip_x=True, flip_y=False)

    # Subtle contact shadow from top red roll onto inner upper rims of lower ends
    px(img, 9, 18, tl[0])
    px(img, 10, 18, tl[0])
    px(img, 11, 19, tl[0])
    px(img, 21, 18, ch[0])
    px(img, 22, 18, ch[0])
    px(img, 20, 19, ch[0])

    # --- 3. TOP RED CARPET ROLL (x=9..22, y=1..20) ---
    # Receding red cylindrical top plane (y=1..10)
    hline(img, 13, 18, 1, rd[0])
    hline(img, 11, 20, 2, rd[0])
    hline(img, 13, 16, 2, rd[4])
    hline(img, 17, 18, 2, rd[3])
    for y in range(3, 11):
        px(img, 9, y, rd[0])
        px(img, 10, y, rd[3])
        px(img, 11, y, rd[4])
        px(img, 12, y, rd[5] if y < 8 else rd[4])
        px(img, 13, y, rd[5])
        px(img, 14, y, rd[4])
        px(img, 15, y, rd[4])
        px(img, 16, y, rd[3])
        px(img, 17, y, rd[3])
        px(img, 18, y, rd[2])
        px(img, 19, y, rd[2])
        px(img, 20, y, rd[1])
        px(img, 21, y, rd[1])
        px(img, 22, y, rd[0])
    # Subtle woven pattern ticks on red top behind and ahead of strap
    px(img, 14, 2, cr[5])
    px(img, 16, 2, nv[2])
    px(img, 12, 8, nv[2])
    px(img, 15, 7, cr[4])
    px(img, 18, 8, nv[1])

    # --- OCHER STRAP OVER THE RED TOP ROLL (y=3..7, curving with cylinder) ---
    for x in range(9, 23):
        # Curve 1px higher across the center crest of the cylinder
        cy = 3 if 12 <= x <= 19 else 4
        if x in (9, 22):
            cy = 5
        px(img, x, cy, yl[0])
        if x <= 14:
            c_top, c_bot = yl[5] if x in (12, 13) else yl[4], yl[3]
        elif x <= 18:
            c_top, c_bot = yl[3], yl[2]
        else:
            c_top, c_bot = yl[2], yl[1]
        px(img, x, cy + 1, c_top)
        px(img, x, cy + 2, c_bot)
        px(img, x, cy + 3, yl[0])
        # 1px cast shadow on red wool in front of strap
        if 11 <= x <= 20:
            px(img, x, cy + 4, rd[1])

    # Metal cinch buckle on the ocher strap atop the red roll (x=14..17, y=3..6)
    rect(img, 14, 3, 17, 6, st[1])
    px(img, 14, 3, st[5])
    px(img, 15, 3, st[4])
    px(img, 16, 3, st[3])
    px(img, 14, 4, st[4])
    px(img, 14, 5, st[3])
    px(img, 15, 6, st[2])
    px(img, 16, 6, st[2])
    px(img, 15, 4, yl[4])
    px(img, 16, 4, st[5])  # buckle prong
    px(img, 15, 5, yl[3])
    px(img, 16, 5, yl[2])

    # Stamp near circular end of the red top roll (x=9..22, y=8..20)
    stamp_carpet_end(img, 9, 8, rd, flip_x=False, flip_y=True)

    return img


def draw_sand_sieve():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    mp = PAL["maple"]
    wd = PAL["wood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    sw = PAL["straw"]
    ink = PAL["ink"]
    pv = PAL["pavement"]

    # --- 1. CONTACT SHADOWS & UNDER-RIM CAVITY ---
    hline(img, 3, 7, 27, ink[0])
    px(img, 2, 27, pv[0])
    hline(img, 24, 28, 27, ink[0])
    px(img, 29, 27, pv[0])
    hline(img, 9, 22, 30, ink[0])
    px(img, 8, 30, pv[0])
    px(img, 23, 30, pv[0])
    hline(img, 7, 24, 29, ink[0])
    # Dark open shadow gap directly beneath the propped sieve frame
    rect(img, 7, 21, 24, 24, ink[0])

    # --- 2. TWO WOODEN WEDGE FEET (propping back up & tapering forward) ---
    # Rear upright wedge shoulders peeking out along upper-mid outer sides
    vline(img, 2, 10, 21, wd[0])
    vline(img, 3, 9, 10, wd[0])
    vline(img, 3, 11, 20, wd[4])
    vline(img, 29, 10, 21, wd[0])
    vline(img, 28, 9, 10, wd[0])
    vline(img, 28, 11, 20, wd[2])

    # Left wedge foot tapering forward (x=3..7, y=21..26)
    rect(img, 3, 21, 7, 26, wd[0])
    hline(img, 4, 6, 22, wd[3])  # shadow under red front rim
    hline(img, 4, 6, 23, wd[5])  # forward-sloping wedge ramp
    hline(img, 4, 5, 24, wd[6])  # sunlit bevel highlight
    px(img, 6, 24, wd[4])
    hline(img, 4, 5, 25, wd[4])  # low front wedge toe
    px(img, 6, 25, wd[2])

    # Right wedge foot tapering forward (x=24..28, y=21..26)
    rect(img, 24, 21, 28, 26, wd[0])
    hline(img, 25, 27, 22, wd[2])  # shadow under red front rim
    hline(img, 25, 26, 23, wd[4])  # forward-sloping wedge ramp
    px(img, 27, 23, wd[3])
    hline(img, 25, 26, 24, wd[5])
    px(img, 27, 24, wd[3])
    hline(img, 25, 26, 25, wd[3])  # low front wedge toe
    px(img, 27, 25, wd[2])

    # --- 3. HEAP OF SIFTED YELLOW SAND UNDER THE LOW FRONT RIM ---
    sand_spans = [
        (22, 9, 22),
        (23, 8, 23),
        (24, 7, 24),
        (25, 6, 25),
        (26, 6, 25),
        (27, 7, 24),
        (28, 9, 22),
        (29, 11, 20),
    ]
    for sy, sx0, sx1 in sand_spans:
        hline(img, sx0, sx1, sy, yl[0])

    # Fill & sculpt the 3D conical sand mound with top-left sunlight & rim shadow
    for sy, sx0, sx1 in sand_spans[:-1]:
        for sx in range(sx0 + 1, sx1):
            if sy == 22:
                # Tucked directly under the low front rim (cast shadow)
                col = yl[2] if 13 <= sx <= 16 else yl[1]
            else:
                # Smooth directional shading across curved sand mound
                norm_x = (sx - 6) / 19.0
                norm_y = (sy - 22) / 7.0
                shade_val = (1.0 - norm_x) * 0.68 + (1.0 - norm_y * 0.45) * 0.32
                if shade_val > 0.74:
                    col = yl[4]
                elif shade_val > 0.54:
                    col = yl[3]
                elif shade_val > 0.36:
                    col = yl[2]
                else:
                    col = yl[1]
            px(img, sx, sy, col)

    # Fine sunlit sand crest sparkles & granular ripple texture
    for gx, gy in [(11, 24), (12, 24), (13, 24), (10, 25), (12, 25), (9, 26), (14, 25)]:
        px(img, gx, gy, yl[5])
    for gx, gy in [(15, 24), (11, 26), (13, 27)]:
        px(img, gx, gy, yl[4])
    for gx, gy in [(18, 25), (20, 26), (16, 27)]:
        px(img, gx, gy, yl[2])
    # Tiny stray sifted sand grains at the base edges
    px(img, 5, 28, yl[3])
    px(img, 5, 29, yl[0])
    px(img, 26, 28, yl[2])
    px(img, 26, 29, yl[0])

    # --- 4. SQUARE RED WOODEN SIEVE FRAME (tilted forward toward viewer) ---
    # Upper half outer bounds x=4..27 (y=2..9), widening 1px to x=3..28 (y=10..21)
    rect(img, 4, 2, 27, 9, rd[0])
    rect(img, 3, 10, 28, 21, rd[0])

    # Back top red wooden rail (y=3..4, x=5..26)
    hline(img, 5, 19, 3, rd[4])
    hline(img, 5, 11, 3, rd[5])
    hline(img, 20, 26, 3, rd[3])
    hline(img, 5, 21, 4, rd[3])
    hline(img, 22, 26, 4, rd[2])
    hline(img, 13, 16, 4, rd[2])  # wood grain

    # Left sloping red wooden side rail (y=3..16)
    for y in range(3, 10):
        px(img, 5, y, rd[5] if y < 7 else rd[4])
        px(img, 6, y, rd[3])
    for y in range(10, 17):
        px(img, 4, y, rd[5] if y < 14 else rd[4])
        px(img, 5, y, rd[4])
        px(img, 6, y, rd[3])

    # Right sloping red wooden side rail (y=3..16)
    for y in range(3, 10):
        px(img, 25, y, rd[3])
        px(img, 26, y, rd[2])
    for y in range(10, 17):
        px(img, 25, y, rd[3])
        px(img, 26, y, rd[3] if y < 14 else rd[2])
        px(img, 27, y, rd[2])

    # Recessed inner wooden frame walls around the mesh opening (x=7..24, y=5..15)
    hline(img, 7, 24, 5, rd[0])
    hline(img, 7, 13, 6, mp[1])   # shaded left-top inner wall
    hline(img, 14, 24, 6, mp[2])  # right-top inner wall
    vline(img, 7, 6, 15, mp[0])   # shaded inner left drop
    vline(img, 24, 6, 15, rd[2])  # sunlit inner right wall

    # --- 5. COARSE DARK MESH ACROSS THE TOP (x=8..23, y=7..15) ---
    # Dark under-mesh cavity & dim glimpse of sand pile beneath lower center
    rect(img, 8, 7, 23, 15, kr[0])
    rect(img, 12, 12, 19, 15, sw[0])
    rect(img, 13, 13, 18, 15, yl[0])
    vline(img, 8, 7, 15, ink[0])  # cast shadow from left wooden inner wall

    # Coarse woven dark wire grid (3px pitch -> clear 2x2 holes)
    h_wires = [8, 11, 14]
    v_wires = [9, 12, 15, 18, 21]
    for wy in h_wires:
        for x in range(8, 24):
            col = kr[1] if x <= 9 else (kr[3] if x <= 18 else kr[2])
            px(img, x, wy, col)
    for wx in v_wires:
        for y in range(7, 16):
            col = kr[1] if y == 7 else (st[2] if wx <= 18 else kr[2])
            px(img, wx, y, col)
    # Wire over-under crossing highlights
    for wy in h_wires:
        for wx in v_wires:
            if wx <= 15 and wy <= 11:
                px(img, wx, wy, st[3])
            else:
                px(img, wx, wy, kr[4] if wx <= 18 else kr[3])

    # Small cluster of unsifted coarse sand grains resting atop the dark mesh
    px(img, 13, 11, yl[4])
    px(img, 14, 11, yl[3])
    px(img, 13, 12, yl[2])

    # --- 6. LOW FRONT RED WOODEN RIM (y=16..21, x=3..28) ---
    # Inner front lip & top plane of front rim (y=16..17)
    hline(img, 7, 24, 16, rd[1])
    hline(img, 4, 17, 17, rd[4])
    hline(img, 5, 11, 17, rd[5])
    hline(img, 18, 26, 17, rd[3])
    px(img, 27, 17, rd[2])
    # Corner mitre joint lines
    px(img, 4, 17, rd[2])
    px(img, 5, 16, rd[2])
    px(img, 27, 17, rd[1])
    px(img, 26, 16, rd[1])

    # Vertical front face of low front rim (y=18..20)
    hline(img, 4, 16, 18, rd[3])
    hline(img, 17, 27, 18, rd[2])
    hline(img, 4, 15, 19, rd[2])
    hline(img, 7, 12, 19, rd[3])   # wood grain highlight
    hline(img, 16, 27, 19, mp[2])
    hline(img, 4, 13, 20, mp[2])
    hline(img, 14, 27, 20, mp[1])
    hline(img, 3, 28, 21, rd[0])   # crisp bottom outline of low front rim

    # Iron corner joinery pins on front face
    px(img, 5, 18, st[3])
    px(img, 5, 19, kr[1])
    px(img, 26, 18, st[2])
    px(img, 26, 19, kr[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-salt-slab", (48, 16), draw_salt_slab()),
        ("fa-desert-carpet-rolls", (32, 32), draw_carpet_rolls()),
        ("fa-desert-sand-sieve", (32, 32), draw_sand_sieve()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()