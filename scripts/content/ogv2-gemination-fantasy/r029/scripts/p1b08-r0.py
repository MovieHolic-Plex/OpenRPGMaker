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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_rect(draw, x0, y0, x1, y1, color):
    if x0 <= x1 and y0 <= y1:
        draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_stone_storm_anchor():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)
    rng = random.Random(1001)

    ink = PAL["ink"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    cedar = PAL["cedar"]

    # 1. Soft ground contact shadow under the sand mound
    for x in range(5, 27):
        put_px(px, w, h, x, 29, ink[1])
    for x in range(8, 24):
        put_px(px, w, h, x, 29, ink[0])
        put_px(px, w, h, x, 30, ink[1])

    # 2. Sand mound cradling the leaning basalt anchor from behind and below
    sand_mask = set()
    for x in range(2, 30):
        dx_norm = (x - 15.5) / 14.0
        top_y = int(round(16.2 + 4.8 * (dx_norm ** 2) - 0.8 * math.sin((x - 3) * 0.45)))
        bot_y = int(round(28.4 - 3.2 * (dx_norm ** 2)))
        for y in range(top_y, bot_y + 1):
            sand_mask.add((x, y))

    for (x, y) in sand_mask:
        is_edge = any((x + dx, y + dy) not in sand_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(px, w, h, x, y, cream[0])
        else:
            # Top-left lighting across sand dune ripples
            light = (15.5 - x) * 0.11 + (23.0 - y) * 0.25 + 0.35 * math.sin(x * 0.55 + y * 0.8)
            if x >= 22 and y <= 25:
                # Cast shadow from the leaning basalt slab on the right sand slope
                shade = 1 if x <= 26 else 2
            elif light > 1.5:
                shade = 6
            elif light > 0.7:
                shade = 5
            elif light > -0.2:
                shade = 4
            elif light > -1.0:
                shade = 3
            else:
                shade = 2
            put_px(px, w, h, x, y, cream[shade])

    # Subtle sand grain texture
    for _ in range(18):
        gx = rng.randint(4, 27)
        gy = rng.randint(19, 27)
        if (gx, gy) in sand_mask and px[gx, gy] != cream[0]:
            if gx < 14 and gy < 25:
                put_px(px, w, h, gx, gy, cream[6])
            elif gx > 20:
                put_px(px, w, h, gx, gy, cream[2])

    # 3. Back segment of thick rope trailing behind the upper stone shoulder into sand
    back_rope_pts = [(16, 7), (18, 7), (20, 8), (21, 10), (22, 12), (23, 15), (23, 17)]
    back_rope = set()
    for rx, ry in back_rope_pts:
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) <= 2:
                    back_rope.add((rx + dx, ry + dy))
    for (x, y) in back_rope:
        is_edge = any((x + dx, y + dy) not in back_rope for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(px, w, h, x, y, cedar[0])
        else:
            shade = 3 if (x + y) % 2 == 0 else 2
            put_px(px, w, h, x, y, cedar[shade])

    # 4. Triangular dark basalt slab leaning back into the sand (3/4 top-down thickness)
    front_bounds = {}
    for y in range(5, 25):
        t = (y - 5) / 19.0
        xl = int(round(11.4 - 8.2 * t))
        xr = int(round(17.2 + 7.8 * t))
        front_bounds[y] = (xl, xr)

    slab_pixels = {}

    # Top thickness plane (3/4 view of upper bevel leaning away)
    for x in range(12, 19):
        slab_pixels[(x, 3)] = "top"
    for x in range(11, 20):
        slab_pixels[(x, 4)] = "top"

    # Left lit chamfer bevel, broad tilted front face, and dark right side thickness plane
    for y in range(5, 25):
        xl, xr = front_bounds[y]
        slab_pixels[(xl - 1, y)] = "left_bevel"
        for x in range(xl, xr + 1):
            slab_pixels[(x, y)] = "front"
        max_side = 3 if y >= 7 else 2
        for s in range(1, max_side + 1):
            if y <= 23:
                slab_pixels[(xr + s, y)] = "right_side"

    # Render basalt slab body and material outline (kuro[0])
    for (x, y), plane in slab_pixels.items():
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in slab_pixels:
                if dy == 1 and y >= 24:
                    continue
                is_outline = True
                break
        if is_outline:
            put_px(px, w, h, x, y, kuro[0])
            continue

        if plane == "top":
            shade = 6 if x <= 16 else 5
        elif plane == "left_bevel":
            shade = 6 if y <= 15 else 5
        elif plane == "right_side":
            xl, xr = front_bounds[y]
            shade = 2 if (x == xr + 1 and y <= 14) else 1
        else:
            xl, xr = front_bounds[y]
            if y == 5:
                shade = 6 if x <= 15 else 5
            elif x == xl:
                shade = 5 if y <= 16 else 4
            elif x == xr:
                shade = 3 if y <= 13 else 2
            else:
                val = (14.5 - x) * 0.14 + (14.0 - y) * 0.12
                if val > 0.75:
                    shade = 5
                elif val > -0.25:
                    shade = 4
                elif val > -1.2:
                    shade = 3
                else:
                    shade = 2
        put_px(px, w, h, x, y, kuro[shade])

    # Chiseled basalt fracture lines and surface facets
    fractures = [
        ((10, 13), kuro[1]), ((11, 14), kuro[1]), ((10, 14), kuro[5]),
        ((18, 12), kuro[1]), ((19, 13), kuro[1]), ((19, 14), kuro[5]),
        ((14, 21), kuro[1]), ((14, 22), kuro[5]),
    ]
    for (fx, fy), col in fractures:
        if (fx, fy) in slab_pixels:
            put_px(px, w, h, fx, fy, col)

    # 5. Two square holes carved cleanly through the broad lower face
    for hx in (8, 16):
        hy = 16
        for dy in range(5):
            for dx in range(5):
                x, y = hx + dx, hy + dy
                if dx in (0, 4) or dy in (0, 4):
                    put_px(px, w, h, x, y, kuro[0])
                elif dy == 1 or dx == 1:
                    # 3D inner basalt thickness wall inside the hole
                    put_px(px, w, h, x, y, kuro[1] if (dx == 1 and dy == 1) else kuro[2])
                else:
                    # Sand mound behind the leaning slab visible through the square opening
                    sand_col = cream[1] if (dx == 2 and dy == 2) else cream[2]
                    put_px(px, w, h, x, y, sand_col)
        # Catchlight on bottom and right outer stone lip of each square hole
        for dx in range(1, 5):
            put_px(px, w, h, hx + dx, hy + 5, kuro[5])
        for dy in range(1, 5):
            put_px(px, w, h, hx + 5, hy + dy, kuro[4])

    # 6. Upper hole near the apex
    for dy in range(4):
        for dx in range(4):
            x, y = 13 + dx, 8 + dy
            if dx in (0, 3) or dy in (0, 3):
                put_px(px, w, h, x, y, kuro[0])
            else:
                put_px(px, w, h, x, y, kuro[1])
    put_px(px, w, h, 17, 9, kuro[5])
    put_px(px, w, h, 17, 10, kuro[5])

    # 7. Sand ridge lapping up against the sunken lower edge of the leaning slab
    for x in range(3, 27):
        crevice_y = 24 if 6 <= x <= 23 else 23
        put_px(px, w, h, x, crevice_y, cream[0] if x >= 15 else cream[1])
        lip_shade = 5 if x < 12 else (4 if x < 19 else 3)
        put_px(px, w, h, x, crevice_y + 1, cream[lip_shade])

    # 8. Thick braided hawser rope emerging from upper hole and trailing across left shoulder onto sand
    waypoints = [
        (14.5, 9.6),
        (12.2, 10.4),
        (9.5, 11.4),
        (6.8, 12.8),
        (5.2, 15.2),
        (4.7, 18.2),
        (5.0, 21.5),
        (6.5, 24.5),
        (9.5, 26.2),
        (13.2, 26.8),
        (16.8, 26.8),
    ]
    front_rope = {}
    steps = 60
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = 1.65 if not (i == 0 and u < 0.4) else 1.35
            for py in range(int(cy - 3), int(cy + 4)):
                for px_i in range(int(cx - 3), int(cx + 4)):
                    dist = math.hypot(px_i - cx, py - cy)
                    if dist <= rad:
                        prev = front_rope.get((px_i, py), 99.0)
                        if dist < prev:
                            front_rope[(px_i, py)] = dist

    # Soft cast shadow from the rope onto basalt and sand
    for (rx, ry) in front_rope:
        sx, sy = rx + 1, ry + 2
        if (sx, sy) not in front_rope and 0 <= sx < w and 0 <= sy < h:
            if (sx, sy) in slab_pixels and px[sx, sy] not in (kuro[0], cream[1], cream[2]):
                # Keep square holes untouched
                if not ((8 <= sx <= 12 or 16 <= sx <= 20) and 16 <= sy <= 20):
                    put_px(px, w, h, sx, sy, kuro[1])
            elif (sx, sy) in sand_mask and px[sx, sy] != cream[0]:
                put_px(px, w, h, sx, sy, cream[1])

    # Render front rope with twisted strand highlights and cedar[0] outline
    for (x, y) in front_rope:
        is_edge = any((x + dx, y + dy) not in front_rope for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Blend cleanly into the upper hole opening without sealing off the hole rim weirdly
            if 14 <= x <= 15 and 9 <= y <= 10:
                put_px(px, w, h, x, y, cedar[3])
            else:
                put_px(px, w, h, x, y, cedar[0])
        else:
            twist = (x * 2 + y) % 4
            top_lit = (x, y - 1) not in front_rope or (x - 1, y) not in front_rope
            if twist == 0:
                shade = 2
            elif top_lit:
                shade = 6 if twist == 2 else 5
            else:
                shade = 4 if twist in (1, 2) else 3
            put_px(px, w, h, x, y, cedar[shade])

    # Frayed rope tip on the sand
    put_px(px, w, h, 18, 26, cedar[0])
    put_px(px, w, h, 18, 27, cedar[4])
    put_px(px, w, h, 19, 27, cedar[0])
    put_px(px, w, h, 18, 28, cedar[0])

    return img


def draw_smugglers_false_bottom():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    teal = PAL["teal"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]
    steel = PAL["steel"]

    # 1. Ground contact shadows under crate and pulled-out secret drawer
    fill_rect(draw, 5, 25, 41, 25, ink[0])
    fill_rect(draw, 4, 24, 4, 25, ink[1])
    fill_rect(draw, 42, 24, 42, 25, ink[1])
    fill_rect(draw, 6, 26, 10, 26, ink[1])
    fill_rect(draw, 36, 26, 40, 26, ink[1])
    fill_rect(draw, 10, 29, 36, 29, ink[0])
    fill_rect(draw, 9, 28, 9, 29, ink[1])
    fill_rect(draw, 37, 28, 37, 29, ink[1])
    fill_rect(draw, 12, 30, 34, 30, ink[1])

    # 2. Teal shipping crate body (x=4..42, y=3..24)
    # Outer teal[0] frame
    fill_rect(draw, 4, 3, 42, 24, teal[0])

    # Top rim of open crate (3/4 top plane y=3..13)
    fill_rect(draw, 5, 4, 41, 4, teal[4])
    fill_rect(draw, 6, 4, 22, 4, teal[5])
    fill_rect(draw, 33, 4, 41, 4, teal[3])
    # Left top rim
    fill_rect(draw, 5, 4, 7, 12, teal[4])
    fill_rect(draw, 5, 4, 5, 11, teal[5])
    # Right top rim
    fill_rect(draw, 39, 4, 41, 12, teal[2])
    fill_rect(draw, 39, 4, 39, 11, teal[3])
    # Inner dark opening of crate
    fill_rect(draw, 7, 5, 39, 12, wood[0])
    # Inner right/back crate wall peek
    fill_rect(draw, 24, 5, 38, 6, wood[1])
    fill_rect(draw, 37, 6, 38, 11, wood[1])

    # Crate front wall (y=14..23)
    fill_rect(draw, 5, 14, 41, 23, teal[2])
    # Top plank highlight & plank horizontal divisions
    fill_rect(draw, 9, 14, 28, 14, teal[4])
    fill_rect(draw, 29, 14, 37, 14, teal[3])
    fill_rect(draw, 9, 15, 25, 16, teal[3])
    fill_rect(draw, 9, 17, 37, 17, teal[1])
    fill_rect(draw, 9, 18, 37, 18, teal[0])
    # Lower plank flanking the drawer cutout
    fill_rect(draw, 9, 19, 10, 23, teal[2])
    fill_rect(draw, 36, 19, 37, 23, teal[1])

    # Left reinforced vertical corner post (x=5..8)
    fill_rect(draw, 5, 14, 7, 23, teal[3])
    fill_rect(draw, 5, 14, 5, 23, teal[4])
    fill_rect(draw, 8, 14, 8, 23, teal[0])
    # Right reinforced vertical corner post (x=38..41)
    fill_rect(draw, 38, 14, 38, 23, teal[0])
    fill_rect(draw, 39, 14, 40, 23, teal[2])
    fill_rect(draw, 41, 14, 41, 23, teal[1])

    # Corner nails on front posts
    for ny in (15, 22):
        put_px(px, w, h, 6, ny, steel[4])
        put_px(px, w, h, 40, ny, steel[3])

    # Front rim of open crate top (drawn before lifted left edge or overlapping cleanly)
    fill_rect(draw, 5, 12, 41, 12, teal[4])
    fill_rect(draw, 28, 12, 41, 12, teal[3])
    fill_rect(draw, 4, 13, 42, 13, teal[0])

    # 3. Tilted wooden false floor inside the open top (propped up on left, sloping down right)
    # Secret metallic glint deep inside the dark gap under the raised left edge
    put_px(px, w, h, 12, 11, steel[4])
    put_px(px, w, h, 13, 11, steel[5])
    put_px(px, w, h, 14, 11, steel[3])

    floor_mask = {}
    for x in range(8, 37):
        t = (x - 8) / 28.0
        y_top = int(round(2.0 + 4.2 * t))
        y_bot = int(round(9.4 + 2.6 * t))
        for y in range(y_top, min(y_bot, 11) + 1):
            if y == y_bot and y <= 11:
                floor_mask[(x, y)] = "thickness"
            else:
                floor_mask[(x, y)] = "top"

    for (x, y), part in floor_mask.items():
        is_edge = any((x + dx, y + dy) not in floor_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            if y == 11 and (x, 12) not in floor_mask:
                put_px(px, w, h, x, y, cedar[0])
            else:
                put_px(px, w, h, x, y, cedar[0])
            continue

        t = (x - 8) / 28.0
        seam1 = int(round(4.5 + 3.6 * t))
        seam2 = int(round(7.0 + 3.1 * t))
        if part == "thickness":
            put_px(px, w, h, x, y, cedar[2] if x < 22 else cedar[1])
        elif y == seam1 or y == seam2:
            put_px(px, w, h, x, y, cedar[2])
        else:
            light = (22 - x) * 0.08 + (7 - y) * 0.22
            if light > 1.1:
                shade = 6
            elif light > 0.35:
                shade = 5
            elif light > -0.45:
                shade = 4
            else:
                shade = 3
            put_px(px, w, h, x, y, cedar[shade])

    # 4. Bright oranges resting and rolling on top of the tilted false floor
    oranges = [
        (14, 4, True),
        (21, 5, False),
        (28, 7, True),
        (33, 9, False),
        (17, 7, False),
        (24, 8, True),
        (30, 9, False),
    ]
    for ox, oy, has_leaf in oranges:
        # Soft shadow on tilted planks to the bottom-right of each orange
        if (ox + 2, oy + 2) in floor_mask and px[ox + 2, oy + 2] != cedar[0]:
            put_px(px, w, h, ox + 2, oy + 2, cedar[1])
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                dist2 = dx * dx + dy * dy
                if dist2 <= 5:
                    px_x, px_y = ox + dx, oy + dy
                    if px_y >= 12:
                        continue
                    if dist2 >= 4:
                        put_px(px, w, h, px_x, px_y, orange[0])
                    elif dx == -1 and dy == -1:
                        put_px(px, w, h, px_x, px_y, orange[5])
                    elif dx <= 0 and dy <= 0:
                        put_px(px, w, h, px_x, px_y, orange[4])
                    elif dx + dy <= 1:
                        put_px(px, w, h, px_x, px_y, orange[3])
                    else:
                        put_px(px, w, h, px_x, px_y, orange[2] if dx < 1 else orange[1])
        if has_leaf and oy - 2 < 12:
            put_px(px, w, h, ox, oy - 2, foliage[1])
            put_px(px, w, h, ox + 1, oy - 2, foliage[4])

    # Restore crate front inner rim line cleanly in front of deepest oranges
    for x in range(8, 39):
        if px[x, 12] not in (teal[4], teal[3], teal[0]):
            put_px(px, w, h, x, 12, teal[4] if x < 28 else teal[3])
    fill_rect(draw, 4, 13, 42, 13, teal[0])

    # 5. Shallow drawer of silver bars pulled halfway out of the lower front (x=10..36, y=18..28)
    fill_rect(draw, 10, 18, 36, 28, wood[0])
    # Left & right wooden drawer side rails (3/4 top edge visible from y=19..24)
    fill_rect(draw, 11, 19, 11, 24, wood[5])
    put_px(px, w, h, 11, 19, wood[3])
    fill_rect(draw, 35, 19, 35, 24, wood[3])
    put_px(px, w, h, 35, 19, wood[2])
    # Dark interior bed of drawer
    fill_rect(draw, 12, 19, 34, 24, wood[1])
    fill_rect(draw, 34, 19, 34, 24, wood[0])

    # Four gleaming beveled silver bullion bars packed side-by-side (x=13..33, y=19..24)
    fill_rect(draw, 13, 18, 33, 24, steel[0])
    bar_starts = [14, 19, 24, 29]
    for bx in bar_starts:
        # Back bevel emerging from crate slot shadow
        put_px(px, w, h, bx, 19, steel[3])
        put_px(px, w, h, bx + 1, 19, steel[4])
        put_px(px, w, h, bx + 2, 19, steel[4])
        put_px(px, w, h, bx + 3, 19, steel[2])
        # Raised gleaming top face with diagonal specular highlight
        put_px(px, w, h, bx, 20, steel[5])
        put_px(px, w, h, bx + 1, 20, steel[6])
        put_px(px, w, h, bx + 2, 20, steel[6])
        put_px(px, w, h, bx + 3, 20, steel[3])

        put_px(px, w, h, bx, 21, steel[5])
        put_px(px, w, h, bx + 1, 21, steel[6])
        put_px(px, w, h, bx + 2, 21, steel[5])
        put_px(px, w, h, bx + 3, 21, steel[3])

        put_px(px, w, h, bx, 22, steel[4])
        put_px(px, w, h, bx + 1, 22, steel[5])
        put_px(px, w, h, bx + 2, 22, steel[5])
        put_px(px, w, h, bx + 3, 22, steel[3])
        # Sloped front bevel of ingot
        put_px(px, w, h, bx, 23, steel[2])
        put_px(px, w, h, bx + 1, 23, steel[3])
        put_px(px, w, h, bx + 2, 23, steel[3])
        put_px(px, w, h, bx + 3, 23, steel[1])

    # Disguised teal drawer front panel (y=25..28, x=10..36)
    fill_rect(draw, 10, 25, 36, 28, teal[0])
    fill_rect(draw, 11, 25, 25, 25, teal[4])
    fill_rect(draw, 26, 25, 35, 25, teal[3])
    fill_rect(draw, 11, 26, 24, 27, teal[3])
    fill_rect(draw, 25, 26, 33, 27, teal[2])
    fill_rect(draw, 34, 26, 35, 27, teal[1])

    # Steel pull handle centered on the shallow drawer front
    fill_rect(draw, 20, 26, 26, 27, steel[0])
    put_px(px, w, h, 21, 26, steel[4])
    put_px(px, w, h, 22, 26, steel[6])
    put_px(px, w, h, 23, 26, steel[6])
    put_px(px, w, h, 24, 26, steel[5])
    put_px(px, w, h, 25, 26, steel[3])

    return img


def draw_scallop_cabin_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    teak = PAL["floorwood"]

    # 1. Soft opaque contact shadow on the cabin floor
    for y in range(40, 47):
        for x in range(4, 28):
            dx = (x - 15.5) / 12.0
            dy = (y - 43.2) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(px, w, h, x, y, ink[0] if d < 0.62 else ink[1])

    # 2. Broad ivory scallop shell forming the fan-shaped backrest (y=2..22, x=2..29)
    cx, cy = 15.5, 27.5
    rx_scale, ry_scale = 16.8, 23.6
    max_ang = 1.03

    def scallop_info(x, y_val):
        if y_val > 22.5 or y_val < 1.5:
            return None
        dx = (x - cx) / rx_scale
        dy = (cy - y_val) / ry_scale
        if dy <= 0.12:
            return None
        ang = math.atan2(dx, dy)
        if abs(ang) > max_ang:
            return None
        u = (ang + max_ang) / (2.0 * max_ang) * 7.0
        rib_idx = min(6, max(0, int(u)))
        f = u - rib_idx
        lobe = 0.055 * math.sin(math.pi * f)
        r = math.hypot(dx, dy)
        r_limit = 0.96 + lobe
        if r <= r_limit:
            return (r, r_limit, u, rib_idx, f, ang)
        return None

    inner_shell = {}
    rim_shell = set()
    for y in range(2, 23):
        for x in range(1, 31):
            info_front = scallop_info(x, y + 1.6)
            info_back = scallop_info(x, y)
            if info_front is not None:
                inner_shell[(x, y)] = info_front
            elif info_back is not None:
                rim_shell.add((x, y))

    all_shell = set(inner_shell.keys()) | rim_shell

    for (x, y) in all_shell:
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in all_shell:
                if dy == 1 and y >= 22:
                    continue
                is_outline = True
                break
        if is_outline:
            put_px(px, w, h, x, y, cream[0])
            continue

        if (x, y) in rim_shell:
            # 3/4 upper thickness rim of the scallop lobes catching top-left light
            if x < 16:
                shade = 6
            elif x < 24:
                shade = 5
            else:
                shade = 4
            put_px(px, w, h, x, y, cream[shade])
        else:
            r, r_limit, u, rib_idx, f, ang = inner_shell[(x, y)]
            # 7 radial fluted ribs & grooves with top-left illumination
            global_bias = -0.55 * (ang / max_ang)
            if f < 0.14 or f > 0.88:
                val = 2.1 + global_bias
            elif f < 0.46:
                val = 5.4 + global_bias
            elif f < 0.68:
                val = 4.3 + global_bias
            else:
                val = 3.2 + global_bias

            # Subtle concentric shell growth rings
            if abs(r - 0.56) < 0.028 or abs(r - 0.78) < 0.025:
                val -= 0.7
            # Concave bowl shading near seat junction
            if y >= 19:
                val -= 0.8

            shade = max(1, min(6, int(round(val))))
            put_px(px, w, h, x, y, cream[shade])

    # 3. Low teak side bolsters / cradle rails flanking the seat (x=4..7 and x=24..27, y=20..34)
    for y in range(20, 35):
        # Left teak rail
        lx0 = 5 if y <= 21 else 4
        lx1 = 7
        for x in range(lx0, lx1 + 1):
            if x == lx0 or y == 20 or (y == 34):
                put_px(px, w, h, x, y, teak[0])
            elif y <= 30:
                put_px(px, w, h, x, y, teak[5] if x == lx0 + 1 else teak[4])
            else:
                put_px(px, w, h, x, y, teak[4] if x == lx0 + 1 else teak[3])

        # Right teak rail
        rx0 = 24
        rx1 = 26 if y <= 21 else 27
        for x in range(rx0, rx1 + 1):
            if x == rx1 or y == 20 or (y == 34):
                put_px(px, w, h, x, y, teak[0])
            elif y <= 30:
                put_px(px, w, h, x, y, teak[4] if x == rx0 else teak[3])
            else:
                put_px(px, w, h, x, y, teak[3] if x == rx0 else teak[2])

    # 4. Plush sea-green seat cushion (3/4 top plane y=21..31 + rounded front roll y=31..34)
    seat_mask = set()
    for y in range(21, 35):
        sx0 = 7 if y <= 22 else 6
        sx1 = 24 if y <= 22 else 25
        for x in range(sx0, sx1 + 1):
            seat_mask.add((x, y))

    for (x, y) in seat_mask:
        is_edge = any((x + dx, y + dy) not in seat_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(px, w, h, x, y, teal[0])
        elif y == 31:
            # Front welt piping seam separating top surface from front cushion face
            shade = 5 if x <= 14 else (4 if x <= 20 else 3)
            put_px(px, w, h, x, y, teal[shade])
        elif y > 31:
            # Plump front face of sea-green cushion
            if y == 33:
                shade = 2 if x <= 15 else 1
            else:
                shade = 3 if x <= 14 else (2 if x <= 21 else 1)
            put_px(px, w, h, x, y, teal[shade])
        else:
            # Deep 3/4 top surface of cushion (y=22..30)
            if y == 22:
                shade = 2 if x >= 15 else 3
            else:
                light = (16.0 - x) * 0.14 + (27.5 - abs(y - 26.5)) * 0.08
                if 8 <= x <= 14 and 24 <= y <= 28:
                    shade = 5
                elif light > -0.1:
                    shade = 4
                elif light > -1.0:
                    shade = 3
                else:
                    shade = 2
            put_px(px, w, h, x, y, teal[shade])

    # Subtle tufted upholstery dimples on seat top
    for tx in (11, 20):
        put_px(px, w, h, tx, 26, teal[2])
        put_px(px, w, h, tx + 1, 27, teal[5] if tx == 11 else teal[4])

    # 5. Low teak front seat apron (x=4..27, y=35..38)
    fill_rect(draw, 4, 35, 27, 38, teak[0])
    for x in range(5, 27):
        top_sh = 4 if x <= 15 else (3 if x <= 22 else 2)
        bot_sh = 3 if x <= 12 else (2 if x <= 20 else 1)
        put_px(px, w, h, x, 36, teak[top_sh])
        put_px(px, w, h, x, 37, teak[bot_sh])
    # Small carved nautical wood grain accent in center of apron
    put_px(px, w, h, 14, 36, teak[5])
    put_px(px, w, h, 15, 36, teak[5])
    put_px(px, w, h, 16, 37, teak[1])
    put_px(px, w, h, 17, 37, teak[1])

    # 6. Two stout teak front legs (left leg x=5..10, right leg x=21..26, y=38..44)
    leg_Specs = [(5, True), (21, False)]
    for lx, is_left in leg_Specs:
        for y in range(38, 45):
            for dx in range(6):
                x = lx + dx
                if y == 44:
                    if dx in (0, 5):
                        continue
                    put_px(px, w, h, x, y, teak[0])
                elif dx in (0, 5):
                    put_px(px, w, h, x, y, teak[0])
                elif y == 38:
                    # Slight overhang shadow directly under the teak apron
                    put_px(px, w, h, x, y, teak[2] if dx <= 2 else teak[1])
                elif y == 41:
                    # Turned ankle groove on stout leg
                    sh = 3 if (dx == 1 and is_left) else (2 if dx <= 2 else 1)
                    put_px(px, w, h, x, y, teak[sh])
                elif y == 42:
                    # Lit collar ring above stout bun foot
                    if dx == 1:
                        sh = 5 if is_left else 4
                    elif dx == 2:
                        sh = 4 if is_left else 3
                    elif dx == 3:
                        sh = 3 if is_left else 2
                    else:
                        sh = 1
                    put_px(px, w, h, x, y, teak[sh])
                else:
                    if dx == 1:
                        sh = 5 if (is_left and y <= 40) else 4
                    elif dx == 2:
                        sh = 4 if is_left else 3
                    elif dx == 3:
                        sh = 3 if is_left else 2
                    else:
                        sh = 1
                    put_px(px, w, h, x, y, teak[sh])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-storm-anchor", (32, 32), draw_stone_storm_anchor()),
        ("fa-smugglers-false-bottom", (48, 32), draw_smugglers_false_bottom()),
        ("fa-scallop-cabin-chair", (32, 48), draw_scallop_cabin_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()