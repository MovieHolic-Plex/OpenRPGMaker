import math
import os
import pathlib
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def blit_opaque(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def apply_inner_outline(layer, outline_color):
    w, h = layer.size
    sp = layer.load()
    border = []
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or sp[nx, ny][3] == 0:
                        border.append((x, y))
                        break
    for x, y in border:
        sp[x, y] = outline_color


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: illegal RGB #{r:02x}{g:02x}{b:02x} at pixel {idx}"
            )


def build_frost_heaved_turf():
    """32x16: Tilted wedge of green turf on a comb of thick white ice needles with dark earth strip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = RAMP["foliage"]
    soil = RAMP["soil"]
    ice = RAMP["coolwhite"]
    wht = RAMP["white"]
    pav = RAMP["pavement"]

    # 1. Ground contact shadow under ice needle comb and right ground hinge
    draw.rectangle([4, 14, 24, 15], fill=pav[0])
    hline(img, 2, 3, 14, pav[1])
    hline(img, 25, 29, 13, soil[0])
    hline(img, 24, 28, 14, pav[0])
    px(img, 30, 12, soil[0])

    # Slope profile for the tilted wedge (high on left, sloping down to right)
    y_back = {}
    y_front = {}
    for x in range(2, 31):
        if x == 2:
            yb, yf = 4, 6
        elif x == 3:
            yb, yf = 3, 6
        elif x in (4, 5):
            yb, yf = 2, 6
        elif 6 <= x <= 10:
            yb, yf = 1, 6
        elif 11 <= x <= 14:
            yb, yf = 2, 7
        elif 15 <= x <= 18:
            yb, yf = 3, 8
        elif 19 <= x <= 22:
            yb, yf = 4, 9
        elif 23 <= x <= 25:
            yb, yf = 5, 9
        elif 26 <= x <= 27:
            yb, yf = 6, 10
        elif x == 28:
            yb, yf = 7, 10
        elif x == 29:
            yb, yf = 8, 11
        else:
            yb, yf = 9, 11
        y_back[x] = yb
        y_front[x] = yf

    # 2. Comb of thick white ice needles (x=3..24) beneath the dark earth strip
    ice_layer = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Tooth definitions: (x_left, x_right, y_bottom)
    teeth = [
        (4, 5, 14),
        (7, 8, 13),
        (10, 11, 14),
        (13, 14, 13),
        (16, 17, 14),
        (19, 20, 13),
        (22, 23, 14),
    ]
    for xl, xr, ybot in teeth:
        ytop = y_front[xl] + 2
        if ytop >= ybot:
            continue
        # Outer vertical borders for this thick needle column
        vline(ice_layer, xl - 1, ytop, ybot - 1, ice[0])
        vline(ice_layer, xr + 1, ytop, ybot - 1, ice[0])
        # Bottom needle tooth outline cap
        hline(ice_layer, xl, xr, ybot, ice[0])
        # Needle body: top-left lit crystalline sheen + shadow directly under earth
        for y in range(ytop, ybot):
            if y == ytop:
                px(ice_layer, xl, y, ice[2])
                px(ice_layer, xr, y, ice[1])
            elif y == ybot - 1:
                px(ice_layer, xl, y, ice[4])
                px(ice_layer, xr, y, ice[2])
            else:
                # Bright white thick ice shaft
                px(ice_layer, xl, y, wht[6] if xl <= 16 else ice[5])
                px(ice_layer, xr, y, ice[4] if xl <= 13 else ice[3])

    # Extra recessed ice needle glint in upper comb gaps for comb depth
    for xg in (6, 9, 12, 15, 18, 21):
        yt = y_front[xg] + 2
        px(ice_layer, xg, yt, ice[1])
        if yt + 1 <= 12:
            px(ice_layer, xg, yt + 1, ice[0])

    # Tiny detached frost crystal at left base
    px(ice_layer, 2, 12, ice[4])
    px(ice_layer, 2, 13, ice[0])
    px(ice_layer, 1, 13, ice[0])

    blit_opaque(img, ice_layer)

    # 3. Dark strip of earth visible beneath the grass (x=2..29)
    earth_layer = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    for x in range(2, 30):
        ye_top = y_front[x] + 1
        ye_bot = y_front[x] + 2 if x <= 26 else y_front[x] + 1
        if x == 2 or x == 29:
            vline(earth_layer, x, ye_top, ye_bot, soil[0])
        else:
            # Upper earth row: dark rich soil with subtle pebble/root texture
            if x in (5, 9, 14, 19):
                px(earth_layer, x, ye_top, soil[3])
            elif x < 18:
                px(earth_layer, x, ye_top, soil[2])
            else:
                px(earth_layer, x, ye_top, soil[1])
            # Lower earth edge: darkest soil shade outline & shadow
            if ye_bot > ye_top:
                px(earth_layer, x, ye_bot, soil[0] if x % 3 != 1 else soil[1])
                if x % 3 == 1 and ye_bot + 1 <= 12:
                    px(earth_layer, x, ye_bot, soil[0])
    blit_opaque(img, earth_layer)

    # 4. Tilted wedge of green turf (3/4 top plane + overhanging grass front lip)
    turf_layer = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    for x in range(2, 31):
        yb = y_back[x]
        yf = y_front[x]
        for y in range(yb, yf + 1):
            if x == 2 or x == 30 or y == yb:
                px(turf_layer, x, y, fol[0])
            elif y == yf:
                # Front lip of turf slab
                px(turf_layer, x, y, fol[2] if x < 20 else fol[1])
            else:
                # 3/4 visible top grass plane shaded from top-left to bottom-right
                if x <= 12:
                    c = fol[5] if y <= yb + 2 else fol[4]
                elif x <= 21:
                    c = fol[4] if y <= yb + 2 else fol[3]
                else:
                    c = fol[3] if y <= yb + 1 else fol[2]
                px(turf_layer, x, y, c)

    # Crisp top-left grass blade highlights & micro-tuft texture on the tilted top plane
    for hx, hy in ((5, 3), (6, 2), (7, 2), (8, 3), (10, 2), (12, 3), (15, 4)):
        px(turf_layer, hx, hy, fol[6])
    for mx, my in ((9, 4), (13, 5), (17, 6), (21, 7), (25, 8)):
        px(turf_layer, mx, my, fol[3] if mx < 16 else fol[2])
    for sx, sy in ((19, 4), (20, 5), (24, 6)):
        px(turf_layer, sx, sy, fol[5] if sx < 21 else fol[4])

    # Overhanging jagged grass tips & dark foliage[0] lower grass outline
    for x in range(3, 30):
        yf = y_front[x]
        if x in (4, 7, 11, 15, 18, 22, 26):
            # Grass blade poking 1px over the dark earth strip
            px(turf_layer, x, yf, fol[3] if x < 19 else fol[2])
            px(turf_layer, x, yf + 1, fol[0])
        else:
            px(turf_layer, x, yf, fol[0])
            if yf - 1 > y_back[x]:
                px(turf_layer, x, yf - 1, fol[3] if x < 15 else fol[2])

    blit_opaque(img, turf_layer)
    return img


def build_wild_giant_walnut():
    """32x16: Giant ochre walnut in two unevenly parted shell halves revealing pale lobed kernel."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = RAMP["yellow"]
    fwd = RAMP["floorwood"]
    crm = RAMP["cream"]
    soil = RAMP["soil"]

    # 1. Ground contact shadow under both unevenly parted halves
    draw.polygon([(3, 13), (15, 13), (15, 14), (4, 14)], fill=soil[0])
    draw.polygon([(12, 13), (20, 13), (19, 14), (12, 14)], fill=soil[0])
    draw.polygon([(18, 14), (28, 14), (27, 15), (19, 15)], fill=soil[0])
    px(img, 2, 13, soil[1])
    px(img, 29, 14, soil[1])

    # 2. Left ochre walnut shell half (higher/back-left, x=1..15, y=1..13)
    left_shell = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ld = ImageDraw.Draw(left_shell)
    ld.polygon(
        [
            (4, 2),
            (7, 1),
            (12, 1),
            (14, 2),
            (15, 5),
            (14, 10),
            (12, 12),
            (9, 13),
            (4, 13),
            (2, 11),
            (1, 8),
            (1, 5),
            (2, 3),
        ],
        fill=yel[2],
    )
    # 3/4 Top dome plane (y=2..5, ~35% of left shell height), lit from top-left
    ld.polygon([(3, 2), (12, 2), (13, 4), (11, 5), (2, 5), (2, 3)], fill=yel[3])
    ld.rectangle([4, 2, 9, 4], fill=yel[4])
    hline(left_shell, 5, 6, 2, yel[5])

    # Lower shadow band before outlining
    hline(left_shell, 3, 11, 12, yel[1])
    hline(left_shell, 2, 4, 11, yel[1])

    # Outline left shell with darkest ochre-brown shade yellow[0]
    apply_inner_outline(left_shell, yel[0])

    # Top-plane walnut dimples
    px(left_shell, 4, 4, yel[2])
    px(left_shell, 7, 3, yel[1])
    px(left_shell, 8, 3, yel[2])
    px(left_shell, 10, 4, yel[1])

    # Deeply grooved corrugated front-left shell wall
    for gx, gy in ((3, 6), (3, 7), (4, 8), (4, 9), (3, 10)):
        px(left_shell, gx, gy, yel[0])
    for gx, gy in ((5, 6), (5, 7), (5, 8), (5, 9)):
        px(left_shell, gx, gy, yel[3])
    px(left_shell, 5, 6, yel[4])

    for gx, gy in ((6, 6), (7, 7), (7, 8), (6, 9), (7, 10), (7, 11)):
        px(left_shell, gx, gy, yel[0])
    for gx, gy in ((8, 6), (8, 7), (8, 8), (8, 9), (8, 10)):
        px(left_shell, gx, gy, yel[3])
    px(left_shell, 8, 6, yel[4])

    for gx, gy in ((9, 7), (10, 8), (10, 9), (9, 10), (10, 11)):
        px(left_shell, gx, gy, yel[0])

    # Inner parted woody shell wall & dark cavity cradling the kernel
    vline(left_shell, 11, 3, 10, fwd[3])
    vline(left_shell, 12, 3, 10, fwd[1])
    vline(left_shell, 13, 4, 9, fwd[0])

    blit_opaque(img, left_shell)

    # 3. Pale lobed walnut kernel nestled between the parted shell halves (x=10..20, y=3..12)
    kernel = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kd = ImageDraw.Draw(kernel)
    # Left & right brain-like kernel hemispheres
    kd.polygon(
        [
            (11, 3),
            (14, 3),
            (15, 4),
            (16, 3),
            (18, 3),
            (19, 4),
            (20, 6),
            (20, 10),
            (19, 11),
            (18, 12),
            (16, 12),
            (15, 11),
            (14, 12),
            (12, 12),
            (11, 11),
            (10, 9),
            (10, 5),
        ],
        fill=crm[4],
    )
    # 3/4 Top plane of both kernel lobes (y=4..7)
    kd.rectangle([11, 4, 19, 7], fill=crm[5])
    # Front lower shading of lobes (y=10..11)
    hline(kernel, 11, 19, 10, crm[3])
    hline(kernel, 12, 18, 11, crm[2])

    # Outline pale kernel with darkest shade of cream ramp (cream[0])
    apply_inner_outline(kernel, crm[0])

    # Top-left bright specular highlights on both hemispheres
    hline(kernel, 11, 13, 4, crm[6])
    hline(kernel, 11, 12, 5, crm[6])
    hline(kernel, 16, 17, 4, crm[6])
    px(kernel, 16, 5, crm[6])

    # Central longitudinal sulcus dividing left & right lobes + transverse lobe folds
    px(kernel, 15, 4, crm[0])
    px(kernel, 15, 5, crm[1])
    px(kernel, 15, 6, crm[2])
    px(kernel, 15, 7, crm[2])
    px(kernel, 15, 8, crm[1])
    px(kernel, 15, 9, crm[1])
    px(kernel, 15, 10, crm[1])
    px(kernel, 15, 11, crm[0])

    # Transverse gyri creases forming 4 plump sub-lobes
    px(kernel, 11, 7, crm[3])
    px(kernel, 12, 7, crm[3])
    px(kernel, 13, 8, crm[2])
    px(kernel, 14, 8, crm[2])
    px(kernel, 13, 5, crm[4])

    px(kernel, 16, 8, crm[2])
    px(kernel, 17, 8, crm[2])
    px(kernel, 18, 7, crm[3])
    px(kernel, 19, 7, crm[3])
    px(kernel, 18, 5, crm[4])

    blit_opaque(img, kernel)

    # 4. Right ochre walnut shell half (unevenly parted: lower & canted right, x=19..30, y=3..14)
    right_shell = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rd = ImageDraw.Draw(right_shell)
    rd.polygon(
        [
            (21, 3),
            (26, 3),
            (28, 4),
            (30, 7),
            (30, 10),
            (28, 13),
            (25, 14),
            (20, 14),
            (19, 12),
            (19, 9),
            (20, 6),
            (20, 4),
        ],
        fill=yel[2],
    )
    # 3/4 Top plane & parted rim (y=4..7)
    rd.polygon([(21, 4), (27, 4), (28, 6), (27, 7), (21, 7)], fill=yel[3])
    # Shaded far-right & bottom side (away from top-left light)
    rd.rectangle([27, 7, 29, 12], fill=yel[1])
    hline(right_shell, 20, 27, 13, yel[1])

    # Outline right shell with yellow[0]
    apply_inner_outline(right_shell, yel[0])

    # Parted woody inner rim & rim highlight on top edge
    hline(right_shell, 22, 25, 4, yel[4])
    px(right_shell, 21, 5, fwd[4])
    vline(right_shell, 20, 7, 11, fwd[3])
    px(right_shell, 25, 5, yel[1])
    px(right_shell, 26, 5, yel[2])

    # Deeply grooved corrugated front-right shell wall
    for gx, gy in ((22, 7), (21, 8), (21, 9), (22, 10), (21, 11), (22, 12)):
        px(right_shell, gx, gy, yel[0])
    for gx, gy in ((23, 7), (23, 8), (23, 9), (23, 10), (23, 11)):
        px(right_shell, gx, gy, yel[3])

    for gx, gy in ((24, 7), (25, 8), (24, 9), (24, 10), (25, 11), (24, 12)):
        px(right_shell, gx, gy, yel[0])
    for gx, gy in ((26, 7), (26, 8), (26, 9), (26, 10), (26, 11)):
        px(right_shell, gx, gy, yel[2] if gy > 8 else yel[3])

    for gx, gy in ((27, 7), (28, 8), (27, 9), (28, 10), (27, 11)):
        px(right_shell, gx, gy, yel[0])

    blit_opaque(img, right_shell)
    return img


def build_pine_tuft(size, poly_pts, spikes, top_y_max, mid_y_max, hl_coords, grn):
    """Helper to build one dark evergreen pine needle tuft in 3/4 view with spiky outline."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(poly_pts, fill=grn[2])
    for sx, sy in spikes:
        px(layer, sx, sy, grn[2])

    w, h = size
    lp = layer.load()
    for y in range(h):
        for x in range(w):
            if lp[x, y][3] == 255:
                if y <= top_y_max:
                    lp[x, y] = grn[3]
                elif y <= mid_y_max:
                    # Jagged needle-cluster transition between top plane and shaded front skirt
                    lp[x, y] = grn[3] if (x + y) % 3 == 0 and y == top_y_max + 1 else grn[2]
                else:
                    lp[x, y] = grn[2] if (x % 3 == 1 and y == mid_y_max + 1) else grn[1]

    # Outline with darkest shade of green ramp (green[0])
    apply_inner_outline(layer, grn[0])

    # Add top-left sunlit needle bundle glints and internal dark needle crevices
    for hx, hy in hl_coords:
        if lp[hx, hy][3] == 255 and lp[hx, hy] != grn[0]:
            lp[hx, hy] = grn[4]

    for y in range(top_y_max + 1, mid_y_max + 2):
        for x in range(2, w - 2):
            if lp[x, y] == grn[2] and (x * 5 + y * 3) % 7 == 0:
                lp[x, y] = grn[1]

    return layer


def build_wild_crookneck_pine():
    """32x32: Young pine growing sideways along ground before turning sharply upward,
    with three dark needle tufts above the exposed elbow of red bark."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    aka = RAMP["aka"]
    grn = RAMP["green"]
    soil = RAMP["soil"]

    # 1. Ground contact shadow beneath root flare and entire sideways ground-hugging trunk
    draw.polygon(
        [(2, 28), (5, 27), (23, 27), (25, 28), (24, 30), (4, 30)],
        fill=soil[0],
    )
    for sx, sy in ((2, 29), (3, 30), (24, 30), (25, 29), (12, 30), (18, 30)):
        px(img, sx, sy, soil[1])

    # 2. Sideways trunk, root base, sharp upward exposed red-bark elbow, and upper 3-way fork
    bark = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bark)

    # Flaring left roots gripping the ground
    bd.polygon([(2, 25), (5, 23), (8, 24), (7, 27), (3, 27)], fill=aka[3])
    bd.polygon([(3, 28), (6, 26), (9, 27), (8, 29), (4, 29)], fill=aka[2])

    # Sideways horizontal trunk running rightwards along the ground (x=6..21, y=23..28)
    bd.polygon(
        [
            (6, 23),
            (13, 23),
            (18, 24),
            (22, 24),
            (23, 28),
            (13, 28),
            (6, 28),
        ],
        fill=aka[3],
    )

    # Sharp upward ~95-degree crookneck bend ("exposed elbow of red bark", x=18..26, y=12..28)
    bd.polygon(
        [
            (18, 24),
            (22, 24),
            (25, 27),
            (26, 24),
            (26, 19),
            (24, 15),
            (22, 12),
            (17, 12),
            (18, 16),
            (19, 20),
            (19, 23),
        ],
        fill=aka[4],
    )
    # Gnarled outer bark stub on the exposed elbow
    bd.rectangle([25, 21, 27, 22], fill=aka[2])

    # Upper 3-way red-bark branch fork supporting the three dark needle tufts
    bd.polygon([(12, 12), (18, 12), (18, 15), (12, 14)], fill=aka[3])  # Left fork
    bd.polygon([(21, 12), (26, 12), (25, 14), (21, 15)], fill=aka[3])  # Right fork
    bd.polygon([(16, 7), (20, 7), (20, 13), (16, 13)], fill=aka[4])    # Top leader

    # Outline entire continuous red-bark trunk/elbow silhouette in aka[0]
    apply_inner_outline(bark, aka[0])

    # 3/4 Top-plane sunlit bark ridge along sideways trunk & top-left edge of exposed elbow
    hline(bark, 6, 12, 24, aka[5])
    hline(bark, 7, 12, 25, aka[4])
    hline(bark, 13, 18, 25, aka[5])
    hline(bark, 4, 6, 25, aka[5])
    for hx in (7, 8, 11, 15, 16):
        px(bark, hx, 24 if hx <= 12 else 25, aka[6])

    # Lower shadow along sideways trunk cylinder
    hline(bark, 7, 22, 27, aka[2])
    for dx in (9, 13, 17, 21):
        px(bark, dx, 27, aka[1])

    # Volumetric shading and flaky red-bark plates on the exposed elbow (y=13..27, x=18..25)
    for y in range(13, 25):
        # Lit left/inner-top curve of vertical crook
        lx = 18 if y < 17 else 19 if y < 21 else 20
        px(bark, lx, y, aka[0])
        if lx + 1 <= 24:
            px(bark, lx + 1, y, aka[6] if y in (16, 17, 20, 21, 23) else aka[5])
        if lx + 2 <= 24:
            px(bark, lx + 2, y, aka[5] if y % 3 != 0 else aka[4])

    # Right & outer-bottom shadow curve of the exposed elbow
    for sx, sy in (
        (23, 16), (24, 17), (24, 18), (25, 19), (25, 20),
        (25, 23), (25, 24), (24, 25), (24, 26), (23, 26), (22, 27),
    ):
        px(bark, sx, sy, aka[2])
    for sx, sy in ((25, 20), (25, 24), (24, 26), (26, 22)):
        px(bark, sx, sy, aka[1])

    # Diagonal flaky red-pine bark fissures across the exposed elbow & horizontal trunk
    for fx, fy in (
        (10, 26), (11, 25), (14, 26), (18, 26),
        (21, 24), (22, 25), (21, 21), (22, 22), (23, 22),
        (21, 18), (22, 19), (20, 15), (21, 15),
    ):
        px(bark, fx, fy, aka[2])
    for fx, fy in ((22, 23), (23, 20), (22, 17)):
        px(bark, fx, fy, aka[1])

    # Highlight on upper fork branches visible between the three tufts
    px(bark, 16, 13, aka[5])
    px(bark, 17, 12, aka[5])
    px(bark, 18, 11, aka[5])
    px(bark, 22, 13, aka[4])

    blit_opaque(img, bark)

    # 3. Three distinct dark pine needle tufts ABOVE the exposed elbow of red bark
    # Tuft 1: Left bough tuft (x=3..15, y=8..16) — hovers well above sideways trunk (y=23..28)
    tuft_left = build_pine_tuft(
        (32, 32),
        poly_pts=[
            (5, 9), (8, 8), (12, 8), (14, 9), (15, 11),
            (15, 14), (13, 16), (9, 16), (6, 16), (4, 14), (3, 12), (4, 10),
        ],
        spikes=[(3, 11), (6, 8), (10, 7), (13, 8), (5, 15), (8, 16), (11, 16), (14, 15)],
        top_y_max=11,
        mid_y_max=13,
        hl_coords=[(6, 9), (7, 9), (8, 9), (9, 9), (5, 10), (7, 10), (10, 9)],
        grn=grn,
    )
    blit_opaque(img, tuft_left)

    # Tuft 2: Right bough tuft (x=20..30, y=7..15) — stops at y=15, keeping red elbow (y=16..28) exposed
    tuft_right = build_pine_tuft(
        (32, 32),
        poly_pts=[
            (22, 7), (26, 7), (28, 8), (30, 10), (30, 13),
            (28, 15), (24, 15), (21, 14), (20, 12), (20, 9),
        ],
        spikes=[(24, 6), (27, 7), (30, 9), (30, 12), (22, 15), (26, 15), (29, 14)],
        top_y_max=10,
        mid_y_max=12,
        hl_coords=[(22, 8), (23, 8), (24, 8), (22, 9), (25, 8)],
        grn=grn,
    )
    blit_opaque(img, tuft_right)

    # Tuft 3: Top crown tuft (x=10..23, y=1..9) — crowns the leader stem above left & right tufts
    tuft_top = build_pine_tuft(
        (32, 32),
        poly_pts=[
            (13, 2), (16, 1), (19, 2), (22, 3), (23, 5),
            (22, 8), (19, 9), (17, 8), (15, 8), (13, 9), (11, 8), (10, 5), (11, 3),
        ],
        spikes=[(15, 1), (18, 1), (12, 2), (21, 2), (9, 5), (24, 5), (12, 9), (20, 9)],
        top_y_max=4,
        mid_y_max=6,
        hl_coords=[(13, 2), (14, 2), (15, 2), (16, 2), (12, 3), (13, 3), (15, 3), (14, 4)],
        grn=grn,
    )
    blit_opaque(img, tuft_top)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frost-heaved-turf", (32, 16), build_frost_heaved_turf()),
        ("fa-wild-giant-walnut", (32, 16), build_wild_giant_walnut()),
        ("fa-wild-crookneck-pine", (32, 32), build_wild_crookneck_pine()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()