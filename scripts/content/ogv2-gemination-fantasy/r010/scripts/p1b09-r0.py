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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PALETTE = {}
VALID_RGB = set()
for ramp_name, hex_list in PALETTE_RAW.items():
    PALETTE[ramp_name] = [hex_to_rgba(c) for c in hex_list]
    for c in hex_list:
        rgba = hex_to_rgba(c)
        VALID_RGB.add(rgba[:3])


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)


def draw_hline(img, x0, x1, y, color):
    if 0 <= y < img.height:
        for x in range(max(0, min(x0, x1)), min(img.width, max(x0, x1) + 1)):
            img.putpixel((x, y), color)


def draw_vline(img, x, y0, y1, color):
    if 0 <= x < img.width:
        for y in range(max(0, min(y0, y1)), min(img.height, max(y0, y1) + 1)):
            img.putpixel((x, y), color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if val <= 1.0:
                    put_px(img, x, y, color)


def verify_sprite(img, sprite_id, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: Image mode is {img.mode}, expected RGBA")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: Size is {img.size}, expected {(expected_w, expected_h)}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_walking_grimoire():
    """
    id: fa-walking-grimoire (32x16 px)
    A closed indigo book stands on four stubby brass bird feet,
    with a crescent clasp on its top cover and a thick ivory page block facing forward.
    3/4 top-down view: top plane ~38% of book height, thick ivory page block facing forward.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    navy = PALETTE["navy"]      # 0..5 indigo cover
    cream = PALETTE["cream"]    # 0..6 ivory page block
    yellow = PALETTE["yellow"]  # 0..5 brass feet & crescent clasp
    asphalt = PALETTE["asphalt"]
    ink = PALETTE["ink"]

    # 1. Soft opaque contact shadow on ground (y=13..15)
    fill_ellipse(img, 15.5, 14.0, 12.5, 1.6, asphalt[1])
    fill_ellipse(img, 15.5, 14.0, 10.0, 1.1, ink[0])

    # 2. Back two stubby brass bird feet (peeking out slightly wider/higher, y=11..13)
    # Back-left foot (x=4..6, y=11..13)
    put_px(img, 5, 11, yellow[0])
    put_px(img, 6, 11, yellow[2])
    put_px(img, 4, 12, yellow[0])
    put_px(img, 5, 12, yellow[2])
    put_px(img, 6, 12, yellow[1])
    put_px(img, 3, 13, yellow[0])
    put_px(img, 4, 13, yellow[3])
    put_px(img, 5, 13, yellow[0])

    # Back-right foot (x=25..28, y=11..13)
    put_px(img, 25, 11, yellow[1])
    put_px(img, 26, 11, yellow[0])
    put_px(img, 25, 12, yellow[1])
    put_px(img, 26, 12, yellow[2])
    put_px(img, 27, 12, yellow[0])
    put_px(img, 26, 13, yellow[0])
    put_px(img, 27, 13, yellow[2])
    put_px(img, 28, 13, yellow[0])

    # 3. Bottom indigo book cover lip (y=11..12, x=4..27)
    draw_hline(img, 5, 26, 12, navy[0])
    draw_hline(img, 4, 27, 11, navy[1])
    put_px(img, 4, 11, navy[0])
    put_px(img, 27, 11, navy[0])
    draw_hline(img, 6, 18, 11, navy[2])
    # Brass corner guards on bottom cover
    put_px(img, 26, 11, yellow[2])
    put_px(img, 27, 11, yellow[0])

    # 4. Thick ivory page block facing forward (y=7..10, x=6..26) + Left Spine (x=3..6)
    # Spine rounded left side (3/4 perspective slight tilt: top shifts slightly left/up)
    # Top cover spans y=1..6, Front page block spans y=7..10, Bottom cover y=11..12
    # Book height = 12px (y=1..12). Top cover y=1..5 (5px = 41% height), front face y=6..12 (7px).

    # Fill page block front face (x=6..26, y=7..10)
    fill_rect(img, 6, 7, 26, 10, cream[5])
    # Top shadow right under overhanging upper cover (y=7)
    draw_hline(img, 6, 26, 7, cream[2])
    draw_hline(img, 21, 26, 7, cream[1])
    # Horizontal page strata & texture
    draw_hline(img, 7, 25, 8, cream[6])   # bright top-left lit page ridge
    draw_hline(img, 20, 25, 8, cream[4])  # right side falloff
    draw_hline(img, 7, 25, 9, cream[3])   # page groove line
    draw_hline(img, 10, 14, 9, cream[4])  # subtle break in groove
    draw_hline(img, 7, 25, 10, cream[5])  # lower lit page bundle
    draw_hline(img, 19, 25, 10, cream[3]) # right side shading
    # Vertical page riffle notches & right page-block edge outline
    put_px(img, 12, 8, cream[4])
    put_px(img, 17, 10, cream[3])
    put_px(img, 23, 8, cream[3])
    put_px(img, 23, 9, cream[2])
    draw_vline(img, 26, 7, 10, cream[0])  # page block dark outline on right
    draw_vline(img, 25, 8, 10, cream[2])

    # 5. Rounded Indigo Spine on left side (x=3..6, y=2..11)
    # Connects upper cover and lower cover cleanly in 3/4 perspective
    fill_rect(img, 4, 3, 6, 10, navy[2])
    draw_vline(img, 3, 4, 10, navy[0])    # outer left spine outline
    put_px(img, 4, 2, navy[0])
    put_px(img, 4, 11, navy[0])
    draw_vline(img, 4, 4, 9, navy[4])     # top-left light catching rounded spine
    put_px(img, 4, 4, navy[5])
    draw_vline(img, 5, 5, 10, navy[3])
    draw_vline(img, 6, 6, 11, navy[1])    # crease between spine and page block
    # Raised spine ribs (gold/brass & dark indigo bands)
    put_px(img, 4, 6, yellow[3])
    put_px(img, 5, 6, yellow[2])
    put_px(img, 4, 9, yellow[3])
    put_px(img, 5, 9, yellow[1])

    # 6. Top Indigo Book Cover Plane (y=1..6, x=5..27)
    # Slight trapezoid/parallelogram feel for crisp 3/4 view without jagged diamond edges
    fill_rect(img, 5, 2, 26, 5, navy[3])
    # Top outline (y=1)
    draw_hline(img, 5, 25, 1, navy[0])
    put_px(img, 26, 2, navy[0])
    put_px(img, 27, 3, navy[0])
    put_px(img, 27, 4, navy[0])
    put_px(img, 27, 5, navy[0])
    # Top-left highlight along cover bevel
    draw_hline(img, 5, 23, 2, navy[4])
    draw_hline(img, 6, 15, 2, navy[5])
    put_px(img, 5, 3, navy[5])
    # Subtle embossed inner frame on top cover
    draw_hline(img, 7, 23, 3, navy[2])
    draw_hline(img, 7, 23, 4, navy[3])
    put_px(img, 7, 4, navy[2])
    # Right side shading on top plane
    fill_rect(img, 23, 2, 26, 5, navy[2])
    draw_vline(img, 26, 3, 5, navy[1])
    # Front lip thickness of top cover (y=6, x=6..27) overhanging the page block
    draw_hline(img, 6, 26, 6, navy[1])
    draw_hline(img, 7, 16, 6, navy[2])
    put_px(img, 27, 6, navy[0])

    # Brass corner protectors on front-right corners of top cover
    put_px(img, 25, 1, yellow[1])
    put_px(img, 26, 2, yellow[3])
    put_px(img, 25, 5, yellow[4])
    put_px(img, 26, 5, yellow[3])
    put_px(img, 27, 5, yellow[0])
    put_px(img, 26, 6, yellow[2])

    # 7. Brass Crescent Clasp on top cover & overlapping front edge
    # Centered-right on top plane (around x=14..21, y=2..8)
    # Crescent moon emblem lying on top cover + clasp strap dropping down front edge at x=19..21
    # Outer dark brass keyline / seat on top cover
    for px, py in [
        (13, 3), (14, 2), (15, 2), (16, 2), (17, 2),
        (12, 4), (13, 5), (14, 5), (15, 5), (16, 5), (17, 5)
    ]:
        put_px(img, px, py, yellow[0])

    # Bright golden crescent horns curving right on top cover
    # Left back curve of crescent (x=13..15, y=3..4)
    put_px(img, 14, 3, yellow[5])
    put_px(img, 15, 2, yellow[4])
    put_px(img, 16, 2, yellow[3])
    put_px(img, 13, 4, yellow[4])
    put_px(img, 14, 4, yellow[3])
    put_px(img, 14, 5, yellow[3])
    put_px(img, 15, 5, yellow[4])
    put_px(img, 16, 5, yellow[2])
    # Inner cutout of crescent showing dark indigo cover
    put_px(img, 15, 3, navy[1])
    put_px(img, 16, 3, navy[2])
    put_px(img, 15, 4, navy[1])
    put_px(img, 16, 4, navy[2])

    # Clasp hinge strap extending from crescent to front lip and locking over page block (x=17..19, y=4..9)
    put_px(img, 17, 4, yellow[4])
    put_px(img, 18, 4, yellow[3])
    put_px(img, 18, 5, yellow[5])
    put_px(img, 19, 5, yellow[3])
    put_px(img, 20, 5, yellow[0])
    # Vertical clasp lock tab over front edge (y=6..9)
    for vy in range(6, 10):
        put_px(img, 17, vy, yellow[0])
        put_px(img, 20, vy, yellow[0])
    put_px(img, 18, 6, yellow[5])
    put_px(img, 19, 6, yellow[4])
    put_px(img, 18, 7, yellow[4])
    put_px(img, 19, 7, yellow[3])
    put_px(img, 18, 8, yellow[3])
    put_px(img, 19, 8, yellow[2])
    put_px(img, 18, 9, yellow[0])
    put_px(img, 19, 9, yellow[0])

    # 8. Front two stubby brass bird feet (x=7..11 and x=20..24, y=11..15)
    # Front-left bird foot (3 toes splayed forward-left)
    # Leg ankle
    put_px(img, 8, 11, yellow[0])
    put_px(img, 9, 11, yellow[4])
    put_px(img, 10, 11, yellow[2])
    put_px(img, 11, 11, yellow[0])

    put_px(img, 8, 12, yellow[0])
    put_px(img, 9, 12, yellow[5])
    put_px(img, 10, 12, yellow[3])
    put_px(img, 11, 12, yellow[0])

    # Splayed bird toes (y=13..15)
    # Left toe
    put_px(img, 6, 14, yellow[0])
    put_px(img, 7, 13, yellow[4])
    put_px(img, 7, 14, yellow[3])
    put_px(img, 6, 13, yellow[0])
    # Center toe
    put_px(img, 8, 13, yellow[4])
    put_px(img, 9, 13, yellow[5])
    put_px(img, 9, 14, yellow[4])
    put_px(img, 9, 15, yellow[0])
    put_px(img, 8, 14, yellow[0])
    put_px(img, 8, 15, yellow[2])
    # Right toe
    put_px(img, 10, 13, yellow[3])
    put_px(img, 11, 13, yellow[2])
    put_px(img, 11, 14, yellow[3])
    put_px(img, 12, 14, yellow[0])
    put_px(img, 10, 14, yellow[0])

    # Front-right bird foot (3 toes splayed forward-right)
    put_px(img, 20, 11, yellow[0])
    put_px(img, 21, 11, yellow[3])
    put_px(img, 22, 11, yellow[2])
    put_px(img, 23, 11, yellow[0])

    put_px(img, 20, 12, yellow[0])
    put_px(img, 21, 12, yellow[4])
    put_px(img, 22, 12, yellow[2])
    put_px(img, 23, 12, yellow[0])

    # Left toe
    put_px(img, 19, 13, yellow[0])
    put_px(img, 20, 13, yellow[3])
    put_px(img, 19, 14, yellow[2])
    put_px(img, 18, 14, yellow[0])
    put_px(img, 20, 14, yellow[0])
    # Center toe
    put_px(img, 21, 13, yellow[4])
    put_px(img, 22, 13, yellow[3])
    put_px(img, 21, 14, yellow[3])
    put_px(img, 22, 14, yellow[1])
    put_px(img, 21, 15, yellow[0])
    put_px(img, 22, 15, yellow[0])
    # Right toe
    put_px(img, 23, 13, yellow[2])
    put_px(img, 24, 13, yellow[0])
    put_px(img, 24, 14, yellow[2])
    put_px(img, 25, 14, yellow[0])
    put_px(img, 23, 14, yellow[0])

    return img


def draw_cloud_tuft(img, cx, flat_y, half_w, height, white_ramp, cool_ramp):
    """
    Draws a sculpted flat-bottomed white topiary cloud tuft in 3/4 view.
    flat_y is the crisp sheared flat underside bottom edge.
    Top dome rises up to flat_y - height, showing puffy top plane & sheared flat bottom lip.
    """
    # Puffy overlapping lobes for the top silhouette
    lobes = [
        (cx, flat_y - height * 0.48, half_w * 0.62, height * 0.54),
        (cx - half_w * 0.46, flat_y - height * 0.34, half_w * 0.54, height * 0.42),
        (cx + half_w * 0.46, flat_y - height * 0.32, half_w * 0.54, height * 0.40),
        (cx, flat_y - height * 0.22, half_w * 0.96, height * 0.32),
    ]

    min_x = max(0, int(cx - half_w - 2))
    max_x = min(img.width - 1, int(cx + half_w + 2))
    min_y = max(0, int(flat_y - height - 2))
    max_y = min(img.height - 1, int(flat_y))

    mask = set()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            # Clip strictly below flat_y, and curve slightly at extreme left/right corners of flat base
            if y == flat_y and abs(x - cx) > half_w - 1:
                continue
            inside = False
            for lx, ly, rx, ry in lobes:
                if rx > 0 and ry > 0:
                    if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                        inside = True
                        break
            if inside:
                mask.add((x, y))

    # Ensure flat sheared bottom spans cleanly
    for x in range(int(cx - half_w + 2), int(cx + half_w - 1)):
        mask.add((x, flat_y))
        mask.add((x, flat_y - 1))

    # Shade pixels inside mask with top-left light, 3/4 sheared underside plane, and own-ramp outline
    for (x, y) in mask:
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        rel_x = (x - cx) / max(1.0, half_w)
        rel_y = (flat_y - y) / max(1.0, height)  # 0 at flat bottom, 1 at top peak

        if is_edge:
            # Darkest ramp outline on bottom/right, slightly lighter outline on top-left
            if y == flat_y or rel_x > 0.45:
                col = cool_ramp[0]
            elif rel_y > 0.65 and rel_x < 0.15:
                col = cool_ramp[1]
            else:
                col = white_ramp[0]
        else:
            # Sheared flat bottom rim (1-2px band just above flat_y showing 3/4 underside bevel)
            if y == flat_y - 1:
                col = cool_ramp[2] if rel_x < 0.2 else cool_ramp[1]
            elif rel_y > 0.62 and rel_x < 0.25:
                col = white_ramp[6]  # brightest top-left crown
            elif rel_y > 0.42 and rel_x < 0.45:
                col = white_ramp[5]
            elif rel_x < -0.15 and rel_y > 0.25:
                col = white_ramp[5]
            elif rel_x > 0.45 or rel_y < 0.28:
                col = cool_ramp[3]
            else:
                col = white_ramp[4]

        put_px(img, x, y, col)

    # Add crisp specular highlight cluster on top-left lobe
    hx = int(cx - half_w * 0.28)
    hy = int(flat_y - height * 0.72)
    for dx, dy in [(0, 0), (1, 0), (0, 1), (2, 0)]:
        if (hx + dx, hy + dy) in mask and (hx + dx, hy + dy - 1) in mask:
            put_px(img, hx + dx, hy + dy, white_ramp[6])


def draw_cloud_shears_topiary():
    """
    id: fa-cloud-shears-topiary (32x32 px)
    A crooked blue trunk rises from a shallow black bonsai dish and forks
    into three flat-bottomed white cloud tufts, each touching a branch tip.
    3/4 top-down view: oval bonsai dish top soil plane clearly visible,
    crooked blue trunk & 3 distinct forked branch tips touching 3 flat-bottomed cloud tufts.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PALETTE["kuro"]            # 0..7 black glazed bonsai dish
    soil = PALETTE["soil"]            # 0..5 dark bonsai soil & moss specks
    moss = PALETTE["moss"]            # 0..5 tiny moss accents on soil
    blue = PALETTE["blue"]            # 0..5 crooked blue trunk & branches
    white = PALETTE["white"]          # 0..6 white cloud tufts
    coolwhite = PALETTE["coolwhite"]  # 0..5 cool shadow shades for white clouds
    asphalt = PALETTE["asphalt"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under bonsai dish (y=28..31)
    fill_ellipse(img, 15.5, 29.2, 11.5, 2.0, asphalt[1])
    fill_ellipse(img, 15.5, 29.0, 9.5, 1.4, ink[0])

    # 2. Shallow Black Bonsai Dish in 3/4 Top-Down View (x=5..26, y=23..29)
    # Little ceramic bonsai feet at bottom corners (x=8..10 and x=21..23, y=29..30)
    fill_rect(img, 8, 29, 10, 30, kuro[0])
    put_px(img, 9, 29, kuro[2])
    fill_rect(img, 21, 29, 23, 30, kuro[0])
    put_px(img, 22, 29, kuro[1])

    # Dish lower body / front wall (y=25..28)
    for y in range(25, 29):
        shrink = 0 if y <= 26 else (1 if y == 27 else 3)
        x0, x1 = 5 + shrink, 26 - shrink
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                col = kuro[0]
            elif y == 27:
                col = kuro[1] if x > 14 else kuro[2]
            else:
                if x < 10:
                    col = kuro[3]
                elif x < 16:
                    col = kuro[4]  # glazed specular sheen on front-left belly
                elif x < 22:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put_px(img, x, y, col)

    # Dish top oval rim & visible soil bed plane (y=22..25, x=5..26) - clear 3/4 perspective
    fill_ellipse(img, 15.5, 24.0, 10.6, 2.3, kuro[0])
    fill_ellipse(img, 15.5, 24.0, 9.8, 1.8, kuro[3])
    # Highlight top-left lip of glazed black rim
    for x in range(7, 17):
        put_px(img, x, 22, kuro[0])
        put_px(img, x, 23, kuro[5] if x < 13 else kuro[4])
    for x in range(8, 22):
        put_px(img, x, 26, kuro[4] if x < 14 else kuro[2])

    # Inner bonsai soil ellipse (x=7..24, y=23..25)
    fill_ellipse(img, 15.5, 24.0, 8.2, 1.3, soil[1])
    for x in range(9, 22):
        put_px(img, x, 24, soil[2] if x < 17 else soil[1])
    # Tiny moss & soil texture granules around root flare
    put_px(img, 10, 24, moss[2])
    put_px(img, 11, 24, moss[3])
    put_px(img, 12, 25, soil[3])
    put_px(img, 20, 24, moss[1])
    put_px(img, 21, 24, moss[2])

    # 3. Upper-Center Cloud Tuft (drawn slightly behind/connected to upper branch tip so 3D layering is natural,
    #    or trunk forks up to touch its flat underside cleanly!)
    # Let's place the three flat-bottomed white cloud tufts at distinct heights so none merge:
    # - Top-center cloud tuft: cx=15, flat_y=9, half_w=7.5, height=7 (spans x=7..23, y=2..9)
    # - Mid-left cloud tuft:   cx=7,  flat_y=16, half_w=6.2, height=6 (spans x=1..13, y=10..16)
    # - Lower-right cloud tuft:cx=24, flat_y=18, half_w=6.5, height=6 (spans x=17..30, y=12..18)
    # Every tuft has an unmistakable flat sheared bottom, and a crooked blue branch tip rises directly to touch each flat bottom!

    draw_cloud_tuft(img, cx=15.0, flat_y=9, half_w=7.5, height=7.0, white_ramp=white, cool_ramp=coolwhite)
    draw_cloud_tuft(img, cx=7.0, flat_y=16, half_w=6.0, height=5.8, white_ramp=white, cool_ramp=coolwhite)
    draw_cloud_tuft(img, cx=24.0, flat_y=18, half_w=6.5, height=6.0, white_ramp=white, cool_ramp=coolwhite)

    # 4. Crooked Blue Trunk & Three Forked Branches (each touching a cloud tuft's flat bottom)
    # Root flare (nebari) planted in soil at (14..19, y=23..25)
    trunk_pixels = {}  # (x, y) -> role/thickness helper

    def paint_branch_disc(cx, cy, r):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + (1 if r == 1 else 0):
                    trunk_pixels[(cx + dx, cy + dy)] = True

    # Crooked S-curve main trunk from soil (16, 24) -> leans right (18, 21) -> bends left (15, 18) -> center fork (15, 15)
    main_spine = [
        (13, 24, 0), (19, 24, 0),  # wide root flare toes
        (15, 24, 2), (17, 24, 1),
        (17, 23, 1), (18, 22, 1),
        (18, 21, 1), (17, 20, 1),
        (16, 19, 1), (15, 18, 1),
        (15, 17, 1), (15, 16, 1),
    ]
    for bx, by, br in main_spine:
        paint_branch_disc(bx, by, br)

    # Branch 1 (Left fork): splits at (14, 18) out-left to (8, 18) then turns up to touch Left Cloud flat bottom (y=16) at x=7..8
    left_branch = [
        (13, 18), (12, 18), (11, 19), (10, 19), (9, 18), (8, 17), (7, 17), (7, 16), (8, 16)
    ]
    for idx, (bx, by) in enumerate(left_branch):
        trunk_pixels[(bx, by)] = True
        if idx < 6:
            trunk_pixels[(bx, by - 1)] = True

    # Branch 2 (Right fork): splits at (17, 20) out-right to (23, 20) then rises to touch Right Cloud flat bottom (y=18) at x=23..24
    right_branch = [
        (18, 20), (19, 20), (20, 21), (21, 21), (22, 20), (23, 19), (24, 19), (23, 18), (24, 18)
    ]
    for idx, (bx, by) in enumerate(right_branch):
        trunk_pixels[(bx, by)] = True
        if idx < 6:
            trunk_pixels[(bx, by - 1)] = True

    # Branch 3 (Upper crooked apex): rises from (15, 15) -> zigzags (14, 13) -> (16, 11) -> touches Top Cloud flat bottom (y=9) at x=15..16
    top_branch = [
        (15, 15), (14, 14), (14, 13), (15, 12), (16, 11), (16, 10), (15, 9), (16, 9)
    ]
    for idx, (bx, by) in enumerate(top_branch):
        trunk_pixels[(bx, by)] = True
        if idx < 5:
            trunk_pixels[(bx + 1, by)] = True

    # Shade & outline the crooked blue trunk using blue[0..5]
    for (x, y) in sorted(trunk_pixels.keys()):
        has_l = (x - 1, y) in trunk_pixels
        has_r = (x + 1, y) in trunk_pixels
        has_u = (x, y - 1) in trunk_pixels
        has_d = (x, y + 1) in trunk_pixels

        # Keep contact tips crisp where they meet cloud flat bottoms
        if (y == 9 and 14 <= x <= 17) or (y == 16 and 6 <= x <= 9) or (y == 18 and 22 <= x <= 25):
            col = blue[2] if not has_r else blue[3]
        elif not has_r or (not has_d and y < 24):
            col = blue[0]  # dark right/bottom outline
        elif not has_l and not has_u:
            col = blue[0]  # outer silhouette outline
        elif not has_l:
            # Left edge: dark outline on outermost pixel if thick, or lit bark if thin 2px twig
            if (x + 2, y) in trunk_pixels:
                col = blue[0]
            else:
                col = blue[1]
        else:
            # Interior gnarled bark shading with top-left highlight & bark striations
            if (x - 2, y) not in trunk_pixels:
                col = blue[4] if (x + y) % 3 != 0 else blue[5]
            elif (x + 2, y) not in trunk_pixels:
                col = blue[2]
            else:
                col = blue[3]

        put_px(img, x, y, col)

    # Extra hand-tuned bark highlights & gnarly knots so trunk reads unmistakably as 3D wood
    for hx, hy in [(15, 23), (16, 22), (17, 21), (15, 18), (14, 16), (14, 13), (11, 18), (20, 20)]:
        if (hx, hy) in trunk_pixels:
            put_px(img, hx, hy, blue[4])
    for hx, hy in [(16, 23), (15, 17), (15, 11)]:
        if (hx, hy) in trunk_pixels:
            put_px(img, hx, hy, blue[5])

    # Cast tiny contact shadow spots under the flat bottom of each cloud where the branch meets it
    put_px(img, 15, 9, coolwhite[0])
    put_px(img, 16, 9, blue[1])
    put_px(img, 7, 16, coolwhite[0])
    put_px(img, 8, 16, blue[1])
    put_px(img, 23, 18, coolwhite[0])
    put_px(img, 24, 18, blue[1])

    return img


def draw_lunar_harp():
    """
    id: fa-lunar-harp (32x48 px)
    A thick silver crescent stands on an indigo foot, with five gold strings
    stretched between its horns and a broad soundbox along the lower curve.
    3/4 top-down view: top faces of the crescent horns, soundbox deck, and indigo pedestal foot
    are clearly visible from above-front, with front thickness below them.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    steel = PALETTE["steel"]          # 0..6 thick silver crescent body
    coolwhite = PALETTE["coolwhite"]  # 0..5 bright silver top plane gleam
    navy = PALETTE["navy"]            # 0..5 indigo pedestal foot & soundbox trim
    yellow = PALETTE["yellow"]        # 0..5 five gold strings & tuning pegs
    asphalt = PALETTE["asphalt"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under indigo foot (y=43..47)
    fill_ellipse(img, 16.0, 44.8, 11.5, 2.2, asphalt[1])
    fill_ellipse(img, 16.0, 44.6, 9.0, 1.5, ink[0])

    # 2. Indigo Pedestal Foot in 3/4 Top-Down View (x=6..26, y=38..45)
    # Tiered stepped oval/octagonal indigo pedestal with visible top plane (y=38..41) and front vertical skirt (y=42..45)
    # Lower front skirt (y=42..45)
    for y in range(41, 46):
        rx = 9.5 if y < 44 else (8.5 if y == 44 else 6.8)
        for x in range(int(16 - rx), int(16 + rx) + 1):
            if x == int(16 - rx) or x == int(16 + rx) or y == 45:
                col = navy[0]
            elif y == 44:
                col = navy[1] if x > 15 else navy[2]
            else:
                if x < 11:
                    col = navy[3]
                elif x < 16:
                    col = navy[4]  # front-left facet lit
                elif x < 21:
                    col = navy[2]
                else:
                    col = navy[1]
            put_px(img, x, y, col)

    # Visible 3/4 top deck of Indigo Foot (ellipse at cy=40.0, rx=9.5, ry=2.4 -> y=38..42)
    fill_ellipse(img, 16.0, 40.0, 9.6, 2.4, navy[0])
    fill_ellipse(img, 16.0, 40.0, 8.8, 1.8, navy[3])
    fill_ellipse(img, 14.8, 39.7, 6.2, 1.2, navy[4])
    # Top-left bright bevel along indigo foot rim
    for x in range(9, 18):
        put_px(img, x, 39, navy[5] if x < 14 else navy[4])
    # Collar socket where silver crescent seats into indigo foot (y=38..40, x=11..21)
    fill_ellipse(img, 16.0, 39.4, 5.5, 1.2, navy[1])
    draw_hline(img, 12, 19, 40, navy[0])

    # 3. Gold Harp Strings Drawn Behind Upper Overhang / Connected Cleanly Between Horns
    # Let's design the C-shaped / tilted U-shaped thick Silver Crescent so both horns are clearly separated
    # horizontally & diagonally, allowing 5 distinct vertical/diagonal gold strings stretched cleanly between them!
    # Layout of the Crescent:
    # - Crescent opens toward the upper-right / top:
    #   - Left/Upper Horn curves high up on the left and arches over to an upper horn tip at (19, 5)
    #   - Lower/Right Horn curves along the broad bottom soundbox (y=26..39) and sweeps up on the right to a right horn tip at (27, 17)
    #   Wait — if strings stretch between the upper horn arm (spanning x=11..21, y=4..9) and the lower soundbox / right horn arm
    #   (spanning x=11..25, y=25..31), we get FIVE long, crisp, parallel vertical/slightly-angled 1px gold strings
    #   at x = 13, 15, 17, 19, 21! Every single string has a 1px gap between it, zero overlap, unmistakable harp silhouette!

    # Let's construct the Thick Silver Crescent + Broad Lower Soundbox analytically in 3/4 perspective:
    # In 3/4 top-down view, the crescent has:
    #   a) A visible TOP/UPPER thickness plane (offset by dy = 0..-3, lit brightly in steel[5..6] / coolwhite[4..5])
    #   b) A bold FRONT vertical face + broad sculpted soundbox along the lower curve (dy = +1..+6, shaded steel[1..4])
    # Let's build two masks: `top_plane` and `front_face` for the silver crescent & broad soundbox.

    def in_crescent_2d(px, py):
        # Outer circle centered at (16.5, 20.5), rx=12.8, ry=16.5
        ox = (px - 16.5) / 12.8
        oy = (py - 20.5) / 16.5
        in_outer = (ox * ox + oy * oy) <= 1.0

        # Inner cutout shifted right-up to (20.8, 18.2), rx=8.2, ry=10.0
        # This makes the left spine thick, top horn curving cleanly to (22, 6),
        # bottom curve extra broad (y=28..37 = 9px tall broad soundbox!), and right horn rising up to (28, 17)!
        ix = (px - 20.8) / 8.0
        iy = (py - 17.8) / 9.6
        in_inner = (ix * ix + iy * iy) <= 1.0

        # Also open the mouth cleanly on the upper-right between the two horn tips (around angle -35 deg to +5 deg)
        mouth_cut = (px > 22.5 and 7.5 < py < 15.5)
        if py <= 8.5 and px > 21.5:
            mouth_cut = True

        return in_outer and (not in_inner) and (not mouth_cut)

    # Sample the 3/4 top plane at y_top = y, and extrude the 3D front thickness downward by extrude_h(x, y):
    # Along the lower curve (y >= 24), extrude extra deep (5..6 px) to create the BROAD SOUNDBOX!
    top_mask = set()
    for y in range(2, 41):
        for x in range(2, 30):
            if in_crescent_2d(x, y):
                top_mask.add((x, y))

    # Trim horn tips to sharp, graceful lunar points
    # Top horn tip around (20..22, 5..7)
    top_mask.add((21, 6))
    top_mask.add((22, 7))
    # Right horn tip around (27..28, 16..18)
    top_mask.add((27, 16))
    top_mask.add((28, 16))
    top_mask.add((27, 17))
    top_mask.add((28, 17))

    # Build extruded front face mask (below top_mask)
    front_mask = set()
    for (x, y) in top_mask:
        # Broad soundbox along the lower curve (y >= 24): extra deep 5px front wall
        depth = 5 if y >= 24 else 3
        for dy in range(1, depth + 1):
            if (x, y + dy) not in top_mask:
                front_mask.add((x, y + dy))

    all_silver = top_mask | front_mask

    # 4. Draw Five Gold Strings FIRST inside the inner opening (so top horn slightly overhangs string tops if 3/4,
    #    and tuning pins sit right on the horn & soundbox bridge!)
    # Five strings at x = 13, 15, 17, 19, 21 (with 1px clean air gap between each string!)
    string_xs = [13, 15, 17, 19, 21]
    string_spans = {}
    for idx, sx in enumerate(string_xs):
        # Find bottom of upper horn at sx
        upper_ys = [y for (x, y) in all_silver if x == sx and y < 18]
        lower_ys = [y for (x, y) in top_mask if x == sx and y >= 22]
        y_start = max(upper_ys) if upper_ys else 10
        y_end = min(lower_ys) if lower_ys else 27
        string_spans[sx] = (y_start, y_end)

        for sy in range(y_start, y_end + 1):
            # Alternate bright gold highlights along string length so they shimmer without banding
            if sy == y_start or sy == y_end:
                col = yellow[2]
            elif (sy + idx) % 4 == 0:
                col = yellow[5]
            elif (sy + idx) % 2 == 0:
                col = yellow[4]
            else:
                col = yellow[3]
            put_px(img, sx, sy, col)

    # Also add a 5th/diagonal harp string option? We already have 5 strings at x=13, 15, 17, 19, 21!
    # Wait: let's check x=21 or x=23 so the 5th string reaches toward the outer horn tips!
    # Let's verify where the inner opening is:
    # Inner ellipse center (20.8, 17.8), rx=8.0 -> left edge of opening is 20.8 - 8.0 = 12.8 (so x=13..26 is open!).
    # Wait: at x=23, is there an upper horn above y=18? Top horn goes up to x=22!
    # If we stretch the 5 strings slightly fanned between upper horn (x=13, 15, 17, 19, 21) and lower soundbox / right horn
    # (x=14, 17, 20, 23, 26), they span right between BOTH horns across the entire lunar opening!
    # Wait: vertical strings vs fanned strings: vertical 1px strings (x=13, 15, 17, 19, 21) have zero staircase jaggies
    # and connect the upper horn directly to the lower horn/soundbox curve! Let's check if extending the upper horn tip to x=23
    # lets strings sit at x = 14, 16, 18, 20, 22 — perfectly centered in the crescent opening!
    # Let's clear the test strings first and paint silver + crisp centered strings at x = 14, 16, 18, 20, 22.
    for sx, (ys, ye) in string_spans.items():
        for sy in range(ys, ye + 1):
            put_px(img, sx, sy, (0, 0, 0, 0))

    # Extend upper horn tip slightly gracefully to x=23 so x=14..22 are all solidly anchored on both ends
    for px, py in [(21, 5), (22, 6), (23, 7), (22, 7), (21, 7)]:
        top_mask.add((px, py))
        front_mask.add((px, py + 1))
        front_mask.add((px, py + 2))
    front_mask -= top_mask
    all_silver = top_mask | front_mask

    # 5. Render Front Extruded Face & Broad Lower Soundbox of Silver Crescent
    for (x, y) in sorted(front_mask):
        is_outer_edge = (
            (x - 1, y) not in all_silver
            or (x + 1, y) not in all_silver
            or (x, y + 1) not in all_silver
            or (x, y - 1) not in all_silver
        )
        if is_outer_edge:
            col = steel[0]  # darkest steel ramp outline
        else:
            # Front thickness face & broad soundbox shading (light from top-left)
            if x < 11:
                col = steel[4] if y < 26 else steel[3]
            elif x < 18:
                col = steel[3] if y < 33 else steel[2]
            elif x < 23:
                col = steel[2]
            else:
                col = steel[1]
        put_px(img, x, y, col)

    # 6. Render Visible 3/4 Top Plane of Silver Crescent & Broad Soundbox Deck
    for (x, y) in sorted(top_mask):
        is_top_outer = (
            (x - 1, y) not in all_silver
            or (x + 1, y) not in all_silver
            or (x, y - 1) not in all_silver
            or (x, y + 1) not in all_silver
        )
        # Bevel boundary between top plane and front vertical wall
        is_front_rim = (x, y + 1) in front_mask

        if is_top_outer:
            # Outline with darkest shade of steel ramp (steel[0], darker on right/inner, steel[1] on top-left crest)
            if x < 14 and y < 20 and (x, y - 1) not in all_silver:
                col = steel[1]
            else:
                col = steel[0]
        elif is_front_rim:
            # Crisp specular highlight bevel where 3/4 top plane meets front face
            if x < 17:
                col = coolwhite[5] if y < 28 else steel[6]
            elif x < 23:
                col = steel[5]
            else:
                col = steel[4]
        else:
            # Smooth 3/4 top surface shading
            if x < 13 and y < 24:
                col = coolwhite[5] if (x + y) % 5 != 0 else steel[6]
            elif x < 19 and y < 30:
                col = steel[6] if y < 12 else steel[5]
            elif y >= 27:
                # Broad soundbox top deck (y=27..35)
                col = steel[5] if x < 18 else steel[4]
            else:
                col = steel[4]
        put_px(img, x, y, col)

    # 7. Broad Soundbox Resonator Details along Lower Curve (y=28..38, x=9..25)
    # Carved indigo-and-brass soundholes & soundboard bridge on the broad lower curve
    # Soundboard bridge bar sitting on the 3/4 top deck of the broad lower curve (x=13..23, y=28..30)
    for bx in range(13, 24):
        by = 28 if bx < 19 else (27 if bx < 22 else 26)
        put_px(img, bx, by, navy[1])
        put_px(img, bx, by + 1, yellow[1])

    # Decorative lunar soundholes on the broad front soundbox face (y=33..36)
    # Left soundhole (x=12..13, y=33..34)
    put_px(img, 12, 33, steel[0])
    put_px(img, 13, 33, ink[0])
    put_px(img, 13, 34, steel[0])
    put_px(img, 12, 34, steel[5])  # bottom-left rim catches light
    # Center crescent soundhole (x=16..18, y=34..36)
    put_px(img, 16, 35, ink[0])
    put_px(img, 17, 35, ink[0])
    put_px(img, 18, 34, ink[0])
    put_px(img, 16, 36, steel[5])
    put_px(img, 17, 36, steel[4])
    # Right soundhole (x=21..22, y=33..34)
    put_px(img, 21, 33, ink[0])
    put_px(img, 22, 33, steel[0])
    put_px(img, 21, 34, steel[3])

    # Recessed metallic moulding line along broad soundbox front belly
    for x in range(10, 24):
        my = 37 if 13 <= x <= 20 else 36
        if (x, my) in front_mask and (x, my + 1) in front_mask:
            put_px(img, x, my, steel[1] if x > 16 else steel[2])

    # 8. Five Crisp Gold Strings Stretched Between the Horns (x = 14, 16, 18, 20, 22)
    final_strings = [14, 16, 18, 20, 22]
    for idx, sx in enumerate(final_strings):
        # Upper anchor on upper horn front underside
        upper_ys = [y for (x, y) in all_silver if x == sx and y < 16]
        # Lower anchor on broad soundbox bridge
        lower_ys = [y for (x, y) in top_mask if x == sx and y >= 20]
        y_top = max(upper_ys)
        y_bot = min(lower_ys) + 1

        # Gold tuning peg on upper horn (y_top - 1)
        put_px(img, sx, y_top - 1, yellow[4])
        put_px(img, sx, y_top, yellow[1])

        # Stretched taut gold string across open air
        for sy in range(y_top + 1, y_bot):
            if sy == y_top + 1:
                col = yellow[2]  # subtle shadow under upper horn
            elif (sy + idx) % 5 == 0:
                col = yellow[5]  # bright gold glint
            elif (sy + idx) % 2 == 0:
                col = yellow[4]
            else:
                col = yellow[3]
            put_px(img, sx, sy, col)

        # Gold bridge pin on lower soundbox top deck
        put_px(img, sx, y_bot, yellow[5])
        put_px(img, sx, y_bot + 1, yellow[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walking-grimoire", 32, 16, draw_walking_grimoire),
        ("fa-cloud-shears-topiary", 32, 32, draw_cloud_shears_topiary),
        ("fa-lunar-harp", 32, 48, draw_lunar_harp),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        verify_sprite(img, sprite_id, w, h)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()