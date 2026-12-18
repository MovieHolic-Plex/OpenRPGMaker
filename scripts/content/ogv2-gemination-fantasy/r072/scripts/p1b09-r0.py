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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(col) for col in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def put_many(
    img: Image.Image,
    coords: list[tuple[int, int]],
    col: tuple[int, int, int, int],
) -> None:
    for x, y in coords:
        put(img, x, y, col)


def hline(
    img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]
) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(
    img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: pixel ({x}, {y}) RGB {(r, g, b)} not in palette"
                )


def build_fig_leaf_cheese() -> Image.Image:
    """
    fa-market-fig-leaf-cheese: 32x16 px.
    Thick rectangular white cheese block resting in its opened fig-leaf wrapper,
    with four broad green lobes spread around the square-cut sides.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under front wrapper lobes & cradle
    hline(img, 4, 8, 15, c("ink", 0))
    hline(img, 10, 14, 14, c("ink", 0))
    hline(img, 14, 18, 15, c("ink", 0))
    hline(img, 17, 21, 14, c("ink", 0))
    hline(img, 23, 27, 15, c("ink", 0))
    put_many(img, [(3, 14), (28, 14)], c("pavement", 0))

    # 2. Build the opened fig-leaf wrapper mask with 4 broad lobes around center
    leaf_mask: set[tuple[int, int]] = set()

    def add_span(y: int, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            leaf_mask.add((x, y))

    # Upper-left broad lobe (deep sinus at y=7)
    ul_spans = {
        1: (4, 8),
        2: (3, 9),
        3: (2, 9),
        4: (2, 9),
        5: (2, 9),
        6: (3, 9),
        7: (6, 9),
    }
    for y, (x0, x1) in ul_spans.items():
        add_span(y, x0, x1)

    # Lower-left broad lobe
    ll_spans = {
        8: (3, 9),
        9: (2, 9),
        10: (1, 9),
        11: (1, 9),
        12: (2, 10),
        13: (3, 9),
        14: (4, 7),
    }
    for y, (x0, x1) in ll_spans.items():
        add_span(y, x0, x1)

    # Upper-right broad lobe (deep sinus at y=7)
    ur_spans = {
        1: (23, 27),
        2: (22, 28),
        3: (22, 29),
        4: (22, 29),
        5: (22, 29),
        6: (22, 28),
        7: (22, 25),
    }
    for y, (x0, x1) in ur_spans.items():
        add_span(y, x0, x1)

    # Lower-right broad lobe
    lr_spans = {
        8: (22, 28),
        9: (22, 29),
        10: (22, 30),
        11: (22, 30),
        12: (21, 29),
        13: (22, 28),
        14: (24, 27),
    }
    for y, (x0, x1) in lr_spans.items():
        add_span(y, x0, x1)

    # Center wrapper cradle underneath the cheese block (with top & front sinuses)
    add_span(1, 11, 13)
    add_span(1, 18, 20)
    for y in range(2, 13):
        add_span(y, 9, 22)
    add_span(13, 9, 14)
    add_span(13, 17, 22)

    # Interior fill for leaf wrapper (top-left lighting)
    for x, y in leaf_mask:
        if x < 16:
            col = c("foliage", 4) if y <= 11 else c("foliage", 3)
        else:
            col = c("foliage", 3) if y <= 10 else c("foliage", 2)
        put(img, x, y, col)

    # Lobe volume highlights (lit upper-left swells & curled front leaf rims)
    put_many(
        img,
        [
            (4, 2), (5, 2), (6, 2), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4),
            (3, 9), (4, 9), (5, 9), (2, 10), (3, 10), (4, 10), (2, 11),
            (3, 12), (4, 12), (5, 12), (6, 12),
        ],
        c("foliage", 5),
    )
    put_many(
        img,
        [
            (24, 2), (25, 2), (26, 2), (25, 3), (26, 3), (27, 3),
            (25, 9), (26, 9), (27, 9), (26, 10), (27, 10),
            (24, 12), (25, 12), (26, 12),
        ],
        c("foliage", 4),
    )

    # Deep leaf pocket shadow directly adjacent to the cheese block
    for y in range(3, 12):
        if (8, y) in leaf_mask:
            put(img, 8, y, c("foliage", 2))
        if (23, y) in leaf_mask:
            put(img, 23, y, c("foliage", 1))
        if (24, y) in leaf_mask and y >= 5:
            put(img, 24, y, c("foliage", 2))
    hline(img, 10, 15, 12, c("foliage", 2))
    hline(img, 16, 21, 12, c("foliage", 1))

    # Radiating palmate fig-leaf veins on all four lobes
    put_many(img, [(8, 5), (7, 4), (6, 4), (5, 3)], c("foliage", 6))
    put_many(img, [(4, 3), (6, 3), (5, 5)], c("foliage", 5))

    put_many(img, [(8, 9), (7, 10), (6, 10), (5, 11)], c("foliage", 6))
    put_many(img, [(4, 11), (3, 11), (6, 11), (5, 9)], c("foliage", 5))

    put_many(img, [(23, 5), (24, 4), (25, 4), (26, 3)], c("foliage", 5))
    put_many(img, [(27, 3), (25, 3), (26, 5)], c("foliage", 4))

    put_many(img, [(23, 9), (24, 10), (25, 10), (26, 11)], c("foliage", 5))
    put_many(img, [(27, 11), (28, 11), (25, 11)], c("foliage", 4))

    # Leaf outline using darkest ramp shades
    for x, y in leaf_mask:
        is_edge = any(
            (x + dx, y + dy) not in leaf_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if x < 14 and y <= 4 and (x, y - 1) not in leaf_mask:
                put(img, x, y, c("foliage", 1))
            else:
                put(img, x, y, c("foliage", 0))

    # Small woody-green fig petiole stem at front center base
    put_many(img, [(15, 12), (15, 13)], c("moss", 3))
    put_many(img, [(16, 12), (16, 13), (17, 14)], c("moss", 2))
    put_many(img, [(14, 13), (15, 14), (16, 14), (18, 14)], c("foliage", 0))

    # 3. Thick square-cut rectangular white cheese block (x: 9..22, y: 2..11)
    # Material outline in white[0] / white[1] on lit top-left edge
    draw.rectangle([9, 2, 22, 11], outline=c("white", 0))
    hline(img, 10, 17, 2, c("white", 1))
    vline(img, 9, 3, 6, c("white", 1))

    # Top plane (y: 3..6 -> 40% of cheese height)
    fill_rect(img, 10, 3, 21, 6, c("white", 5))
    hline(img, 10, 18, 3, c("white", 6))
    vline(img, 10, 3, 6, c("white", 6))
    hline(img, 10, 18, 6, c("white", 6))  # Crisp front square-cut ridge highlight
    put_many(img, [(11, 4), (12, 4), (13, 4)], c("white", 6))
    # Subtle creamy curd warmth & tiny artisan brine dimples on top
    put_many(img, [(15, 4), (19, 4), (17, 5)], c("cream", 6))
    put_many(img, [(14, 5), (20, 5)], c("white", 4))

    # Front vertical face (y: 7..10 -> shows slab depth & crumbly cheese texture)
    fill_rect(img, 10, 7, 14, 10, c("white", 4))
    fill_rect(img, 15, 7, 18, 10, c("white", 3))
    fill_rect(img, 19, 7, 21, 10, c("white", 2))

    # Top-left front catchlight & right/bottom shading
    vline(img, 10, 7, 9, c("white", 5))
    hline(img, 10, 14, 10, c("white", 3))
    hline(img, 15, 18, 10, c("white", 2))
    put_many(img, [(20, 10), (21, 9), (21, 10)], c("white", 1))

    # Small natural feta/curd pores on front face
    put(img, 12, 8, c("white", 2))
    put(img, 13, 8, c("white", 5))
    put(img, 16, 9, c("white", 1))
    put(img, 17, 9, c("white", 4))
    put(img, 19, 8, c("white", 1))

    return img


def draw_sheaf_roll(
    img: Image.Image,
    bx: float,
    by: float,
    mx: float,
    my: float,
    tx: float,
    ty: float,
    rm: float,
    seeds: list[tuple[int, int]],
) -> None:
    """
    Rasterizes one plump pointed roll of the golden sheaf loaf with 3/4 front
    crust depth, top-left golden highlight, oven-spring split, and poppy seeds.
    """
    mask: set[tuple[int, int]] = set()
    steps = 18
    for i in range(steps + 1):
        t = i / steps
        omt = 1.0 - t
        px = omt * omt * bx + 2.0 * omt * t * mx + t * t * tx
        py = omt * omt * by + 2.0 * omt * t * my + t * t * ty
        if t < 0.35:
            r = 1.7 + (rm - 1.7) * (t / 0.35)
        else:
            r = rm * (1.0 - 0.78 * ((t - 0.35) / 0.65))
        x_min = int(math.floor(px - r - 1))
        x_max = int(math.ceil(px + r + 1))
        y_min = int(math.floor(py - r - 1))
        y_max = int(math.ceil(py + r + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (x - px) ** 2 + ((y - py) * 1.08) ** 2 <= r * r:
                    mask.add((x, y))

    # Ensure crisp pointed tip pixel
    tip_px = (int(round(tx)), int(round(ty)))
    mask.add(tip_px)

    if not mask:
        return

    outline: set[tuple[int, int]] = set()
    interior: set[tuple[int, int]] = set()
    for x, y in mask:
        if any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        ):
            outline.add((x, y))
        else:
            interior.add((x, y))

    # Group interior columns to shade top dome vs 3/4 lower front face
    cols: dict[int, list[int]] = {}
    for x, y in interior:
        cols.setdefault(x, []).append(y)

    cx = sum(x for x, _ in mask) / len(mask)
    cy = sum(y for _, y in mask) / len(mask)

    for x, ys in cols.items():
        y_top = min(ys)
        y_bot = max(ys)
        span = max(1, y_bot - y_top)
        for y in ys:
            v = (y - y_top) / span if span > 0 else 0.3
            light_bias = ((cx - x) * 0.12) + ((cy - y) * 0.22)
            if y == y_bot and span >= 1:
                col = c("floorwood", 2) if x >= cx else c("floorwood", 3)
            elif v > 0.62 - light_bias * 0.2:
                col = c("floorwood", 3) if x > cx + 0.5 else c("floorwood", 4)
            elif v < 0.35 + light_bias * 0.3 and x <= cx + 1.2:
                col = c("orange", 5)
            else:
                col = c("orange", 4)
            put(img, x, y, col)

    # Pale golden oven-split highlight near base attachment
    split_x = int(round(bx * 0.6 + mx * 0.4))
    split_y = int(round(by * 0.6 + my * 0.4))
    if (split_x, split_y) in interior:
        put(img, split_x, split_y, c("cream", 5))

    # Outline with darkest bread crust ramp shade (softened slightly on top-left)
    for x, y in outline:
        if (x, y) == tip_px:
            put(img, x, y, c("floorwood", 1))
        elif (x, y - 1) not in mask and (x, y + 1) in mask and x <= cx:
            put(img, x, y, c("floorwood", 1))
        else:
            put(img, x, y, c("floorwood", 0))

    # Keep tip interior warm golden right behind the pointed tip
    step_dx = -1 if tx > mx else (1 if tx < mx else 0)
    step_dy = -1 if ty > my else (1 if ty < my else 0)
    behind_tip = (tip_px[0] + step_dx, tip_px[1] + step_dy)
    if behind_tip in mask and behind_tip not in interior:
        put(img, behind_tip[0], behind_tip[1], c("floorwood", 4))

    # Black poppy seeds speckled across the raised golden top dome
    for idx, (sx, sy) in enumerate(seeds):
        if (sx, sy) in interior:
            put(img, sx, sy, c("kuro", 0) if idx % 2 == 0 else c("kuro", 1))
        else:
            # Fallback to nearest interior dome pixel if coordinate hit outline
            best = min(
                interior,
                key=lambda p: (p[0] - sx) ** 2 + (p[1] - sy) ** 2,
                default=None,
            )
            if best is not None:
                put(img, best[0], best[1], c("kuro", 0))


def build_poppy_loaf_sheaf() -> Image.Image:
    """
    fa-market-poppy-loaf-sheaf: 32x16 px.
    A single golden sheaf loaf lies diagonally on a dark board, with plump
    pointed rolls alternating along its sides and black poppy seeds across
    the raised tops.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the dark wooden board
    hline(img, 3, 28, 15, c("ink", 0))
    put_many(img, [(2, 14), (29, 14), (30, 13)], c("pavement", 0))

    # 2. Strict 3/4 top-down dark wooden serving board (x: 1..30, y: 3..14)
    hline(img, 2, 29, 3, c("darkwood", 0))
    hline(img, 2, 29, 14, c("darkwood", 0))
    vline(img, 1, 4, 13, c("darkwood", 0))
    vline(img, 30, 4, 13, c("darkwood", 0))

    # Top plane of board (y: 4..11)
    for y in range(4, 12):
        for x in range(2, 30):
            if x + y * 2 < 28:
                put(img, x, y, c("darkwood", 3))
            else:
                put(img, x, y, c("darkwood", 2))

    # Top-left lit bevel & subtle wood grain streaks
    hline(img, 2, 12, 4, c("darkwood", 5))
    hline(img, 13, 26, 4, c("darkwood", 4))
    vline(img, 2, 5, 10, c("darkwood", 4))
    hline(img, 3, 8, 6, c("darkwood", 4))
    hline(img, 22, 27, 8, c("darkwood", 3))
    hline(img, 4, 10, 10, c("darkwood", 2))
    hline(img, 5, 9, 11, c("darkwood", 1))

    # Small carved hanging hole on exposed top-right corner of board
    put_many(img, [(26, 5), (27, 5)], c("darkwood", 0))
    put_many(img, [(26, 6), (27, 6)], c("ink", 0))
    put_many(img, [(26, 7), (27, 7)], c("darkwood", 4))

    # Front 3/4 edge thickness of the dark board (y: 12..13)
    hline(img, 2, 15, 12, c("darkwood", 3))
    hline(img, 16, 29, 12, c("darkwood", 2))
    hline(img, 2, 25, 13, c("darkwood", 1))
    hline(img, 26, 29, 13, c("darkwood", 0))

    # Cast shadow of the diagonal sheaf loaf onto the dark board surface
    for i in range(22):
        sx = 6 + i
        sy = int(round(5.0 + i * 0.34))
        hline(img, sx - 1, sx + 2, min(12, sy + 2), c("darkwood", 1))
        hline(img, sx, sx + 2, min(13, sy + 3), c("darkwood", 0))

    # 3. Central diagonal golden dough stem (underneath overlapping rolls)
    for i in range(20):
        t = i / 19.0
        sx = int(round(6.0 + t * 19.0))
        sy = int(round(3.5 + t * 6.2))
        fill_rect(img, sx - 1, sy - 1, sx + 1, sy + 1, c("floorwood", 3))
        put(img, sx, sy - 1, c("orange", 4))

    # 4. Plump pointed rolls alternating along the diagonal sheaf spine
    # Drawn in strict 3/4 back-to-front depth order:
    # Tail heel roll (pointing upper-left)
    draw_sheaf_roll(
        img,
        bx=8.2, by=4.2, mx=5.8, my=2.8, tx=3.0, ty=2.0, rm=2.15,
        seeds=[(6, 2), (7, 3)],
    )

    # Upper-side alternating pointed rolls (back to front)
    draw_sheaf_roll(
        img,
        bx=8.6, by=4.2, mx=10.8, my=2.3, tx=13.0, ty=1.0, rm=2.2,
        seeds=[(10, 2), (11, 3)],
    )
    draw_sheaf_roll(
        img,
        bx=13.8, by=5.8, mx=16.2, my=3.6, tx=19.0, ty=2.0, rm=2.25,
        seeds=[(15, 3), (17, 4)],
    )
    draw_sheaf_roll(
        img,
        bx=19.0, by=7.5, mx=21.6, my=5.4, tx=25.0, ty=4.0, rm=2.25,
        seeds=[(21, 5), (22, 6)],
    )

    # Lower-side alternating pointed rolls (closer to viewer in 3/4 view)
    draw_sheaf_roll(
        img,
        bx=9.5, by=4.5, mx=8.3, my=6.6, tx=6.0, ty=8.0, rm=2.25,
        seeds=[(8, 5), (9, 6)],
    )
    draw_sheaf_roll(
        img,
        bx=14.6, by=6.2, mx=13.5, my=8.4, tx=11.0, ty=10.0, rm=2.25,
        seeds=[(13, 7), (14, 8)],
    )
    draw_sheaf_roll(
        img,
        bx=19.8, by=8.0, mx=18.8, my=10.1, tx=16.0, ty=11.0, rm=2.25,
        seeds=[(18, 9), (20, 9)],
    )

    # Plump pointed terminal sheaf tip roll at front-right
    draw_sheaf_roll(
        img,
        bx=22.4, by=8.6, mx=25.2, my=9.4, tx=28.0, ty=10.0, rm=2.3,
        seeds=[(24, 8), (26, 9)],
    )

    return img


def draw_whole_grapefruit(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> set[tuple[int, int]]:
    """
    Draws a plump whole yellow grapefruit in 3/4 top-down view with top-left
    lighting, oil-gland rind texture, warm blush, and a green stem calyx.
    """
    mask: set[tuple[int, int]] = set()
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                mask.add((x, y))

    lx, ly = -0.42, -0.45
    for x, y in mask:
        is_edge = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        if is_edge:
            if nx < -0.1 and ny < -0.1:
                put(img, x, y, c("yellow", 1))
            else:
                put(img, x, y, c("yellow", 0))
            continue

        dist_light = math.hypot(nx - lx, ny - ly)
        if dist_light < 0.27:
            col = c("yellow", 5)
        elif dist_light < 0.68:
            col = c("yellow", 4)
        elif dist_light < 1.02:
            col = c("yellow", 3)
        elif dist_light < 1.30:
            # Subtle warm wood-bounce light at the very bottom rim
            if ny > 0.72 and abs(nx) < 0.35:
                col = c("yellow", 2)
            else:
                col = c("yellow", 2)
        else:
            col = c("yellow", 1)

        # Subtle citrus rind pore dimpling & warm golden-orange grapefruit blush
        if col == c("yellow", 4) and (x * 3 + y * 5) % 11 == 0 and dist_light > 0.42:
            col = c("yellow", 3)
        elif col == c("yellow", 3) and (x * 7 + y * 3) % 9 == 0 and ny > 0.05:
            col = c("orange", 4)
        elif col == c("yellow", 2) and (x + y) % 5 == 0 and nx < 0.45:
            col = c("orange", 3)

        put(img, x, y, col)

    # Top citrus stem button (calyx) nestled in upper 3/4 crown dimple
    sx = int(round(cx))
    sy = int(round(cy - ry * 0.62))
    put(img, sx - 1, sy + 1, c("yellow", 2))
    put(img, sx, sy + 1, c("foliage", 2))
    put(img, sx + 1, sy + 1, c("yellow", 2))
    put(img, sx, sy, c("foliage", 5))
    put(img, sx + 1, sy, c("foliage", 3))
    put(img, sx - 1, sy, c("foliage", 4))

    return mask


def draw_curved_runner(
    img: Image.Image,
    points: list[tuple[float, float, float]],
    lit_top: tuple[int, int, int, int],
    mid_col: tuple[int, int, int, int],
    shade_col: tuple[int, int, int, int],
    outline_col: tuple[int, int, int, int],
) -> set[tuple[int, int]]:
    """
    Rasterizes a sturdy curved wooden sled runner along (x, y, radius) control
    samples with material-colored outline and top-left wood bevel lighting.
    """
    mask: set[tuple[int, int]] = set()
    for i in range(len(points) - 1):
        x0, y0, r0 = points[i]
        x1, y1, r1 = points[i + 1]
        steps = max(4, int(math.ceil(math.hypot(x1 - x0, y1 - y0) * 3)))
        for s in range(steps + 1):
            t = s / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pr = r0 + (r1 - r0) * t
            for y in range(int(math.floor(py - pr - 1)), int(math.ceil(py + pr + 1)) + 1):
                for x in range(int(math.floor(px - pr - 1)), int(math.ceil(px + pr + 1)) + 1):
                    if (x - px) ** 2 + (y - py) ** 2 <= pr * pr:
                        mask.add((x, y))

    for x, y in mask:
        up_out = (x, y - 1) not in mask
        dn_out = (x, y + 1) not in mask
        lt_out = (x - 1, y) not in mask
        rt_out = (x + 1, y) not in mask
        if up_out or dn_out or lt_out or rt_out:
            put(img, x, y, outline_col)
        else:
            if (x, y - 2) not in mask or (x - 2, y) not in mask:
                put(img, x, y, lit_top)
            elif (x, y + 2) not in mask or (x + 2, y) not in mask:
                put(img, x, y, shade_col)
            else:
                put(img, x, y, mid_col)

    return mask


def build_pink_grapefruit_sled() -> Image.Image:
    """
    fa-market-pink-grapefruit-sled: 48x32 px.
    Two whole yellow grapefruits cradle a pink cut half on a low wooden sled,
    with both curved runners projecting past the fruit.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under both runners
    hline(img, 4, 38, 21, c("pavement", 0))
    hline(img, 3, 41, 30, c("ink", 0))
    hline(img, 8, 36, 31, c("pavement", 0))
    put_many(img, [(2, 29), (42, 29), (43, 28)], c("pavement", 0))

    # 2. Far (back) wooden curved runner: projects past left heel & right front
    far_runner_pts = [
        (2.5, 17.2, 1.15),
        (4.5, 19.0, 1.35),
        (35.0, 19.0, 1.35),
        (37.5, 18.2, 1.35),
        (39.8, 16.2, 1.35),
        (41.4, 13.4, 1.30),
        (42.0, 10.2, 1.25),
        (40.8, 8.3, 1.15),
        (39.4, 8.6, 1.00),
    ]
    draw_curved_runner(
        img,
        far_runner_pts,
        lit_top=c("cedar", 4),
        mid_col=c("wood", 4),
        shade_col=c("wood", 2),
        outline_col=c("wood", 0),
    )

    # Wooden front cross-strut tying the deck nose to the far runner neck
    put_many(img, [(36, 17), (37, 17), (37, 18)], c("wood", 3))
    put_many(img, [(36, 16), (38, 17)], c("wood", 0))

    # 3. Low slatted wooden sled deck (top plane y: 15..22, front edge y: 23..24)
    # Outline of deck bed
    hline(img, 5, 35, 14, c("wood", 0))
    hline(img, 4, 37, 24, c("wood", 0))
    for y in range(15, 24):
        x_left = 4 if y >= 18 else 5
        x_right = 37 if y >= 18 else 36
        put(img, x_left - 1, y, c("wood", 0))
        put(img, x_right + 1, y, c("wood", 0))

    # Three horizontal wooden deck slats with plank seams
    plank_rows = [
        (15, 5, 36, c("cedar", 5), c("cedar", 4)),
        (16, 5, 36, c("cedar", 4), c("wood", 5)),
        (17, 5, 36, c("wood", 2), c("wood", 1)),  # slat seam 1
        (18, 4, 37, c("cedar", 5), c("cedar", 4)),
        (19, 4, 37, c("wood", 6), c("wood", 5)),
        (20, 4, 37, c("wood", 2), c("wood", 1)),  # slat seam 2
        (21, 4, 37, c("cedar", 5), c("cedar", 4)),
        (22, 4, 37, c("wood", 6), c("wood", 5)),
    ]
    for y, x0, x1, col_l, col_r in plank_rows:
        for x in range(x0, x1 + 1):
            col = col_l if x < 22 else col_r
            if y in (16, 19, 22) and (x * 5 + y * 3) % 9 == 0:
                col = c("wood", 4)
            put(img, x, y, col)

    # Front vertical edge of sled deck (y: 23)
    hline(img, 4, 21, 23, c("wood", 4))
    hline(img, 22, 37, 23, c("wood", 3))
    put_many(img, [(4, 21), (4, 18), (5, 15)], c("cedar", 6))

    # Steel corner rivet bolts on cross-battens
    for bx in (6, 34):
        for by in (16, 19, 22):
            put(img, bx, by, c("steel", 4))
            put(img, bx + 1, by, c("steel", 2))

    # Cast shadows on the wooden slats where the three grapefruits rest
    fill_rect(img, 7, 16, 18, 19, c("wood", 2))
    fill_rect(img, 22, 15, 33, 18, c("wood", 2))
    fill_rect(img, 14, 19, 26, 22, c("wood", 1))
    hline(img, 15, 25, 23, c("wood", 2))

    # 4. Low stanchion blocks & recessed under-sled gap (y: 25..26)
    hline(img, 6, 35, 25, c("ink", 0))
    hline(img, 6, 35, 26, c("pavement", 0))
    for sx0 in (7, 19, 31):
        vline(img, sx0, 25, 26, c("wood", 0))
        vline(img, sx0 + 1, 25, 26, c("wood", 4))
        vline(img, sx0 + 2, 25, 26, c("wood", 3))
        vline(img, sx0 + 3, 25, 26, c("wood", 0))

    # 5. Near (front) wooden curved runner: projects past left heel & right front
    near_runner_pts = [
        (1.8, 25.5, 1.15),
        (4.0, 28.0, 1.45),
        (37.5, 28.0, 1.45),
        (40.2, 27.0, 1.45),
        (42.6, 24.8, 1.40),
        (44.4, 21.6, 1.35),
        (45.3, 17.8, 1.30),
        (44.6, 15.0, 1.20),
        (43.0, 14.8, 1.05),
    ]
    draw_curved_runner(
        img,
        near_runner_pts,
        lit_top=c("cedar", 5),
        mid_col=c("wood", 5),
        shade_col=c("wood", 3),
        outline_col=c("wood", 0),
    )

    # Re-darken under-stanchion joints on top edge of near runner
    for sx0 in (7, 19, 31):
        hline(img, sx0 + 1, sx0 + 2, 27, c("wood", 2))

    # 6. Two whole yellow grapefruits on the sled deck (left & right)
    left_mask = draw_whole_grapefruit(img, cx=12.0, cy=11.5, rx=7.2, ry=6.5)
    right_mask = draw_whole_grapefruit(img, cx=28.0, cy=10.5, rx=7.2, ry=6.5)

    # Soft occlusion shadow on both whole grapefruits cradling the pink cut half
    for y in range(10, 19):
        for x in range(12, 29):
            dx = (x - 20.0) / 8.0
            dy = (y - 16.0) / 6.8
            if dx * dx + dy * dy <= 1.0:
                if (x, y) in left_mask:
                    put(img, x, y, c("yellow", 1))
                if (x, y) in right_mask:
                    put(img, x, y, c("yellow", 0) if x > 23 else c("yellow", 1))

    # 7. Cradled pink cut half grapefruit (x: 13..27, y: 10..22)
    # 7a. Lower hemispherical yellow rind bowl (3/4 front face, y: 14..22)
    bowl_mask: set[tuple[int, int]] = set()
    for y in range(13, 23):
        for x in range(13, 28):
            nx = (x - 20.0) / 7.3
            ny = (y - 15.2) / 7.1
            if y >= 14 and nx * nx + ny * ny <= 1.0:
                bowl_mask.add((x, y))

    for x, y in bowl_mask:
        is_edge = any(
            (x + dx, y + dy) not in bowl_mask
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge and y >= 15:
            put(img, x, y, c("yellow", 0) if x >= 17 else c("yellow", 1))
        else:
            if x <= 16:
                col = c("yellow", 4)
            elif x <= 20:
                col = c("yellow", 3) if y < 21 else c("yellow", 2)
            elif x <= 23:
                col = c("yellow", 2)
            else:
                col = c("yellow", 1)
            if col == c("yellow", 3) and (x + y) % 4 == 0:
                col = c("orange", 4)
            put(img, x, y, col)

    # 7b. Tilted top cut face showing white pith rim, center star, & ruby-pink wedges
    # Row y=10: back yellow peel rim
    hline(img, 17, 20, 10, c("yellow", 1))
    hline(img, 21, 23, 10, c("yellow", 0))

    # Row y=11: back white pith arc inside thin peel
    put(img, 15, 11, c("yellow", 1))
    hline(img, 16, 20, 11, c("white", 5))
    hline(img, 21, 24, 11, c("white", 4))
    put(img, 25, 11, c("yellow", 0))

    # Row y=12: upper ruby-pink segments separated by central pith spoke
    put(img, 14, 12, c("yellow", 1))
    put(img, 15, 12, c("white", 6))
    put_many(img, [(16, 12), (17, 12)], c("pink", 4))
    put_many(img, [(18, 12), (19, 12)], c("red", 3))
    put(img, 20, 12, c("pink", 5))  # top radial membrane
    put_many(img, [(21, 12), (22, 12)], c("red", 3))
    put_many(img, [(23, 12), (24, 12)], c("pink", 2))
    put(img, 25, 12, c("white", 4))
    put(img, 26, 12, c("yellow", 0))

    # Row y=13: upper-mid wedges + diagonal spokes + white pith core
    put(img, 13, 13, c("yellow", 1))
    put(img, 14, 13, c("white", 6))
    put(img, 15, 13, c("pink", 4))
    put_many(img, [(16, 13), (17, 13)], c("red", 4))
    put(img, 18, 13, c("pink", 5))  # upper-left radial membrane
    put(img, 19, 13, c("pink", 3))
    put(img, 20, 13, c("white", 6))  # central pith core
    put(img, 21, 13, c("red", 3))
    put(img, 22, 13, c("pink", 5))  # upper-right radial membrane
    put_many(img, [(23, 13), (24, 13)], c("red", 3))
    put(img, 25, 13, c("pink", 2))
    put(img, 26, 13, c("white", 4))
    put(img, 27, 13, c("yellow", 0))

    # Row y=14: equatorial wedges + horizontal membranes + bright core
    put(img, 13, 14, c("yellow", 1))
    put(img, 14, 14, c("white", 6))
    put_many(img, [(15, 14), (16, 14)], c("pink", 5))  # left membrane
    put(img, 17, 14, c("pink", 4))  # juicy highlight glint
    put(img, 18, 14, c("red", 3))
    put(img, 19, 14, c("pink", 5))
    put(img, 20, 14, c("white", 6))  # central pith core
    put(img, 21, 14, c("pink", 5))
    put(img, 22, 14, c("red", 4))
    put(img, 23, 14, c("pink", 3))
    put_many(img, [(24, 14), (25, 14)], c("pink", 5))  # right membrane
    put(img, 26, 14, c("white", 5))
    put(img, 27, 14, c("yellow", 0))

    # Row y=15: front ruby-pink wedges + lower radial membranes
    put(img, 14, 15, c("yellow", 3))
    put(img, 15, 15, c("white", 6))
    put(img, 16, 15, c("red", 4))
    put(img, 17, 15, c("pink", 3))
    put(img, 18, 15, c("pink", 5))  # lower-left membrane
    put(img, 19, 15, c("red", 4))
    put(img, 20, 15, c("white", 5))  # front central membrane
    put(img, 21, 15, c("red", 3))
    put(img, 22, 15, c("pink", 5))  # lower-right membrane
    put(img, 23, 15, c("pink", 2))
    put(img, 24, 15, c("red", 3))
    put(img, 25, 15, c("white", 5))
    put(img, 26, 15, c("yellow", 2))

    # Row y=16: crisp front white pith rim
    put(img, 15, 16, c("yellow", 4))
    hline(img, 16, 21, 16, c("white", 6))
    hline(img, 22, 24, 16, c("white", 5))
    put(img, 25, 16, c("yellow", 2))

    # Row y=17: sunlit yellow peel lip right below the white pith cut face
    hline(img, 16, 19, 17, c("yellow", 5))
    hline(img, 20, 22, 17, c("yellow", 4))
    hline(img, 23, 24, 17, c("yellow", 3))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-market-fig-leaf-cheese", (32, 16), build_fig_leaf_cheese()),
        ("fa-market-poppy-loaf-sheaf", (32, 16), build_poppy_loaf_sheaf()),
        ("fa-market-pink-grapefruit-sled", (48, 32), build_pink_grapefruit_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()