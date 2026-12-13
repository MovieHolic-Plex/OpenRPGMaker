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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(hx), 255) for hx in shades]
    for name, shades in PALETTE.items()
}

ALLOWED_RGB = {
    hex_to_rgb(hx)
    for shades in PALETTE.values()
    for hx in shades
}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def put_pts(draw, pts, rgba):
    if pts:
        draw.point(pts, fill=rgba)


def clear_pts(img, pts):
    w, h = img.size
    for x, y in pts:
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), (0, 0, 0, 0))


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_wild_cornflower():
    """32x32: Two ragged blue cornflower heads tilt apart on a forked stem,
    their dark cup-shaped bases visible above a tuft of narrow gray leaves."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under basal leaf tuft (opaque dark ramp shades)
    draw.polygon(
        [(8, 28), (12, 27), (19, 27), (23, 28), (22, 29), (19, 30), (12, 30), (9, 29)],
        fill=col("pavement", 0),
    )
    draw.rectangle([12, 28, 19, 29], fill=col("ink", 0))
    put_pts(draw, [(10, 29), (21, 29)], col("soil", 1))
    put_pts(draw, [(11, 28), (20, 28)], col("soil", 2))

    # 2. Rear layer of narrow gray leaves (steel ramp: silvery-gray lanceolate blades)
    # Back-left upright blade
    draw.polygon([(14, 26), (13, 26), (10, 19), (10, 18), (11, 18), (15, 25)], fill=col("steel", 0))
    put_pts(
        draw,
        [(14, 25), (13, 24), (13, 23), (12, 22), (12, 21), (11, 20), (11, 19), (10, 18)],
        col("steel", 3),
    )
    put_pts(draw, [(13, 22), (12, 20), (11, 18), (10, 17)], col("steel", 4))

    # Back-right upright blade
    draw.polygon([(17, 26), (16, 25), (20, 19), (21, 19), (21, 20), (18, 26)], fill=col("steel", 0))
    put_pts(
        draw,
        [(17, 25), (18, 24), (18, 23), (19, 22), (19, 21), (20, 20), (20, 19)],
        col("steel", 2),
    )
    put_pts(draw, [(18, 22), (19, 20), (21, 18)], col("steel", 3))

    # Upper-left wide-arching narrow gray leaf
    draw.polygon(
        [(14, 26), (11, 22), (7, 20), (4, 20), (6, 22), (10, 24), (13, 27)],
        fill=col("steel", 0),
    )
    put_pts(draw, [(13, 25), (12, 24), (11, 23), (10, 22), (9, 21), (8, 21), (7, 20), (6, 20)], col("steel", 4))
    put_pts(draw, [(9, 21), (8, 20), (5, 20), (4, 20)], col("steel", 5))
    put_pts(draw, [(12, 25), (11, 24), (10, 23), (9, 22), (8, 22), (7, 21)], col("steel", 2))

    # Upper-right wide-arching narrow gray leaf
    draw.polygon(
        [(17, 26), (20, 22), (24, 21), (27, 21), (25, 23), (21, 25), (18, 27)],
        fill=col("steel", 0),
    )
    put_pts(draw, [(18, 25), (19, 24), (20, 23), (21, 22), (22, 22), (23, 21), (24, 21), (25, 21)], col("steel", 4))
    put_pts(draw, [(26, 21), (27, 21)], col("steel", 3))
    put_pts(draw, [(19, 25), (20, 24), (21, 23), (22, 23), (23, 22), (24, 22)], col("steel", 2))

    # 3. Forked stem (midori ramp: sage green-gray tough wildflower stem)
    # Main lower stem
    draw.rectangle([14, 20, 17, 27], fill=col("midori", 0))
    draw.line([(15, 20), (15, 27)], fill=col("midori", 4))
    draw.line([(16, 20), (16, 27)], fill=col("midori", 2))
    put_pts(draw, [(15, 20), (15, 21), (15, 22)], col("midori", 5))

    # Left forked branch curving up-left toward left cup base
    draw.polygon([(14, 20), (10, 15), (11, 14), (13, 15), (16, 20)], fill=col("midori", 0))
    put_pts(draw, [(14, 19), (13, 18), (12, 17), (12, 16), (11, 15)], col("midori", 4))
    put_pts(draw, [(13, 18), (12, 17)], col("midori", 5))
    put_pts(draw, [(15, 19), (14, 18), (13, 17), (13, 16), (12, 15)], col("midori", 2))
    # Small gray cauline bract leaf on left stem
    put_pts(draw, [(11, 17), (10, 17), (9, 17)], col("steel", 0))
    put_pts(draw, [(11, 16), (10, 16), (9, 16), (8, 15)], col("steel", 4))

    # Right forked branch curving up-right toward right cup base
    draw.polygon([(15, 20), (19, 16), (21, 15), (22, 16), (17, 20)], fill=col("midori", 0))
    put_pts(draw, [(16, 19), (17, 18), (18, 17), (19, 16), (20, 16)], col("midori", 4))
    put_pts(draw, [(17, 19), (18, 18), (19, 17), (20, 17), (21, 16)], col("midori", 2))
    # Small gray cauline bract leaf on right stem
    put_pts(draw, [(19, 19), (20, 19), (21, 19)], col("steel", 0))
    put_pts(draw, [(20, 18), (21, 18), (22, 18), (23, 17)], col("steel", 3))

    # 4. Foreground tuft of narrow gray leaves arching out in 3/4 view
    # Mid-left sweeping blade
    draw.polygon(
        [(15, 27), (12, 25), (7, 24), (2, 25), (6, 26), (11, 27), (14, 28)],
        fill=col("steel", 0),
    )
    put_pts(draw, [(14, 26), (13, 26), (12, 25), (11, 25), (10, 25), (9, 24), (8, 24), (7, 24), (6, 24), (5, 24), (4, 25)], col("steel", 5))
    put_pts(draw, [(11, 25), (10, 24), (9, 24), (3, 25), (2, 25)], col("steel", 6))
    put_pts(draw, [(13, 27), (12, 26), (11, 26), (10, 26), (9, 25), (8, 25), (7, 25), (6, 25), (5, 25)], col("steel", 3))

    # Mid-right sweeping blade
    draw.polygon(
        [(16, 27), (19, 25), (25, 25), (29, 26), (25, 27), (20, 27), (17, 28)],
        fill=col("steel", 0),
    )
    put_pts(draw, [(17, 26), (18, 26), (19, 25), (20, 25), (21, 25), (22, 25), (23, 25), (24, 25), (25, 25), (26, 25), (27, 26)], col("steel", 4))
    put_pts(draw, [(19, 25), (20, 25), (21, 25), (28, 26), (29, 26)], col("steel", 5))
    put_pts(draw, [(18, 27), (19, 26), (20, 26), (21, 26), (22, 26), (23, 26), (24, 26), (25, 26), (26, 26)], col("steel", 2))

    # Front-left forward-drooping blade
    draw.polygon([(15, 27), (11, 27), (6, 29), (9, 29), (13, 28), (15, 28)], fill=col("steel", 0))
    put_pts(draw, [(14, 27), (13, 27), (12, 27), (11, 28), (10, 28), (9, 28), (8, 28), (7, 29), (6, 29)], col("steel", 5))
    put_pts(draw, [(13, 27), (12, 27)], col("steel", 6))

    # Front-right forward-drooping blade
    draw.polygon([(16, 27), (20, 27), (25, 29), (22, 29), (18, 28), (16, 28)], fill=col("steel", 0))
    put_pts(draw, [(17, 27), (18, 27), (19, 27), (20, 28), (21, 28), (22, 28), (23, 28), (24, 29), (25, 29)], col("steel", 4))
    put_pts(draw, [(18, 27), (19, 27)], col("steel", 5))

    # Center-front short blade curling toward viewer
    draw.polygon([(14, 27), (17, 27), (16, 29), (14, 30), (13, 29)], fill=col("steel", 0))
    put_pts(draw, [(15, 27), (15, 28), (14, 28), (14, 29)], col("steel", 5))
    put_pts(draw, [(15, 27), (14, 28)], col("steel", 6))
    put_pts(draw, [(16, 28), (15, 29)], col("steel", 3))

    # 5. Dark cup-shaped bases (involucres) clearly visible beneath flower heads
    # Left cup-shaped base (tilted up-left at x=7..12, y=10..15)
    draw.polygon(
        [(6, 11), (12, 9), (13, 11), (12, 14), (11, 15), (9, 15), (7, 13)],
        fill=col("midori", 0),
    )
    # Cup shading & scaly phyllary bract checkerboard
    put_pts(draw, [(7, 11), (7, 12), (8, 11), (8, 13), (9, 10)], col("midori", 3))
    put_pts(draw, [(8, 12), (9, 11), (9, 13), (10, 10), (10, 12), (10, 14)], col("midori", 2))
    put_pts(draw, [(9, 12), (10, 11), (10, 13), (11, 10), (11, 12), (11, 14), (12, 11), (12, 13)], col("midori", 1))
    put_pts(draw, [(8, 11), (10, 11), (9, 13), (11, 13), (11, 11)], col("ink", 1))

    # Right cup-shaped base (tilted up-right at x=19..25, y=11..16)
    draw.polygon(
        [(19, 10), (25, 12), (24, 14), (22, 16), (20, 16), (19, 15), (18, 12)],
        fill=col("midori", 0),
    )
    put_pts(draw, [(19, 11), (19, 12), (20, 11), (20, 13), (21, 11)], col("midori", 3))
    put_pts(draw, [(20, 12), (21, 12), (20, 14), (21, 14), (22, 12)], col("midori", 2))
    put_pts(draw, [(21, 13), (22, 13), (23, 12), (23, 14), (24, 13), (21, 15), (22, 15)], col("midori", 1))
    put_pts(draw, [(20, 12), (22, 12), (21, 14), (23, 13)], col("ink", 1))

    # 6. Two ragged blue cornflower heads tilting apart
    # --- LEFT CORNFLOWER HEAD (tilted up-left, x=1..14, y=1..11) ---
    # Base blue[0] ragged silhouette with spiky ray clusters
    draw.polygon(
        [
            (5, 1), (7, 2), (9, 1), (10, 3), (13, 2), (12, 5), (14, 6),
            (12, 8), (11, 10), (9, 9), (8, 11), (6, 10), (4, 11), (4, 9),
            (1, 8), (3, 6), (1, 4), (3, 4), (2, 2), (4, 3),
        ],
        fill=col("blue", 0),
    )
    # Carve sharp ragged transparent V-notches around outer rim
    clear_pts(
        img,
        [
            (8, 1), (11, 2), (14, 4), (13, 8), (10, 10),
            (5, 11), (2, 9), (1, 6), (1, 3), (3, 1),
        ],
    )
    # Mid & shaded blue floret volume
    draw.polygon(
        [(4, 3), (9, 2), (12, 5), (11, 8), (8, 9), (4, 9), (2, 6)],
        fill=col("blue", 2),
    )
    # Lower/right shaded front florets overhanging cup rim
    put_pts(
        draw,
        [
            (11, 6), (12, 6), (11, 7), (11, 8), (10, 8), (10, 9),
            (8, 9), (8, 10), (7, 9), (6, 9), (5, 9), (5, 10), (3, 8),
        ],
        col("blue", 1),
    )
    put_pts(
        draw,
        [(13, 6), (11, 7), (10, 8), (8, 9), (7, 10), (4, 10), (2, 8)],
        col("blue", 3),
    )
    # Top-left & upper bright ragged ray trumpets (3/4 top plane)
    put_pts(
        draw,
        [
            (5, 2), (6, 3), (9, 2), (10, 3), (12, 3), (11, 4),
            (3, 3), (4, 4), (2, 4), (3, 5), (2, 7), (3, 7),
            (5, 8), (7, 8), (9, 7), (10, 6),
        ],
        col("blue", 4),
    )
    put_pts(
        draw,
        [(5, 1), (5, 2), (9, 1), (2, 2), (3, 3), (1, 4), (4, 3), (6, 2)],
        col("blue", 5),
    )
    # Deep dark navy inner disk florets (3/4 tilted elliptical center)
    put_pts(draw, [(6, 5), (7, 5), (8, 5), (6, 6), (7, 6), (8, 6), (7, 7)], col("navy", 1))
    put_pts(draw, [(7, 6), (8, 6)], col("navy", 0))
    put_pts(draw, [(5, 5), (8, 4), (9, 6), (6, 7)], col("navy", 3))
    # Tiny bright anther/pollen specks in center
    put_pts(draw, [(6, 5), (8, 5)], col("navy", 5))
    put_pts(draw, [(7, 5)], col("blue", 5))

    # --- RIGHT CORNFLOWER HEAD (tilted up-right, x=17..30, y=3..13) ---
    draw.polygon(
        [
            (20, 3), (22, 4), (24, 3), (25, 4), (28, 3), (27, 5), (30, 5),
            (28, 7), (30, 9), (28, 9), (29, 11), (26, 11), (26, 12), (24, 11),
            (23, 12), (21, 11), (19, 11), (20, 9), (17, 8), (19, 6), (17, 5), (20, 5),
        ],
        fill=col("blue", 0),
    )
    clear_pts(
        img,
        [
            (23, 3), (26, 3), (29, 4), (30, 7), (30, 10),
            (27, 12), (22, 12), (18, 10), (17, 7), (18, 4),
        ],
    )
    draw.polygon(
        [(20, 5), (24, 4), (28, 6), (28, 9), (25, 10), (20, 10), (19, 7)],
        fill=col("blue", 2),
    )
    # Shaded lower/right front florets overhanging right cup base
    put_pts(
        draw,
        [
            (27, 8), (28, 8), (27, 9), (27, 10), (28, 10), (26, 10), (25, 11),
            (24, 10), (23, 11), (22, 10), (21, 10), (20, 10),
        ],
        col("blue", 1),
    )
    put_pts(
        draw,
        [(29, 9), (28, 11), (25, 11), (23, 11), (19, 10), (29, 6), (27, 7)],
        col("blue", 3),
    )
    # Bright top-left & upper ragged florets catching top-left sun
    put_pts(
        draw,
        [
            (20, 4), (21, 4), (24, 4), (27, 4), (26, 5), (29, 5),
            (18, 5), (19, 6), (18, 8), (19, 8), (21, 9), (23, 9), (25, 9),
        ],
        col("blue", 4),
    )
    put_pts(
        draw,
        [(20, 3), (24, 3), (28, 3), (17, 5), (19, 5), (21, 4), (22, 5)],
        col("blue", 5),
    )
    # Deep navy inner disk center
    put_pts(draw, [(23, 6), (24, 6), (25, 7), (23, 7), (24, 7), (25, 8), (24, 8)], col("navy", 1))
    put_pts(draw, [(24, 7), (25, 7)], col("navy", 0))
    put_pts(draw, [(22, 6), (25, 6), (22, 8), (26, 8)], col("navy", 3))
    put_pts(draw, [(23, 6), (25, 7)], col("navy", 5))
    put_pts(draw, [(24, 6)], col("blue", 5))

    return img


def draw_wild_hollow_reed_fan():
    """32x16: A thick green bamboo cane lies broken across the soil, with a large
    angled hollow mouth in front and a spray of pointed leaves at the far joint."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Earth / soil bed & contact shadow across which the broken cane lies (y=8..14)
    draw.polygon(
        [
            (3, 10), (7, 8), (11, 9), (17, 8), (22, 9), (25, 11),
            (24, 13), (20, 14), (14, 14), (9, 14), (4, 14), (2, 13),
        ],
        fill=col("soil", 0),
    )
    # Lit back soil clods peeking behind cane
    put_pts(draw, [(5, 9), (6, 9), (7, 9), (16, 9), (17, 9), (18, 9)], col("soil", 3))
    put_pts(draw, [(6, 8), (17, 8)], col("soil", 4))
    # Front soil clods & pebbles around contact shadow
    put_pts(
        draw,
        [
            (3, 13), (4, 13), (8, 13), (9, 13), (10, 13),
            (15, 13), (16, 13), (17, 13), (18, 13), (21, 12), (22, 12), (23, 12),
        ],
        col("soil", 2),
    )
    put_pts(
        draw,
        [(3, 12), (9, 13), (11, 13), (16, 12), (17, 12), (22, 11)],
        col("soil", 3),
    )
    put_pts(draw, [(10, 13), (16, 12)], col("soil", 4))
    # Deep contact shadow directly under bamboo culm
    draw.line([(5, 12), (14, 12)], fill=col("soil", 0))
    draw.line([(13, 11), (21, 11)], fill=col("soil", 0))
    put_pts(draw, [(11, 12), (12, 12), (19, 11), (20, 11)], col("soil", 1))

    # 2. Rear spray leaves behind the far joint (foliage ramp)
    # Leaf 1: pointing up-left behind far joint (20,3 -> 16,1)
    draw.polygon([(21, 4), (19, 3), (16, 1), (18, 1), (21, 2)], fill=col("foliage", 0))
    put_pts(draw, [(20, 3), (19, 2), (18, 2), (17, 1), (16, 1)], col("foliage", 4))
    put_pts(draw, [(18, 1), (19, 2)], col("foliage", 5))

    # Leaf 2: sweeping up-right from far joint (22,3 -> 28,1)
    draw.polygon([(21, 4), (24, 1), (28, 1), (26, 3), (23, 4)], fill=col("foliage", 0))
    put_pts(draw, [(22, 3), (23, 2), (24, 2), (25, 1), (26, 1), (27, 1), (28, 1)], col("foliage", 5))
    put_pts(draw, [(24, 1), (25, 1)], col("foliage", 6))
    put_pts(draw, [(23, 3), (24, 3), (25, 2), (26, 2)], col("foliage", 3))

    # 3. Thick green bamboo cane (x=4..23, y=2..12, ~8-9px diameter)
    draw.polygon(
        [
            (9, 4), (15, 2), (21, 2), (23, 3), (23, 8),
            (21, 10), (16, 11), (10, 12), (4, 12), (3, 9), (6, 5),
        ],
        fill=col("foliage", 0),
    )

    # Cylinder longitudinal shading bands (top-left lit 3/4 top plane + shaded lower front wall)
    # Top highlight band (top plane of bamboo culm)
    draw.line([(9, 5), (15, 3), (21, 3)], fill=col("foliage", 5))
    draw.line([(10, 5), (14, 4), (20, 4)], fill=col("foliage", 6))
    # Upper-front green band
    draw.line([(10, 6), (15, 5), (22, 4)], fill=col("foliage", 4))
    draw.line([(11, 7), (16, 6), (22, 5)], fill=col("foliage", 4))
    # Mid-front rich green face
    draw.line([(10, 8), (16, 7), (22, 6)], fill=col("foliage", 3))
    draw.line([(10, 9), (16, 8), (22, 7)], fill=col("foliage", 3))
    # Lower-front & underside core shadow
    draw.line([(9, 10), (16, 9), (22, 8)], fill=col("foliage", 2))
    draw.line([(8, 11), (15, 10), (21, 9)], fill=col("foliage", 1))

    # Mid-cane bamboo nodal joint at x=15..16 (curved ')' to wrap cylinder)
    put_pts(draw, [(15, 3), (16, 4), (16, 5)], col("straw", 4))
    put_pts(draw, [(16, 6), (16, 7), (15, 8)], col("foliage", 5))
    put_pts(draw, [(15, 9), (15, 10)], col("foliage", 2))
    put_pts(draw, [(16, 3), (17, 4), (17, 5), (17, 6), (17, 7), (16, 8), (16, 9)], col("foliage", 1))

    # Far bamboo nodal joint at x=21..22 where leaf spray emerges
    put_pts(draw, [(21, 3), (22, 4), (22, 5)], col("straw", 4))
    put_pts(draw, [(22, 6), (22, 7)], col("foliage", 5))
    put_pts(draw, [(21, 8), (21, 9)], col("foliage", 2))
    put_pts(draw, [(22, 3), (23, 4), (23, 5), (23, 6), (23, 7), (22, 8)], col("foliage", 1))

    # 4. Large angled hollow mouth in front (x=1..11, y=4..12)
    # Oblique bias-cut outer silhouette & jagged front splinters
    draw.polygon(
        [
            (8, 4), (10, 5), (11, 7), (10, 10), (8, 12),
            (3, 12), (2, 10), (1, 9), (3, 8), (4, 6), (6, 5),
        ],
        fill=col("straw", 0),
    )
    # Green outer bark wrapping up to the splintered cut lip
    put_pts(draw, [(8, 4), (9, 4), (6, 5), (3, 12), (4, 12), (5, 12), (6, 12), (7, 12)], col("foliage", 0))
    put_pts(draw, [(7, 5), (8, 5)], col("foliage", 5))
    put_pts(draw, [(7, 11), (8, 11)], col("foliage", 2))

    # Pale woody bamboo wall thickness (straw[2..5]) around the oblique mouth
    draw.polygon(
        [(6, 5), (9, 5), (10, 7), (9, 10), (7, 11), (3, 11), (2, 9), (4, 7)],
        fill=col("straw", 3),
    )
    # Bright top-left & splintered cut rim highlights
    put_pts(
        draw,
        [(6, 5), (7, 5), (8, 5), (5, 6), (4, 7), (3, 8), (2, 9), (9, 6), (10, 7), (10, 8)],
        col("straw", 4),
    )
    put_pts(draw, [(6, 5), (5, 6), (2, 9), (9, 6)], col("straw", 5))
    # Shaded lower cut rim
    put_pts(draw, [(3, 11), (4, 11), (5, 11), (6, 11), (7, 11), (8, 10), (9, 9)], col("straw", 2))

    # Large dark hollow bore cavity looking deep inside the bamboo tube (x=4..9, y=6..10)
    draw.polygon(
        [(6, 6), (8, 6), (9, 7), (9, 9), (7, 10), (4, 10), (4, 8)],
        fill=col("darkwood", 0),
    )
    put_pts(draw, [(6, 6), (7, 6), (8, 6), (8, 7), (9, 7), (9, 8)], col("foliage", 0))
    # Concave inner lower floor of the hollow tube catching faint ambient bounce
    put_pts(draw, [(4, 9), (5, 9), (6, 9), (7, 9), (8, 9)], col("straw", 0))
    put_pts(draw, [(4, 10), (5, 10), (6, 10)], col("straw", 1))

    # 5. Foreground pointed leaves in the spray at the far joint (x=21..30, y=4..14)
    # Leaf 3: long center-right fan blade (22,5 -> 30,5)
    draw.polygon([(22, 5), (25, 4), (30, 5), (26, 7), (22, 6)], fill=col("foliage", 0))
    put_pts(draw, [(23, 5), (24, 4), (25, 4), (26, 4), (27, 5), (28, 5), (29, 5), (30, 5)], col("foliage", 5))
    put_pts(draw, [(24, 5), (25, 5), (26, 5)], col("foliage", 6))
    put_pts(draw, [(23, 6), (24, 6), (25, 6), (26, 6), (27, 6)], col("foliage", 3))

    # Leaf 4: lower-right diagonal pointed fan blade (22,7 -> 30,10)
    draw.polygon([(22, 7), (26, 7), (30, 10), (26, 10), (22, 8)], fill=col("foliage", 0))
    put_pts(draw, [(23, 7), (24, 7), (25, 8), (26, 8), (27, 9), (28, 9), (29, 10), (30, 10)], col("foliage", 5))
    put_pts(draw, [(24, 8), (25, 8)], col("foliage", 6))
    put_pts(draw, [(23, 8), (24, 9), (25, 9), (26, 9), (27, 10)], col("foliage", 3))

    # Leaf 5: front-lower drooping pointed blade (21,8 -> 26,14)
    draw.polygon([(21, 8), (23, 9), (26, 14), (24, 13), (21, 10)], fill=col("foliage", 0))
    put_pts(draw, [(21, 8), (22, 9), (23, 10), (24, 11), (25, 12), (25, 13), (26, 14)], col("foliage", 4))
    put_pts(draw, [(22, 9), (23, 10)], col("foliage", 5))
    put_pts(draw, [(22, 10), (23, 11), (24, 12)], col("foliage", 2))
    # Tiny contact shadow under drooping front leaf tip
    put_pts(draw, [(24, 14), (25, 14)], col("soil", 0))

    return img


def draw_giant_acorn_root():
    """32x32: Two glossy halves of a giant acorn spread apart on the earth
    around a thick cream root that hooks forward into the soil."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Earth / disturbed forest soil base & contact shadow (soil ramp, y=16..30)
    draw.polygon(
        [
            (3, 20), (8, 17), (15, 16), (23, 17), (28, 20), (29, 23),
            (25, 25), (23, 28), (19, 30), (12, 30), (8, 28), (6, 25), (2, 23),
        ],
        fill=col("soil", 0),
    )
    # Mid-brown earth fill across clods
    draw.polygon(
        [
            (4, 21), (9, 18), (22, 18), (27, 21), (24, 24),
            (22, 27), (18, 29), (13, 29), (9, 27), (7, 24),
        ],
        fill=col("soil", 2),
    )
    # Deep contact shadows under both spread acorn halves and under root arch
    draw.polygon([(3, 20), (13, 18), (13, 23), (5, 23)], fill=col("soil", 0))
    draw.polygon([(18, 18), (28, 20), (26, 23), (18, 23)], fill=col("soil", 0))
    draw.rectangle([13, 19, 18, 23], fill=col("soil", 0))
    put_pts(
        draw,
        [(5, 23), (6, 23), (11, 23), (20, 23), (25, 23), (26, 23), (12, 22), (19, 22)],
        col("soil", 1),
    )

    # Textured top-left lit soil clods around perimeter and front root pit
    put_pts(
        draw,
        [
            (7, 24), (8, 24), (9, 25), (10, 25), (11, 25),
            (20, 25), (21, 25), (22, 24), (23, 24),
            (9, 27), (10, 27), (11, 28), (12, 28),
            (19, 28), (20, 28), (21, 27),
        ],
        col("soil", 3),
    )
    put_pts(
        draw,
        [(8, 24), (10, 25), (10, 27), (11, 27), (21, 24), (20, 27)],
        col("soil", 4),
    )
    put_pts(draw, [(10, 24), (11, 27)], col("soil", 5))
    # Dark burrow / entry hole in front soil where the root plunges down (x=12..19, y=25..27)
    draw.rectangle([12, 25, 19, 27], fill=col("soil", 0))
    put_pts(draw, [(11, 26), (20, 26), (13, 28), (18, 28)], col("soil", 1))

    # 2. Rough scaly woody acorn cap (cupule) nestled behind the split hinge (x=10..21, y=2..10)
    # Stubby woody stem nub at top-back
    draw.rectangle([15, 2, 17, 4], fill=col("darkwood", 0))
    put_pts(draw, [(15, 2), (16, 2)], col("wood", 5))
    put_pts(draw, [(16, 3)], col("darkwood", 4))
    # Scaly cap dome
    draw.polygon(
        [(12, 4), (15, 3), (19, 4), (21, 6), (21, 9), (18, 10), (13, 10), (10, 9), (10, 6)],
        fill=col("darkwood", 0),
    )
    draw.polygon(
        [(12, 5), (15, 4), (19, 5), (20, 7), (19, 9), (12, 9), (11, 7)],
        fill=col("darkwood", 3),
    )
    # Cross-hatched oak cupule scale dither (top-left lit, right shaded)
    put_pts(draw, [(12, 5), (14, 4), (16, 5), (11, 7), (13, 6), (15, 7)], col("wood", 5))
    put_pts(draw, [(13, 5), (15, 5), (12, 7), (14, 7), (17, 6)], col("darkwood", 5))
    put_pts(draw, [(17, 5), (19, 6), (16, 7), (18, 7), (20, 7), (14, 8), (16, 8), (18, 8)], col("darkwood", 1))
    put_pts(draw, [(19, 8), (20, 8), (17, 9)], col("darkwood", 2))

    # 3. Left glossy acorn half splayed outward-left (x=1..14, y=6..22, cha ramp)
    draw.polygon(
        [
            (8, 6), (12, 6), (14, 8), (14, 15), (12, 19), (9, 21),
            (5, 22), (2, 21), (1, 20), (2, 18), (2, 13), (4, 9), (6, 7),
        ],
        fill=col("cha", 0),
    )
    # Main warm chestnut body
    draw.polygon(
        [
            (8, 7), (12, 7), (13, 9), (13, 15), (11, 18),
            (8, 20), (5, 21), (2, 20), (3, 17), (3, 13), (5, 9),
        ],
        fill=col("cha", 3),
    )
    # Shaded lower-front belly & underside curving to pointed acorn tip at (1..2, 20..21)
    draw.polygon(
        [(3, 17), (7, 17), (11, 16), (11, 18), (8, 20), (5, 21), (2, 20)],
        fill=col("cha", 2),
    )
    put_pts(
        draw,
        [(4, 20), (5, 21), (6, 21), (7, 20), (8, 20), (9, 19), (10, 18), (2, 20), (3, 20)],
        col("cha", 1),
    )
    # Bright 3/4 top plane of left glossy dome
    draw.polygon(
        [(7, 7), (11, 7), (11, 12), (8, 15), (4, 15), (3, 12), (5, 9)],
        fill=col("cha", 4),
    )
    draw.polygon(
        [(7, 8), (10, 8), (10, 11), (7, 13), (4, 13), (5, 9)],
        fill=col("cha", 5),
    )
    # High-contrast glossy specular shine on top-left curve
    put_pts(draw, [(6, 8), (7, 8), (8, 8), (5, 9), (6, 9), (7, 9), (4, 10), (5, 10), (6, 10), (4, 11)], col("cha", 6))
    put_pts(draw, [(6, 8), (7, 8), (5, 9), (6, 9), (5, 10)], col("cha", 7))
    put_pts(draw, [(6, 9), (5, 9)], col("cream", 6))
    # Pale inner split shell rim facing the central root (x=11..13, y=8..17)
    put_pts(draw, [(12, 8), (13, 9), (13, 10), (13, 11), (13, 12), (13, 13), (12, 14), (12, 15), (11, 16)], col("cedar", 5))
    put_pts(draw, [(12, 9), (12, 10), (12, 11), (12, 12), (12, 13)], col("cedar", 6))
    put_pts(draw, [(11, 8), (11, 9), (11, 10), (11, 11), (11, 12), (11, 13), (11, 14), (11, 15)], col("cha", 2))

    # 4. Right glossy acorn half splayed outward-right (x=17..30, y=6..22, cha ramp)
    draw.polygon(
        [
            (19, 6), (23, 6), (25, 7), (27, 9), (29, 13), (29, 18),
            (30, 20), (29, 21), (26, 22), (22, 21), (19, 19), (17, 15), (17, 8),
        ],
        fill=col("cha", 0),
    )
    # Main warm chestnut body
    draw.polygon(
        [
            (19, 7), (23, 7), (26, 9), (28, 13), (28, 17),
            (29, 20), (26, 21), (23, 20), (20, 18), (18, 15), (18, 9),
        ],
        fill=col("cha", 3),
    )
    # Deeply shaded right & lower-front face (away from top-left light) + pointed apex tip (29..30, 20)
    draw.polygon(
        [(24, 13), (28, 13), (28, 17), (29, 20), (26, 21), (23, 20), (20, 18), (21, 16)],
        fill=col("cha", 2),
    )
    put_pts(
        draw,
        [
            (28, 15), (28, 16), (28, 17), (28, 18), (28, 19), (29, 20),
            (27, 20), (26, 21), (25, 21), (24, 20), (23, 20), (22, 19), (21, 18),
        ],
        col("cha", 1),
    )
    # 3/4 top plane of right glossy dome
    draw.polygon(
        [(20, 7), (24, 7), (26, 10), (26, 13), (23, 15), (20, 14), (20, 9)],
        fill=col("cha", 4),
    )
    draw.polygon(
        [(21, 8), (24, 8), (25, 10), (24, 12), (21, 12)],
        fill=col("cha", 5),
    )
    # Glossy specular highlight on upper-left shoulder of right dome
    put_pts(draw, [(21, 8), (22, 8), (23, 8), (21, 9), (22, 9), (23, 9), (24, 10), (22, 10), (23, 10)], col("cha", 6))
    put_pts(draw, [(22, 8), (21, 9), (22, 9), (23, 9)], col("cha", 7))
    put_pts(draw, [(22, 9), (21, 9)], col("cream", 6))
    # Pale inner split shell rim facing top-left light & central root (x=18..20, y=8..17)
    put_pts(draw, [(19, 8), (18, 9), (18, 10), (18, 11), (18, 12), (18, 13), (19, 14), (19, 15), (20, 16)], col("cedar", 5))
    put_pts(draw, [(19, 9), (19, 10), (19, 11), (19, 12), (19, 13), (18, 10), (18, 11)], col("cedar", 6))
    put_pts(draw, [(20, 8), (20, 9), (20, 10), (20, 11), (20, 12), (20, 13), (20, 14), (20, 15)], col("cha", 2))

    # 5. Thick cream root emerging between halves and hooking forward-down into the soil (cream ramp)
    # Full hooked root silhouette outlined in cream[0] (arches up-left at y=13..18, hooks forward-right & down at y=19..26)
    draw.polygon(
        [
            (14, 9), (17, 9), (18, 11), (18, 14), (17, 17),
            (19, 20), (19, 24), (18, 26), (13, 26), (12, 23),
            (12, 19), (11, 17), (11, 13), (13, 10),
        ],
        fill=col("cream", 0),
    )
    # Interior midtone body of the thick hooked root
    draw.polygon(
        [
            (14, 10), (17, 10), (17, 14), (16, 17), (18, 20),
            (18, 24), (17, 26), (14, 26), (13, 23), (13, 19),
            (12, 17), (12, 13),
        ],
        fill=col("cream", 3),
    )
    # Broad 3/4 top plane of the forward-arching knee of the hook (y=10..18)
    draw.polygon(
        [(14, 11), (16, 11), (16, 15), (15, 18), (12, 17), (12, 13)],
        fill=col("cream", 5),
    )
    # Brightest top-left specular ridge along the upper arch of the hook
    put_pts(
        draw,
        [
            (14, 11), (13, 12), (14, 12), (12, 13), (13, 13), (14, 13),
            (12, 15), (13, 15), (14, 15), (12, 16), (13, 16), (13, 17),
        ],
        col("cream", 6),
    )
    # Left-lit vertical front shaft where root hooks straight downward into soil (y=18..25)
    put_pts(
        draw,
        [(13, 18), (14, 18), (13, 19), (14, 19), (13, 20), (14, 20), (13, 22), (14, 22), (14, 23), (14, 24)],
        col("cream", 4),
    )
    put_pts(draw, [(13, 19), (13, 20), (14, 22)], col("cream", 5))
    # Shaded right & inner-bend underside of the hook (showing cylindrical curvature & downward bend)
    put_pts(
        draw,
        [
            (17, 11), (17, 12), (17, 13), (16, 16), (16, 17),
            (17, 19), (17, 20), (18, 20), (18, 21), (18, 22),
            (18, 23), (18, 24), (17, 25), (16, 26), (17, 26),
        ],
        col("cream", 1),
    )
    put_pts(
        draw,
        [
            (16, 12), (16, 13), (15, 17), (16, 18), (16, 19),
            (17, 21), (17, 22), (17, 23), (17, 24), (15, 26),
        ],
        col("cream", 2),
    )
    # Subtle organic transverse root growth creases across the hook
    put_pts(draw, [(14, 14), (15, 14), (16, 14)], col("cream", 3))
    put_pts(draw, [(14, 18), (15, 18)], col("cream", 3))
    put_pts(draw, [(14, 21), (15, 21), (16, 21)], col("cream", 2))
    put_pts(draw, [(14, 25), (15, 25)], col("cream", 2))

    # Two tiny fine cream lateral rootlets gripping the earth at the base
    put_pts(draw, [(11, 23), (10, 24), (9, 25)], col("cream", 0))
    put_pts(draw, [(12, 23), (11, 24), (10, 25)], col("cream", 4))
    put_pts(draw, [(20, 23), (21, 24)], col("cream", 0))
    put_pts(draw, [(19, 23), (20, 24)], col("cream", 2))

    # Pushed-up front soil crumbs overlapping the very bottom of the plunging root tip
    put_pts(draw, [(13, 26), (14, 27), (15, 27), (16, 27), (17, 27), (18, 26)], col("soil", 0))
    put_pts(draw, [(13, 27), (14, 28), (15, 28)], col("soil", 4))
    put_pts(draw, [(16, 28), (17, 28), (18, 27)], col("soil", 3))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-cornflower", 32, 32, draw_wild_cornflower()),
        ("fa-wild-hollow-reed-fan", 32, 16, draw_wild_hollow_reed_fan()),
        ("fa-giant-acorn-root", 32, 32, draw_giant_acorn_root()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()