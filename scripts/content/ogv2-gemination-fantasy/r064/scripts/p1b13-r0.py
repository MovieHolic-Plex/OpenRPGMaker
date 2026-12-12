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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL_RGB = {name: [hex_to_rgb(h) for h in shades] for name, shades in PALETTE.items()}
VALID_RGB = {rgb for shades in PAL_RGB.values() for rgb in shades}


def col(ramp, idx):
    r, g, b = PAL_RGB[ramp][idx]
    return (r, g, b, 255)


def put(img, x, y, rgba):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def make_ski_jump_fox_statue():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Opaque contact shadow under thick rectangular plinth
    hline(img, 7, 45, 30, col("pavement", 0))
    hline(img, 9, 43, 30, col("ink", 0))
    rect(img, 44, 28, 45, 29, col("pavement", 0))
    put(img, 44, 28, col("ink", 0))
    put(img, 44, 29, col("ink", 0))

    # 1. Thick rectangular ice plinth (3/4 top-down: top plane y=16..21, front face y=22..29)
    rect(img, 8, 17, 43, 21, col("glass", 4))
    rect(img, 9, 17, 24, 20, col("glass", 5))
    rect(img, 25, 17, 37, 20, col("blue", 4))
    rect(img, 38, 17, 42, 20, col("glass", 3))
    hline(img, 10, 18, 17, col("glass", 6))

    # Plinth top plane outlines & front bevel ridge
    hline(img, 9, 42, 16, col("glass", 1))
    vline(img, 8, 17, 21, col("glass", 1))
    vline(img, 43, 17, 21, col("glass", 0))
    hline(img, 9, 27, 21, col("glass", 6))
    hline(img, 10, 15, 21, col("coolwhite", 5))
    hline(img, 28, 38, 21, col("glass", 5))
    hline(img, 39, 42, 21, col("glass", 4))

    # Cast shadow on plinth top under fox and tail join
    rect(img, 13, 17, 29, 20, col("glass", 2))
    rect(img, 15, 18, 27, 19, col("blue", 2))
    rect(img, 33, 18, 41, 20, col("glass", 2))

    # Plinth vertical front face (y=22..26) with chiseled ice facets
    rect(img, 9, 22, 20, 26, col("blue", 3))
    rect(img, 21, 22, 33, 26, col("glass", 3))
    rect(img, 34, 22, 40, 26, col("glass", 2))
    rect(img, 41, 22, 42, 26, col("glass", 1))
    vline(img, 8, 22, 26, col("glass", 1))
    vline(img, 43, 22, 26, col("glass", 0))

    # Diagonal crystalline refraction streaks & vertical block seams
    for dx in range(3):
        put(img, 11 - dx, 22 + dx, col("glass", 5))
        put(img, 12 - dx, 22 + dx, col("glass", 4))
    put(img, 9, 25, col("glass", 4))
    for dx in range(5):
        put(img, 19 - dx, 22 + dx, col("glass", 5))
        put(img, 20 - dx, 22 + dx, col("glass", 4))
    for dx in range(4):
        put(img, 29 - dx, 22 + dx, col("glass", 4))
    vline(img, 23, 23, 26, col("glass", 2))
    vline(img, 35, 22, 26, col("glass", 1))

    # Plinth stepped base molding (y=27..29, x=7..44)
    hline(img, 8, 24, 27, col("glass", 5))
    hline(img, 25, 36, 27, col("glass", 4))
    hline(img, 37, 43, 27, col("glass", 2))
    put(img, 7, 27, col("glass", 1))
    put(img, 44, 27, col("glass", 0))

    hline(img, 8, 21, 28, col("glass", 3))
    hline(img, 22, 35, 28, col("glass", 2))
    hline(img, 36, 43, 28, col("glass", 1))
    put(img, 7, 28, col("glass", 1))
    put(img, 44, 28, col("glass", 0))
    hline(img, 7, 44, 29, col("glass", 0))

    # 2. Far carved ski (upper ski in 3/4 view, y=12..17, x=4..30)
    hline(img, 7, 11, 14, col("glass", 1))
    hline(img, 7, 29, 15, col("glass", 5))
    hline(img, 7, 11, 15, col("glass", 6))
    hline(img, 7, 29, 16, col("blue", 3))
    hline(img, 7, 30, 17, col("glass", 0))
    put(img, 30, 15, col("glass", 1))
    put(img, 30, 16, col("glass", 0))
    # Far ski upturned tip
    put(img, 6, 13, col("glass", 1))
    put(img, 6, 14, col("glass", 6))
    put(img, 6, 15, col("blue", 4))
    put(img, 6, 16, col("glass", 0))
    put(img, 5, 12, col("glass", 1))
    put(img, 5, 13, col("coolwhite", 5))
    put(img, 5, 14, col("glass", 4))
    put(img, 5, 15, col("glass", 0))
    put(img, 4, 12, col("glass", 1))
    put(img, 4, 13, col("glass", 6))
    put(img, 4, 14, col("glass", 0))

    # Far forepaw & far hind foot hints gripping far ski
    put(img, 10, 14, col("glass", 1))
    put(img, 10, 15, col("glass", 5))
    put(img, 11, 14, col("glass", 5))
    put(img, 11, 15, col("blue", 4))
    put(img, 12, 14, col("glass", 4))
    put(img, 12, 15, col("glass", 3))
    put(img, 20, 15, col("glass", 4))
    put(img, 21, 15, col("glass", 3))

    # 3. Near carved ski (lower ski in 3/4 view, y=15..21, x=2..31)
    hline(img, 6, 12, 18, col("glass", 1))
    hline(img, 17, 22, 18, col("glass", 1))
    hline(img, 27, 30, 18, col("glass", 1))
    hline(img, 6, 25, 19, col("glass", 6))
    hline(img, 26, 30, 19, col("glass", 5))
    hline(img, 6, 14, 20, col("blue", 4))
    hline(img, 15, 25, 20, col("blue", 3))
    hline(img, 26, 30, 20, col("glass", 2))
    hline(img, 6, 31, 21, col("glass", 0))
    put(img, 31, 19, col("glass", 1))
    put(img, 31, 20, col("glass", 0))
    # Near ski upturned tip
    put(img, 5, 17, col("glass", 1))
    put(img, 5, 18, col("glass", 6))
    put(img, 5, 19, col("blue", 4))
    put(img, 5, 20, col("glass", 0))
    put(img, 4, 16, col("glass", 1))
    put(img, 4, 17, col("coolwhite", 5))
    put(img, 4, 18, col("glass", 4))
    put(img, 4, 19, col("glass", 0))
    put(img, 3, 15, col("glass", 1))
    put(img, 3, 16, col("coolwhite", 5))
    put(img, 3, 17, col("glass", 4))
    put(img, 3, 18, col("glass", 0))
    put(img, 2, 15, col("glass", 1))
    put(img, 2, 16, col("glass", 6))
    put(img, 2, 17, col("glass", 0))

    # 4. Crouching fox torso & haunches leaning forward (facing left)
    hline(img, 16, 22, 7, col("glass", 1))
    hline(img, 23, 28, 6, col("glass", 1))
    # Top plane of back
    hline(img, 23, 28, 7, col("glass", 6))
    hline(img, 16, 28, 8, col("glass", 6))
    hline(img, 19, 23, 8, col("coolwhite", 5))
    hline(img, 15, 29, 9, col("glass", 5))
    hline(img, 15, 29, 10, col("blue", 4))
    # Side torso & belly tuck
    hline(img, 13, 29, 11, col("blue", 3))
    hline(img, 13, 28, 12, col("glass", 3))
    hline(img, 13, 28, 13, col("glass", 3))
    hline(img, 17, 22, 13, col("glass", 2))
    hline(img, 14, 27, 14, col("glass", 2))
    hline(img, 17, 22, 15, col("glass", 0))
    put(img, 13, 12, col("glass", 1))
    put(img, 13, 13, col("glass", 1))

    # Near foreleg & paw planted on near ski
    vline(img, 13, 14, 16, col("glass", 1))
    vline(img, 14, 12, 16, col("glass", 5))
    vline(img, 15, 12, 16, col("blue", 4))
    vline(img, 16, 13, 16, col("glass", 2))
    vline(img, 17, 14, 16, col("glass", 0))
    put(img, 12, 18, col("glass", 1))
    put(img, 12, 19, col("glass", 0))
    put(img, 13, 17, col("glass", 1))
    put(img, 13, 18, col("glass", 6))
    put(img, 13, 19, col("glass", 5))
    put(img, 14, 17, col("glass", 5))
    put(img, 14, 18, col("blue", 4))
    put(img, 14, 19, col("glass", 3))
    put(img, 15, 17, col("blue", 3))
    put(img, 15, 18, col("glass", 3))
    put(img, 15, 19, col("glass", 2))
    vline(img, 16, 17, 19, col("glass", 0))

    # Near crouched hind haunch, leg & paw planted on near ski
    vline(img, 22, 11, 14, col("glass", 1))
    vline(img, 23, 10, 14, col("glass", 5))
    rect(img, 24, 10, 26, 14, col("blue", 4))
    hline(img, 24, 26, 14, col("blue", 3))
    rect(img, 27, 11, 28, 14, col("glass", 2))
    vline(img, 29, 12, 14, col("glass", 0))
    put(img, 23, 15, col("glass", 1))
    put(img, 23, 16, col("glass", 1))
    put(img, 24, 15, col("glass", 5))
    put(img, 24, 16, col("glass", 5))
    rect(img, 25, 15, 26, 16, col("glass", 3))
    vline(img, 27, 15, 16, col("glass", 0))
    put(img, 22, 18, col("glass", 1))
    put(img, 22, 19, col("glass", 0))
    put(img, 23, 17, col("glass", 1))
    put(img, 23, 18, col("glass", 6))
    put(img, 23, 19, col("glass", 5))
    put(img, 24, 17, col("glass", 5))
    put(img, 24, 18, col("blue", 4))
    put(img, 24, 19, col("glass", 3))
    vline(img, 25, 17, 19, col("glass", 2))
    vline(img, 26, 17, 19, col("glass", 0))

    # 5. Fox head, pointed leaning muzzle & two swept-back ears
    hline(img, 10, 15, 5, col("glass", 1))
    hline(img, 9, 15, 6, col("glass", 6))
    hline(img, 8, 15, 7, col("glass", 5))
    hline(img, 9, 11, 7, col("coolwhite", 5))
    put(img, 7, 7, col("glass", 1))

    # Pointed muzzle
    put(img, 6, 8, col("glass", 1))
    put(img, 7, 8, col("coolwhite", 5))
    put(img, 8, 8, col("glass", 6))
    put(img, 5, 9, col("glass", 0))
    put(img, 6, 9, col("glass", 6))
    put(img, 7, 9, col("glass", 5))
    put(img, 8, 9, col("blue", 4))
    put(img, 5, 10, col("glass", 0))
    put(img, 6, 10, col("glass", 2))
    put(img, 7, 10, col("glass", 3))
    put(img, 8, 10, col("glass", 3))
    hline(img, 6, 9, 11, col("glass", 0))

    # Sculpted eye & angular fox cheek ruff
    put(img, 9, 8, col("glass", 0))
    put(img, 10, 8, col("glass", 0))
    put(img, 11, 8, col("glass", 4))
    hline(img, 12, 15, 8, col("blue", 4))
    put(img, 9, 9, col("glass", 5))
    hline(img, 10, 13, 9, col("glass", 6))
    hline(img, 14, 15, 9, col("glass", 4))
    put(img, 16, 9, col("glass", 2))
    hline(img, 9, 10, 10, col("glass", 3))
    hline(img, 11, 14, 10, col("glass", 4))
    put(img, 15, 10, col("glass", 2))
    put(img, 16, 10, col("glass", 1))
    hline(img, 10, 13, 11, col("glass", 2))
    put(img, 14, 11, col("glass", 3))
    put(img, 15, 11, col("glass", 1))
    hline(img, 10, 14, 12, col("glass", 0))

    # Far ear
    hline(img, 12, 13, 2, col("glass", 1))
    put(img, 11, 3, col("glass", 1))
    put(img, 12, 3, col("glass", 6))
    put(img, 13, 3, col("glass", 4))
    put(img, 14, 3, col("glass", 1))
    put(img, 11, 4, col("glass", 1))
    put(img, 12, 4, col("glass", 5))
    put(img, 13, 4, col("glass", 2))
    put(img, 14, 4, col("glass", 1))
    put(img, 11, 5, col("glass", 4))
    put(img, 12, 5, col("glass", 5))

    # Near ear
    hline(img, 16, 17, 3, col("glass", 0))
    put(img, 15, 4, col("glass", 1))
    put(img, 16, 4, col("coolwhite", 5))
    put(img, 17, 4, col("glass", 5))
    put(img, 18, 4, col("glass", 0))
    put(img, 14, 5, col("glass", 1))
    put(img, 15, 5, col("glass", 6))
    put(img, 16, 5, col("glass", 3))
    put(img, 17, 5, col("glass", 2))
    put(img, 18, 5, col("glass", 0))
    put(img, 14, 6, col("glass", 5))
    put(img, 15, 6, col("blue", 4))
    put(img, 16, 6, col("glass", 2))
    put(img, 17, 6, col("glass", 0))
    put(img, 15, 7, col("blue", 4))
    put(img, 16, 7, col("glass", 1))

    # 6. Sweeping bushy ice tail arching up and joined solidly to plinth top
    hline(img, 33, 37, 4, col("glass", 1))
    hline(img, 31, 32, 5, col("glass", 1))
    hline(img, 33, 37, 5, col("glass", 6))
    hline(img, 34, 35, 5, col("coolwhite", 5))
    put(img, 38, 5, col("glass", 5))
    put(img, 39, 5, col("glass", 1))

    put(img, 29, 6, col("glass", 1))
    put(img, 30, 6, col("glass", 5))
    hline(img, 31, 38, 6, col("glass", 6))
    put(img, 39, 6, col("glass", 4))
    put(img, 40, 6, col("glass", 0))

    put(img, 29, 7, col("glass", 6))
    hline(img, 30, 38, 7, col("glass", 5))
    put(img, 39, 7, col("blue", 4))
    put(img, 40, 7, col("glass", 3))
    put(img, 41, 7, col("glass", 0))

    put(img, 29, 8, col("glass", 5))
    hline(img, 30, 37, 8, col("blue", 4))
    hline(img, 38, 40, 8, col("blue", 3))
    put(img, 41, 8, col("glass", 0))

    put(img, 29, 9, col("blue", 4))
    hline(img, 30, 33, 9, col("blue", 3))
    hline(img, 34, 39, 9, col("blue", 4))
    hline(img, 40, 41, 9, col("glass", 3))
    put(img, 42, 9, col("glass", 0))

    put(img, 29, 10, col("blue", 3))
    hline(img, 30, 32, 10, col("glass", 2))
    hline(img, 33, 34, 10, col("glass", 1))
    hline(img, 35, 38, 10, col("blue", 3))
    hline(img, 39, 41, 10, col("glass", 3))
    put(img, 42, 10, col("glass", 0))

    put(img, 29, 11, col("glass", 2))
    hline(img, 30, 32, 11, col("glass", 0))
    put(img, 35, 11, col("glass", 1))
    hline(img, 36, 39, 11, col("blue", 3))
    hline(img, 40, 41, 11, col("glass", 2))
    put(img, 42, 11, col("glass", 0))

    for ty in (12, 13):
        put(img, 35, ty, col("glass", 1))
        hline(img, 36, 38, ty, col("glass", 4))
        hline(img, 39, 41, ty, col("glass", 2))
        put(img, 42, ty, col("glass", 0))

    put(img, 34, 14, col("glass", 1))
    hline(img, 35, 37, 14, col("glass", 5))
    hline(img, 38, 40, 14, col("glass", 3))
    put(img, 41, 14, col("glass", 2))
    put(img, 42, 14, col("glass", 0))

    put(img, 33, 15, col("glass", 1))
    hline(img, 34, 36, 15, col("glass", 6))
    hline(img, 37, 39, 15, col("glass", 4))
    hline(img, 40, 41, 15, col("glass", 2))
    put(img, 42, 15, col("glass", 0))

    # Structural join of sweeping tail into plinth top plane (y=16..19)
    put(img, 32, 16, col("glass", 1))
    put(img, 33, 16, col("coolwhite", 5))
    hline(img, 34, 35, 16, col("glass", 6))
    hline(img, 36, 38, 16, col("glass", 4))
    hline(img, 39, 41, 16, col("glass", 2))
    put(img, 42, 16, col("glass", 0))

    put(img, 32, 17, col("glass", 1))
    hline(img, 33, 35, 17, col("glass", 5))
    hline(img, 36, 38, 17, col("blue", 3))
    hline(img, 39, 41, 17, col("glass", 2))
    put(img, 42, 17, col("glass", 1))

    put(img, 33, 18, col("glass", 2))
    hline(img, 34, 37, 18, col("glass", 4))
    hline(img, 38, 40, 18, col("glass", 3))
    put(img, 41, 18, col("glass", 2))

    hline(img, 34, 37, 19, col("glass", 3))
    hline(img, 38, 40, 19, col("glass", 2))

    return img


def draw_triangular_loaf(img, x0, x1, y_top, tilt):
    """Draw one 3/4 golden triangular loaf (height 9px) with white icing tip."""
    w = x1 - x0 + 1
    for dy in range(9):
        y = y_top + dy
        if dy <= 6:
            if tilt == "left":
                lx = x0 if dy >= 1 else x0 + 1
                rx = min(x1, x0 + 2 + dy)
            elif tilt == "right":
                rx = x1 if dy >= 1 else x1 - 1
                lx = max(x0, x1 - 2 - dy)
            else:
                cx_l = x0 + (w - 1) // 2
                cx_r = x0 + w // 2
                spread = (dy * (w - 1)) // 10
                if dy >= 5:
                    lx, rx = x0, x1
                else:
                    lx = max(x0, cx_l - spread)
                    rx = min(x1, cx_r + spread)

            for x in range(lx, rx + 1):
                is_left_edge = (x == lx)
                is_right_edge = (x == rx)

                # Determine icing coverage: outer loaves expose bright white icing tips along both edges
                in_icing = False
                if tilt == "left":
                    if dy <= 2 or (dy == 3 and x <= x0 + 3) or (dy == 4 and x <= x0 + 1):
                        in_icing = True
                elif tilt == "right":
                    if dy <= 2 or (dy == 3 and x >= x1 - 3) or (dy == 4 and x >= x1 - 1):
                        in_icing = True
                else:
                    if dy == 0:
                        in_icing = True

                if in_icing:
                    if tilt == "center":
                        c = col("white", 2)
                    elif is_left_edge and tilt == "left":
                        c = col("white", 0)
                    elif is_right_edge and tilt == "right":
                        c = col("coolwhite", 0)
                    elif dy == 0:
                        c = col("white", 0)
                    elif (tilt == "left" and x <= lx + 2 and dy <= 2) or (
                        tilt == "right" and x <= rx - 2 and dy <= 2
                    ):
                        c = col("white", 6)
                    elif is_right_edge or dy >= 3:
                        c = col("white", 3)
                    else:
                        c = col("white", 5)
                else:
                    if is_left_edge:
                        c = col("orange", 0)
                    elif is_right_edge:
                        c = col("floorwood", 0)
                    elif dy == 6:
                        # Front top bevel ridge of triangular loaf
                        c = col("yellow", 5) if x < (lx + rx) // 2 else col("orange", 4)
                    else:
                        mid = (lx + rx) / 2.0
                        if x < mid - 0.5:
                            c = col("yellow", 4) if dy >= 3 else col("orange", 4)
                        elif x <= mid + 0.5:
                            c = col("orange", 4) if (x + dy) % 3 == 0 else col("orange", 3)
                        else:
                            c = col("orange", 2)
                put(img, x, y, c)
        elif dy == 7:
            # Plump baked front face of loaf
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    put(img, x, y, col("floorwood", 0))
                elif x < x0 + w // 2:
                    put(img, x, y, col("orange", 3))
                elif x < x1 - 1:
                    put(img, x, y, col("orange", 2))
                else:
                    put(img, x, y, col("floorwood", 2))
        else:
            # Bottom crust resting on shelf
            hline(img, x0, x1, y, col("floorwood", 0))


def make_spruce_tip_bread_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Opaque contact shadow at base
    hline(img, 3, 28, 45, col("ink", 0))
    put(img, 3, 45, col("pavement", 0))
    put(img, 28, 45, col("pavement", 0))
    hline(img, 5, 26, 46, col("pavement", 0))
    hline(img, 7, 24, 46, col("ink", 0))

    # 1. Dark spruce A-frame rack backboard & widening side posts
    for y in range(7, 42):
        t = (y - 7) / 34.0
        lx = int(round(7 - 5 * t))
        rx = int(round(24 + 5 * t))
        hline(img, lx, rx, y, col("darkwood", 1))
        # Vertical back slats for wooden texture
        for sx in (11, 15, 16, 20):
            if lx + 2 <= sx <= rx - 2:
                put(img, sx, y, col("darkwood", 2))
        # Sloped outer spruce frame posts
        put(img, lx, y, col("darkwood", 0))
        put(img, lx + 1, y, col("darkwood", 4))
        put(img, rx - 1, y, col("darkwood", 2))
        put(img, rx, y, col("darkwood", 0))

    # 2. Rack top wooden cap / top plane (3/4 top-down depth at y=2..7, x=8..23)
    hline(img, 9, 22, 2, col("darkwood", 0))
    rect(img, 9, 3, 22, 5, col("darkwood", 3))
    hline(img, 9, 17, 3, col("darkwood", 5))
    hline(img, 10, 19, 4, col("darkwood", 4))
    hline(img, 9, 17, 6, col("darkwood", 5))
    hline(img, 18, 22, 6, col("darkwood", 4))
    vline(img, 8, 3, 7, col("darkwood", 0))
    vline(img, 23, 3, 7, col("darkwood", 0))
    hline(img, 9, 16, 7, col("darkwood", 2))
    hline(img, 17, 22, 7, col("darkwood", 1))
    hline(img, 8, 23, 8, col("darkwood", 0))

    # 3. Row 1 (top row, width 16px: 2 golden triangular loaves, white icing tips on both edges)
    # Shelf 1 floor & front rail (y=15..18, x=7..24)
    rect(img, 7, 14, 24, 16, col("darkwood", 2))
    draw_triangular_loaf(img, 8, 15, 8, "left")
    draw_triangular_loaf(img, 16, 23, 8, "right")
    # Crisp outer icing tip boost at top row edges
    put(img, 7, 10, col("white", 0))
    put(img, 7, 11, col("white", 5))
    put(img, 7, 12, col("white", 0))
    put(img, 24, 10, col("coolwhite", 0))
    put(img, 24, 11, col("white", 4))
    put(img, 24, 12, col("coolwhite", 0))

    hline(img, 7, 24, 17, col("darkwood", 4))
    hline(img, 18, 23, 17, col("darkwood", 3))
    put(img, 7, 17, col("darkwood", 0))
    put(img, 24, 17, col("darkwood", 0))
    put(img, 9, 17, col("darkwood", 5))
    put(img, 15, 17, col("darkwood", 5))
    hline(img, 7, 24, 18, col("darkwood", 0))

    # 4. Row 2 (middle row, widens to 22px: 3 golden triangular loaves, icing tips along both edges)
    rect(img, 4, 25, 27, 27, col("darkwood", 2))
    draw_triangular_loaf(img, 5, 11, 19, "left")
    draw_triangular_loaf(img, 12, 19, 19, "center")
    draw_triangular_loaf(img, 20, 26, 19, "right")
    # Outer icing tips peeking cleanly past Shelf 1 along both left and right edges
    put(img, 5, 18, col("white", 0))
    put(img, 6, 18, col("white", 6))
    put(img, 4, 20, col("white", 0))
    put(img, 4, 21, col("white", 5))
    put(img, 4, 22, col("white", 0))
    put(img, 25, 18, col("white", 4))
    put(img, 26, 18, col("coolwhite", 0))
    put(img, 27, 20, col("coolwhite", 0))
    put(img, 27, 21, col("white", 3))
    put(img, 27, 22, col("coolwhite", 0))

    hline(img, 4, 27, 28, col("darkwood", 4))
    hline(img, 19, 26, 28, col("darkwood", 3))
    put(img, 4, 28, col("darkwood", 0))
    put(img, 27, 28, col("darkwood", 0))
    put(img, 7, 28, col("darkwood", 5))
    put(img, 14, 28, col("darkwood", 5))
    put(img, 21, 28, col("darkwood", 4))
    hline(img, 4, 27, 29, col("darkwood", 0))

    # 5. Row 3 (bottom row, widens to 28px: 4 golden triangular loaves, icing tips along both edges)
    rect(img, 2, 36, 29, 38, col("darkwood", 2))
    draw_triangular_loaf(img, 2, 8, 30, "left")
    draw_triangular_loaf(img, 9, 15, 30, "center")
    draw_triangular_loaf(img, 16, 22, 30, "center")
    draw_triangular_loaf(img, 23, 29, 30, "right")
    # Outer icing tips peeking cleanly past Shelf 2 along both left and right edges
    put(img, 2, 29, col("white", 0))
    put(img, 3, 29, col("white", 6))
    put(img, 1, 31, col("white", 0))
    put(img, 1, 32, col("white", 5))
    put(img, 1, 33, col("white", 0))
    put(img, 28, 29, col("white", 4))
    put(img, 29, 29, col("coolwhite", 0))
    put(img, 30, 31, col("coolwhite", 0))
    put(img, 30, 32, col("white", 3))
    put(img, 30, 33, col("coolwhite", 0))

    # Bottom dark spruce apron & sturdy rack legs (y=39..45)
    hline(img, 2, 20, 39, col("darkwood", 4))
    hline(img, 21, 29, 39, col("darkwood", 3))
    put(img, 2, 39, col("darkwood", 0))
    put(img, 29, 39, col("darkwood", 0))
    put(img, 5, 39, col("darkwood", 5))
    put(img, 12, 39, col("darkwood", 5))

    hline(img, 3, 18, 40, col("darkwood", 3))
    hline(img, 19, 28, 40, col("darkwood", 2))
    put(img, 2, 40, col("darkwood", 0))
    put(img, 29, 40, col("darkwood", 0))
    hline(img, 2, 29, 41, col("darkwood", 0))

    # Lower stretcher & legs
    hline(img, 7, 24, 42, col("darkwood", 2))
    hline(img, 7, 24, 43, col("darkwood", 0))
    for ly in range(42, 45):
        put(img, 3, ly, col("darkwood", 0))
        put(img, 4, ly, col("darkwood", 4))
        put(img, 5, ly, col("darkwood", 2))
        put(img, 6, ly, col("darkwood", 0))

        put(img, 25, ly, col("darkwood", 0))
        put(img, 26, ly, col("darkwood", 3))
        put(img, 27, ly, col("darkwood", 1))
        put(img, 28, ly, col("darkwood", 0))

    return img


def make_lopsided_ice_cream_cone():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Opaque contact shadow at y=14..15
    hline(img, 4, 11, 14, col("ink", 0))
    hline(img, 5, 10, 15, col("pavement", 0))
    hline(img, 6, 9, 15, col("ink", 0))

    # Upright brown pine cone lower front: TWO broad tiers of dark scales (y=6..14, x=3..12)
    # Tier 1 (upper broad tier of scales, y=6..10)
    # Left scale of Tier 1 (exposed high under lifted left snow rim)
    put(img, 3, 6, col("darkwood", 0))
    put(img, 4, 6, col("darkwood", 2))
    put(img, 5, 6, col("darkwood", 2))

    put(img, 3, 7, col("darkwood", 0))
    put(img, 4, 7, col("wood", 5))
    put(img, 5, 7, col("wood", 4))
    put(img, 6, 7, col("darkwood", 1))
    put(img, 7, 7, col("wood", 4))
    put(img, 8, 7, col("darkwood", 3))

    put(img, 3, 8, col("darkwood", 0))
    put(img, 4, 8, col("wood", 4))
    put(img, 5, 8, col("wood", 3))
    put(img, 6, 8, col("darkwood", 1))
    put(img, 7, 8, col("wood", 4))
    put(img, 8, 8, col("wood", 3))
    put(img, 9, 8, col("darkwood", 3))
    put(img, 10, 8, col("darkwood", 2))

    # Scalloped bottom groove of Tier 1 separating it clearly from Tier 2
    put(img, 3, 9, col("darkwood", 0))
    put(img, 4, 9, col("darkwood", 0))
    put(img, 5, 9, col("darkwood", 0))
    put(img, 6, 9, col("darkwood", 1))
    put(img, 7, 9, col("wood", 3))
    put(img, 8, 9, col("darkwood", 4))
    put(img, 9, 9, col("darkwood", 3))
    put(img, 10, 9, col("darkwood", 3))
    put(img, 11, 9, col("darkwood", 2))
    put(img, 12, 9, col("darkwood", 0))

    # Tier 2 (lower broad tier of dark scales, y=10..13) + Tier 1 center/right dark crevices
    put(img, 3, 10, col("darkwood", 0))
    put(img, 4, 10, col("wood", 4))
    put(img, 5, 10, col("wood", 4))
    put(img, 6, 10, col("darkwood", 0))
    put(img, 7, 10, col("darkwood", 0))
    put(img, 8, 10, col("darkwood", 0))
    put(img, 9, 10, col("darkwood", 0))
    put(img, 10, 10, col("darkwood", 1))
    put(img, 11, 10, col("darkwood", 1))
    put(img, 12, 10, col("darkwood", 0))

    put(img, 3, 11, col("darkwood", 0))
    put(img, 4, 11, col("wood", 3))
    put(img, 5, 11, col("wood", 3))
    put(img, 6, 11, col("darkwood", 4))
    put(img, 7, 11, col("darkwood", 1))
    put(img, 8, 11, col("wood", 3))
    put(img, 9, 11, col("darkwood", 4))
    put(img, 10, 11, col("darkwood", 2))
    put(img, 11, 11, col("darkwood", 0))

    put(img, 4, 12, col("darkwood", 0))
    put(img, 5, 12, col("darkwood", 4))
    put(img, 6, 12, col("darkwood", 3))
    put(img, 7, 12, col("darkwood", 1))
    put(img, 8, 12, col("darkwood", 4))
    put(img, 9, 12, col("darkwood", 3))
    put(img, 10, 12, col("darkwood", 2))
    put(img, 11, 12, col("darkwood", 0))

    put(img, 5, 13, col("darkwood", 0))
    put(img, 6, 13, col("darkwood", 2))
    put(img, 7, 13, col("darkwood", 1))
    put(img, 8, 13, col("darkwood", 2))
    put(img, 9, 13, col("darkwood", 1))
    put(img, 10, 13, col("darkwood", 0))
    hline(img, 6, 9, 14, col("darkwood", 0))

    # Tilted cap of snow (3/4 rounded top dome, lifted on left y=5, drooping right to y=8)
    hline(img, 5, 7, 1, col("white", 0))
    hline(img, 8, 9, 1, col("coolwhite", 0))

    put(img, 3, 2, col("white", 0))
    hline(img, 4, 8, 2, col("white", 6))
    hline(img, 9, 10, 2, col("white", 5))
    put(img, 11, 2, col("coolwhite", 0))

    put(img, 2, 3, col("white", 0))
    hline(img, 3, 7, 3, col("white", 6))
    hline(img, 8, 10, 3, col("white", 5))
    put(img, 11, 3, col("coolwhite", 4))
    put(img, 12, 3, col("coolwhite", 0))

    put(img, 2, 4, col("white", 0))
    hline(img, 3, 8, 4, col("white", 5))
    hline(img, 4, 6, 4, col("white", 6))
    hline(img, 9, 11, 4, col("coolwhite", 4))
    put(img, 12, 4, col("coolwhite", 2))
    put(img, 13, 4, col("coolwhite", 0))

    # Left side snow rim finishes at y=5 while right side tilts downward
    put(img, 2, 5, col("coolwhite", 0))
    hline(img, 3, 4, 5, col("coolwhite", 2))
    put(img, 5, 5, col("coolwhite", 0))
    hline(img, 6, 8, 5, col("white", 5))
    hline(img, 9, 10, 5, col("coolwhite", 4))
    put(img, 11, 5, col("coolwhite", 3))
    put(img, 12, 5, col("coolwhite", 2))
    put(img, 13, 5, col("coolwhite", 0))

    hline(img, 6, 7, 6, col("coolwhite", 0))
    put(img, 8, 6, col("coolwhite", 2))
    hline(img, 9, 10, 6, col("coolwhite", 3))
    put(img, 11, 6, col("coolwhite", 2))
    put(img, 12, 6, col("coolwhite", 1))
    put(img, 13, 6, col("coolwhite", 0))

    hline(img, 8, 9, 7, col("coolwhite", 0))
    put(img, 10, 7, col("coolwhite", 1))
    put(img, 11, 7, col("coolwhite", 2))
    put(img, 12, 7, col("coolwhite", 1))
    put(img, 13, 7, col("coolwhite", 0))

    hline(img, 10, 12, 8, col("coolwhite", 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ski-jump-fox-statue", (48, 32), make_ski_jump_fox_statue()),
        ("fa-spruce-tip-bread-rack", (32, 48), make_spruce_tip_bread_rack()),
        ("fa-lopsided-ice-cream-cone", (16, 16), make_lopsided_ice_cream_cone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()