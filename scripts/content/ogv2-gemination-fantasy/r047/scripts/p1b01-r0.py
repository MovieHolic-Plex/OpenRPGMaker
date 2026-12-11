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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMP.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def draw_bilberry_sack() -> Image.Image:
    """32x16: Squat tan sack on its side, wide forward mouth, dusty blue berries spilling over lip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMP["ink"]
    ced = RAMP["cedar"]
    straw = RAMP["straw"]
    tile = RAMP["tile"]

    # Soft opaque contact shadow under sack body and forward berry spill
    hline(img, 3, 28, 13, ink[1])
    hline(img, 5, 26, 13, ink[0])
    hline(img, 5, 26, 14, ink[1])
    hline(img, 7, 24, 14, ink[0])
    hline(img, 10, 21, 15, ink[1])
    hline(img, 12, 19, 15, ink[0])

    # Build squat lying sack silhouette with sewn back-corner ears
    sack_mask: set[tuple[int, int]] = set()
    row_spans = {
        1: [(5, 7), (9, 22), (24, 26)],
        2: [(4, 27)],
        3: [(3, 28)],
        4: [(3, 28)],
        5: [(2, 29)],
        6: [(2, 29)],
        7: [(2, 29)],
        8: [(2, 29)],
        9: [(2, 29)],
        10: [(2, 29)],
        11: [(3, 28)],
        12: [(4, 27)],
        13: [(5, 26)],
    }
    for y, spans in row_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                sack_mask.add((x, y))

    # Shade sack body (top plane y=2..4, rolled wide front cuff y=5..12)
    for x, y in sack_mask:
        is_border = any(
            (x + dx, y + dy) not in sack_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, ced[0])
            continue

        # Top plane of lying sack (25-40% height, lit from top-left)
        if y <= 4:
            if x <= 15:
                col = ced[6] if (6 <= x <= 14 and y <= 3) else ced[5]
            elif x <= 22:
                col = ced[5] if y <= 3 else ced[4]
            else:
                col = ced[4] if y <= 3 else ced[2]
            px(img, x, y, col)
        else:
            # Side walls & lower burlap lip
            if x <= 6:
                if x in (4, 5) and 6 <= y <= 9:
                    col = ced[6] if y <= 7 else ced[5]
                elif x == 3:
                    col = ced[4] if y <= 8 else ced[2]
                else:
                    col = ced[4] if y <= 10 else ced[2]
            elif x >= 25:
                if x in (26, 27) and 6 <= y <= 8:
                    col = ced[4]
                else:
                    col = ced[2]
            else:
                # Center zone (cuff & lower lip)
                if y == 11:
                    col = ced[5] if x <= 14 else ced[4]
                elif y == 12:
                    col = ced[4] if x <= 14 else ced[2]
                else:
                    col = ced[0]
            px(img, x, y, col)

    # Burlap tension creases on top plane pulling toward the gathered open mouth
    for fx, fy, fc in [
        (8, 2, ced[4]), (9, 3, ced[4]), (10, 4, ced[2]),
        (15, 3, ced[4]), (15, 4, ced[2]),
        (23, 2, ced[2]), (22, 3, ced[2]), (21, 4, ced[2]),
        (8, 4, ced[2]), (9, 4, ced[2]), (22, 4, ced[2]), (23, 4, ced[2]),
    ]:
        px(img, fx, fy, fc)

    # Thick rolled upper mouth cuff facing forward (y=5..6)
    for x in range(6, 26):
        if x <= 16:
            px(img, x, 5, ced[6])
            px(img, x, 6, ced[4])
        elif x <= 22:
            px(img, x, 5, ced[5])
            px(img, x, 6, ced[2])
        else:
            px(img, x, 5, ced[4])
            px(img, x, 6, ced[2])

    # Dark interior cavity shadow inside the wide sack mouth before placing berries
    draw.rectangle([7, 7, 24, 10], fill=ced[0])

    # Loosened twine tie cord on left side of sack cuff
    px(img, 2, 8, straw[0])
    px(img, 3, 8, straw[4])
    px(img, 4, 8, straw[2])
    px(img, 1, 9, straw[0])
    px(img, 2, 9, straw[2])
    px(img, 3, 9, straw[0])
    px(img, 2, 10, straw[0])

    # Helper for crisp 4x4 octagonal dusty blue bilberry (2x2 shaded core + tile[0] outline)
    def stamp_berry(bx: int, by: int, shade_mode: str = "lit", calyx: bool = False) -> None:
        for ox in (bx + 1, bx + 2):
            px(img, ox, by, tile[0])
            px(img, ox, by + 3, tile[0])
        for oy in (by + 1, by + 2):
            px(img, bx, oy, tile[0])
            px(img, bx + 3, oy, tile[0])

        if shade_mode == "back":
            tl, tr, bl, br = tile[4], tile[3], tile[2], tile[2]
        elif shade_mode == "peak":
            tl, tr, bl, br = tile[5], tile[4], tile[4], tile[2]
        elif shade_mode == "right":
            tl, tr, bl, br = tile[4], tile[3], tile[3], tile[2]
        else:
            tl, tr, bl, br = tile[5], tile[4], tile[3], tile[2]

        px(img, bx + 1, by + 1, tl)
        px(img, bx + 2, by + 1, tr)
        px(img, bx + 1, by + 2, bl)
        px(img, bx + 2, by + 2, tile[0] if calyx else br)

    # Mound base fill inside mouth & spilling over front lip
    for y, x0, x1 in [(7, 7, 24), (8, 7, 24), (9, 7, 24), (10, 7, 24), (11, 8, 23), (12, 9, 22), (13, 10, 21)]:
        hline(img, x0, x1, y, tile[0])

    # Back layer of berries tucked inside upper mouth shadow
    for bx, by, mode in [
        (6, 6, "back"), (9, 6, "back"), (12, 6, "back"),
        (15, 6, "back"), (18, 6, "back"), (21, 6, "back"),
    ]:
        stamp_berry(bx, by, mode)

    # Re-reinforce upper burlap lip edge slightly overlapping back berry tops
    hline(img, 7, 15, 6, ced[4])
    hline(img, 16, 24, 6, ced[2])

    # Mid dome of dusty blue bilberries bulging out of wide mouth
    for bx, by, mode, cal in [
        (7, 8, "lit", False), (10, 7, "peak", True), (13, 7, "peak", False),
        (16, 7, "lit", True), (19, 8, "right", False), (21, 8, "right", False),
        (8, 9, "lit", True), (11, 9, "peak", False), (14, 9, "peak", True),
        (17, 9, "lit", False), (20, 9, "right", True),
    ]:
        stamp_berry(bx, by, mode, cal)

    # Front cascade spilling generously over the lower burlap lip onto ground
    for bx, by, mode, cal in [
        (8, 11, "lit", False), (11, 11, "peak", True), (14, 11, "peak", False),
        (17, 11, "lit", True), (19, 11, "right", False),
        (10, 12, "peak", False), (13, 12, "peak", True), (16, 12, "lit", False),
    ]:
        stamp_berry(bx, by, mode, cal)

    # Two loose bilberries rolled to the left & right front corners of the spill
    stamp_berry(5, 11, "lit", False)
    stamp_berry(22, 11, "right", False)

    return img


def draw_split_log_plate_bench() -> Image.Image:
    """48x32: Thick pine slab with two round eating hollows in pale top, deep bark notch between short front legs."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(2026)

    ink = RAMP["ink"]
    cream = RAMP["cream"]
    wood = RAMP["wood"]

    # Ground contact shadows strictly beneath the two short front legs (leaving center notch open)
    hline(img, 5, 17, 27, ink[0])
    hline(img, 6, 16, 28, ink[1])
    hline(img, 8, 15, 28, ink[0])

    hline(img, 30, 42, 27, ink[0])
    hline(img, 31, 41, 28, ink[1])
    hline(img, 32, 39, 28, ink[0])

    # 1. Pale split-pine top plane (y=3..12 -> ~42% of bench height)
    top_spans = {
        3: (5, 42),
        4: (3, 44),
        5: (2, 45),
        6: (2, 45),
        7: (2, 45),
        8: (2, 45),
        9: (2, 45),
        10: (2, 45),
        11: (3, 44),
        12: (4, 43),
    }
    top_mask: set[tuple[int, int]] = set()
    y_front_top: dict[int, int] = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            top_mask.add((x, y))
            y_front_top[x] = max(y_front_top.get(x, 0), y)

    # Fill pale pine top surface with subtle wood grain and top-left lighting
    for x, y in top_mask:
        if (x, y - 1) not in top_mask or ((x - 1, y) not in top_mask and y <= 10) or (
            (x + 1, y) not in top_mask and y <= 10
        ):
            px(img, x, y, cream[0])
            continue

        # Base blond pine gradient from top-left (cream[5]) to right (cream[4]/cream[3])
        if x <= 26:
            base = cream[5] if (y + (x // 7)) % 3 != 0 else cream[4]
        elif x <= 38:
            base = cream[4] if (y + (x // 6)) % 3 != 0 else cream[5]
        else:
            base = cream[3] if x >= 42 else cream[4]

        # Subtle longitudinal pine grain lines
        if y in (5, 8, 10) and (x + y * 3) % 8 in (0, 1, 2) and 5 <= x <= 41:
            base = cream[4] if x <= 28 else cream[3]

        px(img, x, y, base)

    # Crisp front planar lip highlight along the bottom of the horizontal top plane
    for x, yf in y_front_top.items():
        if 4 <= x <= 43:
            px(img, x, yf, cream[5] if x <= 31 else cream[4])

    # 2. Two round eating hollows carved into the pale pine top
    # Concave lighting: top-left inner wall shadowed, bottom-right inner slope brightly lit
    for cx, cy in ((14.5, 7.6), (32.5, 7.6)):
        rx, ry = 6.2, 3.2
        for y in range(4, 12):
            for x in range(6, 42):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.06:
                    light_dot = nx * 0.62 + ny * 0.78
                    if d2 >= 0.76:
                        # Carved rim bevel
                        if light_dot < -0.15:
                            col = cream[1]
                        elif light_dot < 0.25:
                            col = cream[2]
                        else:
                            col = cream[5]
                    else:
                        # Smooth concave carved wooden bowl interior
                        if light_dot < -0.32:
                            col = cream[1]
                        elif light_dot < 0.05:
                            col = cream[2]
                        elif light_dot < 0.36:
                            col = cream[4]
                        else:
                            col = cream[5]
                        # Faint wood grain following bowl contour
                        if y == 8 and -0.25 <= light_dot <= 0.30 and x % 4 == 0:
                            col = cream[2]
                    px(img, x, y, col)
                elif d2 <= 1.28 and (nx + ny) > 0.35 and y < 12:
                    # Outer bottom-right rim catchlight
                    px(img, x, y, cream[5])

    # 3. Pale split-wood chamfer edge (1-2 px) transitioning into rugged dark pine bark
    y_bark_top: dict[int, int] = {}
    for x in range(2, 46):
        yf = y_front_top[x]
        chamfer_h = 1 if (x in (2, 45) or x % 5 == 0) else 2
        for dy in range(1, chamfer_h + 1):
            yy = yf + dy
            if x in (2, 45):
                px(img, x, yy, cream[0])
            elif x <= 18:
                px(img, x, yy, cream[4] if dy == 1 else cream[2])
            elif x <= 34:
                px(img, x, yy, cream[2])
            else:
                px(img, x, yy, cream[1])
        y_bark_top[x] = yf + chamfer_h + 1

    # 4. Thick bark-clad front belly, short stout front legs, and deep central bark notch
    def bark_bottom_y(x: int) -> int:
        if x in (2, 45):
            return 16
        if x in (3, 44):
            return 18
        if x in (4, 43):
            return 20
        if x in (5, 42):
            return 25
        # Short stout front legs: left (6..16), right (31..41)
        if 6 <= x <= 15 or 32 <= x <= 41:
            return 26
        if x in (16, 31):
            return 25
        # Deep bark notch carved upward between the short front legs (x=17..30)
        notch_profile = {
            17: 23,
            18: 21,
            19: 20,
            20: 19,
            21: 18,
            22: 17,
            23: 17,
            24: 17,
            25: 17,
            26: 18,
            27: 19,
            28: 20,
            29: 21,
            30: 23,
        }
        return notch_profile[x]

    bark_mask: set[tuple[int, int]] = set()
    for x in range(2, 46):
        yt = y_bark_top[x]
        yb = bark_bottom_y(x)
        for y in range(yt, yb + 1):
            bark_mask.add((x, y))

    for x, y in bark_mask:
        yt = y_bark_top[x]
        yb = bark_bottom_y(x)
        # Exterior outline bordering transparent pixels uses wood[0]
        touches_empty = any(
            (x + dx, y + dy) not in bark_mask and (x + dx, y + dy) not in top_mask and (y + dy > y_front_top.get(x + dx, 99) + 2 or x + dx < 2 or x + dx > 45)
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if y == yb or x in (2, 45) or touches_empty:
            px(img, x, y, wood[0])
            continue

        # Jagged upper bark seam meeting pale wood chamfer
        if y == yt:
            px(img, x, y, wood[0] if x % 2 == 0 else wood[1])
            continue

        # Craggy layered pine bark plates with directional lighting
        fissure = ((x + (y // 2)) % 4 == 0) or (y % 3 == 0 and (x % 3 == 1))
        if 17 <= x <= 23 and y >= yb - 3:
            # Left overhang of deep bark notch (turned away from top-left light)
            col = wood[1] if fissure else wood[2]
        elif 24 <= x <= 30 and y >= yb - 4:
            # Right slope of deep bark notch (catching top-left light on thick bark scales)
            col = wood[2] if fissure else (wood[4] if y <= yb - 2 else wood[3])
        elif x <= 16:
            # Left short leg & left log belly (well-lit bark scales on left, darker near notch)
            if fissure:
                col = wood[1]
            elif x <= 11:
                col = wood[4] if (y + rng.randint(0, 1)) % 2 == 0 else wood[3]
            else:
                col = wood[3] if y <= 20 else wood[2]
        elif x >= 31:
            # Right short leg & right log belly (shaded right side)
            if fissure:
                col = wood[1]
            elif x <= 36:
                col = wood[3] if y <= 21 else wood[2]
            else:
                col = wood[2] if x <= 41 else wood[1]
        else:
            # Upper central bark bridge above notch apex
            col = wood[1] if fissure else wood[2]

        px(img, x, y, col)

    # Reinforce craggy vertical bark crevices on legs and notch arch for high 1x readability
    for fx, fy0, fy1 in [
        (8, 17, 25), (12, 16, 25), (15, 18, 24),
        (20, 16, 18), (23, 15, 16), (27, 16, 18),
        (34, 17, 25), (38, 16, 25), (41, 17, 24),
    ]:
        for fy in range(fy0, fy1 + 1):
            if (fx, fy) in bark_mask and fy < bark_bottom_y(fx):
                px(img, fx, fy, wood[0] if fy % 2 == 0 else wood[1])

    return img


def draw_bread_coil_sticks() -> Image.Image:
    """32x32: Two thick spirals of golden bread around sticks on forked wooden feet, blunt ends facing viewer."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMP["ink"]
    wood = RAMP["wood"]
    ced = RAMP["cedar"]
    org = RAMP["orange"]

    # Ground contact shadows under back feet, suspended coils, and front forked wooden feet
    for cx in (8, 23):
        hline(img, cx - 4, cx + 4, 8, ink[1])
        hline(img, cx - 5, cx + 5, 28, ink[0])
        hline(img, cx - 5, cx + 5, 29, ink[1])
        hline(img, cx - 4, cx + 4, 29, ink[0])
        hline(img, cx - 3, cx + 3, 30, ink[1])

    for cx in (8, 23):
        # 1. Back forked wooden foot peeking behind the bread spiral (y=2..8)
        back_fork: set[tuple[int, int]] = set()
        for y in range(3, 8):
            for x in range(cx - 4, cx - 1):
                back_fork.add((x, y))
            for x in range(cx + 2, cx + 5):
                back_fork.add((x, y))
        for x in range(cx - 3, cx + 4):
            back_fork.add((x, 6))
            back_fork.add((x, 7))

        for x, y in back_fork:
            is_edge = any(
                (x + dx, y + dy) not in back_fork for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                px(img, x, y, wood[0])
            else:
                px(img, x, y, wood[4] if x < cx else wood[2])

        # 2. Continuous wooden roasting stick (back tip to front shaft) before wrapping bread coils
        hline(img, cx - 1, cx + 1, 2, ced[0])
        for y in range(3, 22):
            px(img, cx - 2, y, ced[0])
            px(img, cx - 1, y, ced[6] if y <= 6 else ced[5])
            px(img, cx, y, ced[5] if y <= 6 else ced[4])
            px(img, cx + 1, y, ced[2])
            px(img, cx + 2, y, ced[0])

        # 3. Thick spiral of golden bread (4 plump diagonal helical turns wrapping around the stick)
        base_ys = [5.8, 9.6, 13.4, 17.2]
        for t_idx, base_y in enumerate(base_ys):
            turn_pts: dict[tuple[int, int], tuple[int, float, int, int]] = {}
            x_left = cx - 6
            for dx in range(13):
                x = x_left + dx
                yc = base_y + 0.17 * dx - 0.85 * math.sin(math.pi * dx / 12.0)
                if dx in (0, 12):
                    hh_up, hh_dn = 1.15, 1.25
                elif dx in (1, 11):
                    hh_up, hh_dn = 1.75, 1.85
                else:
                    hh_up = 1.95
                    hh_dn = 2.25 if t_idx == 3 else 1.95
                y_top = int(round(yc - hh_up))
                y_bot = int(round(yc + hh_dn))
                for y in range(y_top, y_bot + 1):
                    turn_pts[(x, y)] = (dx, y - yc, y_top, y_bot)

            for (x, y), (dx, rel_y, y_top, y_bot) in turn_pts.items():
                # Outer left/right contour outline of bread spiral
                if dx in (0, 12) or (x - 1, y) not in turn_pts or (x + 1, y) not in turn_pts:
                    px(img, x, y, org[0])
                    continue
                # Upper edge of turn: outer outline on Turn 0, deep toasted spiral seam on Turns 1..3
                if y == y_top:
                    if t_idx == 0 or dx <= 1 or dx >= 11:
                        px(img, x, y, org[0])
                    else:
                        px(img, x, y, org[1])
                    continue
                # Lower edge of turn
                if y == y_bot:
                    px(img, x, y, org[0] if t_idx == 3 else org[1])
                    continue

                # Plump top-left lit golden bread volume
                if rel_y <= -0.35 and 2 <= dx <= 6:
                    col = org[5]
                elif (rel_y <= 0.55 and dx <= 8) or (rel_y <= -0.15 and dx <= 10):
                    col = org[4]
                elif dx >= 10 or rel_y >= 1.15:
                    col = org[1] if (dx >= 10 and rel_y >= 0.6) else org[3]
                else:
                    col = org[3]
                px(img, x, y, col)

        # Subtle 1-px stick glimpses inside the deep helical troughs over the stick center
        for gy in (8, 12, 16):
            px(img, cx - 2, gy, org[1])
            px(img, cx - 1, gy, ced[4])
            px(img, cx, gy, ced[2])
            px(img, cx + 1, gy, org[1])

        # Tight toasted dough collar around the stick emergence hole on the front coil
        hline(img, cx - 2, cx + 2, 19, org[1])
        px(img, cx - 2, 19, org[0])
        px(img, cx + 2, 19, org[0])

        # 4. Front Y-forked wooden foot cradling the front end of the stick (y=20..28)
        front_fork: set[tuple[int, int]] = set()
        # Left & right angled Y-fork prongs
        for x in (cx - 5, cx - 4):
            front_fork.add((x, 20))
        for x in (cx + 4, cx + 5):
            front_fork.add((x, 20))
        for y in range(21, 24):
            for x in range(cx - 5, cx - 2):
                front_fork.add((x, y))
            for x in range(cx + 3, cx + 6):
                front_fork.add((x, y))
        for x in range(cx - 5, cx - 1):
            front_fork.add((x, 24))
        for x in range(cx + 2, cx + 6):
            front_fork.add((x, 24))
        # Fork saddle & stout wooden foot trunk/base
        for y in range(25, 28):
            for x in range(cx - 4, cx + 5):
                front_fork.add((x, y))
        for x in range(cx - 5, cx + 6):
            front_fork.add((x, 28))

        for x, y in front_fork:
            is_edge = any(
                (x + dx, y + dy) not in front_fork for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                px(img, x, y, wood[0])
                continue
            if y <= 24:
                if x < cx:
                    col = wood[4] if y <= 22 else wood[3]
                else:
                    col = wood[3] if x == cx + 3 else wood[2]
            else:
                if cx - 2 <= x <= cx + 2 and y <= 26:
                    # Cast shadow directly beneath protruding blunt stick end
                    col = wood[1]
                elif x < cx - 1:
                    col = wood[4] if (x == cx - 3 and y == 25) else wood[3]
                elif x <= cx + 1:
                    col = wood[2]
                else:
                    col = wood[2] if y == 25 else wood[1]
            px(img, x, y, col)

        # 5. Protruding front stick shaft & blunt circular cut end pointing toward viewer (y=20..25)
        # Upper shaft resting in the Y-fork saddle
        px(img, cx - 2, 20, ced[0])
        px(img, cx - 1, 20, ced[6])
        px(img, cx, 20, ced[5])
        px(img, cx + 1, 20, ced[2])
        px(img, cx + 2, 20, ced[0])

        # Bevel rim between shaft top and vertical blunt front face
        px(img, cx - 2, 21, ced[0])
        px(img, cx - 1, 21, ced[2])
        px(img, cx, 21, ced[2])
        px(img, cx + 1, 21, ced[0])
        px(img, cx + 2, 21, ced[0])

        # 5x5 circular blunt cut stick face (3x3 pale wood end-grain + central pith dot)
        end_face = {
            (cx - 1, 22): ced[6],
            (cx, 22): ced[6],
            (cx + 1, 22): ced[5],
            (cx - 1, 23): ced[6],
            (cx, 23): ced[4],
            (cx + 1, 23): ced[5],
            (cx - 1, 24): ced[5],
            (cx, 24): ced[5],
            (cx + 1, 24): ced[4],
        }
        for y in range(22, 25):
            px(img, cx - 2, y, ced[0])
            px(img, cx + 2, y, ced[0])
        for (ex, ey), ecol in end_face.items():
            px(img, ex, ey, ecol)
        hline(img, cx - 1, cx + 1, 25, ced[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-hillside-berry-bilberry-sack", (32, 16), draw_bilberry_sack()),
        ("fa-split-log-plate-bench", (48, 32), draw_split_log_plate_bench()),
        ("fa-bread-dough-coil-sticks", (32, 32), draw_bread_coil_sticks()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()