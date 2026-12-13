import math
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {
    name: [(*hex_to_rgb(h), 255) for h in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def outline_4(layer, outline_col):
    w, h = layer.size
    pix = layer.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if pix[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and pix[nx, ny][3] == 255:
                        to_set.append((x, y))
                        break
    for x, y in to_set:
        pix[x, y] = outline_col


def blit(dst, src):
    w, h = dst.size
    dp = dst.load()
    sp = src.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def make_meadow_poppy_cup():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    T = PAL["teal"]
    O = PAL["orange"]
    R = PAL["red"]
    Y = PAL["yellow"]
    INK = PAL["ink"]

    # Soft opaque ground contact shadow under leaf knot and bent poppy head
    hline(img, 6, 25, 27, INK[0])
    hline(img, 4, 28, 28, INK[0])
    hline(img, 5, 27, 29, INK[0])
    hline(img, 8, 21, 30, INK[0])

    # Back-left blue-green poppy leaf
    leaf_bl = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf_bl)
    d.polygon([(4, 21), (6, 19), (9, 19), (11, 21), (10, 22), (5, 22)], fill=T[2])
    hline(leaf_bl, 5, 8, 19, T[4])
    px(leaf_bl, 6, 19, T[5])
    hline(leaf_bl, 5, 9, 20, T[3])
    px(leaf_bl, 7, 19, (0, 0, 0, 0))  # serrated lobe notch
    outline_4(leaf_bl, T[0])
    blit(img, leaf_bl)

    # Back-right low leaf under overhanging flower
    leaf_br = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf_br)
    d.polygon([(13, 22), (17, 21), (22, 22), (24, 24), (21, 25), (14, 24)], fill=T[1])
    hline(leaf_br, 19, 22, 23, T[2])
    px(leaf_br, 23, 23, T[3])
    outline_4(leaf_br, T[0])
    blit(img, leaf_br)

    # Arched bending blue-green stem rising from leaf knot and curving down to flower
    stem = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    stem_pts_lit = [
        (9, 21), (8, 20), (7, 19), (7, 18), (6, 17), (6, 16), (6, 15),
        (6, 14), (6, 13), (6, 12), (6, 11), (6, 10), (7, 9), (7, 8),
        (8, 7), (9, 6), (10, 5), (11, 4), (12, 4), (13, 4), (14, 4),
        (15, 4), (16, 5), (17, 6), (18, 7),
    ]
    stem_pts_shade = [
        (10, 21), (9, 20), (8, 19), (8, 18), (7, 17), (7, 16), (7, 15),
        (7, 14), (7, 13), (7, 12), (7, 11), (7, 10), (8, 9), (8, 8),
        (9, 7), (10, 7), (10, 6), (11, 6), (11, 5), (12, 5), (13, 5),
        (14, 5), (15, 5), (16, 6), (17, 7), (17, 8), (18, 8),
    ]
    for x, y in stem_pts_shade:
        px(stem, x, y, T[2] if y >= 8 else T[1])
    for x, y in stem_pts_lit:
        col = T[5] if y <= 6 else (T[4] if x <= 8 else T[3])
        px(stem, x, y, col)
    px(stem, 12, 4, T[5])
    px(stem, 13, 4, T[5])
    px(stem, 6, 12, T[5])
    px(stem, 6, 13, T[5])
    outline_4(stem, T[0])
    blit(img, stem)

    # Front-left wide serrated blue-green leaf
    leaf_fl = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf_fl)
    d.polygon([(11, 24), (8, 23), (4, 24), (3, 25), (5, 27), (9, 27), (11, 26)], fill=T[2])
    hline(leaf_fl, 6, 9, 23, T[4])
    hline(leaf_fl, 4, 7, 24, T[4])
    px(leaf_fl, 5, 24, T[5])
    px(leaf_fl, 6, 24, T[5])
    hline(leaf_fl, 4, 10, 25, T[3])
    px(leaf_fl, 8, 25, T[4])
    px(leaf_fl, 6, 25, T[4])
    hline(leaf_fl, 6, 9, 27, T[1])
    px(leaf_fl, 6, 23, (0, 0, 0, 0))  # serrated tooth
    outline_4(leaf_fl, T[0])
    blit(img, leaf_fl)

    # Front-right low leaf reaching beneath the drooping poppy head
    leaf_fr = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf_fr)
    d.polygon([(17, 26), (20, 25), (25, 25), (26, 26), (24, 27), (18, 27)], fill=T[2])
    hline(leaf_fr, 22, 25, 25, T[3])
    px(leaf_fr, 24, 26, T[4])
    px(leaf_fr, 25, 26, T[3])
    hline(leaf_fr, 18, 22, 27, T[1])
    outline_4(leaf_fr, T[0])
    blit(img, leaf_fr)

    # Central knotted/curled rosette leaves
    knot_top = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(knot_top)
    d.polygon([(9, 23), (11, 22), (14, 22), (14, 24), (10, 25)], fill=T[3])
    px(knot_top, 10, 22, T[5])
    px(knot_top, 11, 22, T[5])
    px(knot_top, 12, 22, T[4])
    px(knot_top, 10, 23, T[4])
    px(knot_top, 13, 24, T[2])
    outline_4(knot_top, T[0])
    blit(img, knot_top)

    knot_front = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(knot_front)
    d.polygon([(11, 26), (13, 25), (16, 25), (17, 27), (15, 28), (12, 28)], fill=T[2])
    px(knot_front, 13, 25, T[5])
    px(knot_front, 14, 25, T[4])
    px(knot_front, 12, 26, T[4])
    px(knot_front, 13, 26, T[3])
    px(knot_front, 14, 26, T[4])
    px(knot_front, 15, 27, T[1])
    px(knot_front, 16, 27, T[1])
    px(knot_front, 14, 28, T[1])
    outline_4(knot_front, T[0])
    blit(img, knot_front)

    # Large orange poppy cup: Back/Top outer dome plane + Deep interior bowl
    cup_back = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(cup_back)
    d.polygon(
        [(14, 11), (15, 8), (18, 8), (23, 8), (26, 10), (26, 16), (23, 19), (16, 19), (14, 16)],
        fill=O[3],
    )
    # Top 3/4 dome plane lit from top-left
    hline(cup_back, 15, 23, 8, O[4])
    hline(cup_back, 16, 19, 8, O[5])
    hline(cup_back, 14, 24, 9, O[4])
    hline(cup_back, 15, 19, 9, O[5])
    hline(cup_back, 24, 25, 9, O[3])
    hline(cup_back, 14, 22, 10, O[4])
    hline(cup_back, 23, 26, 10, O[3])
    # Ruffled overhang of upper petal into cup
    for x, c in [
        (15, O[5]), (16, O[4]), (17, O[3]), (18, O[5]), (19, O[5]),
        (20, O[4]), (21, O[3]), (22, O[4]), (23, O[3]), (24, O[2]),
    ]:
        px(cup_back, x, 11, c)

    # Deep concave interior of poppy cup
    d.polygon([(15, 13), (18, 12), (23, 12), (25, 15), (23, 18), (16, 18)], fill=O[2])
    hline(cup_back, 15, 20, 12, R[2])
    hline(cup_back, 21, 23, 12, O[1])
    hline(cup_back, 15, 18, 13, R[2])
    hline(cup_back, 15, 17, 14, O[1])
    hline(cup_back, 21, 24, 14, O[3])
    hline(cup_back, 20, 24, 15, O[3])

    # Dark velvety poppy eye, golden anthers, and blue-green central stigma crown
    d.ellipse([16, 13, 23, 18], fill=R[1])
    d.ellipse([17, 13, 22, 17], fill=INK[0])
    px(cup_back, 18, 14, INK[1])
    px(cup_back, 21, 15, INK[1])
    for ax, ay, ac in [
        (17, 14, Y[4]), (19, 13, O[5]), (21, 13, Y[4]),
        (22, 15, Y[4]), (21, 17, O[5]), (18, 17, Y[4]), (17, 16, O[5]),
    ]:
        px(cup_back, ax, ay, ac)
    px(cup_back, 19, 14, T[5])
    px(cup_back, 20, 14, T[4])
    px(cup_back, 19, 15, T[3])
    px(cup_back, 20, 15, T[2])

    outline_4(cup_back, O[0])
    blit(img, cup_back)

    # Calyx / receptacle cap connecting bent stem onto top-back of poppy dome
    calyx = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px(calyx, 17, 7, T[4])
    px(calyx, 18, 7, T[3])
    px(calyx, 18, 8, T[2])
    outline_4(calyx, T[0])
    px(calyx, 17, 6, T[4])
    px(calyx, 18, 6, T[2])
    blit(img, calyx)

    # Wide Left Cupped Petal (strongly illuminated from top-left)
    petal_l = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(petal_l)
    d.polygon(
        [(14, 10), (12, 11), (11, 13), (11, 17), (12, 19), (14, 20), (15, 18), (15, 12)],
        fill=O[4],
    )
    for lx, ly in [(13, 10), (12, 11), (11, 12), (11, 13), (11, 14), (12, 15), (15, 12), (15, 14)]:
        px(petal_l, lx, ly, O[5])
    for lx, ly in [(11, 16), (11, 17), (12, 17), (13, 17), (14, 17), (15, 16), (15, 17)]:
        px(petal_l, lx, ly, O[3])
    hline(petal_l, 12, 15, 18, O[3])
    hline(petal_l, 12, 14, 19, O[2])
    px(petal_l, 14, 20, O[1])
    outline_4(petal_l, O[0])
    # Soften inner ruffled lip against dark cup center
    px(petal_l, 16, 12, O[4])
    px(petal_l, 16, 14, O[3])
    px(petal_l, 16, 16, O[2])
    blit(img, petal_l)

    # Wide Right Cupped Petal (lit on inner-facing rim, shaded on outer-right wall)
    petal_r = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(petal_r)
    d.polygon(
        [(25, 10), (27, 11), (28, 13), (28, 18), (27, 20), (25, 21), (24, 18), (24, 12)],
        fill=O[2],
    )
    for rx, ry in [(25, 10), (24, 11), (24, 12), (24, 13), (24, 15)]:
        px(petal_r, rx, ry, O[4])
    px(petal_r, 24, 12, O[5])
    for rx, ry in [(25, 11), (25, 12), (25, 13), (26, 12), (24, 14), (24, 16), (24, 17)]:
        px(petal_r, rx, ry, O[3])
    vline(petal_r, 28, 14, 19, O[1])
    vline(petal_r, 27, 16, 20, O[1])
    hline(petal_r, 25, 27, 20, O[1])
    px(petal_r, 25, 21, O[1])
    outline_4(petal_r, O[0])
    px(petal_r, 23, 12, O[4])
    px(petal_r, 23, 14, O[3])
    blit(img, petal_r)

    # Broad Front/Bottom Cupped Petal (curves upward in front, hovering almost at ground)
    petal_f = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(petal_f)
    d.polygon(
        [
            (13, 19), (15, 17), (18, 18), (21, 18), (24, 17),
            (26, 19), (25, 22), (22, 24), (16, 24), (14, 22),
        ],
        fill=O[3],
    )
    # Ruffled upper lip catching top-left light
    for fx, fy, fc in [
        (14, 18, O[5]), (15, 17, O[5]), (16, 17, O[5]), (17, 18, O[4]),
        (18, 18, O[5]), (19, 18, O[4]), (20, 18, O[4]), (21, 18, O[3]),
        (22, 17, O[4]), (23, 17, O[4]), (24, 17, O[3]), (25, 18, O[3]),
    ]:
        px(petal_f, fx, fy, fc)
    # Upper-left front bowl highlight
    hline(petal_f, 14, 18, 19, O[4])
    hline(petal_f, 15, 17, 20, O[4])
    # Crinkled radial pleats & bottom-right bowl shading
    hline(petal_f, 19, 25, 20, O[2])
    px(petal_f, 20, 19, O[3])
    px(petal_f, 18, 20, O[2])
    px(petal_f, 18, 21, O[2])
    hline(petal_f, 14, 18, 21, O[3])
    px(petal_f, 17, 21, O[2])
    hline(petal_f, 19, 25, 21, O[2])
    px(petal_f, 22, 21, O[1])
    hline(petal_f, 14, 18, 22, O[2])
    hline(petal_f, 19, 25, 22, O[1])
    hline(petal_f, 15, 17, 23, O[2])
    hline(petal_f, 18, 24, 23, O[1])
    hline(petal_f, 16, 22, 24, O[1])

    outline_4(petal_f, O[0])
    # Keep upper scalloped rim crisp and bright against the dark interior eye
    for fx, fy, fc in [
        (15, 16, O[5]), (16, 16, O[5]), (18, 17, O[5]), (19, 17, O[4]),
        (22, 16, O[4]), (23, 16, O[3]),
    ]:
        px(petal_f, fx, fy, fc)
    blit(img, petal_f)

    return img


def draw_stem_segment(dst, y_top, y_bot, sheath_y=None):
    F = PAL["foliage"]
    C = PAL["cha"]
    for y in range(y_top, y_bot + 1):
        px(dst, 13, y, F[0])
        px(dst, 14, y, F[5])
        px(dst, 15, y, F[4])
        px(dst, 16, y, F[3])
        px(dst, 17, y, F[1])
        px(dst, 18, y, F[0])
    if sheath_y is not None:
        px(dst, 13, sheath_y, C[0])
        px(dst, 14, sheath_y, C[5])
        px(dst, 15, sheath_y, C[3])
        px(dst, 16, sheath_y, C[4])
        px(dst, 17, sheath_y, C[1])
        px(dst, 18, sheath_y, C[0])
        if sheath_y + 1 <= y_bot:
            px(dst, 13, sheath_y + 1, C[0])
            px(dst, 14, sheath_y + 1, C[4])
            px(dst, 15, sheath_y + 1, C[3])
            px(dst, 16, sheath_y + 1, C[2])
            px(dst, 17, sheath_y + 1, C[1])
            px(dst, 18, sheath_y + 1, C[0])


def make_wild_horsetail_crown():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    F = PAL["foliage"]
    C = PAL["cha"]
    SOIL = PAL["soil"]
    EARTH = PAL["earth"]
    STRAW = PAL["straw"]
    CREAM = PAL["cream"]

    # Ground contact shadow
    hline(img, 7, 24, 28, SOIL[0])
    hline(img, 6, 25, 29, SOIL[0])
    hline(img, 9, 22, 30, SOIL[0])

    # Back dry grass blades of the sandy tuft
    tuft_back = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for bx, by, bc in [
        (6, 24, STRAW[4]), (7, 25, STRAW[3]),
        (9, 23, STRAW[4]), (9, 24, STRAW[3]), (10, 25, STRAW[2]),
        (22, 23, STRAW[3]), (22, 24, STRAW[2]), (21, 25, STRAW[1]),
        (25, 24, STRAW[2]), (24, 25, STRAW[1]),
    ]:
        px(tuft_back, bx, by, bc)
    outline_4(tuft_back, STRAW[0])
    blit(img, tuft_back)

    # 3/4 Sandy hummock mound at base
    sand = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(sand)
    d.polygon([(7, 27), (10, 25), (21, 25), (24, 27), (22, 28), (9, 28)], fill=EARTH[3])
    hline(sand, 10, 15, 25, CREAM[4])
    hline(sand, 16, 19, 25, EARTH[5])
    hline(sand, 8, 13, 26, CREAM[3])
    hline(sand, 14, 18, 26, EARTH[4])
    hline(sand, 19, 22, 26, EARTH[2])
    hline(sand, 7, 11, 27, EARTH[5])
    hline(sand, 12, 17, 27, EARTH[3])
    hline(sand, 18, 24, 27, EARTH[1])
    hline(sand, 9, 15, 28, EARTH[2])
    hline(sand, 16, 22, 28, EARTH[0])
    # Sandy grain speckles
    px(sand, 10, 26, CREAM[5])
    px(sand, 13, 27, EARTH[1])
    px(sand, 17, 26, CREAM[3])
    px(sand, 20, 27, EARTH[0])
    outline_4(sand, SOIL[0])
    blit(img, sand)

    # Lower thick shoot rising out of the sandy tuft
    draw_stem_segment(img, 20, 26, sheath_y=24)

    # Front sandy tuft blades overlapping base of shoot
    tuft_front = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for bx, by, bc in [
        (11, 25, STRAW[4]), (12, 26, STRAW[3]), (12, 27, STRAW[2]),
        (15, 26, STRAW[4]), (15, 27, STRAW[2]),
        (20, 25, STRAW[3]), (19, 26, STRAW[2]), (19, 27, STRAW[1]),
    ]:
        px(tuft_front, bx, by, bc)
    outline_4(tuft_front, STRAW[0])
    blit(img, tuft_front)

    # TIER 3 (Bottom, widest whorl: 28px wide, x=2..29, y=19..24)
    tier3 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    hline(tier3, 9, 14, 20, F[5])
    hline(tier3, 15, 22, 20, F[3])
    px(tier3, 10, 20, F[6])
    px(tier3, 11, 20, F[6])
    hline(tier3, 5, 12, 21, F[5])
    hline(tier3, 13, 18, 21, F[4])
    hline(tier3, 19, 26, 21, F[3])
    for x, c in [(6, F[6]), (7, F[6]), (9, F[4]), (11, F[6]), (14, F[5]), (17, F[3]), (21, F[2]), (24, F[2]), (26, F[1])]:
        px(tier3, x, 21, c)
    # Radiating ribbed branches at y=22 with notches for distinct needles
    for x, c in [
        (3, F[5]), (4, F[6]), (5, F[4]),
        (7, F[5]), (8, F[5]), (9, F[3]),
        (11, F[5]), (12, F[4]), (13, F[3]),
        (15, F[4]), (16, F[3]),
        (18, F[3]), (19, F[3]), (20, F[2]),
        (22, F[3]), (23, F[2]), (24, F[1]),
        (26, F[2]), (27, F[2]), (28, F[1]),
    ]:
        px(tier3, x, 22, c)
    # Tapered drooping needle tips at y=23
    for x, c in [
        (3, F[5]), (4, F[4]),
        (8, F[4]),
        (12, F[3]),
        (19, F[2]),
        (23, F[2]),
        (27, F[2]), (28, F[1]),
    ]:
        px(tier3, x, 23, c)
    outline_4(tier3, F[0])
    blit(img, tier3)

    # Middle thick shoot segment rising cleanly from center of Tier 3
    draw_stem_segment(img, 14, 20, sheath_y=19)

    # TIER 2 (Middle whorl: 22px wide, x=5..26, y=13..18)
    tier2 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    hline(tier2, 10, 15, 14, F[5])
    hline(tier2, 16, 21, 14, F[3])
    px(tier2, 11, 14, F[6])
    hline(tier2, 7, 13, 15, F[5])
    hline(tier2, 14, 18, 15, F[4])
    hline(tier2, 19, 24, 15, F[3])
    for x, c in [(8, F[6]), (9, F[6]), (11, F[4]), (15, F[5]), (20, F[2]), (23, F[2]), (24, F[1])]:
        px(tier2, x, 15, c)
    for x, c in [
        (6, F[5]), (7, F[4]),
        (9, F[5]), (10, F[5]), (11, F[3]),
        (14, F[4]), (15, F[4]), (16, F[3]), (17, F[2]),
        (20, F[3]), (21, F[2]), (22, F[1]),
        (24, F[2]), (25, F[1]),
    ]:
        px(tier2, x, 16, c)
    for x, c in [(6, F[4]), (10, F[4]), (21, F[2]), (25, F[1])]:
        px(tier2, x, 17, c)
    outline_4(tier2, F[0])
    blit(img, tier2)

    # Upper thick shoot segment rising cleanly from center of Tier 2
    draw_stem_segment(img, 8, 14, sheath_y=13)

    # TIER 1 (Top, narrowest whorl: 16px wide, x=8..23, y=8..12)
    tier1 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    hline(tier1, 11, 15, 9, F[5])
    hline(tier1, 16, 20, 9, F[3])
    px(tier1, 12, 9, F[6])
    for x, c in [
        (9, F[6]), (10, F[5]),
        (12, F[5]), (13, F[4]), (14, F[4]),
        (17, F[3]), (18, F[3]), (19, F[2]),
        (21, F[2]), (22, F[1]),
    ]:
        px(tier1, x, 10, c)
    for x, c in [(9, F[5]), (13, F[4]), (18, F[2]), (22, F[2])]:
        px(tier1, x, 11, c)
    outline_4(tier1, F[0])
    blit(img, tier1)

    # Top nodal collar neck beneath blunt brown tip
    draw_stem_segment(img, 7, 8, sheath_y=7)

    # Blunt Brown Tip (plump ovoid spore cone, 8px wide, x=12..19, y=1..7)
    cone = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    # 3/4 rounded top dome
    for x, c in [(14, C[5]), (15, C[6]), (16, C[5]), (17, C[4])]:
        px(cone, x, 2, c)
    for x, c in [(13, C[5]), (14, C[6]), (15, C[6]), (16, C[5]), (17, C[3]), (18, C[2])]:
        px(cone, x, 3, c)
    # Textured spore-cone body shaded right/bottom
    for x, c in [(13, C[4]), (14, C[2]), (15, C[5]), (16, C[2]), (17, C[4]), (18, C[1])]:
        px(cone, x, 4, c)
    for x, c in [(13, C[5]), (14, C[4]), (15, C[2]), (16, C[4]), (17, C[2]), (18, C[1])]:
        px(cone, x, 5, c)
    for x, c in [(13, C[3]), (14, C[2]), (15, C[4]), (16, C[2]), (17, C[3]), (18, C[1])]:
        px(cone, x, 6, c)
    outline_4(cone, C[0])
    blit(img, cone)

    return img


def make_wild_fallen_breadfruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    F = PAL["foliage"]
    C = PAL["cream"]
    W = PAL["white"]
    INK = PAL["ink"]

    # Opaque ground contact shadow
    hline(img, 3, 12, 13, INK[0])
    hline(img, 5, 10, 14, INK[0])

    # Lower green rind hemisphere (resting rind-down)
    rind = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(rind)
    d.polygon(
        [(3, 2), (12, 2), (13, 3), (13, 8), (12, 10), (11, 11), (10, 12), (5, 12), (4, 11), (3, 10), (2, 8), (2, 3)],
        fill=F[3],
    )
    # Left & upper-left rind rim highlights
    px(rind, 2, 3, F[5])
    px(rind, 2, 4, F[4])
    px(rind, 2, 5, F[5])
    px(rind, 2, 6, F[3])
    px(rind, 3, 6, F[4])
    px(rind, 2, 7, F[2])
    px(rind, 3, 7, F[5])
    px(rind, 4, 7, F[4])
    # Right rind rim shading
    px(rind, 13, 3, F[2])
    px(rind, 13, 4, F[3])
    px(rind, 13, 5, F[2])
    px(rind, 12, 6, F[3])
    px(rind, 13, 6, F[1])
    px(rind, 11, 7, F[4])
    px(rind, 12, 7, F[3])
    px(rind, 13, 7, F[1])

    # Knobbly green lower edge tubercles (staggered 3D bumps lit from top-left)
    row8 = [(2, F[4]), (3, F[3]), (4, F[2]), (5, F[5]), (6, F[4]), (7, F[3]), (8, F[5]), (9, F[4]), (10, F[2]), (11, F[3]), (12, F[2]), (13, F[1])]
    row9 = [(3, F[3]), (4, F[5]), (5, F[4]), (6, F[2]), (7, F[4]), (8, F[5]), (9, F[3]), (10, F[4]), (11, F[3]), (12, F[1])]
    row10 = [(3, F[2]), (4, F[3]), (5, F[4]), (6, F[2]), (7, F[3]), (8, F[2]), (9, F[4]), (10, F[3]), (11, F[2]), (12, F[1])]
    row11 = [(4, F[1]), (5, F[3]), (6, F[4]), (7, F[2]), (8, F[3]), (9, F[2]), (10, F[1]), (11, F[2])]
    row12 = [(5, F[1]), (6, F[2]), (7, F[1]), (8, F[2]), (9, F[1]), (10, F[1])]
    for y, row_data in [(8, row8), (9, row9), (10, row10), (11, row11), (12, row12)]:
        for x, col in row_data:
            px(rind, x, y, col)

    # Clear row 9 outer pixels so silhouette curves smoothly inward below y=8
    px(rind, 2, 9, (0, 0, 0, 0))
    px(rind, 13, 9, (0, 0, 0, 0))
    px(rind, 2, 10, (0, 0, 0, 0))
    px(rind, 13, 10, (0, 0, 0, 0))
    outline_4(rind, F[0])
    blit(img, rind)

    # Broad cream cut top face framed by the knobbly green lower rind
    hline(img, 4, 11, 1, C[0])
    px(img, 3, 2, C[0])
    px(img, 4, 2, F[6])  # subtle pale green inner peel transition
    hline(img, 5, 10, 2, C[5])
    px(img, 11, 2, C[4])
    px(img, 12, 2, C[0])

    hline(img, 3, 10, 3, C[5])
    hline(img, 11, 12, 3, C[4])

    hline(img, 3, 11, 4, C[5])
    px(img, 12, 4, C[4])

    hline(img, 3, 10, 5, C[5])
    hline(img, 11, 12, 5, C[4])

    px(img, 4, 6, C[4])
    hline(img, 5, 9, 6, C[5])
    hline(img, 10, 11, 6, C[4])

    # Lower-front bevel of the broad cream cut face
    hline(img, 5, 8, 7, C[3])
    px(img, 9, 7, C[4])
    px(img, 10, 7, C[2])

    # Pale central pith core with dotted vascular core ring
    for cx, cy in [(6, 4), (9, 4), (5, 5), (10, 5), (7, 6), (9, 6)]:
        px(img, cx, cy, C[2])
    for cx, cy in [(7, 4), (8, 4), (6, 5), (9, 5), (8, 6)]:
        px(img, cx, cy, C[6])
    px(img, 7, 5, W[6])
    px(img, 8, 5, W[6])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-meadow-poppy-cup", (32, 32), make_meadow_poppy_cup()),
        ("fa-wild-horsetail-crown", (32, 32), make_wild_horsetail_crown()),
        ("fa-wild-fallen-breadfruit", (16, 16), make_wild_fallen_breadfruit()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()