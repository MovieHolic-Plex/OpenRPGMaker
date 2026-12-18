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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_inkwell_wastebasket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the square bin
    hline(img, 6, 26, 29, kuro[0])
    put(img, 5, 29, kuro[1])
    put(img, 27, 29, kuro[1])
    hline(img, 8, 24, 30, kuro[1])
    put(img, 27, 28, kuro[1])
    put(img, 28, 28, kuro[1])
    put(img, 28, 27, kuro[1])

    # Broad 3/4 top shoulders of the square indigo inkwell bin (y=9..15)
    shoulder_bounds = {
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
    }
    hline(img, 6, 25, 9, navy[0])
    for y in range(10, 15):
        lx, rx = shoulder_bounds[y]
        put(img, lx, y, navy[0])
        put(img, rx, y, navy[0])
        for x in range(lx + 1, rx):
            if x <= 14:
                c = navy[4]
            elif x <= 20:
                c = navy[3]
            else:
                c = navy[2]
            put(img, x, y, c)
        put(img, rx - 1, y, navy[1] if y >= 12 else navy[2])

    # Specular glass/ceramic highlight on top-left broad shoulder
    rect(img, 6, 11, 9, 12, navy[5])
    put(img, 7, 10, navy[5])
    put(img, 8, 10, navy[5])
    put(img, 6, 13, navy[5])

    # Front shoulder ridge separating 3/4 top plane from front face (y=15)
    put(img, 4, 15, navy[0])
    hline(img, 5, 13, 15, navy[5])
    hline(img, 14, 20, 15, navy[4])
    hline(img, 21, 25, 15, navy[3])
    put(img, 26, 15, navy[2])
    put(img, 27, 15, navy[0])

    # Square front body of the indigo wastebasket (y=16..28, x=4..27)
    for y in range(16, 26):
        put(img, 4, y, navy[0])
        put(img, 27, y, navy[0])
        # Left lit bevel
        put(img, 5, y, navy[3])
        put(img, 6, y, navy[4])
        # Right shaded bevel
        put(img, 25, y, navy[1])
        put(img, 26, y, navy[1])
        for x in range(7, 25):
            put(img, x, y, navy[3] if (x <= 15 and y <= 17) else navy[2])

    # Recessed square inkwell molded panel with fluted vertical ribs on front face
    hline(img, 8, 23, 18, navy[1])
    vline(img, 8, 18, 24, navy[1])
    hline(img, 9, 16, 24, navy[4])
    hline(img, 17, 23, 24, navy[3])
    vline(img, 23, 19, 24, navy[3])
    for y in range(19, 24):
        for x in range(9, 23):
            if x in (10, 13, 16, 19):
                c = navy[4] if (x <= 13 and y <= 20) else navy[3]
            elif x in (12, 15, 18, 21, 22):
                c = navy[1]
            else:
                c = navy[2]
            put(img, x, y, c)

    # Molded base plinth (y=26..28)
    put(img, 4, 26, navy[0])
    hline(img, 5, 14, 26, navy[4])
    hline(img, 15, 21, 26, navy[3])
    hline(img, 22, 26, 26, navy[2])
    put(img, 27, 26, navy[0])

    put(img, 4, 27, navy[0])
    hline(img, 5, 12, 27, navy[2])
    hline(img, 13, 26, 27, navy[1])
    put(img, 27, 27, navy[0])

    hline(img, 5, 26, 28, navy[0])

    # Squat inkwell neck collar rising from shoulders (x=7..24, y=6..13)
    hline(img, 9, 13, 13, navy[2])
    hline(img, 14, 22, 13, navy[1])
    put(img, 8, 12, navy[0])
    hline(img, 9, 13, 12, navy[3])
    hline(img, 14, 19, 12, navy[2])
    hline(img, 20, 22, 12, navy[1])
    put(img, 23, 12, navy[0])

    # Neck outer rim & back half of wide black opening
    for y in range(6, 12):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 8.8) / 3.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.08:
                if d2 >= 0.72:
                    put(img, x, y, navy[0])
                else:
                    if x <= 12:
                        put(img, x, y, navy[5] if y >= 8 else navy[4])
                    elif x <= 18:
                        put(img, x, y, navy[4] if y >= 9 else navy[3])
                    else:
                        put(img, x, y, navy[2] if y >= 9 else navy[1])

    # Wide black opening interior (x=9..22, y=7..10)
    hline(img, 11, 20, 7, ink[0])
    hline(img, 9, 22, 8, kuro[0])
    hline(img, 9, 22, 9, kuro[0])
    hline(img, 11, 20, 10, kuro[0])
    put(img, 10, 7, navy[1])
    put(img, 21, 7, navy[1])

    # Folded cream paper fan poking out from right-center of wide black opening
    # Leaves generous black cavity visible on left (x=9..13) and front-right
    px0, py0 = 16.5, 11.5
    seg_angles = [-26.0, -13.0, 0.0, 13.0, 26.0, 39.0, 51.0]
    fan_pixels = {}

    for y in range(1, 11):
        for x in range(11, 28):
            vx = x - px0
            vy = py0 - y
            if vy <= 1.0:
                continue
            r = math.hypot(vx, vy)
            ang = math.degrees(math.atan2(vx, vy))
            if ang < seg_angles[0] or ang > seg_angles[-1]:
                continue
            # Identify accordion pleat index
            seg = 0
            for i in range(len(seg_angles) - 1):
                if seg_angles[i] <= ang <= seg_angles[i + 1]:
                    seg = i
                    break
            t = (ang - seg_angles[seg]) / (seg_angles[seg + 1] - seg_angles[seg])
            # Sawtooth accordion top edge: peaks at odd boundaries, valleys at even
            if seg % 2 == 0:
                r_max = 8.4 + 2.0 * t
            else:
                r_max = 10.4 - 2.0 * t
            if r <= r_max:
                if seg % 2 == 0:
                    # Lit pleat face facing top-left
                    if seg == 0:
                        shade = cream[6] if r > 5.0 else cream[5]
                    elif seg == 2:
                        shade = cream[6] if r > 5.5 else cream[5]
                    else:
                        shade = cream[5] if r > 5.5 else cream[4]
                else:
                    # Shaded pleat face turned away from top-left light
                    if seg == 1:
                        shade = cream[3] if r > 5.0 else cream[2]
                    elif seg == 3:
                        shade = cream[3] if r > 5.5 else cream[2]
                    else:
                        shade = cream[2] if r > 4.5 else cream[1]
                # Darken slightly down inside the black opening
                if y >= 9:
                    shade = cream[2] if seg % 2 == 0 else cream[1]
                fan_pixels[(x, y)] = shade

    # Outline paper fan exterior above the opening with cream[0]
    outline_pts = set()
    for (x, y) in fan_pixels:
        if y <= 8:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in fan_pixels and ny <= 8:
                    outline_pts.add((nx, ny))

    for (x, y), c in fan_pixels.items():
        put(img, x, y, c)
    for (x, y) in outline_pts:
        put(img, x, y, cream[0])

    # Re-draw front collar rim overlapping the bottom of the paper fan so it pokes from inside
    put(img, 8, 9, navy[4])
    put(img, 8, 10, navy[4])
    put(img, 9, 10, navy[5])
    put(img, 10, 10, navy[5])
    hline(img, 10, 14, 11, navy[5])
    hline(img, 15, 19, 11, navy[4])
    hline(img, 20, 21, 11, navy[2])
    put(img, 21, 10, navy[2])
    put(img, 22, 10, navy[2])
    put(img, 23, 10, navy[1])
    put(img, 9, 11, navy[0])
    put(img, 22, 11, navy[0])
    hline(img, 11, 20, 12, navy[0])

    return img


def draw_ribbon_spine_settee():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    maple = PAL["maple"]
    cream = PAL["cream"]
    green = PAL["green"]
    yellow = PAL["yellow"]
    darkwood = PAL["darkwood"]
    kuro = PAL["kuro"]

    # Contact shadow under settee
    hline(img, 4, 43, 30, kuro[0])
    hline(img, 3, 44, 29, kuro[1])

    # Short wooden feet under outer armrests and center spine joint
    for fx in (4, 22, 40):
        rect(img, fx, 28, fx + 3, 29, darkwood[0])
        put(img, fx + 1, 28, darkwood[4])
        put(img, fx + 2, 28, darkwood[2])

    # Helper to draw each upright rounded burgundy book spine (two separate backs)
    def draw_spine_back(x0, x1):
        for x in range(x0, x1 + 1):
            dx = x - x0  # 0..14
            if dx in (0, 14):
                top_y = 5
            elif dx in (1, 13):
                top_y = 4
            elif dx in (2, 3, 11, 12):
                top_y = 3
            else:
                top_y = 2

            # Outer left/right outlines of upright spine
            if dx in (0, 14):
                vline(img, x, top_y, 15, maple[0])
                continue

            # Back outline of rounded top arch
            put(img, x, top_y, maple[0])

            # 3/4 top surface thickness of the thick rounded spine (3px deep)
            for ty in range(top_y + 1, top_y + 4):
                if dx <= 6:
                    c = maple[5] if ty == top_y + 2 and 2 <= dx <= 5 else maple[4]
                elif dx <= 10:
                    c = maple[4]
                else:
                    c = maple[3]
                put(img, x, ty, c)

            # Curved front-top ridge of spine
            ridge_y = top_y + 4
            if dx <= 8:
                put(img, x, ridge_y, maple[5])
            elif dx <= 11:
                put(img, x, ridge_y, maple[4])
            else:
                put(img, x, ridge_y, maple[3])

            # Upright rounded burgundy front face (from ridge_y + 1 down to y=16)
            for y in range(ridge_y + 1, 17):
                if dx in (1, 2):
                    base = maple[3]
                elif dx in (3, 4, 5, 6):
                    base = maple[4]
                elif dx in (7, 8, 9):
                    base = maple[3]
                elif dx in (10, 11):
                    base = maple[2]
                else:
                    base = maple[1]
                put(img, x, y, base)

            # Curved horizontal book-spine raised ribs/bands with gilt tooling
            curve_off = 1 if dx in (1, 2, 12, 13) else 0
            for by in (9 + curve_off, 13 + curve_off):
                if by <= 15:
                    if dx % 2 == 1 and 2 <= dx <= 12:
                        put(img, x, by, yellow[4] if dx <= 7 else yellow[2])
                    else:
                        put(img, x, by, maple[5] if dx <= 7 else maple[3])
                    if by + 1 <= 15:
                        put(img, x, by + 1, maple[1] if dx <= 10 else maple[0])

    draw_spine_back(9, 23)
    draw_spine_back(24, 38)

    # One continuous cream seat spanning across both spines (x=9..38, y=15..27)
    for x in range(9, 39):
        # Back crease where cushion tucks under the two rounded spines
        in_cleft = x in (23, 24)
        put(img, x, 15, cream[1] if not in_cleft else cream[2])
        put(img, x, 16, cream[2] if x <= 11 else cream[3])

        # 3/4 top cushion plane (y=17..20)
        for y in range(17, 21):
            if x <= 10:
                c = cream[3]
            elif x <= 24:
                c = cream[6] if (12 <= x <= 21 and y >= 18) else cream[5]
            elif x <= 35:
                c = cream[5] if y >= 19 else cream[4]
            else:
                c = cream[3]
            put(img, x, y, c)

        # Crisp front bullnose piping of cream seat (y=21)
        if x <= 24:
            put(img, x, 21, cream[6])
        elif x <= 35:
            put(img, x, 21, cream[5])
        else:
            put(img, x, 21, cream[4])

        # Plump cream seat front face with subtle page-block horizontal lines (y=22..25)
        put(img, x, 22, cream[3] if x <= 10 or x >= 35 else cream[4])
        put(img, x, 23, cream[3] if x >= 28 or x <= 10 else cream[4])
        put(img, x, 24, cream[5] if 11 <= x <= 24 else cream[3])
        put(img, x, 25, cream[2] if x <= 28 else cream[1])

        # Lower burgundy book-frame rail under seat (y=26..27)
        put(img, x, 26, maple[3] if x <= 18 else (maple[2] if x <= 30 else maple[1]))
        put(img, x, 27, maple[0])

    # Subtle upholstery button tufts on the single cream seat
    for tx in (16, 31):
        put(img, tx, 18, cream[2])
        put(img, tx + 1, 18, cream[3])
        put(img, tx, 19, cream[6])

    # Silk bookmark ribbons draping over each upright spine onto the seat back
    for rx in (15, 30):
        # Top arch segment
        put(img, rx, 3, yellow[4])
        put(img, rx + 1, 3, yellow[3])
        for ry in range(4, 7):
            put(img, rx, ry, yellow[5])
            put(img, rx + 1, ry, yellow[4])
        # Vertical ribbon drape down the front of the spine
        for ry in range(7, 16):
            put(img, rx, ry, yellow[4] if ry != 6 else yellow[5])
            put(img, rx + 1, ry, yellow[3])
            put(img, rx + 2, ry, maple[0])
        # Forked swallowtail ribbon ends resting slightly onto the cream seat
        put(img, rx, 16, yellow[4])
        put(img, rx + 1, 16, yellow[2])
        put(img, rx - 1, 17, yellow[4])
        put(img, rx + 1, 17, yellow[3])
        put(img, rx - 1, 18, yellow[0])
        put(img, rx + 1, 18, yellow[0])

    # Thick green book covers projecting at left and right sides as armrests
    def draw_green_cover_armrest(x0, x1, is_left):
        # Outer outline box of thick projecting hardcover (y=9..28)
        hline(img, x0 + 1, x1 - 1, 9, green[0])
        hline(img, x0 + 1, x1 - 1, 28, green[0])
        vline(img, x0, 10, 27, green[0])
        vline(img, x1, 10, 27, green[0])

        # 3/4 Top plane of thick green book cover (y=10..18)
        for y in range(10, 19):
            for x in range(x0 + 1, x1):
                dx = x - (x0 + 1)  # 0..5
                if is_left:
                    if dx == 0:
                        c = green[4]
                    elif dx <= 3:
                        c = green[4] if y <= 13 and dx <= 2 else green[3]
                    else:
                        c = green[2]
                else:
                    if dx == 0:
                        c = green[4]
                    elif dx <= 3:
                        c = green[3]
                    else:
                        c = green[2]
                put(img, x, y, c)

        # Front top bevel ridge of cover (y=19)
        for x in range(x0 + 1, x1):
            put(img, x, 19, green[4] if (is_left or x <= x0 + 3) else green[3])

        # Front vertical thickness of green book cover (y=20..27)
        for y in range(20, 28):
            for x in range(x0 + 1, x1):
                dx = x - (x0 + 1)  # 0..5
                if dx in (2, 3) and 21 <= y <= 26:
                    # Embossed book-board spine edge groove
                    c = green[1] if dx == 3 else green[2]
                elif is_left:
                    c = green[3] if dx == 0 else (green[2] if dx <= 4 else green[1])
                else:
                    c = green[2] if dx <= 1 else green[1]
                put(img, x, y, c)

        # Gilt brass book-corner protectors on the projecting outer cover corners
        if is_left:
            # Top-front outer brass corner
            put(img, x0 + 1, 17, yellow[4])
            put(img, x0 + 1, 18, yellow[5])
            put(img, x0 + 2, 18, yellow[4])
            put(img, x0 + 1, 19, yellow[5])
            put(img, x0 + 2, 19, yellow[4])
            put(img, x0 + 3, 19, yellow[3])
            put(img, x0 + 1, 20, yellow[4])
            put(img, x0 + 2, 20, yellow[3])
            put(img, x0 + 1, 21, yellow[2])
            # Bottom-front outer brass corner
            put(img, x0 + 1, 26, yellow[3])
            put(img, x0 + 1, 27, yellow[4])
            put(img, x0 + 2, 27, yellow[2])
        else:
            # Top-front outer brass corner
            put(img, x1 - 1, 17, yellow[3])
            put(img, x1 - 2, 18, yellow[4])
            put(img, x1 - 1, 18, yellow[3])
            put(img, x1 - 3, 19, yellow[4])
            put(img, x1 - 2, 19, yellow[4])
            put(img, x1 - 1, 19, yellow[3])
            put(img, x1 - 2, 20, yellow[3])
            put(img, x1 - 1, 20, yellow[2])
            put(img, x1 - 1, 21, yellow[2])
            # Bottom-front outer brass corner
            put(img, x1 - 1, 26, yellow[2])
            put(img, x1 - 2, 27, yellow[3])
            put(img, x1 - 1, 27, yellow[2])

    draw_green_cover_armrest(2, 9, True)
    draw_green_cover_armrest(38, 45, False)

    return img


def draw_drum_map_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    floorwood = PAL["floorwood"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    kuro = PAL["kuro"]

    # Contact shadow under sideways drum, stubby feet, and swung-open circular lid
    hline(img, 3, 21, 29, kuro[0])
    hline(img, 5, 19, 30, kuro[1])
    put(img, 2, 29, kuro[1])
    put(img, 22, 29, kuro[1])
    hline(img, 24, 28, 27, kuro[0])
    put(img, 23, 27, kuro[1])
    put(img, 29, 27, kuro[1])
    hline(img, 25, 28, 28, kuro[1])

    # Back portion of stubby darkwood cradle feet
    for fx in (4, 17):
        rect(img, fx, 25, fx + 3, 29, darkwood[0])

    # Broad sideways cylindrical leather drum body (x=2..22)
    # 3/4 top curved barrel extends from back ellipse (cy=11) to front circular rim (cy=19)
    for x in range(2, 23):
        dx = (x - 12.0) / 10.0
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_back = int(round(11.0 - 7.8 * arc))
        y_front = int(round(19.0 - 8.0 * arc))

        for y in range(y_back, max(y_front, 19) + 1):
            if x in (2, 22) or y == y_back:
                put(img, x, y, wood[0])
                continue
            # Circumferential top-left leather shading across the drum cylinder
            if x <= 4:
                c = floorwood[3]
            elif x <= 8:
                c = floorwood[5] if (y_back + 2 <= y <= y_front - 2) else floorwood[4]
            elif x <= 12:
                c = floorwood[4]
            elif x <= 16:
                c = floorwood[3]
            elif x <= 19:
                c = floorwood[2]
            else:
                c = floorwood[1]

            # Stitched leather straps wrapping over the drum cylinder
            if y == y_back + 1 or y in (y_back + 4, y_back + 5):
                if x <= 8:
                    c = wood[4]
                elif x <= 14:
                    c = wood[3]
                elif x <= 18:
                    c = wood[2]
                else:
                    c = wood[1]
            put(img, x, y, c)

        # Brass rivets on the middle leather strap
        y_mid = y_back + 4
        if x == 7:
            put(img, x, y_mid, yellow[5])
        elif x == 12:
            put(img, x, y_mid, yellow[4])
        elif x == 17:
            put(img, x, y_mid, yellow[3])

    # Circular front lid swung aside on the right (foreshortened upright ellipse x=22..30, y=11..26)
    for y in range(11, 27):
        for x in range(22, 31):
            dx = (x - 26.0) / 4.2
            dy = (y - 18.6) / 7.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.74:
                    put(img, x, y, wood[0])
                elif x <= 23:
                    # Thick outer leather rim of swung-open cap
                    put(img, x, y, floorwood[4] if y <= 18 else floorwood[3])
                elif x == 24:
                    # Inner recess lip shadow of hollow lid
                    put(img, x, y, wood[1])
                else:
                    # Recessed circular interior lining of open lid
                    put(img, x, y, floorwood[3] if x >= 28 and 14 <= y <= 22 else floorwood[2])

    # Brass latch tab on far edge of open lid + matching catch loop on left of drum
    put(img, 30, 18, yellow[0])
    put(img, 30, 19, yellow[5])
    put(img, 31, 19, yellow[0])
    put(img, 30, 20, yellow[3])
    put(img, 30, 21, yellow[0])

    put(img, 1, 18, yellow[0])
    put(img, 1, 19, yellow[4])
    put(img, 1, 20, yellow[0])

    # Front circular leather rim & dark hollow interior of the drum (cx=12, cy=19, rx=10, ry=8)
    for y in range(11, 28):
        for x in range(2, 23):
            dx = (x - 12.0) / 10.0
            dy = (y - 19.0) / 8.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.04:
                if d2 >= 0.83:
                    put(img, x, y, wood[0])
                elif d2 >= 0.56:
                    # Stitched leather front collar rim
                    if x + y <= 28:
                        c = floorwood[5] if (x <= 11 and y <= 16) else floorwood[4]
                    elif x + y <= 34:
                        c = floorwood[3]
                    else:
                        c = floorwood[1] if x >= 15 else floorwood[2]
                    put(img, x, y, c)
                elif d2 >= 0.46:
                    put(img, x, y, darkwood[0])
                else:
                    put(img, x, y, darkwood[1] if y >= 23 else darkwood[0])

    # Brass hinges joining right rim of drum to swung-open lid
    for hy in (15, 22):
        put(img, 21, hy, yellow[4])
        put(img, 22, hy, yellow[5])
        put(img, 21, hy + 1, yellow[2])
        put(img, 22, hy + 1, yellow[3])

    # Helper to draw a thick 3D parchment roll inside/poking out of the open drum
    def draw_parchment_roll(cx, cy, with_cord=False):
        # Short 3/4 cylindrical barrel receding back into the drum above the circular scroll face
        for by in (cy - 4, cy - 3, cy - 2):
            for dx in range(-2, 3):
                if dx == -2 or dx == 2:
                    put(img, cx + dx, by, cream[0] if dx == 2 else cream[5])
                elif dx == -1:
                    put(img, cx + dx, by, cream[6])
                elif dx == 0:
                    put(img, cx + dx, by, cream[5])
                else:
                    put(img, cx + dx, by, cream[4])
        if with_cord:
            put(img, cx - 1, cy - 4, red[4])
            put(img, cx, cy - 4, red[3])
            put(img, cx + 1, cy - 4, red[2])

        # 7x7 octagonal-circle scroll end face with spiral parchment swirl
        face = {
            (-1, -3): cream[0], (0, -3): cream[0], (1, -3): cream[0],
            (-2, -2): cream[0], (-1, -2): cream[6], (0, -2): cream[6], (1, -2): cream[5], (2, -2): cream[0],
            (-3, -1): cream[0], (-2, -1): cream[6], (-1, -1): cream[2], (0, -1): cream[1], (1, -1): cream[5], (2, -1): cream[4], (3, -1): cream[0],
            (-3,  0): cream[0], (-2,  0): cream[5], (-1,  0): cream[1], (0,  0): cream[0], (1,  0): cream[5], (2,  0): cream[4], (3,  0): cream[0],
            (-3,  1): cream[0], (-2,  1): cream[5], (-1,  1): cream[4], (0,  1): cream[2], (1,  1): cream[1], (2,  1): cream[3], (3,  1): cream[0],
            (-2,  2): cream[0], (-1,  2): cream[4], (0,  2): cream[4], (1,  2): cream[3], (2,  2): cream[0],
            (-1,  3): cream[0], (0,  3): cream[0], (1,  3): cream[0],
        }
        for (dx, dy), col in face.items():
            put(img, cx + dx, cy + dy, col)

    # Three thick parchment rolls clustered inside and poking slightly forward
    draw_parchment_roll(8, 22, with_cord=False)
    draw_parchment_roll(16, 22, with_cord=False)
    draw_parchment_roll(12, 17, with_cord=True)

    # Re-assert top inner edge of drum collar (y=11..12) so top roll emerges from inside
    hline(img, 9, 15, 11, wood[0])
    hline(img, 9, 12, 12, floorwood[5])
    hline(img, 13, 15, 12, floorwood[4])

    # Front toes of stubby wooden cradle feet holding the sideways drum off the floor
    for fx, lit in ((4, True), (17, False)):
        rect(img, fx, 26, fx + 3, 29, darkwood[0])
        put(img, fx + 1, 26, darkwood[5] if lit else darkwood[4])
        put(img, fx + 2, 26, darkwood[3] if lit else darkwood[2])
        put(img, fx + 1, 27, darkwood[4] if lit else darkwood[3])
        put(img, fx + 2, 27, darkwood[2] if lit else darkwood[1])
        put(img, fx + 1, 28, darkwood[3] if lit else darkwood[2])
        put(img, fx + 2, 28, darkwood[1])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-inkwell-wastebasket", (32, 32), draw_inkwell_wastebasket()),
        ("fa-library-ribbon-spine-settee", (48, 32), draw_ribbon_spine_settee()),
        ("fa-library-drum-map-case", (32, 32), draw_drum_map_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()