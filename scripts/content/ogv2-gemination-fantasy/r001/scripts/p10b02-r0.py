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
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_enchanted_mirror() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    def px(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        img.putpixel((x, y), color)

    # Gold frame palette ramp (darkest outline -> specular gold)
    g0, g1, g2, g3, g4, g5 = [c("yellow", i) for i in range(6)]

    # Shimmering violet mirror glass & shadow shades
    i0, i1, i2 = c("ink", 0), c("ink", 1), c("ink", 2)
    a1 = c("rooftile", 1)
    p1, p2 = c("pink", 1), c("pink", 2)
    v1 = c("concrete", 1)
    n4, n5 = c("navy", 4), c("navy", 5)
    w2, w3, w6 = c("white", 2), c("white", 3), c("white", 6)
    sh_mid = c("pavement", 0)

    # 1. Grounded contact shadow (opaque dark ramp shades, biased slightly bottom-right)
    draw.rectangle([5, 28, 10, 29], fill=sh_mid)
    draw.rectangle([6, 28, 9, 28], fill=i0)
    px(5, 29, i0)
    px(10, 29, i0)
    draw.rectangle([2, 30, 14, 30], fill=sh_mid)
    draw.rectangle([2, 30, 4, 30], fill=i0)
    draw.rectangle([11, 30, 14, 30], fill=i0)

    # 2. Rectangular 3/4 cornice & visible horizontal top plane (y=1..9, x=1..14; zero widening)
    draw.rectangle([1, 1, 14, 9], fill=g0)

    # Horizontal top surface of frame: 6 interior rows deep (y=2..7), sunlit from top-left
    draw.rectangle([2, 2, 13, 7], fill=g4)
    draw.rectangle([12, 2, 13, 7], fill=g3)
    draw.rectangle([2, 2, 3, 3], fill=g5)

    # Carved coffered top molding on horizontal surface
    draw.line([4, 3, 11, 3], fill=g3)
    draw.line([4, 3, 4, 4], fill=g3)
    draw.line([11, 4, 11, 5], fill=g3)
    px(6, 5, g5)
    px(7, 5, g5)

    # Gleaming front lip of horizontal top plane (y=7)
    draw.line([2, 7, 9, 7], fill=g5)
    draw.line([10, 7, 12, 7], fill=g4)
    px(13, 7, g3)

    # Distinct straight horizontal front-edge line (y=8) strictly above frieze & arch
    px(1, 8, g0)
    draw.line([2, 8, 10, 8], fill=g1)
    draw.line([11, 8, 14, 8], fill=g0)

    # Ornate front cornice frieze (y=9) with central enchanted amethyst cabochon
    frieze_row = [g4, g3, g2, g3, g4, p2, p1, g2, g2, g1, g2, g1]
    for offset, col in enumerate(frieze_row):
        px(2 + offset, 9, col)

    # 3. Upright ornate gold frame shaft (y=10..25, x=2..13)
    draw.rectangle([2, 10, 13, 25], fill=g0)

    # Arch lintel header below cornice overhang (y=10)
    lintel_row = [g2, g3, g3, g2, g2, g1, g1, g2, g1, g1]
    for offset, col in enumerate(lintel_row):
        px(3 + offset, 10, col)

    # Left sculpted gold column (x=3, y=11..24) - lit from top-left
    left_pillar = [g4, g5, g4, g3, g3, g2, g5, g2, g4, g3, g3, g2, g2, g3]
    for idx, col in enumerate(left_pillar):
        px(3, 11 + idx, col)

    # Right sculpted gold column (x=12, y=11..24) - shaded right side
    right_pillar = [g2, g3, g2, g2, g1, g1, g3, g1, g2, g2, g1, g1, g1, g2]
    for idx, col in enumerate(right_pillar):
        px(12, 11 + idx, col)

    # Inner gold arch spandrels (y=11..12)
    px(4, 11, g3)
    px(5, 11, g1)
    px(10, 11, g1)
    px(11, 11, g2)
    px(4, 12, g2)
    px(11, 12, g1)

    # Upward-facing horizontal inner bottom sill of recessed frame (y=25)
    px(3, 25, g3)
    draw.line([4, 25, 5, 25], fill=g5)
    draw.line([6, 25, 8, 25], fill=g4)
    draw.line([9, 25, 10, 25], fill=g3)
    draw.line([11, 25, 12, 25], fill=g2)

    # 4. Recessed shimmering violet mirror glass (y=11..24, x=4..11)
    # y=11 (4px arch top in deep overhang shadow)
    for x, col in zip(range(6, 10), [i0, i0, i0, i1]):
        px(x, 11, col)

    # y=12 (6px arch shoulder)
    for x, col in zip(range(5, 11), [i0, i1, i2, v1, w2, n4]):
        px(x, 12, col)

    # y=13..24 (8px wide main violet pane with recessed shadow, diagonal reflections & star glint)
    glass_rows = [
        [i0, i1, i2, w3, w2, n5, i2, a1],  # y=13: upper arm of sparkle + primary streak
        [i0, i2, w3, w6, w3, v1, p1, a1],  # y=14: 4-point gleaming star glint center
        [i0, n5, w2, w3, v1, p1, p2, i2],  # y=15: lower arm of sparkle + primary streak
        [i1, w2, n4, i2, a1, p2, w2, n5],  # y=16: primary streak left, secondary starts right
        [i1, n4, i2, a1, p1, w2, n5, v1],  # y=17: secondary diagonal shimmer
        [i1, i2, a1, p1, w2, n4, v1, i2],  # y=18: amethyst depth + diagonal streak
        [i1, a1, p1, w2, n4, p2, p1, i2],  # y=19: diagonal streak continues
        [i1, p1, n5, v1, p2, w3, p2, a1],  # y=20: arcane violet glint
        [i1, n4, v1, p1, p2, p2, p1, a1],  # y=21: warm amethyst glow
        [i1, i2, a1, p1, p1, v1, n5, v1],  # y=22: lower violet transition
        [i0, i1, i2, a1, v1, n5, w2, v1],  # y=23: bottom-right mirror reflection
        [i0, i1, i1, i2, i2, v1, n4, i2],  # y=24: base glass edge meeting gold sill
    ]
    for r_idx, row_colors in enumerate(glass_rows):
        y = 13 + r_idx
        for c_idx, col in enumerate(row_colors):
            px(4 + c_idx, y, col)

    # 5. Ornate gold pedestal apron & standing scroll feet (y=26..29, x=1..14)
    draw.rectangle([1, 26, 14, 27], fill=g0)

    # y=26: horizontal top planes on protruding left/right scroll brackets + sill step crease
    px(2, 26, g5)
    px(3, 26, g4)
    draw.line([4, 26, 9, 26], fill=g1)
    draw.line([10, 26, 11, 26], fill=g0)
    px(12, 26, g3)
    px(13, 26, g3)

    # y=27: sculpted gold apron & scroll legs
    apron_row = [g4, g3, g2, g3, g4, g3, g3, g2, g1, g1, g2, g1]
    for offset, col in enumerate(apron_row):
        px(2 + offset, 27, col)

    # y=28..29: freestanding left & right lion-paw scroll feet with open arch between them
    draw.rectangle([1, 28, 4, 29], fill=g0)
    px(2, 28, g4)
    px(3, 28, g2)

    draw.rectangle([11, 28, 14, 29], fill=g0)
    px(12, 28, g2)
    px(13, 28, g1)

    px(5, 28, g0)
    px(10, 28, g0)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_enchanted_mirror()
    validate_sprite(sprite, (16, 32))
    sprite.save(os.path.join(out_dir, "fa-enchanted-mirror.png"), format="PNG")


if __name__ == "__main__":
    main()