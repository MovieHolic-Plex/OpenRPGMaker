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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [(*hex_to_rgb(c), 255) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def put_pixels(img: Image.Image, pixels: list[tuple[int, int, tuple[int, int, int, int]]]) -> None:
    w, h = img.size
    for x, y, col in pixels:
        if not (0 <= x < w and 0 <= y < h):
            raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
        img.putpixel((x, y), col)


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=col)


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_willow_leaf_cradle() -> Image.Image:
    """32x16: A spiky green split chestnut burr holding one glossy brown nut,
    resting inside the long thin curl of a fallen willow leaf with a second narrow leaf behind."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shorthands
    sh0, sh1 = c("ink", 0), c("ink", 1)
    m0, m1, m2, m3, m4 = (c("moss", i) for i in range(5))
    w0, w1, w2, w3, w4, w5, w6 = (c("midori", i) for i in range(7))
    f0, f1, f2, f3, f4, f5, f6 = (c("foliage", i) for i in range(7))
    s1, s3, s4 = c("straw", 1), c("straw", 3), c("straw", 4)
    n0 = c("darkwood", 1)
    n1, n2, n3, n4, n5 = (c("floorwood", i) for i in range(1, 6))
    h2, hl, hi = c("cream", 2), c("cream", 3), c("cream", 6)

    # 1. Ground contact shadow under the leaf cradle and burr (opaque dark tones)
    hspan(draw, 14, 7, 24, sh1)
    hspan(draw, 14, 10, 21, sh0)
    hspan(draw, 15, 8, 23, sh1)
    hspan(draw, 15, 11, 20, sh0)

    # 2. Secondary narrow lance-shaped fallen willow leaf angled behind (left-to-right)
    draw.polygon([(3, 6), (10, 7), (10, 10), (5, 9)], fill=m2)
    draw.polygon([(22, 6), (28, 4), (27, 6), (22, 9)], fill=m2)
    put_pixels(img, [
        # Left visible lance tip & midrib
        (2, 6, m0),
        (3, 6, m1), (3, 7, m0),
        (4, 6, m1), (4, 7, m3), (4, 8, m0),
        (5, 6, m1), (5, 7, m4), (5, 8, m2), (5, 9, m0),
        (6, 7, m1), (6, 8, m4), (6, 9, m2), (6, 10, m0),
        (7, 7, m1), (7, 8, m3), (7, 9, m4), (7, 10, m2),
        (8, 7, m1), (8, 8, m3), (8, 9, m2), (8, 10, m1),
        (9, 7, m1), (9, 8, m3), (9, 9, m2), (9, 10, m1),
        # Right visible tapering tip emerging behind burr
        (22, 6, m1), (22, 7, m3), (22, 8, m2), (22, 9, m0),
        (23, 6, m1), (23, 7, m4), (23, 8, m2), (23, 9, m0),
        (24, 5, m1), (24, 6, m3), (24, 7, m4), (24, 8, m2), (24, 9, m0),
        (25, 5, m1), (25, 6, m4), (25, 7, m2), (25, 8, m0),
        (26, 4, m1), (26, 5, m3), (26, 6, m2), (26, 7, m0),
        (27, 4, m1), (27, 5, m3), (27, 6, m0),
        (28, 4, m1), (28, 5, m0),
        (29, 4, m0),
    ])

    # 3. Primary long thin curling willow leaf cradling the burr across the ground (x=1..30)
    draw.polygon([(3, 9), (10, 11), (21, 11), (29, 5), (27, 11), (21, 14), (9, 14), (4, 12)], fill=w4)
    willow_cradle_px = [
        # Left slender petiole & curving blade
        (1, 10, w1),
        (2, 10, w1), (2, 11, w0),
        (3, 9, w1), (3, 10, w5), (3, 11, w0),
        (4, 9, w1), (4, 10, w6), (4, 11, w3), (4, 12, w0),
        (5, 9, w1), (5, 10, w5), (5, 11, w6), (5, 12, w2), (5, 13, w0),
        (6, 9, w1), (6, 10, w4), (6, 11, w6), (6, 12, w3), (6, 13, w0),
        (7, 10, w1), (7, 11, w5), (7, 12, w6), (7, 13, w2), (7, 14, w0),
        (8, 10, w1), (8, 11, w4), (8, 12, w6), (8, 13, w3), (8, 14, w0),
        (9, 10, w1), (9, 11, w4), (9, 12, w5), (9, 13, w2), (9, 14, w0),
        # Central boat/trough underneath burr (y=11..14)
        (10, 11, w2), (10, 12, w5), (10, 13, w3), (10, 14, w0),
        (11, 11, w2), (11, 12, w5), (11, 13, w3), (11, 14, w0),
        (12, 12, w4), (12, 13, w6), (12, 14, w0),
        (13, 12, w4), (13, 13, w6), (13, 14, w0),
        (14, 12, w4), (14, 13, w6), (14, 14, w0),
        (15, 12, w3), (15, 13, w6), (15, 14, w0),
        (16, 12, w2), (16, 13, w6), (16, 14, w0),
        (17, 12, w2), (17, 13, w5), (17, 14, w0),
        (18, 12, w2), (18, 13, w5), (18, 14, w0),
        (19, 12, w2), (19, 13, w4), (19, 14, w0),
        # Right upward curl of the slender willow leaf
        (20, 11, w2), (20, 12, w5), (20, 13, w3), (20, 14, w0),
        (21, 11, w1), (21, 12, w5), (21, 13, w2), (21, 14, w0),
        (22, 10, w1), (22, 11, w4), (22, 12, w6), (22, 13, w2), (22, 14, w0),
        (23, 10, w1), (23, 11, w5), (23, 12, w6), (23, 13, w2), (23, 14, sh1),
        (24, 9, w1), (24, 10, w5), (24, 11, w6), (24, 12, w3), (24, 13, w0),
        (25, 9, w1), (25, 10, w5), (25, 11, w6), (25, 12, w2), (25, 13, w0),
        (26, 8, w1), (26, 9, w5), (26, 10, w6), (26, 11, w3), (26, 12, w0),
        (27, 7, w1), (27, 8, w5), (27, 9, w6), (27, 10, w2), (27, 11, w0),
        (28, 6, w1), (28, 7, w6), (28, 8, w4), (28, 9, w2), (28, 10, w0),
        (29, 5, w1), (29, 6, w6), (29, 7, w3), (29, 8, w0),
        (30, 5, w1), (30, 6, w0),
    ]
    put_pixels(img, willow_cradle_px)

    # 4. Spiky green chestnut burr dome (3/4 top-down cup split at front-right)
    draw.polygon([(10, 4), (12, 2), (18, 2), (21, 5), (21, 10), (18, 11), (12, 11), (10, 9)], fill=f3)
    draw.polygon([(10, 4), (12, 2), (16, 2), (14, 6), (13, 9), (10, 8)], fill=f4)

    burr_and_nut_px = [
        # Top prickly green spines (staggered with notches)
        (11, 1, f0), (12, 1, f0),
        (14, 1, f0), (15, 1, f0),
        (17, 1, f0), (18, 1, f0),
        (10, 2, f0), (11, 2, f6), (12, 2, f5), (13, 2, f0), (14, 2, f6), (15, 2, f4),
        (16, 2, f0), (17, 2, f5), (18, 2, f3), (19, 2, f0), (20, 2, f0),

        # Upper dome prickles & spines
        (9, 3, f0), (10, 3, f6), (11, 3, f4), (12, 3, f5), (13, 3, f6), (14, 3, f1),
        (15, 3, f4), (16, 3, f5), (17, 3, f3), (18, 3, f2), (19, 3, f4), (20, 3, f4), (21, 3, f0),

        (9, 4, f0), (10, 4, f4), (11, 4, f6), (12, 4, f1), (13, 4, f4), (14, 4, f3),
        (15, 4, s4), (16, 4, f1), (17, 4, s3), (18, 4, f3), (19, 4, f2), (20, 4, f3), (21, 4, f0),

        # Left spiky husk wall + right split husk wall + subtle inner cleft rim
        (9, 5, f0), (10, 5, f5), (11, 5, f1), (12, 5, f4), (13, 5, s4),
        (19, 5, f2), (20, 5, f3), (21, 5, f4), (22, 5, f0),

        (8, 6, f0), (9, 6, f6), (10, 6, f4), (11, 6, f3), (12, 6, f5), (13, 6, s3),
        (19, 6, s3), (20, 6, f2), (21, 6, f3), (22, 6, f0),

        (9, 7, f0), (10, 7, f3), (11, 7, f5), (12, 7, f1), (13, 7, s4),
        (20, 7, s1), (21, 7, f0),

        (9, 8, f0), (10, 8, f4), (11, 8, f1), (12, 8, f3), (13, 8, s3),
        (20, 8, f2), (21, 8, f3), (22, 8, f0),

        (9, 9, f5), (10, 9, f3), (11, 9, f4), (12, 9, f2), (13, 9, s1),
        (19, 9, s1), (20, 9, f2), (21, 9, f1), (22, 9, f0),

        (9, 10, f0), (10, 10, f0), (11, 10, f2), (12, 10, f1), (13, 10, f2),
        (19, 10, f1), (20, 10, f1), (21, 10, f0),

        (11, 11, f0), (12, 11, f0), (13, 11, f0), (14, 11, f0),
        (18, 11, f0), (19, 11, f0), (20, 11, f0),

        # 5. Glossy dark-brown chestnut nestled in the split opening (x=14..19, y=5..11)
        (14, 5, n0), (15, 5, n0), (16, 5, n3), (17, 5, hl), (18, 5, n0),
        (14, 6, n0), (15, 6, hi), (16, 6, n5), (17, 6, n3), (18, 6, n1),
        (14, 7, n4), (15, 7, n5), (16, 7, n3), (17, 7, n2), (18, 7, n1), (19, 7, n0),
        (14, 8, n3), (15, 8, n3), (16, 8, n2), (17, 8, n2), (18, 8, n1), (19, 8, n0),
        (14, 9, n1), (15, 9, n2), (16, 9, h2), (17, 9, hl), (18, 9, n1),
        (14, 10, n0), (15, 10, n1), (16, 10, h2), (17, 10, h2), (18, 10, n0),
        (15, 11, n0), (16, 11, n0), (17, 11, n0),
    ]
    put_pixels(img, burr_and_nut_px)

    return img


def draw_oak_root_balloon() -> Image.Image:
    """32x32: A young oak sapling with broad wavy-lobed oak leaves, woody branching stem,
    and asymmetric pale roots gripping around a round 3D grey boulder at its base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shorthands
    sh0, sh1 = c("ink", 0), c("asphalt", 1)
    r0, r1, r2, r3, r4, r5, r6 = (c("ibushi", i) for i in range(7))
    c0, c1, c2, c3, c4, c5 = (c("cedar", i) for i in range(6))
    f0, f1, f2, f3, f4, f5, f6 = (c("foliage", i) for i in range(7))

    # 1. Ground contact shadow beneath the grey boulder
    hspan(draw, 29, 7, 24, sh1)
    hspan(draw, 29, 10, 21, sh0)
    hspan(draw, 30, 9, 22, sh1)
    hspan(draw, 30, 11, 20, sh0)

    # 2. Grey round boulder in 3/4 top-down view (y=17..29, x=6..25)
    # Visible rounded top plane (y=18..21) lit top-left, spherical shaded front face (y=22..28)
    boulder_rows = [
        (17, 11, 20, [(11, 20, r0)]),
        (18, 9, 22, [(9, 10, r0), (11, 14, r6), (15, 19, r5), (20, 20, r4), (21, 22, r0)]),
        (19, 8, 23, [(8, 8, r0), (9, 14, r6), (15, 19, r5), (20, 22, r4), (23, 23, r0)]),
        (20, 7, 24, [(7, 7, r0), (8, 12, r6), (13, 18, r5), (19, 22, r4), (23, 23, r3), (24, 24, r0)]),
        (21, 6, 25, [(6, 6, r0), (7, 11, r5), (12, 17, r4), (18, 22, r3), (23, 24, r2), (25, 25, r0)]),
        (22, 6, 25, [(6, 6, r0), (7, 10, r4), (11, 17, r3), (18, 22, r2), (23, 24, r1), (25, 25, r0)]),
        (23, 6, 25, [(6, 6, r0), (7, 9, r4), (10, 16, r3), (17, 22, r2), (23, 24, r1), (25, 25, r0)]),
        (24, 6, 25, [(6, 6, r0), (7, 14, r3), (15, 21, r2), (22, 24, r1), (25, 25, r0)]),
        (25, 6, 25, [(6, 6, r0), (7, 15, r2), (16, 24, r1), (25, 25, r0)]),
        (26, 7, 24, [(7, 7, r0), (8, 12, r2), (13, 23, r1), (24, 24, r0)]),
        (27, 8, 23, [(8, 8, r0), (9, 11, r2), (12, 22, r1), (23, 23, r0)]),
        (28, 9, 22, [(9, 10, r0), (11, 20, r1), (21, 22, r0)]),
        (29, 11, 20, [(11, 20, r0)]),
    ]
    for y, _, _, segments in boulder_rows:
        for x0, x1, col in segments:
            hspan(draw, y, x0, x1, col)

    # Subtle rock surface facets and texture
    put_pixels(img, [
        (10, 21, r6), (11, 21, r5),
        (9, 22, r5), (16, 22, r4),
        (18, 21, r2), (19, 22, r1),
        (17, 25, r2), (18, 25, r2),
    ])

    # 3. Woody sapling stem, 3-way branch fork, and asymmetric gripping roots over the boulder
    trunk_and_roots_px = [
        # Sapling trunk & Y-fork twigs (y=9..17)
        (14, 9, c3),
        (12, 10, c4), (13, 10, c3), (14, 10, c0), (15, 10, c4), (16, 10, c1), (17, 10, c3), (18, 10, c1),
        (12, 11, c0), (13, 11, c4), (14, 11, c2), (15, 11, c4), (16, 11, c3), (17, 11, c0),
        (13, 12, c0), (14, 12, c5), (15, 12, c3), (16, 12, c2), (17, 12, c0),
        (13, 13, c0), (14, 13, c4), (15, 13, c2), (16, 13, c0),
        (13, 14, c0), (14, 14, c5), (15, 14, c3), (16, 14, c0),
        (14, 15, c0), (15, 15, c4), (16, 15, c2), (17, 15, c0),
        (14, 16, c0), (15, 16, c5), (16, 16, c3), (17, 16, c0),
        (14, 17, c0), (15, 17, c4), (16, 17, c2), (17, 17, c0),

        # Root collar seated atop boulder top plane (y=18)
        (13, 18, c5), (14, 18, c4), (15, 18, c4), (16, 18, c3), (17, 18, c3), (18, 18, c1),

        # Root 1: Left shoulder hugging root wrapping around left contour of boulder
        (11, 19, c5), (12, 19, c4), (13, 19, c2),
        (9, 20, c5), (10, 20, c4), (11, 20, c2), (12, 20, r3),
        (8, 21, c4), (9, 21, c3), (10, 21, r3),
        (7, 22, c4), (8, 22, c2), (9, 22, r2),
        (6, 23, c0), (7, 23, c4), (8, 23, c1),
        (6, 24, c0), (7, 24, c3), (8, 24, r2),
        (7, 25, c2), (8, 25, r1),
        (7, 26, c1),

        # Root 2: Diagonal center-front clasping root + forked rootlet (breaks symmetry)
        (14, 19, c4), (15, 19, c3), (16, 19, r3),
        (14, 20, c5), (15, 20, c2), (16, 20, r3),
        (13, 21, c5), (14, 21, c3), (15, 21, r2),
        (12, 22, c5), (13, 22, c3), (14, 22, r2),
        (12, 23, c4), (13, 23, c3), (14, 23, c2),
        # Left diagonal root toe
        (11, 24, c4), (12, 24, c2), (13, 24, r2),
        (11, 25, c4), (12, 25, r1),
        (10, 26, c3), (11, 26, c1),
        (10, 27, c2), (11, 27, r1),
        (10, 28, c0),
        # Branched middle rootlet
        (14, 24, c3), (15, 24, r1),
        (14, 25, c3), (15, 25, c1),
        (15, 26, c2),
        (15, 27, c1),

        # Root 3: Right shoulder clasping root + outer gripping toe
        (18, 19, c4), (19, 19, c2),
        (19, 20, c4), (20, 20, c2), (21, 20, r3),
        (20, 21, c4), (21, 21, c2),
        (21, 22, c3), (22, 22, c1),
        (21, 23, c3), (22, 23, c1), (23, 23, c3),
        (21, 24, c3), (22, 24, r1), (24, 24, c2),
        (20, 25, c2), (21, 25, c1), (24, 25, c1),
        (20, 26, c2), (21, 26, r0),
        (20, 27, c1),
    ]
    put_pixels(img, trunk_and_roots_px)

    # 4. Back upper-right small oak leaf peeking behind crown (x=17..22, y=2..7)
    back_leaf_px = [
        (19, 2, f0), (20, 2, f0),
        (18, 3, f0), (19, 3, f4), (20, 3, f3), (21, 3, f0),
        (17, 4, f0), (18, 4, f3), (19, 4, f5), (20, 4, f3), (21, 4, f2), (22, 4, f0),
        (17, 5, f2), (18, 5, f4), (19, 5, f3), (20, 5, f2), (21, 5, f0),
        (18, 6, f3), (19, 6, f2), (20, 6, f0),
        (17, 7, f2), (18, 7, f1),
    ]
    put_pixels(img, back_leaf_px)

    # 5. Leaf 1: Top-center / upper-left broad wavy-lobed oak leaf (x=9..18, y=1..9)
    leaf_top_px = [
        (12, 1, f0), (13, 1, f0),
        (11, 2, f0), (12, 2, f6), (13, 2, f5), (14, 2, f0),
        (11, 3, f1), (12, 3, f5), (13, 3, f6), (14, 3, f4), (15, 3, f0), (16, 3, f0),
        (9, 4, f0), (10, 4, f0), (11, 4, f6), (12, 4, f5), (13, 4, f6), (14, 4, f4), (15, 4, f5), (16, 4, f4), (17, 4, f0),
        (9, 5, f0), (10, 5, f5), (11, 5, f5), (12, 5, f4), (13, 5, f6), (14, 5, f3), (15, 5, f3), (16, 5, f0),
        (10, 6, f0), (11, 6, f1), (12, 6, f5), (13, 6, f4), (14, 6, f6), (15, 6, f4), (16, 6, f4), (17, 6, f3), (18, 6, f0),
        (10, 7, f0), (11, 7, f5), (12, 7, f4), (13, 7, f4), (14, 7, f6), (15, 7, f3), (16, 7, f3), (17, 7, f2), (18, 7, f0),
        (11, 8, f0), (12, 8, f3), (13, 8, f3), (14, 8, f4), (15, 8, f6), (16, 8, f2), (17, 8, f0),
        (13, 9, f0), (15, 9, f5), (16, 9, f0),
    ]
    put_pixels(img, leaf_top_px)

    # 6. Leaf 2: Broad left fanning lobed oak leaf with deep rounded sinuses (x=2..12, y=7..14)
    leaf_left_px = [
        (5, 7, f0), (6, 7, f0), (9, 7, f0), (10, 7, f0),
        (4, 8, f0), (5, 8, f6), (6, 8, f5), (7, 8, f0), (8, 8, f1), (9, 8, f5), (10, 8, f5), (11, 8, f0),
        (2, 9, f0), (3, 9, f0), (4, 9, f5), (5, 9, f5), (6, 9, f4), (7, 9, f5), (8, 9, f4), (9, 9, f4), (10, 9, f4), (11, 9, f3), (12, 9, f0),
        (2, 10, f0), (3, 10, f6), (4, 10, f5), (5, 10, f6), (6, 10, f6), (7, 10, f6), (8, 10, f6), (9, 10, f6), (10, 10, f6), (11, 10, f5),
        (2, 11, f0), (3, 11, f5), (4, 11, f4), (5, 11, f4), (6, 11, f3), (7, 11, f4), (8, 11, f3), (9, 11, f3), (10, 11, f3), (11, 11, f2),
        (3, 12, f0), (4, 12, f0), (5, 12, f4), (6, 12, f3), (7, 12, f1), (8, 12, f0), (9, 12, f3), (10, 12, f2), (11, 12, f0),
        (5, 13, f0), (6, 13, f2), (7, 13, f0), (9, 13, f0), (10, 13, f2), (11, 13, f0),
        (5, 14, f0), (6, 14, f0), (9, 14, f0), (10, 14, f0),
    ]
    put_pixels(img, leaf_left_px)

    # 7. Leaf 3: Broad right fanning lobed oak leaf angled upward-right (x=17..29, y=5..12)
    leaf_right_px = [
        (24, 5, f0), (25, 5, f0),
        (20, 6, f0), (21, 6, f0), (23, 6, f0), (24, 6, f5), (25, 6, f4), (26, 6, f0), (27, 6, f0), (28, 6, f0),
        (19, 7, f0), (20, 7, f5), (21, 7, f4), (22, 7, f1), (23, 7, f4), (24, 7, f4), (25, 7, f3), (26, 7, f1), (27, 7, f4), (28, 7, f4), (29, 7, f0),
        (18, 8, f0), (19, 8, f4), (20, 8, f4), (21, 8, f4), (22, 8, f5), (23, 8, f6), (24, 8, f6), (25, 8, f6), (26, 8, f5), (27, 8, f5), (28, 8, f3), (29, 8, f0),
        (17, 9, c3), (18, 9, f5), (19, 9, f6), (20, 9, f6), (21, 9, f6), (22, 9, f3), (23, 9, f3), (24, 9, f3), (25, 9, f2), (26, 9, f3), (27, 9, f2), (28, 9, f0),
        (19, 10, f3), (20, 10, f3), (21, 10, f2), (22, 10, f2), (23, 10, f1), (24, 10, f2), (25, 10, f2), (26, 10, f2), (27, 10, f0),
        (19, 11, f0), (20, 11, f0), (21, 11, f2), (22, 11, f2), (23, 11, f0), (24, 11, f0), (25, 11, f2), (26, 11, f0),
        (21, 12, f0), (22, 12, f0), (25, 12, f0),
    ]
    put_pixels(img, leaf_right_px)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-willow-leaf-cradle", (32, 16), draw_willow_leaf_cradle()),
        ("fa-wild-oak-root-balloon", (32, 32), draw_oak_root_balloon()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()