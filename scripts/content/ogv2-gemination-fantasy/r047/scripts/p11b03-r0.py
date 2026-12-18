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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def y_rim_curve(x: int) -> int:
    table = {
        3: 14, 4: 15, 5: 16, 6: 16, 7: 17, 8: 17, 9: 17, 10: 17,
        11: 18, 12: 18, 13: 18, 14: 18, 15: 18, 16: 18, 17: 18, 18: 18, 19: 18, 20: 18,
        21: 17, 22: 17, 23: 17, 24: 17, 25: 16, 26: 16, 27: 15, 28: 14,
    }
    return table[x]


def y_bot_curve(x: int) -> int:
    table = {
        3: 16, 4: 22, 5: 25, 6: 26, 7: 27, 8: 27, 9: 28, 10: 28, 11: 28,
        12: 29, 13: 29, 14: 29, 15: 29, 16: 29, 17: 29, 18: 29, 19: 29,
        20: 28, 21: 28, 22: 28, 23: 27, 24: 27, 25: 26, 26: 25, 27: 22, 28: 16,
    }
    return table[x]


def y_hoop_curve(x: int) -> int:
    table = {
        4: 19, 5: 20, 6: 21, 7: 21, 8: 22, 9: 22, 10: 22,
        11: 23, 12: 23, 13: 23, 14: 23, 15: 23, 16: 23, 17: 23, 18: 23, 19: 23, 20: 23,
        21: 22, 22: 22, 23: 22, 24: 21, 25: 21, 26: 20, 27: 19,
    }
    return table[x]


def draw_leaf_blade(
    img: Image.Image,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    half_w: float,
    shade_shift: int = 0,
) -> None:
    fol = RAMP["foliage"]
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    if length < 0.5:
        return
    ux, uy = vx / length, vy / length
    px_dir, py_dir = -uy, ux

    min_x = max(0, int(math.floor(min(bx, tx) - half_w - 2)))
    max_x = min(31, int(math.ceil(max(bx, tx) + half_w + 2)))
    min_y = max(0, int(math.floor(min(by, ty) - half_w - 2)))
    max_y = min(31, int(math.ceil(max(by, ty) + half_w + 2)))

    inside: set[tuple[int, int]] = set()
    meta: dict[tuple[int, int], tuple[float, float]] = {}

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            dx = x - bx
            dy = y - by
            along = dx * ux + dy * uy
            t = along / length
            if t < -0.05 or t > 1.05:
                continue
            tc = max(0.0, min(1.0, t))
            profile = math.sin(math.pi * (0.14 + 0.80 * tc))
            scallop = 1.0 + 0.12 * math.sin(tc * 8.5)
            local_w = max(0.75, half_w * profile * scallop)
            perp = dx * px_dir + dy * py_dir
            if abs(perp) <= local_w:
                inside.add((x, y))
                meta[(x, y)] = (tc, perp / local_w)

    for (x, y) in inside:
        is_edge = any(
            (x + ox, y + oy) not in inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, fol[0])
            continue

        tc, s_norm = meta[(x, y)]
        nx = s_norm * px_dir + (tc - 0.5) * ux * 0.5
        ny = s_norm * py_dir + (tc - 0.5) * uy * 0.5
        light = -(nx * 0.72 + ny * 0.72)

        if abs(s_norm) < 0.28 and 0.15 < tc < 0.82:
            idx = 6 if (light > -0.1 and shade_shift == 0) else 5
        else:
            if light > 0.32:
                idx = 5
            elif light > 0.0:
                idx = 4
            elif light > -0.35:
                idx = 3
            else:
                idx = 2
            idx = max(1, min(6, idx - shade_shift))
        put(img, x, y, fol[idx])


def draw_whole_radish(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    stem_offset: tuple[int, int] | None = None,
    shade_bias: float = 0.0,
) -> None:
    red = RAMP["red"]
    pink = RAMP["pink"]
    fol = RAMP["foliage"]

    min_x = max(0, int(math.floor(cx - rx - 1)))
    max_x = min(31, int(math.ceil(cx + rx + 1)))
    min_y = max(0, int(math.floor(cy - ry - 1)))
    max_y = min(31, int(math.ceil(cy + ry + 1)))

    inside: set[tuple[int, int]] = set()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.04:
                inside.add((x, y))

    for (x, y) in inside:
        is_edge = any(
            (x + ox, y + oy) not in inside
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, red[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -(nx * 0.68 + ny * 0.68) - shade_bias

        if nx < -0.15 and ny < -0.15 and light > 0.42:
            col = pink[3]
        elif light > 0.28:
            col = red[4]
        elif light > -0.10:
            col = red[3]
        elif light > -0.45:
            col = red[2]
        else:
            col = red[1]
        put(img, x, y, col)

    if stem_offset is not None:
        sx = int(round(cx)) + stem_offset[0]
        sy = int(round(cy)) + stem_offset[1]
        put(img, sx, sy, fol[5])
        put(img, sx + (1 if stem_offset[0] >= 0 else -1), sy, fol[4])
        put(img, sx, sy + 1, fol[2])


def draw_carved_radish_rose(img: Image.Image) -> None:
    red = RAMP["red"]
    pink = RAMP["pink"]
    white = RAMP["white"]

    cmap = {
        "P0": pink[0],
        "P1": pink[1],
        "P2": pink[2],
        "P3": pink[3],
        "P4": pink[4],
        "P5": pink[5],
        "R0": red[0],
        "R1": red[1],
        "R2": red[2],
        "R3": red[3],
        "W5": white[5],
        "W6": white[6],
    }

    # 11x8 pixel map anchored at (x0=9, y0=6): concentric scalloped rose carved from a red radish
    rows = [
        ["..", "..", "..", "P0", "P0", "..", "P0", "P0", "..", "..", ".."],
        ["..", "..", "P0", "W6", "P5", "P0", "W5", "P4", "R0", "..", ".."],
        ["..", "P0", "W6", "R3", "P1", "W6", "P4", "R2", "P4", "R0", ".."],
        ["P0", "W5", "R3", "P4", "W5", "P2", "R1", "W5", "R2", "P3", "R0"],
        ["R0", "R2", "R1", "P2", "P5", "W6", "P3", "P1", "R3", "R1", "R0"],
        ["..", "R0", "R3", "W5", "P3", "R2", "P4", "W5", "R2", "R0", ".."],
        ["..", "..", "R0", "R2", "R3", "R2", "R3", "R1", "R0", "..", ".."],
        ["..", "..", "..", "R0", "R1", "R0", "R0", "R0", "..", "..", ".."],
    ]

    x0, y0 = 9, 6
    for dy, row in enumerate(rows):
        for dx, token in enumerate(row):
            if token != "..":
                put(img, x0 + dx, y0 + dy, cmap[token])


def draw_radish_rose_tub() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = RAMP["asphalt"]
    cedar = RAMP["cedar"]
    steel = RAMP["steel"]
    fol = RAMP["foliage"]
    red = RAMP["red"]

    # 1. Soft opaque contact shadow under the wooden tub (shifted slightly right from top-left light)
    for x in range(6, 27):
        yb = y_bot_curve(x)
        if 8 <= x <= 24:
            put(img, x, yb + 1, asphalt[0])
        else:
            put(img, x, yb + 1, asphalt[1])
    for sx, sy in ((6, 27), (7, 28), (10, 29), (11, 29), (20, 30), (21, 29), (22, 29), (24, 28), (25, 28), (26, 27), (27, 26)):
        put(img, sx, sy, asphalt[1])

    # 2. Back interior dark well and visible side rim wrap-arounds of the wooden tub
    draw.ellipse([4, 9, 27, 18], fill=fol[0])
    # Left back rim wrap
    put(img, 3, 12, cedar[0])
    put(img, 3, 13, cedar[0])
    put(img, 4, 11, cedar[0])
    put(img, 4, 12, cedar[6])
    put(img, 4, 13, cedar[5])
    put(img, 4, 14, cedar[5])
    put(img, 5, 10, cedar[0])
    put(img, 5, 11, cedar[6])
    # Right back rim wrap
    put(img, 28, 12, cedar[0])
    put(img, 28, 13, cedar[0])
    put(img, 27, 11, cedar[0])
    put(img, 27, 12, cedar[3])
    put(img, 27, 13, cedar[2])
    put(img, 27, 14, cedar[2])
    put(img, 26, 10, cedar[0])
    put(img, 26, 11, cedar[3])

    # 3. Lush green radish leafy tops radiating around the back, left, and right
    draw_leaf_blade(img, 8.5, 10.0, 2.0, 9.5, 2.1, shade_shift=0)
    draw_leaf_blade(img, 9.5, 8.5, 4.0, 4.5, 2.3, shade_shift=0)
    draw_leaf_blade(img, 11.2, 7.5, 9.8, 2.0, 2.3, shade_shift=0)
    draw_leaf_blade(img, 15.2, 7.5, 16.2, 2.0, 2.3, shade_shift=0)
    draw_leaf_blade(img, 19.0, 8.2, 22.5, 3.0, 2.3, shade_shift=0)
    draw_leaf_blade(img, 22.0, 10.0, 29.0, 7.2, 2.3, shade_shift=1)
    draw_leaf_blade(img, 23.0, 12.2, 29.0, 12.0, 2.1, shade_shift=1)

    # 4. Mound of many whole red radishes (9 distinct whole crimson bulbs, no cut faces)
    # Back tier
    draw_whole_radish(img, 9.0, 8.6, 2.7, 2.5, stem_offset=(-1, -2), shade_bias=0.05)
    draw_whole_radish(img, 19.6, 8.3, 2.8, 2.5, stem_offset=(1, -2), shade_bias=0.10)
    # Middle tier
    draw_whole_radish(img, 6.6, 12.0, 2.8, 2.5, stem_offset=(-2, -1), shade_bias=0.0)
    draw_whole_radish(img, 23.6, 11.6, 2.8, 2.5, stem_offset=(2, -1), shade_bias=0.15)
    draw_whole_radish(img, 19.2, 11.8, 2.7, 2.4, stem_offset=(1, -1), shade_bias=0.08)
    # Front tier nestled behind the wooden rim
    draw_whole_radish(img, 7.5, 14.9, 2.7, 2.4, stem_offset=(-1, -1), shade_bias=0.0)
    draw_whole_radish(img, 21.3, 14.9, 2.7, 2.4, stem_offset=(1, -1), shade_bias=0.12)
    draw_whole_radish(img, 11.8, 15.6, 2.9, 2.5, stem_offset=(-1, -2), shade_bias=0.02)
    draw_whole_radish(img, 16.5, 15.8, 2.9, 2.5, stem_offset=(1, -2), shade_bias=0.06)

    # Small dark interior pockets so no gaps show right above the front rim
    for x in range(5, 27):
        yr = y_rim_curve(x)
        r, g, b, a = img.getpixel((x, yr - 1))
        if a == 0:
            put(img, x, yr - 1, red[0])

    # 5. Pale split-wood tub front face: curved rim lip, vertical staves, and iron hoop
    seams = {7, 11, 15, 19, 23}
    stave_ranges = [
        (4, 6, 5),    # far-left stave
        (8, 10, 6),   # lit front-left stave
        (12, 14, 5),  # front-center-left stave
        (16, 18, 4),  # front-center-right stave
        (20, 22, 3),  # shaded right stave
        (24, 27, 2),  # deep shaded far-right stave
    ]

    def stave_shade_for(x: int, y: int, yr: int, yb: int) -> int:
        if x in seams:
            return 2 if (y - yr) <= 3 else 1
        base = 4
        local_pos = 0
        for x0, x1, b_idx in stave_ranges:
            if x0 <= x <= x1:
                base = b_idx
                local_pos = x - x0
                break
        # Subtle per-plank bevel + vertical falloff toward tub base
        idx = base - (1 if local_pos >= 2 else 0)
        if y >= yb - 2:
            idx -= 1
        elif y == yr + 1 and local_pos == 0 and x <= 16:
            idx += 1
        return max(1, min(6, idx))

    for x in range(3, 29):
        yr = y_rim_curve(x)
        yb = y_bot_curve(x)

        for y in range(yr, yb + 1):
            # Outer left, right, and bottom dark wood outline (cedar[0])
            is_left_outline = (x == 3) or (x == 4 and y >= 17) or (x == 5 and y >= 23)
            is_right_outline = (x == 28) or (x == 27 and y >= 17) or (x == 26 and y >= 23)
            is_bottom_outline = (y == yb)

            if is_left_outline or is_right_outline or is_bottom_outline:
                put(img, x, y, cedar[0])
                continue

            # Top rim plane of the front wooden staves
            if y == yr:
                if x <= 14:
                    rim_idx = 5 if x in seams else 6
                elif x <= 19:
                    rim_idx = 4 if x in seams else 5
                elif x <= 23:
                    rim_idx = 3 if x in seams else 4
                else:
                    rim_idx = 2 if x in seams else 3
                put(img, x, y, cedar[rim_idx])
                continue

            s_idx = stave_shade_for(x, y, yr, yb)
            put(img, x, y, cedar[s_idx])

    # Horizontal curved steel hoop binding the staves
    for x in range(4, 28):
        yh = y_hoop_curve(x)
        yr = y_rim_curve(x)
        yb = y_bot_curve(x)

        if x in (4, 27):
            put(img, x, yh, steel[0])
            put(img, x, yh + 1, steel[0])
            continue

        # Top row of hoop
        if x <= 7:
            top_c = steel[3]
        elif x <= 12:
            top_c = steel[5] if x in (9, 10) else steel[4]
        elif x <= 18:
            top_c = steel[3]
        elif x <= 23:
            top_c = steel[2]
        else:
            top_c = steel[1]

        # Bottom row of hoop
        if x <= 13:
            bot_c = steel[2]
        elif x <= 21:
            bot_c = steel[1]
        else:
            bot_c = steel[0]

        put(img, x, yh, top_c)
        put(img, x, yh + 1, bot_c)

        # Rivet details on hoop
        if x == 9:
            put(img, x, yh, steel[5])
            put(img, x, yh + 1, steel[1])
        elif x == 20:
            put(img, x, yh, steel[3])
            put(img, x, yh + 1, steel[0])

        # 1px cast shadow right under the hoop onto the pale staves
        if yh + 2 < yb and x not in (5, 26):
            under_idx = max(1, stave_shade_for(x, yh + 2, yr, yb) - 1)
            put(img, x, yh + 2, cedar[under_idx])

    # 6. Small fresh green leaf tips draping slightly over the left and right rim corners
    for lx, ly, col in (
        (4, 14, fol[0]), (5, 13, fol[0]), (6, 13, fol[0]),
        (4, 15, fol[0]), (5, 14, fol[5]), (6, 14, fol[4]), (7, 14, fol[0]),
        (5, 15, fol[4]), (6, 15, fol[2]), (5, 16, fol[0]), (6, 16, fol[0]),
    ):
        put(img, lx, ly, col)

    for rx_p, ry_p, col in (
        (25, 13, fol[0]), (26, 13, fol[0]), (27, 14, fol[0]),
        (24, 14, fol[0]), (25, 14, fol[4]), (26, 14, fol[3]), (27, 15, fol[0]),
        (25, 15, fol[2]), (26, 15, fol[1]), (25, 16, fol[0]), (26, 16, fol[0]),
    ):
        put(img, rx_p, ry_p, col)

    # 7. Hero radish carved into a layered rose perched prominently on top of the mound
    draw_carved_radish_rose(img)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(
                    f"Opaque pixel ({r}, {g}, {b}) / #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_radish_rose_tub()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(str(out_dir), "fa-radish-rose-tub.png"), format="PNG")


if __name__ == "__main__":
    main()