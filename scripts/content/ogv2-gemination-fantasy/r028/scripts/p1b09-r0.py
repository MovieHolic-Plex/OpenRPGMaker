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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def new_canvas(w=32, h=32):
    return Image.new("RGBA", (w, h), TRANSPARENT)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return TRANSPARENT


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(img, pts, color):
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def outline_4way(layer, outline_color):
    w, h = layer.size
    filled = set()
    for y in range(h):
        for x in range(w):
            if layer.getpixel((x, y))[3] == 255:
                filled.add((x, y))
    for (x, y) in filled:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in filled:
                layer.putpixel((nx, ny), outline_color)


def composite(dst, src):
    w, h = dst.size
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3] == 255:
                dst.putpixel((x, y), c)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_broccoli_stalk():
    img = new_canvas(32, 32)
    soil = PAL["soil"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    green = PAL["green"]

    # 1. Ground contact shadow (opaque dark soil tones)
    shadow = new_canvas()
    ellipse_fill(shadow, 15.5, 28.5, 5.5, 1.8, soil[0])
    ellipse_fill(shadow, 6.5, 28.2, 4.0, 1.2, soil[0])
    ellipse_fill(shadow, 24.5, 28.2, 4.0, 1.2, soil[0])
    ellipse_fill(shadow, 15.2, 28.5, 3.6, 1.1, soil[1])
    px(shadow, 12, 29, soil[2])
    px(shadow, 18, 29, soil[1])
    px(shadow, 14, 30, soil[0])
    px(shadow, 17, 30, soil[0])
    composite(img, shadow)

    # 2. Two paddle-shaped leaves at ground level
    leaves = new_canvas()
    # Left paddle leaf: narrow petiole (9..12, 25..26) widening into rounded paddle blade (3..8, 23..27)
    rect(leaves, 9, 25, 12, 26, midori[3])
    ellipse_fill(leaves, 5.6, 25.0, 3.1, 2.2, midori[4])
    # Right paddle leaf: narrow petiole (19..22, 25..26) widening into rounded paddle blade (23..28, 23..27)
    rect(leaves, 19, 25, 22, 26, midori[2])
    ellipse_fill(leaves, 25.4, 25.0, 3.1, 2.2, midori[3])

    # Shade 3/4 top planes, curled lower rims, and central midribs before outlining
    for x in range(3, 9):
        if get_px(leaves, x, 23)[3] == 255:
            px(leaves, x, 23, midori[5])
        if get_px(leaves, x, 24)[3] == 255:
            px(leaves, x, 24, midori[5] if x <= 6 else midori[4])
        if get_px(leaves, x, 27)[3] == 255:
            px(leaves, x, 27, midori[2])
    for x in range(5, 12):
        px(leaves, x, 25, midori[6])
    px(leaves, 4, 24, midori[6])

    for x in range(23, 29):
        if get_px(leaves, x, 23)[3] == 255:
            px(leaves, x, 23, midori[4])
        if get_px(leaves, x, 24)[3] == 255:
            px(leaves, x, 24, midori[4] if x <= 26 else midori[3])
        if get_px(leaves, x, 26)[3] == 255:
            px(leaves, x, 26, midori[2])
        if get_px(leaves, x, 27)[3] == 255:
            px(leaves, x, 27, midori[1])
    for x in range(20, 27):
        px(leaves, x, 25, midori[5])

    outline_4way(leaves, midori[0])
    composite(img, leaves)

    # 3. Thick pale-green stalk forking into 3 branches
    stalk = new_canvas()
    # Main thick trunk interior: x=13..18, y=16..27 + rounded base y=28
    rect(stalk, 13, 16, 18, 27, moss[3])
    rect(stalk, 14, 28, 17, 28, moss[2])
    # Center vertical fork interior
    rect(stalk, 14, 9, 17, 16, moss[3])
    # Left diagonal fork arm (keeps x=2..8, y=16..21 completely open underneath left crown)
    poly(stalk, [(13, 19), (13, 16), (9, 13), (7, 13), (7, 14), (11, 18)], moss[3])
    # Right diagonal fork arm (keeps x=23..29, y=16..21 completely open underneath right crown)
    poly(stalk, [(18, 19), (18, 16), (22, 13), (24, 13), (24, 14), (20, 18)], moss[2])

    # Cylindrical top-left lighting & fibrous stem details on main stalk
    for y in range(16, 28):
        px(stalk, 13, y, moss[4])
        px(stalk, 14, y, moss[5])
        px(stalk, 15, y, moss[4])
        px(stalk, 16, y, moss[3])
        px(stalk, 17, y, moss[2])
        px(stalk, 18, y, moss[1])
    px(stalk, 14, 28, moss[4])
    px(stalk, 15, 28, moss[3])
    px(stalk, 16, 28, moss[2])
    px(stalk, 17, 28, moss[1])

    # Leaf-scar details on thick stalk
    px(stalk, 14, 22, moss[3])
    px(stalk, 15, 22, moss[3])
    px(stalk, 14, 23, moss[5])
    px(stalk, 16, 25, moss[2])
    px(stalk, 17, 25, moss[1])

    # Shading on center, left, and right fork arms
    for y in range(10, 16):
        px(stalk, 14, y, moss[4] if y >= 12 else moss[2])
        px(stalk, 15, y, moss[4] if y >= 13 else moss[2])
        px(stalk, 16, y, moss[3] if y >= 13 else moss[1])
        px(stalk, 17, y, moss[1])

    for x, y in ((8, 14), (9, 14), (10, 15), (11, 16), (12, 17)):
        px(stalk, x, y, moss[5])
    for x, y in ((8, 15), (9, 16), (10, 17), (11, 18), (12, 18)):
        if get_px(stalk, x, y)[3] == 255:
            px(stalk, x, y, moss[2])

    for x, y in ((19, 16), (20, 15), (21, 14), (22, 14)):
        if get_px(stalk, x, y)[3] == 255:
            px(stalk, x, y, moss[4])
    for x, y in ((19, 18), (20, 18), (21, 17), (22, 16), (23, 15)):
        if get_px(stalk, x, y)[3] == 255:
            px(stalk, x, y, moss[1])

    outline_4way(stalk, moss[0])
    composite(img, stalk)

    # Helper to render a dark textured broccoli crown dome in 3/4 view
    def make_crown(blobs, hi_pts, mid_crevices, right_bias=False):
        crown = new_canvas()
        for cx, cy, rx, ry in blobs:
            ellipse_fill(crown, cx, cy, rx, ry, green[2])

        # Determine vertical bounds for 3/4 top plane vs front/bottom plane
        ys = [y for y in range(32) for x in range(32) if crown.getpixel((x, y))[3] == 255]
        xs = [x for y in range(32) for x in range(32) if crown.getpixel((x, y))[3] == 255]
        y_min, y_max = min(ys), max(ys)
        x_min, x_max = min(xs), max(xs)
        top_cut = y_min + (y_max - y_min) * 0.52

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if crown.getpixel((x, y))[3] == 255:
                    # Top plane lit from top-left with pebbled floret texture
                    if y <= top_cut and x <= x_max - (2 if right_bias else 1):
                        if (x + y) % 3 != 0:
                            px(crown, x, y, green[3])
                        else:
                            px(crown, x, y, green[2])
                    elif y >= y_max - 1 or x >= x_max - 1:
                        px(crown, x, y, green[1])
                    elif y >= top_cut + 1.2 and (x + y) % 2 == 0:
                        px(crown, x, y, green[1])

        for hx, hy in hi_pts:
            if get_px(crown, hx, hy)[3] == 255:
                px(crown, hx, hy, green[4])
        for cx_p, cy_p in mid_crevices:
            if get_px(crown, cx_p, cy_p)[3] == 255:
                px(crown, cx_p, cy_p, green[0])

        outline_4way(crown, green[0])
        return crown

    # 4. Center dark broccoli crown (x=8..23, y=1..11)
    center_crown = make_crown(
        blobs=[
            (15.5, 5.8, 5.4, 3.4),
            (11.8, 6.2, 2.8, 2.5),
            (19.2, 6.2, 2.8, 2.5),
            (15.5, 4.0, 3.6, 2.1),
            (15.5, 8.0, 3.8, 1.9),
        ],
        hi_pts=[(14, 3), (15, 3), (11, 5), (12, 4), (17, 4), (13, 6), (16, 5)],
        mid_crevices=[(13, 7), (18, 7), (15, 8)],
        right_bias=False,
    )
    composite(img, center_crown)

    # 5. Left side crown (x=1..12, y=7..15) -> leaves y=16..21 open gap under left crown
    left_crown = make_crown(
        blobs=[
            (6.2, 11.5, 4.2, 2.5),
            (3.8, 11.8, 2.1, 2.0),
            (8.8, 11.8, 2.3, 2.1),
            (6.2, 10.0, 2.9, 1.8),
        ],
        hi_pts=[(5, 9), (6, 9), (3, 11), (7, 10), (5, 11)],
        mid_crevices=[(5, 12), (8, 12)],
        right_bias=False,
    )
    composite(img, left_crown)

    # 6. Right side crown (x=19..30, y=7..15) -> leaves y=16..21 open gap under right crown
    right_crown = make_crown(
        blobs=[
            (24.8, 11.5, 4.2, 2.5),
            (27.2, 11.8, 2.1, 2.0),
            (22.2, 11.8, 2.3, 2.1),
            (24.8, 10.0, 2.9, 1.8),
        ],
        hi_pts=[(23, 9), (24, 9), (22, 10), (25, 10)],
        mid_crevices=[(23, 12), (26, 12)],
        right_bias=True,
    )
    composite(img, right_crown)

    return img


def draw_red_pepper_plant():
    img = new_canvas(32, 32)
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    red = PAL["red"]

    # 1. Ground contact shadow tucked cleanly around central stem base
    # so the two hanging peppers' 3-lobed bottoms break the outer silhouette outline cleanly
    shadow = new_canvas()
    ellipse_fill(shadow, 15.5, 28.6, 4.6, 1.6, soil[0])
    ellipse_fill(shadow, 15.2, 28.5, 3.0, 1.0, soil[1])
    px(shadow, 13, 28, soil[2])
    px(shadow, 17, 29, soil[1])
    composite(img, shadow)

    # 2. Forked green plant stem + back pointed leaves of upper crown
    stem = new_canvas()
    # Central main stem interior: x=15..16, y=8..28 (outlines to x=14..17)
    rect(stem, 15, 8, 16, 28, foliage[3])
    for y in range(8, 29):
        px(stem, 15, y, foliage[4] if 14 <= y <= 26 else foliage[2])
        px(stem, 16, y, foliage[2] if 14 <= y <= 26 else foliage[1])

    # Left fork branch arching out and hooking down to left pepper
    poly(stem, [(15, 17), (15, 15), (10, 11), (7, 11), (6, 14), (8, 15), (9, 13), (11, 13)], foliage[3])
    for x, y in ((13, 14), (12, 13), (11, 12), (10, 11), (9, 11), (8, 11), (7, 12)):
        if get_px(stem, x, y)[3] == 255:
            px(stem, x, y, foliage[4])

    # Right fork branch arching out and hooking down to right pepper
    poly(stem, [(16, 17), (16, 15), (21, 12), (24, 12), (25, 15), (23, 16), (22, 14), (20, 14)], foliage[2])
    for x, y in ((18, 14), (19, 13), (20, 13), (21, 12), (22, 12), (23, 12)):
        if get_px(stem, x, y)[3] == 255:
            px(stem, x, y, foliage[3])

    outline_4way(stem, foliage[0])
    composite(img, stem)

    # Back pointed leaves of the small crown (y=1..10)
    back_leaves = new_canvas()
    # Back-left pointed leaf tapering to (6, 3)
    poly(back_leaves, [(14, 8), (11, 4), (6, 3), (9, 7)], foliage[3])
    px(back_leaves, 6, 3, foliage[5])
    px(back_leaves, 8, 4, foliage[4])
    px(back_leaves, 10, 5, foliage[4])
    # Back-right pointed leaf tapering to (25, 3)
    poly(back_leaves, [(17, 8), (20, 4), (25, 3), (22, 7)], foliage[2])
    px(back_leaves, 25, 3, foliage[4])
    px(back_leaves, 23, 4, foliage[3])
    px(back_leaves, 21, 5, foliage[3])
    # Top-center pointed leaf tapering to (15, 2)
    poly(back_leaves, [(14, 7), (13, 4), (15, 2), (17, 4), (16, 7)], foliage[4])
    px(back_leaves, 15, 2, foliage[6])
    px(back_leaves, 15, 3, foliage[5])
    px(back_leaves, 14, 4, foliage[5])

    outline_4way(back_leaves, foliage[0])
    composite(img, back_leaves)

    # Helper to draw a squat 3-lobed red bell pepper in 3/4 view with lobed bottom breaking outline
    def make_squat_pepper(x_left, y_top):
        pep = new_canvas()
        # 11 interior columns (dx = 1..11 -> outer width 13px dx = 0..12)
        # Bottom interior offsets give 3 distinct rounded lobes with 2px notches at dx=4 and dx=8:
        # y_max_outline profile: [y+8, y+9, y+10, y+9, y+8, y+9, y+10, y+9, y+8, y+9, y+10, y+9, y+8]
        col_spans = {
            1: (2, 8),
            2: (1, 9),   # Left lobe peak
            3: (1, 8),
            4: (2, 7),   # Crease notch 1
            5: (1, 8),
            6: (1, 9),   # Center lobe peak
            7: (1, 8),
            8: (2, 7),   # Crease notch 2
            9: (1, 8),
            10: (1, 9),  # Right lobe peak
            11: (2, 8),
        }
        for dx, (dy0, dy1) in col_spans.items():
            for dy in range(dy0, dy1 + 1):
                x = x_left + dx
                y = y_top + dy
                # Base midtone
                c = red[3]
                # 3/4 top shoulder plane (top ~35% of height, dy=1..3) lit from top-left
                if dy <= 3 and dx <= 9:
                    c = red[4]
                # Right & bottom curvature shading
                if dx >= 10 or dy >= dy1:
                    c = red[2]
                if (dx == 11 and dy >= 4) or (dx >= 9 and dy >= dy1):
                    c = red[1]
                # Vertical carpel rib grooves at dx=4 and dx=8
                if dx == 4 and dy >= 3:
                    c = red[2] if dy <= 5 else red[1]
                if dx == 8 and dy >= 3:
                    c = red[1]
                px(pep, x, y, c)

        # Specular glossy highlights on top-left shoulders of the 3 lobes
        px(pep, x_left + 2, y_top + 2, red[5])
        px(pep, x_left + 2, y_top + 3, red[5])
        px(pep, x_left + 3, y_top + 2, red[5])
        px(pep, x_left + 5, y_top + 2, red[5])
        px(pep, x_left + 6, y_top + 2, red[5])
        px(pep, x_left + 6, y_top + 3, red[4])
        px(pep, x_left + 9, y_top + 2, red[4])

        # Recessed dimple shadow around calyx cap
        px(pep, x_left + 6, y_top + 1, red[2])

        outline_4way(pep, red[0])

        # Star-shaped green calyx cap nestled into the 3/4 top dimple
        calyx = new_canvas()
        cx = x_left + 6
        cy = y_top + 1
        rect(calyx, cx - 1, cy - 1, cx + 1, cy, foliage[3])
        px(calyx, cx - 1, cy - 1, foliage[5])
        px(calyx, cx, cy - 1, foliage[4])
        # 3 small pointed green sepals gripping the top of the lobes
        px(calyx, cx - 2, cy, foliage[4])
        px(calyx, cx, cy + 1, foliage[4])
        px(calyx, cx + 2, cy, foliage[2])
        # Pedicel stub rising into the fork hook
        px(calyx, cx, cy - 2, foliage[4])
        # Outline only upper/outer boundary of calyx so it hugs the pepper cleanly
        for sx in range(cx - 3, cx + 4):
            for sy in range(cy - 3, cy + 2):
                if get_px(calyx, sx, sy)[3] == 0:
                    has_nb = any(
                        get_px(calyx, nx, ny)[3] == 255
                        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1))
                    )
                    if has_nb and sy <= cy:
                        px(calyx, sx, sy, foliage[0])
        composite(pep, calyx)
        return pep

    # 3. Two squat red bell peppers hanging low on left (x=1..13, y=15..25) and right (x=18..30, y=16..26)
    left_pepper = make_squat_pepper(1, 15)
    right_pepper = make_squat_pepper(18, 16)
    composite(img, left_pepper)
    composite(img, right_pepper)

    # 4. Front pointed leaves of the small upper crown (y=5..13, clearly above the hanging peppers)
    front_leaves = new_canvas()
    # Mid-left pointed leaf flaring out to sharp tip (3, 9)
    poly(front_leaves, [(14, 9), (10, 6), (3, 9), (9, 10)], foliage[4])
    for lx in range(4, 13):
        px(front_leaves, lx, 8, foliage[5] if lx >= 7 else foliage[6])
    px(front_leaves, 3, 9, foliage[6])
    for lx in range(6, 12):
        if get_px(front_leaves, lx, 10)[3] == 255:
            px(front_leaves, lx, 10, foliage[2])

    # Mid-right pointed leaf flaring out to sharp tip (28, 10)
    poly(front_leaves, [(17, 9), (21, 6), (28, 10), (22, 10)], foliage[3])
    for rx in range(19, 27):
        if get_px(front_leaves, rx, 8)[3] == 255:
            px(front_leaves, rx, 8, foliage[4])
        if get_px(front_leaves, rx, 9)[3] == 255:
            px(front_leaves, rx, 9, foliage[5] if rx <= 23 else foliage[4])
    for rx in range(21, 27):
        if get_px(front_leaves, rx, 10)[3] == 255:
            px(front_leaves, rx, 10, foliage[2])

    # Two small front-facing pointed leaves completing the crown
    poly(front_leaves, [(15, 8), (12, 9), (10, 12), (14, 11)], foliage[5])
    px(front_leaves, 10, 12, foliage[6])
    px(front_leaves, 13, 11, foliage[3])

    poly(front_leaves, [(16, 8), (19, 9), (21, 12), (17, 11)], foliage[4])
    px(front_leaves, 21, 12, foliage[5])
    px(front_leaves, 18, 11, foliage[2])

    outline_4way(front_leaves, foliage[0])
    composite(img, front_leaves)

    return img


def draw_crooked_zucchini():
    img = new_canvas(32, 32)
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # 1. Textured garden soil patch & opaque contact shadows under resting courgettes and blossom
    earth = new_canvas()
    ellipse_fill(earth, 15.5, 24.0, 12.2, 5.2, soil[2])
    ellipse_fill(earth, 8.5, 23.2, 6.2, 4.4, soil[3])
    ellipse_fill(earth, 22.5, 24.5, 6.8, 4.4, soil[2])

    # Soil clod texture & top-left earth lighting
    rng = random.Random(107)
    for y in range(18, 30):
        for x in range(3, 30):
            if earth.getpixel((x, y))[3] == 255:
                v = rng.randint(0, 9)
                if x <= 12 and y >= 21 and v < 3:
                    px(earth, x, y, soil[4])
                elif v == 3:
                    px(earth, x, y, soil[3])
                elif y >= 27 or x >= 25 or v == 4:
                    px(earth, x, y, soil[1])

    # Deep contact shadows directly beneath canopy, back courgette, nearer courgette, and blossom
    ellipse_fill(earth, 14.0, 18.5, 8.0, 2.2, soil[0])
    ellipse_fill(earth, 21.5, 19.8, 7.0, 2.0, soil[0])
    ellipse_fill(earth, 14.0, 25.5, 8.2, 2.2, soil[0])
    ellipse_fill(earth, 25.0, 26.5, 3.6, 2.0, soil[0])
    ellipse_fill(earth, 13.5, 24.8, 7.0, 1.5, soil[1])

    outline_4way(earth, soil[0])
    composite(img, earth)

    # Helper to draw a curved ("crooked") yellow courgette along control points (cx, cy, r)
    def make_courgette(spine_pts, stem_pts, cast_shadow_x_max):
        squash = new_canvas()
        # Interpolate densely between spine points
        samples = []
        for i in range(len(spine_pts) - 1):
            x0, y0, r0 = spine_pts[i]
            x1, y1, r1 = spine_pts[i + 1]
            steps = 12
            for s in range(steps + 1):
                t = s / steps
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

        for sx, sy, sr in samples:
            ellipse_fill(squash, sx, sy, sr, sr * 0.92, yellow[3])

        # Cylindrical 3/4 top-left shading per column
        for x in range(32):
            col_ys = [y for y in range(32) if squash.getpixel((x, y))[3] == 255]
            if not col_ys:
                continue
            y0, y1 = min(col_ys), max(col_ys)
            span = max(1, y1 - y0)
            for y in col_ys:
                rel = (y - y0) / span
                if x <= cast_shadow_x_max and y <= y0 + 1:
                    c = yellow[2]
                elif rel <= 0.28:
                    c = yellow[4]
                elif rel <= 0.62:
                    c = yellow[3]
                elif rel <= 0.85:
                    c = yellow[2]
                else:
                    c = yellow[1]
                px(squash, x, y, c)
            # Specular top-left highlight ridge on sunlit curve
            if x > cast_shadow_x_max and span >= 3 and x % 4 != 0:
                px(squash, x, y0, yellow[5])
                if span >= 4:
                    px(squash, x, y0 + 1, yellow[4])

        outline_4way(squash, yellow[0])

        # Green stem pedicel at neck end
        ped = new_canvas()
        for px_x, px_y, pc in stem_pts:
            px(ped, px_x, px_y, pc)
        outline_4way(ped, foliage[0])
        composite(squash, ped)
        return squash

    # 2. Further long yellow courgette resting on upper-right soil (x=12..29, y=13..21)
    back_courgette = make_courgette(
        spine_pts=[
            (13.5, 15.2, 1.3),
            (17.0, 15.8, 1.6),
            (21.0, 17.2, 2.0),
            (24.8, 18.2, 2.3),
            (27.0, 18.2, 1.9),
        ],
        stem_pts=[
            (12, 15, foliage[3]),
            (13, 15, foliage[4]),
            (12, 16, foliage[2]),
        ],
        cast_shadow_x_max=19,
    )
    composite(img, back_courgette)

    # 3. Canopy of deeply notched courgette leaves (y=1..16, x=1..28)
    canopy = new_canvas()

    # Thick pale-green prickly petioles at crown center
    rect(canopy, 10, 10, 15, 14, moss[2])
    px(canopy, 11, 11, moss[4])
    px(canopy, 12, 12, moss[4])
    px(canopy, 13, 12, moss[3])

    # Leaf A: Top-back 3-lobed notched leaf (x=10..21, y=2..9)
    poly(canopy, [(14, 9), (10, 5), (12, 5), (15, 2), (18, 5), (20, 5), (16, 9)], foliage[4])
    poly(canopy, [(14, 9), (10, 6), (11, 4), (13, 6)], foliage[4])
    poly(canopy, [(16, 9), (20, 6), (19, 4), (17, 6)], foliage[3])
    for vy in range(3, 9):
        px(canopy, 15, vy, foliage[6] if vy <= 5 else foliage[5])

    # Leaf B: Top-left broad notched leaf (x=2..12, y=3..10) with explicit V-notches
    poly(canopy, [(11, 9), (8, 4), (7, 6), (2, 4), (4, 7), (3, 9), (8, 9)], foliage[4])
    poly(canopy, [(9, 9), (7, 3), (9, 4), (11, 7)], foliage[5])
    # Top-left bright highlights & branching pale vein
    for lx, ly in ((3, 5), (4, 5), (5, 5), (7, 4), (8, 4), (5, 6)):
        if get_px(canopy, lx, ly)[3] == 255:
            px(canopy, lx, ly, foliage[5])
    for vx, vy in ((10, 8), (9, 7), (7, 6), (5, 5), (3, 4), (8, 5), (5, 7)):
        px(canopy, vx, vy, foliage[6])

    # Leaf C: Right overhanging notched leaf (x=15..27, y=6..13) with deep notches on upper & lower margins
    poly(canopy, [(15, 10), (19, 6), (20, 8), (24, 7), (26, 9), (23, 10), (23, 12), (20, 10), (18, 12)], foliage[3])
    for rx, ry in ((17, 8), (18, 7), (19, 7), (23, 8), (24, 8)):
        if get_px(canopy, rx, ry)[3] == 255:
            px(canopy, rx, ry, foliage[4])
    for rx, ry in ((18, 12), (19, 11), (22, 11), (23, 12), (25, 10)):
        if get_px(canopy, rx, ry)[3] == 255:
            px(canopy, rx, ry, foliage[2])
    for vx, vy in ((16, 10), (18, 9), (20, 9), (22, 9), (24, 9)):
        px(canopy, vx, vy, foliage[5])

    # Leaf D: Front-left overhanging notched leaf (x=2..14, y=10..15) sheltering nearer courgette neck
    poly(canopy, [(12, 10), (7, 10), (2, 13), (5, 13), (7, 15), (9, 13), (12, 15), (14, 12)], foliage[4])
    for fx, fy in ((4, 12), (5, 11), (6, 11), (7, 11), (8, 11), (9, 11)):
        if get_px(canopy, fx, fy)[3] == 255:
            px(canopy, fx, fy, foliage[5])
    for fx, fy in ((7, 15), (8, 14), (11, 14), (12, 15), (13, 14)):
        if get_px(canopy, fx, fy)[3] == 255:
            px(canopy, fx, fy, foliage[2])
    for vx, vy in ((11, 11), (9, 12), (7, 12), (5, 12), (3, 13), (7, 13), (11, 13)):
        px(canopy, vx, vy, foliage[6])

    outline_4way(canopy, foliage[0])
    composite(img, canopy)

    # 4. Nearer crooked yellow courgette resting across foreground soil (x=4..22, y=16..27)
    near_courgette = make_courgette(
        spine_pts=[
            (6.5, 17.8, 1.3),
            (7.8, 20.2, 1.6),
            (10.0, 22.2, 2.0),
            (13.5, 23.6, 2.4),
            (17.2, 24.0, 2.5),
            (20.2, 23.6, 2.0),
        ],
        stem_pts=[
            (5, 16, foliage[3]),
            (6, 16, foliage[4]),
            (5, 17, foliage[2]),
            (6, 17, foliage[3]),
        ],
        cast_shadow_x_max=8,
    )
    composite(img, near_courgette)

    # 5. Single vibrant orange blossom flaring from the tip of the nearer courgette (x=20..30, y=19..29)
    blossom = new_canvas()
    # Ribbed corolla base joined to fruit tip at (21..23, 22..25)
    rect(blossom, 21, 23, 23, 24, orange[3])
    px(blossom, 22, 22, orange[4])
    px(blossom, 22, 25, orange[2])

    # 5 flaring star-trumpet petals opening right/front-right
    # Top-left flaring petal
    poly(blossom, [(23, 23), (24, 20), (25, 22)], orange[4])
    px(blossom, 24, 20, orange[5])
    # Top-right flaring petal
    poly(blossom, [(24, 23), (27, 20), (28, 20), (27, 23)], orange[4])
    px(blossom, 28, 20, orange[5])
    px(blossom, 27, 21, orange[5])
    # Far-right flaring petal
    poly(blossom, [(25, 23), (29, 24), (26, 25)], orange[3])
    px(blossom, 29, 24, orange[4])
    px(blossom, 28, 24, orange[4])
    # Bottom-right flaring petal
    poly(blossom, [(24, 25), (27, 25), (28, 28), (25, 27)], orange[3])
    px(blossom, 27, 27, orange[2])
    px(blossom, 28, 28, orange[4])
    # Front-lower curling petal
    poly(blossom, [(23, 25), (25, 26), (23, 28), (22, 26)], orange[3])
    px(blossom, 23, 27, orange[4])

    # Deep trumpet throat & glowing golden stamen inside
    rect(blossom, 24, 23, 26, 25, orange[1])
    px(blossom, 24, 23, orange[2])
    px(blossom, 26, 23, orange[2])
    px(blossom, 25, 24, yellow[5])
    px(blossom, 26, 24, yellow[4])

    outline_4way(blossom, orange[0])
    composite(img, blossom)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-broccoli-stalk": draw_broccoli_stalk(),
        "fa-garden-red-pepper-plant": draw_red_pepper_plant(),
        "fa-garden-crooked-zucchini": draw_crooked_zucchini(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()