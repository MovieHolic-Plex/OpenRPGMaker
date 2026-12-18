import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

random.seed(42)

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


ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _c = hex_to_rgba(_hex)
        ALLOWED_RGB.add((_c[0], _c[1], _c[2]))


def col(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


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


def apply_4conn_outline(layer, outline_color):
    w, h = layer.size
    to_outline = []
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 255:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or layer.getpixel((nx, ny))[3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    to_outline.append((x, y))
    for x, y in to_outline:
        layer.putpixel((x, y), outline_color)


def composite_layer(dest, src):
    w, h = dest.size
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3] == 255:
                dest.putpixel((x, y), c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-elven-root-quilt-rack (48x32)
# ---------------------------------------------------------------------------
def build_root_quilt_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    SH0 = col("ink", 0)
    SH1 = col("ink", 1)

    B0 = col("ibushi", 0)
    B1 = col("ibushi", 1)
    B2 = col("ibushi", 2)
    B3 = col("ibushi", 3)
    B4 = col("ibushi", 4)
    B5 = col("ibushi", 5)
    B6 = col("ibushi", 6)
    B7 = col("ibushi", 7)
    BW = col("coolwhite", 5)

    N0 = col("navy", 0)
    N1 = col("navy", 1)
    N2 = col("navy", 2)
    N3 = col("navy", 3)
    N4 = col("navy", 4)
    N5 = col("navy", 5)

    C0 = col("cream", 0)
    C1 = col("cream", 1)
    C2 = col("cream", 2)
    C3 = col("cream", 3)
    C4 = col("cream", 4)
    C5 = col("cream", 5)
    C6 = col("cream", 6)

    # 1. Soft opaque contact shadows under forked root feet and hanging quilt
    draw.ellipse([2, 23, 7, 25], fill=SH1)
    hline(img, 3, 6, 24, SH0)
    draw.ellipse([4, 27, 11, 30], fill=SH1)
    draw.ellipse([5, 28, 10, 29], fill=SH0)

    draw.ellipse([41, 23, 46, 25], fill=SH1)
    hline(img, 42, 45, 24, SH0)
    draw.ellipse([37, 27, 44, 30], fill=SH1)
    draw.ellipse([38, 28, 43, 29], fill=SH0)

    draw.ellipse([13, 27, 35, 29], fill=SH1)
    hline(img, 15, 33, 28, SH0)

    # 2. Rear hanging flap of the straddling quilt (behind the rail)
    draw.rectangle([12, 11, 36, 23], fill=N1, outline=N0)
    vline(img, 13, 12, 22, N2)

    # 3. Low horizontal silver-birch rail (x=7..41, y=7..11)
    hline(img, 7, 41, 7, B0)
    hline(img, 7, 24, 8, BW)
    hline(img, 25, 41, 8, B7)
    hline(img, 7, 24, 9, B7)
    hline(img, 25, 41, 9, B6)
    hline(img, 7, 24, 10, B4)
    hline(img, 25, 41, 10, B3)
    hline(img, 7, 41, 11, B0)
    # Birch lenticels on exposed rail segments
    px(img, 10, 8, B3)
    px(img, 11, 8, B3)
    px(img, 9, 9, B2)
    px(img, 37, 9, B2)
    px(img, 38, 9, B2)
    px(img, 39, 8, B3)

    # 4. Left silver-birch post & forked root foot
    left_foot = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ld = ImageDraw.Draw(left_foot)
    # Upright root standard & curved top finial
    ld.polygon([(5, 5), (8, 4), (9, 6), (9, 20), (6, 20), (6, 7)], fill=B6)
    # Rear forked root toe (sweeping back-left in 3/4 view)
    ld.polygon([(6, 17), (2, 20), (2, 23), (5, 23), (8, 20)], fill=B6)
    # Front forked root toe (sweeping forward-down in 3/4 view)
    ld.polygon([(6, 19), (9, 19), (10, 24), (9, 28), (5, 28), (5, 25), (6, 22)], fill=B6)

    for y in range(4, 29):
        for x in range(2, 11):
            if left_foot.getpixel((x, y))[3] == 255:
                if y <= 6:
                    left_foot.putpixel((x, y), BW if x <= 7 else B7)
                elif x <= 4:
                    left_foot.putpixel((x, y), BW if y <= 21 else B6)
                elif x <= 6:
                    left_foot.putpixel((x, y), BW if y < 24 else B7)
                elif x == 7:
                    left_foot.putpixel((x, y), B7 if y < 25 else B6)
                elif x == 8:
                    left_foot.putpixel((x, y), B5)
                else:
                    left_foot.putpixel((x, y), B4)

    apply_4conn_outline(left_foot, B0)
    # Silver-birch dark horizontal bark lenticels inside left root post
    px(left_foot, 7, 8, B2)
    px(left_foot, 8, 8, B1)
    px(left_foot, 7, 13, B2)
    px(left_foot, 7, 17, B2)
    px(left_foot, 8, 17, B1)
    px(left_foot, 4, 21, B3)
    px(left_foot, 7, 24, B2)
    px(left_foot, 8, 24, B2)
    composite_layer(img, left_foot)

    # Re-open rail joint cleanly on right side of left post
    px(img, 9, 8, BW)
    px(img, 9, 9, B7)
    px(img, 9, 10, B4)

    # 5. Right silver-birch post & forked root foot
    right_foot = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rd = ImageDraw.Draw(right_foot)
    rd.polygon([(40, 4), (43, 5), (42, 7), (42, 20), (39, 20), (39, 6)], fill=B5)
    # Rear forked root toe (sweeping back-right)
    rd.polygon([(42, 17), (46, 20), (46, 23), (43, 23), (40, 20)], fill=B5)
    # Front forked root toe (sweeping forward-down)
    rd.polygon([(39, 19), (42, 19), (42, 22), (43, 25), (43, 28), (39, 28), (38, 24)], fill=B5)

    for y in range(4, 29):
        for x in range(38, 47):
            if right_foot.getpixel((x, y))[3] == 255:
                if y <= 6:
                    right_foot.putpixel((x, y), B7 if x <= 41 else B5)
                elif x <= 40:
                    right_foot.putpixel((x, y), B7 if y < 24 else B6)
                elif x == 41:
                    right_foot.putpixel((x, y), B5)
                elif x <= 43:
                    right_foot.putpixel((x, y), B4 if y >= 21 else B3)
                else:
                    right_foot.putpixel((x, y), B5 if y <= 21 else B3)

    apply_4conn_outline(right_foot, B0)
    # Silver-birch bark lenticels inside right root post
    px(right_foot, 40, 9, B2)
    px(right_foot, 41, 9, B1)
    px(right_foot, 40, 14, B2)
    px(right_foot, 40, 18, B2)
    px(right_foot, 41, 18, B1)
    px(right_foot, 44, 21, B2)
    px(right_foot, 40, 25, B2)
    px(right_foot, 41, 25, B1)
    composite_layer(img, right_foot)

    # Re-open rail joint cleanly on left side of right post
    px(img, 39, 8, B7)
    px(img, 39, 9, B6)
    px(img, 39, 10, B3)

    # 6. Folded indigo quilt straddling the rail (x=13..35, y=4..27)
    quilt = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    qd = ImageDraw.Draw(quilt)
    qd.polygon(
        [
            (14, 4),
            (34, 4),
            (35, 5),
            (35, 26),
            (32, 27),
            (16, 27),
            (13, 26),
            (13, 5),
        ],
        fill=N2,
    )

    # Shade 3/4 top plane (y=5..10, ~32% of quilt height) and vertical front fold (y=11..26)
    for y in range(4, 28):
        for x in range(13, 36):
            if quilt.getpixel((x, y))[3] == 0:
                continue
            if y == 5:
                quilt.putpixel((x, y), N3 if x <= 25 else N2)
            elif y in (6, 7, 8):
                if x <= 25:
                    quilt.putpixel((x, y), N5)
                elif x <= 31:
                    quilt.putpixel((x, y), N4)
                else:
                    quilt.putpixel((x, y), N3)
            elif y == 9:
                quilt.putpixel((x, y), N4 if x <= 27 else N3)
            elif y == 10:
                if x <= 21:
                    quilt.putpixel((x, y), N4)
                elif x <= 30:
                    quilt.putpixel((x, y), N3)
                else:
                    quilt.putpixel((x, y), N2)
            else:
                # Front fold vertical drape with top-left lighting
                if x == 14 and y <= 19:
                    quilt.putpixel((x, y), N4)
                elif x <= 21 and y <= 18:
                    quilt.putpixel((x, y), N3)
                elif x >= 31 or y >= 24:
                    quilt.putpixel((x, y), N1)
                elif x >= 28 and y >= 20:
                    quilt.putpixel((x, y), N1)
                else:
                    quilt.putpixel((x, y), N2)

    apply_4conn_outline(quilt, N0)

    # Quilted stitch dimples & double-fold seam detail on top plane
    for sx in (18, 24, 30):
        px(quilt, sx, 7, N3)
        px(quilt, sx, 9, N3)
    vline(quilt, 15, 6, 9, N4)
    vline(quilt, 33, 6, 9, N2)

    # Subtle ivory woven trim along bottom hem of front fold
    px(quilt, 14, 24, C4)
    px(quilt, 15, 24, C4)
    hline(quilt, 16, 23, 25, C4)
    hline(quilt, 24, 29, 25, C3)
    hline(quilt, 30, 32, 25, C2)
    px(quilt, 33, 24, C2)
    px(quilt, 34, 24, C1)

    # 7. Broad ivory leaf motif covering the front fold (x=16..32, y=12..23)
    leaf_rows = {
        12: (24, 24),
        13: (23, 25),
        14: (21, 27),
        15: (19, 29),
        16: (18, 30),
        17: (16, 32),
        18: (17, 31),
        19: (16, 32),
        20: (18, 30),
        21: (20, 28),
        22: (23, 25),
    }
    for ly, (x0, x1) in leaf_rows.items():
        for lx in range(x0, x1 + 1):
            # Subtle relief outline on right/bottom edges using darkest ivory shades
            if lx == x1 and ly >= 16:
                quilt.putpixel((lx, ly), C0 if ly >= 19 else C1)
            elif ly == 21 and lx >= 25:
                quilt.putpixel((lx, ly), C1)
            elif (lx - 24) + (ly - 17) <= -3:
                quilt.putpixel((lx, ly), C6)
            elif (lx - 24) + (ly - 17) <= 1:
                quilt.putpixel((lx, ly), C5)
            elif (lx - 24) + (ly - 17) <= 4:
                quilt.putpixel((lx, ly), C4)
            else:
                quilt.putpixel((lx, ly), C3)

    # Curved leaf petiole stem at base
    px(quilt, 24, 22, C3)
    px(quilt, 23, 23, C4)
    px(quilt, 24, 23, C1)

    # Central midrib and branching herringbone leaf veins
    for vy in range(14, 22):
        px(quilt, 24, vy, C2 if vy <= 17 else C1)
    # Upper pair of lateral veins
    for vx, vy in ((23, 17), (22, 16), (20, 16), (25, 17), (26, 16), (28, 16)):
        px(quilt, vx, vy, C2)
    # Lower pair of broad lateral veins
    for vx, vy in ((23, 19), (21, 18), (19, 18), (25, 19), (27, 18), (29, 18)):
        px(quilt, vx, vy, C2 if vx < 24 else C1)

    composite_layer(img, quilt)
    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-elven-moonflower-fan (32x32)
# ---------------------------------------------------------------------------
def draw_burgundy_leaf(canvas, pts, base_xy, tip_xy, darken_right=False):
    M0 = col("maple", 0)
    M1 = col("maple", 1)
    M2 = col("maple", 2)
    M3 = col("red", 2)
    M4 = col("pink", 2)

    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon(pts, fill=M2)

    bx, by = base_xy
    tx, ty = tip_xy
    vx, vy = tx - bx, ty - by
    length = max(1.0, math.hypot(vx, vy))
    nx, ny = -vy / length, vx / length
    # Orient normal toward top-left light (-1, -1)
    if nx * (-1.0) + ny * (-1.0) < 0:
        nx, ny = -nx, -ny

    w, h = canvas.size
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 0:
                continue
            side = (x - bx) * nx + (y - by) * ny
            along = ((x - bx) * vx + (y - by) * vy) / (length * length)
            if abs(side) < 0.55 and 0.15 < along < 0.88:
                layer.putpixel((x, y), M1 if along < 0.5 else M3)
            elif side >= 0:
                if darken_right:
                    layer.putpixel((x, y), M4 if side > 2.2 else M3)
                else:
                    layer.putpixel((x, y), M4 if side > 1.4 else M3)
            else:
                if darken_right or side < -1.6 or along < 0.25:
                    layer.putpixel((x, y), M1)
                else:
                    layer.putpixel((x, y), M2)

    apply_4conn_outline(layer, M0)
    composite_layer(canvas, layer)


def build_moonflower_fan():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    SH0 = col("ink", 0)
    SH1 = col("ink", 1)

    M0 = col("maple", 0)
    M1 = col("maple", 1)

    W0 = col("white", 0)
    W1 = col("white", 1)
    W2 = col("white", 2)
    W3 = col("white", 3)
    W4 = col("white", 4)
    W5 = col("white", 5)
    W6 = col("white", 6)

    G0 = col("yellow", 0)
    G1 = col("yellow", 1)
    G2 = col("yellow", 2)
    G3 = col("yellow", 3)
    G4 = col("yellow", 4)
    G5 = col("yellow", 5)

    # 1. Soft opaque contact shadow under the rosette
    draw.ellipse([3, 25, 28, 30], fill=SH1)
    draw.ellipse([6, 26, 25, 29], fill=SH0)

    # 2. Burgundy leaf rosette in 3/4 top-down perspective (back leaves to front leaves)
    draw_burgundy_leaf(img, [(15, 22), (10, 15), (3, 15), (5, 20), (12, 23)], (14, 21), (3, 15), False)
    draw_burgundy_leaf(img, [(16, 22), (21, 15), (28, 15), (26, 20), (19, 23)], (17, 21), (28, 15), True)
    draw_burgundy_leaf(img, [(14, 22), (8, 18), (1, 20), (2, 23), (8, 25), (14, 24)], (14, 22), (1, 21), False)
    draw_burgundy_leaf(img, [(17, 22), (23, 18), (30, 20), (29, 23), (23, 25), (17, 24)], (17, 22), (30, 21), True)
    draw_burgundy_leaf(img, [(14, 23), (8, 22), (4, 27), (8, 29), (14, 26)], (14, 23), (4, 27), False)
    draw_burgundy_leaf(img, [(17, 23), (23, 22), (27, 27), (23, 29), (17, 26)], (17, 23), (27, 27), True)
    draw_burgundy_leaf(img, [(13, 23), (11, 26), (15, 30), (16, 30), (20, 26), (18, 23)], (15.5, 23), (15.5, 30), False)

    # Deepen central rosette cup where the trumpet bases emerge directly
    draw.ellipse([12, 19, 19, 23], fill=M1, outline=M0)

    # 3. Upper-left broad white trumpet flower fanning up-left
    fl_left = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dl = ImageDraw.Draw(fl_left)
    # Trumpet tube rising directly from rosette center
    dl.polygon([(12, 20), (15, 19), (13, 9), (6, 12)], fill=W4)
    # Broad flaring 5-lobed trumpet bell
    dl.ellipse([2, 2, 14, 13], fill=W5)
    dl.polygon([(1, 4), (5, 2), (4, 8)], fill=W6)
    dl.polygon([(6, 1), (11, 2), (9, 6)], fill=W6)
    dl.polygon([(11, 2), (15, 5), (12, 8)], fill=W5)
    dl.polygon([(1, 8), (3, 13), (7, 12)], fill=W4)

    for y in range(1, 21):
        for x in range(1, 16):
            if fl_left.getpixel((x, y))[3] == 0:
                continue
            if y >= 13:
                # Tapered trumpet tube top-left lit, right shaded
                if x <= 10:
                    fl_left.putpixel((x, y), W5)
                elif x <= 12:
                    fl_left.putpixel((x, y), W4)
                else:
                    fl_left.putpixel((x, y), W2)
            else:
                if x + y <= 11:
                    fl_left.putpixel((x, y), W6)
                elif x + y <= 15:
                    fl_left.putpixel((x, y), W5)
                elif x + y <= 18:
                    fl_left.putpixel((x, y), W4)
                else:
                    fl_left.putpixel((x, y), W3 if x <= 10 else W2)

    # Angled golden throat inside upper-left trumpet cup
    dl.ellipse([5, 5, 9, 9], fill=G4)
    dl.ellipse([6, 6, 8, 8], fill=G3)
    px(fl_left, 7, 7, G1)
    px(fl_left, 6, 6, G5)
    # Front-lower white petal lip curling in front of throat
    hline(fl_left, 4, 8, 9, W6)
    hline(fl_left, 5, 9, 10, W5)
    # Trumpet tube flutes
    px(fl_left, 10, 13, W3)
    px(fl_left, 11, 15, W3)
    px(fl_left, 12, 17, W2)

    apply_4conn_outline(fl_left, W0)
    composite_layer(img, fl_left)

    # 4. Upper-right broad white trumpet flower fanning up-right
    fl_right = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dr = ImageDraw.Draw(fl_right)
    dr.polygon([(16, 19), (19, 20), (25, 12), (18, 9)], fill=W3)
    dr.ellipse([17, 2, 29, 13], fill=W4)
    dr.polygon([(26, 2), (30, 4), (27, 8)], fill=W4)
    dr.polygon([(20, 2), (25, 1), (22, 6)], fill=W5)
    dr.polygon([(16, 5), (20, 2), (19, 8)], fill=W6)
    dr.polygon([(24, 12), (28, 13), (30, 8)], fill=W2)

    for y in range(1, 21):
        for x in range(16, 31):
            if fl_right.getpixel((x, y))[3] == 0:
                continue
            if y >= 13:
                if x <= 19:
                    fl_right.putpixel((x, y), W4)
                elif x <= 21:
                    fl_right.putpixel((x, y), W3)
                else:
                    fl_right.putpixel((x, y), W1)
            else:
                if x <= 21 and y <= 6:
                    fl_right.putpixel((x, y), W6)
                elif x <= 24 and y <= 8:
                    fl_right.putpixel((x, y), W5)
                elif x <= 26 and y <= 10:
                    fl_right.putpixel((x, y), W4)
                elif x <= 27:
                    fl_right.putpixel((x, y), W3)
                else:
                    fl_right.putpixel((x, y), W2)

    # Angled golden throat inside upper-right trumpet cup
    dr.ellipse([22, 5, 26, 9], fill=G4)
    dr.ellipse([23, 6, 25, 8], fill=G3)
    px(fl_right, 24, 7, G1)
    px(fl_right, 25, 6, G5)
    hline(fl_right, 23, 27, 9, W5)
    hline(fl_right, 22, 26, 10, W4)
    px(fl_right, 21, 13, W2)
    px(fl_right, 20, 15, W2)
    px(fl_right, 19, 17, W1)

    apply_4conn_outline(fl_right, W0)
    composite_layer(img, fl_right)

    # 5. Lowest forward-facing broad white trumpet flower around deep golden throat
    # 5a. 3/4 visible top hood/tube of forward-pointing trumpet behind flaring corolla
    hood = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hood)
    dh.ellipse([12, 8, 19, 14], fill=W4)
    for y in range(8, 15):
        for x in range(12, 20):
            if hood.getpixel((x, y))[3] == 255:
                if x <= 14:
                    hood.putpixel((x, y), W6)
                elif x <= 16:
                    hood.putpixel((x, y), W5)
                elif x == 17:
                    hood.putpixel((x, y), W3)
                else:
                    hood.putpixel((x, y), W2)
    apply_4conn_outline(hood, W0)
    composite_layer(img, hood)

    # 5b. Broad 5-lobed white corolla facing forward (x=8..23, y=10..25)
    front_fl = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    df = ImageDraw.Draw(front_fl)
    df.ellipse([9, 11, 22, 24], fill=W5)
    # 5 broad moonflower petal lobes
    df.polygon([(12, 12), (15, 10), (16, 10), (19, 12)], fill=W6)
    df.polygon([(10, 13), (8, 15), (8, 18), (10, 20)], fill=W6)
    df.polygon([(21, 13), (23, 15), (23, 18), (21, 20)], fill=W4)
    df.polygon([(9, 19), (10, 24), (13, 25), (15, 23)], fill=W5)
    df.polygon([(22, 19), (21, 24), (18, 25), (16, 23)], fill=W3)

    for y in range(10, 26):
        for x in range(8, 24):
            if front_fl.getpixel((x, y))[3] == 0:
                continue
            score = (x - 15.5) * 0.9 + (y - 17.5) * 0.9
            if score <= -4.5:
                front_fl.putpixel((x, y), W6)
            elif score <= -0.5:
                front_fl.putpixel((x, y), W5)
            elif score <= 3.2:
                front_fl.putpixel((x, y), W4)
            elif score <= 6.2:
                front_fl.putpixel((x, y), W3)
            else:
                front_fl.putpixel((x, y), W2)

    # Radial petal pleats leading into the throat
    for px_c, py_c, pc in (
        (15, 13, W4),
        (10, 16, W4),
        (21, 16, W3),
        (12, 22, W3),
        (19, 22, W2),
        (20, 23, W1),
    ):
        px(front_fl, px_c, py_c, pc)

    # Deep golden throat centered in the forward-facing bloom (x=12..19, y=14..21)
    df.ellipse([12, 14, 19, 21], fill=G4)
    # Nectar-guide golden rays bleeding onto petal ribs
    for gx, gy in ((15, 13), (16, 13), (11, 17), (20, 17), (13, 22), (18, 22)):
        px(front_fl, gx, gy, G5 if gx <= 16 and gy <= 17 else G4)
    df.ellipse([13, 15, 18, 20], fill=G3)
    df.ellipse([14, 16, 17, 19], fill=G2)
    # Recessed throat shadow on upper-left interior wall, bright gold on lower-right wall + stamens
    px(front_fl, 14, 17, G1)
    px(front_fl, 15, 16, G1)
    px(front_fl, 16, 17, G1)
    px(front_fl, 15, 17, G0)
    px(front_fl, 15, 18, G0)
    px(front_fl, 16, 18, G5)
    px(front_fl, 14, 19, G5)
    px(front_fl, 17, 18, G4)

    apply_4conn_outline(front_fl, W0)
    composite_layer(img, front_fl)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-elven-fluted-stump (16x16)
# ---------------------------------------------------------------------------
def build_fluted_stump():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    SH0 = col("ink", 0)
    SH1 = col("ink", 1)

    B0 = col("ibushi", 0)
    B1 = col("ibushi", 1)
    B2 = col("ibushi", 2)
    B3 = col("ibushi", 3)
    B4 = col("ibushi", 4)
    B5 = col("ibushi", 5)
    B6 = col("ibushi", 6)
    B7 = col("ibushi", 7)
    BW = col("coolwhite", 5)

    # Oval lilac cut-surface shades
    L0 = col("concrete", 1)  # deep violet-lilac pith
    L1 = col("white", 0)     # dark lilac growth ring
    L2 = col("navy", 5)      # lavender-lilac heartwood
    L3 = col("white", 1)     # mid lilac
    L4 = col("white", 2)     # pale lilac
    L5 = col("white", 3)     # bright pale lilac highlight

    # 1. Soft opaque contact shadow under the flared root toes (y=13..14)
    px(img, 1, 13, SH1)
    px(img, 14, 13, SH0)
    px(img, 15, 13, SH1)
    hline(img, 2, 4, 14, SH0)
    px(img, 5, 14, SH1)
    hline(img, 6, 8, 14, SH0)
    px(img, 9, 14, SH1)
    hline(img, 10, 13, 14, SH0)
    px(img, 14, 14, SH1)

    # 2. 3/4 Top plane: oval lilac cut surface (y=1..6, ~42% of stump height)
    # y=1: top bark outline
    hline(img, 4, 11, 1, B0)

    # y=2
    row2 = [(3, B0), (4, BW), (5, L5), (6, L5), (7, L4), (8, L4), (9, L3), (10, L3), (11, B6), (12, B0)]
    for x, c in row2:
        px(img, x, 2, c)

    # y=3
    row3 = [
        (2, B0), (3, BW), (4, L5), (5, L4), (6, L2), (7, L2),
        (8, L1), (9, L2), (10, L3), (11, L4), (12, B5), (13, B0),
    ]
    for x, c in row3:
        px(img, x, 3, c)

    # y=4 (heartwood pith & lilac growth rings)
    row4 = [
        (2, B0), (3, B7), (4, L4), (5, L2), (6, L1), (7, L0),
        (8, L0), (9, L1), (10, L2), (11, L3), (12, B4), (13, B0),
    ]
    for x, c in row4:
        px(img, x, 4, c)

    # y=5
    row5 = [
        (2, B0), (3, B7), (4, L4), (5, L3), (6, L2), (7, L4),
        (8, L4), (9, L2), (10, L1), (11, L3), (12, B4), (13, B0),
    ]
    for x, c in row5:
        px(img, x, 5, c)

    # y=6: front rim of cut oval indenting into the two deep flutes at x=5 and x=9
    row6 = [
        (2, B0), (3, BW), (4, B7), (5, L0), (6, BW), (7, B7),
        (8, B6), (9, L0), (10, B6), (11, B5), (12, B3), (13, B0),
    ]
    for x, c in row6:
        px(img, x, 6, c)

    # 3. Pale silver-barked squat trunk widening at the foot, with two deep flutes (x=5, x=9)
    # y=7
    row7 = [
        (2, B0), (3, BW), (4, B7), (5, B1), (6, BW), (7, B7),
        (8, B6), (9, B1), (10, B6), (11, B5), (12, B3), (13, B0),
    ]
    for x, c in row7:
        px(img, x, 7, c)

    # y=8
    row8 = [
        (2, B0), (3, BW), (4, B6), (5, B1), (6, BW), (7, B7),
        (8, B5), (9, B1), (10, B6), (11, B4), (12, B3), (13, B0),
    ]
    for x, c in row8:
        px(img, x, 8, c)

    # y=9 (with subtle silver-birch bark lenticels)
    row9 = [
        (2, B0), (3, B4), (4, B7), (5, B1), (6, BW), (7, B6),
        (8, B5), (9, B1), (10, B5), (11, B4), (12, B2), (13, B0),
    ]
    for x, c in row9:
        px(img, x, 9, c)

    # y=10 (widening at the foot to x=1..14)
    row10 = [
        (1, B0), (2, BW), (3, B7), (4, B5), (5, B1), (6, BW), (7, B7),
        (8, B5), (9, B1), (10, B6), (11, B5), (12, B3), (13, B2), (14, B0),
    ]
    for x, c in row10:
        px(img, x, 10, c)

    # y=11 (broad flared foot)
    row11 = [
        (1, B0), (2, BW), (3, B7), (4, B4), (5, B2), (6, B7), (7, B6),
        (8, B4), (9, B1), (10, B5), (11, B4), (12, B3), (13, B2), (14, B0),
    ]
    for x, c in row11:
        px(img, x, 11, c)

    # y=12 (three root buttresses separated by the two deep flute arches)
    row12 = [
        (1, B0), (2, B7), (3, B6), (4, B4), (5, B0), (6, B7), (7, B6),
        (8, B4), (9, B0), (10, B5), (11, B4), (12, B3), (13, B2), (14, B0),
    ]
    for x, c in row12:
        px(img, x, 12, c)

    # y=13 (bottom bark outline of the three root lobes with contact shadow inside flute notches)
    hline(img, 2, 4, 13, B0)
    px(img, 5, 13, SH0)
    hline(img, 6, 8, 13, B0)
    px(img, 9, 13, SH0)
    hline(img, 10, 13, 13, B0)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-root-quilt-rack", (48, 32), build_root_quilt_rack()),
        ("fa-elven-moonflower-fan", (32, 32), build_moonflower_fan()),
        ("fa-elven-fluted-stump", (16, 16), build_fluted_stump()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()