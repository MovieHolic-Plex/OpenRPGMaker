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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def draw_contact_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    for x, y in fill_ellipse_mask(w, h, cx, cy, rx, ry):
        set_px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_lily_pad_pool_table():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fol = PAL["foliage"]
    grn = PAL["green"]
    wht = PAL["white"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows on floor
    draw_contact_ellipse(img, 23.0, 27.0, 18.0, 3.0, pav[0])
    draw_contact_ellipse(img, 7.0, 24.2, 3.6, 1.5, ink[0])
    draw_contact_ellipse(img, 39.0, 24.2, 3.6, 1.5, ink[0])
    draw_contact_ellipse(img, 13.5, 29.0, 4.2, 1.6, ink[0])
    draw_contact_ellipse(img, 32.5, 29.0, 4.2, 1.6, ink[0])
    draw_contact_ellipse(img, 23.0, 27.5, 11.0, 1.8, ink[0])

    # Helper for thick green stalk legs
    def draw_green_leg(x0, x1, y_top, y_bot, is_back=False, is_right=False):
        for y in range(y_top, y_bot + 1):
            # Slight flare at the bottom foot pad
            lx0 = x0 - (1 if y == y_bot - 1 else 0)
            lx1 = x1 + (1 if y == y_bot - 1 else 0)
            if y == y_bot:
                lx0, lx1 = x0, x1
            for x in range(lx0, lx1 + 1):
                is_edge = (x == lx0 or x == lx1 or y == y_bot or y == y_top)
                if is_edge:
                    set_px(img, x, y, fol[0])
                else:
                    rel = (x - lx0) / max(1, (lx1 - lx0))
                    if is_back:
                        shade = 3 if rel < 0.38 and not is_right else (2 if rel < 0.7 else 1)
                    else:
                        if rel < 0.28:
                            shade = 4 if is_right else 5
                        elif rel < 0.58:
                            shade = 3 if is_right else 4
                        elif rel < 0.82:
                            shade = 2 if is_right else 3
                        else:
                            shade = 1
                    # Under-apron top shadow
                    if y <= y_top + 2:
                        shade = max(1, shade - 2)
                    # Root-knuckle highlight near foot
                    elif y == y_bot - 1 and rel < 0.5 and not is_back:
                        shade = min(5, shade + 1)
                    set_px(img, x, y, fol[shade])

    # 2. Back legs (behind the lily-pad table body)
    draw_green_leg(5, 9, 15, 24, is_back=True, is_right=False)
    draw_green_leg(37, 41, 15, 24, is_back=True, is_right=True)

    # 3. Lily pad top silhouette with broad right-side V-notch
    cx, cy = 23.2, 10.0
    rx, ry = 21.4, 7.2

    def in_notch(x, y):
        return x >= 38 and abs(y - 10.0) <= (x - 37.3) * 0.33

    top_mask = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0 and not in_notch(x, y):
                top_mask.add((x, y))

    # 4. 3D front face / fleshy ribbed lily-pad underside apron
    apron_mask = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in top_mask:
                continue
            # Deeper front apron in center, shallower inside V-notch so gap stays open
            if x >= 38 and 8 <= y <= 12:
                max_d = 1
            else:
                dist_c = abs(x - cx) / rx
                max_d = 5 if dist_c < 0.65 else 4
            for d in range(1, max_d + 1):
                if (x, y - d) in top_mask:
                    apron_mask.add((x, y))
                    break

    for x, y in apron_mask:
        # Check outer silhouette boundary of apron
        is_bottom_or_side = (
            (x - 1, y) not in apron_mask and (x - 1, y) not in top_mask
            or (x + 1, y) not in apron_mask and (x + 1, y) not in top_mask
            or (x, y + 1) not in apron_mask
        )
        if is_bottom_or_side:
            set_px(img, x, y, fol[0])
        else:
            # Top crease just below rim
            if (x, y - 1) in top_mask:
                set_px(img, x, y, fol[1])
            else:
                # Vertical botanical ribs along front face with top-left to right shading
                nx = (x - cx) / rx
                base = 4 if nx < -0.35 else (3 if nx < 0.25 else 2)
                if x % 4 == 0:
                    shade = min(5, base + 1) if nx < 0.35 else base
                elif x % 4 == 2:
                    shade = max(1, base - 1)
                else:
                    shade = base
                if (x, y + 2) not in apron_mask:
                    shade = max(1, shade - 1)
                set_px(img, x, y, fol[shade])

    # 5. Top surface: raised lily-pad cushion rim + inner green playing bed
    felt_cx, felt_cy = 21.8, 10.0
    felt_rx, felt_ry = 15.2, 4.6
    felt_mask = set()
    for x, y in top_mask:
        fdx = (x - felt_cx) / felt_rx
        fdy = (y - felt_cy) / felt_ry
        if fdx * fdx + fdy * fdy <= 1.0:
            felt_mask.add((x, y))

    for x, y in top_mask:
        # Outer boundary of top plane
        on_outer = any(
            (x + dx, y + dy) not in top_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_outer:
            # Dark outline around exterior; front lip catches light right above apron crease
            if (x, y + 1) in apron_mask and (x, y - 1) in top_mask and (x - 1, y) in top_mask and (x + 1, y) in top_mask:
                nx = (x - cx) / rx
                set_px(img, x, y, fol[5] if nx < 0.15 else fol[4])
            else:
                set_px(img, x, y, fol[0])
        elif (x, y) not in felt_mask:
            # Raised lily-pad cushion rim
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Inner bevel next to playing bed
            adj_felt = any((x + dx, y + dy) in felt_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if adj_felt:
                if ny < 0.0:
                    # South-facing inner cushion wall shaded/mid
                    set_px(img, x, y, fol[2] if nx > 0.1 else fol[3])
                else:
                    # Upward/top-left facing inner cushion edge catches bright highlight
                    set_px(img, x, y, fol[6] if nx < -0.1 else fol[5])
            else:
                light = -0.55 * nx - 0.65 * ny
                if light > 0.35:
                    shade = 6
                elif light > 0.05:
                    shade = 5
                elif light > -0.3:
                    shade = 4
                else:
                    shade = 3
                # Subtle radial leaf-rib texture on the broad rim
                ang = int((math.atan2(y - cy, x - felt_cx) + math.pi) * 7.0)
                if ang % 3 == 0 and shade >= 4:
                    shade -= 1
                set_px(img, x, y, fol[shade])
        else:
            # Recessed emerald pool-table playing bed
            nx = (x - felt_cx) / felt_rx
            ny = (y - felt_cy) / felt_ry
            # Recessed shadow cast by top & left cushion rim
            if (x, y - 1) not in felt_mask or (x - 1, y) not in felt_mask:
                set_px(img, x, y, grn[1])
            else:
                light = -0.35 * nx - 0.45 * ny
                shade = 3 if light > -0.12 else 2
                # Faint lily-pad vein lines radiating from right-notch hub (36, 10)
                vx = x - 36.0
                vy = (y - 10.0) * 2.2
                dist_v = math.hypot(vx, vy)
                if dist_v > 3.0:
                    vang = abs(math.sin(math.atan2(vy, vx) * 4.0))
                    if vang < 0.09 and (x + y) % 2 == 0:
                        shade = min(4, shade + 1)
                set_px(img, x, y, grn[shade])

    # 6. Six round pockets cut into the raised rim
    pockets = [
        (10, 5), (22, 4), (33, 5),
        (10, 14), (22, 15), (33, 14),
    ]
    for px, py in pockets:
        # Rim lip catchlight & dark cut collar
        for dy in range(-1, 3):
            for dx in range(-2, 3):
                tx, ty = px + dx, py + dy
                if (tx, ty) not in top_mask:
                    continue
                if -1 <= dx <= 1 and 0 <= dy <= 1:
                    # Deep round pocket cutout
                    hole_col = ink[0] if (dx == 0 or dy == 0) else fol[0]
                    set_px(img, tx, ty, hole_col)
                elif abs(dx) == 2 and dy in (0, 1):
                    set_px(img, tx, ty, fol[0] if dx < 0 else fol[2])
                elif -1 <= dx <= 1 and dy == -1:
                    if (tx, ty - 1) in top_mask:
                        set_px(img, tx, ty, fol[1])
                elif -1 <= dx <= 1 and dy == 2:
                    if (tx, ty + 1) in top_mask or (tx, ty + 1) in apron_mask:
                        set_px(img, tx, ty, fol[5] if dx <= 0 else fol[4])

    # 7. Front thick green legs overlapping lower apron connection
    draw_green_leg(11, 16, 20, 29, is_back=False, is_right=False)
    draw_green_leg(30, 35, 20, 29, is_back=False, is_right=True)

    # 8. Three lustrous 4x4 circular pearl balls (2-4-4-2 mask) on the playing bed
    pearl_positions = [(13, 8), (26, 7), (19, 9)]
    pearl_rows = [
        (1, 2, [wht[1], wht[0]]),
        (0, 3, [wht[1], wht[6], wht[4], wht[0]]),
        (0, 3, [wht[0], wht[4], wht[2], wht[0]]),
        (1, 2, [wht[0], wht[0]]),
    ]
    for bx, by in pearl_positions:
        # Small drop shadow on the playing surface
        set_px(img, bx + 3, by + 3, grn[0])
        set_px(img, bx + 2, by + 4, grn[1])
        set_px(img, bx + 3, by + 4, grn[1])
        for ry_i, (sx, ex, cols) in enumerate(pearl_rows):
            for idx, cx_i in enumerate(range(sx, ex + 1)):
                set_px(img, bx + cx_i, by + ry_i, cols[idx])

    return img


def draw_sunflower_parade_shield():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yel = PAL["yellow"]
    org = PAL["orange"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque floor contact shadow under stand & shield
    draw_contact_ellipse(img, 15.5, 28.0, 11.2, 2.2, pav[0])
    draw_contact_ellipse(img, 9.0, 28.5, 3.0, 1.3, ink[0])
    draw_contact_ellipse(img, 22.0, 28.5, 3.0, 1.3, ink[0])
    draw_contact_ellipse(img, 15.5, 27.5, 3.2, 1.3, ink[0])
    draw_contact_ellipse(img, 25.5, 26.2, 2.2, 1.1, ink[0])

    # 2. Rear portions of the forked green stand (upper fork tips + rear tripod brace leg)
    # Upper-left fork tip peeking behind top-left petal notch
    upper_left_tip = [
        (10, 1, fol[0]), (11, 1, fol[0]),
        (9, 2, fol[0]), (10, 2, fol[5]), (11, 2, fol[3]), (12, 2, fol[0]),
        (9, 3, fol[0]), (10, 3, fol[4]), (11, 3, fol[2]), (12, 3, fol[0]),
        (10, 4, fol[0]), (11, 4, fol[3]), (12, 4, fol[1]), (13, 4, fol[0]),
        (11, 5, fol[2]), (12, 5, fol[1]),
    ]
    # Upper-right fork tip peeking behind top-right petal notch
    upper_right_tip = [
        (20, 1, fol[0]), (21, 1, fol[0]),
        (19, 2, fol[0]), (20, 2, fol[4]), (21, 2, fol[2]), (22, 2, fol[0]),
        (19, 3, fol[0]), (20, 3, fol[3]), (21, 3, fol[1]), (22, 3, fol[0]),
        (18, 4, fol[0]), (19, 4, fol[3]), (20, 4, fol[1]), (21, 4, fol[0]),
        (19, 5, fol[2]), (20, 5, fol[1]),
    ]
    # Rear tripod prop leg extending back-right
    rear_prop_leg = [
        (23, 21, fol[0]), (24, 21, fol[2]), (25, 21, fol[0]),
        (23, 22, fol[0]), (24, 22, fol[2]), (25, 22, fol[1]), (26, 22, fol[0]),
        (24, 23, fol[0]), (25, 23, fol[2]), (26, 23, fol[1]), (27, 23, fol[0]),
        (24, 24, fol[0]), (25, 24, fol[2]), (26, 24, fol[1]), (27, 24, fol[0]),
        (25, 25, fol[0]), (26, 25, fol[1]), (27, 25, fol[0]),
        (25, 26, fol[0]), (26, 26, fol[0]),
    ]
    for px, py, col in upper_left_tip + upper_right_tip + rear_prop_leg:
        set_px(img, px, py, col)

    # 3. Tilted round shield geometry with 8 distinct blunt yellow petals
    cx, cy = 15.5, 12.2
    v_scale = 0.84
    petal_mask = set()
    petal_info = {}

    for y in range(h):
        for x in range(w):
            u = x - cx
            v = (y - cy) / v_scale
            r = math.hypot(u, v)
            theta = math.atan2(v, u)
            # 8 petals centered at multiples of pi/4 (0, 45, 90, ... degrees)
            sector = (theta + math.pi / 8.0) % (math.pi / 4.0)
            dtheta = abs(sector - math.pi / 8.0)
            petal_idx = int(((theta + math.pi / 8.0) % (2.0 * math.pi)) // (math.pi / 4.0))

            if dtheta <= 0.255:
                # Flat/blunt quartic tip profile
                t = dtheta / 0.255
                r_lim = 12.4 - 0.85 * (t ** 4)
            else:
                # Deep notch between adjacent petals
                nt = (dtheta - 0.255) / (math.pi / 8.0 - 0.255)
                r_lim = 7.0 + (1.0 - nt) * 1.1

            if r <= r_lim:
                petal_mask.add((x, y))
                petal_info[(x, y)] = (u, v, r, dtheta, petal_idx)

    # 3D bottom/side thickness of the tilted parade shield (2 px extrusion)
    rim_wall = set()
    for y in range(h):
        for x in range(w):
            if (x, y) in petal_mask:
                continue
            if (x, y - 1) in petal_mask or (x, y - 2) in petal_mask:
                rim_wall.add((x, y))

    for x, y in rim_wall:
        is_wall_outline = (
            (x, y + 1) not in rim_wall
            or ((x - 1, y) not in rim_wall and (x - 1, y) not in petal_mask)
            or ((x + 1, y) not in rim_wall and (x + 1, y) not in petal_mask)
        )
        if is_wall_outline:
            set_px(img, x, y, yel[0])
        else:
            set_px(img, x, y, yel[2] if x < cx else org[1])

    # Paint the 8 blunt yellow petals
    for x, y in petal_mask:
        u, v, r, dtheta, p_idx = petal_info[(x, y)]
        on_edge = any(
            (x + dx, y + dy) not in petal_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            # Crisp dark outline on outer perimeter; brighter bevel right above 3D front thickness
            if (x, y + 1) in rim_wall and (x, y - 1) in petal_mask and (x - 1, y) in petal_mask and (x + 1, y) in petal_mask:
                set_px(img, x, y, yel[4] if x < cx else yel[2])
            else:
                set_px(img, x, y, yel[0])
        else:
            # Directional top-left lighting across the tilted shield face
            light = (-0.58 * (u / 12.4) - 0.68 * (v / 12.4))
            # Warm golden-orange inner halo around the central boss
            if r < 7.9:
                set_px(img, x, y, org[3] if light > -0.05 else org[2])
            else:
                if light > 0.36:
                    col = yel[5] if dtheta < 0.11 else yel[4]
                elif light > 0.05:
                    col = yel[4] if dtheta < 0.09 else yel[3]
                elif light > -0.28:
                    col = yel[3] if dtheta < 0.10 else yel[2]
                else:
                    col = yel[2] if dtheta < 0.08 else org[2]
                set_px(img, x, y, col)

    # 4. Thick brown central boss (base collar + protruding 3D textured dome)
    collar_cx, collar_cy = 15.5, 12.3
    collar_rx, collar_ry = 6.6, 5.5
    collar_mask = fill_ellipse_mask(w, h, collar_cx, collar_cy, collar_rx, collar_ry)

    for x, y in collar_mask:
        on_edge = any(
            (x + dx, y + dy) not in collar_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            set_px(img, x, y, wod[0])
        else:
            set_px(img, x, y, wod[2] if x < collar_cx else wod[1])

    # Protruding dome shifted slightly up-left along the tilted shield normal for thick 3D depth
    boss_cx, boss_cy = 15.3, 11.2
    boss_rx, boss_ry = 5.5, 4.7
    boss_mask = fill_ellipse_mask(w, h, boss_cx, boss_cy, boss_rx, boss_ry)

    for x, y in boss_mask:
        on_edge = any(
            (x + dx, y + dy) not in boss_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            # Top-left rim merges softly with dark wood outline; bottom-right forms deep dome shadow
            set_px(img, x, y, wod[1] if (x < boss_cx and y < boss_cy) else wod[0])
        else:
            nx = (x - boss_cx) / boss_rx
            ny = (y - boss_cy) / boss_ry
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            dot = -0.48 * nx - 0.56 * ny + 0.67 * nz
            # Sunflower seed-boss diamond stipple texture
            stipple = -0.07 if ((x + y) % 2 == 1) else 0.05
            val = dot + stipple
            if val > 0.82:
                col = ced[5]
            elif val > 0.64:
                col = ced[4]
            elif val > 0.44:
                col = wod[4]
            elif val > 0.24:
                col = wod[3]
            else:
                col = wod[2]
            set_px(img, x, y, col)

    # 5. Front forked green stand base, split branches, and upturned cradle hooks
    stand_pixels = {}

    def put_stand(x, y, c):
        stand_pixels[(x, y)] = c

    # Central fork junction under bottom petal (y = 23..27)
    for y in range(23, 28):
        for x in range(13, 19):
            if y == 23 and x in (13, 18):
                continue
            put_stand(x, y, fol[3] if x < 16 else fol[2])

    # Left fork branch + foot (x = 7..13, y = 25..29) + upturned cradle hook (x = 8..10, y = 20..25)
    for x, y in [
        (11, 25), (12, 25), (13, 25),
        (9, 26), (10, 26), (11, 26), (12, 26),
        (8, 27), (9, 27), (10, 27), (11, 27),
        (7, 28), (8, 28), (9, 28), (10, 28),
        (7, 29), (8, 29), (9, 29),
    ]:
        put_stand(x, y, fol[4] if x <= 9 else fol[3])

    for y in range(20, 26):
        for x in range(8, 11):
            if y == 20 and x == 10:
                continue
            put_stand(x, y, fol[5] if x == 8 else fol[3])

    # Right fork branch + foot (x = 18..24, y = 25..29) + upturned cradle hook (x = 21..23, y = 20..25)
    for x, y in [
        (18, 25), (19, 25), (20, 25),
        (19, 26), (20, 26), (21, 26), (22, 26),
        (20, 27), (21, 27), (22, 27), (23, 27),
        (21, 28), (22, 28), (23, 28), (24, 28),
        (22, 29), (23, 29), (24, 29),
    ]:
        put_stand(x, y, fol[3] if x <= 21 else fol[2])

    for y in range(20, 26):
        for x in range(21, 24):
            if y == 20 and x == 21:
                continue
            put_stand(x, y, fol[4] if x == 21 else fol[2])

    # Outline all front stand pixels cleanly with foliage[0], then shade interior highlights
    front_mask = set(stand_pixels.keys())
    for x, y in front_mask:
        on_edge = any(
            (x + dx, y + dy) not in front_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            set_px(img, x, y, fol[0])
        else:
            col = stand_pixels[(x, y)]
            # Top-left catchlight on cradle hooks & left leg ridge
            if (x == 9 and 21 <= y <= 24) or (x == 9 and y == 27) or (x == 15 and y == 24):
                col = fol[5]
            elif y >= 27 and x >= 22:
                col = fol[1]
            set_px(img, x, y, col)

    # Bright tip highlights inside the top of the two front cradle hooks so they pop over the petals
    set_px(img, 9, 21, fol[5])
    set_px(img, 22, 21, fol[4])

    return img


def draw_walnut_baby_walker():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wod = PAL["wood"]
    ced = PAL["cedar"]
    dkw = PAL["darkwood"]
    crm = PAL["cream"]
    red = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque floor contact shadows
    draw_contact_ellipse(img, 15.5, 26.2, 11.2, 2.8, pav[0])
    draw_contact_ellipse(img, 5.0, 24.8, 2.8, 1.2, ink[0])
    draw_contact_ellipse(img, 26.0, 24.8, 2.8, 1.2, ink[0])
    draw_contact_ellipse(img, 10.0, 28.5, 3.0, 1.2, ink[0])
    draw_contact_ellipse(img, 21.0, 28.5, 3.0, 1.2, ink[0])
    draw_contact_ellipse(img, 15.5, 26.5, 5.5, 1.4, ink[0])

    def draw_short_wood_leg(x0, y0, y1, is_right=False):
        for y in range(y0, y1 + 1):
            for x in range(x0, x0 + 3):
                if x == x0 or x == x0 + 2:
                    set_px(img, x, y, wod[0])
                else:
                    if y <= y0 + 1:
                        set_px(img, x, y, wod[2])
                    else:
                        set_px(img, x, y, wod[3] if is_right else ced[4])

    def draw_berry_wheel(cx_w, cy_w, is_back=False, is_right=False):
        # 5x5 round berry wheel (3-5-5-5-3 circle)
        wheel_pts = set()
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                wheel_pts.add((cx_w + dx, cy_w + dy))

        for x, y in wheel_pts:
            on_edge = any(
                (x + dx, y + dy) not in wheel_pts
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if on_edge:
                set_px(img, x, y, red[0])
            else:
                dx = x - cx_w
                dy = y - cy_w
                if dx == 0 and dy == 0:
                    # Subtle berry wheel hub dimple
                    set_px(img, x, y, red[1] if is_back else red[2])
                elif dx == -1 and dy == -1:
                    set_px(img, x, y, red[4] if (is_back and is_right) else red[5])
                elif (dx == 0 and dy == -1) or (dx == -1 and dy == 0):
                    set_px(img, x, y, red[3] if is_back else red[4])
                elif (dx == 1 and dy == -1) or (dx == -1 and dy == 1):
                    set_px(img, x, y, red[2] if is_back else red[3])
                else:
                    set_px(img, x, y, red[1] if (dx == 1 and dy == 1) or is_back else red[2])

    # 2. Back short legs and round red berry wheels
    draw_short_wood_leg(4, 16, 21, is_right=False)
    draw_berry_wheel(5, 22, is_back=True, is_right=False)

    draw_short_wood_leg(25, 16, 21, is_right=True)
    draw_berry_wheel(26, 22, is_back=True, is_right=True)

    # 3. Hollow walnut half body (3D furrowed bowl + top cut plane)
    cx, top_cy = 15.5, 8.5
    rx, top_ry = 12.5, 5.0
    bowl_depth = 13.8

    walnut_mask = set()
    top_plane_mask = set()

    for x in range(w):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        # Slight organic walnut taper toward the two ends
        profile = math.sqrt(max(0.0, 1.0 - nx * nx))
        pinch = 1.0 - 0.05 * math.cos(nx * math.pi * 2.0)
        y_top_back = top_cy - top_ry * profile * pinch
        y_top_front = top_cy + top_ry * profile * pinch
        y_bowl_bot = top_cy + bowl_depth * (profile ** 0.88)

        for y in range(h):
            if y_top_back <= y <= y_bowl_bot:
                walnut_mask.add((x, y))
            if y_top_back <= y <= y_top_front:
                top_plane_mask.add((x, y))

    # Paint the outer walnut half-shell bowl with wrinkled convolutions & central suture seam
    furrow_pits = {
        (8, 14), (9, 15), (7, 17), (11, 16), (12, 18), (10, 19), (13, 20),
        (19, 16), (20, 15), (22, 15), (18, 19), (21, 18), (23, 17), (19, 20),
    }
    furrow_ridges = {(px, py - 1) for px, py in furrow_pits} | {(px - 1, py) for px, py in furrow_pits}

    for x, y in walnut_mask:
        on_edge = any(
            (x + dx, y + dy) not in walnut_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            set_px(img, x, y, wod[0])
        elif (x, y) in top_plane_mask:
            # Wooden shell rim around the cream seat cushion
            nx = (x - cx) / rx
            ny = (y - top_cy) / top_ry
            set_px(img, x, y, ced[4] if (nx + ny < 0.1) else wod[4])
        else:
            # 3D curved front face of the walnut bowl
            nx = (x - cx) / rx
            ny = (y - 11.5) / 11.0
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny * 0.75)))
            dot = -0.52 * nx - 0.42 * ny + 0.74 * nz

            # Central vertical walnut suture flange at x = 15..16
            if x == 15:
                dot += 0.18
            elif x == 16:
                dot -= 0.16
            elif (x, y) in furrow_pits:
                dot -= 0.24
            elif (x, y) in furrow_ridges:
                dot += 0.14

            if dot > 0.74:
                col = ced[5]
            elif dot > 0.54:
                col = ced[4]
            elif dot > 0.34:
                col = wod[4]
            elif dot > 0.14:
                col = wod[3]
            elif dot > -0.08:
                col = wod[2]
            else:
                col = wod[1]
            set_px(img, x, y, col)

    # Subtle highlight ridge along the front cut rim of the walnut shell just outside the cushion
    for x, y in top_plane_mask:
        if (x, y + 1) in walnut_mask and (x, y + 1) not in top_plane_mask:
            if 4 < x < 27:
                set_px(img, x, y, ced[4] if x < 17 else wod[4])
                if (x, y + 2) in walnut_mask:
                    set_px(img, x, y + 1, wod[2] if x < 17 else wod[1])

    # 4. Plump cream padded seat cushion ring & hollow interior seat opening
    cush_cx, cush_cy = 15.5, 8.3
    cush_rx, cush_ry = 10.4, 4.3
    hole_cx, hole_cy = 15.5, 8.5
    hole_rx, hole_ry = 6.6, 2.4

    cush_mask = fill_ellipse_mask(w, h, cush_cx, cush_cy, cush_rx, cush_ry)
    hole_mask = fill_ellipse_mask(w, h, hole_cx, hole_cy, hole_rx, hole_ry)
    ring_mask = cush_mask - hole_mask

    for x, y in ring_mask:
        on_outer = any(
            (x + dx, y + dy) not in cush_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        on_inner = any(
            (x + dx, y + dy) in hole_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_outer:
            set_px(img, x, y, crm[0])
        elif on_inner and y < hole_cy:
            # Dark inner lip framing the hollow opening
            set_px(img, x, y, crm[1] if x < hole_cx else crm[0])
        else:
            nx = (x - cush_cx) / cush_rx
            ny = (y - cush_cy) / cush_ry
            light = -0.50 * nx - 0.45 * ny
            # Puffed bolster highlight along top-left & front cushion roll
            if on_inner and y >= hole_cy:
                shade = 5 if nx < 0.2 else 4
            elif light > 0.28:
                shade = 6
            elif light > 0.0:
                shade = 5
            elif light > -0.32:
                shade = 4
            else:
                shade = 3

            # Tufted pleat stitches spaced around the padded bolster
            if x in (9, 13, 18, 22) and not on_inner:
                shade = max(2, shade - 2)
            set_px(img, x, y, crm[shade])

    # Paint the hollow interior of the walnut shell + baby-walker padded saddle strap
    for x, y in hole_mask:
        # Little cream padded crotch/seat divider at the bottom center of the opening
        if x in (15, 16) and y >= 9:
            set_px(img, x, y, crm[4] if x == 15 else crm[3])
        elif x in (14, 17) and y == 10:
            set_px(img, x, y, crm[1])
        else:
            # Deep hollow walnut cavity shaded darker under top-left overhang, warmer on inner right wall
            if (x, y - 1) not in hole_mask or x <= 12:
                set_px(img, x, y, dkw[0])
            elif x <= 17:
                set_px(img, x, y, dkw[1])
            else:
                set_px(img, x, y, dkw[2] if y >= 8 else dkw[1])

    # 5. Front short wooden legs tipped with round red berry wheels
    draw_short_wood_leg(9, 20, 24, is_right=False)
    draw_berry_wheel(10, 26, is_back=False, is_right=False)

    draw_short_wood_leg(20, 20, 24, is_right=True)
    draw_berry_wheel(21, 26, is_back=False, is_right=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lily-pad-pool-table", (48, 32), draw_lily_pad_pool_table()),
        ("fa-sunflower-parade-shield", (32, 32), draw_sunflower_parade_shield()),
        ("fa-walnut-baby-walker", (32, 32), draw_walnut_baby_walker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()