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


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put_row(draw: ImageDraw.ImageDraw, y: int, x_start: int, colors: list[tuple[int, int, int, int]]) -> None:
    for dx, col in enumerate(colors):
        draw.point((x_start + dx, y), fill=col)


def draw_petal_slippers() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Lilac petal & interior ramp shades
    h0 = c("ink", 0)       # deepest heel opening interior
    o0 = c("ink", 1)       # dark violet petal & sole outline
    h2 = c("ink", 2)       # deep petal seam / inner opening rim
    d1 = c("stone", 1)     # warm plum-violet overlap tuck
    d2 = c("concrete", 1)  # shaded lower petal face
    m0 = c("white", 0)     # mid-dark lilac & pearl outline
    v0 = c("navy", 5)      # vibrant lavender-lilac midtone
    l1 = c("white", 1)     # soft lilac mid-light
    l2 = c("white", 2)     # light lilac top plane
    l3 = c("white", 3)     # pale lilac petal crest highlight

    # Seed pearl shades
    w0 = c("white", 0)
    w4 = c("white", 4)
    w6 = c("white", 6)

    # Opaque ground contact shadow shades
    s0 = c("pavement", 0)
    s1 = c("concrete", 0)

    # --- Upper/Back Slipper (left foot in 3/4 space, x=3..14, y=1..7) ---
    # Base body & contact shadow blocks
    draw.rectangle((4, 2, 11, 5), fill=v0)
    draw.line((5, 6, 11, 6), fill=o0)
    put_row(draw, 7, 5, [s0, s0, s1, s1, s0, s1])

    # Detailed 3/4 top-down heel opening, chevron overlapping petals, upturned toe & pearl
    put_row(draw, 1, 4, [o0, l2, l1, o0])
    put_row(draw, 1, 12, [w0, w0])

    put_row(draw, 2, 3, [o0, l2, h0, h0, o0, l3, o0])
    put_row(draw, 2, 11, [w0, w6, w4, w0])

    put_row(draw, 3, 3, [o0, l1, h0, h2, l3, l2, d1, l3, o0, l3, l2, o0])
    put_row(draw, 4, 3, [o0, l2, v0, d1, l2, v0, l1, h2, l2, v0, m0, o0])
    put_row(draw, 5, 3, [s0, o0, d2, h2, m0, d2, h2, m0, d2, o0, o0])
    draw.point((4, 6), fill=s0)
    draw.point((12, 6), fill=s1)

    # --- Lower/Front Slipper (right foot closer in 3/4 space, x=1..13, y=8..15) ---
    draw.rectangle((2, 9, 10, 13), fill=v0)
    draw.line((3, 14, 9, 14), fill=o0)
    put_row(draw, 15, 3, [s0, s0, s1, s1, s0, s0, s1])

    # Heel collar rim & white seed pearl top outline
    put_row(draw, 8, 2, [o0, l2, l1, o0])
    put_row(draw, 9, 1, [o0, l2, h0, h0, o0, l3, o0])
    put_row(draw, 9, 11, [w0, w0])

    # Heel opening, three layered chevron petals, upturned toe & pearl
    put_row(draw, 10, 1, [o0, l1, h0, h2, l3, l2, d1, l3, l2, w0, w6, w4, w0])
    put_row(draw, 11, 1, [o0, l2, v0, d1, l2, v0, l1, h2, l2, v0, l3, l2, o0])
    put_row(draw, 12, 1, [o0, v0, m0, h2, m0, d2, h2, v0, m0, h2, v0, m0, o0])
    put_row(draw, 13, 1, [s0, o0, d2, h2, d2, d2, h2, m0, d2, o0, o0])
    draw.point((2, 14), fill=s0)
    put_row(draw, 14, 10, [s0, s1])

    return img


def draw_silkleaf_fan() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Pale green silk ramp (midori + fresh pale green highlight)
    g0 = c("midori", 0)
    g1 = c("midori", 1)
    g2 = c("midori", 2)
    g3 = c("midori", 3)
    g4 = c("midori", 4)
    g5 = c("midori", 5)
    g6 = c("midori", 6)
    g7 = c("midori", 7)
    gm = c("green", 5)

    # Golden ribs & short silk tassel ramp
    y0 = c("yellow", 0)
    y1 = c("yellow", 1)
    y2 = c("yellow", 2)
    y3 = c("yellow", 3)
    y4 = c("yellow", 4)
    y5 = c("yellow", 5)

    # Round pearl pivot ramp
    w0 = c("white", 0)
    w2 = c("white", 2)
    w4 = c("white", 4)
    w5 = c("white", 5)
    w6 = c("white", 6)

    # Contact shadow shades
    s0 = c("asphalt", 0)
    s1 = c("pavement", 0)

    # Base fan interior polygon before sculpting the 7 scalloped silk leaves & ribs
    draw.polygon([(1, 8), (3, 3), (7, 1), (8, 1), (12, 3), (14, 8), (8, 10), (7, 10)], fill=g5)

    # Row-by-row precision for 7 countable pointed silk leaves, golden ribs, 3/4 depth, pearl & tassel
    # y=0: Center Leaf 4 apex
    put_row(draw, 0, 7, [g0, g0])

    # y=1: Leaf 3 tip, Leaf 4 upper blade, Leaf 5 tip
    draw.point((3, 1), fill=g0)
    put_row(draw, 1, 6, [g0, g7, g6, g0])
    draw.point((12, 1), fill=g0)

    # y=2: Distinct valleys at x=5 and x=10
    put_row(draw, 2, 2, [g0, g7, g0])
    img.putpixel((5, 2), (0, 0, 0, 0))
    put_row(draw, 2, 6, [g0, gm, g6, g0])
    img.putpixel((10, 2), (0, 0, 0, 0))
    put_row(draw, 2, 11, [g0, g6, g0])

    # y=3: Leaf 2 & Leaf 6 upper edges, pleat seams joining Leaf 3, 4, 5
    draw.point((1, 3), fill=g0)
    put_row(draw, 3, 2, [g0, gm, g6, g0, g2, g6, g5, g2, g0, g5, g5, g0])
    draw.point((14, 3), fill=g0)

    # y=4: Sharp pointed tips of Leaf 2 (x=0) and Leaf 6 (x=15), center gold rib start
    put_row(draw, 4, 0, [g0, g7, gm, g2, g6, g5, g2, y4, g5, g2, g5, g4, g2, g5, g4, g0])

    # y=5: Indented outlines below Leaf 2 & Leaf 6 tips; radiating golden ribs 3, 4, 5
    img.putpixel((0, 5), (0, 0, 0, 0))
    put_row(draw, 5, 1, [g0, g6, g5, g2, y4, g5, y4, g4, g4, y3, g2, g4, g4, g0])
    img.putpixel((15, 5), (0, 0, 0, 0))

    # y=6: Deep 2px notches at x=0..1 and x=14..15 separating Leaf 1 & Leaf 7; golden ribs 2..6
    img.putpixel((0, 6), (0, 0, 0, 0))
    img.putpixel((1, 6), (0, 0, 0, 0))
    put_row(draw, 6, 2, [g0, g5, y4, g4, y4, y4, y3, y3, g3, y2, g3, g0])
    img.putpixel((14, 6), (0, 0, 0, 0))
    img.putpixel((15, 6), (0, 0, 0, 0))

    # y=7: Leaf 1 & Leaf 7 upper blades, front silk lip shadows, gleaming rib throat
    img.putpixel((0, 7), (0, 0, 0, 0))
    put_row(draw, 7, 1, [g0, g6, g5, g2, y4, g2, y5, y3, g1, y2, g2, g4, g3, g0])
    img.putpixel((15, 7), (0, 0, 0, 0))

    # y=8: Sharp pointed tips of Leaf 1 (x=0) and Leaf 7 (x=15), golden guard ribs top plane, pearl top
    put_row(draw, 8, 0, [g0, g6, g4, y4, y4, y3, y3, w0, w0, y3, y2, y2, y2, g3, g3, g0])

    # y=9: 3/4 vertical front thickness of golden guard ribs & round pearl upper dome
    put_row(draw, 9, 1, [g0, g1, y2, y2, y3, w0, w6, w5, w0, y2, y1, y1, g1, g0])

    # y=10: Guard rib bottom bronze outlines, round pearl lower shaded hemisphere & edge shadows
    put_row(draw, 10, 2, [s1, y0, y0, y1, w0, w4, w2, w0, y1, y0, y0, s1])

    # y=11: Ground contact shadows under fan frame, pearl bottom outline & tassel cord loop
    put_row(draw, 11, 3, [s1, s0, s0, y0, w0, w0, y3, s0, s0, s1])

    # y=12..15: Short golden silk tassel resting along the near edge with contact shadow
    put_row(draw, 12, 6, [s0, y0, y4, y4, y3, y0])
    put_row(draw, 13, 7, [s0, y0, y2, y4, y3, y2, y0])
    put_row(draw, 14, 8, [s1, y0, y1, y0, y1, y0])
    put_row(draw, 15, 9, [s1, s0, s0, s1])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (16, 16)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: image size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(42)
    _ = math.pi  # keep allowed math module referenced cleanly

    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-petal-slippers": draw_petal_slippers(),
        "fa-silkleaf-fan": draw_silkleaf_fan(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (16, 16))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()