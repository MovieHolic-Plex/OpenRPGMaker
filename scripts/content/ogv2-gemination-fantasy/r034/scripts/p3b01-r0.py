import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(2026)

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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def pget(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return TRANSPARENT


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pset(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def stamp_grid(img, ox, oy, rows, cmap):
    for r_idx, row in enumerate(rows):
        for c_idx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                pset(img, ox + c_idx, oy + r_idx, cmap[ch])


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def build_indigo_slipper_basket():
    """32x32: Shallow tan basket holding three indigo leather slippers with strongly upturned toes."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    straw = PAL["straw"]
    navy = PAL["navy"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]

    # 1. Soft multi-step opaque contact shadow under the basket (shifted slightly bottom-right)
    for y in range(22, 30):
        for x in range(3, 29):
            d = math.hypot((x - 16.3) / 12.0, (y - 25.8) / 3.4)
            if d <= 1.0:
                if d > 0.78:
                    pset(img, x, y, straw[0])
                else:
                    pset(img, x, y, wood[0])

    # Basket 3/4 geometry helpers
    cx, top_cy, top_rx, top_ry = 15.5, 16.0, 13.5, 5.5
    bot_cy, bot_rx, bot_ry = 21.5, 10.6, 5.2

    def in_basket_solid(px, py):
        d_top = ((px - cx) / top_rx) ** 2 + ((py - top_cy) / top_ry) ** 2
        if d_top <= 1.0:
            return True
        d_bot = ((px - cx) / bot_rx) ** 2 + ((py - bot_cy) / bot_ry) ** 2
        if d_bot <= 1.0 and py >= bot_cy:
            return True
        if top_cy <= py <= bot_cy:
            t = (py - top_cy) / (bot_cy - top_cy)
            rx_t = lerp(top_rx, bot_rx, t)
            if abs(px - cx) <= rx_t:
                return True
        return False

    # 2. Draw basket back rim and concave woven interior hollow first
    basket_mask = [[in_basket_solid(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if not basket_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not basket_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                pset(img, x, y, straw[0])
                continue

            # Back braided rim vs interior bowl
            d_inner = ((x - cx) / (top_rx - 1.7)) ** 2 + ((y - (top_cy + 0.5)) / (top_ry - 1.3)) ** 2
            if d_inner > 1.0 and y <= top_cy + 1.0:
                # Braided back rim (lit on top-left, shaded toward right)
                braid = (x + y) % 3 == 0
                if x < 15:
                    col = straw[3] if braid else straw[5]
                elif x < 23:
                    col = straw[2] if braid else straw[4]
                else:
                    col = straw[1] if braid else straw[3]
                pset(img, x, y, col)
            else:
                # Interior concave bowl (shaded under top-left rim, catching top-left light on right interior wall)
                weave = (x // 2 + y) % 2 == 0
                if x < 11 or y < 14:
                    col = straw[0] if weave else straw[1]
                elif x < 20:
                    col = straw[1] if weave else straw[2]
                else:
                    col = straw[2] if weave else straw[3]
                pset(img, x, y, col)

    # 3. Three staggered indigo leather slippers with strongly upturned curled toes
    cmap = {
        "0": navy[0],   # indigo outline
        "1": navy[1],   # deep indigo shadow
        "2": navy[2],   # indigo mid-dark
        "3": navy[3],   # rich indigo midtone
        "4": navy[4],   # sunlit indigo upper
        "5": navy[5],   # specular leather highlight
        "c": cedar[1],  # heel opening deep shadow
        "C": cedar[3],  # tan leather insole midtone
        "L": cedar[5],  # sunlit tan leather lining
        "g": straw[4],  # stitched tan collar trim
        "G": straw[5],  # bright stitch glint
    }

    # Variant A (Right slipper - highest/furthest back in stagger, tall curled toe)
    slipper_right = [
        "..00.....",
        ".0540....",
        "05420....",
        "04320....",
        "04310....",
        "04320.00.",
        "043200cL0",
        "04432gcC0",
        "04433gcL0",
        ".04433210",
        ".04333210",
        ".03322210",
        "..0322110",
        "..022110.",
        "...0110..",
    ]

    # Variant B (Left slipper - middle depth in stagger)
    slipper_left = [
        "..00.....",
        ".0540....",
        "05430....",
        "04320....",
        "04310.00.",
        "043200cL0",
        "04432GcC0",
        "04433gcL0",
        ".04433210",
        ".04433210",
        ".03332210",
        "..0322110",
        "..022110.",
        "...0110..",
    ]

    # Variant C (Center slipper - furthest forward/lowest in stagger)
    slipper_center = [
        "..00.....",
        ".0550....",
        "05430....",
        "04420....",
        "04310.00.",
        "043200cL0",
        "04432GcC0",
        "04433gcL0",
        ".04433210",
        ".04433210",
        ".03332210",
        "..0322110",
        "..022110.",
        "...0110..",
    ]

    # Draw back-to-front by base Y so overlaps sort naturally
    stamp_grid(img, 20, 5, slipper_right, cmap)   # y = 5..19
    stamp_grid(img, 4, 7, slipper_left, cmap)     # y = 7..20
    stamp_grid(img, 12, 9, slipper_center, cmap)  # y = 9..22

    # 4. Draw front braided lip and shallow woven front wall wrapping over the slipper bases
    for y in range(15, h):
        for x in range(w):
            if not basket_mask[y][x]:
                continue
            dx_norm = (x - cx) / top_rx
            if abs(dx_norm) > 1.0:
                continue
            y_front_arc = top_cy + top_ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            lip_top = y_front_arc - 1.35

            if y < lip_top:
                continue

            # Check outer silhouette edge of basket
            is_outer_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
                nx, ny = x + ox, y + oy
                if ny >= lip_top and (not (0 <= nx < w and 0 <= ny < h) or not basket_mask[ny][nx]):
                    is_outer_edge = True
                    break
            if not basket_mask[y][x - 1] or not basket_mask[y][x + 1] or not basket_mask[y + 1][x]:
                is_outer_edge = True

            if is_outer_edge:
                pset(img, x, y, straw[0])
                continue

            # Upper crease of front braided lip (separates indigo slippers from tan basket lip)
            if y < lip_top + 0.9:
                pset(img, x, y, straw[0] if x > 23 else straw[1])
            elif y < lip_top + 2.3:
                # Rolled braided front rim
                twist = (x + int(round(y))) % 3 == 0
                if x < 14:
                    pset(img, x, y, straw[3] if twist else straw[5])
                elif x < 22:
                    pset(img, x, y, straw[2] if twist else straw[4])
                else:
                    pset(img, x, y, straw[1] if twist else straw[3])
            else:
                # Shallow woven front face (twill basketry texture + 3D cylinder shading)
                under_lip = y < lip_top + 3.2
                brick_x = (x + (y % 2) * 2) // 2
                weave_hi = (brick_x + y) % 2 == 0
                if under_lip:
                    base_idx = 2 if x < 16 else 1
                else:
                    if x < 12:
                        base_idx = 4 if weave_hi else 3
                    elif x < 20:
                        base_idx = 3 if weave_hi else 2
                    else:
                        base_idx = 2 if weave_hi else 1
                if y >= 25:
                    base_idx = max(1, base_idx - 1)
                pset(img, x, y, straw[base_idx])

    return img


def build_sand_buried_cart():
    """48x32: Ochre freight cart listing sideways into sand, one tall spoked wheel above tipped bed, two half-buried shafts."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    orange = PAL["orange"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    wood = PAL["wood"]

    # 1. Background sand bed foundation under the listing cart
    def bg_sand_top(x):
        if x < 2 or x > 45:
            return 99
        return int(round(22.5 - 1.5 * math.sin((x - 4) * 0.14) - (1.2 if 28 <= x <= 42 else 0.0)))

    for x in range(2, 46):
        yt = bg_sand_top(x)
        yb = int(round(29.2 - 0.12 * ((x - 24.0) ** 2) / 18.0))
        for y in range(yt, min(h - 1, yb + 1)):
            pset(img, x, y, cream[3])

    # 2. Tall spoked wheel rising above the tipped bed (center 16, 10, rx=9, ry=8 -> x=7..25, y=2..18)
    wcx, wcy, wrx, wry = 16.0, 10.0, 9.2, 8.2

    # Undercarriage axle block behind bed linking wheel to tilted frame
    draw.polygon([(14, 11), (19, 12), (19, 16), (13, 16)], fill=wood[1], outline=wood[0])

    # Spokes (8 radial spokes: draw 1px dark outline offset first, then 1px lit ochre spine)
    spoke_Targets = [
        (16, 3),   # N
        (22, 5),   # NE
        (24, 10),  # E
        (22, 15),  # SE
        (16, 17),  # S
        (10, 15),  # SW
        (8, 10),   # W
        (10, 5),   # NW
    ]
    for tx, ty in spoke_Targets:
        # Shadow/outline side of spoke
        if abs(tx - 16) >= abs(ty - 10):
            draw_line(img, 16, 11, tx, ty + 1, orange[0])
        else:
            draw_line(img, 17, 10, tx + 1, ty, orange[0])
    for idx, (tx, ty) in enumerate(spoke_Targets):
        lit_col = orange[4] if (tx <= 16 or ty <= 10) else orange[3]
        draw_line(img, 16, 10, tx, ty, lit_col)

    # Wheel rim: outer steel tire + inner ochre wooden felloe
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(1, 20):
        for x in range(6, 27):
            d = math.hypot((x - wcx) / wrx, (y - wcy) / wry)
            if 0.66 <= d <= 1.0:
                rim_mask[y][x] = True

    for y in range(1, 20):
        for x in range(6, 27):
            if not rim_mask[y][x]:
                continue
            d = math.hypot((x - wcx) / wrx, (y - wcy) / wry)
            # Check outer & inner 4-neighbor boundary of rim
            outer_b = False
            inner_b = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                nd = math.hypot((nx - wcx) / wrx, (ny - wcy) / wry)
                if nd > 1.0:
                    outer_b = True
                elif nd < 0.66:
                    inner_b = True

            light_val = -(x - wcx) * 0.7 - (y - wcy) * 0.8
            if outer_b:
                pset(img, x, y, steel[0])
            elif d >= 0.85:
                # Iron tire
                if light_val > 2.5:
                    pset(img, x, y, steel[4])
                elif light_val > -2.0:
                    pset(img, x, y, steel[3])
                else:
                    pset(img, x, y, steel[1])
            elif inner_b:
                pset(img, x, y, orange[0])
            else:
                # Ochre wooden felloe
                if light_val > 3.0:
                    pset(img, x, y, orange[5])
                elif light_val > -1.0:
                    pset(img, x, y, orange[4])
                elif light_val > -4.5:
                    pset(img, x, y, orange[3])
                else:
                    pset(img, x, y, orange[2])

    # Central protruding wheel hub
    for y in range(7, 14):
        for x in range(13, 20):
            hd = math.hypot((x - wcx) / 2.7, (y - wcy) / 2.4)
            if hd <= 1.0:
                if hd > 0.72:
                    pset(img, x, y, orange[0])
                elif abs(x - 16.3) < 1.0 and abs(y - 10.2) < 1.0:
                    pset(img, x, y, steel[4] if x <= 16 else steel[1])
                else:
                    pset(img, x, y, orange[5] if (x + y <= 26) else orange[2])

    # 3. Tipped ochre freight bed listing sideways into the sand
    # Key 3D corners of open tilted rectangular bed:
    # BL=(6,13) high rear, BR=(30,16) high front, FR=(27,24) sunken front, FL=(3,20) low rear
    bed_hull = [(6, 13), (30, 16), (31, 19), (28, 26), (4, 25), (3, 20)]
    draw.polygon(bed_hull, fill=orange[2], outline=orange[0])

    # Tilted interior floor plane
    floor_poly = [(6, 14), (29, 17), (27, 23), (4, 20)]
    draw.polygon(floor_poly, fill=orange[3])

    # Shade interior floor planks & inner wall shadows
    for y in range(13, 25):
        for x in range(4, 30):
            # Check inside interior quad via half-planes
            top_y = 14.0 + (x - 6.0) * (3.0 / 23.0)
            bot_y = 20.0 + (x - 4.0) * (3.0 / 23.0)
            left_x = 6.0 - (y - 14.0) * (2.0 / 6.0)
            right_x = 29.0 - (y - 17.0) * (2.0 / 6.0)
            if top_y <= y <= bot_y and left_x <= x <= right_x:
                v = (y - top_y) / max(1.0, (bot_y - top_y))
                u = (x - left_x) / max(1.0, (right_x - left_x))
                # Inner overhang shadow under upper rail
                if y < top_y + 1.15:
                    pset(img, x, y, orange[1])
                else:
                    # Lengthwise plank seams
                    plank_pos = v * 3.0
                    if abs(plank_pos - round(plank_pos)) < 0.16 and 0.2 < v < 0.9:
                        pset(img, x, y, orange[1])
                    elif int(u * 4) != int((u - 0.04) * 4) and ((int(plank_pos) + int(u * 4)) % 2 == 0):
                        pset(img, x, y, orange[2])
                    else:
                        shade = 4 if (u + v < 0.85) else (3 if (u + v < 1.45) else 2)
                        if u < 0.22 and 0.2 < v < 0.55:
                            shade = 5
                        pset(img, x, y, orange[shade])

    # Lifted upper side rail (separates tipped bed cleanly from tall spoked wheel above)
    draw_line(img, 6, 13, 30, 16, orange[0])
    for i in range(25):
        rx = 6 + i
        ry = int(round(13.0 + i * (3.0 / 24.0)))
        pset(img, rx, ry, orange[0])
        pset(img, rx, ry + 1, orange[5] if i < 15 else orange[4])
        if i % 6 == 0:
            pset(img, rx, ry + 1, orange[5])
            pset(img, rx, ry + 2, orange[3])

    # Left rear tailgate bevel & corner post
    draw_line(img, 5, 13, 2, 20, orange[0])
    draw_line(img, 6, 14, 3, 20, orange[5])
    draw_line(img, 7, 14, 4, 20, orange[4])
    draw_line(img, 3, 20, 3, 24, orange[0])
    draw_line(img, 4, 21, 4, 24, orange[3])

    # Dipped lower/front slatted side wall (partially sinking into sand)
    for i in range(25):
        fx = 3 + i
        fy = int(round(20.0 + i * (4.0 / 24.0)))
        pset(img, fx, fy, orange[4] if i < 16 else orange[3])
        pset(img, fx, fy + 1, orange[1])
        for dy in range(2, 5):
            pset(img, fx, fy + dy, orange[2] if dy != 3 else orange[1])
        # Vertical wooden stake ribs along side of freight bed
        if i in (1, 7, 13, 19, 24):
            for dy in range(0, 5):
                pset(img, fx, fy + dy, orange[4] if i < 16 else orange[3])
                pset(img, fx + 1, fy + dy, orange[0] if dy > 0 else orange[2])

    # Steel corner brackets on freight box
    pset(img, 4, 20, steel[4])
    pset(img, 4, 21, steel[2])
    pset(img, 27, 24, steel[3])
    pset(img, 27, 25, steel[1])

    # Right front bulkhead (facing bottom-right away from top-left light)
    bulkhead = [(30, 16), (31, 19), (28, 26), (27, 24)]
    draw.polygon(bulkhead, fill=orange[1], outline=orange[0])
    draw_line(img, 29, 17, 27, 23, orange[2])

    # 4. Two pulling shafts extending right into the sand
    def draw_shaft(x0, y0, x1, y1):
        steps = x1 - x0
        for s in range(steps + 1):
            sx = x0 + s
            sy = int(round(lerp(y0, y1, s / max(1, steps))))
            is_tip = s >= steps - 1
            pset(img, sx, sy, steel[0] if is_tip else orange[0])
            pset(img, sx, sy + 1, steel[4] if is_tip else (orange[5] if s < 6 else orange[4]))
            pset(img, sx, sy + 2, steel[2] if is_tip else orange[2])
            pset(img, sx, sy + 3, steel[0] if is_tip else orange[0])

    # Upper/back shaft and lower/front shaft
    draw_shaft(30, 17, 45, 21)
    draw_shaft(27, 22, 42, 26)

    # 5. Foreground desert sand drifts half-burying the tilted bed and both shafts
    sand_mask = [[False] * w for _ in range(h)]

    def mark_sand_disc(cx_s, cy_s, rx_s, ry_s):
        for yy in range(max(0, int(cy_s - ry_s - 1)), min(h, int(cy_s + ry_s + 2))):
            for xx in range(max(0, int(cx_s - rx_s - 1)), min(w, int(cx_s + rx_s + 2))):
                if math.hypot((xx - cx_s) / rx_s, (yy - cy_s) / ry_s) <= 1.0:
                    sand_mask[yy][xx] = True

    # Main foreground sand bank burying lower side of cart bed
    mark_sand_disc(15.0, 27.2, 13.8, 3.2)
    mark_sand_disc(26.0, 27.0, 10.5, 3.4)
    # Small spill of sand creeping over the lowest sunken rim corner into the bed
    mark_sand_disc(23.5, 24.3, 3.8, 1.8)
    # Drift swelling over middle/underside of lower shaft (leaving base x=28..32 and tip x=38..42 half-exposed)
    mark_sand_disc(35.0, 26.2, 4.2, 2.9)
    mark_sand_disc(40.5, 27.8, 4.5, 2.0)
    # Drift swelling over middle/underside of upper shaft (leaving x=30..36 and iron tip x=42..45 half-exposed)
    mark_sand_disc(39.2, 22.0, 3.3, 2.3)
    mark_sand_disc(43.0, 23.6, 3.6, 2.1)

    for y in range(18, h):
        for x in range(1, w - 1):
            if not sand_mask[y][x]:
                continue
            # Check outer sprite bottom/side silhouette vs interior sand-over-wood crest
            below_empty = (y + 1 >= h) or (not sand_mask[y + 1][x] and pget(img, x, y + 1)[3] == 0)
            left_empty = (x - 1 < 0) or (not sand_mask[y][x - 1] and pget(img, x - 1, y)[3] == 0)
            right_empty = (x + 1 >= w) or (not sand_mask[y][x + 1] and pget(img, x + 1, y)[3] == 0)

            if below_empty or left_empty or right_empty:
                pset(img, x, y, cream[0])
                continue

            # Sunlit top-left dune crests vs contact shadows under wood overhangs
            above_sand = sand_mask[y - 1][x]
            left_sand = sand_mask[y][x - 1]
            prev_px = pget(img, x, y - 1)
            touching_wood_above = (not above_sand) and (prev_px[3] == 255) and (prev_px not in cream)

            if touching_wood_above and x < 32:
                # Deep contact shadow directly under sunken cart planks
                pset(img, x, y, cream[0] if (x % 3 != 0) else cream[1])
            elif not above_sand:
                # Upper crest of a sand drift lapping over wood/shafts
                pset(img, x, y, cream[6] if left_sand and x < 38 else cream[5])
            else:
                # Smooth 3D dune volume + subtle wind ripples
                d_top = 0
                while y - d_top > 0 and sand_mask[y - d_top][x]:
                    d_top += 1
                ripple = ((x + y * 2) % 7 == 0)
                if d_top <= 2 and x < 39:
                    col = cream[5] if not ripple else cream[6]
                elif y >= 28 or x >= 42:
                    col = cream[1] if y >= 29 else cream[2]
                elif d_top <= 3:
                    col = cream[4] if not ripple else cream[5]
                else:
                    col = cream[3] if not ripple else cream[2]
                pset(img, x, y, col)

    # Reinforce crisp contact-shadow crease under exposed shaft segments
    for sx in range(30, 37):
        sy = int(round(lerp(17, 21, (sx - 30) / 15.0))) + 4
        if pget(img, sx, sy)[3] == 255 and pget(img, sx, sy) in cream and pget(img, sx, sy) != cream[0]:
            pset(img, sx, sy, cream[1])
    for sx in range(28, 33):
        sy = int(round(lerp(22, 26, (sx - 27) / 15.0))) + 4
        if pget(img, sx, sy)[3] == 255 and pget(img, sx, sy) in cream:
            pset(img, sx, sy, cream[0])

    return img


def build_desert_copper_bath():
    """48x32: Hammered copper bath curving into a crescent with two raised tips, turquoise water, low rounded belly on sand."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)

    aka = PAL["aka"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    cream = PAL["cream"]

    cx = 23.5

    # 1. Contoured desert sand pad resting directly beneath the low rounded belly
    sand_pad = [[False] * w for _ in range(h)]
    for y in range(20, 30):
        for x in range(2, 46):
            wave_y = 25.3 + 0.45 * math.sin((x - 3) * 0.28)
            d = math.hypot((x - cx) / 21.5, (y - wave_y) / 4.3)
            if d <= 1.0:
                sand_pad[y][x] = True

    for y in range(20, 30):
        for x in range(2, 46):
            if not sand_pad[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not sand_pad[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                pset(img, x, y, cream[0])
                continue

            # Top-left sunlit sand pad shading down-right
            light = -(x - cx) / 21.5 * 0.55 - (y - 25.0) / 4.3 * 0.75
            ripple = ((x // 2 + y) % 5 == 0)
            if light > 0.35:
                col = cream[6] if ripple else cream[5]
            elif light > 0.0:
                col = cream[5] if ripple else cream[4]
            elif light > -0.38:
                col = cream[3]
            else:
                col = cream[2] if y < 28 else cream[1]
            pset(img, x, y, col)

    # 2. Crescent hammered copper bath geometry
    # Outer half-width hw(y): curls inward at top tips y=3 (x=6.5, 40.5), flares out to x=4, 43 at y=8..10,
    # then rounds down into a plump low belly resting directly on the sand at y=24..26.
    ctrl_pts = [
        (2.5, 16.5),
        (4.0, 18.0),
        (8.5, 19.6),
        (13.5, 18.8),
        (18.0, 16.8),
        (22.0, 13.8),
        (24.5, 10.2),
        (26.0, 5.5),
        (26.6, 0.0),
    ]

    def outer_hw(py):
        if py < ctrl_pts[0][0] or py > ctrl_pts[-1][0]:
            return -1.0
        for i in range(len(ctrl_pts) - 1):
            y0, w0 = ctrl_pts[i]
            y1, w1 = ctrl_pts[i + 1]
            if y0 <= py <= y1:
                t = (py - y0) / (y1 - y0)
                t_smooth = t * t * (3.0 - 2.0 * t)
                return lerp(w0, w1, t_smooth)
        return -1.0

    def back_rim_y(px):
        u = abs(px - cx) / 17.2
        if u >= 1.0:
            return 2.8
        # Graceful crescent scoop between the two raised tips
        curve = 0.35 * (u ** 2) + 0.65 * (u ** 4)
        return 9.0 - 6.2 * curve

    def front_rim_y(px):
        u = abs(px - cx) / 17.6
        if u >= 1.0:
            return 4.0
        # Wide 3/4 open top plane across center, sweeping steeply up into both raised crescent tips
        curve = 0.25 * (u ** 2) + 0.75 * (u ** 4)
        return 17.8 - 13.8 * curve

    bath_mask = [[False] * w for _ in range(h)]
    for y in range(2, 28):
        hw = outer_hw(float(y))
        if hw <= 0.0:
            continue
        for x in range(w):
            if abs(x - cx) <= hw and y >= back_rim_y(float(x)):
                bath_mask[y][x] = True

    # Cast deep contact shadow onto the sand directly beneath the rounded copper belly
    for y in range(22, 29):
        for x in range(6, 42):
            if not bath_mask[y][x] and sand_pad[y][x]:
                if bath_mask[y - 1][x] or (x > 10 and bath_mask[y - 1][x - 1]):
                    pset(img, x, y, cream[0])
                elif y >= 2 and (bath_mask[y - 2][x] or bath_mask[y - 1][max(0, x - 2)]):
                    if x >= 16 and pget(img, x, y) != cream[0]:
                        pset(img, x, y, cream[1])

    # Deterministic Voronoi-like hammered facet perturbation
    facet_centers = []
    for gy in range(2, 28, 2):
        row_shift = 1 if ((gy // 2) % 2 == 1) else 0
        for gx in range(3 + row_shift, 45, 3):
            jx = gx + (random.random() - 0.5) * 0.9
            jy = gy + (random.random() - 0.5) * 0.7
            bias = random.choice([-1, 0, 0, 1])
            facet_centers.append((jx, jy, bias))

    def hammered_offset(px, py):
        best_d = 999.0
        best_c = (px, py, 0)
        for fcx, fcy, fbias in facet_centers:
            if abs(fcx - px) > 3.5 or abs(fcy - py) > 3.5:
                continue
            d = (fcx - px) ** 2 + (fcy - py) ** 2
            if d < best_d:
                best_d = d
                best_c = (fcx, fcy, fbias)
        # Concave dimple normal shift inside each hammered facet
        dx_f = px - best_c[0]
        dy_f = py - best_c[1]
        dimple = (dx_f * 0.35 + dy_f * 0.45)
        return dimple + best_c[2] * 0.45

    # Render copper bath (back rim, concave inner horns, turquoise water pool, front rolled rim, low rounded belly)
    for y in range(2, 28):
        for x in range(w):
            if not bath_mask[y][x]:
                continue

            # 1px dark copper outline on exterior silhouette
            is_outer = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not bath_mask[ny][nx]:
                    is_outer = True
                    break
            if is_outer:
                pset(img, x, y, aka[0])
                continue

            yb = back_rim_y(float(x))
            yf = front_rim_y(float(x))
            hw = max(1.0, outer_hw(float(y)))
            nx_norm = (x - cx) / hw

            # Rolled back rim (top 1.3px below back edge)
            if y < yb + 1.35:
                idx = 6 if x < 20 else (5 if x < 33 else 4)
                if abs(x - cx) > 15.0 and x < cx:
                    idx = 7
                pset(img, x, y, aka[idx])
                continue

            # Rolled front rim band (separating interior water/basin from exterior rounded belly)
            if yf - 0.85 <= y <= yf + 1.05:
                if y < yf + 0.15:
                    # Upper/inner lip edge of front rim
                    idx = 7 if x < 21 else (6 if x < 33 else 4)
                else:
                    # Lower crease of rolled front rim
                    idx = 3 if x < 26 else 2
                pset(img, x, y, aka[idx])
                continue

            # Interior open crescent basin (above front rim)
            if y < yf - 0.85:
                # Flat horizontal turquoise water surface filling the central basin (x ~ 10..37)
                water_d = math.hypot((x - cx) / 14.0, (y - 14.1) / 3.45)
                in_water = (water_d <= 1.0) and (y >= 10.6)

                if in_water:
                    # Wet dark waterline crease along back/left copper overhang
                    if y < 11.45 or (water_d > 0.90 and x < cx):
                        pset(img, x, y, teal[1] if y >= 11.1 else teal[0])
                    elif water_d > 0.88 or y > yf - 1.65:
                        # Bright turquoise shoreline meniscus
                        pset(img, x, y, teal[5])
                    else:
                        # Turquoise depth gradient + crisp horizontal surface ripples
                        depth_t = (x - 10.0) / 27.0 * 0.45 + (y - 11.0) / 6.0 * 0.55
                        if (y == 12 and 16 <= x <= 21) or (y == 14 and 25 <= x <= 30):
                            pset(img, x, y, glass[6])
                        elif (y == 13 and 13 <= x <= 17) or (y == 15 and 19 <= x <= 26):
                            pset(img, x, y, teal[5])
                        elif depth_t < 0.36:
                            pset(img, x, y, teal[2])
                        elif depth_t < 0.68:
                            pset(img, x, y, teal[3])
                        else:
                            pset(img, x, y, teal[4])
                else:
                    # Dry concave hammered inner copper walls of the two raised crescent tips & upper rim wall
                    # Concave interior reverses horizontal normal: left inner wall faces right (shaded), right inner wall faces left (sunlit!)
                    in_light = (nx_norm * 1.35) - ((y - yb) / max(1.5, yf - yb)) * 0.45 + hammered_offset(x, y) * 0.55
                    if y < yb + 2.1 and abs(x - cx) < 13.0:
                        in_light -= 0.7
                    shade_idx = int(round(3.6 + in_light * 2.1))
                    shade_idx = clamp(shade_idx, 1, 7)
                    pset(img, x, y, aka[shade_idx])
                continue

            # Exterior hammered low rounded belly & outer crescent horn sweeps (y > yf + 1.05)
            belly_h = max(2.0, 26.2 - yf)
            ny_norm = ((y - yf) / belly_h) * 2.0 - 0.75
            nz_norm = math.sqrt(max(0.05, 1.0 - min(0.95, nx_norm * nx_norm * 0.7 + ny_norm * ny_norm * 0.3)))

            # Top-left directional light (-0.62, -0.50, 0.60)
            dot = (-0.62 * nx_norm) + (-0.50 * ny_norm) + (0.60 * nz_norm)
            h_shift = hammered_offset(x, y) * 0.65
            val = 3.2 + dot * 3.4 + h_shift

            # Warm desert sand bounce light along lower belly curve
            if y >= 24 and abs(x - cx) < 12.0 and not bath_mask[min(h - 1, y + 2)][x]:
                val = max(val, 2.8)

            shade_idx = clamp(int(round(val)), 1, 7)
            pset(img, x, y, aka[shade_idx])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-indigo-slipper-basket", 32, 32, build_indigo_slipper_basket),
        ("fa-sand-buried-cart", 48, 32, build_sand_buried_cart),
        ("fa-desert-copper-bath", 48, 32, build_desert_copper_bath),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()