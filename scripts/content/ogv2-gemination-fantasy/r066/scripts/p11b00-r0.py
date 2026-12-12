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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb() -> set[tuple[int, int, int]]:
    allowed: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def ramp(name: str) -> list[tuple[int, int, int, int]]:
    return [hex_to_rgba(c) for c in PALETTE[name]]


def draw_row_spans(
    draw: ImageDraw.ImageDraw,
    y: int,
    spans: list[tuple[int, int, tuple[int, int, int, int]]],
) -> None:
    for x0, x1, color in spans:
        if x0 == x1:
            draw.point((x0, y), fill=color)
        else:
            draw.rectangle((x0, y, x1, y), fill=color)


def draw_sugar_swan_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = ramp("white")
    s = ramp("steel")
    o = ramp("orange")
    ink = ramp("ink")
    asp = ramp("asphalt")

    # 1. Soft opaque ground contact shadow under platter and low pedestal foot
    draw_row_spans(draw, 27, [(5, 26, asp[1])])
    draw_row_spans(draw, 28, [(6, 25, asp[1]), (8, 23, asp[0])])
    draw_row_spans(draw, 29, [(8, 23, asp[1]), (10, 21, asp[0])])
    draw_row_spans(draw, 30, [(10, 21, asp[1]), (12, 19, asp[0])])

    # 2. Low silver platter pedestal foot
    draw_row_spans(draw, 27, [(11, 20, s[0])])
    draw_row_spans(
        draw,
        28,
        [
            (9, 9, s[0]),
            (10, 11, s[5]),
            (12, 14, s[6]),
            (15, 17, s[4]),
            (18, 20, s[2]),
            (21, 21, s[1]),
            (22, 22, s[0]),
        ],
    )
    draw_row_spans(draw, 29, [(10, 21, s[0])])

    # 3. Oval 3/4 top-down silver platter tray
    platter_rows = {
        19: [(9, 22, s[0])],
        20: [(5, 8, s[0]), (9, 15, s[5]), (16, 22, s[4]), (23, 26, s[0])],
        21: [(3, 4, s[0]), (5, 8, s[6]), (9, 22, s[3]), (23, 26, s[4]), (27, 28, s[0])],
        22: [
            (2, 2, s[0]),
            (3, 5, s[6]),
            (6, 8, s[4]),
            (9, 23, s[3]),
            (24, 26, s[2]),
            (27, 28, s[4]),
            (29, 29, s[0]),
        ],
        23: [
            (2, 2, s[0]),
            (3, 4, s[6]),
            (5, 7, s[5]),
            (8, 23, s[2]),
            (24, 28, s[3]),
            (29, 29, s[0]),
        ],
        24: [
            (2, 2, s[0]),
            (3, 5, s[5]),
            (6, 8, s[4]),
            (9, 22, s[1]),
            (23, 25, s[3]),
            (26, 28, s[2]),
            (29, 29, s[0]),
        ],
        25: [
            (3, 3, s[0]),
            (4, 5, s[4]),
            (6, 15, s[6]),
            (16, 22, s[5]),
            (23, 26, s[3]),
            (27, 27, s[1]),
            (28, 28, s[0]),
        ],
        26: [
            (5, 6, s[0]),
            (7, 12, s[5]),
            (13, 18, s[3]),
            (19, 23, s[2]),
            (24, 24, s[1]),
            (25, 26, s[0]),
        ],
        27: [(8, 23, s[0])],
    }
    for y, spans in platter_rows.items():
        draw_row_spans(draw, y, spans)

    # 4. Stepped white sugar pedestal base visible at the front
    sugar_base_rows = {
        19: [(10, 10, w[0]), (11, 15, w[4]), (16, 19, w[3]), (20, 21, w[2]), (22, 22, w[0])],
        20: [(10, 10, w[0]), (11, 14, w[3]), (15, 18, w[2]), (19, 21, w[1]), (22, 22, w[0])],
        21: [(8, 8, w[0]), (9, 16, w[6]), (17, 20, w[5]), (21, 23, w[3]), (24, 24, w[0])],
        22: [
            (8, 8, w[0]),
            (9, 13, w[5]),
            (14, 18, w[4]),
            (19, 21, w[2]),
            (22, 23, w[1]),
            (24, 24, w[0]),
        ],
        23: [(9, 9, w[0]), (10, 13, w[4]), (14, 18, w[3]), (19, 22, w[1]), (23, 23, w[0])],
        24: [(10, 22, w[0])],
    }
    for y, spans in sugar_base_rows.items():
        draw_row_spans(draw, y, spans)

    # 5. White sugar swan sculpture (side profile with 3/4 volume: S-curved neck, small orange beak,
    #    dark lore/eye, full rounded body, 3-tiered ridged folded wings, and pointed upturned tail)
    swan_rows = {
        1: [(8, 11, w[0])],
        2: [(6, 7, w[0]), (8, 11, w[6]), (12, 13, w[0])],
        3: [
            (5, 5, w[0]),
            (6, 8, w[6]),
            (9, 10, w[5]),
            (11, 12, w[6]),
            (13, 13, w[5]),
            (14, 14, w[0]),
        ],
        4: [
            (4, 4, w[0]),
            (5, 7, w[6]),
            (8, 8, w[4]),
            (9, 10, w[0]),
            (11, 11, w[5]),
            (12, 12, w[6]),
            (13, 13, w[4]),
            (14, 14, w[0]),
        ],
        5: [
            (4, 4, ink[0]),
            (5, 5, ink[1]),
            (6, 6, w[6]),
            (7, 7, w[5]),
            (8, 8, w[0]),
            (11, 11, w[0]),
            (12, 12, w[6]),
            (13, 13, w[4]),
            (14, 14, w[0]),
        ],
        6: [
            (3, 3, o[2]),
            (4, 4, o[4]),
            (5, 5, ink[0]),
            (6, 6, w[4]),
            (7, 7, w[0]),
            (11, 11, w[0]),
            (12, 12, w[6]),
            (13, 13, w[4]),
            (14, 14, w[0]),
            (19, 23, w[0]),
        ],
        7: [
            (2, 2, o[1]),
            (3, 3, o[4]),
            (4, 4, o[3]),
            (5, 5, o[0]),
            (11, 11, w[0]),
            (12, 12, w[6]),
            (13, 13, w[4]),
            (14, 14, w[0]),
            (17, 18, w[0]),
            (19, 23, w[2]),
            (24, 25, w[0]),
        ],
        8: [
            (2, 3, o[0]),
            (10, 10, w[0]),
            (11, 11, w[6]),
            (12, 12, w[4]),
            (13, 13, w[0]),
            (17, 17, w[0]),
            (18, 23, w[6]),
            (24, 25, w[5]),
            (26, 26, w[3]),
            (27, 27, w[0]),
        ],
        9: [
            (9, 9, w[0]),
            (10, 10, w[6]),
            (11, 11, w[4]),
            (12, 12, w[0]),
            (16, 16, w[0]),
            (17, 17, w[5]),
            (18, 24, w[6]),
            (25, 26, w[5]),
            (27, 27, w[0]),
        ],
        10: [
            (8, 8, w[0]),
            (9, 9, w[6]),
            (10, 10, w[4]),
            (11, 11, w[0]),
            (15, 15, w[0]),
            (16, 17, w[5]),
            (18, 23, w[3]),
            (24, 26, w[2]),
            (27, 27, w[4]),
            (28, 28, w[0]),
        ],
        11: [
            (7, 7, w[0]),
            (8, 8, w[6]),
            (9, 9, w[5]),
            (10, 10, w[0]),
            (14, 14, w[0]),
            (15, 16, w[5]),
            (17, 24, w[6]),
            (25, 26, w[5]),
            (27, 27, w[0]),
        ],
        12: [
            (7, 7, w[0]),
            (8, 8, w[6]),
            (9, 9, w[4]),
            (10, 10, w[0]),
            (14, 14, w[0]),
            (15, 17, w[4]),
            (18, 23, w[2]),
            (24, 25, w[3]),
            (26, 26, w[0]),
        ],
        13: [
            (6, 6, w[0]),
            (7, 7, w[6]),
            (8, 8, w[5]),
            (9, 9, w[3]),
            (10, 10, w[0]),
            (13, 13, w[0]),
            (14, 16, w[5]),
            (17, 23, w[6]),
            (24, 25, w[4]),
            (26, 26, w[0]),
            (28, 29, w[0]),
        ],
        14: [
            (6, 6, w[0]),
            (7, 9, w[6]),
            (10, 10, w[5]),
            (11, 12, w[0]),
            (13, 15, w[4]),
            (16, 22, w[3]),
            (23, 24, w[2]),
            (25, 25, w[1]),
            (26, 27, w[5]),
            (28, 28, w[4]),
            (29, 29, w[0]),
        ],
        15: [
            (6, 6, w[0]),
            (7, 11, w[6]),
            (12, 15, w[5]),
            (16, 22, w[1]),
            (23, 24, w[3]),
            (25, 27, w[4]),
            (28, 28, w[0]),
        ],
        16: [
            (6, 6, w[0]),
            (7, 11, w[6]),
            (12, 17, w[5]),
            (18, 22, w[4]),
            (23, 25, w[3]),
            (26, 26, w[2]),
            (27, 27, w[0]),
        ],
        17: [
            (7, 7, w[0]),
            (8, 12, w[5]),
            (13, 18, w[4]),
            (19, 23, w[3]),
            (24, 25, w[2]),
            (26, 26, w[0]),
        ],
        18: [
            (8, 8, w[0]),
            (9, 13, w[4]),
            (14, 19, w[3]),
            (20, 23, w[2]),
            (24, 24, w[0]),
        ],
        19: [
            (9, 10, w[0]),
            (11, 15, w[3]),
            (16, 19, w[2]),
            (20, 21, w[1]),
            (22, 23, w[0]),
        ],
    }
    for y, spans in swan_rows.items():
        draw_row_spans(draw, y, spans)

    return img


def draw_tassel_footrest() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    b = ramp("blue")
    d = ramp("wood")
    g = ramp("yellow")
    asp = ramp("asphalt")

    # 1. Soft opaque ground contact shadow under footstool legs and central tassel
    draw_row_spans(draw, 11, [(7, 24, asp[1])])
    draw_row_spans(draw, 12, [(6, 25, asp[0])])
    draw_row_spans(draw, 13, [(6, 7, asp[1]), (8, 23, asp[0]), (24, 25, asp[1])])
    draw_row_spans(draw, 14, [(8, 23, asp[1])])

    # 2. Wooden under-frame apron and four short vertical turned wooden legs
    wood_rows = {
        9: [
            (4, 4, d[0]),
            (5, 5, d[5]),
            (6, 7, d[0]),
            (8, 8, d[3]),
            (23, 23, d[2]),
            (24, 25, d[0]),
            (26, 26, d[3]),
            (27, 27, d[0]),
        ],
        10: [
            (4, 4, d[0]),
            (5, 5, d[6]),
            (6, 8, d[0]),
            (9, 9, d[5]),
            (10, 10, d[3]),
            (11, 11, d[0]),
            (12, 12, d[2]),
            (13, 13, d[1]),
            (18, 19, d[1]),
            (20, 20, d[0]),
            (21, 21, d[4]),
            (22, 22, d[2]),
            (23, 25, d[0]),
            (26, 26, d[4]),
            (27, 27, d[0]),
        ],
        11: [
            (4, 4, d[0]),
            (5, 5, d[3]),
            (6, 6, d[0]),
            (8, 8, d[0]),
            (9, 9, d[2]),
            (10, 10, d[1]),
            (11, 12, d[0]),
            (19, 20, d[0]),
            (21, 21, d[2]),
            (22, 22, d[1]),
            (23, 23, d[0]),
            (25, 25, d[0]),
            (26, 26, d[2]),
            (27, 27, d[0]),
        ],
        12: [
            (5, 5, d[0]),
            (8, 8, d[0]),
            (9, 9, d[6]),
            (10, 10, d[4]),
            (11, 11, d[0]),
            (20, 20, d[0]),
            (21, 21, d[5]),
            (22, 22, d[3]),
            (23, 23, d[0]),
            (26, 26, d[0]),
        ],
        13: [
            (8, 8, d[0]),
            (9, 9, d[4]),
            (10, 10, d[2]),
            (11, 11, d[0]),
            (20, 20, d[0]),
            (21, 21, d[3]),
            (22, 22, d[1]),
            (23, 23, d[0]),
        ],
        14: [(9, 10, d[0]), (21, 22, d[0])],
    }
    for y, spans in wood_rows.items():
        draw_row_spans(draw, y, spans)

    # 3. Plump oval sapphire velvet cushion (3/4 top plane + tufted dimples + front side face)
    velvet_rows = {
        1: [(9, 22, b[0])],
        2: [(6, 8, b[0]), (9, 14, b[5]), (15, 19, b[4]), (20, 22, b[3]), (23, 25, b[0])],
        3: [
            (4, 5, b[0]),
            (6, 7, b[4]),
            (8, 13, b[5]),
            (14, 20, b[4]),
            (21, 24, b[3]),
            (25, 25, b[2]),
            (26, 27, b[0]),
        ],
        4: [
            (3, 3, b[0]),
            (4, 9, b[4]),
            (10, 10, b[1]),
            (11, 11, b[5]),
            (12, 15, b[4]),
            (16, 16, b[1]),
            (17, 17, b[4]),
            (18, 21, b[3]),
            (22, 22, b[1]),
            (23, 23, b[3]),
            (24, 26, b[2]),
            (27, 27, b[1]),
            (28, 28, b[0]),
        ],
        5: [
            (3, 3, b[0]),
            (4, 5, b[3]),
            (6, 12, b[4]),
            (13, 20, b[3]),
            (21, 25, b[2]),
            (26, 27, b[1]),
            (28, 28, b[0]),
        ],
        6: [
            (3, 3, b[0]),
            (4, 5, b[2]),
            (6, 13, b[4]),
            (14, 19, b[3]),
            (20, 24, b[2]),
            (25, 27, b[1]),
            (28, 28, b[0]),
        ],
        7: [
            (3, 3, b[0]),
            (4, 5, b[2]),
            (6, 11, b[3]),
            (12, 21, b[2]),
            (22, 27, b[1]),
            (28, 28, b[0]),
        ],
        8: [
            (4, 6, b[0]),
            (7, 11, b[2]),
            (12, 24, b[1]),
            (25, 27, b[0]),
        ],
        9: [(9, 22, b[0])],
    }
    for y, spans in velvet_rows.items():
        draw_row_spans(draw, y, spans)

    # 4. Single gold tassel hanging straight down from the front center
    tassel_rows = {
        7: [(15, 16, g[0])],
        8: [(14, 14, g[0]), (15, 15, g[5]), (16, 16, g[3]), (17, 17, g[0])],
        9: [(14, 14, g[0]), (15, 15, g[4]), (16, 16, g[2]), (17, 17, g[0])],
        10: [(14, 14, g[0]), (15, 15, g[5]), (16, 16, g[3]), (17, 17, g[0])],
        11: [
            (13, 13, g[0]),
            (14, 14, g[5]),
            (15, 15, g[4]),
            (16, 16, g[3]),
            (17, 17, g[1]),
            (18, 18, g[0]),
        ],
        12: [
            (13, 13, g[0]),
            (14, 14, g[5]),
            (15, 15, g[2]),
            (16, 16, g[4]),
            (17, 17, g[1]),
            (18, 18, g[0]),
        ],
        13: [
            (13, 13, g[0]),
            (14, 14, g[4]),
            (15, 15, g[2]),
            (16, 16, g[3]),
            (17, 17, g[1]),
            (18, 18, g[0]),
        ],
        14: [(14, 17, g[0])],
    }
    for y, spans in tassel_rows.items():
        draw_row_spans(draw, y, spans)

    return img


def validate_sprite(
    sprite_id: str,
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python draw_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgb = build_allowed_rgb()

    sprites = [
        ("fa-royal-sugar-swan-statue", (32, 32), draw_sugar_swan_statue()),
        ("fa-royal-tassel-footrest", (32, 16), draw_tassel_footrest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size, allowed_rgb)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()