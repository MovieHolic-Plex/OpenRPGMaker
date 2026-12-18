import sys
import os
import math
import random
import pathlib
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)

def outline_mask(img, mask, out_col):
    for (x, y) in list(mask):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, out_col)

def validate_sprite(img, sprite_id):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_stalagmite():
    """fa-cave-stalagmite: 32x32 px.
    Three blunt limestone cones of unequal height rise from one cream base
    with rust-colored drip bands running down their front faces.
    Strict 3/4 top-down: visible flat/cupped blunt top caps & flowstone shelf tops.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = PAL["cream"]
    rust = PAL["orange"]
    sh = PAL["ink"]

    # Soft opaque contact shadow at the bottom
    fill_ellipse(img, 16, 27, 14, 4, sh[0])
    fill_ellipse(img, 16, 26, 13, 3.5, sh[1])

    # Cream flowstone base (top shelf + stepped front face)
    base_mask = set()
    for y in range(18, 30):
        for x in range(2, 30):
            d1 = ((x - 15.5) / 13.5) ** 2 + ((y - 23.5) / 5.5) ** 2
            d2 = ((x - 8.5) / 6.5) ** 2 + ((y - 24.5) / 4.2) ** 2
            d3 = ((x - 23.0) / 6.2) ** 2 + ((y - 24.0) / 4.2) ** 2
            if min(d1, d2, d3) <= 1.0:
                base_mask.add((x, y))

    for (x, y) in base_mask:
        top_dist = ((x - 15.0) / 12.0) ** 2 + ((y - 22.0) / 3.8) ** 2
        if top_dist <= 1.0 and y <= 25:
            if x < 14 and y < 22:
                col = cr[5]
            elif x < 21:
                col = cr[4]
            else:
                col = cr[3]
        else:
            if x < 9:
                col = cr[3]
            elif x < 18:
                col = cr[2]
            elif x < 24:
                col = cr[1]
            else:
                col = cr[0]
            if (x, y - 1) in base_mask and y in (24, 25) and 6 <= x <= 20:
                col = cr[4] if x < 15 else cr[3]
        px(img, x, y, col)

    outline_mask(img, base_mask, cr[0])

    def draw_cone(cx, top_y, bot_y, r_top_x, r_top_y, r_bot_x, drip_specs):
        cone_mask = set()
        height = max(1, bot_y - top_y)
        y_min = int(math.floor(top_y - r_top_y - 1))
        y_max = int(math.ceil(bot_y + 3))

        for y in range(y_min, y_max):
            for x in range(2, 30):
                in_top = (((x - cx) / (r_top_x + 0.4)) ** 2 + ((y - top_y) / (r_top_y + 0.4)) ** 2) <= 1.0
                in_body = False
                if top_y <= y <= bot_y + 2:
                    t = max(0.0, min(1.0, (y - top_y) / height))
                    rx = r_top_x + (r_bot_x - r_top_x) * (t ** 0.85)
                    hem_y = bot_y + 1.8 * math.sqrt(max(0.0, 1.0 - ((x - cx) / max(1.0, r_bot_x)) ** 2))
                    if abs(x - cx) <= rx + 0.3 and y <= hem_y:
                        in_body = True
                if in_top or in_body:
                    cone_mask.add((x, y))

        for (x, y) in cone_mask:
            t = max(0.0, min(1.0, (y - top_y) / height))
            rx = max(1.0, r_top_x + (r_bot_x - r_top_x) * (t ** 0.85))
            nx = (x - cx) / rx
            ring = ((y - top_y) % 4 == 0)
            if nx < -0.45:
                col = cr[5] if not ring else cr[4]
            elif nx < 0.05:
                col = cr[4] if not ring else cr[3]
            elif nx < 0.50:
                col = cr[3] if not ring else cr[2]
            else:
                col = cr[2] if not ring else cr[1]
            px(img, x, y, col)

        outline_mask(img, cone_mask, cr[0])
        for (x, y) in cone_mask:
            if y >= bot_y and ((x, y + 1) not in cone_mask) and (x, y + 1) in base_mask:
                nx = (x - cx) / max(1.0, r_bot_x)
                px(img, x, y, cr[2] if nx < 0.1 else cr[1])

        # Rust-colored mineral drip bands down the front face
        for (dx_off, len_frac, width_px) in drip_specs:
            start_y = int(round(top_y + r_top_y))
            end_y = int(round(top_y + height * len_frac))
            for y in range(start_y, end_y + 1):
                t = max(0.0, min(1.0, (y - top_y) / height))
                rx = r_top_x + (r_bot_x - r_top_x) * (t ** 0.85)
                bx = int(round(cx + dx_off * (rx / max(1.0, r_top_x + 1.0))))
                for wx in range(width_px):
                    px_x = bx + wx
                    if (px_x, y) in cone_mask:
                        if (px_x - 1, y) in cone_mask and (px_x + 1, y) in cone_mask:
                            nx = (px_x - cx) / max(1.0, rx)
                            if y == start_y:
                                rcol = rust[3]
                            elif y == end_y:
                                rcol = rust[1]
                            elif nx < 0.0:
                                rcol = rust[4] if (y % 3 == 0) else rust[3]
                            elif nx < 0.45:
                                rcol = rust[2]
                            else:
                                rcol = rust[1]
                            px(img, px_x, y, rcol)

        # Clearly visible 3/4 blunt top cap plane
        cap_y0 = int(math.floor(top_y - r_top_y - 1))
        cap_y1 = int(math.ceil(top_y + r_top_y + 2))
        cap_x0 = int(math.floor(cx - r_top_x - 2))
        cap_x1 = int(math.ceil(cx + r_top_x + 3))
        for y in range(cap_y0, cap_y1):
            for x in range(cap_x0, cap_x1):
                dist = ((x - cx) / (r_top_x + 0.35)) ** 2 + ((y - top_y) / (r_top_y + 0.35)) ** 2
                if dist <= 1.0:
                    if dist > 0.72:
                        if y < top_y:
                            px(img, x, y, cr[0])
                        else:
                            px(img, x, y, cr[6] if x <= cx else cr[5])
                    else:
                        inner = ((x - cx) / max(0.8, r_top_x * 0.55)) ** 2 + ((y - top_y) / max(0.8, r_top_y * 0.55)) ** 2
                        if inner <= 0.55:
                            px(img, x, y, rust[4] if x <= cx else rust[3])
                        elif x <= cx and y <= top_y:
                            px(img, x, y, cr[6])
                        else:
                            px(img, x, y, cr[5])

    # 1) Tall central-back cone
    draw_cone(
        cx=14, top_y=5, bot_y=22,
        r_top_x=3.6, r_top_y=2.2, r_bot_x=6.2,
        drip_specs=[(-1.0, 0.88, 2), (1.2, 0.72, 2)]
    )

    # 2) Right medium cone
    draw_cone(
        cx=23, top_y=11, bot_y=24,
        r_top_x=3.0, r_top_y=1.9, r_bot_x=4.8,
        drip_specs=[(-0.7, 0.85, 2), (1.1, 0.65, 1)]
    )

    # 3) Front-left short blunt cone
    draw_cone(
        cx=8, top_y=15, bot_y=25,
        r_top_x=2.8, r_top_y=1.8, r_bot_x=4.5,
        drip_specs=[(-0.5, 0.85, 2), (1.0, 0.68, 1)]
    )

    rust_pools = [
        (7, 26, rust[3]), (8, 26, rust[2]), (9, 27, rust[2]),
        (13, 23, rust[3]), (14, 23, rust[2]), (15, 24, rust[2]), (14, 24, rust[3]),
        (22, 25, rust[2]), (23, 25, rust[1]), (21, 25, rust[3]),
        (5, 23, cr[5]), (6, 22, cr[5]), (17, 26, cr[4]), (18, 26, cr[3])
    ]
    for rx_p, ry_p, rcol in rust_pools:
        if img.getpixel((rx_p, ry_p))[3] == 255:
            px(img, rx_p, ry_p, rcol)

    return img


def draw_shoring_jack():
    """fa-shoring-jack: 32x48 px.
    A portable iron screw jack stands on a wide square foot with a chunky threaded shaft,
    a crosswise winding bar and a shallow forked saddle on top.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    st = PAL["steel"]
    ib = PAL["ibushi"]
    sh = PAL["ink"]

    # 1. Soft contact shadow under wide square foot
    d.polygon([(3, 38), (27, 36), (30, 44), (28, 46), (4, 46), (2, 43)], fill=sh[0])
    d.polygon([(4, 38), (26, 37), (29, 44), (4, 45)], fill=sh[1])

    # 2. Wide square iron foot in 3/4 perspective (trapezoid top plane + thick front edge)
    top_poly = [(6, 32), (25, 32), (28, 42), (3, 42)]
    front_poly = [(3, 42), (28, 42), (28, 45), (3, 45)]

    d.polygon(top_poly, fill=st[3])
    for y in range(33, 42):
        for x in range(4, 28):
            if img.getpixel((x, y))[:3] == st[3][:3]:
                if x + (y - 32) < 20:
                    px(img, x, y, st[4])
                elif x > 21 and y > 37:
                    px(img, x, y, st[2])

    d.polygon(front_poly, fill=st[1])
    for x in range(4, 28):
        px(img, x, 42, st[5] if x < 18 else st[4])
        px(img, x, 43, st[2] if x < 16 else st[1])
        px(img, x, 44, st[1] if x < 14 else st[0])

    d.line([(6, 32), (25, 32), (28, 42), (28, 45), (3, 45), (3, 42), (6, 32)], fill=st[0])

    # Four corner anchor bolt heads on the wide square foot top plane
    bolts = [(7, 34), (23, 34), (6, 40), (25, 40)]
    for bx, by in bolts:
        px(img, bx, by, st[5])
        px(img, bx + 1, by, st[2])
        px(img, bx, by + 1, st[1])
        px(img, bx + 1, by + 1, st[0])

    # Shadow cast by housing column onto right side of square foot
    for y in range(35, 42):
        for x in range(19, 24):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y))[:3] != st[0][:3]:
                px(img, x, y, st[1])

    # 3. Flared cast-iron jack body / base column
    fill_ellipse(img, 15.5, 37.5, 6.8, 3.0, st[0])
    fill_ellipse(img, 15.5, 37.0, 5.8, 2.3, st[2])
    fill_ellipse(img, 14.8, 36.6, 4.5, 1.6, st[3])

    for y in range(25, 38):
        t = (y - 25) / 12.0
        hw = int(round(4.2 + 1.4 * t))
        cx = 15.5
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, st[0])
            else:
                nx = (x - cx) / max(1.0, hw)
                if nx < -0.35:
                    col = st[4]
                elif nx < 0.15:
                    col = st[3]
                elif nx < 0.55:
                    col = st[2]
                else:
                    col = st[1]
                px(img, x, y, col)
    for x in range(11, 21):
        px(img, x, 38, st[0])

    # Top nut collar of the cast-iron base housing
    fill_ellipse(img, 15.5, 25.0, 5.5, 2.6, st[0])
    fill_ellipse(img, 15.5, 24.8, 4.6, 1.9, st[4])
    for x in range(12, 20):
        px(img, x, 26, st[5] if x < 16 else st[3])

    # 4. Chunky threaded screw shaft rising from housing collar
    for y in range(15, 26):
        x0, x1 = 11, 20
        is_crest = ((y % 2) == 0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, st[0])
                if is_crest:
                    if x == x0:
                        px(img, x0 - 1, y, st[0])
                        px(img, x0, y, st[4])
                    else:
                        px(img, x1 + 1, y, st[0])
                        px(img, x1, y, st[1])
            else:
                nx = (x - 15.5) / 4.5
                if is_crest:
                    if nx < -0.25:
                        col = st[6]
                    elif nx < 0.25:
                        col = st[5]
                    elif nx < 0.65:
                        col = st[3]
                    else:
                        col = st[2]
                else:
                    if nx < -0.25:
                        col = st[3]
                    elif nx < 0.25:
                        col = st[2]
                    else:
                        col = st[1]
                px(img, x, y, col)

    # 5. Swivel capstan head block
    for y in range(11, 17):
        for x in range(10, 22):
            if x in (10, 21) or y == 16:
                px(img, x, y, st[0])
            else:
                nx = (x - 15.5) / 5.5
                if nx < -0.3:
                    px(img, x, y, st[5])
                elif nx < 0.2:
                    px(img, x, y, st[4])
                elif nx < 0.6:
                    px(img, x, y, st[2])
                else:
                    px(img, x, y, st[1])

    # Crosswise winding bar
    for x in range(1, 31):
        yc = 13 if x < 11 else (14 if x < 21 else 15)
        if 11 <= x <= 19:
            continue
        px(img, x, yc - 1, ib[0])
        px(img, x, yc, ib[6] if x < 22 else ib[5])
        px(img, x, yc + 1, ib[4] if x < 22 else ib[3])
        px(img, x, yc + 2, ib[0])

    # End caps on both ends of the winding bar
    for ky in range(11, 16):
        for kx in range(1, 4):
            if kx == 1 or ky in (11, 15):
                px(img, kx, ky, ib[0])
            else:
                px(img, kx, ky, ib[6] if ky <= 13 else ib[3])
    for ky in range(13, 18):
        for kx in range(28, 31):
            if kx in (28, 30) or ky in (13, 17):
                px(img, kx, ky, ib[0])
            else:
                px(img, kx, ky, ib[5] if ky <= 15 else ib[2])

    px(img, 10, 13, ib[0])
    px(img, 10, 14, ib[2])
    px(img, 21, 14, ib[0])
    px(img, 21, 15, ib[2])
    for hy in range(13, 16):
        for hx in range(14, 18):
            if hx in (14, 17) or hy == 13:
                px(img, hx, hy, st[0])
            else:
                px(img, hx, hy, sh[0])
    px(img, 15, 16, st[4])
    px(img, 16, 16, st[3])

    # 6. Shallow forked saddle on top
    fill_ellipse(img, 15.5, 11.0, 5.2, 2.0, st[0])
    fill_ellipse(img, 15.5, 10.6, 4.3, 1.3, st[3])

    # Recessed saddle trough
    d.polygon([(10, 5), (21, 5), (22, 8), (9, 8)], fill=st[4])
    for x in range(11, 21):
        px(img, x, 5, st[0])
        px(img, x, 6, st[4] if x < 17 else st[3])
        px(img, x, 7, st[5] if x < 17 else st[4])
        if x % 2 == 0:
            px(img, x, 6, st[2])
        px(img, x, 8, st[6] if x < 17 else st[5])
    for y in range(9, 12):
        for x in range(8, 24):
            if y == 11 or x in (8, 23):
                px(img, x, y, st[0])
            else:
                nx = (x - 15.5) / 7.5
                px(img, x, y, st[4] if nx < -0.2 else (st[3] if nx < 0.3 else st[2]))

    # Left forked saddle ear
    d.polygon([(6, 2), (10, 2), (11, 5), (5, 5)], fill=st[5])
    for x in range(6, 11):
        px(img, x, 2, st[0])
        px(img, x, 3, st[6] if x < 9 else st[5])
        px(img, x, 4, st[5])
    px(img, 5, 3, st[0])
    px(img, 5, 4, st[0])
    px(img, 11, 3, st[0])
    px(img, 11, 4, st[0])
    for y in range(5, 11):
        for x in range(5, 12):
            if x == 5 or (y == 10 and x <= 8):
                px(img, x, y, st[0])
            elif x == 11 and y <= 8:
                px(img, x, y, st[1])
            elif x == 10 and y <= 8:
                px(img, x, y, st[2])
            elif y == 5 and 6 <= x <= 10:
                px(img, x, y, st[6])
            elif x < 10:
                px(img, x, y, st[4] if x <= 7 else st[3])

    # Right forked saddle ear
    d.polygon([(21, 2), (25, 2), (26, 5), (20, 5)], fill=st[5])
    for x in range(21, 26):
        px(img, x, 2, st[0])
        px(img, x, 3, st[5] if x < 24 else st[4])
        px(img, x, 4, st[4])
    px(img, 20, 3, st[0])
    px(img, 20, 4, st[0])
    px(img, 26, 3, st[0])
    px(img, 26, 4, st[0])
    for y in range(5, 11):
        for x in range(20, 27):
            if x == 26 or (y == 10 and x >= 23):
                px(img, x, y, st[0])
            elif x == 20 and y <= 8:
                px(img, x, y, st[4] if y < 7 else st[3])
            elif y == 5 and 21 <= x <= 25:
                px(img, x, y, st[5])
            elif x > 20:
                px(img, x, y, st[3] if x <= 22 else (st[2] if x <= 24 else st[1]))

    d.line([(5, 5), (5, 10), (8, 11), (23, 11), (26, 10), (26, 5)], fill=st[0])

    return img


def draw_excavation_barrow():
    """fa-excavation-barrow: 48x32 px.
    An empty iron wheelbarrow tips back onto two short feet with one solid red wheel
    under its deep nose and two thick handles trailing behind.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    st = PAL["steel"]
    ib = PAL["ibushi"]
    rd = PAL["red"]
    wd = PAL["wood"]
    sh = PAL["ink"]

    # 1. Ground contact shadow under wheel and the two short feet
    fill_ellipse(img, 9, 26, 7, 3, sh[0])
    fill_ellipse(img, 25, 27, 11, 3.5, sh[0])
    fill_ellipse(img, 18, 26, 13, 3, sh[1])

    # 2. Back handle & back short iron foot
    d.polygon([(29, 12), (44, 8), (45, 11), (30, 15)], fill=wd[3])
    for x in range(30, 46):
        t = (x - 30) / 15.0
        yt = int(round(12 - 4.0 * t))
        px(img, x, yt - 1, wd[0])
        px(img, x, yt, wd[5] if x > 34 else st[4])
        px(img, x, yt + 1, wd[4] if x > 34 else st[3])
        px(img, x, yt + 2, wd[2] if x > 34 else st[1])
        px(img, x, yt + 3, wd[0] if x > 34 else st[0])
    for dy in range(0, 4):
        px(img, 45, 7 + dy, wd[0])
        px(img, 44, 8 + dy, wd[2] if dy > 1 else wd[4])

    d.polygon([(29, 20), (31, 20), (34, 25), (31, 25)], fill=st[1])
    d.line([(29, 20), (31, 25), (34, 25), (31, 20)], fill=st[0])
    px(img, 32, 24, st[2])
    px(img, 33, 24, st[2])

    # 3. Solid red wheel under the deep nose
    fill_ellipse(img, 7.2, 21.0, 5.2, 5.8, rd[0])
    fill_ellipse(img, 7.6, 21.0, 4.6, 5.2, rd[1])
    fill_ellipse(img, 8.5, 21.2, 4.8, 5.5, rd[0])
    for y in range(15, 28):
        for x in range(3, 15):
            dx = (x - 8.5) / 4.2
            dy = (y - 21.2) / 4.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if 0.62 < r2 <= 0.85:
                    col = rd[3] if (dx + dy < 0.0) else rd[1]
                elif r2 > 0.85:
                    col = rd[4] if (dx + dy < -0.2) else (rd[3] if dx + dy < 0.4 else rd[2])
                else:
                    col = rd[4] if (dx + dy < -0.3) else (rd[3] if dx + dy < 0.35 else rd[2])
                px(img, x, y, col)

    fill_ellipse(img, 8.5, 21.2, 1.8, 1.8, st[0])
    px(img, 8, 21, st[5])
    px(img, 9, 21, st[3])
    px(img, 8, 22, st[2])

    d.line([(6, 16), (8, 20)], fill=st[0])
    d.line([(7, 16), (9, 20)], fill=st[4])
    d.line([(13, 19), (9, 21)], fill=st[0])
    d.line([(13, 18), (9, 20)], fill=st[3])

    # 4. Deep iron tray
    tray_outer = [
        (4, 9),
        (11, 5),
        (34, 8),
        (35, 11),
        (33, 19),
        (26, 23),
        (13, 20),
        (6, 16),
        (4, 11)
    ]
    d.polygon(tray_outer, fill=st[2])

    def front_rim_y(x):
        if x <= 10:
            return 10.0 + 4.0 * ((x - 4) / 6.0) ** 0.85
        elif x <= 31:
            return 14.0 + 1.5 * ((x - 10) / 21.0)
        else:
            return 15.5 - 5.5 * ((x - 31) / 4.0)

    tray_mask = set()
    for y in range(4, 25):
        for x in range(3, 37):
            if img.getpixel((x, y))[:3] == st[2][:3]:
                tray_mask.add((x, y))

    for (x, y) in tray_mask:
        ry = front_rim_y(x)
        if y >= ry:
            if x <= 11:
                if y < ry + 3:
                    col = st[5] if x < 8 else st[4]
                elif y < ry + 6:
                    col = st[4] if x < 9 else st[3]
                else:
                    col = st[2]
            elif x <= 30:
                depth_t = y - ry
                if depth_t < 2.2:
                    col = st[4] if x < 20 else st[3]
                elif depth_t < 5.2:
                    col = st[3] if x < 22 else st[2]
                else:
                    col = st[1]
                if x == 19 and 2 <= depth_t <= 6:
                    col = st[4]
                elif x == 20 and 2 <= depth_t <= 6:
                    col = st[1]
            else:
                col = st[1] if y < ry + 4 else st[0]
            px(img, x, y, col)

    # Empty interior of the deep iron pan
    interior_poly = [
        (6, 9),
        (12, 6),
        (33, 9),
        (30, 14),
        (10, 13),
    ]
    d.polygon(interior_poly, fill=ib[2])

    for y in range(6, 16):
        for x in range(6, 34):
            if img.getpixel((x, y))[:3] == ib[2][:3]:
                back_wall_y = 6.0 + 3.0 * max(0.0, (x - 12) / 21.0)
                if x < 12:
                    px(img, x, y, ib[1] if x < 9 else ib[2])
                elif y <= back_wall_y + 2.3:
                    px(img, x, y, ib[3] if x > 18 else ib[2])
                elif x > 28:
                    px(img, x, y, ib[4] if y < 13 else ib[3])
                else:
                    if (x + y) % 7 == 0:
                        px(img, x, y, ib[3])
                    else:
                        px(img, x, y, ib[1] if y > 12 else ib[2])

                if x == 12 and 8 <= y <= 12:
                    px(img, x, y, ib[0])
                if abs(y - (back_wall_y + 2.5)) < 0.6 and 12 <= x <= 29:
                    px(img, x, y, ib[0])

    outline_mask(img, tray_mask, st[0])

    d.line([(5, 9), (11, 5), (34, 8)], fill=st[0])
    d.line([(6, 9), (11, 6), (33, 9)], fill=st[5])
    d.line([(5, 10), (10, 14), (31, 15), (34, 9)], fill=st[6])
    d.line([(5, 11), (10, 15), (31, 16), (35, 10)], fill=st[2])
    d.line([(5, 8), (11, 4), (34, 7), (35, 9)], fill=st[0])
    px(img, 4, 9, st[0])
    px(img, 4, 10, st[0])
    px(img, 5, 9, st[6])

    # 5. Front undercarriage frame, front short iron foot, and front thick trailing handle
    d.line([(10, 20), (23, 23), (32, 18)], fill=st[3])
    d.line([(10, 21), (23, 24), (32, 19)], fill=st[0])

    d.polygon([(21, 22), (23, 22), (24, 27), (27, 27), (28, 21), (29, 21), (28, 28), (23, 28)], fill=st[3])
    d.line([(21, 22), (23, 28), (28, 28), (29, 21)], fill=st[0])
    d.line([(22, 22), (24, 27), (27, 27), (28, 21)], fill=st[4])
    px(img, 24, 27, st[5])
    px(img, 25, 27, st[4])
    px(img, 26, 27, st[3])

    for x in range(31, 47):
        t = (x - 31) / 15.0
        yt = int(round(17 - 4.0 * t))
        px(img, x, yt - 1, wd[0] if x > 34 else st[0])
        px(img, x, yt, wd[6] if x > 35 else st[5])
        px(img, x, yt + 1, wd[5] if x > 35 else st[3])
        px(img, x, yt + 2, wd[3] if x > 35 else st[2])
        px(img, x, yt + 3, wd[0] if x > 34 else st[0])

    for dy in range(-1, 4):
        px(img, 34, 16 + dy, st[0] if dy in (-1, 3) else st[4])
        px(img, 35, 16 + dy, st[0])

    for dy in range(0, 4):
        px(img, 46, 12 + dy, wd[0])
        px(img, 45, 13 + dy, wd[0] if dy == 3 else (wd[4] if dy == 0 else wd[2]))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cave-stalagmite": (draw_stalagmite(), (32, 32)),
        "fa-shoring-jack": (draw_shoring_jack(), (32, 48)),
        "fa-excavation-barrow": (draw_excavation_barrow(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()