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


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hx in shades:
            r, g, b, _ = hex_to_rgba(hx)
            valid.add((r, g, b))
    return valid


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def draw_magnifying_lens() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Brass ramp (5 shades: outline, shadow, mid-gold, bright gold, specular glint)
    b0 = hex_to_rgba(PALETTE["yellow"][0])  # #4a3020
    b1 = hex_to_rgba(PALETTE["yellow"][1])  # #7a5420
    b2 = hex_to_rgba(PALETTE["yellow"][3])  # #d4ac38
    b3 = hex_to_rgba(PALETTE["yellow"][4])  # #ecd060
    b4 = hex_to_rgba(PALETTE["yellow"][5])  # #f8eca0

    # Pale-blue reading lens glass ramp (5 shades)
    g2 = hex_to_rgba(PALETTE["glass"][2])  # #224868
    g3 = hex_to_rgba(PALETTE["glass"][3])  # #346a86
    g4 = hex_to_rgba(PALETTE["glass"][4])  # #5490a8
    g5 = hex_to_rgba(PALETTE["glass"][5])  # #86b8c8
    g6 = hex_to_rgba(PALETTE["glass"][6])  # #c4e0e4

    # Heavy cast-steel weighted foot & pivot pin ramp (5 shades)
    sa = hex_to_rgba(PALETTE["steel"][0])  # #1c1c2c
    sb = hex_to_rgba(PALETTE["steel"][2])  # #484a58
    sc = hex_to_rgba(PALETTE["steel"][3])  # #646874
    sd = hex_to_rgba(PALETTE["steel"][4])  # #848a92
    se = hex_to_rgba(PALETTE["steel"][5])  # #a8aeb0

    # Opaque contact shadow shades
    k0 = hex_to_rgba(PALETTE["asphalt"][0])  # #1c1a2c
    k1 = hex_to_rgba(PALETTE["asphalt"][1])  # #2a2838

    # 1. Soft opaque contact shadow beneath the heavy round weighted foot (y=29..30)
    hspan(draw, 29, 3, 12, k1)
    hspan(draw, 29, 4, 11, k0)
    hspan(draw, 30, 4, 11, k1)
    hspan(draw, 30, 5, 10, k0)

    # 2. One solid round weighted foot seen from 3/4 above:
    #    Top plane is a 14x7 ellipse (y=20..26, 7 rows deep) extruded 3px down (y=26..29)
    foot_spans = [
        (20, 5, 10),
        (21, 3, 12),
        (22, 2, 13),
        (23, 1, 14),
        (24, 1, 14),
        (25, 1, 14),
        (26, 1, 14),
        (27, 2, 13),
        (28, 3, 12),
        (29, 5, 10),
    ]
    for y, x0, x1 in foot_spans:
        hspan(draw, y, x0, x1, sa)

    # Shade top elliptical surface of the weighted foot (y=21..26) with top-left light
    img.putpixel((5, 21), sd)
    img.putpixel((10, 21), sc)

    row_22 = [(3, se), (4, sd), (11, sb), (12, sb)]
    for x, c in row_22:
        img.putpixel((x, 22), c)

    row_23 = [(2, se), (3, sd), (4, sc), (5, sc), (10, sb), (11, sb), (12, sc), (13, sc)]
    for x, c in row_23:
        img.putpixel((x, 23), c)

    # Uninterrupted front half of the elliptical top face + front bevel highlight
    hspan(draw, 24, 2, 3, sd)
    hspan(draw, 24, 4, 8, sc)
    hspan(draw, 24, 9, 10, sb)
    hspan(draw, 24, 11, 12, sc)
    img.putpixel((13, 24), sb)

    img.putpixel((2, 25), sc)
    hspan(draw, 25, 3, 4, se)
    hspan(draw, 25, 5, 7, sd)
    hspan(draw, 25, 8, 11, sc)
    hspan(draw, 25, 12, 13, sb)

    img.putpixel((2, 26), sb)
    img.putpixel((3, 26), sc)
    img.putpixel((4, 26), sb)
    hspan(draw, 26, 5, 6, se)
    hspan(draw, 26, 7, 8, sd)
    hspan(draw, 26, 9, 10, sc)
    hspan(draw, 26, 11, 13, sb)

    # Heavy vertical cylinder front wall of the weighted foot (y=27..28)
    hspan(draw, 27, 3, 6, sc)
    hspan(draw, 27, 7, 12, sb)
    img.putpixel((5, 28), sc)
    hspan(draw, 28, 6, 10, sb)

    # 3. Central brass base boss, clamping collar, thumb screw (left), and jointed arm (right)
    # Stepped brass mounting boss nested into the center of the round foot (y=19..23)
    draw.rectangle([6, 19, 9, 21], fill=b0)
    hspan(draw, 22, 5, 10, b0)
    hspan(draw, 23, 6, 9, b0)

    for y in (19, 20):
        img.putpixel((7, y), b2)
        img.putpixel((8, y), b1)
    img.putpixel((7, 21), b3)
    img.putpixel((8, 21), b2)
    for x, c in [(6, b4), (7, b3), (8, b2), (9, b1)]:
        img.putpixel((x, 22), c)

    # Brass clamping block + horizontal thumb screw above the heavy foot (y=15..19)
    hspan(draw, 15, 2, 3, b0)
    hspan(draw, 16, 1, 10, b0)
    hspan(draw, 17, 1, 10, b0)
    hspan(draw, 18, 1, 10, b0)
    hspan(draw, 19, 2, 3, b0)

    # Thumb screw winged/knurled head (x=2..3, y=16..18) and threaded shaft (x=4..6, y=17)
    img.putpixel((2, 16), b4)
    img.putpixel((3, 16), b3)
    for x, c in [(2, b3), (3, b2), (4, b3), (5, b2), (6, b1), (7, b3), (8, b2), (9, b1)]:
        img.putpixel((x, 17), c)
    img.putpixel((2, 18), b2)
    img.putpixel((3, 18), b1)

    # Clamping collar shading (x=7..9, y=16 & 18)
    for x, c in [(7, b3), (8, b2), (9, b1)]:
        img.putpixel((x, 16), c)
    for x, c in [(7, b2), (8, b1), (9, b1)]:
        img.putpixel((x, 18), c)

    # Articulated jointed brass arm: lower segment (/), elbow hinge with steel pin, upper segment (\)
    arm_rows = {
        9: [(9, b3), (10, b2), (11, b0)],
        10: [(9, b0), (10, b3), (11, b2), (12, b0)],
        11: [(10, b0), (11, b3), (12, b2), (13, b0)],
        12: [(10, b0), (11, b4), (12, se), (13, sb), (14, b0)],
        13: [(9, b0), (10, b3), (11, b2), (12, b1), (13, b1), (14, b0)],
        14: [(8, b0), (9, b3), (10, b2), (11, b1), (12, b0), (13, b0)],
        15: [(7, b0), (8, b3), (9, b2), (10, b1), (11, b0)],
    }
    for y, pixels in arm_rows.items():
        for x, c in pixels:
            img.putpixel((x, y), c)

    # 4. Tilted reading lens seen as a foreshortened horizontal ellipse (y=1..9, x=1..14)
    #    14x7 elliptical top bezel + 2px extruded front brass cylinder rim + 10x4 pale-blue glass
    lens_spans = [
        (1, 5, 10),
        (2, 3, 12),
        (3, 2, 13),
        (4, 1, 14),
        (5, 1, 14),
        (6, 1, 14),
        (7, 2, 13),
        (8, 3, 12),
    ]
    for y, x0, x1 in lens_spans:
        hspan(draw, y, x0, x1, b0)
    hspan(draw, 9, 5, 8, b0)

    # Lit brass top bezel and 3D lower front rim (y=2..8)
    for x, c in [(5, b3), (6, b4), (7, b3), (8, b2), (9, b2), (10, b1)]:
        img.putpixel((x, 2), c)
    for x, c in [(3, b3), (4, b2), (11, b2), (12, b1)]:
        img.putpixel((x, 3), c)
    img.putpixel((2, 4), b3)
    img.putpixel((13, 4), b2)
    img.putpixel((2, 5), b2)
    img.putpixel((13, 5), b1)
    for x, c in [(2, b1), (3, b3), (4, b3), (11, b2), (12, b1), (13, b1)]:
        img.putpixel((x, 6), c)
    for x, c in [(3, b1), (4, b2), (5, b3), (6, b3), (7, b2), (8, b2), (9, b2), (10, b1), (11, b1), (12, b1)]:
        img.putpixel((x, 7), c)
    for x, c in [(5, b2), (6, b2), (7, b1), (8, b1), (9, b1), (10, b1), (11, b1)]:
        img.putpixel((x, 8), c)

    # Elliptical pale-blue reading lens glass (x=3..12, y=3..6) with diagonal highlights
    glass_rows = {
        3: [(5, g4), (6, g6), (7, g6), (8, g5), (9, g4), (10, g3)],
        4: [(3, g4), (4, g5), (5, g6), (6, g6), (7, g5), (8, g5), (9, g6), (10, g4), (11, g3), (12, g2)],
        5: [(3, g5), (4, g6), (5, g6), (6, g5), (7, g5), (8, g6), (9, g4), (10, g3), (11, g3), (12, g2)],
        6: [(5, g4), (6, g5), (7, g6), (8, g4), (9, g3), (10, g2)],
    }
    for y, pixels in glass_rows.items():
        for x, c in pixels:
            img.putpixel((x, y), c)

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgb: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in valid_rgb:
                raise ValueError(f"Off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    valid_rgb = build_valid_rgb_set()
    sprite = draw_magnifying_lens()
    verify_sprite(sprite, (16, 32), valid_rgb)

    out_path = os.path.join(str(out_dir), "fa-magnifying-lens.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()