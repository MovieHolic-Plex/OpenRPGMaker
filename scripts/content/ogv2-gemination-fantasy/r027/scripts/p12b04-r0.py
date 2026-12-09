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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


VALID_RGB = {
    hex_to_rgba(hex_code)[:3]
    for shades in PALETTE.values()
    for hex_code in shades
}


def put_span(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        img.putpixel((x, y), color)


def draw_slipper(img: Image.Image, ox: int, oy: int) -> None:
    """
    Draws one long flat saffron felt slipper in 3/4 side view (20px long),
    with a thin cream sole, open recessed footbed, low embroidered saffron upper,
    and an upturned curled pointed red toe on the right.
    """
    # Contact shadow under thin flat sole and lifted toe arch
    img.putpixel((ox + 0, oy + 6), col("cedar", 0))
    put_span(img, ox + 17, ox + 18, oy + 6, col("cedar", 0))
    put_span(img, ox + 1, ox + 16, oy + 7, col("cedar", 0))

    # Thin flat sole curving upward into the pointed toe
    put_span(img, ox + 1, ox + 10, oy + 6, col("cream", 4))
    put_span(img, ox + 11, ox + 14, oy + 6, col("cream", 3))
    put_span(img, ox + 15, ox + 16, oy + 6, col("cream", 2))
    img.putpixel((ox + 17, oy + 5), col("cream", 2))

    # Open heel & 3/4 recessed footbed insole (left half)
    img.putpixel((ox + 1, oy + 3), col("orange", 0))
    put_span(img, ox + 2, ox + 4, oy + 3, col("orange", 4))
    put_span(img, ox + 5, ox + 7, oy + 3, col("orange", 3))
    img.putpixel((ox + 8, oy + 3), col("orange", 1))

    img.putpixel((ox + 0, oy + 4), col("orange", 0))
    img.putpixel((ox + 1, oy + 4), col("orange", 3))
    put_span(img, ox + 2, ox + 3, oy + 4, col("brick", 1))
    put_span(img, ox + 4, ox + 7, oy + 4, col("orange", 1))

    img.putpixel((ox + 0, oy + 5), col("orange", 0))
    put_span(img, ox + 1, ox + 4, oy + 5, col("orange", 3))
    put_span(img, ox + 5, ox + 7, oy + 5, col("orange", 2))

    # Low broad saffron felt upper / vamp with gold-and-crimson embroidery
    put_span(img, ox + 9, ox + 13, oy + 2, col("orange", 0))

    img.putpixel((ox + 9, oy + 3), col("orange", 5))
    img.putpixel((ox + 10, oy + 3), col("orange", 4))
    img.putpixel((ox + 11, oy + 3), col("yellow", 5))
    img.putpixel((ox + 12, oy + 3), col("orange", 4))
    img.putpixel((ox + 13, oy + 3), col("orange", 3))
    img.putpixel((ox + 14, oy + 3), col("orange", 0))

    img.putpixel((ox + 8, oy + 4), col("orange", 5))
    img.putpixel((ox + 9, oy + 4), col("orange", 4))
    img.putpixel((ox + 10, oy + 4), col("yellow", 5))
    img.putpixel((ox + 11, oy + 4), col("red", 3))
    img.putpixel((ox + 12, oy + 4), col("yellow", 5))
    put_span(img, ox + 13, ox + 14, oy + 4, col("orange", 3))

    put_span(img, ox + 8, ox + 10, oy + 5, col("orange", 3))
    img.putpixel((ox + 11, oy + 5), col("orange", 5))
    put_span(img, ox + 12, ox + 14, oy + 5, col("orange", 2))

    # Upturned curled pointed red toe (right end)
    img.putpixel((ox + 15, oy + 5), col("red", 2))
    img.putpixel((ox + 16, oy + 5), col("red", 1))
    img.putpixel((ox + 18, oy + 5), col("red", 0))

    put_span(img, ox + 15, ox + 16, oy + 4, col("red", 3))
    img.putpixel((ox + 17, oy + 4), col("red", 2))
    img.putpixel((ox + 18, oy + 4), col("red", 1))
    img.putpixel((ox + 19, oy + 4), col("red", 0))

    img.putpixel((ox + 15, oy + 3), col("red", 0))
    img.putpixel((ox + 16, oy + 3), col("red", 4))
    img.putpixel((ox + 17, oy + 3), col("red", 3))
    img.putpixel((ox + 18, oy + 3), col("red", 2))
    img.putpixel((ox + 19, oy + 3), col("red", 0))

    img.putpixel((ox + 16, oy + 2), col("red", 0))
    img.putpixel((ox + 17, oy + 2), col("red", 4))
    img.putpixel((ox + 18, oy + 2), col("red", 3))
    img.putpixel((ox + 19, oy + 2), col("red", 0))

    img.putpixel((ox + 15, oy + 1), col("red", 0))
    img.putpixel((ox + 16, oy + 1), col("red", 5))
    img.putpixel((ox + 17, oy + 1), col("red", 4))
    img.putpixel((ox + 18, oy + 1), col("red", 0))

    put_span(img, ox + 16, ox + 17, oy + 0, col("red", 0))


def build_temple_prayer_slippers() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow beneath the cedar tray
    img.putpixel((30, 14), col("ink", 0))
    put_span(img, 3, 4, 15, col("cedar", 0))
    put_span(img, 5, 27, 15, col("darkwood", 0))
    put_span(img, 28, 29, 15, col("ink", 0))

    # 2. Shallow open cedar tray outer chamfered silhouette (cedar[0] outline)
    draw.rectangle([2, 0, 29, 14], fill=col("cedar", 0))
    draw.rectangle([1, 1, 30, 13], fill=col("cedar", 0))

    # 3. Tray recessed floor & inner walls in 3/4 top-down lighting (top-left light)
    draw.rectangle([3, 2, 28, 12], fill=col("cedar", 2))

    # Shaded inner back & left walls casting interior shadow
    put_span(img, 3, 23, 2, col("cedar", 1))
    img.putpixel((28, 2), col("cedar", 1))
    for y in range(2, 11):
        img.putpixel((3, y), col("cedar", 1))
    img.putpixel((4, 3), col("cedar", 1))
    img.putpixel((4, 7), col("cedar", 1))
    img.putpixel((7, 8), col("cedar", 1))

    # Inner right wall catching top-left light + subtle cedar floor grain
    for y in range(3, 10):
        img.putpixel((28, y), col("cedar", 3))
    img.putpixel((25, 3), col("cedar", 3))
    img.putpixel((26, 4), col("cedar", 3))
    img.putpixel((4, 9), col("cedar", 3))

    # 4. Tray top rims (back, left, right)
    put_span(img, 2, 8, 1, col("cedar", 6))
    put_span(img, 9, 22, 1, col("cedar", 5))
    put_span(img, 23, 29, 1, col("cedar", 4))

    for y in range(1, 4):
        img.putpixel((2, y), col("cedar", 6))
    for y in range(4, 10):
        img.putpixel((2, y), col("cedar", 5))
    for y in range(1, 10):
        img.putpixel((29, y), col("cedar", 4))

    # 5. Front wall bolsters & U-shaped cutaway front lip
    # Left front bolster (x = 2..6, y = 10..13)
    put_span(img, 2, 5, 10, col("cedar", 5))
    img.putpixel((6, 10), col("cedar", 4))

    put_span(img, 2, 4, 11, col("cedar", 4))
    img.putpixel((5, 11), col("cedar", 3))
    img.putpixel((6, 11), col("cedar", 1))

    put_span(img, 2, 3, 12, col("cedar", 3))
    img.putpixel((4, 12), col("cedar", 4))
    img.putpixel((5, 12), col("cedar", 3))
    img.putpixel((6, 12), col("cedar", 1))

    put_span(img, 2, 4, 13, col("cedar", 2))
    img.putpixel((5, 13), col("cedar", 3))
    img.putpixel((6, 13), col("cedar", 2))

    # Right front bolster (x = 27..29, y = 10..13)
    put_span(img, 27, 29, 10, col("cedar", 4))

    img.putpixel((27, 11), col("cedar", 5))
    img.putpixel((28, 11), col("cedar", 3))
    img.putpixel((29, 11), col("cedar", 2))

    img.putpixel((27, 12), col("cedar", 4))
    put_span(img, 28, 29, 12, col("cedar", 2))

    put_span(img, 27, 28, 13, col("cedar", 2))
    img.putpixel((29, 13), col("cedar", 1))

    # Cutaway front lip recessed seam (y = 12) and continuous low lip (y = 13)
    img.putpixel((7, 12), col("cedar", 1))
    put_span(img, 24, 25, 12, col("cedar", 1))
    img.putpixel((26, 12), col("cedar", 2))

    put_span(img, 7, 10, 13, col("cedar", 5))
    put_span(img, 11, 18, 13, col("cedar", 4))
    put_span(img, 19, 26, 13, col("cedar", 3))

    # 6. Pair of broad saffron felt slippers lying horizontally side-by-side
    # Back slipper (heel on left x=4, curled red toe rising on right x=19..23)
    draw_slipper(img, ox=4, oy=0)

    # Front slipper (staggered in 3/4 depth, upturned red toe rising above cutaway lip)
    draw_slipper(img, ox=7, oy=5)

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_temple_prayer_slippers()
    validate_sprite(sprite, (32, 16))

    out_path = pathlib.Path(os.path.join(out_dir, "fa-temple-prayer-slippers.png"))
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()