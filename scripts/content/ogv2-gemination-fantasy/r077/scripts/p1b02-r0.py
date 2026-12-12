import math
import os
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


PALETTE = {
    name: [hex_to_rgb(c) + (255,) for c in cols]
    for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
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
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_cork_slab_pack():
    """
    fa-cork-slab-pack (32x32):
    Three thick slabs of russet cork stand edgewise in a leather harness,
    with ragged tops at different heights and one broad strap dangling to the ground.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Contact shadow under the slabs and dangling strap
    for x in range(5, 27):
        px(img, x, 27, C("pavement", 0))
    for x in range(6, 25):
        px(img, x, 26, C("ink", 0))
    for x in range(6, 23):
        px(img, x, 28, C("pavement", 0))
    # Shadow under dangling broad strap on the ground
    for x in range(17, 29):
        px(img, x, 30, C("pavement", 0))
    for x in range(18, 28):
        px(img, x, 29, C("ink", 0))

    # 2. Slab 1 (Back slab - tallest, x=8..27)
    top1 = [3, 2, 2, 3, 2, 3, 2, 1, 2, 3, 2, 2, 3, 4, 2, 2, 3, 3, 4, 4]
    for i, x in enumerate(range(8, 28)):
        t = top1[i]
        b = 24
        px(img, x, t, C("aka", 0))
        # Top plane (3px thick cork edge)
        for dy in (1, 2, 3):
            y = t + dy
            if x in (8, 27):
                px(img, x, y, C("aka", 0))
            else:
                col = C("aka", 6) if x < 18 else C("aka", 5)
                if dy == 1 and x in (10, 14, 15, 22):
                    col = C("aka", 7)
                elif dy == 2 and x in (12, 17, 21, 24):
                    col = C("aka", 3)
                px(img, x, y, col)
        # Front upper portion & right side edge of Slab 1
        for y in range(t + 4, b + 1):
            if x == 8 or x == 27 or y == b:
                px(img, x, y, C("aka", 0))
            elif x >= 25:
                # Shaded right-side thickness of Slab 1
                col = C("aka", 2) if x == 25 else C("aka", 1)
                if (x + y) % 5 == 0:
                    col = C("aka", 1)
                px(img, x, y, col)
            else:
                col = C("aka", 4) if y == t + 4 else C("aka", 3)
                px(img, x, y, col)

    # 3. Slab 2 (Middle slab - medium height, x=6..25)
    top2 = [8, 7, 6, 6, 7, 8, 7, 6, 6, 7, 7, 6, 7, 8, 7, 6, 7, 8, 8, 9]
    for i, x in enumerate(range(6, 26)):
        t = top2[i]
        b = 25
        # Cast shadow 1px onto Slab 1 above
        if 9 <= x <= 26:
            px(img, x, t - 1, C("aka", 2))
        px(img, x, t, C("aka", 0))
        # Top plane (3px thick cork edge)
        for dy in (1, 2, 3):
            y = t + dy
            if x in (6, 25):
                px(img, x, y, C("aka", 0))
            else:
                col = C("aka", 6) if x < 15 else C("aka", 5)
                if dy == 1 and x in (8, 9, 13, 17):
                    col = C("aka", 7)
                elif dy == 2 and x in (11, 16, 20, 22):
                    col = C("aka", 3)
                px(img, x, y, col)
        # Body and right-side thickness of Slab 2
        for y in range(t + 4, b + 1):
            if x == 6 or x == 25 or y == b:
                px(img, x, y, C("aka", 0))
            elif x >= 23:
                col = C("aka", 2) if x == 23 else C("aka", 1)
                if (x * 3 + y) % 6 == 0:
                    col = C("aka", 3) if x == 23 else C("aka", 1)
                px(img, x, y, col)
            else:
                col = C("aka", 5) if y == t + 4 and x < 16 else C("aka", 3)
                px(img, x, y, col)

    # 4. Slab 3 (Front slab - shortest ragged top, broad porous cork front face, x=4..23)
    top3 = [12, 11, 11, 10, 11, 12, 11, 10, 10, 11, 12, 10, 11, 12, 11, 10, 11, 12, 12, 13]
    bot3 = [26, 26, 27, 26, 26, 27, 27, 26, 26, 27, 26, 26, 27, 27, 26, 26, 27, 26, 26, 26]
    for i, x in enumerate(range(4, 24)):
        t = top3[i]
        b = bot3[i]
        if 7 <= x <= 24:
            px(img, x, t - 1, C("aka", 2))
        px(img, x, t, C("aka", 0))
        # Top plane (3px thick cork edge)
        for dy in (1, 2, 3):
            y = t + dy
            if x in (4, 23):
                px(img, x, y, C("aka", 0))
            else:
                col = C("aka", 6) if x < 14 else C("aka", 5)
                if dy == 3 and x < 15:
                    col = C("aka", 7) if x in (6, 7, 11, 12) else C("aka", 6)
                elif dy == 2 and x in (8, 13, 18, 20):
                    col = C("aka", 3)
                px(img, x, y, col)
        # Broad front face & right thickness edge of Slab 3
        for y in range(t + 4, b + 1):
            if x == 4 or x == 23 or y == b:
                px(img, x, y, C("aka", 0))
            elif x >= 21:
                col = C("aka", 3) if x == 21 and y < 19 else C("aka", 2)
                if x == 22:
                    col = C("aka", 1)
                px(img, x, y, col)
            else:
                # Top-left to bottom-right lighting across russet cork face
                lum = (18 - x) + (22 - y)
                if lum > 11:
                    col = C("aka", 5)
                elif lum > 3:
                    col = C("aka", 4)
                else:
                    col = C("aka", 3)
                # Cork bark lenticels and porous texture
                r = rng.random()
                if r < 0.14:
                    col = C("aka", 2)
                elif r < 0.22 and lum > 4:
                    col = C("aka", 6)
                px(img, x, y, col)

    # Extra organic cork cracks/pores on front slab
    for cx, cy in [(6, 19), (7, 19), (12, 15), (13, 19), (14, 19), (11, 24), (15, 14)]:
        px(img, cx, cy, C("aka", 2))
        px(img, cx, cy + 1, C("aka", 5))

    # 5. Dark Saddle-Leather Harness wrapping all 3 slabs
    # Left & right vertical straps stepping over the 3 ragged slab tops
    def draw_v_strap_segment(x_left, y0, y1):
        for y in range(y0, y1 + 1):
            px(img, x_left, y, C("darkwood", 0))
            px(img, x_left + 1, y, C("wood", 4) if y % 3 != 0 else C("wood", 5))
            px(img, x_left + 2, y, C("darkwood", 3))
            px(img, x_left + 3, y, C("darkwood", 0))

    # Left vertical strap stepping forward across Slab 1 -> Slab 2 -> Slab 3 -> front face
    draw_v_strap_segment(11, 2, 6)
    draw_v_strap_segment(9, 6, 10)
    draw_v_strap_segment(7, 10, 26)
    px(img, 8, 6, C("darkwood", 1))
    px(img, 10, 6, C("darkwood", 1))
    px(img, 8, 10, C("darkwood", 1))

    # Right vertical strap stepping forward across Slab 1 -> Slab 2 -> Slab 3 -> front face
    draw_v_strap_segment(20, 3, 7)
    draw_v_strap_segment(18, 7, 11)
    draw_v_strap_segment(16, 11, 25)

    # Horizontal harness straps (upper y=15..17, lower y=21..23 on front, stepping up on right side)
    for y_base in (15, 21):
        for x in range(4, 28):
            step = 0
            if x >= 25:
                step = -2
            elif x >= 23:
                step = -1
            yb = y_base + step
            if x in (4, 27):
                px(img, x, yb, C("darkwood", 0))
                px(img, x, yb + 1, C("darkwood", 2))
                px(img, x, yb + 2, C("darkwood", 0))
            else:
                px(img, x, yb, C("darkwood", 0))
                top_sh = C("wood", 5) if x < 16 else C("wood", 4)
                if x >= 22:
                    top_sh = C("darkwood", 3)
                px(img, x, yb + 1, top_sh)
                px(img, x, yb + 2, C("darkwood", 0))

    # Steel harness buckles on left (x=7..10, y=15..17) and right (x=16..19, y=15..18)
    for bx in (7, 10):
        for by in range(15, 18):
            px(img, bx, by, C("steel", 4) if bx == 7 else C("steel", 2))
    px(img, 8, 15, C("steel", 6))
    px(img, 9, 15, C("steel", 5))
    px(img, 8, 17, C("steel", 3))
    px(img, 9, 17, C("steel", 2))

    # Right main buckle from which the broad strap dangles
    rect(img, 15, 14, 20, 18, C("steel", 1))
    rect(img, 16, 15, 19, 17, C("darkwood", 2))
    for bx in range(15, 20):
        px(img, bx, 14, C("steel", 6) if bx < 18 else C("steel", 4))
        px(img, bx, 18, C("steel", 3))
    px(img, 15, 15, C("steel", 6))
    px(img, 15, 16, C("steel", 5))
    px(img, 17, 16, C("steel", 6))  # buckle prong

    # 6. One Broad Strap dangling from the front-right buckle down onto the ground
    # Vertical/curved drop (4-5px wide: x=15..19, y=18..27)
    dangling_rows = [
        (18, 15, 19),
        (19, 15, 19),
        (20, 15, 19),
        (21, 15, 19),
        (22, 16, 20),
        (23, 16, 20),
        (24, 16, 20),
        (25, 16, 21),
        (26, 17, 22),
    ]
    for y, xl, xr in dangling_rows:
        px(img, xl, y, C("darkwood", 0))
        px(img, xl + 1, y, C("wood", 5))
        for xm in range(xl + 2, xr):
            px(img, xm, y, C("wood", 4) if xm == xl + 2 else C("wood", 3))
        px(img, xr, y, C("darkwood", 0))

    # Broad strap curling flat forward-right on the ground (y=27..30, x=17..29)
    for x in range(17, 29):
        y_top = 26 if x < 21 else 27
        px(img, x, y_top, C("darkwood", 0))
        px(img, x, y_top + 1, C("wood", 5) if x < 25 else C("wood", 4))
        px(img, x, y_top + 2, C("wood", 4) if x < 23 else C("darkwood", 3))
        px(img, x, y_top + 3, C("darkwood", 0))

    # Punched buckle holes along the dangling broad strap
    for hx, hy in [(17, 20), (18, 22), (18, 24), (20, 27), (23, 28), (25, 28)]:
        px(img, hx, hy, C("darkwood", 0))

    # Steel strap chape / metal tip at the end of the broad strap (x=27..29, y=27..29)
    px(img, 28, 27, C("steel", 1))
    px(img, 28, 28, C("steel", 6))
    px(img, 29, 28, C("steel", 4))
    px(img, 29, 29, C("steel", 1))
    px(img, 28, 29, C("steel", 2))

    return img


def draw_round_bread_wallet():
    """
    fa-round-bread-wallet (32x16):
    A flat round leather wallet lies open like a clam, with a scored rye loaf
    filling one half and the empty russet flap spread forward.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under both round clam halves
    for x in range(3, 17):
        px(img, x, 11, C("ink", 0))
    for x in range(5, 16):
        px(img, x, 12, C("pavement", 0))
    for x in range(13, 29):
        px(img, x, 14, C("ink", 0))
    for x in range(15, 28):
        px(img, x, 15, C("pavement", 0))

    # 2. Empty Russet Flap spread forward (centered at cx=21.2, cy=9.6, rx=8.0, ry=3.7)
    cx2, cy2, rx2, ry2 = 21.2, 9.6, 8.0, 3.7
    flap_pts = set()
    for y in range(5, 15):
        for x in range(12, 30):
            d = math.hypot((x - cx2) / rx2, (y - cy2) / ry2)
            if d <= 1.0:
                flap_pts.add((x, y))

    # Leather thickness rim underneath front edge of empty flap
    for x, y in sorted(flap_pts):
        if (x, y + 1) not in flap_pts and y >= 9:
            px(img, x, y + 1, C("aka", 0))
            px(img, x, y, C("aka", 2) if x < 22 else C("aka", 1))

    # Top plane & stitched recessed interior of the empty russet flap
    for x, y in sorted(flap_pts):
        d = math.hypot((x - cx2) / rx2, (y - cy2) / ry2)
        is_edge = any(
            (x + dx, y + dy) not in flap_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if y >= 11 and (x, y + 1) not in flap_pts:
                # Front bevel above the 1px thickness outline
                px(img, x, y, C("aka", 3) if x < 21 else C("aka", 2))
            else:
                px(img, x, y, C("aka", 0))
        elif d > 0.66:
            # Raised round russet leather perimeter rim with stitch dots
            lit_rim = (x - cx2) + (y - cy2) * 1.6 < 0.5
            if (x + y) % 2 == 0 and 0.70 < d < 0.88:
                col = C("aka", 6) if lit_rim else C("aka", 5)
            else:
                col = C("aka", 5) if lit_rim else C("aka", 3)
            px(img, x, y, col)
        else:
            # Recessed flat empty russet interior well
            if (x - cx2) + (y - cy2) * 1.8 < -1.8:
                col = C("aka", 3)  # Cast shadow inside top-left rim lip
            elif (x - cx2) + (y - cy2) < 1.5:
                col = C("aka", 4)
            else:
                col = C("aka", 5)
            px(img, x, y, col)

    # Tiny scattered bread crumbs inside the empty flap near the hinge
    px(img, 18, 9, C("cream", 4))
    px(img, 20, 10, C("cream", 3))

    # Front snap/clasp tab on the empty flap's front edge (x=22..25, y=13..15)
    rect(img, 22, 13, 25, 14, C("aka", 4))
    px(img, 22, 14, C("aka", 0))
    px(img, 25, 14, C("aka", 0))
    px(img, 22, 15, C("aka", 0))
    px(img, 23, 15, C("aka", 0))
    px(img, 24, 15, C("aka", 0))
    px(img, 23, 14, C("straw", 5))  # brass button stud
    px(img, 24, 14, C("straw", 3))

    # 3. Back Clam Wallet Half (leather base cradling the rye loaf, cx=9.5, cy=7.4, rx=7.8, ry=3.6)
    cx1, cy1, rx1, ry1 = 9.5, 7.4, 7.8, 3.6
    base_pts = set()
    for y in range(3, 13):
        for x in range(1, 18):
            d = math.hypot((x - cx1) / rx1, (y - cy1) / ry1)
            if d <= 1.0:
                base_pts.add((x, y))

    for x, y in sorted(base_pts):
        if (x, y + 1) not in base_pts and y >= 7:
            px(img, x, y + 1, C("aka", 0))
        is_edge = any(
            (x + dx, y + dy) not in base_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if y >= 8 and (x, y + 1) not in base_pts:
                px(img, x, y, C("aka", 3) if x < 10 else C("aka", 2))
            else:
                px(img, x, y, C("aka", 0))
        else:
            px(img, x, y, C("aka", 5) if x < 7 else C("aka", 3))

    # Matching clasp loop on front-left rim of back wallet half
    px(img, 6, 11, C("aka", 0))
    px(img, 7, 11, C("straw", 4))
    px(img, 8, 11, C("aka", 0))
    px(img, 7, 12, C("aka", 0))

    # Clam-shell hinge crease joining the two round leather halves (x=13..17, y=6..10)
    hinge_line = [(13, 10), (14, 9), (15, 8), (16, 7), (17, 6)]
    for hx, hy in hinge_line:
        px(img, hx, hy, C("aka", 1))
        px(img, hx + 1, hy, C("aka", 5))
        if hy + 1 <= 11:
            px(img, hx, hy + 1, C("aka", 2))

    # 4. Plump Scored Rye Loaf filling the back half (x=3..16, dome y=1..9)
    loaf_pts = set()
    for y in range(1, 10):
        for x in range(3, 17):
            # Plump upper dome + tucked lower base
            ry_eff = 4.6 if y <= 5 else 3.9
            d = math.hypot((x - 9.5) / 6.7, (y - 5.4) / ry_eff)
            if d <= 1.0:
                loaf_pts.add((x, y))

    for x, y in sorted(loaf_pts):
        is_edge = any(
            (x + dx, y + dy) not in loaf_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if y >= 8:
                # Tucked seam where loaf meets the russet leather rim
                px(img, x, y, C("aka", 1) if x >= 9 else C("cha", 1))
            else:
                px(img, x, y, C("cha", 0))
        else:
            # 3/4 top-left lighting on round baked rye crust
            light = (12.5 - x) * 0.9 + (6.5 - y) * 1.4
            if light > 5.5:
                col = C("cedar", 5)
            elif light > 2.8:
                col = C("cha", 6)
            elif light > 0.2:
                col = C("cha", 5)
            elif light > -2.5:
                col = C("cha", 4)
            else:
                col = C("cha", 3) if y < 8 else C("cha", 2)
            px(img, x, y, col)

    # Light flour dusting on the rye crust
    for fx, fy in [(5, 3), (6, 2), (5, 5), (10, 2), (8, 7)]:
        px(img, fx, fy, C("cream", 4))

    # Three crisp diagonal baker's score marks revealing pale rye crumb
    scores = [
        [(6, 4), (7, 3), (8, 2)],
        [(8, 6), (9, 5), (10, 4), (11, 3)],
        [(11, 7), (12, 6), (13, 5)],
    ]
    for slash in scores:
        for i, (sx, sy) in enumerate(slash):
            px(img, sx, sy, C("cream", 5) if i < 2 else C("cream", 4))
            # Baked darker split crust lip alongside the score
            if (sx, sy + 1) in loaf_pts and sx < 14:
                px(img, sx, sy + 1, C("cha", 3))
            if (sx - 1, sy) in loaf_pts and i == 0:
                px(img, sx - 1, sy, C("cha", 3))

    return img


def draw_camp_moccasin_mending_stool():
    """
    fa-camp-moccasin-mending-stool (32x32):
    A low birch stool has a broad oval seat and a single tan moccasin
    stretched toe-up over a blunt wooden horn projecting from its front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadows under the 4 stool legs and projecting moccasin
    for sx in range(2, 7):
        px(img, sx, 20, C("pavement", 0))
    px(img, 3, 20, C("ink", 0))
    px(img, 4, 20, C("ink", 0))

    for sx in range(25, 30):
        px(img, sx, 20, C("pavement", 0))
    px(img, 27, 20, C("ink", 0))
    px(img, 28, 20, C("ink", 0))

    for sx in range(4, 10):
        px(img, sx, 25, C("ink", 0))
        px(img, sx, 26, C("pavement", 0))

    for sx in range(23, 29):
        px(img, sx, 25, C("ink", 0))
        px(img, sx, 26, C("pavement", 0))

    # Ground shadow beneath the suspended horn and toe-up moccasin heel
    for sx in range(14, 23):
        px(img, sx, 29, C("pavement", 0))
    for sx in range(15, 22):
        px(img, sx, 28, C("ink", 0))
    for sx in range(16, 21):
        px(img, sx, 30, C("pavement", 0))

    # 2. Back low birch legs & side stretcher rungs
    for y in range(11, 21):
        # Back-left leg (x=3..5)
        xl = 4 if y < 16 else 3
        px(img, xl, y, C("cream", 0))
        px(img, xl + 1, y, C("cream", 2) if y > 14 else C("cream", 1))
        px(img, xl + 2, y, C("cream", 0))
        if y == 20:
            px(img, xl + 1, y, C("cream", 0))

        # Back-right leg (x=26..28)
        xr = 25 if y < 16 else 26
        px(img, xr, y, C("cream", 0))
        px(img, xr + 1, y, C("cream", 1))
        px(img, xr + 2, y, C("cream", 0))
        if y == 20:
            px(img, xr + 1, y, C("cream", 0))

    # Side stretcher bars connecting front & back legs
    for x in range(4, 8):
        px(img, x, 17, C("cream", 0))
        px(img, x, 18, C("cream", 3))
        px(img, x, 19, C("cream", 0))
    for x in range(24, 28):
        px(img, x, 17, C("cream", 0))
        px(img, x, 18, C("cream", 2))
        px(img, x, 19, C("cream", 0))

    # 3. Front low birch legs (splayed, pale creamy birch with bark lenticels)
    for y in range(14, 26):
        # Front-left leg
        xl = 6 if y < 19 else 5
        px(img, xl, y, C("cream", 0))
        px(img, xl + 1, y, C("cream", 5) if y > 16 else C("cream", 3))
        px(img, xl + 2, y, C("cream", 3) if y > 16 else C("cream", 1))
        px(img, xl + 3, y, C("cream", 0))
        if y == 25:
            px(img, xl + 1, y, C("cream", 0))
            px(img, xl + 2, y, C("cream", 0))

        # Front-right leg
        xr = 23 if y < 19 else 24
        px(img, xr, y, C("cream", 0))
        px(img, xr + 1, y, C("cream", 4) if y > 16 else C("cream", 2))
        px(img, xr + 2, y, C("cream", 2) if y > 16 else C("cream", 1))
        px(img, xr + 3, y, C("cream", 0))
        if y == 25:
            px(img, xr + 1, y, C("cream", 0))
            px(img, xr + 2, y, C("cream", 0))

    # Dark horizontal birch bark lenticel flecks on legs
    px(img, 6, 18, C("cream", 1))
    px(img, 6, 22, C("cream", 1))
    px(img, 25, 19, C("cream", 1))
    px(img, 26, 22, C("cream", 1))

    # 4. Broad Oval Birch Seat (cx=15.5, cy=8.5, rx=13.2, ry=4.5, plus 3px front thickness)
    cx, cy, rx, ry = 15.5, 8.5, 13.2, 4.5
    seat_top = set()
    for y in range(3, 15):
        for x in range(2, 30):
            if math.hypot((x - cx) / rx, (y - cy) / ry) <= 1.0:
                seat_top.add((x, y))

    # 3px thick plank edge below the top oval
    seat_side = set()
    for x, y in seat_top:
        for dy in (1, 2, 3):
            if (x, y + dy) not in seat_top:
                seat_side.add((x, y + dy))

    for x, y in sorted(seat_side):
        is_bottom = (x, y + 1) not in seat_side
        is_left = (x - 1, y) not in seat_side and (x - 1, y) not in seat_top
        is_right = (x + 1, y) not in seat_side and (x + 1, y) not in seat_top
        if is_bottom or is_left or is_right:
            px(img, x, y, C("cream", 0))
        else:
            if x < 11:
                col = C("cream", 4) if (x + y) % 3 != 0 else C("cream", 3)
            elif x < 21:
                col = C("cream", 3) if y < 14 else C("cream", 2)
            else:
                col = C("cream", 1) if x > 25 else C("cream", 2)
            px(img, x, y, col)

    # Top plane of broad oval birch seat
    for x, y in sorted(seat_top):
        out_up = (x, y - 1) not in seat_top
        out_left = (x - 1, y) not in seat_top
        out_right = (x + 1, y) not in seat_top
        out_down = (x, y + 1) not in seat_top
        if (out_up or (out_left and y <= 9) or (out_right and y <= 9)):
            px(img, x, y, C("cream", 0))
        elif out_down:
            # Crisp 3/4 bevel rim separating top plane from front plank face
            if x in (2, 29):
                px(img, x, y, C("cream", 0))
            elif x < 17:
                px(img, x, y, C("cream", 6) if x < 11 else C("cream", 5))
            else:
                px(img, x, y, C("cream", 3))
        else:
            lum = (16.0 - x) * 0.6 + (9.0 - y) * 1.5
            if lum > 7.5:
                col = C("cream", 6)
            elif lum > 2.5:
                col = C("cream", 5)
            elif lum > -4.5:
                col = C("cream", 4)
            else:
                col = C("cream", 3)
            # Subtle pale birch grain streaks
            if y in (6, 9, 11) and (x + y * 2) % 7 in (0, 1) and 5 < x < 26:
                col = C("cream", 3) if lum <= 3.0 else C("cream", 4)
            px(img, x, y, col)

    # Four wedged leg-tenon pegs visible on top of the birch seat
    for tx, ty in [(6, 7), (24, 7), (7, 10), (23, 10)]:
        px(img, tx, ty, C("cream", 2))
        px(img, tx + 1, ty, C("cream", 3))

    # 5. Stout Blunt Wooden Horn projecting from the front of the birch stool
    # Mounted into front plank at x=10..14, y=13..17, curving forward-down (y=18..23)
    # and bending upward into the open moccasin cuff.
    # Mounting socket wedge on stool front
    rect(img, 10, 13, 14, 16, C("wood", 0))
    rect(img, 11, 14, 13, 16, C("wood", 3))
    px(img, 11, 14, C("wood", 5))
    px(img, 12, 14, C("wood", 4))

    # Curved hardwood horn neck projecting forward before entering moccasin cuff
    horn_rows = [
        (16, 10, 14),
        (17, 10, 15),
        (18, 10, 15),
        (19, 10, 16),
        (20, 11, 16),
        (21, 11, 16),
        (22, 12, 16),
        (23, 13, 16),
    ]
    for y, xl, xr in horn_rows:
        px(img, xl, y, C("wood", 0))
        px(img, xl + 1, y, C("wood", 6) if y < 20 else C("wood", 5))
        for xm in range(xl + 2, xr):
            sh = C("wood", 4) if xm == xl + 2 else C("wood", 2)
            px(img, xm, y, sh)
        px(img, xr, y, C("wood", 0) if y < 19 else C("wood", 1))
    px(img, 12, 23, C("wood", 0))
    px(img, 13, 24, C("wood", 0))
    px(img, 14, 24, C("wood", 0))

    # 6. Single Tan Moccasin stretched toe-up over the upturned blunt wooden horn
    # Silhouette rows (y -> (x_left, x_right)):
    # - Blunt upturned rounded toe at y=11..16 (x=16..22), overlapping front of seat
    # - Instep & arch indentation at y=17..22 (right edge dips to x=21 at arch!)
    # - Open ankle cuff on left at y=18..24 (x=13..15) swallowing the wooden horn
    # - Soft rounded heel cup at bottom y=23..28 (x=15..22)
    mocc_spans = {
        11: (18, 20),
        12: (17, 21),
        13: (16, 22),
        14: (16, 22),
        15: (16, 22),
        16: (15, 22),
        17: (15, 22),
        18: (14, 21),
        19: (13, 21),
        20: (13, 21),
        21: (13, 21),
        22: (14, 21),
        23: (14, 22),
        24: (15, 22),
        25: (15, 22),
        26: (16, 22),
        27: (16, 21),
        28: (17, 20),
    }
    mocc_pts = set()
    for y, (xl, xr) in mocc_spans.items():
        for x in range(xl, xr + 1):
            mocc_pts.add((x, y))

    for x, y in sorted(mocc_pts):
        is_edge = any(
            (x + dx, y + dy) not in mocc_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Leave left ankle opening un-outlined directly across the entering horn shaft
            if x == 13 and 19 <= y <= 21:
                px(img, x, y, C("wood", 4) if y == 20 else C("wood", 2))
            else:
                px(img, x, y, C("cedar", 0))
        else:
            # Top-left lit buckskin tan shading stretched taut over the blunt horn
            if y <= 14 and x <= 19:
                col = C("cedar", 6)
            elif x <= 17 and y <= 18:
                col = C("cedar", 5)
            elif x >= 20:
                # Shaded wrap-around sole side on the right
                col = C("cedar", 2) if x == 21 else C("cedar", 3)
            elif y >= 25:
                # Lower heel cup shading
                col = C("cedar", 3) if x <= 18 else C("cedar", 2)
            else:
                col = C("cedar", 4)
            px(img, x, y, col)

    # Dark interior ankle opening wrapping tightly around the entering wooden horn shaft
    px(img, 14, 20, C("wood", 5))
    px(img, 14, 21, C("wood", 4))
    px(img, 14, 22, C("wood", 2))
    px(img, 15, 20, C("darkwood", 0))
    px(img, 15, 21, C("darkwood", 1))
    px(img, 15, 22, C("darkwood", 0))

    # Folded rawhide ankle cuff rim around the opening
    for cy_cuff, cx_cuff in [(18, 15), (19, 15), (19, 16), (20, 16), (21, 16), (22, 16), (23, 15), (23, 16)]:
        px(img, cx_cuff, cy_cuff, C("cedar", 5) if cy_cuff <= 20 else C("cedar", 3))
    # Tiny rawhide lace knot at top of ankle collar
    px(img, 15, 17, C("cedar", 6))
    px(img, 16, 18, C("cream", 5))

    # Gathered U-shaped moccasin vamp seam & russet mending stitches on the upturned toe
    u_seam = [(17, 17), (17, 15), (18, 13), (19, 13), (20, 14), (20, 16), (19, 18)]
    for sx, sy in u_seam:
        px(img, sx, sy, C("cedar", 2))
    # Bright whip-stitches & contrasting russet mending stitches along the toe seam
    px(img, 17, 16, C("cream", 5))
    px(img, 18, 13, C("cream", 5))
    px(img, 20, 15, C("aka", 5))
    px(img, 20, 17, C("aka", 4))
    # Specular stretch highlight right over the blunt horn tip inside the toe
    px(img, 18, 12, C("cedar", 6))
    px(img, 19, 12, C("cedar", 6))
    px(img, 18, 14, C("cedar", 5))
    px(img, 19, 15, C("cedar", 5))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cork-slab-pack", (32, 32), draw_cork_slab_pack()),
        ("fa-round-bread-wallet", (32, 16), draw_round_bread_wallet()),
        ("fa-camp-moccasin-mending-stool", (32, 32), draw_camp_moccasin_mending_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()