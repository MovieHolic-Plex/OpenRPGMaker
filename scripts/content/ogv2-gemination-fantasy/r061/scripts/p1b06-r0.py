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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_canoe_boot_tray():
    """fa-lodge-canoe-boot-tray: 32x16 shallow cedar boot tray with pointed canoe ends,
    ribbed floor, and a low notch in the near rim for draining mud."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow shifted slightly toward bottom-right
    hline(img, 6, 27, 14, asphalt[0])
    hline(img, 8, 25, 14, ink[0])
    put(img, 5, 13, asphalt[0])
    hline(img, 26, 28, 13, asphalt[0])
    put(img, 26, 13, ink[0])
    put(img, 28, 12, asphalt[0])
    put(img, 29, 10, asphalt[0])
    put(img, 15, 14, soil[0])
    put(img, 16, 14, soil[0])

    # Build canoe hull column-by-column across x=1..30
    for x in range(1, 31):
        d = min(x - 1, 30 - x)
        is_left = x <= 15

        if d == 0:
            # Pointed upturned bow & stern tips
            put(img, x, 2, cedar[0])
            put(img, x, 3, cedar[6] if is_left else cedar[4])
            put(img, x, 4, cedar[4] if is_left else cedar[2])
            put(img, x, 5, cedar[0])
        elif d == 1:
            put(img, x, 1, cedar[0])
            put(img, x, 2, cedar[6] if is_left else cedar[4])
            put(img, x, 3, cedar[5] if is_left else cedar[4])
            put(img, x, 4, cedar[6] if is_left else cedar[3])
            put(img, x, 5, cedar[3] if is_left else cedar[2])
            put(img, x, 6, cedar[2] if is_left else cedar[1])
            put(img, x, 7, cedar[0])
        elif d == 2:
            # Raised triangular bow/stern deck caps
            put(img, x, 1, cedar[0])
            put(img, x, 2, cedar[6] if is_left else cedar[5])
            put(img, x, 3, cedar[5] if is_left else cedar[4])
            put(img, x, 4, cedar[5] if is_left else cedar[3])
            put(img, x, 5, cedar[6] if is_left else cedar[4])
            put(img, x, 6, cedar[4] if is_left else cedar[2])
            put(img, x, 7, cedar[3] if is_left else cedar[2])
            put(img, x, 8, cedar[2] if is_left else cedar[1])
            put(img, x, 9, cedar[0])
        elif d == 3:
            # Inner edge of pointed canoe end decks
            put(img, x, 2, cedar[0])
            put(img, x, 3, cedar[6] if is_left else cedar[4])
            put(img, x, 4, cedar[5] if is_left else cedar[4])
            put(img, x, 5, cedar[4] if is_left else cedar[3])
            put(img, x, 6, cedar[6] if is_left else cedar[4])
            put(img, x, 7, cedar[4] if is_left else cedar[3])
            put(img, x, 8, cedar[3] if is_left else cedar[2])
            put(img, x, 9, cedar[2] if is_left else cedar[1])
            put(img, x, 10, cedar[0])
        elif d == 4:
            # Bulkhead transition into recessed tray floor
            put(img, x, 2, cedar[0])
            put(img, x, 3, cedar[5] if is_left else cedar[4])
            if is_left:
                # Inner left bulkhead faces right -> shaded overhang
                put(img, x, 4, cedar[0])
                put(img, x, 5, cedar[1])
                put(img, x, 6, cedar[1])
                put(img, x, 7, cedar[1])
            else:
                # Inner right bulkhead faces left -> catches top-left light
                put(img, x, 4, cedar[2])
                put(img, x, 5, cedar[4])
                put(img, x, 6, cedar[3])
                put(img, x, 7, cedar[3])
            put(img, x, 8, cedar[6] if is_left else cedar[4])
            put(img, x, 9, cedar[4] if is_left else cedar[2])
            put(img, x, 10, cedar[3] if is_left else cedar[1])
            put(img, x, 11, cedar[0])
        elif d == 5:
            put(img, x, 2, cedar[0])
            put(img, x, 3, cedar[6] if is_left else cedar[4])
            put(img, x, 4, cedar[1] if is_left else cedar[2])
            for fy in range(5, 9):
                put(img, x, fy, cedar[2] if fy < 8 else cedar[1])
            put(img, x, 9, cedar[6] if is_left else cedar[4])
            put(img, x, 10, cedar[4] if is_left else cedar[2])
            put(img, x, 11, cedar[3] if is_left else cedar[1])
            put(img, x, 12, cedar[0])
        elif d == 6:
            put(img, x, 2, cedar[0])
            put(img, x, 3, cedar[6] if is_left else cedar[4])
            put(img, x, 4, cedar[1] if is_left else cedar[2])
            for fy in range(5, 10):
                put(img, x, fy, cedar[2] if fy < 8 else cedar[1])
            put(img, x, 10, cedar[6] if is_left else cedar[4])
            put(img, x, 11, cedar[4] if is_left else cedar[2])
            put(img, x, 12, cedar[3] if is_left else cedar[1])
            put(img, x, 13, cedar[0])
        else:
            # Main canoe body (x=8..23)
            put(img, x, 2, cedar[0])
            if x <= 13:
                back_rim = cedar[6]
            elif x <= 19:
                back_rim = cedar[5]
            else:
                back_rim = cedar[4]
            put(img, x, 3, back_rim)
            put(img, x, 4, cedar[1] if x <= 15 else cedar[2])

            # Recessed floor grooves (ribs added next)
            for fy in range(5, 10):
                put(img, x, fy, cedar[2] if fy <= 7 else cedar[1])

            # Near rim + front cedar hull planks (x=14..17 reserved for drain notch)
            if x <= 13:
                put(img, x, 10, cedar[6] if x <= 12 else cedar[5])
                put(img, x, 11, cedar[4])
                put(img, x, 12, cedar[3])
            elif x >= 18:
                put(img, x, 10, cedar[5] if x <= 20 else cedar[4])
                put(img, x, 11, cedar[3])
                put(img, x, 12, cedar[2] if x <= 22 else cedar[1])
            put(img, x, 13, cedar[0])

    # Subtle lapstrake hull plank grain on front face
    for gx in (9, 10, 11):
        put(img, gx, 11, cedar[5])
    for gx in (21, 22):
        put(img, gx, 12, cedar[1])

    # Raised floor ribs across the cedar interior
    rib_columns = (6, 8, 10, 12, 14, 17, 19, 21, 23, 25)
    for rx in rib_columns:
        y_end = 8 if rx in (6, 25, 14, 17) else 9
        for ry in range(5, y_end + 1):
            if rx <= 12:
                col = cedar[5] if ry <= 7 else cedar[4]
            elif rx <= 17:
                col = cedar[5] if ry == 5 else (cedar[4] if ry <= 7 else cedar[3])
            else:
                col = cedar[4] if ry <= 7 else cedar[3]
            put(img, rx, ry, col)

    # Central mud-drain gutter and low notch in the near rim (x=14..17)
    for gy in range(6, 10):
        put(img, 15, gy, cedar[1])
        put(img, 16, gy, cedar[1])
    put(img, 15, 8, soil[1])
    put(img, 16, 9, soil[1])
    put(img, 15, 9, soil[2])

    # Notch side cheeks at x=13 (right-facing shaded) and x=18 (left-facing lit)
    put(img, 13, 10, cedar[5])
    put(img, 13, 11, cedar[0])
    put(img, 13, 12, cedar[2])

    put(img, 18, 10, cedar[6])
    put(img, 18, 11, cedar[5])
    put(img, 18, 12, cedar[3])

    # Open low drain notch gap at y=10 and cut drainage sill at y=11
    put(img, 14, 10, cedar[1])
    put(img, 15, 10, soil[2])
    put(img, 16, 10, soil[1])
    put(img, 17, 10, cedar[2])

    put(img, 14, 11, cedar[5])
    put(img, 15, 11, soil[3])
    put(img, 16, 11, soil[2])
    put(img, 17, 11, cedar[4])

    put(img, 14, 12, cedar[2])
    put(img, 15, 12, soil[0])
    put(img, 16, 12, cedar[1])
    put(img, 17, 12, cedar[2])

    return img


def draw_hound_training_hoop():
    """fa-hound-training-hoop: 32x32 thick braided willow hoop standing between two
    low oak feet, with an open center and a red leather wrap at the top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    straw = PAL["straw"]
    red = PAL["red"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under left foot, right foot, and lower arch
    for sx in range(3, 11):
        put(img, sx, 29, ink[0] if sx <= 9 else asphalt[0])
    for sx in range(4, 10):
        put(img, sx, 30, asphalt[0])

    for sx in range(23, 31):
        put(img, sx, 29, ink[0] if sx <= 29 else asphalt[0])
    for sx in range(24, 30):
        put(img, sx, 30, asphalt[0])

    for sx in range(11, 22):
        put(img, sx, 27, ink[0] if 13 <= sx <= 19 else asphalt[0])
    for sx in range(12, 21):
        put(img, sx, 28, asphalt[0])

    # 2. Two low oak feet (skids with visible 3/4 top planes y=20..25 and front faces y=26..28)
    def draw_oak_skid(x0, x1, is_left_foot):
        # Back outline
        hline(img, x0 + 1, x1 - 1, 19, wood[0])
        # Top plane extending front-to-back
        for y in range(20, 25):
            put(img, x0, y, wood[0])
            put(img, x1, y, wood[0])
            for x in range(x0 + 1, x1):
                if is_left_foot:
                    if x == x0 + 1:
                        c = wood[6] if y <= 23 else wood[5]
                    elif x == x1 - 1:
                        c = wood[4]
                    else:
                        c = wood[4] if (x + y) % 5 == 0 else wood[5]
                else:
                    if x == x0 + 1:
                        c = wood[5]
                    elif x == x1 - 1:
                        c = wood[3]
                    else:
                        c = wood[3] if (x + y) % 5 == 0 else wood[4]
                put(img, x, y, c)
        # Front top bevel edge
        put(img, x0, 25, wood[0])
        put(img, x1, 25, wood[0])
        for x in range(x0 + 1, x1):
            if is_left_foot:
                put(img, x, 25, wood[6] if x <= x0 + 3 else wood[5])
            else:
                put(img, x, 25, wood[5] if x <= x0 + 2 else wood[4])
        # Front end-grain vertical face
        for y in range(26, 28):
            put(img, x0, y, wood[0])
            put(img, x1, y, wood[0])
            for x in range(x0 + 1, x1):
                if is_left_foot:
                    c = wood[4] if x <= x0 + 2 else (wood[3] if x <= x1 - 2 else wood[2])
                else:
                    c = wood[3] if x <= x0 + 2 else (wood[2] if x <= x1 - 2 else wood[1])
                if y == 27 and x == (x0 + x1) // 2:
                    c = wood[2] if is_left_foot else wood[1]
                put(img, x, y, c)
        # Bottom outline
        hline(img, x0 + 1, x1 - 1, 28, wood[0])

    draw_oak_skid(2, 8, True)
    draw_oak_skid(23, 29, False)

    # Inner low oak cradle spurs bracing the bottom sides of the hoop
    for x in range(8, 12):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[5] if x <= 9 else wood[4])
        put(img, x, 24, wood[5] if x == 8 else wood[4])
        put(img, x, 25, wood[3] if x <= 9 else wood[2])
        put(img, x, 26, wood[2])
        put(img, x, 27, wood[0])
    put(img, 11, 23, wood[0])
    put(img, 11, 26, wood[0])

    for x in range(20, 24):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[4] if x <= 21 else wood[3])
        put(img, x, 24, wood[4] if x == 21 else wood[3])
        put(img, x, 25, wood[2] if x <= 21 else wood[1])
        put(img, x, 26, wood[1])
        put(img, x, 27, wood[0])
    put(img, 20, 23, wood[0])
    put(img, 20, 26, wood[0])

    # 3. 3D Extruded Braided Willow Hoop + Top Red Leather Wrap
    cx = 15.5
    depth_samples = (12.9, 13.4, 13.9, 14.5, 15.1)

    def in_willow_slice(px, py_rel):
        d_out = ((px - cx) / 11.4) ** 2 + (py_rel / 10.6) ** 2
        d_in = ((px - cx) / 6.7) ** 2 + (py_rel / 6.1) ** 2
        return d_out <= 1.0 and d_in >= 1.0

    def in_leather_slice(px, py_rel):
        d_out = ((px - cx) / 11.8) ** 2 + (py_rel / 11.1) ** 2
        d_in = ((px - cx) / 6.4) ** 2 + (py_rel / 5.6) ** 2
        return d_out <= 1.0 and d_in >= 1.0

    willow_mask = [[False] * 32 for _ in range(32)]
    leather_mask = [[False] * 32 for _ in range(32)]
    front_willow = [[False] * 32 for _ in range(32)]
    front_leather = [[False] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            if 11 <= x <= 20 and y <= 9:
                if any(in_leather_slice(x, y - cy) for cy in depth_samples):
                    leather_mask[y][x] = True
                if in_leather_slice(x, y - 15.1):
                    front_leather[y][x] = True
            if not leather_mask[y][x]:
                if any(in_willow_slice(x, y - cy) for cy in depth_samples):
                    willow_mask[y][x] = True
                if in_willow_slice(x, y - 15.1):
                    front_willow[y][x] = True

    total_mask = [
        [willow_mask[y][x] or leather_mask[y][x] for x in range(32)]
        for y in range(32)
    ]

    # Render braided willow segments
    for y in range(32):
        for x in range(32):
            if not willow_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or not total_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, straw[0])
                continue

            is_top_plane = not front_willow[y][x]
            ang = math.atan2(y - 14.1, x - cx)
            rad = math.hypot((x - cx) / 9.0, (y - 14.1) / 8.3)

            # Base shade driven by 3/4 top-left illumination
            if is_top_plane:
                if y < 14:
                    base = 4 if x < cx else 3
                else:
                    # Upward-facing inner bottom shelf of hoop
                    base = 4 if x < cx - 1 else (3 if x <= cx + 2 else 2)
            else:
                if y >= 22:
                    # Front vertical face of bottom arc
                    base = 2 if x < cx else 1
                elif x < cx:
                    base = 4 if y < 15 else 3
                else:
                    base = 3 if y < 13 else 2

            # Plait/braid strand modulation
            u = ang * 11.0
            v = (rad - 0.78) * 5.8
            s1 = math.sin(u + v * 1.6)
            s2 = math.sin(u - v * 1.6 + 1.4)
            weave = max(s1, s2)
            groove = min(s1, s2)

            shade = base
            if weave > 0.42:
                shade += 1
            elif groove < -0.52:
                shade -= 1

            # Crisp crease between inner bottom shelf (y<=21) and front bottom face (y>=22)
            if y == 22 and 11 <= x <= 20 and front_willow[y][x] and not is_top_plane:
                if not front_willow[y - 1][x]:
                    shade = min(shade, 1)

            shade = max(1, min(5, shade))
            put(img, x, y, straw[shade])

    # Render red leather wrap at top crown (x=11..20, y<=9)
    for y in range(32):
        for x in range(32):
            if not leather_mask[y][x]:
                continue
            is_outer_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or not leather_mask[ny][nx]:
                    is_outer_edge = True
                    break
            if is_outer_edge:
                put(img, x, y, red[0])
                continue

            is_top_plane = (not front_leather[y][x]) or (y <= 4)
            if is_top_plane:
                shade = 5 if (x <= 15 and y == 3) else 4
            elif y == 5:
                shade = 4 if x <= 14 else 3
            else:
                shade = 3 if x <= 15 else 2

            # Diagonal bound leather strap seams & rawhide stitch highlight
            if (x + y) % 3 == 0:
                shade = max(1, shade - 1)
            if y == 4 and x in (13, 16, 18):
                shade = 5

            put(img, x, y, red[shade])

    # 4. Upright oak clamping brackets rising from the two feet to grip the hoop sides
    def draw_oak_clamp(x0, is_left_clamp):
        # x0 is 3 (left clamp x=3..7) or 24 (right clamp x=24..28)
        hline(img, x0 + 1, x0 + 3, 18, wood[0])
        for y in range(19, 21):
            put(img, x0, y, wood[0])
            put(img, x0 + 4, y, wood[0])
            for dx in range(1, 4):
                if is_left_clamp:
                    c = wood[6] if (y == 19 and dx <= 2) else wood[5]
                else:
                    c = wood[5] if (y == 19 and dx == 1) else wood[4]
                put(img, x0 + dx, y, c)
        for y in range(21, 25):
            put(img, x0, y, wood[0])
            put(img, x0 + 4, y, wood[0])
            for dx in range(1, 4):
                if is_left_clamp:
                    c = wood[4] if dx == 1 else (wood[3] if dx == 2 else wood[2])
                else:
                    c = wood[3] if dx == 1 else (wood[2] if dx == 2 else wood[1])
                put(img, x0 + dx, y, c)
        # Wooden dowel peg pinning clamp
        put(img, x0 + 2, 22, darkwood[1])
        put(img, x0 + 2, 21, wood[5] if is_left_clamp else wood[4])

    draw_oak_clamp(3, True)
    draw_oak_clamp(24, False)

    return img


def draw_lodge_mug_tree():
    """fa-lodge-mug-tree: 32x32 four stout wooden mugs hanging by broad handles from
    a low freestanding peg tree, with the front mug tilted to show its hollow mouth."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under freestanding round base
    for y in range(25, 31):
        for x in range(4, 28):
            d = ((x - 15.8) / 11.4) ** 2 + ((y - 27.6) / 3.1) ** 2
            if d <= 0.74:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, asphalt[0])

    # 2. Wide low freestanding turned wooden base (top plane y=22..27, front rim y=27..29)
    base_top = [[False] * 32 for _ in range(32)]
    base_all = [[False] * 32 for _ in range(32)]
    for y in range(21, 31):
        for x in range(4, 28):
            dt = ((x - 15.5) / 10.6) ** 2 + ((y - 24.8) / 2.8) ** 2
            db = ((x - 15.5) / 10.6) ** 2 + ((y - 26.7) / 2.8) ** 2
            if dt <= 1.0:
                base_top[y][x] = True
                base_all[y][x] = True
            elif db <= 1.0 or (24.8 <= y <= 26.7 and abs(x - 15.5) <= 10.6):
                base_all[y][x] = True

    for y in range(21, 31):
        for x in range(4, 28):
            if not base_all[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not base_all[y + dy][x + dx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, wood[0])
                continue

            if base_top[y][x]:
                r_top = math.hypot((x - 15.5) / 10.6, (y - 24.8) / 2.8)
                # Front bevel highlight along front lip of top plane
                if not base_top[y + 1][x]:
                    c = wood[6] if x <= 12 else (wood[5] if x <= 19 else wood[4])
                elif 12 <= x <= 19 and 24 <= y <= 26:
                    # Cast shadow under central post and tilted front mug
                    c = wood[1] if 13 <= x <= 18 else wood[2]
                elif 0.58 <= r_top <= 0.72:
                    # Turned decorative platter groove
                    c = wood[3] if x < 16 else wood[2]
                else:
                    if x <= 11 and y <= 24:
                        c = wood[6]
                    elif x <= 16:
                        c = wood[5]
                    elif x <= 21:
                        c = wood[4]
                    else:
                        c = wood[3]
                put(img, x, y, c)
            else:
                # Front vertical face of base
                if x <= 11:
                    c = wood[4]
                elif x <= 17:
                    c = wood[3]
                elif x <= 22:
                    c = wood[2]
                else:
                    c = wood[1]
                put(img, x, y, c)

    # 3. Mug #1 (Back/North Mug, x=10..17 barrel + x=17..21 broad handle on upper-back peg)
    # Stout barrel top rim & mouth (y=1..3)
    hline(img, 11, 16, 1, cedar[0])
    put(img, 10, 2, cedar[0])
    put(img, 17, 2, cedar[0])
    put(img, 11, 2, cedar[6])
    hline(img, 12, 15, 2, darkwood[1])
    put(img, 12, 2, darkwood[0])
    put(img, 13, 2, darkwood[0])
    put(img, 16, 2, cedar[4])

    put(img, 10, 3, cedar[0])
    put(img, 17, 3, cedar[0])
    hline(img, 11, 13, 3, cedar[6])
    hline(img, 14, 15, 3, cedar[5])
    put(img, 16, 3, cedar[4])

    # Mug #1 stout barrel body (y=4..8)
    barrel1_cols = (cedar[5], cedar[6], cedar[5], cedar[4], cedar[3], cedar[2])
    band1_cols = (cedar[3], cedar[4], cedar[3], cedar[2], cedar[1], cedar[1])
    for y in range(4, 8):
        put(img, 10, y, cedar[0])
        put(img, 17, y, cedar[0])
        cols = band1_cols if y == 6 else barrel1_cols
        for idx, x in enumerate(range(11, 17)):
            put(img, x, y, cols[idx])
    hline(img, 11, 16, 8, cedar[0])

    # Mug #1 broad handle arching right over the upper-back peg
    hline(img, 17, 20, 1, cedar[0])
    hline(img, 17, 20, 2, cedar[5])
    put(img, 18, 2, cedar[6])
    put(img, 21, 2, cedar[0])
    put(img, 17, 3, cedar[4])
    hline(img, 18, 19, 3, cedar[5])
    put(img, 20, 3, cedar[4])
    put(img, 21, 3, cedar[0])

    for y in (4, 5):
        put(img, 20, y, cedar[4] if y == 4 else cedar[3])
        put(img, 21, y, cedar[0])
    hline(img, 18, 20, 6, cedar[3])
    put(img, 21, 6, cedar[0])
    hline(img, 18, 20, 7, cedar[0])

    # Upper-back peg poking through Mug #1's handle loop (x=18..19, y=4..5)
    put(img, 18, 4, wood[5])
    put(img, 19, 4, wood[3])
    put(img, 18, 5, wood[2])
    put(img, 19, 5, wood[0])

    # 4. Central Peg Tree Post, Turned Finial, and Left/Right Pegs
    # Turned base collar at bottom of post (y=23..25)
    hline(img, 13, 18, 24, wood[3])
    put(img, 12, 24, wood[0])
    put(img, 19, 24, wood[0])
    put(img, 13, 24, wood[5])
    put(img, 14, 24, wood[4])
    hline(img, 13, 18, 25, wood[0])

    # Central vertical post shaft (x=13..18, y=8..23)
    for y in range(8, 24):
        put(img, 13, y, wood[0])
        put(img, 14, y, wood[5])
        put(img, 15, y, wood[4])
        put(img, 16, y, wood[3])
        put(img, 17, y, wood[2])
        put(img, 18, y, wood[0])

    # Top finial knob capping the post (x=13..18, y=5..8)
    hline(img, 14, 17, 5, wood[0])
    put(img, 13, 6, wood[0])
    put(img, 14, 6, wood[6])
    put(img, 15, 6, wood[6])
    put(img, 16, 6, wood[5])
    put(img, 17, 6, wood[4])
    put(img, 18, 6, wood[0])

    put(img, 13, 7, wood[0])
    put(img, 14, 7, wood[5])
    put(img, 15, 7, wood[4])
    put(img, 16, 7, wood[3])
    put(img, 17, 7, wood[2])
    put(img, 18, 7, wood[0])

    put(img, 13, 8, wood[0])
    put(img, 14, 8, wood[3])
    put(img, 15, 8, wood[2])
    put(img, 16, 8, wood[1])
    put(img, 17, 8, wood[1])
    put(img, 18, 8, wood[0])

    # Left and Right angled pegs emerging from the post at y=9..12
    for px, py, col in (
        (12, 10, wood[5]), (12, 11, wood[3]), (12, 12, wood[0]),
        (11, 10, wood[5]), (11, 11, wood[3]),
        (19, 10, wood[4]), (19, 11, wood[2]), (19, 12, wood[0]),
        (20, 10, wood[4]), (20, 11, wood[2]),
    ):
        put(img, px, py, col)

    # 5. Mug #2 (Left Mug, tilted outward on Left Peg, x=1..12, y=7..19)
    # Broad strap handle arching over Left Peg
    hline(img, 9, 11, 7, cedar[0])
    put(img, 8, 8, cedar[0])
    put(img, 9, 8, cedar[6])
    put(img, 10, 8, cedar[6])
    put(img, 11, 8, cedar[5])
    put(img, 12, 8, cedar[0])

    put(img, 8, 9, cedar[5])
    put(img, 9, 9, cedar[5])
    put(img, 10, 9, cedar[4])
    put(img, 11, 9, cedar[4])
    put(img, 12, 9, cedar[0])

    for hy in range(10, 13):
        put(img, 11, hy, cedar[4] if hy == 10 else cedar[3])
        put(img, 12, hy, cedar[0])
    hline(img, 9, 11, 13, cedar[3])
    hline(img, 9, 11, 14, cedar[0])

    # Left peg tip visibly poking forward through Left Mug's handle opening
    put(img, 9, 10, wood[6])
    put(img, 10, 10, wood[4])
    put(img, 9, 11, wood[3])
    put(img, 10, 11, wood[0])
    put(img, 9, 12, wood[0])

    # Left Mug stout tilted barrel (x=1..9, y=9..19)
    left_rows = {
        9:  (2, 6, [cedar[0]] * 5),
        10: (1, 8, [cedar[0], cedar[6], darkwood[0], darkwood[1], cedar[5], cedar[6], cedar[5], cedar[0]]),
        11: (1, 8, [cedar[0], cedar[6], darkwood[0], darkwood[2], cedar[6], cedar[5], cedar[4], cedar[0]]),
        12: (1, 9, [cedar[0], cedar[5], cedar[6], cedar[5], cedar[6], cedar[5], cedar[4], cedar[3], cedar[0]]),
        13: (1, 9, [cedar[0], cedar[5], cedar[5], cedar[6], cedar[5], cedar[4], cedar[3], cedar[2], cedar[0]]),
        14: (2, 9, [cedar[0], cedar[5], cedar[4], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]]),
        15: (2, 9, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[3], cedar[2], cedar[1], cedar[0]]),
        16: (2, 9, [cedar[0], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[1], cedar[0]]),
        17: (3, 9, [cedar[0], cedar[4], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]]),
        18: (3, 8, [cedar[0], cedar[3], cedar[2], cedar[1], cedar[1], cedar[0]]),
        19: (4, 7, [cedar[0]] * 4),
    }
    for ry, (rx0, rx1, cols) in left_rows.items():
        for idx, rx in enumerate(range(rx0, rx1 + 1)):
            put(img, rx, ry, cols[idx])

    # 6. Mug #3 (Right Mug, tilted outward on Right Peg, x=19..30, y=7..19)
    # Broad strap handle arching over Right Peg
    hline(img, 20, 22, 7, cedar[0])
    put(img, 19, 8, cedar[0])
    put(img, 20, 8, cedar[5])
    put(img, 21, 8, cedar[5])
    put(img, 22, 8, cedar[4])
    put(img, 23, 8, cedar[0])

    put(img, 19, 9, cedar[0])
    put(img, 20, 9, cedar[4])
    put(img, 21, 9, cedar[4])
    put(img, 22, 9, cedar[3])
    put(img, 23, 9, cedar[4])

    for hy in range(10, 13):
        put(img, 19, hy, cedar[0])
        put(img, 20, hy, cedar[4] if hy == 10 else cedar[3])
    hline(img, 20, 22, 13, cedar[2])
    hline(img, 20, 22, 14, cedar[0])

    # Right peg tip visibly poking forward through Right Mug's handle opening
    put(img, 21, 10, wood[5])
    put(img, 22, 10, wood[3])
    put(img, 21, 11, wood[2])
    put(img, 22, 11, wood[0])
    put(img, 22, 12, wood[0])

    # Right Mug stout tilted barrel (x=22..30, y=9..19)
    right_rows = {
        9:  (25, 29, [cedar[0]] * 5),
        10: (23, 30, [cedar[0], cedar[5], cedar[5], cedar[4], darkwood[0], darkwood[1], cedar[4], cedar[0]]),
        11: (23, 30, [cedar[0], cedar[5], cedar[4], cedar[5], darkwood[0], darkwood[2], cedar[4], cedar[0]]),
        12: (22, 30, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[4], cedar[5], cedar[4], cedar[3], cedar[0]]),
        13: (22, 30, [cedar[0], cedar[4], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[0]]),
        14: (22, 29, [cedar[0], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1], cedar[1], cedar[0]]),
        15: (22, 29, [cedar[0], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[1], cedar[0]]),
        16: (22, 29, [cedar[0], cedar[3], cedar[3], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0]]),
        17: (22, 28, [cedar[0], cedar[3], cedar[2], cedar[2], cedar[1], cedar[1], cedar[0]]),
        18: (23, 28, [cedar[0], cedar[2], cedar[2], cedar[1], cedar[1], cedar[0]]),
        19: (24, 27, [cedar[0]] * 4),
    }
    for ry, (rx0, rx1, cols) in right_rows.items():
        for idx, rx in enumerate(range(rx0, rx1 + 1)):
            put(img, rx, ry, cols[idx])

    # 7. Mug #4 (Front Mug, hanging from Front Peg by broad top handle, tilted forward to show hollow mouth)
    # Broad handle arching at top (x=13..18, y=10..14) around Front Peg tip
    hline(img, 14, 17, 10, cedar[0])
    put(img, 13, 11, cedar[0])
    put(img, 14, 11, cedar[6])
    put(img, 15, 11, cedar[6])
    put(img, 16, 11, cedar[5])
    put(img, 17, 11, cedar[4])
    put(img, 18, 11, cedar[0])

    put(img, 13, 12, cedar[0])
    put(img, 14, 12, cedar[5])
    put(img, 17, 12, cedar[4])
    put(img, 18, 12, cedar[0])

    put(img, 13, 13, cedar[0])
    put(img, 14, 13, cedar[5])
    put(img, 17, 13, cedar[3])
    put(img, 18, 13, cedar[0])

    put(img, 13, 14, cedar[0])
    put(img, 14, 14, cedar[4])
    put(img, 17, 14, cedar[3])
    put(img, 18, 14, cedar[0])

    # Front Peg tip sticking forward through Mug #4's handle opening (x=15..16, y=12..14)
    put(img, 15, 12, wood[6])
    put(img, 16, 12, wood[4])
    put(img, 15, 13, wood[4])
    put(img, 16, 13, wood[2])
    put(img, 15, 14, wood[0])
    put(img, 16, 14, wood[0])

    # Tilted Front Mug rim, deep hollow mouth cavity, and foreshortened stout wooden belly (y=14..25)
    front_mug_rows = {
        14: (13, 18, [cedar[0], cedar[5], cedar[0], cedar[0], cedar[4], cedar[0]]),
        15: (12, 19, [cedar[0], cedar[6], cedar[6], cedar[5], cedar[5], cedar[5], cedar[4], cedar[0]]),
        16: (11, 20, [cedar[0], cedar[6], darkwood[0], darkwood[0], darkwood[0], darkwood[0], darkwood[1], darkwood[1], cedar[4], cedar[0]]),
        17: (11, 20, [cedar[0], cedar[6], darkwood[0], darkwood[0], darkwood[0], darkwood[1], darkwood[2], cedar[1], cedar[4], cedar[0]]),
        18: (11, 20, [cedar[0], cedar[5], darkwood[1], darkwood[1], darkwood[2], cedar[1], cedar[1], cedar[2], cedar[4], cedar[0]]),
        19: (11, 20, [cedar[0], cedar[5], cedar[5], darkwood[2], cedar[1], cedar[2], cedar[2], cedar[4], cedar[3], cedar[0]]),
        20: (11, 20, [cedar[0], cedar[4], cedar[6], cedar[6], cedar[5], cedar[5], cedar[4], cedar[4], cedar[2], cedar[0]]),
        21: (11, 20, [cedar[0], cedar[5], cedar[5], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[2], cedar[0]]),
        22: (11, 20, [cedar[0], cedar[3], cedar[3], cedar[2], cedar[2], cedar[2], cedar[1], cedar[1], cedar[1], cedar[0]]),
        23: (12, 19, [cedar[0], cedar[4], cedar[4], cedar[3], cedar[3], cedar[2], cedar[1], cedar[0]]),
        24: (12, 19, [cedar[0], cedar[0], cedar[3], cedar[2], cedar[2], cedar[1], cedar[0], cedar[0]]),
        25: (14, 17, [cedar[0]] * 4),
    }
    for ry, (rx0, rx1, cols) in front_mug_rows.items():
        for idx, rx in enumerate(range(rx0, rx1 + 1)):
            put(img, rx, ry, cols[idx])

    return img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw and pathlib to keep standard helpers ready if extended
    _ = ImageDraw
    _ = pathlib.Path(out_dir)

    sprites = [
        ("fa-lodge-canoe-boot-tray", (32, 16), draw_canoe_boot_tray()),
        ("fa-hound-training-hoop", (32, 32), draw_hound_training_hoop()),
        ("fa-lodge-mug-tree", (32, 32), draw_lodge_mug_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()