import math
import os
import random
import sys
from pathlib import Path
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


def build_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    valid_rgbs: set[tuple[int, int, int]] = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            valid_rgbs.add((r, g, b))
    return ramps, valid_rgbs


def draw_sand_sunk_parasol(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = ramps["white"]
    O = ramps["orange"]
    D = ramps["wood"]
    C = ramps["cream"]
    S = ramps["soil"]

    def hspan(y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
        draw.rectangle([x0, y, x1, y], fill=color)

    def set_row(y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
        for i, col in enumerate(colors):
            img.putpixel((x_start + i, y), col)

    # 1. Soft opaque contact shadow beneath bottom and bottom-right of sand mound
    img.putpixel((26, 27), S[0])
    set_row(28, 25, [S[1], S[0]])
    img.putpixel((5, 29), S[1])
    set_row(29, 23, [S[0], S[0], S[1]])
    hspan(30, 8, 10, S[1])
    hspan(30, 11, 21, S[0])
    hspan(30, 22, 23, S[1])

    # 2. 3/4 top-down sand mound (visible top plane y=22..25, front face y=26..29)
    # Row 22: back crest of mound
    hspan(22, 8, 18, C[0])

    # Row 23: upper top plane
    set_row(23, 5, [
        C[0], C[0], C[0], C[5], C[6],
        C[5], C[4], C[4], C[4],
        C[5], C[5], C[4], C[4], C[4],
        C[0], C[0], C[0],
    ])

    # Row 24: mid top plane approaching pole depression
    set_row(24, 4, [
        C[0], C[5], C[6], C[5], C[4],
        C[4], C[3], C[2], C[1],
        C[2], C[2], C[3], C[4], C[4], C[4], C[3], C[3], C[3], C[2], C[0],
    ])

    # Row 25: pole insertion crater + diagonal cast shadow extending right
    set_row(25, 3, [
        C[0], C[5], C[6], C[5], C[5],
        C[6], C[1], C[1], C[1], C[0],
        C[1], C[1], C[2], C[2], C[2], C[2],
        C[4], C[3], C[3], C[3], C[2], C[2], C[0],
    ])

    # Row 26: pushed-up front sand collar around pole + front ridge + cast shadow
    set_row(26, 3, [
        C[0], C[4], C[5], C[5], C[4],
        C[5], C[6], C[5], C[4], C[3],
        C[3], C[2], C[1], C[1], C[1], C[2], C[2], C[2],
        C[3], C[2], C[2], C[1], C[0],
    ])

    # Row 27: front face volume & sandy grain highlights
    set_row(27, 3, [
        C[0], C[3], C[4], C[4], C[5], C[4], C[4], C[4], C[3], C[3], C[3],
        C[2], C[2], C[2], C[1], C[1], C[1], C[2], C[2], C[1],
        C[1], C[1], C[0],
    ])

    # Row 28: shaded lower front face
    set_row(28, 4, [
        C[0], C[2], C[3], C[3], C[3], C[3], C[2], C[2], C[2],
        C[2], C[2], C[1], C[1], C[1], C[1], C[1], C[1], C[1], C[1],
        C[0], C[0],
    ])

    # Row 29: bottom sand outline
    hspan(29, 6, 22, C[0])

    # 3. Straight wooden pole slanting at exact 1:2 slope into the sand crater
    set_row(19, 12, [D[0], D[2], D[1], D[0]])
    set_row(20, 11, [D[0], D[4], D[2], D[0]])
    set_row(21, 11, [D[0], D[6], D[3], D[0]])
    set_row(22, 10, [D[0], D[6], D[4], D[0]])
    set_row(23, 10, [D[0], D[5], D[3], D[0]])
    set_row(24, 9, [D[0], D[5], D[2], D[0]])
    # Pole base seated inside the sand crater at y=25
    img.putpixel((10, 25), D[3])
    img.putpixel((11, 25), D[1])

    # 4. Pointed wooden finial tip at top end of the exact same straight pole axis
    img.putpixel((22, 1), D[0])
    set_row(2, 21, [D[0], D[0]])
    set_row(3, 20, [D[0], D[6], D[0]])
    set_row(4, 19, [D[0], D[5], D[3], D[0]])

    # 5. Closed orange-and-white striped conical canopy tied around the middle with a cord
    # Upper cone (tapering outward toward the middle cord gather)
    set_row(5, 18, [W[0], W[6], O[4], O[2], O[0]])
    set_row(6, 17, [W[0], W[6], O[5], W[4], O[2], O[0]])
    set_row(7, 16, [W[0], W[6], O[5], W[4], O[2], O[0]])
    set_row(8, 15, [W[0], W[6], O[5], O[3], W[4], O[2], O[0]])
    set_row(9, 14, [W[0], W[5], O[4], O[3], W[4], O[2], O[1], O[0]])

    # Cinched waist wrapped perpendicularly by a tied cord + side knot and tails
    set_row(10, 14, [D[0], D[6], O[2], W[3], O[2], O[1], O[0]])
    set_row(11, 14, [D[0], D[4], D[5], D[4], D[2], O[1], D[0]])
    set_row(12, 13, [W[0], W[4], O[3], D[1], D[2], D[3], D[0], D[5], D[0]])

    # Lower cone flaring below the cord + dangling tied cord tails on the right
    set_row(13, 12, [W[0], W[6], O[4], O[3], W[3], O[2], O[1], O[0], D[3], D[2], D[0]])
    set_row(14, 11, [W[0], W[6], W[5], O[5], O[3], W[5], W[3], O[2], O[0], D[1], D[0]])
    set_row(15, 10, [W[0], W[6], W[5], O[5], O[3], W[5], W[3], O[2], O[1], O[0], D[0]])
    set_row(16, 9, [W[0], W[6], W[4], O[5], O[3], W[5], W[3], O[3], O[2], O[1], O[0]])

    # 3/4 pleated scalloped bottom hem wrapping in front of the emerging wooden pole
    set_row(17, 9, [W[0], W[0], O[0], O[4], O[3], W[5], W[3], O[2], O[1], O[0]])
    set_row(18, 12, [O[0], O[0], W[4], W[2], O[0], O[1], O[0]])
    img.putpixel((14, 19), W[0])
    img.putpixel((15, 19), W[0])
    img.putpixel((17, 19), O[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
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
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    ramps, valid_rgbs = build_ramps()
    sprite = draw_sand_sunk_parasol(ramps)
    validate_sprite(sprite, (32, 32), valid_rgbs)

    out_path = os.path.join(str(out_dir), "fa-sand-sunk-parasol.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()