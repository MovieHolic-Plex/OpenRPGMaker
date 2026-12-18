import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse_exact(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x},{y})")


def draw_desert_dye_vat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    clay = PAL["orange"]     # 0..5 ochre clay
    indigo = PAL["navy"]     # 0..5 dark indigo bath
    blue = PAL["blue"]       # 0..5 stain & dyed cloth
    cloth = PAL["cream"]     # 0..6 natural woven cloth
    shadow = PAL["ink"]      # 0..2 contact shadow

    # 1. Soft opaque contact shadow at bottom
    fill_ellipse_exact(img, 16.0, 27.2, 12.2, 3.6, shadow[1])
    fill_ellipse_exact(img, 15.8, 26.8, 10.8, 2.8, shadow[0])

    # 2. Vat body shape (wide rounded ochre clay pot)
    # Build pixel mask & cylindrical shading for front face (y from 9 to 28)
    vat_mask = set()
    for y in range(8, 29):
        if y <= 13:
            rx = 13.3
        else:
            t = (y - 13) / 15.0
            rx = 13.3 * math.sqrt(max(0.0, 1.0 - 0.42 * (t ** 1.85)))
            if y >= 25:
                # Round bottom curve
                dy = (y - 23.0) / 5.4
                rx = min(rx, 11.6 * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(32):
            if abs(x - 15.5) <= rx:
                vat_mask.add((x, y))

    # Include top rim ellipse into vat mask
    for y in range(2, 16):
        for x in range(1, 31):
            dx = (x - 15.5) / 13.6
            dy = (y - 8.5) / 5.8
            if dx * dx + dy * dy <= 1.0:
                vat_mask.add((x, y))

    # Base fill of vat body with top-left light cylindrical & vertical falloff
    for (x, y) in vat_mask:
        # Check if outer outline of vat
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in vat_mask:
                is_border = True
                break
        if is_border:
            put(img, x, y, clay[0])
        else:
            nx_norm = (x - 15.5) / 13.0  # -1 left to +1 right
            ny_norm = (y - 13.0) / 15.0  # 0 top to 1 bottom
            light = -0.65 * nx_norm - 0.45 * max(0.0, ny_norm) + 0.15
            if light > 0.48:
                c = clay[4]
            elif light > 0.16:
                c = clay[3]
            elif light > -0.22:
                c = clay[2]
            else:
                c = clay[1]

            # Clay horizontal wheel-thrown decorative ridge around y=17..18
            local_curve = int(round(2.4 * math.sqrt(max(0.0, 1.0 - nx_norm * nx_norm))))
            band_y = 16 + local_curve
            if y == band_y:
                c = clay[4] if nx_norm < 0.25 else clay[3]
            elif y == band_y + 1:
                c = clay[1] if nx_norm > -0.4 else clay[2]

            # Subtle mottled clay texture
            if (x * 7 + y * 13) % 19 == 0 and c == clay[3]:
                c = clay[4]
            elif (x * 11 + y * 5) % 23 == 0 and c == clay[2]:
                c = clay[1]
            put(img, x, y, c)

    # 3. Top plane rim of the clay vat (3/4 top-down ellipse)
    for y in range(2, 16):
        for x in range(1, 31):
            dx_o = (x - 15.5) / 13.6
            dy_o = (y - 8.5) / 5.8
            d_outer = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - 15.5) / 10.6
            dy_i = (y - 8.6) / 4.1
            d_inner = dx_i * dx_i + dy_i * dy_i

            if d_outer <= 1.0 and d_inner > 1.0:
                # Check outer edge
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 13.6
                    ndy = (y + oy - 8.5) / 5.8
                    if ndx * ndx + ndy * ndy > 1.0 and (x + ox, y + oy) not in vat_mask:
                        is_edge = True
                if is_edge:
                    put(img, x, y, clay[0])
                elif d_inner <= 1.24:
                    # Inner lip bevel
                    put(img, x, y, clay[1] if y < 9 else clay[3])
                else:
                    # Flat broad top lip of ochre clay rim
                    angle_l = -(x - 15.5) * 0.06 - (y - 8.5) * 0.09
                    if angle_l > 0.25:
                        put(img, x, y, clay[5])
                    elif angle_l > -0.15:
                        put(img, x, y, clay[4])
                    else:
                        put(img, x, y, clay[3])

    # Under-lip shadow line along front exterior rim to separate top plane from front face
    for x in range(3, 29):
        dx = (x - 15.5) / 13.2
        if abs(dx) <= 1.0:
            rim_bot_y = int(round(8.5 + 5.6 * math.sqrt(1.0 - dx * dx)))
            if (x, rim_bot_y + 1) in vat_mask:
                put(img, x, rim_bot_y, clay[0])
                if rim_bot_y + 1 < 27:
                    put(img, x, rim_bot_y + 1, clay[1] if x > 17 else clay[2])

    # 4. Dark indigo dye bath inside the rim
    bath_mask = set()
    for y in range(4, 14):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.6
            dy = (y - 8.6) / 4.1
            if dx * dx + dy * dy <= 1.0:
                bath_mask.add((x, y))

    for (x, y) in bath_mask:
        # Far inner wall of vat visible at top of opening (y=5..6)
        dx = (x - 15.5) / 10.6
        top_edge_y = 8.6 - 4.1 * math.sqrt(max(0.0, 1.0 - dx * dx))
        if y < top_edge_y + 1.25:
            # Dye-stained inner clay wall
            put(img, x, y, clay[0] if x > 15 else clay[1])
        else:
            # Liquid indigo bath surface
            dist_center = math.hypot((x - 14.5) / 8.0, (y - 9.2) / 3.0)
            if y <= top_edge_y + 2.0:
                c = indigo[0]  # shadow cast by back rim
            elif dist_center < 0.45:
                c = indigo[2]
            elif dist_center < 0.82:
                c = indigo[1]
            else:
                c = indigo[0]
            put(img, x, y, c)

    # Concentric liquid sheen / ripples on indigo dye surface
    ripple_pts_hi = [
        (10, 8), (11, 8), (12, 7), (13, 7), (14, 7),
        (12, 10), (13, 10), (14, 10), (15, 10), (16, 9),
        (19, 8), (20, 8), (21, 9)
    ]
    for rx, ry in ripple_pts_hi:
        if (rx, ry) in bath_mask:
            put(img, rx, ry, indigo[3])
    put(img, 11, 8, indigo[4])
    put(img, 13, 10, indigo[4])

    # 5. Two broad blue dye runs staining the front of the ochre vat
    # Run 1 (left-center, x ~ 10..13, y ~ 14..25) and Run 2 (right-center, x ~ 16..19, y ~ 14..26)
    run1_cols = {
        9:  (14, 21),
        10: (14, 25),
        11: (14, 26),
        12: (14, 24),
    }
    run2_cols = {
        16: (14, 24),
        17: (14, 26),
        18: (14, 25),
        19: (14, 22),
    }

    def paint_stain_run(cols_dict, highlight_x):
        run_set = set()
        for sx, (y0, y1) in cols_dict.items():
            for sy in range(y0, y1 + 1):
                if (sx, sy) in vat_mask:
                    run_set.add((sx, sy))
        for (sx, sy) in run_set:
            y0, y1 = cols_dict[sx]
            # Keep bottom vat outline intact
            is_vat_edge = any((sx + ox, sy + oy) not in vat_mask for ox, oy in ((-1, 0), (1, 0), (0, 1)))
            if is_vat_edge:
                put(img, sx, sy, blue[0])
                continue
            is_run_edge = any((sx + ox, sy + oy) not in run_set for ox, oy in ((-1, 0), (1, 0), (0, 1)))
            if sy == y1:
                put(img, sx, sy, blue[0])
            elif is_run_edge:
                put(img, sx, sy, blue[1] if sx <= highlight_x else blue[0])
            else:
                if sx == highlight_x and sy < y1 - 2:
                    put(img, sx, sy, blue[3] if sy < 19 else blue[2])
                else:
                    put(img, sx, sy, blue[2] if sy < 21 else blue[1])

    paint_stain_run(run1_cols, 10)
    paint_stain_run(run2_cols, 17)

    # 6. Folded length of cloth resting over the near rim (x ~ 9..19, dipping from bath over rim to y ~ 19)
    # Drawn with folds: natural cream upper cloth transitioning to soaked blue/indigo near bath & bottom drip edge
    cloth_mask = set()
    # Tail dipping inside bath (y=9..11, x=11..18)
    for y in range(9, 12):
        for x in range(11, 19):
            if (x == 11 and y == 9) or (x == 18 and y == 9):
                continue
            cloth_mask.add((x, y))
    # Over the near rim top & hanging front fold (y=12..19, x=9..19)
    for y in range(12, 20):
        x_left = 9 if y <= 17 else (10 if y == 18 else 11)
        x_right = 19 if y <= 16 else (18 if y <= 18 else 17)
        for x in range(x_left, x_right + 1):
            # Wavy folded bottom hem supporting the two broad runs
            if y == 19 and x in (13, 14, 15):
                continue
            if y == 18 and x == 14:
                continue
            cloth_mask.add((x, y))

    for (x, y) in cloth_mask:
        is_edge = any((x + ox, y + oy) not in cloth_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Dye-soaked portions: back edge in bath (y <= 10) and wet wicking lower fringes (y >= 16)
        soaked_top = (y <= 10) or (y == 11 and x in (11, 14, 17, 18))
        soaked_bot = (y >= 17) or (y == 16 and x in (10, 11, 16, 17, 18))

        if soaked_top:
            if is_edge:
                put(img, x, y, indigo[0])
            else:
                put(img, x, y, blue[2] if x in (12, 15) else indigo[2])
        elif soaked_bot:
            if is_edge:
                put(img, x, y, blue[0])
            else:
                # Fold pleat highlights on wet blue cloth
                if x in (10, 13, 16):
                    put(img, x, y, blue[4] if y == 16 else blue[3])
                else:
                    put(img, x, y, blue[2])
        else:
            # Cream folded cloth resting over rim crest (y=11..16)
            if is_edge:
                put(img, x, y, cloth[0])
            else:
                # Fold pleats running vertically at x=13 and x=16
                is_crease = (x == 13) or (x == 16)
                if y in (12, 13):
                    # Top-facing rim crest catching strong top-left light
                    if is_crease:
                        put(img, x, y, cloth[3])
                    elif x < 16:
                        put(img, x, y, cloth[6])
                    else:
                        put(img, x, y, cloth[5])
                elif y == 11:
                    put(img, x, y, cloth[3] if is_crease else cloth[4])
                else:
                    # Front-hanging cloth face (y=14..16)
                    if is_crease:
                        put(img, x, y, cloth[2])
                    elif x in (10, 11, 14):
                        put(img, x, y, cloth[5] if y == 14 else cloth[4])
                    else:
                        put(img, x, y, cloth[3])

    # Add subtle dye wicking transition speckles at y=15..16 between cream cloth and blue runs
    for wx, wy, wc in [(10, 15, blue[4]), (11, 15, blue[3]), (17, 15, blue[4]), (12, 16, blue[4]), (15, 16, cloth[3])]:
        if (wx, wy) in cloth_mask:
            put(img, wx, wy, wc)

    return img


def draw_salt_caravan_cones():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    mat_c = PAL["brick"]     # 0..6 rust-colored reed mat
    salt = PAL["white"]      # 0..6 chalk-white pressed salt
    pink = PAL["pink"]       # 0..5 exposed pink Himalayan/desert rock-salt core
    shadow = PAL["ink"]      # 0..2 contact shadow

    # 1. Contact shadow beneath reed mat (y=10..15)
    for y in range(10, 16):
        for x in range(1, 31):
            # Parallelogram/rounded mat shadow shifted slightly bottom-right
            dx = (x - 16.2) / 14.5
            dy = (y - 12.6) / 3.2
            if abs(dx) + abs(dy) * 0.55 <= 1.08 and y >= 11:
                put(img, x, y, shadow[0])

    # 2. Rust-colored woven reed mat in 3/4 top-down perspective (y=8..14, x=1..30)
    mat_mask = set()
    for y in range(8, 15):
        # Slight 3/4 perspective taper (wider in front, slightly narrower at back)
        t = (y - 8) / 6.0
        half_w = 12.2 + 2.0 * t
        for x in range(32):
            if abs(x - 15.5) <= half_w:
                # Round corners slightly
                if (y == 8 and abs(x - 15.5) > half_w - 1.2) or (y == 14 and abs(x - 15.5) > half_w - 0.8):
                    continue
                mat_mask.add((x, y))

    for (x, y) in mat_mask:
        is_edge = any((x + ox, y + oy) not in mat_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Fringe reeds at left and right ends
            if (x <= 3 or x >= 28) and y % 2 == 1:
                put(img, x, y, mat_c[2])
            else:
                put(img, x, y, mat_c[0])
        elif y == 13 and (x, 14) in mat_mask:
            # Thickness edge of front of mat
            put(img, x, y, mat_c[1] if x % 2 == 0 else mat_c[2])
        else:
            # Woven horizontal rust reed texture
            weave = (x // 2 + y) % 2
            if x < 11:
                c = mat_c[5] if weave == 0 else mat_c[4]
            elif x < 22:
                c = mat_c[4] if weave == 0 else mat_c[3]
            else:
                c = mat_c[3] if weave == 0 else mat_c[2]
            # Binding cord lines near left and right edges of reed mat
            if x in (5, 26):
                c = mat_c[1] if y % 2 == 0 else mat_c[5]
            put(img, x, y, c)

    # Helper to draw a blunt-topped 3/4 pressed salt cone
    def draw_salt_cone(cx, top_y, bot_y, top_rx, bot_rx, has_pink_chip=False):
        cone_mask = set()
        # Top blunt ellipse center is at (cx, top_y + 1.2)
        top_cy = top_y + 1.3
        top_ry = 1.35
        bot_cy = bot_y - 1.2
        bot_ry = 1.7

        for y in range(0, 16):
            for x in range(0, 32):
                # Top ellipse check
                d_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
                if d_top <= 1.0:
                    cone_mask.add((x, y))
                    continue
                # Bottom ellipse check
                d_bot = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2
                if d_bot <= 1.0 and y >= bot_cy - 0.5:
                    cone_mask.add((x, y))
                    continue
                # Trapezoidal / conical frustum body between top_cy and bot_cy
                if top_cy <= y <= bot_cy:
                    t = (y - top_cy) / max(1.0, (bot_cy - top_cy))
                    cur_rx = top_rx + t * (bot_rx - top_rx)
                    if abs(x - cx) <= cur_rx:
                        cone_mask.add((x, y))

        # Cast contact shadow onto the reed mat right and below the cone base
        for y in range(int(bot_cy - 1), int(bot_y + 2)):
            for x in range(int(cx - bot_rx - 1), int(cx + bot_rx + 3)):
                if (x, y) in mat_mask and (x, y) not in cone_mask:
                    dx = (x - (cx + 1.0)) / (bot_rx + 1.3)
                    dy = (y - (bot_cy + 0.7)) / (bot_ry + 0.7)
                    if dx * dx + dy * dy <= 1.0:
                        put(img, x, y, mat_c[0] if dx * dx + dy * dy > 0.6 else mat_c[1])

        # Paint the salt cone
        for (x, y) in cone_mask:
            is_edge = any((x + ox, y + oy) not in cone_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            d_top = ((x - cx) / max(0.5, top_rx - 0.35)) ** 2 + ((y - top_cy) / max(0.5, top_ry - 0.25)) ** 2

            if is_edge:
                # Darkest white-ramp shade outline (slightly softer on upper-left rim if strictly inside ramp, rule 2: darkest shade of its own ramp white[0])
                put(img, x, y, salt[0])
            elif d_top <= 1.05:
                # Blunt flat top plane in 3/4 view (brightest chalk-white)
                put(img, x, y, salt[6] if x <= cx + 0.5 else salt[5])
            else:
                # Front conical face shaded left-to-right + pressed salt grain texture
                t = max(0.0, min(1.0, (y - top_cy) / max(1.0, (bot_cy - top_cy))))
                cur_rx = max(1.0, top_rx + t * (bot_rx - top_rx))
                nx = (x - cx) / cur_rx  # -1 left .. +1 right

                # Bright rim highlight separating top plane from front face
                if abs(y - (top_cy + top_ry)) < 0.8 and nx < 0.35:
                    c = salt[6]
                elif nx < -0.35:
                    c = salt[6] if (x + y) % 3 != 0 else salt[5]
                elif nx < 0.15:
                    c = salt[5] if (x * 3 + y) % 4 != 0 else salt[4]
                elif nx < 0.55:
                    c = salt[3] if (x + y * 2) % 3 != 0 else salt[4]
                else:
                    c = salt[2] if y < bot_cy else salt[1]

                # Ambient bounce shadow near very bottom base
                if y >= bot_y - 1 and c in (salt[4], salt[5]):
                    c = salt[3]
                put(img, x, y, c)

        # Optional triangular chip exposing the pink core on the front cone
        if has_pink_chip:
            # Triangular notch cut into the upper-right / front-center of the front cone
            # Triangle vertices roughly around (cx-1, top_cy+2) to (cx+3, top_cy+2) down to (cx+1, bot_cy-1)
            ix = int(round(cx))
            iy = int(round(top_cy))
            # Define crisp triangular facet pixels exposing pink rock salt core
            chip_outline = [
                (ix - 1, iy + 2), (ix, iy + 1), (ix + 1, iy + 1), (ix + 2, iy + 1), (ix + 3, iy + 2),
                (ix - 1, iy + 3), (ix + 3, iy + 3),
                (ix, iy + 4), (ix + 2, iy + 4),
                (ix, iy + 5), (ix + 2, iy + 5),
                (ix + 1, iy + 6),
            ]
            chip_interior = {
                (ix, iy + 2): pink[1],     # Recessed top-left inner shadow of chip cavity
                (ix + 1, iy + 2): pink[2],
                (ix + 2, iy + 2): pink[3],
                (ix, iy + 3): pink[2],
                (ix + 1, iy + 3): pink[4], # Crystalline pink highlight catching top-left light inside facet
                (ix + 2, iy + 3): pink[5],
                (ix + 1, iy + 4): pink[4],
                (ix + 1, iy + 5): pink[3],
            }
            for px_c, py_c in chip_outline:
                if (px_c, py_c) in cone_mask:
                    put(img, px_c, py_c, pink[0])
            for (px_c, py_c), col in chip_interior.items():
                if (px_c, py_c) in cone_mask:
                    put(img, px_c, py_c, col)
            # Crisp chalk-white broken fracture lip right below/left of the triangular chip
            for lx, ly in [(ix - 2, iy + 2), (ix - 2, iy + 3), (ix - 1, iy + 4), (ix, iy + 6)]:
                if (lx, ly) in cone_mask:
                    is_e = any((lx + ox, ly + oy) not in cone_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                    if not is_e:
                        put(img, lx, ly, salt[6])

    # 3. Draw back-left cone, back-right cone, and overlapping front-center cone
    # Back-left cone
    draw_salt_cone(cx=8.5, top_y=1, bot_y=11, top_rx=2.5, bot_rx=4.8, has_pink_chip=False)
    # Back-right cone
    draw_salt_cone(cx=23.0, top_y=1, bot_y=11, top_rx=2.4, bot_rx=4.7, has_pink_chip=False)
    # Front-center cone (steps forward onto y=13, featuring triangular pink salt core chip)
    draw_salt_cone(cx=15.5, top_y=2, bot_y=13, top_rx=2.8, bot_rx=5.3, has_pink_chip=True)

    return img


def draw_dune_carpet_rolls():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    shadow = PAL["ink"]      # 0..2 contact shadow
    leather = PAL["wood"]    # 0..6 dark rich leather sling
    brass = PAL["yellow"]    # 0..5 small brass rivets/buckle on leather sling
    back_rug = PAL["straw"]  # 0..5 back tallest carpet (ochre/gold kilim)
    mid_rug = PAL["navy"]    # 0..5 middle carpet (deep desert indigo)
    front_rug = PAL["red"]   # 0..5 front carpet (rich crimson/madder)
    fringe = PAL["cream"]    # 0..6 carpet edge trim & spiral backing weave
    turq = PAL["teal"]       # 0..5 large turquoise diamond pattern

    # 1. Soft contact shadow under bundle (y=26..30)
    fill_ellipse_exact(img, 16.0, 28.0, 12.0, 3.0, shadow[1])
    fill_ellipse_exact(img, 15.8, 27.7, 10.4, 2.3, shadow[0])

    # Helper to draw an upright rolled carpet cylinder with a clear 3/4 spiral top plane
    def draw_carpet_roll(cx, top_cy, top_rx, top_ry, bot_y, rug_pal, pattern_fn=None):
        roll_mask = set()
        bot_cy = bot_y - top_ry
        for y in range(0, 32):
            for x in range(0, 32):
                d_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
                if d_top <= 1.0:
                    roll_mask.add((x, y))
                    continue
                d_bot = ((x - cx) / top_rx) ** 2 + ((y - bot_cy) / top_ry) ** 2
                if d_bot <= 1.0 and y >= bot_cy:
                    roll_mask.add((x, y))
                    continue
                if top_cy <= y <= bot_cy and abs(x - cx) <= top_rx:
                    roll_mask.add((x, y))

        # Paint cylinder body & outline
        for (x, y) in roll_mask:
            is_edge = any((x + ox, y + oy) not in roll_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            d_top_outer = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2

            if is_edge and d_top_outer > 1.0:
                put(img, x, y, rug_pal[0])
            elif d_top_outer <= 1.0:
                # Top plane: tightly rolled spiral of carpet layers + cream warp backing
                if is_edge:
                    put(img, x, y, rug_pal[0])
                else:
                    dx = (x - cx) / max(1.0, top_rx - 0.8)
                    dy = (y - top_cy) / max(1.0, top_ry - 0.6)
                    r = math.hypot(dx, dy)
                    theta = math.atan2(dy, dx)  # -pi .. pi
                    # Archimedean spiral parameter
                    spiral_val = (r * 2.3 + (theta + math.pi) / (2.0 * math.pi)) % 1.0
                    if r < 0.24:
                        # Dark hollow center core of rolled rug
                        put(img, x, y, rug_pal[0])
                    elif spiral_val < 0.36:
                        # Dark crease between rolled layers
                        put(img, x, y, rug_pal[1] if dx < 0 else rug_pal[0])
                    elif spiral_val < 0.68:
                        # Cream inner warp edge of the rolled carpet spiral
                        put(img, x, y, fringe[5] if (dx - dy) < 0.2 else fringe[4])
                    else:
                        # Colored wool pile visible in the spiral top
                        put(img, x, y, rug_pal[4] if dx < 0.2 else rug_pal[3])
            else:
                # Front cylindrical face below top ellipse
                nx = (x - cx) / top_rx  # -1 left to +1 right
                # Rim collar border just beneath the top plane (woven selvedge trim)
                top_front_lip = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
                dist_from_lip = y - top_front_lip

                if 0.0 <= dist_from_lip < 1.15:
                    # Shadow crease directly under top rim lip
                    c = rug_pal[1] if nx < 0 else rug_pal[0]
                elif 1.15 <= dist_from_lip < 2.25:
                    # Woven cream selvedge band near top of carpet
                    if nx < -0.25:
                        c = fringe[5]
                    elif nx < 0.35:
                        c = fringe[4]
                    else:
                        c = fringe[2]
                else:
                    # Main wool cylinder shading (light from top-left)
                    if nx < -0.45:
                        c = rug_pal[4]
                    elif nx < -0.05:
                        c = rug_pal[4] if (x + y) % 2 == 0 else rug_pal[3]
                    elif nx < 0.42:
                        c = rug_pal[3] if (x + y) % 3 != 0 else rug_pal[2]
                    else:
                        c = rug_pal[2] if nx < 0.72 else rug_pal[1]

                    # Custom pattern callback for carpet body
                    if pattern_fn is not None:
                        pat_c = pattern_fn(x, y, cx, top_rx, nx, dist_from_lip, bot_y)
                        if pat_c is not None:
                            c = pat_c

                # Vertical rolled outer-flap seam on one side for tactile realism
                if int(round(cx - top_rx * 0.55)) == x and dist_from_lip >= 1.15 and pattern_fn is None:
                    c = rug_pal[1]
                put(img, x, y, c)

        return roll_mask

    # Pattern for back tallest straw/gold carpet (geometric desert stripes)
    def back_pattern(x, y, cx, rx, nx, d_lip, bot_y):
        if int(d_lip) in (4, 5, 9, 10):
            return PAL["brick"][4] if nx < 0.1 else PAL["brick"][2]
        return None

    # Pattern for middle indigo carpet (small cream/gold woven border ticks)
    def mid_pattern(x, y, cx, rx, nx, d_lip, bot_y):
        if int(d_lip) == 4 and (x + int(cx)) % 2 == 0:
            return fringe[4] if nx < 0.2 else fringe[2]
        if int(d_lip) in (7, 8):
            return PAL["blue"][3] if nx < 0.1 else PAL["blue"][2]
        return None

    # Pattern for front crimson carpet: ONE LARGE TURQUOISE DIAMOND centered on front face
    def front_diamond_pattern(x, y, cx, rx, nx, d_lip, bot_y):
        # Center of front visible carpet face (above leather sling or peaking boldly above/into it)
        dcx = cx - 0.2
        dcy = 18.0
        # Manhattan diamond metric |dx|/wx + |dy|/wy
        mdx = abs(x - dcx)
        mdy = abs(y - dcy)
        d_metric = mdx / 4.6 + mdy / 4.8

        if d_metric <= 1.05:
            # Shade according to cylindrical normal nx + crisp outline/border
            if d_metric > 0.84:
                # Cream/gold woven outline framing the large turquoise diamond, or dark teal outline
                return fringe[5] if nx < 0.15 else fringe[3]
            elif d_metric > 0.64:
                # Outer turquoise ring of the diamond
                if nx < -0.2:
                    return turq[4]
                elif nx < 0.35:
                    return turq[3]
                else:
                    return turq[2]
            elif d_metric > 0.32:
                # Bright turquoise body of the large diamond
                if nx < -0.1:
                    return turq[5]
                elif nx < 0.35:
                    return turq[4]
                else:
                    return turq[3]
            else:
                # Inner turquoise jewel core of the diamond
                return turq[2] if nx > 0.1 else turq[3]
        return None

    # 2. Draw the three thick upright carpet rolls stepping down toward the front roll:
    # Back-left tallest roll (top_cy = 5.0, rx = 5.6, ry = 2.7)
    mask_back = draw_carpet_roll(cx=10.2, top_cy=4.8, top_rx=5.6, top_ry=2.7, bot_y=26.5, rug_pal=back_rug, pattern_fn=back_pattern)

    # Middle-right medium roll stepping down (top_cy = 7.6, rx = 5.8, ry = 2.8)
    mask_mid = draw_carpet_roll(cx=21.2, top_cy=7.5, top_rx=5.8, top_ry=2.8, bot_y=27.0, rug_pal=mid_rug, pattern_fn=mid_pattern)

    # Cast subtle occlusion shadow from front roll onto back and mid rolls before drawing front roll
    for y in range(9, 27):
        for x in range(8, 25):
            if abs(x - 15.6) <= 7.2 and ((x, y) in mask_back or (x, y) in mask_mid):
                if (x, y) in mask_back:
                    put(img, x, y, back_rug[0] if abs(x - 15.6) <= 6.6 else back_rug[1])
                elif (x, y) in mask_mid:
                    put(img, x, y, mid_rug[0] if abs(x - 15.6) <= 6.6 else mid_rug[1])

    # Front-center roll stepping further down (top_cy = 10.6, rx = 6.3, ry = 3.0) with large turquoise diamond
    mask_front = draw_carpet_roll(cx=15.5, top_cy=10.5, top_rx=6.3, top_ry=3.0, bot_y=28.5, rug_pal=front_rug, pattern_fn=front_diamond_pattern)

    # Bottom cream fringe tassels peeking out at very bottom base of front roll (y=28..29)
    for fx in range(11, 21):
        put(img, fx, 28, fringe[0] if fx in (11, 20) else (fringe[4] if fx % 2 == 0 else fringe[2]))
        if fx in (13, 15, 17):
            put(img, fx, 29, fringe[1])

    # 3. Low leather sling cradling the three upright rolls around the lower base (y=19..28)
    # Wraps around left side of back roll (x=4), sweeps down across front roll (y=23..27, so the large turquoise diamond at y=13..22 stays completely clear and prominent!), and wraps up right side of mid roll (x=27).
    sling_mask = set()
    for x in range(3, 29):
        # U-shaped 3/4 wrap curve around the bundle base
        nx = (x - 15.5) / 12.2
        if abs(nx) <= 1.02:
            curve_y = 20.2 + 3.6 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            # Sling height is ~4.2 px thick (low cradle + strap)
            y_top = int(round(curve_y - 0.6))
            y_bot = int(round(curve_y + 3.8))
            for y in range(y_top, y_bot + 1):
                sling_mask.add((x, y))

    # Also add leather back-lip corners hugging the outer left (x=3..5, y=18..21) and outer right (x=26..28, y=19..22)
    for lx, ly in [(3, 19), (4, 18), (4, 19), (5, 19), (27, 19), (27, 20), (28, 20), (26, 20)]:
        sling_mask.add((lx, ly))

    # Also fill solid leather cradle base between the rolls at y=24..27 so they sit inside a unified low leather sling
    for y in range(23, 28):
        for x in range(5, 27):
            nx = (x - 15.5) / 11.5
            if abs(nx) <= 1.0:
                bot_limit = 24.5 + 3.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
                top_limit = 20.0 + 3.4 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if top_limit <= y <= bot_limit:
                    sling_mask.add((x, y))

    for (x, y) in sling_mask:
        is_edge = any((x + ox, y + oy) not in sling_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - 15.5) / 12.2
        top_edge = (x, y - 1) not in sling_mask
        bot_edge = (x, y + 1) not in sling_mask

        if is_edge:
            put(img, x, y, leather[0])
        elif (x, y - 2) not in sling_mask:
            # Bright top beveled leather edge catching top-left light
            if nx < -0.2:
                put(img, x, y, leather[6])
            elif nx < 0.35:
                put(img, x, y, leather[5])
            else:
                put(img, x, y, leather[3])
        else:
            # Supple saddle-leather body shading + horizontal strap seam
            if nx < -0.35:
                c = leather[5]
            elif nx < 0.15:
                c = leather[4]
            elif nx < 0.55:
                c = leather[3]
            else:
                c = leather[2]

            # Recessed stitching / strap crease line near lower third of sling
            if (x, y + 2) not in sling_mask and x % 2 == 0:
                c = leather[2] if nx < 0.1 else leather[1]
            put(img, x, y, c)

    # Add a small brass buckle / strap cinch on the front-left of the leather sling (x=9..11, y=23..25)
    buckle_pts = [
        (9, 23, brass[4]), (10, 23, brass[5]), (11, 23, brass[3]),
        (9, 24, brass[3]), (10, 24, leather[1]), (11, 24, brass[2]),
        (9, 25, brass[2]), (10, 25, brass[3]), (11, 25, brass[1]),
    ]
    for bx, by, bc in buckle_pts:
        if (bx, by) in sling_mask:
            put(img, bx, by, bc)

    # Brass rivet on right side of sling
    if (21, 24) in sling_mask:
        put(img, 21, 24, brass[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-dye-vat": (draw_desert_dye_vat(), (32, 32)),
        "fa-salt-caravan-cones": (draw_salt_caravan_cones(), (32, 16)),
        "fa-dune-carpet-rolls": (draw_dune_carpet_rolls(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()