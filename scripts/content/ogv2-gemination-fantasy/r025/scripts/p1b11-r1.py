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
ALLOWED_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def composite_layer_with_outline(img, layer, outline_color, outline_filter=None):
    """Composite a dict {(x, y): rgba} onto img with a crisp 4-connected 1px outline."""
    w, h = img.size
    for (x, y) in layer:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in layer:
                if outline_filter is None or outline_filter(nx, ny):
                    img.putpixel((nx, ny), outline_color)
    for (x, y), col in layer.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_infinite_ribbon_sculpture():
    """32x32: Thick bronze ribbon twisted into a sideways figure eight on a low black plinth."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    cha = PAL["cha"]
    shadow_col = PAL["asphalt"][0]

    # 1. Ground contact shadow (shifted slightly down-right for top-left lighting)
    draw.rectangle([4, 28, 28, 29], fill=shadow_col)
    draw.rectangle([6, 30, 27, 30], fill=shadow_col)
    put_px(img, 29, 26, shadow_col)
    put_px(img, 29, 27, shadow_col)
    put_px(img, 29, 28, shadow_col)

    # 2. Low black plinth in strict 3/4 top-down view (top plane y=20..23, bevel y=24, front face y=25..27)
    plinth = {}
    for y in range(20, 28):
        x0, x1 = (4, 27) if y == 20 else (3, 27)
        for x in range(x0, x1 + 1):
            if y <= 23:
                if y == 20 and x <= 20:
                    col = kuro[4]
                elif x <= 6 and y <= 22:
                    col = kuro[4]
                elif x >= 24:
                    col = kuro[2]
                else:
                    col = kuro[3]
            elif y == 24:
                if x <= 13:
                    col = kuro[5]
                elif x <= 22:
                    col = kuro[4]
                else:
                    col = kuro[3]
            else:
                if x <= 11:
                    col = kuro[3] if (y == 25 and 4 <= x <= 8) else kuro[2]
                elif x <= 20:
                    col = kuro[2]
                else:
                    col = kuro[1]
            plinth[(x, y)] = col

    # Cast shadows on plinth's top surface directly beneath the bronze figure-eight loops & center
    for x in range(5, 13):
        for y in range(21, 24):
            if (x, y) in plinth:
                plinth[(x, y)] = kuro[1] if (6 <= x <= 11 and y <= 22) else kuro[2]
    for x in range(14, 19):
        for y in range(20, 23):
            if (x, y) in plinth:
                plinth[(x, y)] = kuro[1]
    for x in range(19, 27):
        for y in range(21, 24):
            if (x, y) in plinth:
                plinth[(x, y)] = kuro[1] if (20 <= x <= 25 and y <= 22) else kuro[2]

    # Small bronze plaque recessed into front center of plinth
    for x in range(14, 18):
        plinth[(x, 26)] = cha[5] if x <= 15 else cha[3]
    plinth[(13, 26)] = kuro[1]
    plinth[(18, 26)] = kuro[1]

    composite_layer_with_outline(img, plinth, kuro[0])

    # Bronze mounting pedestal boss anchoring center crossing to plinth top
    for x in range(14, 18):
        put_px(img, x, 20, cha[2] if x >= 16 else cha[4])
        put_px(img, x, 21, cha[1] if x >= 16 else cha[3])
    put_px(img, 13, 20, cha[0])
    put_px(img, 18, 20, cha[0])
    put_px(img, 13, 21, cha[0])
    put_px(img, 18, 21, cha[0])
    for x in range(14, 18):
        put_px(img, x, 22, cha[0])

    # 3. Twisting thick bronze figure-eight ribbon (sideways infinity sculpture)
    def sample_curve(t_start, t_end, steps):
        pts = []
        for i in range(steps + 1):
            t = t_start + (t_end - t_start) * (i / steps)
            cx = 15.5 + 12.45 * math.cos(t)
            cy = 10.6 + 13.3 * math.sin(t) * math.cos(t)
            pts.append((t, cx, cy))
        return pts

    def build_segment(pts, is_over_pass):
        seg = {}
        best_meta = {}
        rx = 1.46
        ry = 1.22
        thickness = 1.75
        for t, cx, cy in pts:
            xmin = max(1, int(math.floor(cx - rx - 1)))
            xmax = min(30, int(math.ceil(cx + rx + 1)))
            ymin = max(2, int(math.floor(cy - ry - 1)))
            ymax = min(20, int(math.ceil(cy + ry + thickness + 1)))
            for py in range(ymin, ymax + 1):
                for px in range(xmin, xmax + 1):
                    s = max(0.0, min(thickness, py - cy))
                    dx = (px - cx) / rx
                    dy = (py - (cy + s)) / ry
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        score = s * 2.2 + d2
                        prev = best_meta.get((px, py))
                        if prev is None or score < prev[0]:
                            best_meta[(px, py)] = (score, s, dx, dy, cx, cy, t)

        for (px, py), (_, s, dx, dy, cx, cy, t) in best_meta.items():
            is_top_plane = (s < 0.62) and (dy <= 0.42)
            light = -0.52 * ((px - 15.5) / 14.0) - 0.62 * ((py - 11.2) / 9.5)
            twist_sheen = math.cos(t * 2.0 - 0.75) * 0.22

            if is_top_plane:
                val = 0.58 + 0.34 * light + twist_sheen - 0.14 * dy
                if is_over_pass and 11 <= px <= 20:
                    ridge = 1.0 - min(1.0, abs(dx) * 0.65)
                    val += 0.16 * ridge
            else:
                wall_depth = s / thickness
                inner_lit = (25 <= px <= 28 and 8 <= py <= 14 and dx < -0.1)
                val = 0.25 + 0.22 * light - 0.18 * wall_depth + (0.20 if inner_lit else 0.0)

            if not is_over_pass and 11 <= px <= 20 and 7 <= py <= 16:
                dist_c = math.hypot(px - 15.5, py - 11.3)
                if dist_c < 5.4:
                    val -= 0.30

            if val >= 0.85:
                col = cha[7]
            elif val >= 0.69:
                col = cha[6]
            elif val >= 0.53:
                col = cha[5]
            elif val >= 0.39:
                col = cha[4]
            elif val >= 0.26:
                col = cha[3]
            elif val >= 0.14:
                col = cha[2]
            else:
                col = cha[1]
            seg[(px, py)] = col
        return seg

    # Full ribbon base (with under-strand crossing from bottom-left to top-right)
    full_pts = sample_curve(0.0, 2.0 * math.pi, 360)
    base_ribbon = build_segment(full_pts, is_over_pass=False)

    # Carve two spacious central openings through the left and right figure-eight loops
    hole_centers = [(8.0, 11.5), (23.0, 11.5)]
    for (px, py) in list(base_ribbon.keys()):
        for hcx, hcy in hole_centers:
            if ((px - hcx) / 3.45) ** 2 + ((py - hcy) / 2.95) ** 2 < 1.0:
                del base_ribbon[(px, py)]
                break

    composite_layer_with_outline(img, base_ribbon, cha[0])

    # Over-strand (bottom-right -> center twist -> top-left) crosses cleanly over the under-strand
    over_pts = sample_curve(0.22 * math.pi, 0.78 * math.pi, 140)
    over_ribbon = build_segment(over_pts, is_over_pass=True)
    for (px, py) in list(over_ribbon.keys()):
        for hcx, hcy in hole_centers:
            if ((px - hcx) / 3.45) ** 2 + ((py - hcy) / 2.95) ** 2 < 1.0:
                del over_ribbon[(px, py)]
                break

    def over_outline_filter(nx, ny):
        if (nx, ny) not in base_ribbon:
            for hcx, hcy in hole_centers:
                if ((nx - hcx) / 2.45) ** 2 + ((ny - hcy) / 2.05) ** 2 < 1.0:
                    return False
            return True
        return 12 <= nx <= 19 and 7 <= ny <= 16

    composite_layer_with_outline(img, over_ribbon, cha[0], outline_filter=over_outline_filter)

    # Metallic bronze specular glints along upper-left arch and twisted crossing ridge
    for gx, gy in [(5, 4), (6, 4), (7, 4), (3, 8), (13, 9), (14, 10), (15, 11), (22, 4), (23, 4)]:
        if img.getpixel((gx, gy))[3] == 255 and img.getpixel((gx, gy)) != cha[0]:
            put_px(img, gx, gy, cha[7])

    # Keep both central openings clean and transparent inside their dark-bronze inner outlines
    for hcx, hcy in hole_centers:
        for py in range(9, 15):
            for px in range(int(hcx - 3), int(hcx + 4)):
                if ((px - hcx) / 2.45) ** 2 + ((py - hcy) / 2.05) ** 2 <= 1.0:
                    img.putpixel((px, py), (0, 0, 0, 0))

    return img


def draw_wishing_lamp():
    """32x32: Broad hammered-gold wishing lamp on a purple footrest, long upswept spout & open loop handle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    gold = PAL["yellow"]         # 0:darkest outline .. 5:brightest specular
    ink = PAL["ink"]             # 0:#1a1226, 1:#2b203f, 2:#3d2f52
    p_mid1 = PAL["stone"][1]     # #4a3a52 amethyst purple
    p_mid2 = PAL["concrete"][1]  # #544c68 royal purple
    p_lit1 = PAL["white"][0]     # #6e6a84 lavender purple
    p_lit2 = PAL["white"][1]     # #9490a4 bright plush highlight
    shadow_col = PAL["asphalt"][0]

    # 1. Ground contact shadow under footrest
    draw.rectangle([5, 29, 27, 29], fill=shadow_col)
    draw.rectangle([7, 30, 26, 30], fill=shadow_col)
    put_px(img, 28, 27, shadow_col)
    put_px(img, 28, 28, shadow_col)

    # 2. Royal purple cushioned footrest in 3/4 top-down view (y=18..27, x=5..26)
    footrest = {}
    for y in range(18, 28):
        if y == 18:
            x0, x1 = 7, 24
        elif y == 19:
            x0, x1 = 6, 25
        elif y <= 26:
            x0, x1 = 5, 26
        else:
            x0, x1 = 6, 25

        for x in range(x0, x1 + 1):
            if y <= 23:
                # Broad 3/4 top cushion surface
                if y == 18 and x <= 19:
                    col = p_lit1
                elif x <= 9 and y <= 21:
                    col = p_lit2 if (6 <= x <= 8 and y == 19) else p_lit1
                elif x <= 14:
                    col = p_mid2
                elif x <= 21:
                    col = p_mid1
                else:
                    col = ink[2]
            elif y == 24:
                # Plush front roll/piping edge between cushion top and front skirt
                if x <= 12:
                    col = p_lit1
                elif x <= 20:
                    col = p_mid2
                else:
                    col = p_mid1
            else:
                # Front vertical velvet cushion face (y=25..27)
                if x <= 10:
                    col = p_mid1
                elif x <= 19:
                    col = ink[2]
                else:
                    col = ink[1]
                if y == 26 and x in (9, 13, 18, 22):
                    col = ink[1]
                elif y == 25 and x in (8, 12, 17):
                    col = p_mid2
            footrest[(x, y)] = col

    # Indented purple cast shadow on cushion top around the lamp's pedestal base
    for y in range(19, 24):
        for x in range(10, 22):
            dx = (x - 15.8) / 5.4
            dy = (y - 21.3) / 2.2
            if dx * dx + dy * dy <= 1.0 and (x, y) in footrest:
                footrest[(x, y)] = ink[1] if dx * dx + dy * dy < 0.65 else ink[2]

    composite_layer_with_outline(img, footrest, ink[0])

    # Gold corner tassels / short footrest feet
    for lx, is_left in ((5, True), (24, False)):
        put_px(img, lx, 27, gold[0])
        put_px(img, lx + 3, 27, gold[0])
        put_px(img, lx + 1, 27, gold[4] if is_left else gold[3])
        put_px(img, lx + 2, 27, gold[3] if is_left else gold[2])
        put_px(img, lx, 28, gold[0])
        put_px(img, lx + 3, 28, gold[0])
        put_px(img, lx + 1, 28, gold[3] if is_left else gold[2])
        put_px(img, lx + 2, 28, gold[2] if is_left else gold[1])
        put_px(img, lx + 1, 29, gold[0])
        put_px(img, lx + 2, 29, gold[0])
    put_px(img, 5, 19, gold[3])
    put_px(img, 4, 19, gold[0])
    put_px(img, 26, 19, gold[2])
    put_px(img, 27, 19, gold[0])

    # 3. Broad hammered-gold wishing lamp
    lamp = {}

    # 3a. Flared 3/4 elliptical pedestal foot resting on the purple cushion (cx=15.5, y=18..22)
    for y in range(18, 23):
        if y == 18:
            rx = 2.4
        elif y == 19:
            rx = 3.2
        elif y in (20, 21):
            rx = 4.5
        else:
            rx = 3.6
        for x in range(10, 22):
            nx = (x - 15.5) / rx
            if abs(nx) <= 1.0:
                if y == 18:
                    col = gold[1] if nx > 0.1 else gold[2]
                elif y == 20 and nx < -0.25:
                    col = gold[5] if nx < -0.55 else gold[4]
                elif nx < -0.3:
                    col = gold[4]
                elif nx < 0.25:
                    col = gold[3]
                elif nx < 0.65:
                    col = gold[2]
                else:
                    col = gold[1]
                lamp[(x, y)] = col

    # 3b. Broad squat vessel belly with prominent 3/4 upper shoulder deck (y=8..17, x=8..22)
    for y in range(8, 18):
        ty = (y - 12.6) / 5.0
        if abs(ty) > 1.0:
            continue
        rx = 7.3 * math.sqrt(max(0.0, 1.0 - ty * ty * 0.82))
        for x in range(8, 23):
            nx = (x - 15.3) / max(1.0, rx)
            if abs(nx) <= 1.0:
                if y <= 12:
                    light = 0.72 - 0.34 * nx - 0.12 * ((y - 9.0) / 3.5)
                else:
                    light = 0.56 - 0.36 * nx - 0.28 * ((y - 12.5) / 4.5)

                if light >= 0.84:
                    idx = 5
                elif light >= 0.64:
                    idx = 4
                elif light >= 0.44:
                    idx = 3
                elif light >= 0.26:
                    idx = 2
                else:
                    idx = 1
                lamp[(x, y)] = gold[idx]

    # Hand-hammered gold dimple facets across the broad shoulder and belly
    hammer_facets = [
        (10, 11, 1), (11, 11, -1),
        (13, 11, 1), (14, 11, -1),
        (17, 11, 1), (18, 11, -1),
        (9, 13, 1), (10, 13, -1),
        (12, 13, -1), (13, 13, 1),
        (15, 13, -1), (16, 13, 1),
        (18, 13, -1), (19, 13, 1),
        (10, 15, -1), (11, 15, 1),
        (14, 15, -1), (15, 15, 1),
        (17, 15, -1), (18, 15, 1),
        (20, 14, -1), (13, 16, -1), (16, 16, -1),
    ]
    base_idx_map = {gold[i]: i for i in range(len(gold))}
    for hx, hy, delta in hammer_facets:
        if (hx, hy) in lamp:
            cur = base_idx_map[lamp[(hx, hy)]]
            nxt = max(1, min(5, cur + delta))
            lamp[(hx, hy)] = gold[nxt]

    # 3c. Long upswept spout on the left balancing the handle
    spout_waypoints = [
        (9.2, 14.8, 2.0),
        (7.6, 14.5, 1.85),
        (6.2, 13.4, 1.65),
        (5.0, 11.6, 1.45),
        (4.1, 9.6, 1.28),
        (3.3, 7.6, 1.18),
        (2.6, 5.9, 1.38),
    ]
    for i in range(len(spout_waypoints) - 1):
        x0, y0, r0 = spout_waypoints[i]
        x1, y1, r1 = spout_waypoints[i + 1]
        for step in range(14):
            t = step / 13.0
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rr = r0 + (r1 - r0) * t
            for py in range(int(cy - rr - 1), int(cy + rr + 2)):
                for px in range(max(1, int(cx - rr - 1)), int(cx + rr + 2)):
                    d = math.hypot(px - cx, py - cy)
                    if d <= rr:
                        ridge = ((cx - px) * 0.45 + (cy - py) * 0.75) / max(0.8, rr)
                        if ridge > 0.38:
                            scol = gold[5] if py <= 9 else gold[4]
                        elif ridge > -0.05:
                            scol = gold[4] if py <= 11 else gold[3]
                        elif ridge > -0.45:
                            scol = gold[2]
                        else:
                            scol = gold[1]
                        if (px, py) not in lamp or px <= 8:
                            lamp[(px, py)] = scol

    # Flared 3/4 spout tip lip & dark nozzle opening at top-left
    lamp[(2, 5)] = gold[5]
    lamp[(3, 5)] = gold[4]
    lamp[(2, 6)] = gold[0]
    lamp[(3, 6)] = gold[4]
    lamp[(1, 5)] = gold[4]
    lamp[(1, 6)] = gold[3]

    # 3d. Open loop handle on the right (x=21..29, y=7..16, with crisp transparent center loop)
    for x in range(21, 29):
        lamp[(x, 7)] = gold[5] if x <= 25 else gold[4]
        lamp[(x, 8)] = gold[3] if x <= 26 else gold[2]
    lamp[(28, 8)] = gold[4]
    lamp[(29, 8)] = gold[3]
    for y in range(9, 15):
        lamp[(29, y)] = gold[3] if y <= 11 else gold[2]
        if y in (9, 14):
            lamp[(28, y)] = gold[4] if y == 9 else gold[2]
    for x in range(21, 29):
        lamp[(x, 15)] = gold[3] if x <= 25 else gold[2]
        lamp[(x, 16)] = gold[1] if x >= 24 else gold[2]
    lamp.pop((28, 7), None)
    lamp.pop((28, 16), None)

    for hy in range(9, 15):
        for hx in range(24, 28):
            if not (hx == 27 and hy in (9, 14)):
                lamp.pop((hx, hy), None)

    composite_layer_with_outline(img, lamp, gold[0])

    # Guarantee the center opening of the loop handle remains clean transparent pixels
    for hy in range(10, 14):
        for hx in range(24, 28):
            if (hx, hy) in ((27, 10), (27, 13)):
                continue
            img.putpixel((hx, hy), (0, 0, 0, 0))

    # 3e. 3/4 Elliptical collar rim, domed lid, and spherical finial on top of the broad shoulder
    for y in range(7, 12):
        for x in range(11, 20):
            d = ((x - 15.3) / 4.2) ** 2 + ((y - 9.0) / 1.9) ** 2
            if 0.68 <= d <= 1.15:
                put_px(img, x, y, gold[1] if y >= 9 else gold[2])
            elif d < 0.68:
                lx = (x - 15.3) / 3.5
                ly = (y - 8.2) / 2.2
                if lx + ly < -0.35:
                    put_px(img, x, y, gold[5])
                elif lx + ly < 0.25:
                    put_px(img, x, y, gold[4])
                elif lx + ly < 0.75:
                    put_px(img, x, y, gold[3])
                else:
                    put_px(img, x, y, gold[2])

    lid_top = {
        (13, 7): gold[5], (14, 7): gold[5], (15, 7): gold[4], (16, 7): gold[3], (17, 7): gold[2],
        (13, 6): gold[4], (14, 6): gold[5], (15, 6): gold[4], (16, 6): gold[3], (17, 6): gold[2],
        (15, 5): gold[2], (16, 5): gold[1],
        (15, 4): gold[5], (16, 4): gold[3],
    }
    for (kx, ky), kcol in lid_top.items():
        put_px(img, kx, ky, kcol)
    for ox, oy in [(12, 6), (13, 5), (14, 4), (15, 3), (16, 3), (17, 4), (17, 5), (18, 6)]:
        put_px(img, ox, oy, gold[0])
    put_px(img, 14, 5, gold[4])

    return img


def draw_giant_bellflower_bell():
    """32x48: Thick bent stalk holding one enormous violet bellflower above a low leaf rosette, golden clapper."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    fol = PAL["foliage"]          # 0:#0e2024 .. 6:#a4d468
    gold = PAL["yellow"]          # 0:#4a3020 .. 5:#f8eca0
    ink = PAL["ink"]              # 0:#1a1226, 1:#2b203f, 2:#3d2f52
    navy = PAL["navy"]            # 1:#181c4c, 2:#262e6c, 3:#3a468c, 4:#5a68a8, 5:#8690c4
    lav_mid = PAL["concrete"][1]  # #544c68
    lav_lit = PAL["white"][0]     # #6e6a84
    lav_hi1 = PAL["white"][1]     # #9490a4
    lav_hi2 = PAL["white"][2]     # #b4b0be
    shadow_col = PAL["asphalt"][0]

    # 1. Ground contact shadow beneath the low leaf rosette
    for y in range(43, 47):
        rx = 12.5 if y in (44, 45) else 10.0
        for x in range(3, 29):
            if abs(x - 15.5) <= rx:
                put_px(img, x, y, shadow_col)

    def add_leaf(layer, cx0, cy0, cx1, cy1, half_w, shade_bias=0):
        """Draw a fleshy 3/4 top-down rosette leaf with upper blade, midrib vein, and front thickness."""
        steps = 20
        for i in range(steps + 1):
            t = i / steps
            px_c = cx0 + (cx1 - cx0) * t
            py_c = cy0 + (cy1 - cy0) * t - math.sin(t * math.pi) * 0.9
            w_here = half_w * math.sin(max(0.08, min(0.96, t)) * math.pi) ** 0.72
            dx_v = cx1 - cx0
            dy_v = cy1 - cy0
            vlen = math.hypot(dx_v, dy_v) or 1.0
            nx, ny = -dy_v / vlen, dx_v / vlen

            for s_i in range(-int(w_here * 2) - 2, int(w_here * 2) + 3):
                s = s_i * 0.5
                if abs(s) <= w_here:
                    lx = int(round(px_c + nx * s))
                    ly = int(round(py_c + ny * s))
                    is_midrib = abs(s) <= 0.48 and 0.18 <= t <= 0.85
                    lit = 3 + shade_bias - (1 if lx > 16 else 0) + (1 if s * ny < -0.3 else 0)
                    if is_midrib:
                        lit += 1
                    idx = max(1, min(6, lit))
                    layer[(lx, ly)] = fol[idx]
                    if (lx, ly + 1) not in layer and t > 0.2:
                        layer[(lx, ly + 1)] = fol[max(1, min(3, idx - 2))]

    # 2. Back leaves of the low leaf rosette
    back_rosette = {}
    add_leaf(back_rosette, 12.5, 38.5, 4.0, 35.0, 2.2, shade_bias=0)
    add_leaf(back_rosette, 14.5, 38.5, 25.5, 36.0, 2.3, shade_bias=-1)
    for y in range(36, 41):
        for x in range(10, 21):
            if ((x - 15.0) / 5.2) ** 2 + ((y - 38.5) / 2.2) ** 2 <= 1.0:
                back_rosette[(x, y)] = fol[1]
    composite_layer_with_outline(img, back_rosette, fol[0])

    # 3. Thick bent stalk arching from rosette center up-left, across top in 3/4 view, and down into calyx
    stalk_ctrl = [
        (12.5, 39.0, 1.95),
        (9.5, 35.5, 1.90),
        (6.8, 31.0, 1.85),
        (5.4, 25.0, 1.80),
        (5.0, 18.5, 1.80),
        (5.4, 12.5, 1.80),
        (7.0, 7.5, 1.85),
        (10.2, 4.5, 1.90),
        (14.5, 3.8, 1.85),
        (18.0, 5.5, 1.70),
        (19.5, 9.2, 1.65),
    ]
    stalk = {}
    for i in range(len(stalk_ctrl) - 1):
        x0, y0, r0 = stalk_ctrl[i]
        x1, y1, r1 = stalk_ctrl[i + 1]
        tx, ty = x1 - x0, y1 - y0
        for step in range(20):
            t = step / 19.0
            cx = x0 + tx * t
            cy = y0 + ty * t
            rr = r0 + (r1 - r0) * t
            for py in range(max(2, int(cy - rr - 1)), min(44, int(cy + rr + 2))):
                for px in range(max(2, int(cx - rr - 1)), min(30, int(cx + rr + 2))):
                    d = math.hypot(px - cx, py - cy)
                    if d <= rr:
                        off_x = (px - cx) / max(1.0, rr)
                        off_y = (py - cy) / max(1.0, rr)
                        lit = -0.58 * off_x - 0.72 * off_y
                        if py <= 8 and off_y < 0.2:
                            lit += 0.25
                        if lit >= 0.52:
                            col = fol[6] if py <= 16 else fol[5]
                        elif lit >= 0.16:
                            col = fol[5] if py <= 26 else fol[4]
                        elif lit >= -0.22:
                            col = fol[4] if py <= 30 else fol[3]
                        elif lit >= -0.55:
                            col = fol[2]
                        else:
                            col = fol[1]
                        stalk[(px, py)] = col

    # Small bract leaf spur on outer-left bend of the thick stalk
    stalk[(3, 20)] = fol[5]
    stalk[(2, 19)] = fol[6]
    stalk[(3, 19)] = fol[5]
    stalk[(3, 21)] = fol[3]

    composite_layer_with_outline(img, stalk, fol[0])

    # 4. Front & side spreading leaves of the low leaf rosette
    front_rosette = {}
    add_leaf(front_rosette, 11.5, 39.5, 2.0, 39.5, 2.5, shade_bias=1)
    add_leaf(front_rosette, 16.0, 39.5, 29.0, 40.0, 2.5, shade_bias=0)
    add_leaf(front_rosette, 12.0, 40.0, 5.5, 43.5, 2.5, shade_bias=1)
    add_leaf(front_rosette, 14.8, 40.0, 23.5, 43.5, 2.5, shade_bias=0)

    for (lx, ly), lcol in list(front_rosette.items()):
        if 17 <= lx <= 24 and 38 <= ly <= 41:
            cur_i = fol.index(lcol)
            front_rosette[(lx, ly)] = fol[max(1, cur_i - 1)]

    composite_layer_with_outline(img, front_rosette, fol[0])

    # 5. Golden clapper peeking below the bellflower's scalloped lip
    clapper = {}
    for y in range(29, 33):
        clapper[(19, y)] = gold[3]
        clapper[(20, y)] = gold[2]
    for y in range(32, 37):
        for x in range(17, 23):
            dx = (x - 19.5) / 2.8
            dy = (y - 34.2) / 2.5
            if dx * dx + dy * dy <= 1.0:
                if y <= 32:
                    col = gold[2]
                elif dx + dy < -0.45:
                    col = gold[5]
                elif dx + dy < 0.05:
                    col = gold[4]
                elif dx + dy < 0.50:
                    col = gold[3]
                elif dx + dy < 0.85:
                    col = gold[2]
                else:
                    col = gold[1]
                clapper[(x, y)] = col
    clapper[(18, 34)] = gold[5]
    composite_layer_with_outline(img, clapper, gold[0])

    # 6. Enormous violet bellflower with 3/4 upper dome, ribbed lobes, and scalloped lip
    scallop_ymax = {
        10: 29, 11: 30, 12: 30,
        13: 29,
        14: 31, 15: 32, 16: 33, 17: 32, 18: 31,
        19: 30, 20: 30,
        21: 31, 22: 32, 23: 33, 24: 32, 25: 31,
        26: 29,
        27: 30, 28: 30, 29: 29,
    }

    bell = {}
    cx_bell = 19.5
    for y in range(11, 34):
        if y <= 18:
            t = (18.5 - y) / 7.8
            half_w = 8.1 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
        elif y <= 23:
            half_w = 8.1 + (y - 18) * 0.16
        else:
            half_w = 8.9 + ((y - 23) / 7.0) ** 1.15 * 1.45

        x_min = max(10, int(math.ceil(cx_bell - half_w)))
        x_max = min(29, int(math.floor(cx_bell + half_w)))

        for x in range(x_min, x_max + 1):
            ym = scallop_ymax.get(x, 28)
            if y > ym:
                continue

            u = (x - cx_bell) / max(1.0, half_w)
            v = (y - 11.0) / 22.0

            spread = 0.55 + 0.45 * v
            n1 = -0.64 * spread
            n2 = 0.0
            n3 = 0.64 * spread

            dist_groove = min(abs(u - n1), abs(u - n2), abs(u - n3))
            is_groove = (dist_groove < 0.085 and y >= 16)

            if u < n1:
                lobe_u = (u - (n1 - 0.35)) / 0.35
            elif u < n2:
                lobe_u = (u - 0.5 * (n1 + n2)) / max(0.15, 0.5 * (n2 - n1))
            elif u < n3:
                lobe_u = (u - 0.5 * (n2 + n3)) / max(0.15, 0.5 * (n3 - n2))
            else:
                lobe_u = (u - (n3 + 0.35)) / 0.35

            dome_boost = 0.28 * max(0.0, 1.0 - v * 2.1)
            light = 0.52 - 0.34 * u - 0.20 * v + dome_boost - 0.11 * lobe_u

            if is_groove:
                light -= 0.19

            is_lip_rim = (y == ym) or (y == ym - 1 and x in (11, 15, 16, 22, 23))
            if is_lip_rim:
                light += 0.16

            if light >= 0.86:
                col = lav_hi2
            elif light >= 0.73:
                col = navy[5] if (x + y) % 2 == 0 else lav_hi1
            elif light >= 0.58:
                col = navy[4] if y >= 17 else lav_lit
            elif light >= 0.43:
                col = navy[3] if not is_groove else lav_mid
            elif light >= 0.29:
                col = ink[2] if (is_groove or u > 0.45) else navy[2]
            else:
                col = ink[1]

            bell[(x, y)] = col

    for gx, gy in [(14, 15), (15, 15), (15, 16), (16, 16), (14, 17)]:
        if (gx, gy) in bell:
            bell[(gx, gy)] = lav_hi2

    composite_layer_with_outline(img, bell, ink[0])

    # 7. 3/4 Star-shaped green calyx crowning the top dome of the giant bellflower
    calyx = {}
    for y in range(8, 13):
        for x in range(15, 25):
            dx = (x - 19.5) / 4.8
            dy = (y - 10.3) / 2.4
            if dx * dx + dy * dy <= 1.0:
                if dx + dy < -0.35:
                    calyx[(x, y)] = fol[6]
                elif dx + dy < 0.15:
                    calyx[(x, y)] = fol[5]
                elif dx + dy < 0.60:
                    calyx[(x, y)] = fol[4]
                else:
                    calyx[(x, y)] = fol[3]

    sepals = [
        (13, 15, 14, 16),
        (17, 16, 16, 19),
        (22, 16, 20, 23),
        (26, 15, 23, 25),
    ]
    for tip_x, tip_y, bx0, bx1 in sepals:
        bcx = 0.5 * (bx0 + bx1)
        half_bw = 0.5 * (bx1 - bx0) + 0.4
        for y in range(11, tip_y + 1):
            t = (y - 11.0) / max(1.0, (tip_y - 11.0))
            cx_s = bcx + (tip_x - bcx) * t
            hw = half_bw * (1.0 - 0.78 * t)
            for x in range(int(math.floor(cx_s - hw)), int(math.ceil(cx_s + hw)) + 1):
                if abs(x - cx_s) <= hw + 0.15:
                    if x < 18:
                        calyx[(x, y)] = fol[5] if x <= cx_s else fol[4]
                    elif x <= 22:
                        calyx[(x, y)] = fol[4] if x <= cx_s else fol[3]
                    else:
                        calyx[(x, y)] = fol[3] if x <= cx_s else fol[2]

    for (sx, sy) in calyx:
        if (sx, sy + 1) not in calyx and (sx, sy + 2) in bell:
            put_px(img, sx, sy + 2, ink[2] if sx < 20 else ink[1])

    composite_layer_with_outline(img, calyx, fol[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-infinite-ribbon-sculpture", (32, 32), draw_infinite_ribbon_sculpture()),
        ("fa-wishing-lamp", (32, 32), draw_wishing_lamp()),
        ("fa-giant-bellflower-bell", (32, 48), draw_giant_bellflower_bell()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()