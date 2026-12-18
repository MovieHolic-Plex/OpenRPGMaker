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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                set_px(img, x, y, color)

def draw_rosette(img, cx, cy, radius, ramp):
    """Draws a plump 3/4 top-down succulent rosette with layered fleshy leaves."""
    # Outer dark silhouette
    fill_ellipse(img, cx, cy, radius, radius * 0.85, ramp[0])
    # Outer ring of plump leaves (8 directions)
    angles_outer = [0, 45, 90, 135, 180, 225, 270, 315]
    for ang in angles_outer:
        rad = math.radians(ang)
        lx = cx + math.cos(rad) * (radius * 0.55)
        ly = cy + math.sin(rad) * (radius * 0.45)
        # Shade based on top-left light source
        if ang in (180, 225, 270):
            c_body, c_hi = ramp[4], ramp[5]
        elif ang in (135, 315):
            c_body, c_hi = ramp[3], ramp[4]
        else:
            c_body, c_hi = ramp[2], ramp[3]
        fill_ellipse(img, lx, ly, max(1.2, radius * 0.42), max(1.1, radius * 0.36), ramp[0])
        fill_ellipse(img, lx, ly, max(0.9, radius * 0.32), max(0.8, radius * 0.28), c_body)
        set_px(img, int(round(lx - 0.3)), int(round(ly - 0.3)), c_hi)

    # Inner ring of leaves (rotated)
    if radius >= 3.5:
        for ang in [22, 112, 202, 292]:
            rad = math.radians(ang)
            lx = cx + math.cos(rad) * (radius * 0.28)
            ly = cy + math.sin(rad) * (radius * 0.24)
            c_body = ramp[5] if ang in (202, 292) else ramp[4]
            set_px(img, int(round(lx)), int(round(ly)), c_body)
            if radius >= 4.5:
                set_px(img, int(round(lx - 0.5)), int(round(ly)), ramp[6] if len(ramp) > 6 else ramp[5])

    # Center bud
    set_px(img, int(round(cx)), int(round(cy)), ramp[2])
    set_px(img, int(round(cx - 0.6)), int(round(cy - 0.6)), ramp[6] if len(ramp) > 6 else ramp[5])


def build_cracked_pot_strawberries():
    """
    fa-garden-cracked-pot-strawberries: 32x16 px.
    Plump green succulent rosettes fill a terracotta pot lying on its side,
    with the largest rosette pushing through a broad notch in the upper rim.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    brick = PAL["brick"]
    soil = PAL["soil"]
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground (3/4 footprint)
    fill_ellipse(img, 16, 13.5, 13.5, 2.0, asphalt[0])
    fill_ellipse(img, 16, 13.0, 12.0, 1.5, soil[0])
    for x in range(4, 29):
        set_px(img, x, 14, asphalt[0])
    for x in range(7, 27):
        set_px(img, x, 15, asphalt[1])

    # 2. Spilled dark soil mound on the right (opening faces right-front)
    fill_ellipse(img, 23, 11.5, 6.5, 3.0, soil[0])
    fill_ellipse(img, 23, 11.2, 5.5, 2.3, soil[1])
    fill_ellipse(img, 22.5, 10.8, 4.2, 1.7, soil[2])
    set_px(img, 25, 12, soil[3])
    set_px(img, 27, 13, soil[1])
    set_px(img, 29, 13, soil[0])

    # 3. Terracotta pot lying on its side (left = narrow base, right = wide rim opening)
    # Tapered cylinder from x=3..20
    for x in range(3, 21):
        t = (x - 3) / 17.0  # 0 at base, 1 at rim
        top_y = int(round(5.2 - t * 2.2))     # slopes up from 5 to 3
        bot_y = int(round(12.2 + t * 1.8))    # flares down from 12 to 14
        for y in range(top_y, bot_y + 1):
            if y == top_y or y == bot_y or x == 3:
                c = brick[0]
            else:
                # Cylindrical 3/4 shading: top plane bright, lower front darker
                rel = (y - top_y) / max(1, (bot_y - top_y))
                if rel < 0.25:
                    c = brick[5]
                elif rel < 0.48:
                    c = brick[4]
                elif rel < 0.72:
                    c = brick[3]
                elif rel < 0.88:
                    c = brick[2]
                else:
                    c = brick[1]
            set_px(img, x, y, c)

    # Pot base cap (left end, 3/4 ellipse)
    for y in range(6, 12):
        set_px(img, 2, y, brick[0])
        if 6 < y < 11:
            set_px(img, 3, y, brick[2] if y > 8 else brick[3])
    # Top-left highlight along pot upper ridge
    for x in range(5, 17):
        top_y = int(round(5.2 - ((x - 3) / 17.0) * 2.2))
        set_px(img, x, top_y + 1, brick[6] if x < 12 else brick[5])

    # Thick terracotta rim collar at x=18..22
    for x in range(18, 23):
        for y in range(2, 15):
            if y == 2 or y == 14 or x == 18 or x == 22:
                c = brick[0]
            elif y <= 4:
                c = brick[6]
            elif y <= 7:
                c = brick[5]
            elif y <= 10:
                c = brick[4]
            elif y <= 12:
                c = brick[2]
            else:
                c = brick[1]
            set_px(img, x, y, c)

    # Pot interior hollow (dark cavity visible in 3/4 angle on right of rim)
    fill_ellipse(img, 21.5, 8.8, 2.8, 5.2, brick[0])
    fill_ellipse(img, 21.8, 9.0, 2.1, 4.4, soil[0])
    fill_ellipse(img, 22.0, 9.2, 1.6, 3.6, soil[1])

    # Crack line running left from upper rim notch along pot side
    crack_pts = [(11, 5), (12, 5), (13, 6), (14, 6), (15, 5)]
    for cx_p, cy_p in crack_pts:
        set_px(img, cx_p, cy_p, brick[0])
        set_px(img, cx_p, cy_p + 1, brick[5])

    # Broad V-shaped broken notch in the upper rim (x=15..22, y=2..7)
    for x in range(15, 23):
        for y in range(2, 8):
            if abs(x - 18.5) <= (8 - y) * 0.75:
                set_px(img, x, y, soil[1] if y > 4 else (0, 0, 0, 0))
    # Jagged terracotta fracture edges around the notch
    fracture_left = [(14, 3), (15, 4), (15, 5), (16, 6)]
    fracture_bottom = [(17, 7), (18, 7), (19, 7)]
    for fx, fy in fracture_left:
        set_px(img, fx, fy, brick[0])
        set_px(img, fx - 1, fy + 1, brick[5])
    for fx, fy in fracture_bottom:
        set_px(img, fx, fy, brick[1])

    # Broken terracotta shard resting on ground near front
    set_px(img, 12, 14, brick[0])
    set_px(img, 13, 14, brick[4])
    set_px(img, 14, 14, brick[3])
    set_px(img, 15, 14, brick[0])
    set_px(img, 13, 13, brick[5])
    set_px(img, 14, 13, brick[0])

    # 4. Plump green succulent rosettes filling the pot & spilling out
    # Back/right small rosette nestled at rim right
    draw_rosette(img, 24.5, 7.5, 3.2, foliage)
    # Lower front spilling rosette on soil
    draw_rosette(img, 26.5, 11.2, 3.0, midori)
    # Mid-lower rosette inside pot mouth
    draw_rosette(img, 22.0, 11.0, 3.5, foliage)
    # Tiny offset pup rosette on far right soil
    draw_rosette(img, 29.0, 12.0, 2.0, foliage)

    # LARGEST hero rosette pushing right up through the broad upper rim notch!
    draw_rosette(img, 18.5, 5.2, 4.8, midori)
    # Crisp bright specular highlight on hero rosette top-left leaves
    set_px(img, 16, 3, midori[7])
    set_px(img, 17, 2, midori[7])
    set_px(img, 18, 4, midori[7])

    return img


def draw_oxheart_fruit(img, cx, cy, w_rad, h_rad, red_ramp):
    """
    Draws a large heart-shaped oxheart tomato with broad lobed shoulders at top
    tapering down to a distinct pointed bottom tip.
    """
    for dy in range(-h_rad - 1, h_rad + 3):
        y = cy + dy
        t = (dy + h_rad) / float(2 * h_rad + 1)  # 0.0 at top shoulder, 1.0 at pointed tip
        if t < 0.0 or t > 1.05:
            continue
        # Heart profile: widest around t=0.28, indent cleft at very top, tapers sharply to point at t=1.0
        if t < 0.25:
            half_w = w_rad * (0.65 + 0.35 * math.sin((t / 0.25) * (math.pi / 2)))
        else:
            rem = max(0.0, 1.0 - (t - 0.25) / 0.78)
            half_w = w_rad * (rem ** 0.78)

        ix_min = int(math.ceil(cx - half_w))
        ix_max = int(math.floor(cx + half_w))
        for x in range(ix_min, ix_max + 1):
            # Top heart cleft notch in middle of shoulders
            if t < 0.16 and abs(x - cx) <= 0.7:
                set_px(img, x, y, red_ramp[0])
                continue
            is_border = (x == ix_min or x == ix_max or t <= 0.06 or half_w <= 1.1)
            if is_border:
                c = red_ramp[0]
            else:
                # 3/4 top-left lighting + vertical oxheart ribbing
                nx = (x - cx) / max(1.0, half_w)
                ny = t
                light = -0.55 * nx - 0.65 * (ny - 0.35)
                # Subtle rib groove down center-right
                rib = -0.08 if abs(nx - 0.15) < 0.18 else 0.0
                val = light + rib
                if val > 0.38:
                    c = red_ramp[5]
                elif val > 0.15:
                    c = red_ramp[4]
                elif val > -0.12:
                    c = red_ramp[3]
                elif val > -0.35:
                    c = red_ramp[2]
                else:
                    c = red_ramp[1]
            set_px(img, x, y, c)

    # Explicit pointed tip pixel at bottom
    tip_y = cy + h_rad + 1
    set_px(img, int(round(cx)), tip_y, red_ramp[0])
    set_px(img, int(round(cx)), tip_y - 1, red_ramp[2])
    # Glossy top-left shoulder highlight
    set_px(img, int(round(cx - w_rad * 0.45)), int(round(cy - h_rad * 0.52)), red_ramp[5])
    set_px(img, int(round(cx - w_rad * 0.35)), int(round(cy - h_rad * 0.62)), PAL["kinari"][4])


def draw_leaf_cluster(img, cx, cy, rx, ry, angle_deg, foliage):
    """Draws a serrated/Compound tomato leaf blade in 3/4 top-down."""
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    for dy in range(-ry - 2, ry + 3):
        for dx in range(-rx - 2, rx + 3):
            ux = dx * cos_a + dy * sin_a
            uy = -dx * sin_a + dy * cos_a
            dist = (ux / max(1.0, rx)) ** 2 + (uy / max(1.0, ry)) ** 2
            # Add slight leaf serration along length
            serr = 0.12 * math.sin(ux * 1.6)
            if dist <= 1.0 + serr:
                px, py = int(round(cx + dx)), int(round(cy + dy))
                if dist > 0.72 + serr:
                    c = foliage[0]
                else:
                    # Top-left lit plane
                    if dy < -0.5 and dx < 1:
                        c = foliage[5]
                    elif abs(uy) < 0.7:
                        c = foliage[6]  # central midrib highlight
                    elif dy < 1:
                        c = foliage[4]
                    elif dx > 1 or dy > 1:
                        c = foliage[2]
                    else:
                        c = foliage[3]
                set_px(img, px, py, c)


def build_oxheart_tomato():
    """
    fa-garden-oxheart-tomato: 32x32 px.
    Two large heart-shaped red tomatoes hang low on a compact leafy plant,
    their pointed ends nearly touching the soil beneath a forked green stem.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    red = PAL["red"]
    asphalt = PAL["asphalt"]

    # 1. Ground soil patch & contact shadow (y=25..30) in 3/4 top-down
    fill_ellipse(img, 16, 28.0, 12.5, 2.8, asphalt[0])
    fill_ellipse(img, 16, 27.5, 11.2, 2.4, soil[0])
    fill_ellipse(img, 16, 27.2, 9.8, 1.9, soil[1])
    fill_ellipse(img, 15.5, 26.8, 7.5, 1.3, soil[2])
    # Soil clods / pebbles texture
    for sx, sy, sc in [(9, 27, soil[3]), (10, 27, soil[2]), (21, 28, soil[2]),
                       (14, 29, soil[1]), (18, 26, soil[3]), (23, 27, soil[1])]:
        set_px(img, sx, sy, sc)

    # 2. Back lower foliage & main central stem rising from soil at (16, 26)
    draw_leaf_cluster(img, 7, 15, 5, 2, -25, foliage)
    draw_leaf_cluster(img, 25, 15, 5, 2, 25, foliage)
    draw_leaf_cluster(img, 6, 19, 4, 2, 15, foliage)
    draw_leaf_cluster(img, 26, 19, 4, 2, -15, foliage)

    # Main woody-green base stem anchored in soil (x=15..17, y=13..26)
    for y in range(13, 27):
        set_px(img, 14, y, foliage[0])
        set_px(img, 15, y, foliage[4] if y < 20 else foliage[3])
        set_px(img, 16, y, foliage[2])
        set_px(img, 17, y, foliage[0])

    # 3. Prominent FORKED green stem in center (y=11..17) branching left (x=10) and right (x=21)
    # Left fork branch curving over to suspend left tomato
    left_branch = [(15, 14), (14, 13), (13, 13), (12, 13), (11, 14), (10, 15)]
    for bx, by in left_branch:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, bx + ox, by + oy, foliage[0])
    for bx, by in left_branch:
        set_px(img, bx, by, foliage[4])
        set_px(img, bx, by - 1, foliage[5])
        set_px(img, bx - 1, by - 1, foliage[0])

    # Right fork branch curving over to suspend right tomato
    right_branch = [(16, 14), (17, 13), (18, 13), (19, 13), (20, 14), (21, 15)]
    for bx, by in right_branch:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, bx + ox, by + oy, foliage[0])
    for bx, by in right_branch:
        set_px(img, bx, by, foliage[3])
        set_px(img, bx, by - 1, foliage[4])
        set_px(img, bx + 1, by - 1, foliage[0])

    # 4. Upper 3/4 top-plane leafy canopy (occupying top ~35% of plant: y=2..12)
    # Back canopy leaves
    draw_leaf_cluster(img, 11, 6, 5, 3, -20, foliage)
    draw_leaf_cluster(img, 21, 6, 5, 3, 20, foliage)
    draw_leaf_cluster(img, 8, 10, 5, 2, -10, foliage)
    draw_leaf_cluster(img, 24, 10, 5, 2, 10, foliage)
    # Top crown leaves (brightest 3/4 top plane)
    draw_leaf_cluster(img, 16, 5, 5, 3, 0, foliage)
    draw_leaf_cluster(img, 13, 8, 4, 2, 25, foliage)
    draw_leaf_cluster(img, 19, 8, 4, 2, -25, foliage)
    # Extra crisp top-plane highlights on crown
    for hx, hy in [(14, 3), (15, 3), (16, 4), (10, 5), (11, 5), (20, 5), (12, 7), (13, 7)]:
        set_px(img, hx, hy, foliage[6])

    # 5. TWO LARGE HEART-SHAPED RED OXHEART TOMATOES hanging low beneath the fork!
    # Contact shadows directly under the two tomato tips on the soil (nearly touching!)
    set_px(img, 10, 27, asphalt[0])
    set_px(img, 11, 27, asphalt[0])
    set_px(img, 21, 27, asphalt[0])
    set_px(img, 22, 27, asphalt[0])

    # Left Oxheart Tomato: shoulders around y=16, pointed tip at y=26 (1px above y=27 soil shadow)
    draw_oxheart_fruit(img, 10, 20, 5, 5, red)
    # Right Oxheart Tomato: slightly staggered 1px lower/right, tip at y=26..27
    draw_oxheart_fruit(img, 21, 20, 5, 5, red)

    # Star-shaped green calyxes (sepals) clasping the top cleft of each tomato from the forked stem
    for tx in (10, 21):
        # Pedicel connecting fork to fruit
        set_px(img, tx, 14, foliage[4])
        set_px(img, tx, 15, foliage[5])
        # Sepals draping onto shoulders
        for sx, sy, sc in [
            (tx - 2, 16, foliage[4]), (tx - 1, 15, foliage[5]), (tx, 16, foliage[4]),
            (tx + 1, 15, foliage[3]), (tx + 2, 16, foliage[2]),
            (tx - 3, 16, foliage[0]), (tx + 3, 16, foliage[0]), (tx, 17, foliage[1])
        ]:
            set_px(img, sx, sy, sc)

    return img


def draw_poppy_capsule(img, cx, cy, rx, ry, straw, cedar):
    """
    Draws a dry poppy seed head (globular/urn capsule with vertical ribs and a
    broad flat star-rayed stigmatic crown disk visible in 3/4 top-down).
    """
    # Urn capsule body
    for dy in range(int(-ry), int(ry) + 2):
        for dx in range(int(-rx - 1), int(rx + 2)):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            if nx * nx + ny * ny <= 1.0:
                px, py = int(round(cx + dx)), int(round(cy + dy))
                is_edge = (nx * nx + ny * ny > 0.70)
                if is_edge:
                    c = straw[0]
                else:
                    # Vertical ribs + top-left illumination
                    rib = (int(round(dx + 10)) % 2 == 0)
                    if nx < -0.2 and ny < 0.2:
                        c = straw[4] if rib else straw[3]
                    elif nx < 0.25 and ny < 0.45:
                        c = straw[3] if rib else straw[2]
                    else:
                        c = straw[2] if rib else straw[1]
                set_px(img, px, py, c)

    # Dark pore band right under the overhanging crown rim
    crown_cy = cy - ry + 0.5
    for dx in range(int(-rx), int(rx) + 1):
        set_px(img, int(round(cx + dx)), int(round(crown_cy + 2)), cedar[0])

    # Broad flat crowned stigmatic disk on top (3/4 ellipse wider than neck!)
    cr_rx = rx + 1.3
    cr_ry = max(2.2, ry * 0.58)
    for dy in range(int(-cr_ry - 1), int(cr_ry + 2)):
        for dx in range(int(-cr_rx - 1), int(cr_rx + 2)):
            nx = dx / cr_rx
            ny = dy / cr_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                px, py = int(round(cx + dx)), int(round(crown_cy + dy))
                # Scalloped star-like outer edge
                ang = math.atan2(dy, dx)
                scallop = 0.08 * math.cos(ang * 8)
                if d2 > 0.72 + scallop:
                    # Notched crown rim edge
                    c = straw[0] if dy >= 0 else cedar[1]
                else:
                    # Radial dark ridges on top plane of crown disk
                    ray = (abs(dx) == abs(dy)) or (dx == 0) or (dy == 0)
                    if dx == 0 and dy == 0:
                        c = cedar[2]  # center hub
                    elif ray and d2 > 0.15:
                        c = straw[2] if (dx <= 0 and dy <= 0) else straw[1]
                    else:
                        c = straw[5] if (dx <= 0 and dy <= 0) else straw[4]
                set_px(img, px, py, c)

    # Crisp crown rim top-left highlight pixels
    set_px(img, int(round(cx - cr_rx + 1.5)), int(round(crown_cy - 0.5)), straw[5])
    set_px(img, int(round(cx - 1)), int(round(crown_cy - cr_ry + 1)), straw[5])


def draw_thick_stem(img, x0, y0, x1, y1, straw, bright=True):
    """Draws a 3px-wide outlined dry stem line from (x0, y0) to (x1, y1)."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    pts = []
    for i in range(steps + 1):
        t = i / float(steps)
        # Slight natural curve through waist
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t))
        pts.append((px, py))
    # Pass 1: dark outline
    for px, py in pts:
        set_px(img, px - 1, py, straw[0])
        set_px(img, px + 1, py, straw[0])
        set_px(img, px, py, straw[0])
    # Pass 2: inner lit stem shaft
    c_main = straw[4] if bright else straw[2]
    c_side = straw[3] if bright else straw[1]
    for px, py in pts:
        set_px(img, px, py, c_main)
        if bright:
            set_px(img, px - 1, py, straw[0])
            set_px(img, px + 1, py, straw[0])
        # Node joint halfway down
    mid_x, mid_y = pts[len(pts) // 2]
    set_px(img, mid_x, mid_y, straw[1])
    set_px(img, mid_x, mid_y - 1, straw[5] if bright else c_side)


def build_pumpkin_seed_head():
    """
    fa-garden-pumpkin-seed-head: 32x32 px.
    A freestanding sheaf of dry poppy stems has three broad crowned seed heads
    at staggered heights and a thick straw tie around its splayed base.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    asphalt = PAL["asphalt"]
    soil = PAL["soil"]

    # 1. Ground contact shadow under splayed freestanding sheaf base (y=27..30)
    fill_ellipse(img, 16, 28.5, 9.5, 2.2, asphalt[0])
    fill_ellipse(img, 16, 28.0, 7.8, 1.6, soil[0])

    # Waist gather point at (16, 21) where the thick straw tie cinches the sheaf
    wx, wy = 16, 21

    # 2. Back filler dry stems splaying at base (y=21..29) and rising behind heads
    back_stems = [
        (13, 12, wx - 1, wy),
        (19, 13, wx + 1, wy),
        (15, 10, wx, wy),
        # Splayed base legs (back row in 3/4 space, higher y ~27)
        (wx - 2, wy, 9, 27),
        (wx + 2, wy, 23, 27),
        (wx - 1, wy, 12, 27),
        (wx + 1, wy, 20, 27),
    ]
    for x0, y0, x1, y1 in back_stems:
        draw_thick_stem(img, x0, y0, x1, y1, straw, bright=False)

    # 3. Foreground primary stems connecting the THREE staggered heads through the waist to splayed base!
    # Head centers (staggered heights):
    # - Center-left tallest head: (15, 6)
    # - Left medium head:         (8, 11)
    # - Right lower head:         (23, 14)
    front_upper_stems = [
        (9, 13, wx - 2, wy),     # from left head to waist
        (22, 16, wx + 2, wy),    # from right head to waist
        (15, 9, wx, wy),         # from tallest center head to waist
    ]
    for x0, y0, x1, y1 in front_upper_stems:
        draw_thick_stem(img, x0, y0, x1, y1, straw, bright=True)

    # Front splayed base cut stalks fanning out into a stable tripod/cone (y=21..29)
    front_splayed_legs = [
        (wx - 2, wy + 1, 8, 28),
        (wx - 1, wy + 1, 11, 29),
        (wx, wy + 1, 14, 29),
        (wx, wy + 1, 17, 29),
        (wx + 1, wy + 1, 20, 29),
        (wx + 2, wy + 1, 24, 28),
    ]
    for x0, y0, x1, y1 in front_splayed_legs:
        draw_thick_stem(img, x0, y0, x1, y1, straw, bright=True)

    # Cut hollow stalk ends at the bottom tips
    for tx, ty in [(8, 28), (11, 29), (14, 29), (17, 29), (20, 29), (24, 28)]:
        set_px(img, tx, ty, straw[0])
        set_px(img, tx, ty - 1, straw[5])

    # Small dry withered bract leaves along stems for rich silhouette detail
    for lx, ly, d in [(10, 17, -1), (21, 18, 1), (14, 15, -1)]:
        set_px(img, lx, ly, straw[0])
        set_px(img, lx + d, ly - 1, straw[4])
        set_px(img, lx + d * 2, ly - 2, straw[5])
        set_px(img, lx + d, ly, straw[0])

    # 4. THICK STRAW TIE wrapped snugly around the splayed base waist (x=11..21, y=20..24)
    # Uses warm golden cedar/floorwood/straw shades so the braided rope binding reads unmistakably
    for y in range(20, 25):
        for x in range(12, 21):
            # Curved 3/4 wrap band (bows slightly downward in front)
            curve = 1 if 14 <= x <= 18 else 0
            yy = y + curve
            if y == 20 or y == 24 or x == 12 or x == 20:
                set_px(img, x, yy, floorwood[0])
            else:
                # Diagonal braided rope twist texture
                twist = ((x + y) % 3 == 0)
                if x < 15:
                    c = straw[5] if not twist else floorwood[4]
                elif x < 18:
                    c = floorwood[5] if not twist else floorwood[3]
                else:
                    c = floorwood[3] if not twist else floorwood[2]
                set_px(img, x, yy, c)

    # Prominent overlapped straw knot & two sticking-out cut straw tie tails on right-front (x=18..24)
    # Knot bulge at (17..19, 21..24)
    for ky in range(21, 25):
        for kx in range(16, 20):
            if kx in (16, 19) or ky in (21, 24):
                set_px(img, kx, ky, floorwood[0])
            else:
                set_px(img, kx, ky, straw[5] if kx == 17 else floorwood[4])
    # Loose straw tie ends jutting out right
    tie_ends = [
        (20, 22, straw[5]), (21, 21, straw[5]), (22, 21, straw[4]), (23, 20, floorwood[0]),
        (20, 23, floorwood[4]), (21, 24, floorwood[4]), (22, 25, straw[3]), (23, 25, floorwood[0]),
    ]
    for ex, ey, ec in tie_ends:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if img.getpixel((ex + ox, ey + oy))[3] == 0:
                set_px(img, ex + ox, ey + oy, floorwood[0])
    for ex, ey, ec in tie_ends:
        set_px(img, ex, ey, ec)

    # 5. THREE BROAD CROWNED POPPY SEED HEADS at staggered heights!
    # Head 1: Tallest hero seed head (upper center-left, y ~ 2..10)
    draw_poppy_capsule(img, 15, 6.5, 3.8, 3.8, straw, cedar)
    # Collar bulge under capsule
    set_px(img, 14, 10, straw[0])
    set_px(img, 15, 10, straw[4])
    set_px(img, 16, 10, straw[0])

    # Head 2: Medium height seed head (left, y ~ 7..15)
    draw_poppy_capsule(img, 8, 11.5, 3.5, 3.5, straw, cedar)
    set_px(img, 8, 15, straw[0])
    set_px(img, 9, 15, straw[3])

    # Head 3: Lower staggered seed head (right, y ~ 10..18)
    draw_poppy_capsule(img, 23, 14.5, 3.6, 3.5, straw, cedar)
    set_px(img, 22, 18, straw[3])
    set_px(img, 23, 18, straw[0])

    return img


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-cracked-pot-strawberries", (32, 16), build_cracked_pot_strawberries()),
        ("fa-garden-oxheart-tomato", (32, 32), build_oxheart_tomato()),
        ("fa-garden-pumpkin-seed-head", (32, 32), build_pumpkin_seed_head()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()