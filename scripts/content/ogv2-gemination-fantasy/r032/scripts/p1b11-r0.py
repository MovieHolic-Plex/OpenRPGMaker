import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def put_many(img, coords, col):
    for x, y in coords:
        px(img, x, y, col)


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


def put_row(img, x0, y, cols):
    for i, col in enumerate(cols):
        if col is not None:
            px(img, x0 + i, y, col)


def outline_4n(layer, outline_col):
    w, h = layer.size
    src = layer.load()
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
        src[x, y] = outline_col


def stamp(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_hamper_figs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cha = PAL["cha"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    roof = PAL["rooftile"]
    pnk = PAL["pink"]
    wht = PAL["white"]
    crm = PAL["cream"]
    red = PAL["red"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow under hamper
    hline(img, 8, 23, 15, asp[0])
    put_many(img, [(6, 15), (7, 15), (24, 15), (25, 15), (5, 14), (26, 14)], asp[1])

    # Layer 1: Shallow woven wicker hamper (3/4 oval opening + front woven wall)
    basket = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(basket)
    bdraw.polygon([(6, 5), (25, 5), (28, 7), (28, 11), (26, 13), (5, 13), (3, 11), (3, 7)], fill=cha[1])

    # Left & right curved rim thickness (lit from top-left)
    put_many(basket, [(4, 6), (3, 8), (3, 9)], cha[6])
    put_many(basket, [(3, 7), (4, 10)], cha[7])
    put_many(basket, [(4, 7), (4, 8), (3, 10)], cha[5])
    put_many(basket, [(4, 9)], cha[4])
    put_many(basket, [(27, 6), (28, 7), (28, 8), (27, 10)], cha[4])
    put_many(basket, [(27, 7), (27, 8), (28, 9), (28, 10)], cha[3])
    put_many(basket, [(27, 9)], cha[2])

    # Braided front rim across y=10..11
    put_row(basket, 4, 10, [cha[6], cha[7], cha[5]])
    put_row(basket, 25, 10, [cha[4], cha[3], cha[4]])
    for x in range(4, 28):
        if x < 12:
            col = cha[7] if x % 3 == 0 else (cha[6] if x % 3 == 1 else cha[4])
        elif x < 21:
            col = cha[6] if x % 3 == 0 else (cha[5] if x % 3 == 1 else cha[3])
        else:
            col = cha[5] if x % 3 == 0 else (cha[4] if x % 3 == 1 else cha[2])
        px(basket, x, 11, col)

    # Staggered wicker weave on shallow front wall (y=12..13)
    for x in range(4, 28):
        even = ((x // 2) % 2 == 0)
        if x < 12:
            c12 = cha[5] if even else cha[3]
        elif x < 21:
            c12 = cha[4] if even else cha[2]
        else:
            c12 = cha[3] if even else cha[1]
        px(basket, x, 12, c12)
    for x in range(6, 26):
        even = (((x + 1) // 2) % 2 == 0)
        if x < 12:
            c13 = cha[4] if even else cha[2]
        elif x < 21:
            c13 = cha[3] if even else cha[2]
        else:
            c13 = cha[2] if even else cha[1]
        px(basket, x, 13, c13)

    outline_4n(basket, cha[0])
    stamp(img, basket)

    # Layer 2: Broad fig leaves lining the basket and spilling over the rim
    leaves = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Left leaf lobe
    put_row(leaves, 4, 5, [fol[4], fol[5], fol[4], fol[3]])
    put_row(leaves, 2, 6, [fol[5], fol[6], fol[5], fol[4], fol[4], fol[3], fol[2]])
    put_row(leaves, 2, 7, [fol[4], fol[5], fol[6], fol[5], fol[4], fol[3], fol[2]])
    put_row(leaves, 3, 8, [fol[3], fol[4], fol[5], fol[4], fol[3], fol[2]])
    put_row(leaves, 4, 9, [fol[3], fol[4], fol[4], fol[3], fol[3], fol[2]])
    put_row(leaves, 7, 10, [fol[4], fol[3]])
    # Back leaf tips
    put_row(leaves, 10, 3, [fol[4], fol[5]])
    put_row(leaves, 9, 4, [fol[3], fol[4], fol[4], fol[3]])
    put_row(leaves, 20, 3, [fol[4], fol[3]])
    put_row(leaves, 19, 4, [fol[3], fol[4], fol[3], fol[2]])
    # Right leaf lobe
    put_row(leaves, 24, 5, [fol[3], fol[4], fol[4], fol[3]])
    put_row(leaves, 24, 6, [fol[2], fol[3], fol[4], fol[5], fol[4], fol[3]])
    put_row(leaves, 24, 7, [fol[2], fol[3], fol[4], fol[4], fol[3], fol[2]])
    put_row(leaves, 23, 8, [fol[2], fol[3], fol[3], fol[4], fol[3], fol[2]])
    put_row(leaves, 22, 9, [fol[2], fol[3], fol[4], fol[3], fol[2]])
    put_row(leaves, 23, 10, [fol[3], fol[2]])
    outline_4n(leaves, fol[0])
    stamp(img, leaves)

    # Purple skin ramp colours
    p0 = ink[0]
    p1 = ink[1]
    p2 = roof[1]
    p3 = pnk[1]
    p4 = pnk[2]
    p5 = wht[1]

    # Layer 3a: Plump whole fig 1 (back-center)
    fig_back = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    put_row(fig_back, 14, 2, [p4, p3, p2])
    put_row(fig_back, 13, 3, [p4, p5, p4, p3, p2])
    put_row(fig_back, 12, 4, [p3, p4, p4, p3, p2, p2, p1])
    put_row(fig_back, 12, 5, [p3, p4, p3, p3, p2, p1, p1])
    put_row(fig_back, 12, 6, [p2, p3, p2, p2, p1, p1, p1])
    put_row(fig_back, 13, 7, [p2, p2, p1, p1, p1])
    outline_4n(fig_back, p0)
    px(fig_back, 14, 0, fol[5])
    px(fig_back, 15, 0, fol[4])
    px(fig_back, 15, 1, fol[3])
    stamp(img, fig_back)

    # Layer 3b: Plump whole fig 2 (left)
    fig_left = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    put_row(fig_left, 6, 3, [p4, p3, p3, p2])
    put_row(fig_left, 6, 4, [p4, p5, p4, p3, p2])
    put_row(fig_left, 5, 5, [p3, p4, p5, p4, p3, p2, p1])
    put_row(fig_left, 5, 6, [p3, p4, p4, p3, p3, p2, p1])
    put_row(fig_left, 5, 7, [p2, p3, p3, p3, p2, p1, p1])
    put_row(fig_left, 5, 8, [p2, p2, p2, p2, p1, p1, p1])
    put_row(fig_left, 6, 9, [p1, p2, p1, p1, p1])
    outline_4n(fig_left, p0)
    px(fig_left, 6, 1, fol[5])
    px(fig_left, 7, 1, fol[3])
    px(fig_left, 7, 2, fol[4])
    stamp(img, fig_left)

    # Layer 3c: Plump whole fig 3 (right)
    fig_right = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    put_row(fig_right, 22, 3, [p4, p3, p3, p2])
    put_row(fig_right, 21, 4, [p4, p5, p3, p2, p2])
    put_row(fig_right, 20, 5, [p3, p4, p4, p3, p2, p2, p1])
    put_row(fig_right, 20, 6, [p3, p4, p3, p3, p2, p1, p1])
    put_row(fig_right, 20, 7, [p2, p3, p3, p2, p2, p1, p1])
    put_row(fig_right, 20, 8, [p2, p2, p2, p1, p1, p1, p1])
    put_row(fig_right, 21, 9, [p1, p1, p1, p1, p1])
    outline_4n(fig_right, p0)
    px(fig_right, 24, 1, fol[4])
    px(fig_right, 25, 1, fol[5])
    px(fig_right, 24, 2, fol[3])
    stamp(img, fig_right)

    # Layer 4: Split half fig at the front showing a broad pink center
    fig_half = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    pt1 = crm[5]
    pt2 = pnk[5]
    pk4 = pnk[4]
    pk3 = pnk[3]
    pk2 = pnk[2]
    pk1 = pnk[1]
    cor = red[2]
    sed = crm[4]

    put_row(fig_half, 11, 6, [pt1, pt2, pt1])
    put_row(fig_half, 12, 7, [pt2, pk4, pt2, pt1, pt1, pt2, pt2])
    put_row(fig_half, 12, 8, [pt1, pk3, pk2, sed, cor, pk3, pk4, pt2])
    put_row(fig_half, 12, 9, [pt2, pk4, cor, pk1, sed, cor, pk3, pt1])
    put_row(fig_half, 12, 10, [p2, pt2, pk3, pk2, pk2, sed, pk4, pt2])
    put_row(fig_half, 13, 11, [p2, pt1, pt2, pt2, pt1, p2, p1])
    put_row(fig_half, 14, 12, [p2, p1, p1, p1, p1])
    outline_4n(fig_half, p0)
    px(fig_half, 10, 5, fol[4])
    px(fig_half, 11, 5, fol[2])
    stamp(img, fig_half)

    # Subtle shadow cast by front halved fig onto wicker wall
    px(img, 19, 13, cha[1])
    px(img, 13, 13, cha[2])

    return img


def draw_block_tea_cakes():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    strw = PAL["straw"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    crm = PAL["cream"]
    aka = PAL["aka"]
    asp = PAL["asphalt"]

    # Contact shadow under bamboo board
    hline(img, 3, 27, 15, asp[0])
    put_many(img, [(2, 15), (28, 15), (1, 14), (29, 14)], asp[1])

    # Layer 1: Bamboo board in strict 3/4 top-down view (top plane y=5..11, front face y=12..13)
    board = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(board)
    bdraw.rectangle([2, 5, 28, 13], fill=strw[3])

    # Top plane slats (y=5..11)
    hline(board, 2, 15, 5, strw[5])
    hline(board, 16, 28, 5, strw[4])
    hline(board, 2, 21, 6, strw[4])
    hline(board, 22, 28, 6, strw[3])
    px(board, 9, 5, strw[3])
    px(board, 9, 6, strw[2])
    px(board, 8, 6, strw[5])
    px(board, 23, 5, strw[2])
    px(board, 23, 6, strw[2])

    hline(board, 2, 28, 7, strw[2])
    put_many(board, [(6, 7), (15, 7), (25, 7)], strw[1])

    hline(board, 2, 18, 8, strw[4])
    hline(board, 19, 28, 8, strw[3])
    hline(board, 2, 14, 9, strw[4])
    hline(board, 15, 28, 9, strw[3])
    px(board, 5, 8, strw[2])
    px(board, 5, 9, strw[2])
    px(board, 6, 8, strw[5])
    px(board, 20, 8, strw[2])
    px(board, 20, 9, strw[1])

    hline(board, 2, 28, 10, strw[2])
    put_many(board, [(10, 10), (21, 10)], strw[1])

    hline(board, 2, 8, 11, strw[5])
    hline(board, 9, 17, 11, strw[4])
    hline(board, 18, 28, 11, strw[3])

    # Front thickness of bamboo board (segmented cut bamboo pole ends, y=12..13)
    hline(board, 2, 28, 12, strw[2])
    for seg_x in (3, 8, 14, 20, 26):
        hline(board, seg_x, min(28, seg_x + 2), 12, strw[3])
    for joint_x in (6, 12, 18, 24):
        px(board, joint_x, 12, strw[1])
        px(board, joint_x, 13, strw[0])
    hline(board, 2, 28, 13, strw[1])
    for pith_x in (4, 9, 15, 21, 27):
        px(board, pith_x, 13, strw[0])

    outline_4n(board, strw[0])
    stamp(img, board)

    # Layer 2: First flattened dark pressed tea cake (left, x=3..15, y=2..10)
    cake1 = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    put_row(cake1, 6, 3, [dw[4], dw[5], dw[4], dw[4], dw[3], dw[3], dw[3]])
    put_row(cake1, 4, 4, [dw[5], dw[4], wd[3], dw[3], dw[4], dw[3], dw[2], dw[3], dw[3], dw[2], dw[2]])
    put_row(cake1, 4, 5, [dw[4], dw[3], dw[4], dw[3], dw[1], dw[2], dw[4], dw[3], wd[3], dw[3], dw[2]])
    put_row(cake1, 4, 6, [dw[4], dw[3], dw[2], dw[3], dw[3], dw[4], dw[3], dw[2], dw[3], dw[2], dw[2]])
    put_row(cake1, 5, 7, [dw[3], dw[4], dw[3], dw[3], dw[4], dw[3], dw[3], dw[2], dw[2]])
    # 2px dark front compressed face
    put_row(cake1, 4, 8, [dw[2], dw[2], dw[1], dw[2], dw[1], dw[2], dw[2], dw[1], dw[1], dw[1], dw[1]])
    put_row(cake1, 6, 9, [dw[1], dw[1], dw[2], dw[1], dw[1], dw[1], dw[1]])
    outline_4n(cake1, dw[0])
    stamp(img, cake1)
    hline(img, 5, 11, 11, strw[2])

    # Layer 3: Peeled cream paper wrapper - back/side pointed flaps (Flap 1 top-right & Flap 2 right)
    flaps_back = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Flap 1: Top-right pointed flap tapering to sharp point at (27,1) -> outlined tip at (28,1)/(27,0)
    px(flaps_back, 27, 1, crm[6])
    put_row(flaps_back, 25, 2, [crm[6], crm[5], crm[4]])
    put_row(flaps_back, 22, 3, [crm[6], crm[5], crm[5], crm[4], crm[4]])
    put_row(flaps_back, 20, 4, [crm[5], crm[5], crm[4], crm[4], crm[3]])
    put_row(flaps_back, 20, 5, [crm[4], crm[4], crm[3], crm[3]])

    # Flap 2: Right-front pointed flap tapering out past board edge to sharp tip at (29,10) -> outlined (30,10)
    px(flaps_back, 25, 6, crm[5])
    put_row(flaps_back, 24, 7, [crm[6], crm[5], crm[4]])
    put_row(flaps_back, 23, 8, [crm[6], crm[5], crm[5], crm[4]])
    put_row(flaps_back, 23, 9, [crm[5], crm[5], crm[4], crm[4], crm[4], crm[3]])
    put_row(flaps_back, 23, 10, [crm[4], crm[4], crm[3], crm[3], crm[3], crm[4], crm[5]])
    put_row(flaps_back, 26, 11, [crm[3], crm[3], crm[4]])
    outline_4n(flaps_back, crm[0])
    stamp(img, flaps_back)

    # Layer 4: Second overlapping flattened dark pressed tea cake (right, x=12..24, y=3..11)
    cake2 = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    put_row(cake2, 15, 4, [dw[4], dw[5], dw[4], dw[4], dw[3], dw[3], dw[3]])
    put_row(cake2, 13, 5, [dw[5], dw[4], dw[4], dw[3], wd[3], dw[3], dw[2], dw[3], dw[3], dw[2], dw[2]])
    put_row(cake2, 13, 6, [dw[4], dw[3], dw[4], dw[3], dw[1], dw[2], dw[4], dw[3], dw[2], dw[3], dw[2]])
    put_row(cake2, 13, 7, [dw[4], dw[3], wd[3], dw[3], dw[3], dw[4], dw[3], dw[2], dw[3], dw[2], dw[2]])
    put_row(cake2, 14, 8, [dw[3], dw[4], dw[3], dw[3], dw[4], dw[3], dw[3], dw[2], dw[2]])
    put_row(cake2, 13, 9, [dw[2], dw[2], dw[1], dw[2], dw[1], dw[2], dw[2], dw[1], dw[1], dw[1], dw[1]])
    put_row(cake2, 15, 10, [dw[1], dw[1], dw[2], dw[1], dw[1], dw[1], dw[1]])
    outline_4n(cake2, dw[0])
    stamp(img, cake2)

    # Layer 5: Connected folded-over cream collar + Flap 3 (front-bottom pointed flap)
    flap_front = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Continuous crease curling around right & front edge of Cake 2 linking all 3 flaps
    px(flap_front, 23, 5, crm[5])
    put_row(flap_front, 23, 6, [crm[6], crm[5]])
    put_row(flap_front, 23, 7, [crm[6], crm[5]])
    put_row(flap_front, 22, 8, [crm[6], crm[5], crm[5]])
    put_row(flap_front, 16, 9, [crm[6], crm[6], crm[5], crm[5], crm[5], crm[6], crm[5], crm[4]])
    put_row(flap_front, 16, 10, [crm[5], crm[6], crm[5], crm[5], crm[4], crm[4], crm[4]])
    put_row(flap_front, 16, 11, [crm[5], crm[5], crm[4], crm[4], crm[4], crm[3]])
    put_row(flap_front, 17, 12, [crm[4], aka[3], crm[4], crm[3]])
    put_row(flap_front, 17, 13, [crm[4], crm[4], crm[3], crm[3]])
    put_row(flap_front, 18, 14, [crm[4], crm[3]])
    outline_4n(flap_front, crm[0])
    # Re-open crisp paper flow into Flap 1 & Flap 2 so wrapper reads as one continuous sheet
    put_row(flap_front, 24, 6, [crm[5], crm[4]])
    put_row(flap_front, 24, 7, [crm[5], crm[5], crm[4]])
    put_row(flap_front, 24, 8, [crm[5], crm[5], crm[4], crm[3]])
    put_row(flap_front, 23, 9, [crm[5], crm[4], crm[4], crm[3]])
    put_row(flap_front, 23, 10, [crm[4], crm[3], crm[3]])
    px(flap_front, 22, 4, crm[5])
    px(flap_front, 23, 4, crm[4])
    stamp(img, flap_front)

    return img


def build_rain_cape(img, cx, variant):
    yel = PAL["yellow"]
    strw = PAL["straw"]
    cha = PAL["cha"]

    # Subtle back-draped layer behind top rail on left & right of neck roll
    back_flap = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    put_many(back_flap, [(cx - 5, 4), (cx - 6, 5), (cx + 5, 4), (cx + 6, 5)], yel[1])
    outline_4n(back_flap, yel[0])
    stamp(img, back_flap)

    # Tier 1 (Bottom): Lower rush skirt & staggered bottom fringes nearly brushing the feet
    if variant == 0:
        # Left cape (cx=14): left side dx=-6..-2 sits right above left trestle foot (y=27..30)
        bot_ends = {
            -6: 25, -5: 26, -4: 25, -3: 26, -2: 25,
            -1: 27, 0: 26, 1: 27, 2: 26, 3: 27, 4: 25, 5: 27, 6: 26,
        }
    else:
        # Right cape (cx=33): right side dx=+2..+6 sits right above right trestle foot (y=27..30)
        bot_ends = {
            -6: 26, -5: 27, -4: 25, -3: 27, -2: 26, -1: 27, 0: 25, 1: 27,
            2: 25, 3: 26, 4: 25, 5: 26, 6: 25,
        }

    tier_bot = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    for dx in range(-6, 7):
        x = cx + dx
        y_start = 21 if abs(dx) == 6 else 20
        y_end = bot_ends[dx]
        for y in range(y_start, y_end + 1):
            if y <= 21:
                col = yel[1] if dx >= 0 else yel[2]
            elif dx == 0:
                col = yel[1]
            elif dx < 0:
                if dx in (-5, -3) and y < y_end:
                    col = yel[4] if (y + dx) % 3 != 0 else yel[5]
                elif dx == -2 and y % 2 == 0:
                    col = strw[4]
                else:
                    col = yel[3] if (dx + y) % 2 == 0 else yel[2]
            else:
                if dx in (1, 3) and y < y_end:
                    col = yel[3] if y % 2 == 0 else yel[2]
                else:
                    col = yel[2] if (dx == 2 and y < 25) else yel[1]
            px(tier_bot, x, y, col)
    outline_4n(tier_bot, yel[0])
    stamp(img, tier_bot)

    # Tier 2 (Middle): Layered rush body & staggered mid-fringes (y=13..20)
    if variant == 0:
        mid_ends = {-6: 18, -5: 19, -4: 18, -3: 19, -2: 19, -1: 18, 0: 17, 1: 19, 2: 18, 3: 19, 4: 18, 5: 19, 6: 18}
    else:
        mid_ends = {-6: 18, -5: 18, -4: 19, -3: 18, -2: 19, -1: 19, 0: 17, 1: 18, 2: 19, 3: 18, 4: 19, 5: 18, 6: 18}

    tier_mid = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    for dx in range(-6, 7):
        x = cx + dx
        y_start = 15 if abs(dx) == 6 else 13
        y_end = mid_ends[dx]
        for y in range(y_start, y_end + 1):
            if y <= 14:
                col = yel[1] if dx >= 0 else yel[2]
            elif dx == 0:
                col = yel[1]
            elif dx < 0:
                if dx in (-4, -2):
                    col = yel[4] if y < y_end else yel[3]
                elif dx == -5 and y == 16:
                    col = yel[5]
                else:
                    col = yel[3]
            else:
                if dx <= 2:
                    col = yel[3] if y == 16 else yel[2]
                elif dx <= 4:
                    col = yel[2] if y < 18 else yel[1]
                else:
                    col = yel[1]
            px(tier_mid, x, y, col)
    outline_4n(tier_mid, yel[0])
    stamp(img, tier_mid)

    # Tier 3 (Top): Rolled drape over rail + broad 3/4 top-sloping triangular shoulders (19px wide!)
    top_tier = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    half_widths = {3: 3, 4: 4, 5: 5, 6: 6, 7: 6, 8: 7, 9: 8, 10: 8}
    for y, hw in half_widths.items():
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if y == 3:
                # Top-facing rolled crest over the rail
                col = yel[5] if dx <= -1 else (yel[4] if dx <= 1 else yel[3])
            elif y in (4, 5) and -3 <= dx <= 3:
                # Woven bark/rush neck collar wrapping over the top curve
                if dx == 0 and y == 5:
                    col = cha[1]
                elif (dx + y + variant) % 2 == 0:
                    col = cha[5] if dx <= 0 else cha[4]
                else:
                    col = cha[3] if dx <= 0 else cha[2]
            else:
                # Broad 3/4 sloping triangular shoulder mantle
                if dx == 0:
                    col = cha[4] if y in (7, 10) else yel[1]
                elif dx == -1 and y in (7, 10):
                    col = cha[6]
                elif dx == 1 and y in (7, 10):
                    col = cha[2]
                elif dx < 0:
                    # Sunlit top-left triangular shoulder plane with radial rush highlights
                    diag = dx + (y - 5)
                    if diag in (-2, 1) and y <= 10:
                        col = yel[5]
                    elif dx == -hw and y >= 9:
                        col = yel[3]
                    elif (dx * 2 + y) % 4 == 0:
                        col = yel[3]
                    else:
                        col = yel[4]
                else:
                    # Shaded right slope of triangular shoulder mantle
                    if dx <= 2:
                        col = yel[3] if (dx + y) % 2 == 0 else yel[2]
                    elif dx <= 5:
                        col = yel[2] if (dx + y) % 3 != 0 else yel[1]
                    else:
                        col = yel[1]
            px(top_tier, x, y, col)

    # Staggered shoulder-mantle fringe across full broad width dx=-8..+8 (19px with outline)
    if variant == 0:
        sh_ends = {
            -8: 11, -7: 12, -6: 11, -5: 13, -4: 12, -3: 13, -2: 12, -1: 12,
            0: 11, 1: 12, 2: 13, 3: 12, 4: 13, 5: 12, 6: 12, 7: 11, 8: 11,
        }
    else:
        sh_ends = {
            -8: 11, -7: 11, -6: 12, -5: 12, -4: 13, -3: 12, -2: 13, -1: 12,
            0: 11, 1: 12, 2: 12, 3: 13, 4: 12, 5: 13, 6: 11, 7: 12, 8: 11,
        }

    for dx in range(-8, 9):
        x = cx + dx
        for y in range(11, sh_ends[dx] + 1):
            if dx == 0:
                col = yel[1]
            elif dx < 0:
                col = yel[4] if (dx in (-6, -3, -1) and y == 11) else yel[3]
            else:
                col = yel[2] if dx <= 4 else yel[1]
            px(top_tier, x, y, col)

    outline_4n(top_tier, yel[0])
    stamp(img, top_tier)


def draw_rain_cape_rolls():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    asp = PAL["asphalt"]

    # Ground contact shadows under trestle feet and hanging capes
    hline(img, 3, 11, 31, asp[0])
    put_many(img, [(2, 31), (12, 31)], asp[1])
    hline(img, 36, 44, 31, asp[0])
    put_many(img, [(35, 31), (45, 31)], asp[1])
    hline(img, 9, 20, 30, asp[1])
    hline(img, 27, 38, 30, asp[1])

    # Freestanding wooden display rail (posts, 3/4 trestle feet, rear stretcher, top crossbar)
    rack = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Lower rear stretcher bar (y=22..24) stabilizing the two upright posts
    hline(rack, 6, 41, 23, wd[3])
    hline(rack, 22, 25, 23, wd[4])
    hline(rack, 6, 41, 24, wd[1])

    # Left 3/4 trestle foot (back block y=25..26, wide front splayed foot y=27..29)
    put_row(rack, 4, 25, [wd[5], wd[5], wd[4], wd[3]])
    put_row(rack, 4, 26, [wd[5], wd[5], wd[4], wd[4], wd[3]])
    put_row(rack, 3, 27, [wd[6], wd[5], wd[5], wd[5], wd[4], wd[5], wd[4], wd[4], wd[3]])
    put_row(rack, 3, 28, [wd[4], wd[4], wd[3], wd[3], wd[3], wd[3], wd[3], wd[2], wd[2]])
    put_row(rack, 3, 29, [wd[2], wd[2], wd[2], wd[1], wd[2], wd[1], wd[1], wd[1], wd[1]])

    # Right 3/4 trestle foot (y=25..29)
    put_row(rack, 40, 25, [wd[4], wd[4], wd[3], wd[2]])
    put_row(rack, 39, 26, [wd[4], wd[4], wd[3], wd[3], wd[2]])
    put_row(rack, 36, 27, [wd[5], wd[5], wd[4], wd[4], wd[4], wd[4], wd[3], wd[3], wd[3]])
    put_row(rack, 36, 28, [wd[3], wd[3], wd[3], wd[2], wd[2], wd[2], wd[2], wd[1], wd[1]])
    put_row(rack, 36, 29, [wd[2], wd[1], wd[1], wd[1], wd[1], wd[1], wd[1], wd[1], wd[1]])

    # Left & right upright posts with 3/4 top end-grain caps (y=4..27)
    put_row(rack, 5, 4, [wd[6], wd[5]])
    vline(rack, 5, 5, 27, wd[5])
    vline(rack, 6, 5, 27, wd[3])

    put_row(rack, 41, 4, [wd[5], wd[4]])
    vline(rack, 41, 5, 27, wd[4])
    vline(rack, 42, 5, 27, wd[2])

    # Top horizontal rail/crossbar with protruding tenon ends (x=2..45, y=6..7)
    hline(rack, 2, 24, 6, wd[6])
    hline(rack, 25, 45, 6, wd[5])
    hline(rack, 2, 24, 7, wd[3])
    hline(rack, 25, 45, 7, wd[2])

    outline_4n(rack, wd[0])
    # Internal joinery lines where rail & posts intersect
    px(rack, 4, 6, wd[5])
    px(rack, 7, 6, wd[4])
    px(rack, 40, 6, wd[4])
    px(rack, 43, 6, wd[3])
    hline(rack, 5, 6, 8, wd[1])
    hline(rack, 41, 42, 8, wd[1])
    hline(rack, 5, 6, 26, wd[2])
    hline(rack, 41, 42, 26, wd[1])
    stamp(img, rack)

    # Drape two golden rush rain capes side-by-side over the freestanding rail
    build_rain_cape(img, 14, 0)
    build_rain_cape(img, 33, 1)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-hamper-figs", (32, 16), draw_hamper_figs()),
        ("fa-market-block-tea-cakes", (32, 16), draw_block_tea_cakes()),
        ("fa-market-rain-cape-rolls", (48, 32), draw_rain_cape_rolls()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()