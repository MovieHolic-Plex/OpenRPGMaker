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
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_walnut_mirror_stand() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    glass = PAL["glass"]
    pink = PAL["pink"]
    asphalt = PAL["asphalt"]
    pave = PAL["pavement"]

    # 1. Soft ground contact shadow (opaque dark ramp shades)
    hspan(img, 9, 22, 28, pave[0])
    hspan(img, 7, 24, 29, asphalt[0])
    hspan(img, 10, 21, 30, pave[0])
    for sx, sy in [(4, 24), (5, 24), (26, 24), (27, 24), (6, 30), (7, 30), (24, 30), (25, 30)]:
        put(img, sx, sy, asphalt[0])

    # 2. Back twig feet (sticking out behind lower walnut bowl)
    back_left_twig = [
        (5, 20, dwood[0]), (6, 20, dwood[3]),
        (4, 21, dwood[0]), (5, 21, wood[4]), (6, 21, dwood[2]),
        (3, 21, dwood[0]), (2, 21, dwood[3]),  # tiny twig spur
        (3, 22, dwood[0]), (4, 22, wood[4]), (5, 22, dwood[2]),
        (3, 23, dwood[0]), (4, 23, dwood[3]),
        (4, 24, dwood[0]),
    ]
    back_right_twig = [
        (25, 20, dwood[2]), (26, 20, dwood[0]),
        (25, 21, dwood[2]), (26, 21, wood[3]), (27, 21, dwood[0]),
        (28, 21, dwood[2]), (29, 21, dwood[0]),  # tiny twig spur
        (26, 22, dwood[1]), (27, 22, dwood[3]), (28, 22, dwood[0]),
        (27, 23, dwood[2]), (28, 23, dwood[0]),
        (27, 24, dwood[0]),
    ]
    for x, y, c in back_left_twig + back_right_twig:
        put(img, x, y, c)

    # 3. Upright walnut shell half (y=1..18)
    upright_spans = {
        1: (15, 16),
        2: (13, 18),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (7, 24),
        15: (7, 24),
        16: (8, 23),
        17: (9, 22),
        18: (10, 21),
    }

    # Draw outer walnut shell body & top-plane shell thickness
    for y, (x0, x1) in upright_spans.items():
        for x in range(x0, x1 + 1):
            is_top_edge = (y == 1) or (y - 1 in upright_spans and (x < upright_spans[y - 1][0] or x > upright_spans[y - 1][1]))
            is_bot_edge = (y == 18) or (y + 1 in upright_spans and (x < upright_spans[y + 1][0] or x > upright_spans[y + 1][1]))
            if x == x0 or x == x1 or is_top_edge or is_bot_edge:
                if x <= 14 and y <= 9:
                    put(img, x, y, wood[1])
                else:
                    put(img, x, y, wood[0])
            else:
                # 3/4 top shell crown thickness at y=2..4 & wrinkled outer shell rim
                if y <= 3:
                    col = cha[6] if x < 16 else wood[4]
                elif x <= x0 + 1:
                    col = wood[5] if (x + y) % 3 != 0 else wood[4]
                elif x >= x1 - 1:
                    col = wood[2] if (x + y) % 3 != 0 else wood[1]
                else:
                    # Inner flat woody walnut split face surrounding mirror
                    col = cedar[5] if (x + y) < 26 else (cedar[4] if x < 17 else cedar[3])
                put(img, x, y, col)

    # Walnut apex highlight & shell ridge pits on upright half
    put(img, 15, 2, cha[6])
    put(img, 14, 2, cha[5])
    put(img, 11, 3, cha[6])
    put(img, 12, 3, cha[5])
    for px, py in [(7, 8), (7, 11), (8, 14)]:
        put(img, px, py, wood[3])
    for px, py in [(24, 8), (24, 11), (23, 14)]:
        put(img, px, py, wood[1])

    # 4. Silver oval mirror inside upright half (y=4..16, x=9..22)
    mirror_outer = {
        4: (13, 18),
        5: (11, 20),
        6: (10, 21),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (10, 21),
        15: (11, 20),
        16: (13, 18),
    }
    mirror_glass = {
        6: (12, 19),
        7: (11, 20),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (11, 20),
        14: (12, 19),
    }

    # Draw silver bezel frame
    for y, (x0, x1) in mirror_outer.items():
        for x in range(x0, x1 + 1):
            is_outer_ring = (
                x == x0
                or x == x1
                or y in (4, 16)
                or (y - 1 in mirror_outer and (x < mirror_outer[y - 1][0] or x > mirror_outer[y - 1][1]))
                or (y + 1 in mirror_outer and (x < mirror_outer[y + 1][0] or x > mirror_outer[y + 1][1]))
            )
            if is_outer_ring:
                if x + y <= 22:
                    put(img, x, y, steel[2])
                elif x + y >= 31:
                    put(img, x, y, steel[0])
                else:
                    put(img, x, y, steel[1])
            else:
                if x + y <= 21:
                    put(img, x, y, white[6])
                elif x + y <= 25:
                    put(img, x, y, steel[6])
                elif x + y <= 30:
                    put(img, x, y, steel[4])
                else:
                    put(img, x, y, steel[2])

    # Draw mirror glass surface with crisp diagonal specular reflections
    for y, (x0, x1) in mirror_glass.items():
        for x in range(x0, x1 + 1):
            diag = x + y
            if diag in (20, 21):
                col = white[6]
            elif diag == 19 or diag == 22:
                col = cwhite[5]
            elif diag == 25:
                col = cwhite[4]
            elif diag <= 24:
                col = glass[6] if x <= 15 else cwhite[3]
            elif diag <= 28:
                col = glass[5] if x <= 14 else cwhite[2]
            else:
                col = cwhite[1] if x <= 18 else steel[3]
            put(img, x, y, col)

    # Top-left bezel specular glint
    put(img, 12, 5, white[6])
    put(img, 13, 5, steel[6])

    # 5. Horizontal lower walnut shell half + shallow pink-lined tray (y=16..27)
    # Front curved walnut shell bowl face first (y=19..27)
    bowl_spans = {
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
        25: (8, 23),
        26: (11, 20),
        27: (14, 17),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            is_bot = (y == 27) or (y + 1 in bowl_spans and (x < bowl_spans[y + 1][0] or x > bowl_spans[y + 1][1]))
            if x == x0 or x == x1 or is_bot:
                put(img, x, y, wood[0])
            else:
                # Top-left lit curved walnut belly with wrinkled texture & central seam
                if x == 15:
                    col = cha[5] if y < 25 else wood[4]
                elif x == 16:
                    col = wood[2] if y < 25 else wood[1]
                elif x < 10:
                    col = cha[5] if y <= 22 else wood[4]
                elif x < 15:
                    col = wood[5] if y <= 23 else wood[3]
                elif x < 21:
                    col = wood[3] if y <= 23 else wood[2]
                else:
                    col = wood[2] if y <= 22 else wood[1]
                put(img, x, y, col)

    # Wrinkled walnut shell pits & ridges on front face
    walnut_pits = [
        (7, 22, wood[3]), (8, 23, cha[6]), (11, 23, wood[2]), (12, 24, cha[5]),
        (13, 25, wood[2]), (18, 24, wood[1]), (20, 23, wood[1]), (21, 24, wood[3]),
        (23, 22, wood[1]), (10, 25, wood[2]), (19, 25, wood[1]),
    ]
    for px, py, pc in walnut_pits:
        put(img, px, py, pc)

    # Top plane of lower walnut half (woody split rim y=16..23)
    rim_top_spans = {
        16: (9, 22),
        17: (6, 25),
        18: (5, 26),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (7, 24),
        23: (11, 20),
    }
    for y, (x0, x1) in rim_top_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, wood[1] if x < 16 and y <= 19 else wood[0])
            elif y == 16:
                put(img, x, y, wood[2] if 13 <= x <= 18 else cedar[3])
            else:
                if y >= 22 or (y == 21 and (x <= 7 or x >= 24)):
                    # Front raised woody lip catching light on left
                    col = cedar[6] if x < 14 else (cedar[5] if x < 19 else cedar[3])
                else:
                    col = cedar[5] if x < 15 else (cedar[4] if x < 21 else cedar[3])
                put(img, x, y, col)

    # Woody walnut hinge septum at back-center of tray
    hspan(img, 14, 17, 16, wood[1])
    put(img, 15, 17, cedar[4])
    put(img, 16, 17, cedar[3])

    # Shallow pink-lined tray recessed inside the top plane (y=17..21, x=7..24)
    tray_spans = {
        17: (10, 21),
        18: (7, 24),
        19: (6, 25),
        20: (7, 24),
        21: (9, 22),
    }
    for y, (x0, x1) in tray_spans.items():
        for x in range(x0, x1 + 1):
            if y == 17 and 14 <= x <= 17:
                put(img, x, y, pink[0])
            elif y == 17:
                # Recessed back inner wall of tray in shadow
                put(img, x, y, pink[0] if x >= 13 else pink[1])
            elif y == 18:
                if x in (x0, x0 + 1):
                    col = pink[1]
                elif x == x1:
                    col = pink[2]
                else:
                    col = pink[2] if x < 17 else pink[3]
                put(img, x, y, col)
            elif y == 19:
                if x == x0:
                    col = pink[1]
                elif x == x1:
                    col = pink[3]
                elif (x - 8) % 4 == 0:
                    col = pink[2]  # subtle quilted velvet pleat
                else:
                    col = pink[4] if 10 <= x <= 19 else pink[3]
                put(img, x, y, col)
            elif y == 20:
                if x == x0:
                    col = pink[2]
                elif 10 <= x <= 18:
                    col = pink[5] if (x % 3 != 0) else pink[4]
                else:
                    col = pink[4] if x < 22 else pink[3]
                put(img, x, y, col)
            else:  # y == 21
                col = pink[4] if 11 <= x <= 18 else pink[3]
                put(img, x, y, col)

    # 6. Front gnarled twig feet protruding from under walnut bowl (y=25..30)
    front_left_twig = [
        (8, 26, dwood[0]), (9, 26, wood[4]), (10, 26, dwood[2]),
        (7, 27, dwood[0]), (8, 27, cedar[4]), (9, 27, dwood[3]), (10, 27, dwood[0]),
        (6, 28, dwood[0]), (7, 28, wood[4]), (8, 28, dwood[2]), (9, 28, wood[3]), (10, 28, dwood[0]),
        (6, 29, dwood[0]), (7, 29, dwood[3]), (8, 29, dwood[0]), (9, 29, dwood[0]),  # forked twig toe
        (6, 30, dwood[0]), (7, 30, dwood[0]),
    ]
    front_right_twig = [
        (21, 26, dwood[2]), (22, 26, wood[3]), (23, 26, dwood[0]),
        (21, 27, dwood[0]), (22, 27, dwood[3]), (23, 27, wood[4]), (24, 27, dwood[0]),
        (21, 28, dwood[0]), (22, 28, dwood[2]), (23, 28, dwood[3]), (24, 28, wood[3]), (25, 28, dwood[0]),
        (22, 29, dwood[0]), (23, 29, dwood[0]), (24, 29, dwood[2]), (25, 29, dwood[0]),  # forked twig toe
        (24, 30, dwood[0]), (25, 30, dwood[0]),
    ]
    for x, y, c in front_left_twig + front_right_twig:
        put(img, x, y, c)

    return img


def draw_petal_pinwheel_quilt_rug() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    navy = PAL["navy"]
    white = PAL["white"]
    roof = PAL["rooftile"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    cx, cy = 15.5, 13.0
    sx, sy = 13.5, 10.6
    # Five pansy petal angles: 2 upper, 2 lateral, 1 broad lower pansy lobe
    petal_angles = [-125.0, -55.0, 16.0, 90.0, 164.0]
    petal_spans = [47.0, 47.0, 47.0, 49.0, 47.0]

    def angle_diff_deg(a: float, b: float) -> float:
        d = (a - b + 180.0) % 360.0 - 180.0
        return d

    def petal_eval(px: float, py: float, k: int) -> tuple[bool, float, float, float]:
        dx = (px - cx) / sx
        dy = (py - cy) / sy
        r = math.hypot(dx, dy)
        if r < 0.05:
            return (True, r, 0.0, 1.0)
        ang = math.degrees(math.atan2(dy, dx))
        # Subtle pinwheel swirl offset along radius
        swirl = 11.0 * max(0.0, r - 0.25)
        d_ang = angle_diff_deg(ang, petal_angles[k] + swirl)
        hspan_deg = petal_spans[k]
        u = d_ang / hspan_deg
        if abs(u) >= 1.0:
            return (False, r, u, 0.0)

        # Heart-shaped bilobed pansy petal with deep outer V-notch at u=0
        env = math.cos(u * math.pi * 0.44) ** 0.52
        notch = 0.29 * math.exp(-((u / 0.18) ** 2))
        boost = 0.115 * math.exp(-(((abs(u) - 0.43) / 0.23) ** 2))
        r_max = env - notch + boost
        if k == 3:
            r_max *= 1.03  # slightly fuller bottom pansy petal
        inside = r <= r_max
        return (inside, r, u, r_max)

    # Precompute top-plane membership & cyclic pinwheel top-petal ownership
    top_owner: dict[tuple[int, int], int] = {}
    top_meta: dict[tuple[int, int], tuple[float, float, float, bool]] = {}

    for y in range(32):
        for x in range(32):
            hits: list[int] = []
            evals: dict[int, tuple[float, float, float]] = {}
            for k in range(5):
                inside, r, u, r_max = petal_eval(x + 0.5, y + 0.5, k)
                if inside:
                    hits.append(k)
                    evals[k] = (r, u, r_max)
            if not hits:
                continue
            # Cyclic pinwheel rule: petal k overlaps petal (k + 1) % 5 clockwise
            chosen = hits[0]
            for k in range(5):
                nxt = (k + 1) % 5
                if k in hits and nxt in hits:
                    chosen = k
                    break
            # Check if the overlapping neighbor (chosen - 1) % 5 is very close (casts overlap shadow)
            prev_k = (chosen - 1) % 5
            in_prev_near, _, _, _ = petal_eval(x + 0.5 - 0.9, y + 0.5 - 0.7, prev_k)
            prev_close = False
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)]:
                ins_p, _, _, _ = petal_eval(x + 0.5 + ox, y + 0.5 + oy, prev_k)
                if ins_p and prev_k != chosen:
                    # Only cast shadow if prev_k would actually sit on top of chosen
                    prev_close = True
                    break
            r, u, r_max = evals[chosen]
            top_owner[(x, y)] = chosen
            top_meta[(x, y)] = (r, u, r_max, prev_close)

    # 1. Contact shadow beneath thick felt front face (dy = +4)
    for (x, y) in top_owner:
        if (x + 1, y + 3) not in top_owner and (x + 1, y + 4) not in top_owner:
            if y + 4 < 32:
                put(img, x + 1, y + 4, asphalt[0])
        if (x, y + 4) not in top_owner and y >= 16:
            put(img, x, y + 4, asphalt[0])

    # 2. Thick 3px plush felt front face (3/4 vertical depth under notched petals)
    felt_face_pixels: set[tuple[int, int]] = set()
    for y in range(32):
        for x in range(32):
            if (x, y) in top_owner:
                continue
            for dy in (1, 2, 3):
                if (x, y - dy) in top_owner:
                    felt_face_pixels.add((x, y))
                    break

    for (x, y) in sorted(felt_face_pixels):
        is_bottom_outline = (x, y + 1) not in felt_face_pixels and (x, y + 1) not in top_owner
        is_side_outline = (
            ((x - 1, y) not in felt_face_pixels and (x - 1, y) not in top_owner)
            or ((x + 1, y) not in felt_face_pixels and (x + 1, y) not in top_owner)
        )
        if is_bottom_outline or is_side_outline:
            put(img, x, y, ink[0])
        else:
            # Vertical wool felt edge shading + blanket-stitch vertical texture
            if x < 15:
                col = navy[3] if (x % 3 == 0) else ink[2]
            elif x < 21:
                col = navy[2] if (x % 3 == 0) else ink[1]
            else:
                col = navy[1] if (x % 3 == 0) else ink[1]
            put(img, x, y, col)

    # 3. Render top-plane violet felt lobes with pinwheel creases, quilt stitches & pansy blotch
    for (x, y), k in top_owner.items():
        r, u, r_max, under_flap = top_meta[(x, y)]

        # Check outer boundary of the rug's top surface
        is_outer_rim = False
        is_top_left_rim = False
        for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
            if (nx, ny) not in top_owner:
                is_outer_rim = True
                if nx < x or ny < y:
                    is_top_left_rim = True

        # Check leading overlapping pinwheel flap edge (where neighbor belongs to (k + 1) % 5)
        nxt_k = (k + 1) % 5
        is_leading_edge = False
        is_leading_inner = False
        for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
            if top_owner.get((nx, ny)) == nxt_k:
                is_leading_edge = True
                break
        if not is_leading_edge:
            for nx, ny in [(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2), (x - 1, y - 1), (x + 1, y + 1)]:
                if top_owner.get((nx, ny)) == nxt_k:
                    is_leading_inner = True
                    break

        if is_outer_rim:
            if is_top_left_rim and (x + y < 32):
                col = ink[1]
            else:
                col = ink[0]
        elif is_leading_edge:
            # Crisp dark violet cut-felt pinwheel overlap edge
            col = ink[1] if (x + y) < 30 else ink[0]
        elif under_flap:
            # Cast shadow on the tucked under-petal in the pinwheel
            col = ink[1] if r < 0.62 else navy[2]
        elif is_leading_inner:
            # Raised plush felt lip + running quilt stitch along the overlapping flap
            if (x + y) % 3 == 0 and r < r_max - 0.10:
                col = white[2] if k in (0, 1, 4) else navy[5]
            else:
                col = navy[5] if k in (0, 4) else navy[4]
        else:
            # Inner pansy velvet blotch & radiating dark pansy whiskers around yellow center
            if r < 0.53:
                whisker = abs(u) < 0.07 or abs(abs(u) - 0.42) < 0.06
                if whisker and r < 0.49:
                    col = ink[0]
                else:
                    col = roof[1] if (x + y) % 2 == 0 else ink[2]
            else:
                # Quilted contour stitch line inset from the notched outer border
                dist_from_edge = r_max - r
                is_quilt_stitch = (0.11 <= dist_from_edge <= 0.16) and ((x + y) % 2 == 0)

                # Directional top-left lighting + subtle lobe tonal variation
                light_bias = ((15.5 - x) * 0.025 + (13.0 - y) * 0.03)
                # Gentle pillowed puff on each sub-lobe peak
                lobe_puff = 0.08 * math.exp(-(((abs(u) - 0.42) / 0.25) ** 2))
                petal_tint = {0: 0.10, 4: 0.06, 1: 0.02, 3: -0.01, 2: -0.07}[k]
                val = 0.55 + light_bias + lobe_puff + petal_tint

                if is_quilt_stitch:
                    col = white[2] if val > 0.56 else navy[5]
                elif val > 0.74:
                    col = white[2]
                elif val > 0.64:
                    col = navy[5] if (x + y) % 3 != 0 else white[1]
                elif val > 0.51:
                    col = navy[4]
                elif val > 0.40:
                    col = navy[3]
                else:
                    col = navy[2]

        put(img, x, y, col)

    # 4. Plump buttery yellow quilted center cushion (centered at (15.5, 12.8))
    ycx, ycy = 15.5, 12.8
    yrx, yry = 4.3, 3.5

    # 1px bottom plush thickness/seam shadow under yellow cushion
    for y in range(8, 19):
        for x in range(10, 22):
            d_bot = math.hypot((x + 0.5 - ycx) / yrx, (y + 0.5 - (ycy + 1.0)) / yry)
            d_top = math.hypot((x + 0.5 - ycx) / yrx, (y + 0.5 - ycy) / yry)
            if d_bot <= 1.02 and d_top > 1.0:
                put(img, x, y, yellow[0] if x >= 15 else yellow[1])

    for y in range(8, 18):
        for x in range(10, 22):
            nx = (x + 0.5 - ycx) / yrx
            ny = (y + 0.5 - ycy) / yry
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.82:
                    col = yellow[1] if (nx + ny) < 0 else yellow[0]
                elif x in (15, 16) and y == 13:
                    # Quilted center button tuft dimple
                    col = yellow[2] if x == 16 else yellow[3]
                elif nx + ny < -0.55:
                    col = cream[6]
                elif nx + ny < -0.15:
                    col = yellow[5]
                elif nx + ny < 0.35:
                    col = yellow[4]
                else:
                    col = yellow[3] if d < 0.70 else yellow[2]
                put(img, x, y, col)

    put(img, 14, 11, cream[6])
    put(img, 15, 12, yellow[5])

    return img


def draw_bowling_ball(
    img: Image.Image,
    bx: int,
    by: int,
    ramp: list[tuple[int, int, int, int]],
    holes: list[tuple[int, int]],
) -> None:
    # 6x6 sphere template (0..5 x 0..5) with top-left light, white gloss & 3 distinct finger holes
    white_shine = PAL["white"][6]
    hole_set = set(holes)
    row_ranges = {
        0: (1, 4),
        1: (0, 5),
        2: (0, 5),
        3: (0, 5),
        4: (0, 5),
        5: (1, 4),
    }
    shade_grid = [
        [-1, 3, 4, 3, 2, -1],
        [3, 5, 5, 4, 3, 1],
        [4, 5, 4, 4, 3, 1],
        [3, 4, 4, 3, 3, 1],
        [2, 3, 3, 2, 1, 0],
        [-1, 1, 1, 1, 0, -1],
    ]
    for dy, (dx0, dx1) in row_ranges.items():
        for dx in range(dx0, dx1 + 1):
            if (dx, dy) == (1, 1):
                col = white_shine
            elif (dx, dy) in hole_set:
                col = ramp[0]
            else:
                idx = shade_grid[dy][dx]
                col = ramp[idx]
            put(img, bx + dx, by + dy, col)


def draw_peapod_bowling_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fol = PAL["foliage"]
    grn = PAL["green"]
    mid = PAL["midori"]
    moss = PAL["moss"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow along y=15 and moss outer base
    hspan(img, 3, 28, 15, asphalt[0])
    put(img, 2, 14, moss[0])
    put(img, 29, 14, moss[0])

    # 2. Lush textured moss bed underneath & flanking the split pea pod (y=9..14, x=1..30)
    moss_spans = {
        9: [(2, 4), (27, 29)],
        10: [(1, 6), (25, 30)],
        11: [(1, 8), (23, 30)],
        12: [(1, 30)],
        13: [(2, 29)],
        14: [(3, 28)],
    }
    for y, segs in moss_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                is_edge = (
                    x == x0
                    or x == x1
                    or y == 14
                    or (y == 9)
                    or (y == 10 and x in (1, 30))
                )
                if is_edge:
                    col = moss[0] if (y >= 13 or x >= 27) else moss[1]
                elif y <= 11 and x <= 5:
                    col = moss[5] if (x + y) % 2 == 0 else moss[4]
                elif y <= 11 and x >= 26:
                    col = moss[4] if (x + y) % 2 == 0 else moss[3]
                elif y == 12 and 6 <= x <= 25:
                    # Cast shadow directly beneath pea pod belly
                    col = moss[0] if x % 2 == 0 else moss[1]
                else:
                    # Bumpy tufted front moss texture
                    tuft = (x * 3 + y * 5) % 5
                    if tuft == 0 and x < 22:
                        col = moss[4]
                    elif tuft in (1, 2):
                        col = moss[3]
                    else:
                        col = moss[2]
                put(img, x, y, col)

    # Extra bright moss tuft highlights on top-left & front clumps
    for mx, my, mc in [
        (2, 10, moss[5]), (3, 10, moss[5]), (2, 11, moss[4]),
        (6, 13, moss[4]), (7, 13, moss[5]), (12, 13, moss[4]),
        (18, 13, moss[4]), (23, 13, moss[3]), (28, 10, moss[4]),
    ]:
        put(img, mx, my, mc)

    # 3. Back split pea-pod valve, stem curl & open pithy trough (y=1..9, x=1..30)
    back_pod_spans = {
        2: (5, 25),
        3: (3, 27),
        4: (2, 28),
        5: (2, 30),
        6: (2, 30),
        7: (3, 29),
        8: (3, 28),
    }
    for y, (x0, x1) in back_pod_spans.items():
        for x in range(x0, x1 + 1):
            is_top_outline = (
                y == 2
                or (y == 3 and x in (3, 4, 26, 27))
                or (y == 4 and x in (2, 28))
                or (y == 5 and x in (29, 30))
                or x == x0
                or x == x1
            )
            if is_top_outline:
                put(img, x, y, fol[0])
            elif y == 3 and 5 <= x <= 25:
                # Lit upper split rim of back pod half
                put(img, x, y, fol[6] if x <= 17 else fol[5])
            elif y == 4 and x in (3, 4, 26, 27):
                put(img, x, y, fol[5] if x < 15 else fol[4])
            else:
                # Inner pod cavity behind spheres & septum ridges
                if x in (9, 10, 15, 16, 21, 22):
                    put(img, x, y, mid[5] if y <= 5 else fol[2])
                else:
                    put(img, x, y, fol[1] if y >= 6 else fol[2])

    # Left curved stem & calyx curl (x=1..3, y=1..6)
    stem_pixels = [
        (2, 1, fol[0]), (3, 1, fol[0]),
        (1, 2, fol[0]), (2, 2, fol[6]), (3, 2, fol[4]),
        (1, 3, fol[0]), (2, 3, fol[5]), (3, 3, fol[3]),
        (1, 4, fol[0]), (2, 4, fol[4]),
        (2, 5, fol[0]),
    ]
    for sx, sy, sc in stem_pixels:
        put(img, sx, sy, sc)

    # Right tapered pod tip beak (x=28..30, y=4..8)
    beak_pixels = [
        (28, 4, fol[0]), (29, 4, fol[0]),
        (28, 5, fol[5]), (29, 5, fol[5]), (30, 5, fol[0]),
        (28, 6, fol[4]), (29, 6, fol[4]), (30, 6, fol[2]), (31, 6, fol[0]),
        (28, 7, fol[3]), (29, 7, fol[2]), (30, 7, fol[0]),
        (28, 8, fol[2]), (29, 8, fol[0]),
    ]
    # Keep 1px right margin at x=31 clean; tighten beak to x=28..30
    for bx_p, by_p, bc in beak_pixels:
        if bx_p <= 30:
            put(img, bx_p, by_p, bc)
    put(img, 30, 6, fol[0])

    # 4. Empty round concave hollow at the right tip (x=23..27, y=4..8)
    # Pithy pale rim around the empty round socket
    for hx in range(23, 28):
        put(img, hx, 3, fol[5])
    put(img, 22, 5, mid[6])
    put(img, 22, 6, mid[5])
    put(img, 22, 7, mid[5])

    # Inverse-lit concave bowl (top-left inner wall dark, bottom-right inner bowl lit)
    hollow_pixels = [
        # y=4 (top overhang shadow)
        (24, 4, fol[0]), (25, 4, fol[1]), (26, 4, fol[1]),
        # y=5
        (23, 5, fol[0]), (24, 5, fol[1]), (25, 5, fol[2]), (26, 5, grn[2]), (27, 5, mid[5]),
        # y=6
        (23, 6, fol[1]), (24, 6, fol[2]), (25, 6, grn[3]), (26, 6, grn[4]), (27, 6, grn[4]),
        # y=7
        (23, 7, fol[2]), (24, 7, grn[3]), (25, 7, grn[4]), (26, 7, grn[5]), (27, 7, mid[6]),
        # y=8 (tucked behind front pod rim)
        (24, 8, grn[4]), (25, 8, grn[5]), (26, 8, grn[4]),
    ]
    for hx, hy, hc in hollow_pixels:
        put(img, hx, hy, hc)

    # 5. Three glossy 6x6 bowling balls nestled in a row (y=2..7)
    # Ball 1: Glossy Ruby Red at x=4..9
    draw_bowling_ball(img, 4, 2, PAL["red"], [(3, 1), (4, 2), (3, 3)])
    # Ball 2: Glossy Cobalt Blue at x=10..15
    draw_bowling_ball(img, 10, 2, PAL["blue"], [(4, 1), (3, 2), (4, 3)])
    # Ball 3: Glossy Sunset Amber-Orange at x=16..21
    draw_bowling_ball(img, 16, 2, PAL["orange"], [(3, 1), (4, 2), (3, 3)])

    # 6. Front split pea-pod valve cradling the 3 balls & empty hollow (y=7..12)
    # Scalloped bright split lip rises to y=7 at chamber septums and dips to y=8 in front of each chamber
    septum_xs = {3, 4, 9, 10, 15, 16, 21, 22, 27, 28}
    for x in range(3, 29):
        lip_y = 7 if x in septum_xs else 8
        if x <= 16:
            lip_col = fol[6] if x not in (9, 15) else grn[5]
        else:
            lip_col = fol[5] if x not in (21, 27) else mid[6]
        put(img, x, lip_y, lip_col)

        # Fill plump 3D curved front belly below lip down to bottom pod contour
        if x in (3, 28):
            bot_y = 9
        elif x in (4, 27):
            bot_y = 10
        elif x in (5, 26):
            bot_y = 11
        else:
            bot_y = 12

        is_crease = x in (9, 10, 15, 16, 21, 22)
        for y in range(lip_y + 1, bot_y + 1):
            if y == bot_y:
                col = fol[0]
            elif y == lip_y + 1:
                if is_crease:
                    col = fol[3]
                else:
                    col = fol[5] if x < 18 else fol[4]
            elif y == lip_y + 2:
                if is_crease:
                    col = fol[2]
                else:
                    col = fol[4] if x < 17 else fol[3]
            elif y == lip_y + 3:
                col = fol[2] if (not is_crease and x < 16) else fol[1]
            else:
                col = fol[1]
            put(img, x, y, col)

    # Extra crisp specular pod highlights on the 4 front chamber bulges
    for gx in (6, 7, 12, 13, 18, 24):
        put(img, gx, 9, grn[4] if gx < 18 else fol[5])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walnut-mirror-stand", (32, 32), draw_walnut_mirror_stand()),
        ("fa-petal-pinwheel-quilt-rug", (32, 32), draw_petal_pinwheel_quilt_rug()),
        ("fa-peapod-bowling-rack", (32, 16), draw_peapod_bowling_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()