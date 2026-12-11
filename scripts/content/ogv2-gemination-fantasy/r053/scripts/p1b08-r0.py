import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), c)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put_px(img, x, y, color)


def outline_mask(img, coords, outline_color):
    s = set(coords)
    for (x, y) in s:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in s:
                if 0 <= nx < img.width and 0 <= ny < img.height:
                    if img.getpixel((nx, ny))[3] == 0:
                        put_px(img, nx, ny, outline_color)


def draw_leek_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = PAL["yellow"]
    S = PAL["soil"]
    F = PAL["foliage"]
    M = PAL["midori"]
    C = PAL["cream"]
    SHAD = PAL["pavement"]

    # Contact shadow under teapot
    fill_ellipse(img, 16, 29, 10, 2.2, SHAD[1])
    fill_ellipse(img, 16, 29, 8, 1.5, SHAD[0])

    # Spout (left side breaking edge, x=2..8)
    spout_pts = [
        (3, 15), (4, 15), (2, 16), (3, 16), (4, 16), (5, 16),
        (3, 17), (4, 17), (5, 17), (6, 17),
        (4, 18), (5, 18), (6, 18), (7, 18),
        (5, 19), (6, 19), (7, 19), (8, 19),
        (6, 20), (7, 20), (8, 20), (9, 20),
        (7, 21), (8, 21), (9, 21),
        (8, 22), (9, 22),
    ]
    for (x, y) in spout_pts:
        c = Y[3]
        if y <= 16:
            c = Y[4]
        elif y >= 20 or x >= 7:
            c = Y[2]
        put_px(img, x, y, c)
    # Spout opening hole & highlight
    put_px(img, 3, 15, Y[5])
    put_px(img, 2, 15, Y[0])
    put_px(img, 3, 16, S[0])
    # Outline spout
    for (x, y) in spout_pts:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in spout_pts and nx < 9:
                put_px(img, nx, ny, Y[0])
    put_px(img, 2, 15, Y[0])
    put_px(img, 3, 14, Y[0])
    put_px(img, 4, 14, Y[0])

    # Loop handle (right side breaking edge, x=23..30)
    handle_outer = set()
    handle_hole = set()
    for y in range(16, 26):
        for x in range(23, 31):
            dist = ((x - 25.5) / 4.2) ** 2 + ((y - 20.5) / 4.5) ** 2
            dist_in = ((x - 25.5) / 2.1) ** 2 + ((y - 20.5) / 2.4) ** 2
            if dist <= 1.0:
                if dist_in <= 1.0 and x >= 25:
                    handle_hole.add((x, y))
                else:
                    handle_outer.add((x, y))
    for (x, y) in handle_outer:
        if y < 18:
            c = Y[4]
        elif x > 28 or y > 23:
            c = Y[1]
        elif x > 26:
            c = Y[2]
        else:
            c = Y[3]
        put_px(img, x, y, c)
    for (x, y) in handle_outer:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in handle_outer and nx >= 24:
                put_px(img, nx, ny, Y[0])

    # Stout teapot body (x=7..24, y=15..28)
    body_pixels = set()
    for y in range(15, 29):
        # Stout belly curve
        t = (y - 21.5) / 6.8
        rx = 9.2 * math.sqrt(max(0.15, 1.0 - 0.55 * (t ** 2)))
        if y == 28:
            rx = 6.2
        cx = 15.5
        for x in range(int(cx - rx), int(cx + rx + 1)):
            body_pixels.add((x, y))

    for (x, y) in body_pixels:
        # 3D spherical/cylindrical shading from top-left
        nx = (x - 15.5) / 9.2
        ny = (y - 21.0) / 7.0
        light = -0.6 * nx - 0.5 * ny
        if light > 0.42:
            c = Y[5]
        elif light > 0.15:
            c = Y[4]
        elif light > -0.18:
            c = Y[3]
        elif light > -0.45:
            c = Y[2]
        else:
            c = Y[1]
        # Decorative horizontal stripe band around belly
        if y in (21, 22):
            if light > 0.15:
                c = C[5] if y == 21 else Y[4]
            elif light > -0.25:
                c = C[3] if y == 21 else Y[3]
            else:
                c = C[1] if y == 21 else Y[2]
        # Foot ring at bottom
        if y == 27:
            c = Y[1] if x > 15 else Y[2]
        put_px(img, x, y, c)

    # Outline teapot body
    for (x, y) in body_pixels:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in body_pixels and ny >= 15:
                put_px(img, nx, ny, Y[0])

    # Specular gleam on upper-left belly
    put_px(img, 10, 18, Y[5])
    put_px(img, 11, 18, Y[5])
    put_px(img, 10, 19, Y[5])

    # Open rim (3/4 top plane ellipse at y=13..17, x=8..23)
    for y in range(12, 18):
        for x in range(8, 24):
            d_outer = ((x - 15.5) / 7.6) ** 2 + ((y - 14.8) / 2.8) ** 2
            d_inner = ((x - 15.5) / 6.0) ** 2 + ((y - 14.8) / 1.8) ** 2
            if d_outer <= 1.0:
                if d_inner <= 1.0:
                    # Rich dark potting soil inside rim
                    sc = S[2] if (x + y) % 3 == 0 else (S[1] if x < 16 else S[0])
                    if y == 15 and 12 <= x <= 18 and x % 2 == 0:
                        sc = S[3]
                    put_px(img, x, y, sc)
                else:
                    # Ceramic lip shading
                    if y <= 13:
                        rc = Y[4] if x < 17 else Y[3]
                    elif y == 14:
                        rc = Y[5] if x < 14 else (Y[4] if x < 19 else Y[2])
                    else:
                        rc = Y[5] if x < 13 else (Y[4] if x < 18 else Y[3])
                    put_px(img, x, y, rc)

    # Rim outer outline
    for x in range(9, 23):
        for y in range(12, 18):
            d_outer = ((x - 15.5) / 7.6) ** 2 + ((y - 14.8) / 2.8) ** 2
            if 0.82 < d_outer <= 1.18 and y <= 14:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, Y[0])

    # Spiral/layered leek stalks & fan of broad green blades rising from soil
    # Draw 3 stout white/cream leek pseudostems bundled in center (x=12..19, y=10..15)
    leek_bases = [
        # (cx, base_y, top_y, width)
        (13, 15, 11, 2),
        (18, 15, 11, 2),
        (15.5, 16, 10, 3),
    ]

    # Back blades first (darker/blue-green midori & foliage)
    back_blades = [
        # Far left arching broad blade
        [(13, 12), (11, 10), (9, 8), (7, 6), (5, 5), (3, 5)],
        # Back left-center tall blade
        [(14, 11), (13, 8), (11, 5), (10, 3), (9, 2)],
        # Back right-center tall blade
        [(17, 11), (18, 8), (20, 5), (21, 3), (22, 2)],
        # Far right arching broad blade
        [(18, 12), (20, 10), (22, 8), (24, 6), (26, 5), (28, 6)],
    ]

    blade_pixels = set()

    def draw_broad_blade(pts, ramp, is_front=False):
        local_px = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for s in range(steps + 1):
                t = s / steps
                px = x0 + (x1 - x0) * t
                py = y0 + (y1 - y0) * t
                prog = (i + t) / (len(pts) - 1)
                # Broad blade width (2-3px wide tapering at tip)
                w = 1.6 * (1.0 - 0.55 * prog)
                for dx in range(-2, 3):
                    for dy in range(-1, 2):
                        if dx * dx + dy * dy <= w * w + 0.25:
                            ix, iy = int(round(px + dx)), int(round(py + dy))
                            local_px.append((ix, iy, prog, dx, dy))
        for (ix, iy, prog, dx, dy) in local_px:
            if 1 <= ix < 31 and 1 <= iy < 17:
                if is_front:
                    if dx < 0 or dy < 0:
                        col = ramp[5] if prog > 0.35 else ramp[4]
                    elif dx == 0:
                        col = ramp[4] if prog > 0.2 else ramp[3]
                    else:
                        col = ramp[3] if prog > 0.4 else ramp[2]
                else:
                    col = ramp[3] if (dx <= 0 and prog > 0.3) else ramp[2]
                put_px(img, ix, iy, col)
                blade_pixels.add((ix, iy))

    for b in back_blades:
        draw_broad_blade(b, M, is_front=False)

    # Front fan of broad vivid green leek blades (folded V-channel look)
    front_blades = [
        # Left sweeping blade
        [(13, 12), (11, 10), (8, 8), (6, 8), (4, 9)],
        # Center-left tall fan blade
        [(15, 11), (14, 8), (13, 5), (12, 3)],
        # Center upright hero blade
        [(16, 11), (16, 8), (16, 5), (15, 2)],
        # Center-right tall fan blade
        [(17, 11), (18, 8), (19, 5), (20, 3)],
        # Right sweeping blade
        [(18, 12), (20, 10), (23, 8), (25, 8), (27, 9)],
    ]
    for b in front_blades:
        draw_broad_blade(b, F, is_front=True)

    # Leek white-to-pale-green spiral/sheathed stalks emerging from soil
    stalk_px = set()
    for y in range(10, 16):
        for x in range(12, 20):
            if y == 15 and (x < 13 or x > 18):
                continue
            if y == 10 and (x < 13 or x > 18):
                continue
            stalk_px.add((x, y))
            # Sheath layers transitioning cream -> light green
            if y >= 13:
                if x in (12, 15, 18):
                    c = C[5] if x < 16 else C[3]
                elif x < 16:
                    c = C[6]
                else:
                    c = C[4]
            elif y == 12:
                c = F[6] if x < 16 else M[5]
            else:
                # V-shaped spiral leaf-sheath chevrons
                c = F[5] if (x + y) % 2 == 0 else F[4]
                if x >= 17:
                    c = F[3]
            put_px(img, x, y, c)

    # Vertical stalk divisions so 3 distinct leeks read clearly
    for y in range(11, 15):
        put_px(img, 14, y, M[3] if y < 13 else C[2])
        put_px(img, 17, y, M[2] if y < 13 else C[1])

    # Crisp highlights along central blades
    for (hx, hy) in [(15, 3), (15, 4), (15, 6), (12, 4), (13, 6), (8, 7), (19, 4), (22, 7)]:
        put_px(img, hx, hy, F[6])

    # Dark foliage[0] outline around all leek blades above teapot
    all_plant = blade_pixels | stalk_px
    for (x, y) in list(all_plant):
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in all_plant and ny <= 13:
                if 0 <= nx < 32 and 0 <= ny < 32:
                    cur = img.getpixel((nx, ny))
                    if cur[3] == 0 or ny < 12:
                        if cur[3] == 0:
                            put_px(img, nx, ny, F[0])

    # Re-assert front rim lip overlapping base of stalks for 3/4 depth
    for x in range(10, 22):
        y_front = 16 if 11 <= x <= 20 else 15
        put_px(img, x, y_front, Y[5] if x < 15 else (Y[4] if x < 19 else Y[3]))
        put_px(img, x, y_front + 1, Y[3] if x < 16 else Y[2])
    # Soil shadow tuck behind front lip
    for x in range(12, 20):
        put_px(img, x, 15, S[1] if (x % 2 == 0) else C[3])
    put_px(img, 14, 15, C[5])
    put_px(img, 15, 15, C[6])
    put_px(img, 16, 15, C[4])

    return img


def draw_strawberry_tart_bed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    TC = PAL["brick"]     # Terracotta ramp
    RT = PAL["rooftile"]  # Warm terracotta highlights
    S = PAL["soil"]
    F = PAL["foliage"]
    R = PAL["red"]
    Y = PAL["yellow"]
    SHAD = PAL["pavement"]

    # Contact shadow under low wide tart planter
    fill_ellipse(img, 15.5, 27.5, 13.5, 3.2, SHAD[1])
    fill_ellipse(img, 15.5, 27.5, 11.5, 2.2, SHAD[0])

    # Low terracotta tart-shell planter
    # Base front wall: fluted vertical ribs from y=17..26, x=3..28
    base_px = set()
    for y in range(16, 28):
        # Slightly tapered tart pan sides
        shrink = max(0, (y - 18) * 0.28)
        rx = 13.0 - shrink
        ry_curve = 4.2 - (y - 18) * 0.05
        for x in range(2, 30):
            dx = (x - 15.5) / rx
            # Bottom curve follows 3/4 ellipse
            y_bot = 23.2 + 3.6 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            y_top = 15.0 + 3.8 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            if abs(dx) <= 1.0 and y <= y_bot and y >= y_top - 1.5:
                base_px.add((x, y))

    for (x, y) in base_px:
        # Fluted tart-shell vertical ribs every 3 pixels
        flute_phase = (x - 3) % 3  # 0: ridge left-lit, 1: crest, 2: groove
        global_nx = (x - 15.5) / 13.0
        # Overall left-to-right cylindrical shading + local flute shading
        shade_idx = 4
        if global_nx < -0.35:
            shade_idx = 5 if flute_phase == 0 else (4 if flute_phase == 1 else 3)
        elif global_nx < 0.25:
            shade_idx = 5 if flute_phase == 0 else (4 if flute_phase == 1 else 2)
        else:
            shade_idx = 4 if flute_phase == 0 else (3 if flute_phase == 1 else 1)
        if y >= 25:
            shade_idx = max(1, shade_idx - 1)
        col = TC[min(6, max(1, shade_idx))]
        put_px(img, x, y, col)

    # Top plane of tart shell: scalloped / fluted rim ellipse (center 15.5, 14.5, rx=13.2, ry=5.8)
    rim_px = set()
    soil_px = set()
    for y in range(7, 22):
        for x in range(1, 31):
            ang = math.atan2((y - 14.5) / 5.8, (x - 15.5) / 13.2)
            # 16-lobe fluted tart scallop wave
            scallop = 1.0 + 0.065 * math.cos(14 * ang)
            r_norm = math.sqrt(((x - 15.5) / 13.2) ** 2 + ((y - 14.5) / 5.8) ** 2) / scallop
            r_inner = math.sqrt(((x - 15.5) / 10.6) ** 2 + ((y - 14.5) / 4.2) ** 2) / (1.0 + 0.04 * math.cos(14 * ang))
            if r_norm <= 1.0:
                if r_inner <= 1.0:
                    soil_px.add((x, y))
                else:
                    rim_px.add((x, y))

    # Draw soil inside bed
    for (x, y) in soil_px:
        sc = S[2] if (x * 3 + y * 5) % 4 == 0 else (S[1] if y > 13 else S[0])
        if (x + y) % 5 == 0 and y >= 14:
            sc = S[3]
        put_px(img, x, y, sc)

    # Draw fluted scalloped terracotta rim
    for (x, y) in rim_px:
        ang = math.atan2((y - 14.5) / 5.8, (x - 15.5) / 13.2)
        lobe = math.cos(14 * ang)
        is_front = y >= 15
        if not is_front:
            # Back rim
            if x < 15:
                c = TC[5] if lobe > 0 else TC[4]
            else:
                c = TC[4] if lobe > 0 else TC[3]
            # Inner shadow lip on back wall
            r_in_check = ((x - 15.5) / 11.2) ** 2 + ((y - 14.8) / 4.5) ** 2
            if r_in_check < 1.05 and y < 14:
                c = TC[2] if x < 16 else TC[1]
        else:
            # Scalloped front rim catching top-left light
            flute_phase = (x - 3) % 3
            if x < 14:
                c = TC[6] if (lobe > 0.1 or flute_phase == 0) else TC[5]
            elif x < 21:
                c = TC[6] if flute_phase == 0 else (TC[5] if lobe > 0 else TC[4])
            else:
                c = TC[5] if flute_phase == 0 else (TC[4] if lobe > 0 else TC[3])
        put_px(img, x, y, c)

    # Crisp dark brick[0] outline around entire terracotta planter + front scalloped overhang line
    all_pot = base_px | rim_px | soil_px
    for (x, y) in all_pot:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in all_pot:
                put_px(img, nx, ny, TC[0])

    # Distinct dark terracotta shadow under the scalloped front rim lip so scallops pop over fluted wall
    for x in range(4, 28):
        for y in range(17, 22):
            if (x, y) in rim_px and (x, y + 1) in base_px and (x, y + 1) not in rim_px:
                put_px(img, x, y + 1, TC[1] if (x - 3) % 3 != 2 else TC[0])

    # Leafy strawberry crown mound nestled inside the tart shell (x=5..26, y=6..18)
    leaf_px = set()
    # Serrated broad strawberry leaflets radiating around mound
    leaf_clusters = [
        # (cx, cy, rx, ry, shade_bias)
        (8, 13, 3.6, 2.2, 0),
        (6, 15, 2.8, 1.8, 0),
        (11, 10, 3.8, 2.4, 1),
        (16, 9, 4.2, 2.5, 1),
        (21, 10, 3.8, 2.4, -1),
        (24, 13, 3.5, 2.2, -1),
        (25, 15, 2.6, 1.8, -1),
        (13, 16, 3.5, 2.0, 0),
        (19, 16, 3.5, 2.0, -1),
        (15.5, 13, 6.5, 3.5, 0),
    ]
    for (cx, cy, rx, ry, bias) in leaf_clusters:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                # Slight serration on outer edge
                serr = 0.12 * (((x * 7 + y * 11) % 3) - 1)
                if d <= 1.0 + serr:
                    leaf_px.add((x, y))

    for (x, y) in leaf_px:
        # Volumetric top-left lit foliage
        nx = (x - 15.0) / 10.0
        ny = (y - 12.0) / 5.5
        val = -0.5 * nx - 0.6 * ny
        # Leaf vein & leaflet separation texture
        if (x + y * 2) % 6 == 0 and y > 10:
            idx = 2
        elif val > 0.35:
            idx = 5
        elif val > 0.05:
            idx = 4
        elif val > -0.25:
            idx = 3
        else:
            idx = 2
        # Bright sunlit leaf tips on top-left leaflets
        if y <= 9 and x <= 18 and (x + y) % 2 == 0:
            idx = min(6, idx + 1)
        put_px(img, x, y, F[idx])

    # Outline leafy crown with foliage[0] where above back rim, and dark tuck into soil
    for (x, y) in leaf_px:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in leaf_px:
                if ny <= 12 or (nx, ny) in soil_px:
                    put_px(img, nx, ny, F[0])
                elif (nx, ny) in rim_px and ny >= 16 and dy == 1:
                    # Leaves slightly resting on/behind scalloped front rim
                    pass

    # Helper to draw one plump 3D strawberry with green calyx cap & yellow achenes (seeds)
    def draw_berry(bx, by, tilt_dir):
        # tilt_dir: -1 leans left, 0 center-front, 1 leans right
        b_px = []
        for dy in range(-3, 5):
            for dx in range(-3, 4):
                # Heart/conical berry silhouette tapering toward bottom tip
                sy = dy / 3.6
                taper = 1.0 - 0.35 * max(0.0, sy)
                sx = (dx - tilt_dir * 0.35 * dy) / (3.1 * taper)
                if sx * sx + sy * sy <= 1.0:
                    b_px.append((bx + dx, by + dy, dx, dy))

        b_set = {(px, py) for (px, py, _, _) in b_px}
        # Outline berry in red[0]
        for (px, py) in b_set:
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (px + ox, py + oy) not in b_set:
                    put_px(img, px + ox, py + oy, R[0])

        # Shade berry body
        for (px, py, dx, dy) in b_px:
            light = -0.55 * (dx / 3.0) - 0.55 * (dy / 3.5)
            if light > 0.45:
                c = R[5]
            elif light > 0.12:
                c = R[4]
            elif light > -0.22:
                c = R[3]
            elif light > -0.55:
                c = R[2]
            else:
                c = R[1]
            put_px(img, px, py, c)

        # Tiny yellow seed achenes
        seeds = [(-1, 0), (1, -1), (0, 2), (2, 1), (-1, 2)]
        for (sdx, sdy) in seeds:
            if (bx + sdx, by + sdy) in b_set:
                put_px(img, bx + sdx, by + sdy, Y[4] if sdx <= 0 else Y[3])

        # Glossy white-pink highlight dot on top-left shoulder
        if (bx - 1, by - 1) in b_set:
            put_px(img, bx - 1, by - 1, R[5])

        # Green calyx leaf star on top of strawberry
        calyx_cx = bx - tilt_dir
        calyx_cy = by - 3
        calyx_pts = [
            (calyx_cx, calyx_cy),
            (calyx_cx - 1, calyx_cy),
            (calyx_cx + 1, calyx_cy),
            (calyx_cx - 2, calyx_cy + 1),
            (calyx_cx, calyx_cy + 1),
            (calyx_cx + 2, calyx_cy + 1),
            (calyx_cx, calyx_cy - 1),
        ]
        for (cxp, cyp) in calyx_pts:
            col = F[5] if cxp <= calyx_cx and cyp <= calyx_cy else F[4]
            if cxp > calyx_cx + 1:
                col = F[3]
            put_px(img, cxp, cyp, col)
        put_px(img, calyx_cx, calyx_cy - 2, F[0])

    # Three distinct red strawberries nestled in the leafy crown above scalloped front:
    # 1. Back-top berry (slightly higher)
    draw_berry(16, 10, 0)
    # 2. Front-left berry nestled left
    draw_berry(10, 13, -1)
    # 3. Front-right berry nestled right
    draw_berry(21, 13, 1)

    # Small foreground leaflet accents framing berries without hiding them
    for (lx, ly, lc) in [
        (14, 15, F[4]), (15, 15, F[5]), (16, 16, F[3]), (17, 15, F[3]),
        (6, 14, F[5]), (7, 15, F[4]), (25, 14, F[3]), (24, 15, F[2]),
    ]:
        put_px(img, lx, ly, lc)

    return img


def draw_rhubarb_fountain():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    ST = PAL["stone"]
    G = PAL["glass"]     # Crisp water blues/teals
    CW = PAL["coolwhite"]
    W = PAL["white"]
    R = PAL["red"]       # Bright crimson rhubarb stems
    MP = PAL["maple"]    # Deep crimson stem shadows
    BR = PAL["cha"]      # Bronze rhubarb leaf ramp
    RT = PAL["rooftile"] # Warm bronze-amber leaf highlights
    MS = PAL["moss"]     # Olive-bronze undertones
    SHAD = PAL["pavement"]

    # Contact shadow across 48x32 ground plane
    fill_ellipse(img, 24, 28, 19.5, 3.2, SHAD[1])
    fill_ellipse(img, 24, 28, 16.5, 2.2, SHAD[0])

    # Low stone catch-basin curb on ground (x=6..41, y=20..29) so fountain sits grounded in 3/4 view
    basin_wall = set()
    basin_rim = set()
    basin_water = set()
    for y in range(18, 30):
        for x in range(6, 42):
            d_wall = ((x - 24.0) / 17.5) ** 2 + ((y - 24.5) / 5.2) ** 2
            d_top = ((x - 24.0) / 17.5) ** 2 + ((y - 22.5) / 4.6) ** 2
            d_in = ((x - 24.0) / 14.8) ** 2 + ((y - 22.5) / 3.3) ** 2
            if d_top <= 1.0:
                if d_in <= 1.0:
                    basin_water.add((x, y))
                else:
                    basin_rim.add((x, y))
            elif d_wall <= 1.0 and y >= 22:
                basin_wall.add((x, y))

    for (x, y) in basin_wall:
        nx = (x - 24.0) / 17.5
        c = ST[4] if nx < -0.3 else (ST[3] if nx < 0.25 else ST[2])
        if y >= 28 or nx > 0.6:
            c = ST[1]
        # Subtle stone block joints
        if x in (14, 24, 34) and y >= 24:
            c = ST[1]
        put_px(img, x, y, c)

    for (x, y) in basin_rim:
        if y < 22:
            c = ST[5] if x < 24 else ST[4]
        else:
            c = ST[6] if x < 20 else (ST[5] if x < 30 else ST[4])
        put_px(img, x, y, c)

    for (x, y) in basin_water:
        c = G[3] if (x + y) % 4 != 0 else G[4]
        if y <= 21:
            c = G[2]
        # Water ripples around base
        if ((x - 28) ** 2) // 9 + ((y - 23) ** 2) == 3:
            c = G[5]
        put_px(img, x, y, c)

    all_basin = basin_wall | basin_rim | basin_water
    outline_mask(img, all_basin, ST[0])

    # Short thick red rhubarb stems rising from the basin!
    # Back stem (left-center, taller: x=12..17, y=12..23) supporting high back leaf
    back_stem_px = set()
    for y in range(11, 24):
        cx = 14.5 + (y - 17) * 0.15
        for x in range(int(cx - 2.6), int(cx + 2.8)):
            back_stem_px.add((x, y))
    for (x, y) in back_stem_px:
        dx = x - (14.5 + (y - 17) * 0.15)
        # Celery/rhubarb ribbed red stalk shading
        if dx < -1.0:
            c = R[5]
        elif dx < 0.3:
            c = R[4]
        elif dx < 1.3:
            c = R[3]
        else:
            c = MP[2]
        if y >= 22:
            c = MP[3] if dx < 0 else MP[1]
        put_px(img, x, y, c)
    for (x, y) in back_stem_px:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + ox, y + oy) not in back_stem_px and 11 <= y + oy <= 23:
                put_px(img, x + ox, y + oy, MP[0])

    # Front-right short red rhubarb stem (shorter: x=30..36, y=17..24) supporting low front leaf
    front_stem_px = set()
    for y in range(16, 25):
        cx = 32.5 - (y - 20) * 0.2
        for x in range(int(cx - 2.6), int(cx + 2.8)):
            front_stem_px.add((x, y))
    for (x, y) in front_stem_px:
        dx = x - (32.5 - (y - 20) * 0.2)
        if dx < -1.0:
            c = R[5]
        elif dx < 0.3:
            c = R[4]
        elif dx < 1.3:
            c = R[3]
        else:
            c = MP[2]
        put_px(img, x, y, c)
    for (x, y) in front_stem_px:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + ox, y + oy) not in front_stem_px and 16 <= y + oy <= 24:
                put_px(img, x + ox, y + oy, MP[0])

    # Helper to draw a broad wavy heart-shaped bronze rhubarb leaf in 3/4 view
    def make_rhubarb_leaf(cx, cy, rx, ry, tilt_sign, y_slope):
        """
        tilt_sign: +1 means high on left, tilts down-right to pour rightwards (back leaf)
                   -1 means high on right, tilts down-left to catch & spill leftwards (front leaf)
        """
        leaf_coords = {}
        for y in range(1, 30):
            for x in range(1, 47):
                # Rotate/skew coordinate for leaf tilt
                ux = (x - cx) / rx
                uy = (y - cy - (x - cx) * y_slope) / ry
                # Heart-like broad rhubarb leaf with ruffled lobes and notched base
                ang = math.atan2(uy, ux * tilt_sign)
                # Broad cordate/triangular-ovate rhubarb shape: wider near base (-x*tilt_sign), pointed pouring tip (+x*tilt_sign)
                # Along pouring axis: s goes from -1 (notched petiole base) to +1.15 (pouring tip)
                s = ux * tilt_sign
                # Width envelope tapers toward pouring tip, widens into ruffled lobes at rear/sides
                if s < -1.05 or s > 1.18:
                    continue
                half_w = 0.96 * math.sqrt(max(0.0, 1.0 - ((s - 0.05) / 1.13) ** 2))
                # Wavy ruffled margin characteristic of rhubarb leaves
                ruffle = 0.11 * math.sin(s * 9.5) + 0.06 * math.cos(uy * 8.0)
                # Cordate notch at stem attachment side (s near -0.85, uy near 0)
                notch = 0.28 * math.exp(-((uy / 0.32) ** 2)) if s < -0.55 else 0.0
                if s < -0.75 + notch:
                    continue
                if abs(uy) <= half_w + ruffle:
                    # Concave trough depth (0 at center midrib channel, 1 at curled outer edges)
                    trough = abs(uy) / max(0.15, half_w + ruffle)
                    leaf_coords[(x, y)] = (s, uy, trough, half_w + ruffle)
        return leaf_coords

    # 1. HIGH BACK LEAF (left-to-center, x=3..27, y=2..15), tilting DOWN-RIGHT toward x=26, y=11
    back_leaf = make_rhubarb_leaf(cx=15.0, cy=8.2, rx=11.5, ry=5.2, tilt_sign=1.0, y_slope=0.20)

    # Draw thick bronze under-edge (2px thickness on front-facing lower rim for 3/4 slab volume)
    back_under = set()
    for (x, y) in back_leaf:
        if (x, y + 1) not in back_leaf:
            back_under.add((x, y + 1))
            if x < 22 and (x, y + 2) not in back_leaf:
                back_under.add((x, y + 2))

    for (x, y) in back_under:
        c = BR[3] if x < 14 else (BR[2] if x < 21 else BR[1])
        put_px(img, x, y, c)

    for (x, y), (s, uy, trough, hw) in back_leaf.items():
        # Concave bronze leaf surface: upper-back curled lobe catches warm bronze-gold highlight,
        # central midrib channel holds water/deep bronze, lower-front curled lobe has rim light + shaded underside
        # Top-left directional lighting
        light = -0.35 * s - 0.45 * uy + 0.25 * (trough - 0.5)
        if uy < -0.15:
            # Far side of concave leaf bowl facing down-right light? No, far wall faces towards viewer/bottom-right -> lit!
            sh = 6 if (trough > 0.7 and x < 16) else (5 if light > -0.1 else 4)
        else:
            # Near side curls up, inside slopes away from top-left light, rim crest catches light
            if trough > 0.78:
                sh = 6 if x < 14 else 5
            else:
                sh = 3 if trough > 0.35 else 2
        col = BR[min(7, max(1, sh))]

        # Warm bronze-olive tint & crimson-bronze venation
        if abs(uy) < 0.14 and s < 0.85:
            # Reddish-bronze central midrib vein continuing from red stem!
            col = R[3] if s < 0.1 else BR[3]
        elif abs(abs(uy) - (0.32 + 0.25 * ((s * 3) % 1.0))) < 0.08 and trough < 0.82:
            # Lateral bronze leaf veins
            col = RT[4] if uy < 0 else BR[4]
        elif (x + y) % 7 == 0 and trough > 0.5 and uy < 0:
            col = MS[3]  # Subtle olive-bronze patina

        put_px(img, x, y, col)

    # Pooled water channel inside high back leaf flowing rightwards toward pouring tip (x=13..26)
    for (x, y), (s, uy, trough, hw) in back_leaf.items():
        if s > -0.25 and abs(uy) <= 0.30 * (1.1 - 0.3 * s):
            wc = G[4] if uy < 0 else G[5]
            if (x + y) % 3 == 0 and s > 0.3:
                wc = G[6]
            put_px(img, x, y, wc)

    outline_mask(img, set(back_leaf.keys()) | back_under, BR[0])

    # 2. LOW FRONT LEAF (center-right, x=20..44, y=11..24), tilting OPPOSITE direction (DOWN-LEFT)
    # High ruffled lobe on right (x=43, y=13), pouring spout tilting down-left to x=20, y=20!
    front_leaf = make_rhubarb_leaf(cx=32.5, cy=17.0, rx=11.8, ry=5.4, tilt_sign=-1.0, y_slope=-0.20)

    front_under = set()
    for (x, y) in front_leaf:
        if (x, y + 1) not in front_leaf:
            front_under.add((x, y + 1))
            if x > 24 and (x, y + 2) not in front_leaf:
                front_under.add((x, y + 2))

    # Clear outline space for front leaf overlapping back elements cleanly
    for (x, y) in set(front_leaf.keys()) | front_under:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + ox, y + oy
            if (nx, ny) not in front_leaf and (nx, ny) not in front_under:
                put_px(img, nx, ny, BR[0])

    for (x, y) in front_under:
        c = BR[3] if x < 30 else (BR[2] if x < 38 else BR[1])
        put_px(img, x, y, c)

    for (x, y), (s, uy, trough, hw) in front_leaf.items():
        # Opposite tilt: s=-1 is right base, s=+1 is left pouring tip
        if uy < -0.12:
            sh = 6 if (trough > 0.65 and x < 34) else (5 if x < 37 else 4)
        else:
            if trough > 0.78:
                sh = 6 if x < 30 else (5 if x < 38 else 4)
            else:
                sh = 3 if trough > 0.35 else 2
        col = BR[min(7, max(1, sh))]

        # Red-bronze midrib & lateral veins
        if abs(uy) < 0.14 and s < 0.8:
            col = R[3] if s < 0.0 else BR[3]
        elif abs(abs(uy) - (0.30 + 0.25 * ((s * 3) % 1.0))) < 0.08 and trough < 0.82:
            col = RT[5] if (uy < 0 and x < 35) else BR[4]
        elif (x * 2 + y) % 7 == 0 and trough > 0.55 and uy < 0:
            col = MS[3]

        put_px(img, x, y, col)

    # Pooled turquoise/blue water inside low front leaf bowl (catching fall at x=25..33, spilling left at x=21..25)
    for (x, y), (s, uy, trough, hw) in front_leaf.items():
        if s > -0.35 and abs(uy) <= 0.44 * (1.05 - 0.25 * s):
            wc = G[3] if uy > 0.1 else (G[4] if (x + y) % 2 == 0 else G[5])
            if 25 <= x <= 29:
                wc = G[5] if (x + y) % 2 == 0 else G[6]
            put_px(img, x, y, wc)

    # 3. SPILLING WATERFALLS!
    # Stream A: Spilling from high back leaf tip (x=25..27, y=10..11) INTO low front leaf bowl (x=26..28, y=17..18)
    for y in range(10, 19):
        # Slightly arcing waterfall curtain (3-4px wide)
        arc_x = 26 + (1 if y >= 13 else 0)
        put_px(img, arc_x - 1, y, G[5] if y % 2 == 0 else G[6])
        put_px(img, arc_x, y, CW[5] if y % 3 != 2 else G[6])
        put_px(img, arc_x + 1, y, G[4] if y % 2 == 0 else G[5])
        if y >= 14:
            put_px(img, arc_x + 2, y, G[3])
        # Crisp dark water-glass edge only where background is dark/empty so waterfall reads sharply
        for side_x in (arc_x - 2, arc_x + 2):
            if 0 <= side_x < 48 and img.getpixel((side_x, y))[3] == 0:
                put_px(img, side_x, y, G[1])

    # White frothy splash & droplets where Stream A hits front leaf pool (around x=25..29, y=17..19)
    splash_a = [
        (25, 17, CW[5]), (26, 18, W[6]), (27, 18, CW[5]), (28, 17, G[6]),
        (24, 16, CW[5]), (29, 16, G[6]), (25, 19, G[5]), (28, 18, CW[4]),
    ]
    for (sx, sy, sc) in splash_a:
        put_px(img, sx, sy, sc)

    # Stream B: Spilling from low front leaf's left tip (x=20..22, y=19..20) down into the stone catch basin (y=21..25)
    for y in range(19, 25):
        bx = 21 - (1 if y >= 21 else 0)
        put_px(img, bx, y, CW[5] if y % 2 == 0 else G[6])
        put_px(img, bx + 1, y, G[5] if y % 2 == 1 else G[4])
        if y >= 21:
            put_px(img, bx - 1, y, G[4])

    # Frothy splash & concentric ripple ring in lower basin pool around x=18..23, y=23..25
    splash_b = [
        (19, 24, W[6]), (20, 24, CW[5]), (21, 24, CW[5]), (22, 24, G[6]),
        (18, 23, G[6]), (23, 23, G[5]),
        (17, 24, G[5]), (24, 24, G[5]), (19, 25, G[5]), (22, 25, G[5]),
    ]
    for (sx, sy, sc) in splash_b:
        put_px(img, sx, sy, sc)

    # Specular metallic-bronze sheen dots on top-left ruffled crests of both rhubarb leaves
    for (hx, hy) in [(8, 5), (9, 5), (11, 4), (12, 4), (35, 12), (36, 12), (39, 13)]:
        put_px(img, hx, hy, BR[7])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: invalid palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-spiral-leek-planter", (32, 32), draw_leek_planter()),
        ("fa-garden-strawberry-tart-bed", (32, 32), draw_strawberry_tart_bed()),
        ("fa-garden-rhubarb-fountain", (48, 32), draw_rhubarb_fountain()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()