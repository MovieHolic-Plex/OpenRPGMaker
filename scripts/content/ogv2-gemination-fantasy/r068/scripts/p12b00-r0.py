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


def build_rgb_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, shades in PALETTE.items():
        rgba_list = [hex_to_rgba(s) for s in shades]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def put_row_spans(draw: ImageDraw.ImageDraw, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for idx, col in enumerate(colors):
        draw.point((x_start + idx, y), fill=col)


def draw_contact_shadow(draw: ImageDraw.ImageDraw, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
    a0, a1, a2 = ramps["asphalt"][0], ramps["asphalt"][1], ramps["asphalt"][2]

    # Soft outer ground shadow under splayed base and overhanging right tassels
    draw.rectangle([21, 27, 25, 27], fill=a2)
    draw.rectangle([6, 28, 26, 28], fill=a2)
    draw.rectangle([7, 29, 22, 29], fill=a2)
    draw.rectangle([9, 30, 18, 30], fill=a2)

    # Mid contact shadow ellipse
    draw.rectangle([5, 27, 20, 27], fill=a1)
    draw.rectangle([7, 28, 20, 28], fill=a1)
    draw.rectangle([8, 29, 18, 29], fill=a1)
    draw.rectangle([11, 30, 16, 30], fill=a1)

    # Deep interior shadow beneath the standing sheaf hollow
    draw.rectangle([8, 26, 15, 26], fill=a0)
    draw.rectangle([10, 27, 16, 27], fill=a0)
    draw.rectangle([11, 28, 15, 28], fill=a0)
    draw.rectangle([10, 29, 15, 29], fill=a0)


def draw_splayed_cut_stalks(draw: ImageDraw.ImageDraw, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
    f0, f3, f4, f5 = (
        ramps["foliage"][0],
        ramps["foliage"][3],
        ramps["foliage"][4],
        ramps["foliage"][5],
    )
    m3, m4, m5 = ramps["moss"][3], ramps["moss"][4], ramps["moss"][5]

    # Leg 1: back-left splayed stalk
    put_row_spans(draw, 23, 8, [f0, f4])
    put_row_spans(draw, 24, 7, [f0, f4, f0])
    put_row_spans(draw, 25, 6, [f0, f4, f0])
    put_row_spans(draw, 26, 5, [f0, m4, f0])
    draw.point((6, 27), fill=f0)

    # Leg 5: back-right splayed stalk
    put_row_spans(draw, 23, 16, [f3, f0])
    put_row_spans(draw, 24, 17, [f3, f0])
    put_row_spans(draw, 25, 18, [f3, f0])
    put_row_spans(draw, 26, 19, [m3, f0])
    draw.point((19, 27), fill=f0)

    # Leg 2: front-left splayed stalk
    put_row_spans(draw, 24, 9, [f0, f5, f0])
    put_row_spans(draw, 25, 9, [f0, f5, f0])
    put_row_spans(draw, 26, 9, [f0, f5, f0])
    put_row_spans(draw, 27, 8, [f0, f5, f0])
    put_row_spans(draw, 28, 8, [f0, m5, f0])
    draw.point((9, 29), fill=f0)

    # Leg 4: front-right splayed stalk
    put_row_spans(draw, 24, 14, [f0, f4, f0])
    put_row_spans(draw, 25, 15, [f0, f4, f0])
    put_row_spans(draw, 26, 16, [f0, f4, f0])
    put_row_spans(draw, 27, 16, [f0, f4, f0])
    put_row_spans(draw, 28, 16, [f0, m4, f0])
    draw.point((17, 29), fill=f0)

    # Leg 3: center-front splayed stalk (lowest on 3/4 ellipse)
    put_row_spans(draw, 24, 11, [f0, f4, f3, f0])
    for y in range(25, 29):
        put_row_spans(draw, y, 12, [f0, f5, f0])
    put_row_spans(draw, 29, 12, [f0, m5, f0])
    draw.point((13, 30), fill=f0)


def draw_tall_stalks_and_leaves(draw: ImageDraw.ImageDraw, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
    f0, f1, f2, f3, f4, f5, f6 = ramps["foliage"]

    # Back-crown stalk & terminal leaf (y=2..5)
    put_row_spans(draw, 2, 11, [f0, f0])
    put_row_spans(draw, 3, 10, [f0, f6, f5, f0])
    put_row_spans(draw, 4, 9, [f0, f0, f5, f4, f3])
    put_row_spans(draw, 5, 8, [f0, f0, f5, f6, f5, f4])
    put_row_spans(draw, 6, 9, [f0, f5, f3, f3, f3])

    # Left outer stalk + front-arch stalk bundle (y=5..19, x=6..11)
    put_row_spans(draw, 6, 6, [f0, f5, f4])
    put_row_spans(draw, 7, 6, [f0, f5, f3, f0, f4])
    put_row_spans(draw, 8, 6, [f0, f5, f3, f0, f4])
    put_row_spans(draw, 9, 7, [f5, f3, f0, f4, f2])
    put_row_spans(draw, 10, 7, [f5, f3, f0, f4])
    put_row_spans(draw, 11, 7, [f0, f5, f1, f4])
    put_row_spans(draw, 12, 7, [f0, f5, f1, f4, f2])
    put_row_spans(draw, 13, 7, [f0, f5, f1, f4])
    put_row_spans(draw, 14, 7, [f4, f5, f1, f4])
    put_row_spans(draw, 15, 7, [f0, f5, f1, f4, f2])
    put_row_spans(draw, 16, 8, [f0, f5, f1])
    put_row_spans(draw, 17, 8, [f0, f5, f1, f4])
    put_row_spans(draw, 18, 8, [f0, f5, f3, f1])
    put_row_spans(draw, 19, 9, [f0, f5, f3, f1, f3, f4, f3, f0])

    # Pointed green amaranth leaves on left stalks (3/4 crown + mid + lower)
    # 1. Crown-left leaf
    put_row_spans(draw, 3, 4, [f0, f0])
    put_row_spans(draw, 4, 3, [f0, f6, f5, f0])
    put_row_spans(draw, 5, 4, [f0, f5, f4, f0])

    # 2. Mid-left leaf
    put_row_spans(draw, 8, 3, [f0, f0])
    put_row_spans(draw, 9, 2, [f0, f6, f5, f4, f0])
    put_row_spans(draw, 10, 3, [f0, f0, f3, f0])

    # 3. Lower-left leaf
    put_row_spans(draw, 14, 5, [f0, f0])
    put_row_spans(draw, 15, 3, [f0, f6, f5, f4])
    put_row_spans(draw, 16, 2, [f0, f5, f3, f0, f0])
    put_row_spans(draw, 17, 3, [f0, f0])

    # Tallest center-right green stalk (Stalk T2) rising cleanly at x=15..17 and arching at y=2..4
    put_row_spans(draw, 1, 15, [f0, f0])
    put_row_spans(draw, 2, 14, [f0, f6, f5, f0, f0])
    put_row_spans(draw, 3, 14, [f0, f3, f5, f6, f4, f0])
    put_row_spans(draw, 4, 14, [f0, f4, f5, f3])
    put_row_spans(draw, 5, 14, [f0, f5, f4, f0])
    put_row_spans(draw, 6, 14, [f0, f5, f4, f0])
    for y in range(7, 11):
        put_row_spans(draw, y, 15, [f0, f5, f0])
    put_row_spans(draw, 11, 15, [f0, f5, f4])
    put_row_spans(draw, 12, 15, [f0, f5, f3])
    for y in range(13, 17):
        put_row_spans(draw, y, 15, [f0, f4, f0])
    put_row_spans(draw, 17, 15, [f3, f4, f0])
    put_row_spans(draw, 18, 15, [f4, f0])

    # Right diagonal green stalk (Stalk T3) emerging into x=22..26 with small terminal bract leaf
    put_row_spans(draw, 4, 23, [f0, f0])
    put_row_spans(draw, 5, 23, [f0, f6, f4, f0])
    put_row_spans(draw, 6, 23, [f0, f5, f6, f0])
    put_row_spans(draw, 7, 22, [f0, f5])
    put_row_spans(draw, 8, 22, [f0, f4, f0])
    put_row_spans(draw, 9, 22, [f4, f0])


def draw_twine_tie(draw: ImageDraw.ImageDraw, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
    s0, s1, s2, s3, s4, s5 = ramps["straw"]
    f1, f2, f3, f4, f5 = (
        ramps["foliage"][1],
        ramps["foliage"][2],
        ramps["foliage"][3],
        ramps["foliage"][4],
        ramps["foliage"][5],
    )

    # Row 20: stalks dipping into 3/4 curved twine cylinder + upper twine tail start
    put_row_spans(draw, 20, 7, [s0, s4, s0, f5, f3, f1, f4, f3, f2, s0])

    # Row 21: upper curved twine wrap + bright knot on front-left + upper tail
    put_row_spans(draw, 21, 6, [s0, s4, s0, s0, s5, s4, s4, s3, s3, s1, s0])

    # Row 22: lower curved twine wrap + lower tail
    put_row_spans(draw, 22, 7, [s0, s2, s0, s1, s4, s4, s3, s3, s1, s0])

    # Row 23: lower tail tip + curved bottom outline across front center
    put_row_spans(draw, 23, 6, [s0, s0])
    draw.rectangle([10, 23, 15, 23], fill=s0)


def draw_amaranth_tassels(draw: ImageDraw.ImageDraw, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
    r0, r1, r2, r3, r4, r5 = ramps["maple"]

    # Tassel 1: front-center drooping thin beaded burgundy tassel (x=11..14, y=6..19)
    put_row_spans(draw, 6, 11, [r0, r5, r0])
    put_row_spans(draw, 7, 11, [r0, r5, r4, r0])
    put_row_spans(draw, 8, 11, [r0, r4, r2, r0])
    put_row_spans(draw, 9, 12, [r0, r3, r0])
    put_row_spans(draw, 10, 11, [r0, r4, r3, r0])
    put_row_spans(draw, 11, 11, [r0, r3, r1, r0])
    put_row_spans(draw, 12, 12, [r0, r2, r0])
    put_row_spans(draw, 13, 11, [r0, r4, r3, r0])
    put_row_spans(draw, 14, 11, [r0, r3, r1, r0])
    put_row_spans(draw, 15, 12, [r0, r2, r0])
    put_row_spans(draw, 16, 11, [r0, r4, r3, r0])
    put_row_spans(draw, 17, 12, [r0, r3, r0])
    put_row_spans(draw, 18, 12, [r0, r1, r0])
    draw.point((13, 19), fill=r0)

    # Tassel 2: longest middle-right drooping thin beaded burgundy tassel (x=18..21, y=4..24)
    put_row_spans(draw, 4, 18, [r0, r5, r0])
    put_row_spans(draw, 5, 18, [r0, r5, r4, r0])
    put_row_spans(draw, 6, 18, [r0, r4, r2, r0])
    put_row_spans(draw, 7, 19, [r0, r3, r0])
    for y_nod in (8, 11, 14, 17, 20):
        put_row_spans(draw, y_nod, 18, [r0, r4, r3, r0])
        put_row_spans(draw, y_nod + 1, 18, [r0, r3, r1, r0])
    for y_pinch in (10, 13, 16, 19):
        put_row_spans(draw, y_pinch, 19, [r0, r2, r0])
    put_row_spans(draw, 22, 19, [r0, r3, r0])
    put_row_spans(draw, 23, 19, [r0, r1, r0])
    draw.point((20, 24), fill=r0)

    # Tassel 3: outer-right drooping thin beaded burgundy tassel (x=24..28, y=7..23)
    put_row_spans(draw, 7, 24, [r0, r5, r4, r0])
    put_row_spans(draw, 8, 25, [r0, r5, r4, r0])
    put_row_spans(draw, 9, 25, [r0, r4, r2, r0])
    for y_pinch in (10, 13, 16, 19):
        put_row_spans(draw, y_pinch, 25, [r0, r2, r0])
    for y_nod in (11, 14, 17):
        put_row_spans(draw, y_nod, 25, [r0, r4, r3, r0])
        put_row_spans(draw, y_nod + 1, 25, [r0, r3, r1, r0])
    put_row_spans(draw, 20, 25, [r0, r3, r0])
    put_row_spans(draw, 21, 25, [r0, r2, r0])
    put_row_spans(draw, 22, 25, [r0, r1, r0])
    draw.point((26, 23), fill=r0)


def draw_amaranth_seed_sheaf(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw_contact_shadow(draw, ramps)
    draw_splayed_cut_stalks(draw, ramps)
    draw_tall_stalks_and_leaves(draw, ramps)
    draw_twine_tie(draw, ramps)
    draw_amaranth_tassels(draw, ramps)

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    width, height = img.size
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    ramps, allowed_rgb = build_rgb_palette()

    sprite_id = "fa-amaranth-seed-sheaf"
    sprite = draw_amaranth_seed_sheaf(ramps)
    validate_sprite(sprite, (32, 32), allowed_rgb, sprite_id)

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()