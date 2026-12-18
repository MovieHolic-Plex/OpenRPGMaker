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

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = set()
for ramp in P.values():
    for c in ramp:
        VALID_RGB.add(c[:3])

def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)

def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_crescent_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = P["steel"]
    bl = P["blue"]
    yl = P["yellow"]
    wd = P["wood"]
    ink = P["ink"]

    # 1. Contact shadow under runners
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 28.0) / 2.2
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, ink[0] if dx * dx + dy * dy < 0.65 else ink[1])

    # 2. Two curved wooden/dark-metal rocking runners (front and back)
    # Back runner (y around 24..26)
    for x in range(6, 26):
        ry = int(round(24.0 + 1.8 * (1.0 - ((x - 15.5) / 10.0) ** 2)))
        put(img, x, ry - 1, wd[0])
        put(img, x, ry, wd[2] if x < 16 else wd[1])
        put(img, x, ry + 1, wd[0])

    # Front runner (y around 26..29) with upturned scroll ends
    for x in range(4, 28):
        norm = (x - 15.5) / 11.5
        ry = int(round(26.2 + 2.8 * (1.0 - norm * norm)))
        put(img, x, ry - 1, wd[0])
        shade = wd[5] if x < 12 else (wd[4] if x < 20 else wd[3])
        put(img, x, ry, shade)
        put(img, x, ry + 1, wd[2] if x < 18 else wd[1])
        put(img, x, ry + 2, wd[0])
    # Runner struts connecting cradle base to runners
    for sx in (10, 21):
        for sy in range(23, 28):
            put(img, sx - 1, sy, wd[0])
            put(img, sx, sy, wd[4] if sx == 10 else wd[3])
            put(img, sx + 1, sy, wd[0])

    # 3. Crescent cradle body & deep blue cushion
    # We construct the silver crescent body and inner cushion using geometric masks
    body_mask = set()
    cushion_mask = set()
    top_rim_mask = set()

    for y in range(3, 26):
        for x in range(2, 30):
            # Outer crescent boundary
            dx = (x - 15.5) / 13.5
            dy = (y - 14.5) / 11.2
            d_out = dx * dx + dy * dy

            # Inner cutout boundary that creates the upturned horn tips at top-left & top-right
            dx_in = (x - 15.5) / 9.2
            dy_in = (y - 8.2) / 7.2
            d_in = dx_in * dx_in + dy_in * dy_in

            if d_out <= 1.0 and d_in >= 1.0 and y >= 4:
                body_mask.add((x, y))
                # Top plane / inner rim thickness (3/4 top-down view)
                dx_in2 = (x - 15.5) / 10.6
                dy_in2 = (y - 9.6) / 8.5
                if dx_in2 * dx_in2 + dy_in2 * dy_in2 <= 1.0 or y <= 10:
                    top_rim_mask.add((x, y))

            # Deep blue cushion nestled inside the crescent hollow (visible from 3/4 top view)
            dx_c = (x - 15.5) / 8.8
            dy_c = (y - 12.2) / 4.8
            if dx_c * dx_c + dy_c * dy_c <= 1.0 and d_in < 1.15 and y >= 9:
                cushion_mask.add((x, y))

    # Draw cushion first so front crescent rim overlaps it cleanly
    for (x, y) in cushion_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cushion_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, bl[0])
        else:
            # Plump tufted pillow shading (top-left light)
            dist_l = ((x - 12.5) / 6.0) ** 2 + ((y - 10.8) / 3.2) ** 2
            if dist_l < 0.25:
                c = bl[5]
            elif dist_l < 0.65:
                c = bl[4]
            elif y < 13 and x < 19:
                c = bl[3]
            elif y < 15:
                c = bl[2]
            else:
                c = bl[1]
            # Tuft creases
            if (x in (12, 19) and y in (11, 12)) or (x == 15 and y == 12):
                c = bl[1]
            put(img, x, y, c)

    # Draw silver crescent body (overlapping lower edge of cushion for 3/4 depth)
    for (x, y) in body_mask:
        # Check if on outer boundary of the silver crescent
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                is_outline = True
                break

        if is_outline:
            put(img, x, y, st[0])
        else:
            # Separate top plane from broad near front face
            is_top_plane = (x, y) in top_rim_mask and y < 16
            # Highlight border line between top plane and front face
            is_ridge = (x, y) in top_rim_mask and (x, y + 1) in body_mask and (x, y + 1) not in top_rim_mask
            if is_ridge:
                put(img, x, y, st[6] if x < 21 else st[5])
            elif is_top_plane:
                if x < 11:
                    put(img, x, y, st[6])
                elif x < 20:
                    put(img, x, y, st[5])
                else:
                    put(img, x, y, st[4])
            else:
                # Broad near front side of the silver crescent
                if y >= 23:
                    c = st[1]
                elif x < 9:
                    c = st[5] if y < 18 else st[4]
                elif x < 17:
                    c = st[4] if y < 20 else st[3]
                elif x < 23:
                    c = st[3] if y < 20 else st[2]
                else:
                    c = st[2] if y < 19 else st[1]
                put(img, x, y, c)

    # Refine horn tips for crisp upturned silver points
    for hx, hy, is_left in ((4, 4, True), (27, 4, False)):
        put(img, hx, hy, st[0])
        put(img, hx, hy + 1, st[6] if is_left else st[4])

    # 4. Single Gold Star emblem on the broad near side (centered around x=15..16, y=18..19)
    star_outline = [
        (15, 14), (16, 14),
        (14, 15), (17, 15),
        (12, 16), (13, 16), (18, 16), (19, 16),
        (11, 17), (20, 17),
        (12, 18), (13, 18), (18, 18), (19, 18),
        (13, 19), (18, 19),
        (12, 20), (14, 20), (15, 20), (16, 20), (17, 20), (19, 20),
        (13, 21), (18, 21),
        (15, 22), (16, 22)
    ]
    for sx, sy in star_outline:
        put(img, sx, sy, yl[0])

    star_fill = {
        (15, 15): yl[5], (16, 15): yl[4],
        (14, 16): yl[5], (15, 16): yl[5], (16, 16): yl[4], (17, 16): yl[3],
        (12, 17): yl[5], (13, 17): yl[5], (14, 17): yl[5], (15, 17): yl[4], (16, 17): yl[4], (17, 17): yl[3], (18, 17): yl[3], (19, 17): yl[2],
        (14, 18): yl[4], (15, 18): yl[5], (16, 18): yl[3], (17, 18): yl[2],
        (14, 19): yl[3], (15, 19): yl[3], (16, 19): yl[2], (17, 19): yl[2],
        (13, 20): yl[3], (18, 20): yl[2],
        (15, 21): yl[3], (16, 21): yl[2],
    }
    for (sx, sy), col in star_fill.items():
        put(img, sx, sy, col)

    return img


def draw_oracle_conch():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = P["cream"]
    yl = P["yellow"]
    pk = P["pink"]
    nv = P["navy"]
    ink = P["ink"]

    # 1. Soft contact shadow on floor
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 28.2) / 2.2
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, ink[0] if dx * dx + dy * dy < 0.6 else ink[1])

    # 2. Three stubby brass feet (left-front, right-front, center-back/side)
    feet = [
        (7, 24, True),   # Left-front foot (lit)
        (15, 26, True),  # Center-front foot
        (23, 23, False), # Right-back foot (shaded)
    ]
    for fx, fy, is_lit in feet:
        for dy in range(0, 4):
            for dx in range(-2, 3):
                px, py = fx + dx, fy + dy
                if abs(dx) == 2 or dy == 3 or dy == 0:
                    put(img, px, py, yl[0])
                else:
                    if dx == -1:
                        put(img, px, py, yl[5] if is_lit else yl[3])
                    elif dx == 0:
                        put(img, px, py, yl[4] if is_lit else yl[2])
                    else:
                        put(img, px, py, yl[2] if is_lit else yl[1])

    # 3. Main ivory conch body (3/4 top-down view)
    # Conch has a broad vaulted shell body, a stepped spiral spire rising on top-right/center,
    # and a flared violet aperture/mouth turned toward the front-left/viewer.
    shell_mask = set()
    for y in range(6, 26):
        for x in range(3, 29):
            # Main ovoid shell mass
            dx = (x - 15.0) / 11.5
            dy = (y - 16.5) / 8.5
            # Taper toward right spire tip and left canal tip
            if dx * dx + dy * dy <= 1.0:
                shell_mask.add((x, y))
            # Left siphonal canal flare
            dx2 = (x - 7.5) / 4.5
            dy2 = (y - 19.5) / 5.5
            if dx2 * dx2 + dy2 * dy2 <= 1.0:
                shell_mask.add((x, y))

    # Draw main shell body
    for (x, y) in shell_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in shell_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, cr[0])
        else:
            # 3/4 top-down lighting: top plane is y < 15, front face is y >= 15
            if y < 12:
                c = cr[6] if x < 16 else cr[5]
            elif y < 16:
                c = cr[5] if x < 15 else (cr[4] if x < 21 else cr[3])
            elif y < 20:
                c = cr[4] if x < 14 else (cr[3] if x < 20 else cr[2])
            else:
                c = cr[2] if x < 16 else cr[1]

            # Subtle vertical growth ribs on the shell front/top
            if (x + y // 2) % 4 == 0 and 8 < x < 24 and 11 < y < 23:
                c = cr[max(1, cr.index(c) - 1)]
            put(img, x, y, c)

    # 4. Stepped spiral turret on the top plane of the conch (3 tiers rising upward)
    tiers = [
        (17.5, 12.0, 7.5, 4.5),  # Base whorl on top plane
        (18.5, 9.2, 5.2, 3.2),   # Middle stepped whorl
        (19.2, 6.8, 3.2, 2.0),   # Top apex whorl
    ]
    for idx, (cx, cy, rx, ry) in enumerate(tiers):
        tier_pts = set()
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    tier_pts.add((x, y))
        for (x, y) in tier_pts:
            is_edge = any((nx, ny) not in tier_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge:
                # Dark outline on bottom/right step edge, dark-mid on top edge
                put(img, x, y, cr[0] if y >= cy else cr[1])
            else:
                # Top flat of step vs vertical step riser
                if y < cy:
                    put(img, x, y, cr[6] if x < cx else cr[5])
                else:
                    put(img, x, y, cr[4] if x < cx else cr[3])
        # Small tubercules/nodules along each stepped spiral shoulder
        for nx in range(int(cx - rx + 2), int(cx + rx - 1), 2):
            ny = int(round(cy + ry - 1))
            if (nx, ny) in tier_pts:
                put(img, nx, ny - 1, cr[6])
                put(img, nx, ny, cr[2])

    # 5. Flared violet mouth (aperture) turned toward the viewer on the front-left/center face
    mouth_outer = set()
    mouth_inner = set()
    for y in range(13, 25):
        for x in range(5, 20):
            # Tilted flared lip ellipse
            u = (x - 12.0) * 0.92 + (y - 19.0) * 0.38
            v = -(x - 12.0) * 0.38 + (y - 19.0) * 0.92
            d_out = (u / 6.2) ** 2 + (v / 4.5) ** 2
            d_in = ((u - 0.4) / 4.2) ** 2 + ((v - 0.2) / 2.8) ** 2
            if d_out <= 1.0:
                mouth_outer.add((x, y))
            if d_in <= 1.0:
                mouth_inner.add((x, y))

    # Draw outer flared lip (ivory outer rim transitioning into glossy pink-violet lip)
    for (x, y) in mouth_outer:
        is_outer_edge = any((nx, ny) not in mouth_outer for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer_edge:
            put(img, x, y, cr[0] if y > 18 else pk[0])
        elif (x, y) not in mouth_inner:
            # Flared violet/magenta lip surface
            if x < 10 and y < 19:
                put(img, x, y, pk[4])
            elif x < 14 and y < 21:
                put(img, x, y, pk[3])
            else:
                put(img, x, y, pk[2])
            # Specular ridge on the flared lip
            if (x - 8) ** 2 + (y - 16) ** 2 <= 2:
                put(img, x, y, pk[5])

    # Draw deep violet throat inside the flared mouth
    for (x, y) in mouth_inner:
        is_inner_edge = any((nx, ny) not in mouth_inner for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_inner_edge:
            put(img, x, y, pk[1] if x < 13 else nv[2])
        else:
            # Deep throat gradient from violet-navy to deepest ink/navy cavity
            dist_center = ((x - 13.0) / 3.0) ** 2 + ((y - 19.2) / 2.0) ** 2
            if dist_center < 0.35:
                put(img, x, y, ink[0])
            elif dist_center < 0.7:
                put(img, x, y, nv[0])
            else:
                put(img, x, y, nv[1] if x > 12 else pk[0])

    return img


def draw_giant_ward_die():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    kr = P["kuro"]      # Obsidian ramp
    tl = P["teal"]      # Turquoise ramp
    ink = P["ink"]

    # 1. Contact shadow at bottom (y=14, 15)
    for x in range(2, 14):
        put(img, x, 14, ink[0])
    for x in range(3, 13):
        put(img, x, 15, ink[1])

    # 2. Chamfered Obsidian Die sitting squarely in 3/4 top-down view
    # Total height: y=1..14 (14px tall)
    # Top plane: y=1..6 (6px, ~43% of height)
    # Chamfered shoulder bevel: y=6
    # Front face: y=7..13 (7px)

    # Outline & body bounds per row (chamfered corners at top and bottom)
    row_spans = {
        1: (4, 11),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (2, 13),
        13: (3, 12),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            # Outer silhouette outline in darkest obsidian shade kr[0]
            if y == 1 or y == 13 or x == x0 or x == x1:
                put(img, x, y, kr[0])
            elif (y == 2 and x in (x0, x1)) or (y == 12 and x in (x0, x1)):
                put(img, x, y, kr[0])
            else:
                # Interior obsidian shading
                if y <= 5:
                    # Top face (lit from top-left)
                    if y == 2 and x <= 9:
                        put(img, x, y, kr[4])
                    elif x <= 6 and y <= 4:
                        put(img, x, y, kr[4])
                    elif x <= 10:
                        put(img, x, y, kr[3])
                    else:
                        put(img, x, y, kr[2])
                elif y == 6:
                    # Horizontal chamfer bevel between top plane and front face
                    if x == 3:
                        put(img, x, y, kr[5])
                    elif x <= 9:
                        put(img, x, y, kr[6])
                    elif x <= 11:
                        put(img, x, y, kr[4])
                    else:
                        put(img, x, y, kr[3])
                else:
                    # Front face (y=7..12), darker than top plane with left chamfer highlight
                    if x == 3:
                        put(img, x, y, kr[3] if y < 11 else kr[2])
                    elif x == 12:
                        put(img, x, y, kr[1])
                    elif y == 12:
                        put(img, x, y, kr[1])
                    else:
                        put(img, x, y, kr[2] if x <= 7 else kr[1])

    # 3. One large turquoise inset on the top face (centered at x=6..9, y=3..4)
    # Dark socket border around top inset
    for x in range(5, 11):
        for y in range(2, 6):
            if x in (5, 10) or y in (2, 5):
                if not (x in (5, 10) and y in (2, 5)):
                    put(img, x, y, tl[0])
    # Glowing turquoise gem fill on top plane (4x2 px)
    put(img, 6, 3, tl[5])
    put(img, 7, 3, tl[5])
    put(img, 8, 3, tl[4])
    put(img, 9, 3, tl[3])
    put(img, 6, 4, tl[4])
    put(img, 7, 4, tl[4])
    put(img, 8, 4, tl[3])
    put(img, 9, 4, tl[2])

    # 4. Two matching turquoise insets across the front face
    # Left-top front inset (x=4..6, y=8..9) and right-bottom front inset (x=9..11, y=9..10)
    front_insets = [
        (4, 8),   # First front inset (left)
        (9, 9),   # Second front inset (right)
    ]
    for ix, iy in front_insets:
        # Inset recessed border in dark teal tl[0]
        for bx in range(ix - 1, ix + 3):
            for by in range(iy - 1, iy + 3):
                if bx in (ix - 1, ix + 2) or by in (iy - 1, iy + 2):
                    if not (bx in (ix - 1, ix + 2) and by in (iy - 1, iy + 2)):
                        put(img, bx, by, tl[0])
        # 2x2 turquoise core with top-left highlight
        put(img, ix, iy, tl[5])
        put(img, ix + 1, iy, tl[4])
        put(img, ix, iy + 1, tl[3])
        put(img, ix + 1, iy + 1, tl[2])

    return img


def main():
    random.seed(42)
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-crescent-cradle": (draw_crescent_cradle(), (32, 32)),
        "fa-oracle-conch": (draw_oracle_conch(), (32, 32)),
        "fa-giant-ward-die": (draw_giant_ward_die(), (16, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()