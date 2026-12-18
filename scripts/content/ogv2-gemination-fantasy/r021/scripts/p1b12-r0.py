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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hspan(img: Image.Image, x1: int, x2: int, y: int, color_hex: str) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def is_boundary_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_forked_lightning_stump() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PALETTE["cha"]
    wood = PALETTE["wood"]
    darkwood = PALETTE["darkwood"]
    cedar = PALETTE["cedar"]
    cream = PALETTE["cream"]
    kuro = PALETTE["kuro"]
    asphalt = PALETTE["asphalt"]
    soil = PALETTE["soil"]

    # 1. Soft opaque contact shadow under roots and cleft
    shadow_spans = [
        (26, 4, 27, soil[1]),
        (27, 2, 29, soil[1]),
        (27, 4, 27, soil[0]),
        (28, 2, 29, soil[0]),
        (28, 6, 25, darkwood[0]),
        (29, 4, 27, soil[0]),
        (29, 8, 23, darkwood[0]),
        (30, 7, 12, soil[0]),
        (30, 19, 24, soil[0]),
    ]
    for y, x1, x2, col in shadow_spans:
        hspan(img, x1, x2, y, col)

    # 2. Build stump mask: two jagged prongs above y=15, broad trunk + spreading roots below
    left_prong_rows = {
        2: [(7, 8)],
        3: [(6, 9)],
        4: [(5, 9), (11, 12)],
        5: [(4, 13)],
        6: [(4, 14)],
        7: [(4, 14)],
        8: [(4, 13)],
        9: [(4, 14)],
        10: [(4, 14)],
        11: [(5, 15)],
        12: [(5, 15)],
        13: [(5, 15)],
        14: [(6, 15)],
    }
    right_prong_rows = {
        3: [(23, 24)],
        4: [(22, 25)],
        5: [(19, 20), (21, 26)],
        6: [(18, 27)],
        7: [(17, 27)],
        8: [(18, 27)],
        9: [(17, 27)],
        10: [(17, 27)],
        11: [(17, 26)],
        12: [(16, 26)],
        13: [(16, 26)],
        14: [(16, 25)],
    }
    trunk_rows = {
        15: [(6, 25)],
        16: [(6, 25)],
        17: [(6, 25)],
        18: [(6, 25)],
        19: [(6, 25)],
        20: [(5, 26)],
        21: [(5, 26)],
        22: [(4, 27)],
        23: [(4, 27)],
        24: [(3, 28)],
        25: [(2, 29)],
        26: [(2, 14), (17, 29)],
        27: [(2, 5), (7, 14), (17, 24), (26, 29)],
        28: [(7, 13), (18, 24)],
        29: [(8, 11), (20, 23)],
    }

    stump_mask: set[tuple[int, int]] = set()
    for rows in (left_prong_rows, right_prong_rows, trunk_rows):
        for y, spans in rows.items():
            for x1, x2 in spans:
                for x in range(x1, x2 + 1):
                    stump_mask.add((x, y))

    # 3. Exposed 3/4 broken pale-wood top plane masks on both prongs
    pale_left: set[tuple[int, int]] = set()
    for (x, y) in stump_mask:
        if x <= 14 and 2 <= y <= 14:
            # Front bark rim curves from y=11 on far-left to y=14 near inner cleft
            front_rim = 10.8 + (x - 4) * 0.34
            # Keep 1px outer left bark wall below y=5
            left_bark = 4 if y <= 10 else 5
            if (y <= 4) or (x > left_bark and y < front_rim):
                pale_left.add((x, y))

    pale_right: set[tuple[int, int]] = set()
    for (x, y) in stump_mask:
        if x >= 17 and 3 <= y <= 14:
            # Front bark rim curves from y=14 near cleft up to y=11 on far-right
            front_rim = 14.3 - max(0, x - 18) * 0.36
            right_bark = 27 if y <= 10 else 26
            if (y <= 5 and x <= 25) or (x < right_bark and y < front_rim):
                pale_right.add((x, y))

    pale_mask = pale_left | pale_right

    # 4. Shade chestnut bark volume & root ridges first
    for (x, y) in stump_mask:
        if (x, y) in pale_mask:
            continue
        if is_boundary_4(stump_mask, x, y):
            px(img, x, y, cha[0] if x < 19 else wood[0])
            continue

        # Vertical/flaring root grain coordinate
        spread = 1.0 + max(0, y - 18) * 0.08
        rel_x = (x - 15.5) / spread
        ridge = math.sin(rel_x * 1.65 + (1.0 if y % 4 == 0 else 0.0))

        if x < 15:
            # Top-left lit chestnut bark
            base = 4 if x < 10 else 3
            if y < 18 and x < 11:
                base += 1
            if ridge > 0.45:
                shade = min(6, base + 1)
            elif ridge < -0.5:
                shade = max(1, base - 2)
            else:
                shade = base
            # Highlight tops of flaring left roots
            if y >= 22 and x <= 7 and (x + y) % 3 != 0:
                shade = min(6, shade + 1)
            px(img, x, y, cha[shade])
        else:
            # Shaded right chestnut bark
            base = 3 if x < 21 else (2 if x < 24 else 1)
            if ridge > 0.5 and x < 24:
                shade = min(4, base + 1)
            elif ridge < -0.45:
                shade = max(1, base - 1)
            else:
                shade = base
            if x >= 24 and shade == 1 and (x + y) % 2 == 0:
                px(img, x, y, wood[1])
            else:
                px(img, x, y, cha[shade])

    # Front bark lip highlight just below the broken top plane
    for x, y in [(6, 11), (7, 12), (8, 13), (9, 13), (10, 14), (19, 14), (20, 14), (21, 14)]:
        if (x, y) in stump_mask and (x, y) not in pale_mask:
            px(img, x, y, cha[5] if x < 15 else cha[3])

    # 5. Shade exposed pale wood across the 3/4 broken top planes
    for (x, y) in pale_mask:
        if is_boundary_4(stump_mask, x, y):
            # Material-specific dark outline on splintered pale-wood peaks
            px(img, x, y, cedar[0] if (x + y) % 2 == 0 else cream[0])
            continue

        # Concentric growth ring + radial splinter texture around trunk center (15.5, 9.5)
        dist = math.hypot((x - 15.5) * 0.85, (y - 9.5) * 1.35)
        ring = int(round(dist)) % 3

        if x < 15:
            # Left prong top plane receives direct top-left light
            if y <= 6 and x <= 10:
                col = cream[6] if ring != 1 else cream[4]
            elif ring == 0:
                col = cream[5]
            elif ring == 1:
                col = cedar[5] if y >= 10 else cream[3]
            else:
                col = cream[4]
        else:
            # Right prong top plane slightly dimmer & angled
            if y <= 6 and x <= 23:
                col = cream[5] if ring != 1 else cream[3]
            elif ring == 0:
                col = cream[4]
            elif ring == 1:
                col = cedar[4] if x >= 22 else cream[2]
            else:
                col = cream[3]
        px(img, x, y, col)

    # Crisp splinter highlights on broken peaks
    for x, y, col in [
        (7, 3, cream[6]), (8, 4, cream[6]), (11, 5, cream[5]), (6, 6, cream[6]),
        (23, 4, cream[5]), (20, 6, cream[5]), (22, 6, cream[5]),
    ]:
        px(img, x, y, col)

    # 6. Charcoal lightning cleft splitting the inner prongs & running down front to roots
    # Charred inner walls of upper split (y=6..14)
    for y in range(6, 15):
        # Left prong inner split edge
        lx_candidates = [x for x in range(10, 16) if (x, y) in stump_mask]
        if lx_candidates:
            lx = max(lx_candidates)
            px(img, lx, y, kuro[0])
            if (lx - 1, y) in stump_mask:
                px(img, lx - 1, y, kuro[1] if y >= 9 else darkwood[2])
            if y >= 10 and (lx - 2, y) in pale_mask:
                px(img, lx - 2, y, cedar[2])

        # Right prong inner split edge (catches slight top-left ash highlight)
        rx_candidates = [x for x in range(16, 22) if (x, y) in stump_mask]
        if rx_candidates:
            rx = min(rx_candidates)
            px(img, rx, y, kuro[0] if y >= 12 else kuro[1])
            if (rx + 1, y) in stump_mask:
                px(img, rx + 1, y, kuro[2] if y % 2 == 0 else asphalt[2])
            if (rx + 2, y) in pale_mask:
                px(img, rx + 2, y, cream[2] if y < 10 else cedar[3])

    # Jagged charcoal cleft running down the front face from saddle (y=13) to roots (y=28)
    cleft_path = {
        13: (15, 16),
        14: (14, 16),
        15: (14, 17),
        16: (15, 17),
        17: (15, 16),
        18: (14, 16),
        19: (14, 15),
        20: (14, 16),
        21: (15, 16),
        22: (15, 17),
        23: (15, 16),
        24: (14, 16),
        25: (14, 16),
        26: (14, 17),
        27: (14, 17),
        28: (14, 17),
    }
    for y, (cx1, cx2) in cleft_path.items():
        # Scorched bark/wood transition flanking the charcoal cleft
        if (cx1 - 1, y) in stump_mask:
            px(img, cx1 - 1, y, kuro[1] if y < 20 else darkwood[1])
        if (cx1 - 2, y) in stump_mask and y % 2 == 1:
            px(img, cx1 - 2, y, wood[1])

        # Deep charcoal fissure core
        for cx in range(cx1, cx2 + 1):
            if cx == cx2 and cx2 > cx1 and 15 <= y <= 25:
                # Right wall of cleft catches faint ashy top-left light
                px(img, cx, y, kuro[2] if y % 3 != 0 else asphalt[1])
            else:
                px(img, cx, y, kuro[0] if (cx + y) % 4 != 0 else asphalt[0])

        if (cx2 + 1, y) in stump_mask:
            px(img, cx2 + 1, y, kuro[2] if y < 19 else darkwood[1])
        if (cx2 + 2, y) in stump_mask and y % 2 == 0:
            px(img, cx2 + 2, y, wood[2])

    return img


def sample_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 80,
) -> list[tuple[float, float, float]]:
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y, t))
    return pts


def draw_leaf_blade(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    ramp: list[str],
    max_thickness: float = 2.2,
    bright_bias: int = 0,
) -> None:
    w, h = img.size
    samples = sample_quad_bezier(p0, p1, p2, steps=96)
    core_info: dict[tuple[int, int], tuple[float, float]] = {}

    for x, y, t in samples:
        # Taper smoothly toward tip (t -> 1)
        radius = max_thickness * (1.0 - 0.72 * (t ** 1.35))
        r_int = int(math.ceil(radius))
        ix_c, iy_c = int(round(x)), int(round(y))
        for dy in range(-r_int, r_int + 1):
            for dx in range(-r_int, r_int + 1):
                px_x, px_y = ix_c + dx, iy_c + dy
                if 0 <= px_x < w and 0 <= px_y < h:
                    dist = math.hypot(px_x - x, px_y - y)
                    if dist <= radius * 0.58:
                        # Cross-axis light metric: negative = top-left lit edge
                        light_offset = (px_x - x) * 0.45 + (px_y - y) * 0.75
                        prev = core_info.get((px_x, px_y))
                        if prev is None or light_offset < prev[0]:
                            core_info[(px_x, px_y)] = (light_offset, t)

    core = set(core_info.keys())
    outline: set[tuple[int, int]] = set()
    for cx, cy in core:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core:
                outline.add((nx, ny))

    for ox, oy in outline:
        px(img, ox, oy, ramp[0])

    max_idx = len(ramp) - 1
    for (cx, cy), (light_offset, t) in core_info.items():
        # Arch crest (t around 0.45..0.75) catches strong 3/4 top light
        arch_lift = 1 if 0.32 <= t <= 0.82 else 0
        base_darken = -1 if t < 0.16 else 0
        if light_offset < -0.22:
            idx = 4 + arch_lift + bright_bias + base_darken
        elif light_offset < 0.25:
            idx = 3 + arch_lift + bright_bias + base_darken
        else:
            idx = 2 + bright_bias + base_darken
        idx = max(1, min(max_idx, idx))
        px(img, cx, cy, ramp[idx])


def draw_cattail_head(
    img: Image.Image,
    cx: int,
    y_top: int,
    height: int,
    stalk_y_end: int,
) -> None:
    wood = PALETTE["wood"]
    darkwood = PALETTE["darkwood"]
    cha = PALETTE["cha"]
    straw = PALETTE["straw"]
    foliage = PALETTE["foliage"]

    # Stalk rising from clump base into club bottom
    for y in range(y_top + height, stalk_y_end + 1):
        px(img, cx - 1, y, foliage[0])
        px(img, cx, y, foliage[4] if y < y_top + height + 6 else foliage[3])
        px(img, cx + 1, y, foliage[0])

    # Thin spike tip above chocolate club head
    px(img, cx, y_top - 3, straw[0])
    px(img, cx, y_top - 2, straw[3])
    px(img, cx - 1, y_top - 1, straw[0])
    px(img, cx, y_top - 1, straw[4])
    px(img, cx + 1, y_top - 1, wood[0])

    # Rounded 3/4 top cap of club head (clearly visible top plane around spike base)
    px(img, cx - 1, y_top, wood[0])
    px(img, cx, y_top, straw[2])
    px(img, cx + 1, y_top, darkwood[0])

    # Upper 3/4 top plane rows (dy = 1, 2)
    for dy in (1, 2):
        y = y_top + dy
        px(img, cx - 2, y, wood[0])
        px(img, cx - 1, y, cha[5])
        px(img, cx, y, wood[5] if dy == 1 else wood[4])
        px(img, cx + 1, y, wood[4] if dy == 1 else wood[3])
        px(img, cx + 2, y, darkwood[0])

    # Velvety chocolate cylindrical body
    for dy in range(3, height - 1):
        y = y_top + dy
        px(img, cx - 2, y, wood[0])
        # Left lit highlight with subtle velvet stipple
        px(img, cx - 1, y, cha[5] if dy <= 4 else (wood[5] if dy % 3 == 0 else wood[4]))
        # Center midtone
        px(img, cx, y, wood[3] if (dy % 2 == 0) else (wood[4] if dy < 6 else darkwood[4]))
        # Right shaded face
        px(img, cx + 1, y, wood[2] if dy < 5 else darkwood[2])
        px(img, cx + 2, y, darkwood[0])

    # Rounded lower cylinder edge & bottom outline cap
    y_pen = y_top + height - 1
    px(img, cx - 2, y_pen, wood[0])
    px(img, cx - 1, y_pen, wood[3])
    px(img, cx, y_pen, darkwood[3])
    px(img, cx + 1, y_pen, darkwood[1])
    px(img, cx + 2, y_pen, darkwood[0])

    y_bot = y_top + height
    px(img, cx - 1, y_bot, wood[0])
    px(img, cx, y_bot, darkwood[1])
    px(img, cx + 1, y_bot, darkwood[0])


def draw_cattail_clump() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    soil = PALETTE["soil"]
    darkwood = PALETTE["darkwood"]
    foliage = PALETTE["foliage"]
    midori = PALETTE["midori"]
    yellow = PALETTE["yellow"]

    # 1. Muddy 3/4 elliptical mound & contact shadow at the bottom (y=37..46)
    for y in range(37, 47):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.5
            ny = (y - 41.8) / 4.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.80 or y >= 45:
                    col = darkwood[0] if y >= 45 else soil[0]
                elif x < 14 and y <= 41 and d < 0.52:
                    col = soil[3] if (x + y) % 3 != 0 else soil[4]
                elif x < 18 and y <= 43:
                    col = soil[2] if (x * 3 + y) % 4 != 0 else soil[3]
                else:
                    col = soil[1] if (x + y) % 2 == 0 else soil[0]
                px(img, x, y, col)

    # 2. Back-row fan of deeper blue-green blades
    back_blades = [
        ((11, 39), (5, 25), (2, 19), 1.9, -1),
        ((13, 39), (9, 21), (8, 12), 2.0, 0),
        ((15, 38), (16, 20), (18, 9), 2.0, 0),
        ((18, 39), (22, 22), (26, 13), 2.0, -1),
        ((20, 39), (26, 27), (30, 20), 1.9, -1),
    ]
    for p0, p1, p2, th, bias in back_blades:
        draw_leaf_blade(img, p0, p1, p2, midori, max_thickness=th, bright_bias=bias)

    # 3. Dense mid-layer green fan filling the clump crown
    mid_blades = [
        ((10, 40), (4, 30), (1, 27), 2.2, 0),
        ((12, 39), (10, 27), (9, 20), 2.3, 0),
        ((15, 39), (15, 27), (16, 18), 2.4, 0),
        ((18, 39), (20, 27), (20, 19), 2.3, 0),
        ((21, 40), (27, 30), (30, 26), 2.2, -1),
        ((14, 40), (11, 32), (7, 29), 2.3, 1),
        ((17, 40), (20, 32), (25, 29), 2.3, 0),
    ]
    for p0, p1, p2, th, bias in mid_blades:
        draw_leaf_blade(img, p0, p1, p2, foliage, max_thickness=th, bright_bias=bias)

    # 4. Three chocolate-brown club heads rising to three distinct heights
    # Tallest (center): y=4..15 | Medium (right): y=10..20 | Lowest (left): y=16..25
    draw_cattail_head(img, cx=14, y_top=4, height=11, stalk_y_end=38)
    draw_cattail_head(img, cx=23, y_top=10, height=10, stalk_y_end=38)
    draw_cattail_head(img, cx=6, y_top=16, height=9, stalk_y_end=38)

    # 5. Front 3/4 overlapping green blades fanning outward & curving forward over lower stems
    front_blades = [
        ((9, 40), (4, 33), (1, 35), 2.2, 1),
        ((12, 41), (9, 31), (5, 33), 2.3, 1),
        ((15, 41), (14, 29), (12, 33), 2.4, 1),
        ((17, 41), (18, 29), (20, 34), 2.3, 1),
        ((20, 41), (24, 32), (28, 35), 2.2, 0),
        ((22, 40), (27, 34), (30, 37), 2.0, 0),
    ]
    for p0, p1, p2, th, bias in front_blades:
        draw_leaf_blade(img, p0, p1, p2, foliage, max_thickness=th, bright_bias=bias)

    # 6. Folded yellow blade crossing the muddy front edge
    # Build two connected ribbon segments meeting at a crisp 3/4 fold vertex (13, 34)
    seg_rise = sample_quad_bezier((6.0, 40.0), (9.5, 36.0), (13.0, 34.0), steps=48)
    seg_fold = sample_quad_bezier((13.0, 34.0), (20.0, 37.5), (27.0, 43.0), steps=64)

    yellow_core: dict[tuple[int, int], tuple[float, float, int]] = {}
    for seg_id, samples in ((0, seg_rise), (1, seg_fold)):
        for x, y, t in samples:
            if seg_id == 0:
                rad = 1.3 + 0.5 * t
            else:
                rad = 1.9 * (1.0 - 0.58 * (t ** 1.4))
            ix_c, iy_c = int(round(x)), int(round(y))
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    px_x, px_y = ix_c + dx, iy_c + dy
                    if 0 <= px_x < 32 and 0 <= px_y < 48:
                        if math.hypot(px_x - x, px_y - y) <= rad * 0.62:
                            off = (px_y - y) * 0.8 + (px_x - x) * 0.3
                            prev = yellow_core.get((px_x, px_y))
                            if prev is None or seg_id > prev[2] or off < prev[0]:
                                yellow_core[(px_x, px_y)] = (off, t, seg_id)

    y_core_set = set(yellow_core.keys())
    y_outline: set[tuple[int, int]] = set()
    for cx, cy in y_core_set:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < 32 and 0 <= ny < 48 and (nx, ny) not in y_core_set:
                y_outline.add((nx, ny))

    # Contact shadow cast by the folded yellow blade onto the muddy front edge
    for ox, oy in y_outline:
        if oy + 1 < 47 and oy >= 37 and img.getpixel((ox, oy + 1))[3] == 255:
            px(img, ox, oy + 1, darkwood[0] if oy >= 43 else soil[0])

    for ox, oy in y_outline:
        px(img, ox, oy, yellow[0])

    for (cx, cy), (off, t, seg_id) in yellow_core.items():
        # Crease vertex around (12..15, 34..36) gleams brightest
        if 12 <= cx <= 15 and 33 <= cy <= 36:
            shade = 5
        elif seg_id == 0:
            shade = 3 if t > 0.45 else 2
            if off > 0.3:
                shade = max(1, shade - 1)
        else:
            if t < 0.35:
                shade = 5 if off < 0.0 else 4
            elif t < 0.72:
                shade = 4 if off < 0.05 else 3
            else:
                shade = 3 if off < 0.0 else 2
        px(img, cx, cy, yellow[shade])

    # Small mud/grass anchor overlap at left base of yellow blade
    px(img, 5, 41, soil[2])
    px(img, 6, 42, soil[1])

    return img


def draw_glacial_erratic() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tile = PALETTE["tile"]
    kawara = PALETTE["kawara"]
    coolwhite = PALETTE["coolwhite"]
    white = PALETTE["white"]

    # 1. Soft grounded contact shadow emphasizing narrow flattened base & left overhang
    shadow_rows = [
        (27, 7, 23, kawara[1]),
        (28, 5, 24, kawara[1]),
        (28, 8, 22, kawara[0]),
        (29, 6, 24, kawara[1]),
        (29, 8, 22, kawara[0]),
        (30, 10, 21, kawara[0]),
    ]
    for y, x1, x2, col in shadow_rows:
        hspan(img, x1, x2, y, col)

    # 2. Leaning boulder silhouette tapering sharply to a narrow flattened base (x=10..21 at y=27..28)
    boulder_spans = {
        3: (9, 16),
        4: (7, 19),
        5: (5, 21),
        6: (4, 23),
        7: (3, 24),
        8: (3, 25),
        9: (2, 26),
        10: (2, 27),
        11: (2, 28),
        12: (2, 28),
        13: (2, 28),
        14: (2, 28),
        15: (3, 28),
        16: (3, 28),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (7, 25),
        23: (7, 24),
        24: (8, 23),
        25: (9, 23),
        26: (9, 22),
        27: (10, 21),
        28: (10, 21),
    }

    boulder_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in boulder_spans.items():
        for x in range(x1, x2 + 1):
            boulder_mask.add((x, y))

    def brow_y(x: int) -> int:
        # Chiseled front rim separating sloped 3/4 crown (~40% height) from broad front face
        if x <= 5:
            return 11
        if x <= 8:
            return 12
        if x <= 11:
            return 13
        if x <= 16:
            return 14
        if x <= 21:
            return 13
        if x <= 25:
            return 12
        return 11

    def quartz_bounds(y: int, brow_at_vein: int = 13) -> tuple[int, int]:
        # Crosses sloped crown diagonally down-right (y=3..13), then bends sharply down front face (y=14..28)
        if y <= brow_at_vein:
            center = 12.2 + (y - 3) * 0.56
            x1 = int(round(center - 1.5))
            x2 = x1 + 3
            return (x1, x2)
        else:
            jog = -0.4 if 19 <= y <= 22 else 0.0
            center = 17.8 - (y - 13) * 0.24 + jog
            x1 = int(round(center - 1.5))
            x2 = x1 + 3
            return (x1, x2)

    # 3. Shade slate-blue boulder planes & angular facets
    for (x, y) in boulder_mask:
        by = brow_y(x)
        qx1, qx2 = quartz_bounds(y)
        in_quartz = qx1 <= x <= qx2

        if is_boundary_4(boulder_mask, x, y):
            if in_quartz:
                px(img, x, y, coolwhite[0])
            else:
                px(img, x, y, tile[0] if (x < 21 and y < 26) else kawara[0])
            continue

        if y < by:
            # Sloped 3/4 crown (top plane) - brightly lit from top-left
            slope_val = (x - 8) * 0.16 + (y - 5) * 0.22
            if slope_val < 1.1:
                col = tile[6] if (y <= 6 or x <= 8) else tile[5]
            elif slope_val < 2.3:
                col = tile[5]
            elif slope_val < 3.4:
                col = tile[4]
            else:
                col = tile[3]
            # Subtle glacial striation step on crown
            if y - (x // 4) == 6 and 6 <= x <= 22 and not in_quartz:
                col = tile[6] if x < 14 else tile[4]
            px(img, x, y, col)

        elif y == by:
            # Crisp chiseled brow ridge separating crown and front face
            if x <= 16:
                col = tile[6] if x <= 10 else tile[5]
            elif x <= 22:
                col = tile[4]
            else:
                col = tile[3]
            px(img, x, y, col)

        else:
            # Lower faces: leaning left overhang, broad front face, shaded right facet
            left_facet_edge = 7.2 + (y - 13) * 0.28
            right_facet_edge = 22.8 - max(0, y - 15) * 0.22

            if x < left_facet_edge:
                # Overhanging left facet: upper catches glancing light, lower turns into undercut shadow
                if y <= 16:
                    col = tile[4]
                elif y <= 20:
                    col = tile[3]
                else:
                    col = kawara[3] if y <= 23 else kawara[2]
            elif x > right_facet_edge:
                # Shaded right side facet
                if y <= 16 and x <= 25:
                    col = tile[2]
                elif x >= 26 or y >= 22:
                    col = kawara[1]
                else:
                    col = tile[1] if (x + y) % 2 == 0 else kawara[2]
            else:
                # Broad front face
                depth = (y - by) + (x - 10) * 0.25
                if depth < 4.2:
                    col = tile[3]
                elif depth < 8.8:
                    col = tile[2] if (x + y) % 5 != 0 else kawara[4]
                elif depth < 12.2:
                    col = kawara[3]
                else:
                    col = tile[1]
            px(img, x, y, col)

    # Add crisp angular rock fracture details on the broad front face (outside quartz band)
    fracture_pixels = [
        (7, 15, tile[5]), (8, 16, tile[4]), (9, 16, tile[4]),
        (9, 19, tile[1]), (10, 19, tile[1]), (11, 20, tile[1]),
        (9, 20, tile[3]), (10, 20, tile[3]), (11, 21, tile[3]),
        (19, 18, kawara[2]), (20, 18, kawara[2]), (21, 19, kawara[1]),
        (19, 19, tile[3]), (20, 19, tile[2]),
        (11, 25, kawara[2]), (12, 25, kawara[2]), (18, 25, kawara[1]), (19, 25, kawara[1]),
    ]
    for fx, fy, fcol in fracture_pixels:
        qx1, qx2 = quartz_bounds(fy)
        if (fx, fy) in boulder_mask and not (qx1 <= fx <= qx2):
            px(img, fx, fy, fcol)

    # 4. Render the pale quartz band crossing the sloped crown & bending down the broad front face
    for y in range(3, 29):
        qx1, qx2 = quartz_bounds(y)
        for x in range(qx1, qx2 + 1):
            if (x, y) not in boulder_mask:
                continue
            if is_boundary_4(boulder_mask, x, y):
                px(img, x, y, coolwhite[0])
                continue

            offset = x - qx1  # 0..3 across the 4px vein width
            if y < 13:
                # Top-plane sloped crown segment: gleaming pale quartz
                if offset == 0:
                    col = white[6] if y <= 10 else coolwhite[5]
                elif offset == 1:
                    col = white[6] if (x + y) % 2 == 0 else coolwhite[5]
                elif offset == 2:
                    col = coolwhite[4]
                else:
                    col = coolwhite[2]
            elif y == 13:
                # Sharp 3D bend across the front brow ridge: brightest crystalline specular edge
                col = white[6] if offset <= 2 else coolwhite[4]
            else:
                # Front-face vertical bent segment: stepped down in value to show steep plane change
                if y <= 19:
                    if offset == 0:
                        col = coolwhite[4]
                    elif offset in (1, 2):
                        col = coolwhite[3]
                    else:
                        col = coolwhite[2]
                elif y <= 24:
                    if offset == 0:
                        col = coolwhite[3]
                    elif offset in (1, 2):
                        col = coolwhite[2]
                    else:
                        col = coolwhite[1]
                else:
                    # Near narrow flattened base
                    col = coolwhite[2] if offset <= 1 else coolwhite[1]
            px(img, x, y, col)

        # Subtle slate-quartz seam shadow on the right edge of the vein
        seam_x = qx2 + 1
        if (seam_x, y) in boulder_mask and not is_boundary_4(boulder_mask, seam_x, y):
            px(img, seam_x, y, tile[3] if y <= 12 else kawara[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to satisfy PIL shape availability if needed
    _ = ImageDraw

    sprites = [
        ("fa-forked-lightning-stump", (32, 32), draw_forked_lightning_stump()),
        ("fa-cattail-clump", (32, 48), draw_cattail_clump()),
        ("fa-glacial-erratic", (32, 32), draw_glacial_erratic()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()