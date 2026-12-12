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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), col)


def hspan(img, x1, x2, y, col):
    if 0 <= y < img.height:
        xa = max(0, min(int(x1), int(x2)))
        xb = min(img.width - 1, max(int(x1), int(x2)))
        for x in range(xa, xb + 1):
            img.putpixel((x, int(y)), col)


def vspan(img, x, y1, y2, col):
    if 0 <= x < img.width:
        ya = max(0, min(int(y1), int(y2)))
        yb = min(img.height - 1, max(int(y1), int(y2)))
        for y in range(ya, yb + 1):
            img.putpixel((int(x), y), col)


def draw_silk_ball(img, cx, cy, radius, ramp, specular, strand_dir=1):
    r_sq = radius * radius
    out_sq = (radius + 0.75) * (radius + 0.75)
    xmin = int(math.floor(cx - radius - 1))
    xmax = int(math.ceil(cx + radius + 1))
    ymin = int(math.floor(cy - radius - 1))
    ymax = int(math.ceil(cy + radius + 1))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 <= r_sq:
                ldx = (x - (cx - radius * 0.38)) / radius
                ldy = (y - (cy - radius * 0.38)) / radius
                ld = math.sqrt(ldx * ldx + ldy * ldy)

                if ld < 0.42:
                    idx = len(ramp) - 1
                elif ld < 0.78:
                    idx = len(ramp) - 2
                elif ld < 1.15:
                    idx = max(1, len(ramp) - 3)
                elif ld < 1.48:
                    idx = max(1, len(ramp) - 4)
                else:
                    idx = 1

                # Wound silk thread grooves
                groove = (x + strand_dir * y) % 3
                if groove == 0 and idx > 1:
                    idx -= 1
                elif groove == 2 and ld < 0.95 and idx < len(ramp) - 1:
                    idx += 1

                col = specular if (ld < 0.32) else ramp[idx]
                px(img, x, y, col)
            elif d2 <= out_sq:
                px(img, x, y, ramp[0])


def build_petal_rolltop_cradle():
    """fa-elven-petal-rolltop-cradle: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    aka = PAL["aka"]
    plum = PAL["rooftile"]
    pink = PAL["pink"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    teal = PAL["teal"]
    wht = PAL["white"]
    crm = PAL["cream"]
    gls = PAL["glass"]

    # 1. Soft opaque contact shadow on ground
    hspan(img, 7, 24, 27, ink[1])
    hspan(img, 5, 26, 28, ink[1])
    hspan(img, 8, 23, 28, ink[0])
    hspan(img, 6, 25, 29, ink[1])
    hspan(img, 9, 22, 29, ink[0])
    hspan(img, 10, 21, 30, ink[1])

    # 2. Back pair of leaf feet (peeking from behind lower sides in 3/4 view)
    # Back-left leaf foot
    back_left_leaf = [(3, 24), (4, 22), (7, 21), (8, 24), (5, 25)]
    draw.polygon(back_left_leaf, fill=fol[2], outline=fol[0])
    px(img, 5, 22, fol[3])
    px(img, 6, 22, fol[3])
    px(img, 4, 24, fol[1])
    px(img, 5, 24, fol[1])

    # Back-right leaf foot
    back_right_leaf = [(28, 24), (27, 22), (24, 21), (23, 24), (26, 25)]
    draw.polygon(back_right_leaf, fill=fol[1], outline=fol[0])
    px(img, 25, 22, fol[2])
    px(img, 26, 22, fol[2])

    # 3. Plumwood thread chest body (open cradle)
    body_spans = {
        6: (10, 21),
        7: (8, 23),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (8, 23),
        26: (9, 22),
    }
    for y, (x1, x2) in body_spans.items():
        hspan(img, x1, x2, y, aka[0])

    # Arched back plumwood crest & dark open interior cavity (top plane y=6..15)
    hspan(img, 10, 17, 7, aka[4])
    hspan(img, 18, 21, 7, aka[3])
    for y in range(8, 16):
        hspan(img, 7, 24, y, aka[1])
        px(img, 7, y, aka[4])
        px(img, 24, y, aka[2])
    hspan(img, 8, 23, 8, aka[0])
    hspan(img, 8, 23, 9, plum[1])

    # 4. Three large balls of silk nestled inside the open top plane
    # Left ball: warm golden silk
    draw_silk_ball(img, 10.3, 11.2, 3.4, yel, crm[6], strand_dir=1)
    # Right ball: luminous pearl-ivory silk
    draw_silk_ball(img, 21.0, 11.2, 3.4, wht, wht[6], strand_dir=-1)
    # Center ball: moonlit teal silk (nestled slightly forward between them)
    draw_silk_ball(img, 15.6, 11.5, 3.6, teal, gls[6], strand_dir=1)

    # 5. Front plumwood cradle rim & front face (y=15..26)
    hspan(img, 8, 23, 15, aka[0])
    px(img, 7, 15, aka[5])
    px(img, 24, 15, aka[3])

    # Lit top bevel of the front cradle wall
    hspan(img, 7, 15, 16, aka[5])
    hspan(img, 16, 20, 16, aka[4])
    hspan(img, 21, 24, 16, aka[3])

    # Curved plumwood front face with top-left lighting and wood grain
    for y in range(17, 26):
        x1, x2 = body_spans[y]
        for x in range(x1 + 1, x2):
            if x <= 8:
                col = aka[4]
            elif x <= 14:
                col = aka[3]
            elif x <= 19:
                col = aka[2]
            else:
                col = aka[1]
            # Subtle horizontal plumwood grain
            if (y == 20 or y == 23) and 9 <= x <= 21 and (x + y) % 4 == 0:
                col = plum[1] if x > 14 else aka[2]
            px(img, x, y, col)

    # Carved recessed elven cradle panel on front face
    hspan(img, 10, 21, 18, aka[1])
    vspan(img, 9, 18, 22, aka[1])
    hspan(img, 10, 16, 23, aka[4])
    hspan(img, 17, 21, 23, aka[3])
    vspan(img, 22, 19, 22, aka[3])
    # Subtle inner floral scroll relief
    px(img, 11, 20, aka[4])
    px(img, 12, 21, aka[4])
    px(img, 20, 20, aka[3])
    px(img, 19, 21, aka[3])

    # Golden thread-guide clasp centered on front rim
    draw.rectangle([14, 16, 17, 19], fill=yel[3], outline=yel[0])
    px(img, 14, 16, yel[5])
    px(img, 15, 16, yel[5])
    px(img, 15, 17, yel[4])
    px(img, 16, 17, yel[3])
    px(img, 16, 18, yel[2])

    # Trailing pearl silk thread tail draping over the front-right lip
    px(img, 21, 15, wht[5])
    px(img, 21, 16, wht[6])
    px(img, 20, 17, wht[4])
    px(img, 20, 18, wht[2])

    # 6. Two pink petal lids spread sideways above the silk balls
    left_petal_rows = {
        4: (3, 6),
        5: (2, 7),
        6: (1, 8),
        7: (1, 8),
        8: (0, 8),
        9: (0, 8),
        10: (1, 8),
        11: (2, 8),
        12: (2, 8),
        13: (3, 7),
        14: (4, 7),
    }
    # Outline left petal
    for y, (x1, x2) in left_petal_rows.items():
        hspan(img, x1, x2, y, pink[0])
    # Fill left petal (top plane + front thickness)
    for y in range(5, 14):
        x1, x2 = left_petal_rows[y]
        prev_x1, prev_x2 = left_petal_rows.get(y - 1, (99, -1))
        next_x1, next_x2 = left_petal_rows.get(y + 1, (99, -1))
        for x in range(x1 + 1, x2):
            if x < prev_x1 or x > prev_x2 or x < next_x1 or x > next_x2:
                if y >= 11:
                    px(img, x, y, pink[1])
                else:
                    px(img, x, y, pink[4] if y <= 7 else pink[3])
            else:
                if y <= 6:
                    col = pink[5]
                elif y <= 9:
                    col = pink[4] if x <= 5 else pink[3]
                elif y <= 11:
                    col = pink[3] if x <= 5 else pink[2]
                else:
                    col = pink[1]
                px(img, x, y, col)
    # Left petal veins / rolltop ribs & specular sheen
    px(img, 3, 5, pink[5])
    px(img, 4, 5, pink[5])
    px(img, 2, 6, pink[5])
    for vx, vy in [(6, 8), (5, 8), (4, 7), (3, 7), (6, 10), (5, 10), (4, 9), (3, 9)]:
        px(img, vx, vy, pink[2])

    # Right pink petal lid (mirrored silhouette, shaded for top-left light)
    for y, (lx1, lx2) in left_petal_rows.items():
        rx1, rx2 = 31 - lx2, 31 - lx1
        hspan(img, rx1, rx2, y, pink[0])
    for y in range(5, 14):
        lx1, lx2 = left_petal_rows[y]
        rx1, rx2 = 31 - lx2, 31 - lx1
        plx1, plx2 = left_petal_rows.get(y - 1, (99, -1))
        nlx1, nlx2 = left_petal_rows.get(y + 1, (99, -1))
        prx1, prx2 = (31 - plx2, 31 - plx1) if plx2 >= 0 else (99, -1)
        nrx1, nrx2 = (31 - nlx2, 31 - nlx1) if nlx2 >= 0 else (99, -1)
        for x in range(rx1 + 1, rx2):
            if x < prx1 or x > prx2 or x < nrx1 or x > nrx2:
                if y >= 11:
                    px(img, x, y, pink[1])
                else:
                    px(img, x, y, pink[3] if x <= 27 else pink[2])
            else:
                if y <= 6:
                    col = pink[4] if x <= 27 else pink[3]
                elif y <= 9:
                    col = pink[4] if x <= 25 else (pink[3] if x <= 28 else pink[2])
                elif y <= 11:
                    col = pink[2]
                else:
                    col = pink[1]
                px(img, x, y, col)
    px(img, 25, 5, pink[5])
    px(img, 26, 5, pink[5])
    for vx, vy in [(25, 8), (26, 8), (27, 7), (28, 7), (25, 10), (26, 10), (27, 9), (28, 9)]:
        px(img, vx, vy, pink[2])

    # 7. Front pair of sculpted leaf feet
    # Front-left leaf foot curling outward to (4, 28)
    fl_rows = {
        24: (8, 11),
        25: (6, 11),
        26: (5, 11),
        27: (4, 10),
        28: (4, 9),
        29: (5, 8),
    }
    for y, (x1, x2) in fl_rows.items():
        hspan(img, x1, x2, y, fol[0])
    hspan(img, 8, 10, 25, fol[5])
    px(img, 7, 25, fol[6])
    hspan(img, 6, 10, 26, fol[4])
    hspan(img, 5, 9, 27, fol[3])
    hspan(img, 5, 8, 28, fol[2])
    # Central leaf midrib
    for lx, ly in [(9, 25), (8, 26), (7, 27), (6, 27), (5, 28)]:
        px(img, lx, ly, fol[2] if ly <= 26 else fol[1])

    # Front-right leaf foot curling outward to (27, 28)
    for y, (lx1, lx2) in fl_rows.items():
        rx1, rx2 = 31 - lx2, 31 - lx1
        hspan(img, rx1, rx2, y, fol[0])
    hspan(img, 21, 23, 25, fol[4])
    px(img, 24, 25, fol[3])
    hspan(img, 21, 25, 26, fol[3])
    hspan(img, 22, 26, 27, fol[2])
    hspan(img, 23, 26, 28, fol[1])
    for rx, ry in [(22, 25), (23, 26), (24, 27), (25, 27), (26, 28)]:
        px(img, rx, ry, fol[1])

    return img


def build_maple_seed_scales_bench():
    """fa-elven-maple-seed-scales-bench: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    mpl = PAL["maple"]
    dw = PAL["darkwood"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    hspan(img, 5, 42, 28, ink[1])
    hspan(img, 4, 18, 29, ink[1])
    hspan(img, 29, 43, 29, ink[1])
    hspan(img, 19, 28, 29, ink[1])
    hspan(img, 6, 16, 28, ink[0])
    hspan(img, 31, 41, 28, ink[0])
    hspan(img, 6, 15, 29, ink[0])
    hspan(img, 32, 41, 29, ink[0])
    hspan(img, 7, 14, 30, ink[1])
    hspan(img, 33, 40, 30, ink[1])

    # 2. Pair of dark root supports (back roots, under-arch, and front branching claws)
    # Recessed back root tendrils for 3D depth
    draw.polygon([(9, 19), (5, 24), (5, 26), (8, 26), (11, 21)], fill=dw[1], outline=dw[0])
    draw.polygon([(13, 20), (16, 24), (18, 25), (17, 23)], fill=dw[1], outline=dw[0])
    draw.polygon([(38, 19), (42, 24), (42, 26), (39, 26), (36, 21)], fill=dw[1], outline=dw[0])
    draw.polygon([(34, 20), (31, 24), (29, 25), (30, 23)], fill=dw[1], outline=dw[0])

    # Sinuous darkwood root arch bridging beneath the central knot
    for x in range(13, 35):
        arch_y = 17 if 20 <= x <= 27 else (18 if 16 <= x <= 31 else 19)
        px(img, x, arch_y, dw[0])
        px(img, x, arch_y + 1, dw[2] if x < 24 else dw[1])
        px(img, x, arch_y + 2, dw[0])

    # Left main root trunk & spreading front root claws
    left_root_rows = {
        18: (9, 14),
        19: (9, 14),
        20: (9, 14),
        21: (8, 15),
        22: (8, 15),
        23: (7, 16),
        24: (6, 16),
    }
    for y, (x1, x2) in left_root_rows.items():
        hspan(img, x1, x2, y, dw[0])
        for x in range(x1 + 1, x2):
            if y <= 19:
                col = dw[1]  # Cast shadow under seat
            elif x <= x1 + 2:
                col = dw[4] if x == x1 + 1 else dw[3]
            elif x == x2 - 1:
                col = dw[1]
            else:
                col = dw[2]
            px(img, x, y, col)

    # Left outer & inner foreground claws (splitting at y=25..28)
    for y, l_span, r_span in [
        (25, (6, 10), (12, 17)),
        (26, (5, 9), (13, 17)),
        (27, (4, 8), (14, 18)),
        (28, (5, 7), (15, 17)),
    ]:
        hspan(img, l_span[0], l_span[1], y, dw[0])
        if y < 28:
            for x in range(l_span[0] + 1, l_span[1]):
                px(img, x, y, dw[4] if x == l_span[0] + 1 else dw[3])
        hspan(img, r_span[0], r_span[1], y, dw[0])
        if y < 28:
            for x in range(r_span[0] + 1, r_span[1]):
                px(img, x, y, dw[3] if x == r_span[0] + 1 else dw[2])
    px(img, 9, 21, dw[5])
    px(img, 8, 23, dw[5])
    px(img, 7, 25, dw[5])

    # Right main root trunk & spreading front root claws
    for y, (lx1, lx2) in left_root_rows.items():
        x1, x2 = 47 - lx2, 47 - lx1
        hspan(img, x1, x2, y, dw[0])
        for x in range(x1 + 1, x2):
            if y <= 19:
                col = dw[1]
            elif x <= x1 + 2:
                col = dw[3] if x == x1 + 1 else dw[2]
            else:
                col = dw[1]
            px(img, x, y, col)

    for y, l_span, r_span in [
        (25, (30, 35), (37, 41)),
        (26, (30, 34), (38, 42)),
        (27, (29, 33), (39, 43)),
        (28, (30, 32), (40, 42)),
    ]:
        hspan(img, l_span[0], l_span[1], y, dw[0])
        if y < 28:
            for x in range(l_span[0] + 1, l_span[1]):
                px(img, x, y, dw[3] if x == l_span[0] + 1 else dw[2])
        hspan(img, r_span[0], r_span[1], y, dw[0])
        if y < 28:
            for x in range(r_span[0] + 1, r_span[1]):
                px(img, x, y, dw[2] if x == r_span[0] + 1 else dw[1])

    # 3. Two maple-seed (samara) seats sweeping outward from the center
    # Column profile (y_top, y_bot_of_top_plane) for left wing x=1..20
    wing_profile = {
        1: (9, 13),
        2: (7, 15),
        3: (6, 16),
        4: (6, 16),
        5: (5, 17),
        6: (5, 17),
        7: (5, 17),
        8: (5, 17),
        9: (5, 17),
        10: (5, 17),
        11: (5, 17),
        12: (6, 17),
        13: (6, 16),
        14: (6, 16),
        15: (7, 16),
        16: (7, 15),
        17: (8, 15),
        18: (8, 14),
        19: (8, 14),
        20: (8, 14),
    }

    # Draw left maple-seed seat (x=1..20) and right maple-seed seat (x=27..46)
    for side in ("left", "right"):
        for lx, (yt, yb) in wing_profile.items():
            x = lx if side == "left" else (47 - lx)
            thick = 2 if lx in (1, 18, 19, 20) else 3
            y_end = yb + thick

            # Outer top & bottom outline
            px(img, x, yt, mpl[0] if lx >= 15 else ced[0])
            px(img, x, y_end, ced[0])

            if lx == 1:
                vspan(img, x, yt, y_end, ced[0])
                vspan(img, x, yt + 1, yb, ced[5] if side == "left" else ced[3])
                continue

            # Dorsal woody samara leading ridge (top 2px inside outline)
            px(img, x, yt + 1, flw[5] if side == "left" else flw[4])
            if yt + 2 < yb:
                px(img, x, yt + 2, mpl[4] if side == "left" else mpl[3])

            # Broad sweeping maple-seed blade top plane
            for y in range(yt + 3, yb):
                if side == "left":
                    if lx <= 9 and y <= yt + 6:
                        col = ced[6]
                    elif lx <= 15:
                        col = ced[5]
                    else:
                        col = ced[4]
                else:
                    if lx >= 18:
                        col = ced[2]  # Cast shadow from raised central knot
                    elif lx >= 12 and y <= yt + 6:
                        col = ced[5]
                    elif lx >= 6:
                        col = ced[4]
                    else:
                        col = ced[3]
                px(img, x, y, col)

            # Front rim highlight separating top plane from front bevel
            px(img, x, yb, ced[6] if (side == "left" and lx <= 13) else (ced[5] if side == "left" else ced[4]))

            # 3D carved front face of the seat
            for fy in range(yb + 1, y_end):
                if side == "left":
                    fcol = ced[2] if fy == yb + 1 else ced[1]
                else:
                    fcol = ced[1] if fy == yb + 1 else mpl[1]
                px(img, x, fy, fcol)

    # Branching samara wing veins sweeping across both maple-seed seats
    left_veins = [
        [(18, 10), (16, 10), (14, 10), (12, 11), (10, 12), (8, 13), (6, 14), (4, 14)],
        [(15, 9), (13, 9), (11, 10), (9, 10), (7, 11), (5, 12), (3, 12)],
        [(11, 8), (9, 8), (7, 9), (5, 9), (3, 10)],
        [(16, 12), (14, 13), (12, 14), (10, 15), (8, 15)],
    ]
    for vein in left_veins:
        for vx, vy in vein:
            px(img, vx, vy, ced[3])
            if vy + 1 <= wing_profile.get(vx, (0, 0))[1] - 1:
                px(img, vx, vy + 1, ced[6])
            rx = 47 - vx
            px(img, rx, vy, ced[2])
            if vy + 1 <= wing_profile.get(vx, (0, 0))[1] - 1 and vx < 18:
                px(img, rx, vy + 1, ced[5])

    # 4. Raised central knot where the two maple-seed heads meet (x=19..28, y=5..18)
    knot_rows = {
        5: (21, 26),
        6: (20, 27),
        7: (19, 28),
        8: (19, 28),
        9: (19, 28),
        10: (19, 28),
        11: (19, 28),
        12: (19, 28),
        13: (19, 28),
        14: (19, 28),
        15: (20, 27),
        16: (20, 27),
        17: (21, 26),
    }
    for y, (x1, x2) in knot_rows.items():
        hspan(img, x1, x2, y, mpl[0])

    # Sculpted top dome (y=6..13) and front thickness (y=14..16) of the double-seed knot
    for y in range(6, 17):
        x1, x2 = knot_rows[y]
        for x in range(x1 + 1, x2):
            if y <= 12:
                # Top dome of raised knot with top-left light
                if x <= 22 and y <= 8:
                    col = ced[6]
                elif x <= 23 and y <= 10:
                    col = flw[5]
                elif x <= 25:
                    col = flw[4] if y <= 9 else mpl[4]
                else:
                    col = mpl[3]
            elif y == 13:
                # Front rim highlight of central knot
                col = flw[5] if x <= 23 else mpl[4]
            else:
                # Shaded front face of raised knot
                col = mpl[3] if x <= 22 else (mpl[2] if x <= 24 else mpl[1])
            px(img, x, y, col)

    # Interlocked S-curve seed-pod furrow dividing the two meeting seed heads
    for fx, fy in [(24, 6), (23, 7), (23, 8), (24, 9), (24, 10), (23, 11), (23, 12), (24, 14), (24, 15)]:
        px(img, fx, fy, mpl[1] if fy >= 11 else mpl[2])
    px(img, 21, 7, ced[6])
    px(img, 22, 7, ced[6])
    px(img, 25, 8, flw[5])

    return img


def build_chestnut_song_shell():
    """fa-elven-chestnut-song-shell: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    wd = PAL["wood"]
    flw = PAL["floorwood"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    kin = PAL["kinari"]
    wht = PAL["white"]
    yel = PAL["yellow"]

    # 1. Ground contact shadow under plump chestnut base
    hspan(img, 6, 25, 28, ink[1])
    hspan(img, 9, 22, 28, ink[0])
    hspan(img, 8, 23, 29, ink[1])
    hspan(img, 11, 20, 29, ink[0])
    hspan(img, 11, 20, 30, ink[1])

    # 2. Pointed brown chestnut lid (open upper half, y=1..14)
    lid_rows = {
        1: (15, 16),
        2: (14, 17),
        3: (12, 19),
        4: (10, 21),
        5: (8, 23),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (7, 24),
    }
    for y, (x1, x2) in lid_rows.items():
        hspan(img, x1, x2, y, wd[0])

    # Glossy chestnut-brown lid shell frame
    px(img, 15, 2, cha[6])  # Pale chestnut apex tuft highlight
    px(img, 16, 2, wd[5])
    for y in range(3, 14):
        x1, x2 = lid_rows[y]
        for x in range(x1 + 1, x2):
            if x <= x1 + 2:
                col = flw[5] if y <= 8 else flw[4]
            elif x >= x2 - 2:
                col = wd[3] if x == x2 - 2 else wd[2]
            elif y <= 4:
                col = flw[4] if x <= 16 else wd[4]
            else:
                col = wd[4]
            px(img, x, y, col)

    # Recessed cream interior inside the open lid
    cream_lid_rows = {
        4: (14, 17),
        5: (12, 19),
        6: (10, 21),
        7: (9, 22),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
    }
    for y, (x1, x2) in cream_lid_rows.items():
        for x in range(x1, x2 + 1):
            if y == 4 or x == x1:
                col = crm[1]  # Recessed top-left inner rim shadow
            elif y == 5 or x == x1 + 1:
                col = crm[3]
            elif x == x2:
                col = crm[2]
            elif x + y >= 27:
                col = crm[6]  # Concave bowl catches top-left light on inner-right curve
            else:
                col = crm[5]
            px(img, x, y, col)

    # Golden musical lyre inlay embossed inside the cream lid
    for gx, gy, gc in [
        (14, 7, yel[3]), (17, 7, yel[4]),
        (14, 8, yel[3]), (15, 8, yel[2]), (16, 8, yel[2]), (17, 8, yel[4]),
        (15, 9, yel[4]), (16, 9, yel[4]),
        (15, 10, yel[3]), (16, 10, yel[3]),
    ]:
        px(img, gx, gy, gc)

    # Hinge bar & two brass hinges at y=13..14
    hspan(img, 8, 23, 13, wd[1])
    for hx in (9, 21):
        px(img, hx, 13, yel[5])
        px(img, hx + 1, 13, yel[3])
        px(img, hx, 14, yel[3])
        px(img, hx + 1, 14, yel[1])

    # 3. Open lower half of chestnut chest (3/4 top basin + plump front belly)
    lower_rows = {
        14: (5, 26),
        15: (4, 27),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (11, 20),
        29: (14, 17),
    }
    for y, (x1, x2) in lower_rows.items():
        hspan(img, x1, x2, y, wd[0])

    # Lower shell side rims & cream interior basin (y=14..20)
    for y in range(14, 21):
        x1, x2 = lower_rows[y]
        # Left glossy brown shell rim
        px(img, x1 + 1, y, flw[5] if y <= 18 else flw[4])
        px(img, x1 + 2, y, flw[3])
        # Right brown shell rim
        px(img, x2 - 2, y, wd[4])
        px(img, x2 - 1, y, wd[2])
        # Cream interior lining of the lower half
        for x in range(x1 + 3, x2 - 2):
            if y == 14:
                c = crm[0]
            elif y == 15 or x <= x1 + 4:
                c = crm[2]
            elif x >= x2 - 4:
                c = crm[5]
            else:
                c = crm[3]
            px(img, x, y, c)

    # 4. Fan of 5 folded ivory scores tucked into the lower half (y=10..20)
    # Sheet 1: Far-left angled folded score (x=6..11, y=13..19)
    for y in range(13, 20):
        lx = 6 + (y - 13) // 3
        rx = 10 + (y - 13) // 3
        px(img, lx, y, kin[0])
        px(img, lx + 1, y, kin[5])
        px(img, lx + 2, y, wht[5])
        px(img, rx - 1, y, kin[3])
        px(img, rx, y, kin[0])
    hspan(img, 7, 9, 13, kin[0])
    px(img, 8, 15, kin[1])
    px(img, 9, 17, kin[1])

    # Sheet 5: Far-right angled folded score (x=20..25, y=13..19)
    for y in range(13, 20):
        rx = 25 - (y - 13) // 3
        lx = 21 - (y - 13) // 3
        px(img, lx, y, kin[0])
        px(img, lx + 1, y, kin[5])
        px(img, rx - 2, y, kin[3])
        px(img, rx - 1, y, kin[2])
        px(img, rx, y, kin[0])
    hspan(img, 22, 24, 13, kin[0])
    px(img, 23, 15, kin[1])
    px(img, 22, 17, kin[1])

    # Sheet 2: Mid-left folded score (x=9..14, y=11..20)
    for y in range(12, 20):
        px(img, 9, y, kin[0])
        px(img, 10, y, wht[6])
        px(img, 11, y, kin[5])
        px(img, 12, y, kin[3])
        px(img, 13, y, kin[0])
    px(img, 10, 11, kin[0])
    px(img, 11, 11, kin[0])
    px(img, 12, 11, kin[0])
    px(img, 10, 14, ink[2])
    px(img, 11, 14, kin[1])
    px(img, 10, 16, kin[1])
    px(img, 11, 17, ink[2])

    # Sheet 4: Mid-right folded score (x=18..22, y=11..20)
    for y in range(12, 20):
        px(img, 18, y, kin[0])
        px(img, 19, y, wht[5])
        px(img, 20, y, kin[4])
        px(img, 21, y, kin[3])
        px(img, 22, y, kin[0])
    px(img, 19, 11, kin[0])
    px(img, 20, 11, kin[0])
    px(img, 21, 11, kin[0])
    px(img, 19, 14, ink[2])
    px(img, 20, 14, kin[1])
    px(img, 20, 16, kin[1])
    px(img, 19, 17, ink[2])

    # Sheet 3: Center foreground bi-fold ivory score (x=13..18, y=10..20)
    px(img, 15, 10, kin[0])
    px(img, 16, 10, kin[0])
    px(img, 14, 11, kin[0])
    px(img, 15, 11, wht[6])
    px(img, 16, 11, kin[4])
    px(img, 17, 11, kin[0])
    for y in range(12, 20):
        px(img, 13, y, kin[0])
        px(img, 14, y, wht[6])  # Lit left ivory fold plane
        px(img, 15, y, kin[5])  # Center fold ridge highlight
        px(img, 16, y, kin[3])  # Shaded right ivory fold plane
        px(img, 17, y, kin[4])
        px(img, 18, y, kin[0])
    # Musical staff & note dots on center score
    for nx, ny, nc in [
        (14, 13, ink[2]), (15, 13, kin[1]),
        (14, 15, kin[1]), (15, 16, ink[2]),
        (14, 18, kin[1]),
        (16, 14, kin[1]), (17, 14, ink[2]),
        (17, 17, kin[1]),
    ]:
        px(img, nx, ny, nc)

    # 5. Plump front chestnut shell curving across the lower half (y=19..29)
    # Curved front rim lip (tucking the folded scores inside)
    for x in range(4, 28):
        rim_y = 19 if (x <= 7 or x >= 24) else 20
        px(img, x, rim_y - 1, wd[0])
        if x <= 13:
            rcol = flw[5]
        elif x <= 20:
            rcol = flw[4]
        else:
            rcol = wd[4]
        px(img, x, rim_y, rcol)

    # Glossy rounded chestnut belly with curved longitudinal striations
    for y in range(20, 29):
        x1, x2 = lower_rows[y]
        for x in range(x1 + 1, x2):
            rim_y = 19 if (x <= 7 or x >= 24) else 20
            if y <= rim_y:
                continue

            if y >= 26 and 10 <= x <= 21:
                # Textured pale chestnut base patch (hilum scar)
                if x <= 14:
                    col = cha[6] if (x + y) % 2 == 0 else cha[5]
                elif x <= 18:
                    col = cha[5] if (x + y) % 2 == 0 else cha[4]
                else:
                    col = cha[3]
            else:
                # Glossy curved chestnut wood shading (top-left lit)
                if x <= 9 and y <= 23:
                    col = flw[5] if (x in (7, 8) and y in (21, 22)) else flw[4]
                elif x <= 14 and y <= 24:
                    col = flw[3] if (x % 3 != 0) else wd[4]
                elif x <= 18 and y <= 25:
                    col = wd[4] if (x % 3 != 0) else flw[2]
                elif x <= 22:
                    col = wd[3] if y <= 23 else wd[2]
                else:
                    col = wd[1]
            px(img, x, y, col)

    # Small golden song-clasp centered on the front chestnut lip
    px(img, 15, 20, yel[5])
    px(img, 16, 20, yel[4])
    px(img, 15, 21, yel[4])
    px(img, 16, 21, yel[2])
    px(img, 15, 22, yel[0])
    px(img, 16, 22, yel[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-petal-rolltop-cradle", (32, 32), build_petal_rolltop_cradle()),
        ("fa-elven-maple-seed-scales-bench", (48, 32), build_maple_seed_scales_bench()),
        ("fa-elven-chestnut-song-shell", (32, 32), build_chestnut_song_shell()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()