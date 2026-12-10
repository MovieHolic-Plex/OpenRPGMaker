import sys
import os
import math
import random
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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    put_px(img, x, y, color)


def draw_reagent_sand_trough():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(4201)

    cop = PAL["orange"]
    cop_dk = PAL["floorwood"]
    sand = PAL["yellow"]
    gls = PAL["glass"]
    shd = PAL["asphalt"]

    # Contact shadow under squat feet and trough belly
    fill_ellipse(img, 24, 29, 20, 2.2, shd[1])
    fill_ellipse(img, 24, 28, 17, 1.8, shd[0])
    for fx in (9, 38):
        fill_ellipse(img, fx, 29, 4.5, 1.8, shd[0])

    # Back rim of copper trough (y=7..10)
    fill_rect(img, 6, 7, 41, 7, cop[0])
    fill_rect(img, 5, 8, 42, 8, cop[4])
    fill_rect(img, 6, 8, 22, 8, cop[5])
    fill_rect(img, 5, 9, 42, 9, cop[2])
    fill_rect(img, 5, 10, 42, 10, cop_dk[1])
    put_px(img, 5, 7, cop[0])
    put_px(img, 42, 7, cop[0])

    # Side walls (left & right rolled rims connecting back to front, y=8..18)
    for y in range(8, 19):
        # Left outer wall (lit from top-left)
        put_px(img, 3, y, cop[0])
        put_px(img, 4, y, cop[4] if y < 14 else cop[3])
        put_px(img, 5, y, cop[3] if y < 13 else cop[2])
        put_px(img, 6, y, cop[1])
        # Right outer wall (shaded right)
        put_px(img, 41, y, cop[1])
        put_px(img, 42, y, cop[3] if y < 12 else cop[2])
        put_px(img, 43, y, cop[2] if y < 12 else cop[1])
        put_px(img, 44, y, cop[0])

    # Top corner rounding
    put_px(img, 4, 7, cop[0])
    put_px(img, 43, 7, cop[0])

    # Golden sand bed (top plane visible: y=9..17, x=6..41 -> ~38% of trough height)
    for y in range(9, 18):
        for x in range(6, 42):
            # Mound waves around the three flasks at x=13, 24, 34
            d1 = math.hypot(x - 13, (y - 13) * 1.4)
            d2 = math.hypot(x - 24, (y - 12.5) * 1.4)
            d3 = math.hypot(x - 34, (y - 13.5) * 1.4)
            d_min = min(d1, d2, d3)

            # Base light gradient from top-left to bottom-right
            lum = 3.6 - (x - 6) * 0.035 - (y - 9) * 0.11
            # Sand collar mound around buried flasks
            if 2.2 < d_min < 5.8:
                if (x < 13 and d_min == d1) or (x < 24 and d_min == d2) or (x < 34 and d_min == d3) or y < 13:
                    lum += 0.75
                else:
                    lum -= 0.45
            elif d_min <= 2.2:
                lum -= 0.7

            # Edge shadow against inner copper walls
            if y == 9 or x == 6:
                lum -= 0.85
            if x >= 40:
                lum -= 0.65

            # Granular sand sparkle/texture
            n = rng.uniform(-0.38, 0.38)
            idx = int(round(max(1, min(5, lum + n))))
            put_px(img, x, y, sand[idx])

    # Add crisp sand highlights on crests & shadow dimples
    for sx, sy in [(9, 12), (10, 11), (18, 11), (20, 12), (21, 11), (29, 12), (31, 11), (16, 15), (27, 15)]:
        put_px(img, sx, sy, sand[5])
    for sx, sy in [(15, 14), (26, 14), (37, 15), (39, 16), (8, 16), (19, 16)]:
        put_px(img, sx, sy, sand[2])

    # Helper to draw a blue glass flask emerging from the sand at an angle
    def draw_flask(bx, by, dx_per_y, height, bulb_r):
        # Submerged bulb shoulder peeking through golden sand
        for yy in range(by - 2, by + 3):
            for xx in range(bx - bulb_r - 1, bx + bulb_r + 2):
                dist = math.hypot(xx - bx, (yy - (by + 0.5)) * 1.35)
                if dist <= bulb_r + 0.4:
                    if yy <= by + 1:
                        if dist >= bulb_r - 0.55:
                            put_px(img, xx, yy, gls[0] if xx >= bx else gls[1])
                        else:
                            if xx < bx - 1:
                                put_px(img, xx, yy, gls[5])
                            elif xx <= bx:
                                put_px(img, xx, yy, gls[4])
                            elif xx == bx + 1:
                                put_px(img, xx, yy, gls[3])
                            else:
                                put_px(img, xx, yy, gls[2])
        # Sand grains lapping over front base of flask shoulder
        for xx in range(bx - bulb_r, bx + bulb_r + 1):
            put_px(img, xx, by + 2, sand[2] if xx >= bx else sand[4])
            if abs(xx - bx) >= bulb_r - 1:
                put_px(img, xx, by + 1, sand[3])

        # Angled cylindrical neck
        top_cx = bx
        top_y = by - height
        for step in range(height + 1):
            yy = by - step
            cx = int(round(bx + dx_per_y * step))
            top_cx = cx
            top_y = yy
            put_px(img, cx - 3, yy, gls[0])
            put_px(img, cx - 2, yy, gls[5] if step > 1 else gls[4])
            put_px(img, cx - 1, yy, gls[6] if (2 <= step <= height - 2) else gls[4])
            put_px(img, cx,     yy, gls[3])
            put_px(img, cx + 1, yy, gls[2])
            put_px(img, cx + 2, yy, gls[0])

        # Flared glass lip / rolled flask rim at top
        ly = top_y
        put_px(img, top_cx - 4, ly, gls[0])
        put_px(img, top_cx - 3, ly, gls[5])
        put_px(img, top_cx - 2, ly, gls[6])
        put_px(img, top_cx - 1, ly, gls[5])
        put_px(img, top_cx,     ly, gls[4])
        put_px(img, top_cx + 1, ly, gls[3])
        put_px(img, top_cx + 2, ly, gls[1])
        put_px(img, top_cx + 3, ly, gls[0])

        # Top opening ellipse of flask mouth
        oy = ly - 1
        put_px(img, top_cx - 3, oy, gls[0])
        put_px(img, top_cx - 2, oy, gls[4])
        put_px(img, top_cx - 1, oy, gls[1])
        put_px(img, top_cx,     oy, gls[1])
        put_px(img, top_cx + 1, oy, gls[3])
        put_px(img, top_cx + 2, oy, gls[0])
        for xx in range(top_cx - 2, top_cx + 2):
            put_px(img, xx, oy - 1, gls[0])

    # Three blue flask necks at distinct angles above the rolled front rim (front rim is at y=16..19)
    # Left flask: leans left (-0.38 dx/dy)
    draw_flask(bx=14, by=13, dx_per_y=-0.38, height=9, bulb_r=4)
    # Middle flask: tallest, leans slightly right (+0.16 dx/dy)
    draw_flask(bx=24, by=12, dx_per_y=0.16, height=9, bulb_r=4)
    # Right flask: leans steeper right (+0.45 dx/dy)
    draw_flask(bx=33, by=13, dx_per_y=0.45, height=8, bulb_r=4)

    # Rolled front copper rim (y=16..19) overlapping the front of the sand bed
    fill_rect(img, 4, 16, 43, 16, cop[1])
    for x in range(4, 44):
        # Specular highlight along top-left & center of rolled cylinder rim
        if 5 <= x <= 28:
            put_px(img, x, 17, cop[5] if x < 20 else cop[4])
        elif x < 40:
            put_px(img, x, 17, cop[4])
        else:
            put_px(img, x, 17, cop[3])

        put_px(img, x, 18, cop[3] if x < 34 else cop[2])
        put_px(img, x, 19, cop[0])  # crisp undercut crease beneath rolled lip

    # Rim end-caps (rolled bullnose corners)
    for y in (16, 17, 18):
        put_px(img, 2, y, cop[0])
        put_px(img, 3, y, cop[4] if y == 17 else cop[2])
        put_px(img, 44, y, cop[2] if y == 17 else cop[1])
        put_px(img, 45, y, cop[0])
    put_px(img, 3, 15, cop[0])
    put_px(img, 44, 15, cop[0])
    put_px(img, 3, 19, cop[0])
    put_px(img, 44, 19, cop[0])

    # Front copper trough body / belly (y=20..26) showing depth, hammered panels & rivets
    for y in range(20, 27):
        x_left = 4 if y < 25 else (5 if y == 25 else 6)
        x_right = 43 if y < 25 else (42 if y == 25 else 41)
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 26:
                put_px(img, x, y, cop[0])
            else:
                # Cylindrical belly shading + left-to-right lighting
                if y == 20:
                    c = cop[2] if x < 30 else cop[1]
                elif y in (21, 22):
                    if x < 18:
                        c = cop[4]
                    elif x < 34:
                        c = cop[3]
                    else:
                        c = cop[2]
                elif y in (23, 24):
                    if x < 16:
                        c = cop[3]
                    elif x < 34:
                        c = cop[2]
                    else:
                        c = cop[1]
                else:  # y == 25
                    c = cop[1] if x < 32 else cop_dk[1]
                put_px(img, x, y, c)

    # Hammered copper strap bands & rivets on the front face
    for sx in (15, 32):
        for y in range(20, 26):
            put_px(img, sx - 1, y, cop[4] if y in (21, 22) else cop[3])
            put_px(img, sx,     y, cop[3] if y in (21, 22) else cop[2])
            put_px(img, sx + 1, y, cop[1])
        put_px(img, sx, 26, cop[0])

    # Copper rivets along front face
    for rx in (8, 21, 26, 39):
        put_px(img, rx, 22, cop[5] if rx < 28 else cop[4])
        put_px(img, rx + 1, 23, cop[1])

    # Subtle verdigris patina touch near bottom seam (using green/teal dark-mid shades sparingly or warm copper highlight)
    put_px(img, 10, 21, cop[5])
    put_px(img, 11, 21, cop[5])

    # Two sturdy squat copper feet at left (x=6..12) and right (x=35..41), y=25..29
    def draw_foot(x0, is_left):
        # Top bracket overlapping bottom of trough
        fill_rect(img, x0, 25, x0 + 6, 29, cop[0])
        for y in range(25, 29):
            for x in range(x0 + 1, x0 + 6):
                if y == 25:
                    c = cop[3] if is_left else cop[2]
                elif y in (26, 27):
                    if x <= x0 + 2:
                        c = cop[4] if is_left else cop[3]
                    elif x <= x0 + 4:
                        c = cop[3] if is_left else cop[2]
                    else:
                        c = cop[1]
                else:
                    c = cop[2] if x <= x0 + 3 else cop[1]
                put_px(img, x, y, c)
        # Flared claw/pad base at y=28..29
        put_px(img, x0 - 1, 28, cop[0])
        put_px(img, x0,     28, cop[4] if is_left else cop[3])
        put_px(img, x0 + 6, 28, cop[1])
        put_px(img, x0 + 7, 28, cop[0])
        fill_rect(img, x0 - 1, 29, x0 + 7, 29, cop[0])

    draw_foot(6, True)
    draw_foot(35, False)

    return img


def draw_sage_tuft():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    sag = PAL["midori"]   # 8 shades of dusty silver-green (#12222c -> #d0dcb8)
    stm = PAL["wood"]
    shd = PAL["asphalt"]

    # Low ground contact shadow beneath rosette leaves
    fill_ellipse(img, 16, 12, 13, 2.5, shd[1])
    fill_ellipse(img, 16, 11, 10, 2.0, shd[0])
    fill_ellipse(img, 16, 13, 6, 1.8, shd[0])

    # Helper to draw a broad, plump, textured silver-green sage leaf
    def draw_leaf(x0, y0, x1, y1, width, lit_bias=0.0, curl_down=0.0):
        steps = 40
        pts = []
        for i in range(steps + 1):
            t = i / steps
            # Curved centerline
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t + math.sin(t * math.pi) * curl_down
            # Broad spatulate sage leaf width profile (narrow petiole, wide rounded belly, blunt tip)
            if t < 0.18:
                w = width * (0.28 + 0.72 * (t / 0.18))
            else:
                w = width * math.sin(((t - 0.18) / 0.82) * math.pi * 0.82 + 0.18 * math.pi)
                w = max(0.7, w)
            pts.append((t, cx, cy, w))

        # Bounding box scan against centerline distance
        min_x = max(0, int(min(p[1] - p[3] - 2 for p in pts)))
        max_x = min(img.width - 1, int(max(p[1] + p[3] + 2 for p in pts)))
        min_y = max(0, int(min(p[2] - p[3] * 0.75 - 2 for p in pts)))
        max_y = min(img.height - 1, int(max(p[2] + p[3] * 0.85 + 2 for p in pts)))

        # Normal vector to leaf axis
        dx = x1 - x0
        dy = y1 - y0
        length = max(0.001, math.hypot(dx, dy))
        nx = -dy / length
        ny = dx / length

        leaf_mask = {}
        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                best_ratio = 999.0
                best_t = 0.0
                best_side = 0.0
                for (t, cx, cy, w) in pts:
                    # Squash y slightly for 3/4 top-down perspective
                    ddx = px - cx
                    ddy = (py - cy) * 1.22
                    dist = math.hypot(ddx, ddy)
                    ratio = dist / max(0.5, w)
                    if ratio < best_ratio:
                        best_ratio = ratio
                        best_t = t
                        best_side = ddx * nx + (py - cy) * ny
                if best_ratio <= 1.0:
                    leaf_mask[(px, py)] = (best_ratio, best_t, best_side)

        # Render outline and interior shading
        for (px, py), (ratio, t, side) in leaf_mask.items():
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (px + ox, py + oy) not in leaf_mask:
                    is_edge = True
                    break

            if is_edge:
                # Top-left rim gets dark-mid outline, bottom/right gets darkest ramp outline for thickness
                if py > y0 + 2 and (px + ox > px or py + oy > py):
                    put_px(img, px, py, sag[0])
                else:
                    put_px(img, px, py, sag[0] if (px > 16 or py > 9) else sag[1])
            else:
                # 3/4 volume: top-left lit, softly cupped blade, pebbled sage texture
                val = 4.6 + lit_bias
                val -= (px - 12) * 0.06
                val -= (py - 5) * 0.14
                if ratio > 0.65:
                    # Rolled leaf margin thickness highlight on top, shadow on bottom
                    if py <= y0 + (y1 - y0) * t:
                        val += 0.6
                    else:
                        val -= 0.9
                # Subtle pebbled sage leaf dimpling
                if (px + py * 2) % 3 == 0 and 0.25 < t < 0.85:
                    val += 0.45
                idx = int(round(max(1, min(6, val))))
                put_px(img, px, py, sag[idx])

    # Central woody root crown at (16, 7)
    fill_rect(img, 14, 6, 17, 9, stm[1])
    put_px(img, 15, 7, stm[3])
    put_px(img, 16, 7, stm[2])

    # Back-left leaf (spreading low to upper-left)
    draw_leaf(15, 7, 4, 3, width=3.1, lit_bias=0.5, curl_down=-0.6)
    # Back-right leaf (spreading low to upper-right)
    draw_leaf(17, 7, 27, 3, width=3.1, lit_bias=-0.2, curl_down=-0.6)

    # Mid-left broad leaf (spreading wide left-forward)
    draw_leaf(15, 7, 2, 9, width=3.5, lit_bias=0.35, curl_down=-0.8)
    # Vein on mid-left leaf
    for vx, vy in [(13, 7), (11, 7), (9, 8), (7, 8), (5, 9)]:
        put_px(img, vx, vy, sag[6])

    # Mid-right broad leaf (spreading wide right-forward)
    draw_leaf(17, 7, 29, 9, width=3.5, lit_bias=-0.35, curl_down=-0.8)
    # Vein on mid-right leaf
    for vx, vy in [(19, 7), (21, 7), (23, 8), (25, 8), (27, 9)]:
        put_px(img, vx, vy, sag[5])

    # Root hub shadow tuck before front hero leaf emerges
    put_px(img, 15, 6, sag[1])
    put_px(img, 16, 6, sag[2])
    put_px(img, 17, 6, sag[1])
    put_px(img, 15, 5, stm[2])
    put_px(img, 16, 5, stm[4])

    # Hero 5th leaf: large broad leaf pointing directly toward the viewer (x=16, y=6 -> y=14)
    # Hand-sculpted for maximum 1x pixel clarity, front thickness & unmistakable pale raised central rib
    front_rows = [
        # (y, x_start, x_end)
        (6,  14, 18),
        (7,  12, 20),
        (8,  11, 21),
        (9,  10, 22),
        (10, 10, 22),
        (11, 10, 22),
        (12, 11, 21),
        (13, 12, 20),
        (14, 14, 18),
        (15, 15, 17),
    ]
    for y, xs, xe in front_rows:
        for x in range(xs, xe + 1):
            if x == xs or x == xe or y == 15 or (y == 14 and (x == xs or x == xe)):
                put_px(img, x, y, sag[0])
            elif y == 6:
                put_px(img, x, y, sag[2] if x > 16 else sag[3])
            else:
                # Left half receives top-left sun; right half curves into silver-green shade
                if x < 16:
                    c = sag[5] if y <= 11 else sag[4]
                    if x == xs + 1 and y <= 11:
                        c = sag[6]  # velvety silver edge catchlight
                    elif (x + y) % 3 == 0 and y < 12:
                        c = sag[6]
                elif x > 16:
                    c = sag[4] if (x <= 18 and y <= 10) else sag[3]
                    if x >= xe - 1 or y >= 13:
                        c = sag[2]
                else:
                    c = sag[5]
                put_px(img, x, y, c)

    # Thickened 3/4 front-facing underside lip on the viewer-pointing leaf (y=13..14)
    for x in range(13, 20):
        if x != 16:
            put_px(img, x, 13, sag[2] if x < 16 else sag[1])
    for x in range(14, 19):
        put_px(img, x, 14, sag[0])

    # Unmistakable pale raised rib running down the center of the large viewer-pointing leaf
    for y in range(6, 14):
        put_px(img, 16, y, sag[7])  # brightest pale silver-sage (#d0dcb8)
        # Immediate shadow groove right next to the raised rib to make it pop in 3D relief
        if 7 <= y <= 12:
            put_px(img, 17, y, sag[3] if y < 11 else sag[2])
            put_px(img, 15, y, sag[6] if y < 10 else sag[5])
    # Lateral secondary veinlets branching off the pale raised rib
    put_px(img, 14, 9, sag[6])
    put_px(img, 13, 10, sag[6])
    put_px(img, 18, 9, sag[5])
    put_px(img, 19, 10, sag[4])
    put_px(img, 14, 11, sag[6])
    put_px(img, 18, 11, sag[4])

    return img


def draw_beet_dye_bundle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fol = PAL["foliage"]
    grn = PAL["green"]
    pnk = PAL["pink"]     # purple-magenta veins & highlights
    beet = PAL["maple"]   # deep wine-red bulbs (#2c1024 -> #d07850)
    red = PAL["red"]
    aka = PAL["aka"]
    cord = PAL["straw"]   # natural twine cord
    shd = PAL["asphalt"]

    # Ground contact shadow under leaves, cord and three beet bulbs
    fill_ellipse(img, 16, 26, 13, 3.2, shd[1])
    fill_ellipse(img, 16, 25, 11, 2.5, shd[0])
    for tx in (8, 16, 24):
        fill_ellipse(img, tx, 29, 3.2, 1.5, shd[1])

    # Helper to draw broad dark beet greens behind the cord with vivid purple-magenta veins
    def draw_beet_leaf(cx, cy, rx, ry, angle_deg, vein_dx):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        mask = set()
        for y in range(max(0, int(cy - ry - 3)), min(31, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 3)), min(31, int(cx + rx + 3))):
                dx = x - cx
                dy = y - cy
                lx = dx * ca + dy * sa
                ly = -dx * sa + dy * ca
                # Ruffled beet-leaf margin wave
                wave = 1.0 + 0.10 * math.sin(ly * 1.3 + lx * 0.9)
                if (lx / rx) ** 2 + (ly / ry) ** 2 <= wave:
                    mask.add((x, y))

        for (x, y) in mask:
            is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                put_px(img, x, y, fol[0])
            else:
                # Deep lush green leaf blade shaded from top-left
                lum = 3.6 - (x - (cx - rx * 0.4)) * 0.14 - (y - (cy - ry * 0.5)) * 0.16
                idx = int(round(max(1, min(5, lum))))
                put_px(img, x, y, fol[idx])

        # Draw branching purple-pink veins up the leaf
        steps = int(ry * 2)
        for s in range(steps):
            t = s / max(1, steps - 1)
            vy = int(round(cy + ry * 0.7 - t * ry * 1.45))
            vx = int(round(cx + vein_dx * (1.0 - t) * 0.5 - vein_dx * (t - 0.4) * 1.2))
            if (vx, vy) in mask:
                put_px(img, vx, vy, pnk[3] if t < 0.65 else pnk[2])
                if s % 3 == 1 and t < 0.8:
                    if (vx - 1, vy - 1) in mask:
                        put_px(img, vx - 1, vy - 1, pnk[2])
                    if (vx + 1, vy - 1) in mask:
                        put_px(img, vx + 1, vy - 1, pnk[2])

    # Broad purple-veined leaves fanning out at the back (y=1..14)
    draw_beet_leaf(8,  7, 5.2, 5.5, -28, -2.2)
    draw_beet_leaf(24, 7, 5.2, 5.5,  28,  2.2)
    draw_beet_leaf(13, 5, 4.8, 5.0, -10, -1.0)
    draw_beet_leaf(19, 5, 4.8, 5.0,  12,  1.0)
    draw_beet_leaf(16, 6, 5.4, 5.6,   0,  0.0)

    # Crisp central purple midribs & leaf highlights on the prominent top leaves
    for y in range(3, 12):
        put_px(img, 16, y, pnk[4] if y < 8 else pnk[3])
        if y in (4, 6, 8):
            put_px(img, 15, y - 1, pnk[3])
            put_px(img, 17, y - 1, pnk[2])
    for i, (vx, vy) in enumerate([(6, 5), (7, 6), (8, 7), (9, 8), (10, 9), (11, 10)]):
        put_px(img, vx, vy, pnk[4] if i < 3 else pnk[3])
    for i, (vx, vy) in enumerate([(25, 5), (24, 6), (23, 7), (22, 8), (21, 9), (20, 10)]):
        put_px(img, vx, vy, pnk[3] if i < 3 else pnk[2])

    # Crisp sunlit green leaf highlights on upper-left blades
    for hx, hy in [(5, 4), (6, 4), (12, 2), (13, 2), (14, 3), (15, 2), (22, 4)]:
        put_px(img, hx, hy, fol[5])

    # Ruby-purple beet petioles (stems) converging from the 3 bulbs into the gathered cord waist (y=10..15)
    for y in range(10, 16):
        # Left bundle stems
        put_px(img, 10 + (y - 10) // 3, y, pnk[0])
        put_px(img, 11 + (y - 10) // 3, y, pnk[3])
        put_px(img, 12 + (y - 10) // 4, y, fol[2])
        # Center bundle stems
        put_px(img, 15, y, pnk[3])
        put_px(img, 16, y, pnk[4])
        put_px(img, 17, y, pnk[2])
        # Right bundle stems
        put_px(img, 19 - (y - 10) // 4, y, fol[1])
        put_px(img, 20 - (y - 10) // 3, y, pnk[2])
        put_px(img, 21 - (y - 10) // 3, y, pnk[0])

    # Twine cord gathering the stems snugly behind the three bulbs (y=11..14, x=10..21)
    fill_rect(img, 10, 11, 21, 14, cord[0])
    for x in range(11, 21):
        # Diagonal rope twist texture
        twist = (x % 3 == 0)
        put_px(img, x, 11, cord[4] if (x < 17 and not twist) else cord[3])
        put_px(img, x, 12, cord[5] if (x < 15 and twist) else (cord[3] if x < 18 else cord[2]))
        put_px(img, x, 13, cord[2] if x < 17 else cord[1])
    # Center knot & short twine tails on the cord
    fill_rect(img, 15, 11, 17, 14, cord[1])
    put_px(img, 15, 11, cord[5])
    put_px(img, 16, 11, cord[4])
    put_px(img, 15, 12, cord[4])
    put_px(img, 16, 12, cord[3])
    put_px(img, 14, 14, cord[3])
    put_px(img, 18, 14, cord[2])

    # Helper to draw one plump wine-red beet bulb lying in 3/4 perspective with tapered root tip forward
    def draw_beet_bulb(cx, top_y, rx, bulb_len, tip_x_shift=0):
        # Bulb extends from top_y (back crown) down to top_y + bulb_len (front tapered root tip)
        pts = {}
        for dy in range(0, bulb_len + 4):
            y = top_y + dy
            t = dy / float(bulb_len)
            if t <= 0.52:
                # Plump rounded upper shoulder & belly (top plane + upper body)
                u = t / 0.52
                w = rx * math.sin(u * math.pi * 0.58 + 0.16 * math.pi)
                cur_cx = cx
            elif t <= 1.0:
                # Smoothly tapering conical front root toward viewer
                u = (t - 0.52) / 0.48
                w = rx * 0.96 * ((1.0 - u) ** 1.35) + 0.65
                cur_cx = cx + tip_x_shift * u
            else:
                # Fine tapered tail rootlet tip pointing forward
                u = t - 1.0
                w = 0.75 - u * 0.8
                cur_cx = cx + tip_x_shift * (1.0 + u * 0.5)

            if w < 0.45:
                continue
            x0 = int(math.ceil(cur_cx - w))
            x1 = int(math.floor(cur_cx + w))
            for x in range(x0, x1 + 1):
                pts[(x, y)] = (t, x - cur_cx, w)

        for (x, y), (t, dx_c, w) in pts.items():
            is_edge = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                # Self-colored dark wine outline (#2c1024)
                put_px(img, x, y, beet[0])
            else:
                nx = dx_c / max(1.0, w)
                # 3/4 top plane (upper ~38% of bulb) faces upward toward top-left light
                # Front/lower face curves down into rich wine shadow, with concentric beet growth ridges
                lum = 3.2 - nx * 1.45 - (t - 0.25) * 2.1
                # Glossy specular highlight on upper-left shoulder of smooth beet skin
                spec_dist = math.hypot(nx + 0.38, (t - 0.26) * 2.2)
                if spec_dist < 0.42:
                    put_px(img, x, y, pnk[4] if spec_dist < 0.23 else pnk[3])
                    continue

                # Subtle horizontal root ring ridges characteristic of beets
                if int(y) % 3 == 0 and 0.30 < t < 0.78 and abs(nx) < 0.65:
                    lum -= 0.45

                if lum >= 3.6:
                    c = red[3]
                elif lum >= 2.7:
                    c = beet[3]
                elif lum >= 1.8:
                    c = beet[2]
                else:
                    c = beet[1]
                put_px(img, x, y, c)

        # Stem crown scar dimple at back-top of bulb where petiole attaches
        put_px(img, cx - 1, top_y + 1, aka[3])
        put_px(img, cx,     top_y + 1, pnk[2])
        put_px(img, cx + 1, top_y + 1, beet[1])

        # Crisp tapered tip pixel at the very front
        tip_y = max(y for (_, y) in pts.keys())
        tip_xs = [x for (x, y) in pts.keys() if y == tip_y]
        for tx in tip_xs:
            put_px(img, tx, tip_y, beet[0])
        if tip_y - 1 >= 0:
            put_px(img, int(round(cx + tip_x_shift)), tip_y - 1, beet[2])

    # Draw outer two bulbs first (left at cx=8, right at cx=24), then center hero bulb slightly overlapping (cx=16)
    draw_beet_bulb(cx=8,  top_y=14, rx=4.7, bulb_len=13, tip_x_shift=-0.8)
    draw_beet_bulb(cx=24, top_y=14, rx=4.7, bulb_len=13, tip_x_shift=0.8)
    draw_beet_bulb(cx=16, top_y=14, rx=5.1, bulb_len=14, tip_x_shift=0.0)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-reagent-sand-trough", (48, 32), draw_reagent_sand_trough()),
        ("fa-sage-tuft", (32, 16), draw_sage_tuft()),
        ("fa-beet-dye-bundle", (32, 32), draw_beet_dye_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()