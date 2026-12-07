import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ramp_rgba(name):
    return [hex_to_rgb(c) + (255,) for c in PALETTE[name]]


def build_allowed_rgbs():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            allowed.add(hex_to_rgb(h))
    return allowed


def validate_sprite(img, expected_size, allowed_rgbs, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_prisoner_stocks():
    """Draw 48x32 open-frame prisoner stocks in 3/4 top-down view."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = ramp_rgba("wood")
    steel = ramp_rgba("steel")
    ink = ramp_rgba("ink")

    # 1. Ground contact shadows under the two squat oak feet ONLY
    # Keep x=13..34 completely transparent below the beam so the open frame reads unmistakably.
    fill_rect(draw, 2, 30, 11, 30, ink[0])
    fill_rect(draw, 12, 27, 12, 29, ink[0])
    fill_rect(draw, 36, 30, 45, 30, ink[0])
    fill_rect(draw, 47, 27, 47, 29, ink[0])

    # 2. Two squat oak feet (3/4 perspective sleeper sills at left x=1..11 and right x=36..46)
    def draw_oak_foot(x0, x1):
        # Top plane (y=20..25, chamfered back corners at y=20)
        fill_rect(draw, x0 + 1, 20, x1 - 1, 20, wood[0])
        fill_rect(draw, x0, 21, x1, 25, wood[0])
        fill_rect(draw, x0 + 1, 21, x1 - 1, 24, wood[4])

        # Top-left lighting & grain on foot top plane
        fill_rect(draw, x0 + 1, 21, x1 - 3, 22, wood[5])
        fill_rect(draw, x0 + 1, 21, x0 + 3, 21, wood[6])
        fill_rect(draw, x1 - 2, 21, x1 - 1, 24, wood[3])
        set_px(px, w, h, x0 + 2, 23, wood[5])
        set_px(px, w, h, x0 + 3, 24, wood[5])

        # Bright front ridge separating top plane from vertical front face
        fill_rect(draw, x0 + 1, 25, x1 - 3, 25, wood[6])
        fill_rect(draw, x1 - 2, 25, x1 - 1, 25, wood[5])

        # Front vertical face of foot (y=26..29)
        fill_rect(draw, x0, 26, x1, 29, wood[0])
        fill_rect(draw, x0 + 1, 26, x0 + 4, 26, wood[4])
        fill_rect(draw, x0 + 5, 26, x1 - 3, 26, wood[3])
        fill_rect(draw, x1 - 2, 26, x1 - 1, 26, wood[2])

        fill_rect(draw, x0 + 1, 27, x0 + 4, 27, wood[3])
        fill_rect(draw, x0 + 5, 27, x1 - 3, 27, wood[2])
        fill_rect(draw, x1 - 2, 27, x1 - 1, 27, wood[1])

        fill_rect(draw, x0 + 1, 28, x0 + 5, 28, wood[2])
        fill_rect(draw, x0 + 6, 28, x1 - 1, 28, wood[1])

        # End-grain timber check detail on front of foot
        set_px(px, w, h, x0 + 3, 26, wood[5])
        fill_rect(draw, x0 + 4, 27, x0 + 6, 27, wood[1])

    draw_oak_foot(1, 11)
    draw_oak_foot(36, 46)

    # 3. Two upright oak posts set into the low bases (left x=4..8, right x=39..43, y=1..23)
    def draw_upright_post(x0, x1):
        # Top plane of post (y=1..3)
        fill_rect(draw, x0, 1, x1, 3, wood[0])
        set_px(px, w, h, x0 + 1, 2, wood[6])
        set_px(px, w, h, x0 + 2, 2, wood[5])
        set_px(px, w, h, x0 + 3, 2, wood[4])
        set_px(px, w, h, x0 + 1, 3, wood[6])
        set_px(px, w, h, x0 + 2, 3, wood[6])
        set_px(px, w, h, x0 + 3, 3, wood[5])

        # Front & shaded right side of square upright post (y=4..23)
        fill_rect(draw, x0, 4, x0, 23, wood[0])
        fill_rect(draw, x0 + 1, 4, x0 + 1, 22, wood[5])
        fill_rect(draw, x0 + 2, 4, x0 + 2, 22, wood[4])
        fill_rect(draw, x0 + 3, 4, x0 + 3, 22, wood[2])
        fill_rect(draw, x1, 4, x1, 23, wood[0])

        # Vertical oak grain ticks
        for gy in (6, 13, 19):
            set_px(px, w, h, x0 + 1, gy, wood[4])
            set_px(px, w, h, x0 + 2, gy + 1, wood[3])
        for gy in (9, 21):
            set_px(px, w, h, x0 + 3, gy, wood[1])

        # Mortise base seam & small cast shadow onto the top surface of the oak foot
        fill_rect(draw, x0, 23, x1, 23, wood[0])
        set_px(px, w, h, x1 + 1, 22, wood[2])
        set_px(px, w, h, x1 + 1, 23, wood[1])
        set_px(px, w, h, x1 + 2, 23, wood[2])

    draw_upright_post(4, 8)
    draw_upright_post(39, 43)

    # 4. Broad split horizontal plank held between the posts (x=9..38, y=6..18)
    # Top plane of upper plank (y=6..9: 4px visible top plane, ~31% of 13px beam height)
    fill_rect(draw, 9, 6, 38, 6, wood[0])
    fill_rect(draw, 9, 7, 38, 8, wood[5])
    fill_rect(draw, 10, 7, 25, 7, wood[6])
    fill_rect(draw, 34, 7, 38, 8, wood[4])
    set_px(px, w, h, 9, 7, wood[3])
    set_px(px, w, h, 9, 8, wood[3])

    # Wood grain on plank top plane
    fill_rect(draw, 14, 8, 18, 8, wood[4])
    fill_rect(draw, 21, 8, 25, 8, wood[6])
    fill_rect(draw, 28, 8, 32, 8, wood[4])

    # Crisp top-front ridge highlight (y=9)
    fill_rect(draw, 10, 9, 32, 9, wood[6])
    fill_rect(draw, 33, 9, 37, 9, wood[5])
    set_px(px, w, h, 9, 9, wood[4])
    set_px(px, w, h, 38, 9, wood[4])

    # Upper half front face of split plank (y=10..13)
    fill_rect(draw, 9, 10, 33, 11, wood[4])
    fill_rect(draw, 34, 10, 38, 11, wood[3])
    fill_rect(draw, 9, 12, 31, 12, wood[3])
    fill_rect(draw, 32, 12, 38, 12, wood[2])
    fill_rect(draw, 9, 13, 38, 13, wood[2])

    # Wood grain & post-join shading on upper board
    fill_rect(draw, 12, 10, 16, 10, wood[5])
    fill_rect(draw, 18, 11, 20, 11, wood[3])
    fill_rect(draw, 28, 11, 31, 11, wood[5])
    fill_rect(draw, 9, 10, 9, 13, wood[2])
    fill_rect(draw, 38, 10, 38, 13, wood[1])

    # Horizontal split seam across the entire plank (y=14)
    fill_rect(draw, 9, 14, 38, 14, wood[0])

    # Lower half front face of split plank (y=15..18)
    # Top lip of lower plank catches top-left light right under the split
    fill_rect(draw, 10, 15, 29, 15, wood[5])
    fill_rect(draw, 30, 15, 37, 15, wood[4])
    set_px(px, w, h, 9, 15, wood[3])
    set_px(px, w, h, 38, 15, wood[2])

    fill_rect(draw, 10, 16, 23, 16, wood[4])
    fill_rect(draw, 24, 16, 37, 16, wood[3])
    set_px(px, w, h, 9, 16, wood[2])
    set_px(px, w, h, 38, 16, wood[1])

    fill_rect(draw, 9, 17, 29, 17, wood[2])
    fill_rect(draw, 30, 17, 38, 17, wood[1])
    fill_rect(draw, 15, 17, 19, 17, wood[3])

    # Bottom outline of suspended plank (y=18) - open empty background below y=18!
    fill_rect(draw, 9, 18, 38, 18, wood[0])

    # 5. Three holes cut cleanly through the split plank (1 large center neck hole + 2 smaller wrist holes)
    # Center large round neck hole (x=20..27, y=10..16, with bottom bevel highlight at y=17)
    fill_rect(draw, 22, 10, 25, 10, wood[0])
    set_px(px, w, h, 21, 11, wood[0])
    fill_rect(draw, 22, 11, 25, 11, wood[1])  # 3D upper bore thickness visible in 3/4 view
    set_px(px, w, h, 26, 11, wood[0])

    set_px(px, w, h, 20, 12, wood[0])
    set_px(px, w, h, 21, 12, wood[1])
    fill_rect(draw, 22, 12, 25, 12, wood[0])
    set_px(px, w, h, 26, 12, wood[1])
    set_px(px, w, h, 27, 12, wood[0])

    set_px(px, w, h, 20, 13, wood[0])
    set_px(px, w, h, 21, 13, wood[0])
    fill_rect(draw, 22, 13, 25, 13, TRANSPARENT)
    set_px(px, w, h, 26, 13, wood[0])
    set_px(px, w, h, 27, 13, wood[0])

    set_px(px, w, h, 20, 14, wood[0])
    fill_rect(draw, 21, 14, 26, 14, TRANSPARENT)
    set_px(px, w, h, 27, 14, wood[0])

    set_px(px, w, h, 21, 15, wood[0])
    fill_rect(draw, 22, 15, 25, 15, TRANSPARENT)
    set_px(px, w, h, 26, 15, wood[0])

    fill_rect(draw, 22, 16, 25, 16, wood[0])
    fill_rect(draw, 22, 17, 24, 17, wood[5])
    set_px(px, w, h, 25, 17, wood[4])

    # Two smaller round wrist holes centered at xc=15 (left) and xc=32 (right)
    def carve_wrist_hole(xc):
        fill_rect(draw, xc - 1, 12, xc + 1, 12, wood[0])
        for ry in (13, 14):
            set_px(px, w, h, xc - 2, ry, wood[0])
            fill_rect(draw, xc - 1, ry, xc + 1, ry, TRANSPARENT)
            set_px(px, w, h, xc + 2, ry, wood[0])
        fill_rect(draw, xc - 1, 15, xc + 1, 15, wood[0])
        fill_rect(draw, xc - 1, 16, xc, 16, wood[5])
        set_px(px, w, h, xc + 1, 16, wood[4])

    carve_wrist_hole(15)
    carve_wrist_hole(32)

    # 6. Black iron hinge at the left edge (straddling the split at x=3..11, y=10..17)
    # Left cylindrical hinge barrel / pin at x=3..4
    fill_rect(draw, 3, 12, 3, 15, steel[0])
    set_px(px, w, h, 4, 11, steel[0])
    set_px(px, w, h, 4, 12, steel[3])
    set_px(px, w, h, 4, 13, steel[2])
    set_px(px, w, h, 4, 14, steel[0])
    set_px(px, w, h, 4, 15, steel[2])
    set_px(px, w, h, 4, 16, steel[0])

    # Upper hinged iron strap (x=5..11, y=10..13)
    fill_rect(draw, 5, 10, 10, 10, steel[0])
    fill_rect(draw, 5, 11, 10, 11, steel[2])
    fill_rect(draw, 5, 12, 10, 12, steel[1])
    fill_rect(draw, 5, 13, 10, 13, steel[0])
    set_px(px, w, h, 11, 11, steel[0])
    set_px(px, w, h, 11, 12, steel[0])
    set_px(px, w, h, 6, 11, steel[4])  # rivet
    set_px(px, w, h, 9, 11, steel[4])  # rivet

    # Lower hinged iron strap (x=5..11, y=14..17)
    fill_rect(draw, 5, 14, 10, 14, steel[0])
    fill_rect(draw, 5, 15, 10, 15, steel[2])
    fill_rect(draw, 5, 16, 10, 16, steel[1])
    fill_rect(draw, 5, 17, 10, 17, steel[0])
    set_px(px, w, h, 11, 15, steel[0])
    set_px(px, w, h, 11, 16, steel[0])
    set_px(px, w, h, 6, 15, steel[4])  # rivet
    set_px(px, w, h, 9, 15, steel[4])  # rivet

    # Small iron locking hasp on the right seam (x=38..40, y=12..16)
    fill_rect(draw, 38, 12, 40, 16, steel[0])
    set_px(px, w, h, 39, 13, steel[3])
    set_px(px, w, h, 39, 14, steel[1])
    set_px(px, w, h, 39, 15, steel[2])

    return img


def draw_slime_cast():
    """Draw 32x16 collapsed translucent lime-green slime skin in 3/4 top-down view."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    foliage = ramp_rgba("foliage")
    yellow = ramp_rgba("yellow")
    white = ramp_rgba("white")
    ink = ramp_rgba("ink")

    # Column spans (y_top, y_bot) for the lumpy two-lobed slumped mound with 3 bottom goo drips
    col_spans = {
        1: (9, 12),
        2: (7, 13),
        3: (5, 13),
        4: (4, 13),
        5: (3, 14),   # drip lobe 1
        6: (2, 14),
        7: (2, 14),
        8: (1, 13),   # tall slumped left mound crown
        9: (1, 13),
        10: (1, 13),
        11: (1, 14),  # front ooze drip 2 below split
        12: (1, 14),
        13: (2, 14),
        14: (2, 13),
        15: (3, 13),
        16: (4, 12),  # collapsed saddle & waist pinch between the two lobes
        17: (3, 12),
        18: (3, 13),
        19: (2, 14),  # second right mound lobe & drip 3
        20: (2, 14),
        21: (2, 14),
        22: (3, 13),
        23: (4, 13),
        24: (6, 12),
        25: (8, 11),
    }

    mask = set()
    for x, (yt, yb) in col_spans.items():
        for y in range(yt, yb + 1):
            mask.add((x, y))

    # Detached small puddled slime droplet on the ground at right (x=27..30, y=11..13)
    droplet_pixels = [
        (28, 11), (29, 11),
        (27, 12), (28, 12), (29, 12), (30, 12),
        (28, 13), (29, 13),
    ]
    for pt in droplet_pixels:
        mask.add(pt)

    def is_boundary(x, y):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                return True
        return False

    # 1. Soft opaque contact shadow directly underneath the puddled lobes, drips, and droplet
    for (x, y) in mask:
        if (x, y + 1) not in mask and y + 1 < h:
            set_px(px, w, h, x, y + 1, ink[0])
    set_px(px, w, h, 26, 12, ink[0])

    # 2. Base 3D translucent gel volume shading (top-left lit dome -> mid gel -> darker lower/right base)
    for (x, y) in mask:
        if is_boundary(x, y):
            set_px(px, w, h, x, y, foliage[0])
            continue

        yt, yb = col_spans.get(x, (11, 13))
        rel_y = (y - yt) / max(1, (yb - yt))

        # Separate left mound vs right mound lighting centers for clear two-lobed volume
        if x <= 16:
            light_bias = (10.5 - x) * 0.04 - rel_y * 0.85
        else:
            light_bias = (20.0 - x) * 0.05 - rel_y * 0.90 - 0.08

        if light_bias > -0.18:
            shade = foliage[5]
        elif light_bias > -0.45:
            shade = foliage[4]
        elif light_bias > -0.72:
            shade = foliage[3]
        else:
            shade = foliage[2]

        set_px(px, w, h, x, y, shade)

    # Bright lime gel crown areas on top planes of both lobes
    for x in range(6, 13):
        for y in range(2, 5):
            if (x, y) in mask and not is_boundary(x, y):
                set_px(px, w, h, x, y, foliage[5])
    for x in range(7, 11):
        set_px(px, w, h, x, 3, foliage[6])

    for x in range(18, 22):
        for y in range(3, 6):
            if (x, y) in mask and not is_boundary(x, y):
                set_px(px, w, h, x, y, foliage[5])

    # Collapsed saddle fold / crease between left lobe and right lobe
    for (cx, cy, ccol) in [
        (15, 4, foliage[3]),
        (16, 5, foliage[3]),
        (17, 5, foliage[3]),
        (17, 6, foliage[3]),
        (17, 7, foliage[2]),
        (17, 8, foliage[2]),
        (17, 9, foliage[2]),
    ]:
        if (cx, cy) in mask and not is_boundary(cx, cy):
            set_px(px, w, h, cx, cy, ccol)

    # Slumped skin wrinkle on left dome
    set_px(px, w, h, 4, 6, foliage[3])
    set_px(px, w, h, 5, 6, foliage[3])
    set_px(px, w, h, 6, 5, foliage[3])
    set_px(px, w, h, 4, 7, foliage[5])
    set_px(px, w, h, 5, 7, foliage[6])
    set_px(px, w, h, 6, 6, foliage[6])

    # 3. Front split opening: dark hollow interior & raised jagged torn rim
    # Upper crease behind raised torn rim
    for x in range(9, 15):
        set_px(px, w, h, x, 5, foliage[3])

    # Dark hollow cavity visible through the front split (x=9..15, y=7..10)
    for x in range(9, 16):
        set_px(px, w, h, x, 7, foliage[0])
    for x in range(9, 16):
        set_px(px, w, h, x, 8, foliage[0] if x in (9, 10, 15) else foliage[1])
    for x in range(9, 16):
        set_px(px, w, h, x, 9, foliage[1] if x in (9, 10, 15) else foliage[2])
    for x in range(10, 15):
        set_px(px, w, h, x, 10, foliage[1])

    # Raised jagged torn rim curling around the split hollow
    for x in range(8, 13):
        set_px(px, w, h, x, 6, foliage[6])
    for x in range(13, 16):
        set_px(px, w, h, x, 6, foliage[5])
    set_px(px, w, h, 9, 6, yellow[5])
    set_px(px, w, h, 13, 6, foliage[6])

    # Stretchy slime drip & jagged tear teeth hanging from upper rim across dark hollow
    set_px(px, w, h, 11, 7, foliage[5])
    set_px(px, w, h, 11, 8, foliage[4])
    set_px(px, w, h, 11, 9, foliage[6])
    set_px(px, w, h, 14, 7, foliage[4])

    # Left and right curled side lips of the front tear
    set_px(px, w, h, 8, 7, foliage[6])
    set_px(px, w, h, 8, 8, foliage[6])
    set_px(px, w, h, 8, 9, foliage[5])
    set_px(px, w, h, 8, 10, foliage[5])

    set_px(px, w, h, 16, 7, foliage[5])
    set_px(px, w, h, 16, 8, foliage[4])
    set_px(px, w, h, 16, 9, foliage[4])
    set_px(px, w, h, 16, 10, foliage[3])

    # Lower torn rim spilling into front ooze tongue
    set_px(px, w, h, 9, 11, foliage[5])
    set_px(px, w, h, 10, 11, foliage[6])
    set_px(px, w, h, 11, 11, yellow[5])
    set_px(px, w, h, 12, 11, foliage[6])
    set_px(px, w, h, 13, 11, foliage[5])
    set_px(px, w, h, 14, 11, foliage[4])
    set_px(px, w, h, 15, 11, foliage[3])

    # Subsurface translucent gel glow beads inside the 3 oozing bottom drips
    set_px(px, w, h, 6, 11, foliage[4])
    set_px(px, w, h, 6, 12, foliage[6])
    set_px(px, w, h, 7, 12, foliage[5])

    set_px(px, w, h, 12, 12, foliage[5])
    set_px(px, w, h, 12, 13, foliage[4])

    set_px(px, w, h, 20, 11, foliage[4])
    set_px(px, w, h, 20, 12, foliage[6])
    set_px(px, w, h, 21, 12, foliage[5])

    # 4. Internal bubbles trapped inside the translucent green gel
    # Bubble 1 (left lobe belly, x=4..6, y=8..10)
    set_px(px, w, h, 4, 8, yellow[5])
    set_px(px, w, h, 5, 8, foliage[6])
    set_px(px, w, h, 4, 9, foliage[6])
    set_px(px, w, h, 5, 9, foliage[2])
    set_px(px, w, h, 6, 9, foliage[5])
    set_px(px, w, h, 5, 10, foliage[5])

    # Bubble 2 (upper mid dome, x=12..13, y=3..4)
    set_px(px, w, h, 12, 3, yellow[5])
    set_px(px, w, h, 13, 3, foliage[5])
    set_px(px, w, h, 12, 4, foliage[6])
    set_px(px, w, h, 13, 4, foliage[3])

    # Bubble 3 (right lobe interior, x=20..22, y=6..8)
    set_px(px, w, h, 20, 6, white[6])
    set_px(px, w, h, 21, 6, foliage[6])
    set_px(px, w, h, 20, 7, foliage[6])
    set_px(px, w, h, 21, 7, foliage[2])
    set_px(px, w, h, 22, 7, foliage[5])
    set_px(px, w, h, 21, 8, foliage[5])
    set_px(px, w, h, 22, 8, foliage[6])

    # 5. Wet glossy specular highlights on upper-left dome crests & detached droplet
    set_px(px, w, h, 8, 2, white[6])
    set_px(px, w, h, 9, 2, white[6])
    set_px(px, w, h, 10, 2, yellow[5])
    set_px(px, w, h, 7, 3, white[6])
    set_px(px, w, h, 8, 3, yellow[5])
    set_px(px, w, h, 6, 4, yellow[5])

    set_px(px, w, h, 19, 3, white[6])
    set_px(px, w, h, 20, 3, yellow[5])
    set_px(px, w, h, 18, 4, foliage[6])

    # Detached droplet interior gloss
    set_px(px, w, h, 28, 12, yellow[5])
    set_px(px, w, h, 29, 12, foliage[5])

    # Re-enforce darkest ramp shade outline (foliage[0]) on all mask boundaries
    for (x, y) in mask:
        if is_boundary(x, y):
            set_px(px, w, h, x, y, foliage[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgbs = build_allowed_rgbs()

    sprites = [
        ("fa-prisoner-stocks", (48, 32), draw_prisoner_stocks()),
        ("fa-slime-cast", (32, 16), draw_slime_cast()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, allowed_rgbs, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()