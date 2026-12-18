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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def draw_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(img, x, y, color)

def draw_fan_palm():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    soil = PAL["soil"]

    # Contact shadow
    draw_ellipse(img, 15.5, 29.0, 9.5, 2.2, soil[0])
    draw_ellipse(img, 15.5, 29.0, 7.5, 1.4, wood[0])

    # Squat brown trunk (y: 19..29, x: 11..20)
    for y in range(19, 30):
        hw = 4.5 + (y - 19) * 0.12
        for x in range(int(15.5 - hw), int(15.5 + hw + 1)):
            dx = x - 15.5
            if abs(dx) >= hw - 0.9 or y == 29:
                col = wood[0]
            elif y % 3 == 1:
                col = wood[1] if dx > 0 else wood[2]
            else:
                if dx < -1.5:
                    col = wood[5]
                elif dx < 0.8:
                    col = wood[4]
                elif dx < 2.5:
                    col = wood[3]
                else:
                    col = wood[2]
            set_px(img, x, y, col)

    # Helper to draw a pleated fan leaf
    def render_fan(cx, cy, rx, ry, start_deg, end_deg, PleatFreq, shade_bias=0):
        # First store silhouette mask
        mask = set()
        for y in range(32):
            for x in range(32):
                dx = (x - cx)
                dy = (y - cy)
                angle = math.degrees(math.atan2(dy, dx))
                # normalize angle relative to -90 (up)
                diff = ((angle + 90 + 180) % 360) - 180
                if start_deg <= diff <= end_deg:
                    dist_norm = math.hypot(dx / rx, dy / ry)
                    # Scalloped pleated outer tips
                    pleat = 0.08 * math.cos(math.radians(diff * PleatFreq))
                    if dist_norm <= 1.0 + pleat and dist_norm >= 0.12:
                        mask.add((x, y))

        for (x, y) in mask:
            # Check 4-neighbors for outline
            is_edge = False
            for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
                if (nx, ny) not in mask:
                    is_edge = True
                    break
            if is_edge:
                set_px(img, x, y, fol[0])
            else:
                dx = x - cx
                dy = y - cy
                diff = ((math.degrees(math.atan2(dy, dx)) + 90 + 180) % 360) - 180
                pleat_val = math.sin(math.radians(diff * PleatFreq))
                # Top-left lighting + 3/4 top plane brightness
                light = -dx * 0.08 - dy * 0.12 + pleat_val * 0.9 + shade_bias
                if light > 1.3:
                    col = fol[6]
                elif light > 0.5:
                    col = fol[5]
                elif light > -0.2:
                    col = fol[4]
                elif light > -0.9:
                    col = fol[3]
                else:
                    col = fol[2]
                set_px(img, x, y, col)

    # Fan 1: Back-Left fan (upper left)
    render_fan(cx=13, cy=16, rx=12.5, ry=13.5, start_deg=-105, end_deg=-10, PleatFreq=7.5, shade_bias=0.3)

    # Fan 2: Back-Right fan (upper right)
    render_fan(cx=18, cy=16, rx=12.5, ry=13.5, start_deg=10, end_deg=105, PleatFreq=7.5, shade_bias=-0.2)

    # Fan 3: Front / Lowest broad fan arching across the front (3/4 top-down canopy + front face)
    # Drawn centered at (15.5, 14.5) sweeping downwardly and outward across the front
    mask_front = set()
    fcx, fcy = 15.5, 13.0
    for y in range(6, 26):
        for x in range(2, 30):
            dx = x - fcx
            dy = y - fcy
            # Arching broad fan covering top-center and dipping down the front face
            angle = math.degrees(math.atan2(dy, dx)) # 90 is straight down
            # We want full broad sweep around bottom/front and upper crown
            rx, ry = 12.5, 10.5
            dist = math.hypot(dx / rx, dy / ry)
            pleat = 0.08 * math.cos(math.atan2(dy, dx) * 10.0)
            if dist <= 1.0 + pleat and y >= 7:
                mask_front.add((x, y))

    for (x, y) in mask_front:
        is_edge = any((nx, ny) not in mask_front for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)))
        if is_edge:
            # Keep bottom/right edges darkest, top-left inner overlap crisp
            set_px(img, x, y, fol[0] if y > 10 else fol[1])
        else:
            dx = x - fcx
            dy = y - fcy
            angle_rad = math.atan2(dy, dx)
            pleat_wave = math.sin(angle_rad * 10.0)
            # 3/4 view: upper half of front fan (y: 8..14) is the top plane facing the sky;
            # lower half (y: 15..24) curves down into the shaded front face
            top_plane_boost = 0.8 if y < 15 else -0.5
            left_light = -dx * 0.06
            score = top_plane_boost + left_light + pleat_wave * 0.85
            if score > 1.1:
                col = fol[6]
            elif score > 0.45:
                col = fol[5]
            elif score > -0.15:
                col = fol[4]
            elif score > -0.75:
                col = fol[3]
            else:
                col = fol[2]
            set_px(img, x, y, col)

    # Explicit radial pleat grooves on the lowest front fan so pleats read unmistakably at 1x
    for deg in (-145, -115, -65, -35, 25, 52, 128, 155):
        rad = math.radians(deg)
        for r in range(3, 10):
            px = int(round(fcx + math.cos(rad) * r * 1.15))
            py = int(round(fcy + math.sin(rad) * r * 0.92))
            if (px, py) in mask_front:
                set_px(img, px, py, fol[2] if py < 16 else fol[1])
                if (px, py - 1) in mask_front and py < 17:
                    set_px(img, px, py - 1, fol[5] if px < 16 else fol[4])

    # Pale central rib splitting the lowest fan across the front (vertical/angled rachis from petiole across front face)
    # Runs from base attachment (x=15..16, y=21) up and forward across the lowest fan to tip (y=9..23)
    for y in range(10, 24):
        set_px(img, 15, y, straw[5] if y < 17 else straw[4])
        set_px(img, 16, y, straw[4] if y < 16 else straw[2])
        # Lateral pale veins branching off central rib
        if y in (12, 15, 18, 20):
            span = 4 if y in (15, 18) else 2
            for s in range(1, span + 1):
                set_px(img, 15 - s, y - (s // 2), straw[4] if s == 1 else fol[6])
                set_px(img, 16 + s, y - (s // 2), straw[3] if s == 1 else fol[5])
        # Dark outline border right next to the central rib for crisp contrast
        if y >= 19:
            set_px(img, 14, y, fol[1])
            set_px(img, 17, y, fol[0])

    # Petiole base / crown wrap where trunk meets lowest fan
    set_px(img, 15, 23, straw[2])
    set_px(img, 16, 23, straw[1])
    set_px(img, 14, 24, wood[4])
    set_px(img, 15, 24, straw[3])
    set_px(img, 16, 24, wood[3])

    return img


def draw_saguaro():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    mid = PAL["midori"]
    red = PAL["red"]
    yel = PAL["yellow"]
    soil = PAL["soil"]

    # Soft contact shadow at base
    draw_ellipse(img, 16.0, 44.5, 9.5, 2.2, soil[0])
    draw_ellipse(img, 16.0, 44.5, 7.0, 1.3, mid[0])

    # Define cactus silhouette mask first, or draw piece by piece with 3/4 top planes
    # Main trunk: x=10..21 (width 12), y=7..44
    # Left elbow arm (higher): exits at y=22..26, x=3..10, rises to y=12..26 at x=3..8
    # Right elbow arm (lower): exits at y=29..33, x=21..28, rises to y=19..33 at x=23..28

    def draw_cactus_column(x0, x1, y_top, y_bot, has_furrows=True):
        w = x1 - x0
        cx = (x0 + x1) / 2.0
        rx = w / 2.0
        ry_top = 3.2 if w >= 10 else 2.2
        # Column body + rounded top and bottom in 3/4 top-down
        col_mask = set()
        for y in range(y_top, y_bot + 1):
            for x in range(x0, x1 + 1):
                if y < y_top + ry_top:
                    if ((x - cx) / rx) ** 2 + ((y - (y_top + ry_top)) / ry_top) ** 2 <= 1.05:
                        col_mask.add((x, y))
                elif y > y_bot - 2.0:
                    if ((x - cx) / rx) ** 2 + ((y - (y_bot - 2.0)) / 2.2) ** 2 <= 1.05:
                        col_mask.add((x, y))
                else:
                    col_mask.add((x, y))

        for (x, y) in col_mask:
            is_edge = any((nx, ny) not in col_mask for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)))
            if is_edge:
                set_px(img, x, y, mid[0])
            else:
                # 3/4 Top plane: visible elliptical crown at top of cylinder
                in_top_cap = ((x - cx) / (rx - 0.8)) ** 2 + ((y - (y_top + ry_top + 0.5)) / (ry_top + 0.4)) ** 2 <= 1.0
                dx_norm = (x - cx) / rx
                if in_top_cap:
                    # Top plane receives direct overhead/top-left light, with radial crown ribs
                    if dx_norm < -0.2:
                        c = mid[6]
                    elif dx_norm < 0.35:
                        c = mid[5]
                    else:
                        c = mid[4]
                    # Center crown dimple
                    if abs(x - cx) <= 1.0 and abs(y - (y_top + ry_top)) <= 0.8:
                        c = mid[2]
                    set_px(img, x, y, c)
                else:
                    # Vertical front face with deep green furrows and lit sage ridges
                    rel_x = x - x0
                    if has_furrows and w >= 10:
                        # 12px wide trunk: x0=10..21 -> rel_x 0..11
                        # Furrows at rel_x in (3, 6, 9)
                        if rel_x in (3, 6, 9):
                            c = mid[1] if rel_x >= 6 else mid[2]
                        elif rel_x in (1, 2):
                            c = mid[6] if y < y_top + 18 else mid[5]
                        elif rel_x in (4, 5):
                            c = mid[5] if rel_x == 4 else mid[4]
                        elif rel_x in (7, 8):
                            c = mid[4] if rel_x == 7 else mid[3]
                        else:
                            c = mid[2]
                    else:
                        # Arm column (width 6: rel_x 0..5)
                        if rel_x == 3:
                            c = mid[1] # deep furrow down arm front
                        elif rel_x in (1, 2):
                            c = mid[5] if rel_x == 1 else mid[4]
                        else:
                            c = mid[3] if rel_x == 4 else mid[2]
                    set_px(img, x, y, c)

    # 1. Draw Horizontal elbow bridges first, then vertical arms, then trunk connections
    # Left arm horizontal bridge: x=4..11, y=22..27
    for y in range(22, 28):
        for x in range(4, 12):
            if y == 22 or y == 27 or x == 4:
                set_px(img, x, y, mid[0])
            elif y == 23:
                set_px(img, x, y, mid[5])
            elif y == 24:
                set_px(img, x, y, mid[4])
            elif y == 25:
                set_px(img, x, y, mid[2])
            else:
                set_px(img, x, y, mid[1])

    # Right arm horizontal bridge (lower): x=20..27, y=29..34
    for y in range(29, 35):
        for x in range(20, 28):
            if y == 29 or y == 34 or x == 27:
                set_px(img, x, y, mid[0])
            elif y == 30:
                set_px(img, x, y, mid[4])
            elif y == 31:
                set_px(img, x, y, mid[3])
            elif y == 32:
                set_px(img, x, y, mid[2])
            else:
                set_px(img, x, y, mid[1])

    # Draw Main Trunk (x=10..21, y=6..44)
    draw_cactus_column(10, 21, 6, 44, has_furrows=True)

    # Draw Left Blunt Elbow Arm (x=3..8, y=12..26) - Higher arm
    draw_cactus_column(3, 8, 12, 26, has_furrows=False)
    # Seamless elbow bend merge on left arm
    for y in range(23, 27):
        for x in range(8, 11):
            if y == 23:
                set_px(img, x, y, mid[5] if x < 10 else mid[0])
            elif y == 24:
                set_px(img, x, y, mid[4])
            elif y == 25:
                set_px(img, x, y, mid[3])
            elif y == 26:
                set_px(img, x, y, mid[1])
    set_px(img, 9, 22, mid[0])
    set_px(img, 9, 27, mid[0])

    # Draw Right Blunt Elbow Arm (x=23..28, y=19..33) - Lower arm
    draw_cactus_column(23, 28, 19, 33, has_furrows=False)
    # Seamless elbow bend merge on right arm
    for y in range(30, 34):
        for x in range(21, 24):
            if y == 30:
                set_px(img, x, y, mid[4] if x > 21 else mid[0])
            elif y == 31:
                set_px(img, x, y, mid[3])
            elif y == 32:
                set_px(img, x, y, mid[2])
            elif y == 33:
                set_px(img, x, y, mid[1])
    set_px(img, 22, 29, mid[0])
    set_px(img, 22, 34, mid[0])

    # Enhance 3/4 Top Crown Plane of Main Trunk & Arms + Spine dots along ridges
    for y in range(13, 42, 4):
        set_px(img, 11, y, mid[7])
        set_px(img, 14, y + 1, mid[6])
        set_px(img, 17, y, mid[5])
        if 15 <= y <= 23:
            set_px(img, 4, y, mid[6])
        if 22 <= y <= 30:
            set_px(img, 24, y, mid[5])

    # Red blossom perched on the main crown (x=12..19, y=2..8) in 3/4 top-down cup view
    blossom_pixels = [
        # Outer dark red outline (red[0])
        (14, 2, red[0]), (15, 2, red[0]), (16, 2, red[0]), (17, 2, red[0]),
        (12, 3, red[0]), (13, 3, red[4]), (14, 3, red[5]), (15, 3, red[4]), (16, 3, red[4]), (17, 3, red[3]), (18, 3, red[0]),
        (11, 4, red[0]), (12, 4, red[4]), (13, 4, red[5]), (14, 4, yel[4]), (15, 4, yel[5]), (16, 4, yel[3]), (17, 4, red[3]), (18, 4, red[2]), (19, 4, red[0]),
        (11, 5, red[0]), (12, 5, red[3]), (13, 5, red[4]), (14, 5, yel[3]), (15, 5, yel[4]), (16, 5, red[3]), (17, 5, red[4]), (18, 5, red[2]), (19, 5, red[0]),
        (12, 6, red[0]), (13, 6, red[2]), (14, 6, red[3]), (15, 6, red[3]), (16, 6, red[2]), (17, 6, red[1]), (18, 6, red[0]),
        (13, 7, red[0]), (14, 7, red[1]), (15, 7, red[2]), (16, 7, red[1]), (17, 7, red[0]),
    ]
    for px, py, col in blossom_pixels:
        set_px(img, px, py, col)

    return img


def draw_buried_ammonite():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = PAL["soil"]
    wood = PAL["wood"]
    cream = PAL["cream"]

    # Contact shadow under low shale mound (y=13..15, x=1..30)
    for x in range(2, 30):
        set_px(img, x, 14, wood[0])
    for x in range(4, 28):
        set_px(img, x, 15, wood[0])

    # Background / left-side low brown shale bed (3/4 top-down layered stone tables)
    # Left & back shale outcrop: x=1..14, y=6..14; plus right side low rubble x=24..30, y=9..14
    shale_mask = set()
    for y in range(6, 15):
        for x in range(1, 31):
            # Mound contour around the protruding ammonite
            if 6 <= y <= 7 and 4 <= x <= 14:
                shale_mask.add((x, y))
            elif y == 8 and (3 <= x <= 15 or 24 <= x <= 27):
                shale_mask.add((x, y))
            elif y == 9 and (2 <= x <= 16 or 23 <= x <= 29):
                shale_mask.add((x, y))
            elif 10 <= y <= 13 and (1 <= x <= 30):
                shale_mask.add((x, y))
            elif y == 14 and (3 <= x <= 28):
                shale_mask.add((x, y))

    for (x, y) in shale_mask:
        is_edge = any((nx, ny) not in shale_mask for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)))
        if is_edge:
            set_px(img, x, y, soil[0])
        else:
            # 3/4 Top plane of shale strata (y <= 9) vs stepped front cliff layers (y >= 10)
            if y <= 8:
                col = soil[5] if x < 10 else soil[4]
            elif y == 9:
                col = soil[4] if (x + y) % 3 != 0 else soil[3]
            elif y == 10:
                # Dark horizontal bedding crack in shale
                col = soil[1] if x % 4 != 0 else soil[2]
            elif y == 11:
                col = soil[3] if x < 12 else soil[2]
            elif y == 12:
                col = soil[1]
            else:
                col = soil[0] if y == 14 else soil[1]
            set_px(img, x, y, col)

    # Protruding Chalky Ammonite (x=8..25, y=1..13) tilted in 3/4 view:
    # - Broad scalloped upper/top rim plane clearly visible along top & top-left (y=1..6)
    # - Broad cream spiral exposed on the near front-right face (y=4..13, x=10..24)
    acx, acy = 16.5, 7.5
    rx, ry = 8.2, 6.2
    ammo_mask = set()
    for y in range(1, 15):
        for x in range(7, 26):
            dx = x - acx
            dy = y - acy
            angle = math.atan2(dy, dx)
            dist = math.hypot(dx / rx, dy / ry)
            # Scalloped upper rim ripples
            scallop = 0.08 * math.cos(angle * 9.0) if dy < 1.5 else 0.03 * math.cos(angle * 7.0)
            if dist <= 1.0 + scallop and y <= 13:
                # Bottom-left is partially tucked into the foreground shale lip at y=11..13, x=7..12
                if not (y >= 11 and x <= 11 and (x + y) < 22):
                    ammo_mask.add((x, y))

    for (x, y) in ammo_mask:
        is_edge = any((nx, ny) not in ammo_mask for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)))
        if is_edge:
            # Outline with darkest cream ramp shade cream[0]
            set_px(img, x, y, cream[0])
        else:
            dx = x - acx
            dy = y - acy
            # Upper rim / 3/4 top thickness plane (ribbed, scalloped chalky rim on top)
            dist_from_top_edge = 0
            for ty in range(1, y + 1):
                if (x, y - ty) not in ammo_mask:
                    dist_from_top_edge = ty
                    break
            if y <= 6 and dist_from_top_edge <= 3:
                # Scalloped upper rim: alternating high chalky ridges (cream[6]/cream[5]) andrib notches (cream[2])
                rib_phase = (x + (y // 2)) % 3
                if rib_phase == 0:
                    col = cream[2] if x > 18 else cream[3]
                elif rib_phase == 1:
                    col = cream[6] if x < 18 else cream[5]
                else:
                    col = cream[5] if x < 18 else cream[4]
                set_px(img, x, y, col)
            else:
                # Near face exposing the broad cream spiral
                set_px(img, x, y, cream[4] if dx < 1.5 else cream[3])

    # Explicit Pixel-Art Logarithmic/Archimedean Spiral + Chamber Ribs on the near face (center at 16, 8)
    # Draw outer whorl border separating the 3/4 top rim from the near vertical spiral face
    rim_divider = [
        (10, 6), (11, 5), (12, 4), (13, 4), (14, 4), (15, 4),
        (16, 4), (17, 4), (18, 4), (19, 5), (20, 5), (21, 6), (22, 7)
    ]
    for px, py in rim_divider:
        if (px, py) in ammo_mask:
            set_px(img, px, py, cream[1])
            if (px, py + 1) in ammo_mask:
                set_px(img, px, py + 1, cream[5])

    # Draw inner coiled spiral suture (dark groove cream[0]/cream[1] + bright cream[6]/cream[5] highlight whorl)
    spiral_dark = [
        # Outer turn sweeping from bottom-right around top-inner to center (16, 8)
        (21, 10), (20, 11), (19, 11), (18, 12), (17, 12), (16, 12), (15, 12), (14, 11),
        (13, 10), (12, 9), (12, 8), (13, 7), (14, 6), (15, 6), (16, 6), (17, 6),
        (18, 7), (19, 8), (19, 9), (18, 10), (17, 10), (16, 10), (15, 9), (15, 8), (16, 8)
    ]
    for i, (px, py) in enumerate(spiral_dark):
        if (px, py) in ammo_mask:
            set_px(img, px, py, cream[0] if i > 14 else cream[1])

    spiral_bright = [
        # Broad cream whorl band inside the spiral
        (21, 8), (21, 9), (20, 10), (19, 10), (18, 11), (17, 11), (16, 11), (15, 11),
        (14, 10), (13, 9), (13, 8), (14, 7), (15, 7), (16, 7), (17, 7), (18, 8), (18, 9), (17, 9)
    ]
    for px, py in spiral_bright:
        if (px, py) in ammo_mask:
            set_px(img, px, py, cream[6] if px <= 16 else cream[5])

    # Radial chamber ribs across the outer whorl of the near face & scalloped top rim notches
    scallop_notches = [(11, 3), (14, 2), (17, 2), (20, 3), (22, 5)]
    for nx, ny in scallop_notches:
        if (nx, ny) in ammo_mask:
            set_px(img, nx, ny, cream[1])
        if (nx - 1, ny) in ammo_mask and ny > 1:
            set_px(img, nx - 1, ny, cream[6])

    # Foreground overlapping brown shale lip at bottom-left & bottom-right embedding the ammonite sideways
    embed_shale = [
        (7, 10, soil[4]), (8, 10, soil[4]), (9, 10, soil[3]),
        (7, 11, soil[2]), (8, 11, soil[3]), (9, 11, soil[4]), (10, 11, soil[3]), (11, 11, soil[1]),
        (7, 12, soil[1]), (8, 12, soil[2]), (9, 12, soil[2]), (10, 12, soil[3]), (11, 12, soil[2]), (12, 12, soil[1]), (13, 12, soil[0]),
        (8, 13, soil[0]), (9, 13, soil[1]), (10, 13, soil[1]), (11, 13, soil[1]), (12, 13, soil[0]),
        (22, 12, soil[1]), (23, 12, soil[3]), (24, 12, soil[2]),
        (21, 13, soil[0]), (22, 13, soil[1]), (23, 13, soil[1]), (24, 13, soil[1])
    ]
    for px, py, col in embed_shale:
        set_px(img, px, py, col)

    return img


def verify_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in palette in {path}")
    img.save(path, "PNG")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fan-palm": (draw_fan_palm(), (32, 32)),
        "fa-saguaro": (draw_saguaro(), (32, 48)),
        "fa-buried-ammonite": (draw_buried_ammonite(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"Size mismatch for {sprite_id}: got {img.size}, expected {expected_size}")
        verify_and_save(img, os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()