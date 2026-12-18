import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def is_edge(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def draw_contact_shadow(img, cx, cy, rx, ry):
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                if d > 0.62:
                    put(img, x, y, PAL["asphalt"][1])
                else:
                    put(img, x, y, PAL["asphalt"][0])


def make_salvaged_bathtub_bass():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under overturned tub
    draw_contact_shadow(img, 15.5, 43.3, 13.8, 2.7)

    # Build frustum mask for overturned tin washtub (3/4 top-down)
    tub_mask = set()
    top_mask = set()
    cx = 15.5
    top_cy, top_rx, top_ry = 29.8, 9.6, 3.6
    bot_cy, bot_rx, bot_ry = 40.4, 12.6, 4.3

    for y in range(24, 46):
        for x in range(1, 31):
            # Check top flat plane (upturned tub bottom)
            dt = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
            if dt <= 1.0:
                top_mask.add((x, y))
                tub_mask.add((x, y))
                continue
            # Check frustum slices between top and bottom
            for s in range(0, 45):
                t = s / 44.0
                scy = top_cy + t * (bot_cy - top_cy)
                srx = top_rx + t * (bot_rx - top_rx)
                sry = top_ry + t * (bot_ry - top_ry)
                if ((x - cx) / srx) ** 2 + ((y - scy) / sry) ** 2 <= 1.0:
                    tub_mask.add((x, y))
                    break

    # Draw side drop handles on lower tub sides
    for hx, hy in [(2, 37), (2, 38), (2, 39), (3, 39), (29, 37), (29, 38), (29, 39), (28, 39)]:
        put(img, hx, hy, PAL["steel"][0])
    put(img, 2, 37, PAL["steel"][4])
    put(img, 29, 37, PAL["steel"][2])

    # Render tub body (broad ribbed front + streak of red hull paint + 3/4 top plane)
    for (x, y) in sorted(tub_mask):
        if is_edge(tub_mask, x, y):
            put(img, x, y, PAL["steel"][0])
            continue

        if (x, y) in top_mask:
            dt = math.sqrt(((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2)
            nx = (x - cx) / top_rx
            ny = (y - top_cy) / top_ry
            # Rolled rim edge & recessed inner groove on top face
            if dt > 0.84:
                shade = 6 if (nx < 0.15 and ny > -0.2) else (5 if nx < 0.4 else 3)
            elif dt > 0.70:
                shade = 2 if nx < 0.2 else 1
            elif 0.42 < dt < 0.54:
                shade = 5 if (nx + ny < 0.1) else 2
            else:
                shade = 5 if (nx + ny < -0.25) else (4 if nx < 0.35 else 3)
            put(img, x, y, PAL["steel"][shade])
        else:
            # Front/side flared wall below top plane
            # Approximate local horizontal position and distance below front top rim
            approx_rx = 11.2
            nx = clamp((x - cx) / approx_rx, -1.0, 1.0)
            front_top_y = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - clamp((x - cx) / top_rx, -1.0, 1.0) ** 2))
            y_rel = y - front_top_y

            # Base cylindrical steel lighting (top-left light source)
            if nx < -0.62:
                base = 3
            elif nx < -0.18:
                base = 5
            elif nx < 0.22:
                base = 4
            elif nx < 0.58:
                base = 3
            else:
                base = 2 if nx < 0.82 else 1

            # Corrugated horizontal ribs + subtle vertical stiffening ribs
            yi = int(round(y_rel))
            rib_delta = 0
            if yi in (1,):
                rib_delta = -1  # shadow right under top rolled lip
            elif yi in (3, 6, 9):
                rib_delta = 1   # bright rib crest
            elif yi in (4, 7, 10):
                rib_delta = -2  # rib shadow groove

            # Vertical rib creases on broad front
            if x in (9, 15, 21) and 2 <= yi <= 10:
                rib_delta -= 1
            elif x in (10, 16, 22) and 2 <= yi <= 10 and yi in (3, 6, 9):
                rib_delta += 1

            steel_idx = clamp(base + rib_delta, 1, 6)

            # Bottom flared rim lip highlight just inside bottom outline
            if (x, y + 1) not in tub_mask or (x, y + 2) not in tub_mask:
                if (x, y + 1) in tub_mask:
                    steel_idx = 5 if nx < 0.0 else (4 if nx < 0.45 else 2)

            # Diagonal weathered streak of red hull paint across the broad ribbed front
            paint_cy = 35.8 + 0.24 * (x - 7)
            in_paint = False
            paint_edge = False
            if 6 <= x <= 23 and yi >= 2:
                half_w = 1.95 if 9 <= x <= 19 else (1.35 if 7 <= x <= 21 else 0.8)
                # Irregular weathered paint brush cutouts
                if (x, y) not in {(21, 38), (22, 41), (7, 37)}:
                    dist_p = abs(y - paint_cy)
                    if dist_p <= half_w:
                        in_paint = True
                        if dist_p > half_w - 0.85 or x in (6, 23):
                            paint_edge = True
            # Small paint spatter fleck near streak tail
            if (x, y) in {(24, 40), (23, 40)}:
                in_paint = True
                paint_edge = (x == 24)

            if in_paint:
                p_base = 3 if nx < -0.15 else (2 if nx < 0.35 else 1)
                p_idx = clamp(p_base + rib_delta, 0, 5)
                if paint_edge:
                    p_idx = clamp(p_idx - 1, 0, 3)
                put(img, x, y, PAL["red"][p_idx])
            else:
                put(img, x, y, PAL["steel"][steel_idx])

    # Crisp front top rim bevel separating top plane from ribbed front
    for x in range(7, 25):
        nx = clamp((x - cx) / top_rx, -1.0, 1.0)
        ry_front = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        rim_col = PAL["steel"][6] if nx < -0.05 else (PAL["steel"][5] if nx < 0.4 else PAL["steel"][3])
        put(img, x, ry_front, rim_col)

    # Salvaged steel socket bracket on right tub rim where pole anchors
    draw.rectangle([22, 29, 26, 32], fill=PAL["steel"][0])
    put(img, 23, 30, PAL["steel"][5])
    put(img, 24, 30, PAL["steel"][3])
    put(img, 25, 31, PAL["steel"][2])

    # Stout slanting wooden pole rising from right rim (24.2, 30.5) up-left to (14.2, 3.5)
    for y in range(4, 31):
        t = (y - 3.5) / (30.5 - 3.5)
        px_c = 14.2 + t * (24.2 - 14.2)
        x0 = int(math.floor(px_c - 2.0))
        # 5px wide stout pole with own-ramp dark outline wood[0]
        put(img, x0, y, PAL["wood"][0])
        grain = 6 if (y < 14 and y % 5 != 0) else 5
        put(img, x0 + 1, y, PAL["wood"][grain])
        mid_g = 3 if (y + x0) % 4 == 0 else 4
        put(img, x0 + 2, y, PAL["wood"][mid_g])
        put(img, x0 + 3, y, PAL["wood"][2 if y < 22 else 1])
        put(img, x0 + 4, y, PAL["wood"][0])

    # 3/4 top-down cut end-plane of the stout pole at top (y=2..4)
    for x in range(13, 16):
        put(img, x, 2, PAL["wood"][0])
    put(img, 12, 3, PAL["wood"][0])
    put(img, 13, 3, PAL["wood"][6])
    put(img, 14, 3, PAL["wood"][5])
    put(img, 15, 3, PAL["wood"][4])
    put(img, 16, 3, PAL["wood"][0])
    put(img, 13, 4, PAL["wood"][2])
    put(img, 14, 4, PAL["wood"][2])
    put(img, 15, 4, PAL["wood"][1])

    # Center-left eyebolt & washer on tub top where taut bass string anchors (x=10..12, y=29..31)
    for ox, oy in [(9, 30), (10, 31), (11, 31), (12, 30), (10, 29), (11, 29)]:
        put(img, ox, oy, PAL["steel"][0])
    put(img, 10, 30, PAL["steel"][6])
    put(img, 11, 30, PAL["orange"][2])  # rusty washer accent

    # Taut bass string stretching cleanly from (10, 29) up to upper pole binding at (13, 7)
    for y in range(7, 30):
        t = (y - 7.0) / 22.0
        sx = int(round(13.0 + t * (10.0 - 13.0)))
        str_hi = PAL["cream"][6] if y < 17 else PAL["cream"][5]
        put(img, sx, y, str_hi)
        put(img, sx + 1, y, PAL["straw"][0])

    # Rope lashing & wooden tuning cleat at upper pole (y=6..8)
    for lx in range(13, 18):
        put(img, lx, 6, PAL["straw"][0])
        put(img, lx, 8, PAL["straw"][0])
    put(img, 13, 7, PAL["straw"][5])
    put(img, 14, 7, PAL["straw"][4])
    put(img, 15, 7, PAL["straw"][3])
    put(img, 16, 7, PAL["straw"][2])
    put(img, 17, 7, PAL["straw"][0])
    # Tuning peg jutting out right of lashing
    put(img, 18, 6, PAL["wood"][0])
    put(img, 19, 6, PAL["wood"][0])
    put(img, 18, 7, PAL["wood"][5])
    put(img, 19, 7, PAL["wood"][3])
    put(img, 20, 7, PAL["wood"][0])
    put(img, 18, 8, PAL["wood"][0])
    put(img, 19, 8, PAL["wood"][0])

    return img


def make_barnacle_banjo():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Contact shadow under stand feet and banjo base
    draw_contact_shadow(img, 15.5, 43.5, 12.8, 2.6)

    # 1. Forked Wooden Stand (3/4 top-down base feet, rear post, lower cradle & upper neck fork)
    stand_mask = set()
    # Rear crossbar of stand base
    for y in range(39, 43):
        for x in range(8, 24):
            stand_mask.add((x, y))
    # Left & right forward-angled base feet showing 3/4 top faces
    for step in range(6):
        lx = 8 - step // 2
        rx_f = 23 + step // 2
        fy = 40 + step
        for dx in range(4):
            stand_mask.add((lx + dx, fy))
            stand_mask.add((rx_f - dx, fy))
    # Lower forked cradle arms curving out around banjo rim
    for y in range(29, 41):
        lx = 5 if y < 35 else 6
        rx_a = 26 if y < 35 else 25
        for dx in range(3):
            stand_mask.add((lx + dx, y))
            stand_mask.add((rx_a - dx, y))
    # Upper forked neck yoke behind banjo neck (y=15..18)
    for y in range(15, 19):
        for x in range(10, 22):
            if y >= 16 or x <= 12 or x >= 19:
                stand_mask.add((x, y))

    for (x, y) in sorted(stand_mask):
        if is_edge(stand_mask, x, y):
            put(img, x, y, PAL["darkwood"][0])
        else:
            # Top planes of stand elements brighter, vertical front/right sides darker
            if (x, y - 1) not in stand_mask or is_edge(stand_mask, x, y - 1):
                shade = 5 if x < 16 else 4
            elif x < 11 or (13 <= x <= 16 and y >= 39):
                shade = 4
            elif x < 20:
                shade = 3
            else:
                shade = 2
            put(img, x, y, PAL["darkwood"][shade])

    # Soft red felt pads on top tips of stand forks
    for px_f, py_f in [(6, 29), (25, 29), (11, 15), (20, 15)]:
        put(img, px_f, py_f, PAL["brick"][3])

    # 2. Round White Banjo Pot & Deep Brass Lower Rim (tilted back in 3/4 view)
    pot_cx = 15.5
    head_cy, head_rx, head_ry = 28.8, 8.6, 6.2
    rim_depth = 5.2

    brass_mask = set()
    head_mask = set()
    for y in range(21, 41):
        for x in range(5, 27):
            # Inner white vellum drum head
            dh = ((x - pot_cx) / (head_rx - 1.4)) ** 2 + ((y - head_cy) / (head_ry - 1.1)) ** 2
            if dh <= 1.0:
                head_mask.add((x, y))
            # Outer brass tension hoop + deep lower brass cylinder wall
            for s in range(22):
                t = s / 21.0
                cy_s = head_cy + t * rim_depth
                if ((x - pot_cx) / head_rx) ** 2 + ((y - cy_s) / head_ry) ** 2 <= 1.0:
                    brass_mask.add((x, y))
                    break

    # Draw brass rim and lower shell
    for (x, y) in sorted(brass_mask):
        if (x, y) in head_mask:
            continue
        if is_edge(brass_mask, x, y):
            put(img, x, y, PAL["yellow"][0])
            continue

        nx = (x - pot_cx) / head_rx
        # Top tension bezel vs deep lower brass rim
        front_hoop_y = head_cy + head_ry * math.sqrt(max(0.0, 1.0 - clamp(nx, -1.0, 1.0) ** 2))
        if y <= front_hoop_y + 0.5:
            # Upper brass hoop ring (top plane clearly visible around head)
            shade = 5 if (nx < -0.15 and y < head_cy + 2) else (4 if nx < 0.3 else 2)
        else:
            # Deep lower brass cylinder wall
            if nx < -0.45:
                shade = 4
            elif nx < 0.0:
                shade = 5
            elif nx < 0.42:
                shade = 3
            else:
                shade = 2 if nx < 0.75 else 1
            # Vertical brass tension bracket hooks every 3px
            if x % 3 == 0 and 8 <= x <= 23:
                shade = clamp(shade + 1, 2, 5)
            elif x % 3 == 1 and 8 <= x <= 23:
                shade = clamp(shade - 1, 1, 4)
        put(img, x, y, PAL["yellow"][shade])

    # Draw round white banjo vellum head
    for (x, y) in sorted(head_mask):
        nx = (x - pot_cx) / (head_rx - 1.4)
        ny = (y - head_cy) / (head_ry - 1.1)
        if is_edge(head_mask, x, y):
            # Subtle white-ramp dark crease along rim boundary
            col = PAL["white"][0] if (nx > 0.35 or ny > 0.45) else PAL["white"][2]
            put(img, x, y, col)
        else:
            light = -0.55 * nx - 0.55 * ny
            if light > 0.35:
                shade = 6
            elif light > -0.10:
                shade = 5
            elif light > -0.45:
                shade = 4
            else:
                shade = 3
            put(img, x, y, PAL["white"][shade])

    # Ebony/teak bridge & brass tailpiece on the white banjo head
    for bx in range(13, 19):
        put(img, bx, 31, PAL["darkwood"][0] if bx in (13, 18) else PAL["floorwood"][3])
        put(img, bx, 32, PAL["white"][2])  # soft bridge contact shadow on drum skin
    for tx in range(14, 18):
        put(img, tx, 34, PAL["yellow"][4] if tx < 16 else PAL["yellow"][2])

    # 3. Banjo Neck & Flared Teak Peghead (with 3D right side plane & top bevel)
    # Neck from y=10..24
    for y in range(10, 25):
        put(img, 13, y, PAL["darkwood"][0])
        # Fretboard with steel fret bars
        is_fret = y in (13, 16, 19, 22)
        fb_l = PAL["steel"][4] if is_fret else PAL["darkwood"][2]
        fb_r = PAL["steel"][3] if is_fret else PAL["darkwood"][1]
        put(img, 14, y, fb_l)
        put(img, 15, y, fb_l)
        put(img, 16, y, fb_r)
        # 3D right side thickness of teak neck
        put(img, 17, y, PAL["floorwood"][2])
        put(img, 18, y, PAL["floorwood"][0])

    # Characteristic 5th-string banjo tuning peg on left side of neck (y=17)
    put(img, 11, 17, PAL["cream"][0])
    put(img, 12, 16, PAL["cream"][0])
    put(img, 12, 17, PAL["cream"][6])
    put(img, 12, 18, PAL["cream"][0])

    # Bone nut at y=10
    put(img, 14, 10, PAL["cream"][6])
    put(img, 15, 10, PAL["cream"][5])
    put(img, 16, 10, PAL["cream"][4])

    # Subtle taut strings running down neck and over white head to tailpiece
    for y in range(11, 34):
        if y < 24:
            if y not in (13, 16, 19, 22):
                put(img, 14, y, PAL["coolwhite"][4])
                put(img, 16, y, PAL["coolwhite"][3])
        elif y < 31:
            put(img, 14, y, PAL["white"][3])
            put(img, 16, y, PAL["white"][2])

    # Flared Teak Peghead (y=2..9, flaring cleanly out to x=11..20)
    peg_spans = {
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (11, 20),
        6: (11, 20),
        7: (12, 19),
        8: (12, 19),
        9: (13, 18),
    }
    peg_mask = {(x, y) for y, (x1, x2) in peg_spans.items() for x in range(x1, x2 + 1)}
    for (x, y) in sorted(peg_mask):
        if is_edge(peg_mask, x, y):
            put(img, x, y, PAL["floorwood"][0])
        else:
            # 3/4 top bevel highlight at crown top & left flare, darker teak on right
            if y == 3 or (y == 4 and x <= 14):
                shade = 5
            elif x <= 14:
                shade = 4
            elif x <= 17:
                shade = 3
            else:
                shade = 2
            put(img, x, y, PAL["floorwood"][shade])

    # Ivory tuning buttons & capstans on flared peghead
    for px_b, py_b in [(13, 5), (17, 5), (14, 8), (17, 8)]:
        put(img, px_b, py_b, PAL["cream"][5])
    for side_x, py_t in [(9, 4), (10, 4), (9, 7), (10, 7), (21, 4), (22, 4), (21, 7), (22, 7)]:
        put(img, side_x, py_t - 1, PAL["cream"][0])
        put(img, side_x, py_t + 1, PAL["cream"][0])
    put(img, 8, 4, PAL["cream"][0])
    put(img, 9, 4, PAL["cream"][6])
    put(img, 10, 4, PAL["cream"][4])
    put(img, 8, 7, PAL["cream"][0])
    put(img, 9, 7, PAL["cream"][6])
    put(img, 10, 7, PAL["cream"][4])
    put(img, 23, 4, PAL["cream"][0])
    put(img, 22, 4, PAL["cream"][4])
    put(img, 21, 4, PAL["cream"][5])
    put(img, 23, 7, PAL["cream"][0])
    put(img, 22, 7, PAL["cream"][4])
    put(img, 21, 7, PAL["cream"][5])

    # 4. Thick Cream Barnacles Clustered Along Brass Lower Rim
    barnacles = [
        (9.5, 36.2, 2.2),
        (12.6, 38.4, 2.6),
        (15.8, 39.2, 2.4),
        (19.2, 38.5, 2.7),
        (22.0, 36.6, 2.3),
        (23.5, 34.0, 2.0),
        (14.5, 36.6, 2.0),
        (17.6, 36.8, 1.9),
    ]
    for bx, by, br in barnacles:
        b_mask = set()
        for y in range(int(by - br - 1), int(by + br + 2)):
            for x in range(int(bx - br - 1), int(bx + br + 2)):
                if ((x - bx) / br) ** 2 + ((y - by) / (br * 0.92)) ** 2 <= 1.0:
                    b_mask.add((x, y))
        for (x, y) in sorted(b_mask):
            if is_edge(b_mask, x, y):
                put(img, x, y, PAL["cream"][0])
            else:
                dx = (x - bx) / br
                dy = (y - by) / br
                if dx + dy < -0.2:
                    shade = 6
                elif dx < 0.25:
                    shade = 5
                elif dx < 0.55:
                    shade = 4
                else:
                    shade = 2
                put(img, x, y, PAL["cream"][shade])
        # Conical top volcano aperture on each barnacle (3/4 top-down read)
        ax, ay = int(round(bx)), int(round(by - 0.4))
        put(img, ax, ay, PAL["cream"][0])
        if (ax - 1, ay) in b_mask and not is_edge(b_mask, ax - 1, ay):
            put(img, ax - 1, ay, PAL["cream"][6])
        if (ax, ay - 1) in b_mask and not is_edge(b_mask, ax, ay - 1):
            put(img, ax, ay - 1, PAL["cream"][6])

    return img


def make_mango_picking_hod():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Contact shadow under cane basket
    draw_contact_shadow(img, 15.5, 28.2, 11.2, 2.4)

    cx = 15.5

    def front_rim_y(x):
        nx = clamp((x - cx) / 11.0, -1.0, 1.0)
        return 6.8 + 8.2 * math.sqrt(max(0.0, 1.0 - nx * nx))

    def bot_edge_y(x):
        nx = clamp((x - cx) / 10.0, -1.0, 1.0)
        return 23.6 + 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))

    # 1. Flat-Backed Cane Basket Mask (D-shaped 3/4 view: straight back at y=6, sloping front mouth)
    basket_mask = set()
    mouth_mask = set()
    for x in range(4, 28):
        # Taper side walls slightly from wide upper rim (x=4..27) to base (x=6..25)
        for y in range(5, 29):
            t_v = clamp((y - 6.0) / 21.0, 0.0, 1.0)
            half_w = 11.2 - 1.5 * t_v
            if abs(x - cx) <= half_w:
                yb = bot_edge_y(x)
                # Straight flat back across y=6 (slightly rounded 1px at outer corners)
                back_y = 6.0 if abs(x - cx) <= 9.5 else 7.0
                if back_y <= y <= yb:
                    basket_mask.add((x, y))
                    if y < front_rim_y(x):
                        mouth_mask.add((x, y))

    # Draw basket back rim, dark interior of sloping mouth, and woven cane belly
    for (x, y) in sorted(basket_mask):
        if is_edge(basket_mask, x, y):
            put(img, x, y, PAL["straw"][0])
            continue

        nx = (x - cx) / 11.0
        if (x, y) in mouth_mask:
            # Flat back rim bar along top back edge vs dark interior cane wall
            if (x, y - 1) not in basket_mask or is_edge(basket_mask, x, y - 1):
                put(img, x, y, PAL["straw"][5] if nx < 0.2 else PAL["straw"][3])
            else:
                # Shaded interior cane weave inside sloping mouth
                in_sh = 1 if ((x + y) % 2 == 0 and nx > -0.3) else 0
                put(img, x, y, PAL["straw"][in_sh] if in_sh == 1 else PAL["cha"][1])
        else:
            # Woven cane front/side exterior below sloping mouth
            if nx < -0.42:
                base = 4
            elif nx < 0.12:
                base = 3
            elif nx < 0.55:
                base = 2
            else:
                base = 1

            # Plaited cane weave texture
            y_rel = int(round(y - front_rim_y(x)))
            weave = 0
            if y_rel >= 2:
                phase = (x + (y // 2) * 2) % 4
                if phase == 1:
                    weave = 1
                elif phase == 3:
                    weave = -1
                if y % 2 == 0 and nx < 0.25:
                    weave += 1

            # Bottom braided base ring accent
            if (x, y + 2) not in basket_mask:
                weave = 1 if (x % 2 == 0) else -1

            shade = clamp(base + weave, 1, 5)
            put(img, x, y, PAL["straw"][shade])

    # Tuck small green mango leaves inside left & right corners of sloping mouth
    for lx, ly, lcol in [
        (6, 8, 2), (7, 8, 4), (6, 9, 3), (7, 9, 5), (8, 9, 2),
        (24, 8, 3), (25, 8, 1), (23, 9, 4), (24, 9, 2), (25, 9, 0),
    ]:
        put(img, lx, ly, PAL["foliage"][lcol])

    # 2. Three Large Golden Mangoes Protruding from the Sloping Mouth
    def draw_mango(mcx, mcy, rx, ry, tilt):
        m_mask = set()
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        for y in range(1, 18):
            for x in range(4, 28):
                dx = x - mcx
                dy = y - mcy
                ux = dx * cos_t + dy * sin_t
                uy = -dx * sin_t + dy * cos_t
                # Slight tapered mango curve
                taper = 1.0 - 0.08 * (uy / ry)
                d = (ux / (rx * max(0.7, taper))) ** 2 + (uy / ry) ** 2
                if d <= 1.0:
                    m_mask.add((x, y))

        for (x, y) in sorted(m_mask):
            if is_edge(m_mask, x, y):
                put(img, x, y, PAL["orange"][0])
            else:
                nx = (x - mcx) / rx
                ny = (y - mcy) / ry
                light = -0.6 * nx - 0.65 * ny
                if light > 0.48:
                    col = PAL["yellow"][5]  # glossy top-left golden specular
                elif light > 0.16:
                    col = PAL["yellow"][4]
                elif light > -0.14:
                    col = PAL["orange"][4]
                elif light > -0.45:
                    col = PAL["orange"][3]
                else:
                    col = PAL["orange"][2] if ny < 0.5 else PAL["orange"][1]
                put(img, x, y, col)

    # Back-left and back-right mangoes first, then overlapping center-front mango
    draw_mango(10.2, 8.0, 3.9, 4.4, -0.32)
    draw_mango(20.8, 8.0, 3.9, 4.4, 0.32)
    draw_mango(15.5, 9.6, 4.3, 4.6, -0.15)

    # Tiny dark fruit stems & fresh leaf sprig on mangoes
    put(img, 9, 4, PAL["wood"][0])
    put(img, 21, 4, PAL["wood"][0])
    put(img, 15, 5, PAL["wood"][0])
    put(img, 16, 4, PAL["foliage"][0])
    put(img, 17, 4, PAL["foliage"][5])
    put(img, 17, 5, PAL["foliage"][3])

    # 3. Redraw thick braided sloping front rim OVER the lower bases of the mangoes
    for x in range(5, 27):
        ry_f = int(round(front_rim_y(x)))
        nx = (x - cx) / 11.0
        if abs(x - cx) <= 10.2:
            # Top dark inner lip edge against mangoes
            if ry_f >= 8:
                put(img, x, ry_f - 1, PAL["straw"][0])
            # Thick rolled braided cane rim
            braid_hi = (x % 2 == 0)
            if nx < -0.15:
                c_rim = PAL["straw"][5] if braid_hi else PAL["straw"][4]
            elif nx < 0.35:
                c_rim = PAL["straw"][4] if braid_hi else PAL["straw"][3]
            else:
                c_rim = PAL["straw"][3] if braid_hi else PAL["straw"][2]
            put(img, x, ry_f, c_rim)
            put(img, x, ry_f + 1, PAL["straw"][1] if nx > 0.2 else PAL["straw"][2])
            if ry_f + 2 < int(bot_edge_y(x)):
                put(img, x, ry_f + 2, PAL["straw"][0] if nx > 0.35 else PAL["straw"][1])

    # 4. Two Broad Carrying Straps Looped Down the Basket's Front
    def draw_looped_strap(x_left, is_right_side):
        # Broad 4px strap (2px leather face + 1px wood[0] outline each side) + bottom 3D loop return
        top_y = int(round(front_rim_y(x_left + 1.5))) + 1
        bot_y = 25
        s_mask = set()
        for y in range(top_y, bot_y + 1):
            for x in range(x_left, x_left + 4):
                s_mask.add((x, y))
        # Rounded bottom loop fold bulging out & tucking back into lower basket wall
        loop_dir = -1 if is_right_side else 1
        rx_ret = x_left - 1 if is_right_side else x_left + 4
        for y in range(bot_y - 3, bot_y + 1):
            s_mask.add((rx_ret, y))
        for x in range(x_left + 1, x_left + 3):
            s_mask.add((x, bot_y + 1))

        for (x, y) in sorted(s_mask):
            if is_edge(s_mask, x, y):
                put(img, x, y, PAL["wood"][0])
            else:
                # Top brass rivet/buckle accent
                if y == top_y + 1 and x == x_left + 1:
                    put(img, x, y, PAL["yellow"][4])
                    continue
                # Highlight curved bottom loop bend in 3/4 top-left light
                if y >= bot_y - 2:
                    shade = 5 if (x == x_left + 1 and not is_right_side) else (4 if x <= x_left + 2 else 2)
                else:
                    if x == x_left + 1:
                        shade = 4 if is_right_side else 5
                    elif x == x_left + 2:
                        shade = 3 if is_right_side else 4
                    else:
                        shade = 2
                put(img, x, y, PAL["wood"][shade])

        # Dark hollow gap dot inside the looped fold + drop shadow beneath loop
        put(img, rx_ret, bot_y - 1, PAL["wood"][1])
        put(img, x_left + 1, bot_y + 2, PAL["straw"][0])
        put(img, x_left + 2, bot_y + 2, PAL["straw"][0])
        if loop_dir == 1:
            for sy in range(top_y + 2, bot_y):
                if (x_left + 4, sy) in basket_mask:
                    put(img, x_left + 4, sy, PAL["straw"][0])

    draw_looped_strap(8, is_right_side=False)
    draw_looped_strap(20, is_right_side=True)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-salvaged-bathtub-bass", (32, 48), make_salvaged_bathtub_bass()),
        ("fa-barnacle-banjo", (32, 48), make_barnacle_banjo()),
        ("fa-mango-picking-hod", (32, 32), make_mango_picking_hod()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()