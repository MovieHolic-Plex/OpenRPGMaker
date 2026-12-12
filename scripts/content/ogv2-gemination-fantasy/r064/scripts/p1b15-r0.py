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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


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
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_cabbage_cart():
    """48x32: Three oversized orange carrots fill a little blue cart lengthwise,
    their broad green tops protruding past the snowy rear board above two red wheels."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    bl = PAL["blue"]
    nv = PAL["navy"]
    orng = PAL["orange"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    red = PAL["red"]
    wd = PAL["wood"]
    st = PAL["steel"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow (opaque dark shades)
    hline(img, 8, 36, 29, pav[0])
    hline(img, 10, 34, 30, pav[0])
    hline(img, 11, 19, 29, asp[0])
    hline(img, 12, 18, 30, asp[0])
    hline(img, 25, 33, 29, asp[0])
    hline(img, 26, 32, 30, asp[0])
    hline(img, 37, 42, 29, pav[0])

    # 2. Wooden pull-handles on the front-left in 3/4 depth
    # Far handle shaft
    hline(img, 2, 8, 10, wd[0])
    hline(img, 2, 8, 11, wd[4])
    hline(img, 2, 8, 12, wd[1])
    # Front handle crossbar
    vline(img, 1, 11, 17, wd[0])
    vline(img, 2, 11, 17, wd[5])
    vline(img, 3, 12, 16, wd[3])
    # Near handle shaft
    hline(img, 2, 7, 16, wd[0])
    hline(img, 2, 7, 17, wd[5])
    hline(img, 2, 7, 18, wd[2])
    hline(img, 3, 7, 19, wd[0])
    # Steel bracket joining shafts to front of cart
    fill_rect(img, 5, 17, 7, 19, st[2])
    put(img, 6, 17, st[5])
    put(img, 5, 19, st[0])

    # 3. Blue cart back wall, left headboard, and interior hollow (3/4 oblique)
    # Interior bed shadow
    draw.polygon([(9, 5), (35, 5), (33, 15), (7, 15)], fill=nv[1])
    # Back rail top rim
    hline(img, 9, 35, 4, bl[0])
    hline(img, 9, 35, 5, bl[4])
    hline(img, 10, 34, 6, bl[1])
    # Left headboard (oblique from (9,5) to (7,15))
    for i in range(11):
        y = 5 + i
        x_left = 9 - (i * 2) // 10
        put(img, x_left - 1, y, bl[0])
        put(img, x_left, y, bl[5] if i < 6 else bl[4])
        put(img, x_left + 1, y, bl[3])
        put(img, x_left + 2, y, bl[1])
    # Small snow tuft on back-left corner
    hline(img, 9, 13, 4, cw[4])
    hline(img, 10, 12, 3, wh[6])
    put(img, 9, 3, cw[0])
    put(img, 13, 3, cw[0])
    put(img, 13, 5, cw[2])

    # 4. Rear board core structure (right end: oblique (35,5) to (33,15), vertical down to y=22)
    draw.polygon([(35, 5), (36, 6), (36, 19), (33, 22), (33, 15)], fill=bl[2])
    vline(img, 36, 6, 19, bl[0])
    vline(img, 35, 6, 19, bl[1])
    vline(img, 34, 14, 21, bl[2])

    # Helper to draw one broad leafy carrot top plume + plump lengthwise carrot
    def draw_leaf_cluster(cx, cy, lobes):
        # Outline pass
        pts = set()
        for lx, ly, rx, ry in lobes:
            for y in range(int(ly - ry - 1), int(ly + ry + 2)):
                for x in range(int(lx - rx - 1), int(lx + rx + 2)):
                    if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                        pts.add((x, y))
        for x, y in pts:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in pts:
                    put(img, nx, ny, fol[0])
        for x, y in sorted(pts, key=lambda p: (p[1], p[0])):
            rel_y = y - cy
            rel_x = x - cx
            if rel_y <= -2:
                col = fol[6] if (x + y) % 3 != 0 else fol[5]
            elif rel_y <= 0:
                col = fol[5] if rel_x < 6 else fol[4]
            elif rel_y <= 2:
                col = fol[4] if (x % 2 == 0) else fol[3]
            else:
                col = fol[2] if rel_y <= 3 else fol[1]
            put(img, x, y, col)
        # Bright stem ribs emerging from carrot crown
        hline(img, cx, cx + 4, cy, grn[4])
        hline(img, cx + 1, cx + 6, cy - 1, fol[6])
        put(img, cx + 7, cy - 2, fol[6])
        put(img, cx + 5, cy + 1, fol[5])

    def draw_carrot(x_tip, x_crown, y_tip, y_crown, r_max):
        length = float(x_crown - x_tip)
        body = {}
        for x in range(x_tip, x_crown + 1):
            t = (x - x_tip) / length
            yc = y_tip + (y_crown - y_tip) * t
            if t < 0.85:
                rad = 0.9 + (r_max - 0.9) * (t / 0.85) ** 0.72
            else:
                u = (t - 0.85) / 0.15
                rad = r_max * math.sqrt(max(0.15, 1.0 - 0.55 * u * u))
            y0 = int(math.floor(yc - rad))
            y1 = int(math.ceil(yc + rad))
            body[x] = (yc, rad, y0, y1)

        # Outline around carrot
        carrot_pts = {(x, y) for x, (_, _, y0, y1) in body.items() for y in range(y0, y1 + 1)}
        for x, y in carrot_pts:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in carrot_pts:
                    put(img, nx, ny, orng[0])

        # Cylindrical orange shading + root growth creases
        for x, (yc, rad, y0, y1) in body.items():
            span = max(1, y1 - y0)
            is_crease = ((x - x_tip) % 4 == 2) and (x_tip + 2 < x < x_crown - 1)
            for y in range(y0, y1 + 1):
                v = (y - y0) / float(span)
                if v <= 0.25:
                    col = orng[5] if (x_crown - 10 <= x <= x_crown - 3 and not is_crease) else orng[4]
                elif v <= 0.58:
                    col = orng[2] if is_crease else orng[3]
                elif v <= 0.82:
                    col = orng[1] if is_crease else orng[2]
                else:
                    col = orng[1]
                put(img, x, y, col)
        # Dark root pocket at crown
        put(img, x_crown, int(round(y_crown)), fol[1])
        put(img, x_crown - 1, int(round(y_crown)), fol[2])

    # Back carrot (#1) + upper green foliage plume
    draw_leaf_cluster(
        35, 6,
        [(38, 5, 3.2, 2.2), (41, 4, 3.4, 2.1), (43, 6, 2.8, 2.0), (39, 7, 3.0, 1.8)],
    )
    draw_carrot(11, 35, 7.0, 6.2, 2.3)

    # Snowy cushion on rear board between carrot 1 & 2
    fill_rect(img, 34, 7, 36, 9, cw[3])
    put(img, 35, 7, wh[6])
    put(img, 36, 4, wh[6])
    hline(img, 34, 36, 3, cw[0])
    hline(img, 34, 35, 4, wh[6])
    put(img, 36, 5, cw[3])

    # Middle carrot (#2) + broad center foliage plume
    draw_leaf_cluster(
        34, 10,
        [(38, 10, 3.5, 2.4), (42, 9, 3.5, 2.3), (44, 11, 2.6, 2.1), (40, 12, 3.2, 2.0)],
    )
    draw_carrot(10, 34, 10.0, 9.5, 2.4)

    # Front carrot (#3) + lower broad foliage plume protruding past snowy rear board
    draw_carrot(9, 33, 13.0, 12.6, 2.4)

    # Snowy rear board top & front-right drift (y=13..18, x=31..36) before lower leaves overhang right of it
    fill_rect(img, 32, 13, 35, 16, cw[4])
    hline(img, 32, 35, 13, wh[6])
    hline(img, 31, 34, 14, wh[6])
    hline(img, 32, 35, 15, cw[4])
    hline(img, 32, 36, 16, cw[2])
    put(img, 35, 17, cw[2])
    put(img, 35, 18, cw[1])
    put(img, 31, 13, cw[0])
    put(img, 36, 14, cw[0])
    put(img, 36, 15, cw[1])

    # Lower green carrot top protruding past the snowy rear board (x=35..45, y=12..19)
    draw_leaf_cluster(
        34, 13,
        [(38, 14, 3.2, 2.3), (41, 15, 3.4, 2.4), (43, 17, 2.6, 2.0), (39, 17, 2.8, 2.1)],
    )
    # Tiny snow flecks resting on leaf tops
    put(img, 41, 3, wh[6])
    put(img, 42, 3, cw[4])
    put(img, 43, 8, wh[6])
    put(img, 40, 14, cw[5])

    # 5. Front blue cart side wall (x=7..33, y=15..22)
    hline(img, 7, 33, 15, bl[5])
    hline(img, 8, 32, 16, bl[4])
    hline(img, 8, 32, 17, bl[3])
    hline(img, 8, 32, 18, bl[3])
    hline(img, 8, 32, 19, bl[1])  # horizontal plank seam
    hline(img, 8, 32, 20, bl[2])
    hline(img, 8, 32, 21, bl[1])
    hline(img, 7, 33, 22, bl[0])
    # Shade right end of front wall darker
    for y in range(16, 22):
        for x in range(28, 33):
            if y != 19:
                put(img, x, y, bl[2] if y < 19 else bl[1])
    # Corner posts & outlines + steel rivets
    vline(img, 7, 15, 22, bl[0])
    vline(img, 8, 16, 21, bl[4])
    vline(img, 32, 16, 21, bl[1])
    vline(img, 33, 15, 22, bl[0])
    put(img, 8, 17, st[5])
    put(img, 8, 20, st[4])
    put(img, 32, 18, st[4])
    put(img, 32, 20, st[3])
    # Re-accent snowy drifts sitting over the front rail & snowy rear board corner
    hline(img, 8, 12, 14, cw[0])
    hline(img, 8, 12, 15, wh[6])
    hline(img, 9, 11, 16, cw[3])
    hline(img, 21, 25, 15, wh[6])
    hline(img, 22, 24, 16, cw[3])
    hline(img, 31, 34, 14, wh[6])
    hline(img, 31, 35, 15, wh[5])
    hline(img, 32, 35, 16, cw[3])
    put(img, 33, 17, cw[2])
    put(img, 30, 15, cw[1])

    # Subtle blue wood grain texture
    for _ in range(6):
        gx = rng.randint(10, 27)
        gy = rng.choice([17, 18, 20])
        put(img, gx, gy, bl[4] if gy < 19 else bl[3])

    # 6. Two spoked red wheels beneath the cart (cx=15, cy=24 and cx=29, cy=24)
    def draw_red_wheel(cx, cy):
        # 1px cast shadow on cart panel above wheel + 3/4 tread depth on right
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 26:
                    put(img, cx + dx + 1, cy + dy, red[0])
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d = math.hypot(dx, dy)
                x, y = cx + dx, cy + dy
                if 4.2 <= d <= 5.25:
                    put(img, x, y, red[0])
                elif 3.0 <= d < 4.2:
                    if dx + dy <= -2:
                        col = red[5]
                    elif dx + dy <= 1:
                        col = red[4]
                    elif dx + dy <= 3:
                        col = red[3]
                    else:
                        col = red[2]
                    put(img, x, y, col)
                elif 1.4 < d < 3.0:
                    # Spokes (cross + diagonal accents) over dark wheel gap
                    if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                        put(img, x, y, red[3] if (dx + dy <= 0) else red[2])
                    else:
                        put(img, x, y, asp[0])
                elif d <= 1.4:
                    put(img, x, y, st[3])
        # Crisp hub highlight & outline
        put(img, cx - 1, cy - 1, red[2])
        put(img, cx, cy, st[6])
        put(img, cx + 1, cy, st[3])
        put(img, cx, cy + 1, st[2])
        put(img, cx + 1, cy + 1, st[0])
        # Tiny snow dust on bottom tire
        put(img, cx - 1, cy + 4, cw[3])
        put(img, cx, cy + 4, cw[2])

    draw_red_wheel(15, 24)
    draw_red_wheel(29, 24)

    return img


def draw_waffle_stack():
    """32x16: Three thick six-pointed waffles sit slightly askew on a dark wooden board,
    with powdered sugar on the top waffle and amber layers showing at the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    dw = PAL["darkwood"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    wh = PAL["white"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow (opaque dark shades)
    hline(img, 5, 26, 15, pav[0])
    hline(img, 8, 23, 15, asp[0])
    hline(img, 3, 28, 14, dw[0])

    # 2. Dark wooden board in 3/4 top-down view (wide oval board + small side handles)
    def in_board(x, y):
        dx = (x - 15.5) / 13.4
        dy = (y - 10.3) / 3.35
        if dx * dx + dy * dy <= 1.0:
            return True
        # Small carved board side lug handles
        if 9 <= y <= 11 and (1 <= x <= 3 or 28 <= x <= 30):
            return True
        return False

    # Board front vertical thickness (extruded +1..2 px)
    for y in range(7, 15):
        for x in range(1, 31):
            if in_board(x, y - 1) and not in_board(x, y):
                col = dw[2] if x < 14 else dw[1]
                if x in (1, 30):
                    col = dw[0]
                put(img, x, y, col)
            elif in_board(x, y - 2) and not in_board(x, y - 1) and not in_board(x, y):
                put(img, x, y, dw[0])

    # Board top plane + wood grain + dark wood outline
    for y in range(6, 15):
        for x in range(1, 31):
            if in_board(x, y):
                is_edge = any(
                    not in_board(nx, ny)
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if is_edge and y <= 10:
                    put(img, x, y, dw[0])
                elif is_edge and (x <= 2 or x >= 29):
                    put(img, x, y, dw[0])
                else:
                    if x < 11:
                        col = dw[5] if (x + y * 2) % 4 == 0 else dw[4]
                    elif x < 21:
                        col = dw[4] if (x + y) % 3 == 0 else dw[3]
                    else:
                        col = dw[3] if (x + y) % 4 == 0 else dw[2]
                    # Front bevel highlight along board lip
                    if not in_board(x, y + 1):
                        col = dw[4] if x < 16 else dw[3]
                    put(img, x, y, col)

    # Shadow cast by waffle stack onto the dark wood board
    fill_ellipse(img, 16.0, 11.2, 10.2, 2.3, dw[1])

    # 3. Six-pointed star waffle mask & layered 3/4 renderer
    def star_polar(x, y, cx, cy, rx, ry, theta):
        ux = (x - cx) / rx
        uy = (y - cy) / ry
        r = math.hypot(ux, uy)
        a = math.atan2(uy, ux) - theta
        # 6-fold star modulation: t=1 at 6 tips, t=0 at 6 valleys
        phase = ((a * 6.0 / (2.0 * math.pi)) + 0.5) % 1.0
        t = abs(phase - 0.5) * 2.0
        r_bound = 0.56 + 0.44 * (t ** 0.85)
        return r, r_bound, t, a

    def in_waffle(x, y, cx, cy, rx, ry, theta):
        r, r_bound, _, _ = star_polar(x, y, cx, cy, rx, ry, theta)
        return r <= r_bound

    def render_waffle(cx, cy, rx, ry, theta, is_top=False):
        # Extruded 2px front thickness showing rich amber layers
        for y in range(1, 15):
            for x in range(2, 30):
                top_here = in_waffle(x, y, cx, cy, rx, ry, theta)
                top_up1 = in_waffle(x, y - 1, cx, cy, rx, ry, theta)
                top_up2 = in_waffle(x, y - 2, cx, cy, rx, ry, theta)

                if not top_here and top_up1:
                    # Upper row of front amber thickness
                    notch = (x % 3 == 1)
                    if x < cx - 3:
                        col = orng[3] if notch else orng[4]
                    elif x < cx + 3:
                        col = orng[2] if notch else orng[4]
                    else:
                        col = orng[1] if notch else orng[3]
                    if not in_waffle(x - 1, y - 1, cx, cy, rx, ry, theta) or not in_waffle(
                        x + 1, y - 1, cx, cy, rx, ry, theta
                    ):
                        col = orng[0]
                    put(img, x, y, col)
                elif not top_here and not top_up1 and top_up2:
                    # Lower row / toasted separation seam of amber waffle
                    if x < cx + 2:
                        col = orng[2] if (x % 2 == 0) else orng[1]
                    else:
                        col = orng[1]
                    if not in_waffle(x, y - 1, cx, cy, rx, ry, theta) and (
                        not in_waffle(x - 1, y - 2, cx, cy, rx, ry, theta)
                        or not in_waffle(x + 1, y - 2, cx, cy, rx, ry, theta)
                    ):
                        col = orng[0]
                    # Crisp dark toasted bottom line separating layers
                    if not in_waffle(x, y - 1, cx, cy, rx, ry, theta):
                        if y >= cy + 1.5:
                            col = orng[1] if (cx - 4 <= x <= cx + 2 and x % 2 == 0) else orng[0]
                    put(img, x, y, col)

        # Top surface of the waffle
        for y in range(0, 14):
            for x in range(2, 30):
                if not in_waffle(x, y, cx, cy, rx, ry, theta):
                    continue
                r, r_bound, t, _ = star_polar(x, y, cx, cy, rx, ry, theta)
                edge_up = not in_waffle(x, y - 1, cx, cy, rx, ry, theta)
                edge_dn = not in_waffle(x, y + 1, cx, cy, rx, ry, theta)
                edge_lt = not in_waffle(x - 1, y, cx, cy, rx, ry, theta)
                edge_rt = not in_waffle(x + 1, y, cx, cy, rx, ry, theta)

                if (edge_up or edge_lt or edge_rt) and not edge_dn:
                    col = orng[1] if (x <= cx and y <= cy) else orng[0]
                elif edge_dn:
                    # Warm golden-amber front bevel catching top-left light
                    col = orng[5] if x < cx else orng[4]
                    if edge_rt:
                        col = orng[0]
                else:
                    # Baked waffle grid pockets & golden snowflake ribs
                    pocket = ((x + y) % 2 == 0) and (t < 0.72)
                    if pocket:
                        col = orng[2] if x <= cx + 2 else orng[1]
                    else:
                        col = yel[4] if x < cx - 1 else orng[4]

                    # Generous powdered sugar dusting on the top waffle
                    if is_top:
                        sugar_reach = 0.46 + 0.34 * t
                        ratio = r / max(0.01, r_bound)
                        if ratio <= sugar_reach * 0.62:
                            col = wh[6] if (x + y) % 3 != 0 else wh[5]
                        elif ratio <= sugar_reach * 0.85:
                            col = wh[5] if not pocket else wh[3]
                        elif ratio <= sugar_reach:
                            col = crm[5] if pocket else wh[4]
                put(img, x, y, col)

    # Bottom waffle (#1): shifted slightly right & rotated +15 deg
    render_waffle(16.6, 7.8, 10.0, 3.0, 0.26, is_top=False)
    # Middle waffle (#2): shifted slightly left & rotated -16 deg (askew!)
    render_waffle(14.6, 5.8, 9.8, 3.0, -0.28, is_top=False)
    # Top waffle (#3): powdered sugar top + 6 clear snowflake star tips
    render_waffle(15.8, 3.8, 9.8, 3.05, 0.05, is_top=True)

    # Accent amber syrup/layer gleams at the front & stray powdered sugar crumbs on board
    put(img, 14, 7, orng[5])
    put(img, 12, 9, orng[5])
    put(img, 17, 11, orng[4])
    put(img, 5, 10, wh[5])
    put(img, 26, 11, wh[3])
    put(img, 8, 12, crm[5])

    return img


def draw_boot_armchair():
    """32x32 (saved as fa-snowbound-wheelbarrow-seat): A giant ochre felt boot
    forms an armchair, with its high cuff cut away in front to reveal a red
    cushion above the broad upturned toe."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    yel = PAL["yellow"]      # ochre ramp: #4a3020 .. #f8eca0
    fw = PAL["floorwood"]    # warm deep ochre/amber accents
    rt = PAL["rooftile"]     # warm ochre felt fleck
    red = PAL["red"]         # cushion ramp
    wd = PAL["wood"]         # dark sole & heel ramp
    crm = PAL["cream"]       # sole welt stitching
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow (stays flat on ground so upturned toe curls visibly above it)
    fill_ellipse(img, 10.0, 25.5, 5.2, 2.0, pav[0])
    fill_ellipse(img, 18.5, 28.5, 7.0, 2.0, pav[0])
    fill_ellipse(img, 10.2, 25.5, 3.8, 1.3, asp[0])
    fill_ellipse(img, 18.5, 28.5, 5.2, 1.3, asp[0])

    # Geometry helpers for the 3/4 front-right giant boot armchair
    def in_foot_vamp(x, y):
        # Smooth union of ankle base, broad forefoot, and upturned curled toe dome
        blobs = (
            (12.2, 20.6, 6.8, 4.0),   # heel/ankle base
            (17.2, 21.6, 5.8, 4.3),   # instep/midfoot
            (21.2, 22.0, 5.5, 4.4),   # broad ball of boot
            (24.6, 19.6, 4.7, 4.2),   # broad upturned toe bulb
            (27.0, 17.7, 2.6, 2.7),   # upturned toe tip curl
        )
        for cx, cy, rx, ry in blobs:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                return True
        return False

    def in_shaft_full(x, y):
        if y < 2 or y > 22:
            return False
        # Top oval at y=5.5 (cx=13.2, rx=7.8, ry=3.3), tapering slightly to ankle
        if y <= 6:
            dx = (x - 13.2) / 7.8
            dy = (y - 5.6) / 3.3
            return dx * dx + dy * dy <= 1.0
        t = (y - 6.0) / 16.0
        cx = 13.2 - 0.5 * t
        rx = 7.8 - 0.7 * math.sin(t * math.pi * 0.7)
        return abs(x - cx) <= rx

    def in_front_cutaway(x, y):
        # U-shaped armchair cutaway removing the front-right wall of the high cuff
        # Leaves back wall (y<=7), far-right armrest edge, and near-left armrest wing
        dx = (x - 16.4) / 5.7
        dy = (y - 10.5) / 6.6
        if y >= 6 and dx * dx + dy * dy <= 1.0:
            return True
        if 8 <= y <= 16 and 13 <= x <= 21:
            # Open front seat mouth facing 3/4 bottom-right
            if (x - 12.0) + (y - 7.0) * 0.65 >= 3.2 and x <= 21:
                return True
        return False

    # 2. Thick dark boot heel & upturned stitched sole (drawn beneath boot body)
    sole_pts = set()
    for y in range(18, 30):
        for x in range(5, 30):
            # Heel block under x=5..13
            if x <= 13 and (in_foot_vamp(x, y - 1) or in_foot_vamp(x, y - 2)):
                sole_pts.add((x, y))
            # Forefoot & upturned toe sole under x=14..29
            elif x >= 14 and (in_foot_vamp(x, y - 1) or in_foot_vamp(x, y - 2)):
                sole_pts.add((x, y))
            # Extra upturned toe sole wrap on right tip
            elif x >= 26 and in_foot_vamp(x - 1, y - 1):
                sole_pts.add((x, y))

    for x, y in sole_pts:
        is_border = any(
            (nx, ny) not in sole_pts and not in_foot_vamp(nx, ny)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put(img, x, y, wd[0])
        else:
            put(img, x, y, wd[3] if x < 11 else (wd[2] if x < 21 else wd[1]))

    # 3. Boot back shaft + interior felt lining + broad upturned toe body
    boot_back = set()
    for y in range(2, 28):
        for x in range(4, 30):
            if in_foot_vamp(x, y):
                boot_back.add((x, y))
            elif in_shaft_full(x, y) and not in_front_cutaway(x, y):
                boot_back.add((x, y))
            # Keep the far interior back wall of the hollow cuff visible behind the seat!
            elif 4 <= y <= 14 and 8 <= x <= 19:
                dx = (x - 13.4) / 6.5
                dy = (y - 5.8) / 2.6
                if y <= 13 and abs(x - 13.5) <= 6.2 and (y >= 6 or dx * dx + dy * dy <= 1.0):
                    boot_back.add((x, y))

    # Draw ochre felt boot base + shading + outline
    for y in range(2, 28):
        for x in range(4, 30):
            if (x, y) not in boot_back:
                continue
            is_edge = any(
                (nx, ny) not in boot_back
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            # Check if inside the concave upper cuff opening
            in_hollow = False
            if 4 <= y <= 13 and 8 <= x <= 19:
                dx_top = (x - 13.5) / 5.7
                dy_top = (y - 5.8) / 2.1
                if dx_top * dx_top + dy_top * dy_top <= 1.0:
                    in_hollow = True
                elif 6 <= y <= 12 and 10 <= x <= 18 and x >= 9 + (y - 6) * 0.45:
                    in_hollow = True

            if is_edge:
                # Top-left rim gets dark ochre outline outside, bright rim inside
                put(img, x, y, yel[0])
            elif in_hollow:
                # Concave felt interior backrest shaded warm-dark for clear 3/4 depth
                if x <= 12 or y <= 6:
                    col = yel[1]
                elif x <= 16:
                    col = fw[3]
                else:
                    col = yel[2]
                put(img, x, y, col)
            else:
                # Outer ochre felt shading: top-left lit, right/bottom darker
                # Upturned toe dome highlight (x=20..27, y=15..20)
                d_toe = math.hypot((x - 24.0) / 3.8, (y - 17.5) / 2.5)
                if y <= 5 and x <= 17:
                    col = yel[5] if x <= 13 else yel[4]
                elif d_toe <= 0.72:
                    col = yel[5] if (x <= 24 and y <= 17) else yel[4]
                elif d_toe <= 1.25 and y <= 20:
                    col = yel[3]
                elif x <= 8 and y <= 20:
                    col = yel[4]
                elif x <= 12 and y <= 21:
                    col = yel[3] if (x + y) % 4 != 0 else rt[5]
                elif y >= 24 or (x >= 25 and y >= 21):
                    col = yel[1]
                elif y >= 22 or x >= 20:
                    col = yel[2]
                else:
                    col = yel[3] if (x * 3 + y) % 5 != 0 else rt[5]
                put(img, x, y, col)

    # Crisp felt cuff top oval rim highlight (y=3..7) & far-right cutaway wing bevel
    for x in range(7, 20):
        for y in range(3, 8):
            dx = (x - 13.3) / 6.7
            dy = (y - 5.5) / 2.55
            if 0.72 <= dx * dx + dy * dy <= 1.18 and y <= 6:
                put(img, x, y, yel[5] if x <= 14 else yel[4])
    # Far-right cutaway cuff armrest edge (x=19..21, y=6..13)
    for y in range(6, 14):
        put(img, 19, y, yel[2])
        put(img, 20, y, yel[4] if y < 10 else yel[3])
        put(img, 21, y, yel[0])

    # Welt stitches along the sole seam
    for x in range(6, 29, 2):
        for y in range(19, 28):
            if (x, y) in boot_back and (x, y + 1) in sole_pts:
                put(img, x, y, crm[3] if x < 23 else yel[2])
                break

    # 4. Plump Red Cushion nestled inside the cutaway cuff above the upturned toe
    def in_cushion_top(x, y):
        # 3/4 rounded seat pad tilted slightly with the chair axis
        u = (x - 15.8) * 0.94 + (y - 13.8) * 0.34
        v = -(x - 15.8) * 0.25 + (y - 13.8) * 0.97
        dx = u / 5.5
        dy = v / 2.85
        return dx * dx + dy * dy + 0.12 * (dx * dx * dy * dy) <= 1.0

    # Cushion front bolster (extruded +1..3 px)
    cush_all = set()
    for y in range(10, 20):
        for x in range(10, 23):
            if (
                in_cushion_top(x, y)
                or in_cushion_top(x, y - 1)
                or in_cushion_top(x, y - 2)
            ):
                cush_all.add((x, y))

    for x, y in sorted(cush_all, key=lambda p: (p[1], p[0])):
        is_border = any(
            (nx, ny) not in cush_all
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put(img, x, y, red[0])
        elif in_cushion_top(x, y):
            # Plump 3/4 cushion top plane with top-left light
            if not in_cushion_top(x, y + 1):
                # Plush front bolster piping ridge
                col = red[4] if x <= 17 else red[3]
            elif x <= 15 and y <= 13:
                col = red[5] if (x <= 14 and y <= 12) else red[4]
            elif x <= 18 and y <= 15:
                col = red[3]
            else:
                col = red[2]
            put(img, x, y, col)
        else:
            # Rounded vertical front bolster above the instep
            put(img, x, y, red[2] if in_cushion_top(x, y - 1) else red[1])

    # Tufted central button dimple & radial creases on the red cushion top plane
    put(img, 16, 13, red[0])
    put(img, 15, 13, red[5])
    put(img, 15, 12, red[2])
    put(img, 17, 12, red[2])
    put(img, 17, 14, red[1])
    put(img, 14, 14, red[2])

    # 5. Foreground near-left cutaway cuff wing overlapping the left side of the cushion
    # Sweeps from top-left rim (9,7) down-right to (13,17) to show the cut felt thickness
    for y in range(7, 18):
        t = (y - 7.0) / 10.0
        x_cut = int(round(9.2 + 3.6 * (t ** 0.85)))
        # Fill ochre outer cheek left of the cut edge
        for x in range(6, x_cut - 1):
            if (x, y) in boot_back:
                if x == 6:
                    put(img, x, y, yel[0])
                elif x <= 8:
                    put(img, x, y, yel[4])
                else:
                    put(img, x, y, yel[3])
        # 2px thick cut-felt bevel + dark seam overlap against the red cushion
        put(img, x_cut - 1, y, yel[5] if y <= 12 else yel[4])
        put(img, x_cut, y, yel[4] if y <= 11 else yel[3])
        put(img, x_cut + 1, y, yel[0])
        # Blanket-stitch felt detail along cutaway edge
        if y % 2 == 1 and y <= 16:
            put(img, x_cut - 2, y, yel[2])

    # Curved felt heel-counter seam & subtle wool-felt texture specks
    for i, (sx, sy) in enumerate([(7, 19), (8, 19), (9, 20), (10, 21), (11, 22), (11, 23)]):
        put(img, sx, sy, yel[2] if i % 2 == 0 else yel[1])
    for _ in range(7):
        fx = rng.randint(8, 24)
        fy = rng.randint(17, 23)
        if img.getpixel((fx, fy)) == yel[3]:
            put(img, fx, fy, yel[2] if fx > 17 else rt[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-cabbage-cart", (48, 32), draw_cabbage_cart()),
        ("fa-snowflake-waffle-stack", (32, 16), draw_waffle_stack()),
        ("fa-snowbound-wheelbarrow-seat", (32, 32), draw_boot_armchair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()