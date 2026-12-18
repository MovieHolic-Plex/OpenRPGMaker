import math
import os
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


RAMP_RGBA = {
    name: [hex_to_rgb(c) + (255,) for c in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGBS = {
    hex_to_rgb(c)
    for shades in PALETTE.values()
    for c in shades
}


def C(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def peel_border(mask):
    border = set()
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def rot_ellipse_mask(w, h, cx, cy, rx, ry, deg):
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def draw_radish_half(img, dome_cx, dome_cy, dome_rx, dome_ry, dome_deg,
                     cut_cx, cut_cy, cut_rx, cut_ry, cut_deg,
                     nub_pts, is_left):
    w, h = img.size
    dome_mask = rot_ellipse_mask(w, h, dome_cx, dome_cy, dome_rx, dome_ry, dome_deg)
    for pt in nub_pts:
        if 0 <= pt[0] < w and 0 <= pt[1] < h:
            dome_mask.add(pt)

    dome_border = peel_border(dome_mask)
    hl_x = dome_cx - (2.2 if is_left else 0.8)
    hl_y = dome_cy - 3.2

    for (x, y) in dome_mask:
        if (x, y) in dome_border:
            put(img, x, y, C("foliage", 0))
        else:
            d = math.hypot((x - hl_x) / 3.4, (y - hl_y) / 3.6)
            if d < 0.55 and is_left:
                col = C("foliage", 6)
            elif d < 1.05:
                col = C("foliage", 5)
            elif d < 1.75:
                col = C("foliage", 4)
            elif d < 2.45:
                col = C("foliage", 3)
            elif d < 3.15:
                col = C("foliage", 2)
            else:
                col = C("foliage", 1)
            if (x + y * 3) % 11 == 0 and y < dome_cy + 2 and col != C("foliage", 6):
                col = C("foliage", 5) if d < 1.9 else C("foliage", 2)
            put(img, x, y, col)

    cut_mask = rot_ellipse_mask(w, h, cut_cx, cut_cy, cut_rx, cut_ry, cut_deg)
    green_rim = peel_border(cut_mask)
    inner_cut = cut_mask - green_rim
    pith_ring = peel_border(inner_cut)
    flesh_mask = inner_cut - pith_ring

    combined = dome_mask | cut_mask
    outer_silhouette = peel_border(combined)

    for (x, y) in green_rim:
        if (x, y) in outer_silhouette or (not is_left and x <= cut_cx - 1.5):
            put(img, x, y, C("foliage", 0))
        else:
            lx = (x - cut_cx) + (y - cut_cy)
            if lx < -2.0:
                put(img, x, y, C("foliage", 5))
            elif lx < 1.5:
                put(img, x, y, C("foliage", 4))
            else:
                put(img, x, y, C("foliage", 2))

    for (x, y) in pith_ring:
        lx = (x - cut_cx) + (y - cut_cy)
        if lx < -1.5:
            put(img, x, y, C("white", 6))
        elif lx < 2.0:
            put(img, x, y, C("cream", 6))
        else:
            put(img, x, y, C("cream", 4))

    for (x, y) in flesh_mask:
        dx = x - cut_cx
        dy = y - cut_cy
        dist = math.hypot(dx / max(1.0, cut_rx - 1.8), dy / max(1.0, cut_ry - 1.8))
        ang = math.atan2(dy, dx)
        spoke = math.cos(ang * 6.0 + (0.3 if is_left else -0.3))
        light_bias = (dx + dy) / 6.0

        if dist < 0.24:
            col = C("pink", 5) if (abs(dx) < 0.6 and abs(dy) < 0.6) else C("pink", 1)
        elif dist < 0.48:
            col = C("pink", 4) if spoke > 0.45 else C("pink", 2)
        else:
            if spoke > 0.55 and light_bias < 0.5:
                col = C("pink", 5)
            elif light_bias < -0.35:
                col = C("pink", 4)
            elif light_bias < 0.35:
                col = C("pink", 3)
            else:
                col = C("pink", 2)
        put(img, x, y, col)


def make_radish_rose_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    for y in range(25, 31):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.8) ** 2 + ((y - 27.6) / 2.9) ** 2
            if d <= 1.0:
                put(img, x, y, C("ink", 0) if d < 0.72 else C("ink", 1))

    # Tub back rim and dark interior cavity
    rim_mask = rot_ellipse_mask(32, 32, 15.5, 14.8, 13.4, 5.4, 0.0)
    rim_outer = peel_border(rim_mask)
    rim_inner_area = rim_mask - rim_outer
    rim_lip = peel_border(rim_inner_area)
    cavity_mask = rim_inner_area - rim_lip

    for (x, y) in rim_outer:
        put(img, x, y, C("cedar", 0))
    for (x, y) in rim_lip:
        if x < 14:
            put(img, x, y, C("cream", 5))
        elif x < 22:
            put(img, x, y, C("cedar", 6))
        else:
            put(img, x, y, C("cedar", 4))
    for (x, y) in cavity_mask:
        if y < 12 or x in (7, 11, 15, 19, 23):
            put(img, x, y, C("wood", 0))
        else:
            put(img, x, y, C("wood", 1))

    # Two huge radish halves (green skins outlining pink cut surfaces)
    draw_radish_half(
        img,
        dome_cx=8.8, dome_cy=11.0, dome_rx=5.9, dome_ry=7.1, dome_deg=-22.0,
        cut_cx=10.6, cut_cy=11.4, cut_rx=4.9, cut_ry=6.1, cut_deg=-18.0,
        nub_pts=[(5, 3), (6, 3), (4, 4), (5, 4)],
        is_left=True,
    )
    draw_radish_half(
        img,
        dome_cx=22.4, dome_cy=11.5, dome_rx=5.9, dome_ry=7.0, dome_deg=23.0,
        cut_cx=20.5, cut_cy=11.9, cut_rx=4.9, cut_ry=6.0, cut_deg=19.0,
        nub_pts=[(25, 4), (26, 4), (26, 5), (27, 5)],
        is_left=False,
    )

    # Pale front staves of the low split-wood tub cradling the radish halves
    seams = {6, 10, 14, 18, 22, 25}
    for x in range(2, 30):
        nx_top = (x - 15.5) / 13.4
        if abs(nx_top) > 1.0:
            continue
        y_top = int(round(15.0 + 4.8 * math.sqrt(max(0.0, 1.0 - nx_top * nx_top))))

        nx_bot = (x - 15.5) / 12.1
        if abs(nx_bot) > 1.0:
            # Upper side taper at x=2,3 and x=28,29
            for y in range(max(15, y_top - 1), y_top + 4):
                if y <= 24:
                    put(img, x, y, C("cedar", 0))
            continue

        y_bot = int(round(24.3 + 3.8 * math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))))

        # Inner rim shadow crease + pale wooden front rim lip
        put(img, x, y_top - 1, C("cedar", 0))
        if x in (3, 28):
            put(img, x, y_top, C("cedar", 0))
        elif x < 14:
            put(img, x, y_top, C("cream", 6))
        elif x < 21:
            put(img, x, y_top, C("cream", 5))
        elif x < 26:
            put(img, x, y_top, C("cedar", 5))
        else:
            put(img, x, y_top, C("cedar", 3))

        for y in range(y_top + 1, y_bot):
            if x <= 3 or x >= 28:
                put(img, x, y, C("cedar", 0))
                continue

            is_hoop = (y == y_bot - 2)
            if is_hoop:
                if x < 12:
                    col = C("wood", 6) if x not in seams else C("wood", 4)
                elif x < 20:
                    col = C("wood", 5) if x not in seams else C("wood", 3)
                else:
                    col = C("wood", 3) if x not in seams else C("wood", 1)
                put(img, x, y, col)
                continue

            if x in seams:
                col = C("cedar", 2) if x < 16 else C("cedar", 1)
            else:
                if x < 10:
                    col = C("cream", 5) if (y + x) % 4 != 0 else C("cream", 6)
                elif x < 15:
                    col = C("cream", 5) if y < y_bot - 3 else C("cream", 4)
                elif x < 19:
                    col = C("cream", 4) if y < y_bot - 3 else C("cedar", 6)
                elif x < 23:
                    col = C("cedar", 5) if y < y_bot - 3 else C("cedar", 4)
                else:
                    col = C("cedar", 3) if x < 26 else C("cedar", 2)
            put(img, x, y, col)

        put(img, x, y_bot, C("cedar", 0))

    return img


def draw_button_squash(img, cx, cy, rx, ry):
    w, h = img.size
    mask = set()
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            theta = math.atan2(dy / ry, dx / rx)
            amp = 0.12 if dy >= -0.35 * ry else 0.04
            r_lim = 1.0 + amp * math.cos(5.0 * theta)
            if math.hypot(dx / rx, dy / ry) <= r_lim:
                mask.add((x, y))

    border = peel_border(mask)
    interior = mask - border

    for (x, y) in border:
        put(img, x, y, C("cream", 0))

    for (x, y) in interior:
        dx = x - cx
        dy = y - cy
        in_top = ((dx / (rx * 0.62)) ** 2 + ((dy + 1.15) / (ry * 0.45)) ** 2) <= 1.0
        if in_top:
            if dx + dy < -1.8:
                col = C("cream", 6)
            elif dx < 1.6:
                col = C("cream", 5)
            else:
                col = C("cream", 4)
        else:
            theta = math.atan2(dy / ry, dx / rx)
            lobe_val = math.cos(5.0 * theta)
            is_groove = lobe_val < -0.45
            if dy > ry * 0.55:
                base_idx = 3 if dx < 0 else 2
            elif dx < -1.8:
                base_idx = 5
            elif dx < 1.4:
                base_idx = 4
            else:
                base_idx = 3
            if is_groove:
                base_idx = max(1, base_idx - 1)
            col = C("cream", base_idx)
        put(img, x, y, col)

    # Tiny green stem button on flattened top
    bx = int(round(cx - 0.5))
    by = int(round(cy - 1.6))
    put(img, bx, by, C("moss", 5))
    put(img, bx + 1, by, C("moss", 3))
    put(img, bx, by + 1, C("moss", 2))
    put(img, bx + 1, by + 1, C("moss", 0))


def make_button_squash_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under carrier
    draw.rectangle([5, 28, 26, 29], fill=C("ink", 0))
    draw.rectangle([4, 29, 27, 29], fill=C("ink", 1))
    draw.rectangle([6, 30, 25, 30], fill=C("ink", 1))

    # Shallow green carrier back rim, slanted side walls, and dark tray interior
    carrier_poly = [(4, 12), (27, 12), (29, 21), (27, 27), (4, 27), (2, 21)]
    draw.polygon(carrier_poly, fill=C("green", 0))
    inner_poly = [(5, 13), (26, 13), (27, 21), (4, 21)]
    draw.polygon(inner_poly, fill=C("foliage", 0))

    # Back rim top highlight
    for x in range(5, 27):
        put(img, x, 12, C("green", 4) if x < 18 else C("green", 3))

    # Left & right slanted top rims of the shallow green carrier
    for i, y in enumerate(range(13, 21)):
        lx = 4 - (i + 2) // 4
        rx_pos = 27 + (i + 2) // 4
        put(img, lx, y, C("green", 0))
        put(img, lx + 1, y, C("green", 4))
        put(img, lx + 2, y, C("green", 2))

        put(img, rx_pos - 2, y, C("green", 1))
        put(img, rx_pos - 1, y, C("green", 3))
        put(img, rx_pos, y, C("green", 0))

    # One broad wooden handle rising behind the squashes' flattened tops
    # Left handle post (x=6..9, y=4..13)
    for y in range(4, 14):
        put(img, 6, y, C("wood", 0))
        put(img, 7, y, C("cedar", 5) if y < 10 else C("wood", 5))
        put(img, 8, y, C("wood", 5) if y < 10 else C("wood", 4))
        put(img, 9, y, C("wood", 0))
    # Right handle post (x=22..25, y=4..13)
    for y in range(4, 14):
        put(img, 22, y, C("wood", 0))
        put(img, 23, y, C("wood", 4) if y < 10 else C("wood", 3))
        put(img, 24, y, C("wood", 3) if y < 10 else C("wood", 2))
        put(img, 25, y, C("wood", 0))

    # Broad top arch of handle (x=7..24, y=2..7) with visible top plane + front thickness
    for x in range(8, 24):
        put(img, x, 2, C("wood", 0))
    put(img, 7, 3, C("wood", 0))
    put(img, 24, 3, C("wood", 0))

    for x in range(8, 24):
        # Top plane of broad wooden handle (y=3..4)
        top_c = C("cedar", 6) if x < 15 else (C("cedar", 5) if x < 20 else C("cedar", 4))
        put(img, x, 3, top_c)
        put(img, x, 4, C("cedar", 5) if x < 17 else C("cedar", 4))
        # Front face of broad wooden handle (y=5..6)
        fr_c = C("wood", 5) if x < 15 else (C("wood", 4) if x < 20 else C("wood", 3))
        if x in (11, 16, 20):
            fr_c = C("wood", 4) if x < 17 else C("wood", 2)
        put(img, x, 5, fr_c)
        put(img, x, 6, C("wood", 4) if x < 16 else C("wood", 3))

    for x in range(9, 23):
        put(img, x, 7, C("wood", 0))
    put(img, 7, 4, C("cedar", 5))
    put(img, 7, 5, C("wood", 5))
    put(img, 24, 4, C("cedar", 4))
    put(img, 24, 5, C("wood", 3))

    # Three pale scalloped squashes nestled inside
    draw_button_squash(img, cx=15.5, cy=12.6, rx=5.7, ry=4.2)
    draw_button_squash(img, cx=8.8, cy=16.8, rx=5.5, ry=4.1)
    draw_button_squash(img, cx=22.2, cy=16.8, rx=5.5, ry=4.1)

    # Shallow green carrier front rim and front face cradling the squashes
    # Side wall wedges at left (x=2..3) and right (x=28..29)
    for y in range(21, 27):
        if y < 25:
            put(img, 2, y, C("green", 0))
            put(img, 3, y, C("green", 3))
            put(img, 28, y, C("green", 1))
            put(img, 29, y, C("green", 0))
        else:
            put(img, 3, y, C("green", 0))
            put(img, 28, y, C("green", 0))

    # Front rim top edge & inner crease
    for x in range(4, 28):
        put(img, x, 20, C("green", 0))
        if x < 14:
            put(img, x, 21, C("green", 5))
        elif x < 22:
            put(img, x, 21, C("green", 4))
        else:
            put(img, x, 21, C("green", 3))

    # Shallow front wall (y=22..27) + bottom outline (y=28)
    for y in range(22, 28):
        put(img, 3 if y < 27 else 4, y, C("green", 0))
        put(img, 28 if y < 27 else 27, y, C("green", 0))
        for x in range(4, 28):
            if y == 27 and (x == 4 or x == 27):
                put(img, x, y, C("green", 0))
                continue
            # Corner stiles
            if x in (4, 5):
                col = C("green", 4) if x == 4 and y < 26 else C("green", 3)
            elif x in (26, 27):
                col = C("green", 2) if x == 26 and y < 25 else C("green", 1)
            else:
                # Recessed horizontal panel with slat detail
                if y == 22:
                    col = C("green", 1)
                elif y == 26:
                    col = C("green", 4) if x < 17 else C("green", 3)
                elif y == 24 and x % 5 != 0:
                    col = C("green", 3) if x < 15 else C("green", 2)
                else:
                    col = C("green", 3) if x < 13 else (C("green", 2) if x < 22 else C("green", 1))
            put(img, x, y, col)

    # Corner joint pins
    for px_x, px_y in [(5, 23), (5, 26), (26, 23), (26, 26)]:
        put(img, px_x, px_y, C("midori", 6) if px_x < 16 else C("midori", 4))

    for x in range(4, 28):
        put(img, x, 28, C("green", 0))

    return img


def draw_darkwood_block(img, x1, x2):
    # Top plane y=5..8, front face y=9..13 (strict 3/4 view)
    for x in range(x1, x2 + 1):
        put(img, x, 5, C("darkwood", 0))
        put(img, x, 13, C("darkwood", 0))
    for y in range(5, 14):
        put(img, x1, y, C("darkwood", 0))
        put(img, x2, y, C("darkwood", 0))

    # Top plane interior (y=6..8)
    for y in range(6, 9):
        for x in range(x1 + 1, x2):
            if y == 8:
                col = C("darkwood", 5) if x < x2 - 2 else C("darkwood", 4)
            else:
                col = C("darkwood", 4) if x < x2 - 2 else C("darkwood", 3)
            put(img, x, y, col)

    # Front face interior (y=9..12)
    for y in range(9, 13):
        for x in range(x1 + 1, x2):
            if y == 9 and x < x2 - 3:
                col = C("darkwood", 3)
            elif x >= x2 - 2 or y == 12:
                col = C("darkwood", 1) if (x == x2 - 1 and y >= 11) else C("darkwood", 2)
            else:
                col = C("darkwood", 3) if (x + y) % 3 != 0 else C("darkwood", 2)
            if y == 10 and x in (x1 + 2, x1 + 3):
                col = C("darkwood", 4)
            if x == (x1 + x2) // 2 and y in (11, 12):
                col = C("darkwood", 1)
            put(img, x, y, col)


def make_twisted_taffy_bolster():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadows under the two blocks and front-exposed taffy overhang
    for x in range(4, 12):
        put(img, x, 14, C("ink", 0))
    put(img, 3, 14, C("ink", 1))
    put(img, 12, 14, C("ink", 1))

    for x in range(17, 25):
        put(img, x, 14, C("ink", 0))
    put(img, 16, 14, C("ink", 1))
    for x in range(25, 29):
        put(img, x, 14, C("ink", 1))

    # Two dark wooden blocks in 3/4 view
    draw_darkwood_block(img, 3, 11)
    draw_darkwood_block(img, 16, 24)

    # Cast shadows from the thick candy rope onto the darkwood blocks
    for x in range(4, 11):
        put(img, x, 7, C("darkwood", 1))
    for x in range(17, 22):
        put(img, x, 7, C("darkwood", 1))
    for y in range(8, 12):
        put(img, 22, y, C("darkwood", 1))
        if y >= 9:
            put(img, 23, y, C("darkwood", 1))

    # Thick pink-and-cream pulled candy rope centerline across both blocks
    def rope_cy(xf):
        if xf <= 15.0:
            return 3.6 + 0.08 * (xf - 1.0)
        t = (xf - 15.0) / 11.0
        return 4.72 + 1.15 * t + 2.15 * (t * t)

    rope_mask = set()
    strand_map = {}
    rel_y_map = {}

    for y in range(16):
        for x in range(1, 26):
            cy = rope_cy(float(x))
            dy = y - cy
            phase = (x + 0.85 * dy) / 3.6
            seam_dist = abs(phase - round(phase))
            indent = 0.34 if seam_dist < 0.16 else 0.0
            r_here = 2.85 - indent

            if x < 3:
                # Rounded left end of the candy bolster
                in_cap = ((x - 3.0) / 2.1) ** 2 + (dy / 2.7) ** 2 <= 1.0
                if not in_cap:
                    continue
            if abs(dy) <= r_here:
                rope_mask.add((x, y))
                is_pink = (int(math.floor(phase)) % 2 == 0)
                strand_map[(x, y)] = ("pink" if is_pink else "cream", seam_dist)
                rel_y_map[(x, y)] = dy / max(1.0, r_here)

    rope_border = peel_border(rope_mask)
    for (x, y) in rope_mask:
        mat, seam_dist = strand_map[(x, y)]
        ry_norm = rel_y_map[(x, y)]
        if (x, y) in rope_border and x < 24:
            put(img, x, y, C(mat, 0))
            continue

        if mat == "pink":
            if seam_dist < 0.14:
                col = C("pink", 2) if ry_norm < 0.2 else C("pink", 1)
            elif -0.58 <= ry_norm <= -0.22:
                col = C("white", 6) if (x % 4 == 1 and ry_norm < -0.35) else C("pink", 5)
            elif ry_norm < 0.22:
                col = C("pink", 4)
            elif ry_norm < 0.62:
                col = C("pink", 3)
            else:
                col = C("pink", 2)
        else:
            if seam_dist < 0.14:
                col = C("cream", 3) if ry_norm < 0.2 else C("cream", 1)
            elif -0.58 <= ry_norm <= -0.22:
                col = C("white", 6) if (x % 4 == 3 and ry_norm < -0.35) else C("cream", 6)
            elif ry_norm < 0.22:
                col = C("cream", 5)
            elif ry_norm < 0.62:
                col = C("cream", 4)
            else:
                col = C("cream", 2)
        put(img, x, y, col)

    # Blunt twisted end exposed at the front (7x7 pinwheel cross-section at x=23..29, y=5..11)
    P0, P1, P2, P3, P4, P5 = [C("pink", i) for i in range(6)]
    C0, C1, C2, C3, C4, C5, C6 = [C("cream", i) for i in range(7)]

    end_grid = [
        [None, P0,   P0,   C0,   C0,   P0,   None],
        [C0,   P4,   P5,   C6,   C5,   P3,   P0],
        [C0,   C5,   P4,   P5,   C5,   P4,   P0],
        [C0,   C6,   C5,   P1,   P4,   P3,   P0],
        [P0,   P3,   C4,   C4,   P3,   C4,   C0],
        [P0,   P2,   P3,   C3,   C4,   C3,   C0],
        [None, P0,   P0,   C0,   C0,   C0,   None],
    ]

    for dy_i, row in enumerate(end_grid):
        for dx_i, col in enumerate(row):
            if col is not None:
                put(img, 23 + dx_i, 5 + dy_i, col)

    # Soft bevel transition on left rim of blunt face so cylinder joins cross-section cleanly
    put(img, 23, 6, C("pink", 3))
    put(img, 23, 7, C("cream", 4))
    put(img, 23, 8, C("cream", 3))
    put(img, 23, 9, C("pink", 2))

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-radish-rose-tub", (32, 32), make_radish_rose_tub()),
        ("fa-button-squash-carrier", (32, 32), make_button_squash_carrier()),
        ("fa-twisted-taffy-bolster", (32, 16), make_twisted_taffy_bolster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()