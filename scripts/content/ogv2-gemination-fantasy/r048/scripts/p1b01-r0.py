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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def make_cog_pastry_tin():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    S = PAL["steel"]
    O = PAL["orange"]
    D = PAL["darkwood"]
    W = PAL["wood"]
    K = PAL["kuro"]
    PV = PAL["pavement"]

    # Soft opaque contact shadow beneath tin and overhanging lid
    hline(img, 4, 21, 27, PV[0])
    hline(img, 5, 20, 27, K[0])
    hline(img, 5, 8, 28, K[0])
    hline(img, 9, 10, 28, PV[0])
    hline(img, 11, 14, 28, K[0])
    hline(img, 15, 16, 28, PV[0])
    hline(img, 17, 20, 28, K[0])
    hline(img, 11, 14, 29, PV[0])
    hline(img, 22, 26, 24, PV[0])

    # Build top-plane mask for the broad gear-shaped tin (cx=12.5, cy=14.0)
    top_mask = [[False] * 32 for _ in range(32)]
    drum_spans = {
        10: (8, 17),
        11: (6, 19),
        12: (5, 20),
        13: (4, 21),
        14: (4, 21),
        15: (4, 21),
        16: (5, 20),
        17: (6, 19),
        18: (8, 17),
    }
    for y, (x1, x2) in drum_spans.items():
        for x in range(x1, x2 + 1):
            top_mask[y][x] = True

    # 8 blunt gear teeth (including three prominent blunt teeth along the front)
    teeth_rects = [
        (11, 8, 14, 9),    # back-center
        (5, 9, 8, 10),     # back-left
        (17, 9, 20, 10),   # back-right
        (1, 13, 3, 15),    # side-left
        (22, 13, 24, 15),  # side-right
        (5, 17, 8, 19),    # front-left blunt tooth (#1)
        (11, 18, 14, 20),  # front-center blunt tooth (#2)
        (17, 17, 20, 19),  # front-right blunt tooth (#3)
    ]
    for x1, y1, x2, y2 in teeth_rects:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                top_mask[y][x] = True

    # Extrude gear tin downward by 7 px for sturdy 3/4 vertical face
    depth = 7
    body_mask = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if top_mask[y][x]:
                for dy in range(depth + 1):
                    if y + dy < 32:
                        body_mask[y + dy][x] = True

    # Front lip Y for each X column
    front_lip_y = {}
    for x in range(32):
        ys = [y for y in range(32) if top_mask[y][x]]
        if ys:
            front_lip_y[x] = max(ys)

    # Shade gear tin vertical walls & top rim
    for y in range(32):
        for x in range(32):
            if not body_mask[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and body_mask[ny][nx]):
                    is_border = True
                    break
            if is_border:
                put(img, x, y, S[0])
            elif top_mask[y][x]:
                # Top rim of gear tin lit from top-left
                if x + y < 24:
                    put(img, x, y, S[5])
                elif x < 16:
                    put(img, x, y, S[4])
                else:
                    put(img, x, y, S[3])
            else:
                # Vertical front wall & blunt front gear teeth
                if x <= 3:
                    c = S[4] if x == 2 else S[3]
                elif x == 4:
                    c = S[2]
                elif 5 <= x <= 8:
                    # Front-left blunt tooth
                    if x in (5, 8):
                        c = S[1] if x == 8 else S[3]
                    else:
                        c = S[4] if x == 6 else S[3]
                elif 9 <= x <= 10:
                    # Recessed valley 1
                    c = S[1] if x == 9 else S[2]
                elif 11 <= x <= 14:
                    # Front-center blunt tooth
                    if x == 11:
                        c = S[4]
                    elif x in (12, 13):
                        c = S[3]
                    else:
                        c = S[2]
                elif 15 <= x <= 16:
                    # Recessed valley 2
                    c = S[1]
                elif 17 <= x <= 20:
                    # Front-right blunt tooth
                    c = S[2] if x in (17, 18) else S[1]
                else:
                    c = S[1]
                put(img, x, y, c)

    # Emphasize 3D vertical separation & top-front bevels of the 3 blunt front teeth
    for x, y_lip in front_lip_y.items():
        if 2 <= x <= 23 and body_mask[y_lip][x]:
            if x <= 8:
                bevel = S[6] if x in (6, 7) else S[5]
            elif 11 <= x <= 14:
                bevel = S[5] if x in (11, 12) else S[4]
            elif 17 <= x <= 20:
                bevel = S[4] if x in (17, 18) else S[3]
            else:
                bevel = S[3]
            if x not in (1, 24):
                put(img, x, y_lip, bevel)

    # Vertical step outlines on sides of the three protruding front teeth
    vline(img, 5, 20, 25, S[0])
    vline(img, 8, 20, 25, S[0])
    vline(img, 11, 20, 26, S[0])
    vline(img, 14, 20, 26, S[0])
    vline(img, 17, 20, 25, S[0])
    vline(img, 20, 20, 25, S[0])

    # Rivet details on the three blunt front teeth
    put(img, 6, 22, S[5])
    put(img, 6, 23, S[2])
    put(img, 12, 23, S[5])
    put(img, 12, 24, S[1])
    put(img, 18, 22, S[3])
    put(img, 18, 23, S[0])

    # Recessed interior cavity of the biscuit tin
    cavity_spans = {
        11: (8, 17),
        12: (7, 18),
        13: (6, 19),
        14: (6, 19),
        15: (6, 19),
        16: (7, 18),
        17: (9, 16),
    }
    for y, (x1, x2) in cavity_spans.items():
        for x in range(x1, x2 + 1):
            if y == 11 or x == x1:
                put(img, x, y, S[0])
            elif y == 12:
                put(img, x, y, S[2] if x < 13 else S[1])
            else:
                put(img, x, y, K[0])

    # Helper to draw crisp dark square biscuits inside the open tin
    def draw_biscuit(bx1, by1, bx2, by2, shaded_right=False):
        rect(img, bx1, by1, bx2, by2, D[0])
        for by in range(by1 + 1, by2):
            for bx in range(bx1 + 1, bx2):
                if by == by2 - 1:
                    c = D[2] if not (shaded_right and bx >= bx2 - 1) else D[1]
                elif shaded_right and bx >= bx2 - 1:
                    c = D[2]
                elif bx == bx1 + 1 and by == by1 + 1:
                    c = W[4]
                elif bx + by <= bx1 + by1 + 3:
                    c = D[5]
                else:
                    c = D[4]
                put(img, bx, by, c)
        # Classic dwarven hardtack docking pinpricks
        if bx2 - bx1 >= 4 and by2 - by1 >= 3:
            put(img, bx1 + 2, by1 + 1, D[2])
            put(img, bx2 - 1, by1 + 2, D[1])

    # Four dark square biscuits arranged in a neat grid inside the open tin
    draw_biscuit(7, 11, 11, 14, shaded_right=False)
    draw_biscuit(11, 11, 15, 14, shaded_right=True)
    draw_biscuit(6, 13, 11, 17, shaded_right=False)
    draw_biscuit(11, 13, 16, 17, shaded_right=True)

    # Restore front inner steel lip overlapping bottom edge of front biscuits
    hline(img, 8, 17, 17, S[0])
    hline(img, 6, 8, 17, S[5])
    hline(img, 9, 10, 18, S[4])
    hline(img, 11, 14, 18, S[5])
    hline(img, 15, 16, 18, S[3])
    hline(img, 17, 19, 17, S[4])

    # Cast shadow from sideways-slid copper lid onto biscuits & right tin tooth
    vline(img, 13, 11, 16, D[1])
    vline(img, 14, 11, 16, D[0])
    hline(img, 16, 21, 18, S[0])
    hline(img, 18, 20, 19, S[1])

    # Build sideways-slid copper cog lid (centered around lx=21.5, ly=11.0)
    lid_top = [[False] * 32 for _ in range(32)]
    lid_core = {
        7: (18, 25),
        8: (16, 27),
        9: (15, 28),
        10: (15, 28),
        11: (15, 28),
        12: (15, 28),
        13: (16, 27),
        14: (18, 25),
    }
    for y, (x1, x2) in lid_core.items():
        for x in range(x1, x2 + 1):
            lid_top[y][x] = True

    lid_teeth = [
        (20, 5, 23, 6),    # top-back
        (16, 6, 18, 7),    # back-left
        (25, 6, 27, 7),    # back-right
        (13, 9, 14, 11),   # left tooth overlapping biscuit bay
        (29, 9, 30, 11),   # far-right tooth
        (16, 13, 18, 15),  # front-left lid tooth
        (20, 14, 23, 16),  # front-center lid tooth
        (25, 13, 27, 15),  # front-right lid tooth
    ]
    for x1, y1, x2, y2 in lid_teeth:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                lid_top[y][x] = True

    lid_depth = 2
    lid_body = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if lid_top[y][x]:
                for dy in range(lid_depth + 1):
                    if y + dy < 32:
                        lid_body[y + dy][x] = True

    for y in range(32):
        for x in range(32):
            if not lid_body[y][x]:
                continue
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and lid_body[ny][nx]):
                    is_border = True
                    break
            if is_border:
                put(img, x, y, O[0])
            elif lid_top[y][x]:
                # Hammered copper lid top plane with top-left specular gleam
                val = (x - 15) + (y - 7) * 1.4
                if val < 5.0:
                    c = O[5] if val < 2.8 else O[4]
                elif val < 11.0:
                    c = O[3]
                else:
                    c = O[2]
                put(img, x, y, c)
            else:
                # Vertical copper lid rim
                c = O[3] if x < 21 else (O[2] if x < 26 else O[1])
                put(img, x, y, c)

    # Front copper lid bevel highlight
    for x in range(14, 30):
        ys = [y for y in range(32) if lid_top[y][x]]
        if ys:
            yl = max(ys)
            if not (x in (13, 30)):
                put(img, x, yl, O[4] if x < 22 else O[3])

    # Stamped concentric copper groove & central handle boss on lid
    hline(img, 19, 24, 8, O[2])
    hline(img, 19, 24, 13, O[4])
    vline(img, 17, 9, 11, O[2])
    vline(img, 26, 9, 11, O[1])
    # Raised copper cog knob at center of lid (21..22, 10..11)
    put(img, 21, 9, O[5])
    put(img, 22, 9, O[4])
    put(img, 20, 10, O[5])
    put(img, 21, 10, O[4])
    put(img, 22, 10, O[3])
    put(img, 23, 10, O[1])
    put(img, 21, 11, O[1])
    put(img, 22, 11, O[0])

    return img


def make_granite_trundle():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    C = PAL["concrete"]
    S = PAL["steel"]
    B = PAL["brick"]
    CR = PAL["cream"]
    K = PAL["kuro"]
    PV = PAL["pavement"]

    # Ground contact shadow under low granite bunk and iron wheels
    hline(img, 2, 45, 28, PV[0])
    hline(img, 3, 44, 28, K[0])
    hline(img, 3, 9, 29, K[0])
    hline(img, 10, 12, 29, PV[0])
    hline(img, 13, 19, 29, K[0])
    hline(img, 20, 27, 29, PV[0])
    hline(img, 28, 34, 29, K[0])
    hline(img, 35, 37, 29, PV[0])
    hline(img, 38, 44, 29, K[0])

    # Back granite rail behind the quilt bay
    hline(img, 8, 39, 5, C[0])
    hline(img, 9, 24, 6, C[5])
    hline(img, 25, 38, 6, C[4])

    # Woven cream mattress deck inside bunk frame (x=9..38, y=7..16)
    rect(img, 9, 7, 38, 16, CR[0])
    for y in range(8, 15):
        for x in range(9, 39):
            c = CR[4] if (x + y) % 5 != 0 else CR[3]
            if x >= 37:
                c = CR[2] if x == 38 else CR[3]
            put(img, x, y, c)
    hline(img, 9, 38, 15, CR[2])

    # Draped/tucked quilted rust-red blanket section across right/middle of bunk (x=19..36, y=7..15)
    hline(img, 19, 35, 7, B[0])
    vline(img, 36, 8, 14, B[0])
    hline(img, 19, 35, 15, B[0])
    for y in range(8, 15):
        for x in range(19, 36):
            # Quilted patchwork grid seams every 4px in X, 3px in Y
            is_seam = ((x - 20) % 4 == 0) or (y == 11)
            if y == 14:
                c = B[1] if is_seam else B[2]
            elif is_seam:
                c = B[2] if x < 31 else B[1]
            else:
                cell_dx = (x - 20) % 4
                cell_dy = (y - 8) % 3
                if cell_dx == 1 and cell_dy == 0 and x < 31:
                    c = B[6] if x < 26 else B[5]
                elif x < 29 and y <= 12:
                    c = B[5] if cell_dy <= 1 else B[4]
                else:
                    c = B[4] if cell_dy == 0 else B[3]
            put(img, x, y, c)
    # Tiny cream yarn quilt-tie knots at stitch intersections
    for qx in (24, 28, 32):
        put(img, qx, 11, CR[4])

    # Cast shadow on quilt immediately right of the fat quilt roll
    vline(img, 21, 8, 14, B[1])

    # Plump spiral-rolled rust-red quilt bolster on left half (x=9..20, y=5..15)
    hline(img, 11, 18, 5, B[0])
    put(img, 10, 6, B[0])
    put(img, 19, 6, B[0])
    vline(img, 9, 7, 13, B[0])
    vline(img, 20, 7, 13, B[0])

    # Rounded cylindrical top barrel of the rolled rust-red quilt (y=6..9)
    barrel_rows = {
        6: [B[4], B[5], B[6], B[6], B[5], B[5], B[4], B[3]],  # x=11..18
        7: [B[4], B[5], B[6], B[6], B[2], B[5], B[5], B[4], B[3], B[2]],  # x=10..19 (stitch seam at x=14)
        8: [B[3], B[5], B[5], B[5], B[2], B[5], B[4], B[4], B[3], B[2]],  # x=10..19
        9: [B[3], B[4], B[4], B[4], B[2], B[4], B[4], B[3], B[2], B[1]],  # x=10..19
    }
    for x_idx, col in enumerate(barrel_rows[6]):
        put(img, 11 + x_idx, 6, col)
    for y in (7, 8, 9):
        for x_idx, col in enumerate(barrel_rows[y]):
            put(img, 10 + x_idx, y, col)

    # Spiral cross-section on the near end of the rolled quilt (x=10..19, y=10..15)
    spiral_rows = {
        10: [B[3], B[5], B[6], B[6], B[5], B[5], B[5], B[4], B[3], B[2]],
        11: [B[4], B[5], B[1], B[1], B[1], B[1], B[1], B[4], B[3], B[2]],
        12: [B[4], B[1], B[5], B[5], B[4], B[4], B[1], B[4], B[1], B[2]],
        13: [B[3], B[1], B[4], B[1], B[1], B[1], B[3], B[3], B[1], B[1]],
        14: [B[0], B[3], B[2], B[2], B[2], B[2], B[2], B[1], B[1], B[0]],
    }
    for y, row in spiral_rows.items():
        for dx, col in enumerate(row):
            put(img, 10 + dx, y, col)
    hline(img, 11, 18, 15, B[0])

    # Near-side low granite rail & wheel alcoves (x=9..38, y=16..27)
    hline(img, 9, 10, 16, C[0])
    hline(img, 19, 38, 16, C[0])
    hline(img, 9, 25, 17, C[5])
    hline(img, 26, 38, 17, C[4])
    # Chiseled granite speckles on rail top bevel
    for sx in (13, 21, 29, 35):
        put(img, sx, 17, C[6] if sx < 24 else C[5])

    # Granite front apron solid piers (left x=9..10, center x=22..25, right x=37..38)
    for y in range(18, 27):
        # Left pier
        put(img, 9, y, C[3] if y < 25 else C[2])
        put(img, 10, y, C[2] if y < 25 else C[1])
        # Center carved granite pier
        put(img, 22, y, C[4] if y < 25 else C[3])
        put(img, 23, y, C[3])
        put(img, 24, y, C[3] if y < 23 else C[2])
        put(img, 25, y, C[2] if y < 25 else C[1])
        # Right pier
        put(img, 37, y, C[2])
        put(img, 38, y, C[1])
    # Dwarven carved boss on center granite pier
    put(img, 23, 20, C[5])
    put(img, 24, 20, C[4])
    put(img, 23, 21, C[2])
    put(img, 24, 21, C[1])

    hline(img, 9, 10, 27, C[0])
    hline(img, 22, 25, 27, C[0])
    hline(img, 37, 38, 27, C[0])

    # Draw two deep recessed granite wheel alcoves and large iron wheels (cx=16 and cx=31)
    for cx in (16, 31):
        ax1, ax2 = cx - 5, cx + 5  # 11px wide alcove
        # Granite alcove frame & deep shadow interior
        hline(img, ax1 + 1, ax2 - 1, 18, C[0])
        put(img, ax1, 18, C[2])
        put(img, ax2, 18, C[1])
        vline(img, ax1, 19, 27, C[0])
        vline(img, ax2, 19, 27, C[0])
        rect(img, ax1 + 1, 19, ax2 - 1, 27, K[0])
        # Subtle inner right stone reveal inside alcove
        vline(img, ax2 - 1, 20, 25, C[1])

        # Large 9x10 recessed iron wheel centered at (cx, 23)
        cy = 23
        wheel_pixels = {}
        for wy in range(cy - 4, cy + 6):
            for wx in range(cx - 4, cx + 5):
                dx = wx - cx
                dy = wy - cy
                # Slight vertical grounding down to y=28
                dist = math.hypot(dx, dy * 0.92)
                if dist <= 4.35:
                    if dist >= 3.55:
                        col = S[0]
                    elif dist >= 2.45:
                        # Heavy iron rim shaded under alcove lintel & lit on left
                        if dy <= -3:
                            col = S[1]
                        elif dy == -2:
                            col = S[2] if dx <= 0 else S[1]
                        elif dx <= -2:
                            col = S[5] if dy <= 1 else S[4]
                        elif dx <= 0 and dy >= 2:
                            col = S[4]
                        elif dx >= 2:
                            col = S[2] if dy <= 1 else S[1]
                        else:
                            col = S[3]
                    elif dist >= 1.45:
                        # Crossed iron spokes vs dark alcove gaps
                        if dx == 0 or dy == 0:
                            col = S[2] if (dy < 0 or dx > 0) else S[4]
                        else:
                            col = K[0]
                    else:
                        # Central forged iron axle hub
                        if dx == -1 and dy == -1:
                            col = S[6]
                        elif dx <= 0 and dy <= 0:
                            col = S[5]
                        elif dx == 1 and dy == 1:
                            col = S[1]
                        else:
                            col = S[3]
                    wheel_pixels[(wx, wy)] = col

        for (wx, wy), col in wheel_pixels.items():
            put(img, wx, wy, col)
        # Ensure clean steel[0] bottom tire contact outline
        hline(img, cx - 2, cx + 2, 28, S[0])

    # Helper to draw the two squared granite end boards (left x=2..8, right x=39..45)
    def draw_end_board(x1, x2, is_left):
        rect(img, x1, 4, x2, 27, C[0])
        # Squared 3/4 top plane (y=5..13)
        top_base = C[5] if is_left else C[4]
        top_hi = C[6] if is_left else C[5]
        top_sh = C[4] if is_left else C[3]
        rect(img, x1 + 1, 5, x2 - 1, 13, top_base)
        hline(img, x1 + 1, x2 - 2, 5, top_hi)
        vline(img, x1 + 1, 5, 12, top_hi)
        vline(img, x2 - 1, 6, 13, top_sh)
        # Carved top groove detail
        vline(img, x1 + 3, 7, 11, top_sh)
        put(img, x1 + 3, 12, top_hi)

        # Crisp horizontal front-top chisel edge at y=14
        hline(img, x1 + 1, x2 - 2, 14, top_hi)
        put(img, x2 - 1, 14, top_base)

        # Squared vertical front face (y=15..26)
        f_left = C[3] if is_left else C[2]
        f_right = C[2] if is_left else C[1]
        for fy in range(15, 25):
            for fx in range(x1 + 1, x2):
                put(img, fx, fy, f_left if fx <= x1 + 3 else f_right)

        # Recessed carved dwarven rectangular panel (y=17..23)
        px1, px2 = x1 + 2, x2 - 2
        hline(img, px1, px2, 17, C[1] if is_left else C[0])
        vline(img, px1, 17, 23, C[1] if is_left else C[0])
        hline(img, px1 + 1, px2, 23, C[4] if is_left else C[3])
        vline(img, px2, 18, 23, C[4] if is_left else C[3])
        vline(img, px1 + 1, 18, 22, C[2] if is_left else C[1])

        # Heavy base plinth molding (y=25..26)
        hline(img, x1 + 1, x2 - 2, 25, C[4] if is_left else C[3])
        put(img, x2 - 1, 25, f_right)
        hline(img, x1 + 1, x2 - 1, 26, f_right)

    draw_end_board(2, 8, is_left=True)
    draw_end_board(39, 45, is_left=False)

    return img


def make_ale_stein_planter():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    BL = PAL["blue"]
    P = PAL["ibushi"]
    SO = PAL["soil"]
    Y = PAL["yellow"]
    ST = PAL["straw"]
    M = PAL["moss"]
    K = PAL["kuro"]
    PV = PAL["pavement"]

    # Soft opaque contact shadow beneath broad pewter foot and handle overhang
    hline(img, 3, 26, 29, PV[0])
    hline(img, 5, 21, 29, K[0])
    hline(img, 5, 21, 30, PV[0])
    hline(img, 7, 19, 30, K[0])

    # Broad pewter foot (centered at cx=13, flaring wide across x=2..24, y=24..29)
    pewter_rows = {
        24: (4, 22, [P[3], P[5], P[6], P[7], P[6], P[5], P[5], P[4], P[4], P[4], P[3], P[3], P[2], P[2], P[2], P[1], P[1]]),
        25: (3, 23, [P[4], P[5], P[6], P[7], P[7], P[6], P[6], P[5], P[5], P[4], P[4], P[4], P[3], P[3], P[2], P[2], P[2], P[1], P[1]]),
        26: (2, 24, [P[3], P[5], P[6], P[7], P[7], P[6], P[5], P[5], P[4], P[4], P[4], P[3], P[3], P[3], P[2], P[2], P[2], P[1], P[1], P[1], P[1]]),
        27: (2, 24, [P[0], P[2], P[4], P[5], P[6], P[5], P[4], P[4], P[3], P[3], P[3], P[2], P[2], P[2], P[2], P[1], P[1], P[1], P[1], P[1], P[0]]),
        28: (4, 22, [P[0], P[0], P[3], P[4], P[5], P[5], P[4], P[4], P[3], P[3], P[2], P[2], P[2], P[1], P[1], P[0], P[0]]),
    }
    for y, (x1, x2, inner) in pewter_rows.items():
        put(img, x1, y, P[0])
        put(img, x2, y, P[0])
        for i, col in enumerate(inner):
            put(img, x1 + 1 + i, y, col)
    hline(img, 6, 20, 29, P[0])
    # Stamped pewter foot rivets
    put(img, 7, 26, P[7])
    put(img, 7, 27, P[2])
    put(img, 18, 26, P[5])
    put(img, 18, 27, P[1])

    # Square blue stoneware handle jutting out on the right beside the broad pewter foot (x=21..29, y=14..24)
    hline(img, 22, 28, 14, BL[0])
    # 3/4 top plane of upper handle bar
    hline(img, 22, 27, 15, BL[4])
    hline(img, 23, 25, 15, BL[5])
    put(img, 28, 15, BL[3])
    put(img, 29, 15, BL[0])
    # Front face of upper handle bar
    hline(img, 22, 27, 16, BL[3])
    put(img, 28, 16, BL[2])
    put(img, 29, 16, BL[0])
    # Inner top border of square handle opening + outer vertical post
    hline(img, 22, 25, 17, BL[0])
    put(img, 26, 17, BL[3])
    put(img, 27, 17, BL[3])
    put(img, 28, 17, BL[2])
    put(img, 29, 17, BL[0])
    for hy in range(18, 21):
        # x=23..25 stays transparent for clean square grip hole
        put(img, 26, hy, BL[0])
        put(img, 27, hy, BL[3])
        put(img, 28, hy, BL[1])
        put(img, 29, hy, BL[0])
    # Lower horizontal bar of square handle (with 3/4 top shelf catching light)
    hline(img, 22, 26, 21, BL[0])
    put(img, 27, 21, BL[3])
    put(img, 28, 21, BL[1])
    put(img, 29, 21, BL[0])
    hline(img, 22, 26, 22, BL[4])
    put(img, 27, 22, BL[3])
    put(img, 28, 22, BL[1])
    put(img, 29, 22, BL[0])
    hline(img, 22, 27, 23, BL[2])
    put(img, 28, 23, BL[1])
    put(img, 29, 23, BL[0])
    hline(img, 22, 28, 24, BL[0])

    # Oversized blue stoneware tankard cylindrical body (y=14..23, tapering wider toward base)
    for y in range(14, 24):
        x1, x2 = (5, 21) if y < 20 else (4, 22)
        put(img, x1, y, BL[0])
        put(img, x2, y, BL[0])
        for x in range(x1 + 1, x2):
            rel = x - cx if (cx := 13) else 0
            if rel <= -7:
                idx = 2
            elif rel == -6:
                idx = 3
            elif rel in (-5, -4):
                idx = 5  # glossy stoneware left-front highlight
            elif rel == -3:
                idx = 4
            elif rel <= 0:
                idx = 3
            elif rel <= 4:
                idx = 2
            else:
                idx = 1

            # Embossed stoneware cordon ridges at y=18 and y=22
            if y in (18, 22):
                idx = min(5, idx + 1) if rel <= 3 else idx
            # Embossed dwarven chevron frieze across y=19..21
            elif 19 <= y <= 21:
                zig = (x + y) % 4
                if zig == 0:
                    idx = min(5, idx + 1)
                elif zig == 2:
                    idx = max(1, idx - 1)
            # Subtle undercut shadow above pewter foot at y=23
            elif y == 23:
                idx = max(1, idx - 1)
            put(img, x, y, BL[idx])

    # 3/4 elliptical stoneware mouth rim & dark potting soil (y=11..16, x=5..21)
    hline(img, 8, 18, 11, BL[0])
    put(img, 6, 12, BL[0])
    put(img, 7, 12, BL[0])
    hline(img, 8, 14, 12, BL[3])
    hline(img, 15, 18, 12, BL[4])
    put(img, 19, 12, BL[0])
    put(img, 20, 12, BL[0])

    # Mounded potting soil inside tankard mouth
    soil_rows = {
        13: (7, 19, [SO[0], SO[1], SO[2], SO[3], SO[2], SO[2], SO[3], SO[2], SO[4], SO[2], SO[1], SO[1], SO[0]]),
        14: (7, 19, [SO[1], SO[2], SO[3], SO[4], SO[3], SO[4], SO[3], SO[3], SO[2], SO[2], SO[1], SO[1], SO[0]]),
        15: (8, 18, [SO[0], SO[1], SO[2], SO[2], SO[3], SO[2], SO[2], SO[1], SO[1], SO[0], SO[0]]),
    }
    for y, (sx1, sx2, s_cols) in soil_rows.items():
        for i, col in enumerate(s_cols):
            put(img, sx1 + i, y, col)

    # Outer & front stoneware rim lip wrapping cleanly around the soil
    put(img, 5, 13, BL[0])
    put(img, 6, 13, BL[4])
    put(img, 20, 13, BL[2])
    put(img, 21, 13, BL[0])

    put(img, 5, 14, BL[0])
    put(img, 6, 14, BL[5])
    put(img, 20, 14, BL[2])
    put(img, 21, 14, BL[0])

    put(img, 6, 15, BL[4])
    put(img, 7, 15, BL[5])
    put(img, 19, 15, BL[3])
    put(img, 20, 15, BL[2])

    hline(img, 7, 13, 16, BL[5])
    hline(img, 14, 16, 16, BL[4])
    hline(img, 17, 19, 16, BL[3])
    hline(img, 8, 14, 17, BL[2])
    hline(img, 15, 18, BL[1] and 17, BL[1])

    # Small basal barley leaves/blades arching at the rim
    leaf_left = [
        (8, 13, M[2]), (7, 12, M[3]), (6, 12, M[4]), (5, 13, M[4]), (4, 14, M[3]),
        (7, 13, M[0]), (6, 13, M[2]), (5, 14, M[0]), (3, 14, M[0]), (4, 13, M[0]), (6, 11, M[0]), (7, 11, M[0]),
    ]
    for lx, ly, lc in leaf_left:
        put(img, lx, ly, lc)

    leaf_right = [
        (16, 14, M[2]), (17, 13, M[3]), (18, 13, M[4]), (19, 14, M[3]),
        (17, 12, M[0]), (18, 12, M[0]), (19, 13, M[0]), (20, 14, M[0]), (18, 14, M[1]),
    ]
    for lx, ly, lc in leaf_right:
        put(img, lx, ly, lc)

    # Golden barley stalks rising from soil
    stalk_pixels = [
        # Left stalk
        (9, 13, Y[0]), (10, 13, Y[3]), (11, 13, Y[0]),
        (8, 12, Y[0]), (9, 12, Y[4]), (10, 12, Y[0]),
        (7, 11, Y[0]), (8, 11, Y[4]), (9, 11, Y[0]),
        # Center stalk
        (12, 14, Y[0]), (13, 14, Y[3]), (14, 14, Y[0]),
        (12, 13, Y[0]), (13, 13, Y[4]), (14, 13, Y[0]),
        (12, 12, Y[0]), (13, 12, Y[4]), (14, 12, Y[0]),
        (12, 11, Y[0]), (13, 11, Y[4]), (14, 11, Y[0]),
        # Right stalk
        (15, 13, Y[0]), (16, 13, Y[3]), (17, 13, Y[0]),
        (16, 12, Y[0]), (17, 12, Y[3]), (18, 12, Y[0]),
        (17, 11, Y[0]), (18, 11, Y[3]), (19, 11, Y[0]),
    ]
    for sx, sy, sc in stalk_pixels:
        put(img, sx, sy, sc)

    # Helper to outline a list of grain kernel pixels cleanly in yellow[0]
    def draw_barley_head(kernel_map, awn_list):
        for (kx, ky) in kernel_map:
            for nx, ny in ((kx - 1, ky), (kx + 1, ky), (kx, ky - 1), (kx, ky + 1)):
                if (nx, ny) not in kernel_map:
                    put(img, nx, ny, Y[0])
        for (kx, ky), col in kernel_map.items():
            put(img, kx, ky, col)
        for ax, ay, acol in awn_list:
            put(img, ax, ay, acol)

    # Head 1: Heavy left golden barley head arching up-left (x=3..9, y=3..10)
    head1_kernels = {
        (7, 10): Y[4], (8, 10): Y[3],
        (6, 9): Y[5], (7, 9): Y[1], (8, 9): Y[3],
        (6, 8): Y[5], (7, 8): Y[4], (8, 8): Y[2],
        (5, 7): Y[5], (6, 7): Y[1], (7, 7): Y[3],
        (4, 6): Y[5], (5, 6): Y[4], (6, 6): Y[2],
        (4, 5): Y[5], (5, 5): Y[1], (6, 5): Y[3],
        (3, 4): Y[5], (4, 4): Y[4], (5, 4): Y[2],
        (3, 3): Y[5], (4, 3): Y[3],
    }
    head1_awns = [
        (2, 2, Y[4]), (1, 1, ST[4]),
        (3, 1, Y[4]), (2, 3, ST[4]),
    ]
    draw_barley_head(head1_kernels, head1_awns)

    # Head 2: Heavy center golden barley head rising tall (x=11..15, y=1..10)
    head2_kernels = {
        (13, 10): Y[4],
        (12, 9): Y[4], (13, 9): Y[3], (14, 9): Y[2],
        (12, 8): Y[5], (13, 8): Y[1], (14, 8): Y[3],
        (12, 7): Y[4], (13, 7): Y[4], (14, 7): Y[2],
        (12, 6): Y[5], (13, 6): Y[1], (14, 6): Y[3],
        (12, 5): Y[4], (13, 5): Y[4], (14, 5): Y[2],
        (12, 4): Y[5], (13, 4): Y[1], (14, 4): Y[3],
        (12, 3): Y[5], (13, 3): Y[4], (14, 3): Y[2],
        (13, 2): Y[5],
    }
    head2_awns = [
        (12, 1, Y[4]), (13, 0, ST[4]), (14, 1, ST[4]),
    ]
    draw_barley_head(head2_kernels, head2_awns)

    # Head 3: Heavy right golden barley head arching & nodding right (x=17..26, y=3..10)
    head3_kernels = {
        (18, 10): Y[4], (19, 10): Y[2],
        (18, 9): Y[5], (19, 9): Y[1], (20, 9): Y[3],
        (19, 8): Y[5], (20, 8): Y[4], (21, 8): Y[2],
        (19, 7): Y[5], (20, 7): Y[1], (21, 7): Y[3],
        (20, 6): Y[5], (21, 6): Y[4], (22, 6): Y[2],
        (21, 5): Y[5], (22, 5): Y[1], (23, 5): Y[3],
        (22, 4): Y[5], (23, 4): Y[4], (24, 5): Y[4], (24, 6): Y[2],
        (25, 6): Y[3],
    }
    head3_awns = [
        (26, 4, ST[4]), (27, 5, Y[4]), (27, 7, ST[4]),
    ]
    draw_barley_head(head3_kernels, head3_awns)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-cog-pastry-tin", (32, 32), make_cog_pastry_tin()),
        ("fa-dwarven-granite-trundle", (48, 32), make_granite_trundle()),
        ("fa-dwarven-ale-stein-planter", (32, 32), make_ale_stein_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()