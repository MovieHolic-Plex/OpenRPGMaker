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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def pset(px, x, y, col, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(px, x, y, col)


def fill_ellipse(px, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                pset(px, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_taproom_corner_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    B = PAL["brick"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor
    fill_ellipse(px, 15.5, 26.2, 10.2, 2.8, SH[1])
    fill_ellipse(px, 5.5, 25.2, 2.6, 1.3, SH[1])
    fill_ellipse(px, 25.5, 25.2, 2.6, 1.3, SH[1])
    fill_ellipse(px, 15.5, 28.6, 4.8, 1.8, SH[1])
    fill_ellipse(px, 15.5, 26.2, 7.8, 2.0, SH[0])
    fill_ellipse(px, 15.5, 28.4, 3.8, 1.3, SH[0])
    hline(px, 4, 7, 25, SH[0])
    hline(px, 24, 27, 25, SH[0])

    # 2. Rear support foot & under-seat cross stretchers
    for y in range(20, 25):
        pset(px, 14, y, W[0])
        pset(px, 15, y, W[1])
        pset(px, 16, y, W[1])
        pset(px, 17, y, W[0])
    hline(px, 14, 17, 24, W[0])

    # Stretchers connecting side legs to the central front leg
    for i, x in enumerate(range(7, 13)):
        sy = 22 + (i // 3)
        pset(px, x, sy - 1, W[0])
        pset(px, x, sy, W[3] if i < 3 else W[2])
        pset(px, x, sy + 1, W[0])
    for i, x in enumerate(range(19, 25)):
        sy = 23 - (i // 3)
        pset(px, x, sy - 1, W[0])
        pset(px, x, sy, W[1])
        pset(px, x, sy + 1, W[0])

    # 3. Left & right corner legs (set back under the side corners)
    for y in range(14, 25):
        pset(px, 4, y, W[0])
        pset(px, 5, y, W[4] if y < 20 else W[3])
        pset(px, 6, y, W[2])
        pset(px, 7, y, W[0])
    pset(px, 5, 23, W[5])
    pset(px, 6, 23, W[3])
    hline(px, 4, 7, 25, W[0])

    for y in range(14, 25):
        pset(px, 24, y, W[0])
        pset(px, 25, y, W[2])
        pset(px, 26, y, W[1])
        pset(px, 27, y, W[0])
    pset(px, 25, 23, W[3])
    pset(px, 26, 23, W[2])
    hline(px, 24, 27, 25, W[0])

    # 4. Walnut seat frame & angled front aprons (foreshortened square rotated corner-forward)
    draw.polygon([(15, 9), (26, 14), (16, 20), (15, 20), (5, 14)], fill=W[2])
    for x in range(5, 27):
        if x <= 15:
            y_seam = int(round(14.0 + (x - 5) * 5.0 / 10.0))
            pset(px, x, y_seam + 1, W[4] if x < 13 else W[5])
            pset(px, x, y_seam + 2, W[3])
            pset(px, x, y_seam + 3, W[2])
            pset(px, x, y_seam + 4, W[0])
        else:
            y_seam = int(round(19.0 - (x - 16) * 5.0 / 10.0))
            pset(px, x, y_seam + 1, W[3] if x < 20 else W[2])
            pset(px, x, y_seam + 2, W[2] if x < 21 else W[1])
            pset(px, x, y_seam + 3, W[1])
            pset(px, x, y_seam + 4, W[0])
    for y in range(14, 19):
        pset(px, 5, y, W[0])
        pset(px, 26, y, W[0])

    # 5. Low wrap-around backrest inner wall (posts + wide curved splats on two rear sides)
    for x in range(5, 27):
        nx_in = (x - 15.5) / 8.2
        if abs(nx_in) <= 1.0:
            y_top = int(round(12.5 - 6.7 * math.sqrt(1.0 - nx_in * nx_in)))
        else:
            y_top = 12
        y_bot = int(round(10.0 + abs(x - 15.5) * 4.0 / 9.5)) + 1
        for y in range(y_top, y_bot + 1):
            # Fluted joinery slots separating corner posts and twin curved back splats
            if x in (8, 13, 18, 23):
                col = W[0] if y == y_top else W[1]
            elif x < 14:
                # Left-rear concave wall faces down-right (shaded under top-left light)
                col = W[1] if y <= y_top + 1 else (W[3] if x in (10, 11) else W[2])
            elif x <= 17:
                # Rear center corner post
                col = W[1] if y == y_top else (W[3] if x <= 15 else W[2])
            else:
                # Right-rear concave wall faces down-left (catches top-left light)
                if y <= y_top + 1:
                    col = W[2]
                elif x in (20, 21):
                    col = W[4]
                else:
                    col = W[3]
            pset(px, x, y, col)

    # 6. Pointed crimson cushion sitting atop the square walnut seat
    for x in range(6, 26):
        dx = abs(x - 15.5)
        y_rear = int(round(9.8 + (dx / 9.5) * 4.0))
        y_front = int(round(18.8 - (dx / 9.5) * 4.8))
        for y in range(y_rear, y_front + 1):
            if y == y_rear:
                pset(px, x, y, B[0])
            elif y == y_rear + 1:
                pset(px, x, y, B[2] if x < 17 else B[3])
            else:
                # Plump top dome lit from top-left
                if x <= 14 and y >= y_front - 2:
                    col = B[5]
                elif x <= 15:
                    col = B[4]
                elif x <= 20:
                    col = B[3]
                else:
                    col = B[2]
                pset(px, x, y, col)

        # Plump vertical front thickness of pointed cushion
        if x <= 15:
            pset(px, x, y_front, B[5] if 8 <= x <= 14 else B[4])
            pset(px, x, y_front + 1, B[3] if x >= 9 else B[2])
            pset(px, x, y_front + 2, B[0])
        else:
            pset(px, x, y_front, B[3] if x <= 18 else B[2])
            pset(px, x, y_front + 1, B[1])
            pset(px, x, y_front + 2, B[0])

    # Specular highlight along front-left cushion bolster + central button tuft
    for x in range(9, 14):
        yf = int(round(18.8 - (abs(x - 15.5) / 9.5) * 4.8))
        pset(px, x, yf - 1, B[6] if x in (10, 11, 12) else B[5])
    pset(px, 15, 13, B[1])
    pset(px, 16, 13, B[1])
    pset(px, 15, 14, B[5])
    pset(px, 14, 12, B[2])
    pset(px, 17, 12, B[2])
    pset(px, 14, 14, B[3])
    pset(px, 17, 14, B[2])
    # Pointed nose emphasis directly over front leg
    pset(px, 15, 19, B[5])
    pset(px, 16, 19, B[3])
    pset(px, 15, 20, B[3])
    pset(px, 16, 20, B[1])
    pset(px, 15, 21, B[0])
    pset(px, 16, 21, B[0])

    # 7. Curved horseshoe crest rail wrapping the two rear sides + scroll armrests
    for y in range(2, 14):
        for x in range(3, 29):
            nx = (x - 15.5) / 11.4
            ny = (y - 12.6) / 9.4
            r = math.hypot(nx, ny)
            if y <= 12 and 0.69 <= r <= 1.05:
                if r >= 0.96 or r < 0.77:
                    pset(px, x, y, W[0])
                else:
                    if x <= 14 and y <= 7 and 0.83 <= r <= 0.91 and x >= 8:
                        pset(px, x, y, W[6])
                    elif x <= 15:
                        pset(px, x, y, W[5])
                    elif x <= 20:
                        pset(px, x, y, W[4])
                    elif x <= 24:
                        pset(px, x, y, W[3])
                    else:
                        pset(px, x, y, W[2])

    # Left scroll armrest tip
    for x in range(3, 7):
        for y in range(11, 16):
            if x == 3 and 12 <= y <= 14:
                pset(px, x, y, W[0])
            elif y == 15 and 4 <= x <= 6:
                pset(px, x, y, W[0])
            elif x == 6 and 12 <= y <= 14:
                pset(px, x, y, W[0])
            elif 4 <= x <= 5 and 12 <= y <= 14:
                pset(px, x, y, W[5] if (x == 4 and y == 12) else (W[4] if y < 14 else W[3]))
    pset(px, 3, 11, W[0])

    # Right scroll armrest tip
    for x in range(25, 29):
        for y in range(11, 16):
            if x == 28 and 12 <= y <= 14:
                pset(px, x, y, W[0])
            elif y == 15 and 25 <= x <= 27:
                pset(px, x, y, W[0])
            elif x == 25 and 12 <= y <= 14:
                pset(px, x, y, W[0])
            elif 26 <= x <= 27 and 12 <= y <= 14:
                pset(px, x, y, W[3] if (x == 26 and y == 12) else (W[2] if y < 14 else W[1]))
    pset(px, 28, 11, W[0])

    # 8. Single broad front leg beneath the pointed cushion (8px wide sculpted walnut post)
    # Upper carved knee bracket (y=21..23, x=12..19)
    hline(px, 12, 19, 21, W[0])
    pset(px, 14, 21, W[4])
    pset(px, 15, 21, W[5])
    pset(px, 16, 21, W[3])
    pset(px, 17, 21, W[2])
    for y in (22, 23):
        pset(px, 12, y, W[0])
        pset(px, 13, y, W[4])
        pset(px, 14, y, W[4] if y == 23 else W[5])
        pset(px, 15, y, W[5] if y == 22 else W[6])
        pset(px, 16, y, W[3])
        pset(px, 17, y, W[2])
        pset(px, 18, y, W[1])
        pset(px, 19, y, W[0])

    # Chamfered broad central shaft (y=24..26, x=12..19 / 13..18)
    pset(px, 12, 24, W[0])
    pset(px, 19, 24, W[0])
    for y in range(24, 27):
        pset(px, 13, y, W[0])
        pset(px, 14, y, W[4])
        pset(px, 15, y, W[5])
        pset(px, 16, y, W[2])
        pset(px, 17, y, W[1])
        pset(px, 18, y, W[0])

    # Broad carved bun/block foot (y=27..29, x=12..19)
    for y in (27, 28):
        pset(px, 12, y, W[0])
        pset(px, 13, y, W[3] if y == 28 else W[4])
        pset(px, 14, y, W[4])
        pset(px, 15, y, W[5] if y == 27 else W[4])
        pset(px, 16, y, W[3] if y == 27 else W[2])
        pset(px, 17, y, W[2] if y == 27 else W[1])
        pset(px, 18, y, W[1])
        pset(px, 19, y, W[0])
    pset(px, 12, 28, W[0])
    pset(px, 19, 28, W[0])
    hline(px, 13, 18, 29, W[0])

    return img


def draw_cork_toss_target():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    O = PAL["cha"]       # Golden oak ramp (8 shades)
    C = PAL["cream"]     # Pale natural cork ramp
    IK = PAL["ink"]      # Deep void inside hole
    SH = PAL["asphalt"]  # Opaque ground contact shadow

    def x_left_at(y):
        # Smooth 3px 3/4 oblique shift from back (y=4, x=6) to front (y=16, x=3)
        return 3 + int(round((16 - y) * 3.0 / 12.0))

    # 1. Ground contact shadow beneath both wedge feet & board overhang
    for y in range(22, 30):
        for x in range(3, 30):
            # Left wedge shadow + right wedge receding base shadow + under-board shadow
            in_left = (3 <= x <= 11 and 25 <= y <= 29)
            in_right = (18 <= x <= 29 and 22 <= y <= 29 and (x + y >= 43) and (x + y <= 54))
            in_bridge = (9 <= x <= 20 and 24 <= y <= 27)
            if in_left or in_right or in_bridge:
                core = (
                    (4 <= x <= 9 and 26 <= y <= 28)
                    or (19 <= x <= 27 and 23 <= y <= 28 and 44 <= x + y <= 52)
                    or (10 <= x <= 19 and 25 <= y <= 26)
                )
                pset(px, x, y, SH[0] if core else SH[1])

    # 2. Under-board shadow & receding inner cheek of left wedge foot
    hline(px, 9, 18, 22, O[0])
    hline(px, 9, 18, 23, O[1])
    for y in range(22, 26):
        pset(px, 9, y, O[1])
        pset(px, 10, y, O[1] if y < 25 else O[0])
        pset(px, 11, y, O[0])

    # 3. Left wedge foot front toe (x=3..8, y=22..28)
    for y in range(22, 28):
        pset(px, 3, y, O[0])
        pset(px, 8, y, O[0])
        for x in range(4, 8):
            if y == 22:
                col = O[2]
            elif y == 23:
                col = O[5] if x <= 6 else O[4]  # Angled wedge nose bevel
            elif y <= 26:
                col = O[4] if x <= 5 else O[3]
            else:
                col = O[2]
            pset(px, x, y, col)
    hline(px, 3, 8, 28, O[0])

    # 4. Right wedge foot: front toe (x=19..24, y=22..28) + tall triangular side wedge (x=24..28)
    for y in range(22, 28):
        pset(px, 19, y, O[0])
        for x in range(20, 24):
            if y == 22:
                col = O[1]
            elif y == 23:
                col = O[4] if x <= 21 else O[3]
            elif y <= 26:
                col = O[3] if x <= 21 else O[2]
            else:
                col = O[1]
            pset(px, x, y, col)
    hline(px, 19, 24, 28, O[0])

    # Right side plane: sloping board edge thickness + tall triangular wedge foot below it
    # Column-by-column from front-right (x=24) back to raised rear-right (x=28)
    side_cols = [
        # (x, y_board_top, y_seam, y_floor)
        (24, 16, 21, 28),
        (25, 13, 17, 26),
        (26, 9, 13, 25),
        (27, 5, 9, 23),
        (28, 6, 10, 22),
    ]
    for x, yb, ys, yf in side_cols:
        for y in range(yb, yf + 1):
            if x == 28 or y == yf or y == yb:
                pset(px, x, y, O[0])
            elif y < ys:
                # Sloping oak board right-side thickness
                pset(px, x, y, O[3] if y == yb + 1 else O[2])
            elif y == ys:
                # Crisp carpenter joint between board underside and wedge foot
                pset(px, x, y, O[0])
            else:
                # Triangular oak wedge side face (tall at rear, tapering forward)
                pset(px, x, y, O[2] if (y - ys) <= 3 and x <= 26 else O[1])

    # 5. Sloping oak game board top plane (y=4..15)
    for y in range(4, 16):
        xl = x_left_at(y)
        xr = xl + 21
        for x in range(xl, xr + 1):
            if y == 4 or x == xl or x == xr:
                pset(px, x, y, O[0])
            else:
                # Lengthwise plank offset relative to left edge
                rel_x = x - xl
                # Base lighting: bright top-left near raised end, deeper golden oak right/bottom
                if y == 5:
                    col = O[7] if rel_x <= 7 else (O[6] if rel_x <= 15 else O[5])
                elif rel_x in (5, 10, 16):
                    # Subtle lengthwise oak plank seams
                    col = O[4] if (x + y < 24) else O[3]
                elif x + y <= 21:
                    col = O[6]
                elif x + y <= 30:
                    col = O[5]
                else:
                    col = O[4]
                pset(px, x, y, col)
        # Bevel highlight along right board edge where top plane meets right side wall
        if y >= 5:
            pset(px, xr - 1, y, O[4] if y > 10 else O[5])

    # Subtle oak woodgrain streaks on deck
    pset(px, 8, 8, O[5])
    pset(px, 8, 9, O[5])
    pset(px, 11, 11, O[6])
    pset(px, 22, 7, O[4])
    pset(px, 21, 12, O[3])

    # 6. One broad round hole near the raised end (foreshortened 8x5 round bore at x=13..20, y=6..10)
    hole_rows = {
        6: (14, 19),
        7: (13, 20),
        8: (13, 20),
        9: (13, 20),
        10: (14, 19),
    }
    # Outer beveled rim on the oak surface
    hline(px, 14, 19, 5, O[4])
    hline(px, 14, 19, 11, O[6])
    pset(px, 16, 11, O[7])
    pset(px, 17, 11, O[7])
    pset(px, 21, 8, O[6])
    pset(px, 21, 9, O[6])

    for y, (hx0, hx1) in hole_rows.items():
        for x in range(hx0, hx1 + 1):
            is_border = (
                y in (6, 10)
                or x in (hx0, hx1)
                or (y == 7 and x in (hx0, hx1))
                or (y == 9 and x in (hx0, hx1))
            )
            if is_border:
                pset(px, x, y, O[0])
            elif y == 7:
                # Visible inner oak bore thickness along upper wall of hole
                pset(px, x, y, O[1] if x <= 16 else O[2])
            elif y == 8 and x in (14, 19):
                pset(px, x, y, O[1] if x == 14 else O[2])
            else:
                # Deep hollow dark void beneath board
                pset(px, x, y, IK[0] if y == 9 else O[0])

    # Clean inner oak bore wall so 8x5 hole looks thick and round
    for x in range(15, 19):
        pset(px, x, 7, O[2] if x >= 17 else O[1])
        pset(px, x, 8, IK[0])
        pset(px, x, 9, IK[0])

    # 7. Three chunky corks gathered against the low front lip (y=11..15)
    # Drop shadows cast to the right/bottom on the lower deck
    pset(px, 10, 15, O[2])
    pset(px, 15, 15, O[2])
    pset(px, 20, 14, O[2])
    pset(px, 20, 15, O[1])
    pset(px, 21, 15, O[2])

    # Cork 1 (left: x=5..9, y=12..15 — chunky sideways cork cylinder)
    for x in range(5, 10):
        pset(px, x, 12, C[0])
        pset(px, x, 15, C[0])
    for y in range(12, 16):
        pset(px, 5, y, C[0])
        pset(px, 9, y, C[0])
    pset(px, 6, 13, C[5])
    pset(px, 6, 14, C[4])
    pset(px, 7, 13, C[6])
    pset(px, 8, 13, C[5])
    pset(px, 7, 14, C[3])
    pset(px, 8, 14, C[2])

    # Cork 2 (center-left: x=10..14, y=11..15 — slightly taller angled chunky stopper)
    hline(px, 11, 13, 11, C[0])
    hline(px, 10, 14, 15, C[0])
    for y in range(12, 15):
        pset(px, 10, y, C[0])
        pset(px, 14, y, C[0])
    pset(px, 11, 12, C[6])
    pset(px, 12, 12, C[6])
    pset(px, 13, 12, C[5])
    pset(px, 11, 13, C[5])
    pset(px, 12, 13, C[4])
    pset(px, 13, 13, C[2])
    pset(px, 11, 14, C[3])
    pset(px, 12, 14, C[1])  # Natural cork pore fleck
    pset(px, 13, 14, C[2])

    # Cork 3 (center-right: x=15..19, y=12..15 — chunky cork resting against lip)
    hline(px, 15, 19, 12, C[0])
    hline(px, 15, 19, 15, C[0])
    for y in range(12, 16):
        pset(px, 15, y, C[0])
        pset(px, 19, y, C[0])
    pset(px, 16, 13, C[6])
    pset(px, 17, 13, C[5])
    pset(px, 18, 13, C[3])
    pset(px, 16, 14, C[4])
    pset(px, 17, 14, C[2])
    pset(px, 18, 14, C[1])

    # 8. Low front lip (y=16) & sturdy oak front board apron (y=17..21)
    pset(px, 3, 16, O[0])
    pset(px, 24, 16, O[0])
    for x in range(4, 24):
        # Bright top rail of the raised low front lip cradling the gathered corks
        pset(px, x, 16, O[7] if x <= 9 else (O[6] if x <= 17 else O[5]))

    for y in range(17, 22):
        for x in range(3, 25):
            if x in (3, 24) or y == 21:
                pset(px, x, y, O[0])
            elif y == 17:
                # Subtle lip molding seam below the raised lip top
                pset(px, x, y, O[3] if x <= 16 else O[2])
            else:
                if x <= 10:
                    col = O[5] if y == 18 else O[4]
                elif x <= 18:
                    col = O[4] if y == 18 else O[3]
                else:
                    col = O[3] if y == 18 else O[2]
                pset(px, x, y, col)

    # Oak joinery dowel pegs on front fascia
    pset(px, 5, 19, O[1])
    pset(px, 22, 19, O[1])

    return img


def draw_split_pea_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    W = PAL["wood"]      # Tall oval wooden coopered bin body
    ST = PAL["steel"]    # Curved iron/steel cooperage hoops
    G = PAL["green"]     # Domed green lid
    CD = PAL["cedar"]    # Projecting warm wooden scoop
    Y = PAL["yellow"]    # Yellow split peas
    IK = PAL["ink"]      # Deep bin interior cavity
    SH = PAL["asphalt"]  # Opaque ground contact shadow

    # 1. Oval floor contact shadow (with slight forward bulge under projecting scoop)
    fill_ellipse(px, 15.5, 27.6, 9.6, 2.2, SH[1])
    fill_ellipse(px, 15.5, 28.8, 5.8, 1.5, SH[1])
    fill_ellipse(px, 15.5, 27.5, 7.6, 1.6, SH[0])
    fill_ellipse(px, 15.5, 28.5, 4.5, 1.1, SH[0])

    # 2. Tall oval wooden bin body (x=7..24, y=9..28)
    def bin_bottom_y(x):
        # Curved oval base of cylinder
        nx = (x - 15.5) / 9.0
        return int(round(25.6 + 2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    def lid_rim_y(x):
        # Curved overhanging front rim of the oval green lid
        nx = (x - 15.5) / 10.0
        return int(round(8.2 + 2.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    for x in range(7, 25):
        yb = bin_bottom_y(x)
        yt = 9
        for y in range(yt, yb + 1):
            if x in (7, 24) or y == yb:
                pset(px, x, y, W[0])
            else:
                # Vertical coopered wood staves + cylindrical top-left lighting
                if x in (11, 15, 19):
                    # Stave groove lines
                    base = 3 if x == 11 else (2 if x == 15 else 1)
                elif x <= 9:
                    base = 4
                elif x <= 13:
                    base = 5
                elif x <= 17:
                    base = 4 if y < 20 else 3
                elif x <= 21:
                    base = 3 if x == 18 else 2
                else:
                    base = 1

                # Cast shadow directly beneath overhanging domed green lid
                if y <= lid_rim_y(x) + 1:
                    base = max(1, base - 2)
                pset(px, x, y, W[base])

    # Curved steel cooperage hoops (upper hoop ~y=12..14, lower hoop ~y=25..27)
    for x in range(7, 25):
        nx = (x - 15.5) / 9.0
        curve = int(round(1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for hy_base in (12, 24):
            hy = hy_base + curve
            for dy in (0, 1):
                yy = hy + dy
                if yy < bin_bottom_y(x):
                    if x in (7, 24):
                        pset(px, x, yy, ST[0])
                    else:
                        if x <= 9:
                            sc = ST[3]
                        elif x <= 13:
                            sc = ST[5] if dy == 0 else ST[4]
                        elif x <= 17:
                            sc = ST[4] if dy == 0 else ST[3]
                        elif x <= 21:
                            sc = ST[2]
                        else:
                            sc = ST[1]
                        pset(px, x, yy, sc)
        # Rivets on upper steel hoop
        if x in (10, 21):
            hy = 12 + curve
            pset(px, x, hy, ST[6] if x == 10 else ST[3])

    # 3. Domed green lid (x=6..25, y=3..11) + turned wooden knob on top (x=14..17, y=2..4)
    for y in range(3, 12):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.8
            if abs(nx) > 1.0:
                continue
            y_bot = lid_rim_y(x)
            y_top = int(round(7.8 - 4.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y_top <= y <= y_bot:
                if x in (6, 25) or y == y_top or y == y_bot:
                    pset(px, x, y, G[0])
                elif y == y_bot - 1:
                    # Overhanging rolled lid rim band
                    if x <= 13:
                        pset(px, x, y, G[4])
                    elif x <= 19:
                        pset(px, x, y, G[3])
                    else:
                        pset(px, x, y, G[2])
                elif y == y_bot - 2:
                    # Subtle crease above rolled lid rim
                    pset(px, x, y, G[2] if x <= 16 else G[1])
                else:
                    # Smooth 3D dome shaded from top-left
                    lx = (x - 12.0) / 8.0
                    ly = (y - 5.0) / 4.5
                    d = math.hypot(lx, ly)
                    if d < 0.36:
                        col = G[5]
                    elif d < 0.80:
                        col = G[4]
                    elif d < 1.25:
                        col = G[3]
                    elif d < 1.65:
                        col = G[2]
                    else:
                        col = G[1]
                    pset(px, x, y, col)

    # Turned wooden finial knob centered atop the green dome
    hline(px, 15, 16, 2, W[0])
    pset(px, 14, 3, W[0])
    pset(px, 15, 3, W[5])
    pset(px, 16, 3, W[3])
    pset(px, 17, 3, W[0])
    pset(px, 15, 4, W[2])
    pset(px, 16, 4, W[1])
    pset(px, 17, 4, G[2])

    # 4. Crescent cut low in the front of the bin (x=10..21, y=15..19)
    for x in range(10, 22):
        nx = (x - 15.5) / 6.0
        y_arch = int(round(18.6 - 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        # Cut wooden upper rim & dark crescent interior shadow tapering to sharp side horns
        pset(px, x, y_arch, W[0])
        for y in range(y_arch + 1, 20):
            pset(px, x, y, IK[0] if y >= y_arch + 2 else W[0])

    # Cast shadow beneath the projecting wooden scoop onto lower bin staves & bottom hoop
    for x in range(10, 22):
        nx = (x - 15.5) / 6.2
        y_sc_bot = int(round(24.2 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        if y_sc_bot + 1 < bin_bottom_y(x):
            pset(px, x, y_sc_bot + 1, W[0] if x not in (10, 21) else W[1])

    # 5. Projecting wooden scoop (x=8..23, y=18..26) brimming with yellow split peas
    # First fill the heaped bed of yellow split peas (x=10..21, y=18..23)
    # Note: y_peas_top curves gently so the dark opening above it forms a crisp crescent
    random.seed(42)
    pea_map = [
        # deterministic rich split-pea grain texture indices into Y[1..5]
        [2, 3, 4, 3, 4, 3, 2, 3, 2, 2, 1, 1],
        [3, 5, 4, 5, 4, 3, 4, 3, 4, 3, 2, 2],
        [4, 4, 5, 3, 5, 4, 3, 4, 2, 3, 3, 2],
        [3, 5, 3, 4, 4, 5, 3, 2, 4, 3, 2, 1],
        [2, 3, 4, 5, 3, 4, 4, 3, 3, 2, 2, 1],
        [2, 3, 3, 4, 4, 3, 2, 3, 2, 2, 1, 1],
    ]
    for x in range(10, 22):
        nx = (x - 15.5) / 6.0
        # Shallow concave curve at top of pea pile preserves a 3px-deep crescent opening above
        y_p_top = int(round(18.8 - 1.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_p_bot = int(round(21.6 + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(y_p_top, y_p_bot + 1):
            if y == y_p_top:
                # Peas emerging out of the shadowed crescent opening
                idx = 1 if x in (10, 20, 21) else (3 if x <= 15 else 2)
            else:
                ry = min(len(pea_map) - 1, max(0, y - 18))
                rx = min(11, max(0, x - 10))
                idx = pea_map[ry][rx]
            pset(px, x, y, Y[idx])

    # Extra crisp individual split-pea highlights on the lit front-left heap
    pset(px, 12, 19, Y[5])
    pset(px, 14, 19, Y[5])
    pset(px, 13, 20, Y[5])
    pset(px, 15, 20, Y[5])
    pset(px, 12, 21, Y[5])
    pset(px, 16, 21, Y[4])
    pset(px, 13, 21, Y[2])  # Split-pea crevice dot
    pset(px, 16, 20, Y[2])  # Split-pea crevice dot
    pset(px, 18, 21, Y[2])  # Split-pea crevice dot

    # Left projecting cedar cheek of scoop (x=8..10, y=18..24)
    pset(px, 9, 18, CD[0])
    pset(px, 8, 19, CD[0])
    pset(px, 9, 19, CD[5])
    pset(px, 8, 20, CD[0])
    pset(px, 9, 20, CD[6])
    pset(px, 10, 20, CD[4])
    pset(px, 8, 21, CD[0])
    pset(px, 9, 21, CD[5])
    pset(px, 10, 21, CD[3])
    pset(px, 8, 22, CD[0])
    pset(px, 9, 22, CD[4])
    pset(px, 10, 22, CD[5])
    pset(px, 9, 23, CD[0])
    pset(px, 9, 24, CD[0])

    # Right projecting cedar cheek of scoop (x=21..23, y=18..24)
    pset(px, 22, 18, CD[0])
    pset(px, 23, 19, CD[0])
    pset(px, 22, 19, CD[3])
    pset(px, 23, 20, CD[0])
    pset(px, 22, 20, CD[4])
    pset(px, 21, 20, CD[2])
    pset(px, 23, 21, CD[0])
    pset(px, 22, 21, CD[3])
    pset(px, 21, 21, CD[1])
    pset(px, 23, 22, CD[0])
    pset(px, 22, 22, CD[2])
    pset(px, 21, 22, CD[3])
    pset(px, 22, 23, CD[0])
    pset(px, 22, 24, CD[0])

    # Curved projecting front lip & bowl front face of wooden scoop (x=10..21, y=22..26)
    for x in range(10, 22):
        nx = (x - 15.5) / 6.2
        y_lip = int(round(21.8 + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_bot = y_lip + 3
        # Top edge of curved scoop front rim
        if x <= 14:
            lip_col = CD[6] if x in (12, 13) else CD[5]
        elif x <= 18:
            lip_col = CD[5] if x <= 16 else CD[4]
        else:
            lip_col = CD[3]
        pset(px, x, y_lip, lip_col)

        # Exterior vertical front bowl thickness of projecting scoop
        pset(px, x, y_lip + 1, CD[4] if x <= 14 else (CD[3] if x <= 18 else CD[2]))
        pset(px, x, y_lip + 2, CD[3] if x <= 13 else (CD[2] if x <= 17 else CD[1]))
        pset(px, x, y_bot, CD[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-taproom-corner-chair", (32, 32), draw_taproom_corner_chair()),
        ("fa-cork-toss-target", (32, 32), draw_cork_toss_target()),
        ("fa-split-pea-bin", (32, 32), draw_split_pea_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(pathlib.Path(out_dir)), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()