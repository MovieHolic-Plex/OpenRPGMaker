import sys
import os
import math
import random
from PIL import Image, ImageDraw

PALETTE_DICT = {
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

def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE_DICT.values() for c in v}

def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")

def put_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col

def draw_ellipse_filled(px, w, h, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put_px(px, w, h, x, y, col)

def make_buried_claw():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]
    concrete = PAL["concrete"]
    ink = PAL["ink"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadow at the bottom
    draw_ellipse_filled(px, w, h, 15.5, 27.0, 14.5, 3.8, ink[0])
    draw_ellipse_filled(px, w, h, 15.5, 26.5, 13.5, 3.3, kuro[0])

    # 2. Mound of black earth (3/4 top-down volume: top plane y=16..21, front face y=22..29)
    for y in range(15, 30):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.2
            if y < 22:
                dy = (y - 22.0) / 6.5
            else:
                dy = (y - 22.0) / 7.2
            dist = dx * dx + dy * dy
            # Organic clod silhouette perturbation
            bump = 0.08 * math.sin(x * 0.9 + y * 0.5) + 0.05 * math.cos(x * 1.7)
            if dist + bump <= 1.0:
                # Shade by 3/4 top-down lighting (top-left bright, bottom-right dark)
                if dist + bump > 0.84:
                    put_px(px, w, h, x, y, kuro[0])
                elif y < 20 and x < 19:
                    put_px(px, w, h, x, y, kuro[3] if (x + y) % 3 == 0 else kuro[2])
                elif y < 23 and x < 23:
                    put_px(px, w, h, x, y, kuro[2] if (x * y) % 2 == 0 else kuro[1])
                else:
                    put_px(px, w, h, x, y, kuro[1] if (x + y) % 2 == 0 else kuro[0])

    # Earth clods, pebbles, and top-plane highlights
    clods = [
        (5, 21, kuro[3]), (6, 21, kuro[4]), (6, 22, kuro[2]),
        (10, 18, kuro[3]), (11, 18, kuro[4]), (12, 19, kuro[3]),
        (19, 18, kuro[3]), (20, 19, kuro[2]),
        (24, 21, kuro[3]), (25, 22, kuro[2]),
        (8, 25, soil[1]), (9, 25, soil[2]), (8, 26, soil[0]),
        (14, 26, kuro[3]), (15, 26, kuro[2]), (16, 27, kuro[1]),
        (21, 25, soil[1]), (22, 25, kuro[2]), (20, 27, kuro[2]),
        (4, 24, kuro[2]), (26, 24, kuro[1]), (12, 28, kuro[2]), (18, 28, kuro[1])
    ]
    for cx, cy, ccol in clods:
        put_px(px, w, h, cx, cy, ccol)

    # Dark fissure crevices where talons break through
    for fx, fy in [(6, 21), (7, 22), (8, 22), (14, 20), (15, 21), (16, 21), (22, 22), (23, 22), (24, 21)]:
        put_px(px, w, h, fx, fy, kuro[0])

    # Helper to draw a huge hooked talon with ivory tip and cracked purple cuticle
    def draw_talon(base_x, base_y, height, tip_dx, width_base):
        # Store talon mask to outline properly per material
        talon_pixels = {}
        for step in range(height * 4):
            t = step / float(height * 4 - 1)
            # Curve rises and hooks sharply inward/downward at the tip
            if t < 0.72:
                cy = base_y - t * height * 1.15
                cx = base_x + (t * t) * tip_dx * 0.65
            else:
                # Hook curls inward and slightly down at the very tip
                ht = (t - 0.72) / 0.28
                peak_y = base_y - 0.72 * height * 1.15
                peak_x = base_x + (0.72 * 0.72) * tip_dx * 0.65
                cy = peak_y - math.sin(ht * math.pi * 0.65) * 2.2 + (ht * ht) * 1.8
                cx = peak_x + ht * tip_dx * 0.55

            rad = width_base * (1.0 - t * 0.82)
            for yy in range(int(cy - rad - 1), int(cy + rad + 2)):
                for xx in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dist = math.hypot(xx - cx, yy - cy)
                    if dist <= rad:
                        # Relative horizontal position across talon cross-section (-1 left to +1 right)
                        rel_x = (xx - cx) / max(0.5, rad)
                        rel_y = (yy - cy) / max(0.5, rad)
                        is_edge = dist > rad - 0.85
                        talon_pixels[(xx, yy)] = (t, rel_x, rel_y, is_edge)

        # Render talon pixels with palette-locked material ramps
        for (xx, yy), (t, rel_x, rel_y, is_edge) in talon_pixels.items():
            # Check if actual perimeter of the talon shape
            neighbors = [(xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)]
            on_outline = any(nb not in talon_pixels for nb in neighbors)

            if t < 0.34:
                # Cracked purple cuticle sheath exposed along the front base
                if on_outline:
                    col = ink[0]
                elif (xx + yy) % 4 == 0 and rel_x > -0.2:
                    # Cracked dark purple vein in cuticle
                    col = ink[1]
                elif rel_x < -0.25:
                    col = pink[3] if t > 0.18 else pink[2]
                elif rel_x < 0.3:
                    col = pink[1] if (xx ^ yy) & 1 else pavement[2]
                else:
                    col = pink[0]
            else:
                # Ivory talon body & curling inward tip
                if on_outline:
                    col = cream[0]
                elif t > 0.75:
                    # Curling sharp ivory tip (bright top-left ridge)
                    if rel_y < 0.1 or rel_x < 0.0:
                        col = cream[6] if t > 0.85 else cream[5]
                    else:
                        col = cream[3]
                else:
                    # Main keratin shaft with 3/4 top-left highlight and dorsal ridge
                    if rel_x < -0.35:
                        col = cream[5]
                    elif rel_x < 0.05:
                        col = cream[6] if abs(rel_x + 0.15) < 0.2 else cream[4]
                    elif rel_x < 0.45:
                        col = cream[3]
                    else:
                        col = cream[2] if t > 0.5 else cream[1]
            put_px(px, w, h, xx, yy, col)

        # Extra crisp cuticle crack details and overlapping root rim at bottom of cuticle
        for dx in range(-int(width_base), int(width_base) + 1):
            rx = int(base_x + dx)
            ry = int(base_y + 1 + abs(dx) * 0.3)
            if dx == -1 or dx == 1:
                put_px(px, w, h, rx, ry - 2, ink[0])  # Vertical crack line in purple cuticle
                put_px(px, w, h, rx, ry - 3, ink[1])
            put_px(px, w, h, rx, ry, kuro[0])
            put_px(px, w, h, rx, ry + 1, kuro[2] if dx < 0 else kuro[1])

    # Draw Left Talon (curling inward right), Back/Center Talon (largest, curling inward left-forward), Right Talon (curling inward left)
    draw_talon(base_x=7.0, base_y=21.0, height=13, tip_dx=6.5, width_base=3.2)
    draw_talon(base_x=24.0, base_y=21.5, height=13, tip_dx=-7.0, width_base=3.2)
    draw_talon(base_x=15.5, base_y=19.5, height=15, tip_dx=-5.5, width_base=3.8)

    # Foreground dark earth crumbs overlapping the base of the cuticles so they burst out of the mound
    front_soil = [
        (6, 22, kuro[3]), (7, 22, kuro[2]), (8, 23, kuro[1]),
        (14, 20, kuro[3]), (15, 21, kuro[2]), (16, 21, kuro[1]), (17, 20, kuro[0]),
        (23, 22, kuro[2]), (24, 22, kuro[1]), (25, 23, kuro[1])
    ]
    for sx, sy, scol in front_soil:
        put_px(px, w, h, sx, sy, scol)

    validate_image(img, "fa-buried-claw")
    return img


def make_plague_mask_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ibushi = PAL["ibushi"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    stone = PAL["stone"]
    ink = PAL["ink"]
    wood = PAL["wood"]

    # 1. Contact shadow beneath the low oval iron bin
    draw_ellipse_filled(px, w, h, 15.5, 26.8, 14.2, 4.2, ink[0])
    draw_ellipse_filled(px, w, h, 15.5, 26.2, 13.5, 3.8, kuro[0])

    # 2. Low oval iron bin body (front wall y=14..27, top opening ellipse centered at (15.5, 14.5), rx=13.5, ry=5.2)
    cx_bin, cy_top = 15.5, 14.5
    rx_bin, ry_top = 13.5, 5.2
    cy_bot, ry_bot = 21.5, 6.2

    for y in range(10, 29):
        for x in range(1, 31):
            # Interpolate ellipse from top rim to bottom base
            t_y = max(0.0, min(1.0, (y - cy_top) / (cy_bot - cy_top)))
            cur_cy = cy_top * (1.0 - t_y) + cy_bot * t_y
            cur_ry = ry_top * (1.0 - t_y) + ry_bot * t_y
            cur_rx = rx_bin - t_y * 0.8  # Slight taper toward base

            dx = (x - cx_bin) / cur_rx
            dy = (y - cur_cy) / cur_ry
            dist = dx * dx + dy * dy

            # Check if inside the 3D cylinder/oval tub volume
            dx_top = (x - cx_bin) / rx_bin
            dy_top = (y - cy_top) / ry_top
            dist_top = dx_top * dx_top + dy_top * dy_top

            if dist <= 1.0 or dist_top <= 1.0:
                if dist_top <= 0.78:
                    # Dark interior cavity of the iron bin
                    put_px(px, w, h, x, y, kuro[0] if y < 15 else kuro[1])
                elif dist_top <= 1.0 and y <= cy_top + ry_top * math.sqrt(max(0.0, 1.0 - dx_top * dx_top)) + 0.8:
                    # Dented black iron rim (top plane clearly visible)
                    # Add dents in the rim at x=8..10 and x=21..22
                    is_dent = (x in (8, 9) and y > 17) or (x in (21, 22) and y > 17)
                    if dist_top > 0.90 or dist > 0.92:
                        put_px(px, w, h, x, y, kuro[0])
                    elif is_dent:
                        put_px(px, w, h, x, y, kuro[1])
                    elif y < 14 and x < 18:
                        put_px(px, w, h, x, y, kuro[5] if y == 10 else kuro[4])
                    elif x < 14:
                        put_px(px, w, h, x, y, kuro[4])
                    elif x < 22:
                        put_px(px, w, h, x, y, kuro[3])
                    else:
                        put_px(px, w, h, x, y, kuro[2])
                else:
                    # Front vertical iron face of the low oval bin
                    if dist > 0.90 or y >= 27:
                        put_px(px, w, h, x, y, kuro[0])
                    else:
                        # Cylindrical shading (top-left light, right/bottom dark) + vertical iron ribs & rivets
                        if x < 8:
                            col = kuro[3]
                        elif x < 15:
                            col = kuro[4] if y < 23 else kuro[3]
                        elif x < 22:
                            col = kuro[2] if y < 24 else kuro[1]
                        else:
                            col = kuro[1]

                        # Vertical iron seam / dent details on front wall
                        if x in (9, 21) and 19 <= y <= 25:
                            col = kuro[1] if x == 9 else kuro[0]
                        elif x == 10 and 20 <= y <= 24:
                            col = kuro[5]  # dent highlight edge
                        # Bottom hoop band
                        if y in (24, 25) and 5 <= x <= 26:
                            col = kuro[3] if x < 15 else kuro[2]
                        put_px(px, w, h, x, y, col)

    # Rivets along the front iron band and side handles
    for rx, ry in [(6, 21), (13, 22), (19, 22), (25, 21)]:
        put_px(px, w, h, rx, ry, kuro[5])
        put_px(px, w, h, rx, ry + 1, kuro[0])

    # Left & right iron carry handles on the bin
    for hx, hy, hcol in [
        (1, 16, kuro[0]), (1, 17, kuro[4]), (1, 18, kuro[2]), (2, 18, kuro[0]),
        (30, 16, kuro[0]), (30, 17, kuro[2]), (30, 18, kuro[1]), (29, 18, kuro[0])
    ]:
        put_px(px, w, h, hx, hy, hcol)

    # Helper to draw a pale plague mask beak-up inside the bin
    def draw_plague_mask(cx, cy, beak_dx, beak_dy, beak_len, scale=1.0, project_over_rim=False):
        mask_px = {}
        # 1. Cranium / face dome resting face-up
        rx_head = 3.8 * scale
        ry_head = 3.2 * scale
        for yy in range(int(cy - ry_head - 1), int(cy + ry_head + 2)):
            for xx in range(int(cx - rx_head - 1), int(cx + rx_head + 2)):
                dx = (xx - cx) / rx_head
                dy = (yy - cy) / ry_head
                if dx * dx + dy * dy <= 1.0:
                    mask_px[(xx, yy)] = ("head", 0.0, dx, dy)

        # 2. Hooked beak rising up and projecting along (beak_dx, beak_dy)
        steps = int(beak_len * 4)
        for s in range(steps):
            t = s / float(max(1, steps - 1))
            # Beak rises and hooks downward at the tip
            bx = cx + t * beak_dx
            by = cy + t * beak_dy - math.sin(t * math.pi) * (2.6 * scale) + (t * t * 1.6 * scale)
            rad = (2.7 * scale) * (1.0 - t * 0.78)
            for yy in range(int(by - rad - 1), int(by + rad + 2)):
                for xx in range(int(bx - rad - 1), int(bx + rad + 2)):
                    dist = math.hypot(xx - bx, yy - by)
                    if dist <= rad:
                        rel_x = (xx - bx) / max(0.5, rad)
                        rel_y = (yy - by) / max(0.5, rad)
                        mask_px[(xx, yy)] = ("beak", t, rel_x, rel_y)

        # Render mask with outline and 3-5 pale leather/bone shades (cream/kinari)
        for (xx, yy), (part, t, rx_val, ry_val) in mask_px.items():
            # If not projecting over rim, clip bottom against front rim y
            front_rim_y = 18.2 + 1.2 * math.cos((xx - 15.5) * 0.15)
            if not project_over_rim and yy > front_rim_y:
                continue

            neighbors = [(xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)]
            on_outline = any(nb not in mask_px for nb in neighbors)

            if on_outline:
                col = cream[0]
            elif part == "beak":
                # Ridge along top-left of beak
                if ry_val < -0.15 or rx_val < -0.2:
                    col = cream[6] if t < 0.65 else cream[5]
                elif ry_val < 0.35:
                    col = cream[4]
                else:
                    col = cream[2] if t > 0.5 else cream[3]
                # Center stitched seam line along dorsal ridge of beak
                if abs(ry_val + 0.1) < 0.22 and 0.15 < t < 0.85 and (xx + yy) % 2 == 0:
                    col = cream[3]
            else:
                # Forehead / cheek plane
                if rx_val < -0.2 and ry_val < 0.2:
                    col = cream[6]
                elif rx_val < 0.3 and ry_val < 0.4:
                    col = cream[5]
                elif rx_val < 0.6:
                    col = cream[4]
                else:
                    col = cream[2]
            put_px(px, w, h, xx, yy, col)

        # Dark goggle eye sockets with brass/dark rims
        if scale >= 0.9:
            eye1 = (int(cx - 1.8 * scale), int(cy - 0.8 * scale))
            eye2 = (int(cx + 0.8 * scale), int(cy - 1.5 * scale))
            for ex, ey in (eye1, eye2):
                put_px(px, w, h, ex, ey, kuro[0])
                put_px(px, w, h, ex + 1, ey, ink[1])
                put_px(px, w, h, ex, ey - 1, cream[1])
                put_px(px, w, h, ex - 1, ey, cream[1])

    # Mask 1: Back-left pale plague mask, beak angled up-left
    draw_plague_mask(cx=9.5, cy=13.0, beak_dx=-3.8, beak_dy=-5.2, beak_len=7.0, scale=0.95, project_over_rim=False)

    # Mask 2: Back-right pale plague mask, beak angled up-right
    draw_plague_mask(cx=21.0, cy=13.0, beak_dx=4.0, beak_dy=-4.8, beak_len=7.0, scale=0.95, project_over_rim=False)

    # Mask 3: Foremost pale plague mask, sitting in front-center with hooked beak projecting DOWN/FORWARD over the dented black front rim
    draw_plague_mask(cx=15.0, cy=14.8, beak_dx=2.2, beak_dy=7.2, beak_len=8.5, scale=1.1, project_over_rim=True)

    # Cast shadow of the foremost hooked beak directly onto the front iron wall of the bin below the rim
    for sx, sy in [(16, 22), (17, 22), (17, 23), (18, 23), (18, 22), (16, 21)]:
        if px[sx, sy] not in (cream[0], cream[2], cream[3], cream[4], cream[5], cream[6]):
            put_px(px, w, h, sx, sy, kuro[0])

    # Crisp highlight on the foremost projecting hooked beak tip so it pops unmistakably over the black rim
    put_px(px, w, h, 16, 17, cream[6])
    put_px(px, w, h, 16, 18, cream[6])
    put_px(px, w, h, 17, 19, cream[5])
    put_px(px, w, h, 17, 20, cream[4])
    put_px(px, w, h, 17, 21, cream[0])  # Hooked tip point curling down at y=21

    validate_image(img, "fa-plague-mask-bin")
    return img


def make_iron_ball():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]

    # 1. Contact shadows under the iron ball (left), drooping chain (center), and open ankle shackle (right)
    draw_ellipse_filled(px, w, h, 8.5, 13.2, 6.8, 2.1, ink[0])
    draw_ellipse_filled(px, w, h, 16.5, 13.8, 5.5, 1.6, ink[0])
    draw_ellipse_filled(px, w, h, 24.5, 12.2, 6.2, 2.2, ink[0])

    # 2. Heavy black iron ball on the left: center (8.5, 8.5), radius 5.6
    cx_ball, cy_ball, r_ball = 8.5, 8.5, 5.6
    for y in range(2, 15):
        for x in range(2, 16):
            dist = math.hypot(x - cx_ball, y - cy_ball)
            if dist <= r_ball:
                if dist > r_ball - 0.95:
                    col = kuro[0]
                else:
                    # Spherical shading with top-left light source at (6.0, 6.0)
                    ldist = math.hypot(x - 6.2, y - 5.8)
                    if ldist < 1.4:
                        col = kuro[6]
                    elif ldist < 2.6:
                        col = kuro[5]
                    elif ldist < 4.0:
                        col = kuro[4]
                    elif ldist < 5.5:
                        col = kuro[3]
                    elif ldist < 7.0:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                    # Subtle pitted iron texture and bottom-right core shadow
                    if x > 10 and y > 10 and dist < r_ball - 1.5:
                        col = kuro[1] if (x + y) % 2 == 0 else kuro[0]
                put_px(px, w, h, x, y, col)

    # 3. Raised eye lug on top of the iron ball (x=7..10, y=1..4)
    eye_pixels = [
        (7, 1, kuro[0]), (8, 1, kuro[0]), (9, 1, kuro[0]), (10, 1, kuro[0]),
        (6, 2, kuro[0]), (7, 2, kuro[5]), (8, 2, kuro[6]), (9, 2, kuro[4]), (10, 2, kuro[2]), (11, 2, kuro[0]),
        (6, 3, kuro[0]), (7, 3, kuro[4]), (8, 3, kuro[0]), (9, 3, kuro[0]), (10, 3, kuro[3]), (11, 3, kuro[0]),
        (7, 4, kuro[2]), (8, 4, kuro[1]), (9, 4, kuro[1]), (10, 4, kuro[0])
    ]
    for ex, ey, ecol in eye_pixels:
        put_px(px, w, h, ex, ey, ecol)

    # 4. Open ankle shackle resting beside the ball on the right (x=20..30, y=5..13)
    # 3/4 top-down open hinged C-cuff with two jaws and locking pin lugs
    # Upper/back jaw of the open shackle
    back_jaw = [
        (21, 6, kuro[0]), (22, 5, kuro[0]), (23, 5, kuro[0]), (24, 5, kuro[0]), (25, 5, kuro[0]), (26, 5, kuro[0]), (27, 6, kuro[0]), (28, 6, kuro[0]),
        (20, 7, kuro[0]), (21, 7, kuro[4]), (22, 6, kuro[5]), (23, 6, steel[5]), (24, 6, steel[5]), (25, 6, steel[4]), (26, 6, steel[3]), (27, 7, steel[4]), (28, 7, kuro[2]), (29, 7, kuro[0]),
        (20, 8, kuro[0]), (21, 8, steel[4]), (22, 7, steel[3]), (23, 7, kuro[2]), (24, 7, kuro[1]), (25, 7, kuro[1]), (26, 7, kuro[2]), (27, 8, kuro[1]), (28, 8, kuro[0])
    ]
    # Hinge joint on left of shackle (x=19..21, y=8..10)
    hinge = [
        (19, 8, kuro[0]), (20, 8, steel[5]), (21, 8, steel[4]),
        (19, 9, kuro[0]), (20, 9, steel[3]), (21, 9, kuro[1]),
        (19, 10, kuro[0]), (20, 10, kuro[2]), (21, 10, kuro[0])
    ]
    # Lower/front open jaw swinging open to the bottom-right (leaving an unmistakable open gap at x=26..30, y=8..10)
    front_jaw = [
        (20, 10, kuro[0]), (21, 10, steel[4]), (22, 10, kuro[0]),
        (20, 11, kuro[0]), (21, 11, steel[5]), (22, 11, steel[4]), (23, 11, kuro[0]), (24, 11, kuro[0]), (25, 11, kuro[0]), (26, 10, kuro[0]), (27, 10, kuro[0]),
        (21, 12, kuro[0]), (22, 12, kuro[3]), (23, 12, steel[5]), (24, 12, steel[4]), (25, 12, steel[4]), (26, 11, steel[5]), (27, 11, steel[4]), (28, 11, kuro[0]),
        (22, 13, kuro[0]), (23, 13, kuro[2]), (24, 13, kuro[2]), (25, 13, kuro[1]), (26, 12, kuro[2]), (27, 12, kuro[1]), (28, 12, kuro[0]),
        (23, 14, kuro[0]), (24, 14, kuro[0]), (25, 14, kuro[0]), (26, 13, kuro[0]), (27, 13, kuro[0])
    ]
    for sx, sy, scol in back_jaw + hinge + front_jaw:
        put_px(px, w, h, sx, sy, scol)

    # 5. Three thick chain links drooping from the top eye lug down onto the ground in front and connecting to the shackle
    def draw_thick_link(x0, y0, x1, y1, highlight_col, mid_col, dark_col):
        # Draws a thick 4x5 or 5x4 oval chain link with dark center hole and outline
        min_x, max_x = min(x0, x1), max(x0, x1)
        min_y, max_y = min(y0, y1), max(y0, y1)
        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                # Corner rounding
                if (xx in (min_x, max_x)) and (yy in (min_y, max_y)):
                    continue
                is_border = (xx in (min_x, max_x)) or (yy in (min_y, max_y))
                is_inner_ring = (xx in (min_x + 1, max_x - 1)) or (yy in (min_y + 1, max_y - 1))
                if is_border:
                    put_px(px, w, h, xx, yy, kuro[0])
                elif is_inner_ring:
                    if yy <= min_y + 1 or xx <= min_x + 1:
                        put_px(px, w, h, xx, yy, highlight_col)
                    elif yy == max_y - 1 and xx == max_x - 1:
                        put_px(px, w, h, xx, yy, dark_col)
                    else:
                        put_px(px, w, h, xx, yy, mid_col)
                else:
                    # Center hole of link
                    put_px(px, w, h, xx, yy, kuro[0])

    # Link 1: Hanging down-right from the raised eye on top onto the front face of the ball (x=9..13, y=3..8)
    draw_thick_link(9, 3, 13, 8, steel[5], steel[4], kuro[2])

    # Link 2: Drooping flat onto the ground in front (x=12..17, y=9..14)
    draw_thick_link(12, 9, 17, 14, steel[6], steel[4], kuro[2])

    # Link 3: Resting on the ground in front and hooking into the ankle shackle hinge (x=16..21, y=8..13)
    draw_thick_link(16, 8, 21, 13, steel[5], steel[4], kuro[2])

    validate_image(img, "fa-iron-ball")
    return img


def main():
    random.seed(42)
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-buried-claw": make_buried_claw(),
        "fa-plague-mask-bin": make_plague_mask_bin(),
        "fa-iron-ball": make_iron_ball(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")

if __name__ == "__main__":
    main()