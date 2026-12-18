import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        set_px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def bresenham_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def lerp_y(x, x0, y0, x1, y1):
    if x1 == x0:
        return float(y0)
    return y0 + (x - x0) * (y1 - y0) / float(x1 - x0)


def draw_trail_pie_safe():
    """
    32x32: A triangular birchwood pie carrier rests with its wedge-shaped lid
    tipped back, revealing a thick purple pie slice behind a low front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Birchwood palette (pale cream/birch wood + cedar darks/outlines & bark flecks)
    b_out = C["cedar"][0]      # #3b2634
    b_bark = C["cedar"][1]     # #5a3b38
    b_deep = C["cedar"][2]     # #7a543e
    b_shd = C["cream"][2]      # #ab9a78
    b_mid = C["cream"][3]      # #cdbd92
    b_lit = C["cream"][4]      # #e4d6a8
    b_pale = C["cream"][5]     # #f2e8c4
    b_hi = C["cream"][6]       # #faf3dc

    # Contact shadow under triangular footprint (opaque dark ramp shades)
    sh_outer = C["asphalt"][1]  # #2a2838
    sh_inner = C["asphalt"][0]  # #1c1a2c
    draw.polygon([(4, 21), (8, 30), (29, 24), (27, 21)], fill=sh_outer)
    draw.polygon([(5, 21), (8, 29), (28, 23), (26, 21)], fill=sh_inner)
    set_px(img, 9, 30, sh_outer)
    set_px(img, 10, 30, sh_outer)

    # 1. Wedge-shaped birchwood lid tipped back (hinged along (5,15)->(27,17), apex up at (9,2))
    # Outer 3D wooden thickness of lid (top-left lit bevel)
    draw.polygon([(3, 14), (8, 1), (10, 1), (28, 16), (27, 17), (5, 15)], fill=b_pale)
    # Highlight along upper-left thickness plane
    draw.polygon([(4, 14), (8, 2), (9, 2), (5, 15)], fill=b_hi)
    # Slight right-ward falloff on long diagonal lid thickness
    for x in range(15, 28):
        y_top = int(round(lerp_y(x, 10, 1, 28, 16)))
        set_px(img, x, y_top + 1, b_lit if x < 22 else b_mid)

    # Outer outline of the tipped wedge lid
    bresenham_line(img, 3, 14, 8, 1, b_out)
    hline(img, 8, 10, 1, b_out)
    bresenham_line(img, 10, 1, 28, 16, b_out)
    set_px(img, 3, 15, b_out)
    set_px(img, 28, 17, b_out)

    # Front-facing inner rim of the open wedge lid: triangle (5,15) - (9,2) - (27,17)
    draw.polygon([(5, 15), (9, 2), (27, 17)], fill=b_lit)
    bresenham_line(img, 5, 15, 9, 2, b_deep)
    bresenham_line(img, 9, 2, 27, 17, b_shd)

    # Recessed inner panel of the open wedge lid
    draw.polygon([(7, 14), (10, 5), (24, 16)], fill=b_mid)
    # Inner cast shadow beneath top-left lid rim
    bresenham_line(img, 7, 14, 10, 5, b_deep)
    bresenham_line(img, 10, 5, 24, 16, b_shd)
    bresenham_line(img, 8, 14, 10, 6, b_shd)

    # Birchwood horizontal bark lenticels & grain inside lid
    for lx, ly in [(10, 9), (11, 9), (14, 11), (15, 11), (12, 13), (18, 14), (19, 14)]:
        set_px(img, lx, ly, b_deep)
    for lx, ly in [(6, 9), (7, 6), (11, 10), (16, 13)]:
        set_px(img, lx, ly, b_bark)

    # Tiny steel clasp hook on the lid's open edge
    set_px(img, 18, 8, C["steel"][0])
    set_px(img, 18, 9, C["steel"][5])
    set_px(img, 19, 9, C["steel"][2])

    # 2. Triangular carrier base interior & hinge back
    # Top opening triangle: T_BL=(4,16), T_FL=(8,24), T_R=(28,18)
    draw.polygon([(4, 16), (8, 24), (28, 18)], fill=b_bark)
    bresenham_line(img, 5, 15, 27, 17, b_out)

    # Small steel hinges along back seam
    for hx, hy in [(9, 15), (10, 15), (21, 16), (22, 16)]:
        set_px(img, hx, hy, C["steel"][4])
        set_px(img, hx, hy + 1, C["steel"][1])

    # 3. Thick purple pie slice sitting inside carrier (drawn before front lip)
    # Purple berry ramp
    p_out = C["ink"][0]        # #1a1226
    p_deep = C["ink"][1]       # #2b203f
    p_plum = C["pink"][0]      # #3c1c38
    p_dark = C["rooftile"][1]  # #562945
    p_mid = C["pink"][1]       # #6a3050
    p_lit = C["pink"][2]       # #984c6a
    p_hi = C["pink"][3]        # #c47088
    p_spec = C["pink"][4]      # #e09aa8

    # Golden baked crust ramp
    cr_out = C["floorwood"][0]  # #3c1e24
    cr_dark = C["floorwood"][2] # #804818
    cr_mid = C["floorwood"][3]  # #a4662c
    cr_lit = C["floorwood"][4]  # #c48a48
    cr_hi = C["floorwood"][5]   # #dcb070
    cr_top = C["yellow"][4]     # #ecd060

    # Pie top plane: P_BL=(7,12), P_FL=(10,19), P_TIP=(25,17)
    # Thick vertical purple berry cut-wall extending down to behind the front lip (y+5)
    for x in range(10, 26):
        y_top = int(round(lerp_y(x, 10, 19, 25, 17)))
        y_bot = y_top + 5
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = p_lit if x < 19 else p_mid
            elif y == y_top + 1:
                col = p_mid if (x + y) % 3 != 0 else p_hi
            elif y == y_top + 2:
                col = p_dark if (x % 2 == 0) else p_mid
            else:
                col = p_deep if x > 17 else p_plum
            set_px(img, x, y, col)

    # Juicy berry chunks & highlights on the thick purple cut face
    for bx, by, bc in [
        (11, 20, p_hi), (12, 20, p_spec), (12, 21, p_lit),
        (14, 20, p_hi), (15, 21, p_lit), (15, 19, p_hi),
        (17, 19, p_hi), (18, 20, p_lit), (20, 19, p_lit),
        (22, 18, p_lit), (13, 22, p_dark), (16, 21, p_deep),
    ]:
        set_px(img, bx, by, bc)

    # Pie slice top surface (rich purple berry glaze + delicate golden pastry rim/lattice)
    for x in range(8, 26):
        y_back = int(round(lerp_y(x, 7, 12, 25, 17)))
        if x < 10:
            y_front = int(round(lerp_y(x, 7, 12, 10, 19)))
        else:
            y_front = int(round(lerp_y(x, 10, 19, 25, 17)))
        for y in range(y_back, y_front + 1):
            if y == y_back:
                set_px(img, x, y, p_out if x > 10 else cr_out)
            else:
                # Purple berry top filling with subtle berry sheen
                col = p_mid if (x + y) % 2 == 0 else p_lit
                if y == y_back + 1 and x < 18:
                    col = p_hi
                set_px(img, x, y, col)

    # Thin golden pastry lattice strips across top of purple pie slice so pastry + purple both read clearly
    bresenham_line(img, 11, 14, 15, 18, cr_hi)
    bresenham_line(img, 16, 15, 19, 18, cr_lit)
    set_px(img, 13, 15, p_spec)
    set_px(img, 17, 16, p_hi)

    # Thick crimped golden back-left crust of the pie slice: (6,12) -> (9,20), dropping down into tray
    for y_off in range(0, 5):
        bresenham_line(img, 6, 12 + y_off, 9, 19 + y_off, cr_mid if y_off > 1 else cr_hi)
    # Scalloped crimp highlights on top of crust collar
    for cx, cy, cc in [
        (7, 12, cr_top), (7, 13, cr_hi), (8, 14, cr_top),
        (8, 15, cr_hi), (9, 16, cr_top), (9, 17, cr_hi),
        (9, 18, cr_top), (10, 18, cr_lit),
    ]:
        set_px(img, cx, cy, cc)
    # Crust outer outline on left
    bresenham_line(img, 6, 12, 9, 19, cr_out)
    vline(img, 6, 12, 16, cr_out)
    set_px(img, 7, 11, cr_out)
    set_px(img, 8, 12, cr_out)
    set_px(img, 25, 17, p_out)

    # 4. Birchwood carrier left crust-end wall & low front lip (overlapping base of pie slice)
    # Left wall quad: (4,16) -> (8,24) dropping 4-5px
    for x in range(4, 9):
        y_top = int(round(lerp_y(x, 4, 16, 8, 24)))
        y_bot = y_top + 5
        for y in range(y_top, y_bot + 1):
            if x == 4 or y == y_bot:
                set_px(img, x, y, b_out)
            elif y == y_top:
                set_px(img, x, y, b_hi)
            elif y == y_top + 1:
                set_px(img, x, y, b_pale)
            else:
                set_px(img, x, y, b_lit if y < y_bot - 1 else b_mid)
    # Bark fleck on left wall
    set_px(img, 6, 22, b_bark)
    set_px(img, 7, 24, b_deep)

    # Long low front lip quad: (8,24) -> (28,18), 5px tall
    for x in range(8, 29):
        y_top = int(round(lerp_y(x, 8, 24, 28, 18)))
        y_bot = y_top + 5
        for y in range(y_top, y_bot + 1):
            if x == 28 or y == y_bot:
                set_px(img, x, y, b_out)
            elif y == y_top:
                # Top bevel rim of the low front lip
                set_px(img, x, y, b_hi if x < 16 else (b_pale if x < 23 else b_lit))
            elif x == 8:
                # Corner bevel where left wall meets front lip
                set_px(img, x, y, b_hi if y < y_bot - 1 else b_mid)
            else:
                # Shaded front face (darker toward right tip and bottom)
                if x < 15:
                    col = b_pale if y == y_top + 1 else (b_lit if y < y_bot - 1 else b_mid)
                elif x < 22:
                    col = b_lit if y == y_top + 1 else (b_mid if y < y_bot - 1 else b_shd)
                else:
                    col = b_mid if y == y_top + 1 else (b_shd if y < y_bot - 1 else b_deep)
                set_px(img, x, y, col)

    # Signature horizontal birch-bark lenticel dashes across the low front lip
    for lx, ly, lc in [
        (11, 25, b_bark), (12, 25, b_deep),
        (14, 26, b_deep), (15, 25, b_shd),
        (21, 22, b_bark), (22, 22, b_deep),
        (25, 21, b_bark),
    ]:
        set_px(img, lx, ly, lc)

    # Matching steel latch catch on the low front lip
    set_px(img, 18, 21, C["steel"][5])
    set_px(img, 19, 21, C["steel"][3])
    set_px(img, 18, 22, C["steel"][2])
    set_px(img, 19, 22, C["steel"][0])

    return img


def draw_hunters_folding_mirror():
    """
    32x32: A square polished-steel mirror stands open inside its leather
    traveling case, with the lid propped upright and a shallow brown
    compartment facing forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Hunter's brown leather ramp
    l_out = C["wood"][0]   # #1e1420
    l_dark = C["wood"][1]  # #33202a
    l_shd = C["wood"][2]   # #4a2e2c
    l_mid = C["wood"][3]   # #633f2e
    l_warm = C["wood"][4]  # #7e5536
    l_lit = C["wood"][5]   # #9b6f44
    l_hi = C["wood"][6]    # #b88c5c
    stitch_hi = C["cha"][6]  # #d0a068
    stitch_mid = C["cha"][5] # #b47a4c

    # Polished steel ramp
    s_out = C["steel"][0]  # #1c1c2c
    s_dark = C["steel"][1] # #30303f
    s_shd = C["steel"][2]  # #484a58
    s_mid = C["steel"][3]  # #646874
    s_lit = C["steel"][4]  # #848a92
    s_brt = C["steel"][5]  # #a8aeb0
    s_hi = C["steel"][6]   # #cdd2d0
    s_spec = C["coolwhite"][5]  # #eef2f2

    # Brass hardware accents
    br_dark = C["yellow"][1]  # #7a5420
    br_mid = C["yellow"][2]   # #aa8024
    br_lit = C["yellow"][3]   # #d4ac38
    br_hi = C["yellow"][4]    # #ecd060

    # Soft contact shadow beneath case
    sh_out = C["asphalt"][1]
    sh_in = C["asphalt"][0]
    rect(img, 5, 29, 26, 30, sh_out)
    rect(img, 6, 28, 25, 29, sh_in)
    vline(img, 27, 20, 29, sh_out)
    vline(img, 26, 20, 28, sh_in)

    # 1. Upright propped leather lid (x=6..25, y=2..18)
    # 3/4 visible top edge plane of upright lid (y=2..3)
    hline(img, 7, 24, 2, l_out)
    set_px(img, 6, 3, l_out)
    hline(img, 7, 16, 3, l_hi)
    hline(img, 17, 23, 3, l_lit)
    set_px(img, 24, 3, l_warm)
    set_px(img, 25, 3, l_out)

    # Upright lid outer outline & 3/4 right side depth wall (x=24..25)
    vline(img, 6, 4, 18, l_out)
    vline(img, 24, 4, 18, l_shd)
    vline(img, 24, 13, 18, l_dark)
    vline(img, 25, 4, 18, l_out)

    # Upright lid leather frame around mirror (x=7..23, y=4..18)
    rect(img, 7, 4, 23, 18, l_mid)
    hline(img, 7, 23, 4, l_warm)
    vline(img, 7, 4, 17, l_lit)
    vline(img, 23, 4, 17, l_shd)
    hline(img, 7, 23, 17, l_shd)
    hline(img, 7, 23, 18, l_dark)

    # Fine saddle stitching on upright leather frame
    for sx in [9, 12, 15, 18, 21]:
        set_px(img, sx, 4, stitch_hi if sx < 18 else stitch_mid)
    for sy in [6, 9, 12, 15]:
        set_px(img, 7, sy, stitch_hi)
        set_px(img, 23, sy, l_lit)

    # 2. Square polished-steel mirror recessed inside lid (x=8..22, y=5..16 -> 15x12 foreshortened square)
    # Steel outer outline / recess bevel
    rect(img, 8, 5, 22, 16, s_out)

    # Polished steel reflective surface (x=9..21, y=6..15 -> 13x10 inner plate)
    for y in range(6, 16):
        for x in range(9, 22):
            d = x + y
            # Brushed metallic gradient + crisp diagonal mirror reflection bands
            if d == 19:
                col = s_spec
            elif d in (18, 20):
                col = s_hi
            elif d == 24:
                col = s_hi
            elif d in (17, 21, 23):
                col = s_brt
            elif x + (y - 6) < 22:
                col = s_lit
            elif x + (y - 6) < 26:
                col = s_mid
            else:
                col = s_shd
            set_px(img, x, y, col)

    # Cast shadow under top/left leather bezel & bright inner metallic rim on bottom/right
    hline(img, 9, 21, 6, s_dark)
    vline(img, 9, 6, 15, s_dark)
    hline(img, 10, 21, 15, s_brt)
    vline(img, 21, 7, 15, s_lit)
    set_px(img, 21, 15, s_hi)

    # Leather corner mounting tabs with tiny brass rivets holding the square steel mirror
    for cx, cy, rivet in [(8, 5, br_hi), (22, 5, br_lit), (8, 16, br_lit), (22, 16, br_mid)]:
        set_px(img, cx, cy, l_warm)
    set_px(img, 9, 6, br_hi)
    set_px(img, 21, 6, br_lit)
    set_px(img, 9, 15, br_lit)
    set_px(img, 21, 15, br_mid)

    # 3. Side leather gusset prop straps holding the lid upright
    # Left prop strap
    bresenham_line(img, 6, 13, 4, 18, l_out)
    bresenham_line(img, 6, 14, 5, 18, l_lit)
    bresenham_line(img, 6, 15, 5, 19, l_warm)
    set_px(img, 5, 18, br_hi)
    # Right prop strap
    bresenham_line(img, 25, 13, 26, 18, l_shd)
    bresenham_line(img, 25, 12, 27, 18, l_out)
    set_px(img, 25, 18, br_mid)

    # 4. Shallow brown compartment facing forward (y=18..28, x=4..26)
    # 3/4 top plane of shallow tray (y=18..24)
    rect(img, 4, 18, 25, 24, l_warm)
    vline(img, 4, 18, 28, l_out)
    vline(img, 26, 18, 27, l_out)
    vline(img, 25, 19, 27, l_dark)

    # Left & right thick leather tray rims seen from above
    for y in range(18, 24):
        set_px(img, 5, y, l_hi if y < 23 else l_lit)
        set_px(img, 6, y, l_lit)
        set_px(img, 23, y, l_warm)
        set_px(img, 24, y, l_mid)

    # Recessed shallow brown compartment interior (x=7..22, y=19..22)
    soil_shd = C["soil"][1]   # #44282a
    soil_mid = C["soil"][2]   # #604034
    soil_warm = C["soil"][3]  # #7e5c44
    soil_lit = C["soil"][4]   # #9c7a5a

    rect(img, 7, 19, 22, 22, soil_warm)
    # Inner back & left wall shadows to give clear shallow depth
    hline(img, 7, 22, 18, l_out)
    hline(img, 7, 22, 19, l_dark)
    vline(img, 7, 19, 22, soil_shd)
    hline(img, 8, 22, 20, soil_mid)
    # Subtle suede lining highlights on compartment floor
    hline(img, 9, 14, 21, soil_warm)
    hline(img, 10, 13, 22, soil_lit)
    hline(img, 17, 21, 22, soil_warm)

    # Center brown leather compartment divider ridge inside tray (x=15, y=19..22)
    vline(img, 15, 19, 22, l_lit)
    set_px(img, 15, 19, l_warm)
    vline(img, 16, 20, 22, l_dark)

    # Inner front wall top shadow & brightly lit front leather rim (y=23..24)
    hline(img, 7, 22, 23, l_shd)
    hline(img, 5, 16, 24, l_hi)
    hline(img, 17, 24, 24, l_lit)
    for sx in [6, 9, 12, 18, 21, 23]:
        set_px(img, sx, 24, stitch_hi if sx < 17 else stitch_mid)

    # Front vertical face of shallow brown compartment (y=25..28, x=4..25)
    hline(img, 5, 24, 25, l_warm)
    hline(img, 5, 24, 26, l_mid)
    hline(img, 5, 18, 27, l_shd)
    hline(img, 19, 24, 27, l_dark)
    hline(img, 5, 25, 28, l_out)

    # Subtle leather border crease & stitches on front face
    for sx in [6, 8, 10, 19, 21, 23]:
        set_px(img, sx, 25, l_lit if sx < 15 else l_warm)
    vline(img, 5, 25, 27, l_lit)

    # Brass snap clasp centered on the front face of the compartment (x=13..16, y=24..27)
    rect(img, 13, 25, 16, 27, l_out)
    set_px(img, 14, 24, br_hi)
    set_px(img, 15, 24, br_lit)
    set_px(img, 14, 25, br_hi)
    set_px(img, 15, 25, br_mid)
    set_px(img, 14, 26, br_lit)
    set_px(img, 15, 26, br_dark)

    return img


def draw_wool_lined_handwarmer():
    """
    32x16: A barrel-shaped russet hand muff lies on the floor with cream wool
    spilling from both ends and a wide stitched leather patch across the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Russet barrel body ramp (aka)
    r_out = C["aka"][0]   # #2b1430
    r_deep = C["aka"][1]  # #4a1c34
    r_dark = C["aka"][2]  # #6e2a36
    r_mid = C["aka"][3]   # #8e3c38
    r_warm = C["aka"][4]  # #ac5640
    r_lit = C["aka"][5]   # #c87850
    r_hi = C["aka"][6]    # #e0a070

    # Stitched dark saddle-leather patch ramp (wood)
    p_out = C["wood"][0]  # #1e1420
    p_deep = C["wood"][1] # #33202a
    p_shd = C["wood"][2]  # #4a2e2c
    p_mid = C["wood"][3]  # #633f2e
    p_lit = C["wood"][4]  # #7e5536
    p_hi = C["wood"][5]   # #9b6f44

    # Cream wool ramp
    w_out = C["cream"][0] # #5e4f5c
    w_deep = C["cream"][1]# #857466
    w_shd = C["cream"][2] # #ab9a78
    w_mid = C["cream"][3] # #cdbd92
    w_lit = C["cream"][4] # #e4d6a8
    w_brt = C["cream"][5] # #f2e8c4
    w_hi = C["cream"][6]  # #faf3dc

    # Soft floor contact shadow (y=13..15)
    sh_out = C["asphalt"][1]
    sh_in = C["asphalt"][0]
    hline(img, 3, 28, 15, sh_out)
    hline(img, 2, 29, 14, sh_out)
    hline(img, 4, 27, 14, sh_in)
    hline(img, 6, 25, 13, sh_in)

    # 1. Cream wool spilling from BOTH ends onto the floor (x=1..7 and x=24..30)
    # Left wool spill silhouette & fluffy puffs
    left_wool_rows = {
        3: (4, 6),
        4: (3, 7),
        5: (2, 7),
        6: (2, 7),
        7: (1, 7),
        8: (1, 7),
        9: (1, 7),
        10: (1, 7),
        11: (1, 7),
        12: (2, 7),
        13: (3, 6),
    }
    for y, (x1, x2) in left_wool_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x1
                or (y == 3)
                or (y == 13)
                or (y - 1 in left_wool_rows and x < left_wool_rows[y - 1][0])
                or (y + 1 in left_wool_rows and x < left_wool_rows[y + 1][0])
            )
            if is_border and x < 7:
                set_px(img, x, y, w_out)
            elif y <= 5:
                set_px(img, x, y, w_hi if x <= 5 else w_brt)
            elif y <= 8:
                set_px(img, x, y, w_hi if x <= 3 else w_brt)
            elif y <= 10:
                set_px(img, x, y, w_brt if x <= 3 else w_lit)
            else:
                set_px(img, x, y, w_mid if y == 11 else w_shd)

    # Fluffy tuft contours & cozy inner hand-opening dimple on left wool spill
    for wx, wy, wc in [
        (4, 4, w_hi), (5, 4, w_hi), (3, 6, w_hi), (2, 7, w_hi),
        (4, 6, w_mid), (5, 7, w_deep), (6, 8, w_deep), (5, 8, w_shd),
        (3, 9, w_hi), (4, 9, w_brt), (2, 10, w_lit), (4, 11, w_brt),
        (5, 10, w_mid), (5, 12, w_shd), (6, 11, w_mid),
    ]:
        set_px(img, wx, wy, wc)

    # Right wool spill silhouette & fluffy puffs
    right_wool_rows = {
        3: (25, 27),
        4: (24, 28),
        5: (24, 29),
        6: (24, 29),
        7: (24, 30),
        8: (24, 30),
        9: (24, 30),
        10: (24, 30),
        11: (24, 30),
        12: (24, 29),
        13: (25, 28),
    }
    for y, (x1, x2) in right_wool_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x2
                or (y == 3)
                or (y == 13)
                or (y - 1 in right_wool_rows and x > right_wool_rows[y - 1][1])
                or (y + 1 in right_wool_rows and x > right_wool_rows[y + 1][1])
            )
            if is_border and x > 24:
                set_px(img, x, y, w_out)
            elif y <= 5:
                set_px(img, x, y, w_hi if x <= 26 else w_brt)
            elif y <= 8:
                set_px(img, x, y, w_brt if x <= 27 else w_lit)
            elif y <= 10:
                set_px(img, x, y, w_lit if x <= 27 else w_mid)
            else:
                set_px(img, x, y, w_shd if y == 11 else w_deep)

    # Fluffy tuft contours & inner cuff shadow on right wool spill
    for wx, wy, wc in [
        (26, 4, w_hi), (27, 5, w_brt), (28, 7, w_brt), (27, 7, w_hi),
        (25, 7, w_deep), (26, 8, w_shd), (25, 8, w_deep),
        (27, 9, w_brt), (28, 9, w_lit), (26, 10, w_brt), (27, 11, w_mid),
        (29, 10, w_shd), (26, 12, w_shd),
    ]:
        set_px(img, wx, wy, wc)

    # 2. Barrel-shaped russet hand muff body (x=6..25, y=1..13)
    # Swells plumply in the center (y=1..13) and tapers toward both cuffs (y=3..12)
    for x in range(6, 26):
        if 11 <= x <= 20:
            yt, yb = 1, 13
        elif 8 <= x <= 23:
            yt, yb = 2, 13 if 9 <= x <= 22 else 12
        else:
            yt, yb = 3, 12

        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                set_px(img, x, y, r_out)
            elif x in (6, 25):
                # Curved cuff rim arching over the spilling wool
                if y <= 5:
                    set_px(img, x, y, r_out if x == 25 and y == 3 else r_dark)
                elif y <= 9:
                    # Allow a tuft of wool to billow out past the middle-front of the cuff opening
                    if (x == 6 and y in (7, 8, 9)) or (x == 25 and y in (7, 8, 9)):
                        continue
                    set_px(img, x, y, r_out)
                else:
                    set_px(img, x, y, r_out)
            else:
                # 3/4 top-down cylindrical barrel shading (top plane y=2..5 brightly lit from top-left)
                right_falloff = 1 if x >= 21 else 0
                if y == yt + 1:
                    col = r_hi if (x <= 17 and not right_falloff) else r_lit
                elif y <= 4:
                    col = r_hi if (9 <= x <= 15 and y == 3) else (r_lit if not right_falloff else r_warm)
                elif y <= 6:
                    col = r_warm if not right_falloff else r_mid
                elif y <= 9:
                    col = r_mid if not right_falloff else r_dark
                elif y <= 11:
                    col = r_dark if not right_falloff else r_deep
                else:
                    col = r_deep
                set_px(img, x, y, col)

    # Gathered fabric folds near left and right barrel cuffs
    vline(img, 7, 4, 10, r_warm)
    set_px(img, 7, 4, r_lit)
    set_px(img, 8, 10, r_deep)
    set_px(img, 9, 7, r_lit)
    vline(img, 24, 4, 10, r_dark)
    set_px(img, 23, 10, r_deep)

    # 3. Wide stitched dark-brown leather patch across the front (x=10..21, y=4..12)
    # Note: y=1..3 above the patch remains visible russet top plane for strict 3/4 view!
    for x in range(10, 22):
        # Slight barrel curve along top and bottom seams of the wide patch
        pt = 5 if x in (10, 21) else 4
        pb = 11 if x in (10, 21) else 12
        for y in range(pt, pb + 1):
            if y == pt or y == pb or x in (10, 21):
                set_px(img, x, y, p_out)
            elif y == pt + 1:
                set_px(img, x, y, p_hi if x <= 16 else p_lit)
            elif y <= 7:
                set_px(img, x, y, p_lit if x <= 17 else p_mid)
            elif y <= 9:
                set_px(img, x, y, p_mid if x <= 17 else p_shd)
            else:
                set_px(img, x, y, p_shd if x <= 16 else p_deep)

    # Crisp cream-tan perimeter stitching around the wide front leather patch
    for sx in [12, 14, 16, 18, 20]:
        set_px(img, sx, 5, w_brt if sx <= 16 else w_lit)
        set_px(img, sx, 11, w_mid if sx <= 16 else w_shd)
    for sy in [7, 9]:
        set_px(img, 11, sy, w_lit)
        set_px(img, 20, sy, w_mid)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trail-pie-safe", (32, 32), draw_trail_pie_safe()),
        ("fa-hunters-folding-mirror", (32, 32), draw_hunters_folding_mirror()),
        ("fa-wool-lined-handwarmer", (32, 16), draw_wool_lined_handwarmer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()