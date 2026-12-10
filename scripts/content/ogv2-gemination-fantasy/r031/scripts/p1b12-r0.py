import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in P.values()
    for rgba in cols
}


def new_layer(w=32, h=32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def pts(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=color)


def oval(img, x0, y0, x1, y1, color):
    ImageDraw.Draw(img).ellipse([x0, y0, x1, y1], fill=color)


def poly(img, vertices, color):
    ImageDraw.Draw(img).polygon(vertices, fill=color)


def outline_4(img, outline_color):
    w, h = img.size
    src = img.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                        to_set.append((x, y))
                        break
    for x, y in to_set:
        src[x, y] = outline_color


def composite(dst, src):
    w, h = dst.size
    d = dst.load()
    s = src.load()
    for y in range(h):
        for x in range(w):
            if s[x, y][3] == 255:
                d[x, y] = s[x, y]


def draw_catkin_cluster(cx, top_y, len_l, len_m, len_r):
    layer = new_layer()
    yel = P["yellow"]

    # Left pendulous catkin strand (lit side)
    for dy in range(len_l):
        y = top_y + dy
        if dy == 0:
            px(layer, cx - 1, y, yel[5])
        else:
            c_left = yel[5] if dy % 2 == 1 else yel[4]
            c_inner = yel[4] if dy % 2 == 1 else yel[2]
            px(layer, cx - 2, y, c_left)
            px(layer, cx - 1, y, c_inner)

    # Right pendulous catkin strand (shaded side)
    for dy in range(len_r):
        y = top_y + dy
        if dy == 0:
            px(layer, cx + 1, y, yel[3])
        else:
            c_inner = yel[3] if dy % 2 == 0 else yel[2]
            c_right = yel[2] if dy % 2 == 0 else yel[1]
            px(layer, cx + 1, y, c_inner)
            px(layer, cx + 2, y, c_right)

    # Center-front main thick catkin strand overlapping slightly in front
    for dy in range(len_m):
        y = top_y + dy
        if dy == 0:
            px(layer, cx - 1, y, yel[5])
            px(layer, cx, y, yel[4])
        elif dy == 1:
            px(layer, cx - 1, y, yel[5])
            px(layer, cx, y, yel[4])
            px(layer, cx + 1, y, yel[3])
        elif dy == len_m - 1:
            px(layer, cx, y, yel[2])
        else:
            if dy % 2 == 0:
                px(layer, cx - 1, y, yel[4])
                px(layer, cx, y, yel[5])
                px(layer, cx + 1, y, yel[2])
            else:
                px(layer, cx - 1, y, yel[2])
                px(layer, cx, y, yel[3])
                px(layer, cx + 1, y, yel[1])

    # Subtle vertical separation crevices so the 3 bundled tails read clearly
    for dy in range(2, min(len_l, len_m) - 1, 2):
        px(layer, cx - 1, top_y + dy, yel[2])
    for dy in range(2, min(len_r, len_m) - 1, 2):
        px(layer, cx + 1, top_y + dy, yel[1])

    outline_4(layer, yel[0])

    # Small dark brown-gold attachment cup under the branch
    px(layer, cx, top_y - 1, P["wood"][1])
    px(layer, cx - 1, top_y, P["yellow"][1])
    return layer


def make_bent_hazel_catkins():
    canvas = new_layer()

    # 1. Soft opaque ground contact shadow stretching under root & overarching branches
    oval(canvas, 2, 26, 13, 30, P["soil"][0])
    oval(canvas, 9, 27, 29, 30, P["asphalt"][1])
    oval(canvas, 4, 27, 11, 29, P["ink"][0])
    rect(canvas, 10, 28, 14, 29, P["ink"][0])
    rect(canvas, 17, 28, 21, 29, P["ink"][0])
    rect(canvas, 24, 28, 28, 29, P["ink"][0])

    # 2. Low mossy root mound in 3/4 view
    moss_layer = new_layer()
    oval(moss_layer, 3, 24, 11, 27, P["moss"][2])
    oval(moss_layer, 4, 23, 9, 25, P["moss"][3])
    pts(moss_layer, [(5, 23), (6, 23), (4, 24), (5, 24)], P["moss"][4])
    px(moss_layer, 6, 24, P["moss"][5])
    pts(moss_layer, [(8, 26), (9, 26), (10, 26), (7, 27), (8, 27), (9, 27)], P["moss"][1])
    outline_4(moss_layer, P["moss"][0])
    composite(canvas, moss_layer)

    # 3. Bare brown forked hazel trunk bending outward in 3/4 perspective
    wood_layer = new_layer()
    wd = P["wood"]

    # Root flare & leaning lower trunk
    poly(wood_layer, [(5, 25), (9, 25), (10, 19), (11, 13), (8, 12), (6, 18)], wd[3])
    # Left small bark spur
    pts(wood_layer, [(5, 18), (4, 17), (4, 18), (3, 16), (3, 17)], wd[3])

    # Upper/back overarching fork sweeping outward right
    poly(wood_layer, [(8, 12), (13, 8), (19, 5), (25, 6), (28, 8), (28, 9), (24, 8), (19, 7), (13, 10), (10, 13)], wd[3])
    rect(wood_layer, 14, 7, 23, 8, wd[3])
    rect(wood_layer, 18, 5, 24, 7, wd[3])
    rect(wood_layer, 23, 6, 27, 8, wd[3])
    pts(wood_layer, [(27, 8), (28, 8), (28, 9)], wd[3])
    # Secondary upper-back twig
    pts(wood_layer, [(15, 6), (16, 5), (16, 6), (17, 4), (17, 5), (18, 3), (18, 4)], wd[3])

    # Lower/front fork bending forward-right in 3/4 view
    poly(wood_layer, [(9, 13), (13, 13), (17, 14), (17, 15), (12, 15), (9, 15)], wd[3])

    # Shade wood automatically for 3/4 top-plane & front/underside volume
    w_px = wood_layer.load()
    top_lit = []
    top_hi = []
    mid_lit = []
    bot_dark = []
    for y in range(32):
        for x in range(32):
            if w_px[x, y][3] == 255:
                up_empty = (y == 0 or w_px[x, y - 1][3] == 0)
                left_empty = (x == 0 or w_px[x - 1, y][3] == 0)
                down_empty = (y == 31 or w_px[x, y + 1][3] == 0)
                right_empty = (x == 31 or w_px[x + 1, y][3] == 0)
                if up_empty and left_empty:
                    top_hi.append((x, y))
                elif up_empty:
                    top_lit.append((x, y))
                elif left_empty and not down_empty:
                    mid_lit.append((x, y))
                elif down_empty or right_empty:
                    bot_dark.append((x, y))

    pts(wood_layer, bot_dark, wd[1])
    pts(wood_layer, mid_lit, wd[4])
    pts(wood_layer, top_lit, wd[5])
    pts(wood_layer, top_hi, wd[6])

    # Extra bark grain texture & 3D fork crease separating front fork from back fork
    pts(wood_layer, [(7, 22), (8, 19), (9, 16), (15, 8), (21, 7)], wd[2])
    pts(wood_layer, [(6, 21), (7, 17), (12, 9), (19, 6), (24, 6)], wd[5])
    pts(wood_layer, [(11, 13), (12, 13), (13, 13)], wd[5])
    pts(wood_layer, [(10, 12), (11, 12)], wd[1])

    outline_4(wood_layer, wd[0])

    # Tiny green winter leaf buds at bare twig tips
    bud_layer = new_layer()
    pts(bud_layer, [(18, 3), (29, 8), (3, 16), (17, 14)], P["moss"][4])
    pts(bud_layer, [(18, 4), (29, 9), (17, 15)], P["moss"][2])
    outline_4(bud_layer, P["moss"][0])

    composite(canvas, bud_layer)
    composite(canvas, wood_layer)
    # Re-poke bright bud tips so they glint cleanly at branch ends
    pts(canvas, [(18, 3), (29, 8), (3, 16), (17, 14)], P["moss"][4])

    # 4. Three thick golden catkin clusters dangling below the bare branches
    c2 = draw_catkin_cluster(cx=19, top_y=8, len_l=9, len_m=12, len_r=10)
    c3 = draw_catkin_cluster(cx=26, top_y=10, len_l=9, len_m=11, len_r=8)
    c1 = draw_catkin_cluster(cx=12, top_y=16, len_l=8, len_m=11, len_r=9)

    composite(canvas, c2)
    composite(canvas, c3)
    composite(canvas, c1)

    return canvas


def make_split_poppy_cups():
    canvas = new_layer()
    mid = P["midori"]
    red = P["red"]
    mpl = P["maple"]

    # 1. Soft ground contact shadow
    oval(canvas, 4, 27, 27, 30, P["ink"][1])
    oval(canvas, 6, 28, 25, 29, P["ink"][0])

    # 2. Back leaves of the low blue-green tuft
    back_tuft = new_layer()
    poly(back_tuft, [(11, 24), (4, 20), (8, 19), (13, 22)], mid[4])
    poly(back_tuft, [(12, 23), (14, 18), (18, 18), (19, 23)], mid[4])
    poly(back_tuft, [(18, 23), (23, 19), (26, 20), (22, 24)], mid[3])
    pts(back_tuft, [(6, 19), (7, 19), (8, 19), (14, 18), (15, 18), (16, 18), (23, 19)], mid[5])
    pts(back_tuft, [(10, 22), (15, 21), (21, 22)], mid[2])
    outline_4(back_tuft, mid[0])
    composite(canvas, back_tuft)

    # 3. Three slender blue-green poppy stems (upright left, tilted middle, nodding crook right)
    stems = new_layer()
    # Left cup stem
    rect(stems, 8, 13, 9, 23, mid[3])
    rect(stems, 8, 13, 8, 22, mid[5])
    # Middle tilted cup stem
    pts(stems, [(15, 23), (15, 21), (15, 20), (16, 18), (16, 17)], mid[5])
    pts(stems, [(16, 23), (16, 22), (16, 20), (16, 19), (17, 18), (17, 17)], mid[2])
    # Right arched shepherd's-crook stem to nodding bud
    pts(
        stems,
        [(21, 23), (22, 21), (22, 19), (23, 17), (23, 15), (24, 13), (25, 11), (26, 10), (27, 10), (28, 11)],
        mid[5],
    )
    pts(
        stems,
        [(22, 23), (23, 21), (23, 19), (24, 17), (24, 15), (25, 13), (26, 11), (27, 11), (28, 12)],
        mid[2],
    )
    px(stems, 26, 10, mid[6])
    outline_4(stems, mid[0])
    composite(canvas, stems)

    # 4. Front leaves of the low blue-green tuft overlapping stem bases in 3/4 view
    front_tuft = new_layer()
    # Left lobed blue-green leaf
    poly(front_tuft, [(11, 25), (6, 22), (3, 23), (4, 26), (9, 27)], mid[4])
    pts(front_tuft, [(5, 22), (6, 22), (7, 22), (4, 23), (5, 23), (6, 23)], mid[6])
    pts(front_tuft, [(7, 23), (8, 23), (8, 24)], P["teal"][3])
    pts(front_tuft, [(4, 26), (5, 26), (6, 26), (7, 27), (8, 27)], mid[2])

    # Center-left broad rosette leaf
    poly(front_tuft, [(8, 25), (11, 22), (15, 23), (14, 28), (9, 28)], mid[4])
    pts(front_tuft, [(10, 22), (11, 22), (12, 22), (10, 23), (11, 23), (12, 23)], mid[5])
    px(front_tuft, 11, 22, mid[6])
    pts(front_tuft, [(12, 24), (13, 25)], P["teal"][3])
    pts(front_tuft, [(9, 27), (10, 28), (11, 28), (12, 28), (13, 28)], mid[2])
    pts(front_tuft, [(14, 26), (14, 27)], mid[1])

    # Center-right broad rosette leaf
    poly(front_tuft, [(15, 24), (18, 22), (22, 24), (20, 28), (15, 28)], mid[3])
    pts(front_tuft, [(17, 22), (18, 22), (19, 22), (17, 23), (18, 23)], mid[5])
    pts(front_tuft, [(16, 25), (17, 25)], P["teal"][3])
    pts(front_tuft, [(16, 28), (17, 28), (18, 28), (19, 28), (20, 27), (21, 26)], mid[1])

    # Right sweeping lobed leaf
    poly(front_tuft, [(20, 25), (24, 22), (28, 23), (27, 26), (22, 27)], mid[3])
    pts(front_tuft, [(24, 22), (25, 22), (26, 22), (24, 23)], mid[5])
    pts(front_tuft, [(23, 26), (24, 26), (25, 26), (26, 26), (27, 25)], mid[1])

    outline_4(front_tuft, mid[0])
    composite(canvas, front_tuft)

    # 5. Second broad scarlet poppy cup (tilted sideways showing folded petals)
    cup2 = new_layer()
    # Upper-left folded petal fan
    poly(cup2, [(16, 16), (15, 12), (18, 9), (21, 9), (21, 13)], red[4])
    pts(cup2, [(17, 9), (18, 9), (19, 9), (16, 10), (17, 10), (15, 11), (16, 11)], red[5])
    # Tilted cup mouth peek on upper-right edge
    pts(cup2, [(21, 10), (22, 10), (21, 11), (22, 11), (22, 12)], P["ink"][0])
    px(cup2, 22, 11, P["yellow"][4])
    pts(cup2, [(20, 10), (20, 11), (21, 12)], red[1])

    # Middle pleated/folded petal wrapping sideways
    poly(cup2, [(16, 16), (17, 13), (22, 12), (23, 14), (20, 17)], red[3])
    # Deep fold crease between upper petal and middle pleated petal
    pts(cup2, [(16, 14), (17, 13), (18, 12), (19, 12), (20, 11)], mpl[1])
    # Bright pleated fold highlight ridge
    pts(cup2, [(17, 14), (18, 13), (19, 13), (20, 12), (21, 12)], red[5])
    pts(cup2, [(18, 14), (19, 14), (20, 13), (21, 13), (22, 13)], red[4])

    # Lower-right folded outer petal
    poly(cup2, [(17, 17), (20, 15), (24, 15), (23, 18), (19, 18)], red[2])
    # Second fold crease & lower petal lip highlight
    pts(cup2, [(17, 16), (18, 15), (19, 15), (20, 15), (21, 14)], red[1])
    pts(cup2, [(18, 16), (19, 16), (20, 16), (21, 15), (22, 15)], red[4])
    pts(cup2, [(19, 18), (20, 18), (21, 18), (22, 18), (23, 17)], red[1])

    outline_4(cup2, red[0])

    # Small blue-green calyx cup base holding the tilted flower
    calyx2 = new_layer()
    pts(calyx2, [(15, 16), (16, 16)], mid[5])
    pts(calyx2, [(15, 17), (16, 17), (17, 17)], mid[3])
    outline_4(calyx2, mid[0])

    composite(canvas, cup2)
    composite(canvas, calyx2)

    # 6. First broad scarlet poppy cup (upright 3/4 view showing wide open bowl & split front petals)
    cup1 = new_layer()
    # Back/upper bowl petals (top plane of open cup)
    oval(cup1, 3, 3, 9, 9, red[4])
    oval(cup1, 8, 3, 14, 9, red[4])
    pts(cup1, [(4, 3), (5, 3), (6, 3), (7, 3), (10, 3), (11, 3), (3, 4), (4, 4), (5, 4), (10, 4)], red[5])
    pts(cup1, [(5, 5), (6, 5), (11, 5), (12, 5), (13, 5)], red[3])
    pts(cup1, [(5, 6), (12, 6), (13, 6)], red[2])

    # Front cup wall (two broad overlapping split petals wrapping front face)
    oval(cup1, 3, 7, 9, 13, red[3])
    oval(cup1, 8, 7, 14, 13, red[2])

    # Velvety dark poppy interior center eye + pale green stigma crown + golden stamens
    rect(cup1, 6, 6, 11, 9, P["ink"][0])
    pts(cup1, [(6, 6), (11, 6), (6, 9), (11, 9)], red[1])
    pts(cup1, [(8, 7), (9, 7)], mid[5])
    pts(cup1, [(8, 8), (9, 8)], mid[3])
    pts(cup1, [(6, 7), (11, 7), (7, 6), (10, 8)], P["yellow"][4])

    # Front left petal top rim & rounded belly volume
    pts(cup1, [(3, 8), (4, 8), (5, 8), (6, 9), (7, 9)], red[5])
    pts(cup1, [(3, 9), (4, 9), (5, 9), (4, 10), (5, 10), (6, 10), (7, 10)], red[4])
    pts(cup1, [(4, 12), (5, 12), (6, 13), (7, 13)], red[2])

    # Front right petal overlap & split cleft crease
    pts(cup1, [(10, 9), (11, 9), (12, 8), (13, 8)], red[4])
    pts(cup1, [(10, 10), (11, 10), (12, 9), (13, 9)], red[3])
    pts(cup1, [(9, 9), (9, 10), (8, 11), (8, 12)], mpl[1])
    pts(cup1, [(10, 12), (11, 12), (12, 12), (13, 11), (9, 13), (10, 13), (11, 13)], red[1])
    # Carve top & front split notches in rim silhouette
    px(cup1, 8, 3, (0, 0, 0, 0))
    px(cup1, 8, 13, (0, 0, 0, 0))

    outline_4(cup1, red[0])
    composite(canvas, cup1)

    # 7. Nodding bud on right side splitting slightly to show folded scarlet inside
    bud = new_layer()
    oval(bud, 26, 13, 29, 18, mid[3])
    pts(bud, [(26, 13), (26, 14), (26, 15), (27, 13)], mid[6])
    pts(bud, [(27, 14), (27, 15), (27, 16), (26, 16)], mid[5])
    pts(bud, [(29, 14), (29, 15), (29, 16), (29, 17), (28, 18)], mid[1])
    # Scarlet slit showing through split sepals of nodding bud
    pts(bud, [(28, 14), (28, 15)], red[4])
    pts(bud, [(28, 16), (28, 17)], red[3])
    outline_4(bud, mid[0])
    composite(canvas, bud)

    return canvas


def draw_lily_bell(bx, by, large=True):
    bell = new_layer()
    wh = P["white"]
    if large:
        # 5px wide interior -> 7x6 px total with outline, 3 distinct scalloped tips
        pts(bell, [(bx + 1, by), (bx + 2, by)], wh[6])
        px(bell, bx + 3, by, wh[4])

        pts(bell, [(bx, by + 1), (bx + 1, by + 1)], wh[6])
        px(bell, bx + 2, by + 1, wh[5])
        px(bell, bx + 3, by + 1, wh[4])
        px(bell, bx + 4, by + 1, wh[2])

        pts(bell, [(bx, by + 2), (bx + 1, by + 2)], wh[5])
        px(bell, bx + 2, by + 2, wh[4])
        px(bell, bx + 3, by + 2, wh[3])
        px(bell, bx + 4, by + 2, wh[2])

        # Flared 3-scalloped lower skirt + dark inner bell mouth notches
        px(bell, bx, by + 3, wh[5])
        px(bell, bx + 1, by + 3, wh[1])
        px(bell, bx + 2, by + 3, wh[5])
        px(bell, bx + 3, by + 3, wh[1])
        px(bell, bx + 4, by + 3, wh[3])
    else:
        # 3px wide distal bell -> 5x6 px total with outline
        px(bell, bx + 1, by, wh[6])
        pts(bell, [(bx, by + 1), (bx + 1, by + 1)], wh[6])
        px(bell, bx + 2, by + 1, wh[3])
        px(bell, bx, by + 2, wh[5])
        px(bell, bx + 1, by + 2, wh[4])
        px(bell, bx + 2, by + 2, wh[2])
        px(bell, bx, by + 3, wh[5])
        px(bell, bx + 1, by + 3, wh[1])
        px(bell, bx + 2, by + 3, wh[3])

    outline_4(bell, wh[0])
    return bell


def make_lily_of_the_valley():
    canvas = new_layer()
    fol = P["foliage"]
    grn = P["green"]

    # 1. Ground contact shadow under basal leaf sheath
    oval(canvas, 7, 27, 23, 30, P["ink"][1])
    oval(canvas, 9, 28, 21, 29, P["ink"][0])

    # 2. Right broad pointed leaf cradling the stalk from behind/right in 3/4 view
    leaf_r = new_layer()
    poly(
        leaf_r,
        [
            (13, 26),
            (15, 20),
            (19, 15),
            (25, 13),
            (29, 12),
            (28, 17),
            (26, 22),
            (22, 26),
            (16, 27),
        ],
        fol[3],
    )
    # Deep concave inner trough behind white bells for high contrast & 3D cupping
    poly(leaf_r, [(14, 26), (15, 20), (20, 16), (22, 19), (19, 25)], fol[1])
    poly(leaf_r, [(18, 24), (21, 17), (25, 15), (24, 21)], fol[2])
    # Lit upper-right top blade plane & smooth longitudinal lily veins
    pts(
        leaf_r,
        [(20, 15), (21, 14), (22, 14), (23, 14), (24, 13), (25, 13), (26, 13), (27, 12), (28, 12)],
        fol[5],
    )
    pts(leaf_r, [(23, 15), (24, 15), (25, 14), (26, 14), (27, 13), (29, 12)], fol[6])
    pts(leaf_r, [(22, 18), (23, 17), (24, 17), (25, 16), (26, 15)], fol[4])
    # Rolled lower-right front face showing leaf thickness
    pts(
        leaf_r,
        [(17, 27), (18, 27), (19, 27), (20, 26), (21, 26), (22, 26), (23, 25), (24, 24), (25, 23), (26, 22), (27, 20)],
        fol[1],
    )
    outline_4(leaf_r, fol[0])
    px(leaf_r, 30, 11, fol[0])
    px(leaf_r, 29, 12, fol[6])
    composite(canvas, leaf_r)

    # 3. Left broad pointed leaf sweeping high & cradling the stalk on the left
    leaf_l = new_layer()
    poly(
        leaf_l,
        [
            (14, 26),
            (10, 26),
            (5, 22),
            (3, 16),
            (3, 10),
            (4, 5),
            (6, 7),
            (9, 11),
            (11, 17),
            (12, 22),
        ],
        fol[4],
    )
    # Lit top-left broad blade surface (3/4 upper plane)
    poly(leaf_l, [(4, 6), (6, 8), (9, 12), (10, 18), (7, 19), (4, 14), (4, 9)], fol[5])
    # Parallel curved longitudinal veins characteristic of lily-of-the-valley leaves
    pts(leaf_l, [(4, 5), (4, 6), (4, 7), (4, 8), (5, 9), (5, 10), (6, 11), (6, 12), (7, 13), (7, 14)], fol[6])
    pts(leaf_l, [(6, 8), (7, 9), (8, 11), (8, 12), (9, 14), (9, 15), (10, 17), (10, 18)], grn[4])
    pts(leaf_l, [(6, 10), (7, 12), (8, 14), (8, 16), (9, 18), (9, 20), (10, 22)], fol[3])
    # Rolled outer-left/front margin showing 3D curvature & depth
    pts(leaf_l, [(3, 13), (3, 14), (3, 15), (3, 16), (4, 17), (4, 18), (5, 19), (5, 20), (6, 21), (7, 22)], fol[2])
    pts(leaf_l, [(6, 22), (7, 23), (8, 24), (9, 25), (10, 26), (11, 26)], fol[1])
    outline_4(leaf_l, fol[0])
    px(leaf_l, 3, 4, fol[0])
    px(leaf_l, 4, 5, fol[6])
    composite(canvas, leaf_l)

    # 4. Curved green flower stalk arching over toward the right + one-sided pedicels
    stalk = new_layer()
    arch_top = [
        (12, 25), (12, 23), (11, 21), (11, 19), (11, 17), (11, 15),
        (11, 13), (12, 11), (12, 9), (13, 8), (14, 6), (15, 5),
        (17, 4), (19, 4), (21, 4), (23, 4), (25, 4), (27, 5),
    ]
    arch_shade = [
        (13, 25), (13, 23), (12, 22), (12, 20), (12, 18), (12, 16),
        (12, 14), (12, 12), (13, 10), (14, 9), (15, 7), (16, 6),
        (18, 5), (20, 5), (22, 5), (24, 5), (26, 5),
    ]
    pts(stalk, arch_shade, fol[3])
    pts(stalk, arch_top, fol[5])
    pts(stalk, [(15, 5), (17, 4), (19, 4), (21, 4), (23, 4)], fol[6])
    # Delicate pedicels branching exclusively along the underside/right side of the stalk
    pts(stalk, [(13, 17), (14, 18)], fol[4])
    pts(stalk, [(13, 11), (15, 12), (16, 12)], fol[4])
    pts(stalk, [(17, 6), (19, 7), (20, 7)], fol[4])
    pts(stalk, [(24, 5), (25, 5)], fol[4])
    outline_4(stalk, fol[0])
    composite(canvas, stalk)

    # Front basal clasping sheath lip so the two leaves visibly cradle the stalk base
    sheath = new_layer()
    poly(sheath, [(10, 24), (15, 25), (15, 27), (11, 27)], fol[3])
    pts(sheath, [(10, 24), (11, 24), (11, 25), (12, 25)], fol[5])
    pts(sheath, [(13, 26), (14, 26), (14, 27), (15, 27)], fol[1])
    outline_4(sheath, fol[0])
    composite(canvas, sheath)

    # 5. Row of white bell flowers dangling along one side of the curved stalk
    b1 = draw_lily_bell(12, 19, large=True)
    b2 = draw_lily_bell(15, 13, large=True)
    b3 = draw_lily_bell(19, 8, large=True)
    b4 = draw_lily_bell(25, 5, large=False)

    # Tiny unopened round white pearl bud at the stalk tip
    tip_bud = new_layer()
    px(tip_bud, 29, 5, P["white"][6])
    px(tip_bud, 29, 6, P["white"][3])
    outline_4(tip_bud, P["white"][0])

    composite(canvas, tip_bud)
    composite(canvas, b4)
    composite(canvas, b3)
    composite(canvas, b2)
    composite(canvas, b1)

    # Crisp green calyx dots where each one-sided pedicel meets its white bell crown
    pts(canvas, [(14, 18), (17, 12), (21, 7), (26, 4)], fol[5])

    return canvas


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    pix = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bent-hazel-catkins": make_bent_hazel_catkins(),
        "fa-split-poppy-cups": make_split_poppy_cups(),
        "fa-lily-of-the-valley": make_lily_of_the_valley(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()