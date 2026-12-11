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


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x1, x2, y, rgb):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, rgb)


def vline(img, x, y1, y2, rgb):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, rgb)


def draw_line(img, x0, y0, x1, y1, rgb):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, rgb)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse_shadow(img, cx, cy, rx, ry, outer_rgb, inner_rgb):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                px(img, x, y, inner_rgb)
            elif d <= 1.0:
                curr = img.getpixel((x, y))
                if curr[3] == 0:
                    px(img, x, y, outer_rgb)


def build_surfboard_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under the two squat trestles
    fill_ellipse_shadow(img, 12.0, 28.2, 6.8, 2.2, PAL["pavement"][0], PAL["ink"][0])
    fill_ellipse_shadow(img, 33.0, 28.2, 6.8, 2.2, PAL["pavement"][0], PAL["ink"][0])
    hline(img, 17, 28, 28, PAL["pavement"][0])

    # Longitudinal under-beam connecting the two trestles
    draw.rectangle([12, 18, 33, 20], fill=(*PAL["darkwood"][0], 255))
    hline(img, 13, 32, 19, PAL["darkwood"][2])

    # 2. Squat wooden trestles (back legs first, then front A-frames + stretchers)
    for tx in (12, 33):
        # Back splayed legs (offset slightly up/right in 3/4 view)
        for step in range(9):
            y = 18 + step
            bx_l = (tx - 1) - (step // 3)
            bx_r = (tx + 2) + (step // 3)
            px(img, bx_l - 1, y, PAL["darkwood"][0])
            px(img, bx_l, y, PAL["darkwood"][2])
            px(img, bx_l + 1, y, PAL["darkwood"][0])

            px(img, bx_r - 1, y, PAL["darkwood"][0])
            px(img, bx_r, y, PAL["darkwood"][1])
            px(img, bx_r + 1, y, PAL["darkwood"][0])
        hline(img, tx - 5, tx - 3, 26, PAL["darkwood"][0])
        hline(img, tx + 4, tx + 6, 26, PAL["darkwood"][0])

        # Front squat A-frame legs
        for step in range(11):
            y = 18 + step
            lx = (tx - 2) - (step * 3) // 10
            rx = (tx + 2) + (step * 3) // 10
            under_shadow = step <= 2

            # Left front leg
            px(img, lx - 1, y, PAL["wood"][0])
            px(img, lx, y, PAL["wood"][2] if under_shadow else PAL["wood"][5])
            px(img, lx + 1, y, PAL["wood"][1] if under_shadow else PAL["wood"][3])
            px(img, lx + 2, y, PAL["wood"][0])

            # Right front leg
            px(img, rx - 2, y, PAL["wood"][0])
            px(img, rx - 1, y, PAL["wood"][2] if under_shadow else PAL["wood"][4])
            px(img, rx, y, PAL["wood"][1] if under_shadow else PAL["wood"][2])
            px(img, rx + 1, y, PAL["wood"][0])

        # Foot bottom outlines
        hline(img, tx - 6, tx - 3, 28, PAL["wood"][0])
        hline(img, tx + 3, tx + 6, 28, PAL["wood"][0])

        # Squat horizontal crossbar / stretcher across front legs
        hline(img, tx - 5, tx + 5, 22, PAL["wood"][0])
        hline(img, tx - 5, tx + 5, 23, PAL["wood"][5])
        hline(img, tx - 4, tx, 23, PAL["wood"][6])
        hline(img, tx - 5, tx, 24, PAL["wood"][4])
        hline(img, tx + 1, tx + 5, 24, PAL["wood"][3])
        hline(img, tx - 5, tx + 5, 25, PAL["wood"][0])
        px(img, tx - 6, 23, PAL["wood"][0])
        px(img, tx - 6, 24, PAL["wood"][0])
        px(img, tx + 6, 23, PAL["wood"][0])
        px(img, tx + 6, 24, PAL["wood"][0])
        # Iron pegs on crossbar
        px(img, tx - 3, 24, PAL["steel"][1])
        px(img, tx + 3, 24, PAL["steel"][1])

    # 3. Surfboard tabletop (3/4 top-down plane + thick chipped front edge)
    # Smooth pixel-curved surfboard bounds [y_top, y_bot] per x (x=2..45)
    top_spans = {}
    for x in range(4, 46):
        if x <= 5:
            top_spans[x] = (6, 14)
        elif x <= 11:
            top_spans[x] = (5, 15)
        elif x <= 24:
            top_spans[x] = (4, 16)
        elif x <= 30:
            top_spans[x] = (5, 15)
        elif x <= 35:
            top_spans[x] = (6, 14)
        elif x <= 39:
            top_spans[x] = (7, 13)
        elif x <= 42:
            top_spans[x] = (8, 12)
        elif x <= 44:
            top_spans[x] = (9, 11)
        else:
            top_spans[x] = (10, 10)

    # Swallowtail left tail (x=2..3) with upper and lower fins
    # Upper fin front drop inside notch
    px(img, 2, 7, PAL["red"][0])
    px(img, 2, 8, PAL["red"][4])
    px(img, 2, 9, PAL["red"][2])
    px(img, 2, 10, PAL["red"][0])

    px(img, 3, 6, PAL["red"][0])
    px(img, 3, 7, PAL["red"][5])
    px(img, 3, 8, PAL["red"][3])
    px(img, 3, 9, PAL["cream"][5])
    px(img, 3, 10, PAL["red"][1])

    # Lower fin + thick front edge
    px(img, 2, 12, PAL["red"][0])
    px(img, 2, 13, PAL["red"][3])
    px(img, 2, 14, PAL["red"][2])
    px(img, 2, 15, PAL["red"][1])
    px(img, 2, 16, PAL["red"][0])

    px(img, 3, 11, PAL["cream"][4])
    px(img, 3, 12, PAL["red"][3])
    px(img, 3, 13, PAL["red"][4])
    px(img, 3, 14, PAL["red"][2])
    px(img, 3, 15, PAL["red"][1])
    px(img, 3, 16, PAL["red"][1])
    px(img, 3, 17, PAL["red"][0])

    random.seed(7)
    for x in range(4, 46):
        yt, yb = top_spans[x]
        thick = 3 if x <= 42 else 2

        # Paint top plane
        for y in range(yt, yb + 1):
            if y == yt and x < 45:
                px(img, x, y, PAL["red"][0])
            elif y == yb and x < 45:
                # Bright top-front bevel separating top plane from thick front face
                bevel = PAL["red"][4] if x < 27 else (PAL["red"][3] if x < 40 else PAL["red"][2])
                px(img, x, y, bevel)
            elif (x <= 41 and 9 <= y <= 11) or (42 <= x <= 43 and y == 10):
                # Cream longitudinal stripe down the top
                if y == 9:
                    c = PAL["cream"][6] if x < 25 else PAL["cream"][5]
                elif y == 10:
                    c = PAL["cream"][5] if x < 30 else PAL["cream"][4]
                    if x in (11, 12, 23, 24, 34):
                        c = PAL["cream"][3]
                else:
                    c = PAL["cream"][4] if x < 28 else PAL["cream"][3]
                px(img, x, y, c)
            else:
                # Red wooden surfboard top surface with top-left lighting & subtle wood grain
                if y == yt + 1 and x < 38:
                    c = PAL["red"][5] if 7 <= x <= 23 else PAL["red"][4]
                elif y < 9:
                    c = PAL["red"][4] if x < 20 else PAL["red"][3]
                    if (x + y * 3) % 7 == 0:
                        c = PAL["aka"][4] if x < 22 else PAL["red"][2]
                else:
                    c = PAL["red"][3] if x < 25 else PAL["red"][2]
                    if (x + y * 5) % 6 == 0:
                        c = PAL["red"][2] if x < 25 else PAL["aka"][2]
                px(img, x, y, c)

        # Nose point highlight & outline
        if x == 45:
            px(img, 45, 9, PAL["red"][0])
            px(img, 45, 10, PAL["red"][3])
            px(img, 45, 11, PAL["red"][1])
            px(img, 45, 12, PAL["red"][0])
            continue

        # Thick front edge below yb
        for dy in range(1, thick + 1):
            fy = yb + dy
            if dy == thick:
                px(img, x, fy, PAL["red"][0])
            elif dy == 1:
                px(img, x, fy, PAL["red"][2] if x < 26 else PAL["red"][1])
            else:
                px(img, x, fy, PAL["red"][1] if x < 30 else PAL["aka"][1])

    # Crisp outline continuity on steep nose curve
    px(img, 44, 8, PAL["red"][0])
    px(img, 43, 8, PAL["red"][0])

    # 4. Chipped raw-wood gouges along the thick front edge
    # Chip A (x=9..11): chipped paint exposing pale cedar/oak wood
    for cx, depth in ((9, 1), (10, 2), (11, 1)):
        _, yb = top_spans[cx]
        px(img, cx, yb, PAL["cedar"][6] if cx == 10 else PAL["cedar"][5])
        px(img, cx, yb + 1, PAL["cedar"][4])
        if depth == 2:
            px(img, cx, yb + 2, PAL["wood"][3])
            px(img, cx, yb + 3, PAL["wood"][0])

    # Chip B (x=20..23): deep battle-worn notch cutting into bottom silhouette
    for cx in range(20, 24):
        _, yb = top_spans[cx]
        if cx in (21, 22):
            px(img, cx, yb, PAL["cedar"][6])
            px(img, cx, yb + 1, PAL["cedar"][4])
            px(img, cx, yb + 2, PAL["wood"][0])
            img.putpixel((cx, yb + 3), (0, 0, 0, 0))
        else:
            px(img, cx, yb, PAL["cedar"][5])
            px(img, cx, yb + 1, PAL["cedar"][3])
            px(img, cx, yb + 2, PAL["wood"][2])
            px(img, cx, yb + 3, PAL["wood"][0])

    # Chip C (x=32..34): mid-right edge chip
    for cx in (32, 33, 34):
        _, yb = top_spans[cx]
        px(img, cx, yb, PAL["cedar"][5])
        px(img, cx, yb + 1, PAL["cedar"][3] if cx == 33 else PAL["wood"][4])
        if cx == 33:
            px(img, cx, yb + 2, PAL["wood"][0])
            img.putpixel((cx, yb + 3), (0, 0, 0, 0))
        else:
            px(img, cx, yb + 3, PAL["wood"][0])

    # Chip D (x=40..41): small nose-edge scuff
    for cx in (40, 41):
        _, yb = top_spans[cx]
        px(img, cx, yb + 1, PAL["cedar"][4])
        px(img, cx, yb + 2, PAL["wood"][2])
        px(img, cx, yb + 3, PAL["wood"][0])

    return img


def build_puff_sleeve_coat():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Ground contact shadow under T-shaped foot and split tails
    fill_ellipse_shadow(img, 15.5, 41.0, 8.5, 2.2, PAL["pavement"][0], PAL["ink"][0])
    fill_ellipse_shadow(img, 15.5, 44.0, 4.2, 2.2, PAL["pavement"][0], PAL["ink"][0])

    # 2. Dark T-shaped foot & central vertical oak stand post (framed between split tails)
    # Horizontal back crossbar of T-foot in 3/4 top-down view (x=10..21, y=37..41)
    hline(img, 10, 21, 37, PAL["darkwood"][0])
    for x in range(10, 22):
        if x in (10, 21):
            vline(img, x, 38, 41, PAL["darkwood"][0])
        else:
            top_c = PAL["darkwood"][5] if x < 16 else PAL["darkwood"][4]
            mid_c = PAL["darkwood"][4] if x < 16 else PAL["darkwood"][3]
            frt_c = PAL["darkwood"][2] if x < 16 else PAL["darkwood"][1]
            px(img, x, 38, top_c)
            px(img, x, 39, mid_c)
            px(img, x, 40, frt_c)
            px(img, x, 41, PAL["darkwood"][0])

    # Forward perpendicular stem of T-foot (x=13..18, y=39..45)
    for y in range(39, 45):
        px(img, 13, y, PAL["darkwood"][0])
        px(img, 18, y, PAL["darkwood"][0])
        if y <= 42:
            px(img, 14, y, PAL["darkwood"][5])
            px(img, 15, y, PAL["darkwood"][4])
            px(img, 16, y, PAL["darkwood"][4])
            px(img, 17, y, PAL["darkwood"][3])
        elif y == 43:
            px(img, 14, y, PAL["darkwood"][3])
            px(img, 15, y, PAL["darkwood"][2])
            px(img, 16, y, PAL["darkwood"][2])
            px(img, 17, y, PAL["darkwood"][1])
        else:
            px(img, 14, y, PAL["darkwood"][2])
            px(img, 15, y, PAL["darkwood"][1])
            px(img, 16, y, PAL["darkwood"][1])
            px(img, 17, y, PAL["darkwood"][1])
    hline(img, 13, 18, 45, PAL["darkwood"][0])

    # Vertical stand post rising from T-junction into coat split (x=14..17, y=24..38)
    for y in range(24, 39):
        px(img, 14, y, PAL["darkwood"][0])
        px(img, 15, y, PAL["darkwood"][4] if y > 27 else PAL["darkwood"][2])
        px(img, 16, y, PAL["darkwood"][2] if y > 27 else PAL["darkwood"][1])
        px(img, 17, y, PAL["darkwood"][0])

    # 3. Open coat collar back & headless oak stand neck finial (3/4 top-down)
    hline(img, 11, 20, 4, PAL["maple"][0])
    hline(img, 10, 21, 5, PAL["yellow"][3])
    px(img, 10, 5, PAL["yellow"][0])
    px(img, 21, 5, PAL["yellow"][0])
    for y in range(6, 10):
        hline(img, 10, 21, y, PAL["maple"][1])
        px(img, 10, y, PAL["maple"][0])
        px(img, 21, y, PAL["maple"][0])

    # Headless oak neck cap / turned wooden plug (x=13..18, y=2..8)
    hline(img, 14, 17, 2, PAL["wood"][0])
    px(img, 13, 3, PAL["wood"][0])
    px(img, 14, 3, PAL["floorwood"][5])
    px(img, 15, 3, PAL["floorwood"][5])
    px(img, 16, 3, PAL["floorwood"][4])
    px(img, 17, 3, PAL["floorwood"][4])
    px(img, 18, 3, PAL["wood"][0])

    px(img, 13, 4, PAL["wood"][0])
    px(img, 14, 4, PAL["floorwood"][4])
    px(img, 15, 4, PAL["floorwood"][4])
    px(img, 16, 4, PAL["floorwood"][3])
    px(img, 17, 4, PAL["floorwood"][2])
    px(img, 18, 4, PAL["wood"][0])

    for y in range(5, 9):
        px(img, 14, y, PAL["floorwood"][3])
        px(img, 15, y, PAL["floorwood"][2])
        px(img, 16, y, PAL["wood"][3])
        px(img, 17, y, PAL["wood"][2])

    # 4. Broad 3/4 top-down shoulders & puffed crimson sleeves (y=6..14)
    sleeve_rows = {
        6: (6, 11, 20, 25),
        7: (4, 11, 20, 27),
        8: (3, 10, 21, 28),
        9: (2, 10, 21, 29),
        10: (2, 10, 21, 29),
        11: (2, 10, 21, 29),
        12: (3, 10, 21, 28),
        13: (3, 9, 22, 28),
    }
    for y, (l1, l2, r1, r2) in sleeve_rows.items():
        # Left puffed sleeve (strongly lit from top-left)
        for x in range(l1, l2 + 1):
            if x == l1 or y == 6:
                px(img, x, y, PAL["maple"][0])
            elif (x + y // 2) % 3 == 0 and x < l2:
                # Puff gather crease
                px(img, x, y, PAL["maple"][2] if y >= 10 else PAL["maple"][3])
            else:
                if y <= 8:
                    c = PAL["red"][4] if x <= l1 + 3 else PAL["maple"][4]
                elif y <= 11:
                    c = PAL["maple"][4] if x <= l1 + 4 else PAL["red"][3]
                else:
                    c = PAL["maple"][2]
                px(img, x, y, c)

        # Right puffed sleeve (shaded away from top-left light)
        for x in range(r1, r2 + 1):
            if x == r2 or y == 6:
                px(img, x, y, PAL["maple"][0])
            elif (x - y // 2) % 3 == 0 and x > r1:
                px(img, x, y, PAL["maple"][1] if y >= 10 else PAL["maple"][2])
            else:
                if y <= 8:
                    c = PAL["maple"][4] if x <= r1 + 2 else PAL["maple"][3]
                elif y <= 11:
                    c = PAL["maple"][3] if x <= r1 + 3 else PAL["maple"][2]
                else:
                    c = PAL["maple"][1]
                px(img, x, y, c)

    # Gold braided shoulder epaulets (3/4 top plane)
    for y in range(6, 10):
        px(img, 9, y, PAL["yellow"][4])
        px(img, 10, y, PAL["yellow"][5] if y <= 7 else PAL["yellow"][3])
        px(img, 21, y, PAL["yellow"][4] if y <= 7 else PAL["yellow"][2])
        px(img, 22, y, PAL["yellow"][3])

    # 5. Two wide gold cuffs spread over the oak stand ends (y=13..21)
    # Left wide gold cuff (x=1..8, y=13..21)
    hline(img, 2, 8, 13, PAL["yellow"][0])
    for y in range(14, 19):
        px(img, 1, y, PAL["yellow"][0])
        px(img, 2, y, PAL["yellow"][5] if y <= 16 else PAL["yellow"][4])
        px(img, 3, y, PAL["yellow"][5] if y == 14 else PAL["yellow"][4])
        px(img, 4, y, PAL["yellow"][4])
        px(img, 5, y, PAL["yellow"][3])
        px(img, 6, y, PAL["yellow"][3])
        px(img, 7, y, PAL["yellow"][2])
        px(img, 8, y, PAL["yellow"][0])
    # Cuff braid trim & buttons
    hline(img, 2, 7, 14, PAL["yellow"][5])
    px(img, 3, 16, PAL["orange"][2])
    px(img, 6, 16, PAL["orange"][2])
    # 3/4 flared cuff opening & wooden hanger arm tip
    px(img, 1, 19, PAL["yellow"][0])
    px(img, 2, 19, PAL["yellow"][3])
    hline(img, 3, 6, 19, PAL["maple"][0])
    px(img, 4, 19, PAL["floorwood"][4])
    px(img, 5, 19, PAL["floorwood"][3])
    px(img, 7, 19, PAL["yellow"][2])
    px(img, 8, 19, PAL["yellow"][0])
    hline(img, 2, 7, 20, PAL["yellow"][0])

    # Right wide gold cuff (x=23..30, y=13..21)
    hline(img, 23, 29, 13, PAL["yellow"][0])
    for y in range(14, 19):
        px(img, 23, y, PAL["yellow"][0])
        px(img, 24, y, PAL["yellow"][4])
        px(img, 25, y, PAL["yellow"][3])
        px(img, 26, y, PAL["yellow"][3])
        px(img, 27, y, PAL["yellow"][2])
        px(img, 28, y, PAL["yellow"][2])
        px(img, 29, y, PAL["yellow"][1])
        px(img, 30, y, PAL["yellow"][0])
    hline(img, 24, 28, 14, PAL["yellow"][4])
    px(img, 25, 16, PAL["orange"][1])
    px(img, 28, 16, PAL["orange"][1])
    px(img, 23, 19, PAL["yellow"][0])
    px(img, 24, 19, PAL["yellow"][2])
    hline(img, 25, 28, 19, PAL["maple"][0])
    px(img, 26, 19, PAL["floorwood"][3])
    px(img, 27, 19, PAL["wood"][3])
    px(img, 29, 19, PAL["yellow"][1])
    px(img, 30, 19, PAL["yellow"][0])
    hline(img, 24, 29, 20, PAL["yellow"][0])

    # 6. Crimson coat torso, gold-trimmed lapels & double-breasted buttons (y=8..25)
    for y in range(8, 25):
        xl = 9 if y <= 15 else 10
        xr = 22 if y <= 15 else 21
        for x in range(xl, xr + 1):
            # Keep neck V open at y=8..10 so headless oak stand shows clearly
            if y == 8 and 13 <= x <= 18:
                continue
            if y == 9 and 14 <= x <= 17:
                continue
            if y == 10 and 15 <= x <= 16:
                continue

            if x in (xl, xr):
                px(img, x, y, PAL["maple"][0])
            elif x <= 12:
                px(img, x, y, PAL["maple"][4] if y < 20 else PAL["maple"][3])
            elif x <= 15:
                px(img, x, y, PAL["red"][3] if x == 13 else PAL["maple"][3])
            elif x == 16:
                px(img, x, y, PAL["maple"][1])
            elif x <= 18:
                px(img, x, y, PAL["maple"][2])
            else:
                px(img, x, y, PAL["maple"][2] if y < 16 else PAL["maple"][1])

    # Gold lapel edges & waist braid
    draw_line(img, 12, 8, 12, 23, PAL["yellow"][4])
    draw_line(img, 19, 8, 19, 23, PAL["yellow"][3])
    px(img, 13, 9, PAL["yellow"][5])
    px(img, 14, 10, PAL["yellow"][4])
    px(img, 18, 9, PAL["yellow"][3])
    px(img, 17, 10, PAL["yellow"][3])

    for by in (13, 16, 19, 22):
        px(img, 14, by, PAL["yellow"][5])
        px(img, 17, by, PAL["yellow"][4])

    # Gold-trimmed waist seam / pocket flaps (y=24)
    hline(img, 10, 14, 24, PAL["yellow"][4])
    hline(img, 17, 21, 24, PAL["yellow"][3])
    px(img, 9, 24, PAL["maple"][0])
    px(img, 22, 24, PAL["maple"][0])
    px(img, 15, 24, PAL["maple"][0])
    px(img, 16, 24, PAL["maple"][0])

    # 7. Flaring split crimson tails framing the dark T-shaped foot (y=25..40)
    for y in range(25, 41):
        t = (y - 25) / 15.0
        # Left tail bounds: flares out to x=4..9 at bottom, leaving x=10..21 clear for T-foot
        lx_out = int(round(9 - 5.0 * t))
        lx_in = int(round(14 - 5.0 * (t ** 0.85)))
        # Right tail bounds: mirror flare out to x=22..27
        rx_in = 31 - lx_in
        rx_out = 31 - lx_out

        # Draw left tail
        for x in range(lx_out, lx_in + 1):
            if x == lx_out or y == 40:
                px(img, x, y, PAL["maple"][0])
            elif x == lx_in:
                px(img, x, y, PAL["maple"][0])
            elif x == lx_in - 1:
                # Gold inner tail trim / turnback
                px(img, x, y, PAL["yellow"][4] if y < 35 else PAL["yellow"][3])
            elif y == 39:
                px(img, x, y, PAL["yellow"][3])
            else:
                if x <= lx_out + 2:
                    c = PAL["maple"][4] if (x + y) % 5 != 0 else PAL["red"][3]
                else:
                    c = PAL["maple"][3] if x != lx_out + 3 else PAL["maple"][2]
                px(img, x, y, c)

        # Draw right tail
        for x in range(rx_in, rx_out + 1):
            if x == rx_out or y == 40:
                px(img, x, y, PAL["maple"][0])
            elif x == rx_in:
                px(img, x, y, PAL["maple"][0])
            elif x == rx_in + 1:
                px(img, x, y, PAL["yellow"][3] if y < 35 else PAL["yellow"][2])
            elif y == 39:
                px(img, x, y, PAL["yellow"][2])
            else:
                if x >= rx_out - 1:
                    c = PAL["maple"][1]
                elif x == rx_in + 2:
                    c = PAL["maple"][3]
                else:
                    c = PAL["maple"][2]
                px(img, x, y, c)

    return img


def build_coconut_bongo():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow
    fill_ellipse_shadow(img, 9.5, 28.2, 7.5, 2.2, PAL["pavement"][0], PAL["ink"][0])
    fill_ellipse_shadow(img, 22.5, 28.2, 6.8, 2.2, PAL["pavement"][0], PAL["ink"][0])
    hline(img, 12, 20, 28, PAL["ink"][0])
    hline(img, 12, 20, 29, PAL["pavement"][0])

    # 2. Shared low wooden foot (peanut/double-plinth base in 3/4 top-down view)
    for y in range(21, 29):
        for x in range(2, 30):
            d_left = ((x - 9.0) / 7.2) ** 2 + ((y - 24.0) / 3.0) ** 2
            d_right = ((x - 22.5) / 6.6) ** 2 + ((y - 24.2) / 2.8) ** 2
            in_bridge = (13 <= x <= 19) and (22 <= y <= 27)

            # Top plane of shared foot
            if d_left <= 1.0 or d_right <= 1.0 or (in_bridge and y <= 25):
                is_edge = (
                    (d_left > 0.76 and d_right > 0.76 and not (14 <= x <= 18 and 23 <= y <= 25))
                    or y == 21
                )
                if is_edge and y <= 24:
                    px(img, x, y, PAL["wood"][0])
                else:
                    c = PAL["wood"][6] if x < 8 else (PAL["wood"][5] if x < 20 else PAL["wood"][4])
                    px(img, x, y, c)

    # Front vertical plinth thickness of shared wooden foot (y=25..28)
    for x in range(2, 30):
        # Curved bottom contour of shared wooden foot
        if 5 <= x <= 13 or 19 <= x <= 26:
            yb = 28
        elif 3 <= x <= 28:
            yb = 27
        else:
            continue

        yt_face = 25 if (4 <= x <= 14 or 18 <= x <= 27) else 24
        for y in range(yt_face, yb + 1):
            if x in (3, 28) or y == yb:
                px(img, x, y, PAL["wood"][0])
            elif y == yt_face:
                px(img, x, y, PAL["wood"][5] if x < 16 else PAL["wood"][4])
            else:
                c = PAL["wood"][4] if x < 10 else (PAL["wood"][3] if x < 22 else PAL["wood"][2])
                px(img, x, y, c)

    # Dark arched hollow cutout ports at base of each hollow coconut trunk
    for hx in (8, 9, 10):
        px(img, hx, 26, PAL["wood"][1])
        px(img, hx, 27, PAL["darkwood"][0])
    for hx in (22, 23):
        px(img, hx, 26, PAL["wood"][1])
        px(img, hx, 27, PAL["darkwood"][0])

    # Central wooden joiner block between the two unequal trunks
    for y in range(14, 24):
        px(img, 15, y, PAL["wood"][3] if y > 15 else PAL["wood"][5])
        px(img, 16, y, PAL["wood"][4] if y == 14 else PAL["wood"][2])
    hline(img, 15, 16, 14, PAL["wood"][0])

    # Helper to draw one hollow coconut trunk drum with dark bark, pale hide head, and cream lacing
    def draw_bongo_drum(cx, top_cy, rx, ry, body_y_end, ring_ys, top_anchors, bot_anchors, cast_left=False):
        x_min = int(math.floor(cx - rx))
        x_max = int(math.ceil(cx + rx))

        # A. Dark bark barrel trunk front face
        for y in range(int(top_cy), body_y_end + 1):
            # Subtle organic coconut barrel bulge in the middle, tapering slightly into foot
            t = (y - top_cy) / max(1.0, (body_y_end - top_cy))
            bulge = 0.45 * math.sin(math.pi * t) - (0.45 if t > 0.82 else 0.0)
            cur_rx = rx + bulge
            lx = int(round(cx - cur_rx))
            rx_edge = int(round(cx + cur_rx))

            # Curved bottom seat on the wooden foot
            for x in range(lx, rx_edge + 1):
                nx = (x - cx) / max(1.0, cur_rx)
                bot_curve = body_y_end - int(round(1.4 * (1.0 - nx * nx))) + 1
                if y > bot_curve:
                    continue
                if x == lx or x == rx_edge or y == bot_curve:
                    px(img, x, y, PAL["darkwood"][0])
                    continue

                # Cylindrical top-left lighting across dark coconut bark
                if cast_left and nx < -0.55 and y < top_cy + 7:
                    c = PAL["darkwood"][1]
                elif nx < -0.65:
                    c = PAL["darkwood"][3]
                elif nx < -0.25:
                    c = PAL["darkwood"][5]
                elif nx < 0.15:
                    c = PAL["darkwood"][4]
                elif nx < 0.55:
                    c = PAL["darkwood"][3]
                else:
                    c = PAL["darkwood"][2] if nx < 0.8 else PAL["darkwood"][1]

                # Curved horizontal coconut bark growth rings
                ring_dip = int(round(1.0 * (1.0 - nx * nx)))
                for ry_mark in ring_ys:
                    if y == ry_mark + ring_dip:
                        c = PAL["darkwood"][1] if nx > -0.1 else PAL["cha"][2]
                    elif y == ry_mark + ring_dip + 1 and -0.6 < nx < 0.1:
                        c = PAL["cha"][4]

                # Lower tension-ring band near base
                band_y = body_y_end - 2 + ring_dip
                if y == band_y:
                    c = PAL["cream"][3] if nx < -0.1 else (PAL["cream"][2] if nx < 0.45 else PAL["cream"][1])

                px(img, x, y, c)

        # B. Folded pale hide skirt/collar below the 3/4 top ellipse
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            front_rim_y = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            scallop = 1 if any(abs(x - ax) == 0 for ax, _ in top_anchors) else 0
            skirt_bot = front_rim_y + 2 + scallop

            for y in range(front_rim_y + 1, skirt_bot + 1):
                if x == x_min or x == x_max:
                    px(img, x, y, PAL["cream"][0])
                else:
                    sc = PAL["cream"][4] if nx < -0.2 else (PAL["cream"][3] if nx < 0.35 else PAL["cream"][2])
                    px(img, x, y, sc)
            # Dark shadow tucked directly beneath hide collar
            if x_min < x < x_max:
                px(img, x, skirt_bot + 1, PAL["darkwood"][0])

        # C. Cream V-lacing down the dark bark front
        # Alternate top -> bottom -> top anchors in a crisp zigzag
        lace_pts = []
        for i in range(len(bot_anchors)):
            lace_pts.append((top_anchors[i], bot_anchors[i]))
            lace_pts.append((bot_anchors[i], top_anchors[i + 1]))

        for idx, ((x0, y0), (x1, y1)) in enumerate(lace_pts):
            mid_nx = (((x0 + x1) * 0.5) - cx) / rx
            if mid_nx < -0.25:
                lc = PAL["cream"][5]
            elif mid_nx < 0.25:
                lc = PAL["cream"][6] if idx % 2 == 1 else PAL["cream"][4]
            elif mid_nx < 0.6:
                lc = PAL["cream"][3]
            else:
                lc = PAL["cream"][2]
            draw_line(img, x0, y0, x1, y1, lc)

        for ax, ay in top_anchors:
            px(img, ax, ay, PAL["cream"][6] if ax < cx else PAL["cream"][4])
        for bx, by in bot_anchors:
            px(img, bx, by, PAL["cream"][5] if bx <= cx else PAL["cream"][3])

        # D. 3/4 top-down pale hide drumhead plane
        for y in range(int(math.floor(top_cy - ry)) - 1, int(math.ceil(top_cy + ry)) + 2):
            for x in range(x_min - 1, x_max + 2):
                dx_n = (x - cx) / rx
                dy_n = (y - top_cy) / ry
                d = dx_n * dx_n + dy_n * dy_n
                if d <= 1.05:
                    # Check if border pixel of ellipse
                    is_outline = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ndx = (x + ox - cx) / rx
                        ndy = (y + oy - top_cy) / ry
                        if ndx * ndx + ndy * ndy > 1.05:
                            is_outline = True
                            break
                    if is_outline:
                        if dy_n <= 0.25 or abs(dx_n) > 0.86:
                            px(img, x, y, PAL["cream"][0])
                        else:
                            # Front bright rim crease separating top plane from hide collar
                            px(img, x, y, PAL["cream"][6] if dx_n < 0.2 else PAL["cream"][5])
                    else:
                        # Top hide shading (lit from top-left)
                        light_val = -dx_n * 0.55 - dy_n * 0.65
                        if light_val > 0.22:
                            hc = PAL["cream"][6]
                        elif light_val > -0.28:
                            hc = PAL["cream"][5]
                        else:
                            hc = PAL["cream"][4]
                        # Subtle natural hide mottling near center
                        if abs(dx_n - 0.1) < 0.25 and abs(dy_n - 0.05) < 0.25:
                            hc = PAL["kinari"][4]
                        px(img, x, y, hc)

    # 3. Taller left hollow coconut bongo (x=3..15, top_cy=6.8)
    draw_bongo_drum(
        cx=9.0,
        top_cy=6.8,
        rx=6.0,
        ry=3.6,
        body_y_end=24,
        ring_ys=(14, 18),
        top_anchors=[(4, 11), (7, 12), (11, 12), (14, 11)],
        bot_anchors=[(5, 22), (9, 23), (13, 22)],
        cast_left=False,
    )

    # 4. Shorter right hollow coconut bongo (x=17..28, top_cy=10.8)
    draw_bongo_drum(
        cx=22.5,
        top_cy=10.8,
        rx=5.5,
        ry=3.3,
        body_y_end=24,
        ring_ys=(17, 20),
        top_anchors=[(18, 15), (21, 16), (24, 16), (27, 15)],
        bot_anchors=[(19, 22), (23, 23), (26, 22)],
        cast_left=True,
    )

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-surfboard-table", (48, 32), build_surfboard_table()),
        ("fa-pirate-puff-sleeve-coat", (32, 48), build_puff_sleeve_coat()),
        ("fa-pirate-coconut-bongo", (32, 32), build_coconut_bongo()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()