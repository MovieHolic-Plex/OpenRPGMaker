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


def ramp_rgba(name: str) -> list[tuple[int, int, int, int]]:
    return [hex_to_rgba(c) for c in PALETTE[name]]


def put_span(draw: ImageDraw.ImageDraw, x_start: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for idx, color in enumerate(colors):
        draw.point((x_start + idx, y), fill=color)


def put_hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y, x1, y], fill=color)


def draw_moon_shell_postbox() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    S = ramp_rgba("steel")
    B = ramp_rgba("blue")
    Y = ramp_rgba("yellow")
    W = ramp_rgba("white")
    A = ramp_rgba("asphalt")

    # 1. Soft opaque contact shadow on the ground plane under the post foot
    draw.point((8, 27), fill=A[1])
    draw.point((23, 27), fill=A[1])
    put_span(draw, 7, 28, [A[1], A[0]])
    put_span(draw, 23, 28, [A[0], A[1]])
    put_span(draw, 8, 29, [A[1], A[0], A[0]])
    put_span(draw, 21, 29, [A[0], A[0], A[1], A[1]])
    put_span(draw, 10, 30, [A[1], A[1]] + [A[0]] * 9 + [A[1], A[1]])

    # 2. Short blue post (cylindrical shaft + 3/4 elliptical base flange)
    put_span(draw, 12, 23, [B[0], B[1], B[2], B[2], B[1], B[1], B[1], B[0]])
    put_span(draw, 12, 24, [B[0], B[4], B[5], B[4], B[3], B[2], B[1], B[0]])
    put_span(draw, 12, 25, [B[0], B[4], B[5], B[4], B[3], B[2], B[1], B[0]])
    put_span(draw, 10, 26, [B[0], B[0], B[3], B[4], B[5], B[3], B[3], B[2], B[1], B[2], B[0], B[0]])
    put_span(draw, 9, 27, [B[0], B[4], B[5], B[5], B[3], B[4], B[3], B[2], B[2], B[1], B[3], B[2], B[1], B[0]])
    put_span(draw, 9, 28, [B[0], B[0], B[4], B[4], B[3], B[3], B[2], B[2], B[2], B[1], B[1], B[1], B[0], B[0]])
    put_hline(draw, 11, 20, 29, B[0])

    # 3. Plain round silver post box: 3/4 visible elliptical domed top cap (y=7..12)
    put_hline(draw, 11, 20, 7, S[0])
    put_span(draw, 9, 8, [S[0], S[0], S[5], S[6], S[6], S[6], S[5], S[5], S[4], S[4], S[4], S[3], S[0], S[0]])
    put_span(
        draw,
        8,
        9,
        [S[0], S[5], S[6], S[6], S[6], S[5], S[5], S[5], S[4], S[4], S[4], S[4], S[4], S[3], S[2], S[0]],
    )
    put_span(
        draw,
        7,
        10,
        [S[0], S[2], S[6], S[6], S[6], S[5], S[5], S[4], S[4], S[4], S[4], S[3], S[3], S[3], S[2], S[2], S[1], S[0]],
    )
    put_span(
        draw,
        6,
        11,
        [
            S[0], S[4], S[2], S[2], S[2],
            S[5], S[5], S[5], S[4], S[4], S[4], S[3], S[3], S[3], S[2],
            S[1], S[1], S[1], S[1], S[0],
        ],
    )
    put_span(
        draw,
        6,
        12,
        [
            S[0], S[4], S[5], S[5], S[6],
            S[2], S[2], S[2], S[2], S[2], S[1], S[1], S[1], S[1], S[1],
            S[3], S[2], S[2], S[1], S[0],
        ],
    )

    # Round silver cylindrical front body & rounded bottom bowl (y=13..22)
    body_row_20 = [
        S[0], S[4], S[5], S[6], S[6], S[5],
        S[5], S[4], S[4], S[4], S[4],
        S[3], S[3], S[3], S[3],
        S[2], S[2], S[1], S[1], S[0],
    ]
    for y in range(13, 19):
        put_span(draw, 6, y, body_row_20)

    put_span(
        draw,
        7,
        19,
        [S[0], S[4], S[5], S[5], S[5], S[4], S[4], S[4], S[4], S[3], S[3], S[3], S[3], S[2], S[2], S[2], S[1], S[0]],
    )
    put_span(
        draw,
        8,
        20,
        [S[0], S[3], S[4], S[4], S[4], S[3], S[3], S[3], S[3], S[2], S[2], S[2], S[2], S[2], S[1], S[0]],
    )
    put_span(
        draw,
        9,
        21,
        [S[0], S[0], S[3], S[4], S[3], S[2], S[2], S[2], S[2], S[2], S[1], S[1], S[0], S[0]],
    )
    put_hline(draw, 11, 20, 22, S[0])

    # 4. Horizontal letter slot + white envelope sticking out of the slot
    # Rain-hood bevel above horizontal slot
    put_span(
        draw,
        9,
        14,
        [S[3], S[6], S[6], S[6], S[6], S[5], S[5], S[5], S[4], S[4], S[3], S[3], S[2], S[1]],
    )
    # Recessed horizontal letter slot (12px dark interior opening x=10..21)
    draw.point((9, 15), fill=S[2])
    put_hline(draw, 10, 21, 15, S[0])
    draw.point((22, 15), fill=S[1])

    draw.point((9, 16), fill=S[2])
    put_span(draw, 10, 16, [S[0], S[0]])
    put_span(draw, 20, 16, [S[0], S[0]])
    draw.point((22, 16), fill=S[1])

    # White envelope protruding forward from inside the slot with V-flap crease & drop shadow
    put_span(draw, 12, 16, [W[0], W[6], W[6], W[6], W[5], W[5], W[4], W[0]])
    put_span(draw, 11, 17, [W[0], W[6], W[2], W[6], W[6], W[5], W[2], W[4], W[0], S[1]])
    put_span(draw, 11, 18, [W[0], W[6], W[5], W[2], W[1], W[2], W[4], W[3], W[0], S[1]])
    put_span(draw, 11, 19, [W[0], W[5], W[5], W[5], W[4], S[0], W[3], W[0], S[1]])
    # Refine lower envelope face shading smoothly without dark interior dot
    put_span(draw, 11, 19, [W[0], W[5], W[5], W[5], W[4], W[4], W[3], W[0], S[1]])
    put_span(draw, 12, 20, [W[0], W[0], W[0], W[0], W[0], W[0], S[1], S[1]])

    # 5. Small finial collar & small crescent moon perched on top center of the dome
    put_span(draw, 14, 8, [B[0], B[5], B[3], B[0], S[3]])
    put_span(draw, 15, 9, [B[0], B[0], S[3]])

    put_span(draw, 14, 1, [Y[0], Y[0], Y[0]])
    put_span(draw, 13, 2, [Y[0], Y[5], Y[5], Y[4], Y[0]])
    put_span(draw, 12, 3, [Y[0], Y[5], Y[5], Y[0], Y[0]])
    put_span(draw, 12, 4, [Y[0], Y[5], Y[4], Y[0]])
    put_span(draw, 12, 5, [Y[0], Y[4], Y[3], Y[0], Y[0]])
    put_span(draw, 13, 6, [Y[0], Y[2], Y[4], Y[3], Y[0]])
    put_span(draw, 14, 7, [Y[0], Y[0], Y[0]])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb: set[tuple[int, int, int]] = set()
    for shades in PALETTE.values():
        for hex_color in shades:
            rgba = hex_to_rgba(hex_color)
            allowed_rgb.add((rgba[0], rgba[1], rgba[2]))

    width, height = img.size
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-moon-shell-postbox": (draw_moon_shell_postbox(), (32, 32)),
    }

    for sprite_id, (sprite_img, size) in sprites.items():
        validate_sprite(sprite_img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()