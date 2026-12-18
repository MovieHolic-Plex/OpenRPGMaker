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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for cols in PALETTE.values() for rgba in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, col)


def draw_floret_crown(img, cx, cy, rx, ry, bumps, ramp, stalk_ramp=None):
    """Draws a multi-lobed broccoli crown with floret texture and top-left lighting."""
    w, h = img.size
    mask = [[False] * w for _ in range(h)]

    # Base dome + organic sub-lobes
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True
            for bx, by, brx, bry in bumps:
                bdx = (x - bx) / brx
                bdy = (y - by) / bry
                if bdx * bdx + bdy * bdy <= 1.0:
                    mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            # Check edge outline
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break

            if is_edge:
                # Slightly lighter outline on top-left rim, darkest on bottom-right
                if y < cy - ry * 0.35 and x < cx:
                    put_px(img, x, y, ramp[1])
                else:
                    put_px(img, x, y, ramp[0])
                continue

            # Lighting vector from top-left (-0.65, -0.75)
            nx_val = (x - cx) / max(1.0, rx)
            ny_val = (y - cy) / max(1.0, ry)
            light = -0.60 * nx_val - 0.78 * ny_val

            # Add bumpy floret cluster modulation
            cluster = ((x * 3 + y * 5) % 7) - 3
            micro = ((x + y) % 2) * 0.14
            val = light + cluster * 0.06 + micro

            if val > 0.52:
                col = ramp[5]
            elif val > 0.22:
                col = ramp[4]
            elif val > -0.10:
                col = ramp[3]
            elif val > -0.42:
                col = ramp[2]
            else:
                col = ramp[1]

            put_px(img, x, y, col)

    # Extra hand-placed floret bead highlights & crevices for crisp 1x readability
    for bx, by, brx, bry in bumps:
        hx = int(round(bx - brx * 0.3))
        hy = int(round(by - bry * 0.3))
        if 0 <= hx < w and 0 <= hy < h and mask[hy][hx]:
            put_px(img, hx, hy, ramp[5])
            if hx + 1 < w and mask[hy][hx + 1]:
                put_px(img, hx + 1, hy, ramp[4])
        # Crevice under lobe
        sx = int(round(bx + brx * 0.25))
        sy = int(round(by + bry * 0.55))
        if 0 <= sx < w and 0 <= sy < h and mask[sy][sx]:
            put_px(img, sx, sy, ramp[1])


def make_broccoli_crown_crate():
    """32x32 px: Three large broccoli crowns at staggered heights in a low slatted crate,
    thick pale-green stalks visible through the open front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]
    midori = PALETTE["midori"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft contact shadow on ground (opaque dark asphalt shades)
    fill_rect(img, 3, 29, 28, 30, asphalt[1])
    fill_rect(img, 2, 28, 29, 29, asphalt[0])
    put_px(img, 2, 30, asphalt[1])
    put_px(img, 29, 30, asphalt[1])

    # 2. Crate back rim & dark interior cavity (3/4 top-down box)
    # Back inner rim y=14..16, x=3..28
    fill_rect(img, 3, 14, 28, 14, wood[0])
    fill_rect(img, 4, 15, 27, 15, cedar[3])
    # Side upper rails receding in 3/4 view (y=15..19)
    for dy, y in enumerate(range(15, 20)):
        put_px(img, 2, y, wood[0])
        put_px(img, 3, y, cedar[4] if dy < 3 else cedar[3])
        put_px(img, 4, y, wood[1])
        put_px(img, 27, y, wood[1])
        put_px(img, 28, y, cedar[2])
        put_px(img, 29, y, wood[0])

    # Deep crate interior background (visible behind broccoli & through open front)
    fill_rect(img, 4, 16, 27, 27, wood[1])
    fill_rect(img, 5, 16, 26, 18, wood[0])

    # Crate slatted floor inside open front (y=25..27)
    fill_rect(img, 5, 26, 26, 27, wood[2])
    for sx in range(6, 26, 4):
        put_px(img, sx, 26, wood[1])

    # 3. Back-right broccoli crown (highest, staggered at top-right: center ~20, 9)
    # Stalk going down behind front right
    for y in range(13, 25):
        put_px(img, 18, y, moss[1])
        put_px(img, 19, y, moss[3])
        put_px(img, 20, y, moss[4])
        put_px(img, 21, y, moss[3])
        put_px(img, 22, y, moss[2])
        put_px(img, 23, y, midori[1])

    bumps_high = [
        (17, 6, 4.2, 3.5),
        (22, 6, 4.5, 3.6),
        (15, 9, 3.8, 3.5),
        (25, 9, 3.8, 3.5),
        (20, 4, 4.2, 2.8),
        (20, 11, 5.2, 3.2),
    ]
    draw_floret_crown(img, 20, 8, 7.2, 5.4, bumps_high, fol)

    # 4. Mid-left broccoli crown (medium height, left side: center ~10, 11)
    # Thick pale-green stalk extending down to crate floor (visible through open front!)
    for y in range(15, 27):
        w_off = 1 if y < 20 else 0
        put_px(img, 6 - w_off, y, midori[1])
        put_px(img, 7 - w_off, y, moss[3])
        put_px(img, 8, y, moss[5] if y % 2 == 0 else moss[4])
        put_px(img, 9, y, moss[5])
        put_px(img, 10, y, moss[4])
        put_px(img, 11, y, moss[3])
        put_px(img, 12, y, midori[2])
        put_px(img, 13, y, midori[0])
    # Branching ribs up into left crown
    put_px(img, 7, 16, moss[4])
    put_px(img, 11, 16, moss[3])
    # Cut pale stalk base highlight
    fill_rect(img, 8, 26, 11, 26, midori[6])

    bumps_left = [
        (7, 9, 4.0, 3.4),
        (12, 8, 4.2, 3.4),
        (5, 12, 3.6, 3.2),
        (14, 12, 3.8, 3.2),
        (9, 7, 4.0, 2.8),
        (9, 14, 5.0, 2.8),
    ]
    draw_floret_crown(img, 9.5, 11, 6.8, 4.8, bumps_left, fol)

    # 5. Front-center/right lower broccoli crown (lowest staggered height: center ~18, 15)
    # Thick pale-green stalk clearly visible through the open front center-right
    for y in range(18, 27):
        put_px(img, 15, y, midori[0])
        put_px(img, 16, y, moss[4])
        put_px(img, 17, y, midori[7] if y < 24 else moss[5])
        put_px(img, 18, y, moss[5])
        put_px(img, 19, y, moss[4])
        put_px(img, 20, y, moss[3])
        put_px(img, 21, y, midori[2])
        put_px(img, 22, y, midori[0])
    # Third thick pale stalk peeking on far right (x=23..25) from the tall crown
    for y in range(18, 27):
        put_px(img, 22, y, midori[1])
        put_px(img, 23, y, moss[4])
        put_px(img, 24, y, moss[3])
        put_px(img, 25, y, midori[2])

    # Branching stalk forks under front crown
    put_px(img, 16, 19, moss[5])
    put_px(img, 20, 19, moss[3])
    fill_rect(img, 17, 26, 20, 26, midori[6])

    bumps_front = [
        (15, 13, 3.8, 3.2),
        (21, 13, 4.0, 3.2),
        (13, 16, 3.4, 2.8),
        (23, 16, 3.5, 2.8),
        (18, 11.5, 4.2, 2.8),
        (18, 17, 4.8, 2.6),
    ]
    draw_floret_crown(img, 18, 14.5, 6.5, 4.3, bumps_front, fol)

    # Add extra bright floret clusters on top-left of each crown for unmistakable separation
    for px, py in [(17, 4), (18, 5), (21, 5), (7, 8), (8, 9), (15, 12), (16, 13)]:
        put_px(img, px, py, fol[6])
    # Deep shadow crease separating the three crowns
    for px, py in [(14, 10), (15, 10), (13, 13), (14, 12), (21, 11), (22, 11), (23, 12)]:
        put_px(img, px, py, fol[0])

    # 6. Low Slatted Crate Front & Corner Posts (open front display window!)
    # Left & Right sturdy corner posts (x=2..5 and x=26..29, y=18..28)
    # Left post
    fill_rect(img, 2, 18, 5, 28, wood[0])
    fill_rect(img, 3, 18, 4, 19, cedar[5])  # Post top plane
    fill_rect(img, 3, 20, 3, 27, cedar[4])  # Post lit left front
    fill_rect(img, 4, 20, 4, 27, cedar[3])  # Post mid front
    # Horizontal slat joint lines on left post
    put_px(img, 3, 23, wood[2])
    put_px(img, 4, 23, wood[2])

    # Right post
    fill_rect(img, 26, 18, 29, 28, wood[0])
    fill_rect(img, 27, 18, 28, 19, cedar[4])  # Post top plane
    fill_rect(img, 27, 20, 27, 27, cedar[3])  # Post front
    fill_rect(img, 28, 20, 28, 27, cedar[1])  # Post shaded right
    put_px(img, 27, 23, wood[2])
    put_px(img, 28, 23, wood[2])

    # Low open-front crate design:
    # Bottom front slat across full width (y=26..28) + short retaining side slats (x=5..8 and x=23..26 at y=22..24)
    # leaving wide open front display window (x=8..23, y=18..26) so thick pale-green stalks show clearly!
    # Bottom continuous front board (y=26..28)
    fill_rect(img, 5, 26, 26, 26, wood[0])
    fill_rect(img, 5, 27, 26, 27, cedar[3])
    for x in range(6, 18):
        put_px(img, x, 27, cedar[4])
    fill_rect(img, 5, 28, 26, 28, wood[0])

    # Mid-height partial side slats flanking the open front cut-out (x=5..8 and x=23..26, y=21..23)
    # Left partial slat
    fill_rect(img, 5, 21, 8, 23, wood[0])
    fill_rect(img, 5, 21, 7, 21, cedar[5])
    fill_rect(img, 5, 22, 7, 22, cedar[3])
    # Right partial slat
    fill_rect(img, 23, 21, 26, 23, wood[0])
    fill_rect(img, 24, 21, 26, 21, cedar[4])
    fill_rect(img, 24, 22, 26, 22, cedar[2])

    # Iron/darkwood nail heads on crate posts
    put_px(img, 4, 22, wood[1])
    put_px(img, 4, 27, wood[1])
    put_px(img, 27, 22, wood[0])
    put_px(img, 27, 27, wood[0])

    return img


def draw_bell_pepper(img, cx, cy, tilt_dir, red_ramp, green_ramp):
    """Draws a chunky 3/4 top-down red bell pepper with 3-4 plump lobed shoulders and green calyx/stem."""
    # Draw three chunky vertical-ish lobes + back shoulder lobe
    # Left lobe, Back-top lobe, Right lobe, Front-center lobe
    lobes = [
        (cx - 3.0, cy + 0.2, 3.2, 4.2),   # Left lobe
        (cx + 3.0, cy + 0.3, 3.2, 4.2),   # Right lobe
        (cx + 0.0, cy - 1.2, 3.8, 3.3),   # Back/top shoulder lobe
        (cx - 0.2, cy + 0.8, 3.3, 4.3),   # Front center lobe
    ]

    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            for lx, ly, lrx, lry in lobes:
                dx = (x - lx) / lrx
                dy = (y - ly) / lry
                if dx * dx + dy * dy <= 1.0:
                    mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                if y < cy - 2 and x <= cx:
                    put_px(img, x, y, red_ramp[1])
                else:
                    put_px(img, x, y, red_ramp[0])
                continue

            # Lighting across individual lobes so the segmented shoulders read clearly
            dx_c = x - cx
            dy_c = y - cy

            # Lobe crease grooves between left, center, and right lobes
            in_left_crease = abs(dx_c + 1.8) < 0.7 and dy_c > -2.0
            in_right_crease = abs(dx_c - 1.8) < 0.7 and dy_c > -2.0

            light = -0.22 * dx_c - 0.30 * dy_c
            if in_left_crease or in_right_crease:
                light -= 0.75

            if light > 0.65:
                col = red_ramp[4]
            elif light > 0.15:
                col = red_ramp[3]
            elif light > -0.45:
                col = red_ramp[2]
            else:
                col = red_ramp[1]
            put_px(img, x, y, col)

    # Glossy specular highlights on the plump top-left shoulders of the lobes
    icx, icy = int(round(cx)), int(round(cy))
    put_px(img, icx - 4, icy - 2, red_ramp[5])
    put_px(img, icx - 3, icy - 2, red_ramp[5])
    put_px(img, icx - 4, icy - 1, red_ramp[4])
    put_px(img, icx - 1, icy - 1, red_ramp[5])
    put_px(img, icx, icy - 1, red_ramp[4])
    put_px(img, icx + 2, icy - 2, red_ramp[4])

    # Deep crease pocket at top center where stem sits
    fill_rect(img, icx - 1, icy - 3, icx + 1, icy - 2, red_ramp[1])

    # Curled green calyx & thick stem emerging from the dimpled crown
    put_px(img, icx - 1, icy - 2, green_ramp[1])
    put_px(img, icx + 1, icy - 2, green_ramp[1])
    put_px(img, icx, icy - 2, green_ramp[2])
    put_px(img, icx, icy - 3, green_ramp[3])
    put_px(img, icx + tilt_dir, icy - 4, green_ramp[4])
    put_px(img, icx + tilt_dir, icy - 3, green_ramp[2])
    # Stem outline pixels (darkest green)
    if img.getpixel((icx - 1, icy - 3))[3] == 0:
        put_px(img, icx - 1, icy - 3, green_ramp[0])
    put_px(img, icx + tilt_dir + (1 if tilt_dir >= 0 else -1), icy - 4, green_ramp[0])
    if icy - 5 >= 0:
        put_px(img, icx + tilt_dir, icy - 5, green_ramp[0])


def make_pepper_ladle_basket():
    """32x16 px: Low scoop-shaped wicker basket holding two chunky red bell peppers
    with lobed shoulders above the lip and a thick woven grip projecting to one side."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = PALETTE["straw"]
    cedar = PALETTE["cedar"]
    wood = PALETTE["wood"]
    red = PALETTE["red"]
    fol = PALETTE["foliage"]
    asphalt = PALETTE["asphalt"]

    # 1. Ground contact shadow under basket bowl & projecting handle shadow
    fill_ellipse(img, 12.5, 14.2, 10.5, 1.4, asphalt[1])
    fill_ellipse(img, 12.5, 14.0, 9.0, 1.0, asphalt[0])
    # Slight shadow under the projecting handle on right
    fill_rect(img, 22, 13, 28, 14, asphalt[1])

    # 2. Scoop-shaped wicker basket back rim (3/4 top-down oval opening: x=2..23, y=5..11)
    # Scoop flares slightly wider/lower on the left mouth and gathers toward the right handle neck
    for x in range(2, 24):
        # Back lip curve: higher on right neck, slightly scooped on left
        t = (x - 2) / 21.0
        back_y = int(round(6.2 - 1.2 * math.sin(math.pi * t) - 0.5 * t))
        put_px(img, x, back_y, wood[0])
        put_px(img, x, back_y + 1, straw[4] if x < 16 else straw[3])
        # Dark interior visible inside scoop
        for iy in range(back_y + 2, 11):
            put_px(img, x, iy, wood[2] if (x + iy) % 2 == 0 else cedar[1])

    # 3. Two chunky red bell peppers nestled inside, lobed shoulders rising well above lip (y=1..10)
    # Left bell pepper (centered at x=8, y=6, tilting slightly left)
    draw_bell_pepper(img, 8.0, 6.2, -1, red, fol)
    # Right bell pepper (centered at x=16, y=6, overlapping slightly, tilting slightly right)
    draw_bell_pepper(img, 16.0, 6.0, 1, red, fol)

    # Reinforce deep separation crease where right pepper overlaps left pepper
    for py in range(3, 10):
        if img.getpixel((12, py))[3] == 255:
            put_px(img, 12, py, red[0] if py > 5 else red[1])

    # 4. Thick woven ladle grip / handle projecting to the right side (x=22..30, y=6..11)
    # Connects solidly at neck x=21..23, projects out to x=30 with rounded end & woven texture
    for x in range(21, 31):
        # Slight upward ergonomic ladle angle
        hy_top = 7 if x < 25 else 6
        hy_bot = 11 if x < 26 else 10
        if x == 30:
            hy_top, hy_bot = 7, 9
        for y in range(hy_top, hy_bot + 1):
            if y == hy_top or y == hy_bot or x == 30:
                put_px(img, x, y, wood[0])
            elif y == hy_top + 1:
                # Top plane of thick woven handle (3/4 view lit from top-left)
                col = straw[5] if (x % 2 == 0 and x < 29) else straw[4]
                put_px(img, x, y, col)
            elif y == hy_top + 2:
                col = straw[3] if (x % 2 == 1) else cedar[4]
                put_px(img, x, y, col)
            else:
                col = straw[1] if (x % 2 == 0) else cedar[2]
                put_px(img, x, y, col)

    # Binding wrap collar where thick handle joins basket rim (x=21..23, y=6..11)
    for y in range(6, 12):
        if y in (6, 11):
            put_px(img, 22, y, wood[0])
            put_px(img, 23, y, wood[0])
        elif y == 7:
            put_px(img, 22, y, straw[5])
            put_px(img, 23, y, straw[4])
        elif y in (8, 9):
            put_px(img, 22, y, cedar[4])
            put_px(img, 23, y, straw[3])
        else:
            put_px(img, 22, y, wood[2])
            put_px(img, 23, y, wood[1])

    # 5. Low scoop-shaped wicker basket front wall & braided rim (overlaps lower peppers at y=8..14)
    for x in range(1, 23):
        # Scoop profile: dips low in front-left scoop mouth (x=4..10), curves up at ends
        dx_norm = (x - 11.5) / 10.8
        # Asymmetric scoop: lower lip on left side (scoop mouth), higher toward handle on right
        scoop_dip = 0.8 if x < 11 else 0.0
        rim_y = int(round(8.8 + 1.2 * (1.0 - dx_norm * dx_norm) + scoop_dip * (1.0 - abs(x - 7) / 7.0)))
        bot_y = int(round(13.2 + 1.1 * (1.0 - dx_norm * dx_norm)))

        if x in (1, 22):
            for y in range(rim_y - 1, bot_y):
                put_px(img, x, y, wood[0])
            continue

        for y in range(rim_y, bot_y + 1):
            if y == rim_y:
                # Top edge of front braided wicker lip (dark outline separating from red peppers, or lit braid)
                put_px(img, x, y, wood[1] if x > 14 else cedar[2])
            elif y == rim_y + 1:
                # Lit braided wicker lip top plane!
                braid = (x % 3)
                if x < 15:
                    col = straw[5] if braid == 0 else (straw[4] if braid == 1 else cedar[5])
                else:
                    col = straw[4] if braid == 0 else (straw[3] if braid == 1 else cedar[4])
                put_px(img, x, y, col)
            elif y == bot_y:
                put_px(img, x, y, wood[0])
            else:
                # Woven wicker basket belly (checkerboard over-under weave shaded left-to-right)
                weave = (x + y) % 2
                if x < 9:
                    col = straw[4] if weave == 0 else cedar[4]
                elif x < 16:
                    col = straw[3] if weave == 0 else cedar[3]
                else:
                    col = straw[2] if weave == 0 else cedar[2]
                if y == bot_y - 1:
                    col = straw[1] if x > 13 else cedar[2]
                put_px(img, x, y, col)

    # Left scoop lip corner highlight & rim outline cleanup
    put_px(img, 2, 7, wood[0])
    put_px(img, 2, 8, straw[4])
    put_px(img, 3, 8, straw[5])

    return img


def make_roll_cake_board():
    """32x16 px: Large golden sponge roll lying diagonally on a low wooden board,
    with one thick slice tipped forward to show a broad red jam spiral."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    floorwood = PALETTE["floorwood"]
    orange = PALETTE["orange"]
    yellow = PALETTE["yellow"]
    cream = PALETTE["cream"]
    red = PALETTE["red"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft ground contact shadow under low wooden board
    fill_rect(img, 3, 14, 29, 14, asphalt[0])
    fill_rect(img, 2, 13, 30, 14, asphalt[1])
    fill_rect(img, 4, 14, 28, 15, asphalt[1])
    put_px(img, 1, 13, asphalt[1])
    put_px(img, 30, 13, asphalt[1])

    # 2. Low wooden serving board in strict 3/4 top-down view (NOT isometric diamond: horizontal front/back edges, slight rounded/chamfered corners)
    # Top surface: y=7..11, x=2..29; Front thickness edge: y=12..13
    # Outline around board
    fill_rect(img, 3, 7, 28, 7, wood[0])    # Back edge outline
    fill_rect(img, 2, 8, 29, 12, wood[0])   # Side bounds
    fill_rect(img, 3, 13, 28, 13, wood[0])  # Bottom front edge outline
    put_px(img, 2, 13, wood[0])
    put_px(img, 29, 13, wood[0])

    # Board top plane (y=8..11, x=3..28) with warm wood grain planks
    for y in range(8, 12):
        for x in range(3, 29):
            if y == 8:
                col = cedar[5] if x < 20 else cedar[4]
            elif y == 9:
                col = cedar[4] if (x % 7 != 0) else cedar[3]
            elif y == 10:
                col = cedar[4] if x < 14 else cedar[3]
            else:
                col = cedar[5] if x < 18 else cedar[4]  # Bright bevel highlight along front top edge
            put_px(img, x, y, col)

    # Subtle horizontal wood grain streaks on board top
    for gx in range(5, 11):
        put_px(img, gx, 9, cedar[5])
    for gx in range(21, 27):
        put_px(img, gx, 10, cedar[2])

    # Board front face thickness (y=12, x=3..28) showing low wooden slab depth
    for x in range(3, 29):
        col = wood[4] if x < 16 else wood[3]
        if x > 24:
            col = wood[2]
        put_px(img, x, 12, col)

    # Cast shadow of the cake onto the wooden board top
    fill_rect(img, 6, 10, 26, 11, wood[2])
    fill_rect(img, 5, 11, 16, 11, wood[1])

    # 3. Main large golden sponge roll lying diagonally (from back-right x=26,y=5 toward center-left x=13,y=7)
    # In 3/4 view, the cylinder runs from right-back (cx=25, cy=5.5) to left-front cut face (cx=14, cy=7.2)
    # Let's draw the baked golden-brown outer crust of the sponge log first
    for step in range(26, 12, -1):
        t = (26 - step) / 13.0  # 0.0 at back-right end -> 1.0 at front-left cut
        cx = step
        cy = 5.2 + t * 1.8
        rx = 2.6
        ry = 3.8

        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Back-right rounded end cap outline
                    if step == 26 and dx > 0.35:
                        put_px(img, x, y, floorwood[0])
                        continue
                    # Top/Bottom outline of golden crust
                    if dy < -0.76:
                        put_px(img, x, y, floorwood[1])
                    elif dy > 0.78:
                        put_px(img, x, y, floorwood[0])
                    elif dy < -0.42:
                        # Top-left golden baked highlight with slight toasted texture
                        col = orange[4] if (x + y) % 3 != 0 else orange[5]
                        put_px(img, x, y, col)
                    elif dy < 0.08:
                        col = orange[3] if (x % 4 != 0) else floorwood[4]
                        put_px(img, x, y, col)
                    elif dy < 0.50:
                        put_px(img, x, y, orange[2])
                    else:
                        put_px(img, x, y, floorwood[2])

    # Right end cap rounding & outline (x=27..28)
    for y in range(3, 9):
        if y in (3, 8):
            put_px(img, 27, y, floorwood[0])
        else:
            put_px(img, 27, y, orange[2] if y < 6 else floorwood[2])
            put_px(img, 28, y, floorwood[0])

    # Cut face of the main standing roll (facing left-forward at cx=13.5, cy=7.0)
    # Shows pale yellow-cream sponge interior + red jam swirl peeking behind the tipped slice
    cut_cx, cut_cy = 13.5, 7.0
    cut_rx, cut_ry = 2.8, 3.8
    for y in range(2, 12):
        for x in range(10, 17):
            dx = (x - cut_cx) / cut_rx
            dy = (y - cut_cy) / cut_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    # Golden crust rim around cut face
                    put_px(img, x, y, floorwood[1] if dy > 0 else orange[3])
                else:
                    # Fluffy pale sponge crumb
                    put_px(img, x, y, cream[5] if dy < 0 else cream[4])

    # Red jam spiral partially visible on the main roll's cut face (around x=13..15, y=5..9)
    put_px(img, 14, 5, red[2])
    put_px(img, 13, 6, red[3])
    put_px(img, 13, 7, red[2])
    put_px(img, 14, 8, red[1])
    put_px(img, 15, 7, red[2])

    # 4. Thick cut slice tipped forward on the left side of the board (x=4..13, y=5..12)
    # Because it is tipped forward onto the board in 3/4 view:
    # - Its broad flat cut face points upward and forward (clearly displaying a bold red jam spiral!)
    # - Its thick golden crust rim wraps around the bottom-front and sides (2-3 px thick slice)

    slice_cx, slice_cy = 8.5, 7.8
    slice_rx, slice_ry = 4.6, 3.2

    # First draw the thick bottom/side golden crust wall of the tipped slice (shifted down by +1..+2 px for thickness)
    for thick_dy in (2, 1):
        for y in range(4, 13):
            for x in range(3, 15):
                dx = (x - slice_cx) / slice_rx
                dy = (y - (slice_cy + thick_dy)) / slice_ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.05:
                    if d2 > 0.78 or thick_dy == 2:
                        put_px(img, x, y, floorwood[0])
                    else:
                        # Golden crust rim thickness on front/bottom of tipped slice
                        if x < 7:
                            put_px(img, x, y, orange[3])
                        elif x < 11:
                            put_px(img, x, y, orange[2])
                        else:
                            put_px(img, x, y, floorwood[2])

    # Now draw the tipped-forward top cut face of the slice (centered at 8.5, 7.6, rx=4.5, ry=3.1)
    for y in range(4, 12):
        for x in range(3, 14):
            dx = (x - slice_cx) / 4.5
            dy = (y - 7.5) / 3.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    # Baked golden crust ring framing the sponge face
                    if dy < -0.2:
                        put_px(img, x, y, orange[3])
                    elif dx < 0:
                        put_px(img, x, y, orange[2])
                    else:
                        put_px(img, x, y, floorwood[1])
                else:
                    # Fluffy golden-cream sponge cake interior with crumb texture
                    crumb = (x * 3 + y * 5) % 4
                    if dy < -0.2 and dx < 0.3:
                        col = cream[6] if crumb != 0 else yellow[5]
                    elif dy < 0.3:
                        col = yellow[5] if crumb % 2 == 0 else cream[5]
                    else:
                        col = cream[4] if crumb != 0 else yellow[4]
                    put_px(img, x, y, col)

    # Outer outline of the tipped slice's top/left edge so it pops cleanly
    for x in range(4, 13):
        for y in range(4, 11):
            dx = (x - slice_cx) / 4.5
            dy = (y - 7.5) / 3.1
            d2 = dx * dx + dy * dy
            if 0.85 < d2 <= 1.15 and y <= 7:
                if img.getpixel((x, y))[3] == 0 or y == 4:
                    put_px(img, x, y, floorwood[1] if x < 9 else floorwood[0])

    # Broad, unmistakable red jam spiral coiled across the tipped slice's face!
    # Outer jam coil -> inner jam curl around center (8.5, 7.5)
    jam_outer = [
        (6, 7, red[2]),
        (6, 6, red[3]),
        (7, 6, red[3]),
        (8, 6, red[4]),  # Glossy jam highlight
        (9, 6, red[3]),
        (10, 6, red[2]),
        (11, 7, red[2]),
        (11, 8, red[1]),
        (10, 9, red[1]),
        (9, 9, red[2]),
        (8, 9, red[2]),
        (7, 8, red[3]),
        # Inner curl of spiral
        (8, 7, red[2]),
        (9, 7, red[4]),  # Bright jam sheen in center
        (9, 8, red[1]),
    ]
    # Keep pale golden sponge channel clearly visible between outer loop and center curl:
    # Ensure (7,7), (8,8), (10,7), (10,8) are bright sponge pixels so the spiral reads cleanly at 1x!
    for jx, jy, jcol in jam_outer:
        put_px(img, jx, jy, jcol)

    put_px(img, 7, 7, yellow[5])
    put_px(img, 8, 8, cream[5])
    put_px(img, 10, 7, cream[5])
    put_px(img, 10, 8, cream[4])

    # Crisp shadow tuck where tipped slice leans against/in front of the main sponge roll (x=12..13)
    put_px(img, 13, 8, floorwood[0])
    put_px(img, 13, 9, floorwood[0])
    put_px(img, 12, 10, floorwood[0])

    # Powdered sugar / bright golden crust highlight specks along top-left ridge of main roll
    for hx, hy in [(16, 4), (18, 4), (20, 3), (22, 3), (24, 2)]:
        if img.getpixel((hx, hy))[3] == 255:
            put_px(img, hx, hy, orange[5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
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
        ("fa-market-broccoli-crown-crate", (32, 32), make_broccoli_crown_crate()),
        ("fa-market-pepper-ladle-basket", (32, 16), make_pepper_ladle_basket()),
        ("fa-market-roll-cake-board", (32, 16), make_roll_cake_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()