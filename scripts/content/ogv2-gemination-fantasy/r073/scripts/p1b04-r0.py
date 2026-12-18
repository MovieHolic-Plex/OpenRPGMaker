import math
import os
from pathlib import Path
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {
    ramp: [(*hex_to_rgb(h), 255) for h in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def line(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (
            px < (xj - xi) * (py - yi) / (yj - yi) + xi
        ):
            inside = not inside
        j = i
    return inside


def draw_birch_wheel(img, cx, cy):
    # Crisp 11x11 pixel-art birch wheel with wooden hub, spokes, and bark flecks
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 > 29:
                continue
            is_edge = False
            for nx, ny in ((dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)):
                if nx * nx + ny * ny > 29:
                    is_edge = True
                    break
            px_x, px_y = cx + dx, cy + dy
            if is_edge:
                put(img, px_x, px_y, PAL["cream"][0])
            elif d2 <= 2:
                if dx + dy <= -1:
                    put(img, px_x, px_y, PAL["cedar"][5])
                elif dx + dy == 0:
                    put(img, px_x, px_y, PAL["cedar"][4])
                else:
                    put(img, px_x, px_y, PAL["cedar"][2])
            elif d2 < 11:
                if dx == 0 or dy == 0:
                    col = PAL["cream"][4] if (dx + dy <= 0) else PAL["cream"][3]
                    put(img, px_x, px_y, col)
                else:
                    put(img, px_x, px_y, PAL["wood"][1])
            else:
                s = dx + dy
                if s <= -3:
                    col = PAL["cream"][6]
                elif s <= 0:
                    col = PAL["cream"][5]
                elif s <= 3:
                    col = PAL["cream"][4]
                else:
                    col = PAL["cream"][2]
                put(img, px_x, px_y, col)
    # Pale birch bark lenticel flecks on wheel rim
    put(img, cx - 3, cy - 2, PAL["wood"][2])
    put(img, cx + 3, cy + 1, PAL["wood"][2])
    put(img, cx - 1, cy + 4, PAL["wood"][2])


def build_lily_pad_wheelbarrow():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Contact shadow beneath wheels, axle, and resting stem tip
    for y in range(27, 31):
        for x in range(6, 47):
            d_w1 = ((x - 13.0) / 6.5) ** 2 + ((y - 29.0) / 1.6) ** 2
            d_w2 = ((x - 25.0) / 6.5) ** 2 + ((y - 28.5) / 1.7) ** 2
            d_mid = ((x - 19.0) / 7.5) ** 2 + ((y - 28.8) / 1.3) ** 2
            d_tip = ((x - 42.5) / 4.0) ** 2 + ((y - 28.8) / 1.4) ** 2
            d = min(d_w1, d_w2, d_mid, d_tip)
            if d <= 0.55:
                put(img, x, y, PAL["ink"][0])
            elif d <= 1.0:
                put(img, x, y, PAL["asphalt"][1])

    # 2. Curved green pull stem emerging from right underside and resting on ground
    stem_pts = [
        (30, 19.5), (32, 18.8), (34, 18.3), (36, 18.7),
        (38, 20.2), (40, 22.8), (41.5, 25.4), (43.0, 27.0),
        (44.5, 27.2), (45.3, 26.0), (44.8, 24.6), (43.6, 24.8),
    ]
    stem_mask = set()
    for y in range(15, 30):
        for x in range(29, 47):
            best_d = 99.0
            best_i = 0
            for idx in range(len(stem_pts) - 1):
                ax, ay = stem_pts[idx]
                bx, by = stem_pts[idx + 1]
                vx, vy = bx - ax, by - ay
                seg_len2 = vx * vx + vy * vy
                t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / seg_len2))
                px_c = ax + t * vx
                py_c = ay + t * vy
                dist = math.hypot(x - px_c, y - py_c)
                if dist < best_d:
                    best_d = dist
                    best_i = idx
            radius = 1.85 if best_i < 8 else 1.45
            if best_d <= radius:
                stem_mask.add((x, y))

    for (x, y) in stem_mask:
        is_out = any(
            (nx, ny) not in stem_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(img, x, y, PAL["foliage"][0])
        else:
            if (x, y - 1) not in stem_mask or (x - 1, y - 1) not in stem_mask:
                put(img, x, y, PAL["foliage"][6] if x < 39 else PAL["foliage"][5])
            elif (x, y + 1) not in stem_mask:
                put(img, x, y, PAL["foliage"][2])
            else:
                put(img, x, y, PAL["foliage"][4])

    # 3. Birch undercarriage frame connecting bed, wheels, and stem socket
    draw.rectangle([9, 19, 32, 22], fill=PAL["cream"][3], outline=PAL["cream"][0])
    line(img, 10, 20, 31, 20, PAL["cream"][5])
    line(img, 10, 21, 31, 21, PAL["cream"][2])
    # Elven vine lashings at stem joint
    for wy in range(18, 22):
        put(img, 31, wy, PAL["foliage"][0])
        put(img, 32, wy, PAL["foliage"][3] if wy > 19 else PAL["foliage"][5])

    # 4. Two pale birch wheels below the lily pad bed (3/4 depth stagger)
    draw_birch_wheel(img, 25, 23)
    draw_birch_wheel(img, 13, 24)

    # 5. Round notched lily pad cart bed (3/4 top-down concave leaf basin + thick front rim)
    cx, cy = 19.0, 10.5
    rx, ry = 16.2, 8.2

    def in_top_pad(px, py):
        nd = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2
        if nd > 1.0:
            return False
        # Classic left-side V-notch cut into the round lily pad
        if px <= 13.0 and abs(py - 10.5) < 0.36 * (13.3 - px):
            return False
        return True

    top_set = {
        (x, y)
        for y in range(1, 22)
        for x in range(1, 38)
        if in_top_pad(x, y)
    }

    # 3px curved front leaf thickness below the top plane
    skirt_set = set()
    for (x, y) in top_set:
        for drop in (1, 2, 3):
            if (x, y + drop) not in top_set:
                skirt_set.add((x, y + drop))

    for (x, y) in sorted(skirt_set):
        is_bottom_or_side = any(
            (nx, ny) not in skirt_set and (nx, ny) not in top_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1))
        )
        if is_bottom_or_side:
            put(img, x, y, PAL["foliage"][0])
        else:
            # Shaded left-to-right with vertical leaf ribs
            rib = (x % 4 == 0)
            if x < 12:
                col = PAL["foliage"][4] if rib else PAL["foliage"][3]
            elif x < 24:
                col = PAL["foliage"][3] if rib else PAL["foliage"][2]
            else:
                col = PAL["foliage"][2] if rib else PAL["foliage"][1]
            put(img, x, y, col)

    # Render concave top surface of the lily pad cart bed
    for (x, y) in sorted(top_set):
        is_outline = any(
            (nx, ny) not in top_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            # Use darkest foliage ramp shade for outer top contour
            put(img, x, y, PAL["foliage"][0])
            continue

        # Distance to edge for upturned rim vs concave interior bowl
        near_edge = any(
            (x + dx, y + dy) not in top_set
            for dx in (-2, -1, 0, 1, 2)
            for dy in (-2, -1, 0, 1, 2)
            if abs(dx) + abs(dy) <= 2
        )
        if near_edge:
            # Upturned outer rim catches top-left light
            if (x - cx) * 0.5 + (y - cy) < -1.5:
                put(img, x, y, PAL["foliage"][6])
            elif (x - cx) * 0.5 + (y - cy) < 3.5:
                put(img, x, y, PAL["foliage"][5])
            else:
                put(img, x, y, PAL["foliage"][4])
        else:
            # Concave hollow interior: recessed shadow under upper-left rim, lit lower-right basin floor
            depth_grad = (y - cy) * 0.8 + (x - cx) * 0.22
            if depth_grad < -2.6:
                put(img, x, y, PAL["foliage"][2])
            elif depth_grad < 0.2:
                put(img, x, y, PAL["foliage"][3])
            elif depth_grad < 3.6:
                put(img, x, y, PAL["foliage"][4])
            else:
                put(img, x, y, PAL["foliage"][5])

    # Radiating lily pad veins from central hub next to notch apex
    hub_x, hub_y = 14, 11
    vein_targets = [
        (10, 4), (17, 3), (25, 4), (32, 7),
        (33, 11), (30, 15), (23, 17), (15, 17), (8, 15),
    ]
    for tx, ty in vein_targets:
        steps = max(abs(tx - hub_x), abs(ty - hub_y))
        for s in range(1, steps):
            vx = round(hub_x + (tx - hub_x) * s / steps)
            vy = round(hub_y + (ty - hub_y) * s / steps)
            if (vx, vy) in top_set:
                # Keep 1px inside outline untouched
                if all(
                    (vx + nx, vy + ny) in top_set
                    for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
                ):
                    vcol = PAL["foliage"][6] if s < steps * 0.55 else PAL["midori"][5]
                    put(img, vx, vy, vcol)

    # Central lily-pad vein node
    put(img, hub_x, hub_y, PAL["foliage"][6])
    put(img, hub_x + 1, hub_y, PAL["midori"][6])
    put(img, hub_x, hub_y + 1, PAL["foliage"][5])

    return img


def build_sycamore_sampler_chest():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def bow(x):
        t = max(0.0, min(1.0, (x - 4.0) / 22.0))
        return round(2.2 * math.sin(math.pi * t))

    # 1. Soft opaque contact shadow under chest base and feet
    for y in range(26, 31):
        for x in range(3, 28):
            yb = 26.2 + 1.8 * math.sin(math.pi * max(0.0, min(1.0, (x - 3.0) / 24.0)))
            d = ((x - 15.0) / 12.2) ** 2 + ((y - (yb + 1.1)) / 1.9) ** 2
            if d <= 0.58:
                put(img, x, y, PAL["ink"][0])
            elif d <= 1.0:
                put(img, x, y, PAL["asphalt"][1])

    # 2. Low curved honeywood chest body + carved corner feet
    body_set = set()
    for x in range(4, 27):
        b = bow(x)
        y_top = 14 + b
        y_bot = 25 + b
        # Carved elven bracket feet at left and right corners
        if 5 <= x <= 8 or 22 <= x <= 25:
            y_bot += 1
        if x in (4, 26):
            y_top += 1
            y_bot -= 1
        for y in range(y_top, y_bot + 1):
            body_set.add((x, y))

    for (x, y) in sorted(body_set):
        is_out = any(
            (nx, ny) not in body_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        b = bow(x)
        if is_out:
            put(img, x, y, PAL["floorwood"][0])
        else:
            # Cylindrical top-left lighting across curved honeywood front
            if y == 15 + b:
                col = PAL["floorwood"][5] if x < 19 else PAL["floorwood"][4]
            elif x <= 7:
                col = PAL["floorwood"][4]
            elif x <= 13:
                col = PAL["floorwood"][5]
            elif x <= 18:
                col = PAL["floorwood"][4]
            elif x <= 22:
                col = PAL["floorwood"][3]
            else:
                col = PAL["floorwood"][2] if y < 22 + b else PAL["floorwood"][1]

            # Inset curved wood panel groove & warm woodgrain lines
            if 7 <= x <= 23:
                if y == 18 + b:
                    col = PAL["floorwood"][2] if x < 18 else PAL["floorwood"][1]
                elif y == 23 + b:
                    col = PAL["floorwood"][5] if x < 17 else PAL["floorwood"][3]
                elif y == 20 + b and (x % 5 in (1, 2)):
                    col = PAL["floorwood"][3] if x < 16 else PAL["floorwood"][2]

            # Top-left honeywood sheen
            if 8 <= x <= 11 and y == 16 + b:
                col = PAL["yellow"][4]
            put(img, x, y, col)

    # Golden seed-clasp centered on the curved honeywood front
    cb = bow(15)
    for dy in range(0, 4):
        for dx in (-1, 0, 1):
            px_x, px_y = 15 + dx, 16 + cb + dy
            if dy == 3 and dx != 0:
                continue
            if abs(dx) == 1 or dy == 3 or dy == 0:
                put(img, px_x, px_y, PAL["yellow"][1] if dx >= 0 and dy >= 2 else PAL["yellow"][3])
            else:
                put(img, px_x, px_y, PAL["yellow"][5] if dy == 1 else PAL["yellow"][4])
    put(img, 14, 17 + cb, PAL["yellow"][5])
    put(img, 15, 18 + cb, PAL["floorwood"][0])

    # 3. Open top plane on right half revealing plush green sampler lining
    rim_poly = [
        (13, 10), (23, 10), (26, 13), (25, 16),
        (19, 17), (14, 17), (13, 13),
    ]
    rim_set = {
        (x, y)
        for y in range(9, 19)
        for x in range(12, 27)
        if point_in_poly(x + 0.5, y + 0.5, rim_poly)
    }
    for (x, y) in rim_set:
        is_out = any(
            (nx, ny) not in rim_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            if (x, y + 1) in body_set:
                put(img, x, y, PAL["floorwood"][5] if x < 20 else PAL["floorwood"][4])
            else:
                put(img, x, y, PAL["floorwood"][0])
        else:
            # Wooden inner lip vs bright green velvet sampler lining
            near_rim = any(
                (nx, ny) not in rim_set
                for nx, ny in ((x + 1, y), (x, y - 1), (x, y + 1))
            )
            if near_rim and (x >= 24 or y <= 11):
                put(img, x, y, PAL["floorwood"][3])
            else:
                # Lush green lining compartments inside chest
                if y <= 12:
                    put(img, x, y, PAL["green"][1] if x < 18 else PAL["green"][2])
                elif x == 19:
                    # Sampler compartment divider
                    put(img, x, y, PAL["green"][1])
                elif x == 20:
                    put(img, x, y, PAL["green"][5] if y == 14 else PAL["green"][4])
                elif x <= 16:
                    put(img, x, y, PAL["green"][2])
                else:
                    put(img, x, y, PAL["green"][4] if y >= 14 else PAL["green"][3])

    # Clean front honeywood rim lip below green lining
    for x in range(14, 26):
        ry = 15 + bow(x)
        put(img, x, ry, PAL["floorwood"][5] if x < 20 else PAL["floorwood"][4])
        put(img, x, ry - 1, PAL["green"][0] if 15 <= x <= 23 else PAL["floorwood"][0])

    # 4. Folded-outward right maple-seed (samara) wing lid
    right_wing_poly = [
        (16, 10), (17, 7), (21, 4), (26, 2),
        (30, 3), (30, 7), (27, 10), (22, 11), (17, 11),
    ]
    rw_set = {
        (x, y)
        for y in range(1, 13)
        for x in range(15, 31)
        if point_in_poly(x + 0.5, y + 0.5, right_wing_poly)
    }
    for (x, y) in rw_set:
        is_out = any(
            (nx, ny) not in rw_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(img, x, y, PAL["cedar"][0])
        else:
            # Seed-nut hinge head near (17..19, 8..10) + broad veined samara blade
            if x <= 19 and y >= 8:
                put(img, x, y, PAL["cedar"][5] if y == 8 else PAL["cedar"][3])
            elif (x, y - 1) not in rw_set or (x - 1, y - 1) not in rw_set:
                # Stiff leading rib of maple-seed wing
                put(img, x, y, PAL["cedar"][6] if x < 26 else PAL["cedar"][5])
            elif 19 <= x <= 23 and 7 <= y <= 9:
                # Subtle green inner lining pad near open hinge
                put(img, x, y, PAL["green"][4] if y == 8 else PAL["green"][3])
            else:
                if (x + y) % 4 == 0:
                    put(img, x, y, PAL["cedar"][4])
                elif y <= 6:
                    put(img, x, y, PAL["straw"][5])
                else:
                    put(img, x, y, PAL["straw"][4] if x < 27 else PAL["straw"][3])

    # Branching samara veins on open right wing
    line(img, 19, 8, 28, 4, PAL["cedar"][4])
    line(img, 22, 8, 28, 6, PAL["cedar"][3])
    line(img, 24, 9, 28, 8, PAL["cedar"][3])

    # 5. Closed left maple-seed (samara) wing lid overhanging left side
    left_wing_poly = [
        (16, 13), (15, 10), (11, 8), (6, 6),
        (2, 7), (1, 10), (3, 14), (8, 16), (14, 16), (16, 15),
    ]
    lw_set = {
        (x, y)
        for y in range(5, 18)
        for x in range(0, 18)
        if point_in_poly(x + 0.5, y + 0.5, left_wing_poly)
    }

    # Cast 1px lid shadow onto honeywood front below closed left wing
    for (x, y) in lw_set:
        if (x, y + 1) not in lw_set and (x, y + 1) in body_set:
            if 5 <= x <= 15:
                put(img, x, y + 1, PAL["floorwood"][1])

    for (x, y) in lw_set:
        is_out = any(
            (nx, ny) not in lw_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(img, x, y, PAL["cedar"][0])
        else:
            # Plump samara seed-nut head at center (x=12..15, y=11..15)
            d_seed = ((x - 13.5) / 2.4) ** 2 + ((y - 13.2) / 2.2) ** 2
            if d_seed <= 1.0:
                if x <= 13 and y <= 13:
                    put(img, x, y, PAL["cedar"][6])
                elif x <= 14 and y <= 14:
                    put(img, x, y, PAL["cedar"][5])
                else:
                    put(img, x, y, PAL["cedar"][3])
            elif (x, y - 1) not in lw_set or (x, y - 2) not in lw_set and x < 11:
                # Thick woody upper leading rib of the samara wing
                put(img, x, y, PAL["cedar"][6] if x < 9 else PAL["cedar"][5])
            else:
                if y <= 10:
                    put(img, x, y, PAL["straw"][5])
                elif y <= 13:
                    put(img, x, y, PAL["straw"][4] if x < 10 else PAL["cedar"][5])
                else:
                    put(img, x, y, PAL["straw"][3] if x < 9 else PAL["cedar"][4])

    # Distinct curved samara veins radiating from left seed-nut into broad wing blade
    line(img, 12, 12, 3, 9, PAL["cedar"][3])
    line(img, 11, 13, 4, 11, PAL["cedar"][4])
    line(img, 11, 14, 5, 13, PAL["cedar"][3])
    put(img, 13, 12, PAL["cream"][6])

    return img


def build_calla_cradle_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the broad green foot
    for y in range(42, 47):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.2) ** 2 + ((y - 44.3) / 2.1) ** 2
            if d <= 0.58:
                put(img, x, y, PAL["ink"][0])
            elif d <= 1.0:
                put(img, x, y, PAL["asphalt"][1])

    # 2. Broad green foot beneath (flared 3-lobed leaf pedestal + calyx stem collar)
    foot_set = set()
    for y in range(33, 45):
        for x in range(5, 27):
            # Stem collar y=33..37
            if 33 <= y <= 37:
                half_w = 4.2 + (y - 33) * 0.65
                if abs(x - 15.5) <= half_w:
                    foot_set.add((x, y))
            # Broad flared lily-calyx foot y=37..44 with 3 subtle front lobes
            lobe_wave = 0.6 * math.cos((x - 15.5) * 0.65)
            d_foot = ((x - 15.5) / 10.2) ** 2 + ((y - (40.3 + lobe_wave * 0.4)) / 3.7) ** 2
            if d_foot <= 1.0:
                foot_set.add((x, y))

    for (x, y) in sorted(foot_set):
        is_out = any(
            (nx, ny) not in foot_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(img, x, y, PAL["foliage"][0])
        else:
            if y <= 36:
                # Green calyx stem collar shaded left to right
                if x < 14:
                    put(img, x, y, PAL["foliage"][4])
                elif x < 18:
                    put(img, x, y, PAL["foliage"][3])
                else:
                    put(img, x, y, PAL["foliage"][1])
            elif (x, y + 1) not in foot_set or (x, y + 2) not in foot_set:
                # Front face thickness of the broad green foot
                if x < 13:
                    put(img, x, y, PAL["foliage"][3])
                elif x < 19:
                    put(img, x, y, PAL["foliage"][2])
                else:
                    put(img, x, y, PAL["foliage"][1])
            else:
                # 3/4 top plane of the broad green foot with sepal grooves
                if x in (12, 19) and y >= 38:
                    put(img, x, y, PAL["foliage"][2])
                elif x < 13 and y <= 40:
                    put(img, x, y, PAL["foliage"][6] if x < 10 else PAL["foliage"][5])
                elif x < 19:
                    put(img, x, y, PAL["foliage"][4])
                else:
                    put(img, x, y, PAL["foliage"][3])

    # 3. Tall rolled ivory calla petal back + lower cradle cup
    back_poly = [
        (14, 2), (17, 3), (21, 6), (26, 10), (27, 15),
        (25, 21), (24, 27), (23, 33), (19, 35),
        (12, 35), (7, 33), (4, 27), (4, 18),
        (5, 12), (9, 7), (12, 4),
    ]
    back_set = {
        (x, y)
        for y in range(2, 36)
        for x in range(3, 29)
        if point_in_poly(x + 0.5, y + 0.5, back_poly)
    }

    for (x, y) in sorted(back_set):
        is_out = any(
            (nx, ny) not in back_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            put(img, x, y, PAL["cream"][0])
            continue

        # Rolled outer petal rim (2px thick around upper flared spathe)
        near_rim = any(
            (x + dx, y + dy) not in back_set
            for dx in (-2, -1, 0, 1, 2)
            for dy in (-2, -1, 0, 1, 2)
            if abs(dx) + abs(dy) <= 2
        )
        if y >= 31:
            # Lower ivory cradle cup beneath golden seat
            if x < 13:
                put(img, x, y, PAL["cream"][5])
            elif x < 18:
                put(img, x, y, PAL["cream"][4])
            else:
                put(img, x, y, PAL["cream"][2])
        elif near_rim:
            # Thick rolled ivory calla lip
            if x <= 16 and y <= 16:
                put(img, x, y, PAL["white"][6] if (x + y < 22) else PAL["cream"][6])
            elif x > 16 and y <= 14:
                put(img, x, y, PAL["cream"][5])
            else:
                put(img, x, y, PAL["cream"][4] if x < 16 else PAL["cream"][3])
        else:
            # Concave inner trumpet bowl of the tall calla back:
            # Left inner wall faces away from top-left light; right inner wall catches light
            if x <= 11:
                col = PAL["cream"][2]
            elif x <= 14:
                col = PAL["cream"][3]
            elif x <= 18:
                col = PAL["cream"][4]
            elif x <= 22:
                col = PAL["cream"][5]
            else:
                col = PAL["white"][5]
            # Subtle vertical lily petal striations
            if x in (13, 17, 21) and 8 <= y <= 21:
                col = PAL["cream"][3] if x == 13 else PAL["cream"][6]
            put(img, x, y, col)

    # Graceful rolled crease along top calla apex
    put(img, 14, 3, PAL["white"][6])
    put(img, 15, 4, PAL["white"][6])
    put(img, 13, 5, PAL["white"][6])

    # 4. Plump golden seat (3/4 top cushion plane + thick rounded front bolster)
    seat_top = set()
    seat_front = set()
    for y in range(20, 29):
        for x in range(10, 26):
            if ((x - 17.8) / 7.2) ** 2 + ((y - 24.0) / 3.7) ** 2 <= 1.0:
                seat_top.add((x, y))

    for (x, y) in seat_top:
        for drop in (1, 2, 3, 4):
            if (x, y + drop) not in seat_top:
                seat_front.add((x, y + drop))

    # Render golden seat front bolster
    for (x, y) in sorted(seat_front):
        is_out = any(
            (nx, ny) not in seat_front and (nx, ny) not in seat_top
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1))
        )
        if is_out:
            put(img, x, y, PAL["yellow"][0])
        else:
            if x < 16:
                put(img, x, y, PAL["yellow"][4] if y < 29 else PAL["yellow"][3])
            elif x < 21:
                put(img, x, y, PAL["yellow"][3] if y < 29 else PAL["yellow"][2])
            else:
                put(img, x, y, PAL["yellow"][2] if y < 28 else PAL["orange"][2])

    # Render golden seat top cushion plane
    for (x, y) in sorted(seat_top):
        is_out = any(
            (nx, ny) not in seat_top
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            if (x, y + 1) in seat_front:
                put(img, x, y, PAL["yellow"][5] if x < 19 else PAL["yellow"][4])
            else:
                put(img, x, y, PAL["yellow"][0])
        else:
            d_light = (x - 15.5) * 0.35 + (y - 22.5) * 0.7
            if d_light < -0.6:
                put(img, x, y, PAL["yellow"][5])
            elif d_light < 1.5:
                put(img, x, y, PAL["yellow"][4])
            else:
                put(img, x, y, PAL["yellow"][3])

    # Golden pollen-velvet tufted dimples on the seat top plane
    for tx, ty in ((16, 23), (19, 24), (22, 23)):
        put(img, tx, ty, PAL["orange"][3])
        put(img, tx, ty + 1, PAL["yellow"][5])

    # 5. ONE sheltering rolled ivory arm on the left wrapping around the golden seat
    arm_poly = [
        (4, 17), (8, 17), (12, 22), (13, 25),
        (13, 30), (11, 33), (7, 33), (4, 28), (4, 21),
    ]
    arm_set = {
        (x, y)
        for y in range(17, 34)
        for x in range(3, 15)
        if point_in_poly(x + 0.5, y + 0.5, arm_poly)
    }

    # Soft cast shadow from the left sheltering arm onto the golden cushion
    for y in range(22, 31):
        for x in (13, 14):
            if (x - 1, y) in arm_set and ((x, y) in seat_top or (x, y) in seat_front):
                put(img, x, y, PAL["yellow"][1] if x == 13 else PAL["yellow"][2])

    for (x, y) in sorted(arm_set):
        is_out = any(
            (nx, ny) not in arm_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_out:
            # Blend seamlessly into upper back on top-left while outlining arm contour
            if y <= 19 and (x, y - 1) in back_set and x <= 7:
                put(img, x, y, PAL["cream"][5])
            elif y >= 32 and (x, y + 1) in back_set:
                put(img, x, y, PAL["cream"][3])
            else:
                put(img, x, y, PAL["cream"][0])
        else:
            # Rolled top plane of arm + convex outer ivory wrap
            if y <= 20 + (x - 5) and x >= 5 and y <= 26:
                put(img, x, y, PAL["white"][6] if x <= 9 else PAL["cream"][6])
            elif x <= 7:
                put(img, x, y, PAL["cream"][6] if y < 25 else PAL["cream"][5])
            elif y < 28:
                put(img, x, y, PAL["cream"][5])
            else:
                put(img, x, y, PAL["cream"][4] if y < 31 else PAL["cream"][3])

    # Rolled calla-petal spiral scroll curl at front end of the sheltering arm
    scroll_highlights = [(9, 25), (10, 25), (11, 25), (12, 26), (12, 27), (11, 29), (10, 29), (9, 28)]
    for sx, sy in scroll_highlights:
        put(img, sx, sy, PAL["white"][6] if sy <= 26 else PAL["cream"][5])
    put(img, 10, 27, PAL["cream"][1])
    put(img, 11, 27, PAL["cream"][2])
    put(img, 10, 28, PAL["cream"][2])
    put(img, 11, 26, PAL["cream"][6])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    random.seed(7)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-lily-pad-wheelbarrow", (48, 32), build_lily_pad_wheelbarrow()),
        ("fa-elven-sycamore-sampler-chest", (32, 32), build_sycamore_sampler_chest()),
        ("fa-elven-calla-cradle-chair", (32, 48), build_calla_cradle_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()