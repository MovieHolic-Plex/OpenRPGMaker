import math
import os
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
VALID_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x},{y})")


def outline_4conn(core_set, w, h):
    out = set()
    for cx, cy in core_set:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_set:
                out.add((nx, ny))
    return out


def draw_purple_carrot_fan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    straw = PAL["straw"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Feathery leafy green tops gathered at back-center (y=0..5, x=6..25)
    leaf_core = set()
    row_spans = {
        1: [(9, 10), (12, 13), (15, 16), (18, 19), (21, 22)],
        2: [(7, 24)],
        3: [(9, 22)],
        4: [(12, 19)],
    }
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                leaf_core.add((x, y))

    leaf_outline = outline_4conn(leaf_core, w, h)
    for x, y in leaf_outline:
        put_px(img, x, y, foliage[0])

    for x, y in sorted(leaf_core):
        if y == 1:
            col = foliage[6] if x < 16 else foliage[5]
        elif y == 2:
            if x in (11, 14, 17, 20):
                col = foliage[2]
            elif x < 11:
                col = foliage[6] if x % 2 == 1 else foliage[5]
            elif x < 18:
                col = foliage[5] if x % 2 == 0 else foliage[4]
            else:
                col = foliage[4] if x < 22 else foliage[3]
        elif y == 3:
            if x in (12, 15, 18):
                col = foliage[2]
            elif x < 15:
                col = foliage[5] if x < 12 else foliage[4]
            else:
                col = foliage[3] if x < 20 else foliage[2]
        else:
            col = foliage[4] if x in (13, 15, 17) else foliage[2]
        put_px(img, x, y, col)

    # 2. Five thick, straight conical purple carrots fanned toward the viewer
    # Drawn outer-to-center so inner carrots overlap shoulders cleanly in 3/4 view.
    carrots = [
        # (x0, y0, x1, y1, r_shoulder, r_tip, lenticels)
        (11.0, 5.8, 2.4, 10.6, 1.50, 0.52, (0.36, 0.68)),
        (20.0, 5.8, 28.6, 10.6, 1.50, 0.52, (0.36, 0.68)),
        (13.2, 6.0, 7.8, 12.8, 1.56, 0.52, (0.38, 0.70)),
        (17.8, 6.0, 23.2, 12.8, 1.56, 0.52, (0.38, 0.70)),
        (15.5, 6.1, 15.5, 13.2, 1.65, 0.56, (0.35, 0.66)),
    ]

    carrot_layers = []
    for x0, y0, x1, y1, r0, r1, creases in carrots:
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        px_perp, py_perp = -uy, ux

        core = {}
        for y in range(4, h - 1):
            for x in range(1, w - 1):
                vx, vy = x - x0, y - y0
                t_raw = (vx * dx + vy * dy) / (length * length)
                if t_raw < -0.18 or t_raw > 1.03:
                    continue
                t = max(0.0, min(1.0, t_raw))
                cx = x0 + t * dx
                cy = y0 + t * dy
                dist = math.hypot(x - cx, y - cy)
                rad = r0 * (1.0 - (t ** 1.22)) + r1 * (t ** 1.22)
                if dist <= rad:
                    perp = (x - cx) * px_perp + (y - cy) * py_perp
                    core[(x, y)] = (t, perp / max(0.55, rad))

        # Guarantee continuous core spine all the way to the tapered tip
        steps = int(length * 3) + 2
        for i in range(steps + 1):
            t = i / steps
            sx = int(round(x0 + t * dx))
            sy = int(round(y0 + t * dy))
            if 1 <= sx < w - 1 and 5 <= sy < h - 1 and (sx, sy) not in core:
                core[(sx, sy)] = (t, 0.0)

        out = outline_4conn(set(core.keys()), w, h)
        carrot_layers.append((core, out, ux, uy, px_perp, py_perp, creases))

    # Place soft contact shadow under resting carrot tips and outer foliage/carrots
    all_carrot_solid = set()
    for core, out, *_ in carrot_layers:
        all_carrot_solid.update(core.keys())
        all_carrot_solid.update(out)

    for x, y in sorted(all_carrot_solid):
        if y >= 9:
            if y + 1 < h and (x, y + 1) not in all_carrot_solid and img.getpixel((x, y + 1))[3] == 0:
                col = asphalt[0] if y >= 13 else pavement[0]
                put_px(img, x, y + 1, col)
            if x + 1 < w and y + 1 < h and (x + 1, y + 1) not in all_carrot_solid and img.getpixel((x + 1, y + 1))[3] == 0:
                put_px(img, x + 1, y + 1, pavement[0])

    # Render each carrot back-to-front with 3D cylindrical top-left lighting
    lx, ly, lz = -0.56, -0.56, 0.61
    for core, out, ux, uy, px_perp, py_perp, creases in carrot_layers:
        for x, y in out:
            put_px(img, x, y, pink[0])

        for (x, y), (t, u_clamped) in core.items():
            u = max(-0.95, min(0.95, u_clamped))
            nx = u * px_perp
            ny = u * py_perp
            nz = math.sqrt(max(0.0, 1.0 - u * u))
            illum = nx * lx + ny * ly + nz * lz

            if t < 0.09 and y <= 6:
                # Subtle green crown collar where stem joins root
                col = foliage[4] if illum > 0.55 else foliage[2]
            else:
                if illum > 0.80 and 0.14 <= t <= 0.44:
                    col = pink[4]
                elif illum > 0.62:
                    col = pink[3]
                elif illum > 0.36:
                    col = pink[2]
                elif illum > 0.10:
                    col = pink[1]
                else:
                    col = rooftile[1]

                # Transverse carrot root striations/lenticels
                for ct in creases:
                    if abs(t - ct) < 0.055 and u < 0.35:
                        col = pink[1] if col in (pink[2], pink[3]) else rooftile[1]

            put_px(img, x, y, col)

    # 3. Snug curved golden straw tie & central knot cinching the stems (y=3..6, x=10..21)
    tie_core = {}
    for x in range(12, 20):
        tie_core[(x, 4)] = "top"
    for x in range(13, 19):
        tie_core[(x, 5)] = "bot"
    # Loose straw ends poking slightly from the tie
    tie_core[(11, 4)] = "tail_l"
    tie_core[(20, 4)] = "tail_r"

    tie_out = outline_4conn(set(tie_core.keys()), w, h)
    for x, y in tie_out:
        # Keep tie outline neat without eating too deep into carrot shoulders
        if y <= 5 or (13 <= x <= 18 and y == 6):
            put_px(img, x, y, straw[0])

    for (x, y), kind in tie_core.items():
        if (x, y) == (15, 4):
            col = straw[5]  # Bright knot top-left highlight
        elif (x, y) in ((16, 4), (15, 5)):
            col = straw[4]  # Knot body
        elif (x, y) == (16, 5):
            col = straw[2]  # Knot shaded lower-right
        elif kind == "tail_l":
            col = straw[4]
        elif kind == "tail_r":
            col = straw[2]
        elif y == 4:
            col = straw[4] if x < 15 else (straw[3] if x < 18 else straw[2])
        else:
            col = straw[3] if x < 15 else straw[1]
        put_px(img, x, y, col)

    return img


def draw_rhubarb_leaf_cast_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    flag = PAL["flagstone"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under and between the three stout stone feet
    draw.rectangle([4, 27, 27, 28], fill=pavement[0])
    draw.rectangle([10, 28, 22, 30], fill=pavement[0])
    draw.rectangle([12, 30, 20, 30], fill=pavement[0])
    draw.rectangle([6, 26, 25, 27], fill=asphalt[0])
    draw.rectangle([12, 29, 19, 29], fill=asphalt[0])
    put_px(img, 4, 28, (0, 0, 0, 0))
    put_px(img, 27, 27, pavement[0])
    put_px(img, 28, 28, pavement[0])

    # 2. Recessed thick cast-stone stalk core connecting the 3 stout feet underneath
    for y in range(17, 26):
        for x in range(9, 23):
            if y == 25:
                col = flag[0]
            elif y <= 19:
                col = flag[0] if x >= 16 else flag[1]
            else:
                col = midori[1] if (x + y) % 3 == 0 else flag[1]
            put_px(img, x, y, col)

    # 3. Left & Right stout vertical fluted stone stalk-feet (x=5..10 and x=21..26, y=17..27)
    for y in range(17, 28):
        # Left stout foot (lit from top-left)
        for x in range(5, 11):
            if x in (5, 10) or y == 27:
                col = flag[0]
            elif y <= 18:
                col = flag[2] if x == 6 and y == 18 else flag[1]
            elif y == 26:
                col = flag[4] if x == 6 else (flag[3] if x <= 8 else flag[2])
            else:
                if x == 6:
                    col = flag[4] if y < 23 else flag[3]
                elif x == 7:
                    col = flag[4]
                elif x == 8:
                    col = midori[4] if y % 2 == 0 else flag[3]
                else:
                    col = flag[2] if y < 22 else flag[1]
            put_px(img, x, y, col)

        # Right stout foot (shaded side)
        for x in range(21, 27):
            if x in (21, 26) or y == 27:
                col = flag[0]
            elif y <= 18:
                col = flag[0] if y == 17 else flag[1]
            elif y == 26:
                col = flag[2] if x <= 23 else flag[1]
            else:
                if x == 22:
                    col = flag[3]
                elif x == 23:
                    col = midori[3] if y % 2 == 1 else flag[2]
                elif x == 24:
                    col = flag[2]
                else:
                    col = flag[1]
            put_px(img, x, y, col)

    # Trim outer bottom corners of side feet slightly so they look like heavy carved stone blocks
    put_px(img, 5, 27, pavement[0])
    put_px(img, 26, 27, pavement[0])
    put_px(img, 6, 27, flag[0])
    put_px(img, 25, 27, flag[0])

    # 4. Front-center stout fluted rhubarb-stalk foot directly under the curled front lobe
    for y in range(20, 30):
        for x in range(12, 20):
            if y == 29 and x in (12, 19):
                continue
            if x in (12, 19) or y == 29 or (y == 28 and x in (12, 19)):
                col = flag[0]
            elif y <= 21:
                col = flag[1] if x <= 15 else flag[0]
            elif y == 28:
                col = flag[4] if x == 13 else (flag[3] if x <= 15 else (flag[2] if x == 16 else flag[1]))
            else:
                # Sculpted vertical rhubarb-stalk ribs
                if x == 13:
                    col = flag[4]
                elif x == 14:
                    col = midori[5] if y < 25 else flag[3]
                elif x == 15:
                    col = flag[2]  # Central vertical stalk flute groove
                elif x == 16:
                    col = flag[3]  # Second rib highlight
                elif x == 17:
                    col = midori[3] if y % 2 == 0 else flag[2]
                else:
                    col = flag[1]
            put_px(img, x, y, col)

    # 5. Broad flat cordate rhubarb-leaf seat top plane (y=5..16) with deep back V-notch
    top_spans = {
        5: [(8, 12), (19, 23)],
        6: [(5, 13), (18, 26)],
        7: [(4, 14), (17, 27)],
        8: [(3, 28)],
        9: [(3, 28)],
        10: [(4, 27)],
        11: [(3, 28)],
        12: [(4, 27)],
        13: [(6, 25)],
        14: [(7, 24)],
        15: [(10, 21)],
        16: [(12, 19)],
    }

    top_set = set()
    for y, spans in top_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_set.add((x, y))

    # Compute lowest top-surface y for each column x to extrude thick vertical stone slab rim
    col_max_top_y = {}
    for x, y in top_set:
        if x not in col_max_top_y or y > col_max_top_y[x]:
            col_max_top_y[x] = y

    slab_set = set()
    for x, y_max in col_max_top_y.items():
        # Front center lobe curls 4px downward over the front foot; side slab is 3px thick
        if 13 <= x <= 18:
            depth = 4
        elif x in (12, 19):
            depth = 3
        elif x in (3, 28):
            depth = 2
        else:
            depth = 3
        for dy in range(1, depth + 1):
            slab_set.add((x, y_max + dy))

    full_leaf_core = top_set | slab_set
    leaf_outline = outline_4conn(full_leaf_core, w, h)

    # Draw 1px dark stone outline around entire overhanging leaf slab & curled front lobe
    for x, y in leaf_outline:
        put_px(img, x, y, flag[0])

    # Shade top seat surface as green-gray weathered cast stone with subtle dished concavity
    for x, y in sorted(top_set):
        # Normalized top-left to bottom-right gradient + shallow concave dish in seat center
        grad = (x - 3) * 0.65 + (y - 5) * 0.85
        dish_dist = math.hypot((x - 15.5) / 7.5, (y - 10.8) / 4.0)
        in_dish = dish_dist < 0.95

        if grad < 6.5 and not in_dish:
            col = flag[5] if (x <= 8 and y <= 6) else (midori[6] if (x + y) % 2 == 0 else flag[4])
        elif grad < 11.5:
            if in_dish:
                col = midori[5] if (x + y) % 2 == 0 else flag[3]
            else:
                col = flag[4] if (x + y) % 3 != 0 else midori[6]
        elif grad < 16.5:
            if in_dish:
                col = midori[4] if (x * 3 + y) % 3 == 0 else flag[3]
            else:
                col = midori[5] if (x + y) % 2 == 0 else flag[3]
        elif grad < 21.0:
            col = midori[4] if (x + y) % 2 == 0 else flag[2]
        else:
            col = midori[3] if (x + y) % 2 == 1 else flag[2]

        # Subtle back-left rim catchlight along rear lobe edges
        if (x, y - 1) not in top_set and x < 15:
            col = flag[5] if x < 12 else flag[4]
        elif (x, y - 1) not in top_set and 18 <= x <= 23:
            col = flag[4]

        put_px(img, x, y, col)

    # Shade vertical stone slab face & rolled front lobe over the front foot
    for x, y in sorted(slab_set):
        y_top = col_max_top_y[x]
        dy = y - y_top
        if 12 <= x <= 19:
            # 3D downward-curling stone front lobe rolling over the front stalk foot
            if dy == 1:
                col = flag[4] if x <= 16 else flag[3]
            elif dy == 2:
                col = flag[3] if x <= 15 else (midori[3] if x == 16 else flag[2])
            elif dy == 3:
                col = flag[2] if x <= 15 else flag[1]
            else:
                col = flag[1]
        elif x < 12:
            if dy == 1:
                col = flag[3] if x < 9 else flag[4]
            elif dy == 2:
                col = flag[2] if x != 8 else moss[2]
            else:
                col = flag[1] if x >= 8 else flag[2]
        else:
            if dy == 1:
                col = flag[2] if x < 25 else flag[1]
            elif dy == 2:
                col = flag[1] if x != 23 else midori[2]
            else:
                col = flag[1]
        put_px(img, x, y, col)

    # Crisp stone rim bevel separating the flat top seat plane from the vertical slab thickness
    for x, y_max in col_max_top_y.items():
        if x <= 15:
            bevel_col = flag[5]
        elif x <= 20:
            bevel_col = flag[4]
        elif x <= 25:
            bevel_col = flag[3]
        else:
            bevel_col = flag[2]
        put_px(img, x, y_max, bevel_col)

    # 6. Raised cast-stone architectural rhubarb veins radiating from the back notch
    vein_branches = [
        # Basal left & right veins
        ([(14, 8), (13, 8), (12, 7), (11, 7), (10, 6), (9, 6), (7, 6)], flag[5], midori[3]),
        ([(17, 8), (18, 8), (19, 7), (20, 7), (21, 6), (22, 6), (24, 6)], flag[4], flag[2]),
        # Middle lateral left & right veins + minor secondary fork
        ([(14, 10), (13, 10), (12, 10), (11, 11), (10, 11), (9, 11), (8, 11), (6, 11), (10, 10), (9, 9)], flag[5], midori[3]),
        ([(17, 10), (18, 10), (19, 10), (20, 11), (21, 11), (22, 11), (23, 11), (25, 11), (21, 10), (22, 9)], flag[4], flag[1]),
        # Anterior lateral left & right veins
        ([(14, 13), (13, 13), (12, 13), (11, 14), (10, 14), (8, 14)], flag[5], flag[2]),
        ([(17, 13), (18, 13), (19, 13), (20, 14), (21, 14), (23, 14)], flag[4], flag[1]),
    ]

    for pts, hi_col, sh_col in vein_branches:
        for vx, vy in pts:
            if (vx, vy) in top_set:
                put_px(img, vx, vy, hi_col)
            if (vx, vy + 1) in top_set and vy + 1 < col_max_top_y.get(vx, 0):
                put_px(img, vx, vy + 1, sh_col)

    # Prominent central stone midrib running from the back V-notch onto the curled front lobe
    for vy in range(8, 20):
        if vy <= 16:
            put_px(img, 15, vy, flag[5])
            put_px(img, 16, vy, flag[4] if vy < 15 else flag[5])
            if vy < 15:
                put_px(img, 17, vy, flag[2])
        elif vy == 17:
            put_px(img, 15, vy, flag[5])
            put_px(img, 16, vy, flag[4])
        elif vy == 18:
            put_px(img, 15, vy, flag[4])
            put_px(img, 16, vy, flag[3])
        else:
            put_px(img, 15, vy, flag[3])
            put_px(img, 16, vy, flag[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-purple-carrot-fan", (32, 16), draw_purple_carrot_fan()),
        ("fa-rhubarb-leaf-cast-seat", (32, 32), draw_rhubarb_leaf_cast_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()