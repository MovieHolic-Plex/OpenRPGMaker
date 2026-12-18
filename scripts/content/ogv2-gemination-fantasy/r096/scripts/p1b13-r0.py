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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def draw_russet_seed_ball(img: Image.Image, cx: int, cy: int) -> None:
    """Draws a 7x7 round textured russet sycamore seed ball centered at (cx, cy)."""
    row_half_widths = {-3: 1, -2: 2, -1: 3, 0: 3, 1: 3, 2: 2, 3: 1}
    mask: set[tuple[int, int]] = set()
    for dy, hw in row_half_widths.items():
        for dx in range(-hw, hw + 1):
            mask.add((dx, dy))

    for dx, dy in mask:
        is_border = any(
            (dx + nx, dy + ny) not in mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            if dx + dy < 0:
                col = PAL["orange"][0]
            else:
                col = PAL["brick"][0]
        else:
            # 3D sphere shading from top-left + bumpy seed-tuft stippling
            if (dx, dy) == (-1, -1):
                col = PAL["orange"][5]
            elif (dx, dy) in ((0, -2), (-2, 0), (-1, -2), (-2, -1)):
                col = PAL["orange"][4]
            elif (dx, dy) in ((0, -1), (-1, 0)):
                col = PAL["orange"][3]
            elif (dx, dy) in ((1, -1), (-1, 1)):
                col = PAL["brick"][5]
            elif (dx, dy) in ((0, 0), (1, -2), (-2, 1)):
                col = PAL["orange"][2] if (dx + dy) % 2 == 0 else PAL["brick"][4]
            elif (dx, dy) in ((1, 0), (0, 1), (2, -1), (-1, 2)):
                col = PAL["brick"][4] if (dx * 3 + dy) % 2 == 0 else PAL["orange"][2]
            elif (dx, dy) == (1, 1):
                col = PAL["brick"][3]
            else:
                col = PAL["orange"][1] if (dx + dy) % 2 == 0 else PAL["brick"][2]
        px(img, cx + dx, cy + dy, col)


def make_fallen_sycamore_ball_branch() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows on ground
    hline(img, 2, 11, 10, PAL["ink"][0])
    hline(img, 3, 9, 11, PAL["soil"][0])
    hline(img, 7, 11, 13, PAL["soil"][0])
    hline(img, 11, 25, 13, PAL["soil"][0])
    hline(img, 14, 22, 14, PAL["ink"][0])
    hline(img, 16, 20, 15, PAL["soil"][0])
    hline(img, 22, 28, 10, PAL["ink"][0])
    hline(img, 23, 27, 11, PAL["soil"][0])

    # 2. Broad 5-lobed ocher sycamore leaf flattened beneath the front ball
    leaf_spans: dict[int, list[tuple[int, int]]] = {
        7: [(21, 22)],
        8: [(19, 23)],
        9: [(13, 22)],
        10: [(11, 25)],
        11: [(10, 27)],
        12: [(10, 25)],
        13: [(11, 13), (15, 23)],
        14: [(15, 21)],
        15: [(17, 19)],
    }
    leaf_mask: set[tuple[int, int]] = set()
    for y, spans in leaf_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                leaf_mask.add((x, y))

    for x, y in leaf_mask:
        is_border = any(
            (x + nx, y + ny) not in leaf_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, PAL["yellow"][0])
        else:
            # Top-left lit ocher leaf surface with cast shadow under front ball (cx=17, cy=8)
            dist_ball = math.hypot(x - 17.2, y - 9.5)
            if dist_ball < 3.6:
                col = PAL["yellow"][1]
            elif y <= 10 or x <= 13:
                col = PAL["yellow"][4] if (x + y) % 3 != 0 else PAL["yellow"][3]
            elif y <= 12 and x <= 23:
                col = PAL["yellow"][3]
            else:
                col = PAL["yellow"][2]
            px(img, x, y, col)

    # Leaf veins & crisp lobe highlights
    for vx, vy in ((20, 8), (21, 8), (11, 11), (12, 10), (22, 10), (24, 10)):
        if (vx, vy) in leaf_mask:
            px(img, vx, vy, PAL["yellow"][4])
    for vx, vy in ((12, 11), (13, 11), (20, 11), (22, 11), (24, 11), (17, 12), (18, 13)):
        if (vx, vy) in leaf_mask:
            px(img, vx, vy, PAL["yellow"][1])
    for vx, vy in ((15, 12), (16, 12), (18, 12), (19, 12), (20, 11)):
        if (vx, vy) in leaf_mask:
            px(img, vx, vy, PAL["orange"][1])

    # 3. Fallen mottled branch forking around the two seed balls
    branch_mask: set[tuple[int, int]] = set()
    # Left main trunk (x=1..12)
    trunk_cols: dict[int, tuple[int, int]] = {
        1: (6, 8),
        2: (5, 9),
        3: (5, 9),
        4: (5, 9),
        5: (5, 9),
        6: (4, 8),
        7: (4, 8),
        8: (4, 8),
        9: (4, 9),
        10: (3, 9),
        11: (3, 9),
        12: (2, 8),
    }
    for x, (y1, y2) in trunk_cols.items():
        for y in range(y1, y2 + 1):
            branch_mask.add((x, y))

    # Upper-right fork limb curving behind and around both seed balls (x=13..30)
    upper_fork_cols: dict[int, tuple[int, int]] = {
        13: (2, 5),
        14: (2, 5),
        15: (1, 4),
        16: (1, 4),
        17: (1, 4),
        18: (1, 4),
        19: (1, 4),
        20: (1, 5),
        21: (1, 6),  # middle fork spur between the two balls
        22: (1, 4),
        23: (1, 4),
        24: (1, 4),
        25: (2, 4),
        26: (2, 5),
        27: (2, 5),
        28: (3, 6),
        29: (3, 6),
        30: (4, 6),
    }
    for x, (y1, y2) in upper_fork_cols.items():
        for y in range(y1, y2 + 1):
            branch_mask.add((x, y))

    # Lower-front fork limb cradling front seed ball on the left (x=7..14)
    lower_fork_pts = [
        (8, 9), (8, 10), (8, 11), (8, 12),
        (7, 11), (7, 12),
        (9, 9), (9, 10), (9, 11), (9, 12),
        (10, 9), (10, 10), (10, 11),
        (11, 8), (11, 9), (11, 10),
        (12, 8), (12, 9), (12, 10),
        (13, 8), (13, 9), (13, 10),
        (14, 8), (14, 9),
    ]
    for pt in lower_fork_pts:
        branch_mask.add(pt)

    # Render branch with wood[0]/soil[0] outline and mottled sycamore bark interior
    top_mottle = [
        PAL["cream"][4], PAL["cream"][5], PAL["straw"][3],
        PAL["cedar"][4], PAL["cream"][3], PAL["straw"][4],
    ]
    side_mottle = [
        PAL["soil"][2], PAL["cream"][2], PAL["wood"][3],
        PAL["straw"][2], PAL["soil"][3], PAL["cream"][1],
    ]

    for x in range(1, 31):
        ys = sorted(y for (bx, y) in branch_mask if bx == x)
        if not ys:
            continue
        ymin, ymax = ys[0], ys[-1]
        for y in ys:
            is_border = any(
                (x + nx, y + ny) not in branch_mask
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                if y == ymin and x < 28:
                    px(img, x, y, PAL["soil"][0])
                else:
                    px(img, x, y, PAL["wood"][0])
            else:
                rel = (y - ymin) / max(1, (ymax - ymin))
                patch_idx = ((x // 2) * 3 + y) % len(top_mottle)
                if rel <= 0.52:
                    px(img, x, y, top_mottle[patch_idx])
                else:
                    px(img, x, y, side_mottle[patch_idx])

    # Broken wood end-grain on far left (x=2, y=6..8)
    px(img, 2, 6, PAL["cedar"][5])
    px(img, 2, 7, PAL["cedar"][4])
    px(img, 2, 8, PAL["cedar"][2])
    vline(img, 3, 6, 8, PAL["wood"][2])
    px(img, 4, 6, PAL["cream"][5])
    px(img, 5, 6, PAL["cream"][4])

    # Short woody peduncle stalks connecting fork to both seed balls
    draw.line([(16, 4), (17, 5)], fill=PAL["wood"][1])
    px(img, 21, 5, PAL["cedar"][3])
    px(img, 21, 6, PAL["wood"][1])
    px(img, 24, 3, PAL["cedar"][3])

    # 4. Two round russet seed balls: back ball (25, 7) and front ball (17, 8)
    draw_russet_seed_ball(img, 25, 7)
    draw_russet_seed_ball(img, 17, 8)

    return img


def make_white_birch_bark_cuff() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 5, 11, 14, PAL["pavement"][0])
    hline(img, 7, 11, 15, PAL["ink"][0])
    hline(img, 16, 26, 14, PAL["pavement"][0])
    hline(img, 16, 23, 15, PAL["ink"][0])
    hline(img, 25, 28, 13, PAL["pavement"][0])
    # Shadow on the ground visible inside the open split cuff
    for y in range(11, 14):
        hline(img, 11, 16, y, PAL["darkwood"][0])
    hline(img, 12, 15, 14, PAL["ink"][0])

    # 2. Open oval top rim & concave cinnamon-brown inner wall (3/4 view)
    # Outer back outline of top rim
    hline(img, 9, 19, 1, PAL["white"][0])
    hline(img, 7, 8, 2, PAL["white"][0])
    hline(img, 20, 21, 2, PAL["white"][0])
    px(img, 6, 3, PAL["white"][0])
    hline(img, 22, 23, 3, PAL["white"][0])

    # Pale birch bark top rim thickness along back curve
    hline(img, 9, 14, 2, PAL["white"][6])
    hline(img, 15, 19, 2, PAL["white"][5])
    hline(img, 7, 8, 3, PAL["white"][6])
    hline(img, 20, 21, 3, PAL["white"][4])
    px(img, 6, 4, PAL["white"][6])
    px(img, 22, 4, PAL["white"][3])

    # Inner separation crease just below back white rim lip
    hline(img, 9, 13, 3, PAL["floorwood"][1])
    hline(img, 14, 19, 3, PAL["floorwood"][2])

    # Concave cinnamon-brown inner bark wall visible through open top and wide front split
    for y in range(4, 12):
        for x in range(7, 22):
            if y >= 7 and not (11 <= x <= 16):
                continue
            if x <= 9:
                col = PAL["floorwood"][0]
            elif x <= 11:
                col = PAL["floorwood"][1] if y <= 7 else PAL["floorwood"][0]
            elif x <= 13:
                if y <= 6:
                    col = PAL["floorwood"][2]
                elif y <= 9:
                    col = PAL["floorwood"][1]
                else:
                    col = PAL["floorwood"][0]
            elif x <= 16:
                if y <= 6:
                    col = PAL["floorwood"][3]
                elif y <= 8:
                    col = PAL["floorwood"][2]
                elif y <= 10:
                    col = PAL["floorwood"][1]
                else:
                    col = PAL["floorwood"][0]
            elif x <= 19:
                col = PAL["floorwood"][4] if y <= 5 else PAL["floorwood"][3]
            else:
                col = PAL["floorwood"][3] if x == 20 else PAL["floorwood"][2]
            px(img, x, y, col)

    # Subtle inner-bark horizontal grain dashes inside the open cuff
    px(img, 14, 5, PAL["floorwood"][1])
    px(img, 15, 5, PAL["floorwood"][1])
    px(img, 17, 4, PAL["floorwood"][5])
    px(img, 18, 4, PAL["floorwood"][5])
    px(img, 14, 8, PAL["floorwood"][1])

    # 3. Left exterior wall of white birch bark cuff (x=4..11, y=4..14)
    vline(img, 5, 4, 11, PAL["white"][0])
    # Small flared bark tab at bottom-left base
    px(img, 4, 11, PAL["white"][0])
    px(img, 4, 12, PAL["white"][4])
    px(img, 4, 13, PAL["white"][0])
    px(img, 5, 12, PAL["white"][3])
    hline(img, 5, 6, 13, PAL["white"][0])
    hline(img, 7, 11, 14, PAL["white"][0])

    # Left front body shading (bright top-left light on cylindrical white bark)
    for y in range(5, 14):
        for x in range(6, 11):
            if y == 5 and x >= 8:
                continue
            if y == 13 and x == 6:
                continue
            if x == 6:
                col = PAL["white"][3] if y <= 10 else PAL["white"][2]
            elif x in (7, 8):
                col = PAL["white"][6] if y <= 11 else PAL["white"][5]
            else:
                col = PAL["white"][5] if y <= 10 else PAL["white"][4]
            px(img, x, y, col)

    # Front-left top rim lip curving down to the central wide split
    px(img, 7, 5, PAL["white"][6])
    px(img, 8, 5, PAL["white"][6])
    px(img, 8, 4, PAL["floorwood"][0])
    hline(img, 9, 11, 5, PAL["floorwood"][0])
    hline(img, 9, 11, 6, PAL["white"][6])

    # Jagged torn left edge of the wide front split (x=11..12, y=7..13)
    for y in range(7, 14):
        if y in (8, 9):
            px(img, 11, y, PAL["white"][4])
            px(img, 12, y, PAL["floorwood"][0])
        else:
            px(img, 11, y, PAL["white"][0] if y % 2 == 1 else PAL["floorwood"][1])

    # Characteristic dark horizontal birch lenticels on left white bark
    px(img, 7, 8, PAL["stone"][1])
    px(img, 8, 8, PAL["white"][0])
    px(img, 9, 8, PAL["white"][1])
    px(img, 6, 10, PAL["white"][0])
    px(img, 7, 10, PAL["white"][1])
    px(img, 9, 11, PAL["stone"][2])
    px(img, 10, 11, PAL["white"][0])

    # 4. Right front cuff wall: intact upper-right rim + exposed cinnamon inner bark
    # Notice columns x=12..15 stay split wide open all the way down the front
    hline(img, 16, 19, 5, PAL["floorwood"][0])
    px(img, 20, 4, PAL["floorwood"][0])
    px(img, 21, 4, PAL["floorwood"][0])
    hline(img, 16, 19, 6, PAL["white"][5])
    hline(img, 20, 21, 5, PAL["white"][4])
    px(img, 22, 5, PAL["white"][3])
    vline(img, 23, 3, 6, PAL["white"][0])

    # Intact white outer bark triangle on upper-right shoulder above the peel line
    hline(img, 19, 22, 6, PAL["white"][3])
    hline(img, 20, 22, 7, PAL["white"][2])
    px(img, 21, 6, PAL["white"][0])  # lenticel on upper-right white bark

    # Exposed cinnamon-brown inner bark on the cuff wall where the flap peeled away (x=16..21, y=7..14)
    hline(img, 16, 21, 14, PAL["floorwood"][0])
    for y in range(7, 14):
        # Right edge of the wide front split
        if y == 11:
            px(img, 15, y, PAL["floorwood"][0])
            x_start = 16
        else:
            px(img, 16, y, PAL["floorwood"][0])
            x_start = 17
        for x in range(x_start, 22):
            if y == 7 and x >= 19:
                continue
            if x <= 18:
                col = PAL["floorwood"][4] if y <= 10 else PAL["floorwood"][3]
            elif x <= 20:
                col = PAL["floorwood"][3] if y <= 11 else PAL["floorwood"][2]
            else:
                col = PAL["floorwood"][1] if y <= 10 else PAL["floorwood"][2]
            px(img, x, y, col)

    # Torn white paper border along diagonal peel seam + inner-bark lenticels
    px(img, 17, 7, PAL["white"][4])
    px(img, 18, 7, PAL["white"][3])
    px(img, 19, 8, PAL["white"][2])
    px(img, 17, 10, PAL["floorwood"][1])
    px(img, 18, 10, PAL["floorwood"][1])
    px(img, 19, 12, PAL["floorwood"][1])
    px(img, 20, 12, PAL["floorwood"][1])

    # 5. One prominent peeling flap curling outward to the right (x=22..29, y=5..13)
    # Exposes rich cinnamon-brown inner bark across its face, curling into a white outer-bark scroll tip
    hline(img, 23, 26, 5, PAL["floorwood"][0])
    px(img, 22, 6, PAL["floorwood"][0])
    px(img, 22, 13, PAL["floorwood"][0])
    hline(img, 23, 26, 12, PAL["floorwood"][0])

    for y in range(6, 12):
        for x in range(22, 27):
            if y == 6 and x == 22:
                continue
            if x == 22:
                col = PAL["floorwood"][2]
            elif x == 23:
                col = PAL["floorwood"][4] if y <= 9 else PAL["floorwood"][3]
            elif x in (24, 25):
                if y <= 8:
                    col = PAL["floorwood"][5]
                elif y <= 10:
                    col = PAL["floorwood"][4]
                else:
                    col = PAL["floorwood"][3]
            else:
                col = PAL["floorwood"][2] if y in (7, 8, 9, 10) else PAL["floorwood"][3]
            px(img, x, y, col)
    px(img, 22, 12, PAL["floorwood"][2])
    px(img, 23, 9, PAL["floorwood"][2])
    px(img, 24, 9, PAL["floorwood"][2])

    # Curled white outer-bark scroll tip at x=27..29, y=6..11
    hline(img, 27, 28, 6, PAL["white"][0])
    hline(img, 27, 28, 11, PAL["white"][0])
    vline(img, 29, 7, 10, PAL["white"][0])
    vline(img, 26, 7, 10, PAL["floorwood"][1])
    px(img, 27, 7, PAL["white"][5])
    px(img, 27, 8, PAL["white"][5])
    px(img, 27, 9, PAL["white"][0])  # birch lenticel on curled scroll
    px(img, 27, 10, PAL["white"][2])
    px(img, 28, 7, PAL["white"][4])
    px(img, 28, 8, PAL["white"][3])
    px(img, 28, 9, PAL["white"][2])
    px(img, 28, 10, PAL["white"][1])

    return img


def draw_bezier_blade(
    layer: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    shades: list[tuple[int, int, int, int]],
    under_shade: tuple[int, int, int, int] | None = None,
    steps: int = 36,
) -> None:
    """Draws a curved grass blade ribbon using integer-rounded quadratic Bezier points."""
    pts: list[tuple[int, int, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((int(round(bx)), int(round(by)), t))

    if under_shade is not None:
        for ix, iy, _ in pts:
            px(layer, ix, iy + 1, under_shade)

    n = len(shades)
    for ix, iy, t in pts:
        idx = min(n - 1, int(t * n))
        px(layer, ix, iy, shades[idx])


def make_marsh_hummock_sedge() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under raised brown root mound
    hline(img, 5, 26, 28, PAL["soil"][0])
    hline(img, 7, 24, 28, PAL["darkwood"][0])
    hline(img, 6, 25, 29, PAL["soil"][0])
    hline(img, 8, 23, 29, PAL["darkwood"][0])
    hline(img, 9, 22, 30, PAL["soil"][0])
    hline(img, 11, 20, 30, PAL["darkwood"][0])

    # 2. Raised brown root mound (hummock) body (y=16..28, x=5..26)
    mound_rows: dict[int, tuple[int, int]] = {
        16: (8, 23),
        17: (7, 24),
        18: (6, 25),
        19: (6, 25),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }
    mound_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in mound_rows.items():
        for x in range(x1, x2 + 1):
            mound_mask.add((x, y))

    for x, y in mound_mask:
        is_border = any(
            (x + nx, y + ny) not in mound_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, PAL["wood"][0] if x <= 12 and y < 27 else PAL["darkwood"][0])
        else:
            if y <= 18:
                col = PAL["darkwood"][1]
            elif y == 19:
                col = PAL["darkwood"][2] if x >= 12 else PAL["soil"][1]
            else:
                if x <= 10:
                    col = PAL["soil"][3] if y <= 23 else PAL["soil"][2]
                elif x <= 17:
                    col = PAL["soil"][2] if y <= 23 else PAL["darkwood"][4]
                elif x <= 22:
                    col = PAL["darkwood"][4] if y <= 23 else PAL["soil"][1]
                else:
                    col = PAL["darkwood"][3] if y <= 22 else PAL["darkwood"][2]
            px(img, x, y, col)

    # Organic peat clods & fine rootlet texture on mound flanks
    clod_highlights = [
        (6, 21, PAL["soil"][4]), (7, 21, PAL["soil"][4]), (6, 22, PAL["soil"][3]),
        (7, 24, PAL["soil"][3]), (12, 21, PAL["soil"][3]), (13, 22, PAL["soil"][3]),
        (18, 21, PAL["soil"][2]), (19, 23, PAL["soil"][2]), (24, 21, PAL["soil"][2]),
    ]
    for cx, cy, ccol in clod_highlights:
        px(img, cx, cy, ccol)
    clod_crevices = [
        (6, 23), (7, 25), (12, 23), (13, 25), (18, 24), (19, 26), (24, 23), (24, 25),
    ]
    for cx, cy in clod_crevices:
        px(img, cx, cy, PAL["darkwood"][1])

    # 3. Three thick hanging roots down the exposed front of the mound
    # Root 1 (front-left), Root 2 (front-center), Root 3 (front-right)
    root1_rows: list[tuple[int, list[int]]] = [
        (17, [9, 10, 11]),
        (18, [9, 10, 11]),
        (19, [9, 10, 11]),
        (20, [9, 10, 11]),
        (21, [8, 9, 10]),
        (22, [8, 9, 10]),
        (23, [8, 9, 10]),
        (24, [8, 9, 10]),
        (25, [9, 10, 11]),
        (26, [9, 10, 11]),
        (27, [9, 10]),
        (28, [9]),
    ]
    root2_rows: list[tuple[int, list[int]]] = [
        (18, [14, 15, 16]),
        (19, [14, 15, 16]),
        (20, [14, 15, 16]),
        (21, [14, 15, 16]),
        (22, [15, 16, 17]),
        (23, [15, 16, 17]),
        (24, [15, 16, 17]),
        (25, [15, 16, 17]),
        (26, [14, 15, 16]),
        (27, [14, 15, 16]),
        (28, [14, 15]),
        (29, [15]),
    ]
    root3_rows: list[tuple[int, list[int]]] = [
        (17, [20, 21, 22]),
        (18, [20, 21, 22]),
        (19, [20, 21, 22]),
        (20, [20, 21, 22]),
        (21, [21, 22, 23]),
        (22, [21, 22, 23]),
        (23, [21, 22, 23]),
        (24, [21, 22, 23]),
        (25, [20, 21, 22]),
        (26, [20, 21, 22]),
        (27, [21, 22]),
        (28, [21]),
    ]

    for root_idx, r_rows in enumerate((root1_rows, root2_rows, root3_rows)):
        is_right_root = root_idx == 2
        top_y = r_rows[0][0]
        for y, xs in r_rows:
            xl, xr = xs[0], xs[-1]
            # Carve dark recessed undercut shadow beside each thick hanging root
            if (xl - 1, y) in mound_mask:
                px(img, xl - 1, y, PAL["darkwood"][1])
            if (xr + 1, y) in mound_mask:
                px(img, xr + 1, y, PAL["darkwood"][0])

            if y <= top_y + 1:
                # Tucked into shadow just under the sedge overhang
                for i, x in enumerate(xs):
                    px(img, x, y, PAL["wood"][3] if i == 0 else PAL["wood"][2])
            elif len(xs) == 3:
                knuckle = y in (22, 25) if root_idx != 1 else y in (23, 26)
                c_left = (
                    PAL["cedar"][4]
                    if is_right_root
                    else (PAL["cedar"][5] if 20 <= y <= 24 else PAL["cedar"][4])
                )
                if is_right_root and y >= 25:
                    c_left = PAL["cedar"][3]
                c_mid = (
                    PAL["wood"][3]
                    if knuckle
                    else (PAL["wood"][4] if is_right_root else PAL["wood"][5])
                )
                c_right = PAL["wood"][1] if is_right_root and y >= 24 else PAL["wood"][2]
                px(img, xs[0], y, c_left)
                px(img, xs[1], y, c_mid)
                px(img, xs[2], y, c_right)
            elif len(xs) == 2:
                px(img, xs[0], y, PAL["cedar"][3] if is_right_root else PAL["cedar"][4])
                px(img, xs[1], y, PAL["wood"][2])
            else:
                px(img, xs[0], y, PAL["wood"][4] if not is_right_root else PAL["wood"][3])
                px(img, xs[0], y + 1, PAL["darkwood"][0])

    # 4. Dense fountain of yellow-green marsh grass (sedge) crowning the mound
    grass = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Inner dense sedge tuft core mass (y=4..16, x=6..25)
    core_rows: dict[int, tuple[int, int]] = {
        4: (10, 21),
        5: (8, 23),
        6: (6, 25),
        7: (5, 26),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
    }
    for y, (x1, x2) in core_rows.items():
        for x in range(x1, x2 + 1):
            # Central 3/4 crown whorl hollow at (13..18, 8..10)
            if 13 <= x <= 18 and 8 <= y <= 10:
                col = PAL["foliage"][1] if (x + y) % 2 == 0 else PAL["foliage"][0]
            elif x < 16 and y < 12:
                col = PAL["foliage"][3] if (x + y) % 2 == 0 else PAL["moss"][2]
            else:
                col = PAL["foliage"][2] if (x + y) % 2 == 0 else PAL["foliage"][1]
            px(grass, x, y, col)

    # Palette ramps for sunlit yellow-green sedge blades (top-left lit -> right/front shaded)
    sun_blade = [
        PAL["foliage"][3], PAL["foliage"][5], PAL["foliage"][6],
        PAL["moss"][5], PAL["yellow"][4], PAL["moss"][5],
    ]
    bright_blade = [
        PAL["foliage"][3], PAL["foliage"][5], PAL["foliage"][6],
        PAL["foliage"][6], PAL["straw"][4], PAL["foliage"][5],
    ]
    mid_blade = [
        PAL["foliage"][2], PAL["foliage"][4], PAL["foliage"][5],
        PAL["foliage"][6], PAL["moss"][4], PAL["foliage"][4],
    ]
    right_blade = [
        PAL["foliage"][1], PAL["foliage"][3], PAL["foliage"][4],
        PAL["foliage"][5], PAL["moss"][3], PAL["foliage"][3],
    ]

    # Back-arching crown blades (establish wide 3/4 top plane y=2..10)
    draw_bezier_blade(grass, (14, 8), (11, 2), (6, 4), sun_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (15, 8), (13, 1), (9, 2), bright_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (15, 8), (16, 1), (15, 2), bright_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (16, 8), (19, 1), (22, 2), mid_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (17, 8), (21, 2), (25, 4), right_blade, PAL["foliage"][1])

    # Left-side fountain cascade blades (sunlit yellow-green arches drooping down left side)
    draw_bezier_blade(grass, (14, 9), (7, 3), (2, 9), sun_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (14, 9), (6, 5), (2, 13), sun_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (13, 10), (5, 7), (2, 17), bright_blade, PAL["foliage"][2])
    draw_bezier_blade(grass, (13, 10), (6, 10), (4, 19), bright_blade, PAL["foliage"][1])

    # Right-side fountain cascade blades (shaded yellow-green arches drooping down right side)
    draw_bezier_blade(grass, (17, 9), (24, 3), (29, 9), mid_blade, PAL["foliage"][1])
    draw_bezier_blade(grass, (17, 9), (25, 5), (29, 13), right_blade, PAL["foliage"][1])
    draw_bezier_blade(grass, (18, 10), (26, 7), (29, 17), right_blade, PAL["foliage"][1])
    draw_bezier_blade(grass, (18, 10), (25, 10), (27, 19), right_blade, PAL["foliage"][1])

    # Mid-crown radial top-plane blades (fill out lush 3/4 fountain top plane y=4..13)
    draw_bezier_blade(grass, (14, 9), (9, 6), (5, 10), sun_blade, PAL["foliage"][3])
    draw_bezier_blade(grass, (15, 9), (11, 5), (8, 8), sun_blade, None)
    draw_bezier_blade(grass, (16, 9), (20, 5), (23, 8), mid_blade, None)
    draw_bezier_blade(grass, (17, 9), (22, 6), (26, 10), mid_blade, PAL["foliage"][2])

    # Front-draping blades arching forward over the mound rim
    # Longer pointed drapes fall BETWEEN the 3 thick roots (x=6..7, x=12..13, x=18..19, x=24..25)
    # Shorter front arches sit ABOVE the 3 thick roots (x=9..10, x=15..16, x=21..22) so roots stay clear
    draw_bezier_blade(grass, (13, 10), (8, 11), (6, 19), bright_blade, None)
    draw_bezier_blade(grass, (14, 10), (10, 11), (10, 16), sun_blade, None)
    draw_bezier_blade(grass, (14, 10), (12, 12), (12, 19), sun_blade, None)
    draw_bezier_blade(grass, (15, 10), (13, 12), (13, 18), mid_blade, None)
    draw_bezier_blade(grass, (15, 10), (15, 12), (15, 17), bright_blade, None)
    draw_bezier_blade(grass, (16, 10), (16, 12), (16, 17), mid_blade, None)
    draw_bezier_blade(grass, (16, 10), (18, 12), (18, 19), mid_blade, None)
    draw_bezier_blade(grass, (17, 10), (19, 12), (19, 18), right_blade, None)
    draw_bezier_blade(grass, (17, 10), (21, 11), (21, 16), mid_blade, None)
    draw_bezier_blade(grass, (18, 10), (23, 11), (25, 19), right_blade, None)

    # Reinforce central 3/4 whorl depth & sunlit yellow-green crown sparkles
    for wx, wy in ((14, 9), (15, 9), (16, 9), (15, 10)):
        px(grass, wx, wy, PAL["foliage"][1])
    px(grass, 15, 9, PAL["foliage"][0])
    for hx, hy in ((10, 4), (11, 4), (8, 6), (7, 7), (13, 3), (12, 11), (11, 11), (15, 11)):
        px(grass, hx, hy, PAL["yellow"][4])

    # Add 1px darkest-shade material outline around the entire sedge fountain
    grass_opaque: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            if grass.getpixel((x, y))[3] == 255:
                grass_opaque.add((x, y))

    outline_pts: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for x, y in grass_opaque:
        for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ox, oy = x + nx, y + ny
            if 0 <= ox < 32 and 0 <= oy < 32 and (ox, oy) not in grass_opaque:
                ocol = PAL["moss"][0] if (ox + oy) < 20 else PAL["foliage"][0]
                outline_pts.append((ox, oy, ocol))

    for ox, oy, ocol in outline_pts:
        px(grass, ox, oy, ocol)

    # Composite sedge fountain over the brown root mound
    for y in range(32):
        for x in range(32):
            c = grass.getpixel((x, y))
            if c[3] == 255:
                px(img, x, y, c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-fallen-sycamore-ball-branch", (32, 16), make_fallen_sycamore_ball_branch()),
        ("fa-white-birch-bark-cuff", (32, 16), make_white_birch_bark_cuff()),
        ("fa-marsh-hummock-sedge", (32, 32), make_marsh_hummock_sedge()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()