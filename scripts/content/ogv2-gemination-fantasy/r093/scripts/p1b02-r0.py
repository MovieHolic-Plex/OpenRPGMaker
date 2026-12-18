import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


HEX_TO_RGBA = {}
ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _rgb = hex_to_rgb(_hex)
        ALLOWED_RGB.add(_rgb)
        HEX_TO_RGBA[_hex] = (_rgb[0], _rgb[1], _rgb[2], 255)


def put_px(img, x, y, hex_color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), HEX_TO_RGBA[hex_color])


def hline(img, x0, x1, y, hex_color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, hex_color)


def rect_fill(img, x0, y0, x1, y1, hex_color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, hex_color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_pie_crimper():
    """fa-dwarven-granite-pie-crimper (32x32):
    Two thick hinged granite half-discs form an open clamshell on a low iron foot,
    with a pale dough circle on the lower half and broad crimping teeth around the raised rim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    gran = PALETTE["ibushi"]
    iron = PALETTE["steel"]
    dough = PALETTE["cream"]
    shd = PALETTE["asphalt"]

    # 1. Opaque contact shadow under the low iron foot
    hline(img, 6, 25, 30, shd[1])
    hline(img, 8, 23, 30, shd[0])
    hline(img, 9, 22, 31, shd[1])

    # 2. Low forged-iron foot (wide low ring-stand with splayed side feet)
    # Left iron foot block (x=5..10, y=27..30)
    rect_fill(img, 5, 27, 10, 30, iron[0])
    hline(img, 6, 9, 28, iron[4])
    put_px(img, 6, 27, iron[5])
    hline(img, 6, 9, 29, iron[2])
    put_px(img, 9, 28, iron[3])

    # Right iron foot block (x=21..26, y=27..30)
    rect_fill(img, 21, 27, 26, 30, iron[0])
    hline(img, 22, 25, 28, iron[3])
    put_px(img, 25, 28, iron[2])
    hline(img, 22, 25, 29, iron[1])

    # Low iron crossbar linking the feet (x=10..21, y=28..29)
    hline(img, 10, 21, 28, iron[2])
    hline(img, 11, 15, 28, iron[3])
    hline(img, 10, 21, 29, iron[0])

    # 3. Lower thick granite half-disc (D-shaped horizontal slab in 3/4 view)
    # Compute semicircular front edge per row y=16..24
    cx = 15.5
    top_bounds = {}
    for y in range(16, 25):
        dy = y - 16.0
        ratio = max(0.0, 1.0 - (dy / 8.4) ** 2)
        hw = 12.5 * math.sqrt(ratio)
        xl = int(math.floor(cx - hw + 0.2))
        xr = int(math.ceil(cx + hw - 0.2))
        top_bounds[y] = (xl, xr)

    col_front_y = {}
    for y, (xl, xr) in top_bounds.items():
        for x in range(xl, xr + 1):
            if x not in col_front_y or y > col_front_y[x]:
                col_front_y[x] = y

    # Draw thick vertical front granite face (4px thick slab wall below top plane)
    slab_thick = 4
    min_x = min(col_front_y.keys())
    max_x = max(col_front_y.keys())
    for x in range(min_x, max_x + 1):
        yf = col_front_y[x]
        for k in range(1, slab_thick + 1):
            yy = yf + k
            if x == min_x or x == max_x or k == slab_thick:
                put_px(img, x, yy, gran[0])
            else:
                if x < 10:
                    c = gran[5] if k == 1 else gran[4]
                elif x <= 20:
                    c = gran[4] if k == 1 else gran[3]
                else:
                    c = gran[2] if k < 3 else gran[1]
                # Vertical crimping tooth notches along upper lip of front wall
                if k <= 2 and ((x - 4) % 3 == 2):
                    c = gran[2] if x <= 18 else gran[1]
                put_px(img, x, yy, c)

    # Draw horizontal top surface of lower granite half-disc (y=16..24)
    for y in range(16, 25):
        xl, xr = top_bounds[y]
        for x in range(xl, xr + 1):
            is_border = (x == xl or x == xr or y == col_front_y[x] or y == 16)
            if is_border:
                put_px(img, x, y, gran[0])
            else:
                # Radial distance to curved rim for lower crimping teeth
                dx_n = (x - cx) / 11.5
                dy_n = (y - 16.0) / 7.5
                rn = math.sqrt(dx_n * dx_n + dy_n * dy_n)
                if rn >= 0.78 and y >= 17:
                    ang = math.atan2(max(0.01, y - 16.0), x - cx)
                    t_idx = int((ang / math.pi) * 17)
                    if t_idx % 2 == 0:
                        c = gran[6] if x < 16 else gran[5]
                    else:
                        c = gran[3] if x < 16 else gran[2]
                else:
                    c = gran[5] if (x + y) < 34 else gran[4]
                put_px(img, x, y, c)

    # Subtle granite speckles on lower bed
    for sx, sy, sc in [(7, 18, gran[6]), (8, 20, gran[3]), (23, 18, gran[3]), (22, 20, gran[5])]:
        put_px(img, sx, sy, sc)

    # 4. Pale dough circle resting on the lower granite half-disc (x=9..22, y=17..23)
    dcx, dcy = 15.5, 20.0
    drx, dry = 6.2, 3.1
    for y in range(17, 24):
        for x in range(9, 23):
            nx = (x - dcx) / drx
            ny = (y - dcy) / dry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.74:
                    # Outline dough with darkest shades of cream ramp
                    c = dough[1] if (nx + ny < 0.0) else dough[0]
                else:
                    light = -0.65 * nx - 0.75 * ny
                    if light > 0.38:
                        c = dough[6]
                    elif light > 0.05:
                        c = dough[5]
                    elif light > -0.28:
                        c = dough[4]
                    else:
                        c = dough[3]
                put_px(img, x, y, c)
    # Small flour highlight & dimple detail on dough
    put_px(img, 13, 19, dough[6])
    put_px(img, 17, 20, dough[3])

    # 5. Upper thick hinged granite half-disc (open clamshell lid, y=1..16)
    # Back/top outer arch shows 3D granite slab thickness above front toothed face
    ucx = 15.5
    for y in range(1, 16):
        for x in range(3, 29):
            # Outer back-top thickness arch centered at (15.5, 15.5), rx=12.5, ry=14.4
            obx = (x - ucx) / 12.5
            oby = (y - 15.5) / 14.4
            d_outer = obx * obx + oby * oby

            # Front pressing face arch centered at (15.7, 16.0), rx=11.4, ry=12.0
            fbx = (x - 15.7) / 11.4
            fby = (y - 16.0) / 12.0
            d_front = fbx * fbx + fby * fby

            if d_outer <= 1.0:
                if d_outer >= 0.87:
                    put_px(img, x, y, gran[0])
                elif d_front > 1.0:
                    # Visible top/side thickness bevel of the upper granite half-disc
                    if x < 13 and y < 8:
                        c = gran[7]
                    elif x < 19:
                        c = gran[6]
                    elif x < 24:
                        c = gran[5]
                    else:
                        c = gran[3]
                    put_px(img, x, y, c)
                elif d_front >= 0.88:
                    # Ridge edge separating top bevel from raised toothed front rim
                    put_px(img, x, y, gran[6] if x < 18 else gran[4])
                else:
                    r_front = math.sqrt(d_front)
                    if r_front >= 0.56:
                        # Broad radial crimping teeth around the raised rim (9 broad teeth)
                        ang = math.atan2(max(0.01, 16.0 - y), 15.7 - x)
                        tooth_slot = int((ang / math.pi) * 17)
                        if tooth_slot % 2 == 0:
                            # Broad raised granite crimping tooth
                            if x < 12:
                                c = gran[7] if r_front > 0.72 else gran[6]
                            elif x < 20:
                                c = gran[6] if r_front > 0.72 else gran[5]
                            else:
                                c = gran[5] if r_front > 0.72 else gran[4]
                        else:
                            # Deep carved crimping channel between teeth
                            c = gran[2] if x < 20 else gran[1]
                        put_px(img, x, y, c)
                    elif r_front >= 0.49:
                        # Inner recessed step ring
                        put_px(img, x, y, gran[2] if x < 17 else gran[4])
                    else:
                        # Recessed concave pressing basin of upper half-disc
                        if (x - 15) + (y - 11) < -2:
                            c = gran[3]
                        elif (x - 15) + (y - 11) > 3:
                            c = gran[5]
                        else:
                            c = gran[4]
                        put_px(img, x, y, c)

    # Clean straight bottom hinge seam of upper half-disc at y=16
    hline(img, 3, 28, 16, gran[0])
    # Granite speckles inside upper pressing face
    for sx, sy, sc in [(12, 11, gran[2]), (15, 9, gran[5]), (18, 12, gran[6]), (14, 13, gran[3])]:
        put_px(img, sx, sy, sc)

    # 6. Two sturdy forged-iron hinges joining upper & lower half-discs (x=6..9 & x=22..25)
    for hx in (6, 22):
        rect_fill(img, hx, 14, hx + 3, 17, iron[0])
        # Upper leaf, barrel, lower leaf
        hline(img, hx + 1, hx + 2, 14, iron[3])
        hline(img, hx + 1, hx + 2, 15, iron[5] if hx == 6 else iron[4])
        hline(img, hx + 1, hx + 2, 16, iron[2])
        hline(img, hx + 1, hx + 2, 17, iron[4] if hx == 6 else iron[3])
        put_px(img, hx + 1, 15, iron[6])

    return img


def draw_accordion():
    """fa-dwarven-cask-stave-accordion (32x16):
    A squat concertina rests half open on two hexagonal oak ends,
    with three deep copper-red bellows folds and a broad leather hand loop facing forward.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    oak = PALETTE["floorwood"]
    bel = PALETTE["maple"]
    lth = PALETTE["darkwood"]
    iron = PALETTE["steel"]
    shd = PALETTE["asphalt"]

    # 1. Opaque contact shadow beneath both hexagonal oak ends and front strap
    hline(img, 3, 28, 14, shd[1])
    hline(img, 4, 9, 14, shd[0])
    hline(img, 22, 27, 14, shd[0])
    hline(img, 11, 20, 15, shd[1])
    hline(img, 4, 8, 15, shd[1])
    hline(img, 23, 27, 15, shd[1])

    # 2. Three deep copper-red bellows folds in the middle (x=9..22, y=1..12)
    # Ridges: Fold 1 = x=10..12, Fold 2 = x=14..17, Fold 3 = x=19..21
    # Deep valleys: x=9, x=13, x=18, x=22
    ridges = [(10, 12), (14, 17), (19, 21)]
    valleys = [9, 13, 18, 22]

    # Valleys first (y=2..11)
    for vx in valleys:
        put_px(img, vx, 2, bel[0])
        put_px(img, vx, 3, bel[2])
        put_px(img, vx, 4, bel[1])
        for y in range(5, 11):
            put_px(img, vx, y, bel[0] if y >= 8 else bel[1])
        put_px(img, vx, 11, bel[0])

    # Three bold copper-red ridges (top plane y=1..5, front pleated face y=6..12)
    for rx0, rx1 in ridges:
        for x in range(rx0, rx1 + 1):
            is_left = (x == rx0)
            is_right = (x == rx1)
            # Top outline at y=1
            put_px(img, x, 1, bel[0])
            # Clearly visible 3/4 top plane of each bellows fold (y=2..5)
            for y in range(2, 5):
                if is_left:
                    c = bel[5]
                elif is_right:
                    c = bel[3]
                else:
                    c = bel[4]
                put_px(img, x, y, c)
            # Front-top pleat crest at y=5
            put_px(img, x, 5, bel[5] if not is_right else bel[4])
            # Shaded vertical front pleat (y=6..11)
            for y in range(6, 12):
                if is_left:
                    c = bel[4] if y < 10 else bel[3]
                elif is_right:
                    c = bel[2] if y < 10 else bel[1]
                else:
                    c = bel[3] if y < 10 else bel[2]
                put_px(img, x, y, c)
            # Bottom pleat outline at y=12
            put_px(img, x, 12, bel[0])

    # 3. Two hexagonal oak cask-stave ends (Left: x=1..9, Right: x=22..30, y=1..13)
    # Row widths form a crisp 6-sided hexagon with a 3px lit top plane (y=2..4)
    hex_spans = {
        1: (3, 7),
        2: (3, 7),
        3: (2, 8),
        4: (2, 8),
        5: (1, 9),
        6: (1, 9),
        7: (1, 9),
        8: (1, 9),
        9: (1, 9),
        10: (1, 9),
        11: (2, 8),
        12: (2, 8),
        13: (3, 7),
    }

    for side_offset, is_right_end in [(0, False), (21, True)]:
        for y, (lx0, lx1) in hex_spans.items():
            x0 = lx0 + side_offset
            x1 = lx1 + side_offset
            for x in range(x0, x1 + 1):
                if y == 1 or y == 13 or x == x0 or x == x1:
                    put_px(img, x, y, oak[0])
                elif y in (2, 3):
                    # Top plane of hexagonal oak end
                    if not is_right_end:
                        c = oak[5] if x < x1 - 1 else oak[4]
                    else:
                        c = oak[5] if x < x0 + 3 else oak[4]
                    put_px(img, x, y, c)
                elif y == 4:
                    # Chamfer ridge between top plane and front hexagonal stave face
                    put_px(img, x, y, oak[5] if x < (x0 + x1) // 2 + 1 else oak[3])
                else:
                    # Hexagonal front cask-stave planks (seams at y=7 and y=10)
                    if y in (7, 10):
                        c = oak[2] if not is_right_end else oak[1]
                    else:
                        if not is_right_end:
                            c = oak[4] if (x - x0) <= 4 and y < 10 else oak[3]
                        else:
                            if (x - x0) <= 2 and y < 9:
                                c = oak[4]
                            elif (x - x0) <= 5 and y < 11:
                                c = oak[3]
                            else:
                                c = oak[2]
                    put_px(img, x, y, c)

        # Forged steel cask-band corner brackets on outer hexagon vertices
        if not is_right_end:
            put_px(img, 1, 5, iron[0])
            put_px(img, 2, 5, iron[5])
            put_px(img, 1, 10, iron[0])
            put_px(img, 2, 10, iron[3])
            # Melody studs on left oak face
            put_px(img, 4, 6, iron[5])
            put_px(img, 4, 9, iron[4])
        else:
            put_px(img, 30, 5, iron[0])
            put_px(img, 29, 5, iron[4])
            put_px(img, 30, 10, iron[0])
            put_px(img, 29, 10, iron[2])
            # Melody studs on right oak face
            put_px(img, 26, 6, iron[6])
            put_px(img, 27, 8, iron[5])
            put_px(img, 26, 9, iron[4])

    # 4. Broad leather hand loop facing forward (x=7..24, y=9..14)
    # Riveted onto lower-front facets of both oak ends, bowing forward in 3/4 view
    # with a clear dark gap (y=9..10) showing the 3 copper-red bellows folds behind it
    for x in range(10, 22):
        # Deep shadow cast on lower bellows right behind the forward-projecting loop
        if x not in valleys:
            put_px(img, x, 10, bel[1])

    # Left & right strap anchor tabs on the oak ends (x=7..9 and x=22..24, y=9..12)
    for ax0, ax1, is_r in [(7, 9, False), (22, 24, True)]:
        rect_fill(img, ax0, 9, ax1, 12, lth[0])
        put_px(img, ax0 + 1, 10, iron[6] if not is_r else iron[5])  # Steel rivet
        put_px(img, ax0 + 1, 11, lth[4] if not is_r else lth[3])
        if not is_r:
            put_px(img, 9, 11, lth[5])
            put_px(img, 9, 12, lth[3])
            put_px(img, 9, 13, lth[0])
        else:
            put_px(img, 22, 11, lth[4])
            put_px(img, 22, 12, lth[2])
            put_px(img, 22, 13, lth[0])

    # Broad arched front span of the leather hand loop (x=10..21, y=11..14)
    hline(img, 10, 21, 11, lth[0])  # Inner/back top edge of loop
    for x in range(10, 22):
        # Lit top plane of broad forward leather strap (y=12)
        put_px(img, x, 12, lth[5] if x < 17 else lth[4])
        # Thick front leather edge (y=13)
        put_px(img, x, 13, lth[3] if x < 16 else lth[2])
    hline(img, 10, 21, 14, lth[0])  # Outer front bottom outline of loop

    return img


def draw_bread_hod():
    """fa-dwarven-stone-bread-hod (32x32):
    A wedge-shaped copper back basket stands on a flat heel,
    with two triangular rye loaves above its sloping rim and
    a thick leather carrying strap folded down the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PALETTE["orange"]
    rye = PALETTE["soil"]
    flr = PALETTE["cream"]
    lth = PALETTE["darkwood"]
    iron = PALETTE["steel"]
    shd = PALETTE["asphalt"]

    # 1. Opaque contact shadow beneath the flat heel
    hline(img, 7, 24, 29, shd[1])
    hline(img, 7, 24, 30, shd[0])
    hline(img, 9, 22, 31, shd[1])

    # 2. High back copper rim & dark open basket interior (y=7..14, x=5..26)
    hline(img, 6, 25, 7, cop[0])
    hline(img, 5, 26, 8, cop[0])
    hline(img, 6, 15, 8, cop[4])
    hline(img, 16, 25, 8, cop[3])
    rect_fill(img, 6, 9, 25, 13, cop[1])
    hline(img, 7, 24, 9, cop[0])

    # 3. Two crusty triangular rye loaves rising above the sloping rim (y=1..13)
    def draw_rye_triangle(peak_x, peak_y, base_y, half_w, z_bias):
        for y in range(peak_y, base_y + 1):
            t = (y - peak_y) / float(max(1, base_y - peak_y))
            # Slightly convex triangular loaf sides
            hw = half_w * (0.85 * t + 0.15 * math.sqrt(t))
            xl = int(round(peak_x - hw))
            xr = int(round(peak_x + hw))
            for x in range(xl, xr + 1):
                if y == peak_y or x == xl or x == xr:
                    put_px(img, x, y, rye[0])
                elif y == peak_y + 1:
                    put_px(img, x, y, rye[5])
                else:
                    # 3/4 wedge loaf planes: bright left bevel, mid front face, shaded right bevel
                    if x <= peak_x - 2:
                        c = rye[5] if y < peak_y + 6 else rye[4]
                    elif x <= peak_x + 1:
                        c = rye[4] if y < peak_y + 5 else rye[3]
                    else:
                        c = rye[2] if (x < xr - 1 and not z_bias) else rye[1]
                    put_px(img, x, y, c)

    # Left triangular rye loaf (x=5..17, y=1..12)
    draw_rye_triangle(peak_x=11, peak_y=1, base_y=12, half_w=5.6, z_bias=False)
    # Flour-dusted diagonal baker's slashes on left loaf
    for dx, dy in [(9, 5), (10, 4), (11, 4), (9, 8), (10, 7), (11, 7), (12, 6)]:
        put_px(img, dx, dy, flr[4])
    put_px(img, 8, 6, rye[5])
    put_px(img, 13, 9, rye[2])

    # Right triangular rye loaf tucked beside & slightly forward (x=14..26, y=2..13)
    draw_rye_triangle(peak_x=20, peak_y=2, base_y=13, half_w=5.6, z_bias=True)
    # Flour-dusted diagonal baker's slashes on right loaf
    for dx, dy in [(18, 6), (19, 5), (20, 5), (18, 9), (19, 8), (20, 8), (21, 7)]:
        put_px(img, dx, dy, flr[4])
    put_px(img, 17, 7, rye[5])
    put_px(img, 22, 10, rye[1])

    # 4. Wedge-shaped copper back basket body & sloping front/side rim (y=9..27)
    # Sloping side rims descend from y=9 at back corners (x=5, 26) to y=13 at front (x=6, 25)
    for step in range(5):
        ry = 9 + step
        # Left sloping copper rim
        lx = 5 + (1 if step >= 3 else 0)
        put_px(img, lx, ry, cop[0])
        put_px(img, lx + 1, ry, cop[5])
        put_px(img, lx + 2, ry, cop[4])
        # Right sloping copper rim
        rx = 26 - (1 if step >= 3 else 0)
        put_px(img, rx, ry, cop[0])
        put_px(img, rx - 1, ry, cop[2])
        put_px(img, rx - 2, ry, cop[3])

    # Rolled front sloping rim across y=12..14 (lowest in center, overlapping loaf bases)
    for x in range(6, 26):
        rim_y = 13 if (8 <= x <= 23) else 12
        put_px(img, x, rim_y - 1, cop[0])
        if x < 13:
            rc = cop[5]
        elif x < 20:
            rc = cop[4]
        else:
            rc = cop[3]
        put_px(img, x, rim_y, rc)
        put_px(img, x, rim_y + 1, cop[1])

    # Tapered wedge-shaped copper front & side walls (y=14..26: width tapers 20px -> 12px)
    for y in range(14, 27):
        t = (y - 14.0) / 12.0
        xl = int(round(6.0 + 4.0 * t))
        xr = int(round(25.0 - 4.0 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put_px(img, x, y, cop[0])
            elif y == 14 and 8 <= x <= 23:
                put_px(img, x, y, cop[1])
            elif y == 20:
                # Riveted horizontal copper reinforcing band
                if x <= xl + 3:
                    c = cop[5]
                elif x >= xr - 3:
                    c = cop[2]
                else:
                    c = cop[4]
                put_px(img, x, y, c)
            elif y == 21:
                put_px(img, x, y, cop[1] if x >= xr - 3 else cop[2])
            else:
                # 3 faceted wedge planes: bright left bevel, hammered front face, shaded right bevel
                if x <= xl + 2:
                    c = cop[4] if y < 23 else cop[3]
                elif x == xl + 3:
                    c = cop[5] if y < 20 else cop[4]
                elif x >= xr - 2:
                    c = cop[1]
                elif x == xr - 3:
                    c = cop[2]
                else:
                    c = cop[3] if (x + y < 34) else cop[2]
                put_px(img, x, y, c)

    # Hammered copper sheen & rivet accents on the wedge walls
    for rx, ry, rc in [(10, 16, cop[4]), (11, 20, cop[5]), (20, 20, cop[3]), (19, 17, cop[2])]:
        put_px(img, rx, ry, rc)

    # 5. Sturdy flat heel at the base of the copper wedge (x=8..23, y=26..29)
    rect_fill(img, 8, 27, 23, 29, iron[0])
    # Flared flat heel top shelf sticking out cleanly at y=26..27
    hline(img, 8, 10, 26, iron[0])
    hline(img, 21, 23, 26, iron[0])
    hline(img, 9, 13, 27, iron[5])
    hline(img, 14, 19, 27, iron[4])
    hline(img, 20, 22, 27, iron[3])
    # Flat heel vertical front plate at y=28
    hline(img, 9, 13, 28, iron[3])
    hline(img, 14, 19, 28, iron[2])
    hline(img, 20, 22, 28, iron[1])
    # Heel rivets anchoring the copper wedge
    put_px(img, 11, 27, iron[6])
    put_px(img, 20, 27, iron[5])

    # 6. Thick leather carrying strap folded over the front rim & down the front (x=13..20, y=11..28)
    # Strap emerges from inside basket behind rim (y=11..12) and folds over rim (y=12..14)
    rect_fill(img, 13, 11, 17, 25, lth[0])
    # Lit top fold bend over the sloping copper rim
    hline(img, 14, 16, 11, lth[3])
    hline(img, 14, 16, 12, lth[5])
    hline(img, 14, 16, 13, lth[5])
    put_px(img, 16, 13, lth[4])

    # Vertical front strap body descending the copper face (y=14..25)
    for y in range(14, 26):
        put_px(img, 14, y, lth[4])
        put_px(img, 15, y, lth[3])
        put_px(img, 16, y, lth[2])
        # Subtle contact shadow cast by strap onto copper face & heel to the right
        if 15 <= y <= 25:
            put_px(img, 18, y, cop[1])

    # Punched leather buckle holes
    put_px(img, 15, 22, lth[0])
    put_px(img, 15, 24, lth[0])

    # Forged steel buckle on the front strap (x=12..18, y=18..20)
    rect_fill(img, 12, 18, 18, 20, iron[0])
    hline(img, 13, 17, 18, iron[5])
    put_px(img, 13, 19, iron[6])
    put_px(img, 14, 19, lth[3])
    put_px(img, 15, 19, iron[6])  # Buckle prong
    put_px(img, 16, 19, lth[2])
    put_px(img, 17, 19, iron[3])
    hline(img, 13, 17, 20, iron[3])

    # Folded bottom tail of the thick leather strap resting forward on the flat heel (x=13..20, y=25..28)
    rect_fill(img, 13, 25, 20, 28, lth[0])
    # Rounded 180-degree fold crease on left (x=14..16) + folded strap tip pointing right (x=17..19)
    hline(img, 14, 16, 25, lth[4])
    put_px(img, 14, 26, lth[5])
    hline(img, 15, 19, 26, lth[4])
    put_px(img, 19, 26, lth[3])
    hline(img, 14, 18, 27, lth[3])
    put_px(img, 19, 27, lth[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Reference ImageDraw & pathlib per contract imports
    _ = ImageDraw
    _ = pathlib.Path(out_dir)

    sprites = [
        ("fa-dwarven-granite-pie-crimper", (32, 32), draw_pie_crimper()),
        ("fa-dwarven-cask-stave-accordion", (32, 16), draw_accordion()),
        ("fa-dwarven-stone-bread-hod", (32, 32), draw_bread_hod()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()