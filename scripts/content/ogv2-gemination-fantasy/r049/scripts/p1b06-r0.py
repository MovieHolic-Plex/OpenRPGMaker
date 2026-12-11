import sys
import os
import math
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = set()
for ramp in PALETTE.values():
    for c in ramp:
        ALLOWED_RGB.add(c[:3])


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse_px(img, cx, cy, rx, ry, color):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def draw_bell(img, cx, base_y, dome_h, loop_h):
    Y = PALETTE["yellow"]
    G = PALETTE["green"]

    # Soft cast shadow on clover leaf below right side of bell
    for sy in range(base_y, base_y + 2):
        for sx in range(cx - 3, cx + 6):
            if 0 <= sx < img.width and 0 <= sy < img.height:
                cur = img.getpixel((sx, sy))
                if cur[3] == 255 and cur[:3] in [c[:3] for c in PALETTE["foliage"]]:
                    put_px(img, sx, sy, PALETTE["foliage"][1])

    # Thick green loop handle rising above dome
    top_dome_y = base_y - dome_h
    loop_top = top_dome_y - loop_h

    for y in range(loop_top, top_dome_y + 2):
        rel = y - loop_top
        for x in range(cx - 3, cx + 4):
            dx = abs(x - cx)
            is_top_arch = (rel == 0 and dx <= 1) or (rel == 1 and dx <= 2)
            is_side_pillar = (rel >= 2 and 2 <= dx <= 3)
            is_inner_top = (rel == 2 and dx <= 1)
            if is_top_arch or is_side_pillar or is_inner_top:
                if rel == 0 or (rel == 1 and dx == 2) or dx == 3 or (rel == 2 and dx <= 1):
                    col = G[0]
                elif x < cx:
                    col = G[4] if rel <= 2 else G[3]
                elif x == cx:
                    col = G[3]
                else:
                    col = G[1] if dx >= 2 else G[2]
                put_px(img, x, y, col)
    # Bright top-left highlight on loop handle
    put_px(img, cx - 1, loop_top + 1, G[5])
    if loop_h >= 6:
        put_px(img, cx - 2, loop_top + 2, G[4])
        put_px(img, cx - 2, loop_top + 3, G[3])

    # Collar / ferrule joining loop and gold bell crown
    for x in range(cx - 2, cx + 3):
        col = Y[0] if abs(x - cx) == 2 else (Y[4] if x < cx else Y[2])
        put_px(img, x, top_dome_y, col)

    # Gold bell body (3/4 top-down crown + flared skirt + mouth rim)
    for dy in range(1, dome_h + 1):
        y = top_dome_y + dy
        t = dy / float(dome_h)
        if t < 0.3:
            hw = 3
        elif t < 0.78:
            hw = 4
        else:
            hw = 5

        for x in range(cx - hw, cx + hw + 1):
            dx = x - cx
            # Outline check
            if abs(dx) == hw or dy == dome_h:
                col = Y[0]
            elif dy == dome_h - 1:
                # Flared bottom lip highlight/band
                if dx <= -2:
                    col = Y[4]
                elif dx <= 0:
                    col = Y[5]
                elif dx <= 2:
                    col = Y[3]
                else:
                    col = Y[1]
            elif dy <= 2:
                # Top plane of bell dome (3/4 view light from top-left)
                if dx <= -1:
                    col = Y[5]
                elif dx <= 1:
                    col = Y[4]
                else:
                    col = Y[2]
            else:
                # Vertical cylinder/cone shading
                if dx <= -hw + 1:
                    col = Y[3]
                elif dx == -hw + 2 or (dx == -1 and hw <= 4):
                    col = Y[5] if dy < dome_h - 2 else Y[4]
                elif dx <= 0:
                    col = Y[4]
                elif dx <= 2:
                    col = Y[2]
                else:
                    col = Y[1]
            put_px(img, x, y, col)

    # Curved 3/4 bottom mouth rim extra row in center so mouth curves forward
    for dx in range(-3, 4):
        put_px(img, cx + dx, base_y + 1, Y[0])
        if -2 <= dx <= 2:
            rim_col = Y[4] if dx < 0 else (Y[3] if dx == 0 else Y[2])
            put_px(img, cx + dx, base_y, rim_col)


def make_clover_handbell_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    F = PALETTE["foliage"]
    INK = PALETTE["ink"]

    # Ground contact shadow beneath broad clover leaf
    fill_ellipse_px(img, 16, 26, 13.5, 4.8, INK[0])
    fill_ellipse_px(img, 9, 25, 6.5, 3.8, INK[0])
    fill_ellipse_px(img, 23, 25, 6.5, 3.8, INK[0])

    # Curved clover stem peeking out bottom-right
    stem_pts = [(24, 27), (25, 28), (26, 28), (27, 29), (28, 29), (28, 28), (27, 27), (26, 27)]
    for sx, sy in stem_pts:
        put_px(img, sx, sy, F[0])
    put_px(img, 26, 28, F[3])
    put_px(img, 27, 28, F[2])

    # Broad 3-lobed scalloped clover leaf pad in 3/4 perspective
    # Lobes: back-center, front-left, front-right + scalloped notches
    def in_clover(x, y):
        # Back-top lobe
        d1 = ((x - 15.5) / 8.5) ** 2 + ((y - 18.0) / 4.2) ** 2 <= 1.0
        # Front-left lobe
        d2 = ((x - 9.2) / 7.8) ** 2 + ((y - 22.8) / 4.6) ** 2 <= 1.0
        # Front-right lobe
        d3 = ((x - 22.2) / 7.8) ** 2 + ((y - 23.0) / 4.6) ** 2 <= 1.0
        # Front-bottom cleft bridge
        d4 = ((x - 15.8) / 7.2) ** 2 + ((y - 24.8) / 4.0) ** 2 <= 1.0

        inside = d1 or d2 or d3 or d4
        if not inside:
            return False

        # Scalloped edge modulation & front V-cleft
        if 14 <= x <= 17 and y >= 28:
            return False
        if (x <= 3 or x >= 29) and y == 23:
            return False
        return True

    # Build mask for top plane of clover leaf
    top_mask = set()
    for y in range(13, 29):
        for x in range(1, 31):
            if in_clover(x, y):
                top_mask.add((x, y))

    # Draw 2px thick front face of leaf (3/4 thickness) below top_mask
    for (x, y) in top_mask:
        for th in (1, 2):
            ny = y + th
            if (x, ny) not in top_mask and ny < 31:
                if th == 2 or (x + 1, ny) not in top_mask and (x - 1, ny) not in top_mask:
                    put_px(img, x, ny, F[0])
                else:
                    put_px(img, x, ny, F[1] if x > 15 else F[2])

    # Fill top surface of clover leaf with scalloped dark outline and 3/4 shading
    for (x, y) in top_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_edge = any(nb not in top_mask for nb in neighbors)
        if is_edge:
            # Scallop indentations along front rim
            if y >= 25 and (x % 4 == 0):
                put_px(img, x, y, F[0])
                if (x, y - 1) in top_mask:
                    put_px(img, x, y - 1, F[1])
            else:
                put_px(img, x, y, F[0])
        else:
            # Top-left to bottom-right gradient + pale clover chevron veins
            dist_center = math.hypot((x - 15.5) * 0.7, (y - 22.0) * 1.3)
            if 4.8 <= dist_center <= 6.0 and y >= 20:
                col = F[6]  # Pale clover chevron marking
            elif x + y * 1.2 < 36:
                col = F[5]
            elif x + y * 1.2 < 43:
                col = F[4]
            else:
                col = F[3]
            put_px(img, x, y, col)

    # Leaf center vein ribs
    for vx, vy in [(15, 22), (16, 22), (13, 23), (11, 23), (18, 23), (20, 23), (15, 20)]:
        if (vx, vy) in top_mask:
            put_px(img, vx, vy, F[2])

    # Three gold handbells standing mouth-down, thick green loop handles rising in uneven steps:
    # Back-center (tallest step), Front-left (medium step), Front-right (lowest step)
    # 1) Back-center bell (handle reaches y=2, base at y=19)
    draw_bell(img, cx=16, base_y=19, dome_h=10, loop_h=7)
    # 2) Front-left bell (handle reaches y=6, base at y=23)
    draw_bell(img, cx=9, base_y=23, dome_h=10, loop_h=6)
    # 3) Front-right bell (handle reaches y=9, base at y=24)
    draw_bell(img, cx=22, base_y=24, dome_h=9, loop_h=5)

    return img


def make_petal_ballet_slipper_sled():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PALETTE["wood"]
    P = PALETTE["pink"]
    K = PALETTE["kinari"]
    INK = PALETTE["ink"]

    # Contact shadow on ground under twin runners
    for x in range(4, 29):
        put_px(img, x, 15, INK[0])
    for x in range(6, 27):
        put_px(img, x, 14, INK[1])

    # Back twig runner (peeking behind at top-right/front curl and under heel)
    back_runner = [
        (26, 11), (27, 10), (28, 9), (29, 8), (29, 7), (28, 6), (27, 7)
    ]
    for rx, ry in back_runner:
        put_px(img, rx, ry, W[0])
    put_px(img, 28, 8, W[3])
    put_px(img, 28, 7, W[4])

    # Plump pink ballet slipper body (facing right: deep open heel on left x=4..17, blunt toe on right x=18..27)
    slipper_mask = set()
    for y in range(2, 13):
        for x in range(3, 28):
            # Side profile + 3/4 oval fullness
            in_body = False
            if 4 <= x <= 26 and 4 <= y <= 11:
                in_body = True
            if x == 3 and 5 <= y <= 10:
                in_body = True
            if x == 27 and 6 <= y <= 10:
                in_body = True
            # Upper rim arch (heel collar rises slightly at x=4..9, vamp rises at x=19..25)
            if y == 3 and (5 <= x <= 14 or 16 <= x <= 23):
                in_body = True
            if y == 2 and (6 <= x <= 11):
                in_body = True
            # Round bottom belly
            if y == 12 and 6 <= x <= 25:
                in_body = True
            # Taper blunt toe top-right
            if x >= 25 and y <= 4:
                in_body = False
            if x == 26 and y == 5:
                in_body = False
            if x == 27 and y in (5, 10):
                in_body = True
            if in_body:
                slipper_mask.add((x, y))

    # Shade slipper exterior (pink satin ramp)
    for (x, y) in slipper_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(nb not in slipper_mask for nb in neighbors):
            put_px(img, x, y, P[0])
        else:
            if y <= 4:
                col = P[4] if x < 22 else P[5]
            elif y <= 7:
                col = P[4] if x < 14 else (P[5] if x < 23 else P[3])
            elif y <= 9:
                col = P[3] if x < 22 else P[2]
            else:
                col = P[2] if y == 10 else P[1]
            put_px(img, x, y, col)

    # Plump highlight on heel curve and blunt toe box
    for hx, hy in [(5, 5), (5, 6), (6, 7), (23, 5), (24, 6), (25, 6)]:
        put_px(img, hx, hy, P[5])

    # Deep open heel cavity on top plane (3/4 top-down view into shoe interior: x=5..17, y=3..7)
    opening = set()
    for y in range(3, 8):
        for x in range(5, 18):
            dx = (x - 11.2) / 6.2
            dy = (y - 5.0) / 2.3
            if dx * dx + dy * dy <= 1.0:
                opening.add((x, y))

    for (x, y) in opening:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(nb not in opening for nb in neighbors):
            # Pale satin piping collar around the deep heel opening
            col = P[5] if y <= 5 else P[4]
            put_px(img, x, y, col)
        else:
            # Deep shaded interior sockliner & inner side wall
            if y <= 4:
                col = P[0]  # Deep shadow under back rim
            elif x <= 7:
                col = P[1]  # Deep heel pocket shadow
            elif y == 5:
                col = K[1]  # Warm inner lining mid-shadow
            else:
                col = K[2]  # Visible insole floor
            put_px(img, x, y, col)

    # Broad crossed ribbons laid over its blunt toe (x=17..26, y=4..11)
    # Ribbon 1: from top-back-left (17,4) diagonally down-right to front-bottom (25,10)
    # Ribbon 2: from bottom-left (17,10) diagonally up-right to top-front (25,5)
    ribbon1 = set()
    ribbon2 = set()
    for x in range(17, 26):
        yc1 = 4.2 + (x - 17) * 0.72
        yc2 = 10.0 - (x - 17) * 0.62
        for y in range(3, 12):
            if (x, y) in slipper_mask and (x, y) not in opening:
                if abs(y - yc1) <= 1.05:
                    ribbon1.add((x, y))
                if abs(y - yc2) <= 1.05:
                    ribbon2.add((x, y))

    # Draw Ribbon 1 (underneath)
    for (x, y) in ribbon1:
        yc1 = 4.2 + (x - 17) * 0.72
        if abs(y - yc1) > 0.65:
            put_px(img, x, y, K[1])
        else:
            put_px(img, x, y, K[4] if y <= 7 else K[3])

    # Draw Ribbon 2 (overlapping on top with crisp dark/mid edge & bright silk sheen)
    for (x, y) in ribbon2:
        yc2 = 10.0 - (x - 17) * 0.62
        if abs(y - yc2) > 0.65:
            put_px(img, x, y, K[0] if y > yc2 else K[2])
        else:
            put_px(img, x, y, K[5] if y <= 7 else K[4])

    # Re-enforce slipper outer dark outline where ribbons meet edge
    for (x, y) in slipper_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(nb not in slipper_mask for nb in neighbors):
            put_px(img, x, y, P[0])

    # Foreground curled twig runner + short wooden struts
    # Struts connecting slipper sole to front runner
    for sx in (8, 9, 21, 22):
        put_px(img, sx, 12, W[0] if sx in (8, 22) else W[3])
        put_px(img, sx, 13, W[0] if sx in (8, 22) else W[2])

    # Front runner horizontal beam (y=13..14, x=3..27)
    for x in range(3, 28):
        put_px(img, x, 13, W[4] if x % 3 != 0 else W[5])
        put_px(img, x, 14, W[0])
    put_px(img, 3, 13, W[0])
    put_px(img, 27, 13, W[0])

    # Front curled twig scroll at right prow (x=27..30, y=7..13)
    front_curl = [
        (27, 12, W[4]), (28, 12, W[0]),
        (28, 11, W[4]), (29, 11, W[0]),
        (29, 10, W[5]), (30, 10, W[0]),
        (30, 9, W[4]), (30, 8, W[0]),
        (29, 8, W[5]), (29, 7, W[0]),
        (28, 7, W[0]), (27, 8, W[4]), (27, 9, W[0]), (28, 9, W[2])
    ]
    for rx, ry, rc in front_curl:
        put_px(img, rx, ry, rc)

    # Rear small twig curl at heel (x=1..3, y=10..13)
    rear_curl = [
        (2, 13, W[0]), (2, 12, W[4]), (3, 12, W[2]),
        (1, 12, W[0]), (1, 11, W[4]), (2, 11, W[0]), (1, 10, W[0])
    ]
    for rx, ry, rc in rear_curl:
        put_px(img, rx, ry, rc)

    return img


def make_hazelnut_rocking_cradle_chair():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PALETTE["wood"]
    C = PALETTE["cedar"]
    CR = PALETTE["cream"]
    INK = PALETTE["ink"]
    # Build rich 5-shade violet ramp from palette purples (ink + navy + white/concrete purples)
    VIOLET = [
        PALETTE["ink"][0],       # #1a1226 darkest outline
        PALETTE["ink"][2],       # #3d2f52 deep shadow
        PALETTE["navy"][3],      # #3a468c cool violet-indigo mid-shadow
        PALETTE["navy"][4],      # #5a68a8 plush violet midtone
        PALETTE["navy"][5],      # #8690c4 soft lavender highlight
        PALETTE["white"][3],     # #d0ccd4 pale lilac tuft highlight
    ]

    # Contact shadow centered under rocking point (rocker touches down in middle, tips lift up)
    for x in range(8, 24):
        put_px(img, x, 15, INK[0])
    for x in range(11, 21):
        put_px(img, x, 14, INK[1])

    # Split hazelnut shell mask with curved rocking underside and pointed shell tips at x=1 and x=30
    shell_mask = set()
    for x in range(1, 31):
        dx = abs(x - 15.5)
        # Curved underside y_bot: lowest at center (14), curving sharply up to pointed tips (y=6 at x=1,30)
        t = dx / 14.5
        y_bot = int(round(14.2 - 7.8 * (t ** 2.1)))
        # Upper back rim of oval shell lip: arches gently, meeting pointed tips at ends
        y_top = int(round(3.2 + 2.8 * (t ** 2.4)))
        for y in range(y_top, y_bot + 1):
            shell_mask.add((x, y))

    # Add extra sharp 1px mucro points at very ends (x=0, y=6 and x=31, y=6)
    shell_mask.add((0, 6))
    shell_mask.add((31, 6))

    # Draw hazelnut outer shell front face (wood + cedar striations + rough basal hilum scar on left/base)
    for (x, y) in shell_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(nb not in shell_mask for nb in neighbors):
            put_px(img, x, y, W[0])
        else:
            # Longitudinal hazelnut grain striations curving along shell
            dx = x - 15.5
            grain = int(round(x * 0.7 + y * 0.4)) % 3
            if y >= 12:
                col = W[1] if dx > 0 else W[2]
            elif y >= 10:
                col = W[2] if (dx > 4 or grain == 0) else W[4]
            else:
                if dx < -6:
                    # Pale matte hazelnut basal shield near left half / top-left light
                    col = C[4] if grain != 0 else C[3]
                elif dx < 4:
                    col = W[5] if grain == 1 else W[4]
                else:
                    col = W[3] if grain == 1 else W[2]
            put_px(img, x, y, col)

    # Pale oval woody shell lip (3/4 top plane of split shell wall: y around 3..9)
    lip_outer = set()
    lip_inner = set()
    for y in range(2, 11):
        for x in range(2, 30):
            # Outer boundary of cut shell rim
            nx = (x - 15.5) / 13.8
            ny = (y - 6.0) / 3.2
            d_out = nx * nx + ny * ny
            if d_out <= 1.0:
                lip_outer.add((x, y))
            # Inner hollow boundary where cushion sits
            nx_in = (x - 15.5) / 11.4
            ny_in = (y - 5.8) / 2.3
            if nx_in * nx_in + ny_in * ny_in <= 1.0:
                lip_inner.add((x, y))

    # Render pale oval cut shell lip (cream ramp with crisp dark wood outer border)
    for (x, y) in lip_outer:
        if (x, y) in lip_inner:
            continue
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_outer_rim = any(nb not in lip_outer and nb not in shell_mask for nb in neighbors)
        if is_outer_rim:
            put_px(img, x, y, W[0])
        elif y >= 8 and (x, y + 1) not in lip_outer:
            # Crisp inner/lower bevel separating pale cut rim from brown outer shell
            put_px(img, x, y, W[2])
        else:
            # Pale cream woody cut rim lit from top-left
            if x < 10 and y <= 6:
                col = CR[6]
            elif x < 20 and y <= 7:
                col = CR[5]
            elif x < 24:
                col = CR[4]
            else:
                col = CR[3]
            put_px(img, x, y, col)

    # Pointed shell tips accent at both ends (x=0..3 and x=28..31)
    put_px(img, 0, 6, W[0])
    put_px(img, 1, 6, CR[4])
    put_px(img, 2, 6, CR[5])
    put_px(img, 31, 6, W[0])
    put_px(img, 30, 6, W[2])
    put_px(img, 29, 6, CR[3])

    # Thick plump violet seat cushion filling the pale oval lip (puffing 2px above the back rim!)
    cushion_mask = set()
    for y in range(2, 9):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.3
            # Puffs higher up to y=2..3 at top, tucked neatly behind front pale lip at y=7..8
            ny = (y - 5.1) / 2.8
            if nx * nx + ny * ny <= 1.0:
                # Clip bottom of cushion against front pale lip so front lip wraps visibly in front
                front_lip_y = 6.2 + 1.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.8) ** 2))
                if y <= int(round(front_lip_y)):
                    cushion_mask.add((x, y))

    for (x, y) in cushion_mask:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_edge = any(nb not in cushion_mask for nb in neighbors)
        if is_edge:
            if y >= 7:
                # Tucked crease shadow inside pale shell lip
                put_px(img, x, y, VIOLET[1])
            else:
                put_px(img, x, y, VIOLET[0])
        else:
            # Plush tufted cushion volume lit from top-left
            if y <= 3 and x < 20:
                col = VIOLET[4]
            elif y <= 4 and x < 14:
                col = VIOLET[5]
            elif y <= 5 and x < 21:
                col = VIOLET[4]
            elif y <= 6 and x < 23:
                col = VIOLET[3]
            else:
                col = VIOLET[2]
            put_px(img, x, y, col)

    # Button-tuft dimples & plump folds on violet cushion
    for tx in (10, 16, 21):
        put_px(img, tx, 5, VIOLET[1])
        put_px(img, tx - 1, 4, VIOLET[5])
        put_px(img, tx, 4, VIOLET[4])
        put_px(img, tx + 1, 5, VIOLET[2])

    # Re-stroke front pale oval lip edge in front of cushion so cushion clearly sits INSIDE the lip
    for x in range(5, 27):
        t = (x - 15.5) / 12.0
        if abs(t) <= 1.0:
            fy = int(round(6.6 + 1.9 * math.sqrt(1.0 - t * t)))
            put_px(img, x, fy, CR[5] if x < 17 else CR[4])
            if fy + 1 <= 9:
                put_px(img, x, fy + 1, CR[3] if x < 19 else CR[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at ({x},{y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-clover-handbell-stand", (32, 32), make_clover_handbell_stand()),
        ("fa-petal-ballet-slipper-sled", (32, 16), make_petal_ballet_slipper_sled()),
        ("fa-hazelnut-rocking-cradle-chair", (32, 16), make_hazelnut_rocking_cradle_chair()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()