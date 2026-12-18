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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px_set(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def draw_bamboo_shoot_cradle() -> Image.Image:
    """32x16: One broad conical bamboo shoot lies sideways in a forked straw cradle,
    its overlapping brown husks tapering to a green tip beyond the rim."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    brick = PAL["brick"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the forked cradle and slightly toward tip overhang
    draw.rectangle([3, 14, 26, 14], fill=pave[0])
    draw.rectangle([3, 15, 10, 15], fill=pave[0])
    draw.rectangle([17, 15, 24, 15], fill=pave[0])
    draw.rectangle([4, 14, 9, 14], fill=asph[0])
    draw.rectangle([18, 14, 23, 14], fill=asph[0])
    draw.rectangle([9, 13, 18, 13], fill=pave[0])

    # 2. Back fork prongs of the straw cradle peeking behind the upper rim of the shoot
    # Left back fork tip (x=5..8, y=0..2)
    for x, y, c in [
        (6, 0, straw[0]), (7, 0, straw[0]),
        (5, 1, straw[0]), (6, 1, straw[4]), (7, 1, straw[3]), (8, 1, straw[0]),
        (5, 2, straw[0]), (6, 2, straw[3]), (7, 2, straw[2]), (8, 2, straw[0]),
    ]:
        px_set(img, x, y, c)

    # Right back fork tip (x=19..22, y=1..4)
    for x, y, c in [
        (20, 1, straw[0]), (21, 1, straw[0]),
        (19, 2, straw[0]), (20, 2, straw[4]), (21, 2, straw[3]), (22, 2, straw[0]),
        (19, 3, straw[0]), (20, 3, straw[3]), (21, 3, straw[2]), (22, 3, straw[0]),
        (20, 4, straw[1]), (21, 4, straw[0]),
    ]:
        px_set(img, x, y, c)

    # 3. Conical bamboo shoot lying sideways (x=1..30)
    # Define upper and lower Y bounds per X column for a plump conical shoot
    bounds = {
        1: (5, 8),
        2: (3, 10),
        3: (2, 11),
        4: (2, 11),
        5: (2, 11),
        6: (2, 11),
        7: (2, 11),
        8: (2, 11),
        9: (2, 11),
        10: (2, 11),
        11: (2, 10),
        12: (2, 10),
        13: (3, 10),
        14: (3, 10),
        15: (3, 10),
        16: (3, 9),
        17: (3, 9),
        18: (4, 9),
        19: (4, 9),
        20: (4, 9),
        21: (4, 8),
        22: (4, 8),
        23: (5, 8),
        24: (5, 8),
        25: (5, 8),
        26: (5, 8),
        27: (5, 7),
        28: (5, 7),
        29: (6, 7),
        30: (6, 6),
    }

    # Overlapping brown husks (x=5..24) + emerging green tip beyond rim (x=24..30)
    # Husk chevron tips pointing right
    husk_tips = [10.8, 15.6, 20.2, 24.3]

    for x in range(5, 31):
        yt, yb = bounds[x]
        ymid = 0.5 * (yt + yb)
        span = max(1.0, float(yb - yt))

        for y in range(yt, yb + 1):
            is_border = (y == yt or y == yb or x == 30)
            if x + 1 in bounds:
                nyt, nyb = bounds[x + 1]
                if y < nyt or y > nyb:
                    is_border = True

            # Determine whether pixel belongs to green tip beyond cradle rim (x >= 24)
            green_edge_x = 24.3 - abs(y - ymid) * 0.75
            in_green_tip = x > green_edge_x

            if in_green_tip:
                if is_border:
                    c = moss[1] if (y == yt and x < 29) else foliage[0]
                else:
                    rel_y = (y - yt) / span
                    if rel_y < 0.38:
                        c = foliage[6] if (x + y) % 2 == 0 else moss[5]
                    elif rel_y < 0.68:
                        c = foliage[5] if x < 27 else foliage[4]
                    else:
                        c = foliage[3]
                px_set(img, x, y, c)
            else:
                # Overlapping brown husk shading
                if is_border:
                    c = cha[1] if y == yt else cha[0]
                else:
                    rel_y = (y - yt) / span
                    # Check proximity to any husk chevron edge
                    edge_dist = 99.0
                    just_under_edge = False
                    for ht in husk_tips:
                        ex = ht - abs(y - ymid) * 0.85
                        d = ex - x
                        if 0.0 <= d < 1.05:
                            edge_dist = min(edge_dist, d)
                        elif -1.1 <= d < 0.0:
                            just_under_edge = True

                    if edge_dist < 1.05:
                        # Pale golden husk margin catching light
                        if ht > 23.0:
                            c = moss[4] if rel_y < 0.55 else moss[2]
                        else:
                            c = cha[7] if rel_y < 0.45 else (straw[4] if rel_y < 0.75 else cha[4])
                    elif just_under_edge:
                        # Dark overlap shadow cast onto the next husk
                        c = cha[2] if rel_y < 0.4 else cha[1]
                    else:
                        # 3/4 top-down cylindrical shading + fibrous streaks
                        streak = ((x * 3 + y * 5) % 4 == 0)
                        if rel_y < 0.28:
                            c = cha[7] if (x < 14 and not streak) else cha[6]
                        elif rel_y < 0.55:
                            c = cha[6] if not streak else cha[5]
                        elif rel_y < 0.78:
                            c = cha[4] if not streak else cha[3]
                        else:
                            c = cha[2] if not streak else cha[1]
                px_set(img, x, y, c)

    # 3/4 angled oval cut base on the left (x=1..5, y=2..11)
    for x in range(1, 6):
        yt, yb = bounds[x]
        for y in range(yt, yb + 1):
            # Oval cut plane mask
            dx = (x - 3.2) / 2.2
            dy = (y - 6.5) / 4.6
            dist2 = dx * dx + dy * dy
            if dist2 <= 1.12:
                if x == 1 or y == yt or y == yb or dist2 > 0.78:
                    if x == 5 and 3 <= y <= 10:
                        # Basal root nodules along cut collar
                        c = brick[4] if y % 2 == 1 else cha[2]
                    else:
                        c = cream[0] if y > 6 else cream[1]
                else:
                    # Creamy ivory cut bamboo flesh with vascular dot texture
                    if x <= 3 and y <= 6:
                        c = cream[6]
                    elif y <= 7:
                        c = cream[5] if (x + y) % 2 == 0 else cream[4]
                    else:
                        c = cream[3] if x == 4 else cream[4]
                px_set(img, x, y, c)

    # Accent green tip leaflet fold
    px_set(img, 26, 6, moss[5])
    px_set(img, 27, 6, foliage[6])
    px_set(img, 28, 6, foliage[5])
    px_set(img, 29, 6, foliage[4])

    # 4. Woven straw cradle bed & front forked supports cradling the lower shoot
    # Horizontal braided straw bed rails (x=5..22, y=10..12)
    for x in range(5, 23):
        px_set(img, x, 10, straw[0] if x in (5, 22) else (straw[5] if x % 2 == 0 else straw[4]))
        px_set(img, x, 11, straw[3] if (x + 1) % 2 == 0 else straw[2])
        px_set(img, x, 12, straw[0] if x % 3 == 0 else straw[1])
    draw.line([(6, 13), (21, 13)], fill=straw[0])

    # Left forked straw support (front prong rising at x=3..5, y=8..10; crossed feet at y=11..14)
    left_fork_pixels = [
        # Front rising fork arm hugging shoot base
        (3, 8, straw[0]), (4, 8, straw[0]),
        (3, 9, straw[0]), (4, 9, straw[5]), (5, 9, straw[3]), (6, 9, straw[0]),
        (4, 10, straw[4]), (5, 10, straw[3]),
        # Crossed straw legs below tie
        (3, 12, straw[0]), (4, 12, straw[4]), (5, 12, straw[2]), (7, 12, straw[3]), (8, 12, straw[0]),
        (2, 13, straw[0]), (3, 13, straw[4]), (4, 13, straw[2]), (5, 13, straw[0]),
        (7, 13, straw[0]), (8, 13, straw[3]), (9, 13, straw[1]), (10, 13, straw[0]),
        (2, 14, straw[0]), (3, 14, straw[2]), (4, 14, straw[0]),
        (8, 14, straw[0]), (9, 14, straw[1]), (10, 14, straw[0]),
    ]
    for x, y, c in left_fork_pixels:
        px_set(img, x, y, c)

    # Twine lashing on left fork waist
    for x, y, c in [(5, 10, brick[4]), (6, 10, brick[3]), (5, 11, brick[3]), (6, 11, brick[2]), (7, 11, brick[1])]:
        px_set(img, x, y, c)

    # Right forked straw support (front prong rising at x=21..23, y=7..10 so green tip juts past x=23!)
    right_fork_pixels = [
        (22, 7, straw[0]), (23, 7, straw[0]),
        (21, 8, straw[0]), (22, 8, straw[5]), (23, 8, straw[3]), (24, 8, straw[0]),
        (21, 9, straw[0]), (22, 9, straw[4]), (23, 9, straw[2]), (24, 9, straw[0]),
        (20, 10, straw[4]), (21, 10, straw[3]), (22, 10, straw[2]), (23, 10, straw[0]),
        # Crossed straw legs below tie
        (19, 12, straw[0]), (20, 12, straw[3]), (22, 12, straw[4]), (23, 12, straw[2]), (24, 12, straw[0]),
        (18, 13, straw[0]), (19, 13, straw[3]), (20, 13, straw[1]), (21, 13, straw[0]),
        (22, 13, straw[0]), (23, 13, straw[3]), (24, 13, straw[1]), (25, 13, straw[0]),
        (18, 14, straw[0]), (19, 14, straw[1]), (20, 14, straw[0]),
        (23, 14, straw[0]), (24, 14, straw[1]), (25, 14, straw[0]),
    ]
    for x, y, c in right_fork_pixels:
        px_set(img, x, y, c)

    # Twine lashing on right fork waist
    for x, y, c in [(20, 10, brick[4]), (21, 10, brick[3]), (20, 11, brick[3]), (21, 11, brick[2]), (22, 11, brick[1])]:
        px_set(img, x, y, c)

    return img


def _draw_twisted_towel_rope(
    img: Image.Image,
    x0: int,
    x1: int,
    y_top: int,
    y_rim: int,
    cloth_ramp: list[tuple[int, int, int, int]],
    stripe_ramp: list[tuple[int, int, int, int]],
) -> None:
    """Draws one thick striped bath towel twisted into a fat helical rope with scalloped edges."""
    w = x1 - x0 + 1
    period = 3.25

    # First build binary mask so outlines follow scalloped rope twists
    mask: set[tuple[int, int]] = set()
    for y in range(y_top, y_rim + 1):
        for x in range(x0, x1 + 1):
            u = (y - y_top) + 0.45 * (x - x0)
            phase = (u % period) / period
            # Round top corners and pinch 1px inward at helical twist creases
            if y == y_top and (x == x0 or x == x1):
                continue
            if x == x0 and phase < 0.22 and y > y_top + 1:
                continue
            if x == x1 and phase < 0.22 and y > y_top:
                continue
            mask.add((x, y))

    for (x, y) in mask:
        u = (y - y_top) + 0.45 * (x - x0)
        phase = (u % period) / period
        in_stripe = 0.40 <= phase <= 0.72

        is_outline = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (y == y_rim and x in (x0, x1))
        )

        if is_outline:
            # Outline each material with darkest shade of its own ramp
            if in_stripe:
                c = stripe_ramp[0]
            else:
                c = cloth_ramp[0]
            px_set(img, x, y, c)
            continue

        tx = (x - x0) / max(1.0, float(w - 1))
        # Helical twist furrow vs plump lobe ridge
        if phase < 0.18 or phase > 0.92:
            c = cloth_ramp[1] if tx > 0.55 else cloth_ramp[2]
        elif in_stripe:
            if tx < 0.30:
                c = stripe_ramp[5]
            elif tx < 0.58:
                c = stripe_ramp[4]
            elif tx < 0.80:
                c = stripe_ramp[3]
            else:
                c = stripe_ramp[2]
        else:
            lobe_top = 0.22 <= phase < 0.40
            if tx < 0.32:
                c = cloth_ramp[6] if lobe_top else cloth_ramp[5]
            elif tx < 0.62:
                c = cloth_ramp[5] if lobe_top else cloth_ramp[4]
            elif tx < 0.82:
                c = cloth_ramp[3]
            else:
                c = cloth_ramp[2]
        px_set(img, x, y, c)


def _draw_splayed_fringe(
    img: Image.Image,
    x0: int,
    x1: int,
    y_edge: int,
    cloth_ramp: list[tuple[int, int, int, int]],
) -> None:
    """Draws splayed bath-towel fringe tassels draping over the board's near edge."""
    # Knot/cuff band right at the near edge of the board
    for x in range(x0 + 1, x1):
        tx = (x - x0) / max(1.0, float(x1 - x0))
        px_set(img, x, y_edge, cloth_ramp[6] if tx < 0.45 else (cloth_ramp[4] if tx < 0.8 else cloth_ramp[3]))
    px_set(img, x0, y_edge, cloth_ramp[0])
    px_set(img, x1, y_edge, cloth_ramp[0])

    # Four splayed fringe strands fanning outward (y_edge+1 .. 15)
    strands = [
        # Left outer strand kicks 1px left
        [(x0, y_edge + 1, cloth_ramp[5]), (x0 - 1, y_edge + 2, cloth_ramp[6]), (x0 - 1, y_edge + 3, cloth_ramp[4])],
        # Mid-left long tassel
        [
            (x0 + 2, y_edge + 1, cloth_ramp[6]),
            (x0 + 2, y_edge + 2, cloth_ramp[5]),
            (x0 + 2, y_edge + 3, cloth_ramp[5]),
            (x0 + 2, y_edge + 4, cloth_ramp[3]),
        ],
        # Mid-right long tassel
        [
            (x0 + 5, y_edge + 1, cloth_ramp[5]),
            (x0 + 5, y_edge + 2, cloth_ramp[4]),
            (x0 + 5, y_edge + 3, cloth_ramp[3]),
            (x0 + 5, y_edge + 4, cloth_ramp[2]),
        ],
        # Right outer strand kicks 1px right
        [(x1, y_edge + 1, cloth_ramp[3]), (x1 + 1, y_edge + 2, cloth_ramp[3]), (x1 + 1, y_edge + 3, cloth_ramp[2])],
    ]

    # Subtle dark fringe backing/outline so individual splayed threads read crisply
    for strand in strands:
        sx_last, sy_last, _ = strand[-1]
        if sy_last + 1 < 16:
            px_set(img, sx_last, sy_last + 1, cloth_ramp[0])
        for sx, sy, _ in strand:
            for ox in (sx - 1, sx + 1):
                if 0 <= ox < 32 and 0 <= sy < 16:
                    r, g, b, a = img.getpixel((ox, sy))
                    if a == 0:
                        px_set(img, ox, sy, cloth_ramp[0])

    for strand in strands:
        for sx, sy, col in strand:
            px_set(img, sx, sy, col)


def draw_twisted_towel_stack() -> Image.Image:
    """32x16: Three thick striped bath towels lie twisted into fat ropes on a low board,
    with their splayed fringes hanging over the near edge."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    cream = PAL["cream"]
    cool = PAL["coolwhite"]
    blue = PAL["blue"]
    red = PAL["red"]
    teal = PAL["teal"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under the low board and hanging fringes
    draw.rectangle([2, 14, 29, 14], fill=asph[0])
    draw.rectangle([3, 15, 28, 15], fill=pave[0])

    # 2. Low wooden display board in 3/4 top-down perspective (x=1..30, y=6..14)
    # Short batten feet on left and right
    draw.rectangle([3, 13, 6, 14], fill=wood[0])
    draw.rectangle([4, 13, 5, 13], fill=wood[2])
    draw.rectangle([25, 13, 28, 14], fill=wood[0])
    draw.rectangle([26, 13, 27, 13], fill=wood[1])

    # Top plane of low board (y=6..10)
    draw.rectangle([1, 6, 30, 10], fill=wood[0])
    for y in range(7, 11):
        for x in range(2, 30):
            if y == 7 and x < 8:
                c = cedar[6]
            elif y == 8 and x % 5 != 0:
                c = cedar[3]
            elif x < 12:
                c = cedar[5]
            else:
                c = cedar[4]
            px_set(img, x, y, c)

    # Top-front bevel & front vertical edge of low board (y=10..13)
    for x in range(2, 30):
        px_set(img, x, 10, cedar[6] if x < 10 else cedar[5])
        px_set(img, x, 11, cedar[3] if x < 14 else cedar[2])
        px_set(img, x, 12, cedar[2] if x < 10 else cedar[1])
        px_set(img, x, 13, wood[0])
    for y in range(6, 14):
        px_set(img, 1, y, wood[0])
        px_set(img, 30, y, wood[0])

    # Cast shadows of towel ropes onto left & right visible board top
    for y in range(7, 11):
        px_set(img, 3, y, cedar[3])
        px_set(img, 28, y, cedar[2])
        px_set(img, 29, y, cedar[3])

    # 3. Left & right lower twisted striped bath towels (y=3..11)
    _draw_twisted_towel_rope(img, 4, 11, 3, 10, white, blue)
    _draw_twisted_towel_rope(img, 20, 27, 3, 10, cream, teal)

    # Cast shadow from elevated center towel onto inner edges of left & right towels
    for y in range(3, 11):
        px_set(img, 11, y, cool[0])
        px_set(img, 20, y, cream[0])
        if y >= 4:
            px_set(img, 21, y, cream[1])

    # Splayed fringes for left and right towels hanging over board's near edge (y=11..15)
    _draw_splayed_fringe(img, 4, 11, 11, white)
    _draw_splayed_fringe(img, 20, 27, 11, cream)

    # 4. Top-center elevated twisted striped bath towel stacked in the cleft (y=1..10)
    _draw_twisted_towel_rope(img, 12, 19, 1, 10, white, red)
    _draw_splayed_fringe(img, 12, 19, 10, white)

    return img


def draw_teapot_basket() -> Image.Image:
    """32x32: A golden wicker basket stands in the shape of a teapot,
    with an open oval mouth, a stubby woven spout and a thick loop handle opposite."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    yel = PAL["yellow"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft contact shadow under the basket (shifted slightly bottom-right for top-left light)
    for y in range(27, 31):
        for x in range(6, 26):
            dx = (x - 15.3) / 8.8
            dy = (y - 28.6) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px_set(img, x, y, asph[0] if d2 < 0.48 else pave[0])

    # 2. Thick braided wicker loop handle on the right (x=21..30, y=9..24) with open loop hole
    handle_outer: set[tuple[int, int]] = set()
    handle_hole: set[tuple[int, int]] = set()
    for y in range(9, 25):
        for x in range(21, 31):
            dx = (x - 24.6) / 5.4
            dy = (y - 16.5) / 7.4
            d = dx * dx + dy * dy
            if d <= 1.04 and x >= 21:
                handle_outer.add((x, y))
            hdx = (x - 24.7) / 2.35
            hdy = (y - 16.5) / 4.35
            if hdx * hdx + hdy * hdy <= 1.0 and x >= 23:
                handle_hole.add((x, y))

    handle_mask = handle_outer - handle_hole
    for (x, y) in handle_mask:
        is_edge = (
            (x - 1, y) not in handle_mask
            or (x + 1, y) not in handle_mask
            or (x, y - 1) not in handle_mask
            or (x, y + 1) not in handle_mask
        )
        if is_edge:
            px_set(img, x, y, yel[0])
        else:
            # Braided wicker twist stripes along the thick loop handle
            braid = (x + y) % 3
            if y <= 12:
                c = yel[5] if braid == 0 else (yel[4] if braid == 1 else yel[3])
            elif y <= 19:
                c = yel[4] if (x <= 28 and braid == 0) else (yel[3] if braid != 2 else yel[2])
            else:
                c = yel[3] if braid == 0 else (yel[2] if braid == 1 else yel[1])
            px_set(img, x, y, c)

    # Ensure handle interior hole stays strictly transparent
    for (x, y) in handle_hole:
        px_set(img, x, y, TRANSPARENT)

    # 3. Braided wicker base foot ring (x=9..20, y=26..29)
    foot_mask: set[tuple[int, int]] = set()
    for y in range(25, 30):
        for x in range(8, 22):
            dx = (x - 14.5) / 6.0
            dy = (y - 27.3) / 1.9
            if dx * dx + dy * dy <= 1.0:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = (
            (x - 1, y) not in foot_mask
            or (x + 1, y) not in foot_mask
            or (x, y + 1) not in foot_mask
        )
        if is_edge:
            px_set(img, x, y, wood[0] if (x > 16 and y >= 28) else yel[0])
        else:
            twist = (x + y) % 2 == 0
            if x < 13:
                c = yel[4] if twist else yel[3]
            elif x < 17:
                c = yel[3] if twist else yel[2]
            else:
                c = yel[2] if twist else yel[1]
            px_set(img, x, y, c)

    # 4. Globular golden wicker teapot belly (cx=14.5, cy=18.0, x=6..23, y=9..27)
    belly_mask: set[tuple[int, int]] = set()
    cx, cy = 14.5, 18.0
    rx, ry = 8.7, 9.1
    for y in range(8, 28):
        for x in range(6, 24):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Slightly fuller lower-mid teapot belly taper
            taper = 1.0 - 0.08 * (-ny)
            if (nx / taper) ** 2 + ny * ny <= 1.0:
                belly_mask.add((x, y))

    for (x, y) in belly_mask:
        is_edge = (
            (x - 1, y) not in belly_mask
            or (x + 1, y) not in belly_mask
            or (x, y - 1) not in belly_mask
            or (x, y + 1) not in belly_mask
        )
        if is_edge:
            px_set(img, x, y, wood[0] if (y >= 26 and x >= 16) else yel[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        # Top-left directional lighting
        light = (-0.56 * nx) + (-0.58 * ny) + (0.59 * nz)

        # Curved meridian ribs + staggered horizontal over-under wicker weave
        lon = int(round((math.atan2(nx, nz) + 1.6) * 5.2))
        course = (y - 9) // 2
        row_top = ((y - 9) % 2 == 0)
        over_strand = ((lon + course) % 2 == 0)

        weave_delta = 0.0
        if over_strand:
            weave_delta += 0.10 if row_top else -0.05
        else:
            weave_delta -= 0.14

        # Vertical warp rib groove accent
        rib_phase = abs(((math.atan2(nx, nz) + 1.6) * 5.2) - lon)
        if rib_phase > 0.36:
            weave_delta -= 0.10

        val = light + weave_delta
        if val > 0.72:
            c = yel[5]
        elif val > 0.44:
            c = yel[4]
        elif val > 0.16:
            c = yel[3]
        elif val > -0.14:
            c = yel[2]
        else:
            # Subtle ambient bounce just inside right edge so weave remains legible
            c = yel[2] if (x == 22 and row_top and over_strand) else yel[1]
        px_set(img, x, y, c)

    # Rattan binding stitches where handle meets right side of belly
    for y_bind in (10, 11, 22, 23):
        px_set(img, 21, y_bind, yel[1])
        px_set(img, 22, y_bind, yel[4] if y_bind < 15 else yel[3])
        px_set(img, 23, y_bind, yel[2])

    # 5. Stubby woven spout on the left (x=1..8, y=11..20) angled up-left
    spout_mask: set[tuple[int, int]] = set()
    for y in range(10, 21):
        for x in range(1, 9):
            # Axis from base (7.5, 16.8) to tip (2.5, 12.8)
            vx, vy = -5.0, -4.0
            vlen2 = vx * vx + vy * vy
            t = ((x - 7.5) * vx + (y - 16.8) * vy) / vlen2
            if -0.08 <= t <= 1.06:
                px_proj = 7.5 + t * vx
                py_proj = 16.8 + t * vy
                perp = math.hypot(x - px_proj, y - py_proj)
                radius = 3.15 * (1.0 - 0.34 * max(0.0, t))
                if perp <= radius:
                    spout_mask.add((x, y))

    for (x, y) in spout_mask:
        is_edge = (
            (x - 1, y) not in spout_mask
            or (x, y - 1) not in spout_mask
            or (x, y + 1) not in spout_mask
        )
        # Seam collar where stubby spout joins the woven belly (x=7..8)
        if x >= 7 and (x, y) in belly_mask:
            if x == 8:
                px_set(img, x, y, yel[1] if y % 2 == 0 else yel[2])
                continue
            if y in (13, 20):
                px_set(img, x, y, yel[0])
                continue

        if is_edge and x < 7:
            px_set(img, x, y, yel[0])
        else:
            # Diagonal wrapped wicker rings along spout cylinder
            vx, vy = -5.0, -4.0
            t = ((x - 7.5) * vx + (y - 16.8) * vy) / 41.0
            cross = ((x - 7.5) * (-4.0) - (y - 16.8) * (-5.0)) / 6.4
            ring = int(round(t * 6.0)) % 2 == 0
            if cross < -0.55:
                c = yel[5] if ring else yel[4]
            elif cross < 0.45:
                c = yel[4] if ring else yel[3]
            elif cross < 1.35:
                c = yel[2] if ring else yel[3]
            else:
                c = yel[1]
            px_set(img, x, y, c)

    # 3/4 oval mouth at tip of stubby spout (x=1..4, y=11..15)
    spout_tip_pixels = [
        (2, 11, yel[0]), (3, 11, yel[0]),
        (1, 12, yel[0]), (2, 12, wood[0]), (3, 12, yel[4]), (4, 12, yel[5]),
        (1, 13, yel[0]), (2, 13, wood[0]), (3, 13, yel[0]), (4, 13, yel[4]),
        (1, 14, yel[0]), (2, 14, yel[3]), (3, 14, yel[4]),
        (2, 15, yel[0]),
    ]
    for sx, sy, sc in spout_tip_pixels:
        px_set(img, sx, sy, sc)

    # 6. Rolled braided rim & open oval mouth on top (cx=14.5, cy=8.0, x=8..21, y=4..12)
    rim_outer: set[tuple[int, int]] = set()
    mouth_inner: set[tuple[int, int]] = set()
    for y in range(4, 13):
        for x in range(8, 22):
            odx = (x - 14.5) / 6.6
            ody = (y - 8.0) / 3.9
            if odx * odx + ody * ody <= 1.0:
                rim_outer.add((x, y))
            idx = (x - 14.5) / 4.4
            idy = (y - 8.0) / 2.1
            if idx * idx + idy * idy <= 1.0:
                mouth_inner.add((x, y))

    # Undercut neck shadow directly beneath front rolled rim
    for (x, y) in rim_outer:
        if (x, y + 1) not in rim_outer and (x, y + 1) in belly_mask and y >= 10:
            px_set(img, x, y + 1, yel[1] if x < 16 else yel[0])

    # Rolled braided wicker collar
    rim_band = rim_outer - mouth_inner
    for (x, y) in rim_band:
        is_outer_edge = (
            (x - 1, y) not in rim_outer
            or (x + 1, y) not in rim_outer
            or (x, y - 1) not in rim_outer
            or (x, y + 1) not in rim_outer
        )
        is_inner_edge = (
            (x - 1, y) in mouth_inner
            or (x + 1, y) in mouth_inner
            or (x, y - 1) in mouth_inner
            or (x, y + 1) in mouth_inner
        )
        if is_outer_edge:
            px_set(img, x, y, yel[0])
        else:
            # Diagonal rope-braid notches around the oval rim
            ang_idx = int(round((math.atan2(y - 8.0, x - 14.5) + math.pi) * 4.5))
            braid_hi = (ang_idx % 2 == 0)
            if x < 15 and y <= 9:
                c = yel[5] if braid_hi else yel[4]
            elif x < 17 and not is_inner_edge:
                c = yel[5] if (y >= 10 and x <= 13 and braid_hi) else (yel[4] if braid_hi else yel[3])
            elif x < 18:
                c = yel[4] if braid_hi else yel[3]
            else:
                c = yel[3] if braid_hi else yel[2]
            px_set(img, x, y, c)

    # Hollow open oval mouth interior showing 3/4 basket depth
    for (x, y) in mouth_inner:
        is_mouth_border = (
            (x - 1, y) not in mouth_inner
            or (x + 1, y) not in mouth_inner
            or (x, y - 1) not in mouth_inner
            or (x, y + 1) not in mouth_inner
        )
        if is_mouth_border and (y <= 6 or x <= 11):
            c = yel[0]
        elif x <= 14 and y <= 8:
            # Cast shadow inside front-left/top-left interior wall
            c = wood[0]
        elif x <= 15 or y <= 7:
            c = yel[0]
        else:
            # Opposite lower-right inner basket wall catching angled light
            c = straw[2] if (x + y) % 2 == 0 and x == 17 and y == 8 else (yel[2] if (x + y) % 2 == 0 else yel[1])
        px_set(img, x, y, c)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-bamboo-shoot-cradle", (32, 16), draw_bamboo_shoot_cradle()),
        ("fa-market-twisted-towel-stack", (32, 16), draw_twisted_towel_stack()),
        ("fa-market-teapot-basket", (32, 32), draw_teapot_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()