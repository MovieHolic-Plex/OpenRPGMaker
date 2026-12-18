import sys
import os
import math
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}

def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)

def validate_sprite(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")

def draw_pinwheel_quilt():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w_ramp = P["wood"]
    r_ramp = P["red"]
    c_ramp = P["cream"]
    sh_ramp = P["asphalt"]

    # Soft opaque contact shadow under frame and quilt
    rect(img, 3, 29, 28, 30, sh_ramp[1])
    rect(img, 2, 29, 8, 30, sh_ramp[0])
    rect(img, 23, 29, 29, 30, sh_ramp[0])
    px(img, 1, 29, sh_ramp[1])
    px(img, 30, 29, sh_ramp[1])
    rect(img, 6, 27, 25, 28, sh_ramp[2])

    # Back wooden posts peeking at top corners (3/4 depth)
    for bx, is_left in [(3, True), (25, False)]:
        rect(img, bx, 1, bx + 3, 5, w_ramp[0])
        rect(img, bx + 1, 2, bx + 2, 4, w_ramp[5] if is_left else w_ramp[4])
        px(img, bx + 1, 2, w_ramp[6] if is_left else w_ramp[5])

    # Top horizontal wooden rail
    rect(img, 5, 2, 26, 5, w_ramp[0])
    rect(img, 6, 3, 25, 3, w_ramp[6])
    rect(img, 6, 4, 25, 4, w_ramp[4])

    # Lower stretcher bar visible underneath quilt hem
    rect(img, 5, 25, 26, 27, w_ramp[0])
    rect(img, 6, 26, 16, 26, w_ramp[3])
    rect(img, 17, 26, 25, 26, w_ramp[2])

    # Side wooden frame rails and front feet
    # Left front post + foot
    rect(img, 2, 4, 5, 28, w_ramp[0])
    rect(img, 3, 5, 3, 27, w_ramp[5])
    rect(img, 4, 5, 4, 27, w_ramp[4])
    px(img, 3, 5, w_ramp[6])
    rect(img, 1, 27, 6, 29, w_ramp[0])
    rect(img, 2, 28, 5, 28, w_ramp[5])
    px(img, 2, 28, w_ramp[6])

    # Right front post + foot (shaded slightly darker)
    rect(img, 26, 4, 29, 28, w_ramp[0])
    rect(img, 27, 5, 27, 27, w_ramp[4])
    rect(img, 28, 5, 28, 27, w_ramp[2])
    px(img, 27, 5, w_ramp[5])
    rect(img, 25, 27, 30, 29, w_ramp[0])
    rect(img, 26, 28, 29, 28, w_ramp[3])

    # Lashings/ties holding quilt to frame rails
    for ty in (7, 12, 17):
        px(img, 5, ty, c_ramp[4])
        px(img, 4, ty, c_ramp[2])
        px(img, 26, ty, c_ramp[3])
        px(img, 27, ty, c_ramp[1])

    # Stretched square quilt in 3/4 view:
    # Sloped top plane: y=4..17 (14px, ~39% of object height) with pinwheel triangles
    # Front hanging apron/hem: y=18..25 with scalloped front hem
    cx, cy = 15.5, 10.5
    for y in range(4, 19):
        for x in range(5, 27):
            # Border seam of quilt top
            if x == 5 or x == 26 or y == 4:
                if (x + y) % 2 == 0:
                    px(img, x, y, r_ramp[0])
                else:
                    px(img, x, y, c_ramp[0])
                continue

            dx = x - cx
            dy = (y - cy) * 1.45  # foreshortened 3/4 square ratio

            # 8-sector true pinwheel or 4 broad red & cream triangles meeting at center:
            # Prompt: "four broad red and cream triangles meeting above its scalloped front hem"
            # Two broad red triangles (top and bottom or left and right) and two broad cream triangles,
            # with subtle pinwheel rotational seam offset so it reads clearly as a pinwheel quilt!
            # Using diagonal cross + rotational pinwheel twist near center:
            # Top triangle (Red), Right triangle (Cream), Bottom triangle (Red), Left triangle (Cream)
            # Let's angle the four meeting lines slightly like a pinwheel (rotated ~18 deg) so 4 broad triangles meet cleanly!
            ang = math.atan2(dy, dx)  # -pi to pi
            rot_ang = ang - 0.28
            while rot_ang <= -math.pi:
                rot_ang += 2 * math.pi
            while rot_ang > math.pi:
                rot_ang -= 2 * math.pi

            # 4 broad triangles (90 degrees each)
            sector = int((rot_ang + math.pi) / (math.pi / 2)) % 4
            is_red = (sector in (0, 2))

            # Lighting gradient: top-left brighter, bottom-right darker
            light = (-dx * 0.45 - (y - 10.5) * 0.65)
            # Quilted stitch diamond texture
            stitch = ((x - y) % 4 == 0 and (x + y) % 4 == 0)

            # Seam lines where triangles meet
            d1 = abs(dx * math.sin(0.28) - dy * math.cos(0.28))
            d2 = abs(dx * math.cos(0.28) + dy * math.sin(0.28))
            is_seam = (d1 < 0.55 or d2 < 0.55)

            if is_red:
                if is_seam:
                    col = r_ramp[1]
                elif light > 3.2:
                    col = r_ramp[4]
                elif light > -1.5:
                    col = r_ramp[3]
                else:
                    col = r_ramp[2]
                if stitch and not is_seam:
                    col = r_ramp[2] if light > 0 else r_ramp[1]
            else:
                if is_seam:
                    col = c_ramp[2]
                elif light > 3.0:
                    col = c_ramp[6]
                elif light > -1.5:
                    col = c_ramp[5]
                else:
                    col = c_ramp[4]
                if stitch and not is_seam:
                    col = c_ramp[4] if light > 0 else c_ramp[3]

            px(img, x, y, col)

    # Crisp center meeting pinwheel knot (2x2 pinwheel accent)
    px(img, 15, 10, r_ramp[4])
    px(img, 16, 10, c_ramp[6])
    px(img, 16, 11, r_ramp[2])
    px(img, 15, 11, c_ramp[4])

    # Inner red border binding along top & sides of quilt top plane
    for x in range(6, 26):
        px(img, x, 5, r_ramp[3] if x < 18 else r_ramp[2])
    for y in range(5, 18):
        px(img, 6, y, r_ramp[3])
        px(img, 25, y, r_ramp[1])

    # Front fold ridge at y=18..19 (bright highlight crease before vertical front drape)
    for x in range(6, 26):
        is_red_trim = ((x - 6) // 5) % 2 == 0
        if is_red_trim:
            px(img, x, 18, r_ramp[4] if x < 18 else r_ramp[3])
            px(img, x, 19, r_ramp[3] if x < 18 else r_ramp[2])
        else:
            px(img, x, 18, c_ramp[6] if x < 18 else c_ramp[5])
            px(img, x, 19, c_ramp[5] if x < 18 else c_ramp[4])
    px(img, 5, 18, r_ramp[0])
    px(img, 26, 18, r_ramp[0])
    px(img, 5, 19, r_ramp[0])
    px(img, 26, 19, r_ramp[0])

    # Front vertical hanging skirt with scalloped hem (4 distinct scallops across x=6..25)
    # Each scallop is 5px wide: x_rel in 0..4 -> depth profile [1, 2, 3, 2, 1]
    scallop_depths = [1, 3, 4, 3, 1]
    for idx in range(4):
        sx = 6 + idx * 5
        is_red_panel = (idx % 2 == 1)
        for dx_s in range(5):
            x = sx + dx_s
            max_y = 20 + scallop_depths[dx_s]
            for y in range(20, max_y + 1):
                if y == max_y:
                    # Outline at bottom of scallop using material's darkest shade
                    col = r_ramp[0] if is_red_panel else c_ramp[0]
                elif y == max_y - 1:
                    # Red decorative binding trim along scalloped hem
                    col = r_ramp[3] if x < 16 else r_ramp[2]
                else:
                    # Shaded hanging vertical fold
                    fold_shade = -1 if dx_s == 4 else (1 if dx_s == 1 else 0)
                    right_dim = -1 if x >= 18 else 0
                    if is_red_panel:
                        si = max(1, min(4, 2 + fold_shade + right_dim))
                        col = r_ramp[si]
                    else:
                        si = max(2, min(5, 4 + fold_shade + right_dim))
                        col = c_ramp[si]
                px(img, x, y, col)

    # Outer vertical hem edges at x=5 and x=26
    for y in range(20, 23):
        px(img, 5, y, c_ramp[0])
        px(img, 26, y, r_ramp[0])

    return img

def draw_pear_candle_crate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w_ramp = P["wood"]
    c_ramp = P["cedar"]
    y_ramp = P["yellow"]
    o_ramp = P["orange"]
    s_ramp = P["straw"]
    k_ramp = P["ink"]
    sh_ramp = P["asphalt"]

    # Ground contact shadow
    rect(img, 3, 29, 29, 30, sh_ramp[1])
    rect(img, 4, 28, 28, 29, sh_ramp[0])
    px(img, 2, 29, sh_ramp[1])
    px(img, 30, 29, sh_ramp[1])

    # Back rim of low wooden crate (3/4 top-down opening: y=10..18)
    # Crate spans x=2..29
    # Back top plank: y=10..12
    rect(img, 3, 10, 28, 12, w_ramp[0])
    rect(img, 4, 11, 27, 11, c_ramp[5])
    # Inside back wall of crate: y=12..17
    rect(img, 4, 12, 27, 17, w_ramp[2])
    rect(img, 4, 12, 27, 13, w_ramp[1])

    # Left & right sloped side rims of crate top plane (x=2..4 and x=27..29, y=11..18)
    rect(img, 2, 11, 4, 18, w_ramp[0])
    rect(img, 3, 12, 3, 17, c_ramp[5])
    rect(img, 27, 11, 29, 18, w_ramp[0])
    rect(img, 28, 12, 28, 17, c_ramp[3])

    # Packing straw nestling inside compartments around base of candles
    for sx, sy, sc in [
        (5, 16, 4), (6, 17, 3), (10, 16, 2), (13, 17, 4), (17, 16, 3),
        (20, 17, 4), (25, 16, 3), (26, 17, 2), (8, 17, 5), (15, 17, 5), (23, 17, 4)
    ]:
        px(img, sx, sy, s_ramp[sc])

    # Wooden internal dividers (at x=11 and x=20) running front-to-back
    for dx_div in (11, 20):
        rect(img, dx_div, 11, dx_div + 1, 18, w_ramp[0])
        for yy in range(12, 18):
            px(img, dx_div, yy, c_ramp[4] if dx_div == 11 else c_ramp[3])

    # Helper to draw a fat, sculptural pear-shaped yellow wax candle
    def draw_pear_candle(cx, base_y, top_y):
        # Pear silhouette: narrow pointed top shoulder, swelling round belly below
        height = base_y - top_y
        for y in range(top_y, base_y + 1):
            t = (y - top_y) / max(1, height)
            # Pear width curve: narrow tip (r=1.0), concave/pointed shoulder (t=0.25 -> r=2.1), wide belly (t=0.72 -> r=3.9)
            if t < 0.18:
                rad = 0.9 + t * 4.5
            elif t < 0.45:
                rad = 1.7 + (t - 0.18) * 5.2
            elif t < 0.82:
                rad = 3.1 + math.sin((t - 0.45) / 0.37 * (math.pi / 2)) * 0.95
            else:
                rad = 4.05 - (t - 0.82) * 2.5

            x_min = int(math.ceil(cx - rad))
            x_max = int(math.floor(cx + rad))
            for x in range(x_min, x_max + 1):
                is_edge = (x == x_min or x == x_max or y == top_y or y == base_y)
                nx = (x - cx) / max(1.0, rad)
                ny = (t - 0.42)

                if is_edge:
                    # Darkest yellow/orange wax outline; slightly warmer dark on right
                    col = y_ramp[0] if nx >= -0.2 else y_ramp[1]
                    if y == top_y:
                        col = y_ramp[0]
                else:
                    # 3D spherical/pear shading from top-left light
                    lx, ly = -0.45, -0.45
                    dist = math.hypot(nx - lx, ny - ly)
                    if dist < 0.36:
                        col = y_ramp[5]  # bright wax specular
                    elif dist < 0.72:
                        col = y_ramp[4]  # main bright yellow
                    elif dist < 1.08:
                        col = y_ramp[3]  # mid golden wax
                    elif nx > 0.35:
                        col = o_ramp[2]  # warm honey shadow on right side
                    else:
                        col = y_ramp[2]  # lower shadow

                px(img, x, y, col)

        # Subtle wax drip / shoulder rim highlight
        px(img, int(cx - 1), top_y + 2, y_ramp[5])
        px(img, int(cx - 2), top_y + 5, y_ramp[5])

        # Dark braided candle wick rising from pointed top shoulder
        wx = int(round(cx))
        px(img, wx, top_y - 2, k_ramp[0])
        px(img, wx, top_y - 1, k_ramp[1])
        px(img, wx - 1, top_y - 2, k_ramp[1])  # slight curled wick tip
        # Small wax pool indentation around wick base
        px(img, wx, top_y, y_ramp[2])

    # Draw 3 large pear-shaped yellow candles sitting deep in the divided crate
    # Left candle (compartment x=4..10), Middle candle (x=12..19), Right candle (x=21..27)
    draw_pear_candle(7.5, 22, 6)
    draw_pear_candle(15.5, 22, 5)   # center candle slightly taller for pleasing composition
    draw_pear_candle(24.0, 22, 6)

    # Re-enforce divider front tips where they meet the front slat so candles sit cleanly behind/between them
    for dx_div in (11, 20):
        px(img, dx_div, 17, c_ramp[4])
        px(img, dx_div + 1, 17, w_ramp[0])
        px(img, dx_div, 18, w_ramp[0])
        px(img, dx_div + 1, 18, w_ramp[0])

    # Front face of low divided crate (y=18..28) occluding lower belly of candles,
    # leaving pointed shoulders, upper round swell, and dark wicks clearly visible above front slat!
    # Corner posts (front left x=2..4, front right x=27..29)
    # Front top slat: y=18..22; gap at y=23 showing candle wax/shadow peek; bottom slat: y=24..28

    # Gap between front slats (y=23) showing warm yellow candle bellies & dark interior dividers
    for x in range(5, 27):
        if x in (11, 12, 20, 21):
            px(img, x, 23, w_ramp[1])
        elif x in (7, 8, 15, 16, 24):
            px(img, x, 23, y_ramp[2])
        elif x in (6, 9, 14, 17, 23, 25):
            px(img, x, 23, y_ramp[1])
        else:
            px(img, x, 23, w_ramp[0])

    # Upper front slat (y=18..22)
    rect(img, 4, 18, 27, 22, w_ramp[0])
    rect(img, 5, 19, 26, 19, c_ramp[5])  # top bevel highlight of front slat
    rect(img, 5, 20, 20, 20, c_ramp[4])
    rect(img, 21, 20, 26, 20, c_ramp[3])
    rect(img, 5, 21, 18, 21, c_ramp[3])
    rect(img, 19, 21, 26, 21, c_ramp[2])
    # Wood grain detail on upper slat
    for gx in (8, 9, 16, 17, 23):
        px(img, gx, 20, c_ramp[2])

    # Lower front slat (y=24..28)
    rect(img, 4, 24, 27, 28, w_ramp[0])
    rect(img, 5, 25, 22, 25, c_ramp[4])
    rect(img, 23, 25, 26, 25, c_ramp[3])
    rect(img, 5, 26, 18, 26, c_ramp[3])
    rect(img, 19, 26, 26, 26, c_ramp[2])
    rect(img, 5, 27, 26, 27, w_ramp[3])

    # Vertical corner posts on front face (x=2..4 and x=27..29, y=18..28)
    rect(img, 2, 18, 4, 28, w_ramp[0])
    rect(img, 3, 19, 3, 27, w_ramp[5])
    px(img, 3, 19, c_ramp[5])

    rect(img, 27, 18, 29, 28, w_ramp[0])
    rect(img, 28, 19, 28, 27, w_ramp[3])
    px(img, 28, 19, w_ramp[4])

    # Metal nail heads on crate slats (steel ramp)
    st_ramp = P["steel"]
    for ny in (20, 26):
        px(img, 5, ny, st_ramp[2])
        px(img, 26, ny, st_ramp[1])

    return img

def draw_waffle_stack():
    # Exactly 32x16 px
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw_ramp = P["darkwood"]
    fw_ramp = P["floorwood"]
    o_ramp = P["orange"]
    y_ramp = P["yellow"]
    sh_ramp = P["asphalt"]

    # Contact shadow under dark serving board (y=14..15)
    rect(img, 3, 14, 29, 15, sh_ramp[1])
    rect(img, 5, 14, 27, 15, sh_ramp[0])
    px(img, 2, 14, sh_ramp[1])
    px(img, 30, 14, sh_ramp[1])

    # Dark wooden serving board in 3/4 view (spans x=1..30, y=8..14)
    # Top plane of board: y=8..12, front thick edge: y=13..14, with small paddle handle on right/left
    # Board main body x=3..27, left handle lug x=1..3, right handle lug x=27..30
    for y in range(8, 13):
        indent = (10 - y) if y < 10 else 0
        x0 = 3 + indent
        x1 = 27 - indent
        for x in range(x0, x1 + 1):
            if y == 8 or x == x0 or x == x1:
                px(img, x, y, dw_ramp[0])
            else:
                # Top surface of dark board with light from top-left
                col = dw_ramp[4] if (x + y < 26) else dw_ramp[3]
                if (x + y * 3) % 7 == 0:
                    col = dw_ramp[5] if x < 15 else dw_ramp[2]
                px(img, x, y, col)

    # Small side handles of serving board at y=10..12
    rect(img, 1, 10, 3, 12, dw_ramp[0])
    px(img, 2, 11, dw_ramp[4])
    px(img, 3, 11, dw_ramp[4])

    rect(img, 27, 10, 30, 12, dw_ramp[0])
    px(img, 28, 11, dw_ramp[3])
    px(img, 29, 11, dw_ramp[2])

    # Front thickness of dark serving board (y=12..14)
    rect(img, 3, 12, 27, 12, dw_ramp[4])
    px(img, 3, 12, dw_ramp[0])
    px(img, 27, 12, dw_ramp[0])
    rect(img, 3, 13, 27, 13, dw_ramp[2])
    rect(img, 18, 13, 26, 13, dw_ramp[1])
    px(img, 3, 13, dw_ramp[0])
    px(img, 27, 13, dw_ramp[0])
    rect(img, 4, 14, 26, 14, dw_ramp[0])

    # Helper to draw one thick square waffle rotated in 3/4 view
    # Foreshortened y-scale = 0.52 so top plane is clearly visible (not isometric diamond; rotated asymmetrically askew)
    def draw_waffle(cx, cy, angle_deg, radius_x, radius_y, thickness, show_grid=True, shade_bias=0):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)

        # Collect top face pixels and front skirt pixels
        top_mask = set()
        for y in range(0, 16):
            for x in range(0, 32):
                # Inverse transform into waffle local square coords [-1, 1]
                dx = (x - cx)
                dy = (y - cy) / 0.54  # 3/4 foreshortening
                u = (dx * ca + dy * sa) / radius_x
                v = (-dx * sa + dy * ca) / radius_y
                if abs(u) <= 1.0 and abs(v) <= 1.0:
                    top_mask.add((x, y, u, v))

        top_xy = {(x, y): (u, v) for (x, y, u, v) in top_mask}

        # Draw thick front vertical face (extruded downward by `thickness` pixels)
        for (x, y), (u, v) in top_xy.items():
            for ty in range(1, thickness + 1):
                fy = y + ty
                if (x, fy) not in top_xy and 0 <= fy < 16:
                    is_bottom = (ty == thickness) or ((x, fy + 1) not in top_xy and ty == thickness)
                    is_left_outer = ((x - 1, y) not in top_xy)
                    is_right_outer = ((x + 1, y) not in top_xy)
                    if is_bottom or is_left_outer or is_right_outer:
                        col = fw_ramp[0]  # crisp dark brown crust outline
                    else:
                        # Golden baked front edge; left side of jutting corner brighter than right side!
                        if x < cx - 1:
                            col = y_ramp[3] if shade_bias >= 0 else o_ramp[3]
                        elif x <= cx + 2:
                            col = o_ramp[4] if ty == 1 else o_ramp[3]
                        else:
                            col = o_ramp[2] if shade_bias >= 0 else fw_ramp[2]
                    px(img, x, fy, col)

        # Draw top plane with outline, golden batter ridges, and bold square grid pockets
        for (x, y), (u, v) in top_xy.items():
            on_border = any((x + ox, y + oy) not in top_xy for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if on_border:
                # Top perimeter rim: dark outline on back/outer edges, golden highlight on front lip
                if (x, y + 1) not in top_xy:
                    # Front lip corner highlight so jutting golden corners pop!
                    col = y_ramp[4] if x <= cx + 1 else o_ramp[4]
                else:
                    col = fw_ramp[0]
                px(img, x, y, col)
            else:
                if show_grid:
                    # Bold waffle grid in local (u, v) coordinates: 3x3 deep toasted pockets
                    # Map u, v in [-0.82, 0.82] into grid cells
                    gu = (u + 0.85) / 1.70 * 3.0
                    gv = (v + 0.85) / 1.70 * 3.0
                    in_u_pocket = (0.18 < (gu % 1.0) < 0.78) and (0.0 <= gu <= 3.0)
                    in_v_pocket = (0.18 < (gv % 1.0) < 0.78) and (0.0 <= gv <= 3.0)
                    if in_u_pocket and in_v_pocket:
                        # Deep dark golden-brown pocket
                        col = fw_ramp[1] if (u + v > 0.2) else fw_ramp[2]
                    else:
                        # Raised crisp golden waffle grid ridge
                        if u + v < -0.35:
                            col = y_ramp[5]
                        elif u + v < 0.35:
                            col = y_ramp[4]
                        else:
                            col = o_ramp[4]
                else:
                    # Partially visible lower waffles: golden surface + peek of pockets & cast shadow from upper waffle
                    gu = (u + 0.85) / 1.70 * 3.0
                    gv = (v + 0.85) / 1.70 * 3.0
                    if (0.22 < (gu % 1.0) < 0.75) and (0.22 < (gv % 1.0) < 0.75):
                        col = fw_ramp[1]
                    else:
                        col = o_ramp[4] if x < cx else o_ramp[3]
                px(img, x, y, col)

    # Three thick square waffles lying askew at alternating angles so alternating golden corners jut from the front:
    # 1. Bottom waffle: rotated +24 deg -> front corner juts out toward front-left (around x=11, y=11..13)
    draw_waffle(cx=14.5, cy=8.2, angle_deg=24, radius_x=7.6, radius_y=7.2, thickness=2, show_grid=False, shade_bias=-1)

    # 2. Middle waffle: rotated -26 deg -> front corner juts out toward front-right (around x=19, y=10..12)
    draw_waffle(cx=16.5, cy=6.6, angle_deg=-26, radius_x=7.5, radius_y=7.1, thickness=2, show_grid=False, shade_bias=0)

    # 3. Top waffle: rotated +18 deg -> front corner juts out toward front-center-left (around x=14, y=8..10), bold grid on top!
    draw_waffle(cx=15.3, cy=4.6, angle_deg=18, radius_x=7.5, radius_y=7.1, thickness=2, show_grid=True, shade_bias=1)

    # Crisp hand-tuned bold grid & alternating golden front corners polish so 1x readability is unmistakable:
    # Ensure the three jutting front corners have ultra-clear golden highlights and dark crust separation:
    # Bottom-left jutting corner (around x=10..12, y=11..12)
    px(img, 11, 11, y_ramp[4])
    px(img, 12, 11, o_ramp[4])
    px(img, 11, 12, o_ramp[3])
    px(img, 12, 12, o_ramp[2])
    px(img, 11, 13, fw_ramp[0])
    px(img, 12, 13, fw_ramp[0])

    # Middle-right jutting corner (around x=19..21, y=9..11)
    px(img, 19, 10, y_ramp[4])
    px(img, 20, 10, o_ramp[4])
    px(img, 19, 11, o_ramp[3])
    px(img, 20, 11, o_ramp[2])
    px(img, 19, 12, fw_ramp[0])
    px(img, 20, 12, fw_ramp[0])

    # Top waffle front jutting corner (around x=13..15, y=7..9)
    px(img, 13, 8, y_ramp[5])
    px(img, 14, 8, y_ramp[4])
    px(img, 13, 9, o_ramp[4])
    px(img, 14, 9, o_ramp[3])
    px(img, 13, 10, fw_ramp[0])
    px(img, 14, 10, fw_ramp[0])

    # Reinforce bold 3x3 dark waffle grid pockets on top waffle plane (y=2..7, x=10..20)
    # Clean, unmistakable waffle iron pockets arranged askew on the top plane
    pockets = [
        (13, 2), (16, 2), (18, 3),
        (11, 4), (14, 4), (17, 5),
        (10, 5), (13, 6), (16, 6)
    ]
    # Clear top interior to golden waffle ridge first, then stamp crisp askew grid pockets
    for ty in range(2, 8):
        for tx in range(10, 21):
            r, g, b, a = img.getpixel((tx, ty))
            # Only refine inside top waffle interior (avoid touching outer dark outline)
            if (r, g, b, a) != fw_ramp[0] and a == 255:
                # Check 4-neighbors are opaque and inside top region
                if ty <= 6 or (11 <= tx <= 17):
                    if tx + ty < 17:
                        px(img, tx, ty, y_ramp[5])
                    elif tx + ty < 22:
                        px(img, tx, ty, y_ramp[4])
                    else:
                        px(img, tx, ty, o_ramp[4])

    for px_x, px_y in pockets:
        px(img, px_x, px_y, fw_ramp[1])
        # Subtle warm pocket shadow rim on left/top of pocket
        if img.getpixel((px_x + 1, px_y)) != fw_ramp[0]:
            px(img, px_x + 1, px_y, o_ramp[3])

    return img

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-pinwheel-quilt": (draw_pinwheel_quilt(), (32, 32)),
        "fa-market-pear-candle-crate": (draw_pear_candle_crate(), (32, 32)),
        "fa-market-waffle-stack": (draw_waffle_stack(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")

if __name__ == "__main__":
    main()