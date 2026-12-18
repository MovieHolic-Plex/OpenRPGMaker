import os
import sys
from PIL import Image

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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgba[:3] for cols in P.values() for rgba in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def draw_caravan_pillow_pannier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    straw = P["straw"]
    cedar = P["cedar"]
    wood = P["wood"]
    cream = P["cream"]
    red = P["red"]
    teal = P["teal"]
    blue = P["blue"]
    yellow = P["yellow"]
    orange = P["orange"]
    pavement = P["pavement"]
    asphalt = P["asphalt"]

    # 1. Soft opaque contact shadow under the rounded basket base
    hspan(img, 6, 26, 28, pavement[1])
    hspan(img, 8, 24, 28, asphalt[0])
    hspan(img, 7, 26, 29, pavement[1])
    hspan(img, 10, 23, 29, pavement[0])

    # 2. Basket back rim & dark interior cavity (behind cushions)
    hspan(img, 5, 26, 8, straw[0])
    hspan(img, 3, 28, 9, straw[0])
    hspan(img, 4, 6, 9, straw[3])
    hspan(img, 25, 27, 9, straw[2])
    hspan(img, 6, 25, 9, wood[0])

    for y in range(10, 15):
        hspan(img, 2, 29, y, wood[0])
        put(img, 2, y, straw[0])
        put(img, 3, y, straw[4] if y <= 12 else straw[3])
        put(img, 4, y, straw[2])
        put(img, 27, y, straw[1])
        put(img, 28, y, straw[2] if y <= 11 else straw[1])
        put(img, 29, y, straw[0])

    # 3. Cushion A: Back-left horizontal rectangular cream/sand kilim cushion (x=4..17, y=2..7)
    hspan(img, 7, 15, 2, cream[0])
    put(img, 5, 3, cream[0])
    put(img, 6, 3, cream[0])
    hspan(img, 7, 11, 3, cream[6])
    hspan(img, 12, 15, 3, cream[5])
    put(img, 16, 3, cream[0])

    # Pinched top-left pillow ear & patterned horizontal top face
    put(img, 4, 4, cream[0])
    put(img, 5, 4, cream[6])
    put(img, 6, 4, cream[5])
    row4_pat = [red[3], cream[6], teal[2], cream[5], red[3], cream[5], teal[2], cream[4], red[2]]
    for i, col in enumerate(row4_pat):
        put(img, 7 + i, 4, col)
    put(img, 16, 4, cream[3])
    put(img, 17, 4, cream[0])

    put(img, 4, 5, cream[0])
    put(img, 5, 5, cream[5])
    row5_pat = [cream[5], red[3], cream[5], red[2], cream[4], red[2], cream[4], red[2], cream[3], cream[3]]
    for i, col in enumerate(row5_pat):
        put(img, 6 + i, 5, col)
    put(img, 16, 5, cream[2])
    put(img, 17, 5, cream[0])

    put(img, 5, 6, cream[0])
    hspan(img, 6, 11, 6, cream[4])
    hspan(img, 12, 16, 6, cream[3])

    # 4. Cushion B: Back-right horizontal rectangular royal-blue brocade cushion (x=15..28, y=3..9)
    hspan(img, 17, 25, 3, blue[0])
    put(img, 15, 4, blue[0])
    put(img, 16, 4, blue[0])
    hspan(img, 17, 21, 4, blue[4])
    hspan(img, 22, 25, 4, blue[3])
    put(img, 26, 4, blue[0])
    put(img, 27, 4, blue[0])

    put(img, 14, 5, blue[0])
    hspan(img, 15, 17, 5, blue[4])
    put(img, 18, 5, blue[5])
    hspan(img, 19, 24, 5, blue[3])
    hspan(img, 25, 26, 5, blue[2])
    put(img, 27, 5, blue[0])

    # Horizontal gold brocade band across blue cushion's broad top face
    put(img, 14, 6, blue[0])
    put(img, 15, 6, blue[3])
    b_pat6 = [yellow[4], cream[5], blue[3], yellow[4], cream[4], blue[2], yellow[3], cream[4], yellow[3], blue[2]]
    for i, col in enumerate(b_pat6):
        put(img, 16 + i, 6, col)
    put(img, 26, 6, blue[2])
    put(img, 27, 6, blue[0])

    put(img, 15, 7, blue[0])
    b_pat7 = [blue[3], yellow[4], blue[2], yellow[3], blue[2], yellow[3], blue[2], yellow[2], blue[1], blue[1]]
    for i, col in enumerate(b_pat7):
        put(img, 16 + i, 7, col)
    put(img, 26, 7, blue[1])
    put(img, 27, 7, blue[0])

    hspan(img, 16, 25, 8, blue[1])
    put(img, 26, 8, blue[2])
    put(img, 27, 8, blue[1])
    put(img, 28, 8, blue[0])

    # 5. Cushion D: Front-right horizontal rectangular emerald-teal cushion (x=15..27, y=8..14)
    hspan(img, 17, 25, 8, teal[0])
    put(img, 15, 9, teal[0])
    put(img, 16, 9, teal[0])
    hspan(img, 17, 19, 9, teal[5])
    hspan(img, 20, 23, 9, teal[4])
    put(img, 24, 9, teal[3])
    put(img, 25, 9, teal[2])
    put(img, 26, 9, teal[0])

    # Horizontal woven cream & orange geometric stripe on top plane
    put(img, 15, 10, teal[0])
    put(img, 16, 10, teal[4])
    d_pat10 = [cream[5], orange[4], cream[5], teal[3], cream[4], orange[3], cream[4], teal[2], cream[3]]
    for i, col in enumerate(d_pat10):
        put(img, 17 + i, 10, col)
    put(img, 26, 10, teal[0])

    put(img, 15, 11, teal[0])
    d_pat11 = [cream[4], orange[3], cream[5], orange[3], cream[4], orange[3], cream[4], orange[2], cream[3], teal[2]]
    for i, col in enumerate(d_pat11):
        put(img, 16 + i, 11, col)
    put(img, 26, 11, teal[0])

    put(img, 15, 12, teal[0])
    hspan(img, 16, 20, 12, teal[3])
    hspan(img, 21, 24, 12, teal[2])
    put(img, 25, 12, teal[1])
    put(img, 26, 12, teal[0])

    # Plump front roll of teal cushion
    hspan(img, 16, 21, 13, teal[2])
    hspan(img, 22, 25, 13, teal[1])
    put(img, 26, 13, teal[0])
    hspan(img, 16, 23, 14, teal[1])

    # 6. Cushion C: Front-left horizontal rectangular crimson-red kilim cushion (x=3..16, y=7..14)
    hspan(img, 6, 14, 7, red[0])
    put(img, 4, 8, red[0])
    put(img, 5, 8, red[0])
    hspan(img, 6, 9, 8, red[5])
    hspan(img, 10, 13, 8, red[4])
    put(img, 14, 8, red[3])
    put(img, 15, 8, red[0])

    # Broad top plane with horizontal cream/gold diamond kilim motif
    put(img, 3, 9, red[0])
    put(img, 4, 9, red[4])
    put(img, 5, 9, red[5])
    c_pat9 = [yellow[4], cream[6], yellow[4], red[4], yellow[4], cream[5], yellow[4], red[3], yellow[3]]
    for i, col in enumerate(c_pat9):
        put(img, 6 + i, 9, col)
    put(img, 15, 9, red[2])
    put(img, 16, 9, red[0])

    put(img, 3, 10, red[0])
    put(img, 4, 10, red[4])
    c_pat10 = [yellow[4], cream[5], red[3], cream[5], yellow[4], cream[5], red[3], cream[4], yellow[3], cream[4]]
    for i, col in enumerate(c_pat10):
        put(img, 5 + i, 10, col)
    put(img, 15, 10, red[2])
    put(img, 16, 10, red[0])

    put(img, 3, 11, red[0])
    hspan(img, 4, 10, 11, red[3])
    put(img, 6, 11, yellow[4])
    put(img, 7, 11, cream[5])
    put(img, 8, 11, yellow[3])
    put(img, 10, 11, yellow[3])
    put(img, 11, 11, cream[4])
    put(img, 12, 11, yellow[3])
    hspan(img, 13, 15, 11, red[2])
    put(img, 16, 11, red[0])

    # Plump front roll of red cushion
    put(img, 3, 12, red[0])
    hspan(img, 4, 10, 12, red[2])
    hspan(img, 11, 15, 12, red[1])
    put(img, 16, 12, red[0])

    hspan(img, 5, 13, 13, red[1])
    hspan(img, 14, 15, 13, red[1])
    put(img, 16, 13, red[0])
    hspan(img, 8, 14, 14, red[1])
    put(img, 15, 14, red[0])

    # 7. Wide flared woven reed basket (front rim + tapered wicker body + rolled base)
    body_bounds = {
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }

    def front_rim_y(x):
        if x in (2, 29):
            return 11
        if x in (3, 28):
            return 12
        if x in (4, 5, 26, 27):
            return 13
        if x in (6, 7, 8, 23, 24, 25):
            return 14
        return 15

    # Draw woven body below the front braided rim
    for y in range(12, 29):
        xl, xr = body_bounds[y]
        w = max(1, xr - xl)
        for x in range(xl, xr + 1):
            yr = front_rim_y(x)
            if y < yr + 2:
                continue

            # Bottom outline
            if y == 28:
                put(img, x, y, straw[0] if x <= 14 else wood[0])
                continue

            # Left / right tapered silhouette outlines
            if x == xl:
                put(img, x, y, straw[0])
                continue
            if x == xr:
                put(img, x, y, wood[0] if y >= 18 else straw[0])
                continue
            if y == 27 and (x == xl + 1 or x == xr - 1):
                put(img, x, y, straw[0] if x == xl + 1 else wood[0])
                continue

            u = (x - xl) / float(w)

            # Rolled braided base foot-ring (y = 26..27)
            if y in (26, 27):
                twist = (x + y) % 3
                if u < 0.42:
                    col = straw[3] if (y == 26 and twist != 2) else straw[2]
                elif u < 0.72:
                    col = straw[2] if (y == 26 and twist != 2) else straw[1]
                else:
                    col = straw[1] if (y == 26 and twist == 0) else straw[0]
                put(img, x, y, col)
                continue

            # Overhang shadow directly beneath the thick braided front rim
            if y == yr + 2:
                if u < 0.45:
                    put(img, x, y, straw[2] if (x % 2 == 0) else straw[1])
                elif u < 0.75:
                    put(img, x, y, straw[1])
                else:
                    put(img, x, y, straw[0])
                continue

            # Staggered 4px reed basketweave across flared front face
            phase = (y % 2) * 2
            cell = (x + phase) % 4

            if u < 0.12:
                # Subtle left cylinder turn
                col = straw[3] if cell in (0, 1) else straw[2]
            elif u < 0.44:
                # Top-left lit reed weave
                if cell == 0:
                    col = straw[5] if y <= 23 else straw[4]
                elif cell == 1:
                    col = straw[4]
                elif cell == 2:
                    col = cedar[4]
                else:
                    col = straw[2]
            elif u < 0.70:
                # Warm golden midtone reed weave
                if cell == 0:
                    col = straw[4] if y <= 23 else straw[3]
                elif cell == 1:
                    col = straw[3]
                elif cell == 2:
                    col = cedar[3]
                else:
                    col = straw[1]
            elif u < 0.88:
                # Shaded right curve
                if cell == 0:
                    col = straw[2]
                elif cell == 1:
                    col = cedar[2]
                elif cell == 2:
                    col = straw[1]
                else:
                    col = straw[0]
            else:
                # Deep right core shadow
                col = straw[1] if cell in (0, 1) else straw[0]

            put(img, x, y, col)

    # Draw thick 2-row braided reed front rim + inner top lip
    for x in range(2, 30):
        yr = front_rim_y(x)

        # Inner top lip crease separating rim from nestled cushions
        if 4 <= x <= 27:
            put(img, x, yr - 1, straw[1] if x <= 19 else straw[0])

        # Outer left/right rim outlines
        if x == 2:
            for ry in range(11, 16):
                put(img, 2, ry, straw[0])
            continue
        if x == 29:
            for ry in range(11, 16):
                put(img, 29, ry, wood[0] if ry >= 14 else straw[0])
            continue

        # Upper half of diagonal rope-braid rim (yr)
        t_top = x % 3
        if t_top in (0, 1):
            if x < 13:
                c_top = straw[5]
            elif x < 21:
                c_top = straw[4]
            elif x < 26:
                c_top = straw[3]
            else:
                c_top = straw[2]
        else:
            if x < 14:
                c_top = straw[3]
            elif x < 22:
                c_top = straw[2]
            else:
                c_top = straw[1]
        put(img, x, yr, c_top)

        # Lower half of diagonal rope-braid rim (yr + 1)
        t_bot = (x - 1) % 3
        if t_bot in (0, 1):
            if x < 13:
                c_bot = straw[4] if t_bot == 0 else cedar[4]
            elif x < 21:
                c_bot = straw[3] if t_bot == 0 else cedar[3]
            elif x < 26:
                c_bot = straw[2]
            else:
                c_bot = straw[1]
        else:
            if x < 14:
                c_bot = straw[2]
            elif x < 22:
                c_bot = straw[1]
            else:
                c_bot = straw[0]
        put(img, x, yr + 1, c_bot)

    # 8. Pillow corners & tassels hanging over the braided rim (drawn over the rim)

    # Tassel 1: Front-left corner of Crimson Red cushion spilling over left-front rim -> Gold tassel
    put(img, 2, 11, red[0])
    put(img, 3, 11, red[3])
    put(img, 4, 11, red[3])
    put(img, 2, 12, red[0])
    put(img, 3, 12, red[2])
    put(img, 4, 12, red[1])

    put(img, 2, 13, yellow[0])
    put(img, 3, 13, yellow[5])
    put(img, 4, 13, yellow[0])

    put(img, 2, 14, yellow[0])
    put(img, 3, 14, orange[3])
    put(img, 4, 14, straw[0])

    put(img, 1, 15, yellow[0])
    put(img, 2, 15, yellow[5])
    put(img, 3, 15, yellow[4])
    put(img, 4, 15, yellow[0])
    put(img, 5, 15, straw[0])

    put(img, 1, 16, yellow[0])
    put(img, 2, 16, yellow[4])
    put(img, 3, 16, orange[3])
    put(img, 4, 16, yellow[0])
    put(img, 5, 16, straw[0])

    put(img, 2, 17, yellow[0])
    put(img, 3, 17, yellow[2])
    put(img, 4, 17, yellow[0])

    # Tassel 2: Front-right corner of Crimson Red cushion hanging over center-front rim -> Crimson & Gold tassel
    put(img, 13, 13, red[2])
    put(img, 14, 13, red[2])
    put(img, 15, 13, red[1])
    put(img, 16, 13, red[0])

    put(img, 13, 14, red[0])
    put(img, 14, 14, red[3])
    put(img, 15, 14, red[2])
    put(img, 16, 14, red[0])

    put(img, 13, 15, yellow[0])
    put(img, 14, 15, yellow[5])
    put(img, 15, 15, yellow[3])
    put(img, 16, 15, straw[0])

    put(img, 13, 16, red[0])
    put(img, 14, 16, orange[4])
    put(img, 15, 16, red[0])
    put(img, 16, 16, straw[0])

    put(img, 12, 17, red[0])
    put(img, 13, 17, red[5])
    put(img, 14, 17, red[4])
    put(img, 15, 17, red[2])
    put(img, 16, 17, red[0])
    put(img, 17, 17, straw[0])

    put(img, 12, 18, red[0])
    put(img, 13, 18, red[4])
    put(img, 14, 18, red[3])
    put(img, 15, 18, red[1])
    put(img, 16, 18, red[0])
    put(img, 17, 18, straw[0])

    put(img, 12, 19, red[0])
    put(img, 13, 19, red[3])
    put(img, 14, 19, red[0])
    put(img, 15, 19, red[2])
    put(img, 16, 19, red[0])

    put(img, 13, 20, red[0])
    put(img, 15, 20, red[0])

    # Tassel 3: Front-right corner of Emerald-Teal cushion hanging over front-right rim -> Cream & Gold tassel
    put(img, 22, 13, teal[2])
    put(img, 23, 13, teal[3])
    put(img, 24, 13, teal[2])
    put(img, 25, 13, teal[0])

    put(img, 22, 14, teal[0])
    put(img, 23, 14, teal[2])
    put(img, 24, 14, teal[1])
    put(img, 25, 14, teal[0])

    put(img, 22, 15, yellow[0])
    put(img, 23, 15, yellow[5])
    put(img, 24, 15, yellow[3])
    put(img, 25, 15, wood[0])

    put(img, 22, 16, yellow[0])
    put(img, 23, 16, teal[4])
    put(img, 24, 16, yellow[0])
    put(img, 25, 16, wood[0])

    put(img, 21, 17, yellow[0])
    put(img, 22, 17, cream[6])
    put(img, 23, 17, yellow[5])
    put(img, 24, 17, cream[4])
    put(img, 25, 17, yellow[0])
    put(img, 26, 17, wood[0])

    put(img, 21, 18, yellow[0])
    put(img, 22, 18, cream[5])
    put(img, 23, 18, yellow[4])
    put(img, 24, 18, cream[3])
    put(img, 25, 18, yellow[0])
    put(img, 26, 18, wood[0])

    put(img, 21, 19, yellow[0])
    put(img, 22, 19, cream[4])
    put(img, 23, 19, yellow[0])
    put(img, 24, 19, cream[2])
    put(img, 25, 19, yellow[0])

    put(img, 22, 20, yellow[0])
    put(img, 24, 20, yellow[0])

    # Tassel 4: Outer-right corner of Royal-Blue cushion hanging over far-right rim -> Gold & Orange tassel
    put(img, 26, 9, blue[0])
    put(img, 27, 9, blue[2])
    put(img, 28, 9, blue[1])
    put(img, 29, 9, blue[0])

    put(img, 27, 10, yellow[0])
    put(img, 28, 10, yellow[4])
    put(img, 29, 10, yellow[0])

    put(img, 27, 11, yellow[0])
    put(img, 28, 11, orange[3])
    put(img, 29, 11, yellow[0])

    put(img, 27, 12, yellow[0])
    put(img, 28, 12, yellow[4])
    put(img, 29, 12, orange[3])
    put(img, 30, 12, yellow[0])

    put(img, 27, 13, yellow[0])
    put(img, 28, 13, yellow[3])
    put(img, 29, 13, orange[2])
    put(img, 30, 13, yellow[0])

    put(img, 28, 14, yellow[0])
    put(img, 29, 14, yellow[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_caravan_pillow_pannier()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-caravan-pillow-pannier.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()