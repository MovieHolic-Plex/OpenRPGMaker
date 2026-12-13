import sys
import os
import math
import random
import pathlib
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def c(ramp, idx):
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def draw_starfruit_tray():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow (shifted slightly right for top-left light)
    hline(px, w, h, 4, 28, 15, c("ink", 1))
    hline(px, w, h, 6, 26, 15, c("ink", 0))
    hline(px, w, h, 28, 29, 14, c("ink", 1))

    # 2. Shallow green basket back rim & interior top plane (3/4 view, y=5..10)
    g0, g1, g2, g3, g4, g5 = [c("green", i) for i in range(6)]
    f1 = c("foliage", 1)

    hline(px, w, h, 6, 25, 5, g0)

    hline(px, w, h, 4, 5, 6, g0)
    hline(px, w, h, 6, 15, 6, g4)
    hline(px, w, h, 16, 25, 6, g3)
    hline(px, w, h, 26, 27, 6, g0)
    for x in range(7, 25, 3):
        put(px, w, h, x, 6, g3 if x < 16 else g2)

    hline(px, w, h, 2, 3, 7, g0)
    hline(px, w, h, 4, 5, 7, g4)
    hline(px, w, h, 6, 25, 7, g1)
    hline(px, w, h, 26, 27, 7, g3)
    hline(px, w, h, 28, 29, 7, g0)

    for y in (8, 9, 10):
        put(px, w, h, 1, y, g0)
        put(px, w, h, 30, y, g0)
        # Left turning rim (lit from top-left)
        put(px, w, h, 2, y, g5 if y == 8 else g4)
        put(px, w, h, 3, y, g4 if y < 10 else g5)
        # Right turning rim (shaded)
        put(px, w, h, 28, y, g3 if y == 8 else g2)
        put(px, w, h, 29, y, g2)
        # Interior basket weave bed
        for x in range(4, 28):
            put(px, w, h, x, y, g1 if (x + y) % 2 == 0 else f1)
    put(px, w, h, 4, 10, g4)
    put(px, w, h, 27, 10, g3)

    # 3. Two golden starfruit halves standing cut-side forward (5 blunt points each)
    y0, y1, y2, y3, y4, y5 = [c("yellow", i) for i in range(6)]
    o1, o2, o3, o4 = c("orange", 1), c("orange", 2), c("orange", 3), c("orange", 4)
    seed_dark = c("wood", 1)

    star_template = [
        ".....000.....",
        "....054r0....",
        "....054r0....",
        ".00.04430.00.",
        "054054c3r04r0",
        "05444cSc33320",
        ".0044cc33200.",
        "..054c3c320..",
        ".05440003320.",
        ".04420.03210.",
        "..000...000..",
    ]

    def stamp_starfruit(ox, oy, is_right):
        # 3D back-underside fruit body nestled into the basket bed
        put(px, w, h, ox + 6, oy + 9, o1)
        put(px, w, h, ox + 6, oy + 10, y0)
        # 3D amber side/back ribs receding into basket
        put(px, w, h, ox + 8, oy + 2, o2)
        put(px, w, h, ox + 9, oy + 2, y0)
        put(px, w, h, ox + 12, oy + 5, o2)

        cmap = {
            "0": y0,
            "1": y1,
            "2": o2 if is_right else y2,
            "3": y3,
            "4": y4,
            "5": y4 if is_right else y5,
            "r": o3,
            "c": o4,
            "S": seed_dark,
        }

        for dy, row in enumerate(star_template):
            for dx, ch in enumerate(row):
                if ch != ".":
                    col = cmap[ch]
                    # Top-left bright speculars even on right half's top & left-upper edge
                    if is_right and ch == "5" and dy <= 2:
                        col = y5
                    # Slight contact shading where left half overlaps/meets right half
                    if is_right and dx <= 1 and dy in (4, 5) and ch != "0":
                        col = y3
                    put(px, w, h, ox + dx, oy + dy, col)

        # Extra juicy center detail & second tiny seed pip for variety
        if not is_right:
            put(px, w, h, ox + 5, oy + 6, seed_dark)
            put(px, w, h, ox + 6, oy + 4, o3)
        else:
            put(px, w, h, ox + 7, oy + 6, seed_dark)
            put(px, w, h, ox + 6, oy + 4, o3)

    stamp_starfruit(3, 0, is_right=False)
    stamp_starfruit(16, 0, is_right=True)

    # 4. Shallow green basket front rim & woven front face (y=11..14)
    # y=11: continuous rolled braided rim right below the 5 projecting blunt points
    put(px, w, h, 2, 11, g0)
    put(px, w, h, 29, 11, g0)
    for x in range(3, 29):
        if x < 12:
            col = g5 if x % 3 == 0 else g4
        elif x < 21:
            col = g4 if x % 3 == 0 else g3
        else:
            col = g3 if x % 3 == 0 else g2
        # Subtle contact shadow directly beneath the four lower starfruit points
        if x in (6, 12, 19, 25):
            col = g3 if x < 15 else g2
        put(px, w, h, x, 11, col)

    # y=12: woven front wall upper row
    put(px, w, h, 2, 12, g0)
    put(px, w, h, 29, 12, g0)
    for x in range(3, 29):
        phase = x % 4
        if x < 13:
            col = g1 if phase == 0 else (g4 if phase in (1, 2) else g3)
        elif x < 22:
            col = g1 if phase == 0 else (g3 if phase in (1, 2) else g2)
        else:
            col = g0 if phase == 0 else (g2 if phase in (1, 2) else g1)
        put(px, w, h, x, 12, col)

    # y=13: woven front wall lower row (staggered checker weave)
    put(px, w, h, 3, 13, g0)
    put(px, w, h, 28, 13, g0)
    for x in range(4, 28):
        phase = (x + 2) % 4
        if x < 13:
            col = g1 if phase == 0 else (g3 if phase in (1, 2) else g2)
        elif x < 22:
            col = g1 if phase == 0 else (g2 if phase in (1, 2) else g1)
        else:
            col = g0 if phase == 0 else g1
        put(px, w, h, x, 13, col)

    # y=14: basket bottom outline
    draw.rectangle([4, 14, 27, 14], fill=g0)

    return img


def draw_giant_ravioli_board():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow
    hline(px, w, h, 3, 29, 15, c("ink", 1))
    hline(px, w, h, 5, 27, 15, c("ink", 0))
    hline(px, w, h, 29, 30, 14, c("ink", 1))
    put(px, w, h, 31, 10, c("ink", 1))

    # 2. Dark wooden serving board in 3/4 view (top plane y=3..11, front edge y=12..14)
    dw = [c("darkwood", i) for i in range(6)]

    hline(px, w, h, 4, 27, 3, dw[0])

    put(px, w, h, 3, 4, dw[0])
    hline(px, w, h, 4, 13, 4, dw[5])
    hline(px, w, h, 14, 23, 4, dw[4])
    hline(px, w, h, 24, 27, 4, dw[3])
    put(px, w, h, 28, 4, dw[0])

    put(px, w, h, 2, 5, dw[0])
    for x in range(3, 29):
        put(px, w, h, x, 5, dw[4] if x < 14 else dw[3])
    put(px, w, h, 29, 5, dw[0])

    # Rows 6..9 include small side lug grips at x=1..2 and x=29..30
    for y in range(6, 10):
        put(px, w, h, 1, y, dw[0])
        put(px, w, h, 30, y, dw[0])
        put(px, w, h, 2, y, dw[5] if y == 6 else (dw[2] if y == 9 else dw[4]))
        put(px, w, h, 29, y, dw[1] if y == 9 else dw[2])
        for x in range(3, 29):
            base = 4 if x < 11 else (3 if x < 22 else 2)
            if (x * 3 + y * 5) % 11 == 0:
                base = max(1, base - 1)
            elif (x + y * 3) % 9 == 0 and x < 18:
                base = min(5, base + 1)
            put(px, w, h, x, y, dw[base])

    for y in (10, 11):
        put(px, w, h, 2, y, dw[0])
        put(px, w, h, 29, y, dw[0])
        for x in range(3, 29):
            base = 3 if x < 16 else 2
            if (x + y * 2) % 7 == 0:
                base = max(1, base - 1)
            put(px, w, h, x, y, dw[base])

    # Front thickness bevel & vertical slab of dark board (y=12..14)
    put(px, w, h, 2, 12, dw[0])
    put(px, w, h, 29, 12, dw[0])
    for x in range(3, 29):
        col = dw[4] if x < 12 else (dw[3] if x < 22 else dw[2])
        put(px, w, h, x, 12, col)

    put(px, w, h, 3, 13, dw[0])
    put(px, w, h, 28, 13, dw[0])
    for x in range(4, 28):
        col = dw[2] if x < 14 else dw[1]
        if x % 6 == 0 and x < 16:
            col = dw[3]
        put(px, w, h, x, 13, col)

    draw.rectangle([4, 14, 27, 14], fill=dw[0])

    # Cast shadow of giant raviolo onto dark board (bottom-right)
    for sx, sy in [
        (27, 7), (27, 8), (26, 8), (25, 10), (24, 11),
        (21, 12), (22, 12), (23, 12), (15, 13), (16, 13), (17, 13), (18, 13)
    ]:
        put(px, w, h, sx, sy, dw[0] if sy == 13 else dw[1])

    # 3. Platter-sized round raviolo (x=4..27, y=0..12) with 8 blunt scallops & domed golden center
    # Exact watertight 24x13 8-scallop mask ('#' = outline, '+' = wide pinched rim, 'D' = dome/moat)
    raviolo_grid = [
        "..........####..........",  # y=0:  Scallop 1 (N) cap
        "....###..#++++#..###....",  # y=1:  Scallop 8 (NW), Scallop 1 (N), Scallop 2 (NE)
        "...#+++##++DD++##+++#...",  # y=2:  notches at dx=7,8 & 15,16
        "..#+++++cDDDDDDc+++++#..",  # y=3:  NW & NE widen, crimp ticks 'c'
        "...#c++DDDDDDDDDD++c#...",  # y=4:  side notches dip inward!
        ".##+++DDDDDDDDDDDD+++##.",  # y=5:  Scallop 7 (W) & Scallop 3 (E) flare out
        "#+++++DDDDDDDDDDDD+++++#",  # y=6:  Scallop 7 (W) & Scallop 3 (E) blunt peaks
        ".##+++DDDDDDDDDDDD+++##.",  # y=7:  W & E lower shoulders
        "...#c++DDDDDDDDDD++c#...",  # y=8:  lower side notches dip inward!
        "..#++++++DDDDDD++++++#..",  # y=9:  Scallop 6 (SW) & Scallop 4 (SE) flare out
        "...#+++##++++++##+++#...",  # y=10: front notches & wide front pinched rim
        "....###..#++++#..###....",  # y=11: Scallop 6 (SW), Scallop 5 (S), Scallop 4 (SE)
        "..........####..........",  # y=12: Scallop 5 (S) cap
    ]

    y0, y1, y2, y3, y4, y5 = [c("yellow", i) for i in range(6)]
    cr2, cr3, cr4, cr5, cr6 = [c("cream", i) for i in range(2, 7)]
    o2, o3, o4 = c("orange", 2), c("orange", 3), c("orange", 4)

    ox, oy = 4, 0
    for dy, row in enumerate(raviolo_grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            gx, gy = ox + dx, oy + dy
            if ch == "#":
                put(px, w, h, gx, gy, y0)
            elif ch == "c":
                # Radial pinch/crimp dimple between adjacent scallops
                put(px, w, h, gx, gy, cr2 if (dx + dy < 15) else y2)
            elif ch == "+":
                # Wide pinched pasta rim (lit from top-left, creamy-golden dough)
                dist_tl = (dx - 3) * 0.7 + (dy - 1) * 1.1
                if dist_tl < 5.5:
                    col = cr6 if (dy <= 2 or dx <= 2) else cr5
                elif dist_tl < 11.0:
                    col = y4 if (dx + dy) % 3 == 0 else cr5
                elif dist_tl < 16.5:
                    col = cr4 if (dx + dy) % 2 == 0 else y3
                else:
                    col = cr3 if dx < 19 else y2
                put(px, w, h, gx, gy, col)
            elif ch == "D":
                # Pressed moat ring around the plump domed golden center
                # Dome center in local coords: cx=11.5, cy=5.2, rx=5.3, ry=3.0
                nx = (dx - 11.5) / 5.3
                ny = (dy - 5.2) / 3.0
                r2 = nx * nx + ny * ny
                if r2 >= 0.86:
                    # Pressed pasta moat crease at base of dome
                    if nx + ny < -0.2:
                        col = cr3
                    elif nx + ny < 0.45:
                        col = y2
                    else:
                        col = y1
                else:
                    # Plump domed golden egg-yolk pasta center (lit from top-left)
                    lx = (dx - 9.5) / 4.8
                    ly = (dy - 3.8) / 2.6
                    ld = math.sqrt(lx * lx + ly * ly)
                    if ld < 0.48:
                        col = y5
                    elif ld < 0.88:
                        col = y4
                    elif ld < 1.22:
                        col = o4 if (dx + dy) % 2 == 0 else y3
                    elif ld < 1.55:
                        col = o3 if dy >= 6 else y3
                    else:
                        col = o2 if (dx >= 15 and dy >= 7) else y2
                put(px, w, h, gx, gy, col)

    # Fine hand-tuned radial pinch accents & dome gleam for crisp 1x read
    for px_crimp, py_crimp, col in [
        (12, 3, cr3), (19, 3, y2),       # top-left & top-right pinch creases
        (9, 5, cr3), (22, 5, y2),        # upper-side pinch creases
        (9, 8, y2), (22, 8, y1),         # lower-side pinch creases
        (12, 9, y2), (19, 9, y1),        # front-left & front-right pinch creases
        (13, 3, y5), (14, 3, y5), (13, 4, y5),  # crisp top-left dome specular
        (15, 5, o4), (16, 5, o4), (15, 6, o4), (16, 6, o3),  # warm golden yolk glow
    ]:
        put(px, w, h, px_crimp, py_crimp, col)

    return img


def draw_rhubarb_parasol_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque ground contact shadow under round basket (y=28..30)
    for y in range(28, 31):
        for x in range(6, 28):
            nx = (x - 16.6) / 10.4
            ny = (y - 29.2) / 1.7
            d2 = nx * nx + ny * ny
            if d2 <= 0.62:
                put(px, w, h, x, y, c("ink", 0))
            elif d2 <= 1.0:
                put(px, w, h, x, y, c("ink", 1))

    # 2. Round wicker basket geometry with dipped front rim (x=4..27, y=14..29)
    rim_top = {
        4: 15, 5: 15, 6: 15, 7: 16, 8: 17, 9: 18, 10: 18, 11: 19,
        12: 19, 13: 20, 14: 20, 15: 20, 16: 20, 17: 20, 18: 20, 19: 19,
        20: 19, 21: 18, 22: 18, 23: 17, 24: 16, 25: 15, 26: 15, 27: 15,
    }
    bot_y = {
        4: 18, 5: 24, 6: 26, 7: 27, 8: 28, 9: 28, 10: 29, 11: 29,
        12: 29, 13: 29, 14: 29, 15: 29, 16: 29, 17: 29, 18: 29, 19: 29,
        20: 29, 21: 29, 22: 28, 23: 28, 24: 27, 25: 26, 26: 24, 27: 18,
    }

    w0, w1, w2 = c("wood", 0), c("wood", 1), c("wood", 2)
    cd = [c("cedar", i) for i in range(7)]

    # Dark interior backing of basket behind cherry heap (y=12..rim_top[x])
    for x in range(5, 27):
        for y in range(12, rim_top[x] + 1):
            put(px, w, h, x, y, w0 if (x + y) % 2 == 0 else w1)

    # Build wicker body mask below dipped rim so outer edges get exact wood[0] outline
    body_mask = set()
    for x in range(4, 28):
        for y in range(rim_top[x], bot_y[x] + 1):
            # Taper round bowl profile smoothly
            if (x in (4, 27) and y > 18) or (x in (5, 26) and y > 24) or (x in (6, 25) and y > 26):
                continue
            body_mask.add((x, y))

    for (x, y) in body_mask:
        # Check outer silhouette edge (left, right, bottom)
        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge and y > rim_top[x]:
            put(px, w, h, x, y, w0)
            continue

        # Cylindrical 3/4 horizontal shading (light from top-left)
        nx = (x - 4) / 23.0
        if nx < 0.12:
            base = 3
        elif nx < 0.36:
            base = 5
        elif nx < 0.60:
            base = 4
        elif nx < 0.80:
            base = 3
        else:
            base = 2

        # Curved horizontal wicker bands following round cylinder contour
        t = max(0.0, min(1.0, (x - 5) / 21.0))
        cy = y - int(round(2.0 * math.sin(math.pi * t)))
        row_band = cy % 2
        stagger = (x + (cy // 2) * 2) % 4

        shade = base
        if row_band == 0:
            if stagger == 0:
                shade = max(1, base - 2)  # vertical wicker stake crevice
            elif stagger == 1:
                shade = min(6, base + 1)  # reed brick highlight crest
        else:
            if stagger == 2:
                shade = max(1, base - 1)
            else:
                shade = max(1, base - 1) if nx > 0.65 else base

        # Lower curvature shadow near base of round basket
        if y >= bot_y[x] - 2:
            shade = max(1, shade - 1)

        put(px, w, h, x, y, cd[shade])

    # 3. Heap of paired red cherries piled high above the dipped front rim (y=10..19)
    m0, m1, m2, m3, m4 = [c("maple", i) for i in range(5)]
    r0, r1, r2, r3, r4 = [c("red", i) for i in range(5)]
    spec = c("pink", 5)

    def draw_cherry_5x5(cx, cy, dark_tier=False):
        # Watertight 5x5 round cherry orb
        rows = [
            ".000.",
            "04530",
            "03320",
            "02110",
            ".000.",
        ]
        cmap = (
            {"0": m0, "1": m1, "2": m2, "3": m3, "4": m4, "5": r4}
            if dark_tier
            else {"0": m0, "1": r1, "2": r2, "3": r3, "4": r4, "5": spec}
        )
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(px, w, h, cx + dx - 2, cy + dy - 2, cmap[ch])

    def draw_cherry_5x4(cx, cy, dark_tier=False):
        # Watertight 5x4 plump foreshortened cherry
        rows = [
            ".000.",
            "04530",
            "02210",
            ".000.",
        ]
        cmap = (
            {"0": m0, "1": m1, "2": m2, "3": m3, "4": r3, "5": r4}
            if dark_tier
            else {"0": r0, "1": r1, "2": r2, "3": r3, "4": r4, "5": spec}
        )
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(px, w, h, cx + dx - 2, cy + dy - 2, cmap[ch])

    # Back shaded tier tucked under the rhubarb leaf canopy
    for bx, by in [(9, 12), (13, 11), (17, 11), (21, 12), (11, 13), (19, 13)]:
        draw_cherry_5x4(bx, by, dark_tier=True)

    # Mid tier cherries widening the heap
    draw_cherry_5x4(7, 14, dark_tier=False)
    draw_cherry_5x4(24, 14, dark_tier=False)
    draw_cherry_5x5(15, 13, dark_tier=True)

    # Front hero pairs clearly visible above the dipped front rim
    # Pair 1 (Left-front)
    draw_cherry_5x5(9, 16, dark_tier=False)
    draw_cherry_5x5(12, 17, dark_tier=False)
    # Pair 2 (Right-front)
    draw_cherry_5x5(23, 16, dark_tier=False)
    draw_cherry_5x5(20, 17, dark_tier=False)
    # Pair 3 (Center-front nestled right above the y=20 rim dip)
    draw_cherry_5x4(14, 18, dark_tier=False)
    draw_cherry_5x4(17, 18, dark_tier=False)
    # Pair 4 (Center-crown hero pair)
    draw_cherry_5x5(14, 15, dark_tier=False)
    draw_cherry_5x5(18, 15, dark_tier=False)

    # Crisp green V-paired cherry stems joining the cherry pairs
    fg0, fg3, fg4, fg5, fg6 = (
        c("foliage", 0), c("foliage", 3), c("foliage", 4), c("foliage", 5), c("foliage", 6)
    )
    # Pair 1 V-stem: (9,16) & (12,17) -> knot (10,12)
    for sx, sy, col in [
        (9, 14, fg4), (9, 13, fg5), (12, 15, fg3), (11, 14, fg4), (11, 13, fg5), (10, 12, fg6)
    ]:
        put(px, w, h, sx, sy, col)
    # Pair 4 Crown V-stem: (14,15) & (18,15) -> knot (16,11)
    for sx, sy, col in [
        (14, 13, fg4), (15, 12, fg5), (18, 13, fg4), (17, 12, fg5), (16, 11, fg6)
    ]:
        put(px, w, h, sx, sy, col)
    # Pair 2 V-stem: (20,17) & (23,16) -> knot (22,12)
    for sx, sy, col in [
        (20, 15, fg3), (21, 14, fg4), (21, 13, fg4), (23, 14, fg3), (23, 13, fg4), (22, 12, fg5)
    ]:
        put(px, w, h, sx, sy, col)
    # Pair 3 Front-dip short V-stem: (14,18) & (17,18) -> knot (16,16)
    for sx, sy, col in [(14, 17, fg4), (15, 16, fg5), (17, 17, fg3), (16, 16, fg5)]:
        put(px, w, h, sx, sy, col)

    # 4. Redraw dipped front braided wicker rim OVER bottom edge of front cherries
    for x in range(4, 28):
        rt = rim_top[x]
        # Dark wicker outline separating rim from cherries
        put(px, w, h, x, rt, w0 if x in (4, 27) else cd[0])
        # 2px rolled braided rim + 1px under-rim shadow
        nx = (x - 4) / 23.0
        for dy in (1, 2):
            ry = rt + dy
            if (x, ry) not in body_mask:
                continue
            if x in (4, 27):
                put(px, w, h, x, ry, w0)
                continue
            twist = (x + rt + dy) % 3
            if nx < 0.42:
                col = cd[6] if (dy == 1 and twist != 0) else (cd[5] if twist != 0 else cd[4])
            elif nx < 0.68:
                col = cd[5] if (dy == 1 and twist == 1) else (cd[4] if twist != 0 else cd[3])
            else:
                col = cd[3] if (dy == 1 and twist != 0) else (cd[2] if twist != 0 else cd[1])
            # Under-leaf shadow on left & right rim shoulders
            if x <= 6 or x >= 25:
                col = cd[2] if x <= 6 else cd[1]
            put(px, w, h, x, ry, col)
        # Under-rim shadow groove
        if (x, rt + 3) in body_mask and x not in (4, 5, 26, 27):
            put(px, w, h, x, rt + 3, cd[2] if nx < 0.5 else w1)

    # 5. Single broad rhubarb leaf folding back over the basket (x=2..29, y=1..15)
    # Outer wavy cordate parasol canopy bounds (broad deep-green upper blade wings)
    canopy_span = {
        2: (11, 13),
        3: (8, 14),
        4: (6, 15),
        5: (5, 15),
        6: (4, 14),
        7: (3, 13),
        8: (3, 12),
        9: (2, 12),
        10: (2, 11),
        11: (2, 11),
        12: (3, 10),
        13: (3, 10),
        14: (2, 10),
        15: (1, 10),
        16: (1, 10),
        17: (1, 10),
        18: (2, 10),
        19: (3, 10),
        20: (2, 11),
        21: (2, 11),
        22: (2, 11),
        23: (3, 12),
        24: (4, 12),
        25: (5, 13),
        26: (5, 14),
        27: (6, 15),
        28: (8, 14),
        29: (10, 13),
    }

    # Folded-back front flap bounds (lighter sage underside + rosy rhubarb midrib)
    flap_span = {
        6: (12, 13),
        7: (10, 12),
        8: (9, 11),
        9: (7, 11),
        10: (7, 10),
        11: (5, 10),
        12: (4, 9),
        13: (4, 9),
        14: (2, 9),
        15: (1, 9),
        16: (1, 9),
        17: (1, 9),
        18: (2, 9),
        19: (4, 9),
        20: (4, 10),
        21: (6, 10),
        22: (7, 10),
        23: (8, 11),
        24: (10, 11),
        25: (11, 12),
    }

    canopy_mask = set()
    for x, (y_top, y_bot) in canopy_span.items():
        for y in range(y_top, y_bot + 1):
            canopy_mask.add((x, y))

    flap_mask = set()
    for x, (y_top, y_bot) in flap_span.items():
        for y in range(y_top, y_bot + 1):
            flap_mask.add((x, y))

    fol = [c("foliage", i) for i in range(7)]
    mid = [c("midori", i) for i in range(8)]
    pk = [c("pink", i) for i in range(6)]

    # Soft parasol shadow cast onto the top row of cherries directly below canopy arch
    for x in range(7, 25):
        arch_y = canopy_span[x][1]
        if 0 <= arch_y + 1 < h and px[x, arch_y + 1][3] == 255:
            if px[x, arch_y + 1] not in (fg5, fg6):
                put(px, w, h, x, arch_y + 1, m0 if x % 2 == 0 else m1)

    # Render broad upper-surface rhubarb leaf wings
    for (x, y) in canopy_mask:
        is_outer = (
            (x - 1, y) not in canopy_mask
            or (x + 1, y) not in canopy_mask
            or (x, y - 1) not in canopy_mask
            or (x, y + 1) not in canopy_mask
        )
        if is_outer:
            put(px, w, h, x, y, fol[0])
            continue

        # Rich ruffled top-left-lit green upper leaf blade
        wave = math.sin(x * 0.65 + y * 0.45)
        if x < 12:
            shade = 4 if y < 8 else 3
            if wave > 0.45 and y < 9:
                shade = 5
            elif wave < -0.5 or y >= 12:
                shade = max(1, shade - 1)
        elif x < 20:
            shade = 3
        else:
            shade = 3 if y < 6 else 2
            if wave < -0.35 or y >= 11 or x >= 26:
                shade = 1
        put(px, w, h, x, y, fol[shade])

    # Signature dark crimson-berry rhubarb veins on the broad side wings
    for vx, vy, vcol in [
        (9, 6, m2), (8, 7, m2), (7, 8, pk[1]), (6, 9, pk[1]), (5, 10, m2),
        (10, 4, pk[1]), (9, 4, m2),
        (22, 6, m1), (23, 7, m2), (24, 8, m2), (25, 9, m1), (26, 10, m1),
        (21, 4, m2), (22, 4, m1),
    ]:
        if (vx, vy) in canopy_mask:
            put(px, w, h, vx, vy, vcol)

    # Cast shadow of folded-back flap onto the dark green canopy wings
    for (x, y) in flap_mask:
        for sx, sy in [(x - 1, y + 1), (x + 1, y), (x + 2, y + 1)]:
            if (sx, sy) in canopy_mask and (sx, sy) not in flap_mask:
                # Keep outer canopy outline intact
                if (
                    (sx - 1, sy) in canopy_mask
                    and (sx + 1, sy) in canopy_mask
                    and (sx, sy - 1) in canopy_mask
                    and (sx, sy + 1) in canopy_mask
                ):
                    put(px, w, h, sx, sy, fol[1] if sx < 16 else fol[0])

    # Render folded-back front flap (paler sage-celadon rhubarb leaf underside)
    for (x, y) in flap_mask:
        y_top, y_bot = flap_span[x]
        # Top/outer silhouette against sky gets dark outline
        is_sky_edge = (
            (x - 1, y) not in canopy_mask
            or (x + 1, y) not in canopy_mask
            or (x, y - 1) not in canopy_mask
        )
        if is_sky_edge:
            put(px, w, h, x, y, fol[0])
            continue

        # Upper folded margin lying against dark green canopy wing
        is_flap_side_edge = (
            (x - 1, y) not in flap_mask
            or (x + 1, y) not in flap_mask
            or (x, y - 1) not in flap_mask
        )
        if is_flap_side_edge and y < y_bot:
            put(px, w, h, x, y, mid[2] if x < 16 else mid[1])
            continue

        # Bottom rolled fold brim (arching right over the cherry heap!)
        if y == y_bot:
            if x < 15:
                col = mid[7] if x >= 9 else mid[6]
            elif x < 21:
                col = mid[6] if x < 18 else mid[5]
            else:
                col = mid[4]
            put(px, w, h, x, y, col)
            continue

        # Pale sage underside blade shading (lit from top-left)
        if x < 16:
            shade = 6 if (y >= y_bot - 2 or (x + y) % 3 != 0) else 5
        else:
            shade = 5 if x < 19 else (4 if x < 22 else 3)
            if (x + y) % 4 == 0:
                shade = max(3, shade - 1)
        put(px, w, h, x, y, mid[shade])

    # Prominent rosy-crimson rhubarb midrib & branching veins on the folded-back underside
    # Thick raised central rib at the fold arch tapering up toward the folded apex
    for ry, c_left, c_right in [
        (9, pk[4], pk[2]),
        (8, pk[4], r2),
        (7, pk[3], pk[2]),
        (6, pk[3], pk[2]),
    ]:
        put(px, w, h, 15, ry, c_left)
        put(px, w, h, 16, ry, c_right)
    for ry, col in [(5, pk[3]), (4, pk[3]), (3, pk[2]), (2, mid[4])]:
        put(px, w, h, 16, ry, col)

    # Branching palmate rhubarb veins across the folded underside flap
    for vx, vy, vcol in [
        (14, 7, pk[3]), (13, 8, pk[3]), (12, 8, pk[2]), (11, 9, pk[2]),
        (14, 5, pk[3]), (13, 6, pk[2]),
        (17, 7, pk[2]), (18, 8, pk[2]), (19, 8, pk[1]), (20, 9, mid[3]),
        (17, 5, pk[2]), (18, 6, pk[1]),
    ]:
        if (vx, vy) in flap_mask:
            put(px, w, h, vx, vy, vcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-starfruit-tray", (32, 16), draw_starfruit_tray()),
        ("fa-market-giant-ravioli-board", (32, 16), draw_giant_ravioli_board()),
        ("fa-market-rhubarb-parasol-basket", (32, 32), draw_rhubarb_parasol_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()