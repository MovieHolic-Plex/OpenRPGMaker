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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def fill_rect(draw, x0, y0, x1, y1, col):
    draw.rectangle([x0, y0, x1, y1], fill=col)


def h_span(px, w, h, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put_px(px, w, h, x, y, col)


def v_span(px, w, h, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put_px(px, w, h, x, y, col)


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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def shell_eval(px_x, px_y, cx=23.5, cy=18.5, x_scale=1.18):
    dx = (px_x - cx) / x_scale
    dy = cy - px_y
    if dy <= 0.0:
        return None
    r = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dx, dy))
    lobe_idx = int(math.floor((ang + 65.0) / 26.0))
    if lobe_idx < 0:
        lobe_idx = 0
    elif lobe_idx > 4:
        lobe_idx = 4
    lobe_center = (lobe_idx - 2) * 26.0
    u = (ang - lobe_center) / 13.0
    r_base = 14.5 + 1.85 * ((abs(ang) / 65.0) ** 2)
    bulge = 1.75 * max(0.0, 1.0 - u * u)
    r_lobe = r_base + bulge
    return r, ang, lobe_idx, u, r_lobe


def draw_fanback_settee():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    cream = PAL["cream"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Opaque floor contact shadow beneath apron and two curled feet
    h_span(px, w, h, 8, 39, 27, asphalt[0])
    h_span(px, w, h, 6, 41, 28, asphalt[1])
    h_span(px, w, h, 9, 38, 28, asphalt[0])
    h_span(px, w, h, 10, 37, 29, asphalt[1])
    # Shadow pads under left & right curled gilt feet
    h_span(px, w, h, 3, 9, 29, asphalt[0])
    h_span(px, w, h, 3, 9, 30, asphalt[1])
    h_span(px, w, h, 4, 8, 30, asphalt[0])
    h_span(px, w, h, 38, 44, 29, asphalt[0])
    h_span(px, w, h, 38, 44, 30, asphalt[1])
    h_span(px, w, h, 39, 43, 30, asphalt[0])

    # 2. Broad scallop-shell ivory backrest with 3/4 top rim + 5 deep blue upholstered lobes
    shell_mask = [[0] * h for _ in range(w)]  # 0=empty, 1=ivory shell, 2=blue lobe
    lobe_info = [[None] * h for _ in range(w)]

    for y in range(1, 16):
        for x in range(3, 45):
            m_front = shell_eval(x, y)
            m_top = shell_eval(x, y + 1.85)

            in_front_shell = False
            in_blue_lobe = False
            if m_front is not None:
                r, ang, l_idx, u, r_lobe = m_front
                if abs(ang) <= 65.5 and r <= r_lobe:
                    in_front_shell = True
                    if abs(ang) <= 63.5 and abs(u) <= 0.80 and 2.8 <= r <= (r_lobe - 1.25):
                        in_blue_lobe = True
                        lobe_info[x][y] = (r, ang, l_idx, u, r_lobe)

            in_top_rim = False
            if m_top is not None:
                rt, angt, _, _, r_lobet = m_top
                if abs(angt) <= 66.5 and rt <= r_lobet:
                    in_top_rim = True

            if in_blue_lobe:
                shell_mask[x][y] = 2
            elif in_front_shell or in_top_rim:
                shell_mask[x][y] = 1

    # Render ivory scallop-shell frame, 3/4 top thickness plane, and radial ribs
    for y in range(1, 16):
        for x in range(3, 45):
            if shell_mask[x][y] == 1:
                is_outer = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ny < 15 and (nx < 0 or nx >= w or ny < 0 or shell_mask[nx][ny] == 0):
                        is_outer = True
                        break
                if is_outer:
                    put_px(px, w, h, x, y, cream[0])
                else:
                    # 3/4 top thickness plane vs inner carved ribs
                    above_lobe = (y + 1 < 16 and shell_mask[x][y + 1] == 2) or (y + 2 < 16 and shell_mask[x][y + 2] == 2)
                    if above_lobe or y <= 5:
                        # Top plane of scallop crest, lit from top-left
                        if x < 22:
                            col = cream[6] if (x + y) % 5 != 0 else cream[5]
                        elif x < 33:
                            col = cream[5]
                        else:
                            col = cream[4]
                    else:
                        # Radial ribs between blue lobes and outer shell cheeks
                        left_is_lobe = x > 0 and shell_mask[x - 1][y] == 2
                        if left_is_lobe:
                            col = cream[3]
                        elif x < 24:
                            col = cream[5]
                        else:
                            col = cream[3] if x > 36 else cream[4]
                    put_px(px, w, h, x, y, col)

    # Render 5 deep blue upholstered lobes with pillowed volume and tufting
    tuft_centers = []
    for idx in range(5):
        ang_c = math.radians((idx - 2) * 26.0)
        r_c = 10.2 + 0.5 * abs(idx - 2)
        tx = int(round(23.5 + 1.18 * r_c * math.sin(ang_c)))
        ty = int(round(18.5 - r_c * math.cos(ang_c)))
        tuft_centers.append((tx, ty))

    for y in range(2, 16):
        for x in range(4, 44):
            if shell_mask[x][y] == 2:
                r, ang, l_idx, u, r_lobe = lobe_info[x][y]
                border_ivory = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)):
                    if shell_mask[nx][ny] != 2:
                        border_ivory = True
                        break
                if border_ivory or y >= 14:
                    put_px(px, w, h, x, y, blue[0])
                else:
                    rn = (r - 3.0) / max(1.0, (r_lobe - 1.25 - 3.0))
                    # Top-left directional pillow shading per individual lobe
                    light = (0.35 - u) * 0.65 + (rn - 0.45) * 0.85 - ((x - 23.5) / 48.0) * 0.25
                    if light > 0.48 and -0.48 <= u <= 0.12 and 0.58 <= rn <= 0.86:
                        col = blue[5]
                    elif light > 0.22:
                        col = blue[4]
                    elif light > -0.08:
                        col = blue[3]
                    elif light > -0.34:
                        col = blue[2]
                    else:
                        col = blue[1]
                    put_px(px, w, h, x, y, col)

    # Tuft dimples in each of the 5 blue lobes
    for tx, ty in tuft_centers:
        if shell_mask[tx][ty] == 2:
            put_px(px, w, h, tx, ty, blue[0])
            if shell_mask[tx + 1][ty + 1] == 2:
                put_px(px, w, h, tx + 1, ty + 1, blue[4])

    # 3. Straight ivory settee seat (clear 3/4 horizontal top plane y=14..20)
    h_span(px, w, h, 8, 39, 14, cream[1])
    for y in range(15, 20):
        for x in range(8, 40):
            if y == 15:
                col = cream[4] if x < 28 else cream[3]
            elif y in (16, 17):
                if 10 <= x <= 23:
                    col = cream[6]
                elif x <= 32:
                    col = cream[5]
                else:
                    col = cream[4]
            else:
                col = cream[5] if x <= 29 else cream[4]
            put_px(px, w, h, x, y, col)

    # Subtle upholstered ivory seat piping & cushion tuft marks
    for tx in (14, 21, 27, 33):
        put_px(px, w, h, tx, 17, cream[3])
        put_px(px, w, h, tx + 1, 18, cream[6] if tx < 28 else cream[5])
    # Seat cushion front rounded bullnose highlight (y=20)
    h_span(px, w, h, 8, 28, 20, cream[6])
    h_span(px, w, h, 29, 39, 20, cream[5])

    # 4. Front face of straight ivory settee (cushion front + carved ivory rail/apron y=21..26)
    h_span(px, w, h, 8, 26, 21, cream[4])
    h_span(px, w, h, 27, 39, 21, cream[3])
    h_span(px, w, h, 5, 42, 22, cream[1])
    h_span(px, w, h, 6, 22, 22, cream[2])

    # Carved straight ivory apron (y=23..26)
    fill_rect(draw, 5, 23, 42, 25, cream[3])
    fill_rect(draw, 5, 23, 21, 25, cream[4])
    fill_rect(draw, 32, 23, 42, 25, cream[2])
    v_span(px, w, h, 4, 22, 25, cream[0])
    v_span(px, w, h, 43, 22, 25, cream[0])
    h_span(px, w, h, 8, 39, 26, cream[0])

    # Three recessed carved ivory molding panels on front rail
    for px0, px1 in ((9, 16), (19, 28), (31, 38)):
        h_span(px, w, h, px0, px1, 23, cream[1] if px0 > 20 else cream[2])
        h_span(px, w, h, px0, px1, 24, cream[5] if px0 < 25 else cream[4])
        put_px(px, w, h, px0, 24, cream[2])

    # 5. Straight ivory armrests (3/4 top planes y=12..16 + front faces y=17..23)
    # Left armrest (x=3..7)
    h_span(px, w, h, 4, 7, 12, cream[0])
    for y in range(13, 16):
        put_px(px, w, h, 3, y, cream[0])
        put_px(px, w, h, 4, y, cream[6])
        put_px(px, w, h, 5, y, cream[6])
        put_px(px, w, h, 6, y, cream[5])
        put_px(px, w, h, 7, y, cream[1])
        put_px(px, w, h, 8, y + 2, cream[3])  # soft cast shadow onto seat left edge
    # Left arm front bolster face
    put_px(px, w, h, 3, 16, cream[0])
    h_span(px, w, h, 4, 6, 16, cream[6])
    put_px(px, w, h, 7, 16, cream[0])
    for y in range(17, 23):
        put_px(px, w, h, 3, y, cream[0])
        put_px(px, w, h, 4, y, cream[5])
        put_px(px, w, h, 5, y, cream[4])
        put_px(px, w, h, 6, y, cream[3])
        put_px(px, w, h, 7, y, cream[0] if y <= 21 else cream[2])
    put_px(px, w, h, 5, 18, cream[2])
    put_px(px, w, h, 5, 17, cream[6])

    # Right armrest (x=40..44)
    h_span(px, w, h, 40, 43, 12, cream[0])
    for y in range(13, 16):
        put_px(px, w, h, 40, y, cream[0])
        put_px(px, w, h, 41, y, cream[5])
        put_px(px, w, h, 42, y, cream[5])
        put_px(px, w, h, 43, y, cream[4])
        put_px(px, w, h, 44, y, cream[0])
    put_px(px, w, h, 40, 16, cream[0])
    h_span(px, w, h, 41, 42, 16, cream[5])
    put_px(px, w, h, 43, 16, cream[4])
    put_px(px, w, h, 44, 16, cream[0])
    for y in range(17, 23):
        put_px(px, w, h, 40, y, cream[0] if y <= 21 else cream[2])
        put_px(px, w, h, 41, y, cream[4])
        put_px(px, w, h, 42, y, cream[3])
        put_px(px, w, h, 43, y, cream[2])
        put_px(px, w, h, 44, y, cream[0])
    put_px(px, w, h, 42, 18, cream[1])
    put_px(px, w, h, 42, 17, cream[5])

    # 6. Two curled gilt feet (left x=3..9, right x=38..44, y=24..30)
    left_foot = [
        "..04530",
        ".045320",
        "0450320",
        "0532430",
        "0425420",
        ".03320.",
        "..000..",
    ]
    for dy, row in enumerate(left_foot):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(px, w, h, 3 + dx, 24 + dy, yellow[int(ch)])

    right_foot = [
        "04320..",
        "043210.",
        "0320420",
        "0342320",
        "0234210",
        ".02210.",
        "..000..",
    ]
    for dy, row in enumerate(right_foot):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(px, w, h, 38 + dx, 24 + dy, yellow[int(ch)])

    return img


def draw_polo_mallet(px, w, h, head_x, head_y, shaft_x, bottom_y):
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]

    # Vertical cane shaft (4 px wide: x..x+3) from below crosshead down into rack well
    for y in range(head_y + 6, bottom_y + 1):
        if y == head_y + 6:
            # Brass/wood neck collar right below crosshead
            cols = (wood[0], yellow[4], yellow[2], wood[0])
        elif y >= bottom_y - 5:
            # Wrapped dark leather grip down inside the rack
            if y % 2 == 0:
                cols = (darkwood[0], darkwood[5], darkwood[3], darkwood[0])
            else:
                cols = (darkwood[0], darkwood[4], darkwood[2], darkwood[0])
        elif (y - head_y) % 6 == 0:
            # Cane/bamboo node ring
            cols = (cedar[0], cedar[4], cedar[2], cedar[0])
        else:
            cols = (cedar[0], cedar[6] if y < head_y + 14 else cedar[5], cedar[3], cedar[0])
        for dx in range(4):
            put_px(px, w, h, shaft_x + dx, y, cols[dx])

    # Broad hardwood cylindrical crosshead (12 px wide x 6 px tall) in 3/4 top-down view
    # Rows 1..2 = visible top plane with cane tenon; dx=1..2 = 3/4 left circular end-grain; Rows 3..4 = front face
    head_w = 12
    tenon_l = shaft_x - head_x + 1
    tenon_r = shaft_x - head_x + 2

    for dx in range(1, head_w - 1):
        put_px(px, w, h, head_x + dx, head_y, wood[0])
        put_px(px, w, h, head_x + dx, head_y + 5, wood[0])

    for dy in range(1, 5):
        put_px(px, w, h, head_x, head_y + dy, wood[0])
        put_px(px, w, h, head_x + head_w - 1, head_y + dy, wood[0])

    for dx in range(1, head_w - 1):
        # Row 1: upper 3/4 top plane
        if dx in (tenon_l, tenon_r):
            c1 = cedar[6] if dx == tenon_l else cedar[4]
        elif dx <= 5:
            c1 = floorwood[5]
        elif dx <= 9:
            c1 = floorwood[4]
        else:
            c1 = floorwood[3]
        put_px(px, w, h, head_x + dx, head_y + 1, c1)

        # Row 2: front ridge of 3/4 top plane
        if dx == 1:
            c2 = floorwood[5]
        elif dx == 2:
            c2 = floorwood[3]  # subtle 3/4 end-cap rim bevel
        elif dx <= 7:
            c2 = floorwood[5]
        elif dx <= 9:
            c2 = floorwood[4]
        else:
            c2 = wood[4]
        put_px(px, w, h, head_x + dx, head_y + 2, c2)

        # Row 3: upper front cylinder face
        if dx == 1:
            c3 = floorwood[4]  # lit 3/4 circular end-grain
        elif dx == 2:
            c3 = wood[2]       # end-cap ring crease
        elif dx in (tenon_l, tenon_r):
            c3 = yellow[4] if dx == tenon_l else yellow[2]  # central brass binding band
        elif dx <= 7:
            c3 = floorwood[3]
        else:
            c3 = wood[4]
        put_px(px, w, h, head_x + dx, head_y + 3, c3)

        # Row 4: lower shaded cylinder roll
        if dx == 1:
            c4 = wood[3]
        elif dx == 2:
            c4 = wood[1]
        elif dx in (tenon_l, tenon_r):
            c4 = yellow[2] if dx == tenon_l else yellow[1]
        elif dx <= 7:
            c4 = wood[3]
        else:
            c4 = wood[2]
        put_px(px, w, h, head_x + dx, head_y + 4, c4)


def draw_polo_mallet_rack():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    red = PAL["red"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under squat red rack
    h_span(px, w, h, 3, 28, 44, asphalt[0])
    h_span(px, w, h, 2, 29, 45, asphalt[1])
    h_span(px, w, h, 4, 27, 45, asphalt[0])
    h_span(px, w, h, 4, 9, 46, asphalt[1])
    h_span(px, w, h, 22, 27, 46, asphalt[1])

    # 2. Rear portion of squat red rack (back top rail y=25..29 + deep rack well y=29..35)
    h_span(px, w, h, 4, 27, 25, red[0])
    # 3/4 top plane of back rack rail
    h_span(px, w, h, 4, 18, 26, red[5])
    h_span(px, w, h, 19, 27, 26, red[4])
    h_span(px, w, h, 4, 19, 27, red[4])
    h_span(px, w, h, 20, 27, 27, red[3])
    # Front bevel & shadow of back rail
    h_span(px, w, h, 5, 26, 28, red[2])
    h_span(px, w, h, 5, 26, 29, maple[1])

    # Deep interior well where mallet handles stand
    fill_rect(draw, 5, 30, 26, 35, maple[1])
    fill_rect(draw, 6, 31, 15, 34, red[1])

    # Squat red side cheeks (rear upright blocks x=3..5 and x=26..28, y=26..34)
    for y in range(26, 35):
        put_px(px, w, h, 3, y, red[0])
        put_px(px, w, h, 4, y, red[5] if y <= 28 else red[4])
        put_px(px, w, h, 5, y, red[3] if y > 28 else red[4])

        put_px(px, w, h, 26, y, red[3] if y <= 28 else red[2])
        put_px(px, w, h, 27, y, red[3] if y <= 27 else red[1])
        put_px(px, w, h, 28, y, red[0])

    # Notched slot outlines on back rail around the 3 shaft positions
    for sx in (6, 14, 22):
        put_px(px, w, h, sx - 1, 27, red[2])
        put_px(px, w, h, sx + 4, 27, red[2])

    # 3. Three wooden polo mallets standing head-up with staggered broad crossheads
    # Middle mallet (tallest): head x=10..21, y=2..7, shaft x=14..17
    draw_polo_mallet(px, w, h, head_x=10, head_y=2, shaft_x=14, bottom_y=35)
    # Left mallet (mid height): head x=1..12, y=9..14, shaft x=6..9
    draw_polo_mallet(px, w, h, head_x=1, head_y=9, shaft_x=6, bottom_y=35)
    # Right mallet (lower staggered height): head x=19..30, y=14..19, shaft x=22..25
    draw_polo_mallet(px, w, h, head_x=19, head_y=14, shaft_x=22, bottom_y=35)

    # 4. Front portion of squat red rack (middle divider + 3/4 front trough + front skirt)
    # Middle divider rail passing in front of the 3 mallet shafts (y=34..35)
    h_span(px, w, h, 3, 28, 34, red[0])
    h_span(px, w, h, 4, 19, 34, red[5])
    h_span(px, w, h, 20, 27, 34, red[4])
    h_span(px, w, h, 4, 18, 35, red[4])
    h_span(px, w, h, 19, 27, 35, red[3])

    # Projecting front trough side rims (x=2..5 and x=26..29, y=35..39)
    put_px(px, w, h, 3, 35, red[0])
    put_px(px, w, h, 28, 35, red[0])
    for y in range(36, 40):
        put_px(px, w, h, 2, y, red[0])
        put_px(px, w, h, 3, y, red[5])
        put_px(px, w, h, 4, y, red[4])
        put_px(px, w, h, 5, y, red[2])

        put_px(px, w, h, 26, y, red[3])
        put_px(px, w, h, 27, y, red[4])
        put_px(px, w, h, 28, y, red[3])
        put_px(px, w, h, 29, y, red[0])

    # Recessed concave trough bed (x=6..25, y=36..38)
    h_span(px, w, h, 6, 25, 36, maple[0])
    h_span(px, w, h, 6, 17, 37, maple[1])
    h_span(px, w, h, 18, 25, 37, red[1])
    h_span(px, w, h, 6, 18, 38, red[2])
    h_span(px, w, h, 19, 25, 38, red[1])

    # Front lip 3/4 top rim of trough (y=39)
    put_px(px, w, h, 2, 39, red[0])
    h_span(px, w, h, 3, 19, 39, red[5])
    h_span(px, w, h, 20, 28, 39, red[4])
    put_px(px, w, h, 29, 39, red[0])

    # Squat red front vertical face & bracket feet (y=40..44)
    for y in range(40, 44):
        put_px(px, w, h, 2, y, red[0])
        put_px(px, w, h, 29, y, red[0])
        for x in range(3, 29):
            if y == 40:
                col = red[4] if x < 14 else (red[3] if x < 23 else red[2])
            elif y in (41, 42) and 6 <= x <= 25:
                # Recessed horizontal panel on front face
                if y == 41 or x == 6:
                    col = red[1]
                else:
                    col = red[3] if x < 19 else red[2]
            else:
                col = red[3] if x < 13 else (red[2] if x < 23 else red[1])
            put_px(px, w, h, x, y, col)

    # Bottom arch cutout & squat corner bracket feet (y=43..44)
    h_span(px, w, h, 9, 22, 43, red[0])
    for x in range(3, 9):
        put_px(px, w, h, x, 43, red[3] if x < 7 else red[2])
        put_px(px, w, h, x, 44, red[0])
    put_px(px, w, h, 2, 44, red[0])
    for x in range(23, 29):
        put_px(px, w, h, x, 43, red[2] if x < 26 else red[1])
        put_px(px, w, h, x, 44, red[0])
    put_px(px, w, h, 29, 44, red[0])

    # 5. Single cream polo ball resting in the front trough (x=13..18, y=33..38)
    # Cast shadow of ball inside trough to bottom-right
    put_px(px, w, h, 19, 36, maple[0])
    put_px(px, w, h, 19, 37, red[0])
    put_px(px, w, h, 20, 37, maple[1])
    put_px(px, w, h, 19, 38, red[0])

    ball_rows = [
        ".0000.",
        "065420",
        "055430",
        "044320",
        "032210",
        ".0000.",
    ]
    for dy, row in enumerate(ball_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(px, w, h, 13 + dx, 33 + dy, cream[int(ch)])

    return img


def draw_trumpet_case():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under open case
    h_span(px, w, h, 3, 44, 29, asphalt[0])
    put_px(px, w, h, 2, 29, asphalt[1])
    put_px(px, w, h, 45, 29, asphalt[1])
    h_span(px, w, h, 4, 43, 30, asphalt[1])
    h_span(px, w, h, 7, 40, 30, asphalt[0])

    # 2. Open hinged blue-lined lid standing at the back (y=1..7, x=3..44)
    h_span(px, w, h, 4, 43, 1, wood[0])
    h_span(px, w, h, 6, 28, 2, wood[5])
    h_span(px, w, h, 29, 41, 2, wood[4])
    # Brass corner caps on open lid
    for lx in (3, 4, 5):
        put_px(px, w, h, lx, 1 if lx > 3 else 2, yellow[0])
        put_px(px, w, h, lx, 2 if lx > 3 else 3, yellow[5] if lx == 4 else yellow[4])
    for rx in (42, 43, 44):
        put_px(px, w, h, rx, 1 if rx < 44 else 2, yellow[0])
        put_px(px, w, h, rx, 2 if rx < 44 else 3, yellow[4] if rx == 42 else yellow[3])

    for y in range(3, 8):
        put_px(px, w, h, 3, y, wood[0])
        put_px(px, w, h, 4, y, wood[4])
        put_px(px, w, h, 43, y, wood[2])
        put_px(px, w, h, 44, y, wood[0])
        for x in range(5, 43):
            if y == 3:
                col = navy[0]
            elif y == 7:
                col = blue[0]
            else:
                # Quilted royal-blue velvet lid lining
                if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                    col = blue[1]
                elif y == 4 and x < 30:
                    col = blue[3]
                else:
                    col = blue[2]
            put_px(px, w, h, x, y, col)

    # 3. Main open lower case tray (clear 3/4 top plane y=8..22, x=2..45)
    # Back wooden wall top rim (y=8)
    put_px(px, w, h, 2, 8, yellow[0])
    h_span(px, w, h, 3, 28, 8, wood[4])
    h_span(px, w, h, 29, 44, 8, wood[3])
    put_px(px, w, h, 45, 8, yellow[0])

    # Brass hinges joining lid and lower tray (x=11..13, x=34..36, y=7..8)
    for hx in (11, 34):
        put_px(px, w, h, hx, 7, yellow[0])
        put_px(px, w, h, hx + 1, 7, yellow[4])
        put_px(px, w, h, hx + 2, 7, yellow[2])
        put_px(px, w, h, hx, 8, yellow[3])
        put_px(px, w, h, hx + 1, 8, yellow[5])
        put_px(px, w, h, hx + 2, 8, yellow[1])

    # Left & right wooden tray side walls (y=9..21)
    for y in range(9, 22):
        put_px(px, w, h, 2, y, wood[0])
        put_px(px, w, h, 3, y, wood[5])
        put_px(px, w, h, 44, y, wood[3])
        put_px(px, w, h, 45, y, wood[0])

    # Brass top corner brackets of tray
    for cy in (8, 9, 21, 22):
        put_px(px, w, h, 2, cy, yellow[0])
        put_px(px, w, h, 3, cy, yellow[5])
        put_px(px, w, h, 4, 8 if cy < 15 else 22, yellow[4])
        put_px(px, w, h, 44, cy, yellow[4])
        put_px(px, w, h, 45, cy, yellow[0])
        put_px(px, w, h, 43, 8 if cy < 15 else 22, yellow[3])

    # Deep blue velvet tray interior (x=4..43, y=9..21)
    for y in range(9, 22):
        for x in range(4, 44):
            if y == 9 or x == 4:
                col = navy[0] if (y == 9 and x < 38) else blue[0]
            elif x == 43:
                col = blue[3]  # inner right velvet wall catching top-left light
            elif y == 21:
                col = blue[1]
            elif y == 14 and 15 <= x <= 32:
                # Plush blue velvet divider ridge between the two nested trumpets
                col = blue[4] if x <= 25 else blue[3]
            elif y == 15 and 15 <= x <= 32:
                col = blue[3] if x <= 23 else blue[2]
            elif y == 16 and 16 <= x <= 31:
                col = blue[1]
            elif (y <= 12 and x >= 35) or (y >= 18 and x <= 12):
                # Plush blue velvet corner cushions beside the two golden bells
                col = blue[3] if (x + y) % 3 != 0 else blue[2]
            else:
                col = blue[2]
            put_px(px, w, h, x, y, col)

    # Extra sheen on visible blue velvet corner pads so blue lining reads vividly
    h_span(px, w, h, 36, 41, 10, blue[4])
    h_span(px, w, h, 37, 40, 11, blue[3])
    h_span(px, w, h, 6, 11, 19, blue[3])
    h_span(px, w, h, 7, 10, 20, blue[4])

    # 4. Two straight heralds' trumpets nested in opposite directions
    # TRUMPET 1 (Upper lane): Broad golden bell at LEFT end (x=5..14, y=9..17), straight tube -> right mouthpiece (x=32..34)
    left_bell = {
        5:  (10, "0111110"),
        6:  (9,  "050111030"),
        7:  (9,  "054332210"),
        8:  (9,  "054433210"),
        9:  (10, "0543310"),
        10: (10, "0543210"),
        11: (10, "054310"),
        12: (10, "054210"),
        13: (10, "05310"),
        14: (10, "05310"),
    }
    for bx, (by0, col_str) in left_bell.items():
        for dy, ch in enumerate(col_str):
            put_px(px, w, h, bx, by0 + dy, yellow[int(ch)])

    # Straight tube of Trumpet 1 (x=15..31, y=10..13)
    for x in range(15, 32):
        put_px(px, w, h, x, 10, yellow[0])
        put_px(px, w, h, x, 11, yellow[5] if x <= 25 else yellow[4])
        put_px(px, w, h, x, 12, yellow[3])
        put_px(px, w, h, x, 13, yellow[0])
    # Central decorative boss/ferrule on Trumpet 1 (x=23..24)
    for bx in (23, 24):
        put_px(px, w, h, bx, 9, yellow[0])
        put_px(px, w, h, bx, 10, yellow[5])
        put_px(px, w, h, bx, 11, yellow[4])
        put_px(px, w, h, bx, 12, yellow[3])
        put_px(px, w, h, bx, 13, yellow[1])
        put_px(px, w, h, bx, 14, yellow[0])
    # Right mouthpiece of Trumpet 1 (x=32..34)
    put_px(px, w, h, 32, 10, yellow[0])
    put_px(px, w, h, 32, 11, yellow[4])
    put_px(px, w, h, 32, 12, yellow[2])
    put_px(px, w, h, 32, 13, yellow[0])
    for dy, ch in enumerate("054310"):
        put_px(px, w, h, 33, 9 + dy, yellow[int(ch)])
    v_span(px, w, h, 34, 10, 13, yellow[0])

    # TRUMPET 2 (Lower lane): Left mouthpiece (x=13..15) -> straight tube -> Broad golden bell at RIGHT end (x=33..42, y=13..21)
    v_span(px, w, h, 13, 17, 20, yellow[0])
    for dy, ch in enumerate("054310"):
        put_px(px, w, h, 14, 16 + dy, yellow[int(ch)])
    put_px(px, w, h, 15, 17, yellow[0])
    put_px(px, w, h, 15, 18, yellow[4])
    put_px(px, w, h, 15, 19, yellow[2])
    put_px(px, w, h, 15, 20, yellow[0])

    # Straight tube of Trumpet 2 (x=16..32, y=17..20)
    for x in range(16, 33):
        put_px(px, w, h, x, 17, yellow[0])
        put_px(px, w, h, x, 18, yellow[5] if x <= 25 else yellow[4])
        put_px(px, w, h, x, 19, yellow[3])
        put_px(px, w, h, x, 20, yellow[0])
    # Central decorative boss/ferrule on Trumpet 2 (x=23..24)
    for bx in (23, 24):
        put_px(px, w, h, bx, 16, yellow[0])
        put_px(px, w, h, bx, 17, yellow[5])
        put_px(px, w, h, bx, 18, yellow[4])
        put_px(px, w, h, bx, 19, yellow[3])
        put_px(px, w, h, bx, 20, yellow[1])
        put_px(px, w, h, bx, 21, yellow[0])

    # Broad right golden bell filling right end of case (x=33..42, y=13..21)
    right_bell = {
        33: (17, "05310"),
        34: (17, "05310"),
        35: (16, "054210"),
        36: (16, "054310"),
        37: (15, "0543210"),
        38: (15, "0543310"),
        39: (13, "054433210"),
        40: (13, "054332210"),
        41: (13, "050111030"),
        42: (14, "0111110"),
    }
    for bx, (by0, col_str) in right_bell.items():
        for dy, ch in enumerate(col_str):
            put_px(px, w, h, bx, by0 + dy, yellow[int(ch)])

    # 5. Front wooden rim top plane (y=22) + front vertical mahogany & brass case face (y=23..28)
    h_span(px, w, h, 5, 29, 22, wood[5])
    h_span(px, w, h, 30, 42, 22, wood[4])

    for y in range(23, 28):
        for x in range(5, 43):
            if y == 23:
                col = wood[2] if x > 28 else wood[3]
            elif y == 27:
                col = darkwood[2] if x > 30 else wood[2]
            else:
                if (x + y * 3) % 11 == 0:
                    col = wood[5] if x < 24 else wood[4]
                else:
                    col = wood[4] if x < 18 else (wood[3] if x < 33 else wood[2])
            put_px(px, w, h, x, y, col)
    h_span(px, w, h, 5, 42, 28, wood[0])

    # Golden brass corner bindings on front face (x=2..4 and x=43..45, y=23..28)
    for y in range(23, 28):
        put_px(px, w, h, 2, y, yellow[0])
        put_px(px, w, h, 3, y, yellow[4] if y < 26 else yellow[3])
        put_px(px, w, h, 4, y, yellow[3] if y < 26 else yellow[2])

        put_px(px, w, h, 43, y, yellow[3] if y < 25 else yellow[2])
        put_px(px, w, h, 44, y, yellow[2] if y < 26 else yellow[1])
        put_px(px, w, h, 45, y, yellow[0])
    h_span(px, w, h, 2, 4, 28, yellow[0])
    h_span(px, w, h, 43, 45, 28, yellow[0])

    # Two golden clasps (x=12..14 and x=33..35) + center brass lock escutcheon (x=22..25)
    for lx in (12, 33):
        h_span(px, w, h, lx, lx + 2, 22, yellow[5])
        for y in range(23, 26):
            put_px(px, w, h, lx, y, yellow[0])
            put_px(px, w, h, lx + 1, y, yellow[4] if y == 23 else yellow[3])
            put_px(px, w, h, lx + 2, y, yellow[0])
        h_span(px, w, h, lx, lx + 2, 26, yellow[0])

    fill_rect(draw, 22, 23, 25, 26, yellow[3])
    h_span(px, w, h, 22, 25, 23, yellow[4])
    v_span(px, w, h, 21, 23, 26, yellow[0])
    v_span(px, w, h, 26, 23, 26, yellow[0])
    h_span(px, w, h, 22, 25, 27, yellow[0])
    put_px(px, w, h, 23, 25, yellow[0])
    put_px(px, w, h, 24, 25, yellow[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-fanback-settee", (48, 32), draw_fanback_settee()),
        ("fa-court-polo-mallet-rack", (32, 48), draw_polo_mallet_rack()),
        ("fa-royal-fanfare-trumpet-case", (48, 32), draw_trumpet_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()