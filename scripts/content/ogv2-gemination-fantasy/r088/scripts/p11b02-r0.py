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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def pset(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def rect_fill(img, x0, y0, x1, y1, hex_color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(hex_color))


def validate_sprite(img, expected_size=(48, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette")


def draw_birch_wheel(img, cx, cy):
    cedar = PALETTE["cedar"]
    # 1px shifted back cylinder rim for 3/4 top-down wheel thickness
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                bx, by = cx - 1 + dx, cy + dy
                is_edge = False
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (dx + ndx) ** 2 + (dy + ndy) ** 2 > 20:
                        is_edge = True
                        break
                if is_edge:
                    pset(img, bx, by, cedar[0])
                else:
                    pset(img, bx, by, cedar[5] if (dx + dy < 0) else cedar[2])

    # Main front solid birch wheel face
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            dist2 = dx * dx + dy * dy
            if dist2 <= 20:
                wx, wy = cx + dx, cy + dy
                is_edge = False
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (dx + ndx) ** 2 + (dy + ndy) ** 2 > 20:
                        is_edge = True
                        break
                if is_edge:
                    if dx <= 0 and dy <= 0 and (dx + dy <= -3):
                        pset(img, wx, wy, cedar[6])
                    else:
                        pset(img, wx, wy, cedar[0])
                else:
                    if dist2 >= 12:
                        # Outer carved rim bevel
                        if dx + dy <= -2:
                            pset(img, wx, wy, cedar[6])
                        elif dx + dy <= 1:
                            pset(img, wx, wy, cedar[5])
                        else:
                            pset(img, wx, wy, cedar[2])
                    else:
                        # Solid wood grain interior
                        if dy == -2 and dx <= 1:
                            pset(img, wx, wy, cedar[6])
                        elif dx + dy < 0:
                            pset(img, wx, wy, cedar[5])
                        elif dx + dy <= 1:
                            pset(img, wx, wy, cedar[4])
                        else:
                            pset(img, wx, wy, cedar[3])

    # Central wooden axle hub peg
    pset(img, cx - 1, cy - 1, cedar[6])
    pset(img, cx, cy - 1, cedar[5])
    pset(img, cx + 1, cy - 1, cedar[3])
    pset(img, cx - 1, cy, cedar[5])
    pset(img, cx, cy, cedar[4])
    pset(img, cx + 1, cy, cedar[1])
    pset(img, cx - 1, cy + 1, cedar[3])
    pset(img, cx, cy + 1, cedar[1])
    pset(img, cx + 1, cy + 1, cedar[0])


def draw_split_pod_linen_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fol = PALETTE["foliage"]
    wht = PALETTE["white"]
    cedar = PALETTE["cedar"]
    asp = PALETTE["asphalt"]
    pav = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under wheels and cart chassis
    rect_fill(img, 9, 28, 39, 29, pav[0])
    rect_fill(img, 11, 29, 19, 30, asp[0])
    rect_fill(img, 29, 29, 37, 30, asp[0])
    rect_fill(img, 17, 28, 31, 29, asp[0])
    pset(img, 10, 29, pav[0])
    pset(img, 20, 29, pav[0])
    pset(img, 28, 29, pav[0])
    pset(img, 38, 29, pav[0])

    # 2. Low birch wood undercarriage chassis & left pull-bar
    rect_fill(img, 9, 21, 38, 24, cedar[0])
    rect_fill(img, 10, 21, 37, 22, cedar[5])
    rect_fill(img, 10, 23, 37, 23, cedar[3])
    # Short birch pull-handle shaft on left end
    rect_fill(img, 1, 14, 6, 16, cedar[0])
    rect_fill(img, 2, 14, 6, 14, cedar[6])
    rect_fill(img, 2, 15, 6, 15, cedar[4])
    rect_fill(img, 1, 13, 2, 17, cedar[0])
    pset(img, 1, 14, cedar[6])
    pset(img, 1, 15, cedar[5])
    pset(img, 1, 16, cedar[3])

    # 3. Back half of the open green pea pod
    for x in range(4, 45):
        u = (x - 24) / 20.0
        yb = int(round(2 + 6 * (u * u)))
        pset(img, x, yb, fol[0])
        # 3/4 top rim surface of back pod wall
        pset(img, x, yb + 1, fol[6] if x <= 27 else fol[5])
        pset(img, x, yb + 2, fol[5] if x <= 25 else fol[4])
        # Concave inner green cavity wall
        for y in range(yb + 3, 16):
            if y == yb + 3:
                pset(img, x, y, fol[2])
            else:
                pset(img, x, y, fol[1])

    # 4. Neatly folded plain white towels stacked flat inside the open pod
    # Three flat rectangular towel stacks side-by-side (left, taller center, right)

    # Left flat towel stack (x = 10..18, y = 7..14)
    rect_fill(img, 10, 7, 18, 7, wht[0])
    for y in range(8, 15):
        pset(img, 10, y, wht[0])
    # Flat top face of top folded towel
    rect_fill(img, 11, 8, 17, 8, wht[6])
    pset(img, 18, 8, wht[5])
    rect_fill(img, 11, 9, 13, 9, wht[6])
    rect_fill(img, 14, 9, 17, 9, wht[5])
    pset(img, 18, 9, wht[4])
    # Crisp horizontal layered front folds (plain flat stacked sheets, zero roundness)
    rect_fill(img, 11, 10, 17, 10, wht[6])
    pset(img, 18, 10, wht[4])
    rect_fill(img, 11, 11, 17, 11, wht[2])
    pset(img, 18, 11, wht[1])
    rect_fill(img, 11, 12, 17, 12, wht[5])
    pset(img, 18, 12, wht[3])
    rect_fill(img, 11, 13, 18, 13, wht[1])
    rect_fill(img, 11, 14, 18, 14, wht[4])

    # Right flat towel stack (x = 30..38, y = 7..14)
    rect_fill(img, 30, 7, 38, 7, wht[0])
    for y in range(8, 15):
        pset(img, 38, y, wht[0])
    # Flat top face of top folded towel
    rect_fill(img, 30, 8, 35, 8, wht[5])
    rect_fill(img, 36, 8, 37, 8, wht[4])
    rect_fill(img, 30, 9, 34, 9, wht[5])
    rect_fill(img, 35, 9, 37, 9, wht[4])
    # Crisp horizontal layered front folds
    rect_fill(img, 30, 10, 36, 10, wht[5])
    pset(img, 37, 10, wht[4])
    rect_fill(img, 30, 11, 36, 11, wht[2])
    pset(img, 37, 11, wht[1])
    rect_fill(img, 30, 12, 36, 12, wht[4])
    pset(img, 37, 12, wht[3])
    rect_fill(img, 30, 13, 37, 13, wht[1])
    rect_fill(img, 30, 14, 37, 14, wht[3])
    # Soft 1px contact shadow cast by taller center stack onto right stack
    for y in range(8, 14):
        pset(img, 30, y, wht[3] if y in (8, 9, 10, 12) else wht[1])

    # Center flat towel stack (x = 19..29, y = 5..15, one towel higher)
    rect_fill(img, 19, 5, 29, 5, wht[0])
    for y in range(6, 16):
        pset(img, 19, y, wht[0])
        pset(img, 29, y, wht[0])
    # Broad flat top plane
    rect_fill(img, 20, 6, 27, 6, wht[6])
    pset(img, 28, 6, wht[5])
    rect_fill(img, 20, 7, 24, 7, wht[6])
    rect_fill(img, 25, 7, 28, 7, wht[5])
    rect_fill(img, 20, 8, 22, 8, wht[6])
    rect_fill(img, 23, 8, 27, 8, wht[5])
    pset(img, 28, 8, wht[4])
    # Crisp horizontal stacked towel folds
    rect_fill(img, 20, 9, 27, 9, wht[6])
    pset(img, 28, 9, wht[5])
    rect_fill(img, 20, 10, 27, 10, wht[2])
    pset(img, 28, 10, wht[1])
    rect_fill(img, 20, 11, 27, 11, wht[5])
    pset(img, 28, 11, wht[4])
    rect_fill(img, 20, 12, 27, 12, wht[1])
    pset(img, 28, 12, wht[0])
    rect_fill(img, 20, 13, 27, 13, wht[4])
    pset(img, 28, 13, wht[3])
    rect_fill(img, 20, 14, 28, 14, wht[2])

    # 5. Front half of the curved green pea pod hull
    rib_cols = {13, 14, 20, 21, 27, 28, 34, 35}
    for x in range(4, 45):
        u = (x - 24) / 20.0
        yf = int(round(15 - 4 * (u * u)))
        ybot = int(round(22 - 9 * (u * u)))

        if 7 <= x <= 41:
            pset(img, x, yf - 1, fol[0])

        # Bright 3/4 upper lip of the front green pod half
        pset(img, x, yf, fol[6] if x <= 26 else fol[5])
        if yf + 1 < ybot:
            pset(img, x, yf + 1, fol[5] if x <= 23 else fol[4])

        span = max(1, ybot - (yf + 2))
        for y in range(yf + 2, ybot):
            rel = (y - (yf + 2)) / span
            if rel < 0.35:
                idx = 4
            elif rel < 0.72:
                idx = 3
            else:
                idx = 2
            if x in rib_cols and rel < 0.75:
                idx = min(5, idx + 1)
            if x > 35:
                idx = max(1, idx - 1)
            if y == ybot - 1 and 12 <= x <= 36:
                idx = 1
            pset(img, x, y, fol[idx])

        pset(img, x, ybot, fol[0])

    # Pointed pea-pod stem & calyx curl on the left end (x = 2..5, y = 7..13)
    pset(img, 4, 8, fol[0])
    pset(img, 4, 9, fol[6])
    pset(img, 4, 10, fol[5])
    pset(img, 4, 11, fol[4])
    pset(img, 4, 12, fol[2])
    pset(img, 3, 7, fol[0])
    pset(img, 3, 8, fol[6])
    pset(img, 3, 9, fol[5])
    pset(img, 3, 10, fol[3])
    pset(img, 3, 11, fol[0])
    pset(img, 2, 7, fol[0])
    pset(img, 2, 8, fol[5])
    pset(img, 2, 9, fol[0])
    pset(img, 5, 7, fol[0])
    pset(img, 5, 8, fol[5])

    # Pointed pea-pod curled tip on the right end (x = 44..46, y = 7..12)
    pset(img, 44, 8, fol[0])
    pset(img, 44, 9, fol[5])
    pset(img, 44, 10, fol[4])
    pset(img, 44, 11, fol[2])
    pset(img, 44, 12, fol[0])
    pset(img, 45, 7, fol[0])
    pset(img, 45, 8, fol[5])
    pset(img, 45, 9, fol[4])
    pset(img, 45, 10, fol[2])
    pset(img, 45, 11, fol[0])
    pset(img, 46, 7, fol[0])
    pset(img, 46, 8, fol[4])
    pset(img, 46, 9, fol[0])

    # Birch cradle clasps connecting pod hull to wheels
    for bx in (14, 32):
        rect_fill(img, bx, 20, bx + 2, 22, cedar[0])
        pset(img, bx + 1, 20, cedar[6])
        pset(img, bx + 1, 21, cedar[4])

    # 6. Pair of solid wooden birch wheels
    draw_birch_wheel(img, 15, 25)
    draw_birch_wheel(img, 33, 25)

    return img


def draw_maple_seed_fire_screen():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cha = PALETTE["cha"]
    dw = PALETTE["darkwood"]
    org = PALETTE["orange"]
    asp = PALETTE["asphalt"]
    pav = PALETTE["pavement"]

    # Single winged maple seed (samara) carving bitmap (10x13: fx = 0..9, ry = 0..12)
    # R: bright stiff leading wing ridge, W: papery wing blade, V: subtle wing vein,
    # H: plump seed highlight, C: plump seed core, D: seed shade, s: carved relief drop-shadow
    samara_rows = [
        "..........",  # ry=0 (top inner frame groove)
        "......RW..",  # ry=1 (wing tip)
        ".....RWWWs",  # ry=2
        ".....RWVWs",  # ry=3
        "....RWWVWs",  # ry=4
        "....RWVWs.",  # ry=5
        "...RWWVWs.",  # ry=6
        "...RWVWs..",  # ry=7
        "...RWWs...",  # ry=8 (pinched samara neck)
        ".HHCs.....",  # ry=9 (plump seed pod top)
        ".HCDs.....",  # ry=10 (plump seed pod middle)
        "CCDDs.....",  # ry=11 (seed pod bottom + tiny pedicel stem at fx=0)
        ".sss......",  # ry=12 (relief shadow below seed)
    ]

    # Three tall flat rectangular wooden panels arranged in a 3/4 accordion zig-zag (/ \ /)
    panels = [
        # (x_start, z_shifts_per_col, lit_facing_left)
        (3, [4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0], True),
        (17, [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4], False),
        (31, [4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0, 0, 0], True),
    ]

    # 1. Floor contact shadow pads under the four short feet & faint broken floor shadow
    rect_fill(img, 2, 30, 7, 30, asp[0])
    pset(img, 1, 30, pav[0])
    pset(img, 8, 30, pav[0])

    rect_fill(img, 15, 27, 19, 27, asp[0])
    pset(img, 14, 27, pav[0])
    pset(img, 20, 27, pav[0])

    rect_fill(img, 28, 30, 33, 30, asp[0])
    pset(img, 27, 30, pav[0])
    pset(img, 34, 30, pav[0])

    rect_fill(img, 41, 27, 45, 27, asp[0])
    pset(img, 40, 27, pav[0])
    pset(img, 46, 27, pav[0])

    # 2. Draw each of the three tall flat wooden panels
    for p_idx, (x0, shifts, is_lit) in enumerate(panels):
        frame_main = cha[5] if is_lit else cha[4]
        frame_dark = cha[4] if is_lit else cha[3]
        frame_deep = cha[3] if is_lit else cha[2]
        top_main = cha[6] if is_lit else cha[5]
        top_hi = cha[7] if is_lit else cha[6]
        field_bg = cha[2] if is_lit else cha[1]
        field_groove = cha[1] if is_lit else dw[1]

        # Relief colors for the carved single maple seed
        seed_map = {
            "R": cha[7] if is_lit else cha[6],
            "W": cha[6] if is_lit else cha[5],
            "V": cha[4] if is_lit else cha[3],
            "H": cha[7] if is_lit else cha[6],
            "C": cha[5] if is_lit else cha[4],
            "D": cha[3] if is_lit else cha[2],
            "s": cha[1] if is_lit else dw[1],
        }

        for dx in range(14):
            x = x0 + dx
            s = shifts[dx]

            # 3/4 visible top plane of the thick wooden panel frame (y = 1+s .. 5+s)
            pset(img, x, 1 + s, cha[0])
            pset(img, x, 2 + s, top_hi if (dx % 4 != 3) else top_main)
            pset(img, x, 3 + s, top_main)
            pset(img, x, 4 + s, top_main if dx < 10 else frame_main)
            pset(img, x, 5 + s, top_hi)

            # Tall flat front face (y = 6+s .. 23+s)
            is_outer_left = (p_idx == 0 and dx == 0)
            is_outer_right = (p_idx == 2 and dx == 13)
            is_hinge_seam = (p_idx > 0 and dx == 0)

            for y in range(6 + s, 23 + s):
                if is_outer_left or is_outer_right:
                    pset(img, x, y, cha[0])
                elif is_hinge_seam:
                    pset(img, x, y, cha[0] if (y - s) % 2 == 0 else dw[2])
                elif dx == 1:
                    # Left vertical wooden stile
                    pset(img, x, y, top_main if p_idx == 0 else frame_main)
                elif dx == 12:
                    # Right vertical wooden stile
                    pset(img, x, y, frame_dark)
                elif dx == 13:
                    # Right stile bevel into fold
                    pset(img, x, y, frame_deep)
                else:
                    # Horizontal top rail, recessed carved field, and horizontal bottom rail
                    if y == 6 + s:
                        pset(img, x, y, frame_main)
                    elif y == 7 + s:
                        pset(img, x, y, frame_deep)
                    elif y == 21 + s:
                        # 3/4 lit top ledge of bottom frame rail
                        pset(img, x, y, top_main)
                    elif y == 22 + s:
                        pset(img, x, y, frame_dark)
                    else:
                        # Recessed wooden field (fx = 0..9, ry = 0..12)
                        fx = dx - 2
                        ry = y - (8 + s)
                        ch = samara_rows[ry][fx]
                        if ch in seed_map:
                            pset(img, x, y, seed_map[ch])
                        else:
                            if ry == 0 or fx == 0:
                                pset(img, x, y, field_groove)
                            else:
                                # Subtle vertical wood grain in flat panel background
                                grain = field_bg
                                if fx in (4, 8) and (ry % 4 == 2):
                                    grain = cha[3] if is_lit else cha[2]
                                pset(img, x, y, grain)

            # Bottom outline of the wooden panel frame
            pset(img, x, 23 + s, cha[0])

    # 3. Small warm copper-brass hinges joining the three folding panels
    for hx, hs in ((16, 0), (30, 4)):
        for hy_off in (9, 18):
            hy = hy_off + hs
            pset(img, hx, hy, org[4])
            pset(img, hx + 1, hy, org[3])
            pset(img, hx, hy + 1, org[2])
            pset(img, hx + 1, hy + 1, org[0])

    # 4. Short wooden feet under the four vertical frame posts (with clear air gap between feet)
    # Foot 1: Front-left post (x = 3..6, panel bottom at y = 27) + stabilizing front-left toe
    rect_fill(img, 2, 28, 6, 29, cha[0])
    pset(img, 2, 28, cha[6])
    pset(img, 3, 28, cha[6])
    pset(img, 4, 28, cha[5])
    pset(img, 5, 28, cha[3])

    # Foot 2: Back-left hinge post (x = 15..18, panel bottom at y = 23)
    rect_fill(img, 15, 24, 18, 26, cha[0])
    pset(img, 16, 24, cha[5])
    pset(img, 17, 24, cha[3])
    pset(img, 16, 25, cha[5])
    pset(img, 17, 25, cha[3])

    # Foot 3: Front-right hinge post (x = 29..32, panel bottom at y = 27)
    rect_fill(img, 29, 28, 32, 29, cha[0])
    pset(img, 30, 28, cha[6])
    pset(img, 31, 28, cha[4])

    # Foot 4: Back-right post (x = 41..45, panel bottom at y = 23) + stabilizing right toe
    rect_fill(img, 41, 24, 44, 26, cha[0])
    rect_fill(img, 44, 25, 45, 26, cha[0])
    pset(img, 42, 24, cha[5])
    pset(img, 43, 24, cha[3])
    pset(img, 42, 25, cha[4])
    pset(img, 43, 25, cha[3])
    pset(img, 44, 25, cha[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-split-pod-linen-cart": draw_split_pod_linen_cart(),
        "fa-elven-maple-seed-fire-screen": draw_maple_seed_fire_screen(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (48, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()