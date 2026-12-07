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

CLEAR = (0, 0, 0, 0)


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def ramp_rgba(name: str) -> list[tuple[int, int, int, int]]:
    return [hex_to_rgba(c) for c in PALETTE[name]]


def allowed_rgb_set() -> set[tuple[int, int, int]]:
    allowed: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            allowed.add((r, g, b))
    return allowed


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y, x1, y], fill=color)


def rect(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_stonecutters_square() -> Image.Image:
    img = Image.new("RGBA", (16, 16), CLEAR)
    draw = ImageDraw.Draw(img)

    st = ramp_rgba("steel")   # uses shades: 0, 1, 3, 5, 6
    yl = ramp_rgba("yellow")  # uses shades: 0, 1, 2, 4, 5
    sh = ramp_rgba("ink")     # uses shades: 0, 1

    # Soft opaque contact shadows on right and bottom edges
    img.putpixel((8, 1), sh[0])
    rect(draw, 15, 7, 15, 12, sh[0])
    rect(draw, 15, 13, 15, 14, sh[1])
    hline(draw, 2, 13, 15, sh[0])
    img.putpixel((14, 15), sh[1])

    # Broad vertical steel arm (left)
    rect(draw, 1, 0, 7, 8, st[0])
    rect(draw, 2, 1, 6, 8, st[5])

    # Broad diagonal gusset at elbow + horizontal front steel arm
    img.putpixel((7, 2), st[5])
    img.putpixel((8, 2), st[3])
    img.putpixel((9, 2), st[0])

    hline(draw, 6, 8, 3, st[5])
    img.putpixel((9, 3), st[3])
    img.putpixel((10, 3), st[0])

    hline(draw, 8, 9, 4, st[5])
    img.putpixel((10, 4), st[3])
    img.putpixel((11, 4), st[0])

    hline(draw, 9, 10, 5, st[5])
    hline(draw, 11, 14, 5, st[0])

    rect(draw, 1, 6, 14, 8, st[0])
    hline(draw, 2, 12, 6, st[5])
    img.putpixel((13, 6), st[3])
    hline(draw, 2, 12, 7, st[5])
    img.putpixel((13, 7), st[3])
    hline(draw, 2, 7, 8, st[5])
    hline(draw, 8, 13, 8, st[3])

    # Top-left specular highlights and engraved ruler ticks on steel arms
    hline(draw, 2, 5, 1, st[6])
    rect(draw, 2, 1, 2, 5, st[6])
    hline(draw, 11, 12, 6, st[6])

    for ty in (2, 4, 6):
        img.putpixel((3, ty), st[3])
    for tx in (10, 12):
        img.putpixel((tx, 7), st[3])

    # Enclosed right-triangular cutout at the elbow with 3D inner steel depth wall
    hline(draw, 4, 5, 3, st[0])
    rect(draw, 4, 4, 4, 7, st[0])
    hline(draw, 4, 8, 7, st[0])
    for step in range(3):
        y = 4 + step
        x_end = 5 + step
        hline(draw, 5, x_end, y, CLEAR)
        img.putpixel((x_end + 1, y), st[1])
        img.putpixel((x_end + 2, y), st[0])

    # Thick raised brass fence along the front arm (top plane + bevel + vertical front face)
    rect(draw, 1, 9, 14, 14, yl[0])

    # Brass top plane with flush steel rivets
    hline(draw, 2, 6, 10, yl[5])
    hline(draw, 7, 13, 10, yl[4])
    img.putpixel((3, 10), st[3])
    img.putpixel((11, 10), st[3])

    # Brass front bevel and vertical depth face with binding screw recesses
    hline(draw, 2, 8, 11, yl[4])
    hline(draw, 9, 13, 11, yl[2])

    hline(draw, 2, 12, 12, yl[2])
    img.putpixel((13, 12), yl[1])
    img.putpixel((5, 12), yl[1])
    img.putpixel((10, 12), yl[1])

    hline(draw, 2, 4, 13, yl[2])
    hline(draw, 5, 13, 13, yl[1])

    return img


def draw_oak_pad(
    draw: ImageDraw.ImageDraw,
    img: Image.Image,
    x0: int,
    x1: int,
    y_top: int,
    cd: list[tuple[int, int, int, int]],
) -> None:
    # Square oak load pad in 3/4 view: 4px top plane + 1px vertical front edge
    rect(draw, x0, y_top, x1, y_top + 6, cd[0])

    ix0, ix1 = x0 + 1, x1 - 1
    mid = (ix0 + ix1) // 2

    # Top plane (4 rows) with top-left highlight and horizontal oak plank grain
    hline(draw, ix0, mid, y_top + 1, cd[6])
    hline(draw, mid + 1, ix1, y_top + 1, cd[5])

    hline(draw, ix0, ix1, y_top + 2, cd[5])
    hline(draw, ix0 + 3, mid + 1, y_top + 2, cd[3])

    hline(draw, ix0, ix1, y_top + 3, cd[3])
    hline(draw, ix0 + 1, ix0 + 2, y_top + 3, cd[5])

    hline(draw, ix0, mid + 1, y_top + 4, cd[5])
    hline(draw, mid + 2, ix1, y_top + 4, cd[3])

    # Front vertical thickness face of the oak block
    hline(draw, ix0, mid, y_top + 5, cd[3])
    hline(draw, mid + 1, ix1, y_top + 5, cd[2])


def draw_bronze_roller_end(
    img: Image.Image,
    rx: int,
    ry: int,
    br: list[tuple[int, int, int, int]],
) -> None:
    # 3x3 circular bronze roller end with top-left glint and center axle hub
    rows = [
        (br[5], br[3], br[2]),
        (br[3], br[1], br[2]),
        (br[2], br[1], br[0]),
    ]
    for dy, row in enumerate(rows):
        for dx, color in enumerate(row):
            img.putpixel((rx + dx, ry + dy), color)
    # Bottom outline of roller resting on the floor
    for dx in range(3):
        img.putpixel((rx + dx, ry + 3), br[0])


def draw_haulage_skates() -> Image.Image:
    img = Image.new("RGBA", (32, 16), CLEAR)
    draw = ImageDraw.Draw(img)

    cd = ramp_rgba("cedar")   # oak load pads: 0, 2, 3, 5, 6
    kr = ramp_rgba("kuro")    # low cast-iron skates: 0, 1, 2, 4, 5
    br = ramp_rgba("orange")  # bronze roller ends: 0, 1, 2, 3, 5
    sh = ramp_rgba("ink")     # contact shadow: 0, 1

    # --- FAR SKATE (upper-left, x=1..14, y=0..11, front-facing nose) ---
    rect(draw, 15, 7, 15, 11, sh[0])
    hline(draw, 2, 13, 12, sh[0])
    hline(draw, 14, 15, 12, sh[1])

    draw_oak_pad(draw, img, 2, 13, 0, cd)

    # Flared iron skate shoulders flanking the oak pad base
    img.putpixel((1, 6), kr[0])
    img.putpixel((2, 6), kr[5])
    img.putpixel((13, 6), kr[4])
    img.putpixel((14, 6), kr[0])

    # Low cast-iron chassis nose with recessed tow-pin pocket and side skids
    rect(draw, 1, 7, 14, 11, kr[0])
    hline(draw, 2, 6, 7, kr[5])
    hline(draw, 7, 11, 7, kr[4])
    hline(draw, 12, 13, 7, kr[2])

    hline(draw, 2, 4, 8, kr[4])
    hline(draw, 5, 10, 8, kr[1])
    hline(draw, 7, 8, 8, kr[5])
    hline(draw, 11, 13, 8, kr[2])

    hline(draw, 2, 4, 9, kr[2])
    hline(draw, 5, 10, 9, kr[1])
    hline(draw, 7, 8, 9, kr[4])
    hline(draw, 11, 13, 9, kr[1])

    hline(draw, 2, 3, 10, kr[2])
    img.putpixel((4, 10), kr[0])
    hline(draw, 5, 10, 10, kr[1])
    img.putpixel((11, 10), kr[0])
    hline(draw, 12, 13, 10, kr[1])

    # Ground-clearance shadow gap between the two iron side skids
    hline(draw, 5, 10, 11, sh[0])

    # --- NEAR SKATE (lower-right, x=16..30, y=2..14, side view showing 3 bronze roller ends) ---
    img.putpixel((30, 7), sh[0])
    rect(draw, 31, 9, 31, 12, sh[0])
    rect(draw, 31, 13, 31, 14, sh[1])
    hline(draw, 17, 30, 14, sh[0])
    hline(draw, 18, 29, 15, sh[0])
    img.putpixel((30, 15), sh[1])

    draw_oak_pad(draw, img, 17, 29, 2, cd)

    # Flared iron skate shoulders around the near oak pad base
    img.putpixel((16, 8), kr[0])
    img.putpixel((17, 8), kr[5])
    img.putpixel((29, 8), kr[4])
    img.putpixel((30, 8), kr[0])

    # Heavy low cast-iron side beam and roller housing ribs
    rect(draw, 16, 9, 30, 13, kr[0])
    hline(draw, 17, 21, 9, kr[5])
    hline(draw, 22, 26, 9, kr[4])
    hline(draw, 27, 29, 9, kr[2])

    # Overhanging roller socket arch + vertical iron frame cheeks/dividers
    img.putpixel((17, 10), kr[4])
    img.putpixel((29, 10), kr[2])
    for rx in (18, 22, 26):
        hline(draw, rx, rx + 2, 10, br[0])
    for divider_x in (21, 25):
        img.putpixel((divider_x, 10), kr[2])
        img.putpixel((divider_x, 11), kr[1])
        img.putpixel((divider_x, 12), kr[1])
        img.putpixel((divider_x, 13), kr[0])

    img.putpixel((17, 11), kr[4])
    img.putpixel((17, 12), kr[2])
    img.putpixel((29, 11), kr[2])
    img.putpixel((29, 12), kr[1])

    # Three distinct bronze roller ends visible beneath the near oak pad
    for rx in (18, 22, 26):
        draw_bronze_roller_end(img, rx, 11, br)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    valid_rgb = allowed_rgb_set()
    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgb:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(1632)
    _ = math.pi  # deterministic stdlib reference

    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stonecutters-square", (16, 16), draw_stonecutters_square()),
        ("fa-haulage-skates", (32, 16), draw_haulage_skates()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()