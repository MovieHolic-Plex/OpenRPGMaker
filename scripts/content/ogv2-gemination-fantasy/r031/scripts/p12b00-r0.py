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


PALETTE = {
    ramp: [hex_to_rgba(code) for code in codes]
    for ramp, codes in PALETTE_HEX.items()
}

ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def put_pixels(img: Image.Image, coords: list[tuple[int, int]], rgba: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        img.putpixel((x, y), rgba)


def draw_knights_gauntlet_pair() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    s0 = col("steel", 0)
    s1 = col("steel", 1)
    s2 = col("steel", 2)
    s3 = col("steel", 3)
    s4 = col("steel", 4)
    s5 = col("steel", 5)
    s6 = col("steel", 6)
    cw4 = col("coolwhite", 4)
    cw5 = col("coolwhite", 5)
    ltr1 = col("wood", 1)
    ltr2 = col("wood", 2)
    shd = col("asphalt", 0)

    # 1. Ground contact shadows under resting cuffs, fingertips, and thumbs
    put_pixels(img, [
        # Left gauntlet contact shadow
        (14, 6), (12, 7), (13, 7),
        (2, 12),
        (5, 14), (8, 14), (6, 15), (7, 15),
        (11, 13), (14, 13), (12, 14), (13, 14),
        # Right gauntlet contact shadow
        (17, 6), (18, 7), (19, 7),
        (29, 12), (31, 12),
        (23, 14), (26, 14), (24, 15), (25, 15),
        (17, 13), (20, 13), (18, 14), (19, 14),
    ], shd)

    # 2. Base volumes for flared cuffs and domed metacarpal back-of-hand plates
    draw.rectangle([10, 1, 13, 5], fill=s4)
    draw.polygon([(6, 4), (9, 4), (10, 8), (6, 8)], fill=s4)

    draw.rectangle([18, 1, 21, 5], fill=s4)
    draw.polygon([(22, 4), (25, 4), (25, 8), (21, 8)], fill=s4)

    # 3. Left Gauntlet: Flared cuff & wrist lames (3/4 top-down, top-left lit, dark leather inner rim)
    draw.line([(10, 0), (12, 0)], fill=s1)
    put_pixels(img, [(13, 0)], s0)
    put_pixels(img, [(9, 1), (9, 2), (7, 3), (8, 3), (11, 6), (13, 5)], s1)
    draw.line([(14, 1), (14, 5)], fill=s0)
    put_pixels(img, [(12, 6), (13, 6), (11, 7)], s0)
    # Cuff top plane highlight & rolled collar band
    put_pixels(img, [(10, 1)], cw4)
    put_pixels(img, [(11, 1)], cw5)
    put_pixels(img, [(12, 1), (10, 2), (12, 2)], s6)
    put_pixels(img, [(11, 2), (9, 3), (11, 3)], s5)
    put_pixels(img, [(13, 1), (10, 3), (12, 3), (9, 4), (11, 4)], s4)
    put_pixels(img, [(10, 4), (12, 4), (10, 5)], s3)
    put_pixels(img, [(11, 5), (12, 5)], s2)
    # Hollow cuff opening (dark brown leather interior, zero blue)
    put_pixels(img, [(13, 2)], ltr2)
    put_pixels(img, [(13, 3), (13, 4)], ltr1)

    # 4. Left Gauntlet: Metacarpal back-of-hand carapace & knuckle gadlings
    put_pixels(img, [(6, 3), (7, 4), (6, 5), (6, 7), (8, 8)], cw4)
    put_pixels(img, [(8, 4), (7, 5)], s6)
    put_pixels(img, [(6, 4), (8, 5), (6, 6), (7, 6), (7, 7), (6, 8)], s5)
    put_pixels(img, [(9, 5), (8, 6), (9, 6), (8, 7), (7, 8)], s4)
    put_pixels(img, [(9, 7), (9, 8)], s3)
    put_pixels(img, [(5, 5), (10, 6), (5, 7), (10, 7)], s2)

    # 5. Left Gauntlet: Four separate jointed fingers + opposed inner thumb (pointing outward left)
    # Digit 1: Pinky (pointing up-left)
    draw.line([(2, 0), (4, 0)], fill=s1)
    put_pixels(img, [(1, 1), (5, 1), (3, 2), (6, 2), (5, 4)], s1)
    put_pixels(img, [(1, 2), (2, 3), (3, 3), (4, 3), (4, 4)], s0)
    put_pixels(img, [(4, 1), (5, 2)], s6)
    put_pixels(img, [(2, 1)], s5)
    put_pixels(img, [(4, 2), (5, 3)], s4)
    put_pixels(img, [(3, 1), (2, 2)], s3)

    # Digit 2: Ring finger (pointing left)
    put_pixels(img, [(2, 5), (4, 5), (0, 6)], s1)
    put_pixels(img, [(1, 5), (3, 5), (2, 6)], s2)
    draw.line([(0, 7), (4, 7)], fill=s0)
    put_pixels(img, [(3, 6)], s6)
    put_pixels(img, [(1, 6), (5, 6)], s5)
    put_pixels(img, [(4, 6)], s3)

    # Digit 3: Middle finger (longest, pointing down-left)
    put_pixels(img, [(3, 8), (1, 9), (0, 10)], s1)
    put_pixels(img, [(4, 8), (2, 9)], s2)
    put_pixels(img, [(6, 9), (4, 10), (0, 11), (2, 11), (3, 11), (1, 12)], s0)
    put_pixels(img, [(3, 9)], s6)
    put_pixels(img, [(5, 8), (1, 10)], s5)
    put_pixels(img, [(5, 9), (3, 10)], s4)
    put_pixels(img, [(4, 9), (2, 10), (1, 11)], s3)

    # Digit 4: Index finger (pointing down-left / down)
    put_pixels(img, [(6, 10), (6, 11), (5, 12), (5, 13)], s1)
    put_pixels(img, [(9, 9), (9, 10), (9, 11), (8, 12), (8, 13), (6, 14), (7, 14)], s0)
    put_pixels(img, [(7, 9), (6, 12)], s6)
    put_pixels(img, [(7, 10), (6, 13)], s5)
    put_pixels(img, [(8, 9), (7, 12)], s4)
    put_pixels(img, [(8, 10), (7, 11), (7, 13)], s3)
    put_pixels(img, [(8, 11)], s2)

    # Digit 5: Thumb (branching from inner lower palm, pointing down)
    put_pixels(img, [(10, 9), (11, 10), (11, 11), (11, 12)], s1)
    put_pixels(img, [(12, 8), (13, 9), (14, 10), (14, 11), (14, 12), (12, 13), (13, 13)], s0)
    put_pixels(img, [(12, 11)], s6)
    put_pixels(img, [(11, 9), (12, 12)], s5)
    put_pixels(img, [(11, 8), (13, 11)], s4)
    put_pixels(img, [(10, 8), (12, 9), (12, 10)], s3)
    put_pixels(img, [(13, 10), (13, 12)], s2)

    # 6. Right Gauntlet: Flared cuff & wrist lames (top-left lighting preserved)
    draw.line([(18, 0), (21, 0)], fill=s1)
    put_pixels(img, [(17, 1), (17, 2), (22, 1), (22, 2), (23, 3), (24, 3), (18, 5), (20, 6)], s1)
    draw.line([(17, 3), (17, 5)], fill=s0)
    put_pixels(img, [(18, 6), (19, 6), (20, 7)], s0)
    put_pixels(img, [(18, 1)], cw5)
    put_pixels(img, [(19, 1), (19, 2)], cw4)
    put_pixels(img, [(20, 1), (20, 2), (19, 3)], s6)
    put_pixels(img, [(21, 1), (21, 2), (20, 3), (22, 3), (22, 4)], s5)
    put_pixels(img, [(21, 3), (19, 4)], s4)
    put_pixels(img, [(20, 4), (21, 4), (21, 5)], s3)
    put_pixels(img, [(19, 5), (20, 5)], s2)
    # Hollow cuff opening (dark brown leather interior)
    put_pixels(img, [(18, 2)], ltr2)
    put_pixels(img, [(18, 3), (18, 4)], ltr1)

    # 7. Right Gauntlet: Metacarpal back-of-hand carapace & knuckle gadlings
    put_pixels(img, [(25, 3), (23, 4), (23, 5), (25, 5), (25, 7), (23, 8)], cw4)
    put_pixels(img, [(24, 4), (22, 5)], s6)
    put_pixels(img, [(25, 4), (24, 5), (22, 6), (23, 6), (25, 6), (24, 7)], s5)
    put_pixels(img, [(24, 6), (22, 7), (23, 7), (24, 8), (25, 8)], s4)
    put_pixels(img, [(21, 6), (21, 7), (22, 8)], s3)
    put_pixels(img, [(26, 5), (26, 7)], s2)

    # 8. Right Gauntlet: Four separate jointed fingers + opposed inner thumb (pointing outward right)
    # Digit 1: Pinky (pointing up-right)
    draw.line([(27, 0), (29, 0)], fill=s1)
    put_pixels(img, [(26, 1), (30, 1), (25, 2), (28, 2), (26, 4)], s1)
    put_pixels(img, [(30, 2), (27, 3), (28, 3), (29, 3), (27, 4)], s0)
    put_pixels(img, [(27, 1)], s6)
    put_pixels(img, [(29, 1), (26, 2)], s5)
    put_pixels(img, [(27, 2), (26, 3)], s4)
    put_pixels(img, [(28, 1), (29, 2)], s3)

    # Digit 2: Ring finger (pointing right)
    put_pixels(img, [(27, 5), (29, 5), (31, 6)], s1)
    put_pixels(img, [(28, 5), (30, 5), (29, 6)], s2)
    draw.line([(27, 7), (31, 7)], fill=s0)
    put_pixels(img, [(28, 6)], s6)
    put_pixels(img, [(26, 6), (30, 6)], s5)
    put_pixels(img, [(27, 6)], s3)

    # Digit 3: Middle finger (longest, pointing down-right)
    put_pixels(img, [(28, 8), (30, 9), (31, 10)], s1)
    put_pixels(img, [(27, 8), (29, 9)], s2)
    put_pixels(img, [(25, 9), (27, 10), (28, 11), (29, 11), (31, 11), (30, 12)], s0)
    put_pixels(img, [(28, 9)], s6)
    put_pixels(img, [(26, 8), (30, 10)], s5)
    put_pixels(img, [(26, 9), (28, 10)], s4)
    put_pixels(img, [(27, 9), (29, 10), (30, 11)], s3)

    # Digit 4: Index finger (pointing down-right / down, top-left lit on left edge)
    put_pixels(img, [(22, 10), (22, 11), (23, 12), (23, 13)], s1)
    put_pixels(img, [(22, 9), (25, 10), (25, 11), (26, 12), (26, 13), (24, 14), (25, 14)], s0)
    put_pixels(img, [(24, 12)], s6)
    put_pixels(img, [(23, 9), (23, 10), (24, 13)], s5)
    put_pixels(img, [(24, 9), (25, 12)], s4)
    put_pixels(img, [(24, 10), (23, 11), (25, 13)], s3)
    put_pixels(img, [(24, 11)], s2)

    # Digit 5: Thumb (branching from inner lower palm, pointing down, top-left lit on left edge)
    put_pixels(img, [(19, 8), (18, 9), (17, 10), (17, 11), (17, 12)], s1)
    put_pixels(img, [(21, 9), (20, 10), (20, 11), (20, 12), (18, 13), (19, 13)], s0)
    put_pixels(img, [(18, 11)], s6)
    put_pixels(img, [(20, 8), (19, 9), (18, 12)], s5)
    put_pixels(img, [(19, 11)], s4)
    put_pixels(img, [(21, 8), (20, 9), (18, 10)], s3)
    put_pixels(img, [(19, 10), (19, 12)], s2)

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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-knights-gauntlet-pair": ((32, 16), draw_knights_gauntlet_pair()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()