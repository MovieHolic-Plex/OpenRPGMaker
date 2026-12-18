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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def sandal_footprint(x0: int, y0: int) -> set[tuple[int, int]]:
    row_spans = {
        0: (2, 7),
        1: (1, 8),
        2: (0, 9),
        3: (0, 9),
        4: (0, 9),
        5: (0, 9),
        6: (0, 9),
        7: (0, 9),
        8: (0, 9),
        9: (1, 8),
        10: (1, 8),
        11: (2, 7),
    }
    pts = set()
    for dy, (xmin, xmax) in row_spans.items():
        for dx in range(xmin, xmax + 1):
            pts.add((x0 + dx, y0 + dy))
    return pts


def draw_single_sandal(px, w: int, h: int, x0: int, y0: int, is_top: bool) -> None:
    straw = PAL["straw"]
    red = PAL["red"]

    row_spans = {
        0: (2, 7),
        1: (1, 8),
        2: (0, 9),
        3: (0, 9),
        4: (0, 9),
        5: (0, 9),
        6: (0, 9),
        7: (0, 9),
        8: (0, 9),
        9: (1, 8),
        10: (1, 8),
        11: (2, 7),
    }

    # Base outline & woven top plane
    for dy, (xmin, xmax) in row_spans.items():
        for dx in range(xmin, xmax + 1):
            if dy in (0, 11) or dx in (xmin, xmax):
                put(px, w, h, x0 + dx, y0 + dy, straw[0])
            elif dy == 10:
                # 3/4 vertical front thickness of straw sole
                if is_top:
                    if dx <= 3:
                        col = straw[3]
                    elif dx <= 5:
                        col = straw[2]
                    else:
                        col = straw[1]
                else:
                    col = straw[2] if dx <= 4 else straw[1]
                put(px, w, h, x0 + dx, y0 + dy, col)
            else:
                # Woven flat straw top plane (dy = 1..9)
                weave = (dx + dy) % 2 == 0
                d = dx + dy
                if is_top:
                    if d <= 5:
                        col = straw[5] if weave else straw[4]
                    elif d <= 12:
                        col = straw[5] if (weave and dx <= 5 and dy <= 7) else (straw[4] if weave else straw[3])
                    else:
                        col = straw[4] if weave else straw[3]
                    if dx == 8 or (dy == 9 and dx >= 6):
                        col = straw[3]
                else:
                    if d <= 6:
                        col = straw[4] if weave else straw[3]
                    else:
                        col = straw[3] if weave else straw[2]
                put(px, w, h, x0 + dx, y0 + dy, col)

    # Raised strap cast shadows on the straw sole
    shadow_col = straw[2] if is_top else straw[1]
    strap_shadows = [
        (1, 4), (2, 5), (4, 6), (5, 6), (7, 5), (8, 4),
        (1, 8), (2, 8), (3, 7), (6, 7), (7, 8), (8, 8),
    ]
    for dx, dy in strap_shadows:
        put(px, w, h, x0 + dx, y0 + dy, shadow_col)

    # Crossed red X-straps anchored across the flat oval sole
    strap_map_top = {
        (0, 3): 0, (9, 3): 0, (0, 7): 0, (9, 7): 0,
        (1, 3): 2, (2, 3): 4, (7, 3): 3, (8, 3): 1,
        (2, 4): 3, (3, 4): 4, (6, 4): 3, (7, 4): 1,
        (3, 5): 1, (4, 5): 5, (5, 5): 4, (6, 5): 1,
        (2, 6): 3, (3, 6): 2, (6, 6): 4, (7, 6): 3,
        (1, 7): 2, (2, 7): 3, (7, 7): 2, (8, 7): 1,
    }
    for (dx, dy), r_idx in strap_map_top.items():
        idx = r_idx if is_top else max(0, r_idx - 1)
        put(px, w, h, x0 + dx, y0 + dy, red[idx])


def make_nested_straw_sandals() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    straw = PAL["straw"]
    red = PAL["red"]

    # Ground contact shadows under both stacked pairs (opaque dark ramp shades)
    for x in range(4, 10):
        put(px, w, h, x, 15, ink[0] if 5 <= x <= 8 else ink[1])
    for x in range(18, 24):
        put(px, w, h, x, 15, ink[0] if 19 <= x <= 22 else ink[1])
    put(px, w, h, 3, 14, ink[1])
    put(px, w, h, 10, 14, ink[1])
    put(px, w, h, 17, 14, ink[1])
    put(px, w, h, 24, 14, ink[1])
    for x in range(11, 15):
        put(px, w, h, x, 12, ink[1])
    for x in range(25, 29):
        put(px, w, h, x, 12, ink[1])

    # Bottom pair of woven straw sandals
    draw_single_sandal(px, w, h, 2, 3, is_top=False)
    draw_single_sandal(px, w, h, 16, 3, is_top=False)

    # Cast shadow from stacked upper pair onto lower pair before drawing upper pair
    red_set = set(PAL["red"])
    for ux0, uy0, lx0, ly0 in [(6, 0, 2, 3), (20, 0, 16, 3)]:
        upper_pts = sandal_footprint(ux0, uy0)
        lower_pts = sandal_footprint(lx0, ly0)
        for (ux, uy) in upper_pts:
            for sx, sy in [(ux - 1, uy), (ux - 1, uy + 1), (ux, uy + 1)]:
                if (sx, sy) in lower_pts and (sx, sy) not in upper_pts:
                    cur = px[sx, sy]
                    if cur != straw[0] and cur != red[0]:
                        if cur in red_set:
                            put(px, w, h, sx, sy, red[1])
                        else:
                            put(px, w, h, sx, sy, straw[1])

    # Top pair of woven straw sandals stacked at an angle/offset over the bottom pair
    draw_single_sandal(px, w, h, 6, 0, is_top=True)
    draw_single_sandal(px, w, h, 20, 0, is_top=True)

    return img


def flatbread_footprint(x0: int, y0: int) -> set[tuple[int, int]]:
    spans = {
        0: (3, 7),
        1: (1, 9),
        2: (0, 10),
        3: (0, 10),
        4: (0, 10),
        5: (0, 10),
        6: (1, 9),
        7: (1, 9),
        8: (3, 7),
    }
    pts = set()
    for dy, (xmin, xmax) in spans.items():
        for dx in range(xmin, xmax + 1):
            pts.add((x0 + dx, y0 + dy))
    return pts


def draw_round_flatbread(
    px,
    w: int,
    h: int,
    x0: int,
    y0: int,
    blisters: list[tuple[int, int, str]],
) -> None:
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    cha = PAL["cha"]

    spans = {
        0: (3, 7),
        1: (1, 9),
        2: (0, 10),
        3: (0, 10),
        4: (0, 10),
        5: (0, 10),
        6: (1, 9),
        7: (1, 9),
        8: (3, 7),
    }

    for dy, (xmin, xmax) in spans.items():
        for dx in range(xmin, xmax + 1):
            is_border = (
                dy in (0, 8)
                or dx in (xmin, xmax)
                or (dy == 1 and dx in (2, 8))
                or (dy == 7 and dx in (2, 8))
            )
            if is_border:
                # Dark crust outline from warm bread ramp (slightly lighter on top-left rim)
                if dy == 0 and dx <= 5:
                    col = floorwood[1]
                elif dx == 0 and dy <= 3:
                    col = floorwood[1]
                else:
                    col = yellow[0]
                put(px, w, h, x0 + dx, y0 + dy, col)
            elif dy == 7:
                # Puffy 3/4 baked front rim thickness
                if dx <= 4:
                    col = orange[3]
                elif dx <= 6:
                    col = floorwood[3]
                else:
                    col = floorwood[2]
                put(px, w, h, x0 + dx, y0 + dy, col)
            else:
                # Golden round top surface shaded top-left to bottom-right
                d = dx + dy
                if d <= 5:
                    col = orange[5]
                elif d <= 8:
                    col = orange[4] if (dx + dy) % 2 == 0 else floorwood[5]
                elif d <= 11:
                    col = floorwood[5] if dx <= 6 else cha[6]
                else:
                    col = floorwood[4]
                put(px, w, h, x0 + dx, y0 + dy, col)

    # Apply roasted brown blister spots & tiny raised golden puffs
    for dx, dy, kind in blisters:
        if kind == "dark":
            put(px, w, h, x0 + dx, y0 + dy, floorwood[0])
        elif kind == "mid":
            put(px, w, h, x0 + dx, y0 + dy, floorwood[1])
        elif kind == "halo":
            put(px, w, h, x0 + dx, y0 + dy, orange[2])
        elif kind == "toast":
            put(px, w, h, x0 + dx, y0 + dy, floorwood[2])
        elif kind == "puff_hi":
            put(px, w, h, x0 + dx, y0 + dy, yellow[5])
        elif kind == "puff":
            put(px, w, h, x0 + dx, y0 + dy, orange[5])


def make_fan_of_flatbreads() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]

    # Round wooden serving board top-plane spans in 3/4 view
    top_spans = {
        2: (9, 22),
        3: (6, 25),
        4: (4, 27),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (2, 29),
        10: (4, 27),
        11: (6, 25),
        12: (9, 22),
    }

    # Soft opaque contact shadow below the wooden board
    for x in range(9, 23):
        put(px, w, h, x, 15, ink[0] if 11 <= x <= 20 else ink[1])
    for x in [7, 8, 23, 24]:
        put(px, w, h, x, 14, ink[1])

    # Draw 2px thick 3/4 front vertical edge of the round wooden board
    front_pts = set()
    for y in range(7, 13):
        xmin, xmax = top_spans[y]
        for x in range(xmin, xmax + 1):
            for drop in (1, 2):
                fy = y + drop
                front_pts.add((x, fy))

    top_pts = {
        (x, y)
        for y, (xmin, xmax) in top_spans.items()
        for x in range(xmin, xmax + 1)
    }

    for (x, y) in sorted(front_pts):
        if (x, y) in top_pts:
            continue
        is_bottom_outline = (x, y + 1) not in front_pts or x in (1, 30)
        if is_bottom_outline:
            put(px, w, h, x, y, darkwood[0])
        else:
            if x < 10:
                col = wood[3] if x % 3 != 0 else wood[2]
            elif x < 18:
                col = wood[2] if x % 2 == 0 else darkwood[3]
            elif x < 24:
                col = darkwood[2]
            else:
                col = darkwood[1]
            put(px, w, h, x, y, col)

    # Draw wooden board top plane with subtle horizontal wood grain
    for y, (xmin, xmax) in top_spans.items():
        for x in range(xmin, xmax + 1):
            is_edge = (
                y in (2, 12)
                or x in (xmin, xmax)
                or (x, y - 1) not in top_pts
                or (x, y + 1) not in top_pts
            )
            if is_edge:
                if y <= 5 and x <= 14:
                    col = darkwood[1]
                elif y == 12:
                    # Crisp front bevel edge between top plane and vertical board rim
                    col = wood[3] if x <= 15 else darkwood[3]
                else:
                    col = darkwood[0]
                put(px, w, h, x, y, col)
            else:
                d = x + y
                grain = (y % 2 == 0) and ((x + y * 3) % 5 != 0)
                if d <= 13:
                    col = wood[5] if (y <= 4 and x <= 10) else (wood[4] if grain else wood[3])
                elif d <= 26:
                    col = wood[4] if grain else wood[3]
                else:
                    col = wood[3] if grain else wood[2]
                put(px, w, h, x, y, col)

    # Four fanned round flatbreads overlapping in an arch across the wooden board
    breads = [
        (
            3,
            3,
            [
                (2, 3, "puff_hi"), (3, 3, "dark"), (4, 3, "halo"),
                (2, 4, "mid"),
                (3, 5, "puff"), (4, 5, "dark"), (4, 6, "toast"),
            ],
        ),
        (
            8,
            1,
            [
                (3, 1, "puff_hi"), (3, 2, "dark"), (4, 2, "halo"),
                (2, 3, "puff"), (2, 4, "dark"), (3, 4, "toast"),
                (4, 5, "mid"),
            ],
        ),
        (
            13,
            1,
            [
                (2, 3, "puff_hi"), (3, 3, "dark"), (3, 4, "halo"),
                (5, 2, "puff"), (6, 2, "mid"),
                (2, 5, "dark"), (3, 5, "toast"),
            ],
        ),
        (
            18,
            3,
            [
                (2, 2, "puff_hi"), (3, 2, "dark"), (4, 2, "halo"),
                (6, 3, "puff"), (7, 3, "dark"), (8, 3, "toast"),
                (2, 5, "puff"), (3, 5, "mid"), (4, 5, "halo"),
                (6, 4, "puff"), (6, 5, "dark"), (7, 5, "toast"),
                (5, 3, "halo"),
            ],
        ),
    ]

    # Cast shadow of all flatbreads onto the wooden board interior
    all_bread_pts = set()
    for bx, by, _ in breads:
        all_bread_pts |= flatbread_footprint(bx, by)
    for (bx, by) in all_bread_pts:
        sx, sy = bx + 1, by + 1
        if (sx, sy) in top_pts and (sx, sy) not in all_bread_pts:
            if px[sx, sy] not in (darkwood[0], darkwood[1]):
                put(px, w, h, sx, sy, darkwood[2])

    # Draw each round flatbread in overlap order with inter-bread cast shadows
    drawn_bread_pts: set[tuple[int, int]] = set()
    outline_cols = {yellow[0], floorwood[0], floorwood[1]}
    for bx, by, blisters in breads:
        cur_pts = flatbread_footprint(bx, by)
        for (cx, cy) in cur_pts:
            for sx, sy in [(cx - 1, cy), (cx - 1, cy + 1), (cx, cy + 1)]:
                if (sx, sy) in drawn_bread_pts and (sx, sy) not in cur_pts:
                    if px[sx, sy] not in outline_cols:
                        put(px, w, h, sx, sy, floorwood[2])
        draw_round_flatbread(px, w, h, bx, by, blisters)
        drawn_bread_pts |= cur_pts

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-nested-straw-sandals", (32, 16), make_nested_straw_sandals()),
        ("fa-fan-of-flatbreads", (32, 16), make_fan_of_flatbreads()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()