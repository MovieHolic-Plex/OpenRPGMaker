import sys
import os
import math
import random
from pathlib import Path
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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def validate_and_save(img, out_path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {out_path}")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in palette in {out_path}")
    img.save(out_path, "PNG")

def draw_ellipse_filled(px, w, h, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < w and 0 <= y < h:
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    px[x, y] = color

def apply_custom_outline(img, outline_color_fn):
    w, h = img.size
    px = img.load()
    orig = [[px[x, y] for y in range(h)] for x in range(w)]
    for y in range(h):
        for x in range(w):
            if orig[x][y][3] == 255:
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or orig[nx][ny][3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    c = outline_color_fn(x, y, orig[x][y])
                    if c is not None:
                        px[x, y] = c


def build_stalagmite_comb():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    st = PAL["stone"]
    cr = PAL["cream"]
    fl = PAL["floorwood"]
    so = PAL["soil"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow at bottom
    draw_ellipse_filled(px, w, h, 15.5, 27.5, 14.2, 3.2, ink[0])
    draw_ellipse_filled(px, w, h, 15.5, 27.0, 13.0, 2.5, st[0])

    # 2. Broad fused limestone base pedestal (y=19..28)
    for y in range(18, 29):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 23.5) / 4.8
            if dx * dx + dy * dy <= 1.0:
                if y < 22:
                    # Top plane of broad base shelf
                    px[x, y] = st[4] if x < 16 else st[3]
                elif y == 22:
                    px[x, y] = st[5] if x < 14 else (st[4] if x < 22 else st[2])
                else:
                    # Front vertical face of base with fluted ribs
                    rib = (x % 4 == 1)
                    if x < 10:
                        px[x, y] = st[4] if rib else st[3]
                    elif x < 21:
                        px[x, y] = st[3] if rib else st[2]
                    else:
                        px[x, y] = st[2] if rib else st[1]

    # Helper to draw a knuckled stalagmite spire (stack of bulbous tiers + pale rounded cap)
    def draw_knuckled_spire(cx, top_y, bot_y, base_rx, knuckles):
        # First draw the main tapered column with knuckle bulges
        for y in range(top_y, bot_y + 1):
            t = (y - top_y) / max(1, (bot_y - top_y))
            rx = 2.0 + (base_rx - 2.0) * (t ** 0.85)
            # Add knuckle bulges at specific y positions
            bulge = 0.0
            for ky, b_amt in knuckles:
                dist = abs(y - ky)
                if dist <= 2.2:
                    bulge += b_amt * (1.0 - dist / 2.2)
            rx_y = rx + bulge

            x0 = int(math.floor(cx - rx_y))
            x1 = int(math.ceil(cx + rx_y))
            for x in range(x0, x1 + 1):
                if 0 <= x < w and 0 <= y < h:
                    nx = (x - cx) / max(1.0, rx_y)
                    if abs(nx) <= 1.0:
                        # Determine if on top rim of a knuckle bulge (3/4 top-down plane catch)
                        on_knuckle_top = any(ky - 2 <= y <= ky - 1 for ky, _ in knuckles)
                        if y <= top_y + 4:
                            # Pale rounded tip dome (3/4 top-down visible cap)
                            dist_tip = math.hypot((x - (cx - 0.6)) / 2.5, (y - (top_y + 2.0)) / 2.5)
                            if dist_tip < 0.75:
                                px[x, y] = cr[6]
                            elif dist_tip < 1.25:
                                px[x, y] = cr[5]
                            else:
                                px[x, y] = cr[4] if nx < 0.3 else st[5]
                        else:
                            # Cylindrical limestone shading + vertical drip fluting
                            if nx < -0.45:
                                col = st[5] if on_knuckle_top else st[4]
                            elif nx < 0.15:
                                col = st[6] if on_knuckle_top else st[5]
                            elif nx < 0.55:
                                col = st[4] if on_knuckle_top else st[3]
                            else:
                                col = st[2] if on_knuckle_top else st[1]
                            px[x, y] = col

        # Carve out rounded tip cap shape at very top
        for x in range(int(cx - 4), int(cx + 5)):
            if 0 <= x < w:
                if abs(x - cx) > 1.6 and 0 <= top_y < h:
                    px[x, top_y] = (0, 0, 0, 0)
                if abs(x - cx) > 2.6 and 0 <= top_y + 1 < h:
                    px[x, top_y + 1] = (0, 0, 0, 0)

        # Add distinct 3/4 top-down pale rounded tip ellipse
        draw_ellipse_filled(px, w, h, cx, top_y + 2.2, 2.6, 2.0, cr[4])
        draw_ellipse_filled(px, w, h, cx - 0.4, top_y + 1.8, 1.9, 1.4, cr[5])
        px[int(cx - 1), top_y + 1] = cr[6]
        px[int(cx), top_y + 1] = cr[6]
        px[int(cx - 1), top_y + 2] = cr[6]

    # Spire 1 (Left, tallest): cx=8.5, top_y=2..23
    draw_knuckled_spire(8.5, 2, 23, 5.2, [(8, 1.1), (14, 1.3), (19, 1.2)])

    # Spire 2 (Center, medium): cx=16.0, top_y=6..24
    draw_knuckled_spire(16.0, 6, 24, 5.0, [(12, 1.1), (17, 1.3), (21, 1.0)])

    # Spire 3 (Right, shortest): cx=23.2, top_y=10..24
    draw_knuckled_spire(23.2, 10, 24, 4.6, [(15, 1.0), (20, 1.2)])

    # 3. Rusty mineral drip bands across the front of spires and base
    # Horizontal-curving bands + vertical rusty drip trails
    drip_bands = [
        # (cx, y_center, half_width, sag)
        (8.5, 9, 3.8, 1.0),
        (8.5, 15, 4.5, 1.2),
        (16.0, 13, 3.8, 1.0),
        (16.0, 18, 4.5, 1.2),
        (23.2, 16, 3.6, 1.0),
        (15.5, 23, 11.5, 1.5),
    ]
    for bcx, by, bw, sag in drip_bands:
        for x in range(int(bcx - bw), int(bcx + bw + 1)):
            if 2 <= x < 30:
                norm_x = (x - bcx) / max(1.0, bw)
                y_curve = int(round(by + sag * (1.0 - norm_x * norm_x)))
                for dy in (0, 1):
                    yy = y_curve + dy
                    if 0 <= yy < h and px[x, yy][3] == 255:
                        # Shade rusty band according to local lighting (left brighter, right darker)
                        if norm_x < -0.2:
                            px[x, yy] = fl[4] if dy == 0 else fl[3]
                        elif norm_x < 0.35:
                            px[x, yy] = fl[3] if dy == 0 else fl[2]
                        else:
                            px[x, yy] = fl[2] if dy == 0 else fl[1]
                # Add vertical drip icicles hanging down from band
                if x in (6, 9, 14, 17, 22, 25):
                    for d_len in range(1, 4):
                        yy = y_curve + 1 + d_len
                        if 0 <= yy < h and px[x, yy][3] == 255:
                            px[x, yy] = fl[3] if d_len == 1 else fl[2]

    # 4. Crisp internal dark creases between overlapping spires for unmistakable 1x read
    for y in range(10, 24):
        if px[12, y][3] == 255:
            px[12, y] = st[1] if y < 17 else st[0]
    for y in range(14, 24):
        if px[19, y][3] == 255:
            px[19, y] = st[1] if y < 19 else st[0]

    # 5. Material-matched outline (stone[0] or floorwood[0])
    def outline_fn(x, y, c):
        if y >= 27:
            return ink[0]
        if c in fl:
            return fl[0]
        return st[0]

    apply_custom_outline(img, outline_fn)

    # Restore inner bright highlights on pale rounded tips so outline doesn't eat them
    for cx, ty in ((8.5, 2), (16.0, 6), (23.2, 10)):
        px[int(cx - 1), ty + 2] = cr[6]
        px[int(cx), ty + 2] = cr[6]
        px[int(cx + 1), ty + 2] = cr[5]
        px[int(cx - 1), ty + 3] = cr[5]
        px[int(cx), ty + 3] = cr[5]

    return img


def build_boulder_chock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    co = PAL["concrete"]
    pv = PAL["pavement"]
    or_ramp = PAL["orange"]
    ink = PAL["ink"]

    # 1. Contact shadow on cave floor under boulder & wedges
    draw_ellipse_filled(px, w, h, 15.5, 27.5, 13.0, 3.0, ink[0])
    draw_ellipse_filled(px, w, h, 15.5, 27.0, 11.5, 2.2, pv[0])

    # 2. Roughly spherical granite boulder (cx=15.5, cy=14.2, rx=12.2, ry=11.5)
    cx, cy = 15.5, 14.2
    rx, ry = 12.2, 11.5

    for y in range(2, 27):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slight faceted irregularity so it looks like hewn/weathered granite
            angle_mod = 0.04 * math.sin(x * 0.7 + y * 0.5) - 0.03 * math.cos(x * 0.4 - y * 0.8)
            dist2 = dx * dx + dy * dy + angle_mod
            if dist2 <= 1.0:
                # 3/4 top-down lighting vector from top-left (-0.45, -0.55)
                ldx = dx + 0.42
                ldy = dy + 0.52
                ldist = math.hypot(ldx, ldy)

                # Granite speckle texture (deterministic)
                speck = ((x * 7 + y * 13) % 11 == 0)
                dark_speck = ((x * 11 + y * 5) % 13 == 0)

                if ldist < 0.38:
                    col = co[6] if not dark_speck else co[5]
                elif ldist < 0.68:
                    col = co[5] if not dark_speck else (co[6] if speck else co[4])
                elif ldist < 1.02:
                    col = co[4] if not dark_speck else (co[5] if speck else co[3])
                elif ldist < 1.32:
                    col = co[3] if not dark_speck else co[2]
                elif ldist < 1.58:
                    col = co[2] if not speck else co[3]
                else:
                    col = co[1]
                px[x, y] = col

    # 3. Flat chipped patch high on its face (upper-front-right/center area: x=14..22, y=7..13)
    # Recessed planar facet with crisp top/left shadow rim and bottom/right lit ledge
    chip_poly = [
        (15, 7), (16, 7), (17, 7), (18, 7), (19, 7), (20, 8),
        (14, 8), (15, 8), (16, 8), (17, 8), (18, 8), (19, 8), (20, 8), (21, 9),
        (14, 9), (15, 9), (16, 9), (17, 9), (18, 9), (19, 9), (20, 9), (21, 9),
        (14, 10), (15, 10), (16, 10), (17, 10), (18, 10), (19, 10), (20, 10), (21, 10),
        (15, 11), (16, 11), (17, 11), (18, 11), (19, 11), (20, 11), (21, 11),
        (16, 12), (17, 12), (18, 12), (19, 12), (20, 12)
    ]
    chip_set = set(chip_poly)
    for (x, y) in chip_set:
        # Flat plane takes uniform lighter concrete shade with subtle gradient
        if (x, y - 1) not in chip_set or (x - 1, y) not in chip_set:
            # Recessed top-left bevel shadow inside the chip
            px[x, y] = co[2]
        elif (x, y + 1) not in chip_set or (x + 1, y) not in chip_set:
            # Bright bottom-right fracture edge catching top-left light
            px[x, y] = co[6]
        else:
            px[x, y] = co[5] if (x + y) % 3 != 0 else co[4]

    # Add a fine granite fracture crack radiating from the chipped patch
    for cx_pt, cy_pt in [(13, 10), (12, 11), (11, 11), (21, 12), (22, 13)]:
        px[cx_pt, cy_pt] = co[1]

    # Outline the boulder before placing the wooden chock wedges in front/below
    apply_custom_outline(img, lambda x, y, c: ink[0] if y >= 26 else co[0])

    # 4. Two orange wooden wedges bearing the boulder's weight below, with both wedge heels visible
    # Left wedge: heel at bottom-left (x=4..9, y=22..28), tapering up-right under boulder (x=10..13, y=23..26)
    def draw_left_wedge():
        # Outline + fill of left wooden chock
        # Top sloping ramp of wedge + vertical square heel face on left
        for x in range(4, 14):
            # Wedge top surface slopes down toward left heel or up under boulder
            top_w = 21 + (x - 4) // 3
            bot_w = 28 if x <= 9 else 27 - (x - 9) // 2
            for y in range(top_w, bot_w + 1):
                # Boundary outline in orange[0]
                if x == 4 or x == 13 or y == top_w or y == bot_w:
                    px[x, y] = or_ramp[0]
                else:
                    if x <= 7:
                        # Visible blocky wedge heel (front-left vertical face + top bevel)
                        if y == top_w + 1:
                            px[x, y] = or_ramp[5]  # bright top edge of heel
                        elif y <= top_w + 2:
                            px[x, y] = or_ramp[4]
                        else:
                            px[x, y] = or_ramp[3] if y % 2 == 0 else or_ramp[2]  # wood grain on heel
                    elif x == 8:
                        # Corner ridge between heel and slope
                        px[x, y] = or_ramp[4] if y < 26 else or_ramp[3]
                    else:
                        # Sloping wedge body tucked under boulder
                        if y == top_w + 1:
                            px[x, y] = or_ramp[4]
                        else:
                            px[x, y] = or_ramp[2] if y < bot_w - 1 else or_ramp[1]

    # Right wedge: tucked under right side (x=18..27), tapering from x=18 out to chunky visible heel at x=23..27
    def draw_right_wedge():
        for x in range(18, 28):
            top_w = 24 - (x - 18) // 3
            bot_w = 28 if x >= 22 else 26 + (x - 18) // 2
            for y in range(top_w, bot_w + 1):
                if x == 18 or x == 27 or y == top_w or y == bot_w:
                    px[x, y] = or_ramp[0]
                else:
                    if x >= 23:
                        # Visible right wedge heel (shaded slightly darker than left heel due to top-left light)
                        if y == top_w + 1:
                            px[x, y] = or_ramp[4]
                        elif x == 23:
                            px[x, y] = or_ramp[4]  # corner highlight of heel
                        else:
                            px[x, y] = or_ramp[2] if y % 2 == 0 else or_ramp[1]
                    else:
                        # Sloping tap-in tip under boulder
                        if y == top_w + 1:
                            px[x, y] = or_ramp[3]
                        else:
                            px[x, y] = or_ramp[2] if y < bot_w - 1 else or_ramp[1]

    draw_left_wedge()
    draw_right_wedge()

    # Cast tight contact shadow from boulder onto the top inner tips of the wedges
    for x in range(9, 13):
        px[x, 22] = co[0]
        px[x, 23] = or_ramp[1]
    for x in range(19, 23):
        px[x, 22] = co[0]
        px[x, 23] = or_ramp[1]

    return img


def build_bat_guano_mound():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    dw = PAL["darkwood"]
    so = PAL["soil"]
    wh = PAL["white"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # 1. Contact shadow under the low mound (y=12..14)
    draw_ellipse_filled(px, w, h, 15.5, 12.2, 13.5, 2.4, dw[0])

    # 2. Low charcoal-brown mound body (3 overlapping lumpy lobes across 32x16 canvas)
    lobes = [
        (10.0, 9.0, 7.5, 4.8),
        (16.0, 8.2, 8.5, 5.5),
        (22.0, 9.2, 7.2, 4.6),
    ]
    for y in range(2, 15):
        for x in range(2, 30):
            inside = False
            min_norm = 99.0
            for lcx, lcy, lrx, lry in lobes:
                d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
                if d <= 1.0:
                    inside = True
                if d < min_norm:
                    min_norm = d
            if inside:
                # Shade charcoal-brown mound body
                if y < 6:
                    px[x, y] = dw[4] if x < 16 else dw[3]
                elif y < 9:
                    px[x, y] = dw[3] if x < 15 else (dw[2] if x < 23 else dw[1])
                elif y < 12:
                    px[x, y] = dw[2] if x < 14 else dw[1]
                else:
                    px[x, y] = dw[1]

                # Add granular guano texture across dark brown slope
                if (x * 5 + y * 9) % 7 == 0 and y < 12:
                    px[x, y] = so[2] if x < 18 else dw[3]
                elif (x * 11 + y * 3) % 6 == 0 and y >= 8:
                    px[x, y] = dw[1]

    # 3. Chalk-white crust across its lumpy crest (3/4 top-down plane, y=3..8)
    crust_lobes = [
        (10.0, 6.2, 5.2, 2.5),
        (15.8, 5.4, 6.2, 2.8),
        (21.5, 6.5, 4.8, 2.3),
    ]
    for y in range(2, 10):
        for x in range(4, 28):
            in_crust = False
            for ccx, ccy, crx, cry in crust_lobes:
                d = ((x - ccx) / crx) ** 2 + ((y - ccy) / cry) ** 2
                # Ragged lower drip edge for chalk crust
                ragged = 0.12 * math.sin(x * 1.3)
                if d + ragged <= 1.0:
                    in_crust = True
                    break
            if in_crust and px[x, y][3] == 255:
                # Top-left highlight to bottom-right chalk crust shading
                if y <= 4 and x < 18:
                    px[x, y] = wh[6]
                elif y <= 5 and x < 21:
                    px[x, y] = wh[5] if (x + y) % 2 == 0 else cr[5]
                elif y <= 6:
                    px[x, y] = wh[4] if x < 19 else wh[3]
                else:
                    # Broken crusty rim transitioning to charcoal-brown
                    px[x, y] = cr[3] if (x % 2 == 0) else wh[2]

    # Add lumpy highlights on the 3 crest humps
    for hcx, hcy in [(9, 5), (10, 5), (15, 4), (16, 4), (15, 5), (21, 5)]:
        px[hcx, hcy] = wh[6]

    # 4. Broken front slope (center-front breach x=11..21, y=7..13) spilling dark pellets
    for y in range(7, 13):
        for x in range(11, 22):
            if px[x, y][3] == 255:
                # Carve irregular dark breach in the front slope below the crust
                if y == 7 and x in (13, 14, 15, 17, 18):
                    px[x, y] = dw[1]  # undercut shadow beneath white crust lip
                elif y >= 8:
                    # Granular spilled slope texture (alternating dark pellets and recesses)
                    if (x + y) % 2 == 0:
                        px[x, y] = dw[1] if x > 15 else dw[2]
                    else:
                        px[x, y] = so[2] if y < 11 else dw[3]

    # Outline main mound with darkwood[0] (or white[0] along top white crest)
    def mound_outline(x, y, c):
        if c in wh or c in cr:
            return wh[0] if y <= 5 else dw[0]
        return dw[0]

    apply_custom_outline(img, mound_outline)

    # 5. Dark pellets spilling onto the floor in front and around the broken front slope (y=11..15)
    # Each pellet is a crisp 2x1 or 2x2 cluster with a dark outline/base and a tiny top highlight
    pellets = [
        (11, 13), (14, 14), (17, 13), (19, 14), (22, 13),
        (8, 13), (25, 13), (12, 11), (15, 12), (18, 11), (20, 12)
    ]
    for px_x, px_y in pellets:
        if 1 <= px_x < w - 2 and 1 <= px_y < h - 1:
            px[px_x, px_y] = dw[3]      # lit pellet top
            px[px_x + 1, px_y] = dw[0]  # dark pellet right side
            if px_y + 1 < h:
                px[px_x, px_y + 1] = dw[0]
                px[px_x + 1, px_y + 1] = dw[0]

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = Path(".")
    else:
        out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = {
        "fa-cave-stalagmite-comb": (build_stalagmite_comb(), (32, 32)),
        "fa-boulder-chock": (build_boulder_chock(), (32, 32)),
        "fa-bat-guano-mound": (build_bat_guano_mound(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"Sprite {sprite_id} size {img.size} != {expected_size}")
        validate_and_save(img, out_dir / f"{sprite_id}.png")

if __name__ == "__main__":
    main()