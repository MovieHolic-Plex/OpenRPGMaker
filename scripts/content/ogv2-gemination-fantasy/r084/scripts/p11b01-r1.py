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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_peach_pit_rocking_chair():
    """Draw fa-fairy-peach-pit-strainer (32x32):
    3/4 top-down small rocking chair with a big carved wrinkled peach-pit backrest,
    wooden armrests & legs, a tufted pink cushion seat, and two parallel curved wooden rockers.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    pink = PAL["pink"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under both rockers and chair footprint
    hline(img, 4, 12, 29, pave[0])
    hline(img, 4, 11, 30, pave[0])
    hline(img, 5, 10, 30, ink[0])

    hline(img, 19, 27, 29, pave[0])
    hline(img, 19, 26, 30, pave[0])
    hline(img, 20, 25, 30, ink[0])

    hline(img, 12, 18, 29, pave[0])
    hline(img, 9, 13, 28, pave[0])
    hline(img, 23, 27, 28, pave[0])

    # 2. Back legs & side stretchers (behind foreground elements)
    # Back-left leg (x=9..11, y=20..27)
    for y in range(20, 28):
        px(img, 9, y, cedar[0])
        px(img, 10, y, cedar[3] if y < 24 else cedar[4])
        px(img, 11, y, cedar[0])

    # Back-right leg (x=24..26, y=18..27)
    for y in range(18, 28):
        px(img, 24, y, cedar[0])
        px(img, 25, y, cedar[2] if y < 24 else cedar[3])
        px(img, 26, y, cedar[0])

    # Left side stretcher connecting front-left leg (x=6,y=25) to back-left leg (x=10,y=23)
    side_left = [(7, 25), (8, 24), (9, 24)]
    for sx, sy in side_left:
        px(img, sx, sy - 1, cedar[0])
        px(img, sx, sy, cedar[3])
        px(img, sx, sy + 1, cedar[0])

    # Right side stretcher connecting front-right leg (x=21,y=25) to back-right leg (x=25,y=23)
    side_right = [(22, 25), (23, 24), (24, 24)]
    for sx, sy in side_right:
        px(img, sx, sy - 1, cedar[0])
        px(img, sx, sy, cedar[2])
        px(img, sx, sy + 1, cedar[0])

    # 3. Carved wrinkled peach-pit chair back (y=1..15)
    pit_spans = {
        1: (16, 18),
        2: (14, 20),
        3: (12, 22),
        4: (11, 23),
        5: (10, 24),
        6: (9, 25),
        7: (9, 26),
        8: (9, 26),
        9: (9, 26),
        10: (9, 26),
        11: (9, 26),
        12: (9, 25),
        13: (9, 25),
        14: (10, 24),
        15: (10, 23),
    }
    pit_mask = set()
    for y, (x0, x1) in pit_spans.items():
        for x in range(x0, x1 + 1):
            pit_mask.add((x, y))

    for (x, y) in pit_mask:
        x0, x1 = pit_spans[y]
        is_border = any(
            (x + dx, y + dy) not in pit_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, aka[0])
        else:
            # 3/4 top bevel rim (top 2px along upper arch)
            top_dist = 0
            while (x, y - top_dist - 1) in pit_mask:
                top_dist += 1
            right_dist = x1 - x

            if top_dist <= 2 and x <= 21 and y <= 8:
                if x <= 17 and top_dist == 1:
                    px(img, x, y, aka[7])
                else:
                    px(img, x, y, aka[6])
            elif right_dist == 1:
                px(img, x, y, aka[1])
            elif right_dist == 2 and y >= 5:
                px(img, x, y, aka[2])
            else:
                # Base dome shading across front face of peach stone
                val = (x - 10) * 0.55 + (y - 3) * 0.6
                if val < 4.2:
                    px(img, x, y, aka[5])
                elif val < 8.5:
                    px(img, x, y, aka[4])
                else:
                    px(img, x, y, aka[3])

    # Asymmetric branching carved peach-pit furrows & sunlit ridges (no facial symmetry)
    deep_furrows = [
        (13, 5), (12, 6), (11, 7), (12, 8),
        (17, 4), (16, 5), (16, 6), (15, 7), (14, 8), (14, 9), (13, 10), (12, 11),
        (17, 7), (18, 8), (19, 9),
        (21, 5), (20, 6), (21, 7), (20, 8), (21, 9), (20, 10), (19, 11), (18, 12),
        (15, 11), (16, 12), (11, 10),
    ]
    mid_furrows = [
        (14, 5), (11, 8), (15, 6), (14, 10), (18, 7), (20, 9), (17, 12), (15, 12),
    ]
    ridge_highlights = [
        (13, 6), (12, 7), (13, 8),
        (17, 5), (17, 6), (16, 8), (15, 9), (14, 11),
        (19, 8), (21, 6), (22, 8), (21, 10), (20, 11), (16, 11),
    ]
    for fx, fy in mid_furrows:
        if (fx, fy) in pit_mask:
            px(img, fx, fy, aka[2])
    for fx, fy in deep_furrows:
        if (fx, fy) in pit_mask:
            px(img, fx, fy, aka[1])
    for rx, ry in ridge_highlights:
        if (rx, ry) in pit_mask:
            px(img, rx, ry, aka[6] if rx <= 17 and ry <= 9 else aka[5])

    # Wooden backrest side mounting posts clasping the peach pit into the chair frame
    for y in range(11, 15):
        px(img, 8, y, cedar[0])
        px(img, 9, y, cedar[5] if y <= 12 else cedar[4])
        px(img, 10, y, cedar[0])
    px(img, 9, 10, cedar[0])

    for y in range(11, 16):
        px(img, 24, y, cedar[0])
        px(img, 25, y, cedar[3] if y <= 12 else cedar[2])
        px(img, 26, y, cedar[0])
    px(img, 25, 10, cedar[0])

    # 4. Wooden seat apron / under-frame (y=17..22)
    # Front horizontal seat rail (x=5..22, y=21..22)
    hline(img, 5, 22, 22, cedar[0])
    px(img, 5, 21, cedar[0])
    px(img, 22, 21, cedar[0])
    for x in range(6, 22):
        px(img, x, 21, cedar[5] if x < 11 else (cedar[4] if x < 17 else cedar[3]))

    # Receding right side wooden apron (x=22..26, y=17..21)
    apron_right = [
        (22, 20, cedar[3]),
        (23, 19, cedar[2]), (23, 20, cedar[2]), (23, 21, cedar[0]),
        (24, 18, cedar[2]), (24, 19, cedar[1]), (24, 20, cedar[0]),
        (25, 17, cedar[1]), (25, 18, cedar[1]), (25, 19, cedar[0]),
        (26, 17, cedar[0]), (26, 18, cedar[0]),
    ]
    for ax, ay, col in apron_right:
        px(img, ax, ay, col)

    # 5. Plump 3/4 top-down pink cushion seat (y=14..20)
    cushion_rows = {
        14: (9, 24),
        15: (8, 24),
        16: (8, 24),
        17: (7, 23),
        18: (6, 23),
        19: (6, 22),
        20: (6, 22),
    }
    hline(img, 9, 24, 14, pink[0])
    for x in range(6, 22):
        px(img, x, 21, cedar[4] if x < 13 else cedar[3])
    px(img, 5, 21, cedar[0])
    px(img, 22, 21, cedar[0])

    for y in range(15, 21):
        x0, x1 = cushion_rows[y]
        px(img, x0, y, pink[0])
        px(img, x1, y, pink[0])
        for x in range(x0 + 1, x1):
            if y == 20:
                # Front vertical bolster face of cushion
                if x <= 7 or x >= 21:
                    px(img, x, y, pink[1])
                elif x < 13:
                    px(img, x, y, pink[3])
                elif x < 18:
                    px(img, x, y, pink[2])
                else:
                    px(img, x, y, pink[1])
            elif x >= x1 - 2 and y <= 18:
                # Shaded right side plane of cushion
                px(img, x, y, pink[1] if x == x1 - 1 else pink[2])
            elif y == 15:
                # Soft ambient shade right in front of peach-pit backrest
                px(img, x, y, pink[3] if x < 15 else pink[2])
            elif y == 19:
                # Front bolster crown highlight
                px(img, x, y, pink[5] if x < 14 else (pink[4] if x < 19 else pink[3]))
            else:
                # Broad horizontal cushion top surface (y=16..18)
                if x < 14:
                    px(img, x, y, pink[5] if (x + y) < 28 else pink[4])
                elif x < 19:
                    px(img, x, y, pink[4] if y == 16 else pink[3])
                else:
                    px(img, x, y, pink[3])

    px(img, 6, 20, pink[0])
    px(img, 21, 20, pink[0])

    # Single central diamond button-tuft on cushion top plane
    px(img, 14, 17, pink[1])
    px(img, 13, 16, pink[2])
    px(img, 15, 16, pink[2])
    px(img, 13, 18, pink[2])
    px(img, 15, 18, pink[2])
    px(img, 14, 16, pink[5])
    px(img, 13, 17, pink[5])

    # 6. Front wooden stretcher rail & front chair legs
    hline(img, 7, 20, 24, cedar[0])
    hline(img, 7, 20, 26, cedar[0])
    for x in range(7, 21):
        px(img, x, 25, cedar[5] if x in (9, 10, 17) else (cedar[4] if x < 15 else cedar[3]))

    # Front-left leg (x=5..7, y=22..28)
    for y in range(22, 28):
        px(img, 5, y, cedar[0])
        px(img, 6, y, cedar[5] if y < 25 else cedar[4])
        px(img, 7, y, cedar[0])

    # Front-right leg (x=20..22, y=22..28)
    for y in range(22, 28):
        px(img, 20, y, cedar[0])
        px(img, 21, y, cedar[4] if y < 25 else cedar[3])
        px(img, 22, y, cedar[0])

    # 7. Two parallel curved wooden rockers underneath (left x_off=2, right x_off=17)
    def draw_curved_rocker(x_off, darker=False):
        core = [
            (0, 26),
            (1, 26), (1, 27),
            (2, 27),
            (3, 28),
            (4, 28),
            (5, 28),
            (6, 28),
            (7, 28),
            (8, 27), (8, 28),
            (9, 27),
            (10, 26),
            (11, 25),
        ]
        for dx, cy in core:
            cx = x_off + dx
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
                if oy == -1 and ox in (-1, 1) and dx not in (0, 11):
                    continue
                px(img, cx + ox, cy + oy, cedar[0])
        px(img, x_off - 1, 26, cedar[0])
        px(img, x_off, 25, cedar[0])
        px(img, x_off + 11, 24, cedar[0])
        px(img, x_off + 12, 25, cedar[0])
        px(img, x_off + 11, 26, cedar[0])

        for dx, cy in core:
            cx = x_off + dx
            if dx <= 1:
                col = cedar[5] if darker else cedar[6]
            elif dx <= 5:
                col = cedar[4] if darker else cedar[5]
            elif dx <= 8:
                col = cedar[3] if darker else cedar[4]
            else:
                col = cedar[2] if darker else cedar[3]
            px(img, cx, cy, col)

        px(img, x_off + 4, 27, cedar[3] if darker else cedar[4])
        px(img, x_off + 8, 26, cedar[2] if darker else cedar[3])

    draw_curved_rocker(2, darker=False)
    draw_curved_rocker(17, darker=True)

    # 8. Wooden armrests with visible 3/4 top bars and vertical front spindle posts
    for y in range(17, 21):
        px(img, 5, y, cedar[0])
        px(img, 6, y, cedar[5] if y <= 18 else cedar[4])
        px(img, 7, y, cedar[0])

    left_arm_steps = [
        (4, 16, cedar[6], cedar[5]),
        (5, 15, cedar[6], cedar[5]),
        (6, 14, cedar[6], cedar[5]),
        (7, 13, cedar[5], cedar[4]),
        (8, 12, cedar[5], cedar[4]),
    ]
    for ax, ay, c_hi, c_lo in left_arm_steps:
        px(img, ax - 1, ay, cedar[0])
        px(img, ax, ay - 1, cedar[0])
        px(img, ax + 1, ay - 1, cedar[0])
        px(img, ax + 2, ay, cedar[0])
        px(img, ax, ay + 1, cedar[0])
        px(img, ax + 1, ay + 1, cedar[0])
    for ax, ay, c_hi, c_lo in left_arm_steps:
        px(img, ax, ay, c_hi)
        px(img, ax + 1, ay, c_lo)
    px(img, 6, 17, cedar[5])

    for y in range(17, 21):
        px(img, 20, y, cedar[0])
        px(img, 21, y, cedar[4] if y <= 18 else cedar[3])
        px(img, 22, y, cedar[0])

    right_arm_steps = [
        (20, 16, cedar[5], cedar[4]),
        (21, 15, cedar[5], cedar[4]),
        (22, 14, cedar[5], cedar[3]),
        (23, 13, cedar[4], cedar[3]),
        (24, 12, cedar[4], cedar[3]),
    ]
    for ax, ay, c_hi, c_lo in right_arm_steps:
        px(img, ax - 1, ay, cedar[0])
        px(img, ax, ay - 1, cedar[0])
        px(img, ax + 1, ay - 1, cedar[0])
        px(img, ax + 2, ay, cedar[0])
        px(img, ax, ay + 1, cedar[0])
        px(img, ax + 1, ay + 1, cedar[0])
    for ax, ay, c_hi, c_lo in right_arm_steps:
        px(img, ax, ay, c_hi)
        px(img, ax + 1, ay, c_lo)
    px(img, 21, 17, cedar[4])

    return img


def draw_egg_cup_armoire():
    """Draw fa-fairy-egg-cup-armoire (32x48):
    3/4 top-down tall egg-shaped pale blue speckled wardrobe standing in a pink porcelain
    egg-cup pedestal base, with two closed curved doors, recessed door panels, side hinges,
    and small brass center knobs; no openings.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    glass = PAL["glass"]
    cwhite = PAL["coolwhite"]
    tile = PAL["tile"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow beneath the elliptical pedestal foot (y=43..46)
    shadow_spans = {
        43: (6, 25, pave[0]),
        44: (5, 26, pave[0]),
        45: (6, 25, pave[0]),
        46: (9, 22, pave[0]),
    }
    for sy, (x0, x1, col) in shadow_spans.items():
        hline(img, x0, x1, sy, col)
    hline(img, 7, 24, 45, ink[0])
    hline(img, 10, 21, 46, ink[0])

    # 2. Tall egg-shaped pale blue wardrobe body (y=2..34)
    egg_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (9, 22),
        6: (8, 23),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (5, 26),
        28: (6, 25),
        29: (6, 25),
        30: (6, 25),
        31: (6, 25),
        32: (7, 24),
        33: (7, 24),
        34: (8, 23),
    }

    egg_mask = set()
    for y, (x0, x1) in egg_spans.items():
        for x in range(x0, x1 + 1):
            egg_mask.add((x, y))

    for (x, y) in egg_mask:
        x0, x1 = egg_spans[y]
        is_border = any(
            (x + dx, y + dy) not in egg_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, glass[0])
            continue

        nx = (x - 15.5) / 10.5
        ny = (y - 16.0) / 16.0
        light = -0.65 * nx - 0.55 * ny

        if y <= 13:
            if light > 0.48:
                px(img, x, y, cwhite[5])
            elif light > 0.25:
                px(img, x, y, cwhite[4])
            elif light > -0.05:
                px(img, x, y, glass[6])
            elif light > -0.32:
                px(img, x, y, glass[5])
            elif light > -0.52:
                px(img, x, y, glass[4])
            else:
                px(img, x, y, glass[3])
        else:
            if x == x1 - 1:
                px(img, x, y, glass[2])
            elif x >= x1 - 2:
                px(img, x, y, glass[3])
            elif x >= 21:
                px(img, x, y, glass[4])
            elif x >= 16:
                px(img, x, y, glass[5])
            elif x == x0 + 1:
                px(img, x, y, glass[5])
            elif y >= 30:
                px(img, x, y, glass[5])
            else:
                px(img, x, y, glass[6])

    # 3/4 Top-plane oval crown cap molding on upper egg dome (y=4..9, x=10..21)
    for x in range(12, 20):
        px(img, x, 4, glass[5] if x < 17 else glass[4])
    px(img, 11, 5, glass[5])
    px(img, 20, 5, glass[4])
    px(img, 10, 6, glass[5])
    px(img, 21, 6, glass[3])
    px(img, 10, 7, glass[5])
    px(img, 21, 7, glass[3])
    px(img, 11, 8, glass[5])
    px(img, 20, 8, glass[4])
    for x in range(12, 20):
        px(img, x, 9, glass[4] if x >= 16 else glass[5])
        px(img, x, 10, cwhite[5] if x < 16 else glass[6])

    # 3/4 Elliptical cornice molding separating the top dome plane from the closed front doors
    def cornice_y(x):
        if x in (7, 24):
            return 12
        if x in (8, 9, 10, 21, 22, 23):
            return 13
        return 14

    for x in range(7, 25):
        cy = cornice_y(x)
        if x < 13:
            lip_col = cwhite[5]
        elif x < 18:
            lip_col = glass[6]
        elif x < 22:
            lip_col = glass[5]
        else:
            lip_col = glass[4]
        px(img, x, cy - 1, lip_col)
        over_col = glass[4] if x < 16 else (glass[3] if x < 22 else glass[2])
        px(img, x, cy, over_col)

    # Center vertical double-door split seam (no opening — tightly shut curved doors)
    for y in range(14, 34):
        cy = cornice_y(16)
        if y >= cy:
            px(img, 15, y, cwhite[4] if y < 27 else glass[6])
            px(img, 16, y, glass[1])

    # Recessed cabinet door panel moldings on both left and right doors
    hline(img, 9, 12, 16, glass[4])
    vline(img, 8, 17, 30, glass[4])
    hline(img, 9, 12, 31, cwhite[4])
    vline(img, 13, 17, 30, cwhite[4])
    for py in range(17, 31):
        for px_i in range(9, 13):
            px(img, px_i, py, glass[6] if (px_i + py) < 38 else glass[5])

    hline(img, 19, 22, 16, glass[3])
    vline(img, 18, 17, 30, glass[3])
    hline(img, 19, 22, 31, glass[6])
    vline(img, 23, 17, 30, glass[5])
    for py in range(17, 31):
        for px_i in range(19, 23):
            px(img, px_i, py, glass[5] if px_i <= 20 and py < 27 else glass[4])

    # Subtle asymmetric pale-blue eggshell speckles (kept clear of center knobs)
    speckles_mid = [(13, 6), (18, 5), (19, 5), (8, 9), (9, 19), (11, 28), (11, 29), (7, 24)]
    speckles_dark = [(21, 9), (22, 9), (20, 20), (21, 28), (24, 22)]
    for sx, sy in speckles_mid:
        px(img, sx, sy, tile[4])
    for sx, sy in speckles_dark:
        px(img, sx, sy, tile[3])

    # Four small brass side hinges
    for hy in (18, 28):
        px(img, 6, hy, yellow[2])
        px(img, 7, hy, yellow[4])
        px(img, 6, hy + 1, yellow[0])
        px(img, 7, hy + 1, yellow[2])

        px(img, 24, hy, yellow[3])
        px(img, 25, hy, yellow[1])
        px(img, 24, hy + 1, yellow[1])
        px(img, 25, hy + 1, yellow[0])

    # Two small gleaming brass knobs right beside the center vertical door split
    px(img, 13, 23, yellow[5])
    px(img, 14, 23, yellow[3])
    px(img, 13, 24, yellow[2])
    px(img, 14, 24, yellow[0])
    px(img, 14, 25, glass[4])

    px(img, 17, 23, yellow[5])
    px(img, 18, 23, yellow[3])
    px(img, 17, 24, yellow[2])
    px(img, 18, 24, yellow[0])
    px(img, 18, 25, glass[3])

    # 3. Pink porcelain egg-cup base cradling the bottom of the egg wardrobe (y=30..45)
    px(img, 5, 30, pink[0])
    px(img, 6, 30, pink[0])
    px(img, 4, 31, pink[0])
    px(img, 5, 31, pink[4])
    px(img, 6, 31, pink[0])

    px(img, 25, 30, pink[0])
    px(img, 26, 30, pink[0])
    px(img, 25, 31, pink[0])
    px(img, 26, 31, pink[2])
    px(img, 27, 31, pink[0])

    cup_spans = {
        32: (4, 27),
        33: (5, 26),
        34: (5, 26),
        35: (6, 25),
        36: (7, 24),
        37: (9, 22),
        38: (11, 20),
        39: (10, 21),
        40: (11, 20),
        41: (9, 22),
        42: (7, 24),
        43: (6, 25),
        44: (7, 24),
        45: (10, 21),
    }

    def rim_top_y(x):
        if x in (4, 5, 26, 27):
            return 31
        if x in (6, 7, 8, 23, 24, 25):
            return 32
        if x in (9, 10, 11, 20, 21, 22):
            return 33
        return 34

    for y, (x0, x1) in cup_spans.items():
        for x in range(x0, x1 + 1):
            rty = rim_top_y(x)
            if y < rty:
                continue
            if y == rty or x == x0 or x == x1 or y == 45:
                px(img, x, y, pink[0])
                continue
            if y == 44 and (x <= 9 or x >= 22):
                px(img, x, y, pink[0])
                continue

            span_w = max(1.0, float(x1 - x0))
            u = (x - x0) / span_w

            if y == rty + 1:
                if u < 0.45:
                    px(img, x, y, pink[5])
                elif u < 0.72:
                    px(img, x, y, pink[4])
                elif u < 0.88:
                    px(img, x, y, pink[3])
                else:
                    px(img, x, y, pink[2])
            elif y == rty + 2:
                if u < 0.35:
                    px(img, x, y, pink[4])
                elif u < 0.68:
                    px(img, x, y, pink[3])
                elif u < 0.86:
                    px(img, x, y, pink[2])
                else:
                    px(img, x, y, pink[1])
            elif y in (38, 40):
                if u < 0.25:
                    px(img, x, y, pink[3])
                elif u < 0.52:
                    px(img, x, y, pink[4])
                elif u < 0.78:
                    px(img, x, y, pink[2])
                else:
                    px(img, x, y, pink[1])
            elif y == 39:
                if u < 0.45:
                    px(img, x, y, pink[5])
                elif u < 0.70:
                    px(img, x, y, pink[4])
                elif u < 0.86:
                    px(img, x, y, pink[3])
                else:
                    px(img, x, y, pink[1])
            elif y in (41, 42, 43):
                if u < 0.46:
                    px(img, x, y, pink[5] if y >= 42 else pink[4])
                elif u < 0.72:
                    px(img, x, y, pink[4])
                elif u < 0.88:
                    px(img, x, y, pink[3])
                else:
                    px(img, x, y, pink[2])
            elif y == 44:
                if u < 0.42:
                    px(img, x, y, pink[3])
                elif u < 0.72:
                    px(img, x, y, pink[2])
                else:
                    px(img, x, y, pink[1])
            else:
                if u < 0.14:
                    px(img, x, y, pink[3])
                elif u < 0.38:
                    px(img, x, y, pink[5] if u < 0.26 else pink[4])
                elif u < 0.66:
                    px(img, x, y, pink[3])
                elif u < 0.86:
                    px(img, x, y, pink[2])
                else:
                    px(img, x, y, pink[1])

    px(img, 10, 41, pink[0])
    px(img, 21, 41, pink[0])
    px(img, 8, 42, pink[0])
    px(img, 23, 42, pink[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-peach-pit-strainer", (32, 32), draw_peach_pit_rocking_chair()),
        ("fa-fairy-egg-cup-armoire", (32, 48), draw_egg_cup_armoire()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()