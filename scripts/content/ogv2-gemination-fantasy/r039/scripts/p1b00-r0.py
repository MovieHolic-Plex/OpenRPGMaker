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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def stamp_material_layer(img, mat_grid):
    """
    Renders a grid of None or (ramp_name, shade_idx) onto img,
    automatically outlining every 4-connected silhouette boundary pixel
    with PAL[ramp_name][0] (the darkest shade of its own material ramp).
    """
    w, h = img.size
    cleaned = [row[:] for row in mat_grid]
    for y in range(h):
        for x in range(w):
            if cleaned[y][x] is None:
                continue
            n_count = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and mat_grid[ny][nx] is not None:
                    n_count += 1
            if n_count == 0:
                cleaned[y][x] = None

    for y in range(h):
        for x in range(w):
            cell = cleaned[y][x]
            if cell is None:
                continue
            ramp_name, shade_idx = cell
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or cleaned[ny][nx] is None:
                    is_edge = True
                    break
            if is_edge:
                img.putpixel((x, y), PAL[ramp_name][0])
            else:
                clamped = max(0, min(len(PAL[ramp_name]) - 1, shade_idx))
                img.putpixel((x, y), PAL[ramp_name][clamped])


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            d = ((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2
            if d <= 1.0:
                if img.getpixel((x, y))[3] == 0 or img.getpixel((x, y)) == PAL["pavement"][1]:
                    if d <= 0.65:
                        img.putpixel((x, y), PAL["pavement"][0])
                    else:
                        img.putpixel((x, y), PAL["pavement"][1])


def draw_single_goblet_drum(img, cx, ty, head_rx, head_ry, waist_y, waist_rx, foot_cy, foot_rx, foot_ry):
    w, h = img.size

    def body_rx_at(fy):
        top_body_rx = head_rx - 0.45
        if fy <= waist_y:
            u = max(0.0, min(1.0, (fy - ty) / (waist_y - ty)))
            s = math.sin(u * math.pi * 0.5) ** 1.85
            return top_body_rx - (top_body_rx - waist_rx) * s
        else:
            v = max(0.0, min(1.0, (fy - waist_y) / (foot_cy - waist_y)))
            s = math.sin(v * math.pi * 0.5) ** 1.35
            return waist_rx + (foot_rx - waist_rx) * s

    # 1. Glazed blue clay goblet body (pinched blue waist + flared foot + clay foot band)
    body_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            inside = False
            cur_rx = foot_rx
            if ty <= fy <= foot_cy:
                cur_rx = body_rx_at(fy)
                if abs(fx - cx) <= cur_rx:
                    inside = True
            elif fy > foot_cy:
                cur_rx = foot_rx
                if ((fx - cx) / foot_rx) ** 2 + ((fy - foot_cy) / foot_ry) ** 2 <= 1.0:
                    inside = True

            if not inside:
                continue

            nx = (fx - cx) / max(1.0, cur_rx)
            # Determine blue shade from top-left cylindrical lighting
            if nx < -0.70:
                b_shade = 3
            elif nx < -0.26:
                b_shade = 4
            elif nx < 0.18:
                b_shade = 3
            elif nx < 0.56:
                b_shade = 2
            else:
                b_shade = 1

            # Extra specular glaze highlight on upper bowl and flared foot left crest
            if ty + 2.5 <= fy <= waist_y - 2.0 and -0.58 <= nx <= -0.32:
                b_shade = 5
            elif waist_y + 1.8 <= fy <= foot_cy - 0.5 and -0.56 <= nx <= -0.34:
                b_shade = 5

            # Slight shadow pinch right at the narrow waist crease
            if abs(fy - waist_y) < 1.1:
                b_shade = max(1, b_shade - 1)

            # Warm unglazed terracotta clay accent band near lower flared foot
            foot_curve_y = foot_cy + foot_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if foot_curve_y - 2.3 <= fy <= foot_curve_y - 1.2:
                c_shade = min(6, b_shade + 1)
                body_grid[y][x] = ("cedar", c_shade)
            else:
                body_grid[y][x] = ("blue", b_shade)

    stamp_material_layer(img, body_grid)

    # 2. Wide cream drumhead + stretched rawhide collar
    head_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            d_top = ((fx - cx) / head_rx) ** 2 + ((fy - ty) / head_ry) ** 2
            nx = (fx - cx) / head_rx
            in_skirt = False
            rim_front_y = ty
            if abs(nx) <= 1.0:
                rim_front_y = ty + head_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
                wave = 0.35 * math.cos((fx - cx) * 2.4)
                if ty <= fy <= rim_front_y + 1.85 + wave:
                    in_skirt = True

            if d_top <= 1.0 or in_skirt:
                if d_top <= 0.88 or fy <= rim_front_y - 0.35:
                    # Top flat cream skin surface (3/4 top plane)
                    light = -0.55 * nx - 0.65 * ((fy - ty) / head_ry)
                    if light > 0.24:
                        c_shade = 6
                    elif light > -0.22:
                        c_shade = 5
                    else:
                        c_shade = 4
                    # Subtle inner drumhead ring detail
                    if 0.22 <= d_top <= 0.38 and c_shade == 5:
                        c_shade = 4
                else:
                    # Vertical stretched collar lip around front rim
                    if nx < -0.35:
                        c_shade = 4
                    elif nx < 0.15:
                        c_shade = 3
                    elif nx < 0.55:
                        c_shade = 2
                    else:
                        c_shade = 1
                head_grid[y][x] = ("cream", c_shade)

    stamp_material_layer(img, head_grid)

    # 3. Cord tension lacing stitches under the stretched cream collar
    for x in range(int(math.floor(cx - head_rx + 2)), int(math.ceil(cx + head_rx - 1))):
        fx = x + 0.5
        nx = (fx - cx) / head_rx
        if abs(nx) < 0.82:
            rim_front_y = ty + head_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            ly = int(round(rim_front_y + 2.0))
            if (x % 2) == 0 and 0 <= ly < h:
                cur = img.getpixel((x, ly))
                if cur != PAL["blue"][0] and cur[3] == 255:
                    w_shade = 5 if nx < -0.2 else (4 if nx < 0.25 else 2)
                    put_px(img, x, ly, PAL["wood"][w_shade])


def make_caravan_goblet_drums():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadows for both drums
    draw_contact_shadow(img, 10.5, 25.4, 6.6, 2.3)
    draw_contact_shadow(img, 21.5, 29.0, 6.1, 2.1)

    # Tall back-left goblet drum
    draw_single_goblet_drum(
        img,
        cx=10.5,
        ty=7.2,
        head_rx=7.6,
        head_ry=3.9,
        waist_y=17.5,
        waist_rx=3.2,
        foot_cy=23.6,
        foot_rx=5.3,
        foot_ry=2.1,
    )

    # Subtle ambient occlusion shadow on back drum right flank before drawing front drum
    for y in range(12, 26):
        for x in range(13, 18):
            c = img.getpixel((x, y))
            if c in (PAL["blue"][2], PAL["blue"][3]):
                img.putpixel((x, y), PAL["blue"][1])

    # Shorter front-right goblet drum
    draw_single_goblet_drum(
        img,
        cx=21.5,
        ty=13.5,
        head_rx=6.8,
        head_ry=3.5,
        waist_y=22.0,
        waist_rx=2.9,
        foot_cy=27.3,
        foot_rx=4.8,
        foot_ry=1.9,
    )

    return img


def make_desert_bread_oven_pot(rng):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Soft opaque contact shadow under freestanding oven pot
    draw_contact_shadow(img, 15.5, 27.6, 12.2, 3.0)

    cx = 15.5
    ty = 8.8
    top_rx, top_ry = 11.0, 5.4
    by = 25.4
    base_rx, base_ry = 10.6, 3.5

    def pot_rx_at(fy):
        t = max(0.0, min(1.0, (fy - ty) / (by - ty)))
        return 11.0 + 2.15 * math.sin(math.pi * (t ** 0.85)) - 0.4 * t

    # 1. Terracotta oven pot body
    pot_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            d_top = ((fx - cx) / top_rx) ** 2 + ((fy - ty) / top_ry) ** 2
            in_body = False
            cur_rx = base_rx
            if d_top <= 1.0:
                in_body = True
                cur_rx = top_rx
            elif ty <= fy <= by:
                cur_rx = pot_rx_at(fy)
                if abs(fx - cx) <= cur_rx:
                    in_body = True
            elif fy > by:
                cur_rx = base_rx
                if ((fx - cx) / base_rx) ** 2 + ((fy - by) / base_ry) ** 2 <= 1.0:
                    in_body = True

            if not in_body:
                continue

            nx = (fx - cx) / max(1.0, cur_rx)
            top_front_lip = ty + top_ry * math.sqrt(max(0.0, 1.0 - min(1.0, ((fx - cx) / top_rx) ** 2)))

            if d_top <= 1.0:
                # Thick molded terracotta top rim plane
                rim_l = -0.60 * ((fx - cx) / top_rx) - 0.70 * ((fy - ty) / top_ry)
                if rim_l > 0.35:
                    shade = 6
                elif rim_l > 0.0:
                    shade = 5
                elif rim_l > -0.38:
                    shade = 4
                else:
                    shade = 3
            else:
                ny = (fy - 16.5) / 11.5
                light = -0.68 * nx - 0.32 * ny
                if light > 0.42:
                    shade = 5
                elif light > 0.08:
                    shade = 4
                elif light > -0.24:
                    shade = 3
                elif light > -0.54:
                    shade = 2
                else:
                    shade = 1

                # Sun-baked clay highlight on upper-left swell
                if 14.0 <= fy <= 17.8 and -0.60 <= nx <= -0.30:
                    shade = 6

                # Under-lip crease right below the broad pot rim
                if top_front_lip < fy <= top_front_lip + 1.15:
                    shade = max(1, shade - 1)

                # Molded horizontal terracotta coil rib across mid-belly
                rib_y = 15.8 + 3.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if -0.85 <= (fy - rib_y) < 0.05:
                    shade = min(6, shade + 1)
                elif 0.05 <= (fy - rib_y) <= 0.95:
                    shade = max(1, shade - 1)

                # Subtle weathered terracotta speckle
                roll = rng.random()
                if roll < 0.08:
                    shade = max(1, shade - 1)
                elif roll > 0.94 and nx < 0.2:
                    shade = min(6, shade + 1)

            pot_grid[y][x] = ("brick", shade)

    stamp_material_layer(img, pot_grid)

    # 2. Broad open mouth showing dark inner wall
    m_cx, m_cy = 15.5, 9.0
    m_rx, m_ry = 8.6, 4.2
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            d_m = ((fx - m_cx) / m_rx) ** 2 + ((fy - m_cy) / m_ry) ** 2
            if d_m <= 1.0:
                if d_m > 0.80:
                    if fy < m_cy + 0.3:
                        img.putpixel((x, y), PAL["brick"][0])
                    else:
                        nx = (fx - m_cx) / m_rx
                        img.putpixel((x, y), PAL["brick"][2 if nx < 0 else 1])
                else:
                    # Dark smoky inner oven wall with deep fire glow below
                    if fy > 11.4 and abs(fx - m_cx) < 4.5:
                        img.putpixel((x, y), PAL["orange"][1] if abs(fx - m_cx) < 2.2 else PAL["red"][1])
                    elif fy > 10.6:
                        img.putpixel((x, y), PAL["darkwood"][0])
                    elif fx > m_cx + 1.5 and fy < 9.5:
                        img.putpixel((x, y), PAL["darkwood"][2])
                    else:
                        img.putpixel((x, y), PAL["darkwood"][1])

    # 3. Two oval flatbreads slapped against the dark inner wall
    breads = [
        (11.8, 8.7, 3.1, 2.05, -0.22),
        (19.2, 8.9, 3.1, 2.05, 0.22),
    ]
    for bx, by_c, ba, bb, angle in breads:
        ca, sa = math.cos(angle), math.sin(angle)
        b_grid = [[None for _ in range(w)] for _ in range(h)]
        for y in range(h):
            fy = y + 0.5
            for x in range(w):
                fx = x + 0.5
                # Must stay neatly inside the dark open mouth
                d_m = ((fx - m_cx) / (m_rx - 0.5)) ** 2 + ((fy - m_cy) / (m_ry - 0.35)) ** 2
                if d_m > 1.0:
                    continue
                dx = fx - bx
                dy = fy - by_c
                rx_p = (dx * ca + dy * sa) / ba
                ry_p = (-dx * sa + dy * ca) / bb
                if rx_p * rx_p + ry_p * ry_p <= 1.0:
                    bl = -0.55 * rx_p - 0.65 * ry_p
                    if bl > 0.18:
                        c_sh = 6
                    elif bl > -0.25:
                        c_sh = 5
                    else:
                        c_sh = 4
                    b_grid[y][x] = ("cream", c_sh)

        stamp_material_layer(img, b_grid)

        # Baked golden blister dots on each flatbread interior
        cx_i, cy_i = int(round(bx - 0.5)), int(round(by_c - 0.5))
        if img.getpixel((cx_i, cy_i)) in (PAL["cream"][4], PAL["cream"][5], PAL["cream"][6]):
            put_px(img, cx_i, cy_i, PAL["cedar"][4])
        if img.getpixel((cx_i + 1, cy_i)) in (PAL["cream"][4], PAL["cream"][5], PAL["cream"][6]):
            put_px(img, cx_i + 1, cy_i, PAL["orange"][3])

    # 4. Low arched vent in front with terracotta arch collar and glowing embers
    vx, vy_arch, vy_bot = 15.5, 24.2, 27.6
    # Subtle smoke smudge above vent
    for sx in range(14, 18):
        if img.getpixel((sx, 20)) in (PAL["brick"][3], PAL["brick"][4]):
            put_px(img, sx, 20, PAL["brick"][2])

    for y in range(20, 29):
        fy = y + 0.5
        for x in range(11, 21):
            fx = x + 0.5
            # Outer raised clay arch frame vs inner vent opening
            if fy <= vy_arch:
                d_out = ((fx - vx) / 4.0) ** 2 + ((fy - vy_arch) / 3.6) ** 2
                d_in = ((fx - vx) / 2.6) ** 2 + ((fy - vy_arch) / 2.3) ** 2
            else:
                d_out = (abs(fx - vx) / 4.0) ** 2 if fy <= vy_bot + 0.8 else 2.0
                d_in = (abs(fx - vx) / 2.6) ** 2 if fy <= vy_bot else 2.0

            if d_in <= 1.0:
                if fy > 26.2:
                    if abs(fx - vx) < 1.1:
                        put_px(img, x, y, PAL["orange"][4])
                    elif abs(fx - vx) < 2.0:
                        put_px(img, x, y, PAL["orange"][2])
                    else:
                        put_px(img, x, y, PAL["red"][2])
                elif fy > 25.1:
                    put_px(img, x, y, PAL["red"][1])
                else:
                    put_px(img, x, y, PAL["darkwood"][0])
            elif d_out <= 1.0:
                # Arch lip outline and 3D bevel
                if d_in <= 1.48:
                    put_px(img, x, y, PAL["brick"][0])
                else:
                    fl = -0.65 * ((fx - vx) / 4.0) - 0.55 * ((fy - vy_arch) / 3.6)
                    if fl > 0.25:
                        put_px(img, x, y, PAL["brick"][5])
                    elif fl > -0.2:
                        put_px(img, x, y, PAL["brick"][4])
                    else:
                        put_px(img, x, y, PAL["brick"][2])

    return img


def cubic_bezier(p0, p1, p2, p3, t):
    mt = 1.0 - t
    x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def make_oasis_water_seller_pack():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Opaque ground contact shadow under flat standing base
    draw_contact_shadow(img, 18.0, 43.0, 11.2, 3.7)

    # 1. Long curved brass pouring spout + upper brace bar on the left
    spout_samples = []
    seg1 = ((9.8, 34.0), (4.0, 34.2), (3.0, 26.5), (4.0, 19.0))
    seg2 = ((4.0, 19.0), (4.9, 11.5), (4.5, 7.8), (2.0, 9.2))
    steps = 80
    for i in range(steps + 1):
        u = i / steps
        if u <= 0.5:
            pt = cubic_bezier(*seg1, u * 2.0)
        else:
            pt = cubic_bezier(*seg2, (u - 0.5) * 2.0)

        if u < 0.14:
            rad = 2.5 - (2.5 - 1.95) * (u / 0.14)
        elif u <= 0.88:
            rad = 1.95 - (1.95 - 1.65) * ((u - 0.14) / 0.74)
        else:
            rad = 1.65 + 0.25 * ((u - 0.88) / 0.12)
        spout_samples.append((pt[0], pt[1], rad, u))

    spout_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            best_norm = 999.0
            best_dx, best_dy, best_r = 0.0, 0.0, 1.0
            for sx, sy, sr, _ in spout_samples:
                dx = fx - sx
                dy = fy - sy
                nd = math.hypot(dx, dy) / sr
                if nd < best_norm:
                    best_norm = nd
                    best_dx, best_dy, best_r = dx, dy, sr

            # Reinforcing horizontal brass strut bar at y = 19.0
            if 4.0 <= fx <= 9.6:
                dy_bar = fy - 19.0
                nd_bar = abs(dy_bar) / 1.45
                if nd_bar < best_norm:
                    best_norm = nd_bar
                    best_dx, best_dy, best_r = 0.0, dy_bar, 1.45

            if best_norm <= 1.0:
                l_val = (-0.65 * best_dx - 0.65 * best_dy) / max(0.5, best_r)
                if l_val > 0.35:
                    sh = 5
                elif l_val > 0.02:
                    sh = 4
                elif l_val > -0.32:
                    sh = 3
                else:
                    sh = 2
                spout_grid[y][x] = ("yellow", sh)

    stamp_material_layer(img, spout_grid)

    # Ensure continuous gleaming brass core along the slender curved spout centerline
    for sx, sy, _, u in spout_samples:
        if 0.05 <= u <= 0.94:
            px_x, px_y = int(round(sx - 0.5)), int(round(sy - 0.5))
            if 0 <= px_x < w and 0 <= px_y < h:
                if img.getpixel((px_x, px_y)) == PAL["yellow"][0]:
                    # Only brighten if completely surrounded by spout pixels
                    n_ok = True
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = px_x + dx, px_y + dy
                        if not (0 <= nx < w and 0 <= ny < h) or img.getpixel((nx, ny))[3] == 0:
                            n_ok = False
                    if n_ok:
                        put_px(img, px_x, px_y, PAL["yellow"][4])

    # Dark pouring nozzle opening at spout tip
    put_px(img, 1, 9, PAL["darkwood"][0])

    # 2. Small brass side ring lug on the right side (x = 27..29, y = 20..24)
    lug_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(19, 26):
        fy = y + 0.5
        for x in range(26, 30):
            fx = x + 0.5
            d_lug = ((fx - 27.3) / 2.2) ** 2 + ((fy - 22.0) / 2.6) ** 2
            if d_lug <= 1.0:
                lug_grid[y][x] = ("yellow", 4 if fy < 21.8 else 2)
    stamp_material_layer(img, lug_grid)
    put_px(img, 28, 22, PAL["yellow"][0])

    # 3. Tall brass water tank body standing on its flat base
    cx = 18.0
    sh_y = 14.0
    tank_rx, sh_ry = 9.5, 4.6
    plinth_y = 39.2
    base_y = 41.2
    base_rx, base_ry = 9.8, 3.8

    tank_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            d_sh = ((fx - cx) / tank_rx) ** 2 + ((fy - sh_y) / sh_ry) ** 2
            in_tank = False
            cur_rx = tank_rx

            if d_sh <= 1.0:
                in_tank = True
            elif sh_y <= fy <= plinth_y and abs(fx - cx) <= tank_rx:
                in_tank = True
            elif plinth_y < fy <= base_y and abs(fx - cx) <= base_rx:
                in_tank = True
                cur_rx = base_rx
            elif fy > base_y:
                cur_rx = base_rx
                if ((fx - cx) / base_rx) ** 2 + ((fy - base_y) / base_ry) ** 2 <= 1.0:
                    in_tank = True

            if not in_tank:
                continue

            nx = (fx - cx) / cur_rx
            sh_front = sh_y + sh_ry * math.sqrt(max(0.0, 1.0 - min(1.0, ((fx - cx) / tank_rx) ** 2)))

            if d_sh <= 1.0:
                # 3/4 top brass shoulder plane
                tl = -0.58 * nx - 0.72 * ((fy - sh_y) / sh_ry)
                if tl > 0.32:
                    sh = 5
                elif tl > -0.05:
                    sh = 4
                elif tl > -0.42:
                    sh = 3
                else:
                    sh = 2
            else:
                # Cylindrical metallic brass reflection ramp across front face
                if nx < -0.76:
                    sh = 2
                elif nx < -0.56:
                    sh = 3
                elif nx < -0.24:
                    sh = 4
                elif nx < 0.18:
                    sh = 3
                elif nx < 0.54:
                    sh = 2
                elif nx < 0.80:
                    sh = 1
                else:
                    sh = 2

                # Specular vertical glint on upper-left cylinder
                if -0.46 <= nx <= -0.32 and sh_front + 1.0 <= fy <= 37.0:
                    sh = 5

                # Crisp shoulder rim bevel separating top plane from front wall
                if sh_front < fy <= sh_front + 1.0:
                    sh = min(5, sh + 1) if nx < 0.2 else max(1, sh - 1)

                # Embossed horizontal brass reinforcing bands + flat base plinth step
                for band_axis in (21.5, 32.5, 39.3):
                    b_curve = band_axis + 4.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    diff = fy - b_curve
                    if -0.85 <= diff < 0.05:
                        sh = min(5, sh + 1)
                    elif 0.05 <= diff <= 0.95:
                        sh = max(1, sh - 1)

            tank_grid[y][x] = ("yellow", sh)

    stamp_material_layer(img, tank_grid)

    # Raised brass flange collar where the curved spout joins the lower-left tank wall
    for y in range(32, 37):
        for x in range(8, 11):
            if x == 10 and 33 <= y <= 35:
                put_px(img, x, y, PAL["yellow"][1])
            elif x == 9 and 33 <= y <= 35:
                put_px(img, x, y, PAL["yellow"][4 if y < 35 else 3])

    # 4. Domed brass lid + finial seated atop the 3/4 top shoulder plane
    lid_cx, lid_cy = 18.0, 12.6
    lid_rx, lid_ry_down, lid_ry_up = 5.9, 2.8, 7.6
    lid_grid = [[None for _ in range(w)] for _ in range(h)]
    for y in range(h):
        fy = y + 0.5
        for x in range(w):
            fx = x + 0.5
            in_lid = False
            if fy <= lid_cy:
                d_dome = ((fx - lid_cx) / lid_rx) ** 2 + ((fy - lid_cy) / lid_ry_up) ** 2
                if d_dome <= 1.0:
                    in_lid = True
            else:
                d_base = ((fx - lid_cx) / lid_rx) ** 2 + ((fy - lid_cy) / lid_ry_down) ** 2
                if d_base <= 1.0:
                    in_lid = True

            # Round finial knob crowning the dome at (18.0, 3.8)
            d_knob = ((fx - 18.0) / 1.75) ** 2 + ((fy - 3.8) / 1.55) ** 2
            if d_knob <= 1.0:
                in_lid = True

            if in_lid:
                if d_knob <= 1.0:
                    kl = -0.6 * ((fx - 18.0) / 1.75) - 0.7 * ((fy - 3.8) / 1.55)
                    sh = 5 if kl > 0.1 else (4 if kl > -0.3 else 2)
                else:
                    nx_l = (fx - lid_cx) / lid_rx
                    ny_l = (fy - 10.0) / 6.0
                    dl = -0.62 * nx_l - 0.62 * ny_l
                    if dl > 0.42:
                        sh = 5
                    elif dl > 0.08:
                        sh = 4
                    elif dl > -0.26:
                        sh = 3
                    elif dl > -0.58:
                        sh = 2
                    else:
                        sh = 1
                lid_grid[y][x] = ("yellow", sh)

    stamp_material_layer(img, lid_grid)

    # Crisp brass collar highlight inside the dome's base seam
    for x in range(14, 23):
        fx = x + 0.5
        nx_l = (fx - lid_cx) / lid_rx
        if abs(nx_l) < 0.85:
            seam_y = int(round(lid_cy + lid_ry_down * math.sqrt(1.0 - nx_l * nx_l) - 1.0))
            if img.getpixel((x, seam_y)) != PAL["yellow"][0]:
                put_px(img, x, seam_y, PAL["yellow"][4 if nx_l < 0 else 2])

    # 5. Two blue shoulder straps running down the front of the brass tank
    strap_specs = [
        # (x_left, is_left_strap)
        (12, True),
        (20, False),
    ]
    for sx0, is_left in strap_specs:
        # Cast 1px right-side shadow onto the brass tank from top-left light
        shadow_x = sx0 + 4
        for y in range(16, 43):
            c = img.getpixel((shadow_x, y))
            if c in (PAL["yellow"][4], PAL["yellow"][5]):
                put_px(img, shadow_x, y, PAL["yellow"][2])
            elif c in (PAL["yellow"][2], PAL["yellow"][3]):
                put_px(img, shadow_x, y, PAL["yellow"][1])

        s_grid = [[None for _ in range(w)] for _ in range(h)]
        for y in range(15, 43):
            for dx in range(4):
                x = sx0 + dx
                # Woven blue strap shading (left strap catches stronger top-left light)
                if is_left:
                    sh = 4 if dx <= 1 else 3
                    if 16 <= y <= 19 and dx == 1:
                        sh = 5
                    elif (y % 3 == 0) and dx == 1:
                        sh = 5
                    elif y >= 39 and dx == 2:
                        sh = 2
                else:
                    sh = 3 if dx <= 1 else 2
                    if 16 <= y <= 19 and dx == 1:
                        sh = 4
                    elif (y % 3 == 0) and dx == 1:
                        sh = 4
                    elif y >= 39 and dx == 2:
                        sh = 1
                s_grid[y][x] = ("blue", sh)

        stamp_material_layer(img, s_grid)

        # Top & bottom brass anchor brackets + mid-strap brass adjustment buckle
        for anchor_y in (15, 42):
            put_px(img, sx0, anchor_y, PAL["yellow"][0])
            put_px(img, sx0 + 1, anchor_y, PAL["yellow"][5 if is_left else 4])
            put_px(img, sx0 + 2, anchor_y, PAL["yellow"][3 if is_left else 2])
            put_px(img, sx0 + 3, anchor_y, PAL["yellow"][0])

        # Mid-strap brass buckle at y = 28..29
        by0 = 28
        put_px(img, sx0, by0, PAL["yellow"][0])
        put_px(img, sx0 + 1, by0, PAL["yellow"][5 if is_left else 4])
        put_px(img, sx0 + 2, by0, PAL["yellow"][3])
        put_px(img, sx0 + 3, by0, PAL["yellow"][0])

        put_px(img, sx0, by0 + 1, PAL["yellow"][0])
        put_px(img, sx0 + 1, by0 + 1, PAL["blue"][2 if is_left else 1])
        put_px(img, sx0 + 2, by0 + 1, PAL["yellow"][2])
        put_px(img, sx0 + 3, by0 + 1, PAL["yellow"][0])

        # 1px shadow directly under buckle on the blue strap
        put_px(img, sx0 + 1, by0 + 2, PAL["blue"][2 if is_left else 1])
        put_px(img, sx0 + 2, by0 + 2, PAL["blue"][1])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(16034)

    # Optional sanity use of ImageDraw (non-antialiased pixel-art contract)
    _ = ImageDraw

    sprites = [
        ("fa-caravan-goblet-drums", 32, 32, make_caravan_goblet_drums()),
        ("fa-desert-bread-oven-pot", 32, 32, make_desert_bread_oven_pot(rng)),
        ("fa-oasis-water-seller-pack", 32, 48, make_oasis_water_seller_pack()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()